"""Shared drawing engine: fonts, easing, pills, HUD, captions, wipes, post."""
import math, random, json
import skia

W, H, FPS = 1080, 1920, 30
# Platform safe area (TikTok / Instagram Reels / YouTube Shorts on 1080x1920), owner direction 2026-11-17:
#   top tabs/header end ~y 300 · right action column (avatar/follow, like, comment, save, share) x > 920 from y ~700 down
#   bottom username / description / sound / Subscribe from y ~1440. Keep ALL text and key subjects inside.
SAFE_TOP, SAFE_BOTTOM, SAFE_LEFT, SAFE_RIGHT = 300, 1440, 60, 920
import os
A = os.environ.get("HIW_ASSETS", "/home/claude/hiw_assets").rstrip("/") + "/"
FONT = "/usr/share/fonts/opentype/inter/"
TF_BOLD = skia.Typeface.MakeFromFile(FONT + "InterDisplay-Bold.otf")
TF_BLACK = skia.Typeface.MakeFromFile(FONT + "InterDisplay-Black.otf")
TF_REG = skia.Typeface.MakeFromFile(FONT + "Inter-Regular.otf")
TF_MONO = skia.Typeface.MakeFromFile(A + "jbm/fonts/ttf/JetBrainsMono-Bold.ttf")
TF_MONO_M = skia.Typeface.MakeFromFile(A + "jbm/fonts/ttf/JetBrainsMono-Medium.ttf")
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

INK = "#141313"; WHITE = "#FFFFFF"
YELLOW = "#FFD23F"; MINT = "#3EE6A8"; RED = "#FF3B30"
MINT_INK = "#0C9A68"; YELLOW_INK = "#B8860B"


def hexc(h, a=1.0):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return skia.Color4f(r, g, b, a)


def col(h, a=1.0):
    return hexc(h, a).toColor()


def mixhex(h1, h2, x):
    a = [int(h1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(h2[i:i + 2], 16) for i in (1, 3, 5)]
    x = max(0, min(1, x))
    return "#" + "".join(f"{int(p + (q - p) * x):02x}" for p, q in zip(a, b))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, a, d):
    return clamp((t - a) / d) if d > 0 else float(t >= a)


def eio(x):
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def eout(x):
    return 1 - (1 - x) ** 3


def ein(x):
    return x ** 3


def eexpo(x):
    return 1 if x >= 1 else 1 - 2 ** (-10 * x)


def eback(x, s=1.4):
    c3 = s + 1
    return 1 + c3 * (x - 1) ** 3 + s * (x - 1) ** 2


def lerp(a, b, x):
    return a + (b - a) * x


def window(t, a, b, fi=0.25, fo=0.25):
    return prog(t, a, fi) * (1 - prog(t, b - fo, fo))


def paint(c=None, a=1.0, stroke=None, shader=None, blur=None):
    p = skia.Paint(AntiAlias=True)
    if c is not None:
        p.setColor4f(hexc(c, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
    if shader is not None:
        p.setShader(shader)
        p.setAlphaf(a)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def radial(cx, cy, r, cols, pos=None):
    return skia.GradientShader.MakeRadial(skia.Point(cx, cy), max(r, 0.1), cols, pos)


def linear(p1, p2, cols, pos=None):
    return skia.GradientShader.MakeLinear([skia.Point(*p1), skia.Point(*p2)], cols, pos)


def studio_dark(c):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(W / 2, H * 0.55, 1250, [col("#1A1819"), col("#0B0A0B")])))
    c.drawOval(skia.Rect.MakeXYWH(-200, 1330, W + 400, 520), paint(shader=radial(W / 2, 1590, 700, [col("#2a2829", 0.55), col("#141313", 0)])))


def studio_white(c):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(W / 2, H * 0.45, 1300, [col("#F7F5F1"), col("#E4E1DB")])))


# ---------------- pills / labels ----------------
PILL_FONT = skia.Font(TF_MONO, 28)


def pill(c, t, txt, x, y, color, tin, tout, anchor=None, light=False, outline=False, text_col=None):
    if t < tin or t > tout + 0.25:
        return
    pin = eback(prog(t, tin, 0.22))
    aout = 1 - prog(t, tout, 0.2)
    if aout <= 0:
        return
    f = PILL_FONT
    track = 2.2
    tw = sum(f.measureText(ch) + track for ch in txt) - track
    w, h = tw + 36, 50
    lc = INK if light else "#FFFFFF"
    if anchor:
        lp = eout(prog(t, tin + 0.05, 0.16))
        ax, ay = anchor
        p = skia.Path(); p.moveTo(x, y); p.lineTo(lerp(x, ax, lp), lerp(y, ay, lp))
        c.drawPath(p, paint(lc, 0.7 * aout, stroke=1.6))
        c.drawCircle(lerp(x, ax, lp), lerp(y, ay, lp), 4.5 * lp, paint(lc, 0.95 * aout))
    c.save(); c.translate(x, y); c.scale(pin, pin)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), h / 2, h / 2)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2 + 2, -h / 2 + 6, w, h), h / 2, h / 2), paint("#000000", 0.22 * aout, blur=8))
    if outline:
        c.drawRRect(rr, paint(INK if light else "#141313", 0.85 * aout))
        c.drawRRect(rr, paint(color, aout, stroke=3))
        tc = color
    else:
        c.drawRRect(rr, paint(color, aout))
        tc = INK if color in (YELLOW, MINT, "#FFFFFF", "#F4F2EE", "#E9E4DA") else "#FFFFFF"
    if text_col:
        tc = text_col
    xx = -tw / 2
    for ch in txt:
        c.drawString(ch, xx, 10, f, paint(tc, aout))
        xx += f.measureText(ch) + track
    c.restore()


