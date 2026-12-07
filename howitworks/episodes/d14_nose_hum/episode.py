"""D14 — Try humming with your nose shut (slate row 1). HOOK-FIRST format (owner 2026-12-02, plan "Hook-First Shorts Plan").
Structure as d13 (hook shot already moving, twist with red strike, one continuous outside-to-inside zoom, docu accents,
word-by-word captions, hard cut back to the opening shot); all parts drawn here.
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> vo_full.mp3 (pause after "hum." tightened 0.24 s) -> timings.json.
Sources (re-checked 2026-12-08): Grunge "Why it's impossible to hum when holding your nose"; Interesting Facts;
Straight Dope; speech science: voicing needs air flowing up past the vocal folds; humming = lips closed, air out the nose.
Owner rules: plain words, no studies on screen.
"""
import math, sys, os, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#E5332A"; HI = "#FFD92E"; AIR = "#BFF1FF"; WAVE = "#5FE3FF"; FLESH = "#E58A8A"; FLESH_D = "#7A2E3A"
HAND = "#c98f72"; HAND_D = "#7d4f3d"; HAND_L = "#f0c2a4"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 pinch your nose and try to hum | 1 you can't | 2 it's not your voice that quits | 3 it's the air
#  4 a hum starts in your throat | 5 where two vocal folds buzz | 6 they only buzz | 7 while air flows past them
#  8 with your lips shut | 9 that air leaves through your nose | 10 pinch it | 11 and the air gets trapped
#  12 in your mouth and throat | 13 pressure builds | 14 the airflow stops | 15 and the buzz dies in a second
#  16 let go of your nose | 17 and the hum comes right back
HUM0 = kw(0); CANT = kw(1); L2 = p0(2); VOICE = kw(2); L3 = p0(3); AIRW = kw(3)
L4 = p0(4); THROAT = kw(4); L5 = p0(5); FOLDS = kw(5); BUZZ5 = wt(5, 4); L6 = p0(6); BUZZ6 = wt(6, 2)
L7 = p0(7); AIR7 = kw(7); L8 = p0(8); LIPS = wt(8, 2); L9 = p0(9); NOSE9 = kw(9)
L10 = p0(10); L11 = p0(11); TRAPPED = kw(11); L12 = p0(12); MOUTH = wt(12, 2)
L13 = p0(13); PRESS = wt(13, 0); L14 = p0(14); STOPS = kw(14); L15 = p0(15); DIES = kw(15)
L16 = p0(16); LETGO = wt(16, 0); L17 = p0(17); HUM17 = kw(17)
VEND = P[-1]["t1"] + 0.38
TAB = 2.0


def bg_dark(c, t, tint="#5FD3FF"):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(W / 2, H * 0.52, 1300, [col("#14202c"), col("#0d141d"), col("#06090d")], [0, 0.55, 1])))
    c.drawCircle(820 + 30 * math.sin(t * 0.5), 760, 560, paint(shader=radial(820, 760, 560, [col(tint, 0.10), col(tint, 0)])))
    c.drawCircle(220, 1420 + 30 * math.sin(t * 0.4 + 1), 600, paint(shader=radial(220, 1420, 600, [col("#8C7BFF", 0.08), col("#8C7BFF", 0)])))


# ---------------- docu accents (as d09-d13) ----------------
def marker_line(c, x0, y0, x1, y1, u, w=22, wob=5, a=0.95):
    if u <= 0: return
    p = skia.Path(); p.moveTo(x0, y0)
    for s in range(1, 9):
        v = s / 8 * clamp(u); p.lineTo(lerp(x0, x1, v) + wob * math.sin(s * 1.7), lerp(y0, y1, v) + wob * math.cos(s * 2.3))
    c.drawPath(p, paint(RED_M, a, stroke=w))


def marker_x(c, cx, cy, r, u, a=0.95):
    for k, (p, q) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        marker_line(c, cx + p[0] * r, cy + p[1] * r, cx + q[0] * r, cy + q[1] * r, clamp(u * 2 - k), 26, a=a)


