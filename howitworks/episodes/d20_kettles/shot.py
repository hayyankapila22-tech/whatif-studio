"""D20 Blender scene — one dark kitchen, split down the middle: LEFT = UK glass kettle + UK double socket + mug of tea,
RIGHT = USA glass kettle + US duplex outlet + mug; further right (US side): gas stove with a stovetop kettle and a microwave.
Everything is driven per frame from episode time t (frame i -> t = i/30) and timings.json: camera path with cuts, element glow,
bubbles, flame flicker. Writes shot/NNNN.png and shot/track.json (screen positions for the 2D layer).
Run:  BL_TEST=<f,f,...> bash ../../tools/blender/render.sh shot.py   |   bash ../../tools/blender/render.sh shot.py
Axes: x right, y into the wall (+y), z up. Counter top z = 0, wall face y = 0.95.
"""
import sys, os, math, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]

# phrase map (see episode.py)
SOCKET = kw(3); C_US = p0(4) - 0.06; C_UK = p0(5) - 0.25; C_WIDE = p0(6) - 0.3; TWICE = kw(7)
C_UKK = p0(8) - 0.22; C_USK = p0(9) - 0.2; C_RACE = p0(10) - 0.3; UK_DONE = kw(11) + 0.1
C_STOVE = p0(13) - 0.12; C_MICRO = kw(14) - 0.3; C_END = p0(15) - 0.12; WALL = kw(16)
VEND = P[-1]["t1"] + 0.38
NF = int(VEND * 30) + 1
FRAMES = list(range(NF))


def clamp(u): return max(0.0, min(1.0, u))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def prog(t, t0, d): return clamp((t - t0) / d)
def lerp(a, b, u): return a + (b - a) * u
def lerpv(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))


# ---------------- scene ----------------
sc = bl.reset()
sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 8; sc.cycles.glossy_bounces = 4
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.008, 0.010, 0.015, 1)

stone = bl.mat_noise_bump(bl.mat_basic("stone", (0.045, 0.045, 0.05), rough=0.22, coat=0.4), scale=30, strength=0.05,
                          color_var=0.6, base=(0.045, 0.045, 0.05))
tile = bl.mat_basic("tile", (0.06, 0.066, 0.078), rough=0.3, coat=0.3)
grout = bl.mat_basic("grout", (0.02, 0.02, 0.024), rough=0.9)
dark_pl = bl.mat_basic("dark_plastic", (0.025, 0.025, 0.028), rough=0.28, coat=0.5)
steel = bl.mat_basic("steel", (0.75, 0.75, 0.78), rough=0.22, metal=1.0)
chrome = bl.mat_basic("chrome", (0.9, 0.9, 0.92), rough=0.08, metal=1.0)
glass = bl.mat_glass("kettle_glass", (0.95, 0.98, 1.0), 0.02)
water = bl.mat_glass("water", (0.88, 0.95, 1.0), 0.0); water.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
bubble_m = bl.mat_glass("bubble", (1, 1, 1), 0.0); bubble_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 0.76
plate_m = bl.mat_basic("socket_plate", (0.86, 0.85, 0.82), rough=0.25, coat=0.3)
hole_m = bl.mat_basic("socket_hole", (0.01, 0.01, 0.01), rough=0.8)
switch_m = bl.mat_basic("switch", (0.8, 0.8, 0.78), rough=0.3)
red_m = bl.mat_basic("switch_red", (0.7, 0.05, 0.03), rough=0.4)
plug_m = bl.mat_basic("plug", (0.9, 0.9, 0.88), rough=0.35)
cord_m = bl.mat_basic("cord", (0.05, 0.05, 0.055), rough=0.45)
mug_m = bl.mat_basic("mug", (0.85, 0.83, 0.78), rough=0.18, coat=0.6)
tea_m = bl.mat_basic("tea", (0.16, 0.06, 0.02), rough=0.05)
tag_m = bl.mat_basic("tag", (0.9, 0.85, 0.7), rough=0.7)
divider_m = bl.mat_basic("divider", (0.012, 0.012, 0.014), rough=0.6)


