"""D15 — The tiny hole in plane windows (slate row 1). HOOK-FIRST format (owner 2026-12-02, plan "Hook-First Shorts Plan").
Structure as d13/d14 (hook shot already moving, twist with red strike, one continuous camera move from the window into its
layers, docu accents, word-by-word captions, hard cut back to the opening shot); all parts drawn here.
Shots: plane window at dusk (clouds sliding, wing) -> push to the hole -> NOT A CRACK (cracks + red X + MYTH) -> the glass
turns and comes apart into 3 panes (one 3D rig: front -> 3/4 -> side) -> side cross-section: cabin air pushes, goes
through the hole, only the outer pane holds it -> outer pane breaks, middle = BACKUP -> cut to the window: fog, moisture
out the hole, NO FOG -> payoff window + SAFE -> hard cut to the opening shot.
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> vo_full.mp3 -> timings.json (el_timings).
Sources (re-checked 2026-12-09): Mental Floss "Why do airplane windows have tiny holes"; ScienceAlert "Here's why there's a
tiny hole in airplane windows" (GKN Aerospace); Time 4725944; GlobalAir 2025-08-22. Three panes; breather/bleed hole in the
middle pane; cabin pressure acts only on the outer pane; middle pane is the backup; the hole also stops the panes fogging.
"""
import math, sys, os, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#E5332A"; HI = "#FFD92E"; AIR = "#BFF1FF"; GREEN = "#3EE6A8"; PUSH = "#FF8A3D"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 there's a tiny hole in every plane window | 1 here's why | 2 it's not a crack | 3 it's a safety trick
#  4 your window is three panes | 5 and the hole is in the middle | 6 up high | 7 cabin air pushes out hard on the window
#  8 the hole lets that push through | 9 so only the outer pane holds it | 10 so the middle pane is a backup
#  11 if the outer one breaks | 12 the hole also lets moisture out | 13 so your window doesn't fog up
#  14 that tiny hole | 15 is keeping you safe the whole flight
HOLE0 = kw(0); L1 = p0(1); WHY = kw(1); L2 = p0(2); CRACK = kw(2); L3 = p0(3); SAFETY = kw(3)
L4 = p0(4); THREE = kw(4); L5 = p0(5); MIDDLE = kw(5); L6 = p0(6); L7 = p0(7); CABIN = wt(7, 0); OUT7 = kw(7)
L8 = p0(8); HOLE8 = wt(8, 1); THROUGH = kw(8); L9 = p0(9); OUTER = kw(9); HOLDS = wt(9, 4)
L10 = p0(10); BACKUP = kw(10); L11 = p0(11); BREAKS = kw(11); L12 = p0(12); MOIST = kw(12)
L13 = p0(13); FOG = kw(13); L14 = p0(14); L15 = p0(15); SAFE = kw(15)
VEND = P[-1]["t1"] + 0.38
TAB = 2.0


# ---------------- docu accents (as d09-d14) ----------------
def marker_line(c, x0, y0, x1, y1, u, w=22, wob=5, a=0.95):
    if u <= 0: return
    p = skia.Path(); p.moveTo(x0, y0)
    for s in range(1, 9):
        v = s / 8 * clamp(u); p.lineTo(lerp(x0, x1, v) + wob * math.sin(s * 1.7), lerp(y0, y1, v) + wob * math.cos(s * 2.3))
    c.drawPath(p, paint(RED_M, a, stroke=w))


def marker_x(c, cx, cy, r, u, a=0.95):
    for k, (p, q) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        marker_line(c, cx + p[0] * r, cy + p[1] * r, cx + q[0] * r, cy + q[1] * r, clamp(u * 2 - k), 26, a=a)


def marker_circle(c, cx, cy, rx, ry, u, w=14, a=0.95):
    if u <= 0 or a <= 0: return
    p = skia.Path(); n = 48; m = int(n * 1.12 * clamp(u)) + 1
    for k in range(m):
        an = -2.2 + k / n * 6.283
        rr = 1 + 0.06 * math.sin(k * 0.4) + 0.05 * k / n
        px, py = cx + rx * rr * math.cos(an), cy + ry * rr * math.sin(an)
        (p.moveTo if k == 0 else p.lineTo)(px, py)
    c.drawPath(p, paint(RED_M, a, stroke=w))


def stamp(c, txt, x, y, u, rot=-8, size=104, colr=RED_M):
    if u <= 0: return
    s = eback(clamp(u)); f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.35), paint("#0b0f14", 0.6))
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.35), paint(colr, 1, stroke=10))
    c.drawString(txt, -w / 2, 0, f, paint(colr))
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


def ck(t, t0, t1):
    return window(t, t0, t1, 0.5, 0.2) * min(1, prog(t, t0, 0.5) * 3)


