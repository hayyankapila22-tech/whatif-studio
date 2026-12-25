"""D30 — Why mouth cuts heal so fast. STYLE BIBLE build (same kit as D22-D29). HEALTH row: educational only.
Hook = 3 shots by 3.0 s: split screen, a cut on a glossy tongue closing (left) vs a cut on the back of a hand (right) (0-0.95 s)
-> tongue close-up, the cut zips shut (0.95-1.5 s) -> hand close-up, the cut is still there (1.5-2.2 s). Twist: red strike on
"clean" + germs drifting in the mouth. Inside: macro tissue slabs — wet mouth lining under a spit film with many vessels vs dry
skin with a crusty scab and few vessels; new cells slide in from both edges and close the gap (signature); glowing protein
specks drift down, cells pulse and divide; vessels light up; healed tongue + day counter; smooth mouth vs pale scar on skin.
Ending: CHEEK / TONGUE tags -> fake Instagram comment sheet (bible ending, no loop). Mascot "Bolt" (small, right corner).
Captions = BibleCaptions. Voice: free Chatterbox "Liam" (owner 2026-12-20). Disclaimer pill from the twist on + on the sheet.
Sources (checked 2026-12-26): Waasdorp et al. 2021 (PMC8394648); RealClearScience 2022; inkl/MyLifeXP; Discover 2018.
"""
import math, sys, os, json, subprocess, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#EF4444"; GREEN = "#22C55E"; PINK = "#FF4FA3"; BLUE = "#3B9BFF"; CYAN = "#38BDF8"; ORANGE = "#FB923C"; YEL = "#FACC15"
BG = "#05070F"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map + cut times: same as shot.py
B0 = 0.95; C0 = wt(1, 3) - 0.08; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = p0(5) - 0.06
H0 = p0(6) - 0.08; I0 = p0(7) - 0.06; J0 = p0(8) - 0.08; K0 = p0(9) - 0.06; L0 = p0(10) - 0.08; M0 = p0(11) - 0.06
N0 = p0(12) - 0.08; O0 = p0(13) - 0.06; P0 = p0(14) - 0.08
FASTW = kw(1); CLEANW = kw(2); SPITW = kw(3); BLOODW = kw(3, 1); DRYW = wt(4, 5); SCABW = kw(5); WETW = kw(6); GAPW = kw(7)
SLIDEW = wt(7, 3); PROTW = kw(8); GROWW = kw(9); PACKW = wt(10, 4); VESW = kw(11); DAYSW = kw(12); SCARW = kw(13)
CHEEKW = wt(14, 0); TONGW = wt(14, 2); BITEW = kw(14)
CTA0 = p0(15) + 0.05
CUTS = (0.0, B0, C0, D0, E0, F0, G0, H0, I0, J0, K0, L0, M0, N0, O0, P0)

# ---------------- Blender frames ----------------
SHOT = f"{D}/shot"
TRACK = {int(k): v for k, v in json.load(open(f"{SHOT}/track.json")).items()}
_CACHE = {}


def _avail(pre=""):
    n = len(pre)
    return sorted(int(f[n:n + 4]) for f in os.listdir(SHOT) if f.startswith(pre) and f[n:n + 4].isdigit() and f.endswith(".png"))
_AVAIL = _avail(); _AVAIL_H = _avail("h_")


def shot_img(t, pre=""):
    av = _AVAIL_H if pre else _AVAIL
    i = int(round(t * FPS))
    if not av: return None
    seg0 = max([c for c in CUTS if c <= t + 1e-6], default=0.0); seg1 = min([c for c in CUTS if c > t + 1e-6], default=DUR + 1)
    k = bisect.bisect_left(av, i)
    cands = [av[j] for j in range(max(0, k - 4), min(len(av), k + 4)) if seg0 - 0.02 <= av[j] / FPS < seg1]
    if not cands: cands = [av[j] for j in (k - 1, k) if 0 <= j < len(av)]
    i = min(cands, key=lambda a: abs(a - i))
    key = (pre, i)
    if key not in _CACHE:
        if len(_CACHE) > 6: _CACHE.pop(next(iter(_CACHE)))
        _CACHE[key] = skia.Image.open(f"{SHOT}/{pre}{i:04d}.png")
    return _CACHE[key]


