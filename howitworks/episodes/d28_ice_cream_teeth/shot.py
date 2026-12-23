"""D28 Blender hero scene — why ice cream hurts your teeth.
One scene, two sets:
 * TOOTH set (origin): a glossy porcelain-white molar standing in a pink gum, a strawberry scoop on a waffle cone pressing
   onto its cusps. The camera-side half of the tooth swings away (cut-away) to show the layers: white enamel shell, cream
   dentin with glowing S-shaped tunnels (tubules) running from the enamel to the red pulp, a yellow nerve up the root canals.
   A worn patch opens in the enamel at the gum line; the gum pulls back to bare the root.
 * MACRO set (x = 8): a block of dentin, cut open on the front: vertical tunnels (cut in half on the front face) running down
   to the pulp layer and a yellow nerve. The left third is still covered by an enamel cap; the right part is bare, with open
   holes. Cold blue specks dive into the open holes, slide down the tunnels and ZAP the nerve; then toothpaste plugs pop into
   the holes and the specks bounce off.
Ending: a HARD (blue) and a SOFT (pink) toothbrush swing in on either side of the tooth (CTA). The white "dentist" card is 2D.
Frame i -> t = i/30, everything timed from timings.json. Writes shot/NNNN.png + shot/track.json.
Run:  BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py   |   bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy, bmesh
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]

# phrase map: 0 your teeth are full of tiny tunnels. | 1 ice cream finds them. | 2 it's not the ice cream. | 3 it's your
# enamel wearing thin. | 4 under that hard shell sits dentin, | 5 packed with microscopic tubes. | 6 those tubes run straight |
# 7 to the nerve in the middle of your tooth. | 8 worn enamel or pulled-back gums | 9 leave the tubes open. | 10 so the cold
# slips down the tubes | 11 and zaps the nerve. | 12 a sensitivity toothpaste helps block them, | 13 and a dentist can help. |
# 14 hard brush or soft: | 15 which one do you use? | 16 tell me in the comments.
B0 = 1.0; C0 = p0(1) - 0.08; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = p0(5) - 0.06
H0 = p0(6) - 0.08; I0 = p0(8) - 0.08; J0 = p0(9) - 0.06; K0 = p0(10) - 0.08; L0 = p0(12) - 0.08; M0 = p0(13) - 0.06
N0 = p0(14) - 0.08
TUNW = kw(0); FINDW = kw(1); ICEW = kw(2); ENAW = kw(3); DENW = kw(4); TUBEW = kw(5); NERVEW = kw(7); GUMW = kw(8)
OPENW = kw(9); ZAPW = kw(11); BLOCKW = kw(12); CTA0 = p1(16) + 0.15
RANGES = [(0.0, DUR + 0.05)]                             # R2: no flat white card, M stays in the 3D macro
FRAMES = [i for i in range(int(DUR * 30) + 1) if any(a <= i / 30 <= b for a, b in RANGES)]
MX = 8.0                                                   # macro set x offset


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u * u * u
def prog(t, t0, d): return clamp((t - t0) / d)
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def bump(t, c, w): return math.exp(-((t - c) / w) ** 2)


sc = bl.reset()
sc.cycles.transparent_max_bounces = 16
WBG = sc.world.node_tree.nodes["Background"]; WBG.inputs[0].default_value = (0.006, 0.01, 0.02, 1)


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


def polyline(pts, n=120):
    P_ = [Vector(p) for p in pts]; out = []
    for k in range(len(P_) - 1):
        a = P_[max(0, k - 1)]; b = P_[k]; c = P_[k + 1]; d = P_[min(len(P_) - 1, k + 2)]
        m_ = max(2, n // (len(P_) - 1))
        for j in range(m_):
            u = j / m_
            out.append(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3))
    out.append(P_[-1]); L = [0.0]
    for x, y in zip(out, out[1:]): L.append(L[-1] + (y - x).length)
    return out, L


def along(pl, u):
    vs, L = pl; d = clamp(u) * L[-1]
    for k in range(len(vs) - 1):
        if d <= L[k + 1] or k == len(vs) - 2:
            f = (d - L[k]) / max(1e-6, L[k + 1] - L[k]); return vs[k].lerp(vs[k + 1], clamp(f))


def ico(name, r, m, sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return o


def sphere(name, r, m, loc=(0, 0, 0), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return o


def to_mesh(o):
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH"); m = bpy.context.object; m.select_set(False); return m


def boolean(o, cutter, op="DIFFERENCE"):
    m = o.modifiers.new("b", "BOOLEAN"); m.object = cutter; m.operation = op; m.solver = "EXACT"
    try: m.material_mode = "TRANSFER"
    except Exception: pass
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="b"); return o


def cut(o, keep_pos_y, y0, m=None):
    cutter = bl.box(o.name + "_cut", (0, (y0 - 5) if keep_pos_y else (y0 + 5), 0), (20, 10, 20), 0)
    if m is not None: bl.assign(cutter, m)
    boolean(o, cutter); bpy.data.objects.remove(cutter); return o


def copy_obj(o, name):
    c = o.copy(); c.data = o.data.copy(); c.name = name; link(c); return c


# ---------------- materials ----------------
enamel_m = bl.mat_basic("enamel", (0.92, 0.95, 1.0), rough=0.1, coat=1.0, sss=0.05, sss_radius=(1.0, 0.9, 0.8))
bl.mat_noise_bump(enamel_m, scale=25.0, strength=0.05)
ENA_B = enamel_m.node_tree.nodes["Principled BSDF"]
ENA_B.inputs["Emission Color"].default_value = (0.3, 0.7, 1.0, 1); ENA_E = ENA_B.inputs["Emission Strength"]
root_m = bl.mat_basic("root", (0.86, 0.74, 0.52), rough=0.35, coat=0.4, sss=0.15, sss_radius=(1.0, 0.7, 0.4))
bl.mat_noise_bump(root_m, scale=40.0, strength=0.12)
dentin_m = bl.mat_basic("dentin", (0.85, 0.52, 0.16), rough=0.4, sss=0.05, sss_radius=(1.0, 0.7, 0.4))
bl.mat_noise_bump(dentin_m, scale=70.0, strength=0.12)
DEN_B = dentin_m.node_tree.nodes["Principled BSDF"]
DEN_B.inputs["Emission Color"].default_value = (1.0, 0.75, 0.35, 1); DEN_E = DEN_B.inputs["Emission Strength"]
pulp_m = bl.mat_basic("pulp", (0.62, 0.02, 0.06), rough=0.18, coat=1.0, sss=0.08, sss_radius=(1.0, 0.3, 0.3))
bl.mat_noise_bump(pulp_m, scale=60.0, strength=0.2)
lumen_m = bl.mat_basic("lumen", (0.32, 0.16, 0.1), rough=0.15, coat=0.8)
gum_m = bl.mat_basic("gum", (0.85, 0.32, 0.4), rough=0.22, coat=0.8, sss=0.3, sss_radius=(1.0, 0.35, 0.35))
bl.mat_noise_bump(gum_m, scale=50.0, strength=0.15)
nerve_m, NERVE_S = emit_mat("nerve", (1.0, 0.72, 0.08), 2.0)
pulse_m, _ = emit_mat("npulse", (1.0, 0.95, 0.7), 16.0)
tub_m = bl.mat_basic("tubule", (0.22, 0.1, 0.04), rough=0.3, emit=(0.35, 0.8, 1.0), emit_str=0.0)
TUB_S = tub_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
cold_m, COLD_S = emit_mat("cold", (0.2, 0.65, 1.0), 4.0)
plug_m = bl.mat_basic("plug", (0.95, 0.97, 1.0), rough=0.25, coat=1.0)
cream_m = bl.mat_basic("icecream", (0.98, 0.55, 0.66), rough=0.45, sss=0.35, sss_radius=(1.0, 0.6, 0.6))
bl.mat_noise_bump(cream_m, scale=18.0, strength=0.5)
cone_m = bl.mat_basic("cone", (0.72, 0.42, 0.14), rough=0.6)
nt_ = cone_m.node_tree; cb_ = nt_.nodes["Principled BSDF"]
wave = nt_.nodes.new("ShaderNodeTexWave"); wave.inputs["Scale"].default_value = 9.0; wave.bands_direction = "DIAGONAL"
wave2 = nt_.nodes.new("ShaderNodeTexWave"); wave2.inputs["Scale"].default_value = 9.0; wave2.bands_direction = "DIAGONAL"
wave2.inputs["Distortion"].default_value = 0.0
mapn = nt_.nodes.new("ShaderNodeMapping"); mapn.inputs["Scale"].default_value = (-1, 1, 1)
tc = nt_.nodes.new("ShaderNodeTexCoord"); nt_.links.new(tc.outputs["Object"], mapn.inputs[0]); nt_.links.new(mapn.outputs[0], wave2.inputs[0])
nt_.links.new(tc.outputs["Object"], wave.inputs[0])
mx_ = nt_.nodes.new("ShaderNodeMath"); mx_.operation = "MAXIMUM"
nt_.links.new(wave.outputs["Fac"], mx_.inputs[0]); nt_.links.new(wave2.outputs["Fac"], mx_.inputs[1])
bmp = nt_.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 1.0
wave.inputs["Distortion"].default_value = 0.0
cr_ = nt_.nodes.new("ShaderNodeValToRGB"); cr_.color_ramp.elements[0].color = (0.75, 0.45, 0.15, 1); cr_.color_ramp.elements[1].color = (0.35, 0.16, 0.04, 1)
nt_.links.new(mx_.outputs[0], cr_.inputs[0]); nt_.links.new(cr_.outputs[0], cb_.inputs["Base Color"])
nt_.links.new(mx_.outputs[0], bmp.inputs["Height"]); nt_.links.new(bmp.outputs["Normal"], cb_.inputs["Normal"])
frost_m = bl.mat_basic("frost", (0.85, 0.95, 1.0), rough=0.3, coat=0.5)
hard_m = bl.mat_basic("hardh", (0.1, 0.35, 0.95), rough=0.15, coat=1.0)
soft_m = bl.mat_basic("softh", (0.95, 0.3, 0.6), rough=0.15, coat=1.0)
bristle_m = bl.mat_basic("bristle", (0.95, 0.96, 1.0), rough=0.3, sss=0.2)
bristle2_m = bl.mat_basic("bristle2", (0.7, 0.88, 1.0), rough=0.35, sss=0.2)

# ---------------- tooth (z up, crown top ~0.6, gum line ~0, roots to ~-1.1) ----------------
def mball(m_, co, r, kind="BALL", a=None, b=None, sx=1, sy=1, sz=1):
    e = m_.elements.new(type=kind); e.radius = r
    if co is not None: e.co = co
    if kind == "CAPSULE":
        d = Vector(b) - Vector(a); e.co = (Vector(a) + Vector(b)) / 2; e.size_x = d.length / 2
        e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
    if kind == "ELLIPSOID": e.size_x, e.size_y, e.size_z = sx, sy, sz
    return e


def tooth_ball(name, k, res=0.012):
    """k = 1 outer surface, < 1 inner (dentin) layer"""
    mb = bpy.data.metaballs.new(name); mb.resolution = 0.03; mb.render_resolution = res; mb.threshold = 0.6
    mball(mb, (0, 0, 0.24), 0.7 * k, "ELLIPSOID", sx=0.9, sy=0.8, sz=0.5)                    # crown body
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            mball(mb, (0.23 * sx_ * k, 0.19 * sy_ * k, 0.42 - 0.08 * (1 - k)), 0.16 * k)       # cusps
    mball(mb, (0, 0, -0.04), 0.58 * k, "ELLIPSOID", sx=0.86, sy=0.76, sz=0.42)              # neck
    for sx_ in (-1, 1):
        mball(mb, None, 0.24 * k, "CAPSULE", a=(0.2 * sx_, 0, -0.12), b=(0.25 * sx_, 0, -0.55))   # roots (two segments)
        mball(mb, None, 0.17 * k, "CAPSULE", a=(0.25 * sx_, 0, -0.55), b=(0.31 * sx_, 0, -0.95))
    o = link(bpy.data.objects.new(name, mb)); o = to_mesh(o); o.name = name
    for pg in o.data.polygons: pg.use_smooth = True
    return o


OUTER = tooth_ball("outer", 1.0)
DENT = tooth_ball("dent", 0.78)
DENT.location = (0, 0, -0.045)
bpy.ops.object.select_all(action="DESELECT"); DENT.select_set(True); bpy.context.view_layer.objects.active = DENT
bpy.ops.object.transform_apply(location=True); DENT.select_set(False)

mbp = bpy.data.metaballs.new("pulp"); mbp.resolution = 0.03; mbp.render_resolution = 0.01; mbp.threshold = 0.6
mball(mbp, (0, 0, 0.1), 0.3, "ELLIPSOID", sx=0.85, sy=0.55, sz=0.45)
for sx_ in (-1, 1):
    mball(mbp, (0.15 * sx_, 0, 0.22), 0.1)
    mball(mbp, None, 0.075, "CAPSULE", a=(0.15 * sx_, 0, 0.0), b=(0.23 * sx_, 0, -0.5))
    mball(mbp, None, 0.055, "CAPSULE", a=(0.23 * sx_, 0, -0.5), b=(0.29 * sx_, 0, -0.9))
PULP = link(bpy.data.objects.new("pulp", mbp)); PULP = to_mesh(PULP); PULP.name = "pulp"
for pg in PULP.data.polygons: pg.use_smooth = True
for o_, m_ in ((OUTER, enamel_m), (DENT, dentin_m), (PULP, pulp_m)): bl.assign(o_, m_)
bpy.context.view_layer.update()


def hit(obj, origin, d):
    mw = obj.matrix_world.inverted(); ok, loc, nrm, _ = obj.ray_cast(mw @ Vector(origin), (mw.to_3x3() @ Vector(d)).normalized())
    return (obj.matrix_world @ loc, nrm) if ok else (Vector(origin), Vector((0, 0, 1)))


# tubule paths on the section plane: from the pulp out to the enamel (crown) / root surface (roots); gentle S-curves
PC = Vector((0, 0, 0.14)); TUBS = []
for k in range(23):
    ang = math.radians(14 + k * (152 / 22)); d = Vector((math.cos(ang), 0, math.sin(ang)))
    a, _ = hit(PULP, PC + d * 1.5, -d); b, _ = hit(DENT, PC + d * 1.5, -d)
    if (b - a).length < 0.06: continue
    n_ = Vector((-d.z, 0, d.x)); m1 = a.lerp(b, 0.33) + n_ * 0.025; m2 = a.lerp(b, 0.66) - n_ * 0.025
    TUBS.append([tuple(a), tuple(m1), tuple(m2), tuple(b)])
for sx_ in (-1, 1):
    for z in (-0.12, -0.24, -0.36, -0.48, -0.6, -0.72):
        cx_ = 0.15 + (0.21 - 0.15) * (-z / 0.5) if z > -0.5 else 0.21 + 0.05 * ((-z - 0.5) / 0.45)
        for side in (-1, 1):
            o_ = Vector((cx_ * sx_ + side * 0.6, 0, z)); a, _ = hit(PULP, o_, Vector((-side, 0, 0))); b, _ = hit(DENT, o_, Vector((-side, 0, 0)))
            if (b - a).length < 0.04 or (b - a).length > 0.35: continue
            TUBS.append([tuple(a), tuple(a.lerp(b, 0.5) + Vector((0, 0, 0.015))), tuple(b)])
print("[bl] tubules", len(TUBS), flush=True)
ENA_TOP, _ = hit(OUTER, (0.0, -1.5, 0.3), (0, 1, 0))
WORN_AT, WORN_N = hit(OUTER, (0.08, -1.5, 0.12), (0, 1, 0))

# layer shells (hollow, so the cut faces never overlap): enamel = outer - dentin (crown part enamel, root part cementum),
# dentin = dentin - pulp, pulp solid
SHELL = copy_obj(OUTER, "shell"); boolean(SHELL, DENT)
SHELL.data.materials.append(root_m)
for pg in SHELL.data.polygons:
    if pg.center.z < 0.02: pg.material_index = 1
DSHELL = copy_obj(DENT, "dshell"); boolean(DSHELL, PULP)
OUTER.hide_render = True; DENT.hide_render = True
for o_ in (SHELL, DSHELL, PULP):
    for pg in o_.data.polygons: pg.use_smooth = True

HALVES_F = []; HALVES_B = []
for o_, m_ in ((SHELL, enamel_m), (DSHELL, dentin_m), (PULP, pulp_m)):
    f_ = copy_obj(o_, o_.name + "_F")
    cut(o_, True, 0.0, m_); cut(f_, False, 0.0, m_)
    HALVES_B.append(o_); HALVES_F.append(f_)
# fix the section material of the enamel shell's root part: faces on the cut plane below the gum line = cementum
for o_ in (HALVES_B[0], HALVES_F[0]):
    for pg in o_.data.polygons:
        if pg.center.z < 0.02: pg.material_index = o_.data.materials.find("root") if "root" in o_.data.materials else pg.material_index
FRONT = link(bpy.data.objects.new("front_root", None))
for f_ in HALVES_F: f_.parent = FRONT
SH_PIVOT = Vector((-0.75, 0.0, 0.0))

# worn patch: a live boolean on the camera-side enamel half (sphere cutter slides in at the gum line)
WORN = sphere("worn_cut", 1.0, enamel_m, seg=32); WORN.hide_render = True; WORN.display_type = "WIRE"
wm_ = HALVES_F[0].modifiers.new("worn", "BOOLEAN"); wm_.object = WORN; wm_.operation = "DIFFERENCE"; wm_.solver = "EXACT"
wm_.material_mode = "TRANSFER"; bl.assign(WORN, dentin_m)

# tubules (glowing lines lying on the back half's cut face) + pulses
TUB_O = []
for k, pts in enumerate(TUBS):
    pts_ = [tuple(Vector(p) + Vector((0, -0.006, 0))) for p in pts]
    TUB_O.append(tube(f"tub{k}", pts_, 0.011, tub_m, res=8))
TUB_PL = [polyline([tuple(Vector(p) + Vector((0, -0.012, 0))) for p in pts], 40) for pts in TUBS]
TPUL = [ico(f"tp{k}", 0.016, cold_m, 1) for k in range(len(TUBS))]

# nerve: up each root canal into the pulp chamber, half sunk in the cut face
NERVE_PTS = []
for sx_ in (-1, 1):
    pts = [(0.27 * sx_, -0.004, -1.1), (0.24 * sx_, -0.004, -0.75), (0.2 * sx_, -0.004, -0.4), (0.15 * sx_, -0.004, -0.05),
           (0.1 * sx_, -0.004, 0.12), (0.13 * sx_, -0.004, 0.25)]
    tube(f"nerve{sx_}", pts, 0.022, nerve_m); NERVE_PTS.append(pts)
tube("nerve_x", [(-0.1, -0.004, 0.12), (0.0, -0.004, 0.16), (0.1, -0.004, 0.12)], 0.018, nerve_m)
NERVE_PL = [polyline(p_, 60) for p_ in NERVE_PTS]
NPUL = [ico(f"np{k}", 0.026, pulse_m, 1) for k in range(12)]

# gum (exterior): a rounded pink ridge the tooth stands in; slides down to bare the root ("pulled-back gums")
GUM = bl.box("gum", (0, 0.0, -0.62), (3.2, 1.6, 1.2), 0.0)
bv = GUM.modifiers.new("bv", "BEVEL"); bv.width = 0.3; bv.segments = 10
bl.assign(GUM, gum_m)
GZ0 = GUM.location.z
for pg in GUM.data.polygons: pg.use_smooth = True
NEIGH = []
for sx_ in (-1, 1):                                       # neighbour teeth, out of focus, sell "inside a mouth"
    n_ = copy_obj(OUTER, f"neigh{sx_}"); n_.hide_render = False; n_.location = (1.12 * sx_, 0.12, -0.03); n_.scale = (0.95, 0.95, 0.95)
    n_.rotation_euler = (0, 0, 0.15 * sx_); NEIGH.append(n_)

# ---------------- ice cream on a waffle cone ----------------
ICE = link(bpy.data.objects.new("ice_root", None))
SC = ico("scoop", 0.34, cream_m, 5); SC.parent = ICE
tx = bpy.data.textures.new("scn", "CLOUDS"); tx.noise_scale = 0.18
dm = SC.modifiers.new("d", "DISPLACE"); dm.texture = tx; dm.strength = 0.1
for k in range(5):                                        # rim drips
    ang = k * 1.3 + 0.4
    dr = ico(f"drip{k}", 0.075, cream_m, 3); dr.parent = ICE
    dr.location = (0.3 * math.cos(ang), 0.3 * math.sin(ang), -0.1 - 0.05 * (k % 2)); dr.scale = (1, 1, 1.6 + 0.4 * (k % 3))
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.31, radius2=0.02, depth=1.0, location=(0, 0, 0.52)); CONE = bpy.context.object
CONE.rotation_euler = (math.pi, 0, 0); bl.assign(CONE, cone_m); CONE.parent = ICE
for pg in CONE.data.polygons: pg.use_smooth = True
bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.07, location=(0, 0, 0.04)); LIP = bpy.context.object
bl.assign(LIP, cream_m); LIP.parent = ICE
for pg in LIP.data.polygons: pg.use_smooth = True
# scoop below the cone: the whole thing is upside down, pressing the scoop onto the cusps from above
ICE_REST = Vector((0.2, -0.05, 0.86)); ICE_ROT = (0.0, -0.75, 0.0)
FROST = []
rf = random.Random(3)
for k in range(40):
    o = ico(f"fr{k}", rf.uniform(0.006, 0.016), frost_m, 1)
    FROST.append((o, Vector((rf.uniform(-0.35, 0.35), rf.uniform(-0.4, 0.1), rf.uniform(0.35, 0.7))), rf.uniform(0, 6.28), rf.uniform(0.3, 0.8)))

# ---------------- toothbrushes (ending) ----------------
def brush(name, hm, bm, soft):
    root = link(bpy.data.objects.new(name, None))
    h = bl.box(name + "_h", (0, 0, -0.95), (0.16, 0.1, 1.5), 0.04); bl.assign(h, hm); h.parent = root
    hd = bl.box(name + "_hd", (0, 0, 0.05), (0.2, 0.1, 0.55), 0.04); bl.assign(hd, hm); hd.parent = root
    rb = random.Random(7 if soft else 8)
    for i in range(3):
        for j in range(7):
            x = (i - 1) * 0.055; z = -0.15 + j * 0.065
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.022 if not soft else 0.018, depth=0.22, location=(x, 0.16, z),
                                                rotation=(math.radians(90), 0, 0))
            b = bpy.context.object; bl.assign(b, bm if (i + j) % 2 == 0 else bristle2_m); b.parent = root
            if soft:
                b.rotation_euler = (math.radians(90 + rb.uniform(-12, 12)), math.radians(rb.uniform(-12, 12)), 0)
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.02, segments=12, ring_count=6, location=(x, 0.27, z)); tp = bpy.context.object
                bl.assign(tp, bm); tp.parent = root
            for pg in b.data.polygons: pg.use_smooth = True
    return root


HARD = brush("hard", hard_m, bristle_m, False); SOFT = brush("soft", soft_m, bristle_m, True)
BR_PARTS = [o for o in bpy.data.objects if o.parent in (HARD, SOFT)]

# ---------------- MACRO set: a block of dentin with tunnels ----------------
SLAB = bl.box("slab", (MX, 0.6, 0.125), (2.6, 1.2, 1.15), 0.0); bl.assign(SLAB, dentin_m)
TUBE_XS = [MX - 1.05 + 0.3 * k for k in range(8)]; TUBE_YS = [0.0, 0.3, 0.6, 0.9]
cyl = []
for x in TUBE_XS:
    for y in TUBE_YS:
        jx = 0.02 * math.sin(x * 13 + y * 7); bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.055, depth=1.4, location=(x + jx, y, 0.18))
        o = bpy.context.object; bl.assign(o, lumen_m); cyl.append(o)
bpy.ops.object.select_all(action="DESELECT")
for o in cyl: o.select_set(True)
bpy.context.view_layer.objects.active = cyl[0]; bpy.ops.object.join(); TCUT = bpy.context.object
boolean(SLAB, TCUT); bpy.data.objects.remove(TCUT)
PSLAB = bl.box("pslab", (MX, 0.6, -0.65), (2.6, 1.2, 0.5), 0.0); bl.assign(PSLAB, pulp_m)
MNERVE = tube("mnerve", [(MX - 1.35, 0.02, -0.6), (MX - 0.4, 0.02, -0.64), (MX + 0.4, 0.02, -0.58), (MX + 1.35, 0.02, -0.62)], 0.07, nerve_m)
ENAMEL_CAP = bl.box("ecap", (MX - 1.0, 0.6, 0.79), (0.75, 1.24, 0.18), 0.06); bl.assign(ENAMEL_CAP, enamel_m)
ENA_X1 = MX - 0.62                                          # tubes with x > ENA_X1 are bare (open holes)
OPEN_XS = [x for x in TUBE_XS if x > ENA_X1]
PLUGS = []
for x in OPEN_XS:
    for y in TUBE_YS:
        jx = 0.02 * math.sin(x * 13 + y * 7)
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.058, depth=0.16, location=(x + jx, y, 0.66)); pl_ = bpy.context.object
        bl.assign(pl_, plug_m)
        bv_ = pl_.modifiers.new("bv", "BEVEL"); bv_.width = 0.025; bv_.segments = 3
        PLUGS.append((pl_, y, x))
MFLOOR = bl.box("mfloor", (MX, 0.6, -0.95), (6, 6, 0.1), 0.0); bl.assign(MFLOOR, bl.mat_basic("mfl", (0.02, 0.03, 0.06), rough=0.4))
# cold specks: fall from above, dive into the front-row open tunnels (cut in half, so you see them inside), run down to the nerve
SPECK = []
rs = random.Random(9)
for k in range(30):
    x = rs.choice(OPEN_XS); o = ico(f"sp{k}", rs.uniform(0.028, 0.04), cold_m, 2)
    SPECK.append((o, x + 0.02 * math.sin(x * 13), rs.choice((0.0, 0.0, 0.0, 0.3)), rs.uniform(0, 1), rs.uniform(-0.25, 0.25)))
ZAP_RING = []

# ---------------- backdrop ----------------
rr = random.Random(5)
for k in range(16):
    col_ = (0.4, 0.7, 1.0) if k % 3 else (1.0, 0.55, 0.7)
    m_, _ = emit_mat(f"bk{k}", col_, rr.uniform(2, 6))
    for base in ((0, 0, 0), (MX, 0, 0)):
        sphere(f"bk{k}_{base[0]}", rr.uniform(0.08, 0.16), m_, loc=(base[0] + rr.uniform(-4, 4), rr.uniform(6, 10), rr.uniform(-2.5, 2.5)), seg=16)
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 12, 0), rotation=(math.radians(90), 0, 0)); back = bpy.context.object
bm_, BACK_S = emit_mat("backdrop", (0.02, 0.04, 0.09), 1.0); bl.assign(back, bm_)

# ---------------- lights + camera ----------------
for base in (Vector((0, 0, 0)), Vector((MX, 0, 0))):
    bl.area_light(tuple(base + Vector((1.8, -2.8, 2.2))), tuple(base + Vector((0, 0, 0.1))), 320, 2.0, (1.0, 0.96, 0.92))   # key
    bl.area_light(tuple(base + Vector((-2.0, 1.6, 1.6))), tuple(base + Vector((0, 0, 0.2))), 420, 1.2, (0.45, 0.7, 1.0))   # cold rim
    bl.area_light(tuple(base + Vector((2.2, 1.2, 0.6))), tuple(base + Vector((0, 0, 0.2))), 220, 1.0, (0.55, 0.78, 1.0))   # rim 2
    bl.area_light(tuple(base + Vector((-0.6, -2.4, -0.6))), tuple(base + Vector((0, 0, 0.0))), 90, 3.0, (0.8, 0.85, 1.0))  # fill
INSIDE = bl.area_light((0.2, -1.8, 0.2), (0, 0, -0.1), 0.0, 1.8, (1.0, 0.94, 0.9))
for L_ in [o for o in bpy.data.objects if o.type == "LIGHT"]: L_.visible_camera = False
cam = bl.camera((0.9, -2.6, 0.9), (0, 0, 0.2), lens=40)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
M = Vector((MX, 0, 0))


def open_amt(t):
    if B0 <= t < C0: return eout(prog(t, B0 + 0.05, 0.4))
    if F0 <= t < G0 or H0 <= t < I0: return 1.0
    return 0.0


def cam_pose(t):
    """(location, target, lens, fstop)"""
    if t < B0:                                   # A: 3/4 front, low, the scoop presses onto the molar, push-in
        u = ease(prog(t, 0, B0))
        return vlerp((0.5, -2.0, 0.42), (0.42, -1.72, 0.4), u), vlerp((0.14, 0, 0.46), (0.14, 0, 0.46), u), 34 + 4 * u, 4.0
    if t < C0:                                   # B: straight-on, the tooth opens (cut-away, glowing tunnels)
        u = ease(prog(t, B0, C0 - B0))
        return vlerp((0.0, -3.0, -0.05), (0.0, -2.6, -0.02), u), Vector((0.0, 0, -0.18)), 44, 6.0
    if t < D0:                                   # C: macro, cold specks dive into the open holes
        u = ease(prog(t, C0, D0 - C0))
        return vlerp(M + Vector((0.9, -2.2, 1.7)), M + Vector((0.75, -1.9, 1.45)), u), M + Vector((0.2, 0.3, 0.3)), 40, 4.0
    if t < E0:                                   # D: wide exterior, the scoop lifts away (not the ice cream)
        u = ease(prog(t, D0, E0 - D0))
        return vlerp((-0.9, -2.5, 0.6), (-0.75, -2.25, 0.55), u), Vector((0.15, 0, 0.45)), 34, 5.6
    if t < F0:                                   # E: close on the front face at the gum line, the enamel wears through
        u = ease(prog(t, E0, F0 - E0))
        return vlerp((0.4, -1.75, 0.25), (0.3, -1.45, 0.17), u), WORN_AT + Vector((0, 0, 0.05)), 46, 3.2
    if t < G0:                                   # F: cut-away, the dentin layer glows
        u = ease(prog(t, F0, G0 - F0))
        return vlerp((0.5, -2.8, 0.2), (0.35, -2.4, 0.15), u), Vector((0.0, 0, -0.05)), 40, 6.0
    if t < H0:                                   # G: macro, the tunnels
        u = ease(prog(t, G0, H0 - G0))
        return vlerp(M + Vector((-0.6, -2.6, 0.9)), M + Vector((-0.4, -2.2, 0.7)), u), M + Vector((0.1, 0.3, 0.05)), 38, 5.6
    if t < I0:                                   # H: cut-away, tunnels light up and pulse to the nerve
        u = ease(prog(t, H0, I0 - H0))
        return vlerp((0.0, -3.2, 0.3), (-0.05, -2.6, 0.1), u), vlerp((0.0, 0, 0.05), (0.0, 0, -0.15), u), 40, 6.0
    if t < J0:                                   # I: exterior, the gum slides down (pulled-back gums) + worn patch
        u = ease(prog(t, I0, J0 - I0))
        return vlerp((0.6, -2.1, 0.15), (0.5, -1.85, 0.1), u), Vector((0.08, 0, 0.0)), 36, 4.5
    if t < K0:                                   # J: macro from above, open holes vs enamel-covered part
        u = ease(prog(t, J0, K0 - J0))
        return vlerp(M + Vector((-0.4, -1.3, 2.4)), M + Vector((-0.3, -1.1, 2.15)), u), M + Vector((-0.25, 0.45, 0.55)), 34, 5.0
    if t < L0:                                   # K: macro front, specks slide down the tunnels, the nerve ZAPS
        u = ease(prog(t, K0, L0 - K0))
        return vlerp(M + Vector((0.6, -2.8, 0.4)), M + Vector((0.5, -2.4, 0.15)), u), M + Vector((0.35, 0.2, -0.05)), 38, 5.6
    if t < N0:                                   # L: macro, plugs pop into the holes, specks bounce
        u = ease(prog(t, L0, M0 - L0)); u2 = ease(prog(t, M0, N0 - M0))
        p_ = vlerp(M + Vector((1.0, -1.9, 1.9)), M + Vector((0.85, -1.6, 1.6)), u).lerp(M + Vector((0.2, -1.2, 1.1)), u2 * 0.8)
        return p_, vlerp(M + Vector((0.4, 0.4, 0.55)), M + Vector((0.5, 0.3, 0.7)), u2), 40, 4.5
    u = ease(prog(t, N0, DUR - N0))              # N: wide exterior, two brushes swing in
    return vlerp((0.0, -2.75, 0.55), (0.0, -2.45, 0.5), u), Vector((0.0, 0, 0.3)), 33, 6.0


def ice_pose(t):
    """(loc offset, visible)"""
    if t < B0:
        u = eout(prog(t, 0.0, 0.3)); press = 0.03 * math.sin(prog(t, 0.3, 0.6) * math.pi)
        return Vector((0.08, 0, 0.14)) * (1 - u) + Vector((0, 0, -press)), True
    if D0 <= t < E0:
        u = ease(prog(t, ICEW + 0.15, 0.6)); return Vector((0.5, 0, 0.9)) * u, True
    return Vector((0, 0, 0)), False


def apply(t):
    loc, tg, lens, fs = cam_pose(t)
    cam.location = loc; bl.look_at(cam, tg); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(loc) - Vector(tg)).length; cam.data.dof.aperture_fstop = fs
    o = open_amt(t)
    FRONT.rotation_euler = (0, 0, -1.25 * o)
    FRONT.location = SH_PIVOT - Matrix.Rotation(-1.25 * o, 3, "Z") @ SH_PIVOT + Vector((0, -0.3 * o, 0))
    for f_ in HALVES_F: f_.hide_render = o > 0.999
    INSIDE.data.energy = 45.0 * o
    cut_view = o > 0.01 or (B0 <= t < C0)
    GUM.hide_render = cut_view
    for n_ in NEIGH: n_.hide_render = cut_view
    # gum recession (from "pulled-back gums", stays down for the rest of the exterior shots)
    gd = 0.0
    if t >= I0 - 0.1: gd = ease(prog(t, I0 + 0.15, 1.1)) if t < N0 else 0.0
    GUM.location = (0, 0, GZ0 - 0.24 * gd)
    # worn patch
    wr = 0.0
    if E0 <= t < F0: wr = eout(prog(t, ENAW - 0.1, 0.7))
    elif I0 <= t < J0: wr = 1.0
    WORN.location = WORN_AT + Vector((0, -0.13, 0.0)) + Vector((0, 0.1, 0)) * wr
    WORN.scale = (0.12, 0.1, 0.085); wm_.show_render = wr > 0.01
    ENA_E.default_value = 0.0
    # ice cream
    off, vis = ice_pose(t)
    ICE.location = ICE_REST + off; ICE.rotation_euler = ICE_ROT
    for ch in [ICE] + list(ICE.children): ch.hide_render = not vis
    for fo, base, ph, sp in FROST:
        fo.hide_render = not (t < B0)
        a_ = t * sp + ph
        fo.location = base + Vector((0.06 * math.sin(a_ * 2.0), 0.0, -0.25 * ((t * sp + ph) % 1.0)))
    if t < B0: ENA_E.default_value = 0.6 * bump(t, 0.55, 0.25)
    # tubules glow
    tg_ = 0.0
    if B0 <= t < C0: tg_ = 1.5 * ease(prog(t, TUNW - 0.2, 0.4))
    if F0 <= t < G0: tg_ = 0.6
    if H0 <= t < I0: tg_ = 1.0 + 2.0 * ease(prog(t, H0 + 0.2, 0.5))
    TUB_S.default_value = tg_
    DEN_E.default_value = 0.35 * bump(t, DENW + 0.25, 0.35) if F0 <= t < G0 else 0.0
    for k, (tp, pl) in enumerate(zip(TPUL, TUB_PL)):
        tp.hide_render = True
        if (B0 + 0.3 <= t < C0) or (H0 <= t < I0):
            t0_ = (B0 + 0.3) if t < C0 else (H0 + 0.25)
            u = ((t - t0_) * 0.9 + (k * 0.37) % 1.0) % 1.0
            tp.location = along(pl, 1 - u); tp.hide_render = False
    nf = 0.0
    if H0 <= t < I0: nf = ease(prog(t, NERVEW - 0.1, 0.3))
    if K0 <= t < L0: nf = 3.0 * bump(t, ZAPW + 0.15, 0.3) + 0.4
    NERVE_S.default_value = 2.0 + 10.0 * nf
    for k, np_ in enumerate(NPUL):
        np_.hide_render = True
        if H0 <= t < I0 and t > NERVEW - 0.1:
            u = ((t - NERVEW) * 0.8 + k / 12) % 1.0; np_.location = along(NERVE_PL[k % 2], u); np_.hide_render = False
    # brushes
    bu = ease(prog(t, N0 + 0.05, 0.7)) if t >= N0 else 0.0
    for root_, sx_ in ((HARD, -1), (SOFT, 1)):
        root_.location = (sx_ * (0.68 + 1.6 * (1 - bu)), -0.3, 0.55)
        root_.rotation_euler = (0, -sx_ * (0.42 + 0.6 * (1 - bu)) + 0.04 * math.sin(t * 3 + sx_), sx_ * math.radians(115))
        root_.scale = (1.25, 1.25, 1.25)
        hid = t < N0
        root_.hide_render = hid
        for ch in root_.children: ch.hide_render = hid
    # macro: specks + plugs
    for pl_, y, x in PLUGS:
        if t >= L0:
            g = eout(prog(t, BLOCKW - 0.15 + 0.04 * ((x * 7 + y * 3) % 1.0) * 5, 0.25)); pl_.scale = (1, 1, max(0.001, g))
            pl_.location.z = 0.66 + 0.3 * (1 - g); pl_.hide_render = g < 0.02
        else:
            pl_.hide_render = True
    for so, x, y, ph, dx in SPECK:
        so.hide_render = True
        if C0 <= t < D0 or J0 <= t < L0 or L0 <= t < N0:
            if L0 <= t:                                            # blocked: fall, bounce off the plugs
                s = ((t - L0) * 0.8 + ph) % 1.0; z = 1.8 - 3.0 * s
                if z < 0.78: z = 0.78 + 0.6 * abs(math.sin((0.78 - z) * 3.0)) * (1 - prog(t, BLOCKW, 0.01) * 0.0)
                so.location = (x + dx * 0.3, y - 0.12, z) if t > BLOCKW else (x, y, max(0.0, z)); so.hide_render = t < BLOCKW + 0.1 and z < 0.78
                continue
            t0_ = C0 if t < D0 else J0
            s = ((t - t0_) * (0.55 if t < D0 else 0.45) + ph) % 1.0
            z = 1.9 - 2.65 * s
            if z < -0.45: z = -0.45
            so.location = (x + (dx * max(0.0, z - 0.75) * 0.6), y, z); so.hide_render = False


TRACK_PTS = {"scoop": lambda: ICE.matrix_world.translation.copy(), "crown": lambda: Vector((0.0, 0, 0.55)),
             "enamel": lambda: Vector((-0.33, 0, 0.36)), "dentin": lambda: Vector((-0.2, 0, 0.0)), "pulp": lambda: Vector((0.0, 0, 0.14)),
             "nerve": lambda: Vector((0.21, 0, -0.45)), "worn": lambda: WORN_AT.copy(), "gumline": lambda: Vector((0.0, -0.38, -0.12)),
             "root": lambda: Vector((0.25, -0.2, -0.2)), "mtop": lambda: M + Vector((0.45, 0.3, 0.72)), "mcap": lambda: M + Vector((-1.0, 0.3, 0.88)),
             "mchan": lambda: M + Vector((0.45, 0.0, 0.1)), "mnerve": lambda: M + Vector((0.4, 0.02, -0.58)), "mplug": lambda: M + Vector((0.45, 0.45, 0.74)),
             "hard": lambda: HARD.matrix_world.translation.copy(), "soft": lambda: SOFT.matrix_world.translation.copy(),
             "tooth": lambda: Vector((0, 0, 0.2))}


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
