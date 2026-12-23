"""D28 — Why ice cream hurts your teeth. STYLE BIBLE build (same kit as D22-D27). HEALTH row: educational only.
Hook = 3 shots by 3.0 s: a strawberry scoop on a waffle cone presses onto a glossy molar in the gum, frost puffs (0-1.0 s)
-> the molar splits open: cut-away with glowing tunnels from the enamel to the pulp + nerve (1.0-2.2 s) -> macro: a block
of dentin with open holes, cold specks dive in ("ice cream finds them", 2.2-3.2 s). Twist: red strike on "ice cream" + X on
the scoop as it lifts away; a worn patch opens in the enamel. Inside: enamel / dentin labels, the macro tunnels, pulses run
down to the nerve, the gum slides down to bare the root, open holes vs enamel cap, cold slides down and ZAPS the nerve,
toothpaste plugs pop in and the cold bounces off. The ONE white UI scene: "a dentist can help" card. Ending: HARD vs SOFT
toothbrush swing in -> fake Instagram comment sheet (bible ending, no loop). Mascot "Bolt" (small, right corner) from ~5.3 s.
Captions = BibleCaptions. Voice: free Chatterbox "Liam" (owner 2026-12-20). Disclaimer pill from the twist on + on the card.
Sources (checked 2026-12-24): ADA MouthHealthy "Sensitive Teeth"; Cleveland Clinic "Sensitive Teeth".
"""
import math, sys, os, json, subprocess, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#EF4444"; GREEN = "#22C55E"; PINK = "#FF4FA3"; BLUE = "#3B9BFF"; CYAN = "#38BDF8"; ORANGE = "#FB923C"; YEL = "#FACC15"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: see shot.py (same cut times)
B0 = 1.0; C0 = p0(1) - 0.08; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = p0(5) - 0.06
H0 = p0(6) - 0.08; I0 = p0(8) - 0.08; J0 = p0(9) - 0.06; K0 = p0(10) - 0.08; L0 = p0(12) - 0.08; M0 = p0(13) - 0.06
N0 = p0(14) - 0.08
TUNW = kw(0); FINDW = kw(1); ICEW = kw(2); ENAW = kw(3); DENW = kw(4); TUBEW = kw(5); NERVEW = kw(7); GUMW = kw(8)
OPENW = kw(9); ZAPW = kw(11); BLOCKW = kw(12); HELPW = kw(13); HARDW = wt(14, 0); SOFTW = wt(14, 3); USEW = kw(15)
CTA0 = p1(16) + 0.15
CUTS = (0.0, B0, C0, D0, E0, F0, G0, H0, I0, J0, K0, L0, M0, N0)

# ---------------- Blender frames ----------------
SHOT = f"{D}/shot"
TRACK = {int(k): v for k, v in json.load(open(f"{SHOT}/track.json")).items()}
_CACHE = {}


def _avail():
    return sorted(int(f[:4]) for f in os.listdir(SHOT) if f[:4].isdigit() and f.endswith(".png"))
_AVAIL = _avail()


def shot_img(t):
    i = int(round(t * FPS))
    if not _AVAIL: return None
    seg0 = max([c for c in CUTS if c <= t + 1e-6], default=0.0); seg1 = min([c for c in CUTS if c > t + 1e-6], default=DUR + 1)
    k = bisect.bisect_left(_AVAIL, i)
    cands = [_AVAIL[j] for j in range(max(0, k - 4), min(len(_AVAIL), k + 4)) if seg0 - 0.02 <= _AVAIL[j] / FPS < seg1]
    if not cands: cands = [_AVAIL[j] for j in (k - 1, k) if 0 <= j < len(_AVAIL)]
    i = min(cands, key=lambda a: abs(a - i))
    if i not in _CACHE:
        if len(_CACHE) > 4: _CACHE.pop(next(iter(_CACHE)))
        _CACHE[i] = skia.Image.open(f"{SHOT}/{i:04d}.png")
    return _CACHE[i]


