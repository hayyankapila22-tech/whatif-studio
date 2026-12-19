"""D24 — Why phones die at 30% in the cold. STYLE BIBLE build (same kit as D22/D23).
Hook = 3 shots by 2.7 s: a phone in fresh snow at 30 % that snaps black on "died" (0-0.95 s) -> exploded labelled LAYER STACK
(glass / screen / frame / battery / logic board / back, 0.95-1.75 s) -> a field of 12 dead phones in the snow (1.75-2.7 s).
Then the phone goes x-ray: the battery is still 30 % full (red strike on "empty."), the camera dives INSIDE the battery
(charged bits swimming through the liquid), the liquid frosts over and the bits crawl (cold), the ONE white UI scene (voltage
card: the cold line dips under the shut-down line), the dead phone with the charge still inside (signature), the inside pocket
next to body heat, the phone lifting into warm light with 30 % back, and the bible ending (KNEW IT / NO IDEA -> fake
Instagram comment sheet, no loop). Mascot "Bolt" slides up at ~4.8 s. Captions = BibleCaptions.
Voice: free Chatterbox "Liam" (ElevenLabs tools were not available in the 2026-12-20 session).
Sources (checked 2026-12-20): Apple support 118431 "If your iPhone or iPad gets too hot or too cold"; Fortune (2019) "Why your
phone battery dies in the cold" (chemist Linda Nazar); Digital Citizen (2026-12-05) "Why your phone shuts off with battery left
in the cold".
"""
import math, sys, os, json, subprocess, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#EF4444"; GREEN = "#22C55E"; PINK = "#FF4FA3"; BLUE = "#3B9BFF"; CYAN = "#22D3EE"; WARM = "#FF8A3D"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: see shot.py
DIEDW = wt(0, 3); STK0 = 0.95; GRD0 = 1.75; D0 = p0(2) - 0.08; EMPTYW = kw(2); COLDW = kw(3); E0 = p0(5) - 0.1
SWIMW = kw(5); LIQW = kw(6); F0 = p0(7) - 0.12; THICKW = kw(7); SLOWW = kw(8); G0 = p0(9) - 0.12; NEEDW = wt(9, 3)
DROPW = kw(10); H0 = p0(11) - 0.12; SHUTW = kw(11); STILLW = kw(12); I0 = p0(13) - 0.12; POCKW = kw(13); HEATW = kw(14)
J0 = p0(15) - 0.12; BACKW = kw(16); K0 = p0(17) - 0.12; KNEWW = wt(17, 0); NOW = kw(17); CTA0 = p1(18) + 0.15
CUTS = (0.0, STK0, GRD0, D0, E0, F0, G0, H0, I0, J0, K0)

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
    if t < STK0: return 1.0 + 0.06 * eio(prog(t, 0, STK0)), 540, 960
    if t < GRD0: return 1.3 + 0.05 * eio(prog(t, STK0, GRD0 - STK0)), 560, 900
    if D0 <= t < E0: return 1.0 + 0.1 * eio(prog(t, D0, E0 - D0)), 540, 1000
    if GRD0 <= t < D0: return 1.0 + 0.08 * eio(prog(t, GRD0, D0 - GRD0)), 540, 1000
    if I0 <= t < J0: return 1.0 + 0.06 * eio(prog(t, I0, J0 - I0)), 540, 1000
    if t >= K0: return 1.0 + 0.08 * eio(prog(t, K0, DUR - K0)), 540, 820
    return 1.0, 540, 960


def shift(t):
    """ending: slide the shot up as the comment sheet rises so the 30 % stays visible above it"""
    return -330 * eio(prog(t, CTA0 - 0.05, 0.45)) if t >= K0 else 0.0


def tr(name, t):
    i = max(0, min(max(TRACK), int(round(t * FPS))))
    x, y = TRACK[i][name][0], TRACK[i][name][1]; s_, cx, cy = zoom(t)
    return cx + (x - cx) * s_, cy + (y - cy) * s_ + shift(t)


