"""D33 — Why onions make you cry. STYLE BIBLE build (same kit as D22-D32). Kitchen tip, not a health row.
Hook = 3 shots by 3.0 s: a chef's knife rocking through a half onion (rings to camera) with glowing green gas spraying up
(0-1.26 s) -> tilt up: the gas stream rises into a porcelain face leaning over the board (1.26-2.1 s) -> macro of the eye: gas
specks landing on the cornea (2.1-2.8 s). Twist: red strike on "smell" + red X on the nose, DEFENSE tag on the whole onion.
Inside: push into the rings -> a macro slab of glassy onion cells, each keeping a blue bubble (chemical 2) and yellow drops
(chemical 1) LOCKED APART; a giant blade drops through, cells shatter, the two MIX and boil up as green gas (signature); the
plume drifts up to the face; nerve lines light up on the eye, the white turns pink, tears pool and a drop rolls; a tear runs
down the porcelain cheek; SHARP KNIFE hero stroke; one thin clean cut breaks only one column of cells = less gas.
Ending: GOGGLES? / JUST CRY? -> mock Instagram comment sheet (no loop). Mascot "Bolt" (small, right corner).
Captions = BibleCaptions. Voice: free Chatterbox "Liam" (owner 2026-12-20).
Sources (checked 2026-12-29): Live Science "Why does slicing onions make you cry?"; RSC Education "Magnificent molecules:
propanethial-S-oxide"; Library of Congress Everyday Mysteries "Why does chopping an onion make you cry?"; Houston Methodist
blog (2021). No studies on screen.
"""
import math, sys, os, json, subprocess, bisect, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#EF4444"; GREEN = "#22C55E"; BLUE = "#3B9BFF"; CYAN = "#38BDF8"; ORANGE = "#FB923C"; YEL = "#FACC15"
GAS = "#A3E635"; ICE = "#9AD7FF"
BG = "#05070F"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# cut times: same as shot.py
B0 = wt(0, 3) - 0.05; C0 = wt(1, 1) - 0.06; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = wt(4, 2) - 0.06
H0 = p0(6) - 0.08; I0 = p0(7) - 0.06; J0 = p0(8) - 0.08; K0 = p0(9) - 0.06; L0 = p0(10) - 0.08; M0 = p0(11) - 0.06
N0 = p0(12) + 0.02; O0 = p0(13) - 0.06; P0 = p0(14) - 0.08
GASW = kw(0); EYESW = wt(1, 2); SMELLW = kw(2); DEFW = kw(3); CELLW = wt(4, 2); TWOW = wt(4, 4); CHEMW = wt(4, 5); APARTW = kw(5)
KNIFEW = wt(6, 1); BREAKW = kw(6); MIXW = wt(7, 2); STINGW = wt(7, 5); GAS2W = kw(7); DRIFTW = wt(8, 1); UPW = wt(8, 2)
HITSW = wt(9, 1); NERVEW = kw(9); EYES2W = wt(9, 6); TEARW = kw(10); WASHW = wt(11, 1); SHARPW = kw(12); KNIFE2W = wt(12, 4)
FEWW = wt(13, 0); LESSW = wt(13, 3); GAS3W = kw(13); GOGW = wt(14, 0); CRYW = kw(14); YOUW = wt(14, 6); CTA0 = p0(15) + 0.05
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
ZOOM.update({12: (0.06, 540, 1000), 0: (0.08, 540, 1050), 2: (0.1, 540, 960), 5: (0.12, 540, 960), 8: (0.06, 540, 900), 11: (0.08, 540, 1100)})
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


def haze(c, t, x, y, a, spread=140, n=8, seed=1, rise=260):
    """soft green gas puffs rising (2D volume over the Blender specks)"""
    if a <= 0.02: return
    rnd = random.Random(seed)
    for k in range(n):
        ph = (t * (0.35 + 0.2 * rnd.random()) + rnd.random()) % 1.0
        r = (40 + 70 * ph)
        px = x + rnd.uniform(-spread, spread) * (0.4 + ph) + 30 * math.sin(t * 1.8 + k)
        py = y - rise * ph
        c.drawCircle(px, py, r, paint(GAS, 0.13 * a * math.sin(math.pi * ph), blur=r * 0.6))


