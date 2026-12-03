"""D10 — Why OJ tastes awful after brushing (remake of HIW06). HOOK-FIRST format (owner 2026-12-02, plan "Hook-First Shorts Plan").
Built on d09's structure (hook shot, docu accents, captions, hard cut back to the opening) + hiw06's drawn parts (foam, mint leaf,
OJ glass, toothbrush, taste-bud receptors) imported from episodes/hiw06_orange_juice/episode.py.
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> timings.json via tools/el_timings.py. Every beat is timed from the word times.
Sources (re-checked 2026-12-04):
 - Colgate "Orange Juice and Toothpaste": SLS makes the foam, suppresses the sweet receptors and breaks up phospholipids,
   the fatty compounds that help reduce bitter tastes; fix = eat/drink first, then brush, or SLS-free toothpaste.
 - Live Science "Why Does OJ Taste Bad After You Brush Your Teeth?" (Guy Crosby; 1980 Chemical Senses paper): effects dissipate
   "on the order of minutes"; the SLS dissolves away with saliva.
 - Scientific American "Why does orange juice taste bad after you brush your teeth?".
Owner rules: plain words, no studies on screen.
"""
import math, sys, os, json, subprocess, random, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *
_spec = importlib.util.spec_from_file_location("h6", os.path.join(HERE, "..", "hiw06_orange_juice", "episode.py"))
h6 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(h6)

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
ORANGE = "#FF9F1C"; RED_M = "#E5332A"; HI = "#FFD92E"; SWEET = h6.SWEET; PURPLE = h6.PURPLE; FOAMB = h6.FOAMB
SOUR_C = "#B7F34A"; SPIT_C = "#7FD6F5"; SOAP_C = "#4C8DFF"; MINT_C = "#3EE6A8"


def p0(i): return P[i]["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 hook | 1 here's why | 2 not the mint | 3 foam switches off sweet | 4 soap in it | 5 makes all that foam
#             6 jams sweet buds | 7 sugar silent | 8 strips fatty layer | 9 keeps bitter quiet | 10 juice hits tongue
#             11 sour and bitter | 12 good news | 13 wears off, spit | 14 drink first | 15 or wait after you brush
JUICE = kw(0, 0); WHY = p0(1); L2 = p0(2); MINT = kw(2); L3 = p0(3); FOAMT = kw(3); SWEET0 = wt(3, 5)
L4 = p0(4); SOAP = kw(4); L5 = p0(5); ALLFOAM = wt(5, 4)
L6 = p0(6); SWEETT = kw(6); L7 = p0(7); SUGAR = kw(7); SILENT = wt(7, 4)
L8 = p0(8); STRIP = wt(8, 2); FATTY = kw(8); L9 = p0(9); BITTER = kw(9)
L10 = p0(10); TONGUEW = wt(10, 5); SOUR = kw(11, 0); BITTER2 = kw(11, 1)
GOOD = p0(12); L13 = p0(13); MINUTES = kw(13, 0); SPIT = kw(13, 1)
L14 = p0(14); FIRST = kw(14); L15 = p0(15); BRUSH = kw(15)
VEND = P[-1]["t1"] + 0.38          # voice ends -> hard cut back to the opening shot
TAB = 2.0
TCX, TCY = 540, 1000               # tongue centre in the hook shot
LAND = (540, 905)                  # where the juice lands on the tongue
TONGUE = None


def tongue_img():
    global TONGUE
    if TONGUE is None:
        TONGUE = skia.Image.open(f"{D}/tongue.png")
    return TONGUE


def bg_dark(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(W / 2, H * 0.52, 1300, [col("#221a1e"), col("#151114"), col("#09080a")], [0, 0.55, 1])))
    c.drawCircle(820 + 30 * math.sin(t * 0.5), 640, 560, paint(shader=radial(820, 640, 560, [col(ORANGE, 0.10), col(ORANGE, 0)])))
    c.drawCircle(220, 1480 + 30 * math.sin(t * 0.4 + 1), 600, paint(shader=radial(220, 1480, 600, [col(MINT_C, 0.06), col(MINT_C, 0)])))


# ---------------- hook: orange juice pouring onto a foamy tongue ----------------
def tongue_path():
    p = skia.Path(); p.moveTo(-320, -470)
    p.cubicTo(-372, -120, -350, 190, -215, 330); p.cubicTo(-120, 425, 120, 425, 215, 330)
    p.cubicTo(350, 190, 372, -120, 320, -470); p.cubicTo(150, -540, -150, -540, -320, -470); p.close()
    return p


SPL = [(random.Random(400 + k).uniform(-2.6, -0.5), random.Random(500 + k).uniform(0.6, 1.0), random.Random(600 + k).random(),
        random.Random(700 + k).uniform(6, 15)) for k in range(16)]
FOAM_ON = [(random.Random(900 + k).gauss(0, 1), random.Random(950 + k).gauss(0, 1), random.Random(990 + k).uniform(10, 34),
            random.Random(1030 + k).random() * 6.28) for k in range(46)]