def draw_shot(c, t):
    img = shot_img(t)
    if img is None: c.drawRect(skia.Rect.MakeWH(W, H), paint("#0E0E10")); return
    s_, cx, cy = zoom(t)
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeXYWH(cx - cx * s_, cy - cy * s_ + shift(t), W * s_, H * s_),
                    skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint())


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
    c.save(); c.translate(x, y); s = 0.85 + 0.15 * a; c.scale(s, s)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2 - 28, -size, w / 2 + 28, size * 0.4), 18, 18)
    c.drawRRect(r, paint(colr, 0.3 * a, blur=24)); c.drawRRect(r, paint("#111114", 0.9 * a)); c.drawRRect(r, paint(colr, a, stroke=4))
    c.drawString(txt, -w / 2, 0, f, paint(colr, a)); c.restore()


def power_icon(c, x, y, r, a, colr="#FFFFFF"):
    if a <= 0: return
    c.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), -60, 300, False, paint(colr, a, stroke=r * 0.22))
    c.drawLine(x, y - r * 1.15, x, y - r * 0.15, paint(colr, a, stroke=r * 0.22))


def snowflake(c, x, y, r, a, colr="#BFE6FF"):
    if a <= 0: return
    for k in range(3):
        ang = math.pi / 3 * k; dx, dy = math.cos(ang) * r, math.sin(ang) * r
        c.drawLine(x - dx, y - dy, x + dx, y + dy, paint(colr, a, stroke=r * 0.16))
        for sgn in (-1, 1):
            bx_, by_ = x + sgn * dx * 0.6, y + sgn * dy * 0.6
            for b in (0.5, -0.5):
                ang2 = ang + (math.pi if sgn < 0 else 0) + b * 1.2
                c.drawLine(bx_, by_, bx_ - math.cos(ang2) * r * 0.3 * sgn * -1, by_ - math.sin(ang2) * r * 0.3 * sgn * -1, paint(colr, a, stroke=r * 0.12))


STACK_TXT = ["glass", "screen", "frame", "battery", None, "back"]


