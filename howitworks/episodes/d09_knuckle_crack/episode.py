"""D09 — What's inside a knuckle crack (remake of HIW15). HOOK-FIRST format (owner 2026-12-02, plan "Hook-First Shorts Plan").
Built from the owner-approved test episodes/test_hookfirst_knuckles (first 8 s) + hiw15 drawn parts (finger, joint, gauge, x-ray).
Voice: ONE ElevenLabs take (Mark, eleven_v4) -> timings.json via tools/el_timings.py. Every beat is timed from the word times.
Sources (re-checked 2026-12-03):
 - Harvard Health "Does knuckle cracking cause arthritis?": pulling the bones apart lowers the pressure in the joint fluid ->
   gas bubble -> the pop; no good evidence it raises arthritis risk.
 - Wikipedia "Joint cracking" / Scientific American "What makes the sound when we crack our knuckles?": ~20 min before the same
   joint can crack again while the gas dissolves back into the fluid.
 - Cedars-Sinai "Ask a Doc: Is knuckle cracking bad?": not linked to arthritis.
Owner rules: plain words, no studies on screen. Caption carries "Educational only, not medical advice."
"""
import math, sys, os, json, subprocess, random, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import skia
from engine import *
_spec = importlib.util.spec_from_file_location("h15", os.path.join(HERE, "..", "hiw15_knuckles", "episode.py"))
h15 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(h15)

D = HERE
T = json.load(open(f"{D}/timings.json")); P = T["phrases"]; DUR = round(T["duration"], 3)
ORANGE = h15.ORANGE; FLUIDC = "#2A9ED6"; RED_M = "#E5332A"; HI = "#FFD92E"; PURPLE = h15.PURPLE; GASB = h15.GASB


def p0(i): return P[i]["t0"]
def wt(i, n): return P[i]["words"][n]["t0"]
def kw(i, n=0):
    ks = [w for w in P[i]["words"] if w["kw"]]
    return (ks[n] if ks else P[i]["words"][0])["t0"]


# phrase map: 0 hook | 1 not bones | 2 look closer | 3 bag of fluid | 4 pull apart | 5 pressure drops | 6 gas -> bubble
#             7 that's the crack | 8 can't crack again | 9 20 minutes | 10 dissolve | 11 and no | 12 no evidence arthritis
POP = kw(0, 0); BONES = kw(1); CLOSER = p0(2); L3 = p0(3); BAG = wt(3, 7); FLUIDT = kw(3)
APART = kw(4); PRESS = kw(5); DROPS = wt(5, 3); GAS = p0(6); POPS = wt(6, 4); BUBBLE = kw(6); CRACK = kw(7)
WAIT = p0(8) - 0.2; CANT = wt(8, 3); MIN20 = kw(9); DISS = kw(10); FIRST = wt(10, 8)
ANDNO = p0(11); EVID = wt(12, 3); ARTH = kw(12)
VEND = P[-1]["t1"] + 0.38          # voice ends -> hard cut back to the opening shot
TAB = 2.0
KX, KY = 470, 1000                 # knuckle position in the hook shot
JCY = 1000                         # joint centre on screen in the inside view


# ---------------- hook shot (as the approved test) ----------------
def bend(t):
    if t < 0:                       # last 0.45 s of the video: lead-in to frame 0 so the replay is seamless
        return lerp(14, 24, clamp((t + 0.5) / 0.5))
    if t < POP:
        return lerp(24, 64, eio(clamp(t / POP)))
    return lerp(64, 30, eout(prog(t, POP, 1.4)))


def hook_shot(c, t, zoom=1.0):
    h15.bg_dark(c, max(t, 0))
    z = (1.18 + 0.03 * t) * zoom
    c.save(); c.translate(KX, KY); c.scale(z, z); c.translate(-KX, -KY)
    h15.finger(c, KX, KY, 1.0, bend(t), glow=0.6 * (1 - prog(t, POP, 0.6)) if t >= POP else 0)
    h15.burst(c, KX, KY, prog(t, POP, 0.5), HI, 12, 120, 300)
    c.restore()
    h15.pop_word(c, 720, 760, "POP!", prog(t, POP, 0.9), HI, 120)


