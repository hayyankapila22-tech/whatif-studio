"""D17 Blender shots (one script, SHOT=a|b|c|d). Episode times come from timings.json; each shot renders [T0, T1].
  a  0.00- 3.95  hook: upside-down cat already falling (specks streaming up), slow-mo flip on "flip over", pull back on
                 "nothing to push on" (empty void)
  b  3.95- 8.00  "not luck": rewind to upside down; front half turns (cyan ring) then back half (orange ring)
  c  8.00-23.75  signature: slow orbit; V-bend + axis rods; front legs tuck, front whips 190° while back drifts -12°;
                 swap legs; back catches up
  d 23.75-30.50  push into the head (inner-ear callout drawn in 2D); real-speed spin-swap-spin; floor rises; landing
Run:  SHOT=a bash ../../tools/blender/render.sh shots.py   (writes shot_a/....)   test: SHOT=a BL_TEST=30 ...
"""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools", "blender")); sys.path.insert(0, HERE)
os.chdir(HERE)
import bl, bpy, cat

SHOT = os.environ.get("SHOT", "a")
T = bl.timings(); P = T["phrases"]


def W(pi, wi): return P[pi]["words"][wi]["t0"]


RANGES = {"a": (0.0, 3.95), "b": (3.95, 8.0), "c": (8.0, 23.75), "d": (23.75, T["duration"] + 0.05)}
T0, T1 = RANGES[SHOT]
N = int(round((T1 - T0) * bl.FPS)) + 1
def F(t): return 1 + int(round((t - T0) * bl.FPS))

sc = bl.reset()
bl.studio(key=(2.2, -3.2, 3.6), energy=520, rim_color=(0.5, 0.72, 1.0), floor=False)
R = cat.build()
root = R["root"]
UP = (math.pi, 0, 0)          # ROOT rotation for an upside-down cat
cat.key(root, 1, loc=(0, 0, 0), rot=UP)


def ring(name, parent, x, r, color, strength=5.0, arrow=True):
    """glowing rotation ring around a body half (axis = X) with an arrow head; returns (ring, emission socket)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    val = nt.nodes.new("ShaderNodeValue"); val.outputs[0].default_value = 0.0
    mn = nt.nodes.new("ShaderNodeMath"); mn.operation = "MINIMUM"; mn.inputs[1].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(val.outputs[0], em.inputs["Strength"]); nt.links.new(val.outputs[0], mn.inputs[0])
    nt.links.new(mn.outputs[0], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    piv = cat.empty(name + "_piv", parent, (x, 0, 0))
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.014, major_segments=96, minor_segments=8)
    rg = bpy.context.object; rg.name = name; rg.parent = piv; rg.rotation_euler = (0, math.pi / 2, 0); bl.assign(rg, m)
    if not arrow:
        return piv, val.outputs[0]
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.055, radius2=0.0, depth=0.13)
    ah = bpy.context.object; ah.parent = piv; ah.location = (0, -0.02, r); ah.rotation_euler = (math.pi / 2, 0, 0); bl.assign(ah, m)
    return piv, val.outputs[0]


def glow(sock, pairs):
    for t, v in pairs: sock.default_value = v; sock.keyframe_insert("default_value", frame=F(t))


def rod(name, parent, color):
    """thin glowing axis rod along the half's long axis"""
    piv, sock = ring(name, parent, 0.0, 0.001, color, arrow=False)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=0.8)
    o = bpy.context.object; o.parent = parent; o.rotation_euler = (0, math.pi / 2, 0)
    bl.assign(o, bpy.data.materials[name])
    return o, sock


CYAN, ORANGE = (0.25, 0.85, 1.0), (1.0, 0.55, 0.1)
fr_piv, fr_glow = ring("RING_F", R["fb"], 0.25, 0.48, CYAN)
br_piv, br_glow = ring("RING_B", R["bb"], -0.28, 0.48, ORANGE)
glow(fr_glow, [(T0, 0.0)]); glow(br_glow, [(T0, 0.0)])