def footnote(c, t, text, tin, tout, light=False):
    a = window(t, tin, tout, 0.3, 0.3)
    if a <= 0:
        return
    c.drawString(text, 64, 1400, skia.Font(TF_REG, 22), paint(INK if light else "#FFFFFF", 0.5 * a))


def hud(c, t, label, value, dot_col, a, light=False):
    if a <= 0:
        return
    f1 = skia.Font(TF_MONO_M, 22); f2 = skia.Font(TF_MONO, 32)
    x, y = 64, 500
    fg = INK if light else "#FFFFFF"
    w = max(f1.measureText(label) + 40, f2.measureText(value) + 64)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, 92), 16, 16)
    c.drawRRect(rr, paint(fg, 0.07 * a)); c.drawRRect(rr, paint(fg, 0.22 * a, stroke=1.5))
    c.drawString(label, x + 22, y + 34, f1, paint(fg, 0.6 * a))
    c.drawCircle(x + 32, y + 66, 8, paint(dot_col, a))
    c.drawCircle(x + 32, y + 66, 14, paint(dot_col, 0.25 * a * (0.5 + 0.5 * math.sin(t * 6))))
    c.drawString(value, x + 52, y + 77, f2, paint(fg, a))


def big_number(c, txt, unit, x, y, size, color, a, pulse=1.0):
    fb = skia.Font(TF_BLACK, size); fu = skia.Font(TF_BOLD, size * 0.38)
    w1 = fb.measureText(txt); w2 = fu.measureText(unit) + 14 if unit else 0
    c.save(); c.translate(x, y - size * 0.35); c.scale(pulse, pulse); c.translate(-x, -(y - size * 0.35))
    x0 = x - (w1 + w2) / 2
    c.drawString(txt, x0, y, fb, paint(color, a))
    if unit:
        c.drawString(unit, x0 + w1 + 14, y, fu, paint(color, a * 0.8))
    c.restore()


# ---------------- captions ----------------
CAP_FONT = skia.Font(TF_BOLD, 68)
CAP_FONT.setEdging(skia.Font.Edging.kSubpixelAntiAlias)
SPACE = CAP_FONT.measureText(" ")


