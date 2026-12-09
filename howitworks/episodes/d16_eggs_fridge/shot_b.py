"""D16 Blender hero shot B — the bloom: one brown egg in a dark studio, camera pushing in; on "coat" the thin outer coat
lights up (cyan sheen), on "bloom" a quarter of the egg slides away to show the layers (bloom coat / shell / white / yolk).
Covers line 3 (+0.4 s each side). Render after shot A: bash ../../tools/blender/render.sh shot_b.py"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "blender"))
import bl, bpy

T = bl.timings(); P = T["phrases"]
T0 = P[4]["t0"] - 0.4                       # shot starts here (episode time)
T1 = P[6]["t0"] + 0.35                      # ... and ends here
N = int((T1 - T0) * bl.FPS) + 1
def F(t): return 1 + int(round((t - T0) * bl.FPS))
COAT = [w for w in P[4]["words"] if w["kw"]][0]["t0"]
BLOOM = [w for w in P[5]["words"] if w["kw"]][0]["t0"]

sc = bl.reset()
bl.studio(key=(2.5, -3.0, 3.5), energy=420, rim_color=(0.6, 0.8, 1.0), floor_col=(0.02, 0.025, 0.033))

brown = bl.mat_noise_bump(bl.mat_basic("shell_out", (0.42, 0.2, 0.09), rough=0.6, sss=0.05), scale=120, strength=0.12,
                          color_var=0.6, base=(0.42, 0.2, 0.09))
shell_in = bl.mat_noise_bump(bl.mat_basic("shell_in", (0.92, 0.88, 0.8), rough=0.9), scale=200, strength=0.3)
white = bl.mat_basic("egg_white", (0.96, 0.95, 0.88), rough=0.12, sss=0.3, sss_radius=(1, 1, 0.9))
wb = white.node_tree.nodes["Principled BSDF"]; wb.inputs["Transmission Weight"].default_value = 0.25; wb.inputs["IOR"].default_value = 1.36
yolk = bl.mat_basic("yolk", (1.0, 0.5, 0.02), rough=0.3, sss=0.3, sss_radius=(1, 0.5, 0.2), coat=0.5, emit=(1.0, 0.45, 0.05), emit_str=0.35)
bloom = bpy.data.materials.new("bloom"); bloom.use_nodes = True
nt = bloom.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (0.35, 0.9, 1.0, 1); em.inputs["Strength"].default_value = 3.0
lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
amt = nt.nodes.new("ShaderNodeMath"); amt.operation = "MULTIPLY"; amt.inputs[1].default_value = 0.0   # animated strength
nt.links.new(lw.outputs["Facing"], pw.inputs[0]); nt.links.new(pw.outputs[0], amt.inputs[0])
nt.links.new(amt.outputs[0], mix.inputs["Fac"]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs["Surface"])
KEY = amt.inputs[1]

# egg = shell (solid ring) + bloom film + white + yolk
shell = bl.egg("shell", (0, 0, 0), 1.0); sol = shell.modifiers.new("solid", "SOLIDIFY"); sol.thickness = 0.045; sol.offset = -1
sol.material_offset = 1
shell.data.materials.append(brown); shell.data.materials.append(shell_in)
film = bl.egg("bloom", (0, 0, 0), 1.012); s2 = film.modifiers.new("solid", "SOLIDIFY"); s2.thickness = 0.006; s2.offset = 1
bl.assign(film, bloom)
alb = bl.egg("white", (0, 0, 0), 0.9); bl.assign(alb, white)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.24, location=(0, 0, -0.05))
yk = bpy.context.object; bl.smooth(yk, 1); bl.assign(yk, yolk)

# quarter cut-away: a cutter box that slides in on "bloom" (removes the quadrant facing the camera)
cutter = bl.box("cutter", (0, 0, 0), (2.0, 2.0, 3.0), 0)
cutter.hide_render = True
cutter.location = (1.0 + 2.2, -1.0 - 2.2, 0.0); cutter.keyframe_insert("location", frame=F(BLOOM - 0.3))
cutter.location = (1.0, -1.0, 0.0); cutter.keyframe_insert("location", frame=F(BLOOM + 0.45))
for o in (shell, film, alb, yk):
    m = o.modifiers.new("cut", "BOOLEAN"); m.object = cutter; m.operation = "DIFFERENCE"

# bloom film: invisible -> glowing sheen on "coat" -> stays as a clear cyan film
for t, v in ((T0, 0.0), (COAT - 0.25, 0.0), (COAT + 0.2, 1.0), (BLOOM + 0.6, 0.75)):
    KEY.default_value = v; KEY.keyframe_insert("default_value", frame=F(t))

# camera: continuous push from the whole egg into the cut edge, slow orbit
focus = bl.box("focus", (0.25, -0.3, 0.1), (0.01, 0.01, 0.01), 0); focus.hide_render = True
cam = bl.camera((1.6, -4.0, 1.2), (0, 0, 0.0), lens=50, dof_obj=focus, fstop=1.4)
bl.key_cam(cam, 1, (0.95, -3.0, 0.75), (0, 0, 0.0))
bl.key_cam(cam, F(BLOOM - 0.2), (1.0, -2.55, 0.62), (0.05, 0, 0.0))
bl.key_cam(cam, N, (0.95, -2.0, 0.48), (0.12, -0.1, 0.02))

if os.environ.get("BL_TEST"):
    bl.still("shot_b", int(os.environ["BL_TEST"]))
else:
    bl.render_seq("shot_b", N)
