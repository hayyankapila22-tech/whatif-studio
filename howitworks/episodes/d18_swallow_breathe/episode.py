"""D18 — Why you can't swallow and breathe (slate row 1). HOOK-FIRST + PREMIUM (owner 2026-12-02 / 2026-12-09).
Hero: ONE Blender scene (shot.py) — x-ray glass head in profile with the throat inside; the yellow flap folds over the
windpipe, the voice box lifts, the back of the mouth seals the nose, air specks freeze, the food ball slides past.
2D (engine.py): docu accents tracked onto the 3D (shot/track.json), word-by-word captions, two full-screen inserts
(vocal cords from above clamping shut; the breathing trace going flat for about a second).
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> vo_full.mp3 -> timings.json.
Sources (re-checked 2026-12-12): NCBI StatPearls "Physiology, Swallowing"; Cleveland Clinic "Epiglottis" and "What's going
on when something goes down the wrong pipe"; Wikipedia "Epiglottis". Owner rules: plain words, no studies on screen.
"""
import math, sys, os, json, subprocess, random, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#E5332A"; HI = "#FFD92E"; AIR = "#8FEAFF"; FOOD = "#FF9A4A"; FLESH = "#E58A8A"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 try to swallow and breathe at the same time | 1 you can't | 2 it's not willpower | 3 a tiny flap shuts your
# windpipe | 4 your throat has two pipes | 5 one for air | 6 one for food | 7 when you swallow | 8 your voice box jumps up
# 9 and the flap folds down | 10 your vocal cords clamp shut | 11 and the back of your mouth seals your nose
# 12 for about a second | 13 your breathing just stops | 14 laugh while you eat | 15 and your windpipe can open too soon
# 16 food slips down the wrong pipe | 17 and a cough blasts it back out
SWALLOW0 = wt(0, 2); BREATHE0 = wt(0, 4); CANT = kw(1); L2 = p0(2); WILL = kw(2); L3 = p0(3); FLAPW = kw(3); WINDW = kw(3, 1)
L4 = p0(4); TWO = kw(4); AIRW = kw(5); FOODW = kw(6); L7 = p0(7); SWALLOW7 = wt(7, 2); VOICEW = wt(8, 1); UPW = kw(8)
FLAP9 = wt(9, 2); DOWNW = kw(9); L10 = p0(10); CORDS = kw(10); CLAMP = wt(10, 3); L11 = p0(11); BACKW = wt(11, 2)
SEALW = wt(11, 6); NOSEW = kw(11); L12 = p0(12); SECW = kw(12); L13 = p0(13); STOPW = kw(13); L14 = p0(14); LAUGH = wt(14, 0)
L15 = p0(15); SOON = kw(15); L16 = p0(16); WRONG = kw(16); L17 = p0(17); COUGH = kw(17); OUTW = kw(17, 1)
VEND = P[-1]["t1"] + 0.35
TAB = 2.0
INS1 = (16.3, 18.1)            # 2D insert: vocal cords from above
INS2 = (20.4, 23.4)            # 2D insert: breathing trace


# ---------------- Blender frames ----------------
SHOT = f"{D}/shot"
TRACK = {int(k): v for k, v in json.load(open(f"{SHOT}/track.json")).items()}
_AVAIL = sorted(int(f[:4]) for f in os.listdir(SHOT) if f[:4].isdigit() and f.endswith(".png"))
_CACHE = {}


def shot_img(t):
    i = int(round(t * FPS))
    if not _AVAIL: return None
    k = bisect.bisect_left(_AVAIL, i)
    cands = [_AVAIL[j] for j in (k - 1, k) if 0 <= j < len(_AVAIL)]
    i = min(cands, key=lambda a: abs(a - i))
    if i not in _CACHE:
        if len(_CACHE) > 4: _CACHE.pop(next(iter(_CACHE)))
        _CACHE[i] = skia.Image.open(f"{SHOT}/{i:04d}.png")
    return _CACHE[i]


