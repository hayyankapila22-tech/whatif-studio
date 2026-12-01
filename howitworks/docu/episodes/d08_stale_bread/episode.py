"""D08 — Why does bread go stale (even in a sealed bag)? DOCU-COLLAGE format, ElevenLabs voice "Mark" (one take, eleven_v4).
Facts (plain, no studies):
- Staling is mostly not drying out: a loaf goes stale even when sealed so no water escapes. Baking makes the starch
  granules soak up water and swell/melt into a soft gel; as the bread cools and sits, the starch molecules slowly line
  back up into firm, crystal-like bundles ("retrogradation"), which tie up the water -> firm, dry-feeling crumb.
  Science Focus "Why does bread go stale?" sciencefocus.com/science/why-does-bread-go-stale ;
  Indiana Public Media A Moment of Science "bread stale" ; IUFoST "The Complexities of Bread Staling" (PDF).
- Fridge temperatures speed staling up (bread stales several times faster in the fridge than on the counter);
  freezing stops it. America's Test Kitchen "Don't refrigerate baked goods" ; Chowhound "Why the fridge should be your
  last choice for storing bread".
- Heating (oven / toasting) melts the starch crystals again so stale bread softens (temporarily); freeze bread and
  toast slices straight from frozen. Tasting Table / The Takeout "How to revive stale bread".
Diagrams and the chart are illustrative (shape only, no numbers).
Timing: every beat comes from the voice's word timestamps (words.json from faster-whisper, see split_vo.py).
"""
import sys, os, math, random, json
EP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(EP, '..', '..'))
from docukit import *

VO = [f'vo_{i}.wav' for i in range(8)]
S, DUR = timeline(VO)
BACKS = [paper_tex(PAPER, 81), grid_tex(82), paper_tex(PAPER, 83), grid_tex(84), paper_tex(CARD, 85, stains=False), grid_tex(86), paper_tex(PAPER, 87), paper_tex(PAPER, 88)]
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
CRUST = (.62, .38, .16); CRUMB = (.98, .9, .7); STALE = (.86, .8, .66); WATER = (.3, .6, .95)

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


def slice_path(w, h):
    """classic sandwich-bread slice outline centred on 0,0 (two rounded top lobes)"""
    p = skia.Path(); top = -h / 2; sh = h * .36
    p.moveTo(-w / 2 + w * .08, h / 2)
    p.lineTo(-w / 2 + w * .04, top + sh)
    p.cubicTo(-w / 2 - w * .12, top + sh * .2, -w / 2 + w * .12, top - h * .04, -w * .02, top + h * .04)
    p.cubicTo(w * .1, top - h * .06, w / 2 + w * .14, top + sh * .1, w / 2 - w * .04, top + sh)
    p.lineTo(w / 2 - w * .08, h / 2); p.close()
    return p

