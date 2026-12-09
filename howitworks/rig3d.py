"""rig3d — light-weight 3D for the lab engine (owner 2026-12-09: the D15 3D turn "wow" -> make it standard).
Real-time (no Blender): shaded solids with perspective, rotation, depth sorting, lambert + specular light, rim light,
contact shadows, exploded views. Use it for the "turn it and take it apart" signature move in every video;
use Blender (tools/blender/) for 1-2 photoreal hero shots.

    from rig3d import *
    cam = Cam(yaw=0.6, pitch=-0.25, dist=2400, cx=540, cy=980, zoom=1.0)
    egg  = lathe(profile_egg(260, 340), seg=40)            # or prism(se_pts(290, 410), depth=40), box(...)
    draw_solids(c, cam, [Solid(egg, "#b06a3c", pos=(0, 0, 0)), Solid(slab, "#9fd6f0", pos=(0, 0, 120), alpha=0.4)])
Faces are polygons in model space (x right, y down, z towards the viewer at yaw 0). Colour = base * (ambient + diffuse)
+ specular highlight; back faces culled; all faces of all solids sorted far -> near (painter's algorithm).
"""
import math
import skia
from engine import paint, col, mixhex, lerp, clamp, radial

LIGHT = (-0.45, -0.65, 0.62)          # from top-left-front
_l = math.sqrt(sum(v * v for v in LIGHT)); LIGHT = tuple(v / _l for v in LIGHT)


class Cam:
    def __init__(self, yaw=0.0, pitch=0.0, dist=2400.0, cx=540.0, cy=980.0, zoom=1.0):
        self.yaw, self.pitch, self.dist, self.cx, self.cy, self.zoom = yaw, pitch, dist, cx, cy, zoom

    def view(self, p):
        x, y, z = p
        cy_, sy_ = math.cos(self.yaw), math.sin(self.yaw)
        x, z = x * cy_ + z * sy_, -x * sy_ + z * cy_
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        y, z = y * cp - z * sp, y * sp + z * cp
        return x, y, z

    def screen(self, v):
        x, y, z = v
        s = self.dist / max(1.0, self.dist - z) * self.zoom
        return self.cx + x * s, self.cy + y * s


def rot_y(p, a):
    x, y, z = p; c, s = math.cos(a), math.sin(a); return (x * c + z * s, y, -x * s + z * c)


def rot_x(p, a):
    x, y, z = p; c, s = math.cos(a), math.sin(a); return (x, y * c - z * s, y * s + z * c)


def se_pts(a, b, n=48, pw=3.4):
    """superellipse outline (rounded rectangle / plane window) in the x-y plane"""
    out = []
    for k in range(n):
        an = k / n * 2 * math.pi; c, s = math.cos(an), math.sin(an)
        out.append((a * math.copysign(abs(c) ** (2 / pw), c), b * math.copysign(abs(s) ** (2 / pw), s)))
    return out


def prism(outline, depth):
    """extrude a 2D outline (list of (x, y)) along z: front cap, back cap, side walls"""
    h = depth / 2; n = len(outline)
    front = [(x, y, h) for x, y in outline]; back = [(x, y, -h) for x, y in reversed(outline)]
    faces = [front, back]
    for i in range(n):
        (x0, y0), (x1, y1) = outline[i], outline[(i + 1) % n]
        faces.append([(x0, y0, h), (x0, y0, -h), (x1, y1, -h), (x1, y1, h)])
    return faces


def box(w, h, d):
    return prism([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], d)


def lathe(profile, seg=36):
    """surface of revolution around the y axis; profile = [(radius, y), ...] top -> bottom"""
    faces = []
    for i in range(seg):
        a0, a1 = i / seg * 2 * math.pi, (i + 1) / seg * 2 * math.pi
        for j in range(len(profile) - 1):
            (r0, y0), (r1, y1) = profile[j], profile[j + 1]
            faces.append([(r0 * math.sin(a0), y0, r0 * math.cos(a0)), (r0 * math.sin(a1), y0, r0 * math.cos(a1)),
                          (r1 * math.sin(a1), y1, r1 * math.cos(a1)), (r1 * math.sin(a0), y1, r1 * math.cos(a0))])
    return faces


def profile_egg(rx, ry, n=18):
    """egg outline for lathe(): pointier top, rounder bottom"""
    out = []
    for k in range(n + 1):
        a = math.pi * k / n; y = -ry * math.cos(a)
        r = rx * math.sin(a) * (1 - 0.14 * math.cos(a))
        out.append((max(0.5, r), y))
    return out


def profile_cyl(r, h):
    return [(0.5, -h / 2), (r, -h / 2), (r, h / 2), (0.5, h / 2)]


class Solid:
    def __init__(self, faces, color, pos=(0, 0, 0), rot=(0.0, 0.0), alpha=1.0, spec=0.35, rim="#9fd6ff", edge=None, glow=0.0):
        self.faces, self.color, self.pos, self.rot, self.alpha = faces, color, pos, rot, alpha
        self.spec, self.rim, self.edge, self.glow = spec, rim, edge, glow


