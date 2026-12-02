"""TEST v5 — PAPER STYLE for real things: the real hand photo as a white-bordered paper sticker on crumpled paper,
fingers swaying in stop-motion (12 poses/s); simple things (bone, X, joint cross-section) are generated drawings.
TEST v4 — REAL PHOTO, ANIMATED: the fingers of the photo sway up and down (smooth warp), the middle one dips and pops.
TEST v2 — REAL PHOTO hook shot (Pixabay 1701952, photo_knuckles_1) + drawn inside view.
TEST — hook-first visual test (plan: Hook-First Shorts Plan, Visuals). Not for posting.
Lab engine hero + captions, docu accents (red marker, stamp, callout line, yellow series tab after 2 s).
Reuses the drawn finger / joint from hiw15_knuckles. Facts as in hiw15 (Harvard Health: gas bubble in the joint fluid)."""
import math, sys, os, json, subprocess, random, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *
_spec = importlib.util.spec_from_file_location("h15", os.path.join(HERE, "..", "hiw15_knuckles", "episode.py"))
h15 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(h15)

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
ORANGE = h15.ORANGE; FLUIDC = "#2A9ED6"; RED_M = "#E5332A"; HI = "#FFD92E"
def p0(i): return P[i]["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]
POP = kw(0, 0); BONES = kw(1); CLOSER = p0(2); FLUIDT = kw(3); L3 = p0(3)
TAB = 2.0
KX, KY = 470, 1000          # knuckle position in the hook shot


def bend(t):
    # already mid-bend on frame 1, full bend + pop on "popping", then a slow relax
    if t < POP:
        return lerp(24, 64, eio(clamp(t / POP)))
    return lerp(64, 30, eout(prog(t, POP, 1.4)))


from PIL import Image as _PI, ImageEnhance as _IE, ImageFilter as _IF
import numpy as _np
_PH = _PI.open(os.path.join(HERE, '..', '..', 'paper', 'library', 'photo_knuckles_1.png')).convert('RGB')
_PH = _IE.Contrast(_IE.Brightness(_IE.Color(_PH).enhance(0.85)).enhance(0.82)).enhance(1.18)
_PH = _PH.filter(_IF.UnsharpMask(radius=2, percent=60, threshold=2))
PHOTO = skia.Image.fromarray(_np.dstack([_np.asarray(_PH), _np.full(_PH.size[::-1], 255, _np.uint8)]).copy())
PKX, PKY = 465, 330          # the middle knuckle in photo pixels
from scipy.ndimage import map_coordinates as _mc
_PA = _np.asarray(_PH).astype(_np.float32) / 255.0
_GY, _GX = _np.mgrid[0:_PA.shape[0], 0:_PA.shape[1]].astype(_np.float32)
FING = [(290, 300, 0.0), (465, 290, 0.9), (630, 335, 1.8)]     # fingertip centres (photo px) + wave phase


def warp_field(t):
    dy = _np.zeros_like(_GX); sc = _np.zeros_like(_GX)
    for i, (fx, fy, ph) in enumerate(FING):
        amp = 13 * math.sin(2 * math.pi * 0.85 * t - ph)
        if i == 1:   # the middle finger presses down hard into the pop, then springs back
            amp += 30 * math.exp(-((t - (POP - 0.1)) / 0.18) ** 2) - 12 * math.exp(-((t - (POP + 0.18)) / 0.15) ** 2)
        wx = _np.exp(-((_GX - fx) / 78) ** 2)
        wy = _np.clip((560 - _GY) / 260, 0, 1) ** 1.3                    # full at the tip, zero at the base of the finger
        if i == 2: wy = wy * _np.clip((430 - _GY) / 60, 0, 1)            # don't drag the thumb that lies over this one
        dy += amp * wx * wy
    return dy


def warped_photo(t):
    dy = warp_field(t)
    out = _np.empty_like(_PA)
    for ch in range(3):
        out[..., ch] = _mc(_PA[..., ch], [_GY - dy, _GX], order=1, mode='nearest')
    if t >= POP - 0.05:   # warm flash on the middle knuckle as it pops
        k = math.exp(-max(0.0, t - POP) / 0.22)
        g = _np.exp(-(((_GX - PKX) / 90) ** 2 + ((_GY - PKY - 40) / 110) ** 2))[..., None]
        out = _np.clip(out + g * k * _np.array([0.55, 0.40, 0.18], _np.float32), 0, 1)
    a = (out * 255).astype(_np.uint8)
    return skia.Image.fromarray(_np.dstack([a, _np.full(a.shape[:2], 255, _np.uint8)]).copy())
SX, SY = 560, 760            # where that knuckle sits on screen


# ---------- v5: paper sticker of the real hand ----------
sys.path.insert(0, os.path.join(HERE, '..', '..', 'paper'))
import paperkit as PK
from scipy.ndimage import distance_transform_edt as _edt, gaussian_filter as _gf
_CUT = _np.asarray(_PI.open(os.path.join(HERE, '..', '..', 'paper', 'library', 'hand_fist_cut.png')).convert('RGBA')).astype(_np.float32) / 255
_CY, _CX = _np.mgrid[0:_CUT.shape[0], 0:_CUT.shape[1]].astype(_np.float32)
CF = [(172, 115, 0.0), (347, 105, 0.9), (512, 150, 1.8)]   # fingertips in cutout px + wave phase
CKX, CKY = 347, 150                                          # middle knuckle in cutout px
BORDER = 20; PAD = 40
BG_PAPER = PK.paper_bg(PK.PALETTE['blue'], 3)
_POSES = {}


def sticker_pose(tq):
    if tq in _POSES: return _POSES[tq]
    dy = _np.zeros_like(_CX)
    for i, (fx, fy, ph) in enumerate(CF):
        amp = 16 * math.sin(2 * math.pi * 0.85 * tq - ph)
        if i == 1: amp += 34 * math.exp(-((tq - (POP - 0.1)) / 0.18) ** 2) - 14 * math.exp(-((tq - (POP + 0.18)) / 0.15) ** 2)
        wx = _np.exp(-((_CX - fx) / 80) ** 2); wy = _np.clip((380 - _CY) / 280, 0, 1) ** 1.3
        if i == 2: wy = wy * _np.clip((245 - _CY) / 60, 0, 1)
        dy += amp * wx * wy
    src = _np.empty_like(_CUT)
    for ch in range(4): src[..., ch] = _mc(_CUT[..., ch], [_CY - dy, _CX], order=1, mode='constant', cval=0)
    src = _np.pad(src, ((PAD, PAD), (PAD, PAD), (0, 0)))
    a = src[..., 3]
    if tq >= POP - 0.05:
        k = math.exp(-max(0.0, tq - POP) / 0.22); yy, xx = _np.mgrid[0:a.shape[0], 0:a.shape[1]]
        g = _np.exp(-(((xx - CKX - PAD) / 90) ** 2 + ((yy - CKY - PAD - 30) / 110) ** 2))[..., None]
        src[..., :3] = _np.clip(src[..., :3] + g * k * _np.array([0.55, 0.40, 0.18], _np.float32), 0, 1)
    d = _edt(a < 0.5)                                         # white paper border around the cut
    bord = _np.clip(BORDER + 0.5 - d, 0, 1)
    out = _np.zeros_like(src)
    out[..., :3] = src[..., :3] * a[..., None] + _np.array([0.98, 0.97, 0.95]) * (1 - a[..., None])
    out[..., 3] = _np.maximum(a, bord)
    sh = _np.zeros_like(src); sh[..., 3] = _gf(out[..., 3], 10) * 0.45
    im = skia.Image.fromarray((_np.clip(out, 0, 1) * 255).astype(_np.uint8).copy())
    shi = skia.Image.fromarray((_np.clip(sh, 0, 1) * 255).astype(_np.uint8).copy())
    _POSES[tq] = (im, shi); return _POSES[tq]


SSX, SSY = 540, 1000      # where the middle knuckle sits on screen


def sticker_shot(c, t, zoom=1.0):
    tq = math.floor(t * 12) / 12                              # stop-motion: 12 poses a second
    r = random.Random(int(tq * 12))
    c.drawImage(BG_PAPER, 0, 0)
    im, sh = sticker_pose(tq)
    s = (1.25 + 0.04 * t) * zoom
    if t >= POP: s *= 1 + 0.05 * (1 - prog(t, POP, 0.35))
    c.save(); c.translate(SSX + r.uniform(-3, 3), SSY + r.uniform(-3, 3)); c.rotate(-3 + r.uniform(-0.8, 0.8)); c.scale(s, s)
    c.translate(-(CKX + PAD), -(CKY + PAD))
    c.drawImage(sh, 10, 18); c.drawImage(im, 0, 0, skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    c.restore()
    if t >= POP:
        h15.burst(c, SSX, SSY - 40, prog(t, POP, 0.5), HI, 12, 160, 340)
    h15.pop_word(c, 790, 640, "POP!", prog(t, POP, 0.9), HI, 130)


def photo_shot(c, t, zoom=1.0):
    return sticker_shot(c, t, zoom)


def _old_photo_shot(c, t, zoom=1.0):
    s = (1.6 + 0.06 * t) * zoom
    if t >= POP: s *= 1 + 0.05 * (1 - prog(t, POP, 0.35))          # punch-in on the pop
    dx = 6 * math.sin(t * 1.3); dy = 5 * math.cos(t * 1.1)          # slow handheld drift
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0b0a0a"))
    c.save(); c.translate(SX, SY); c.scale(s * 1.6, s * 1.6); c.translate(-PKX, -PKY)        # blurred fill behind the photo edges
    c.drawImage(PHOTO, 0, 0, skia.SamplingOptions(), skia.Paint(ImageFilter=skia.ImageFilters.Blur(18, 18), Alphaf=0.6))
    c.restore()
    c.save(); c.translate(SX + dx, SY + dy); c.rotate(-2 + 0.8 * t); c.scale(s, s); c.translate(-PKX, -PKY)
    c.drawImage(warped_photo(t) if t < CLOSER + 0.3 else PHOTO, 0, 0, skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    c.restore()
    # light pools: darken the edges, warm light on the knuckles
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(SX, SY + 120, 900, [col("#000000", 0.0), col("#000000", 0.55), col("#000000", 0.85)], [0, 0.6, 1])))
    if t >= POP:
        u = prog(t, POP, 0.6)
        c.drawCircle(SX, SY, 200, paint("#FFE9B0", 0.35 * (1 - u), blur=60))
        h15.burst(c, SX, SY, prog(t, POP, 0.5), HI, 12, 150, 330)
    h15.pop_word(c, 760, 560, "POP!", prog(t, POP, 0.9), HI, 120)


def hook_shot(c, t, zoom=1.0):
    photo_shot(c, t, zoom)


def _old_hook_shot(c, t, zoom=1.0):
    h15.bg_dark(c, t)
    z = (1.18 + 0.03 * t) * zoom
    c.save(); c.translate(KX, KY); c.scale(z, z); c.translate(-KX, -KY)
    h15.finger(c, KX, KY, 1.0, bend(t), glow=0.6 * (1 - prog(t, POP, 0.6)) if t >= POP else 0)
    h15.burst(c, KX, KY, prog(t, POP, 0.5), HI, 12, 120, 300)
    c.restore()
    h15.pop_word(c, 720, 760, "POP!", prog(t, POP, 0.9), HI, 120)


def marker_x(c, cx, cy, r, u):
    """hand-drawn red marker X (docu accent)"""
    for k, (a, b) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        uu = clamp(u * 2 - k)
        if uu <= 0: continue
        p = skia.Path(); x0, y0 = cx + a[0] * r, cy + a[1] * r; x1, y1 = cx + b[0] * r, cy + b[1] * r
        p.moveTo(x0, y0)
        for s in range(1, 9):
            v = s / 8 * uu; p.lineTo(lerp(x0, x1, v) + 5 * math.sin(s * 1.7), lerp(y0, y1, v) + 5 * math.cos(s * 2.3))
        c.drawPath(p, paint(RED_M, 0.95, stroke=26))


def stamp(c, txt, x, y, u, rot=-8, size=104):
    if u <= 0: return
    s = eback(clamp(u)); f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.35), paint(RED_M, 1, stroke=10))
    c.drawString(txt, -w / 2, 0, f, paint(RED_M))
    c.restore()