def marker_circle(c, cx, cy, rx, ry, u, w=14, a=0.95):
    if u <= 0: return
    p = skia.Path(); n = 48; m = int(n * 1.12 * clamp(u)) + 1
    for k in range(m):
        an = -2.2 + k / n * 6.283
        rr = 1 + 0.06 * math.sin(k * 0.4) + 0.05 * k / n
        px, py = cx + rx * rr * math.cos(an), cy + ry * rr * math.sin(an)
        (p.moveTo if k == 0 else p.lineTo)(px, py)
    c.drawPath(p, paint(RED_M, a, stroke=w))


def stamp(c, txt, x, y, u, rot=-8, size=104, colr=RED_M):
    if u <= 0: return
    s = eback(clamp(u)); f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.35), paint("#0b0f14", 0.6))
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


def ck(t, t0, t1):
    return window(t, t0, t1, 0.5, 0.2) * min(1, prog(t, t0, 0.5) * 3)


def series_tab(c, t):
    u = eout(prog(t, TAB, 0.3)) * (1 - prog(t, VEND - 0.2, 0.2))
    if u <= 0: return
    f = skia.Font(TF_BLACK, 34); s = "HOW IT WORKS"; w = f.measureText(s)
    c.drawRect(skia.Rect.MakeLTRB(60, 1490, 60 + (w + 36) * u, 1546), paint(HI))
    if u > 0.6: c.drawString(s, 78, 1530, f, paint("#111111"))


# ---------------- the head (profile facing right) ----------------
def head_path():
    p = skia.Path(); p.moveTo(420, 1760)
    p.cubicTo(390, 1450, 230, 1260, 240, 900)
    p.cubicTo(250, 560, 520, 420, 700, 520)
    p.cubicTo(780, 570, 805, 660, 792, 725)
    p.lineTo(885, 858); p.cubicTo(880, 875, 850, 885, 805, 885)
    p.cubicTo(825, 900, 832, 920, 818, 936); p.lineTo(792, 948)
    p.cubicTo(826, 962, 828, 992, 805, 1004)
    p.cubicTo(822, 1062, 792, 1112, 722, 1122)
    p.cubicTo(682, 1132, 664, 1152, 664, 1205); p.lineTo(690, 1760); p.close()
    return p


HEAD = head_path()
VB = (618, 1150)                     # voice box (vocal folds) in head coords
NOSTRIL = (858, 880)
# airway the hum air follows: lungs -> windpipe -> vocal folds -> throat -> back of the nose -> out the nostril
AIRWAY = [(618, 1780), (618, 1400), (618, 1160), (606, 1070), (575, 985), (570, 900), (612, 852), (700, 838), (790, 850), (850, 874), (930, 905), (1060, 950)]


def apt(u, pts=AIRWAY):
    u = clamp(u) * (len(pts) - 1); i = min(int(u), len(pts) - 2); f = u - i
    return lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f)


def airway_paths():
    # nasal passage + throat (one connected tube) and the closed mouth cavity
    nz = skia.Path(); nz.moveTo(845, 862); nz.cubicTo(790, 822, 700, 812, 610, 826)
    nz.cubicTo(545, 840, 540, 930, 552, 990); nz.cubicTo(565, 1060, 588, 1110, 592, 1160)
    nz.lineTo(592, 1800); nz.lineTo(644, 1800); nz.lineTo(644, 1160)
    nz.cubicTo(640, 1100, 620, 1050, 606, 990); nz.cubicTo(596, 930, 600, 880, 630, 866)
    nz.cubicTo(700, 858, 780, 868, 835, 892); nz.close()
    mo = skia.Path(); mo.moveTo(792, 948); mo.cubicTo(740, 930, 660, 925, 612, 940)
    mo.cubicTo(600, 960, 604, 990, 618, 1000); mo.cubicTo(680, 1000, 750, 990, 792, 955); mo.close()
    return nz, mo


NZ, MO = airway_paths()


