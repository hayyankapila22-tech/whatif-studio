"""D21 — The rollercoaster stomach drop (slate row 1). HOOK-FIRST + PREMIUM (owner 2026-12-02 / 2026-12-09).
Hero: ONE Blender scene (shot.py) — night coaster crest, red car, x-ray rider whose glowing stomach + coiled guts hang on thin
strands from the spine and float up whenever the car falls; nerves light up, the inner ear pulses.
2D (engine.py): docu accents tracked onto the 3D (shot/track.json), word-by-word captions, SEAT PUSH gauge.
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> vo_full.mp3 -> timings.json.
Sources (re-checked 2026-12-15): Science Focus "This is what happens when your stomach drops on a rollercoaster" (organs loosely
suspended, lag behind; nerves + inner ear); Perimeter Institute "Why does your stomach drop..." (you and the seat fall together,
no support = no weight); How It Works; How Everything Works. Owner rules: plain words, no studies, no numbers invented.
"""
import math, sys, os, json, subprocess, random, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#E5332A"; HI = "#FFD92E"; GUT = "#FF8A5C"; NERV = "#FF6A3D"; COOL = "#8FDcFF"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 that stomach drop on a rollercoaster? | 1 that's your organs floating | 2 it's not fear | 3 it's physics
# 4 normally, your seat pushes up on you | 5 and that push feels like weight | 6 over the top | 7 you and the seat fall together
# 8 so the push almost vanishes | 9 your body is strapped in | 10 but your guts hang loosely inside | 11 for a split second
# 12 they lag behind | 13 and float up | 14 nerves around them | 15 and your inner ear | 16 sound the alarm
# 17 that drop you feel? | 18 your insides catching up
DROPW0 = wt(0, 2); ORGW = kw(1); FLOATW1 = kw(1, 1); L2 = p0(2); FEARW = kw(2); PHYW = kw(3)
B0 = p0(4) - 0.14; PUSHW = kw(4); WEIGHTW = kw(5); C0 = p0(6) - 0.16; TOPW = wt(6, 2); FALLW = kw(7); VANW = kw(8, 1)
D0 = p0(9) - 0.16; STRAPW = kw(9); GUTSW = kw(10); LOOSEW = kw(10, 1); E0 = p0(11) - 0.14; LAGW = kw(12); FLOATW = kw(13)
F0 = p0(14) - 0.12; NERVEW = kw(14); EARW = kw(15); ALARMW = kw(16); G0 = p0(17) - 0.12; DROPW = kw(17)
INSW = kw(18); CATCHW = wt(18, 2); H0 = p1(18) + 0.06
VEND = H0
TAB = 2.0

# ---------------- Blender frames ----------------
SHOT = f"{D}/shot"
TRACK = {int(k): v for k, v in json.load(open(f"{SHOT}/track.json")).items()}
_AVAIL = sorted(int(f[:4]) for f in os.listdir(SHOT) if f[:4].isdigit() and f.endswith(".png"))
_CACHE = {}
CUTS = (0.0, B0, C0, D0, E0, F0, G0, H0)


def shot_img(t):
    i = int(round(t * FPS))
    avail = _AVAIL
    if not avail: return None
    # never borrow a frame from the other side of a cut
    seg0 = max([c for c in CUTS if c <= t + 1e-6], default=0.0); seg1 = min([c for c in CUTS if c > t + 1e-6], default=DUR + 1)
    k = bisect.bisect_left(avail, i)
    cands = [avail[j] for j in range(max(0, k - 3), min(len(avail), k + 3)) if seg0 - 0.02 <= avail[j] / FPS < seg1]
    if not cands: cands = [avail[j] for j in (k - 1, k) if 0 <= j < len(avail)]
    i = min(cands, key=lambda a: abs(a - i))
    if i not in _CACHE:
        if len(_CACHE) > 4: _CACHE.pop(next(iter(_CACHE)))
        _CACHE[i] = skia.Image.open(f"{SHOT}/{i:04d}.png")
    return _CACHE[i]


def tr_raw(name, t):
    i = int(round(t * FPS)); i = max(0, min(max(TRACK), i))
    return TRACK[i][name][:2]