def series_tab(c, t):
    u = eout(prog(t, TAB, 0.3)) * (1 - prog(t, VEND - 0.2, 0.2))
    if u <= 0: return
    f = skia.Font(TF_BLACK, 34); s = "HOW IT WORKS"; w = f.measureText(s)
    c.drawRect(skia.Rect.MakeLTRB(60, 1490, 60 + (w + 36) * u, 1546), paint(HI))
    if u > 0.6: c.drawString(s, 78, 1530, f, paint("#111111"))


# ---------------- the window (front view) ----------------
CX, CY = 540, 980                    # window centre on screen (camera 1.0)
GA, GB = 290, 410                    # glass half-width / half-height (pane size)
BA, BB = 352, 478                    # bezel half sizes
NSE = 3.4                            # superellipse power (rounded-rect plane window)
HOLE_Y = GB - 92                     # hole position on the middle pane (pane coords, from centre)


def se_pts(a, b, n=72, pw=NSE):
    pts = []
    for k in range(n):
        an = k / n * 2 * math.pi; cs, sn = math.cos(an), math.sin(an)
        pts.append((a * math.copysign(abs(cs) ** (2 / pw), cs), b * math.copysign(abs(sn) ** (2 / pw), sn)))
    return pts


def poly(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p


GLASS = poly([(CX + x, CY + y) for x, y in se_pts(GA, GB)])
BEZEL = poly([(CX + x, CY + y) for x, y in se_pts(BA, BB)])

CLOUDS = []
_r = random.Random(11)
for k in range(16):
    CLOUDS.append(dict(x=_r.uniform(0, 1500), y=_r.uniform(1080, 1390), s=_r.uniform(0.6, 1.25), sp=_r.uniform(0.8, 1.2),
                       puffs=[(_r.uniform(-120, 120), _r.uniform(-30, 20), _r.uniform(40, 85)) for _ in range(6)]))
HIGH = [dict(x=_r.uniform(0, 1500), y=_r.uniform(640, 820), w=_r.uniform(160, 320)) for _ in range(5)]


def sky(c, t, a=1.0, x0=CX - 420, x1=CX + 420, y0=CY - 520, y1=CY + 520, speed=150):
    """dusk sky + sliding clouds; drawn in screen space (clip outside)"""
    if a <= 0: return
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), paint(shader=linear((0, CY - 450), (0, CY + 420),
               [col("#13284f"), col("#2f5b98"), col("#7fa6d6"), col("#f2b072")], [0, 0.4, 0.72, 1])))
    c.drawCircle(CX + 150, CY + 300, 360, paint(shader=radial(CX + 150, CY + 300, 360, [col("#ffd7a0", 0.55), col("#ffd7a0", 0)])))
    for h in HIGH:
        x = (h["x"] - t * speed * 0.35) % 1700 - 300
        c.drawOval(skia.Rect.MakeXYWH(x, h["y"], h["w"], 18), paint("#ffffff", 0.18, blur=8))
    for cl in CLOUDS:
        x = (cl["x"] - t * speed * cl["sp"]) % 1800 - 350
        for px, py, pr in cl["puffs"]:
            r = pr * cl["s"]
            c.drawCircle(x + px * cl["s"], cl["y"] + py * cl["s"] + 14, r, paint("#9a7f86", 0.28, blur=16))
            c.drawCircle(x + px * cl["s"], cl["y"] + py * cl["s"], r, paint("#fff1e6", 0.85, blur=6))
    if a < 1: c.restore()


def wing(c, t):
    bob = 6 * math.sin(t * 1.7); ox, oy = 150, -40          # tip sits right of the hole, never behind it
    def P(x, y): return CX + x + ox, CY + y + oy + bob
    p = skia.Path(); p.moveTo(*P(420, 120)); p.lineTo(*P(-60, 330)); p.lineTo(*P(-120, 352))
    p.lineTo(*P(-90, 372)); p.lineTo(*P(420, 300)); p.close()
    c.drawPath(p, paint(shader=linear((0, CY + 110), (0, CY + 340), [col("#9aa6b6"), col("#4a5566"), col("#2a313c")])))
    c.drawLine(*P(420, 120), *P(-60, 330), paint("#e9f0f8", 0.8, stroke=4))
    wl = skia.Path(); wl.moveTo(*P(-60, 330)); wl.lineTo(*P(-92, 230)); wl.lineTo(*P(-70, 228)); wl.lineTo(*P(-30, 320)); wl.close()
    c.drawPath(wl, paint("#6b7788"))
    blink = 1 if (t * 1.1) % 1 < 0.12 else 0
    c.drawCircle(*P(-80, 236), 7, paint("#ff4d4d", 0.6 + 0.4 * blink))
    if blink: c.drawCircle(*P(-80, 236), 30, paint("#ff4d4d", 0.35, blur=10))