def seg(t):
    return max(k for k, c in enumerate(CUTS) if c <= t + 1e-6)


ZOOM = {15: (0.16, 330, 1050), 0: (0.04, 540, 960), 1: (0.08, 540, 960), 2: (0.06, 540, 960), 3: (0.05, 540, 960), 4: (0.14, 540, 900), 5: (0.07, 540, 960),
        6: (0.07, 540, 960), 7: (0.1, 540, 960), 8: (0.12, 540, 1000), 9: (0.12, 540, 900), 10: (0.14, 540, 1000), 11: (0.04, 540, 960),
        12: (0.06, 540, 960), 13: (0.05, 540, 960), 14: (0.03, 540, 960)}
SHIFT = {k: 0.0 for k in range(16)}


ZBASE = {11: 0.3}
PUNCH = sorted(set([p["t0"] for p in P] + [w["t0"] for p in P for w in p["words"] if w["kw"]]))
PUNCH = [x for x in PUNCH if all(abs(x - cu) > 0.35 for cu in CUTS) and x < CTA0]


def punch(t):
    k = bisect.bisect_right(PUNCH, t) - 1
    if k < 0: return 1.0
    u = (t - PUNCH[k]) / 0.3
    return 1.0 + 0.035 * max(0.0, 1 - u) ** 2 if u < 1 else 1.0


def zoom(t):
    s_ = seg(t); z, cx, cy = ZOOM.get(s_, (0.0, 540, 960)); c0 = CUTS[s_]; c1 = CUTS[s_ + 1] if s_ + 1 < len(CUTS) else DUR
    if s_ == 11: cx, cy = 600, 1080
    return (1.0 + ZBASE.get(s_, 0.0) + z * eio(prog(t, c0, c1 - c0))) * punch(t), cx, cy


def shift(t):
    s_ = seg(t); base = SHIFT.get(s_, 0.0)
    if s_ == 15: return base - 330 * eio(prog(t, CTA0 - 0.05, 0.45))
    return base


def tr(name, t):
    i = max(0, min(max(TRACK), int(round(t * FPS))))
    x, y = TRACK[i][name][0], TRACK[i][name][1]; s_, cx, cy = zoom(t)
    return cx + (x - cx) * s_, cy + (y - cy) * s_ + shift(t)


SAMP = skia.SamplingOptions(skia.CubicResampler.Mitchell())


def draw_img(c, img, t, dst=None, src=None):
    s_, cx, cy = zoom(t)
    if src is None: src = skia.Rect.MakeWH(img.width(), img.height())
    if dst is None: dst = skia.Rect.MakeXYWH(cx - cx * s_, cy - cy * s_ + shift(t), W * s_, H * s_)
    c.drawImageRect(img, src, dst, SAMP, skia.Paint())


REPRISE = (int(round((P0 + 0.3) * FPS)), int(round((G0 - 0.05) * FPS)))


def draw_reprise(c, t):
    """ending: the opening split again, mouth cut healed (left) vs hand cut scabbed (right)"""
    z_ = 1 + 0.05 * eio(prog(t, CTA0, DUR - CTA0))
    for k, fi in enumerate(REPRISE):
        s_ = (0.8 if k == 0 else 0.62) * z_
        i = min(_AVAIL, key=lambda a: abs(a - fi)); img = skia.Image.open(f"{SHOT}/{i:04d}.png")
        c.save(); c.clipRect(skia.Rect.MakeXYWH(540 * k, 0, 540, H))
        cx = 540 * k + 270; ox, oy = TRACK[i]["tcut" if k == 0 else "hcut"][:2]
        dst = skia.Rect.MakeXYWH(cx - ox * s_, 680 - oy * s_, 1080 * s_, 1920 * s_)
        c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), dst, SAMP, skia.Paint()); c.restore()
    c.drawRect(skia.Rect.MakeXYWH(538, 0, 4, H), paint("#FFFFFF", 0.9))