def zoom2d(t):
    """2D push on top of the 3D camera: hook push + signature slow push (scale, centre x, centre y)"""
    if t < B0:                                    # hook: fast push onto the stomach, punch back out on "organs", drift
        sx_, sy_ = TRACK[0]["stomach"][:2]
        if t < ORGW - 0.05: z = 1.0 + 0.32 * eio(prog(t, 0, ORGW - 0.05))
        else: z = 1.12 + 0.06 * eio(prog(t, ORGW, B0 - ORGW))
        return z, sx_, sy_
    if E0 <= t < F0:                              # signature: slow push, then a hard push onto the floating organs
        sx_, sy_ = TRACK[int(FLOATW * 30)]["stomach"][:2]
        z = 1.0 + 0.06 * eio(prog(t, E0, LAGW - E0)) + 0.2 * eio(prog(t, FLOATW - 0.1, 0.45))
        return z, sx_, sy_
    return 1.0, 540, 960


def tr(name, t):
    x, y = tr_raw(name, t); z, cx_, cy_ = zoom2d(t)
    return cx_ + (x - cx_) * z, cy_ + (y - cy_) * z


def draw_shot(c, t):
    img = shot_img(t)
    if img is None:
        c.drawRect(skia.Rect.MakeWH(W, H), paint("#06090d")); return
    z, cx_, cy_ = zoom2d(t)
    c.save()
    if z != 1.0: c.translate(cx_, cy_); c.scale(z, z); c.translate(-cx_, -cy_)
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeWH(W, H),
                    skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint())
    c.restore()


# ---------------- docu accents (as d09-d20) ----------------
def marker_line(c, x0, y0, x1, y1, u, w=22, wob=5, a=0.95):
    if u <= 0: return
    p = skia.Path(); p.moveTo(x0, y0)
    for s in range(1, 9):
        v = s / 8 * clamp(u); p.lineTo(lerp(x0, x1, v) + wob * math.sin(s * 1.7), lerp(y0, y1, v) + wob * math.cos(s * 2.3))
    c.drawPath(p, paint(RED_M, a, stroke=w))


def marker_x(c, cx, cy, r, u, a=0.95):
    for k, (p, q) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        marker_line(c, cx + p[0] * r, cy + p[1] * r, cx + q[0] * r, cy + q[1] * r, clamp(u * 2 - k), 26, a=a)


def marker_circle(c, cx, cy, rx, ry, u, w=14, a=0.95, colr=RED_M):
    if u <= 0: return
    p = skia.Path(); n = 48; m = int(n * 1.12 * clamp(u)) + 1
    for k in range(m):
        an = -2.2 + k / n * 6.283
        rr = 1 + 0.06 * math.sin(k * 0.4) + 0.05 * k / n
        px, py = cx + rx * rr * math.cos(an), cy + ry * rr * math.sin(an)
        (p.moveTo if k == 0 else p.lineTo)(px, py)
    c.drawPath(p, paint(colr, a, stroke=w))


def stamp(c, txt, x, y, u, rot=-8, size=104, colr=RED_M):
    if u <= 0: return
    s = eback(clamp(u)); f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.35), paint("#0b0f14", 0.6))
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.35), paint(colr, 1, stroke=10))
    c.drawString(txt, -w / 2, 0, f, paint(colr))
    c.restore()


def label(c, txt, x, y, a, col_=HI, size=50, center=False):
    """solid yellow label with dark text, top-left at (x, y) (or centred on x); clamped to the safe zone"""
    if a <= 0: return
    f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    lx = x - w / 2 if center else x
    lx = max(70, min(1010 - w - 12, lx)); y = max(720, min(1430, y))
    c.drawRect(skia.Rect.MakeLTRB(lx - 10, y - 4, lx + w + 12, y + size + 14), paint(col_, a))
    c.drawString(txt, lx, y + size - 4, f, paint("#111111", a))


def callout(c, x0, y0, x1, y1, txt, k, right=True, col_=HI, size=50):
    """white line from a point on the object to a yellow (or coloured) label; right=True puts the label left of x1"""
    if k <= 0: return
    c.drawCircle(x0, y0, 12 * min(1, k * 3), paint("#ffffff"))
    c.drawCircle(x0, y0, 22 * min(1, k * 3), paint("#ffffff", 0.35, stroke=4))
    p = skia.Path(); p.moveTo(x0, y0); p.lineTo(lerp(x0, x1, min(1, k * 1.6)), lerp(y0, y1, min(1, k * 1.6)))
    c.drawPath(p, paint("#ffffff", 0.9, stroke=5))
    if k > 0.3:
        f = skia.Font(TF_BLACK, size); w = f.measureText(txt); a = min(1, (k - 0.3) * 3)
        lx = x1 - w - 18 if right else x1 + 10
        lx = max(70, min(1010 - w - 12, lx))
        c.drawRect(skia.Rect.MakeLTRB(lx - 10, y1 - 4, lx + w + 12, y1 + size + 14), paint(col_, a))
        c.drawString(txt, lx, y1 + size - 4, f, paint("#111111", a))


