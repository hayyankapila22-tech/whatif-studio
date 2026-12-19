"""D24 Blender hero scene — why phones die at 30% in the cold.
One scene, several sets far apart (the camera jumps between them on each cut):
  origin  : a phone lying in fresh snow, lock screen at 30 %, snow falling. The screen snaps black on "died". Later the
            phone goes x-ray: the battery inside still glows 30 % full (not empty / still inside). At the end it lifts into
            warm light and the 30 % screen comes back.
  x = 12  : exploded labelled stack of the phone (glass / screen / frame / battery / logic board / back), hook 1.0-1.9 s.
  x = -24 : a field of 12 dead phones in the snow (scale shot, hook 1.9-2.8 s).
  x = 48  : macro cut-away INSIDE the battery: two electrode walls, glassy liquid between, glowing charged bits swimming
            across; in the cold the liquid frosts over (thick) and the bits crawl (signature of the explain part).
  x = -48 : coat cross-section: the phone slides into an inside pocket next to a warm glowing body layer.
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

# phrase map: 0 your phone just died at 30%? | 1 blame the cold. | 2 it's not empty. | 3 it's too cold. | 4 inside the battery,
# 5 tiny charged bits swim | 6 through a liquid to make power. | 7 cold makes that liquid thick, | 8 so they move slower.
# 9 when your phone suddenly needs power, | 10 the voltage drops too low. | 11 so it shuts down to protect itself,
# 12 with charge still inside. | 13 keep it in an inside pocket, | 14 close to your body heat. | 15 warm it up,
# 16 and the charge comes back. | 17 knew that, or no idea? | 18 tell me in the comments.
DIEDW = wt(0, 3); STK0 = 0.95; GRD0 = 1.75; D0 = p0(2) - 0.08; EMPTYW = kw(2); COLDW = kw(3); E0 = p0(5) - 0.1
SWIMW = kw(5); LIQW = kw(6); F0 = p0(7) - 0.12; THICKW = kw(7); SLOWW = kw(8); G0 = p0(9) - 0.12; H0 = p0(11) - 0.12
SHUTW = kw(11); STILLW = kw(12); I0 = p0(13) - 0.12; POCKW = kw(13); HEATW = kw(14); J0 = p0(15) - 0.12; BACKW = kw(16)
K0 = p0(17) - 0.12; CTA0 = p1(18) + 0.15
RANGES = [(0.0, G0 + 0.05), (H0 - 0.05, DUR + 0.05)]     # G0..H0 = the flat white voltage card (2D only)
FRAMES = [i for i in range(int(DUR * 30) + 1) if any(a <= i / 30 <= b for a, b in RANGES)]


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def prog(t, t0, d): return clamp((t - t0) / d)
def vlerp(a, b, u): return Vector(a).lerp(Vector(b), u)
def lerp_(a, b, u): return a + (b - a) * u
def bump(t, c, w): return math.exp(-((t - c) / w) ** 2)


sc = bl.reset()
sc.cycles.transparent_max_bounces = 16
WBG = sc.world.node_tree.nodes["Background"].inputs[0]


def new_col(name, parent=None):
    c = bpy.data.collections.new(name); (parent or sc.collection).children.link(c); return c


def put(o, col):
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o); return o


def mat(name, color, rough=0.4, metal=0.0, coat=0.0, emit=None, es=0.0):
    m = bl.mat_basic(name, color, rough=rough, metal=metal, coat=coat, emit=emit or (0, 0, 0), emit_str=es)
    b = m.node_tree.nodes["Principled BSDF"]
    return m, b.inputs["Emission Strength"]


def xray_mat(m, tint=(0.35, 0.8, 1.0)):
    """wrap a material: Mix(principled, transparent + faint cyan edge glow) — returns the mix factor socket"""
    nt = m.node_tree; out = nt.nodes["Material Output"]; b = nt.nodes["Principled BSDF"]
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*tint, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.15
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 1.6
    nt.links.new(lw.outputs["Facing"], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs[1])
    add = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(tr.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1])
    mix = nt.nodes.new("ShaderNodeMixShader"); mix.inputs[0].default_value = 0.0
    nt.links.new(b.outputs[0], mix.inputs[1]); nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return mix.inputs[0]


def screen_mat(name, imgs):
    """emissive screen: image A / image B mixed by 'swap', brightness by 'level', x-ray fade by 'xr'"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
    out = nt.nodes["Material Output"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    texs = []
    for p in imgs:
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(HERE, p)); tx.extension = "EXTEND"
        nt.links.new(tc.outputs["Generated"], tx.inputs[0]); texs.append(tx)
    mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.inputs[0].default_value = 0.0
    nt.links.new(texs[0].outputs[0], mixc.inputs[6]); nt.links.new(texs[-1].outputs[0], mixc.inputs[7])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value = 1.0
    nt.links.new(mixc.outputs[2], em.inputs[0])
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs[1].default_value = 0.04; gl.inputs[0].default_value = (0.02, 0.02, 0.025, 1)
    add = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(gl.outputs[0], add.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader"); mix.inputs[0].default_value = 0.0
    nt.links.new(add.outputs[0], mix.inputs[1]); nt.links.new(tr.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m, dict(swap=mixc.inputs[0], level=em.inputs[1], xr=mix.inputs[0])


def rslab(name, w, h, r, th, m, col, z0=0.0, bev=0.006, n=10):
    """rounded-rectangle slab in XY (centre at origin), from z0 to z0+th"""
    bm_ = bmesh.new(); pts = []
    for cx, cy_, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); pts.append((cx + r * math.cos(a), cy_ + r * math.sin(a)))
    vs = [bm_.verts.new((x, y, z0)) for x, y in pts]
    f = bm_.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm_, geom=[f])
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]: v.co.z += th
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(m)
    if bev > 0:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bev; md.segments = 3; md.limit_method = "ANGLE"; md.harden_normals = False
    for p in me.polygons: p.use_smooth = True
    try:
        o.modifiers.new("sm", "WEIGHTED_NORMAL")
    except Exception: pass
    return o


