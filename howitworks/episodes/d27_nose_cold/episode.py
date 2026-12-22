"""D27 — Why your nose runs in the cold. STYLE BIBLE build (same kit as D22-D26).
Hook = 3 shots by 3.0 s: a porcelain head in a beanie + scarf in falling snow, a breath cloud puffing out of the nose and a
water drop hanging under it (0-1.15 s) -> the head splits open: exploded cut-away of the nose passage with leader labels
(1.15-2.2 s) -> macro on the nose tip + drop as the breath fogs out ("your own breath", 2.2-3.0 s). Twist: red strike on
"sick." + crossed-out germ. Inside: the glistening lining (OVERTIME), cold blue specks stream in and turn warm orange on the
way to the lungs, the nerve fires, water oozes out of the lining (EXTRA WATER), breath out: warm specks stream back onto the
cold nose tip and fog it. The ONE white UI scene: "fog on a cold window" vs the nose tip. Signature: the drop swells and
DRIPS. Ending: the scarf slides up over the nose, GENIUS / WEIRD -> fake Instagram comment sheet (bible ending, no loop).
Mascot "Bolt" (small, right corner) from ~5.3 s. Captions = BibleCaptions. Voice: free Chatterbox "Liam" (owner 2026-12-20).
Sources (checked 2026-12-23): NPR "Why Does Cold Weather Cause Runny Noses?" (2009); The Conversation "I've always wondered:
why your nose runs when it's cold"; Smithsonian "Ask Smithsonian: Why Does My Nose Run When It's Cold?"; Mental Floss.
"""
import math, sys, os, json, subprocess, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#EF4444"; GREEN = "#22C55E"; PINK = "#FF4FA3"; BLUE = "#3B9BFF"; CYAN = "#38BDF8"; ORANGE = "#FB923C"; YEL = "#FACC15"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: see shot.py
B0 = 1.15; C0 = 2.2; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.1; G0 = p0(5) - 0.06; H0 = p0(6) - 0.1
I0 = p0(7) - 0.06; J0 = p0(8) - 0.1; K0 = p0(9) - 0.06; L0 = p0(10) - 0.12; M0 = p0(12) - 0.12; N0 = p0(14) - 0.08
RUNW = 0.3; DRIP0 = wt(13, 1) - 0.1; BREATHW = kw(1); SICKW = kw(2); OVERW = kw(3); DRYW = kw(4); WARMW = kw(5); NERVEW = wt(6, 1); EXTRAW = kw(7); OUTW = kw(8)
TIPW = kw(9); DROPW = kw(10); WINW = kw(11); DRIPW = kw(13); SCARFW = p0(14); GENW = wt(15, 0); WEIRDW = kw(15)
CTA0 = p1(16) + 0.15
CUTS = (0.0, B0, C0, D0, E0, F0, G0, H0, I0, J0, K0, L0, M0, N0)

# ---------------- Blender frames ----------------
SHOT = f"{D}/shot"
TRACK = {int(k): v for k, v in json.load(open(f"{SHOT}/track.json")).items()}
_CACHE = {}


def _avail():
    return sorted(int(f[:4]) for f in os.listdir(SHOT) if f[:4].isdigit() and f.endswith(".png"))
_AVAIL = _avail()


def shot_img(t):
    i = int(round(t * FPS))
    if not _AVAIL: return None
    seg0 = max([c for c in CUTS if c <= t + 1e-6], default=0.0); seg1 = min([c for c in CUTS if c > t + 1e-6], default=DUR + 1)
    k = bisect.bisect_left(_AVAIL, i)
    cands = [_AVAIL[j] for j in range(max(0, k - 4), min(len(_AVAIL), k + 4)) if seg0 - 0.02 <= _AVAIL[j] / FPS < seg1]
    if not cands: cands = [_AVAIL[j] for j in (k - 1, k) if 0 <= j < len(_AVAIL)]
    i = min(cands, key=lambda a: abs(a - i))
    if i not in _CACHE:
        if len(_CACHE) > 4: _CACHE.pop(next(iter(_CACHE)))
        _CACHE[i] = skia.Image.open(f"{SHOT}/{i:04d}.png")
    return _CACHE[i]


