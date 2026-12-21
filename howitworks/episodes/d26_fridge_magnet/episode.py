"""D26 — Why magnets stick to fridges. STYLE BIBLE build (same kit as D22-D25).
Hook = 3 shots by 3.1 s: the red horseshoe magnet flies in and SNAPS onto a white fridge door (0-1.05 s) -> the same magnet
touches a soda can and slides off (1.05-2.2 s) -> low close-up as it drops onto the counter (2.2-3.1 s). Twist: exploded
labelled door stack (paint / steel / foam / plastic liner) with a red strike on "metal."; the steel plate lifts out with tiny
arrows on "magnets". Inside the steel: Voronoi grains, each with a glowing arrow pointing at random (magnetic zones), they
cancel out (NOT A MAGNET), the magnet comes down and the arrows FLIP in a wave (signature: LINED UP), the slab glows and the
magnet is yanked down (CLICK). The ONE white UI scene: steel vs aluminium card. The can again: the magnet slides off. Ending:
a fridge covered in magnets, YES / NO -> fake Instagram comment sheet (bible ending, no loop).
Mascot "Bolt" (small, right corner) from ~5.3 s. Captions = BibleCaptions. Voice: free Chatterbox "Liam" (owner 2026-12-20).
Sources (checked 2026-12-22): HowStuffWorks "How Magnets Work"; Hunker "Why do magnets stick to refrigerators?";
UIUC Physics Van Q&A 440 ("Non-sticky magnets"); Scientific American "Why don't magnets work on some stainless steels?".
"""
import math, sys, os, json, subprocess, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#EF4444"; GREEN = "#22C55E"; PINK = "#FF4FA3"; BLUE = "#3B9BFF"; CYAN = "#22D3EE"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: see shot.py
SNAP = 0.32; B0 = p0(1) - 0.08; B2 = B0 + 1.15; C0 = p0(2) - 0.08; METALW = kw(2); STEELW = wt(3, 1); MAGW = kw(3)
D0 = p0(4) - 0.1; ZONW = kw(5); RANDW = wt(5, 5); E0 = p0(6) - 0.1; CANW = kw(6); NOTW = wt(7, 3); F0 = p0(8) - 0.1
FLIPW = kw(9); LINEW = wt(9, 5); G0 = p0(10) - 0.1; TOOW = kw(10); PULLW = kw(11); H0 = p0(12) - 0.12; ALUW = kw(12)
NOZW = wt(13, 1); I0 = p0(14) - 0.1; SLIDEW = kw(14); J0 = p0(15) - 0.02; YESW = kw(16, 0); NOW = YESW + 0.25; CTA0 = p1(17) + 0.15
CUTS = (0.0, B0, B2, C0, D0, E0, F0, G0, H0, I0, J0)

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
    if t < B0: return 1.0 + 0.06 * eio(prog(t, 0, B0)), 560, 1000
    if E0 <= t < F0: return 1.0 + 0.05 * eio(prog(t, E0, F0 - E0)), 540, 1050
    if t >= J0: return 1.0 + 0.05 * eio(prog(t, J0, DUR - J0)), 540, 900
    return 1.0, 540, 960


def shift(t):
    """ending: slide the shot up as the comment sheet rises so the magnets stay visible above it"""
    if C0 <= t < D0: return 90.0
    if F0 <= t < G0: return 200.0
    if G0 <= t < H0: return 120.0
    return -300 * eio(prog(t, CTA0 - 0.05, 0.45)) if t >= J0 else 0.0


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


def arrow(c, x0, y0, x1, y1, colr, a, w=8, head=26):
    if a <= 0: return
    c.drawLine(x0, y0, x1, y1, paint(colr, a, stroke=w))
    ang = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        c.drawLine(x1, y1, x1 - head * math.cos(ang + s * 0.5), y1 - head * math.sin(ang + s * 0.5), paint(colr, a, stroke=w))


STACK_TXT = ["paint", "steel", "foam", "plastic liner"]
LENS_ANG = [0.4, 2.6, -1.7, 1.2, -0.5, 3.0, -2.4, 0.9, 2.0, -1.1, 2.4, -0.2, 1.6, -2.9]


