"""D11 — Why your foot falls asleep (remake of HIW18). HOOK-FIRST format (owner 2026-12-02, plan "Hook-First Shorts Plan").
Built on d10's structure (hook shot, docu accents, captions, hard cut back to the opening) + hiw18's drawn parts (foot with
pins-and-needles sparkles, sleepy face, zzz, warning cards) imported from episodes/hiw18_foot_asleep/episode.py.
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> timings.json via tools/el_timings.py. Every beat is timed from the word times.
Sources (re-checked 2026-12-05):
 - MSD Manual (Consumer) "When the Foot Is Asleep": pressure on the nerve that supplies the foot interferes with the blood
   supply to that nerve; the nerve gives off abnormal signals (pins and needles); relieving the pressure restores it.
 - The Conversation "What happens when your foot falls asleep?": nerves squished by the way you sit; once you move the nerves
   "wake up" -> pins and needles; lasts a minute or two; switch positions, don't cross legs too long.
 - Cleveland Clinic "Should you worry about pins and needles?": usually harmless and temporary; get checked if tingling
   starts suddenly without an obvious cause or is constant / long-lasting.
Owner rules: plain words, no studies on screen. Health row: "Educational only, not medical advice." on screen + in the caption.
"""
import math, sys, os, json, subprocess, random, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *
_spec = importlib.util.spec_from_file_location("h18", os.path.join(HERE, "..", "hiw18_foot_asleep", "episode.py"))
h18 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(h18)

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#E5332A"; HI = "#FFD92E"; NERVE = "#FFC83D"; SPARK = "#FFE27A"; BLOOD = "#FF4D5E"; GREEN = "#1fb98a"
SKIN = "#F1BE9B"; SKIN_D = "#D99C76"; NUMB = "#9FB3D6"; JEAN = "#3B5B9A"; JEAN_D = "#24396a"; PINK = "#FF8FB1"


def p0(i): return P[i]["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 hook | 1 not your foot sleeping | 2 a nerve you squashed | 3 long nerve carries messages | 4 foot to brain
#             5 cross your legs | 6 or sit on it | 7 squeeze that nerve | 8 starves it of blood | 9 messages go quiet
#             10 then you move | 11 blood rushes back | 12 fires all at once | 13 messy static = tingle | 14 minute or two
#             15 tingling from nowhere | 16 won't go away | 17 see a doctor
REBOOT = wt(0, 6); L1 = p0(1); FOOTW = kw(1); L2 = p0(2); SQUASHED = wt(2, 4)
L3 = p0(3); MESSAGES = kw(3); L4 = p0(4); BRAIN = kw(4)
L5 = p0(5); L6 = p0(6); SIT = wt(6, 1); L7 = p0(7); SQUEEZE = kw(7)
L8 = p0(8); BLOODW = kw(8); L9 = p0(9); QUIET = kw(9)
L10 = p0(10); MOVE = kw(10); L11 = p0(11); RUSH = wt(11, 1); L12 = p0(12); FIRES = wt(12, 3); ALL = kw(12)
L13 = p0(13); STATIC = wt(13, 2); TINGLE = kw(13); L14 = p0(14); MINUTE = kw(14)
L15 = p0(15); NOWHERE = kw(15); L16 = p0(16); AWAY = kw(16); L17 = p0(17); DOCTOR = kw(17)
VEND = P[-1]["t1"] + 0.38          # voice ends -> hard cut back to the opening shot
TAB = 2.0
PINCH = (600, 868)                 # where the top leg squashes the nerve (outside of the knee)


def bg_dark(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(W / 2, H * 0.52, 1300, [col("#1d1b2b"), col("#13121c"), col("#09080d")], [0, 0.55, 1])))
    c.drawCircle(820 + 30 * math.sin(t * 0.5), 700, 560, paint(shader=radial(820, 700, 560, [col("#8C7BFF", 0.10), col("#8C7BFF", 0)])))
    c.drawCircle(220, 1480 + 30 * math.sin(t * 0.4 + 1), 600, paint(shader=radial(220, 1480, 600, [col(NERVE, 0.06), col(NERVE, 0)])))


