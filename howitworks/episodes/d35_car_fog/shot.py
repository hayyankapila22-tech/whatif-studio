"""D35 Blender hero scene — why car windows fog up in winter.
Three sets in one file (only one is visible per shot):
  CAR (origin): a car at night in falling snow. Inside: dashboard, steering wheel, a porcelain driver (head faces +y), the
       windshield (curved glass) with a FOG layer on its inside face (shader masks: breath spread, finger wipe, AC clear from the
       bottom) and a FROST layer on its outside face (creeps in from the edges). Outside: snowy hood, A-pillars, roof, blurred
       street lights, snow specks. Breath puffs (small volumes) roll from the mouth to the glass. A porcelain hand wipes a line.
  BREATH (x = +40): one big warm breath cloud (orange volume) swirling, full of tiny blue water specks; porcelain head at left.
  MACRO (x = -40): a cut-away slab of the windshield glass seen edge-on: warm inside air (left, orange) drifts in with blue water
       specks; they turn blue and slow down at the cold glass, gather, and bead into glossy droplets on the inside face;
       snow + cold blue light on the right.
Frame i -> t = i/30, timed from timings.json. Writes shot/NNNN.png + shot/track.json.
Run: BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py | bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy, bmesh
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]

# phrase map: 0 your own breath | 1 is fogging up your car windows. | 2 it's not coming from outside. | 3 it's the water in your
# breath. | 4 every breath you let out | 5 is warm and full of water. | 6 in winter, the glass is ice cold | 7 from the air outside. |
# 8 when your warm breath touches it, | 9 the air cools down fast. | 10 cold air can't hold as much water, | 11 so it turns into
# tiny droplets. | 12 run the AC with the heat. | 13 it dries the air out. | 14 wipe it or blast the air? | 15 tell me in the comments.
B0 = wt(1, 3) - 0.05; C0 = p0(2) - 0.06; D0 = p0(3) - 0.06; E0 = p0(4) - 0.08; F0 = p0(5) - 0.06; G0 = p0(6) - 0.08
H0 = p0(7) - 0.06; I0 = p0(8) - 0.08; J0 = p0(9) - 0.06; K0 = p0(10) - 0.08; L0 = p0(11) - 0.06; M0 = p0(12) - 0.08
N0 = p0(13) - 0.06; O0 = p0(14) - 0.08; P0 = p0(15) - 0.06
CUTS = (0.0, B0, C0, D0, E0, F0, G0, H0, I0, J0, K0, L0, M0, N0, O0, P0)
SETOF = ["car", "car", "car", "car", "car", "breath", "car", "car", "macro", "macro", "macro", "macro", "car", "car", "car", "car"]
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
def prog(t, t0, d): return clamp((t - t0) / d)
def lerp_(a, b, u): return a + (b - a) * u
def seg(t): return max(k for k, c in enumerate(CUTS) if c <= t + 1e-6)


sc = bl.reset()
sc.cycles.adaptive_threshold = 0.04; sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 6
sc.cycles.diffuse_bounces = 2; sc.cycles.transparent_max_bounces = 8; sc.cycles.volume_bounces = 0
try: sc.cycles.volume_step_rate = 3.0
except Exception: pass
try: sc.cycles.caustics_refractive = False; sc.cycles.caustics_reflective = False
except Exception: pass
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.003, 0.005, 0.012, 1)
SETS = {"car": [], "breath": [], "macro": []}
_seen = set(o.name for o in bpy.data.objects)


def collect(name):
    global _seen
    new = [o for o in bpy.data.objects if o.name not in _seen]
    SETS[name] += new; _seen = set(o.name for o in bpy.data.objects)


def link(o):
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    return o


def to_mesh(o):
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH"); return bpy.context.object


def nodes_of(m):
    nt = m.node_tree; return nt, nt.nodes.new, nt.links.new


def math_(N, L, op, a, b=None, clampit=False):
    n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = clampit
    for k, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[k].default_value = x
        else: L(x, n.inputs[k])
    return n.outputs[0]


def mrange(N, L, x, a, b, smooth=True):
    """0 at a, 1 at b (clamped smoothstep); a, b may be sockets or numbers"""
    n = N("ShaderNodeMapRange"); n.clamp = True
    if smooth: n.interpolation_type = "SMOOTHSTEP"
    L(x, n.inputs["Value"])
    for k, v in ((1, a), (2, b)):
        if isinstance(v, (int, float)): n.inputs[k].default_value = v
        else: L(v, n.inputs[k])
    n.inputs[3].default_value = 0.0; n.inputs[4].default_value = 1.0
    return n.outputs[0]


def value(N, v):
    n = N("ShaderNodeValue"); n.outputs[0].default_value = v; return n


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m, em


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


def tube(name, pts, r, m, res=12, caps=True):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 5; c.use_fill_caps = caps
    s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        bp = s.bezier_points[k]; bp.co = Vector(p); bp.handle_left_type = bp.handle_right_type = "AUTO"
    c.resolution_u = res
    o = link(bpy.data.objects.new(name, c)); c.materials.append(m); return o


def mball(m_, co, r, kind="BALL", a=None, b=None, sx=1, sy=1, sz=1):
    e = m_.elements.new(type=kind); e.radius = r
    if co is not None: e.co = co
    if kind == "CAPSULE":
        d = Vector(b) - Vector(a); e.co = (Vector(a) + Vector(b)) / 2; e.size_x = d.length / 2
        e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
    if kind == "ELLIPSOID": e.size_x, e.size_y, e.size_z = sx, sy, sz
    return e


def backdrop(x0, name, c0, c1, y=9.0, scale=(30, 16)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.9, 2.6, 1.0); mp.inputs["Location"].default_value = (0, -0.1, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], gr.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(gr.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (*c0, 1); cr.color_ramp.elements[1].position = 0.8; cr.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(cr.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x0, y, 1.5), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object
    o.scale = (scale[0], scale[1], 1); bl.assign(o, m); return o


# ======================= materials =======================
porc_m = bl.mat_basic("porcelain", (0.9, 0.88, 0.86), rough=0.22, coat=1.0, sss=0.08, sss_radius=(1.0, 0.7, 0.5))
paint_m = bl.mat_basic("carpaint", (0.012, 0.03, 0.09), rough=0.25, metal=0.6, coat=1.0)
dash_m = bl.mat_basic("dash", (0.03, 0.032, 0.036), rough=0.55)
bl.mat_noise_bump(dash_m, scale=140.0, strength=0.25)
seat_m = bl.mat_basic("seat", (0.05, 0.05, 0.06), rough=0.8)
bl.mat_noise_bump(seat_m, scale=160.0, strength=0.5)
wheel_m = bl.mat_basic("wheel", (0.02, 0.02, 0.025), rough=0.4, coat=0.3)
snow_m = bl.mat_basic("snow", (0.92, 0.95, 1.0), rough=0.8, sss=0.2, sss_radius=(0.6, 0.8, 1.0))
bl.mat_noise_bump(snow_m, scale=12.0, strength=0.6)
road_m = bl.mat_basic("road", (0.75, 0.8, 0.88), rough=0.7)
bl.mat_noise_bump(road_m, scale=8.0, strength=0.4)
glass_m = bl.mat_glass("wglass", (0.94, 0.97, 1.0), 0.0); glass_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.5
flake_m, _ = emit_mat("flake", (0.85, 0.9, 1.0), 1.6)
lamp_w, _ = emit_mat("lampwarm", (1.0, 0.62, 0.25), 30.0)
lamp_c, _ = emit_mat("lampcool", (0.75, 0.85, 1.0), 18.0)
gauge_m, _ = emit_mat("gauge", (0.2, 0.55, 1.0), 2.5)
vent_m, VENT_EM = emit_mat("vent", (0.45, 0.8, 1.0), 0.0)
stream_m, STREAM_EM = emit_mat("stream", (0.35, 0.75, 1.0), 0.0)
warm_m, WARM_EM = emit_mat("warmspeck", (1.0, 0.55, 0.2), 6.0)
wat_m, WAT_EM = emit_mat("waterspeck", (0.25, 0.7, 1.0), 7.0)
drop_m = bpy.data.materials.new("droplet"); drop_m.use_nodes = True
_db = drop_m.node_tree.nodes["Principled BSDF"]
_db.inputs["Base Color"].default_value = (0.9, 0.97, 1.0, 1); _db.inputs["Transmission Weight"].default_value = 1.0
_db.inputs["Roughness"].default_value = 0.0; _db.inputs["IOR"].default_value = 1.33; _db.inputs["Coat Weight"].default_value = 1.0
_db.inputs["Emission Color"].default_value = (0.5, 0.8, 1.0, 1); _db.inputs["Emission Strength"].default_value = 0.25

# ---- FOG material (inside face of the windshield): frosted, see-through blur; masks in object coords (x across, y up the glass)
fog_m = bpy.data.materials.new("fog"); fog_m.use_nodes = True
_nt, N, L = nodes_of(fog_m); _nt.nodes.clear()
_out = N("ShaderNodeOutputMaterial"); _fb = N("ShaderNodeBsdfPrincipled")
_fb.inputs["Base Color"].default_value = (0.88, 0.92, 0.96, 1); _fb.inputs["Transmission Weight"].default_value = 0.62
_fb.inputs["Roughness"].default_value = 0.5; _fb.inputs["IOR"].default_value = 1.05
_fb.inputs["Emission Color"].default_value = (0.75, 0.82, 0.92, 1); _fb.inputs["Emission Strength"].default_value = 0.06
_tr = N("ShaderNodeBsdfTransparent"); _mx = N("ShaderNodeMixShader")
_tc = N("ShaderNodeTexCoord"); _sx = N("ShaderNodeSeparateXYZ"); L(_tc.outputs["Object"], _sx.inputs[0])
X_, Y_ = _sx.outputs[0], _sx.outputs[1]
_nz = N("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 5.0; _nz.inputs["Detail"].default_value = 6
L(_tc.outputs["Object"], _nz.inputs["Vector"])
_nz2 = N("ShaderNodeTexNoise"); _nz2.inputs["Scale"].default_value = 40.0; _nz2.inputs["Detail"].default_value = 3
L(_tc.outputs["Object"], _nz2.inputs["Vector"])
FOGV = value(N, 1.0); SPR = value(N, 3.0); SBX = value(N, -0.35); SBY = value(N, 0.25)
WX0 = value(N, -0.6); WX1 = value(N, -0.6); WY = value(N, 0.42); WA = value(N, 0.0); CLY = value(N, -0.4)
# texture (uneven, a bit thicker at the bottom)
tex = math_(N, L, "ADD", 0.6, math_(N, L, "MULTIPLY", _nz.outputs["Fac"], 0.55))
tex = math_(N, L, "ADD", tex, math_(N, L, "MULTIPLY", _nz2.outputs["Fac"], 0.15))
# spread from the breath point
dx = math_(N, L, "SUBTRACT", X_, SBX.outputs[0]); dy = math_(N, L, "MULTIPLY", math_(N, L, "SUBTRACT", Y_, SBY.outputs[0]), 1.3)
dist = math_(N, L, "SQRT", math_(N, L, "ADD", math_(N, L, "MULTIPLY", dx, dx), math_(N, L, "MULTIPLY", dy, dy)))
dist = math_(N, L, "ADD", dist, math_(N, L, "MULTIPLY", math_(N, L, "SUBTRACT", _nz.outputs["Fac"], 0.5), 0.35))
spread = mrange(N, L, dist, SPR.outputs[0], math_(N, L, "SUBTRACT", SPR.outputs[0], 0.22))
# finger wipe (a soft horizontal streak from WX0 to WX1 at WY)
_arc = math_(N, L, "MULTIPLY", math_(N, L, "SINE", math_(N, L, "MULTIPLY", X_, 2.6)), 0.07)
ady = math_(N, L, "ABSOLUTE", math_(N, L, "SUBTRACT", math_(N, L, "SUBTRACT", Y_, WY.outputs[0]), _arc))
ady = math_(N, L, "ADD", ady, math_(N, L, "MULTIPLY", math_(N, L, "SUBTRACT", _nz.outputs["Fac"], 0.5), 0.06))
wy_ = mrange(N, L, ady, 0.075, 0.04)
wx_ = math_(N, L, "MULTIPLY", mrange(N, L, X_, math_(N, L, "SUBTRACT", WX1.outputs[0], 0.0), math_(N, L, "SUBTRACT", WX1.outputs[0], 0.05)),
            mrange(N, L, X_, math_(N, L, "SUBTRACT", WX0.outputs[0], 0.04), WX0.outputs[0]))
wipe = math_(N, L, "MULTIPLY", math_(N, L, "MULTIPLY", wy_, wx_), WA.outputs[0])
# AC clears from the bottom up (wavy edge)
cy_ = math_(N, L, "ADD", Y_, math_(N, L, "MULTIPLY", math_(N, L, "SUBTRACT", _nz.outputs["Fac"], 0.5), 0.18))
clearm = mrange(N, L, cy_, CLY.outputs[0], math_(N, L, "ADD", CLY.outputs[0], 0.12))
fac = math_(N, L, "MULTIPLY", math_(N, L, "MULTIPLY", tex, spread), math_(N, L, "SUBTRACT", 1.0, wipe))
fac = math_(N, L, "MULTIPLY", math_(N, L, "MULTIPLY", fac, clearm), FOGV.outputs[0], clampit=True)
L(fac, _mx.inputs[0]); L(_tr.outputs[0], _mx.inputs[1]); L(_fb.outputs[0], _mx.inputs[2]); L(_mx.outputs[0], _out.inputs["Surface"])
_vd = N("ShaderNodeTexVoronoi"); _vd.inputs["Scale"].default_value = 260.0; L(_tc.outputs["Object"], _vd.inputs["Vector"])
_vdh = mrange(N, L, _vd.outputs["Distance"], 0.45, 0.0)
_hh = math_(N, L, "ADD", math_(N, L, "MULTIPLY", _nz2.outputs["Fac"], 0.3), _vdh)
_nb = N("ShaderNodeBump"); _nb.inputs["Strength"].default_value = 0.45; _nb.inputs["Distance"].default_value = 0.002
L(_hh, _nb.inputs["Height"]); L(_nb.outputs[0], _fb.inputs["Normal"])

# ---- FROST material (outside face): white crystals creeping in from the edges
frost_m = bpy.data.materials.new("frost"); frost_m.use_nodes = True
_nt, N, L = nodes_of(frost_m); _nt.nodes.clear()
_out2 = N("ShaderNodeOutputMaterial"); _rb = N("ShaderNodeBsdfPrincipled")
_rb.inputs["Base Color"].default_value = (0.85, 0.93, 1.0, 1); _rb.inputs["Roughness"].default_value = 0.35
_rb.inputs["Transmission Weight"].default_value = 0.3
_rb.inputs["Emission Color"].default_value = (0.45, 0.75, 1.0, 1); FROST_EM = _rb.inputs["Emission Strength"]; FROST_EM.default_value = 0.15
_tr2 = N("ShaderNodeBsdfTransparent"); _mx2 = N("ShaderNodeMixShader")
_tc2 = N("ShaderNodeTexCoord"); _sx2 = N("ShaderNodeSeparateXYZ"); L(_tc2.outputs["Object"], _sx2.inputs[0])
_vo = N("ShaderNodeTexVoronoi"); _vo.feature = "DISTANCE_TO_EDGE"; _vo.inputs["Scale"].default_value = 60.0; L(_tc2.outputs["Object"], _vo.inputs["Vector"])
_nz3 = N("ShaderNodeTexNoise"); _nz3.inputs["Scale"].default_value = 7.0; _nz3.inputs["Detail"].default_value = 8; L(_tc2.outputs["Object"], _nz3.inputs["Vector"])
FRW = value(N, 0.0)
ex = math_(N, L, "SUBTRACT", 0.78, math_(N, L, "ABSOLUTE", _sx2.outputs[0]))
ey0 = _sx2.outputs[1]; ey1 = math_(N, L, "SUBTRACT", 0.98, _sx2.outputs[1])
ed = math_(N, L, "MINIMUM", ex, math_(N, L, "MINIMUM", math_(N, L, "MULTIPLY", ey0, 1.4), ey1))
ed = math_(N, L, "ADD", ed, math_(N, L, "MULTIPLY", math_(N, L, "SUBTRACT", _nz3.outputs["Fac"], 0.5), 0.25))
edge = mrange(N, L, ed, FRW.outputs[0], math_(N, L, "SUBTRACT", FRW.outputs[0], 0.06))
cryst = mrange(N, L, _vo.outputs["Distance"], 0.0, 0.12)
ffac = math_(N, L, "MULTIPLY", edge, math_(N, L, "ADD", 0.55, math_(N, L, "MULTIPLY", math_(N, L, "SUBTRACT", 1.0, cryst), 0.45)), clampit=True)
L(ffac, _mx2.inputs[0]); L(_tr2.outputs[0], _mx2.inputs[1]); L(_rb.outputs[0], _mx2.inputs[2]); L(_mx2.outputs[0], _out2.inputs["Surface"])
_vb = N("ShaderNodeBump"); _vb.inputs["Strength"].default_value = 0.5; L(_vo.outputs["Distance"], _vb.inputs["Height"]); L(_vb.outputs[0], _rb.inputs["Normal"])


def breath_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt, N, L = nodes_of(m); nt.nodes.remove(nt.nodes["Principled BSDF"]); out = nt.nodes["Material Output"]
    pv = N("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (1.0, 0.92, 0.85, 1)
    tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); L(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 5; L(mp.outputs[0], nz.inputs["Vector"])
    ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(tc.outputs["Object"], ln.inputs[0])
    fall = math_(N, L, "POWER", math_(N, L, "SUBTRACT", 1.0, ln.outputs["Value"], clampit=True), 1.3)
    dn = math_(N, L, "MULTIPLY", fall, math_(N, L, "MULTIPLY", math_(N, L, "SUBTRACT", nz.outputs["Fac"], 0.32, clampit=True), 2.5))
    D = value(N, 0.0); dd = math_(N, L, "MULTIPLY", dn, D.outputs[0]); L(dd, pv.inputs["Density"])
    pv.inputs["Emission Color"].default_value = (1.0, 0.55, 0.25, 1); E = value(N, 0.0)
    L(math_(N, L, "MULTIPLY", dd, E.outputs[0]), pv.inputs["Emission Strength"])
    L(pv.outputs[0], out.inputs["Volume"])
    return m, D.outputs[0], E.outputs[0], mp


def make_head(name, loc, scale, rotz):
    root = link(bpy.data.objects.new(name + "_root", None)); root.location = loc; root.scale = (scale,) * 3; root.rotation_euler = (0, 0, rotz)
    mb = bpy.data.metaballs.new(name); mb.resolution = 0.03; mb.render_resolution = 0.014; mb.threshold = 0.6
    mball(mb, (-0.05, 0, 0.16), 0.86, "ELLIPSOID", sx=0.95, sy=0.8, sz=0.9)
    mball(mb, (0.22, 0, -0.1), 0.6, "ELLIPSOID", sx=0.8, sy=0.85, sz=1.0)
    mball(mb, (0.27, 0, -0.42), 0.32, "ELLIPSOID", sx=1.0, sy=1.3, sz=0.8)
    mball(mb, (0.36, 0, 0.12), 0.16, "ELLIPSOID", sx=0.6, sy=1.9, sz=0.45)
    mball(mb, None, 0.12, "CAPSULE", a=(0.44, 0, 0.05), b=(0.6, 0, -0.13))
    mball(mb, (0.61, 0, -0.15), 0.125)
    for s_ in (-1, 1):
        mball(mb, (0.53, 0.085 * s_, -0.19), 0.085)
        mball(mb, (-0.06, 0.44 * s_, -0.02), 0.16, "ELLIPSOID", sx=0.7, sy=0.42, sz=1.3)
    mball(mb, (0.5, 0, -0.33), 0.09, "ELLIPSOID", sx=1.0, sy=1.6, sz=0.6)      # lips (slightly open)
    mball(mb, None, 0.32, "CAPSULE", a=(-0.08, 0, -0.5), b=(-0.1, 0, -0.85))
    mball(mb, (-0.12, 0, -1.22), 0.98, "ELLIPSOID", sx=0.55, sy=1.55, sz=0.45)
    h = link(bpy.data.objects.new(name, mb)); h = to_mesh(h); h.name = name; h.parent = root
    smooth_all(h); bl.assign(h, porc_m)
    mouth = ico(name + "_mouth", 1.0, bl.mat_basic(name + "_mo", (0.25, 0.12, 0.12), rough=0.5), 2); mouth.parent = root
    mouth.location = (0.555, 0, -0.335); mouth.scale = (0.03, 0.07, 0.022)
    return root, h

# ======================= CAR set (origin) =======================
WS_BASE = Vector((0, 1.35, 0.95)); WS_ANG = math.radians(125)        # local y runs up the glass toward the driver
WS_W = 0.78; WS_LEN = 0.98


def ws_mesh(name, dz, m, nx=48, ny=28):
    me = bpy.data.meshes.new(name); verts = []; faces = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -WS_W + 2 * WS_W * i / nx; y = WS_LEN * j / ny
            verts.append((x, y, 0.06 * (x / WS_W) ** 2 + dz))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me.from_pydata(verts, [], faces); me.update()
    o = link(bpy.data.objects.new(name, me)); bl.assign(o, m); smooth_all(o)
    o.location = WS_BASE; o.rotation_euler = (WS_ANG, 0, 0); return o


GLASS = ws_mesh("windshield", -0.006, glass_m)
_sol = GLASS.modifiers.new("sol", "SOLIDIFY"); _sol.thickness = 0.012; _sol.offset = 0.0
FOG = ws_mesh("fog", 0.006, fog_m)
FROST = ws_mesh("frost", -0.016, frost_m)
bpy.context.view_layer.update()
WSM = GLASS.matrix_world.copy()


def ws_pt(x, y, dz=0.0):
    return WSM @ Vector((x, y, 0.06 * (x / WS_W) ** 2 + dz))


WS_N = (WSM.to_3x3() @ Vector((0, 0, 1))).normalized()                 # inside normal (toward the driver)
# body: hood with snow, A-pillars, roof, dashboard, vent, wheel, seat
HOOD = rbox("hood", (0, 2.3, 0.86), (1.8, 1.9, 0.12), 0.06, paint_m, 4)
SNOWH = rbox("hoodsnow", (0, 2.33, 0.93), (1.66, 1.8, 0.06), 0.03, snow_m, 3)
SNOWH.modifiers.new("sub", "SUBSURF").levels = 2
for s_ in (-1, 1):
    a = ws_pt(s_ * (WS_W + 0.04), 0.0, -0.01); b = ws_pt(s_ * (WS_W + 0.04), WS_LEN, -0.01)
    tube(f"pillar{s_}", [tuple(a), tuple((a + b) / 2 + Vector((0, 0, 0.01))), tuple(b)], 0.055, paint_m)
_top = ws_pt(0, WS_LEN)
ROOF = rbox("roof", (0, _top.y - 0.9, _top.z + 0.03), (1.75, 1.8, 0.07), 0.03, paint_m)
HEADLINER = rbox("headliner", (0, _top.y - 0.9, _top.z - 0.02), (1.72, 1.78, 0.03), 0.0, seat_m)
ROOFSNOW = rbox("roofsnow", (0, _top.y - 0.9, _top.z + 0.08), (1.6, 1.7, 0.05), 0.025, snow_m)
for s_ in (-1, 1):
    rbox(f"door{s_}", (s_ * 0.9, 0.1, 0.68), (0.06, 2.6, 0.7), 0.03, dash_m)
    rbox(f"body{s_}", (s_ * 0.95, 0.9, 0.62), (0.05, 4.6, 0.8), 0.04, paint_m)
rbox("floor", (0, 0.1, 0.33), (1.8, 2.6, 0.06), 0.0, seat_m)
rbox("front", (0, 2.3, 0.55), (1.86, 1.95, 0.5), 0.08, paint_m)
rbox("rearwall", (0, -1.15, 1.0), (1.8, 0.06, 1.3), 0.0, seat_m)
DASH = rbox("dash", (0, 1.08, 0.78), (1.75, 0.6, 0.3), 0.08, dash_m, 5)
VENT = rbox("vent", (0, 1.27, 0.932), (1.2, 0.035, 0.006), 0.0, vent_m)
GAUGE = rbox("gauge", (-0.38, 0.86, 0.92), (0.3, 0.01, 0.07), 0.01, gauge_m)
bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.018, location=(-0.38, 0.66, 0.9), rotation=(math.radians(70), 0, 0))
WHEEL = bpy.context.object; WHEEL.name = "wheel"; smooth_all(WHEEL); bl.assign(WHEEL, wheel_m)
HUB = bl.cylinder("hub", (-0.38, 0.67, 0.9), 0.05, 0.04, rot=(math.radians(70), 0, 0), verts=32); bl.assign(HUB, wheel_m)
COL = bl.cylinder("column", (-0.38, 0.85, 0.83), 0.03, 0.35, rot=(math.radians(70), 0, 0), verts=24); bl.assign(COL, wheel_m)
SEAT = rbox("seat", (-0.38, -0.32, 0.95), (0.5, 0.16, 0.8), 0.07, seat_m)
REST = rbox("headrest", (-0.38, -0.36, 1.47), (0.26, 0.1, 0.16), 0.04, seat_m)
HEADR, HEAD = make_head("driver", (-0.38, -0.12, 1.24), 0.15, math.radians(90))
MOUTH_W = lambda: HEADR.matrix_world @ Vector((0.6, 0, -0.335))
# hand (porcelain) with an extended index finger along +y
mb = bpy.data.metaballs.new("hand"); mb.resolution = 0.006; mb.render_resolution = 0.003; mb.threshold = 0.6
mball(mb, (0, -0.1, 0), 0.06, "ELLIPSOID", sx=0.8, sy=1.0, sz=0.45)
mball(mb, None, 0.022, "CAPSULE", a=(0.02, -0.06, 0.005), b=(0.02, 0.06, 0.005))
for k, x_ in enumerate((-0.012, -0.035, -0.055)):
    mball(mb, None, 0.02, "CAPSULE", a=(x_, -0.06, 0.0), b=(x_ - 0.005, -0.03, -0.035))
mball(mb, None, 0.022, "CAPSULE", a=(0.05, -0.12, 0.0), b=(0.065, -0.07, -0.03))
mball(mb, None, 0.05, "CAPSULE", a=(0, -0.16, 0), b=(0, -0.32, -0.02))
HAND = link(bpy.data.objects.new("hand", mb)); HAND = to_mesh(HAND); HAND.name = "hand"; smooth_all(HAND); bl.assign(HAND, porc_m)
HAND_TIP = Vector((0.02, 0.075, 0.005))
# breath puffs (3 small volumes that roll from the mouth to the glass)
PUFFS = []
for k in range(3):
    m, D_, E_, MP = breath_mat(f"puff{k}")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=24, ring_count=12); o = bpy.context.object; o.name = f"puff{k}"; bl.assign(o, m)
    PUFFS.append((o, D_, E_, MP))
# outside: snowy ground, street lights (blurred), falling snow, night sky
GROUND = rbox("ground", (0, 8, 0.0), (40, 30, 0.1), 0.0, road_m)
LAMPS = []
rl = random.Random(5)
for k in range(16):
    x_ = rl.uniform(-7, 7); y_ = rl.uniform(7, 22); z_ = rl.uniform(0.6, 4.2)
    o = ico(f"lamp{k}", rl.uniform(0.08, 0.2), lamp_w if k % 3 else lamp_c, 2, (x_, y_, z_)); LAMPS.append(o)
BACKC = backdrop(0, "backcar", (0.012, 0.02, 0.05), (0.002, 0.003, 0.01), y=26, scale=(80, 30))
FLAKES = []
rf = random.Random(9)
for k in range(260):
    p = Vector((rf.uniform(-3.5, 3.5), rf.uniform(1.6, 9.0), rf.uniform(0.2, 4.5)))
    o = ico(f"fl{k}", rf.uniform(0.008, 0.02), flake_m, 1, tuple(p)); FLAKES.append((o, p, rf.uniform(0.5, 1.0), rf.random()))
# defrost air streams (line 7): thin glowing tubes rising up the glass from the vent
STREAMS = []
for k in range(7):
    x_ = -0.6 + 1.2 * k / 6
    pts = [tuple(ws_pt(x_ + 0.03 * math.sin(j), 0.02 + 0.13 * j, 0.03)) for j in range(8)]
    o = tube(f"stream{k}", pts, 0.0035, stream_m, res=8); o.data.bevel_factor_mapping_end = "SPLINE"; STREAMS.append(o)
# lights
MOON = bl.area_light((1.5, 4.0, 3.5), (0, 0.5, 1.0), 260, 3.0, (0.55, 0.7, 1.0))         # cool light from outside
DASHL = bl.area_light((-0.2, 0.75, 1.0), (-0.38, -0.12, 1.25), 45, 0.6, (1.0, 0.75, 0.5))  # warm dash glow on the face
KEYIN = bl.area_light((0.55, -0.3, 1.5), (-0.3, 0.4, 1.2), 30, 1.0, (0.9, 0.92, 1.0))      # soft key inside
RIMOUT = bl.area_light((-3.0, 3.5, 2.5), (0, 1.4, 1.1), 400, 2.0, (0.6, 0.75, 1.0))     # rim on the hood / glass from outside
FRONTL = bl.area_light((0.8, 5.5, 2.2), (0, 1.3, 1.1), 150, 2.5, (0.8, 0.88, 1.0))      # front fill for the exterior
collect("car")

# ======================= BREATH set (x = +40) =======================
BO = Vector((40, 0, 1.5))
BACKB = backdrop(40, "backb", (0.05, 0.025, 0.02), (0.004, 0.004, 0.008), y=6)
HEADB_R, HEADB = make_head("bhead", (40 - 1.45, 0.2, 1.95), 1.05, 0.0)
CLOUD_M, CLOUD_D, CLOUD_E, CLOUD_MP = breath_mat("cloudbig")
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=32, ring_count=16, location=tuple(BO)); CLOUD = bpy.context.object; CLOUD.name = "cloud"
CLOUD.scale = (1.15, 0.9, 0.95); bl.assign(CLOUD, CLOUD_M)
rw = random.Random(13)
BSPECK = []
for k in range(160):
    while True:
        p = Vector((rw.uniform(-1, 1), rw.uniform(-1, 1), rw.uniform(-1, 1)))
        if p.length < 1: break
    o = ico(f"bs{k}", rw.uniform(0.012, 0.024), wat_m, 1, (0, 0, 0)); BSPECK.append((o, p, rw.uniform(0.5, 1.4), rw.random()))
bl.area_light((40 + 2.0, -3.0, 3.5), tuple(BO), 300, 2.0, (1.0, 0.85, 0.7))
bl.area_light((40 - 3.0, 2.0, 3.0), tuple(BO), 380, 1.5, (0.5, 0.7, 1.0))
collect("breath")

# ======================= MACRO set (x = -40): glass slab seen edge-on =======================
MO = Vector((-40, 0, 1.5))
slab_m = bl.mat_glass("slabglass", (0.75, 0.9, 1.0), 0.02); slab_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.5
slab_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.35, 0.6, 0.9, 1)
slab_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.08
SLAB = rbox("slab", tuple(MO + Vector((0, 1.5, 0))), (0.34, 3.0, 5.0), 0.02, slab_m)
SLABEDGE, _ = emit_mat("slabedge", (0.5, 0.8, 1.0), 0.0)
COLDGLOW_M, COLDGLOW = emit_mat("coldglow", (0.3, 0.65, 1.0), 0.0)
CG = rbox("coldglow", tuple(MO + Vector((0.18, 1.5, 0))), (0.012, 3.0, 5.0), 0.0, COLDGLOW_M)
_bm = bpy.data.materials.new("backmacro"); _bm.use_nodes = True; _nt = _bm.node_tree; _nt.nodes.clear()
_o2 = _nt.nodes.new("ShaderNodeOutputMaterial"); _em2 = _nt.nodes.new("ShaderNodeEmission"); _tc3 = _nt.nodes.new("ShaderNodeTexCoord")
_sx3 = _nt.nodes.new("ShaderNodeSeparateXYZ"); _nt.links.new(_tc3.outputs["Object"], _sx3.inputs[0])
_mr3 = _nt.nodes.new("ShaderNodeMapRange"); _mr3.inputs[1].default_value = -0.12; _mr3.inputs[2].default_value = 0.12
_nt.links.new(_sx3.outputs[0], _mr3.inputs[0]); _cr3 = _nt.nodes.new("ShaderNodeValToRGB"); _nt.links.new(_mr3.outputs[0], _cr3.inputs[0])
_cr3.color_ramp.elements[0].color = (0.22, 0.08, 0.02, 1); _cr3.color_ramp.elements[1].color = (0.02, 0.08, 0.24, 1)
_e3 = _cr3.color_ramp.elements.new(0.45); _e3.color = (0.06, 0.025, 0.01, 1); _e4 = _cr3.color_ramp.elements.new(0.55); _e4.color = (0.008, 0.025, 0.07, 1)
_nt.links.new(_cr3.outputs[0], _em2.inputs["Color"]); _nt.links.new(_em2.outputs[0], _o2.inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(-40, 6, 1.5), rotation=(math.pi / 2, 0, 0)); BACKM = bpy.context.object
BACKM.scale = (30, 20, 1); bl.assign(BACKM, _bm)
rm = random.Random(17)
MWARM = []   # warm air specks (orange) - bounce around on the inside
MWAT = []    # water specks (blue) - drift to the glass
for k in range(70):
    p = Vector((rm.uniform(-2.2, -0.3), rm.uniform(-0.1, 0.25), rm.uniform(-1.4, 1.4)))
    o = ico(f"mw{k}", rm.uniform(0.018, 0.03), warm_m, 2, (0, 0, 0)); MWARM.append((o, p, rm.uniform(0.6, 1.4), rm.random()))
for k in range(90):
    p = Vector((rm.uniform(-2.4, -0.4), rm.uniform(-0.12, 0.3), rm.uniform(-1.4, 1.4)))
    o = ico(f"mq{k}", rm.uniform(0.022, 0.034), wat_m, 2, (0, 0, 0)); MWAT.append((o, p, rm.uniform(0.6, 1.4), rm.random()))
DROPS = []   # droplets that bead on the inside face (x = -0.17)
for k in range(46):
    z_ = rm.uniform(-1.3, 1.3); y_ = rm.uniform(-0.05, 1.6); r_ = rm.uniform(0.04, 0.11) * (1.2 if y_ < 0.3 else 1.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=24, ring_count=12); o = bpy.context.object; o.name = f"drop{k}"
    for v in o.data.vertices:                            # half dome (flat side on the glass)
        if v.co.x > 0: v.co.x = 0.0
    smooth_all(o); bl.assign(o, drop_m); DROPS.append((o, Vector((-0.17, y_, z_)), r_, rm.random()))
MSNOW = []
for k in range(60):
    p = Vector((rm.uniform(0.35, 2.6), rm.uniform(-0.1, 1.5), rm.uniform(-2.5, 2.5)))
    o = ico(f"ms{k}", rm.uniform(0.02, 0.04), flake_m, 1, (0, 0, 0)); MSNOW.append((o, p, rm.uniform(0.6, 1.2), rm.random()))
bl.area_light((-40 - 1.8, -2.2, 3.0), tuple(MO), 220, 1.5, (1.0, 0.75, 0.5))
bl.area_light((-40 + 2.0, -2.0, 2.8), tuple(MO), 260, 1.5, (0.5, 0.75, 1.0))
bl.area_light((-40 - 0.6, 3.0, 2.0), tuple(MO), 200, 2.0, (0.7, 0.85, 1.0))
collect("macro")

for _o in bpy.data.objects:
    if _o.type == "LIGHT":
        _o.visible_transmission = False; _o.visible_camera = False
        if _o in SETS["macro"]: _o.visible_glossy = False
# ======================= camera =======================
cam = bl.camera((0, -1, 1.3), (0, 1, 1.2), lens=30); cam.data.dof.use_dof = True; sc.camera = cam
GLC = ws_pt(0, 0.45)                                    # glass centre
BRP = (-0.38, 0.3)                                     # breath point on the glass (local)


def cam_pose(t):
    s_ = seg(t); c0 = CUTS[s_]; c1 = CUTS[s_ + 1] if s_ + 1 < len(CUTS) else DUR
    u = ease(prog(t, c0, c1 - c0))
    if s_ == 0:   # A: inside, close on the windshield: a breath hits the glass and a fog patch spreads (already moving)
        tg = ws_pt(-0.36, 0.36)
        return (tg + Vector((0.1 - 0.03 * u, -0.6 + 0.08 * u, -0.06)), tg, 26, 5.6)
    if s_ == 1:   # B: inside, the whole fogged windshield; a clear line gets wiped through it
        return (Vector((0.3 - 0.05 * u, -0.45 + 0.08 * u, 1.3)), Vector((-0.12, 1.05, 1.22)), 20, 6.0)
    if s_ == 2:   # C: outside on the hood, looking back at the windshield (fog is INSIDE)
        return (Vector((0.6 - 0.12 * u, 2.75 - 0.1 * u, 1.2)), Vector((-0.1, 1.1, 1.32)), 28, 8.0)
    if s_ == 3:   # D: inside, profile of the driver breathing toward the glass
        m_ = MOUTH_W()
        return (m_ + Vector((0.3 - 0.03 * u, 0.42 - 0.03 * u, 0.06)), m_ + Vector((0, 0.13, 0.0)), 34, 5.0)
    if s_ == 4:   # E: macro on the lips, breath rolling out
        m_ = MOUTH_W()
        return (m_ + Vector((0.2 - 0.03 * u, 0.24 - 0.03 * u, 0.03)), m_ + Vector((0, 0.05, 0)), 40, 3.0)
    if s_ == 6:   # G: outside, snow on the glass, frost from the edges
        return (Vector((-0.3 + 0.2 * u, 3.0 - 0.2 * u, 1.42)), ws_pt(-0.2, 0.5), 60, 9.0)
    if s_ == 7:   # H: outside close on the frosty corner of the glass, snow landing
        tg = ws_pt(-0.52, 0.2)
        return (tg - WS_N * (0.55 - 0.08 * u) + Vector((0.22, 0.25, 0.0)), tg, 34, 5.0)
    if s_ == 12:  # M: inside, dashboard + fogged glass, defrost streams
        return (Vector((0.05 + 0.08 * u, 0.25, 1.25)), Vector((0.0, 1.2, 1.22)), 22, 6.0)
    if s_ == 13:  # N: glass clears from the bottom up
        return (Vector((-0.05 - 0.08 * u, 0.15 + 0.08 * u, 1.3)), Vector((0.0, 1.15, 1.3)), 22, 7.0)
    if s_ == 14:  # O: driver + windshield (half wiped, clearing)
        return (Vector((0.3 - 0.05 * u, -0.45 + 0.08 * u, 1.3)), Vector((-0.12, 1.05, 1.22)), 20, 7.0)
    if s_ == 15:  # P: clear windshield, snow outside (comment sheet on top)
        return (Vector((0.25 - 0.04 * u, -0.4 + 0.06 * u, 1.3)), Vector((-0.12, 1.05, 1.24)), 20, 7.0)
    if s_ == 5:   # F: the breath cloud, slow orbit
        a = math.radians(-12 + 16 * u)
        return (BO + Vector((4.2 * math.sin(a) + 0.2, -4.2 * math.cos(a), 0.2)), BO + Vector((-0.2, 0, -0.05)), 48, 9.0)
    # MACRO
    S = MO + Vector((-0.17, 0, 0))
    if s_ == 8:   # I: warm breath arrives at the cold glass (wide section)
        return (S + Vector((-0.12 + 0.05 * u, -4.6 + 0.4 * u, 0.25)), S + Vector((-0.12, 0.3, 0)), 34, 14.0)
    if s_ == 9:   # J: cools down fast (closer to the glass)
        return (S + Vector((-0.2 + 0.05 * u, -3.3 + 0.3 * u, 0.15)), S + Vector((-0.25, 0.3, 0)), 36, 12.0)
    if s_ == 10:  # K: can't hold as much water: specks gather
        return (S + Vector((-0.25 + 0.05 * u, -2.6 + 0.2 * u, 0.1)), S + Vector((-0.3, 0.3, 0)), 38, 10.0)
    # L: signature: droplets bead on the glass -> swing round to see the face covered in droplets
    a = math.radians(-8 - 40 * u)
    return (S + Vector((2.6 * math.sin(a) - 0.2, -2.6 * math.cos(a) * 1.0, 0.3 - 0.1 * u)), S + Vector((-0.05, 0.35 + 0.3 * u, 0)), 40, 10.0)


# ======================= fog state =======================
def fog_state(t):
    """returns (fog, spread R, wipe x1, wipe alpha, clear y, frost)"""
    s_ = seg(t)
    fog, R, wx1, wa, cly, fr = 1.0, 3.0, -0.6, 0.0, -0.4, 0.0
    if s_ == 0:                                             # the fog blooms from the breath point over the face
        R = 0.06 + 0.75 * eout(prog(t, -0.1, B0 + 0.3))
    elif s_ == 1:                                           # fogged; a clear line is wiped left -> right
        wa = 1.0; wx1 = -0.55 + 1.0 * eout(prog(t, B0 - 0.1, C0 - B0 + 0.1))
    elif s_ in (2, 6, 7):                                   # outside views: fully fogged inside
        R = 3.0; fr = {2: 0.03, 6: 0.03 + 0.17 * ease(prog(t, G0 + 0.3, 1.8)), 7: 0.2 + 0.08 * ease(prog(t, H0, 1.5))}[s_]
    elif s_ in (3, 4):                                      # breath hits the glass, patch grows
        R = 0.25 + 0.35 * ease(prog(t, D0, E0 + 1.0 - D0))
        if s_ == 4: R = 0.55 + 0.3 * ease(prog(t, E0, 1.0))
    elif s_ == 12:
        R = 3.0; cly = -0.4 + 0.75 * ease(prog(t, kw(12) + 0.1, M0 + 1.0 - kw(12)))
    elif s_ == 13:
        R = 3.0; cly = 0.35 + 0.95 * ease(prog(t, N0, 0.9))
    elif s_ == 14:                                          # left half wiped, the rest clearing from below
        R = 3.0; wa = 1.0; wx1 = -0.55 + 0.9 * eout(prog(t, O0, 1.0)); cly = -0.4
    elif s_ == 15:
        fog = 0.0
    return fog, R, wx1, wa, cly, fr


# ======================= per-frame state =======================
def place_hand(t, s_):
    HAND.hide_render = True; return
    HAND.hide_render = False
    _, _, wx1, _, _, _ = fog_state(t)
    tip = ws_pt(wx1 - 0.08, 0.42 + 0.01 * math.sin(t * 9), 0.03)
    d = (-WS_N + Vector((0.25, 0, -0.5))).normalized()           # finger points at the glass, from below
    q = d.to_track_quat("Y", "Z"); HAND.rotation_euler = q.to_euler(); bpy.context.view_layer.update()
    HAND.location = tip - (q.to_matrix() @ HAND_TIP)


def apply(t):
    s_ = seg(t); st = SETOF[s_]
    for nm, objs in SETS.items():
        for o in objs: o.hide_render = (nm != st)
    loc, tgt, lens, fs = cam_pose(t)
    cam.location = Vector(loc); bl.look_at(cam, Vector(tgt)); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length; cam.data.dof.aperture_fstop = fs
    if st == "car":
        fog, R, wx1, wa, cly, fr = fog_state(t)
        FOGV.outputs[0].default_value = fog; SPR.outputs[0].default_value = R; SBX.outputs[0].default_value = BRP[0]
        SBY.outputs[0].default_value = BRP[1]; WX0.outputs[0].default_value = -0.6
        WX1.outputs[0].default_value = wx1; WA.outputs[0].default_value = wa; WY.outputs[0].default_value = 0.42
        CLY.outputs[0].default_value = cly; FRW.outputs[0].default_value = fr
        FROST.hide_render = fr <= 0.001
        FOG.hide_render = fog <= 0.001
        place_hand(t, s_)
        # snow falls all the time
        for (o, p, sp, ph) in FLAKES:
            z = p.z - (t * 0.45 * sp + ph * 4.5) % 4.6
            if z < 0.0: z += 4.6
            o.location = (p.x + 0.12 * math.sin(t * 0.8 + ph * 7), p.y, z)
        # breath puffs: leave the mouth in turn and roll to the glass
        m_ = MOUTH_W(); g_ = ws_pt(BRP[0], BRP[1] + 0.1, 0.05)
        active = s_ in (0, 3, 4)
        for k, (o, D_, E_, MP) in enumerate(PUFFS):
            if not active: o.hide_render = True; continue
            per = 1.7; tt = (t + k * per / 3) % per; u = tt / per
            pos = m_.lerp(g_, ease(u) * 0.92) + Vector((0, 0, 0.05 * math.sin(math.pi * u)))
            o.location = pos; r = 0.03 + 0.12 * u; o.scale = (r * 1.2, r, r * 0.9)
            D_.default_value = (12.0 if s_ == 0 else 60.0) * math.sin(math.pi * min(1.0, u * 1.15)) ** 0.7; E_.default_value = 0.08
            MP.inputs["Location"].default_value = (t * 0.6 + k, 0, t * 0.3); o.hide_render = False
        # defrost: vent glows + streams rise up the glass
        on = s_ in (12, 13)
        VENT_EM.inputs["Strength"].default_value = (6.0 * ease(prog(t, kw(12) - 0.1, 0.4))) if on else 0.0
        st_u = ease(prog(t, kw(12) + 0.1, 1.0)) if on else 0.0
        STREAM_EM.inputs["Strength"].default_value = 4.0 * st_u
        for k, o in enumerate(STREAMS):
            o.hide_render = st_u <= 0.01
            o.data.bevel_factor_start = clamp((t * 0.9 + k * 0.13) % 1.0 - 0.6) * 0.0
            o.data.bevel_factor_end = clamp(st_u * (0.6 + 0.4 * ((k * 37) % 7) / 7))
        HEADR.rotation_euler = (0, 0.05 * math.sin(t * 2.2), math.radians(90))
    elif st == "breath":
        u = prog(t, F0, G0 - F0)
        CLOUD_D.default_value = 3.0; CLOUD_E.default_value = 0.12 + 0.1 * ease(prog(t, kw(5) - 0.6, 0.5))
        CLOUD_MP.inputs["Location"].default_value = (t * 0.35, 0, t * 0.2)
        CLOUD.location = BO + Vector((0.25 * u, 0, 0.05 * math.sin(t * 2))); CLOUD.scale = (1.1 + 0.1 * u, 0.88 + 0.06 * u, 0.92 + 0.06 * u)
        wu = ease(prog(t, kw(5) - 0.25, 0.5))
        for (o, p, sp, ph) in BSPECK:
            a = t * 0.8 * sp + ph * 6.28
            q = Vector((p.x * math.cos(a) - p.y * math.sin(a), p.x * math.sin(a) + p.y * math.cos(a), p.z + 0.05 * math.sin(t * 2 * sp + ph * 9)))
            o.location = CLOUD.location + Vector((q.x * 0.9, q.y * 0.7, q.z * 0.75)); s2 = max(1e-3, 0.3 + 0.7 * wu); o.scale = (s2,) * 3
        WAT_EM.inputs["Strength"].default_value = 3.0 + 6.0 * wu
    else:
        S = MO + Vector((-0.17, 0, 0))
        cool = {8: 0.0, 9: ease(prog(t, J0, 1.0)), 10: 1.0, 11: 1.0}[s_]
        COLDGLOW.inputs["Strength"].default_value = 3.0 + 2.0 * math.sin(t * 5) * 0.2
        gather = {8: 0.0, 9: 0.15 * cool, 10: 0.35 + 0.6 * ease(prog(t, K0, L0 - K0)), 11: 1.0}[s_]
        WAT_EM.inputs["Strength"].default_value = 7.0
        for k, (o, p, sp, ph) in enumerate(MWARM):
            jig = Vector((0.12 * math.sin(t * 3.0 * sp + ph * 9), 0, 0.12 * math.cos(t * 2.6 * sp + ph * 7)))
            x = p.x + 0.4 * math.sin(t * 0.9 * sp + ph * 5)
            o.location = MO + Vector((min(x, -0.3), p.y, p.z)) + jig
            o.hide_render = s_ == 11 and k % 2
        for k, (o, p, sp, ph) in enumerate(MWAT):
            # drift right toward the glass; near it they slow (cool) and gather on the face
            drift = (t - I0) * 0.32 * sp
            x = p.x + drift
            x = min(x, -0.2 - 0.05 * ph)
            near = clamp((x + 0.9) / 0.7)                    # 0 far .. 1 at the glass
            jig_a = 0.1 * (1 - 0.8 * near * cool)
            jig = Vector((jig_a * math.sin(t * 3.4 * sp + ph * 9), 0, jig_a * math.cos(t * 3.1 * sp + ph * 7)))
            pos = MO + Vector((x, p.y, p.z)) + jig
            if gather > 0:                                   # cluster toward the nearest droplet spot
                dd = DROPS[k % len(DROPS)]; tgt = MO + dd[1] + Vector((-dd[2] * 0.6, 0, 0))
                pos = pos.lerp(tgt, gather * (0.4 + 0.6 * near))
            o.location = pos
            o.hide_render = s_ == 11 and prog(t, L0, 0.8) > (0.3 + 0.7 * ph)
            o.material_slots[0].material = wat_m
        WARM_EM.inputs["Strength"].default_value = 6.0 * (1 - 0.6 * cool) if s_ != 11 else 2.5
        for k, (o, q, r, ph) in enumerate(DROPS):
            g = 0.0
            if s_ == 10: g = 0.25 * ease(prog(t, K0 + 0.8 + ph * 0.6, 0.6))
            if s_ == 11: g = 0.25 + 0.75 * ease(prog(t, L0 - 0.1 + ph * 0.9, 0.5))
            o.hide_render = g <= 0.01
            o.location = MO + q; rr = max(1e-3, r * g); o.scale = (rr * 0.75, rr, rr)
        for (o, p, sp, ph) in MSNOW:
            z = p.z - (t * 0.35 * sp + ph * 5) % 5.0
            if z < -2.5: z += 5.0
            o.location = MO + Vector((p.x + 0.1 * math.sin(t + ph * 6), p.y, z))


TRACK_PTS = {"glass": lambda: GLC.copy(), "breathpt": lambda: ws_pt(BRP[0], BRP[1]), "wipe": lambda: ws_pt(fog_state(CUR_T[0])[2], 0.42),
             "mouth": lambda: MOUTH_W(), "head": lambda: HEADR.matrix_world.translation.copy(),
             "puff": lambda: PUFFS[0][0].location.copy(), "hood": lambda: Vector((0, 2.2, 0.95)),
             "gtop": lambda: ws_pt(0, 0.9), "gbot": lambda: ws_pt(0, 0.06), "gleft": lambda: ws_pt(-0.7, 0.45), "gright": lambda: ws_pt(0.7, 0.45),
             "gcornerL": lambda: ws_pt(-0.72, 0.05), "gcornerR": lambda: ws_pt(0.72, 0.05), "vent": lambda: Vector((0, 1.27, 0.94)),
             "wipeL": lambda: ws_pt(-0.4, 0.5), "clearR": lambda: ws_pt(0.4, 0.5),
             "cloud": lambda: BO.copy(), "bspeck": lambda: BSPECK[5][0].location.copy(),
             "slab": lambda: MO + Vector((-0.17, 0, 0)), "slabout": lambda: MO + Vector((0.6, 0, 0.6)), "warm": lambda: MWARM[2][0].location.copy(),
             "water": lambda: MWAT[3][0].location.copy(), "drop": lambda: MO + DROPS[0][1], "insideL": lambda: MO + Vector((-1.4, 0, 0.9))}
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