def zoom(t):
    """2D push-in on top of the Blender move: (scale, centre x, centre y)"""
    if t < B0: return 1.0 + 0.05 * eio(prog(t, 0, B0)), 600, 950
    if C0 <= t < D0: return 1.0 + 0.04 * eio(prog(t, C0, D0 - C0)), 560, 1000
    if M0 <= t < N0: return 1.0 + 0.05 * eio(prog(t, M0, N0 - M0)), 540, 1050
    if t >= N0: return 1.0 + 0.04 * eio(prog(t, N0, DUR - N0)), 540, 900
    return 1.0, 540, 960


def shift(t):
    """ending: slide the shot up as the comment sheet rises so the scarfed face stays visible above it"""
    if t < B0: return 110.0
    if C0 <= t < D0: return 90.0
    if K0 <= t < L0: return 120.0
    if M0 <= t < N0: return 260.0
    return -260 * eio(prog(t, CTA0 - 0.05, 0.45)) if t >= N0 else 0.0


def tr(name, t):
    i = max(0, min(max(TRACK), int(round(t * FPS))))
    x, y = TRACK[i][name][0], TRACK[i][name][1]; s_, cx, cy = zoom(t)
    return cx + (x - cx) * s_, cy + (y - cy) * s_ + shift(t)


def draw_shot(c, t):
    img = shot_img(t)
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#06101F"))
    if img is None: return
    s_, cx, cy = zoom(t)
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeXYWH(cx - cx * s_, cy - cy * s_ + shift(t), W * s_, H * s_),
                    skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint())


def ka(t, t0, t1, fi=0.2, fo=0.15): return window(t, t0, t1, fi, fo)


def ring(c, x, y, t, t0, t1, colr="#FFFFFF", r=60):
    a = ka(t, t0, t1, 0.12, 0.12)
    if a <= 0: return
    x = max(80 + r, min(1000 - r, x))
    rr = r + 6 * math.sin(t * 8)
    c.drawCircle(x, y, rr, paint(colr, 0.9 * a, stroke=5))
    u = prog(t, t0, 0.5)
    if u < 1: c.drawCircle(x, y, rr + 60 * eout(u), paint(colr, 0.6 * (1 - u) * a, stroke=4))


def tag(c, txt, x, y, colr, a, size=64):
    """bold coloured tag (dark fill, coloured outline + glow)"""
    if a <= 0: return
    f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    x = max(70 + w / 2 + 28, min(1010 - w / 2 - 28, x))
    c.save(); c.translate(x, y); s = 0.85 + 0.15 * a; c.scale(s, s)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2 - 28, -size, w / 2 + 28, size * 0.4), 18, 18)
    c.drawRRect(r, paint(colr, 0.3 * a, blur=24)); c.drawRRect(r, paint("#111114", 0.9 * a)); c.drawRRect(r, paint(colr, a, stroke=4))
    c.drawString(txt, -w / 2, 0, f, paint(colr, a)); c.restore()


def arrow(c, x0, y0, x1, y1, colr, a, w=8, head=26):
    if a <= 0: return
    c.drawLine(x0, y0, x1, y1, paint(colr, a, stroke=w))
    ang = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        c.drawLine(x1, y1, x1 - head * math.cos(ang + s * 0.5), y1 - head * math.sin(ang + s * 0.5), paint(colr, a, stroke=w))


PUFF = [(0.0, 0.0, 1.0), (0.35, -0.5, 0.8), (0.6, 0.6, 0.9), (0.15, 0.9, 0.7), (0.8, -0.2, 1.1), (0.45, 0.3, 0.75), (1.0, -0.8, 0.85)]


def breath(c, t, t0, x, y, scale=1.0, warm=False, dirx=1.0, diry=0.55, dur=1.5):
    """a breath cloud puffing out of the nostril: soft blurred blobs growing, drifting forward-down and fading"""
    for k, (dl, sp, sz) in enumerate(PUFF):
        u = (t - t0 - dl * 0.25) / dur
        if not (0 < u < 1): continue
        d = 260 * scale * eout(u)
        cx = x + dirx * d + sp * 50 * scale * u; cy = y + diry * d + sp * 30 * scale * u - 30 * u * u * scale
        r = (24 + 90 * eout(u)) * sz * scale
        a = 0.55 * (1 - u) ** 1.4 * min(1.0, u * 8)
        colr = "#FFE4CC" if warm else "#EAF4FF"
        c.drawCircle(cx, cy, r, paint(colr, a, blur=r * 0.45))


