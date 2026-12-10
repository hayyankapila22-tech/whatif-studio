"""D17 — How cats land on their feet (slate row 1). HOOK-FIRST format, premium build: the whole picture is Blender
(a metaball ginger cat whose front and back halves are separate rigs, 4 shots, see shots.py / prompt.md); this file adds
the docu accents, captions, labels pinned to the cat with per-frame tracks exported from Blender (shot_x/track.json),
the inner-ear inset, motion blur and grain.
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> vo_full.mp3 -> timings.json (el_timings).
Sources (re-checked 2026-12-11): Wikipedia "Cat righting reflex"; Live Science "How do cats land on their feet?".
"""
import math, sys, os, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#E5332A"; HI = "#FFD92E"; CYAN = "#5FE3FF"; ORANGE = "#FFA43A"; MINTC = "#3EE6A8"


def p0(i): return P[i]["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]


# phrase map: 0 a falling cat can flip over | 1 with nothing to push on | 2 it's not luck | 3 it turns its front half first
#  4 then its back | 5 first it bends in the middle | 6 so each half can spin | 7 it tucks its front legs in
#  8 and the front half whips around | 9 the back legs stick out | 10 so the back half barely turns | 11 then it swaps
#  12 back legs in, front legs out | 13 and the back catches up | 14 its inner ear tells it which way is down
#  15 spin, swap, spin | 16 and it lands on its feet
FLIP = wt(0, 4); NOTHING = wt(1, 1); PUSH = wt(1, 3); LUCK = wt(2, 2); FRONT3 = wt(3, 3); BACK4 = wt(4, 2)
BENDS = wt(5, 2); SPIN6 = wt(6, 4); TUCKS = wt(7, 1); IN7 = wt(7, 5); WHIPS = wt(8, 4); OUT9 = wt(9, 4)
BARELY = wt(10, 4); TURNS = wt(10, 5); SWAPS = wt(11, 2); BIN = wt(12, 0); FOUT = wt(12, 3); CATCH = wt(13, 3)
EAR = wt(14, 2); DOWN = wt(14, 8); SPIN1, SWAP2, SPIN3 = 26.32, 27.04, 27.76        # ElevenLabs word times (ASR merges these)
LANDS = wt(16, 2); FEET = wt(16, 5)
VEND = P[-1]["t1"] + 0.62
TAB = 2.0

RANGES = {"a": (0.0, 3.95), "b": (3.95, 8.0), "c": (8.0, 23.75), "d": (23.75, DUR + 0.05)}
SHOTS = {k: Seq(f"{D}/shot_{k}", v[0]) for k, v in RANGES.items()}
TRK = {k: json.load(open(f"{D}/shot_{k}/track.json")) for k in RANGES}


def which(t):
    if t < 0: return "a"
    for k, (a, b) in RANGES.items():
        if a <= t < b: return k
    return "d"


BASE_Z, DY = 1.12, 70.0
SHOT_Z = {"a": 1.12, "b": 1.12, "c": 1.0, "d": 1.12}


def view_z(t):
    k = which(t); a, b = RANGES[k]
    z = 1.0 + (0.09 if k == "c" else 0.035) * eio(clamp((t - a) / max(0.5, b - a)))        # slow 2D push on top of the Blender camera
    if k == "d" and t > SPIN1 - 0.3: z = 1.0 + 0.02 * eio(prog(t, SPIN1 - 0.3, 3.0))
    return z * SHOT_Z[k]


def to_screen(x, y, t):
    z = view_z(t); dy = 0.0 if which(t) == "c" else DY
    return W / 2 + (x - W / 2) * z, H / 2 + dy + (y - H / 2) * z


def tk(name, t, k=None):
    """screen position of a tracked body point at episode time t (Blender camera space -> frame px)"""
    k = k or which(t); a = RANGES[k][0]; tr = TRK[k]
    f = (t - a) * FPS; i = int(max(0, min(len(tr) - 1, math.floor(f)))); j = min(len(tr) - 1, i + 1); u = clamp(f - i)
    p, q = tr[i][name], tr[j][name]
    return to_screen(lerp(p[0], q[0], u), lerp(p[1], q[1], u), t)


# ---------------- docu accents (as d09-d16) ----------------
def marker_line(c, x0, y0, x1, y1, u, w=22, wob=5, a=0.95):
    if u <= 0: return
    p = skia.Path(); p.moveTo(x0, y0)
    for s in range(1, 9):
        v = s / 8 * clamp(u); p.lineTo(lerp(x0, x1, v) + wob * math.sin(s * 1.7), lerp(y0, y1, v) + wob * math.cos(s * 2.3))
    c.drawPath(p, paint(RED_M, a, stroke=w))


def stamp(c, txt, x, y, u, rot=-8, size=104, colr=RED_M):
    if u <= 0: return
    s = eback(clamp(u)); f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.35), paint("#0b0f14", 0.6))
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.35), paint(colr, 1, stroke=10))
    c.drawString(txt, -w / 2, 0, f, paint(colr))
    c.restore()