def draw_shot(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(BG))
    if t >= CTA0 + 0.25:
        draw_reprise(c, t); return
    if t < B0:                                   # split screen: mouth (left) | hand (right), centre crops
        s_ = (1.0 + 0.12 * eio(prog(t, 0, B0))) * (1 + 0.03 * math.sin(t * 9))
        for k, pre in enumerate(("", "h_")):
            img = shot_img(t, pre)
            if img is None: continue
            iw, ih = img.width(), img.height()
            c.save(); c.clipRect(skia.Rect.MakeXYWH(540 * k, 0, 540, H))
            cx = 540 * k + 270
            dst = skia.Rect.MakeXYWH(cx - 540 * s_, 960 - 960 * s_, 1080 * s_, 1920 * s_)
            c.drawImageRect(img, skia.Rect.MakeWH(iw, ih), dst, SAMP, skia.Paint()); c.restore()
        c.drawRect(skia.Rect.MakeXYWH(537, 0, 6, H), paint("#000000", 0.5, blur=8))
        c.drawRect(skia.Rect.MakeXYWH(538, 0, 4, H), paint("#FFFFFF", 0.9))
        return
    img = shot_img(t)
    if img is None: return
    if M0 <= t < N0 or L0 <= t < M0:
        k_ = 1.25 if t >= M0 else 1.1; o_ = -0.15 if t >= M0 else -0.04
        cm = [k_, 0, 0, 0, o_, 0, k_ * 0.92, 0, 0, o_ - 0.04, 0, 0, k_ * 0.92, 0, o_ - 0.04, 0, 0, 0, 1, 0]
        p_ = skia.Paint(); p_.setColorFilter(skia.ColorFilters.Matrix(cm))
        s_, cx, cy = zoom(t)
        c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeXYWH(cx - cx * s_, cy - cy * s_ + shift(t), W * s_, H * s_), SAMP, p_)
    else:
        draw_img(c, img, t)
    sh = shift(t)
    if sh > 0: c.drawRect(skia.Rect.MakeWH(W, sh + 2), paint(BG))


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


def sparkle(c, x, y, r, a, colr="#FFFFFF"):
    if a <= 0: return
    c.save(); c.translate(x, y)
    p = skia.Path(); p.moveTo(0, -r); p.lineTo(r * 0.18, -r * 0.18); p.lineTo(r, 0); p.lineTo(r * 0.18, r * 0.18); p.lineTo(0, r)
    p.lineTo(-r * 0.18, r * 0.18); p.lineTo(-r, 0); p.lineTo(-r * 0.18, -r * 0.18); p.close()
    c.drawPath(p, paint(colr, 0.5 * a, blur=10)); c.drawPath(p, paint(colr, a)); c.restore()


def check(c, x, y, a, r=46, colr=GREEN):
    if a <= 0: return
    c.drawCircle(x, y, r, paint(colr, 0.35 * a, blur=18)); c.drawCircle(x, y, r, paint(colr, a))
    c.drawLine(x - r * 0.42, y + 2, x - r * 0.1, y + r * 0.32, paint("#FFFFFF", a, stroke=r * 0.2))
    c.drawLine(x - r * 0.1, y + r * 0.32, x + r * 0.45, y - r * 0.3, paint("#FFFFFF", a, stroke=r * 0.2))


def day_counter(c, t, t0, y=1400):
    """a pill timer: a ring fills while the label reads 'A FEW DAYS' (no hard day count)"""
    u = eout(prog(t, t0, 0.3))
    if u <= 0: return
    f = skia.Font(TF_BLACK, 56); txt = "A FEW DAYS"; w = f.measureText(txt)
    x0 = 540 - (w + 120) / 2
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y - 62, w + 150, 110), 30, 30)
    c.save(); c.translate(0, 30 * (1 - u))
    c.drawRRect(rr, paint(PINK, 0.3 * u, blur=24)); c.drawRRect(rr, paint("#111114", 0.92 * u)); c.drawRRect(rr, paint(PINK, u, stroke=4))
    cx, cy = x0 + 58, y - 7; fill = eio(prog(t, t0 + 0.2, 1.2))
    c.drawCircle(cx, cy, 30, paint("#FFFFFF", 0.25 * u, stroke=7))
    pth = skia.Path(); pth.addArc(skia.Rect.MakeXYWH(cx - 30, cy - 30, 60, 60), -90, 359.9 * fill)
    c.drawPath(pth, paint(PINK, u, stroke=7))
    c.drawString(txt, x0 + 110, y + 13, f, paint("#FFFFFF", u)); c.restore()