def scene_3d(c, t):
    draw_shot(c, t)
    if t < STK0:                                                                     # hero: phone in the snow at 30 %
        px, py = tr("phone", t)
        if t > DIEDW + 0.05:
            ring(c, px, py, t, DIEDW + 0.05, STK0, RED_M, 250)
            tag(c, "DEAD AT 30%", 540, 1330, RED_M, eout(prog(t, DIEDW + 0.08, 0.18)), size=60)
    elif t < GRD0:                                                                   # exploded stack, labels alternate L/R
        for k, nm in enumerate(STACK_TXT):
            if nm is None: continue
            right = k % 2 == 1
            px, py = tr(f"plate{k}" if right else f"plateL{k}", t)
            a = ka(t, STK0 + 0.05 + 0.04 * k, GRD0, 0.08, 0.05)
            lx = px + 80 if right else px - 80
            sb_label(c, nm, px, py, lx, py - 10, a, size=48 if nm != "battery" else 56, pill=True)
    elif t < D0:                                                                     # field of dead phones
        a = ka(t, GRD0 + 0.1, D0, 0.12, 0.05)
        sb_pill(c, "in the cold", 540, 1270, a, size=50)
        snowflake(c, 540 - skia.Font(TF_MED, 50).measureText("in the cold") / 2 - 60, 1253, 26, a)
    elif t < E0:                                                                     # x-ray: not empty, too cold
        fx, fy = tr("fill", t)
        if t > EMPTYW + 0.15:
            ring(c, fx, fy, t, EMPTYW + 0.2, E0, CYAN, 120)
            sb_label(c, "30% still in here", fx, fy, fx - 140, fy - 250, ka(t, EMPTYW + 0.25, E0), size=50, pill=True)
        a = ka(t, COLDW - 0.05, E0, 0.15, 0.05)
        tag(c, "TOO COLD", 540, 760, "#7DD3FC", a, size=62)
    elif t < F0:                                                                     # inside the battery (warm)
        ix, iy = tr("ion", t); lx, ly = tr("liq", t)
        sb_label(c, "charged bits", ix, iy, min(940, ix + 160), iy - 160, ka(t, SWIMW - 0.05, F0), size=50, pill=True)
        sb_label(c, "liquid", lx, ly, lx - 160, ly + 170, ka(t, LIQW - 0.05, F0), size=50, pill=True)
        sb_pill(c, "inside the battery", 540, 1300, ka(t, E0 + 0.1, SWIMW + 0.6), size=52)
    elif t < G0:                                                                     # cold: liquid thickens, bits crawl
        a1 = ka(t, THICKW - 0.05, G0); a2 = ka(t, SLOWW - 0.05, G0)
        tag(c, "THICK", 540, 760, "#7DD3FC", a1, size=72)
        sb_pill(c, "moving slower", 540, 1330, a2, size=48)
        snowflake(c, 860, 520 + 6 * math.sin(t * 3), 44, ka(t, F0 + 0.1, G0))
    elif t < I0:                                                                     # signature: dead phone, charge inside
        sx, sy = tr("screen_top", t); fx, fy = tr("fill", t)
        a = ka(t, H0 + 0.1, STILLW - 0.3, 0.15, 0.2)
        if a > 0:
            power_icon(c, 540, 880, 70, a, "#FFFFFF")
            sb_pill(c, "shut down to protect itself", 540, 1060, a, size=46)
        if t > STILLW - 0.2:
            ring(c, fx, fy, t, STILLW - 0.1, I0, CYAN, 130)
            sb_label(c, "charge still inside", fx, fy, fx + 130, fy + 240, ka(t, STILLW, I0), size=52, pill=True)
    elif t < J0:                                                                     # inside pocket + body heat
        px, py = tr("pocket", t); hx, hy = tr("heat", t)
        sb_label(c, "inside pocket", px, py, min(860, px + 150), py + 330, ka(t, POCKW - 0.05, J0), size=52, pill=True)
        ha = ka(t, HEATW - 0.2, J0)
        if ha > 0:
            for k in range(3):                                                     # warm waves rising off the body layer
                x0 = 150 + 70 * k; ph = t * 3 + k
                pth = skia.Path(); pth.moveTo(x0, 1150)
                for j in range(1, 21):
                    yy = 1150 - j * 22; pth.lineTo(x0 + 16 * math.sin(ph + j * 0.6), yy)
                c.drawPath(pth, paint(WARM, 0.85 * ha, stroke=7))
        sb_label(c, "body heat", 225, 1150, 240, 1270, ha, size=52, pill=True)
    elif t < K0:                                                                     # warm it up: 30 % comes back
        px, py = tr("phone", t)
        wa = ka(t, J0 + 0.05, K0, 0.3, 0.2) * (1 - 0.6 * prog(t, BACKW, 0.5))
        if wa > 0:
            c.drawCircle(px, py, 520, paint(WARM, 0.22 * wa, blur=160))
            c.drawCircle(px, py, 300 + 40 * math.sin(t * 4), paint("#FFB070", 0.25 * wa, blur=90))
            sb_pill(c, "warming up", 540, 1300, ka(t, J0 + 0.2, BACKW - 0.05, 0.2, 0.15), size=50)
        if t > BACKW + 0.1:
            ring(c, px, py, t, BACKW + 0.1, K0, GREEN, 270)
            tag(c, "30% IS BACK", 540, 1430, GREEN, eout(prog(t, BACKW + 0.15, 0.2)), size=60)
    else:                                                                            # ending: knew it / no idea
        for txt, x_, tw, colr in (("KNEW IT", 290, KNEWW, GREEN), ("NO IDEA", 790, NOW, PINK)):
            tag(c, txt, x_, 640, colr, eout(prog(t, tw - 0.05, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25)), size=62)