def ck(t, t0, t1):
    return window(t, t0, t1, 0.25, 0.2) * min(1, prog(t, t0, 0.3) * 3)


def arrow(c, x, y, dy, u, colr=HI, w=16, a=0.95, head=30):
    """bold arrow from (x,y) growing by dy (negative = up)"""
    if u <= 0 or abs(dy) < 1: return
    e = eout(clamp(u)); y1 = y + dy * e
    s = -1 if dy < 0 else 1
    c.drawLine(x, y, x, y1 - s * 20, paint(colr, a, stroke=w))
    hp = skia.Path(); hp.moveTo(x - head, y1 - s * 26); hp.lineTo(x + head, y1 - s * 26); hp.lineTo(x, y1 + s * 16); hp.close()
    c.drawPath(hp, paint(colr, a))


def series_tab(c, t):
    u = eout(prog(t, TAB, 0.3)) * (1 - prog(t, VEND - 0.2, 0.2))
    if u <= 0: return
    f = skia.Font(TF_BLACK, 34); s = "HOW IT WORKS"; w = f.measureText(s)
    c.drawRect(skia.Rect.MakeLTRB(60, 1490, 60 + (w + 36) * u, 1546), paint(HI))
    if u > 0.6: c.drawString(s, 78, 1530, f, paint("#111111"))


def burst(c, x, y, t, t0, colr="#ffffff", n=10, r0=40, r1=170):
    u = prog(t, t0, 0.45)
    if u <= 0 or u >= 1: return
    for k in range(n):
        an = k / n * 6.283 + 0.3
        a0, a1 = lerp(r0, r1, eout(u) * 0.55), lerp(r0, r1, eout(u))
        c.drawLine(x + math.cos(an) * a0, y + math.sin(an) * a0, x + math.cos(an) * a1, y + math.sin(an) * a1,
                   paint(colr, 0.9 * (1 - u), stroke=9))


def rings(c, x, y, t, t0, colr=NERV, n=3, rmax=150, per=0.55, a=0.9):
    """expanding alarm rings, repeating every per seconds from t0"""
    if t < t0: return
    for k in range(n):
        u = ((t - t0) / per - k / n) % 1.0
        c.drawCircle(x, y, 20 + rmax * eout(u), paint(colr, a * (1 - u), stroke=8))


# ---------------- SEAT PUSH gauge ----------------
def push_level(t):
    if B0 <= t < C0: return 0.15 + 0.85 * eout(prog(t, PUSHW - 0.1, 0.45))
    if C0 <= t < D0: return 1.0 - 0.94 * eio(prog(t, FALLW - 0.05, VANW + 0.45 - FALLW))
    return 0.0


def gauge(c, t):
    a = window(t, PUSHW - 0.2, D0, 0.25, 0.15) if t < D0 else 0.0
    if a <= 0: return
    v = clamp(push_level(t))
    x0, y0, w, h = 90, 1330, 520, 44
    f = skia.Font(TF_BLACK, 40); s = "SEAT PUSH"
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 - 22, y0 - 74, x0 + w + 22, y0 + h + 22), 16, 16), paint("#05080c", 0.72 * a))
    c.drawString(s, x0, y0 - 20, f, paint("#ffffff", a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 10, 10), paint("#ffffff", 0.18 * a))
    colr = HI if v > 0.3 else RED_M
    if v > 0.005:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w * v, h), 10, 10), paint(colr, a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 10, 10), paint("#ffffff", 0.7 * a, stroke=3))
    if t > VANW - 0.1 and t < D0:
        f2 = skia.Font(TF_BLACK, 40); s2 = "ALMOST ZERO"; a2 = a * eout(prog(t, VANW - 0.1, 0.25))
        c.drawString(s2, x0 + w - f2.measureText(s2), y0 - 20, f2, paint(HI, a2))