def germ(c, x, y, a, t):
    """a cartoon cold germ (green, spiky) crossed out with a red X"""
    if a <= 0: return
    c.save(); c.translate(x, y); s = 0.8 + 0.2 * eout(a); c.scale(s, s); c.rotate(10 * math.sin(t * 2))
    for k in range(10):
        ang = 2 * math.pi * k / 10
        c.drawLine(70 * math.cos(ang), 70 * math.sin(ang), 108 * math.cos(ang), 108 * math.sin(ang), paint("#4ADE80", a, stroke=10))
        c.drawCircle(112 * math.cos(ang), 112 * math.sin(ang), 13, paint("#4ADE80", a))
    c.drawCircle(0, 0, 78, paint("#16A34A", a)); c.drawCircle(0, 0, 78, paint("#BBF7D0", a, stroke=5))
    for ex in (-26, 26): c.drawCircle(ex, -14, 10, paint("#052E16", a))
    c.drawArc(skia.Rect.MakeLTRB(-26, 4, 26, 40), 200, 140, False, paint("#052E16", a, stroke=7))
    c.restore()


def red_x(c, x, y, t, t0, r=130):
    for s in (-1, 1):
        u = eout(prog(t, t0 + (0.1 if s > 0 else 0.0), 0.18))
        if u > 0:
            c.drawLine(x - r, y - r * s, lerp(x - r, x + r, u), lerp(y - r * s, y + r * s, u), paint(RED_M, 0.95, stroke=16))


