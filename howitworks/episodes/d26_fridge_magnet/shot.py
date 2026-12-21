"""D26 Blender hero scene — why magnets stick to fridges.
One scene, several sets far apart (the camera jumps between them on each cut):
  origin  : white fridge door + chrome handle; the red horseshoe magnet flies in and SNAPS on        [hook A]
  x = 30  : soda can (plain aluminium, teal band, no brand); the magnet touches it and slides off     [hook B, I]
  x = 60  : exploded labelled door stack: paint / steel / foam / plastic liner                        [C]
  x = 100 : inside the steel: a slab of grains, each with a glowing arrow (magnetic zone) pointing at random; the magnet
            comes down, the arrows flip in a wave to line up, the slab glows and the magnet is pulled down    [D, E, F, G]
  x = -60 : a fridge door covered in magnets (CTA ending)                                             [J]
Frame i -> t = i/30, everything timed from timings.json. Writes shot/NNNN.png + shot/track.json.
Run:  BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py   |   bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy, bmesh
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]

# phrase map: 0 this magnet grabs your fridge, | 1 but ignores a soda can. | 2 it's not just metal. | 3 the steel is full
# of tiny magnets. | 4 inside the steel, | 5 tiny magnetic zones all point random ways. | 6 so they cancel out, | 7 and the
# door isn't a magnet. | 8 bring a magnet close, | 9 and the zones flip to line up. | 10 now the door is a magnet too, |
# 11 and pulls back. | 12 a soda can is aluminum, | 13 with no zones to flip, | 14 so the magnet slides off. |
# 15 fridge covered in magnets: | 16 yes or no? | 17 tell me in the comments.
B0 = p0(1) - 0.08; C0 = p0(2) - 0.08; MAGW = kw(3); D0 = p0(4) - 0.1; ZONW = kw(5); E0 = p0(6) - 0.1; F0 = p0(8) - 0.1
FLIPW = kw(9); G0 = p0(10) - 0.1; TOOW = kw(10); PULLW = kw(11); H0 = p0(12) - 0.12; I0 = p0(14) - 0.1; SLIDEW = kw(14)
J0 = p0(15) - 0.02; CTA0 = p1(17) + 0.15
SNAP = 0.32                                  # the hook magnet hits the door
RANGES = [(0.0, H0 + 0.05), (I0 - 0.05, DUR + 0.05)]     # H0..I0 = the flat white steel-vs-aluminium card (2D only)
FRAMES = [i for i in range(int(DUR * 30) + 1) if any(a <= i / 30 <= b for a, b in RANGES)]


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u * u * u
def prog(t, t0, d): return clamp((t - t0) / d)
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def lerp_(a, b, u): return a + (b - a) * u
def bump(t, c, w): return math.exp(-((t - c) / w) ** 2)


sc = bl.reset()
sc.cycles.transparent_max_bounces = 16


def new_col(name, parent=None, link=True):
    c = bpy.data.collections.new(name)
    if link: (parent or sc.collection).children.link(c)
    return c


def put(o, col):
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o); return o


def mat(name, color, rough=0.4, metal=0.0, coat=0.0, emit=None, es=0.0, sss=0.0):
    m = bl.mat_basic(name, color, rough=rough, metal=metal, coat=coat, emit=emit or (0, 0, 0), emit_str=es, sss=sss)
    b = m.node_tree.nodes["Principled BSDF"]
    return m, b


def bx(name, loc, dims, m, col, bevel=0.01):
    o = bl.box(name, (0, 0, 0), dims, bevel); o.location = loc; bl.assign(o, m); return put(o, col)


def sphere(name, r, m, col, seg=16, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=max(6, seg // 2), location=loc); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return put(o, col)


def cyl(name, r, h, m, col, loc=(0, 0, 0), rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return put(o, col)


def cone(name, r, h, m, col, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r, radius2=0.0, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return put(o, col)


def lathe(name, prof, m, col, seg=64):
    bm_ = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm_.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(seg):
            bm_.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m); return o


def tube(name, pts, r, m, col):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 6
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for k, p in enumerate(pts): sp.points[k].co = (*p, 1)
    cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); col.objects.link(o); cu.materials.append(m); return o


# ---------------- materials ----------------
M_DOOR, _ = mat("door", (0.74, 0.75, 0.77), rough=0.2, coat=0.9)
M_CHROME, _ = mat("chrome", (0.8, 0.82, 0.86), rough=0.08, metal=1.0)
M_GASKET, _ = mat("gasket", (0.12, 0.12, 0.13), rough=0.6)
M_RED, _ = mat("magnet_red", (0.75, 0.03, 0.03), rough=0.22, coat=0.8)
M_POLE, _ = mat("magnet_pole", (0.72, 0.74, 0.78), rough=0.18, metal=1.0)
M_ALU, B_ALU = mat("alu", (0.82, 0.83, 0.86), rough=0.16, metal=1.0)
bl.mat_noise_bump(M_ALU, scale=400.0, strength=0.05)
M_BAND, _ = mat("can_band", (0.02, 0.45, 0.5), rough=0.25, coat=0.7)
M_BAND2, _ = mat("can_band2", (0.95, 0.95, 0.95), rough=0.25, coat=0.7)
M_FLOOR, _ = mat("floor", (0.02, 0.02, 0.025), rough=0.22)
M_COUNTER, _ = mat("counter", (0.05, 0.05, 0.055), rough=0.3, coat=0.3)
M_BACKDROP, _ = mat("backdrop", (0.02, 0.022, 0.03), rough=0.6)
M_PLATE, _ = mat("plate", (0.03, 0.033, 0.045), rough=0.25, coat=0.5)
EDGE_COLS = [(0.9, 0.9, 1.0), (0.25, 0.85, 1.0), (1.0, 0.8, 0.25), (0.75, 0.75, 0.9)]
M_EDGES = [mat(f"pedge{k}", (0.1, 0.1, 0.1), emit=c, es=3.0)[0] for k, c in enumerate(EDGE_COLS)]
M_PAINT, _ = mat("paint", (0.9, 0.9, 0.91), rough=0.15, coat=0.9)
M_STEEL, B_STEEL = mat("steel", (0.75, 0.77, 0.8), rough=0.38, metal=1.0, emit=(0.2, 0.8, 1.0), es=0.0)
bl.mat_noise_bump(M_STEEL, scale=300.0, strength=0.12)
E_STEEL = B_STEEL.inputs["Emission Strength"]
M_FOAM, _ = mat("foam", (0.95, 0.75, 0.25), rough=0.9)
bl.mat_noise_bump(M_FOAM, scale=60.0, strength=0.8)
M_LINER, _ = mat("liner", (0.93, 0.93, 0.92), rough=0.55)
GRAIN_MATS = []
for k, g in enumerate((0.30, 0.36, 0.42, 0.48)):
    m_, b_ = mat(f"grain{k}", (g, g * 1.02, g * 1.08), rough=0.32, metal=1.0, emit=(1.0, 0.12, 0.2), es=0.0)
    bl.mat_noise_bump(m_, scale=180.0, strength=0.1)
    GRAIN_MATS.append((m_, b_.inputs["Emission Strength"]))
M_ARROW, B_ARROW = mat("arrow", (0.05, 0.5, 0.8), rough=0.3, emit=(0.1, 0.75, 1.0), es=3.0)
E_ARROW = B_ARROW.inputs["Emission Strength"]
M_ARROWS, _ = mat("arrow_small", (0.2, 0.8, 1.0), rough=0.3, emit=(0.2, 0.85, 1.0), es=4.0)
MAG_COLS = [(0.95, 0.75, 0.1), (0.1, 0.45, 0.95), (0.1, 0.7, 0.35), (0.95, 0.35, 0.55), (0.95, 0.45, 0.1), (0.5, 0.3, 0.9), (0.1, 0.7, 0.75)]
M_MAGS = [mat(f"fmag{k}", c, rough=0.25, coat=0.8)[0] for k, c in enumerate(MAG_COLS)]
M_NOTE, _ = mat("note", (0.96, 0.95, 0.9), rough=0.7)
M_NOTE2, _ = mat("note2", (1.0, 0.92, 0.45), rough=0.7)


# ---------------- the hero magnet (one object, teleported between sets) ----------------
# local frame: pole faces at z = 0, legs along +z, arc on top; legs separated along x.
C_MAG = new_col("MAGNET")
MAG = bpy.data.objects.new("magnet", None); sc.collection.objects.link(MAG)
MR, LEG, TR = 0.3, 0.45, 0.115
upts = [(-MR, 0, 0.16)] + [(-MR, 0, 0.16 + LEG * k / 6) for k in range(1, 7)]
upts += [(-MR * math.cos(math.pi * k / 24), 0, 0.16 + LEG + MR * math.sin(math.pi * k / 24)) for k in range(1, 24)]
upts += [(MR, 0, 0.16 + LEG - LEG * k / 6) for k in range(0, 7)]
o = tube("mag_u", upts, TR, M_RED, C_MAG); o.parent = MAG
for sx in (-1, 1):
    o = cyl(f"mag_pole{sx}", TR * 1.0, 0.16, M_POLE, C_MAG, loc=(sx * MR, 0, 0.08)); o.parent = MAG
MAG_TIPS = [Vector((-MR, 0, 0)), Vector((MR, 0, 0))]

# ---------------- origin: fridge door ----------------
C_FR = new_col("FRIDGE")


def fridge_door(prefix, base, col, md=None):
    md = md or M_DOOR
    bx(prefix + "_door", tuple(base + Vector((0, 0.2, 0))), (4.6, 0.4, 7.0), md, col, 0.12)
    bx(prefix + "_gasket", tuple(base + Vector((0, 0.42, 0))), (4.5, 0.08, 6.9), M_GASKET, col, 0.03)
    bx(prefix + "_body", tuple(base + Vector((0, 1.6, -0.2))), (4.62, 2.6, 7.6), md, col, 0.12)
    h = cyl(prefix + "_handle", 0.07, 2.6, M_CHROME, col, loc=tuple(base + Vector((1.85, -0.36, 0.4))))
    for dz in (-1.2, 1.2):
        cyl(prefix + f"_hpost{dz}", 0.05, 0.36, M_CHROME, col, loc=tuple(base + Vector((1.85, -0.18, 0.4 + dz))), rot=(math.pi / 2, 0, 0))
    bx(prefix + "_floor", tuple(base + Vector((0, 0, -3.9))), (30, 30, 0.02), M_FLOOR, col, 0)
    bx(prefix + "_wall", tuple(base + Vector((0, 4.0, 0))), (30, 0.1, 14), M_BACKDROP, col, 0)


fridge_door("fr", Vector((0, 0, 0)), C_FR)
# two small round magnets already on the door (context), one holding a note
for k, (x, z, m_) in enumerate(((-1.35, 1.6, M_MAGS[0]), (1.0, -1.3, M_MAGS[1]))):
    cyl(f"fr_disc{k}", 0.2, 0.08, m_, C_FR, loc=(x, -0.04, z), rot=(math.pi / 2, 0, 0))
bx("fr_note", (-1.35, -0.002, 1.05), (0.9, 0.004, 1.2), M_NOTE2, C_FR, 0.002).rotation_euler = (0, 0.06, 0)
DOOR_REST = Vector((0.1, 0.0, 0.35))

# ---------------- x = 30: soda can ----------------
CX = Vector((30, 0, 0))
C_CAN = new_col("CAN")
R_ = 0.62; HC = 2.25
prof = [(0.0, 0.0), (0.42, 0.0), (0.5, 0.03), (0.56, 0.1), (R_, 0.26), (R_, HC - 0.38), (0.55, HC - 0.16), (0.48, HC - 0.06),
        (0.5, HC - 0.03), (0.49, HC), (0.44, HC - 0.02), (0.42, HC - 0.1), (0.0, HC - 0.1)]
CAN = lathe("can", prof, M_ALU, C_CAN, 96); CAN.location = CX
band = lathe("can_band", [(R_ + 0.004, 0.55), (R_ + 0.004, 1.55)], M_BAND, C_CAN, 96); band.location = CX
band2 = lathe("can_band2", [(R_ + 0.006, 1.0), (R_ + 0.006, 1.12)], M_BAND2, C_CAN, 96); band2.location = CX
bx("can_counter", tuple(CX + Vector((0, 0, -0.06))), (30, 30, 0.12), M_COUNTER, C_CAN, 0)
bx("can_wall", tuple(CX + Vector((0, 5.0, 2))), (30, 0.1, 14), M_BACKDROP, C_CAN, 0)

# ---------------- x = 60: exploded door stack ----------------
SX = Vector((60, 0, 0))
C_STK = new_col("STACK")
PLATES = []
PLW, PLD = 1.7, 1.1
LAYERS = [("paint", M_PAINT, 0.03), ("steel", M_STEEL, 0.06), ("foam", M_FOAM, 0.32), ("liner", M_LINER, 0.06)]
for k, (nm, m_, th) in enumerate(LAYERS):
    pl_ = bpy.data.objects.new(f"plate{k}", None); sc.collection.objects.link(pl_); PLATES.append(pl_)
    p_ = bx(f"plate_slab{k}", (0, 0, th / 2), (PLW, PLD, th), m_, C_STK, min(0.012, th / 3)); p_.parent = pl_
    for q, (x, y, w_, h_) in enumerate(((0, PLD / 2, PLW, 0.014), (0, -PLD / 2, PLW, 0.014), (PLW / 2, 0, 0.014, PLD), (-PLW / 2, 0, 0.014, PLD))):
        e_ = bx(f"plate_edge{k}{q}", (x, y, 0.004), (w_, h_, 0.008), M_EDGES[k], C_STK, 0.002); e_.parent = pl_
# tiny arrows on the steel plate (preview of the zones), hidden until "magnets"
STEEL_ARROWS = []
rs = random.Random(7)
for i in range(6):
    for j in range(4):
        a = bpy.data.objects.new(f"sa{i}{j}", None); sc.collection.objects.link(a); a.parent = PLATES[1]
        a.location = (-0.65 + 0.26 * i, -0.36 + 0.24 * j, 0.075); a.rotation_euler = (0, 0, rs.uniform(-math.pi, math.pi))
        s_ = cyl(f"sa_s{i}{j}", 0.016, 0.13, M_ARROWS, C_STK, loc=(-0.03, 0, 0), rot=(0, math.pi / 2, 0)); s_.parent = a
        h_ = cone(f"sa_h{i}{j}", 0.042, 0.08, M_ARROWS, C_STK, loc=(0.07, 0, 0), rot=(0, math.pi / 2, 0)); h_.parent = a
        STEEL_ARROWS.append(a)
bx("stk_floor", tuple(SX + Vector((0, 0, -1.2))), (20, 20, 0.02), M_FLOOR, C_STK, 0)

# ---------------- x = 100: inside the steel (grains + arrows) ----------------
GX = Vector((100, 0, 0))
C_GR = new_col("GRAINS")
NCX, NCY, CS = 11, 8, 0.56
GRAINS = []                        # (arrow empty, base angle, dist from centre, cell)
rg = random.Random(26)
HXW, HYW = NCX * CS / 2, NCY * CS * 0.92 / 2
SEEDS = [((i - (NCX - 1) / 2) * CS + rg.uniform(-0.22, 0.22) * CS, (j - (NCY - 1) / 2) * CS * 0.92 + rg.uniform(-0.22, 0.22) * CS)
         for i in range(NCX) for j in range(NCY)]


def clip(poly, s0, s1):
    mx, my = (s0[0] + s1[0]) / 2, (s0[1] + s1[1]) / 2; nx, ny = s1[0] - s0[0], s1[1] - s0[1]
    f = lambda p: (p[0] - mx) * nx + (p[1] - my) * ny
    out = []
    for k in range(len(poly)):
        a_, b_ = poly[k], poly[(k + 1) % len(poly)]; fa, fb = f(a_), f(b_)
        if fa <= 0: out.append(a_)
        if (fa <= 0) != (fb <= 0):
            u = fa / (fa - fb); out.append((a_[0] + (b_[0] - a_[0]) * u, a_[1] + (b_[1] - a_[1]) * u))
    return out


def grain_mesh(name, poly, h, m_, col):
    cx_ = sum(p[0] for p in poly) / len(poly); cy_ = sum(p[1] for p in poly) / len(poly)
    poly = [(cx_ + (p[0] - cx_) * 0.9, cy_ + (p[1] - cy_) * 0.9) for p in poly]
    bm_ = bmesh.new()
    bot = [bm_.verts.new((p[0] - cx_, p[1] - cy_, -h)) for p in poly]; top = [bm_.verts.new((p[0] - cx_, p[1] - cy_, 0.0)) for p in poly]
    bm_.faces.new(top); bm_.faces.new(list(reversed(bot)))
    for k in range(len(poly)):
        bm_.faces.new((bot[k], bot[(k + 1) % len(poly)], top[(k + 1) % len(poly)], top[k]))
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m_)
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.03; bv.segments = 3; bv.limit_method = "ANGLE"
    for p in me.polygons: p.use_smooth = True
    try: o.modifiers.new("wn", "WEIGHTED_NORMAL")
    except Exception: pass
    o.location = GX + Vector((cx_, cy_, 0.0)); return o, cx_, cy_


for n_, s0 in enumerate(SEEDS):
    if True:
        poly = [(-HXW, -HYW), (HXW, -HYW), (HXW, HYW), (-HXW, HYW)]
        for s1 in SEEDS:
            if s1 is s0 or abs(s1[0] - s0[0]) > 2.5 * CS or abs(s1[1] - s0[1]) > 2.5 * CS: continue
            poly = clip(poly, s0, s1)
        h_ = rg.uniform(0.32, 0.4) + rg.uniform(-0.02, 0.02); m_, _ = GRAIN_MATS[rg.randrange(len(GRAIN_MATS))]
        cell, x, y = grain_mesh(f"g{n_}", poly, h_, m_, C_GR); cell.location.z = rg.uniform(-0.015, 0.015)
        i, j = n_, 0
        a = bpy.data.objects.new(f"ga{i}_{j}", None); sc.collection.objects.link(a)
        a.location = GX + Vector((x, y, 0.05))
        s_ = cyl(f"ga_s{i}{j}", 0.026, 0.24, M_ARROW, C_GR, loc=(-0.05, 0, 0), rot=(0, math.pi / 2, 0)); s_.parent = a
        hd = cone(f"ga_h{i}{j}", 0.07, 0.14, M_ARROW, C_GR, loc=(0.14, 0, 0), rot=(0, math.pi / 2, 0)); hd.parent = a
        ang = rg.uniform(-math.pi, math.pi)
        GRAINS.append([a, ang, math.hypot(x, y * 1.2), cell, rg.uniform(0, 6.28)])
bx("gr_under", tuple(GX + Vector((0, 0, -0.42))), (NCX * CS + 0.2, NCY * CS * 0.92 + 0.2, 0.14), M_PLATE, C_GR, 0.03)
bx("gr_floor", tuple(GX + Vector((0, 0, -1.4))), (40, 40, 0.02), M_FLOOR, C_GR, 0)
MAXD = max(g[2] for g in GRAINS)

# ---------------- x = -60: fridge covered in magnets ----------------
FX = Vector((-60, 0, 0))
C_FM = new_col("FRIDGEMAGS")
M_SS, B_SS = mat("stainless", (0.86, 0.87, 0.89), rough=0.42, metal=1.0)
try: B_SS.inputs["Anisotropic"].default_value = 0.8
except Exception: pass
bl.mat_noise_bump(M_SS, scale=900.0, strength=0.06)
fridge_door("fm", FX, C_FM, M_SS)
rf = random.Random(3)
FMAGS = []
spots = [(-1.5, 2.4), (-0.6, 2.6), (0.4, 2.3), (1.3, 2.6), (-1.7, 1.4), (-0.9, 1.6), (0.0, 1.5), (0.9, 1.3), (-1.4, 0.4),
         (-0.4, 0.6), (0.6, 0.5), (1.4, 0.2), (-1.6, -0.6), (-0.7, -0.4), (0.3, -0.7), (1.2, -0.8), (-1.2, -1.6), (0.0, -1.7), (1.0, -1.8)]
for k, (x, z) in enumerate([]):
    x += rf.uniform(-0.12, 0.12); z += rf.uniform(-0.12, 0.12); m_ = M_MAGS[k % len(M_MAGS)]; kind = k % 4
    if kind == 0: o = cyl(f"fm_m{k}", 0.24, 0.09, m_, C_FM, loc=tuple(FX + Vector((x, -0.045, z))), rot=(math.pi / 2, 0, 0))
    elif kind == 1: o = bx(f"fm_m{k}", tuple(FX + Vector((x, -0.04, z))), (0.48, 0.08, 0.34), m_, C_FM, 0.03); o.rotation_euler = (0, rf.uniform(-0.3, 0.3), 0)
    elif kind == 2: o = sphere(f"fm_m{k}", 0.2, m_, C_FM, 24, loc=tuple(FX + Vector((x, -0.08, z)))); o.scale = (1, 0.45, 1)
    else:
        o = bx(f"fm_n{k}", tuple(FX + Vector((x, -0.003, z - 0.25))), (0.7, 0.004, 0.85), M_NOTE if k % 2 else M_NOTE2, C_FM, 0.002)
        o.rotation_euler = (0, rf.uniform(-0.15, 0.15), 0)
        cyl(f"fm_m{k}", 0.13, 0.08, m_, C_FM, loc=tuple(FX + Vector((x, -0.045, z + 0.1))), rot=(math.pi / 2, 0, 0))
    FMAGS.append(o)

# ---------------- lights + camera ----------------
for base, e1, e2, c2 in ((Vector((0, 0, 0)), 650, 900, (1.0, 0.55, 0.35)), (CX, 520, 900, (0.35, 0.6, 1.0)), (SX, 480, 600, (0.4, 0.75, 1.0)),
                         (GX, 420, 900, (0.3, 0.6, 1.0)), (FX, 650, 900, (1.0, 0.55, 0.35))):
    bl.area_light(tuple(base + Vector((-2.6, -4.2, 3.6))), tuple(base + Vector((0, 0, 0.6))), e1, 3.2, (1.0, 0.96, 0.92))
    bl.area_light(tuple(base + Vector((3.4, 2.4, 2.8))), tuple(base + Vector((0, 0, 0.6))), e2, 1.6, c2)
bl.area_light(tuple(CX + Vector((-3.0, 1.0, 1.5))), tuple(CX + Vector((0, 0, 1.0))), 500, 1.2, (1.0, 0.4, 0.6))
bl.area_light(tuple(GX + Vector((0, 0, 4.0))), tuple(GX), 250, 6.0, (0.9, 0.9, 1.0))
bl.area_light(tuple(FX + Vector((-4.5, -5.0, 3.0))), tuple(FX + Vector((0, 0, 0.8))), 900, 6.0, (1.0, 1.0, 1.0))
for L_ in [o for o in bpy.data.objects if o.type == "LIGHT"]: L_.visible_camera = False
cam = bl.camera((0, -3, 0), (0, 0, 0), lens=34)


def stack_gap(t): return 0.06 + 0.36 * eout(prog(t, C0 - 0.05, 0.35))


def cam_pose(t):
    if t < B0:                                            # A: fridge door, 3/4 close-up, slow push
        u = ease(prog(t, 0, B0))
        return (vlerp((-3.7, -4.3, 1.35), (-3.2, -3.8, 1.2), u), Vector((0.45, 0.0, 0.3)), 32)
    if C0 > t >= B0 + 1.15:                               # B2: low close-up, the magnet drops onto the counter
        u = ease(prog(t, B0 + 1.15, C0 - B0 - 1.15))
        return (CX + vlerp((-2.0, -2.7, 0.6), (-1.8, -2.4, 0.55), u), CX + Vector((-0.6, 0, 0.55)), 30)
    if t < C0:                                            # B: soda can, magnet slides off
        u = ease(prog(t, B0, C0 - B0))
        return (CX + vlerp((-2.4, -4.6, 1.9), (-2.0, -4.0, 1.7), u), CX + Vector((-0.25, 0, 1.0)), 32)
    if t < D0:                                            # C: exploded door stack
        u = ease(prog(t, C0, D0 - C0)); mid = 1.5 * stack_gap(t)
        push = ease(prog(t, MAGW - 0.3, D0 - MAGW + 0.3))
        p_ = SX + Vector((1.9 - 0.3 * u - 0.25 * push, -3.3 + 0.3 * u + 0.45 * push, mid + 1.7 - 0.1 * push))
        return (p_, SX + Vector((0, 0, mid * 0.9 + 0.35 * push)), 34)
    if t < E0:                                            # D: inside the steel, low dolly across the grains
        u = ease(prog(t, D0, E0 - D0))
        return (GX + vlerp((-1.6, -2.6, 1.4), (-0.7, -2.4, 1.25), u), GX + vlerp((-0.4, 0.1, 0.0), (0.2, 0.2, 0.0), u), 30)
    if t < F0:                                            # E: wider, top-down-ish: they cancel out
        u = ease(prog(t, E0, F0 - E0))
        return (GX + vlerp((0.4, -3.2, 3.6), (0.2, -2.9, 3.9), u), GX + Vector((0, 0.15, 0)), 30)
    if t < G0:                                            # F: the magnet comes down, arrows flip (signature)
        u = ease(prog(t, F0, G0 - F0))
        return (GX + vlerp((1.6, -3.9, 2.9), (1.1, -3.4, 2.5), u), GX + Vector((0, 0.1, 0.35)), 30)
    if t < I0:                                            # G: slab glows, magnet yanked down
        u = ease(prog(t, G0, H0 - G0))
        return (GX + vlerp((-1.6, -4.0, 2.1), (-1.2, -3.3, 1.7), u), GX + Vector((0, 0, 0.55)), 32)
    if t < J0:                                            # I: soda can close-up, magnet slides off
        u = ease(prog(t, I0, J0 - I0))
        return (CX + vlerp((-2.3, -3.7, 1.6), (-2.0, -3.3, 1.4), u), CX + Vector((-0.5, 0, 0.9)), 34)
    u = ease(prog(t, J0, DUR - J0))                       # J: fridge covered in magnets
    return (FX + vlerp((-2.6, -6.0, 1.9), (-2.1, -5.2, 1.7), u), FX + Vector((0.1, 0, 0.95)), 34)


def slide_pose(t, t0):
    """magnet touches the can's left side at t0 + 0.25 and slides down + drops off, tumbling"""
    side = CX + Vector((-R_ - 0.005, -0.05, 1.45))
    rot0 = (0, -math.pi / 2, 0)
    if t < t0 + 0.2:
        u = eout(prog(t, t0 - 0.1, 0.3))
        return side + Vector((-0.9 * (1 - u), -0.4 * (1 - u), 0.25 * (1 - u))), rot0
    s = t - (t0 + 0.2)
    z = 0.9 * s + 1.6 * s * s                             # slides down the can, then accelerates (gravity)
    sd = (-0.9 + math.sqrt(0.81 + 4 * 1.6 * 1.0)) / 3.2   # time it reaches the bottom curve (z = 1.0)
    if z < 1.0:
        return side + Vector((-0.12 * s * s, 0, -z)), (0, -math.pi / 2 + 0.35 * s, 0)
    s2 = min(s - sd, 0.42)                                # off the bottom: tips away and lands on the counter
    zz = min(z, 1.0 + 0.6 * s2 + 3.0 * s2 * s2)
    return side + Vector((-0.12 * sd * sd - 0.55 * s2, -0.25 * s2, -min(zz, 1.42))), (1.2 * s2, -math.pi / 2 + 0.35 * sd + 3.4 * s2, 0.5 * s2)


