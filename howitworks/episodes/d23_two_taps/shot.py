"""D23 Blender hero scene — why British sinks have two taps.
One scene, several sets far apart (the camera jumps between them on each cut):
  origin  : the sink (white basin, two chrome cross-head taps with red/blue discs, water streams) inside a dark "dollhouse"
            cut-away of an older house: loft tank, copper hot cylinder, pipes (blue mains / murky tank feed / red hot),
            the street main under the ground. Later: one shared mixer spout, murky water flowing BACK up the mains pipe
            (signature), then a modern combi boiler + mixer tap.
  x = 12  : exploded labelled stack (hook 1.0-1.9 s) built from collection instances of the real parts.
  x = -24 : grid of 12 two-tap sinks ("so many British sinks", hook 1.9-2.5 s).
  x = 36  : the ending: two-tap sink vs mixer sink side by side.
Driven per frame from episode time t (frame i -> t = i/30) and timings.json. Writes shot/NNNN.png + shot/track.json.
Run:  BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py   |   bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]

# phrase map: 0 why do so many british sinks | 1 have two taps? | 2 it's not tradition. | 3 it's the loft. | 4 in older homes,
# 5 the cold tap comes straight from the mains. | 6 hot water starts in a tank in the loft, | 7 then heats up in a cylinder.
# 8 that tank water isn't for drinking, | 9 so rules kept it away from the mains. | 10 one shared spout
# 11 could let tank water flow back | 12 into the drinking water. | 13 new homes heat water on demand,
# 14 so mixer taps are normal now. | 15 two taps: | 16 genius or annoying? | 17 tell me in the comments.
STK0 = 1.0; GRD0 = 1.9; D0 = p0(2) - 0.06; LOFTW = wt(3, 2); E0 = p0(4) - 0.12; STRW = kw(5); MAINSW = wt(5, 7)
F0 = p0(6) - 0.12; TANKW = kw(6); CYLW = kw(7); G0 = p0(8) - 0.12; H0 = p0(10) - 0.12; SPOUTW = wt(10, 1)
FLOWW = kw(11); DRINKW = kw(12); I0 = p0(13) - 0.12; DEMW = kw(13); MIXW = kw(14); J0 = p0(15) - 0.12
CTA0 = p1(17) + 0.15
RANGES = [(0.0, G0 + 0.05), (H0 - 0.05, DUR + 0.05)]     # G0..H0 = the flat white rule card (2D only)
FRAMES = [i for i in range(int(DUR * 30) + 1) if any(a <= i / 30 <= b for a, b in RANGES)]


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def prog(t, t0, d): return clamp((t - t0) / d)
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)


sc = bl.reset()
sc.cycles.transparent_max_bounces = 16
sc.render.film_transparent = False


def new_col(name, parent=None):
    c = bpy.data.collections.new(name); (parent or sc.collection).children.link(c); return c


def put(o, col):
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o); return o


def mat(name, color, rough=0.4, metal=0.0, coat=0.0, emit=None, es=0.0):
    m = bl.mat_basic(name, color, rough=rough, metal=metal, coat=coat, emit=emit or (0, 0, 0), emit_str=es)
    b = m.node_tree.nodes["Principled BSDF"]
    return m, b.inputs["Emission Strength"]


M_CER, _ = mat("ceramic", (0.93, 0.93, 0.91), rough=0.1, coat=0.7)
M_CHR, _ = mat("chrome", (0.92, 0.92, 0.95), rough=0.07, metal=1.0)
M_CNT, _ = mat("counter", (0.045, 0.047, 0.055), rough=0.28)
M_WALL, _ = mat("wall", (0.05, 0.058, 0.075), rough=0.85)
M_SLAB, _ = mat("slab", (0.10, 0.105, 0.12), rough=0.6)
M_EDGE, E_EDGE = mat("edge", (0.1, 0.1, 0.1), emit=(1.0, 0.72, 0.45), es=2.2)
M_EARTH, _ = mat("earth", (0.06, 0.045, 0.035), rough=0.95)
M_TANK, _ = mat("tank", (0.20, 0.27, 0.33), rough=0.45)
M_TW, E_TW = mat("tankwater", (0.10, 0.16, 0.13), rough=0.05, emit=(0.45, 0.62, 0.42), es=0.6)
M_CU, _ = mat("copper", (0.95, 0.52, 0.32), rough=0.22, metal=1.0)
M_CYLG, E_CYLG = mat("cylglow", (0.95, 0.52, 0.32), rough=0.22, metal=0.6, emit=(1.0, 0.42, 0.12), es=0.0)
M_RED, _ = mat("red", (0.85, 0.08, 0.07), rough=0.25, coat=0.5, emit=(1.0, 0.1, 0.06), es=0.6)
M_BLUE, _ = mat("blue", (0.07, 0.35, 0.95), rough=0.25, coat=0.5, emit=(0.1, 0.45, 1.0), es=0.6)
M_PMAINS, E_PMAINS = mat("p_mains", (0.05, 0.25, 0.7), rough=0.3, emit=(0.15, 0.55, 1.0), es=0.5)
M_PTANK, E_PTANK = mat("p_tank", (0.2, 0.25, 0.2), rough=0.3, emit=(0.5, 0.68, 0.42), es=0.35)
M_PHOT, E_PHOT = mat("p_hot", (0.6, 0.08, 0.05), rough=0.3, emit=(1.0, 0.25, 0.08), es=0.5)
M_DIRTY, E_DIRTY = mat("p_dirty", (0.25, 0.17, 0.06), rough=0.3, emit=(0.55, 0.36, 0.08), es=1.3)
M_PUL_B, _ = mat("pul_b", (1, 1, 1), emit=(0.55, 0.85, 1.0), es=14.0)
M_PUL_T, _ = mat("pul_t", (1, 1, 1), emit=(0.7, 0.9, 0.55), es=10.0)
M_PUL_H, _ = mat("pul_h", (1, 1, 1), emit=(1.0, 0.55, 0.25), es=14.0)
M_PUL_D, _ = mat("pul_d", (0.5, 0.35, 0.1), emit=(0.8, 0.5, 0.12), es=5.0)
M_WATER = bl.mat_glass("water", (0.86, 0.95, 1.0), 0.02)
M_HWATER = bl.mat_glass("hwater", (1.0, 0.9, 0.82), 0.02)
M_PLATE, _ = mat("plate", (0.035, 0.04, 0.05), rough=0.3)
M_PEDGE, E_PEDGE = mat("pedge", (0.1, 0.1, 0.1), emit=(0.35, 0.65, 1.0), es=5.0)
M_BOIL, E_BOIL = mat("boiler", (0.9, 0.9, 0.9), rough=0.25, coat=0.4)
M_BLED, E_BLED = mat("boiler_led", (0.1, 0.1, 0.1), emit=(0.2, 1.0, 0.45), es=6.0)
M_FLOOR, _ = mat("floor", (0.03, 0.033, 0.04), rough=0.35)


def tube(name, pts, r, m, col, res=10):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4
    c.use_fill_caps = True; s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
    for k, p in enumerate(pts): s.points[k].co = (*p, 1)
    o = bpy.data.objects.new(name, c); col.objects.link(o); c.materials.append(m); return o


def polyline(pts):
    vs = [Vector(p) for p in pts]; L = [0.0]
    for a, b in zip(vs, vs[1:]): L.append(L[-1] + (b - a).length)
    return vs, L


def along(pl, u):
    vs, L = pl; d = clamp(u) * L[-1]
    for k in range(len(vs) - 1):
        if d <= L[k + 1] or k == len(vs) - 2:
            seg = max(1e-6, L[k + 1] - L[k]); return vs[k].lerp(vs[k + 1], clamp((d - L[k]) / seg))


def sphere(name, r, m, col):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=16, ring_count=8); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return put(o, col)


def bx(name, loc, dims, m, col, bevel=0.01):
    o = bl.box(name, (0, 0, 0), dims, bevel); o.location = loc; bl.assign(o, m); return put(o, col)


def cy(name, loc, r, d, m, col, rot=(0, 0, 0), verts=48):
    o = bl.cylinder(name, loc, r, d, rot, verts); bl.assign(o, m); return put(o, col)


# ---------------- the sink (collections, so the grid / stack / ending can instance them) ----------------
C_ALL = new_col("SINKALL"); C_CNT = new_col("CNT", C_ALL); C_BASIN = new_col("BASIN", C_ALL); C_TAPH = new_col("TAPH", C_ALL); C_TAPC = new_col("TAPC", C_ALL)
C_MIX = new_col("MIX")
C_SINK2 = new_col("SINKMIX"); C_SINK2.children.link(C_BASIN); C_SINK2.children.link(C_MIX)
cnt = bx("counter", (0, 0.1, 0.9), (1.5, 0.66, 0.06), M_CNT, C_CNT, 0.01)
C_SINK2.children.link(C_CNT)

basin = bx("basin", (0, -0.02, 1.0), (0.6, 0.44, 0.16), M_CER, C_BASIN, 0.05)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=64, ring_count=32, location=(0, -0.03, 1.08))
inner = bpy.context.object; inner.scale = (0.25, 0.17, 0.14)
bpy.context.view_layer.objects.active = basin
basin.modifiers["bevel"].limit_method = "ANGLE"
bm = basin.modifiers.new("hole", "BOOLEAN"); bm.object = inner; bm.operation = "DIFFERENCE"; bm.solver = "EXACT"
bpy.context.view_layer.objects.active = basin
for mn in ("bevel", "hole"): bpy.ops.object.modifier_apply(modifier=mn)
bpy.data.objects.remove(inner)
for p in basin.data.polygons: p.use_smooth = True
basin.data.shade_auto_smooth(angle=0.6) if hasattr(basin.data, "shade_auto_smooth") else None
drain = cy("drain", (0, -0.02, 0.935), 0.03, 0.005, M_CHR, C_BASIN)


def make_tap(prefix, x, disc_m, col):
    parts = []
    parts.append(cy(prefix + "_base", (x, 0.27, 0.94), 0.034, 0.02, M_CHR, col))
    parts.append(cy(prefix + "_body", (x, 0.27, 1.02), 0.022, 0.15, M_CHR, col))
    parts.append(cy(prefix + "_cap", (x, 0.27, 1.105), 0.03, 0.03, M_CHR, col))
    for a in (0, math.pi / 2):
        parts.append(bx(prefix + f"_h{a:.1f}", (x, 0.27, 1.13), (0.085, 0.016, 0.016), M_CHR, col, 0.006))
        parts[-1].rotation_euler = (0, 0, a + math.pi / 4)
    parts.append(cy(prefix + "_disc", (x, 0.27, 1.145), 0.021, 0.012, disc_m, col))
    sp = tube(prefix + "_spout", [(x, 0.27, 1.06), (x, 0.2, 1.09), (x, 0.12, 1.085), (x, 0.09, 1.05)], 0.014, M_CHR, col)
    parts.append(sp)
    return parts


TAPH = make_tap("taph", -0.15, M_RED, C_TAPH)          # UK: hot on the left
TAPC = make_tap("tapc", 0.15, M_BLUE, C_TAPC)
STREAM_H = cy("stream_h", (-0.15, 0.09, 0.99), 0.009, 0.12, M_HWATER, C_TAPH, verts=16)
STREAM_C = cy("stream_c", (0.15, 0.09, 0.99), 0.009, 0.12, M_WATER, C_TAPC, verts=16)
# mixer: one shared spout (single lever)
MIXP = [cy("mix_base", (0, 0.27, 0.94), 0.04, 0.02, M_CHR, C_MIX), cy("mix_body", (0, 0.27, 1.06), 0.03, 0.22, M_CHR, C_MIX),
        tube("mix_spout", [(0, 0.27, 1.15), (0, 0.18, 1.2), (0, 0.08, 1.17), (0, 0.04, 1.11)], 0.016, M_CHR, C_MIX),
        bx("mix_lever", (0, 0.31, 1.18), (0.02, 0.12, 0.02), M_CHR, C_MIX, 0.006)]
MIXP[-1].rotation_euler = (0.5, 0, 0)
MIXP.append(cy("mix_dot_r", (-0.012, 0.27, 1.172), 0.008, 0.004, M_RED, C_MIX, verts=16))
MIXP.append(cy("mix_dot_b", (0.012, 0.27, 1.172), 0.008, 0.004, M_BLUE, C_MIX, verts=16))
STREAM_M = cy("stream_m", (0, 0.04, 1.02), 0.01, 0.17, M_WATER, C_MIX, verts=16)
for c_, off in ((C_ALL, (0, 0.1, 1.0)), (C_BASIN, (0, -0.02, 1.0)), (C_TAPH, (-0.15, 0.27, 1.03)), (C_TAPC, (0.15, 0.27, 1.03)),
                (C_SINK2, (0, 0.1, 1.0)), (C_MIX, (0, 0.27, 1.05)), (C_CNT, (0, 0.1, 0.9))):
    c_.instance_offset = off

# ---------------- the house cut-away (older home) ----------------
C_HOUSE = new_col("HOUSE")
bx("earth", (0.4, 0.75, -0.75), (8.0, 0.4, 1.3), M_EARTH, C_HOUSE, 0)
bx("ground", (0.4, 0.4, -0.06), (8.0, 1.2, 0.12), M_SLAB, C_HOUSE, 0)
bx("backwall", (0, 0.62, 1.9), (4.6, 0.06, 3.8), M_WALL, C_HOUSE, 0)
for z in (2.0, 3.8):
    bx(f"slab{z}", (0, 0.2, z - 0.06), (4.6, 0.9, 0.12), M_SLAB, C_HOUSE, 0)
    bx(f"slabedge{z}", (0, -0.25, z), (4.6, 0.015, 0.015), M_EDGE, C_HOUSE, 0)
for x in (-2.3, 2.3):
    bx(f"wall{x}", (x, 0.2, 1.9), (0.12, 0.9, 3.8), M_SLAB, C_HOUSE, 0)
    bx(f"walledge{x}", (x, -0.25, 1.9), (0.015, 0.015, 3.8), M_EDGE, C_HOUSE, 0)
for sgn in (-1, 1):                                      # pitched roof
    L_ = math.hypot(2.5, 1.6)
    r = bx(f"roof{sgn}", (sgn * 1.25, 0.2, 4.6), (L_ + 0.2, 0.9, 0.1), M_SLAB, C_HOUSE, 0)
    r.rotation_euler = (0, sgn * math.atan2(1.6, 2.5), 0)
    e = bx(f"roofedge{sgn}", (sgn * 1.25, -0.25, 4.62), (L_ + 0.2, 0.015, 0.015), M_EDGE, C_HOUSE, 0)
    e.rotation_euler = r.rotation_euler
gable = bpy.data.meshes.new("gable"); gable.from_pydata([(-2.3, 0.62, 3.8), (2.3, 0.62, 3.8), (0, 0.62, 5.3)], [], [(0, 1, 2)])
go = bpy.data.objects.new("gable", gable); C_HOUSE.objects.link(go); go.data.materials.append(M_WALL)
C_OLD = new_col("OLD")                                   # parts that leave in the modern home
TANK = bx("tank", (0.75, 0.2, 4.15), (1.0, 0.62, 0.62), M_TANK, C_OLD, 0.03)
tin = bl.box("tank_in", (0.75, 0.2, 4.3), (0.92, 0.54, 0.62), 0.0)
bm = TANK.modifiers.new("hole", "BOOLEAN"); bm.object = tin; bm.operation = "DIFFERENCE"
bpy.context.view_layer.objects.active = TANK; bpy.ops.object.modifier_apply(modifier="hole"); bpy.data.objects.remove(tin)
TWATER = bx("tank_water", (0.75, 0.2, 4.33), (0.92, 0.54, 0.01), M_TW, C_OLD, 0)
CYL = cy("cyl", (-1.05, 0.2, 2.6), 0.32, 0.9, M_CYLG, C_OLD)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.32, location=(-1.05, 0.2, 3.05)); dome = bpy.context.object; dome.name = "cyl_dome"
dome.scale = (1, 1, 0.45); bl.assign(dome, M_CYLG); put(dome, C_OLD)
for p in dome.data.polygons: p.use_smooth = True
for k in range(4):
    cy(f"cyl_band{k}", (-1.05, 0.2, 2.25 + 0.24 * k), 0.326, 0.02, M_CU, C_OLD)
C_PIPES = new_col("PIPES")
PATH_MAINS = [(3.6, 0.3, -0.5), (1.55, 0.3, -0.5), (1.55, 0.3, 0.62), (0.15, 0.3, 0.62), (0.15, 0.3, 0.92)]
PATH_RISE = [(1.55, 0.3, 0.62), (1.55, 0.3, 4.62), (1.1, 0.3, 4.62), (1.1, 0.3, 4.45)]
PATH_FEED = [(0.45, 0.3, 3.86), (0.45, 0.3, 3.5), (-0.5, 0.3, 3.5), (-0.5, 0.3, 2.3), (-0.75, 0.3, 2.3)]
PATH_HOT = [(-1.05, 0.3, 3.18), (-1.05, 0.3, 3.4), (-1.65, 0.3, 3.4), (-1.65, 0.3, 0.7), (-0.15, 0.3, 0.7), (-0.15, 0.3, 0.92)]
PATH_BACK = list(reversed(PATH_MAINS))                   # the signature: tank water runs back toward the street
PIPE_M = tube("pipe_mains", PATH_MAINS, 0.035, M_PMAINS, C_PIPES)
PIPE_R = tube("pipe_rise", PATH_RISE, 0.03, M_PMAINS, C_OLD)
PIPE_F = tube("pipe_feed", PATH_FEED, 0.03, M_PTANK, C_OLD)
PIPE_H = tube("pipe_hot", PATH_HOT, 0.035, M_PHOT, C_OLD)
DIRTY = tube("pipe_dirty", PATH_MAINS, 0.05, M_DIRTY, C_PIPES)
MAINRD = cy("street_main", (3.75, 0.3, -0.5), 0.16, 1.6, M_PMAINS, C_PIPES, rot=(math.pi / 2, 0, 0))
PL = {k: polyline(v) for k, v in (("mains", PATH_MAINS), ("rise", PATH_RISE), ("feed", PATH_FEED), ("hot", PATH_HOT),
                                   ("back", PATH_BACK))}
# modern home: combi boiler on the wall, fed straight from the mains
C_NEW = new_col("NEW")
BOIL = bx("boiler", (1.1, 0.42, 1.55), (0.5, 0.28, 0.7), M_BOIL, C_NEW, 0.04)
bx("boiler_led", (1.1, 0.275, 1.38), (0.12, 0.01, 0.025), M_BLED, C_NEW, 0.004)
PATH_CIN = [(1.55, 0.3, 0.62), (1.55, 0.3, 1.05), (1.25, 0.3, 1.05), (1.25, 0.3, 1.2)]
PATH_COUT = [(0.95, 0.3, 1.2), (0.95, 0.3, 0.76), (0.0, 0.3, 0.76), (0.0, 0.3, 0.92)]
PIPE_CIN = tube("pipe_cin", PATH_CIN, 0.03, M_PMAINS, C_NEW)
PIPE_COUT = tube("pipe_cout", PATH_COUT, 0.035, M_PHOT, C_NEW)
PL["cin"] = polyline(PATH_CIN); PL["cout"] = polyline(PATH_COUT)
# the house set has its own copy of the sink (instance of SINKALL / SINKMIX at the origin)
def inst(name, col, loc, scale=1.0, rotz=0.0):
    e = bpy.data.objects.new(name, None); e.instance_type = "COLLECTION"; e.instance_collection = col
    e.location = Vector(loc) + Vector(col.instance_offset); e.scale = (scale,) * 3; e.rotation_euler = (0, 0, rotz)
    sc.collection.objects.link(e); return e


# exclude the source collections from direct rendering; everything is shown through instances
for c_ in (C_ALL, C_MIX, C_SINK2, C_BASIN, C_CNT, C_TAPH, C_TAPC):
    def _lc(lc, nm):
        if lc.name == nm: return lc
        for ch in lc.children:
            r_ = _lc(ch, nm)
            if r_: return r_
    l_ = _lc(sc.view_layers[0].layer_collection, c_.name)
    if l_: l_.exclude = True
HS_BASE = [inst("house_cnt", C_CNT, (0, 0, 0)), inst("house_basin", C_BASIN, (0, 0, 0))]
HS_TH = inst("house_taph", C_TAPH, (0, 0, 0)); HS_TC = inst("house_tapc", C_TAPC, (0, 0, 0))
HS_MIX = inst("house_mix", C_MIX, (0, 0, 0))

# pulses (little glowing beads running along the pipes)
C_PUL = new_col("PULSES")
PUL = {k: [sphere(f"pul_{k}{j}", r_, m_, C_PUL) for j in range(n_)]
       for k, (n_, r_, m_) in dict(mains=(7, 0.045, M_PUL_B), rise=(7, 0.04, M_PUL_B), feed=(5, 0.04, M_PUL_T),
                                   hot=(8, 0.045, M_PUL_H), back=(8, 0.06, M_PUL_D), cin=(3, 0.04, M_PUL_B),
                                   cout=(4, 0.045, M_PUL_H)).items()}

# ---------------- exploded stack (x = 12) ----------------
SX = Vector((12, 0, 0))
STACK = [("tank", None), ("cyl", None), ("taph", C_TAPH), ("tapc", C_TAPC), ("basin", C_BASIN), ("mains", None)]
C_STK = new_col("STACK")
PLATES = []
for k in range(6):
    pz = SX + Vector((0, 0, 0.0))
    pl_ = bx(f"plate{k}", (0, 0, 0), (1.25, 0.85, 0.035), M_PLATE, C_STK, 0.02)
    ed = bx(f"pedge{k}", (0, 0, 0), (1.27, 0.87, 0.012), M_PEDGE, C_STK, 0.02); ed.parent = pl_
    PLATES.append(pl_)
def stack_item(k):
    nm, col_ = STACK[k]
    if col_ is not None:
        e = bpy.data.objects.new(f"stk_{nm}", None); e.instance_type = "COLLECTION"; e.instance_collection = col_
        sc.collection.objects.link(e); s_ = {"taph": 2.6, "tapc": 2.6, "basin": 1.6}[nm]; e.scale = (s_,) * 3
        e.location = (0, 0, {"taph": 0.0, "tapc": 0.0, "basin": 0.21}[nm]); e.parent = PLATES[k]; return e
    if nm == "tank":
        o = bx("stk_tank", (0, 0, 0.27), (0.8, 0.5, 0.5), M_TANK, C_STK, 0.03)
        bx("stk_tw", (0, 0, 0.22), (0.74, 0.44, 0.01), M_TW, C_STK, 0).parent = o
    elif nm == "cyl":
        o = cy("stk_cyl", (0, 0, 0.3), 0.24, 0.56, M_CU, C_STK)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.24, location=(0, 0, 0.28)); d_ = bpy.context.object
        d_.scale = (1, 1, 0.45); bl.assign(d_, M_CU); put(d_, C_STK); d_.parent = o
    else:
        o = cy("stk_mains", (0, 0, 0.1), 0.07, 0.95, M_PMAINS, C_STK, rot=(0, math.pi / 2, 0))
    o.parent = PLATES[k]; return o
STK_ITEMS = [stack_item(k) for k in range(6)]
bx("stk_floor", tuple(SX + Vector((0, 0, -0.3))), (14, 14, 0.02), M_FLOOR, C_STK, 0)

# ---------------- grid of sinks (x = -24) ----------------
GX = Vector((-24, 0, 0))
GRID = []
for r_ in range(4):
    for c_ in range(3):
        GRID.append(inst(f"grid{r_}{c_}", C_ALL, tuple(GX + Vector(((c_ - 1) * 1.75, r_ * 1.0, 0.0)))))
bx("grid_floor", tuple(GX + Vector((0, 1.5, 0.86))), (14, 14, 0.02), M_FLOOR, sc.collection, 0)

# ---------------- ending: two taps vs mixer (x = 36) ----------------
JX = Vector((36, 0, 0))
C_JL = bpy.data.collections.new("JL"); C_JR = bpy.data.collections.new("JR")
for c_ in (C_BASIN, C_TAPH, C_TAPC): C_JL.children.link(c_)
for c_ in (C_BASIN, C_MIX): C_JR.children.link(c_)
C_JL.instance_offset = C_JR.instance_offset = (0, 0.1, 1.0)
J_L = inst("end_taps", C_JL, tuple(JX + Vector((-0.42, 0, 0))))
J_R = inst("end_mix", C_JR, tuple(JX + Vector((0.42, 0, 0))))
bx("end_counter", tuple(JX + Vector((0, 0.1, 0.9))), (2.6, 0.66, 0.06), M_CNT, sc.collection, 0.01)
bx("end_wall", tuple(JX + Vector((0, 0.6, 1.4))), (6, 0.05, 3), M_WALL, sc.collection, 0)
bx("end_div", tuple(JX + Vector((0, 0.3, 1.2))), (0.012, 0.5, 1.2), M_PEDGE, sc.collection, 0)

# ---------------- lights + camera ----------------
bl.area_light((2.2, -3.0, 3.6), (0, 0, 1.2), 380, 3.0)
bl.area_light((-3.0, 2.0, 2.6), (0, 0, 1.0), 260, 1.5, (0.55, 0.75, 1.0))
bl.area_light((0.0, -5.0, 6.5), (0, 0.4, 2.4), 900, 6.0)
for base in (SX, GX, JX):
    bl.area_light(tuple(base + Vector((2.2, -3.0, 3.8))), tuple(base + Vector((0, 0, 1.2))), 520, 3.0)
    bl.area_light(tuple(base + Vector((-3.0, 2.0, 2.8))), tuple(base + Vector((0, 0, 1.0))), 380, 1.5, (0.55, 0.75, 1.0))
for L_ in [o for o in bpy.data.objects if o.type == "LIGHT"]: L_.visible_camera = False
cam = bl.camera((0.5, -1.2, 1.4), (0, 0.05, 1.0), lens=50)


def stack_gap(t): return 0.12 + 0.5 * ease(prog(t, STK0, 0.4))


def cam_pose(t):
    """(location, target, lens) per shot"""
    if t < STK0:                                         # A: sink close-up, taps running, slow push + orbit
        u = ease(prog(t, 0, STK0)); a = lerp_(0.6, 0.45, u); d_ = 1.75 - 0.12 * u
        return (Vector((math.sin(a) * d_, -math.cos(a) * d_, 1.62 - 0.05 * u)), Vector((0, 0.06, 1.0)), 40)
    if t < GRD0:                                         # B: exploded stack, slow drift
        u = ease(prog(t, STK0, GRD0 - STK0)); mid = 2.5 * (stack_gap(t) + 0.1) - 0.25
        return (SX + Vector((2.6 - 0.4 * u, -7.4 + 0.4 * u, mid + 2.2)), SX + Vector((0, 0, mid + 0.45)), 56 - 20 * ease(prog(t, STK0, 0.42)))
    if t < D0:                                           # C: grid of sinks, high oblique push
        u = ease(prog(t, GRD0, D0 - GRD0))
        return (GX + Vector((0.5, -2.6 + 0.5 * u, 3.3 - 0.3 * u)), GX + Vector((0, 1.0, 0.95)), 34)
    if t < E0:                                           # D: rise from the sink to the whole house
        u = ease(prog(t, D0, 1.3))
        loc = vlerp((0.45, -1.4, 1.35), (0.25, -11.8, 2.75), u); tg = vlerp((0, 0.1, 1.0), (0.3, 0.3, 2.2), u)
        return (loc, tg, 35)
    if t < F0:                                           # E: lower floor + the street main
        u = ease(prog(t, E0, F0 - E0))
        return (vlerp((1.9, -8.2, 0.9), (1.7, -7.7, 0.9), u), vlerp((1.75, 0.3, -0.35), (1.6, 0.3, -0.3), u), 30)
    if t < G0:                                           # F: loft tank -> cylinder -> hot tap
        u = ease(prog(t, F0, CYLW - F0 + 0.2)); v = ease(prog(t, CYLW, 1.2))
        tg = vlerp(vlerp((0.1, 0.3, 3.6), (-0.6, 0.3, 2.3), u), (-0.5, 0.3, 1.3), v)
        return (tg + Vector((0.5, -7.0 - 1.2 * v, 0.4)), tg, 35)
    if t < H0 + 0.0001 or t < FLOWW - 0.3:               # H1: close on the sink: taps swap for one shared spout
        u = ease(prog(t, H0, 1.0))
        return (vlerp((0.75, -1.5, 1.5), (0.5, -1.35, 1.55), u), Vector((0, 0.12, 1.02)), 40)
    if t < I0:                                           # H2: pull back: tank water runs back up the mains pipe
        u = ease(prog(t, FLOWW - 0.3, 1.2))
        return (vlerp((1.5, -7.4, 0.9), (1.7, -7.9, 0.9), u), vlerp((1.45, 0.3, -0.3), (1.6, 0.3, -0.35), u), 30)
    if t < MIXW - 0.15:                                  # I1: modern home: tank + cylinder go, combi boiler arrives
        u = ease(prog(t, I0, MIXW - I0))
        return (vlerp((0.2, -10.8, 2.55), (0.6, -6.0, 1.5), u), vlerp((0.2, 0.3, 2.2), (0.5, 0.3, 1.1), u), 35)
    if t < J0:                                           # I2: the mixer tap running
        u = ease(prog(t, MIXW - 0.15, J0 - MIXW))
        return (vlerp((-0.75, -1.5, 1.55), (-0.6, -1.35, 1.5), u), Vector((0, 0.1, 1.02)), 40)
    u = ease(prog(t, J0, DUR - J0))                      # J: two taps vs mixer side by side
    return (JX + Vector((0, -3.5 + 0.15 * u, 1.6)), JX + Vector((0, 0.1, 0.88)), 45)


def lerp_(a, b, u): return a + (b - a) * u


def run_beads(key, t, t0, speed=0.55, on=True, gap=None):
    beads = PUL[key]; n = len(beads)
    for j, o in enumerate(beads):
        u = (t - t0) * speed - j / n
        vis = on and t >= t0 and 0 <= (u % 1.0) and u > -1e-3
        if gap is not None: vis = vis and u < gap
        o.hide_render = not vis
        if vis: o.location = along(PL[key], u % 1.0 if gap is None else u)


def apply(t):
    loc, tg, lens = cam_pose(t)
    cam.location = loc; bl.look_at(cam, tg); cam.data.lens = lens
    # stack
    g = stack_gap(t)
    for k, pl_ in enumerate(PLATES):
        pl_.location = SX + Vector((0, 0, (5 - k) * g + (5 - k) * 0.1)); pl_.rotation_euler = (0, 0, 0.35 + 0.15 * (t - STK0))
    # streams run (scale z wobble) — always on in hook / ending
    for s_, ph in ((STREAM_H, 0.0), (STREAM_C, 1.3), (STREAM_M, 2.1)):
        s_.scale = (1 + 0.12 * math.sin(t * 31 + ph), 1 + 0.12 * math.cos(t * 27 + ph), 1)
    # swap: two taps -> one shared spout (H) ; mixer stays for the modern home (I)
    swap = ease(prog(t, H0 + 0.1, SPOUTW + 0.25 - H0)) if H0 <= t < J0 else 0.0
    for h_ in (HS_TH, HS_TC):
        h_.hide_render = swap > 0.98; h_.scale = (1, 1, max(0.02, 1 - swap))
    HS_MIX.hide_render = swap < 0.02
    HS_MIX.scale = (1, 1, max(0.02, swap))
    STREAM_M.hide_render = not ((SPOUTW + 0.3 <= t < FLOWW + 0.2) or t >= MIXW - 0.2 or t < H0)
    # modern home: old parts shrink away, boiler arrives
    gone = ease(prog(t, I0 + 0.05, 0.6)) if t >= I0 else 0.0
    for o in C_OLD.objects:
        if o.type == "CURVE": o.hide_render = gone > 0.3
        else:
            o.hide_render = gone > 0.97
            o.scale = ((1 - gone), (1 - gone), (0.45 if o is dome else 1.0) * (1 - gone))
    arr = ease(prog(t, DEMW - 0.3, 0.45)) if t >= I0 else 0.0
    for o in C_NEW.objects: o.hide_render = arr < 0.02
    BOIL.scale = (max(0.02, arr),) * 3
    # glows
    E_TW.default_value = 0.6 + 2.2 * math.exp(-((t - LOFTW - 0.2) / 0.5) ** 2) + 1.8 * math.exp(-((t - TANKW - 0.2) / 0.6) ** 2)
    E_CYLG.default_value = 3.0 * ease(prog(t, CYLW - 0.1, 0.5)) * (1 - ease(prog(t, G0, 0.2))) if t < H0 else 0.0
    E_PMAINS.default_value = 0.5 + 2.5 * math.exp(-((t - MAINSW) / 0.8) ** 2)
    E_PHOT.default_value = 0.5 + (2.0 * ease(prog(t, CYLW + 0.2, 0.5)) if F0 <= t < G0 else 0.0)
    # dirty water flows back up the mains (signature)
    back = ease(prog(t, FLOWW - 0.05, DRINKW + 0.5 - FLOWW)) if FLOWW - 0.1 <= t < I0 else 0.0
    DIRTY.hide_render = back < 0.01
    DIRTY.data.bevel_factor_mapping_start = "SPLINE"; DIRTY.data.bevel_factor_mapping_end = "SPLINE"
    DIRTY.data.bevel_factor_start = 1.0 - max(0.01, back); DIRTY.data.bevel_factor_end = 1.0
    # beads
    run_beads("mains", t, STRW - 0.4, 0.5, on=E0 <= t < F0)
    run_beads("rise", t, TANKW - 0.6, 0.45, on=F0 <= t < TANKW + 0.9)
    run_beads("feed", t, TANKW + 0.3, 0.55, on=F0 <= t < G0)
    run_beads("hot", t, CYLW + 0.1, 0.6, on=CYLW - 0.2 <= t < G0)
    run_beads("back", t, FLOWW - 0.05, 0.42, on=FLOWW - 0.1 <= t < I0)
    run_beads("cin", t, DEMW - 0.1, 0.8, on=DEMW - 0.2 <= t < J0)
    run_beads("cout", t, DEMW + 0.2, 0.8, on=DEMW <= t < J0)


TRACK_PTS = {**{f"plate{k}": (lambda k=k: PLATES[k].matrix_world @ Vector((0.62, 0, 0.0))) for k in range(6)},
             **{f"plateL{k}": (lambda k=k: PLATES[k].matrix_world @ Vector((-0.62, 0, 0.0))) for k in range(6)},
             "taph": lambda: Vector((-0.15, 0.27, 1.15)), "tapc": lambda: Vector((0.15, 0.27, 1.15)),
             "tank": lambda: Vector((0.75, -0.1, 4.45)), "cyl": lambda: Vector((-1.05, -0.12, 2.75)),
             "mains_st": lambda: Vector((3.4, 0.3, -0.5)), "mains_mid": lambda: Vector((1.55, 0.3, 0.1)),
             "sink": lambda: Vector((0, 0.0, 1.1)), "mix": lambda: Vector((0, 0.2, 1.2)),
             "boiler": lambda: Vector((1.1, 0.28, 1.75)), "back_head": lambda: along(PL["back"], DIRTY_U[0]),
             "endL": lambda: JX + Vector((-0.42, 0.27, 1.2)), "endR": lambda: JX + Vector((0.42, 0.27, 1.25))}
DIRTY_U = [0.0]


def track_all():
    out = {}
    for i in range(int(DUR * 30) + 1):
        t = i / 30; apply(t); DIRTY_U[0] = 1.0 - DIRTY.data.bevel_factor_start if not DIRTY.hide_render else 0.0
        bpy.context.view_layer.update(); d = {}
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