class Captions:
    def __init__(self, phrases, kwcol, emph, dur, solid=False, dim_amt=0.55):
        """solid=True (D19+): keywords sit on a solid rounded pill (no outline / corner handle dots, which reviewers read
        as editor selection boxes); dim_amt = how much already-spoken words fade (0.55 default, 0.3 keeps them readable)."""
        self.P = phrases; self.kwcol = kwcol; self.emph = emph; self.dur = dur; self.solid = solid; self.dim_amt = dim_amt
        self.layouts = [self.layout(p) for p in phrases]

    def layout(self, ph):
        words = ph["words"]
        lines, cur = [], []
        for w in words:
            trial = cur + [w]
            wid = sum(CAP_FONT.measureText(x["w"]) for x in trial) + SPACE * (len(trial) - 1)
            if cur and (len(trial) > 5 or wid > 800):
                lines.append(cur); cur = [w]
            else:
                cur = trial
        lines.append(cur)
        out = []
        y0 = 400 if len(lines) == 1 else 362
        for li, ln in enumerate(lines):
            wid = sum(CAP_FONT.measureText(x["w"]) for x in ln) + SPACE * (len(ln) - 1)
            x = 495 - wid / 2
            for w in ln:
                ww = CAP_FONT.measureText(w["w"])
                out.append(dict(w=w, x=x, y=y0 + li * 84, ww=ww, line=li))
                x += ww + SPACE
        # keyword groups: consecutive kw words on same line
        groups, g = [], None
        for i, o in enumerate(out):
            if o["w"]["kw"] and g is not None and out[i - 1]["w"]["kw"] and out[i - 1]["line"] == o["line"]:
                g.append(i)
            elif o["w"]["kw"]:
                g = [i]; groups.append(g)
            else:
                g = None
        for gi, g in enumerate(groups):
            key = " ".join(out[i]["w"]["w"] for i in g)
            for i in g:
                out[i]["group"] = (gi, key)
        return dict(words=out, groups=groups)

    def color_for(self, key):
        for k, v in self.kwcol.items():
            if k in key:
                return v
        return "#FFFFFF"

    def draw(self, c, t, light):
        fg = INK if light else WHITE
        P = self.P
        for i, ph in enumerate(P):
            nxt = P[i + 1]["t0"] if i + 1 < len(P) else self.dur + 5
            if t < ph["t0"] - 0.05 or t > nxt + 0.05:
                continue
            exit_a = 1 - prog(t, nxt - 0.12, 0.16)
            exit_blur = 6 * prog(t, nxt - 0.12, 0.16)
            if i == len(P) - 1:
                exit_a = 1 - prog(t, self.dur - 0.45, 0.3)
            L = self.layouts[i]
            words = L["words"]
            # keyword boxes (behind text)
            for g in L["groups"]:
                first = words[g[0]]
                t0 = first["w"]["t0"]
                if t < t0:
                    continue
                shown = [words[j] for j in g if t >= words[j]["w"]["t0"] + (0.06 if self.solid else 0.0)] or [words[g[0]]]
                key = " ".join(words[j]["w"]["w"] for j in g)
                kc = self.color_for(key)
                neutral = kc == "#FFFFFF"
                bc = (INK if light else "#FFFFFF") if neutral else kc
                bp = eout(prog(t, t0 + 0.06, 0.18))
                a = exit_a
                pad = 8
                x0 = shown[0]["x"]; x1 = shown[-1]["x"] + shown[-1]["ww"]
                y = first["y"]
                rect = skia.Rect.MakeLTRB(x0 - pad, y - 58 - pad + 6, x1 + pad, y + 14 + pad - 4)
                if self.solid and bp > 0 and a > 0:
                    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 - pad - 4, rect.top(), lerp(x0, x1, bp) + pad + 4, rect.bottom()), 14, 14)
                    c.drawRRect(rr, paint("#000000", 0.35 * a, blur=10))
                    c.drawRRect(rr, paint(bc, (0.22 if neutral else 0.95) * a))
                elif bp > 0 and a > 0:
                    c.drawRect(rect, paint(bc, (0.12 if neutral else (0.18 if not light else 0.22)) * bp * a))
                    path = skia.Path(); path.addRect(rect)
                    pp = paint(bc, a, stroke=2)
                    if bp < 0.999:
                        te = skia.TrimPathEffect.Make(0, bp)
                        if te is not None:
                            pp.setPathEffect(te)
                    c.drawPath(path, pp)
                    hs = eback(prog(t, t0 + 0.18, 0.2))
                    if hs > 0:
                        for hx, hy in ((rect.left(), rect.top()), (rect.right(), rect.top()), (rect.left(), rect.bottom()), (rect.right(), rect.bottom())):
                            c.drawCircle(hx, hy, 6.5 * hs, paint("#FFFFFF", a))
                            c.drawCircle(hx, hy, 6.5 * hs, paint(bc, a, stroke=2))
            for j, o in enumerate(words):
                w = o["w"]
                if t < w["t0"]:
                    continue
                e = eout(prog(t, w["t0"], 0.14))
                nt = ph["words"][j + 1]["t0"] if j + 1 < len(ph["words"]) else 1e9
                dim = 1 - self.dim_amt * prog(t, nt, 0.2)
                a = e * exit_a
                if a <= 0.01:
                    continue
                blur = 8 * (1 - e) + exit_blur
                dy = 10 * (1 - e)
                sc = 1.0
                if w["w"].strip(".,?") in self.emph:
                    sc = 1 + 0.08 * math.sin(math.pi * prog(t, w["t0"], 0.3))
                x, y, ww = o["x"], o["y"], o["ww"]
                c.save()
                c.translate(x + ww / 2, y - 24 + dy); c.scale(sc, sc); c.translate(-(x + ww / 2), -(y - 24))
                if "group" in o:
                    kc = self.color_for(o["group"][1])
                    if self.solid and kc != "#FFFFFF":
                        tcol = "#FFFFFF" if kc in ("#E5332A", RED) else "#111111"
                    elif kc == "#FFFFFF":
                        tcol = fg
                    elif light:
                        tcol = {YELLOW: YELLOW_INK, MINT: MINT_INK}.get(kc, kc)
                    else:
                        tcol = kc
                    pt = paint(tcol, a, blur=blur if blur > 0.3 else None)
                else:
                    pt = paint(fg, a * dim, blur=blur if blur > 0.3 else None)
                if not light:
                    c.drawString(w["w"], x, y + 3, CAP_FONT, paint("#000000", 0.4 * a, blur=10))
                c.drawString(w["w"], x, y, CAP_FONT, pt)
                c.restore()