# ---------------- the crossed legs ----------------
def nerve_path():
    p = skia.Path(); p.moveTo(950, 1392)
    p.cubicTo(860, 1380, 760, 1352, 690, 1290)
    p.cubicTo(640, 1240, 632, 1120, 628, 1040)
    p.cubicTo(624, 960, 612, 905, 580, 892)
    p.cubicTo(450, 902, 250, 908, -80, 904)
    return p


NP = nerve_path()
NM = skia.PathMeasure(NP, False); NL = NM.getLength()


def _pin_u():
    best, bu = 1e9, 0
    for k in range(400):
        u = k / 399; pt = NM.getPosTan(u * NL)[0]
        d = (pt.x() - PINCH[0]) ** 2 + (pt.y() - PINCH[1]) ** 2
        if d < best: best, bu = d, u
    return bu


PIN_U = _pin_u()


def bottom_leg(c, t, numb):
    """bare leg (shorts), thigh coming in from the left, knee bent, shin down to the foot"""
    top = mixhex("#F6CDAE", "#C7D5EE", numb); mid = mixhex(SKIN, NUMB, numb); bot = mixhex(SKIN_D, "#7E93BC", numb)
    h18.foot(c, t, 745, 1385, 0.92, numb, 1.0, rot=0)
    thigh = skia.Path(); thigh.moveTo(-160, 878); thigh.lineTo(590, 880)
    shin = skia.Path(); shin.moveTo(600, 885); shin.cubicTo(640, 960, 650, 1060, 652, 1160)
    c.drawPath(thigh, paint("#000000", 0.35, stroke=190, blur=20))
    pe = paint(shader=linear((0, 790), (0, 970), [col(top), col(mid), col(bot)], [0, 0.5, 1]), stroke=176)
    pe.setStrokeCap(skia.Paint.kRound_Cap); c.drawPath(thigh, pe)
    ps = paint(shader=linear((580, 0), (725, 0), [col(top), col(mid), col(bot)], [0, 0.45, 1]), stroke=138)
    ps.setStrokeCap(skia.Paint.kRound_Cap); c.drawPath(shin, ps)
    c.drawCircle(598, 905, 70, paint(shader=radial(585, 880, 90, [col("#ffffff", 0.22), col("#ffffff", 0)])))   # kneecap shine
    c.drawLine(-160, 812, 560, 814, paint("#ffffff", 0.16, stroke=26, blur=8))
    # grey shorts on the left
    c.drawRoundRect(skia.Rect.MakeLTRB(-200, 780, 170, 978), 40, 40, paint(shader=linear((0, 780), (0, 978), [col("#585e6e"), col("#363a46")])))
    c.drawLine(170, 790, 170, 970, paint("#2a2d36", 1, stroke=6))


def top_leg(c, t, off=(0, 0), press=0.0, a=1.0):
    """the crossed leg in jeans, thigh resting on the bottom knee, shin dangling, sneaker"""
    if a <= 0: return
    c.save(); c.translate(off[0], off[1] + 14 * press + 4 * math.sin(t * 2.3))
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    th = skia.Path(); th.moveTo(-180, 690); th.lineTo(700, 785)
    sh = skia.Path(); sh.moveTo(700, 785); sh.cubicTo(760, 880, 820, 990, 858, 1105)
    sw = 4 * math.sin(t * 2.3)                     # dangling foot swings
    c.drawPath(th, paint("#000000", 0.45, stroke=200, blur=22))
    pt = paint(shader=linear((0, 640), (0, 860), [col("#5b7fc4"), col(JEAN), col(JEAN_D)], [0, 0.5, 1]), stroke=188)
    pt.setStrokeCap(skia.Paint.kRound_Cap); c.drawPath(th, pt)
    c.save(); c.translate(700, 785); c.rotate(sw); c.translate(-700, -785)
    c.drawPath(sh, paint("#000000", 0.4, stroke=160, blur=18))
    ps = paint(shader=linear((680, 0), (900, 0), [col("#5b7fc4"), col(JEAN), col(JEAN_D)], [0, 0.5, 1]), stroke=148)
    ps.setStrokeCap(skia.Paint.kRound_Cap); c.drawPath(sh, ps)
    # seams + sneaker
    c.drawPath(th, paint("#9fb6e6", 0.25, stroke=3))
    shoe = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(790, 1110, 1000, 1205), 46, 46)
    c.save(); c.translate(870, 1150); c.rotate(14); c.translate(-870, -1150)
    c.drawRRect(shoe, paint(shader=linear((0, 1110), (0, 1205), [col("#ffffff"), col("#dfe3ea"), col("#aeb6c4")], [0, 0.6, 1])))
    c.drawRect(skia.Rect.MakeLTRB(790, 1180, 1000, 1205), paint(RED_M, 0.9))
    c.drawRect(skia.Rect.MakeLTRB(775, 1090, 905, 1135), paint(JEAN_D))     # jeans hem
    c.restore()
    c.restore()
    # crease where the thigh sits on the knee
    c.drawLine(470, 860, 690, 880, paint("#0d1630", 0.35 * press, stroke=10, blur=6))
    if a < 1: c.restore()
    c.restore()


