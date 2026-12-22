"""D27 Blender hero scene — why your nose runs in the cold.
One scene: a porcelain head (faces +x, z up) in a snowy night, knit beanie, a water drop hanging under the nose.
The camera-side half of the head swings away (cut-away) to show the nose passage carved into the far half: glossy pink
lining, three curled shelves (turbinates), the airway down the throat, a yellow nerve along the roof. Cold blue air specks
stream in and turn warm orange on the way down; water beads ooze from the lining and run to the nostril; on the breath out the
warm specks stream back out onto the cold nose tip, tiny beads fog the tip, the hanging drop swells and DRIPS. Ending: a red
knit scarf slides up over the nose (CTA). The white "fog on a cold window" card is 2D only (frames not rendered).
Frame i -> t = i/30, everything timed from timings.json. Writes shot/NNNN.png + shot/track.json.
Run:  BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py   |   bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, time, random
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

# phrase map: 0 in the cold, your runny nose | 1 is partly your own breath. | 2 you're not sick. | 3 your nose is working
# overtime. | 4 cold air is dry, | 5 and your lungs need it warm and wet. | 6 so nerves tell your nose | 7 to pour out extra
# water. | 8 then you breathe out. | 9 warm, wet air hits your cold nose tip. | 10 it turns back into droplets, | 11 like fog
# on a cold window. | 12 add the extra water, | 13 and down it drips. | 14 scarf over your nose: | 15 genius or weird? |
# 16 tell me in the comments.
B0 = 1.15; C0 = 2.2; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.1; G0 = p0(5) - 0.06; H0 = p0(6) - 0.1
I0 = p0(7) - 0.06; J0 = p0(8) - 0.1; K0 = p0(9) - 0.06; L0 = p0(10) - 0.12; M0 = p0(12) - 0.12; N0 = p0(14) - 0.08
BREATHW = kw(1); DRYW = kw(4); WARMW = kw(5); NERVEW = wt(6, 1); EXTRAW = kw(7); OUTW = kw(8); TIPW = kw(9)
DRIPW = kw(13); SCARFW = p0(14); CTA0 = p1(16) + 0.15
RANGES = [(0.0, L0 + 0.05), (M0 - 0.05, DUR + 0.05)]     # L0..M0 = the flat white "cold window" card (2D only)
FRAMES = [i for i in range(int(DUR * 30) + 1) if any(a <= i / 30 <= b for a, b in RANGES)]


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u * u * u
def prog(t, t0, d): return clamp((t - t0) / d)
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def bump(t, c, w): return math.exp(-((t - c) / w) ** 2)


sc = bl.reset()
sc.cycles.transparent_max_bounces = 16
WBG = sc.world.node_tree.nodes["Background"]; WBG.inputs[0].default_value = (0.006, 0.01, 0.02, 1)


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
    b.inputs["Base Color"].default_value = (0.9, 0.97, 1.0, 1); b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.0; b.inputs["IOR"].default_value = 1.33
    return m


def tube(name, pts, r, m, res=10):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True
    s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        bp = s.bezier_points[k]; bp.co = Vector(p); bp.handle_left_type = bp.handle_right_type = "AUTO"
    c.resolution_u = res
    o = link(bpy.data.objects.new(name, c)); c.materials.append(m); return o


def polyline(pts, n=120):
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


def ico(name, r, m, sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return o


def sphere(name, r, m, loc=(0, 0, 0), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return o


def to_mesh(o):
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH"); m = bpy.context.object; m.select_set(False); return m


def boolean(o, cutter, op="DIFFERENCE"):
    m = o.modifiers.new("b", "BOOLEAN"); m.object = cutter; m.operation = op; m.solver = "EXACT"
    try: m.material_mode = "TRANSFER"
    except Exception: pass
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="b"); return o


def cut(o, keep_pos_y, y0, m=None):
    cutter = bl.box(o.name + "_cut", (0, (y0 - 5) if keep_pos_y else (y0 + 5), 0), (20, 10, 20), 0)
    if m is not None: bl.assign(cutter, m)
    boolean(o, cutter); bpy.data.objects.remove(cutter); return o


# ---------------- materials ----------------
section_m = bl.mat_basic("section", (0.86, 0.6, 0.52), rough=0.55, sss=0.2, sss_radius=(1.0, 0.5, 0.4))
bl.mat_noise_bump(section_m, scale=40.0, strength=0.15)
skin_m = bl.mat_basic("porcelain", (0.88, 0.86, 0.84), rough=0.25, coat=1.0, sss=0.08, sss_radius=(1.0, 0.7, 0.5))
lining_m = bl.mat_basic("lining", (0.78, 0.18, 0.26), rough=0.12, coat=1.0, sss=0.15, sss_radius=(1.0, 0.3, 0.3))
bl.mat_noise_bump(lining_m, scale=90.0, strength=0.25)
turb_m = bl.mat_basic("turbinate", (0.9, 0.32, 0.38), rough=0.1, coat=1.0, sss=0.2, sss_radius=(1.0, 0.35, 0.35))
LIN_B = lining_m.node_tree.nodes["Principled BSDF"]
LIN_B.inputs["Emission Color"].default_value = (1.0, 0.35, 0.3, 1); LIN_E = LIN_B.inputs["Emission Strength"]
nerve_m, NERVE_S = emit_mat("nerve", (1.0, 0.72, 0.08), 2.5)
pulse_m, _ = emit_mat("npulse", (1.0, 0.95, 0.7), 16.0)
cold_m, COLD_S = emit_mat("cold", (0.15, 0.6, 1.0), 3.0)
warm_m, WARM_S = emit_mat("warm", (1.0, 0.38, 0.06), 3.0)
water_m = water_mat()
seep_m = water_mat("seep"); _sb = seep_m.node_tree.nodes["Principled BSDF"]
_sb.inputs["Emission Color"].default_value = (0.55, 0.9, 1.0, 1); _sb.inputs["Emission Strength"].default_value = 0.6
_sb.inputs["Transmission Weight"].default_value = 0.7
snow_m, _ = emit_mat("snow", (0.9, 0.95, 1.0), 2.5)
eye_m = bl.mat_basic("eye", (0.02, 0.02, 0.025), rough=0.05, coat=1.0)
beanie_m = bl.mat_basic("beanie", (0.06, 0.12, 0.3), rough=0.85)
bl.mat_noise_bump(beanie_m, scale=140.0, strength=0.6)
scarf_m = bl.mat_basic("scarf", (0.55, 0.04, 0.05), rough=0.85)
bl.mat_noise_bump(scarf_m, scale=120.0, strength=0.7)
pom_m = bl.mat_basic("pom", (0.92, 0.92, 0.95), rough=1.0)
bl.mat_noise_bump(pom_m, scale=300.0, strength=1.0)

# ---------------- head (faces +x, z up) ----------------
HEAD = link(bpy.data.objects.new("head_root", None))
mb = bpy.data.metaballs.new("head"); mb.resolution = 0.03; mb.render_resolution = 0.014; mb.threshold = 0.6
mb.materials.append(skin_m)


def mball(m_, co, r, kind="BALL", a=None, b=None, sx=1, sy=1, sz=1, neg=False):
    e = m_.elements.new(type=kind); e.radius = r; e.use_negative = neg
    if co is not None: e.co = co
    if kind == "CAPSULE":
        d = Vector(b) - Vector(a); e.co = (Vector(a) + Vector(b)) / 2; e.size_x = d.length / 2
        e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
    if kind == "ELLIPSOID": e.size_x, e.size_y, e.size_z = sx, sy, sz
    return e


mball(mb, (-0.05, 0, 0.16), 0.86, "ELLIPSOID", sx=0.95, sy=0.8, sz=0.9)     # cranium
mball(mb, (0.22, 0, -0.1), 0.6, "ELLIPSOID", sx=0.8, sy=0.85, sz=1.0)       # face
mball(mb, (0.27, 0, -0.42), 0.32, "ELLIPSOID", sx=1.0, sy=1.3, sz=0.8)      # jaw / chin
mball(mb, (0.36, 0, 0.12), 0.16, "ELLIPSOID", sx=0.6, sy=1.9, sz=0.45)      # brow ridge
mball(mb, None, 0.12, "CAPSULE", a=(0.44, 0, 0.05), b=(0.6, 0, -0.13))      # nose bridge -> tip
mball(mb, (0.61, 0, -0.15), 0.125)                                           # nose tip
for s_ in (-1, 1):
    mball(mb, (0.53, 0.085 * s_, -0.19), 0.085)                              # nostril wings
    mball(mb, (-0.06, 0.44 * s_, -0.02), 0.13, "ELLIPSOID", sx=0.6, sy=0.4, sz=1.2)   # ears
mball(mb, None, 0.32, "CAPSULE", a=(-0.08, 0, -0.5), b=(-0.1, 0, -0.85))     # neck
mball(mb, (-0.12, 0, -1.22), 0.98, "ELLIPSOID", sx=0.55, sy=1.55, sz=0.45)  # shoulders / chest
head = link(bpy.data.objects.new("head", mb)); head.parent = HEAD
head = to_mesh(head); head.parent = HEAD; head.name = "head_full"
for pg in head.data.polygons: pg.use_smooth = True

# surface points (ray casts against the closed head, before any cuts)
bpy.context.view_layer.update()
def hit(origin, d):
    ok, loc, nrm, _ = head.ray_cast(Vector(origin), Vector(d).normalized())
    return (Vector(loc), Vector(nrm)) if ok else (Vector(origin), Vector((0, 0, -1)))
NOSTRIL, _ = hit((0.585, 0.0, -0.13), (0.15, 0, -1))
TIP, TIP_N = hit((0.3, 0.0, -0.14), (1, 0, 0))
FULLDATA = head.data.copy()
TOP, _ = hit((-0.05, 0, 0.1), (0, 0, 1))
EYE_LINES = []
for s_ in (-1, 1):
    pts = []
    for v in (-1, -0.5, 0, 0.5, 1):
        p, n = hit((0.1, s_ * (0.2 + 0.055 * v), 0.04 - 0.014 * v * v), (1, 0.35 * s_, 0)); pts.append(tuple(p + n * 0.004))
    EYE_LINES.append(pts)
print("[bl] nostril", tuple(round(v, 3) for v in NOSTRIL), "tip", tuple(round(v, 3) for v in TIP), flush=True)
TIP_BEADS = []
rb = random.Random(11)
for k in range(26):
    d = Vector((1.0, rb.uniform(-0.75, 0.75), rb.uniform(-1.1, 0.35)))
    p, n = hit((0.5, 0, -0.15), d)
    TIP_BEADS.append((p, n, rb.uniform(0.007, 0.015), rb.uniform(0, 1)))

# nose passage cutters (carved into both halves) -> the cut-away shows a hollow channel lined in glossy pink
def cutter_tube(name, pts, r):
    o = tube(name, pts, r, lining_m); o.data.bevel_resolution = 6; o = to_mesh(o); return o
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=48, ring_count=24, location=(0.33, 0, -0.07)); cv = bpy.context.object
cv.scale = (0.2, 0.11, 0.105); bpy.ops.object.transform_apply(scale=True); bl.assign(cv, lining_m)
CUTTERS = [cv, cutter_tube("cnos", [tuple(NOSTRIL + Vector((0.01, 0, -0.05))), tuple(NOSTRIL + Vector((-0.03, 0, 0.06))), (0.47, 0, -0.08)], 0.038),
           cutter_tube("cthr", [(0.2, 0, -0.09), (0.1, 0, -0.22), (0.03, 0, -0.45), (-0.04, 0, -0.85), (-0.09, 0, -1.7)], 0.055)]
for cu_ in CUTTERS:
    boolean(head, cu_); bpy.data.objects.remove(cu_)
for pg in head.data.polygons: pg.use_smooth = True

shellB = head.copy(); shellB.data = head.data.copy(); link(shellB); shellB.parent = HEAD; shellB.name = "shellB"
cut(head, True, 0.0, section_m)            # shellA: far half (+y), stays; its cut face shows the carved nose passage
cut(shellB, False, 0.0, section_m)         # shellB: camera-side half, swings away to open the head
SHELLB = shellB
SH_PIVOT = Vector((-0.75, 0.0, 0.0))

# turbinates (three curled shelves on the far wall of the passage)
for k, (z, x0, x1, r) in enumerate(((-0.005, 0.24, 0.42, 0.02), (-0.06, 0.18, 0.48, 0.026), (-0.12, 0.2, 0.45, 0.024))):
    pts = [(x0, 0.085, z + 0.005), ((x0 + x1) / 2, 0.07, z + 0.015), (x1, 0.08, z - 0.008)]
    o = tube(f"turb{k}", pts, r, turb_m); o.parent = HEAD
    o.data.bevel_resolution = 6

# nerve along the roof of the passage up toward the brain + pulses
NERVE_PTS = [(0.46, -0.004, 0.03), (0.33, -0.004, 0.05), (0.2, -0.004, 0.07), (0.06, -0.004, 0.17), (-0.12, -0.004, 0.32)]
tube("nerve", NERVE_PTS, 0.012, nerve_m).parent = HEAD
NERVE_PL = polyline(NERVE_PTS)
NPUL = [ico(f"np{k}", 0.016, pulse_m) for k in range(10)]

# air path (in): outside -> nostril -> passage -> throat -> windpipe
AIR_PTS = [tuple(NOSTRIL + Vector((0.22, 0, -0.32))), tuple(NOSTRIL + Vector((0.03, 0, -0.08))), tuple(NOSTRIL + Vector((-0.04, 0, 0.05))),
           (0.47, 0.0, -0.08), (0.36, 0.0, -0.07), (0.22, 0.0, -0.08), (0.1, 0.0, -0.22), (0.03, 0.0, -0.45),
           (-0.02, 0.0, -0.7), (-0.06, 0.0, -1.05), (-0.09, 0.0, -1.5)]
AIR = polyline(AIR_PTS, 200)
# breath out continues past the nostril onto the nose tip
OUT_PTS = [(-0.02, 0.0, -0.7), (0.03, 0.0, -0.45), (0.1, 0.0, -0.22), (0.22, 0.0, -0.08), (0.36, 0.0, -0.07), (0.47, 0.0, -0.08),
           tuple(NOSTRIL + Vector((-0.02, 0, 0.04))), tuple(NOSTRIL + Vector((0.03, 0, -0.06))), tuple(NOSTRIL + Vector((0.14, 0, -0.1))),
           tuple(TIP + Vector((0.07, 0, -0.03))), tuple(TIP + Vector((0.16, 0, 0.08)))]
OUT = polyline(OUT_PTS, 200)
NP = 46
COLD = []; WARM = []
rp = random.Random(4)
for k in range(NP):
    r = rp.uniform(0.011, 0.02); off = Vector((rp.uniform(-0.025, 0.025), rp.uniform(0.0, 0.045), rp.uniform(-0.025, 0.025)))
    COLD.append((ico(f"c{k}", r, cold_m), off, k / NP)); WARM.append((ico(f"w{k}", r, warm_m), off, k / NP))
for o, _, _ in COLD + WARM: o.parent = HEAD

# water beads oozing from the lining and running to the nostril
FLOOR_PTS = [(0.16, 0.03, -0.14), (0.26, 0.035, -0.158), (0.4, 0.035, -0.158), (0.5, 0.03, -0.13), tuple(NOSTRIL + Vector((0, 0, 0.03))),
             tuple(NOSTRIL + Vector((0.01, 0, -0.03)))]
FLOOR = polyline(FLOOR_PTS)
SEEP = []
rs = random.Random(9)
for k in range(30):
    o = ico(f"seep{k}", 1.0, seep_m, 3); o.parent = HEAD
    SEEP.append((o, rs.uniform(0.0, 1.0), rs.uniform(0.012, 0.024), rs.uniform(-0.02, 0.02), rs.uniform(0.0, 0.5)))

# condensation beads on the cold nose tip (outside)
TBO = []
for k, (p, n, r, ph) in enumerate(TIP_BEADS):
    o = sphere(f"tb{k}", 1.0, seep_m, seg=20); o.parent = HEAD; o.location = p + n * (r * 0.25)
    o.rotation_euler = n.to_track_quat("Z", "Y").to_euler(); TBO.append((o, r, ph))

# the hanging drop under the nostril
DROP = sphere("drop", 1.0, water_m, seg=48); DROP.parent = HEAD
DROP_AT = NOSTRIL + Vector((0.025, -0.03, -0.02))
# a wet streak from the nostril down to the drop (shows the drop comes from the nose)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.0, depth=1.0); TRAIL = bpy.context.object
for p in TRAIL.data.polygons: p.use_smooth = True
bl.assign(TRAIL, water_m); TRAIL.parent = HEAD

# eyes: closed, content lash lines
for k, pts in enumerate(EYE_LINES):
    tube(f"lash{k}", pts, 0.009, eye_m).parent = HEAD if k == 1 else SHELLB


def from_full(name, scale_, keep_box, op):
    me = FULLDATA.copy(); o = link(bpy.data.objects.new(name, me))
    for v in me.vertices: v.co = Vector((-0.05, 0, 0.16)) + (v.co - Vector((-0.05, 0, 0.16))) * scale_
    cb = bl.box(name + "_c", (0, 0, 0), keep_box, 0)
    return o, cb


# beanie (an offset copy of the head's top, cut by a tilted plane) + knit cuff + pompom; hidden in the cut-away shots
BA = 0.23; BN = Vector((-math.sin(BA), 0, math.cos(BA))); BP0 = Vector((0.4, 0, 0.3))
BEANIE, cb = from_full("beanie", 1.06, (10, 10, 10), "D")
cb.rotation_euler = (0, -BA, 0); cb.location = BP0 - BN * 5.0; boolean(BEANIE, cb); bpy.data.objects.remove(cb)
cuff, cb = from_full("cuff", 1.09, (10, 10, 0.14), "I")
cb.rotation_euler = (0, -BA, 0); cb.location = BP0 + BN * 0.065; boolean(cuff, cb, "INTERSECT"); bpy.data.objects.remove(cb)
for o_ in (BEANIE, cuff):
    for p in o_.data.polygons: p.use_smooth = True
    bl.assign(o_, beanie_m); o_.parent = HEAD
POM = sphere("pom", 0.15, pom_m, loc=tuple(TOP + Vector((-0.08, 0, 0.14)))); POM.parent = HEAD
BEANIE_PARTS = [BEANIE, cuff, POM]

# scarf: a knit band shrink-wrapped onto the face/neck (hugs it); slides up over the nose at the end
SHRINK_T, _cb = from_full("shrink_target", 1.0, (1, 1, 1), "")
bpy.data.objects.remove(_cb); SHRINK_T.hide_render = True; SHRINK_T.parent = HEAD
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=1.3, depth=0.3, end_fill_type="NOTHING"); SCARF = bpy.context.object
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=5); bpy.ops.object.mode_set(mode="OBJECT")
for p in SCARF.data.polygons: p.use_smooth = True
sw = SCARF.modifiers.new("sw", "SHRINKWRAP"); sw.target = SHRINK_T; sw.wrap_method = "PROJECT"
sw.use_negative_direction = True; sw.use_positive_direction = False; sw.offset = 0.035
sol = SCARF.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.06; sol.offset = 1.0
ss_ = SCARF.modifiers.new("ss", "SUBSURF"); ss_.levels = 1; ss_.render_levels = 2
bl.assign(SCARF, scarf_m); SCARF.parent = HEAD
TAIL = tube("scarf_tail", [(0.0, -0.5, 0.0), (0.06, -0.56, -0.35), (0.1, -0.55, -0.75)], 0.1, scarf_m)
TAIL.data.bevel_resolution = 4; TAIL.parent = HEAD; TAIL.scale = (1, 0.6, 1)
SCARF_PARTS = [SCARF, TAIL]


def scarf_pose(su):
    """su 0 = low on the chin/neck, 1 = pulled up over the nose"""
    loc = vlerp((0.0, 0, -0.66), (0.05, 0, -0.27), su); tilt = -0.32 - 0.05 * su
    SCARF.location = loc; SCARF.rotation_euler = (0, tilt, 0)
    TAIL.location = Vector((0.05, 0, -0.45)) + Vector((0, 0, 0.25 * su))


# ---------------- night backdrop: snow + bokeh ----------------
rr = random.Random(5)
SNOW = []
for k in range(170):
    o = ico(f"sn{k}", rr.uniform(0.006, 0.02), snow_m, 1)
    SNOW.append((o, Vector((rr.uniform(-2.5, 3.5), rr.uniform(-2.2, 4.0), rr.uniform(-2.0, 2.0))), rr.uniform(0.25, 0.5), rr.uniform(0, 6.28)))
BOKEH = []
for k in range(14):
    col_ = (1.0, 0.6, 0.25) if k % 3 else (0.5, 0.75, 1.0)
    m_, _ = emit_mat(f"bk{k}", col_, rr.uniform(3, 8))
    sphere(f"bk{k}", rr.uniform(0.08, 0.16), m_, loc=(rr.uniform(-4, 6), rr.uniform(6, 10), rr.uniform(-2.5, 2.5)), seg=16)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 12, 0), rotation=(math.radians(90), 0, 0)); back = bpy.context.object
bm_, BACK_S = emit_mat("backdrop", (0.02, 0.04, 0.09), 1.0); bl.assign(back, bm_)

# ---------------- lights + camera ----------------
bl.area_light((1.8, -2.6, 1.6), (0.3, 0, -0.1), 260, 2.0, (1.0, 0.95, 0.9))            # key (front-side)
bl.area_light((-1.6, 1.8, 1.4), (0.2, 0, 0), 420, 1.2, (0.45, 0.7, 1.0))              # cold rim
bl.area_light((2.2, 1.4, -0.4), (0.5, 0, -0.2), 160, 1.0, (0.5, 0.75, 1.0))            # second rim on the nose
bl.area_light((0.4, -2.0, -1.6), (0.4, 0, -0.3), 60, 3.0, (0.7, 0.8, 1.0))             # fill from below
INSIDE = bl.area_light((0.3, -1.6, 0.1), (0.3, 0, -0.2), 0.0, 1.6, (1.0, 0.92, 0.9))   # extra light into the open cut face
for L_ in [o for o in bpy.data.objects if o.type == "LIGHT"]: L_.visible_camera = False
cam = bl.camera((1.6, -2.2, 0.1), (0.45, 0, -0.12), lens=40)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8


def open_amt(t):
    if B0 <= t < C0: return eout(prog(t, B0 + 0.05, 0.4))
    if E0 <= t < K0: return 1.0
    return 0.0


def cam_pose(t):
    """(location, target, lens, fstop)"""
    if t < B0:                                   # A: 3/4 front, nose + swelling drop, strong push-in
        u = ease(prog(t, 0, B0))
        return vlerp((1.8, -2.05, 0.0), (1.4, -1.6, -0.08), u), vlerp((0.5, 0, -0.16), (0.56, 0, -0.24), u), 52 + 8 * u, 2.8
    if t < C0:                                   # B: side-on, the head opens (exploded cut-away)
        u = ease(prog(t, B0, C0 - B0))
        return vlerp((0.55, -3.3, 0.0), (0.45, -2.9, -0.05), u), Vector((0.2, 0, -0.25)), 36, 5.6
    if t < D0:                                   # C: macro on the nose tip + drop (breath fog in 2D)
        u = ease(prog(t, C0, D0 - C0))
        return vlerp((1.15, -0.85, -0.2), (1.02, -0.72, -0.2), u), TIP + Vector((-0.02, 0, -0.08)), 58, 2.0
    if t < E0:                                   # D: wide profile, "not sick"
        u = ease(prog(t, D0, E0 - D0))
        return vlerp((0.9, -3.0, 0.35), (0.85, -2.8, 0.3), u), Vector((0.15, 0, -0.1)), 36, 5.6
    if t < F0:                                   # E: inside, close on the shelves (working overtime)
        u = ease(prog(t, E0, F0 - E0))
        return vlerp((0.25, -1.05, 0.05), (0.36, -0.9, 0.0), u), Vector((0.34, 0, -0.04)), 40, 4.0
    if t < G0:                                   # F: nostril + cold air streaming in
        u = ease(prog(t, F0, G0 - F0))
        return vlerp((0.95, -1.25, -0.4), (0.85, -1.1, -0.32), u), Vector((0.5, 0, -0.18)), 40, 4.0
    if t < H0:                                   # G: pull back + tilt down the throat (warm + wet)
        u = ease(prog(t, G0, H0 - G0))
        return vlerp((0.6, -2.0, -0.05), (0.45, -2.6, -0.35), u), vlerp((0.32, 0, -0.12), (0.15, 0, -0.55), u), 36, 5.6
    if t < I0:                                   # H: the nerve fires along the roof
        u = ease(prog(t, H0, I0 - H0))
        return vlerp((0.05, -1.1, 0.35), (0.15, -1.0, 0.3), u), Vector((0.28, 0, 0.06)), 40, 4.0
    if t < J0:                                   # I: water pours out of the lining toward the nostril
        u = ease(prog(t, I0, J0 - I0))
        return vlerp((0.6, -1.2, -0.05), (0.62, -1.0, -0.12), u), Vector((0.42, 0, -0.14)), 40, 4.0
    if t < K0:                                   # J: wide cut-away, breath out
        u = ease(prog(t, J0, K0 - J0))
        return vlerp((0.4, -2.5, -0.1), (0.5, -2.3, -0.1), u), Vector((0.25, 0, -0.25)), 36, 5.6
    if t < M0:                                   # K: outside, low on the nose tip, warm breath hits it
        u = ease(prog(t, K0, L0 - K0))
        return vlerp((1.3, -0.95, -0.55), (1.15, -0.8, -0.45), u), TIP + Vector((-0.02, 0, -0.06)), 50, 2.2
    if t < N0:                                   # M: macro, the drop swells and drips
        u = ease(prog(t, M0, N0 - M0))
        return vlerp((1.45, -1.05, -0.3), (1.3, -0.95, -0.36), u), vlerp(NOSTRIL + Vector((-0.05, 0, -0.05)), NOSTRIL + Vector((-0.05, 0, -0.18)), u), 46, 2.6
    u = ease(prog(t, N0, DUR - N0))              # N: 3/4 front, the scarf slides up over the nose
    return vlerp((1.9, -2.3, 0.15), (1.65, -2.0, 0.1), u), Vector((0.3, 0, -0.15)), 40, 3.2


DRIP0 = wt(13, 1) - 0.1                         # the drop lets go on "down" (falls through "drips")


def drop_state(t):
    """(scale, offset z, visible) of the hanging drop"""
    wob = 0.05 * math.sin(t * 7.0) + 0.03 * math.sin(t * 11.3)
    if t < B0:                                    # hook: the drop swells, lets go at 0.62 s, a new one starts
        if t < 0.62: return (0.055 + 0.022 * eout(prog(t, 0, 0.62))) * (1 + wob), -0.03 * ease(prog(t, 0.3, 0.32))
        s = t - 0.62
        if s < 0.4: return 0.077, -0.03 - 3.0 * s * s
        return 0.025 + 0.02 * prog(t, 1.0, 0.3), 0.0
    if t < M0: return 0.06 * (1 + wob), 0.0
    if t < DRIP0:
        g = eout(prog(t, M0 + 0.1, DRIP0 - M0 - 0.1)); return (0.06 + 0.022 * g) * (1 + wob), -0.03 * g
    s = t - DRIP0
    if s < 0.9: return 0.082, -0.03 - 1.1 * s * s
    return 0.02 + 0.02 * prog(t, DRIPW + 0.9, 0.6), 0.0      # a new small one forms


def apply(t):
    loc, tg, lens, fs = cam_pose(t)
    cam.location = loc; bl.look_at(cam, tg); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(loc) - Vector(tg)).length; cam.data.dof.aperture_fstop = fs
    # cut-away
    o = open_amt(t)
    SHELLB.rotation_euler = (0, 0, -1.25 * o); SHELLB.location = SH_PIVOT - Matrix.Rotation(-1.25 * o, 3, "Z") @ SH_PIVOT + Vector((0, -0.25 * o, 0))
    SHELLB.hide_render = o > 0.999
    INSIDE.data.energy = 140.0 * o
    for b_ in BEANIE_PARTS: b_.hide_render = o > 0.01
    # air in (cold -> warm) between F0 and H0, breath out (warm) between J0 and L0
    for (co, off, ph), (wo, _, _) in zip(COLD, WARM):
        co.hide_render = True; wo.hide_render = True
        if F0 - 0.05 <= t < H0 + 0.1:
            u = ((t - F0) * 0.42 + ph * 0.9) - 0.9 + 0.55 * prog(t, F0, 0.01)
            u = (t - F0) * 0.45 - ph * 0.9 + 0.05
            if 0 < u < 1:
                p = along(AIR, u) + off * (0.6 if u < 0.12 else 1.0)
                (co if u < 0.42 else wo).location = p
                (co if u < 0.42 else wo).hide_render = False
        if J0 - 0.05 <= t < L0 + 0.1:
            u = (t - J0) * 0.62 - ph * 0.9 + 0.12
            if 0 < u < 1:
                wo.location = along(OUT, u) + off * (1.0 + 2.5 * prog(u, 0.75, 0.25)); wo.hide_render = False
    COLD_S.default_value = 3.0; WARM_S.default_value = 3.0
    # nerve
    nf = bump(t, NERVEW + 0.25, 0.5) if H0 - 0.2 <= t < J0 else 0.0
    NERVE_S.default_value = 2.5 + 8.0 * nf
    for k, np_ in enumerate(NPUL):
        u = (t - NERVEW + 0.1) * 1.2 - k * 0.09
        on = H0 <= t < J0 and 0 < u < 1
        np_.hide_render = not on
        if on: np_.location = along(NERVE_PL, 1 - u)
    LIN_E.default_value = 0.25 * ease(prog(t, NERVEW + 0.2, 0.5)) * (1 - prog(t, J0, 0.3)) if t >= H0 else 0.0
    # water seeping out of the lining (from "extra water") and running to the nostril
    for o_, ph, r, dy, delay in SEEP:
        st = EXTRAW - 0.2 + delay
        if E0 <= t < K0 and t >= st:
            u = clamp((t - st) * 0.55 * (0.7 + ph) + ph * 0.25)
            if u >= 1: u = (u % 1.0)
            grow = eout(prog(t, st, 0.35))
            o_.location = along(FLOOR, u) + Vector((0, dy, 0)); o_.scale = (r * grow * 1.9, r * grow * 1.6, r * grow * 1.35); o_.hide_render = False
        elif E0 <= t < K0 and t >= E0 + 0.0 and ph < 0.3:          # a few beads always glisten on the lining ("overtime")
            o_.location = along(FLOOR, 0.15 + ph * 2.2) + Vector((0, dy, 0)); o_.scale = (r * 0.8,) * 3; o_.hide_render = False
        else:
            o_.hide_render = True
    # fog beads on the nose tip
    for o_, r, ph in TBO:
        if K0 <= t < N0 + 0.3:
            g = eout(prog(t, TIPW - 0.1 + 0.5 * ph, 0.45)) if t < M0 else 1.0
            o_.scale = (r * g, r * g, r * g * 0.55); o_.hide_render = g < 0.02
        else:
            o_.hide_render = True
    # hanging drop
    s_, dz = drop_state(t)
    DROP.location = DROP_AT + Vector((0, 0, -s_ * 0.85 + dz)); DROP.scale = (s_, s_, s_ * (1.25 if dz < -0.05 else 1.1))
    DROP.hide_render = open_amt(t) > 0.01 or (t >= N0 + 0.3)
    top = NOSTRIL + Vector((0.005, -0.02, 0.0)); bot = DROP.location + Vector((0, 0, s_ * 0.7))
    falling = dz < -0.05
    if falling: bot = top + Vector((0.01, -0.005, -0.03))
    d_ = bot - top; TRAIL.location = (top + bot) / 2; TRAIL.scale = (0.012 + 0.2 * s_ * 0.1, 0.012 + 0.2 * s_ * 0.1, max(0.01, d_.length / 2 + 0.01))
    TRAIL.rotation_euler = d_.to_track_quat("Z", "Y").to_euler(); TRAIL.hide_render = DROP.hide_render
    # scarf
    su = ease(prog(t, SCARFW - 0.1, 0.8)) if t >= N0 else 0.0
    scarf_pose(su)
    for o_ in SCARF_PARTS: o_.hide_render = o > 0.01
    # snow
    for o_, base, spd, ph in SNOW:
        z = ((base.z - spd * t + 2.0) % 4.0) - 2.0
        o_.location = (base.x + 0.06 * math.sin(t * 1.3 + ph), base.y, z)


TRACK_PTS = {"nostril": lambda: NOSTRIL.copy(), "tip": lambda: TIP.copy(), "drop": lambda: DROP.matrix_world.translation.copy(),
             "lining": lambda: Vector((0.3, 0.0, -0.13)), "shelf": lambda: Vector((0.33, 0.04, 0.0)),
             "throat": lambda: Vector((0.03, 0, -0.45)), "lungs": lambda: Vector((-0.06, 0, -1.0)),
             "nerve": lambda: Vector(NERVE_PTS[2]), "brainend": lambda: Vector(NERVE_PTS[-1]),
             "inlet": lambda: Vector(AIR_PTS[0]), "cavity": lambda: Vector((0.36, 0, -0.06)),
             "head": lambda: Vector((0.1, 0, 0.3)), "mouth": lambda: Vector((0.5, 0, -0.34)),
             "scarf": lambda: SCARF.matrix_world @ Vector((0.62, 0, 0))}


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
