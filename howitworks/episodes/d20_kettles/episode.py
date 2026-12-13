"""D20 — Why Americans barely use kettles (slate row 1). HOOK-FIRST format + PREMIUM build: the whole picture is ONE Blender
scene (shot.py: dark tiled kitchen split down the middle, UK glass kettle roaring vs US glass kettle barely bubbling, real UK
double socket / US duplex outlet + cords on the wall, gas stove + microwave further right), driven per frame from timings.json.
This file adds the docu accents tracked to the 3D (shot/track.json): UK / USA tags, steam, red ring on the lazy US kettle,
red X on the mugs + strike on "tea", red circles on the sockets, 120 V / 230 V dials, current dots running down both cords,
power bars (UK 2x), 3,000 W / 1,500 W, race timers (UK 2:00 DONE vs US ~4:00), STOVE / MICROWAVE tags, payoff circle on the
wall sockets, hard cut back to the opening frame.
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> vo_el_original.mp3; long pauses trimmed + 2 % tempo -> vo_full.mp3 -> timings.json.
Sources (re-checked 2026-12-14): Business Insider "Why Europeans use electric kettles but Americans don't" (UK ~2800 W vs US
~1500 W, 1 litre ~127 s vs ~237 s); SlashGear "Why Americans don't buy electric tea kettles"; Currys "Why Americans don't use kettles".
"""
import math, sys, os, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#E5332A"; HI = "#FFD92E"; WARM = "#FF9A3C"; COOL = "#9CC8FF"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrases: 0 British kitchens run on kettles | 1 American ones? Mostly not | 2 It's not the tea | 3 It's the wall socket
# 4 American sockets give about 120 volts | 5 British ones give 230 | 6 Both carry about the same current
# 7 so British plugs deliver twice the power | 8 A British kettle pulls up to 3,000 watts | 9 An American one, about 1,500
# 10 Half the power | 11 means double the wait | 12 nearly four minutes instead of two | 13 So Americans just use the stove
# 14 or the microwave | 15 The tea was never the problem | 16 The wall was
KETTLES = kw(0); MOSTLY = kw(1); TEA = kw(2); SOCKET = kw(3); V120 = kw(4); V230 = kw(5); CURRENT = kw(6); TWICE = kw(7)
W3000 = kw(8); W1500 = kw(9); HALF = kw(10); DOUBLE = kw(11); FOUR = kw(12); TWO = kw(12, 2)
STOVE = kw(13); MICRO = kw(14); TEA2 = wt(15, 1); WALL = kw(16)
# shot boundaries (must match shot.py)
C_US = p0(4) - 0.06; C_UK = p0(5) - 0.25; C_WIDE = p0(6) - 0.3
C_UKK = p0(8) - 0.22; C_USK = p0(9) - 0.2; C_RACE = p0(10) - 0.3; UK_DONE = kw(11) + 0.1
C_STOVE = p0(13) - 0.12; C_MICRO = kw(14) - 0.3; C_END = p0(15) - 0.12
VEND = P[-1]["t1"] + 0.38
TAB = 2.0
TR = {int(k): v for k, v in json.load(open(f"{D}/shot/track.json")).items()}
RATE = 120.0 / (UK_DONE - (C_RACE + 0.15))           # race clock: simulated seconds per real second (same for both)


# ---------------- the Blender plate ----------------
_cache = {}
def plate(i):
    i = max(0, min(max(TR), i))
    for d in range(0, 8):
        for j in (i - d, i + d):
            f = f"{D}/shot/{j:04d}.png"
            if j in _cache: return _cache[j]
            if os.path.exists(f) and os.path.getsize(f) > 0:
                if len(_cache) > 8: _cache.pop(next(iter(_cache)))
                _cache[j] = skia.Image.open(f); return _cache[j]
    return None


def src_time(t):
    return t - VEND if t >= VEND else t


