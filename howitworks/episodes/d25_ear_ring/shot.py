"""D25 Blender hero scene — why your ears ring after concerts.
One scene, several sets far apart (the camera jumps between them on each cut):
  origin  : concert speaker stack (big woofer pumping, sound rings flying at the camera, magenta/blue stage beams)  [hook A]
  x = 30  : exploded labelled stack of the ear: outer ear / ear canal / eardrum / tiny bones / cochlea / tiny hairs  [hook B]
  x = 70  : the hair field: a pink strip of tissue with 4 rows of hair bundles (1 straight inner row + 3 chevron rows), which
            sway in a travelling wave; signal beads run down nerve threads; a loud red wave whips them and some get damaged
            (splayed); later the ringing fades but the damaged bundles stay damaged.   [hook C, E, F, G, I]
  x = -30 : the eardrum: a pearly membrane in a bone ring, vibrating (twist: "not your eardrum")  [D]
  x = -70 : orange foam earplugs (CTA ending)  [J]
Frame i -> t = i/30, everything timed from timings.json. Writes shot/NNNN.png + shot/track.json.
Run:  BL_TEST=<frame,...> bash ../../tools/blender/render.sh shot.py   |   bash ../../tools/blender/render.sh shot.py
"""
import sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy, bmesh
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]

# phrase map: 0 that ringing after a concert? | 1 it's your ear warning you. | 2 it's not your eardrum. | 3 it's tiny hairs.
# 4 deep inside your ear, | 5 rows of tiny hairs sway with sound. | 6 they turn every wobble | 7 into a signal for your brain.
# 8 a loud concert shakes them too hard, | 9 and damages them. | 10 your brain turns up the volume to make up for it,
# 11 and you hear a ring. | 12 it usually fades in a day or two, | 13 but damaged hairs never grow back.
# 14 earplugs at concerts: | 15 yes or no? | 16 tell me in the comments.
STK0 = 0.95; GRD0 = 2.0; WARNW = kw(1); D0 = p0(2) - 0.08; DRUMW = kw(2); E0 = p0(3) - 0.1; HAIRW = kw(3)
E2 = p0(4) - 0.1; SWAYW = kw(5); E3 = SWAYW - 0.05; BUTW = p0(13); F0 = p0(6) - 0.12; SIGW = kw(7); G0 = p0(8) - 0.12; HARDW = kw(8); DMGW = kw(9)
H0 = p0(10) - 0.12; I0 = p0(12) - 0.14; DAYW = kw(12); NEVW = kw(13); J0 = p0(14) - 0.02; YESW = kw(15); CTA0 = p1(16) + 0.15
RANGES = [(0.0, H0 + 0.05), (I0 - 0.05, DUR + 0.05)]     # H0..I0 = the flat white volume card (2D only)
FRAMES = [i for i in range(int(DUR * 30) + 1) if any(a <= i / 30 <= b for a, b in RANGES)]


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def prog(t, t0, d): return clamp((t - t0) / d)
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def lerp_(a, b, u): return a + (b - a) * u
def bump(t, c, w): return math.exp(-((t - c) / w) ** 2)


sc = bl.reset()
sc.cycles.transparent_max_bounces = 16
WBG = sc.world.node_tree.nodes["Background"].inputs[0]


def new_col(name, parent=None, link=True):
    c = bpy.data.collections.new(name)
    if link: (parent or sc.collection).children.link(c)
    return c


def put(o, col):
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o); return o


def mat(name, color, rough=0.4, metal=0.0, coat=0.0, emit=None, es=0.0, sss=0.0):
    m = bl.mat_basic(name, color, rough=rough, metal=metal, coat=coat, emit=emit or (0, 0, 0), emit_str=es, sss=sss)
    b = m.node_tree.nodes["Principled BSDF"]
    return m, b


