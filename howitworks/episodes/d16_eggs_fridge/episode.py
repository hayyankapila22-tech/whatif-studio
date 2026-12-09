"""D16 — Why Europe doesn't fridge eggs (slate row 1). HOOK-FIRST format + FIRST PREMIUM BUILD (owner 2026-12-09):
Blender hero shots (shot_a = split USA fridge / Europe shelf, shot_b = bloom cut-away) composited with the lab engine,
motion blur, a drawn macro cross-section of the shell for the mechanism.
Shots: shot A split (already moving) -> USA / EUROPE tags -> red circle "don't" -> NOT A HABIT (MYTH + strike) -> spray on
the white egg "wash" -> push into the brown egg -> shot B: coat glows, quarter slides away (BLOOM) -> push into the shell:
macro cross-section (bloom film / shell crystals with pores / membrane) -> bacteria bounce off -> spray + foam, germs gone,
coat peels off, PORES OPEN -> bacteria slip in -> frost, 45 F / 7 C, bacteria slowed -> EUROPE: NO WASHING (X), coat
stays, bacteria bounce -> shot A shelf side -> fridge side KEEP COLD -> hard cut to the opening shot.
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> vo_full.mp3 -> timings.json (el_timings).
Sources (re-checked 2026-12-09): USDA ARS "How we store our eggs and why"; Mental Floss; ANSI blog (see script.py).
"""
import math, sys, os, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#E5332A"; HI = "#FFD92E"; CYAN = "#5FE3FF"; GERM = "#86E85E"; COLD = "#9FD8FF"; WARM = "#FFB36B"


def p0(i): return P[i]["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 in america eggs go in the fridge | 1 in europe they don't | 2 it's not a habit | 3 it's the wash
#  4 every egg is laid with a thin coat | 5 called the bloom | 6 it helps keep bacteria | 7 out of the shell
#  8 american eggs get washed to clean off germs | 9 and that strips the coat | 10 without it | 11 the egg has to stay cold
#  12 which slows bacteria down | 13 most of europe bans washing | 14 so the coat stays | 15 and eggs sit on a shelf
#  16 so if your eggs come cold | 17 keep them cold
AMERICA = wt(0, 1); FRIDGE = kw(0); L1 = p0(1); EUROPE = wt(1, 1); DONT = kw(1); L2 = p0(2); HABIT = kw(2)
L3 = p0(3); WASH = kw(3); L4 = p0(4); COAT = kw(4); L5 = p0(5); BLOOM = kw(5); L6 = p0(6); BACT = kw(6)
L7 = p0(7); SHELL7 = wt(7, 3); L8 = p0(8); WASHED = kw(8); GERMS = wt(8, 7); L9 = p0(9); STRIPS = kw(9)
L10 = p0(10); L11 = p0(11); COLD11 = kw(11); L12 = p0(12); SLOWS = wt(12, 1); DOWN = kw(12)
L13 = p0(13); BANS = kw(13); L14 = p0(14); STAYS = wt(14, 3); L15 = p0(15); SHELF = kw(15)
L16 = p0(16); COLD16 = kw(16); L17 = p0(17); COLD17 = kw(17)
VEND = P[-1]["t1"] + 0.38
TAB = 2.0

SHOT_A = Seq(f"{D}/shot_a", 0.0)
SHOT_B = Seq(f"{D}/shot_b", L4 - 0.4)
# shot A source geometry (540 x 960 at 50 %): egg centres for push-ins
EGG_L = (0.27, 0.50); EGG_R = (0.72, 0.50)          # fractions of the frame


# ---------------- docu accents (as d09-d15) ----------------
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


def tag(c, txt, x, y, k, colr="#ffffff", size=44):
    """small country tag (mute test), pops in"""
    if k <= 0: return
    s = eback(clamp(k)); f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 16, -size * 0.85, w / 2 + 16, size * 0.3), paint(colr))
    c.drawString(txt, -w / 2, 0, f, paint("#111111"))
    c.restore()


def ck(t, t0, t1):
    return window(t, t0, t1, 0.5, 0.2) * min(1, prog(t, t0, 0.5) * 3)


def series_tab(c, t):
    u = eout(prog(t, TAB, 0.3)) * (1 - prog(t, VEND - 0.2, 0.2))
    if u <= 0: return
    f = skia.Font(TF_BLACK, 34); s = "HOW IT WORKS"; w = f.measureText(s)
    c.drawRect(skia.Rect.MakeLTRB(60, 1490, 60 + (w + 36) * u, 1546), paint(HI))
    if u > 0.6: c.drawString(s, 78, 1530, f, paint("#111111"))


# ---------------- 2D atmosphere ----------------
def frost_particles(c, t, x0, x1, a=1.0, n=26, seed=3):
    if a <= 0: return
    for k in range(n):
        r = random.Random(seed + k)
        x = x0 + (r.random() * (x1 - x0) + 18 * math.sin(t * 0.7 + k)) % (x1 - x0)
        y = (r.uniform(300, 1700) - t * r.uniform(25, 60)) % 1500 + 300
        s = r.uniform(2, 5)
        c.drawCircle(x, y, s * 2.4, paint(COLD, 0.10 * a, blur=4)); c.drawCircle(x, y, s, paint("#ffffff", 0.55 * a))


