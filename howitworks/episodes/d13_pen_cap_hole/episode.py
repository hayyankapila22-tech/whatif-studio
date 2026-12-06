"""D13 — The hole in your pen cap (slate row 1). HOOK-FIRST format (owner 2026-12-02, plan "Hook-First Shorts Plan").
Structure as d12 (hook shot already moving, twist with red strike, one continuous outside-to-inside zoom, docu accents,
word-by-word captions, hard cut back to the opening shot); all parts drawn here.
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> vo_full.mp3 -> timings.json via tools/el_timings.py.
Sources (re-checked 2026-12-07):
 - Snopes "Do pen caps have holes to prevent choking?" (true): BIC FAQ "Our vented caps comply with international safety
   standards ISO11540 ... minimize the risk to children from accidental inhalation of pen caps."
 - Make Tech Easier "BIC Cristal cap hole / ISO 11540": standard met by one hole, several holes/air channels or a cap too
   big to inhale; the barrel hole "balances the pressure inside and outside the pen, pushes the ink towards the tip".
 - Mental Floss "Surprising reason why pen caps have tiny holes": caps get inhaled while chewed; vent lets air through.
Owner rules: plain words, no studies on screen.
"""
import math, sys, os, json, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
RED_M = "#E5332A"; HI = "#FFD92E"; CAPB = "#1F66E5"; CAPB_D = "#0A2C7A"; CAPB_L = "#7FB2FF"; AIR = "#BFF1FF"
INK_C = "#2B4BFF"; FLESH = "#E58A8A"; FLESH_D = "#7A2E3A"; GREEN = "#1fb98a"; SKIN = "#2a3a4c"


def p0(i): return P[i]["t0"]
def p1(i): return P[i]["t1"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 your pen cap has a hole for a reason | 1 it's not for the ink | 2 it's so you can still breathe
#   3 chew one | 4 and it can slip into your windpipe | 5 a solid cap would seal it shut | 6 like a cork
#   7 the hole lets air slip past | 8 so you can keep breathing | 9 there's a safety rule for it | 10 small caps need a hole
#   11 or air grooves | 12 the hole on the pen's side | 13 that lets air in | 14 so ink keeps flowing
#   15 so that tiny hole isn't a flaw | 16 it's a lifesaver
HOLE0 = kw(0); L1 = p0(1); INKW = kw(1); L2 = p0(2); BREATHE = kw(2)
L3 = p0(3); L4 = p0(4); SLIP = wt(4, 3); WINDPIPE = kw(4)
L5 = p0(5); SOLID = wt(5, 1); SEAL = kw(5); L6 = p0(6); CORK = kw(6)
L7 = p0(7); HOLE7 = wt(7, 1); AIRW = kw(7); L8 = p0(8); BREATHING = kw(8)
L9 = p0(9); SAFETY = kw(9); L10 = p0(10); HOLE10 = wt(10, 4); L11 = p0(11); GROOVES = kw(11)
L12 = p0(12); SIDE = kw(12); L13 = p0(13); AIRIN = wt(13, 2); L14 = p0(14); INK14 = kw(14)
L15 = p0(15); TINY = wt(15, 2); FLAW = kw(15); L16 = p0(16); LIFESAVER = kw(16)
VEND = P[-1]["t1"] + 0.38          # voice ends -> hard cut back to the opening shot
TAB = 2.0


def bg_dark(c, t, tint="#5F9BFF"):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(W / 2, H * 0.52, 1300, [col("#14202c"), col("#0d141d"), col("#06090d")], [0, 0.55, 1])))
    c.drawCircle(820 + 30 * math.sin(t * 0.5), 760, 560, paint(shader=radial(820, 760, 560, [col(tint, 0.12), col(tint, 0)])))
    c.drawCircle(220, 1420 + 30 * math.sin(t * 0.4 + 1), 600, paint(shader=radial(220, 1420, 600, [col("#8C7BFF", 0.08), col("#8C7BFF", 0)])))


