"""D36 — Why a stretched rubber band gets warm. STYLE BIBLE build (same kit as D22-D35). Not a health row.
Hook = 3 shots by 3.0 s: wide, two porcelain fingertips pulling a red rubber band taut (already moving at 0.0 s) -> macro
glancing along the stretched strands, a heat glow starting -> three-quarter, the band glowing hot ("warm"). Twist: red strike
on "friction", NOT FRICTION, nothing rubs. Inside the rubber: long glossy chains tangled like spaghetti; pulled -> they
straighten and line up (signature), glow hot, give off heat specks; let go -> the band snaps back, the chains tangle back and
turn cool blue. Try it: stretch one fast, porcelain head, band touches the lips. Ending: mock comment sheet.
Mascot "Bolt" (small, right corner). Captions = BibleCaptions. Voice: free Chatterbox (owner 2026-12-20).
Sources (checked 2027-01-01): University of Washington Chemistry lecture demo "Entropy of a Rubber Band"; CU Boulder lecture
demo T590 "Entropy - Stretching Rubber Bands".
"""
import math, sys, os, json, subprocess, bisect, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#EF4444"; GREEN = "#22C55E"; BLUE = "#3B9BFF"; CYAN = "#38BDF8"; ORANGE = "#FB923C"; YEL = "#FACC15"
ICE = "#9AD7FF"; AIRC = "#8BE0FF"; WARM = "#FDBA74"
BG = "#05070F"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# cut times: same as shot.py
A1 = wt(0, 3) - 0.12
CUTS = (0.0, A1, p0(1) - 0.06, p0(2) - 0.06, p0(3) - 0.06, p0(4) - 0.06, p0(5) - 0.06, p0(6) - 0.06, p0(7) - 0.06, p0(8) - 0.06,
        p0(9) - 0.06, p0(10) - 0.06, p0(11) - 0.06, p0(12) - 0.06, p0(13) - 0.06, p0(14) - 0.06, p0(15) - 0.06)
NS = len(CUTS)
WARMW = kw(1); FRICW = kw(2); RUBW = wt(3, 2); CHAINW = wt(4, 5); TANGW = kw(5); SPAGW = wt(5, 7); STRW = wt(6, 2)
STRAIGHTW = kw(7); LINEW = wt(7, 5); ENERGYW = wt(8, 1); PULLW = wt(8, 4); HEATW = kw(9); LETW = wt(10, 0); TBACKW = wt(11, 2)
COOLW = kw(11); TRYW = wt(12, 0); FASTW = wt(12, 4); TOUCHW = wt(13, 1); LIPSW = kw(13); FEELW = wt(14, 2); WUPW = wt(14, 4)
YOUW = wt(15, 0)
CTA0 = p0(15) + 0.05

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


ZOOM = {k: (0.06, 540, 960) for k in range(NS)}
ZOOM.update({0: (0.07, 540, 960), 1: (0.08, 540, 960), 4: (0.12, 540, 960), 6: (0.08, 540, 960), 10: (0.08, 540, 960), 14: (0.06, 540, 900)})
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


def draw_shot(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(BG))
    img = shot_img(t)
    if img is None: return
    s_, cx, cy = zoom(t)
    dst = skia.Rect.MakeXYWH(cx - cx * s_, cy - cy * s_, W * s_, H * s_)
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


def cold_arrows(c, t, pts, a, inward=True, colr=ICE):
    """short arrows on the four walls pointing in (cold moving in from outside)"""
    if a <= 0: return
    (lx, ly), (rx, ry), (tx, ty), (bx, by) = pts
    k = 0.5 + 0.5 * math.sin(t * 6)
    L = 90; g = 30 + 14 * k
    arrow(c, lx - L - g, ly, lx - g, ly, colr, a, w=9, head=24); arrow(c, rx + L + g, ry, rx + g, ry, colr, a, w=9, head=24)
    arrow(c, tx, ty - L - g, tx, ty - g, colr, a, w=9, head=24); arrow(c, bx, by + L + g, bx, by + g, colr, a, w=9, head=24)


def snowflake(c, x, y, r, a, colr="#FFFFFF"):
    if a <= 0: return
    for k in range(3):
        ang = k * math.pi / 3
        dx, dy = r * math.cos(ang), r * math.sin(ang)
        c.drawLine(x - dx, y - dy, x + dx, y + dy, paint(colr, a, stroke=6))
        for s in (-1, 1):
            mx, my = x + s * dx * 0.55, y + s * dy * 0.55
            for q in (-1, 1):
                aa = ang + q * 0.7
                c.drawLine(mx, my, mx + s * 0.3 * r * math.cos(aa), my + s * 0.3 * r * math.sin(aa), paint(colr, a, stroke=5))



