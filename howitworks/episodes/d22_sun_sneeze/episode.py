"""D22 — Why sunlight makes you sneeze. STYLE BIBLE build (owner 2026-12-15: replicate speedy_devv 1:1, see STYLE_BIBLE.md).
Hook = 3 shots in 3 s: porcelain head mid-sneeze in blazing sun (0-1.2 s) -> exploded labelled LAYER STACK (sunlight / eye /
eye nerve / sneeze nerve / brain / nose, 1.2-2.4 s) -> a crowd where some heads sneeze (2.4-4.3 s). Then the head opens into a
cut-away (crossed wires), eye macro (pupil shrinks), nerves side by side + sparks (spills over), white diagram card (runs in
families), 3D 1-in-4 grid, sunglasses, and the bible ending: a fake Instagram comment sheet (no loop). Mascot "Bolt" (ours)
slides up at ~5 s and reacts per beat. Captions = BibleCaptions. Voice: the ONE paid ElevenLabs take (Mark), padded to 30 s.
Sources (checked 2026-12-15): Cleveland Clinic (18-35 %, dominant trait, sunglasses); PBS NewsHour (10-35 %, crossed
trigeminal/optic signals, the optic nerve constricts the pupils); Scientific American (crossed wires, harmless); Healthline.
"""
import math, sys, os, json, subprocess, random, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#EF4444"; OPT = "#39B8FF"; TRI = "#FF7A1F"; SUNC = "#FFB347"; GREEN = "#22C55E"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 step into bright sun | 1 and some people sneeze | 2 every time | 3 it's not allergies | 4 it's crossed wires
# 5 bright light sends a signal along your eye nerve | 6 that makes your pupils shrink | 7 right next to that nerve
# 8 runs the one that triggers sneezes | 9 in some people | 10 the light signal spills over | 11 and the sneeze fires
# 12 it runs in families | 13 one parent can pass it on | 14 about one in four people have it | 15 and it's harmless
# 16 want to stop it? | 17 sunglasses
SNZ0 = 0.08; SNZ1 = kw(1) + 0.12; SNZ2 = wt(2, 1) + 0.05; L2 = p0(3); ALLW = kw(3); CROSSW = kw(4)
B0 = p0(5) - 0.14; EYEW = wt(5, 7); SHRINKW = kw(6, 1); C0 = p0(7) - 0.14; NEXTW = wt(7, 1); TRIGW = kw(8)
D0 = p0(9) - 0.14; SPILLW = kw(10); FIREW = kw(11); INS0 = p0(12) - 0.12; PARW = wt(13, 1); PASSW = wt(13, 3)
INS1 = p0(14) - 0.12; FOURW = kw(14, 2); HARMW = kw(15); G0 = p0(16) - 0.14; STOPW = wt(16, 2); GLASSW = kw(17)
STK0 = 1.2; CRW0 = 2.38; HEAD1 = p1(2) + 0.02; CTA0 = p1(17) + 0.15
CUTS = (0.0, STK0, CRW0, HEAD1, B0, C0, D0, INS0, INS1, G0)

# ---------------- Blender frames ----------------
SHOT = f"{D}/shot"
TRACK = {int(k): v for k, v in json.load(open(f"{SHOT}/track.json")).items()}
_AVAIL = sorted(int(f[:4]) for f in os.listdir(SHOT) if f[:4].isdigit() and f.endswith(".png"))
_CACHE = {}


def shot_img(t):
    i = int(round(t * FPS))
    if not _AVAIL: return None
    seg0 = max([c for c in CUTS if c <= t + 1e-6], default=0.0); seg1 = min([c for c in CUTS if c > t + 1e-6], default=DUR + 1)
    k = bisect.bisect_left(_AVAIL, i)
    cands = [_AVAIL[j] for j in range(max(0, k - 3), min(len(_AVAIL), k + 3)) if seg0 - 0.02 <= _AVAIL[j] / FPS < seg1]
    if not cands: cands = [_AVAIL[j] for j in (k - 1, k) if 0 <= j < len(_AVAIL)]
    i = min(cands, key=lambda a: abs(a - i))
    if i not in _CACHE:
        if len(_CACHE) > 4: _CACHE.pop(next(iter(_CACHE)))
        _CACHE[i] = skia.Image.open(f"{SHOT}/{i:04d}.png")
    return _CACHE[i]


def xf(t):
    """per-shot 2D framing fix (scale, centre x, centre y, drop): keep subjects in the middle band, clear of the
    caption band above and the mascot zone below"""
    if STK0 <= t < CRW0: return 1.0, 540, 960, 170
    if CRW0 <= t < HEAD1: return 0.9, 540, 900, 110
    if INS1 <= t < G0: return 0.8, 540, 700, 120
    return 1.0, 540, 960, 0


