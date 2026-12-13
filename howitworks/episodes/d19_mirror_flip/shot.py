"""D19 Blender scene — a tall framed mirror in a dark studio (ray-traced reflection), with two props:
CARD  = a paper name card "RYAN" (lines 1-2 and 6-8): spins / flips in front of the mirror.
GIZMO = a hub with 3 arrows (lines 3-5): yellow UP, white RIGHT, red AT THE MIRROR.
Everything is driven per frame from episode time t (frame i -> t = i/30) and timings.json.
Writes shot/NNNN.png (absolute frame numbers) and shot/track.json (screen positions for the 2D labels).
Run:  BL_TEST=<frame> bash ../../tools/blender/render.sh shot.py   |   bash ../../tools/blender/render.sh shot.py
Mirror = the plane y = 0 (XZ), facing -y. The camera is on the -y side.
"""
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy
from mathutils import Vector, Euler, Matrix
from bpy_extras.object_utils import world_to_camera_view

T = bl.timings(); P = T["phrases"]; DUR = T["duration"]
def p0(i): return P[i]["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]; return (ks[n] if ks else P[i]["words"][0])["t0"]

BACKW = kw(0); UPSD = kw(1); L2 = p0(2); FRONT = kw(3); CUT_B = p0(4) - 0.12; UP = kw(4); RIGHT = kw(6)
ATM = kw(8); STRAIGHT = kw(9); L10 = p0(10); L11 = p0(11); CUT_C = p0(12) - 0.2; TURNED = kw(13); SPUN = wt(14, 1)
FLIP = wt(15, 0); TOP = kw(15); UPDN = kw(16); L17 = p0(17); YOU = kw(18)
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
sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 6
w = sc.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (0.010, 0.012, 0.018, 1)

# mirror (silver, near-perfect) + dark frame
mirror_m = bl.mat_basic("mirror", (0.86, 0.91, 0.93), rough=0.012, metal=1.0)
frame_m = bl.mat_basic("frame", (0.035, 0.03, 0.028), rough=0.32, metal=0.6, coat=0.5)
MW, MH, MZ = 6.0, 2.6, 0.14
mir = bl.box("mirror", (0, 0.02, MZ + MH / 2), (MW, 0.04, MH), 0); bl.assign(mir, mirror_m)
for nm, loc, dims in (("fl", (-MW / 2 - 0.07, 0.03, MZ + MH / 2), (0.14, 0.12, MH + 0.28)), ("fr", (MW / 2 + 0.07, 0.03, MZ + MH / 2), (0.14, 0.12, MH + 0.28)),
                      ("ft", (0, 0.03, MZ + MH + 0.07), (MW + 0.28, 0.12, 0.14)), ("fb", (0, 0.03, MZ - 0.07), (MW + 0.28, 0.12, 0.14))):
    bl.assign(bl.box(nm, loc, dims, 0.03), frame_m)
# thin bright bevel line along the inside of the frame (catches the light, reads as a glass edge)
bev_m = bl.mat_basic("bevel", (1, 1, 1), emit=(0.8, 0.85, 0.95), emit_str=0.6)
for nm, loc, dims in (("bt", (0, -0.005, MZ + MH - 0.005), (MW, 0.01, 0.012)), ("bb", (0, -0.005, MZ + 0.005), (MW, 0.01, 0.012))):
    bl.assign(bl.box(nm, loc, dims, 0), bev_m)
wall_m = bl.mat_basic("wall", (0.045, 0.05, 0.06), rough=0.8)
bl.assign(bl.box("wall", (0, 0.2, 4), (30, 0.1, 10), 0), wall_m)
floor_m = bl.mat_basic("floor", (0.05, 0.052, 0.058), rough=0.22)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, -10, 0)); fl = bpy.context.object; bl.assign(fl, floor_m)

