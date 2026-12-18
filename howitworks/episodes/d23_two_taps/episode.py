"""D23 — Why British sinks have two taps. STYLE BIBLE build (same kit as D22).
Hook = 3 shots by 2.5 s: the two-tap sink running (0-1.0 s) -> exploded labelled LAYER STACK (loft tank / hot cylinder /
hot tap / cold tap / basin / mains pipe, 1.0-1.9 s) -> a grid of 12 two-tap sinks (1.9-2.5 s). Then the camera rises out of
the sink into a dark cut-away of an older house (red strike on "tradition."), the cold path from the street main, the hot
path loft tank -> cylinder -> hot tap, the ONE white UI scene (the water rule card), the signature (one shared spout, murky
tank water running BACK up the mains pipe), the modern home (combi boiler + mixer tap) and the bible ending (two taps vs
mixer -> fake Instagram comment sheet, no loop). Mascot "Bolt" slides up at ~4.8 s. Captions = BibleCaptions.
Voice: free Chatterbox "Liam" (ElevenLabs tools were not available in the 2026-12-19 session).
Sources (checked 2026-12-19): DWI "Water storage tanks and cisterns"; BuzzFeed (2014) "Here's why Britain uses hot and
cold taps"; Victoria Plum "History of taps"; PHCP Pros "British plumbing systems".
"""
import math, sys, os, json, subprocess, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#EF4444"; GREEN = "#22C55E"; PINK = "#FF4FA3"; BLUE = "#3B9BFF"; HOT = "#FF6A3D"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 why do so many british sinks | 1 have two taps? | 2 it's not tradition. | 3 it's the loft. | 4 in older homes,
# 5 the cold tap comes straight from the mains. | 6 hot water starts in a tank in the loft, | 7 then heats up in a cylinder.
# 8 that tank water isn't for drinking, | 9 so rules kept it away from the mains. | 10 one shared spout
# 11 could let tank water flow back | 12 into the drinking water. | 13 new homes heat water on demand,
# 14 so mixer taps are normal now. | 15 two taps: | 16 genius or annoying? | 17 tell me in the comments.
STK0 = 1.0; GRD0 = 1.9; D0 = p0(2) - 0.06; TRADW = kw(2); LOFTW = wt(3, 2); E0 = p0(4) - 0.12; STRW = kw(5); MAINSW = wt(5, 7)
F0 = p0(6) - 0.12; TANKW = kw(6); CYLW = kw(7); G0 = p0(8) - 0.12; NOTW = kw(8); AWAYW = kw(9); H0 = p0(10) - 0.12
SPOUTW = wt(10, 1); FLOWW = kw(11); DRINKW = kw(12); I0 = p0(13) - 0.12; DEMW = kw(13); MIXW = kw(14); J0 = p0(15) - 0.12
GENW = kw(16, 0); ANNW = kw(16, 1); CTA0 = p1(17) + 0.15
CUTS = (0.0, STK0, GRD0, D0, E0, F0, G0, H0, FLOWW - 0.3, I0, MIXW - 0.15, J0)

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
    if t < STK0: return 1.46 - 0.3 * eio(prog(t, 0, STK0)), 540, 1000
    if t < GRD0: return 1.14 + 0.04 * eio(prog(t, STK0, GRD0 - STK0)), 540, 420
    if LOFTW - 0.5 <= t < E0:
        i = max(0, min(max(TRACK), int(round(LOFTW * FPS)))); x, y = TRACK[i]["tank"][:2]
        return 1.0 + 0.35 * eio(prog(t, LOFTW - 0.45, 0.5)), x, y
    if t >= J0: return 1.0 + 0.14 * eio(prog(t, J0, DUR - J0)), 540, 880
    return 1.0, 540, 960


def tr(name, t):
    i = max(0, min(max(TRACK), int(round(t * FPS))))
    x, y = TRACK[i][name][0], TRACK[i][name][1]; s_, cx, cy = zoom(t)
    return cx + (x - cx) * s_, cy + (y - cy) * s_


def draw_shot(c, t):
    img = shot_img(t)
    if img is None: c.drawRect(skia.Rect.MakeWH(W, H), paint("#0E0E10")); return
    s_, cx, cy = zoom(t)
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeXYWH(cx - cx * s_, cy - cy * s_, W * s_, H * s_),
                    skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint())


def ka(t, t0, t1, fi=0.2, fo=0.15): return window(t, t0, t1, fi, fo)


def ring(c, x, y, t, t0, t1, colr="#FFFFFF", r=60):
    a = ka(t, t0, t1, 0.12, 0.12)
    if a <= 0: return
    rr = r + 6 * math.sin(t * 8)
    c.drawCircle(x, y, rr, paint(colr, 0.9 * a, stroke=5))
    u = prog(t, t0, 0.5)
    if u < 1: c.drawCircle(x, y, rr + 60 * eout(u), paint(colr, 0.6 * (1 - u) * a, stroke=4))