def head_scene(c, t, xray, trapped=0.0, lips_glow=0.0):
    c.drawPath(HEAD, paint(shader=linear((240, 0), (885, 0), [col("#1d2938"), col("#33475e"), col("#3d5571")])))
    c.drawPath(HEAD, paint("#8fb6e0", 0.35, stroke=4))
    if xray > 0:
        c.save(); c.clipPath(HEAD, doAntiAlias=True)
        c.drawPath(HEAD, paint("#0b1420", 0.55 * xray))
        fill = mixhex(FLESH, "#ff4d4d", trapped)
        c.drawPath(NZ, paint(fill, 0.72 * xray)); c.drawPath(NZ, paint("#ffd0d0", 0.8 * xray, stroke=4))
        c.drawPath(MO, paint(mixhex(FLESH_D, "#c0303a", trapped), 0.85 * xray)); c.drawPath(MO, paint("#ffd0d0", 0.6 * xray, stroke=3))
        # tongue
        tg = skia.Path(); tg.moveTo(780, 975); tg.cubicTo(720, 945, 650, 945, 615, 985); tg.cubicTo(640, 1010, 740, 1005, 780, 975)
        c.drawPath(tg, paint("#c2566a", 0.8 * xray))
        for k in range(12):                         # windpipe rings
            yy = 1200 + k * 34
            c.drawLine(586, yy, 650, yy, paint("#ffe6e6", 0.7 * xray, stroke=8))
        # vocal folds marker (small)
        c.drawLine(VB[0] - 26, VB[1], VB[0] + 26, VB[1], paint("#ffffff", 0.9 * xray, stroke=8))
        c.restore()
    if lips_glow > 0:
        c.drawLine(790, 948, 822, 952, paint(HI, lips_glow, stroke=10))
    c.drawCircle(735, 700, 16, paint("#cfe2ff", 0.8))     # eye


def hand(c, pinch, a=1.0, open_dx=0.0):
    """pinching hand from the right; pinch 0 = fingers apart, 1 = nose squeezed shut"""
    if a <= 0: return
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    ox = open_dx
    gap = lerp(70, 0, eio(pinch))
    # forearm + palm
    pal = skia.Path(); pal.moveTo(1090 + ox, 1250); pal.cubicTo(1040 + ox, 1120, 960 + ox, 1010, 965 + ox, 930)
    pal.cubicTo(970 + ox, 850, 1020 + ox, 800, 1080 + ox, 800); pal.lineTo(1500, 760); pal.lineTo(1500, 1400); pal.lineTo(1150 + ox, 1400); pal.close()
    c.drawPath(pal, paint("#000000", 0.35, blur=18))
    c.drawPath(pal, paint(shader=linear((960, 0), (1100, 0), [col(HAND_L), col(HAND), col(HAND_D)])))
    # index finger (over the top of the nose) and thumb (under it)
    def finger(x0, y0, x1, y1, r):
        c.drawLine(x0, y0, x1, y1, paint(HAND_D, 1, stroke=r * 2 + 6))
        c.drawLine(x0, y0, x1, y1, paint(shader=linear((x0, y0 - r), (x0, y0 + r), [col(HAND_L), col(HAND), col(HAND_D)]), stroke=r * 2))
        c.drawCircle(x1, y1, r * 0.55, paint("#f7d9c6", 0.85))           # nail
    finger(990 + ox, 860, 846 + ox * 1.2, 838 - gap * 0.6, 34)
    finger(1000 + ox, 960, 862 + ox * 1.2, 892 + gap * 0.6, 36)
    if a < 1: c.restore()


def hum_wave(c, t, amp, x0=110, x1=970, y=1330, a=1.0):
    """oscilloscope-style hum wave (mute test: alive vs flat)"""
    if a <= 0: return
    p = skia.Path(); n = 140
    for k in range(n + 1):
        x = lerp(x0, x1, k / n); e = math.sin(math.pi * k / n) ** 0.6
        yy = y + amp * e * (math.sin(k * 0.55 - t * 14) * 0.75 + 0.25 * math.sin(k * 1.3 - t * 23))
        (p.moveTo if k == 0 else p.lineTo)(x, yy)
    c.drawPath(p, paint(WAVE, 0.35 * a, stroke=22, blur=10))
    c.drawPath(p, paint(WAVE, 0.95 * a, stroke=8))


