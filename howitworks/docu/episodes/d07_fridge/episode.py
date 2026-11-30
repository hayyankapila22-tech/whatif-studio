"""D07 — How does your fridge keep food cold? DOCU-COLLAGE format, ElevenLabs voice "Mark" (one take, eleven_v4).
Facts (plain, no studies):
- A fridge doesn't make cold; it moves heat from inside to outside. A refrigerant flows in a closed loop of thin pipes;
  inside (evaporator) it boils/evaporates at low pressure and absorbs heat (like sweat evaporating cools skin);
  the compressor squeezes the gas, which makes it hot; the hot gas gives off heat through the condenser coils on the back,
  bottom or sides (why they feel warm); it turns back to liquid and the loop repeats.
  Danfoss: danfoss.com/en/about-danfoss/our-businesses/cooling/the-fridge-how-it-works ; iFixit: ifixit.com/Wiki/How_a_Refrigerator_Works ;
  Penn State EGEE102 6.4 Refrigerators: courses.ems.psu.edu/egee102/node/2402
- Keep the fridge at 4 °C (40 °F) or colder (US FDA guidance; PNNL BASC: basc.pnnl.gov/diy-guides/check-refrigerator-temperature).
- An open fridge doesn't cool the room: it moves heat around and its motor adds more, so the room gets slightly warmer.
  Univ. of Illinois Physics Van: van.physics.illinois.edu/ask/listing/1790
Diagrams are illustrative (shape only, no invented numbers).
Timing: every beat comes from the voice's word timestamps (words.json from faster-whisper, see split_vo.py).
"""
import sys, os, math, random, json
EP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(EP, '..', '..'))
from docukit import *

VO = [f'vo_{i}.wav' for i in range(8)]
S, DUR = timeline(VO)
BACKS = [paper_tex(PAPER, 71), paper_tex(PAPER, 72), grid_tex(73), paper_tex(PAPER, 74), grid_tex(75), paper_tex(CARD, 76, stains=False), grid_tex(77), paper_tex(PAPER, 78)]
K = Docu(S, DUR, BACKS, VO, music=os.environ.get('DOCU_MUSIC', 'timeless'))
B = K.B
# word timestamps -> absolute times
_WS = json.load(open(os.path.join(EP, "words.json"))); _LN = json.load(open(os.path.join(EP, "lines.json")))['lines']
_SEG = []; _i = 0
for _l in _LN: _n = len(_l.split()); _SEG.append(_WS[_i:_i + _n]); _i += _n
_S0 = []
for _k, _sg in enumerate(_SEG):
    s0 = max(0, _sg[0][1] - 0.06) if _k == 0 else (_SEG[_k - 1][-1][2] + _sg[0][1]) / 2
    _S0.append(max(s0, _sg[0][1] - 0.15))
def wt(k, i): return S[k] + (_SEG[k][i][1] - _S0[k])
# music: Timeless beat drop (~16.05 s in the track) lands right after the hook question
K.music_start = 16.05 - (S[0] + (_SEG[0][-1][2] - _S0[0]) + 0.12)
K.music_gain = (0.34, 0.15); K.music_fade = 1.6

COOL = (.25, .55, .9); HOT = (.9, .3, .2); STEEL = (.92, .93, .94)

def fridge(c, x, y, w, h, k, door=0.0, rot=0, inside=False):
    """flat drawn two-door fridge; door 0..1 swings the lower door open (interior visible)"""
    if k <= 0: return
    kk = eo(min(1, k)); c.save(); c.translate(x, y + (1 - kk) * 90); c.rotate(rot)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-w / 2 + 14, -h / 2 + 18, w / 2 + 14, h / 2 + 18), 28, 28), paint((0, 0, 0), .25, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12)))
    body = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), 28, 28)
    c.drawRRect(body, paint(STEEL)); fy = -h / 2 + h * .33
    if door > 0 or inside:   # interior of the main compartment
        c.drawRect(skia.Rect(-w / 2 + 18, fy + 14, w / 2 - 18, h / 2 - 18), paint((.8, .9, .98)))
        for i in range(1, 4):
            yy = fy + 14 + (h / 2 - 18 - fy - 14) * i / 4; c.drawLine(-w / 2 + 18, yy, w / 2 - 18, yy, stroke((.55, .7, .85), 6, cap=False))
    c.drawRRect(body, stroke(INK, 6)); c.drawLine(-w / 2, fy, w / 2, fy, stroke(INK, 6, cap=False))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(w / 2 - 50, fy - 110, w / 2 - 32, fy - 30), 9, 9), paint(INK))
    if door <= 0 and not inside:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(w / 2 - 50, fy + 40, w / 2 - 32, fy + 200), 9, 9), paint(INK))
    if door > 0:   # open door panel hinged on the right edge
        dw = w * .55 * door; p = skia.Path(); p.moveTo(w / 2, fy + 4); p.lineTo(w / 2 + dw, fy - 30 * door); p.lineTo(w / 2 + dw, h / 2 + 30 * door); p.lineTo(w / 2, h / 2 - 4); p.close()
        c.drawPath(p, paint((.86, .87, .89))); c.drawPath(p, stroke(INK, 6))
    c.restore()