def ring_follow(piv, t0, t1, a0, a1):
    cat.key(piv, F(t0), rot=(math.radians(a0), 0, 0)); cat.key(piv, F(t1), rot=(math.radians(a1), 0, 0))


# falling specks: a tall column moving up past the cat
sp = cat.specks(n=260, seed=7, span=40.0)
def specks_speed(v, t0=T0, t1=T1, z0=-12.0):
    cat.key(sp, F(t0), loc=(0, 0, z0)); cat.key(sp, F(t1), loc=(0, 0, z0 + v * (t1 - t0)))
    for fc in sp.animation_data.action.fcurves if sp.animation_data and hasattr(sp.animation_data.action, "fcurves") else []:
        for k in fc.keyframe_points: k.interpolation = "LINEAR"

focus = cat.empty("FOCUS", root, (0.05, 0, 0))
cam = bl.camera((1.0, -4.0, 0.4), (0, 0, 0), lens=32, dof_obj=focus, fstop=2.2)


def wobble(t0, t1, amp=0.25, legs=True):
    """falling flail: tail + legs paddle so frame 0 is already moving"""
    t = t0; i = 0
    while t <= t1 + 1e-6:
        s = 1 if i % 2 == 0 else -1
        cat.key(R["tail"], F(t), rot=(0.4 * s * amp * 2, 0.25 * s, 0.3 * s))
        if legs: cat.pose(R, F(t), front=-0.35 + 0.25 * s, back=-0.35 - 0.25 * s)
        t += 0.32; i += 1


if SHOT == "a":
    specks_speed(3.2)
    wobble(T0, 1.15)
    cat.pose(R, F(0.0), f_roll=0, b_roll=0, bend=8)
    f1 = W(0, 4)                                   # "flip" 1.14
    cat.pose(R, F(f1), f_roll=0, b_roll=0, bend=26, front=1.0, back=-0.8)
    cat.pose(R, F(f1 + 0.75), f_roll=185, b_roll=-12, bend=30, front=1.0, back=-0.8)
    cat.pose(R, F(f1 + 0.95), front=-0.8, back=1.0)
    cat.pose(R, F(f1 + 1.65), f_roll=180, b_roll=180, bend=12)
    cat.pose(R, F(f1 + 1.95), bend=0, front=-0.3, back=-0.3)
    cat.pose(R, F(T1), f_roll=180, b_roll=180, bend=0, front=-0.4, back=-0.4)
    cat.key(R["tail"], F(f1 + 0.2), rot=(0.9, 0.1, 0.0)); cat.key(R["tail"], F(T1), rot=(-0.4, 0.2, 0.1))
    # camera: close 3/4 (hero wide) slowly orbiting, then pulls back on "nothing to push on" to show the empty void
    bl.key_cam(cam, 1, (1.05, -3.2, 0.55), (0.05, 0, 0.0))
    bl.key_cam(cam, F(f1), (0.75, -3.35, 0.35), (0.05, 0, 0.0))
    bl.key_cam(cam, F(W(1, 1)), (0.35, -3.7, 0.25), (0.0, 0, 0.05))
    bl.key_cam(cam, N, (-0.1, -4.7, 0.2), (0.0, 0, 0.12))