def tr(name, t):
    i = max(0, min(max(TRACK), int(round(t * FPS))))
    x, y = TRACK[i][name][:2]
    s_, cx, cy, dy = xf(t)
    return cx + (x - cx) * s_, cy + (y - cy) * s_ + dy


def draw_shot(c, t):
    img = shot_img(t)
    if img is None: c.drawRect(skia.Rect.MakeWH(W, H), paint("#0E0E10")); return
    s_, cx, cy, dy = xf(t)
    if dy or s_ != 1.0:                             # seamless fill: the same shot, blurred and stretched, underneath
        bp = skia.Paint(); bp.setImageFilter(skia.ImageFilters.Blur(40, 40))
        c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeLTRB(-80, -80, W + 80, H + 80),
                        skia.SamplingOptions(), bp)
    if s_ != 1.0:                                   # feathered edges so the scaled shot melts into its blurred copy
        c.saveLayer(skia.Rect.MakeWH(W, H), skia.Paint())
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()),
                    skia.Rect.MakeXYWH(cx - cx * s_, cy - cy * s_ + dy, W * s_, H * s_),
                    skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint())
    if s_ != 1.0:
        x0, y0 = cx - cx * s_, cy - cy * s_ + dy; x1, y1 = x0 + W * s_, y0 + H * s_; fe = 110
        for p1, p2 in (((x0, 0), (x1, 0)), ((0, y0), (0, y1))):
            fr = fe / max(1.0, abs(p2[0] - p1[0]) + abs(p2[1] - p1[1]))
            m = paint(shader=linear(p1, p2, [col("#000000", 0), col("#000000", 1), col("#000000", 1), col("#000000", 0)], [0, fr, 1 - fr, 1]))
            m.setBlendMode(skia.BlendMode.kDstIn); c.drawRect(skia.Rect.MakeWH(W, H), m)
        c.restore()


def burst(c, x, y, t, t0, colr="#ffffff", n=10, r0=40, r1=170):
    u = prog(t, t0, 0.45)
    if u <= 0 or u >= 1: return
    for k in range(n):
        an = k / n * 6.283 + 0.3
        a0, a1 = lerp(r0, r1, eout(u) * 0.55), lerp(r0, r1, eout(u))
        c.drawLine(x + math.cos(an) * a0, y + math.sin(an) * a0, x + math.cos(an) * a1, y + math.sin(an) * a1, paint(colr, 0.9 * (1 - u), stroke=8))


def ka(t, t0, t1, fi=0.2, fo=0.15):
    """appear/hold/disappear alpha for an overlay"""
    return window(t, t0, t1, fi, fo)


def sun_glow(c, t, amt):
    """warm sun bloom + a blazing disc with slowly turning rays in the top-right (outside the caption band)"""
    if amt <= 0: return
    sx_, sy_ = 940, 640
    c.drawCircle(sx_, sy_, 700, paint(shader=radial(sx_, sy_, 700, [col(SUNC, 0.34 * amt), col(SUNC, 0.1 * amt), col(SUNC, 0)], [0, 0.45, 1])))
    for k in range(14):
        an = k / 14 * 6.283 + t * 0.25; ln = 230 + 80 * math.sin(k * 1.7 + t * 2)
        c.drawLine(sx_ + math.cos(an) * 100, sy_ + math.sin(an) * 100, sx_ + math.cos(an) * ln, sy_ + math.sin(an) * ln,
                   paint("#FFE9B0", 0.3 * amt, stroke=9, blur=6))
    c.drawCircle(sx_, sy_, 130, paint("#FFD27A", 0.4 * amt, blur=36)); c.drawCircle(sx_, sy_, 74, paint("#FFF6DC", 0.95 * amt, blur=4))


def sun_amt(t):
    if t < INS0: return 1.0
    if t >= G0: return 1.0 - 0.6 * eio(prog(t, GLASSW + 0.1, 0.5))
    return 0.0


# ---------------- scenes ----------------
STACK_TXT = [("sunlight", None), ("eye", "pupil"), ("eye nerve", "optic nerve"), ("sneeze nerve", "trigeminal nerve"),
             ("brain", "brainstem"), ("nose", "achoo")]