# ---------------- the pen cap ----------------
def pen_cap(c, x, y, L, R, ang, spin, hole=1.0, grooves=0.0, a=1.0, shadow=True):
    """glossy blue cap, centre (x, y); local +x axis points to the closed tip (with the vent hole). spin = roll angle."""
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(ang)
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    if shadow:
        c.drawRoundRect(skia.Rect.MakeLTRB(-L / 2 - R * 0.3, -R * 0.6, L / 2 + R * 0.5, R * 1.5), R, R, paint("#000000", 0.38, blur=max(8, R * 0.3)))
    sn, cs = math.sin(spin), math.cos(spin)

    def clip(front):
        cy = R * 1.02 * sn; th = R * 0.30 * (0.55 + 0.45 * abs(cs))
        colr = "#d9e6ff" if front else "#5a7bb8"
        x0, x1 = -L / 2 + R * 0.35, L / 2 - R * 1.05
        c.drawRoundRect(skia.Rect.MakeLTRB(x1 - R * 0.1, min(0, cy) - th * 0.5, x1 + R * 0.45, max(0, cy) + th * 0.5), th * 0.4, th * 0.4, paint(colr, 0.95))
        c.drawRoundRect(skia.Rect.MakeLTRB(x0, cy - th / 2, x1 + R * 0.2, cy + th / 2), th / 2, th / 2, paint(shader=linear((0, cy - th / 2), (0, cy + th / 2), [col("#ffffff" if front else "#6d8cc4"), col(colr), col("#7a96c8" if front else "#3e5a90")])))
        c.drawCircle(x0 + th * 0.2, cy, th * 0.62, paint(colr))
    if cs < 0: clip(False)
    Rt = R * 0.8
    body = skia.Path(); body.moveTo(L / 2, -Rt); body.lineTo(-L / 2, -R)
    body.arcTo(skia.Rect.MakeLTRB(-L / 2 - R * 0.42, -R, -L / 2 + R * 0.42, R), 270, -180, False)
    body.lineTo(L / 2, Rt); body.close()
    c.drawPath(body, paint(shader=linear((0, -R), (0, R), [col(CAPB_D), col(CAPB), col(CAPB_L), col(CAPB), col("#061a4d")], [0, 0.18, 0.33, 0.66, 1])))
    # rolling ribs (sell the spin)
    c.save(); c.clipPath(body, doAntiAlias=True)
    for k in range(5):
        ph = (spin * 0.9 + k * 1.2566) % 6.283
        if math.cos(ph) > 0:
            yy = R * 0.92 * math.sin(ph)
            c.drawLine(-L / 2 + R * 0.2, yy, L / 2 - R * 0.25, yy, paint("#000000", 0.10 * math.cos(ph), stroke=max(2, R * 0.05)))
    c.drawLine(-L / 2 + R * 0.25, -R * 0.5, L / 2 - R * 0.35, -R * 0.42, paint("#ffffff", 0.32, stroke=max(3, R * 0.13), blur=max(2, R * 0.05)))
    c.restore()
    if grooves > 0:
        for gy in (-0.55, 0.0, 0.55):
            c.drawLine(L / 2 - R * 2.6, gy * R * 0.88, L / 2 - R * 0.05, gy * Rt, paint("#03112e", 0.85 * grooves, stroke=max(3, R * 0.11)))
            c.drawLine(L / 2 - R * 2.6, gy * R * 0.88 - R * 0.07, L / 2 - R * 0.05, gy * Rt - R * 0.07, paint("#9cc4ff", 0.5 * grooves, stroke=max(1.5, R * 0.03)))
    # the closed tip, seen end-on
    tip = skia.Rect.MakeLTRB(L / 2 - Rt * 0.42, -Rt, L / 2 + Rt * 0.42, Rt)
    c.drawOval(tip, paint(shader=radial(L / 2 - R * 0.1, -R * 0.3, R * 1.2, [col("#a9cbff"), col("#3f83f0"), col(CAPB_D)], [0, 0.5, 1])))
    c.drawOval(tip, paint("#ffffff", 0.45, stroke=max(2, R * 0.03)))
    if grooves > 0:
        for gy in (-0.55, 0.0, 0.55):
            gx = L / 2 + Rt * 0.42 * math.sqrt(max(0, 1 - gy * gy)) - R * 0.04
            c.drawOval(skia.Rect.MakeLTRB(gx - R * 0.06, gy * Rt - R * 0.08, gx + R * 0.06, gy * Rt + R * 0.08), paint("#03112e", grooves))
    if hole > 0:
        hr = Rt * 0.26 * hole
        hb = skia.Rect.MakeLTRB(L / 2 - hr * 0.5, -hr, L / 2 + hr * 0.5, hr)
        c.drawOval(hb, paint("#020409"))
        c.drawOval(hb, paint("#0b2a66", 0.9, stroke=max(2, R * 0.03)))
        c.drawArc(hb, 200, 120, False, paint("#cfe2ff", 0.7, stroke=max(1.5, R * 0.025)))
    if cs >= 0: clip(True)
    if a < 1: c.restore()
    c.restore()


def tip_xy(x, y, L, ang, s=1.0):
    r = math.radians(ang)
    return x + L / 2 * s * math.cos(r), y + L / 2 * s * math.sin(r)


# ---------------- docu accents (as d09-d12) ----------------
def marker_line(c, x0, y0, x1, y1, u, w=22, wob=5, a=0.95):
    if u <= 0: return
    p = skia.Path(); p.moveTo(x0, y0)
    for s in range(1, 9):
        v = s / 8 * clamp(u); p.lineTo(lerp(x0, x1, v) + wob * math.sin(s * 1.7), lerp(y0, y1, v) + wob * math.cos(s * 2.3))
    c.drawPath(p, paint(RED_M, a, stroke=w))


def marker_x(c, cx, cy, r, u):
    for k, (a, b) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        marker_line(c, cx + a[0] * r, cy + a[1] * r, cx + b[0] * r, cy + b[1] * r, clamp(u * 2 - k), 26)


def marker_circle(c, cx, cy, rx, ry, u, w=14, a=0.95):
    """hand-drawn red ring, slightly more than one turn"""
    if u <= 0: return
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
    """callout progress: grows in from t0, leaves at t1"""
    return window(t, t0, t1, 0.5, 0.2) * min(1, prog(t, t0, 0.5) * 3)