def tr_raw(name, t):
    i = int(round(t * FPS))
    if i not in TRACK:
        i = min(TRACK, key=lambda a: abs(a - i))
    return TRACK[i][name]


def tr(name, t):
    """tracked screen point, with the 2D hook zoom applied"""
    x, y = tr_raw(name, t); z, zx, zy = hook_zoom(t)
    if z == 1.0: return x, y
    k = (z - 1) / 0.55; cx_, cy_ = lerp(540, zx, k), lerp(1080, zy, k)
    return 540 + (x - cx_) * z, 1080 + (y - cy_) * z


def draw_shot(c, t, zoom=1.0):
    img = shot_img(t)
    if img is None:
        c.drawRect(skia.Rect.MakeWH(W, H), paint("#06090d")); return
    c.save()
    if zoom != 1.0: c.translate(W / 2, H / 2); c.scale(zoom, zoom); c.translate(-W / 2, -H / 2)
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint())
    c.restore()


# ---------------- docu accents (as d09-d17) ----------------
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
        lx = max(64, min(1016 - w - 12, lx))
        c.drawRect(skia.Rect.MakeLTRB(lx - 10, y1 - 4, lx + w + 12, y1 + size + 14), paint(col_, a))
        c.drawString(txt, lx, y1 + size - 4, f, paint("#111111", a))


def ck(t, t0, t1):
    return window(t, t0, t1, 0.25, 0.2) * min(1, prog(t, t0, 0.3) * 3)


def arrow(c, x, y, dy, u, colr=HI, w=16):
    """bold arrow from (x,y) moving by dy (negative = up)"""
    if u <= 0: return
    e = eout(clamp(u)); y1 = y + dy * e
    c.drawLine(x, y, x, y1, paint(colr, 0.95, stroke=w))
    s = -1 if dy < 0 else 1
    hp = skia.Path(); hp.moveTo(x - 30, y1 - s * 8); hp.lineTo(x + 30, y1 - s * 8); hp.lineTo(x, y1 + s * 40); hp.close()
    c.drawPath(hp, paint(colr, 0.95))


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


# ---------------- 3D scene overlays ----------------
TR_Z = [None]
def hook_zoom(t):
    """2D push on top of the 3D camera: the hook (tight on the crossing, head still readable) and the signature slow push"""
    if L7 - 0.2 < t < INS1[0] + 0.05:                      # signature: slow push into the voice box + flap
        vx, vy = tr_raw("voicebox", 12.0)
        return 1.0 + 0.15 * eio(prog(t, L7 - 0.2, INS1[0] - L7 + 0.2)), vx, vy - 120
    if t > 4.6: return 1.0, 540, 960
    t = max(0.0, t)
    fx, fy = tr_raw("flap", 0.0)
    z = lerp(1.22, 1.4, eio(prog(t, 0, 3.6))) if t < 3.6 else lerp(1.4, 1.0, eio(prog(t, 3.6, 0.95)))
    return z, fx, fy


