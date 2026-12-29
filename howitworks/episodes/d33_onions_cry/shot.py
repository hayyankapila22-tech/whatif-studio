"""D33 Blender hero scene — why onions make you cry.
Three sets in one file (only one is visible per shot, the others are hidden):
  MAIN (origin): dark slate counter, end-grain wood board, a half onion lying on its side with its cut face (rings) to the
        camera, a chef's knife rocking down through it, three half-ring slices, a whole golden onion behind; a porcelain head
        leans over the board (open glossy eyes, tear on line 6). Glowing yellow-green gas specks stream from the cut to the eye.
  EYE   (x = +40): macro of one eye: glossy eyeball (iris, pupil, cornea shell) in a porcelain lid opening; gas specks land on
        the cornea, yellow nerve lines light up on the white, the white turns pink, tears pool on the lower lid and a drop rolls.
  CELL  (x = -40): macro slab of onion cells (glassy boxes); each holds a blue bubble (chemical 2) and yellow drops (chemical 1)
        kept apart; a giant blade drops through the slab, broken cells shatter, the two mix into green gas that boils up.
        Line 7 (sharp knife): a thin clean cut, only one column of cells breaks, a few specks.
Frame i -> t = i/30, timed from timings.json. Writes shot/NNNN.png + shot/track.json.
Run: BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py | bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]

# phrase map: 0 cutting an onion shoots a gas | 1 at your eyes. | 2 it's not the smell. | 3 it's the onion's defense. |
# 4 each onion cell keeps two chemicals | 5 locked apart. | 6 your knife breaks the cells, | 7 so they mix into a stinging gas. |
# 8 it drifts up | 9 and hits the nerves in your eyes. | 10 so your eyes make tears | 11 to wash it away. |
# 12 use a really sharp knife: | 13 fewer broken cells, less gas. | 14 goggles or just cry: which are you? | 15 tell me in the comments.
B0 = wt(0, 3) - 0.05; C0 = wt(1, 1) - 0.06; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = wt(4, 2) - 0.06
H0 = p0(6) - 0.08; I0 = p0(7) - 0.06; J0 = p0(8) - 0.08; K0 = p0(9) - 0.06; L0 = p0(10) - 0.08; M0 = p0(11) - 0.06
N0 = p0(12) + 0.02; O0 = p0(13) - 0.06; P0 = p0(14) - 0.08
GOGON = wt(14, 0) - 0.05; BREAKW = kw(6); MIXW = wt(7, 2); NERVEW = kw(9); TEARW = kw(10); WASHW = wt(11, 1); SHARPW = kw(12); CTA0 = p0(15) + 0.05
CUTS = (0.0, B0, C0, D0, E0, F0, G0, H0, I0, J0, K0, L0, M0, N0, O0, P0)
SETOF = ["main", "main", "eye", "main", "main", "main", "cell", "cell", "cell", "main", "eye", "eye", "eye", "main", "cell", "main"]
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
def seg(t): return max(k for k, c in enumerate(CUTS) if c <= t + 1e-6)


sc = bl.reset()
sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.diffuse_bounces = 2; sc.cycles.transparent_max_bounces = 8
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.008, 1)
SETS = {"main": [], "eye": [], "cell": []}
_seen = set(o.name for o in bpy.data.objects)


def collect(name):
    global _seen
    new = [o for o in bpy.data.objects if o.name not in _seen]
    SETS[name] += new; _seen = set(o.name for o in bpy.data.objects)


def link(o):
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    return o


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m, em.inputs["Strength"]


def water_mat(name="water"):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.92, 0.97, 1.0, 1); b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.0; b.inputs["IOR"].default_value = 1.33
    return m


def smooth_all(o):
    for p in o.data.polygons: p.use_smooth = True
    return o


def ico(name, r, m, sub=2, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = bpy.context.object; o.name = name
    smooth_all(o); bl.assign(o, m); return o


def sphere(name, r, m, loc=(0, 0, 0), seg_=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg_, ring_count=seg_ // 2, location=loc); o = bpy.context.object
    o.name = name; smooth_all(o); bl.assign(o, m); return o


def to_mesh(o):
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH"); m = bpy.context.object; m.select_set(False); return m


def boolean(o, cutter, op="DIFFERENCE"):
    m = o.modifiers.new("b", "BOOLEAN"); m.object = cutter; m.operation = op; m.solver = "EXACT"
    try: m.material_mode = "TRANSFER"
    except Exception: pass
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="b"); return o


def tube(name, pts, r, m, res=10):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True
    s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        bp = s.bezier_points[k]; bp.co = Vector(p); bp.handle_left_type = bp.handle_right_type = "AUTO"
    c.resolution_u = res
    o = link(bpy.data.objects.new(name, c)); c.materials.append(m); return o


def lathe(name, prof, m, segs=96):
    me = bpy.data.meshes.new(name); verts = []; faces = []; n = len(prof)
    for s in range(segs):
        a = 2 * math.pi * s / segs
        for (r, z) in prof: verts.append((r * math.cos(a), r * math.sin(a), z))
    for s in range(segs):
        s2 = (s + 1) % segs
        for k in range(n - 1): faces.append((s * n + k, s * n + k + 1, s2 * n + k + 1, s2 * n + k))
    me.from_pydata(verts, [], faces); me.update()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.004)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
    o = link(bpy.data.objects.new(name, me)); bl.assign(o, m); smooth_all(o)
    return o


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


def nodes_of(m):
    nt = m.node_tree; return nt, nt.nodes.new, nt.links.new


def math_(N, L, op, a, b=None, clampit=False):
    n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = clampit
    for k, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[k].default_value = x
        else: L(x, n.inputs[k])
    return n.outputs[0]


# ======================= materials =======================
slate_m = bl.mat_basic("slate", (0.035, 0.038, 0.045), rough=0.45)
bl.mat_noise_bump(slate_m, scale=40.0, strength=0.12)
wood_m = bl.mat_basic("wood", (0.36, 0.2, 0.09), rough=0.5, coat=0.15)
_nt, N, L = nodes_of(wood_m); _wb = _nt.nodes["Principled BSDF"]
_wv = N("ShaderNodeTexWave"); _wv.inputs["Scale"].default_value = 3.0; _wv.inputs["Distortion"].default_value = 6.0
_wv.inputs["Detail"].default_value = 4.0; _wv.wave_type = "BANDS"; _wv.bands_direction = "Y"
_wr = N("ShaderNodeValToRGB"); L(_wv.outputs["Fac"], _wr.inputs[0])
_wr.color_ramp.elements[0].color = (0.2, 0.1, 0.04, 1); _wr.color_ramp.elements[1].color = (0.46, 0.27, 0.12, 1)
L(_wr.outputs[0], _wb.inputs["Base Color"])
_bp = N("ShaderNodeBump"); _bp.inputs["Strength"].default_value = 0.15; L(_wv.outputs["Fac"], _bp.inputs["Height"]); L(_bp.outputs[0], _wb.inputs["Normal"])

skin_on = bl.mat_basic("onionskin", (0.6, 0.32, 0.1), rough=0.42, coat=0.35, sss=0.05)
_nt, N, L = nodes_of(skin_on); _sb = _nt.nodes["Principled BSDF"]
_tc = N("ShaderNodeTexCoord"); _sp = N("ShaderNodeSeparateXYZ"); L(_tc.outputs["Object"], _sp.inputs[0])
_ang = math_(N, L, "ARCTAN2", _sp.outputs[1], _sp.outputs[0])
_st = math_(N, L, "SINE", math_(N, L, "MULTIPLY", _ang, 38.0))
_nz = N("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 18.0; _nz.inputs["Detail"].default_value = 6
_mix = math_(N, L, "ADD", math_(N, L, "MULTIPLY", _st, 0.25), _nz.outputs["Fac"])
_cr = N("ShaderNodeValToRGB"); L(_mix, _cr.inputs[0])
_cr.color_ramp.elements[0].position = 0.15; _cr.color_ramp.elements[0].color = (0.32, 0.13, 0.03, 1)
_cr.color_ramp.elements[1].position = 0.95; _cr.color_ramp.elements[1].color = (0.82, 0.5, 0.18, 1)
L(_cr.outputs[0], _sb.inputs["Base Color"])
_bp = N("ShaderNodeBump"); _bp.inputs["Strength"].default_value = 0.25; L(_mix, _bp.inputs["Height"]); L(_bp.outputs[0], _sb.inputs["Normal"])

# section (cut face) with concentric rings, computed from the onion's own (lathe) coordinates
ring_m = bl.mat_basic("rings", (0.93, 0.9, 0.78), rough=0.12, coat=0.8, sss=0.35, sss_radius=(1.0, 0.9, 0.6))
_nt, N, L = nodes_of(ring_m); _rb = _nt.nodes["Principled BSDF"]
_tc = N("ShaderNodeTexCoord"); _vm = N("ShaderNodeVectorMath"); _vm.operation = "MULTIPLY"; _vm.inputs[1].default_value = (1.0, 1.0, 0.95)
_va = N("ShaderNodeVectorMath"); _va.operation = "SUBTRACT"; _va.inputs[1].default_value = (0, 0, 0.4)
L(_tc.outputs["Object"], _va.inputs[0]); L(_va.outputs[0], _vm.inputs[0])
_ln = N("ShaderNodeVectorMath"); _ln.operation = "LENGTH"; L(_vm.outputs[0], _ln.inputs[0])
_d = _ln.outputs["Value"]
_rs = math_(N, L, "SINE", math_(N, L, "MULTIPLY", _d, 2 * math.pi * 13.0))
_rr = N("ShaderNodeValToRGB"); L(_rs, _rr.inputs[0]); _e = _rr.color_ramp.elements
_e[0].position = 0.72; _e[0].color = (0.97, 0.96, 0.88, 1); _e[1].position = 0.93; _e[1].color = (0.55, 0.6, 0.36, 1)
_edge = N("ShaderNodeMix"); _edge.data_type = "RGBA"
L(math_(N, L, "GREATER_THAN", _d, 0.425), _edge.inputs["Factor"]); L(_rr.outputs[0], _edge.inputs[6]); _edge.inputs[7].default_value = (0.62, 0.32, 0.1, 1)
L(_edge.outputs[2], _rb.inputs["Base Color"])
_bp = N("ShaderNodeBump"); _bp.inputs["Strength"].default_value = 0.35; _bp.inputs["Distance"].default_value = 0.01
L(_rs, _bp.inputs["Height"]); L(_bp.outputs[0], _rb.inputs["Normal"])

steel_m = bl.mat_basic("steel", (0.8, 0.81, 0.83), rough=0.16, metal=1.0)
bl.mat_noise_bump(steel_m, scale=400.0, strength=0.03)
handle_m = bl.mat_basic("handle", (0.02, 0.02, 0.022), rough=0.35, coat=0.6)
rivet_m = bl.mat_basic("rivet", (0.75, 0.75, 0.77), rough=0.2, metal=1.0)
porc_m = bl.mat_basic("porcelain", (0.88, 0.86, 0.84), rough=0.25, coat=1.0, sss=0.08, sss_radius=(1.0, 0.7, 0.5))
water_m = water_mat()
gas_m, GAS_S = emit_mat("gas", (0.42, 1.0, 0.06), 3.0)
nerve_m, NERVE_S = emit_mat("nerve", (1.0, 0.78, 0.1), 0.0)

# eyeball: sclera (pink when irritated) / iris / pupil from the object's own coordinates (+Z = looking direction)
eye_m = bpy.data.materials.new("eyeball"); eye_m.use_nodes = True
_nt, N, L = nodes_of(eye_m); _eb = _nt.nodes["Principled BSDF"]
_eb.inputs["Roughness"].default_value = 0.15; _eb.inputs["Coat Weight"].default_value = 1.0; _eb.inputs["Coat Roughness"].default_value = 0.02
_eb.inputs["Subsurface Weight"].default_value = 0.1
_tc = N("ShaderNodeTexCoord"); _sp = N("ShaderNodeSeparateXYZ"); L(_tc.outputs["Object"], _sp.inputs[0])
_rxy = math_(N, L, "SQRT", math_(N, L, "ADD", math_(N, L, "MULTIPLY", _sp.outputs[0], _sp.outputs[0]), math_(N, L, "MULTIPLY", _sp.outputs[1], _sp.outputs[1])))
_front = math_(N, L, "GREATER_THAN", _sp.outputs[2], 0.0)
_ir = N("ShaderNodeValToRGB"); L(_rxy, _ir.inputs[0]); _e = _ir.color_ramp.elements
_e[0].position = 0.16; _e[0].color = (0.005, 0.005, 0.006, 1); _e[1].position = 0.43; _e[1].color = (0.03, 0.05, 0.05, 1)
for pos, colr in ((0.185, (0.06, 0.2, 0.22)), (0.3, (0.16, 0.42, 0.4)), (0.4, (0.1, 0.26, 0.26)), (0.455, (0.86, 0.84, 0.82))):
    _x = _e.new(pos); _x.color = (*colr, 1)
_e[-1].position = 0.43
IRR_V = N("ShaderNodeValue"); IRR_V.outputs[0].default_value = 0.0
_vn = N("ShaderNodeTexNoise"); _vn.inputs["Scale"].default_value = 9.0; _vn.inputs["Detail"].default_value = 10; _vn.inputs["Roughness"].default_value = 0.7
_vr = N("ShaderNodeValToRGB"); L(_vn.outputs["Fac"], _vr.inputs[0]); _vr.color_ramp.elements[0].position = 0.5
_vr.color_ramp.elements[0].color = (0.9, 0.88, 0.86, 1); _vr.color_ramp.elements[1].position = 0.62; _vr.color_ramp.elements[1].color = (0.85, 0.28, 0.26, 1)
_scl = N("ShaderNodeMix"); _scl.data_type = "RGBA"; _scl.inputs[6].default_value = (0.9, 0.88, 0.86, 1); L(_vr.outputs[0], _scl.inputs[7])
L(math_(N, L, "MULTIPLY", IRR_V.outputs[0], 0.9), _scl.inputs["Factor"])
_isIris = math_(N, L, "MULTIPLY", _front, math_(N, L, "LESS_THAN", _rxy, 0.46))
_fin = N("ShaderNodeMix"); _fin.data_type = "RGBA"; L(_isIris, _fin.inputs["Factor"]); L(_scl.outputs[2], _fin.inputs[6]); L(_ir.outputs[0], _fin.inputs[7])
L(_fin.outputs[2], _eb.inputs["Base Color"])
IRR_IN = IRR_V.outputs[0]
cornea_m = bl.mat_glass("cornea", (1.0, 1.0, 1.0), 0.0)
_cb = cornea_m.node_tree.nodes["Principled BSDF"]; _cb.inputs["IOR"].default_value = 1.37

# ======================= MAIN set =======================
slab = bl.box("counter", (0, 0.5, -0.22), (16, 12, 0.2), 0.0); bl.assign(slab, slate_m)
BOARD = bl.box("board", (0, 0.1, -0.06), (3.6, 2.4, 0.12), 0.03); bl.assign(BOARD, wood_m)
OPROF = [(0.001, 0.0), (0.12, 0.01), (0.25, 0.05), (0.36, 0.13), (0.43, 0.25), (0.46, 0.38), (0.45, 0.5), (0.4, 0.62),
         (0.3, 0.74), (0.18, 0.84), (0.08, 0.92), (0.035, 1.0), (0.02, 1.06), (0.001, 1.08)]
OC = 0.38                                        # bulb centre along the axis (lathe z)


def onion_solid(name, scale_=1.0):
    o = lathe(name, [(r * scale_, z * scale_) for (r, z) in OPROF], skin_on, segs=160)
    o.data.materials.append(ring_m)
    return o


# half onion lying on its side, axis along x, cut face toward the camera (-y)
HALF = onion_solid("half")
HALF.rotation_euler = (0, math.pi / 2, 0); HALF.location = (-0.55, 0.15, 0.38)
bpy.context.view_layer.update()
_cut = bl.box("halfcut", (0, 0.15 - 5, 0), (20, 10, 20), 0); bl.assign(_cut, ring_m)
boolean(HALF, _cut); bpy.data.objects.remove(_cut)
CUTX = -0.08                                     # the knife slices here (x), across the half onion
# three half-ring slices lying flat in front-right
for k, (x_, y_, rz) in enumerate(((0.72, -0.55, 0.25), (1.05, -0.35, -0.3), (0.85, -0.05, 0.1))):
    s_ = onion_solid(f"slice{k}")
    s_.rotation_euler = (0, math.pi / 2, 0); s_.location = (-0.55, 0.15, 0.38)
    bpy.context.view_layer.update()
    xi = 0.25 + 0.07 * k
    cb = bl.box("sl_c", (xi, 0, 0), (0.06, 10, 10), 0); bl.assign(cb, ring_m); boolean(s_, cb, "INTERSECT"); bpy.data.objects.remove(cb)
    cb = bl.box("sl_c2", (0, 0.15 - 5, 0), (20, 10, 20), 0); bl.assign(cb, ring_m); boolean(s_, cb); bpy.data.objects.remove(cb)
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = s_; s_.select_set(True)
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    s_.matrix_world = Matrix.Translation((x_, y_, 0.03)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation(-s_.location) @ s_.matrix_world
# whole onion (line 2 "defense")
WHOLE = onion_solid("whole", 1.05); WHOLE.location = (-1.15, 0.85, 0.0); WHOLE.rotation_euler = (0.08, -0.12, 0.5)
WHOLEC = Vector((-1.15, 0.85, 0.42))
# chef's knife: blade profile (x along the length, z up), extruded thin; length runs along +y (handle at the back)
bprof = [(0, 0.45), (1.4, 0.45), (1.8, 0.38), (2.1, 0.22), (2.24, 0.08), (2.1, 0.05), (1.8, 0.015), (1.2, 0.0), (0, 0.0)]
me = bpy.data.meshes.new("blade"); me.from_pydata([(x, 0, z) for (x, z) in bprof], [], [list(range(len(bprof)))]); me.update()
BLADE = link(bpy.data.objects.new("blade", me)); bl.assign(BLADE, steel_m)
so = BLADE.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.018; so.offset = 0
bv = BLADE.modifiers.new("bev", "BEVEL"); bv.width = 0.006; bv.segments = 2
KNIFE = link(bpy.data.objects.new("knife", None))
BLADE.parent = KNIFE; BLADE.location = (0, 0, 0)
hd = bl.box("handle", (-0.48, 0, 0.24), (0.95, 0.075, 0.2), 0.035); bl.assign(hd, handle_m); hd.parent = KNIFE
bo = bl.box("bolster", (-0.03, 0, 0.25), (0.08, 0.06, 0.4), 0.02); bl.assign(bo, rivet_m); bo.parent = KNIFE
for k in range(3):
    rv = bl.cylinder(f"rivet{k}", (-0.2 - 0.27 * k, 0, 0.24), 0.022, 0.08, rot=(math.pi / 2, 0, 0), verts=20); bl.assign(rv, rivet_m); rv.parent = KNIFE
KTIP_L = Vector((2.24, 0, 0.08)); KEDGE_L = Vector((1.1, 0, 0.0))

# porcelain head (built facing +x, z up), leaning over the board, facing the camera (-y) and looking down
HEAD = link(bpy.data.objects.new("head_root", None))
mb = bpy.data.metaballs.new("head"); mb.resolution = 0.03; mb.render_resolution = 0.014; mb.threshold = 0.6
mb.materials.append(porc_m)


def mball(m_, co, r, kind="BALL", a=None, b=None, sx=1, sy=1, sz=1, neg=False):
    e = m_.elements.new(type=kind); e.radius = r; e.use_negative = neg
    if co is not None: e.co = co
    if kind == "CAPSULE":
        d = Vector(b) - Vector(a); e.co = (Vector(a) + Vector(b)) / 2; e.size_x = d.length / 2
        e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
    if kind == "ELLIPSOID": e.size_x, e.size_y, e.size_z = sx, sy, sz
    return e


mball(mb, (-0.05, 0, 0.16), 0.86, "ELLIPSOID", sx=0.95, sy=0.8, sz=0.9)
mball(mb, (0.22, 0, -0.1), 0.6, "ELLIPSOID", sx=0.8, sy=0.85, sz=1.0)
mball(mb, (0.27, 0, -0.42), 0.32, "ELLIPSOID", sx=1.0, sy=1.3, sz=0.8)
mball(mb, (0.36, 0, 0.12), 0.16, "ELLIPSOID", sx=0.6, sy=1.9, sz=0.45)
mball(mb, None, 0.12, "CAPSULE", a=(0.44, 0, 0.05), b=(0.6, 0, -0.13))
mball(mb, (0.61, 0, -0.15), 0.125)
for s_ in (-1, 1):
    mball(mb, (0.53, 0.085 * s_, -0.19), 0.085)
    mball(mb, (-0.06, 0.44 * s_, -0.02), 0.13, "ELLIPSOID", sx=0.6, sy=0.4, sz=1.2)
mball(mb, None, 0.32, "CAPSULE", a=(-0.08, 0, -0.5), b=(-0.1, 0, -0.85))
mball(mb, (-0.12, 0, -1.22), 0.98, "ELLIPSOID", sx=0.55, sy=1.55, sz=0.45)
head = link(bpy.data.objects.new("head", mb)); head = to_mesh(head); head.name = "head_full"; smooth_all(head)
bpy.context.view_layer.update()


def hit(o, origin, d):
    ok, loc, nrm, _ = o.ray_cast(Vector(origin), Vector(d).normalized())
    return (Vector(loc), Vector(nrm)) if ok else (Vector(origin), Vector((0, 0, -1)))


EYES = []
for s_ in (-1, 1):
    p, n = hit(head, (0.1, s_ * 0.155, 0.03), (1, 0.18 * s_, 0)); EYES.append((p, n))
# tear path down the cheek of the eye on the camera's right side (head's -y side -> after the yaw it is screen-left; pick both)
TEARPATHS = []
for s_ in (-1, 1):
    pts = []
    for k in range(9):
        p, n = hit(head, (0.05, s_ * (0.16 + 0.008 * k), 0.0 - 0.07 * k), (1, 0.18 * s_, 0)); pts.append(p + n * 0.012)
    TEARPATHS.append(polyline([tuple(v) for v in pts], 80))
EYEBALLS = []
for k, (p, n) in enumerate(EYES):
    ctr = p - n * 0.062
    sk = sphere(f"sock{k}", 0.076, porc_m, loc=tuple(ctr)); boolean(head, sk); bpy.data.objects.remove(sk)
for k, (p, n) in enumerate(EYES):
    ctr = p - n * 0.062
    e_ = sphere(f"eyeball{k}", 1.0, eye_m, loc=tuple(ctr), seg_=48); e_.scale = (0.07, 0.07, 0.07)
    d_ = n.copy(); d_.z -= 0.35; d_.normalize()                      # looking down at the board
    e_.rotation_euler = d_.to_track_quat("Z", "Y").to_euler()
    c_ = sphere(f"corn{k}", 1.0, cornea_m, loc=tuple(ctr), seg_=48); c_.scale = (0.073, 0.073, 0.073)
    e_.parent = HEAD; c_.parent = HEAD; EYEBALLS.append(e_)
smooth_all(head); head.parent = HEAD
tear_m = water_mat("tearwater"); _tb = tear_m.node_tree.nodes["Principled BSDF"]; _tb.inputs["Base Color"].default_value = (0.7, 0.88, 1.0, 1)
_tb.inputs["Emission Color"].default_value = (0.45, 0.8, 1.0, 1); _tb.inputs["Emission Strength"].default_value = 0.5
TEAR = sphere("tear", 1.0, tear_m, seg_=32); TEAR.parent = HEAD
bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=1.0, depth=1.0); TRAIL = bpy.context.object; smooth_all(TRAIL)
bl.assign(TRAIL, water_m); TRAIL.parent = HEAD
# goggles (CTA): two glass lenses with black rims + a strap, parented to the head; snapped on at "goggles"
gglass_m = bl.mat_glass("goggleglass", (0.7, 0.9, 1.0), 0.02)
rubber_m = bl.mat_basic("rubber", (0.02, 0.025, 0.03), rough=0.4, coat=0.5)
GOG = link(bpy.data.objects.new("gog", None)); GOG.parent = HEAD; GOGOBJS = []
GC = (EYES[0][0] + EYES[1][0]) / 2 + Vector((0.07, 0, 0))
GOG.location = GC
for k, (p, n) in enumerate(EYES):
    lc = p + n * 0.05 - GC
    rot = n.to_track_quat("Z", "Y").to_euler()
    ln = bl.cylinder(f"lens{k}", tuple(lc), 0.11, 0.035, rot=tuple(rot), verts=48); bl.assign(ln, gglass_m); ln.parent = GOG
    bpy.ops.mesh.primitive_torus_add(major_radius=0.115, minor_radius=0.022, location=tuple(lc), rotation=tuple(rot)); rim = bpy.context.object
    smooth_all(rim); bl.assign(rim, rubber_m); rim.parent = GOG; GOGOBJS += [ln, rim]
bpy.ops.mesh.primitive_torus_add(major_radius=0.6, minor_radius=0.028, location=tuple(Vector((-0.08, 0, 0.05)) - GC)); stp = bpy.context.object
stp.scale = (0.74, 0.8, 1.0); smooth_all(stp); bl.assign(stp, rubber_m); stp.parent = GOG; GOGOBJS.append(stp)
br_ = bl.box("bridge", (0, 0, 0), (0.03, 0.12, 0.03), 0.01); bl.assign(br_, rubber_m); br_.parent = GOG; br_.location = (0.0, 0, 0); GOGOBJS.append(br_)
HEAD.location = (0.1, 2.3, 1.95); HEAD.rotation_euler = (0, math.radians(16), -math.pi / 2); HEAD.scale = (1.8, 1.8, 1.8)
bpy.context.view_layer.update()
HEADOBJS = [o for o in bpy.data.objects if o.parent is HEAD and o is not GOG and o not in GOGOBJS] + [head]
EYEW = [HEAD.matrix_world @ (p - n * 0.0) for (p, n) in EYES]
NOSEW = HEAD.matrix_world @ Vector((0.62, 0, -0.15))
# gas specks (main): rising from the knife cut to the eye on screen-right
NG = 46
rg = random.Random(5)
GASP = []
for k in range(NG):
    o = ico(f"g{k}", rg.uniform(0.012, 0.026), gas_m, 2); GASP.append((o, rg.random(), rg.uniform(-1, 1), rg.uniform(-1, 1), rg.uniform(0.7, 1.3)))

# main lights
bl.area_light((2.6, -2.8, 3.6), (0, 0.3, 0.4), 420, 2.5, (1.0, 0.93, 0.84))            # warm soft key, front right
bl.area_light((-2.8, 2.6, 2.6), (0, 0.3, 0.6), 520, 1.2, (0.55, 0.72, 1.0))            # cool rim back left
bl.area_light((2.5, 3.0, 2.0), (0, 0.6, 1.2), 260, 1.0, (1.0, 0.72, 0.45))             # warm rim back right (head + onion edges)
bl.area_light((-2.5, -3.0, 0.8), (0, 0, 0.3), 60, 3.0, (0.7, 0.8, 1.0))                # fill
collect("main")

# ======================= EYE set (macro) =======================
EO = Vector((40, 0, 0))
face = sphere("face", 1.45, porc_m, loc=tuple(EO + Vector((0, 0.5, 0.05))), seg_=96)
cu = sphere("almond", 1.0, porc_m, loc=tuple(EO + Vector((0, -0.6, 0.0))), seg_=64); cu.scale = (1.0, 1.2, 0.56)
cu.rotation_euler = (0, math.radians(-6), 0); bpy.context.view_layer.update(); boolean(face, cu); bpy.data.objects.remove(cu)
smooth_all(face)
sk = sphere("socket", 1.04, porc_m, loc=tuple(EO), seg_=64); boolean(face, sk); bpy.data.objects.remove(sk); smooth_all(face)
brow = sphere("brow", 1.0, porc_m, loc=tuple(EO + Vector((0.1, -0.15, 1.05))), seg_=48); brow.scale = (1.5, 0.75, 0.42)
MEYE = sphere("meye", 1.0, eye_m, loc=tuple(EO), seg_=96); MEYE.rotation_euler = Vector((0.08, -1, -0.05)).to_track_quat("Z", "Y").to_euler()
MCOR = sphere("mcor", 1.025, cornea_m, loc=tuple(EO), seg_=96)
# nerve lines on the white (surface curves)
NERVES = []
rn = random.Random(7)
for k in range(7):
    a0 = 2 * math.pi * k / 7 + rn.uniform(-0.2, 0.2); pts = []
    for j in range(6):
        th = 0.5 + 0.13 * j; ph = a0 + 0.12 * math.sin(j * 1.7 + k)
        d_ = Vector((math.sin(th) * math.cos(ph), -math.cos(th), math.sin(th) * math.sin(ph)))
        pts.append(tuple(EO + d_ * 1.012))
    NERVES.append(tube(f"nerve{k}", pts, 0.012, nerve_m))
# tear pool on the lower lid: a water tube along the lid edge + a drop that rolls down the cheek
lid_pts = []
for j in range(9):
    x_ = -0.75 + 0.1875 * j; z_ = -0.6 + 0.12 * (x_ ** 2)
    y_ = -math.sqrt(max(0.02, 1.05 ** 2 - x_ ** 2 - z_ ** 2))
    lid_pts.append(tuple(EO + Vector((x_, y_, z_))))
POOL = tube("pool", lid_pts, 0.04, tear_m)
bpy.context.view_layer.update()
DROP_PTS = []
for k in range(10):
    _mw = face.matrix_world; p, n = hit(face, _mw.inverted() @ (EO + Vector((0.15, -3.0, -0.52 - 0.13 * k))), (0, 1, 0))
    p = _mw @ p; n = (_mw.to_3x3() @ n).normalized(); DROP_PTS.append(tuple(p + n * 0.05))
    print("[bl] drop pt", tuple(round(v, 2) for v in p), flush=True)
DROP_PTS = [tuple(EO + Vector((0.15, -0.98, -0.6)))] + [q for q in DROP_PTS if EO.y - 2.0 < q[1] < EO.y - 0.3]
DROP_PL = polyline(DROP_PTS, 80)
_sw = [tuple(EO + Vector((0.05 + 0.03 * k, -math.sqrt(max(0.05, 1.13 ** 2 - (0.05 + 0.03 * k) ** 2 - z_ ** 2)), z_))) for k, z_ in enumerate((0.55, 0.3, 0.05, -0.2, -0.45))]
SWEEP_PL = polyline(_sw + DROP_PTS[1:], 120)
MDROP = sphere("mdrop", 1.0, tear_m, seg_=40)
MDROPS = [(sphere(f"mdrop{k}", 1.0, tear_m, seg_=32), x0_, ph) for k, (x0_, ph) in enumerate(((-0.35, 0.0), (0.4, 0.2), (-0.05, 0.35)))]
NGM = 30
MGAS = []
for k in range(NGM):
    o = ico(f"mg{k}", rg.uniform(0.025, 0.05), gas_m, 2); MGAS.append((o, rg.random(), rg.uniform(-1, 1), rg.uniform(-1, 1)))
bl.area_light(tuple(EO + Vector((2.0, -3.0, 2.4))), tuple(EO), 380, 2.0, (1.0, 0.94, 0.86))
bl.area_light(tuple(EO + Vector((-2.6, -1.0, 1.6))), tuple(EO), 120, 1.0, (0.6, 0.75, 1.0))
bl.area_light(tuple(EO + Vector((0.5, -2.5, -2.4))), tuple(EO), 90, 2.0, (1.0, 0.8, 0.7))
collect("eye")

# ======================= CELL set (macro) =======================
CO = Vector((-40, 0, 0))
cellw_m = bl.mat_basic("cellwall", (0.96, 0.93, 0.8), rough=0.12, coat=0.6)
_cwb = cellw_m.node_tree.nodes["Principled BSDF"]; _cwb.inputs["Transmission Weight"].default_value = 0.88; _cwb.inputs["IOR"].default_value = 1.3
blue_m = bl.mat_basic("chem2", (0.1, 0.35, 1.0), rough=0.1, coat=1.0, emit=(0.1, 0.4, 1.0), emit_str=1.2)
BLUE_S = blue_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
yel_m = bl.mat_basic("chem1", (1.0, 0.7, 0.05), rough=0.15, coat=1.0, emit=(1.0, 0.6, 0.05), emit_str=1.5)
YEL_S = yel_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
shard_m = cellw_m
memb_m = bl.mat_basic("membrane", (0.85, 0.95, 1.0), rough=0.05, coat=1.0, emit=(0.6, 0.9, 1.0), emit_str=2.2)
NX, NZ, NY = 7, 3, 2; CS = 0.56
CELLS = {}
rc = random.Random(3)
for ix in range(NX):
    for iz in range(NZ):
        for iy in range(NY):
            ctr = CO + Vector(((ix - (NX - 1) / 2) * CS, iy * CS, (iz - (NZ - 1) / 2) * CS))
            w_ = bl.box(f"cell{ix}_{iz}_{iy}", tuple(ctr), (CS * 0.92, CS * 0.92, CS * 0.88), 0.06); bl.assign(w_, cellw_m)
            b_ = ico(f"vac{ix}_{iz}_{iy}", 0.11, blue_m, 3, loc=tuple(ctr + Vector((0.12 + rc.uniform(-0.02, 0.02), 0, rc.uniform(-0.03, 0.03)))))
            mem = bl.box(f"mem{ix}_{iz}_{iy}", tuple(ctr + Vector((-0.02, 0, 0))), (0.028, CS * 0.8, CS * 0.78), 0.006); bl.assign(mem, memb_m)
            ys = []
            for j in range(5):
                pp = ctr + Vector((-0.13 + rc.uniform(-0.05, 0.05), rc.uniform(-0.1, 0.1), -0.16 + 0.08 * j + rc.uniform(-0.02, 0.02)))
                ys.append((ico(f"y{ix}_{iz}_{iy}_{j}", 0.035, yel_m, 2, loc=tuple(pp)), pp.copy()))
            sh = []
            for j in range(5):
                o = bl.box(f"sh{ix}_{iz}_{iy}_{j}", tuple(ctr), (0.22, 0.02, 0.18), 0.005); bl.assign(o, shard_m); o.hide_render = True
                sh.append((o, Vector((rc.uniform(-1, 1), rc.uniform(-1, 0.3), rc.uniform(-0.6, 1))).normalized(), Vector((rc.uniform(-4, 4) for _ in range(3)))))
            CELLS[(ix, iz, iy)] = dict(ctr=ctr, wall=w_, mem=mem, vac=b_, vac0=b_.location.copy(), ys=ys, sh=sh)
# big blade (macro)
mb_me = bpy.data.meshes.new("mblade")
mprof = [(-3.0, 0.0), (3.0, 0.0), (3.0, 2.6), (-3.0, 2.6)]
mb_me.from_pydata([(x, 0, z) for (x, z) in mprof], [], [[0, 1, 2, 3]]); mb_me.update()
mbl_m = bl.mat_basic("msteel", (0.5, 0.52, 0.55), rough=0.28, metal=1.0)
MBLADE = link(bpy.data.objects.new("mblade", mb_me)); bl.assign(MBLADE, mbl_m)
so = MBLADE.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.06; so.offset = 0
bv = MBLADE.modifiers.new("bev", "BEVEL"); bv.width = 0.028; bv.segments = 3
MBLADE.rotation_euler = (0, 0, math.pi / 2)     # blade plane = yz (cuts across x)
NGC = 70
CGAS = []
for k in range(NGC):
    o = ico(f"cg{k}", rg.uniform(0.03, 0.06), gas_m, 2); CGAS.append((o, rg.random(), rg.uniform(-1, 1), rg.uniform(-1, 1), rg.uniform(0.7, 1.3)))
bl.area_light(tuple(CO + Vector((2.5, -3.5, 3.0))), tuple(CO), 520, 3.0, (1.0, 0.94, 0.86))
bl.area_light(tuple(CO + Vector((-3.0, 2.5, 2.0))), tuple(CO), 520, 1.5, (0.55, 0.75, 1.0))
bl.area_light(tuple(CO + Vector((0.0, 3.0, -1.0))), tuple(CO), 260, 3.0, (1.0, 0.7, 0.4))
backd = bl.box("cellbg", tuple(CO + Vector((0, 4.0, 0))), (30, 0.1, 20), 0); bl.assign(backd, slate_m)
collect("cell")

for L_ in [o for o in bpy.data.objects if o.type == "LIGHT"]:
    try: L_.visible_camera = False; L_.visible_glossy = True
    except Exception: pass
cam = bl.camera((0, -6, 2), (0, 0, 0.4), lens=40); cam.data.dof.use_dof = True; sc.camera = cam

# ======================= animation =======================
CUTP = Vector((CUTX, 0.1, 0.8))                   # where the gas leaves the onion (top of the cut)
EYE_R = EYEW[0] if EYEW[0].x > EYEW[1].x else EYEW[1]
EYE_L = EYEW[1] if EYE_R is EYEW[0] else EYEW[0]
RINGC = Vector((-0.2, 0.15 - 0.002, 0.38))        # centre of the cut face (front)
GASPATH = polyline([tuple(CUTP), tuple(CUTP + Vector((0.15, 0.2, 0.5))), tuple(CUTP.lerp(EYE_R, 0.5) + Vector((0.25, -0.2, 0.1))),
                    tuple(EYE_R + Vector((0.12, -0.35, -0.12))), tuple(EYE_R + Vector((0.0, -0.04, 0.0)))], 160)


def knife_pose(t):
    """rocking chef cut through the half onion at x = CUTX (blade plane = yz); returns world matrix"""
    s_ = seg(t)
    if SETOF[s_] != "main": return None
    w = 2 * math.pi / 0.9
    lift = 0.5 + 0.5 * math.cos(w * t + 1.3)               # 1 = up, 0 = down (frame 0 = mid-stroke, going down)
    if s_ == 5: lift = 3.0                                # F: knife lifted out of the shot
    if s_ == 13:                                          # line 7 hero: one slow clean stroke
        u = ease(prog(t, N0, O0 - N0)); lift = 1 - u
    z = 0.06 + 0.75 * lift; pitch = -0.18 * lift
    M = Matrix.Translation((CUTX, -1.0, z)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Rotation(pitch, 4, "Y")
    return M


def gas_amount(t):
    s_ = seg(t)
    return {0: 1.0, 1: 1.0, 3: 0.7, 4: 0.0, 5: 0.25, 9: 1.0, 12: 0.4, 13: 0.15, 15: 0.6}.get(s_, 0.0)


def cam_pose(t):
    s_ = seg(t); c0 = CUTS[s_]; c1 = CUTS[s_ + 1] if s_ + 1 < len(CUTS) else DUR; u = ease(prog(t, c0, c1 - c0))
    if s_ == 0:   # A: low 3/4 front-right: the knife through the onion, gas spraying
        return vlerp((1.55, -2.55, 0.95), (1.3, -2.25, 0.9), u), Vector((CUTX - 0.1, 0.1, 0.55)), 42, 5.0
    if s_ == 1:   # B: tilt up: gas stream rising into the face
        return vlerp((1.6, -3.9, 0.9), (1.5, -3.7, 1.35), u), vlerp((0.1, 0.4, 0.9), (0.15, 0.9, 1.5), u), 30, 9.0
    if s_ == 3:   # D: not the smell: head 3/4 close, nose + eye, specks passing
        return vlerp((1.9, -1.4, 2.0), (1.7, -1.2, 1.95), u), NOSEW.lerp(EYE_R, 0.5) + Vector((0, 0, -0.05)), 40, 5.0
    if s_ == 4:   # E: the whole onion (defense): slow orbit
        a = -0.75 + 0.28 * u; r = 2.1
        return WHOLEC + Vector((r * math.sin(a), -r * math.cos(a), 0.55 - 0.1 * u)), WHOLEC + Vector((0, 0, -0.03)), 44, 22.0
    if s_ == 5:   # F: push into the cut face (rings)
        return vlerp(RINGC + Vector((0.05, -1.7, 0.12)), RINGC + Vector((0.02, -1.0, 0.05)), ein(u) * 0.7 + u * 0.3), RINGC, 45, 10.0
    if s_ == 9:   # J: wide: plume from the board up to the face
        return vlerp((0.6, -5.6, 1.4), (0.6, -5.2, 1.55), u), Vector((0.2, 0.6, 1.25)), 30, 11.0
    if s_ == 12:  # M: eye macro: tears flood the lower eye and wash the gas specks down and away
        return vlerp(EO + Vector((-0.35, -3.7, -0.2)), EO + Vector((-0.3, -3.3, -0.3)), u), EO + Vector((0, 0, -0.3)), 48, 8.0
    if s_ == 13:  # N: knife hero, one clean stroke
        return vlerp((1.9, -2.0, 0.7), (1.7, -1.8, 0.72), u), Vector((CUTX, -0.35, 0.45)), 40, 6.0
    if s_ == 15:  # P: hero wide (CTA)
        return vlerp((1.2, -4.6, 1.45), (1.1, -4.3, 1.5), u), Vector((0.1, 0.5, 1.0)), 32, 10.0
    if s_ == 2:   # C: eye macro, gas lands, watering starts
        return vlerp(EO + Vector((0.5, -4.6, 0.3)), EO + Vector((0.35, -4.0, 0.2)), u), EO + Vector((0, 0, -0.05)), 50, 8.0
    if s_ == 10:  # K: eye macro, nerves light up
        return vlerp(EO + Vector((-0.9, -4.3, 0.6)), EO + Vector((-0.7, -3.9, 0.5)), u), EO, 46, 8.0
    if s_ == 11:  # L: eye macro low: tears pool + a drop rolls
        return vlerp(EO + Vector((0.6, -4.0, -0.6)), EO + Vector((0.5, -3.6, -0.75)), u), EO + Vector((0, 0, -0.5)), 46, 8.0
    if s_ == 6:   # G: cell slab, front, two chemicals apart
        return vlerp(CO + Vector((0.8, -4.6, 1.6)), CO + Vector((0.5, -4.0, 1.35)), u), CO + Vector((0, 0.2, 0.0)), 40, 9.0
    if s_ == 7:   # H: the blade drops through the slab
        return vlerp(CO + Vector((1.5, -4.2, 1.2)), CO + Vector((1.3, -3.8, 1.1)), u), CO + Vector((0, 0.2, 0.1)), 38, 9.0
    if s_ == 8:   # I: signature: they mix into gas that boils up (low)
        return vlerp(CO + Vector((-1.4, -3.9, 0.3)), CO + Vector((-1.0, -3.5, 0.55)), u), CO + Vector((0.0, 0.2, 0.75)), 34, 10.0
    # O: sharp knife: a thin clean cut
    return vlerp(CO + Vector((1.2, -4.3, 1.4)), CO + Vector((1.0, -3.9, 1.3)), u), CO + Vector((0, 0.2, 0.0)), 40, 9.0


def broken(ix, s_):
    if s_ in (7, 8): return ix in (2, 3, 4)
    if s_ == 14: return ix == 3
    return False


def apply(t):
    s_ = seg(t); st = SETOF[s_]
    for nm, objs in SETS.items():
        for o in objs: o.hide_render = (nm != st) or o.get("off", False)
    loc, tgt, lens, fs = cam_pose(t)
    cam.location = Vector(loc); bl.look_at(cam, Vector(tgt)); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(tgt) - Vector(loc)).length; cam.data.dof.aperture_fstop = fs
    GAS_S.default_value = 3.2 * (1 + 0.15 * math.sin(t * 11))
    if st == "main":
        M = knife_pose(t); KNIFE.matrix_world = M
        for o in HEADOBJS: o.hide_render = (s_ == 0) or o.get("off", False)
        GOG.hide_render = True
        for o in GOGOBJS: o.hide_render = not (s_ == 15 and t >= GOGON)
        if s_ == 15:
            gs = 0.0001 + eout(prog(t, GOGON, 0.25)) * (1 + 0.12 * math.sin(math.pi * prog(t, GOGON + 0.15, 0.2)))
            GOG.scale = (gs, gs, gs)
        amt = gas_amount(t)
        for k, (o, ph, a1, a2, sp) in enumerate(GASP):
            u = (t * 0.42 * sp + ph) % 1.0
            on = k < int(NG * amt)
            o.hide_render = not on
            if not on: continue
            p = along(GASPATH, u) + Vector((0.12 * a1 * math.sin(t * 2 + k), 0.1 * a2, 0.08 * math.cos(t * 1.7 + k))) * (0.4 + u)
            if s_ == 15 and t >= GOGON and u > 0.82:
                q = along(GASPATH, 0.82); p = q + Vector((0.9 * a1, -1.1 - 0.4 * a2, 0.5 + 0.3 * a1)) * (u - 0.82) * 2.2
            o.location = p; s2 = math.sin(math.pi * u) ** 0.5; o.scale = (s2, s2, s2)
        # tears: line 6 (L/M) + CTA
        tu = prog(t, TEARW - 0.2, 1.6) if t < N0 else (prog(t, P0, 2.5) if t >= P0 else 0.0)
        TEAR.hide_render = tu <= 0; TRAIL.hide_render = True
        if tu > 0:
            pl = TEARPATHS[0] if (HEAD.matrix_world @ along(TEARPATHS[0], 0)).x > (HEAD.matrix_world @ along(TEARPATHS[1], 0)).x else TEARPATHS[1]
            p = along(pl, ease(tu) * 0.9); r = 0.03 + 0.01 * (1 - tu)
            TEAR.location = p; TEAR.scale = (r, r, r * 1.25)
            p0_ = along(pl, 0.0); d = p - p0_
            if d.length > 1e-3:
                TRAIL.location = (p + p0_) / 2; TRAIL.scale = (0.009, 0.009, d.length / 2)
                TRAIL.rotation_euler = d.normalized().to_track_quat("Z", "Y").to_euler()
        irr = 0.0
        for e_ in EYEBALLS: pass
        IRR_IN.default_value = 0.35 if t >= C0 else 0.0
    elif st == "eye":
        irr = 0.25 if s_ == 2 else (0.25 + 0.6 * ease(prog(t, NERVEW - 0.2, 0.8)) if s_ == 10 else 0.85)
        IRR_IN.default_value = irr
        for o_ in NERVES: o_.hide_render = s_ == 2 or (s_ == 10 and t < NERVEW - 0.15)
        NERVE_S.default_value = (0.0 if s_ == 2 else (6.0 * eout(prog(t, NERVEW - 0.15, 0.35)) if s_ == 10 else (2.0 if s_ == 11 else 2.0 * (1 - prog(t, M0, 0.9))))) * (1 + 0.25 * math.sin(t * 14))
        for k, (o, ph, a1, a2) in enumerate(MGAS):
            on = s_ in (2, 10, 12)
            o.hide_render = not on
            if not on: continue
            u = (t * 0.55 + ph) % 1.0
            d_ = Vector((0.55 * a1, -1.0, 0.45 * a2)).normalized()
            p = EO + d_ * (1.06 + 2.6 * (1 - u)) + Vector((0, 0, -0.8 * (1 - u)))
            s2 = min(1.0, 3 * (1 - u)) ** 0.5
            if s_ == 12:                                   # specks sit on the eye, then slide down with the tears and fade
                w = ease(prog(t, M0 + 0.1 + 0.25 * (0.5 + 0.5 * a2), 0.55))
                p = EO + d_ * 1.07 + Vector((0.1 * a1 * w, -0.3 * w, -1.5 * w)); s2 = 1.0 - w
            o.location = p; o.scale = (max(s2, 1e-3),) * 3; o.hide_render = s2 <= 0.02
        pu = 0.0 if s_ == 2 else (0.15 if s_ == 10 else ease(prog(t, L0, 0.7)))
        POOL.data.bevel_depth = 0.01 + 0.05 * pu
        POOL.hide_render = True
        du = prog(t, L0 + 0.6, M0 - L0 - 0.55) if s_ == 11 else (prog(t, M0 + 0.05, 0.85) if s_ == 12 else 0.0)
        for k, (o, x0_, ph) in enumerate(MDROPS):
            dd = prog(t, M0 + 0.1 + ph, 0.8) if s_ == 12 else 0.0
            o.hide_render = dd <= 0
            if dd > 0:
                r = 0.06 + 0.03 * min(1, dd * 3)
                o.location = EO + Vector((x0_, -0.98 + 0.25 * ein(dd), -0.6 - 1.2 * ein(dd))); o.scale = (r, r, r * 1.35)
        MDROP.hide_render = du <= 0
        if du > 0 and s_ == 12:                          # a fat tear rolls down ACROSS the cornea and over the lid
            p = along(SWEEP_PL, ein(du) * 0.5 + du * 0.5); r = 0.1 + 0.05 * min(1, du * 4)
            MDROP.location = p; MDROP.scale = (r, r, r * 1.3)
        elif du > 0:
            p = along(DROP_PL, ein(du) * 0.6 + du * 0.4); r = 0.07 + 0.05 * min(1, du * 3)
            MDROP.location = p; MDROP.scale = (r, r, r * 1.3)
    else:
        bu = 0.0
        if s_ in (7, 8): bu = eout(prog(t, H0 + 0.05, BREAKW - H0 + 0.1)) if s_ == 7 else 1.0 - 1.4 * ease(prog(t, I0, 0.6))
        if s_ == 14: bu = eout(prog(t, O0 + 0.02, 0.35))
        bz = lerp_(2.6, -1.25, bu)
        MBLADE.hide_render = not (s_ in (7, 8, 14))
        MBLADE.location = CO + Vector((0.0, 2.45, bz)); MBLADE.scale = (1.0, 1.0, 1.0) if s_ != 14 else (1.0, 0.55, 1.0)
        cut_t = (BREAKW if s_ in (7, 8) else O0 + 0.3)
        for (ix, iz, iy), c in CELLS.items():
            br = broken(ix, s_) and t >= cut_t - 0.05
            c["wall"].hide_render = br; c["mem"].hide_render = br
            mu = ease(prog(t, MIXW - 0.35, 0.7)) if s_ == 8 else (ease(prog(t, cut_t + 0.1, 0.6)) if (s_ == 14 and br) else 0.0)
            vis_c = not (br and mu > 0.95)
            c["vac"].hide_render = not vis_c
            c["vac"].location = c["vac0"] + Vector((0, -0.05 * mu, 0.0))
            sv = 1 - 0.7 * mu if br else 1.0; c["vac"].scale = (sv, sv, sv)
            gm = gas_m if (br and mu > 0.55) else None
            c["vac"].material_slots[0].material = gm or blue_m
            for (o, pp) in c["ys"]:
                o.material_slots[0].material = gm or yel_m
                o.hide_render = not vis_c
                o.location = pp.lerp(c["ctr"], 0.8 * mu) if br else pp
            for (o, d_, rot) in c["sh"]:
                if not br: o.hide_render = True; continue
                su = prog(t, cut_t - 0.05, 1.2); o.hide_render = su >= 1
                o.location = c["ctr"] + d_ * (0.15 + 0.7 * eout(su)) + Vector((0, 0, -0.4 * su * su))
                o.rotation_euler = tuple(rot * su)
                ss = 1 - 0.6 * su; o.scale = (ss, ss, ss)
        # green gas boiling up out of the broken cells
        if s_ in (8, 14):
            g0 = MIXW - 0.1 if s_ == 8 else cut_t + 0.35
            n_on = NGC if s_ == 8 else 12
            cols = (2, 3, 4) if s_ == 8 else (3,)
            for k, (o, ph, a1, a2, sp) in enumerate(CGAS):
                on = k < n_on and t > g0 + ph * 0.6
                o.hide_render = not on
                if not on: continue
                u = ((t - g0) * 0.35 * sp + ph * 0.5) % 1.0
                ix = cols[k % len(cols)]; base = CELLS[(ix, k % NZ, 0)]["ctr"]
                o.location = base + Vector((0.18 * a1 + 0.15 * math.sin(t * 2.2 + k), -0.25 + 0.1 * a2, u * 3.2))
                s2 = math.sin(math.pi * min(1, u * 1.2)) ** 0.4 + 0.05; o.scale = (s2, s2, s2)
        else:
            for (o, *_r) in CGAS: o.hide_render = True
        BLUE_S.default_value = 1.2; YEL_S.default_value = 1.5


def lerp_(a, b, u): return a + (b - a) * u


TRACK_PTS = {"cut": lambda: CUTP.copy(), "eyeR": lambda: EYE_R.copy(), "eyeL": lambda: EYE_L.copy(), "nose": lambda: NOSEW.copy(),
             "whole": lambda: WHOLEC.copy(), "rings": lambda: RINGC.copy(), "gasmid": lambda: along(GASPATH, 0.5),
             "tear": lambda: TEAR.matrix_world.translation.copy(), "meye": lambda: EO.copy(),
             "mnerve": lambda: EO + Vector((-0.55, -0.75, 0.45)), "mtear": lambda: EO + Vector((0.15, -0.85, -0.55)),
             "cyel": lambda: CELLS[(1, 2, 0)]["ys"][0][1].copy(), "cblue": lambda: CELLS[(5, 2, 0)]["vac0"].copy(),
             "cwall": lambda: CELLS[(0, 1, 0)]["ctr"] + Vector((CS * 0.46, -CS * 0.46, 0.1)), "ccut": lambda: CO + Vector((0, -0.4, 0.9)),
             "cgas": lambda: CO + Vector((0, -0.25, 1.9)), "knife": lambda: KNIFE.matrix_world @ KEDGE_L,
             "mdrop": lambda: MDROP.location.copy()}


def track_all():
    out = {}
    for i in FRAMES:
        t = i / 30; apply(t); bpy.context.view_layer.update(); d = {}
        for k, fn in TRACK_PTS.items():
            q = world_to_camera_view(sc, cam, fn()); d[k] = [round(q.x * 1080, 1), round((1 - q.y) * 1920, 1), round(q.z, 2)]
        out[i] = d
    json.dump(out, open(os.path.join(HERE, "shot", "track.json"), "w"))


def render(i, path):
    sc.frame_set(i); apply(i / 30); bpy.context.view_layer.update(); sc.render.filepath = path; bpy.ops.render.render(write_still=True)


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