def white_card(c, t):
    """the one white UI scene (bible): a flat 'Battery voltage' card. Warm line (green) and cold line (blue) run along;
    on 'suddenly needs power' both dip — the warm one stays above the dashed 'phone shuts down' line, the cold one falls
    under it on 'drops too low' -> red dot + SHUT DOWN"""
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0E0E10"))
    u = eout(prog(t, G0, 0.3)); z = 0.92 + 0.04 * eio(prog(t, G0, NEEDW - G0)) + 0.04 * eio(prog(t, DROPW - 0.2, 0.7))
    c.save(); c.translate(560, 1080); c.scale(z, z); c.translate(-560, -1080)
    y0 = lerp(660, 610, u)
    card = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(40, y0, W - 40, y0 + 820), 30, 30)
    c.drawRRect(card, paint("#000000", 0.5 * u, blur=30)); c.drawRRect(card, paint("#FAFAFA", u))
    ft = skia.Font(TF_SEMI, 52); fs = skia.Font(TF_MED, 36)
    c.drawString("Battery voltage", 90, y0 + 95, ft, paint("#111111", u))
    c.drawLine(90, y0 + 130, W - 90, y0 + 130, paint("#E2E2E2", u, stroke=2))
    gx0, gx1, gy0, gy1 = 110, W - 110, y0 + 190, y0 + 690
    c.drawLine(gx0, gy1, gx1, gy1, paint("#D4D4D8", u, stroke=3)); c.drawLine(gx0, gy0, gx0, gy1, paint("#D4D4D8", u, stroke=3))
    cut_y = gy0 + 330
    dash = skia.Paint(AntiAlias=True, Color=col("#EF4444", 0.9 * u), StrokeWidth=4, Style=skia.Paint.kStroke_Style,
                      PathEffect=skia.DashPathEffect.Make([22, 14], 0))
    c.drawLine(gx0, cut_y, gx1, cut_y, dash)
    c.drawString("phone shuts down", gx0 + 14, cut_y + 46, fs, paint(RED_M, u))
    # the lines draw in left -> right with time; the dip happens at x ~ 60 %
    head = clamp(prog(t, G0 + 0.15, DROPW + 0.35 - G0 - 0.15))
    dip_u = eio(prog(t, NEEDW - 0.1, DROPW + 0.2 - NEEDW))
    def ycurve(x01, base, depth):
        d = math.exp(-((x01 - 0.55) / 0.07) ** 2) * depth * dip_u
        return base + d
    for k, (name, base, depth, colr) in enumerate((("warm", gy0 + 110, 150, GREEN), ("cold", gy0 + 230, 190, BLUE))):
        a_ = u * eout(prog(t, G0 + 0.15 + 0.2 * k, 0.3))
        if a_ <= 0: continue
        pth = skia.Path(); n = 80
        for j in range(n + 1):
            x01 = j / n * head
            x = gx0 + (gx1 - gx0) * x01; y = ycurve(x01, base, depth) + 4 * math.sin(x01 * 30 + k)
            (pth.moveTo if j == 0 else pth.lineTo)(x, y)
        c.drawPath(pth, paint(colr, a_, stroke=9))
        lab = "warm" if name == "warm" else "cold"
        c.drawString(lab, gx0 + 14, base - 22, skia.Font(TF_SEMI, 40), paint(colr, a_))
    # demand spike marker
    na = u * ka(t, NEEDW - 0.05, H0, 0.2, 0.1)
    if na > 0:
        xm = gx0 + (gx1 - gx0) * 0.55
        c.drawString("needs power", xm - fs.measureText("needs power") / 2, gy1 + 64, fs, paint("#52525B", na))
        c.drawLine(xm, gy1 - 10, xm, gy1 + 16, paint("#52525B", na, stroke=3))
    # cold line under the cut -> red dot + SHUT DOWN
    sa = u * eout(prog(t, DROPW + 0.1, 0.25))
    if sa > 0:
        xm = gx0 + (gx1 - gx0) * 0.55; ym = ycurve(0.55, gy0 + 230, 190)
        c.drawCircle(xm, ym, 18 + 8 * math.sin(t * 9), paint(RED_M, sa))
        c.drawCircle(xm, ym, 40 + 30 * prog(t, DROPW + 0.1, 0.5), paint(RED_M, sa * (1 - prog(t, DROPW + 0.1, 0.5)), stroke=4))
        f = skia.Font(TF_BLACK, 46); s_ = "SHUT DOWN"; w = f.measureText(s_)
        c.drawString(s_, xm + 50, ym + 18, f, paint(RED_M, sa))
    c.restore()


