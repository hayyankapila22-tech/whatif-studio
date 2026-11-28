"""P19 — Why do we yawn, and why is it so catching? (PAPER-CUTOUT format)
Facts (plain words, no studies): nobody knows for sure why we yawn — it is still debated. The old idea that we yawn
because the body needs more oxygen is not supported (breathing extra oxygen does not stop yawns). A leading idea is
that a yawn helps cool the brain (big gulp of cooler air + more blood flow). We yawn most when tired, bored, or just
after waking up. Yawning is contagious in people: seeing, hearing, reading or even thinking about a yawn can trigger one.
Sources: Smithsonian Magazine "Why do we yawn and why is it contagious?"; Healthline "Why do we yawn?";
Frontiers for Young Minds "Why do we yawn?" (2017); Mental Floss "Why do we yawn? Science has some theories".
Run:  /home/claude/cbx/bin/python3 ../../tts_voice.py  ->  python3 episode.py stills  ->  python3 episode.py all
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from paperkit import *

VO = [f'vo_{i}.wav' for i in range(6)]
S, DUR = timeline(VO)
MUSIC = os.environ.get('PAPER_MUSIC', 'quirky' if os.path.exists(os.path.join(MUS, 'quirky.mp3')) else 'timeless')
K = Kit(S, DUR, ['purple', 'mint', 'blue', 'orange', 'pink', 'teal'], shakes=[S[1] + 2.2, S[5] + 1.4], voice_files=VO, music=MUSIC)
B = K.B
ICE = (.75, .9, 1.0)

def zz(c, x, y, tq, k):
    """floating paper Z's"""
    if k <= 0: return
    for i in range(3):
        ph = (tq * 0.8 + i / 3) % 1
        label(c, "Z", x + i * 70 + 20 * math.sin(ph * 6), y - ph * 110 - i * 20, 60 + i * 14, -10 + i * 8, bgcol=WHT, k=min(1, k), seed=40 + i)

def scene(c, t, f):
    tq, jx, jy, jr, b = f.tq, f.jx, f.jy, f.jr, f.beat
    if b == 0:   # hook
        rays(c, W/2, 1150, 1100, WHT, tq*12, f.k(0.05, 0.45), a=0.25)
        stk(c, 'yawning_cat', W*0.5 + jx, 1180 + jy, 1.15, -4 + jr, f.k(0.0, 0.3), maxd=760)
        glyph(c, '?', 900, 1560, 150, 12 + jr*2, f.k(0.7, 0.95))
        label(c, "why do we YAWN?", W/2 + jx*.4, 330, 96, -3 + jr*.5, k=f.k(0.1, 0.35), seed=1)
        label(c, "and why is it CATCHING?", W/2 + 10, 470, 78, 2 - jr*.5, bgcol=YEL, k=f.k(S[0] + 1.3, S[0] + 1.55), seed=2)
    elif b == 1:  # oxygen myth
        s0 = S[1]
        stk(c, 'lungs2' if os.path.exists(os.path.join(LIB, 'lungs2.png')) else 'lungs', W*0.34 + jx, 1100 + jy, 0.85, -6 + jr, f.k(B[1] + 0.1, B[1] + 0.35), maxd=560)
        cloud(c, W*0.74, 1080, 150, WHT, f.k(s0 + 0.9, s0 + 1.15), seed=3)
        label(c, "O2", W*0.74, 1110, 110, 4, bgcol=(.6, .85, 1), k=f.k(s0 + 1.0, s0 + 1.25), seed=13)
        if tq > s0 + 2.2: stamp(c, "MYTH!", W*0.5, 1460, 170, -8, f.k(s0 + 2.2, s0 + 2.45))
        label(c, "need more OXYGEN?", W/2, 330, 92, -2 + jr*.5, k=f.k(s0 + 0.2, s0 + 0.45), seed=3)
        label(c, "NOPE!", W/2 + 15, 470, 110, 3 - jr*.5, bgcol=RED, fg=WHT, k=f.k(s0 + 2.2, s0 + 2.45), seed=4)
    elif b == 2:  # cool your brain
        s0 = S[2]
        stk(c, 'brain', W*0.5 + jx, 1120 + jy, 0.95, -3 + jr + 3*math.sin(tq*4), f.k(B[2] + 0.1, B[2] + 0.35), maxd=620)
        stk(c, 'electric_fan', W*0.22 + jx, 1480 + jy, 1.0, 6 + jr, f.k(s0 + 2.6, s0 + 2.85), maxd=340)
        stk(c, 'ice_cube', W*0.78 + jx, 1480 + jy, 1.0, -10 + jr, f.k(s0 + 3.0, s0 + 3.25), maxd=300)
        kk = f.k(s0 + 2.8, s0 + 3.3)
        if kk > 0:
            for i in range(3): arrow(c, W*0.33 + i*20, 1380 - i*70, 160*kk, -40, kk, col=ICE)
        label(c, "nobody knows FOR SURE", W/2, 330, 78, -2 + jr*.5, k=f.k(s0 + 0.1, s0 + 0.35), seed=5)
        label(c, "maybe it COOLS your BRAIN", W/2 + 15, 470, 74, 3 - jr*.5, bgcol=(.75, .9, 1), k=f.k(s0 + 2.4, s0 + 2.65), seed=6)
    elif b == 3:  # tired, bored, waking up
        s0 = S[3]
        stk(c, 'bed', W*0.5 + jx, 1520 + jy, 1.0, -2 + jr, f.k(B[3] + 0.1, B[3] + 0.35), maxd=760)
        stk(c, 'sleeping_cat', W*0.27 + jx, 860 + jy, 1.0, -6 + jr, f.k(s0 + 1.0, s0 + 1.25), maxd=380)
        zz(c, W*0.3, 860, tq, f.k(s0 + 1.1, s0 + 1.4))
        stk(c, 'books', W*0.74 + jx, 860 + jy, 1.0, 8 + jr, f.k(s0 + 1.6, s0 + 1.85), maxd=320)
        stk(c, 'alarm_clock', W*0.5 + jx + 8*math.sin(tq*40)*f.k(s0 + 2.2, s0 + 3.2), 1150 + jy, 1.0, 4 + jr, f.k(s0 + 2.2, s0 + 2.45), maxd=280)
        label(c, "TIRED, BORED", W/2, 330, 104, -2 + jr*.5, bgcol=YEL, k=f.k(s0 + 1.0, s0 + 1.25), seed=7)
        label(c, "or just WAKING UP", W/2 + 15, 470, 90, 3 - jr*.5, k=f.k(s0 + 2.2, s0 + 2.45), seed=8)
    elif b == 4:  # contagious: seeing, hearing, reading
        s0 = S[4]
        stk(c, 'yawning_dog', W*0.5 + jx, 1530 + jy, 0.9, 3 + jr, f.k(B[4] + 0.1, B[4] + 0.35), maxd=620)
        stk(c, 'eye', W*0.2 + jx, 900 + jy, 1.0, -8 + jr, f.k(s0 + 1.2, s0 + 1.45), maxd=250)
        stk(c, 'headphones', W*0.5 + jx, 1000 + jy, 1.0, 6 + jr, f.k(s0 + 1.8, s0 + 2.05), maxd=270)
        stk(c, 'books', W*0.8 + jx, 900 + jy, 1.0, -6 + jr, f.k(s0 + 2.5, s0 + 2.75), maxd=260)
        label(c, "yawns SPREAD!", W/2, 330, 104, -2 + jr*.5, bgcol=YEL, k=f.k(s0 + 0.1, s0 + 0.35), seed=9)
        label(c, "SEE, HEAR, even READ", W/2 + 15, 470, 84, 3 - jr*.5, k=f.k(s0 + 1.2, s0 + 1.45), seed=10)
    else:         # did you just yawn?
        s0 = S[5]
        rays(c, W/2, 1150, 1100, YEL, -tq*12, f.k(s0, s0 + 0.4), a=0.3)
        stk(c, 'yawning_cat', W*0.5 + jx, 1180 + jy, 1.0 + 0.04*math.sin(tq*5), 5 + jr, f.k(s0 + 0.0, s0 + 0.25), maxd=700)
        if tq > s0 + 1.4: stamp(c, "TOLD YOU!", W*0.5, 1620, 140, -6, f.k(s0 + 1.4, s0 + 1.65))
        label(c, "did you just YAWN?", W/2, 330, 92, -2 + jr*.5, k=f.k(s0 + 0.2, s0 + 0.45), seed=11)
        label(c, "comment if you did!", W/2 + 15, 470, 76, 3 - jr*.5, bgcol=YEL, k=f.k(s0 + 1.6, s0 + 1.85), seed=12)

