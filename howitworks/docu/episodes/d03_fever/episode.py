"""D03 — Why does your body give itself a fever? DOCU-COLLAGE (Vox-inspired) format. Educational only, not medical advice.
Same script + voice as P20. Facts/sources: see paper/episodes/p20_fever (brain thermostat raises the set point; until body
temp catches up you feel cold and shiver; many germs grow less well when warmer, immune cells work faster; rest, fluids,
doctor if very high). The set-point chart is illustrative (shape only, no numbers).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from docukit import *

VO = [f'vo_{i}.wav' for i in range(6)]
S, DUR = timeline(VO)
BACKS = [paper_tex(PAPER, 21), paper_tex(CARD, 22, stains=False), paper_tex(PAPER, 23), grid_tex(24), paper_tex(PAPER, 25), paper_tex(PAPER, 26)]
K = Docu(S, DUR, BACKS, VO, music=os.environ.get('DOCU_MUSIC', 'timeless'))
B = K.B
HOT = (.92, .35, .25); COOL = (.3, .6, .95); GERM = (.75, .35, .75)

def dial(c, x, y, R, val, k):
    """flat thermostat dial, needle at val 0..1"""
    if k <= 0: return
    s = eo(min(1, k)); c.save(); c.translate(x, y); c.scale(s, s)
    c.drawCircle(8, 12, R + 20, paint((0, 0, 0), .2, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
    c.drawCircle(0, 0, R + 20, paint((.97, .96, .92))); c.drawCircle(0, 0, R + 20, stroke(INK, 6))
    for i in range(24):
        u = i / 23; a0 = 135 + i * 270 / 24
        p = skia.Path(); p.addArc(skia.Rect(-R + 30, -R + 30, R - 30, R - 30), a0, 270 / 24 + .5)
        c.drawPath(p, stroke(tuple(lerp(a, b, u) for a, b in zip(COOL, HOT)), 26, cap=False))
    a = math.radians(135 + 270 * val); p = skia.Path(); p.moveTo(0, 0); p.lineTo((R - 60) * math.cos(a), (R - 60) * math.sin(a))
    c.drawPath(p, stroke(INK, 16)); c.drawCircle(0, 0, 24, paint(INK)); c.restore()

def check(c, x, y, k, label, size=64):
    """checkbox + drawn tick + label"""
    c.drawRect(skia.Rect(x, y - 50, x + 60, y + 10), stroke(INK, 5, cap=False))
    p = skia.Path(); p.moveTo(x + 8, y - 22); p.lineTo(x + 26, y - 2); p.lineTo(x + 70, y - 64)
    drawon(c, p, k, stroke(RED, 10))
    text(c, label, x + 100, y, size, SERIF, INK, align='l')

def arrow(c, x, y, L, up, k, col):
    if k <= 0: return
    d = -1 if up else 1; y1 = y + d * L * eo(min(1, k))
    c.drawLine(x, y, x, y1, stroke(col, 18))
    if k >= 1:
        p = skia.Path(); p.moveTo(x - 40, y1 - d * 40); p.lineTo(x, y1); p.lineTo(x + 40, y1 - d * 40); c.drawPath(p, stroke(col, 18))

def scene(c, t, f):
    tq, b = f.tq, f.beat
    k = f.k
    if b == 0:   # hook
        doc_page(c, W * .5, 1240, 760, 860, -3, k(0.0, 0.3), title='Fever', seed=4)
        photo(c, 'thermometer', W * .46, 1270, 1.0, -20, k(0.2, 0.5), maxd=560, tint=HOT)
        photo(c, 'germ', W * .76, 1560, 1.0, 8, k(S[0] + 1.6, S[0] + 1.9), maxd=260, tint=GERM, tape=False)
        hl_text(c, ['Why', 'do', 'we', 'get', 'a', 'fever'], W / 2, 495, 92, k(0.5, 0.9), hl=(5,), seed=1)
        if tq > S[0] + 1.3: hl_text(c, ["when", "we're", "sick?"], W / 2, 605, 86, k(S[0] + 1.6, S[0] + 2.0), hl=(2,), seed=3)
    elif b == 1:  # not the illness, the defence
        s0 = S[1]
        hl_text(c, ["It's", 'your', 'body', 'fighting', 'back'], W / 2, 505, 86, k(s0 + 1.6, s0 + 2.1), hl=(3, 4), seed=5)
        photo(c, 'germ', W * .28, 1000, 1.0, -6, k(B[1] + 0.1, B[1] + 0.4), maxd=360, tint=GERM)
        text(c, 'THE ILLNESS', W * .28, 1260, 50, SANS)
        text(c, '= germs', W * .28, 1325, 46, SANS_M, INK)
        photo(c, 'shield', W * .72, 1000, 1.0, 6, k(s0 + 1.6, s0 + 1.9), maxd=340, tint=COOL)
        if tq > s0 + 1.6:
            text(c, 'THE FEVER', W * .72, 1260, 50, SANS); text(c, '= your defence', W * .72, 1325, 46, SANS_M, INK)
            underline(c, W * .54, W * .9, 1360, k(s0 + 2.0, s0 + 2.4), seed=3)
        c.drawLine(W * .5, 820, W * .5, 1380, stroke(INK, 3, .5, cap=False))
    elif b == 2:  # brain thermostat
        s0 = S[2]
        hl_text(c, ['Your', "brain's", 'thermostat'], W / 2, 495, 92, k(s0 + 0.9, s0 + 1.4), hl=(2,), seed=7)
        if tq > s0 + 2.4: hl_text(c, ['germs', 'show', 'up', '=', 'turned', 'up'], W / 2, 605, 76, k(s0 + 3.6, s0 + 4.0), hl=(4, 5), seed=9)
        photo(c, 'brain', W * .3, 900, 1.0, -4, k(B[2] + 0.1, B[2] + 0.4), maxd=420, tint=(.95, .55, .6))
        val = 0.3 + 0.5 * eio(k(s0 + 3.6, s0 + 4.4))
        dial(c, W * .64, 1320, 230, val, k(s0 + 1.0, s0 + 1.4))
        callout(c, W * .38, 1000, W * .3, 1250, 'built-in', k(s0 + 1.4, s0 + 1.9), side='l')
        photo(c, 'germ', W * .2, 1500, 1.0, -8, k(s0 + 2.6, s0 + 2.9), maxd=200, tint=GERM, tape=False)
    elif b == 3:  # why you shiver: set point vs body temp chart
        s0 = S[3]
        hl_text(c, ['Why', 'you', 'shiver'], W / 2, 495, 96, k(s0 + 0.4, s0 + 0.8), hl=(2,), seed=11)
        if tq > s0 + 2.4: hl_text(c, ['heating', 'up', 'on', 'purpose'], W / 2, 605, 78, k(s0 + 2.8, s0 + 3.2), hl=(2, 3), seed=13)
        ox, oy, gw, gh = W * .16, 1440, W * .7, 520
        ax = skia.Path(); ax.moveTo(ox, oy - gh); ax.lineTo(ox, oy); ax.lineTo(ox + gw, oy)
        drawon(c, ax, k(B[3] + 0.1, s0 + 0.5), stroke(INK, 6))
        if tq > s0 + 0.4:
            text(c, 'time', ox + gw - 40, oy + 60, 40, SANS_M, GREY)
            c.save(); c.translate(ox - 30, oy - gh / 2); c.rotate(-90); text(c, 'temperature', 0, 0, 40, SANS_M, GREY); c.restore()
        sp = skia.Path(); bt = skia.Path(); pts = []
        for i in range(61):
            u = i / 60; xx = ox + u * gw
            ys = oy - gh * (.3 if u < .25 else .82); yb = oy - gh * (.3 + .52 * (1 - math.exp(-max(0, u - .25) * 5)))
            (sp.moveTo if i == 0 else sp.lineTo)(xx, ys); (bt.moveTo if i == 0 else bt.lineTo)(xx, yb); pts.append((xx, ys, yb))
        kb = k(s0 + 0.6, s0 + 1.6); kg = k(s0 + 1.6, s0 + 2.2)
        if kg > 0:   # shaded gap = "feels cold"
            g = skia.Path(); n = int(15 + 25 * kg)
            for i in range(15, n + 1): (g.moveTo if i == 15 else g.lineTo)(pts[i][0], pts[i][1])
            for i in range(n, 14, -1): g.lineTo(pts[i][0], pts[i][2])
            g.close(); c.drawPath(g, paint(COOL, .3))
        drawon(c, sp, kb, stroke(HOT, 9))
        drawon(c, bt, kb, stroke(INK, 9))
        if kb >= 1:
            text(c, 'thermostat setting', ox + gw * .5, oy - gh * .82 - 30, 38, SANS, HOT, align='l')
            text(c, 'your body', ox + gw * .62, oy - gh * .55 + 50, 38, SANS, INK, align='l')
        callout(c, ox + gw * .36, oy - gh * .6, ox + gw * .08, oy - gh * 1.02, 'feels cold: shiver!', k(s0 + 2.0, s0 + 2.5), side='r', col=COOL)
    elif b == 4:  # germs slow, defenders speed up
        s0 = S[4]
        hl_text(c, ['Heat', 'helps', 'you', 'win'], W / 2, 505, 96, k(s0 + 0.3, s0 + 0.7), hl=(1, 2, 3), seed=15)
        photo(c, 'germ', W * .28, 1000, 1.0, -6, k(B[4] + 0.1, B[4] + 0.4), maxd=340, tint=GERM)
        arrow(c, W * .28, 1220, 220, False, k(s0 + 1.2, s0 + 1.6), RED)
        if tq > s0 + 1.4: text(c, 'germs', W * .28, 1540, 54, SANS); text(c, 'slow down', W * .28, 1600, 46, SANS_M, GREY)
        photo(c, 'shield', W * .72, 1000, 1.0, 6, k(s0 + 2.6, s0 + 2.9), maxd=320, tint=COOL)
        arrow(c, W * .72, 1440, 220, True, k(s0 + 3.0, s0 + 3.4), (.2, .6, .3))
        if tq > s0 + 3.2: text(c, 'defenders', W * .72, 1540, 54, SANS); text(c, 'speed up', W * .72, 1600, 46, SANS_M, GREY)
    else:         # what to do: checklist
        s0 = S[5]
        doc_page(c, W * .5, 1120, 820, 700, 2, k(B[5] + 0.1, B[5] + 0.4), title='What to do', lines=0, seed=6)
        if tq > s0 + 0.2:
            c.save(); c.translate(W * .5, 1120); c.rotate(2)
            check(c, -330, -110, k(s0 + 0.3, s0 + 0.6), 'Rest')
            check(c, -330, 30, k(s0 + 1.0, s0 + 1.3), 'Drink water')
            check(c, -330, 170, k(s0 + 2.4, s0 + 2.7), 'Very high? See a doctor', size=52)
            c.restore()
        photo(c, 'water_glass', W * .84, 1470, 1.0, 8, k(s0 + 1.0, s0 + 1.3), maxd=220, tint=COOL, tape=False)
        hl_text(c, ['Rest,', 'water,', 'and', 'a', 'doctor', 'if', 'needed'], W / 2, 505, 76, k(s0 + 2.4, s0 + 2.8), hl=(4,), seed=17)
        text(c, 'Educational only, not medical advice.', W * .4, 1540, 34, SANS_M, GREY)

K.default_sfx()
K.sfx(0.05, 'paper', 0.6); K.sfx(0.2, 'pop', 0.4); K.sfx(0.5, 'scratch1', 0.35); K.sfx(S[0] + 1.6, 'scratch2', 0.35); K.sfx(S[0] + 1.6, 'pop', 0.35)
K.sfx(B[1] + 0.1, 'paper', 0.4); K.sfx(S[1] + 1.6, 'scratch1', 0.35); K.sfx(S[1] + 1.6, 'pop', 0.4); K.sfx(S[1] + 2.0, 'scratch2', 0.4)
K.sfx(B[2] + 0.1, 'paper', 0.4); K.sfx(S[2] + 0.9, 'scratch1', 0.35); K.sfx(S[2] + 1.0, 'pop', 0.4); K.sfx(S[2] + 1.4, 'pop', 0.3); K.sfx(S[2] + 2.6, 'pop', 0.35); K.sfx(S[2] + 3.6, 'scratch2', 0.35); K.sfx(S[2] + 3.7, 'whoosh', 0.35)
K.sfx(S[3] + 0.4, 'scratch1', 0.35); K.sfx(S[3] + 0.6, 'scratch2', 0.3); K.sfx(S[3] + 2.0, 'pop', 0.35); K.sfx(S[3] + 2.8, 'scratch1', 0.35)
K.sfx(S[4] + 0.3, 'scratch2', 0.35); K.sfx(S[4] + 1.2, 'whoosh', 0.35); K.sfx(S[4] + 2.6, 'paper', 0.45); K.sfx(S[4] + 3.0, 'whoosh', 0.35); K.sfx(S[4] + 3.2, 'ding2', 0.3)
K.sfx(B[5] + 0.1, 'paper', 0.5)
for ts in (0.3, 1.0, 2.4): K.sfx(S[5] + ts, 'scratch1', 0.45)
K.sfx(S[5] + 2.4, 'scratch2', 0.3); K.sfx(S[5] + 2.8, 'ding1', 0.3)

if __name__ == '__main__':
    K.run(scene, sys.argv, name='d03_fever')