def magnet_pose(t):
    if t < B0:                                            # A: flies in and snaps onto the door
        if t < SNAP:
            u = ein(prog(t, -0.35, SNAP + 0.35))
            p = DOOR_REST + Vector((-1.7 * (1 - u), -0.75 * (1 - u), 0.45 * (1 - u)))
            return p, (math.pi / 2 + 0.5 * (1 - u), math.pi / 2 + 0.35 * (1 - u), 0.2 * (1 - u))
        s = t - SNAP                                      # tiny recoil wobble
        w = 0.06 * math.exp(-s * 9) * math.sin(s * 40)
        return DOOR_REST + Vector((0, -abs(w) * 0.3, 0)), (math.pi / 2 + w, math.pi / 2, 0)
    if t < C0: return slide_pose(t, B0)
    if t < F0: return Vector((0, 0, -50)), (0, 0, 0)       # hidden (below the floor)
    if t < I0:                                            # F/G: over the grains
        hover = GX + Vector((0, 0, 0.95 + 0.04 * math.sin(t * 5)))
        if t < G0:
            u = eout(prog(t, F0, FLIPW - F0 + 0.1))
            return GX + Vector((0, 0, 2.3)).lerp(hover - GX, u), (0, 0, 0)
        u = ein(prog(t, PULLW - 0.3, 0.3))
        p = hover.lerp(GX + Vector((0, 0, 0.11)), u)
        if t > PULLW: s = t - PULLW; p = GX + Vector((0, 0, 0.11 + 0.02 * math.exp(-s * 10) * abs(math.sin(s * 40))))
        return p, (0, 0, 0)
    if t < J0: return slide_pose(t, SLIDEW - 0.45)
    u = ease(prog(t, J0, DUR - J0))                       # J: hovers in front of the stainless door, edging closer
    return FX + Vector((-0.75 + 0.05 * math.sin(t * 1.3), -1.3 + 0.75 * u, 1.25 + 0.06 * math.sin(t * 2.1))), (math.pi / 2 + 0.08 * math.sin(t * 1.7), math.pi / 2, 0.35 - 0.25 * u)


