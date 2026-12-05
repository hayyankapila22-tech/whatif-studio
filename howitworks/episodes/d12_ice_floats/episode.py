"""D12 — Why ice floats (slate row 1). HOOK-FIRST format (owner 2026-12-02, plan "Hook-First Shorts Plan").
Structure as d11 (hook shot, docu accents, word-by-word captions, hard cut back to the opening shot); all parts drawn here.
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> vo_full.mp3 (pauses tightened + 1.04x, same take) -> timings.json via
tools/el_timings.py. Every beat is timed from the word times.
Sources (re-checked 2026-12-06):
 - HyperPhysics "The Expansion of Water Upon Freezing": water expands ~9 % on freezing; open hexagonal ice structure.
 - USGS Water Science School "Water density": ice is ~9 % less dense than liquid water, so it floats.
 - LibreTexts "Structure of Ice": hydrogen bonds hold the molecules in an open six-sided network with empty space;
   most substances are denser as solids.
 - Britannica "Why does water freeze from the top down?" / WorldAtlas "Why lakes freeze from the top down": ice on top
   insulates the water below, bottom water stays ~4 C, fish survive.
 - Penn State MATSE81 "Water (its volume expansion upon freezing)": expansion bursts pipes and sealed containers.
Owner rules: plain words, no studies on screen.
"""
import math, sys, os, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#E5332A"; HI = "#FFD92E"; ICE = "#BFEFFF"; ICE_D = "#6FC3E8"; WATER = "#2E86D6"; WATER_D = "#0E3E7A"
AMBER = "#F2A93B"; GAP = "#7CF3FF"; OXY = "#FF5A5A"; GREEN = "#1fb98a"; FISH = "#FF9A3C"; CAN = "#D6262E"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 if ice sank | 1 every lake would freeze solid | 2 most things shrink when they freeze | 3 water grows
#   4 freezing locks its molecules into rings | 5 with empty gaps inside | 6 same water | 7 more space | 8 so ice is lighter
#   9 and it floats | 10 on a lake | 11 that floating ice becomes a lid | 12 it works like a blanket
#   13 so the water below stays liquid | 14 and fish survive all winter | 15 if ice sank | 16 it would pile up on the bottom
#   17 until the lake froze solid | 18 that same growing | 19 is why a soda left in the freezer bursts
LAKE = kw(1); SOLID1 = wt(1, 4); L2 = p0(2); SHRINK = kw(2); L3 = p0(3); GROWS = kw(3)
L4 = p0(4); LOCKS = wt(4, 1); RINGS = kw(4); L5 = p0(5); GAPS = kw(5)
L6 = p0(6); L7 = p0(7); SPACE_ = kw(7); L8 = p0(8); LIGHTER = kw(8); L9 = p0(9); FLOATS = kw(9)
L10 = p0(10); L11 = p0(11); LID = kw(11); L12 = p0(12); BLANKET = kw(12); L13 = p0(13); LIQUID = kw(13)
L14 = p0(14); FISHW = wt(14, 1); WINTER = kw(14); L15 = p0(15); L16 = p0(16); PILE = wt(16, 2); BOTTOM = wt(16, 5)
L17 = p0(17); SOLID2 = kw(17); L18 = p0(18); GROWING = kw(18); L19 = p0(19); FREEZER = wt(19, 7); BURSTS = kw(19)
VEND = P[-1]["t1"] + 0.38          # voice ends -> hard cut back to the opening shot
TAB = 2.0


def bg_dark(c, t, tint="#5FD3FF"):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(W / 2, H * 0.52, 1300, [col("#14202c"), col("#0d141d"), col("#06090d")], [0, 0.55, 1])))
    c.drawCircle(820 + 30 * math.sin(t * 0.5), 700, 560, paint(shader=radial(820, 700, 560, [col(tint, 0.10), col(tint, 0)])))
    c.drawCircle(220, 1480 + 30 * math.sin(t * 0.4 + 1), 600, paint(shader=radial(220, 1480, 600, [col("#8C7BFF", 0.07), col("#8C7BFF", 0)])))


# ---------------- ice cube ----------------
def ice_cube(c, x, y, s, rot=0.0, a=1.0, frost=0.0):
    """translucent ice cube, centre (x, y), edge ~ 2*s"""
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot)
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    d = s * 0.32                                   # 2.5D depth offset
    top = skia.Path(); top.moveTo(-s, -s); top.lineTo(-s + d, -s - d); top.lineTo(s + d, -s - d); top.lineTo(s, -s); top.close()
    side = skia.Path(); side.moveTo(s, -s); side.lineTo(s + d, -s - d); side.lineTo(s + d, s - d); side.lineTo(s, s); side.close()
    c.drawRoundRect(skia.Rect.MakeLTRB(-s - 6, -s - d - 6, s + d + 6, s + 10), 30, 30, paint("#000000", 0.25, blur=22))
    c.drawPath(top, paint(shader=linear((0, -s - d), (0, -s), [col("#ffffff", 0.95), col("#d8f6ff", 0.85)])))
    c.drawPath(side, paint(shader=linear((s, 0), (s + d, 0), [col(ICE_D, 0.85), col("#3d8fbf", 0.85)])))
    face = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-s, -s, s, s), s * 0.16, s * 0.16)
    c.drawRRect(face, paint(shader=linear((-s, -s), (s, s), [col("#ffffff", 0.92), col(ICE, 0.82), col(ICE_D, 0.8)], [0, 0.5, 1])))
    # inner frosty core + cracks + shine
    c.drawRoundRect(skia.Rect.MakeLTRB(-s * 0.55, -s * 0.55, s * 0.55, s * 0.55), s * 0.2, s * 0.2, paint("#ffffff", 0.35 + 0.3 * frost, blur=s * 0.18))
    cr = skia.Path(); cr.moveTo(-s * 0.6, s * 0.1); cr.lineTo(-s * 0.15, -s * 0.05); cr.lineTo(s * 0.2, s * 0.35); cr.moveTo(-s * 0.15, -s * 0.05); cr.lineTo(s * 0.05, -s * 0.5)
    c.drawPath(cr, paint("#ffffff", 0.55, stroke=max(2, s * 0.03)))
    c.drawLine(-s * 0.75, -s * 0.8, -s * 0.2, -s * 0.8, paint("#ffffff", 0.9, stroke=max(3, s * 0.07)))
    c.drawLine(-s * 0.82, -s * 0.72, -s * 0.82, -s * 0.2, paint("#ffffff", 0.7, stroke=max(3, s * 0.06)))
    c.drawRRect(face, paint("#ffffff", 0.7, stroke=max(2, s * 0.035)))
    if a < 1: c.restore()
    c.restore()


