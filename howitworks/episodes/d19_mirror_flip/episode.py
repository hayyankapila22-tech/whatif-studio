"""D19 — Why mirrors never flip upside down (slate row 1). HOOK-FIRST format + PREMIUM build: the whole picture is ONE
Blender scene (shot.py: tall framed mirror in a dark studio, ray-traced reflection, name card "RYAN", 3-arrow gizmo),
driven per frame from timings.json; the 2D layer (this file) adds the docu accents tracked to the 3D (shot/track.json).
Shots: card mid-spin at 0.0 s -> reflection reads backwards (red circle) -> ghost upside-down card + "?" -> strike on
"left and right" + red X on a left/right arrow -> orbit to the side: FRONT <-> BACK through the glass -> hard cut: gizmo,
UP arrow grows (SAME), RIGHT arrow grows (SAME), red arrow shoots at the mirror, reflection points BACK AT YOU -> orbit:
tip to tip, SWAPPED -> card faces us, turns to face the mirror (spin arrow) -> backwards -> spins back -> FLIPS top over
bottom (flip arrow) -> reflection UPSIDE DOWN (signature) -> YOU DID -> hard cut to the opening frame.
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> vo_full.mp3 -> timings.json (el_timings).
Sources (re-checked 2026-12-13): John Baez, UCR Physics FAQ "Do mirrors reverse left and right?"; Science Focus; Big Think.
"""
import math, sys, os, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#E5332A"; HI = "#FFD92E"; AX_Y = "#FFC21A"


def p0(i): return P[i]["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrases: 0 mirrors flip writing backwards | 1 so why not upside down | 2 it's not flipping left and right
# 3 it flips front to back | 4 point up | 5 your reflection points up | 6 point right | 7 it points right
# 8 but point at the mirror | 9 and it points straight back at you | 10 only front and back swap | 11 that's all a mirror does
# 12 so why is writing backwards | 13 you turned the paper to face the mirror | 14 you spun it sideways
# 15 flip it top over bottom | 16 and it reads upside down | 17 the mirror never chose | 18 you did
BACKW = kw(0); L1 = p0(1); UPSD = kw(1); L2 = p0(2); LEFT = kw(2); L3 = p0(3); FRONT = kw(3)
CUT_B = p0(4) - 0.12; UP = kw(4); UP2 = kw(5); RIGHT = kw(6); RIGHT2 = kw(7)
L8 = p0(8); ATM = kw(8); STRAIGHT = kw(9); L10 = p0(10); SWAP = wt(10, 4); L11 = p0(11)
CUT_C = p0(12) - 0.2; BACKW2 = kw(12); TURNED = kw(13); L14 = p0(14); SPUN = wt(14, 1); SIDEW = kw(14)
FLIP = wt(15, 0); TOP = kw(15); UPDN = kw(16); L17 = p0(17); YOU = kw(18)
VEND = P[-1]["t1"] + 0.38
TAB = 2.0
TR = {int(k): v for k, v in json.load(open(f"{D}/shot/track.json")).items()}


# ---------------- the Blender plate (nearest rendered frame, so stills work while the render runs) ----------------
_cache = {}
def plate(i):
    i = max(0, min(max(TR), i))
    for d in range(0, 8):
        for j in (i - d, i + d):
            f = f"{D}/shot/{j:04d}.png"
            if j in _cache: return _cache[j]
            if os.path.exists(f) and os.path.getsize(f) > 0:
                if len(_cache) > 8: _cache.pop(next(iter(_cache)))
                _cache[j] = skia.Image.open(f); return _cache[j]
    return None


def src_time(t):
    return t - VEND if t >= VEND else t


def view(t):
    """2D framing on top of the 3D camera: (zoom, cx) — shifts the card scenes left so the reflection clears the
    right-hand app buttons; relaxes on the final push."""
    ts = src_time(t)
    if ts < CUT_B:
        q = eio(prog(ts, 1.9, 1.0))                     # tighter thumb-stop framing for the first 2 s
        return 1.12, lerp(525.0, 475.0, q), 960.0
    if ts < CUT_C: return 1.06, 515.0, 960.0
    p = eio(prog(ts, UPDN - 0.4, 1.4))
    return lerp(1.12, 1.04, p), lerp(505.0, 540.0, p), 960.0


def tp(t, key):
    """tracked screen point (after the 2D framing)"""
    i = int(round(src_time(t) * 30)); i = max(0, min(max(TR), i))
    x, y = TR[i][key]; z, cx, cy = view(t)
    return cx + (x - 540) * z, cy + (y - 960) * z


def draw_plate(c, t):
    img = plate(int(round(src_time(t) * 30)))
    if img is None:
        c.clear(col("#000000")); return
    z, cx, cy = view(t)
    c.save(); c.translate(cx, cy); c.scale(z, z); c.translate(-W / 2, -H / 2)
    c.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    c.restore()


# ---------------- docu accents (as d16) ----------------
def marker_line(c, x0, y0, x1, y1, u, w=22, wob=5, a=0.95, colr=RED_M):
    if u <= 0 or a <= 0: return
    p = skia.Path(); p.moveTo(x0, y0)
    for s in range(1, 9):
        v = s / 8 * clamp(u); p.lineTo(lerp(x0, x1, v) + wob * math.sin(s * 1.7), lerp(y0, y1, v) + wob * math.cos(s * 2.3))
    c.drawPath(p, paint(colr, a, stroke=w))


def marker_x(c, cx, cy, r, u, a=0.95):
    for k, (p, q) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        marker_line(c, cx + p[0] * r, cy + p[1] * r, cx + q[0] * r, cy + q[1] * r, clamp(u * 2 - k), 24, a=a)


def marker_circle(c, cx, cy, rx, ry, u, w=12, a=0.95, colr=RED_M):
    if u <= 0 or a <= 0: return
    p = skia.Path(); n = 48; m = int(n * 1.12 * clamp(u)) + 1
    for k in range(m):
        an = -2.2 + k / n * 6.283
        rr = 1 + 0.06 * math.sin(k * 0.4) + 0.05 * k / n
        px, py = cx + rx * rr * math.cos(an), cy + ry * rr * math.sin(an)
        (p.moveTo if k == 0 else p.lineTo)(px, py)
    c.drawPath(p, paint(colr, a, stroke=w))


def stamp(c, txt, x, y, u, rot=-8, size=96, colr=RED_M):
    if u <= 0: return
    s = eback(clamp(u)); f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 28, -size * 0.95, w / 2 + 28, size * 0.35), paint("#0b0f14", 0.62))
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 28, -size * 0.95, w / 2 + 28, size * 0.35), paint(colr, 1, stroke=10))
    c.drawString(txt, -w / 2, 0, f, paint(colr))
    c.restore()


