"""D35 — Why car windows fog up in winter. STYLE BIBLE build (same kit as D22-D34). Car tip, not a health row.
Hook = 3 shots by 3.0 s: outside, the porcelain driver behind the windshield breathing out, fog blooming over the glass from
the mouth (0-1.5 s) -> inside, the whole fogged windshield with a clear line wiped through it (1.5-2.3 s) -> outside on the hood,
fog behind the glass (red strike on "outside", NOT OUTSIDE). Inside: breath puff + lips macro; big warm breath cloud full of
tiny water specks; outside: snow on the glass, frost creeping in from the edges; signature = a cut-away slab of the windshield:
warm air + water specks drift in, cool and slow at the cold glass, gather and bead into glossy droplets. Fix: defrost vent
glows, air streams rise up the glass and the fog clears from the bottom up. Ending: WIPE? / BLAST? -> mock comment sheet.
Mascot "Bolt" (small, right corner). Captions = BibleCaptions. Voice: free Chatterbox "Liam" (owner 2026-12-20).
Sources (checked 2026-12-31): Cars.com "Why Do My Car's Windows Fog Up?"; AAA Club Alliance "The Best Ways To Defog Your
Vehicle's Windows"; Consumer Reports "How to Clear Up a Foggy Car Windshield"; UIUC Physics Van Q&A 1511.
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
B0 = wt(1, 3) - 0.05; C0 = p0(2) - 0.06; D0 = p0(3) - 0.06; E0 = p0(4) - 0.08; F0 = p0(5) - 0.06; G0 = p0(6) - 0.08
H0 = p0(7) - 0.06; I0 = p0(8) - 0.08; J0 = p0(9) - 0.06; K0 = p0(10) - 0.08; L0 = p0(11) - 0.06; M0 = p0(12) - 0.08
N0 = p0(13) - 0.06; O0 = p0(14) - 0.08; P0 = p0(15) - 0.06
BREATHW = kw(0); OUTW = kw(2); WATW = kw(3); LETW = wt(4, 3); WARMW = wt(5, 1); WATER2 = kw(5); ICEW = kw(6); AIROUT = wt(7, 2)
TOUCHW = wt(8, 4); COOLW = wt(9, 2); FASTW = kw(9); HOLDW = wt(10, 3); TINYW = wt(11, 4); DROPW = kw(11); ACW = kw(12)
HEATW = wt(12, 5); DRYW = wt(13, 1); WIPEW = wt(14, 0); BLASTW = wt(14, 3); YOUW = wt(15, 2)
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


ZOOM = {k: (0.06, 540, 960) for k in range(16)}
ZOOM.update({0: (0.08, 540, 1000), 4: (0.1, 540, 960), 9: (0.16, 700, 960), 11: (0.1, 540, 960), 13: (0.06, 540, 960)})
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


def scene_2d(c, t):
    s_ = seg(t)
    if s_ in (0, 1):                                                                 # hook: the fog itself (no labels < 2.0 s)
        return
    if s_ == 2:                                                                      # it's not coming from outside
        x_, y_ = tr("glass", t)
        tag(c, "NOT OUTSIDE", 540, 1450, RED_M, ka(t, OUTW + 0.02, D0, 0.08, 0.03), size=62)
        lab(c, "fog is on the inside", x_, y_, 540, 700, ka(t, OUTW + 0.05, D0, 0.08, 0.03), size=58)
        return
    if s_ == 3:                                                                      # it's the water in your breath
        x_, y_ = tr("mouth", t); x_ += 230; y_ -= 40
        lab(c, "your breath", x_, y_, x_ + 60, 1330, ka(t, D0 + 0.15, E0, 0.12, 0.05), size=52)
        tag(c, "WATER", 540, 640, CYAN, ka(t, WATW - 0.05, E0, 0.08, 0.05), size=62)
        aw = ka(t, WATW - 0.05, E0, 0.15, 0.05)
        rr = random.Random(4)
        for k in range(26):                                                         # tiny water specks in the breath
            ang = rr.uniform(0, 6.283) + t * rr.uniform(0.5, 1.5); d = rr.uniform(20, 150) * (0.6 + 0.4 * aw)
            px, py = x_ + d * math.cos(ang), y_ + 0.8 * d * math.sin(ang)
            c.drawCircle(px, py, 18, paint(CYAN, 0.45 * aw, blur=10)); c.drawCircle(px, py, 9, paint("#BFEAFF", 1.0 * aw))
        return
    if s_ == 4:                                                                      # every breath you let out
        x_, y_ = tr("mouth", t)
        lab(c, "water inside", x_ + 600, y_ - 170, x_ + 260, 1330, ka(t, E0 + 0.1, F0, 0.12, 0.05), size=52)
        ring(c, x_, y_, t, LETW - 0.1, F0, WARM, 70)
        return
    if s_ == 5:                                                                      # is warm and full of water
        x_, y_ = tr("cloud", t); xs, ys = tr("bspeck", t)
        tag(c, "WARM", 540, 640, WARM, ka(t, WARMW - 0.05, G0, 0.08, 0.05), size=62)
        lab(c, "tiny bits of water", xs, ys, 540, 1340, ka(t, WATER2 - 0.05, G0, 0.12, 0.05), size=50)
        return
    if s_ == 6:                                                                      # in winter, the glass is ice cold
        x_, y_ = tr("glass", t)
        a = ka(t, ICEW - 0.1, H0, 0.12, 0.05)
        snowflake(c, 190, 1300, 52, a)
        tag(c, "ICE COLD", 540, 1450, ICE, a, size=62)
        return
    if s_ == 7:                                                                      # from the air outside
        x_, y_ = tr("gcornerL", t)
        a = ka(t, AIROUT - 0.1, I0, 0.12, 0.05); k = 0.5 + 0.5 * math.sin(t * 6)
        for j, yy in enumerate((700, 860, 1020)):                                    # cold wind arrows hitting the glass
            arrow(c, 980 - 30 * k, yy, 760 - 30 * k, yy + 40, ICE, a, w=9, head=24)
        tag(c, "COLD AIR OUTSIDE", 540, 1450, ICE, a, size=56)
        return
    if s_ == 8:                                                                      # when your warm breath touches it
        xw, yw = tr("warm", t); xg, yg = tr("slab", t); xo, yo = tr("slabout", t)
        lab(c, "warm breath", xw, yw, 260, 640, ka(t, I0 + 0.15, J0, 0.12, 0.05), size=58)
        lab(c, "glass", xg, yg + 150, xg + 60, 1180, ka(t, TOUCHW - 0.4, J0, 0.12, 0.05), size=58)
        tag(c, "COLD", 850, 1330, ICE, ka(t, TOUCHW - 0.1, J0, 0.1, 0.05), size=60)
        return
    if s_ == 9:                                                                      # the air cools down fast
        xg, yg = tr("slab", t)
        a = ka(t, COOLW - 0.1, K0, 0.12, 0.05)
        for j, yy in enumerate((760, 960, 1160)):
            arrow(c, xg - 330, yy, xg - 120, yy, CYAN, a * 0.9, w=8, head=22)
        tag(c, "COOLS FAST", 540, 1450, CYAN, ka(t, COOLW - 0.05, K0 + 0.1, 0.08, 0.05), size=62)
        return
    if s_ == 10:                                                                     # cold air can't hold as much water
        xg, yg = tr("slab", t)
        tag(c, "CAN'T HOLD IT", 540, 1450, CYAN, ka(t, HOLDW - 0.05, L0, 0.08, 0.05), size=62)
        return
    if s_ == 11:                                                                     # so it turns into tiny droplets
        x_, y_ = tr("drop", t)
        lab(c, "droplets", x_, y_, x_ - 120, 1330, ka(t, DROPW - 0.05, M0, 0.12, 0.05), size=54)
        tag(c, "= FOG", 540, 640, "#FFFFFF", ka(t, DROPW + 0.5, M0, 0.08, 0.05), size=62)
        return
    if s_ == 12:                                                                     # run the AC with the heat
        x_, y_ = tr("vent", t)
        ring(c, x_, y_, t, ACW - 0.1, N0, CYAN, 90)
        tag(c, "A/C + HEAT", 540, 1450, CYAN, ka(t, ACW - 0.05, N0, 0.08, 0.05), size=62)
        return
    if s_ == 13:                                                                     # it dries the air out
        tag(c, "DRY AIR", 540, 1450, GREEN, ka(t, DRYW - 0.05, O0, 0.08, 0.05), size=62)
        check(c, 540, 1300, ka(t, DRYW + 0.3, O0, 0.1, 0.05), r=44)
        return
    if s_ == 14:                                                                     # wipe it or blast the air?
        a1 = ka(t, WIPEW - 0.05, P0, 0.08, 0.05); a2 = ka(t, BLASTW - 0.05, P0, 0.08, 0.05)
        tag(c, "WIPE?", 300, 1380, "#FFFFFF", a1, size=62); tag(c, "BLAST?", 780, 1380, CYAN, a2, size=62)
        return


def glow(c, x, y, a, r=140):
    if a <= 0: return
    c.drawCircle(x, y, r, paint("#EAF6FF", 0.30 * a, blur=r * 0.55))
    c.drawCircle(x, y, r * 0.55, paint("#FFFFFF", 0.22 * a, blur=r * 0.35))


MASCOT = Mascot([(2.4, "stop"), (D0, "present"), (WARMW, "point"), (ICEW, "shield"), (AIROUT, "point"), (ACW, "point"),
                 (DRYW, "thumbs"), (WIPEW, "point"), (YOUW, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)

ANSWER = "Blast the air, every time"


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


def flash(c, t, t0, d=0.12, a=0.2):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", a * (1 - u)))


def caption_strike(c, t):
    """the twist: a red marker strike through the boxed "outside" while line 2a is on screen"""
    BADW = OUTW
    if not (BADW + 0.03 < t < p0(3) - 0.01): return
    for L in CAPS.layouts:
        ws = [o for o in L["words"] if p0(2) - 1e-6 <= o["w"]["t0"] < p0(3) - 0.05 and o["w"]["kw"]]
        if len(ws) >= 1 and abs(ws[0]["w"]["t0"] - BADW) < 1e-6:
            u = eout(prog(t, BADW + 0.03, 0.18)); x0, x1 = ws[0]["x"] - 14, ws[-1]["x"] + ws[-1]["ww"] + 14; y = ws[0]["y"] - 26
            c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))
            return


NOMASCOT = (0, 1, 4, 6, 7, 8, 9, 10, 11)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    draw_shot(c, t)
    for cu in CUTS[2:]: flash(c, t, cu)
    vignette(c, False)
    ga = 0.9; gh = 600
    st = [0, 0.55, 1]
    if t >= P0: ga = 0.95; gh = 620; st = [0, 0.7, 1]
    c.drawRect(skia.Rect.MakeWH(W, gh), paint(shader=linear((0, 0), (0, gh), [col("#03070f", ga), col("#03070f", ga * 0.75), col("#03070f", 0)], st)))
    scene_2d(c, t)
    if t >= CTA0:
        debate_sheet(c, t, CTA0, "Wipe it or blast the air?", y_top=960)
    if t < CTA0 + 0.1 and seg(t) not in NOMASCOT:
        c.save(); c.translate(540 + 330, 1920); c.scale(0.6, 0.6); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("whoosh", 0.0), ("tick", 0.4), ("tick", 1.0), ("whoosh", B0), ("riser", B0 - 0.3), ("whoosh", C0), ("paper", OUTW + 0.03),
          ("hit", OUTW), ("whoosh", D0), ("ding", WATW), ("whoosh", E0), ("pop", LETW), ("whoosh", F0), ("tick", WARMW),
          ("pop", WATER2), ("whoosh", G0), ("ding", ICEW), ("whoosh", H0), ("tick", AIROUT), ("whoosh", I0), ("pop", TOUCHW),
          ("whoosh", J0), ("hit", FASTW), ("whoosh", K0), ("tick", HOLDW), ("whoosh", L0), ("pop", DROPW), ("ding", DROPW + 0.5),
          ("whoosh", M0), ("ding", ACW), ("whoosh", N0), ("hit", DRYW), ("whoosh", O0), ("pop", WIPEW), ("pop", BLASTW),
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