def lens(c, t, px, py, a):
    """magnifier on the steel plate: inside, tiny arrow-magnets pointing every which way (preview of the zones)"""
    if a <= 0: return
    cx_, cy_, r = 700, 1300, 210 * (0.8 + 0.2 * eout(a))
    c.drawLine(px, py, cx_ - r * 0.7, cy_ - r * 0.7, paint("#FFFFFF", 0.9 * a, stroke=3)); c.drawCircle(px, py, 6, paint("#FFFFFF", a))
    c.drawCircle(cx_, cy_, r + 14, paint(CYAN, 0.35 * a, blur=26))
    c.save(); pth = skia.Path(); pth.addCircle(cx_, cy_, r); c.clipPath(pth, doAntiAlias=True)
    c.drawCircle(cx_, cy_, r, paint("#1A1F27", a))
    k = 0
    for j in range(-2, 3):
        for i in range(-2, 3):
            x = cx_ + i * 96 + (48 if j % 2 else 0); y = cy_ + j * 84
            if (x - cx_) ** 2 + (y - cy_) ** 2 > (r + 40) ** 2: continue
            c.drawCircle(x, y, 40, paint("#3A414C", a)); c.drawCircle(x, y, 40, paint("#0B0E12", a, stroke=4))
            ang = LENS_ANG[k % len(LENS_ANG)] + 0.25 * math.sin(t * 3 + k); k += 1
            arrow(c, x - 26 * math.cos(ang), y - 26 * math.sin(ang), x + 26 * math.cos(ang), y + 26 * math.sin(ang), CYAN, a, w=6, head=14)
    c.restore()
    c.drawCircle(cx_, cy_, r, paint("#FFFFFF", a, stroke=6))
    sb_pill(c, "tiny magnets", cx_, cy_ + r + 70, a, size=46)


def scene_3d(c, t):
    draw_shot(c, t)
    if t < B0:                                                                       # hook A: the snap
        if t > SNAP - 0.02:
            mx, my = tr("magtip", t); u = prog(t, SNAP - 0.02, 0.4)
            for k in range(2):
                uu = clamp(u * 1.3 - 0.3 * k)
                if 0 < uu < 1: c.drawCircle(mx, my, 40 + 150 * eout(uu), paint("#FFFFFF", 0.7 * (1 - uu), stroke=6))
        return
    if t < C0:                                                                       # hook B: slides off the can
        mx, my = tr("mag", t)
        arrow(c, mx - 120, my - 40, mx - 120, my + 110, "#FFFFFF", ka(t, B0 + 0.25, B2, 0.1, 0.12))
        return
    if t < D0:                                                                       # exploded door stack
        for k, nm in enumerate(STACK_TXT):
            right = k % 2 == 0
            px, py = tr(f"plateR{k}" if right else f"plateL{k}", t)
            a = ka(t, C0 + 0.08 + 0.07 * k, D0, 0.1, 0.05)
            lx = px + 110 if right else px - 110
            sb_label(c, nm, px, py, lx, py - 40, a * (1.0 if (k == 1 or t < METALW + 0.3) else 0.4), size=58 if nm == "steel" else 46, pill=True)
        sx, sy = tr("plateF1", t)
        ring(c, sx, sy - 40, t, STEELW - 0.05, MAGW - 0.3, CYAN, 70)
        lens(c, t, sx, sy - 30, ka(t, MAGW - 0.35, D0, 0.25, 0.05))
        return
    if t < E0:                                                                       # inside the steel: zones
        gx, gy = tr("g1", t)
        sb_label(c, "1 magnetic zone", gx, gy, gx + 80, gy - 220, ka(t, ZONW - 0.1, E0), size=50, pill=True)
        tag(c, "ALL RANDOM", 540, 1460, CYAN, ka(t, RANDW - 0.15, E0, 0.15, 0.1), size=60)
        return
    if t < F0:                                                                       # they cancel out
        tag(c, "CANCEL OUT", 540, 1450, CYAN, ka(t, CANW - 0.08, NOTW - 0.1, 0.15, 0.12), size=66)
        tag(c, "NOT A MAGNET", 540, 1450, RED_M, ka(t, NOTW - 0.05, F0, 0.15, 0.05), size=66)
        return
    if t < G0:                                                                       # the flip (signature)
        mx, my = tr("mag", t)
        sb_label(c, "magnet", mx, my + 30, mx + 230, my - 40, ka(t, F0 + 0.3, FLIPW - 0.1), size=50, pill=True)
        tag(c, "LINED UP", 540, 1460, "#FFFFFF", ka(t, LINEW - 0.2, G0, 0.15, 0.05), size=70)
        return
    if t < H0:                                                                       # door is a magnet too: pull
        tag(c, "MAGNET TOO", 540, 1460, RED_M, ka(t, TOOW - 0.1, PULLW - 0.05, 0.15, 0.1), size=66)
        mx, my = tr("magtip", t)
        a = ka(t, PULLW - 0.05, H0, 0.1, 0.1)
        for dx in (-200, 200):
            arrow(c, mx + dx, my - 210, mx + dx, my - 40, "#FFFFFF", a)
        tag(c, "CLICK", 540, 1460, "#FFFFFF", a, size=74)
        return
    if t < J0:                                                                       # the can again: slides off
        mx, my = tr("mag", t)
        arrow(c, mx - 130, my - 30, mx - 130, my + 130, "#FFFFFF", ka(t, SLIDEW - 0.4, SLIDEW + 0.35, 0.12, 0.12))
        pass
        return
    dx_, dy_ = tr("fdoor", t)
    sb_label(c, "stainless steel", dx_, dy_, dx_ + 60, dy_ + 230, ka(t, J0 + 0.15, CTA0 - 0.1, 0.2, 0.15), size=50, pill=True)
    for txt, x_, tw, colr in (("YES", 300, YESW, GREEN), ("NO", 780, NOW, PINK)):    # ending: yes / no
        tag(c, txt, x_, 600, colr, eout(prog(t, tw - 0.05, 0.25)) * (1 - prog(t, CTA0 - 0.1, 0.25)), size=80)