class SelectCaptions:
    """D22+ caption style copied from the @speedy_devv research (2026-12-15): top-centre, word by word, the CURRENT word bold
    white inside a thin blue "selected text box" with 4 square corner handles, earlier words grey; max 4 words per line;
    phrases hard-cut (no crossfade, so two phrases never share the screen); a first word starting within 0.25 s is fully
    visible from frame 0 (no fade-in). Usage: CAPS = SelectCaptions(P, DUR); CAPS.draw(c, t)."""
    BLUE = "#3D8BFF"; GREY = "#9AA3AE"

    def __init__(self, phrases, dur, max_words=4, max_w=820):
        self.P = phrases; self.dur = dur; self.max_words = max_words; self.max_w = max_w
        self.layouts = [self.layout(p) for p in phrases]

    def layout(self, ph):
        lines, cur = [], []
        for w in ph["words"]:
            trial = cur + [w]
            wid = sum(CAP_FONT.measureText(x["w"]) for x in trial) + SPACE * (len(trial) - 1)
            if cur and (len(trial) > self.max_words or wid > self.max_w):
                lines.append(cur); cur = [w]
            else:
                cur = trial
        lines.append(cur)
        out = []; y0 = 400 if len(lines) == 1 else 362
        for li, ln in enumerate(lines):
            wid = sum(CAP_FONT.measureText(x["w"]) for x in ln) + SPACE * (len(ln) - 1)
            x = 540 - wid / 2
            for w in ln:
                ww = CAP_FONT.measureText(w["w"]); out.append(dict(w=w, x=x, y=y0 + li * 84, ww=ww, line=li)); x += ww + SPACE
        return dict(words=out)

    def draw(self, c, t, light=False):
        P = self.P
        for i, ph in enumerate(P):
            nxt = P[i + 1]["t0"] if i + 1 < len(P) else self.dur - 0.3
            start = 0.0 if i == 0 else ph["t0"] - 0.02
            if not (start <= t < nxt):
                continue
            words = self.layouts[i]["words"]
            shown = [o for o in words if t >= (0.0 if o["w"]["t0"] < 0.25 else o["w"]["t0"] - 0.02)]
            if not shown: return
            cur = shown[-1]
            for o in shown:
                x, y, ww = o["x"], o["y"], o["ww"]
                is_cur = o is cur
                pop = 1.0 + (0.06 * (1 - eout(prog(t, o["w"]["t0"], 0.12))) if is_cur and o["w"]["t0"] >= 0.25 else 0.0)
                c.save(); c.translate(x + ww / 2, y - 24); c.scale(pop, pop); c.translate(-(x + ww / 2), -(y - 24))
                if is_cur:
                    r = skia.Rect.MakeLTRB(x - 12, y - 60, x + ww + 12, y + 16)
                    c.drawRect(r, paint(self.BLUE, 0.16))
                    c.drawRect(r, paint(self.BLUE, 1.0, stroke=3))
                    for hx, hy in ((r.left(), r.top()), (r.right(), r.top()), (r.left(), r.bottom()), (r.right(), r.bottom())):
                        hr = skia.Rect.MakeLTRB(hx - 7, hy - 7, hx + 7, hy + 7)
                        c.drawRect(hr, paint("#FFFFFF")); c.drawRect(hr, paint(self.BLUE, 1.0, stroke=2.5))
                c.drawString(o["w"]["w"], x, y + 3, CAP_FONT, paint("#000000", 0.45, blur=10))
                c.drawString(o["w"]["w"], x, y, CAP_FONT, paint("#FFFFFF" if is_cur else self.GREY))
                c.restore()
            return


# ================= STYLE BIBLE KIT (owner 2026-12-15: replicate the speedy_devv style 1:1, see STYLE_BIBLE.md) =================
TF_MED = skia.Typeface.MakeFromFile(FONT + "Inter-Medium.otf")
TF_SEMI = skia.Typeface.MakeFromFile(FONT + "Inter-SemiBold.otf")
SB_BLUE = "#3B82F6"; SB_GREY = "#9A9A9A"; SB_NAVY = "#1B2A55"; SB_PILL = "#1C1C1E"