def emit_mat(name, color, strength):
    m = bl.mat_basic(name, (0.02, 0.02, 0.02), rough=0.4, emit=color, emit_str=strength); return m


# counter + wall + divider
bl.assign(bl.box("counter", (1.5, -0.95, -0.06), (8.0, 4.1, 0.12), 0.01), stone)
bl.assign(bl.box("wall", (1.5, 1.0, 1.6), (8.0, 0.1, 3.6), 0), grout)
for r in range(20):                                     # tiles (slightly proud of the grout)
    for k in range(30):
        x = -2.35 + k * 0.27 + (0.135 if r % 2 else 0); z = 0.07 + r * 0.17
        if x > 5.4: continue
        bl.assign(bl.box(f"tile{r}_{k}", (x, 0.945, z), (0.26, 0.02, 0.16), 0.006), tile)
bl.assign(bl.box("divider", (0, 0.05, 1.3), (0.035, 1.9, 2.6), 0), divider_m)

KX = {"uk": -0.56, "us": 0.56}
ELEM = {}; LAMPS = {}; BUBS = {}


def kettle(side):
    x = KX[side]; hs = -1 if side == "uk" else 1                    # handle on the outer side
    bl.assign(bl.smooth(bl.cylinder(f"{side}_base", (x, 0, 0.06), 0.4, 0.12), 0), dark_pl)
    bl.assign(bl.cylinder(f"{side}_plate", (x, 0, 0.135), 0.335, 0.025), steel)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.022, location=(x, 0, 0.152), major_segments=64, minor_segments=12)
    ring = bpy.context.object; ring.name = f"{side}_ring"
    em = emit_mat(f"{side}_elem", (1.0, 0.36, 0.06), 10.0); bl.assign(ring, em); ELEM[side] = em
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.018, location=(x, 0, 0.15), major_segments=48, minor_segments=10)
    bl.assign(bpy.context.object, em)
    bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=0.36, radius2=0.31, depth=0.84, location=(x, 0, 0.12 + 0.42), end_fill_type="NOTHING")
    gl = bpy.context.object; gl.name = f"{side}_glass"
    s = gl.modifiers.new("solid", "SOLIDIFY"); s.thickness = 0.014
    bl.smooth(gl, 0); bl.assign(gl, glass)
    bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=0.344, radius2=0.318, depth=0.6, location=(x, 0, 0.14 + 0.3))
    wa = bpy.context.object; wa.name = f"{side}_water"; bl.smooth(wa, 0); bl.assign(wa, water)
    bl.assign(bl.smooth(bl.cylinder(f"{side}_lid", (x, 0, 0.985), 0.325, 0.06), 0), dark_pl)
    bl.assign(bl.cylinder(f"{side}_knob", (x, 0, 1.035), 0.07, 0.05), dark_pl)
    # handle: grip + two arms
    gx = x + hs * 0.5
    bl.assign(bl.box(f"{side}_grip", (gx, 0, 0.56), (0.08, 0.12, 0.74), 0.035), dark_pl)
    bl.assign(bl.box(f"{side}_arm_t", (x + hs * 0.41, 0, 0.9), (0.2, 0.1, 0.08), 0.03), dark_pl)
    bl.assign(bl.box(f"{side}_arm_b", (x + hs * 0.42, 0, 0.2), (0.2, 0.1, 0.08), 0.03), dark_pl)
    # spout (front-inner side)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.07, radius2=0.035, depth=0.16, location=(x - hs * 0.26, -0.2, 0.93),
                                    rotation=(math.radians(30), math.radians(hs * 28), 0))
    bl.assign(bl.smooth(bpy.context.object, 0), dark_pl)
    # warm light from the element (lights the water from inside)
    bpy.ops.object.light_add(type="POINT", location=(x, 0, 0.2)); L = bpy.context.object
    L.data.color = (1.0, 0.45, 0.12); L.data.shadow_soft_size = 0.02; LAMPS[side] = L
    # bubbles
    rnd = random.Random(7 if side == "uk" else 11); n = 170 if side == "uk" else 30; bs = []
    for k in range(n):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1.0, location=(x, 0, 0.3))
        b = bpy.context.object; b.name = f"{side}_bub{k}"; bl.smooth(b, 0); bl.assign(b, bubble_m)
        a = rnd.uniform(0, 6.283); r = 0.2 * math.sqrt(rnd.random()) + (0.03 if side == "uk" else 0.08)
        bs.append(dict(o=b, x=x + r * math.cos(a), y=r * math.sin(a), ph=rnd.random(), sp=rnd.uniform(0.9, 1.4),
                       rad=rnd.uniform(0.008, 0.024) if side == "uk" else rnd.uniform(0.006, 0.014), wob=rnd.uniform(0, 6)))
    BUBS[side] = bs