MY = 575                     # mouth line (y) in the hook shot
FROTH = [(-250, 60, 1.0), (240, 20, 0.9), (-170, 250, 0.85), (190, 240, 1.0), (10, 330, 0.7), (-280, -160, 0.7), (285, -170, 0.75)]
FR = [(random.Random(1200 + k).gauss(0, 1), random.Random(1300 + k).gauss(0, 1), random.Random(1400 + k).uniform(14, 30)) for k in range(16)]


def froth(c, x, y, s, t):
    """dense white toothpaste froth (opaque, lightly shaded)"""
    c.drawCircle(x, y + 10 * s, 70 * s, paint("#000000", 0.25, blur=14))
    for (u, v, r) in FR:
        bx, by, rr = x + u * 42 * s, y + v * 22 * s, r * s * (1 + 0.04 * math.sin(t * 3 + u * 5))
        c.drawCircle(bx, by, rr, paint(shader=radial(bx - rr * 0.35, by - rr * 0.4, rr * 1.4, [col("#ffffff"), col("#eaf4ff"), col("#b9cfe6")], [0, 0.55, 1])))
        c.drawCircle(bx - rr * 0.3, by - rr * 0.35, rr * 0.22, paint("#ffffff", 0.9))


def mouth_back(c, t):
    c.drawOval(skia.Rect.MakeLTRB(TCX - 380, MY - 150, TCX + 380, MY + 110), paint("#120306"))
    lp = skia.Path(); lp.moveTo(TCX - 400, MY - 10)
    lp.cubicTo(TCX - 300, MY + 170, TCX + 300, MY + 170, TCX + 400, MY - 10)
    c.drawPath(lp, paint("#000000", 0.5, stroke=70, blur=12))
    c.drawPath(lp, paint(shader=linear((0, MY + 60), (0, MY + 150), [col("#e07482"), col("#b8414f"), col("#7d2230")]), stroke=56))


def upper_lip(c, t):
    up = skia.Path(); up.moveTo(TCX - 410, MY - 20)
    up.cubicTo(TCX - 280, MY - 150, TCX - 90, MY - 140, TCX, MY - 112)
    up.cubicTo(TCX + 90, MY - 140, TCX + 280, MY - 150, TCX + 410, MY - 20)
    c.drawPath(up, paint("#000000", 0.55, stroke=70, blur=16))
    c.drawPath(up, paint(shader=linear((0, MY - 160), (0, MY - 60), [col("#f08a96"), col("#c4505e"), col("#8a2a38")]), stroke=58))
    c.drawPath(up, paint("#ffffff", 0.18, stroke=8, blur=3))


def tongue_front(c, t, wob=0.0):
    """big tongue sticking out of a dark mouth, toothpaste foam on it, orange juice puddle spreading from the landing point."""
    mouth_back(c, t)
    c.save(); c.translate(TCX, TCY + 8 * math.sin(t * 2.1)); c.rotate(wob)
    tp = tongue_path()
    c.save(); c.translate(0, 26); c.drawPath(tp, paint("#000000", 0.5, blur=30)); c.restore()
    c.save(); c.clipPath(tp, True)
    img = tongue_img()
    c.drawImageRect(img, skia.Rect.MakeXYWH(0, 0, 1000, 1200), skia.Rect.MakeLTRB(-380, -460, 380, 450), SAMP)
    c.drawRect(skia.Rect.MakeLTRB(-380, -460, 380, 450), paint(shader=radial(-60, -40, 520, [col("#ffffff", 0.10), col("#000000", 0.0), col("#3a0610", 0.55)], [0, 0.55, 1])))
    # centre groove
    g = skia.Path(); g.moveTo(0, -440); g.cubicTo(6, -200, -6, 60, 0, 250)
    c.drawPath(g, paint("#5a0d1c", 0.55, stroke=26, blur=12))
    c.drawPath(g, paint("#ffffff", 0.10, stroke=4, blur=2))
    # orange juice puddle (grows, wobbles), lands at LAND
    lx, ly = LAND[0] - TCX, LAND[1] - TCY
    pr = 120 + 18 * t if t >= 0 else 120 + 18 * t
    pr = clamp(pr, 90, 230)
    pp = skia.Path()
    for k in range(25):
        an = k / 24 * 2 * math.pi
        rr = pr * (1 + 0.10 * math.sin(an * 3 + t * 3) + 0.06 * math.sin(an * 5 - t * 4))
        x, y = lx + rr * 1.25 * math.cos(an), ly + rr * 0.85 * math.sin(an) + 40
        (pp.moveTo if k == 0 else pp.lineTo)(x, y)
    pp.close()
    c.drawPath(pp, paint(shader=radial(lx, ly + 20, pr * 1.4, [col("#FFD36B", 0.95), col("#FFA62B", 0.92), col("#E07A10", 0.88)], [0, 0.5, 1])))
    c.drawPath(pp, paint("#ffffff", 0.35, stroke=3))
    for k in range(6):
        an = t * 1.3 + k
        c.drawOval(skia.Rect.MakeXYWH(lx + 0.6 * pr * math.cos(an * 1.7) - 6, ly + 40 + 0.4 * pr * math.sin(an) - 3, 12, 6), paint("#FFE7A8", 0.7))
    c.restore()
    c.drawRect(skia.Rect.MakeLTRB(-420, -540, 420, -360), paint(shader=linear((0, -540), (0, -360), [col("#2a0710", 0.7), col("#2a0710", 0)])))
    c.drawPath(tp, paint("#ff9fb0", 0.22, stroke=3))
    c.restore()
    for (fx, fy, fs) in FROTH:
        froth(c, TCX + fx, TCY + fy + 4 * math.sin(t * 2.1 + fx), fs, t)
    upper_lip(c, t)
    # foam blobs on the tongue (white bubbles around the puddle)
    for (u, v, r, ph) in FOAM_ON:
        x = TCX + u * 175; y = TCY + 120 + v * 120 + 4 * math.sin(t * 2 + ph)
        if (x - LAND[0]) ** 2 / 1.6 + (y - LAND[1] - 40) ** 2 < (pr * 0.95) ** 2: continue
        h6.bubble(c, x, y, r * (0.9 + 0.1 * math.sin(t * 3 + ph)), 0.95)
    return pr


