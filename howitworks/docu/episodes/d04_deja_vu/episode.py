"""D04 — What is deja vu? DOCU-COLLAGE (Vox-inspired) format. Educational only, not medical advice.
Facts (plain, no studies):
- Deja vu = French for "already seen"; the feeling you've lived this exact moment before. Roughly 60-80% of people
  have had it ("about two in three").  Cleveland Clinic: health.clevelandclinic.org/deja-vu-what-it-is-and-when-it-may-be-cause-for-concern
- Cause not known for sure; leading idea = a brief mix-up in the brain's memory/familiarity system: the "this is familiar"
  feeling fires without a real memory behind it. Scientific American: scientificamerican.com/article/what-causes-the-feeling-of-deja-vu/
- Most common in teens/young adults, less with age; more likely when tired or stressed; lasts seconds (on screen only).
  Brain & Life (AAN): brainandlife.org/articles/deja-vu-cause-effects-epilepsy (very frequent deja vu with other symptoms -> doctor)
The "how often vs age" line is illustrative (shape only, no numbers).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from docukit import *

VO = [f'vo_{i}.wav' for i in range(6)]
S, DUR = timeline(VO)
BACKS = [paper_tex(PAPER, 41), grid_tex(42), paper_tex(PAPER, 43), paper_tex(CARD, 44, stains=False), grid_tex(45), paper_tex(PAPER, 46)]
K = Docu(S, DUR, BACKS, VO, music=os.environ.get('DOCU_MUSIC', 'timeless'))
B = K.B
PURP = (.55, .4, .85); TEAL = (.2, .6, .62)

def person(c, x, y, s, col, a=1.0):
    """flat person icon (head + shoulders)"""
    c.drawCircle(x, y - 70 * s, 42 * s, paint(col, a))
    r = skia.RRect.MakeRectXY(skia.Rect(x - 70 * s, y - 20 * s, x + 70 * s, y + 90 * s), 60 * s, 60 * s)
    c.drawRRect(r, paint(col, a))

def card(c, x, y, w, h, rot, k, label, seed=0):
    if k <= 0: return
    kk = eo(min(1, k)); c.save(); c.translate(x, y + (1 - kk) * 120); c.rotate(rot)
    c.drawRect(skia.Rect(-w / 2 + 10, -h / 2 + 14, w / 2 + 10, h / 2 + 14), paint((0, 0, 0), .25, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
    c.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), paint((.97, .96, .92)))
    c.drawLine(-w / 2 + 20, -h / 2 + 40, w / 2 - 20, -h / 2 + 40, stroke(RED, 3, .5, cap=False))
    s = fit(label, 46, SANS, w - 40); text(c, label, 0, h / 2 - 34, s, SANS)
    c.restore()

def scene(c, t, f):
    tq, b = f.tq, f.beat
    k = f.k
    if b == 0:   # hook
        doc_page(c, W * .5, 1230, 760, 860, -3, k(0.0, 0.3), title='Déjà vu', seed=3)
        photo(c, 'clock', W * .44, 1250, 1.0, -6, k(0.2, 0.5), maxd=520, tint=PURP)
        hl_text(c, ['Lived', 'this', 'moment'], W / 2, 495, 96, k(S[0] + 1.7, S[0] + 2.2), hl=(2,), seed=1)
        if tq > S[0] + 2.6: hl_text(c, ['before?'], W / 2, 605, 90, k(S[0] + 2.8, S[0] + 3.2), hl=(0,), seed=3)
    elif b == 1:  # name + 2 in 3
        s0 = S[1]
        pos = hl_text(c, ['Déjà', 'vu', '=', '"already', 'seen"'], W / 2, 495, 92, k(s0 + 2.0, s0 + 2.6), hl=(3, 4), seed=5)
        photo(c, 'eye', W * .5, 880, 1.0, -4, k(B[1] + 0.1, B[1] + 0.4), maxd=330, tint=TEAL)
        if tq > s0 + 2.4:
            for i in range(3):
                kk = k(s0 + 3.0 + i * .25, s0 + 3.3 + i * .25)
                if kk > 0:
                    sc = back(min(1, kk))
                    person(c, W * (.25 + i * .25), 1320, 1.15 * sc, RED if i < 2 else GREY, 1 if i < 2 else .45)
            if tq > s0 + 3.9:
                text(c, 'about 2 in 3 people', W * .5, 1540, 64, SERIF)
                underline(c, W * .2, W * .8, 1575, k(s0 + 4.0, s0 + 4.4), seed=2)
    elif b == 2:  # nobody knows -> brain mix-up
        s0 = S[2]
        hl_text(c, ['Nobody', 'knows', 'for', 'sure'], W / 2, 495, 92, k(s0 + 0.2, s0 + 0.7), hl=(1,), seed=7)
        if tq > s0 + 1.4: hl_text(c, ['best', 'guess:', 'a', 'brain', 'mix-up'], W / 2, 605, 80, k(s0 + 3.2, s0 + 3.7), hl=(3, 4), seed=9)
        photo(c, 'brain', W * .5, 1110, 1.0, -3, k(B[2] + 0.1, B[2] + 0.4), maxd=640, tint=(.95, .55, .6))
        if tq > s0 + 2.6:
            c.save(); c.translate(W * .8, 900); c.rotate(12); text(c, '?', 0, 0, 220, SERIF, RED); c.restore()
        callout(c, W * .44, 1060, W * .2, 1450, 'memory + familiarity', k(s0 + 2.8, s0 + 3.3), side='r')
    elif b == 3:  # familiar signal, no real memory
        s0 = S[3]
        hl_text(c, ['"This', 'feels', 'familiar"'], W / 2, 495, 90, k(s0 + 0.5, s0 + 1.1), hl=(1, 2), seed=11)
        if tq > s0 + 2.0: hl_text(c, ['...with', 'no', 'real', 'memory'], W / 2, 605, 80, k(s0 + 2.3, s0 + 2.9), hl=(1, 2, 3), seed=13)
        card(c, W * .28, 1080, 400, 460, -4, k(s0 + 0.8, s0 + 1.1), 'FAMILIAR FEELING', seed=1)
        photo(c, 'light_bulb', W * .28, 1040, 1.0, -4, k(s0 + 1.0, s0 + 1.3), maxd=270, tint=HI, tape=False)
        card(c, W * .72, 1120, 400, 460, 4, k(s0 + 2.4, s0 + 2.7), 'REAL MEMORY', seed=2)
        if tq > s0 + 2.7:   # empty dashed frame + red X on the memory card
            c.save(); c.translate(W * .72, 1080); c.rotate(4)
            eff = skia.DashPathEffect.Make([20, 14], 0); p = stroke(GREY, 5); p.setPathEffect(eff)
            c.drawRect(skia.Rect(-130, -140, 130, 110), p); c.restore()
            kx = k(s0 + 3.0, s0 + 3.4)
            x0, y0 = W * .72, 1070
            p1 = skia.Path(); p1.moveTo(x0 - 120, y0 - 120); p1.lineTo(x0 + 120, y0 + 110)
            p2 = skia.Path(); p2.moveTo(x0 + 120, y0 - 120); p2.lineTo(x0 - 120, y0 + 110)
            drawon(c, p1, min(1, kx * 2), stroke(RED, 16)); drawon(c, p2, max(0, kx * 2 - 1), stroke(RED, 16))
        if tq > s0 + 1.2:
            p = skia.Path(); p.moveTo(W * .28, 1340); p.quadTo(W * .5, 1520, W * .7, 1390)
            drawon(c, p, k(s0 + 1.3, s0 + 2.3), stroke(RED, 5))
            if tq > s0 + 2.3: text(c, 'no link!', W * .5, 1560, 56, SANS, RED)
    elif b == 4:  # young, tired, stressed; seconds
        s0 = S[4]
        hl_text(c, ['Young,', 'tired', 'or', 'stressed'], W / 2, 495, 92, k(s0 + 1.1, s0 + 2.3), hl=(0, 1, 3), seed=15)
        if tq > s0 + 1.2: hl_text(c, ['(and', 'it', 'lasts', 'seconds)'], W / 2, 605, 72, k(s0 + 1.4, s0 + 1.8), hl=(3,), seed=17)
        ox, oy, gw, gh = W * .14, 1240, W * .5, 420
        ax = skia.Path(); ax.moveTo(ox, oy - gh); ax.lineTo(ox, oy); ax.lineTo(ox + gw, oy)
        drawon(c, ax, k(B[4] + 0.1, s0 + 0.5), stroke(INK, 6))
        if tq > s0 + 0.4:
            text(c, 'age', ox + gw - 30, oy + 56, 40, SANS_M, GREY)
            c.save(); c.translate(ox - 28, oy - gh / 2); c.rotate(-90); text(c, 'how often', 0, 0, 40, SANS_M, GREY); c.restore()
        ln = skia.Path()
        for i in range(41):
            u = i / 40; xx = ox + 20 + u * (gw - 40); yy = oy - gh * (.18 + .7 * math.exp(-((u - .18) ** 2) / .03) * (u < .18) + .7 * math.exp(-(u - .18) * 3.2) * (u >= .18))
            (ln.moveTo if i == 0 else ln.lineTo)(xx, yy)
        drawon(c, ln, k(s0 + 0.2, s0 + 1.2), stroke(PURP, 10))
        photo(c, 'stopwatch', W * .8, 880, 1.0, 6, k(s0 + 1.2, s0 + 1.5), maxd=300, tint=TEAL)
        if tq > s0 + 1.5: text(c, 'a few seconds', W * .77, 1100, 42, SANS)
        for i, (lab, ts) in enumerate((('TIRED', 1.75), ('STRESSED', 2.15))):
            kk = k(s0 + ts, s0 + ts + .3)
            if kk > 0:
                c.save(); c.translate(W * (.3 + i * .38), 1450 + i * 40); c.rotate(-4 + i * 6); s2 = back(min(1, kk)); c.scale(s2, s2)
                f2 = font(SANS, 58); w = f2.measureText(lab)
                c.drawRect(skia.Rect(-w / 2 - 22, -56, w / 2 + 22, 20), paint(INK)); text(c, lab, 0, 0, 58, SANS, HI)
                c.restore()
    else:         # not the future
        s0 = S[5]
        hl_text(c, ['Not', 'seeing', 'the', 'future'], W / 2, 495, 92, k(s0 + 1.6, s0 + 2.2), hl=(3,), seed=19)
        photo(c, 'crystal_ball', W * .5, 1030, 1.0, 3, k(B[5] + 0.1, B[5] + 0.4), maxd=480, tint=PURP)
        if tq > s0 + 2.2:
            c.save(); c.translate(W * .72, 820); c.rotate(-10); text(c, 'NOPE', 0, 0, 130, SANS, RED); c.restore()
        if tq > s0 + 3.0: hl_text(c, ['just', 'a', 'tiny', 'brain', 'mix-up'], W / 2, 605, 80, k(s0 + 3.6, s0 + 4.3), hl=(3, 4), seed=21)
        if tq > s0 + 3.4:
            text(c, 'Happens a lot, with other symptoms? See a doctor.', W * .5, 1440, 36, SANS_M, INK)
            text(c, 'Educational only, not medical advice.', W * .5, 1500, 34, SANS_M, GREY)

K.default_sfx()
K.sfx(0.05, 'paper', 0.6); K.sfx(0.2, 'pop', 0.4); K.sfx(S[0] + 1.7, 'scratch1', 0.35); K.sfx(S[0] + 2.8, 'scratch2', 0.35)
K.sfx(B[1] + 0.1, 'paper', 0.4); K.sfx(S[1] + 2.0, 'scratch1', 0.35)
for i in range(3): K.sfx(S[1] + 3.0 + i * .25, 'pop', 0.35)
K.sfx(S[1] + 4.0, 'scratch2', 0.35)
K.sfx(B[2] + 0.1, 'paper', 0.4); K.sfx(S[2] + 0.2, 'scratch1', 0.35); K.sfx(S[2] + 3.2, 'scratch2', 0.35); K.sfx(S[2] + 2.6, 'pop', 0.35); K.sfx(S[2] + 2.8, 'pop', 0.3)
K.sfx(S[3] + 0.5, 'scratch1', 0.35); K.sfx(S[3] + 0.8, 'paper', 0.5); K.sfx(S[3] + 1.3, 'scratch2', 0.3); K.sfx(S[3] + 2.4, 'paper', 0.5); K.sfx(S[3] + 3.0, 'scratch1', 0.5); K.sfx(S[3] + 3.0, 'impact1', 0.35)
K.sfx(S[4] + 0.2, 'scratch2', 0.3); K.sfx(S[4] + 1.1, 'scratch1', 0.3); K.sfx(S[4] + 1.2, 'paper', 0.4); K.sfx(S[4] + 1.75, 'pop', 0.4); K.sfx(S[4] + 2.15, 'pop', 0.4)
K.sfx(B[5] + 0.1, 'paper', 0.5); K.sfx(S[5] + 1.6, 'scratch1', 0.35); K.sfx(S[5] + 2.2, 'impact1', 0.45); K.sfx(S[5] + 3.6, 'scratch2', 0.35); K.sfx(S[5] + 4.2, 'ding2', 0.3)

if __name__ == '__main__':
    K.run(scene, sys.argv, name='d04_deja_vu')