# ---------------- CARD ----------------
CW, CH, CT = 1.3, 0.8, 0.012
card_root = bpy.data.objects.new("card_root", None); sc.collection.objects.link(card_root)
paper_m = bl.mat_noise_bump(bl.mat_basic("paper", (0.93, 0.91, 0.86), rough=0.75), scale=90, strength=0.05)
card = bl.box("card", (0, 0, 0), (CW, CT, CH), 0.004); bl.assign(card, paper_m); card.parent = card_root
core = bl.box("core", (0, 0, 0), (CW - 0.01, CT * 0.3, CH - 0.01), 0); bl.assign(core, bl.mat_basic("core", (0.9, 0.89, 0.85), rough=0.8)); core.parent = card_root
ink_m = bl.mat_basic("ink", (0.02, 0.025, 0.04), rough=0.45)
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
bpy.ops.object.text_add(location=(0, 0, 0)); tx = bpy.context.object; tx.name = "text"
tx.data.body = "RYAN"; tx.data.font = bpy.data.fonts.load(FONT); tx.data.size = 0.42
tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.extrude = 0.0015
bl.assign(tx, ink_m)
tx.rotation_euler = (math.radians(90), 0, 0)          # text faces -y (the card's front)
tx.location = (0, -CT / 2 - 0.003, -0.01); tx.parent = card_root
# a thin red underline (marker) so the card reads as hand-made
red_m = bl.mat_basic("redline", (0.75, 0.06, 0.04), rough=0.5)
ul = bl.box("underline", (0.0, -CT / 2 - 0.002, -0.25), (0.82, 0.002, 0.035), 0.005); bl.assign(ul, red_m); ul.parent = card_root

CARD_POS = Vector((-0.55, -1.6, 1.3))

# ---------------- GIZMO ----------------
giz = bpy.data.objects.new("giz", None); sc.collection.objects.link(giz)
hub_m = bl.mat_basic("hub", (0.85, 0.86, 0.9), rough=0.18, metal=0.9, coat=0.6)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=0.13, location=(0, 0, 0))
hub = bpy.context.object; hub.name = "hub"; bl.smooth(hub, 0); bl.assign(hub, hub_m); hub.parent = giz
AX = {}
for name, colr, emit in (("up", (1.0, 0.72, 0.05), (1.0, 0.6, 0.0)), ("right", (0.9, 0.92, 0.96), None), ("at", (0.95, 0.08, 0.05), (1.0, 0.05, 0.0))):
    m = bl.mat_basic("ax_" + name, colr, rough=0.25, coat=0.8, emit=emit, emit_str=0.25 if emit else 0.0)
    piv = bpy.data.objects.new("piv_" + name, None); sc.collection.objects.link(piv); piv.parent = giz
    shaft = bl.cylinder("shaft_" + name, (0, 0, 0.5), 0.045, 1.0, verts=32); bl.assign(shaft, m); shaft.parent = piv
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.11, radius2=0.0, depth=0.24, location=(0, 0, 1.1))
    cone = bpy.context.object; cone.name = "cone_" + name; bl.smooth(cone, 0); bl.assign(cone, m); cone.parent = piv
    AX[name] = (piv, shaft, cone)
# local +z of each pivot -> its world direction
AX["up"][0].rotation_euler = (0, 0, 0)
AX["right"][0].rotation_euler = (0, math.radians(90), 0)       # +z -> +x
AX["at"][0].rotation_euler = (math.radians(-90), 0, 0)          # +z -> +y (towards the mirror)
GIZ_POS = Vector((-0.15, -1.45, 1.05)); ARM = 0.72

