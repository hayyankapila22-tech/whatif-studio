"""D36 Blender hero scene — why a stretched rubber band gets warm.
Three sets in one file (only one visible per shot):
  BAND (origin): a glossy red rubber band hooked around two porcelain fingertips, stretched fast; a shader heat glow runs
       along it (orange, flickering), heat specks drift up; when let go it snaps back and picks up a cool blue tint.
  CHAINS (x = +40): the inside of the rubber: a dozen long glossy chains tangled like spaghetti; when pulled they straighten
       and line up side by side, glow hot, give off heat specks; on release they tangle back and turn cool blue.
  LIPS (x = -40): porcelain head in 3/4 view; a smaller stretched band (glowing warm) is brought up to touch the lips.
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

# phrase map: 0 stretch a rubber band fast | 1 and it gets warm. | 2 it's not friction. | 3 it's the rubber itself. |
# 4 inside, it's made of long chains | 5 all tangled up like a bowl of spaghetti. | 6 when you stretch it, | 7 the chains pull
# straight and line up. | 8 the energy of your pull | 9 comes out as heat. | 10 let it go, | 11 the chains tangle back, and it
# feels cool. | 12 try it: stretch one fast | 13 and touch it to your lips. | 14 did you feel it warm up? | 15 tell me in the comments.
A1 = wt(0, 3) - 0.12
CUTS = (0.0, A1, p0(1) - 0.06, p0(2) - 0.06, p0(3) - 0.06, p0(4) - 0.06, p0(5) - 0.06, p0(6) - 0.06, p0(7) - 0.06, p0(8) - 0.06,
        p0(9) - 0.06, p0(10) - 0.06, p0(11) - 0.06, p0(12) - 0.06, p0(13) - 0.06, p0(14) - 0.06, p0(15) - 0.06)
SETOF = ["band", "band", "band", "band", "band", "chains", "chains", "band", "chains", "chains", "chains", "band", "chains",
         "band", "lips", "band", "band"]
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
def prog(t, t0, d): return clamp((t - t0) / max(1e-6, d))
def lerp_(a, b, u): return a + (b - a) * u
def seg(t): return max(k for k, c in enumerate(CUTS) if c <= t + 1e-6)
def segu(t):
    s_ = seg(t); c0 = CUTS[s_]; c1 = CUTS[s_ + 1] if s_ + 1 < len(CUTS) else DUR
    return s_, prog(t, c0, c1 - c0)


sc = bl.reset()
sc.cycles.adaptive_threshold = 0.04; sc.cycles.max_bounces = 5; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
sc.cycles.diffuse_bounces = 2; sc.cycles.transparent_max_bounces = 4
try: sc.cycles.caustics_refractive = False; sc.cycles.caustics_reflective = False
except Exception: pass
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.009, 1)
sc.view_settings.view_transform = 'Standard'
try: sc.view_settings.look = 'Medium High Contrast'
except Exception: pass
SETS = {"band": [], "chains": [], "lips": []}
_seen = set(o.name for o in bpy.data.objects)


def collect(name):
    global _seen
    new = [o for o in bpy.data.objects if o.name not in _seen]
    SETS[name] += new; _seen = set(o.name for o in bpy.data.objects)


def link(o):
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    return o


def smooth_all(o):
    for p in o.data.polygons: p.use_smooth = True
    return o


def ico(name, r, m, sub=2, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = bpy.context.object; o.name = name
    smooth_all(o); bl.assign(o, m); return o


def to_mesh(o):
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH"); return bpy.context.object


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m, em


def backdrop(x0, name, c0, c1, y=9.0, scale=(30, 16), z=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.9, 2.6, 1.0); mp.inputs["Location"].default_value = (0, -0.05, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], gr.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(gr.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (*c0, 1); cr.color_ramp.elements[1].position = 0.8; cr.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(cr.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x0, y, z), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object
    o.scale = (scale[0], scale[1], 1); bl.assign(o, m); return o


def rubber_mat(name, base):
    """glossy rubber + a flickering heat glow (noise along the object) + a cool tint; returns (mat, heat value, emission colour)"""
    m = bl.mat_basic(name, base, rough=0.38, coat=0.35, sss=0.15, sss_radius=(1.0, 0.25, 0.15))
    bl.mat_noise_bump(m, scale=90.0, strength=0.12)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new; L = nt.links.new
    tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); L(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 4; L(mp.outputs[0], nz.inputs["Vector"])
    mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.3; mr.inputs[2].default_value = 0.7; mr.inputs[3].default_value = 0.45
    mr.inputs[4].default_value = 1.35; L(nz.outputs["Fac"], mr.inputs[0])
    hv = N("ShaderNodeValue"); hv.outputs[0].default_value = 0.0
    mul = N("ShaderNodeMath"); mul.operation = "MULTIPLY"; L(mr.outputs[0], mul.inputs[0]); L(hv.outputs[0], mul.inputs[1])
    L(mul.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (1.0, 0.5, 0.12, 1)
    return m, hv.outputs[0], b.inputs["Emission Color"], mp


def set_heat(hv, ecol, mp, t, heat, cool):
    """heat 0..1 -> orange glow; cool 0..1 -> faint blue tint (only when heat ~ 0)"""
    if cool > heat:
        ecol.default_value = (0.2, 0.5, 1.0, 1); hv.default_value = 0.9 * cool
    else:
        ecol.default_value = (1.0, 0.16 + 0.12 * heat, 0.02, 1); hv.default_value = 1.7 * heat ** 1.5
    mp.inputs["Location"].default_value = (t * 0.9, t * 0.4, t * 1.3)


def make_band(name, m, res=120):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_resolution = 4; c.use_fill_caps = False
    s = c.splines.new("POLY"); s.points.add(res - 1); s.use_cyclic_u = True
    c.materials.append(m)
    o = link(bpy.data.objects.new(name, c)); return o


def band_shape(o, d, rr, width, thick):
    """stadium loop around two fingers at local x = +-d (finger radius ~ rr - thick/2)"""
    c = o.data; s = c.splines[0]; n = len(s.points)
    Ls = 2 * d; Lc = math.pi * rr; per = 2 * Ls + 2 * Lc
    for k in range(n):
        u = per * k / n
        if u < Ls: x, y = -d + u, -rr
        elif u < Ls + Lc: a = -math.pi / 2 + (u - Ls) / rr; x, y = d + rr * math.cos(a), rr * math.sin(a)
        elif u < 2 * Ls + Lc: x, y = d - (u - Ls - Lc), rr
        else: a = math.pi / 2 + (u - 2 * Ls - Lc) / rr; x, y = -d + rr * math.cos(a), rr * math.sin(a)
        s.points[k].co = (x, y, 0, 1)
    c.extrude = max(0.002, width / 2 - thick / 2); c.bevel_depth = thick / 2


def finger(name, m, r=0.085, length=5.0, side=-1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=length, location=(0, 0, -length / 2)); a = bpy.context.object
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=(0, 0, 0)); b = bpy.context.object
    for v in b.data.vertices:
        if v.co.z > 0: v.co.z *= 1.25
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r * 1.12, location=(0, 0, -0.5)); k = bpy.context.object
    k.scale = (1.0, 1.0, 1.3)
    bpy.ops.object.select_all(action="DESELECT")
    for o in (a, b, k): o.select_set(True)
    bpy.context.view_layer.objects.active = a; bpy.ops.object.join(); o = bpy.context.object; o.name = name
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    rm = o.modifiers.new("remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = r * 0.08
    sm = o.modifiers.new("smooth", "CORRECTIVE_SMOOTH"); sm.iterations = 6
    smooth_all(o); bl.assign(o, m)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=(side * r * 0.78, 0, -0.03)); nl = bpy.context.object
    nl.name = name + "_nail"; nl.scale = (r * 0.36, r * 0.7, r * 1.15); smooth_all(nl); bl.assign(nl, NAIL_M); nl.parent = o
    return o


def mball(m_, co, r, kind="BALL", a=None, b=None, sx=1, sy=1, sz=1):
    e = m_.elements.new(type=kind); e.radius = r
    if co is not None: e.co = co
    if kind == "CAPSULE":
        d = Vector(b) - Vector(a); e.co = (Vector(a) + Vector(b)) / 2; e.size_x = d.length / 2
        e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
    if kind == "ELLIPSOID": e.size_x, e.size_y, e.size_z = sx, sy, sz
    return e


NAIL_M = bl.mat_basic("nail", (0.93, 0.66, 0.64), rough=0.1, coat=1.0)
porc_m = bl.mat_basic("porcelain", (0.78, 0.76, 0.74), rough=0.22, coat=1.0, sss=0.08, sss_radius=(1.0, 0.7, 0.5))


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
    mball(mb, (0.5, 0, -0.33), 0.09, "ELLIPSOID", sx=1.0, sy=1.6, sz=0.6)      # lips
    mball(mb, None, 0.32, "CAPSULE", a=(-0.08, 0, -0.5), b=(-0.1, 0, -0.85))
    mball(mb, (-0.12, 0, -1.22), 0.98, "ELLIPSOID", sx=0.55, sy=1.55, sz=0.45)
    h = link(bpy.data.objects.new(name, mb)); h = to_mesh(h); h.name = name; h.parent = root
    smooth_all(h); bl.assign(h, porc_m)
    lip_m = bl.mat_basic(name + "_lip", (0.78, 0.42, 0.4), rough=0.3, coat=0.6, sss=0.2)
    lip = bpy.data.metaballs.new(name + "_lipmb"); lip.resolution = 0.01; lip.render_resolution = 0.006; lip.threshold = 0.6
    mball(lip, (0.0, 0, 0.035), 0.1, "ELLIPSOID", sx=0.55, sy=1.5, sz=0.42)
    mball(lip, (0.0, 0, -0.035), 0.1, "ELLIPSOID", sx=0.6, sy=1.45, sz=0.45)
    lo = link(bpy.data.objects.new(name + "_lips", lip)); lo = to_mesh(lo); lo.name = name + "_lips"; lo.parent = root
    lo.location = (0.535, 0, -0.335); smooth_all(lo); bl.assign(lo, lip_m)
    return root, h


# ======================= BAND set (origin) =======================
BAND_M, BAND_H, BAND_EC, BAND_MP = rubber_mat("rubber", (0.55, 0.03, 0.02))
BAND = make_band("band", BAND_M)
FR = 0.12
FL = finger("fingerL", porc_m, FR, side=-1); FRt = finger("fingerR", porc_m, FR, side=1)
BACK = backdrop(0, "backband", (0.07, 0.025, 0.018), (0.004, 0.004, 0.008), y=14, scale=(90, 60), z=0.0)
heat_m, HEAT_EM = emit_mat("heatspeck", (1.0, 0.55, 0.15), 8.0)
cool_m, COOL_EM = emit_mat("coolspeck", (0.4, 0.7, 1.0), 6.0)
rh = random.Random(3)
HSPECK = [(ico(f"hs{k}", rh.uniform(0.006, 0.013), heat_m, 1), rh.uniform(-1, 1), rh.uniform(0.3, 1.0), rh.random()) for k in range(70)]
bl.area_light((2.2, -3.2, 2.6), (0, 0, 0), 420, 2.5, (1.0, 0.93, 0.85))       # key
bl.area_light((-2.8, 2.4, 1.8), (0, 0, 0), 520, 1.2, (0.5, 0.7, 1.0))         # cool rim
bl.area_light((0.0, -3.0, -1.2), (0, 0, 0), 70, 3.0, (1.0, 0.8, 0.7))         # low fill
bl.area_light((2.6, 2.0, 1.2), (0, 0, 0), 260, 1.0, (1.0, 0.7, 0.5))          # warm rim
collect("band")

# ======================= CHAINS set (x = +40) =======================
CO = Vector((40, 0, 0))
BACKC = backdrop(40, "backch", (0.06, 0.02, 0.016), (0.003, 0.003, 0.007), y=14, scale=(90, 60), z=0.0)
CH_MATS = [rubber_mat(f"chain{k}", c) for k, c in enumerate(((0.55, 0.03, 0.02), (0.75, 0.12, 0.04), (0.5, 0.03, 0.03)))]
NCH = 14; NPT = 70
rc = random.Random(21)
CHAINS = []
for k in range(NCH):
    # tangled: a smooth random walk inside a ball of radius ~1.1
    p = Vector((rc.uniform(-0.6, 0.6), rc.uniform(-0.6, 0.6), rc.uniform(-0.6, 0.6))); v = Vector((rc.uniform(-1, 1), rc.uniform(-1, 1), rc.uniform(-1, 1))).normalized()
    tang = []
    for j in range(NPT):
        tang.append(p.copy())
        v = (v + Vector((rc.uniform(-1, 1), rc.uniform(-1, 1), rc.uniform(-1, 1))) * 0.55).normalized()
        if p.length > 1.0: v = (v - p.normalized() * 0.9).normalized()
        p = p + v * 0.095
    for _ in range(3):
        tang = [tang[0]] + [(tang[j - 1] + tang[j] * 2 + tang[j + 1]) / 4 for j in range(1, NPT - 1)] + [tang[-1]]
    row, colm = k // 4, k % 4
    yz = Vector((0, (colm - 1.5) * 0.24 + (0.12 if row % 2 else 0), (row - 1.5) * 0.24))
    aligned = [Vector((-2.5 + 5.0 * j / (NPT - 1), yz.y, yz.z)) for j in range(NPT)]
    c = bpy.data.curves.new(f"ch{k}", "CURVE"); c.dimensions = "3D"; c.bevel_depth = 0.042; c.bevel_resolution = 3; c.use_fill_caps = True
    s = c.splines.new("POLY"); s.points.add(NPT - 1)
    mt = CH_MATS[k % 3]; c.materials.append(mt[0])
    o = link(bpy.data.objects.new(f"ch{k}", c)); o.location = CO
    CHAINS.append((o, tang, aligned, rc.random(), rc.uniform(0.7, 1.3)))
CSPECK = [(ico(f"cs{k}", rc.uniform(0.010, 0.02), heat_m, 2), Vector((rc.uniform(-2.4, 2.4), rc.uniform(-0.5, 0.5), rc.uniform(-0.5, 0.5))),
           rc.uniform(0.4, 1.0), rc.random()) for k in range(80)]
CCOOL = [(ico(f"cc{k}", rc.uniform(0.012, 0.024), cool_m, 1), Vector((rc.uniform(-2.0, 2.0), rc.uniform(-1.5, 1.5), rc.uniform(-1.6, 1.6))),
          rc.uniform(0.4, 1.0), rc.random()) for k in range(60)]
bl.area_light((40 + 2.5, -3.5, 2.8), tuple(CO), 520, 3.0, (1.0, 0.92, 0.85))
bl.area_light((40 - 3.0, 2.5, 2.0), tuple(CO), 600, 1.5, (0.5, 0.7, 1.0))
bl.area_light((40 + 3.0, 2.5, -1.5), tuple(CO), 300, 1.5, (1.0, 0.65, 0.45))
collect("chains")

# ======================= LIPS set (x = -40) =======================
LO = Vector((-40, 0, 1.5))
BACKL = backdrop(-40, "backlips", (0.06, 0.03, 0.025), (0.004, 0.004, 0.008), y=14, scale=(90, 60), z=1.5)
HEADR, HEAD = make_head("lhead", tuple(LO), 1.0, 0.0)
LIPS_W = lambda: HEADR.matrix_world @ Vector((0.6, 0, -0.335))
BAND2_M, BAND2_H, BAND2_EC, BAND2_MP = rubber_mat("rubber2", (0.55, 0.03, 0.02))
B2ROOT = link(bpy.data.objects.new("b2root", None)); B2ROOT.rotation_euler = (0, 0, math.pi / 2); B2ROOT.scale = (0.42,) * 3
BAND2 = make_band("band2", BAND2_M); BAND2.parent = B2ROOT
FL2 = finger("fingerL2", porc_m, FR, side=-1); FR2 = finger("fingerR2", porc_m, FR, side=1)
FL2.parent = B2ROOT; FR2.parent = B2ROOT
bl.area_light((-40 + 2.8, -2.6, 3.0), tuple(LO), 420, 2.5, (1.0, 0.93, 0.85))
bl.area_light((-40 - 2.8, 2.0, 2.4), tuple(LO), 560, 1.2, (0.5, 0.7, 1.0))
bl.area_light((-40 + 2.0, 2.6, 1.0), tuple(LO), 240, 1.2, (1.0, 0.7, 0.5))
collect("lips")

for _o in bpy.data.objects:
    if _o.type == "LIGHT": _o.visible_camera = False; _o.data.energy *= 0.55
cam = bl.camera((0, -4, 0.5), (0, 0, 0), lens=35); cam.data.dof.use_dof = True; sc.camera = cam


# ======================= band state =======================
R0 = 0.3                       # rest loop radius
def band_state(t):
    """returns (stretch ratio s, heat, cool)"""
    s_, u = segu(t)
    S1 = 2.55
    if s_ == 0: return lerp_(1.3, 2.4, eout(prog(t, -0.12, 0.85))), 0.25 + 0.35 * ease(prog(t, 0.0, A1)), 0.0
    if s_ == 1: return lerp_(2.4, 2.5, ease(u)), 0.5 + 0.25 * u, 0.0
    if s_ == 2: return S1, 0.75 + 0.25 * ease(prog(t, kw(1) - 0.35, 0.4)), 0.0
    if s_ in (3, 4): return S1, 0.92 + 0.06 * math.sin(t * 7), 0.0
    if s_ == 7: return lerp_(1.05, S1, eout(prog(t, CUTS[7] + 0.05, 0.6))), 0.85 * ease(prog(t, CUTS[7] + 0.2, 0.6)), 0.0
    if s_ == 11: return lerp_(S1, 1.0, eout(prog(t, wt(10, 0) + 0.05, 0.28))), 0.9 * (1 - ease(prog(t, wt(10, 0), 0.5))), 0.75 * ease(prog(t, wt(10, 2) - 0.2, 0.5))
    if s_ == 13: return lerp_(1.05, S1, eout(prog(t, wt(12, 2) - 0.25, 0.5))), 0.85 * ease(prog(t, wt(12, 2), 0.7)), 0.0
    if s_ >= 15: return S1, 0.95 + 0.05 * math.sin(t * 6), 0.0
    return S1, 0.9, 0.0


def band_geom(s):
    per0 = 2 * math.pi * R0; thick = 0.06 / math.sqrt(s); width = 0.2 / math.sqrt(s)
    rr = FR + thick / 2
    d = max(0.0, (s * per0 - 2 * math.pi * rr) / 4)
    return d, rr, width, thick


# ======================= chains state =======================
def chain_state(t):
    """returns (alignment 0..1, heat, cool)"""
    s_, u = segu(t)
    if s_ in (5, 6): return 0.0, 0.0, 0.0
    if s_ == 8: return ease(prog(t, CUTS[8] + 0.1, 1.35)), 0.25 * ease(u), 0.0
    if s_ == 9: return 1.0, 0.3 + 0.4 * ease(u), 0.0
    if s_ == 10: return 1.0, 0.75 + 0.25 * ease(prog(t, kw(9) - 0.3, 0.35)), 0.0
    if s_ == 12: return 1 - eout(prog(t, CUTS[12] + 0.05, 1.0)), 0.6 * (1 - ease(prog(t, CUTS[12], 0.7))), ease(prog(t, kw(11) - 0.7, 0.6))
    return 0.0, 0.0, 0.0


def apply_chains(t):
    al, heat, cool = chain_state(t)
    jig = 0.035 + 0.02 * heat
    for k, (o, tang, aligned, ph, sp) in enumerate(CHAINS):
        a_k = ease(clamp(al * 1.25 - 0.25 * ph))
        pts = o.data.splines[0].points
        for j in range(NPT):
            q = tang[j].lerp(aligned[j], a_k)
            w = Vector((math.sin(t * 2.3 * sp + j * 0.5 + ph * 9), math.sin(t * 2.0 * sp + j * 0.43 + ph * 5), math.cos(t * 2.6 * sp + j * 0.37 + ph * 7)))
            amp = jig * (1 - 0.6 * a_k) + (0.03 * a_k * heat)
            q = q + w * amp
            pts[j].co = (q.x, q.y, q.z, 1)
    for (m, hv, ec, mp) in CH_MATS: set_heat(hv, ec, mp, t, heat, cool)
    for (o, p, sp, ph) in CSPECK:
        on = heat > 0.35
        o.hide_render = not on
        if on:
            life = (t * 0.6 * sp + ph) % 1.0
            o.location = CO + p + Vector((0.05 * math.sin(t * 3 + ph * 9), 0, 0.25 + 1.6 * life))
            sc_ = max(1e-3, math.sin(math.pi * life) * clamp((heat - 0.35) / 0.4)); o.scale = (sc_,) * 3
    for (o, p, sp, ph) in CCOOL:
        on = cool > 0.05
        o.hide_render = not on
        if on:
            o.location = CO + p + Vector((0.1 * math.sin(t * sp + ph * 6), 0, 0.1 * math.cos(t * sp * 1.3 + ph * 4)))
            o.scale = (max(1e-3, cool),) * 3
    HEAT_EM.inputs["Strength"].default_value = 9.0
    COOL_EM.inputs["Strength"].default_value = 5.0 * cool


def apply_band(t):
    s, heat, cool = band_state(t)
    d, rr, width, thick = band_geom(s)
    band_shape(BAND, d, rr, width, thick)
    FL.location = (-d, 0, 0.12); FRt.location = (d, 0, 0.12)
    FL.rotation_euler = (0, -0.06, 0); FRt.rotation_euler = (0, 0.06, 0)
    set_heat(BAND_H, BAND_EC, BAND_MP, t, heat, cool)
    HEAT_EM.inputs["Strength"].default_value = 9.0
    for (o, xr, sp, ph) in HSPECK:
        on = heat > 0.4
        o.hide_render = not on
        if on:
            life = (t * 0.55 * sp + ph) % 1.0
            o.location = (xr * d * 0.95, 0.15 * math.sin(ph * 17), 0.05 + 1.1 * life)
            sc_ = max(1e-3, math.sin(math.pi * life) * clamp((heat - 0.4) / 0.4)); o.scale = (sc_,) * 3
    return d


def apply_lips(t):
    s_, u = segu(t)
    heat = 0.85 + 0.05 * math.sin(t * 6)
    d, rr, width, thick = band_geom(2.3)
    band_shape(BAND2, d, rr, width, thick)
    FL2.location = (-d, 0, 0.0); FR2.location = (d, 0, 0.0)
    m_ = LIPS_W()
    gap = lerp_(0.75, 0.05, eout(prog(t, wt(13, 1) - 0.25, 0.6)))
    B2ROOT.location = m_ + Vector((gap + rr * 0.42, 0, 0.075))
    set_heat(BAND2_H, BAND2_EC, BAND2_MP, t, heat, 0.0)
    HEADR.rotation_euler = (0, 0.03 * math.sin(t * 1.5), 0)


# ======================= camera =======================
def cam_pose(t):
    s_, u = segu(t)
    u = ease(u)
    st = SETOF[s_]
    if st == "band":
        s, _, _ = band_state(t); d = band_geom(s)[0]
        if s_ == 0:   # A: wide, slightly above, band already being pulled
            return Vector((0.25 - 0.15 * u, -2.5 + 0.25 * u, 1.15)), Vector((0, 0, -0.02)), 36, 5.0
        if s_ == 1:   # B: macro along the band (low, glancing), glow starting
            return Vector((d * 0.35 + 0.15, -0.8 + 0.06 * u, 0.45)), Vector((-0.2, 0, 0.0)), 42, 2.6
        if s_ == 2:   # C: three-quarter, glowing hot
            return Vector((1.2 - 0.25 * u, -3.2 + 0.25 * u, 1.7)), Vector((0, 0, -0.05)), 38, 4.5
        if s_ == 3:   # D: side-on along the band past a fingertip: nothing rubs
            return Vector((d + 0.95, -1.35 + 0.1 * u, 0.42)), Vector((d * 0.2, 0, 0.02)), 40, 4.0
        if s_ == 4:   # E: push into the band surface
            return Vector((lerp_(1.3, 0.45, u), lerp_(-1.9, -0.6, u), lerp_(1.0, 0.32, u))), Vector((lerp_(0.3, 0.2, u), 0, 0.0)), 42, 3.0
        if s_ == 7:   # H: when you stretch it (wide, pulled out)
            return Vector((0.0, -4.3 + 0.2 * u, 1.9)), Vector((0, 0, -0.1)), 34, 6.0
        if s_ == 11:  # L: let go - snaps back
            return Vector((-0.6 + 0.1 * u, -3.5, 1.8)), Vector((0, 0, -0.1)), 36, 5.5
        if s_ == 13:  # N: stretch one fast
            return Vector((0.5 - 0.1 * u, -4.1, 2.0)), Vector((0, 0, -0.1)), 34, 6.0
        if s_ == 15:  # P: hero orbit, glowing
            a = math.radians(-18 + 10 * u)
            return Vector((4.6 * math.sin(a), -4.6 * math.cos(a), 2.0)), Vector((0, 0, -0.05)), 40, 5.0
        a = math.radians(-8 + 10 * u)   # Q: behind the comment sheet: band up top
        return Vector((4.3 * math.sin(a), -4.3 * math.cos(a), 0.15)), Vector((0, 0, -0.85)), 38, 6.0
    if st == "chains":
        if s_ == 5:   # F: inside the rubber - long chains (slow orbit)
            a = math.radians(-25 + 14 * u)
            return CO + Vector((5.2 * math.sin(a), -5.2 * math.cos(a), 0.6)), CO, 40, 8.0
        if s_ == 6:   # G: closer, tangled like spaghetti
            a = math.radians(20 - 16 * u)
            return CO + Vector((3.4 * math.sin(a), -3.4 * math.cos(a), 1.1 - 0.3 * u)), CO + Vector((0, 0, 0.0)), 40, 6.0
        if s_ == 8:   # I: chains pulled straight (wide, front)
            return CO + Vector((0.4 - 0.4 * u, -5.6 + 0.3 * u, 1.0)), CO, 32, 9.0
        if s_ == 9:   # J: along the lined-up chains (perspective)
            return CO + Vector((-2.6 + 0.4 * u, -3.6 + 0.2 * u, 0.9)), CO + Vector((0.5, 0, 0)), 34, 7.0
        if s_ == 10:  # K: close, glowing hot
            return CO + Vector((0.3 - 0.2 * u, -3.0 + 0.3 * u, 0.5)), CO, 38, 6.0
        a = math.radians(-10 + 12 * u)   # M: tangle back, cool
        return CO + Vector((5.0 * math.sin(a), -5.0 * math.cos(a), 0.7)), CO, 40, 8.0
    # LIPS: 3/4 front of the face, band coming up to the lips
    m_ = LIPS_W()
    return m_ + Vector((1.5 - 0.15 * u, -1.25 + 0.12 * u, 0.25)), m_ + Vector((-0.05, 0, 0.1)), 40, 4.0


def apply(t):
    s_ = seg(t); st = SETOF[s_]
    for nm, objs in SETS.items():
        for o in objs: o.hide_render = (nm != st)
    loc, tgt, lens, fs = cam_pose(t)
    cam.location = Vector(loc); bl.look_at(cam, Vector(tgt)); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length; cam.data.dof.aperture_fstop = fs
    if st == "band": apply_band(t)
    elif st == "chains": apply_chains(t)
    else: apply_lips(t)


def _bandd(): return band_geom(band_state(CUR_T[0])[0])[0]
TRACK_PTS = {"bandc": lambda: Vector((0, 0, 0)), "fingL": lambda: Vector((-_bandd(), 0, 0.15)), "fingR": lambda: Vector((_bandd(), 0, 0.15)),
             "bandL": lambda: Vector((-_bandd() * 0.5, -0.1, 0.1)), "bandR": lambda: Vector((_bandd() * 0.5, -0.1, 0.1)),
             "bandtop": lambda: Vector((0, 0, 0.2)), "chc": lambda: CO.copy(), "chL": lambda: CO + Vector((-2.4, 0, 0)),
             "chR": lambda: CO + Vector((2.4, 0, 0)), "chtop": lambda: CO + Vector((0, 0, 0.6)),
             "lips": lambda: LIPS_W(), "band2": lambda: B2ROOT.matrix_world.translation.copy()}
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