def juice_stream(c, t, a=1.0):
    """falling orange ribbon from above the frame onto LAND + splash droplets (periodic, so it is moving on frame 0)"""
    if a <= 0: return
    x0 = LAND[0]; y1 = LAND[1] + 10
    p = skia.Path(); p.moveTo(x0 - 22, -40)
    for k in range(13):
        y = lerp(-40, y1, k / 12); p.lineTo(x0 - 22 + 7 * math.sin(y / 70 + t * 9) - 6 * k / 12, y)
    for k in range(12, -1, -1):
        y = lerp(-40, y1, k / 12); p.lineTo(x0 + 22 + 7 * math.sin(y / 70 + t * 9 + 0.7) + 6 * k / 12, y)
    p.close()
    c.drawPath(p, paint("#000000", 0.25 * a, blur=14))
    c.drawPath(p, paint(shader=linear((x0 - 26, 0), (x0 + 26, 0), [col("#FFB52E", a), col("#FFE08A", a), col("#F48A17", a), col("#D96A0A", a)], [0, 0.35, 0.7, 1])))
    for k in range(9):                                  # highlights travelling down the stream
        y = ((t * 1400 + k * 130) % (y1 + 60)) - 40
        c.drawLine(x0 - 6, y, x0 - 6, y + 46, paint("#ffffff", 0.55 * a, stroke=5))
    for (an, sp, ph, r) in SPL:                         # splash droplets
        u = (t * 1.6 + ph) % 1.0
        x = x0 + math.cos(an) * 230 * sp * u * (1 if an > -1.57 else 1)
        y = y1 + math.sin(an) * 180 * sp * u + 260 * u * u
        c.drawCircle(x, y, r * (1 - 0.5 * u), paint(shader=radial(x - 3, y - 3, r * 1.3, [col("#FFE7A8", a * (1 - u)), col("#F48A17", a * (1 - u))])))


def hook_shot(c, t, zoom=1.0, focus=None):
    bg_dark(c, max(t, 0))
    z = (1.0 + 0.035 * t) * zoom
    fx, fy = focus or (TCX, TCY)
    wob = 0.0
    if t > WHY - 0.1:                                   # recoil when the taste hits
        d = t - (WHY - 0.1); wob = 3.0 * math.sin(d * 18) * math.exp(-d * 2.5)
    c.save(); c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy)
    tongue_front(c, t, wob)
    juice_stream(c, t, 1 - prog(t, L2 - 0.3, 0.4) if t > 0 else 1.0)
    c.restore()
    ya = window(t, WHY - 0.05, L2 + 0.1, 0.15, 0.25)   # yuck squiggles
    for k in range(3):
        if ya <= 0: break
        y0 = 660 - k * 46; pth = skia.Path(); pth.moveTo(760, y0)
        for xx in range(760, 990, 16): pth.lineTo(xx, y0 + 11 * math.sin(xx / 20 + t * 9 + k))
        c.drawPath(pth, paint("#8BE36B", 0.8 * ya, stroke=8))


# ---------------- docu accents (as d09) ----------------
def marker_line(c, x0, y0, x1, y1, u, w=22, wob=5, a=0.95):
    if u <= 0: return
    p = skia.Path(); p.moveTo(x0, y0)
    for s in range(1, 9):
        v = s / 8 * clamp(u); p.lineTo(lerp(x0, x1, v) + wob * math.sin(s * 1.7), lerp(y0, y1, v) + wob * math.cos(s * 2.3))
    c.drawPath(p, paint(RED_M, a, stroke=w))


def marker_x(c, cx, cy, r, u):
    for k, (a, b) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        marker_line(c, cx + a[0] * r, cy + a[1] * r, cx + b[0] * r, cy + b[1] * r, clamp(u * 2 - k), 26)