def bx(name, loc, dims, m, col, bevel=0.01):
    o = bl.box(name, (0, 0, 0), dims, bevel); o.location = loc; bl.assign(o, m); return put(o, col)


def sphere(name, r, m, col, seg=16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2); o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, m); return put(o, col)


# ---------------- materials ----------------
M_BODY, _ = mat("body", (0.16, 0.17, 0.19), rough=0.22, metal=0.9)
X_BODY = xray_mat(M_BODY)
M_BAT, _ = mat("battery", (0.05, 0.06, 0.08), rough=0.35, coat=0.3)
M_BEDGE, E_BEDGE = mat("bat_edge", (0.1, 0.1, 0.1), emit=(0.3, 0.85, 1.0), es=3.0)
M_FILL, E_FILL = mat("charge", (0.0, 0.45, 0.8), rough=0.2, emit=(0.0, 0.6, 1.0), es=1.4)
M_PCB, _ = mat("pcb", (0.04, 0.32, 0.14), rough=0.35, coat=0.4)
M_CHIP, _ = mat("chip", (0.04, 0.04, 0.05), rough=0.3, metal=0.4)
M_GOLD, _ = mat("gold", (1.0, 0.75, 0.35), rough=0.25, metal=1.0)
M_BACK, _ = mat("backglass", (0.08, 0.09, 0.12), rough=0.12, coat=1.0)
M_GLASS = bl.mat_glass("frontglass", (0.92, 0.97, 1.0), 0.02)
M_SCR, SCR = screen_mat("screen", ["tex/screen30.png", "tex/screen30w.png"])
M_SCR2, SCR2 = screen_mat("screen_stack", ["tex/screen30.png", "tex/screen30.png"])
M_SNOW, _ = mat("snow", (0.82, 0.88, 0.97), rough=0.62)
bl.mat_noise_bump(M_SNOW, scale=14.0, strength=0.8)
M_FLAKE, _ = mat("flake", (1, 1, 1), emit=(0.9, 0.95, 1.0), es=2.5)
M_FLOOR, _ = mat("floor", (0.03, 0.033, 0.04), rough=0.35)
M_PLATE, _ = mat("plate", (0.035, 0.04, 0.05), rough=0.3)
M_PEDGE, E_PEDGE = mat("pedge", (0.1, 0.1, 0.1), emit=(0.35, 0.65, 1.0), es=4.0)
# battery inside (macro)
M_ANODE, _ = mat("anode", (0.05, 0.05, 0.055), rough=0.55)
bl.mat_noise_bump(M_ANODE, scale=18.0, strength=0.6)
M_CATH, _ = mat("cathode", (0.12, 0.16, 0.24), rough=0.35, metal=0.5)
bl.mat_noise_bump(M_CATH, scale=22.0, strength=0.5)
M_CU, _ = mat("copper", (0.95, 0.52, 0.32), rough=0.22, metal=1.0)
M_AL, _ = mat("alu", (0.85, 0.86, 0.9), rough=0.25, metal=1.0)
M_SEP, _ = mat("separator", (0.9, 0.92, 0.95), rough=0.8)
M_LIQ = bl.mat_glass("liquid", (0.55, 0.8, 1.0), 0.02)
LIQ_B = M_LIQ.node_tree.nodes.get("Glass BSDF") or next(n for n in M_LIQ.node_tree.nodes if n.type in ("BSDF_GLASS", "BSDF_PRINCIPLED"))
M_ION, E_ION = mat("ion", (0.1, 0.8, 0.7), emit=(0.05, 1.0, 0.75), es=3.5)
M_FROST, E_FROST = mat("frost", (0.85, 0.92, 1.0), rough=0.9, emit=(0.6, 0.8, 1.0), es=0.4)
# coat
M_COAT, _ = mat("coat", (0.05, 0.07, 0.13), rough=0.85)
bl.mat_noise_bump(M_COAT, scale=70.0, strength=0.4)
M_LINING, _ = mat("lining", (0.35, 0.06, 0.06), rough=0.5, coat=0.2)
M_BODYHEAT, E_BODYHEAT = mat("bodyheat", (0.8, 0.3, 0.1), rough=0.6, emit=(1.0, 0.42, 0.12), es=1.5)