def label(c, txt, x, y, k, colr=HI, size=44, anchor=None):
    """yellow (or white) block label; optional white leader line to a tracked point"""
    if k <= 0: return
    f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    if anchor:
        ax, ay = anchor; u = min(1, k * 2)
        c.drawCircle(ax, ay, 9 * u, paint("#ffffff", min(1, k * 2)))
        c.drawLine(ax, ay, lerp(ax, x, u), lerp(ay, y - size * 0.3, u), paint("#ffffff", 0.9 * min(1, k * 2), stroke=4))
    s = 0.8 + 0.2 * eback(clamp(k))
    x = clamp(x, 60 + w / 2 + 14, 1020 - w / 2 - 14)
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 14, -size * 0.86, w / 2 + 14, size * 0.3), paint("#000000", 0.35 * k, blur=8))
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 14, -size * 0.86, w / 2 + 14, size * 0.3), paint(colr, k))
    c.drawString(txt, -w / 2, 0, f, paint("#ffffff" if colr == RED_M else "#111111", k))
    c.restore()


def ck(t, t0, t1):
    return window(t, t0, t1, 0.3, 0.2) * min(1, prog(t, t0, 0.3) * 3)


def arrow_head(c, x, y, ang, s, colr, a):
    p = skia.Path(); p.moveTo(x + s * math.cos(ang), y + s * math.sin(ang))
    p.lineTo(x + s * 0.8 * math.cos(ang + 2.5), y + s * 0.8 * math.sin(ang + 2.5))
    p.lineTo(x + s * 0.8 * math.cos(ang - 2.5), y + s * 0.8 * math.sin(ang - 2.5)); p.close()
    c.drawPath(p, paint(colr, a))


def dbl_arrow(c, x0, y0, x1, y1, u, colr="#ffffff", a=1.0, w=9):
    """double-headed arrow that draws out from the middle"""
    if u <= 0 or a <= 0: return
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2; q = eout(clamp(u))
    ax, ay = lerp(mx, x0, q), lerp(my, y0, q); bx, by = lerp(mx, x1, q), lerp(my, y1, q)
    c.drawLine(ax, ay, bx, by, paint("#000000", 0.45 * a, stroke=w + 6, blur=4))
    c.drawLine(ax, ay, bx, by, paint(colr, a, stroke=w))
    ang = math.atan2(by - ay, bx - ax)
    arrow_head(c, bx, by, ang, 30, colr, a); arrow_head(c, ax, ay, ang + math.pi, 30, colr, a)


