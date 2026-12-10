"""D17 stylised ginger cat for Blender (metaballs, so the front half and back half are separate rigs that still blend
into one smooth body). Long axis = X (head at +X), up = +Z (belly at -Z when upright), waist at the ROOT origin.

Rig (all empties):  ROOT (fall position + whole-body orientation)
                     ├─ F_BEND (rot Y: +bend tilts the front toward the belly) ─ F_ROLL (rot X: front-half roll)
                     │      chest, neck, head (+ ears, eyes, nose, whiskers, collar), front legs (pivot empties FL_*, FR_*)
                     └─ B_BEND (rot Y: -bend)                                     ─ B_ROLL (rot X: back-half roll)
                            belly, hips, back legs (pivots BL_*, BR_*), tail
Legs: pivot empties rotate about Y; tuck = fold toward the body, out = straight out sideways/down.
"""
import bpy, math
import bl
from mathutils import Vector

FUR = (0.80, 0.26, 0.035)


def empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    o.empty_display_size = 0.1
    if parent: o.parent = parent
    o.location = loc; o.rotation_mode = "XYZ"
    return o


_N = {}


def mball(family, name, parent, loc, radius, kind="BALL", size=None, rot=(0, 0, 0), stiff=2.0, res=0.028):
    k = _N.get(family, 0); _N[family] = k + 1
    name = family if k == 0 else f"{family}.{k:03d}"            # numeric suffix = same metaball family
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res * 0.6; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); bpy.context.scene.collection.objects.link(o)
    el = mb.elements.new(); el.type = kind; el.radius = radius; el.stiffness = stiff
    if size: el.size_x, el.size_y, el.size_z = size
    o.parent = parent; o.location = loc; o.rotation_euler = rot
    return o


def mesh_sphere(name, parent, loc, r, scale=(1, 1, 1), mat=None, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = scale
    for p in o.data.polygons: p.use_smooth = True
    o.parent = parent; o.location = loc
    if mat: bl.assign(o, mat)
    return o


def build():
    fur = bl.mat_noise_bump(bl.mat_basic("fur", FUR, rough=0.62, sss=0.15, sss_radius=(1, 0.5, 0.3)), scale=260, strength=0.18)
    fb = fur.node_tree.nodes["Principled BSDF"]
    if "Sheen Weight" in fb.inputs:
        fb.inputs["Sheen Weight"].default_value = 0.6; fb.inputs["Sheen Tint"].default_value = (1.0, 0.75, 0.5, 1)
    cream = bl.mat_noise_bump(bl.mat_basic("cream", (0.95, 0.9, 0.82), rough=0.7, sss=0.1), scale=260, strength=0.15)
    pink = bl.mat_basic("pink", (0.95, 0.45, 0.5), rough=0.45)
    eye = bl.mat_basic("eye", (0.35, 0.8, 0.25), rough=0.05, coat=1.0, emit=(0.3, 0.8, 0.2), emit_str=0.25)
    black = bl.mat_basic("pupil", (0.01, 0.01, 0.01), rough=0.1, coat=1.0)
    red = bl.mat_basic("collar", (0.85, 0.05, 0.08), rough=0.35, coat=0.4)
    gold = bl.mat_basic("tag", (1.0, 0.75, 0.2), rough=0.2, metal=1.0)
    wh = bl.mat_basic("whisker", (0.95, 0.95, 0.95), rough=0.4)

    R = {}
    R["root"] = root = empty("ROOT")
    R["fb"] = fbend = empty("F_BEND", root); R["fr"] = froll = empty("F_ROLL", fbend)
    R["bb"] = bbend = empty("B_BEND", root); R["br"] = broll = empty("B_ROLL", bbend)

    # ---- body (family "Cat": orange fur) ----
    base = mball("Cat", "Cat", froll, (0.24, 0, 0.02), 0.33, "ELLIPSOID", (1.15, 0.95, 0.95))       # chest
    base.data.materials.append(fur)
    mball("Cat", "Cat.001", froll, (0.05, 0, 0.03), 0.29, "ELLIPSOID", (1.1, 0.9, 0.9))           # front waist
    mball("Cat", "Cat.002", broll, (-0.10, 0, 0.04), 0.30, "ELLIPSOID", (1.1, 0.92, 0.9))          # back waist
    mball("Cat", "Cat.003", broll, (-0.30, 0, 0.04), 0.33, "ELLIPSOID", (1.1, 1.02, 1.0))           # hips
    R["head"] = head = empty("HEAD", froll, (0.60, 0, 0.24))
    mball("Cat", "Cat.004", froll, (0.46, 0, 0.14), 0.19)                                          # neck
    mball("Cat", "Cat.005", head, (0.02, 0, 0.02), 0.31, "ELLIPSOID", (0.95, 1.1, 0.92))           # skull
    mball("Cat", "Cat.006", head, (0.12, 0.10, -0.07), 0.14)                                       # cheeks
    mball("Cat", "Cat.007", head, (0.12, -0.10, -0.07), 0.14)
    # legs: pivot empty at shoulder / hip, leg capsule hangs down (-Z) from it
    legs = {}
    for nm, par, x, y in (("FL", froll, 0.28, 0.13), ("FR", froll, 0.28, -0.13), ("BL", broll, -0.34, 0.15), ("BR", broll, -0.34, -0.15)):
        pv = empty("P_" + nm, par, (x, y, -0.12)); legs[nm] = pv
        mball("Cat", "x", pv, (0, 0, -0.17), 0.10, "CAPSULE", (0.15, 1, 1), rot=(0, math.pi / 2, 0))
        mball("Belly", "x", pv, (0.02, 0, -0.33), 0.09, "ELLIPSOID", (1.3, 1.0, 0.8))
    R["legs"] = legs
    # tail: chain of balls from the hips, curling up
    R["tail"] = tail = empty("TAIL", broll, (-0.56, 0, 0.14))
    for i in range(22):
        u = i / 21.0
        mball("Cat", "x", tail, (-0.62 * u + 0.12 * u ** 3, 0, 0.12 * u + 0.42 * u * u), 0.085 - 0.025 * u)

    # ---- belly patch (family "Belly": cream, pokes out on the belly side only) ----
    bb = mball("Belly", "Belly", froll, (0.22, 0, -0.08), 0.28, "ELLIPSOID", (1.15, 0.72, 0.85)); bb.data.materials.append(cream)
    mball("Belly", "Belly.001", broll, (-0.18, 0, -0.06), 0.27, "ELLIPSOID", (1.25, 0.74, 0.82))
    mball("Belly", "Belly.002", head, (0.18, 0, -0.10), 0.14, "ELLIPSOID", (1.0, 1.15, 0.8))          # muzzle

    # ---- face (meshes on the head) ----
    for s in (1, -1):
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.11, radius2=0.012, depth=0.24)
        eo = bpy.context.object; eo.name = "ear"; eo.parent = head
        eo.location = (-0.02, 0.15 * s, 0.25); eo.rotation_euler = (-0.38 * s, -0.12, 0); eo.scale = (0.55, 1.0, 1.0)
        bl.smooth(eo, 1); bl.assign(eo, fur)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.075, radius2=0.008, depth=0.18)
        ei = bpy.context.object; ei.parent = eo; ei.location = (0.05, 0, -0.015); ei.scale = (0.45, 1, 1)
        bl.smooth(ei, 1); bl.assign(ei, pink)
        mesh_sphere("eye", head, (0.20, 0.12 * s, 0.06), 0.064, (0.5, 1, 1), eye)
        mesh_sphere("pupil", head, (0.226, 0.12 * s, 0.06), 0.045, (0.35, 0.32, 1.0), black)
        mesh_sphere("glint", head, (0.238, 0.10 * s, 0.086), 0.013, (1, 1, 1), bl.mat_basic("glint", (1, 1, 1), emit=(1, 1, 1), emit_str=4))
        for k in range(3):
            bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0035, depth=0.34)
            w = bpy.context.object; w.parent = head
            w.location = (0.29, 0.18 * s, -0.08 + 0.025 * (k - 1)); w.rotation_euler = (math.pi / 2 + 0.1 * (k - 1) * s, 0, 0.18 * s)
            bl.assign(w, wh)
    mesh_sphere("nose", head, (0.325, 0, -0.035), 0.032, (0.7, 1.2, 0.8), pink)
    # collar on the front half (shows which way the FRONT has turned)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.205, minor_radius=0.024, major_segments=48, minor_segments=12)
    col_ = bpy.context.object; col_.name = "collar"; col_.parent = froll; col_.location = (0.45, 0, 0.13)
    col_.rotation_euler = (0, math.pi / 2 + 0.35, 0); col_.scale = (1.0, 1.05, 1.0)
    for p in col_.data.polygons: p.use_smooth = True
    bl.assign(col_, red)
    mesh_sphere("tag", col_, (0.0, 0, -0.19), 0.04, (0.4, 1, 1), gold)
    return R