def series_tab(c, t):
    u = eout(prog(t, TAB, 0.3)) * (1 - prog(t, VEND - 0.2, 0.2))
    if u <= 0: return
    f = skia.Font(TF_BLACK, 34); s = "HOW IT WORKS"; w = f.measureText(s)
    c.drawRect(skia.Rect.MakeLTRB(60, 1490, 60 + (w + 36) * u, 1546), paint(HI))
    if u > 0.6: c.drawString(s, 78, 1530, f, paint("#111111"))


def air_streaks(c, t, pts_fn, n, a=1.0, seed=0, speed=0.8, colr=AIR):
    """n particles travelling along pts_fn(u, k) -> (x, y) or None; drawn with a short tail"""
    if a <= 0: return
    for k in range(n):
        ph = random.Random(seed + k).random()
        u = (t * speed + ph) % 1.0
        p_ = pts_fn(u, k); q_ = pts_fn(max(0, u - 0.035), k)
        if p_ is None or q_ is None: continue
        fa = a * min(1, u * 6, (1 - u) * 6)
        c.drawLine(q_[0], q_[1], p_[0], p_[1], paint(colr, 0.6 * fa, stroke=10))
        c.drawCircle(p_[0], p_[1], 8, paint("#ffffff", 0.95 * fa))


# ---------------- hook / payoff: the cap flying at the camera ----------------
def cap_pose(t):
    """frame 0: cap already rolling + flying toward the camera; settles at full size ~1.6 s"""
    tt = max(t, -0.5)
    u = eout(clamp((tt + 0.5) / 2.1))
    s = lerp(0.72, 1.0, u)
    ang = lerp(-38, -26, u) + 2.5 * math.sin(tt * 1.7)
    spin = tt * lerp(7.0, 2.2, u) + 0.6
    return s, ang, spin


def hook_shot(c, t, extra=0.0):
    bg_dark(c, t)
    s, ang, spin = cap_pose(t)
    x, y = 540 - 20 * (1 - s), 1010 + 120 * (1 - s)
    z = 1.0 + extra
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    for k in range(12):                       # speed streaks while it flies in
        r = random.Random(k); fa = 0.25 * (1 - s) / 0.28
        if fa > 0.01:
            yy = r.uniform(620, 1400); xx = (r.uniform(-200, 1200) + t * 900) % 1400 - 160
            c.drawLine(xx, yy, xx - 160, yy + 70, paint("#9fc2ff", fa, stroke=4))
    pen_cap(c, x, y, 740 * s, 125 * s, ang, spin)
    c.restore()
    return (x, y, 740 * s, ang, z)


def hole_ring(c, pose, u, t=0.0):
    x, y, L, ang, z = pose
    hx, hy = tip_xy(x, y, L, ang)
    hx = 540 + (hx - 540) * z; hy = 1000 + (hy - 1000) * z
    marker_circle(c, hx, hy, 70 * z, 70 * z, u)


# ---------------- twist: not ink -> air ----------------
def scene_twist(c, t):
    bg_dark(c, t)
    s, ang, spin = cap_pose(t)
    push = eio(prog(t, L1 - 0.1, 1.6))
    x, y, L, R = 540, 1010, 740, 125
    hx, hy = tip_xy(x, y, L, ang)
    z = lerp(1.0, 1.55, push) + 0.03 * prog(t, L2, 3)
    fx, fy = lerp(540, hx - 120, push), lerp(1000, hy + 60, push)
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-fx, -fy)
    # air pouring OUT through the vent (breathe)
    ra = math.radians(ang); dx, dy = math.cos(ra), math.sin(ra)
    def through(u, k):
        off = (k % 5 - 2) * 26
        d = lerp(-L * 0.55, 360, u)
        nx, ny = -dy, dx
        sp = off * (1 - min(1, max(0, (d - 0) / 60))) * 0 + off * clamp((d - 30) / 200) if d > 0 else off * 0.15
        if -L * 0.45 < d < 0: return None
        return hx + dx * d + nx * sp, hy + dy * d + ny * sp
    pen_cap(c, x, y, L, R, ang, spin)
    air_streaks(c, t, through, 40, eout(prog(t, BREATHE - 0.25, 0.4)), 5, 0.9)
    c.restore()
    hxs, hys = 540 + (hx - fx) * z, 1000 + (hy - fy) * z
    marker_circle(c, hxs, hys, 70 * z, 70 * z, 1.0 - prog(t, L2 - 0.2, 0.2))
    # the ink idea gets crossed out
    ia = window(t, L1 + 0.05, BREATHE - 0.1, 0.25, 0.25)
    if ia > 0:
        dx_, dy_ = 790, 1250
        drop = skia.Path(); drop.moveTo(dx_, dy_ - 150)
        drop.cubicTo(dx_ + 40, dy_ - 70, dx_ + 105, dy_ - 10, dx_ + 105, dy_ + 50)
        drop.cubicTo(dx_ + 105, dy_ + 115, dx_ + 55, dy_ + 160, dx_, dy_ + 160)
        drop.cubicTo(dx_ - 55, dy_ + 160, dx_ - 105, dy_ + 115, dx_ - 105, dy_ + 50)
        drop.cubicTo(dx_ - 105, dy_ - 10, dx_ - 40, dy_ - 70, dx_, dy_ - 150); drop.close()
        sc = eback(prog(t, L1 + 0.05, 0.3))
        c.save(); c.translate(dx_, dy_); c.scale(sc, sc); c.translate(-dx_, -dy_)
        c.drawPath(drop, paint(shader=radial(dx_ - 30, dy_, 180, [col("#7f97ff", ia), col(INK_C, ia), col("#0d1a7a", ia)], [0, 0.5, 1])))
        c.drawCircle(dx_ - 40, dy_ + 30, 22, paint("#ffffff", 0.55 * ia))
        c.restore()
        c.saveLayerAlpha(None, int(255 * ia))
        marker_x(c, dx_, dy_ + 10, 150, prog(t, INKW + 0.05, 0.35))
        stamp(c, "MYTH", dx_ - 20, dy_ + 270, prog(t, INKW + 0.3, 0.25), rot=-8, size=96)
        c.restore()
    callout(c, hxs + 60, hys + 30, 990, hys + 330, "AIR", ck(t, BREATHE - 0.1, L3 - 0.2), col_=AIR)