BAND_SEGS = (0, 1, 2, 3, 4, 7, 11, 13, 15, 16)


def heat2d(t):
    """matches shot.py band_state / chain_state heat (for the 2D bloom)"""
    s_ = seg(t)
    if s_ == 0: return 0.1 + 0.4 * eio(prog(t, 0.3, A1 - 0.3))
    if s_ == 1: return 0.45
    if s_ == 2: return 0.75 + 0.25 * eio(prog(t, WARMW - 0.35, 0.4))
    if s_ in (3, 4): return 0.92
    if s_ == 7: return 0.85 * eio(prog(t, STRW - 0.1, 0.6))
    if s_ == 11: return 0.9 * (1 - eio(prog(t, LETW, 0.5)))
    if s_ == 13: return 0.85 * eio(prog(t, FASTW - 0.4, 0.7))
    if s_ >= 15: return 1.0
    if s_ == 9: return 0.3 + 0.4 * prog(t, CUTS[9], CUTS[10] - CUTS[9])
    if s_ == 10: return 0.7 + 0.3 * eio(prog(t, HEATW - 0.3, 0.35))
    if s_ == 14: return 0.85
    return 0.0


def band_bloom(c, t, a):
    """warm orange bloom along the band (between the fingertips) + heat shimmer lines rising"""
    if a <= 0.02: return
    x0, y0 = tr("fingL", t); x1, y1 = tr("fingR", t)
    c.drawLine(x0, y0 + 10, x1, y1 + 10, paint(ORANGE, 0.35 * a, stroke=70, blur=40))
    c.drawLine(x0, y0 + 10, x1, y1 + 10, paint("#FFB070", 0.18 * a, stroke=26, blur=14))
    for k in range(5):
        xx = lerp(x0, x1, (k + 0.5) / 5); ph = (t * 0.8 + k * 0.23) % 1.0
        p = skia.Path(); yb = lerp(y0, y1, (k + 0.5) / 5) - 30 - 140 * ph
        p.moveTo(xx, yb)
        for j in range(1, 8):
            p.lineTo(xx + 12 * math.sin(j * 1.3 + t * 7 + k), yb - j * 14)
        c.drawPath(p, paint(WARM, 0.5 * a * math.sin(math.pi * ph), stroke=4))


def pull_arrows(c, t, a, inward=False, colr="#FFFFFF"):
    if a <= 0: return
    x0, y0 = tr("fingL", t); x1, y1 = tr("fingR", t); k = 0.5 + 0.5 * math.sin(t * 8); L = 110
    if not inward:
        arrow(c, x0 - 30, y0, x0 - 30 - L - 15 * k, y0, colr, a, w=9, head=26); arrow(c, x1 + 30, y1, x1 + 30 + L + 15 * k, y1, colr, a, w=9, head=26)
    else:
        arrow(c, x0 - 40 - L - 15 * k, y0, x0 - 40, y0, colr, a, w=9, head=26); arrow(c, x1 + 40 + L + 15 * k, y1, x1 + 40, y1, colr, a, w=9, head=26)