def scene_3d(c, t):
    draw_shot(c, t)
    if t < STK0 or HEAD1 <= t < INS0 or t >= G0:
        sun_glow(c, t, sun_amt(t))
    if t < STK0:                                                                     # hero: mid-sneeze in blazing sun
        nx, ny = tr("nose", t)
        sb_pill(c, "achoo!", min(900, nx + 170), ny - 60, ka(t, -1, STK0 - 0.05, 0.01, 0.1), size=44)
    elif t < CRW0:                                                                   # exploded layer stack, labels alternate L/R
        for k, (nm, sub) in enumerate(STACK_TXT):
            px, py = tr(f"plate{k}", t); right = k % 2 == 1
            a = ka(t, STK0 + 0.22 + 0.06 * k, CRW0, 0.12, 0.05)
            lx = (px + 110) if right else (px - 110)
            sb_label(c, nm, px, py, max(110, min(970, lx)), py - 18, a, size=44, sub=sub, mono=False, pill=True)
    elif t < HEAD1:                                                                  # crowd: some people sneeze, every time
        for gk, ts in ((1, CRW0 + 0.15), (6, CRW0 + 0.27), (8, CRW0 + 0.39)):
            gx, gy = tr(f"grid{gk}", t)
            for t_ in (ts, SNZ2 + 0.1 * [1, 6, 8].index(gk)):
                sb_pill(c, "achoo!", gx, gy - 30, ka(t, t_, t_ + 0.55, 0.06, 0.12), size=34)
    elif t < B0:                                                                     # head opens: crossed wires
        cx_, cy_ = tr("cross", t); ox, oy = tr("optic", t); tx, ty = tr("trigem", t)
        a = ka(t, L2 + 0.55, B0)
        sb_label(c, "eye nerve", ox, oy, max(110, ox - 170), oy - 90, a, size=42, pill=True)
        sb_label(c, "sneeze nerve", tx, ty, min(960, tx + 150), ty + 110, a, size=42, pill=True)
        if t > CROSSW - 0.1:
            c.drawCircle(cx_, cy_, 70 + 6 * math.sin(t * 8), paint("#FFFFFF", 0.85 * ka(t, CROSSW - 0.1, B0), stroke=4))
            sb_pill(c, "crossed wires", cx_, cy_ + 150, ka(t, CROSSW + 0.05, B0), size=40)
    elif t < C0:                                                                     # the eye: pupil shrinks
        ex, ey = tr("eye", t); ox, oy = tr("optic", t)
        sb_label(c, "eye nerve", ox, oy, max(110, ox - 120), oy + 160, ka(t, EYEW - 0.1, C0), size=42, sub="optic nerve", pill=True)
        sb_label(c, "pupil", ex, ey, min(960, ex + 200), ey - 170, ka(t, B0 + 0.3, C0), size=42, pill=True)
        sb_pill(c, "shrinks in bright light", 540, 1180, ka(t, SHRINKW - 0.05, C0), size=40)
    elif t < D0:                                                                     # the two nerves side by side
        ox, oy = tr("optic", t); tx, ty = tr("trigem", t)
        sb_label(c, "eye nerve", ox, oy, max(110, ox - 160), oy - 120, ka(t, C0 + 0.15, D0), size=42, sub="optic nerve", pill=True)
        sb_label(c, "sneeze nerve", tx, ty, min(960, tx + 140), ty + 140, ka(t, TRIGW - 0.1, D0), size=42, sub="trigeminal nerve", pill=True)
    elif t < INS0:                                                                   # spills over -> the sneeze fires
        cx_, cy_ = tr("cross", t)
        if t < FIREW - 0.25:
            c.drawCircle(cx_, cy_, 80 + 8 * math.sin(t * 9), paint("#FFFFFF", 0.85 * ka(t, D0 + 0.2, FIREW - 0.3), stroke=4))
            ox, oy = tr("optic", t); tx, ty = tr("trigem", t)
            for k in range(3):                                  # pulses: eye nerve -> crossing -> sneeze nerve
                u = ((t - SPILLW + 0.1) * 1.1 + k / 3) % 1.0
                if t < SPILLW - 0.1: break
                px_, py_ = (lerp(ox, cx_, u * 2), lerp(oy, cy_, u * 2)) if u < 0.5 else (lerp(cx_, tx, u * 2 - 1), lerp(cy_, ty, u * 2 - 1))
                colr_ = OPT if u < 0.5 else TRI
                c.drawCircle(px_, py_, 34, paint(colr_, 0.35, blur=14)); c.drawCircle(px_, py_, 13, paint("#FFFFFF"))
            burst(c, cx_, cy_, t, SPILLW + 0.05, "#FFFFFF", n=12, r0=60, r1=190)
            sb_pill(c, "signal spills over", cx_, cy_ + 170, ka(t, SPILLW - 0.05, FIREW - 0.3), size=40)
        nx, ny = tr("nose", t)
        sb_pill(c, "achoo!", min(880, nx + 150), ny - 40, ka(t, FIREW + 0.05, INS0 - 0.05, 0.06, 0.12), size=48)
    elif INS1 <= t < G0:                                                             # about 1 in 4 + harmless
        sb_big_number(c, "about 1 in 4", 540, 650, prog(t, FOURW, 0.3) * (1 - prog(t, HARMW - 0.12, 0.12)), size=110, colr="#F2F2F2")
        if t > HARMW - 0.05:
            u = ka(t, HARMW - 0.05, G0 + 0.2)
            c.drawCircle(400, 618, 34, paint(GREEN, u)); tk = skia.Path(); tk.moveTo(384, 618); tk.lineTo(397, 632); tk.lineTo(418, 604)
            c.drawPath(tk, paint("#FFFFFF", u, stroke=6)); sb_pill(c, "harmless", 450, 640, u, size=60, anchor="left")
    if t >= G0:                                                                      # sunglasses
        gx, gy = tr("glasses", t)
        sb_label(c, "sunglasses", gx, gy, min(960, gx + 170), max(700, gy + 220), ka(t, GLASSW + 0.1, CTA0 + 2.0), size=42, pill=True)
        sb_pill(c, "light blocked: no sneeze", 540, 1160, ka(t, GLASSW + 0.45, CTA0 + 0.2), size=40)