def zone_grid(c, x0, y0, t, mode, a):
    """a 4 x 3 grid of little zone cells: mode 'steel' = arrows that swing into line, 'alu' = empty cells"""
    rnd = [0.3, 2.4, -1.9, 1.1, -0.6, 2.9, -2.6, 0.9, 1.8, -1.2, 2.2, -0.2]
    for k in range(12):
        i, j = k % 4, k // 4; cx_ = x0 + i * 96; cy_ = y0 + j * 96
        r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx_ - 42, cy_ - 42, 84, 84), 14, 14)
        c.drawRRect(r, paint("#E4E4E7" if mode == "steel" else "#EDEDF0", a)); c.drawRRect(r, paint("#C9C9CF", a, stroke=2))
        if mode == "steel":
            u = 1.0
            ang = rnd[k] * (1 - u) + 0.15 * math.sin(t * 3 + k) * (1 - u)
            x1, y1 = cx_ + 28 * math.cos(ang), cy_ + 28 * math.sin(ang)
            arrow(c, cx_ - 28 * math.cos(ang), cy_ - 28 * math.sin(ang), x1, y1, BLUE, a, w=6, head=15)


def white_card(c, t):
    """the one white UI scene: steel vs aluminium. Left 'Fridge door / STEEL' zones swing into line + 'zones flip';
    right 'Soda can / ALUMINUM' empty cells + 'no zones' with a red X on 'no zones'."""
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0E0E10"))
    z = 0.97 + 0.03 * eout(prog(t, H0, 0.25)) + 0.05 * eio(prog(t, H0 + 0.25, I0 - H0 - 0.25))
    c.save(); c.translate(540, 1080); c.scale(z, z); c.translate(-540, -1080)
    y0 = 560
    card = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(50, y0, W - 50, y0 + 960), 30, 30)
    c.drawRRect(card, paint("#000000", 0.5, blur=30)); c.drawRRect(card, paint("#FAFAFA"))
    ft = skia.Font(TF_SEMI, 60); fs = skia.Font(TF_MED, 44); fb = skia.Font(TF_BOLD, 56)
    c.drawString("Steel vs aluminum", 100, y0 + 100, ft, paint("#111111"))
    c.drawLine(100, y0 + 135, W - 100, y0 + 135, paint("#E2E2E2", 1, stroke=2))
    c.drawLine(540, y0 + 170, 540, y0 + 800, paint("#E2E2E2", 1, stroke=2))
    for k, (who, mat_, mode, ok_txt, colr) in enumerate((("Fridge door", "STEEL", "steel", "zones flip", GREEN),
                                                         ("Soda can", "ALUMINUM", "alu", "no zones", RED_M))):
        x0 = 100 + k * 460
        c.drawString(who, x0, y0 + 210, fs, paint("#52525B"))
        c.drawString(mat_, x0, y0 + 270, fb, paint("#111111"))
        a = 0.5 if k == 0 else eout(prog(t, H0 + 0.1, 0.3))
        zone_grid(c, x0 + 42, y0 + 360, t, mode, a)
        ra = (0.5 * eout(prog(t, H0 + 0.1, 0.3))) if k == 0 else eout(prog(t, NOZW - 0.1, 0.3))
        if ra > 0:
            c.drawString(ok_txt, x0, y0 + 700, fb, paint(colr, ra))
            if k == 0:
                c.drawString("✓", x0 + fb.measureText(ok_txt) + 18, y0 + 700, fb, paint(colr, ra))
            else:
                cx_, cy_ = x0 + 186, y0 + 456
                for s in (-1, 1):
                    u = eout(prog(t, NOZW + (0.1 if s > 0 else 0.0), 0.2))
                    c.drawLine(cx_ - 150, cy_ - 150 * s, lerp(cx_ - 150, cx_ + 150, u), lerp(cy_ - 150 * s, cy_ + 150 * s, u), paint(RED_M, 0.9, stroke=14))
        st = eout(prog(t, (H0 + 0.35) if k == 0 else (NOZW + 0.25), 0.25))
        if st > 0:
            txt_ = "STICKS" if k == 0 else "NO GRIP"; fS = skia.Font(TF_BLACK, 58); w_ = fS.measureText(txt_)
            c.save(); c.translate(x0 + 186, y0 + 850); c.rotate(-6); s2 = 1.25 - 0.25 * st; c.scale(s2, s2)
            rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w_ / 2 - 22, -60, w_ / 2 + 22, 22), 10, 10)
            c.drawRRect(rr, paint(colr, st, stroke=7)); c.drawString(txt_, -w_ / 2, 0, fS, paint(colr, st)); c.restore()
    c.restore()