# ---------------- docu accents ----------------
def marker_line(c, x0, y0, x1, y1, u, w=22, wob=5, a=0.95):
    if u <= 0: return
    p = skia.Path(); p.moveTo(x0, y0)
    for s in range(1, 9):
        v = s / 8 * clamp(u); p.lineTo(lerp(x0, x1, v) + wob * math.sin(s * 1.7), lerp(y0, y1, v) + wob * math.cos(s * 2.3))
    c.drawPath(p, paint(RED_M, a, stroke=w))


def marker_x(c, cx, cy, r, u):
    for k, (a, b) in enumerate((((-1, -1), (1, 1)), ((1, -1), (-1, 1)))):
        marker_line(c, cx + a[0] * r, cy + a[1] * r, cx + b[0] * r, cy + b[1] * r, clamp(u * 2 - k), 26)


def stamp(c, txt, x, y, u, rot=-8, size=104):
    if u <= 0: return
    s = eback(clamp(u)); f = skia.Font(TF_BLACK, size); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.35), paint(RED_M, 1, stroke=10))
    c.drawString(txt, -w / 2, 0, f, paint(RED_M))
    c.restore()


def callout(c, x0, y0, x1, y1, txt, k, right=True, col_=HI, size=52):
    """white dot + thin line + yellow label (docu accent). right=True: label ends at x1."""
    if k <= 0: return
    c.drawCircle(x0, y0, 12 * min(1, k * 3), paint("#ffffff"))
    p = skia.Path(); p.moveTo(x0, y0); p.lineTo(lerp(x0, x1, min(1, k * 1.6)), lerp(y0, y1, min(1, k * 1.6)))
    c.drawPath(p, paint("#ffffff", 0.9, stroke=5))
    if k > 0.6:
        f = skia.Font(TF_BLACK, size); w = f.measureText(txt); a = min(1, (k - 0.6) * 4)
        lx = x1 - w - 18 if right else x1 + 10
        c.drawRect(skia.Rect.MakeLTRB(lx - 10, y1 - 4, lx + w + 12, y1 + size + 14), paint(col_, a))
        c.drawString(txt, lx, y1 + size - 4, f, paint("#111111", a))


def series_tab(c, t):
    u = eout(prog(t, TAB, 0.3)) * (1 - prog(t, VEND - 0.2, 0.2))
    if u <= 0: return
    f = skia.Font(TF_BLACK, 34); s = "HOW IT WORKS"; w = f.measureText(s)
    c.drawRect(skia.Rect.MakeLTRB(60, 1490, 60 + (w + 36) * u, 1546), paint(HI))
    if u > 0.6: c.drawString(s, 78, 1530, f, paint("#111111"))


# ---------------- 1-2: hook, not your bones ----------------
def scene_bones(c, t):
    hook_shot(c, t)
    a = clamp(prog(t, BONES - 0.25, 0.3)) * (1 - prog(t, CLOSER - 0.1, 0.25))
    if a <= 0: return
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#000000", 0.62 * a))
    s = eback(prog(t, BONES - 0.25, 0.35)) * (1 + 0.03 * prog(t, BONES, 1.5))
    h15.bone_icon(c, 540, 1000, 1.6 * s, a, crack=eout(prog(t, BONES - 0.05, 0.3)))
    marker_x(c, 540, 1000, 330, prog(t, BONES + 0.02, 0.35))
    stamp(c, "MYTH", 560, 1370, prog(t, BONES + 0.3, 0.25))


def scene_closer(c, t):
    u = eio(prog(t, CLOSER - 0.1, L3 - CLOSER + 0.1))
    hook_shot(c, t, zoom=lerp(1.0, 7.0, u))
    if u > 0.55:
        q = prog(u, 0.55, 0.45)
        c.saveLayerAlpha(None, int(255 * q)); scene_joint(c, t, intro=True); c.restore()


# ---------------- 3-7: inside the joint ----------------
def jzoom(t):
    z = lerp(1.7, 1.42, eio(prog(t, L3 - 0.4, 1.2)))            # settle after the push-in
    z *= lerp(1.0, 0.93, eio(prog(t, APART - 0.2, 1.2)))         # pull back a little as the bones slide apart
    z *= lerp(1.0, 1.16, eio(prog(t, GAS - 0.1, BUBBLE - GAS + 0.2)))   # push towards the bubble
    return z


def gap_at(t):
    return lerp(34, 160, eio(prog(t, APART - 0.1, 0.7)))


