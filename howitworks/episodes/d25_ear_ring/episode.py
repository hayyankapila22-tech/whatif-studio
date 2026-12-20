"""D25 — Why your ears ring after concerts. STYLE BIBLE build (same kit as D22-D24).
Hook = 3 shots by 2.65 s: a concert speaker stack pumping with sound rings flying at the camera (0-0.95 s) -> exploded
labelled LAYER STACK of the ear (outer ear / ear canal / eardrum / tiny bones / inner ear / tiny hairs, 0.95-1.72 s) -> the
field of hair bundles glowing red = WARNING (1.72-2.65 s). Twist: the eardrum (red strike on "eardrum.") -> one hair bundle
in close-up ("tiny hairs"), rows of bundles swaying in a travelling wave, signal beads running down the nerve threads to the
brain, the loud red wave whips them and some get damaged (signature: splayed red bundles), the ONE white UI scene (brain
volume slider turned up + the ring tone appearing in a silent room), the ringing fades in a day or two but the damaged
bundles stay damaged (PERMANENT), earplugs + YES / NO -> fake Instagram comment sheet (bible ending, no loop).
Mascot "Bolt" (small, right corner) from ~5.3 s. Captions = BibleCaptions. Voice: free Chatterbox "Liam" (owner 2026-12-20).
Sources (checked 2026-12-21): NIDCD "How does loud noise cause hearing loss?"; Healthline "Ears ringing after a concert";
UCSF EARS "Tinnitus science"; Cleveland Clinic "Ears ringing from a loud concert? Why that's not a good sign".
Educational only, not medical advice.
"""
import math, sys, os, json, subprocess, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#EF4444"; GREEN = "#22C55E"; PINK = "#FF4FA3"; BLUE = "#3B9BFF"; CYAN = "#22D3EE"; MAG = "#FF3DAE"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: see shot.py
STK0 = 0.95; GRD0 = 2.0; WARNW = kw(1); D0 = p0(2) - 0.08; DRUMW = kw(2); E0 = p0(3) - 0.1; HAIRW = kw(3)
E2 = p0(4) - 0.1; SWAYW = kw(5); E3 = SWAYW - 0.05; BUTW = p0(13); F0 = p0(6) - 0.12; WOBW = wt(6, 3); SIGW = kw(7); BRAINW = wt(7, 4); G0 = p0(8) - 0.12
HARDW = kw(8); DMGW = kw(9); H0 = p0(10) - 0.12; VOLW = kw(10); RINGW = kw(11); I0 = p0(12) - 0.14; DAYW = kw(12)
NEVW = kw(13); J0 = p0(14) - 0.02; YESW = kw(15, 0); NOW = kw(15, 1); CTA0 = p1(16) + 0.15
CUTS = (0.0, STK0, GRD0, D0, E0, E2, E3, F0, G0, H0, I0, J0)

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
    if t < STK0: return 1.0 + 0.05 * eio(prog(t, 0, STK0)), 540, 1000
    if t < GRD0: return 0.86 + 0.04 * eio(prog(t, STK0, GRD0 - STK0)), 540, 960
    if E0 <= t < E2: return 1.0 + 0.08 * eio(prog(t, E0, E2 - E0)), 540, 1000
    if E3 <= t < F0: return 1.15 + 0.04 * eio(prog(t, E3, F0 - E3)), 760, 1000
    if G0 <= t < H0: return 1.0 + 0.06 * eio(prog(t, G0, H0 - G0)), 540, 1050
    if t >= J0: return 1.0 + 0.12 * eio(prog(t, J0, DUR - J0)), 540, 760
    return 1.0, 540, 960


def shift(t):
    """ending: slide the shot up as the comment sheet rises so the earplugs stay visible above it"""
    if STK0 <= t < GRD0: return 150.0
    if E0 <= t < E2: return 190.0
    if G0 <= t < H0: return 130.0
    return -90 * eio(prog(t, CTA0 - 0.05, 0.45)) if t >= J0 else 0.0


def tr(name, t):
    i = max(0, min(max(TRACK), int(round(t * FPS))))
    x, y = TRACK[i][name][0], TRACK[i][name][1]; s_, cx, cy = zoom(t)
    return cx + (x - cx) * s_, cy + (y - cy) * s_ + shift(t)