def cabin_wall(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(CX, CY, 1300, [col("#3a4350"), col("#232a33"), col("#11151b")], [0, 0.5, 1])))
    for yy in (380, 1660):
        c.drawLine(0, yy, W, yy + 30, paint("#000000", 0.35, stroke=6)); c.drawLine(0, yy + 4, W, yy + 34, paint("#5a6573", 0.4, stroke=2))


def shade(c, t, down=0.0):
    """window shade pulled down a little at the top of the glass"""
    y = CY - GB + 70 + down
    c.save(); c.clipPath(GLASS, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(CX - BA, CY - BB, CX + BA, y), paint(shader=linear((0, CY - BB), (0, y), [col("#c9ced5"), col("#e3e6ea")])))
    c.drawRect(skia.Rect.MakeLTRB(CX - BA, y - 14, CX + BA, y), paint("#aab1ba"))
    c.drawRect(skia.Rect.MakeLTRB(CX - 60, y - 6, CX + 60, y + 12), paint("#8d959f"))
    c.restore()


def fog_layer(c, t, amt, clear_u=0.0):
    """condensation on the glass: haze + droplets; clear_u wipes it towards the hole"""
    if amt <= 0: return
    c.save(); c.clipPath(GLASS, doAntiAlias=True)
    c.drawPath(GLASS, paint("#e8eef4", 0.62 * amt * (1 - clear_u), blur=10))
    rr = random.Random(77)
    hx, hy = CX, CY + HOLE_Y
    for k in range(90):
        x0, y0 = CX + rr.uniform(-GA, GA), CY + rr.uniform(-GB + 80, GB)
        u = clamp(clear_u * 1.6 - rr.random() * 0.6)
        x = lerp(x0, hx, eio(u)); y = lerp(y0, hy, eio(u)); r = rr.uniform(4, 11) * (1 - 0.6 * u)
        a = amt * (1 - u ** 3)
        c.drawCircle(x, y, r, paint("#ffffff", 0.75 * a)); c.drawCircle(x - r * 0.3, y - r * 0.3, r * 0.35, paint("#ffffff", 0.9 * a))
    c.restore()


def window_front(c, t, glow=0.0, hole_r=10, fog=0.0, fog_clear=0.0, cracks=0.0, shade_down=0.0):
    cabin_wall(c, t)
    # bezel (cabin lining around the window)
    c.drawPath(BEZEL, paint("#000000", 0.5, blur=26))
    c.drawPath(BEZEL, paint(shader=linear((0, CY - BB), (0, CY + BB), [col("#aeb6c1"), col("#7f8995"), col("#5b6470")])))
    c.drawPath(BEZEL, paint("#d9e0e8", 0.5, stroke=3))
    c.save(); c.clipPath(GLASS, doAntiAlias=True)
    sky(c, t); wing(c, t)
    # glass reflections
    for k, (dx, w_) in enumerate(((-160, 60), (-60, 22), (150, 34))):
        x = CX + dx + 40 * math.sin(t * 0.6 + k)
        p = skia.Path(); p.moveTo(x, CY - GB); p.lineTo(x + w_, CY - GB); p.lineTo(x + w_ - 160, CY + GB); p.lineTo(x - 160, CY + GB); p.close()
        c.drawPath(p, paint("#ffffff", 0.07))
    c.restore()
    shade(c, t, shade_down)
    # inner rim of the glass
    c.drawPath(GLASS, paint("#2a313b", 0.9, stroke=10)); c.drawPath(GLASS, paint("#ffffff", 0.25, stroke=3))
    fog_layer(c, t, fog, fog_clear)
    hole(c, CX, CY + HOLE_Y, hole_r, glow)
    if cracks > 0: crack_lines(c, CX, CY + HOLE_Y, cracks)


def hole(c, x, y, r, glow=0.0):
    if glow > 0:
        c.drawCircle(x, y, r * 6, paint(shader=radial(x, y, r * 6, [col(HI, 0.7 * glow), col(HI, 0)])))
    c.drawCircle(x, y, r + 3, paint("#ffffff", 0.55))
    c.drawCircle(x, y, r, paint("#1a1f26"))
    c.drawCircle(x - r * 0.3, y - r * 0.3, r * 0.3, paint("#ffffff", 0.5))


CRACKS = []
_rc = random.Random(5)
for k in range(9):
    an = k / 9 * 2 * math.pi + _rc.uniform(-0.2, 0.2); pts = [(0, 0)]; L = _rc.uniform(160, 300)
    for s in range(1, 7):
        d = L * s / 6; a2 = an + _rc.uniform(-0.25, 0.25)
        pts.append((d * math.cos(a2), d * math.sin(a2)))
    CRACKS.append(pts)