elif SHOT == "b":
    specks_speed(2.6)
    # rewind: upright -> spin back to upside down fast (reads as a rewind), then front first, then back
    cat.pose(R, 1, f_roll=180, b_roll=180, bend=0, front=-0.4, back=-0.4)
    cat.pose(R, F(4.25), f_roll=180, b_roll=180, bend=0)
    cat.pose(R, F(4.7), f_roll=0, b_roll=0, bend=22, front=0, back=0)
    tf = W(3, 3)                                    # "front" 5.6
    cat.pose(R, F(tf - 0.35), f_roll=0, b_roll=0, bend=28, front=1.0, back=-0.8)
    cat.pose(R, F(tf + 0.85), f_roll=185, b_roll=-12, bend=28, front=1.0, back=-0.8)
    tb = W(4, 2)                                    # "back" 7.22
    cat.pose(R, F(tb - 0.45), f_roll=185, b_roll=-12, front=-0.8, back=1.0)
    cat.pose(R, F(tb + 0.55), f_roll=180, b_roll=180, bend=6)
    cat.pose(R, F(T1), bend=0, front=-0.4, back=-0.4)
    wobble(T0, 4.2)
    glow(fr_glow, [(tf - 0.5, 0.0), (tf - 0.2, 2.28), (tf + 1.0, 2.28), (tb - 0.4, 0.3)])
    ring_follow(fr_piv, tf - 0.35, tf + 0.85, 0, 185)
    glow(br_glow, [(tb - 0.6, 0.0), (tb - 0.3, 2.28), (tb + 0.55, 2.28), (T1, 0.76)])
    ring_follow(br_piv, tb - 0.45, tb + 0.55, -12, 180)
    bl.key_cam(cam, 1, (1.8, -3.0, 0.9), (0.0, 0, 0.0))
    bl.key_cam(cam, F(tf - 0.4), (1.3, -3.4, 0.7), (0.05, 0, 0.0))
    bl.key_cam(cam, N, (0.2, -3.6, 0.55), (-0.05, 0, 0.0))

elif SHOT == "c":
    specks_speed(0.9)                               # slow motion: specks drift
    rf, rf_s = rod("ROD_F", R["fb"], CYAN); rb, rb_s = rod("ROD_B", R["bb"], ORANGE)
    rf.location = (0.62, 0, 0); rb.location = (-0.62, 0, 0)
    tb_ = W(5, 2)                                   # "bends" 8.76
    cat.pose(R, 1, f_roll=0, b_roll=0, bend=4, front=-0.3, back=-0.3)
    cat.pose(R, F(tb_ - 0.1), bend=4)
    cat.pose(R, F(tb_ + 0.8), bend=32)
    glow(rf_s, [(T0, 0), (W(6, 1) - 0.3, 0), (W(6, 1), 3.04)]); glow(rb_s, [(T0, 0), (W(6, 2) - 0.3, 0), (W(6, 2), 3.04)])
    # small "each half can spin" hint: both rings flash and twitch
    sp_ = W(6, 4)                                   # "spin" 10.68
    glow(fr_glow, [(T0, 0), (12.6, 0)]); glow(br_glow, [(T0, 0), (12.9, 0)])
    # front legs tuck ("tucks ... in"), back legs stay out
    tk = W(7, 1)                                    # "tucks" 11.68
    cat.pose(R, F(tk - 0.1), f_roll=0, b_roll=0, front=-0.3, back=-0.3)
    cat.pose(R, F(W(7, 5)), front=1.0, back=-0.6)
    wh = W(8, 4)                                    # "whips" 13.84
    cat.pose(R, F(wh - 0.55), f_roll=0, b_roll=0)
    cat.pose(R, F(wh + 0.75), f_roll=190, b_roll=-12)
    glow(fr_glow, [(wh - 0.8, 0.0), (wh - 0.5, 2.66), (wh + 1.0, 2.66), (15.3, 0.38)])
    ring_follow(fr_piv, wh - 0.55, wh + 0.75, 0, 190)
    glow(br_glow, [(wh - 0.5, 0.0), (wh + 0.75, 0.57)])
    ring_follow(br_piv, wh - 0.55, wh + 0.75, 0, -12)
    # back legs stretch further out on "stick out", back half ring flashes on "barely turns"
    so = W(9, 4)                                    # "out" 16.02
    cat.pose(R, F(so - 0.6), front=1.0, back=-0.6); cat.pose(R, F(so + 0.1), front=1.0, back=-1.0)
    bt = W(10, 4)                                   # "barely" 17.34
    glow(br_glow, [(bt - 0.4, 0.57), (bt - 0.1, 2.66), (18.6, 2.66), (19.2, 0.38)])
    cat.pose(R, F(bt - 0.3), b_roll=-12); cat.pose(R, F(bt + 0.25), b_roll=-15); cat.pose(R, F(bt + 0.7), b_roll=-12)
    # swap: back legs in, front legs out
    cat.pose(R, F(W(12, 0) - 0.1), front=1.0, back=-1.0); cat.pose(R, F(W(12, 2) + 0.1), front=1.0, back=1.0)
    cat.pose(R, F(W(12, 3) - 0.05), front=1.0, back=1.0); cat.pose(R, F(W(12, 5) + 0.15), front=-0.9, back=1.0)
    cu = W(13, 3)                                   # "catches" 22.66
    cat.pose(R, F(cu - 0.4), f_roll=190, b_roll=-12, bend=32)
    cat.pose(R, F(cu + 0.75), f_roll=180, b_roll=180, bend=14)
    cat.pose(R, F(T1), bend=4, front=-0.4, back=-0.5)
    glow(br_glow, [(cu - 0.6, 0.38), (cu - 0.35, 2.66), (cu + 0.9, 2.66), (T1, 0.76)])
    ring_follow(br_piv, cu - 0.4, cu + 0.75, -12, 180)
    cat.key(fr_piv, F(cu - 0.4), rot=(math.radians(190), 0, 0)); cat.key(fr_piv, F(cu + 0.75), rot=(math.radians(180), 0, 0))
    glow(fr_glow, [(cu - 0.6, 0.38), (cu + 0.5, 1.14), (T1, 0.38)])
    glow(rf_s, [(cu + 0.4, 3.04), (T1, 0.0)]); glow(rb_s, [(cu + 0.4, 3.04), (T1, 0.0)])
    # camera: one continuous slow orbit 3/4 front -> side (bend) -> front-high (front whips) -> back (back barely) -> side
    bl.key_cam(cam, 1, (1.6, -3.4, 0.7), (0.0, 0, 0.0))
    bl.key_cam(cam, F(tb_ + 0.6), (0.3, -3.6, 0.35), (0.0, 0, 0.1))
    bl.key_cam(cam, F(11.4), (0.2, -3.3, 0.2), (0.0, 0, 0.1))
    bl.key_cam(cam, F(wh - 0.3), (1.9, -2.6, 0.9), (0.2, 0, 0.05))
    bl.key_cam(cam, F(15.2), (1.6, -2.8, 0.8), (0.15, 0, 0.05))
    bl.key_cam(cam, F(bt - 0.3), (-1.7, -2.6, 0.7), (-0.3, 0, 0.0))
    bl.key_cam(cam, F(19.0), (-1.4, -2.9, 0.6), (-0.25, 0, 0.0))
    bl.key_cam(cam, F(cu - 0.5), (-1.5, -3.0, 0.8), (-0.1, 0, 0.05))
    bl.key_cam(cam, N, (-1.1, -3.4, 0.7), (0.0, 0, 0.0))