def scene_3d(c, t):
    z, zx, zy = hook_zoom(t)
    if z != 1.0:
        c.save(); c.translate(540, 1080); c.scale(z, z); c.translate(-lerp(540, zx, (z - 1) / 0.55), -lerp(1080, zy, (z - 1) / 0.55))
        draw_shot(c, t); c.restore()
    else:
        draw_shot(c, t)
    # hook question: the crossing point pulses from 0.2 s
    if t < CANT + 0.1:
        fx, fy = tr("flap", t)
        u = eout(prog(t, -0.25, 0.35)); pul = 1 + 0.08 * math.sin(t * 9)
        if u > 0:
            c.drawCircle(fx, fy, 130 * u * pul, paint("#ffffff", 0.85, stroke=7))
            c.drawCircle(fx, fy, 160 * u * pul, paint(HI, 0.35, stroke=4))
            f = skia.Font(TF_BLACK, 120); q = "?"
            c.drawString(q, fx + 150, fy - 90, f, paint("#000000", 0.5 * u)); c.drawString(q, fx + 144, fy - 96, f, paint(HI, u))

    # hook: red X on the shut windpipe on "can't"
    if t < L3:
        fx, fy = tr("flap", t)
        marker_x(c, fx, fy + 40, 95, prog(t, CANT + 0.05, 0.3), a=0.95 * (1 - prog(t, L2 + 0.55, 0.25)))
        stamp(c, "NOPE", 540, 1330, prog(t, WILL + 0.35, 0.25) * (1 - prog(t, L3 - 0.1, 0.2)), rot=-8, size=100)
    # line 3: the flap circled, then the windpipe
    if L3 - 0.2 < t < L4:
        fx, fy = tr("flap", t)
        marker_circle(c, fx, fy, 125, 100, prog(t, FLAPW - 0.05, 0.4), a=0.95 * (1 - prog(t, WINDW + 0.3, 0.25)))
        callout(c, fx + 90, fy - 40, 1000, 640, "THE FLAP", ck(t, FLAPW + 0.1, L4 - 0.2), col_=HI)
        wx, wy = tr("windpipe", t)
        callout(c, wx + 40, min(wy, 1420), 1000, 1300, "WINDPIPE", ck(t, WINDW - 0.05, L4 - 0.2), col_=AIR)
    # two pipes: AIR / FOOD
    if L4 - 0.2 < t < L7:
        wx, wy = tr("windpipe", t); fx_, fy_ = tr("foodpipe", t)
        stamp(c, "2 PIPES", 560, 1400, prog(t, TWO + 0.1, 0.25) * (1 - prog(t, AIRW - 0.2, 0.2)), rot=-6, size=92, colr=HI)
        callout(c, wx + 30, min(wy, 1380), 1000, 1130, "AIR", ck(t, AIRW - 0.25, L7 - 0.15), col_=AIR, size=56)
        callout(c, fx_ - 30, min(fy_, 1380), 80, 1240, "FOOD", ck(t, FOODW - 0.25, L7 - 0.15), right=False, col_=FOOD, size=56)
    # signature: voice box jumps up, flap folds down
    if L7 - 0.1 < t < INS1[0] + 0.05:
        bx, by = tr("ball", t)
        if by > 600: callout(c, bx + 30, by, 1000, 760, "SWALLOW", ck(t, SWALLOW7, VOICEW - 0.1), col_=FOOD, size=50)
        vx, vy = tr("voicebox", t)
        callout(c, vx + 80, vy, 1000, 1350, "VOICE BOX", ck(t, VOICEW - 0.05, FLAP9 - 0.2), col_=AIR, size=50)
        arrow(c, min(980, vx + 220), vy + 120, -190, prog(t, UPW - 0.15, 0.35) * window(t, UPW - 0.2, DOWNW - 0.4, 0.1, 0.25))
        burst(c, vx, vy - 60, t, UPW + 0.05, HI)
        fx, fy = tr("flap", t)
        callout(c, fx + 60, fy - 30, 1000, 650, "FLAP", ck(t, FLAP9 - 0.05, INS1[0]), col_=HI)
        burst(c, fx, fy, t, DOWNW + 0.05, HI, n=12)
    # nose sealed
    if INS1[1] - 0.05 < t < INS2[0] + 0.05:
        px, py = tr("palate", t); nx, ny = tr("nasal", t)
        callout(c, px + 40, py + 40, 1000, 1150, "BACK OF MOUTH", ck(t, BACKW - 0.1, NOSEW + 0.15), col_=FLESH, size=46)
        burst(c, px, py, t, SEALW + 0.25, HI)
        marker_x(c, px - 40, max(600, py - 110), 70, prog(t, NOSEW + 0.05, 0.3))
        stamp(c, "NOSE SEALED", 560, 1410, prog(t, NOSEW + 0.25, 0.25), rot=-5, size=84)
    # laugh -> too soon -> wrong pipe -> cough
    if t > INS2[1] - 0.05:
        mx, my = tr("mouth", t)
        for k, (dx, dy, t0) in enumerate(((-30, -150, LAUGH), (90, -230, LAUGH + 0.28))):
            u = prog(t, t0, 0.25) * (1 - prog(t, L15 - 0.1, 0.3))
            if u > 0:
                f = skia.Font(TF_BLACK, 92); s = "HA!"; w_ = f.measureText(s)
                x_, y_ = min(1000 - w_, mx + dx), max(620, my + dy)
                c.save(); c.translate(x_ + w_ / 2, y_); c.rotate(-10 + 14 * k); c.scale(eback(u), eback(u))
                c.drawString(s, -w_ / 2 + 5, 5, f, paint("#000000", 0.5)); c.drawString(s, -w_ / 2, 0, f, paint(HI))
                c.restore()
        fx, fy = tr("flap", t)
        if L15 - 0.1 < t < L16:
            marker_circle(c, fx, fy, 120, 95, prog(t, SOON - 0.2, 0.4), a=0.95 * (1 - prog(t, L16 - 0.3, 0.25)))
            stamp(c, "TOO SOON", 560, 1410, prog(t, SOON + 0.2, 0.25) * (1 - prog(t, L16 - 0.2, 0.2)), rot=-6, size=92)
        if L16 - 0.1 < t < COUGH + 0.1:
            bx, by = tr("ball", t)
            callout(c, bx + 40, by, 1000, 1180, "WRONG PIPE", ck(t, WRONG - 0.05, COUGH), col_=RED_M, size=52)
            marker_circle(c, bx, by, 75, 75, prog(t, WRONG + 0.1, 0.35))
        if t > COUGH - 0.05:
            stamp(c, "COUGH!", 560, 1250, prog(t, COUGH + 0.05, 0.2) * (1 - prog(t, VEND - 0.25, 0.2)), rot=-7, size=110, colr=HI)
            mx2, my2 = tr("mouth", t)
            burst(c, mx2 + 30, my2, t, COUGH + 0.25, "#ffffff", n=12, r0=50, r1=230)
            burst(c, mx2 + 30, my2, t, OUTW, HI, n=10, r0=40, r1=200)
        footn = window(t, L14, VEND, 0.3, 0.1)
        if footn > 0:
            f = skia.Font(TF_BOLD, 34); s = "Educational only, not medical advice."
            w_ = f.measureText(s)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(540 - w_ / 2 - 16, 566, 540 + w_ / 2 + 16, 616), 10, 10), paint("#05080c", 0.7 * footn))
            c.drawString(s, 540 - w_ / 2, 603, f, paint("#ffffff", 0.85 * footn))