# ---------------- the glass (hook + float payoff) ----------------
GX0, GX1, GTOP, GBOT = 230, 850, 470, 1470     # glass inner box
WL = 560                                        # water level


def bubbles(c, t, x, y, n, seed, a=1.0):
    for k in range(n):
        r = random.Random(seed + k)
        ph = (t * r.uniform(0.5, 0.9) + r.random()) % 1.0
        by = y - ph * r.uniform(200, 520); bx = x + r.uniform(-60, 60) + 10 * math.sin(t * 3 + k)
        if by < WL + 10: continue
        rr = r.uniform(5, 13) * (0.6 + 0.6 * ph)
        c.drawCircle(bx, by, rr, paint("#ffffff", 0.55 * a * (1 - ph * 0.5), stroke=2.5))
        c.drawCircle(bx - rr * 0.3, by - rr * 0.3, rr * 0.25, paint("#ffffff", 0.7 * a))


def glass_shot(c, t, cube_y, cube_rot, push=0.0, bob=0.0, frost=0.0):
    bg_dark(c, t)
    z = 1.0 + push
    c.save(); c.translate(540, 980); c.scale(z, z); c.translate(-540, -980)
    # table + shadow
    c.drawOval(skia.Rect.MakeLTRB(150, 1450, 930, 1560), paint("#000000", 0.55, blur=30))
    c.drawRect(skia.Rect.MakeLTRB(-200, 1500, 1280, 2200), paint(shader=linear((0, 1500), (0, 1900), [col("#1b2430"), col("#0a0e13")])))
    c.drawLine(-200, 1500, 1280, 1500, paint("#ffffff", 0.08, stroke=3))
    # water body (with a gentle wave on the surface)
    wp = skia.Path(); wp.moveTo(GX0, WL)
    for k in range(0, 41):
        x = lerp(GX0, GX1, k / 40); wp.lineTo(x, WL + 6 * math.sin(t * 3.2 + k * 0.5) + bob * 8 * math.sin(k * 0.3 - t * 6))
    wp.lineTo(GX1, GBOT - 40); wp.quadTo(GX1, GBOT, GX1 - 40, GBOT); wp.lineTo(GX0 + 40, GBOT); wp.quadTo(GX0, GBOT, GX0, GBOT - 40); wp.close()
    c.drawPath(wp, paint(shader=linear((0, WL), (0, GBOT), [col("#5FB8F0", 0.55), col(WATER, 0.6), col(WATER_D, 0.75)], [0, 0.5, 1])))
    c.save(); c.clipPath(wp, doAntiAlias=True)
    for k in range(6):                              # caustic light streaks
        x = 260 + k * 110 + 30 * math.sin(t * 0.9 + k)
        c.drawLine(x, WL, x - 120, GBOT, paint("#ffffff", 0.05, stroke=26, blur=12))
    bubbles(c, t, 540 + 0, cube_y + 60, 14, 11)
    c.restore()
    # the cube (drawn inside the water)
    ice_cube(c, 540, cube_y, 120, cube_rot, frost=frost)
    # surface line + meniscus
    sl = skia.Path(); sl.moveTo(GX0, WL)
    for k in range(0, 41):
        x = lerp(GX0, GX1, k / 40); sl.lineTo(x, WL + 6 * math.sin(t * 3.2 + k * 0.5) + bob * 8 * math.sin(k * 0.3 - t * 6))
    c.drawPath(sl, paint("#dff4ff", 0.8, stroke=5))
    # glass walls
    g = skia.Path(); g.moveTo(GX0 - 20, GTOP); g.lineTo(GX0 - 20, GBOT - 30); g.quadTo(GX0 - 20, GBOT + 30, GX0 + 40, GBOT + 30)
    g.lineTo(GX1 - 40, GBOT + 30); g.quadTo(GX1 + 20, GBOT + 30, GX1 + 20, GBOT - 30); g.lineTo(GX1 + 20, GTOP)
    c.drawPath(g, paint("#ffffff", 0.18, stroke=34, blur=4))
    c.drawPath(g, paint("#e8f6ff", 0.6, stroke=6))
    c.drawRect(skia.Rect.MakeLTRB(GX0 - 20, GBOT, GX1 + 20, GBOT + 30), paint("#ffffff", 0.12))
    c.drawLine(GX0 + 18, GTOP + 40, GX0 + 18, GBOT - 60, paint("#ffffff", 0.45, stroke=12, blur=3))
    c.drawLine(GX1 - 30, GTOP + 80, GX1 - 30, GTOP + 380, paint("#ffffff", 0.25, stroke=8, blur=3))
    c.drawOval(skia.Rect.MakeLTRB(GX0 - 20, GTOP - 22, GX1 + 20, GTOP + 22), paint("#e8f6ff", 0.55, stroke=5))
    c.restore()


def hook_cube(t):
    """frame 0: cube already under the surface, sinking; settles on the bottom by ~1.3 s"""
    tt = max(t, -0.6)
    u = eout(clamp((tt + 0.35) / 1.6))
    y = lerp(640, GBOT - 140, u) + 6 * math.sin(tt * 5) * (1 - u)
    return y, lerp(-14, 7, u)


def hook_shot(c, t):
    y, r = hook_cube(t)
    glass_shot(c, t, y, r, push=0.015 * max(t, 0) + 0.01)


# ---------------- lake (cross-section) ----------------
LTOP = 760; LBOT = 1440


def lake_path():
    p = skia.Path(); p.moveTo(-80, LTOP)
    p.lineTo(1160, LTOP); p.lineTo(1160, 1180)
    p.cubicTo(1000, LBOT + 40, 780, LBOT, 540, LBOT); p.cubicTo(300, LBOT, 80, LBOT + 40, -80, 1180); p.close()
    return p


LP = lake_path()
STARS = [(random.Random(k).uniform(0, W), random.Random(k + 99).uniform(120, 700), random.Random(k + 7).uniform(1.5, 3.5)) for k in range(40)]
FISHES = [(0.15, 1150, 1.0), (0.55, 1290, 0.8), (0.8, 1060, 0.9)]