def callout(c, x0, y0, x1, y1, txt, k, right=True, col_=HI, size=46):
    """white line from a body point to a coloured label (label box clamped inside the safe zone)"""
    if k <= 0: return
    f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    lx = x1 - w - 18 if right else x1 + 10
    lx = clamp(lx, 80, 950 - w - 12); y1 = clamp(y1, 560, 1480 - size)
    ex = lx + w + 12 if right else lx - 10
    c.drawCircle(x0, y0, 11 * min(1, k * 3), paint("#ffffff"))
    p = skia.Path(); p.moveTo(x0, y0); p.lineTo(lerp(x0, ex, min(1, k * 1.6)), lerp(y0, y1 + size * 0.5, min(1, k * 1.6)))
    c.drawPath(p, paint("#ffffff", 0.9, stroke=5))
    if k > 0.6:
        a = min(1, (k - 0.6) * 4)
        c.drawRect(skia.Rect.MakeLTRB(lx - 10, y1 - 4, lx + w + 12, y1 + size + 14), paint(col_, a))
        c.drawString(txt, lx, y1 + size - 4, f, paint("#111111", a))


def tag(c, txt, x, y, k, colr="#ffffff", size=44, tc="#111111"):
    if k <= 0: return
    s = eback(clamp(k)); f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    x = clamp(x, 80 + w / 2 + 16, 960 - w / 2 - 16); y = clamp(y, 560, 1470)
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 16, -size * 0.85, w / 2 + 16, size * 0.3), paint(colr))
    c.drawString(txt, -w / 2, 0, f, paint(tc))
    c.restore()


def ck(t, t0, t1):
    return window(t, t0, t1, 0.5, 0.2) * min(1, prog(t, t0, 0.5) * 3)


def series_tab(c, t):
    u = eout(prog(t, TAB, 0.3)) * (1 - prog(t, VEND - 0.2, 0.2))
    if u <= 0: return
    f = skia.Font(TF_BLACK, 34); s = "HOW IT WORKS"; w = f.measureText(s)
    c.drawRect(skia.Rect.MakeLTRB(60, 1490, 60 + (w + 36) * u, 1546), paint(HI))
    if u > 0.6: c.drawString(s, 78, 1530, f, paint("#111111"))


def dashed_ring(c, cx, cy, r, u, a=0.9, colr="#ffffff"):
    if u <= 0: return
    n = 36
    for k in range(int(n * clamp(u))):
        a0 = -90 + k * 360 / n + (k % 2) * 0
        if k % 2: continue
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), a0, 360 / n)
        c.drawPath(p, paint(colr, a, stroke=6))


def rewind_icon(c, t, t0, t1):
    a = window(t, t0, t1, 0.08, 0.15)
    if a <= 0: return
    x, y = 900, 640
    for dx in (0, 46):
        p = skia.Path(); p.moveTo(x - dx, y - 30); p.lineTo(x - dx - 44, y); p.lineTo(x - dx, y + 30); p.close()
        c.drawPath(p, paint("#ffffff", a))
    f = skia.Font(TF_MONO, 30); c.drawString("REWIND", x - 196, y + 76, f, paint("#ffffff", a))
    # scan lines + slight cool tint during the rewind
    for yy in range(0, H, 6): c.drawRect(skia.Rect.MakeXYWH(0, yy, W, 2), paint("#000000", 0.18 * a))


def pill_top(c, t, txt, t0, t1, colr="#ffffff"):
    a = window(t, t0, t1, 0.15, 0.2)
    if a <= 0: return
    f = skia.Font(TF_MONO, 30); w = f.measureText(txt)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(950 - w - 40, 600, w + 40, 56), 28, 28), paint("#0b0f14", 0.7 * a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(950 - w - 40, 600, w + 40, 56), 28, 28), paint(colr, a, stroke=3))
    c.drawCircle(950 - w - 16, 628, 7, paint(RED_M, a * (0.5 + 0.5 * math.sin(t * 12))))
    c.drawString(txt, 950 - w - 2, 639, f, paint(colr, a))