class BibleCaptions:
    """Bible captions: top-centre (baseline ~y 350), max ~750 px wide, max 2 lines, word by word synced to the voice.
    The newest word is bold white; earlier words turn mid-grey (Medium); the PAYOFF word(s) of each phrase (script *keyword*)
    stay bold white inside a thin blue box (2-3 px, square corners, 8 px padding, navy fill) with 2 handle dots
    (top-left + bottom-right). Entry = soft fade + de-blur over 4 frames, no bounce; the very first word is crisp at 0.0 s.
    The phrase is replaced at the next phrase boundary. No keyword colours, no outline, no drop shadow."""
    SIZE = 82

    def __init__(self, phrases, dur, max_w=750, y0=350, end=None):
        self.P = phrases; self.dur = dur; self.max_w = max_w; self.y0 = y0; self.end = end if end is not None else dur
        self.fb = skia.Font(TF_BOLD, self.SIZE); self.fm = skia.Font(TF_MED, self.SIZE)
        for f in (self.fb, self.fm): f.setEdging(skia.Font.Edging.kSubpixelAntiAlias)
        self.sp = self.fb.measureText(" ") * 1.4
        self.layouts = [self.layout(p) for p in phrases]

    def layout(self, ph):
        lines, cur = [], []
        for w in ph["words"]:
            trial = cur + [w]
            wid = sum(self.fb.measureText(x["w"]) for x in trial) + self.sp * (len(trial) - 1)
            if cur and wid > self.max_w: lines.append(cur); cur = [w]
            else: cur = trial
        lines.append(cur)
        out = []
        for li, ln in enumerate(lines):                      # max 2 lines on screen: lines 3-4 form a second "page"
            page = li // 2
            wid = sum(self.fb.measureText(x["w"]) for x in ln) + self.sp * (len(ln) - 1)
            x = 540 - wid / 2
            for w in ln:
                ww = self.fb.measureText(w["w"]); out.append(dict(w=w, x=x, y=self.y0 + (li % 2) * 100, ww=ww, page=page)); x += ww + self.sp
        return dict(words=out)

    def draw(self, c, t):
        P = self.P
        for i, ph in enumerate(P):
            nxt = P[i + 1]["t0"] if i + 1 < len(P) else self.end
            start = 0.0 if i == 0 else ph["t0"] - 0.03
            if not (start <= t < nxt): continue
            words = self.layouts[i]["words"]
            shown = [o for o in words if t >= (0.0 if o["w"]["t0"] < 0.25 else o["w"]["t0"] - 0.03)]
            if not shown: return
            newest = shown[-1]
            shown = [o for o in shown if o.get("page", 0) == newest.get("page", 0)]
            groups, g = [], None                          # consecutive payoff words on one line share ONE box
            for o in shown:
                if o["w"]["kw"] and g is not None and g[-1]["y"] == o["y"]: g.append(o)
                elif o["w"]["kw"]: g = [o]; groups.append(g)
                else: g = None
            for g in groups:
                e = min(1.0 if o["w"]["t0"] < 0.25 else eout(prog(t, o["w"]["t0"] - 0.03, 4 / FPS)) for o in g[:1])
                r = skia.Rect.MakeLTRB(g[0]["x"] - 9, g[0]["y"] - 66, g[-1]["x"] + g[-1]["ww"] + 9, g[0]["y"] + 20)
                c.drawRect(r, paint(SB_NAVY, 0.62 * e)); c.drawRect(r, paint(SB_BLUE, e, stroke=3))
                for hx, hy in ((r.left(), r.top()), (r.right(), r.bottom())):
                    c.drawCircle(hx, hy, 6.5, paint("#FFFFFF", e)); c.drawCircle(hx, hy, 6.5, paint(SB_BLUE, e, stroke=2.5))
            for o in shown:
                w = o["w"]; x, y, ww = o["x"], o["y"], o["ww"]
                crisp = w["t0"] < 0.25
                e = 1.0 if crisp else eout(prog(t, w["t0"] - 0.03, 4 / FPS))
                blur = 6 * (1 - e)
                key = w["kw"]
                white = key or o is newest
                f = self.fb if white else self.fm
                c.drawString(w["w"], x, y + 2, f, paint("#000000", 0.4 * e, blur=10))      # soft separation on bright shots
                c.drawString(w["w"], x, y, f, paint("#FFFFFF" if white else SB_GREY, e, blur=blur if blur > 0.3 else None))
            return


class Mascot:
    """Channel mascot "Bolt" (howitworks/mascot/, our own design). schedule = [(t, pose), ...] (poses: idle present point
    shield stop wave thumbs wow). Slides up from below at the first scheduled time (0.45 s ease-out), switches pose with a
    small squash-pop, optional exit at `hide` (slides down). Drawn full-frame (the renders are framed bottom-centre, cropped
    at the waist, ~25 % of frame height). dx shifts it sideways (e.g. +260 to stand right of a fake-UI sheet)."""
    def __init__(self, schedule, hide=None, root=None):
        self.S = sorted(schedule); self.hide = hide
        self.root = root or os.path.join(os.path.dirname(os.path.abspath(__file__)), "mascot")
        self.cache = {}

    def img(self, pose, k):
        key = (pose, k)
        if key not in self.cache:
            if len(self.cache) > 12: self.cache.pop(next(iter(self.cache)))
            fp = os.path.join(self.root, pose, f"{k:04d}.webp")
            if not os.path.exists(fp): fp = fp[:-5] + ".png"
            self.cache[key] = skia.Image.open(fp)
        return self.cache[key]

    def draw(self, c, t, dx=0.0, a=1.0):
        if not self.S or t < self.S[0][0]: return
        cur = [p for p in self.S if p[0] <= t][-1]; t_in = self.S[0][0]
        up = eback(prog(t, t_in, 0.45), 1.2)
        if self.hide is not None: up *= 1 - eio(prog(t, self.hide, 0.35))
        if up <= 0: return
        k = int((t - cur[0]) * FPS) % 30
        pop = 1 + 0.06 * math.sin(math.pi * prog(t, cur[0], 0.18)) if cur[0] > t_in else 1.0
        im = self.img(cur[1], k)
        c.save(); c.translate(dx, (1 - up) * 560)
        c.translate(540, 1920); c.scale(pop, 2 - pop); c.translate(-540, -1920)
        p = skia.Paint(); p.setAlphaf(a)
        c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.CubicResampler.Mitchell()), p)
        c.restore()


def sb_pill(c, txt, x, y, a=1.0, size=40, mono=False, anchor="center"):
    """dark rounded pill label (#1C1C1E @ 80 %, white Inter Medium) — secondary on-object caption"""
    if a <= 0: return
    f = skia.Font(TF_MONO_M if mono else TF_MED, size); w = f.measureText(txt)
    x0 = x - w / 2 if anchor == "center" else (x if anchor == "left" else x - w)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 - 22, y - size * 0.95, x0 + w + 22, y + size * 0.45), 14, 14)
    c.drawRRect(r, paint(SB_PILL, 0.82 * a)); c.drawString(txt, x0, y, f, paint("#FFFFFF", a))


