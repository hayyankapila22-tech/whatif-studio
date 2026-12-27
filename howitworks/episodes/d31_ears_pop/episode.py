"""D31 — Why your ears pop on a plane. STYLE BIBLE build (same kit as D22-D30). Body row: educational only.
Hook = 3 shots by 3.0 s: porcelain passenger by a plane window, clouds rushing past, pressure rings pulsing from the ear
(0-1.2 s) -> the big ear cut-away: canal, eardrum, air pocket, the thin tube down to the throat (1.2-2.4 s) -> close on the
two soft valves sealing the tube, glowing red: STUCK (2.4-3.1 s). Twist: red strike on "height" + a crossed-out altitude
arrow by the window. Inside: cyan air specks; cabin air floods the canal on the descent (pressure dial), MORE AIR vs LESS AIR,
the eardrum dents in (signature); travel down the tube to the throat; swallow -> the valves part (green), air rushes up the
tube, the eardrum snaps flat: POP. Ending: GUM? / YAWN? tags -> fake Instagram comment sheet (bible ending, no loop).
Mascot "Bolt" (small, right corner). Captions = BibleCaptions. Voice: free Chatterbox "Liam" (owner 2026-12-20).
Sources (checked 2026-12-27): Mayo Clinic "Airplane ear"; Time 2017 "Why do your ears pop on airplanes"; Popular Science
"Why do ears pop on planes". No studies on screen.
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
B0 = p0(1) - 0.05; C0 = wt(1, 4) - 0.08; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = p0(5) - 0.06
H0 = p0(6) - 0.08; I0 = p0(7) - 0.06; J0 = p0(8) - 0.08; K0 = p0(9) - 0.06; L0 = p0(10) - 0.08; M0 = p0(11) - 0.06
N0 = p0(12) - 0.08; O0 = p0(13) - 0.06; P0 = p0(14) - 0.08
TUBEW = wt(1, 3); STUCKW = kw(1); HEIGHTW = kw(2); PRESSW = kw(3); DRUMW = wt(3, 5); BEHINDW = wt(4, 0); AIRW = kw(5)
CLIMBW = wt(6, 3); LANDW = wt(6, 5); CHANGEW = kw(7); MATCHW = kw(8); PUSHW = kw(9); LINKW = wt(10, 3); THROATW = kw(11)
SWALW = wt(12, 0); YAWNW = wt(12, 2); OPENW = kw(12); RUSHW = wt(13, 1); POPW = kw(13)
GUMW = wt(14, 0); YAWNW2 = wt(14, 2); YOUW = kw(14)
CTA0 = p0(15) + 0.05
CUTS = (0.0, B0, C0, D0, E0, F0, G0, H0, I0, J0, K0, L0, M0, N0, O0, P0)

# ---------------- Blender frames ----------------
SHOT = f"{D}/shot"
TRACK = {int(k): v for k, v in json.load(open(f"{SHOT}/track.json")).items()}
_CACHE = {}


def _avail():
    return sorted(int(f[:4]) for f in os.listdir(SHOT) if f[:4].isdigit() and f.endswith(".png"))
_AVAIL = _avail()


def shot_img(t):
    av = _AVAIL
    i = int(round(t * FPS))
    if not av: return None
    seg0 = max([c for c in CUTS if c <= t + 1e-6], default=0.0); seg1 = min([c for c in CUTS if c > t + 1e-6], default=DUR + 1)
    k = bisect.bisect_left(av, i)
    cands = [av[j] for j in range(max(0, k - 4), min(len(av), k + 4)) if seg0 - 0.02 <= av[j] / FPS < seg1]
    if not cands: cands = [av[j] for j in (k - 1, k) if 0 <= j < len(av)]
    i = min(cands, key=lambda a: abs(a - i))
    if i not in _CACHE:
        if len(_CACHE) > 6: _CACHE.pop(next(iter(_CACHE)))
        _CACHE[i] = skia.Image.open(f"{SHOT}/{i:04d}.png")
    return _CACHE[i]


def seg(t):
    return max(k for k, c in enumerate(CUTS) if c <= t + 1e-6)


# per-segment 2D push-in (amount, centre x, centre y)
ZOOM = {0: (0.08, 420, 1000), 1: (0.06, 540, 960), 2: (0.08, 540, 960), 3: (0.07, 700, 900), 4: (0.08, 540, 960), 5: (0.05, 540, 960),
        6: (0.06, 540, 960), 7: (0.07, 700, 900), 8: (0.06, 540, 960), 9: (0.05, 540, 960), 10: (0.12, 540, 960), 11: (0.06, 540, 960),
        12: (0.06, 540, 960), 13: (0.08, 540, 960), 14: (0.05, 540, 900), 15: (0.05, 540, 900)}
PUNCH = sorted(set([p["t0"] for p in P] + [w["t0"] for p in P for w in p["words"] if w["kw"]]))
PUNCH = [x for x in PUNCH if all(abs(x - cu) > 0.35 for cu in CUTS) and x < CTA0]


def punch(t):
    k = bisect.bisect_right(PUNCH, t) - 1
    if k < 0: return 1.0
    u = (t - PUNCH[k]) / 0.3
    return 1.0 + 0.035 * max(0.0, 1 - u) ** 2 if u < 1 else 1.0


def shake(t):
    """a short camera shake on the POP"""
    if O0 <= t < P0 and t > POPW - 0.02:
        u = t - POPW; a = 14 * math.exp(-u * 9)
        return a * math.sin(u * 70), a * math.cos(u * 53)
    return 0.0, 0.0


def zoom(t):
    s_ = seg(t); z, cx, cy = ZOOM.get(s_, (0.0, 540, 960)); c0 = CUTS[s_]; c1 = CUTS[s_ + 1] if s_ + 1 < len(CUTS) else DUR
    s = (1.0 + z * eio(prog(t, c0, c1 - c0))) * punch(t)
    if s_ == 14:                                   # the POP: push in on the eardrum as it snaps flat
        i = max(0, min(max(TRACK), int(round(t * FPS)))); cx, cy = TRACK[i]["drum"][0], TRACK[i]["drum"][1]
        cx = max(300, min(780, cx)); cy = max(700, min(1300, cy))
        s *= 1.0 + 0.35 * eout(prog(t, POPW - 0.45, 0.4)) - 0.12 * eio(prog(t, POPW + 0.5, 0.6))
    return s, cx, cy


def tr(name, t):
    i = max(0, min(max(TRACK), int(round(t * FPS))))
    x, y = TRACK[i][name][0], TRACK[i][name][1]; s_, cx, cy = zoom(t); dx, dy = shake(t)
    return cx + (x - cx) * s_ + dx, cy + (y - cy) * s_ + dy


SAMP = skia.SamplingOptions(skia.CubicResampler.Mitchell())


def draw_shot(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(BG))
    if B0 <= t < B0 + 0.28:                       # push through the ear lens: the cut-away opens out of the lens circle
        a_img = skia.Image.open(f"{SHOT}/{min(_AVAIL, key=lambda a: abs(a - int(B0 * FPS) + 1)):04d}.png")
        c.drawImageRect(a_img, skia.Rect.MakeWH(a_img.width(), a_img.height()), skia.Rect.MakeWH(W, H), SAMP, skia.Paint())
        u = eio(prog(t, B0, 0.26)); R = lerp(235, 1250, u)
        img = shot_img(t)
        c.save(); pth = skia.Path(); pth.addCircle(590, 890, R); c.clipPath(pth, doAntiAlias=True)
        s_ = lerp(0.45, 1.0, u); dst = skia.Rect.MakeXYWH(590 - 590 * s_, 890 - 890 * s_, W * s_, H * s_)
        c.drawRect(skia.Rect.MakeWH(W, H), paint(BG)); c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), dst, SAMP, skia.Paint())
        c.restore(); c.drawCircle(590, 890, R, paint("#FFFFFF", 1 - u, stroke=8))
        return
    img = shot_img(t)
    if img is None: return
    s_, cx, cy = zoom(t); dx, dy = shake(t)
    dst = skia.Rect.MakeXYWH(cx - cx * s_ + dx, cy - cy * s_ + dy, W * s_, H * s_)
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), dst, SAMP, skia.Paint())


def ka(t, t0, t1, fi=0.2, fo=0.15): return window(t, t0, t1, fi, fo)


def ring(c, x, y, t, t0, t1, colr="#FFFFFF", r=60):
    a = ka(t, t0, t1, 0.12, 0.12)
    if a <= 0: return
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


def red_x(c, x, y, r, t, t0, a=1.0):
    u1 = eout(prog(t, t0, 0.15)); u2 = eout(prog(t, t0 + 0.12, 0.15))
    if u1 <= 0 or a <= 0: return
    c.drawLine(x - r, y - r, lerp(x - r, x + r, u1), lerp(y - r, y + r, u1), paint(RED_M, 0.4 * a, stroke=40, blur=14))
    c.drawLine(x - r, y - r, lerp(x - r, x + r, u1), lerp(y - r, y + r, u1), paint(RED_M, a, stroke=24))
    if u2 > 0:
        c.drawLine(x + r, y - r, lerp(x + r, x - r, u2), lerp(y - r, y + r, u2), paint(RED_M, 0.4 * a, stroke=40, blur=14))
        c.drawLine(x + r, y - r, lerp(x + r, x - r, u2), lerp(y - r, y + r, u2), paint(RED_M, a, stroke=24))


def lab(c, txt, px, py, lx, ly, a, size=52, pill=True):
    """sb_label kept out of the caption zone and inside the safe zone"""
    ly = max(560, min(1380, ly)); lx = max(150, min(930, lx))
    sb_label(c, txt, px, py, lx, ly, a, size=size, pill=pill)


def pillc(c, txt, x, y, a, size=48):
    sb_pill(c, txt, max(170, min(910, x)), max(560, min(1380, y)), a, size=size)


def pressure_rings(c, x, y, t, colr=CYAN, n=3, speed=1.6, rmax=170, a=1.0):
    for k in range(n):
        u = ((t * speed) + k / n) % 1.0
        c.drawCircle(x, y, 30 + rmax * u, paint(colr, a * 0.7 * (1 - u), stroke=5))


def glow_path(c, pts, t, t0, colr=PINK, a=1.0):
    """a soft glowing trace along tracked points, drawn on from the first point"""
    u = eout(prog(t, t0, 0.5))
    if u <= 0 or a <= 0: return
    n = max(2, int(round(len(pts) * u + 0.5)))
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:n]: p.lineTo(*q)
    c.drawPath(p, paint(colr, 0.45 * a, stroke=34, blur=18)); c.drawPath(p, paint(colr, 0.9 * a, stroke=6))


def dial(c, t, t0, x=540, y=1180, r=115):
    """cabin pressure dial: the needle swings fast from LOW to HIGH"""
    a = ka(t, t0, J0 + 0.05, 0.2, 0.1)
    if a <= 0: return
    c.save(); c.translate(x, y)
    c.drawCircle(0, 0, r + 14, paint("#000000", 0.5 * a, blur=20)); c.drawCircle(0, 0, r, paint("#111114", 0.92 * a))
    c.drawCircle(0, 0, r, paint("#FFFFFF", 0.8 * a, stroke=4))
    for k in range(11):
        ang = math.radians(-210 + 24 * k); r0 = r - 26 if k % 5 else r - 40
        c.drawLine(r0 * math.cos(ang), r0 * math.sin(ang), (r - 10) * math.cos(ang), (r - 10) * math.sin(ang),
                   paint(RED_M if k >= 8 else "#FFFFFF", a, stroke=5))
    u = eout(prog(t, CHANGEW - 0.3, 0.9)); wob = 0.06 * math.sin(t * 30) * (1 - prog(t, CHANGEW + 0.6, 0.6))
    ang = math.radians(-200 + 225 * u) + wob
    c.drawLine(0, 0, (r - 30) * math.cos(ang), (r - 30) * math.sin(ang), paint(RED_M, a, stroke=9)); c.drawCircle(0, 0, 14, paint("#FFFFFF", a))
    f = skia.Font(TF_BLACK, 34); s_ = "CABIN AIR"; c.drawString(s_, -f.measureText(s_) / 2, r + 62, f, paint("#FFFFFF", a))
    c.restore()


LENS_FR = list(range(418, 472))


def ear_lens(c, t, ex, ey):
    """frame-0 hook: a round x-ray lens over the passenger's ear showing the eardrum dented in (pulsing), with a leader"""
    k = int(t * FPS * 0.9) % (2 * len(LENS_FR) - 2); k = k if k < len(LENS_FR) else 2 * len(LENS_FR) - 2 - k
    fi = min(_AVAIL, key=lambda a: abs(a - LENS_FR[k])); img = skia.Image.open(f"{SHOT}/{fi:04d}.png")
    dx, dy = TRACK[fi]["drum"][:2]; sx = img.width() / W
    R = 235 * (1 + 0.025 * math.sin(t * 9)); lx, ly = 590, 890; zs = 0.62
    c.drawLine(ex + 30, ey - 30, lx - R * 0.75, ly + R * 0.62, paint("#FFFFFF", 0.9, stroke=5))
    c.drawCircle(ex, ey, 42, paint("#FFFFFF", 0.95, stroke=5))
    c.drawCircle(lx, ly, R + 16, paint("#000000", 0.55, blur=26))
    c.save(); pth = skia.Path(); pth.addCircle(lx, ly, R); c.clipPath(pth, doAntiAlias=True)
    src = skia.Rect.MakeXYWH((dx - R / zs) * sx, (dy - R / zs) * sx, 2 * R / zs * sx, 2 * R / zs * sx)
    c.drawImageRect(img, src, skia.Rect.MakeXYWH(lx - R, ly - R, 2 * R, 2 * R), SAMP, skia.Paint())
    c.drawCircle(lx, ly, R, paint(RED_M, 0.18 + 0.12 * math.sin(t * 9), blur=40, stroke=60))
    c.restore()
    c.drawCircle(lx, ly, R, paint("#FFFFFF", 1.0, stroke=8))