def stamp(c, txt, x, y, u, rot=-8, size=104):
    if u <= 0: return
    s = eback(clamp(u)); f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.35), paint(RED_M, 1, stroke=10))
    c.drawString(txt, -w / 2, 0, f, paint(RED_M))
    c.restore()


def callout(c, x0, y0, x1, y1, txt, k, right=True, col_=HI, size=50):
    if k <= 0: return
    c.drawCircle(x0, y0, 12 * min(1, k * 3), paint("#ffffff"))
    p = skia.Path(); p.moveTo(x0, y0); p.lineTo(lerp(x0, x1, min(1, k * 1.6)), lerp(y0, y1, min(1, k * 1.6)))
    c.drawPath(p, paint("#ffffff", 0.9, stroke=5))
    if k > 0.6:
        f = skia.Font(TF_BLACK, size); w = f.measureText(txt); a = min(1, (k - 0.6) * 4)
        lx = x1 - w - 18 if right else x1 + 10
        c.drawRect(skia.Rect.MakeLTRB(lx - 10, y1 - 4, lx + w + 12, y1 + size + 14), paint(col_, a))
        c.drawString(txt, lx, y1 + size - 4, f, paint("#111111", a))


def series_tab(c, t):
    u = eout(prog(t, TAB, 0.3)) * (1 - prog(t, VEND - 0.2, 0.2))
    if u <= 0: return
    f = skia.Font(TF_BLACK, 34); s = "HOW IT WORKS"; w = f.measureText(s)
    c.drawRect(skia.Rect.MakeLTRB(60, 1490, 60 + (w + 36) * u, 1546), paint(HI))
    if u > 0.6: c.drawString(s, 78, 1530, f, paint("#111111"))


# ---------------- 2: it's not the mint ----------------
def scene_mint(c, t):
    hook_shot(c, t)
    a = clamp(prog(t, L2 - 0.2, 0.3)) * (1 - prog(t, L3 - 0.15, 0.25))
    if a <= 0: return
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#000000", 0.62 * a))
    s = eback(prog(t, L2 - 0.2, 0.35)) * (1 + 0.04 * prog(t, MINT, 1.5))
    h6.mint_leaf(c, 540, 990, 1.55 * s, -16 + 4 * math.sin(t * 2), a)
    marker_x(c, 540, 990, 300, prog(t, MINT + 0.02, 0.35))
    stamp(c, "NOPE", 560, 1380, prog(t, MINT + 0.3, 0.25))


# ---------------- 3: push into the foam ----------------
FOCUS = (450, 1150)          # a foam patch on the tongue


def scene_closer(c, t):
    u = eio(prog(t, L3 - 0.15, 1.0))
    hook_shot(c, t, zoom=lerp(1.0, 7.0, u), focus=FOCUS)
    if u > 0.55:
        q = prog(u, 0.55, 0.45)
        c.saveLayerAlpha(None, int(255 * q)); macro(c, t); c.restore()


# ---------------- inside: macro tongue surface + taste buds ----------------
BUDS = [(250, 820, "sweet"), (540, 820, "bitter"), (830, 820, "sweet"), (250, 1160, "bitter"), (540, 1160, "sweet"), (830, 1160, "bitter")]
RS = 1.9                      # receptor scale


def macro_bg(c, t, push=1.0):
    c.save(); c.translate(540, 1000); c.scale(push, push); c.translate(-540, -1000)
    c.drawImageRect(tongue_img(), skia.Rect.MakeXYWH(-160, -240, 1400, 2400), SAMP)
    c.restore()
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(540, 1000, 1100, [col("#000000", 0.15), col("#1a0409", 0.72)])))


def molecule(c, x, y, ang, s, a):
    """a soap molecule: blue head + wiggly tail"""
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    p = skia.Path(); p.moveTo(0, 0)
    for k in range(1, 9): p.lineTo(k * 9, 6 * math.sin(k * 1.5))
    c.drawPath(p, paint("#e9f2ff", 0.9 * a, stroke=5))
    c.drawCircle(0, 0, 14, paint(shader=radial(-4, -4, 18, [col("#cfe0ff", a), col(SOAP_C, a)])))
    c.restore()


def receptor_big(c, x, y, kind, glow, blanket, a, jam=0.0, t=0.0, peel=0.0):
    c.save(); c.translate(x, y); c.scale(RS, RS); c.translate(-x, -y)
    h6.receptor(c, x, y, kind, glow, blanket if peel <= 0 else 0, a)
    if jam > 0:
        c.drawCircle(x, y, 27, paint("#2a2a2e", 0.7 * clamp(jam) * a))
    if blanket > 0 and peel > 0:          # fatty layer being peeled off (slides up and away)
        c.save(); c.translate(0, -60 * peel); c.rotate(10 * peel)
        bl = blanket * (1 - peel)
        c.drawCircle(x, y, 44, paint(shader=radial(x - 10, y - 14, 56, [col("#fff6e8", 0.95 * bl * a), col("#f1d8c0", 0.85 * bl * a)])))
        c.restore()
    c.restore()
    if jam > 0:                           # soap molecules stuck on the bud
        for k in range(7):
            an = k / 7 * 2 * math.pi + 0.3
            j = clamp(jam * 1.6 - k * 0.08)
            if j <= 0: continue
            d = lerp(260, 92, eout(j))
            molecule(c, x + d * math.cos(an), y + d * math.sin(an), math.degrees(an), 1.1, a * min(1, j * 3))