def crack_lines(c, x, y, u, a=1.0):
    for pts in CRACKS:
        m = clamp(u) * (len(pts) - 1)
        p = skia.Path(); p.moveTo(x, y)
        for i in range(1, len(pts)):
            f = clamp(m - (i - 1))
            if f <= 0: break
            px = lerp(pts[i - 1][0], pts[i][0], f); py = lerp(pts[i - 1][1], pts[i][1], f)
            p.lineTo(x + px, y + py)
        c.drawPath(p, paint("#ffffff", 0.45 * a, stroke=7, blur=3)); c.drawPath(p, paint("#ffffff", 0.95 * a, stroke=2.5))


def cam(c, z, fx, fy):
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-fx, -fy)


def to_screen(x, y, z, fx, fy):
    return 540 + (x - fx) * z, 1000 + (y - fy) * z


# ---------------- hook / twist ----------------
def hook_cam(t):
    z = 1.0 + 0.06 * clamp((t + 0.4) / 3.2)
    fx, fy = CX, CY + 20
    q = eio(prog(t, L1 - 0.15, 0.9))                       # "here's why": push towards the hole
    z = lerp(z, 1.75, q); fx = lerp(fx, CX, q); fy = lerp(fy, CY + HOLE_Y - 120, q)
    return z, fx, fy + 4 * math.sin(t * 2.1)


def scene_hook(c, t):
    z, fx, fy = hook_cam(t)
    cam(c, z, fx, fy)
    window_front(c, t, glow=0.0)
    c.restore()
    hx, hy = to_screen(CX, CY + HOLE_Y, z, fx, fy)
    marker_circle(c, hx, hy, 56 * z ** 0.5, 50 * z ** 0.5, prog(t, HOLE0 + 0.05, 0.45), a=0.95 * (1 - prog(t, L2 - 0.2, 0.2)))


def scene_twist(c, t):
    z, fx, fy = hook_cam(t)
    z += 0.08 * prog(t, L2, 4.5)
    cr = eout(prog(t, L2 - 0.05, 0.55)) * (1 - eio(prog(t, SAFETY - 0.25, 0.4)))
    gl = eout(prog(t, SAFETY - 0.1, 0.4))
    cam(c, z, fx, fy)
    window_front(c, t, glow=gl, cracks=cr)
    c.restore()
    hx, hy = to_screen(CX, CY + HOLE_Y, z, fx, fy)
    xa = 1 - prog(t, SAFETY - 0.3, 0.25)
    marker_x(c, hx, hy, 150, prog(t, CRACK + 0.15, 0.3), a=0.95 * xa)
    stamp(c, "MYTH", 330, 960, prog(t, CRACK + 0.4, 0.25) * xa, rot=-8, size=100)
    callout(c, hx + 30, hy - 20, 1010, 1180, "BREATHER HOLE", ck(t, SAFETY + 0.2, L4 + 0.1), col_=HI, size=46)


# ---------------- 3D pane rig: front -> 3/4 -> side ----------------
FOC = 2400.0
PANE = se_pts(GA, GB, 64)
NAMES = ["INNER", "MIDDLE", "OUTER"]


def proj(x, y, zd, th):
    X = x * math.cos(th) + zd * math.sin(th); Z = -x * math.sin(th) + zd * math.cos(th)
    s = FOC / (FOC + Z)
    return CX + X * s, CY + y * s, Z


def pane_path(zd, th, bow=0.0, dy=0.0):
    pts = []
    for x, y in PANE:
        zz = zd + bow * (1 - (y / GB) ** 2) * (1 - (x / GA) ** 2)
        X, Y, _ = proj(x, y + dy, zz, th); pts.append((X, Y))
    return poly(pts)


def rig_state(t):
    """th (rotation), sep (pane spacing), and per-scene extras, all from the timeline"""
    a1 = eio(prog(t, L4 - 0.1, 1.1))              # turn to 3/4 + separate
    a2 = eio(prog(t, L6 - 0.2, 1.2))              # turn to the side (cross-section)
    th = math.radians(lerp(0, 52, a1) + lerp(0, 36, a2))
    sep = lerp(0, 235, eout(prog(t, THREE - 0.15, 0.7))) + 75 * a2
    return th, sep, a1, a2


def rig_cam(t):
    """continues the hook push (z 1.83 on the hole) and eases back so the panes fill the frame"""
    q = eio(prog(t, L4 - 0.15, 1.2))
    z = lerp(1.83, 1.0, q); fx = CX; fy = lerp(CY + HOLE_Y - 120, CY + 20, q)
    pin = window(t, L8 - 0.1, L9 + 0.1, 0.7, 0.7)                 # push to the hole while the air goes through
    z = lerp(z, 1.32, eio(pin)); fx = lerp(fx, CX + 20, eio(pin)); fy = lerp(fy, CY + HOLE_Y - 150, eio(pin))
    z += 0.04 * prog(t, L10, 3)
    return z, fx, fy


