"""D32 — Why microwaves leave cold spots. STYLE BIBLE build (same kit as D22-D31). Food tip, not a health row.
Hook = 3 shots by 3.0 s: inside a microwave, a plate of mac and cheese spinning on the glass tray, frosty cold lines on the
food, steam rising from the hot patches (0-1.7 s) -> HEAT VIEW sweeps down: the food turns into a thermal map and glowing
hot spots hang in the air (1.7-2.3 s) -> close on the food: a frosty cold line right next to a glowing hot patch (2.3-2.9 s).
Twist: red strike on "random" + NOT RANDOM. Inside: the hot-spot grid in the air, waves bouncing between the metal walls
(2D glowing sine paths), stack up = HOT / cancel = COLD wave cards, a 6 cm ruler between two hot spots (top-down), the
checkerboard, then the signature: the plate spins and drags the food across the fixed hot spots (spots stay put, food moves),
a spoon stirs it even, a STAND timer. Ending: COLD MIDDLE? / BURNT EDGES? -> mock Instagram comment sheet (no loop).
Mascot "Bolt" (small, right corner). Captions = BibleCaptions. Voice: free Chatterbox "Liam" (owner 2026-12-20).
Sources (checked 2026-12-28): COMSOL blog "Why does a microwave heat food unevenly?"; ScienceABC "Why do we need a turntable
in microwaves"; TU Delft Show the Physics demo 49 "Hot spots in the microwave"; Clemson HGIC "Microwave food safety".
No studies on screen.
"""
import math, sys, os, json, subprocess, bisect, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#EF4444"; GREEN = "#22C55E"; PINK = "#FF4FA3"; BLUE = "#3B9BFF"; CYAN = "#38BDF8"; ORANGE = "#FB923C"; YEL = "#FACC15"
ICE = "#9AD7FF"
BG = "#05070F"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map + cut times: same as shot.py
B0 = p0(1) - 0.05; C0 = kw(1) - 0.06; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = p0(5) - 0.06
H0 = p0(6) - 0.08; I0 = p0(7) - 0.06; J0 = p0(8) - 0.08; K0 = p0(9) - 0.06; L0 = p0(10) - 0.08; M0 = p0(11) - 0.06
N0 = p0(12) - 0.08; O0 = p0(13) - 0.06; P0 = p0(14) - 0.08
SPOTSW = kw(1); RANDW = kw(2); HOTW3 = wt(3, 3); COLDW3 = wt(3, 5); PATCHW = kw(3); BOUNCEW = kw(4); WALLW = wt(4, 6)
BACKW = wt(5, 0); FORTHW = wt(5, 2); STACKW = wt(6, 2); HOTW = kw(6); CANCW = wt(7, 2); COLDW = kw(7)
SIXW = kw(8); APARTW = wt(8, 7); CHECKW = kw(9); SPINW = kw(10); DRAGW = wt(11, 1); ACROSSW = wt(11, 3)
STILLW = wt(12, 0); STIRW = kw(12); HALFW = wt(12, 4); STANDW = wt(13, 3); MINW = kw(13)
CMW = wt(14, 0); BEW = wt(14, 3); YOUW = kw(14); CTA0 = p0(15) + 0.05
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
ZOOM = {k: (0.06, 540, 960) for k in range(16)}
ZOOM.update({0: (0.07, 540, 1050), 2: (0.08, 540, 960), 7: (0.08, 540, 1000), 8: (0.08, 540, 1000), 12: (0.1, 540, 1000)})
PUNCH = sorted(set([p["t0"] for p in P] + [w["t0"] for p in P for w in p["words"] if w["kw"]]))
PUNCH = [x for x in PUNCH if all(abs(x - cu) > 0.35 for cu in CUTS) and x < CTA0]


def punch(t):
    k = bisect.bisect_right(PUNCH, t) - 1
    if k < 0: return 1.0
    u = (t - PUNCH[k]) / 0.3
    return 1.0 + 0.035 * max(0.0, 1 - u) ** 2 if u < 1 else 1.0


