"""D37 Blender hero scene — why ice cracks in your drink.
Sets (only one visible per shot):
  DRINK (origin): a tall glass of amber iced drink with fizz bubbles; an ice cube already falling at 0.0 s, splashes in,
        bobs, then silvery crack sheets shoot through it. A second glass of plain water (x = +3) gets its own cube + cracks.
        A white tray with three wet cubes and melt drops (x = -3) for the "warm it on a tray" tip.
  CUBE (x = +40): a giant ice cube. Whole + frosty for "minus eighteen"; then the cut-away (two back halves, cut face to
        the camera): a warm orange rim creeps in from the outside (shader on box distance), the rim grows while the blue
        frozen core stays the same size, then the two halves snap apart along a glowing white crack face + ice chips.
Frame i -> t = i/30, timed from timings.json. Writes shot/NNNN.png + shot/track.json.
Run: BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py | bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy, bmesh
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]

# phrase map: 0 drop ice in your drink | 1 and it cracks like glass. | 2 it's not the fizz. | 3 it cracks in plain water too. |
# 4 freezer ice sits at about | 5 minus eighteen degrees. | 6 the drink warms the outside first, | 7 so the outside grows. |
# 8 but the inside is still frozen | 9 and stays the same size. | 10 the outside pulls on the inside | 11 until the ice snaps with a crack. |
# 12 want it quieter? | 13 let the ice warm up on a tray first. | 14 does your ice crack too? | 15 tell me in the comments.
CUTS = tuple([0.0] + [p0(i) - 0.06 for i in range(1, 16)])
SETOF = ["drink", "drink", "drink", "drink", "cube", "cube", "cube", "cube", "cube", "cube", "cube", "cube", "drink", "drink", "drink", "drink"]
FRAMES = list(range(int(DUR * 30) + 1))
OUTD = os.environ.get("BL_OUTDIR", "shot")
if os.environ.get("BL_FRAMES"):
    _fr = []
    for part in os.environ["BL_FRAMES"].split(","):
        a_, b_ = part.split("-"); _fr += list(range(int(a_), int(b_) + 1))
    RFRAMES = _fr
else: RFRAMES = FRAMES

T_HIT = 0.34                     # cube 1 hits the drink
CRACK1 = kw(1) - 0.12            # cracks shoot through cube 1 ("cracks")
T_HIT2 = CUTS[3] + 0.32          # cube 2 hits the plain water
CRACK2 = kw(3) - 0.2             # "water"
T_HIT3 = CUTS[14] + 0.34         # tempered cube 3 drops in quietly
WARM0 = wt(6, 2) - 0.1           # "warms": rim starts
GROW0 = kw(7) - 0.35             # "grows"
PULL0 = wt(10, 2)                # "pulls"
SNAP = kw(11) - 0.03             # "snaps"


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def prog(t, t0, d): return clamp((t - t0) / max(1e-6, d))
def lerp_(a, b, u): return a + (b - a) * u
def seg(t): return max(k for k, c in enumerate(CUTS) if c <= t + 1e-6)
def segu(t):
    s_ = seg(t); c0 = CUTS[s_]; c1 = CUTS[s_ + 1] if s_ + 1 < len(CUTS) else DUR
    return s_, prog(t, c0, c1 - c0)


sc = bl.reset()
sc.cycles.adaptive_threshold = 0.04; sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 8
sc.cycles.diffuse_bounces = 2; sc.cycles.transparent_max_bounces = 6
try: sc.cycles.caustics_refractive = False; sc.cycles.caustics_reflective = False
except Exception: pass
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.006, 0.012, 1)
sc.view_settings.view_transform = 'Standard'
try: sc.view_settings.look = 'Medium High Contrast'
except Exception: pass
SETS = {"drink": [], "cube": []}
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


def smooth_all(o):
    for p in o.data.polygons: p.use_smooth = True
    return o


def ico(name, r, m, sub=2, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = bpy.context.object; o.name = name
    smooth_all(o); bl.assign(o, m); return o


def rbox(name, loc, dims, bevel, m, seg_=4, sub=1):
    o = bl.box(name, (0, 0, 0), dims, bevel); o.location = loc      # Blender 5.3: transform_apply(scale) also bakes location
    if bevel > 0: o.modifiers["bevel"].segments = seg_
    bl.assign(o, m)
    if bevel > 0: smooth_all(o)
    if sub: s = o.modifiers.new("sub", "SUBSURF"); s.levels = sub; s.render_levels = sub
    return o


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m, em


def boolean(o, cutter, op="DIFFERENCE"):
    m = o.modifiers.new("b", "BOOLEAN"); m.object = cutter; m.operation = op; m.solver = "EXACT"
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="b"); return o


def backdrop(x0, name, c0, c1, z=2.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.9, 2.6, 1.0); mp.inputs["Location"].default_value = (0, -0.2, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], gr.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(gr.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].position = 0.75; cr.color_ramp.elements[1].color = (*c0, 1)
    nt.links.new(cr.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x0, 9.0, z), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object
    o.scale = (60, 40, 1); bl.assign(o, m); return o


# ======================= materials =======================
counter_m = bl.mat_basic("counter", (0.01, 0.011, 0.015), rough=0.55, coat=0.15)
bl.mat_noise_bump(counter_m, scale=30.0, strength=0.04)


def ice_mat(name, tint=(0.9, 0.97, 1.0), rough=0.03, bump=0.08):
    m = bl.mat_glass(name, tint, rough); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["IOR"].default_value = 1.31
    nt, N, L = nodes_of(m)
    tx = N("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = 3.5; tx.inputs["Detail"].default_value = 4
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.05
    L(tx.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    return m


ice_m = ice_mat("ice")
frosty_m = ice_mat("frosty", (0.88, 0.95, 1.0), 0.12, 0.25)
_fb = frosty_m.node_tree.nodes["Principled BSDF"]
_fb.inputs["Emission Color"].default_value = (0.35, 0.7, 1.0, 1); FROST_E = _fb.inputs["Emission Strength"]; FROST_E.default_value = 0.0
_fb.inputs["Roughness"].default_value = 0.28
_fnt, N, L = nodes_of(frosty_m)
_fv = N("ShaderNodeVolumePrincipled"); _fv.inputs["Color"].default_value = (0.8, 0.9, 1.0, 1); _fv.inputs["Density"].default_value = 0.45
_fv.inputs["Emission Color"].default_value = (0.4, 0.7, 1.0, 1); _fv.inputs["Emission Strength"].default_value = 0.08
L(_fv.outputs[0], _fnt.nodes["Material Output"].inputs["Volume"])
glass_m = bl.mat_glass("tumbler", (0.96, 0.98, 1.0), 0.0); glass_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.5
drink_m = bpy.data.materials.new("drink"); drink_m.use_nodes = True
_db = drink_m.node_tree.nodes["Principled BSDF"]
_db.inputs["Base Color"].default_value = (1.0, 0.62, 0.22, 1); _db.inputs["Transmission Weight"].default_value = 1.0
_db.inputs["Roughness"].default_value = 0.0; _db.inputs["IOR"].default_value = 1.33
_nt, N, L = nodes_of(drink_m)
_dv = N("ShaderNodeVolumePrincipled"); _dv.inputs["Absorption Color"].default_value = (0.95, 0.42, 0.06, 1); _dv.inputs["Density"].default_value = 0.0
_dv.inputs["Emission Color"].default_value = (1.0, 0.42, 0.06, 1); _dv.inputs["Emission Strength"].default_value = 0.3
_da = N("ShaderNodeVolumeAbsorption"); _da.inputs["Color"].default_value = (0.95, 0.45, 0.1, 1); _da.inputs["Density"].default_value = 1.2
_dadd = N("ShaderNodeAddShader"); L(_dv.outputs[0], _dadd.inputs[0]); L(_da.outputs[0], _dadd.inputs[1])
L(_dadd.outputs[0], _nt.nodes["Material Output"].inputs["Volume"])
water_m = bpy.data.materials.new("water"); water_m.use_nodes = True
_wb = water_m.node_tree.nodes["Principled BSDF"]
_wb.inputs["Base Color"].default_value = (0.9, 0.97, 1.0, 1); _wb.inputs["Transmission Weight"].default_value = 1.0
_wb.inputs["Roughness"].default_value = 0.0; _wb.inputs["IOR"].default_value = 1.33
bub_m = bpy.data.materials.new("bubble"); bub_m.use_nodes = True
_bb = bub_m.node_tree.nodes["Principled BSDF"]
_bb.inputs["Base Color"].default_value = (1, 0.97, 0.9, 1); _bb.inputs["Roughness"].default_value = 0.05; _bb.inputs["Coat Weight"].default_value = 1.0
_bb.inputs["Emission Color"].default_value = (1.0, 0.92, 0.75, 1); _bb.inputs["Emission Strength"].default_value = 0.12
_bb.inputs["Transmission Weight"].default_value = 0.6; _bb.inputs["IOR"].default_value = 1.0
# crack sheets: silvery, a touch of glow so they read inside the clear ice
crack_m = bl.mat_basic("crack", (0.92, 0.96, 1.0), rough=0.05, metal=0.85, emit=(0.85, 0.93, 1.0), emit_str=0.0)
CRACK_E = crack_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
tray_m = bl.mat_basic("tray", (0.86, 0.87, 0.9), rough=0.18, coat=1.0)
chip_m = ice_mat("chip", (0.92, 0.97, 1.0), 0.05, 0.02)


def crack_sheet(name, rng, R):
    """a jagged flat sheet (fracture plane) around its own origin, radius ~R"""
    n = 14; verts = [(0, 0, 0)]
    for k in range(n):
        a = 2 * math.pi * k / n; r = R * rng.uniform(0.45, 1.0)
        verts.append((r * math.cos(a), r * math.sin(a), rng.uniform(-0.004, 0.004)))
    faces = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = link(bpy.data.objects.new(name, me)); bl.assign(o, crack_m)
    so = o.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.003
    return o


CS = 0.42                                   # drink cube edge


def make_cube(name, loc, seed, ncr=5):
    root = link(bpy.data.objects.new(name + "_root", None)); root.location = loc
    c = rbox(name, (0, 0, 0), (CS, CS, CS), 0.05, ice_m, 5); c.parent = root
    rng = random.Random(seed); cracks = []
    for k in range(ncr):
        o = crack_sheet(f"{name}_cr{k}", rng, CS * rng.uniform(0.2, 0.33)); o.parent = root
        o.location = (rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05))
        o.rotation_euler = (rng.uniform(0, math.pi), rng.uniform(0, math.pi), rng.uniform(0, math.pi))
        cracks.append((o, k * 0.045 + rng.uniform(0, 0.03)))
    return root, c, cracks


def tumbler(name, x, liquid_m, top):
    g = bl.cylinder(name, (x, 0, 0.7), 0.5, 1.4, verts=128); bl.assign(g, glass_m)
    inn = bl.cylinder(name + "_in", (x, 0, 0.7 + 0.1), 0.465, 1.4, verts=128); boolean(g, inn); bpy.data.objects.remove(inn)
    bv = g.modifiers.new("bev", "BEVEL"); bv.width = 0.01; bv.segments = 3; bv.limit_method = "ANGLE"
    smooth_all(g)
    lq = bl.cylinder(name + "_liq", (x, 0, 0.1 + (top - 0.1) / 2), 0.4655, top - 0.1, verts=128); bl.assign(lq, liquid_m); smooth_all(lq)
    return g, lq


# ======================= DRINK set (origin) =======================
BACKD = backdrop(0, "backd", (0.004, 0.005, 0.01), (0.09, 0.05, 0.03))
COUNTER = rbox("counter", (0, 1.0, -0.1), (40, 30, 0.2), 0.0, counter_m, sub=0)
TOP = 1.02
G1, L1 = tumbler("glass1", 0.0, drink_m, TOP)
C1R, C1, CR1 = make_cube("cube1", (0, 0, 2.0), 5)
C3R, C3, CR3 = make_cube("cube3", (0, 0, 5.0), 13, ncr=0)
G2, L2 = tumbler("glass2", 3.0, water_m, TOP)
C2R, C2, CR2 = make_cube("cube2", (3.0, 0, 2.0), 9)
# fizz bubbles in the drink: (obj, angle, radius, phase, speed)
rb = random.Random(4); FIZZ = []
for k in range(90):
    o = ico(f"fz{k}", rb.uniform(0.006, 0.016), bub_m, 2); FIZZ.append((o, rb.uniform(0, 2 * math.pi), 0.44 * math.sqrt(rb.random()), rb.random(), rb.uniform(0.5, 1.2)))
# splash droplets (drink 1 and water 2)
def drops(name, n, seed, m):
    r_ = random.Random(seed); out = []
    for k in range(n):
        a = r_.uniform(0, 2 * math.pi); v = Vector((math.cos(a) * r_.uniform(0.3, 0.9), math.sin(a) * r_.uniform(0.3, 0.9), r_.uniform(1.6, 2.8)))
        o = ico(f"{name}{k}", r_.uniform(0.012, 0.03), m, 2); out.append((o, v, r_.uniform(0.0, 0.06)))
    return out
SPL1 = drops("sp1_", 26, 1, drink_m); SPL2 = drops("sp2_", 24, 2, water_m)
def ripple(name, x, m):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.02, major_segments=96, minor_segments=12, location=(x, 0, TOP))
    o = bpy.context.object; o.name = name; smooth_all(o); bl.assign(o, m); return o
RIP1 = ripple("rip1", 0.0, drink_m); RIP2 = ripple("rip2", 3.0, water_m)
# tray with three wet cubes (x = -3)
trayice_m = ice_mat("trayice", (0.9, 0.96, 1.0), 0.35, 0.2)
_tb = trayice_m.node_tree.nodes["Principled BSDF"]; TRAY_R = _tb.inputs["Roughness"]
_tnt, N, L = nodes_of(trayice_m)
_tv = N("ShaderNodeVolumePrincipled"); _tv.inputs["Color"].default_value = (0.95, 0.98, 1.0, 1); TRAY_VD = _tv.inputs["Density"]; TRAY_VD.default_value = 3.0
_tv.inputs["Emission Color"].default_value = (0.8, 0.9, 1.0, 1); TRAY_VE = _tv.inputs["Emission Strength"]; TRAY_VE.default_value = 0.25
L(_tv.outputs[0], _tnt.nodes["Material Output"].inputs["Volume"])
TRAY = rbox("tray", (-3.0, 0, 0.03), (1.5, 0.9, 0.06), 0.025, tray_m, 4)
TRAYCUBES = []
for k, (dx, dy, rz) in enumerate(((-0.45, 0.05, 0.2), (0.02, -0.08, -0.15), (0.48, 0.1, 0.4))):
    o = rbox(f"tc{k}", (-3.0 + dx, dy, 0.06 + CS / 2 - 0.01), (CS, CS, CS * 0.98), 0.07, trayice_m, 5); o.rotation_euler = (0, 0, rz); TRAYCUBES.append(o)
TDROPS = []
rd = random.Random(12)
for k in range(16):
    x_ = -3.0 + rd.uniform(-0.68, 0.68); y_ = rd.uniform(-0.38, 0.38); r_ = rd.uniform(0.02, 0.06)
    o = ico(f"td{k}", 1.0, water_m, 3, (x_, y_, 0.062)); o.scale = (r_, r_, r_ * 0.4); TDROPS.append((o, r_, rd.random()))
KEY1 = bl.area_light((2.4, -3.0, 3.6), (0, 0, 0.8), 300, 2.5, (1.0, 0.94, 0.86))      # warm soft key
LG1 = [KEY1, bl.area_light((-2.6, 2.8, 1.8), (0, 0, 0.8), 800, 1.0, (0.5, 0.75, 1.0)),          # cool rim back left
       bl.area_light((2.4, 2.8, 1.4), (0, 0, 0.8), 450, 0.8, (1.0, 0.75, 0.5)),                # warm rim back right
       bl.area_light((0, 4.0, 0.8), (0, 0, 0.8), 300, 3.0, (1.0, 0.6, 0.3))]                   # backlight (lights the glass, not seen through the drink)
LG1[3].visible_glossy = False; LG1[3].visible_transmission = False
LG2 = [bl.area_light((3.0 + 2.4, -3.0, 3.6), (3, 0, 0.8), 300, 2.5, (1.0, 0.96, 0.9)),
       bl.area_light((3.0 - 2.6, 2.8, 1.8), (3, 0, 0.8), 700, 1.0, (0.5, 0.75, 1.0)),
       bl.area_light((3.0, 4.0, 0.8), (3, 0, 0.8), 110, 3.0, (0.4, 0.6, 1.0))]
LTR = [bl.area_light((-3.0 + 2.2, -2.4, 3.0), (-3, 0, 0.2), 380, 2.5, (1.0, 0.95, 0.88)),
       bl.area_light((-3.0 - 2.4, 2.6, 1.6), (-3, 0, 0.2), 600, 1.0, (0.5, 0.75, 1.0))]
LIGHTS_OF = {"g1": LG1, "g2": LG2, "tray": LTR}
GRP2 = [G2, L2, C2, RIP2] + [o for o, _ in CR2] + [o for o, _, _ in SPL2]
GRPT = [TRAY] + TRAYCUBES + [o for o, _, _ in TDROPS]
GRP1 = [G1, L1, C1, C3, RIP1] + [o for o, _ in CR1] + [o for o, _, _ in SPL1] + [f[0] for f in FIZZ]
collect("drink")

# ======================= CUBE set (x = +40) =======================
CO = Vector((40, 0, 1.2)); BS = 2.0          # giant cube edge
BACKC = backdrop(40, "backc", (0.003, 0.004, 0.009), (0.03, 0.06, 0.13))
COUNTERC = rbox("counterc", (40, 1.0, -0.1), (40, 30, 0.2), 0.0, counter_m, sub=0)
WHOLE = rbox("whole", tuple(CO), (BS, BS, BS), 0.18, frosty_m, 5)
CENTER = link(bpy.data.objects.new("cube_center", None)); CENTER.location = CO
# cut-away material: opaque-ish ice with a warm rim band (box distance) and a cold glowing core
cut_m = bpy.data.materials.new("cutice"); cut_m.use_nodes = True
_nt, N, L = nodes_of(cut_m); _b = _nt.nodes["Principled BSDF"]
_b.inputs["Base Color"].default_value = (0.16, 0.3, 0.5, 1); _b.inputs["Roughness"].default_value = 0.18
_b.inputs["Subsurface Weight"].default_value = 0.15; _b.inputs["Subsurface Radius"].default_value = (0.6, 0.8, 1.0)
_b.inputs["Subsurface Scale"].default_value = 0.2; _b.inputs["Coat Weight"].default_value = 1.0; _b.inputs["Coat Roughness"].default_value = 0.03
_b.inputs["Transmission Weight"].default_value = 0.0; _b.inputs["IOR"].default_value = 1.31
_tc = N("ShaderNodeTexCoord"); _tc.object = CENTER
_sep = N("ShaderNodeSeparateXYZ"); L(_tc.outputs["Object"], _sep.inputs[0])
def _m(op, a, b=None, cl=False):
    n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = cl
    for idx, v in ((0, a), (1, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[idx].default_value = v
        else: L(v, n.inputs[idx])
    return n.outputs[0]
_ax = _m("ABSOLUTE", _sep.outputs[0]); _ay = _m("ABSOLUTE", _sep.outputs[1]); _az = _m("ABSOLUTE", _sep.outputs[2])
_d = _m("DIVIDE", _m("MAXIMUM", _m("MAXIMUM", _ax, _az), _ay), BS / 2)             # 0 centre .. 1 outer face
_nz = N("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 3.0; _nz.inputs["Detail"].default_value = 3; L(_tc.outputs["Object"], _nz.inputs["Vector"])
_dn = _m("ADD", _d, _m("MULTIPLY", _m("SUBTRACT", _nz.outputs["Fac"], 0.5), 0.08))
WARMV = N("ShaderNodeValue"); WARMV.outputs[0].default_value = 1.2                   # rim starts where d > WARMV
COREV = N("ShaderNodeValue"); COREV.outputs[0].default_value = 0.55                  # frozen core where d < COREV
_warm = _m("MULTIPLY", _m("SUBTRACT", _dn, WARMV.outputs[0]), 7.0, cl=True)        # 0..1 warm band
_core = _m("MULTIPLY", _m("SUBTRACT", COREV.outputs[0], _dn), 5.0, cl=True)        # 0..1 core
_mix = N("ShaderNodeMix"); _mix.data_type = "RGBA"; L(_warm, _mix.inputs["Factor"])
_mix.inputs[6].default_value = (0.2, 0.55, 1.0, 1); _mix.inputs[7].default_value = (1.0, 0.42, 0.08, 1)
L(_mix.outputs[2], _b.inputs["Emission Color"])
_fr = N("ShaderNodeTexVoronoi"); _fr.feature = "DISTANCE_TO_EDGE"; _fr.inputs["Scale"].default_value = 2.2; L(_tc.outputs["Object"], _fr.inputs["Vector"])
_nz2 = N("ShaderNodeTexNoise"); _nz2.inputs["Scale"].default_value = 18.0; _nz2.inputs["Detail"].default_value = 6; L(_tc.outputs["Object"], _nz2.inputs["Vector"])
_bp = N("ShaderNodeBump"); _bp.inputs["Strength"].default_value = 0.25
L(_m("ADD", _m("MULTIPLY", _fr.outputs["Distance"], 0.6), _nz2.outputs["Fac"]), _bp.inputs["Height"]); L(_bp.outputs[0], _b.inputs["Normal"])
HEATS = N("ShaderNodeValue"); HEATS.outputs[0].default_value = 0.0; CORES = N("ShaderNodeValue"); CORES.outputs[0].default_value = 0.0
_es = _m("ADD", _m("MULTIPLY", _warm, HEATS.outputs[0]), _m("MULTIPLY", _core, CORES.outputs[0]))
L(_es, _b.inputs["Emission Strength"])
# two back halves (cut face at y = CO.y, toward the camera at -y); they snap apart along x = 0
HALVES = []
for sgn in (-1, 1):
    r_ = link(bpy.data.objects.new(f"half_root{sgn}", None)); r_.location = CO
    h = rbox(f"half{sgn}", (0, 0, 0), (BS / 2, BS / 2, BS), 0.04, cut_m, 3, sub=0); h.parent = r_
    h.location = (sgn * BS / 4, BS / 4, 0)
    HALVES.append((r_, h, sgn))
CWROOT = link(bpy.data.objects.new("cw_root", None)); CWROOT.location = CO
CUTWHOLE = rbox("cutwhole", (0, 0, 0), (BS, BS / 2, BS), 0.04, cut_m, 3, sub=0); CUTWHOLE.parent = CWROOT; CUTWHOLE.location = (0, BS / 4, 0)
# crack face glow (a thin emissive sheet on the split plane, seen once the halves part)
snap_m, SNAP_E = emit_mat("snapglow", (0.85, 0.95, 1.0), 0.0)
bpy.ops.mesh.primitive_plane_add(size=1, location=(CO.x, CO.y + BS / 4, CO.z), rotation=(0, math.pi / 2, 0)); SNAPP = bpy.context.object
SNAPP.name = "snapsheet"; SNAPP.scale = (BS * 0.98, BS / 2 * 0.98, 1); bl.assign(SNAPP, snap_m)
rc = random.Random(31); CHIPS = []
for k in range(26):
    o = rbox(f"chip{k}", (0, 0, 0), (1, 1, 1), 0.1, chip_m, 2, sub=0); s_ = rc.uniform(0.04, 0.11); o.scale = (s_, s_ * rc.uniform(0.6, 1.2), s_ * rc.uniform(0.6, 1.2))
    v = Vector((rc.uniform(-1.2, 1.2), rc.uniform(-1.6, -0.4), rc.uniform(0.3, 2.2)))
    CHIPS.append((o, Vector((0, BS * 0.02, rc.uniform(-BS / 2, BS / 2))), v, Vector((rc.uniform(-6, 6), rc.uniform(-6, 6), rc.uniform(-6, 6)))))
frost_sp, FROSTSP_E = emit_mat("frostspeck", (0.6, 0.85, 1.0), 4.0)
FSPECK = []
for k in range(70):
    a = rc.uniform(0, 2 * math.pi); r0 = rc.uniform(1.05, 1.9) * BS / 2
    o = ico(f"fs{k}", rc.uniform(0.008, 0.02), frost_sp, 1); FSPECK.append((o, a, r0, rc.uniform(-1, 1) * BS / 2, rc.random(), rc.uniform(0.3, 0.8)))
bl.area_light((40 + 3.0, -4.0, 4.5), tuple(CO), 380, 3.0, (1.0, 0.95, 0.9))
bl.area_light((40 - 3.6, 3.2, 3.0), tuple(CO), 1100, 1.5, (0.45, 0.7, 1.0))
bl.area_light((40 + 3.6, 3.2, 2.0), tuple(CO), 600, 1.5, (0.6, 0.8, 1.0))
bl.area_light((40 - 3.0, -3.5, 0.8), tuple(CO), 90, 4.0, (0.7, 0.8, 1.0))
collect("cube")

for _o in bpy.data.objects:
    if _o.type == "LIGHT": _o.visible_camera = False; _o.data.energy *= 0.6
cam = bl.camera((0, -4, 1.0), (0, 0, 0.6), lens=40); cam.data.dof.use_dof = True; sc.camera = cam


# ======================= drink state =======================
FLOAT_Z = TOP - CS * 0.28           # floating cube centre


def cube_z(t, t_hit):
    """falling (already moving at the start), splash, damped bob to the floating height"""
    g = 9.0; v_hit = 3.6
    if t < t_hit:
        dt = min(t_hit - t, v_hit / g); return FLOAT_Z + v_hit * dt - 0.5 * g * dt * dt
    dt = t - t_hit
    return FLOAT_Z - 0.2 * math.exp(-3.2 * dt) * math.sin(dt * 9.0 + 0.1) - 0.04 * math.exp(-6 * dt)


def set_cube(root, cracks, t, t_hit, t_crack, x, spin, show_before=None):
    z = cube_z(t, t_hit)
    root.location = (x, 0.0, z)
    sp = spin * (1 - math.exp(-2.5 * max(0.0, t - t_hit))) if t >= t_hit else 0.0
    root.rotation_euler = (0.18 + 0.9 * min(t, t_hit) * spin - 0.05 * sp, 0.25 + 0.6 * min(t, t_hit) * spin, 0.5 + 0.4 * t + sp)
    jolt = 0.0
    for (o, dl) in cracks:
        u = eout(prog(t, t_crack + dl, 0.16)); o.scale = (max(1e-3, u),) * 3; o.hide_render = u <= 0.001
    if t_crack <= t < t_crack + 0.35: jolt = 0.012 * math.sin((t - t_crack) * 80) * (1 - (t - t_crack) / 0.35)
    root.location = (x + jolt, jolt * 0.5, z)


def set_splash(spl, rip, t, t_hit, x):
    dt = t - t_hit
    for (o, v, dl) in spl:
        tt = dt - dl
        if tt <= 0 or tt > 0.9: o.hide_render = True; continue
        p = Vector((x, 0, TOP)) + Vector((v.x * 0.35 * tt, v.y * 0.35 * tt, v.z * tt - 0.5 * 9.0 * tt * tt))
        if p.z < TOP - 0.02: o.hide_render = True; continue
        o.hide_render = False; o.location = p
    if 0 < dt < 1.4:
        rip.hide_render = False; r = 0.12 + 0.34 * eout(dt / 0.9); rip.scale = (r, r, 1.0); rip.location = (x, 0, TOP + 0.005)
    else: rip.hide_render = True


def apply_drink(t):
    s_ = seg(t)
    set_cube(C1R, CR1, t, T_HIT, CRACK1, 0.0, 1.0)
    if s_ >= 14:
        C1R.location = (0, 0, 5.0)
        set_cube(C3R, CR3, t, T_HIT3, 99.0, 0.0, 0.6)
        set_splash(SPL1, RIP1, t, T_HIT3, 0.0)
    else:
        C3R.location = (0, 0, 5.0)
        set_splash(SPL1, RIP1, t, T_HIT, 0.0)
    fu = ease(prog(t, wt(13, 3) - 0.2, 1.1))           # "warm up": frost fades, cubes turn clear + glossy
    TRAY_R.default_value = lerp_(0.35, 0.02, fu); TRAY_VD.default_value = lerp_(1.6, 0.0, fu); TRAY_VE.default_value = lerp_(0.25, 0.0, fu)
    set_cube(C2R, CR2, t, T_HIT2, CRACK2, 3.0, -0.8)
    if t < CUTS[3]: C2R.location = (3.0, 0, 5.0)
    set_splash(SPL2, RIP2, t, T_HIT2, 3.0)
    CRACK_E.default_value = 0.12
    for (o, a, r, ph, spd) in FIZZ:
        life = (t * 0.32 * spd + ph) % 1.0
        z = 0.14 + life * (TOP - 0.18); aa = a + 0.6 * math.sin(t * 0.7 + ph * 9)
        o.location = (r * math.cos(aa), r * math.sin(aa), z)
    for (o, r_, ph) in TDROPS:
        k = 0.6 + 0.9 * ease(prog(t, wt(13, 3) - 0.2, 1.3)) * (0.5 + ph)
        o.scale = (r_ * k, r_ * k, r_ * 0.4)


# ======================= cube state =======================
def cube_state(t):
    """returns (cutaway?, warm start WARMV, heat strength, core strength, grow scale, split 0..1)"""
    s_ = seg(t)
    if s_ in (4, 5): return False, 1.2, 0.0, 0.0, 1.0, 0.0
    # two zones only: warm orange shell creeping in to a fixed depth, then the shell swells (object scale) while the blue
    # core keeps its world size (threshold / grow)
    warm_band = 0.3 * ease(prog(t, WARM0, 1.0))
    heat = 1.3 * ease(prog(t, WARM0 - 0.1, 0.5))
    grow = 1.0 + 0.085 * ease(prog(t, GROW0, 0.6))
    core = 1.6 + 0.8 * ease(prog(t, kw(8) - 0.4, 0.5))
    split = eout(prog(t, SNAP, 0.5))
    return True, 1.0 - warm_band, heat, core, grow, split      # shader coords are world-space (CENTER empty): core stays put


def apply_cube(t):
    s_ = seg(t)
    cut, wv, heat, core, grow, split = cube_state(t)
    WHOLE.hide_render = cut
    CUTWHOLE.hide_render = not (cut and split <= 0); CWROOT.scale = (grow,) * 3
    for (r_, h, sgn) in HALVES:
        h.hide_render = not (cut and split > 0)
        r_.scale = (grow,) * 3
        r_.location = CO + Vector((sgn * 0.32 * split, -0.15 * split, -0.02 * split))
        r_.rotation_euler = (0, sgn * 0.12 * split, sgn * -0.08 * split)
    WARMV.outputs[0].default_value = wv; HEATS.outputs[0].default_value = heat * (1 - 0.4 * split)
    COREV.outputs[0].default_value = wv + 0.05; CORES.outputs[0].default_value = core
    SNAPP.hide_render = not (cut and split > 0)
    SNAP_E.inputs["Strength"].default_value = 6.0 * (1 - 0.6 * prog(t, SNAP + 0.3, 1.0)) if split > 0 else 0.0
    for (o, p, v, w) in CHIPS:
        tt = t - SNAP
        if not cut or tt <= 0 or tt > 1.6: o.hide_render = True; continue
        o.hide_render = False
        q = CO + p + Vector((v.x * tt, v.y * tt, v.z * tt - 0.5 * 4.0 * tt * tt))
        o.location = q; o.rotation_euler = (w.x * tt, w.y * tt, w.z * tt)
    FROST_E.default_value = 0.35 + 0.1 * math.sin(t * 3)
    WHOLE.rotation_euler = (0, 0, 0.35 * math.sin(t * 0.4) - 0.1)
    for (o, a, r0, z0, ph, spd) in FSPECK:
        on = s_ in (4, 5)
        o.hide_render = not on
        if on:
            aa = a + t * 0.25 * spd; life = (t * 0.2 * spd + ph) % 1.0
            o.location = CO + Vector((r0 * math.cos(aa), r0 * math.sin(aa), z0 - 0.6 * life))
    FROSTSP_E.inputs["Strength"].default_value = 4.0


# ======================= camera =======================
def cam_pose(t):
    s_, u = segu(t)
    ue = ease(u)
    if s_ == 0:    # A: wide, the cube already falling into the drink
        return Vector((0.8 - 0.2 * u, -3.0 + 0.3 * u, 1.7 - 0.1 * u)), Vector((0, 0, 0.95)), 40, 5.0
    if s_ == 1:    # B: medium-close: the whole cube + glass rim in frame as cracks shoot through (slight push)
        return Vector((0.45 - 0.08 * ue, -2.05 + 0.2 * ue, 1.5)), Vector((0, 0, FLOAT_Z + 0.02)), 45, 3.5
    if s_ == 2:    # C: whole glass, a touch low, fizz bubbles rising (NOT the fizz)
        return Vector((-0.55 + 0.15 * ue, -2.6 + 0.1 * ue, 0.95)), Vector((0, 0, 0.62)), 42, 4.0
    if s_ == 3:    # D: plain water glass, cube drops in and cracks
        return Vector((3.0 + 0.7 - 0.15 * u, -2.6 + 0.25 * u, 1.55)), Vector((3.0, 0, 0.92)), 44, 4.0
    if s_ == 4:    # E: giant frosty cube, slow orbit
        a = math.radians(-24 + 10 * u)
        return CO + Vector((7.0 * math.sin(a), -7.0 * math.cos(a), 1.6 - 0.2 * u)), CO + Vector((0, 0, -0.1)), 40, 8.0
    if s_ == 5:    # F: closer, frost (whole cube stays in frame)
        a = math.radians(-12 + 8 * u)
        return CO + Vector((6.8 * math.sin(a), -6.8 * math.cos(a), 1.3)), CO + Vector((0, 0, -0.05)), 42, 7.0
    if s_ == 6:        # G: cut face, settling into the locked pose as the warm rim creeps in
        a = math.radians(lerp_(30, 12, ue)); d = lerp_(7.0, 7.3, ue); h = lerp_(3.4, 3.1, ue)
        return CO + Vector((d * math.sin(a), -d * math.cos(a), h)), CO + Vector((0, 0, -0.1)), lerp_(42, 47, ue), 9.0
    if s_ in (7, 8, 9):  # H/I/J: LOCKED camera so the shell's growth and the same-size core read
        a = math.radians(12); d = 7.3
        return CO + Vector((d * math.sin(a), -d * math.cos(a), 3.1)), CO + Vector((0, 0, -0.1)), 47, 9.0
    if s_ == 10:   # K: tension, slight low angle
        a = math.radians(lerp_(-14, -6, ue))
        return CO + Vector((6.6 * math.sin(a), -6.6 * math.cos(a), 2.6)), CO + Vector((0, 0, -0.15)), 40, 9.0
    if s_ == 11:   # L: snap! camera shakes then settles
        sh = 0.06 * math.exp(-6 * max(0.0, t - SNAP)) * math.sin(max(0.0, t - SNAP) * 60) if t > SNAP else 0.0
        return CO + Vector((0.3 * ue + sh, -7.4 + 0.2 * ue, 2.8 + sh)), CO + Vector((0, 0, -0.15)), 38, 9.0
    if s_ == 12:   # M: "want it quieter?": frosty cubes straight from the freezer on a tray (wide, all in frame)
        return Vector((-3.0 + 0.9 - 0.2 * u, -2.9 + 0.2 * u, 1.55)), Vector((-3.0, 0, 0.18)), 36, 5.0
    if s_ == 13:   # N: the frost fades, cubes turn clear + glossy, melt drops grow (slow push)
        return Vector((-3.0 + 0.7 - 0.3 * u, -2.7 + 0.35 * u, 1.45 - 0.1 * u)), Vector((-3.0, 0, 0.18)), 36, 5.0
    # O/P: a warmed cube drops in quietly: same framing as the opening shot (loop), comment sheet over the bottom later
    u2 = prog(t, CUTS[14], DUR - CUTS[14])
    return Vector((0.8 - 0.2 * u2, -3.0 + 0.3 * u2, 1.7 - 0.1 * u2)), Vector((0, 0, 0.95)), 40, 5.0


def apply(t):
    s_ = seg(t); st = SETOF[s_]
    for nm, objs in SETS.items():
        for o in objs: o.hide_render = (nm != st)
    loc, tgt, lens, fs = cam_pose(t)
    cam.location = Vector(loc); bl.look_at(cam, Vector(tgt)); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length; cam.data.dof.aperture_fstop = fs
    if st == "drink":
        grp = "g2" if s_ == 3 else ("tray" if s_ in (12, 13) else "g1")
        for k_, ls in LIGHTS_OF.items():
            for l_ in ls: l_.hide_render = (k_ != grp)
        apply_drink(t)
        for o in GRP2:
            if s_ != 3: o.hide_render = True
        for o in GRPT: o.hide_render = (s_ not in (12, 13))
        for o in GRP1:
            if s_ in (3, 12, 13): o.hide_render = True
    else: apply_cube(t)


TRACK_PTS = {"cube1": lambda: C1R.matrix_world.translation.copy(), "cube2": lambda: C2R.matrix_world.translation.copy(), "cube3": lambda: C3R.matrix_world.translation.copy(),
             "glass1top": lambda: Vector((0, 0, TOP)), "glass1mid": lambda: Vector((0, 0, 0.55)), "glass2top": lambda: Vector((3.0, 0, TOP)),
             "tray": lambda: Vector((-3.0, 0, 0.3)), "bc": lambda: CO.copy(),
             "btop": lambda: CO + Vector((0, 0, BS / 2)), "bbot": lambda: CO + Vector((0, 0, -BS / 2)),
             "bl": lambda: CO + Vector((-BS / 2, 0, 0)), "br": lambda: CO + Vector((BS / 2, 0, 0)),
             "btl": lambda: CO + Vector((-BS / 2, 0, BS / 2)), "bbr": lambda: CO + Vector((BS / 2, 0, -BS / 2))}


def track_all():
    out = {}
    for i in FRAMES:
        t = i / 30; apply(t); bpy.context.view_layer.update(); d = {}
        for k, fn in TRACK_PTS.items():
            q = world_to_camera_view(sc, cam, fn()); d[k] = [round(q.x * 1080, 1), round((1 - q.y) * 1920, 1), round(q.z, 2)]
        out[i] = d
    json.dump(out, open(os.path.join(HERE, "shot", "track.json"), "w"))


def render(i, path):
    sc.frame_set(i); apply(i / 30); bpy.context.view_layer.update(); sc.render.filepath = path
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