def mug(name, x, y):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.13, depth=0.27, location=(x, y, 0.135))
    m = bpy.context.object; m.name = name
    s = m.modifiers.new("solid", "SOLIDIFY"); s.thickness = 0.015
    bm = m.data
    # open the top: delete the top face
    import bmesh
    b = bmesh.new(); b.from_mesh(bm); b.faces.ensure_lookup_table()
    top = [f for f in b.faces if f.normal.z > 0.9]
    bmesh.ops.delete(b, geom=top, context="FACES"); b.to_mesh(bm); b.free()
    bl.smooth(m, 0); bl.assign(m, mug_m)
    bl.assign(bl.cylinder(name + "_tea", (x, y, 0.235), 0.118, 0.01), tea_m)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.075, minor_radius=0.018, location=(x + 0.14, y, 0.14), rotation=(math.radians(90), 0, 0))
    bl.assign(bpy.context.object, mug_m)
    bl.assign(bl.box(name + "_tag", (x - 0.1, y - 0.11, 0.17), (0.06, 0.004, 0.07), 0.003, rot=(0, 0, math.radians(-30))), tag_m)
    bl.assign(bl.box(name + "_str", (x - 0.07, y - 0.08, 0.25), (0.003, 0.003, 0.1), 0), tag_m)


def poly_curve(name, pts, depth=0.017):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = depth; cu.bevel_resolution = 4
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); bl.assign(o, cord_m); return o