# ---------------- inner-ear inset ----------------
def inner_ear(c, t, t0, t1):
    k = window(t, t0, t1, 0.35, 0.25)
    if k <= 0: return
    ex, ey = tk("ear", t)
    cx, cy, r = 520, 1250, 200 * eback(clamp(prog(t, t0, 0.4)))
    # leader line from the ear to the inset
    c.drawLine(ex, ey, lerp(ex, cx - r * 0.7, k), lerp(ey, cy - r * 0.7, k), paint("#ffffff", 0.9 * k, stroke=5))
    c.drawCircle(ex, ey, 11, paint("#ffffff", k))
    c.drawCircle(cx, cy, r + 10, paint("#000000", 0.5 * k, blur=18))
    c.drawCircle(cx, cy, r, paint("#0d1622", 0.96 * k)); c.drawCircle(cx, cy, r, paint("#ffffff", k, stroke=6))
    c.save(); c.clipPath(skia.Path().addCircle(cx, cy, r - 3), doAntiAlias=True)
    c.translate(cx, cy - 20); s = r / 225; c.scale(s, s)
    bone = "#f3d9c4"
    # three semicircular canals (loops at right angles) + vestibule + cochlea
    c.drawOval(skia.Rect.MakeLTRB(-110, -150, 10, -10), paint(bone, k, stroke=20))
    c.save(); c.rotate(-35); c.drawOval(skia.Rect.MakeLTRB(-20, -160, 70, -20), paint(bone, k, stroke=20)); c.restore()
    c.drawOval(skia.Rect.MakeLTRB(-160, -70, -20, 10), paint(bone, k, stroke=20))
    c.drawOval(skia.Rect.MakeLTRB(-60, -40, 40, 50), paint(bone, k))
    sp = skia.Path()
    for i in range(80):
        a_ = i / 79 * 4.2 * math.pi; rr = 62 * (1 - i / 95)
        x, y = 70 + rr * math.cos(a_), 60 + rr * math.sin(a_) * 0.9
        (sp.moveTo if i == 0 else sp.lineTo)(x, y)
    c.drawPath(sp, paint(bone, k, stroke=16))
    # fluid sloshing inside the canals + otolith crystals tipping toward gravity
    sl = math.sin((t - t0) * 6.0) * math.exp(-(t - t0) * 0.9)
    for j in range(7):
        an = math.radians(200 + j * 22 + 30 * sl)
        c.drawCircle(-50 + 58 * math.cos(an), -80 + 68 * math.sin(an), 7, paint(CYAN, 0.9 * k))
    g = eout(prog(t, DOWN - 0.35, 0.4))
    for j in range(6):
        c.drawCircle(-24 + j * 11, 18 + 10 * g + 3 * (j % 2), 6, paint(HI, k))
    c.restore()
    f = skia.Font(TF_BLACK, 40); lbl = "INNER EAR"; w = f.measureText(lbl)
    c.drawRect(skia.Rect.MakeLTRB(cx - w / 2 - 14, cy - r - 30, cx + w / 2 + 14, cy - r + 22), paint(HI, k))
    c.drawString(lbl, cx - w / 2, cy - r + 10, f, paint("#111111", k))
    # DOWN arrow under the inset
    ga = k * clamp(prog(t, DOWN - 0.3, 0.25) * 3)
    if ga > 0:
        ax, ay0, ay1 = cx + 285, cy - 90, cy - 90 + 170 * eout(prog(t, DOWN - 0.3, 0.35))
        c.drawLine(ax, ay0, ax, ay1, paint(HI, ga, stroke=14))
        p = skia.Path(); p.moveTo(ax - 30, ay1 - 10); p.lineTo(ax + 30, ay1 - 10); p.lineTo(ax, ay1 + 30); p.close(); c.drawPath(p, paint(HI, ga))
        fd = skia.Font(TF_BLACK, 44); c.drawString("DOWN", ax - 60, ay1 + 80, fd, paint(HI, ga))


# ---------------- world ----------------
def draw_shot(c, t):
    SHOTS[which(t)].draw(c, t, view_z(t), W / 2, H / 2 + (0.0 if which(t) == "c" else DY))


