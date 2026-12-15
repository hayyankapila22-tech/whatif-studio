"""D21 Blender hero scene — night rollercoaster crest with an x-ray rider.
Steel track (two rails, ties, spine beam, supports, chase lights) over a crest into a steep drop; one red car; the rider is a
frosted x-ray body (metaballs) with a glowing stomach + coiled guts hung from the spine on thin strands, faint ribs + spine,
nerve strands and a small inner-ear spiral. Organs lift ("float") relative to the body whenever the car falls; nerves glow on
"Nerves"; the inner ear pulses on "inner ear". Everything is driven per frame from episode time t (frame i -> t = i/30) and
timings.json. Writes shot/NNNN.png (every frame) and shot/track.json (screen positions of key points) for the 2D layer.
Run:  BL_TEST=<frame> bash ../../tools/blender/render.sh shot.py   |   bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy, bmesh
from mathutils import Vector, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]

# shot boundaries (cuts) from the voice
B0 = P[4]["t0"] - 0.14; C0 = P[6]["t0"] - 0.16; D0 = P[9]["t0"] - 0.16; E0 = P[11]["t0"] - 0.14
F0 = P[14]["t0"] - 0.12; G0 = P[17]["t0"] - 0.12; H0 = P[18]["t1"] + 0.06
FALLW = kw(7); VANW = kw(8); STRAPW = kw(9); GUTSW = kw(10); LAGW = kw(12); FLOATW = kw(13)
NERVEW = kw(14); EARW = kw(15); ALARMW = kw(16); DROPW = kw(17); CATCHW = wt(18, 2)
FRAMES = list(range(int(DUR * 30) + 1))


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def prog(t, t0, d): return clamp((t - t0) / d)
def lerp(a, b, u): return a + (b - a) * u
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)


# ---------------- track profile ----------------
def h(x):
    if x < 0: return 3.0 * math.exp(-(x / 5.0) ** 2)
    return -2.5 + 5.5 * math.exp(-(x / 2.6) ** 2)
def dh(x, e=1e-3): return (h(x + e) - h(x - e)) / (2 * e)
def tpos(x): return Vector((x, 0.0, h(x)))
def pitch(x): return -math.atan(dh(x))          # rotation about Y so the car's +x follows the track


# ---------------- scene ----------------
sc = bl.reset()
sc.cycles.transparent_max_bounces = 24
sc.render.film_transparent = False
# night sky: horizon glow -> deep navy, faint stars
wt_ = sc.world.node_tree; wn = wt_.nodes
bg = wn["Background"]
tc = wn.new("ShaderNodeTexCoord"); sep = wn.new("ShaderNodeSeparateXYZ"); wt_.links.new(tc.outputs["Generated"], sep.inputs[0])
ramp = wn.new("ShaderNodeValToRGB"); wt_.links.new(sep.outputs["Z"], ramp.inputs[0])
ramp.color_ramp.elements[0].position = -0.05; ramp.color_ramp.elements[0].color = (0.10, 0.045, 0.11, 1)
ramp.color_ramp.elements[1].position = 0.35; ramp.color_ramp.elements[1].color = (0.004, 0.008, 0.02, 1)
vor = wn.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 220
wt_.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
st = wn.new("ShaderNodeMath"); st.operation = "LESS_THAN"; st.inputs[1].default_value = 0.035
wt_.links.new(vor.outputs["Distance"], st.inputs[0])
stm = wn.new("ShaderNodeMath"); stm.operation = "MULTIPLY"; stm.inputs[1].default_value = 0.35
wt_.links.new(st.outputs[0], stm.inputs[0])
stz = wn.new("ShaderNodeMath"); stz.operation = "MULTIPLY"; wt_.links.new(stm.outputs[0], stz.inputs[0])
zc = wn.new("ShaderNodeMath"); zc.operation = "GREATER_THAN"; zc.inputs[1].default_value = 0.08
wt_.links.new(sep.outputs["Z"], zc.inputs[0]); wt_.links.new(zc.outputs[0], stz.inputs[1])
add = wn.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "ADD"; add.inputs["Factor"].default_value = 1.0
wt_.links.new(ramp.outputs["Color"], add.inputs[6]); wt_.links.new(stz.outputs[0], add.inputs[7])
wt_.links.new(add.outputs[2], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m, em.inputs["Strength"], em.inputs["Color"]


def xray_mat(name, color, edge=2.0, fill=0.12, fill_emit=0.0):
    """see-through material: glowing rim (facing-ratio), faint tinted fill, rest transparent (as D18)"""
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
    return m, em.inputs["Strength"], pb.inputs["Emission Strength"], m1.inputs["Fac"]


def link(o):
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    return o


def parent(o, p):
    bpy.context.view_layer.update(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); return o


def tube(name, pts, r, mat, res=10, cyclic=False, par=None):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4
    c.use_fill_caps = True
    s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1); s.use_cyclic_u = cyclic
    for k, p in enumerate(pts):
        bp = s.bezier_points[k]; bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    c.resolution_u = res
    o = bpy.data.objects.new(name, c); link(o); c.materials.append(mat)
    if par is not None: o.parent = par
    return o


def set_tube(o, pts):
    s = o.data.splines[0]
    for k, p in enumerate(pts): s.bezier_points[k].co = p


# ---------------- track (world) ----------------
steel = bl.mat_basic("steel", (0.62, 0.66, 0.72), rough=0.28, metal=1.0)
steel_dk = bl.mat_basic("steel_dk", (0.16, 0.18, 0.22), rough=0.45, metal=0.8)
XS = [x * 0.1 for x in range(-170, 131)]
for side in (-0.42, 0.42):
    pts = [Vector((x, side, h(x) - 0.05)) for x in XS[::3]]
    c = bpy.data.curves.new("rail", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 0.045; c.bevel_resolution = 4
    s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
    for k, p in enumerate(pts): s.points[k].co = (*p, 1)
    link(bpy.data.objects.new("rail", c)).data.materials.append(steel)
# spine beam under the ties
pts = [Vector((x, 0, h(x) - 0.42)) for x in XS[::3]]
c = bpy.data.curves.new("spine_beam", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 0.11; c.bevel_resolution = 3
s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
for k, p in enumerate(pts): s.points[k].co = (*p, 1)
link(bpy.data.objects.new("spine_beam", c)).data.materials.append(steel_dk)
# ties (one mesh)
bm = bmesh.new()
x = -17.0
while x < 13.0:
    th = pitch(x); R = Matrix.Rotation(th, 4, "Y")
    M = Matrix.Translation(tpos(x) + Vector((0, 0, -0.16))) @ R @ Matrix.Diagonal((0.07, 0.98, 0.1, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    # strut from tie to beam
    M2 = Matrix.Translation(tpos(x) + Vector((0, 0, -0.3))) @ R @ Matrix.Diagonal((0.05, 0.05, 0.26, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M2)
    x += 0.42
me = bpy.data.meshes.new("ties"); bm.to_mesh(me); bm.free()
link(bpy.data.objects.new("ties", me)).data.materials.append(steel_dk)
# supports
bm = bmesh.new()
for x in [-15, -12, -9, -6.5, -4, -2, 0, 2.2, 4.4, 7, 10]:
    top = h(x) - 0.5; bot = -9.0
    for dy in (-0.55, 0.55):
        M = Matrix.Translation(Vector((x, dy * 1.2, (top + bot) / 2))) @ Matrix.Diagonal((0.12, 0.12, top - bot, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    M = Matrix.Translation(Vector((x, 0, top))) @ Matrix.Diagonal((0.12, 1.45, 0.12, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M)
me = bpy.data.meshes.new("supports"); bm.to_mesh(me); bm.free()
link(bpy.data.objects.new("supports", me)).data.materials.append(steel_dk)
# chase lights along both sides of the track
bulb_m, BULB_S, _ = emit_mat("bulbs", (1.0, 0.72, 0.38), 9.0)
bm = bmesh.new(); x = -16.5
while x < 12.5:
    for side in (-0.56, 0.56):
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.025, matrix=Matrix.Translation(tpos(x) + Vector((0, side, -0.12))))
    x += 0.55
me = bpy.data.meshes.new("bulbs"); bm.to_mesh(me); bm.free()
link(bpy.data.objects.new("bulbs", me)).data.materials.append(bulb_m)
# far city lights + ground
ground = bl.mat_basic("ground", (0.01, 0.012, 0.018), rough=0.9)
bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -9.0)); bl.assign(bpy.context.object, ground)
city_m, _, _ = emit_mat("city", (1.0, 0.62, 0.3), 14.0)
city2_m, _, _ = emit_mat("city2", (0.45, 0.7, 1.0), 10.0)
for mi, mat in enumerate((city_m, city2_m)):
    bm = bmesh.new(); rr = random.Random(7 + mi)
    for _ in range(420):
        a = rr.uniform(-0.2, math.pi + 0.2); d = rr.uniform(22, 90)
        p = Vector((d * math.cos(a) * 1.3, d * math.sin(a) + 6, -8.9 + rr.uniform(0, 0.4)))
        bmesh.ops.create_icosphere(bm, subdivisions=0, radius=rr.uniform(0.06, 0.16), matrix=Matrix.Translation(p))
    me = bpy.data.meshes.new("city"); bm.to_mesh(me); bm.free()
    link(bpy.data.objects.new("city", me)).data.materials.append(mat)

# ---------------- car (local frame: +x forward, +z up, origin on the rail tops at the centre) ----------------
CAR = bpy.data.objects.new("car", None); link(CAR)
red = bl.mat_basic("car_red", (0.72, 0.04, 0.05), rough=0.22, coat=1.0)
trim = bl.mat_basic("trim", (0.05, 0.05, 0.06), rough=0.4)
yel = bl.mat_basic("harness", (1.0, 0.75, 0.08), rough=0.25, metal=0.3, emit=(1.0, 0.7, 0.05), emit_str=0.0)
HARN_E = yel.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for nm, loc, dims, mat in [("tub", (0.18, 0, 0.2), (1.45, 0.98, 0.26), red), ("nose", (0.86, 0, 0.21), (0.3, 0.9, 0.24), red),
                           ("lipL", (0.18, -0.49, 0.34), (1.35, 0.06, 0.06), trim), ("lipR", (0.18, 0.49, 0.34), (1.35, 0.06, 0.06), trim),
                           ("seatback", (-0.42, 0, 0.62), (0.08, 0.7, 0.7), trim), ("chassis", (0.18, 0, 0.07), (1.3, 0.7, 0.1), trim)]:
    o = bl.box(nm, loc, dims, bevel=0.05 if nm in ("tub", "nose") else 0.02); bl.assign(o, mat); o.parent = CAR
for wx in (-0.35, 0.65):
    for wy in (-0.42, 0.42):
        o = bl.cylinder("wheel", (wx, wy, 0.06), 0.07, 0.06, rot=(math.pi / 2, 0, 0), verts=24); bl.assign(o, trim); o.parent = CAR
# lap bar + over-the-shoulder harness
tube("lapbar", [Vector((0.5, -0.36, 0.5)), Vector((0.53, 0, 0.53)), Vector((0.5, 0.36, 0.5))], 0.026, yel, par=CAR)
for sy in (-0.2, 0.2):
    tube("harness", [Vector((-0.44, sy * 1.05, 1.06)), Vector((-0.24, sy * 1.15, 1.17)), Vector((0.0, sy * 0.95, 1.1)),
                     Vector((0.12, sy * 0.35, 0.98)), Vector((0.17, sy * 0.12, 0.86))], 0.016, yel, par=CAR)
tube("harness_mid", [Vector((0.17, 0, 0.88)), Vector((0.2, 0, 0.84)), Vector((0.32, 0, 0.62)), Vector((0.52, 0, 0.53))], 0.02, yel, par=CAR)

# ---------------- rider (child of the car) ----------------
RID = bpy.data.objects.new("rider", None); link(RID); RID.parent = CAR
skin_m, SKIN_EDGE, _, SKIN_FILL = xray_mat("skin", (0.55, 0.8, 1.0), edge=1.7, fill=0.035, fill_emit=0.0)
mb = bpy.data.metaballs.new("body"); mb.resolution = 0.03; mb.render_resolution = 0.018; mb.threshold = 0.6
mb.materials.append(skin_m)


def mball(co, r, kind="BALL", a=None, b=None, sx=1, sy=1, sz=1):
    e = mb.elements.new(type=kind); e.radius = r
    if co is not None: e.co = co
    if kind == "CAPSULE":
        d = Vector(b) - Vector(a); e.co = (Vector(a) + Vector(b)) / 2; e.size_x = d.length / 2
        e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
    if kind == "ELLIPSOID": e.size_x, e.size_y, e.size_z = sx, sy, sz
    return e


mball((-0.04, 0, 0.38), 0.27, "ELLIPSOID", sx=0.7, sy=1.0, sz=0.8)          # pelvis
mball((0.0, 0, 0.58), 0.27, "ELLIPSOID", sx=0.7, sy=0.95, sz=0.9)           # belly
mball((-0.02, 0, 0.8), 0.3, "ELLIPSOID", sx=0.68, sy=1.05, sz=0.85)         # chest
mball(None, 0.12, "CAPSULE", a=(-0.04, -0.2, 0.93), b=(-0.04, 0.2, 0.93))   # shoulders
mball((-0.01, 0, 1.03), 0.1)                                                  # neck
mball((0.02, 0, 1.2), 0.2, "ELLIPSOID", sx=0.95, sy=0.85, sz=1.05)          # head
for s_ in (-1, 1):
    mball(None, 0.075, "CAPSULE", a=(-0.04, 0.26 * s_, 0.9), b=(0.12, 0.3 * s_, 0.68))   # upper arm
    mball(None, 0.065, "CAPSULE", a=(0.12, 0.3 * s_, 0.68), b=(0.34, 0.26 * s_, 0.54))   # forearm to the lap bar
    mball(None, 0.1, "CAPSULE", a=(0.0, 0.12 * s_, 0.36), b=(0.42, 0.13 * s_, 0.4))      # thigh
body = bpy.data.objects.new("body", mb); link(body); body.parent = RID

# skeleton hints: spine + ribs (faint bone x-ray)
bone_m, BONE_E, _, _ = xray_mat("bone", (0.7, 0.82, 1.0), edge=0.9, fill=0.18, fill_emit=0.1)
bm = bmesh.new()
for k in range(14):
    z = 0.36 + k * 0.05; xb = -0.17 + 0.03 * math.sin(k * 0.45)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((xb, 0, z))) @ Matrix.Diagonal((0.05, 0.06, 0.034, 1)))
me = bpy.data.meshes.new("spine"); bm.to_mesh(me); bm.free()
spine = link(bpy.data.objects.new("spine", me)); spine.data.materials.append(bone_m); spine.parent = RID
m_ = spine.modifiers.new("bev", "BEVEL"); m_.width = 0.012; m_.segments = 2
for k in range(0):
    z = 0.92 - k * 0.07; w = 0.2 + 0.015 * k
    for s_ in (-1, 1):
        tube("rib", [Vector((-0.16, 0.02 * s_, z)), Vector((-0.08, w * 0.95 * s_, z - 0.02)), Vector((0.08, w * 0.9 * s_, z - 0.07)),
                     Vector((0.16, 0.06 * s_, z - 0.12))], 0.011, bone_m, par=RID)

# organs group (lifts + lags relative to the body)
ORG = bpy.data.objects.new("organs", None); link(ORG); ORG.parent = RID
STOM_C = (1.0, 0.16, 0.1); GUT_C = (1.0, 0.45, 0.12)
stom_m, STOM_EDGE, STOM_FILL, _ = xray_mat("stomach", STOM_C, edge=3.0, fill=0.9, fill_emit=2.2)
gut_m, GUT_EDGE, GUT_FILL, _ = xray_mat("guts", GUT_C, edge=2.4, fill=0.85, fill_emit=1.4)
smb = bpy.data.metaballs.new("stomach"); smb.resolution = 0.02; smb.render_resolution = 0.012; smb.threshold = 0.6
smb.materials.append(stom_m)
for co, r in [((0.0, 0.1, 0.76), 0.11), ((0.05, 0.07, 0.69), 0.12), ((0.08, 0.0, 0.64), 0.1), ((0.06, -0.07, 0.62), 0.075), ((0.02, -0.1, 0.64), 0.055)]:
    e = smb.elements.new(type="BALL"); e.co = co; e.radius = r
stom = bpy.data.objects.new("stomach_o", smb); link(stom); stom.parent = ORG
# coiled guts: a serpentine tube packed under the stomach
gp = []
for row in range(4):
    z = 0.53 - row * 0.045
    ys = [-0.15 + 0.3 * k / 6 for k in range(7)]
    if row % 2: ys = ys[::-1]
    for k, y in enumerate(ys):
        gp.append(Vector((0.08 + 0.025 * math.sin(k * 1.7 + row), y, z + 0.012 * math.sin(k * 2.3 + row))))
guts = tube("guts", gp, 0.03, gut_m, res=8, par=ORG)
# nerve web on the stomach + guts (moves with them)
nerve_m, NERVE_S, NERVE_C = emit_mat("nerves", (1.0, 0.85, 0.5), 0.25)
NERVES = []
rr = random.Random(3)
for k in range(9):
    a0 = rr.uniform(0, 2 * math.pi); z0 = rr.uniform(0.47, 0.76)
    cx = 0.06 if z0 > 0.58 else 0.09
    pts = [Vector((cx + 0.12 * math.cos(a0 + j * 0.35), 0.0 + 0.12 * math.sin(a0 + j * 0.35), z0 + 0.03 * j - 0.04)) for j in range(4)]
    NERVES.append(tube("nerve_web", pts, 0.0045, nerve_m, par=ORG))
# strands from the spine to the organs (stretch as the organs lift)
strand_m, STRAND_S, STRAND_C = emit_mat("strands", (1.0, 0.85, 0.6), 0.5)
ANCH = [(Vector((-0.15, 0.05, 0.74)), Vector((0.0, 0.08, 0.7))), (Vector((-0.15, -0.04, 0.66)), Vector((0.02, -0.06, 0.63))),
        (Vector((-0.14, 0.06, 0.52)), Vector((0.05, 0.08, 0.5))), (Vector((-0.14, -0.06, 0.48)), Vector((0.05, -0.1, 0.45))),
        (Vector((-0.15, 0.0, 0.58)), Vector((0.04, 0.0, 0.55)))]
STRANDS = [tube("strand", [a, a.lerp(b, 0.5), b], 0.006, strand_m, par=RID) for a, b in ANCH]
# inner ear spiral (camera side of the head)
ear_m, EAR_S, _ = emit_mat("ear", (1.0, 0.78, 0.2), 0.6)
sp = [Vector((0.0 + 0.02 * (1 - j / 30) * math.cos(j * 0.55), -0.07, 1.2 + 0.02 * (1 - j / 30) * math.sin(j * 0.55))) for j in range(26)]
ear = tube("inner_ear", sp, 0.0035, ear_m, par=RID)
earn = tube("ear_nerve", [Vector((0.0, -0.07, 1.2)), Vector((-0.06, -0.04, 1.12)), Vector((-0.14, 0.0, 1.0)), Vector((-0.16, 0.0, 0.88))],
            0.005, nerve_m, par=RID)
RID.location = (-0.1, 0, -0.08); RID.scale = (1.25, 1.25, 1.25)

# lights travel with the car (consistent look in every shot)
for loc, tgt, en, size, col in [((1.6, -2.2, 2.4), (0, 0, 0.7), 260, 2.0, (1.0, 0.93, 0.85)),
                                ((-1.8, 1.6, 1.6), (0, 0, 0.7), 260, 1.2, (0.45, 0.7, 1.0)),
                                ((1.0, 1.8, -0.4), (0, 0, 0.5), 90, 2.0, (1.0, 0.45, 0.6))]:
    L = bl.area_light(loc, tgt, en, size, col); L.parent = CAR
bl.area_light((-6, -6, 10), (0, 0, 0), 900, 6.0, (0.5, 0.6, 1.0))        # moonlight on the track

# ---------------- motion ----------------
def car_x(t):
    """car position along the track per shot (cuts at B0, C0, G0, H0); H loops into frame 0"""
    if t < B0: return 0.35 + 0.35 * t + 0.06 * t * t                       # already tipping into the plunge, speeding up
    if t < C0: return -11.0 + 0.55 * (t - B0)                               # flat run-in
    if t < D0: return -1.3 + 0.18 * (t - C0) + 0.2 * max(0, t - FALLW + 0.3) ** 2   # crawl over the top, then fall
    if t < G0: return 1.75 + 0.4 * (t - D0)                                  # in the drop (inside shots)
    if t < H0: return 6.4 + 0.8 * (t - G0)                                   # valley
    return car_x(t - DUR)                                                   # loop: back to the crest


def lift(t):
    """organs float (0 = resting on the body, 1 = floating high)"""
    if t < B0: return 0.6 + 0.4 * ease(prog(t, 0, 1.6)) - 0.15 * ease(prog(t, 4.2, 1.2))
    if t < C0: return 0.0
    if t < D0: return 0.95 * ease(prog(t, FALLW - 0.1, 1.6))
    if t < E0: return 0.35 + 0.08 * math.sin(t * 4.0)
    if t < F0: return 0.2 + 1.0 * ease(prog(t, LAGW - 0.1, 1.6))
    if t < G0: return 1.2 + 0.05 * math.sin(t * 3.0)
    if t < H0:
        u = prog(t, CATCHW - 0.25, 0.35)
        return 1.2 * (1 - ease(u)) - 0.12 * math.sin(math.pi * clamp((t - CATCHW + 0.1) / 0.5)) * (u >= 1)
    return lift(t - DUR) if t - DUR > -1 else 0.0


def lag(t):
    return 0.35 * lift(t) * (1 if t < G0 else 0.6)


def sway(t):
    a = 0.5 if D0 <= t < E0 else 0.18
    return Vector((0.01 * math.sin(t * 2.6), 0.03 * a * math.sin(t * 3.4 + 1), 0.0))


def car_pose(t):
    x = car_x(t); return tpos(x), pitch(x)


def torso_world(t):
    p, th = car_pose(t)
    return p + Matrix.Rotation(th, 3, "Y") @ Vector((-0.1, 0, 0.75))


def cam_pose(t):
    """returns (target, location, lens) in world coords"""
    p, th = car_pose(t); R = Matrix.Rotation(th, 3, "Y")
    tor = torso_world(t)
    def local(v): return p + R @ Vector(v)
    if t < B0 or t >= H0:                                                    # A: hook, front 3/4 at torso height; swings wide on "physics"
        tt = t if t < B0 else t - DUR
        u = ease(prog(tt, P[2]["t0"] - 0.2, 2.0))
        push = 1.0 - 0.1 * clamp((tt + 1) / 4.0)
        lo = vlerp(Vector((1.0, -2.2, 0.38)) * push, Vector((2.6, -4.6, 1.3)), u)
        tg = vlerp((0.32, 0.0, -0.24), (0.9, 0.0, -1.0), u)
        return tor + Vector(tg), tor + lo, 28
    if t < C0:                                                               # B: side view on the flat
        u = ease(prog(t, B0, C0 - B0))
        return tor + Vector((0.05, 0, -0.12)), tor + Vector((0.7 - 0.6 * u, -3.3 + 1.2 * u, 0.4 - 0.1 * u)), 30
    if t < D0:                                                               # C: side view over the top (horizon shows the tilt)
        u = ease(prog(t, C0, FALLW + 0.3 - C0)); u2 = prog(t, FALLW + 0.3, D0 - FALLW - 0.3)
        tgt = tor + Vector((0.6 * (1 - u) + 0.25 * u, 0, -0.7 * (1 - u) - 0.25 * u))
        return tgt, tgt + Vector((0.9 - 0.4 * u - 0.2 * u2, -6.2 + 2.8 * u + 0.4 * u2, 0.1 + 0.35 * u)), 30
    if t < E0:                                                               # D: outside-to-inside push into the torso
        u = ease(prog(t, D0 + 0.1, E0 - D0 - 0.1))
        return local((-0.04, 0.0, 0.76)), local(vlerp((1.1, -2.2, 0.85), (0.12, -1.3, 0.8), u)), 30 + 4 * u
    if t < F0:                                                               # E: inside, the organs float up (signature)
        u = prog(t, E0, F0 - E0)
        return local((-0.04, 0.0, 0.74 + 0.07 * ease(prog(t, LAGW, 1.5)))), local(vlerp((0.14, -1.3, 0.74), (0.0, -1.18, 0.84), u)), 34
    if t < G0:                                                               # F: nerves, then tilt up to the inner ear
        u = ease(prog(t, EARW - 0.45, 0.7))
        tgt = vlerp((-0.04, 0.0, 0.82), (-0.1, -0.08, 1.42), u)
        loc = vlerp((0.0, -1.18, 0.86), (-0.05, -0.75, 1.48), u)
        return local(tgt), local(loc), 36 + 4 * u
    u = ease(prog(t, G0, H0 - G0))                                           # G: valley, organs land, pull back
    return local((-0.02, 0, 0.75)), local(vlerp((0.5, -1.3, 0.85), (1.3, -2.3, 1.0), u)), 30


FOC = bpy.data.objects.new("focus", None); link(FOC)
cam = bl.camera((0, -5, 0), (0, 0, 0), lens=32, dof_obj=FOC, fstop=2.8)
cam.data.clip_start = 0.02


def apply(t):
    p, th = car_pose(t)
    CAR.location = p; CAR.rotation_euler = (0, th, 0)
    shake = 0.004 * math.sin(t * 37) + 0.003 * math.sin(t * 23 + 1)
    RID.rotation_euler = (shake, 0, 0)
    L = lift(t)
    amp = 0.2 if E0 <= t < G0 else 0.11
    ORG.location = Vector((-lag(t) * 0.05, 0, amp * L)) + sway(t)
    ORG.rotation_euler = (0.06 * math.sin(t * 2.2) * (0.3 + L), -0.12 * L, 0)
    bpy.context.view_layer.update()
    inv = RID.matrix_world.inverted()
    for o, (a, b) in zip(STRANDS, ANCH):
        bw = ORG.matrix_world @ (b + Vector((0, 0, 0)))
        bl_ = inv @ bw
        mid = a.lerp(bl_, 0.5) + Vector((0, 0, -0.03 * (1 - min(1, L))))
        set_tube(o, [a, mid, bl_])
    # nerves glow on "Nerves" (and the strands with them), inner ear pulses on "inner ear"
    gn = ease(prog(t, NERVEW - 0.1, 0.4)) * (1 - ease(prog(t, G0 + 0.4, 0.8))) if F0 <= t < H0 else 0.0
    pulse = 0.5 + 0.5 * math.sin(t * 14)
    NERVE_S.default_value = 0.25 + 9.0 * gn * (0.6 + 0.4 * pulse)
    NERVE_C.default_value = (1.0, 0.85 - 0.55 * gn, 0.5 - 0.35 * gn, 1)
    STRAND_S.default_value = 0.5 + 5.0 * gn * (0.6 + 0.4 * pulse)
    STRAND_C.default_value = (1.0, 0.85 - 0.5 * gn, 0.6 - 0.4 * gn, 1)
    ge = ease(prog(t, EARW - 0.05, 0.35)) * (1 - ease(prog(t, G0 + 0.2, 0.6))) if F0 <= t < H0 else 0.0
    EAR_S.default_value = 0.3 + 18.0 * ge * (0.6 + 0.4 * math.sin(t * 16))
    HARN_E.default_value = 3.0 * math.exp(-((t - STRAPW - 0.35) / 0.55) ** 2) if D0 <= t < E0 else 0.0
    STOM_EDGE.default_value = 2.2 + 1.5 * min(1, L)
    BULB_S.default_value = 9.0
    tgt, loc, lens = cam_pose(t)
    drift = Vector((0.012 * math.sin(t * 0.9), 0.0, 0.01 * math.sin(t * 1.1 + 1)))
    cam.location = loc + drift; bl.look_at(cam, tgt + drift * 0.5); cam.data.lens = lens
    FOC.location = tgt
    dist = (loc - tgt).length
    cam.data.dof.aperture_fstop = 2.0 + 1.6 * max(0.0, dist - 0.8)


TRACK_PTS = {"torso": lambda: RID.matrix_world @ Vector((0.0, 0, 0.66)),
             "stomach": lambda: stom.matrix_world @ Vector((0.05, 0.03, 0.69)),
             "guts": lambda: ORG.matrix_world @ Vector((0.08, 0, 0.47)),
             "gutsbot": lambda: ORG.matrix_world @ Vector((0.08, 0, 0.4)),
             "belly_rest": lambda: RID.matrix_world @ Vector((0.08, 0, 0.36)),
             "spine": lambda: RID.matrix_world @ Vector((-0.17, 0, 0.66)),
             "seat": lambda: CAR.matrix_world @ Vector((-0.05, 0, 0.36)),
             "seatbot": lambda: CAR.matrix_world @ Vector((-0.05, 0, 0.1)),
             "head": lambda: RID.matrix_world @ Vector((0.02, 0, 1.22)),
             "ear": lambda: RID.matrix_world @ Vector((0.0, -0.075, 1.2)),
             "harness": lambda: CAR.matrix_world @ Vector((0.05, -0.15, 1.04)),
             "lapbar": lambda: CAR.matrix_world @ Vector((0.36, -0.3, 0.52)),
             "car": lambda: CAR.matrix_world @ Vector((0.2, 0, 0.3)),
             "nose": lambda: CAR.matrix_world @ Vector((1.0, 0, 0.3))}


def track_all():
    out = {}
    for i in FRAMES:
        t = i / 30; sc.frame_set(i); apply(t); bpy.context.view_layer.update()
        d = {}
        for k, fn in TRACK_PTS.items():
            q = world_to_camera_view(sc, cam, fn()); d[k] = [round(q.x * 1080, 1), round((1 - q.y) * 1920, 1), round(q.z, 3)]
        d["lift"] = round(lift(t), 3)
        out[i] = d
    json.dump(out, open(os.path.join(HERE, "shot", "track.json"), "w"))


os.makedirs(os.path.join(HERE, "shot"), exist_ok=True)
if os.environ.get("BL_TEST"):
    for s_ in os.environ["BL_TEST"].split(","):
        i = int(s_); sc.frame_set(i); apply(i / 30)
        sc.render.filepath = os.path.join(HERE, "shot", f"test_{i:04d}.png"); bpy.ops.render.render(write_still=True)
        print("[bl] test frame", i, flush=True)
else:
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