def catmull(ctrl, n=40):
    out = []; c = [ctrl[0]] + ctrl + [ctrl[-1]]
    for i in range(1, len(c) - 2):
        p0_, p1_, p2_, p3_ = (Vector(v) for v in c[i - 1:i + 3])
        for k in range(n // (len(ctrl) - 1)):
            u = k / (n // (len(ctrl) - 1))
            out.append(tuple(0.5 * ((2 * p1_) + (-p0_ + p2_) * u + (2 * p0_ - 5 * p1_ + 4 * p2_ - p3_) * u * u + (-p0_ + 3 * p1_ - 3 * p2_ + p3_) * u ** 3)))
    out.append(tuple(ctrl[-1])); return out


kettle("uk"); kettle("us")
mug("uk_mug", -0.2, -0.6); mug("us_mug", 0.2, -0.6)

# ---- sockets (wall face y ~ 0.935) ----
SY = 0.925; SZ = 1.42
# UK double socket: plate 0.66 x 0.34, two outlets with rocker switches; left one has the plug, right one is free
ux = KX["uk"]
bl.assign(bl.box("uk_sock_plate", (ux, SY, SZ), (0.66, 0.025, 0.34), 0.012), plate_m)
for k, ox in enumerate((-0.16, 0.16)):
    cx = ux + ox
    bl.assign(bl.box(f"uk_sw{k}", (cx + 0.1, SY - 0.02, SZ + 0.1), (0.05, 0.02, 0.07), 0.006), switch_m)
    bl.assign(bl.box(f"uk_swr{k}", (cx + 0.1, SY - 0.031, SZ + 0.115), (0.03, 0.004, 0.025), 0.002), red_m)
FREE_UK = (ux + 0.16, SY - 0.014, SZ - 0.02)
bl.assign(bl.box("uk_hole_e", (FREE_UK[0] - 0.02, SY - 0.0135, SZ + 0.04), (0.022, 0.004, 0.06), 0), hole_m)       # earth: vertical
bl.assign(bl.box("uk_hole_l", (FREE_UK[0] - 0.065, SY - 0.0135, SZ - 0.06), (0.05, 0.004, 0.022), 0), hole_m)      # live / neutral: horizontal
bl.assign(bl.box("uk_hole_n", (FREE_UK[0] + 0.025, SY - 0.0135, SZ - 0.06), (0.05, 0.004, 0.022), 0), hole_m)
UK_PLUG = (ux - 0.18, SY - 0.07, SZ - 0.02)
bl.assign(bl.box("uk_plug", UK_PLUG, (0.17, 0.12, 0.21), 0.02), plug_m)
# US duplex: plate 0.24 x 0.40, top outlet has the plug, bottom one is free (2 slots + round ground)
sx = KX["us"]
bl.assign(bl.box("us_sock_plate", (sx, SY, SZ), (0.25, 0.025, 0.4), 0.012), plate_m)
for k, oz in enumerate((0.095, -0.095)):
    bl.assign(bl.box(f"us_face{k}", (sx, SY - 0.017, SZ + oz), (0.16, 0.012, 0.15), 0.03), plate_m)
FREE_US = (sx, SY - 0.024, SZ - 0.095)
bl.assign(bl.box("us_slot_l", (sx - 0.03, SY - 0.024, SZ - 0.075), (0.012, 0.004, 0.04), 0), hole_m)
bl.assign(bl.box("us_slot_r", (sx + 0.03, SY - 0.024, SZ - 0.075), (0.012, 0.004, 0.05), 0), hole_m)
bl.assign(bl.cylinder("us_gnd", (sx, SY - 0.024, SZ - 0.13), 0.014, 0.004, rot=(math.radians(90), 0, 0)), hole_m)
US_PLUG = (sx, SY - 0.06, SZ + 0.095)
bl.assign(bl.box("us_plug", US_PLUG, (0.11, 0.09, 0.11), 0.02), plug_m)

# cords: plug -> down the wall -> along the counter -> into the back of the kettle base
CORD = {
    "uk": catmull([(UK_PLUG[0], UK_PLUG[1], UK_PLUG[2] - 0.1), (ux - 0.2, 0.86, 0.9), (ux - 0.12, 0.82, 0.25), (ux - 0.05, 0.62, 0.03), (ux, 0.38, 0.05)]),
    "us": catmull([(US_PLUG[0], US_PLUG[1], US_PLUG[2] - 0.06), (sx + 0.02, 0.86, 0.95), (sx + 0.08, 0.82, 0.25), (sx + 0.05, 0.62, 0.03), (sx, 0.38, 0.05)]),
}
poly_curve("uk_cord", CORD["uk"], 0.02); poly_curve("us_cord", CORD["us"], 0.017)

# ---- US side extras: gas stove + stovetop kettle, microwave ----
STX = 2.75
bl.assign(bl.box("cooktop", (STX, -0.05, 0.02), (1.0, 0.9, 0.04), 0.01), bl.mat_basic("cooktop", (0.01, 0.01, 0.012), rough=0.08, coat=1.0))
bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.02, location=(STX, -0.05, 0.06), major_segments=48)
bl.assign(bpy.context.object, bl.mat_basic("iron", (0.03, 0.03, 0.03), rough=0.6, metal=0.6))
for k in range(4):
    bl.assign(bl.box(f"grate{k}", (STX, -0.05, 0.075), (0.62, 0.035, 0.03), 0.005, rot=(0, 0, k * math.pi / 4)), bl.mat_basic(f"iron{k}", (0.03, 0.03, 0.03), rough=0.6, metal=0.6))
flame_m = emit_mat("flame", (0.2, 0.45, 1.0), 14.0)
FLAMES = []
for k in range(28):
    a = k / 28 * 6.283
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.016, radius2=0.002, depth=0.07,
                                    location=(STX + 0.12 * math.cos(a), -0.05 + 0.12 * math.sin(a), 0.085),
                                    rotation=(-math.sin(a) * 0.6, math.cos(a) * 0.6, 0))
    o = bpy.context.object; bl.assign(o, flame_m); FLAMES.append(o)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.3, location=(STX, -0.05, 0.3))