def white_card(c, t):
    """the one white UI scene (bible): a big flat web-diagram card; the tree draws itself, parent then children light up"""
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0E0E10"))
    u = eout(prog(t, INS0, 0.3)); z = 1.0 + 0.05 * eio(prog(t, INS0, INS1 - INS0))
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    y0 = lerp(640, 600, u)
    card = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(40, y0, W - 40, y0 + 820), 30, 30)
    c.drawRRect(card, paint("#000000", 0.5 * u, blur=30)); c.drawRRect(card, paint("#FAFAFA", u))
    ft = skia.Font(TF_SEMI, 52); fs = skia.Font(TF_MED, 40)
    c.drawString("Runs in families", 90, y0 + 95, ft, paint("#111111", u))
    c.drawLine(90, y0 + 130, W - 90, y0 + 130, paint("#E2E2E2", u, stroke=2))
    lit_p = t >= PARW - 0.05
    def node(x, y, r, lit, label, a_):
        c.drawCircle(x, y, r, paint("#F2994A" if lit else "#D4D4D8", a_)); c.drawCircle(x, y, r, paint("#111111", 0.15 * a_, stroke=3))
        if lit: c.drawCircle(x, y, r + 14, paint("#F2994A", 0.35 * a_, stroke=6))
        c.drawString(label, x - fs.measureText(label) / 2, y + r + 52, fs, paint("#3F3F46", a_))
    l1 = eout(prog(t, INS0 + 0.25, 0.4))
    c.drawLine(360, y0 + 270, lerp(360, 720, l1), y0 + 270, paint("#A1A1AA", u, stroke=4))
    c.drawLine(540, y0 + 270, 540, lerp(y0 + 270, y0 + 430, eout(prog(t, INS0 + 0.5, 0.3))), paint("#A1A1AA", u, stroke=4))
    node(360, y0 + 270, 70, lit_p, "parent", u); node(720, y0 + 270, 70, False, "parent", u)
    ku = eout(prog(t, PASSW - 0.45, 0.35))
    if ku > 0:
        c.drawLine(lerp(540, 200, ku), y0 + 430, lerp(540, 880, ku), y0 + 430, paint("#A1A1AA", u, stroke=4))
        for k, x in enumerate((200, 427, 653, 880)):
            c.drawLine(x, y0 + 430, x, y0 + 430 + 80 * ku, paint("#A1A1AA", u * ku, stroke=4))
            node(x, y0 + 575, 54, k in (0, 2) and t >= PASSW + 0.1 + 0.12 * k, "child", u * ku)
    c.restore()
    sb_pill(c, "Educational only, not medical advice.", 540, 1525, window(t, INS0 + 0.3, INS1, 0.3, 0.1), size=34)


def scene_footnote(c, t):
    return                                          # disclaimer now a pill on the white card
    a = 0
    if a <= 0: return
    f = skia.Font(TF_MED, 28); s_ = "Educational only, not medical advice."; w_ = f.measureText(s_)
    c.drawString(s_, 540 - w_ / 2, 610, f, paint("#9A9A9A", a))


