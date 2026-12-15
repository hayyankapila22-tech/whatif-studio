"""D22 — Why sunlight makes you sneeze (slate row 2, made day-ahead for 2026-12-16). HOOK-FIRST + PREMIUM.
Hero: ONE Blender scene (shot.py) — x-ray head walks from shade into blazing sun and sneezes; inside, light pulses run down the
eye nerve (cyan) and spark across onto the neighbouring sneeze nerve (orange). Sunglasses slide on at the end.
2D (engine.py): docu accents tracked onto the 3D (shot/track.json), captions, two full-screen inserts (family tree; 1-in-4 grid).
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> vo_full.mp3 -> timings.json.
Sources (checked 2026-12-15): Cleveland Clinic "Why does the sun make me sneeze" (18-35 %, dominant trait, sunglasses);
PBS NewsHour "Does the sun make you sneeze?" (10-35 %, crossed trigeminal/optic signals, optic nerve constricts the pupils);
Scientific American (crossed wires, harmless, sunglasses); Healthline. Owner rules: plain words, no studies on screen.
"""
import math, sys, os, json, subprocess, random, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#E5332A"; HI = "#FFD92E"; OPT = "#39C6FF"; TRI = "#FF7A1F"; SUNC = "#FFB347"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 step into bright sun | 1 and some people sneeze | 2 every time | 3 it's not allergies | 4 it's crossed wires
# 5 bright light sends a signal along your eye nerve | 6 that makes your pupils shrink | 7 right next to that nerve
# 8 runs the one that triggers sneezes | 9 in some people | 10 the light signal spills over | 11 and the sneeze fires
# 12 it runs in families | 13 one parent can pass it on | 14 about one in four people have it | 15 and it's harmless
# 16 want to stop it? | 17 sunglasses
SUNW = wt(0, 3); SNZW = kw(1); SNZ1 = SNZW + 0.12; EVERYW = wt(2, 0); SNZ2 = wt(2, 1) + 0.05; L2 = p0(3); ALLW = kw(3)
CROSSW = kw(4); B0 = p0(5) - 0.14; EYEW = wt(5, 7); SIGW = wt(5, 4); PUPW = kw(6); SHRINKW = kw(6, 1); C0 = p0(7) - 0.14
NEXTW = wt(7, 1); TRIGW = kw(8); D0 = p0(9) - 0.14; SPILLW = kw(10); FIREW = kw(11); INS0 = p0(12) - 0.12
FAMW = kw(12, 2); PARW = wt(13, 1); PASSW = wt(13, 3); INS1 = p0(14) - 0.12; FOURW = kw(14, 2); HARMW = kw(15)
G0 = p0(16) - 0.14; GLASSW = kw(17); H0 = DUR - 0.3; SNZ0 = 0.08
VEND = H0
TAB = 2.0

# ---------------- Blender frames ----------------
SHOT = f"{D}/shot"
TRACK = {int(k): v for k, v in json.load(open(f"{SHOT}/track.json")).items()}
_AVAIL = sorted(int(f[:4]) for f in os.listdir(SHOT) if f[:4].isdigit() and f.endswith(".png"))
_CACHE = {}
CUTS = (0.0, B0, C0, D0, INS0, INS1, G0, H0)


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
    if t < B0:
        return lerp(1.0, 1.06, eio(prog(t, 0, B0))), 540, 960
    if D0 <= t < INS0:
        return 1.0 + 0.08 * eio(prog(t, D0, FIREW - D0)), 540, 960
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
    u = eout(prog(t, TAB, 0.3)); a = 1 - prog(t, VEND - 0.25, 0.2)
    if u <= 0 or a <= 0: return
    f = skia.Font(TF_BLACK, 34); s = "HOW IT WORKS"; w = f.measureText(s)
    c.drawRect(skia.Rect.MakeLTRB(60, 1490, 60 + (w + 36) * u, 1546), paint(HI, a))
    if u > 0.6: c.drawString(s, 78, 1530, f, paint("#111111", a))