def shield(c, x, y, s, a, colr=YEL):
    if a <= 0: return
    p = skia.Path(); p.moveTo(x, y - s); p.lineTo(x + s * 0.8, y - s * 0.65); p.lineTo(x + s * 0.7, y + s * 0.2)
    p.quadTo(x + s * 0.45, y + s * 0.75, x, y + s); p.quadTo(x - s * 0.45, y + s * 0.75, x - s * 0.7, y + s * 0.2)
    p.lineTo(x - s * 0.8, y - s * 0.65); p.close()
    c.drawPath(p, paint(colr, 0.35 * a, blur=18)); c.drawPath(p, paint("#111114", 0.9 * a)); c.drawPath(p, paint(colr, a, stroke=7))
    c.drawLine(x - s * 0.3, y, x - s * 0.05, y + s * 0.28, paint(colr, a, stroke=9)); c.drawLine(x - s * 0.05, y + s * 0.28, x + s * 0.38, y - s * 0.25, paint(colr, a, stroke=9))


def gas_dot(c, x, y, r, a, colr):
    if a <= 0: return
    c.drawCircle(x, y, r * 1.8, paint(colr, 0.35 * a, blur=r)); c.drawCircle(x, y, r, paint(colr, a))


def mix_card(c, t, t0, t1, x=540, y=1250):
    """inset: yellow drop + blue drop slide together -> one green gas puff"""
    a = ka(t, t0, t1, 0.1, 0.1)
    if a <= 0: return
    w_, h_ = 720, 230
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w_ / 2, y - h_ / 2, w_, h_), 30, 30)
    c.drawRRect(r, paint("#000000", 0.5 * a, blur=24)); c.drawRRect(r, paint("#0E1118", 0.95 * a)); c.drawRRect(r, paint(GAS, 0.7 * a, stroke=4))
    m = eio(prog(t, t0 + 0.35, 0.4))
    a1 = eout(prog(t, t0, 0.2)); a2 = eout(prog(t, t0 + 0.15, 0.2))
    gas_dot(c, x - 280, y, 34, a * a1, YEL); gas_dot(c, x - 60, y, 34, a * a2, BLUE)
    f = skia.Font(TF_BLACK, 60); c.drawString("+", x - 188, y + 22, f, paint("#FFFFFF", a * a2))
    f = skia.Font(TF_BLACK, 70); c.drawString("=", x + 40, y + 24, f, paint("#FFFFFF", a * m))
    for k in range(5):
        ang = t * 2 + k * 1.3; gas_dot(c, x + 200 + 40 * math.cos(ang), y + 30 * math.sin(ang * 1.3), 16 + 6 * k % 3, a * m, GAS)
    c.drawString("GAS", x + 150, y + 100, skia.Font(TF_BLACK, 40), paint(GAS, a * m))


def nerve_zap(c, x, y, t, a):
    """little electric zigzags around a point (nerve firing)"""
    if a <= 0: return
    rnd = random.Random(int(t * 12))
    for k in range(5):
        ang = 2 * math.pi * k / 5 + rnd.uniform(-0.3, 0.3); r0 = 60; r1 = 120 + 30 * rnd.random()
        pts = [(x + r0 * math.cos(ang), y + r0 * math.sin(ang))]
        for j in range(1, 4):
            rr = lerp(r0, r1, j / 3); aa = ang + (0.18 if j % 2 else -0.18)
            pts.append((x + rr * math.cos(aa), y + rr * math.sin(aa)))
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]: p.lineTo(*q)
        c.drawPath(p, paint(YEL, 0.4 * a, stroke=14, blur=8)); c.drawPath(p, paint(YEL, a, stroke=5))