def scene_2d(c, t):
    if t < B0:                                                                       # hook A: passenger + x-ray lens on the ear (no labels < 2.0 s)
        x_, y_ = tr("ear", t)
        pressure_rings(c, x_, y_, t, CYAN, 3, 1.8, 150, 1.0)
        ear_lens(c, t, x_, y_)
        return
    if t < C0:                                                                       # hook B: the tube lights up, ear -> throat
        if t >= 2.0:
            x_, y_ = tr("tube", t); lab(c, "the tube", x_ + 10, y_, x_ + 250, y_ - 120, ka(t, 2.0, C0, 0.12, 0.05), size=50)
        return
    if t < D0:                                                                       # hook C: stuck
        x_, y_ = tr("valve", t)
        ring(c, x_, y_, t, C0 + 0.05, D0, RED_M, 150)
        tag(c, "SHUT", 540, 1420, RED_M, ka(t, STUCKW - 0.05, D0, 0.08, 0.05), size=84)
        return
    if t < E0:                                                                       # not the height
        x_, y_ = tr("window", t)
        a = ka(t, D0 + 0.05, E0, 0.12, 0.05)
        arrow(c, x_ + 20, y_ + 300, x_ + 20, y_ - 260, "#FFFFFF", a, w=16, head=52)
        if t > HEIGHTW:
            red_x(c, x_ + 20, y_ + 20, 190, t, HEIGHTW + 0.08, a)
            tag(c, "NOT HEIGHT", 540, 1420, RED_M, ka(t, HEIGHTW + 0.2, E0, 0.08, 0.05), size=64)
        return
    if t < F0:                                                                       # air pressure pushing on your eardrum
        x_, y_ = tr("drum", t); cx_, cy_ = tr("canal", t)
        a = ka(t, PRESSW - 0.15, F0, 0.12, 0.05)
        for k in range(3):
            u = ((t - PRESSW) * 1.8 + k / 3) % 1.0
            arrow(c, x_ - 480 + 240 * u, y_ - 70 + 70 * k, x_ - 370 + 240 * u, y_ - 70 + 70 * k, CYAN, a * (1 - u * 0.6), w=8, head=22)
        lab(c, "eardrum", x_, y_ - 120, x_ + 140, y_ - 380, ka(t, DRUMW - 0.15, F0, 0.12, 0.05), size=52)
        tag(c, "AIR PRESSURE", 540, 1420, CYAN, ka(t, PRESSW - 0.05, F0, 0.08, 0.05), size=64)
        return
    if t < G0:                                                                       # behind your eardrum
        x_, y_ = tr("drum", t); px_, py_ = tr("pocket", t)
        lab(c, "eardrum", x_, y_ - 150, x_ - 120, y_ - 400, ka(t, F0 + 0.1, G0, 0.12, 0.05), size=50)
        arrow(c, x_ + 40, y_ + 260, min(960, px_ + 40), py_ + 260, "#FFFFFF", ka(t, BEHINDW, G0, 0.12, 0.05), w=9)
        return
    if t < H0:                                                                       # a tiny pocket of air
        x_, y_ = tr("pocket", t)
        ring(c, x_, y_, t, G0 + 0.15, H0, CYAN, 270)
        lab(c, "air pocket", x_, y_ - 300, x_ - 60, y_ - 470, ka(t, G0 + 0.1, H0 - 0.12, 0.12, 0.1), size=54)
        tag(c, "AIR", 540, 1420, CYAN, ka(t, AIRW - 0.05, H0 - 0.12, 0.08, 0.1), size=78)
        return
    if t < I0:                                                                       # climbs or lands
        x_, y_ = tr("window", t)
        a1 = ka(t, CLIMBW - 0.1, I0, 0.1, 0.05); a2 = ka(t, LANDW - 0.1, I0, 0.1, 0.05)
        tag(c, "CLIMB", 300, 1300, GREEN, a1, size=62); arrow(c, 300, 1180, 300, 1010, GREEN, a1, w=10, head=30)
        tag(c, "LAND", 780, 1300, ORANGE, a2, size=62); arrow(c, 780, 1010, 780, 1180, ORANGE, a2, w=10, head=30)
        return
    if t < J0:                                                                       # cabin pressure changes fast
        x_, y_ = tr("canal", t)
        lab(c, "cabin air", x_, y_ - 40, x_ + 40, y_ - 300, ka(t, I0 + 0.15, J0, 0.12, 0.05), size=52)
        for k in range(4):
            u = ((t - CHANGEW) * 2.2 + k / 4) % 1.0
            if t > CHANGEW: arrow(c, 120 + 260 * u, y_ - 90 + 60 * k, 220 + 260 * u, y_ - 90 + 60 * k, CYAN, 0.9 * (1 - u), w=8, head=22)
        dial(c, t, I0 + 0.1)
        return
    if t < K0:                                                                       # doesn't match
        x_, y_ = tr("drum", t)
        pillc(c, "more air", x_ - 250, y_ + 250, ka(t, J0 + 0.15, K0, 0.12, 0.05), size=50)
        pillc(c, "less air", x_ + 250, y_ + 250, ka(t, J0 + 0.4, K0, 0.12, 0.05), size=50)
        a = ka(t, MATCHW - 0.05, K0, 0.08, 0.05)
        if a > 0:
            f = skia.Font(TF_BLACK, 130); s_ = "\u2260"; c.drawString(s_, x_ - f.measureText(s_) / 2, y_ + 300, f, paint(RED_M, a))
        return
    if t < L0:                                                                       # signature: the eardrum gets pushed in
        x_, y_ = tr("drum", t)
        a = ka(t, PUSHW - 0.2, L0, 0.08, 0.05)
        for k in range(3):
            u = eout(prog(t, PUSHW - 0.2 + 0.08 * k, 0.35)); yy = y_ - 120 + 120 * k
            arrow(c, x_ - 380 + 150 * u, yy, x_ - 150 + 120 * u, yy, RED_M, a, w=11, head=32)
        ring(c, x_ + 30, y_, t, PUSHW, L0, RED_M, 190)
        tag(c, "PUSHED IN", 540, 1420, RED_M, ka(t, PUSHW - 0.05, L0, 0.08, 0.05), size=70)
        return
    if t < M0:                                                                       # the tube links your ear
        x_, y_ = tr("tube", t)
        lab(c, "the tube", x_ + 20, y_, x_ + 260, y_ - 160, ka(t, LINKW - 0.2, M0, 0.12, 0.05), size=54)
        return
    if t < N0:                                                                       # to the back of your throat
        x_, y_ = tr("throat", t)
        lab(c, "back of your throat", x_, y_ - 40, x_ - 120, y_ - 380, ka(t, M0 + 0.1, N0, 0.12, 0.05), size=50)
        tag(c, "THROAT", 540, 1420, PINK, ka(t, THROATW - 0.05, N0, 0.08, 0.05), size=72)
        return
    if t < O0:                                                                       # swallow or yawn, the tube opens
        x_, y_ = tr("valve", t)
        tag(c, "SWALLOW", 540, 1300, "#FFFFFF", ka(t, SWALW - 0.05, OPENW - 0.1, 0.08, 0.05), size=64)
        tag(c, "YAWN", 540, 1440, "#FFFFFF", ka(t, YAWNW - 0.05, OPENW - 0.1, 0.08, 0.05), size=64)
        ring(c, x_, y_, t, OPENW - 0.1, O0, GREEN, 160)
        tag(c, "OPEN", 540, 1420, GREEN, ka(t, OPENW + 0.05, O0, 0.08, 0.05), size=80)
        check(c, min(930, x_ + 200), y_ - 180, ka(t, OPENW + 0.15, O0, 0.1, 0.05))
        return
    if t < P0:                                                                       # air rushes through: pop
        x_, y_ = tr("drum", t)
        u = prog(t, POPW, 0.5)
        if 0 < u < 1:
            for k in range(3):
                uu = clamp(u * 1.4 - 0.2 * k)
                c.drawCircle(x_, y_, 60 + 360 * eout(uu), paint("#FFFFFF", 0.85 * (1 - uu), stroke=10 - 2 * k))
            for k in range(10):
                ang = 2 * math.pi * k / 10 + 0.3; r0 = 80 + 120 * eout(u); r1 = r0 + 80 * (1 - u)
                c.drawLine(x_ + r0 * math.cos(ang), y_ + r0 * math.sin(ang), x_ + r1 * math.cos(ang), y_ + r1 * math.sin(ang),
                           paint(YEL, 1 - u, stroke=9))
        if t > POPW:
            pu = eout(prog(t, POPW, 0.18)); s = 0.6 + 0.4 * pu + 0.12 * math.sin(math.pi * clamp((t - POPW) / 0.3))
            f = skia.Font(TF_BLACK, 110); s_ = "POP"; w_ = f.measureText(s_)
            c.save(); c.translate(min(900, x_ + 260), max(640, y_ - 260)); c.rotate(-6); c.scale(s, s)
            c.drawString(s_, -w_ / 2 + 6, 8, f, paint("#000000", 0.6, blur=12)); c.drawString(s_, -w_ / 2, 0, f, paint(YEL))
            c.drawString(s_, -w_ / 2, 0, f, paint("#111114", 1, stroke=6)); c.restore()
        tag(c, "FLAT AGAIN", 540, 1420, GREEN, ka(t, POPW + 0.3, P0, 0.1, 0.05), size=66)
        return
    a1 = eout(prog(t, GUMW - 0.05, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25))
    a2 = eout(prog(t, YAWNW2 - 0.05, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25))
    tag(c, "GUM?", 300, 1470, PINK, a1, size=78); tag(c, "YAWN?", 780, 1470, BLUE, a2, size=78)