MASCOT = Mascot([(4.8, "present"), (SWIMW - 0.1, "point"), (THICKW, "wow"), (H0 + 0.1, "stop"), (STILLW, "point"),
                 (POCKW - 0.1, "thumbs"), (BACKW, "wow"), (K0 + 0.1, "present"), (NOW, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)


def flash(c, t, t0, d=0.12):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", 0.2 * (1 - u)))


def caption_strike(c, t):
    """the twist: a red marker strike through the boxed "empty." while line 2a is on screen"""
    if not (EMPTYW + 0.22 < t < p0(3) - 0.03): return
    for L in CAPS.layouts:
        for o in L["words"]:
            if abs(o["w"]["t0"] - EMPTYW) < 1e-6:
                u = eout(prog(t, EMPTYW + 0.22, 0.2)); x0, x1 = o["x"] - 14, o["x"] + o["ww"] + 14; y = o["y"] - 26
                c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    if G0 <= t < H0: white_card(c, t)
    else: scene_3d(c, t)
    for cu in CUTS[1:]: flash(c, t, cu)
    vignette(c, False)
    ga = 0.85 + 0.12 * prog(t, K0, 0.5)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 640), paint(shader=linear((0, 0), (0, 640), [col("#05070a", ga), col("#05070a", ga * 0.75), col("#05070a", 0)], [0, 0.6, 1])))
    if t >= CTA0:
        ig_comment_sheet(c, t, CTA0, "Knew that, or no idea?", "No idea", user="leo.frost", y_top=1080)
    if t < CTA0 + 0.1:
        c.save(); c.translate(540, 1920); c.scale(0.72, 0.72); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("hit", 0.0), ("whoosh", 0.05), ("hit", DIEDW + 0.05), ("whoosh", STK0), ("pop", STK0 + 0.15), ("pop", STK0 + 0.3),
          ("pop", STK0 + 0.45), ("whoosh", GRD0), ("pop", GRD0 + 0.12), ("whoosh", D0), ("paper", EMPTYW + 0.22),
          ("ding", EMPTYW + 0.3), ("pop", COLDW), ("pop", 4.8), ("whoosh", E0), ("pop", SWIMW), ("tick", LIQW),
          ("whoosh", F0), ("pop", THICKW), ("tick", SLOWW), ("whoosh", G0), ("tick", NEEDW), ("riser", DROPW - 1.0),
          ("hit", DROPW + 0.1), ("whoosh", H0), ("pop", SHUTW), ("ding", STILLW), ("whoosh", I0), ("pop", POCKW),
          ("pop", HEATW), ("whoosh", J0), ("ding", BACKW + 0.1), ("whoosh", K0), ("pop", KNEWW), ("pop", NOW),
          ("whoosh", CTA0), ("tick", CTA0 + 0.7), ("tick", CTA0 + 0.9), ("pop", CTA0 + 1.3), ("ding", CTA0 + 1.55)]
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