def warn_icon(c, x, y, s, a):
    if a <= 0: return
    p = skia.Path(); p.moveTo(x, y - s); p.lineTo(x + s * 1.1, y + s * 0.85); p.lineTo(x - s * 1.1, y + s * 0.85); p.close()
    c.drawPath(p, paint(RED_M, a)); f = skia.Font(TF_BLACK, s * 1.2); w = f.measureText("!")
    c.drawString("!", x - w / 2, y + s * 0.68, f, paint("#FFFFFF", a))


STACK_TXT = [("loft tank", "stored water"), ("hot cylinder", "heats it"), ("hot tap", "tank water"), ("cold tap", "mains water"),
             ("basin", None), ("mains pipe", "from the street")]


def scene_3d(c, t):
    draw_shot(c, t)
    if t < STK0:                                                                     # hero sink: hot | cold
        hx, hy = tr("taph", t); cx_, cy_ = tr("tapc", t)
        a = ka(t, -1, STK0 - 0.02, 0.01, 0.08)
        for txt, x_, y_, lx, colr in (("HOT", hx, hy, hx - 150, HOT), ("COLD", cx_, cy_, cx_ + 150, BLUE)):
            ly = y_ - 130; f = skia.Font(TF_BLACK, 64); w = f.measureText(txt); lx = max(80 + w / 2, min(1000 - w / 2, lx))
            c.drawLine(x_, y_ - 20, lx, ly + 10, paint("#FFFFFF", 0.9 * a, stroke=3)); c.drawCircle(x_, y_ - 20, 7, paint("#FFFFFF", a))
            r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(lx - w / 2 - 24, ly - 62, lx + w / 2 + 24, ly + 22), 16, 16)
            c.drawRRect(r, paint(colr, 0.35 * a, blur=20)); c.drawRRect(r, paint("#111114", 0.9 * a)); c.drawRRect(r, paint(colr, a, stroke=4))
            c.drawString(txt, lx - w / 2, ly, f, paint(colr, a))
    elif t < GRD0:                                                                   # exploded stack, labels alternate L/R
        for k, (nm, sub) in enumerate(STACK_TXT):
            right = k % 2 == 1
            px, py = tr(f"plate{k}" if right else f"plateL{k}", t)
            a = ka(t, STK0 + 0.18 + 0.07 * k, GRD0, 0.12, 0.05)
            lx = px + 90 if right else px - 90
            sb_label(c, nm, px, py, lx, py - 14, a, size=50, pill=True)
    elif t < D0:                                                                     # grid: so many sinks, all two taps
        sb_pill(c, "hot + cold, never mixed", 540, 1250, ka(t, GRD0 + 0.12, D0, 0.12, 0.05), size=44)
    elif t < E0:                                                                     # house: it's the loft
        tx, ty = tr("tank", t)
        if t > LOFTW - 0.15:
            ring(c, tx, ty, t, LOFTW - 0.1, E0, "#FFFFFF", 110)
            sb_label(c, "loft tank", tx - 110, ty + 40, tx - 260, ty + 190, ka(t, LOFTW, E0), size=44, pill=True)
    elif t < F0:                                                                     # cold path: street main -> cold tap
        mx, my = tr("mains_st", t); cx_, cy_ = tr("tapc", t)
        sb_label(c, "cold tap", cx_, cy_, cx_ + 60, cy_ + 190, ka(t, E0 + 0.3, F0), size=50, pill=True)
        sb_label(c, "water main", mx, my, min(960, mx - 60), my + 200, ka(t, STRW - 0.1, F0), size=50, pill=True)
    elif t < G0:                                                                     # hot path: tank -> cylinder -> hot tap
        tx, ty = tr("tank", t); yx, yy = tr("cyl", t); hx, hy = tr("taph", t)
        sb_label(c, "loft tank", tx, ty + 60, min(960, tx + 140), ty + 200, ka(t, TANKW - 0.1, G0), size=50, pill=True)
        sb_label(c, "hot cylinder", yx, yy, max(100, yx + 220), yy + 60, ka(t, CYLW - 0.1, G0), size=50, pill=True)
        sb_label(c, "hot tap", hx, hy, hx + 130, hy - 170, ka(t, CYLW + 0.5, G0), size=50, pill=True)
    elif t < FLOWW - 0.3:                                                            # one shared spout
        mx, my = tr("mix", t)
        sb_label(c, "one shared spout", mx, my, mx + 170, my - 40, ka(t, SPOUTW + 0.15, FLOWW - 0.3), size=44, pill=True)
    elif t < I0:                                                                     # signature: tank water flows back
        bx_, by_ = tr("back_head", t)
        if t > FLOWW:
            c.drawCircle(bx_, by_, 46, paint("#C9A24A", 0.35, blur=18))
            ring(c, bx_, by_, t, FLOWW, I0, RED_M, 56)
        sb_pill(c, "tank water flows back", 540, 1240, ka(t, FLOWW + 0.1, I0), size=44)
        warn_icon(c, min(990, bx_ + 20), by_ - 120, 46, ka(t, DRINKW - 0.05, I0))
        mx, my = tr("mains_st", t)
        sb_label(c, "drinking water", mx, my, min(960, mx - 120), my - 170, ka(t, DRINKW, I0), size=50, pill=True)
    elif t < MIXW - 0.15:                                                            # modern home: combi boiler
        bx_, by_ = tr("boiler", t)
        sb_pill(c, "no loft tank", 540, 640 + 0, ka(t, I0 + 0.35, MIXW - 0.15), size=44)
        sb_label(c, "combi boiler (on demand)", bx_, by_, min(960, bx_ + 140), by_ - 200, ka(t, DEMW + 0.1, MIXW - 0.15), size=50, pill=True)
    elif t < J0:                                                                     # mixer tap
        mx, my = tr("mix", t)
        sb_label(c, "mixer tap", mx, my, mx - 170, my - 90, ka(t, MIXW, J0), size=50, pill=True)
    else:                                                                            # ending: two taps vs mixer
        lx, ly = tr("endL", t); rx, ry = tr("endR", t)
        a = ka(t, J0 + 0.1, DUR + 1)
        sb_pill(c, "two taps", lx, ly + 330, a, size=42); sb_pill(c, "mixer", rx, ry + 330, a, size=42)
        for txt, x_, tw, colr in (("GENIUS", 290, GENW, GREEN), ("ANNOYING", 790, ANNW, PINK)):
            u = eout(prog(t, tw - 0.05, 0.25))
            if u <= 0: continue
            f = skia.Font(TF_BLACK, 64); w = f.measureText(txt); y_ = 600
            c.save(); c.translate(x_, y_); c.scale(0.8 + 0.2 * u, 0.8 + 0.2 * u)
            r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2 - 28, -64, w / 2 + 28, 26), 18, 18)
            c.drawRRect(r, paint(colr, 0.3 * u, blur=24)); c.drawRRect(r, paint("#111114", 0.9 * u)); c.drawRRect(r, paint(colr, u, stroke=4))
            c.drawString(txt, -w / 2, 0, f, paint(colr, u)); c.restore()
        if t > ANNW:
            sb_pill(c, "?", 540, 590, ka(t, ANNW + 0.05, DUR + 1), size=60)


