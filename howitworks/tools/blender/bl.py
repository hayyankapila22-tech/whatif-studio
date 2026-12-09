"""Blender hero-shot helpers for HOW DOES IT WORK? (owner 2026-12-09: "hella outstanding quality").
Runs with the bpy module in /home/claude/bpyenv (installed by tools/setup.sh). No GPU here: Cycles on CPU only.
Measured 2026-12-09 on the 2-CPU cloud box: 1080x1920 Cycles 16 spp = 60 s/frame; 50 % size 8 spp + denoise = ~10 s/frame
(looks almost identical once upscaled + grained). Eevee needs a GPU (software GL: 56 s/frame, worse glass) -> not used.
So: Blender only for 1-2 HERO shots per video (4-6 s each, ~20-30 min render each). Everything else stays in engine.py.

A shot script (episodes/dNN/shot_x.py) does:
    import sys; sys.path.insert(0, "../../tools/blender"); import bl
    bl.reset(); ... build objects with bl.egg(), bl.mat_*(), bl.camera(), bl.studio() ...
    bl.render_seq("shot_x", n_frames)          # resumable PNG sequence -> shot_x/0000.png ...
Run it with: bash ../../tools/blender/render.sh shot_x.py   (background, log in shot_x.log, safe to re-run)
In episode.py: from engine import Seq;  SHOT = Seq(f"{D}/shot_x", t0=...)  then  SHOT.draw(c, t, ...).
Timing: shot scripts read timings.json (bl.timings()) so camera moves land on words, same as episode.py.
"""
import bpy, math, os, json, sys, time
from mathutils import Vector

FPS = 30


def timings(path="timings.json"):
    T = json.load(open(path)); return T


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = int(os.environ.get("BL_SPP", "10")); sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    sc.cycles.max_bounces = 6; sc.cycles.transmission_bounces = 6; sc.cycles.glossy_bounces = 3
    sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = int(os.environ.get("BL_PCT", "50"))
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Punchy"
    except Exception: pass
    w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.024, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    return sc