def scene_3d(c, t):
    draw_shot(c, t)
    nx, ny = tr("nostril", t)
    if t < B0:                                                                       # hook A: breath cloud + hanging drop
        breath(c, t, -0.7, nx + 30, ny - 10, 1.1, diry=0.3); breath(c, t, 0.45, nx + 30, ny - 10, 1.1, diry=0.3)
        dx_, dy_ = tr("drop", t)
        ring(c, dx_, dy_, t, RUNW - 0.05, B0 + 0.1, RED_M, 110)
        return
    if t < C0:                                                                       # hook B: the head opens (exploded)
        tx_, ty_ = tr("tip", t); cx_, cy_ = tr("cavity", t); lx_, ly_ = tr("lungs", t)
        pass  # (labels removed: no lesson signals before 2.0 s, review R2)
        pass  # (labels removed: no lesson signals before 2.0 s, review R2)
        pass  # (labels removed: no lesson signals before 2.0 s, review R2)
        return
    if t < D0:                                                                       # hook C: macro, your own breath
        breath(c, t, C0 - 0.25, nx + 30, ny - 10, 1.8, dur=1.3, diry=0.3)
        dx_, dy_ = tr("drop", t)
        sb_label(c, "your breath", nx + 170, ny + 160, nx + 260, ny + 330, ka(t, BREATHW - 0.15, D0, 0.15, 0.05), size=52, pill=True)
        return
    if t < E0:                                                                       # not sick: germ crossed out
        breath(c, t, D0 - 0.6, nx, ny, 0.9)
        germ(c, 800, 1480, ka(t, D0 + 0.02, E0, 0.12, 0.05), t)
        red_x(c, 800, 1480, t, SICKW + 0.12)
        return
    if t < F0:                                                                       # working overtime: wet lining
        lx_, ly_ = tr("lining", t)
        sb_label(c, "wet lining", lx_, ly_, lx_ - 60, ly_ + 230, ka(t, E0 + 0.25, F0, 0.15, 0.05), size=50, pill=True)
        tag(c, "OVERTIME", 540, 1500, ORANGE, ka(t, OVERW - 0.1, F0, 0.15, 0.05), size=70)
        return
    if t < G0:                                                                       # cold air is dry
        ix, iy = tr("inlet", t)
        tag(c, "COLD + DRY", 340, 1500, CYAN, ka(t, DRYW - 0.15, G0, 0.15, 0.05), size=66)
        return
    if t < H0:                                                                       # lungs need it warm + wet
        thx, thy = tr("throat", t); lx_, ly_ = tr("lungs", t)
        tag(c, "WARM + WET", thx + 250, thy + 80, ORANGE, ka(t, WARMW - 0.1, H0, 0.15, 0.05), size=66)
        sb_label(c, "lungs", lx_, ly_, lx_ + 130, ly_ - 20, ka(t, G0 + 0.3, H0, 0.15, 0.05), size=46, pill=True)
        return
    if t < I0:                                                                       # nerves fire
        nvx, nvy = tr("nerve", t)
        sb_label(c, "nerve", nvx, nvy, nvx + 80, nvy - 190, ka(t, NERVEW - 0.05, I0, 0.15, 0.05), size=54, pill=True)
        ring(c, nvx, nvy, t, NERVEW + 0.05, I0, YEL, 70)
        return
    if t < J0:                                                                       # extra water
        lx_, ly_ = tr("lining", t)
        tag(c, "EXTRA WATER", 540, 1500, CYAN, ka(t, EXTRAW - 0.1, J0, 0.15, 0.05), size=66)
        arrow(c, lx_ - 40, ly_ + 120, nx - 30, ny + 110, CYAN, ka(t, EXTRAW + 0.1, J0, 0.12, 0.05), w=7)
        return
    if t < K0:                                                                       # breathe out
        thx, thy = tr("throat", t)
        tag(c, "BREATHE OUT", 540, 1500, ORANGE, ka(t, OUTW - 0.15, K0, 0.15, 0.05), size=66)
        arrow(c, thx + 60, thy + 40, thx + 60, thy - 240, ORANGE, ka(t, J0 + 0.2, K0, 0.15, 0.05), w=8)
        return
    if t < L0:                                                                       # warm wet air hits the cold tip
        tx_, ty_ = tr("tip", t)
        breath(c, t, K0 - 0.2, nx + 20, ny - 10, 1.4, warm=True, dur=1.2, dirx=0.8, diry=-0.35); breath(c, t, K0 + 0.75, nx + 20, ny - 10, 1.4, warm=True, dur=1.2, dirx=0.8, diry=-0.35)
        sb_label(c, "cold nose tip", tx_, ty_, tx_ + 60, ty_ - 260, ka(t, TIPW - 0.1, L0, 0.15, 0.05), size=52, pill=True)
        ring(c, tx_, ty_, t, TIPW, L0, CYAN, 80)
        tag(c, "WARM + WET AIR", 700, 1420, ORANGE, ka(t, K0, L0, 0.1, 0.05), size=60)
        return
    if t < N0:                                                                       # the drip (signature)
        dx_, dy_ = tr("drop", t)
        sb_label(c, "breath + extra water", dx_ - 60, dy_, dx_ - 120, dy_ + 280, ka(t, M0 + 0.25, DRIP0, 0.15, 0.12), size=48, pill=True)
        tag(c, "DRIP!", 540, 1500, CYAN, ka(t, DRIP0 + 0.1, N0, 0.1, 0.05), size=84)
        return
    for txt, x_, tw, colr in (("GENIUS", 300, GENW, GREEN), ("WEIRD", 780, WEIRDW, PINK)):    # ending
        tag(c, txt, x_, 640, colr, eout(prog(t, tw - 0.05, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25)), size=74)
    sx_, sy_ = tr("scarf", t)
    sb_label(c, "scarf", sx_, sy_, sx_ + 120, sy_ + 180, ka(t, SCARFW + 0.5, CTA0 - 0.1, 0.2, 0.15), size=50, pill=True)


def window_panel(c, x0, y0, w, h, t, a):
    """a cold window pane fogging up: grey-blue glass, fog creeping in from the edges, droplets beading + one drip trail"""
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 18, 18)
    c.drawRRect(r, paint("#1E3A5F", a))
    c.save(); c.clipRRect(r, doAntiAlias=True)
    for k in range(9):                                                                 # night outside: lights
        c.drawCircle(x0 + 40 + (k * 53) % w, y0 + 60 + (k * 97) % (h - 80), 10 + k % 3 * 4, paint("#FDE68A", 0.35 * a, blur=8))
    fog = eout(prog(t, L0 + 0.1, 0.9))
    c.drawRect(skia.Rect.MakeXYWH(x0, y0, w, h), paint("#E5EEF7", 0.72 * fog * a))
    dr = eout(prog(t, DROPW - 0.1, 0.5))
    for k in range(34):
        px = x0 + 22 + (k * 71) % (w - 40); py = y0 + 24 + (k * 131) % (h - 40); rr = 8 + (k * 7) % 12
        c.drawCircle(px, py, rr * dr, paint("#9FB7CF", 0.9 * a)); c.drawCircle(px - rr * 0.3, py - rr * 0.3, rr * 0.35 * dr, paint("#FFFFFF", 0.9 * a))
    tr_ = eout(prog(t, WINW + 0.2, 0.9))
    if tr_ > 0:
        c.drawLine(x0 + w * 0.62, y0 + 70, x0 + w * 0.62, y0 + 70 + (h - 110) * tr_, paint("#1E3A5F", 0.85 * a, stroke=14))
        c.drawCircle(x0 + w * 0.62, y0 + 70 + (h - 110) * tr_, 12, paint("#9FB7CF", a))
    c.restore()
    c.drawRRect(r, paint("#CBD5E1", a, stroke=10))
    c.drawLine(x0 + w / 2, y0, x0 + w / 2, y0 + h, paint("#CBD5E1", a, stroke=8))