def curved_arrow(c, cx, cy, rx, ry, a0, a1, u, colr=HI, a=1.0, w=10):
    """elliptical arc arrow from angle a0 to a1 (radians), drawn progressively"""
    if u <= 0 or a <= 0: return
    n = 40; m = max(2, int(n * clamp(u)))
    p = skia.Path()
    pts = [(cx + rx * math.cos(lerp(a0, a1, k / n)), cy + ry * math.sin(lerp(a0, a1, k / n))) for k in range(m + 1)]
    p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    c.drawPath(p, paint("#000000", 0.4 * a, stroke=w + 6, blur=4)); c.drawPath(p, paint(colr, a, stroke=w))
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    arrow_head(c, x2, y2, math.atan2(y2 - y1, x2 - x1), 32, colr, a)


def ghost_card(c, x, y, a, t):
    """dashed outline of the card with RYAN written UPSIDE DOWN (what people expect a mirror might do) + '?'"""
    if a <= 0: return
    wdt, hgt = 320, 196
    r = skia.Rect.MakeLTRB(x - wdt / 2, y - hgt / 2, x + wdt / 2, y + hgt / 2)
    pd = paint("#ffffff", 0.9 * a, stroke=4); pd.setPathEffect(skia.DashPathEffect.Make([16, 10], t * 40))
    c.drawRect(r, paint("#ffffff", 0.07 * a)); c.drawRect(r, pd)
    f = skia.Font(TF_BLACK, 98); s = "RYAN"; w = f.measureText(s)
    c.save(); c.translate(x, y); c.scale(1, -1)                      # vertical mirror = upside down
    c.drawString(s, -w / 2, 34, f, paint("#ffffff", 0.85 * a))
    c.restore()
    qf = skia.Font(TF_BLACK, 130); qs = eback(clamp(a))
    c.save(); c.translate(x + wdt / 2 + 40, y - 40); c.scale(qs, qs)
    c.drawString("?", -30, 40, qf, paint("#000000", 0.4 * a, blur=6)); c.drawString("?", -34, 36, qf, paint(HI, a))
    c.restore()


def series_tab(c, t):
    u = eout(prog(t, TAB, 0.3)) * (1 - prog(t, VEND - 0.2, 0.2))
    if u <= 0: return
    f = skia.Font(TF_BLACK, 34); s = "HOW IT WORKS"; w = f.measureText(s)
    c.drawRect(skia.Rect.MakeLTRB(60, 1490, 60 + (w + 36) * u, 1546), paint(HI))
    if u > 0.6: c.drawString(s, 78, 1530, f, paint("#111111"))


# ---------------- overlays per section ----------------
def over_hook(c, t):
    rx, ry = tp(t, "card_r")
    # the backwards reflection gets circled on "backwards"
    marker_circle(c, rx, ry, 150, 105, prog(t, 0.0, 0.5), a=0.95 * (1 - prog(t, L2 + 0.2, 0.25)))
    # what people expect a mirror could also do: upside down + ?
    label(c, "MIRROR", 850, 1350, ck(t, 0.3, UPSD - 0.25), "#ffffff", 46, anchor=(935, 1180))
    ghost_card(c, rx - 230, ry + 290, eout(prog(t, UPSD - 0.1, 0.35)) * (1 - prog(t, L2 + 0.15, 0.25)), t)
    # line 2: left/right arrow crossed out, then FRONT <-> BACK through the glass
    lr = window(t, LEFT - 0.1, FRONT - 0.15, 0.2, 0.25)
    if lr > 0:
        y = 1310
        dbl_arrow(c, 250, y, 830, y, prog(t, LEFT - 0.1, 0.35), "#ffffff", lr)
        c.drawString("LEFT", 250, y + 70, skia.Font(TF_BLACK, 42), paint("#ffffff", lr))
        c.drawString("RIGHT", 700, y + 70, skia.Font(TF_BLACK, 42), paint("#ffffff", lr))
        marker_x(c, 540, y, 95, prog(t, LEFT + 0.35, 0.35), a=0.95 * lr)
    fb = ck(t, FRONT - 0.1, CUT_B)
    if fb > 0:
        (ax, ay), (bx, by) = tp(t, "card"), tp(t, "card_r")
        ax = max(ax, 120)
        dbl_arrow(c, ax + 60, ay + 10, bx - 60, by + 10, prog(t, FRONT - 0.1, 0.4), HI, fb, 11)
        label(c, "FRONT TO BACK", lerp(ax, bx, 0.5) + 40, max(ay, by) + 190, fb, HI, 50)