def seat_arrows(c, t, lvl, a=0.95):
    """yellow arrows pushing up from the seat into the rider"""
    sx, sy = tr("seat", t); bx, by = tr("seatbot", t)
    for k, dx in enumerate((-95, 0, 95)):
        ln = (140 + 30 * (k == 1)) * lvl
        arrow(c, sx + dx, sy + 120, -ln, 1.0 if lvl > 0.02 else 0, HI, w=int(10 + 8 * lvl), a=a, head=int(18 + 12 * lvl))


# ---------------- 3D scene overlays ----------------
def wind(c, t, amt):
    """thin streaks rushing up past the camera while falling"""
    if amt <= 0: return
    for k in range(16):
        r = random.Random(700 + k); x = r.uniform(70, 1010); sp = r.uniform(1400, 2400); ln = r.uniform(90, 220)
        y = 1900 - ((t * sp + r.uniform(0, 1920)) % 2300)
        c.drawLine(x, y, x, y + ln, paint("#ffffff", 0.22 * amt * r.uniform(0.5, 1), stroke=3))


def fall_amt(t):
    if t < B0: return 1.0 if t >= 0 else prog(t, -0.8, 0.5)
    if C0 <= t < D0: return eio(prog(t, FALLW - 0.1, 0.6))
    if D0 <= t < G0: return 0.6
    if t >= H0: return prog(t - DUR, -0.8, 0.5)
    return 0.0