def bread(c, x, y, w, h, k, rot=0, stale=0.0, toast=0.0, seed=0, drops=0.0):
    """flat drawn bread slice; stale 0..1 greys/firms the crumb, toast 0..1 browns it; drops = water dots inside"""
    if k <= 0: return
    kk = eo(min(1, k)); c.save(); c.translate(x, y + (1 - kk) * 70); c.rotate(rot)
    p = slice_path(w, h)
    sh = skia.Path(p); sh.offset(12, 16); c.drawPath(sh, paint((0, 0, 0), .25, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
    crumb = tuple(lerp(a, b, stale) for a, b in zip(CRUMB, STALE)); crumb = tuple(lerp(a, b, toast) for a, b in zip(crumb, (.85, .6, .3)))
    c.drawPath(p, paint(CRUST))
    inner = skia.Path(); m = skia.Matrix(); m.setScale(.86, .86); p.transform(m, inner); inner.offset(0, h * .03)
    c.drawPath(inner, paint(crumb))
    r = random.Random(seed)   # crumb holes
    c.save(); c.clipPath(inner)
    for i in range(26):
        hx, hy = r.uniform(-w * .4, w * .4), r.uniform(-h * .35, h * .45)
        c.drawOval(skia.Rect(hx - 9, hy - 6, hx + 9, hy + 6), paint((.75, .6, .4), .35 + .25 * stale))
    if drops > 0:
        for i in range(9):
            hx, hy = r.uniform(-w * .32, w * .32), r.uniform(-h * .25, h * .38)
            c.drawCircle(hx, hy, 13 * min(1, drops), paint(WATER, .9))
    c.restore()
    c.drawPath(p, stroke(INK, 6)); c.restore()

def strands(c, x0, y0, x1, y1, order, tq, col=(.85, .65, .3), n=7, wob=1.0):
    """starch strands in a box: order 0 = loose wavy tangle (gel), 1 = tight straight parallel rows (crystal)"""
    r = random.Random(11)
    for i in range(n):
        base = lerp(r.uniform(y0 + 40, y1 - 40), y0 + 50 + (y1 - y0 - 100) * i / (n - 1), order)
        ang = r.uniform(-.5, .5) * (1 - order); amp = 26 * (1 - order); ph = r.uniform(0, 6)
        p = skia.Path()
        for j in range(31):
            u = j / 30; xx = lerp(x0 + 40, x1 - 40, u)
            yy = base + (u - .5) * (x1 - x0) * ang * .5 + amp * math.sin(u * 9 + ph + tq * 2 * wob * (1 - order))
            (p.moveTo if j == 0 else p.lineTo)(xx, yy)
        c.drawPath(p, stroke(col, 14))

def box(c, x0, y0, x1, y1, k, label=None, fill=(.97, .96, .93)):
    if k <= 0: return False
    kk = eo(min(1, k)); c.save(); c.translate(0, (1 - kk) * 60)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 + 10, y0 + 14, x1 + 10, y1 + 14), 26, 26), paint((0, 0, 0), .22, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 26, 26), paint(fill))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 26, 26), stroke(INK, 6))
    if label: text(c, label, x0 + 24, y0 - 22, 42, SANS, INK, align='l')
    c.restore(); return kk >= 1

def arrow(c, x0, y0, x1, y1, k, col=INK, w=10):
    if k <= 0: return
    p = skia.Path(); p.moveTo(x0, y0); p.lineTo(x1, y1); drawon(c, p, k, stroke(col, w))
    if k >= 1:
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
        a = skia.Path(); a.moveTo(x1 - ux * 30 + nx * 20, y1 - uy * 30 + ny * 20); a.lineTo(x1, y1); a.lineTo(x1 - ux * 30 - nx * 20, y1 - uy * 30 - ny * 20)
        c.drawPath(a, stroke(col, w))

def bag(c, x, y, w, h, k):
    """clear plastic bread bag outline with a twist tie"""
    if k <= 0: return
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), 60, 60))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), 60, 60), paint((1, 1, 1), .22 * min(1, k)))
    drawon(c, p, k, stroke(COOL, 7, .8))
    if k >= 1:
        q = skia.Path(); q.moveTo(x + w / 2 - 10, y - 30); q.lineTo(x + w / 2 + 70, y - 70); q.moveTo(x + w / 2 - 10, y + 30); q.lineTo(x + w / 2 + 70, y + 70)
        c.drawPath(q, stroke(COOL, 7, .8)); c.drawRect(skia.Rect(x + w / 2 + 6, y - 40, x + w / 2 + 26, y + 40), paint(RED))

