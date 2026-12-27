"""D31 Blender hero scene — why your ears pop on a plane.
One scene, two sets:
 * CABIN (origin): a porcelain passenger head in profile (faces +x, ear toward the camera) by an airplane window: rounded
   bezel in an off-white wall, glass pane, a blue sky with clouds rushing past and a wing tip. Daylight pours in from the window.
 * EAR (x = EX): a big cut-away block (ivory bone face) with carved, pink-lined channels: the ear canal opening at the left
   edge -> a pearly eardrum in a ring (+ the first tiny bone) -> the air pocket behind it -> the thin tube running down to the
   throat chamber, sealed near the bottom by two soft pink valves (glow red = stuck). Cyan air specks: cabin air in the canal,
   a few in the pocket, plenty in the throat. Landing: the canal floods with specks, the eardrum dents in (signature);
   swallow: the valves part (green), specks stream up the tube into the pocket and the eardrum snaps flat (POP).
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

# phrase map: 0 ears pop on planes | 1 because a tiny tube is stuck. | 2 it's not the height. | 3 it's air pressure pushing on
# your eardrum. | 4 behind your eardrum | 5 is a tiny pocket of air. | 6 when the plane climbs or lands, | 7 the cabin pressure
# changes fast. | 8 now the air on each side doesn't match, | 9 so your eardrum gets pushed. | 10 that tiny tube links your ear
# | 11 to the back of your throat. | 12 swallow or yawn, the tube opens, | 13 air rushes through: pop. | 14 gum or yawning: what
# works for you? | 15 tell me in the comments.
B0 = p0(1) - 0.05; C0 = wt(1, 4) - 0.08; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = p0(5) - 0.06
H0 = p0(6) - 0.08; I0 = p0(7) - 0.06; J0 = p0(8) - 0.08; K0 = p0(9) - 0.06; L0 = p0(10) - 0.08; M0 = p0(11) - 0.06
N0 = p0(12) - 0.08; O0 = p0(13) - 0.06; P0 = p0(14) - 0.08
STUCKW = kw(1); HEIGHTW = kw(2); PRESSW = kw(3); AIRW = kw(5); CHANGEW = kw(7); MATCHW = kw(8); PUSHW = kw(9)
THROATW = kw(11); SWALW = wt(12, 0); OPENW = kw(12); RUSHW = wt(13, 1); POPW = kw(13); CTA0 = p0(15) + 0.05
EX = 20.0
E = Vector((EX, 0, 0))
FRAMES = list(range(int(DUR * 30) + 1))


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def prog(t, t0, d): return clamp((t - t0) / d)
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def bump(t, c, w): return math.exp(-((t - c) / w) ** 2)


sc = bl.reset()
sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4
sc.cycles.diffuse_bounces = 2; sc.cycles.transparent_max_bounces = 6
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.008, 0.016, 1)


def link(o):
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    return o


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m, em.inputs["Strength"]


def to_mesh(o):
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH"); m = bpy.context.object; m.select_set(False); return m


def apply_mods(o):
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    o.select_set(False); return o


def boolean(o, cutter, op="DIFFERENCE"):
    m = o.modifiers.new("b", "BOOLEAN"); m.object = cutter; m.operation = op; m.solver = "EXACT"
    try: m.material_mode = "TRANSFER"
    except Exception: pass
    bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="b"); return o


def sphere(name, r, m, loc=(0, 0, 0), seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return o


def ico(name, r, m, sub=2, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return o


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


def set_col(m, rgb): m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)


# ---------------- materials ----------------
porc_m = bl.mat_basic("porcelain", (0.9, 0.88, 0.86), rough=0.22, coat=1.0, sss=0.08, sss_radius=(1.0, 0.7, 0.5))
wall_m = bl.mat_basic("wall", (0.86, 0.83, 0.78), rough=0.45, coat=0.2)
bl.mat_noise_bump(wall_m, scale=220.0, strength=0.08)
bezel_m = bl.mat_basic("bezel", (0.9, 0.9, 0.88), rough=0.25, coat=0.6)
shade_m = bl.mat_basic("shade", (0.75, 0.75, 0.73), rough=0.5)
glass_m = bl.mat_glass("glass", (0.92, 0.97, 1.0), 0.02)
wing_m = bl.mat_basic("wing", (0.78, 0.8, 0.84), rough=0.3, metal=0.6)
cloud_m = bl.mat_basic("cloud", (1.0, 1.0, 1.0), rough=1.0, emit=(1.0, 1.0, 1.0), emit_str=0.5)
bone_m = bl.mat_basic("bone", (0.36, 0.27, 0.25), rough=0.55, coat=0.2, sss=0.1, sss_radius=(1.0, 0.7, 0.5))
bl.mat_noise_bump(bone_m, scale=35.0, strength=0.25)
skin_m = bl.mat_basic("skin", (0.86, 0.6, 0.52), rough=0.4, coat=0.3, sss=0.25, sss_radius=(1.0, 0.5, 0.4))
canal_m = bl.mat_basic("canal", (0.86, 0.5, 0.48), rough=0.3, coat=0.6, sss=0.25, sss_radius=(1.0, 0.45, 0.4))
bl.mat_noise_bump(canal_m, scale=60.0, strength=0.2)
muc_m = bl.mat_basic("mucosa", (0.82, 0.26, 0.34), rough=0.15, coat=1.0, sss=0.25, sss_radius=(1.0, 0.35, 0.35))
bl.mat_noise_bump(muc_m, scale=80.0, strength=0.2)
drum_m = bl.mat_basic("drum", (0.92, 0.86, 0.82), rough=0.08, coat=1.0, sss=0.3, sss_radius=(1.0, 0.6, 0.5),
                      emit=(1.0, 0.75, 0.6), emit_str=0.0)
DRUM_E = drum_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
DRUM_EC = drum_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
ossi_m = bl.mat_basic("ossicle", (0.95, 0.9, 0.8), rough=0.25, coat=0.8)
valve_m = bl.mat_basic("valve", (0.88, 0.3, 0.38), rough=0.12, coat=1.0, sss=0.25, sss_radius=(1.0, 0.35, 0.35),
                       emit=(1.0, 0.12, 0.1), emit_str=0.0)
VALVE_E = valve_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
VALVE_EC = valve_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
air_m, AIR_S = emit_mat("air", (0.05, 0.55, 1.0), 3.0)
floor_m = bl.mat_basic("floor", (0.03, 0.035, 0.05), rough=0.35, coat=0.3)
seat_m = bl.mat_basic("seat", (0.06, 0.09, 0.2), rough=0.8)
bl.mat_noise_bump(seat_m, scale=160.0, strength=0.5)

# ---------------- CABIN set ----------------
WINC = Vector((0.55, 0.8, 1.25))                      # window centre (in the wall plane y = 0.8)
wall = bl.box("wall", (0.4, 0.85, 1.2), (5.0, 0.1, 4.0), 0.0); bl.assign(wall, wall_m)
wcut = bl.box("wcut", tuple(WINC), (0.86, 0.6, 1.24), 0.38); wcut.modifiers["bevel"].segments = 10; apply_mods(wcut)
boolean(wall, wcut)
bez = bl.box("bezel", tuple(WINC + Vector((0, -0.02, 0))), (1.1, 0.1, 1.48), 0.48); bez.modifiers["bevel"].segments = 10; apply_mods(bez)
bl.assign(bez, bezel_m); boolean(bez, wcut); bpy.data.objects.remove(wcut)
for pg in bez.data.polygons: pg.use_smooth = True
gl = bl.box("pane", tuple(WINC + Vector((0, 0.05, 0))), (0.88, 0.012, 1.26), 0.39); gl.modifiers["bevel"].segments = 10; bl.assign(gl, glass_m)
SHADE = bl.box("shade", tuple(WINC + Vector((0, -0.01, 0.78))), (0.8, 0.02, 0.36), 0.02); bl.assign(SHADE, shade_m)
# sky (emissive gradient) + sun + clouds + wing
bpy.ops.mesh.primitive_plane_add(size=60, location=(0.5, 14, 1.0), rotation=(math.radians(90), 0, 0)); sky = bpy.context.object
sky_m = bpy.data.materials.new("sky"); sky_m.use_nodes = True; nt = sky_m.node_tree; nt.nodes.clear()
o_ = nt.nodes.new("ShaderNodeOutputMaterial"); em_ = nt.nodes.new("ShaderNodeEmission"); tc = nt.nodes.new("ShaderNodeTexCoord")
sx_ = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange"); cr = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Object"], sx_.inputs[0]); nt.links.new(sx_.outputs[1], mr.inputs[0])
mr.inputs[1].default_value = -6.0; mr.inputs[2].default_value = 14.0
nt.links.new(mr.outputs[0], cr.inputs[0])
cr.color_ramp.elements[0].color = (0.3, 0.5, 0.9, 1); cr.color_ramp.elements[1].color = (0.02, 0.1, 0.45, 1)
nt.links.new(cr.outputs[0], em_.inputs["Color"]); em_.inputs["Strength"].default_value = 0.7
nt.links.new(em_.outputs[0], o_.inputs["Surface"]); bl.assign(sky, sky_m)
bpy.ops.object.light_add(type="SUN", location=(3, 6, 8)); SUN = bpy.context.object; SUN.data.energy = 3.0
SUN.data.color = (1.0, 0.95, 0.88); SUN.rotation_euler = (math.radians(50), 0, math.radians(200))
CLOUDS = []
rc = random.Random(7)
for k in range(16):
    def build(mb, rc=rc):
        for j in range(6):
            mball(mb, (rc.uniform(-0.9, 0.9), rc.uniform(-0.3, 0.3), rc.uniform(-0.15, 0.3)), rc.uniform(0.35, 0.6), "ELLIPSOID", sx=1.5, sy=1.0, sz=0.75)
    mb = bpy.data.metaballs.new(f"cl{k}"); mb.resolution = 0.12; mb.render_resolution = 0.05; mb.threshold = 0.6; build(mb)
    o = link(bpy.data.objects.new(f"cl{k}", mb)); o = to_mesh(o); o.name = f"cloud{k}"; bl.assign(o, cloud_m)
    for pg in o.data.polygons: pg.use_smooth = True
    s_ = rc.uniform(0.7, 1.4); o.scale = (s_,) * 3
    CLOUDS.append((o, rc.uniform(-7, 7), rc.uniform(7.0, 15.0), rc.uniform(-3.2, -0.9) if k % 4 else rc.uniform(0.8, 2.0), rc.uniform(0.8, 1.3)))
WING = bl.box("wing", (2.3, 5.0, -0.35), (5.0, 1.6, 0.08), 0.04, rot=(0, math.radians(-6), math.radians(-28))); bl.assign(WING, wing_m)
WTIP = bl.box("winglet", (4.45, 3.95, -0.05), (0.12, 0.6, 0.7), 0.03, rot=(math.radians(10), 0, math.radians(-28))); bl.assign(WTIP, wing_m)
# head (faces +x, z up), from D27's porcelain head
HEADR = link(bpy.data.objects.new("head_root", None)); HEADR.location = (-0.3, -0.25, 0.95); HEADR.scale = (0.78,) * 3
mb = bpy.data.metaballs.new("head"); mb.resolution = 0.03; mb.render_resolution = 0.014; mb.threshold = 0.6
mball(mb, (-0.05, 0, 0.16), 0.86, "ELLIPSOID", sx=0.95, sy=0.8, sz=0.9)
mball(mb, (0.22, 0, -0.1), 0.6, "ELLIPSOID", sx=0.8, sy=0.85, sz=1.0)
mball(mb, (0.27, 0, -0.42), 0.32, "ELLIPSOID", sx=1.0, sy=1.3, sz=0.8)
mball(mb, (0.36, 0, 0.12), 0.16, "ELLIPSOID", sx=0.6, sy=1.9, sz=0.45)
mball(mb, None, 0.12, "CAPSULE", a=(0.44, 0, 0.05), b=(0.6, 0, -0.13))
mball(mb, (0.61, 0, -0.15), 0.125)
for s_ in (-1, 1):
    mball(mb, (0.53, 0.085 * s_, -0.19), 0.085)
    mball(mb, (-0.06, 0.44 * s_, -0.02), 0.16, "ELLIPSOID", sx=0.7, sy=0.42, sz=1.3)
mball(mb, None, 0.32, "CAPSULE", a=(-0.08, 0, -0.5), b=(-0.1, 0, -0.85))
mball(mb, (-0.12, 0, -1.22), 0.98, "ELLIPSOID", sx=0.55, sy=1.55, sz=0.45)
head = link(bpy.data.objects.new("head", mb)); head = to_mesh(head); head.name = "head"; head.parent = HEADR
for pg in head.data.polygons: pg.use_smooth = True
bl.assign(head, porc_m)
EAR_L = Vector((-0.06, -0.5, -0.02))                                # local ear point (camera side)
# ear opening: a small dark dimple + a soft rim on the camera-side ear
EARHOLE = sphere("earhole", 1.0, bl.mat_basic("earhole", (0.62, 0.5, 0.48), rough=0.3, coat=0.6), seg=24); EARHOLE.parent = HEADR
EARHOLE.location = EAR_L + Vector((0.0, 0.02, -0.01)); EARHOLE.scale = (0.03, 0.025, 0.04)
HELIX = tube("helix", [tuple(EAR_L + Vector((x, 0.0, z))) for x, z in ((0.02, 0.18), (-0.08, 0.17), (-0.13, 0.05), (-0.12, -0.08), (-0.06, -0.17), (0.01, -0.2))], 0.03, porc_m)
HELIX.parent = HEADR
SEAT = bl.box("seat", (-0.95, 0.15, 0.55), (0.6, 1.4, 1.9), 0.18); bl.assign(SEAT, seat_m)
for pg in SEAT.data.polygons: pg.use_smooth = True
CFLOOR = bl.box("cabfloor", (0, 0, -1.2), (12, 12, 0.1), 0.0); bl.assign(CFLOOR, floor_m)

# ---------------- EAR set (cut-away block, x-z plane facing -y; front face y = 0.2) ----------------
FY = 0.2
import bmesh
def halve(o, thick=0.025):
    """keep the back half (y >= FY) of a closed mesh: an open shell whose inside faces the camera"""
    apply_mods(o)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, FY, 0), plane_no=(0, -1, 0), clear_outer=True)
    bm.to_mesh(o.data); bm.free(); o.matrix_world.identity()
    for pg in o.data.polygons: pg.use_smooth = True
    so = o.modifiers.new("sol", "SOLIDIFY"); so.thickness = thick; so.offset = 1.0
    return o
PLATE = bl.box("plate", tuple(E + Vector((2.1, 0.9, -1.0))), (9.4, 0.6, 12.0), 0.0); bl.assign(PLATE, bone_m)
CANAL_Z = 1.0; DRUM_X = -0.3; DRUM_R = 0.34
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.3, depth=2.45, location=tuple(E + Vector((DRUM_X - 1.225, FY, CANAL_Z))), rotation=(0, math.radians(90), 0))
CANAL = bpy.context.object; CANAL.name = "canal"; bl.assign(CANAL, canal_m)
_bm = bmesh.new(); _bm.from_mesh(CANAL.data); bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if len(f.verts) > 4], context="FACES"); _bm.to_mesh(CANAL.data); _bm.free()
halve(CANAL)
for z0, z1 in ((CANAL_Z + 0.3, 3.6), (-6.0, CANAL_Z - 0.3)):
    o = bl.box("skin", tuple(E + Vector((-2.62, 0.55, (z0 + z1) / 2))), (0.3, 0.7, z1 - z0), 0.02); bl.assign(o, skin_m)
POCKET_C = Vector((0.32, 0, 1.05))
pc = sphere("pocket", 1.0, muc_m, loc=tuple(E + POCKET_C + Vector((0, FY, 0))), seg=64); pc.scale = (0.62, 0.32, 0.64); halve(pc)
TUBE_PTS = [(0.62, 0.62), (0.9, 0.05), (1.15, -0.7), (1.42, -1.35), (1.62, -1.95)]
tc_ = tube("tube", [tuple(E + Vector((x, FY, z))) for x, z in TUBE_PTS], 0.11, muc_m, res=24, caps=False); tc_ = to_mesh(tc_); halve(tc_)
THROAT_C = Vector((1.85, 0, -2.5))
thc = sphere("throat", 1.0, muc_m, loc=tuple(E + THROAT_C + Vector((0, FY, 0))), seg=64); thc.scale = (0.95, 0.34, 0.62); halve(thc)
# eardrum: polar membrane mesh in the y-z plane at x = DRUM_X, deformed per frame
NR, NS = 10, 56
dv = [(0.0, 0.0, 0.0)]
for i in range(1, NR + 1):
    r = DRUM_R * i / NR
    for j in range(NS):
        a = 2 * math.pi * j / NS; dv.append((0.0, r * math.cos(a), r * math.sin(a)))
df = []
for j in range(NS): df.append((0, 1 + j, 1 + (j + 1) % NS))
for i in range(1, NR):
    for j in range(NS):
        a0 = 1 + (i - 1) * NS + j; a1 = 1 + (i - 1) * NS + (j + 1) % NS; b0 = a0 + NS; b1 = a1 + NS; df.append((a0, b0, b1, a1))
me = bpy.data.meshes.new("drum"); me.from_pydata(dv, [], df); me.update()
DRUM = link(bpy.data.objects.new("drum", me)); bl.assign(DRUM, drum_m)
DRUM.location = E + Vector((DRUM_X, FY - 0.02, CANAL_Z))
for pg in DRUM.data.polygons: pg.use_smooth = True
sol = DRUM.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.018; sol.offset = 0
DRUM_R0 = [Vector(v) for v in dv]
bpy.ops.mesh.primitive_torus_add(major_radius=DRUM_R + 0.01, minor_radius=0.035, major_segments=64, minor_segments=12)
DRING = bpy.context.object; DRING.name = "drum_ring"; bl.assign(DRING, ossi_m)
for pg in DRING.data.polygons: pg.use_smooth = True
DRING.location = DRUM.location; DRING.rotation_euler = (0, math.radians(90), 0)
HAMMER = tube("hammer", [(0, 0, 0), (0.12, 0, 0.18), (0.2, 0, 0.36)], 0.035, ossi_m)
HHEAD = sphere("hammer_head", 0.075, ossi_m, seg=24)
ANVIL = tube("anvil", [(0, 0, 0), (0.18, 0, 0.02), (0.3, 0, -0.12)], 0.03, ossi_m)
# valves (the seal near the throat end of the tube)
VC = Vector((1.5, 0, -1.6)); VD = (Vector((1.62, 0, -1.95)) - Vector((1.42, 0, -1.35))).normalized()
VN = Vector((VD.z, 0, -VD.x)) * -1
VALVES = []
for s_ in (-1, 1):
    o = sphere(f"valve{s_}", 1.0, valve_m, seg=32); o.scale = (0.075, 0.09, 0.2)
    o.rotation_euler = (0, math.atan2(VD.x, VD.z), 0); VALVES.append((o, s_))
# air specks
rd = random.Random(3)
def canal_pt():
    x = rd.uniform(-2.5, DRUM_X - 0.06); a = rd.uniform(math.pi * 0.05, math.pi * 0.95); r = rd.uniform(0.0, 0.24)
    return Vector((x, FY + r * math.sin(a) * 0.9, CANAL_Z + r * math.cos(a) * 1.0 * (1 if rd.random() < 0.5 else -1)))
CANAL_SP = [(ico(f"ca{k}", 0.038, air_m, 2), canal_pt(), rd.uniform(0, 6.28), rd.uniform(0.6, 1.3)) for k in range(48)]
def pocket_pt():
    while True:
        p = Vector((rd.uniform(-0.25, 0.9), rd.uniform(0.02, 0.25), rd.uniform(0.5, 1.6)))
        q = Vector(((p.x - POCKET_C.x) / 0.55, (p.y - FY) / 0.3, (p.z - POCKET_C.z) / 0.56))
        if q.length < 0.9 and p.x > DRUM_X + 0.08: return Vector((p.x, FY + abs(p.y - FY) * 0.6 + 0.02, p.z))
POCKET_SP = [(ico(f"po{k}", 0.038, air_m, 2), pocket_pt(), rd.uniform(0, 6.28), rd.uniform(0.6, 1.3)) for k in range(36)]
def throat_pt():
    while True:
        p = Vector((rd.uniform(-0.8, 0.8), 0, rd.uniform(-0.5, 0.5)))
        if (p.x / 0.8) ** 2 + (p.z / 0.5) ** 2 < 0.8: return THROAT_C + Vector((p.x, FY + rd.uniform(0.03, 0.22), p.z))
THROAT_SP = [(ico(f"th{k}", 0.04, air_m, 2), throat_pt(), rd.uniform(0, 6.28), rd.uniform(0.6, 1.3)) for k in range(26)]
# tube path polyline (throat end -> pocket), for the rush of air
def catmull(pts, n=60):
    P_ = [Vector(p) for p in pts]; P_ = [P_[0]] + P_ + [P_[-1]]; out = []
    for s in range(1, len(P_) - 2):
        for k in range(n // (len(P_) - 3)):
            u = k / (n // (len(P_) - 3)); p0_, p1_, p2_, p3_ = P_[s - 1], P_[s], P_[s + 1], P_[s + 2]
            out.append(0.5 * ((2 * p1_) + (-p0_ + p2_) * u + (2 * p0_ - 5 * p1_ + 4 * p2_ - p3_) * u * u + (-p0_ + 3 * p1_ - 3 * p2_ + p3_) * u ** 3))
    out.append(P_[-2]); return out
PATH = catmull([(x, FY + 0.06, z) for x, z in reversed([(0.3, 0.95)] + TUBE_PTS + [(1.85, -2.45)])], 80)
def path_at(u):
    u = clamp(u) * (len(PATH) - 1); k = min(len(PATH) - 2, int(u)); return PATH[k].lerp(PATH[k + 1], u - k)
RUSH = [(ico(f"ru{k}", 0.036, air_m, 2), k / 22.0) for k in range(22)]
EFLOOR = bl.box("earbackdrop", tuple(E + Vector((0, 3.0, 0))), (30, 0.1, 30), 0.0); bl.assign(EFLOOR, emit_mat("ebk", (0.015, 0.02, 0.045), 1.0)[0])

# ---------------- lights + camera ----------------
bl.area_light(tuple(WINC + Vector((0.2, 1.2, 0.4))), tuple(HEADR.location + Vector((0.2, 0, 0.2))), 700, 1.4, (1.0, 0.97, 0.92))   # window light
bl.area_light((-1.8, -2.4, 2.2), tuple(HEADR.location), 90, 2.5, (0.75, 0.82, 1.0))                                             # cool key
bl.area_light((-2.4, 1.2, 1.8), tuple(HEADR.location + Vector((0, 0, 0.3))), 220, 1.2, (1.0, 0.75, 0.6))                      # warm rim
bl.area_light((0.3, -0.6, 3.2), (0.4, 0.8, 1.3), 160, 2.5, (1.0, 0.85, 0.65))                                                   # warm cabin overhead
bl.area_light(tuple(E + Vector((1.5, -4.0, 3.5))), tuple(E + Vector((0, 0, 0))), 200, 4.0, (1.0, 0.96, 0.9))                      # ear key
bl.area_light(tuple(E + Vector((-4.0, -2.5, -1.0))), tuple(E + Vector((0, 0, 0))), 140, 3.0, (0.55, 0.7, 1.0))                     # ear cool fill
bl.area_light(tuple(E + Vector((3.5, -1.5, 2.5))), tuple(E + Vector((0, 0, 0.5))), 160, 2.0, (1.0, 0.6, 0.65))                     # ear warm side
for L_ in [o for o in bpy.data.objects if o.type == "LIGHT"]:
    try: L_.visible_camera = False; L_.visible_transmission = False; L_.visible_glossy = False
    except Exception: pass
cam = bl.camera((0, -2.6, 1.6), (0, 0, 0.1), lens=40); cam.data.dof.use_dof = True
sc.camera = cam
EARW = lambda: HEADR.matrix_world @ EAR_L
DRUMV = E + Vector((DRUM_X, FY, CANAL_Z)); POCKV = E + POCKET_C + Vector((0, FY, 0)); VALV = E + VC + Vector((0, FY, 0))
THRV = E + THROAT_C + Vector((0, FY, 0)); TUBEM = E + Vector((1.05, FY, -0.4))


def cam_pose(t):
    """(location, target, lens, fstop)"""
    ear = EARW()
    if t < B0:                                   # A: passenger by the window, clouds rushing, slow push toward the ear
        u = ease(prog(t, 0, B0))
        return vlerp((-0.02, -2.7, 1.4), (-0.08, -2.4, 1.38), u), vlerp(Vector((0.0, 0.2, 1.2)), ear.lerp(WINC, 0.42) + Vector((0, 0, 0.08)), u), 36, 5.0
    if t < C0:                                   # B: cut-away wide, tube glowing (ear -> throat)
        u = ease(prog(t, B0, C0 - B0))
        return vlerp(E + Vector((0.0, -6.5, 0.5)), E + Vector((0.1, -5.9, 0.35)), u), E + Vector((0.1, 0, -0.6)), 25, 9.0
    if t < D0:                                   # C: close on the sealed valves
        u = ease(prog(t, C0, D0 - C0))
        return vlerp(VALV + Vector((-0.4, -1.9, 0.45)), VALV + Vector((-0.3, -1.6, 0.35)), u), VALV, 40, 4.0
    if t < E0:                                   # D: the window + passenger, plane banking down through clouds
        u = ease(prog(t, D0, E0 - D0))
        return vlerp((0.75, -1.7, 1.25), (0.68, -1.45, 1.22), u), WINC + Vector((0, 0.5, -0.05)), 30, 6.0
    if t < F0:                                   # E: eardrum close, air pushing on it
        u = ease(prog(t, E0, F0 - E0))
        return vlerp(DRUMV + Vector((-0.55, -2.1, 0.25)), DRUMV + Vector((-0.45, -1.85, 0.2)), u), DRUMV + Vector((-0.12, 0, 0)), 38, 4.0
    if t < G0:                                   # F: slide past the eardrum
        u = ease(prog(t, F0, G0 - F0))
        return vlerp(DRUMV + Vector((-0.5, -2.2, 0.15)), DRUMV + Vector((0.1, -2.1, 0.12)), u), DRUMV + vlerp((0.0, 0, 0), (0.45, 0, 0), u), 38, 5.0
    if t < H0:                                   # G: the air pocket
        u = ease(prog(t, G0, H0 - G0))
        return vlerp(POCKV + Vector((0.25, -2.1, 0.2)), POCKV + Vector((0.15, -1.8, 0.15)), u), POCKV, 40, 5.0
    if t < I0:                                   # H: window close: clouds sliding up (descending)
        u = ease(prog(t, H0, I0 - H0))
        return vlerp((0.25, -1.6, 1.1), (0.3, -1.3, 1.12), u), WINC + Vector((-0.2, 0.3, -0.1)), 30, 6.0
    if t < J0:                                   # I: wide on canal + drum + pocket, cabin air floods in
        u = ease(prog(t, I0, J0 - I0))
        return vlerp(E + Vector((-1.0, -4.2, 1.5)), E + Vector((-0.85, -3.8, 1.4)), u), E + Vector((-0.9, 0, 0.95)), 46, 8.0
    if t < K0:                                   # J: both sides of the eardrum
        u = ease(prog(t, J0, K0 - J0))
        return vlerp(DRUMV + Vector((0.0, -3.0, 0.35)), DRUMV + Vector((0.0, -2.7, 0.3)), u), DRUMV + Vector((0.0, 0, 0.02)), 40, 6.0
    if t < L0:                                   # K: signature: the eardrum dents in (low 3/4 close)
        u = ease(prog(t, K0, L0 - K0))
        return vlerp(DRUMV + Vector((-0.95, -1.6, 0.55)), DRUMV + Vector((-0.8, -1.35, 0.45)), u), DRUMV + Vector((0.05, 0, -0.02)), 42, 3.6
    if t < M0:                                   # L: travel down the tube
        u = ease(prog(t, L0, M0 - L0))
        a = POCKV + Vector((0.2, 0, -0.3)); b = TUBEM + Vector((0.25, 0, -0.45))
        return a.lerp(b, u) + Vector((-0.3, -2.4, 0.4)), a.lerp(b, u), 36, 6.0
    if t < N0:                                   # M: the back of the throat
        u = ease(prog(t, M0, N0 - M0))
        return vlerp(THRV + Vector((-0.4, -3.0, 1.2)), THRV + Vector((-0.3, -2.7, 1.0)), u), THRV + Vector((-0.15, 0, 0.45)), 36, 7.0
    if t < O0:                                   # N: valves part
        u = ease(prog(t, N0, O0 - N0))
        return vlerp(VALV + Vector((-0.25, -1.75, 0.35)), VALV + Vector((-0.2, -1.5, 0.3)), u), VALV, 40, 4.0
    if t < P0:                                   # O: air rushes up into the pocket, the eardrum snaps flat
        u = ease(prog(t, O0, P0 - O0))
        return vlerp(E + Vector((0.55, -4.3, 0.2)), E + Vector((0.35, -3.9, 0.45)), u), E + vlerp((0.6, 0, -0.35), (0.1, 0, 0.7), u), 40, 8.0
    u = ease(prog(t, P0, DUR - P0))              # P: passenger by the window again (CTA)
    return vlerp((-0.02, -2.7, 1.4), (-0.08, -2.45, 1.38), u), Vector((0.0, 0.2, 1.2)), 36, 5.0


def canal_density(t):
    """fraction of the 48 canal specks shown (cabin air pressure)"""
    if t < I0: return 0.42
    if t < J0: return 0.42 + 0.58 * ease(prog(t, CHANGEW - 0.3, 1.2))
    return 1.0


def drum_bulge(t):
    """+1 = dented in (toward the pocket); 0 = flat"""
    if E0 <= t < F0: return 0.25 * ease(prog(t, PRESSW, 0.4)) + 0.05 * math.sin(t * 22)
    if I0 <= t < J0: return 0.45 * ease(prog(t, CHANGEW, 1.0))
    if J0 <= t < K0: return 0.5 + 0.03 * math.sin(t * 18)
    if K0 <= t < N0: return 0.5 + 0.5 * eout(prog(t, PUSHW - 0.1, 0.35)) + 0.02 * math.sin(t * 18)
    if N0 <= t < O0: return 1.0
    if O0 <= t < P0:
        u = (t - (POPW - 0.05))
        if u < 0: return 1.0 - 0.15 * ease(prog(t, RUSHW, POPW - RUSHW))
        return 0.85 * math.exp(-u * 7) * math.cos(u * 34)
    return 0.0


def valve_open(t):
    if N0 <= t < O0: return eout(prog(t, OPENW - 0.25, 0.4))
    if O0 <= t < P0: return 1.0 - ease(prog(t, POPW + 0.5, 0.6))
    return 0.0


def apply(t):
    cab = t < B0 or D0 <= t < E0 or H0 <= t < I0 or t >= P0
    sc.view_settings.exposure = 0.75 if cab else 0.0
    loc, tg, lens, fs = cam_pose(t)
    cam.location = loc; bl.look_at(cam, tg); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(loc) - Vector(tg)).length; cam.data.dof.aperture_fstop = fs
    # cabin: clouds rush past (cruise: -x); in D/H the plane descends (clouds rise); head bobs a little
    vz = 0.0
    if D0 <= t < E0: vz = 1.4 * (t - D0)
    if H0 <= t < I0: vz = 2.2 * (t - H0)
    for o, x0, y0, z0, sp in CLOUDS:
        x = ((x0 - 5.5 * sp * t + 8) % 16) - 8
        o.location = (WINC.x + x, y0, WINC.z + z0 + vz * (0.6 + 0.2 * sp))
    WING.rotation_euler = (math.radians(1.5 * math.sin(t * 1.3)), math.radians(-6 + 1.5 * math.sin(t * 0.9)), math.radians(-28))
    HEADR.rotation_euler = (0.02 * math.sin(t * 1.7), 0.015 * math.sin(t * 2.3), 0.03 * math.sin(t * 1.1))
    # eardrum shape
    b = drum_bulge(t)
    md = DRUM.data
    for k, v in enumerate(md.vertices):
        r0 = DRUM_R0[k]; rr = (r0.y ** 2 + r0.z ** 2) ** 0.5 / DRUM_R
        v.co.x = 0.17 * b * (1 - rr ** 2)
    md.update()
    hot = 0.0
    if K0 <= t < N0: hot = 1.2 * ease(prog(t, PUSHW, 0.3))
    if O0 <= t < P0: hot = max(0.0, 1.2 * (1 - prog(t, RUSHW, 0.3))) + 3.0 * bump(t, POPW + 0.02, 0.08)
    DRUM_E.default_value = hot
    DRUM_EC.default_value = (1.0, 0.35, 0.3, 1) if t < O0 + 0.05 or t < POPW - 0.1 else (0.6, 1.0, 0.7, 1)
    # tiny bones ride on the eardrum centre
    c_ = DRUMV + Vector((0.17 * b + 0.01, -0.03, 0.0))
    HAMMER.location = c_; HHEAD.location = c_ + Vector((0.2, 0, 0.36)); ANVIL.location = c_ + Vector((0.24, 0, 0.36))
    # valves: stuck (red glow) / open (apart, green)
    vo = valve_open(t)
    for o, s_ in VALVES:
        o.location = VALV + VN * s_ * (0.045 + 0.1 * vo) + Vector((0, -0.01, 0))
    stuck = 0.0
    if B0 <= t < D0: stuck = 0.6 + 0.9 * ease(prog(t, STUCKW - 0.1, 0.3)) * (0.75 + 0.25 * math.sin(t * 16))
    if L0 <= t < N0: stuck = 0.8 * ease(prog(t, THROATW - 0.6, 0.4))
    if N0 <= t < O0: stuck = 1.0
    VALVE_E.default_value = stuck if vo < 0.05 else 1.2 * (1 - prog(t, POPW, 0.5)) if t >= O0 else 1.4
    VALVE_EC.default_value = (1.0, 0.12, 0.1, 1) if vo < 0.05 else (0.25, 1.0, 0.45, 1)
    # specks
    cd = canal_density(t); push = 0.0
    if (E0 <= t < F0) or (I0 <= t < O0): push = 1.0
    for k, (o, base, ph, sp) in enumerate(CANAL_SP):
        o.hide_render = k >= int(round(cd * len(CANAL_SP)))
        a_ = t * 2.4 * sp + ph; dx = 0.06 * math.sin(a_) + push * 0.05 * (0.5 + 0.5 * math.sin(a_ * 1.7))
        o.location = E + base + Vector((dx, 0.0, 0.05 * math.cos(a_ * 0.8)))
    arrived = 0
    if O0 <= t < P0: arrived = sum(1 for _, d_ in RUSH if prog(t, RUSHW - 0.15 + d_ * 0.35, 0.55) >= 1)
    elif t >= P0: arrived = len(RUSH)
    npk = 12 if t < O0 else min(36, 12 + arrived)
    for k, (o, base, ph, sp) in enumerate(POCKET_SP):
        o.hide_render = k >= npk
        a_ = t * 1.6 * sp + ph
        o.location = E + base + Vector((0.04 * math.sin(a_), 0.0, 0.04 * math.cos(a_ * 0.9)))
    for o, base, ph, sp in THROAT_SP:
        a_ = t * 2.0 * sp + ph
        o.location = E + base + Vector((0.06 * math.sin(a_), 0.0, 0.05 * math.cos(a_ * 1.1)))
    for o, d_ in RUSH:
        u = prog(t, RUSHW - 0.15 + d_ * 0.35, 0.55) if O0 <= t < P0 else (prog(t, OPENW + d_ * 0.5, 2.0) * 0.12 if N0 <= t < O0 else 0)
        o.hide_render = not ((N0 <= t < P0) and 0 < u < 1)
        o.location = E + path_at(u)
    AIR_S.default_value = 3.0 + (3.0 * bump(t, POPW, 0.15) if O0 <= t < P0 else 0.0)


TRACK_PTS = {"ear": lambda: EARW(), "window": lambda: WINC.copy(), "drum": lambda: DRUMV.copy(),
             "canal": lambda: E + Vector((-1.3, FY, CANAL_Z)), "canal_l": lambda: E + Vector((-2.3, FY, CANAL_Z)),
             "pocket": lambda: POCKV.copy(), "valve": lambda: VALV.copy(), "throat": lambda: THRV.copy(),
             "tube": lambda: TUBEM.copy(), "tube_top": lambda: E + Vector((0.7, FY, 0.45)), "head": lambda: HEADR.matrix_world @ Vector((0.05, 0, 0.4))}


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
    track_all(); print("[bl] track.json written", flush=True)
    if os.environ.get("BL_TRACK_ONLY"): sys.exit()
    coarse = FRAMES[::4]; cs = set(coarse)
    order = coarse + [i for i in FRAMES if i not in cs]
    t0 = time.time(); done = 0
    for i in order:
        f = os.path.join(HERE, "shot", f"{i:04d}.png")
        if os.path.exists(f) and os.path.getsize(f) > 0: continue
        render(i, f); done += 1
        print(f"[bl] frame {i} ({done} done)  {(time.time() - t0) / done:.1f} s/frame", flush=True)
    open(os.path.join(HERE, "shot", "DONE"), "w").write(str(len(FRAMES)))