def scene_bones(c, t):
    hook_shot(c, t)
    a = clamp(prog(t, BONES - 0.25, 0.3)) * (1 - prog(t, CLOSER - 0.1, 0.25))
    if a <= 0: return
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#000000", 0.62 * a))
    s = eback(prog(t, BONES - 0.25, 0.35))
    h15.bone_icon(c, 540, 1000, 1.6 * s, a, crack=eout(prog(t, BONES - 0.05, 0.3)))
    marker_x(c, 540, 1000, 330, prog(t, BONES + 0.02, 0.35))
    stamp(c, "MYTH", 560, 1370, prog(t, BONES + 0.3, 0.25))


def scene_closer(c, t):
    # one continuous push from the outside of the finger into the joint
    u = eio(prog(t, CLOSER - 0.1, L3 - CLOSER + 0.1))
    hook_shot(c, t, zoom=lerp(1.0, 6.0, u))
    if u > 0.55:
        q = prog(u, 0.55, 0.45)
        c.saveLayerAlpha(None, int(255 * q)); scene_joint(c, t, intro=True); c.restore()


def scene_joint(c, t, intro=False):
    h15.bg_dark(c, t)
    z = lerp(1.7, 1.3, eio(prog(t, L3 - 0.4, 1.2))) if not intro else 1.7
    c.save(); c.translate(h15.JX, 1000); c.scale(z, z); c.translate(-h15.JX, -h15.JY)
    h15.joint(c, t, 40 + 6 * math.sin(t * 1.5), 0, 0, 1.0, dark=True)
    c.restore()
    if intro: return
    k = prog(t, FLUIDT - 0.1, 0.5)
    if k > 0:   # docu-style callout: dot on the fluid, thin line, label
        x0, y0, x1, y1 = 600, 735, 1000, 600
        c.drawCircle(x0, y0, 12 * min(1, k * 3), paint("#ffffff"))
        p = skia.Path(); p.moveTo(x0, y0); p.lineTo(lerp(x0, x1, min(1, k * 1.6)), lerp(y0, y1, min(1, k * 1.6)))
        c.drawPath(p, paint("#ffffff", 0.9, stroke=5))
        if k > 0.6:
            f = skia.Font(TF_BLACK, 52); s = "slippery fluid"; w = f.measureText(s); a = min(1, (k - 0.6) * 4)
            c.drawRect(skia.Rect.MakeLTRB(x1 - w - 28, y1 - 4, x1 + 12, y1 + 66), paint(HI, a))
            c.drawString(s, x1 - w - 10, y1 + 48, f, paint("#111111", a))