def view(t):
    """light 2D push on top of the 3D camera (kept <= 1.08 so the 540p render stays sharp)"""
    ts = src_time(t)
    if ts < C_US: return lerp(1.0, 1.14, eio(prog(ts, 0, C_US))), 540.0, lerp(960.0, 990.0, prog(ts, 0, C_US))
    return 1.0, 540.0, 960.0


def tp(t, key):
    i = int(round(src_time(t) * 30)); i = max(0, min(max(TR), i))
    x, y = TR[i][key][:2]; z, cx, cy = view(t)
    return cx + (x - 540) * z, cy + (y - 960) * z


def cord(t, side):
    i = int(round(src_time(t) * 30)); i = max(0, min(max(TR), i))
    z, cx, cy = view(t)
    return [(cx + (x - 540) * z, cy + (y - 960) * z) for x, y in TR[i][side + "_cord"]]


def draw_plate(c, t):
    img = plate(int(round(src_time(t) * 30)))
    if img is None:
        c.clear(col("#000000")); return
    z, cx, cy = view(t)
    c.save(); c.translate(cx, cy); c.scale(z, z); c.translate(-W / 2, -H / 2)
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    c.restore()


# ---------------- docu accents ----------------
def marker_line(c, x0, y0, x1, y1, u, w=22, wob=5, a=0.95, colr=RED_M):
    if u <= 0 or a <= 0: return
    p = skia.Path(); p.moveTo(x0, y0)
    for s in range(1, 9):
        v = s / 8 * clamp(u); p.lineTo(lerp(x0, x1, v) + wob * math.sin(s * 1.7), lerp(y0, y1, v) + wob * math.cos(s * 2.3))
    c.drawPath(p, paint(colr, a, stroke=w))


def marker_x(c, cx, cy, r, u, a=0.95):
    for k, (p, q) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        marker_line(c, cx + p[0] * r, cy + p[1] * r, cx + q[0] * r, cy + q[1] * r, clamp(u * 2 - k), 22, a=a)


def marker_circle(c, cx, cy, rx, ry, u, w=12, a=0.95, colr=RED_M):
    if u <= 0 or a <= 0: return
    p = skia.Path(); n = 48; m = int(n * 1.12 * clamp(u)) + 1
    for k in range(m):
        an = -2.2 + k / n * 6.283
        rr = 1 + 0.06 * math.sin(k * 0.4) + 0.05 * k / n
        px, py = cx + rx * rr * math.cos(an), cy + ry * rr * math.sin(an)
        (p.moveTo if k == 0 else p.lineTo)(px, py)
    c.drawPath(p, paint("#000000", 0.35 * a, stroke=w + 6, blur=5))
    c.drawPath(p, paint(colr, a, stroke=w))


def stamp(c, txt, x, y, u, rot=-8, size=96, colr=RED_M):
    if u <= 0: return
    s = eback(clamp(u)); f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 28, -size * 0.95, w / 2 + 28, size * 0.35), paint("#0b0f14", 0.62))
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 28, -size * 0.95, w / 2 + 28, size * 0.35), paint(colr, 1, stroke=10))
    c.drawString(txt, -w / 2, 0, f, paint(colr))
    c.restore()


def label(c, txt, x, y, k, colr=HI, size=44, anchor=None):
    if k <= 0: return
    f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    if anchor:
        ax, ay = anchor; u = min(1, k * 2)
        c.drawCircle(ax, ay, 9 * u, paint("#ffffff", min(1, k * 2)))
        c.drawLine(ax, ay, lerp(ax, x, u), lerp(ay, y - size * 0.3, u), paint("#ffffff", 0.9 * min(1, k * 2), stroke=4))
    s = 0.8 + 0.2 * eback(clamp(k))
    x = clamp(x, 60 + w / 2 + 14, 920 - w / 2 - 14)
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 14, -size * 0.86, w / 2 + 14, size * 0.3), paint("#000000", 0.35 * k, blur=8))
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 14, -size * 0.86, w / 2 + 14, size * 0.3), paint(colr, k))
    c.drawString(txt, -w / 2, 0, f, paint("#ffffff" if colr == RED_M else "#111111", k))
    c.restore()


