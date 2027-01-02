"""D37 — Why ice cracks in your drink. STYLE BIBLE build (same kit as D22-D36). Not a health row.
Hook = 3 shots by 3.0 s: wide, an ice cube already falling into a glass of amber iced drink (splash) -> close on the floating
cube as silvery crack sheets shoot through it ("cracks") -> inside the drink, fizz rising past the cube (twist: red strike on
"fizz", NOT THE FIZZ). Plain water glass: a cube drops in and cracks too. Giant frosty cube + -18°C. Cut-away of a giant cube:
a warm orange rim creeps in from the outside, the rim grows (arrows out) while the blue frozen core stays the same size
(dashed box), tension arrows, a crack line races down the middle and the two halves SNAP apart (signature) with ice chips.
Tip: a tray of wet cubes, TRAY FIRST. Ending: mock comment sheet. Mascot "Bolt" (small, right corner). Captions = BibleCaptions.
Voice: free Chatterbox (owner 2026-12-20).
Sources (checked 2027-01-02): UIUC Physics Van Q&A 2679 "Ice Crackling in a Beverage"; BBC Science Focus "Why do ice cubes
crack when you put them in water?"; The Week "Why does ice crack in your drink?"; Mental Floss "Why does ice make that
crackling sound when you pour liquid over it?".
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
CUTS = tuple([0.0] + [p0(i) - 0.06 for i in range(1, 16)])
NS = len(CUTS)
CRACKW = kw(1); FIZZW = kw(2); WATERW = kw(3); FREEZW = wt(4, 0); EIGHTW = kw(5); WARMSW = wt(6, 2); OUTW = kw(6)
GROWW = kw(7); INW = wt(8, 2); FROZW = kw(8); SAMEW = wt(9, 3); PULLW = wt(10, 2); INSW = wt(10, 5); UNTILW = wt(11, 0)
SNAP = kw(11) - 0.03; CRACKW2 = wt(11, 6); QUIETW = wt(12, 2); TRAYW = kw(13); FIRSTW = wt(13, 8); TOOW = wt(14, 4); YOUW = wt(15, 0)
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
ZOOM.update({0: (0.07, 540, 960), 1: (0.08, 540, 960), 2: (0.06, 540, 960), 5: (0.1, 540, 960), 8: (0.12, 540, 930), 9: (0.1, 540, 930), 10: (0.08, 540, 930), 12: (0.07, 540, 900)})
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



def edge_arrows(c, t, a, inward, colr, L=90, g0=30):
    """arrows on the four sides of the giant cube's cut face: inward (warmth coming in) or outward (growing)"""
    if a <= 0: return
    xl, yl = tr("bl", t); xr, yr = tr("br", t); xt, yt = tr("btop", t); xb, yb = tr("bbot", t)
    k = 0.5 + 0.5 * math.sin(t * 7); g = g0 + 12 * k
    pts = [((xl - g, yl), (-1, 0)), ((xr + g, yr), (1, 0)), ((xt, yt - g), (0, -1)), ((xb, yb + g), (0, 1))]
    for (x, y), (dx, dy) in pts:
        if inward: arrow(c, x + dx * L, y + dy * L, x, y, colr, a, w=10, head=26)
        else: arrow(c, x, y, x + dx * L, y + dy * L, colr, a, w=10, head=26)


def core_box(t, k=0.7):
    xc, yc = tr("bc", t); xl, _ = tr("bl", t); xt, yt = tr("btop", t)
    hw = abs(xc - xl) * k; hh = abs(yc - yt) * k
    return xc, yc, hw, hh


def dashed_rect(c, x, y, hw, hh, colr, a, w=6):
    if a <= 0: return
    r = skia.Rect.MakeLTRB(x - hw, y - hh, x + hw, y + hh); ph = (time_phase[0] * 60) % 42
    q = paint("#0B1220", 0.8 * a, stroke=w + 6); q.setPathEffect(skia.DashPathEffect.Make([26, 16], ph)); c.drawRect(r, q)
    p = paint(colr, a, stroke=w); p.setPathEffect(skia.DashPathEffect.Make([26, 16], ph)); c.drawRect(r, p)