def over_gizmo(c, t):
    a = 1 - prog(t, CUT_C - 0.1, 0.1)
    if t < L10 - 0.2:
        ux, uy = tp(t, "up"); urx, ury = tp(t, "up_r")
        label(c, "UP", ux + 110, uy + 40, ck(t, UP + 0.1, L8) * a, AX_Y, 44, anchor=(ux + 14, uy + 10))
        label(c, "UP", urx - 120, ury + 40, ck(t, UP2 + 0.25, L8) * a, AX_Y, 44, anchor=(urx - 12, ury + 10))
        label(c, "SAME", 330, 1400, ck(t, UP2 + 0.45, RIGHT - 0.1) * a, "#ffffff", 50)
        rx_, ry_ = tp(t, "right"); rrx, rry = tp(t, "right_r")
        label(c, "RIGHT", min(rx_, 900) - 40, ry_ + 120, ck(t, RIGHT + 0.1, L8) * a, "#ffffff", 42, anchor=(min(rx_, 1000) - 20, ry_ + 6))
        label(c, "SAME", 330, 1400, ck(t, RIGHT2 + 0.3, L8 - 0.05) * a, "#ffffff", 50)
        ax_, ay_ = tp(t, "at"); arx, ary = tp(t, "at_r")
        label(c, "AT THE MIRROR", 700, 1440, ck(t, ATM + 0.25, STRAIGHT - 0.1) * a, RED_M, 46, anchor=(ax_, ay_))
        k = ck(t, STRAIGHT + 0.1, L10 - 0.2)
        if k > 0:
            label(c, "POINTS BACK", 760, 1440, k * a, RED_M, 46, anchor=(arx, ary))
            marker_circle(c, arx, ary, 120, 90, prog(t, STRAIGHT + 0.05, 0.4), a=0.9 * a * (1 - prog(t, L10 - 0.3, 0.2)))
    else:
        ax_, ay_ = tp(t, "at"); arx, ary = tp(t, "at_r")
        k = ck(t, L10 - 0.1, CUT_C)
        mx = (ax_ + arx) / 2
        dbl_arrow(c, ax_ - 40, ay_ + 120, arx + 40, ary + 120, prog(t, L10, 0.4), RED_M, k * a, 10)
        stamp(c, "SWAPPED", 540, 1340, prog(t, SWAP, 0.25) * a, rot=-6, size=92)
        label(c, "MIRROR", mx, min(ay_, ary) - 150, ck(t, L10 + 0.2, CUT_C) * a, "#ffffff", 46, anchor=(mx, (ay_ + ary) / 2 - 20))


def over_card2(c, t):
    (cx_, cy_), (rx, ry) = tp(t, "card"), tp(t, "card_r")
    qa = window(t, BACKW2 - 0.1, TURNED + 0.3, 0.2, 0.25)
    if qa > 0:
        qf = skia.Font(TF_BLACK, 190); qs = eback(clamp(prog(t, BACKW2 - 0.1, 0.35)))
        c.save(); c.translate(rx, ry + 10); c.scale(qs, qs)
        c.drawString("?", -48, 66, qf, paint("#000000", 0.45 * qa, blur=8)); c.drawString("?", -52, 62, qf, paint(HI, qa))
        c.restore()
    # "turned the paper": spin arrow around the card's vertical axis
    sp = window(t, TURNED - 0.15, L14 - 0.1, 0.2, 0.25)
    curved_arrow(c, cx_ + 10, cy_ + 175, 175, 40, math.pi * 0.95, math.pi * 0.05, prog(t, TURNED - 0.15, 0.7), HI, sp)
    label(c, "TURN", cx_ + 10, cy_ + 290, sp, HI, 44)
    marker_circle(c, rx, ry, 150, 105, prog(t, TURNED + 0.9, 0.4), a=0.95 * (1 - prog(t, L14 - 0.15, 0.2)))
    # "spun it sideways"
    s2 = window(t, SPUN - 0.1, FLIP - 0.05, 0.15, 0.2)
    curved_arrow(c, cx_ + 10, cy_ + 175, 175, 40, math.pi * 0.05, math.pi * 0.95, prog(t, SPUN - 0.1, 0.6), "#ffffff", s2)
    label(c, "SIDEWAYS", cx_ + 10, cy_ + 290, s2, "#ffffff", 44)
    # "flip it top over bottom": vertical flip arrow beside the card
    fl = window(t, FLIP - 0.05, UPDN + 0.2, 0.15, 0.3)
    curved_arrow(c, max(cx_, 140) + 150, cy_, 45, 150, -math.pi * 0.45, math.pi * 0.45, prog(t, FLIP, 0.7), HI, fl)
    label(c, "FLIP", max(cx_, 140) + 150, cy_ + 250, fl, HI, 44)
    # signature: reflection reads UPSIDE DOWN
    k = ck(t, UPDN - 0.05, VEND)
    marker_circle(c, rx, ry, 155, 110, prog(t, UPDN - 0.1, 0.45), a=0.95 * (1 - prog(t, L17 + 0.6, 0.3)), colr=HI)
    label(c, "UPSIDE DOWN", rx - 40, ry + 230, k * (1 - prog(t, YOU - 0.15, 0.2)), HI, 50, anchor=(rx, ry + 110))
    stamp(c, "YOU DID", 540, 1340, prog(t, YOU, 0.25), rot=-6, size=100, colr=HI)