def ck(t, t0, t1):
    return window(t, t0, t1, 0.15, 0.08) * min(1, prog(t, t0, 0.15) * 3)


def series_tab(c, t):
    u = eout(prog(t, TAB, 0.3))
    if u <= 0 or t >= VEND - 0.04: return
    f = skia.Font(TF_BLACK, 34); s = "HOW IT WORKS"; w = f.measureText(s)
    c.drawRect(skia.Rect.MakeLTRB(60, 1490, 60 + (w + 36) * u, 1546), paint(HI))
    if u > 0.6: c.drawString(s, 78, 1530, f, paint("#111111"))


def steam(c, t, x, y, strength, scale=1.0, seed=0):
    """soft rising puffs from a spout (strength 0..1)"""
    if strength <= 0.02: return
    rnd = random.Random(seed); n = int(14 * strength) + 2
    for k in range(n):
        ph = (t * (0.55 + 0.25 * rnd.random()) + rnd.random()) % 1.0
        r = (18 + 70 * ph) * scale * (0.6 + 0.6 * strength)
        px = x + (40 * ph + 25 * math.sin(t * 2.3 + k)) * scale * (1 if seed % 2 == 0 else -1) * 0.6
        py = y - 300 * ph * scale * (0.5 + 0.7 * strength)
        a = 0.22 * strength * math.sin(math.pi * ph)
        c.drawCircle(px, py, r, paint("#ffffff", a, blur=r * 0.55))


def dial(c, x, y, r, volts, u, colr, a):
    """semi-circle voltmeter 0-250 V, needle swings to `volts`"""
    if a <= 0: return
    c.save()
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - r - 40, y - r - 40, x + r + 40, y + 120), 26, 26), paint("#0c1016", 0.86 * a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - r - 40, y - r - 40, x + r + 40, y + 120), 26, 26), paint("#ffffff", 0.25 * a, stroke=3))
    arc = skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r)
    c.drawArc(arc, 180, 180, False, paint("#ffffff", 0.18 * a, stroke=22))
    frac = clamp(volts / 250.0) * eout(clamp(u))
    c.drawArc(arc, 180, 180 * frac, False, paint(colr, a, stroke=22))
    f = skia.Font(TF_BOLD, 24)
    for v in (0, 100, 200):
        an = math.pi + math.pi * v / 250
        tx, ty = x + (r - 44) * math.cos(an), y + (r - 44) * math.sin(an)
        s = str(v); c.drawString(s, tx - f.measureText(s) / 2, ty + 8, f, paint("#ffffff", 0.6 * a))
    an = math.pi + math.pi * frac + 0.05 * math.sin(u * 30) * (1 - clamp(u))
    c.drawLine(x, y, x + (r - 8) * math.cos(an), y + (r - 8) * math.sin(an), paint("#ffffff", a, stroke=8))
    c.drawCircle(x, y, 14, paint("#ffffff", a))
    big = skia.Font(TF_BLACK, 92); s = f"{int(round(volts * eout(clamp(u))))} V"; w = big.measureText(s)
    c.drawString(s, x - w / 2, y + 100, big, paint(colr, a))
    c.restore()


def current_dots(c, t, pts, t0, a, colr=HI, speed=0.55):
    """glowing dots flowing plug -> kettle along the tracked cord (same speed on both cords = same current)"""
    if a <= 0 or len(pts) < 2: return
    L = [0.0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(x1 - x0, y1 - y0))
    tot = L[-1]
    if tot < 10: return
    def at(s):
        for k in range(1, len(L)):
            if L[k] >= s:
                u = (s - L[k - 1]) / max(1e-6, L[k] - L[k - 1])
                return lerp(pts[k - 1][0], pts[k][0], u), lerp(pts[k - 1][1], pts[k][1], u)
        return pts[-1]
    gap = 46.0; off = ((t - t0) * speed * 300) % gap
    s = off
    while s < tot:
        x, y = at(s); fade = clamp(s / 40) * clamp((tot - s) / 40)
        c.drawCircle(x, y, 13, paint(colr, 0.45 * a * fade, blur=9)); c.drawCircle(x, y, 6.5, paint(colr, a * fade))
        s += gap