def _norm(a, b, c_):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; vx, vy, vz = c_[0] - a[0], c_[1] - a[1], c_[2] - a[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return nx / l, ny / l, nz / l


def _rgb(h):
    h = h.lstrip("#"); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def _hex(r):
    return "#%02x%02x%02x" % tuple(int(clamp(v) * 255) for v in r)


def _shade(n, base, so, ambient):
    dif = max(0.0, n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2])
    hx, hy, hz = LIGHT[0], LIGHT[1], LIGHT[2] + 1.0; hl = math.sqrt(hx * hx + hy * hy + hz * hz)
    spec = max(0.0, (n[0] * hx + n[1] * hy + n[2] * hz) / hl) ** 24 * so.spec
    rim = (1 - abs(n[2])) ** 3 * 0.35; rc = _rgb(so.rim)
    return [clamp(b * (ambient + 0.75 * dif) + spec + rim * rc[i] * 0.6) for i, b in enumerate(base)]


def draw_solids(c, cam, solids, ambient=0.32, shadow_y=None, smooth=True):
    """draw several solids with correct overlap; smooth=True shades curved solids per vertex (Gouraud);
    optional contact shadow on a floor at model y = shadow_y"""
    polys = []
    for so in solids:
        base = _rgb(so.color)
        vfaces = []
        for f in so.faces:
            pts = []
            for p in f:
                q = rot_x(rot_y(p, so.rot[0]), so.rot[1])
                pts.append(cam.view((q[0] + so.pos[0], q[1] + so.pos[1], q[2] + so.pos[2])))
            vfaces.append(pts)
        vn = {}
        if smooth:                                      # vertex normals = average of the faces that share the vertex
            for pts in vfaces:
                n = _norm(pts[0], pts[1], pts[2]) if len(set(pts[:3])) == 3 else _norm(pts[0], pts[2], pts[3])
                for p in pts:
                    k = (round(p[0], 1), round(p[1], 1), round(p[2], 1)); a_ = vn.setdefault(k, [0.0, 0.0, 0.0])
                    a_[0] += n[0]; a_[1] += n[1]; a_[2] += n[2]
        for pts in vfaces:
            n = _norm(pts[0], pts[1], pts[2]) if len(set(pts[:3])) == 3 else _norm(pts[0], pts[2], pts[3])
            if n[2] <= 0.0 and so.alpha >= 0.999: continue                      # back face
            sharp = len(pts) != 4 or not smooth or abs(n[0] * 0) > 1
            vcols = None
            if smooth and len(pts) == 4:
                vcols = []
                for p in pts:
                    a_ = vn[(round(p[0], 1), round(p[1], 1), round(p[2], 1))]; l = math.sqrt(sum(v * v for v in a_)) or 1
                    vcols.append(_shade((a_[0] / l, a_[1] / l, a_[2] / l), base, so, ambient))
            z = sum(p[2] for p in pts) / len(pts)
            polys.append((z, [cam.screen(p) for p in pts], _hex(_shade(n, base, so, ambient)), vcols, so))
    if shadow_y is not None:
        for so in solids:
            sx, sy = cam.screen(cam.view((so.pos[0], shadow_y, so.pos[2])))
            c.drawOval(skia.Rect.MakeLTRB(sx - 170, sy - 26, sx + 170, sy + 26), paint("#000000", 0.45 * so.alpha, blur=22))
    polys.sort(key=lambda e: e[0])
    for z, pts, colr, vcols, so in polys:
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]: p.lineTo(*q)
        p.close()
        if vcols is not None:
            a8 = int(255 * so.alpha)
            cs = [skia.ColorSetARGB(a8, int(v[0] * 255), int(v[1] * 255), int(v[2] * 255)) for v in vcols]
            pos = [skia.Point(*q) for q in pts]
            vx = skia.Vertices(skia.Vertices.VertexMode.kTriangles_VertexMode, [pos[0], pos[1], pos[2], pos[0], pos[2], pos[3]],
                               colors=[cs[0], cs[1], cs[2], cs[0], cs[2], cs[3]])
            avg = _hex([sum(v[i] for v in vcols) / 4 for i in range(3)])
            c.drawPath(p, paint(avg, so.alpha))                            # fill under the gradient (no hairline gaps)
            c.drawVertices(vx, skia.Paint(AntiAlias=True), skia.BlendMode.kDst)
        else:
            c.drawPath(p, paint(colr, so.alpha))
            c.drawPath(p, paint(colr, so.alpha, stroke=1.2))
        if so.edge: c.drawPath(p, paint(so.edge, 0.6 * so.alpha, stroke=2))
        if so.glow > 0: c.drawPath(p, paint(so.rim, so.glow * 0.25, stroke=6, blur=6))


def explode(solids, u, axis=(0, 0, 1), gap=160):
    """spread solids apart along an axis (u 0 = together, 1 = fully exploded), centred on the middle one"""
    n = len(solids); mid = (n - 1) / 2
    for i, so in enumerate(solids):
        d = (i - mid) * gap * u
        so.pos = (so.pos[0] + axis[0] * d, so.pos[1] + axis[1] * d, so.pos[2] + axis[2] * d)
    return solids
