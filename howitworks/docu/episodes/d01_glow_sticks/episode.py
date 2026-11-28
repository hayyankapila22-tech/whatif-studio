"""D01 — How does a glow stick light up with no battery? DOCU-COLLAGE (Vox-inspired) style test.
Same script + voice as P18 (paper format) so the two looks can be compared. Facts/sources: see paper/episodes/p18_glow_sticks.
The freezer chart is illustrative (shape only, no numbers): cold slows the reaction -> dimmer but longer glow.
Run: python3 episode.py stills 1,2,3 | python3 episode.py all
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from docukit import *

VO = [f'vo_{i}.wav' for i in range(6)]
S, DUR = timeline(VO)
BACKS = [paper_tex(PAPER, 1), grid_tex(2), grid_tex(2), paper_tex(PAPER, 3), paper_tex(CARD, 4, stains=False), grid_tex(5)]
K = Docu(S, DUR, BACKS, VO, music=os.environ.get('DOCU_MUSIC', 'timeless'))
B = K.B
GREEN = (.38, .86, .32); PINK = (.95, .35, .62); BLUE = (.25, .55, .95)
CX = W * 0.36   # glow stick diagram x

def stick_outline(c, cx, top, bot, wd, k, fill=0.0, fillcol=GREEN, glow=0.0):
    """flat schematic glow stick (vertical): draws its outline on, optional liquid fill rising from the bottom"""
    r = skia.RRect.MakeRectXY(skia.Rect(cx - wd / 2, top, cx + wd / 2, bot), wd / 2, wd / 2)
    if glow > 0: c.drawRRect(r, paint(fillcol, .45 * glow, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 60)))
    if k >= 1: c.drawRRect(r, paint((.97, .96, .92)))
    if fill > 0:
        c.save(); c.clipRRect(r, doAntiAlias=True)
        y = lerp(bot, top, fill)
        c.drawRect(skia.Rect(cx - wd, y, cx + wd, bot), paint(fillcol, .85))
        c.restore()
    p = skia.Path(); p.addRRect(r); drawon(c, p, k, stroke(INK, 7))

def vial(c, cx, top, bot, wd, k, crack=0.0):
    r = skia.RRect.MakeRectXY(skia.Rect(cx - wd / 2, top, cx + wd / 2, bot), wd / 2, wd / 2)
    if k >= 1: c.drawRRect(r, paint((.82, .9, .95), .9))
    p = skia.Path(); p.addRRect(r); drawon(c, p, k, stroke(GREY, 5))
    if crack > 0:   # red zigzag crack across the vial
        q = skia.Path(); y = (top + bot) / 2; q.moveTo(cx - wd / 2 - 20, y)
        for i in range(1, 7): q.lineTo(cx - wd / 2 - 20 + i * (wd + 40) / 6, y + (22 if i % 2 else -22))
        drawon(c, q, crack, stroke(RED, 8))

def scene(c, t, f):
    tq, b = f.tq, f.beat
    k = f.k
    if b == 0:   # hook: document + photo + highlighted question
        doc_page(c, W * .5, 1250, 760, 820, -3, k(0.0, 0.3), title='The glow stick', seed=1)
        photo(c, 'glow_rings', W * .5, 1250, 1.0, 4, k(0.25, 0.55), maxd=560, tint=GREEN)
        photo(c, 'battery', W * .76, 1540, 1.0, -8, k(S[0] + 1.6, S[0] + 1.85), maxd=320, tape=False, seed=1)
        if tq > S[0] + 1.9:
            p = skia.Path(); p.moveTo(W * .62, 1450); p.lineTo(W * .9, 1630); drawon(c, p, k(S[0] + 1.9, S[0] + 2.15), stroke(RED, 14))
        hl_text(c, ['How', 'does', 'a', 'glow', 'stick'], W / 2, 495, 86, k(0.4, 0.8), hl=(3, 4), seed=1) if tq >= 0.05 else None
        if tq > S[0] + 1.3: hl_text(c, ['light', 'up', 'with', 'no', 'battery?'], W / 2, 605, 86, k(S[0] + 1.6, S[0] + 2.0), hl=(3, 4), seed=3)
    elif b == 1:  # schematic: tube, liquid A, glass vial, liquid B
        s0 = S[1]
        headline(c, 'Two liquids, kept apart', W / 2, 505, 80, k(s0 + 0.0, s0 + 0.5))
        stick_outline(c, CX, 680, 1540, 190, k(B[1] + 0.1, B[1] + 0.8), fill=0.92 * eo(k(s0 + 3.0, s0 + 3.6)), fillcol=(.85, .93, .75))
        vial(c, CX, 790, 1430, 80, k(s0 + 1.0, s0 + 1.6))
        callout(c, CX + 95, 720, W * .66, 720, 'plastic tube', k(s0 + 0.6, s0 + 1.1))
        callout(c, CX + 20, 1000, W * .66, 960, 'glass vial', k(s0 + 1.4, s0 + 1.9))
        callout(c, CX - 15, 1200, W * .66, 1200, 'liquid #1', k(s0 + 1.8, s0 + 2.3))
        callout(c, CX + 70, 1470, W * .66, 1440, 'liquid #2', k(s0 + 3.0, s0 + 3.5))
    elif b == 2:  # bend -> snap -> mix
        s0 = S[2]
        hl_text(c, ['Bend', 'it', 'and', 'the', 'glass', 'snaps'], W / 2, 495, 80, k(s0 + 0.8, s0 + 1.2), hl=(5,), seed=5)
        if tq > s0 + 2.5: hl_text(c, ['the', 'two', 'liquids', 'mix'], W / 2, 605, 80, k(s0 + 3.0, s0 + 3.4), hl=(3,), seed=7)
        mix = eo(k(s0 + 3.0, s0 + 4.0))
        bend = 6 * math.sin(min(1, k(s0 + 0.2, s0 + 0.9)) * math.pi)
        c.save(); c.rotate(bend * 0.4); c.translate(0, 0)
        stick_outline(c, CX, 680, 1540, 190, 1, fill=0.92, fillcol=tuple(lerp(a, bb, mix) for a, bb in zip((.85, .93, .75), GREEN)), glow=mix)
        if mix < 0.35: vial(c, CX, 790, 1430, 80, 1, crack=k(s0 + 0.9, s0 + 1.1))
        c.restore()
        if s0 + 0.9 < tq < s0 + 2.8:
            f2 = font(SANS, 110); c.save(); c.translate(W * .74, 1050); c.rotate(-8)
            c.drawString('SNAP', -130, 0, f2, paint(RED)); c.restore()
            underline(c, W * .6, W * .9, 1090, k(s0 + 1.0, s0 + 1.3), seed=2)
        r = random.Random(4)
        for i in range(6):   # glass shards flying out
            kk = k(s0 + 0.9, s0 + 1.6)
            if 0 < kk < 1:
                a = r.uniform(-1, 1); d = 40 + 260 * kk
                c.drawRect(skia.Rect.MakeXYWH(CX + math.cos(a) * d, 1110 + math.sin(a * 2) * d * .5, 16, 10), paint((.7, .82, .9)))
    elif b == 3:  # light, not heat: bar chart
        s0 = S[3]
        hl_text(c, ['Light,', 'not', 'heat'], W / 2, 505, 96, k(s0 + 1.0, s0 + 1.5), hl=(0,), seed=9)
        base = 1450; x0 = W * .2
        c.drawLine(x0 - 30, base, W * .82, base, stroke(INK, 6))
        text(c, 'Where the energy goes', W / 2, 680, 46, SANS_M, GREY)
        hL = 620 * eo(k(s0 + 0.6, s0 + 1.4)); hH = 40 * eo(k(s0 + 2.0, s0 + 2.4))
        c.drawRect(skia.Rect(W * .24, base - hL, W * .42, base), paint(GREEN))
        c.drawRect(skia.Rect(W * .55, base - hH, W * .73, base), paint(RED))
        if hL > 10: text(c, 'LIGHT', W * .33, base + 70, 50, SANS)
        if hH > 5: text(c, 'HEAT', W * .64, base + 70, 50, SANS); text(c, 'almost none', W * .64, base - hH - 30, 40, SANS_M, GREY)
        photo(c, 'ice_cube', W * .76, 860, 1.0, 8, k(s0 + 3.3, s0 + 3.6), maxd=260, tint=(.6, .8, 1.0), seed=2)
        callout(c, W * .72, 960, W * .58, 1180, 'stays cool', k(s0 + 3.5, s0 + 4.0))
    elif b == 4:  # dye picks the colour: swatch cards
        s0 = S[4]
        headline(c, 'A dye picks the colour', W / 2, 505, 84, k(s0 + 0.4, s0 + 0.9))
        for i, (col, nm) in enumerate(((GREEN, 'GREEN'), (PINK, 'PINK'), (BLUE, 'BLUE'))):
            kk = k(s0 + 2.0 + i * .55, s0 + 2.35 + i * .55)
            if kk <= 0: continue
            x = W * (.22 + i * .28); y = 1050 + (1 - eo(kk)) * 120
            c.save(); c.translate(x, y); c.rotate(-5 + i * 5)
            c.drawRect(skia.Rect(-120 + 10, -200 + 14, 120 + 10, 200 + 14), paint((0, 0, 0), .25, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
            c.drawRect(skia.Rect(-120, -200, 120, 200), paint((.97, .96, .92)))
            c.drawRect(skia.Rect(-100, -180, 100, 90), paint(col))
            text(c, nm, 0, 160, 46, SANS); c.restore()
        photo(c, 'crayons', W * .5, 1500, 1.0, -6, k(s0 + 0.8, s0 + 1.1), maxd=480, tint=(.9, .45, .2), seed=1)
    else:         # freezer: line chart
        s0 = S[5]
        hl_text(c, ['Tip:', 'try', 'the', 'freezer'], W / 2, 495, 86, k(s0 + 0.3, s0 + 0.7), hl=(3,), seed=11)
        if tq > s0 + 2.6: hl_text(c, ['dimmer,', 'but', 'lasts', 'longer'], W / 2, 605, 72, k(s0 + 3.0, s0 + 3.4), hl=(2, 3), seed=13)
        ox, oy, gw, gh = W * .16, 1420, W * .7, 560
        ax = skia.Path(); ax.moveTo(ox, oy - gh); ax.lineTo(ox, oy); ax.lineTo(ox + gw, oy)
        drawon(c, ax, k(B[5] + 0.1, s0 + 0.6), stroke(INK, 6))
        if tq > s0 + 0.5:
            text(c, 'time', ox + gw - 40, oy + 60, 40, SANS_M, GREY)
            c.save(); c.translate(ox - 30, oy - gh / 2); c.rotate(-90); text(c, 'brightness', 0, 0, 40, SANS_M, GREY); c.restore()
        warm = skia.Path(); cold = skia.Path()
        for i in range(61):
            u = i / 60; xx = ox + u * gw
            yw = oy - gh * .92 * math.exp(-u * 4.5); yc = oy - gh * .5 * math.exp(-u * 1.1)
            (warm.moveTo if i == 0 else warm.lineTo)(xx, yw); (cold.moveTo if i == 0 else cold.lineTo)(xx, yc)
        drawon(c, warm, k(s0 + 1.0, s0 + 1.8), stroke(RED, 10))
        drawon(c, cold, k(s0 + 2.2, s0 + 3.4), stroke(BLUE, 10))
        if tq > s0 + 1.8: text(c, 'room temp', ox + gw * .2, oy - gh * .92 + 30, 40, SANS, RED, align='l')
        if tq > s0 + 3.4: text(c, 'freezer', ox + gw * .72, oy - gh * .5 * math.exp(-1.1 * .72) - 30, 40, SANS, BLUE, align='l')
        photo(c, 'freezer', W * .8, 820, 1.0, 6, k(s0 + 2.0, s0 + 2.3), maxd=300, tint=(.6, .8, 1.0), seed=3)

# ---------- sound: calm bed + paper/marker foley ----------
K.default_sfx()
K.sfx(0.05, 'paper', 0.6); K.sfx(0.3, 'pop', 0.4); K.sfx(0.45, 'scratch1', 0.35); K.sfx(S[0] + 1.6, 'scratch2', 0.35); K.sfx(S[0] + 1.6, 'pop', 0.4); K.sfx(S[0] + 1.9, 'scratch1', 0.5)
K.sfx(B[1] + 0.1, 'scratch2', 0.3); K.sfx(S[1] + 0.6, 'pop', 0.35); K.sfx(S[1] + 1.4, 'pop', 0.35); K.sfx(S[1] + 1.8, 'pop', 0.35); K.sfx(S[1] + 3.0, 'bubble', 0.35); K.sfx(S[1] + 3.0, 'pop', 0.35)
K.sfx(S[2] + 0.8, 'scratch1', 0.35); K.sfx(S[2] + 0.9, 'snip', 0.9); K.sfx(S[2] + 0.92, 'impact1', 0.6); K.sfx(S[2] + 3.0, 'sparkle2', 0.5); K.sfx(S[2] + 3.0, 'scratch2', 0.3)
K.sfx(S[3] + 0.6, 'whoosh', 0.4); K.sfx(S[3] + 1.0, 'scratch1', 0.35); K.sfx(S[3] + 2.0, 'pop', 0.4); K.sfx(S[3] + 3.3, 'paper', 0.5); K.sfx(S[3] + 3.5, 'pop', 0.35)
K.sfx(S[4] + 0.4, 'pop', 0.35); K.sfx(S[4] + 0.8, 'paper', 0.5)
for i in range(3): K.sfx(S[4] + 2.0 + i * .55, 'paper', 0.6)
K.sfx(S[5] + 0.3, 'scratch1', 0.35); K.sfx(S[5] + 1.0, 'scratch2', 0.4); K.sfx(S[5] + 2.0, 'paper', 0.5); K.sfx(S[5] + 2.2, 'scratch2', 0.4); K.sfx(S[5] + 3.0, 'scratch1', 0.35); K.sfx(S[5] + 3.4, 'ding2', 0.4)

if __name__ == '__main__':
    K.run(scene, sys.argv, name='d01_glow_sticks')