time_phase = [0.0]


def crack_line(c, t, t0, t1, a=1.0):
    """a jagged white crack racing down the middle of the cut face"""
    u = prog(t, t0, t1 - t0)
    if u <= 0 or a <= 0: return
    xt, yt = tr("btop", t); xb, yb = tr("bbot", t); rr = random.Random(7)
    pts = [(xt, yt)]
    n = 12
    for k in range(1, n):
        f = k / n; pts.append((lerp(xt, xb, f) + rr.uniform(-22, 22), lerp(yt, yb, f)))
    pts.append((xb, yb))
    m = max(1, int(u * n) + 1)
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:m + 1]: p.lineTo(*q)
    if m < len(pts) - 1:
        fr = u * n - int(u * n); q0, q1 = pts[m], pts[min(m + 1, len(pts) - 1)]
        p.lineTo(lerp(q0[0], q1[0], fr), lerp(q0[1], q1[1], fr))
    c.drawPath(p, paint("#BFE7FF", 0.7 * a, stroke=22, blur=14)); c.drawPath(p, paint("#FFFFFF", a, stroke=7))


def tension_arrows(c, t, a):
    """red arrows from the core's edges out toward the rim: the outside pulling on the inside"""
    if a <= 0: return
    xc, yc, hw, hh = core_box(t); k = 0.5 + 0.5 * math.sin(t * 10); L = 70 + 14 * k
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        x0 = xc + dx * hw * 0.75; y0 = yc + dy * hh * 0.75
        arrow(c, x0, y0, x0 + dx * L, y0 + dy * L, RED_M, a, w=10, head=24)


def big_temp(c, t, t0, t1):
    a = ka(t, t0, t1, 0.08, 0.05)
    if a <= 0: return
    u = eout(prog(t, t0, 0.3)); f = skia.Font(TF_BLACK, 150); txt = "-18°C"; w = f.measureText(txt)
    y = 1440; c.save(); c.translate(540, y); s = 0.85 + 0.15 * u; c.scale(s, s)
    c.drawString(txt, -w / 2, 0, f, paint(ICE, 0.55 * a, blur=22)); c.drawString(txt, -w / 2, 0, f, paint("#FFFFFF", a))
    c.restore()
    snowflake(c, 540 - w / 2 - 70, y - 52, 40, a, ICE); snowflake(c, 540 + w / 2 + 70, y - 52, 40, a, ICE)


def fracture(c, t, t0, x, y, R=170, seed=3):
    """bright thin fracture lines shooting through the cube from a point (the crack itself, hook effect)"""
    u = eout(prog(t, t0, 0.22))
    if u <= 0: return
    rr = random.Random(seed); fade = 1.0 - 0.35 * prog(t, t0 + 0.8, 0.6)
    b = 1 - prog(t, t0, 0.35)
    if b > 0: c.drawCircle(x, y, R * 0.6 * (0.5 + u), paint("#E6F6FF", 0.55 * b, blur=40))
    for k in range(11):
        ang = rr.uniform(0, 2 * math.pi); L = R * rr.uniform(0.55, 1.0) * u
        p = skia.Path(); px, py = x + rr.uniform(-20, 20), y + rr.uniform(-20, 20); p.moveTo(px, py); n = 5
        for j in range(1, n + 1):
            a2 = ang + rr.uniform(-0.45, 0.45); px += math.cos(a2) * L / n; py += math.sin(a2) * L / n; p.lineTo(px, py)
        c.drawPath(p, paint("#BFE7FF", 0.6 * fade, stroke=14, blur=9)); c.drawPath(p, paint("#FFFFFF", 0.95 * fade, stroke=4.5))
        if k % 2 == 0:     # a side branch
            q = skia.Path(); q.moveTo(px, py); a3 = ang + rr.choice((-1, 1)) * rr.uniform(0.6, 1.1)
            q.lineTo(px + math.cos(a3) * L * 0.35, py + math.sin(a3) * L * 0.35)
            c.drawPath(q, paint("#BFE7FF", 0.5 * fade, stroke=10, blur=8)); c.drawPath(q, paint("#FFFFFF", 0.9 * fade, stroke=3))


