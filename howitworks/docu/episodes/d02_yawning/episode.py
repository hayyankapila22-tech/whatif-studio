"""D02 — Why do we yawn, and why is it so catching? DOCU-COLLAGE (Vox-inspired) format.
Same script + voice as P19. Facts/sources: see paper/episodes/p19_yawning (oxygen idea = myth, debated, leading idea =
brain cooling, tired/bored/waking, contagious by seeing/hearing/reading).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from docukit import *

VO = [f'vo_{i}.wav' for i in range(6)]
S, DUR = timeline(VO)
BACKS = [paper_tex(PAPER, 11), paper_tex(PAPER, 12), grid_tex(13), paper_tex(CARD, 14, stains=False), paper_tex(PAPER, 15), paper_tex(PAPER, 16)]
K = Docu(S, DUR, BACKS, VO, music=os.environ.get('DOCU_MUSIC', 'timeless'))
B = K.B
ORANGE = (.95, .6, .25); COOL = (.3, .6, .95)

def card(c, x, y, w, h, rot, k, label, seed=0):
    """index card with a label strip at the bottom"""
    if k <= 0: return
    kk = eo(min(1, k)); c.save(); c.translate(x, y + (1 - kk) * 120); c.rotate(rot)
    c.drawRect(skia.Rect(-w / 2 + 10, -h / 2 + 14, w / 2 + 10, h / 2 + 14), paint((0, 0, 0), .25, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
    c.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), paint((.97, .96, .92)))
    for i in range(4): c.drawLine(-w / 2 + 20, -h / 2 + 70 + i * 50, w / 2 - 20, -h / 2 + 70 + i * 50, stroke(COOL, 2, .35, cap=False))
    c.drawLine(-w / 2 + 20, -h / 2 + 40, w / 2 - 20, -h / 2 + 40, stroke(RED, 3, .5, cap=False))
    s = fit(label, 44, SANS, w - 30); text(c, label, 0, h / 2 - 30, s, SANS)
    c.restore()

def string(c, x0, y0, x1, y1, k):
    """red string pinned between two points (sags a little)"""
    p = skia.Path(); p.moveTo(x0, y0); p.quadTo((x0 + x1) / 2, max(y0, y1) + 60, x1, y1)
    drawon(c, p, k, stroke(RED, 5))
    if k > 0: c.drawCircle(x0, y0, 12, paint(RED))
    if k >= 1: c.drawCircle(x1, y1, 12, paint(RED))

def scene(c, t, f):
    tq, b = f.tq, f.beat
    k = f.k
    if b == 0:   # hook
        doc_page(c, W * .5, 1230, 760, 860, 3, k(0.0, 0.3), title='The yawn', seed=2)
        photo(c, 'yawning_cat', W * .5, 1270, 1.0, -3, k(0.2, 0.5), maxd=620, tint=ORANGE)
        hl_text(c, ['Why', 'do', 'we', 'yawn?'], W / 2, 495, 96, k(0.5, 0.9), hl=(3,), seed=1)
        if tq > S[0] + 1.2: hl_text(c, ['and', 'why', 'is', 'it', 'so', 'catching?'], W / 2, 605, 80, k(S[0] + 1.5, S[0] + 1.9), hl=(5,), seed=3)
    elif b == 1:  # oxygen myth
        s0 = S[1]
        pos = hl_text(c, ['Old', 'idea:', 'you', 'need', 'more', 'oxygen'], W / 2, 505, 80, 0)
        if tq > s0 + 2.4:   # strike through "more oxygen"
            x0 = pos[4][0] - 10; x1 = pos[5][0] + pos[5][1] + 10
            p = skia.Path(); p.moveTo(x0, 478); p.lineTo(x1, 470); drawon(c, p, k(s0 + 2.4, s0 + 2.7), stroke(RED, 12))
        photo(c, 'lungs2', W * .36, 1100, 1.0, -5, k(B[1] + 0.1, B[1] + 0.4), maxd=520, tint=(.9, .45, .55))
        if tq > s0 + 0.9:
            kk = k(s0 + 0.9, s0 + 1.3); c.drawCircle(W * .74, 1000, 120 * back(min(1, kk)), paint(COOL, .9))
            if kk > .5: text(c, 'O2', W * .74, 1030, 96, SANS, (1, 1, 1))
        if tq > s0 + 2.6:
            c.save(); c.translate(W * .62, 1500); c.rotate(-7); text(c, 'MYTH', 0, 0, 170, SANS, RED); c.restore()
            underline(c, W * .38, W * .86, 1540, k(s0 + 2.7, s0 + 3.0), seed=4)
    elif b == 2:  # nobody knows -> best guess: cools the brain
        s0 = S[2]
        hl_text(c, ['Nobody', 'knows', 'for', 'sure'], W / 2, 495, 88, k(s0 + 0.5, s0 + 0.9), hl=(2, 3), seed=5)
        if tq > s0 + 2.0: hl_text(c, ['best', 'guess:', 'it', 'cools', 'your', 'brain'], W / 2, 605, 72, k(s0 + 3.0, s0 + 3.5), hl=(3, 4, 5), seed=7)
        photo(c, 'brain', W * .55, 1080, 1.0, -3, k(B[2] + 0.1, B[2] + 0.4), maxd=600, tint=(.95, .55, .6))
        for i in range(3):   # cool air arrows drawn into the brain
            kk = k(s0 + 3.0 + i * .2, s0 + 3.6 + i * .2)
            y = 1300 + i * 70; p = skia.Path(); p.moveTo(W * .08, y + 120); p.quadTo(W * .2, y + 40, W * .36, y - 40)
            drawon(c, p, kk, stroke(COOL, 12))
            if kk >= 1:
                a = skia.Path(); a.moveTo(W * .36 - 34, y - 40 + 2); a.lineTo(W * .36, y - 40); a.lineTo(W * .36 - 16, y - 40 + 34); c.drawPath(a, stroke(COOL, 12))
        callout(c, W * .3, 1440, W * .36, 1580, 'cooler air in', k(s0 + 3.8, s0 + 4.3), side='r')
    elif b == 3:  # when: tired, bored, waking up
        s0 = S[3]
        headline(c, 'When we yawn most', W / 2, 505, 86, k(s0 + 0.0, s0 + 0.5))
        for i, (nm, lab, ts) in enumerate((('sleeping_cat', 'TIRED', 1.0), ('books', 'BORED', 1.6), ('alarm_clock', 'JUST WOKE UP', 2.3))):
            x = W * (.25 + (i % 2) * .5) if i < 2 else W * .5; y = 900 if i < 2 else 1350
            card(c, x, y, 420, 380, -4 + i * 4, k(s0 + ts - .2, s0 + ts + .1), lab, seed=i)
            photo(c, nm, x, y - 50, 1.0, -4 + i * 4, k(s0 + ts, s0 + ts + .3), maxd=260, tint=ORANGE, tape=False, seed=i)
    elif b == 4:  # contagious: string board
        s0 = S[4]
        hl_text(c, ['Yawns', 'are', 'contagious'], W / 2, 495, 92, k(s0 + 0.5, s0 + 1.0), hl=(2,), seed=9)
        photo(c, 'yawning_dog', W * .5, 1350, 1.0, 3, k(B[4] + 0.1, B[4] + 0.4), maxd=460, tint=ORANGE)
        for i, (nm, lab, x, ts) in enumerate((('eye', 'SEE', W * .2, 1.4), ('headphones', 'HEAR', W * .5, 2.0), ('books', 'READ', W * .8, 2.7))):
            kk = k(s0 + ts, s0 + ts + .3)
            photo(c, nm, x, 850, 1.0, -6 + i * 6, kk, maxd=220, tape=False, seed=i)
            if kk > 0: text(c, lab, x, 1010, 52, SANS)
            string(c, x, 1050, W * .5 + (i - 1) * 90, 1170, k(s0 + ts + .2, s0 + ts + .6))
    else:         # did you just yawn?
        s0 = S[5]
        hl_text(c, ['So...', 'did', 'you', 'just', 'yawn?'], W / 2, 505, 92, k(s0 + 0.2, s0 + 0.6), hl=(4,), seed=11)
        photo(c, 'yawning_cat', W * .5, 1120, 1.0, 4, k(s0 + 0.0, s0 + 0.3), maxd=560, tint=ORANGE, seed=2)
        if tq > s0 + 1.4:
            c.save(); c.translate(W * .5, 1600); c.rotate(-5); text(c, 'Told you.', 0, 0, 120, SERIF, RED); c.restore()
            underline(c, W * .22, W * .78, 1640, k(s0 + 1.5, s0 + 1.9), seed=6)

K.default_sfx()
K.sfx(0.05, 'paper', 0.6); K.sfx(0.2, 'pop', 0.4); K.sfx(0.5, 'scratch1', 0.35); K.sfx(S[0] + 1.5, 'scratch2', 0.35)
K.sfx(B[1] + 0.1, 'paper', 0.4); K.sfx(S[1] + 0.9, 'pop', 0.4); K.sfx(S[1] + 2.4, 'scratch1', 0.5); K.sfx(S[1] + 2.6, 'impact1', 0.5); K.sfx(S[1] + 2.7, 'scratch2', 0.35)
K.sfx(B[2] + 0.1, 'paper', 0.4); K.sfx(S[2] + 0.5, 'scratch1', 0.35); K.sfx(S[2] + 3.0, 'whoosh', 0.4); K.sfx(S[2] + 3.0, 'scratch2', 0.35); K.sfx(S[2] + 3.8, 'pop', 0.35)
for ts in (1.0, 1.6, 2.3): K.sfx(S[3] + ts - .2, 'paper', 0.55); K.sfx(S[3] + ts, 'pop', 0.35)
K.sfx(B[4] + 0.1, 'paper', 0.4); K.sfx(S[4] + 0.5, 'scratch1', 0.35)
for ts in (1.4, 2.0, 2.7): K.sfx(S[4] + ts, 'pop', 0.4); K.sfx(S[4] + ts + .2, 'scratch2', 0.3)
K.sfx(S[5] + 0.0, 'paper', 0.5); K.sfx(S[5] + 0.2, 'scratch1', 0.35); K.sfx(S[5] + 1.4, 'impact1', 0.5); K.sfx(S[5] + 1.5, 'scratch2', 0.4); K.sfx(S[5] + 1.6, 'ding2', 0.35)

if __name__ == '__main__':
    K.run(scene, sys.argv, name='d02_yawning')