def nerve(c, t, press, mode, numb=0.0, a=1.0):
    """glowing nerve drawn x-ray style over the leg. mode: 'tingle' (chaotic sparks), 'flow' (steady messages to the brain)"""
    if a <= 0: return
    blocked = clamp(press * 1.3)
    c.drawPath(NP, paint("#000000", 0.45 * a, stroke=26, blur=8))
    c.drawPath(NP, paint(NERVE, 0.35 * a, stroke=22, blur=8))
    base = mixhex(NERVE, "#8a8f98", numb)
    c.drawPath(NP, paint(base, 0.95 * a, stroke=9))
    # pulses
    n = 9 if mode == "flow" else 16
    for k in range(n):
        if mode == "flow":
            u = ((t * 0.32) + k / n) % 1.0
            al = a * (1 - numb * 0.9)
            if blocked > 0.5 and u > PIN_U: al *= clamp(1 - (u - PIN_U) / 0.04)
        else:
            r = random.Random(k); u = (r.random() + t * r.uniform(0.2, 0.6)) % 1.0
            al = a * (0.4 + 0.6 * abs(math.sin(t * r.uniform(9, 17) + k)))
            if u > PIN_U + 0.02: al *= 0.25
        if al <= 0.02: continue
        pt = NM.getPosTan(u * NL)[0]
        sz = 11 if mode == "flow" else 8 + 6 * abs(math.sin(t * 13 + k))
        cc = NERVE if mode == "flow" else SPARK
        c.drawCircle(pt.x(), pt.y(), sz * 2.4, paint(cc, 0.3 * al, blur=10))
        c.drawCircle(pt.x(), pt.y(), sz, paint("#ffffff" if mode != "flow" else cc, al))
    # red glow at the pinch
    if press > 0.02:
        pr = 1 + 0.08 * math.sin(t * 8)
        c.drawCircle(PINCH[0], PINCH[1], 95 * pr, paint(RED_M, 0.45 * press * a, blur=30))
        c.drawCircle(PINCH[0], PINCH[1], 40 * pr, paint("#ff6b5e", 0.8 * press * a, blur=10))
        seg = skia.Path(); NM.getSegment((PIN_U - 0.06) * NL, (PIN_U + 0.06) * NL, seg, True)
        c.drawPath(seg, paint("#ff4a3d", press * a, stroke=11))


def leg_shot(c, t, zoom=1.0, focus=None, press=1.0, lift=0.0, mode="tingle", sparks=0.0, numb=0.0, nerve_a=1.0, push=0.0):
    bg_dark(c, max(t, 0))
    z = (1.0 + push) * zoom
    fx, fy = focus or (640, 1040)
    c.save(); c.translate(fx, fy); c.scale(z, z); c.translate(-fx, -fy)
    bottom_leg(c, t, numb)
    if sparks > 0:                                 # pins and needles crackling over the foot
        c.save(); c.translate(745, 1385); c.scale(0.92, 0.92)
        c.clipPath(h18.FOOT, doAntiAlias=True)
        for k in range(44):
            rr = random.Random(k)
            px = rr.uniform(-220, 290); py = rr.uniform(-380, 125)
            if not h18.FOOT.contains(px, py): continue
            fl = 0.5 + 0.5 * math.sin(t * rr.uniform(14, 22) + rr.uniform(0, 6.28))
            sz = rr.uniform(10, 18) * (0.6 + 0.6 * fl); al = sparks * (0.35 + 0.65 * fl)
            c.drawLine(px - sz, py, px + sz, py, paint(SPARK, al, stroke=4)); c.drawLine(px, py - sz, px, py + sz, paint(SPARK, al, stroke=4))
            c.drawCircle(px, py, sz * 0.9, paint(SPARK, 0.25 * al, blur=6))
        c.restore()
    top_leg(c, t, (lerp(0, -1000, lift), lerp(0, -140, lift)), press, 1.0 - 0.3 * lift)
    nerve(c, t, press * (1 - lift), mode, numb, nerve_a)
    c.restore()


