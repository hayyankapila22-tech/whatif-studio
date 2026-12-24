"""D29 Blender hero scene — why bubbles are always round.
One scene, three sets:
 * BUBBLE set (origin): a ray-traced soap bubble (Principled thin wall + thin-film interference, swirling film thickness)
   on a dark navy studio with bokeh. The bubble mesh is re-shaped every frame in python (wobble modes, squeeze, lumpy blob,
   rounded cube, pillow film in a square frame). Props: a pink round wand, a blue square wand, glowing air specks inside.
 * FILM set (x = MX): a slab of the bubble skin, exploded: a clear water layer between two layers of soap molecules
   (orange heads in the water, pale tails sticking out into the air).
 * BALLOON set (x = -MX): a red rubber balloon being stretched as it inflates, a bubble beside it.
Frame i -> t = i/30, everything timed from timings.json. Writes shot/NNNN.png + shot/track.json.
Run:  BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py   |   bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy
import numpy as np
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]

# phrase map: 0 every bubble you blow | 1 is trying to shrink. | 2 it's not the wand. | 3 the soap skin pulls itself tight.
# 4 that skin is a thin layer of water | 5 between two layers of soap. | 6 like a stretched balloon, | 7 it pulls in to the
# smallest surface it can. | 8 and for the air inside, | 9 the smallest skin is a perfect sphere. | 10 the air pushes back,
# 11 so it can't shrink to nothing. | 12 that's why even a square wand | 13 blows a round bubble. | 14 could you ever blow a
# square bubble? | 15 tell me in the comments.
SHRW = kw(1)
B0 = 0.95; C0 = SHRW - 0.12; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = p0(5) - 0.06
H0 = p0(6) - 0.08; I0 = p0(7) - 0.06; J0 = p0(8) - 0.08; K0 = p0(9) - 0.06; L0 = p0(10) - 0.08; M0 = p0(11) - 0.06
N0 = p0(12) + 0.02; O0 = p0(13) - 0.06; Q0 = p0(14) - 0.08; CTA0 = p1(15) + 0.15
WANDW = kw(2); TIGHTW = kw(3); WATERW = kw(4); SOAPW = kw(5); BALW = kw(6); SURFW = kw(7); SPHW = kw(9); BACKW = kw(10)
NOTHW = kw(11); SQW = kw(12); ROUNDW = kw(13); SQ2W = kw(14)
FRAMES = list(range(int(DUR * 30) + 1))
MX = 9.0


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def prog(t, t0, d): return clamp((t - t0) / d)
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def bump(t, c, w): return math.exp(-((t - c) / w) ** 2)


sc = bl.reset()
sc.cycles.transparent_max_bounces = 16; sc.cycles.transmission_bounces = 10; sc.cycles.max_bounces = 10; sc.cycles.glossy_bounces = 4
WBG = sc.world.node_tree.nodes["Background"]; WBG.inputs[0].default_value = (0.004, 0.008, 0.018, 1)


def link(o):
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    return o


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m, em.inputs["Strength"]


def sphere(name, r, m, loc=(0, 0, 0), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return o


def ico(name, r, m, sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return o


# ---------------- soap film material: thin wall glass + thin-film interference ----------------
STOPS = [(0.0, (1.0, 0.78, 0.25)), (0.18, (1.0, 0.3, 0.6)), (0.36, (0.45, 0.3, 1.0)), (0.52, (0.2, 0.75, 1.0)), (0.7, (0.3, 1.0, 0.6)),
         (0.86, (1.0, 0.85, 0.3)), (1.0, (1.0, 0.35, 0.65))]


def film_mat(name, seed=0.0, glow=0.65):
    """soap film: transparent + rainbow-tinted mirror gloss by Fresnel, plus a faint rainbow rim glow. The rainbow index
    = swirling 4D noise + height (drainage bands). (Cycles' physical thin film washes out to white under AgX here.)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 1.4
    nz.inputs["Detail"].default_value = 3; nz.inputs["Distortion"].default_value = 1.5
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = 0.25
    nt.links.new(sep.outputs["Z"], ma.inputs[0]); nt.links.new(nz.outputs["Fac"], ma.inputs[2])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(ma.outputs[0], fr.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); E = cr.color_ramp.elements
    E[0].position = STOPS[0][0]; E[0].color = (*STOPS[0][1], 1); E[1].position = STOPS[-1][0]; E[1].color = (*STOPS[-1][1], 1)
    for p, c in STOPS[1:-1]:
        e = E.new(p); e.color = (*c, 1)
    nt.links.new(fr.outputs[0], cr.inputs[0])
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.12
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.0; nt.links.new(cr.outputs[0], gl.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    fm = nt.nodes.new("ShaderNodeMath"); fm.operation = "MULTIPLY_ADD"; fm.inputs[1].default_value = 0.85; fm.inputs[2].default_value = 0.12
    nt.links.new(lw.outputs["Fresnel"], fm.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(fm.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(cr.outputs[0], em.inputs["Color"])
    em2 = nt.nodes.new("ShaderNodeMath"); em2.operation = "MULTIPLY"; em2.inputs[1].default_value = glow
    nt.links.new(lw.outputs["Facing"], em2.inputs[0]); nt.links.new(em2.outputs[0], em.inputs["Strength"])
    ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(mx.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs["Surface"])
    nz.inputs["W"].default_value = seed
    return m, nz.inputs["W"]


FILM_M, FILM_W = film_mat("film", 0.0)
FILM2_M, FILM2_W = film_mat("film2", 3.0)
pink_m = bl.mat_basic("pinkw", (0.95, 0.22, 0.55), rough=0.18, coat=1.0)
blue_m = bl.mat_basic("bluew", (0.1, 0.42, 1.0), rough=0.18, coat=1.0)
balloon_m = bl.mat_basic("balloon", (0.92, 0.3, 0.42), rough=0.25, coat=1.0, sss=0.1, sss_radius=(1.0, 0.2, 0.2))
air_m, AIR_S = emit_mat("air", (0.55, 0.85, 1.0), 6.0)
water_m = bl.mat_glass("water", tint=(0.3, 0.65, 1.0), rough=0.05)
WAT_B = water_m.node_tree.nodes["Principled BSDF"]; WAT_B.inputs["IOR"].default_value = 1.33
WAT_B.inputs["Emission Color"].default_value = (0.2, 0.55, 1.0, 1); WAT_E = WAT_B.inputs["Emission Strength"]
head_m = bl.mat_basic("head", (1.0, 0.45, 0.08), rough=0.2, coat=1.0)
HEAD_B = head_m.node_tree.nodes["Principled BSDF"]; HEAD_B.inputs["Emission Color"].default_value = (1.0, 0.5, 0.1, 1)
HEAD_E = HEAD_B.inputs["Emission Strength"]
tail_m = bl.mat_basic("tail", (0.98, 0.92, 0.7), rough=0.3, coat=0.5)

# ---------------- the bubble: one mesh re-shaped every frame ----------------
SEGS, RINGS = 128, 64


def make_bubble(name, m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=SEGS, ring_count=RINGS); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m)
    so = o.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.0; so.offset = 0.0   # thin wall shader: single surface is enough
    o.modifiers.remove(so)
    n = len(o.data.vertices); a = np.zeros(n * 3, np.float32); o.data.vertices.foreach_get("co", a)
    d = a.reshape(-1, 3); d = d / np.linalg.norm(d, axis=1, keepdims=True)
    return o, d


BUB, DIRS = make_bubble("bubble", FILM_M)
BUB2, DIRS2 = make_bubble("bubble2", FILM2_M)           # the balloon set's bubble + the comparison bubble at the end


def superell(d, n=6.0):
    """unit-direction -> rounded cube surface (same-ish volume as the unit sphere)"""
    s = (np.abs(d[:, 0]) ** n + np.abs(d[:, 1]) ** n + np.abs(d[:, 2]) ** n) ** (1.0 / n)
    return d / s[:, None] * 0.84


def shape(o, d, t, wob=0.0, wob_t0=0.0, cube=0.0, pillow=0.0, lump=0.0, squeeze=1.0, elong=0.0, axis=(0.0, 0.0, 1.0)):
    x = d.copy()
    if cube > 0 or pillow > 0:
        c = superell(d)
        if pillow > 0:
            pw = c.copy(); pw[:, 1] *= 0.3
            x = x * (1 - pillow) + pw * pillow
        x = x * (1 - cube) + c * cube
    ax = np.array(axis, np.float32); ax = ax / np.linalg.norm(ax)
    ct = d @ ax
    r = np.ones(len(d), np.float32)
    if wob > 0:
        tt = t - wob_t0
        p2 = 0.5 * (3 * ct ** 2 - 1); p3 = 0.5 * (5 * ct ** 3 - 3 * ct)
        q = d[:, 0] * d[:, 1] * 2.0
        r += wob * (0.16 * p2 * math.sin(tt * 19.0) + 0.08 * p3 * math.sin(tt * 27.0 + 1.0) + 0.06 * q * math.sin(tt * 23.0 + 2.0))
    if lump > 0:
        r += lump * (0.13 * np.sin(3 * d[:, 0] + 1.3 * t) * np.sin(2.5 * d[:, 2] + 0.7) + 0.1 * np.sin(4 * d[:, 1] - 0.9 * t)
                     + 0.08 * np.cos(5 * d[:, 2] + 2 * d[:, 0]))
    if elong:
        r *= 1.0 + elong * (ct ** 2 - 0.33)
    x = x * (r * squeeze)[:, None]
    o.data.vertices.foreach_set("co", x.astype(np.float32).ravel()); o.data.update()


# ---------------- props ----------------
def round_wand(name, m):
    root = link(bpy.data.objects.new(name, None))
    bpy.ops.mesh.primitive_torus_add(major_radius=1.12, minor_radius=0.07, major_segments=96, minor_segments=24); r_ = bpy.context.object
    r_.rotation_euler = (math.radians(90), 0, 0); bl.assign(r_, m); r_.parent = root
    for p in r_.data.polygons: p.use_smooth = True
    h = bl.cylinder(name + "_h", (0, 0, -2.35), 0.075, 2.4); bl.assign(h, m); h.parent = root
    return root


def square_wand(name, m):
    root = link(bpy.data.objects.new(name, None)); s = 1.0
    for (x, z, sx, sz) in ((0, s, 2 * s + 0.16, 0.14), (0, -s, 2 * s + 0.16, 0.14), (s, 0, 0.14, 2 * s + 0.16), (-s, 0, 0.14, 2 * s + 0.16)):
        b_ = bl.box(name + f"_{x}{z}", (x, 0, z), (sx, 0.14, sz), 0.05); bl.assign(b_, m); b_.parent = root
    h = bl.cylinder(name + "_h", (0, 0, -s - 1.25), 0.075, 2.4); bl.assign(h, m); h.parent = root
    return root


RWAND = round_wand("rwand", pink_m); SWAND = square_wand("swand", blue_m)
RW_PARTS = list(RWAND.children); SW_PARTS = list(SWAND.children)
ra = random.Random(4)
AIR = []
for k in range(30):
    o = ico(f"air{k}", ra.uniform(0.018, 0.032), air_m, 2)
    v = Vector((ra.uniform(-1, 1), ra.uniform(-1, 1), ra.uniform(-1, 1)))
    AIR.append((o, Vector((ra.uniform(-1, 1), ra.uniform(-1, 1), ra.uniform(-1, 1))).normalized() * ra.uniform(0.1, 0.62), v.normalized(), ra.uniform(0.6, 1.3), ra.uniform(0, 6.28)))

# balloon (BALLOON set)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=96, ring_count=48, location=(-MX - 1.2, 0, 0)); BAL = bpy.context.object
for v in BAL.data.vertices:
    z = v.co.z
    k = 1.0 - 0.32 * max(0.0, -z) ** 1.6
    v.co.x *= k; v.co.y *= k; v.co.z *= 1.18
for p in BAL.data.polygons: p.use_smooth = True
bl.assign(BAL, balloon_m)
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.12, radius2=0.03, depth=0.22, location=(-MX - 1.2, 0, -1.25)); KNOT = bpy.context.object
bl.assign(KNOT, balloon_m)
for p in KNOT.data.polygons: p.use_smooth = True
BAL_ROOT = link(bpy.data.objects.new("bal_root", None)); BAL_ROOT.location = (-MX - 1.2, 0, 0)
BAL.parent = BAL_ROOT; BAL.location = (0, 0, 0); KNOT.parent = BAL_ROOT; KNOT.location = (0, 0, -1.25)

# ---------------- FILM set: water layer between two soap layers ----------------
FM = Vector((MX, 0, 0))
WATER = bl.box("water", (MX, 0, 0), (3.2, 1.8, 0.42), 0.04); bl.assign(WATER, water_m)
NX, NY = 11, 6
LAYERS = []
for side in (1, -1):
    root = link(bpy.data.objects.new(f"soap{side}", None)); root.location = (MX, 0, 0)
    rm = random.Random(11 if side > 0 else 12)
    mols = []
    for i in range(NX):
        for j in range(NY):
            x = -1.45 + i * 0.29 + rm.uniform(-0.03, 0.03); y = -0.75 + j * 0.3 + rm.uniform(-0.03, 0.03)
            hd = ico(f"h{side}_{i}_{j}", 0.075, head_m, 3); hd.parent = root; hd.location = (x, y, side * 0.22)
            tl = bl.cylinder(f"t{side}_{i}_{j}", (0, 0, 0), 0.022, 0.42, verts=12); bl.assign(tl, tail_m); tl.parent = root
            tl.location = (x, y, side * (0.22 + 0.27)); tl.rotation_euler = (rm.uniform(-0.18, 0.18), rm.uniform(-0.18, 0.18), 0)
            mols.append((hd, tl, rm.uniform(0, 6.28)))
    LAYERS.append((root, side, mols))

# ---------------- backdrop ----------------
rr = random.Random(5)
for k in range(18):
    col_ = (0.4, 0.7, 1.0) if k % 3 else (1.0, 0.5, 0.8)
    m_, _ = emit_mat(f"bk{k}", col_, rr.uniform(0.8, 2.2))
    for base in (0.0, MX, -MX):
        sphere(f"bk{k}_{base}", rr.uniform(0.07, 0.13), m_, loc=(base + rr.uniform(-6, 6), rr.uniform(9, 12), rr.uniform(-3.5, 3.5)), seg=16)
bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 13, 0), rotation=(math.radians(90), 0, 0)); back = bpy.context.object
bm_, BACK_S = emit_mat("backdrop", (0.015, 0.03, 0.07), 1.0); bl.assign(back, bm_)