def align(g, t):
    """0 = random, 1 = lined up: a wave spreading out from under the magnet"""
    if t < F0: return 0.0
    return ease(prog(t, FLIPW - 0.25 + 0.55 * g[2] / MAXD, 0.32))


def apply(t):
    loc, tg, lens = cam_pose(t)
    cam.location = loc; bl.look_at(cam, tg); cam.data.lens = lens
    p, r = magnet_pose(t); MAG.location = p; MAG.rotation_euler = r
    MAG.scale = (1.35,) * 3 if t < B0 else (1.0,) * 3
    # stack
    g = stack_gap(t)
    for k, pl_ in enumerate(PLATES):
        lift = 0.45 * eout(prog(t, MAGW - 0.2, 0.4)) if k == 1 else 0.0
        pl_.location = SX + Vector((-0.0, -lift * 0.6, (3 - k) * g * 1.25 + lift)); pl_.rotation_euler = (0, 0, 0.5 + 0.14 * (t - C0))
    sa_on = C0 <= t < D0 + 0.05 and t > MAGW - 0.15
    for a in STEEL_ARROWS:
        for ch in a.children: ch.hide_render = not sa_on
    E_STEEL.default_value = (0.12 * eout(prog(t, MAGW - 0.15, 0.3))) if C0 <= t < D0 + 0.1 else 0.0
    # grains: random arrows with a little jitter; they flip in a wave and the slab glows once lined up
    for gg in GRAINS:
        a, ang, d, cell, ph = gg
        u = align(gg, t); jit = 0.18 * math.sin(t * 3.1 + ph) * (1 - u) + 0.03 * math.sin(t * 6 + ph) * u
        a.rotation_euler = (0, 0, ang * (1 - u) + jit)
    glow = ease(prog(t, TOOW - 0.4, 0.5)) if t >= G0 else 0.0
    for m_, es in GRAIN_MATS:
        es.default_value = 0.45 * glow + (1.6 * bump(t, PULLW + 0.05, 0.12) if t >= G0 else 0.0)
    E_ARROW.default_value = 3.0 + 3.0 * glow + (4.0 * bump(t, FLIPW + 0.3, 0.25) if t >= F0 else 0.0)