def side_bg(c, t, a2, bx=CX):
    """dark backdrop; as the rig turns side-on: warm cabin on the left, night sky + clouds on the right"""
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(CX, CY, 1300, [col("#1a2330"), col("#0f151d"), col("#07090d")], [0, 0.55, 1])))
    if a2 <= 0: return
    c.saveLayerAlpha(None, int(255 * a2))
    c.drawRect(skia.Rect.MakeLTRB(-400, -400, bx, H + 400), paint(shader=linear((-400, 0), (CX, 0), [col("#2b1d17"), col("#3b2a20")])))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(bx, -400, W + 600, H + 400))
    c.drawRect(skia.Rect.MakeLTRB(bx, -400, W + 600, H + 400), paint(shader=linear((0, 0), (0, H), [col("#0d1b36"), col("#24467a"), col("#4f6fa0")])))
    for cl in CLOUDS[:9]:
        x = (cl["x"] - t * 260 * cl["sp"]) % 1600 + CX - 200
        y = cl["y"] - 500 + (cl["x"] % 700)
        for px, py, pr in cl["puffs"]:
            c.drawCircle(x + px * 0.8, y + py * 0.8, pr * 0.8, paint("#dbe6f5", 0.35, blur=10))
    for k in range(18):                                   # speed streaks: we're flying
        r = random.Random(300 + k); x = (r.uniform(0, 900) - t * 900) % 900 + CX + 40
        y = r.uniform(300, 1700)
        c.drawLine(x, y, x + 90, y, paint("#ffffff", 0.12, stroke=3))
    c.restore()
    c.restore()


def draw_pane(c, t, i, zd, th, glow_col=None, glow=0.0, bow=0.0, alpha=1.0, label=0.0, crack=0.0):
    pth = pane_path(zd, th, bow)
    if alpha <= 0: return
    c.saveLayerAlpha(None, int(255 * alpha))
    side = math.sin(th)
    c.drawPath(pth, paint(shader=linear((CX - 300, CY - GB), (CX + 300, CY + GB), [col("#d6f3ff", 0.30), col("#9fd6f0", 0.14), col("#ffffff", 0.26)])))
    edge = mixhex("#e8f7ff", glow_col, glow) if glow_col else "#e8f7ff"
    if glow > 0:
        c.drawPath(pth, paint(glow_col, 0.6 * glow, stroke=26, blur=12))
    c.drawPath(pth, paint(edge, 0.95, stroke=5 + 5 * side))
    if crack > 0:
        X, Y, _ = proj(0, -60, zd, th)
        crack_lines(c, X, Y, crack, 0.9)
    c.restore()


def rig(c, t, th, sep, hole_glow=0.0, bows=(0, 0, 0), glows=((None, 0), (None, 0), (None, 0)), outer_gone=0.0, labels=0.0):
    zs = [-sep, 0.0, sep]
    order = sorted(range(3), key=lambda i: -proj(0, 0, zs[i], th)[2])      # far first
    for i in order:
        if i == 2 and outer_gone > 0:
            shatter(c, t, zs[2], th, outer_gone); continue
        draw_pane(c, t, i, zs[i], th, glows[i][0], glows[i][1], bows[i])
        if i == 1:
            hx, hy, _ = proj(0, HOLE_Y, zs[1], th)
            hole(c, hx, hy, 11, hole_glow)


SHARDS = []
_rs = random.Random(9)
for k in range(26):
    SHARDS.append(dict(y=_rs.uniform(-GB + 30, GB - 30), h=_rs.uniform(40, 90), vx=_rs.uniform(500, 1200), vy=_rs.uniform(-260, 260),
                       rot=_rs.uniform(-400, 400)))


def shatter(c, t, zd, th, u):
    """outer pane breaks: shards fly out to the sky side"""
    d = max(0.0, t - BREAKS)
    for s in SHARDS:
        X, Y, _ = proj(0, s["y"], zd, th)
        x = X + s["vx"] * d; y = Y + s["vy"] * d + 500 * d * d
        a = clamp(1 - d / 0.9)
        if a <= 0: continue
        c.save(); c.translate(x, y); c.rotate(s["rot"] * d)
        c.drawRect(skia.Rect.MakeXYWH(-6, -s["h"] / 2, 12, s["h"]), paint("#e8f7ff", 0.85 * a))
        c.restore()


def pane_labels(c, t, th, sep, z, fx, fy, a):
    if a <= 0: return
    zs = [-sep, 0.0, sep]
    f = skia.Font(TF_BLACK, 34)
    for i in range(3):
        k = eback(prog(t, THREE + 0.05 + 0.18 * i, 0.3))
        if k <= 0: continue
        X, Y, _ = proj(0, -GB, zs[i], th)
        sx, sy = to_screen(X, Y, z, fx, fy)
        s = NAMES[i]; w = f.measureText(s)
        cl = HI if (i == 1 and t > MIDDLE - 0.1) else "#ffffff"
        c.save(); c.translate(sx, sy - 40); c.scale(k, k)
        c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 10, -34, w / 2 + 10, 12), paint(cl, a))
        c.drawString(s, -w / 2, 2, f, paint("#111111", a))
        c.restore()