def bar(c, x, y, wmax, frac, colr, a, txt):
    if a <= 0: return
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x, y, x + wmax, y + 46), 23, 23), paint("#0c1016", 0.97 * a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x, y, x + wmax, y + 46), 23, 23), paint("#ffffff", 0.3 * a, stroke=3))
    if frac > 0.02:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x + 5, y + 5, x + 5 + (wmax - 10) * frac, y + 41), 18, 18), paint(colr, a))
    f = skia.Font(TF_BLACK, 40); tw = f.measureText(txt)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 8, y - 56, x + tw + 12, y - 6), 10, 10), paint("#0c1016", 0.97 * a))
    c.drawString(txt, x, y - 16, f, paint("#ffffff", a))


def race_clock(c, x, y, secs, done, colr, a, name=""):
    if a <= 0: return
    r = 100
    c.drawCircle(x, y, r + 26, paint("#0c1016", 0.85 * a))
    c.drawCircle(x, y, r, paint("#ffffff", 0.16 * a, stroke=16))
    arc = skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r)
    c.drawArc(arc, -90, 360 * clamp(secs / 240.0), False, paint(colr, a, stroke=16))
    m, s = int(secs) // 60, int(secs) % 60
    f = skia.Font(TF_BLACK, 66); txt = f"{m}:{s:02d}"; w = f.measureText(txt)
    c.drawString(txt, x - w / 2, y + 14, f, paint("#ffffff", a))
    fs = skia.Font(TF_BLACK, 30); ws = fs.measureText(name)
    c.drawString(name, x - ws / 2, y + 58, fs, paint(colr, a))
    if done > 0:
        c.drawCircle(x, y, r + 26 + 18 * eout(done), paint(colr, 0.6 * a * (1 - done), stroke=6))


# ---------------- overlays per section ----------------
def over_kettles_wide(c, t, tags=True):
    """steam on both spouts + UK / USA tags under the kettles (shared by the wide shots)"""
    ts = src_time(t)
    uk_on = 1.0 if not (C_RACE <= ts < C_STOVE) else 1 - prog(ts, UK_DONE, 0.6)
    ux, uy = tp(t, "uk_spout"); sx, sy = tp(t, "us_spout")
    steam(c, t, ux, uy, max(uk_on, 0.25 if C_RACE <= ts < C_STOVE and ts > UK_DONE else 0) * 1.0, 1.5, 2)
    steam(c, t + 0.37, ux + 20, uy - 20, max(uk_on, 0) * 0.8, 1.2, 6)
    steam(c, t, sx, sy, 0.12, 0.8, 3)
    if tags:
        (lx, ly), (rx, ry) = tp(t, "uk_elem"), tp(t, "us_elem")
        k = 1 - prog(ts, SOCKET - 0.45, 0.2) if ts < C_US else 1.0
        label(c, "UK", lx, ly + 70, k, "#ffffff", 50)
        label(c, "USA", rx, ry + 70, k, "#ffffff", 50)


def grey_us(c, t, k):
    """desaturate + darken the US half (the kettle 'isn't really there')"""
    if k <= 0: return
    img = plate(int(round(src_time(t) * 30)))
    if img is None: return
    z, cx, cy = view(t)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(545, 0, W, H))
    c.translate(cx, cy); c.scale(z, z); c.translate(-W / 2, -H / 2)
    m = [0.2126, 0.7152, 0.0722, 0, 0] * 3 + [0, 0, 0, 1, 0]
    m = [v * 0.45 if i % 5 < 3 and i < 15 else v for i, v in enumerate(m)]
    p = skia.Paint(); p.setAlphaf(k); p.setColorFilter(skia.ColorFilters.Matrix(m))
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.CubicResampler.Mitchell()), p)
    c.restore()