# ---------------- insert 1: vocal cords from above, clamping shut ----------------
def scene_cords(c, t):
    cx, cy = 540, 1000
    z = 1.0 + 0.16 * eio(prog(t, INS1[0], CLAMP - INS1[0] + 0.2))
    c.save(); c.translate(cx, cy); c.scale(z, z); c.translate(-cx, -cy)
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(cx, cy, 900, [col("#5a1d2a"), col("#2b0b12"), col("#0c0306")], [0, 0.6, 1])))
    for k in range(10):
        r = random.Random(90 + k)
        c.drawCircle(r.uniform(0, W), r.uniform(300, 1700), r.uniform(70, 150), paint("#6a2433", 0.35, blur=30))
    ring = skia.Rect.MakeLTRB(cx - 360, cy - 420, cx + 360, cy + 420)
    c.drawOval(ring, paint(shader=radial(cx, cy, 440, [col("#3b1018"), col("#8a3344"), col(FLESH)], [0, 0.75, 1])))
    c.drawOval(ring, paint("#ffd6d6", 0.5, stroke=6))
    shut = eio(prog(t, CLAMP - 0.15, 0.3))
    gw = lerp(95, 0, shut) + 3 * math.sin(t * 40) * (1 - shut)
    gap = skia.Path(); gap.moveTo(cx, cy - 330); gap.lineTo(cx - gw, cy + 320); gap.lineTo(cx + gw, cy + 320); gap.close()
    c.drawPath(gap, paint("#080204"))
    if shut < 1:                                    # air rising through the open gap
        for k in range(30):
            r = random.Random(500 + k); u = (t * 0.9 + r.random()) % 1
            yy = lerp(cy + 300, cy - 300, r.random()); ang = r.uniform(0, 6.283); d = 20 + u * 420
            x_, y_ = cx + math.cos(ang) * d * 0.9 * (1 - shut), yy + math.sin(ang) * d * 0.35
            fa = (1 - shut) * min(1, u * 5, (1 - u) * 3)
            c.drawCircle(x_, y_, 6 + 10 * u, paint("#ffffff", 0.85 * fa)); c.drawCircle(x_, y_, 18 + 14 * u, paint(AIR, 0.2 * fa))
    for s in (-1, 1):
        fp = skia.Path(); fp.moveTo(cx, cy - 335)
        fp.cubicTo(cx + s * 70, cy - 250, cx + s * 190, cy + 80, cx + s * 170, cy + 330)
        fp.lineTo(cx + s * gw, cy + 320); fp.close()
        c.drawPath(fp, paint(shader=linear((cx + s * gw, 0), (cx + s * 280, 0), [col("#ffe3e6"), col("#f2a7b0"), col("#c75f6e")])))
        c.drawPath(fp, paint("#ffffff", 0.6, stroke=4))
        light_sweep(c, fp, t, CLAMP + 0.1, 0.6, 90, 0.5)
    c.restore()
    burst(c, cx, cy, t, CLAMP + 0.12, HI, n=12, r0=120, r1=330)
    callout(c, 650, 800, 1000, 690, "VOCAL CORDS", ck(t, CORDS - 0.1, INS1[1]), col_=HI, size=48)
    fv = skia.Font(TF_BOLD, 38); sv = "looking down your throat"; av = window(t, INS1[0], INS1[1], 0.25, 0.15)
    c.drawString(sv, 540 - fv.measureText(sv) / 2, 625, fv, paint("#ffffff", 0.8 * av))
    stamp(c, "SHUT", 560, 1400, prog(t, CLAMP + 0.2, 0.25), rot=-6, size=110)