def draw_shot(c, t):
    img = shot_img(t)
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0B0B0E"))
    if img is None: return
    s_, cx, cy = zoom(t)
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeXYWH(cx - cx * s_, cy - cy * s_ + shift(t), W * s_, H * s_),
                    skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint())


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
    c.save(); c.translate(x, y); s = 0.85 + 0.15 * a; c.scale(s, s)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2 - 28, -size, w / 2 + 28, size * 0.4), 18, 18)
    c.drawRRect(r, paint(colr, 0.3 * a, blur=24)); c.drawRRect(r, paint("#111114", 0.9 * a)); c.drawRRect(r, paint(colr, a, stroke=4))
    c.drawString(txt, -w / 2, 0, f, paint(colr, a)); c.restore()


def lerp_col(u):
    return RED_M if u > 0.15 else "#A1A1AA"


def warn_icon(c, x, y, r, a, colr=RED_M):
    if a <= 0: return
    pth = skia.Path(); pth.moveTo(x, y - r); pth.lineTo(x + r * 0.95, y + r * 0.7); pth.lineTo(x - r * 0.95, y + r * 0.7); pth.close()
    c.drawPath(pth, paint(colr, a)); f = skia.Font(TF_BLACK, r * 1.1); w = f.measureText("!")
    c.drawString("!", x - w / 2, y + r * 0.58, f, paint("#111114", a))


def red_x(c, x, y, s, u, colr=RED_M):
    if u <= 0: return
    for k, (a0, b0) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        uu = clamp((u - 0.5 * k) * 2)
        if uu <= 0: continue
        x0, y0 = x + a0[0] * s, y + a0[1] * s; x1, y1 = x + b0[0] * s, y + b0[1] * s
        c.drawLine(x0, y0, lerp(x0, x1, uu), lerp(y0, y1, uu), paint(colr, 0.95, stroke=16))


def sound_arcs(c, x, y, t, a, colr="#FFFFFF", n=3, r0=60, dirn=1):
    """little ))) arcs travelling outward"""
    if a <= 0: return
    for k in range(n):
        u = (t * 1.4 + k / n) % 1.0; r = r0 + 120 * u
        rect = skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r)
        c.drawArc(rect, -35 if dirn > 0 else 145, 70, False, paint(colr, a * (1 - u), stroke=7))


STACK_TXT = ["outer ear", "ear canal", "eardrum", "tiny bones", "inner ear", "tiny hairs"]