def nose_panel(c, x0, y0, w, h, t, a):
    """a nose tip in profile (porcelain on dark blue): warm breath puffs out, droplets bead on the tip"""
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 18, 18)
    c.drawRRect(r, paint("#0B1A33", a))
    c.save(); c.clipRRect(r, doAntiAlias=True)
    pth = skia.Path(); pth.moveTo(x0 - 10, y0 + 30); pth.cubicTo(x0 + 120, y0 + 60, x0 + 230, y0 + 230, x0 + 250, y0 + 300)
    pth.cubicTo(x0 + 262, y0 + 345, x0 + 230, y0 + 370, x0 + 190, y0 + 360); pth.cubicTo(x0 + 150, y0 + 352, x0 + 120, y0 + 380, x0 + 90, y0 + 400)
    pth.lineTo(x0 + 40, y0 + 470); pth.lineTo(x0 - 10, y0 + h + 10); pth.close()
    c.drawPath(pth, paint("#E8E4DF", a))
    breath(c, t, L0 + 0.0, x0 + 185, y0 + 372, 0.6, warm=True, dur=1.1); breath(c, t, L0 + 1.0, x0 + 185, y0 + 372, 0.6, warm=True, dur=1.1)
    dr = eout(prog(t, DROPW - 0.05, 0.5))
    c.drawPath(pth, paint("#9AA4B2", a, stroke=4))
    c.drawOval(skia.Rect.MakeXYWH(x0 + 150, y0 + 346, 44, 16), paint("#6B5B55", a))
    c.drawCircle(x0 + 236, y0 + 312, 60, paint("#60A5FA", 0.35 * a, blur=30))
    for k, (dx, dy, rr) in enumerate(((236, 300, 14), (248, 334, 11), (222, 266, 10), (205, 352, 12), (240, 356, 9), (210, 232, 8), (190, 206, 9))):
        c.drawCircle(x0 + dx, y0 + dy, rr * dr, paint("#9FB7CF", a)); c.drawCircle(x0 + dx - 2, y0 + dy - 2, rr * 0.4 * dr, paint("#FFFFFF", a))
    hd = eout(prog(t, WINW + 0.25, 0.6))
    c.drawCircle(x0 + 190, y0 + 380 + 18 * hd, 16 * hd, paint("#BFD7EE", a)); c.drawCircle(x0 + 185, y0 + 374 + 18 * hd, 5 * hd, paint("#FFFFFF", a))
    c.restore()