def scene_3d(c, t):
    draw_shot(c, t)
    wind(c, t, fall_amt(t))
    if t >= H0:                                                               # loop tail: the hook ring grows back in
        sx, sy = tr("stomach", t); u = eout(prog(t, H0 + 0.2, 0.5))
        if u > 0:
            c.drawCircle(sx, sy, 125 * u, paint("#ffffff", 0.85 * u, stroke=7)); c.drawCircle(sx, sy, 152 * u, paint(HI, 0.35 * u, stroke=4))
    # ---- hook: ring + "?" on the floating stomach, up arrows on "floating"
    if t < B0:
        sx, sy = tr("stomach", t)
        u = eout(prog(t, -0.25, 0.35)) * (1 - prog(t, L2 - 0.15, 0.25)); pul = 1 + 0.07 * math.sin(t * 9)
        if u > 0:
            c.drawCircle(sx, sy, 125 * u * pul, paint("#ffffff", 0.85 * u, stroke=7))
            c.drawCircle(sx, sy, 152 * u * pul, paint(HI, 0.35 * u, stroke=4))
            f = skia.Font(TF_BLACK, 120); q = "?"; qa = u * (1 - prog(t, ORGW - 0.1, 0.2))
            qx = min(920, sx + 150); qy = max(780, sy - 90)
            c.drawString(q, qx + 6, qy + 6, f, paint("#000000", 0.5 * qa)); c.drawString(q, qx, qy, f, paint(HI, qa))
        ua = (0.75 + 0.25 * math.sin(t * 6)) * (1 - prog(t, L2 - 0.1, 0.25))
        for k, dx in enumerate((-160, 160)):
            arrow(c, sx + dx, sy + 70, -150, ua, HI, w=14)
        callout(c, sx + 70, sy + 40, 1000, min(1380, sy + 330), "YOUR ORGANS", ck(t, ORGW - 0.05, L2 - 0.1), col_=GUT, size=52)
        # twist: FEAR stamp struck out, then PHYSICS
        uf = prog(t, FEARW - 0.05, 0.25) * (1 - prog(t, PHYW - 0.12, 0.2))
        stamp(c, "FEAR", 540, 1180, uf, rot=-7, size=120)
        marker_x(c, 540, 1135, 140, prog(t, FEARW + 0.25, 0.3), a=0.95 * (1 - prog(t, PHYW - 0.12, 0.2)))
        stamp(c, "PHYSICS", 540, 1200, prog(t, PHYW + 0.02, 0.25) * (1 - prog(t, B0 - 0.2, 0.2)), rot=-6, size=116, colr=HI)
    # ---- line 3: the seat pushes up = weight
    if B0 <= t < C0:
        lvl = push_level(t); seat_arrows(c, t, lvl, a=0.95 * window(t, PUSHW - 0.2, C0, 0.2, 0.15))
        burst(c, *tr("seat", t), t, PUSHW + 0.05, HI, n=10, r0=60, r1=200)
        tx, ty = tr("torso", t)
        callout(c, tx + 40, ty - 40, 1000, 760, "= WEIGHT", ck(t, WEIGHTW - 0.1, C0), col_=HI, size=60)
    # ---- line 4: over the top, falling together, the push vanishes
    if C0 <= t < D0:
        lvl = push_level(t); seat_arrows(c, t, lvl, a=0.95)
        if t > FALLW - 0.15:
            ua = prog(t, FALLW - 0.1, 0.35) * (1 - prog(t, D0 - 0.25, 0.2))
            hx, hy = tr("head", t); cx_, cy_ = tr("nose", t)
            arrow(c, min(960, hx + 150), hy - 40, 190, ua, "#ffffff", w=14)
            arrow(c, min(960, cx_ + 40), cy_ - 30, 190, ua, "#ffffff", w=14)
        burst(c, *tr("seat", t), t, VANW + 0.3, RED_M, n=10, r0=50, r1=190)
    # ---- line 5: strapped in, guts hang loosely
    if D0 <= t < E0:
        hx, hy = tr("harness", t)
        callout(c, hx, hy, 80, 720, "STRAPPED IN", ck(t, STRAPW - 0.05, GUTSW - 0.1), right=False, col_=HI, size=50)
        gx, gy = tr("guts", t)
        callout(c, gx, gy, 1000, 1240, "LOOSE", ck(t, LOOSEW - 0.15, E0), col_=GUT, size=60)
        marker_circle(c, gx, gy, 170, 120, prog(t, GUTSW - 0.05, 0.4), w=10, a=0.9 * window(t, GUTSW - 0.1, E0, 0.2, 0.2), colr="#ffffff")
    # ---- line 6: signature — they lag behind and float up (gap bracket opens under them)
    if E0 <= t < F0:
        bx_, by_ = tr("belly_rest", t); gx, gy = tr("gutsbot", t)
        ga = window(t, LAGW - 0.2, F0, 0.25, 0.15)
        if ga > 0 and by_ - gy > 12:
            xg = min(820, max(bx_, gx) + 120)
            c.drawLine(xg, gy, xg, by_, paint(HI, ga, stroke=11))
            c.drawLine(xg - 30, gy, xg + 30, gy, paint(HI, ga, stroke=8)); c.drawLine(xg - 30, by_, xg + 30, by_, paint(HI, ga, stroke=8))
            label(c, "GAP", xg + 40, (gy + by_) / 2 - 40, ga * prog(t, LAGW + 0.2, 0.25), col_=HI, size=72)
        sx, sy = tr("stomach", t)
        for k, dx in enumerate((-190, 190)):
            arrow(c, sx + dx, sy + 120, -200, prog(t, FLOATW - 0.1, 0.4) * (1 - prog(t, F0 - 0.25, 0.2)), HI, w=16)
        stamp(c, "FLOATING", 300, 1400, prog(t, FLOATW + 0.25, 0.25) * (1 - prog(t, F0 - 0.15, 0.15)), rot=-6, size=78, colr=HI)
        burst(c, sx, sy, t, FLOATW + 0.05, HI, n=12, r0=110, r1=260)
    # ---- line 7: nerves + inner ear sound the alarm
    if F0 <= t < G0:
        sx, sy = tr("stomach", t)
        rings(c, sx, sy, t, NERVEW, NERV, rmax=170, a=0.85 * (1 - prog(t, EARW - 0.3, 0.3)))
        callout(c, sx, sy, 1000, 1250, "NERVES", ck(t, NERVEW - 0.05, EARW - 0.15), col_=HI, size=60)
        ex, ey = tr("ear", t)
        rings(c, ex, ey, t, EARW, HI, rmax=150, a=0.9)
        callout(c, ex, ey, 1000, 1180, "INNER EAR", ck(t, EARW - 0.05, G0), col_=HI, size=52)
        stamp(c, "ALARM!", 540, 1420, prog(t, ALARMW + 0.05, 0.22) * (1 - prog(t, G0 - 0.15, 0.15)), rot=-7, size=108)
        burst(c, ex, ey, t, ALARMW + 0.05, RED_M, n=12, r0=60, r1=240)
    # ---- line 8: the drop you feel = insides catching up (they land back down)
    if G0 <= t < H0:
        sx, sy = tr("stomach", t)
        label(c, "THE DROP YOU FEEL", 1010, 1330, ck(t, DROPW - 0.1, H0 + 0.2), col_="#ffffff", size=50)
        for k, dx in enumerate((-180, 180)):
            arrow(c, sx + dx, sy - 140, 210, prog(t, CATCHW - 0.25, 0.3) * (1 - prog(t, H0 - 0.2, 0.15)), HI, w=16)
        burst(c, *tr("guts", t), t, CATCHW + 0.12, HI, n=12, r0=80, r1=240)
        label(c, "= INSIDES CATCHING UP", 1010, 1420, ck(t, CATCHW, H0 + 0.2), col_=HI, size=50)