def zoom(t):
    """2D push-in on top of the Blender move: (scale, centre x, centre y)"""
    if t < B0: return 1.0 + 0.05 * eio(prog(t, 0, B0)), 560, 900
    if C0 <= t < D0: return 1.0 + 0.04 * eio(prog(t, C0, D0 - C0)), 540, 900
    if K0 <= t < L0: return 1.0 + 0.1 * eio(prog(t, K0, L0 - K0)), 540, 1150
    if H0 <= t < I0: return 1.0 + 0.14 * eio(prog(t, H0, I0 - H0)), 540, 820
    if F0 <= t < G0: return 1.0 + 0.07 * eio(prog(t, F0, G0 - F0)), 540, 900
    if t >= N0: return 1.0 + 0.03 * eio(prog(t, N0, DUR - N0)), 540, 900
    return 1.0, 540, 960


SHIFT = {0: 130.0, 1: 40.0, 2: 200.0, 3: 170.0, 4: 120.0, 5: 40.0, 6: 230.0, 7: 40.0, 8: 160.0, 9: 120.0, 10: 40.0, 11: 180.0, 12: 180.0, 13: 120.0}


def seg(t):
    return max(k for k, c in enumerate(CUTS) if c <= t + 1e-6)


def shift(t):
    s_ = seg(t); base = SHIFT.get(s_, 0.0)
    if s_ == 13: return base - 330 * eio(prog(t, CTA0 - 0.05, 0.45))
    return base


def tr(name, t):
    i = max(0, min(max(TRACK), int(round(t * FPS))))
    x, y = TRACK[i][name][0], TRACK[i][name][1]; s_, cx, cy = zoom(t)
    return cx + (x - cx) * s_, cy + (y - cy) * s_ + shift(t)


def draw_shot(c, t):
    img = shot_img(t)
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#06101F"))
    if img is None: return
    s_, cx, cy = zoom(t)
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeXYWH(cx - cx * s_, cy - cy * s_ + shift(t), W * s_, H * s_),
                    skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint())
    sh = shift(t)
    if sh > 0:                                   # fill the strip the shift uncovers at the top with the backdrop colour
        c.drawRect(skia.Rect.MakeWH(W, sh + 2), paint("#06101F"))


def ka(t, t0, t1, fi=0.2, fo=0.15): return window(t, t0, t1, fi, fo)


def ring(c, x, y, t, t0, t1, colr="#FFFFFF", r=60):
    a = ka(t, t0, t1, 0.12, 0.12)
    if a <= 0: return
    x = max(80 + r, min(1000 - r, x))
    rr = r + 6 * math.sin(t * 8)
    c.drawCircle(x, y, rr, paint(colr, 0.9 * a, stroke=5))
    u = prog(t, t0, 0.5)
    if u < 1: c.drawCircle(x, y, rr + 60 * eout(u), paint(colr, 0.6 * (1 - u) * a, stroke=4))


def tag(c, txt, x, y, colr, a, size=64):
    """bold coloured tag (dark fill, coloured outline + glow)"""
    if a <= 0: return
    f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    x = max(70 + w / 2 + 28, min(950 - w / 2 - 28, x))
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


PUFF = [(0.0, 0.0, 1.0), (0.35, -0.5, 0.8), (0.6, 0.6, 0.9), (0.15, 0.9, 0.7), (0.8, -0.2, 1.1), (0.45, 0.3, 0.75), (1.0, -0.8, 0.85)]


def frost(c, t, t0, x, y, scale=1.0, dur=1.2):
    """cold frost puffs rolling off the contact point: soft blurred icy blobs growing, sinking and fading"""
    for k, (dl, sp, sz) in enumerate(PUFF):
        u = (t - t0 - dl * 0.25) / dur
        if not (0 < u < 1): continue
        d = 150 * scale * eout(u)
        cx = x + sp * 150 * scale * u; cy = y + 0.6 * d
        r = (20 + 70 * eout(u)) * sz * scale
        a = 0.5 * (1 - u) ** 1.4 * min(1.0, u * 8)
        c.drawCircle(cx, cy, r, paint("#DDEEFF", a, blur=r * 0.45))