def burst(c, x, y, t, t0, colr="#ffffff", n=10, r0=40, r1=170):
    u = prog(t, t0, 0.45)
    if u <= 0 or u >= 1: return
    for k in range(n):
        an = k / n * 6.283 + 0.3
        a0, a1 = lerp(r0, r1, eout(u) * 0.55), lerp(r0, r1, eout(u))
        c.drawLine(x + math.cos(an) * a0, y + math.sin(an) * a0, x + math.cos(an) * a1, y + math.sin(an) * a1,
                   paint(colr, 0.9 * (1 - u), stroke=9))


def rings(c, x, y, t, t0, colr=TRI, n=3, rmax=150, per=0.55, a=0.9):
    """expanding alarm rings, repeating every per seconds from t0"""
    if t < t0: return
    for k in range(n):
        u = ((t - t0) / per - k / n) % 1.0
        c.drawCircle(x, y, 20 + rmax * eout(u), paint(colr, a * (1 - u), stroke=8))


# ---------------- 3D scene overlays ----------------
def sun_flare(c, t, amt):
    """warm sun bloom from the top-right while in the sun"""
    if amt <= 0: return
    c.drawCircle(1080, 260, 900, paint(shader=radial(1080, 260, 900, [col(SUNC, 0.38 * amt), col(SUNC, 0.12 * amt), col(SUNC, 0)], [0, 0.45, 1])))
    # the sun itself: a blazing disc in the top-right corner with slowly turning rays aimed at the face
    sx_, sy_ = 960, 560
    for k in range(14):
        an = k / 14 * 6.283 + t * 0.25
        ln = 260 + 90 * math.sin(k * 1.7 + t * 2)
        c.drawLine(sx_ + math.cos(an) * 110, sy_ + math.sin(an) * 110, sx_ + math.cos(an) * ln, sy_ + math.sin(an) * ln,
                   paint("#FFE9B0", 0.35 * amt, stroke=10, blur=6))
    c.drawCircle(sx_, sy_, 150, paint("#FFD27A", 0.45 * amt, blur=40))
    c.drawCircle(sx_, sy_, 86, paint("#FFF6DC", 0.95 * amt, blur=4))
    for k, (d, r, a) in enumerate(((0.35, 60, 0.18), (0.55, 34, 0.22), (0.8, 90, 0.1))):
        x = lerp(sx_, 200, d); y = lerp(sy_, 1500, d)
        c.drawCircle(x, y, r, paint("#FFE2A8", a * amt))


def sun_amt(t):
    tt = t if t < H0 else t - DUR
    if tt < 0: return eio(prog(tt, -0.3, 0.25))
    if tt < INS0: return 1.0
    if t >= G0: return 1.0 - 0.6 * eio(prog(t, GLASSW + 0.1, 0.5))
    return 0.0


def sneeze_word(c, t, t0, x, y, size=120):
    u = prog(t, t0, 0.22) * (1 - prog(t, t0 + 0.75, 0.2))
    if u <= 0: return
    f = skia.Font(TF_BLACK, size); s = "ACHOO!"; w = f.measureText(s)
    x = max(70 + w / 2, min(1010 - w / 2, x))
    c.save(); c.translate(x, y); c.rotate(-8); c.scale(eback(u), eback(u))
    c.drawString(s, -w / 2 + 6, 6, f, paint("#000000", 0.5)); c.drawString(s, -w / 2, 0, f, paint("#ffffff"))
    c.restore()