elif SHOT == "d":
    cat.key(root, 1, rot=UP)
    specks_speed(2.0, t1=28.9)
    # 23.75: cat upright-ish (just finished), legs out, push into the head (inner ear callout in 2D)
    cat.pose(R, 1, f_roll=180, b_roll=180, bend=4, front=-0.5, back=-0.5)
    s1 = 26.32                                      # "Spin" (ElevenLabs word time)
    cat.pose(R, F(s1 - 0.45), f_roll=180, b_roll=180, bend=4, front=-0.5, back=-0.5)
    cat.pose(R, F(s1 - 0.1), f_roll=0, b_roll=0, bend=26, front=1.0, back=-0.8)            # snap back to upside down
    cat.pose(R, F(s1 + 0.55), f_roll=185, b_roll=-12, bend=30, front=1.0, back=-0.8)       # spin
    sw = 27.04
    cat.pose(R, F(sw + 0.05), f_roll=185, b_roll=-12, front=-0.8, back=1.0)                # swap
    s2 = 27.76
    cat.pose(R, F(s2 - 0.1), f_roll=185, b_roll=-12, bend=30)
    cat.pose(R, F(s2 + 0.55), f_roll=180, b_roll=180, bend=6, front=-0.6, back=-0.6)       # spin
    ld = W(16, 2)                                   # "lands" 28.84
    cat.pose(R, F(ld - 0.2), bend=0, front=-0.15, back=-0.15)
    cat.pose(R, F(ld + 0.1), front=0.0, back=0.0)
    cat.key(root, F(ld - 0.05), loc=(0, 0, 0)); cat.key(root, F(ld + 0.12), loc=(0, 0, -0.05)); cat.key(root, F(ld + 0.4), loc=(0, 0, 0))
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -8)); fl = bpy.context.object
    bl.assign(fl, bl.mat_basic("floor", (0.05, 0.06, 0.08), rough=0.3))
    cat.key(fl, F(T0), loc=(0, 0, -3.0)); cat.key(fl, F(ld - 0.55), loc=(0, 0, -3.0)); cat.key(fl, F(ld), loc=(0, 0, -0.545))
    fl.hide_render = True; fl.keyframe_insert("hide_render", frame=1); fl.keyframe_insert("hide_render", frame=F(ld - 0.6))
    fl.hide_render = False; fl.keyframe_insert("hide_render", frame=F(ld - 0.5))
    cat.key(R["tail"], F(ld), rot=(-0.3, 0.2, 0)); cat.key(R["tail"], F(T1), rot=(-0.6, 0.35, 0))
    hd = R["head"]
    bl.key_cam(cam, 1, (1.7, -2.6, 0.6), (0.4, 0, 0.1))
    bl.key_cam(cam, F(25.5), (1.25, -1.5, 0.5), (0.62, 0, 0.25))
    bl.key_cam(cam, F(s1 - 0.25), (1.4, -4.2, 0.5), (0.0, 0, 0.0))
    bl.key_cam(cam, F(ld - 0.3), (1.2, -4.4, 0.3), (0.0, 0, -0.1))
    bl.key_cam(cam, N, (1.0, -4.0, 0.25), (0.05, 0, -0.1))
    focus.location = (0.05, 0, 0)
    cat.key(focus, F(T0), loc=(0.35, 0, 0.1)); cat.key(focus, F(25.5), loc=(0.6, 0, 0.25)); cat.key(focus, F(s1 - 0.2), loc=(0.05, 0, 0))