def leg_pose(R, front, back, frame):
    """front/back in 0..1: 0 = relaxed down, 1 = tucked in (-1 = stretched out, reaching); keyframes the pivots"""
    for nm in ("FL", "FR"):
        pv = R["legs"][nm]
        pv.rotation_euler = (0.25 * (-1 if nm == "FR" else 1) * max(0, -front), -1.45 * max(0, front) + 0.55 * max(0, -front), 0)
        pv.scale = (1, 1, 1 - 0.25 * max(0, front))
        pv.keyframe_insert("rotation_euler", frame=frame); pv.keyframe_insert("scale", frame=frame)
    for nm in ("BL", "BR"):
        pv = R["legs"][nm]
        pv.rotation_euler = (0.35 * (-1 if nm == "BR" else 1) * max(0, -back), 1.45 * max(0, back) - 0.5 * max(0, -back), 0)
        pv.scale = (1, 1, 1 - 0.25 * max(0, back))
        pv.keyframe_insert("rotation_euler", frame=frame); pv.keyframe_insert("scale", frame=frame)


def key(o, frame, loc=None, rot=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=frame)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=frame)


def pose(R, frame, f_roll=None, b_roll=None, bend=None, front=None, back=None):
    """angles in degrees; bend = V-bend at the waist (deg each side)"""
    if bend is not None:
        key(R["fb"], frame, rot=(0, math.radians(bend), 0)); key(R["bb"], frame, rot=(0, -math.radians(bend), 0))
    if f_roll is not None: key(R["fr"], frame, rot=(math.radians(f_roll), 0, 0))
    if b_roll is not None: key(R["br"], frame, rot=(math.radians(b_roll), 0, 0))
    if front is not None or back is not None:
        leg_pose(R, front if front is not None else 0, back if back is not None else 0, frame)


def specks(n=60, seed=3, span=6.0, rise=0.0):
    """emissive dust specks scattered around the cat; animate their parent upward to read as falling"""
    import random
    rnd = random.Random(seed); par = empty("SPECKS")
    m = bl.mat_basic("speck", (1, 1, 1), emit=(0.75, 0.85, 1.0), emit_str=6)
    for i in range(n):
        x, y, z = rnd.uniform(-2.5, 2.5), rnd.uniform(-1.0, 3.5), rnd.uniform(-span / 2, span / 2)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd.uniform(0.006, 0.016), location=(x, y, z))
        o = bpy.context.object; o.parent = par; bl.assign(o, m)
    return par