def sparkle(c, x, y, r, a):
    if a <= 0: return
    for ang in (0, 90):
        c.save(); c.translate(x, y); c.rotate(ang + 45 * 0)
        p = skia.Path(); p.moveTo(0, -r); p.lineTo(r * 0.18, 0); p.lineTo(0, r); p.lineTo(-r * 0.18, 0); p.close()
        c.drawPath(p, paint("#E0F2FE", a)); c.restore()


def red_x(c, x, y, t, t0, r=110):
    for s in (-1, 1):
        u = eout(prog(t, t0 + (0.1 if s > 0 else 0.0), 0.18))
        if u > 0:
            c.drawLine(x - r, y - r * s, lerp(x - r, x + r, u), lerp(y - r * s, y + r * s, u), paint(RED_M, 0.95, stroke=16))


def bolt(c, x, y, a, s=1.0):
    """yellow lightning bolt (the ZAP)"""
    if a <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s)
    p = skia.Path(); p.moveTo(20, -120); p.lineTo(-50, 10); p.lineTo(0, 10); p.lineTo(-25, 120); p.lineTo(55, -20); p.lineTo(5, -20); p.lineTo(35, -120); p.close()
    c.drawPath(p, paint(YEL, 0.5 * a, blur=26)); c.drawPath(p, paint(YEL, a)); c.drawPath(p, paint("#FFFFFF", a, stroke=4))
    c.restore()


def mirror(c, t, t0, x, y):
    """a dentist's mouth mirror + probe sliding in from the right onto the plugged tunnels"""
    u = eout(prog(t, t0, 0.45))
    if u <= 0: return
    dx = 620 * (1 - u)
    c.save(); c.translate(dx, 0)
    hx, hy = x + 120, y + 60
    c.drawLine(hx + 40, hy + 30, hx + 560, hy + 330, paint("#000000", 0.35, stroke=26, blur=10))
    c.drawLine(hx + 40, hy + 30, hx + 560, hy + 330, paint(shader=linear((hx, hy), (hx, hy + 22), [col("#F1F5F9"), col("#94A3B8"), col("#475569")], [0, 0.5, 1]), stroke=20))
    c.drawCircle(hx, hy, 92, paint("#000000", 0.35, blur=14))
    c.drawCircle(hx, hy, 88, paint(shader=linear((hx - 80, hy - 80), (hx + 80, hy + 80), [col("#CBD5E1"), col("#64748B")], [0, 1])))
    c.drawCircle(hx, hy, 74, paint(shader=radial(hx - 20, hy - 25, 110, [col("#E0F2FE"), col("#7DD3FC"), col("#0C4A6E")], [0, 0.55, 1])))
    c.drawCircle(hx - 26, hy - 30, 18, paint("#FFFFFF", 0.7, blur=6))
    pr = skia.Path(); pr.moveTo(x + 330, y + 360); pr.lineTo(x + 70, y + 210); pr.quadTo(x + 30, y + 190, x + 40, y + 150)
    c.drawPath(pr, paint("#CBD5E1", 1.0, stroke=9)); c.drawLine(x + 330, y + 360, x + 640, y + 540, paint("#94A3B8", 1.0, stroke=18))
    c.restore()