def series_tab(c, t):
    u = eout(prog(t, TAB, 0.3))
    if u <= 0: return
    f = skia.Font(TF_BLACK, 34); s = "HOW IT WORKS"; w = f.measureText(s)
    c.drawRect(skia.Rect.MakeLTRB(60, 1490, 60 + (w + 36) * u, 1546), paint(HI))
    if u > 0.6: c.drawString(s, 78, 1530, f, paint("#111111"))


def draw_world(c, t):
    if t < CLOSER - 0.1: scene_bones(c, t)
    elif t < L3 - 0.05: scene_closer(c, t)
    else: scene_joint(c, t)


KWCOL = {"popping": HI, "knuckle": ORANGE, "bones": RED_M, "closer": HI, "fluid": FLUIDC}
CAPS = Captions(P, KWCOL, set(), DUR)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    d = t - POP
    if 0 <= d < 0.3:
        amp = 10 * (1 - d / 0.3); sx += amp * math.sin(d * 97); sy += amp * math.cos(d * 83)
    c.save(); c.translate(sx, sy); draw_world(c, t); c.restore()
    vignette(c, False)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 600), paint(shader=linear((0, 0), (0, 600), [col("#000000", 0.45), col("#000000", 0)])))
    CAPS.draw(c, t, False)
    series_tab(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    return sorted([("hit", 0.0), ("whoosh", 0.05), ("pop", POP), ("hit", POP + 0.02), ("whoosh", BONES - 0.25), ("pop", BONES),
                   ("hit", BONES + 0.3), ("riser", CLOSER - 0.1), ("whoosh", L3 - 0.3), ("pop", FLUIDT)], key=lambda e: e[1])


if __name__ == "__main__":
    if sys.argv[1] == "still":
        from PIL import Image
        for ts in sys.argv[2:]:
            Image.fromarray(frame(float(ts))[..., :3]).save(f"{D}/still_{ts}.png")
        sys.exit()
    f0, f1, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    tmp = out.replace(".mp4", ".tmp.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        pr.stdin.write(frame(fi / FPS).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.rename(tmp, out)