def dust_warm(c, t, x0, x1, a=1.0, n=18, seed=40):
    if a <= 0: return
    for k in range(n):
        r = random.Random(seed + k)
        x = x0 + (r.random() * (x1 - x0) + 30 * math.sin(t * 0.4 + k)) % (x1 - x0)
        y = r.uniform(400, 1400) + 40 * math.sin(t * 0.5 + k * 1.7)
        c.drawCircle(x, y, r.uniform(1.5, 3.5), paint("#ffe2b8", 0.35 * a, blur=1.5))


def spray(c, t, t0, cx, cy, a=1.0, n=110, spread=260, seed=11):
    """water jet hitting a point: droplets + foam bubbles"""
    if a <= 0 or t < t0: return
    d = t - t0
    for k in range(n):
        r = random.Random(seed + k); ph = r.random()
        u = (d * 1.8 + ph) % 1.0
        ang = math.radians(r.uniform(-150, -30))
        sx, sy = cx - 560, cy - 300                       # nozzle (left)
        x = lerp(sx, cx + r.uniform(-spread, spread) * 0.4, u); y = lerp(sy, cy + r.uniform(-40, 40), u)
        x += math.cos(ang) * 30 * u; y += math.sin(ang) * 10 * u
        c.drawLine(x, y, x - 20, y - 26, paint("#d9f3ff", 0.8 * a * min(1, d * 4), stroke=5))
    sh = skia.Path(); sh.moveTo(cx - 580, cy - 320); sh.lineTo(cx - 540, cy - 350); sh.lineTo(cx + spread * 0.5, cy); sh.lineTo(cx - spread * 0.4, cy); sh.close()
    c.drawPath(sh, paint("#bfe9ff", 0.16 * a * min(1, d * 4), blur=12))
    for k in range(26):                                   # foam on the surface
        r = random.Random(900 + seed + k)
        bx = cx + r.uniform(-spread, spread); by = cy + r.uniform(-50, 30)
        g = clamp((d - r.uniform(0, 0.5)) * 3)
        if g <= 0: continue
        rr = r.uniform(8, 22) * g
        c.drawCircle(bx, by, rr, paint("#ffffff", 0.18 * a)); c.drawCircle(bx, by, rr, paint("#ffffff", 0.75 * a, stroke=2))
        c.drawCircle(bx - rr * 0.35, by - rr * 0.35, rr * 0.22, paint("#ffffff", 0.8 * a))


# ---------------- scene 1: the split hook (Blender shot A) ----------------
def shot_a(c, t, zoom=1.0, focus=(0.5, 0.5), sat=1.0, bright=1.0, tint=None, ts=None):
    ts = t if ts is None else ts
    fx, fy = focus[0] * W, focus[1] * H
    cx = lerp(W / 2, W / 2 + (W / 2 - fx) * (zoom - 1), 1.0); cy = H / 2 + (H / 2 - fy) * (zoom - 1)
    SHOT_A.draw(c, ts, zoom, cx, cy, sat=sat, bright=bright, tint=tint)


def keys_cam(t, keys, start):
    """piecewise eased camera: keys = [(t0, dur, z, fx, fy), ...] in time order; start = (z, fx, fy)"""
    z, fx, fy = start
    for t0, d, z1, fx1, fy1 in keys:
        u = eio(prog(t, t0, d))
        if u <= 0: break
        z, fx, fy = lerp(z, z1, u), lerp(fx, fx1, u), lerp(fy, fy1, u)
    return z, fx, fy


def hook_cam(t):
    ER, EL = (EGG_R[0] * W, EGG_R[1] * H), (EGG_L[0] * W, EGG_L[1] * H)
    z0 = 1.0 + 0.17 * eout(clamp((t + 0.25) / 2.9))
    keys = [(EUROPE - 0.05, 0.45, 1.30, ER[0] - 40, ER[1]),          # push to the shelf egg on "Europe"
            (L2 - 0.1, 0.4, 1.05, W / 2, H / 2),                      # pull back for "not a habit"
            (WASH - 0.12, 0.06, 1.6, EL[0] + 40, EL[1] - 40)]          # hard cut: close-up of the washed egg under the jet
    return keys_cam(t, keys, (z0, W / 2 + 40 * math.sin(t * 0.9), H / 2 + 20))


def apply_cam(c, z, fx, fy):
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-fx, -fy)


def grade_split(c, t):
    """colder, darker fridge side / warmer shelf side so the contrast reads with the sound off"""
    pm = skia.Paint(); pm.setBlendMode(skia.BlendMode.kMultiply); pm.setColor(skia.Color(184, 205, 232))
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W * 0.49, H + 200), pm)
    po = skia.Paint(); po.setBlendMode(skia.BlendMode.kOverlay); po.setColor(skia.Color4f(1.0, 0.6, 0.25, 0.30))
    c.drawRect(skia.Rect.MakeLTRB(W * 0.49, -200, W + 200, H + 200), po)
    c.drawRect(skia.Rect.MakeLTRB(-200, -200, W * 0.49, H + 200), paint(shader=linear((0, 0), (W * 0.49, 0), [col("#e8f6ff", 0.08), col("#e8f6ff", 0.0)])))
    for k in range(7):                                         # frost crystals on the fridge side edge
        r = random.Random(4000 + k)
        g_ = eout(clamp((t + 0.6) / 2.4 - k * 0.06))
        snowflake(c, r.uniform(10, 90), r.uniform(420, 1650), r.uniform(26, 58) * g_, 0.55, r.uniform(0, 1) + 0.05 * t)