def zoom(t):
    s_ = seg(t); z, cx, cy = ZOOM.get(s_, (0.0, 540, 960)); c0 = CUTS[s_]; c1 = CUTS[s_ + 1] if s_ + 1 < len(CUTS) else DUR
    return (1.0 + z * eio(prog(t, c0, c1 - c0))) * punch(t), cx, cy


def tr(name, t):
    i = max(0, min(max(TRACK), int(round(t * FPS))))
    x, y = TRACK[i][name][0], TRACK[i][name][1]; s_, cx, cy = zoom(t)
    return cx + (x - cx) * s_, cy + (y - cy) * s_


SAMP = skia.SamplingOptions(skia.CubicResampler.Mitchell())


HEATD = f"{D}/shot_heat"


def divider_x(t):
    """hook: the heat-view scanner line sweeping across the oven (already moving at frame 0)"""
    return 540 + 330 * math.cos(1.25 + t * 2.3)


def draw_shot(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(BG))
    img = shot_img(t)
    if img is None: return
    s_, cx, cy = zoom(t)
    dst = skia.Rect.MakeXYWH(cx - cx * s_, cy - cy * s_, W * s_, H * s_)
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), dst, SAMP, skia.Paint())
    i = int(round(t * FPS))
    if t < B0 and os.path.exists(f"{HEATD}/{i:04d}.png"):                     # split: normal | HEAT VIEW
        hi = skia.Image.open(f"{HEATD}/{i:04d}.png"); x = divider_x(t)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(x, 0, W, H))
        c.drawImageRect(hi, skia.Rect.MakeWH(hi.width(), hi.height()), dst, SAMP, skia.Paint()); c.restore()
        c.drawRect(skia.Rect.MakeXYWH(x - 30, 0, 60, H), paint(ORANGE, 0.22, blur=26))
        c.drawLine(x, 0, x, H, paint("#FFFFFF", 0.95, stroke=5))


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


def steam(c, t, x, y, strength, scale=1.0, seed=0):
    """soft rising puffs (strength 0..1)"""
    if strength <= 0.02: return
    rnd = random.Random(seed); n = int(14 * strength) + 2
    for k in range(n):
        ph = (t * (0.55 + 0.25 * rnd.random()) + rnd.random()) % 1.0
        r = (12 + 50 * ph) * scale * (0.6 + 0.6 * strength)
        px = x + (40 * ph + 25 * math.sin(t * 2.3 + k)) * scale * (1 if seed % 2 == 0 else -1) * 0.6 + rnd.uniform(-40, 40) * scale
        py = y - 300 * ph * scale * (0.5 + 0.7 * strength)
        a = 0.17 * strength * math.sin(math.pi * ph)
        c.drawCircle(px, py, r, paint("#ffffff", a, blur=r * 0.55))


def frost_sparkle(c, t, x, y, a, spread=120, n=7, seed=3):
    if a <= 0: return
    rnd = random.Random(seed)
    for k in range(n):
        ph = (t * 1.3 + rnd.random()) % 1.0
        sparkle(c, x + rnd.uniform(-spread, spread), y + rnd.uniform(-spread * 0.4, spread * 0.4), 10 + 14 * math.sin(math.pi * ph),
                a * math.sin(math.pi * ph), "#E8F6FF")


def cold_mist(c, t, x, y, a, seed=9):
    """faint icy mist creeping off the frozen middle (sinks and spreads)"""
    if a <= 0: return
    rnd = random.Random(seed)
    for k in range(9):
        ph = (t * 0.45 + rnd.random()) % 1.0; r = 30 + 60 * ph
        px = x + rnd.uniform(-1, 1) * (60 + 160 * ph); py = y + 10 + 50 * ph
        c.drawCircle(px, py, r, paint(ICE, 0.12 * a * math.sin(math.pi * ph), blur=r * 0.6))