sk = bpy.context.object; sk.name = "stove_kettle"; sk.scale = (1, 1, 0.72); bl.smooth(sk, 0); bl.assign(sk, chrome)
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.06, radius2=0.025, depth=0.3, location=(STX - 0.3, -0.05, 0.42), rotation=(0, math.radians(-50), 0))
bl.assign(bl.smooth(bpy.context.object, 0), chrome)
bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.025, location=(STX, -0.05, 0.5), rotation=(math.radians(90), 0, 0))
bl.assign(bpy.context.object, dark_pl)
bpy.ops.object.light_add(type="POINT", location=(STX, -0.05, 0.1)); fl_lamp = bpy.context.object
fl_lamp.data.color = (0.3, 0.5, 1.0); fl_lamp.data.energy = 25; fl_lamp.data.shadow_soft_size = 0.1
MWX = 4.2
MB = bl.assign(bl.box("micro", (MWX, 0.25, 0.3), (1.0, 0.6, 0.6), 0.03), bl.mat_basic("micro_body", (0.05, 0.052, 0.058), rough=0.3, metal=0.4, coat=0.5))
_cav = bl.box("micro_cut", (MWX - 0.12, 0.22, 0.3), (0.66, 0.56, 0.46), 0); _cav.hide_render = True
_bm = MB.modifiers.new("cav", "BOOLEAN"); _bm.object = _cav; _bm.operation = "DIFFERENCE"
bl.assign(bl.box("micro_win", (MWX - 0.12, -0.052, 0.3), (0.62, 0.01, 0.42), 0.01), bl.mat_glass("micro_glass", (0.6, 0.55, 0.5), 0.04))
bl.assign(bl.box("micro_cav", (MWX - 0.12, 0.52, 0.3), (0.7, 0.02, 0.5), 0), emit_mat("micro_glow", (1.0, 0.62, 0.28), 1.6))
for nm, loc, dims in (("cav_l", (MWX - 0.47, 0.24, 0.3), (0.02, 0.56, 0.5)), ("cav_r", (MWX + 0.23, 0.24, 0.3), (0.02, 0.56, 0.5)),
                      ("cav_t", (MWX - 0.12, 0.24, 0.55), (0.7, 0.56, 0.02)), ("cav_b", (MWX - 0.12, 0.24, 0.05), (0.7, 0.56, 0.02))):
    bl.assign(bl.box(nm, loc, dims, 0), emit_mat("micro_side", (1.0, 0.6, 0.25), 0.5))