def blade_glint(c, t, t0, x, y, a):
    u = prog(t, t0, 0.5)
    if not (0 < u < 1) or a <= 0: return
    s = 70 * math.sin(math.pi * u)
    sparkle(c, x, y, s, a)


def water_drop(c, x, y, r, a, trail_from=None):
    """a glossy tear (2D accent over the Blender drop, which is hard to see on white porcelain)"""
    if a <= 0: return
    if trail_from is not None:
        c.drawLine(trail_from[0], trail_from[1], x, y - r, paint("#BFE6FF", 0.22 * a, stroke=r * 0.4, blur=4))
    p = skia.Path(); p.moveTo(x, y - r * 1.9); p.cubicTo(x + r * 0.55, y - r * 0.9, x + r, y - r * 0.4, x + r, y + r * 0.15)
    p.cubicTo(x + r, y + r * 0.75, x + r * 0.55, y + r, x, y + r); p.cubicTo(x - r * 0.55, y + r, x - r, y + r * 0.75, x - r, y + r * 0.15)
    p.cubicTo(x - r, y - r * 0.4, x - r * 0.55, y - r * 0.9, x, y - r * 1.9); p.close()
    c.drawPath(p, paint(CYAN, 0.35 * a, blur=r * 0.6)); c.drawPath(p, paint("#9FD8FF", 0.75 * a)); c.drawPath(p, paint("#FFFFFF", 0.9 * a, stroke=3))
    c.drawCircle(x - r * 0.35, y - r * 0.1, r * 0.22, paint("#FFFFFF", 0.95 * a))


