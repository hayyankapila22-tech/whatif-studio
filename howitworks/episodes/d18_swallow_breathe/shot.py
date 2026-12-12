"""D18 Blender hero scene — x-ray glass head in profile (facing right) with the throat inside: nasal passage, mouth,
shared throat, windpipe (front, cyan, cartilage rings, voice box) and food pipe (back, warm). The yellow flap
(epiglottis) folds down over the windpipe on every swallow, the voice box lifts, the back of the mouth (soft palate)
seals the nose, cyan air specks stream in and freeze while the windpipe is shut, the food ball slides past.
Everything is driven per frame from episode time t (frame i -> t = i/30) and timings.json, in a frame_change handler.
Renders only the Blender ranges (RANGES); 2D inserts cover the rest. Writes shot/NNNN.png (absolute frame numbers) and
shot/track.json (screen positions of key points, every frame) for the 2D labels.
Run:  BL_TEST=<frame> bash ../../tools/blender/render.sh shot.py   |   bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]

AIRW = kw(5); FOODW = kw(6); UPW = kw(8); DOWNW = kw(9); SEALW = wt(11, 6); NOSEW = kw(11)
LAUGH = wt(14, 0); SOON = kw(15); WRONG = kw(16); COUGH = kw(17); OUTW = kw(17, 1)
RANGES = [(0.0, 16.4), (17.9, 20.4), (23.4, DUR + 0.05)]
FRAMES = [i for i in range(int(DUR * 30) + 2) if any(a <= i / 30 <= b for a, b in RANGES)]


def V(x, y, depth=0.0):
    return Vector(((x - 600) / 300, depth, (1000 - y) / 300))


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def prog(t, t0, d): return clamp((t - t0) / d)


# ---------------- scene ----------------
sc = bl.reset()
sc.cycles.transparent_max_bounces = 24
sc.render.film_transparent = False
wn = sc.world.node_tree.nodes["Background"]; wn.inputs[0].default_value = (0.006, 0.010, 0.018, 1)
bl.area_light((3.0, -4.0, 3.5), (0, 0, 0), 500, 3.0)
bl.area_light((-3.5, 2.5, 2.0), (0, 0, 0), 400, 1.5, (0.55, 0.75, 1.0))
bl.area_light((0.5, -5, -2.5), (0, 0, -0.5), 120, 4.0, (0.8, 0.6, 1.0))


def xray_mat(name, color, edge=2.0, fill=0.12, fill_emit=0.0):
    """see-through material: glowing rim (facing-ratio), faint tinted fill, rest transparent"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = edge
    pb = nt.nodes.new("ShaderNodeBsdfPrincipled"); pb.inputs["Base Color"].default_value = (*color, 1)
    pb.inputs["Roughness"].default_value = 0.3
    pb.inputs["Emission Color"].default_value = (*color, 1); pb.inputs["Emission Strength"].default_value = fill_emit
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.0
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMixShader"); m1.inputs["Fac"].default_value = fill
    nt.links.new(tr.outputs[0], m1.inputs[1]); nt.links.new(pb.outputs[0], m1.inputs[2])
    m2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(pw.outputs[0], m2.inputs["Fac"]); nt.links.new(m1.outputs[0], m2.inputs[1]); nt.links.new(em.outputs[0], m2.inputs[2])
    nt.links.new(m2.outputs[0], out.inputs["Surface"])
    tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = 18; tex.inputs["Detail"].default_value = 6
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.01
    nt.links.new(tex.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], pb.inputs["Normal"])
    pb.inputs["Coat Weight"].default_value = 0.6; pb.inputs["Coat Roughness"].default_value = 0.15
    return m, em.inputs["Strength"], pb.inputs["Emission Strength"], m1.inputs["Fac"]


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m, em.inputs["Strength"]


ROOT = bpy.data.objects.new("root", None); sc.collection.objects.link(ROOT)


def parent(o, p):
    bpy.context.view_layer.update(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); return o


# head: extruded profile with rounded edges, x-ray shell
pts = json.load(open(os.path.join(HERE, "head_pts.json")))
for _ in range(5):                                           # round off sharp notches (nostril, lips) -> no bevel tearing
    n_ = len(pts); pts = [((pts[k - 1][0] + 2 * pts[k][0] + pts[(k + 1) % n_][0]) / 4, (pts[k - 1][1] + 2 * pts[k][1] + pts[(k + 1) % n_][1]) / 4) for k in range(n_)]
