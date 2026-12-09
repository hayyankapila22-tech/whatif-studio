"""D16 Blender hero shot A — split-screen hook: LEFT = USA (white washed egg in a fridge-door cup, cold light),
RIGHT = EUROPE (brown egg in a carton cup on a wooden shelf, warm light). Camera already moving at frame 0.
Covers 0 s -> end of line 2 (+ re-used for line 7 / payoff / loop). Render: bash ../../tools/blender/render.sh shot_a.py"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "blender"))
import bl
from mathutils import Vector

T = bl.timings(); P = T["phrases"]
DUR_S = P[4]["t0"] + 0.4                       # until the first bloom line starts (+ overlap for the crossfade)
N = int(DUR_S * bl.FPS) + 1
sc = bl.reset()

# ---- materials ----
white_egg = bl.mat_noise_bump(bl.mat_basic("egg_white", (0.9, 0.87, 0.82), rough=0.38, sss=0.15, sss_radius=(1, 0.8, 0.6), coat=0.25),
                              scale=140, strength=0.08)
brown_egg = bl.mat_noise_bump(bl.mat_basic("egg_brown", (0.42, 0.2, 0.09), rough=0.62, sss=0.08, sss_radius=(1, 0.5, 0.3)),
                              scale=120, strength=0.12, color_var=0.6, base=(0.42, 0.2, 0.09))
plastic = bl.mat_basic("fridge_plastic", (0.86, 0.9, 0.95), rough=0.22, coat=0.3)
fridge_wall = bl.mat_basic("fridge_wall", (0.45, 0.55, 0.68), rough=0.35)
fridge_light = bl.mat_basic("fridge_light", (1, 1, 1), emit=(0.75, 0.88, 1.0), emit_str=3.0)
carton = bl.mat_noise_bump(bl.mat_basic("carton", (0.34, 0.3, 0.24), rough=0.95), scale=40, strength=0.45, color_var=0.5, base=(0.34, 0.3, 0.24))
wood = bl.mat_noise_bump(bl.mat_basic("wood", (0.24, 0.12, 0.05), rough=0.5), scale=22, strength=0.25, color_var=0.9, base=(0.24, 0.12, 0.05))
kitchen_wall = bl.mat_basic("kitchen_wall", (0.22, 0.14, 0.09), rough=0.8)
window = bl.mat_basic("window_glow", (1, 1, 1), emit=(1.0, 0.78, 0.5), emit_str=2.5)
divider = bl.mat_basic("divider", (0.02, 0.02, 0.025), rough=0.6)

# ---- LEFT: USA fridge door ----
LX, RX = -0.78, 0.78
bl.assign(bl.box("tray", (LX, -1.0, -0.66), (1.6, 5.8, 0.1), 0.03), plastic)
for k, (x, y) in enumerate([(LX, 0.0), (LX - 0.55, 1.3), (LX + 0.45, 1.5), (LX - 0.1, 2.3)]):
    cup = bl.cylinder(f"cupL{k}", (x, y, -0.5), 0.33, 0.26); bl.assign(cup, plastic)
    e = bl.egg(f"eggL{k}", (x, y, 0.02), 1.0); bl.assign(e, white_egg)
bl.assign(bl.box("fridge_back", (LX, 3.2, 1.0), (1.8, 0.1, 5.0), 0), fridge_wall)
bl.assign(bl.box("fridge_lamp", (LX, 2.4, 2.2), (1.2, 0.3, 0.08), 0.02), fridge_light)
bl.assign(bl.box("fridge_side", (LX - 0.95, 1.0, 1.0), (0.1, 4.6, 5.0), 0), fridge_wall)

# ---- RIGHT: Europe shelf ----
bl.assign(bl.box("shelf", (RX, -1.0, -0.72), (1.7, 6.0, 0.14), 0.02), wood)
bl.assign(bl.box("carton_base", (RX, 0.3, -0.6), (1.5, 3.2, 0.1), 0.02), carton)
for k, (x, y) in enumerate([(RX, 0.0), (RX + 0.5, 1.3), (RX - 0.45, 1.45), (RX + 0.1, 2.3)]):
    cup = bl.cylinder(f"cupR{k}", (x, y, -0.5), 0.36, 0.26); bl.assign(cup, carton)
    e = bl.egg(f"eggR{k}", (x, y, 0.02), 1.0, rot=(0, 0, k)); bl.assign(e, brown_egg)
bl.assign(bl.box("kitchen_back", (RX, 3.4, 1.0), (1.9, 0.1, 5.0), 0), kitchen_wall)
bl.assign(bl.box("window", (RX + 0.4, 3.3, 1.9), (0.9, 0.05, 1.4), 0.02), window)

# ---- divider (seen edge-on = clean split line) ----
bl.assign(bl.box("divider", (0, 0.4, 1.0), (0.03, 7.0, 6.0), 0), divider)

# ---- lights ----
bl.area_light((LX, -0.6, 2.4), (LX, 0.2, 0), 170, 1.6, (0.72, 0.86, 1.0))     # fridge light (cold)
bl.area_light((LX - 1.6, -1.4, 0.6), (LX, 0, 0), 120, 1.0, (0.8, 0.9, 1.0))
bl.area_light((RX + 2.2, -0.8, 1.6), (RX, 0.2, 0), 260, 1.8, (1.0, 0.72, 0.45))  # window light (warm)
bl.area_light((RX - 0.5, -1.8, 0.2), (RX, 0, 0), 90, 1.5, (1.0, 0.85, 0.7))
bl.area_light((0, 2.6, 2.0), (0, 0, 0.3), 160, 1.0, (1, 1, 1))                   # back rim on both eggs

# ---- camera: already moving at frame 0, slow push + tiny drift ----
focus = bl.box("focus", (0, 0, 0.05), (0.01, 0.01, 0.01), 0); focus.hide_render = True
cam = bl.camera((0, -8.4, 0.55), (0, 0.3, 0.02), lens=50, dof_obj=focus, fstop=0.35)
bl.key_cam(cam, 1, (0.08, -8.2, 2.5), (0, 0.4, -0.1))
bl.key_cam(cam, N, (-0.08, -7.3, 2.2), (0, 0.4, -0.05))
for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

if os.environ.get("BL_TEST"):
    bl.still("shot_a", int(os.environ["BL_TEST"]))
else:
    bl.render_seq("shot_a", N)