def scene_panes(c, t):
    th, sep, a1, a2 = rig_state(t)
    z, fx, fy = rig_cam(t)
    side_bg(c, t, a2, to_screen(proj(0, 0, sep, th)[0] + 30, 0, z, fx, fy)[0])
    cam(c, z, fx, fy)
    # the window's sky stays inside the glass while the rig starts to turn, then fades
    sa = 1 - eio(prog(t, L4 + 0.05, 0.6))
    if sa > 0:
        c.save(); c.clipPath(pane_path(sep, th), doAntiAlias=True); sky(c, t, sa); wing(c, t); c.restore()
    mid_hi = eout(prog(t, MIDDLE - 0.15, 0.35)) * (1 - prog(t, L6 + 0.3, 0.4))
    rig(c, t, th, sep, hole_glow=mid_hi, glows=((None, 0), (HI, mid_hi), (None, 0)))
    c.restore()
    pane_labels(c, t, th, sep, z, fx, fy, 1 - prog(t, L6 + 0.6, 0.3))
    hx, hy, _ = proj(0, HOLE_Y, 0.0, th); hx, hy = to_screen(hx, hy, z, fx, fy)
    marker_circle(c, hx, hy, 52, 46, prog(t, MIDDLE + 0.1, 0.4), a=0.95 * (1 - prog(t, L6 - 0.1, 0.25)))


# ---------------- side cross-section: pressure ----------------
def cabin_air(c, t, n, xmin, xmax, a, jig=6, seed=400):
    if a <= 0: return
    for k in range(n):
        r = random.Random(seed + k)
        x = lerp(xmin, xmax, r.random()); y = r.uniform(CY - GB + 40, CY + GB - 20)
        x += jig * math.sin(t * 9 + k); y += jig * math.cos(t * 11 + k * 1.3)
        c.drawCircle(x, y, 9, paint("#ffffff", 0.9 * a)); c.drawCircle(x, y, 17, paint(PUSH, 0.25 * a))


def arrows(c, t, x_tip, a, colr=PUSH, n=3, length=230):
    if a <= 0: return
    for k in range(n):
        y = CY - 260 + k * 230
        wob = 14 * math.sin(t * 7 + k)
        x1 = x_tip - 18 + wob; x0 = x1 - length
        c.drawLine(x0, y, x1 - 40, y, paint(colr, a, stroke=30))
        p = skia.Path(); p.moveTo(x1, y); p.lineTo(x1 - 62, y - 44); p.lineTo(x1 - 62, y + 44); p.close()
        c.drawPath(p, paint(colr, a))


def plane_wall(c, X):
    """fuselage wall around the window: lining (cabin side) .. metal skin (sky side), cut open above and below the glass"""
    x0, x1 = X[0] - 50, X[2] + 46
    for y0, y1 in ((CY - GB - 92, CY - GB - 18), (CY + GB + 18, CY + GB + 92)):
        c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), paint(shader=linear((x0, 0), (x1, 0), [col("#b9b3a8"), col("#59616d"), col("#8e99a8")])))
        c.drawRect(skia.Rect.MakeLTRB(x1 - 22, y0, x1, y1), paint("#c9d3df"))                     # metal skin
        c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), paint("#0b0f14", 0.8, stroke=4))
        for xx in X:                                                                                  # rubber seals
            c.drawRect(skia.Rect.MakeLTRB(xx - 16, (y1 - 26) if y0 < CY else y0, xx + 16, y1 if y0 < CY else (y0 + 26)), paint("#15181d"))