def scene_hook(c, t, ts=None):
    ts = t if ts is None else ts
    live = ts is t or ts == t
    z, fx, fy = hook_cam(t) if live else hook_cam(ts)
    apply_cam(c, z, fx, fy)
    SHOT_A.draw(c, ts)
    grade_split(c, ts)
    pul = window(t, FRIDGE - 0.1, FRIDGE + 0.9, 0.2, 0.5) if live else 0
    if pul > 0:
        c.drawRect(skia.Rect.MakeLTRB(0, 0, W / 2, H), paint(shader=radial(W * 0.27, H * 0.5, 700, [col(COLD, 0.25 * pul), col(COLD, 0)])))
    if live:
        ex, ey = EGG_R[0] * W, EGG_R[1] * H
        marker_circle(c, ex, ey + 10, 190, 230, prog(t, DONT, 0.45), a=0.95 * (1 - prog(t, L2 + 0.3, 0.25)))
        spray(c, t, WASH - 0.15, EGG_L[0] * W + 30, EGG_L[1] * H - 40, a=window(t, WASH - 0.15, L4 + 0.2, 0.15, 0.3), n=190, spread=200)
    c.restore()
    frost_particles(c, t, 40, 530, 0.9)
    dust_warm(c, t, 560, 1040, 0.9)
    tag(c, "USA", 270, 620, 1.0, "#ffffff", 58)
    tag(c, "EUROPE", 810, 620, 1.0, "#ffffff", 58)


def scene_twist(c, t):
    scene_hook(c, t)
    xa = 1 - prog(t, L3 - 0.15, 0.25)
    stamp(c, "MYTH", 540, 1330, prog(t, HABIT + 0.35, 0.25) * xa, rot=-8, size=100)
    tag(c, "WASHED", 330, 1290, prog(t, WASH + 0.1, 0.3) * (1 - prog(t, L4 - 0.5, 0.2)), CYAN, 52)


def scene_push_brown(c, t):
    """whip from the washed egg to the shelf egg and dive in (streaky motion), then a flash cut to shot B"""
    q = eio(prog(t, L4 - 0.5, 0.42))
    ER, EL = (EGG_R[0] * W, EGG_R[1] * H), (EGG_L[0] * W, EGG_L[1] * H)
    z = lerp(1.6, 1.8, q); fx = lerp(EL[0] + 40, ER[0], q); fy = lerp(EL[1] - 40, ER[1], q)
    sp = math.sin(math.pi * q)                                   # streak strength (fastest mid-whip)
    for k in range(5):
        off = (k - 2) * 34 * sp
        c.saveLayerAlpha(None, int(255 * (0.36 if k != 2 else 1.0)))
        apply_cam(c, z, fx + off, fy); SHOT_A.draw(c, t); grade_split(c, t); c.restore()
        c.restore()
    dust_warm(c, t, 560, 1040, 0.9)


# ---------------- scene 2: the bloom (Blender shot B) ----------------
def scene_bloom(c, t):
    z = 1.0 + 0.03 * prog(t, L4, 4)
    SHOT_B.draw(c, t, z)
    # coat label on the glowing rim, then the cut-away labels
    callout(c, 96, 1060, 70, 1300, "THIN COAT", ck(t, COAT + 0.1, BLOOM - 0.1), right=False, col_=CYAN, size=46)
    callout(c, 96, 1060, 70, 1300, "THE BLOOM", ck(t, BLOOM + 0.05, L6 - 0.05), right=False, col_=CYAN, size=50)


# ---------------- scene 3+: macro cross-section of the shell ----------------
SURF_Y = 880; R_EGG = 2600; CXS, CYS = 540, SURF_Y + R_EGG
SHELL_T = 340; MEMB_T = 46; BLOOM_T = 22; DEPTH = 190
PORES = [120, 330, 540, 760, 960]


def arc_y(x, r):
    return CYS - math.sqrt(max(0.0, r * r - (x - CXS) ** 2))


def band(r_out, r_in):
    p = skia.Path(); n = 40
    for k in range(n + 1):
        x = -700 + k / n * (W + 1400); p.lineTo(x, arc_y(x, r_out)) if k else p.moveTo(x, arc_y(x, r_out))
    for k in range(n, -1, -1):
        x = -700 + k / n * (W + 1400); p.lineTo(x, arc_y(x, r_in))
    p.close(); return p


SHELL_P = band(R_EGG, R_EGG - SHELL_T)
MEMB_P = band(R_EGG - SHELL_T, R_EGG - SHELL_T - MEMB_T)
INSIDE_P = band(R_EGG - SHELL_T - MEMB_T, R_EGG - 1200)


def bloom_path(x0, x1):
    p = skia.Path(); n = 30
    if x1 <= x0: return p
    for k in range(n + 1):
        x = lerp(x0, x1, k / n); y = arc_y(x, R_EGG + BLOOM_T); p.lineTo(x, y) if k else p.moveTo(x, y)
    for k in range(n, -1, -1):
        x = lerp(x0, x1, k / n); p.lineTo(x, arc_y(x, R_EGG) + 2)
    p.close(); return p