# ---------------- insert 2: the breathing trace stops for about a second ----------------
FLAT0 = SECW + 0.15; FLAT1 = FLAT0 + 1.15


def breath(tau):
    """breathing signal over episode time tau: slow wave, flat during the swallow pause"""
    if FLAT0 <= tau <= FLAT1: return 0.0
    ph = tau - (FLAT1 - FLAT0 if tau > FLAT1 else 0.0)
    e = min(1, abs(tau - FLAT0) / 0.25, abs(tau - FLAT1) / 0.25)
    return math.sin(ph * 2 * math.pi / 1.7) * e


def lungs(c, x, y, b, frozen):
    s = 1 + 0.10 * b
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawLine(0, -230, 0, -120, paint("#d7f6ff", 0.9, stroke=18))
    for sd in (-1, 1):
        c.drawLine(0, -120, sd * 45, -80, paint("#d7f6ff", 0.9, stroke=14))
        p = skia.Path(); p.moveTo(sd * 18, -150)
        p.cubicTo(sd * 110, -175, sd * 130, 40, sd * 115, 160); p.cubicTo(sd * 80, 185, sd * 30, 170, sd * 18, 120); p.close()
        c.drawPath(p, paint(shader=linear((0, -170), (0, 180), [col(AIR, 0.85), col("#3a8fb0", 0.85)])))
        c.drawPath(p, paint("#ffffff", 0.7, stroke=4))
    c.restore()
    if frozen:
        f = skia.Font(TF_BLACK, 40); s_ = "PAUSED"; w_ = f.measureText(s_)
        c.drawRect(skia.Rect.MakeLTRB(x - w_ / 2 - 12, y + 220, x + w_ / 2 + 12, y + 274), paint(HI))
        c.drawString(s_, x - w_ / 2, y + 262, f, paint("#111111"))