cu = bpy.data.curves.new("head", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
cu.extrude = 0.46; cu.bevel_depth = 0.08; cu.bevel_resolution = 4
sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
for k, (x, y) in enumerate(pts):
    v = V(x, y); sp.points[k].co = (v.x, v.z, 0, 1)
sp.use_cyclic_u = True
head = bpy.data.objects.new("head", cu); sc.collection.objects.link(head)
head.rotation_euler = (math.radians(90), 0, 0)
head_m, HEAD_EDGE, _, _ = xray_mat("head_x", (0.5, 0.74, 1.0), edge=1.5, fill=0.015, fill_emit=0.0)
cu.materials.append(head_m); parent(head, ROOT)

# eye
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=V(735, 700, -0.5)); eye = bpy.context.object; bl.smooth(eye, 1)
bl.assign(eye, emit_mat("eye", (0.75, 0.88, 1.0), 2.5)[0]); parent(eye, ROOT)


def tube(name, pts_px, r, mat, res=12):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 6
    c.use_fill_caps = False
    s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts_px) - 1)
    for k, (x, y) in enumerate(pts_px):
        bp = s.bezier_points[k]; bp.co = V(x, y); bp.handle_left_type = bp.handle_right_type = "AUTO"
    c.resolution_u = res
    o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); c.materials.append(mat); parent(o, ROOT); return o


FLESH = (1.0, 0.42, 0.38); AIRC = (0.35, 0.85, 1.0); FOODC = (1.0, 0.55, 0.25); YEL = (1.0, 0.82, 0.12)
throat_m, _, _, _ = xray_mat("throat", FLESH, edge=1.4, fill=0.22, fill_emit=0.15)
nose_m, NOSE_EDGE, NOSE_FILL, _ = xray_mat("nasal", AIRC, edge=1.3, fill=0.18, fill_emit=0.2)
wind_m, WIND_EDGE, WIND_FILL, _ = xray_mat("windpipe", AIRC, edge=1.6, fill=0.2, fill_emit=0.2)
food_m, FOOD_EDGE, FOOD_FILL, _ = xray_mat("foodpipe", FOODC, edge=1.4, fill=0.22, fill_emit=0.15)
mouth_m, _, _, _ = xray_mat("mouth", (1.0, 0.35, 0.45), edge=1.0, fill=0.25, fill_emit=0.1)

NASAL = [(868, 874), (790, 848), (700, 838), (622, 852), (592, 900)]
PHAR = [(592, 880), (578, 960), (582, 1050), (580, 1150), (568, 1260), (562, 1420), (560, 1850)]
MOUTH = [(772, 955), (710, 958), (640, 968), (596, 985)]
tube("nasal", NASAL, 0.05, nose_m)
tube("pharynx", PHAR[:4], 0.075, throat_m)
tube("foodpipe", PHAR[3:], 0.068, food_m)
tube("mouth", MOUTH, 0.06, mouth_m)
tube("larynx_inlet", [(584, 1075), (604, 1112), (622, 1132)], 0.06, throat_m)
# tongue
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=V(700, 1012)); tg = bpy.context.object
tg.scale = (0.25, 0.13, 0.06); tg.rotation_euler = (0, math.radians(8), 0); bl.smooth(tg, 1)
bl.assign(tg, xray_mat("tongue", (1.0, 0.4, 0.5), edge=1.0, fill=0.3, fill_emit=0.12)[0]); parent(tg, ROOT)

# voice-box group (lifts on a swallow): windpipe + rings + voice box + flap hinge
LAR = bpy.data.objects.new("larynx_grp", None); sc.collection.objects.link(LAR); LAR.location = V(626, 1160); parent(LAR, ROOT)
LAR0 = LAR.location.copy()
wp = tube("windpipe", [(626, 1128), (626, 1300), (626, 1500), (626, 1850)], 0.08, wind_m); parent(wp, LAR)
ring_m = bl.mat_basic("rings", (0.92, 0.95, 1.0), rough=0.35, emit=(0.7, 0.9, 1.0), emit_str=0.6)
for k in range(18):
    yy = 1225 + k * 32
    bpy.ops.mesh.primitive_torus_add(major_radius=0.083, minor_radius=0.011, location=V(626, yy))
    r_ = bpy.context.object; bl.smooth(r_, 0); bl.assign(r_, ring_m); parent(r_, LAR)
