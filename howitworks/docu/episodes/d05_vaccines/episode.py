"""D05 — How does a vaccine teach your body to fight a disease? DOCU-COLLAGE (Vox-inspired). Educational only, not medical advice.
Facts (plain, no studies):
- A vaccine shows the immune system a harmless version of a germ: weakened or inactivated germ, a piece of it, or
  instructions to make a piece. WHO: who.int/news-room/feature-stories/detail/how-do-vaccines-work
- The immune system makes antibodies (proteins that recognise and latch onto that germ) and keeps memory cells, so
  if the real germ shows up later it responds faster and stronger. WHO (above); CDC "Understanding How Vaccines Work".
- Mild side effects like a sore arm are common and are a sign the body is building protection (WHO/CDC).
The "first time vs. after vaccine" response chart is illustrative (shape only, no numbers).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from docukit import *

VO = [f'vo_{i}.wav' for i in range(6)]
S, DUR = timeline(VO)
BACKS = [paper_tex(PAPER, 51), paper_tex(CARD, 52, stains=False), grid_tex(53), paper_tex(PAPER, 54), grid_tex(55), paper_tex(PAPER, 56)]
K = Docu(S, DUR, BACKS, VO, music=os.environ.get('DOCU_MUSIC', 'timeless'))
B = K.B
GERM = (.75, .35, .75); COOL = (.25, .55, .9); GREEN = (.2, .6, .35)

def antibody(c, x, y, s, rot, k, col=COOL):
    """flat Y-shaped antibody that pops in"""
    if k <= 0: return
    sc = s * back(min(1, k)); c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    p = skia.Path(); p.moveTo(0, 60); p.lineTo(0, 0); p.lineTo(-38, -48); p.moveTo(0, 0); p.lineTo(38, -48)
    c.drawPath(p, stroke(col, 20)); c.drawCircle(-42, -54, 12, paint(HI)); c.drawCircle(42, -54, 12, paint(HI)); c.restore()

def poster(c, x, y, w, h, rot, k):
    if k <= 0: return
    c.save(); c.translate(x, y + (1 - eo(min(1, k))) * 90); c.rotate(rot)
    c.drawRect(skia.Rect(-w / 2 + 12, -h / 2 + 18, w / 2 + 12, h / 2 + 18), paint((0, 0, 0), .25, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12)))
    c.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), paint((.93, .86, .7)))
    c.drawRect(skia.Rect(-w / 2 + 18, -h / 2 + 18, w / 2 - 18, h / 2 - 18), stroke(INK, 4, cap=False))
    text(c, 'WANTED', 0, -h / 2 + 130, 120, SERIF, INK)
    c.drawLine(-w / 2 + 50, -h / 2 + 165, w / 2 - 50, -h / 2 + 165, stroke(INK, 3, cap=False))
    c.restore()

def check(c, x, y, k, label, size=60):
    c.drawRect(skia.Rect(x, y - 50, x + 60, y + 10), stroke(INK, 5, cap=False))
    p = skia.Path(); p.moveTo(x + 8, y - 22); p.lineTo(x + 26, y - 2); p.lineTo(x + 70, y - 64)
    drawon(c, p, k, stroke(RED, 10))
    text(c, label, x + 100, y, size, SERIF, INK, align='l')

def scene(c, t, f):
    tq, b = f.tq, f.beat
    k = f.k
    if b == 0:   # hook
        doc_page(c, W * .5, 1230, 760, 860, 3, k(0.0, 0.3), title='Vaccines', seed=5)
        photo(c, 'syringe', W * .5, 1260, 1.0, -8, k(0.2, 0.5), maxd=600, tint=COOL)
        photo(c, 'germ', W * .78, 1560, 1.0, 8, k(S[0] + 2.9, S[0] + 3.2), maxd=240, tint=GERM, tape=False)
        hl_text(c, ['One', 'tiny', 'shot'], W / 2, 495, 100, k(S[0] + 0.6, S[0] + 1.2), hl=(1, 2), seed=1)
        if tq > S[0] + 1.2: hl_text(c, ['teaches', 'your', 'body?'], W / 2, 605, 86, k(S[0] + 1.4, S[0] + 1.9), hl=(0,), seed=3)
    elif b == 1:  # wanted poster
        s0 = S[1]
        hl_text(c, ['Like', 'a', 'wanted', 'poster'], W / 2, 495, 96, k(s0 + 1.0, s0 + 1.6), hl=(2, 3), seed=5)
        poster(c, W * .5, 1150, 640, 760, -2, k(B[1] + 0.1, s0 + 0.6))
        photo(c, 'germ', W * .5, 1150, 1.0, -2, k(s0 + 1.2, s0 + 1.5), maxd=380, tint=GERM, tape=True)
        if tq > s0 + 2.2: hl_text(c, ['a', 'harmless', 'piece', 'or', 'copy'], W / 2, 605, 80, k(s0 + 2.5, s0 + 3.1), hl=(1,), seed=7)
        if tq > s0 + 2.7:
            c.save(); c.translate(W * .5, 1430); c.rotate(-6); s2 = back(min(1, k(s0 + 2.7, s0 + 3.0))); c.scale(s2, s2)
            f2 = font(SANS, 60); w = f2.measureText('HARMLESS')
            c.drawRect(skia.Rect(-w / 2 - 22, -60, w / 2 + 22, 22), stroke(RED, 7, cap=False)); text(c, 'HARMLESS', 0, 0, 60, SANS, RED)
            c.restore()
    elif b == 2:  # antibodies
        s0 = S[2]
        hl_text(c, ['It', 'makes', 'antibodies'], W / 2, 495, 96, k(s0 + 1.5, s0 + 2.0), hl=(2,), seed=9)
        if tq > s0 + 2.0: hl_text(c, ['tags', 'that', 'grab', 'the', 'germ'], W / 2, 605, 80, k(s0 + 2.4, s0 + 2.9), hl=(0, 2), seed=11)
        photo(c, 'germ', W * .55, 1150, 1.0, 4, k(B[2] + 0.2, B[2] + 0.5), maxd=380, tint=GERM)
        for i in range(6):
            a = math.radians(-150 + i * 52); R = 290
            antibody(c, W * .55 + R * math.cos(a), 1150 + R * math.sin(a), 1.2, math.degrees(a) - 90, k(s0 + 1.6 + i * .15, s0 + 1.9 + i * .15))
        callout(c, W * .55 + 270 * math.cos(math.radians(110)), 1150 + 270 * math.sin(math.radians(110)) + 40, W * .3, 1530, 'antibody', k(s0 + 2.5, s0 + 3.0), side='l')
    elif b == 3:  # memory cells
        s0 = S[3]
        hl_text(c, ['It', 'keeps', 'memory', 'cells'], W / 2, 495, 96, k(s0 + 0.9, s0 + 1.5), hl=(2, 3), seed=13)
        if tq > s0 + 1.8: hl_text(c, ['and', 'remembers', 'for', 'years'], W / 2, 605, 80, k(s0 + 2.0, s0 + 2.8), hl=(1, 3), seed=15)
        doc_page(c, W * .5, 1150, 700, 780, -3, k(B[3] + 0.1, B[3] + 0.4), title='Case file: germ', lines=12, seed=8)
        photo(c, 'germ', W * .4, 1180, 1.0, -6, k(s0 + 0.8, s0 + 1.1), maxd=300, tint=GERM)
        if tq > s0 + 1.4:
            c.save(); c.translate(W * .66, 1020); c.rotate(-12); s2 = back(min(1, k(s0 + 1.4, s0 + 1.7))); c.scale(s2, s2)
            f2 = font(SANS, 62); w = f2.measureText('ON FILE')
            c.drawRect(skia.Rect(-w / 2 - 22, -62, w / 2 + 22, 22), stroke(RED, 7, cap=False)); text(c, 'ON FILE', 0, 0, 62, SANS, RED)
            c.restore()
    elif b == 4:  # faster response chart
        s0 = S[4]
        hl_text(c, ['Real', 'germ', 'shows', 'up?'], W / 2, 495, 94, k(s0 + 0.3, s0 + 0.9), hl=(0, 1), seed=17)
        if tq > s0 + 1.5: hl_text(c, ['fought', 'off', 'way', 'faster'], W / 2, 605, 82, k(s0 + 2.2, s0 + 2.8), hl=(2, 3), seed=19)
        ox, oy, gw, gh = W * .16, 1460, W * .72, 600
        ax = skia.Path(); ax.moveTo(ox, oy - gh); ax.lineTo(ox, oy); ax.lineTo(ox + gw, oy)
        drawon(c, ax, k(B[4] + 0.1, s0 + 0.4), stroke(INK, 6))
        if tq > s0 + 0.4:
            text(c, 'days after the germ arrives', ox + gw / 2, oy + 60, 38, SANS_M, GREY)
            c.save(); c.translate(ox - 30, oy - gh / 2); c.rotate(-90); text(c, 'body fighting back', 0, 0, 38, SANS_M, GREY); c.restore()
        slow = skia.Path(); fast = skia.Path()
        for i in range(61):
            u = i / 60; xx = ox + 10 + u * (gw - 20)
            ys = oy - gh * .45 / (1 + math.exp(-(u - .62) * 14)); yf = oy - gh * .9 / (1 + math.exp(-(u - .22) * 18))
            (slow.moveTo if i == 0 else slow.lineTo)(xx, ys); (fast.moveTo if i == 0 else fast.lineTo)(xx, yf)
        drawon(c, slow, k(s0 + 0.4, s0 + 1.2), stroke(GREY, 9))
        if tq > s0 + 1.2: text(c, 'first time', ox + gw - 10, oy - gh * .45 - 34, 40, SANS, GREY, align='r')
        drawon(c, fast, k(s0 + 1.6, s0 + 2.5), stroke(GREEN, 11))
        if tq > s0 + 2.5: text(c, 'after a vaccine', ox + gw * .4, oy - gh * .9 - 26, 42, SANS, GREEN, align='l')
    else:         # sore arm = training
        s0 = S[5]
        hl_text(c, ['A', 'sore', 'arm', 'after?'], W / 2, 495, 94, k(s0 + 0.2, s0 + 0.8), hl=(1, 2), seed=21)
        if tq > s0 + 1.6: hl_text(c, ['just', 'your', 'body', 'training'], W / 2, 605, 82, k(s0 + 2.4, s0 + 3.0), hl=(3,), seed=23)
        photo(c, 'plaster', W * .32, 1000, 1.0, -8, k(B[5] + 0.1, s0 + 0.6), maxd=380, tint=(.95, .6, .45))
        photo(c, 'shield', W * .72, 1080, 1.0, 6, k(s0 + 2.4, s0 + 2.7), maxd=340, tint=COOL)
        if tq > s0 + 2.6:
            c.save(); c.translate(W * .5, 1430); c.rotate(-4); text(c, 'Training!', 0, 0, 110, SERIF, RED); c.restore()
            underline(c, W * .26, W * .74, 1470, k(s0 + 2.7, s0 + 3.1), seed=5)
        if tq > s0 + 2.8: text(c, 'Educational only, not medical advice.', W * .5, 1550, 34, SANS_M, GREY)

K.default_sfx()
K.sfx(0.05, 'paper', 0.6); K.sfx(0.2, 'pop', 0.4); K.sfx(S[0] + 0.6, 'scratch1', 0.35); K.sfx(S[0] + 1.4, 'scratch2', 0.35); K.sfx(S[0] + 2.9, 'pop', 0.35)
K.sfx(B[1] + 0.1, 'paper', 0.5); K.sfx(S[1] + 1.0, 'scratch1', 0.35); K.sfx(S[1] + 1.2, 'pop', 0.35); K.sfx(S[1] + 2.5, 'scratch2', 0.35); K.sfx(S[1] + 2.7, 'impact1', 0.4)
K.sfx(B[2] + 0.1, 'paper', 0.4); K.sfx(S[2] + 1.4, 'scratch1', 0.35)
for i in range(6): K.sfx(S[2] + 1.6 + i * .15, 'pop', 0.28)
K.sfx(S[2] + 2.4, 'scratch2', 0.35)
K.sfx(B[3] + 0.1, 'paper', 0.5); K.sfx(S[3] + 0.9, 'scratch1', 0.35); K.sfx(S[3] + 1.4, 'impact1', 0.4); K.sfx(S[3] + 2.0, 'scratch2', 0.35); K.sfx(S[3] + 2.4, 'scratch1', 0.25)
K.sfx(S[4] + 0.3, 'scratch1', 0.35); K.sfx(S[4] + 0.4, 'scratch2', 0.3); K.sfx(S[4] + 1.6, 'whoosh', 0.35); K.sfx(S[4] + 2.2, 'scratch1', 0.35); K.sfx(S[4] + 2.5, 'ding2', 0.3)
K.sfx(B[5] + 0.1, 'paper', 0.5); K.sfx(S[5] + 0.2, 'scratch1', 0.35); K.sfx(S[5] + 2.4, 'pop', 0.35); K.sfx(S[5] + 2.6, 'scratch2', 0.4); K.sfx(S[5] + 3.0, 'ding1', 0.3)

if __name__ == '__main__':
    K.run(scene, sys.argv, name='d05_vaccines')