def scene(c, t, f):
    tq, b = f.tq, f.beat
    k = f.k
    if b == 0:   # hook
        doc_page(c, W * .5, 1200, 780, 820, -3, k(0.0, 0.3), title='The bread bin', seed=8)
        photo(c, 'bread_loaf', W * .46, 1250, 1.0, -4, k(0.15, 0.45), maxd=440, tint=(.85, .6, .3), tape=True)
        bag(c, W * .46, 1250, 600, 500, k(wt(0, 8) - .1, wt(0, 9) + .2))
        if tq > wt(0, 8): callout(c, W * .46 + 250, 1020, 700, 830, 'sealed bag', k(wt(0, 8), wt(0, 8) + .4), side='r', col=COOL)
        hl_text(c, ['Why', 'does', 'bread'], W / 2, 495, 104, 0, seed=1)
        if tq > wt(0, 3) - .1: hl_text(c, ['go', 'stale?'], W / 2, 615, 110, k(wt(0, 4), wt(0, 4) + .4), hl=(1,), seed=3)
    elif b == 1:  # not dried out
        pos = hl_text(c, ['Stale', "isn't", 'dried', 'out'], W / 2, 495, 104, k(wt(1, 3), wt(1, 4) + .3), hl=(0,), seed=5)
        if tq > wt(1, 7):
            x0 = pos[2][0] - 10; x1 = pos[3][0] + pos[3][1] + 10
            p = skia.Path(); p.moveTo(x0, 470); p.lineTo(x1, 462); drawon(c, p, k(wt(1, 7), wt(1, 8) + .3), stroke(RED, 12))
        bread(c, W * .5, 1070, 440, 470, k(B[1] + .1, B[1] + .4), rot=-4, stale=.7, seed=2, drops=k(wt(1, 5), wt(1, 6) + .4))
        callout(c, W * .5 + 110, 1120, W * .74, 1420, 'water still inside', k(wt(1, 6), wt(1, 7) + .3), side='l', col=WATER)
        if tq > wt(1, 8): stamp(c, 'MYTH', W * .25, 1420, -8, k(wt(1, 8) + .1, wt(1, 8) + .4), size=90)
    elif b == 2:  # baking melts starch into gel
        hl_text(c, ['Baking', 'melts', 'the', 'starch'], W / 2, 495, 100, k(wt(2, 1), wt(2, 3) + .3), hl=(1, 3), seed=9)
        if tq > wt(2, 6) - .1: hl_text(c, ['into', 'a', 'soft', 'gel'], W / 2, 605, 96, k(wt(2, 9), wt(2, 10) + .3), hl=(2, 3), seed=11)
        # left: flour starch grains
        if box(c, 90, 820, 440, 1180, k(B[2] + .1, B[2] + .4), 'starch'):
            r = random.Random(5); melt = k(wt(2, 7), wt(2, 10) + .3)
            for i in range(14):
                gx, gy = r.uniform(140, 390), r.uniform(870, 1130); rr = r.uniform(22, 34)
                c.drawCircle(gx, gy, rr, paint((.96, .92, .8))); c.drawCircle(gx, gy, rr, stroke((.7, .55, .3), 5))
        for i in range(3): heat(c, W * .5 - 50 + i * 50, 1060, W * .5 - 50 + i * 50, 930, k(wt(2, 0) + i * .08, wt(2, 1) + i * .08), w=8, amp=8, ph=i)
        if tq > wt(2, 1): text(c, 'bake', W * .5, 1170, 40, SANS, HOT)
        arrow(c, W * .5 - 70, 1110, W * .5 + 70, 1110, k(wt(2, 1), wt(2, 3)), col=HOT)
        if box(c, 640, 820, 990, 1180, k(wt(2, 6), wt(2, 7)), 'gel'):
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(640, 820, 990, 1180), 26, 26))
            strands(c, 640, 820, 990, 1180, 0, tq)
            kw = k(wt(2, 11), wt(2, 13) + .3); r = random.Random(9)
            for i in range(16):
                c.drawCircle(r.uniform(670, 960), r.uniform(850, 1150), 13 * kw, paint(WATER, .9))
            c.restore()
        if tq > wt(2, 11): callout(c, 900, 1130, 975, 1255, 'full of water', k(wt(2, 11), wt(2, 11) + .4), side='l', col=WATER)
        bread(c, W * .5, 1400, 230, 240, k(wt(2, 8), wt(2, 9)), rot=3, seed=4)
        if tq > wt(2, 9): text(c, 'soft!', W * .5 + 160, 1430, 54, SERIF, RED, align='l')
    elif b == 3:  # cools -> crystals
        hl_text(c, ['As', 'it', 'cools...'], W / 2, 495, 104, k(wt(3, 4), wt(3, 4) + .4), hl=(2,), seed=13)
        if tq > wt(3, 5) - .1: hl_text(c, ['starch', 'packs', 'into', 'crystals'], W / 2, 605, 92, k(wt(3, 13), wt(3, 13) + .4), hl=(1, 3), seed=15)
        x0, y0, x1, y1 = 140, 780, 940, 1300
        if box(c, x0, y0, x1, y1, k(B[3] + .1, B[3] + .4)):
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 26, 26))
            od = eio(k(wt(3, 6), wt(3, 13) + .2))
            strands(c, x0, y0, x1, y1, od, tq, col=tuple(lerp(a, bb, od) for a, bb in zip((.85, .65, .3), (.55, .4, .2))), n=8)
            c.restore()
            if tq > wt(3, 11): callout(c, x1 - 120, y1 - 50, 920, 1380, 'hard little crystals', k(wt(3, 11), wt(3, 13) + .2), side='l')
        photo(c, 'thermometer', W * .17, 1370, 1.0, -8, k(wt(3, 3), wt(3, 4)), maxd=210, tint=COOL, tape=False)
        if tq > wt(3, 4): arrow(c, W * .28, 1300, W * .28, 1420, k(wt(3, 4), wt(3, 5) + .2), col=COOL); text(c, 'cooling', W * .31, 1380, 40, SANS, COOL, align='l')
    elif b == 4:  # lock water away -> firm and dry
        hl_text(c, ['They', 'lock', 'the', 'water', 'away'], W / 2, 495, 96, k(wt(4, 5), wt(4, 7) + .2), hl=(1, 3), seed=17)
        if tq > wt(4, 8) - .1: hl_text(c, ['firm', 'and', 'dry'], W / 2, 605, 100, k(wt(4, 12), wt(4, 14) + .3), hl=(0, 2), seed=19)
        x0, y0, x1, y1 = 120, 760, 600, 1200
        if box(c, x0, y0, x1, y1, k(B[4] + .1, B[4] + .4), fill=(.95, .94, .9)):
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 26, 26))
            strands(c, x0, y0, x1, y1, 1, tq, col=(.55, .4, .2), n=6)
            kg = eio(k(wt(4, 1), wt(4, 5) + .2)); r = random.Random(3)
            for i in range(10):   # drops pulled from outside into slots between the strands
                fx, fy = r.uniform(x0 + 30, x1 - 30), r.uniform(y0 + 30, y1 - 30) + 260
                row = i % 5; col_ = i // 5
                tx, ty = x0 + 120 + col_ * 240 + (row % 2) * 60, y0 + 50 + (y1 - y0 - 100) * (row + .5) / 5
                c.drawCircle(lerp(fx, tx, kg), lerp(fy, ty, kg), 15, paint(WATER, .95))
            c.restore()
        photo(c, 'padlock', 780, 960, 1.0, 8, k(wt(4, 5), wt(4, 5) + .3), maxd=250, tint=(.6, .6, .65), tape=False)
        bread(c, W * .5, 1360, 270, 270, k(wt(4, 9), wt(4, 10) + .2), rot=-3, stale=k(wt(4, 11), wt(4, 13)), seed=6)
        if tq > wt(4, 12): stamp(c, 'FIRM', W * .2, 1400, -8, k(wt(4, 12), wt(4, 12) + .3), size=70)
        if tq > wt(4, 14): stamp(c, 'DRY', W * .8, 1400, 7, k(wt(4, 14), wt(4, 14) + .3), size=70)
    elif b == 5:  # fridge makes it worse
        hl_text(c, ['The', 'fridge', 'makes', 'it', 'WORSE'], W / 2, 495, 96, k(wt(5, 5), wt(5, 5) + .3), hl=(1, 4), seed=21)
        if tq > wt(5, 6) - .1: hl_text(c, ['Cold', 'speeds', 'it', 'up'], W / 2, 605, 96, k(wt(5, 7), wt(5, 7) + .4), hl=(0, 1), seed=23)
        ax0, ay0, ax1, ay1 = 170, 730, 900, 1200
        ka = k(B[5] + .1, B[5] + .4)
        if ka > 0:
            p = skia.Path(); p.moveTo(ax0, ay0); p.lineTo(ax0, ay1); p.lineTo(ax1, ay1); drawon(c, p, ka, stroke(INK, 7))
            if ka >= 1:
                c.save(); c.translate(ax0 - 30, (ay0 + ay1) / 2); c.rotate(-90); text(c, 'staleness', 0, 0, 40, SANS, GREY); c.restore()
                text(c, 'time', ax1 - 50, ay1 + 56, 40, SANS, GREY)
            room = skia.Path(); fr = skia.Path()
            for j in range(41):
                u = j / 40; xx = lerp(ax0 + 10, ax1 - 30, u)
                (room.moveTo if j == 0 else room.lineTo)(xx, ay1 - 10 - (ay1 - ay0 - 120) * .55 * (1 - math.exp(-u * 1.6)) / (1 - math.exp(-1.6)))
                (fr.moveTo if j == 0 else fr.lineTo)(xx, ay1 - 10 - (ay1 - ay0 - 120) * (1 - math.exp(-u * 5)) / (1 - math.exp(-5)))
            kr = k(wt(5, 0), wt(5, 3)); drawon(c, room, kr, stroke(GREY, 12))
            if kr >= 1: text(c, 'counter', ax1 - 30, ay1 - 110, 42, SANS, GREY, align='r')
            kf = k(wt(5, 2), wt(5, 5) + .3); drawon(c, fr, kf, stroke(COOL, 14))
            if kf >= 1: text(c, 'fridge', ax0 + 260, ay0 + 60, 46, SANS, COOL, align='l')
        photo(c, 'snowflake', 830, 820, 1.0, 10, k(wt(5, 6), wt(5, 6) + .3), maxd=160, tint=COOL, tape=False)
        c.save(); c.translate(W * .22, 1385); c.scale(.5, .5); fridge(c, 0, 0, 290, 460, k(wt(5, 2) - .1, wt(5, 2) + .2), rot=-3); c.restore()
        bread(c, W * .42, 1410, 150, 150, k(wt(5, 2), wt(5, 2) + .3), rot=6, stale=k(wt(5, 6), wt(5, 9)), seed=7)
        if tq > wt(5, 9): stamp(c, 'FASTER', W * .73, 1430, -5, k(wt(5, 9), wt(5, 9) + .3), size=76)
    elif b == 6:  # heat melts crystals -> toasting
        hl_text(c, ['Heat', 'melts', 'the', 'crystals'], W / 2, 495, 98, k(wt(6, 1), wt(6, 3) + .3), hl=(0, 1), seed=25)
        if tq > wt(6, 5) - .1: hl_text(c, ['Toast', 'brings', 'it', 'back'], W / 2, 605, 96, k(wt(6, 8), wt(6, 9) + .3), hl=(0, 3), seed=27)
        x0, y0, x1, y1 = 100, 790, 560, 1200
        if box(c, x0, y0, x1, y1, k(B[6] + .1, B[6] + .4)):
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 26, 26))
            od = 1 - eio(k(wt(6, 0), wt(6, 3) + .4))
            strands(c, x0, y0, x1, y1, od, tq, col=tuple(lerp(a, bb, od) for a, bb in zip((.85, .65, .3), (.55, .4, .2))), n=6)
            c.restore()
            for i in range(3):
                heat(c, x0 + 90 + i * 140, y1 + 150, x0 + 100 + i * 140, y1 + 30, k(wt(6, 0) + i * .1, wt(6, 2) + i * .1), w=9, amp=10, ph=i)
        photo(c, 'toaster', 800, 1030, 1.0, 5, k(wt(6, 7), wt(6, 8)), maxd=340, tape=False)
        bread(c, 800, 1350, 210, 220, k(wt(6, 9), wt(6, 10)), rot=-5, toast=.5, seed=8)
        if tq > wt(6, 13): text(c, 'soft again!', 800, 1530, 58, SERIF, RED)
    else:         # payoff: skip the fridge, freeze + toast from frozen
        hl_text(c, ['Skip', 'the', 'fridge'], W / 2, 495, 104, k(wt(7, 1), wt(7, 3) + .3), hl=(0,), seed=29)
        if tq > wt(7, 4) - .1: hl_text(c, ['Freeze', 'it,', 'then', 'toast'], W / 2, 605, 96, k(wt(7, 4), wt(7, 9) + .3), hl=(0, 3), seed=31)
        fridge(c, 190, 1000, 190, 320, k(B[7] + .1, B[7] + .4), rot=-3)
        if tq > wt(7, 2): xmark(c, 190, 1000, 120, k(wt(7, 2), wt(7, 3) + .3))
        kz = k(wt(7, 4), wt(7, 5))
        if kz > 0:   # freezer card: bread slice with frost
            bread(c, 540, 1010, 230, 240, kz, rot=4, seed=9)
            photo(c, 'snowflake', 630, 900, 1.0, 0, kz, maxd=130, tint=COOL, tape=False)
            if kz >= 1: text(c, 'freezer', 540, 1200, 46, SANS, COOL)
        arrow(c, 670, 1010, 760, 1010, k(wt(7, 8), wt(7, 9)), col=INK)
        photo(c, 'toaster', 870, 1010, 1.0, 5, k(wt(7, 9), wt(7, 9) + .3), maxd=210, tape=False)
        kw = k(wt(7, 13), wt(7, 13) + .3)
        if kw > 0: stamp(c, 'FREEZE, THEN TOAST!', W * .5, 1420, -4, kw, size=70)