def scene_3d(c, t):
    draw_shot(c, t)
    if t < B0:                                                                       # hook A: scoop on the molar, frost
        cx_, cy_ = tr("crown", t)
        frost(c, t, -0.3, cx_ + 40, cy_ - 30, 1.2); frost(c, t, 0.3, cx_ - 30, cy_ - 20, 1.0)
        for k in range(6):
            sparkle(c, cx_ - 160 + k * 70, cy_ - 60 + 40 * math.sin(k * 2.1), 18 + 6 * (k % 2), ka(t, 0.25 + 0.08 * k, B0, 0.1, 0.1) * (0.6 + 0.4 * math.sin(t * 9 + k)))
        return
    if t < C0: return                                                                # hook B: cut-away (no labels < 2.0 s)
    if t < D0:                                                                       # hook C: cold dives into open holes
        mx_, my_ = tr("mtop", t)
        sb_label(c, "open tunnels", mx_, my_, mx_ + 90, my_ + 300, ka(t, FINDW - 0.1, D0, 0.06, 0.05), size=50, pill=True)
        tag(c, "COLD", 300, 1420, CYAN, ka(t, C0 + 0.05, D0, 0.06, 0.05), size=64)
        return
    if t < E0:                                                                       # not the ice cream
        sx_, sy_ = tr("scoop", t)
        red_x(c, sx_, sy_, t, ICEW + 0.15)
        return
    if t < F0:                                                                       # enamel wearing thin
        wx_, wy_ = tr("worn", t)
        ring(c, wx_, wy_, t, ENAW + 0.1, F0, RED_M, 85)
        sb_label(c, "worn enamel", wx_ - 70, wy_ - 40, wx_ - 200, wy_ - 230, ka(t, ENAW + 0.2, F0, 0.08, 0.05), size=50, pill=True)
        tag(c, "WEARING THIN", 540, 1400, ORANGE, ka(t, ENAW + 0.3, F0, 0.08, 0.05), size=62)
        return
    if t < G0:                                                                       # hard shell / dentin
        ex_, ey_ = tr("enamel", t); dx_, dy_ = tr("dentin", t)
        sb_label(c, "enamel (hard shell)", ex_, ey_, ex_ - 170, ey_ + 20, ka(t, F0 + 0.2, G0, 0.15, 0.05), size=46, pill=True)
        sb_label(c, "dentin", dx_, dy_, dx_ - 90, dy_ + 300, ka(t, DENW - 0.1, G0, 0.15, 0.05), size=56, pill=True)
        return
    if t < H0:                                                                       # microscopic tubes
        mx_, my_ = tr("mchan", t)
        sb_label(c, "tube", mx_, my_, mx_ + 120, my_ - 130, ka(t, TUBEW - 0.2, H0, 0.15, 0.05), size=52, pill=True)
        tag(c, "MICROSCOPIC", 540, 1420, CYAN, ka(t, wt(5, 2) - 0.1, H0, 0.06, 0.05), size=64)
        return
    if t < I0:                                                                       # straight to the nerve
        nx_, ny_ = tr("nerve", t); px_, py_ = tr("pulp", t)
        sb_label(c, "nerve", nx_, ny_, nx_ + 140, ny_ + 160, ka(t, NERVEW - 0.1, I0, 0.15, 0.05), size=56, pill=True)
        ring(c, px_, py_, t, NERVEW + 0.1, I0, YEL, 75)
        return
    if t < J0:                                                                       # worn enamel / pulled-back gums
        gx_, gy_ = tr("gumline", t); wx_, wy_ = tr("worn", t)
        sb_label(c, "worn enamel", wx_, wy_, wx_ - 120, wy_ - 230, ka(t, I0 + 0.15, J0, 0.15, 0.05), size=46, pill=True)
        arrow(c, gx_ + 190, gy_ - 40, gx_ + 190, gy_ + 120, PINK, ka(t, I0 + 0.2, J0, 0.1, 0.05), w=9)
        sb_label(c, "gum pulls back", gx_ + 190, gy_ + 130, gx_ + 260, gy_ + 150, ka(t, I0 + 0.3, J0, 0.1, 0.05), size=50, pill=True)
        return
    if t < K0:                                                                       # tubes open
        mx_, my_ = tr("mtop", t); ex_, ey_ = tr("mcap", t)
        sb_label(c, "enamel", ex_, ey_, ex_ + 20, ey_ - 170, ka(t, J0 + 0.1, K0, 0.15, 0.05), size=46, pill=True)
        tag(c, "OPEN", mx_, my_ + 300, RED_M, ka(t, OPENW - 0.15, K0, 0.06, 0.05), size=72)
        return
    if t < L0:                                                                       # cold slides down, ZAP
        nx_, ny_ = tr("mnerve", t)
        tag(c, "COLD", 300, 1420, CYAN, ka(t, K0 + 0.25, ZAPW, 0.15, 0.1), size=64)
        za = ka(t, ZAPW - 0.02, L0, 0.06, 0.1)
        bolt(c, nx_ + 250, ny_ - 170, za, 1.5 + 0.15 * math.sin(t * 30)); bolt(c, nx_ - 280, ny_ - 140, za, 1.1)
        tag(c, "ZAP!", 700, 1420, YEL, za, size=84)
        return
    if t < M0:                                                                       # blocked
        mx_, my_ = tr("mplug", t)
        sb_label(c, "toothpaste plug", mx_, my_, mx_ - 60, my_ + 330, ka(t, BLOCKW + 0.1, M0, 0.15, 0.05), size=48, pill=True)
        tag(c, "BLOCKED", 540, 1420, GREEN, ka(t, BLOCKW + 0.15, M0, 0.06, 0.05), size=70)
        return
    if t < N0:                                                                       # a dentist can help (3D macro continues)
        mx_, my_ = tr("mplug", t)
        mirror(c, t, M0 - 0.05, mx_ - 40, my_ - 40)
        tag(c, "DENTIST CAN HELP", 540, 1420, PINK, ka(t, HELPW - 0.25, N0, 0.08, 0.05), size=62)
        return
    for txt, nm, tw, colr, dx in (("HARD", "hard", HARDW, BLUE, -40), ("SOFT", "soft", SOFTW, PINK, 40)):    # ending
        bx_, by_ = tr(nm, t)
        tag(c, txt, bx_ + dx, by_ - 260, colr, eout(prog(t, tw - 0.05, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25)), size=72)