# ---------------- lights + camera ----------------
for bx in (0.0, MX, -MX):
    base = Vector((bx, 0, 0))
    bl.area_light(tuple(base + Vector((2.4, -3.0, 2.6))), tuple(base), 380, 2.6, (1.0, 0.97, 0.94))        # key (soft box in the reflection)
    bl.area_light(tuple(base + Vector((-2.6, 1.8, 1.8))), tuple(base), 420, 1.4, (0.5, 0.72, 1.0))         # cool rim
    bl.area_light(tuple(base + Vector((2.4, 1.6, -0.8))), tuple(base), 260, 1.2, (1.0, 0.6, 0.85))         # pink rim
    bl.area_light(tuple(base + Vector((-1.2, -3.2, -1.4))), tuple(base), 90, 3.5, (0.8, 0.86, 1.0))        # fill
for L_ in [o for o in bpy.data.objects if o.type == "LIGHT"]: L_.visible_camera = False
cam = bl.camera((0, -4.5, 0.3), (0, 0, 0), lens=40)
cam.data.dof.use_dof = True
F_ = Vector((MX, 0, 0)); BS = Vector((-MX, 0, 0))


def cam_pose(t):
    """(location, target, lens, fstop)"""
    if t < B0:                                 # A: the wobbling bubble just off the round wand, push-in
        u = ease(prog(t, 0, B0)); return vlerp((1.35, -5.7, 0.55), (1.3, -5.25, 0.55), u), Vector((0.5, -0.5, 0.12)), 36, 5.0
    if t < C0:                                 # B: the skin explodes into layers (teaser, no labels)
        u = ease(prog(t, B0, C0 - B0)); return vlerp((1.5, -4.6, 0.8), (1.45, -4.3, 0.75), u), Vector((0.45, -0.95, 0.28)), 38, 4.0
    if t < D0:                                 # C: bubble squeezes in ("trying to shrink")
        u = ease(prog(t, C0, D0 - C0)); return vlerp((-0.2, -5.1, 0.4), (-0.15, -4.7, 0.3), u), Vector((0, 0, 0)), 40, 4.0
    if t < E0:                                 # D: the round wand up front, the bubble drifting away behind
        u = ease(prog(t, D0, E0 - D0)); return vlerp((-0.2, -5.6, 0.3), (-0.1, -5.1, 0.3), u), Vector((0.1, 0, 0.1)), 36, 5.6
    if t < F0:                                 # E: close on the bubble, the wobble dies (pulls itself tight)
        u = ease(prog(t, E0, F0 - E0)); return vlerp((0.5, -4.6, 0.5), (0.4, -4.1, 0.4), u), Vector((0, 0, 0)), 40, 4.0
    if t < G0:                                 # F: film slab, layers apart, water glows
        u = ease(prog(t, F0, G0 - F0)); return vlerp(F_ + Vector((-2.4, -6.2, 2.0)), F_ + Vector((-2.0, -5.6, 1.7)), u), F_ + Vector((0.1, 0, 0.45)), 38, 6.0
    if t < H0:                                 # G: layers close in, molecules close-up
        u = ease(prog(t, G0, H0 - G0)); return vlerp(F_ + Vector((2.2, -4.6, 1.9)), F_ + Vector((1.8, -4.0, 1.6)), u), F_ + Vector((0.2, 0, 0.45)), 40, 5.0
    if t < I0:                                 # H: balloon set
        u = ease(prog(t, H0, I0 - H0)); return vlerp(BS + Vector((0.2, -7.0, 0.3)), BS + Vector((0.1, -6.4, 0.25)), u), BS + Vector((0.0, 0, 0.0)), 38, 6.0
    if t < J0:                                 # I: lumpy blob pulls in to a smooth sphere
        u = ease(prog(t, I0, J0 - I0)); return vlerp((-0.6, -4.3, -0.3), (-0.45, -3.8, -0.2), u), Vector((0, 0, 0)), 40, 4.0
    if t < K0:                                 # J: air specks inside
        u = ease(prog(t, J0, K0 - J0)); return vlerp((0.3, -4.2, 0.6), (0.2, -3.8, 0.45), u), Vector((0, 0, 0)), 40, 3.5
    if t < L0:                                 # K: rounded cube -> perfect sphere
        u = ease(prog(t, K0, L0 - K0)); return vlerp((1.5, -5.0, 1.1), (1.3, -4.6, 0.95), u), Vector((0, 0, 0)), 40, 5.0
    if t < M0:                                 # L: air pushes back
        u = ease(prog(t, L0, M0 - L0)); return vlerp((-0.3, -4.3, 0.0), (-0.2, -3.9, 0.05), u), Vector((0, 0, 0)), 40, 4.0
    if t < N0:                                 # M: squeeze + bounce back, balanced
        u = ease(prog(t, M0, N0 - M0)); return vlerp((0.0, -4.6, 0.5), (0.0, -4.2, 0.4), u), Vector((0, 0, 0)), 40, 4.5
    if t < O0:                                 # N: square wand, film bulges out
        u = ease(prog(t, N0, O0 - N0)); return vlerp((1.9, -5.5, 0.7), (1.6, -5.0, 0.6), u), Vector((0.0, -0.3, 0.0)), 38, 5.6
    if t < Q0:                                 # O: bubble pulls free and rounds
        u = ease(prog(t, O0, Q0 - O0)); return vlerp((1.1, -6.1, 0.55), (1.3, -5.8, 0.65), u), vlerp((0.35, -0.6, 0.1), (0.85, -1.1, 0.3), u), 36, 5.6
    u = ease(prog(t, Q0, DUR - Q0))            # Q: square bubble? (rounded cube + round bubble side by side)
    return vlerp((0.0, -6.8, 0.65), (0.0, -6.4, 0.6), u), Vector((0.0, 0, 0.15)), 38, 8.0