# ---------------- head -> windpipe (the continuous zoom) ----------------
def head_path():
    p = skia.Path(); p.moveTo(420, 1760)
    p.cubicTo(390, 1450, 230, 1260, 240, 900)
    p.cubicTo(250, 560, 520, 420, 700, 520)
    p.cubicTo(780, 570, 805, 660, 792, 725)
    p.lineTo(885, 858); p.cubicTo(880, 875, 850, 885, 805, 885)
    p.cubicTo(825, 900, 832, 920, 818, 936); p.lineTo(792, 948)
    p.cubicTo(826, 962, 828, 992, 805, 1004)
    p.cubicTo(822, 1062, 792, 1112, 722, 1122)
    p.cubicTo(682, 1132, 664, 1152, 664, 1205); p.lineTo(690, 1760); p.close()
    return p


HEAD = head_path()
WP_X0, WP_X1 = 588, 648                 # windpipe inside the neck (head coords)
CAP_TRACK = [(905, 948), (820, 950), (700, 958), (630, 1010), (612, 1090), (618, 1180), (618, 1260)]


def track(u):
    u = clamp(u) * (len(CAP_TRACK) - 1); i = min(int(u), len(CAP_TRACK) - 2); f = u - i
    (x0, y0), (x1, y1) = CAP_TRACK[i], CAP_TRACK[i + 1]
    return lerp(x0, x1, f), lerp(y0, y1, f), math.degrees(math.atan2(y1 - y0, x1 - x0))


def head_scene(c, t, xray):
    c.drawPath(HEAD, paint(shader=linear((240, 0), (885, 0), [col("#1d2938"), col("#33475e"), col("#3d5571")])))
    c.drawPath(HEAD, paint("#8fb6e0", 0.35, stroke=4))
    if xray > 0:
        c.save(); c.clipPath(HEAD, doAntiAlias=True)
        c.drawPath(HEAD, paint("#0b1420", 0.55 * xray))
        # mouth + throat cavity
        th = skia.Path(); th.moveTo(800, 930); th.cubicTo(720, 925, 640, 930, 600, 990)
        th.cubicTo(575, 1040, 585, 1100, WP_X0, 1160); th.lineTo(WP_X0, 1800); th.lineTo(WP_X1, 1800); th.lineTo(WP_X1, 1160)
        th.cubicTo(650, 1100, 660, 1030, 700, 990); th.cubicTo(730, 965, 770, 965, 800, 968); th.close()
        c.drawPath(th, paint(FLESH, 0.75 * xray))
        c.drawPath(th, paint("#ffd0d0", 0.8 * xray, stroke=4))
        # food pipe behind
        fp = skia.Path(); fp.moveTo(600, 1010); fp.cubicTo(545, 1060, 530, 1120, 530, 1200); fp.lineTo(530, 1800)
        c.drawPath(fp, paint(FLESH_D, 0.85 * xray, stroke=48))
        for k in range(14):                    # windpipe rings
            yy = 1175 + k * 34
            c.drawLine(WP_X0 - 6, yy, WP_X1 + 6, yy, paint("#ffe6e6", 0.85 * xray, stroke=9))
        c.restore()
    c.drawCircle(735, 700, 16, paint("#cfe2ff", 0.8))     # eye


def scene_head(c, t):
    bg_dark(c, t)
    zu = eio(prog(t, WINDPIPE - 0.3, 1.0))      # push into the windpipe
    z = lerp(1.08, 9.0, zu) + 0.04 * prog(t, L3, 2)
    fx, fy = lerp(650, 618, zu), lerp(1000, 1265, zu)
    c.save(); c.translate(540, lerp(1000, 1000, zu)); c.scale(z, z); c.translate(-fx, -fy)
    xr = eout(prog(t, SLIP - 0.35, 0.4))
    head_scene(c, t, xr)
    su = eio(prog(t, SLIP - 0.05, WINDPIPE + 0.25 - SLIP))
    cx, cy, ca = track(su)
    if su <= 0: cx, cy, ca = 905 + 10 * math.sin(t * 9), 948 + 4 * math.cos(t * 13), 4 * math.sin(t * 9)   # being chewed
    if su >= 1: ca = 90
    pen_cap(c, cx, cy, 92, 25, ca if 0 < su < 1 else (ca if su >= 1 else 180 + ca), t * 3, shadow=False)
    c.restore()
    callout(c, (618 - fx) * z + 540, (1200 - fy) * z + 1000, 990, 1340, "WINDPIPE", ck(t, WINDPIPE - 0.05, WINDPIPE + 0.6), col_=FLESH)