# smooth easing everywhere except the specks
for o in bpy.data.objects:
    ad = o.animation_data
    if not ad or not ad.action: continue
    try:
        fcs = ad.action.fcurves
    except AttributeError:
        fcs = [fc for layer in ad.action.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR" if o.name == "SPECKS" else ("CONSTANT" if fc.data_path == "hide_render" else "BEZIER")
            if o.name != "SPECKS": k.easing = "AUTO"

# tracking points for the 2D layer (screen positions per frame -> shot_x/track.json)
TK = {"front": cat.empty("TK_front", R["fr"], (0.22, 0, 0.0)), "back": cat.empty("TK_back", R["br"], (-0.28, 0, 0.0)),
      "head": cat.empty("TK_head", R["head"], (0.05, 0, 0.05)), "ear": cat.empty("TK_ear", R["head"], (-0.03, -0.16, 0.30)),
      "waist": cat.empty("TK_waist", R["root"], (0, 0, 0)),
      "fpaw": cat.empty("TK_fpaw", R["legs"]["FR"], (0.02, 0, -0.33)), "bpaw": cat.empty("TK_bpaw", R["legs"]["BR"], (0.02, 0, -0.33))}
out = f"shot_{SHOT}"
if os.environ.get("TRACK"):
    from bpy_extras.object_utils import world_to_camera_view
    trk = []
    for i in range(N):
        sc.frame_set(1 + i); dg = bpy.context.evaluated_depsgraph_get()
        row = {}
        for k, o in TK.items():
            v = world_to_camera_view(sc, cam, o.matrix_world.translation)
            row[k] = [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)]
        trk.append(row)
    os.makedirs(out, exist_ok=True); json.dump(trk, open(f"{out}/track.json", "w"))
    print("track", out, N)
elif os.environ.get("BL_TEST"):
    for fr in os.environ["BL_TEST"].split(","):
        bl.still(out, int(fr))
else:
    bl.render_seq(out, N)