def timer_ring(c, x, y, t, t0, dur, a, r=58):
    if a <= 0: return
    u = prog(t, t0, dur)
    c.drawCircle(x, y, r, paint("#111114", 0.85 * a)); c.drawCircle(x, y, r, paint("#FFFFFF", 0.35 * a, stroke=6))
    c.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), -90, 360 * u, False, paint(GREEN, a, stroke=8))
    ang = -math.pi / 2 + 2 * math.pi * u
    c.drawLine(x, y, x + 0.7 * r * math.cos(ang), y + 0.7 * r * math.sin(ang), paint("#FFFFFF", a, stroke=6))


def speaker(c, x, y, t, t0, a):
    """speaker with sound waves that shrink away (quieter)"""
    if a <= 0: return
    u = prog(t, t0, 0.6)
    c.save(); c.translate(x, y)
    c.drawCircle(0, 0, 92, paint("#111114", 0.85 * a)); c.drawCircle(0, 0, 92, paint("#FFFFFF", 0.35 * a, stroke=5))
    p = skia.Path(); p.moveTo(-46, -18); p.lineTo(-22, -18); p.lineTo(8, -44); p.lineTo(8, 44); p.lineTo(-22, 18); p.lineTo(-46, 18); p.close()
    c.drawPath(p, paint("#FFFFFF", a))
    for k in range(3):
        wa = a * clamp(1.0 - u * 3 + k * 0.9) if u > 0 else a
        if wa <= 0: continue
        r = 26 + 18 * k; c.drawArc(skia.Rect.MakeLTRB(8 - r + 14, -r, 8 + r + 14, r), -50, 100, False, paint("#FFFFFF", wa, stroke=7))
    c.restore()