def buds(c, t, sweet_glow, bitter_glow, blanket, jam, peel, a=1.0, intro=0.0):
    for i, (x, y, kind) in enumerate(BUDS):
        q = eback(prog(t, intro + i * 0.05, 0.3)) if intro else 1.0
        if q <= 0: continue
        xx = x + 6 * math.sin(t * 1.3 + i); yy = y + 6 * math.cos(t * 1.1 + i)
        c.save(); c.translate(xx, yy); c.scale(q, q); c.translate(-xx, -yy)
        g = sweet_glow if kind == "sweet" else bitter_glow
        if kind == "bitter" and bitter_glow > 0.05:
            c.drawCircle(xx, yy, 120 + 20 * math.sin(t * 8), paint(PURPLE, 0.35 * bitter_glow * a, blur=24))
        if kind == "sweet" and sweet_glow > 0.05:
            c.drawCircle(xx, yy, 120, paint(SWEET, 0.30 * sweet_glow * a, blur=24))
        receptor_big(c, xx, yy, kind, g, blanket if kind == "bitter" else 0, clamp(q) * a,
                     jam if kind == "sweet" else 0, t, peel if kind == "bitter" else 0)
        c.restore()


def macro(c, t):
    """lines 3-5: foam on the tongue surface, sweet buds switch off; then zoom into one bubble"""
    macro_bg(c, t, 1 + 0.03 * prog(t, L3, 4))
    # foam bubbles drifting over the surface
    fa = 1 - prog(t, L4 - 0.2, 0.3)
    if fa > 0:
        for k, (u, v, r, ph) in enumerate(FOAM_ON[:30]):
            x = 540 + u * 260 + 20 * math.sin(t + ph); y = 1000 + v * 300 + 15 * math.cos(t * 0.8 + ph)
            h6.bubble(c, x, y, r * 2.4, 0.9 * fa)
    sw = 1 - eio(prog(t, SWEET0 + 0.1, 0.6))
    ia = eout(prog(t, SWEET0 - 0.6, 0.3)) * fa
    if ia > 0:
        for i, (x, y, kind) in enumerate(BUDS):
            if kind != "sweet": continue
            c.save(); c.translate(x, y); c.scale(RS, RS); c.translate(-x, -y)
            h6.receptor(c, x, y, "sweet", sw, 0, ia)
            c.drawCircle(x, y, 27, paint("#2a2a2e", 0.75 * (1 - sw) * ia)); c.restore()
        # little OFF switch next to the label
        callout(c, 830, 820, 1000, 560, "SWEET: OFF", prog(t, SWEET0 + 0.05, 0.5))


# ---------------- 4-5: soap makes the foam (inside one bubble) ----------------
def scene_soap(c, t):
    macro_bg(c, t, 1.1)
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0a0608", 0.45))
    zin = eio(prog(t, L4 - 0.2, 0.6))
    cx, cy = 540, 960
    R0 = lerp(220, 300, zin) * (1 - 0.18 * eio(prog(t, L5, 1.0)))
    cxx = lerp(540, 440, eio(prog(t, L5, 1.0)))
    fa0 = 1 - prog(t, L4 + 0.3, 0.6)
    for k, (u, v, r, ph) in enumerate(FOAM_ON[:30]):
        if fa0 <= 0: break
        x = 540 + u * 300 + 20 * math.sin(t + ph); y = 1000 + v * 330 + 15 * math.cos(t * 0.8 + ph)
        h6.bubble(c, x, y, r * 2.4, 0.9 * fa0)
    # more bubbles grow around on "makes all that foam"
    ma = lerp(0.55, 1.0, eout(prog(t, L5 - 0.1, 0.8)))
    for k in range(9):
        an = k * 0.7 + 0.4; d = 330 + 60 * (k % 3)
        x = cxx + math.cos(an) * d * 1.05; y = cy + math.sin(an) * d * 0.9
        h6.bubble(c, x, y, (60 + 30 * (k % 3)) * clamp(ma * 1.5 - k * 0.06) * (1 if k < 4 else clamp((ma - 0.55) * 2.5)) * (1 + 0.03 * math.sin(t * 3 + k)), 0.95)
    h6.bubble(c, cxx, cy, R0 * (1 + 0.015 * math.sin(t * 4)), 1.0)
    # soap molecules lining the bubble skin, heads outward
    n = 26
    for k in range(n):
        an = k / n * 2 * math.pi + 0.1 * t
        j = clamp(prog(t, SOAP - 0.25 + k * 0.025, 0.25))
        if j <= 0: continue
        d = R0 + lerp(120, 0, eout(j))
        molecule(c, cxx + d * math.cos(an), cy + d * math.sin(an), math.degrees(an) + 180, 1.0, min(1, j * 2))
    callout(c, cxx + R0 * 0.72, cy - R0 * 0.72, 1000, 560, "SOAP", prog(t, SOAP + 0.1, 0.5))


