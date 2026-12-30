"""D34 Blender hero scene — why ice cubes are cloudy in the middle.
Three sets in one file (only one is visible per shot):
  MAIN (origin): dark glossy counter with a few water drops; a big ray-traced ice cube (bevelled, faint surface ripples) with a
        milky white core full of tiny bubbles, turning slowly; macro of the core; light beams for line 7; a crystal-clear cube
        next to it for the CTA.
  GLASS (x = +40): a glass tumbler of tap water; tiny glowing air specks drift in the water (dissolved air).
  CUT  (x = -40): a giant cube cut in half (we look at the cut face): an ice shell grows inward from the walls while the
        liquid core shrinks; the air specks in the liquid are pushed into the middle, then freeze in place as white bubbles.
Frame i -> t = i/30, timed from timings.json. Writes shot/NNNN.png + shot/track.json.
Run: BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py | bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy, bmesh
from mathutils import Vector, Matrix, Euler, noise
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]

# phrase map: 0 the cloudy bit in your ice cube | 1 is trapped air. | 2 it's not bad water. | 3 it's air with nowhere to go. |
# 4 tap water is full of tiny bits | 5 of dissolved air. | 6 your freezer chills the cube | 7 from the outside in. |
# 8 the growing ice pushes the air away, | 9 into the middle. | 10 the middle freezes last, | 11 trapping the air as tiny bubbles. |
# 12 those bubbles scatter the light, | 13 so the core looks white. | 14 clear or cloudy: which ice is in your freezer? |
# 15 tell me in the comments.
B0 = wt(0, 3) - 0.05; C0 = p0(1) - 0.06; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = p0(5) - 0.06
H0 = p0(6) - 0.08; I0 = p0(7) - 0.06; J0 = p0(8) - 0.08; K0 = p0(9) - 0.06; L0 = p0(10) - 0.08; M0 = p0(11) - 0.06
N0 = p0(12) - 0.08; O0 = p0(13) - 0.06; P0 = p0(14) - 0.08
CUTS = (0.0, B0, C0, D0, E0, F0, G0, H0, I0, J0, K0, L0, M0, N0, O0, P0)
SETOF = ["main", "main", "main", "glass", "cut", "glass", "glass", "cut", "cut", "cut", "cut", "cut", "cut", "main", "main", "main"]
FREEZE0 = H0 + 0.3                     # the ice starts growing
FREEZE1 = p1(10) + 0.1                 # the middle is frozen ("last")
BUBW = kw(11)                          # specks -> bubbles
LIGHTW = wt(12, 3)                     # "scatter"
FRAMES = list(range(int(DUR * 30) + 1))
OUTD = os.environ.get("BL_OUTDIR", "shot")
if os.environ.get("BL_FRAMES"):
    _fr = []
    for part in os.environ["BL_FRAMES"].split(","):
        a_, b_ = part.split("-"); _fr += list(range(int(a_), int(b_) + 1))
    RFRAMES = _fr
else: RFRAMES = FRAMES


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u * u * u
def prog(t, t0, d): return clamp((t - t0) / d)
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def lerp_(a, b, u): return a + (b - a) * u
def seg(t): return max(k for k, c in enumerate(CUTS) if c <= t + 1e-6)


sc = bl.reset()
sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 8
sc.cycles.diffuse_bounces = 2; sc.cycles.transparent_max_bounces = 8; sc.cycles.volume_bounces = 1
try: sc.cycles.volume_step_rate = 2.0
except Exception: pass
try: sc.cycles.caustics_refractive = False; sc.cycles.caustics_reflective = False
except Exception: pass
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.006, 0.01, 1)
SETS = {"main": [], "glass": [], "cut": []}
_seen = set(o.name for o in bpy.data.objects)


def collect(name):
    global _seen
    new = [o for o in bpy.data.objects if o.name not in _seen]
    SETS[name] += new; _seen = set(o.name for o in bpy.data.objects)


def link(o):
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    return o


def nodes_of(m):
    nt = m.node_tree; return nt, nt.nodes.new, nt.links.new


def math_(N, L, op, a, b=None, clampit=False):
    n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = clampit
    for k, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[k].default_value = x
        else: L(x, n.inputs[k])
    return n.outputs[0]


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m, em.inputs["Strength"]


def smooth_all(o):
    for p in o.data.polygons: p.use_smooth = True
    return o


def ico(name, r, m, sub=2, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = bpy.context.object; o.name = name
    smooth_all(o); bl.assign(o, m); return o


def rbox(name, loc, dims, bevel, m, seg_=4):
    o = bl.box(name, loc, dims, bevel)
    if bevel > 0: o.modifiers["bevel"].segments = seg_
    bl.assign(o, m)
    if bevel > 0: smooth_all(o)
    return o


def lathe(name, prof, m, segs=96):
    me = bpy.data.meshes.new(name); verts = []; faces = []; n = len(prof)
    for s in range(segs):
        a = 2 * math.pi * s / segs
        for (r, z) in prof: verts.append((r * math.cos(a), r * math.sin(a), z))
    for s in range(segs):
        s2 = (s + 1) % segs
        for k in range(n - 1): faces.append((s * n + k, s * n + k + 1, s2 * n + k + 1, s2 * n + k))
    me.from_pydata(verts, [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.003)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
    o = link(bpy.data.objects.new(name, me)); bl.assign(o, m); smooth_all(o)
    return o


# ======================= materials =======================
counter_m = bl.mat_basic("counter", (0.018, 0.02, 0.026), rough=0.12, coat=0.6)
bl.mat_noise_bump(counter_m, scale=30.0, strength=0.05)


def ice_mat(name, tint=(0.9, 0.97, 1.0), rough=0.02, bump=0.06):
    m = bl.mat_glass(name, tint, rough); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["IOR"].default_value = 1.31
    nt, N, L = nodes_of(m)
    tx = N("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = 3.5; tx.inputs["Detail"].default_value = 3
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.05
    L(tx.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    return m


ice_m = ice_mat("ice")
clear_m = ice_mat("clearice", (0.93, 0.98, 1.0), 0.0, 0.03)
# the milky core: white, rough, partly see-through, glowing a touch when lit by the rim
core_m = bpy.data.materials.new("core"); core_m.use_nodes = True
_b = core_m.node_tree.nodes["Principled BSDF"]
_b.inputs["Base Color"].default_value = (0.96, 0.98, 1.0, 1); _b.inputs["Roughness"].default_value = 0.55
_b.inputs["Transmission Weight"].default_value = 0.35; _b.inputs["Subsurface Weight"].default_value = 0.6
_b.inputs["Subsurface Radius"].default_value = (1.0, 1.0, 1.0); _b.inputs["Subsurface Scale"].default_value = 0.15
_b.inputs["Emission Color"].default_value = (0.85, 0.93, 1.0, 1); CORE_E = _b.inputs["Emission Strength"]; CORE_E.default_value = 0.12
_nt, N, L = nodes_of(core_m)
_tx = N("ShaderNodeTexNoise"); _tx.inputs["Scale"].default_value = 9.0; _tx.inputs["Detail"].default_value = 6
_cr = N("ShaderNodeValToRGB"); L(_tx.outputs["Fac"], _cr.inputs[0])
_cr.color_ramp.elements[0].position = 0.35; _cr.color_ramp.elements[0].color = (1, 1, 1, 1)
_cr.color_ramp.elements[1].position = 0.7; _cr.color_ramp.elements[1].color = (0.25, 0.25, 0.25, 1)
_mx = N("ShaderNodeMath"); _mx.operation = "MULTIPLY"; _mx.inputs[1].default_value = 0.6
L(_cr.outputs[0], _mx.inputs[0]); L(_mx.outputs[0], _b.inputs["Transmission Weight"])
bub_m = bpy.data.materials.new("bubble"); bub_m.use_nodes = True
_bb = bub_m.node_tree.nodes["Principled BSDF"]
_bb.inputs["Base Color"].default_value = (1, 1, 1, 1); _bb.inputs["Roughness"].default_value = 0.1
_bb.inputs["Coat Weight"].default_value = 1.0; _bb.inputs["Emission Color"].default_value = (0.9, 0.96, 1.0, 1)
BUB_E = _bb.inputs["Emission Strength"]; BUB_E.default_value = 0.8
water_m = bpy.data.materials.new("water"); water_m.use_nodes = True
_wb = water_m.node_tree.nodes["Principled BSDF"]
_wb.inputs["Base Color"].default_value = (0.86, 0.95, 1.0, 1); _wb.inputs["Transmission Weight"].default_value = 1.0
_wb.inputs["Roughness"].default_value = 0.0; _wb.inputs["IOR"].default_value = 1.33
glass_m = bl.mat_glass("tumbler", (0.95, 0.98, 1.0), 0.0); glass_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.5
air_m, AIR_S = emit_mat("airspeck", (0.55, 0.88, 1.0), 6.0)
beam_m, BEAM_S = emit_mat("beam", (1.0, 0.97, 0.88), 8.0)
cold_m, COLD_S = emit_mat("coldwall", (0.35, 0.75, 1.0), 0.0)
# frosty growing ice (cut set): bluish translucent, a bit rough so it reads different from the liquid
frost_m = bpy.data.materials.new("frost"); frost_m.use_nodes = True
_fb = frost_m.node_tree.nodes["Principled BSDF"]
_fb.inputs["Base Color"].default_value = (0.42, 0.62, 0.85, 1); _fb.inputs["Transmission Weight"].default_value = 0.7
_fb.inputs["Roughness"].default_value = 0.3; _fb.inputs["IOR"].default_value = 1.31
_fb.inputs["Emission Color"].default_value = (0.5, 0.8, 1.0, 1); _fb.inputs["Emission Strength"].default_value = 0.07
_fb.inputs["Coat Weight"].default_value = 1.0; _fb.inputs["Coat Roughness"].default_value = 0.03
_nt, N, L = nodes_of(frost_m)
_tx = N("ShaderNodeTexNoise"); _tx.inputs["Scale"].default_value = 14.0; _tx.inputs["Detail"].default_value = 8
_vo = N("ShaderNodeTexVoronoi"); _vo.feature = "DISTANCE_TO_EDGE"; _vo.inputs["Scale"].default_value = 5.0
_vr = N("ShaderNodeMath"); _vr.operation = "ADD"; L(_tx.outputs["Fac"], _vr.inputs[0]); L(_vo.outputs["Distance"], _vr.inputs[1])
_bp = N("ShaderNodeBump"); _bp.inputs["Strength"].default_value = 0.35; L(_vr.outputs[0], _bp.inputs["Height"]); L(_bp.outputs[0], _fb.inputs["Normal"])
liquid_m = bpy.data.materials.new("liquid"); liquid_m.use_nodes = True
_lb = liquid_m.node_tree.nodes["Principled BSDF"]
_lb.inputs["Base Color"].default_value = (0.05, 0.22, 0.6, 1); _lb.inputs["Transmission Weight"].default_value = 0.3
_lb.inputs["Roughness"].default_value = 0.03; _lb.inputs["IOR"].default_value = 1.33
_lb.inputs["Emission Color"].default_value = (0.05, 0.25, 0.75, 1); _lb.inputs["Emission Strength"].default_value = 0.6
_lb.inputs["Coat Weight"].default_value = 1.0; _lb.inputs["Coat Roughness"].default_value = 0.02
_nt, N, L = nodes_of(liquid_m)
_lw = N("ShaderNodeTexWave"); _lw.inputs["Scale"].default_value = 2.5; _lw.inputs["Distortion"].default_value = 5.0; _lw.wave_type = "RINGS"
_lbp = N("ShaderNodeBump"); _lbp.inputs["Strength"].default_value = 0.12; L(_lw.outputs["Fac"], _lbp.inputs["Height"]); L(_lbp.outputs[0], _lb.inputs["Normal"])
_lmx = N("ShaderNodeMix"); _lmx.data_type = "RGBA"; L(_lw.outputs["Fac"], _lmx.inputs["Factor"])
_lmx.inputs[6].default_value = (0.03, 0.16, 0.5, 1); _lmx.inputs[7].default_value = (0.07, 0.3, 0.75, 1); L(_lmx.outputs[2], _lb.inputs["Base Color"])

def backdrop(x0, name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.9, 2.6, 1.0); mp.inputs["Location"].default_value = (0, -0.25, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], gr.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(gr.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (0.003, 0.004, 0.008, 1); cr.color_ramp.elements[1].position = 0.75
    cr.color_ramp.elements[1].color = (0.05, 0.09, 0.19, 1)
    nt.links.new(cr.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x0, 7.0, 2.0), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object
    o.scale = (24, 14, 1); bl.assign(o, m); return o


# ======================= MAIN set =======================
BACK1 = backdrop(0, "back1")
COUNTER = rbox("counter", (0, 1.0, -0.1), (30, 20, 0.2), 0.0, counter_m)
CS = 1.0                                           # cube edge
CUBE = rbox("cube", (0, 0, 0), (CS, CS, CS), 0.12, ice_m, 6)
CUBE.modifiers.new("sub", "SUBSURF").levels = 1; CUBE.modifiers["sub"].render_levels = 1
CUBEC = Vector((0, 0, CS / 2))
# the core: a soft milky VOLUME cloud (densest in the middle, wispy at the edge) + tiny bubbles
vol_m = bpy.data.materials.new("corevol"); vol_m.use_nodes = True
_nt, N, L = nodes_of(vol_m); _nt.nodes.remove(_nt.nodes["Principled BSDF"])
_out = _nt.nodes["Material Output"]; _pv = N("ShaderNodeVolumePrincipled")
_pv.inputs["Color"].default_value = (0.95, 0.98, 1.0, 1); _pv.inputs["Anisotropy"].default_value = 0.3
_tc = N("ShaderNodeTexCoord"); _vs = N("ShaderNodeVectorMath"); _vs.operation = "MULTIPLY"; _dn = N("ShaderNodeTexNoise"); _dn.inputs["Scale"].default_value = 2.5; _dn.inputs["Detail"].default_value = 3
L(_tc.outputs["Object"], _dn.inputs["Vector"])
_dv = N("ShaderNodeVectorMath"); _dv.operation = "MULTIPLY_ADD"; _dv.inputs[1].default_value = (0.5, 0.5, 0.5); _dv.inputs[2].default_value = (-0.25, -0.25, -0.25)
L(_dn.outputs["Color"], _dv.inputs[0])
_da = N("ShaderNodeVectorMath"); _da.operation = "ADD"; L(_tc.outputs["Object"], _da.inputs[0]); L(_dv.outputs[0], _da.inputs[1])
_vs.inputs[1].default_value = (1.3, 1.3, 1.15); L(_da.outputs[0], _vs.inputs[0])
_ln = N("ShaderNodeVectorMath"); _ln.operation = "LENGTH"; L(_vs.outputs[0], _ln.inputs[0])
_fall = math_(N, L, "POWER", math_(N, L, "SUBTRACT", 1.0, _ln.outputs["Value"], clampit=True), 1.6)
_nz = N("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 6.0; _nz.inputs["Detail"].default_value = 6; _nz.inputs["Roughness"].default_value = 0.6
L(_tc.outputs["Object"], _nz.inputs["Vector"])
_nzc = math_(N, L, "MULTIPLY", math_(N, L, "SUBTRACT", _nz.outputs["Fac"], 0.3, clampit=True), 2.2)
_dens = math_(N, L, "MULTIPLY", math_(N, L, "MULTIPLY", math_(N, L, "POWER", _fall, 0.7), _nzc), 1.0)
CORE_D = N("ShaderNodeValue"); CORE_D.outputs[0].default_value = 200.0
_dd = math_(N, L, "MULTIPLY", _dens, CORE_D.outputs[0]); L(_dd, _pv.inputs["Density"])
_pv.inputs["Emission Color"].default_value = (0.93, 0.97, 1.0, 1); CORE_EM = N("ShaderNodeValue"); CORE_EM.outputs[0].default_value = 0.05
L(math_(N, L, "MULTIPLY", _dd, CORE_EM.outputs[0]), _pv.inputs["Emission Strength"])
L(_pv.outputs[0], _out.inputs["Volume"])
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=32, ring_count=16, location=(0, 0, 0)); CORE = bpy.context.object; CORE.name = "core"
CORE.scale = (0.36, 0.36, 0.42); bl.assign(CORE, vol_m)
STREAKS = []
rg = random.Random(3)
MBUBS = []
for k in range(110):
    while True:
        p = Vector((rg.uniform(-1, 1), rg.uniform(-1, 1), rg.uniform(-1, 1)))
        if p.length < 1: break
    q = Vector((p.x * 0.3, p.y * 0.3, p.z * 0.36))
    b = ico(f"mb{k}", rg.uniform(0.006, 0.018) * (1.3 - 0.6 * p.length), bub_m, 2, tuple(q)); MBUBS.append(b)
CORE_PARTS = [CORE] + STREAKS + MBUBS
CUBE_ROOT = link(bpy.data.objects.new("cube_root", None)); CUBE_ROOT.location = CUBEC
CUBE.parent = CUBE_ROOT; CUBE.location = (0, 0, 0)
for o in CORE_PARTS: o.parent = CUBE_ROOT
# water drops on the counter (melt)
for k, (x_, y_, r_) in enumerate(((-0.95, -0.5, 0.06), (0.9, -0.75, 0.04), (0.75, 0.55, 0.05), (-0.6, 0.9, 0.035), (1.25, -0.2, 0.03))):
    o = ico(f"drop{k}", 1.0, water_m, 3, (x_, y_, 0.0)); o.scale = (r_, r_, r_ * 0.45)
# a crystal-clear cube for the CTA (hidden before)
CLEAR = rbox("clearcube", (0, 0, 0), (CS, CS, CS), 0.12, clear_m, 6)
CLEAR.modifiers.new("sub", "SUBSURF").levels = 1; CLEAR.modifiers["sub"].render_levels = 1
CLEAR_ROOT = link(bpy.data.objects.new("clear_root", None)); CLEAR_ROOT.location = (0, 0, CS / 2); CLEAR.parent = CLEAR_ROOT; CLEAR.location = (0, 0, 0)
# light beams (line 7): one beam through the clear edge (goes straight), one into the core (scatters every way)
BEAMS = []


def beam(name, r=0.012):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=1.0, depth=1.0); o = bpy.context.object; o.name = name
    smooth_all(o); bl.assign(o, beam_m); o.scale = (r, r, 1e-3); return o


BEAM_IN1 = beam("beam_in1"); BEAM_OUT1 = beam("beam_out1"); BEAM_IN2 = beam("beam_in2")
SCAT = [beam(f"scat{k}", 0.014) for k in range(10)]
rs = random.Random(11)
SCATD = []
for k in range(10):
    a_ = 2 * math.pi * k / 10 + rs.uniform(-0.2, 0.2); d = Vector((math.cos(a_), rs.uniform(-0.5, -0.1), math.sin(a_))).normalized(); SCATD.append((d, rs.uniform(0.45, 0.7)))


def set_beam(o, a, b, u, r):
    a = Vector(a); b = Vector(b); e = a.lerp(b, clamp(u))
    d = e - a
    if d.length < 1e-4 or u <= 0: o.hide_render = True; return
    o.hide_render = False; o.location = (a + e) / 2; o.scale = (r, r, d.length / 2)
    o.rotation_euler = d.normalized().to_track_quat("Z", "Y").to_euler()


bl.area_light((2.6, -3.0, 3.4), (0, 0, 0.4), 380, 2.5, (1.0, 0.95, 0.88))           # warm soft key, front right
bl.area_light((-2.4, 2.8, 1.6), (0, 0, 0.5), 700, 1.0, (0.5, 0.75, 1.0))            # strong cool rim back left (ice glow)
bl.area_light((2.4, 2.6, 1.2), (0, 0, 0.5), 420, 0.8, (0.7, 0.85, 1.0))             # second rim back right
bl.area_light((0, 3.5, 0.6), (0, 0, 0.5), 260, 3.0, (0.35, 0.55, 1.0))              # backlight through the cube
bl.area_light((-2.5, -3.0, 0.8), (0, 0, 0.3), 40, 3.0, (0.7, 0.8, 1.0))             # fill
collect("main")

# ======================= GLASS set (x = +40) =======================
GO = Vector((40, 0, 0))
BACK2 = backdrop(40, "back2")
COUNTER2 = rbox("counter2", (40, 1.0, -0.1), (30, 20, 0.2), 0.0, counter_m)
def boolean(o, cutter, op="DIFFERENCE"):
    m = o.modifiers.new("b", "BOOLEAN"); m.object = cutter; m.operation = op; m.solver = "EXACT"
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="b"); return o


TUMB = bl.cylinder("tumbler", (40, 0, 0.68), 0.5, 1.36, verts=96); bl.assign(TUMB, glass_m)
_inn = bl.cylinder("tin", (40, 0, 0.68 + 0.1), 0.46, 1.36, verts=96); boolean(TUMB, _inn); bpy.data.objects.remove(_inn)
_bv = TUMB.modifiers.new("bev", "BEVEL"); _bv.width = 0.012; _bv.segments = 3; _bv.limit_method = "ANGLE"
smooth_all(TUMB); TUMB.data.shade_auto_smooth() if hasattr(TUMB.data, "shade_auto_smooth") else None
WATER = bl.cylinder("waterin", (40, 0, 0.1 + 0.45), 0.4605, 0.9, verts=96); bl.assign(WATER, water_m); smooth_all(WATER)
# dissolved air specks drifting in the water
rg = random.Random(7)
GSPECK = []
for k in range(90):
    a_ = rg.uniform(0, 2 * math.pi); r_ = 0.4 * math.sqrt(rg.random()); z_ = rg.uniform(0.17, 0.95)
    o = ico(f"gs{k}", rg.uniform(0.0025, 0.005), air_m, 1, (0, 0, 0)); GSPECK.append((o, a_, r_, z_, rg.uniform(0.5, 1.5), rg.random()))
bl.area_light((40 + 2.0, -2.0, 4.6), (40, 0, 0.7), 300, 1.2, (0.95, 0.97, 1.0))
bl.area_light((40 - 2.4, 2.8, 1.8), (40, 0, 0.8), 650, 1.0, (0.5, 0.75, 1.0))
bl.area_light((40, 3.6, 0.9), (40, 0, 0.8), 380, 3.0, (0.35, 0.55, 1.0))
bl.area_light((40 + 2.4, 2.6, 1.4), (40, 0, 0.8), 260, 0.8, (0.7, 0.85, 1.0))
collect("glass")

# ======================= CUT set (x = -40): half a giant cube, cut face to the camera (-y) =======================
CO = Vector((-40, 0, 1.25))
BACK3 = backdrop(-40, "back3")
COUNTER3 = rbox("counter3", (-40, 1.0, -0.1), (30, 20, 0.2), 0.0, counter_m)
HS = 1.1                                           # half edge of the cut cube
DEP = 1.1                                          # depth behind the cut face (y from 0 to +DEP)
# liquid core (box) + ice shell made of 5 slabs (left, right, top, bottom, back); cut face at y = CO.y
LIQ = rbox("liquid", (0, 0, 0), (1, 1, 1), 0.0, liquid_m)
SLABS = {k: rbox(f"slab_{k}", (0, 0, 0), (1, 1, 1), 0.0, frost_m) for k in ("L", "R", "T", "B", "K")}
# outer thin clear skin (shows the cube outline from the start)
SKIN = {k: rbox(f"skin_{k}", (0, 0, 0), (1, 1, 1), 0.0, ice_m) for k in ("L", "R", "T", "B", "K")}
# cold walls: thin glowing blue planes on the outside (the freezer cold) for line 4
COLDW = {k: rbox(f"cold_{k}", (0, 0, 0), (1, 1, 1), 0.0, cold_m) for k in ("L", "R", "T", "B")}
front_m, FRONT_S = emit_mat("front", (0.45, 0.85, 1.0), 5.0)
FRONT = {k: rbox(f"front_{k}", (0, 0, 0), (1, 1, 1), 0.0, front_m) for k in ("L", "R", "T", "B")}
# air specks inside the liquid (on the cut face side, slightly behind it so they read)
rg = random.Random(21)
CSPECK = []
for k in range(120):
    p = Vector((rg.uniform(-0.95, 0.95), rg.uniform(-0.012, 0.004), rg.uniform(-0.95, 0.95)))
    o = ico(f"cs{k}", rg.uniform(0.016, 0.03), air_m, 2, (0, 0, 0)); CSPECK.append((o, p, rg.random(), rg.uniform(0.6, 1.4)))
bl.area_light((-40 + 3.2, -2.6, 4.2), tuple(CO), 260, 1.6, (1.0, 0.95, 0.9))
bl.area_light((-40 - 2.8, 2.4, 2.6), tuple(CO), 600, 1.2, (0.5, 0.75, 1.0))
bl.area_light((-40 + 2.8, 2.4, 2.6), tuple(CO), 400, 1.0, (0.7, 0.85, 1.0))
bl.area_light((-40, -4.0, 0.8), tuple(CO), 25, 4.0, (0.7, 0.8, 1.0))
collect("cut")


def place_box(o, x0, x1, y0, y1, z0, z1):
    if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4: o.hide_render = True; return
    o.location = (CO.x + (x0 + x1) / 2, CO.y + (y0 + y1) / 2, CO.z + (z0 + z1) / 2)
    o.scale = (x1 - x0, y1 - y0, z1 - z0)


def freeze_amount(t, s_):
    if s_ == 4: return 1.0                          # "nowhere to go": the finished cube
    if s_ in (7,): return 0.04 * prog(t, FREEZE0, 1.0)
    # line 4 "outside in": a visible shell grows; line 5 "pushes the air into the middle": most of the shrink;
    # line 6 "the middle is the last to freeze": the last bit closes
    k1 = p1(7); k2 = p1(9) + 0.1
    if t < k1: return 0.04 + 0.24 * ease(prog(t, I0, k1 - I0))
    if t < k2: return 0.28 + 0.52 * ease(prog(t, k1, k2 - k1))
    return 0.80 + 0.18 * ease(prog(t, k2, FREEZE1 - k2))


for _o in bpy.data.objects:
    if _o.type == "LIGHT": _o.visible_transmission = False
# ======================= camera =======================
cam = bl.camera((0, -6, 2), (0, 0, 0.4), lens=40); cam.data.dof.use_dof = True; sc.camera = cam


def cam_pose(t):
    s_ = seg(t); c0 = CUTS[s_]; c1 = CUTS[s_ + 1] if s_ + 1 < len(CUTS) else DUR
    u = ease(prog(t, c0, c1 - c0)); C = CUBEC
    if s_ == 0:   # A: hero, low 3/4, slow push + orbit (already moving at 0.0)
        a = math.radians(-18 + 10 * u); r = 3.9 - 0.35 * u
        return (C + Vector((r * math.sin(a), -r * math.cos(a), 0.55 - 0.1 * u)), C + Vector((0, 0, -0.02)), 50, 8.0)
    if s_ == 1:   # B: close on the core through the front face
        a = math.radians(24 - 10 * u); r = 2.85 - 0.25 * u
        return (C + Vector((r * math.sin(a), -r * math.cos(a), 0.75)), C + Vector((0, 0, -0.04)), 50, 16.0)
    if s_ == 2:   # C: macro into the core, bubbles glinting
        return (C + Vector((-0.35 + 0.15 * u, -1.75 + 0.2 * u, 0.55 - 0.1 * u)), C + Vector((0, -0.05, 0.05)), 55, 18.0)
    if s_ == 13:  # N: side view for the beams
        return (C + Vector((-0.3 + 0.2 * u, -3.1 + 0.2 * u, 0.9)), C + Vector((0, 0, 0.0)), 45, 10.0)
    if s_ == 14:  # O: hero turning, slow pull out
        a = math.radians(14 - 10 * u); r = 2.3 + 0.5 * u
        return (C + Vector((r * math.sin(a), -r * math.cos(a), 0.45)), C, 50, 9.0)
    if s_ == 15:  # P: two cubes side by side
        return (Vector((0, -4.9 - 0.25 * u, 1.3)), Vector((0, 0, 0.45)), 38, 14.0)
    G_ = GO + Vector((0, 0, 0.6))
    if s_ == 3:   # D: glass of tap water, orbit
        a = math.radians(-22 + 14 * u)
        return (G_ + Vector((3.0 * math.sin(a), -3.0 * math.cos(a), 1.35)), G_ + Vector((0, 0, -0.1)), 50, 12.0)
    if s_ == 5:   # F: push in on the water
        return (G_ + Vector((0.2, -2.2 + 0.45 * u, 0.15)), G_ + Vector((0, 0, -0.05)), 55, 7.0)
    if s_ == 6:   # G: macro of the specks
        return (G_ + Vector((0.1, -1.4 + 0.2 * u, 0.05)), G_ + Vector((0, 0, 0.0)), 75, 5.0)
    # CUT set
    if s_ == 4:   # E: finished cube, bubbles stuck inside (nowhere to go)
        return (CO + Vector((1.2 - 0.5 * u, -3.2 + 0.3 * u, 1.3)), CO + Vector((0, 0.1, -0.05)), 50, 12.0)
    if s_ == 7:   # H: the cube of water, cold walls
        return (CO + Vector((2.8 - 0.8 * u, -6.0 + 0.3 * u, 2.8)), CO + Vector((0, 0.35, -0.1)), 42, 14.0)
    if s_ == 8:   # I: outside in
        return (CO + Vector((1.9 - 0.7 * u, -5.8 + 0.3 * u, 2.3)), CO + Vector((0, 0.35, -0.1)), 42, 14.0)
    if s_ == 9:   # J: signature push: air pushed inward
        return (CO + Vector((1.0 - 1.0 * u, -5.4 + 1.2 * u, 1.8 - 0.9 * u)), CO + Vector((0, 0.2, -0.05)), 45, 13.0)
    if s_ == 10:  # K: into the middle (closer)
        return (CO + Vector((0.0 - 0.2 * u, -4.3 + 0.25 * u, 0.9 - 0.15 * u)), CO + Vector((0, 0.2, -0.05)), 45, 13.0)
    if s_ == 11:  # L: middle freezes last (pull back a bit)
        return (CO + Vector((-2.2 + 1.6 * u, -4.6 + 0.8 * u, 1.9 - 0.6 * u)), CO + Vector((0, 0.25, -0.05)), 44, 13.0)
    # M: bubbles
    return (CO + Vector((0.9 - 0.5 * u, -2.4 + 0.35 * u, 0.75 - 0.25 * u)), CO + Vector((0, 0.05, 0)), 55, 10.0)


# ======================= per-frame state =======================
def apply(t):
    s_ = seg(t); st = SETOF[s_]
    for nm, objs in SETS.items():
        for o in objs: o.hide_render = (nm != st)
    loc, tgt, lens, fs = cam_pose(t)
    cam.location = Vector(loc); bl.look_at(cam, Vector(tgt)); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length; cam.data.dof.aperture_fstop = fs
    if st != "glass": sc.cycles.transmission_bounces = 8; sc.cycles.max_bounces = 8
    if st == "main":
        # the cube turns slowly all the time (and a tiny bob, as if just dropped onto the wet counter)
        yaw = 0.42 * t + 0.3; CUBE_ROOT.rotation_euler = (0.0, 0.0, yaw)
        CUBE_ROOT.location = CUBEC; CLEAR.hide_render = True; CLEAR_ROOT.location = (0, 0, CS / 2)
        if s_ == 15:
            CUBE_ROOT.location = CUBEC + Vector((0.64, 0, 0)); CLEAR_ROOT.location = Vector((-0.64, 0, CS / 2))
            CLEAR_ROOT.rotation_euler = (0, 0, -0.42 * t + 0.2); CLEAR.hide_render = False
        CORE_D.outputs[0].default_value = 200.0 if s_ != 14 else 200.0 + 250.0 * ease(prog(t, O0, 0.8))
        CORE_EM.outputs[0].default_value = 0.05 if s_ != 14 else 0.05 + 0.09 * ease(prog(t, O0, 0.8))
        BUB_E.default_value = 0.8 if s_ != 2 else 1.2
        for o in (BEAM_IN1, BEAM_OUT1, BEAM_IN2, *SCAT): o.hide_render = True
        if s_ == 13:
            BEAM_S.default_value = 9.0
            # beam 1 passes the clear top edge and comes out straight; beam 2 hits the core and scatters
            y1 = CUBEC.z + 0.38; a1 = Vector((-2.6, -0.05, y1)); b1 = Vector((-0.5, -0.05, y1)); c1 = Vector((2.6, -0.05, y1))
            u1 = prog(t, N0 + 0.05, 0.45); u2 = prog(t, N0 + 0.45, 0.5)
            set_beam(BEAM_IN1, a1, b1, u1, 0.022); set_beam(BEAM_OUT1, b1, c1, u2, 0.022)
            a2 = Vector((-2.6, -0.05, CUBEC.z - 0.02)); b2 = CUBEC + Vector((-0.2, -0.05, 0))
            v1 = prog(t, N0 + 0.15, 0.5); set_beam(BEAM_IN2, a2, b2, v1, 0.024)
            v2 = prog(t, LIGHTW - 0.1, 0.55)
            for o, (d, ln) in zip(SCAT, SCATD):
                set_beam(o, b2, b2 + d * ln, eout(v2), 0.014)
    elif st == "glass":
        AIR_S.default_value = 14.0; sc.cycles.transmission_bounces = 14; sc.cycles.max_bounces = 14
        for (o, a_, r_, z_, sp, ph) in GSPECK:
            aa = a_ + 0.25 * t * sp; zz = z_ + 0.03 * math.sin(t * 1.3 * sp + ph * 6)
            o.location = GO + Vector((r_ * math.cos(aa), r_ * math.sin(aa), zz))
            on = s_ in (5, 6) or (s_ == 3 and False)
            o.hide_render = not on
            s2 = 1.0 if s_ == 6 else ease(prog(t, F0 + 0.1 + ph * 0.6, 0.4)); o.scale = (max(s2, 1e-3),) * 3
    else:
        fz = freeze_amount(t, s_)
        w = fz * HS                                 # ice thickness grown inward from each wall
        # skin (clear outline, thin)
        sk = 0.03
        place_box(SKIN["L"], -HS, -HS + sk, 0, DEP, -HS, HS); place_box(SKIN["R"], HS - sk, HS, 0, DEP, -HS, HS)
        place_box(SKIN["T"], -HS + sk, HS - sk, 0, DEP, HS - sk, HS); place_box(SKIN["B"], -HS + sk, HS - sk, 0, DEP, -HS, -HS + sk)
        place_box(SKIN["K"], -HS, HS, DEP - sk, DEP, -HS, HS)
        for o in SKIN.values(): o.hide_render = False
        wi = max(w, 0.0005)
        place_box(SLABS["L"], -HS, -HS + wi, 0, DEP, -HS, HS); place_box(SLABS["R"], HS - wi, HS, 0, DEP, -HS, HS)
        place_box(SLABS["T"], -HS + wi, HS - wi, 0, DEP, HS - wi, HS); place_box(SLABS["B"], -HS + wi, HS - wi, 0, DEP, -HS, -HS + wi)
        place_box(SLABS["K"], -HS + wi, HS - wi, DEP - wi, DEP, -HS + wi, HS - wi)
        for o in SLABS.values(): o.hide_render = fz <= 0.001
        li = HS - wi
        LIQ.hide_render = li < 0.01 or s_ == 4
        if not LIQ.hide_render: place_box(LIQ, -li, li, 0.002, DEP - wi, -li, li)
        cg = 0.0
        if s_ == 7: cg = 4.0 * eout(prog(t, H0 + 0.1, 0.4))
        elif s_ == 8: cg = 4.0 * (1 - 0.5 * prog(t, I0 + 0.8, 0.6))
        COLD_S.default_value = cg * (1 + 0.12 * math.sin(t * 9))
        cw = 0.04; off = 0.06
        place_box(COLDW["L"], -HS - off - cw, -HS - off, 0, DEP, -HS, HS); place_box(COLDW["R"], HS + off, HS + off + cw, 0, DEP, -HS, HS)
        place_box(COLDW["T"], -HS, HS, 0, DEP, HS + off, HS + off + cw); place_box(COLDW["B"], -HS, HS, 0, DEP, -HS - off - cw, -HS - off)
        for o in COLDW.values(): o.hide_render = cg <= 0.01
        fw = 0.018; fy0, fy1 = -0.012, 0.0
        show_front = (not LIQ.hide_render) and 0.03 < fz < 0.97 and s_ != 4
        if show_front:
            place_box(FRONT["L"], -li - fw, -li, fy0, fy1, -li - fw, li + fw); place_box(FRONT["R"], li, li + fw, fy0, fy1, -li - fw, li + fw)
            place_box(FRONT["T"], -li, li, fy0, fy1, li, li + fw); place_box(FRONT["B"], -li, li, fy0, fy1, -li - fw, -li)
        for o in FRONT.values(): o.hide_render = not show_front
        FRONT_S.default_value = 6.0 * (1 + 0.2 * math.sin(t * 10))
        AIR_S.default_value = 6.0
        bu = 1.0 if s_ == 4 else (eout(prog(t, BUBW - 0.25, 0.6)) if s_ == 12 else 0.0)
        for k, (o, p, ph, sp) in enumerate(CSPECK):
            # pushed in: squeeze the speck cloud into the liquid that is left (keep a small margin)
            room = max(0.12, li - 0.06) / 0.95
            if s_ == 4: room = 0.22
            dx = p.x * math.sqrt(max(0.0, 1 - p.z * p.z / 2)); dz = p.z * math.sqrt(max(0.0, 1 - p.x * p.x / 2))
            rb = clamp(1.0 - room / 0.95)
            qx = lerp_(p.x, dx, rb) * min(1.0, room); qz = lerp_(p.z, dz, rb) * min(1.0, room)
            q = Vector((qx, p.y, qz))
            jig = 0.02 if bu > 0.5 else 0.035
            if s_ == 4:   # trapped: bubbles bump around but cannot leave
                jig = 0.05
            q += Vector((jig * math.sin(t * 3.1 * sp + ph * 9), 0, jig * math.cos(t * 2.7 * sp + ph * 7)))
            o.location = CO + q
            r = 1.0 + 1.6 * bu * (0.6 + 0.8 * ph)
            o.scale = (r, r, r)
            o.material_slots[0].material = bub_m if bu > 0.5 else air_m
            o.hide_render = (s_ in (4, 12) and k % 2 == 1) and bu > 0.5   # fewer, bigger bubbles once they merge
        BUB_E.default_value = 0.5


TRACK_PTS = {"cube": lambda: CUBE_ROOT.matrix_world.translation.copy(), "core": lambda: CUBE_ROOT.matrix_world.translation.copy(),
             "cubetop": lambda: CUBE_ROOT.matrix_world.translation + Vector((0, 0, 0.55)),
             "clear": lambda: CLEAR_ROOT.matrix_world.translation.copy(), "glass": lambda: GO + Vector((0, 0, 0.6)),
             "gwater": lambda: GO + Vector((0.15, -0.36, 0.8)), "gspeck": lambda: GSPECK[3][0].location.copy(),
             "cut": lambda: CO.copy(), "cutL": lambda: CO + Vector((-HS, 0, 0)), "cutR": lambda: CO + Vector((HS, 0, 0)),
             "cutT": lambda: CO + Vector((0, 0, HS)), "cutB": lambda: CO + Vector((0, 0, -HS)),
             "cutTL": lambda: CO + Vector((-HS, 0, HS)), "cutBR": lambda: CO + Vector((HS, 0, -HS)),
             "iceedge": lambda: CO + Vector((-HS + freeze_amount(CUR_T[0], seg(CUR_T[0])) * HS * 0.5, 0, 0.5)),
             "speck": lambda: CSPECK[0][0].location.copy(), "beam1": lambda: Vector((1.6, -0.05, CUBEC.z + 0.38)),
             "beam2": lambda: CUBEC + Vector((-0.2, -0.05, 0)), "beamsrc": lambda: Vector((-1.6, -0.05, CUBEC.z))}
CUR_T = [0.0]


def track_all():
    out = {}
    for i in FRAMES:
        t = i / 30; CUR_T[0] = t; apply(t); bpy.context.view_layer.update(); d = {}
        for k, fn in TRACK_PTS.items():
            q = world_to_camera_view(sc, cam, fn()); d[k] = [round(q.x * 1080, 1), round((1 - q.y) * 1920, 1), round(q.z, 2)]
        out[i] = d
    json.dump(out, open(os.path.join(HERE, "shot", "track.json"), "w"))


def render(i, path):
    sc.frame_set(i); CUR_T[0] = i / 30; apply(i / 30); bpy.context.view_layer.update(); sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


os.makedirs(os.path.join(HERE, "shot"), exist_ok=True)
if os.environ.get("BL_TEST"):
    od = os.environ.get("BL_OUT", os.path.join(HERE, "shot"))
    for s_ in os.environ["BL_TEST"].split(","):
        i = int(s_); t0_ = time.time(); render(i, os.path.join(od, f"test_{i:04d}.png")); print("[bl] test frame", s_, f"{time.time() - t0_:.1f}s", flush=True)
else:
    track_all(); print("[bl] track.json written", flush=True)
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
