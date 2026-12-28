"""D32 Blender hero scene — why microwaves leave cold spots.
One set: the inside of a microwave oven seen through its open front (black door frame), light-grey enamel cavity, a tan
waveguide cover on the right wall, a warm lamp in the ceiling, a glass turntable on a roller ring, a white plate with a mound
of mac-and-cheese style food (noise bump, a few herb flakes so the spin reads).
The food's material carries a HEAT MAP driven from world coordinates: field F = sin^2(pi x / S) * sin^2(pi y / S), S = 0.6
units = 6 cm (1 unit = 10 cm), i.e. a fixed checkerboard of hot spots in the oven, so when the plate spins the food slides
through the fixed hot spots. Knobs per frame: HEAT (thermal view emission), FROST (icy cold patches), EVEN (stirred = uniform).
A grid of glowing hot-spot blobs (emissive spheres) floats in the cavity at food height; their glow is a knob too (BLOB).
A simple spoon stirs on line 7.
Frame i -> t = i/30, timed from timings.json. Writes shot/NNNN.png + shot/track.json.
Run: BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py | bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, time, random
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

# phrase map: 0 your microwave heats food | 1 only in spots. | 2 it's not random. | 3 the waves make hot and cold patches. |
# 4 inside, they bounce off the metal walls, | 5 back and forth. | 6 where they stack up, food gets hot. | 7 where they cancel,
# it stays cold. | 8 the hot spots sit about six centimeters apart, | 9 like a checkerboard. | 10 that's why the plate spins: |
# 11 it drags food through the hot spots. | 12 still cold? stir it halfway, | 13 then let it stand a few minutes. |
# 14 cold middle or lava edges: which do you get? | 15 tell me in the comments.
B0 = p0(1) - 0.05; C0 = kw(1) - 0.06; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = p0(5) - 0.06
H0 = p0(6) - 0.08; I0 = p0(7) - 0.06; J0 = p0(8) - 0.08; K0 = p0(9) - 0.06; L0 = p0(10) - 0.08; M0 = p0(11) - 0.06
N0 = p0(12) - 0.08; O0 = p0(13) - 0.06; P0 = p0(14) - 0.08
SPOTSW = kw(1); SPINW = kw(10); STIRW = kw(12); CTA0 = p0(15) + 0.05
FRAMES = list(range(int(DUR * 30) + 1))
HEATSPLIT = bool(os.environ.get("BL_HEATSPLIT"))
OUTD = os.environ.get("BL_OUTDIR", "shot")
if os.environ.get("BL_FRAMES"):
    _fr = []
    for part in os.environ["BL_FRAMES"].split(","):
        a_, b_ = part.split("-"); _fr += list(range(int(a_), int(b_) + 1))
    RFRAMES = _fr
else: RFRAMES = FRAMES
S = 0.6                                                  # hot-spot spacing (6 cm)
FZ = 0.5                                                 # food top height


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def prog(t, t0, d): return clamp((t - t0) / d)
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def bump(t, c, w): return math.exp(-((t - c) / w) ** 2)


sc = bl.reset()
sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4
sc.cycles.diffuse_bounces = 2; sc.cycles.transparent_max_bounces = 6
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.009, 1)


def link(o):
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    return o


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m, em.inputs["Strength"]


def smooth_all(o):
    for p in o.data.polygons: p.use_smooth = True
    return o


# ---------------- materials ----------------
enamel_m = bl.mat_basic("enamel", (0.5, 0.48, 0.44), rough=0.3, coat=0.4)
bl.mat_noise_bump(enamel_m, scale=300.0, strength=0.05)
ceil_m = bl.mat_basic("ceil", (0.62, 0.63, 0.64), rough=0.25, metal=0.7)
mica_m = bl.mat_basic("mica", (0.66, 0.52, 0.34), rough=0.45, coat=0.2)
bl.mat_noise_bump(mica_m, scale=90.0, strength=0.15)
frame_m = bl.mat_basic("doorframe", (0.025, 0.027, 0.03), rough=0.3, coat=0.5)
glass_m = bl.mat_basic("turnglass", (0.75, 0.85, 0.88), rough=0.05, coat=1.0, spec=0.8)
glass_m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.55
roller_m = bl.mat_basic("roller", (0.12, 0.12, 0.13), rough=0.5)
plate_m = bl.mat_basic("plate", (0.93, 0.93, 0.92), rough=0.12, coat=1.0)
rim_m = bl.mat_basic("rim", (0.14, 0.3, 0.62), rough=0.15, coat=1.0)
herb_m = bl.mat_basic("herb", (0.08, 0.28, 0.06), rough=0.6)
spoon_m = bl.mat_basic("spoon", (0.85, 0.86, 0.88), rough=0.12, metal=1.0)
blob_m = bpy.data.materials.new("blob"); blob_m.use_nodes = True; _n = blob_m.node_tree; _n.nodes.clear()
_o = _n.nodes.new("ShaderNodeOutputMaterial"); _e = _n.nodes.new("ShaderNodeEmission"); _tr = _n.nodes.new("ShaderNodeBsdfTransparent")
_mx = _n.nodes.new("ShaderNodeMixShader"); _lw = _n.nodes.new("ShaderNodeLayerWeight"); _pw = _n.nodes.new("ShaderNodeMath")
_pw.operation = "POWER"; _pw.inputs[1].default_value = 2.5; _iv = _n.nodes.new("ShaderNodeMath"); _iv.operation = "SUBTRACT"; _iv.inputs[0].default_value = 1.0
_lw.inputs["Blend"].default_value = 0.5
_n.links.new(_lw.outputs["Facing"], _iv.inputs[1]); _n.links.new(_iv.outputs[0], _pw.inputs[0]); _n.links.new(_pw.outputs[0], _mx.inputs[0])
_e.inputs["Color"].default_value = (1.0, 0.12, 0.01, 1); BLOB_S = _e.inputs["Strength"]; BLOB_S.default_value = 0.0
_n.links.new(_tr.outputs[0], _mx.inputs[1]); _n.links.new(_e.outputs[0], _mx.inputs[2]); _n.links.new(_mx.outputs[0], _o.inputs["Surface"])
try: blob_m.surface_render_method = "BLENDED"
except Exception: pass
lamp_m, LAMP_S = emit_mat("lamp", (1.0, 0.82, 0.5), 6.0)

# --- food with the heat map ---
food_m = bpy.data.materials.new("food"); food_m.use_nodes = True; nt = food_m.node_tree
B = nt.nodes["Principled BSDF"]
B.inputs["Roughness"].default_value = 0.35; B.inputs["Coat Weight"].default_value = 0.35
B.inputs["Subsurface Weight"].default_value = 0.15; B.inputs["Subsurface Radius"].default_value = (1.0, 0.7, 0.3)
B.inputs["Subsurface Scale"].default_value = 0.05
N = nt.nodes.new; L = nt.links.new


def val(v):
    n = N("ShaderNodeValue"); n.outputs[0].default_value = v; return n


def math_(op, a, b=None, clampit=False):
    n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = clampit
    for k, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[k].default_value = x
        else: L(x, n.inputs[k])
    return n.outputs[0]


geo = N("ShaderNodeNewGeometry"); sep = N("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], sep.inputs[0])
X, Y = sep.outputs[0], sep.outputs[1]
sx = math_("SINE", math_("MULTIPLY", X, math.pi / S)); sy = math_("SINE", math_("MULTIPLY", Y, math.pi / S))
Fd = math_("MULTIPLY", math_("MULTIPLY", sx, sx), math_("MULTIPLY", sy, sy))            # 0..1 hot-spot field
Fd = math_("POWER", Fd, 0.7)
EVEN_V = val(0.0); HEAT_V = val(0.0); FROST_V = val(0.0)
h = N("ShaderNodeMix"); h.data_type = "FLOAT"; L(EVEN_V.outputs[0], h.inputs["Factor"]); L(Fd, h.inputs[2]); h.inputs[3].default_value = 0.78
H_ = h.outputs[0]
# base food colour (noise speckle), frost mix
nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 55.0; nz.inputs["Detail"].default_value = 8
crb = N("ShaderNodeValToRGB"); L(nz.outputs["Fac"], crb.inputs[0])
crb.color_ramp.elements[0].position = 0.35; crb.color_ramp.elements[0].color = (0.62, 0.3, 0.03, 1)
crb.color_ramp.elements[1].position = 0.7; crb.color_ramp.elements[1].color = (0.95, 0.6, 0.08, 1)
cold = math_("SUBTRACT", 1.0, math_("MULTIPLY", math_("SUBTRACT", H_, 0.02), 12.0), clampit=True)   # 1 where h < ~0.06
frost = math_("MULTIPLY", cold, FROST_V.outputs[0], clampit=True)
vor = N("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 160.0
fmix = N("ShaderNodeMix"); fmix.data_type = "RGBA"; L(frost, fmix.inputs["Factor"]); L(crb.outputs[0], fmix.inputs[6])
fmix.inputs[7].default_value = (0.62, 0.8, 1.0, 1)
dmix = N("ShaderNodeMix"); dmix.data_type = "RGBA"; L(fmix.outputs[2], dmix.inputs[6]); dmix.inputs[7].default_value = (0.02, 0.02, 0.03, 1)
L(math_("MULTIPLY", HEAT_V.outputs[0], 0.45, clampit=True), dmix.inputs["Factor"])
L(dmix.outputs[2], B.inputs["Base Color"])
rmix = math_("ADD", 0.35, math_("MULTIPLY", frost, -0.27)); L(rmix, B.inputs["Roughness"])
# bump: food noise + crystal voronoi on frost
bmp = N("ShaderNodeBump"); bmp.inputs["Distance"].default_value = 0.02
bh = math_("ADD", nz.outputs["Fac"], math_("MULTIPLY", vor.outputs["Distance"], math_("MULTIPLY", frost, 1.4)))
L(bh, bmp.inputs["Height"]); bmp.inputs["Strength"].default_value = 0.45; L(bmp.outputs["Normal"], B.inputs["Normal"])
# thermal emission: blue (cold) -> magenta -> orange -> yellow (hot)
crh = N("ShaderNodeValToRGB"); L(H_, crh.inputs[0]); el = crh.color_ramp.elements
el[0].position = 0.0; el[0].color = (0.02, 0.18, 1.0, 1); el[1].position = 1.0; el[1].color = (1.0, 0.85, 0.15, 1)
e2 = el.new(0.4); e2.color = (0.75, 0.05, 0.6, 1); e3 = el.new(0.7); e3.color = (1.0, 0.25, 0.02, 1)
L(crh.outputs[0], B.inputs["Emission Color"])
L(math_("MULTIPLY", HEAT_V.outputs[0], math_("ADD", 0.25, math_("MULTIPLY", H_, 1.1))), B.inputs["Emission Strength"])
HEAT_IN = HEAT_V.outputs[0]; FROST_IN = FROST_V.outputs[0]; EVEN_IN = EVEN_V.outputs[0]

# ---------------- the oven ----------------
CW, CD, CH = 3.0, 2.6, 2.1                                       # cavity: 30 x 26 x 21 cm
def slab(name, loc, dims, m, bev=0.01):
    o = bl.box(name, loc, dims, bev); bl.assign(o, m); return o


slab("floor", (0, 0, -0.03), (CW + 0.1, CD + 0.1, 0.06), enamel_m)
slab("back", (0, CD / 2 + 0.03, CH / 2), (CW + 0.1, 0.06, CH + 0.1), enamel_m)
slab("left", (-CW / 2 - 0.03, 0, CH / 2), (0.06, CD + 0.1, CH + 0.1), enamel_m)
slab("right", (CW / 2 + 0.03, 0, CH / 2), (0.06, CD + 0.1, CH + 0.1), enamel_m)
CEIL = slab("ceil", (0, 0, CH + 0.03), (CW + 0.1, CD + 0.1, 0.06), ceil_m)
MICA = slab("mica", (CW / 2 - 0.005, 0.25, 1.45), (0.02, 0.8, 0.62), mica_m, 0.02)
LAMP = slab("lamp", (-0.9, 0.7, CH - 0.004), (0.36, 0.22, 0.02), lamp_m, 0.01)
# door frame (thick black bezel around the front opening)
FY = -CD / 2 - 0.05
slab("fr_t", (0, FY, CH + 0.35), (CW + 1.6, 0.12, 0.7), frame_m, 0.04)
slab("fr_b", (0, FY, -0.35), (CW + 1.6, 0.12, 0.7), frame_m, 0.04)
slab("fr_l", (-CW / 2 - 0.4, FY, CH / 2), (0.8, 0.12, CH + 1.4), frame_m, 0.04)
slab("fr_r", (CW / 2 + 0.4, FY, CH / 2), (0.8, 0.12, CH + 1.4), frame_m, 0.04)
# turntable: roller ring + glass tray, plate + food (all parented to TURN, which spins)
bpy.ops.mesh.primitive_torus_add(major_radius=0.75, minor_radius=0.035, location=(0, 0, 0.06)); ring = bpy.context.object
bl.assign(ring, roller_m); smooth_all(ring)
for k in range(6):
    a = 2 * math.pi * k / 6
    w_ = bl.cylinder(f"wheel{k}", (0.75 * math.cos(a), 0.75 * math.sin(a), 0.07), 0.07, 0.05, rot=(math.pi / 2, 0, a + math.pi / 2), verts=24)
    bl.assign(w_, roller_m)
TURN = link(bpy.data.objects.new("turn", None)); TURN.location = (0, 0, 0)
tray = bl.cylinder("tray", (0, 0, 0.13), 1.3, 0.04, verts=96); bl.assign(tray, glass_m); tray.parent = TURN
bv = tray.modifiers.new("bev", "BEVEL"); bv.width = 0.015; bv.segments = 3
# plate: lathe profile
def lathe(name, prof, m, segs=96):
    me = bpy.data.meshes.new(name); verts = []; faces = []
    n = len(prof)
    for s in range(segs):
        a = 2 * math.pi * s / segs
        for (r, z) in prof: verts.append((r * math.cos(a), r * math.sin(a), z))
    for s in range(segs):
        s2 = (s + 1) % segs
        for k in range(n - 1): faces.append((s * n + k, s * n + k + 1, s2 * n + k + 1, s2 * n + k))
    me.from_pydata(verts, [], faces); me.update(); o = link(bpy.data.objects.new(name, me)); bl.assign(o, m); smooth_all(o)
    return o


PLATE = lathe("plate", [(0.001, 0.16), (0.55, 0.16), (0.78, 0.18), (1.02, 0.26), (1.08, 0.27), (1.1, 0.25), (1.0, 0.2),
                        (0.6, 0.15), (0.5, 0.15), (0.001, 0.15)][::-1], plate_m)
PLATE.parent = TURN
RIM = lathe("rim", [(1.0, 0.262), (1.05, 0.272)], rim_m); RIM.parent = TURN
# food mound: lathe + noise displacement
prof = []
for k in range(25):
    u = k / 24; r = 0.86 * (1 - u ** 2.2) + 0.001
    z = 0.17 + (FZ - 0.17) * (math.sin(u * math.pi / 2) ** 0.55)
    prof.append((r, z))
FOOD = lathe("food", prof, food_m, segs=128)
sub = FOOD.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
tex = bpy.data.textures.new("lump", "CLOUDS"); tex.noise_scale = 0.12; tex.noise_depth = 2
dsp = FOOD.modifiers.new("disp", "DISPLACE"); dsp.texture = tex; dsp.strength = 0.08; dsp.mid_level = 0.5
FOOD.parent = TURN
rh = random.Random(4)
for k in range(26):
    r_ = 0.7 * math.sqrt(rh.random()); a_ = rh.uniform(0, 2 * math.pi)
    zz = 0.17 + (FZ - 0.17) * (math.sin((1 - min(1, r_ / 0.86)) ** 0.5 * math.pi / 2) ** 0.55) + 0.02
    hb = bl.box(f"herb{k}", (r_ * math.cos(a_), r_ * math.sin(a_), zz), (0.05, 0.025, 0.008), 0.003, rot=(0, 0, rh.uniform(0, 3)))
    bl.assign(hb, herb_m); hb.parent = TURN
# hot-spot blobs at the field maxima, at food height
BLOBS = []; CORES = []
core_m, CORE_S = emit_mat("blobcore", (1.0, 0.72, 0.3), 0.0)
for ix in range(-2, 3):
    for iy in range(-2, 2):
        x_ = (ix + 0.5) * S if ix < 2 else None
        if x_ is None or abs(x_) > CW / 2 - 0.15: continue
        y_ = (iy + 0.5) * S
        if abs(y_) > CD / 2 - 0.15: continue
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.12, location=(x_, y_, FZ + 0.14)); o = bpy.context.object
        smooth_all(o); bl.assign(o, blob_m); BLOBS.append((o, Vector((x_, y_, FZ + 0.14))))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.045, location=(x_, y_, FZ + 0.14)); oc = bpy.context.object
        smooth_all(oc); bl.assign(oc, core_m); CORES.append(oc)
# spoon (line 7)
SPOON = link(bpy.data.objects.new("spoon", None))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(0, 0, 0)); sb_ = bpy.context.object; sb_.scale = (1.0, 0.7, 0.25)
smooth_all(sb_); bl.assign(sb_, spoon_m); sb_.parent = SPOON
h_ = bl.cylinder("handle", (0, 0, 0.75), 0.03, 1.5, verts=24); bl.assign(h_, spoon_m); h_.parent = SPOON
h_.rotation_euler = (0, 0, 0)
SPOON.hide_render = True
for ch in (sb_, h_): ch.hide_render = True

# ---------------- lights + camera ----------------
bl.area_light((-0.9, 0.7, CH - 0.05), (0, 0, 0.3), 150, 0.5, (1.0, 0.8, 0.5))        # the oven lamp
bl.area_light((0.6, -3.5, 2.6), (0, 0, 0.4), 150, 2.5, (1.0, 0.93, 0.85))               # soft front key
bl.area_light((1.2, 1.1, 1.6), (0, 0, 0.4), 140, 1.0, (1.0, 0.7, 0.45))                 # warm back rim
bl.area_light((-1.3, -0.6, 1.0), (0, 0, 0.4), 50, 1.0, (0.6, 0.75, 1.0))                # cool fill
for L_ in [o for o in bpy.data.objects if o.type == "LIGHT"]:
    try: L_.visible_camera = False; L_.visible_transmission = False; L_.visible_glossy = False
    except Exception: pass
FOODC = Vector((0, 0, FZ))
cam = bl.camera((0, -6.2, 1.6), (0, 0, 0.5), lens=40); cam.data.dof.use_dof = True
sc.camera = cam
HOTP = Vector((0.3, -0.3, FZ - 0.02))          # a hot spot on the food's near side (field max at 0.3 + 0.6n)
COLDP = Vector((0.0, -0.6, FZ - 0.06))         # a cold node (x = 0) on the near slope
CENTP = Vector((0.0, 0.0, FZ))


def cam_pose(t):
    """(location, target, lens, fstop)"""
    if t < B0:                                   # A: through the open front: food spinning, frosty patches, slow push
        u = ease(prog(t, 0, B0))
        return vlerp((0.0, -4.6, 1.65), (0.0, -4.1, 1.5), u), FOODC + Vector((0, 0, -0.08)), 40, 7.0
    if t < C0:                                   # B: thermal reveal, high 3/4, blobs over the food
        u = ease(prog(t, B0, C0 - B0))
        return vlerp((-1.6, -4.4, 2.9), (-1.4, -4.0, 2.75), u), FOODC + Vector((0, 0, 0.15)), 36, 9.0
    if t < D0:                                   # C: close on the food: frost next to a glowing hot spot
        u = ease(prog(t, C0, D0 - C0))
        return vlerp(HOTP + Vector((-0.6, -1.7, 0.75)), HOTP + Vector((-0.5, -1.5, 0.65)), u), HOTP.lerp(COLDP, 0.5), 45, 4.0
    if t < E0:                                   # D: not random: high angle over the heat map
        u = ease(prog(t, D0, E0 - D0))
        return vlerp((0.06, -0.4, 4.5), (0.05, -0.32, 4.25), u), FOODC + Vector((0, 0.08, 0)), 34, 9.0
    if t < F0:                                   # E: the hot-spot grid in the air, low across the food
        u = ease(prog(t, E0, F0 - E0))
        return vlerp((1.3, -3.6, 1.1), (1.0, -3.3, 1.15), u), FOODC + Vector((-0.2, 0.2, 0.25)), 32, 16.0
    if t < G0:                                   # F: wide: the whole cavity, metal walls (2D waves bounce)
        u = ease(prog(t, F0, G0 - F0))
        return vlerp((0.0, -5.3, 1.1), (0.0, -5.0, 1.05), u), Vector((0, 0, 0.9)), 30, 12.0
    if t < H0:                                   # G: side angle from the left, waves back and forth
        u = ease(prog(t, G0, H0 - G0))
        return vlerp((-1.0, -5.0, 1.3), (-0.6, -4.8, 1.3), u), Vector((0.2, 0.2, 0.9)), 28, 10.0
    if t < I0:                                   # H: close on a hot spot: food glowing
        u = ease(prog(t, H0, I0 - H0))
        return vlerp(HOTP + Vector((0.25, -1.5, 0.55)), HOTP + Vector((0.2, -1.3, 0.48)), u), HOTP, 45, 3.5
    if t < J0:                                   # I: close on a cold node: frost
        u = ease(prog(t, I0, J0 - I0))
        return vlerp(COLDP + Vector((-0.3, -1.4, 0.6)), COLDP + Vector((-0.25, -1.2, 0.52)), u), COLDP, 45, 3.5
    if t < K0:                                   # J: top-down: six centimetres apart
        u = ease(prog(t, J0, K0 - J0))
        return vlerp((0.3, -0.35, 3.6), (0.3, -0.3, 3.3), u), Vector((0.3, -0.25, FZ)), 40, 10.0
    if t < L0:                                   # K: top-down wider: the checkerboard
        u = ease(prog(t, K0, L0 - K0))
        return vlerp((0.0, -0.05, 4.6), (0.0, -0.05, 4.9), u), Vector((0, 0, FZ)), 34, 12.0
    if t < M0:                                   # L: 3/4: the plate starts to spin
        u = ease(prog(t, L0, M0 - L0))
        return vlerp((1.5, -4.2, 2.4), (1.3, -3.9, 2.3), u), FOODC + Vector((0, 0, -0.1)), 36, 9.0
    if t < N0:                                   # M: signature: low, the food slides through the glowing hot spots
        u = ease(prog(t, M0, N0 - M0))
        return vlerp((-1.3, -3.1, 1.05), (-0.8, -2.9, 1.0), u), FOODC + Vector((0.1, 0.1, 0.05)), 30, 18.0
    if t < O0:                                   # N: stir it halfway
        u = ease(prog(t, N0, O0 - N0))
        return vlerp((0.5, -3.3, 2.5), (0.4, -3.0, 2.35), u), FOODC + Vector((0, 0, 0.1)), 40, 7.0
    if t < P0:                                   # O: let it stand: front, even and steaming
        u = ease(prog(t, O0, P0 - O0))
        return vlerp((0.0, -4.9, 1.65), (0.0, -4.5, 1.6), u), FOODC, 40, 7.0
    u = ease(prog(t, P0, DUR - P0))              # P: hero again (CTA)
    return vlerp((0.0, -4.7, 1.65), (0.0, -4.3, 1.55), u), FOODC + Vector((0, 0, -0.08)), 40, 7.0


def spin_angle(t):
    """turntable angle (radians). Spins in the hook, stops for lines 2-5 (pattern reads), spins again from 'spins'."""
    w = 0.9                                          # rad/s (a real turntable ~ 0.6-1 rad/s)
    tau = 0.3; a = w * min(t, D0)
    if t > D0: a += w * tau * (1 - math.exp(-(t - D0) / tau))                     # eases to a stop
    if t > L0: a += w * 1.3 * ((t - L0) - tau * (1 - math.exp(-(t - L0) / tau)))  # spins up again
    return a


def knobs(t):
    """(HEAT, FROST, EVEN, BLOB)"""
    heat = 0.0; frost = 1.0; even = 0.0; blob = 0.0
    if B0 <= t < D0: heat = 2.2 * eout(prog(t, B0, 0.25)); blob = 5.0 * eout(prog(t, B0 + 0.1, 0.3))
    if C0 <= t < D0: blob = 0.0; heat = 0.8
    if D0 <= t < F0: heat = 2.0; blob = 0.0 if t < E0 else 5.0 * eout(prog(t, E0, 0.3))
    if F0 <= t < H0: heat = 0.5; blob = 0.0
    if H0 <= t < J0: heat = 1.6; blob = 0.0
    if J0 <= t < L0: heat = 2.2; blob = 0.0
    if L0 <= t < N0: heat = 1.8; blob = 0.0 if t < M0 else 5.0 * eout(prog(t, M0, 0.3))
    if N0 <= t < P0:
        even = ease(prog(t, STIRW - 0.1, 1.4)); frost = 1 - ease(prog(t, STIRW - 0.1, 1.0))
        heat = 1.6 * (1 - ease(prog(t, O0, 0.8)))
    if t >= P0: heat = 0.0; frost = 1.0
    if HEATSPLIT and t < B0: heat = 2.2; blob = 0.0
    if heat > 1.0 and not (N0 <= t): frost = 0.0
    return heat, frost, even, blob


def apply(t):
    loc, tgt, lens, fs = cam_pose(t)
    cam.location = Vector(loc); bl.look_at(cam, Vector(tgt)); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length; cam.data.dof.aperture_fstop = fs
    TURN.rotation_euler = (0, 0, spin_angle(t))
    top = (D0 <= t < E0) or (J0 <= t < L0)
    CEIL.hide_render = top; LAMP.hide_render = top
    heat, frost, even, blob = knobs(t)
    HEAT_IN.default_value = heat; FROST_IN.default_value = frost; EVEN_IN.default_value = even
    BLOB_S.default_value = blob * 0.55 * (1 + 0.15 * math.sin(t * 9))
    CORE_S.default_value = blob * 4.0 * (1 + 0.2 * math.sin(t * 9))
    for oc in CORES: oc.hide_render = blob <= 0.01
    for k, (o, base) in enumerate(BLOBS):
        o.hide_render = blob <= 0.01
        s_ = 1 + 0.1 * math.sin(t * 7 + k)
        o.scale = (s_, s_, s_)
    on = N0 <= t < O0
    SPOON.hide_render = not on
    for ch in SPOON.children: ch.hide_render = not on
    if on:
        u = prog(t, STIRW - 0.25, O0 - STIRW + 0.25); a = 2 * math.pi * 1.6 * ease(u)
        SPOON.location = (0.3 * math.cos(a), 0.3 * math.sin(a) - 0.05, FZ + 0.03 + 0.25 * (1 - ease(prog(t, N0, 0.4))))
        SPOON.rotation_euler = (math.radians(-40), math.radians(10), a)


TRACK_PTS = {"food": lambda: CENTP.copy(), "hot": lambda: HOTP.copy(), "cold": lambda: COLDP.copy(),
             "hot2": lambda: HOTP + Vector((S, 0, 0)), "hotL": lambda: Vector((-0.3, -0.3, FZ - 0.02)),
             "wallL": lambda: Vector((-CW / 2, -0.4, 1.3)), "wallR": lambda: Vector((CW / 2, -0.4, 1.3)),
             "mica": lambda: Vector((CW / 2, 0.25, 1.45)), "edge": lambda: Vector((0.8, -0.2, 0.3)),
             "blob": lambda: BLOBS[len(BLOBS) // 2][1].copy(), "spoon": lambda: SPOON.location.copy(),
             "plate_r": lambda: Vector((1.1, 0, 0.27)), "plate_l": lambda: Vector((-1.1, 0, 0.27)),
             "plate_f": lambda: Vector((0, -1.1, 0.27)), "plate_b": lambda: Vector((0, 1.1, 0.27)),
             "ceil": lambda: Vector((0, -0.4, CH)), "floor": lambda: Vector((0, -0.4, 0.2))}


def track_all():
    out = {}
    for i in FRAMES:
        t = i / 30; apply(t); bpy.context.view_layer.update(); d = {}
        for k, fn in TRACK_PTS.items():
            q = world_to_camera_view(sc, cam, fn()); d[k] = [round(q.x * 1080, 1), round((1 - q.y) * 1920, 1), round(q.z, 2)]
        out[i] = d
    json.dump(out, open(os.path.join(HERE, "shot", "track.json"), "w"))


def render(i, path):
    sc.frame_set(i); apply(i / 30); sc.render.filepath = path; bpy.ops.render.render(write_still=True)


os.makedirs(os.path.join(HERE, "shot"), exist_ok=True)
if os.environ.get("BL_TEST"):
    od = os.environ.get("BL_OUT", os.path.join(HERE, "shot"))
    for s_ in os.environ["BL_TEST"].split(","):
        i = int(s_); render(i, os.path.join(od, f"test_{i:04d}.png")); print("[bl] test frame", s_, flush=True)
else:
    if not HEATSPLIT: track_all(); print("[bl] track.json written", flush=True)
    if os.environ.get("BL_TRACK_ONLY"): sys.exit()
    os.makedirs(os.path.join(HERE, OUTD), exist_ok=True)
    coarse = RFRAMES[::4]; cs = set(coarse)
    order = coarse + [i for i in RFRAMES if i not in cs]
    t0 = time.time(); done = 0
    for i in order:
        f = os.path.join(HERE, OUTD, f"{i:04d}.png")
        if os.path.exists(f) and os.path.getsize(f) > 0: continue
        render(i, f); done += 1
        print(f"[bl] frame {i} ({done} done)  {(time.time() - t0) / done:.1f} s/frame", flush=True)
    open(os.path.join(HERE, OUTD, "DONE"), "w").write(str(len(RFRAMES)))