TRACK_PTS = {**{f"plateR{k}": (lambda k=k: PLATES[k].matrix_world @ Vector((PLW / 2, 0, 0.03))) for k in range(4)},
             **{f"plateL{k}": (lambda k=k: PLATES[k].matrix_world @ Vector((-PLW / 2, 0, 0.03))) for k in range(4)},
             **{f"plateF{k}": (lambda k=k: PLATES[k].matrix_world @ Vector((0, -PLD / 2, 0.03))) for k in range(4)},
             "mag": lambda: MAG.matrix_world @ Vector((0, 0, 0.16 + LEG + MR)),
             "magtip": lambda: MAG.matrix_world @ Vector((0, 0, 0.0)),
             "door": lambda: DOOR_REST.copy(), "can": lambda: CX + Vector((0, 0, HC)), "canside": lambda: CX + Vector((-R_, 0, 1.0)),
             "canmid": lambda: CX + Vector((0, -R_, 1.05)),
             "grains": lambda: GX.copy(), "g0": lambda: GRAINS[3][0].location.copy(), "g1": lambda: GRAINS[40][0].location.copy(),
             "g2": lambda: GRAINS[70][0].location.copy(), "gl": lambda: GX + Vector((-2.6, -1.8, 0)), "gr": lambda: GX + Vector((2.6, -1.8, 0)),
             "fdoor": lambda: FX + Vector((0, 0, 0.4))}