# ---------------- inside the windpipe ----------------
TB_X0, TB_X1, TB_Y0, TB_Y1 = 330, 750, 380, 1800
CAP_T = dict(x=540, y=1000, L=560, R=196)


def tube_bg(c, t, z=1.0, fy=1000):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=linear((0, 0), (W, 0), [col("#2a0d14"), col("#4a1621"), col("#2a0d14")])))
    for k in range(9):                              # soft tissue blobs either side
        r = random.Random(70 + k)
        c.drawCircle(r.choice([r.uniform(30, 240), r.uniform(840, 1050)]), r.uniform(300, 1800), r.uniform(60, 140), paint("#6a2433", 0.35, blur=30))
    # tube wall (lit inside)
    c.drawRect(skia.Rect.MakeLTRB(TB_X0 - 70, TB_Y0, TB_X1 + 70, TB_Y1), paint(shader=linear((TB_X0 - 70, 0), (TB_X1 + 70, 0), [col("#8a3344"), col(FLESH), col("#3b1018"), col("#3b1018"), col(FLESH), col("#8a3344")], [0, 0.1, 0.17, 0.83, 0.9, 1])))
    c.drawRect(skia.Rect.MakeLTRB(TB_X0, TB_Y0, TB_X1, TB_Y1), paint(shader=radial(540, 1000, 700, [col("#5a1d2a"), col("#2b0b12")])))
    for k in range(16):                             # cartilage rings
        yy = TB_Y0 + 20 + k * 92 + (t * 6) % 92 * 0
        c.drawRoundRect(skia.Rect.MakeLTRB(TB_X0 - 70, yy, TB_X1 + 70, yy + 34), 16, 16, paint(shader=linear((0, yy), (0, yy + 34), [col("#ffe3e3", 0.85), col("#f2b3b8", 0.8)])))
        c.drawRect(skia.Rect.MakeLTRB(TB_X0, yy - 2, TB_X1, yy + 36), paint("#2b0b12", 0.78))
        arc = skia.Path(); arc.moveTo(TB_X0, yy + 17); arc.quadTo(540, yy + 60, TB_X1, yy + 17)
        c.drawPath(arc, paint("#f2b3b8", 0.16, stroke=16))
    for x_ in (TB_X0, TB_X1):
        c.drawLine(x_, TB_Y0, x_, TB_Y1, paint("#ffd6d6", 0.55, stroke=5))


def scene_tube(c, t):
    z = lerp(1.15, 1.0, eout(prog(t, WINDPIPE + 0.2, 1.2))) + 0.03 * prog(t, L5, 6)
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    tube_bg(c, t)
    X, Y, L, R = CAP_T["x"], CAP_T["y"], CAP_T["L"], CAP_T["R"]
    top, tipy = Y - L / 2, Y + L / 2
    open_ = eout(prog(t, HOLE7 - 0.1, 0.5))            # vent appears on "the hole"
    flow = open_
    # air from above: piles up on the solid cap, streams through the hole once it's there
    for k in range(48):
        r = random.Random(300 + k)
        bx = r.uniform(TB_X0 + 25, TB_X1 - 25)
        u = (t * 0.32 + r.random()) % 1.0
        yfree = lerp(TB_Y0 - 40, TB_Y1 + 60, u)
        pile = top - 22 - (k % 6) * 30 - r.uniform(0, 8)
        x_, y_ = bx + 6 * math.sin(t * 4 + k), yfree
        show = True
        if yfree > pile - 10:
            if flow < 0.5:                             # blocked: jiggle in place above the cap
                y_ = pile + 4 * math.sin(t * 7 + k); x_ = bx + 5 * math.sin(t * 9 + k)
            else:                                      # squeezes through the vent
                if yfree < tipy + 10: show = False
                else:
                    v = clamp((yfree - tipy) / 320)
                    x_ = lerp(X, bx, v); y_ = yfree
        if not show: continue
        fa = 0.85 * min(1, u * 8)
        c.drawLine(x_, y_ - 26, x_, y_, paint(AIR, 0.45 * fa, stroke=7)); c.drawCircle(x_, y_, 6, paint("#ffffff", fa))
    if flow > 0.3:                                     # bright jet out of the vent
        for k in range(10):
            u = (t * 1.4 + k / 10) % 1
            jy = tipy + 30 + u * 380; jx = X + (k % 3 - 1) * 22 * u * 3
            c.drawCircle(jx, jy, 8 * (1 - u * 0.5), paint("#ffffff", 0.8 * flow * (1 - u)))
    pen_cap(c, X, Y, L, R, 90, 1.2 + 0.1 * math.sin(t), hole=open_)
    c.restore()
    # accents
    cap_tip = 1000 + (tipy - 1000) * z
    marker_x(c, 540, cap_tip - 30, 135, prog(t, SEAL + 0.05, 0.35) * (1 - prog(t, HOLE7 - 0.3, 0.2)))
    stamp(c, "SEALED", 610, 1480, prog(t, SEAL + 0.3, 0.25) * (1 - prog(t, HOLE7 - 0.3, 0.2)), rot=-6, size=92)
    # cork badge
    cb = ck(t, CORK - 0.1, L7 - 0.15)
    if cb > 0:
        bx, by, br = 845, 760, 125 * eback(min(1, cb * 1.5))
        c.drawCircle(bx, by, br, paint("#0b0f14", 0.85)); c.drawCircle(bx, by, br, paint("#ffffff", 0.9, stroke=6))
        c.save(); c.translate(bx, by); c.scale(br / 125, br / 125)
        c.drawRoundRect(skia.Rect.MakeLTRB(-34, -20, 34, 95), 10, 10, paint("#3fa36b", 0.85))     # bottle neck
        c.drawRoundRect(skia.Rect.MakeLTRB(-27, -70, 27, 10), 8, 8, paint(shader=linear((-27, 0), (27, 0), [col("#a4703f"), col("#d9a56a"), col("#8c5c30")])))
        for k in range(5): c.drawCircle(-14 + (k * 13) % 30, -50 + k * 11, 3, paint("#6b4421"))
        c.restore()
    callout(c, 540, tipy * z + 1000 * (1 - z) + 10, 990, 1300, "AIR GETS THROUGH", ck(t, AIRW - 0.1, BREATHING - 0.1), col_=AIR, size=46)
    stamp(c, "STILL BREATHING", 540, 1420, prog(t, BREATHING + 0.05, 0.25), rot=-5, size=72, colr=HI)