def white_card(c, t):
    """the one white UI scene (bible): flat 'Water rules' card — tank water (not for drinking) | mains (drinking water),
    then a red 'keep apart' divider slides between them"""
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0E0E10"))
    u = eout(prog(t, G0, 0.3)); z = 1.0 + 0.05 * eio(prog(t, G0, H0 - G0))
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    y0 = lerp(660, 610, u)
    card = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(40, y0, W - 40, y0 + 820), 30, 30)
    c.drawRRect(card, paint("#000000", 0.5 * u, blur=30)); c.drawRRect(card, paint("#FAFAFA", u))
    ft = skia.Font(TF_SEMI, 52); fs = skia.Font(TF_MED, 40); fb = skia.Font(TF_SEMI, 44)
    c.drawString("Water rules (older UK homes)", 90, y0 + 95, ft, paint("#111111", u))
    c.drawLine(90, y0 + 130, W - 90, y0 + 130, paint("#E2E2E2", u, stroke=2))
    split = eio(prog(t, AWAYW - 0.1, 0.5))
    for k, (title, sub, colr, ok, tw) in enumerate((("Loft tank water", "not for drinking", "#8A9A6A", False, NOTW - 0.05),
                                                    ("Mains water", "drinking water", BLUE, True, NOTW + 0.6))):
        a_ = u * eout(prog(t, G0 + 0.2 + 0.25 * k, 0.3))
        if a_ <= 0: continue
        x0 = 100 + k * 460 + (-30 if k == 0 else 30) * split; yy = y0 + 200
        box = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, yy, x0 + 420, yy + 520), 24, 24)
        c.drawRRect(box, paint("#F1F1F3", a_)); c.drawRRect(box, paint("#E2E2E6", a_, stroke=2))
        # a little water drop + pipe icon
        cx_, cy_ = x0 + 210, yy + 170
        dp = skia.Path(); dp.moveTo(cx_, cy_ - 90); dp.cubicTo(cx_ + 80, cy_ + 10, cx_ + 70, cy_ + 80, cx_, cy_ + 80)
        dp.cubicTo(cx_ - 70, cy_ + 80, cx_ - 80, cy_ + 10, cx_, cy_ - 90); c.drawPath(dp, paint(colr, a_))
        c.drawLine(x0 + 40, yy + 300, x0 + 380, yy + 300, paint(colr, a_, stroke=22))
        c.drawString(title, x0 + 210 - fb.measureText(title) / 2, yy + 400, fb, paint("#111111", a_))
        c.drawString(sub, x0 + 210 - fs.measureText(sub) / 2, yy + 460, fs, paint("#52525B", a_))
        ma = eout(prog(t, tw, 0.25)) * a_
        if ma > 0:
            mx_, my_ = x0 + 340, yy + 70
            c.drawCircle(mx_, my_, 42 * (0.7 + 0.3 * ma), paint(GREEN if ok else RED_M, ma))
            if ok:
                tk = skia.Path(); tk.moveTo(mx_ - 18, my_); tk.lineTo(mx_ - 4, my_ + 15); tk.lineTo(mx_ + 20, my_ - 14)
                c.drawPath(tk, paint("#FFFFFF", ma, stroke=8))
            else:
                c.drawLine(mx_ - 15, my_ - 15, mx_ + 15, my_ + 15, paint("#FFFFFF", ma, stroke=8))
                c.drawLine(mx_ + 15, my_ - 15, mx_ - 15, my_ + 15, paint("#FFFFFF", ma, stroke=8))
    if split > 0:                                                                    # kept apart
        hh = 520 * split; yy = y0 + 200 + 260
        c.drawLine(540, yy - hh / 2, 540, yy + hh / 2, paint(RED_M, u, stroke=8))
        sb_pill(c, "kept apart", 540, y0 + 790, split * u, size=40)
    c.restore()