def hook_state(t):
    """frame-0 look: crossed legs, nerve red at the pinch, foot crackling, nerve blinking on 'rebooting'"""
    blink = 1.0
    if REBOOT - 0.05 < t < REBOOT + 0.55:
        d = t - REBOOT
        blink = 0.25 if (int(d * 14) % 2 == 0) else 1.0
    return dict(press=1.0, mode="tingle", sparks=1.0, nerve_a=blink, push=0.012 * t)


def hook_shot(c, t):
    s = hook_state(t)
    leg_shot(c, t, **s)


# ---------------- docu accents (as d09/d10) ----------------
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


# ---------------- 2a: it's not your foot sleeping ----------------
def scene_myth(c, t):
    hook_shot(c, t)
    a = clamp(prog(t, L1 - 0.2, 0.3)) * (1 - prog(t, L2 - 0.15, 0.25))
    if a <= 0: return
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#07060b", 0.86 * a))
    s = eback(prog(t, L1 - 0.2, 0.35)) * (1 + 0.04 * prog(t, FOOTW, 1.5))
    c.saveLayerAlpha(None, int(255 * a))
    h18.foot(c, t, 500, 1110 + 10 * math.sin(t * 3), 1.25 * s, 0.0, 1.0, sleepy=1.0, rot=3 * math.sin(t * 2), fade=True)
    h18.zzz(c, t, 700, 760, 1.0)
    c.restore()
    marker_x(c, 530, 1020, 300, prog(t, FOOTW + 0.05, 0.35))
    stamp(c, "NOPE", 560, 1420, prog(t, FOOTW + 0.4, 0.25))


# ---------------- 2b-7: the nerve, the squeeze ----------------
def leg_story(t):
    lift = eio(prog(t, L3 - 0.1, 0.6)) * (1 - eio(prog(t, L5 - 0.15, 0.5)))
    press = 1.0
    if t > SIT - 0.1: press = 1.0 + 0.25 * math.sin(math.pi * prog(t, SIT - 0.1, 0.4))
    mode = "tingle" if t < L3 - 0.1 else "flow"
    numb = eout(prog(t, SQUEEZE + 0.2, 0.8)) * 0.8
    push = 0.012 * L2 + 0.014 * (t - L2)
    return dict(press=press, lift=lift, mode=mode, sparks=0.0, numb=numb, push=push, focus=(620, 1020))


def scene_leg(c, t):
    s = leg_story(t)
    leg_shot(c, t, **s)
    # callouts
    callout(c, PINCH[0] - 10, PINCH[1] + 20, 545, 1170, "SQUASHED NERVE", window(t, SQUASHED - 0.2, L3 - 0.1, 0.5, 0.2) * min(1, prog(t, SQUASHED - 0.2, 0.5) * 3), right=True)
    if t > MESSAGES - 0.3:
        ma = window(t, MESSAGES - 0.2, L5 - 0.2, 0.5, 0.2) * min(1, prog(t, MESSAGES - 0.2, 0.5) * 3)
        callout(c, 760, 1352, 830, 1520, "MESSAGES", ma, right=True)
    if t > BRAIN - 0.3:
        ba = window(t, BRAIN - 0.2, L5 - 0.2, 0.4, 0.2)
        if ba > 0:                                   # arrow + brain badge at the left edge
            bx, by = 170, 640
            c.drawCircle(bx, by, 110, paint("#000000", 0.4 * ba, blur=14))
            c.save(); c.translate(bx, by); s_ = eback(prog(t, BRAIN - 0.2, 0.35)); c.scale(s_, s_); c.translate(-bx, -by)
            h18.brain(c, bx, by, ba, glow=0.5 + 0.5 * math.sin(t * 6))
            c.restore()
            ap = skia.Path(); ap.moveTo(120, 880); ap.cubicTo(100, 800, 120, 760, 150, 735)
            c.drawPath(ap, paint(NERVE, ba, stroke=8))
            c.drawPath(ap, paint(NERVE, 0.4 * ba, stroke=18, blur=8))
    if t > SQUEEZE - 0.1:
        ra = prog(t, SQUEEZE - 0.05, 0.4) * (1 - prog(t, L8 - 0.4, 0.2))
        if ra > 0:
            r = lerp(60, 150, eout(prog(t, SQUEEZE - 0.05, 0.5)))
            c.drawCircle(PINCH[0], PINCH[1], r, paint(RED_M, ra * (1 - 0.6 * prog(t, SQUEEZE + 0.2, 0.6)), stroke=8))
        stamp(c, "SQUEEZED", 560, 1300, prog(t, SQUEEZE + 0.05, 0.25) * (1 - prog(t, L8 - 0.35, 0.2)), rot=-6, size=90)