def scene_3d(c, t):
    draw_shot(c, t)
    if t < STK0:                                                                     # hook A: concert speaker
        return
    if t < GRD0:                                                                     # exploded ear stack
        for k, nm in enumerate(STACK_TXT):
            right = k % 2 == 1
            px, py = tr(f"plateF{k}", t)
            a = ka(t, STK0 + 0.04 + 0.05 * k, GRD0, 0.08, 0.05)
            lx = px + 250 if right else px - 250
            sb_label(c, nm, px, py, lx, py + 6, a, size=46 if nm != "tiny hairs" else 54, pill=True)
        return
    if t < D0:                                                                       # the hair field glows red: warning
        a = ka(t, WARNW - 0.1, D0, 0.12, 0.05)
        tag(c, "WARNING", 580, 760, RED_M, a, size=66)
        if a > 0:
            f = skia.Font(TF_BLACK, 66); w = f.measureText("WARNING"); s = 0.85 + 0.15 * a
            warn_icon(c, 580 - (w / 2 + 28) * s - 52, 760 - 22, 38 * s, a)
        return
    if t < E0:                                                                       # the eardrum (twist: not this)
        dx, dy = tr("drum", t)
        sb_label(c, "eardrum", dx + 160, dy - 160, dx + 300, dy - 330, ka(t, D0 + 0.1, E0), size=52, pill=True)
        red_x(c, dx, dy, 150, prog(t, DRUMW + 0.3, 0.35))
        return
    if t < E2:                                                                       # one hair bundle, close-up
        hx, hy = tr("hero_b_top", t)
        ring(c, hx, hy, t, HAIRW - 0.05, E2, CYAN, 150)
        sb_label(c, "tiny hairs", hx, hy, 300, 1350, ka(t, HAIRW - 0.05, E2), size=58, pill=True)
        return
    if t < F0:                                                                       # rows swaying with sound
        a = ka(t, SWAYW - 0.05, F0, 0.2, 0.1)
        if a > 0:
            rx, ry = (540, 1180) if t >= E3 else tr("rows", t); yy = max(700, ry - 150)
            sh = 50 * math.sin(t * 4.0)
            c.drawLine(rx - 150 + sh, yy, rx + 150 + sh, yy, paint("#FFFFFF", a, stroke=7))
            for sgn in (-1, 1):
                ex = rx + sgn * 150 + sh
                c.drawLine(ex, yy, ex - sgn * 34, yy - 26, paint("#FFFFFF", a, stroke=7)); c.drawLine(ex, yy, ex - sgn * 34, yy + 26, paint("#FFFFFF", a, stroke=7))
            sb_pill(c, "sway", rx + sh, yy - 50, a, size=50)
        sound_arcs(c, 150, 1000, t, ka(t, SWAYW - 0.3, F0), "#FFFFFF", r0=40)
        return
    if t < G0:                                                                       # signal to the brain
        nx, ny = tr("nerve", t)
        sb_label(c, "signal", nx, ny, nx + 170, ny - 140, ka(t, SIGW - 0.1, G0), size=54, pill=True)
        a = ka(t, BRAINW - 0.25, G0, 0.2, 0.1)
        if a > 0:
            sb_pill(c, "to your brain", 300, 1150, a, size=50)
            u = (t * 1.2) % 1.0
            c.drawLine(560, 1132, 640 + 30 * u, 1132, paint(CYAN, a, stroke=7))
            c.drawLine(640 + 30 * u, 1132, 615 + 30 * u, 1110, paint(CYAN, a, stroke=7)); c.drawLine(640 + 30 * u, 1132, 615 + 30 * u, 1154, paint(CYAN, a, stroke=7))
        sb_pill(c, "wobble", 540, 760, ka(t, WOBW - 0.1, SIGW - 0.05), size=50)
        return
    if t < H0:                                                                       # the loud wave + damage (signature)
        tag(c, "TOO LOUD", 540, 760, RED_M, ka(t, HARDW - 0.05, DMGW - 0.1, 0.15, 0.15), size=70)
        sound_arcs(c, 120, 1050, t, ka(t, G0 + 0.05, DMGW + 0.3), RED_M, n=4, r0=50)
        if t > DMGW:
            for k in range(3):
                x_, y_ = tr(f"dmg{k}", t)
                ring(c, x_, y_, t, DMGW + 0.05 * k, H0, RED_M, 85)
            tag(c, "DAMAGED", 540, 760, RED_M, eout(prog(t, DMGW + 0.05, 0.2)), size=70)
        return
    if t < J0:                                                                       # fades in a day or two, damage stays
        a = ka(t, I0 + 0.15, BUTW + 0.1, 0.2, 0.25)
        if a > 0:                                                                    # a 'ringing' pill whose tone dies away
            fade = 1 - eio(prog(t, DAYW - 0.2, BUTW - DAYW))
            r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(230, 690, 850, 800), 22, 22)
            c.drawRRect(r, paint("#1C1C1E", 0.85 * a))
            f = skia.Font(TF_SEMI, 44); c.drawString("ringing", 262, 760, f, paint("#FFFFFF", a))
            pth = skia.Path()
            for j in range(161):
                x = 450 + 370 * j / 160; y = 745 + 30 * fade * math.sin(j * 1.3 + t * 30)
                (pth.moveTo if j == 0 else pth.lineTo)(x, y)
            c.drawPath(pth, paint(lerp_col(fade), a, stroke=5))
            sb_pill(c, "usually 1-2 days", 540, 880, a * ka(t, DAYW - 0.1, BUTW + 0.1, 0.2, 0.2), size=46)
        if t > BUTW - 0.05:
            for k in range(3):
                x_, y_ = tr(f"dmg{k}", t)
                ring(c, x_, y_, t, BUTW + 0.1 * k, J0, RED_M, 85)
            tag(c, "NEVER GROW BACK", 540, 760, RED_M, eout(prog(t, NEVW - 0.1, 0.2)), size=62)
            sb_pill(c, "damaged", 540, 880, ka(t, BUTW, NEVW - 0.1, 0.15, 0.1), size=46)
        return
    # ending: earplugs, yes / no
    p0x, p0y = tr("plug0", t)
    sb_label(c, "earplugs", p0x - 60, p0y - 120, p0x - 120, p0y - 300, ka(t, J0 + 0.15, YESW - 0.1, 0.2, 0.12), size=54, pill=True)
    for txt, x_, tw, colr in (("YES", 300, YESW, GREEN), ("NO", 780, NOW, PINK)):
        tag(c, txt, x_, 600, colr, eout(prog(t, tw - 0.05, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25)), size=80)


