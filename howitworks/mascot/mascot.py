"""Channel mascot "Bolt" (owner 2026-12-15: our OWN presenter in the speedy_devv mascot role — must not copy his look).
A friendly 3D robot: big rounded head (1 : 2.5 head-to-body feel) with a dark glass visor and glowing cyan LED eyes, warm
yellow body, white mitten hands, small antenna. Rendered once as transparent pose loops, composited by engine.py
(`Mascot`) at the bottom-centre, cropped at the waist, sliding up from below.
Output: mascot/<pose>/0000.png .. 0029.png (1-second loops, 30 fps, 1080x1920 frame at BL_PCT, alpha background).
Run (inside howitworks/mascot):  /home/claude/bpyenv/bin/python mascot.py [pose ...]     (BL_TEST=1 -> one frame per pose)
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools", "blender"))
os.chdir(HERE)
import bl, bpy
from mathutils import Vector, Euler

POSES = ["idle", "present", "point", "shield", "stop", "wave", "thumbs", "wow"]
N = 30

sc = bl.reset()
sc.render.film_transparent = True
sc.view_settings.view_transform = "AgX"
body_m = bl.mat_basic("body", (1.0, 0.72, 0.08), rough=0.28, coat=1.0)
white_m = bl.mat_basic("white", (0.93, 0.94, 0.96), rough=0.3, coat=0.8)
dark_m = bl.mat_basic("visor", (0.015, 0.02, 0.03), rough=0.06, coat=1.0, spec=1.0)
grey_m = bl.mat_basic("joint", (0.25, 0.27, 0.31), rough=0.4, metal=0.6)
eye_m = bl.mat_basic("eye", (0.2, 0.9, 1.0), emit=(0.25, 0.9, 1.0), emit_str=6.0)
EYE_COL = eye_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
tip_m = bl.mat_basic("tip", (1.0, 0.3, 0.2), emit=(1.0, 0.25, 0.15), emit_str=4.0)


def rounded_box(name, loc, dims, bevel, mat, par=None):
    o = bl.box(name, loc, dims, bevel=bevel); o.modifiers["bevel"].segments = 8
    for p in o.data.polygons: p.use_smooth = True
    bl.assign(o, mat)
    if par is not None: o.parent = par
    return o


def sphere(name, loc, r, mat, par=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24); o = bpy.context.object
    o.name = name; o.scale = scale; bl.smooth(o, 0); bl.assign(o, mat)
    if par is not None: o.parent = par
    return o


def capsule(name, a, b, r, mat, par=None):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a + b) / 2, vertices=32); o = bpy.context.object
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.name = name; bl.smooth(o, 0); bl.assign(o, mat)
    for e in (a, b): sphere(name + "_cap", e, r, mat, par=o if False else None).parent = par if par is not None else None
    if par is not None: o.parent = par
    return o


ROOT = bpy.data.objects.new("root", None); sc.collection.objects.link(ROOT)
BOB = bpy.data.objects.new("bob", None); sc.collection.objects.link(BOB); BOB.parent = ROOT
# torso (cropped at the waist by the frame bottom)
rounded_box("torso", (0, 0, -0.05), (1.05, 0.7, 1.0), 0.3, body_m, BOB)
rounded_box("chest_plate", (0, -0.35, 0.05), (0.5, 0.05, 0.32), 0.06, white_m, BOB)
sphere("chest_light", (0, -0.385, 0.05), 0.06, eye_m, BOB)
capsule("neck", (0, 0, 0.42), (0, 0, 0.6), 0.12, grey_m, BOB)
# head + visor + eyes + antenna
HEAD = bpy.data.objects.new("head", None); sc.collection.objects.link(HEAD); HEAD.parent = BOB; HEAD.location = (0, 0, 1.0)
rounded_box("skull", (0, 0, 1.0), (1.25, 1.0, 0.92), 0.38, body_m, HEAD)
rounded_box("visor", (0, -0.42, 0.98), (1.0, 0.25, 0.58), 0.22, dark_m, HEAD)
EYES = [sphere(f"eye{k}", (x, -0.56, 1.0), 0.085, eye_m, HEAD, scale=(1.0, 0.4, 1.35)) for k, x in enumerate((-0.22, 0.22))]
for x in (-0.66, 0.66): sphere("ear", (x, 0, 1.0), 0.13, white_m, HEAD, scale=(0.6, 1, 1))
capsule("antenna", (0.2, 0, 1.45), (0.28, 0, 1.68), 0.025, grey_m, HEAD)
sphere("antenna_tip", (0.28, 0, 1.7), 0.06, tip_m, HEAD)
# arms: shoulder pivot -> upper arm -> elbow pivot -> forearm -> mitten hand (+ thumb)
ARMS = {}
for side in (-1, 1):
    sh = bpy.data.objects.new(f"shoulder{side}", None); sc.collection.objects.link(sh); sh.parent = BOB
    sh.location = (0.6 * side, 0, 0.25)
    sphere("shoulder_ball", (0.6 * side, 0, 0.25), 0.15, grey_m, sh)
    capsule("upper", (0.6 * side, 0, 0.25), (0.6 * side, 0, -0.15), 0.1, white_m, sh)
    el = bpy.data.objects.new(f"elbow{side}", None); sc.collection.objects.link(el); el.parent = sh
    el.location = (0.6 * side, 0, -0.15)
    capsule("fore", (0.6 * side, 0, -0.15), (0.6 * side, 0, -0.5), 0.09, white_m, el)
    hand = sphere("hand", (0.6 * side, 0, -0.6), 0.14, body_m, el, scale=(1.0, 0.75, 1.1))
    thumb = capsule("thumb", (0.6 * side - 0.1 * side, -0.05, -0.58), (0.6 * side - 0.17 * side, -0.07, -0.48), 0.045, body_m, el)
    finger = capsule("finger", (0.6 * side, -0.02, -0.7), (0.6 * side, -0.02, -0.86), 0.04, body_m, el)
    ARMS[side] = (sh, el, finger, thumb)
# pivots must rotate about their own joint: re-parent with inverse so world positions stay put
bpy.context.view_layer.update()
def _depth(o):
    d = 0
    while o.parent is not None: o = o.parent; d += 1
    return d
for o in sorted(bpy.data.objects, key=_depth):           # parents first, so nested pivots keep their rest positions
    if o.parent is not None:
        bpy.context.view_layer.update()
        o.matrix_parent_inverse = o.parent.matrix_world.inverted()

# camera: orthographic, mascot cropped at the waist at the bottom of a 1080x1920 frame, ~25 % of frame height
cam = bl.camera((0, -10, 2.2), (0, 0, 2.2), lens=50)
cam.data.type = "ORTHO"; cam.data.ortho_scale = 7.6
cam.location = (0, -10, 3.55); cam.rotation_euler = (math.radians(90), 0, 0)
bl.area_light((-2.5, -4, 4), (0, 0, 1), 900, 3.0, (1.0, 0.96, 0.9))
bl.area_light((3.5, 2.5, 2.5), (0, 0, 1), 1200, 1.5, (0.5, 0.75, 1.0))     # cool rim (separates from dark scenes)
bl.area_light((0, -5, -1), (0, 0, 0.5), 220, 4.0)


def rot(o, x=0, y=0, z=0): o.rotation_euler = Euler((math.radians(x), math.radians(y), math.radians(z)))


def rotA(o, x=0, y=0, z=0): rot(o, x, -y, z)      # arm pivots: +y = raise outward/up on screen


def pose(name, f):
    u = f / N; w = 2 * math.pi * u
    BOB.location = (0, 0, 0.035 * math.sin(w)); rot(BOB, 0, 2.0 * math.sin(w), 0)
    rot(HEAD, 3 * math.sin(w + 1), 0, 4 * math.sin(w * 1 + 0.5))
    blink = 1.0 if not (0.62 < u < 0.7) else 0.15
    for e in EYES: e.scale = (1.0, 0.4, 1.35 * blink)
    EYE_COL.default_value = 6.0
    (shL, elL, fiL, thL), (shR, elR, fiR, thR) = ARMS[-1], ARMS[1]
    for o in (shL, elL, shR, elR): rot(o)
    for o in (fiL, fiR): o.hide_render = True
    for o in (thL, thR): o.hide_render = False
    s = math.sin(w)
    if name == "idle":
        rotA(shL, 0, -8, 0); rotA(shR, 0, 8, 0)
    elif name == "present":                 # right palm up, presenting the thing above
        rotA(shR, -25, 70 + 3 * s, 0); rotA(elR, -60, 20, 0); rotA(shL, 0, -8, 0)
    elif name == "point":                   # right index finger pointing up
        rotA(shR, 0, 150 + 3 * s, 0); rotA(elR, 0, 20, 0); fiR.hide_render = False; rotA(shL, 0, -8, 0)
    elif name == "shield":                  # hand on the visor top, shielding from the glare
        rotA(shR, -30, 135, 0); rotA(elR, 0, 95, 0); rotA(shL, 0, -8, 0)
        rot(HEAD, -6, 0, 0)
    elif name == "stop":                    # palm out to the camera
        rotA(shR, -75, 35, 0); rotA(elR, -40, 0, 0); rotA(shL, 0, -8, 0)
    elif name == "wave":
        rotA(shR, 0, 145, 0); rotA(elR, 0, 25 + 25 * math.sin(w * 2), 0); rotA(shL, 0, -8, 0)
    elif name == "thumbs":
        rotA(shR, -60, 40, 0); rotA(elR, -70, 0, 0); rotA(shL, 0, -8, 0); rot(thR, 0, 0, 0)
    elif name == "wow":                     # both hands up by the head
        rotA(shR, 0, 125, 0); rotA(elR, 0, 60 + 5 * s, 0); rotA(shL, 0, -125, 0); rotA(elL, 0, -60 - 5 * s, 0)
        EYE_COL.default_value = 9.0
        for e in EYES: e.scale = (1.25, 0.4, 1.6 * blink)


poses = [a for a in sys.argv[1:] if a in POSES] or POSES
test = bool(os.environ.get("BL_TEST"))
for name in poses:
    os.makedirs(name, exist_ok=True)
    for f in ([7] if test else range(N)):
        fp = os.path.join(HERE, name, (f"test_{f:04d}.png" if test else f"{f:04d}.png"))
        if not test and os.path.exists(fp): continue
        pose(name, f); bpy.context.view_layer.update()
        sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
    print("[bl] pose", name, "done", flush=True)