# ---------------- the phone (collection, instanced by the snow field) ----------------
PW, PH, PT = 0.72, 1.5, 0.075
C_PH = new_col("PHONE")
BODY = rslab("ph_body", PW, PH, 0.11, PT, M_BODY, C_PH, z0=-PT / 2)
SCREEN = rslab("ph_screen", PW - 0.03, PH - 0.03, 0.095, 0.004, M_SCR, C_PH, z0=PT / 2, bev=0.0)
BAT = bx("ph_bat", (0, -0.08, -0.004), (0.56, 1.02, 0.042), M_BAT, C_PH, 0.01)
for k, (x, y, w_, h_) in enumerate(((0, 0.43, 0.57, 0.012), (0, -0.59, 0.57, 0.012), (0.285, -0.08, 0.012, 1.03), (-0.285, -0.08, 0.012, 1.03))):
    bx(f"ph_bedge{k}", (x, y, 0.018), (w_, h_, 0.008), M_BEDGE, C_PH, 0.002)
FILL = bx("ph_fill", (0, -0.59 + 0.153, 0.02), (0.5, 0.29, 0.012), M_FILL, C_PH, 0.004)     # 30 % of the cell
bx("ph_pcb", (0, 0.6, -0.004), (0.6, 0.18, 0.02), M_PCB, C_PH, 0.004)
for k in range(4):
    bx(f"ph_chip{k}", (-0.21 + 0.14 * k, 0.6, 0.01), (0.09, 0.09, 0.012), M_CHIP, C_PH, 0.003)
C_PH.instance_offset = (0, 0, 0)