GASDOTS = [(random.Random(70 + k).uniform(0, 6.283), random.Random(170 + k).uniform(0.35, 0.95), random.Random(270 + k).uniform(6, 11))
           for k in range(18)]


def gas_dots(c, t, cw, ch, a):
    """tiny dissolved gas specks in the fluid: glow on 'Gas', rush to the centre on 'pops', vanish into the bubble"""
    g = eout(prog(t, GAS - 0.1, 0.4)); conv = eio(prog(t, POPS - 0.1, BUBBLE - POPS + 0.15))
    if g <= 0 or conv >= 1: return
    gx = gap_at(t) / 2
    for k, (an, rr, sz) in enumerate(GASDOTS):
        if k % 2:      # in the gap between the bone heads
            x0 = h15.JX + (rr - 0.65) * 2 * max(20, gx - 30) + 8 * math.sin(t * 1.3 + k)
            y0 = h15.JY + math.sin(an) * 120 + 10 * math.sin(t + k)
        else:          # in the fluid above / below the bone heads
            x0 = h15.JX + math.cos(an) * cw * 0.5
            y0 = h15.JY + (1 if k % 4 else -1) * (160 + 25 * rr) + 6 * math.sin(t * 1.7 + k)
        x = lerp(x0, h15.JX, conv); y = lerp(y0, h15.JY, conv)
        c.drawCircle(x, y, sz * 2.2, paint(GASB, 0.35 * g * a * (1 - conv), blur=8))
        c.drawCircle(x, y, sz, paint("#ffffff", 0.95 * g * a * (1 - conv)))


def scene_joint(c, t, intro=False):
    h15.bg_dark(c, t)
    z = 1.7 if intro else jzoom(t)
    gap = 40 + 6 * math.sin(t * 1.5) if intro else gap_at(t) + 4 * math.sin(t * 1.5)
    bub = 0 if intro else eback(prog(t, BUBBLE - 0.12, 0.35)) * (1 + 0.04 * math.sin(t * 7))
    fl = (1 - prog(t, CRACK, 0.35)) if (not intro and t >= CRACK) else 0
    c.save(); c.translate(h15.JX, JCY); c.scale(z, z); c.translate(-h15.JX, -h15.JY)
    h15.joint(c, t, gap, 0, 0, 1.0, dark=True)
    if not intro:
        cw = 250 + gap * 0.6
        gas_dots(c, t, cw * 0.8, 200, 1.0)
        if bub > 0:     # the bubble (drawn here so it can be bigger than hiw15's)
            r = 82 * bub; JX, JY = h15.JX, h15.JY
            c.drawCircle(JX, JY, r + 8, paint(FLUIDC, 0.5, blur=8))
            c.drawCircle(JX, JY, r, paint(shader=radial(JX - r * 0.3, JY - r * 0.3, r * 1.2, [col("#ffffff"), col(GASB), col("#7FD6F5")], [0, 0.5, 1])))
            c.drawCircle(JX - r * 0.35, JY - r * 0.35, r * 0.22, paint("#ffffff", 0.9))
            c.drawCircle(JX, JY, r, paint(FLUIDC, 0.8, stroke=3))
        if fl > 0:
            c.drawCircle(h15.JX, h15.JY, 320, paint("#ffffff", 0.75 * fl, blur=40))
        h15.burst(c, h15.JX, h15.JY, prog(t, CRACK, 0.45), ORANGE, 12, 120, 320)
    c.restore()
    if intro: return
    # callouts (screen coords from the current zoom): the bag wall, then the fluid
    cw = 250 + gap * 0.6
    an = math.radians(62)
    bx, by = h15.JX + cw * z * math.cos(an), JCY + 250 * z * math.sin(an)
    out_a = 1 - prog(t, APART - 0.3, 0.25)
    if out_a > 0:
        c.saveLayerAlpha(None, int(255 * out_a))
        callout(c, bx, by, 1000, 1400, "tiny bag", prog(t, BAG - 0.1, 0.5))
        callout(c, 600, 900, 1000, 600, "slippery fluid", prog(t, FLUIDT - 0.1, 0.5))
        c.restore()
    # pull-apart arrows
    pa = window(t, APART - 0.15, BUBBLE, 0.2, 0.3)
    if pa > 0:
        w = 10 * math.sin(t * 8); gx = gap_at(t) * z / 2
        for sx in (-1, 1):
            x = h15.JX + sx * (gx + 150 + w)
            p = skia.Path(); p.moveTo(x, 610); p.lineTo(x + sx * 110, 610)
            c.drawPath(p, paint(ORANGE, pa, stroke=16))
            hd = skia.Path(); hd.moveTo(x + sx * 150, 610); hd.lineTo(x + sx * 100, 575); hd.lineTo(x + sx * 100, 645); hd.close()
            c.drawPath(hd, paint(ORANGE, pa))
    # pressure gauge (white card) bottom right
    ga = eback(prog(t, PRESS - 0.25, 0.3)) * (1 - prog(t, BUBBLE + 0.2, 0.3))
    h15.gauge(c, t, 810, 1440, lerp(1, 0.1, eio(prog(t, DROPS - 0.05, 0.6))), clamp(ga, 0, 1.2))
    h15.pop_word(c, 720, 700, "CRACK!", prog(t, CRACK, 0.9), ORANGE, 120)