# ---------------- 8-12: inside the nerve ----------------
TCY, TR = 1050, 250                 # nerve tube centre y, radius
FIB = [-0.55, -0.32, -0.1, 0.12, 0.34, 0.56, 0.76]
CELLS = [(random.Random(70 + k).random(), random.Random(170 + k).uniform(-1, 1)) for k in range(26)]
SPK = [(random.Random(300 + k).random(), random.Random(400 + k).randrange(len(FIB)), random.Random(500 + k).uniform(8, 22)) for k in range(60)]


def press_inside(t):
    p = eio(prog(t, L8 - 0.2, 0.8))
    p *= 1 - eback(prog(t, MOVE - 0.15, 0.5), 2.0) if t > MOVE - 0.15 else 1
    return clamp(p, -0.15, 1.0)


def rad(x, press):
    return TR * (1 - 0.5 * press * math.exp(-((x - 540) / 170) ** 2))


def fy(x, f, press):
    return TCY + rad(x, press) * f


def macro(c, t, a=1.0):
    bg_dark(c, t)
    press = press_inside(t)
    quiet = eout(prog(t, QUIET - 0.2, 0.5)) * (1 - prog(t, MOVE, 0.3))
    fire = eout(prog(t, FIRES - 0.1, 0.25)) * (1 - prog(t, L13 - 0.4, 0.4))
    rush = eout(prog(t, RUSH - 0.2, 0.4))
    zz = 1.0 + 0.025 * prog(t, L8, 8)
    c.save(); c.translate(540, TCY); c.scale(zz, zz); c.translate(-540, -TCY)
    # tube body
    top = skia.Path(); xs = [x for x in range(-60, 1150, 20)]
    for i, x in enumerate(xs): (top.moveTo if i == 0 else top.lineTo)(x, TCY - rad(x, press))
    for x in reversed(xs): top.lineTo(x, TCY + rad(x, press))
    top.close()
    c.drawPath(top, paint("#000000", 0.5, blur=30))
    c.drawPath(top, paint(shader=linear((0, TCY - TR), (0, TCY + TR), [col("#f7e7c4"), col("#e8c98f"), col("#b98d52")], [0, 0.45, 1])))
    c.save(); c.clipPath(top, True)
    c.drawRect(skia.Rect.MakeLTRB(-60, TCY - TR, 1150, TCY + TR), paint(shader=linear((0, TCY - TR), (0, TCY + TR), [col("#ffffff", 0.25), col("#000000", 0), col("#3a2408", 0.35)], [0, 0.4, 1])))
    # blood vessel along the top inside the nerve
    vf = -0.8
    vp = skia.Path()
    for i, x in enumerate(xs): (vp.moveTo if i == 0 else vp.lineTo)(x, fy(x, vf, press))
    vw = lambda x: 30 * rad(x, press) / TR
    c.drawPath(vp, paint("#7a1020", 1, stroke=56))
    c.drawPath(vp, paint(BLOOD, 0.85, stroke=44))
    c.drawPath(vp, paint("#ffffff", 0.18, stroke=8, blur=3))
    # red cells: flow left, slowed by the pinch, starve past it; rush back after you move
    spd = lerp(0.12, 0.02, clamp(press)) + 0.35 * rush
    for k, (ph, j) in enumerate(CELLS):
        u = (ph - t * spd) % 1.0
        x = lerp(1150, -60, u)
        al = 1.0
        if press > 0.3 and x < 540: al *= clamp(1 - press * 1.1)
        if al <= 0.02: continue
        y = fy(x, vf + 0.04 * j, press)
        sc = rad(x, press) / TR
        c.drawOval(skia.Rect.MakeLTRB(x - 20 * sc, y - 11 * sc, x + 20 * sc, y + 11 * sc), paint("#ffd0d4", al))
        c.drawOval(skia.Rect.MakeLTRB(x - 12 * sc, y - 5 * sc, x + 12 * sc, y + 5 * sc), paint("#c51f35", al))
    # fibres
    for fi, f in enumerate(FIB):
        fp = skia.Path()
        for i, x in enumerate(xs): (fp.moveTo if i == 0 else fp.lineTo)(x, fy(x, f, press))
        base = mixhex(NERVE, "#8f8a80", quiet)
        c.drawPath(fp, paint("#5b3d12", 0.5, stroke=26, blur=4))
        c.drawPath(fp, paint(base, 1, stroke=18))
        c.drawPath(fp, paint("#ffffff", 0.3, stroke=4))
        if fire > 0:
            c.drawPath(fp, paint(SPARK, 0.55 * fire * (0.6 + 0.4 * math.sin(t * 20 + fi)), stroke=30, blur=10))
    # messages (pulses) moving left = toward the brain; blocked at the pinch; quiet
    for fi, f in enumerate(FIB):
        for k in range(3):
            u = ((t * 0.45 + k / 3 + fi * 0.13) % 1.0)
            x = lerp(1150, -60, u)
            al = (1 - quiet) * (1 - fire)
            if press > 0.4 and x < 560: al *= clamp((x - 470) / 90)
            if al <= 0.02: continue
            y = fy(x, f, press)
            c.drawCircle(x, y, 26, paint(NERVE, 0.35 * al, blur=10)); c.drawCircle(x, y, 11, paint("#fffbe6", al))
    # firing all at once: messy sparks everywhere along the fibres
    if fire > 0:
        for (ph, fi, sz) in SPK:
            r = random.Random(int(t * 15) * 7 + int(ph * 1000))
            x = r.uniform(-20, 1100); y = fy(x, FIB[fi], press)
            s2 = sz * (0.6 + r.random())
            c.drawLine(x - s2, y, x + s2, y, paint("#ffffff", fire, stroke=5)); c.drawLine(x, y - s2, x, y + s2, paint("#ffffff", fire, stroke=5))
            c.drawCircle(x, y, s2 * 1.3, paint(SPARK, 0.4 * fire, blur=8))
    c.restore()
    c.drawPath(top, paint("#fff3d6", 0.5, stroke=4))
    c.restore()
    # the crossed thigh pressing down from above (jeans), lifts away on "move"
    lift = eio(prog(t, MOVE - 0.15, 0.6))
    if press > -0.1 and lift < 1:
        yb = TCY - rad(540, max(press, 0)) * zz - 4 - 900 * lift
        mp = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(180, yb - 460, 900, yb), 150, 150)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(180, yb - 440, 900, yb + 26), 150, 150), paint("#000000", 0.5, blur=24))
        c.saveLayer(None)
        c.drawRRect(mp, paint(shader=linear((180, 0), (900, 0), [col(JEAN_D), col("#5b7fc4"), col(JEAN), col(JEAN_D)], [0, 0.3, 0.6, 1])))
        for k in range(12):                       # denim twill lines
            yy = yb - 30 - k * 36
            c.drawLine(200, yy, 880, yy - 50, paint("#9fb6e6", 0.10, stroke=4))
        c.drawRRect(mp, paint("#1b2b55", 0.8, stroke=4))
        m = skia.Paint(); m.setBlendMode(skia.BlendMode.kDstIn)
        m.setShader(linear((0, yb - 460), (0, yb - 200), [col("#000000", 0), col("#000000", 1)]))
        c.drawRect(skia.Rect.MakeLTRB(150, yb - 480, 930, yb + 40), m)
        c.restore()
        f = skia.Font(TF_BLACK, 40); s_ = "YOUR OTHER LEG"
        c.drawString(s_, 540 - f.measureText(s_) / 2, yb - 60, f, paint("#ffffff", 0.75 * (1 - lift)))
    # flash on "all at once"
    fl = math.exp(-max(0, t - ALL) * 6) if t > ALL else 0
    if fl > 0.02: c.drawRect(skia.Rect.MakeWH(W, H), paint("#fff6c8", 0.35 * fl))
    # labels
    callout(c, 860, fy(860, -0.8, press), 1000, 600, "BLOOD", window(t, BLOODW - 0.1, L9 + 0.1, 0.5, 0.2) * min(1, prog(t, BLOODW - 0.1, 0.5) * 3), col_=BLOOD)
    qa = window(t, QUIET - 0.1, MOVE - 0.1, 0.4, 0.2)
    if qa > 0:
        callout(c, 300, fy(300, 0.1, press), 1000, 600, "SIGNALS: OFF", min(1, prog(t, QUIET - 0.1, 0.5) * 3) * qa, col_="#c8c8c8")
    callout(c, 860, fy(860, -0.8, press), 1000, 600, "BLOOD RUSHES BACK", window(t, RUSH - 0.1, FIRES - 0.1, 0.5, 0.15) * min(1, prog(t, RUSH - 0.1, 0.5) * 3), col_=BLOOD)
    stamp(c, "ALL AT ONCE", 540, 1420, prog(t, ALL + 0.02, 0.25) * (1 - prog(t, L13 - 0.4, 0.2)), rot=-5, size=84)