def scene_side(c, t):
    th, sep, a1, a2 = rig_state(t)
    z, fx, fy = rig_cam(t)
    zs = [-sep, 0.0, sep]
    X = [proj(0, 0, zz, th)[0] for zz in zs]               # pane x positions (camera space)
    side_bg(c, t, 1.0, to_screen(X[2] + 30, 0, z, fx, fy)[0])
    push = eout(prog(t, OUT7 - 0.15, 0.4))
    thr = prog(t, THROUGH - 0.35, 1.3)                    # air through the hole
    outer_on = eout(prog(t, OUTER - 0.2, 0.4))
    broke = prog(t, BREAKS - 0.02, 0.05)
    mid_load = push * (1 - outer_on) + broke
    cam(c, z, fx, fy)
    plane_wall(c, X)
    # cabin air (left of the middle pane; the inner pane is not airtight)
    cabin_air(c, t, 46, X[0] - 520, X[1] - 30, eout(prog(t, CABIN - 0.2, 0.4)))
    # air through the hole fills the gap between middle and outer
    hx, hy, _ = proj(0, HOLE_Y, 0.0, th)
    if thr > 0:
        for k in range(34):
            r = random.Random(600 + k); ph = r.random()
            u = clamp(thr * 1.5 - ph * 0.6)
            if u <= 0: continue
            tx = lerp(X[1] + 30, X[2] - 30, r.random()); ty = r.uniform(CY - GB + 40, CY + GB - 20)
            px = lerp(hx - 20, tx, eio(u)); py = lerp(hy, ty, eio(u))
            px += 5 * math.sin(t * 9 + k); py += 5 * math.cos(t * 11 + k)
            c.drawCircle(px, py, 9, paint("#ffffff", 0.9)); c.drawCircle(px, py, 17, paint(PUSH, 0.25))
        if thr < 1:
            for k in range(6):                            # jet through the hole
                u = (t * 2.4 + k / 6) % 1
                c.drawCircle(lerp(hx - 60, hx + 60, u), hy + 4 * math.sin(k), 7, paint(AIR, 0.9 * (1 - thr)))
    rig(c, t, th, sep, hole_glow=window(t, HOLE8 - 0.1, L9 + 0.2, 0.2, 0.3),
        bows=(0, 34 * mid_load, 40 * outer_on * (1 - broke)),
        glows=((None, 0), (GREEN, max(0.8 * mid_load, 0.7 * window(t, BACKUP - 0.2, L12, 0.3, 0.2))) if (broke > 0 or t > BACKUP - 0.2) else (RED_M, 0.5 * push * (1 - outer_on)), (HI, outer_on)),
        outer_gone=broke)
    c.restore()
    # arrows: push on the middle pane, then (after the hole) on the outer pane, then on the middle again when it breaks
    sx = lambda xx: to_screen(xx, 0, z, fx, fy)[0]
    tgt = lerp(sx(X[1]), sx(X[2]), eio(prog(t, OUTER - 0.3, 0.45)))
    tgt = lerp(tgt, sx(X[1]), eio(prog(t, BREAKS + 0.05, 0.35)))
    arr_a = push * (1 - 0.85 * window(t, L8 - 0.2, L9 - 0.1, 0.25, 0.3))
    c.save(); c.translate(0, 0); arrows(c, t, tgt, arr_a); c.restore()
    # labels
    cx_, cy_ = to_screen(X[0] - 300, CY - 200, z, fx, fy)
    callout(c, cx_, cy_, 90, 700, "CABIN AIR", ck(t, CABIN, L8 - 0.2), right=False, col_=PUSH, size=46)
    if t < L8 + 0.2:
        f = skia.Font(TF_BLACK, 40); s = "UP HIGH"; a = window(t, L6 + 0.2, L7 + 0.5, 0.3, 0.3)
        if a > 0:
            w_ = f.measureText(s); x0 = 990 - w_
            c.drawRect(skia.Rect.MakeLTRB(x0 - 12, 1240, 1002, 1294), paint("#ffffff", a)); c.drawString(s, x0, 1282, f, paint("#111111", a))
    hsx, hsy = to_screen(hx, hy, z, fx, fy)
    callout(c, hsx, hsy, 1000, hsy + 110, "THE HOLE", ck(t, HOLE8 - 0.05, L9 - 0.2), col_=HI, size=44)
    osx, osy = to_screen(X[2], CY - 220, z, fx, fy)
    callout(c, osx + 10, osy, 1010, 640, "OUTER PANE", ck(t, OUTER - 0.05, HOLDS - 0.05), col_=HI, size=44)
    callout(c, osx + 10, osy + 520, 1010, 1478, "HOLDS IT", ck(t, HOLDS, L10 - 0.05), col_=HI, size=46)
    msx, msy = to_screen(X[1], CY, z, fx, fy)
    stamp(c, "BACKUP", msx - 110, 1300, prog(t, BACKUP + 0.1, 0.25) * (1 - prog(t, L12 - 0.25, 0.2)), rot=-7, size=92, colr=GREEN)
    callout(c, msx, msy - 250, 1010, 640, "STILL HOLDS", ck(t, BREAKS + 0.45, L12 - 0.1), col_=GREEN, size=44)


def scene_rig(c, t):
    if t < L6 + 0.6:
        scene_panes(c, t)
        q = prog(t, L6 + 0.1, 0.5)
        if q > 0:
            c.saveLayerAlpha(None, int(255 * eio(q))); scene_side(c, t); c.restore()
    else:
        scene_side(c, t)