def over_hook(c, t):
    grey_us(c, t, lerp(0.7, 1.0, eout(prog(t, MOSTLY - 0.1, 0.35))) * (1 - prog(t, SOCKET - 0.2, 0.3)))
    over_kettles_wide(c, t)
    mx, my = tp(t, "us_mid")
    mx = min(mx, 860)
    marker_x(c, mx, my - 20, 120, prog(t, MOSTLY - 0.05, 0.4), a=0.95 * (1 - prog(t, TEA - 0.2, 0.12)))
    # line 2: not the tea -> red X on both mugs, then circles on the sockets
    xa = window(t, TEA - 0.05, SOCKET - 0.1, 0.1, 0.25)
    for key in ("uk_mug", "us_mug"):
        x, y = tp(t, key); marker_x(c, x, y, 70, prog(t, TEA - 0.05, 0.35), a=0.95 * xa)
    sa = window(t, SOCKET + 0.05, C_US, 0.15, 0.05)
    for key in ("uk_plate", "us_plate"):
        x, y = tp(t, key)
        marker_circle(c, x, y, 150 if key == "uk_plate" else 90, 110, prog(t, SOCKET + 0.05, 0.45), a=0.95 * sa)


def over_sockets(c, t):
    if t < C_UK:
        x, y = tp(t, "us_sock")
        a = ck(t, C_US + 0.05, C_UK)
        label(c, "USA SOCKET", 540, 1060, a, "#ffffff", 46)
        dial(c, 540, 1330, 190, 120, prog(t, V120 - 0.6, 0.8), COOL, ck(t, V120 - 0.7, C_UK))
    else:
        a = ck(t, C_UK + 0.02, C_WIDE)
        label(c, "UK SOCKET", 540, 1060, a, "#ffffff", 46)
        dial(c, 540, 1330, 190, 230, prog(t, C_UK + 0.15, 0.9), WARM, ck(t, C_UK + 0.1, C_WIDE))


def over_current(c, t):
    over_kettles_wide(c, t, tags=False)
    a = ck(t, CURRENT - 0.35, C_UKK)
    current_dots(c, t, cord(t, "uk"), CURRENT - 0.35, a)
    current_dots(c, t, cord(t, "us"), CURRENT - 0.35, a)
    label(c, "SAME CURRENT", 540, 640, ck(t, CURRENT, TWICE - 0.1), HI, 48)
    # power bars: same current x more volts = UK bar twice as long
    pa = ck(t, TWICE - 0.25, C_UKK)
    if pa > 0:
        c.drawRect(skia.Rect.MakeLTRB(0, 1080, W, H), paint(shader=linear((0, 1080), (0, 1240), [col("#05080c", 0), col("#05080c", 0.72 * pa)])))
        g = eout(prog(t, TWICE - 0.1, 0.6))
        bar(c, 150, 1250, 720, 1.0 * g, WARM, pa, "UK POWER")
        bar(c, 150, 1400, 720, 0.5 * g, COOL, pa, "USA POWER")
        stamp(c, "2x", 800, 1240, prog(t, TWICE + 0.35, 0.3), rot=-8, size=88, colr=HI)