def heat(c, x0, y0, x1, y1, k, col=HOT, w=10, amp=14, ph=0):
    """wavy arrow that draws on from (x0,y0) to (x1,y1)"""
    if k <= 0: return
    L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
    p = skia.Path()
    for i in range(41):
        u = i / 40; s = amp * math.sin(u * 4 * math.pi + ph) * (1 - u * .6)
        (p.moveTo if i == 0 else p.lineTo)(x0 + ux * L * u + nx * s, y0 + uy * L * u + ny * s)
    drawon(c, p, k, stroke(col, w))
    if k >= 1:
        a = skia.Path(); a.moveTo(x1 - ux * 34 + nx * 22, y1 - uy * 34 + ny * 22); a.lineTo(x1, y1); a.lineTo(x1 - ux * 34 - nx * 22, y1 - uy * 34 - ny * 22)
        c.drawPath(a, stroke(col, w))

def xmark(c, x, y, r, k, w=16):
    p1 = skia.Path(); p1.moveTo(x - r, y - r); p1.lineTo(x + r, y + r)
    p2 = skia.Path(); p2.moveTo(x + r, y - r); p2.lineTo(x - r, y + r)
    drawon(c, p1, min(1, k * 2), stroke(RED, w)); drawon(c, p2, max(0, k * 2 - 1), stroke(RED, w))

def stamp(c, s, x, y, rot, k, size=84, col=RED):
    if k <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); s2 = back(min(1, k)); c.scale(s2, s2)
    f2 = font(SANS, size); w = f2.measureText(s)
    c.drawRect(skia.Rect(-w / 2 - 26, -size * .95, w / 2 + 26, size * .33), stroke(col, 8, cap=False)); text(c, s, 0, 0, size, SANS, col)
    c.restore()