# ---------------- 6-9: jams sweet buds, strips the fatty layer ----------------
SUGARS = [(260 + 290 * (k % 3), 560 + 40 * (k // 3), k) for k in range(6)]


def scene_buds(c, t):
    macro_bg(c, t, 1.05 + 0.04 * prog(t, L6, 8))
    intro = L6 - 0.35
    jam = eout(prog(t, SWEETT - 0.2, 0.9))
    sweet_glow = 0.9 * (1 - jam)
    blanket = 1.0
    peel = eio(prog(t, FATTY + 0.2, 1.0))
    bitter_glow = eout(prog(t, BITTER - 0.15, 0.5))
    buds(c, t, sweet_glow, bitter_glow, blanket, jam, peel, 1.0, intro if t < intro + 0.8 else 0)
    # sugar cubes drop onto the sweet buds and fade out ("goes silent")
    sa = window(t, L7 - 0.25, L8 - 0.1, 0.2, 0.25)
    if sa > 0:
        for (x, y0, k) in SUGARS:
            bx, by, kind = BUDS[[0, 2, 4, 0, 2, 4][k]]
            u = eout(prog(t, SUGAR - 0.3 + k * 0.06, 0.5))
            y = lerp(560, by - 150, u); x2 = lerp(x, bx + (k // 3 - 0.5) * 70, u)
            dis = prog(t, SILENT - 0.1, 0.6)
            cs = 30 * (1 - dis)
            if cs > 1:
                cube = skia.Rect.MakeXYWH(x2 - cs, y - cs, cs * 2, cs * 2)
                c.drawRect(cube, paint(shader=linear((x2 - cs, y - cs), (x2 + cs, y + cs), [col("#ffffff", sa), col("#dfe6f0", sa)])))
                c.drawRect(cube, paint("#c4cfdd", sa, stroke=2))
            for j in range(4):
                c.drawCircle(x2 + (j - 1.5) * 18 * dis, y - 50 * dis * (1 + j % 2), 4, paint(SWEET, sa * dis * (1 - dis) * 3))
        if t > SILENT - 0.2:
            ms = 1.6 * eback(prog(t, SILENT - 0.1, 0.3))
            c.drawCircle(820, 640, 56 * ms, paint("#ffffff", 0.9 * sa))
            h6.mute_icon(c, 820, 640, ms, sa)
    # callouts: the fatty layer, then bitter
    callout(c, 250, 1160 - 70, 1000, 1330, "FATTY LAYER", window(t, STRIP, BITTER - 0.1, 0.5, 0.2) * min(1, prog(t, STRIP, 0.5) * 3))
    if t > BITTER - 0.1:
        callout(c, 540 + 80, 820 - 60, 1000, 560, "BITTER: ON", prog(t, BITTER + 0.05, 0.5), col_=PURPLE)


# ---------------- 10-11: the juice hits -> sour + bitter meters ----------------
def meters(c, t, a):
    f = skia.Font(TF_BLACK, 40)
    for i, (lab, colr) in enumerate((("SWEET", SWEET), ("SOUR", SOUR_C), ("BITTER", PURPLE))):
        x = 260 + i * 280; base = 1330; hmax = 640
        if lab == "SWEET": v = lerp(0.75, 0.10, eio(prog(t, TONGUEW - 0.1, 0.7)))
        elif lab == "SOUR": v = lerp(0.25, 0.92, eexpo(prog(t, SOUR - 0.1, 0.6)))
        else: v = lerp(0.20, 0.97, eexpo(prog(t, BITTER2 - 0.1, 0.6)))
        h = hmax * v
        c.drawRoundRect(skia.Rect.MakeLTRB(x - 95, base - hmax, x + 95, base), 40, 40, paint("#ffffff", 0.06 * a))
        c.drawRoundRect(skia.Rect.MakeLTRB(x - 95, base - hmax, x + 95, base), 40, 40, paint("#ffffff", 0.2 * a, stroke=3))
        c.drawRoundRect(skia.Rect.MakeLTRB(x - 95, base - h, x + 95, base), 40, 40,
                        paint(shader=linear((x - 95, 0), (x + 95, 0), [col(mixhex(colr, "#ffffff", 0.35), a), col(colr, a), col(mixhex(colr, "#000000", 0.3), a)])))
        c.drawRoundRect(skia.Rect.MakeLTRB(x - 70, base - h + 18, x - 48, base - 20), 11, 11, paint("#ffffff", 0.35 * a))
        c.drawString(lab, x - f.measureText(lab) / 2, base + 62, f, paint("#ffffff", 0.9 * a))
        if lab != "SWEET" and v > 0.5:
            pulse = 1 + 0.06 * math.sin(t * 10)
            c.drawRoundRect(skia.Rect.MakeLTRB(x - 95, base - h, x + 95, base), 40, 40, paint(colr, 0.35 * a * (pulse - 0.94) * 8, blur=20))


def scene_hit(c, t):
    # orange wave washes over the buds, then the meters
    if t < SOUR - 0.55:
        macro_bg(c, t, 1.12)
        buds(c, t, 0.0, 1.0, 1.0, 1.0, 1.0)
        w = eio(prog(t, L10 - 0.1, TONGUEW + 0.3 - L10))
        x = lerp(-300, 1500, w)
        c.drawRect(skia.Rect.MakeLTRB(-200, 0, x, H), paint(ORANGE, 0.55, blur=60))
        for k in range(12):
            y = 300 + k * 120
            c.drawCircle(x - 60 + 40 * math.sin(k * 2 + t * 5), y, 26, paint("#FFE08A", 0.6))
        return
    bg_dark(c, t)
    zz = lerp(1.08, 1.0, eout(prog(t, SOUR - 0.55, 0.6)))
    c.save(); c.translate(540, 1000); c.scale(zz, zz); c.translate(-540, -1000)
    meters(c, t, eout(prog(t, SOUR - 0.55, 0.3)))
    c.restore()
    stamp(c, "YUCK", 760, 760, prog(t, BITTER2 + 0.02, 0.25), rot=8, size=96)


# ---------------- 12-13: spit washes it away (good news) ----------------
def scene_spit(c, t):
    macro_bg(c, t, 1.05 + 0.03 * prog(t, GOOD, 4))
    wash = eio(prog(t, SPIT - 0.3, 1.2))
    jam = 1 - wash
    buds(c, t, 0.9 * wash, 1 - wash, 1.0, jam, 1 - wash, 1.0)
    if wash > 0 and wash < 1:                    # clear spit wave sweeping up from the bottom
        y = lerp(1700, 250, wash)
        c.drawRect(skia.Rect.MakeLTRB(0, y, W, H), paint(SPIT_C, 0.18))
        c.drawRect(skia.Rect.MakeLTRB(0, y - 30, W, y + 30), paint(SPIT_C, 0.5, blur=26))
        for k in range(14):
            x = 40 + k * 75; yy = y + 10 * math.sin(k * 1.7 + t * 6)
            h6.bubble(c, x, yy, 10 + 6 * (k % 3), 0.8)
        for k in range(10):                      # soap molecules carried away
            molecule(c, 100 + k * 95, y - 80 - 40 * (k % 2) - 200 * wash, 90 + 40 * math.sin(t * 3 + k), 1.0, 1 - wash)
    # minutes ring (clock) bottom right
    ra = eback(prog(t, MINUTES - 0.25, 0.35)) * (1 - prog(t, L14 - 0.2, 0.2))
    if ra > 0:
        cx, cy, r = 540, 1455, 95 * clamp(ra, 0, 1.15)
        c.drawCircle(cx, cy, r + 20, paint("#000000", 0.55, blur=12))
        c.drawCircle(cx, cy, r, paint("#141216"))
        rc = skia.Rect.MakeLTRB(cx - r * 0.8, cy - r * 0.8, cx + r * 0.8, cy + r * 0.8)
        c.drawOval(rc, paint("#ffffff", 0.15, stroke=14))
        c.drawArc(rc, -90, 360 * eio(prog(t, MINUTES, 1.6)), False, paint(SPIT_C, 1, stroke=14))
        hx = cx + r * 0.55 * math.cos(t * 6 - 1.57); hy = cy + r * 0.55 * math.sin(t * 6 - 1.57)
        c.drawLine(cx, cy, hx, hy, paint("#ffffff", 1, stroke=7))
        c.drawCircle(cx, cy, 9, paint("#ffffff"))
    callout(c, 540, 1000, 1000, 560, "SWEET: BACK ON", prog(t, SPIT + 0.5, 0.5), col_=SWEET)


# ---------------- 14-15: drink first, or wait after brushing ----------------
def badge(c, x, y, txt, colr, a):
    if a <= 0: return
    s = eback(clamp(a))
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawCircle(0, 6, 62, paint("#000000", 0.4, blur=10))
    c.drawCircle(0, 0, 60, paint(colr))
    f = skia.Font(TF_BLACK, 70); c.drawString(txt, -f.measureText(txt) / 2, 25, f, paint("#111111"))
    c.restore()


def scene_tip(c, t):
    bg_dark(c, t)
    gin = eback(prog(t, L14 - 0.25, 0.45), 1.1)
    shift = eio(prog(t, L15 - 0.1, 0.5))
    gx = lerp(lerp(1400, 540, clamp(gin)), 330, shift)
    gs = lerp(1.6, 1.15, shift)
    h6.glass_oj(c, gx, 1000 + 8 * math.sin(t * 2), gs, 1.0, 2 * math.sin(t * 1.5), 0.85, t)
    badge(c, gx - 170 * gs, 1000 - 300 * gs, "1", HI, prog(t, FIRST - 0.1, 0.35))
    if t > L15 - 0.2:
        bi = eout(prog(t, L15 - 0.1, 0.5))
        bx = lerp(1500, 760, bi)
        h6.toothbrush(c, bx, 1120, 0.95, -70, t, 1.0, 1.0, 0.0)
        badge(c, bx + 40, 680, "2", MINT_C, prog(t, BRUSH - 0.15, 0.35))
        # "wait a bit" mini clock between them
        wa = eout(prog(t, wt(15, 1) - 0.1, 0.3))
        if wa > 0:
            cx, cy = 560, 1330
            c.drawCircle(cx, cy, 58 * wa, paint("#ffffff", 0.95))
            c.drawLine(cx, cy, cx + 40 * wa * math.cos(t * 5), cy + 40 * wa * math.sin(t * 5), paint("#111111", 1, stroke=7))
            c.drawLine(cx, cy, cx, cy - 30 * wa, paint("#111111", 1, stroke=7))


def draw_world(c, t):
    if t < L2 - 0.2: hook_shot(c, t); return
    if t < L3 - 0.15: scene_mint(c, t); return
    if t < L4 - 0.25: scene_closer(c, t); return
    if t < L6 - 0.2:
        scene_soap(c, t)
        q = 1 - prog(t, L4 - 0.25, 0.2)
        if q > 0: c.saveLayerAlpha(None, int(255 * q)); macro(c, t); c.restore()
        return
    if t < L10 - 0.1:
        scene_buds(c, t)
        q = 1 - prog(t, L6 - 0.2, 0.2)
        if q > 0: c.saveLayerAlpha(None, int(255 * q)); scene_soap(c, t); c.restore()
        return
    if t < GOOD - 0.15: scene_hit(c, t); return
    if t < L14 - 0.25: scene_spit(c, t); return
    if t < VEND: scene_tip(c, t); return
    hook_shot(c, t - DUR)                  # hard cut back to the opening shot (ends exactly where frame 0 starts)


KWCOL = {"orange": ORANGE, "juice": ORANGE, "why": HI, "mint": RED_M, "foam": FOAMB, "soap": SOAP_C, "sweet": SWEET,
         "sugar": SWEET, "fatty": "#F1D8C0", "layer": "#F1D8C0", "bitter": PURPLE, "sour": SOUR_C, "minutes": SPIT_C,
         "spit": SPIT_C, "first": ORANGE, "brush": MINT_C}
CAPS = Captions(P, KWCOL, {"bitter."}, DUR)


def caption_strike(c, t):
    """red marker strike through the word 'mint' in the line-2 caption (the twist)"""
    if not (MINT < t < L3 + 0.05): return
    for o in CAPS.layouts[2]["words"]:
        if o["w"]["w"].lower().startswith("mint"):
            a = 1 - prog(t, L3 - 0.12, 0.16)
            marker_line(c, o["x"] - 10, o["y"] - 22, o["x"] + o["ww"] + 10, o["y"] - 30, eout(prog(t, MINT + 0.25, 0.25)), 12, 2, 0.95 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((WHY - 0.05, 10), (BITTER2, 10)):
        d = t - ti
        if 0 <= d < 0.3:
            amp = amp0 * (1 - d / 0.3); sx += amp * math.sin(d * 97); sy += amp * math.cos(d * 83)
    c.save(); c.translate(sx, sy); draw_world(c, t); c.restore()
    vignette(c, False)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 600), paint(shader=linear((0, 0), (0, 600), [col("#000000", 0.45), col("#000000", 0)])))
    if t < VEND:
        CAPS.draw(c, t, False)
        caption_strike(c, t)
    series_tab(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("hit", 0.0), ("whoosh", 0.05), ("pop", JUICE), ("hit", WHY - 0.05),
          ("whoosh", L2 - 0.2), ("pop", MINT), ("paper", MINT + 0.25), ("hit", MINT + 0.3),
          ("whoosh", L3 - 0.15), ("tick", SWEET0 + 0.05), ("whoosh", L4 - 0.25), ("pop", SOAP), ("pop", ALLFOAM),
          ("whoosh", L6 - 0.2), ("pop", SWEETT), ("pop", SUGAR), ("tick", SILENT), ("paper", STRIP), ("pop", FATTY),
          ("ding", BITTER), ("whoosh", L10 - 0.1), ("riser", BITTER2 - 1.5), ("hit", BITTER2), ("whoosh", GOOD - 0.15),
          ("whoosh", SPIT - 0.3), ("ding", MINUTES), ("whoosh", L14 - 0.25), ("pop", FIRST), ("whoosh", L15 - 0.1),
          ("riser", BRUSH - 1.4), ("hit", BRUSH), ("whoosh", VEND - 0.05)]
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
        pr.stdin.write(frame(fi / FPS).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.rename(tmp, out)