def bub_state(t):
    """main bubble: (location, radius, shape kwargs, visible)"""
    if t < B0:
        u = ease(prog(t, 0.05, 0.65))         # A: a boxy bubble bulging out of a SQUARE wand snaps round (already moving)
        return Vector((0.2 + 0.35 * u, -0.45 - 0.5 * u, 0.1 + 0.15 * u)), 0.9, dict(pillow=0.8 * (1 - u), wob=0.35 + 0.9 * u * (1 - 0.5 * prog(t, 0.6, 0.4)), wob_t0=-0.25, axis=(0, 1, 0)), True
    if t < C0:                                  # B: a round bubble pulls free of a SQUARE wand (the visual question)
        dt = t - B0
        return Vector((0.55 + 0.12 * dt, -0.95 - 0.1 * dt, 0.25 + 0.05 * dt)), 0.9, dict(wob=0.6 * (1 - 0.6 * prog(t, B0, C0 - B0)), wob_t0=-0.25, axis=(0, 1, 0)), True
    if t < D0:
        sq = 1.0 - 0.12 * ease(prog(t, SHRW - 0.05, 0.35))
        return Vector((0, 0, 0)), 1.0, dict(squeeze=sq, wob=0.12, wob_t0=C0), True
    if t < E0:
        u = ease(prog(t, D0, E0 - D0)); return vlerp((0.75, 1.2, 0.55), (0.85, 1.4, 0.75), u), 0.62, dict(wob=0.1, wob_t0=D0), True
    if t < F0:
        w = 1.1 * (1 - ease(prog(t, TIGHTW - 0.35, 0.7)))
        return Vector((0, 0, 0)), 1.0, dict(wob=w, wob_t0=E0, elong=0.12 * w, axis=(0.4, 0, 1)), True
    if t < H0: return Vector((0, 0, 0)), 1.0, {}, False
    if t < I0: return Vector((0, 0, 0)), 1.0, {}, False
    if t < J0:
        l = 1.0 - ease(prog(t, SURFW - 0.35, 0.7)); return Vector((0, 0, 0)), 1.0, dict(lump=l), True
    if t < K0: return Vector((0, 0, 0)), 1.0, dict(wob=0.05, wob_t0=J0), True
    if t < L0:
        c = 1.0 - ease(prog(t, SPHW - 0.45, 0.65)); return Vector((0, 0, 0)), 1.0, dict(cube=c), True
    if t < M0:
        sq = 1.0 + 0.035 * bump(t, BACKW + 0.15, 0.2); return Vector((0, 0, 0)), 1.0, dict(squeeze=sq, wob=0.06, wob_t0=L0), True
    if t < N0:
        dip = 0.16 * bump(t, NOTHW - 0.15, 0.22); back_ = 0.04 * bump(t, NOTHW + 0.2, 0.15)
        return Vector((0, 0, 0)), 1.0, dict(squeeze=1.0 - dip + back_, wob=0.25 * prog(t, NOTHW, 0.1) * (1 - prog(t, NOTHW + 0.2, 0.6)), wob_t0=NOTHW), True
    if t < O0:                                  # pillow film bulging out of the square frame
        u = ease(prog(t, N0 + 0.1, O0 - N0)); return Vector((0, -0.15 - 0.35 * u, 0)), 1.0, dict(pillow=1.0 - 0.45 * u, wob=0.08, wob_t0=N0), True
    if t < Q0:                                  # pulls free, wobbles round, drifts out of the frame
        u = ease(prog(t, O0, 0.45)); dr = ease(prog(t, O0, Q0 - O0))
        return Vector((0.2 + 1.0 * dr, -0.5 - 1.2 * dr, 0.15 + 0.35 * dr)), 0.95, dict(pillow=0.55 * (1 - u), wob=0.9 * u * (1 - ease(prog(t, O0 + 0.35, 0.8))), wob_t0=O0 + 0.2, axis=(0, 1, 0)), True
    c = ease(prog(t, Q0 + 0.05, 0.6))           # square bubble?
    return Vector((-0.82, 0, 0.25)), 0.7, dict(cube=c, wob=0.06 * (1 - c), wob_t0=Q0), True