def fish(c, x, y, s, flip, t, frozen=0.0, a=1.0):
    if a <= 0: return
    c.save(); c.translate(x, y); c.scale(s * (-1 if flip else 1), s)
    wag = 12 * math.sin(t * 8) * (1 - frozen)
    body = mixhex(FISH, "#9fc6dc", frozen)
    tail = skia.Path(); tail.moveTo(-70, 0); tail.lineTo(-120, -38 + wag); tail.lineTo(-112, 38 + wag); tail.close()
    c.drawPath(tail, paint(mixhex("#ff7a1a", "#86b2cc", frozen), a))
    c.drawOval(skia.Rect.MakeLTRB(-90, -42, 90, 42), paint(shader=linear((0, -42), (0, 42), [col(mixhex("#ffc078", "#d6ecf7", frozen), a), col(body, a), col(mixhex("#c4561a", "#6d97b2", frozen), a)], [0, 0.5, 1])))
    fin = skia.Path(); fin.moveTo(-10, -38); fin.lineTo(20, -66); fin.lineTo(40, -36); fin.close()
    c.drawPath(fin, paint(mixhex("#ff7a1a", "#86b2cc", frozen), a))
    c.drawCircle(52, -10, 10, paint("#ffffff", a)); c.drawCircle(55, -10, 5.5, paint("#111111", a))
    c.drawLine(10, -30, 10, 30, paint("#000000", 0.18 * a, stroke=4))
    c.restore()


def lake_scene(c, t, ice_frac=0.0, ice_top=0.0, cold=0.0, warm=0.0, fish_a=1.0, frozen=0.0, push=0.0, focus=(540, 1080),
               slabs=None, cracks=0.0):
    """ice_frac: share of the lake depth that is solid ice from the BOTTOM (sinking world);
       ice_top: thickness (0..1) of the floating ice lid on top"""
    bg_dark(c, t, "#8fd8ff")
    z = 1.0 + push
    c.save(); c.translate(*focus); c.scale(z, z); c.translate(-focus[0], -focus[1])
    for (sx, sy, sr) in STARS:
        c.drawCircle(sx, sy, sr, paint("#ffffff", 0.35 + 0.35 * math.sin(t * 2 + sx)))
    c.drawCircle(905, 610, 52, paint("#fff6dc", 0.9)); c.drawCircle(905, 610, 110, paint("#fff6dc", 0.12, blur=30))
    # snowy banks + pines
    for bx, sgn in ((-40, 1), (1120, -1)):
        bank = skia.Path(); bank.moveTo(bx - 200 * sgn, LTOP + 40); bank.cubicTo(bx, LTOP - 90, bx + 140 * sgn, LTOP - 40, bx + 230 * sgn, LTOP + 6)
        bank.lineTo(bx + 230 * sgn, LTOP + 200); bank.lineTo(bx - 200 * sgn, LTOP + 200); bank.close()
        c.drawPath(bank, paint(shader=linear((0, LTOP - 90), (0, LTOP + 40), [col("#ffffff"), col("#b9d3e6")])))
        for k in range(3):
            px = bx + (20 + 60 * k) * sgn; ph = 210 - 40 * k
            tr = skia.Path(); tr.moveTo(px, LTOP - 40 - ph); tr.lineTo(px - 46, LTOP - 30); tr.lineTo(px + 46, LTOP - 30); tr.close()
            c.drawPath(tr, paint("#0f2a24")); c.drawLine(px - 26, LTOP - 30 - ph * 0.45, px + 26, LTOP - 30 - ph * 0.45, paint("#ffffff", 0.7, stroke=6))
    # earth around the basin
    c.drawRect(skia.Rect.MakeLTRB(-100, LTOP, 1180, 1900), paint(shader=linear((0, LTOP), (0, 1800), [col("#3a2c22"), col("#1a130e")])))
    # water
    c.drawPath(LP, paint(shader=linear((0, LTOP), (0, LBOT), [col("#3aa0e8"), col("#1d63b0"), col(WATER_D)], [0, 0.5, 1])))
    c.save(); c.clipPath(LP, doAntiAlias=True)
    for k in range(7):
        x = 60 + k * 160 + 40 * math.sin(t * 0.7 + k)
        c.drawLine(x, LTOP, x - 160, LBOT, paint("#ffffff", 0.05, stroke=34, blur=14))
    if warm > 0:                                                 # the deep water stays at about 4 C
        c.drawRect(skia.Rect.MakeLTRB(-100, 1150, 1180, LBOT + 60), paint(shader=linear((0, 1100), (0, LBOT), [col(GREEN, 0), col(GREEN, 0.22 * warm)])))
    # fish
    for (ph, fy_, s) in FISHES:
        u = (ph + t * 0.05 * (1 - frozen)) % 1.0
        fx = lerp(-120, 1200, u) if s != 0.8 else lerp(1200, -120, u)
        fish(c, fx, fy_ + 14 * math.sin(t * 1.5 + ph * 9) * (1 - frozen), s * 1.1, s == 0.8, t, frozen, fish_a)
    # ice piling up from the bottom (sinking world)
    if ice_frac > 0:
        ytop = lerp(LBOT + 40, LTOP - 6, ice_frac)
        c.drawRect(skia.Rect.MakeLTRB(-100, ytop, 1180, LBOT + 60), paint(shader=linear((0, ytop), (0, LBOT), [col("#e9fbff", 0.85), col(ICE, 0.62), col(ICE_D, 0.7)], [0, 0.3, 1])))
        n = int((LBOT - ytop) / 70) + 1
        for k in range(n):
            yy = LBOT - k * 70
            if yy < ytop: break
            c.drawLine(-100, yy, 1180, yy + 10 * math.sin(k), paint("#ffffff", 0.45, stroke=4))
        c.drawLine(-100, ytop, 1180, ytop, paint("#ffffff", 0.9, stroke=6))
    if slabs:
        for (sy, sa) in slabs:
            c.drawRoundRect(skia.Rect.MakeLTRB(-60, sy - 34, 1140, sy + 34), 20, 20, paint(shader=linear((0, sy - 34), (0, sy + 34), [col("#ffffff", 0.95 * sa), col(ICE, 0.9 * sa)])))
            c.drawRoundRect(skia.Rect.MakeLTRB(-60, sy - 34, 1140, sy + 34), 20, 20, paint("#ffffff", 0.8 * sa, stroke=4))
    c.restore()
    # floating ice lid
    if ice_top > 0:
        th = 130 * ice_top
        lid = skia.Rect.MakeLTRB(-100, LTOP - 22, 1180, LTOP + th)
        c.drawRect(lid, paint(shader=linear((0, LTOP - 22), (0, LTOP + th), [col("#ffffff"), col(ICE), col(ICE_D)], [0, 0.35, 1])))
        for k in range(9):
            x = 40 + k * 125
            c.drawLine(x, LTOP - 10, x + 30, LTOP + th - 10, paint("#ffffff", 0.35, stroke=4))
        c.drawRect(skia.Rect.MakeLTRB(-100, LTOP - 34, 1180, LTOP - 12), paint("#ffffff", 0.95))   # snow on the ice
    if cracks > 0:
        for k in range(5):
            r = random.Random(k)
            cp = skia.Path(); x = r.uniform(120, 960); y = r.uniform(820, 1350); cp.moveTo(x, y)
            for j in range(5): x += r.uniform(-60, 60); y += r.uniform(-50, 50); cp.lineTo(x, y)
            c.drawPath(cp, paint("#ffffff", 0.6 * cracks, stroke=4))
    # cold arrows from the night sky bouncing off the lid
    if cold > 0:
        for k in range(5):
            x = 150 + k * 190
            u = (t * 0.9 + k * 0.23) % 1.0
            y = lerp(430, LTOP - 40, min(1, u * 1.4))
            if u > 0.71: y = lerp(LTOP - 40, 560, (u - 0.71) / 0.29)
            al = cold * (1 - abs(u - 0.5) * 0.6)
            c.drawLine(x, y - 60, x, y, paint("#9fe3ff", al, stroke=10))
            ah = skia.Path(); dn = u <= 0.71
            ah.moveTo(x - 20, y - 6 if dn else y + 6); ah.lineTo(x, y + 18 if dn else y - 18); ah.lineTo(x + 20, y - 6 if dn else y + 6); ah.close()
            c.drawPath(ah, paint("#9fe3ff", al))
    c.restore()