# ---------------- 8-10: wait ~20 minutes ----------------
RING_C = (495, 960); R = 330


def scene_wait(c, t):
    h15.bg_dark(c, t)
    cx, cy = RING_C
    fill = eio(prog(t, MIN20 - 0.1, FIRST + 0.4 - MIN20))
    zz = lerp(1.06, 0.98, eio(prog(t, WAIT, VEND)))                # slow camera drift
    c.save(); c.translate(cx, cy); c.scale(zz, zz); c.translate(-cx, -cy)
    s = 0.8
    c.save(); c.translate(cx, cy); c.scale(s, s); c.translate(-h15.JX, -h15.JY)
    shrink = 1 - eio(prog(t, DISS - 0.2, FIRST + 0.4 - DISS))
    h15.joint(c, t, 100, max(0.15, shrink) * 1.15 * (1 + 0.04 * math.sin(t * 7)) * (1 if shrink > 0.02 else 0), 0, 1.0, dark=True)
    c.restore()
    rc = skia.Rect.MakeLTRB(cx - R, cy - R, cx + R, cy + R)
    c.drawOval(rc, paint("#ffffff", 0.12, stroke=22))
    if fill > 0:
        c.drawArc(rc, -90, 360 * fill, False, paint(h15.FLUID, 1, stroke=22))
        an = math.radians(-90 + 360 * fill)
        c.drawCircle(cx + R * math.cos(an), cy + R * math.sin(an), 18, paint("#ffffff"))
    for k in range(12):
        an = math.radians(k * 30)
        c.drawLine(cx + (R - 46) * math.cos(an), cy + (R - 46) * math.sin(an), cx + (R - 30) * math.cos(an), cy + (R - 30) * math.sin(an), paint("#ffffff", 0.4, stroke=4))
    # dissolving gas specks drifting out into the fluid
    da = eout(prog(t, DISS - 0.2, 0.4))
    if da > 0:
        for k in range(16):
            rr = random.Random(30 + k)
            an = rr.uniform(0, 6.28); d = 30 + 150 * ((t * 0.5 + rr.random()) % 1)
            c.drawCircle(cx + math.cos(an) * d, cy + math.sin(an) * d * 0.8, rr.uniform(4, 8), paint(GASB, 0.8 * da * (1 - ((t * 0.5 + rr.random()) % 1))))
    if fill >= 0.999:
        fa = 1 - prog(t, FIRST + 0.4, 0.5)
        c.drawOval(rc, paint(h15.FLUID, 0.6 * fa, stroke=40, blur=12))
    c.restore()
    # locked: "you can't crack it again"
    la = window(t, CANT - 0.25, MIN20 + 0.1, 0.2, 0.2)
    if la > 0:
        sh = 14 * math.sin(t * 40) * window(t, CANT, CANT + 0.5, 0.05, 0.2)
        c.save(); c.translate(cx + 250 + sh, cy - 250); c.scale(1.5 * eback(prog(t, CANT - 0.25, 0.3)), 1.5 * eback(prog(t, CANT - 0.25, 0.3)))
        c.drawCircle(0, 10, 90, paint("#000000", 0.35 * la, blur=14))
        c.drawRoundRect(skia.Rect.MakeLTRB(-60, -30, 60, 50), 14, 14, paint(RED_M, la))
        c.drawArc(skia.Rect.MakeLTRB(-40, -80, 40, 10), 180, 180, False, paint(RED_M, la, stroke=14))
        c.drawCircle(0, 10, 10, paint("#ffffff", la))
        c.restore()
    na = eback(prog(t, MIN20 - 0.1, 0.35))
    if na > 0:
        big_number(c, "~20", "MIN", cx, 1430, 120, "#ffffff", clamp(na), pulse=clamp(na, 0, 1.1))


