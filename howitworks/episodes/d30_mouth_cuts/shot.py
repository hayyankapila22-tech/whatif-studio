"""D30 Blender hero scene — why mouth cuts heal so fast.
One scene, three sets:
 * MOUTH (origin): glossy pink tongue (cut near the front-left), lower teeth arc, pink cheek walls, maroon cavity, spit drops,
   green germ specks drifting (line 2: "not a clean mouth").
 * HAND (x = HX): skin-tone hand palm down on a dark table, a cut on the back: wet red -> dries dark -> crusty scab -> pale scar.
 * MACRO (x = MX mouth slab, x = SX skin slab): tissue blocks with a V-groove cut. Mouth: pink lining, glossy spit film, many
   vessels on the front face, cells slide in and close the groove, protein specks drift down, cells divide. Skin: tan, dry,
   crusty scab cap, few vessels, pale scar ridge at the end.
Frame i -> t = i/30, timed from timings.json. Writes shot/NNNN.png (+ shot/h_NNNN.png = hand camera for the split hook)
+ shot/track.json. Run: BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py | bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]

# phrase map: 0 a mouth cut heals | 1 way faster than a hand cut. | 2 it's not a clean mouth. | 3 it's your spit and your blood.
# 4 on your hand, a cut dries out | 5 into a hard scab. | 6 in your mouth, spit keeps it wet, | 7 so new cells slide across the gap.
# 8 spit also carries proteins | 9 that tell those cells to grow. | 10 and your mouth is packed | 11 with blood vessels.
# 12 so a bitten cheek heals in days, | 13 rarely leaving a scar. | 14 cheek or tongue: which do you bite more? | 15 tell me in the comments.
B0 = 0.95; C0 = wt(1, 3) - 0.08; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = p0(5) - 0.06
H0 = p0(6) - 0.08; I0 = p0(7) - 0.06; J0 = p0(8) - 0.08; K0 = p0(9) - 0.06; L0 = p0(10) - 0.08; M0 = p0(11) - 0.06
N0 = p0(12) - 0.08; O0 = p0(13) - 0.06; P0 = p0(14) - 0.08
FASTW = kw(1); CLEANW = kw(2); SPITW = kw(3); BLOODW = kw(3, 1); DRYW = wt(4, 5); SCABW = kw(5); WETW = kw(6); GAPW = kw(7)
SLIDEW = wt(7, 3); PROTW = kw(8); GROWW = kw(9); VESW = kw(11); DAYSW = kw(12); SCARW = kw(13); BITEW = kw(14)
CTA0 = p1(15) + 0.15
HX = 6.0; MX = 12.0; SX = 15.2
FRAMES = list(range(int(DUR * 30) + 1))


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def prog(t, t0, d): return clamp((t - t0) / d)
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def bump(t, c, w): return math.exp(-((t - c) / w) ** 2)
def lerp3(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))


sc = bl.reset()
sc.cycles.transparent_max_bounces = 8
sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4; sc.cycles.diffuse_bounces = 2
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.008, 0.016, 1)


def link(o):
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    return o


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m, em.inputs["Strength"]


def tube(name, pts, r, m, res=10):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True
    s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        bp = s.bezier_points[k]; bp.co = Vector(p); bp.handle_left_type = bp.handle_right_type = "AUTO"
    c.resolution_u = res
    o = link(bpy.data.objects.new(name, c)); c.materials.append(m); return o


def ico(name, r, m, sub=2, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return o


def sphere(name, r, m, loc=(0, 0, 0), seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return o


def to_mesh(o):
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH"); m = bpy.context.object; m.select_set(False); return m


def boolean(o, cutter, op="DIFFERENCE"):
    m = o.modifiers.new("b", "BOOLEAN"); m.object = cutter; m.operation = op; m.solver = "EXACT"
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="b"); return o


def mball(m_, co, r, kind="BALL", a=None, b=None, sx=1, sy=1, sz=1):
    e = m_.elements.new(type=kind); e.radius = r
    if co is not None: e.co = co
    if kind == "CAPSULE":
        d = Vector(b) - Vector(a); e.co = (Vector(a) + Vector(b)) / 2; e.size_x = d.length / 2
        e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
    if kind == "ELLIPSOID": e.size_x, e.size_y, e.size_z = sx, sy, sz
    return e


def mb_obj(name, build, res=0.014, thr=0.6):
    mb = bpy.data.metaballs.new(name); mb.resolution = 0.04; mb.render_resolution = res; mb.threshold = thr
    build(mb); o = link(bpy.data.objects.new(name, mb)); o = to_mesh(o); o.name = name
    for pg in o.data.polygons: pg.use_smooth = True
    return o


def hit(obj, origin, d):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.inverted(); ok, loc, nrm, _ = obj.ray_cast(mw @ Vector(origin), (mw.to_3x3() @ Vector(d)).normalized())
    return (obj.matrix_world @ loc, (obj.matrix_world.to_3x3() @ nrm).normalized()) if ok else (Vector(origin), Vector((0, 0, 1)))


def set_col(m, rgb):
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)


def set_in(m, name, v):
    m.node_tree.nodes["Principled BSDF"].inputs[name].default_value = v


# ---------------- materials ----------------
tongue_m = bl.mat_basic("tongue", (0.86, 0.33, 0.4), rough=0.28, coat=1.0, sss=0.35, sss_radius=(1.0, 0.35, 0.35))
bl.mat_noise_bump(tongue_m, scale=90.0, strength=0.35)
cheek_m = bl.mat_basic("cheek", (0.8, 0.3, 0.38), rough=0.25, coat=1.0, sss=0.3, sss_radius=(1.0, 0.35, 0.35))
bl.mat_noise_bump(cheek_m, scale=30.0, strength=0.15)
gum_m = bl.mat_basic("gum", (0.88, 0.4, 0.46), rough=0.22, coat=0.9, sss=0.3, sss_radius=(1.0, 0.35, 0.35))
tooth_m = bl.mat_basic("tooth", (0.93, 0.93, 0.9), rough=0.12, coat=1.0, sss=0.05)
cavity_m = bl.mat_basic("cavity", (0.18, 0.03, 0.05), rough=0.35, coat=0.5)
wound_m = bl.mat_basic("wound", (0.55, 0.02, 0.04), rough=0.1, coat=1.0)          # tongue cut (wet)
hwound_m = bl.mat_basic("hwound", (0.6, 0.03, 0.04), rough=0.1, coat=1.0)         # hand cut: wet red -> dry dark
scab_m = bl.mat_basic("scab", (0.24, 0.07, 0.03), rough=0.85)
bl.mat_noise_bump(scab_m, scale=45.0, strength=0.9)
scar_m = bl.mat_basic("scar", (0.97, 0.86, 0.82), rough=0.35, coat=0.3, sss=0.2)
skin_m = bl.mat_basic("skin", (0.72, 0.45, 0.33), rough=0.4, coat=0.15, sss=0.25, sss_radius=(1.0, 0.55, 0.4))
bl.mat_noise_bump(skin_m, scale=160.0, strength=0.12)
nail_m = bl.mat_basic("nail", (0.93, 0.74, 0.7), rough=0.12, coat=1.0)
table_m = bl.mat_basic("table", (0.035, 0.04, 0.055), rough=0.32, coat=0.4)
spit_m = bl.mat_glass("spit", (0.9, 0.96, 1.0), 0.02)
germ_m = bl.mat_basic("germ", (0.35, 0.85, 0.3), rough=0.35, coat=0.6, emit=(0.3, 0.9, 0.25), emit_str=0.6)
mlin_m = bl.mat_basic("mlining", (0.82, 0.24, 0.32), rough=0.22, coat=1.0, sss=0.3, sss_radius=(1.0, 0.35, 0.35))
bl.mat_noise_bump(mlin_m, scale=70.0, strength=0.2)
mdeep_m = bl.mat_basic("mdeep", (0.85, 0.45, 0.48), rough=0.35, sss=0.3, sss_radius=(1.0, 0.5, 0.5))
bl.mat_noise_bump(mdeep_m, scale=50.0, strength=0.15)
sepi_m = bl.mat_basic("sepi", (0.66, 0.4, 0.28), rough=0.55, sss=0.2)
bl.mat_noise_bump(sepi_m, scale=90.0, strength=0.3)
sder_m = bl.mat_basic("sder", (0.85, 0.66, 0.52), rough=0.45, sss=0.25)
bl.mat_noise_bump(sder_m, scale=50.0, strength=0.15)
cell_m = bl.mat_basic("cell", (0.98, 0.5, 0.56), rough=0.2, coat=1.0, sss=0.4, sss_radius=(1.0, 0.5, 0.5), emit=(1.0, 0.85, 0.5), emit_str=0.0)
CELL_E = cell_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
scell_m = bl.mat_basic("scell", (0.98, 0.8, 0.66), rough=0.3, coat=0.6, sss=0.3)
prot_m, PROT_S = emit_mat("prot", (1.0, 0.85, 0.25), 8.0)
ves_m = bl.mat_basic("ves", (0.7, 0.02, 0.05), rough=0.15, coat=1.0, emit=(1.0, 0.08, 0.1), emit_str=0.0)
VES_E = ves_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
pulse_m, _ = emit_mat("vpulse", (1.0, 0.35, 0.3), 6.0)

# ---------------- MOUTH set (a stylized face: lips, teeth rows, tongue sticking out with the cut) ----------------
lip_m = bl.mat_basic("lip", (0.78, 0.22, 0.3), rough=0.22, coat=1.0, sss=0.3, sss_radius=(1.0, 0.35, 0.35))
bl.mat_noise_bump(lip_m, scale=60.0, strength=0.12)
FACE = sphere("face", 1.0, skin_m, loc=(0, 0.78, 0.15), seg=96); FACE.scale = (2.3, 0.95, 2.5)
hole = sphere("hole", 1.0, skin_m, loc=(0, -0.1, 0.0), seg=48); hole.scale = (0.8, 1.3, 0.37)
boolean(FACE, hole); bpy.data.objects.remove(hole)
for pg in FACE.data.polygons: pg.use_smooth = True
def build_lips(mb):
    for k in range(11):
        x = -0.72 + 1.44 * k / 10; f = 1 - (x / 0.76) ** 2
        mball(mb, (x, -0.2, -0.36 - 0.05 * f), 0.1 + 0.11 * f, "ELLIPSOID", sx=1.5, sy=1.0, sz=0.85)
        bow = 0.035 * math.exp(-((abs(x) - 0.15) / 0.08) ** 2) - 0.03 * math.exp(-(x / 0.05) ** 2)
        mball(mb, (x, -0.2, 0.33 + 0.03 * f + bow), 0.08 + 0.09 * f, "ELLIPSOID", sx=1.5, sy=1.0, sz=0.8)
LIPS = mb_obj("lips", build_lips, res=0.012); bl.assign(LIPS, lip_m)
CAV = sphere("cavity", 1.0, cavity_m, loc=(0, 0.45, 0.0), seg=48); CAV.scale = (0.85, 0.55, 0.42)
TEETH = []
for row, z in ((0, 0.19), (1, -0.2)):
    for k in range(6):
        x = -0.46 + k * 0.184; w_ = 0.17 if abs(x) < 0.2 else 0.16
        o = bl.box(f"tooth{row}{k}", (x, -0.02 + 0.06 * abs(x), z), (w_, 0.13, 0.2), 0.04); bl.assign(o, tooth_m)
        o.rotation_euler = (0, 0, -0.5 * x); bl.smooth(o, 2); TEETH.append(o)
def build_tongue(mb):
    mball(mb, (0, 0.28, -0.1), 0.6, "ELLIPSOID", sx=1.55, sy=1.2, sz=0.5)
    mball(mb, (0, -0.2, -0.11), 0.55, "ELLIPSOID", sx=1.65, sy=1.15, sz=0.45)
    mball(mb, (0, -0.6, -0.14), 0.5, "ELLIPSOID", sx=1.7, sy=0.95, sz=0.45)
TONGUE = mb_obj("tongue", build_tongue); bl.assign(TONGUE, tongue_m)
gr = bl.box("tgroove", (0, -0.15, 0.115), (0.035, 1.5, 0.035), 0.0, rot=(0, math.radians(45), 0)); boolean(TONGUE, gr); bpy.data.objects.remove(gr)
for pg in TONGUE.data.polygons: pg.use_smooth = True
CUT_AT, CUT_N = hit(TONGUE, (-0.2, -0.52, 2.0), (0, 0, -1)); print('[bl] cut at', CUT_AT, flush=True)
TCUT = sphere("tcut", 1.0, wound_m, seg=32); TCUT.location = CUT_AT - CUT_N * 0.004
TCUT.rotation_euler = Vector((0, 0, 1)).rotation_difference(CUT_N).to_euler(); TCUT.rotation_euler.z += math.radians(-25)
TCUT.scale = (0.035, 0.14, 0.02)
SPIT_DROPS = []
rd = random.Random(4)
for k in range(7):
    p_, n_ = hit(TONGUE, (rd.uniform(-0.28, 0.28), rd.uniform(-0.75, -0.25), 2.0), (0, 0, -1))
    if (p_ - CUT_AT).length < 0.08: continue
    r_ = rd.uniform(0.018, 0.035); o = sphere(f"drop{k}", r_, spit_m, loc=p_ + n_ * r_ * 0.3, seg=24); o.scale = (1, 1, 0.55)
    SPIT_DROPS.append(o)
GERMS = []
rg = random.Random(11)
for k in range(24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=16, ring_count=8); o = bpy.context.object; o.name = f"germ{k}"
    s_ = rg.uniform(0.02, 0.035); o.scale = (s_ * 2.4, s_, s_); bl.assign(o, germ_m)
    for pg in o.data.polygons: pg.use_smooth = True
    GERMS.append((o, Vector((rg.uniform(-1.0, 1.0), rg.uniform(-1.1, -0.35), rg.uniform(-0.55, 0.65))), rg.uniform(0, 6.28), rg.uniform(0.4, 1.0)))
CHEEK_PT = Vector((-1.15, -0.05, 0.05))

# ---------------- HAND set ----------------
FING = ((-0.42, 0.95), (-0.14, 1.1), (0.14, 1.03), (0.4, 0.8))
def build_hand(mb):
    mball(mb, (HX, 0.0, 0.0), 0.72, "ELLIPSOID", sx=1.1, sy=1.12, sz=0.36)
    for k, (dx, L_) in enumerate(FING):
        mball(mb, (HX + dx, 0.48, 0.05), 0.15)
        mball(mb, None, 0.15 - 0.012 * (k == 3), "CAPSULE", a=(HX + dx, 0.4, 0.03), b=(HX + dx * 1.12, 0.4 + L_, -0.02))
    mball(mb, None, 0.15, "CAPSULE", a=(HX - 0.5, -0.18, 0.0), b=(HX - 1.12, 0.38, -0.04)); mball(mb, (HX - 1.12, 0.38, -0.03), 0.15)
    mball(mb, None, 0.5, "CAPSULE", a=(HX + 0.03, -0.45, 0.0), b=(HX + 0.1, -2.4, -0.02))
HAND = mb_obj("hand", build_hand, res=0.016); bl.assign(HAND, skin_m)
NAILS = []
for k, (dx, L_) in enumerate(FING):
    tip = Vector((HX + dx * 1.12, 0.4 + L_ - 0.07, 0.4)); p_, n_ = hit(HAND, tip, (0, 0, -1))
    o = sphere(f"nail{k}", 1.0, nail_m, loc=p_ - n_ * 0.015, seg=24); o.scale = (0.085, 0.11, 0.028)
    o.rotation_euler = Vector((0, 0, 1)).rotation_difference(n_).to_euler(); NAILS.append(o)
HCUT_AT, HCUT_N = hit(HAND, (HX + 0.12, -0.05, 2.0), (0, 0, -1))
HROT = Vector((0, 0, 1)).rotation_difference(HCUT_N).to_euler(); HROT.z += math.radians(32)
HCUT = sphere("hcut", 1.0, hwound_m, seg=32); HCUT.location = HCUT_AT - HCUT_N * 0.006; HCUT.rotation_euler = HROT
HCUT.scale = (0.05, 0.27, 0.028)
HSCAB = ico("hscab", 1.0, scab_m, 4); HSCAB.location = HCUT_AT - HCUT_N * 0.005; HSCAB.rotation_euler = HROT
tx = bpy.data.textures.new("crust", "CLOUDS"); tx.noise_scale = 0.08
dm = HSCAB.modifiers.new("d", "DISPLACE"); dm.texture = tx; dm.strength = 0.012
HSCAR = sphere("hscar", 1.0, scar_m, seg=32); HSCAR.location = HCUT_AT - HCUT_N * 0.004; HSCAR.rotation_euler = HROT
HSCAR.scale = (0.022, 0.25, 0.014)
TABLE = bl.box("table", (HX, 0.0, -0.42), (8, 8, 0.2), 0.0); bl.assign(TABLE, table_m)

# ---------------- MACRO set: two tissue slabs ----------------
TOPZ = 0.5; GD = 0.34                                       # top surface, groove depth


def slab(cx, top_m, deep_m):
    deep = bl.box(f"deep{cx}", (cx, 0, -0.05), (2.3, 1.3, 0.9), 0.0); bl.assign(deep, deep_m)
    top = bl.box(f"top{cx}", (cx, 0, TOPZ - 0.06), (2.3, 1.3, 0.12), 0.0); bl.assign(top, top_m)
    for o_ in (deep, top):
        cu = bl.box("wedge", (cx, 0, TOPZ), (0.48, 2.0, 0.48), 0.0, rot=(0, math.radians(45), 0)); boolean(o_, cu); bpy.data.objects.remove(cu)
    return deep, top


MDEEP, MTOP = slab(MX, mlin_m, mdeep_m)
SDEEP, STOP = slab(SX, sepi_m, sder_m)
# closing fill (rises in the groove when the cells have slid across)
def groove_fill(cx, m):
    hw = 0.34; y0, y1 = -0.64, 0.64; zt = TOPZ + 0.002; zb = TOPZ - 0.34
    vs = [(cx - hw, y0, zt), (cx + hw, y0, zt), (cx, y0, zb), (cx - hw, y1, zt), (cx + hw, y1, zt), (cx, y1, zb)]
    fs = [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
    me = bpy.data.meshes.new(f"fill{cx}"); me.from_pydata(vs, [], fs); me.update()
    o = link(bpy.data.objects.new(f"fill{cx}", me)); bl.assign(o, m); return o
MFILL = groove_fill(MX, mlin_m); SFILL = groove_fill(SX, sepi_m)
FILL_Z0 = -0.4                                             # z offset when sunk; 0 = closed (top flush)
# spit film on the mouth slab (glass sheet + drops in the groove)
FILM = bl.box("film", (MX, 0, TOPZ + 0.03), (2.3, 1.3, 0.06), 0.02); bl.assign(FILM, spit_m)
GDROPS = [sphere(f"gd{k}", 0.07, spit_m, loc=(MX + (k - 1.5) * 0.06, -0.45 + 0.3 * k, TOPZ - 0.12), seg=24) for k in range(4)]
# scab cap on the skin slab
SCAB = bl.box("scab", (SX, 0, TOPZ + 0.02), (0.62, 1.32, 0.12), 0.05); bl.assign(SCAB, scab_m)
dm2 = SCAB.modifiers.new("sub", "SUBSURF"); dm2.levels = 3; dm2.render_levels = 3
dm3 = SCAB.modifiers.new("d", "DISPLACE"); dm3.texture = tx; dm3.strength = 0.05
SSCAR = sphere("sscar", 1.0, scar_m, seg=32); SSCAR.location = (SX, 0, TOPZ + 0.015); SSCAR.scale = (0.16, 0.62, 0.06)
# vessels on the front faces (y = -0.65)
VPATHS = {}
rv = random.Random(21)
for cx, n_ in ((MX, 9), (SX, 3)):
    paths = []
    for k in range(n_):
        z = -0.42 + (0.78 * (k + 0.5) / n_) + rv.uniform(-0.03, 0.03)
        pts = [(cx - 1.12 + 2.24 * j / 5, -0.655, z + 0.05 * math.sin(j * 1.7 + k * 2.1)) for j in range(6)]
        tube(f"ves{cx}_{k}", pts, 0.032 if cx == MX else 0.026, ves_m); paths.append(pts)
    VPATHS[cx] = paths
# a few branches in the mouth slab
for k in range(5):
    x = MX - 0.9 + k * 0.45
    tube(f"vbr{k}", [(x, -0.655, -0.4), (x + 0.07, -0.655, -0.1), (x - 0.04, -0.655, 0.2)], 0.022, ves_m)
VPUL = [ico(f"vp{k}", 0.026, pulse_m, 2) for k in range(18)]
# cells: two sheets slide in from the rims and fill the V
CELLS = []
for s_ in (-1, 1):
    for r_ in range(3):
        z = TOPZ - GD + 0.07 + r_ * 0.1
        half = max(0.02, (z - (TOPZ - GD)) * 1.0 - 0.02)
        for j in range(5):
            y = -0.5 + j * 0.25
            for k in range(2):
                xe = s_ * min(half, 0.045 + 0.09 * k)
                if k == 1 and half < 0.12: continue
                end = Vector((MX + xe, y + 0.04 * s_, z))
                start = Vector((MX + s_ * (0.36 + 0.1 * r_ + 0.11 * k), y, TOPZ + 0.045))
                o = sphere(f"cell{len(CELLS)}", 0.052, cell_m, seg=20); o.scale = (1.0, 1.0, 0.85)
                CELLS.append((o, start, end, 0.08 * r_ + 0.04 * k + 0.03 * j))
CLONES = []
for o, st, en, dl in CELLS:
    c_ = sphere(o.name + "_c", 0.05, cell_m, seg=20); CLONES.append(c_)
SCELLS = []
for s_ in (-1, 1):
    for j in range(5):
        o = sphere(f"scell{s_}{j}", 0.05, scell_m, loc=(SX + s_ * 0.22, -0.5 + j * 0.25, TOPZ - 0.12), seg=20); SCELLS.append(o)
PROTS = []
rp = random.Random(31)
for k in range(28):
    o = ico(f"prot{k}", rp.uniform(0.016, 0.026), prot_m, 2)
    tgt = CELLS[rp.randrange(len(CELLS))][2]
    PROTS.append((o, Vector((MX + rp.uniform(-0.9, 0.9), rp.uniform(-0.55, 0.55), TOPZ + rp.uniform(0.35, 0.9))), tgt, rp.uniform(0, 0.6)))
MFLOOR = bl.box("macrofloor", ((MX + SX) / 2, 0.4, -0.55), (12, 8, 0.1), 0.0); bl.assign(MFLOOR, table_m)

# ---------------- backdrop ----------------
bpy.ops.mesh.primitive_plane_add(size=80, location=(8, 12, 0), rotation=(math.radians(90), 0, 0)); back = bpy.context.object
bm_, _ = emit_mat("backdrop", (0.02, 0.03, 0.07), 1.0); bl.assign(back, bm_)
rr = random.Random(5)
for k in range(14):
    m_, _ = emit_mat(f"bk{k}", (1.0, 0.55, 0.65) if k % 3 else (0.45, 0.65, 1.0), rr.uniform(2, 5))
    for base in (HX, MX + 1.6):
        sphere(f"bk{k}_{base}", rr.uniform(0.06, 0.14), m_, loc=(base + rr.uniform(-4, 4), rr.uniform(7, 10), rr.uniform(-2, 3)), seg=12)

# ---------------- lights + cameras ----------------
for base, ef in ((Vector((0, 0, 0)), 1.0), (Vector((HX, 0, 0)), 0.6), (Vector((MX + 1.6, 0, 0)), 0.6)):
    bl.area_light(tuple(base + Vector((1.6, -2.6, 2.6))), tuple(base + Vector((0, 0, 0.1))), 300 * ef, 2.2, (1.0, 0.95, 0.9))   # key
    bl.area_light(tuple(base + Vector((-2.2, 1.4, 1.8))), tuple(base + Vector((0, 0, 0.2))), 380 * ef, 1.2, (1.0, 0.6, 0.7))    # warm-pink rim
    bl.area_light(tuple(base + Vector((2.4, 1.6, 0.8))), tuple(base + Vector((0, 0, 0.2))), 220 * ef, 1.0, (0.55, 0.75, 1.0))   # cool rim
    bl.area_light(tuple(base + Vector((-0.6, -2.6, 0.2))), tuple(base + Vector((0, 0, 0.0))), 80, 3.0, (0.9, 0.9, 1.0))    # fill
for L_ in [o for o in bpy.data.objects if o.type == "LIGHT"]: L_.visible_camera = False
cam = bl.camera((0, -2.6, 1.6), (0, 0, 0.1), lens=40); cam.data.dof.use_dof = True
camH = bl.camera((HX, -2.2, 1.6), HCUT_AT, lens=40); camH.data.dof.use_dof = True
sc.camera = cam
M = Vector((MX, 0, 0)); S = Vector((SX, 0, 0)); MS = Vector(((MX + SX) / 2, 0, 0)); HV = Vector((HX, 0, 0))
CUTV = Vector(CUT_AT); HCV = Vector(HCUT_AT)


def cam_pose(t):
    """(location, target, lens, fstop)"""
    if t < B0:                                   # A (split, mouth half): tongue from the front, cut in the middle
        u = ease(prog(t, 0, B0))
        return vlerp(CUTV + Vector((0.25, -1.55, 1.25)), CUTV + Vector((0.2, -1.35, 1.1)), u), CUTV + Vector((0.05, 0.15, 0)), 40, 4.0
    if t < C0:                                   # B: tongue close, the cut zips shut
        u = ease(prog(t, B0, C0 - B0))
        return vlerp(CUTV + Vector((-0.35, -0.95, 0.75)), CUTV + Vector((-0.25, -0.75, 0.6)), u), CUTV, 46, 2.8
    if t < D0:                                   # C: hand close, the cut is still there
        u = ease(prog(t, C0, D0 - C0))
        return vlerp(HCV + Vector((0.45, -1.1, 0.9)), HCV + Vector((0.35, -0.9, 0.75)), u), HCV, 44, 3.2
    if t < E0:                                   # D: wide mouth, germs drifting
        u = ease(prog(t, D0, E0 - D0))
        return vlerp((0.0, -3.0, 1.15), (0.0, -2.7, 1.0), u), Vector((0, -0.25, -0.05)), 38, 6.0
    if t < F0:                                   # E: macro mouth slab, film shines, vessels light up
        u = ease(prog(t, E0, F0 - E0))
        return vlerp(M + Vector((-1.1, -3.0, 1.5)), M + Vector((-0.7, -2.6, 1.15)), u), M + Vector((0, 0, 0.1)), 36, 6.0
    if t < G0:                                   # F: hand close, wet red cut dries dark
        u = ease(prog(t, F0, G0 - F0))
        return vlerp(HCV + Vector((-0.5, -1.25, 1.0)), HCV + Vector((-0.35, -0.95, 0.78)), u), HCV, 46, 3.2
    if t < H0:                                   # G: macro skin slab, the scab caps the gap
        u = ease(prog(t, G0, H0 - G0))
        return vlerp(S + Vector((0.9, -2.4, 1.6)), S + Vector((0.6, -2.0, 1.3)), u), S + Vector((0, 0, 0.25)), 38, 5.6
    if t < I0:                                   # H: mouth slab, the film slides over
        u = ease(prog(t, H0, I0 - H0))
        return vlerp(M + Vector((-0.9, -2.3, 1.8)), M + Vector((-0.6, -2.0, 1.45)), u), M + Vector((0, 0, 0.25)), 38, 5.6
    if t < J0:                                   # I: cells slide across the gap (low, close, along the groove)
        u = ease(prog(t, I0, J0 - I0))
        return vlerp(M + Vector((0.55, -1.75, 1.05)), M + Vector((0.3, -1.45, 0.92)), u), M + Vector((0, 0.05, TOPZ - 0.12)), 42, 4.0
    if t < K0:                                   # J: protein specks drift down through the film
        u = ease(prog(t, J0, K0 - J0))
        return vlerp(M + Vector((-0.4, -2.2, 1.9)), M + Vector((-0.25, -1.9, 1.6)), u), M + Vector((0, 0, 0.45)), 38, 5.0
    if t < L0:                                   # K: cells pulse and divide
        u = ease(prog(t, K0, L0 - K0))
        return vlerp(M + Vector((0.2, -1.5, 1.2)), M + Vector((0.12, -1.25, 1.02)), u), M + Vector((0, 0, TOPZ - 0.08)), 44, 3.6
    if t < M0:                                   # L: both slabs from the front, few vs many vessels
        u = ease(prog(t, L0, M0 - L0))
        return vlerp(Vector((MX - 2.3, -3.5, 1.05)), Vector((MX - 2.05, -3.2, 0.95)), u), Vector((MX + 1.15, 0, 0.1)), 27, 8.0
    if t < N0:                                   # M: close on the mouth vessels
        u = ease(prog(t, M0, N0 - M0))
        return vlerp(M + Vector((0.3, -2.6, 0.35)), M + Vector((0.2, -2.25, 0.25)), u), M + Vector((0, -0.65, -0.05)), 40, 5.0
    if t < O0:                                   # N: tongue healed
        u = ease(prog(t, N0, O0 - N0))
        return vlerp(CUTV + Vector((0.3, -1.3, 1.05)), CUTV + Vector((0.2, -1.05, 0.85)), u), CUTV + Vector((0.05, 0.1, 0)), 42, 3.6
    if t < P0:                                   # O: slabs from above-front: smooth mouth vs pale scar on skin
        u = ease(prog(t, O0, P0 - O0))
        return vlerp(Vector((MX - 2.5, -3.5, 2.5)), Vector((MX - 2.25, -3.2, 2.25)), u), Vector((MX + 1.3, 0, 0.25)), 27, 8.0
    u = ease(prog(t, P0, DUR - P0))              # P: wide mouth, CTA
    return vlerp((0.0, -2.9, 1.1), (0.0, -2.6, 0.95), u), Vector((0, -0.25, -0.05)), 38, 6.0


def camh_pose(t):
    u = ease(prog(t, 0, B0))
    return vlerp(HCV + Vector((0.3, -1.6, 1.3)), HCV + Vector((0.25, -1.4, 1.15)), u), HCV + Vector((0, 0.1, 0)), 40, 4.0


def tongue_cut_open(t):
    """1 = open wound, 0 = closed"""
    if t < B0: return 1.0 - 0.45 * ease(prog(t, 0.1, B0 - 0.1))
    if t < C0: return 0.55 * (1 - eout(prog(t, B0 + 0.1, FASTW + 0.35 - B0)))
    if t < D0: return 0.0
    if P0 <= t: return 0.0
    if N0 <= t < O0: return 0.0
    return 0.0


def apply(t):
    loc, tg, lens, fs = cam_pose(t)
    cam.location = loc; bl.look_at(cam, tg); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(loc) - Vector(tg)).length; cam.data.dof.aperture_fstop = fs
    lh, th, lnh, fsh = camh_pose(t)
    camH.location = lh; bl.look_at(camH, th); camH.data.lens = lnh
    camH.data.dof.focus_distance = (Vector(lh) - Vector(th)).length; camH.data.dof.aperture_fstop = fsh
    # tongue cut
    o_ = tongue_cut_open(t)
    TCUT.scale = (0.008 + 0.03 * o_, 0.14 * (0.6 + 0.4 * o_), 0.02); TCUT.hide_render = o_ < 0.02
    set_col(wound_m, lerp3((0.86, 0.33, 0.4), (0.55, 0.02, 0.04), min(1, o_ * 1.6)))
    # germs (line 2 + CTA), slow drift
    gv = (D0 <= t < E0)
    for g, base, ph, sp in GERMS:
        g.hide_render = not gv
        a_ = t * sp + ph
        g.location = base + Vector((0.12 * math.sin(a_), 0.1 * math.cos(a_ * 0.8), 0.08 * math.sin(a_ * 1.3)))
        g.rotation_euler = (0.3 * math.sin(a_), 0.2, a_)
    # hand cut: wet red (A, C) -> dries dark (F) -> scab (F end ... ) -> pale scar (O never shows the hand; N/O)
    dry = 0.0; scab = 0.0
    if F0 <= t < G0: dry = ease(prog(t, wt(4, 4) - 0.25, 0.55)); scab = ease(prog(t, DRYW - 0.05, 0.3))
    set_col(hwound_m, lerp3((0.62, 0.03, 0.04), (0.1, 0.035, 0.02), dry))
    set_in(hwound_m, "Roughness", 0.1 + 0.6 * dry); set_in(hwound_m, "Coat Weight", 1.0 - 0.9 * dry)
    HSCAB.scale = (0.075 * max(0.01, scab), 0.3, 0.035 * max(0.01, scab)); HSCAB.hide_render = scab < 0.02
    HSCAR.hide_render = True
    HCUT.scale = (0.05 * (1 - 0.25 * dry), 0.27, 0.028)
    # macro: film (mouth slab), slides over in H; present in E and from H on
    if H0 <= t < I0:
        f_ = eout(prog(t, H0 + 0.1, WETW - H0 + 0.2))
    elif E0 <= t < F0 or t >= I0:
        f_ = 1.0
    else:
        f_ = 0.0
    FILM.scale = (max(0.01, f_), 1, 1); FILM.location = (MX - 1.15 * (1 - f_), 0, TOPZ + 0.03); FILM.hide_render = f_ < 0.02
    for d_ in GDROPS: d_.hide_render = f_ < 0.6 or t >= I0 + 0.3
    # cells slide (I) and close the gap; stay closed afterwards
    if t < I0: cu = 0.0
    elif t < J0: cu = 1.0
    else: cu = 1.0
    for o, st, en, dl in CELLS:
        if t < I0:
            o.hide_render = not (E0 <= t < F0 or H0 <= t < I0); o.location = st
        else:
            u = ease(prog(t, SLIDEW - 0.35 + dl, 0.9)); o.hide_render = False
            mid = Vector((en.x, st.y, TOPZ + 0.04)) if abs(st.x - MX) > abs(en.x - MX) else st
            o.location = st.lerp(mid, min(1, u * 1.6)).lerp(en, max(0, (u - 0.6) / 0.4))
    # fill rises once the cells are in (closes the groove); fully closed from K on
    if t < I0: fz = 0.0
    elif t < K0: fz = ease(prog(t, GAPW + 0.25, 0.8)) * 0.55
    elif t < L0: fz = 0.55 + 0.45 * ease(prog(t, GROWW, 0.7))
    else: fz = 1.0
    MFILL.location = (0, 0, FILL_Z0 * (1 - fz))
    # protein specks (J) drift down to the cells; glow at landing; cells pulse and divide (K)
    for o, st, tgt, dl in PROTS:
        o.hide_render = True
        if J0 <= t < L0:
            u = ease(prog(t, J0 + 0.1 + dl, 1.3)); o.location = st.lerp(tgt + Vector((0, 0, 0.06)), u)
            o.hide_render = (t >= K0 + 0.3 and u >= 1)
    CELL_E.default_value = 0.0
    if J0 <= t < L0: CELL_E.default_value = 0.8 * bump(t, PROTW + 0.9, 0.4) + (0.9 * bump(t, GROWW + 0.1, 0.3) if t >= K0 else 0)
    for (o, st, en, dl), c_ in zip(CELLS, CLONES):
        g = ease(prog(t, GROWW - 0.2 + dl * 0.6, 0.45)) if K0 <= t < L0 else 0.0
        c_.hide_render = not (K0 <= t < L0 and g > 0.02)
        side = 1 if en.x >= MX else -1
        c_.location = o.location + Vector((0.03 * side * g, -0.05 * g, 0.075 * g)); c_.scale = (0.4 + 0.6 * g,) * 3
        if K0 <= t < L0: o.scale = (1 + 0.15 * math.sin(math.pi * g), 1, 0.85)
        else: o.scale = (1, 1, 0.85)
        if t >= L0: o.hide_render = True
    # skin slab: scab from G on; under it cells stuck; scar in O
    sc_ = ease(prog(t, G0 + 0.15, SCABW - G0)) if G0 <= t < H0 else (1.0 if (L0 <= t < N0) else 0.0)
    SCAB.scale = (1, 1, max(0.01, sc_)); SCAB.hide_render = sc_ < 0.02
    for o in SCELLS: o.hide_render = True
    SFILL.location = (0, 0, FILL_Z0 if t < O0 else 0.0)
    MFILL.hide_render = fz < 0.02
    SFILL.hide_render = t < O0
    SSCAR.hide_render = not (O0 <= t < P0)
    if O0 <= t < P0: SSCAR.scale = (0.16, 0.62 * eout(prog(t, SCARW - 0.3, 0.5)) + 0.001, 0.06)
    # vessels glow (E on "blood", L/M)
    ve = 0.0
    if E0 <= t < F0: ve = 1.2 * ease(prog(t, BLOODW - 0.1, 0.3))
    if L0 <= t < N0: ve = 0.4 + 0.9 * ease(prog(t, VESW - 0.15, 0.3))
    VES_E.default_value = ve
    for k, vp in enumerate(VPUL):
        vp.hide_render = True
        if (L0 <= t < N0 and t > VESW - 0.2) or (E0 <= t < F0 and t > BLOODW):
            paths = VPATHS[MX] if (k % 6) else VPATHS[SX]
            pts = paths[k % len(paths)]; u = ((t * 0.55) + k * 0.137) % 1.0
            x = pts[0][0] + (pts[-1][0] - pts[0][0]) * u; j = min(4, int(u * 5)); f = u * 5 - j
            z = pts[j][2] + (pts[j + 1][2] - pts[j][2]) * f
            vp.location = (x, -0.69, z); vp.hide_render = False
    # CTA (P): the tongue wiggles a little
    TONGUE.rotation_euler = (0, 0, 0.06 * math.sin((t - P0) * 5) if t >= P0 else 0.0)


TRACK_PTS = {"tcut": lambda: TCUT.matrix_world.translation.copy(), "hcut": lambda: HCV.copy(),
             "tongue": lambda: Vector((0.0, -0.55, 0.05)), "cheekL": lambda: CHEEK_PT.copy(), "lips": lambda: Vector((0, -0.25, -0.38)),
             "teeth": lambda: Vector((0.0, -0.1, 0.2)), "mgroove": lambda: M + Vector((0, -0.65, TOPZ - 0.12)),
             "mtop": lambda: M + Vector((-0.7, -0.4, TOPZ + 0.06)), "mves": lambda: M + Vector((-0.6, -0.66, -0.1)),
             "sves": lambda: S + Vector((0.3, -0.66, -0.1)), "sgroove": lambda: S + Vector((0, -0.65, TOPZ)),
             "mslab": lambda: M + Vector((0, -0.65, 0.55)), "sslab": lambda: S + Vector((0, -0.65, 0.55)),
             "cells": lambda: M + Vector((0.0, -0.3, TOPZ - 0.1)), "prot": lambda: M + Vector((-0.3, -0.2, TOPZ + 0.5)),
             "scar": lambda: S + Vector((0, -0.3, TOPZ + 0.05)), "mfilm": lambda: M + Vector((0.6, -0.5, TOPZ + 0.06))}


def track_all():
    out = {}
    for i in FRAMES:
        t = i / 30; apply(t); bpy.context.view_layer.update(); d = {}
        for k, fn in TRACK_PTS.items():
            q = world_to_camera_view(sc, cam, fn()); d[k] = [round(q.x * 1080, 1), round((1 - q.y) * 1920, 1), round(q.z, 2)]
        if t < B0 + 0.05:
            q = world_to_camera_view(sc, camH, HCV); d["h_hcut"] = [round(q.x * 1080, 1), round((1 - q.y) * 1920, 1), round(q.z, 2)]
        out[i] = d
    json.dump(out, open(os.path.join(HERE, "shot", "track.json"), "w"))


def render(i, path, camera):
    sc.camera = camera; sc.frame_set(i); apply(i / 30); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    sc.camera = cam


os.makedirs(os.path.join(HERE, "shot"), exist_ok=True)
if os.environ.get("BL_TEST"):
    od = os.environ.get("BL_OUT", os.path.join(HERE, "shot"))
    for s_ in os.environ["BL_TEST"].split(","):
        hcam = s_.startswith("h"); i = int(s_.lstrip("h"))
        render(i, os.path.join(od, f"test_{'h' if hcam else ''}{i:04d}.png"), camH if hcam else cam)
        print("[bl] test frame", s_, flush=True)
else:
    track_all(); print("[bl] track.json written", flush=True)
    if os.environ.get("BL_TRACK_ONLY"): sys.exit()
    hframes = [i for i in FRAMES if i / 30 < B0 + 0.04]
    coarse = FRAMES[::4]; cs = set(coarse)
    order = [("h", i) for i in hframes] + [("", i) for i in coarse] + [("", i) for i in FRAMES if i not in cs]
    t0 = time.time(); done = 0
    for pre, i in order:
        f = os.path.join(HERE, "shot", f"{pre}{'h_' if pre else ''}{i:04d}.png".replace("hh_", "h_"))
        if os.path.exists(f) and os.path.getsize(f) > 0: continue
        render(i, f, camH if pre else cam); done += 1
        el = time.time() - t0
        print(f"[bl] frame {pre}{i} ({done} done)  {el / done:.1f} s/frame", flush=True)
    open(os.path.join(HERE, "shot", "DONE"), "w").write(str(len(FRAMES)))