def scene_2d(c, t):
    s_ = seg(t)
    if s_ == 0:                                                                      # hook A: knife + gas (no labels < 2.0 s)
        x_, y_ = tr("cut", t); haze(c, t, x_ + 20, y_ - 40, 1.3, 130, 12, 1, 360)
        return
    if s_ == 1:                                                                      # hook B: gas rises into the face
        x_, y_ = tr("gasmid", t); haze(c, t, x_, y_ + 60, 0.8, 110, 8, 2, 260)
        if t >= 2.0:
            ex, ey = tr("eyeR", t); ring(c, ex, ey, t, 2.0, C0 + 0.05, RED_M, 46)
        return
    if s_ == 2:                                                                      # hook C: eye macro, gas lands
        x_, y_ = tr("meye", t)
        ring(c, x_, y_, t, C0 + 0.05, D0, RED_M, 300)
        return
    if s_ == 3:                                                                      # it's not the smell
        x_, y_ = tr("nose", t); red_x(c, x_, y_, 70, t, SMELLW - 0.02)
        tag(c, "NOT THE SMELL", 540, 1440, RED_M, ka(t, SMELLW + 0.02, E0, 0.08, 0.03), size=62)
        return
    if s_ == 4:                                                                      # it's the onion's defense
        x_, y_ = tr("whole", t)
        a = ka(t, DEFW - 0.1, F0, 0.12, 0.05)
        shield(c, 540, 1250, 90 * (0.85 + 0.15 * eback(prog(t, DEFW - 0.1, 0.35))), a)
        tag(c, "DEFENSE", 540, 1450, YEL, a, size=62)
        return
    if s_ == 5:                                                                      # push into the rings
        x_, y_ = tr("rings", t)
        lab(c, "layers of tiny cells", x_, y_, x_ - 60, y_ + 330, ka(t, F0 + 0.03, G0, 0.1, 0.03), size=50)
        return
    if s_ == 6:                                                                      # two chemicals, locked apart
        x1, y1 = tr("cyel", t); x2, y2 = tr("cblue", t); x3, y3 = tr("cwall", t)
        lab(c, "chemical 1", x1, y1, x1 + 60, 600, ka(t, TWOW - 0.1, H0, 0.12, 0.05), size=48)
        lab(c, "chemical 2", x2, y2, x2 - 40, 1360, ka(t, CHEMW - 0.05, H0, 0.12, 0.05), size=48)
        tag(c, "LOCKED APART", 540, 1460, CYAN, ka(t, APARTW - 0.1, H0, 0.08, 0.05), size=60)
        return
    if s_ == 7:                                                                      # your knife breaks the cells
        x_, y_ = tr("ccut", t)
        flash(c, t, BREAKW, 0.15, 0.35)
        tag(c, "CELLS BREAK", 540, 1460, RED_M, ka(t, BREAKW - 0.05, I0, 0.08, 0.05), size=62)
        return
    if s_ == 8:                                                                      # signature: they mix into a stinging gas
        x_, y_ = tr("cgas", t); haze(c, t, x_, y_ + 250, eio(prog(t, MIXW - 0.1, 0.6)), 160, 10, 5, 420)
        mix_card(c, t, MIXW - 0.15, STINGW - 0.05, y=1300)
        tag(c, "STINGING GAS", 540, 1460, GAS, ka(t, STINGW - 0.05, J0, 0.08, 0.05), size=62)
        return
    if s_ == 9:                                                                      # it drifts up
        x_, y_ = tr("gasmid", t); haze(c, t, x_, y_ + 120, 1.0, 140, 10, 7, 360)
        cx, cy = tr("cut", t); ex, ey = tr("eyeR", t)
        arrow(c, cx + 60, cy - 60, lerp(cx + 60, ex + 40, eout(prog(t, DRIFTW, 0.5))), lerp(cy - 60, ey + 80, eout(prog(t, DRIFTW, 0.5))), GAS, ka(t, DRIFTW - 0.05, K0, 0.1, 0.03), w=9)
        return
    if s_ == 10:                                                                     # hits the nerves in your eyes
        x_, y_ = tr("mnerve", t); xe, ye = tr("meye", t)
        lab(c, "nerves", x_, y_, x_ + 40, 600, ka(t, NERVEW - 0.1, L0, 0.12, 0.05), size=54)
        nerve_zap(c, x_, y_, t, ka(t, NERVEW, L0, 0.05, 0.05) * (0.6 + 0.4 * math.sin(t * 20)))
        tag(c, "STING!", 540, 1460, YEL, ka(t, NERVEW + 0.1, L0, 0.08, 0.05), size=64)
        return
    if s_ == 11:                                                                     # so your eyes make tears
        x_, y_ = tr("mtear", t)
        lab(c, "tears", x_, y_, x_ + 160, y_ + 260, ka(t, TEARW - 0.1, M0, 0.12, 0.05), size=56)
        if t > L0 + 0.6:
            dx, dy = tr("mdrop", t); water_drop(c, dx, dy, 34, ka(t, L0 + 0.6, M0, 0.1, 0.03), (x_, y_))
        return
    if s_ == 12:                                                                     # to wash it away
        x_, y_ = tr("meye", t)
        u = eio(prog(t, M0 + 0.05, 0.9))                                         # a tear sheen sweeping down over the eye
        sy = lerp(y_ - 380, y_ + 520, u); a = ka(t, M0, N0, 0.08, 0.05) * (1 - 0.6 * u)
        c.drawRect(skia.Rect.MakeXYWH(0, sy - 70, W, 140), paint("#BFE6FF", 0.16 * a, blur=40))
        c.drawLine(80, sy, 1000, sy + 30, paint("#FFFFFF", 0.35 * a, stroke=4, blur=3))
        tag(c, "WASHED AWAY", 540, 1460, CYAN, ka(t, WASHW - 0.1, N0, 0.08, 0.05), size=62)
        return
    if s_ == 13:                                                                     # use a really sharp knife
        x_, y_ = tr("knife", t)
        blade_glint(c, t, SHARPW - 0.1, x_, y_, 1.0)
        tag(c, "SHARP KNIFE", 540, 1460, CYAN, ka(t, SHARPW - 0.05, O0, 0.08, 0.05), size=62)
        return
    if s_ == 14:                                                                     # fewer broken cells, less gas
        x_, y_ = tr("ccut", t)
        tag(c, "FEWER BROKEN CELLS", 540, 1330, CYAN, ka(t, FEWW - 0.05, P0, 0.08, 0.05), size=54)
        tag(c, "LESS GAS", 540, 1470, GAS, ka(t, LESSW - 0.05, P0, 0.08, 0.05), size=60)
        check(c, 540 + 290, 1460, ka(t, GAS3W, P0, 0.1, 0.05), 40)
        return
    a1 = eout(prog(t, GOGW - 0.05, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25))
    a2 = eout(prog(t, CRYW - 0.15, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25))
    x_, y_ = tr("gasmid", t); haze(c, t, x_, y_ + 100, 0.6, 120, 7, 9, 260)
    tag(c, "GOGGLES?", 540, 1300, CYAN, a1, size=66); tag(c, "JUST CRY?", 540, 1450, GAS, a2, size=66)