def scene_3d(c, t):
    draw_shot(c, t)
    sun_flare(c, t, sun_amt(t))
    if t < B0 or t >= H0:
        ex, ey = tr("eye", t); nx, ny = tr("nose", t)
        if t < B0:
            u = eout(prog(t, 0.6, 0.35)) * (1 - prog(t, SNZ1 - 0.2, 0.2))
            if u > 0:
                marker_circle(c, ex, ey, 80, 70, u, w=8, colr="#ffffff", a=0.9)
            sneeze_word(c, t, SNZ0 - 0.2, nx + 160, ny + 40, size=130)
            sneeze_word(c, t, SNZ1, nx + 160, ny + 40)
            sneeze_word(c, t, SNZ2, nx + 120, ny - 60, size=100)
            label(c, "EVERY TIME", 540, 1330, ck(t, EVERYW, L2 - 0.1), col_=HI, size=56, center=True)
            uf = prog(t, ALLW - 0.05, 0.25) * (1 - prog(t, CROSSW - 0.12, 0.2))
            stamp(c, "ALLERGIES", 540, 1260, uf, rot=-7, size=100)
            marker_x(c, 540, 1215, 170, prog(t, ALLW + 0.3, 0.3), a=0.95 * (1 - prog(t, CROSSW - 0.12, 0.2)))
            stamp(c, "CROSSED WIRES", 540, 1280, prog(t, CROSSW + 0.05, 0.25) * (1 - prog(t, B0 - 0.2, 0.2)), rot=-6, size=88, colr=HI)
    if B0 <= t < C0:
        ex, ey = tr("eye", t); ox, oy = tr("optic", t)
        callout(c, ox, oy, 1000, 1240, "EYE NERVE", ck(t, EYEW - 0.1, C0), col_=OPT, size=56)
        marker_circle(c, ex, ey, 150, 150, prog(t, PUPW - 0.1, 0.4), w=10, colr="#ffffff", a=0.9 * window(t, PUPW - 0.1, C0, 0.2, 0.2))
        lb = ck(t, SHRINKW - 0.05, C0)
        if lb > 0: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(300, 738, 780, 838), 14, 14), paint("#05080c", 0.75 * lb))
        label(c, "PUPIL SHRINKS", 540, 760, lb, col_=HI, size=54, center=True)
    if C0 <= t < D0:
        ox, oy = tr("optic", t); tx, ty = tr("trigem", t)
        callout(c, ox, oy, 1000, 760, "EYE NERVE", ck(t, C0 + 0.1, D0), col_=OPT, size=52)
        callout(c, tx, ty, 1000, 1250, "SNEEZE NERVE", ck(t, TRIGW - 0.1, D0), col_=TRI, size=52)
    if D0 <= t < INS0:
        cx, cy = tr("cross", t)
        marker_circle(c, cx, cy, 120, 95, prog(t, D0 + 0.3, 0.4), w=10, colr="#ffffff", a=0.9 * (1 - prog(t, FIREW - 0.3, 0.2)))
        burst(c, cx, cy, t, SPILLW + 0.1, HI, n=12, r0=50, r1=200)
        label(c, "SPILLS OVER", cx - 170, cy + 150, ck(t, SPILLW, FIREW - 0.2), col_=HI, size=56)
        nx, ny = tr("nose", t)
        sneeze_word(c, t, FIREW + 0.05, nx + 120, ny + 60, size=130)


# ---------------- insert 1: it runs in families (one parent passes it on) ----------------
def person(c, x, y, s, lit, a=1.0):
    """glassy x-ray head + shoulders (same look as the 3D head); sneezers glow with a warm core"""
    rim = "#9FD8FF"; hx, hy, hr = x, y - 70 * s, 34 * s
    p = skia.Path(); p.moveTo(x - 50 * s, y + 40 * s); p.cubicTo(x - 50 * s, y - 30 * s, x + 50 * s, y - 30 * s, x + 50 * s, y + 40 * s); p.close()
    for path_draw in ((lambda pt: c.drawPath(p, pt)), (lambda pt: c.drawCircle(hx, hy, hr, pt))):
        path_draw(paint(rim, 0.12 * a)); path_draw(paint(rim, 0.85 * a, stroke=max(2, 4 * s)))
    if lit:
        c.drawCircle(hx, hy, hr * 1.9, paint(HI, 0.22 * a, blur=18 * s))
        c.drawCircle(hx, hy, hr * 0.62, paint(HI, a))
        c.drawCircle(hx, hy, hr * 1.25, paint(HI, 0.6 * a, stroke=4))
    else:
        c.drawCircle(hx, hy, hr * 0.45, paint("#5b6b7d", 0.8 * a))