def white_card(c, t):
    """the one white UI scene: a flat card 'Your brain' with a VOLUME slider that is dragged up, and a sound panel
    'quiet room' that stays flat for the room while a thin high ring tone appears for 'what you hear' on 'ring'."""
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0E0E10"))
    u = 1.0; z = 0.97 + 0.03 * eout(prog(t, H0, 0.25)) + 0.06 * eio(prog(t, H0 + 0.25, I0 - H0 - 0.25))
    c.save(); c.translate(540, 1080); c.scale(z, z); c.translate(-540, -1080)
    y0 = lerp(660, 600, u)
    card = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(50, y0, W - 50, y0 + 860), 30, 30)
    c.drawRRect(card, paint("#000000", 0.5 * u, blur=30)); c.drawRRect(card, paint("#FAFAFA", u))
    ft = skia.Font(TF_SEMI, 54); fs = skia.Font(TF_MED, 38); fb = skia.Font(TF_BOLD, 44)
    c.drawString("Your brain", 100, y0 + 100, ft, paint("#111111", u))
    c.drawLine(100, y0 + 135, W - 100, y0 + 135, paint("#E2E2E2", u, stroke=2))
    # volume slider
    vol = lerp(0.35, 0.97, eio(prog(t, VOLW - 0.35, 0.8)))
    sx0, sx1, sy = 190, W - 120, y0 + 250
    c.drawString("Volume", 100, sy - 50, fs, paint("#52525B", u))
    # speaker glyph
    gx = 125
    pth = skia.Path(); pth.moveTo(gx - 22, sy - 12); pth.lineTo(gx - 8, sy - 12); pth.lineTo(gx + 10, sy - 28); pth.lineTo(gx + 10, sy + 28); pth.lineTo(gx - 8, sy + 12); pth.lineTo(gx - 22, sy + 12); pth.close()
    c.drawPath(pth, paint("#111111", u))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(sx0, sy - 9, sx1, sy + 9), 9, 9), paint("#E4E4E7", u))
    kx = lerp(sx0, sx1, vol)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(sx0, sy - 9, kx, sy + 9), 9, 9), paint(BLUE, u))
    c.drawCircle(kx, sy, 30, paint("#000000", 0.25 * u, blur=8)); c.drawCircle(kx, sy, 28, paint("#FFFFFF", u)); c.drawCircle(kx, sy, 28, paint("#D4D4D8", u, stroke=2))
    upa = u * ka(t, VOLW - 0.1, I0, 0.2, 0.1)
    if upa > 0:
        s_ = "TURNED UP"; w = fb.measureText(s_)
        c.drawString(s_, min(W - 110 - w, kx - w / 2), sy + 85, fb, paint(BLUE, upa))
    # sound panels
    py0 = y0 + 400
    for k, (lab, has_ring) in enumerate((("The room", False), ("What you hear", True))):
        yy = py0 + k * 210
        c.drawString(lab, 100, yy, fs, paint("#52525B", u))
        box = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(100, yy + 25, W - 100, yy + 160), 18, 18)
        c.drawRRect(box, paint("#F1F1F3", u))
        midy = yy + 92
        ra = eout(prog(t, RINGW - 0.15, 0.35)) if has_ring else 0.0
        pth = skia.Path(); n = 220
        for j in range(n + 1):
            x = 120 + (W - 240) * j / n
            y = midy + 3 * math.sin(j * 0.7 + t * 3) * (0.4 if not has_ring else 0.4 * (1 - ra)) + ra * 42 * math.sin(j * 1.9 + t * 40)
            (pth.moveTo if j == 0 else pth.lineTo)(x, y)
        c.drawPath(pth, paint(RED_M if has_ring and ra > 0.05 else "#A1A1AA", u, stroke=4))
        if not has_ring:
            c.drawString("silent", W - 100 - fs.measureText("silent") - 20, yy, fs, paint("#A1A1AA", u))
        elif ra > 0:
            s_ = "RING"; w = fb.measureText(s_); c.drawString(s_, W - 120 - w, yy, fb, paint(RED_M, u * ra))
    sb_pill(c, "Educational only, not medical advice.", 540, y0 + 925, u * 0.95, size=32)
    c.restore()