def scene_zoom(c, t):
    """continuous push from the head into the windpipe, cross-fading into the inside view"""
    q = prog(t, WINDPIPE + 0.05, 0.45)
    if q < 1: scene_head(c, t)
    if q > 0:
        c.saveLayerAlpha(None, int(255 * eio(q))); scene_tube(c, t); c.restore()


# ---------------- the safety rule: hole or grooves ----------------
def scene_rule(c, t):
    bg_dark(c, t)
    a = eout(prog(t, L9 - 0.15, 0.35))
    z = 1.0 + 0.04 * prog(t, L9, 4)
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-540, -1000)
    sA = 1 + 0.06 * eback(prog(t, HOLE10 - 0.1, 0.35)) * (1 - prog(t, L11, 0.3))
    sB = 1 + 0.06 * eback(prog(t, GROOVES - 0.1, 0.35))
    ya = lerp(1150, 1030, a)
    pen_cap(c, 330, ya, 620 * sA, 140 * sA, -90, 1.4 + t * 0.6, hole=1.0, a=a)
    pen_cap(c, 750, ya, 620 * sB, 140 * sB, -90, 2.0 + t * 0.6, hole=0.0, grooves=1.0, a=a)
    c.restore()
    tyA = 1000 + (ya - 310 * sA - 1000) * z
    marker_circle(c, 330 + (330 - 540) * (z - 1), tyA, 62, 62, prog(t, HOLE10 - 0.05, 0.4) * (1 - prog(t, L12 - 0.4, 0.2)))
    callout(c, 686, 960, 1000, 1250, "AIR GROOVES", ck(t, GROOVES - 0.2, L12 + 0.1), col_=HI, size=46)
    stamp(c, "SAFETY RULE", 540, 1440, prog(t, SAFETY + 0.05, 0.25) * (1 - prog(t, L10 + 0.4, 0.25)), rot=-6, size=84)


# ---------------- the pen's side hole ----------------
PEN = dict(x=540, y=1010, L=980, ang=-24)