def wave_seg(c, x0, y0, x1, y1, t, colr, a, amp=34, lam=120, speed=420, w=7, u=1.0):
    """a glowing travelling sine wave from (x0,y0) to (x1,y1), drawn on up to fraction u"""
    if a <= 0 or u <= 0: return
    L_ = math.hypot(x1 - x0, y1 - y0)
    if L_ < 1: return
    ux, uy = (x1 - x0) / L_, (y1 - y0) / L_; nx, ny = -uy, ux
    p = skia.Path(); n = max(8, int(L_ * u / 6))
    for k in range(n + 1):
        s = L_ * u * k / n; ph = 2 * math.pi * (s - speed * t) / lam
        q = (x0 + ux * s + nx * amp * math.sin(ph), y0 + uy * s + ny * amp * math.sin(ph))
        p.moveTo(*q) if k == 0 else p.lineTo(*q)
    c.drawPath(p, paint(colr, 0.45 * a, stroke=w * 4, blur=16)); c.drawPath(p, paint(colr, a, stroke=w))


def bounce_path(c, t, t0, pts, colr, a, dur=1.2):
    """waves travel along a zigzag of points (bouncing off walls), segment by segment"""
    u = prog(t, t0, dur) * (len(pts) - 1)
    for k in range(len(pts) - 1):
        uu = clamp(u - k)
        if uu > 0: wave_seg(c, *pts[k], *pts[k + 1], t, colr, a, u=uu)


def wave_card(c, t, t0, t1, mode, x=540, y=1180):
    """inset: two waves in step add into a tall one (HOT) / two opposite waves cancel into a flat line (COLD)"""
    a = ka(t, t0, t1, 0.08, 0.1)
    if a <= 0: return
    w_, h_ = 760, 330
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w_ / 2, y - h_ / 2, w_, h_), 30, 30)
    c.drawRRect(r, paint("#000000", 0.5 * a, blur=24)); c.drawRRect(r, paint("#0E1118", 0.97 * a)); c.drawRRect(r, paint(ORANGE if mode == "hot" else ICE, 0.7 * a, stroke=4))
    m = eio(prog(t, t0 + 0.2, 0.5))                       # 0 = two waves apart, 1 = merged
    colr = ORANGE if mode == "hot" else ICE
    x0, x1 = x - 345, x + 70
    def wv(yc, amp, ph, cl, aa, ww=6):
        p = skia.Path(); n = 90
        for k in range(n + 1):
            s = k / n; xx = x0 + (x1 - x0) * s; yy = yc + amp * math.sin(2 * math.pi * (s * 2.2) + ph - t * 6)
            p.moveTo(xx, yy) if k == 0 else p.lineTo(xx, yy)
        c.drawPath(p, paint(cl, 0.35 * aa, stroke=ww * 4, blur=12)); c.drawPath(p, paint(cl, aa, stroke=ww))
    if mode == "hot":
        wv(lerp(y - 80, y, m), 40, 0.0, colr, a * (1 - 0.7 * m)); wv(lerp(y + 80, y, m), 40, 0.0, colr, a * (1 - 0.7 * m))
        wv(y, 40 + 60 * m, 0.0, colr, a * m, 9)
    else:
        wv(lerp(y - 80, y, m), 40, 0.0, colr, a * (1 - 0.7 * m)); wv(lerp(y + 80, y, m), 40, math.pi, colr, a * (1 - 0.7 * m))
        wv(y, 40 * (1 - m) + 2, 0.0, colr, a * m, 9)
    f = skia.Font(TF_BLACK, 64); s_ = "HOT" if mode == "hot" else "COLD"
    eq = skia.Font(TF_BLACK, 70); c.drawString("=", x + 100, y + 24, eq, paint("#FFFFFF", a * m))
    c.drawString(s_, x + 160, y + 24, f, paint(colr, a * m))


