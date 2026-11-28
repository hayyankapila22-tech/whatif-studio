"""P18 — How does a glow stick light up with no battery? (PAPER-CUTOUT format)
Facts (plain words, no studies): a glow stick is a plastic tube holding one liquid, with a thin glass vial of a second
liquid floating inside. Bending the stick snaps the glass vial so the two liquids mix. The chemical reaction gives off
light instead of heat (chemiluminescence, "cold light"), so the stick stays cool. A fluorescent dye in the liquid sets
the colour. Cold slows the reaction: in the freezer a glow stick glows dimmer but lasts much longer (heat = brighter,
shorter).
Sources: HowStuffWorks "How light sticks work"; Compound Interest "The chemistry of glow stick colours" (2014);
Mental Floss "How do glowsticks glow?"; RSC Education in Chemistry "The glow stick reaction"; Wikipedia "Glow stick".
Run:  /home/claude/cbx/bin/python3 ../../tts_voice.py  ->  python3 episode.py stills  ->  python3 episode.py all
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from paperkit import *

VO = [f'vo_{i}.wav' for i in range(6)]
S, DUR = timeline(VO)
MUSIC = os.environ.get('PAPER_MUSIC', 'quirky' if os.path.exists(os.path.join(MUS, 'quirky.mp3')) else 'timeless')
K = Kit(S, DUR, ['navy', 'purple', 'blue', 'teal', 'pink', 'mint'], shakes=[S[2] + 0.9, S[5] + 3.0], voice_files=VO, music=MUSIC)
B = K.B
GREEN = (.35, 1.0, .35); PINK = (1.0, .3, .75); BLUE = (.25, .6, 1.0)

def gstick(c, x, y, L, rot, col, glow=1.0, bend=0.0, vial=0.0, broken=0.0, k=1.0, wd=70):
    """drawn glow stick: plastic tube (paper border) + optional glass vial inside; bend in degrees; broken 0..1 shards"""
    if k <= 0: return
    s = back(min(1, k)); c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    a = math.radians(bend / 2); h = L / 2
    p = skia.Path(); p.moveTo(-h * math.cos(a), h * math.sin(a)); p.lineTo(0, 0); p.lineTo(h * math.cos(a), h * math.sin(a))
    def st(w, cc, al=1.0, blur=0):
        pt = skia.Paint(Color=skia.Color4f(*cc, al), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                        StrokeJoin=skia.Paint.kRound_Join, AntiAlias=True)
        if blur: pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        c.drawPath(p, pt)
    if glow > 0: st(wd * 3.2, col, 0.55 * glow, blur=60)
    c.save(); c.translate(0, 14); st(wd + 36, (0, 0, 0), .3, blur=10); c.restore()
    st(wd + 36, (.98, .98, .96))
    pale = tuple(lerp(.55 + .45 * cc, cc, glow) for cc in col)
    st(wd, pale)
    if glow > 0: st(wd * 0.35, (1, 1, 1), 0.55 * glow, blur=6)
    if vial > 0:   # glass vial, shorter than the tube
        q = skia.Path(); r = random.Random(3)
        vl = h * 0.72
        if broken <= 0:
            q.moveTo(-vl * math.cos(a), vl * math.sin(a)); q.lineTo(0, 0); q.lineTo(vl * math.cos(a), vl * math.sin(a))
            for w, cc, al in ((wd * .42, (.55, .6, .7), vial), (wd * .3, (.92, .97, 1), vial), (wd * .08, (1, 1, 1), vial)):
                c.drawPath(q, skia.Paint(Color=skia.Color4f(*cc, al), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, AntiAlias=True))
        else:          # shards scattered along the tube
            for i in range(9):
                u = -vl + i * (2 * vl / 8); sx = u * math.cos(a) * (1 if u > 0 else 1); sy = abs(u) * math.sin(a)
                sx += r.uniform(-6, 6) * broken; sy += r.uniform(-8, 8) * broken
                sh = skia.Path(); sz = wd * .16
                sh.moveTo(sx - sz, sy - sz * .4); sh.lineTo(sx + sz * .8, sy - sz * .7); sh.lineTo(sx + sz * .3, sy + sz * .8); sh.close()
                c.drawPath(sh, skia.Paint(Color=skia.Color4f(.92, .97, 1, vial), AntiAlias=True))
                c.drawPath(sh, skia.Paint(Color=skia.Color4f(.5, .55, .65, vial), Style=skia.Paint.kStroke_Style, StrokeWidth=3, AntiAlias=True))
    c.restore()

def xmark(c, x, y, s, k):
    if k <= 0: return
    for d in (1, -1):
        p = skia.Path(); p.moveTo(x - s, y - s * d); p.lineTo(x - s + 2 * s * eo(min(1, k)), y - s * d + 2 * s * d * eo(min(1, k)))
        c.drawPath(p, skia.Paint(Color=skia.Color4f(1, 1, 1, 1), Style=skia.Paint.kStroke_Style, StrokeWidth=58, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True))
        c.drawPath(p, skia.Paint(Color=skia.Color4f(*RED, 1), Style=skia.Paint.kStroke_Style, StrokeWidth=34, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True))

def scene(c, t, f):
    tq, jx, jy, jr, b = f.tq, f.jx, f.jy, f.jr, f.beat
    if b == 0:   # hook
        rays(c, W/2, 1150, 1100, WHT, tq*12, f.k(0.05, 0.45), a=0.18)
        stk(c, 'glow_rings', W*0.52 + jx, 1110 + jy, 1.05, -6 + jr, f.k(0.0, 0.3), maxd=720)
        stk(c, 'battery', W*0.22 + jx, 1500 + jy, 1.0, -14 + jr, f.k(S[0] + 1.6, S[0] + 1.85), maxd=300)
        xmark(c, W*0.22 + 70, 1500 + 70, 50, f.k(S[0] + 1.9, S[0] + 2.2))
        glyph(c, '?', 880, 1520, 150, 12 + jr*2, f.k(0.6, 0.85))
        label(c, "how does a GLOW STICK", W/2 + jx*.4, 330, 82, -3 + jr*.5, k=f.k(0.1, 0.35), seed=1)
        label(c, "light up with NO BATTERY?", W/2 + 10, 470, 74, 2 - jr*.5, bgcol=YEL, k=f.k(S[0] + 1.6, S[0] + 1.85), seed=2)
    elif b == 1:  # glass vial inside another liquid
        s0 = S[1]
        gstick(c, W*0.5 + jx, 1080 + jy, 820, -18 + jr*.3, GREEN, glow=0, vial=f.k(s0 + 1.0, s0 + 1.4), k=f.k(B[1] + 0.1, B[1] + 0.4))
        stk(c, 'magnifier', W*0.62 + jx + 20*math.sin(tq*2), 1260 + jy, 1.0, 10 + jr, f.k(s0 + 1.2, s0 + 1.45), maxd=380)
        stk(c, 'flask', W*0.22 + jx, 1520 + jy, 1.0, -8 + jr, f.k(s0 + 3.0, s0 + 3.25), maxd=300)
        stk(c, 'flask', W*0.8 + jx, 820 + jy, 1.0, 10 + jr, f.k(s0 + 3.2, s0 + 3.45), maxd=240)
        label(c, "a tiny GLASS TUBE", W/2, 330, 92, -2 + jr*.5, bgcol=YEL, k=f.k(s0 + 0.9, s0 + 1.15), seed=3)
        label(c, "floating in ANOTHER liquid", W/2 + 15, 470, 74, 3 - jr*.5, k=f.k(s0 + 3.0, s0 + 3.25), seed=4)
    elif b == 2:  # bend, snap, mix
        s0 = S[2]; sn = s0 + 0.9
        bend = 0 if tq < s0 + 0.5 else 38 * eo(prog(tq, s0 + 0.5, sn))
        if tq > sn + 0.6: bend = 38 * (1 - eo(prog(tq, sn + 0.6, sn + 1.2)))
        glow = f.k(s0 + 3.0, s0 + 3.6)
        gstick(c, W*0.5 + jx, 1120 + jy, 820, -8 + jr*.3, GREEN, glow=glow, bend=bend, vial=1 - glow*.85, broken=1 if tq > sn else 0, k=f.k(B[2] + 0.1, B[2] + 0.4))
        if sn < tq < s0 + 3.0: stamp(c, "SNAP!", W*0.5, 1480, 170, -8, f.k(sn, sn + 0.25))
        if tq > sn: bolt(c, W*0.82, 820, 0.9, 12, f.k(sn, sn + 0.2))
        stk(c, 'flask', W*0.2 + jx, 800 + jy, 1.0, -10 + jr, f.k(s0 + 3.0, s0 + 3.25), maxd=260)
        stk(c, 'glow_rings', W*0.5 + jx, 1500 + jy, 1.0, 8 + jr, f.k(s0 + 3.3, s0 + 3.55), maxd=380)
        label(c, "BEND it...", W/2, 330, 104, -2 + jr*.5, k=f.k(s0 + 0.1, s0 + 0.35), seed=5)
        label(c, "the 2 liquids MIX!", W/2 + 15, 470, 88, 3 - jr*.5, bgcol=YEL, k=f.k(s0 + 3.0, s0 + 3.25), seed=6)
    elif b == 3:  # light, not heat
        s0 = S[3]
        gstick(c, W*0.42 + jx, 1150 + jy, 760, 70 + jr*.3, GREEN, glow=1, k=f.k(B[3] + 0.1, B[3] + 0.4))
        stk(c, 'flame2', W*0.76 + jx, 900 + jy, 1.0, 6 + jr, f.k(s0 + 1.5, s0 + 1.75), maxd=320)
        xmark(c, W*0.76 + 100, 900 + 110, 50, f.k(s0 + 1.9, s0 + 2.2))
        stk(c, 'ice_cube', W*0.8 + jx, 1300 + jy, 1.0, -10 + jr, f.k(s0 + 3.3, s0 + 3.55), maxd=300)
        if tq > s0 + 3.4: stamp(c, "COOL!", W*0.24, 1660, 120, -8, f.k(s0 + 3.4, s0 + 3.65), col=(.1, .45, .95))
        label(c, "LIGHT, not HEAT", W/2, 330, 100, -2 + jr*.5, bgcol=YEL, k=f.k(s0 + 0.6, s0 + 0.85), seed=7)
        label(c, "stays COOL in your hand", W/2 + 15, 470, 76, 3 - jr*.5, k=f.k(s0 + 3.3, s0 + 3.55), seed=8)
    elif b == 4:  # dye picks the colour
        s0 = S[4]
        for i, (col, dx) in enumerate(((GREEN, -0.28), (PINK, 0), (BLUE, 0.28))):
            ts = s0 + 2.2 + i * 0.55
            gstick(c, W*(0.5 + dx) + jx, 1000 + jy, 520, 84 - i*6 + jr*.3, col, glow=f.k(ts, ts + 0.3), k=f.k(ts - 0.2, ts + 0.1), wd=60)
        stk(c, 'crayons', W*0.5 + jx, 1480 + jy, 0.9, -4 + jr, f.k(s0 + 0.6, s0 + 0.85), maxd=520)
        label(c, "a DYE picks the colour", W/2, 330, 80, -2 + jr*.5, k=f.k(s0 + 0.6, s0 + 0.85), seed=9)
        label(c, "GREEN, PINK or BLUE!", W/2 + 15, 470, 84, 3 - jr*.5, bgcol=YEL, k=f.k(s0 + 2.2, s0 + 2.45), seed=10)
    else:         # freezer tip
        s0 = S[5]
        stk(c, 'freezer', W*0.3 + jx, 1180 + jy, 0.85, -4 + jr, f.k(s0 + 0.6, s0 + 0.85), maxd=700)
        gstick(c, W*0.7 + jx, 1060 + jy, 480, 30 + jr*.3, GREEN, glow=0.45 + 0.1*math.sin(tq*3), k=f.k(s0 + 1.2, s0 + 1.5), wd=60)
        stk(c, 'snowflake', W*0.78 + jx, 760 + jy, 1.0, tq*20, f.k(s0 + 0.8, s0 + 1.05), maxd=220)
        stk(c, 'stopwatch', W*0.8 + jx, 1440 + jy, 1.0, 8 + jr, f.k(s0 + 2.6, s0 + 2.85), maxd=280)
        if tq > s0 + 3.0: stamp(c, "LASTS LONGER!", W*0.48, 1590, 92, -6, f.k(s0 + 3.0, s0 + 3.25))
        label(c, "TIP: the FREEZER!", W/2, 330, 96, -2 + jr*.5, bgcol=YEL, k=f.k(s0 + 0.1, s0 + 0.35), seed=11)
        label(c, "longer glow, a bit DIMMER", W/2 + 15, 470, 74, 3 - jr*.5, k=f.k(s0 + 3.0, s0 + 3.25), seed=12)

# ---------- sound design ----------
K.default_sfx()
K.sfx(0.02, 'pop', 0.9); K.sfx(0.05, 'impact2', 0.4); K.sfx(0.1, 'pop', 0.7); K.sfx(0.3, 'sparkle1', 0.5); K.sfx(0.6, 'pop', 0.6); K.sfx(S[0] + 1.6, 'pop', 0.8); K.sfx(S[0] + 1.9, 'scratch1', 0.5)
K.sfx(B[1] + 0.1, 'pop', 0.7); K.sfx(S[1] + 0.9, 'pop', 0.6); K.sfx(S[1] + 1.0, 'ding2', 0.4); K.sfx(S[1] + 1.2, 'pop', 0.6); K.sfx(S[1] + 3.0, 'pop', 0.6); K.sfx(S[1] + 3.1, 'bubble', 0.5)
K.sfx(B[2] + 0.1, 'pop', 0.7); K.sfx(S[2] + 0.1, 'pop', 0.6); K.sfx(S[2] + 0.5, 'scratch2', 0.4); K.sfx(S[2] + 0.9, 'snip', 0.9); K.sfx(S[2] + 0.92, 'impact1', 0.8)
K.sfx(S[2] + 3.0, 'sparkle2', 0.6); K.sfx(S[2] + 3.05, 'pop', 0.6); K.sfx(S[2] + 3.3, 'pop', 0.5)
K.sfx(B[3] + 0.1, 'sparkle1', 0.5); K.sfx(S[3] + 0.6, 'pop', 0.6); K.sfx(S[3] + 1.5, 'pop', 0.6); K.sfx(S[3] + 1.9, 'scratch1', 0.5); K.sfx(S[3] + 3.3, 'pop', 0.6); K.sfx(S[3] + 3.4, 'impact1', 0.7)
K.sfx(B[4] + 0.1, 'pop', 0.6); K.sfx(S[4] + 0.6, 'pop', 0.6)
for i in range(3): K.sfx(S[4] + 2.2 + i*0.55, 'pop', 0.6); K.sfx(S[4] + 2.25 + i*0.55, 'sparkle2', 0.35)
K.sfx(S[5] + 0.1, 'pop', 0.7); K.sfx(S[5] + 0.6, 'pop', 0.6); K.sfx(S[5] + 0.8, 'ding1', 0.4); K.sfx(S[5] + 1.2, 'pop', 0.6); K.sfx(S[5] + 2.6, 'pop', 0.6); K.sfx(S[5] + 3.0, 'impact1', 0.8); K.sfx(S[5] + 3.05, 'sparkle1', 0.5)

if __name__ == '__main__':
    K.run(scene, sys.argv, name='p18_glow_sticks')