def lab(c, txt, px, py, lx, ly, a, size=52, pill=True):
    """sb_label kept out of the caption zone and inside the safe zone"""
    ly = max(540, min(1380, ly)); lx = max(150, min(930, lx))
    sb_label(c, txt, px, py, lx, ly, a, size=size, pill=pill)


def pillc(c, txt, x, y, a, size=48):
    sb_pill(c, txt, max(150, min(930, x)), max(540, min(1380, y)), a, size=size)


def scene_3d(c, t):
    if t < B0:                                                                       # hook A: split (no labels < 2.0 s, just tiny side names)
        mx_, my_ = tr("tcut", t); mx_ = 270 + (mx_ - 540) * 1.0
        hx_, hy_ = TRACK[int(round(t * FPS))]["h_hcut"][:2]; hx_ = 810 + (hx_ - 540)
        sparkle(c, mx_ + 20, my_ - 40, 26, ka(t, 0.45, B0, 0.1, 0.1) * (0.7 + 0.3 * math.sin(t * 14)))
        sb_pill(c, "mouth", 270, 1430, ka(t, 0.0, B0 + 0.05, 0.0, 0.05), size=44)
        sb_pill(c, "hand", 810, 1430, ka(t, 0.0, B0 + 0.05, 0.0, 0.05), size=44)
        return
    if t < C0:                                                                       # hook B: tongue cut zips shut
        x_, y_ = tr("tcut", t)
        for k in range(4):
            sparkle(c, x_ - 90 + k * 60, y_ - 30 - 25 * math.sin(k * 1.9), 22 + 6 * (k % 2), ka(t, FASTW + 0.1 + 0.06 * k, C0, 0.1, 0.05))
        return
    if t < D0:                                                                       # hook C: hand cut still open
        x_, y_ = tr("hcut", t)
        ring(c, x_, y_, t, C0 + 0.1, D0, RED_M, 110)
        return
    if t < E0:                                                                       # not a clean mouth: germs
        tx_, ty_ = tr("tongue", t)
        lab(c, "germs", tx_ + 240, ty_ - 220, tx_ + 160, ty_ - 420, ka(t, CLEANW + 0.15, E0, 0.12, 0.05), size=52, pill=True)
        return
    if t < F0:                                                                       # spit + blood
        fx_, fy_ = tr("mfilm", t); vx_, vy_ = tr("mves", t)
        for k in range(7):
            ph = (t - E0) * 1.1 + k * 0.143
            if ph < 0 or t > SPITW + 0.9: continue
            u = ph % 1.0; dx = 160 + (k * 131) % 760; dy = 520 + 520 * u * u
            r = 12 + (k % 3) * 5
            c.drawCircle(dx, dy, r, paint("#BFE9FF", 0.55 * (1 - u * 0.6))); c.drawCircle(dx - r * 0.35, dy - r * 0.35, r * 0.3, paint("#FFFFFF", 0.8 * (1 - u)))
        lab(c, "spit", fx_, fy_, fx_ + 60, fy_ - 230, ka(t, SPITW - 0.1, F0, 0.12, 0.05), size=56, pill=True)
        lab(c, "blood", vx_, vy_, vx_ + 40, vy_ + 230, ka(t, BLOODW - 0.1, F0, 0.12, 0.05), size=56, pill=True)
        return
    if t < G0:                                                                       # hand: the cut dries out
        x_, y_ = tr("hcut", t)
        tag(c, "DRIES OUT", 540, 1420, RED_M, ka(t, DRYW, G0, 0.08, 0.05), size=66)
        return
    if t < H0:                                                                       # skin slab: hard scab
        x_, y_ = tr("sgroove", t)
        lab(c, "scab", x_, y_ - 10, x_ + 120, y_ - 260, ka(t, SCABW - 0.2, H0, 0.12, 0.05), size=56, pill=True)
        tag(c, "HARD SCAB", 540, 1420, RED_M, ka(t, SCABW - 0.05, H0, 0.08, 0.05), size=66)
        return
    if t < I0:                                                                       # mouth slab: spit keeps it wet
        x_, y_ = tr("mfilm", t)
        lab(c, "spit", x_, y_, x_ + 40, y_ - 240, ka(t, H0 + 0.6, I0, 0.15, 0.05), size=52, pill=True)
        tag(c, "WET", 540, 1420, CYAN, ka(t, WETW - 0.05, I0, 0.08, 0.05), size=74)
        return
    if t < J0:                                                                       # cells slide across the gap
        x_, y_ = tr("cells", t)
        a = ka(t, SLIDEW - 0.25, GAPW + 0.3, 0.12, 0.12); u = prog(t, SLIDEW - 0.25, 1.0)
        arrow(c, x_ - 330 + 90 * u, y_ - 150, x_ - 130 + 60 * u, y_ - 70, PINK, a, w=9)
        arrow(c, x_ + 330 - 90 * u, y_ - 150, x_ + 130 - 60 * u, y_ - 70, PINK, a, w=9)
        lab(c, "new cells", x_ - 230, y_ - 160, x_ - 260, y_ - 400, ka(t, I0 + 0.15, J0, 0.12, 0.05), size=52, pill=True)
        tag(c, "GAP CLOSED", 540, 1420, GREEN, ka(t, GAPW + 0.35, J0, 0.08, 0.05), size=64)
        return
    if t < K0:                                                                       # proteins
        x_, y_ = tr("prot", t)
        lab(c, "proteins", x_, y_, x_ - 140, y_ - 250, ka(t, PROTW - 0.15, K0, 0.12, 0.05), size=54, pill=True)
        return
    if t < L0:                                                                       # grow
        x_, y_ = tr("cells", t)
        for k in range(14):
            t0_ = GROWW - 0.3 + 0.07 * k; u = prog(t, t0_, 0.45)
            if 0 < u < 1:
                px = x_ - 260 + (k * 137) % 520; py = y_ - 120 + (k * 89) % 360
                c.drawCircle(px, py, 40 + 80 * eout(u), paint(GREEN, 0.95 * (1 - u), stroke=7)); c.drawCircle(px, py, 36, paint(GREEN, 0.35 * (1 - u), blur=16))
                fp = skia.Font(TF_BLACK, 78); c.drawString("+", px - 17, py + 20 - 40 * u, fp, paint("#FFFFFF", 1 - u))
        tag(c, "GROW", 540, 1420, GREEN, ka(t, GROWW - 0.05, L0, 0.08, 0.05), size=78)
        return
    if t < N0:                                                                       # packed with blood vessels
        mx_, my_ = tr("mslab", t); sx_, sy_ = tr("sslab", t)
        if t < M0:
            pillc(c, "mouth", mx_ - 60, my_ + 60, ka(t, L0 + 0.1, M0, 0.12, 0.05), size=48)
            pillc(c, "skin", sx_ - 40, sy_ + 40, ka(t, L0 + 0.1, M0, 0.12, 0.05), size=48)
            tag(c, "PACKED", mx_, 1420, RED_M, ka(t, PACKW - 0.05, M0, 0.08, 0.05), size=66)
        else:
            vx_, vy_ = tr("mves", t)
            lab(c, "blood vessels", vx_, vy_, vx_ + 60, vy_ - 330, ka(t, VESW - 0.15, N0, 0.12, 0.05), size=54, pill=True)
        return
    if t < O0:                                                                       # heals in days
        x_, y_ = tr("tcut", t)
        ring(c, x_, y_, t, N0 + 0.15, O0, GREEN, 90)
        lab(c, "healed", x_, y_ - 90, x_ + 120, y_ - 300, ka(t, N0 + 0.25, O0, 0.12, 0.05), size=54)
        day_counter(c, t, N0 + 0.35)
        return
    if t < P0:                                                                       # rarely a scar
        mx_, my_ = tr("mslab", t); sx_, sy_ = tr("scar", t)
        sb_pill(c, "mouth: rarely scars", mx_, my_ + 220, ka(t, O0 + 0.1, P0, 0.12, 0.05), size=44)
        lab(c, "skin: scar", sx_, sy_, sx_ + 20, sy_ - 280, ka(t, SCARW - 0.1, P0, 0.12, 0.05), size=48, pill=True)
        return
    a1 = eout(prog(t, CHEEKW - 0.05, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25))
    a2 = eout(prog(t, TONGW - 0.05, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25))
    tx_, ty_ = tr("tongue", t)
    arrow(c, 250, 1180, 120, 1000, PINK, a1, w=9); tag(c, "CHEEK?", 270, 1290, PINK, a1, size=70)
    tag(c, "TONGUE?", tx_ + 160, ty_ + 230, BLUE, a2, size=70)