# ---------------- lights ----------------
bl.area_light((-2.6, -3.4, 3.4), (-0.3, -1.3, 1.1), 520, 2.4, (1.0, 0.95, 0.9))      # warm-white key, front left
bl.area_light((3.2, -2.2, 2.2), (-0.3, -1.3, 1.1), 180, 1.6, (0.6, 0.78, 1.0))      # cool rim, right
bl.area_light((0, -1.5, 4.2), (0, -1.0, 0.8), 140, 3.0, (1, 1, 1))                   # soft top
bl.area_light((0, -6.0, 1.0), (0, 0, 1.2), 40, 4.0, (0.8, 0.85, 1.0))               # faint front fill
# a soft strip glowing on the wall left + right of the mirror (gives the frame edges a highlight)
glow_m = bl.mat_basic("glow", (1, 1, 1), emit=(0.55, 0.65, 0.85), emit_str=1.2)
for sx in (-1, 1): bl.assign(bl.box(f"strip{sx}", (sx * 3.8, 0.12, MZ + MH / 2), (0.06, 0.02, MH), 0), glow_m)
# lights must not show up in the mirror (or on the glossy floor) as big white panels
for L in [o for o in bpy.data.objects if o.type == "LIGHT"]:
    L.visible_glossy = False
# behind the camera: a few dim vertical light strips + a back wall, so the mirror reflects a real room (reads as a mirror)
strip_m = bl.mat_basic("bstrip", (1, 1, 1), emit=(1.0, 0.86, 0.68), emit_str=2.2)
for k, x in enumerate((-5.4, -3.0, -0.6, 1.8, 4.2, 6.6)):
    bl.assign(bl.box(f"bstrip{k}", (x, -8.5, 2.0), (0.12, 0.05, 3.2), 0), strip_m)
bl.assign(bl.box("backwall", (0, -8.7, 3), (30, 0.1, 8), 0), wall_m)
# one small hidden-from-camera highlight light for the metal (its reflection sits outside the frame)
hl = bl.area_light((-1.5, -2.5, 4.6), (-0.2, -1.4, 1.1), 160, 0.6, (1, 1, 1)); hl.visible_glossy = False

# ---------------- camera ----------------
focus = bpy.data.objects.new("focus", None); sc.collection.objects.link(focus)
cam = bl.camera((2.0, -4.6, 1.6), (0, 0, 1.1), lens=30, dof_obj=focus, fstop=2.2)


def look(loc, tgt, lens):
    cam.location = Vector(loc); bl.look_at(cam, Vector(tgt)); cam.data.lens = lens


def card_pose(t):
    """returns (visible, yaw deg, pitch deg, bob)"""
    if t < CUT_B or t >= VEND:
        tt = t if t < CUT_B else t - VEND
        yaw = lerp(lerp(100, 118, prog(tt, 0, 4.2)), 180, ease(prog(tt, L2 - 0.1, 0.7)))   # slow turn at frame 0, both readable, then faces the mirror
        return True, yaw, 0.0
    if t >= CUT_C:
        yaw = 0.0
        yaw = lerp(yaw, 180, ease(prog(t, TURNED - 0.05, 1.0)))   # "turned the paper" -> faces the mirror
        yaw = lerp(yaw, 0, ease(prog(t, SPUN - 0.05, 0.75)))       # "spun it sideways" -> spins back
        pitch = lerp(0, 180, ease(prog(t, FLIP + 0.05, 1.0)))      # "flip it top over bottom"
        return True, yaw, pitch
    return False, 0, 0