def scene_family(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(540, 960, 1300, [col("#1b2430"), col("#0e141b"), col("#06090d")], [0, 0.55, 1])))
    z = 1.14 + 0.05 * eio(prog(t, INS0, INS1 - INS0))
    c.save(); c.translate(540, 1080); c.scale(z, z); c.translate(-540, -1030)
    pa = eout(prog(t, INS0 + 0.05, 0.3)); lit_p = prog(t, PARW - 0.05, 0.2) > 0.5
    person(c, 380, 930, 1.2, lit_p, pa); person(c, 700, 930, 1.2, False, pa)
    c.drawLine(380, 1010, 700, 1010, paint("#ffffff", 0.5 * pa, stroke=5)); c.drawLine(540, 1010, 540, 1110, paint("#ffffff", 0.5 * pa, stroke=5))
    kids_a = eout(prog(t, PASSW - 0.4, 0.35))
    c.drawLine(240, 1110, 840, 1110, paint("#ffffff", 0.5 * kids_a, stroke=5))
    for k, x in enumerate((240, 440, 640, 840)):
        c.drawLine(x, 1110, x, 1170, paint("#ffffff", 0.5 * kids_a, stroke=5))
        lit = k in (0, 2) and prog(t, PASSW + 0.1 + 0.12 * k, 0.15) > 0.5
        person(c, x, 1300, 0.95, lit, kids_a)
    c.restore()
    f = skia.Font(TF_BLACK, 50); s = "RUNS IN FAMILIES"
    label(c, s, 540, 720, eout(prog(t, FAMW - 0.1, 0.3)), col_=HI, size=50, center=True)
    if lit_p:
        callout(c, 335, 1024, 70, 1044, "ONE PARENT", ck(t, PARW, INS1), right=False, col_=HI, size=44)


# ---------------- insert 2: about one in four ----------------
def scene_grid(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(540, 960, 1300, [col("#1b2430"), col("#0e141b"), col("#06090d")], [0, 0.55, 1])))
    lit_set = {1, 6, 8, 13, 19}
    for k in range(20):
        r, q = divmod(k, 4)
        x = 230 + q * 207; y = 930 + r * 128
        a = eout(prog(t, INS1 + 0.03 * k, 0.25))
        lit = k in lit_set and prog(t, FOURW + 0.05 + 0.06 * sorted(lit_set).index(k), 0.12) > 0.5
        person(c, x, y, 0.62, lit, a)
    f = skia.Font(TF_BLACK, 110); s = "ABOUT 1 IN 4"; u = prog(t, FOURW, 0.25) * (1 - prog(t, HARMW - 0.1, 0.15))
    if u > 0:
        w = f.measureText(s)
        c.save(); c.translate(540, 760); c.scale(eback(u), eback(u))
        c.drawString(s, -w / 2 + 6, 6, f, paint("#000000", 0.5)); c.drawString(s, -w / 2, 0, f, paint(HI)); c.restore()
    stamp(c, "HARMLESS", 540, 790, prog(t, HARMW, 0.25), rot=-5, size=110, colr=HI)


# ---------------- assembly ----------------
def flash(c, t, t0, d=0.14):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", 0.3 * (1 - u)))


def footnote(c, t):
    fa = window(t, INS1, H0 + 0.1, 0.3, 0.2)
    if fa <= 0: return
    f = skia.Font(TF_BOLD, 32); s_ = "Educational only, not medical advice."; w_ = f.measureText(s_)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(540 - w_ / 2 - 14, 568, 540 + w_ / 2 + 14, 614), 10, 10), paint("#05080c", 0.7 * fa))
    c.drawString(s_, 540 - w_ / 2, 602, f, paint("#ffffff", 0.85 * fa))