def nose_rings(c, t, a, x=NOSTRIL[0] + 40, y=NOSTRIL[1] + 20):
    if a <= 0: return
    for k in range(3):
        u = (t * 1.3 + k / 3) % 1
        r = 40 + u * 170
        c.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), -40, 80, False, paint(WAVE, a * (1 - u), stroke=8))


# ---------------- hook / payoff ----------------
HOOK_OX = -130                             # head shifted left so the hand fits


def hook_shot(c, t, pinch_override=None, wave_amp=None, push=0.0, xray=0.0):
    bg_dark(c, t)
    pin = eio(prog(t, -0.4, 1.9)) if pinch_override is None else pinch_override
    if wave_amp is None:
        wave_amp = 95 * (1 - eio(prog(t, CANT - 0.35, 0.55))) * (1 - 0.25 * pin) + 4
    z = 1.0 + 0.05 * clamp((t + 0.3) / 3) + push
    fx, fy = lerp(540, 760 + HOOK_OX, push / 0.6 if push else 0), lerp(1000, 870, push / 0.6 if push else 0)
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-fx, -fy)
    c.save(); c.translate(HOOK_OX, 0)
    head_scene(c, t, xray)
    hand(c, pin)
    c.restore()
    c.restore()
    return wave_amp


def scene_hook(c, t):
    amp = hook_shot(c, t)
    hum_wave(c, t, amp)
    # flat line gets an X on "can't"
    marker_x(c, 540, 1330, 110, prog(t, CANT + 0.15, 0.3), a=0.95 * (1 - prog(t, L2 + 0.6, 0.25)))


# ---------------- twist: not your voice -> the air ----------------
def scene_twist(c, t):
    push = 0.6 * eio(prog(t, L3 - 0.4, 1.2))
    xr = eout(prog(t, L3 - 0.3, 0.5))
    hook_shot(c, t, 1.0, 4, push, xr)
    z = 1.05 + push
    fx, fy = lerp(540, 760 + HOOK_OX, push / 0.6), lerp(1000, 870, push / 0.6)
    S = lambda x, y: (540 + (x + HOOK_OX - fx) * z, 1000 + (y - fy) * z)
    # trapped air particles behind the pinch
    if xr > 0:
        c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-fx, -fy); c.translate(HOOK_OX, 0)
        for k in range(26):
            r = random.Random(40 + k); u = r.uniform(0.42, 0.86)
            x_, y_ = apt(u); x_ += 7 * math.sin(t * 9 + k); y_ += 6 * math.cos(t * 11 + k)
            c.drawCircle(x_, y_, 9, paint("#ffffff", 0.9 * xr)); c.drawCircle(x_, y_, 16, paint(AIR, 0.3 * xr))
        c.restore()
    va = 1 - prog(t, L3 - 0.2, 0.3)
    hum_wave(c, t, 4, a=va)
    marker_x(c, 540, 1330, 110, 1.0, a=0.95 * va * (1 - prog(t, L3 - 0.2, 0.3)))
    stamp(c, "MYTH", 540, 1260, prog(t, VOICE + 0.35, 0.25) * va, rot=-8, size=100)
    nx, ny = S(700, 842)
    callout(c, nx, ny, 90, 1250, "AIR", ck(t, AIRW - 0.1, L4 - 0.1), right=False, col_=AIR)