# ---------------- 11-12: arthritis? no ----------------
def scene_myth(c, t):
    h15.bg_dark(c, t)
    a = eout(prog(t, ANDNO - 0.15, 0.3))
    zz = 1.2 + 0.05 * prog(t, ANDNO, 3.0)
    shake = 9 * math.sin(t * 34) * window(t, ARTH, ARTH + 0.35, 0.02, 0.15)
    h15.hand_xray(c, t, 495 + shake, 960, zz, a, "#ffffff")
    # yellow label on the card + red marker strike-through
    f = skia.Font(TF_BLACK, 76); s = "ARTHRITIS?"; w = f.measureText(s); la = eout(prog(t, ANDNO, 0.3))
    if la > 0:
        y = 1390
        c.drawRect(skia.Rect.MakeLTRB(495 - w / 2 - 22, y - 70, 495 - w / 2 - 22 + (w + 44) * la, y + 22), paint(HI))
        if la > 0.7: c.drawString(s, 495 - w / 2, y, f, paint("#111111"))
        marker_line(c, 495 - w / 2 - 40, y - 20, 495 + w / 2 + 40, y - 34, eout(prog(t, EVID - 0.05, 0.35)), 22, 4)
    stamp(c, "MYTH", 690, 760, prog(t, ARTH - 0.05, 0.25), rot=-10, size=120)


def draw_world(c, t):
    if t < CLOSER - 0.1: scene_bones(c, t); return
    if t < L3 - 0.05: scene_closer(c, t); return
    if t < WAIT: scene_joint(c, t); return
    if t < ANDNO - 0.15:
        scene_wait(c, t)
        q = 1 - prog(t, WAIT, 0.15)      # quick dissolve from the crack into the timer
        if q > 0: c.saveLayerAlpha(None, int(255 * q)); scene_joint(c, t); c.restore()
        return
    if t < VEND: scene_myth(c, t); return
    hook_shot(c, t - DUR)                  # hard cut back to the opening shot (ends exactly where frame 0 starts)


KWCOL = {"popping": HI, "knuckle": ORANGE, "bones": RED_M, "closer": HI, "fluid": FLUIDC, "apart": ORANGE,
         "pressure": PURPLE, "bubble": FLUIDC, "crack": ORANGE, "20": h15.FLUID, "minutes": h15.FLUID,
         "dissolve": FLUIDC, "arthritis": RED_M}
CAPS = Captions(P, KWCOL, {"crack."}, DUR)


def caption_strike(c, t):
    """red marker strike through the word 'bones' in the line-2 caption (the twist)"""
    if not (BONES < t < p0(2) + 0.05): return
    for o in CAPS.layouts[1]["words"]:
        if o["w"]["w"].lower().startswith("bones"):
            a = 1 - prog(t, p0(2) - 0.12, 0.16)
            marker_line(c, o["x"] - 10, o["y"] - 22, o["x"] + o["ww"] + 10, o["y"] - 30, eout(prog(t, BONES + 0.25, 0.25)), 12, 2, 0.95 * a)


def frame(t):
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    sx = sy = 0
    for ti, amp0 in ((POP, 10), (CRACK, 12)):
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
    ev = [("hit", 0.0), ("whoosh", 0.05), ("pop", POP), ("hit", POP + 0.02),
          ("whoosh", BONES - 0.25), ("pop", BONES), ("paper", BONES + 0.25), ("hit", BONES + 0.3),
          ("whoosh", CLOSER - 0.1), ("whoosh", L3 - 0.3), ("pop", BAG), ("pop", FLUIDT),
          ("whoosh", APART - 0.15), ("pop", PRESS), ("tick", DROPS), ("tick", DROPS + 0.15), ("tick", DROPS + 0.3),
          ("riser", BUBBLE - 1.5), ("pop", BUBBLE), ("hit", CRACK), ("whoosh", WAIT), ("pop", CANT), ("ding", MIN20),
          ("whoosh", DISS - 0.2), ("whoosh", ANDNO - 0.15), ("paper", EVID), ("riser", ARTH - 1.55), ("hit", ARTH),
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