def apply(t):
    loc, tg, lens, fs = cam_pose(t)
    cam.location = loc; bl.look_at(cam, tg); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(loc) - Vector(tg)).length; cam.data.dof.aperture_fstop = fs
    FILM_W.default_value = t * 0.22; FILM2_W.default_value = 3.0 + t * 0.22
    bl_, R, kw_, vis = bub_state(t)
    BUB.location = bl_; BUB.scale = (R, R, R); BUB.hide_render = not vis
    if vis: shape(BUB, DIRS, t, **kw_)
    # second bubble: balloon set (H) and the round one at the end (Q)
    BUB2.hide_render = True
    if H0 <= t < I0:
        BUB2.hide_render = False; BUB2.location = BS + Vector((0.88, 0.0, -0.1)); s2 = 0.66; BUB2.scale = (s2, s2, s2)
        shape(BUB2, DIRS2, t, wob=0.06, wob_t0=H0)
    if t >= Q0:
        BUB2.hide_render = False; BUB2.location = Vector((0.82, 0.0, 0.25)); s2 = 0.7; BUB2.scale = (s2, s2, s2)
        shape(BUB2, DIRS2, t, wob=0.04, wob_t0=Q0)
    # balloon: inflates and stretches
    if H0 <= t < I0:
        u = ease(prog(t, H0, BALW - H0 + 0.5)); s = 0.72 + 0.28 * u + 0.02 * math.sin(t * 9)
        s *= 0.78; BAL_ROOT.scale = (s, s, s * (1 + 0.06 * u)); BAL_ROOT.location = BS + Vector((-0.8, 0, 0.15))
    # wands
    rw_vis = False
    if t < B0:
        RWAND.location = (-0.85, 0.8, -0.6); RWAND.rotation_euler = (0.0, 0.0, math.radians(-28)); RWAND.scale = (0.68, 0.68, 0.68)
    else:
        u = ease(prog(t, D0, E0 - D0))
        RWAND.location = (-0.75 + 0.1 * u, -0.6, -0.4); RWAND.rotation_euler = (0.0, math.radians(-8 + 6 * u), math.radians(-14 + 6 * u)); RWAND.scale = (0.8, 0.8, 0.8)
    for p_ in RW_PARTS: p_.hide_render = not rw_vis
    sw_vis = N0 <= t < Q0 or t < C0 or D0 <= t < E0
    SWAND.location = (0, -0.05, 0); SWAND.rotation_euler = (0, 0, math.radians(-8)); SWAND.scale = (1.04, 1.04, 1.04)
    if D0 <= t < E0:
        u = ease(prog(t, D0, E0 - D0)); SWAND.location = (-0.45 + 0.05 * u, -0.5, -0.25); SWAND.rotation_euler = (0, math.radians(-6 + 5 * u), math.radians(-16 + 6 * u)); SWAND.scale = (0.66, 0.66, 0.66)
    if t >= O0: SWAND.location = (-0.35 * ease(prog(t, O0, 0.8)), -0.05, 0)
    for p_ in SW_PARTS: p_.hide_render = not sw_vis
    # air specks inside the main bubble (J, K, L, M)
    air_on = J0 <= t < N0
    AIR_S.default_value = 3.0 + 6.0 * bump(t, BACKW + 0.1, 0.25) if air_on else 0.0
    for o, base, v, sp, ph in AIR:
        o.hide_render = not air_on
        if not air_on: continue
        p = base + v * 0.18 * math.sin(t * 3.0 * sp + ph) + Vector((0.12 * math.sin(t * 2.1 * sp + ph), 0.1 * math.cos(t * 1.7 * sp + ph), 0.12 * math.sin(t * 2.5 + ph)))
        if L0 <= t < M0:                           # push out against the wall
            pu = ease(prog(t, L0 + 0.05, 0.4)) * (1 - 0.5 * ease(prog(t, BACKW + 0.4, 0.5)))
            dirn = p.normalized() if p.length > 1e-4 else Vector((0, 0, 1)); p = p.lerp(dirn * 0.72, pu)
        if p.length > 0.72: p = p.normalized() * 0.72
        sq_ = 1.0
        if M0 <= t < N0: sq_ = 1.0 - 0.16 * bump(t, NOTHW - 0.15, 0.22)
        if K0 <= t < L0:
            c = 1.0 - ease(prog(t, SPHW - 0.45, 0.65)); sq_ = 1.0 - 0.15 * c
        o.location = p * sq_
    # film slab: layers explode apart, water glows, close back in
    sep_ = 0.0
    if B0 <= t < C0: sep_ = eout(prog(t, B0 + 0.05, 0.35))
    if F0 <= t < G0: sep_ = 1.0
    if G0 <= t < H0: sep_ = 1.0 - ease(prog(t, SOAPW - 0.25, 0.55))
    WAT_E.default_value = 0.35 + (1.0 * bump(t, WATERW + 0.2, 0.35) if F0 <= t < G0 else 0.0)
    HEAD_E.default_value = 1.6 * bump(t, SOAPW + 0.2, 0.35) if G0 <= t < H0 else 0.0
    for root, side, mols in LAYERS:
        root.location = (MX, 0, side * 0.9 * sep_)
        for hd, tl, ph in mols:
            tl.rotation_euler.z = 0.0
            tl.rotation_euler.x = 0.12 * math.sin(t * 2.4 + ph); tl.rotation_euler.y = 0.12 * math.cos(t * 2.0 + ph)