def scene_zoom(c, t):
    u = eio(prog(t, L8 - 0.25, 1.0))
    s = leg_story(t)
    s["zoom"] = lerp(1.0, 7.5, u); s["focus"] = PINCH
    leg_shot(c, t, **s)
    if u > 0.5:
        q = prog(u, 0.5, 0.5)
        c.saveLayerAlpha(None, int(255 * q)); macro(c, t); c.restore()


# ---------------- 13-14: the tingle, fades in a minute or two ----------------
def scene_tingle(c, t):
    bg_dark(c, t)
    tin = eout(prog(t, L13 - 0.2, 0.5))
    fade = eio(prog(t, MINUTE, 1.3))
    sp = (1 - 0.85 * fade)
    numb = 0.3 * (1 - fade)
    jit = sp * 5 * math.sin(t * 60)
    s = lerp(1.7, 1.42, tin)
    h18.foot(c, t, 510 + jit, 1150, s, numb, 1.0, rot=2 * math.sin(t * 2), sparks=sp, fade=True)
    # static: jagged electric squiggles around the foot
    for k in range(7):
        r = random.Random(int(t * 12) * 13 + k)
        if r.random() > 0.75 * sp + 0.1: continue
        x0 = r.uniform(240, 860); y0 = r.uniform(700, 1330); pth = skia.Path(); pth.moveTo(x0, y0)
        for j in range(6):
            x0 += r.uniform(14, 30) * (1 if k % 2 else -1); y0 += r.uniform(-28, 28); pth.lineTo(x0, y0)
        c.drawPath(pth, paint(SPARK, 0.9 * sp, stroke=5)); c.drawPath(pth, paint(SPARK, 0.35 * sp, stroke=14, blur=8))
    callout(c, 560, 1000, 1000, 600, "THE TINGLE", prog(t, TINGLE - 0.05, 0.5) * (1 - prog(t, L15 - 0.45, 0.2)), col_=HI)
    # timer ring for "a minute or two"
    ta = eback(prog(t, MINUTE - 0.25, 0.35)) * (1 - prog(t, L15 - 0.45, 0.2))
    if ta > 0:
        x, y = 800, 1390
        c.save(); c.translate(x, y); c.scale(ta, ta)
        c.drawCircle(0, 0, 112, paint("#000000", 0.4, blur=12)); c.drawCircle(0, 0, 104, paint("#1d1b2b"))
        c.drawCircle(0, 0, 92, paint("#ffffff", 0.15, stroke=14))
        u = eio(prog(t, MINUTE, 1.3))
        c.drawArc(skia.Rect.MakeLTRB(-92, -92, 92, 92), -90, 360 * u, False, paint(GREEN, 1, stroke=14))
        secs = int(120 * u); s_ = f"{secs // 60}:{secs % 60:02d}"
        f = skia.Font(TF_MONO, 50); c.drawString(s_, -f.measureText(s_) / 2, 17, f, paint("#ffffff"))
        c.restore()