def pen_body(c, t, ink_flow):
    x, y, L, ang = PEN["x"], PEN["y"], PEN["L"], PEN["ang"]
    c.save(); c.translate(x, y); c.rotate(ang)
    Rb = 62
    c.drawRoundRect(skia.Rect.MakeLTRB(-L / 2, -Rb + 40, L / 2, Rb + 70), 40, 40, paint("#000000", 0.4, blur=26))
    # ink tube inside
    c.drawRect(skia.Rect.MakeLTRB(-L / 2 + 40, -15, L / 2 - 170, 15), paint("#e8eef8", 0.35))
    lvl = -L / 2 + 120 + 80 * ink_flow
    c.drawRect(skia.Rect.MakeLTRB(lvl, -12, L / 2 - 170, 12), paint(INK_C, 0.95))
    c.drawRect(skia.Rect.MakeLTRB(-L / 2 + 40, -15, L / 2 - 170, 15), paint("#ffffff", 0.5, stroke=3))
    for k in range(6):                                 # ink moving toward the tip
        u = (t * 0.6 + k / 6) % 1
        c.drawCircle(lerp(lvl + 20, L / 2 - 190, u), 0, 5, paint("#9fb0ff", 0.8 * ink_flow))
    # clear hexagonal barrel
    c.drawRect(skia.Rect.MakeLTRB(-L / 2 + 20, -Rb, L / 2 - 150, Rb), paint(shader=linear((0, -Rb), (0, Rb), [col("#cfe6ff", 0.35), col("#ffffff", 0.12), col("#9cc0e8", 0.22)])))
    for yy in (-Rb, -Rb * 0.33, Rb * 0.33, Rb):
        c.drawLine(-L / 2 + 20, yy, L / 2 - 150, yy, paint("#eaf4ff", 0.55 if abs(yy) == Rb else 0.25, stroke=4))
    # back plug
    c.drawRoundRect(skia.Rect.MakeLTRB(-L / 2, -Rb * 0.8, -L / 2 + 40, Rb * 0.8), 10, 10, paint(CAPB))
    # cone + point
    cone = skia.Path(); cone.moveTo(L / 2 - 150, -Rb); cone.lineTo(L / 2 - 20, -14); cone.lineTo(L / 2 - 20, 14); cone.lineTo(L / 2 - 150, Rb); cone.close()
    c.drawPath(cone, paint(shader=linear((0, -Rb), (0, Rb), [col("#cfe6ff", 0.5), col("#ffffff", 0.25), col("#9cc0e8", 0.45)])))
    c.drawPath(cone, paint("#eaf4ff", 0.6, stroke=3))
    c.drawRect(skia.Rect.MakeLTRB(L / 2 - 30, -9, L / 2 + 6, 9), paint("#c9ced8"))
    c.drawCircle(L / 2 + 10, 0, 9, paint("#e9edf5"))
    # side hole
    c.drawCircle(120, -Rb * 0.66, 13, paint("#05070b")); c.drawCircle(120, -Rb * 0.66, 13, paint("#ffffff", 0.7, stroke=3))
    c.restore()


def pen_pt(lx, ly):
    x, y, ang = PEN["x"], PEN["y"], math.radians(PEN["ang"])
    return x + lx * math.cos(ang) - ly * math.sin(ang), y + lx * math.sin(ang) + ly * math.cos(ang)


def scene_pen(c, t):
    bg_dark(c, t, "#7f8cff")
    hx, hy = pen_pt(120, -41)
    zu = eio(prog(t, SIDE - 0.2, 1.2))
    z = lerp(1.0, 1.45, zu) + 0.03 * prog(t, L13, 3)
    fx, fy = lerp(540, hx + 150, zu), lerp(1010, hy + 40, zu)
    fl = eout(prog(t, INK14 - 0.2, 0.6))
    c.save(); c.translate(540, 1000); c.scale(z, z); c.translate(-fx, -fy)
    # ink line being written from the tip
    tx, ty = pen_pt(PEN["L"] / 2 + 10, 0)
    if fl > 0:
        p = skia.Path(); p.moveTo(tx, ty)
        n = int(40 * fl) + 1
        for k in range(n):
            p.lineTo(tx + 2.5 * k + 20 * math.sin(k * 0.5), ty + 9 * k)
        c.drawPath(p, paint(INK_C, 0.95, stroke=10))
    pen_body(c, t, fl)
    # air arrows into the side hole
    aa = window(t, AIRIN - 0.15, L15 - 0.25, 0.25, 0.2)
    if aa > 0:
        nx, ny = math.sin(math.radians(PEN["ang"])), -math.cos(math.radians(PEN["ang"]))   # outward normal (up-left)
        for k in range(3):
            u = (t * 1.1 + k / 3) % 1
            d = lerp(150, 30, u)
            ox, oy = hx + nx * d + (k - 1) * 30 * math.cos(math.radians(PEN["ang"])), hy + ny * d + (k - 1) * 30 * math.sin(math.radians(PEN["ang"]))
            c.drawLine(ox + nx * 40, oy + ny * 40, ox, oy, paint(HI, aa * min(1, (1 - u) * 3), stroke=7))
            ah = skia.Path(); ah.moveTo(ox - nx * 12, oy - ny * 12)
            px, py = -ny, nx
            ah.lineTo(ox + nx * 8 + px * 12, oy + ny * 8 + py * 12); ah.lineTo(ox + nx * 8 - px * 12, oy + ny * 8 - py * 12); ah.close()
            c.drawPath(ah, paint(HI, aa * min(1, (1 - u) * 3)))
    c.restore()
    sxh, syh = 540 + (hx - fx) * z, 1000 + (hy - fy) * z
    marker_circle(c, sxh, syh, 46 * z, 46 * z, prog(t, SIDE - 0.05, 0.4) * (1 - prog(t, L13 + 0.2, 0.2)))
    callout(c, sxh - 30, syh - 30, 140, 700, "AIR IN", ck(t, AIRIN - 0.1, L14 + 0.1), right=False, col_=HI)
    ex, ey = pen_pt(PEN["L"] / 2, 0)
    callout(c, 540 + (ex - 60 - fx) * z, 1000 + (ey + 10 - fy) * z, 700, 1330, "INK FLOWS", ck(t, INK14 - 0.05, L15 - 0.2), right=False, col_="#9fb0ff")