def sb_label(c, txt, px, py, lx, ly, a=1.0, size=34, sub=None, mono=False, pill=False):
    """bible leader-line label: 1-2 px white line from the part (px,py) to plain white text at (lx,ly); optional grey mono sub"""
    if a <= 0: return
    c.drawCircle(px, py, 5, paint("#FFFFFF", a))
    c.drawLine(px, py, lx, ly - size * 0.35, paint("#FFFFFF", 0.9 * a, stroke=2))
    f = skia.Font(TF_MONO_M if mono else TF_MED, size); w = f.measureText(txt)
    tx = lx + 12 if lx >= px else lx - 12 - w
    fsw = skia.Font(TF_MONO_M, size * 0.72).measureText(sub) if sub else 0
    tx = max(70, min(1010 - max(w, fsw), tx))                     # never clipped by the frame edge
    if pill:
        bw = max(w, fsw); bh = size * (1.75 if sub else 1.0)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(tx - 16, ly - size * 0.95, tx + bw + 16, ly - size * 0.95 + bh + size * 0.5), 12, 12), paint(SB_PILL, 0.82 * a))
    c.drawString(txt, tx, ly + 2, f, paint("#000000", 0.45 * a, blur=6))
    c.drawString(txt, tx, ly, f, paint("#FFFFFF", a))
    if sub:
        fs = skia.Font(TF_MONO_M, size * 0.72); c.drawString(sub, tx, ly + size * 1.0, fs, paint("#C4C4C4", a))


def sb_big_number(c, txt, x, y, u, size=170, colr="#E8E8E8", mono=False):
    if u <= 0: return
    f = skia.Font(TF_MONO if mono else TF_BLACK, size); w = f.measureText(txt)
    c.save(); c.translate(x, y); s = 0.92 + 0.08 * eout(clamp(u)); c.scale(s, s)
    c.drawString(txt, -w / 2, 0, f, paint(colr, clamp(u * 1.5))); c.restore()


def _react_icons(c, x, y, r):
    """emoji-row stand-ins (no colour emoji font in the cloud box): heart, flame, laughing, wow, clap-star, love-eyes"""
    def heart(cx, cy):
        p = skia.Path(); p.moveTo(cx, cy + r * 0.9); p.cubicTo(cx - r * 1.4, cy - r * 0.1, cx - r * 0.6, cy - r * 1.2, cx, cy - r * 0.35)
        p.cubicTo(cx + r * 0.6, cy - r * 1.2, cx + r * 1.4, cy - r * 0.1, cx, cy + r * 0.9); c.drawPath(p, paint("#FF3B5C"))
    def flame(cx, cy):
        p = skia.Path(); p.moveTo(cx, cy - r); p.cubicTo(cx + r, cy - r * 0.2, cx + r * 0.8, cy + r, cx, cy + r)
        p.cubicTo(cx - r * 0.8, cy + r, cx - r, cy - r * 0.2, cx, cy - r); c.drawPath(p, paint("#FF8A1F"))
        c.drawCircle(cx, cy + r * 0.35, r * 0.45, paint("#FFD23F"))
    def face(cx, cy, kind):
        c.drawCircle(cx, cy, r, paint("#FFC83D"))
        for ex in (-0.35, 0.35): c.drawCircle(cx + ex * r, cy - 0.25 * r, 0.12 * r, paint("#3A2A10"))
        if kind == "laugh": c.drawArc(skia.Rect.MakeLTRB(cx - 0.5 * r, cy - 0.1 * r, cx + 0.5 * r, cy + 0.6 * r), 0, 180, True, paint("#3A2A10"))
        else: c.drawCircle(cx, cy + 0.35 * r, 0.2 * r, paint("#3A2A10"))
    items = [heart, flame, lambda a_, b_: face(a_, b_, "laugh"), lambda a_, b_: face(a_, b_, "wow"), heart, flame]
    for k, fn in enumerate(items): fn(x + k * r * 2.9, y)


