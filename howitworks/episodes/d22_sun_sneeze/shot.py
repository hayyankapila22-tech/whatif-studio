"""D22 Blender hero scene — x-ray head steps from shade into blazing sun and sneezes.
Round metaball x-ray head facing +x (frosted rim-glow skin), two eyes (white + coloured iris + pupil that shrinks in bright
light), a faint brain, the eye nerves (cyan) running back from each eye, the sneeze nerves (orange) running from the nose up
past the eye nerves to the brainstem. Light pulses run down the eye nerve; on "spills over" sparks jump the tiny gap onto
the sneeze nerve, which blazes; the head snaps forward and a spray bursts from the nose. At the end sunglasses slide on and
the sun dims. 2D inserts (family tree, 1-in-4 grid) cover RANGES gaps, so those frames are not rendered.
Driven per frame from episode time t (frame i -> t = i/30) and timings.json. Writes shot/NNNN.png + shot/track.json.
Run:  BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py   |   bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, random, time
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

# phrase map: 0 step into bright sun | 1 and some people sneeze | 2 every time | 3 it's not allergies | 4 it's crossed wires
# 5 bright light sends a signal along your eye nerve | 6 that makes your pupils shrink | 7 right next to that nerve
# 8 runs the one that triggers sneezes | 9 in some people | 10 the light signal spills over | 11 and the sneeze fires
# 12 it runs in families | 13 one parent can pass it on | 14 about one in four people have it | 15 and it's harmless
# 16 want to stop it? | 17 sunglasses
SUNW = wt(0, 3); SNZ1 = kw(1) + 0.12; SNZ2 = wt(2, 1) + 0.05; L2 = p0(3); CROSSW = kw(4)
B0 = p0(5) - 0.14; EYEW = wt(5, 7); SHRINKW = kw(6, 1); C0 = p0(7) - 0.14; NEXTW = wt(7, 1); TRIGW = kw(8)
D0 = p0(9) - 0.14; SPILLW = kw(10); FIREW = kw(11); INS0 = p0(12) - 0.12; G0 = p0(16) - 0.14; GLASSW = kw(17)
H0 = DUR + 99; SNZ0 = 0.08          # style bible: no loop (the video ends on the fake-Instagram CTA)
STK0 = 1.2; CRW0 = 2.38; HEAD1 = p1(2) + 0.02; CTA0 = p1(17) + 0.15
PARW = wt(13, 1); PASSW = wt(13, 3); INS1 = p0(14) - 0.12; FOURW = kw(14, 2)
RANGES = [(0.0, INS0 + 0.05), (INS1 - 0.05, DUR + 0.05)]     # INS0..INS1 = flat white family-tree card (2D only)
FRAMES = [i for i in range(int(DUR * 30) + 1) if any(a <= i / 30 <= b for a, b in RANGES)]


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def prog(t, t0, d): return clamp((t - t0) / d)
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def pulse(t, t0, w=0.35): return math.exp(-((t - t0) / w) ** 2)


sc = bl.reset()
sc.cycles.transparent_max_bounces = 24
wn = sc.world.node_tree.nodes; WBG = wn["Background"]


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m, em.inputs["Strength"], em.inputs["Color"]


def xray_mat(name, color, edge=2.0, fill=0.12, fill_emit=0.0):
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
    pb.inputs["Coat Weight"].default_value = 0.6; pb.inputs["Coat Roughness"].default_value = 0.15
    return m, em.inputs["Strength"], pb.inputs["Emission Strength"], em.inputs["Color"]


def link(o):
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    return o


def tube(name, pts, r, mat, res=10, par=None):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True
    s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        bp = s.bezier_points[k]; bp.co = Vector(p); bp.handle_left_type = bp.handle_right_type = "AUTO"
    c.resolution_u = res
    o = link(bpy.data.objects.new(name, c)); c.materials.append(mat)
    if par is not None: o.parent = par
    return o


def polyline(pts, n=80):
    """dense samples along a Catmull-Rom through pts -> (points, cumulative lengths)"""
    P_ = [Vector(p) for p in pts]; out = []
    for k in range(len(P_) - 1):
        a = P_[max(0, k - 1)]; b = P_[k]; c = P_[k + 1]; d = P_[min(len(P_) - 1, k + 2)]
        for j in range(n // (len(P_) - 1)):
            u = j / (n // (len(P_) - 1))
            out.append(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3))
    out.append(P_[-1]); L = [0.0]
    for x, y in zip(out, out[1:]): L.append(L[-1] + (y - x).length)
    return out, L


def along(pl, u):
    vs, L = pl; d = clamp(u) * L[-1]
    for k in range(len(vs) - 1):
        if d <= L[k + 1] or k == len(vs) - 2:
            f = (d - L[k]) / max(1e-6, L[k + 1] - L[k]); return vs[k].lerp(vs[k + 1], clamp(f))


# ---------------- backdrop: shade (cool) -> sun (warm glow) ----------------
WBG.inputs[0].default_value = (0.01, 0.014, 0.025, 1)
bpy.ops.mesh.primitive_plane_add(size=60, location=(-6, 8, 0), rotation=(math.radians(90), 0, math.radians(-20)))
back = bpy.context.object
bm_, BACK_S, BACK_C = emit_mat("backdrop", (0.02, 0.03, 0.06), 1.0)
nt = bm_.node_tree; em = [n for n in nt.nodes if n.type == "EMISSION"][0]
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
rmp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(sep.outputs["X"], rmp.inputs[0])
rmp.color_ramp.elements[0].position = 0.25; rmp.color_ramp.elements[0].color = (0.25, 0.25, 0.25, 1)
rmp.color_ramp.elements[1].position = 0.75; rmp.color_ramp.elements[1].color = (1, 1, 1, 1)
mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
nt.links.new(rmp.outputs["Color"], mul.inputs[6]); mul.inputs[7].default_value = (0.02, 0.03, 0.06, 1)
BACK_C = mul.inputs[7]; nt.links.new(mul.outputs[2], em.inputs["Color"])
bl.assign(back, bm_)
# floating dust motes caught in the sun
dust_m, DUST_S, _ = emit_mat("dust", (1.0, 0.85, 0.6), 0.0)
bm = bmesh.new(); rr = random.Random(5)
for _ in range(140):
    p = Vector((rr.uniform(-1.5, 3.0), rr.uniform(0.6, 3.5), rr.uniform(-1.6, 1.6)))
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr.uniform(0.006, 0.016), matrix=Matrix.Translation(p))
me = bpy.data.meshes.new("dust"); bm.to_mesh(me); bm.free(); link(bpy.data.objects.new("dust", me)).data.materials.append(dust_m)

# ---------------- head (local frame: faces +x, z up) ----------------
HEAD = link(bpy.data.objects.new("head_root", None))
skin_m = bl.mat_basic("porcelain", (0.86, 0.88, 0.92), rough=0.22, coat=1.0, sss=0.08, sss_radius=(1.0, 0.7, 0.5))
class _Dummy: default_value = 0.0
SKIN_EDGE = _Dummy()
SKIN_BC = skin_m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
mb = bpy.data.metaballs.new("head"); mb.resolution = 0.03; mb.render_resolution = 0.016; mb.threshold = 0.6
mb.materials.append(skin_m)


def mball(co, r, kind="BALL", a=None, b=None, sx=1, sy=1, sz=1):
    e = mb.elements.new(type=kind); e.radius = r
    if co is not None: e.co = co
    if kind == "CAPSULE":
        d = Vector(b) - Vector(a); e.co = (Vector(a) + Vector(b)) / 2; e.size_x = d.length / 2
        e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
    if kind == "ELLIPSOID": e.size_x, e.size_y, e.size_z = sx, sy, sz
    return e


mball((-0.05, 0, 0.16), 0.86, "ELLIPSOID", sx=0.95, sy=0.8, sz=0.9)     # cranium
mball((0.22, 0, -0.1), 0.6, "ELLIPSOID", sx=0.8, sy=0.85, sz=1.0)       # face
mball((0.26, 0, -0.42), 0.32, "ELLIPSOID", sx=1.0, sy=1.3, sz=0.8)        # jaw / chin
mball(None, 0.1, "CAPSULE", a=(0.45, 0, 0.05), b=(0.56, 0, -0.12))       # nose bridge -> tip
mball((0.56, 0, -0.14), 0.1)                                              # nose tip
mball(None, 0.32, "CAPSULE", a=(-0.08, 0, -0.5), b=(-0.1, 0, -0.85))     # neck
mball((-0.12, 0, -1.22), 0.98, "ELLIPSOID", sx=0.55, sy=1.55, sz=0.45)  # shoulders / chest
for s_ in (-1, 1):
    mball((-0.06, 0.44 * s_, -0.02), 0.13, "ELLIPSOID", sx=0.6, sy=0.4, sz=1.2)   # ears
head = link(bpy.data.objects.new("head", mb)); head.parent = HEAD


def to_mesh(o):
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH"); m = bpy.context.object; m.select_set(False); return m


def cut(o, keep_pos_y, y0):
    """boolean-cut a mesh object at plane y = y0 (keep +y side if keep_pos_y), applied"""
    cutter = bl.box(o.name + "_cut", (0, (y0 - 5) if keep_pos_y else (y0 + 5), 0), (20, 10, 20), 0)
    m = o.modifiers.new("cut", "BOOLEAN"); m.object = cutter; m.operation = "DIFFERENCE"; m.solver = "EXACT"
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="cut"); bpy.data.objects.remove(cutter); return o


def holes(o, centers, r):
    for k, c_ in enumerate(centers):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c_, segments=32, ring_count=16); h_ = bpy.context.object
        m = o.modifiers.new(f"hole{k}", "BOOLEAN"); m.object = h_; m.operation = "DIFFERENCE"; m.solver = "EXACT"
        bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.modifier_apply(modifier=f"hole{k}"); bpy.data.objects.remove(h_)
    return o


head = to_mesh(head); head.parent = HEAD; head.name = "head_full"
for pg in head.data.polygons: pg.use_smooth = True
FULL_MESH = head.data.copy()
shellB = head.copy(); shellB.data = head.data.copy(); link(shellB); shellB.parent = HEAD; shellB.name = "shellB"
cut(head, True, 0.0)            # shellA: the far half (+y), stays put; its flat cut face shows the inside
cut(shellB, False, 0.0)         # shellB: the camera-side half (-y), swings away to open the head
SHELLB = shellB

brain_m = bl.mat_basic("brain", (0.8, 0.14, 0.3), rough=0.35, coat=0.6, sss=0.1, sss_radius=(1.0, 0.4, 0.4))
bmb = bpy.data.metaballs.new("brain"); bmb.resolution = 0.03; bmb.render_resolution = 0.02; bmb.materials.append(brain_m)
for co, r in [((-0.12, 0.0, 0.28), 0.5), ((0.08, 0.0, 0.3), 0.4), ((-0.28, 0.0, 0.12), 0.36), ((-0.15, 0, 0.0), 0.24)]:
    e = bmb.elements.new(type="ELLIPSOID"); e.co = co; e.radius = r; e.size_y = 1.25; e.size_z = 0.85
brain = link(bpy.data.objects.new("brain", bmb)); brain.parent = HEAD
brain = to_mesh(brain); brain.parent = HEAD
for pg in brain.data.polygons: pg.use_smooth = True
cut(brain, True, -0.006)        # brain cross-section sits just proud of the shell's cut face

# eyes: white ball + iris + pupil (pupil radius animated)
eye_w = bl.mat_basic("sclera", (0.95, 0.95, 0.95), rough=0.15, coat=1.0, emit=(1, 1, 1), emit_str=0.15)
iris_m = bl.mat_basic("iris", (0.12, 0.55, 0.45), rough=0.3, emit=(0.15, 0.7, 0.55), emit_str=0.4)
pupil_m = bl.mat_basic("pupil", (0.0, 0.0, 0.0), rough=0.1, coat=1.0)
PUPILS = []; EYES = {}
for s_ in (-1, 1):
    c = Vector((0.39, 0.17 * s_, 0.06)) if s_ > 0 else Vector((0.335, -0.075, 0.06))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, segments=40, ring_count=24, location=c); e_ = bpy.context.object
    bl.smooth(e_, 0); bl.assign(e_, eye_w); e_.parent = HEAD
    ir = bl.cylinder("iris", c + Vector((0.075, 0, 0)), 0.048, 0.012, rot=(0, math.pi / 2, 0), verts=40); bl.assign(ir, iris_m); ir.parent = HEAD
    pu = bl.cylinder("pupil", c + Vector((0.083, 0, 0)), 1.0, 0.006, rot=(0, math.pi / 2, 0), verts=40); bl.assign(pu, pupil_m); pu.parent = HEAD
    PUPILS.append(pu); EYES[s_] = c

# nerves
OPT_C = (0.15, 0.75, 1.0); TRI_C = (1.0, 0.33, 0.04)
opt_m, OPT_S, OPT_COL = emit_mat("optic", OPT_C, 1.2)
tri_m, TRI_S, TRI_COL = emit_mat("trigem", TRI_C, 0.6)
OPT = {}; TRI = {}
for s_ in (-1, 1):
    yy = (lambda v: 0.17 * s_ * v) if s_ > 0 else (lambda v: -0.03 - 0.02 * v)
    op = [(0.26, yy(1.0), 0.06), (0.16, yy(0.7), 0.035), (0.05, yy(0.25), 0.02), (-0.08, yy(0.5), 0.04), (-0.3, yy(0.8), 0.1)]
    tp = [(0.55, yy(0.3), -0.1), (0.4, yy(0.9), -0.1), (0.25, yy(1.0), -0.03), (0.155, yy(0.8), 0.005),
          (0.04, yy(0.6), -0.03), (-0.1, yy(0.5), -0.14), (-0.16, yy(0.3), -0.3)]
    tube("optic", op, 0.012, opt_m, par=HEAD); tube("trigem", tp, 0.011, tri_m, par=HEAD)
    OPT[s_] = polyline(op); TRI[s_] = polyline(tp)
CROSS = {1: Vector((0.16, 0.13, 0.015)), -1: Vector((0.16, -0.045, 0.012))}     # where the two run side by side

# light pulses along the eye nerves, sparks across the gap, pulses along the sneeze nerve
pul_m, PUL_S, _ = emit_mat("pulse", (0.7, 0.97, 1.0), 14.0)
spk_m, SPK_S, _ = emit_mat("spark", (1.0, 0.85, 0.4), 18.0)
tpl_m, TPL_S, _ = emit_mat("tpulse", (1.0, 0.65, 0.25), 14.0)
def specks(n, r, mat):
    out = []
    for k in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r); o = bpy.context.object; bl.assign(o, mat); o.parent = HEAD; out.append(o)
    return out
OPUL = specks(16, 0.0095, pul_m); SPARK = specks(16, 0.008, spk_m); TPUL = specks(16, 0.009, tpl_m)
spray_m, _, _ = emit_mat("spray", (0.85, 0.97, 1.0), 12.0)
SPRAY = []
for k in range(120):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.Random(k).uniform(0.005, 0.014)); o = bpy.context.object
    bl.assign(o, spray_m); o.parent = HEAD; SPRAY.append(o)

# sunglasses (slide down onto the face at the end)
GL = link(bpy.data.objects.new("glasses", None)); GL.parent = HEAD
lens_m = bl.mat_basic("lens", (0.02, 0.02, 0.03), rough=0.05, coat=1.0, spec=1.0)
frame_m = bl.mat_basic("gframe", (0.04, 0.04, 0.05), rough=0.3, coat=0.6)
for s_ in (-1, 1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.12, depth=0.02, location=(0.47, 0.17 * s_, 0.07), rotation=(0, math.pi / 2, 0))
    o = bpy.context.object; o.scale = (1.0, 1.35, 0.85); bl.smooth(o, 0); bl.assign(o, lens_m); o.parent = GL
    tube("arm", [(0.46, 0.27 * s_, 0.09), (0.25, 0.4 * s_, 0.1), (-0.04, 0.44 * s_, 0.06)], 0.012, frame_m, par=GL)
tube("bridge", [(0.47, -0.06, 0.11), (0.51, 0, 0.12), (0.47, 0.06, 0.11)], 0.02, frame_m, par=GL)
tube("brow_bar", [(0.47, -0.3, 0.16), (0.5, 0, 0.17), (0.47, 0.3, 0.16)], 0.018, frame_m, par=GL)

# exterior eye in shellB's socket (the real camera-side eye sits on the cut face inside)
c_ext = Vector((0.39, -0.17, 0.06))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, segments=40, ring_count=24, location=c_ext); e_ = bpy.context.object
bl.smooth(e_, 0); bl.assign(e_, eye_w); e_.parent = SHELLB
ir = bl.cylinder("iris_x", c_ext + Vector((0.075, 0, 0)), 0.048, 0.012, rot=(0, math.pi / 2, 0), verts=40); bl.assign(ir, iris_m); ir.parent = SHELLB
pu = bl.cylinder("pupil_x", c_ext + Vector((0.083, 0, 0)), 1.0, 0.006, rot=(0, math.pi / 2, 0), verts=40); bl.assign(pu, pupil_m); pu.parent = SHELLB
PUPILS.append(pu)
HEAD_PARTS = [o for o in bpy.data.objects if o.parent in (HEAD, SHELLB, GL) or o in (HEAD,)]

# ---------------- 3D crowd for "runs in families" / "one in four" (replaces the flat 2D icons) ----------------
CROWD = link(bpy.data.objects.new("crowd_root", None)); CROWD.location = (0, 0, -40)
lit_m = bl.mat_basic("lit", (1.0, 0.55, 0.12), rough=0.25, coat=1.0, emit=(1.0, 0.42, 0.04), emit_str=1.8)
HALO_M = emit_mat("halo", (1.0, 0.38, 0.03), 2.4)[0]
dim_m = bl.mat_basic("dim", (0.24, 0.28, 0.35), rough=0.3, coat=0.8)
eye_dim = bl.mat_basic("eye_dim", (0.08, 0.09, 0.11), rough=0.2, coat=1.0)
def crowd_head(name, loc, sc):
    out = {}
    for kind, mat in (("dim", dim_m), ("lit", lit_m)):
        o = bpy.data.objects.new(f"{name}_{kind}", FULL_MESH.copy()); link(o); o.data.materials.clear(); o.data.materials.append(mat)
        o.parent = CROWD; o.location = loc; o.scale = (sc, sc, sc); out[kind] = o
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.75 * sc, fill_type="NGON", location=(0, 0, 0), rotation=(0, math.pi / 2, 0))
    halo = bpy.context.object; bl.assign(halo, HALO_M); halo.parent = CROWD; halo.location = Vector(loc) + Vector((-0.6, 0, 0.1 * sc))
    out["halo"] = halo
    return out
FAMILY = [crowd_head("par0", (0, -0.85, 1.05), 1.0), crowd_head("par1", (0, 0.85, 1.05), 1.0)] + \
         [crowd_head(f"kid{k}", (0, y, -1.05), 0.62) for k, y in enumerate((-2.0, -0.67, 0.67, 2.0))]
GRID = [crowd_head(f"g{k}", (0, -1.8 + 1.2 * (k % 4), 1.25 - 1.25 * (k // 4)), 0.55) for k in range(12)]
GRID_LIT = {1: 0, 6: 1, 8: 2}          # grid index -> order it lights up (3 of 12 = about 1 in 4)
bpy.ops.mesh.primitive_plane_add(size=30, location=(-3.0, 0, -40), rotation=(0, math.radians(90), 0)); cb = bpy.context.object
bl.assign(cb, emit_mat("crowd_bg", (0.025, 0.035, 0.06), 1.0)[0])
CL = [bl.area_light((5.0, -3.0, -37.0), (0, 0, -40), 1400, 3.0, (1.0, 0.85, 0.65)),
      bl.area_light((-2.0, 3.0, -38.0), (0, 0, -40), 700, 2.0, (0.55, 0.75, 1.0))]

# ---------------- exploded LAYER STACK (style bible signature shot, 1.2-2.4 s) ----------------
STACK = link(bpy.data.objects.new("stack_root", None)); STACK.location = (0, 0, -80)
plate_m = bl.mat_basic("plate", (0.035, 0.04, 0.055), rough=0.45, coat=0.15, spec=0.3)
LAYERS = [("sunlight", (1.0, 0.78, 0.2)), ("eye", (0.35, 0.85, 1.0)), ("eye nerve", (0.2, 0.7, 1.0)),
          ("sneeze nerve", (1.0, 0.45, 0.08)), ("brain", (1.0, 0.35, 0.5)), ("nose", (0.85, 0.9, 1.0))]
PLATES = []
for k, (nm, colr) in enumerate(LAYERS):
    g = link(bpy.data.objects.new(f"layer{k}", None)); g.parent = STACK
    o = bl.box(f"plate{k}", (0, 0, 0), (1.5, 1.1, 0.05), bevel=0.04); bl.assign(o, plate_m); o.parent = g
    rim = bl.box(f"rim{k}", (0, 0, -0.012), (1.54, 1.14, 0.03), bevel=0.04); bl.assign(rim, emit_mat(f"rim{k}", colr, 5.0)[0]); rim.parent = g
    PLATES.append(g)
def on(k, o): o.parent = PLATES[k]; return o
sun_s = on(0, bl.cylinder("sun_disc", (0, 0, 0.1), 0.22, 0.06, verts=48)); bl.assign(sun_s, emit_mat("sun_disc", (1.0, 0.8, 0.3), 8.0)[0])
for j in range(10):
    a_ = j / 10 * 2 * math.pi
    r_ = on(0, bl.cylinder("ray", (0.36 * math.cos(a_), 0.36 * math.sin(a_), 0.06), 0.018, 0.16, rot=(0, math.pi / 2, a_), verts=12))
    bl.assign(r_, emit_mat("ray", (1.0, 0.75, 0.25), 6.0)[0])
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(0, 0, 0.22)); eb = on(1, bpy.context.object); bl.smooth(eb, 0); bl.assign(eb, eye_w)
ib = on(1, bl.cylinder("iris_s", (0.17, 0, 0.22), 0.11, 0.03, rot=(0, math.pi / 2, 0), verts=40)); bl.assign(ib, iris_m)
pb = on(1, bl.cylinder("pupil_s", (0.19, 0, 0.22), 0.05, 0.012, rot=(0, math.pi / 2, 0), verts=40)); bl.assign(pb, pupil_m)
on(2, tube("st_optic", [(-0.55, -0.2, 0.08), (-0.2, 0.15, 0.09), (0.2, -0.15, 0.09), (0.55, 0.2, 0.08)], 0.035, opt_m))
on(3, tube("st_trig", [(-0.55, 0.2, 0.08), (-0.2, -0.15, 0.09), (0.2, 0.15, 0.09), (0.55, -0.2, 0.08)], 0.035, tri_m))
for co, r in [((-0.1, 0, 0.17), 0.2), ((0.12, 0.05, 0.16), 0.17), ((0.0, -0.12, 0.15), 0.15)]:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=co); bb = on(4, bpy.context.object); bb.scale = (1.3, 1.0, 0.7); bl.smooth(bb, 0); bl.assign(bb, brain_m)
nz = on(5, bl.cylinder("nose_s", (0, 0, 0.16), 0.13, 0.24, rot=(0, math.radians(60), 0), verts=40)); bl.assign(nz, skin_m)
for j in range(14):
    rr_ = random.Random(j); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rr_.uniform(0.015, 0.03), location=(0.25 + rr_.uniform(0, 0.45), rr_.uniform(-0.3, 0.3), 0.12 + rr_.uniform(0, 0.25)))
    bl.assign(on(5, bpy.context.object), spray_m)
STK_L = [bl.area_light((2.5, -3.0, 3.5), (0, 0, 0), 900, 3.0, (1.0, 0.95, 0.9)), bl.area_light((-3, 2.5, 2.0), (0, 0, 0), 600, 2.0, (0.5, 0.7, 1.0))]
for L in STK_L: L.location = Vector(L.location) + Vector((0, 0, -80)); bl.look_at(L, (0, 0, -80))
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -82.5)); fl_ = bpy.context.object
bl.assign(fl_, bl.mat_basic("stack_floor", (0.015, 0.017, 0.022), rough=0.55))
GRID_SPRAY = {}
for gk in GRID_LIT:
    sp_ = []
    for j in range(24):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.Random(50 + j).uniform(0.012, 0.03)); o = bpy.context.object
        bl.assign(o, spray_m); o.parent = CROWD; sp_.append(o)
    GRID_SPRAY[gk] = sp_


def stack_gap(t):
    return 0.07 + 0.44 * ease(prog(t, STK0, 0.32))


def stack_cam(t):
    u = ease(prog(t, STK0, CRW0 - STK0))
    tgt = Vector((0, 0, -80 + 2.5 * stack_gap(t) + 0.05))
    loc = tgt + Vector((2.0 - 0.25 * u, -2.6 + 0.3 * u, 1.75 + 0.2 * u))
    return tgt, loc, 30


# ---------------- lights ----------------
SUN = bl.area_light((4.0, -2.4, 2.4), (0.3, 0, 0), 50, 2.5, (1.0, 0.82, 0.55))
FILL = bl.area_light((-2.0, -3.0, 0.8), (0, 0, 0), 120, 3.0, (0.5, 0.65, 1.0))
bl.area_light((-2.5, 2.5, 1.5), (0, 0, 0), 160, 1.5, (0.6, 0.8, 1.0))

# ---------------- choreography ----------------
def sun_amt(t):
    """0 = shade, 1 = full sun"""
    if t >= H0: return sun_amt(t - DUR) if t - DUR > -1.2 else 0.0
    if t < 0: return ease(prog(t, -0.3, 0.25))                       # loop tail: the sun blazes back in
    if t < INS0: return 1.0                                           # frame 0: already in blazing sun, mid-sneeze
    if t < GLASSW: return 1.0
    return 1.0 - 0.6 * ease(prog(t, GLASSW + 0.1, 0.5))


def pupil_r(t):
    s = sun_amt(t)
    if B0 <= t < C0: s = ease(prog(t, SHRINKW - 0.3, 0.45))       # the eye close-up: shrink lands on "shrink"
    if t >= GLASSW and t < H0: s = 1.0 - 0.7 * ease(prog(t, GLASSW + 0.2, 0.6))
    return 0.034 - 0.024 * s


def sneeze(t):
    """head snap (0..1 curve) for each sneeze"""
    v = 0.0
    for ts in (SNZ0, SNZ1, SNZ2, FIREW + 0.05, DUR + SNZ0):
        d = t - ts
        if -0.35 < d < 0: v = max(v, -0.35 * ease((d + 0.35) / 0.35))           # wind-up: head tips back
        if 0 <= d < 0.6: v = max(v, (1 - ease(d / 0.6))) if d > 0.05 else max(v, d / 0.05)
    return v


def head_pose(t):
    tt = t if t < H0 else t - DUR
    walk = 0.14 * tt if tt < B0 else 0.14 * B0
    bob = 0.012 * math.sin(tt * 2 * math.pi * 1.8) if tt < L2 else 0.0
    sn = sneeze(t)
    return Vector((walk, 0, bob)), math.radians(14) * sn


def cam_pose(t):
    hp, _ = head_pose(t)
    tt = t if t < H0 else t - DUR
    if tt < B0:                                                               # A: 3/4 front, walking into the sun; push in on "crossed wires"
        u = ease(prog(tt, L2 + 0.3, B0 - L2 - 0.3))
        tgt = hp + vlerp((0.3, 0, -0.32), (0.2, -0.12, -0.12), u)
        loc = hp + vlerp((1.85, -2.05, 0.28), (0.95, -0.95, 0.2), u)
        return tgt, loc, 35 + 5 * u
    if t < C0:                                                                # B: the eye, front 3/4, pulses leave down the nerve
        u = ease(prog(t, B0, C0 - B0))
        e = EYES[-1]
        return hp + e + Vector((0.03, 0, 0)), hp + e + vlerp((0.62, -0.42, 0.1), (0.42, -0.36, 0.08), u), 50
    if t < D0:                                                                # C: track along both nerves, front to back
        u = ease(prog(t, C0, D0 - C0))
        tgt = hp + vlerp((0.3, -0.12, -0.04), (0.16, -0.12, 0.0), u)
        return tgt, tgt + Vector((0.06, -0.9, 0.24)), 40
    if t < FIREW - 0.25:                                                      # D: the crossing close-up (signature)
        u = ease(prog(t, D0, FIREW - 0.25 - D0))
        c = CROSS[-1]
        return hp + c + Vector((0.03, 0, -0.01)), hp + c + vlerp((0.04, -0.88, 0.22), (0.02, -0.66, 0.16), u), 40
    if t < INS0 + 0.1:                                                        # D2: pull back for the sneeze
        u = ease(prog(t, FIREW - 0.25, 0.5))
        return hp + vlerp(CROSS[-1] + Vector((0.05, 0, 0)), (0.42, 0, -0.08), u), hp + vlerp(CROSS[-1] + Vector((0.02, -0.66, 0.16)), (1.55, -1.7, 0.2), u), 38
    u = ease(prog(t, G0, GLASSW - G0))                                        # G: 3/4 front, sunglasses
    return hp + Vector((0.38, 0, -0.2)), hp + vlerp((1.55, -1.65, 0.2), (1.35, -1.45, 0.15), u), 38


FOC = link(bpy.data.objects.new("focus", None))
cam = bl.camera((2, -2, 0), (0, 0, 0), lens=35, dof_obj=FOC, fstop=2.8)
cam.data.clip_start = 0.02


def open_amt(t):
    """0 = closed porcelain head, 1 = camera-side half swung away (exploded cut-away)"""
    tt = t if t < H0 else t - DUR
    if tt < 0: return 0.0
    if tt < 3.0: return 0.0
    if tt < INS0: return ease(prog(tt, L2 + 0.1, 0.45)) * (1 - ease(prog(tt, FIREW - 0.35, 0.25)))
    return 0.0


def crowd_cam(t):
    if t < HEAD1:                                    # "some people sneeze. Every time." — low 3/4 on the grid
        u = ease(prog(t, CRW0, HEAD1 - CRW0))
        return Vector((0, 0, -40.3)), Vector((6.4 - 0.5 * u, -2.6 + 0.6 * u, -40.6)), 30
    if t < INS1:
        u = ease(prog(t, INS0, INS1 - INS0))
        return Vector((0, 0, -40.2)), Vector((7.4 - 0.6 * u, -0.5 + 0.5 * u, -39.8)), 27
    u = ease(prog(t, INS1, G0 - INS1))
    return Vector((0, 0, -40.1)), Vector((7.6 - 0.6 * u, 0.4 - 0.4 * u, -39.7)), 26


def apply(t):
    in_stack = STK0 <= t < CRW0
    in_crowdA = CRW0 <= t < HEAD1
    in_crowd = INS0 <= t < G0 or in_crowdA
    for o in HEAD_PARTS: o.hide_render = in_crowd or in_stack
    for k, g in enumerate(PLATES):
        g.location = Vector((0, 0, (len(PLATES) - 1 - k) * stack_gap(t)))
        g.rotation_euler = (0, 0, 0.25 * ease(prog(t, STK0, 1.2)) + 0.04 * math.sin(t * 2 + k))
    if in_stack:
        tgt, loc, lens = stack_cam(t)
        cam.location = loc; bl.look_at(cam, tgt); cam.data.lens = lens; FOC.location = tgt; cam.data.dof.aperture_fstop = 8.0
        for grp in (FAMILY, GRID):
            for h_ in grp:
                for o in h_.values(): o.hide_render = True
        for sp_ in GRID_SPRAY.values():
            for o in sp_: o.hide_render = True
        return
    for gk, sp_ in GRID_SPRAY.items():
        hd = GRID[gk]["lit"].location
        for j, o in enumerate(sp_):
            r = random.Random(900 + j + gk); vis = False
            for ts in (CRW0 + 0.15 + 0.12 * GRID_LIT[gk], SNZ1, SNZ2 + 0.1 * GRID_LIT[gk]):
                d = t - ts - r.uniform(0, 0.05)
                if in_crowdA and 0 < d < 0.6:
                    vis = True; dirv = Vector((1.0, r.uniform(-0.6, 0.6), r.uniform(-0.7, 0.3))).normalized()
                    o.location = hd + Vector((0.36, 0, -0.1)) + dirv * r.uniform(0.8, 1.8) * d
            o.hide_render = not vis
    for o in HEAD_PARTS: o.hide_render = in_crowd
    for grp, active in ((FAMILY, False), (GRID, in_crowd)):
        for k, h_ in enumerate(grp):
            if grp is FAMILY: lit = (k == 0 and t >= PARW) or (k in (2, 4) and t >= PASSW + 0.1 + 0.12 * (k - 2))
            else: lit = k in GRID_LIT and (in_crowdA or t >= FOURW + 0.05 + 0.12 * GRID_LIT[k])
            h_["dim"].hide_render = not active or lit; h_["lit"].hide_render = not active or not lit; h_["halo"].hide_render = not active or not lit
            snap = 0.0
            if in_crowdA and k in GRID_LIT:
                for ts in (CRW0 + 0.15 + 0.12 * GRID_LIT[k], SNZ1, SNZ2 + 0.1 * GRID_LIT[k]):
                    d = t - ts
                    if 0 <= d < 0.5: snap = max(snap, 1 - ease(d / 0.5))
            h_["dim"].rotation_euler = h_["lit"].rotation_euler = (0, math.radians(16) * snap, 0.12 * math.sin(t * 1.3 + k))
    if in_crowd:
        tgt, loc, lens = crowd_cam(t)
        cam.location = loc; bl.look_at(cam, tgt); cam.data.lens = lens; FOC.location = tgt; cam.data.dof.aperture_fstop = 8.0
        return
    o_ = open_amt(t)
    SKIN_BC.default_value = tuple(lerp_ * (1 - o_) + dk * o_ for lerp_, dk in zip((0.86, 0.88, 0.92), (0.035, 0.042, 0.06))) + (1,)
    SHELLB.location = Vector((-0.75 * o_, -0.55 * o_, 0.1 * o_)); SHELLB.rotation_euler = (0, 0, -1.0 * o_)
    hp, pitch = head_pose(t)
    HEAD.location = hp; HEAD.rotation_euler = (0, pitch, 0)
    s = sun_amt(t)
    SUN.data.energy = (60 + 2600 * s) * (1 - 0.8 * open_amt(t)); FILL.data.energy = (140 - 60 * s) * (1 - 0.5 * open_amt(t))
    BACK_C.default_value = (0.02 + 0.2 * s, 0.03 + 0.08 * s, 0.06 - 0.03 * s, 1)
    DUST_S.default_value = 4.0 * s
    SKIN_EDGE.default_value = (1.6 + 0.6 * s) * (0.45 if C0 <= t < FIREW - 0.25 else 1.0)
    for pu in PUPILS:
        r = pupil_r(t); pu.scale = (r, r, 1)
    # eye nerve: pulses stream while the sun is on (and strongly from "eye nerve")
    on_o = s * (0.5 + 0.5 * ease(prog(t, EYEW - 0.4, 0.5))) if t < INS0 or t >= H0 else 0.0
    OPT_S.default_value = 1.0 + 2.2 * on_o
    big = 2.2 if B0 <= t < C0 else 1.0
    for k, o in enumerate(OPUL):
        side = -1 if k % 2 == 0 else 1
        u = ((t * 0.55) + k / len(OPUL)) % 1.0
        o.location = along(OPT[side], u); o.hide_render = on_o < 0.15
        o.scale = (big, big, big)
    # spill-over: sparks jump the gap; sneeze nerve blazes
    spill = 0.0
    for ts, w in ((SNZ1 - 0.45, 0.5), (SNZ2 - 0.4, 0.45), (CROSSW + 0.1, 0.8), (SPILLW + 0.1, 1.6)):
        spill = max(spill, ease(prog(t, ts, 0.25)) * (1 - ease(prog(t, ts + w, 0.4))))
    if TRIGW - 0.2 <= t < D0: spill = max(spill, 0.0)
    tri_glow = max(spill, 0.9 * ease(prog(t, TRIGW - 0.15, 0.35)) * (1 - prog(t, D0, 0.3)) if C0 <= t < D0 else 0.0,
                   ease(prog(t, SPILLW + 0.25, 0.5)) * (1 - ease(prog(t, FIREW + 0.6, 0.5))) if D0 <= t < INS0 + 0.1 else 0.0)
    TRI_S.default_value = 0.7 + 3.2 * tri_glow
    for k, o in enumerate(SPARK):
        side = -1 if k % 2 == 0 else 1
        r = random.Random(30 + k); ph = (t * 3.2 + r.random()) % 1.0
        a = along(OPT[side], 0.38 + 0.04 * r.uniform(-1, 1)); b = along(TRI[side], 0.5 + 0.04 * r.uniform(-1, 1))
        o.location = a.lerp(b, ph) + Vector((0, 0, 0.012 * math.sin(ph * math.pi)))
        o.hide_render = spill < 0.2
    for k, o in enumerate(TPUL):
        side = -1 if k % 2 == 0 else 1
        u = (0.5 + (t * 0.9 + k / len(TPUL)) % 1.0 * 0.5)
        o.location = along(TRI[side], 1.0 - u) if k % 4 < 2 else along(TRI[side], u)
        o.hide_render = tri_glow < 0.35
    # sneeze spray from the nose
    for k, o in enumerate(SPRAY):
        r = random.Random(900 + k); vis = False
        for ts in (SNZ0 - 0.25, SNZ1, SNZ2, FIREW + 0.05):
            d = (t if t < H0 else t - DUR) - ts - r.uniform(0, 0.06)
            if 0 < d < 0.75:
                vis = True; sp = r.uniform(1.2, 3.6); dirv = Vector((1.0, r.uniform(-0.75, 0.75), r.uniform(-0.8, 0.4))).normalized()
                o.location = Vector((0.64, 0, -0.16)) + dirv * sp * d * (1 - 0.35 * d) + Vector((0, 0, -0.25 * d * d))
        o.hide_render = not vis
    # sunglasses slide down from above on "Sunglasses"
    g = ease(prog(t, GLASSW - 0.45, 0.45)) if G0 - 0.1 <= t < H0 else 0.0
    GL.location = Vector((0.12 * (1 - g), 0, 0.9 * (1 - g))); GL.hide_render = g <= 0.001
    for o in GL.children: o.hide_render = g <= 0.001
    tgt, loc, lens = cam_pose(t)
    drift = Vector((0.01 * math.sin(t * 0.9), 0.0, 0.008 * math.sin(t * 1.1 + 1)))
    cam.location = loc + drift; bl.look_at(cam, tgt + drift * 0.5); cam.data.lens = lens
    FOC.location = tgt; dist = (loc - tgt).length
    cam.data.dof.aperture_fstop = 4.5 + 1.5 * max(0.0, dist - 0.6)


TRACK_PTS = {**{f"plate{k}": (lambda k=k: PLATES[k].matrix_world @ Vector((0.75 * (1 if k % 2 else -1), 0, 0.02))) for k in range(len(PLATES))},
             **{f"grid{k}": (lambda k=k: GRID[k]["lit"].matrix_world @ Vector((0.0, 0, 0.75))) for k in GRID_LIT},
             "eye": lambda: HEAD.matrix_world @ (EYES[-1] + Vector((0.08, 0, 0))),
             "eye_far": lambda: HEAD.matrix_world @ (EYES[1] + Vector((0.08, 0, 0))),
             "optic": lambda: HEAD.matrix_world @ along(OPT[-1], 0.62),
             "trigem": lambda: HEAD.matrix_world @ along(TRI[-1], 0.25),
             "cross": lambda: HEAD.matrix_world @ CROSS[-1],
             "nose": lambda: HEAD.matrix_world @ Vector((0.64, 0, -0.16)),
             "brain": lambda: HEAD.matrix_world @ Vector((-0.1, 0, 0.35)),
             "head": lambda: HEAD.matrix_world @ Vector((0.1, 0, 0.1)),
             "glasses": lambda: GL.matrix_world @ Vector((0.47, -0.17, 0.07))}


def track_all():
    out = {}
    for i in range(int(DUR * 30) + 1):
        t = i / 30; sc.frame_set(i); apply(t); bpy.context.view_layer.update()
        d = {}
        for k, fn in TRACK_PTS.items():
            q = world_to_camera_view(sc, cam, fn()); d[k] = [round(q.x * 1080, 1), round((1 - q.y) * 1920, 1)]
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