def track_all():
    out = {}
    for i in range(int(DUR * 30) + 1):
        t = i / 30; apply(t); bpy.context.view_layer.update(); d = {}
        for k, fn in TRACK_PTS.items():
            q = world_to_camera_view(sc, cam, fn()); d[k] = [round(q.x * 1080, 1), round((1 - q.y) * 1920, 1), round(q.z, 2)]
        out[i] = d
    json.dump(out, open(os.path.join(HERE, "shot", "track.json"), "w"))


os.makedirs(os.path.join(HERE, "shot"), exist_ok=True)
if os.environ.get("BL_TEST"):
    od = os.environ.get("BL_OUT", os.path.join(HERE, "shot"))
    for s_ in os.environ["BL_TEST"].split(","):
        i = int(s_); sc.frame_set(i); apply(i / 30)
        sc.render.filepath = os.path.join(od, f"test_{i:04d}.png"); bpy.ops.render.render(write_still=True)
        print("[bl] test frame", i, flush=True)
else:
    track_all(); print("[bl] track.json written", flush=True)
    if os.environ.get("BL_TRACK_ONLY"): sys.exit()
    coarse = FRAMES[::4]; cs = set(coarse)
    order = coarse + [i for i in FRAMES if i not in cs]
    t0 = time.time(); done = 0
    for i in order:
        f = os.path.join(HERE, "shot", f"{i:04d}.png")
        if os.path.exists(f) and os.path.getsize(f) > 0: continue
        sc.frame_set(i); apply(i / 30); sc.render.filepath = f; bpy.ops.render.render(write_still=True); done += 1
        el = time.time() - t0
        print(f"[bl] frame {i} ({done} done)  {el / done:.1f} s/frame", flush=True)
    open(os.path.join(HERE, "shot", "DONE"), "w").write(str(len(FRAMES)))