# ---------------- origin set: phone in snow ----------------
def snow_field(name, loc, size=18):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc); o = bpy.context.object; o.name = name
    md = o.modifiers.new("sub", "SUBSURF"); md.subdivision_type = "SIMPLE"; md.levels = 6; md.render_levels = 6
    tx = bpy.data.textures.new(name + "_tx", "CLOUDS"); tx.noise_scale = 0.35
    dp = o.modifiers.new("disp", "DISPLACE"); dp.texture = tx; dp.strength = 0.16; dp.mid_level = 0.5
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, M_SNOW); return o


snow_field("snow0", (0, 0, -0.03))
PHONE = bpy.data.objects.new("phone0", None); sc.collection.objects.link(PHONE)
for o in list(C_PH.objects):           # the hero uses the real objects (parented), the field uses instances
    o.parent = PHONE
PHONE_BASE = Vector((0, 0, 0.025)); PHONE_ROT = (0.05, -0.04, 0.32)

# snowflakes: a cloud of beads that always falls around the current camera target
C_FL = new_col("FLAKES"); random.seed(7)
FLAKES = [(sphere(f"flake{j}", random.uniform(0.006, 0.014), M_FLAKE, C_FL, 8),
           Vector((random.uniform(-1.3, 1.3), random.uniform(-1.6, 1.0), random.uniform(0, 1.6))), random.uniform(0.25, 0.45),
           random.uniform(0, 6.28)) for j in range(70)]

# ---------------- exploded stack (x = 12) ----------------
SX = Vector((30, 0, 0))
C_STK = new_col("STACK")
PLATES = []
for k in range(6):
    pl_ = bpy.data.objects.new(f"plate{k}", None); sc.collection.objects.link(pl_); PLATES.append(pl_)
def layer(k, o):
    o.parent = PLATES[k]; return o
layer(0, rslab("stk_glass", PW, PH, 0.11, 0.012, M_GLASS, C_STK, bev=0.003))
layer(1, rslab("stk_screen", PW - 0.03, PH - 0.03, 0.095, 0.006, M_SCR2, C_STK, bev=0.0))
for k, (x, y, w_, h_) in enumerate(((0, PH / 2 - 0.03, PW - 0.1, 0.06), (0, -PH / 2 + 0.03, PW - 0.1, 0.06), (PW / 2 - 0.03, 0, 0.06, PH), (-PW / 2 + 0.03, 0, 0.06, PH))):
    layer(2, bx(f"stk_frame{k}", (x, y, 0), (w_, h_, 0.05), M_BODY, C_STK, 0.01))
M_BAT2, _ = mat("battery2", (0.22, 0.25, 0.3), rough=0.3, metal=0.6, coat=0.5)
sb = bx("stk_bat", (0, 0, 0), (0.56, 1.02, 0.045), M_BAT2, C_STK, 0.01); layer(3, sb)
for k, (x, y, w_, h_) in enumerate(((0, 0.51, 0.57, 0.012), (0, -0.51, 0.57, 0.012), (0.285, 0, 0.012, 1.03), (-0.285, 0, 0.012, 1.03))):
    layer(3, bx(f"stk_bedge{k}", (x, y, 0.024), (w_, h_, 0.008), M_BEDGE, C_STK, 0.002))