def scene_2d(c, t):
    s_ = seg(t)
    if s_ in BAND_SEGS and s_ not in (1, 4): band_bloom(c, t, heat2d(t) ** 1.5 if s_ != 14 else 0.0)
    if s_ in (0, 1):                                                                 # hook: no labels < 2.0 s
        return
    if s_ == 2:                                                                      # and it gets warm
        a = ka(t, WARMW - 0.05, CUTS[3], 0.08, 0.03)
        tag(c, "WARM", 540, 1430, ORANGE, a, size=64)
        return
    if s_ == 3:                                                                      # it's not friction
        x_, y_ = tr("fingR", t)
        tag(c, "NOT FRICTION", 540, 1430, RED_M, ka(t, FRICW + 0.02, CUTS[4], 0.08, 0.03), size=62)
        return
    if s_ == 4:                                                                      # it's the rubber itself
        tag(c, "THE RUBBER", 540, 1430, ORANGE, ka(t, RUBW - 0.05, CUTS[5], 0.08, 0.05), size=62)
        return
    if s_ == 5:                                                                      # long chains
        x_, y_ = tr("chtop", t)
        lab(c, "long chains", x_, y_, 540, 640, ka(t, CHAINW - 0.05, CUTS[6], 0.12, 0.05), size=56)
        return
    if s_ == 6:                                                                      # all tangled up like spaghetti
        tag(c, "TANGLED", 540, 1430, ORANGE, ka(t, TANGW - 0.05, CUTS[7], 0.08, 0.05), size=64)
        return
    if s_ == 7:                                                                      # when you stretch it
        pull_arrows(c, t, ka(t, STRW - 0.15, CUTS[8], 0.1, 0.05))
        tag(c, "PULL", 540, 1430, "#FFFFFF", ka(t, STRW - 0.05, CUTS[8], 0.08, 0.05), size=62)
        return
    if s_ == 8:                                                                      # the chains pull straight and line up
        xl, yl = tr("chL", t); xr, yr = tr("chR", t)
        a = ka(t, CUTS[8] + 0.05, CUTS[9], 0.12, 0.05); k = 0.5 + 0.5 * math.sin(t * 8)
        xc, yc = tr("chc", t); ya = max(600, yc - 260)
        arrow(c, 300, ya, 140 - 14 * k, ya, "#FFFFFF", a, w=9, head=26)
        arrow(c, 780, ya, 940 + 14 * k, ya, "#FFFFFF", a, w=9, head=26)
        tag(c, "STRAIGHT", 540, 1430, "#FFFFFF", ka(t, STRAIGHTW - 0.05, LINEW - 0.05, 0.08, 0.05), size=62)
        tag(c, "LINED UP", 540, 1430, GREEN, ka(t, LINEW - 0.05, CUTS[9], 0.08, 0.05), size=62)
        return
    if s_ == 9:                                                                      # the energy of your pull
        xc, yc = tr("chc", t); a9 = ka(t, PULLW - 0.3, CUTS[10], 0.2, 0.0)
        c.drawOval(skia.Rect.MakeLTRB(-100, yc - 260, W + 100, yc + 260), paint(ORANGE, 0.18 * a9, blur=110))
        for k in range(7):
            xx = 140 + 130 * k; ph = (t * 0.8 + k * 0.21) % 1.0; yb = yc - 110 - 220 * ph
            p = skia.Path(); p.moveTo(xx, yb)
            for j in range(1, 8): p.lineTo(xx + 12 * math.sin(j * 1.2 + t * 8 + k), yb - j * 15)
            c.drawPath(p, paint(WARM, 0.5 * a9 * math.sin(math.pi * ph), stroke=4))
        tag(c, "YOUR PULL", 540, 1430, "#FFFFFF", ka(t, PULLW - 0.1, CUTS[10], 0.08, 0.05), size=62)
        return
    if s_ == 10:                                                                     # comes out as heat
        a = ka(t, HEATW - 0.05, CUTS[11], 0.08, 0.05)
        xc, yc = tr("chc", t)
        c.drawRect(skia.Rect.MakeWH(W, H), paint(ORANGE, 0.08 * a))
        c.drawOval(skia.Rect.MakeLTRB(-100, yc - 320, W + 100, yc + 320), paint(ORANGE, 0.32 * a, blur=110))
        for k in range(9):
            xx = 100 + 110 * k; ph = (t * 0.9 + k * 0.17) % 1.0; yb = yc - 120 - 260 * ph
            p = skia.Path(); p.moveTo(xx, yb)
            for j in range(1, 9): p.lineTo(xx + 14 * math.sin(j * 1.2 + t * 8 + k), yb - j * 16)
            c.drawPath(p, paint(WARM, 0.7 * a * math.sin(math.pi * ph), stroke=5))
        tag(c, "HEAT", 540, 1430, ORANGE, a, size=70)
        return
    if s_ == 11:                                                                     # let it go
        pull_arrows(c, t, ka(t, LETW - 0.05, CUTS[12], 0.08, 0.05), inward=True, colr=ICE)
        tag(c, "LET GO", 540, 1430, ICE, ka(t, LETW - 0.05, CUTS[12], 0.08, 0.05), size=62)
        return
    if s_ == 12:                                                                     # tangle back, and it feels cool
        tag(c, "TANGLED AGAIN", 540, 1430, "#FFFFFF", ka(t, TBACKW - 0.05, wt(11, 4) - 0.05, 0.08, 0.05), size=58)
        a = ka(t, wt(11, 4) - 0.05, CUTS[13], 0.1, 0.05)
        tag(c, "COOL", 540, 1430, ICE, a, size=66)
        return
    if s_ == 13:                                                                     # try it: stretch one fast
        pull_arrows(c, t, ka(t, FASTW - 0.3, CUTS[14], 0.1, 0.05))
        tag(c, "TRY IT", 540, 1430, GREEN, ka(t, TRYW, CUTS[14], 0.08, 0.05), size=62)
        return
    if s_ == 14:                                                                     # and touch it to your lips
        x_, y_ = tr("lips", t)
        ring(c, x_, y_, t, LIPSW - 0.1, CUTS[15], ORANGE, 80)
        tag(c, "FEEL IT", 540, 1430, ORANGE, ka(t, LIPSW - 0.05, CUTS[15], 0.08, 0.05), size=62)
        return
    if s_ == 15:                                                                     # did you feel it warm up?
        tag(c, "WARM?", 540, 1430, ORANGE, ka(t, FEELW - 0.1, CUTS[16], 0.08, 0.05), size=66)
        return