MASCOT = Mascot([(5.0, "present"), (EYEW - 0.1, "point"), (SHRINKW - 0.05, "wow"), (TRIGW - 0.15, "point"),
                 (SPILLW - 0.1, "shield"), (FIREW, "wow"), (INS1 + 0.1, "present"), (HARMW, "thumbs"), (STOPW - 0.2, "stop"),
                 (GLASSW + 0.1, "thumbs"), (CTA0 + 0.6, "wave")])


def flash(c, t, t0, d=0.12):
    u = prog(t, t0, d)
    if 0 < u < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", 0.22 * (1 - u)))


_CTA_WORDS = ["Tell", "me", "in", "the", "comments."]
P_CAP = P + [dict(t0=CTA0 + 0.35, t1=CTA0 + 1.4, words=[dict(w=w_, kw=(w_ == "comments."), phrase=0, t0=CTA0 + 0.35 + 0.17 * k,
                                                          t1=CTA0 + 0.5 + 0.17 * k) for k, w_ in enumerate(_CTA_WORDS)])]
CAPS = BibleCaptions(P_CAP, DUR, end=DUR + 1)


def caption_strike(c, t):
    """the twist: a red marker strike through the boxed "allergies." while line 2 is on screen"""
    if not (ALLW + 0.25 < t < p0(4) - 0.03): return
    for L in CAPS.layouts:
        for o in L["words"]:
            if o["w"]["t0"] == ALLW:
                u = eout(prog(t, ALLW + 0.25, 0.2)); x0, x1 = o["x"] - 14, o["x"] + o["ww"] + 14; y = o["y"] - 26
                c.drawLine(x0, y + 4, lerp(x0, x1, u), y - 4, paint(RED_M, 0.95, stroke=9))


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((SNZ0, 10), (SNZ1, 8), (FIREW + 0.05, 12)):
        d = t - ti
        if 0 <= d < 0.25 and not (STK0 <= t < HEAD1):
            amp = amp0 * (1 - d / 0.25); sx += amp * math.sin(d * 97); sy += amp * math.cos(d * 83)
    c.save(); c.translate(sx, sy)
    if INS0 <= t < INS1: white_card(c, t)
    else: scene_3d(c, t)
    c.restore()
    for cu in CUTS[1:]: flash(c, t, cu)
    vignette(c, False)
    head_shot = t < STK0 or HEAD1 <= t < B0 or t >= G0
    ga = 0.92 if head_shot else 0.82
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 700), paint(shader=linear((0, 0), (0, 700), [col("#05070a", ga), col("#05070a", ga * 0.8), col("#05070a", 0)], [0, 0.6, 1])))
    scene_footnote(c, t)
    # bible ending: fake Instagram comment sheet; the mascot leans on its top edge and waves
    if t >= CTA0:
        ytop = 1080
        u = eout(prog(t, CTA0, 0.4)); sheet_y = lerp(H + 40, ytop, u)
        c.save(); c.translate(270, -(H - sheet_y) + 60); MASCOT.draw(c, t); c.restore()
        ig_comment_sheet(c, t, CTA0, "Does the sun make YOU sneeze?", "YES, every single time", user="mia.wonders", y_top=ytop)
    elif not (INS0 <= t < INS1):
        MASCOT.draw(c, t)
    CAPS.draw(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("hit", 0.0), ("whoosh", 0.05), ("whoosh", STK0), ("pop", STK0 + 0.45), ("pop", STK0 + 0.63), ("pop", STK0 + 0.81),
          ("whoosh", CRW0), ("pop", CRW0 + 0.15), ("pop", CRW0 + 0.39), ("hit", SNZ2), ("whoosh", HEAD1), ("paper", ALLW + 0.25),
          ("ding", CROSSW + 0.05), ("pop", 5.0), ("whoosh", B0), ("tick", EYEW), ("ding", SHRINKW), ("whoosh", C0), ("pop", TRIGW),
          ("whoosh", D0), ("riser", FIREW - 1.0), ("hit", SPILLW), ("hit", FIREW + 0.05), ("whoosh", INS0), ("pop", PARW),
          ("pop", PASSW + 0.1), ("pop", PASSW + 0.34), ("whoosh", INS1), ("ding", FOURW), ("ding", HARMW), ("whoosh", G0),
          ("pop", GLASSW + 0.2), ("whoosh", CTA0), ("tick", CTA0 + 0.7), ("tick", CTA0 + 0.9), ("pop", CTA0 + 1.3),
          ("ding", CTA0 + 1.55)]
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