def ruler(c, x0, y0, x1, y1, t, t0, a, label="6 cm"):
    u = eout(prog(t, t0, 0.4))
    if a <= 0 or u <= 0: return
    xe, ye = lerp(x0, x1, u), lerp(y0, y1, u)
    c.drawLine(x0, y0, xe, ye, paint("#000000", 0.5 * a, stroke=16, blur=8)); c.drawLine(x0, y0, xe, ye, paint("#FFFFFF", a, stroke=7))
    ang = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(ang), math.cos(ang)
    for (px, py) in ((x0, y0), (xe, ye)):
        c.drawLine(px - nx * 34, py - ny * 34, px + nx * 34, py + ny * 34, paint("#FFFFFF", a, stroke=7))
    for k in range(1, 6):
        s = k / 6
        if s <= u: px, py = lerp(x0, x1, s), lerp(y0, y1, s); c.drawLine(px, py, px + nx * 16, py + ny * 16, paint("#FFFFFF", a, stroke=4))
    if u > 0.9:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - 70
        f = skia.Font(TF_BLACK, 96); w_ = f.measureText(label)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(mx - w_ / 2 - 26, my - 88, mx + w_ / 2 + 26, my + 26), 20, 20)
        c.drawRRect(rr, paint("#111114", 0.9 * a)); c.drawRRect(rr, paint(YEL, a, stroke=4))
        c.drawString(label, mx - w_ / 2, my, f, paint(YEL, a))


def spin_arrow(c, t, cx, cy, rx, ry, a, colr="#FFFFFF", speed=2.4, sweep=1.5 * math.pi):
    """a glowing arrow running round an ellipse (the turntable)"""
    if a <= 0: return
    a0 = t * speed; n = 60; p = skia.Path()
    for k in range(n + 1):
        th = a0 + sweep * k / n; q = (cx + rx * math.cos(th), cy + ry * math.sin(th))
        p.moveTo(*q) if k == 0 else p.lineTo(*q)
    c.drawPath(p, paint(colr, 0.4 * a, stroke=30, blur=14)); c.drawPath(p, paint(colr, a, stroke=9))
    th = a0 + sweep; hx, hy = cx + rx * math.cos(th), cy + ry * math.sin(th)
    tx, ty = -rx * math.sin(th), ry * math.cos(th); L_ = math.hypot(tx, ty); tx, ty = tx / L_, ty / L_
    for s in (-1, 1):
        ang = math.atan2(ty, tx) + math.pi + s * 0.5
        c.drawLine(hx, hy, hx + 34 * math.cos(ang), hy + 34 * math.sin(ang), paint(colr, a, stroke=9))


def timer(c, t, t0, t1, x=540, y=1150, r=120):
    a = ka(t, t0, t1, 0.2, 0.1)
    if a <= 0: return
    u = prog(t, t0 + 0.2, t1 - t0 - 0.3)
    c.drawCircle(x, y, r + 16, paint("#000000", 0.5 * a, blur=20)); c.drawCircle(x, y, r, paint("#111114", 0.92 * a))
    c.drawArc(skia.Rect.MakeLTRB(x - r + 14, y - r + 14, x + r - 14, y + r - 14), -90, 360 * u, False, paint(YEL, a, stroke=16))
    f = skia.Font(TF_BLACK, 40); s_ = "FEW MIN"
    c.drawString(s_, x - f.measureText(s_) / 2, y + 22, f, paint("#FFFFFF", a))
    fl = skia.Font(TF_BLACK, 40); s2 = "STAND"
    c.drawString(s2, x - fl.measureText(s2) / 2, y + r + 60, fl, paint(YEL, a))


def heat_sweep(c, t, t0, d=0.35):
    """the HEAT VIEW scan line sweeping down the frame"""
    u = prog(t, t0, d)
    if not (0 < u < 1): return
    y = lerp(300, 1650, eio(u))
    c.drawRect(skia.Rect.MakeXYWH(0, y - 60, W, 120), paint(ORANGE, 0.25, blur=30))
    c.drawLine(0, y, W, y, paint("#FFFFFF", 0.9, stroke=5))