vb_m, VB_EDGE, VB_FILL, _ = xray_mat("voicebox", (0.92, 0.95, 1.0), edge=2.0, fill=0.25, fill_emit=0.25)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.112, depth=0.22, location=V(628, 1172)); vb = bpy.context.object
bl.smooth(vb, 0); bl.assign(vb, vb_m); parent(vb, LAR)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=V(652, 1158)); apple = bpy.context.object   # adam's-apple bump
apple.scale = (0.9, 1.3, 1.2); bl.smooth(apple, 1); bl.assign(apple, vb_m); parent(apple, LAR)
# vocal cords hint: a bright line across the voice box
vc_m, VC_EM = emit_mat("cords", (1.0, 1.0, 1.0), 0.0)
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.012, depth=0.2, location=V(626, 1185), rotation=(0, math.radians(90), 0))
vc = bpy.context.object; bl.assign(vc, vc_m); parent(vc, LAR)

# the flap (epiglottis), hinged at the front lip of the voice box
FL = bpy.data.objects.new("flap_hinge", None); sc.collection.objects.link(FL); FL.location = V(656, 1126); parent(FL, LAR)
flap_m = bl.mat_basic("flap", YEL, rough=0.35, sss=0.2, sss_radius=(1, 0.8, 0.3), emit=YEL, emit_str=0.9)
FLAP_EM = flap_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 0)); fl = bpy.context.object
fl.scale = (0.022, 0.085, 0.15); bl.smooth(fl, 1); bl.assign(fl, flap_m)
fl.location = FL.location + Vector((0, 0, 0.14)); parent(fl, FL)
FLAP_OPEN, FLAP_SHUT = math.radians(-18), math.radians(-102)

# soft palate (back of the roof of the mouth): hangs down, lifts to seal the nose
SP = bpy.data.objects.new("palate_hinge", None); sc.collection.objects.link(SP); SP.location = V(652, 934); parent(SP, ROOT)
pal_m = bl.mat_basic("palate", (1.0, 0.45, 0.5), rough=0.4, sss=0.2, emit=(1.0, 0.45, 0.5), emit_str=0.5)
PAL_EM = pal_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
PAL_ES = pal_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
bpy.ops.mesh.primitive_uv_sphere_add(radius=1); spo = bpy.context.object
spo.scale = (0.03, 0.085, 0.13); bl.smooth(spo, 1); bl.assign(spo, pal_m)
spo.location = SP.location + Vector((0, 0, 0.11)); parent(spo, SP)
PAL_OPEN, PAL_SEAL = math.radians(-132), math.radians(-62)

# the food ball
ball_m = bl.mat_noise_bump(bl.mat_basic("ball", FOODC, rough=0.35, sss=0.3, sss_radius=(1, 0.5, 0.25), coat=0.4, emit=FOODC, emit_str=0.6), scale=14, strength=0.6)
BALL_COL = ball_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
BALL_BASE = ball_m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.072, segments=48, ring_count=24); ball = bpy.context.object
bl.smooth(ball, 1); bl.assign(ball, ball_m); parent(ball, ROOT)

# air specks (inhale path) + cough burst specks
air_m, AIR_EM = emit_mat("air", (0.55, 0.95, 1.0), 7.0)
cough_m, _ = emit_mat("cough", (0.85, 1.0, 1.0), 9.0)
AIRPATH = [(900, 868), (868, 872), (790, 848), (700, 838), (622, 852), (592, 900), (580, 990), (588, 1080), (615, 1128),
           (626, 1180), (626, 1300), (626, 1450), (626, 1650), (626, 1850)]
COUGHPATH = [(626, 1330), (626, 1170), (610, 1090), (596, 1000), (650, 970), (740, 960), (820, 952), (1000, 930), (1200, 900)]
SPECKS, CSPECKS = [], []
for k in range(48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.021, segments=12, ring_count=8); s_ = bpy.context.object
    bl.assign(s_, air_m); parent(s_, ROOT); SPECKS.append(s_)
for k in range(34):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.02, segments=12, ring_count=8); s_ = bpy.context.object
    bl.assign(s_, cough_m); parent(s_, ROOT); CSPECKS.append(s_)


def polyline(pp):
    vs = [V(*p) for p in pp]; L = [0.0]
    for a, b in zip(vs, vs[1:]): L.append(L[-1] + (b - a).length)
    return vs, L


def along(pl, u):
    vs, L = pl; d = clamp(u) * L[-1]
    for k in range(len(vs) - 1):
        if d <= L[k + 1] or k == len(vs) - 2:
            f = (d - L[k]) / max(1e-6, L[k + 1] - L[k]); return vs[k].lerp(vs[k + 1], clamp(f))