def scene(c, t, f):
    tq, b = f.tq, f.beat
    k = f.k
    if b == 0:   # hook
        doc_page(c, W * .5, 1230, 760, 860, -3, k(0.0, 0.3), title='The fridge', seed=7)
        fridge(c, W * .5, 1290, 330, 560, k(0.15, 0.45), rot=3)
        photo(c, 'ice_cube', W * .8, 1500, 1.0, 10, k(wt(0, 8) - .2, wt(0, 8) + .1), maxd=230, tint=COOL, tape=False)
        hl_text(c, ['How', 'does', 'your', 'fridge'], W / 2, 495, 100, k(wt(0, 3), wt(0, 3) + .4), hl=(3,), seed=1)
        if tq > wt(0, 5) - .1: hl_text(c, ['keep', 'food', 'cold?'], W / 2, 605, 92, k(wt(0, 8), wt(0, 8) + .4), hl=(2,), seed=3)
    elif b == 1:  # it doesn't make cold - it moves heat out
        pos = hl_text(c, ['It', "doesn't", 'make', 'cold'], W / 2, 495, 96, 0, seed=5)
        if tq > wt(1, 6):
            x0 = pos[2][0] - 10; x1 = pos[3][0] + pos[3][1] + 10
            p = skia.Path(); p.moveTo(x0, 472); p.lineTo(x1, 464); drawon(c, p, k(wt(1, 6), wt(1, 7) + .2), stroke(RED, 12))
        if tq > wt(1, 10) - .1: hl_text(c, ['It', 'moves', 'heat', 'OUT'], W / 2, 605, 92, k(wt(1, 12), wt(1, 13) + .3), hl=(2, 3), seed=7)
        photo(c, 'snowflake', W * .27, 1000, 1.0, -8, k(B[1] + 0.1, B[1] + 0.4), maxd=340, tint=COOL)
        if tq > wt(1, 7): xmark(c, W * .27, 1000, 150, k(wt(1, 7), wt(1, 7) + .4))
        fridge(c, W * .62, 1200, 260, 440, k(wt(1, 3), wt(1, 3) + .3), rot=-2)
        for i in range(3):
            yy = 1060 + i * 120
            heat(c, W * .62 + 150, yy, W * .9, yy - 40, k(wt(1, 11) + i * .12, wt(1, 13) + .2 + i * .12), ph=i)
        if tq > wt(1, 13): text(c, 'heat', W * .86, 1500, 56, SANS, HOT)
    elif b == 2:  # special liquid in thin pipes
        hl_text(c, ['A', 'special', 'liquid'], W / 2, 495, 96, k(wt(2, 4), wt(2, 5) + .3), hl=(1, 2), seed=9)
        if tq > wt(2, 6) - .1: hl_text(c, ['in', 'thin', 'pipes'], W / 2, 605, 90, k(wt(2, 9), wt(2, 9) + .4), hl=(1, 2), seed=11)
        fx, fy, fw, fh = W * .5, 1180, 500, 700
        fridge(c, fx, fy, fw, fh, k(B[2] + 0.1, B[2] + 0.4), inside=True)
        # serpentine pipe in the back wall of the main compartment
        p = skia.Path(); top = fy - fh / 2 + fh * .33 + 60; bot = fy + fh / 2 - 60; n = 5
        for i in range(n + 1):
            yy = top + (bot - top) * i / n; xa, xb = fx - fw / 2 + 60, fx + fw / 2 - 60
            if i == 0: p.moveTo(xa, yy)
            if i % 2 == 0: p.lineTo(xb, yy)
            else: p.lineTo(xa, yy)
            if i < n: p.lineTo(xb if i % 2 == 0 else xa, yy + (bot - top) / n)
        kp = k(wt(2, 5), wt(2, 9) + .3); drawon(c, p, kp, stroke(INK, 26)); drawon(c, p, kp, stroke(COOL, 16))
        if kp >= 1:   # liquid flowing: dashes march along the pipe
            pd = stroke((1, 1, 1), 6, .8); pd.setPathEffect(skia.DashPathEffect.Make([18, 30], -tq * 120)); c.drawPath(p, pd)
        callout(c, fx + fw / 2 - 60, top + (bot - top) * .2, W * .9, 785, 'thin pipes', k(wt(2, 9), wt(2, 9) + .5), side='l')
    elif b == 3:  # boils into gas, soaks up heat, like sweat
        hl_text(c, ['It', 'boils', 'into', 'a', 'gas'], W / 2, 495, 96, k(wt(3, 2), wt(3, 5) + .2), hl=(1, 4), seed=13)
        if tq > wt(3, 6) - .1: hl_text(c, ['and', 'soaks', 'up', 'heat'], W / 2, 605, 90, k(wt(3, 7), wt(3, 9) + .3), hl=(1, 2, 3), seed=15)
        x0, x1, py = 110, 700, 900
        kt = k(B[3] + 0.1, B[3] + 0.4)
        if kt > 0:   # pipe section: liquid on the left turning into gas bubbles on the right
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, py - 60, x0 + (x1 - x0) * eo(min(1, kt)), py + 60), 60, 60), paint((.95, .96, .97)))
            kb = k(wt(3, 1), wt(3, 5) + .3); lx = lerp(x1, x0 + 120, eo(kb)) if kb > 0 else x1
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(x0, py - 60, x1, py + 60), 60, 60))
            c.drawRect(skia.Rect(x0, py - 60, lx, py + 60), paint(COOL, .85))
            r = random.Random(4)
            for i in range(22):
                bx = r.uniform(x0 + 40, x1 - 20); by = py + r.uniform(-40, 40) + math.sin(tq * 6 + i) * 6
                if bx > lx - 30: c.drawCircle(bx, by, r.uniform(8, 20) * min(1, kb * 2), stroke(COOL, 5))
            c.restore()
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, py - 60, x0 + (x1 - x0) * eo(min(1, kt)), py + 60), 60, 60), stroke(INK, 6))
            if tq > wt(3, 2): text(c, 'liquid', x0 + 40, py - 90, 44, SANS, COOL, align='l'); text(c, 'gas', x1 - 40, py - 90, 44, SANS, GREY, align='r')
        photo(c, 'banana', W * .17, 1320, 1.0, -6, k(wt(3, 11) - .3, wt(3, 11)), maxd=250, tint=(.95, .8, .3), tape=False)
        photo(c, 'milk_bottle', W * .45, 1330, 1.0, 5, k(wt(3, 11) - .15, wt(3, 11) + .15), maxd=280, tint=COOL, tape=False, seed=1)
        for i, xx in enumerate((W * .17, W * .45)):
            heat(c, xx, 1190, xx + 20, 990, k(wt(3, 9) + i * .15, wt(3, 12) + i * .15), w=9, amp=10, ph=i)
        photo(c, 'sweat_drop', W * .82, 1120, 1.0, 6, k(wt(3, 15) - .2, wt(3, 15) + .1), maxd=230, tint=COOL)
        if tq > wt(3, 16):
            text(c, 'like sweat', W * .82, 1370, 50, SANS); text(c, 'cooling skin', W * .82, 1428, 44, SANS_M, GREY)
        c.drawLine(W * .7, 1000, W * .7, 1460, stroke(INK, 3, .4, cap=False))
    elif b == 4:  # compressor squeezes -> hot
        hl_text(c, ['Squeeze', 'the', 'gas...'], W / 2, 495, 100, k(wt(4, 3), wt(4, 3) + .4), hl=(0,), seed=17)
        if tq > wt(4, 6) - .1: hl_text(c, ['...and', 'it', 'gets', 'HOT'], W / 2, 605, 92, k(wt(4, 11) - .1, wt(4, 11) + .3), hl=(3,), seed=19)
        cx0, cx1, cy0, cy1 = 140, 900, 900, 1260
        kc = k(B[4] + 0.1, B[4] + 0.4)
        if kc > 0:
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx0, cy0, cx1, cy1), 30, 30), paint((.96, .96, .95)))
            sq = eio(k(wt(4, 3), wt(4, 7))); px = lerp(cx1 - 70, cx0 + 300, sq)
            hotk = k(wt(4, 7), wt(4, 11) + .2); col = tuple(lerp(a, bb, hotk) for a, bb in zip(COOL, HOT))
            r = random.Random(7); jit = 3 + 9 * hotk
            for i in range(34):
                ux, uy = r.random(), r.random()
                dx = cx0 + 30 + ux * (px - cx0 - 60) + math.sin(tq * 9 + i * 1.7) * jit; dy = cy0 + 30 + uy * (cy1 - cy0 - 60) + math.cos(tq * 8 + i) * jit
                c.drawCircle(dx, dy, 16, paint(col))
            c.drawRect(skia.Rect(px, cy0 + 8, px + 40, cy1 - 8), paint(GREY)); c.drawRect(skia.Rect(px + 40, (cy0 + cy1) / 2 - 18, cx1 + 60, (cy0 + cy1) / 2 + 18), paint(GREY))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx0, cy0, cx1, cy1), 30, 30), stroke(INK, 7))
            if tq > wt(4, 2): text(c, 'the compressor', cx0, cy0 - 30, 48, SANS, INK, align='l')
            if sq > .3: heat(c, cx1 - 40, cy1 + 70, cx1 - 300, cy1 + 70, min(1, (sq - .3) * 2), col=INK, w=8, amp=0)
            if tq > wt(4, 5): text(c, 'squeeze', cx1 - 320, cy1 + 86, 44, SANS_M, GREY, align='r')
        if tq > wt(4, 11) - .1:
            stamp(c, 'HOT!', W * .5, 1500, -6, k(wt(4, 11), wt(4, 11) + .3), size=100)
    elif b == 5:  # heat escapes through coils on the back
        hl_text(c, ['Heat', 'escapes', 'out', 'the', 'back'], W / 2, 495, 96, k(wt(5, 2), wt(5, 7) + .2), hl=(1, 4), seed=21)
        if tq > wt(5, 10) - .1: hl_text(c, ["that's", 'why', 'it', 'feels', 'warm'], W / 2, 605, 88, k(wt(5, 15) - .1, wt(5, 15) + .3), hl=(4,), seed=23)
        bx, by, bw, bh = W * .5, 1170, 400, 620
        kb = k(B[5] + 0.1, B[5] + 0.4)
        if kb > 0:
            c.save(); c.translate(0, (1 - eo(min(1, kb))) * 80)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx - bw / 2 + 14, by - bh / 2 + 18, bx + bw / 2 + 14, by + bh / 2 + 18), 24, 24), paint((0, 0, 0), .25, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12)))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2), 24, 24), paint((.78, .79, .8)))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2), 24, 24), stroke(INK, 6))
            text(c, 'BACK OF THE FRIDGE', bx, by - bh / 2 + 56, 30, SANS, (.3, .3, .32))
            p = skia.Path(); n = 9; top, bot = by - bh / 2 + 110, by + bh / 2 - 60
            for i in range(n + 1):
                yy = top + (bot - top) * i / n; xa, xb = bx - bw / 2 + 60, bx + bw / 2 - 60
                if i == 0: p.moveTo(xa, yy)
                p.lineTo(xb if i % 2 == 0 else xa, yy)
                if i < n: p.lineTo(xb if i % 2 == 0 else xa, yy + (bot - top) / n)
            kcoil = k(wt(5, 3), wt(5, 7) + .2); hk = k(wt(5, 7), wt(5, 9) + .3)
            drawon(c, p, kcoil, stroke(tuple(lerp(a, bb2, hk) for a, bb2 in zip(INK, HOT)), 12))
            c.restore()
            if hk > 0:   # heat rising off the coils (stepped)
                for i in range(4):
                    xx = bx - 150 + i * 100; ph = (tq * 1.5 + i * .25) % 1
                    heat(c, xx, by - bh / 2 - 10 - ph * 60, xx + 10, by - bh / 2 - 150 - ph * 60, min(1, hk * 1.5), w=9, amp=10, ph=i)
        callout(c, bx + bw / 2 - 70, by + 200, W * .82, 1545, 'warm coils', k(wt(5, 12), wt(5, 12) + .5), side='l', col=HOT)
    elif b == 6:  # the loop + 4 degrees
        hl_text(c, ['Round', 'and', 'round', 'it', 'goes'], W / 2, 495, 96, k(wt(6, 0), wt(6, 2) + .3), hl=(0, 2), seed=25)
        cx, cy, R = W * .5, 1000, 210
        for i, (a0, col, lab, lx, ly, al) in enumerate(((200, COOL, 'soaks up heat', cx, cy - R - 40, 'c'), (320, INK, 'squeezed', cx + R + 34, cy + 14, 'l'), (80, HOT, 'heat out', cx - R - 30, cy + R * .75, 'r'))):
            kk = k(wt(6, 0) + i * .35, wt(6, 0) + i * .35 + .6)
            if kk > 0:
                p = skia.Path(); p.addArc(skia.Rect(cx - R, cy - R, cx + R, cy + R), a0, 100 * eo(min(1, kk))); c.drawPath(p, stroke(col, 16))
                if kk >= 1:
                    ae = math.radians(a0 + 100); ex, ey = cx + R * math.cos(ae), cy + R * math.sin(ae); tx, ty = -math.sin(ae), math.cos(ae)
                    a = skia.Path(); a.moveTo(ex - tx * 34 + math.cos(ae) * 22, ey - ty * 34 + math.sin(ae) * 22); a.lineTo(ex, ey); a.lineTo(ex - tx * 34 - math.cos(ae) * 22, ey - ty * 34 - math.sin(ae) * 22)
                    c.drawPath(a, stroke(col, 16))
                    text(c, lab, lx, ly, 44, SANS, col, align=al)
        photo(c, 'snowflake', cx, cy, 1.0, 0, k(wt(6, 0), wt(6, 0) + .3), maxd=170, tint=COOL, tape=False)
        kn = k(wt(6, 9), wt(6, 9) + .3)
        if kn > 0:
            c.save(); c.translate(W * .5, 1430); s2 = back(min(1, kn)); c.scale(s2, s2)
            sz = 200; f2 = font(SANS, sz); w = f2.measureText('4°C')
            highlight(c, -w / 2 - 16, -sz * .72, w / 2 + 16, 24, k(wt(6, 9) + .1, wt(6, 10) + .2), seed=3)
            text(c, '4°C', 0, 0, sz, SANS, INK)
            c.restore()
        if tq > wt(6, 12):
            c.save(); c.translate(W * .72, 1545); c.rotate(-6); text(c, 'or colder', 0, 0, 56, SERIF, RED); c.restore()
    else:         # payoff: open door warms the kitchen
        hl_text(c, ['Door', 'open?'], W / 2, 495, 104, k(wt(7, 3), wt(7, 4) + .3), hl=(1,), seed=27)
        if tq > wt(7, 5) - .1: hl_text(c, ['Your', 'kitchen', 'gets', 'WARMER'], W / 2, 605, 90, k(wt(7, 13) - .1, wt(7, 13) + .3), hl=(3,), seed=29)
        fridge(c, W * .4, 1090, 330, 560, k(B[7] + 0.1, B[7] + 0.4), door=eio(k(wt(7, 3), wt(7, 4) + .3)))
        for i in range(2):   # a little cold spills out the front...
            heat(c, W * .4 + 60, 1100 + i * 120, W * .4 + 260, 1130 + i * 120, k(wt(7, 5) + i * .15, wt(7, 7) + i * .15), col=COOL, w=8, amp=8, ph=i)
        for i in range(3):   # ...but more heat comes out the back
            heat(c, W * .4 - 190, 960 + i * 140, W * .08, 880 + i * 140, k(wt(7, 9) + i * .12, wt(7, 12) + i * .12), col=HOT, w=11, amp=14, ph=i)
        kw = k(wt(7, 13), wt(7, 13) + .3)
        if kw > 0:
            stamp(c, 'WARMER!', W * .5, 1530, -6, kw, size=110)