def scene_breath(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(540, 960, 1300, [col("#13212d"), col("#0b131b"), col("#05080c")], [0, 0.55, 1])))
    for k in range(9):                                  # grid
        y_ = 640 + k * 90
        c.drawLine(60, y_, 1020, y_, paint("#ffffff", 0.05, stroke=2))
    lungs(c, 880, 1000, breath(t), t > FLAT0 and t < FLAT1)
    x_pen = 690; spd = 300                           # px per second
    p = skia.Path(); first = True
    for k in range(0, 701, 4):
        x_ = x_pen - k; tau = t - k / spd
        if x_ < 60: break
        y_ = 1000 - 230 * breath(tau)
        (p.moveTo if first else p.lineTo)(x_, y_); first = False
    c.drawPath(p, paint(AIR, 0.3, stroke=26, blur=12)); c.drawPath(p, paint(AIR, 0.95, stroke=9))
    py = 1000 - 230 * breath(t)
    c.drawCircle(x_pen, py, 20, paint("#ffffff")); c.drawCircle(x_pen, py, 38, paint(AIR, 0.35))
    f = skia.Font(TF_BLACK, 46); s = "BREATHING"
    c.drawRect(skia.Rect.MakeLTRB(80, 640, 100 + f.measureText(s), 700), paint(AIR, eout(prog(t, INS2[0], 0.3))))
    c.drawString(s, 90, 688, f, paint("#111111", eout(prog(t, INS2[0], 0.3))))
    # bracket over the flat part
    if t > FLAT0:
        xa = x_pen - (t - FLAT0) * spd; xb = x_pen - max(0.0, t - FLAT1) * spd
        a = eout(prog(t, FLAT0, 0.2))
        c.drawLine(xa, 1110, xb, 1110, paint(HI, a, stroke=8)); c.drawLine(xa, 1080, xa, 1140, paint(HI, a, stroke=8))
        if t > FLAT1: c.drawLine(xb, 1080, xb, 1140, paint(HI, a, stroke=8))
        el = min(t, FLAT1) - FLAT0
        f2 = skia.Font(TF_BLACK, 64); s2 = "~1 SECOND"; a = a * eout(prog(t, FLAT1 - 0.1, 0.25))
        w2 = f2.measureText(s2); mx = max(80 + w2 / 2, (xa + xb) / 2)
        c.drawRect(skia.Rect.MakeLTRB(mx - w2 / 2 - 14, 1160, mx + w2 / 2 + 14, 1244), paint(HI, a))
        c.drawString(s2, mx - w2 / 2, 1226, f2, paint("#111111", a))
        f3 = skia.Font(TF_BOLD, 40); s3 = "swallow"
        c.drawString(s3, (xa + xb) / 2 - f3.measureText(s3) / 2, 960, f3, paint("#ffffff", 0.8 * a))
    stamp(c, "NO AIR", 600, 1400, prog(t, STOPW + 0.1, 0.25) * (1 - prog(t, INS2[1] - 0.2, 0.2)), rot=-6, size=100)


# ---------------- assembly ----------------
def flash(c, t, t0, d=0.16):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", 0.35 * (1 - u)))


def draw_world(c, t):
    if t >= VEND: scene_3d(c, t - DUR); return                   # hard cut back to the opening shot
    if INS1[0] <= t < INS1[1]:
        scene_cords(c, t)
        flash(c, t, INS1[0]); return
    if INS2[0] <= t < INS2[1]:
        scene_breath(c, t); flash(c, t, INS2[0]); return
    scene_3d(c, t)
    flash(c, t, INS1[1]); flash(c, t, INS2[1])