# ---------------- continuous zoom: x-ray head -> voice box ----------------
def scene_head(c, t):
    """continues the twist push (z 1.65 on the nose) down the throat and into the voice box"""
    bg_dark(c, t)
    vbx, vby = VB[0] + HOOK_OX, VB[1]
    mv = eio(prog(t, L4 - 0.15, 1.3))                 # glide down to the throat
    zu = eio(prog(t, FOLDS - 0.6, 1.0))               # then dive in
    fx = lerp(lerp(760 + HOOK_OX, vbx, mv), vbx, zu); fy = lerp(lerp(870, 1080, mv), vby, zu)
    z = lerp(lerp(1.65, 2.1, mv), 7.5, zu)
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-fx, -fy)
    c.save(); c.translate(HOOK_OX, 0)
    head_scene(c, t, 1.0)
    ha = 1 - eio(prog(t, L4 - 0.1, 0.4))
    hand(c, 1.0, ha, 260 * (1 - ha))
    g = eout(prog(t, THROAT - 0.1, 0.4))
    c.drawCircle(VB[0], VB[1], 60, paint(shader=radial(VB[0], VB[1], 60, [col(HI, 0.6 * g), col(HI, 0)])))
    c.restore(); c.restore()
    sx, sy = 540 + (vbx - fx) * z, 1000 + (vby - fy) * z
    callout(c, sx + 50, sy, 990, sy + 160, "THROAT", ck(t, THROAT - 0.05, FOLDS - 0.6), col_=FLESH)


# ---------------- inside: the vocal folds from above ----------------
def folds(c, t, buzz, air, cx=540, cy=980):
    # surrounding tissue
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(cx, cy, 900, [col("#5a1d2a"), col("#2b0b12"), col("#14050a")], [0, 0.6, 1])))
    for k in range(10):
        r = random.Random(90 + k)
        c.drawCircle(r.uniform(0, W), r.uniform(300, 1700), r.uniform(70, 150), paint("#6a2433", 0.35, blur=30))
    ring = skia.Rect.MakeLTRB(cx - 360, cy - 420, cx + 360, cy + 420)
    c.drawOval(ring, paint(shader=radial(cx, cy, 440, [col("#3b1018"), col("#8a3344"), col(FLESH)], [0, 0.75, 1])))
    c.drawOval(ring, paint("#ffd6d6", 0.5, stroke=6))
    # the gap between the folds (dark V), opening and closing fast while buzzing
    vib = buzz * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 11))
    gw = 10 + 70 * vib + 18 * air
    gap = skia.Path(); gap.moveTo(cx, cy - 330); gap.lineTo(cx - gw, cy + 320); gap.lineTo(cx + gw, cy + 320); gap.close()
    c.drawPath(gap, paint("#08020400" if False else "#080204"))
    for s in (-1, 1):
        fp = skia.Path(); fp.moveTo(cx, cy - 335)
        fp.cubicTo(cx + s * 70, cy - 250, cx + s * 190, cy + 80, cx + s * 170, cy + 330)
        fp.lineTo(cx + s * gw, cy + 320); fp.close()
        c.drawPath(fp, paint(shader=linear((cx + s * gw, 0), (cx + s * 280, 0), [col("#ffffff"), col("#f4d4d6"), col("#d9939a")])))
        c.drawPath(fp, paint("#ffffff", 0.6, stroke=4))
        if buzz > 0:                                       # motion blur edge
            c.drawLine(cx + s * gw, cy + 320, cx, cy - 330, paint("#ffffff", 0.35 * buzz, stroke=14, blur=6))
    # air rising through the gap (towards the camera): particles spray out of the slit
    if air > 0:
        for k in range(36):
            r = random.Random(500 + k); u = (t * 0.9 + r.random()) % 1
            yy = lerp(cy + 300, cy - 300, r.random())
            ang = r.uniform(0, 6.283); d = 20 + u * 520
            x_, y_ = cx + math.cos(ang) * d * 0.9, yy + math.sin(ang) * d * 0.35
            fa = air * min(1, u * 5, (1 - u) * 3)
            c.drawCircle(x_, y_, 6 + 10 * u, paint("#ffffff", 0.85 * fa)); c.drawCircle(x_, y_, 18 + 14 * u, paint(AIR, 0.18 * fa))
    if buzz > 0:                                           # buzz rings
        for k in range(3):
            u = (t * 1.6 + k / 3) % 1; r = 380 + u * 260
            c.drawOval(skia.Rect.MakeLTRB(cx - r, cy - r * 1.12, cx + r, cy + r * 1.12), paint(WAVE, 0.5 * buzz * (1 - u), stroke=7))


