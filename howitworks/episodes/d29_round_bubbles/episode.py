"""D29 — Why bubbles are always round. STYLE BIBLE build (same kit as D22-D28).
Hook = 3 shots by 2.1 s: a wobbling iridescent soap bubble just off a pink wand snaps round (0-0.95 s) -> the skin explodes
into layers: soap molecules / water / soap molecules (0.95-1.5 s, no labels) -> the bubble squeezes in with pink arrows on
"shrink" (1.5-2.1 s). Twist: the round wand up front, red X + red strike on "wand"; the wobble dies as the skin pulls tight.
Inside: the exploded skin labelled soap / water / soap, the layers close in (soap molecule label), a red balloon inflating
beside a bubble ("stretched balloon"), a lumpy blob pulls in to a smooth ball, glowing air specks inside, a rounded-cube
bubble melts into a perfect sphere, the air pushes back (cyan arrows), squeeze + bounce = BALANCED, a square wand with the
film bulging out, it pulls free and wobbles round. Ending: a rounded-cube "square bubble?" beside a round one -> fake
Instagram comment sheet (bible ending, no loop). Mascot "Bolt" (small, right corner) from ~5.3 s. Captions = BibleCaptions.
Voice: free Chatterbox "Liam" (owner 2026-12-20). Not a health row -> no disclaimer.
Sources (checked 2026-12-25): KiwiCo + Wonderopolis (water between two layers of soap molecules); Cornell SimScience
"Why are bubbles round?" (like the stretch of a balloon; smallest surface for the air inside; can't shrink too much because
that compresses the air); Wikipedia "Soap bubble" (sphere = least-area way to enclose a volume of air); T. Sobey "Why are
free floating bubbles round?" (air pushing out + film pulling in balance; square wands still give round bubbles).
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
SHRW = kw(1)
B0 = 0.95; C0 = SHRW - 0.12; D0 = p0(2) - 0.08; E0 = p0(3) - 0.06; F0 = p0(4) - 0.08; G0 = p0(5) - 0.06
H0 = p0(6) - 0.08; I0 = p0(7) - 0.06; J0 = p0(8) - 0.08; K0 = p0(9) - 0.06; L0 = p0(10) - 0.08; M0 = p0(11) - 0.06
N0 = p0(12) + 0.02; O0 = p0(13) - 0.06; Q0 = p0(14) - 0.08; CTA0 = p0(15) - 0.05
WANDW = kw(2); TIGHTW = kw(3); WATERW = kw(4); SOAPW = kw(5); BALW = kw(6); SURFW = kw(7); SPHW = kw(9); BACKW = kw(10)
NOTHW = kw(11); SQW = kw(12); ROUNDW = kw(13); SQ2W = kw(14); AIRW = wt(8, 3); COMW = kw(15)
CUTS = (0.0, B0, C0, D0, E0, F0, G0, H0, I0, J0, K0, L0, M0, N0, O0, Q0)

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


def seg(t):
    return max(k for k, c in enumerate(CUTS) if c <= t + 1e-6)


def zoom(t):
    """2D push-in on top of the Blender move: (scale, centre x, centre y)"""
    s_ = seg(t); t0 = CUTS[s_]; t1 = CUTS[s_ + 1] if s_ + 1 < len(CUTS) else DUR
    amt = {0: 0.05, 2: 0.05, 4: 0.04, 6: 0.05, 9: 0.05, 11: 0.04, 13: 0.04, 15: 0.08}.get(s_, 0.02)
    return 1.0 + amt * eio(prog(t, t0, max(0.2, t1 - t0))), 540, 1000


SHIFT = {15: 110.0}                                         # vertical offset of the 3D plate per cut (subject below the captions)


def shift(t):
    s_ = seg(t); base = SHIFT.get(s_, 60.0)
    if s_ == 15: return base - 300 * eio(prog(t, CTA0 - 0.05, 0.45))
    return base


def tr(name, t):
    i = max(0, min(max(TRACK), int(round(t * FPS))))
    x, y = TRACK[i][name][0], TRACK[i][name][1]; s_, cx, cy = zoom(t)
    return cx + (x - cx) * s_, cy + (y - cy) * s_ + shift(t)


def brad(t):
    """bubble radius on screen (px)"""
    (bx, by), (rx, ry) = tr("bubble", t), tr("bright", t)
    return max(40.0, math.hypot(rx - bx, ry - by))


def draw_shot(c, t):
    img = shot_img(t)
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#030A1A"))
    if img is None: return
    s_, cx, cy = zoom(t); sh = shift(t)
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeXYWH(cx - cx * s_, cy - cy * s_ + sh, W * s_, H * s_),
                    skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint())
    if sh > 0: c.drawRect(skia.Rect.MakeWH(W, sh + 2), paint("#030A1A"))
    if sh < 0: c.drawRect(skia.Rect.MakeXYWH(0, H + sh - 2, W, -sh + 4), paint("#030A1A"))


def ka(t, t0, t1, fi=0.2, fo=0.15): return window(t, t0, t1, fi, fo)


def ring(c, x, y, t, t0, t1, colr="#FFFFFF", r=60):
    a = ka(t, t0, t1, 0.12, 0.12)
    if a <= 0: return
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


def arrow(c, x0, y0, x1, y1, colr, a, w=9, head=28):
    if a <= 0: return
    c.drawLine(x0, y0, x1, y1, paint(colr, 0.35 * a, stroke=w + 10, blur=10))
    c.drawLine(x0, y0, x1, y1, paint(colr, a, stroke=w))
    ang = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        c.drawLine(x1, y1, x1 - head * math.cos(ang + s * 0.5), y1 - head * math.sin(ang + s * 0.5), paint(colr, a, stroke=w))


def arrows_in(c, t, x, y, r, a, colr=PINK, n=6, ph=0.0, ln=110, pulse=True):
    """arrows around the bubble pointing at its centre (the skin pulling in)"""
    if a <= 0: return
    for k in range(n):
        ang = ph + k * 2 * math.pi / n
        wob = 14 * math.sin(t * 7 + k) if pulse else 0
        o = r + 40 + ln + wob; i_ = r + 18 + wob
        arrow(c, x + o * math.cos(ang), y + o * math.sin(ang), x + i_ * math.cos(ang), y + i_ * math.sin(ang), colr, a)


def arrows_out(c, t, x, y, r0, a, colr=CYAN, n=6, ph=0.3, ln=100):
    """arrows from inside the bubble pushing out against the skin"""
    if a <= 0: return
    for k in range(n):
        ang = ph + k * 2 * math.pi / n; wob = 10 * math.sin(t * 8 + k)
        arrow(c, x + r0 * 0.3 * math.cos(ang), y + r0 * 0.3 * math.sin(ang), x + (r0 * 0.3 + ln + wob) * math.cos(ang), y + (r0 * 0.3 + ln + wob) * math.sin(ang), colr, a, w=8, head=24)


def red_x(c, x, y, t, t0, r=110):
    for s in (-1, 1):
        u = eout(prog(t, t0 + (0.1 if s > 0 else 0.0), 0.18))
        if u > 0:
            c.drawLine(x - r, y - r * s, lerp(x - r, x + r, u), lerp(y - r * s, y + r * s, u), paint(RED_M, 0.95, stroke=16))


def qmark(c, x, y, a, size=220):
    if a <= 0: return
    f = skia.Font(TF_BLACK, size); w = f.measureText("?")
    c.save(); c.translate(x, y); s = 0.7 + 0.3 * eout(a) + 0.04 * math.sin(a * 6); c.scale(s, s)
    c.drawString("?", -w / 2, size * 0.35, f, paint(YEL, 0.45 * a, blur=26)); c.drawString("?", -w / 2, size * 0.35, f, paint(YEL, a))
    c.restore()


def scene_3d(c, t):
    draw_shot(c, t)
    s_ = seg(t)
    if s_ in (0, 1): return                                                         # hook A / B: picture only
    if s_ == 2:                                                                      # C: trying to shrink
        bx, by = tr("bubble", t); r = brad(t)
        arrows_in(c, t, bx, by, r, ka(t, SHRW - 0.1, D0 + 0.2, 0.1, 0.05), PINK, 6, 0.4, 90)
        return
    if s_ == 3:                                                                      # D: not the wand
        wx, wy = tr("swand", t)
        red_x(c, wx, wy, t, WANDW + 0.12, 150)
        return
    if s_ == 4:                                                                      # E: pulls itself tight
        bx, by = tr("bubble", t); r = brad(t)
        arrows_in(c, t, bx, by, r, ka(t, TIGHTW - 0.35, F0, 0.1, 0.05) * 0.9, PINK, 8, 0.0, 70)
        tag(c, "PULLS TIGHT", 540, 1450, PINK, ka(t, TIGHTW - 0.05, F0, 0.08, 0.05), size=64)
        return
    if s_ == 5:                                                                      # F: soap / water / soap
        for nm, txt, dx, dy, tw in (("soapT", "soap", -170, 60, F0 + 0.25), ("water", "water", -190, 40, WATERW - 0.15), ("soapB", "soap", -170, -50, F0 + 0.25)):
            x, y = tr(nm, t)
            sb_label(c, txt, x, y, max(130, x + dx), y + dy, ka(t, tw, G0, 0.15, 0.05), size=62, pill=True)
        return
    if s_ == 6:                                                                      # G: two layers of soap
        x, y = tr("head", t); x2, y2 = tr("tail", t)
        sb_label(c, "soap molecule", x, y, max(160, x - 260), y + 280, ka(t, G0 + 0.2, H0, 0.15, 0.05), size=60, pill=True)
        tag(c, "WATER IN THE MIDDLE", 540, 1470, CYAN, ka(t, SOAPW - 0.05, H0, 0.08, 0.05), size=56)
        return
    if s_ == 7:                                                                      # H: like a stretched balloon
        x, y = tr("balloon", t); x2, y2 = tr("bub2", t)
        for k in range(4):
            ang = -math.pi / 2 + (k - 1.5) * 0.55; a_ = ka(t, BALW - 0.1 + 0.05 * k, I0, 0.12, 0.05)
            arrow(c, x + 120 * math.cos(ang), y - 40 + 150 * math.sin(ang), x + 210 * math.cos(ang), y - 40 + 245 * math.sin(ang), RED_M, a_, w=7, head=22)
        tag(c, "STRETCHED", 540, 1470, RED_M, ka(t, BALW + 0.05, I0, 0.08, 0.05), size=64)
        return
    if s_ == 8:                                                                      # I: smallest surface
        bx, by = tr("bubble", t); r = brad(t)
        arrows_in(c, t, bx, by, r, ka(t, I0 + 0.1, J0, 0.12, 0.05), PINK, 8, 0.2, 80)
        tag(c, "SMALLEST SURFACE", 540, 1470, PINK, ka(t, SURFW - 0.05, J0, 0.08, 0.05), size=60)
        return
    if s_ == 9:                                                                      # J: the air inside
        bx, by = tr("bubble", t); r = brad(t)
        sb_label(c, "air", bx - 0.1 * r, by + 0.1 * r, max(150, bx - 0.75 * r), by + r + 110, ka(t, AIRW - 0.1, K0, 0.12, 0.05), size=64, pill=True)
        return
    if s_ == 10:                                                                     # K: cube -> perfect sphere
        bx, by = tr("bubble", t); r = brad(t)
        sb_label(c, "more skin", bx - 0.75 * r, by + 0.55 * r, 150, by + 0.85 * r, ka(t, K0 + 0.1, SPHW - 0.3, 0.12, 0.1), size=58, pill=True)
        ring(c, bx, by, t, SPHW + 0.05, L0, YEL, r + 30)
        tag(c, "SPHERE", 540, 1470, YEL, ka(t, SPHW + 0.05, L0, 0.08, 0.05), size=70)
        return
    if s_ == 11:                                                                     # L: the air pushes back
        bx, by = tr("bubble", t); r = brad(t)
        arrows_out(c, t, bx, by, r, ka(t, BACKW - 0.15, M0, 0.1, 0.05), CYAN, 6, 0.3, 0.62 * r)
        tag(c, "AIR PUSHES BACK", 540, 1470, CYAN, ka(t, BACKW + 0.05, M0, 0.08, 0.05), size=60)
        return
    if s_ == 12:                                                                     # M: can't shrink to nothing
        bx, by = tr("bubble", t); r = brad(t)
        arrows_in(c, t, bx, by, r, ka(t, M0 + 0.05, N0, 0.1, 0.05) * 0.85, PINK, 6, 0.0, 70, pulse=False)
        arrows_out(c, t, bx, by, r, ka(t, M0 + 0.05, N0, 0.1, 0.05) * 0.85, CYAN, 6, 0.52, 0.55 * r)
        tag(c, "BALANCED", 540, 1470, GREEN, ka(t, NOTHW + 0.15, N0, 0.08, 0.05), size=70)
        return
    if s_ == 13:                                                                     # N: a square wand
        tag(c, "SQUARE WAND", 540, 1470, BLUE, ka(t, SQW + 0.05, O0, 0.08, 0.05), size=64)
        return
    if s_ == 14:                                                                     # O: blows a round bubble
        bx, by = tr("bubble", t); r = brad(t)
        ring(c, bx, by, t, ROUNDW + 0.1, Q0, GREEN, r + 26)
        tag(c, "ROUND", 540, 1470, GREEN, ka(t, ROUNDW + 0.1, Q0, 0.08, 0.05), size=72)
        return
    bx, by = tr("bubble", t); r = brad(t)                                            # Q: square bubble?
    qmark(c, bx, by - r - 150, eout(prog(t, SQ2W - 0.05, 0.3)) * (1 - prog(t, CTA0 - 0.45, 0.25)))


MASCOT = Mascot([(H0 + 0.1, "present"), (BALW + 0.3, "wow"), (SPHW, "point"), (BACKW, "stop"), (NOTHW + 0.2, "thumbs"),
                 (SQW, "point"), (ROUNDW + 0.1, "wow"), (SQ2W, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)


REPLIES = (("bubble.ben", "No way!", "#C13584", 0.75), ("cube.kid", "Yes, with a cube wand!", "#22C55E", 1.3),
           ("mia.wonders", "Wait... really??", "#F59E0B", 1.85), ("jo.lab", "Prove it!", "#3B82F6", 2.4))


def debate_sheet(c, t, t0, question, y_top=940):
    """fake Instagram comment sheet with a live debate: pinned question, then 4 replies (both sides) popping in every
    ~0.55 s with ticking heart counts, so the last seconds keep moving (R3: the static sheet scored pace 5)."""
    u = eout(prog(t, t0, 0.4))
    if u <= 0: return
    y = lerp(H + 40, y_top, u)
    sheet = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, y, W, H + 60), 36, 36)
    c.drawRRect(sheet, paint("#000000", 0.5, blur=30)); c.drawRRect(sheet, paint("#262626"))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W / 2 - 40, y + 16, 80, 8), 4, 4), paint("#6B6B6B"))
    ft = skia.Font(TF_SEMI, 44); s_ = "Comments"; c.drawString(s_, W / 2 - ft.measureText(s_) / 2, y + 78, ft, paint("#FFFFFF"))
    c.drawLine(0, y + 108, W, y + 108, paint("#3A3A3A", 1, stroke=2))
    fu = skia.Font(TF_SEMI, 34); fx = skia.Font(TF_REG, 44); fb = skia.Font(TF_SEMI, 46); fn = skia.Font(TF_MED, 28)
    cy = y + 170
    c.drawCircle(84, cy, 32, paint(SB_BLUE)); c.drawString("?", 74, cy + 13, skia.Font(TF_BLACK, 38), paint("#FFFFFF"))
    c.drawString("howitworks · Pinned", 136, cy - 12, fu, paint("#A8A8A8")); c.drawString(question, 136, cy + 32, fx, paint("#FFFFFF"))
    tt = t - t0
    for k, (user, txt, colr, td) in enumerate(REPLIES):
        pa = eout(prog(tt, td, 0.25))
        if pa <= 0: continue
        py = y + 290 + k * 100 + 24 * (1 - pa)
        c.drawCircle(84, py, 30, paint(colr, pa)); c.drawString(user, 136, py - 12, fu, paint("#A8A8A8", pa))
        c.drawString(txt, 136, py + 34, fb, paint("#FFFFFF", pa))
        likes = int(3 + 9 * k + max(0.0, tt - td) * (7 - k) * 2.2)
        pop = 1 + 0.25 * math.sin(math.pi * clamp((tt - td - 0.3) / 0.25))
        hx, hy = 1000, py - 6
        c.save(); c.translate(hx, hy); c.scale(pop, pop)
        hp = skia.Path(); hp.moveTo(0, 14); hp.cubicTo(-26, -4, -10, -24, 0, -8); hp.cubicTo(10, -24, 26, -4, 0, 14)
        c.drawPath(hp, paint("#FF3B5C", pa)); c.restore()
        s2 = str(likes); c.drawString(s2, hx - fn.measureText(s2) / 2, hy + 48, fn, paint("#A8A8A8", pa))


def flash(c, t, t0, d=0.12, a=0.2):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", a * (1 - u)))


def caption_strike(c, t):
    """the twist: a red marker strike through the boxed "wand." while line 2a is on screen"""
    if not (WANDW + 0.25 < t < p0(3) - 0.03): return
    for L in CAPS.layouts:
        ws = [o for o in L["words"] if p0(2) - 1e-6 <= o["w"]["t0"] < p0(3) - 0.05 and o["w"]["kw"]]
        if len(ws) >= 1 and abs(ws[0]["w"]["t0"] - WANDW) < 1e-6:
            u = eout(prog(t, WANDW + 0.25, 0.25)); x0, x1 = ws[0]["x"] - 14, ws[-1]["x"] + ws[-1]["ww"] + 14; y = ws[0]["y"] - 26
            c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))
            return


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    scene_3d(c, t)
    for cu in CUTS[1:]: flash(c, t, cu, 0.1, 0.12)
    vignette(c, False)
    ga = 0.97; gh = 560 if t < B0 else 680
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, gh), paint(shader=linear((0, 0), (0, gh), [col("#03070f", ga), col("#03070f", ga * 0.9), col("#03070f", 0)], [0, 0.62, 1])))
    if t >= CTA0:
        debate_sheet(c, t, CTA0, "Could you blow a square bubble?", y_top=940)
    if t < CTA0 + 0.1:
        c.save(); c.translate(540 + 330, 1920); c.scale(0.6, 0.6); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("whoosh", 0.0), ("pop", 0.3), ("tick", 0.55), ("whoosh", B0), ("pop", B0 + 0.12), ("pop", B0 + 0.24), ("whoosh", C0),
          ("tick", SHRW), ("whoosh", D0), ("hit", WANDW + 0.12), ("paper", WANDW + 0.25), ("whoosh", E0), ("ding", TIGHTW),
          ("pop", 5.3), ("whoosh", F0), ("ding", WATERW), ("whoosh", G0), ("pop", SOAPW), ("pop", SOAPW + 0.1), ("whoosh", H0),
          ("tick", BALW), ("whoosh", I0), ("ding", SURFW), ("whoosh", J0), ("tick", AIRW), ("whoosh", K0), ("riser", SPHW - 1.0),
          ("hit", SPHW), ("whoosh", L0), ("pop", BACKW), ("whoosh", M0), ("ding", NOTHW + 0.15), ("whoosh", N0), ("tick", SQW),
          ("whoosh", O0), ("pop", O0 + 0.2), ("ding", ROUNDW + 0.1), ("whoosh", Q0), ("pop", SQ2W), ("whoosh", CTA0),
          ("pop", CTA0 + 0.75), ("pop", CTA0 + 1.3), ("pop", CTA0 + 1.85), ("pop", CTA0 + 2.4), ("ding", CTA0 + 2.6)]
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