def flash(c, t, t0, d=0.12, a=0.2):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", a * (1 - u)))


MASCOT = Mascot([(4.0, "present"), (DEFW, "shield"), (CELLW, "point"), (BREAKW, "wow"), (STINGW, "stop"), (NERVEW, "wow"),
                 (TEARW, "shield"), (SHARPW, "point"), (GAS3W, "thumbs"), (GOGW, "point"), (YOUW, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)

ANSWER = "Goggles, no more tears"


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
    """the twist: a red marker strike through the boxed "smell." while line 2a is on screen"""
    if not (SMELLW + 0.03 < t < p0(3) - 0.01): return
    for L in CAPS.layouts:
        ws = [o for o in L["words"] if p0(2) - 1e-6 <= o["w"]["t0"] < p0(3) - 0.05 and o["w"]["kw"]]
        if len(ws) >= 1 and abs(ws[0]["w"]["t0"] - SMELLW) < 1e-6:
            u = eout(prog(t, SMELLW + 0.03, 0.18)); x0, x1 = ws[0]["x"] - 14, ws[-1]["x"] + ws[-1]["ww"] + 14; y = ws[0]["y"] - 26
            c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))
            return


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    draw_shot(c, t)
    for cu in CUTS[2:]: flash(c, t, cu)
    vignette(c, False)
    ga = 0.97; gh = 620 if t < B0 else 700
    st = [0, 0.62, 1]
    if t >= P0: ga = 1.0; gh = 640; st = [0, 0.8, 1]
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, gh), paint(shader=linear((0, 0), (0, gh), [col("#03070f", ga), col("#03070f", ga * 0.9), col("#03070f", 0)], st)))
    scene_2d(c, t)
    if t >= CTA0:
        debate_sheet(c, t, CTA0, "Goggles or just cry?", y_top=960)
    if t < CTA0 + 0.1 and seg(t) not in (2, 6, 7, 8, 10, 11, 12, 14):
        c.save(); c.translate(540 + 330, 1920); c.scale(0.6, 0.6); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("whoosh", 0.0), ("tick", 0.35), ("tick", 1.25), ("whoosh", B0), ("riser", B0 - 0.3), ("ding", GASW), ("whoosh", C0),
          ("pop", EYESW), ("whoosh", D0), ("paper", SMELLW + 0.03), ("hit", SMELLW), ("whoosh", E0), ("ding", DEFW),
          ("whoosh", F0), ("whoosh", G0), ("pop", TWOW), ("pop", CHEMW), ("tick", APARTW), ("whoosh", H0), ("hit", BREAKW),
          ("whoosh", I0), ("pop", MIXW), ("ding", STINGW), ("whoosh", J0), ("tick", DRIFTW), ("whoosh", K0), ("hit", NERVEW),
          ("whoosh", L0), ("pop", TEARW), ("whoosh", M0), ("tick", WASHW), ("whoosh", N0), ("ding", SHARPW), ("whoosh", O0),
          ("pop", FEWW), ("ding", GAS3W), ("whoosh", P0), ("pop", GOGW), ("pop", CRYW),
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