def scene_folds(c, t):
    z = lerp(1.25, 1.0, eout(prog(t, FOLDS - 0.2, 1.0))) + 0.03 * prog(t, L6, 4)
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    buzz = eout(prog(t, BUZZ5 - 0.1, 0.3)) * (1 - 0.6 * window(t, L6 - 0.05, BUZZ6 - 0.1, 0.15, 0.15))
    air = eout(prog(t, AIR7 - 0.15, 0.4))
    if t < AIR7 - 0.15:
        buzz *= 1.0
    folds(c, t, buzz, air)
    c.restore()
    callout(c, 640, 760, 1000, 560, "VOCAL FOLDS", ck(t, FOLDS - 0.05, L7 - 0.2), col_=HI, size=46)
    callout(c, 540, 1180, 1000, 1330, "AIR IN = BUZZ", ck(t, AIR7 - 0.05, L8 - 0.25), col_=AIR, size=46)


def scene_zoom(c, t):
    q = prog(t, FOLDS - 0.25, 0.45)
    if q < 1: scene_head(c, t)
    if q > 0:
        c.saveLayerAlpha(None, int(255 * eio(q))); scene_folds(c, t); c.restore()


# ---------------- the hum air path: lips shut, out the nose ----------------
CS_Z, CS_FX, CS_FY = 1.32, 690, 1010            # cross-section framing (head big, centred)


def cs_begin(c, t, extra=0.0):
    z = CS_Z + extra; c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-CS_FX, -CS_FY); return z


def cs_pt(x, y, z):
    return 540 + (x - CS_FX) * z, 1000 + (y - CS_FY) * z


def air_flow(c, t, a, stop_u=1.0, frozen=0.0, pile=0.0, n=40):
    """particles along the airway; stop_u caps how far they get (pinched nose); frozen = no movement"""
    if a <= 0: return
    for k in range(n):
        r = random.Random(700 + k); ph = r.random()
        u = (t * 0.33 * (1 - frozen) + ph + frozen * 0) % 1.0
        if stop_u < 1:
            # trapped: particles pile up below the pinch and jiggle
            u = lerp(0.02, stop_u, (ph * 0.9 + 0.1) ** (1 - 0.6 * pile))
        x_, y_ = apt(u)
        j = (1 - frozen) * (6 if stop_u < 1 else 2)
        x_ += j * math.sin(t * 10 + k); y_ += j * math.cos(t * 12 + k)
        c.drawCircle(x_, y_, 8, paint("#ffffff", 0.95 * a)); c.drawCircle(x_, y_, 15, paint(AIR, 0.3 * a))


def scene_path(c, t):
    bg_dark(c, t)
    z = cs_begin(c, t, 0.04 * prog(t, L8, 3))
    lg = window(t, LIPS - 0.1, L9 + 0.3, 0.2, 0.3)
    head_scene(c, t, 1.0, 0.0, lg)
    air_flow(c, t, eout(prog(t, L8 - 0.2, 0.4)))
    nose_rings(c, t, eout(prog(t, NOSE9 - 0.2, 0.4)))
    c.restore()
    lx, ly = cs_pt(806, 950, z)
    marker_circle(c, lx, ly, 70, 60, prog(t, LIPS - 0.05, 0.4) * (1 - prog(t, L9 + 0.3, 0.2)))
    callout(c, lx + 40, ly + 60, 1000, 1330, "LIPS SHUT", ck(t, LIPS, NOSE9 - 0.2), col_=HI, size=46)
    nx, ny = cs_pt(*NOSTRIL, z)
    callout(c, nx + 10, ny - 20, 1000, 560, "OUT THE NOSE", ck(t, NOSE9 - 0.05, L10 - 0.1), col_=AIR, size=46)


def scene_trap(c, t):
    bg_dark(c, t, "#FF6A5F")
    z = cs_begin(c, t, 0.06 * eio(prog(t, L11, 2.5)))
    pin = eio(prog(t, L10 - 0.25, 0.45))
    tr = eout(prog(t, TRAPPED - 0.2, 0.6))
    head_scene(c, t, 1.0, 0.45 * tr)
    a_out = 1 - pin
    air_flow(c, t, a_out)                                  # the old free flow fades out
    air_flow(c, t, pin, stop_u=0.70, pile=tr)              # ... and the trapped crowd builds up
    hand(c, pin)
    c.restore()
    stamp(c, "TRAPPED", 600, 1395, prog(t, TRAPPED + 0.1, 0.25), rot=-6, size=96)
    mx, my = cs_pt(700, 965, z)
    callout(c, mx, my, 1000, 1240, "MOUTH + THROAT", ck(t, MOUTH - 0.2, L13 - 0.1), col_=FLESH, size=44)