# ---------------- 15-17: when to see a doctor ----------------
def scene_warn(c, t):
    bg_dark(c, t)
    c.drawRect(skia.Rect.MakeWH(W, H), paint(RED_M, 0.05 * (0.5 + 0.5 * math.sin(t * 4))))
    zz = 1 + 0.02 * prog(t, L15, 4)
    c.save(); c.translate(540, 950); c.scale(zz, zz); c.translate(-540, -950)
    for x, y, kind, tin, tq in ((300, 880, "bolt", NOWHERE, L15 - 0.2), (780, 975, "loop", AWAY, AWAY - 0.35)):
        q = eback(prog(t, tq, 0.35))
        hl = eout(prog(t, tin, 0.3)) * (1 - 0.5 * prog(t, DOCTOR, 0.3))
        h18.warn_card(c, t, x, y, kind, clamp(q, 0, 1.2) * 1.36, hl)
    c.restore()
    stamp(c, "SEE A DOCTOR", 545, 1345, prog(t, DOCTOR - 0.05, 0.25), rot=-5, size=84)
    a = window(t, L15 - 0.1, VEND, 0.3, 0.05)
    if a > 0:
        f = skia.Font(TF_BOLD, 34); s = "Educational only, not medical advice."
        c.drawString(s, 540 - f.measureText(s) / 2, 1450, f, paint("#ffffff", 0.8 * a))