def pore_path(x):
    """slightly wavy channel from the surface down through the shell"""
    p = skia.Path(); top = arc_y(x, R_EGG); bot = arc_y(x, R_EGG - SHELL_T)
    for side in (-1, 1):
        pass
    p.moveTo(x - 13, top)
    for k in range(1, 9):
        y = lerp(top, bot, k / 8); p.lineTo(x - 9 + 6 * math.sin(k * 1.3 + x), y)
    for k in range(8, -1, -1):
        y = lerp(top, bot, k / 8); p.lineTo(x + 9 + 6 * math.sin(k * 1.3 + x), y)
    p.lineTo(x + 13, top); p.close(); return p


def back_y(x):
    return arc_y(x, R_EGG + BLOOM_T) - DEPTH


def bx_(x):                                   # back edge is a little narrower (perspective)
    return 540 + (x - 540) * 0.86


def top_face(x0, x1, n=30):
    p = skia.Path()
    for k in range(n + 1):
        x = lerp(x0, x1, k / n); y = arc_y(x, R_EGG + BLOOM_T); p.lineTo(x, y) if k else p.moveTo(x, y)
    for k in range(n, -1, -1):
        x = lerp(x0, x1, k / n); p.lineTo(bx_(x), back_y(x))
    p.close(); return p


SURF_PORES = [(r.uniform(-700, W + 700), r.uniform(0.08, 0.95)) for r in [random.Random(1200 + k) for k in range(56)]]


def surf_pt(x, d):
    """point on the slab's top face: x along the front edge, d 0 (front) .. 1 (back)"""
    return lerp(x, bx_(x), d), lerp(arc_y(x, R_EGG + BLOOM_T), back_y(x), d)


def snowflake(c, x, y, r, a, rot=0.0):
    if a <= 0 or r <= 1: return
    for j in range(6):
        an = rot + j * math.pi / 3; ex, ey = x + r * math.cos(an), y + r * math.sin(an)
        c.drawLine(x, y, ex, ey, paint("#f2fbff", a, stroke=max(1.5, r * 0.07)))
        for b in (0.45, 0.7):
            bx, by = x + r * b * math.cos(an), y + r * b * math.sin(an)
            for sgn in (-1, 1):
                a2 = an + sgn * 0.7
                c.drawLine(bx, by, bx + r * 0.25 * math.cos(a2), by + r * 0.25 * math.sin(a2), paint("#f2fbff", a, stroke=max(1.2, r * 0.05)))
    c.drawCircle(x, y, r * 0.5, paint(COLD, 0.12 * a, blur=r * 0.3))