def scene_2d(c, t):
    if t < B0:                                                                       # hook A: spinning food, steam + frost (no labels < 2.0 s)
        for k, nm in enumerate(("hot", "hot2", "hotL")):
            x_, y_ = tr(nm, t); steam(c, t, x_, y_ - 20, 0.85, 1.0, seed=k)
        x_, y_ = tr("food", t); dx_ = divider_x(t)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, dx_, H)); frost_sparkle(c, t, x_, y_ + 10, 1.0, 170, 8); cold_mist(c, t, x_, y_ + 20, 1.0); c.restore()
        return
    if t < C0:                                                                       # hook B: heat view
        if t >= 2.0:
            sb_pill(c, "HEAT VIEW", 540, 1470, ka(t, 2.0, C0, 0.1, 0.05), size=44)
        return
    if t < D0:                                                                       # hook C: frost next to a hot patch
        x_, y_ = tr("hot", t); steam(c, t, x_, y_ - 30, 0.9, 1.3, seed=2)
        a = ka(t, max(2.0, C0), D0, 0.06, 0.04)
        lab(c, "hot", x_, y_, x_ + 120, y_ - 260, a, size=56)
        x2, y2 = tr("cold", t); frost_sparkle(c, t, x2, y2, 1.0, 140, 8)
        lab(c, "cold", x2, y2, x2 - 140, y2 + 210, a, size=56)
        return
    if t < E0:                                                                       # it's not random
        a = ka(t, RANDW + 0.15, E0, 0.08, 0.05)
        tag(c, "NOT RANDOM", 540, 1440, RED_M, a, size=70)
        return
    if t < F0:                                                                       # the waves make hot and cold patches
        x_, y_ = tr("blob", t); x2, y2 = tr("cold", t)
        lab(c, "hot patch", x_, y_, x_ + 160, y_ - 300, ka(t, HOTW3 - 0.15, F0, 0.12, 0.05), size=52)
        lab(c, "cold patch", x2, y2, x2 - 160, y2 + 230, ka(t, COLDW3 - 0.15, F0, 0.12, 0.05), size=52)
        return
    if t < G0:                                                                       # they bounce off the metal walls
        lx, ly = tr("wallL", t); rx, ry = tr("wallR", t); mx, my = tr("mica", t)
        a = ka(t, F0 + 0.1, G0 + 0.05, 0.12, 0.0)
        pts = [(mx, my), (lx + 10, ly + 120), (rx - 10, ry + 330), (lx + 10, ly + 540)]
        bounce_path(c, t, F0 + 0.1, pts, ORANGE, a, dur=1.6)
        lab(c, "metal wall", lx + 8, ly - 120, lx + 140, ly - 330, ka(t, WALLW - 0.2, G0, 0.12, 0.05), size=50)
        return
    if t < H0:                                                                       # back and forth
        lx, ly = tr("wallL", t); rx, ry = tr("wallR", t)
        a = ka(t, G0, H0, 0.05, 0.05)
        for k in range(3):
            yy = ly + 80 + 170 * k; x0, x1 = (lx + 20, rx - 20) if k % 2 == 0 else (rx - 20, lx + 20)
            wave_seg(c, x0, yy, x1, yy + 40, t + 0.2 * k, ORANGE, a, u=eout(prog(t, G0 + 0.12 * k, 0.5)))
        tag(c, "BACK + FORTH", 540, 1440, ORANGE, ka(t, BACKW, H0, 0.1, 0.05), size=60)
        return
    if t < I0:                                                                       # where they stack up: hot
        x_, y_ = tr("hot", t); steam(c, t, x_, y_ - 40, 1.0, 1.5, seed=4)
        wave_card(c, t, H0 + 0.05, I0 + 0.02, "hot", y=1240)
        return
    if t < J0:                                                                       # where they cancel: cold
        x_, y_ = tr("cold", t); frost_sparkle(c, t, x_, y_, 1.0, 200, 10)
        wave_card(c, t, I0 + 0.05, J0 + 0.02, "cold", y=1240)
        return
    if t < K0:                                                                       # six centimetres apart
        x0, y0 = tr("hotL", t); x1, y1 = tr("hot", t)
        ruler(c, x0, y0 + 10, x1, y1 + 10, t, SIXW - 0.25, ka(t, J0 + 0.1, K0, 0.1, 0.05))
        return
    if t < L0:                                                                       # like a checkerboard
        tag(c, "CHECKERBOARD", 540, 1440, YEL, ka(t, CHECKW - 0.05, L0, 0.08, 0.05), size=62)
        return
    if t < M0:                                                                       # that's why the plate spins
        lx, ly = tr("plate_l", t); rx, ry = tr("plate_r", t); fx, fy = tr("plate_f", t); bx, by = tr("plate_b", t)
        cx, cy = (lx + rx) / 2, (fy + by) / 2
        spin_arrow(c, t, cx, cy, (rx - lx) / 2 + 30, abs(fy - by) / 2 + 30, ka(t, SPINW - 0.15, M0 + 0.05, 0.12, 0.0))
        tag(c, "SPINS", 540, 1440, ORANGE, ka(t, SPINW - 0.05, M0, 0.08, 0.05), size=70)
        return
    if t < N0:                                                                       # signature: food slides across the fixed hot spots
        lx, ly = tr("plate_l", t); rx, ry = tr("plate_r", t); fx, fy = tr("plate_f", t); bx, by = tr("plate_b", t)
        cx, cy = (lx + rx) / 2, (fy + by) / 2
        spin_arrow(c, t, cx, cy, (rx - lx) / 2 + 20, abs(fy - by) / 2 + 20, ka(t, M0, N0, 0.05, 0.05) * 0.8, speed=3.2)
        x_, y_ = tr("blob", t)
        lab(c, "hot spots stay put", x_, y_, x_ - 120, y_ + 300, ka(t, DRAGW - 0.1, N0, 0.12, 0.05), size=50)
        sb_pill(c, "food moves through", 540, 1470, ka(t, DRAGW - 0.1, N0, 0.1, 0.05), size=54)
        return
    if t < O0:                                                                       # still cold? stir it halfway
        x_, y_ = tr("spoon", t)
        spin_arrow(c, t * 1.5, x_, y_ + 40, 120, 50, ka(t, STIRW - 0.1, O0, 0.1, 0.05), YEL, speed=4.0)
        tag(c, "STIR HALFWAY", 540, 1440, YEL, ka(t, STIRW - 0.05, O0, 0.08, 0.05), size=60)
        return
    if t < P0:                                                                       # let it stand a few minutes
        x_, y_ = tr("food", t)
        for k, dx in enumerate((-220, -80, 60, 200)): steam(c, t, x_ + dx, y_ - 10, 0.7, 1.0, seed=10 + k)
        timer(c, t, STANDW - 0.15, P0 + 0.02, 540, 1240)
        return
    a1 = eout(prog(t, CMW - 0.05, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25))
    a2 = eout(prog(t, BEW - 0.05, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25))
    x_, y_ = tr("food", t); frost_sparkle(c, t, x_, y_ + 10, a1, 150, 7)
    for k, nm in enumerate(("hot", "hot2", "hotL")):
        x2, y2 = tr(nm, t); steam(c, t, x2, y2 - 20, 0.7 * a2, 1.0, seed=k)
    tag(c, "COLD MIDDLE?", 540, 1300, ICE, a1, size=66); tag(c, "BURNT EDGES?", 540, 1450, ORANGE, a2, size=66)