def draw_world(c, t):
    if INS0 <= t < INS1: scene_family(c, t); flash(c, t, INS0); return
    if INS1 <= t < G0: scene_grid(c, t); flash(c, t, INS1); return
    scene_3d(c, t)
    for cu in (B0, C0, D0, G0): flash(c, t, cu)
    if G0 <= t < H0:
        gx, gy = tr("glasses", t)
        callout(c, gx, gy, 1000, 1250, "SUNGLASSES", ck(t, GLASSW + 0.15, H0 + 0.2), col_=HI, size=56)
        stamp(c, "NO ACHOO", 560, 1430, prog(t, GLASSW + 0.3, 0.25) * (1 - prog(t, H0 - 0.15, 0.15)), rot=-6, size=92, colr=HI)



KWCOL = {"sneeze.": "#ffffff", "allergies.": RED_M, "crossed": HI, "wires.": HI, "pupils": HI, "shrink.": HI, "triggers": TRI,
         "sneezes.": TRI, "spills": HI, "over,": HI, "fires.": TRI, "runs": HI, "in": HI, "families:": HI, "one": HI, "four": HI,
         "harmless.": HI, "sunglasses.": HI}
CAPS = Captions(P, KWCOL, {"sneeze.", "allergies.", "fires.", "four", "sunglasses."}, DUR, solid=True, dim_amt=0.3)


def caption_strike(c, t):
    """red marker strike through 'allergies' in the line-2 caption (the twist)"""
    st = ALLW + 0.3
    if not (st < t < p0(4) - 0.02): return
    for L in CAPS.layouts:
        for o in L["words"]:
            if o["w"]["w"].lower().startswith("allergies") and o["w"]["t0"] == ALLW:
                marker_line(c, o["x"] - 10, o["y"] - 22, o["x"] + o["ww"] + 10, o["y"] - 30, eout(prog(t, st, 0.25)), 12, 2, 0.95)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((0.0, 6), (SNZ1, 16), (SNZ2, 12), (ALLW + 0.3, 8), (SHRINKW, 6), (SPILLW + 0.1, 8), (FIREW + 0.05, 16),
                     (FOURW, 8), (GLASSW + 0.2, 8)):
        d = t - ti
        if 0 <= d < 0.3:
            amp = amp0 * (1 - d / 0.3); sx += amp * math.sin(d * 97); sy += amp * math.cos(d * 83)
    c.save(); c.translate(sx, sy); draw_world(c, t); c.restore()
    vignette(c, False)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 660), paint(shader=linear((0, 0), (0, 660), [col("#05080c", 0.85), col("#05080c", 0.6), col("#05080c", 0)], [0, 0.65, 1])))
    if t < VEND:
        CAPS.draw(c, t, False)
        caption_strike(c, t)
    footnote(c, t)
    series_tab(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("hit", 0.0), ("whoosh", 0.1), ("riser", SNZ1 - 1.1), ("hit", SNZ1), ("whoosh", SNZ1 + 0.05), ("hit", SNZ2),
          ("whoosh", L2 - 0.25), ("hit", ALLW + 0.05), ("paper", ALLW + 0.3), ("pop", CROSSW + 0.05), ("whoosh", B0), ("tick", SIGW),
          ("pop", EYEW), ("ding", SHRINKW + 0.05), ("whoosh", C0), ("tick", NEXTW), ("pop", TRIGW), ("whoosh", D0),
          ("riser", FIREW - 1.0), ("hit", SPILLW + 0.1), ("hit", FIREW + 0.05), ("whoosh", FIREW + 0.1), ("whoosh", INS0),
          ("pop", PARW), ("pop", PASSW + 0.1), ("pop", PASSW + 0.34), ("whoosh", INS1), ("ding", FOURW + 0.05), ("hit", HARMW + 0.05),
          ("whoosh", G0), ("pop", GLASSW + 0.2), ("ding", GLASSW + 0.3), ("whoosh", H0 - 0.05)]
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