# ---------------- payoff ----------------
def scene_payoff(c, t):
    bg_dark(c, t)
    u = eout(prog(t, L15 - 0.2, 1.0))
    s = lerp(0.85, 1.0, u); ang = -26 + 2.5 * math.sin(t * 1.7); spin = t * 2.2
    x, y, L = 540, 1010, 740 * s
    glow = eout(prog(t, LIFESAVER - 0.1, 0.4))
    hx, hy = tip_xy(x, y, L, ang)
    if glow > 0:
        c.drawCircle(hx, hy, 240, paint(shader=radial(hx, hy, 240, [col(HI, 0.45 * glow), col(HI, 0)])))
    pen_cap(c, x, y, L, 125 * s, ang, spin)
    marker_circle(c, hx, hy, 70, 70, prog(t, TINY - 0.05, 0.4))
    stamp(c, "LIFESAVER", 600, 1360, prog(t, LIFESAVER + 0.1, 0.25), rot=-6, size=100, colr=HI)


# ---------------- assembly ----------------
def cap_band(c, a=1.0):
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 620), paint(shader=linear((0, 240), (0, 620), [col("#06090d", 0.85 * a), col("#06090d", 0)])))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, 240), paint("#06090d", 0.85 * a))


def xfade(c, t, t0, d, new, old):
    q = 1 - prog(t, t0, d)
    new(c, t)
    if q > 0:
        c.saveLayerAlpha(None, int(255 * q)); old(c, t); c.restore()


def draw_world(c, t):
    if t < L1 - 0.1:
        pose = hook_shot(c, t)
        hole_ring(c, pose, prog(t, HOLE0 - 0.05, 0.4), t); return
    if t < L3 - 0.15: scene_twist(c, t); return
    if t < L5 - 0.2: xfade(c, t, L3 - 0.15, 0.2, scene_zoom, scene_twist); cap_band(c, 0.7 * prog(t, WINDPIPE, 0.45)); return
    if t < L9 - 0.2: scene_tube(c, t); cap_band(c, 0.7); return
    if t < L12 - 0.2: xfade(c, t, L9 - 0.2, 0.2, scene_rule, scene_tube); return
    if t < L15 - 0.2: scene_pen(c, t); return
    if t < VEND: xfade(c, t, L15 - 0.2, 0.2, scene_payoff, scene_pen); return
    pose = hook_shot(c, t - DUR)            # hard cut back to the opening shot


KWCOL = {"hole": RED_M, "ink": "#9fb0ff", "breathe": AIR, "windpipe": FLESH, "seal": RED_M, "cork": "#d9a56a",
         "air": AIR, "breathing": AIR, "safety": HI, "rule": HI, "grooves": HI, "side": RED_M, "flaw": RED_M, "lifesaver": HI}
CAPS = Captions(P, KWCOL, {"breathe", "windpipe", "lifesaver"}, DUR)


def caption_strike(c, t):
    """red marker strike through 'ink' in the line-2 caption (the twist)"""
    st = INKW + 0.2
    if not (st < t < L2 + 0.05): return
    for o in CAPS.layouts[1]["words"]:
        if o["w"]["w"].lower().startswith("ink"):
            a = 1 - prog(t, L2 - 0.12, 0.16)
            marker_line(c, o["x"] - 10, o["y"] - 22, o["x"] + o["ww"] + 10, o["y"] - 30, eout(prog(t, st, 0.25)), 12, 2, 0.95 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((INKW + 0.05, 8), (SEAL + 0.05, 11), (BREATHING + 0.05, 8), (LIFESAVER + 0.1, 12)):
        d = t - ti
        if 0 <= d < 0.3:
            amp = amp0 * (1 - d / 0.3); sx += amp * math.sin(d * 97); sy += amp * math.cos(d * 83)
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
    ev = [("hit", 0.0), ("whoosh", 0.05), ("pop", HOLE0), ("paper", HOLE0 + 0.05),
          ("whoosh", L1 - 0.1), ("pop", INKW), ("paper", INKW + 0.1), ("hit", INKW + 0.3), ("whoosh", BREATHE - 0.2),
          ("whoosh", L3 - 0.15), ("tick", L3 + 0.1), ("tick", L3 + 0.3), ("whoosh", SLIP), ("ding", WINDPIPE),
          ("whoosh", WINDPIPE + 0.1), ("pop", SOLID), ("hit", SEAL + 0.05), ("paper", SEAL + 0.3), ("pop", CORK),
          ("pop", HOLE7), ("whoosh", AIRW), ("riser", BREATHING - 1.0), ("hit", BREATHING + 0.05),
          ("whoosh", L9 - 0.2), ("hit", SAFETY + 0.05), ("pop", HOLE10), ("pop", GROOVES),
          ("whoosh", L12 - 0.2), ("paper", SIDE), ("tick", AIRIN), ("pop", INK14),
          ("whoosh", L15 - 0.2), ("pop", TINY), ("riser", LIFESAVER - 1.2), ("hit", LIFESAVER + 0.1), ("ding", LIFESAVER + 0.15),
          ("whoosh", VEND - 0.05)]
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
