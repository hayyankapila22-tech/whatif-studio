"""D06 — Why does helium make your voice squeaky? DOCU-COLLAGE (Vox-inspired) format.
Facts (plain, no studies):
- Your vocal cords vibrate at the same rate in helium; the basic pitch barely changes. What changes: sound travels
  almost 3x faster in helium (~970 m/s vs ~340 m/s in air), which shifts the resonances ("echo") of your mouth and
  throat upward, so higher frequencies get louder -> squeaky/thin "Donald Duck" sound.
  UNSW Physics: phys.unsw.edu.au/jw/speechmodel.html ; Live Science: livescience.com/34163-helium-voice-squeaky.html ;
  Science Focus: sciencefocus.com/the-human-body/why-does-helium-change-your-voice/
- A heavy gas (sulfur hexafluoride) does the opposite: sound is slower, resonances shift down, voice sounds deep.
- Safety: breathing helium displaces oxygen; inhaling from pressurised tanks is dangerous, can cause fainting.
The air-vs-helium speed bars use the real ratio (~2.9x); the "low notes / high notes" bars are illustrative (shape only).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from docukit import *

VO = [f'vo_{i}.wav' for i in range(6)]
S, DUR = timeline(VO)
BACKS = [paper_tex(PAPER, 61), grid_tex(62), paper_tex(PAPER, 63), grid_tex(64), paper_tex(CARD, 65, stains=False), paper_tex(PAPER, 66)]
K = Docu(S, DUR, BACKS, VO, music=os.environ.get('DOCU_MUSIC', 'timeless'))
B = K.B
PINK = (.95, .45, .65); COOL = (.25, .55, .9); BRASS = (.85, .65, .25)

def balloons(c, x, y, s, rot, k, seed=0):
    """flat drawn bunch of 3 balloons with strings"""
    if k <= 0: return
    kk = eo(min(1, k)); c.save(); c.translate(x, y + (1 - kk) * 100); c.rotate(rot); c.scale(s, s)
    for (bx, by, col, r) in ((-95, -120, PINK, 0), (95, -150, HI, 8), (0, -250, COOL, -4)):
        c.save(); c.translate(bx, by); c.rotate(r)
        p = skia.Path(); p.moveTo(0, 130); p.cubicTo(-30, 220, 30, 300, bx * -.6, 420 - by)
        c.drawPath(p, stroke(INK, 4))
        c.drawOval(skia.Rect(-100 + 10, -125 + 14, 100 + 10, 125 + 14), paint((0, 0, 0), .22, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
        c.drawOval(skia.Rect(-100, -125, 100, 125), paint(col))
        c.drawOval(skia.Rect(-100, -125, 100, 125), stroke(INK, 5))
        t = skia.Path(); t.moveTo(-16, 140); t.lineTo(16, 140); t.lineTo(0, 120); t.close(); c.drawPath(t, paint(col)); c.drawPath(t, stroke(INK, 4))
        c.drawOval(skia.Rect(-62, -92, -30, -30), paint((1, 1, 1), .7))
        c.restore()
    c.restore()

def wave(c, x0, x1, y, amp, cyc, k, col, ph=0):
    p = skia.Path()
    for i in range(121):
        u = i / 120; xx = lerp(x0, x1, u); yy = y + amp * math.sin(u * cyc * 2 * math.pi + ph)
        (p.moveTo if i == 0 else p.lineTo)(xx, yy)
    drawon(c, p, k, stroke(col, 9))

def tank(c, x, y, s, rot, k):
    """flat drawn gas tank labelled He"""
    if k <= 0: return
    kk = eo(min(1, k)); c.save(); c.translate(x, y + (1 - kk) * 100); c.rotate(rot); c.scale(s, s)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-110 + 14, -300 + 18, 110 + 14, 300 + 18), 90, 90), paint((0, 0, 0), .25, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-110, -300, 110, 300), 90, 90), paint((.82, .84, .86)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-110, -300, 110, 300), 90, 90), stroke(INK, 6))
    c.drawRect(skia.Rect(-110, -40, 110, 110), paint(HI)); c.drawRect(skia.Rect(-110, -40, 110, 110), stroke(INK, 5, cap=False))
    text(c, 'He', 0, 60, 110, SERIF, INK)
    c.drawRect(skia.Rect(-34, -370, 34, -300), paint(GREY)); c.drawRect(skia.Rect(-80, -400, 80, -370), paint(INK))
    c.drawLine(-60, -200, 60, -200, stroke((1, 1, 1), 6, .6))
    c.restore()

def arrow(c, x, y, L, up, k, col):
    if k <= 0: return
    d = -1 if up else 1; y1 = y + d * L * eo(min(1, k))
    c.drawLine(x, y, x, y1, stroke(col, 16))
    if k >= 1:
        p = skia.Path(); p.moveTo(x - 36, y1 - d * 36); p.lineTo(x, y1); p.lineTo(x + 36, y1 - d * 36); c.drawPath(p, stroke(col, 16))

def scene(c, t, f):
    tq, b = f.tq, f.beat
    k = f.k
    if b == 0:   # hook
        doc_page(c, W * .5, 1230, 760, 860, -3, k(0.0, 0.3), title='Helium', seed=6)
        balloons(c, W * .5, 1250, 1.05, 4, k(0.2, 0.5))
        hl_text(c, ['Why', 'does', 'helium'], W / 2, 495, 100, k(S[0] + 0.3, S[0] + 0.8), hl=(2,), seed=1)
        if tq > S[0] + 1.0: hl_text(c, ['make', 'you', 'squeaky?'], W / 2, 605, 90, k(S[0] + 1.6, S[0] + 2.1), hl=(2,), seed=3)
    elif b == 1:  # vocal cords don't change
        s0 = S[1]
        hl_text(c, ['Your', 'vocal', 'cords...'], W / 2, 495, 96, k(s0 + 1.2, s0 + 1.8), hl=(1, 2), seed=5)
        if tq > s0 + 1.6: hl_text(c, ["don't", 'change', 'at', 'all'], W / 2, 605, 86, k(s0 + 2.0, s0 + 2.6), hl=(0, 1), seed=7)
        text(c, 'in air', W * .14, 860, 48, SANS, INK, align='l')
        wave(c, W * .14, W * .86, 980, 70, 5, k(B[1] + 0.1, s0 + 1.2), INK)
        if tq > s0 + 1.2: text(c, 'in helium', W * .14, 1160, 48, SANS, PINK, align='l')
        wave(c, W * .14, W * .86, 1280, 70, 5, k(s0 + 1.2, s0 + 2.2), PINK)
        if tq > s0 + 2.4:
            c.save(); c.translate(W * .5, 1520); c.rotate(-5); s2 = back(min(1, k(s0 + 2.4, s0 + 2.7))); c.scale(s2, s2)
            f2 = font(SANS, 84); w = f2.measureText('SAME BUZZ')
            c.drawRect(skia.Rect(-w / 2 - 26, -80, w / 2 + 26, 28), stroke(RED, 8, cap=False)); text(c, 'SAME BUZZ', 0, 0, 84, SANS, RED)
            c.restore()
    elif b == 2:  # sound ~3x faster
        s0 = S[2]
        hl_text(c, ['Sound', 'is', 'almost'], W / 2, 495, 96, k(s0 + 0.3, s0 + 0.9), seed=9)
        if tq > s0 + 0.8: hl_text(c, ['3x', 'faster', 'in', 'helium'], W / 2, 605, 90, k(s0 + 1.0, s0 + 1.8), hl=(0, 1), seed=11)
        x0 = W * .1; full = W * .78
        ka = k(s0 + 1.8, s0 + 2.3); kh = k(s0 + 2.6, s0 + 3.6)
        if ka > 0:
            text(c, 'air', x0, 960, 52, SANS, INK, align='l')
            c.drawRect(skia.Rect(x0, 990, x0 + full / 2.86 * eo(min(1, ka)), 1090), paint(INK))
        if kh > 0:
            text(c, 'helium', x0, 1240, 52, SANS, PINK, align='l')
            c.drawRect(skia.Rect(x0, 1270, x0 + full * eo(min(1, kh)), 1370), paint(PINK))
            c.drawRect(skia.Rect(x0, 1270, x0 + full * eo(min(1, kh)), 1370), stroke(INK, 4, cap=False))
        if tq > s0 + 3.6: text(c, 'almost 3x', x0 + full - 10, 1460, 64, SERIF, RED, align='r')
    elif b == 3:  # echo shifts -> high notes louder
        s0 = S[3]
        hl_text(c, ['Your', 'mouth', 'and', 'throat', 'echo'], W / 2, 495, 90, k(s0 + 0.6, s0 + 1.4), hl=(4,), seed=13)
        if tq > s0 + 2.2: hl_text(c, ['high', 'notes', 'get', 'louder'], W / 2, 605, 86, k(s0 + 2.7, s0 + 3.4), hl=(0, 1, 3), seed=15)
        base = 1420; n = 7; bw = 86; gap = 30; x0 = W / 2 - (n * bw + (n - 1) * gap) / 2
        ax = skia.Path(); ax.moveTo(x0 - 30, base); ax.lineTo(x0 + n * (bw + gap), base)
        drawon(c, ax, k(B[3] + 0.1, s0 + 0.4), stroke(INK, 6))
        air = [.8, .95, .7, .5, .35, .22, .15]; he = [.35, .42, .5, .7, .9, .95, .8]
        ku = k(s0 + 0.8, s0 + 1.6); kc = eio(k(s0 + 2.8, s0 + 3.8))
        for i in range(n):
            hh = 520 * lerp(air[i], he[i], kc) * eo(min(1, ku * 1.4 - i * .06)) if ku > 0 else 0
            col = tuple(lerp(a, b2, kc) for a, b2 in zip(GREY, PINK if i >= 3 else GREY))
            xx = x0 + i * (bw + gap)
            if hh > 0: c.drawRect(skia.Rect(xx, base - hh, xx + bw, base), paint(col))
        if tq > s0 + 0.6:
            text(c, 'low notes', x0, base + 64, 44, SANS_M, GREY, align='l'); text(c, 'high notes', x0 + n * (bw + gap) - gap, base + 64, 44, SANS_M, GREY, align='r')
        if tq > s0 + 3.2:
            callout(c, x0 + 5 * (bw + gap) + bw / 2, base - 520 * .95 - 10, W * .3, 800, 'in helium', k(s0 + 3.4, s0 + 3.9), side='l', col=RED)
    elif b == 4:  # heavy gas -> deep
        s0 = S[4]
        hl_text(c, ['Heavy', 'gas?'], W / 2, 495, 100, k(s0 + 0.4, s0 + 1.0), hl=(0,), seed=17)
        if tq > s0 + 2.6: hl_text(c, ['super', 'deep', 'voice'], W / 2, 605, 90, k(s0 + 3.4, s0 + 4.0), hl=(1,), seed=19)
        balloons(c, W * .28, 1080, 0.62, -6, k(B[4] + 0.1, B[4] + 0.4))
        arrow(c, W * .14, 1300, 160, True, k(s0 + 0.8, s0 + 1.2), PINK)
        if tq > s0 + 0.9: text(c, 'light gas', W * .28, 1450, 50, SANS); text(c, 'higher', W * .28, 1510, 46, SANS_M, GREY)
        photo(c, 'tuba2', W * .72, 980, 1.0, 6, k(s0 + 2.0, s0 + 2.3), maxd=440, tint=BRASS)
        arrow(c, W * .9, 1150, 160, False, k(s0 + 3.4, s0 + 3.8), INK)
        if tq > s0 + 3.5: text(c, 'heavy gas', W * .72, 1450, 50, SANS); text(c, 'deeper', W * .72, 1510, 46, SANS_M, GREY)
        c.drawLine(W * .5, 820, W * .5, 1500, stroke(INK, 3, .5, cap=False))
    else:         # safety
        s0 = S[5]
        hl_text(c, ['Never', 'from', 'a', 'tank'], W / 2, 495, 100, k(s0 + 0.2, s0 + 0.9), hl=(0,), seed=21)
        if tq > s0 + 1.8: hl_text(c, ['Helium', 'has', 'no', 'oxygen'], W / 2, 605, 86, k(s0 + 2.1, s0 + 2.7), hl=(2, 3), seed=23)
        tank(c, W * .5, 1150, 1.0, 4, k(B[5] + 0.1, B[5] + 0.4))
        kx = k(s0 + 0.8, s0 + 1.3)
        if kx > 0:   # red "no" circle + slash
            p = skia.Path(); p.addCircle(W * .5, 1130, 330); drawon(c, p, min(1, kx * 1.5), stroke(RED, 22))
            if kx > .66:
                q = skia.Path(); q.moveTo(W * .5 - 230, 1130 - 230); q.lineTo(W * .5 + 230, 1130 + 230); drawon(c, q, (kx - .66) * 3, stroke(RED, 22))
        if tq > s0 + 3.6:
            text(c, 'It can make you pass out.', W * .5, 1560, 52, SERIF, INK)
            underline(c, W * .2, W * .8, 1590, k(s0 + 3.7, s0 + 4.1), seed=7)

K.default_sfx()
K.sfx(0.05, 'paper', 0.6); K.sfx(0.2, 'pop', 0.4); K.sfx(S[0] + 0.3, 'scratch1', 0.35); K.sfx(S[0] + 1.6, 'scratch2', 0.35); 
K.sfx(S[1] + 1.2, 'scratch1', 0.35); K.sfx(S[1] + 1.2, 'scratch2', 0.25); K.sfx(S[1] + 2.0, 'scratch1', 0.35); K.sfx(S[1] + 2.4, 'impact1', 0.45)
K.sfx(S[2] + 0.3, 'scratch2', 0.35); K.sfx(S[2] + 1.0, 'scratch1', 0.35); K.sfx(S[2] + 1.8, 'swoosh1', 0.3); K.sfx(S[2] + 2.6, 'whoosh', 0.4); K.sfx(S[2] + 3.6, 'ding2', 0.3)
K.sfx(S[3] + 0.6, 'scratch1', 0.35); K.sfx(S[3] + 0.8, 'pop', 0.3); K.sfx(S[3] + 2.7, 'scratch2', 0.35); K.sfx(S[3] + 2.8, 'sparkle1', 0.25); K.sfx(S[3] + 3.4, 'pop', 0.3)
K.sfx(B[4] + 0.1, 'paper', 0.45); K.sfx(S[4] + 0.4, 'scratch1', 0.35); K.sfx(S[4] + 0.8, 'whoosh', 0.3); K.sfx(S[4] + 2.0, 'paper', 0.45); K.sfx(S[4] + 3.4, 'scratch2', 0.35); K.sfx(S[4] + 3.4, 'impact2', 0.3)
K.sfx(B[5] + 0.1, 'paper', 0.5); K.sfx(S[5] + 0.2, 'scratch1', 0.35); K.sfx(S[5] + 0.8, 'scratch2', 0.5); K.sfx(S[5] + 1.2, 'impact1', 0.4); K.sfx(S[5] + 2.1, 'scratch1', 0.35); K.sfx(S[5] + 3.7, 'scratch2', 0.35)

if __name__ == '__main__':
    K.run(scene, sys.argv, name='d06_helium_voice')