MASCOT = Mascot([(5.3, "present"), (SWAYW, "point"), (SIGW, "point"), (HARDW, "shield"), (DMGW + 0.1, "wow"),
                 (I0 + 0.1, "point"), (NEVW, "stop"), (J0 + 0.1, "thumbs"), (NOW, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)


def flash(c, t, t0, d=0.12):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", 0.2 * (1 - u)))


def caption_strike(c, t):
    """the twist: a red marker strike through the boxed "eardrum." while line 2a is on screen"""
    if not (DRUMW + 0.22 < t < p0(3) - 0.03): return
    for L in CAPS.layouts:
        for o in L["words"]:
            if abs(o["w"]["t0"] - DRUMW) < 1e-6:
                u = eout(prog(t, DRUMW + 0.22, 0.2)); x0, x1 = o["x"] - 14, o["x"] + o["ww"] + 14; y = o["y"] - 26
                c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    if H0 <= t < I0: white_card(c, t)
    else: scene_3d(c, t)
    for cu in CUTS[1:]: flash(c, t, cu)
    vignette(c, False)
    ga = 0.85 + 0.12 * prog(t, J0, 0.5)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 640), paint(shader=linear((0, 0), (0, 640), [col("#05070a", ga), col("#05070a", ga * 0.75), col("#05070a", 0)], [0, 0.6, 1])))
    if t >= CTA0:
        ig_comment_sheet(c, t, CTA0, "Earplugs at concerts: yes or no?", "Yes", user="max.decibel", y_top=1080)
    if t < CTA0 + 0.1 and not (H0 <= t < I0):
        c.save(); c.translate(540 + 330, 1920); c.scale(0.6, 0.6); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    if (D0 <= t < H0) or (I0 <= t < CTA0 - 0.1):
        sb_pill(c, "Educational only, not medical advice.", 400, 1545, ka(t, D0, CTA0 - 0.1, 0.3, 0.2), size=28)
    if t >= CTA0 + 0.3:
        sb_pill(c, "Educational only, not medical advice.", 540, 1040, ka(t, CTA0 + 0.3, DUR + 1, 0.3, 0.1), size=28)
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("hit", 0.0), ("whoosh", 0.05), ("whoosh", STK0), ("pop", STK0 + 0.1), ("pop", STK0 + 0.25), ("pop", STK0 + 0.4),
          ("whoosh", GRD0), ("hit", WARNW), ("whoosh", D0), ("paper", DRUMW + 0.22), ("pop", DRUMW + 0.35),
          ("whoosh", E0), ("ding", HAIRW), ("pop", 5.3), ("whoosh", E2), ("pop", SWAYW), ("whoosh", F0), ("tick", WOBW),
          ("ding", SIGW), ("whoosh", G0), ("riser", DMGW - 1.0), ("hit", HARDW), ("hit", DMGW + 0.05), ("whoosh", H0),
          ("tick", VOLW), ("ding", RINGW), ("whoosh", I0), ("tick", DAYW), ("hit", NEVW), ("whoosh", J0), ("pop", YESW),
          ("pop", NOW), ("whoosh", CTA0), ("tick", CTA0 + 0.7), ("tick", CTA0 + 0.9), ("pop", CTA0 + 1.3), ("ding", CTA0 + 1.55)]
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