# ---------------- molecules ----------------
BOND = 118
def honeycomb():
    pts = []; a = BOND; h = a * math.sqrt(3) / 2
    for r in range(-14, 15):
        for q in range(-5, 6):
            cx = q * 3 * a + (1.5 * a if r % 2 else 0); cy = r * h
            for (dx, dy) in ((-a, 0), (-a / 2, -h), (a / 2, -h), (a, 0), (a / 2, h), (-a / 2, h)):
                pts.append((round(cx + dx, 1), round(cy + dy, 1)))
    pts = sorted(set(pts))
    return [p for p in pts if abs(p[0]) < 1250 and abs(p[1]) < 1650]


HC = honeycomb()
HC_CENTRES = []
for r in range(-14, 15):
    for q in range(-5, 6):
        cx = q * 3 * BOND + (1.5 * BOND if r % 2 else 0); cy = r * BOND * math.sqrt(3) / 2
        if abs(cx) < 1250 and abs(cy) < 1650: HC_CENTRES.append((cx, cy))
NBR = []
for i, (x, y) in enumerate(HC):
    for j in range(i + 1, len(HC)):
        if abs(HC[j][0] - x) <= BOND + 2 and abs((HC[j][0] - x) ** 2 + (HC[j][1] - y) ** 2 - BOND ** 2) < 30: NBR.append((i, j))
LIQ = [(random.Random(900 + i).uniform(-0.25, 0.25), random.Random(1900 + i).uniform(-0.25, 0.25), random.Random(2900 + i).uniform(0, 6.28)) for i in range(len(HC))]
H_DIR = []
for i in range(len(HC)):
    js = [b if a_ == i else a_ for (a_, b) in NBR if i in (a_, b)]
    if js:
        j = js[i % len(js)]; H_DIR.append(math.degrees(math.atan2(HC[j][1] - HC[i][1], HC[j][0] - HC[i][0])))
    else:
        H_DIR.append(random.Random(i).uniform(0, 360))


def molecule(c, x, y, s, ang, a=1.0):
    for d in (-52, 52):
        r = math.radians(ang + d)
        hx, hy = x + 40 * s * math.cos(r), y + 40 * s * math.sin(r)
        c.drawCircle(hx, hy, 19 * s, paint(shader=radial(hx - 5 * s, hy - 5 * s, 22 * s, [col("#ffffff", a), col("#cfd8e3", a)])))
    c.drawCircle(x, y + 4 * s, 36 * s, paint("#000000", 0.3 * a, blur=8))
    c.drawCircle(x, y, 33 * s, paint(shader=radial(x - 10 * s, y - 10 * s, 40 * s, [col("#ff9a9a", a), col(OXY, a), col("#a3162a", a)], [0, 0.5, 1])))
    c.drawCircle(x - 11 * s, y - 12 * s, 8 * s, paint("#ffffff", 0.55 * a))


def lattice(c, t, cx, cy, z, lock, gaps=0.0, a=1.0, liquid_dense=0.82):
    """lock 0 = liquid jumble (molecules squeezed closer + wandering), 1 = locked rings with empty gaps"""
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(z, z)
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    k = eio(lock)
    pos = []
    for i, (x, y) in enumerate(HC):
        jx, jy, ph = LIQ[i]
        lx = x * liquid_dense + BOND * (jx + 0.22 * math.sin(t * 2.1 + ph)); ly = y * liquid_dense + BOND * (jy + 0.22 * math.cos(t * 1.8 + ph))
        vib = 3 * math.sin(t * 9 + ph)
        pos.append((lerp(lx, x + vib, k), lerp(ly, y + vib * 0.6, k)))
    # empty gaps glow
    if gaps > 0:
        for (gx, gy) in HC_CENTRES:
            if abs(gx) * z > W / 2 + 150 or abs(gy) * z > H / 2 + 150: continue
            c.drawCircle(gx, gy, BOND * 0.62, paint(GAP, 0.16 * gaps * (0.8 + 0.2 * math.sin(t * 4 + gx))))
            c.drawCircle(gx, gy, BOND * 0.62, paint(GAP, 0.55 * gaps, stroke=3))
    # bonds
    if k > 0.6:
        ba = (k - 0.6) / 0.4
        lx_, ly_ = (W / 2 + 200) / z, (H / 2 + 200) / z
        for (i, j) in NBR:
            (x0, y0), (x1, y1) = pos[i], pos[j]
            if abs(x0) > lx_ or abs(y0) > ly_: continue
            c.drawLine(x0, y0, x1, y1, paint(HI, 0.55 * ba, stroke=6))
    lim_x = (W / 2 + 120) / z + abs(cx - W / 2) / z; lim_y = (H / 2 + 120) / z + abs(cy - H / 2) / z
    for i, (x, y) in enumerate(pos):
        if abs(x) > lim_x or abs(y) > lim_y: continue
        ang = lerp(LIQ[i][2] * 57 + t * 40 * (1 - k), H_DIR[i], k)
        molecule(c, x, y, 1.0, ang)
    if a < 1: c.restore()
    c.restore()