MASCOT = Mascot([(4.2, "present"), (AIRW, "point"), (CLIMBW, "shield"), (MATCHW, "wow"), (PUSHW, "stop"), (THROATW, "point"),
                 (OPENW, "thumbs"), (POPW + 0.2, "wow"), (GUMW, "point"), (YOUW + 0.3, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)

ANSWER = "Gum, every flight"


def debate_sheet(c, t, t0, question, y_top=940):
    """fake Instagram comment sheet (a mock UI, no invented users): pinned question, then the viewer's own answer is typed
    into the comment bar, send is tapped and it posts as "you"."""
    u = eout(prog(t, t0, 0.4))
    if u <= 0: return
    y = lerp(H + 40, y_top, u)
    sheet = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, y, W, H + 60), 36, 36)
    c.drawRRect(sheet, paint("#000000", 0.5, blur=30)); c.drawRRect(sheet, paint("#262626"))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W / 2 - 40, y + 16, 80, 8), 4, 4), paint("#6B6B6B"))
    ft = skia.Font(TF_SEMI, 44); s_ = "Comments"; c.drawString(s_, W / 2 - ft.measureText(s_) / 2, y + 78, ft, paint("#FFFFFF"))
    c.drawLine(0, y + 108, W, y + 108, paint("#3A3A3A", 1, stroke=2))
    fu = skia.Font(TF_SEMI, 34); fx = skia.Font(TF_REG, 46); fb = skia.Font(TF_SEMI, 48)
    cy = y + 175
    c.drawCircle(84, cy, 32, paint(SB_BLUE)); c.drawString("?", 74, cy + 13, skia.Font(TF_BLACK, 38), paint("#FFFFFF"))
    c.drawString("howitworks · Pinned", 136, cy - 12, fu, paint("#A8A8A8")); c.drawString(question, 136, cy + 34, fx, paint("#FFFFFF"))
    tt = t - t0
    # comment bar (bottom of the safe zone)
    by = 1470
    bar = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(60, by - 52, 960, 104), 52, 52)
    c.drawRRect(bar, paint("#3A3A3A")); c.drawCircle(118, by, 32, paint("#9CA3AF"))
    n = int(clamp((tt - 0.55) / 0.9) * len(ANSWER)); sent = tt > 1.75
    txt = ANSWER[:n] if not sent else ""
    if txt: c.drawString(txt, 170, by + 16, fx, paint("#FFFFFF"))
    elif not (1.7 < tt < 2.1): c.drawString("Add a comment...", 170, by + 16, fx, paint("#8E8E8E", clamp((tt - 2.1) / 0.3) if tt >= 2.1 else 1.0))
    if not sent and n > 0 and int(tt * 4) % 2 == 0:
        c.drawLine(176 + fx.measureText(txt), by - 26, 176 + fx.measureText(txt), by + 26, paint("#FFFFFF", 1, stroke=3))
    tap = 1 + 0.25 * math.sin(math.pi * clamp((tt - 1.55) / 0.2))
    c.save(); c.translate(950, by); c.scale(tap, tap)
    c.drawCircle(0, 0, 38, paint(SB_BLUE if n > 0 else "#555555"))
    ar = skia.Path(); ar.moveTo(-14, -16); ar.lineTo(18, 0); ar.lineTo(-14, 16); ar.lineTo(-8, 0); ar.close(); c.drawPath(ar, paint("#FFFFFF"))
    c.restore()
    pa = eout(prog(tt, 1.8, 0.3))
    if pa > 0:
        py = y + 300 + 24 * (1 - pa)
        c.drawCircle(84, py, 30, paint("#9CA3AF", pa)); c.drawString("you · just now", 136, py - 12, fu, paint("#A8A8A8", pa))
        c.drawString(ANSWER, 136, py + 36, fb, paint("#FFFFFF", pa))