# ---------- sound design ----------
K.default_sfx()
K.sfx(0.02, 'pop', 0.9); K.sfx(0.05, 'impact2', 0.4); K.sfx(0.1, 'pop', 0.7); K.sfx(0.7, 'sparkle1', 0.4); K.sfx(S[0] + 1.3, 'pop', 0.8)
K.sfx(B[1] + 0.1, 'pop', 0.7); K.sfx(S[1] + 0.2, 'pop', 0.6); K.sfx(S[1] + 0.9, 'pop', 0.6); K.sfx(S[1] + 1.0, 'bubble', 0.4); K.sfx(S[1] + 2.2, 'impact1', 0.9); K.sfx(S[1] + 2.25, 'scratch2', 0.4)
K.sfx(B[2] + 0.1, 'pop', 0.7); K.sfx(S[2] + 0.1, 'pop', 0.6); K.sfx(S[2] + 2.4, 'pop', 0.6); K.sfx(S[2] + 2.6, 'whoosh', 0.5); K.sfx(S[2] + 2.8, 'swoosh3', 0.4); K.sfx(S[2] + 3.0, 'sparkle2', 0.5)
K.sfx(B[3] + 0.1, 'pop', 0.6); K.sfx(S[3] + 1.0, 'pop', 0.6); K.sfx(S[3] + 1.6, 'pop', 0.6); K.sfx(S[3] + 2.2, 'pop', 0.6); K.sfx(S[3] + 2.25, 'ding1', 0.5)
K.sfx(B[4] + 0.1, 'pop', 0.7); K.sfx(S[4] + 0.1, 'pop', 0.6); K.sfx(S[4] + 1.2, 'pop', 0.6); K.sfx(S[4] + 1.8, 'pop', 0.6); K.sfx(S[4] + 2.5, 'pop', 0.6); K.sfx(S[4] + 2.55, 'paper', 0.5)
K.sfx(S[5] + 0.0, 'pop', 0.8); K.sfx(S[5] + 0.2, 'pop', 0.6); K.sfx(S[5] + 1.4, 'impact1', 0.9); K.sfx(S[5] + 1.45, 'ding2', 0.5); K.sfx(S[5] + 1.6, 'pop', 0.6); K.sfx(S[5] + 1.9, 'sparkle2', 0.5)

if __name__ == '__main__':
    K.run(scene, sys.argv, name='p19_yawning')