MASCOT = Mascot([(5.3, "present"), (DRYW, "point"), (SCABW, "wow"), (WETW, "point"), (GAPW, "thumbs"), (PROTW, "point"),
                 (VESW, "wow"), (DAYSW, "thumbs"), (CHEEKW, "point"), (BITEW + 0.3, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)


REPLIES = (("sam.k", "Cheek, every time", "#E1306C", 0.75), ("lena.eats", "Tongue! Always", "#22C55E", 1.3),
           ("dev_omar", "Both at once...", "#F59E0B", 1.85))


def debate_sheet(c, t, t0, question, y_top=940):
    """fake Instagram comment sheet with a live debate: pinned question, then 4 replies (both sides) popping in every
    ~0.55 s with ticking heart counts, so the last seconds keep moving (R3: the static sheet scored pace 5)."""
    u = eout(prog(t, t0, 0.4))
    if u <= 0: return
    y = lerp(H + 40, y_top, u)
    sheet = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, y, W, H + 60), 36, 36)
    c.drawRRect(sheet, paint("#000000", 0.5, blur=30)); c.drawRRect(sheet, paint("#262626"))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W / 2 - 40, y + 16, 80, 8), 4, 4), paint("#6B6B6B"))
    ft = skia.Font(TF_SEMI, 44); s_ = "Comments"; c.drawString(s_, W / 2 - ft.measureText(s_) / 2, y + 78, ft, paint("#FFFFFF"))
    c.drawLine(0, y + 108, W, y + 108, paint("#3A3A3A", 1, stroke=2))
    fu = skia.Font(TF_SEMI, 34); fx = skia.Font(TF_REG, 44); fb = skia.Font(TF_SEMI, 46); fn = skia.Font(TF_MED, 28)
    cy = y + 170
    c.drawCircle(84, cy, 32, paint(SB_BLUE)); c.drawString("?", 74, cy + 13, skia.Font(TF_BLACK, 38), paint("#FFFFFF"))
    c.drawString("howitworks · Pinned", 136, cy - 12, fu, paint("#A8A8A8")); c.drawString(question, 136, cy + 32, fx, paint("#FFFFFF"))
    tt = t - t0
    for k, (user, txt, colr, td) in enumerate(REPLIES):
        pa = eout(prog(tt, td, 0.25))
        if pa <= 0: continue
        py = y + 290 + k * 100 + 24 * (1 - pa)
        c.drawCircle(84, py, 30, paint(colr, pa)); c.drawString(user, 136, py - 12, fu, paint("#A8A8A8", pa))
        c.drawString(txt, 136, py + 34, fb, paint("#FFFFFF", pa))
        likes = int(3 + 9 * k + max(0.0, tt - td) * (7 - k) * 2.2)
        pop = 1 + 0.25 * math.sin(math.pi * clamp((tt - td - 0.3) / 0.25))
        hx, hy = 1000, py - 6
        c.save(); c.translate(hx, hy); c.scale(pop, pop)
        hp = skia.Path(); hp.moveTo(0, 14); hp.cubicTo(-26, -4, -10, -24, 0, -8); hp.cubicTo(10, -24, 26, -4, 0, 14)
        c.drawPath(hp, paint("#FF3B5C", pa)); c.restore()
        s2 = str(likes); c.drawString(s2, hx - fn.measureText(s2) / 2, hy + 48, fn, paint("#A8A8A8", pa))