# ---------------- beakers (twist) ----------------
def beaker(c, t, x, w, level, fill_top, fill_bot, solid, a=1.0, label=None, over=0.0):
    """x = centre; level = liquid top y; solid 0..1 makes it a block; over = ice rising above the rim"""
    top, bot = 760, 1380
    c.drawOval(skia.Rect.MakeLTRB(x - w / 2 - 20, bot - 10, x + w / 2 + 20, bot + 50), paint("#000000", 0.5, blur=20))
    body = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w / 2, level - over, x + w / 2, bot), 22, 22)
    wav = 0 if solid > 0.5 else 6 * math.sin(t * 3)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(x - w / 2, level - over + wav - 40, x + w / 2, bot), doAntiAlias=True)
    c.drawRRect(body, paint(shader=linear((0, level - over), (0, bot), [col(fill_top, 0.9 * a), col(fill_bot, 0.92 * a)])))
    if solid > 0:
        c.drawRRect(body, paint("#ffffff", 0.18 * solid * a))
        for k in range(4):
            yy = level - over + 40 + k * 120
            if yy < bot - 20: c.drawLine(x - w / 2 + 30, yy, x - w / 2 + 120, yy + 40, paint("#ffffff", 0.4 * solid * a, stroke=4))
    c.restore()
    if over > 0:                                    # dome bulging over the rim
        c.drawOval(skia.Rect.MakeLTRB(x - w / 2, level - over - 34, x + w / 2, level - over + 34), paint(shader=linear((0, level - over - 34), (0, level - over + 34), [col("#ffffff", a), col(fill_top, a)])))
    # glass
    g = skia.Path(); g.moveTo(x - w / 2 - 14, top); g.lineTo(x - w / 2 - 14, bot + 14); g.lineTo(x + w / 2 + 14, bot + 14); g.lineTo(x + w / 2 + 14, top)
    c.drawPath(g, paint("#e8f6ff", 0.55 * a, stroke=6)); c.drawPath(g, paint("#ffffff", 0.12 * a, stroke=28, blur=4))
    c.drawLine(x - w / 2 + 10, top + 30, x - w / 2 + 10, bot - 30, paint("#ffffff", 0.35 * a, stroke=10, blur=3))
    # start-level tick
    c.drawLine(x + w / 2 + 14, 900, x + w / 2 + 44, 900, paint("#ffffff", 0.7 * a, stroke=4))
    if label:
        f = skia.Font(TF_BLACK, 46); wd = f.measureText(label)
        c.drawString(label, x - wd / 2, 1470, f, paint("#ffffff", 0.9 * a))


def arrow(c, x, y0, y1, colr, a=1.0, w=14):
    if a <= 0: return
    c.drawLine(x, y0, x, y1, paint(colr, a, stroke=w))
    s = 1 if y1 > y0 else -1
    ah = skia.Path(); ah.moveTo(x - 30, y1 - 20 * s); ah.lineTo(x, y1 + 20 * s); ah.lineTo(x + 30, y1 - 20 * s); ah.close()
    c.drawPath(ah, paint(colr, a))


def twist_shot(c, t):
    bg_dark(c, t)
    z = 1.04 + 0.03 * prog(t, L2, 3)
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1080)
    # left: "most things" (melted wax) -> solid, level drops
    sl = eio(prog(t, SHRINK - 0.05, 0.7))
    beaker(c, t, 300, 380, lerp(900, 1050, sl), mixhex("#ffcf7a", "#f7e2b0", sl), mixhex(AMBER, "#d9b37a", sl), sl, label="MOST THINGS" if t < L4 - 0.2 else None)
    arrow(c, 300, 1050, 1180, "#ffffff", 0.9 * window(t, SHRINK, L3 + 0.1, 0.25, 0.25))
    # right: water -> ice, grows over the rim
    gw = eback(prog(t, GROWS - 0.05, 0.6), 1.2)
    beaker(c, t, 790, 380, 900, mixhex("#79c4f5", "#ffffff", gw), mixhex(WATER, ICE_D, gw), gw, label="WATER" if t < L4 - 0.2 else None, over=78 * gw)
    arrow(c, 790, 760, 650, HI, window(t, GROWS + 0.1, L4 - 0.25, 0.25, 0.2))
    # red marker X over the shrinking one when water grows
    fo = 1 - prog(t, L4 - 0.25, 0.2)                # accents leave before the push into the ice
    if fo > 0:
        c.saveLayerAlpha(None, int(255 * fo))
        marker_x(c, 300, 1150, 150, prog(t, GROWS - 0.05, 0.35))
        stamp(c, "+9%", 790, 1225, prog(t, GROWS + 0.25, 0.25), rot=-8, size=96)
        c.restore()
    c.restore()


# ---------------- docu accents (as d09-d11) ----------------
def marker_line(c, x0, y0, x1, y1, u, w=22, wob=5, a=0.95):
    if u <= 0: return
    p = skia.Path(); p.moveTo(x0, y0)
    for s in range(1, 9):
        v = s / 8 * clamp(u); p.lineTo(lerp(x0, x1, v) + wob * math.sin(s * 1.7), lerp(y0, y1, v) + wob * math.cos(s * 2.3))
    c.drawPath(p, paint(RED_M, a, stroke=w))


def marker_x(c, cx, cy, r, u):
    for k, (a, b) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        marker_line(c, cx + a[0] * r, cy + a[1] * r, cx + b[0] * r, cy + b[1] * r, clamp(u * 2 - k), 26)


def stamp(c, txt, x, y, u, rot=-8, size=104, colr=RED_M):
    if u <= 0: return
    s = eback(clamp(u)); f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.35), paint("#0b0f14", 0.55))
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.35), paint(colr, 1, stroke=10))
    c.drawString(txt, -w / 2, 0, f, paint(colr))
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