def scene_2d(c, t):
    s_ = seg(t)
    time_phase[0] = t
    if s_ == 1:                                                                      # hook crack (effect, no label)
        x_, y_ = tr("cube1", t); fracture(c, t, CRACKW - 0.1, x_, y_ - 20, R=300)
        return
    if s_ == 0:
        return
    if s_ == 2:                                                                      # it's not the fizz
        a = ka(t, FIZZW + 0.02, CUTS[3], 0.08, 0.03)
        x_, y_ = tr("glass1mid", t); red_x(c, x_, y_, 110, t, FIZZW + 0.05, a)
        tag(c, "NOT THE FIZZ", 540, 1430, RED_M, a, size=62)
        return
    if s_ == 3:                                                                      # plain water too
        x_, y_ = tr("cube2", t)
        fracture(c, t, WATERW - 0.25, x_, y_ - 10, R=230, seed=8)
        ring(c, x_, y_, t, WATERW - 0.05, CUTS[4], ICE, 110)
        tag(c, "PLAIN WATER", 540, 1430, ICE, ka(t, WATERW - 0.05, CUTS[4], 0.08, 0.03), size=62)
        return
    if s_ == 4:                                                                      # freezer ice
        tag(c, "FREEZER ICE", 540, 1430, ICE, ka(t, FREEZW + 0.1, CUTS[5], 0.1, 0.03), size=62)
        return
    if s_ == 5:                                                                      # minus eighteen degrees
        big_temp(c, t, EIGHTW - 0.1, CUTS[6])
        return
    if s_ == 6:                                                                      # the drink warms the outside first
        edge_arrows(c, t, ka(t, WARMSW - 0.1, CUTS[7], 0.15, 0.05), True, ORANGE)
        tag(c, "WARM OUTSIDE", 540, 1430, ORANGE, ka(t, OUTW - 0.05, CUTS[7], 0.08, 0.03), size=62)
        return
    if s_ == 7:                                                                      # so the outside grows
        (x0, y0), (x1, y1) = tr("btl", t), tr("bbr", t)
        dashed_rect(c, (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0) / 2, abs(y1 - y0) / 2, "#FFFFFF", 0.95 * ka(t, GROWW - 0.5, CUTS[8], 0.1, 0.05), w=5)
        edge_arrows(c, t, ka(t, GROWW - 0.3, CUTS[8], 0.1, 0.05), False, ORANGE, L=100, g0=40)
        tag(c, "GROWS", 540, 1430, ORANGE, ka(t, GROWW - 0.05, CUTS[8], 0.08, 0.03), size=66)
        return
    if s_ == 8:                                                                      # but the inside is still frozen
        xc, yc, hw, hh = core_box(t)
        a = ka(t, INW - 0.05, CUTS[9], 0.12, 0.03)
        c.drawRect(skia.Rect.MakeLTRB(xc - hw, yc - hh, xc + hw, yc + hh), paint(ICE, 0.9 * a, stroke=6))
        tag(c, "STILL FROZEN", 540, 1430, ICE, ka(t, FROZW - 0.05, CUTS[9], 0.08, 0.03), size=62)
        return
    if s_ == 9:                                                                      # and stays the same size
        xc, yc, hw, hh = core_box(t)
        dashed_rect(c, xc, yc, hw, hh, "#FFFFFF", ka(t, CUTS[9], CUTS[10], 0.1, 0.03))
        tag(c, "SAME SIZE", 540, 1430, "#FFFFFF", ka(t, SAMEW - 0.1, CUTS[10], 0.08, 0.03), size=62)
        return
    if s_ == 10:                                                                     # the outside pulls on the inside
        tension_arrows(c, t, ka(t, PULLW - 0.1, CUTS[11], 0.1, 0.03))
        tag(c, "PULLING", 540, 1430, RED_M, ka(t, PULLW - 0.05, CUTS[11], 0.08, 0.03), size=62)
        return
    if s_ == 11:                                                                     # until the ice snaps with a crack
        if t < SNAP: tension_arrows(c, t, ka(t, CUTS[11], SNAP, 0.05, 0.02))
        crack_line(c, t, UNTILW + 0.1, SNAP - 0.02, 1.0 if t < SNAP + 0.02 else 0.0)
        xc, yc = tr("bc", t); fracture(c, t, SNAP - 0.35, xc, yc, R=250, seed=21)
        tag(c, "SNAP!", 540, 1430, "#FFFFFF", ka(t, SNAP, CUTS[12], 0.05, 0.03), size=72)
        return
    if s_ == 12:                                                                     # want it quieter?
        speaker(c, 540, 1230, t, QUIETW + 0.15, ka(t, CUTS[12] + 0.05, CUTS[13], 0.12, 0.03))
        tag(c, "QUIETER?", 540, 1430, "#FFFFFF", ka(t, QUIETW - 0.1, CUTS[13], 0.08, 0.03), size=62)
        x_, y_ = tr("tray", t); lab(c, "straight from the freezer", x_, y_ - 60, 540, 700, ka(t, CUTS[12] + 0.2, CUTS[13], 0.15, 0.03), size=44)
        return
    if s_ == 13:                                                                     # let the ice warm up on a tray first
        a = ka(t, wt(13, 3) - 0.05, CUTS[14], 0.1, 0.03)
        tag(c, "TRAY FIRST", 540, 1430, GREEN, a, size=62)
        timer_ring(c, 540, 700, t, wt(13, 3) - 0.2, 1.1, ka(t, wt(13, 2), CUTS[14], 0.12, 0.03))
        return
    if s_ == 14:                                                                     # does your ice crack too?
        a = ka(t, CUTS[14] + 0.6, CUTS[15] + 0.3, 0.12, 0.1)
        tag(c, "QUIET", 540, 1430, GREEN, a, size=64); check(c, 540, 1290, a)
        return