def overlays(c, t):
    # 1: nothing to push on
    if NOTHING - 0.2 < t < 3.9:
        wx, wy = tk("waist", t)
        u = eout(prog(t, NOTHING - 0.1, 0.5)); a = 1 - prog(t, 3.65, 0.25)
        dashed_ring(c, wx, wy, 330, u, 0.85 * a)
        tag(c, "NOTHING TO PUSH ON", 540, min(wy + 330, 1400), prog(t, PUSH - 0.15, 0.3) * a, HI, 48)
    # 2: not luck -> MYTH, rewind, FRONT then BACK
    stamp(c, "MYTH", 540, 1330, prog(t, LUCK + 0.15, 0.25) * (1 - prog(t, 4.85, 0.15)), rot=-8, size=110)
    rewind_icon(c, t, 4.25, 4.75)
    if 4.9 < t < 8.0:
        fx, fy = tk("front", t); bx, by = tk("back", t)
        callout(c, fx, fy, fx + 120, fy - 330, "FRONT HALF", ck(t, FRONT3 - 0.1, BACK4 - 0.15), right=False, col_=CYAN)
        callout(c, bx, by, bx + 60, by - 330, "BACK HALF", ck(t, BACK4 - 0.1, 7.95), right=True, col_=ORANGE)
    # 3: bend + two axes
    if 8.0 <= t < 11.5:
        wx, wy = tk("waist", t)
        callout(c, wx, wy, wx - 60, wy + 300, "BENDS HERE", ck(t, BENDS + 0.1, wt(6, 0) + 0.2), right=False)
        fx, fy = tk("front", t); bx, by = tk("back", t)
        tag(c, "FRONT", fx + 60, fy - 230, window(t, SPIN6 - 0.75, 11.45, 0.25, 0.2), CYAN)
        tag(c, "BACK", bx - 60, by - 230, window(t, SPIN6 - 0.6, 11.45, 0.25, 0.2), ORANGE)
    # 4: front legs tuck, front half whips round
    if 11.5 <= t < 15.1:
        px, py = tk("fpaw", t)
        callout(c, px, py, px + 150, py - 300, "LEGS IN", ck(t, IN7 - 0.2, WHIPS - 0.1), right=False, col_=CYAN)
        fx, fy = tk("front", t)
        tag(c, "FRONT SPINS", fx, fy + 330, window(t, WHIPS - 0.1, 15.05, 0.2, 0.2), CYAN, 50)
    # 5: back legs out, back half barely turns
    if 15.1 <= t < 18.75:
        px, py = tk("bpaw", t)
        callout(c, px, py, px - 60, py - 300, "LEGS OUT", ck(t, OUT9 - 0.25, BARELY - 0.1), right=True, col_=ORANGE)
        bx, by = tk("back", t)
        tag(c, "BARELY TURNS", bx, by + 330, window(t, BARELY - 0.05, 18.7, 0.2, 0.2), ORANGE, 50)
    # 6: swap
    if 18.75 <= t < 23.75:
        tag(c, "SWAP", 540, 1380, window(t, SWAPS - 0.05, BIN - 0.05, 0.15, 0.15) , "#ffffff", 64)
        px, py = tk("bpaw", t)
        callout(c, px, py, px - 40, py - 300, "BACK LEGS IN", ck(t, BIN - 0.05, FOUT - 0.15), right=True, col_=ORANGE)
        qx, qy = tk("fpaw", t)
        callout(c, qx, qy, qx + 40, qy + 330, "FRONT LEGS OUT", ck(t, FOUT - 0.05, CATCH - 0.25), right=False, col_=CYAN)
        bx, by = tk("back", t)
        tag(c, "BACK CATCHES UP", bx + 40, by - 300, window(t, CATCH - 0.15, 23.7, 0.2, 0.15), ORANGE, 50)
    # 7: inner ear
    inner_ear(c, t, EAR - 0.15, SPIN1 - 0.35)
    # 8: real speed + landing
    pill_top(c, t, "REAL SPEED", SPIN1 - 0.3, LANDS - 0.1)
    if t > LANDS:
        px, py = tk("fpaw", t)
        g = prog(t, LANDS + 0.05, 0.6)
        if 0 < g < 1:
            for side in (-1, 1):
                for j in range(8):
                    r_ = random.Random(j * 7 + (side > 0))
                    x = 540 + side * (120 + 380 * eout(g) * r_.uniform(0.4, 1.0)); y = py + 30 - 60 * math.sin(g * math.pi) * r_.uniform(0.3, 1)
                    c.drawCircle(x, y, 10 * (1 - g) + 3, paint("#d8e6f5", 0.55 * (1 - g), blur=3))
        stamp(c, "FEET FIRST", 540, 1400, prog(t, FEET - 0.05, 0.25), rot=-6, size=92, colr=HI)