def cross_section(c, t, bloom_x=(-700, W + 700), cold=0.0, warm=0.0, pore_open=0.0, glow=0.0):
    # outside air
    c.drawRect(skia.Rect.MakeLTRB(-700, -700, W + 700, H + 700), paint(shader=linear((0, 0), (0, SURF_Y + 100), [col("#05080d"), col("#0d1621"), col("#16222f")])))
    if warm > 0: c.drawRect(skia.Rect.MakeLTRB(0, 0, W, SURF_Y + 60), paint(shader=radial(800, 300, 900, [col(WARM, 0.18 * warm), col(WARM, 0)])))
    # inside (egg white) + membrane
    c.drawPath(INSIDE_P, paint(shader=linear((0, SURF_Y + 320), (0, H), [col("#e9e4cf"), col("#cfc8a8"), col("#a89f7c")])))
    c.drawPath(MEMB_P, paint(shader=linear((0, SURF_Y + 300), (0, SURF_Y + 345), [col("#fbfaf5"), col("#dcd8c9")])))
    for k in range(40):
        r = random.Random(70 + k); x = r.uniform(0, W); y = arc_y(x, R_EGG - SHELL_T - r.uniform(5, 35))
        c.drawLine(x - 30, y, x + 30, y + r.uniform(-4, 4), paint("#bdb6a0", 0.5, stroke=2))
    yk = band(R_EGG - 900, R_EGG - 1400)
    c.drawPath(yk, paint(shader=linear((0, SURF_Y + 880), (0, H), [col("#ffb52e"), col("#f08a12")])))
    c.drawPath(yk, paint("#fff0c0", 0.6, stroke=4))
    for k in range(14):
        r = random.Random(1500 + k); x = r.uniform(60, 1020); y = r.uniform(SURF_Y + 420, SURF_Y + 820)
        rr = r.uniform(6, 16); c.drawCircle(x, y, rr, paint("#ffffff", 0.18)); c.drawCircle(x - rr * 0.3, y - rr * 0.3, rr * 0.3, paint("#ffffff", 0.4))
    # shell cut face: chalky mineral (the brown pigment is only on the outer surface), palisade crystals
    c.drawPath(SHELL_P, paint(shader=linear((0, SURF_Y - 20), (0, SURF_Y + SHELL_T), [col("#efe3cf"), col("#e2d0b3"), col("#c9b28e")])))
    c.save(); c.clipPath(SHELL_P, doAntiAlias=True)
    for k in range(215):                                   # crystal columns (irregular facets)
        r = random.Random(200 + k); x = -700 + k * 11.6 + r.uniform(-4, 4); wdt = r.uniform(9, 15)
        top = arc_y(x, R_EGG) + 14; bot = arc_y(x, R_EGG - SHELL_T)
        pth = skia.Path(); pth.moveTo(x - wdt / 2, top); pth.lineTo(x + wdt / 2, top + r.uniform(-6, 6))
        pth.lineTo(x + wdt / 2 + r.uniform(-5, 5), bot); pth.lineTo(x - wdt / 2 + r.uniform(-5, 5), bot); pth.close()
        tone = r.uniform(-1, 1)
        c.drawPath(pth, paint("#fff6e6" if tone > 0 else "#b89d76", abs(tone) * 0.22))
        c.drawPath(pth, paint("#a88d68", 0.22, stroke=1.2))
    for k in range(300):                                   # crystal sparkle
        r = random.Random(500 + k); x = r.uniform(-700, W + 700); y = arc_y(x, R_EGG - r.uniform(10, SHELL_T - 10))
        c.drawCircle(x, y, r.uniform(1.2, 3.2), paint("#ffffff", r.uniform(0.25, 0.6)))
    pig = band(R_EGG, R_EGG - 16)                          # thin brown pigment skin on the outside
    c.drawPath(pig, paint(shader=linear((0, SURF_Y - 20), (0, SURF_Y + 20), [col("#a85d34"), col("#7a3f1f")])))
    c.drawRect(skia.Rect.MakeLTRB(-700, 0, W + 700, H), paint(shader=linear((0, SURF_Y), (W, SURF_Y + SHELL_T), [col("#ffffff", 0.16), col("#000000", 0.0), col("#2a1a0a", 0.22)])))
    for y0, y1, a0 in ((SURF_Y + 10, SURF_Y + 60, 0.28), (SURF_Y + SHELL_T - 50, SURF_Y + SHELL_T, 0.22)):   # AO at the joints
        c.drawRect(skia.Rect.MakeLTRB(-700, y0 - 30, W + 700, y1 + 30), paint(shader=linear((0, y0), (0, y1), [col("#3a2412", a0 if y0 < SURF_Y + 100 else 0), col("#3a2412", 0 if y0 < SURF_Y + 100 else a0)])))
    c.restore()
    # pores
    for x in PORES:
        pp = pore_path(x)
        c.drawPath(pp, paint("#1a0d07", 0.92)); c.drawPath(pp, paint("#3a1d0f", 0.9, stroke=3))
    # 3D top face of the slab (the outside of the shell, receding)
    tf = top_face(-700, W + 700, 60)
    c.drawPath(tf, paint(shader=linear((0, SURF_Y - DEPTH), (0, SURF_Y), [col("#5a2e17"), col("#8a4a28"), col("#a85d34")])))
    c.save(); c.clipPath(tf, doAntiAlias=True)
    for k in range(340):
        r = random.Random(2000 + k); px, py = surf_pt(r.uniform(-700, W + 700), r.uniform(0, 1))
        c.drawCircle(px, py, r.uniform(1.5, 4), paint("#c98257" if k % 2 else "#4a230f", 0.35))
    x0, x1 = bloom_x
    for (px0, d) in SURF_PORES:                            # pore dots on the surface
        px, py = surf_pt(px0, d); rr = lerp(9, 5, d)
        cov = x0 <= px0 <= x1
        c.drawOval(skia.Rect.MakeLTRB(px - rr * 1.4, py - rr * 0.6, px + rr * 1.4, py + rr * 0.6), paint("#1a0d07", 0.55 if cov else 0.95))
        pass
    c.restore()
    c.drawPath(tf, paint("#000000", 0.35, stroke=2))
    # bloom: a glossy film on the top face + its cut edge on the front
    if x1 > x0:
        bf = top_face(x0, x1, 60)
        c.drawPath(bf, paint(shader=linear((0, SURF_Y - DEPTH), (0, SURF_Y), [col(CYAN, 0.22 + 0.25 * glow), col("#dffaff", 0.38 + 0.3 * glow)])))
        sw = (t * 0.25) % 1.6 - 0.3                       # slow specular sweep across the film
        c.save(); c.clipPath(bf, doAntiAlias=True)
        hx = lerp(-200, W + 200, sw)
        hp = skia.Path(); hp.moveTo(hx, SURF_Y - DEPTH - 20); hp.lineTo(hx + 90, SURF_Y - DEPTH - 20); hp.lineTo(hx - 40, SURF_Y + 40); hp.lineTo(hx - 130, SURF_Y + 40); hp.close()
        c.drawPath(hp, paint("#ffffff", 0.35, blur=14)); c.restore()
        bp = bloom_path(x0, x1)
        c.drawPath(bp, paint(CYAN, 0.25 + 0.35 * glow, blur=10 if glow > 0 else None))
        c.drawPath(bp, paint(shader=linear((0, SURF_Y - 30), (0, SURF_Y + 4), [col("#dffaff", 0.95), col(CYAN, 0.85)])))
        c.drawPath(bp, paint("#ffffff", 0.7, stroke=2))
    # cold: frost from the edges + ice crystals
    if cold > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(540, 900, 1100, [col(COLD, 0.0), col(COLD, 0.35 * cold)], [0.45, 1])))
        for k in range(16):
            r = random.Random(300 + k); side = k % 4
            x = [20, W - 20, r.uniform(0, W), 20][side]; y = [r.uniform(640, 1740), r.uniform(640, 1740), 1760, r.uniform(640, 1740)][side]
            snowflake(c, x, y, r.uniform(40, 95) * eout(clamp(cold * 1.3 - r.random() * 0.3)), 0.75 * cold, r.uniform(0, 1))