TRACK_PTS = {"bubble": lambda: BUB.matrix_world.translation.copy(), "btop": lambda: BUB.matrix_world.translation + Vector((0, 0, BUB.scale.z * 1.02)),
             "bleft": lambda: BUB.matrix_world.translation + Vector((-BUB.scale.x * 1.0, 0, 0)), "bright": lambda: BUB.matrix_world.translation + Vector((BUB.scale.x, 0, 0)),
             "bbot": lambda: BUB.matrix_world.translation + Vector((0, 0, -BUB.scale.z)),
             "bub2": lambda: BUB2.matrix_world.translation.copy(), "bub2top": lambda: BUB2.matrix_world.translation + Vector((0, 0, BUB2.scale.z)),
             "rwand": lambda: Vector(RWAND.location), "swand": lambda: Vector(SWAND.location), "swtop": lambda: Vector(SWAND.location) + Vector((0, 0, 1.1)),
             "water": lambda: F_ + Vector((-0.6, -0.9, 0.0)), "soapT": lambda: F_ + Vector((-0.6, -0.9, LAYERS[0][0].location.z + 0.3)),
             "soapB": lambda: F_ + Vector((-0.6, -0.9, LAYERS[1][0].location.z - 0.3)),
             "head": lambda: F_ + Vector((-1.45 + 0.29 * 8, -0.75, LAYERS[0][0].location.z + 0.22)),
             "tail": lambda: F_ + Vector((-1.45 + 0.29 * 8, -0.75, LAYERS[0][0].location.z + 0.62)),
             "balloon": lambda: BAL_ROOT.matrix_world.translation.copy() + Vector((0, 0, 0.2))}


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
        t0_ = time.time()
        sc.render.filepath = os.path.join(od, f"test_{i:04d}.png"); bpy.ops.render.render(write_still=True)
        print("[bl] test frame", i, f"{time.time() - t0_:.1f}s", flush=True)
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