MASCOT = Mascot([(4.2, "present"), (PATCHW, "point"), (BOUNCEW, "wow"), (HOTW, "thumbs"), (COLDW, "shield"), (SIXW, "point"),
                 (SPINW, "wow"), (STIRW, "point"), (MINW, "thumbs"), (CMW, "point"), (YOUW + 0.3, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)

ANSWER = "Cold middle, every time"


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
        py = y + 300 + 24 * (1 - pa) - 14 * math.sin(math.pi * clamp((tt - 1.8) / 0.35))
        c.drawCircle(84, py, 30, paint("#9CA3AF", pa)); c.drawString("you · just now", 136, py - 12, fu, paint("#A8A8A8", pa))
        c.drawString(ANSWER, 136, py + 36, fb, paint("#FFFFFF", pa))
    # the viewer taps the heart on the pinned question (no counts)
    hu = prog(tt, 2.3, 0.25); hx, hy = 970, y + 170
    sc_ = 1 + 0.35 * math.sin(math.pi * hu) if 0 < hu < 1 else 1.0
    c.save(); c.translate(hx, hy); c.scale(sc_, sc_)
    hp = skia.Path(); hp.moveTo(0, 14); hp.cubicTo(-30, -6, -18, -30, 0, -14); hp.cubicTo(18, -30, 30, -6, 0, 14); hp.close()
    if tt > 2.3: c.drawPath(hp, paint(RED_M))
    else: c.drawPath(hp, paint("#A8A8A8", 1, stroke=3))
    c.restore()
    if 0 < hu < 1:
        for k in range(8):
            ang = 2 * math.pi * k / 8; r0 = 30 + 40 * hu
            c.drawCircle(hx + r0 * math.cos(ang), hy + r0 * math.sin(ang), 5 * (1 - hu), paint(RED_M, 1 - hu))


def flash(c, t, t0, d=0.12, a=0.2):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", a * (1 - u)))


def caption_strike(c, t):
    """the twist: a red marker strike through the boxed "random." while line 2a is on screen"""
    if not (RANDW + 0.2 < t < p0(3) - 0.03): return
    for L in CAPS.layouts:
        ws = [o for o in L["words"] if p0(2) - 1e-6 <= o["w"]["t0"] < p0(3) - 0.05 and o["w"]["kw"]]
        if len(ws) >= 1 and abs(ws[0]["w"]["t0"] - RANDW) < 1e-6:
            u = eout(prog(t, RANDW + 0.2, 0.25)); x0, x1 = ws[0]["x"] - 14, ws[-1]["x"] + ws[-1]["ww"] + 14; y = ws[0]["y"] - 26
            c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))
            return


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    draw_shot(c, t)
    for cu in CUTS[2:]: flash(c, t, cu)
    vignette(c, False)
    ga = 0.97; gh = 620 if t < B0 else 700
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, gh), paint(shader=linear((0, 0), (0, gh), [col("#03070f", ga), col("#03070f", ga * 0.9), col("#03070f", 0)], [0, 0.62, 1])))
    scene_2d(c, t)
    if t >= CTA0:
        debate_sheet(c, t, CTA0, "Cold middle or burnt edges?", y_top=960)
    if t < CTA0 + 0.1:
        c.save(); c.translate(540 + 330, 1920); c.scale(0.6, 0.6); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("whoosh", 0.0), ("pop", 0.4), ("tick", 0.9), ("whoosh", B0), ("riser", B0 - 0.3), ("ding", SPOTSW), ("whoosh", C0),
          ("whoosh", D0), ("paper", RANDW + 0.2), ("hit", RANDW + 0.12), ("whoosh", E0), ("pop", HOTW3), ("pop", COLDW3),
          ("whoosh", F0), ("tick", BOUNCEW), ("tick", WALLW), ("whoosh", G0), ("tick", BACKW), ("tick", FORTHW),
          ("whoosh", H0), ("ding", HOTW), ("whoosh", I0), ("pop", COLDW), ("whoosh", J0), ("tick", SIXW - 0.2), ("ding", SIXW + 0.2),
          ("whoosh", K0), ("pop", CHECKW), ("whoosh", L0), ("hit", SPINW), ("whoosh", M0), ("tick", DRAGW), ("tick", ACROSSW),
          ("whoosh", N0), ("pop", STIRW), ("whoosh", O0), ("tick", STANDW), ("ding", MINW), ("whoosh", P0), ("pop", CMW), ("pop", BEW),
          ("whoosh", CTA0), ("tick", CTA0 + 0.7), ("tick", CTA0 + 0.9), ("pop", CTA0 + 1.3), ("ding", CTA0 + 1.55), ("pop", CTA0 + 2.3)]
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
        tt = fi / FPS; near_cut = any(abs(tt - cu) < 1.5 / FPS for cu in CUTS + tuple(p['t0'] - 0.03 for p in P)) or tt >= CTA0 - 0.05
        pr.stdin.write(motion_blur_frame(frame, tt, n=1 if near_cut else int(os.environ.get("HIW_MB", "3"))).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.rename(tmp, out)