def cam_pose(t):
    A_LOC, A_TGT = (1.4, -3.6, 1.45), (-0.6, -0.6, 1.3)
    if t < CUT_B or t >= VEND:
        tt = t if t < CUT_B else t - VEND
        d = 0.05 * tt                                              # never static
        loc = (A_LOC[0] - 0.08 * d, A_LOC[1] + 0.25 * d, A_LOC[2]); tgt = A_TGT
        u = ease(prog(tt, UPSD - 0.3, 2.4))                         # push towards the reflection ("why not upside down")
        loc = lerpv(loc, (1.15, -3.05, 1.42), u); tgt = lerpv(tgt, (-0.5, 0.1, 1.3), u)
        o = ease(prog(tt, L2 + 0.5, FRONT - L2 + 0.4))              # orbit to the side for "front to back"
        loc = lerpv(loc, (2.9, -2.9, 1.95), o); tgt = lerpv(tgt, (0.0, -0.8, 1.3), o)
        return loc, tgt, lerp(28, 22, o)
    if t < CUT_C:
        a = prog(t, CUT_B, 7.0)
        loc = lerpv((1.5, -3.5, 1.75), (1.35, -3.25, 1.7), a); tgt = (-0.3, -0.45, 1.2)
        p = ease(prog(t, STRAIGHT - 0.25, 1.1))                    # push in on "straight back"
        loc = lerpv(loc, (1.25, -3.0, 1.62), p); tgt = lerpv(tgt, (-0.2, -0.55, 1.22), p)
        o = ease(prog(t, L10 - 0.25, 1.7))                         # orbit to the side: tip to tip
        loc = lerpv(loc, (3.0, -1.1, 1.55), o); tgt = lerpv(tgt, (-0.17, -0.17, 1.15), o)
        return loc, tgt, lerp(28, 22, o)
    u = prog(t, CUT_C, VEND - CUT_C)
    loc = lerpv((1.5, -3.75, 1.5), (1.35, -3.45, 1.45), u); tgt = A_TGT
    p = ease(prog(t, UPDN - 0.4, 1.4))                             # push to the upside-down reflection
    loc = lerpv(loc, (0.75, -2.55, 1.38), p); tgt = lerpv(tgt, (-0.5, 1.2, 1.3), p)
    return loc, tgt, 28


def apply(t):
    vis, yaw, pitch = card_pose(t)
    bob = 0.025 * math.sin(t * 1.7)
    card_root.location = CARD_POS + Vector((0, 0, bob))
    card_root.rotation_euler = Euler((0, 0, math.radians(yaw)), "XYZ")
    if pitch:
        card_root.rotation_euler = (Euler((0, 0, math.radians(yaw)), "XYZ").to_matrix() @ Euler((math.radians(pitch), 0, 0), "XYZ").to_matrix()).to_euler("XYZ")
    for o in (card, core, tx, ul):
        o.hide_render = not vis
    gv = (not vis) and CUT_B <= t < CUT_C
    giz.location = GIZ_POS + Vector((0, 0, 0.02 * math.sin(t * 1.5)))
    giz.rotation_euler = (0, 0, 0)
    grow = {"up": eout(prog(t, CUT_B - 0.2, 0.6)), "right": eout(prog(t, RIGHT - 0.05, 0.45)), "at": eout(prog(t, ATM - 0.1, 0.5))}
    for name, (piv, shaft, cone) in AX.items():
        g = grow[name]; L = ARM * max(g, 0.001)
        shaft.scale = (1, 1, L); shaft.location = (0, 0, L / 2 + 0.08)
        cone.location = (0, 0, L + 0.08 + 0.12); cone.scale = (1, 1, 1) if g > 0.02 else (0.001, 0.001, 0.001)
        for o in (shaft, cone): o.hide_render = not gv or g < 0.02
    hub.hide_render = not gv
    loc, tgt, lens = cam_pose(t)
    look(loc, tgt, lens)
    focus.location = Vector(tgt)


def refl(v): return Vector((v.x, -v.y, v.z))


def track(t):
    bpy.context.view_layer.update()
    def S(v):
        p = world_to_camera_view(sc, cam, v); return [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1)]
    cc = card_root.matrix_world.translation.copy()
    d = {"card": S(cc), "card_r": S(refl(cc))}
    mw = card_root.matrix_world
    for nm, lp in (("ctop", (0, 0, CH / 2)), ("cbot", (0, 0, -CH / 2)), ("cl", (-CW / 2, 0, 0)), ("cr", (CW / 2, 0, 0))):
        v = mw @ Vector(lp); d[nm] = S(v); d[nm + "_r"] = S(refl(v))
    g = giz.matrix_world.translation.copy(); d["hub"] = S(g); d["hub_r"] = S(refl(g))
    for name, (piv, shaft, cone) in AX.items():
        v = cone.matrix_world.translation.copy(); d[name] = S(v); d[name + "_r"] = S(refl(v))
    return d


def track_all():
    out = {}
    for i in FRAMES:
        t = i / 30; sc.frame_set(i); apply(t); out[i] = track(t)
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