# ---------------- fog + payoff (front view again) ----------------
def scene_fog(c, t):
    z = 1.12 + 0.07 * prog(t, L12 - 0.2, 3.2)
    fx, fy = CX, CY + 40
    fog = eout(prog(t, L12 - 0.25, 0.6))
    clr = eio(prog(t, MOIST - 0.1, FOG - MOIST + 0.35))
    cam(c, z, fx, fy)
    window_front(c, t, glow=0.6 * window(t, MOIST - 0.2, FOG + 0.3, 0.2, 0.3), fog=fog, fog_clear=clr)
    c.restore()
    hx, hy = to_screen(CX, CY + HOLE_Y, z, fx, fy)
    callout(c, hx + 20, hy + 10, 1010, 1240, "MOISTURE OUT", ck(t, MOIST - 0.05, FOG - 0.1), col_=AIR, size=44)
    stamp(c, "NO FOG", 540, 1300, prog(t, FOG + 0.15, 0.25) * (1 - prog(t, L14 - 0.2, 0.2)), rot=-6, size=96, colr=AIR)


def scene_payoff(c, t):
    z = 1.0 + 0.05 * prog(t, L14 - 0.2, 3.2)
    cam(c, z, CX, CY + 20)
    window_front(c, t, glow=eout(prog(t, L14 + 0.1, 0.5)))
    c.restore()
    hx, hy = to_screen(CX, CY + HOLE_Y, z, CX, CY + 20)
    marker_circle(c, hx, hy, 56, 50, prog(t, wt(14, 2) - 0.05, 0.45), a=0.9)
    stamp(c, "SAFE", 760, 1290, prog(t, SAFE + 0.1, 0.25), rot=-7, size=100, colr=GREEN)


# ---------------- assembly ----------------
def xfade(c, t, t0, d, new, old):
    q = 1 - prog(t, t0, d)
    new(c, t)
    if q > 0:
        c.saveLayerAlpha(None, int(255 * q)); old(c, t); c.restore()


def draw_world(c, t):
    if t < L2 - 0.1: scene_hook(c, t); return
    if t < L4 - 0.1: scene_twist(c, t); return
    if t < L12 - 0.25: xfade(c, t, L4 - 0.1, 0.35, scene_rig, scene_twist); return
    if t < L14 - 0.2: xfade(c, t, L12 - 0.25, 0.2, scene_fog, scene_rig); return
    if t < VEND: xfade(c, t, L14 - 0.2, 0.25, scene_payoff, scene_fog); return
    scene_hook(c, t - DUR)                 # hard cut back to the opening shot


KWCOL = {"hole": HI, "why": "#FFFFFF", "crack": RED_M, "safety": HI, "three": HI, "middle": HI, "outer": HI, "out": PUSH,
         "through": AIR, "backup": GREEN, "breaks": RED_M, "moisture": AIR, "fog": AIR, "safe": GREEN}
CAPS = Captions(P, KWCOL, {"hole", "crack", "safe"}, DUR)


def caption_strike(c, t):
    """red marker strike through 'crack' in the line-2 caption (the twist)"""
    st = CRACK + 0.25
    if not (st < t < L3 + 0.1): return
    for o in CAPS.layouts[2]["words"]:
        if o["w"]["w"].lower().startswith("crack"):
            a = 1 - prog(t, L3 - 0.12, 0.16)
            marker_line(c, o["x"] - 10, o["y"] - 22, o["x"] + o["ww"] + 10, o["y"] - 30, eout(prog(t, st, 0.25)), 12, 2, 0.95 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((CRACK + 0.1, 10), (OUT7 + 0.05, 8), (BREAKS + 0.02, 14), (SAFE + 0.1, 7)):
        d = t - ti
        if 0 <= d < 0.3:
            amp = amp0 * (1 - d / 0.3); sx += amp * math.sin(d * 97); sy += amp * math.cos(d * 83)
    # gentle turbulence on the window shots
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
    ev = [("hit", 0.0), ("whoosh", 0.05), ("paper", HOLE0 + 0.05), ("whoosh", L1 - 0.1), ("hit", CRACK + 0.1),
          ("paper", CRACK + 0.2), ("hit", CRACK + 0.4), ("ding", SAFETY), ("whoosh", L4 - 0.1), ("pop", THREE + 0.05),
          ("pop", THREE + 0.23), ("pop", THREE + 0.41), ("paper", MIDDLE + 0.1), ("whoosh", L6 - 0.2), ("pop", CABIN),
          ("hit", OUT7 + 0.05), ("whoosh", L8 - 0.1), ("pop", THROUGH), ("tick", OUTER), ("ding", HOLDS),
          ("hit", BACKUP + 0.1), ("hit", BREAKS + 0.02), ("paper", BREAKS + 0.05), ("whoosh", L12 - 0.25),
          ("pop", MOIST), ("hit", FOG + 0.15), ("whoosh", L14 - 0.2), ("riser", SAFE - 1.2), ("hit", SAFE + 0.1),
          ("ding", SAFE + 0.12), ("whoosh", VEND - 0.05)]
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