# ---------------- scenes ----------------
def cap_band(c, a=1.0):
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 620), paint(shader=linear((0, 240), (0, 620), [col("#06090d", 0.92 * a), col("#06090d", 0)])))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 240), paint("#06090d", 0.92 * a))
def scene_hook_lake(c, t):
    """'every lake would freeze solid' - the lake frozen top to bottom, fish locked in"""
    lake_scene(c, t, ice_frac=1.0, frozen=1.0, push=0.05 + 0.03 * prog(t, LAKE, 2), cracks=1.0, focus=(540, 1100))


def scene_zoom(c, t):
    """continuous push from the grown ice in the right beaker into its molecules"""
    u = eio(prog(t, L4 - 0.15, 1.2))
    if u < 1:
        zz = lerp(1.0, 9.0, u)
        c.save(); c.translate(790, 1000); c.scale(zz, zz); c.translate(-790, -1000)
        twist_shot(c, t); c.restore()
    if u > 0.35:
        q = prog(u, 0.35, 0.45)
        lock = prog(t, LOCKS, RINGS + 0.25 - LOCKS)
        zl = lerp(0.6, 1.0, eout(prog(t, L4 + 0.2, 2.2))) * (1 + 0.03 * prog(t, L5, 4))
        c.saveLayerAlpha(None, int(255 * q))
        bg_dark(c, t)
        lattice(c, t, 540, 1000, zl, lock, gaps=eout(prog(t, GAPS - 0.1, 0.5)))
        cap_band(c)
        c.restore()
    if t > GAPS - 0.2:
        callout(c, 540 + 0, 1000 + 0, 980, 1250, "EMPTY GAP", window(t, GAPS - 0.1, L6 - 0.1, 0.5, 0.2) * min(1, prog(t, GAPS - 0.1, 0.5) * 3), col_=GAP)
    if t > RINGS - 0.2:
        callout(c, 540 + BOND, 1000, 980, 690, "RINGS", window(t, RINGS - 0.1, GAPS - 0.15, 0.5, 0.15) * min(1, prog(t, RINGS - 0.1, 0.5) * 3))


def box_pack(c, t, x0, y0, x1, y1, ring, label, a=1.0, colr="#ffffff"):
    c.drawRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), 24, 24, paint(colr, 0.06 * a))
    c.drawRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), 24, 24, paint(colr, 0.85 * a, stroke=6))
    f = skia.Font(TF_BLACK, 48); w = f.measureText(label)
    c.drawString(label, (x0 + x1) / 2 - w / 2, y1 + 70, f, paint(colr, a))


RING12 = []
for (cx, cy) in ((-95, -165), (95, 165)):
    for k in range(6):
        an = math.radians(60 * k)
        RING12.append((cx + 0.6 * BOND * 0 + BOND * math.cos(an), cy + BOND * math.sin(an)))