layer(3, bx("stk_fill", (0, -0.51 + 0.153, 0.026), (0.5, 0.29, 0.01), M_FILL, C_STK, 0.004))
pcb = bx("stk_pcb", (0, 0.45, 0), (0.62, 0.42, 0.02), M_PCB, C_STK, 0.004); layer(4, pcb)
for k in range(6):
    layer(4, bx(f"stk_chip{k}", (-0.2 + 0.2 * (k % 3), 0.36 + 0.17 * (k // 3), 0.016), (0.12, 0.11, 0.015), M_CHIP if k != 1 else M_GOLD, C_STK, 0.003))
layer(5, rslab("stk_back", PW, PH, 0.11, 0.012, M_BACK, C_STK, bev=0.003))
bx("stk_floor", tuple(SX + Vector((0, 0, -1.2))), (20, 20, 0.02), M_FLOOR, C_STK, 0)

# ---------------- snow field of dead phones (x = -24) ----------------
GX = Vector((-40, 0, 0))
snow_field("snowG", tuple(GX + Vector((0, 1.0, -0.03))), 24)
C_PHI = bpy.data.collections.new("PHI")      # instance-only copy of the phone (screen off)
M_SCR_OFF, _ = mat("screen_off", (0.01, 0.01, 0.012), rough=0.05, coat=1.0)
for o in (rslab("phi_body", PW, PH, 0.11, PT, M_BODY, C_PHI, z0=-PT / 2), rslab("phi_scr", PW - 0.03, PH - 0.03, 0.095, 0.004, M_SCR_OFF, C_PHI, z0=PT / 2, bev=0.0)):
    for c_ in list(o.users_collection):
        if c_ is not C_PHI: c_.objects.unlink(o)
GRID = []; random.seed(3)
for r_ in range(4):
    for c_ in range(3):
        e = bpy.data.objects.new(f"grid{r_}{c_}", None); e.instance_type = "COLLECTION"; e.instance_collection = C_PHI
        e.location = GX + Vector(((c_ - 1) * 1.25 + random.uniform(-0.15, 0.15), r_ * 1.9 + random.uniform(-0.2, 0.2), 0.02))
        e.rotation_euler = (random.uniform(-0.06, 0.06), random.uniform(-0.06, 0.06), random.uniform(-0.6, 0.6))
        sc.collection.objects.link(e); GRID.append(e)

# ---------------- inside the battery (x = 48) ----------------
MX = Vector((70, 0, 0))
C_MAC = new_col("MACRO")
bx("mac_cu", tuple(MX + Vector((-1.25, 0, 1.2))), (0.06, 1.6, 2.6), M_CU, C_MAC, 0.01)
bx("mac_anode", tuple(MX + Vector((-1.05, 0, 1.2))), (0.36, 1.6, 2.6), M_ANODE, C_MAC, 0.03)
bx("mac_cath", tuple(MX + Vector((1.05, 0, 1.2))), (0.36, 1.6, 2.6), M_CATH, C_MAC, 0.03)
bx("mac_al", tuple(MX + Vector((1.25, 0, 1.2))), (0.06, 1.6, 2.6), M_AL, C_MAC, 0.01)
SEP = bx("mac_sep", tuple(MX + Vector((0, 0, 1.2))), (0.025, 1.6, 2.6), M_SEP, C_MAC, 0.005)
LIQ = bx("mac_liq", tuple(MX + Vector((0, 0.0, 1.2))), (1.72, 1.58, 2.58), M_LIQ, C_MAC, 0.02)
bx("mac_floor", tuple(MX + Vector((0, 0, -0.12))), (20, 20, 0.02), M_FLOOR, C_MAC, 0)
random.seed(11)
IONS = [(sphere(f"ion{j}", 0.055, M_ION, C_MAC, 16), random.uniform(0, 1), random.uniform(-0.6, 0.6), random.uniform(0.15, 2.25),
         random.uniform(0, 6.28)) for j in range(26)]
FROST = []
for j in range(60):                                  # frost crystals that grow on the liquid in the cold
    o = sphere(f"frost{j}", 1.0, M_FROST, C_MAC, 8); o.scale = (0.001,) * 3
    FROST.append((o, MX + Vector((random.uniform(-0.75, 0.75), -0.8, random.uniform(0.1, 2.3))), random.uniform(0.03, 0.08), random.uniform(0, 0.6)))

# ---------------- coat pocket (x = -48) ----------------
CX = Vector((-70, 0, 0))
C_COAT = new_col("COAT")
HEAT = bx("coat_heat", tuple(CX + Vector((0, 0.5, 1.3))), (3.6, 0.3, 3.8), M_BODYHEAT, C_COAT, 0.1)
bx("coat_lining", tuple(CX + Vector((0, 0.28, 1.3))), (2.6, 0.06, 3.0), M_LINING, C_COAT, 0.03)
POCK = bx("coat_pocket", tuple(CX + Vector((0, 0.05, 0.62))), (1.2, 0.05, 1.3), M_COAT, C_COAT, 0.03)
bx("coat_outer", tuple(CX + Vector((1.15, -0.25, 1.3))), (0.5, 0.18, 3.2), M_COAT, C_COAT, 0.06)
bx("coat_outer2", tuple(CX + Vector((-1.15, -0.25, 1.3))), (0.5, 0.18, 3.2), M_COAT, C_COAT, 0.06)
bx("coat_floor", tuple(CX + Vector((0, 0, -0.5))), (20, 20, 0.02), M_FLOOR, C_COAT, 0)
PPH = bpy.data.objects.new("pocket_phone", None); PPH.instance_type = "COLLECTION"; PPH.instance_collection = C_PHI
sc.collection.objects.link(PPH)

# exclude the source collections; the field and pocket use instances
def _lc(lc, nm):
    if lc.name == nm: return lc
    for ch in lc.children:
        r_ = _lc(ch, nm)
        if r_: return r_
# C_PHI is not linked to the scene (instance-only), C_PH objects are the hero

# ---------------- lights + camera ----------------
KEY = bl.area_light((2.0, -2.6, 3.2), (0, 0, 0), 320, 2.5, (0.75, 0.85, 1.0))
RIM = bl.area_light((-2.6, 2.4, 1.6), (0, 0, 0), 420, 1.5, (0.45, 0.7, 1.0))
WARM = bl.area_light((1.2, -1.5, 2.2), (0, 0, 0.3), 0, 2.0, (1.0, 0.55, 0.25))
for base, e1, e2 in ((SX, 520, 420), (GX, 600, 500), (MX, 300, 520), (CX, 380, 300)):
    bl.area_light(tuple(base + Vector((2.4, -3.2, 3.6))), tuple(base + Vector((0, 0, 0.9))), e1, 3.0, (0.8, 0.88, 1.0))
    bl.area_light(tuple(base + Vector((-3.0, 2.2, 2.6))), tuple(base + Vector((0, 0, 0.9))), e2, 1.6, (0.5, 0.72, 1.0))
for L_ in [o for o in bpy.data.objects if o.type == "LIGHT"]: L_.visible_camera = False
cam = bl.camera((0, -1.6, 2.2), (0, 0, 0), lens=40)


def stack_gap(t): return 0.06 + 0.28 * ease(prog(t, STK0 - 0.05, 0.28))


def cam_pose(t):
    """(location, target, lens) per shot"""
    if t < STK0:                                          # A: phone in snow, slow push + orbit
        u = ease(prog(t, 0, STK0)); a = lerp_(-0.35, -0.2, u)
        d_ = 2.35 - 0.2 * u
        return (Vector((math.sin(a) * d_ * 0.6, -math.cos(a) * d_ * 0.6, d_ * 1.0)), Vector((0, -0.02, 0)), 34)
    if t < GRD0:                                          # B: exploded stack, angled
        u = ease(prog(t, STK0, GRD0 - STK0)); mid = 2.5 * stack_gap(t)
        return (SX + Vector((1.7 - 0.2 * u, -3.1 + 0.25 * u, mid + 1.5)), SX + Vector((0, 0, mid * 0.95)), 34)
    if t < D0:                                            # C: field of dead phones, high push
        u = ease(prog(t, GRD0, D0 - GRD0))
        return (GX + Vector((0.3, -3.0 + 0.6 * u, 4.2 - 0.4 * u)), GX + Vector((0, 2.6, 0)), 30)
    if t < E0:                                            # D: x-ray phone: top-down push toward the battery
        u = ease(prog(t, D0, E0 - D0))
        return (vlerp((0.25, -0.9, 1.75), (0.08, -0.45, 1.0), u), vlerp((0, -0.02, 0), (0, -0.12, 0), u), 34)
    if t < F0:                                            # E: inside the battery (warm): bits swim across
        u = ease(prog(t, E0, F0 - E0))
        return (MX + vlerp((1.4, -4.6, 1.7), (0.7, -3.9, 1.4), u), MX + Vector((0, 0, 1.2)), 32)
    if t < H0:                                            # F: cold: the liquid frosts, the bits crawl (other angle)
        u = ease(prog(t, F0, G0 - F0))
        return (MX + vlerp((-1.2, -4.2, 2.3), (-0.6, -3.6, 1.8), u), MX + Vector((0, 0, 1.2)), 32)
    if t < I0:                                            # H: dead screen, x-ray: charge still inside (low side angle)
        u = ease(prog(t, H0, I0 - H0))
        return (vlerp((-0.55, -1.25, 1.45), (-0.4, -1.0, 1.2), u), Vector((0, -0.1, 0.0)), 36)
    if t < J0:                                            # I: coat cross-section, the phone slides into the pocket
        u = ease(prog(t, I0, J0 - I0))
        return (CX + vlerp((2.9, -3.4, 2.2), (2.4, -2.9, 1.7), u), CX + vlerp((0, 0.15, 1.4), (0, 0.15, 1.05), u), 36)
    if t < K0:                                            # J: warm light, phone lifts, screen back on
        u = ease(prog(t, J0, K0 - J0))
        return (vlerp((0.5, -1.2, 1.3), (0.3, -0.95, 1.45), u), Vector((0, -0.02, 0.2)), 34)
    u = ease(prog(t, K0, DUR - K0))                       # K: wide warm, slow orbit
    a = lerp_(0.25, 0.05, u)
    return (Vector((math.sin(a) * 1.3, -math.cos(a) * 1.3, 1.55)), Vector((0, 0.05, 0.22)), 36)


def xray_amt(t):
    if D0 <= t < E0: return ease(prog(t, EMPTYW - 0.1, 0.35))
    if H0 <= t < I0: return ease(prog(t, STILLW - 0.5, 0.4))
    return 0.0


def warmth(t):
    if t < J0: return 0.0
    return ease(prog(t, J0 + 0.1, 0.9))


def ion_speed(t):
    if t < F0: return 0.55
    return lerp_(0.55, 0.05, ease(prog(t, THICKW - 0.2, SLOWW - THICKW + 0.4)))


def ion_phase(t):
    """integrated position so the slowdown is smooth"""
    if t < F0: return (t - E0) * 0.55
    base = (F0 - E0) * 0.55; n = 24; acc = 0.0; dt = (t - F0) / n
    for k in range(n): acc += ion_speed(F0 + (k + 0.5) * dt) * dt
    return base + acc


def apply(t):
    loc, tg, lens = cam_pose(t)
    cam.location = loc; bl.look_at(cam, tg); cam.data.lens = lens
    w = warmth(t)
    # world + lights: cold blue -> warm amber
    WBG.default_value = (lerp_(0.012, 0.05, w), lerp_(0.018, 0.025, w), lerp_(0.035, 0.012, w), 1)
    KEY.data.color = (lerp_(0.75, 1.0, w), lerp_(0.85, 0.7, w), lerp_(1.0, 0.45, w)); WARM.data.energy = 380 * w
    RIM.data.color = (lerp_(0.45, 1.0, w), lerp_(0.7, 0.55, w), lerp_(1.0, 0.3, w))
    # hero phone: lies in the snow, lifts in the warm ending
    lift = 0.22 * w
    PHONE.location = PHONE_BASE + Vector((0, 0, lift + 0.01 * math.sin(t * 2.0) * w))
    PHONE.rotation_euler = (PHONE_ROT[0] - 0.25 * w, PHONE_ROT[1], PHONE_ROT[2] - 0.15 * w + 0.02 * math.sin(t * 1.3))
    # screen: on at 0 s, snaps black on "died"; back on (warm wallpaper) on "comes back"
    if t < DIEDW + 0.05: lv = 1.0 - 0.06 * bump(t, DIEDW - 0.1, 0.06)
    elif t < BACKW - 0.15: lv = 0.0
    else: lv = 1.2 * ease(prog(t, BACKW - 0.15, 0.3))
    if DIEDW + 0.05 <= t < DIEDW + 0.12: lv = 1.8          # last bright flicker before it dies
    SCR["level"].default_value = lv; SCR["swap"].default_value = 1.0 if t >= J0 else 0.0
    xr = xray_amt(t)
    X_BODY.default_value = 0.85 * xr; SCR["xr"].default_value = 0.92 * xr
    E_FILL.default_value = 1.4 + 1.2 * bump(t, STILLW + 0.2, 0.4) + 1.2 * bump(t, EMPTYW + 0.3, 0.35)
    E_BEDGE.default_value = 1.5 + 1.0 * xr
    # stack
    g = stack_gap(t)
    for k, pl_ in enumerate(PLATES):
        pl_.location = SX + Vector((0, 0, (5 - k) * g)); pl_.rotation_euler = (0, 0, 0.5 + 0.18 * (t - STK0))
    SCR2["level"].default_value = 0.9
    # snowflakes around the camera target (snow sets only)
    snowy = t < STK0 or GRD0 <= t < E0 or H0 <= t < I0
    for o, off, sp, ph in FLAKES:
        o.hide_render = not snowy or w > 0.5
        if o.hide_render: continue
        z = (off.z - sp * t) % 1.6
        o.location = tg + Vector((off.x + 0.05 * math.sin(t * 1.5 + ph), off.y, z - 0.1))
    # macro: ions swim anode -> cathode, slower in the cold; liquid frosts
    cold = ease(prog(t, THICKW - 0.3, 0.8)) if t >= F0 else 0.0
    ph_ = ion_phase(t)
    for o, u0, y, z, p_ in IONS:
        u = (u0 + ph_) % 1.0
        o.location = MX + Vector((lerp_(-0.78, 0.78, u), y, z + 0.06 * math.sin(p_ + ph_ * 9)))
        sc_ = 1.0 if 0.06 < u < 0.94 else 0.4
        o.scale = (sc_,) * 3
    E_ION.default_value = 3.5 - 1.8 * cold
    try:
        LIQ_B.inputs["Roughness"].default_value = lerp_(0.02, 0.32, cold)
        LIQ_B.inputs["Color"].default_value = (lerp_(0.55, 0.86, cold), lerp_(0.8, 0.92, cold), 1.0, 1)
    except Exception: pass
    for o, base, r_, dl in FROST:
        s_ = r_ * ease(prog(cold, dl * 0.6, 0.4)); o.scale = (max(0.001, s_),) * 3; o.location = base
    # coat: phone slides down into the pocket; the body layer glows warmer
    u = ease(prog(t, I0 + 0.05, POCKW + 0.4 - I0))
    PPH.location = CX + Vector((0, 0.16, lerp_(3.4, 0.8, u))); PPH.rotation_euler = (math.pi / 2, 0, 0)
    E_BODYHEAT.default_value = 3.0 + 4.0 * ease(prog(t, HEATW - 0.2, 0.5))


TRACK_PTS = {**{f"plate{k}": (lambda k=k: PLATES[k].matrix_world @ Vector((PW / 2, 0, 0))) for k in range(6)},
             **{f"plateL{k}": (lambda k=k: PLATES[k].matrix_world @ Vector((-PW / 2, 0, 0))) for k in range(6)},
             "phone": lambda: PHONE.matrix_world @ Vector((0, 0, 0.04)),
             "screen_top": lambda: PHONE.matrix_world @ Vector((0, 0.5, 0.04)),
             "fill": lambda: PHONE.matrix_world @ Vector((0, -0.44, 0.03)),
             "bat_top": lambda: PHONE.matrix_world @ Vector((0.2, 0.3, 0.03)),
             "anode": lambda: MX + Vector((-1.05, -0.8, 1.9)), "cath": lambda: MX + Vector((1.05, -0.8, 1.9)),
             "liq": lambda: MX + Vector((0.35, -0.8, 0.55)), "ion": lambda: IONS[3][0].location.copy(),
             "pocket": lambda: CX + Vector((0, 0.0, 0.9)), "heat": lambda: CX + Vector((-0.9, 0.36, 2.4)),
             "gridmid": lambda: GX + Vector((0, 2.6, 0))}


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