# ---------------- materials ----------------
def _principled(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes["Principled BSDF"]


def mat_basic(name, color, rough=0.5, metal=0.0, spec=0.5, sss=0.0, sss_radius=(1, 0.6, 0.4), coat=0.0, emit=None, emit_str=0.0):
    m, b = _principled(name)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs: b.inputs["Specular IOR Level"].default_value = spec
    if sss > 0:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_radius
        b.inputs["Subsurface Scale"].default_value = 0.05
    if coat > 0:
        b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.08
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = emit_str
    return m


def mat_glass(name="glass", tint=(0.85, 0.95, 1.0), rough=0.03):
    m, b = _principled(name)
    b.inputs["Base Color"].default_value = (*tint, 1); b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough; b.inputs["IOR"].default_value = 1.45
    return m


def mat_noise_bump(m, scale=60.0, strength=0.25, color_var=0.0, base=None):
    """adds a fine noise bump (eggshell / plastic texture) and optional colour speckle to a Principled material"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = scale; tex.inputs["Detail"].default_value = 8
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = strength; bump.inputs["Distance"].default_value = 0.02
    nt.links.new(tex.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    if color_var > 0 and base is not None:
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        tex2 = nt.nodes.new("ShaderNodeTexNoise"); tex2.inputs["Scale"].default_value = scale * 0.4
        mix.inputs["Factor"].default_value = color_var
        nt.links.new(tex2.outputs["Fac"], mix.inputs["Factor"])
        mix.inputs[6].default_value = (*base, 1); mix.inputs[7].default_value = tuple(min(1, c * 0.82) for c in base) + (1,)
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def assign(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o


# ---------------- objects ----------------
def smooth(o, levels=2):
    for p in o.data.polygons: p.use_smooth = True
    if levels:
        s = o.modifiers.new("subsurf", "SUBSURF"); s.levels = levels; s.render_levels = levels
    return o


def egg(name="egg", loc=(0, 0, 0), size=1.0, rot=(0, 0, 0)):
    """real egg profile (pointy top, round bottom), height ~ 1.15*size along Z, centred at loc"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=0.5 * size, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        z = v.co.z / (0.5 * size)                          # -1..1
        k = 1.0 - 0.14 * z                                 # narrower at the top
        v.co.x *= k; v.co.y *= k; v.co.z *= 1.18
    for p in o.data.polygons: p.use_smooth = True
    return o


def box(name, loc, dims, bevel=0.02, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        m = o.modifiers.new("bevel", "BEVEL"); m.width = bevel; m.segments = 3
    return o


def cylinder(name, loc, r, depth, rot=(0, 0, 0), verts=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; smooth(o, 0); return o


def cut_half(o, axis="Y", keep_neg=True, offset=0.0):
    """cut-away view: boolean-removes half of an object (cross-section)"""
    cut = box(o.name + "_cutter", (0, 0, 0), (10, 10, 10), 0)
    d = {"X": 0, "Y": 1, "Z": 2}[axis]
    loc = list(o.location); loc[d] += (5 + offset) * (1 if keep_neg else -1); cut.location = loc
    m = o.modifiers.new("cut", "BOOLEAN"); m.object = cut; m.operation = "DIFFERENCE"
    cut.hide_render = True; cut.hide_viewport = True
    return cut


# ---------------- camera + lights ----------------
def camera(loc, target, lens=50, dof_obj=None, fstop=2.8):
    bpy.ops.object.camera_add(location=loc); cam = bpy.context.object
    look_at(cam, target); cam.data.lens = lens; cam.data.sensor_width = 36
    if dof_obj is not None:
        cam.data.dof.use_dof = True; cam.data.dof.focus_object = dof_obj; cam.data.dof.aperture_fstop = fstop
    bpy.context.scene.camera = cam; return cam


def look_at(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def key_cam(cam, frame, loc, target, lens=None):
    cam.location = loc; look_at(cam, target)
    cam.keyframe_insert("location", frame=frame); cam.keyframe_insert("rotation_euler", frame=frame)
    if lens: cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=frame)


def area_light(loc, target, energy=600, size=2.0, color=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc); L = bpy.context.object
    L.data.energy = energy; L.data.size = size; L.data.color = color; look_at(L, target); return L


def studio(key=(3, -3, 4), energy=700, rim_color=(0.55, 0.75, 1.0), floor=True, floor_col=(0.03, 0.035, 0.045)):
    """dark premium studio: soft key, cool rim, faint fill, seamless dark floor"""
    area_light(key, (0, 0, 0), energy, 3.0)
    area_light((-3.5, 2.5, 2.5), (0, 0, 0.3), energy * 0.9, 1.2, rim_color)
    area_light((-2, -4, 0.5), (0, 0, 0), energy * 0.15, 4.0)
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -0.62)); f = bpy.context.object; f.name = "floor"
        assign(f, mat_basic("floor", floor_col, rough=0.35))


# ---------------- render ----------------
def render_seq(outdir, n_frames, start=1):
    """renders frames start..start+n_frames-1 to outdir/%04d.png (0-based names), skipping frames already done"""
    sc = bpy.context.scene; os.makedirs(outdir, exist_ok=True)
    sc.frame_start, sc.frame_end = start, start + n_frames - 1
    t0 = time.time(); done = 0
    for i in range(n_frames):
        f = os.path.join(outdir, f"{i:04d}.png")
        if os.path.exists(f) and os.path.getsize(f) > 0: continue
        sc.frame_set(start + i); sc.render.filepath = f
        bpy.ops.render.render(write_still=True); done += 1
        el = time.time() - t0
        print(f"[bl] frame {i + 1}/{n_frames}  {el / done:.1f} s/frame  eta {el / done * (n_frames - i - 1) / 60:.1f} min", flush=True)
    open(os.path.join(outdir, "DONE"), "w").write(str(n_frames))


def still(outdir, frame):
    """one test frame (for checking a shot before the full render)"""
    sc = bpy.context.scene; os.makedirs(outdir, exist_ok=True); sc.frame_set(frame)
    sc.render.filepath = os.path.join(outdir, f"test_{frame:04d}.png"); bpy.ops.render.render(write_still=True)