MASCOT = Mascot([(4.8, "present"), (MAINSW - 0.1, "point"), (TANKW - 0.1, "point"), (CYLW + 0.1, "wow"), (H0 + 0.1, "present"),
                 (FLOWW, "stop"), (DEMW - 0.1, "present"), (MIXW, "thumbs"), (J0 + 0.1, "present"), (GENW, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)


def flash(c, t, t0, d=0.12):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", 0.2 * (1 - u)))


def caption_strike(c, t):
    """the twist: a red marker strike through the boxed "tradition." while line 2a is on screen"""
    if not (TRADW + 0.22 < t < p0(3) - 0.03): return
    for L in CAPS.layouts:
        for o in L["words"]:
            if abs(o["w"]["t0"] - TRADW) < 1e-6:
                u = eout(prog(t, TRADW + 0.22, 0.2)); x0, x1 = o["x"] - 14, o["x"] + o["ww"] + 14; y = o["y"] - 26
                c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    if G0 <= t < H0: white_card(c, t)
    else: scene_3d(c, t)
    for cu in CUTS[1:]: flash(c, t, cu)
    vignette(c, False)
    ga = 0.85
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 640), paint(shader=linear((0, 0), (0, 640), [col("#05070a", ga), col("#05070a", ga * 0.75), col("#05070a", 0)], [0, 0.6, 1])))
    if t >= CTA0:
        ytop = 1080
        u = eout(prog(t, CTA0, 0.4)); sheet_y = lerp(H + 40, ytop, u)
        ig_comment_sheet(c, t, CTA0, "Two taps: genius or annoying?", "Genius", user="sam.plumbs", y_top=ytop)
    if not (G0 <= t < H0) and t < CTA0 + 0.1:
        c.save(); c.translate(540, 1920); c.scale(0.72, 0.72); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("hit", 0.0), ("whoosh", 0.05), ("whoosh", STK0), ("pop", STK0 + 0.25), ("pop", STK0 + 0.46), ("pop", STK0 + 0.67),
          ("whoosh", GRD0), ("pop", GRD0 + 0.15), ("whoosh", D0), ("paper", TRADW + 0.22), ("ding", LOFTW), ("pop", 4.8),
          ("whoosh", E0), ("tick", STRW), ("ding", MAINSW), ("whoosh", F0), ("pop", TANKW), ("ding", CYLW), ("whoosh", G0),
          ("pop", NOTW), ("pop", NOTW + 0.6), ("tick", AWAYW), ("whoosh", H0), ("pop", SPOUTW + 0.15), ("riser", FLOWW - 1.0),
          ("hit", FLOWW), ("hit", DRINKW), ("whoosh", I0), ("pop", DEMW + 0.1), ("whoosh", MIXW - 0.15), ("ding", MIXW),
          ("whoosh", J0), ("pop", GENW), ("pop", ANNW), ("whoosh", CTA0), ("tick", CTA0 + 0.7), ("tick", CTA0 + 0.9),
          ("pop", CTA0 + 1.3), ("ding", CTA0 + 1.55)]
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