def germ(c, x, y, ang, s=1.0, a=1.0, frozen=0.0, t=0.0):
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(math.degrees(ang)); c.scale(s, s)
    body = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-26, -12, 26, 12), 12, 12)
    gcol = mixhex(GERM, "#cfeeff", frozen)
    for k in range(3):                                     # flagella
        p = skia.Path(); p.moveTo(-26, -6 + k * 6)
        for j in range(1, 6):
            p.lineTo(-26 - j * 8, -6 + k * 6 + 5 * math.sin(j * 1.4 + t * 18 * (1 - frozen)))
        c.drawPath(p, paint(gcol, 0.7 * a, stroke=2.5))
    sh_ = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-24, 10, 30, 26), 10, 10)
    c.drawRRect(sh_, paint("#000000", 0.35 * a, blur=7))
    c.drawRRect(body, paint(gcol, 0.25 * a, blur=8))
    c.drawRRect(body, paint(shader=linear((0, -12), (0, 12), [col("#ffffff", 0.9 * a), col(gcol, a), col(mixhex(gcol, "#1d5c12", 0.6), a)])))
    c.drawRRect(body, paint("#ffffff", 0.5 * a, stroke=2))
    c.drawOval(skia.Rect.MakeLTRB(-16, -9, 2, -3), paint("#ffffff", 0.75 * a, blur=1.5))
    for k in range(3): c.drawCircle(-8 + k * 9, 3 + (k % 2) * 2, 2.2, paint("#1d5c12", 0.35 * a))
    if frozen > 0:
        c.drawRRect(body, paint("#ffffff", 0.45 * frozen))
    c.restore()


GERMS_N = 9


def germs_bounce(c, t, t0, a=1.0, seed=10, speed=1.0, frozen=0.0):
    """germs drift down to the surface and bounce off the bloom"""
    for k in range(GERMS_N):
        r = random.Random(seed + k); x0 = 80 + k * 115 + r.uniform(-30, 30)
        ph = r.random(); per = r.uniform(1.6, 2.4)
        u = ((t - t0) * speed / per + ph) % 1.0
        top = r.uniform(610, 700); surf = surf_pt(x0, r.uniform(0.25, 0.85))[1] - 14
        y = lerp(top, surf, 1 - abs(1 - 2 * u) ** 1.6)
        x = x0 + 30 * math.sin(u * 6.28 + k)
        ang = (-0.3 if u > 0.5 else 0.3) + 0.2 * math.sin(t * 3 + k)
        germ(c, x, y, ang, 1.0, a, frozen, t)
        if abs(u - 0.5) < 0.06:                            # bounce flash
            c.drawCircle(x, surf + 10, 26, paint(CYAN, 0.45 * a, blur=8))


def germs_invade(c, t, t0, a=1.0, speed=1.0, frozen=0.0):
    """germs swim into the open pores (after the coat is gone)"""
    for k, x in enumerate(PORES):
        r = random.Random(60 + k); d = max(0.0, (t - t0) * speed - r.uniform(0, 0.4))
        top = arc_y(x, R_EGG)
        y = lerp(660 + r.uniform(-30, 30), top + 160, clamp(d / 1.6))
        xx = x + 18 * math.sin(t * 4 + k) * (1 - frozen)
        germ(c, xx, y, math.pi / 2 + 0.2 * math.sin(t * 3 + k) * (1 - frozen), 0.95, a, frozen, t if frozen < 1 else 0)


def scene_xsec_intro(c, t):
    """continuous push from shot B's cut edge into the shell macro"""
    q = eio(prog(t, L6 - 0.35, 0.55))
    if q < 1:
        SHOT_B.draw(c, t, 1.03 + 0.9 * q, W / 2 - 260 * q, H / 2 + 120 * q)
    if q > 0:
        c.saveLayerAlpha(None, int(255 * q))
        z = lerp(1.6, 1.0, eio(prog(t, L6 - 0.35, 0.9)))
        c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
        scene_xsec_body(c, t)
        c.restore(); c.restore()


def scene_xsec_body(c, t):
    cross_section(c, t, glow=window(t, BACT - 0.2, L8, 0.3, 0.3))
    germs_bounce(c, t, L6, a=eout(prog(t, BACT - 0.25, 0.4)))


def xs_cam(t):
    pore = (PORES[2], arc_y(PORES[2], R_EGG) - 100)
    z0 = 1.0 + 0.04 * prog(t, L6, 3)
    keys = [(L6 - 0.1, 3.0, 1.12, 700, 880),                     # slow track along the shell
            (WASHED - 0.32, 0.14, 1.24, 540, 820),                  # cut in tight for the wash
            (STRIPS - 0.1, 0.8, 1.24, 760, 820),                    # pan with the coat peeling off
            (L10 - 0.15, 0.55, 1.6, pore[0], pore[1]),              # dive at an open pore
            (COLD11 - 0.35, 0.6, 1.0, 540, 900),                    # pull back as the cold creeps in
            (DOWN - 0.2, 0.9, 1.1, 540, 860)]
    return keys_cam(t, keys, (z0, 540, 900))