def gauge(c, x, y, r, v, a=1.0):
    if a <= 0: return
    c.saveLayerAlpha(None, int(255 * a))
    c.drawCircle(x, y, r + 14, paint("#000000", 0.5, blur=12))
    c.drawCircle(x, y, r, paint(shader=radial(x, y - r * 0.3, r * 1.3, [col("#2c3a4c"), col("#121a24")])))
    c.drawCircle(x, y, r, paint("#ffffff", 0.85, stroke=7))
    c.drawArc(skia.Rect.MakeLTRB(x - r * 0.78, y - r * 0.78, x + r * 0.78, y + r * 0.78), 135, 270 * 0.7, False, paint("#3ad38a", 0.9, stroke=14))
    c.drawArc(skia.Rect.MakeLTRB(x - r * 0.78, y - r * 0.78, x + r * 0.78, y + r * 0.78), 135 + 270 * 0.7, 270 * 0.3, False, paint(RED_M, 0.95, stroke=14))
    an = math.radians(135 + 270 * clamp(v))
    c.drawLine(x, y, x + math.cos(an) * r * 0.7, y + math.sin(an) * r * 0.7, paint(HI, 1, stroke=10))
    c.drawCircle(x, y, 14, paint(HI))
    c.restore()


def scene_pressure(c, t):
    bg_dark(c, t, "#FF6A5F")
    z = cs_begin(c, t, 0.06 + 0.04 * prog(t, L13, 4))
    head_scene(c, t, 1.0, 0.45 + 0.4 * eout(prog(t, PRESS, 1.2)))
    fr = eout(prog(t, STOPS - 0.15, 0.3))
    air_flow(c, t, 1.0, stop_u=0.70, pile=1.0, frozen=fr)
    hand(c, 1.0)
    # buzz at the voice box: rings that die on "dies"
    bz = 1 - eout(prog(t, DIES - 0.1, 0.5))
    for k in range(3):
        u = (t * 1.6 + k / 3) % 1; rr = 30 + u * 90
        c.drawArc(skia.Rect.MakeLTRB(VB[0] - rr, VB[1] - rr, VB[0] + rr, VB[1] + rr), 150, 60, False, paint(WAVE, 0.9 * bz * (1 - u), stroke=6))
    c.restore()
    v = 0.15 + 0.8 * eout(prog(t, PRESS - 0.1, 1.4)) + 0.02 * math.sin(t * 30) * (1 - fr)
    gauge(c, 840, 1260, 120, v, eout(prog(t, L13 - 0.2, 0.35)))
    if t > L13 - 0.2:
        f = skia.Font(TF_BLACK, 40); s = "PRESSURE"; w_ = f.measureText(s); a = eout(prog(t, L13 - 0.1, 0.3))
        c.drawRect(skia.Rect.MakeLTRB(840 - w_ / 2 - 12, 1400, 840 + w_ / 2 + 12, 1452), paint(HI, a))
        c.drawString(s, 840 - w_ / 2, 1440, f, paint("#111111", a))
    # airflow stops: red X on the frozen crowd
    ax, ay = cs_pt(*apt(0.55), z)
    marker_x(c, ax, ay, 85, prog(t, STOPS + 0.05, 0.3) * (1 - prog(t, DIES + 0.2, 0.2)))
    stamp(c, "NO HUM", 470, 1395, prog(t, DIES + 0.15, 0.25), rot=-6, size=92)