def white_card(c, t):
    """the one white UI scene: a phone-style reminder card — sensitive teeth? a dentist can help."""
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0E0E10"))
    z = 0.97 + 0.03 * eout(prog(t, M0, 0.25)) + 0.04 * eio(prog(t, M0 + 0.25, N0 - M0 - 0.25))
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    y0 = 600
    card = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(70, y0, W - 70, y0 + 720), 34, 34)
    c.drawRRect(card, paint("#000000", 0.5, blur=30)); c.drawRRect(card, paint("#FAFAFA"))
    ft = skia.Font(TF_SEMI, 56); fs = skia.Font(TF_MED, 42); fb = skia.Font(TF_BOLD, 50)
    c.drawString("Teeth zing with cold?", 120, y0 + 100, ft, paint("#111111"))
    c.drawLine(120, y0 + 135, W - 120, y0 + 135, paint("#E2E2E2", 1, stroke=2))
    rows = (("Sensitivity toothpaste", "helps block the tunnels", GREEN, BLOCKW - 0.6), ("Dentist check-up", "can find the cause", PINK, HELPW - 0.15))
    for k, (a_, b_, colr, t0) in enumerate(rows):
        u = eout(prog(t, M0, 0.3)) if k == 0 else eout(prog(t, t0, 0.3))
        y = y0 + 260 + k * 200
        c.save(); c.translate(0, 30 * (1 - u))
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(110, y - 70, W - 110, y + 75), 22, 22)
        c.drawRRect(rr, paint("#F0F0F2" if k == 0 else "#FFF1F7", u))
        c.drawCircle(175, y, 34, paint(colr, u))
        c.drawLine(158, y + 1, 171, y + 15, paint("#FFFFFF", u, stroke=7)); c.drawLine(171, y + 15, 194, y - 14, paint("#FFFFFF", u, stroke=7))
        c.drawString(a_, 235, y - 6, fb, paint("#111111", u)); c.drawString(b_, 235, y + 46, fs, paint("#52525B", u))
        c.restore()
    hl = eout(prog(t, HELPW - 0.05, 0.25))
    if hl > 0:
        y = y0 + 260 + 1 * 200
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(104, y - 76, W - 104, y + 81), 26, 26), paint(PINK, hl, stroke=6))
    sb_pill(c, "Educational only, not medical advice.", 540, y0 + 660, 0.95, size=32)
    c.restore()