DENSE12 = [((k % 3 - 1) * 78 + random.Random(k).uniform(-10, 10), (k // 3 - 1.5) * 76 + random.Random(k + 50).uniform(-10, 10)) for k in range(12)]


def scene_compare(c, t):
    """'same water, more space': 12 molecules squeezed in a small box vs the same 12 in rings in a bigger box"""
    bg_dark(c, t)
    a = eout(prog(t, L6 - 0.15, 0.3))
    z = 1.0 + 0.03 * prog(t, L6, 3)
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    # left box: water (tight)
    lx, ly = 270, 1000
    box_pack(c, t, lx - 200, ly - 270, lx + 200, ly + 270, False, "WATER", a, "#79c4f5")
    for k, (dx, dy) in enumerate(DENSE12):
        molecule(c, lx + dx * 1.3 + 6 * math.sin(t * 3 + k), ly + dy * 1.3 + 6 * math.cos(t * 2.6 + k), 0.95, k * 47 + t * 60, a)
    # right box: ice (rings) - grows on "more space"
    g = eout(prog(t, SPACE_ - 0.1, 0.5))
    rx, ry = 790, 1000
    hw = lerp(200, 255, g); hh = lerp(270, 360, g)
    box_pack(c, t, rx - hw, ry - hh, rx + hw, ry + hh, True, "ICE", a, ICE)
    sc = lerp(0.78, 0.95, g)
    pts = [(rx + dx * sc * 1.0, ry + dy * sc * 1.0) for (dx, dy) in RING12]
    for ring in (pts[:6], pts[6:]):
        for k in range(6):
            (x0, y0), (x1, y1) = ring[k], ring[(k + 1) % 6]
            c.drawLine(x0, y0, x1, y1, paint(HI, 0.55 * a, stroke=5))
    for (cx, cy) in ((-95, -165), (95, 165)):
        c.drawCircle(rx + cx * sc, ry + cy * sc, BOND * 0.55 * sc, paint(GAP, 0.18 * a))
    for k, (x, y) in enumerate(pts):
        molecule(c, x, y, 0.95, H_DIR[k] + 30, a)
    # "SAME 12" chips over both boxes
    sa = window(t, L6, LIGHTER - 0.1, 0.3, 0.2)
    if sa > 0:
        f = skia.Font(TF_BLACK, 40)
        for x in (lx, rx):
            s = "12 MOLECULES"; w = f.measureText(s)
            c.drawRoundRect(skia.Rect.MakeLTRB(x - w / 2 - 14, 575, x + w / 2 + 14, 629), 10, 10, paint("#ffffff", 0.9 * sa))
            c.drawString(s, x - w / 2, 618, f, paint("#111111", sa))
    c.restore()
    callout(c, 790 + 230, 1000 - 250, 1030, 1475, "MORE SPACE", window(t, SPACE_ - 0.05, L8 + 0.15, 0.5, 0.15) * min(1, prog(t, SPACE_ - 0.05, 0.5) * 3), col_=HI)


def scene_float(c, t):
    """'so ice is lighter, and it floats': back in the glass, the cube shoots up and bobs at the surface"""
    u = eout(prog(t, LIGHTER - 0.15, 0.9))
    y = lerp(GBOT - 140, WL + 40, u)
    bob = clamp(prog(t, FLOATS - 0.3, 0.3))
    y += 14 * math.sin(t * 4.2) * bob
    glass_shot(c, t, y, lerp(7, -4, u) + 3 * math.sin(t * 3) * bob, push=0.04 - 0.02 * prog(t, L8, 2), bob=bob)
    arrow(c, 920, 1260, 900, HI, window(t, LIGHTER - 0.1, FLOATS + 0.1, 0.25, 0.2))
    stamp(c, "FLOATS", 540, 1380, prog(t, FLOATS + 0.02, 0.25), rot=-6, size=96, colr=HI)


def scene_lake(c, t):
    """'on a lake, that ice becomes a lid. works like a blanket, water below stays liquid, fish survive all winter'"""
    ice = eout(prog(t, LID - 0.5, 0.8))
    push = 0.08 - 0.08 * eio(prog(t, L10 - 0.2, 1.0)) + 0.04 * prog(t, L12, 6)
    lake_scene(c, t, ice_top=max(0.25, ice), cold=eout(prog(t, BLANKET - 0.2, 0.5)), warm=eout(prog(t, LIQUID - 0.2, 0.6)), push=push, focus=(540, 1000))
    callout(c, 300, LTOP + 40, 420, 590, "ICE LID", window(t, LID - 0.1, BLANKET - 0.1, 0.5, 0.2) * min(1, prog(t, LID - 0.1, 0.5) * 3), right=False, col_=ICE)
    callout(c, 640, LTOP - 30, 700, 590, "BLANKET", window(t, BLANKET - 0.1, LIQUID - 0.1, 0.5, 0.2) * min(1, prog(t, BLANKET - 0.1, 0.5) * 3), right=False, col_=ICE)
    callout(c, 540, 1000, 600, 1250, "STILL LIQUID", window(t, LIQUID - 0.1, WINTER - 0.1, 0.5, 0.2) * min(1, prog(t, LIQUID - 0.1, 0.5) * 3), right=False, col_="#79c4f5")
    callout(c, 300, 1360, 520, 1420, "ABOUT 4°C", window(t, WINTER - 0.15, L15 - 0.15, 0.5, 0.2) * min(1, prog(t, WINTER - 0.15, 0.5) * 3), right=False, col_=GREEN, size=44)


def sink_state(t):
    """layers of ice form at the top, sink and pile up until the lake is solid"""
    tot = SOLID2 + 0.1 - (L15 - 0.1)
    v = clamp((t - (L15 - 0.1)) / tot)
    frac = eio(v)
    slabs = []
    for k in range(10):                          # 10 slabs, each falls in 0.6 s from the surface to the pile
        ts = (L15 - 0.1) + k * tot / 10
        u = (t - ts) / 0.6
        if 0 < u < 1:
            ytop = lerp(LBOT + 40, LTOP - 6, frac)
            slabs.append((lerp(LTOP + 30, ytop - 34, ein(u)), 1.0))
    return frac, slabs


def scene_sink(c, t):
    frac, slabs = sink_state(t)
    fr = eout(prog(t, SOLID2 - 0.2, 0.4))
    lake_scene(c, t, ice_frac=frac * 0.999, slabs=slabs, frozen=fr, push=0.02 * prog(t, L15, 4), focus=(540, 1100), cracks=fr)
    arrow(c, 920, 820, 1100, "#ffffff", 0.9 * window(t, L15, PILE + 0.4, 0.25, 0.25))
    callout(c, 540, 1380, 640, 1450, "PILING UP", window(t, BOTTOM - 0.2, SOLID2 - 0.15, 0.5, 0.15) * min(1, prog(t, BOTTOM - 0.2, 0.5) * 3), right=False, col_=ICE, size=44)
    marker_x(c, 540, 1080, 200, prog(t, SOLID2 + 0.05, 0.35))
    stamp(c, "FROZEN SOLID", 540, 1420, prog(t, SOLID2 + 0.3, 0.25), rot=-6, size=84)


def soda_can(c, t, x, y, bulge, burst, a=1.0):
    """red can, bulging ends, top popping off on burst"""
    w, h = 272, 470
    b = 40 * bulge
    shake = 6 * math.sin(t * 50) * bulge * (1 - burst)
    c.save(); c.translate(x + shake, y)
    c.drawOval(skia.Rect.MakeLTRB(-w / 2 - 30, h / 2 - 10, w / 2 + 30, h / 2 + 50), paint("#000000", 0.5, blur=20))
    body = skia.Path(); body.moveTo(-w / 2, -h / 2 + 30)
    body.cubicTo(-w / 2 - b, -h / 4, -w / 2 - b, h / 4, -w / 2, h / 2 - 30)
    body.quadTo(-w / 2, h / 2 + b * 0.3, 0, h / 2 + b * 0.3); body.quadTo(w / 2, h / 2 + b * 0.3, w / 2, h / 2 - 30)
    body.cubicTo(w / 2 + b, h / 4, w / 2 + b, -h / 4, w / 2, -h / 2 + 30)
    body.quadTo(w / 2, -h / 2 - b * 0.5, 0, -h / 2 - b * 0.5); body.quadTo(-w / 2, -h / 2 - b * 0.5, -w / 2, -h / 2 + 30); body.close()
    c.drawPath(body, paint(shader=linear((-w / 2 - b, 0), (w / 2 + b, 0), [col("#7a0d12"), col(CAN), col("#ff6a6a"), col(CAN), col("#5e0a0e")], [0, 0.3, 0.45, 0.7, 1])))
    c.drawLine(-w / 2 + 8, -h / 2 + 40, w / 2 - 8, -h / 2 + 40, paint("#e8e8ee", 0.9, stroke=14))
    c.drawLine(-w / 2 + 8, h / 2 - 40, w / 2 - 8, h / 2 - 40, paint("#e8e8ee", 0.9, stroke=14))
    # generic wave logo (no brand)
    wv = skia.Path(); wv.moveTo(-w / 2 - b * 0.5, 20)
    for k in range(9): wv.lineTo(lerp(-w / 2, w / 2, k / 8), 20 + 26 * math.sin(k * 1.1))
    c.drawPath(wv, paint("#ffffff", 0.9, stroke=16))
    c.drawLine(-w / 2 + 40, -h / 2 + 70, -w / 2 + 40, h / 2 - 70, paint("#ffffff", 0.35, stroke=14, blur=4))
    # frost
    for k in range(18):
        r = random.Random(k); fx = r.uniform(-w / 2, w / 2); fy = r.uniform(-h / 2 + 50, h / 2 - 50)
        c.drawCircle(fx, fy, r.uniform(3, 8), paint("#ffffff", 0.35))
    # lid + tab (pops off on burst)
    ly = -h / 2 - b * 0.5 - 160 * eout(burst)
    c.save(); c.translate(420 * ein(burst), ly); c.rotate(220 * burst)
    if burst > 0.5: c.saveLayerAlpha(None, int(255 * clamp(1 - (burst - 0.5) * 2)))
    c.drawOval(skia.Rect.MakeLTRB(-w / 2 + 6, -22, w / 2 - 6, 22), paint(shader=linear((0, -22), (0, 22), [col("#f4f4f8"), col("#a6a8b4")])))
    c.drawRoundRect(skia.Rect.MakeLTRB(-30, -10, 40, 8), 8, 8, paint("#8a8c98"))
    if burst > 0.5: c.restore()
    c.restore()
    if burst > 0:                                  # icy slush spraying up
        for k in range(26):
            r = random.Random(40 + k)
            ang = math.radians(-90 + r.uniform(-70, 70)); sp = r.uniform(150, 380)
            d = sp * eout(burst)
            sx, sy = d * math.cos(ang), -h / 2 + d * math.sin(ang) + 300 * burst * burst
            rr = r.uniform(10, 24) * (1 - 0.4 * burst)
            c.drawCircle(sx, sy, rr, paint("#ffffff" if k % 3 else "#ffd2d2", 0.9 * (1 - 0.6 * burst)))
    c.restore()


def scene_soda(c, t):
    bg_dark(c, t, "#9fe3ff")
    # freezer interior: frosted walls + shelf
    c.drawRect(skia.Rect.MakeLTRB(60, 560, 1020, 1480), paint(shader=linear((0, 560), (0, 1480), [col("#dff3ff", 0.10), col("#9fd3f0", 0.06)])))
    c.drawLine(0, 1455, W, 1455, paint("#cfefff", 0.45, stroke=10))
    for k in range(9):
        c.drawLine(40 + k * 125, 1455, 40 + k * 125, 1520, paint("#cfefff", 0.25, stroke=6))
    for k in range(30):
        r = random.Random(500 + k); c.drawCircle(r.uniform(70, 1010), r.uniform(570, 1470), r.uniform(2, 5), paint("#ffffff", 0.3))
    z = 1.0 + 0.05 * prog(t, L18 - 0.3, 3)
    c.save(); c.translate(540, 1050); c.scale(z, z); c.translate(-540, -1050)
    bulge = eio(prog(t, GROWING - 0.2, 1.4)) * 0.8 + 0.2 * eout(prog(t, FREEZER, 0.4))
    c.translate(540, 1000); c.scale(1.9, 1.9); c.translate(-540, -1000)
    soda_can(c, t, 540, 1000, bulge, eout(prog(t, BURSTS - 0.05, 0.7)))
    c.restore()
    fl = math.exp(-max(0, t - BURSTS) * 6) if t > BURSTS else 0
    if fl > 0.02: c.drawRect(skia.Rect.MakeWH(W, H), paint("#e6f8ff", 0.35 * fl))
    callout(c, 540 + 200, 1060, 990, 1340, "ICE GROWING", window(t, GROWING - 0.05, BURSTS - 0.1, 0.5, 0.15) * min(1, prog(t, GROWING - 0.05, 0.5) * 3), col_=ICE, size=46)
    stamp(c, "BURST", 540, 1400, prog(t, BURSTS + 0.15, 0.25), rot=-6, size=100, colr=HI)


def xfade(c, t, t0, d, new, old):
    q = 1 - prog(t, t0, d)
    new(c, t)
    if q > 0:
        c.saveLayerAlpha(None, int(255 * q)); old(c, t); c.restore()


CUT_LAKE = LAKE - 0.12


def draw_world(c, t):
    if t < CUT_LAKE: hook_shot(c, t); return
    if t < L2 - 0.15: scene_hook_lake(c, t); return
    if t < L4 - 0.15: twist_shot(c, t); return
    if t < L6 - 0.2: scene_zoom(c, t); return
    if t < L8 + 0.1: xfade(c, t, L6 - 0.2, 0.2, scene_compare, scene_zoom); return
    if t < L10 - 0.2: scene_float(c, t); return
    if t < L15 - 0.15: scene_lake(c, t); return
    if t < L18 - 0.2: scene_sink(c, t); return
    if t < VEND: xfade(c, t, L18 - 0.2, 0.2, scene_soda, scene_sink); return
    hook_shot(c, t - DUR)                  # hard cut back to the opening shot


KWCOL = {"lake": "#79c4f5", "shrink": AMBER, "grows": ICE, "rings": HI, "empty": GAP, "gaps": GAP, "space": HI, "lighter": ICE,
         "floats": HI, "lid": ICE, "blanket": ICE, "liquid": "#79c4f5", "all": GREEN, "winter": GREEN, "solid": RED_M,
         "growing": ICE, "bursts": RED_M}
CAPS = Captions(P, KWCOL, {"grows", "floats", "bursts"}, DUR)


def caption_strike(c, t):
    """red marker strike through 'shrink' in the line-2 caption (the twist)"""
    st = p1(2) - 0.05
    if not (st < t < L3 + 0.05): return
    for o in CAPS.layouts[2]["words"]:
        if o["w"]["w"].lower().startswith("shrink"):
            a = 1 - prog(t, L3 - 0.12, 0.16)
            marker_line(c, o["x"] - 10, o["y"] - 22, o["x"] + o["ww"] + 10, o["y"] - 30, eout(prog(t, st, 0.25)), 12, 2, 0.95 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((GROWS, 9), (SOLID2 + 0.05, 11), (BURSTS, 14), (CUT_LAKE, 7)):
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
    ev = [("hit", 0.0), ("whoosh", 0.05), ("whoosh", CUT_LAKE), ("hit", CUT_LAKE + 0.02),
          ("whoosh", L2 - 0.15), ("pop", SHRINK), ("pop", GROWS), ("paper", GROWS + 0.05), ("hit", GROWS + 0.3),
          ("whoosh", L4 - 0.15), ("tick", LOCKS), ("pop", RINGS), ("ding", GAPS),
          ("whoosh", L6 - 0.2), ("pop", SPACE_), ("whoosh", L8 - 0.2), ("pop", FLOATS),
          ("whoosh", L10 - 0.2), ("pop", LID), ("pop", BLANKET), ("tick", LIQUID), ("pop", WINTER),
          ("whoosh", L15 - 0.15), ("tick", PILE), ("riser", SOLID2 - 1.2), ("hit", SOLID2 + 0.05), ("paper", SOLID2 + 0.1),
          ("whoosh", L18 - 0.2), ("tick", GROWING), ("riser", BURSTS - 1.3), ("hit", BURSTS), ("pop", BURSTS + 0.15),
          ("whoosh", VEND - 0.05)]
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