# ---------------- assembly ----------------
def flash(c, t, t0, d=0.14):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", 0.3 * (1 - u)))


def draw_world(c, t):
    if t >= VEND: scene_3d(c, t); gauge(c, t); return               # tail: the loop shot (shot.py renders it like frame 0)
    scene_3d(c, t); gauge(c, t)
    for cu in (B0, C0, D0, F0, G0): flash(c, t, cu)


KWCOL = {"organs": GUT, "floating.": HI, "fear.": RED_M, "physics.": HI, "pushes": HI, "up": HI, "weight.": HI,
         "fall": "#ffffff", "together,": "#ffffff", "almost": RED_M, "vanishes.": RED_M, "strapped": HI, "in,": HI,
         "guts": GUT, "loosely": GUT, "lag": HI, "behind": HI, "float": HI, "up.": HI, "nerves": NERV, "inner": HI, "ear": HI,
         "alarm.": RED_M, "drop": HI, "insides": GUT}
CAPS = Captions(P, KWCOL, {"floating.", "fear.", "vanishes.", "up.", "alarm."}, DUR, solid=True, dim_amt=0.12)


def caption_strike(c, t):
    """red marker strike through 'fear' in the line-2 caption (the twist)"""
    st = FEARW + 0.25
    if not (st < t < p0(3) - 0.02): return
    for L in CAPS.layouts:
        for o in L["words"]:
            if o["w"]["w"].lower().startswith("fear") and o["w"]["t0"] == FEARW:
                a = 1.0
                marker_line(c, o["x"] - 10, o["y"] - 22, o["x"] + o["ww"] + 10, o["y"] - 30, eout(prog(t, st, 0.25)), 12, 2, 0.95 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((0.0, 8), (FLOATW1, 6), (FEARW + 0.25, 8), (PUSHW + 0.05, 6), (FALLW, 9), (VANW + 0.3, 7),
                     (FLOATW + 0.05, 10), (ALARMW + 0.05, 12), (CATCHW + 0.12, 14)):
        d = t - ti
        if 0 <= d < 0.3:
            amp = amp0 * (1 - d / 0.3); sx += amp * math.sin(d * 97); sy += amp * math.cos(d * 83)
    c.save(); c.translate(sx, sy); draw_world(c, t); c.restore()
    vignette(c, False)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 660), paint(shader=linear((0, 0), (0, 660), [col("#05080c", 0.85), col("#05080c", 0.6), col("#05080c", 0)], [0, 0.65, 1])))
    if t < VEND:
        CAPS.draw(c, t, False)
        caption_strike(c, t)
    series_tab(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("hit", 0.0), ("whoosh", 0.05), ("tick", DROPW0), ("pop", ORGW), ("pop", FLOATW1 + 0.05), ("whoosh", L2 - 0.25),
          ("hit", FEARW + 0.05), ("paper", FEARW + 0.3), ("hit", PHYW + 0.05), ("whoosh", B0), ("pop", PUSHW + 0.05),
          ("ding", WEIGHTW + 0.05), ("whoosh", C0), ("tick", TOPW), ("whoosh", FALLW), ("hit", VANW + 0.3), ("whoosh", D0),
          ("pop", STRAPW), ("paper", LOOSEW), ("whoosh", E0), ("tick", LAGW), ("riser", FLOATW - 1.0), ("hit", FLOATW + 0.05),
          ("ding", FLOATW + 0.3), ("whoosh", F0), ("pop", NERVEW), ("pop", EARW), ("hit", ALARMW + 0.05), ("whoosh", G0),
          ("riser", CATCHW - 1.2), ("hit", CATCHW + 0.12), ("whoosh", H0 - 0.05)]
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
        tt = fi / FPS; near_cut = any(abs(tt - cu) < 1.5 / FPS for cu in CUTS)
        pr.stdin.write(motion_blur_frame(frame, tt, n=1 if near_cut else int(os.environ.get("HIW_MB", "3"))).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.rename(tmp, out)