MASCOT = Mascot([(2.4, "stop"), (CUTS[4], "present"), (CHAINW, "point"), (STRW, "point"), (HEATW, "shield"), (COOLW, "thumbs"),
                 (TRYW, "point"), (WUPW, "point"), (YOUW, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)

ANSWER = "Yes, it got warm!"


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
    fu = skia.Font(TF_SEMI, 34); fx = skia.Font(TF_REG, 52); fb = skia.Font(TF_SEMI, 56)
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
    """the twist: a red marker strike through the boxed "friction" while phrase 2 is on screen"""
    BADW = FRICW
    if not (BADW + 0.03 < t < p0(3) - 0.01): return
    for L in CAPS.layouts:
        ws = [o for o in L["words"] if p0(2) - 1e-6 <= o["w"]["t0"] < p0(3) - 0.05 and o["w"]["kw"]]
        if len(ws) >= 1 and abs(ws[0]["w"]["t0"] - BADW) < 1e-6:
            u = eout(prog(t, BADW + 0.03, 0.18)); x0, x1 = ws[0]["x"] - 14, ws[-1]["x"] + ws[-1]["ww"] + 14; y = ws[0]["y"] - 26
            c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))
            return


NOMASCOT = (0, 1, 2, 5, 6, 8, 9, 10, 12, 14)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    draw_shot(c, t)
    for cu in CUTS[2:]: flash(c, t, cu)
    vignette(c, False)
    ga = 0.9; gh = 600; st = [0, 0.55, 1]
    if t >= CUTS[16]: ga = 0.95; gh = 620; st = [0, 0.7, 1]
    if seg(t) in (6, 14): ga = 0.97; gh = 680; st = [0, 0.72, 1]
    c.drawRect(skia.Rect.MakeWH(W, gh), paint(shader=linear((0, 0), (0, gh), [col("#03070f", ga), col("#03070f", ga * 0.75), col("#03070f", 0)], st)))
    scene_2d(c, t)
    if t >= CTA0:
        debate_sheet(c, t, CTA0, "Did you feel it warm up?", y_top=960)
    if t < CTA0 + 0.1 and seg(t) not in NOMASCOT:
        c.save(); c.translate(540 + 330, 1920); c.scale(0.6, 0.6); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("whoosh", 0.0), ("tick", 0.35), ("tick", 0.75), ("whoosh", A1), ("riser", A1 - 0.3), ("whoosh", CUTS[2]), ("ding", WARMW),
          ("whoosh", CUTS[3]), ("paper", FRICW + 0.03), ("hit", FRICW), ("whoosh", CUTS[4]), ("pop", RUBW), ("whoosh", CUTS[5]),
          ("tick", CHAINW), ("whoosh", CUTS[6]), ("pop", TANGW), ("whoosh", CUTS[7]), ("hit", STRW), ("whoosh", CUTS[8]),
          ("ding", STRAIGHTW), ("pop", LINEW), ("whoosh", CUTS[9]), ("tick", PULLW), ("whoosh", CUTS[10]), ("hit", HEATW),
          ("whoosh", CUTS[11]), ("pop", LETW + 0.05), ("whoosh", CUTS[12]), ("ding", COOLW), ("whoosh", CUTS[13]), ("hit", FASTW),
          ("whoosh", CUTS[14]), ("pop", LIPSW), ("whoosh", CUTS[15]), ("ding", WUPW),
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