def big_watts(c, t, txt, colr, t0, t1, tag, pre=""):
    a = ck(t, t0, t1)
    if a <= 0: return
    s = 0.85 + 0.15 * eback(clamp(prog(t, t0, 0.35)))
    f = skia.Font(TF_BLACK, 150); w = f.measureText(txt)
    c.save(); c.translate(540, 1330); c.scale(s, s)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2 - 40, -150, w / 2 + 40, 50), 30, 30), paint("#0c1016", 0.72 * a))
    c.drawString(txt, -w / 2 + 4, 4, f, paint("#000000", 0.5 * a, blur=10))
    c.drawString(txt, -w / 2, 0, f, paint(colr, a))
    if pre:
        fp = skia.Font(TF_BLACK, 52); wp = fp.measureText(pre)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-wp / 2 - 18, -222, wp / 2 + 18, -160), 12, 12), paint(colr, a))
        c.drawString(pre, -wp / 2, -172, fp, paint("#111111", a))
    c.restore()
    label(c, tag, 540, 1460, a, "#ffffff", 48)


def over_dive(c, t):
    if t < C_USK:
        big_watts(c, t, "3,000 W", WARM, W3000 - 0.2, C_USK - 0.1, "UK KETTLE", "UP TO")
    else:
        big_watts(c, t, "1,500 W", COOL, W1500 - 0.15, C_RACE, "US KETTLE")


def over_race(c, t):
    over_kettles_wide(c, t, tags=False)
    a = ck(t, C_RACE + 0.05, C_STOVE)
    if a <= 0: return
    st = C_RACE + 0.15
    uk = min(120.0, max(0.0, (t - st) * RATE)); us = min(236.0, max(0.0, (t - st) * RATE))
    (lx, ly), (rx, ry) = tp(t, "uk_mid"), tp(t, "us_mid")
    race_clock(c, lx, 1250, uk, prog(t, UK_DONE - 0.05, 0.5), WARM, a, "UK")
    race_clock(c, rx, 1250, us, prog(t, st + 236 / RATE, 0.5), COOL, a, "USA")
    label(c, "DONE", lx, 1440, ck(t, UK_DONE, C_STOVE), HI, 46)
    label(c, "STILL GOING", rx, 1440, ck(t, UK_DONE + 0.2, st + 236 / RATE - 0.05), "#ffffff", 40)
    label(c, "NEARLY 4 MIN", rx, 1440, ck(t, st + 236 / RATE, C_STOVE), "#ffffff", 40)
    if False: stamp(c, "HALF THE POWER", 540, 600, prog(t, HALF, 0.3) * (1 - prog(t, DOUBLE + 0.6, 0.1)), rot=-5, size=62)


def over_alt(c, t):
    if t < C_MICRO + 0.15:
        x, y = tp(t, "stove_spout")
        steam(c, t, x, y, 0.7, 1.0, 4)
        fx, fy = tp(t, "flame")
        label(c, "STOVE", 540, 1400, ck(t, C_STOVE + 0.35, C_MICRO - 0.1), "#ffffff", 54, anchor=(fx, fy))
    else:
        mx, my = tp(t, "micro")
        label(c, "MICROWAVE", 540, 1400, ck(t, MICRO - 0.05, C_END), "#ffffff", 54, anchor=(mx, my + 120))


def over_end(c, t):
    over_kettles_wide(c, t, tags=t < WALL - 0.3)
    xa = window(t, TEA2 - 0.05, WALL - 0.2, 0.1, 0.2)
    for key in ("uk_mug", "us_mug"):
        x, y = tp(t, key); marker_x(c, x, y, 70, prog(t, TEA2 - 0.05, 0.35), a=0.95 * xa)
    k = ck(t, WALL - 0.05, VEND + 0.5)
    if k > 0:
        (ux, uy), (sx, sy) = tp(t, "uk_plate"), tp(t, "us_plate")
        ux = max(ux, 230)
        marker_circle(c, ux, uy, 160, 130, prog(t, WALL - 0.05, 0.4), a=0.95, colr=HI)
        marker_circle(c, sx, sy, 125, 150, prog(t, WALL + 0.1, 0.4), a=0.95, colr=HI)
        label(c, "230 V", ux, uy + 240, k, WARM, 48)
        label(c, "120 V", sx, sy + 250, k, COOL, 48)