def flash(c, t, t0, d=0.12, a=0.2):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", a * (1 - u)))


def caption_strike(c, t):
    """the twist: a red marker strike through the boxed "height." while line 2a is on screen"""
    if not (HEIGHTW + 0.2 < t < p0(3) - 0.03): return
    for L in CAPS.layouts:
        ws = [o for o in L["words"] if p0(2) - 1e-6 <= o["w"]["t0"] < p0(3) - 0.05 and o["w"]["kw"]]
        if len(ws) >= 1 and abs(ws[0]["w"]["t0"] - HEIGHTW) < 1e-6:
            u = eout(prog(t, HEIGHTW + 0.2, 0.25)); x0, x1 = ws[0]["x"] - 14, ws[-1]["x"] + ws[-1]["ww"] + 14; y = ws[0]["y"] - 26
            c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))
            return


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    draw_shot(c, t)
    for cu in CUTS[2:]: flash(c, t, cu)
    if O0 <= t < P0: flash(c, t, POPW, 0.2, 0.45)
    vignette(c, False)
    ga = 0.97; gh = 620 if t < B0 else 700
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, gh), paint(shader=linear((0, 0), (0, gh), [col("#03070f", ga), col("#03070f", ga * 0.9), col("#03070f", 0)], [0, 0.62, 1])))
    scene_2d(c, t)
    if E0 <= t < G0:
        sb_pill(c, "Educational only, not medical advice.", 400, 1548, ka(t, E0, G0, 0.3, 0.2), size=32)
    if t >= CTA0:
        debate_sheet(c, t, CTA0, "Gum or yawning?", y_top=960)
        sb_pill(c, "Educational only, not medical advice.", 540, 900, ka(t, CTA0 + 0.3, DUR + 1, 0.3, 0.1), size=28)
    if t < CTA0 + 0.1:
        c.save(); c.translate(540 + 330, 1920); c.scale(0.6, 0.6); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("whoosh", 0.0), ("pop", 0.35), ("tick", 0.75), ("whoosh", B0), ("ding", TUBEW + 0.1), ("whoosh", C0), ("hit", STUCKW),
          ("whoosh", D0), ("paper", HEIGHTW + 0.2), ("hit", HEIGHTW + 0.12), ("whoosh", E0), ("pop", PRESSW), ("tick", DRUMW),
          ("whoosh", F0), ("tick", BEHINDW), ("whoosh", G0), ("ding", AIRW), ("whoosh", H0), ("pop", CLIMBW), ("pop", LANDW),
          ("whoosh", I0), ("tick", CHANGEW - 0.2), ("tick", CHANGEW), ("tick", CHANGEW + 0.2), ("whoosh", J0), ("hit", MATCHW),
          ("whoosh", K0), ("hit", PUSHW), ("whoosh", L0), ("tick", LINKW), ("whoosh", M0), ("ding", THROATW), ("whoosh", N0),
          ("pop", SWALW), ("pop", YAWNW), ("ding", OPENW + 0.1), ("whoosh", O0), ("riser", POPW - 1.0), ("hit", POPW), ("pop", POPW + 0.05),
          ("ding", POPW + 0.45), ("whoosh", P0), ("pop", GUMW), ("pop", YAWNW2), ("whoosh", CTA0), ("tick", CTA0 + 0.7),
          ("tick", CTA0 + 0.9), ("pop", CTA0 + 1.3), ("ding", CTA0 + 1.55)]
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