def draw_world(c, t):
    draw_plate(c, t)
    if t >= VEND: return                                 # hard cut back to the opening frame, clean
    if t < CUT_B: over_hook(c, t)
    elif t < CUT_C: over_gizmo(c, t)
    else: over_card2(c, t)


KWCOL = {"backwards": RED_M, "upside": HI, "left": RED_M, "front": HI, "up": AX_Y, "right": "#FFFFFF", "at": RED_M,
         "straight": RED_M, "turned": HI, "sideways": "#FFFFFF", "top": HI, "You": HI}
CAPS = Captions(P, KWCOL, {"backwards", "up", "right", "back", "down", "You"}, DUR, solid=True, dim_amt=0.3)


def caption_strike(c, t):
    st = LEFT + 0.35
    if not (st < t < L3 + 0.1): return
    ws = [o for o in CAPS.layouts[2]["words"] if o["w"]["w"].lower().strip(".") in ("left", "and", "right")]
    if not ws: return
    a = 1 - prog(t, L3 - 0.12, 0.16)
    x0 = ws[0]["x"] - 10; x1 = ws[-1]["x"] + ws[-1]["ww"] + 10; y = ws[0]["y"] - 24
    marker_line(c, x0, y + 4, x1, y - 6, eout(prog(t, st, 0.3)), 12, 2, 0.95 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((LEFT + 0.4, 8), (STRAIGHT + 0.1, 8), (SWAP, 9), (UPDN, 9), (YOU, 7)):
        d = t - ti
        if 0 <= d < 0.3:
            amp = amp0 * (1 - d / 0.3); sx += amp * math.sin(d * 97); sy += amp * math.cos(d * 83)
    c.save(); c.translate(sx, sy); draw_world(c, t); c.restore()
    vignette(c, False)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 640), paint(shader=linear((0, 0), (0, 640), [col("#05080c", 0.8), col("#05080c", 0.55), col("#05080c", 0)], [0, 0.6, 1])))
    if t < VEND:
        CAPS.draw(c, t, False)
        caption_strike(c, t)
    series_tab(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("hit", 0.0), ("whoosh", 0.02), ("paper", BACKW), ("pop", UPSD), ("whoosh", L2 + 0.4), ("paper", LEFT + 0.35),
          ("hit", LEFT + 0.4), ("whoosh", L3 - 0.1), ("ding", FRONT), ("whoosh", CUT_B), ("pop", UP), ("tick", UP2 + 0.25),
          ("pop", RIGHT), ("tick", RIGHT2 + 0.3), ("whoosh", ATM - 0.1), ("pop", ATM + 0.25), ("hit", STRAIGHT + 0.1),
          ("whoosh", L10 - 0.25), ("hit", SWAP), ("ding", L11), ("whoosh", CUT_C), ("whoosh", TURNED - 0.05),
          ("paper", TURNED + 0.9), ("whoosh", SPUN - 0.05), ("riser", UPDN - 1.4), ("whoosh", FLIP + 0.05), ("hit", UPDN),
          ("ding", UPDN + 0.1), ("pop", YOU), ("whoosh", VEND - 0.05)]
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
        pr.stdin.write(motion_blur_frame(frame, fi / FPS, n=int(os.environ.get("HIW_MB", "3"))).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.rename(tmp, out)