def scene_xsec(c, t):
    z, cfx, cfy = xs_cam(t)
    S = lambda x, y: (540 + (x - cfx) * z, 900 + (y - cfy) * z)
    c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-cfx, -cfy)
    strip = eio(prog(t, STRIPS - 0.05, 0.75))                       # coat peels left -> right
    bx0 = lerp(0, W + 700, strip)
    cold = eout(prog(t, COLD11 - 0.2, 0.9))
    cross_section(c, t, (bx0 if bx0 > 0 else -700, W + 700), cold=cold, pore_open=eout(prog(t, STRIPS + 0.3, 0.4)),
                  glow=window(t, BACT - 0.2, L8 - 0.2, 0.3, 0.3))
    # peeled flakes
    if 0 < strip < 1.2 and t < L10 + 0.4:
        for k in range(22):
            r = random.Random(800 + k); fx = r.uniform(0, W)
            if fx > bx0: continue
            d = clamp((bx0 - fx) / 500)
            yy = arc_y(fx, R_EGG) - 10 - d * r.uniform(80, 260); xx = fx + d * r.uniform(-60, 60)
            c.save(); c.translate(xx, yy); c.rotate(d * r.uniform(-200, 200))
            c.drawRect(skia.Rect.MakeLTRB(-18, -4, 18, 4), paint(CYAN, 0.85 * (1 - d)))
            c.restore()
    # germs: bounce while the coat is on, washed away by the spray, then invade the open pores
    ga = eout(prog(t, BACT - 0.25, 0.4)) * (1 - eout(prog(t, GERMS - 0.1, 0.5)))
    if ga > 0: germs_bounce(c, t, L6, a=ga)
    fr = eout(prog(t, SLOWS - 0.1, 0.9))
    if t > L10 - 0.2:
        germs_invade(c, t, L10 - 0.2, a=eout(prog(t, L10 - 0.2, 0.3)), speed=lerp(1.0, 0.12, fr), frozen=fr)
    c.restore()
    # spray during "washed ... germs"
    sa = window(t, WASHED - 0.2, STRIPS + 0.5, 0.15, 0.3)
    spray(c, t, WASHED - 0.2, *S(540, SURF_Y - 30), a=sa, n=150, spread=420)
    # labels
    callout(c, *S(300, arc_y(300, R_EGG + BLOOM_T) - 6), 80, 620, "BLOOM", ck(t, BACT - 0.1, L8 - 0.2), right=False, col_=CYAN, size=46)
    stamp(c, "BLOCKED", 760, 700, prog(t, SHELL7, 0.25) * (1 - prog(t, L8 - 0.25, 0.2)), rot=-6, size=84, colr=GERM)
    tag(c, "USA WASH", 800, 1420, prog(t, WASHED, 0.3) * (1 - prog(t, STRIPS + 0.3, 0.2)), CYAN, 42)
    px, py = S(PORES[2], arc_y(PORES[2], R_EGG) + 40)
    marker_circle(c, px, py, 70 * z, 90 * z, prog(t, STRIPS + 0.45, 0.4), a=0.95 * (1 - prog(t, L10 + 0.4, 0.25)))
    callout(c, px + 40, py + 60, 1010, 1300, "PORES EXPOSED", ck(t, STRIPS + 0.55, L11 - 0.1), col_=RED_M, size=44)
    # cold: thermometer pill + SLOWED
    pill_a = ck(t, COLD11, L13 - 0.15)
    if pill_a > 0:
        f = skia.Font(TF_BLACK, 52); s = "45°F · 7°C"; w_ = f.measureText(s)
        c.drawRect(skia.Rect.MakeLTRB(540 - w_ / 2 - 24, 1290, 540 + w_ / 2 + 24, 1370), paint(COLD, pill_a))
        c.drawString(s, 540 - w_ / 2, 1350, f, paint("#0b1a2a", pill_a))
    stamp(c, "SLOWED", 540, 1220, prog(t, DOWN, 0.25) * (1 - prog(t, L13 - 0.25, 0.2)), rot=-6, size=88, colr=COLD)


def scene_europe(c, t):
    z = 1.04 + 0.04 * prog(t, L13, 3)
    c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
    cross_section(c, t, (-700, W + 700), warm=1.0, glow=window(t, STAYS - 0.2, SHELF - 0.1, 0.2, 0.3))
    germs_bounce(c, t, L13, a=eout(prog(t, L13 - 0.1, 0.4)), seed=30)
    c.restore()
    tag(c, "EUROPE", 270, 600, prog(t, L13 - 0.05, 0.3), "#ffffff")
    # NO WASHING: water drop icon + red X
    if t > BANS - 0.2:
        a = eout(prog(t, BANS - 0.2, 0.25)) * (1 - prog(t, STAYS - 0.2, 0.25))
        dx, dy = 800, 560
        drop = skia.Path(); drop.moveTo(dx, dy - 70); drop.cubicTo(dx + 60, dy, dx + 55, dy + 60, dx, dy + 62)
        drop.cubicTo(dx - 55, dy + 60, dx - 60, dy, dx, dy - 70); drop.close()
        c.drawPath(drop, paint(CYAN, 0.9 * a)); c.drawPath(drop, paint("#ffffff", a, stroke=4))
        marker_x(c, dx, dy, 90, prog(t, BANS + 0.05, 0.3), a=0.95 * a)
    stamp(c, "NO WASHING", 540, 1270, prog(t, BANS + 0.3, 0.25) * (1 - prog(t, SHELF - 0.4, 0.2)), rot=-6, size=84)
    callout(c, 640, arc_y(640, R_EGG + BLOOM_T) - 6, 1010, 600, "COAT STAYS", ck(t, STAYS - 0.05, L15 - 0.1), col_=CYAN, size=46)