KWCOL = {"can't": RED_M, "willpower": RED_M, "flap": HI, "windpipe": AIR, "two": HI, "pipes": HI, "air": AIR, "food": FOOD,
         "up": HI, "down": HI, "vocal": HI, "cords": HI, "nose": AIR, "second": HI, "stops": RED_M, "too": RED_M, "soon": RED_M,
         "wrong": RED_M, "pipe": RED_M, "cough": HI, "out": HI}
CAPS = Captions(P, KWCOL, {"can't", "flap", "stops", "cough"}, DUR)


def caption_strike(c, t):
    """red marker strike through 'willpower' in the line-2 caption (the twist)"""
    st = WILL + 0.3
    if not (st < t < L3 + 0.1): return
    for o in CAPS.layouts[2]["words"]:
        if o["w"]["w"].lower().startswith("willpower"):
            a = 1 - prog(t, L3 - 0.12, 0.16)
            marker_line(c, o["x"] - 10, o["y"] - 22, o["x"] + o["ww"] + 10, o["y"] - 30, eout(prog(t, st, 0.25)), 12, 2, 0.95 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((CANT + 0.05, 10), (FLAPW + 0.4, 6), (DOWNW + 0.05, 9), (CLAMP + 0.12, 10), (NOSEW + 0.05, 7),
                     (STOPW + 0.1, 8), (SOON + 0.2, 8), (COUGH + 0.05, 16)):
        d = t - ti
        if 0 <= d < 0.3:
            amp = amp0 * (1 - d / 0.3); sx += amp * math.sin(d * 97); sy += amp * math.cos(d * 83)
    c.save(); c.translate(sx, sy); draw_world(c, t); c.restore()
    vignette(c, False)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 660), paint(shader=linear((0, 0), (0, 660), [col("#05080c", 0.9), col("#05080c", 0.72), col("#05080c", 0)], [0, 0.65, 1])))
    if t < VEND:
        CAPS.draw(c, t, False)
        caption_strike(c, t)
    series_tab(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("hit", 0.0), ("whoosh", 0.05), ("pop", SWALLOW0 + 0.45), ("tick", BREATHE0), ("hit", CANT + 0.05), ("paper", CANT + 0.1),
          ("whoosh", L2 - 0.3), ("paper", WILL + 0.3), ("hit", WILL + 0.4), ("pop", FLAPW + 0.1), ("tick", WINDW),
          ("whoosh", L4 - 0.25), ("hit", TWO + 0.12), ("pop", AIRW), ("pop", FOODW), ("whoosh", L7 - 0.2),
          ("tick", VOICEW), ("pop", UPW + 0.05), ("whoosh", FLAP9 - 0.1), ("hit", DOWNW + 0.05), ("ding", DOWNW + 0.1),
          ("whoosh", INS1[0]), ("hit", CLAMP + 0.12), ("paper", CLAMP + 0.2), ("whoosh", INS1[1] - 0.05), ("pop", SEALW + 0.25),
          ("hit", NOSEW + 0.05), ("whoosh", INS2[0]), ("tick", FLAT0 + 0.3), ("tick", FLAT0 + 0.65), ("ding", FLAT1),
          ("hit", STOPW + 0.1), ("whoosh", INS2[1] - 0.05), ("pop", LAUGH), ("pop", LAUGH + 0.28), ("hit", SOON + 0.2),
          ("whoosh", L16 - 0.1), ("paper", WRONG + 0.1), ("riser", COUGH - 1.2), ("hit", COUGH + 0.05), ("whoosh", COUGH + 0.25),
          ("pop", OUTW), ("whoosh", VEND - 0.05)]
    return sorted(ev, key=lambda e: e[1])


CUTS = (0.0, INS1[0], INS1[1], INS2[0], INS2[1], VEND)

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