def ig_comment_sheet(c, t, t0, question, answer, user="mia.wonders", y_top=1010):
    """fake Instagram comments sheet sliding up over the lower part: title, reaction row, a pinned question comment,
    the viewer's reply typing letter by letter into the input bar, then the blue send arrow tapped and the reply posted.
    Returns the screen y of the sheet top (for placing the mascot)."""
    u = eout(prog(t, t0, 0.4))
    if u <= 0: return None
    y = lerp(H + 40, y_top, u)
    sheet = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, y, W, H + 60), 36, 36)
    c.drawRRect(sheet, paint("#000000", 0.5, blur=30)); c.drawRRect(sheet, paint("#262626"))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W / 2 - 40, y + 16, 80, 8), 4, 4), paint("#6B6B6B"))
    ft = skia.Font(TF_SEMI, 44); s_ = "Comments"; c.drawString(s_, W / 2 - ft.measureText(s_) / 2, y + 78, ft, paint("#FFFFFF"))
    c.drawLine(0, y + 108, W, y + 108, paint("#3A3A3A", 1, stroke=2))
    fu = skia.Font(TF_SEMI, 36); fx = skia.Font(TF_REG, 44)
    # pinned question (from the channel)
    cy = y + 175
    c.drawCircle(84, cy, 32, paint(SB_BLUE)); c.drawString("?", 74, cy + 13, skia.Font(TF_BLACK, 38), paint("#FFFFFF"))
    c.drawString("howitworks · Pinned", 136, cy - 12, fu, paint("#A8A8A8")); c.drawString(question, 136, cy + 32, fx, paint("#FFFFFF"))
    # typing the reply
    tt = t - t0 - 0.55; n = int(clamp(tt / 0.6) * len(answer))
    posted = tt > 0.95
    if posted:
        py = y + 300; pa = eout(prog(tt, 0.95, 0.25))
        c.drawCircle(84, py, 32, paint("#C13584", pa)); c.drawString(user, 136, py - 12, fu, paint("#A8A8A8", pa))
        c.drawString(answer, 136, py + 38, skia.Font(TF_SEMI, 48), paint("#FFFFFF", pa))
        hp = skia.Path(); hx, hy = 1000, py; hp.moveTo(hx, hy + 14); hp.cubicTo(hx - 26, hy - 4, hx - 10, hy - 24, hx, hy - 8)
        hp.cubicTo(hx + 10, hy - 24, hx + 26, hy - 4, hx, hy + 14); c.drawPath(hp, paint("#FF3B5C", pa))
    # reactions row + input bar
    ry = y + 430
    _react_icons(c, 96, ry, 26)
    bar = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(40, ry + 60, W - 40, ry + 150), 45, 45)
    c.drawRRect(bar, paint("#3A3A3A", 1, stroke=3))
    typed = "" if posted else answer[:n]
    c.drawString(typed if typed else "Add a comment...", 80, ry + 118, fx, paint("#FFFFFF" if typed else "#8E8E8E"))
    if not posted and typed and int(t * 2.5) % 2 == 0:
        cx_ = 80 + fx.measureText(typed) + 6; c.drawLine(cx_, ry + 82, cx_, ry + 126, paint("#FFFFFF", 1, stroke=3))
    sx, sy = W - 105, ry + 105; tap = prog(tt, 0.7, 0.25)
    c.drawCircle(sx, sy, 34 * (1 + 0.25 * math.sin(math.pi * tap)), paint(SB_BLUE if typed or posted else "#2A4A80"))
    ap = skia.Path(); ap.moveTo(sx - 14, sy + 12); ap.lineTo(sx + 16, sy); ap.lineTo(sx - 14, sy - 12); ap.lineTo(sx - 8, sy); ap.close()
    c.drawPath(ap, paint("#FFFFFF"))
    if 0 < tap < 1: c.drawCircle(sx, sy, 34 + 40 * tap, paint("#FFFFFF", 0.5 * (1 - tap), stroke=4))
    return y


def ig_share_sheet(c, t, t0, who, names=("sam", "lena.k", "dev_omar", "maya"), y_top=980):
    """fake Instagram share sheet: search bar, 4 friend avatars, the first gets ticked, blue "✓ Sent" button."""
    u = eout(prog(t, t0, 0.4))
    if u <= 0: return None
    y = lerp(H + 40, y_top, u)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, y, W, H + 60), 36, 36), paint("#262626"))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W / 2 - 40, y + 16, 80, 8), 4, 4), paint("#6B6B6B"))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(40, y + 50, W - 40, y + 120), 18, 18), paint("#3A3A3A"))
    fx = skia.Font(TF_REG, 34); c.drawString("Search", 80, y + 97, fx, paint("#8E8E8E"))
    fu = skia.Font(TF_MED, 30); tick = prog(t, t0 + 0.7, 0.2)
    for k, nm in enumerate(names):
        cx_ = 150 + k * 260; cy_ = y + 230
        c.drawCircle(cx_, cy_, 70, paint(["#5B8DEF", "#E86A92", "#F2A541", "#47B39C"][k]))
        c.drawString(nm, cx_ - fu.measureText(nm) / 2, cy_ + 115, fu, paint("#FFFFFF"))
        if k == 0 and tick > 0:
            c.drawCircle(cx_ + 50, cy_ + 50, 24 * eback(tick), paint(SB_BLUE))
    bt = prog(t, t0 + 1.0, 0.2); bx = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(60, y + 400, W - 60, y + 490), 16, 16)
    c.drawRRect(bx, paint(SB_BLUE))
    fb_ = skia.Font(TF_SEMI, 40); s_ = "✓ Sent" if bt > 0.5 else "Send"; c.drawString(s_, W / 2 - fb_.measureText(s_) / 2, y + 459, fb_, paint("#FFFFFF"))
    return y


# ---------------- post ----------------
rnd = random.Random(3)
DUST = [(rnd.random() * W, rnd.random() * H, rnd.random() * 2.5 + 1.5, rnd.random() * 6.28, rnd.random() * 6.28) for _ in range(16)]


def dust(c, t, light):
    for (x, y, r, p1, p2) in DUST:
        xx = (x + 30 * math.sin(t * 0.21 + p1) + t * 6) % W
        yy = (y + 40 * math.sin(t * 0.17 + p2) - t * 9) % H
        c.drawCircle(xx, yy, r, paint(INK if light else "#ffffff", (0.10 if light else 0.15) * (0.6 + 0.4 * math.sin(t + p1)), blur=1.2))