# ---------------- payoff: let go, the hum comes back ----------------
def scene_payoff(c, t):
    rel = eio(prog(t, LETGO - 0.1, 0.6))
    bg_dark(c, t)
    z = 1.0 + 0.04 * prog(t, L16, 3)
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    c.save(); c.translate(HOOK_OX, 0)
    head_scene(c, t, 0.0)
    hand(c, 1 - rel, 1.0, 150 * rel)
    nose_rings(c, t, eout(prog(t, HUM17 - 0.2, 0.4)))
    c.restore(); c.restore()
    amp = 4 + 95 * eout(prog(t, HUM17 - 0.25, 0.5))
    hum_wave(c, t, amp)
    stamp(c, "HUM'S BACK", 540, 1500 - 70, prog(t, HUM17 + 0.35, 0.25) * 0, rot=-6, size=84, colr=HI)


# ---------------- assembly ----------------
def cap_band(c, a=1.0):
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 620), paint(shader=linear((0, 240), (0, 620), [col("#06090d", 0.85 * a), col("#06090d", 0)])))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 240), paint("#06090d", 0.85 * a))


def xfade(c, t, t0, d, new, old):
    q = 1 - prog(t, t0, d)
    new(c, t)
    if q > 0:
        c.saveLayerAlpha(None, int(255 * q)); old(c, t); c.restore()


def draw_world(c, t):
    if t < L2 - 0.1: scene_hook(c, t); return
    if t < L4 - 0.1: scene_twist(c, t); return
    if t < L8 - 0.2: xfade(c, t, L4 - 0.1, 0.25, scene_zoom, scene_twist); cap_band(c, 0.6 * prog(t, FOLDS, 0.4)); return
    if t < L10 - 0.25: xfade(c, t, L8 - 0.2, 0.3, scene_path, scene_folds); return
    if t < L13 - 0.2: scene_trap(c, t); return
    if t < L16 - 0.2: xfade(c, t, L13 - 0.2, 0.2, scene_pressure, scene_trap); return
    if t < VEND: xfade(c, t, L16 - 0.2, 0.25, scene_payoff, scene_pressure); return
    scene_hook(c, t - DUR)                 # hard cut back to the opening shot


KWCOL = {"hum": WAVE, "can't": RED_M, "voice": RED_M, "air": AIR, "throat": FLESH, "vocal": HI, "folds": HI,
         "nose": AIR, "trapped": RED_M, "stops": RED_M, "dies": RED_M}
CAPS = Captions(P, KWCOL, {"can't", "air", "trapped"}, DUR)


def caption_strike(c, t):
    """red marker strike through 'voice' in the line-2 caption (the twist)"""
    st = VOICE + 0.25
    if not (st < t < L3 + 0.1): return
    for o in CAPS.layouts[2]["words"]:
        if o["w"]["w"].lower().startswith("voice"):
            a = 1 - prog(t, L3 - 0.12, 0.16)
            marker_line(c, o["x"] - 10, o["y"] - 22, o["x"] + o["ww"] + 10, o["y"] - 30, eout(prog(t, st, 0.25)), 12, 2, 0.95 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((CANT + 0.1, 10), (TRAPPED + 0.1, 9), (STOPS + 0.05, 10), (HUM17 + 0.1, 8)):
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
    ev = [("hit", 0.0), ("whoosh", 0.05), ("pop", HUM0), ("hit", CANT + 0.1), ("paper", CANT + 0.15),
          ("whoosh", L2 - 0.1), ("paper", VOICE + 0.25), ("hit", VOICE + 0.35), ("whoosh", L3 - 0.3), ("pop", AIRW),
          ("whoosh", L4 - 0.1), ("tick", THROAT), ("whoosh", FOLDS - 0.5), ("ding", FOLDS), ("pop", AIR7),
          ("whoosh", L8 - 0.2), ("paper", LIPS), ("pop", NOSE9), ("whoosh", L10 - 0.25), ("hit", TRAPPED + 0.1),
          ("paper", TRAPPED + 0.12), ("tick", PRESS), ("tick", PRESS + 0.4), ("tick", PRESS + 0.8), ("hit", STOPS + 0.05),
          ("hit", DIES + 0.15), ("whoosh", L16 - 0.2), ("riser", HUM17 - 1.2), ("pop", HUM17), ("ding", HUM17 + 0.1),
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