def flash(c, t, t0, d=0.12, a=0.2):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", a * (1 - u)))


def caption_strike(c, t):
    """the twist: a red marker strike through the boxed "clean" while line 2a is on screen"""
    if not (CLEANW + 0.25 < t < p0(3) - 0.03): return
    for L in CAPS.layouts:
        ws = [o for o in L["words"] if p0(2) - 1e-6 <= o["w"]["t0"] < p0(3) - 0.05 and o["w"]["kw"]]
        if len(ws) >= 1 and abs(ws[0]["w"]["t0"] - CLEANW) < 1e-6:
            u = eout(prog(t, CLEANW + 0.25, 0.25)); x0, x1 = ws[0]["x"] - 14, ws[-1]["x"] + ws[-1]["ww"] + 14; y = ws[0]["y"] - 26
            c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))
            return


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    draw_shot(c, t)
    for cu in CUTS[1:]: flash(c, t, cu)
    vignette(c, False)
    ga = 0.97; gh = 560 if t < B0 else 700
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, gh), paint(shader=linear((0, 0), (0, gh), [col("#03070f", ga), col("#03070f", ga * 0.9), col("#03070f", 0)], [0, 0.62, 1])))
    scene_3d(c, t)
    if D0 <= t < CTA0 - 0.1:
        sb_pill(c, "Educational only, not medical advice.", 400, 1548, ka(t, D0, CTA0 - 0.1, 0.3, 0.2), size=32)
    if t >= CTA0 + 0.25:
        sb_pill(c, "mouth: healed", 270, 900, ka(t, CTA0 + 0.3, DUR + 1, 0.2, 0.1), size=40)
        sb_pill(c, "hand: still a scab", 810, 900, ka(t, CTA0 + 0.3, DUR + 1, 0.2, 0.1), size=40)
    if t >= CTA0:
        debate_sheet(c, t, CTA0, "Cheek or tongue?", y_top=960)
        sb_pill(c, "Educational only, not medical advice.", 540, 960, ka(t, CTA0 + 0.3, DUR + 1, 0.3, 0.1), size=28)
    if t < CTA0 + 0.1:
        c.save(); c.translate(540 + 330, 1920); c.scale(0.6, 0.6); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("whoosh", 0.0), ("pop", 0.3), ("tick", 0.55), ("whoosh", B0), ("ding", FASTW + 0.15), ("pop", FASTW + 0.3),
          ("whoosh", C0), ("tick", C0 + 0.15), ("whoosh", D0), ("paper", CLEANW + 0.25), ("hit", CLEANW + 0.15),
          ("whoosh", E0), ("pop", SPITW), ("ding", BLOODW), ("whoosh", F0), ("pop", 5.3), ("tick", DRYW), ("whoosh", G0),
          ("hit", SCABW), ("whoosh", H0), ("pop", WETW), ("whoosh", I0), ("riser", GAPW - 1.0), ("ding", GAPW + 0.3),
          ("whoosh", J0), ("tick", PROTW), ("whoosh", K0), ("pop", GROWW), ("pop", GROWW + 0.12), ("pop", GROWW + 0.24),
          ("whoosh", L0), ("tick", PACKW), ("whoosh", M0), ("ding", VESW), ("whoosh", N0), ("tick", DAYSW - 0.45),
          ("tick", DAYSW - 0.23), ("tick", DAYSW), ("ding", DAYSW + 0.3), ("whoosh", O0), ("pop", SCARW), ("whoosh", P0),
          ("pop", CHEEKW), ("pop", TONGW), ("whoosh", CTA0), ("tick", CTA0 + 0.7), ("tick", CTA0 + 0.9), ("pop", CTA0 + 1.3),
          ("ding", CTA0 + 1.55)]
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