def scene_shelf(c, t):
    """back to shot A: the shelf side"""
    q = eio(prog(t, L15 - 0.25, 0.6))
    ts = t - L15 + 1.2
    apply_cam(c, 1.0 + 0.32 * q, lerp(W / 2, EGG_R[0] * W, q), lerp(H / 2, EGG_R[1] * H, q)); SHOT_A.draw(c, ts); grade_split(c, 3.0); c.restore()
    dust_warm(c, t, 500, 1060, 1.0)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W * 0.38 - 200 * q, H), paint("#000000", 0.35 * q))
    callout(c, 760, 1250, 1010, 1330, "SHELF", ck(t, SHELF - 0.05, L16 - 0.1), col_=WARM, size=48)


def scene_payoff(c, t):
    q = eio(prog(t, L16 - 0.25, 0.7))
    ts = t - L16 + 2.0
    apply_cam(c, 1.0 + 0.32 * q, lerp(W / 2, EGG_L[0] * W, q), lerp(H / 2, EGG_L[1] * H, q)); SHOT_A.draw(c, ts); grade_split(c, 3.0); c.restore()
    frost_particles(c, t, 0, 700, 1.2)
    c.drawRect(skia.Rect.MakeLTRB(W * 0.62 + 200 * (1 - q), 0, W, H), paint("#000000", 0.35 * q))
    cg = window(t, COLD16 - 0.1, VEND, 0.3, 0.2)
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(W * 0.3, H * 0.5, 900, [col(COLD, 0.0), col(COLD, 0.28 * cg)], [0.3, 1])))
    stamp(c, "KEEP COLD", 540, 1290, prog(t, COLD17 + 0.05, 0.25), rot=-6, size=96, colr=COLD)


# ---------------- assembly ----------------
def xfade(c, t, t0, d, new, old):
    q = 1 - prog(t, t0, d)
    new(c, t)
    if q > 0:
        c.saveLayerAlpha(None, int(255 * q)); old(c, t); c.restore()


def draw_world(c, t):
    if t < L2 - 0.1: scene_hook(c, t); return
    if t < L4 - 0.5: scene_twist(c, t); return
    if t < L4 - 0.08: scene_push_brown(c, t); return
    if t < L6 - 0.35:
        scene_bloom(c, t)
        fl = 1 - prog(t, L4 - 0.08, 0.22)
        if fl > 0: c.drawRect(skia.Rect.MakeWH(W, H), paint("#ffffff", 0.55 * fl))
        return
    if t < L6 + 0.3: scene_xsec_intro(c, t); return
    if t < L13 - 0.25: scene_xsec(c, t); return
    if t < L15 - 0.25: xfade(c, t, L13 - 0.25, 0.3, scene_europe, scene_xsec); return
    if t < L16 - 0.25: xfade(c, t, L15 - 0.25, 0.3, scene_shelf, scene_europe); return
    if t < VEND: xfade(c, t, L16 - 0.25, 0.3, scene_payoff, scene_shelf); return
    scene_hook(c, t, ts=t - VEND)                 # hard cut back to the opening shot


KWCOL = {"fridge": COLD, "don't": RED_M, "habit": RED_M, "wash": CYAN, "coat": CYAN, "bloom": CYAN, "bacteria": GERM,
         "washed": CYAN, "strips": RED_M, "cold": COLD, "down": COLD, "bans": RED_M, "shelf": WARM}
CAPS = Captions(P, KWCOL, {"don't", "wash", "cold"}, DUR)


def caption_strike(c, t):
    st = HABIT + 0.25
    if not (st < t < L3 + 0.1): return
    for o in CAPS.layouts[2]["words"]:
        if o["w"]["w"].lower().startswith("habit"):
            a = 1 - prog(t, L3 - 0.12, 0.16)
            marker_line(c, o["x"] - 10, o["y"] - 22, o["x"] + o["ww"] + 10, o["y"] - 30, eout(prog(t, st, 0.25)), 12, 2, 0.95 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((HABIT + 0.4, 9), (STRIPS + 0.1, 8), (BANS + 0.3, 9), (COLD17 + 0.05, 7)):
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
    ev = [("hit", 0.0), ("whoosh", 0.05), ("pop", AMERICA), ("tick", FRIDGE), ("pop", EUROPE), ("paper", DONT),
          ("paper", HABIT + 0.25), ("hit", HABIT + 0.4), ("whoosh", WASH - 0.2), ("pop", WASH + 0.1), ("whoosh", L4 - 0.55),
          ("ding", COAT + 0.1), ("whoosh", BLOOM - 0.3), ("pop", BLOOM + 0.1), ("whoosh", L6 - 0.35), ("pop", BACT),
          ("hit", SHELL7), ("whoosh", WASHED - 0.2), ("paper", STRIPS), ("hit", STRIPS + 0.1), ("pop", STRIPS + 0.55),
          ("whoosh", L10 - 0.2), ("tick", COLD11), ("ding", COLD11 + 0.1), ("hit", DOWN), ("whoosh", L13 - 0.25),
          ("paper", BANS + 0.05), ("hit", BANS + 0.3), ("ding", STAYS), ("whoosh", L15 - 0.25), ("pop", SHELF),
          ("whoosh", L16 - 0.25), ("riser", COLD17 - 1.2), ("hit", COLD17 + 0.05), ("whoosh", VEND - 0.05)]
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