mug("micro_mug", MWX - 0.12, 0.25)
for o in [o for o in bpy.data.objects if o.name.startswith("micro_mug")]: o.location.z += 0.06
bpy.ops.object.light_add(type="POINT", location=(MWX - 0.12, 0.3, 0.54)); ml = bpy.context.object
ml.data.color = (1.0, 0.65, 0.3); ml.data.energy = 40; ml.data.shadow_soft_size = 0.02
bl.assign(bl.box("micro_panel", (MWX + 0.36, -0.052, 0.3), (0.18, 0.01, 0.46), 0.01), bl.mat_basic("micro_panel", (0.015, 0.015, 0.018), rough=0.2))
bl.assign(bl.box("micro_disp", (MWX + 0.36, -0.06, 0.47), (0.13, 0.005, 0.05), 0.003), emit_mat("micro_disp", (0.3, 1.0, 0.5), 3.0))
for k in range(9):
    bl.assign(bl.box(f"key{k}", (MWX + 0.32 + (k % 3) * 0.04, -0.06, 0.38 - (k // 3) * 0.05), (0.03, 0.006, 0.03), 0.004), switch_m)

# ---- lights ----
bl.area_light((-2.4, -2.2, 2.6), (-0.8, 0.3, 0.6), 260, 2.2, (1.0, 0.78, 0.55))      # UK key (warm)
bl.area_light((2.4, -2.2, 2.6), (0.8, 0.3, 0.6), 200, 2.2, (0.72, 0.84, 1.0))        # US key (cool)
bl.area_light((-0.8, -0.4, 3.0), (-0.8, 0.9, 1.4), 70, 1.0, (1.0, 0.9, 0.8))         # wall wash UK
bl.area_light((0.8, -0.4, 3.0), (0.8, 0.9, 1.4), 60, 1.0, (0.85, 0.9, 1.0))          # wall wash US
bl.area_light((0, -1.5, 0.15), (0, 0, 0.4), 40, 3.0, (1, 1, 1))                       # low front fill (glass edges)
bl.area_light((STX + 0.7, -1.8, 1.8), (STX + 0.7, 0, 0.3), 160, 2.5, (0.8, 0.88, 1.0)) # stove / microwave key
for side in ("uk", "us"):                                                              # back rims on the glass
    x = KX[side]; bl.area_light((x, 0.7, 1.6), (x, 0, 0.5), 70, 0.8, (1, 1, 1))

for _o in bpy.data.objects:
    if _o.type == "LIGHT": _o.visible_camera = False
cam = bl.camera((0, -6.2, 0.95), (0, 0.2, 0.55), lens=50)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
FOCUS = bpy.data.objects.new("focus", None); sc.collection.objects.link(FOCUS); cam.data.dof.focus_object = FOCUS


# ---------------- per-frame state ----------------
def power(side, t):
    """element brightness 0..1 per side"""
    if side == "uk":
        on = 1.0
        if C_RACE <= t < C_STOVE: on = 1 - prog(t, UK_DONE, 0.35)          # UK kettle switches off at 2:00
        return on * (1.0 + 0.25 * math.exp(-max(0, t - TWICE) * 2.5) * (t >= TWICE))
    return 0.42


def boil(side, t):
    if side == "uk":
        if C_RACE <= t < C_STOVE: return 1 - prog(t, UK_DONE + 0.2, 0.8)
        return 1.0
    return 1.0


def cam_at(t):
    """(loc, target, lens, focus point) with hard cuts between sections"""
    if t >= VEND: t = t - VEND
    if t < C_US:
        if t < SOCKET - 0.55:
            u = t / (SOCKET - 0.55)
            return lerpv((0.0, -4.85, 0.62), (0.0, -4.35, 0.6), u), (0, 0.3, 0.8), 50, (0, 0, 0.55)
        u = ease(prog(t, SOCKET - 0.55, C_US - SOCKET + 0.45))
        return lerpv((0.0, -4.35, 0.6), (0.0, -3.7, 1.3), u), lerpv((0, 0.3, 0.8), (0, 0.9, 1.3), u), 50, lerpv((0, 0, 0.55), (0, 0.9, 1.4), u)
    if t < C_UK:
        u = prog(t, C_US, C_UK - C_US)
        return lerpv((0.7, -0.75, 1.36), (0.66, -0.45, 1.35), u), (0.6, 0.9, 1.37), 50, (0.62, 0.92, 1.4)
    if t < C_WIDE:
        u = prog(t, C_UK, C_WIDE - C_UK)
        return lerpv((-0.7, -1.55, 1.38), (-0.64, -1.25, 1.37), u), (-0.62, 0.9, 1.4), 50, (-0.62, 0.92, 1.4)
    if t < C_UKK:
        u = ease(prog(t, C_WIDE, C_UKK - C_WIDE))
        return lerpv((0.0, -3.9, 1.3), (0.0, -4.4, 1.1), u), lerpv((0, 0.5, 0.88), (0, 0.4, 0.8), u), 50, (0, 0.3, 0.8)
    if t < C_RACE:
        # dive into the UK kettle, then whip sideways through the divider into the US kettle
        if t < C_USK - 0.18:
            u = eout(prog(t, C_UKK, C_USK - C_UKK))
            return lerpv((-0.58, -3.1, 0.9), (-0.62, -2.15, 0.72), u), lerpv((-0.62, 0, 0.5), (-0.62, 0, 0.42), u), 50, (-0.62, -0.2, 0.4)
        w = ease(prog(t, C_USK - 0.18, 0.36)); u = prog(t, C_USK + 0.18, C_RACE - C_USK)
        x = lerp(-0.62, 0.62, w)
        return (x, lerp(-2.15, -1.95, u), lerp(0.72, 0.7, u)), (x, 0, lerp(0.42, 0.4, u)), 50, (x, -0.2, 0.4)
    if t < C_STOVE:
        u = prog(t, C_RACE, C_STOVE - C_RACE)
        return lerpv((0.0, -5.0, 0.7), (0.0, -5.4, 0.76), u), (0, 0.3, 0.72), 50, (0, 0, 0.55)
    if t < C_END:
        w = ease(prog(t, C_MICRO - 0.12, 0.32)); u = prog(t, C_STOVE, C_END - C_STOVE)
        x = lerp(STX, MWX, w)
        return (x, lerp(-2.35, -2.1, u) - 0.4 * w, lerp(0.72, 0.62, u) - 0.05 * w), (x, 0.0, lerp(0.32, 0.3, w)), 50, (x, -0.05 + 0.0 * w, 0.32)
    if t < WALL - 0.3:
        u = prog(t, C_END, WALL - 0.3 - C_END)
        return lerpv((0.0, -5.3, 0.68), (0.0, -4.8, 0.64), u), (0, 0.3, 0.7), 50, (0, -0.2, 0.5)
    u = ease(prog(t, WALL - 0.3, 0.55)); v = prog(t, WALL + 0.25, 1.0)
    return lerpv((0.0, -4.8, 0.64), (0.0, -3.3 + 0.25 * v, 1.36), u), lerpv((0, 0.3, 0.7), (0, 0.9, 1.36), u), 50, lerpv((0, -0.2, 0.5), (0, 0.9, 1.4), u)


def apply(t):
    tt = t - VEND if t >= VEND else t
    loc, tgt, lens, foc = cam_at(t)
    cam.location = loc; bl.look_at(cam, tgt); cam.data.lens = lens; FOCUS.location = foc
    for side in ("uk", "us"):
        pw = power(side, tt); bo = boil(side, tt)
        ELEM[side].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 18.0 * pw if side == "uk" else 7.0
        ELEM[side].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = \
            ((1.0, 0.42, 0.08, 1) if side == "uk" else (0.85, 0.2, 0.04, 1))
        LAMPS[side].data.energy = 14.0 * pw if side == "uk" else 3.0
        rise = 0.55 if side == "uk" else 0.22
        for b in BUBS[side]:
            ph = (tt * rise * b["sp"] + b["ph"]) % 1.0
            z = 0.17 + ph * 0.55
            vis = bo * (1 if side == "uk" else (1 if b["ph"] < 0.85 else 0))
            r = b["rad"] * (0.5 + 0.8 * ph) * (1 - prog(ph, 0.93, 0.07)) * vis
            b["o"].location = (b["x"] + 0.02 * math.sin(tt * 7 + b["wob"]) * ph, b["y"] + 0.02 * math.cos(tt * 6 + b["wob"]) * ph, z)
            b["o"].scale = (max(r, 1e-4),) * 3
            b["o"].hide_render = r < 0.002
    for k, o in enumerate(FLAMES):
        o.scale = (1, 1, 0.8 + 0.35 * math.sin(tt * 23 + k * 1.7) ** 2)


# ---------------- tracking ----------------
PTS = {"uk_sock": FREE_UK, "us_sock": FREE_US, "uk_plate": (ux, SY - 0.02, SZ), "us_plate": (sx, SY - 0.02, SZ),
       "uk_plug": UK_PLUG, "us_plug": US_PLUG, "uk_elem": (KX["uk"], 0, 0.16), "us_elem": (KX["us"], 0, 0.16),
       "uk_top": (KX["uk"], 0, 1.06), "us_top": (KX["us"], 0, 1.06), "uk_spout": (KX["uk"] + 0.3, -0.24, 1.0),
       "us_spout": (KX["us"] - 0.3, -0.24, 1.0), "uk_mid": (KX["uk"], 0, 0.55), "us_mid": (KX["us"], 0, 0.55),
       "uk_mug": (-0.2, -0.6, 0.2), "us_mug": (0.2, -0.6, 0.2), "stove_spout": (STX - 0.42, -0.05, 0.55),
       "stove": (STX, -0.05, 0.3), "flame": (STX, -0.05 - 0.12, 0.09), "micro": (MWX - 0.12, -0.06, 0.3),
       "uk_left": (KX["uk"] - 0.55, 0, 0.55), "us_right": (KX["us"] + 0.55, 0, 0.55)}


def track(t):
    d = {}
    for k, v in PTS.items():
        p = world_to_camera_view(sc, cam, Vector(v)); d[k] = [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1), round(p.z, 2)]
    for side in ("uk", "us"):
        pts = []
        for v in CORD[side]:
            p = world_to_camera_view(sc, cam, Vector(v)); pts.append([round(p.x * 1080, 1), round((1 - p.y) * 1920, 1)])
        d[side + "_cord"] = pts
    return d


def track_all():
    out = {}
    for i in FRAMES:
        t = i / 30; sc.frame_set(i); apply(t); bpy.context.view_layer.update(); out[i] = track(t)
    os.makedirs(os.path.join(HERE, "shot"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "shot", "track.json"), "w"))


if os.environ.get("BL_TEST"):
    os.makedirs(os.path.join(HERE, "shot"), exist_ok=True)
    for f in os.environ["BL_TEST"].split(","):
        i = int(f); sc.frame_set(i); apply(i / 30)
        sc.render.filepath = os.path.join(HERE, "shot", f"test_{i:04d}.png"); t0 = time.time(); bpy.ops.render.render(write_still=True)
        print(f"[bl] test {i} {time.time() - t0:.1f}s", flush=True)
else:
    track_all(); print("[bl] track.json written", flush=True)
    if os.environ.get("BL_TRACK_ONLY"): sys.exit()
    # frames after VEND repeat the opening -> not rendered (episode.py maps them back)
    coarse = FRAMES[::4]; cs = set(coarse)
    order = coarse + [i for i in FRAMES if i not in cs]
    t0 = time.time(); done = 0
    for n, i in enumerate(order):
        f = os.path.join(HERE, "shot", f"{i:04d}.png")
        if os.path.exists(f) and os.path.getsize(f) > 0: continue
        sc.frame_set(i); apply(i / 30); sc.render.filepath = f; bpy.ops.render.render(write_still=True); done += 1
        el = time.time() - t0
        print(f"[bl] {n + 1}/{len(order)} frame {i}  {el / done:.1f} s/frame  eta {el / done * (len(order) - n - 1) / 60:.0f} min", flush=True)
    open(os.path.join(HERE, "shot", "DONE"), "w").write(str(len(FRAMES)))