MASCOT = Mascot([(5.3, "present"), (ZONW, "point"), (CANW, "stop"), (FLIPW, "wow"), (PULLW, "thumbs"),
                 (I0 + 0.1, "point"), (J0 + 0.1, "thumbs"), (NOW, "wave")], hide=CTA0 - 0.35)
CAPS = BibleCaptions(P, DUR, end=DUR + 1)


def flash(c, t, t0, d=0.12, a=0.2):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", a * (1 - u)))


def caption_strike(c, t):
    """the twist: a red marker strike through the boxed "metal." while line 2a is on screen"""
    if not (METALW + 0.22 < t < p0(3) - 0.03): return
    for L in CAPS.layouts:
        for o in L["words"]:
            if abs(o["w"]["t0"] - METALW) < 1e-6:
                u = eout(prog(t, METALW + 0.22, 0.2)); x0, x1 = o["x"] - 14, o["x"] + o["ww"] + 14; y = o["y"] - 26
                c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    if H0 <= t < I0: white_card(c, t)
    else: scene_3d(c, t)
    for cu in CUTS[1:]: flash(c, t, cu)
    flash(c, t, SNAP, 0.15, 0.35); flash(c, t, PULLW, 0.15, 0.3)
    vignette(c, False)
    ga = (0.97 if t < B0 else 0.85) + (0.12 * prog(t, J0, 0.5) if t >= J0 else 0.0)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 640), paint(shader=linear((0, 0), (0, 640), [col("#05070a", ga), col("#05070a", ga * 0.75), col("#05070a", 0)], [0, 0.6, 1])))
    if t >= CTA0:
        ig_comment_sheet(c, t, CTA0, "Stainless fridge: will it stick?", "Not on mine!", user="fridge.gallery", y_top=900)
    if t < CTA0 + 0.1:
        c.save(); c.translate(540 + 330, 1920); c.scale(0.6, 0.6); c.translate(-540, -1920); MASCOT.draw(c, t); c.restore()
    CAPS.draw(c, t)
    caption_strike(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("whoosh", 0.0), ("hit", SNAP), ("pop", SNAP + 0.05), ("whoosh", B0), ("tick", B0 + 0.3), ("whoosh", B2), ("pop", B2 + 0.3),
          ("whoosh", C0), ("pop", C0 + 0.1), ("pop", C0 + 0.2), ("pop", C0 + 0.3), ("paper", METALW + 0.22), ("ding", MAGW),
          ("pop", 5.3), ("whoosh", D0), ("ding", ZONW), ("tick", RANDW), ("whoosh", E0), ("pop", CANW), ("hit", NOTW),
          ("whoosh", F0), ("riser", FLIPW - 1.0), ("ding", FLIPW + 0.2), ("whoosh", G0), ("pop", TOOW), ("hit", PULLW),
          ("whoosh", H0), ("tick", ALUW), ("paper", NOZW), ("whoosh", I0), ("tick", SLIDEW), ("whoosh", J0), ("pop", YESW),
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
        tt = fi / FPS; near_cut = any(abs(tt - cu) < 1.5 / FPS for cu in CUTS + tuple(p['t0'] - 0.03 for p in P))
        pr.stdin.write(motion_blur_frame(frame, tt, n=1 if near_cut else int(os.environ.get("HIW_MB", "3"))).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.rename(tmp, out)