def white_card(c, t):
    """the one white UI scene: warm wet air + a cold surface = droplets. Left: a cold window fogging up. Right: the nose tip."""
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0E0E10"))
    z = 0.97 + 0.03 * eout(prog(t, L0, 0.25)) + 0.05 * eio(prog(t, L0 + 0.25, M0 - L0 - 0.25))
    c.save(); c.translate(540, 1080); c.scale(z, z); c.translate(-540, -1080)
    y0 = 560
    card = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(50, y0, W - 50, y0 + 960), 30, 30)
    c.drawRRect(card, paint("#000000", 0.5, blur=30)); c.drawRRect(card, paint("#FAFAFA"))
    ft = skia.Font(TF_SEMI, 58); fs = skia.Font(TF_MED, 44); fb = skia.Font(TF_BOLD, 52)
    c.drawString("Same trick, twice", 100, y0 + 100, ft, paint("#111111"))
    c.drawLine(100, y0 + 135, W - 100, y0 + 135, paint("#E2E2E2", 1, stroke=2))
    for k, (who, sub) in enumerate((("Cold window", "warm room air"), ("Cold nose tip", "warm breath"))):
        x0 = 100 + k * 460; a = 1.0
        c.drawString(who, x0, y0 + 210, fb, paint("#111111", a))
        c.drawString(sub, x0, y0 + 262, fs, paint("#52525B", a))
        (window_panel if k == 0 else nose_panel)(c, x0, y0 + 300, 400, 470, t, a)
    st = eout(prog(t, DROPW - 0.05, 0.25))
    if st > 0:
        txt_ = "= DROPLETS"; fS = skia.Font(TF_BLACK, 66); w_ = fS.measureText(txt_)
        c.save(); c.translate(540, y0 + 880); c.rotate(-4); s2 = 1.25 - 0.25 * st; c.scale(s2, s2)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w_ / 2 - 24, -66, w_ / 2 + 24, 24), 10, 10)
        c.drawRRect(rr, paint(BLUE, st, stroke=7)); c.drawString(txt_, -w_ / 2, 0, fS, paint(BLUE, st)); c.restore()
    c.restore()


MASCOT = Mascot([(5.3, "present"), (WARMW, "point"), (NERVEW, "wow"), (EXTRAW, "point"), (TIPW, "shield"),
                 (DRIPW, "wow"), (SCARFW + 0.3, "thumbs"), (WEIRDW, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)


def flash(c, t, t0, d=0.12, a=0.2):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", a * (1 - u)))


def caption_strike(c, t):
    """the twist: a red marker strike through the boxed "sick." while line 2a is on screen"""
    if not (SICKW + 0.22 < t < p0(3) - 0.03): return
    for L in CAPS.layouts:
        for o in L["words"]:
            if abs(o["w"]["t0"] - SICKW) < 1e-6:
                u = eout(prog(t, SICKW + 0.22, 0.2)); x0, x1 = o["x"] - 14, o["x"] + o["ww"] + 14; y = o["y"] - 26
                c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    if L0 <= t < M0: white_card(c, t)
    else: scene_3d(c, t)
    for cu in CUTS[1:]: flash(c, t, cu)
    flash(c, t, DRIP0 + 0.3, 0.15, 0.25)
    vignette(c, False)
    ga = 0.97
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 780), paint(shader=linear((0, 0), (0, 780), [col("#03070f", ga), col("#03070f", ga * 0.95), col("#03070f", 0)], [0, 0.66, 1])))
    if t >= CTA0:
        ig_comment_sheet(c, t, CTA0, "Scarf over your nose?", "Genius!", user="snow.day.sam", y_top=900)
    if t < CTA0 + 0.1:
        c.save(); c.translate(540 + 330, 1920); c.scale(0.6, 0.6); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("whoosh", 0.0), ("pop", 0.3), ("whoosh", B0), ("pop", B0 + 0.3), ("pop", B0 + 0.42), ("pop", B0 + 0.55),
          ("whoosh", C0), ("ding", BREATHW), ("whoosh", D0), ("paper", SICKW + 0.22), ("hit", SICKW + 0.12), ("whoosh", E0),
          ("ding", OVERW), ("pop", 5.3), ("whoosh", F0), ("tick", DRYW), ("whoosh", G0), ("ding", WARMW), ("whoosh", H0),
          ("pop", NERVEW), ("whoosh", I0), ("ding", EXTRAW), ("whoosh", J0), ("pop", OUTW), ("whoosh", K0), ("tick", TIPW),
          ("whoosh", L0), ("pop", DROPW), ("tick", WINW + 0.2), ("whoosh", M0), ("riser", DRIP0 - 1.0), ("hit", DRIP0 + 0.3),
          ("whoosh", N0), ("pop", GENW), ("pop", WEIRDW), ("whoosh", CTA0), ("tick", CTA0 + 0.7), ("tick", CTA0 + 0.9),
          ("pop", CTA0 + 1.3), ("ding", CTA0 + 1.55)]
    return sorted(ev, key=lambda e: e[1])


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
        tt = fi / FPS; near_cut = any(abs(tt - cu) < 1.5 / FPS for cu in CUTS + tuple(p['t0'] - 0.03 for p in P))
        pr.stdin.write(motion_blur_frame(frame, tt, n=1 if near_cut else int(os.environ.get("HIW_MB", "3"))).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.rename(tmp, out)