K.default_sfx()
K.sfx(0.0, 'impact2', 0.45)                                                    # soft boom at the opening
K.sfx(0.15, 'paper', 0.5); K.sfx(wt(0, 3), 'scratch1', 0.3); K.sfx(wt(0, 8), 'scratch2', 0.3); K.sfx(wt(0, 8) - .2, 'pop', 0.3)
K.sfx(wt(1, 6), 'scratch1', 0.45); K.sfx(wt(1, 7), 'scratch2', 0.4); K.sfx(wt(1, 3), 'paper', 0.4); K.sfx(wt(1, 11), 'whoosh', 0.3); K.sfx(wt(1, 12), 'scratch1', 0.3)
K.sfx(B[2] + 0.1, 'paper', 0.4); K.sfx(wt(2, 4), 'scratch2', 0.3); K.sfx(wt(2, 5), 'bubble', 0.25); K.sfx(wt(2, 9), 'pop', 0.3)
K.sfx(wt(3, 2), 'bubble', 0.3); K.sfx(wt(3, 7), 'scratch1', 0.3); K.sfx(wt(3, 11) - .3, 'pop', 0.3); K.sfx(wt(3, 11) - .15, 'pop', 0.3); K.sfx(wt(3, 15) - .2, 'pop', 0.3)
K.sfx(wt(4, 3), 'scratch2', 0.3); K.sfx(wt(4, 3), 'swoosh3', 0.3); K.sfx(wt(4, 11), 'impact1', 0.35); K.sfx(wt(4, 11), 'scratch1', 0.3)
K.sfx(B[5] + 0.1, 'paper', 0.45); K.sfx(wt(5, 3), 'scratch2', 0.3); K.sfx(wt(5, 7), 'whoosh', 0.25); K.sfx(wt(5, 12), 'pop', 0.3)
K.sfx(wt(6, 0), 'scratch1', 0.3); K.sfx(wt(6, 9), 'ding1', 0.45); K.sfx(wt(6, 12), 'scratch2', 0.3)   # chime on the big number
K.sfx(B[7] + 0.1, 'paper', 0.45); K.sfx(wt(7, 3), 'swoosh1', 0.3); K.sfx(wt(7, 9), 'whoosh', 0.25)
K.sfx(wt(7, 13) - 1.2, 'riser', 0.35); K.sfx(wt(7, 13), 'impact2', 0.55)            # rise into a boom on the payoff

if __name__ == '__main__':
    K.run(scene, sys.argv, name='d07_fridge')