K.default_sfx()
K.sfx(0.0, 'impact2', 0.45)                                                    # soft boom at the opening
K.sfx(0.15, 'paper', 0.5); K.sfx(wt(0, 4), 'scratch1', 0.3); K.sfx(wt(0, 8), 'swoosh3', 0.25); K.sfx(wt(0, 9), 'pop', 0.3)
K.sfx(wt(1, 3), 'scratch2', 0.3); K.sfx(wt(1, 5), 'bubble', 0.25); K.sfx(wt(1, 7), 'scratch1', 0.45); K.sfx(wt(1, 8) + .1, 'impact1', 0.3)
K.sfx(wt(2, 1), 'whoosh', 0.25); K.sfx(wt(2, 6), 'paper', 0.4); K.sfx(wt(2, 11), 'bubble', 0.3); K.sfx(wt(2, 8), 'pop', 0.3)
K.sfx(wt(3, 3), 'pop', 0.3); K.sfx(wt(3, 6), 'scratch2', 0.3); K.sfx(wt(3, 13), 'ding1', 0.45)                  # chime on the crystals reveal
K.sfx(wt(4, 1), 'swoosh3', 0.3); K.sfx(wt(4, 5), 'pop', 0.35); K.sfx(wt(4, 12), 'impact1', 0.3); K.sfx(wt(4, 14), 'impact1', 0.3)
K.sfx(wt(5, 0), 'scratch1', 0.3); K.sfx(wt(5, 2), 'paper', 0.4); K.sfx(wt(5, 6), 'pop', 0.3); K.sfx(wt(5, 9), 'impact1', 0.35)
K.sfx(wt(6, 0), 'whoosh', 0.25); K.sfx(wt(6, 7), 'pop', 0.35); K.sfx(wt(6, 9), 'pop', 0.3); K.sfx(wt(6, 13), 'scratch2', 0.3)
K.sfx(wt(7, 2), 'scratch1', 0.45); K.sfx(wt(7, 4), 'pop', 0.3); K.sfx(wt(7, 8), 'swoosh1', 0.3); K.sfx(wt(7, 9), 'pop', 0.3)
K.sfx(wt(7, 13) - 1.2, 'riser', 0.35); K.sfx(wt(7, 13), 'impact2', 0.55)            # rise into a boom on the payoff

if __name__ == '__main__':
    K.run(scene, sys.argv, name='d08_stale_bread')