def draw_world(c, t):
    if t < VEND:
        draw_shot(c, t); overlays(c, t)
        fl = 1 - prog(t, LANDS + 0.08, 0.18)
        if LANDS + 0.08 < t and fl > 0: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", 0.12 * fl))
        return
    SHOTS["a"].draw(c, t - VEND, BASE_Z, W / 2, H / 2 + DY)                         # hard cut back to the opening shot


KWCOL = {"flip": HI, "over": HI, "luck": RED_M, "front": CYAN, "half": CYAN, "back": ORANGE, "back.": ORANGE,
         "bends": HI, "spin": CYAN, "in": CYAN, "around": CYAN, "out": ORANGE, "turns": ORANGE, "swaps": HI,
         "catches": ORANGE, "up": ORANGE, "down": HI, "feet": MINTC}
CAPS = Captions(P, KWCOL, {"luck", "around", "feet"}, DUR)


def caption_strike(c, t):
    st = LUCK + 0.2
    if not (st < t < p0(3) + 0.45): return
    for o in CAPS.layouts[2]["words"]:
        if o["w"]["w"].lower().startswith("luck"):
            a = 1 - prog(t, p0(3) + 0.25, 0.16)
            marker_line(c, o["x"] - 12, o["y"] - 26, o["x"] + o["ww"] + 12, o["y"] - 30, eout(prog(t, st, 0.2)), 9, 1, 1.0 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    c.clear(skia.ColorSetRGB(3, 5, 9))
    sx = sy = 0
    for ti, amp0 in ((LUCK + 0.35, 9), (WHIPS + 0.2, 6), (LANDS + 0.08, 12), (FEET, 6)):
        d = t - ti
        if 0 <= d < 0.3:
            amp = amp0 * (1 - d / 0.3); sx += amp * math.sin(d * 97); sy += amp * math.cos(d * 83)
    c.save(); c.translate(sx, sy); draw_world(c, t); c.restore()
    vignette(c, False)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 660), paint(shader=linear((0, 0), (0, 660), [col("#05080c", 0.82), col("#05080c", 0.62), col("#05080c", 0)], [0, 0.62, 1])))
    if t < VEND:
        CAPS.draw(c, t, False)
        caption_strike(c, t)
    series_tab(c, t)
    grain(c, t, D)
    return surf.makeImageSnapshot().toarray()


def sfx_events():
    ev = [("hit", 0.0), ("whoosh", 0.05), ("whoosh", FLIP - 0.1), ("pop", NOTHING), ("tick", PUSH), ("paper", LUCK + 0.2),
          ("hit", LUCK + 0.35), ("whoosh", 4.25), ("pop", FRONT3 - 0.05), ("whoosh", FRONT3 + 0.1), ("pop", BACK4 - 0.05),
          ("whoosh", BACK4 + 0.05), ("whoosh", 7.95), ("pop", BENDS + 0.1), ("ding", SPIN6), ("pop", IN7 - 0.15),
          ("whoosh", WHIPS - 0.25), ("hit", WHIPS + 0.2), ("pop", OUT9 - 0.2), ("tick", BARELY), ("ding", TURNS),
          ("whoosh", SWAPS - 0.1), ("pop", BIN), ("pop", FOUT), ("whoosh", CATCH - 0.35), ("ding", CATCH + 0.4),
          ("whoosh", EAR - 0.3), ("pop", EAR - 0.05), ("tick", DOWN - 0.25), ("ding", DOWN),
          ("whoosh", SPIN1 - 0.1), ("whoosh", SWAP2), ("whoosh", SPIN3 - 0.05), ("riser", LANDS - 1.2), ("hit", LANDS + 0.08),
          ("pop", FEET), ("whoosh", VEND - 0.05)]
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
        tt = fi / FPS; near_cut = any(abs(tt - cu) < 1.0 / FPS for cu in (0.0, 3.95, 8.0, 23.75, VEND))
        pr.stdin.write(motion_blur_frame(frame, tt, n=1 if near_cut else int(os.environ.get("HIW_MB", "3"))).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.rename(tmp, out)