def wipe(c, t, t0, dur, accent, second):
    p = (t - t0) / dur
    if p <= 0 or p >= 1.6:
        return
    for colr, delay in ((accent, 0), (second, 0.18)):
        q = eio(clamp((p - delay) / 1.0))
        if q <= 0 or q >= 1:
            continue
        c.save(); c.translate(W / 2, H / 2); c.rotate(20)
        x = lerp(-3200, 3200, q)
        c.drawRect(skia.Rect.MakeXYWH(x - 900, -2400, 1800, 4800), paint(colr))
        c.restore()


def vignette(c, light):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=radial(W / 2, H / 2, 1150, [col("#000000", 0), col("#000000", 0.12 if light else 0.45)], [0.55, 1])))


GRAIN = None


def grain(c, t, path):
    global GRAIN
    if GRAIN is None:
        GRAIN = [skia.Image.open(f"{path}/grain{i}.png") for i in range(4)]
    gp = skia.Paint(); gp.setBlendMode(skia.BlendMode.kOverlay); gp.setAlphaf(0.10)
    c.drawImage(GRAIN[int(t * FPS) % 4], 0, 0, SAMP, gp)


# ---------------- premium toolkit (owner 2026-12-09: "hella outstanding quality") ----------------
class Seq:
    """A rendered PNG sequence (Blender hero shot: shot_x/0000.png ...) placed on the episode timeline.
    t0 = episode time of frame 0. draw() covers the frame (upscaled with mipmaps) with optional push-in zoom,
    colour grade and a crop rect in source pixels; loop=False holds the last frame."""
    def __init__(self, folder, t0, fps=FPS, loop=False):
        self.folder = folder; self.t0 = t0; self.fps = fps; self.loop = loop; self.cache = {}
        self.n = len([f for f in os.listdir(folder) if f[:4].isdigit() and f.endswith(".png")])

    def image(self, t):
        if self.n == 0: return None
        i = int(round((t - self.t0) * self.fps))
        i = i % self.n if self.loop else max(0, min(self.n - 1, i))
        if i not in self.cache:
            if len(self.cache) > 6: self.cache.pop(next(iter(self.cache)))
            self.cache[i] = skia.Image.open(f"{self.folder}/{i:04d}.png")
        return self.cache[i]

    def draw(self, c, t, zoom=1.0, cx=W / 2, cy=H / 2, src=None, alpha=1.0, sat=1.0, bright=1.0, tint=None):
        img = self.image(t)
        if img is None: return
        sw, sh = img.width(), img.height()
        src = src or skia.Rect.MakeWH(sw, sh)
        s = W / src.width()                                   # fit width
        c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-W / 2, -H / 2)
        p = skia.Paint(); p.setAlphaf(alpha)
        if sat != 1.0 or bright != 1.0 or tint:
            r_, g_, b_ = (0.2126, 0.7152, 0.0722); k = 1 - sat
            m = [r_ * k + sat, g_ * k, b_ * k, 0, 0,
                 r_ * k, g_ * k + sat, b_ * k, 0, 0,
                 r_ * k, g_ * k, b_ * k + sat, 0, 0,
                 0, 0, 0, 1, 0]
            for row in range(3):
                for col_ in range(3): m[row * 5 + col_] *= bright * (tint[row] if tint else 1)
            p.setColorFilter(skia.ColorFilters.Matrix(m))
        dst = skia.Rect.MakeXYWH(0, 0, W, src.height() * s)
        c.drawImageRect(img, src, dst, skia.SamplingOptions(skia.CubicResampler.Mitchell()), p)
        c.restore()


def motion_blur_frame(frame_fn, t, n=3, shutter=0.5):
    """temporal supersampling: average n sub-frames inside a half-frame shutter (real camera motion blur).
    Use in episode.py's render loop: arr = motion_blur_frame(frame, fi / FPS). n=1 disables (stills)."""
    import numpy as np
    if n <= 1: return frame_fn(t)
    acc = None
    for k in range(n):
        f = frame_fn(t + (k / (n - 1) - 0.5) * shutter / FPS).astype(np.float32)
        acc = f if acc is None else acc + f
    return (acc / n).astype(np.uint8)


def soft_shadow(c, cx, cy, rx, ry, a=0.55):
    """contact shadow under a drawn object (grounds it in space)"""
    c.drawOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry), paint("#000000", a, blur=ry * 0.9 + 6))


def light_sweep(c, path, t, t0, dur=0.6, w=120, a=0.5):
    """a specular highlight sweeping across a shape (premium 'shine' on reveals)"""
    u = prog(t, t0, dur)
    if u <= 0 or u >= 1: return
    b = path.getBounds(); x = lerp(b.left() - w * 2, b.right() + w, u)
    c.save(); c.clipPath(path, doAntiAlias=True)
    p = skia.Path(); p.moveTo(x, b.top()); p.lineTo(x + w, b.top()); p.lineTo(x + w - 260, b.bottom()); p.lineTo(x - 260, b.bottom()); p.close()
    c.drawPath(p, paint("#ffffff", a * math.sin(math.pi * u), blur=18))
    c.restore()