def xfade(c, t, t0, d, new, old):
    q = 1 - prog(t, t0, d)
    new(c, t)
    if q > 0:
        c.saveLayerAlpha(None, int(255 * q)); old(c, t); c.restore()


def draw_world(c, t):
    if t < L1 - 0.2: hook_shot(c, t); return
    if t < L2 - 0.15: scene_myth(c, t); return
    if t < L8 - 0.25: scene_leg(c, t); return
    if t < L8 + 0.75: scene_zoom(c, t); return
    if t < L13 - 0.25: macro(c, t); return
    if t < L15 - 0.3: xfade(c, t, L13 - 0.25, 0.2, scene_tingle, macro); return
    if t < VEND: xfade(c, t, L15 - 0.3, 0.2, scene_warn, scene_tingle); return
    hook_shot(c, t - DUR)                  # hard cut back to the opening shot (ends exactly where frame 0 starts)


KWCOL = {"nerve": NERVE, "foot": RED_M, "messages": NERVE, "brain": PINK, "squeeze": RED_M, "blood": BLOOD, "quiet": "#b8b8c0",
         "move": GREEN, "all": SPARK, "tingle": SPARK, "minute": GREEN, "nowhere": RED_M, "go": RED_M, "away": RED_M, "doctor": RED_M}
CAPS = Captions(P, KWCOL, {"squeeze", "fires"}, DUR)


def caption_strike(c, t):
    """red marker strike through the word 'foot' in the line-2 caption (the twist)"""
    if not (FOOTW < t < L2 + 0.05): return
    for o in CAPS.layouts[1]["words"]:
        if o["w"]["w"].lower().startswith("foot"):
            a = 1 - prog(t, L2 - 0.12, 0.16)
            marker_line(c, o["x"] - 10, o["y"] - 22, o["x"] + o["ww"] + 10, o["y"] - 30, eout(prog(t, FOOTW + 0.2, 0.25)), 12, 2, 0.95 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((SQUEEZE, 11), (FIRES, 9), (ALL, 12)):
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
    ev = [("hit", 0.0), ("whoosh", 0.05), ("tick", REBOOT), ("tick", REBOOT + 0.2),
          ("whoosh", L1 - 0.2), ("pop", FOOTW), ("paper", FOOTW + 0.2), ("hit", FOOTW + 0.4),
          ("whoosh", L2 - 0.15), ("pop", SQUASHED), ("whoosh", L3 - 0.1), ("pop", MESSAGES), ("pop", BRAIN),
          ("whoosh", L5 - 0.15), ("pop", SIT), ("hit", SQUEEZE), ("whoosh", L8 - 0.25), ("pop", BLOODW), ("tick", QUIET),
          ("whoosh", MOVE - 0.15), ("pop", RUSH), ("riser", FIRES - 1.3), ("hit", FIRES), ("ding", ALL),
          ("whoosh", L13 - 0.25), ("pop", TINGLE), ("ding", MINUTE + 1.3), ("whoosh", L15 - 0.3), ("pop", NOWHERE),
          ("pop", AWAY), ("hit", DOCTOR), ("whoosh", VEND - 0.05)]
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