MASCOT = Mascot([(2.4, "stop"), (CUTS[4], "present"), (EIGHTW, "shield"), (OUTW, "point"), (FROZW, "point"), (SNAP, "shield"),
                 (QUIETW, "present"), (TRAYW, "thumbs"), (TOOW, "point"), (YOUW, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)

ANSWER = "Every single time!"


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
    BADW = FIZZW
    if not (BADW + 0.03 < t < p0(3) - 0.01): return
    for L in CAPS.layouts:
        ws = [o for o in L["words"] if p0(2) - 1e-6 <= o["w"]["t0"] < p0(3) - 0.05 and o["w"]["kw"]]
        if len(ws) >= 1 and abs(ws[0]["w"]["t0"] - BADW) < 1e-6:
            u = eout(prog(t, BADW + 0.03, 0.18)); x0, x1 = ws[0]["x"] - 14, ws[-1]["x"] + ws[-1]["ww"] + 14; y = ws[0]["y"] - 26
            c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))
            return


NOMASCOT = (0, 1, 2, 3, 5, 8, 9, 11, 14)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    draw_shot(c, t)
    for cu in CUTS[2:]: flash(c, t, cu)
    flash(c, t, CRACKW - 0.08, 0.15, 0.3); flash(c, t, SNAP, 0.25, 0.55)
    vignette(c, False)
    ga = 0.9; gh = 600; st = [0, 0.55, 1]
    if t >= CUTS[15]: ga = 0.95; gh = 620; st = [0, 0.7, 1]
    if seg(t) in (1, 2, 12): ga = 0.97; gh = 680; st = [0, 0.72, 1]
    c.drawRect(skia.Rect.MakeWH(W, gh), paint(shader=linear((0, 0), (0, gh), [col("#03070f", ga), col("#03070f", ga * 0.75), col("#03070f", 0)], st)))
    scene_2d(c, t)
    if t >= CTA0:
        debate_sheet(c, t, CTA0, "Does your ice crack too?", y_top=960)
    if t < CTA0 + 0.1 and seg(t) not in NOMASCOT:
        c.save(); c.translate(540 + 330, 1920); c.scale(0.6, 0.6); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("whoosh", 0.0), ("pop", 0.42), ("paper", 0.44), ("tick", 0.8), ("whoosh", CUTS[1]), ("riser", CUTS[1] - 0.6),
          ("crack", CRACKW - 0.1), ("hit", CRACKW - 0.1), ("whoosh", CUTS[2]), ("paper", FIZZW + 0.03), ("hit", FIZZW),
          ("whoosh", CUTS[3]), ("pop", CUTS[3] + 0.32), ("crack", WATERW - 0.2), ("whoosh", CUTS[4]), ("tick", FREEZW + 0.1),
          ("whoosh", CUTS[5]), ("ding", EIGHTW), ("whoosh", CUTS[6]), ("tick", WARMSW), ("pop", OUTW), ("whoosh", CUTS[7]),
          ("pop", GROWW), ("whoosh", CUTS[8]), ("ding", FROZW), ("whoosh", CUTS[9]), ("tick", SAMEW), ("whoosh", CUTS[10]),
          ("tick", PULLW), ("tick", PULLW + 0.25), ("riser", SNAP - 1.3), ("crack", SNAP), ("hit", SNAP), ("whoosh", CUTS[12]),
          ("pop", QUIETW), ("whoosh", CUTS[13]), ("ding", TRAYW), ("pop", FIRSTW), ("whoosh", CUTS[14]), ("pop", CUTS[14] + 0.34), ("ding", CUTS[14] + 0.6), ("tick", wt(13, 3)), ("tick", wt(13, 3) + 0.5),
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