MASCOT = Mascot([(5.3, "present"), (DENW, "point"), (NERVEW, "wow"), (GUMW, "point"), (ZAPW, "shield"),
                 (BLOCKW + 0.2, "thumbs"), (HARDW + 0.2, "point"), (USEW, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)


def flash(c, t, t0, d=0.12, a=0.2):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", a * (1 - u)))


def caption_strike(c, t):
    """the twist: a red marker strike through the boxed "ice cream." while line 2a is on screen"""
    if not (ICEW + 0.25 < t < p0(3) - 0.03): return
    for L in CAPS.layouts:
        ws = [o for o in L["words"] if p0(2) - 1e-6 <= o["w"]["t0"] < p0(3) - 0.05 and o["w"]["kw"]]
        if len(ws) >= 1 and abs(ws[0]["w"]["t0"] - ICEW) < 1e-6:
            u = eout(prog(t, ICEW + 0.25, 0.25)); x0, x1 = ws[0]["x"] - 14, ws[-1]["x"] + ws[-1]["ww"] + 14; y = ws[0]["y"] - 26
            c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))
            return


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    scene_3d(c, t)
    for cu in CUTS[1:]: flash(c, t, cu)
    flash(c, t, ZAPW, 0.15, 0.3)
    vignette(c, False)
    ga = 0.97; gh = 560 if t < B0 else 700
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, gh), paint(shader=linear((0, 0), (0, gh), [col("#03070f", ga), col("#03070f", ga * 0.9), col("#03070f", 0)], [0, 0.62, 1])))
    if D0 <= t < CTA0 - 0.1:
        sb_pill(c, "Educational only, not medical advice.", 400, 1548, ka(t, D0, CTA0 - 0.1, 0.3, 0.2), size=32)
    if t >= CTA0:
        ig_comment_sheet(c, t, CTA0, "Hard brush or soft?", "Soft!", user="brushy.bea", y_top=1000)
        sb_pill(c, "Educational only, not medical advice.", 540, 960, ka(t, CTA0 + 0.3, DUR + 1, 0.3, 0.1), size=28)
    if t < CTA0 + 0.1:
        c.save(); c.translate(540 + 330, 1920); c.scale(0.6, 0.6); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("whoosh", 0.0), ("pop", 0.35), ("tick", 0.5), ("whoosh", B0), ("pop", B0 + 0.3), ("pop", B0 + 0.42),
          ("ding", TUNW), ("whoosh", C0), ("tick", FINDW), ("whoosh", D0), ("paper", ICEW + 0.25), ("hit", ICEW + 0.15),
          ("whoosh", E0), ("ding", ENAW + 0.2), ("pop", 5.3), ("whoosh", F0), ("ding", DENW), ("whoosh", G0), ("tick", TUBEW),
          ("whoosh", H0), ("ding", NERVEW), ("whoosh", I0), ("pop", GUMW), ("whoosh", J0), ("tick", OPENW), ("whoosh", K0),
          ("riser", ZAPW - 1.0), ("hit", ZAPW), ("whoosh", L0), ("pop", BLOCKW), ("pop", BLOCKW + 0.12), ("pop", BLOCKW + 0.24),
          ("whoosh", M0), ("ding", HELPW), ("whoosh", N0), ("pop", HARDW), ("pop", SOFTW), ("whoosh", CTA0), ("tick", CTA0 + 0.7),
          ("tick", CTA0 + 0.9), ("pop", CTA0 + 1.3), ("ding", CTA0 + 1.55)]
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
        tt = fi / FPS; near_cut = any(abs(tt - cu) < 1.5 / FPS for cu in CUTS + tuple(p['t0'] - 0.03 for p in P))
        pr.stdin.write(motion_blur_frame(frame, tt, n=1 if near_cut else int(os.environ.get("HIW_MB", "3"))).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.rename(tmp, out)