PL_AIR = polyline(AIRPATH); PL_COUGH = polyline(COUGHPATH)
BALLPATH = [(790, 960), (720, 962), (640, 972), (596, 1000), (583, 1060), (580, 1150), (570, 1260), (563, 1450), (560, 1850)]
WRONGPATH = [(790, 960), (720, 962), (640, 972), (596, 1000), (583, 1060), (604, 1112), (624, 1160), (626, 1240), (626, 1300)]
PL_BALL = polyline(BALLPATH); PL_WRONG = polyline(WRONGPATH)
def frac(pl, idx): return pl[1][idx] / pl[1][-1]
U_TOP, U_FLAP = frac(PL_BALL, 3), frac(PL_BALL, 5)
UW_TOP, UW_HOLD = frac(PL_WRONG, 3), frac(PL_WRONG, 4)


def keys(t, ks):
    """piecewise eased interpolation over [(t, v), ...]"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, va), (b, vb_) in zip(ks, ks[1:]):
        if t <= b: return va + (vb_ - va) * ease((t - a) / max(1e-6, b - a))
    return ks[-1][1]


# ---------------- choreography (episode time) ----------------
def flap(t):
    return keys(t, [(0.72, 0), (1.02, 1), (3.45, 1), (3.75, 0),
                    (5.82, 0), (6.1, 1), (7.75, 1), (8.0, 0),
                    (15.1, 0), (15.45, 1), (23.0, 1), (23.3, 0),
                    (24.4, 0), (24.85, 0.55), (SOON - 0.25, 0.55), (SOON - 0.05, 0)])


def lift(t):
    return keys(t, [(0.62, 0), (0.92, 1), (3.45, 1), (3.75, 0),
                    (5.72, 0), (6.02, 1), (7.75, 1), (8.0, 0),
                    (UPW - 0.2, 0), (UPW + 0.12, 1), (23.0, 1), (23.3, 0),
                    (24.3, 0), (24.75, 0.6), (SOON - 0.25, 0.6), (SOON - 0.05, 0)])


def palate(t):
    return keys(t, [(0.6, 0), (0.88, 1), (3.4, 1), (3.7, 0),
                    (5.7, 0), (6.0, 1), (7.7, 1), (7.95, 0),
                    (SEALW - 0.1, 0), (SEALW + 0.3, 1), (23.0, 1), (23.3, 0)])


def ball_state(t):
    """-> (position, visible, wrongness 0..1)"""
    for t0, t1, ks in ((-0.8, 3.0, [(-0.8, 0.0), (0.72, U_TOP), (1.25, (U_TOP + U_FLAP) / 2), (1.55, U_FLAP), (3.0, 1.0)]),
                       (4.7, 8.0, [(4.7, 0.0), (5.85, U_TOP), (6.3, (U_TOP + U_FLAP) / 2), (6.6, U_FLAP), (8.0, 1.0)]),
                       (11.4, 16.9, [(11.4, 0.0), (13.2, U_TOP), (15.3, U_TOP + 0.75 * (U_FLAP - U_TOP)), (15.8, U_FLAP), (16.9, 1.0)])):
        if t0 <= t <= t1: return along(PL_BALL, keys(t, ks)), True, 0.0
    if 23.0 <= t < COUGH:
        u = keys(t, [(23.0, 0.0), (24.3, UW_TOP), (25.0, UW_HOLD), (WRONG - 0.5, UW_HOLD), (WRONG + 0.3, 1.0)])
        return along(PL_WRONG, u), True, ease(prog(t, WRONG - 0.4, 0.5))
    if COUGH <= t <= COUGH + 1.3:
        return along(PL_COUGH, keys(t, [(COUGH, 0.0), (COUGH + 0.25, 0.25), (COUGH + 1.0, 1.0)])), True, 1.0 - prog(t, COUGH + 0.4, 0.5)
    return Vector((0, 30, 0)), False, 0.0


def flow_speed(t):
    blocked = max(flap(t), palate(t) * 0.9)
    v = 0.16 * (1 - blocked)
    if SOON - 0.1 <= t <= SOON + 1.0: v += 0.9 * (1 - prog(t, SOON + 0.4, 0.6))           # air rushes in too soon
    if WRONG + 0.2 <= t <= COUGH + 1.6: v *= 0.0                                         # choking -> cough
    return v


# integrate the flow (speck phase) on a fine grid once
_DT = 1 / 240; _FLOW = [0.0]
for k in range(int((DUR + 2) / _DT)): _FLOW.append(_FLOW[-1] + flow_speed(k * _DT) * _DT)
def flow_pos(t): return _FLOW[max(0, min(len(_FLOW) - 1, int(t / _DT)))]


def shake(t):
    a = 0.0
    if LAUGH - 0.05 <= t <= LAUGH + 1.1: a += 1.8 * (1 - prog(t, LAUGH, 1.1)) * math.sin((t - LAUGH) * 2 * math.pi * 7)
    if COUGH <= t <= COUGH + 0.7: a += 3.0 * (1 - prog(t, COUGH, 0.7)) * math.sin((t - COUGH) * 2 * math.pi * 9)
    return math.radians(a)


# camera keys: (t, target px, offset (world), lens)
CAMK = [(-1.0, (612, 1030), (0.0, -5.1, 0.05)), (3.85, (615, 1045), (0.05, -4.4, 0.08)),
        (4.55, (628, 1112), (0.35, -2.15, 0.15)), (7.7, (628, 1118), (0.45, -1.85, 0.2)),
        (8.45, (603, 1200), (1.55, -2.85, 0.5)), (11.5, (603, 1180), (1.85, -2.55, 0.6)),
        (12.2, (618, 1118), (1.15, -1.6, 0.35)), (16.4, (618, 1124), (0.75, -1.32, 0.25)),
        (17.9, (650, 905), (0.35, -2.0, 0.15)), (20.4, (645, 910), (0.22, -1.62, 0.1)),
        (23.4, (650, 1040), (0.25, -3.5, 0.1)), (26.3, (632, 1085), (0.35, -2.75, 0.15)),
        (27.0, (626, 1122), (0.45, -2.2, 0.2)), (COUGH - 0.05, (626, 1122), (0.5, -2.0, 0.2)),
        (COUGH + 0.75, (690, 1030), (0.3, -3.7, 0.1)), (DUR + 0.5, (695, 1020), (0.3, -4.0, 0.1))]


def cam_pose(t):
    for (a, ta, oa), (b, tb, ob) in zip(CAMK, CAMK[1:]):
        if t <= b:
            u = ease((t - a) / (b - a)) if b - a > 0 else 1
            tgt = V(*ta).lerp(V(*tb), u); off = Vector(oa).lerp(Vector(ob), u); return tgt, tgt + off
    tgt = V(*CAMK[-1][1]); return tgt, tgt + Vector(CAMK[-1][2])


FOC = bpy.data.objects.new("focus", None); sc.collection.objects.link(FOC)
cam = bl.camera((0, -5, 0), (0, 0, 0), lens=50, dof_obj=FOC, fstop=4.0)
cam.data.clip_start = 0.05


def apply(t):
    tgt, loc = cam_pose(t)
    drift = Vector((0.03 * math.sin(t * 0.7), 0, 0.02 * math.sin(t * 0.9 + 1)))
    cam.location = loc + drift; bl.look_at(cam, tgt + drift * 0.5)
    FOC.location = tgt; dist = (loc - tgt).length
    cam.data.dof.aperture_fstop = 1.6 + 1.1 * max(0.0, dist - 1.3)
    ROOT.rotation_euler = (0, shake(t), 0)
    L = lift(t); LAR.location = LAR0 + Vector((0.035 * L, 0, 0.095 * L))
    FL.rotation_euler = (0, FLAP_OPEN + (FLAP_SHUT - FLAP_OPEN) * flap(t), 0)
    SP.rotation_euler = (0, PAL_OPEN + (PAL_SEAL - PAL_OPEN) * palate(t), 0)
    FLAP_EM.default_value = 0.9 + 2.2 * max(math.exp(-((t - 6.0) / 0.5) ** 2), math.exp(-((t - DOWNW - 0.1) / 0.7) ** 2))
    pg = math.exp(-((t - NOSEW - 0.05) / 0.6) ** 2)
    PAL_EM.default_value = (1.0 * (1 - pg) + 1.0 * pg, 0.45 * (1 - pg) + 0.82 * pg, 0.5 * (1 - pg) + 0.12 * pg, 1)
    PAL_ES.default_value = 0.5 + 3.0 * pg
    ga = math.exp(-((t - AIRW - 0.3) / 0.7) ** 2); gf = math.exp(-((t - FOODW - 0.3) / 0.7) ** 2)
    wr = ease(prog(t, WRONG - 0.4, 0.5)) * (1 - prog(t, COUGH + 0.3, 0.5)) if t >= 23 else 0.0
    WIND_EDGE.default_value = 1.6 + 3.0 * ga; WIND_FILL.default_value = 0.2 + 1.2 * ga + 0.6 * wr
    NOSE_EDGE.default_value = 1.3 + 2.0 * ga
    FOOD_EDGE.default_value = 1.4 + 3.0 * gf; FOOD_FILL.default_value = 0.15 + 1.2 * gf
    VC_EM.default_value = 6.0 * ease(prog(t, 16.2, 0.4)) * (1 - prog(t, 23.0, 0.3)) if t < 23.5 else 0.0
    pos, vis, wrong = ball_state(t)
    ball.location = pos; ball.hide_render = not vis
    BALL_COL.default_value = (1.0, 0.55 * (1 - wrong) + 0.1 * wrong, 0.25 * (1 - wrong) + 0.1 * wrong, 1)
    BALL_BASE.default_value = BALL_COL.default_value
    f = flow_pos(t)
    for k, s_ in enumerate(SPECKS):
        r = random.Random(100 + k); ph = r.random()
        u = (ph + f) % 1.0
        j = Vector((0.012 * math.sin(t * 9 + k), 0.02 * math.cos(k * 1.7), 0.012 * math.cos(t * 11 + k)))
        s_.location = along(PL_AIR, u) + j
        s_.hide_render = False
    cp = prog(t, COUGH - 0.02, 1.1)
    for k, s_ in enumerate(CSPECKS):
        r = random.Random(400 + k); lag = r.uniform(0, 0.35); sp_ = r.uniform(0.8, 1.3)
        u = clamp((cp - lag) * sp_ * 1.6)
        vis = 0 < cp < 1 and 0 < u < 1
        s_.hide_render = not vis
        if vis:
            s_.location = along(PL_COUGH, u) + Vector((r.uniform(-0.04, 0.04), r.uniform(-0.05, 0.05), r.uniform(-0.04, 0.04)))


TRACK_PTS = {"flap": lambda: fl.matrix_world.translation, "voicebox": lambda: vb.matrix_world.translation,
             "windpipe": lambda: LAR.matrix_world @ (V(626, 1420) - LAR0), "foodpipe": lambda: ROOT.matrix_world @ V(562, 1420),
             "nasal": lambda: ROOT.matrix_world @ V(700, 840), "palate": lambda: spo.matrix_world @ Vector((0, 0, 0.8)),
             "ball": lambda: ball.matrix_world.translation, "mouth": lambda: ROOT.matrix_world @ V(800, 955),
             "throat": lambda: ROOT.matrix_world @ V(580, 1000)}


def track_all():
    out = {}
    for i in FRAMES:
        t = i / 30; sc.frame_set(i); apply(t); bpy.context.view_layer.update()
        d = {}
        for k, fn in TRACK_PTS.items():
            p = world_to_camera_view(sc, cam, fn()); d[k] = [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1)]
        out[i] = d
    json.dump(out, open(os.path.join(HERE, "shot", "track.json"), "w"))


os.makedirs(os.path.join(HERE, "shot"), exist_ok=True)
if os.environ.get("BL_TEST"):
    i = int(os.environ["BL_TEST"]); sc.frame_set(i); apply(i / 30)
    sc.render.filepath = os.path.join(HERE, "shot", f"test_{i:04d}.png"); bpy.ops.render.render(write_still=True)
    print("[bl] test frame", i)
else:
    if os.environ.get("BL_TRACK_ONLY") or not os.path.exists(os.path.join(HERE, "shot", "track.json")):
        track_all(); print("[bl] track.json written", flush=True)
    if os.environ.get("BL_TRACK_ONLY"): sys.exit()
    coarse = FRAMES[::4]; cs = set(coarse)
    order = coarse + [i for i in FRAMES if i not in cs]          # coarse pass first (usable early), then fill in
    t0 = time.time(); done = 0
    for i in order:
        f = os.path.join(HERE, "shot", f"{i:04d}.png")
        if os.path.exists(f) and os.path.getsize(f) > 0: continue
        sc.frame_set(i); apply(i / 30); sc.render.filepath = f; bpy.ops.render.render(write_still=True); done += 1
        el = time.time() - t0
        print(f"[bl] frame {i} ({done} done)  {el / done:.1f} s/frame", flush=True)
    open(os.path.join(HERE, "shot", "DONE"), "w").write(str(len(FRAMES)))