def fade_mat(name, colr, es):
    """emission + transparency mix (for rings / beams): returns (material, strength socket, alpha socket)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
    out = nt.nodes["Material Output"]
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*colr, 1); em.inputs[1].default_value = es
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader"); mix.inputs[0].default_value = 1.0
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m, em.inputs[1], mix.inputs[0]


def bx(name, loc, dims, m, col, bevel=0.01):
    o = bl.box(name, (0, 0, 0), dims, bevel); o.location = loc; bl.assign(o, m); return put(o, col)


def sphere(name, r, m, col, seg=16, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=max(6, seg // 2), location=loc); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return put(o, col)


def cyl(name, r, h, m, col, loc=(0, 0, 0), rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return put(o, col)


def lathe(name, prof, m, col, seg=64):
    """surface of revolution around local Z from a list of (r, z)"""
    bm_ = bmesh.new(); rings = []
    for r, z in prof:
        ring_ = [bm_.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)]
        rings.append(ring_)
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(seg):
            bm_.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m); return o


def tube(name, pts, r, m, col, taper=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        sp.points[k].co = (*p, 1); sp.points[k].radius = taper(k / (len(pts) - 1)) if taper else 1.0
    cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); col.objects.link(o); cu.materials.append(m); return o


# ---------------- materials ----------------
M_CAB, _ = mat("cabinet", (0.025, 0.026, 0.03), rough=0.45, coat=0.15)
bl.mat_noise_bump(M_CAB, scale=120.0, strength=0.15)
M_CONE, _ = mat("cone", (0.03, 0.03, 0.035), rough=0.62)
bl.mat_noise_bump(M_CONE, scale=90.0, strength=0.25)
M_SURR, _ = mat("surround", (0.02, 0.02, 0.02), rough=0.35, coat=0.4)
M_CAP, _ = mat("dustcap", (0.05, 0.05, 0.06), rough=0.2, metal=0.6, coat=0.6)
M_RIMMET, _ = mat("rim_metal", (0.55, 0.56, 0.6), rough=0.25, metal=1.0)
M_FLOOR, _ = mat("floor", (0.02, 0.02, 0.025), rough=0.25)
M_RING, E_RING, A_RING = fade_mat("soundring", (1.0, 0.1, 0.55), 4.0)
M_BEAM1, E_BEAM1, _ = fade_mat("beam_mag", (1.0, 0.15, 0.6), 1.2)
M_BEAM2, E_BEAM2, _ = fade_mat("beam_blue", (0.25, 0.45, 1.0), 1.2)
M_PLATE, _ = mat("plate", (0.03, 0.033, 0.045), rough=0.25, coat=0.5)
EDGE_COLS = [(1.0, 0.3, 0.7), (0.85, 0.35, 1.0), (0.55, 0.45, 1.0), (0.35, 0.6, 1.0), (0.25, 0.8, 1.0), (0.3, 1.0, 0.85)]
M_EDGES = [mat(f"pedge{k}", (0.1, 0.1, 0.1), emit=c, es=4.0)[0] for k, c in enumerate(EDGE_COLS)]
M_SKIN, _ = mat("skin", (0.86, 0.6, 0.5), rough=0.45, sss=0.25)
M_BONE, _ = mat("bone", (0.93, 0.89, 0.8), rough=0.4, coat=0.2)
M_DRUM, B_DRUM = mat("drum", (0.78, 0.66, 0.7), rough=0.25, coat=0.6, sss=0.2)
B_DRUM.inputs["Transmission Weight"].default_value = 0.35
M_TISSUE, B_TISSUE = mat("tissue", (0.78, 0.26, 0.36), rough=0.42, coat=0.25, emit=(1.0, 0.08, 0.06), es=0.0, sss=0.15)
bl.mat_noise_bump(M_TISSUE, scale=9.0, strength=0.15)
E_TISSUE = B_TISSUE.inputs["Emission Strength"]
M_CELLTOP, _ = mat("celltop", (0.95, 0.72, 0.72), rough=0.3, coat=0.4)
M_HAIR, B_HAIR = mat("hair", (0.95, 0.94, 0.97), rough=0.22, coat=0.7, emit=(0.6, 0.8, 1.0), es=0.0)
E_HAIR = B_HAIR.inputs["Emission Strength"]
M_HAIRD, B_HAIRD = mat("hair_dmg", (0.82, 0.78, 0.8), rough=0.35, coat=0.3, emit=(1.0, 0.12, 0.08), es=0.0)
E_HAIRD = B_HAIRD.inputs["Emission Strength"]
M_NERVE, _ = mat("nerve", (0.9, 0.85, 0.7), rough=0.4, emit=(1.0, 0.85, 0.5), es=0.25)
M_BEAD, B_BEAD = mat("bead", (0.4, 0.9, 1.0), emit=(0.3, 0.9, 1.0), es=0.0)
E_BEAD = B_BEAD.inputs["Emission Strength"]
M_FOAM, _ = mat("foam", (1.0, 0.42, 0.08), rough=0.85, sss=0.1)
bl.mat_noise_bump(M_FOAM, scale=160.0, strength=0.7)
M_BACKDROP, _ = mat("backdrop", (0.02, 0.022, 0.03), rough=0.6)

# ---------------- origin: concert speaker stack ----------------
C_SPK = new_col("SPEAKER")
CONES = []


def speaker(name, loc, scale=1.0):
    x0, y0, z0 = loc; s = scale
    bx(name + "_cab", (x0, y0, z0), (1.5 * s, 1.0 * s, 2.05 * s), M_CAB, C_SPK, 0.03 * s)
    bx(name + "_baf", (x0, y0 - 0.5 * s, z0), (1.38 * s, 0.02 * s, 1.93 * s), M_SURR, C_SPK, 0.01 * s)
    parts = []
    for (zz, R) in ((-0.38, 0.56), (0.62, 0.2)):
        rim = lathe(name + f"_rim{zz}", [(R * 1.12 * s, 0.0), (R * 1.12 * s, 0.03 * s), (R * 1.02 * s, 0.035 * s), (R * 1.02 * s, 0.0)], M_RIMMET, C_SPK)
        rim.rotation_euler = (math.pi / 2, 0, 0); rim.location = (x0, y0 - 0.51 * s, z0 + zz * s)
        holder = bpy.data.objects.new(name + f"_drv{zz}", None); sc.collection.objects.link(holder)
        holder.rotation_euler = (math.pi / 2, 0, 0); holder.location = (x0, y0 - 0.5 * s, z0 + zz * s)
        sur = lathe(name + f"_sur{zz}", [(R * 1.02 * s, 0.0)] + [(R * s * (0.92 + 0.08 * math.cos(math.pi * k / 8)), 0.04 * s * math.sin(math.pi * k / 8)) for k in range(9)], M_SURR, C_SPK)
        cone = lathe(name + f"_cone{zz}", [(R * 0.86 * s, 0.0), (R * 0.6 * s, -0.12 * s * R / 0.56), (R * 0.32 * s, -0.24 * s * R / 0.56), (R * 0.3 * s, -0.24 * s * R / 0.56)], M_CONE, C_SPK)
        cap = lathe(name + f"_cap{zz}", [(R * 0.3 * s * math.cos(math.pi / 2 * k / 8), -0.24 * s * R / 0.56 + 0.12 * s * R * math.sin(math.pi / 2 * k / 8)) for k in range(9)], M_CAP, C_SPK)
        for o in (sur, cone, cap): o.parent = holder
        sur.rotation_euler = (math.pi, 0, 0); cone.rotation_euler = (math.pi, 0, 0); cap.rotation_euler = (math.pi, 0, 0)
        parts.append(holder)
    CONES.append((parts, s))


speaker("spkA", (0, 0, 0), 1.0)
speaker("spkB", (0.1, 0.25, 2.12), 1.0)
speaker("spkC", (-1.75, 0.9, 0.0), 1.0)
speaker("spkD", (1.85, 1.0, 0.0), 1.0)
bx("spk_floor", (0, 0, -1.06), (30, 30, 0.02), M_FLOOR, C_SPK, 0)
BEAMS = []
for k, (x, ang, m_) in enumerate(((-2.5, 0.35, M_BEAM1), (2.6, -0.32, M_BEAM2), (-0.8, 0.12, M_BEAM2), (1.2, -0.15, M_BEAM1))):
    b_ = lathe(f"beam{k}", [(0.02, 0.0), (0.55, -7.0)], m_, C_SPK, seg=32)
    b_.location = (x, 3.2, 5.5); b_.rotation_euler = (0.35, ang, 0); BEAMS.append(b_)
RINGS = []
for k in range(4):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.6, minor_radius=0.009, major_segments=96, minor_segments=8)
    o = bpy.context.object; o.name = f"ring{k}"; bl.assign(o, M_RING); put(o, C_SPK); o.rotation_euler = (math.pi / 2, 0, 0)
    RINGS.append(o)

# ---------------- hair bundle collections (instanced) ----------------
def bundle(colname, chevron=True, broken=False, seed=0):
    C = new_col(colname, link=False); rnd = random.Random(seed)
    disc = sphere(colname + "_top", 1.0, M_CELLTOP, C, 24); disc.scale = (0.17, 0.1, 0.03)
    heights = (0.15, 0.25, 0.37)
    for r_, h in enumerate(heights):
        for j in range(-3, 4):
            x = j * 0.042; y = r_ * 0.045 + (abs(j) * 0.024 if chevron else 0.0)
            hh = h * (1.0 - 0.06 * abs(j))
            tilt_x, tilt_y = 0.0, 0.0
            if broken:
                hh *= rnd.uniform(0.55, 1.0); tilt_x = rnd.uniform(-1.1, -0.4); tilt_y = rnd.uniform(-0.6, 0.6)
            piv = bpy.data.objects.new(f"{colname}_p{r_}{j}", None); C.objects.link(piv)
            piv.location = (x, y, 0.0); piv.rotation_euler = (tilt_x, tilt_y, 0)
            rod = cyl(f"{colname}_r{r_}{j}", 0.0125, hh, M_HAIRD if broken else M_HAIR, C, loc=(0, 0, hh / 2), verts=12)
            tip = sphere(f"{colname}_t{r_}{j}", 0.0125, M_HAIRD if broken else M_HAIR, C, 10, loc=(0, 0, hh))
            rod.parent = piv; tip.parent = piv
    return C


C_BUN = bundle("BUN", chevron=True)
C_BUNI = bundle("BUNI", chevron=False)
C_BUND = bundle("BUND", chevron=True, broken=True, seed=5)

# ---------------- x = 70: the hair field ----------------
HX = Vector((70, 0, 0))
C_HAIR = new_col("HAIRFIELD")
bx("tissue", tuple(HX + Vector((0, -0.05, -0.2))), (11, 2.2, 0.4), M_TISSUE, C_HAIR, 0.12)
bx("tissue_under", tuple(HX + Vector((0, 0.5, -0.9))), (11, 3.2, 1.0), M_TISSUE, C_HAIR, 0.3)
bx("hair_floor", tuple(HX + Vector((0, 0, -1.6))), (40, 40, 0.02), M_FLOOR, C_HAIR, 0)
ROW_Y = (0.55, 0.0, -0.35, -0.7)
NCOL = 28; SPACE = 0.36
BUNDLES = []                      # (empty, x, row, damaged_flag)
random.seed(21)
for r_, y in enumerate(ROW_Y):
    for k in range(NCOL):
        x = (k - (NCOL - 1) / 2) * SPACE + (0.18 if r_ % 2 else 0.0)
        e = bpy.data.objects.new(f"b{r_}_{k}", None); e.instance_type = "COLLECTION"
        e.instance_collection = C_BUNI if r_ == 0 else C_BUN
        e.location = HX + Vector((x, y, 0.0)); e.rotation_euler = (0, 0, random.uniform(-0.05, 0.05))
        sc.collection.objects.link(e)
        dmg = r_ >= 1 and abs(x) < 3.2 and random.random() < 0.32
        BUNDLES.append([e, x, r_, dmg])
# make sure a few hero bundles near the middle are damaged (tracked for the 2D circles)
HERO_DMG = []
for want in ((-0.7, 1), (0.4, 2), (1.3, 1)):
    best = min((b for b in BUNDLES if b[2] == want[1]), key=lambda b: abs(b[1] - want[0])); best[3] = True; HERO_DMG.append(best)
HERO_B = min((b for b in BUNDLES if b[2] == 3), key=lambda b: abs(b[1] - 0.0))     # the close-up bundle (front row, centre)
HERO_B[3] = False
# nerve threads from the inner-row cells down the front of the tissue strip, with signal beads
NERVES = []
for k in range(0, NCOL, 2):
    x = (k - (NCOL - 1) / 2) * SPACE
    pts = []
    for j in range(13):
        u = j / 12
        pts.append(tuple(HX + Vector((x * (1 - 0.35 * u) - 1.2 * u * u, lerp_(-1.18, -1.9, u), lerp_(-0.15, -1.45, u ** 1.3)))))
    NV = tube(f"nerve{k}", pts, 0.018, M_NERVE, C_HAIR)
    beads = [sphere(f"bead{k}_{q}", 0.04, M_BEAD, C_HAIR, 12) for q in range(2)]
    NERVES.append((pts, beads, random.uniform(0, 1), NV))
WAVE = []
for k in range(2):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.05, major_segments=128, minor_segments=10)
    o = bpy.context.object; o.name = f"loudwave{k}"; put(o, C_HAIR); WAVE.append(o)
M_WAVE, E_WAVE, A_WAVE = fade_mat("loudwave", (1.0, 0.04, 0.02), 2.2)
for o in WAVE: bl.assign(o, M_WAVE)

# ---------------- x = 30: exploded ear stack ----------------
SX = Vector((30, 0, 0))
C_STK = new_col("STACK")
PLATES = []
PLW, PLD = 1.5, 1.0
for k in range(6):
    pl_ = bpy.data.objects.new(f"plate{k}", None); sc.collection.objects.link(pl_); PLATES.append(pl_)
    p_ = bx(f"plate_slab{k}", (0, 0, -0.02), (PLW, PLD, 0.03), M_PLATE, C_STK, 0.012); p_.parent = pl_
    for q, (x, y, w_, h_) in enumerate(((0, PLD / 2, PLW, 0.014), (0, -PLD / 2, PLW, 0.014), (PLW / 2, 0, 0.014, PLD), (-PLW / 2, 0, 0.014, PLD))):
        e_ = bx(f"plate_edge{k}{q}", (x, y, -0.005), (w_, h_, 0.012), M_EDGES[k], C_STK, 0.003); e_.parent = pl_
# 0 outer ear (two flattened tori, an ear-like C), 1 ear canal (tube), 2 eardrum, 3 tiny bones, 4 cochlea, 5 tiny hairs
def child(k, o, loc=(0, 0, 0), rot=(0, 0, 0)):
    o.parent = PLATES[k]; o.location = loc; o.rotation_euler = rot; return o
for q, (R, r, sy) in enumerate(((0.36, 0.075, 1.45), (0.2, 0.05, 1.3))):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=16)
    o = bpy.context.object; o.name = f"ear_t{q}"; bl.assign(o, M_SKIN); put(o, C_STK)
    for p in o.data.polygons: p.use_smooth = True
    o.scale = (1.0, sy, 0.6); child(0, o, (0.05 * q, 0.03 * q, 0.07))
o = sphere("ear_lobe", 0.13, M_SKIN, C_STK, 24); o.scale = (1.0, 0.9, 0.5); child(0, o, (0.05, -0.5, 0.06))
o = lathe("canal", [(0.13, -0.42), (0.15, -0.2), (0.13, 0.0), (0.12, 0.2), (0.14, 0.42), (0.1, 0.42), (0.08, -0.42)], M_SKIN, C_STK, 48)
child(1, o, (0, 0, 0.16), (0, math.pi / 2, 0.35))
o = lathe("drum_mini", [(0.0, 0.07), (0.15, 0.04), (0.3, 0.0), (0.33, 0.0)], M_DRUM, C_STK, 64); child(2, o, (0, 0, 0.04))
bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.03); o = bpy.context.object; o.name = "drum_ring_mini"; bl.assign(o, M_BONE); put(o, C_STK); child(2, o, (0, 0, 0.03))
for q, (x, y, sx, sy, sz, rz) in enumerate(((-0.25, 0.0, 0.2, 0.08, 0.07, 0.3), (0.0, 0.05, 0.14, 0.07, 0.08, -0.4), (0.22, -0.02, 0.1, 0.12, 0.06, 0.0))):
    o = sphere(f"bone{q}", 1.0, M_BONE, C_STK, 24); o.scale = (sx, sy, sz); child(3, o, (x, y, 0.08), (0, 0, rz))
spts = []
for j in range(90):
    u = j / 89; a = u * 2.6 * 2 * math.pi; r = 0.42 * (1 - 0.78 * u)
    spts.append((r * math.cos(a), r * math.sin(a), 0.07 + 0.2 * u))
o = tube("cochlea", spts, 0.075, M_BONE, C_STK, taper=lambda u: 1.0 - 0.6 * u); child(4, o, (0, 0, 0))
o = bx("mini_tissue", (0, 0, 0), (1.15, 0.45, 0.08), M_TISSUE, C_STK, 0.03); child(5, o, (0, 0, 0.04))
for q in range(5):
    e = bpy.data.objects.new(f"mini_b{q}", None); e.instance_type = "COLLECTION"; e.instance_collection = C_BUN
    sc.collection.objects.link(e); e.parent = PLATES[5]; e.location = (-0.44 + 0.22 * q, -0.05, 0.085); e.scale = (0.9,) * 3
bx("stk_floor", tuple(SX + Vector((0, 0, -1.2))), (20, 20, 0.02), M_FLOOR, C_STK, 0)

# ---------------- x = -30: the eardrum ----------------
DX = Vector((-30, 0, 0))
C_DRM = new_col("DRUM")
DRUM = lathe("drum", [(0.0, 0.0)] + [(1.05 * k / 12, -0.22 * (1 - (k / 12)) ** 1.4) for k in range(1, 13)] + [(1.08, 0.0)], M_DRUM, C_DRM, 96)
for v in DRUM.data.vertices: v.co.z = -v.co.z      # the cone points toward the camera
DRUM.location = DX + Vector((0, 0, 1.2)); DRUM.rotation_euler = (math.pi / 2 - 0.15, 0, 0.25)
bpy.ops.mesh.primitive_torus_add(major_radius=1.12, minor_radius=0.1, major_segments=96, minor_segments=16)
DRING = bpy.context.object; DRING.name = "drum_ring"; bl.assign(DRING, M_BONE); put(DRING, C_DRM)
for p in DRING.data.polygons: p.use_smooth = True
DRING.location = DRUM.location; DRING.rotation_euler = DRUM.rotation_euler
HANDLE = sphere("drum_handle", 1.0, M_BONE, C_DRM, 24); HANDLE.scale = (0.07, 0.07, 0.38); HANDLE.hide_render = True
HANDLE.location = DX + Vector((0.05, 0.25, 1.45)); HANDLE.rotation_euler = (0.2, 0.0, 0.25)
DBL = bl.area_light(tuple(DX + Vector((0.3, 2.2, 1.4))), tuple(DX + Vector((0, 0, 1.2))), 260, 1.5, (1.0, 0.5, 0.6))
bx("drum_back", tuple(DX + Vector((0, 3.0, 1.2))), (12, 0.1, 8), M_BACKDROP, C_DRM, 0)
bx("drum_floor", tuple(DX + Vector((0, 0, -0.6))), (20, 20, 0.02), M_FLOOR, C_DRM, 0)

# ---------------- x = -70: earplugs ----------------
PX = Vector((-70, 0, 0))
C_PLG = new_col("PLUGS")
PLUGS = []
for k, (x, z, rz) in enumerate(((-0.42, 1.05, 0.5), (0.5, 0.95, -0.4))):
    piv = bpy.data.objects.new(f"plug{k}", None); sc.collection.objects.link(piv)
    o = lathe(f"plug_mesh{k}", [(0.0, -0.5), (0.18, -0.49), (0.27, -0.44), (0.3, -0.3), (0.31, 0.0), (0.32, 0.3), (0.29, 0.44), (0.2, 0.5), (0.0, 0.51)], M_FOAM, C_PLG, 64)
    o.parent = piv; piv.location = PX + Vector((x, 0, z)); PLUGS.append((piv, rz))
bx("plug_floor", tuple(PX + Vector((0, 0, 0.0))), (20, 20, 0.02), M_FLOOR, C_PLG, 0)
bx("plug_back", tuple(PX + Vector((0, 4.0, 1.0))), (14, 0.1, 8), M_BACKDROP, C_PLG, 0)

# ---------------- lights + camera ----------------
KEY = bl.area_light((2.4, -3.4, 2.6), (0, 0, 0.3), 380, 2.5, (0.85, 0.85, 1.0))
RIMM = bl.area_light((-3.0, 1.8, 2.5), (0, 0, 0.5), 900, 1.5, (1.0, 0.25, 0.7))
RIMB = bl.area_light((3.2, 2.0, 2.0), (0, 0, 0.5), 700, 1.5, (0.3, 0.5, 1.0))
for base, e1, e2, c2 in ((SX, 520, 450, (0.7, 0.5, 1.0)), (HX, 520, 700, (0.45, 0.65, 1.0)), (DX, 420, 520, (1.0, 0.4, 0.75)), (PX, 460, 900, (0.35, 0.55, 1.0))):
    bl.area_light(tuple(base + Vector((2.4, -3.4, 3.4))), tuple(base + Vector((0, 0, 0.6))), e1, 3.0, (1.0, 0.95, 0.92))
    bl.area_light(tuple(base + Vector((-3.0, 2.4, 2.4))), tuple(base + Vector((0, 0, 0.6))), e2, 1.6, c2)
HFILL = bl.area_light(tuple(HX + Vector((0, -3.5, 0.6))), tuple(HX + Vector((0, 0, 0.1))), 120, 4.0, (0.9, 0.9, 1.0))
for L_ in [o for o in bpy.data.objects if o.type == "LIGHT"]: L_.visible_camera = False
cam = bl.camera((0, -3, 0), (0, 0, 0), lens=34)


def stack_gap(t): return 0.08 + 0.34 * eout(prog(t, STK0 - 0.1, 0.32))


def cam_pose(t):
    if t < STK0:                                          # A: speaker stack, low 3/4 push-in
        u = ease(prog(t, 0, STK0))
        return (vlerp((1.25, -3.6, -0.35), (0.95, -3.0, -0.25), u), Vector((0.0, -0.4, 0.15)), 30)
    if t < GRD0:                                          # B: exploded ear stack
        u = ease(prog(t, STK0, GRD0 - STK0)); mid = 2.5 * stack_gap(t)
        return (SX + Vector((1.75 - 0.2 * u, -3.0 + 0.25 * u, mid + 1.45)), SX + Vector((0, 0, mid * 0.95)), 34)
    if t < D0:                                            # C: hair field wide, warning glow
        u = ease(prog(t, GRD0, D0 - GRD0))
        return (HX + vlerp((2.4, -4.6, 2.6), (1.9, -3.9, 2.2), u), HX + Vector((0, -0.1, 0.0)), 30)
    if t < E0:                                            # D: the eardrum
        u = ease(prog(t, D0, E0 - D0))
        return (DX + vlerp((1.6, -4.6, 2.0), (1.2, -3.9, 1.75), u), DX + Vector((0, 0, 1.15)), 34)
    hb = HERO_B[0].location
    if t < E2:                                            # E1: one hair bundle, product close-up
        u = ease(prog(t, E0, E2 - E0))
        return (hb + vlerp((0.62, -0.95, 0.55), (0.45, -0.75, 0.42), u), hb + Vector((0.0, 0.05, 0.2)), 45)
    if E3 <= t < F0:                                      # E3: low macro along the rows (they sway past the lens)
        u = ease(prog(t, E3, F0 - E3))
        return (HX + Vector((2.4 - 0.5 * u, -1.35, 0.32)), HX + Vector((-0.2 - 0.4 * u, -0.25, 0.2)), 28)
    if t < F0:                                            # E2: rows of hairs swaying, low dolly along the rows
        u = ease(prog(t, E2, F0 - E2))
        return (HX + Vector((-1.7 + 0.9 * u, -2.5, 0.75)), HX + Vector((0.3 + 0.9 * u, 0.0, 0.12)), 30)
    if t < G0:                                            # F: signal down the nerve threads
        u = ease(prog(t, F0, G0 - F0))
        return (HX + vlerp((2.7, -3.9, 0.9), (2.3, -3.5, 0.7), u), HX + Vector((-0.3, -0.9, -0.35)), 30)
    if t < H0:                                            # G: the loud wave, damage
        u = ease(prog(t, G0, H0 - G0))
        return (HX + vlerp((-1.1, -2.6, 1.35), (-0.75, -2.05, 1.1), u), HX + Vector((0.2, -0.25, 0.12)), 30)
    if t < J0:                                            # I: fades, damage stays
        u = ease(prog(t, I0, J0 - I0))
        return (HX + vlerp((0.9, -2.7, 1.75), (0.6, -2.2, 1.45), u), HX + Vector((0.2, -0.3, 0.1)), 32)
    u = ease(prog(t, J0, DUR - J0))                       # J: earplugs
    a = lerp_(0.3, 0.05, u)
    return (PX + Vector((math.sin(a) * 4.6, -math.cos(a) * 4.6, 1.55 - 0.1 * u)), PX + Vector((0, 0, 0.75)), 36)


def sway_amp(t):
    if t < D0: return 0.22 + 0.08 * bump(t, WARNW + 0.1, 0.3)
    if t < E2: return 0.07
    if t < G0: return 0.16
    if t < H0: return lerp_(0.16, 0.75, ease(prog(t, G0 + 0.1, HARDW + 0.3 - G0)))
    return 0.03


def wave_ph(t):
    if t < H0 and t >= G0: return t * 9.0
    return t * 4.0


def damage(t):
    if t < G0: return 0.0
    if t < H0: return ease(prog(t, DMGW - 0.15, 0.3))
    return 1.0


def apply(t):
    loc, tg, lens = cam_pose(t)
    cam.location = loc; bl.look_at(cam, tg); cam.data.lens = lens
    # speaker: cones pump on the beat; rings fly at the camera
    beat = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 2.2)
    for k_, (parts, s_) in enumerate(CONES):
        for j, h in enumerate(parts):
            base_y = h.location.y
            h.location.y = (0.0 if k_ == 0 else (0.25 if k_ == 1 else (0.9 if k_ == 2 else 1.0))) - 0.5 * s_ - 0.06 * (beat ** 3) * (1 if j == 0 else 0.4)
    for k_, o in enumerate(RINGS):
        u = ((t * 1.6 + k_ / len(RINGS)) % 1.0)
        o.location = Vector((0, -0.6 - 2.4 * u, -0.38)); s_ = 0.9 + 2.6 * u; o.scale = (s_, s_, s_)
    E_RING.default_value = 4.0; A_RING.default_value = 0.85
    for k_, b_ in enumerate(BEAMS):
        b_.rotation_euler.y = b_.rotation_euler.y * 0 + [0.35, -0.32, 0.12, -0.15][k_] + 0.12 * math.sin(t * 1.7 + k_)
    E_BEAM1.default_value = 0.9 + 0.5 * beat; E_BEAM2.default_value = 0.9 + 0.5 * (1 - beat)
    # stack
    g = stack_gap(t)
    for k, pl_ in enumerate(PLATES):
        pl_.location = SX + Vector((0, 0, (5 - k) * g)); pl_.rotation_euler = (0, 0, 0.55 + 0.16 * (t - STK0))
    # eardrum vibrates (small)
    DRUM.scale = (1, 1, 1.0 + 0.12 * math.sin(t * 40))
    # hair field
    A = sway_amp(t); ph = wave_ph(t); dmg = damage(t)
    for e, x, r_, dm in BUNDLES:
        th = A * math.sin(1.7 * x - ph + r_ * 0.4)
        if dm and t >= G0:
            if dmg > 0.5:
                e.instance_collection = C_BUND; th = 0.25 * A * math.sin(1.7 * x - ph) - 0.15
            else:
                e.instance_collection = C_BUNI if r_ == 0 else C_BUN
        else:
            e.instance_collection = C_BUNI if r_ == 0 else C_BUN
        e.rotation_euler.x = th
    E_TISSUE.default_value = 6.0 * (0.65 + 0.35 * math.sin(t * 10)) * bump(t, (GRD0 + D0) / 2 + 0.2, 0.45) if t < D0 else \
        (1.4 * bump(t, DMGW + 0.2, 0.35) if G0 <= t < H0 else (3.2 * (1 - ease(prog(t, I0 + 0.3, BUTW - I0 - 0.4))) if I0 <= t < J0 else 0.0))
    E_HAIRD.default_value = (0.4 + 2.2 * ease(prog(t, BUTW - 0.1, 0.4))) if t >= I0 else 0.6 * dmg
    E_HAIR.default_value = 0.0
    # signal beads ride the nerve threads in shot F
    on = F0 <= t < G0
    for pts, beads, off, nv in NERVES:
        nv.hide_render = not on
        for q, bd in enumerate(beads):
            bd.hide_render = not on
            if not on: continue
            u = ((t - F0) * 0.9 + off + q * 0.5) % 1.0
            f = u * (len(pts) - 1); j = min(int(f), len(pts) - 2); w = f - j
            bd.location = Vector(pts[j]).lerp(Vector(pts[j + 1]), w)
    E_BEAD.default_value = 9.0 * ease(prog(t, SIGW - 0.4, 0.3)) + 2.0
    # the loud wave: a red ring that sweeps across the field (G)
    for k_, o in enumerate(WAVE):
        u = prog(t, G0 + 0.05 + 0.55 * k_, 1.3)
        o.hide_render = not (G0 <= t < H0) or u <= 0 or u >= 1
        o.location = HX + Vector((-3.5 + 7.0 * u, -0.1, -0.05)); o.rotation_euler = (0, math.pi / 2, 0)
        o.scale = (0.75 + 0.1 * u, 1.9 + 0.3 * u, 1.0)
    A_WAVE.default_value = 1.0
    # earplugs
    for k_, (piv, rz) in enumerate(PLUGS):
        piv.rotation_euler = (0.25 + 0.05 * k_, 1.25 + 0.15 * math.sin(t * 0.8 + k_), rz + 0.35 * (t - J0))
        piv.location.z = (1.05 if k_ == 0 else 0.95) + 0.04 * math.sin(t * 1.6 + k_)


TRACK_PTS = {**{f"plate{k}": (lambda k=k: PLATES[k].matrix_world @ Vector((PLW / 2, 0, 0))) for k in range(6)},
             **{f"plateL{k}": (lambda k=k: PLATES[k].matrix_world @ Vector((-PLW / 2, 0, 0))) for k in range(6)},
             **{f"plateF{k}": (lambda k=k: PLATES[k].matrix_world @ Vector((0, -PLD / 2, 0))) for k in range(6)},
             "cone": lambda: Vector((0, -0.55, -0.38)), "drum": lambda: DRUM.location.copy(),
             "hero_b": lambda: HERO_B[0].location + Vector((0, 0.05, 0.3)),
             "hero_b_top": lambda: HERO_B[0].location + Vector((0.12, 0.08, 0.37)),
             **{f"dmg{k}": (lambda k=k: HERO_DMG[k][0].location + Vector((0, 0.05, 0.12))) for k in range(3)},
             "rows": lambda: HX + Vector((1.2, -0.35, 0.3)), "nerve": lambda: Vector(NERVES[4][0][8]),
             "field": lambda: HX + Vector((0, -0.1, 0.2)),
             "plug0": lambda: PLUGS[0][0].location.copy(), "plug1": lambda: PLUGS[1][0].location.copy()}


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
