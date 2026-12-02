"""Shaded 3D-look hand for the hook-first Shorts (rendered, free). Each finger is a chain of round tubes (round-cone SDF)
lit as real 3D: key light, fill, warm subsurface rim, specular, skin pores, knuckle creases and a glossy nail.
render_hand(t, fingers) -> RGBA numpy image (H, W, 4) of the whole frame; composite it over any background.
Geometry is in frame pixels (1080 x 1920). Fingers are drawn back to front."""
import numpy as np, math

W, H = 1080, 1920
SKIN = np.array([0.93, 0.68, 0.53]); SKIN_D = np.array([0.62, 0.36, 0.26]); SSS = np.array([0.95, 0.35, 0.25])
LIGHT = np.array([-0.45, -0.65, 0.62]); LIGHT /= np.linalg.norm(LIGHT)
RIM = np.array([0.7, 0.35, 0.3]); RIM /= np.linalg.norm(RIM)
_rng = np.random.default_rng(7)


def _noise(h, w, scale, seed):
    r = np.random.default_rng(seed); n = r.random((h // scale + 3, w // scale + 3)).astype(np.float32)
    ys = np.linspace(0, h / scale, h); xs = np.linspace(0, w / scale, w)
    y0 = ys.astype(int); x0 = xs.astype(int); fy = (ys - y0)[:, None]; fx = (xs - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = n[y0][:, x0]; b = n[y0][:, x0 + 1]; c = n[y0 + 1][:, x0]; d = n[y0 + 1][:, x0 + 1]
    return a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy


PORES = None; MOTTLE = None; PGX = None; PGY = None


def _tex():
    global PORES, MOTTLE, PGX, PGY
    if PORES is None:
        PORES = (0.6 * _noise(H, W, 2, 1) + 0.4 * _noise(H, W, 5, 2)).astype(np.float32)
        MOTTLE = (0.6 * _noise(H, W, 60, 3) + 0.4 * _noise(H, W, 25, 4)).astype(np.float32)
        PGY, PGX = np.gradient(PORES)
    return PORES, MOTTLE


def chain(base, angles, lengths, r0, taper):
    """joint points from a base point and absolute angles (deg); radii taper along the chain"""
    pts = [np.array(base, float)]; rad = [r0]
    a = 0.0
    for ang, L in zip(angles, lengths):
        a = ang
        pts.append(pts[-1] + L * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]))
        rad.append(rad[-1] * taper)
    return pts, rad


def _tube_field(px, py, pts, rad, bulge=True):
    """for every pixel: height z of the union of round cones (0 outside), plus the xy offset to the axis and
    the axis parameter info we need for creases/nail"""
    best_z = np.zeros(px.shape, np.float32); nx = np.zeros_like(best_z); ny = np.zeros_like(best_z)
    seg_id = np.full(px.shape, -1, np.int16); seg_t = np.zeros_like(best_z); side = np.zeros_like(best_z)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; ra, rb = rad[i], rad[i + 1]
        ab = b - a; L2 = float(ab @ ab); L = math.sqrt(L2)
        t = np.clip(((px - a[0]) * ab[0] + (py - a[1]) * ab[1]) / L2, 0, 1)
        cx = a[0] + t * ab[0]; cy = a[1] + t * ab[1]
        dx = px - cx; dy = py - cy; d2 = dx * dx + dy * dy
        r = ra + (rb - ra) * t
        # knuckle bulge near the joints
        if bulge: r = r * (1 + 0.10 * np.exp(-((t * L) / (0.35 * ra)) ** 2) + 0.06 * np.exp(-(((1 - t) * L) / (0.35 * rb)) ** 2))
        z = np.sqrt(np.clip(r * r - d2, 0, None)) / r * r       # height above the drawing plane
        upd = z > best_z
        best_z = np.where(upd, z, best_z)
        inv = 1 / np.maximum(r, 1)
        nx = np.where(upd, dx * inv, nx); ny = np.where(upd, dy * inv, ny)
        seg_id = np.where(upd, i, seg_id); seg_t = np.where(upd, t, seg_t)
        # which side of the axis (dorsal = left normal of the direction)
        perp = (-ab[1] * dx + ab[0] * dy) / L
        side = np.where(upd, perp * inv, side)
    return best_z, nx, ny, seg_id, seg_t, side


def render_tubes(pts, rad, box, tone=1.0, nail=True, creases=True, flash=0.0, fade_base=0.0, bulge=True, bump=0.45):
    """RGBA float image of one finger/hand chain inside box (x0,y0,x1,y1); returns (img, alpha, box)"""
    x0, y0, x1, y1 = [int(v) for v in box]
    x0 = max(0, x0); y0 = max(0, y0); x1 = min(W, x1); y1 = min(H, y1)
    if x1 <= x0 or y1 <= y0: return None
    py, px = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    z, nx, ny, sid, st, side = _tube_field(px, py, pts, rad, bulge)
    inside = z > 0
    if not inside.any(): return None
    rr = np.maximum(np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)), 1e-3)
    pores, mottle = _tex(); P = pores[y0:y1, x0:x1]; M = mottle[y0:y1, x0:x1]
    # bump the normal with the pore texture
    gx = PGX[y0:y1, x0:x1]; gy = PGY[y0:y1, x0:x1]
    nxx = nx - gx * bump; nyy = ny - gy * bump; nzz = rr
    n = np.sqrt(nxx ** 2 + nyy ** 2 + nzz ** 2); nxx /= n; nyy /= n; nzz /= n
    lam = np.clip(nxx * LIGHT[0] + nyy * LIGHT[1] + nzz * LIGHT[2], 0, 1)
    rim = np.clip(nxx * RIM[0] + nyy * RIM[1] + nzz * RIM[2], 0, 1) ** 3
    edge = 1 - rr                                                     # 0 centre .. 1 silhouette
    hx = LIGHT + np.array([0, 0, 1.0]); hx /= np.linalg.norm(hx)
    spec = np.clip(nxx * hx[0] + nyy * hx[1] + nzz * hx[2], 0, 1) ** 40 * (0.25 + 0.5 * P)
    base = SKIN[None, None] * (0.92 + 0.16 * M[..., None]) * (0.94 + 0.12 * P[..., None])
    col = base * (0.28 + 0.82 * lam[..., None])
    col = col + SSS[None, None] * (0.22 * edge[..., None] ** 1.6)     # warm light bleeding through the edges
    col = col * (1 - 0.35 * edge[..., None] ** 3) + SKIN_D[None, None] * 0.0
    col = col + np.array([1.0, 0.9, 0.85])[None, None] * (spec[..., None] * 0.55 + rim[..., None] * 0.35)
    if creases:   # skin folds just before each inner joint on the dorsal side
        for j in range(1, len(pts) - 1):
            on = (sid == j - 1) & (st > 0.82) | (sid == j) & (st < 0.12)
            tt = np.where(sid == j - 1, (st - 0.82) / 0.18, 1 + st / 0.12)
            band = np.zeros_like(st)
            for k, off in enumerate((0.35, 0.95, 1.5)):
                band = np.maximum(band, np.exp(-((tt - off) / 0.07) ** 2) * np.clip((-side - 0.25) * 2.5, 0, 1))
            col = col * (1 - 0.2 * (band * on)[..., None])
    if nail:      # glossy nail on the dorsal side of the last segment
        last = len(pts) - 2
        m = (sid == last) & (st > 0.5) & (side < -0.12) & (side > -0.9)
        g = np.clip((st - 0.5) / 0.5, 0, 1)
        nailc = np.array([0.96, 0.76, 0.70]) * (0.45 + 0.6 * lam[..., None]) + np.array([1, 1, 1]) * (spec[..., None] * 2.2)
        a = (m * np.clip((g - 0.02) * 8, 0, 1) * np.clip((-side - 0.12) * 6, 0, 1) * np.clip((0.9 + side) * 6, 0, 1))[..., None]
        col = col * (1 - a * 0.7) + nailc * a * 0.7
    if flash > 0:   # hot glow on the first knuckle
        d = np.sqrt((px - pts[1][0]) ** 2 + (py - pts[1][1]) ** 2)
        col = col + np.array([1.0, 0.75, 0.35])[None, None] * (flash * np.exp(-(d / (rad[1] * 1.3)) ** 2))[..., None]
    col *= tone
    # anti-aliased silhouette: z/r drops to 0 at the edge -> alpha from the distance to the edge in px
    alpha = np.clip(z * 0.9, 0, 1)
    if fade_base > 0:   # let the first part of the chain melt into whatever is under it (finger into palm)
        alpha = alpha * np.clip(np.where(sid == 0, st / fade_base, 1.0), 0, 1)
    return np.clip(col, 0, 1), alpha, (x0, y0, x1, y1)


def composite(dst, layer):
    """dst float RGB (H,W,3); layer from render_tubes"""
    if layer is None: return
    col, a, (x0, y0, x1, y1) = layer
    sub = dst[y0:y1, x0:x1]; a = a[..., None]
    dst[y0:y1, x0:x1] = sub * (1 - a) + col * a


def shadow(dst, pts, rad, dy=40, strength=0.45, blur=28):
    """soft drop shadow of a chain under it"""
    from scipy.ndimage import gaussian_filter
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; m = max(rad) + blur * 2 + dy
    x0, y0 = int(max(0, min(xs) - m)), int(max(0, min(ys) - m)); x1, y1 = int(min(W, max(xs) + m)), int(min(H, max(ys) + m))
    if x1 <= x0 or y1 <= y0: return
    py, px = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    z = _tube_field(px, py - dy, pts, rad)[0]
    s = gaussian_filter((z > 0).astype(np.float32), blur // 2) * strength
    dst[y0:y1, x0:x1] *= (1 - s[..., None])
