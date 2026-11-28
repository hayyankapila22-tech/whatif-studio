"""P20 — Why does your body give itself a fever when you're sick? (PAPER-CUTOUT format) — educational only, not medical advice.
Facts (plain words, no studies): a fever is not the illness itself but part of the body's defence. When germs are
detected, chemical signals reach the hypothalamus (the brain's temperature "thermostat"), which raises the body's set
point. Until the body reaches the new set point you feel cold and shiver (shivering and tightening skin blood vessels
make and keep heat). Many germs grow less well at higher temperatures, and several immune cells work faster/better when
warmer. Usual advice: rest, drink plenty of fluids, and get medical help if the fever is very high or lasts.
Sources: Live Science "What happens in your body during a fever?"; LibreTexts Anatomy & Physiology "Fever";
NCBI StatPearls "Physiology, Fever"; Hospital Clinic Barcelona "How does fever occur?".
Run:  /home/claude/cbx/bin/python3 ../../tts_voice.py  ->  python3 episode.py stills  ->  python3 episode.py all
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from paperkit import *

VO = [f'vo_{i}.wav' for i in range(6)]
S, DUR = timeline(VO)
MUSIC = os.environ.get('PAPER_MUSIC', 'quirky' if os.path.exists(os.path.join(MUS, 'quirky.mp3')) else 'timeless')
K = Kit(S, DUR, ['coral', 'blue', 'purple', 'teal', 'orange', 'mint'], shakes=[S[1] + 2.0, S[4] + 1.6], voice_files=VO, music=MUSIC)
B = K.B
def has(n): return os.path.exists(os.path.join(LIB, n + '.png'))

def dial(c, x, y, R, val, k):
    """paper thermostat dial: val 0..1 (cold blue -> hot red)"""
    if k <= 0: return
    s = back(min(1, k)); c.save(); c.translate(x, y); c.scale(s, s)
    c.drawCircle(6, 14, R + 26, skia.Paint(Color=skia.Color4f(0, 0, 0, .3), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
    c.drawCircle(0, 0, R + 26, skia.Paint(Color=skia.Color4f(.98, .98, .96, 1), AntiAlias=True))
    for i in range(24):   # coloured arc blue -> red
        a0 = 135 + i * 270 / 24; u = i / 23
        col = (lerp(.2, .95, u), lerp(.55, .25, u), lerp(1.0, .2, u))
        p = skia.Path(); p.addArc(skia.Rect(-R + 20, -R + 20, R - 20, R - 20), a0, 270 / 24 + .6)
        c.drawPath(p, skia.Paint(Color=skia.Color4f(*col, 1), Style=skia.Paint.kStroke_Style, StrokeWidth=34, AntiAlias=True))
    a = math.radians(135 + 270 * val)
    p = skia.Path(); p.moveTo(0, 0); p.lineTo((R - 50) * math.cos(a), (R - 50) * math.sin(a))
    c.drawPath(p, skia.Paint(Color=skia.Color4f(*BLK, 1), Style=skia.Paint.kStroke_Style, StrokeWidth=22, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True))
    c.drawCircle(0, 0, 30, skia.Paint(Color=skia.Color4f(*BLK, 1), AntiAlias=True))
    c.restore()

def shiver(c, x, y, h, tq, k):
    """shiver lines either side of something"""
    if k <= 0: return
    for sgn in (-1, 1):
        for i in range(3):
            xx = x + sgn * (h * 0.55 + i * 26) + 4 * math.sin(tq * 60 + i)
            p = skia.Path(); p.moveTo(xx, y - h * 0.25 + i * 10); p.lineTo(xx, y + h * 0.25 - i * 10)
            c.drawPath(p, skia.Paint(Color=skia.Color4f(1, 1, 1, min(1, k)), Style=skia.Paint.kStroke_Style, StrokeWidth=12, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True))

def scene(c, t, f):
    tq, jx, jy, jr, b = f.tq, f.jx, f.jy, f.jr, f.beat
    if b == 0:   # hook
        rays(c, W/2, 1150, 1100, WHT, tq*12, f.k(0.05, 0.45), a=0.25)
        stk(c, 'thermometer', W*0.42 + jx, 1120 + jy, 1.0, -24 + jr, f.k(0.0, 0.3), maxd=640)
        stk(c, 'germ', W*0.76 + jx, 1440 + jy + 10*math.sin(tq*5), 1.0, 8 + jr, f.k(S[0] + 1.6, S[0] + 1.85), maxd=320)
        glyph(c, '?', 200, 1500, 150, -12 + jr*2, f.k(0.6, 0.85))
        label(c, "why do you get a FEVER", W/2 + jx*.4, 330, 84, -3 + jr*.5, k=f.k(0.1, 0.35), seed=1)
        label(c, "when you're SICK?", W/2 + 10, 470, 96, 2 - jr*.5, bgcol=YEL, k=f.k(S[0] + 1.6, S[0] + 1.85), seed=2)
    elif b == 1:  # not the illness: fighting back
        s0 = S[1]
        stk(c, 'germ', W*0.7 + jx + (14*math.sin(tq*40) if tq > s0 + 2.0 else 0), 1080 + jy, 1.0, -8 + jr, f.k(B[1] + 0.1, B[1] + 0.35), maxd=420)
        if has('boxing_glove'): stk(c, 'boxing_glove', W*0.3 + jx + 60*eo(f.k(s0 + 1.8, s0 + 2.0)), 1150 + jy, 1.0, 10 + jr, f.k(s0 + 1.6, s0 + 1.85), maxd=400)
        else: stk(c, 'thermometer', W*0.28 + jx, 1150 + jy, 1.0, 12 + jr, f.k(s0 + 1.6, s0 + 1.85), maxd=460)
        if tq > s0 + 2.0: bolt(c, W*0.52, 1000, 0.9, 10, f.k(s0 + 2.0, s0 + 2.2)); stamp(c, "FIGHT!", W*0.5, 1520, 150, -6, f.k(s0 + 2.0, s0 + 2.25))
        label(c, "it's NOT the illness", W/2, 330, 90, -2 + jr*.5, k=f.k(s0 + 0.3, s0 + 0.55), seed=3)
        label(c, "it's your body FIGHTING BACK", W/2 + 15, 470, 76, 3 - jr*.5, bgcol=YEL, k=f.k(s0 + 1.6, s0 + 1.85), seed=4)
    elif b == 2:  # brain thermostat turned up
        s0 = S[2]
        stk(c, 'brain', W*0.3 + jx, 900 + jy, 1.0, -6 + jr, f.k(B[2] + 0.1, B[2] + 0.35), maxd=420)
        val = 0.3 + 0.55 * eio(f.k(s0 + 3.4, s0 + 4.2))
        dial(c, W*0.66 + jx, 1300 + jy, 210, val, f.k(s0 + 1.0, s0 + 1.3))
        stk(c, 'germ', W*0.2 + jx, 1450 + jy, 1.0, -10 + jr, f.k(s0 + 2.6, s0 + 2.85), maxd=240)
        if tq > s0 + 4.0: stamp(c, "TURNED UP!", W*0.62, 1620, 90, -6, f.k(s0 + 4.0, s0 + 4.25))
        label(c, "your brain's THERMOSTAT", W/2, 330, 80, -2 + jr*.5, bgcol=YEL, k=f.k(s0 + 1.0, s0 + 1.25), seed=5)
        label(c, "GERMS show up = turn it UP", W/2 + 15, 470, 76, 3 - jr*.5, k=f.k(s0 + 2.6, s0 + 2.85), seed=6)
    elif b == 3:  # shiver, feel cold, heating up on purpose
        s0 = S[3]
        stk(c, 'ice_cube', W*0.32 + jx, 1400 + jy, 1.0, -6 + jr, f.k(B[3] + 0.1, B[3] + 0.35), maxd=380)
        stk(c, 'snowflake', W*0.36 + jx + 6*math.sin(tq*50), 960 + jy, 1.0, tq*30, f.k(s0 + 0.5, s0 + 0.75), maxd=260)
        shiver(c, W*0.36, 960, 260, tq, f.k(s0 + 0.6, s0 + 0.8))
        stk(c, 'flame2', W*0.76 + jx, 1050 + jy, 1.0, 6 + jr, f.k(s0 + 2.6, s0 + 2.85), maxd=320)
        stk(c, 'hot_water_bottle2', W*0.76 + jx, 1480 + jy, 1.0, 10 + jr, f.k(s0 + 3.0, s0 + 3.25), maxd=300)
        label(c, "you SHIVER + feel COLD", W/2, 330, 84, -2 + jr*.5, bgcol=(.75, .9, 1), k=f.k(s0 + 0.5, s0 + 0.75), seed=7)
        label(c, "heating up ON PURPOSE!", W/2 + 15, 470, 84, 3 - jr*.5, bgcol=YEL, k=f.k(s0 + 2.6, s0 + 2.85), seed=8)
    elif b == 4:  # germs hate heat, defenders faster
        s0 = S[4]
        shrink = 1 - 0.45 * eo(f.k(s0 + 1.4, s0 + 2.0))
        stk(c, 'germ', W*0.3 + jx + 10*math.sin(tq*30), 1000 + jy, shrink, -8 + jr, f.k(B[4] + 0.1, B[4] + 0.35), maxd=440)
        stk(c, 'flame2', W*0.74 + jx, 900 + jy, 1.0, 8 + jr, f.k(s0 + 0.5, s0 + 0.75), maxd=300)
        if tq > s0 + 1.6: stamp(c, "TOO HOT!", W*0.32, 1260, 100, -8, f.k(s0 + 1.6, s0 + 1.85))
        if has('shield'): stk(c, 'shield', W*0.7 + jx, 1440 + jy, 1.0, 6 + jr, f.k(s0 + 2.8, s0 + 3.05), maxd=340)
        else: stk(c, 'stopwatch', W*0.7 + jx, 1440 + jy, 1.0, 6 + jr, f.k(s0 + 2.8, s0 + 3.05), maxd=300)
        if tq > s0 + 3.0: glyph(c, '!', W*0.86, 1200, 110, 10, f.k(s0 + 3.0, s0 + 3.2))
        label(c, "lots of GERMS hate heat", W/2, 330, 82, -2 + jr*.5, k=f.k(s0 + 0.5, s0 + 0.75), seed=9)
        label(c, "your DEFENDERS work FASTER", W/2 + 15, 470, 76, 3 - jr*.5, bgcol=YEL, k=f.k(s0 + 2.8, s0 + 3.05), seed=10)
    else:         # rest, water, doctor
        s0 = S[5]
        stk(c, 'bed', W*0.4 + jx, 1100 + jy, 1.0, -4 + jr, f.k(s0 + 0.1, s0 + 0.35), maxd=560)
        stk(c, 'water_glass', W*0.8 + jx, 1000 + jy, 1.0, 8 + jr, f.k(s0 + 0.8, s0 + 1.05), maxd=300)
        stk(c, 'stethoscope2', W*0.62 + jx, 1400 + jy, 1.0, -8 + jr, f.k(s0 + 2.4, s0 + 2.65), maxd=420)
        label(c, "educational only, not medical advice", W/2, 1560, 34, 0, bgcol=WHT, k=f.k(s0 + 0.3, s0 + 0.5), seed=14)
        label(c, "REST + drink WATER", W/2, 330, 92, -2 + jr*.5, bgcol=YEL, k=f.k(s0 + 0.1, s0 + 0.35), seed=11)
        label(c, "really HIGH? see a DOCTOR", W/2 + 15, 470, 80, 3 - jr*.5, k=f.k(s0 + 2.4, s0 + 2.65), seed=12)

# ---------- sound design ----------
K.default_sfx()
K.sfx(0.02, 'pop', 0.9); K.sfx(0.05, 'impact2', 0.4); K.sfx(0.6, 'pop', 0.6); K.sfx(S[0] + 1.6, 'pop', 0.8); K.sfx(S[0] + 1.65, 'bubble', 0.4)
K.sfx(B[1] + 0.1, 'pop', 0.7); K.sfx(S[1] + 0.3, 'pop', 0.6); K.sfx(S[1] + 1.6, 'pop', 0.6); K.sfx(S[1] + 1.8, 'whoosh', 0.5); K.sfx(S[1] + 2.0, 'impact1', 0.9); K.sfx(S[1] + 2.05, 'scratch2', 0.4)
K.sfx(B[2] + 0.1, 'pop', 0.7); K.sfx(S[2] + 1.0, 'pop', 0.6); K.sfx(S[2] + 2.6, 'pop', 0.6); K.sfx(S[2] + 3.4, 'scratch1', 0.5); K.sfx(S[2] + 4.0, 'impact1', 0.8); K.sfx(S[2] + 4.05, 'ding1', 0.4)
K.sfx(B[3] + 0.1, 'pop', 0.6); K.sfx(S[3] + 0.5, 'pop', 0.6); K.sfx(S[3] + 0.6, 'sparkle1', 0.4); K.sfx(S[3] + 2.6, 'pop', 0.6); K.sfx(S[3] + 3.0, 'pop', 0.6); K.sfx(S[3] + 3.05, 'splash2', 0.3)
K.sfx(B[4] + 0.1, 'pop', 0.7); K.sfx(S[4] + 0.5, 'pop', 0.6); K.sfx(S[4] + 1.4, 'bubble', 0.4); K.sfx(S[4] + 1.6, 'impact1', 0.9); K.sfx(S[4] + 2.8, 'pop', 0.6); K.sfx(S[4] + 3.0, 'ding2', 0.4)
K.sfx(S[5] + 0.1, 'pop', 0.7); K.sfx(S[5] + 0.3, 'paper', 0.4); K.sfx(S[5] + 0.8, 'pop', 0.6); K.sfx(S[5] + 0.85, 'splash1', 0.3); K.sfx(S[5] + 2.4, 'pop', 0.6); K.sfx(S[5] + 2.5, 'sparkle2', 0.5)

if __name__ == '__main__':
    K.run(scene, sys.argv, name='p20_fever')