def draw_world(c, t):
    draw_plate(c, t)
    if t >= VEND:                                        # hard cut back to the opening frame (same tags as frame 0)
        grey_us(c, t, 0.7); over_kettles_wide(c, t); return
    if t < C_US: over_hook(c, t)
    elif t < C_WIDE: over_sockets(c, t)
    elif t < C_UKK: over_current(c, t)
    elif t < C_RACE: over_dive(c, t)
    elif t < C_STOVE: over_race(c, t)
    elif t < C_END: over_alt(c, t)
    else: over_end(c, t)


KWCOL = {"kettles": HI, "mostly": RED_M, "tea": RED_M, "wall": HI, "120": COOL, "230": WARM, "current": HI, "twice": WARM,
         "3,000": WARM, "1,500": COOL, "half": RED_M, "double": RED_M, "four": COOL, "two": WARM, "stove": "#FFFFFF",
         "microwave": "#FFFFFF", "the wall was": HI}
CAPS = Captions(P, KWCOL, {"not.", "tea.", "230.", "two.", "was."}, DUR, solid=True, dim_amt=0.3)


def caption_strike(c, t):
    st = TEA + 0.3
    if not (st < t < p0(3) + 0.1): return
    ws = [o for o in CAPS.layouts[2]["words"] if o["w"]["w"].lower().strip(".") == "tea"]
    if not ws: return
    a = 1 - prog(t, p0(3) - 0.12, 0.16)
    x0 = ws[0]["x"] - 10; x1 = ws[-1]["x"] + ws[-1]["ww"] + 10; y = ws[0]["y"] - 24
    marker_line(c, x0, y + 4, x1, y - 6, eout(prog(t, st, 0.3)), 12, 2, 0.95 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((TEA + 0.3, 7), (TWICE + 0.35, 8), (UK_DONE, 7), (WALL, 9)):
        d = t - ti
        if 0 <= d < 0.3:
            amp = amp0 * (1 - d / 0.3); sx += amp * math.sin(d * 97); sy += amp * math.cos(d * 83)
    c.save(); c.translate(sx, sy); draw_world(c, t); c.restore()
    vignette(c, False)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 640), paint(shader=linear((0, 0), (0, 640), [col("#05080c", 0.8), col("#05080c", 0.55), col("#05080c", 0)], [0, 0.6, 1])))
    if t < VEND:
        CAPS.draw(c, t, False)
        caption_strike(c, t)
    series_tab(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    st = C_RACE + 0.15
    ev = [("hit", 0.0), ("whoosh", 0.02), ("pop", KETTLES), ("paper", MOSTLY), ("paper", TEA + 0.05), ("hit", TEA + 0.3),
          ("whoosh", SOCKET - 0.3), ("pop", SOCKET + 0.1), ("whoosh", C_US), ("tick", V120), ("whoosh", C_UK), ("ding", V230 + 0.2),
          ("whoosh", C_WIDE), ("tick", CURRENT), ("pop", TWICE), ("hit", TWICE + 0.35), ("whoosh", C_UKK), ("hit", W3000),
          ("whoosh", C_USK - 0.15), ("pop", W1500), ("whoosh", C_RACE), ("tick", st + 0.4), ("tick", st + 0.9),
          ("ding", UK_DONE), ("tick", UK_DONE + 0.5), ("tick", UK_DONE + 1.0), ("ding", st + 236 / RATE),
          ("whoosh", C_STOVE), ("pop", STOVE), ("whoosh", C_MICRO), ("ding", MICRO + 0.1), ("whoosh", C_END),
          ("paper", TEA2), ("riser", WALL - 1.3), ("hit", WALL), ("whoosh", VEND - 0.05)]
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
        pr.stdin.write(motion_blur_frame(frame, fi / FPS, n=int(os.environ.get("HIW_MB", "3"))).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.rename(tmp, out)
