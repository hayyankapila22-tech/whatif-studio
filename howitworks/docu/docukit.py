"""DOCU-COLLAGE kit — a Vox-INSPIRED explainer look (our own design; no Vox logo, name, fonts or music).

The look: warm newsprint/beige paper with grain + stains, halftone duotone photo cutouts with torn edges and tape,
serif headlines on "document" pages, yellow highlighter swipes behind key words, red marker underlines, thin
callout lines, charts and lines that draw themselves on, black/grey palette with yellow + red accents.
Motion: elements step at 12 poses/s (on twos), the camera drifts in slowly and smoothly, scene changes use a
blurred zoom ("push-through") transition. Grain flickers at 12 fps, soft vignette.

Reuses paperkit's timing (timeline), audio mix and render runner; only the frame look is different.
Usage: see episodes/d01_glow_sticks/episode.py
"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'paper'))
import paperkit as PK
from paperkit import skia, np, Image, ImageFilter, nd, W, H, FPS, clamp, prog, eo, eio, back, lerp, timeline, LIB, MUS
F = os.path.join(HERE, 'fonts')
SANS = skia.Typeface.MakeFromFile(os.path.join(F, 'LibreFranklin-ExtraBold.ttf'))
SANS_M = skia.Typeface.MakeFromFile(os.path.join(F, 'LibreFranklin-Medium.ttf'))
SERIF = skia.Typeface.MakeFromFile(os.path.join(F, 'PlayfairDisplay-Bold.ttf'))
SERIF_R = skia.Typeface.MakeFromFile(os.path.join(F, 'PlayfairDisplay-Regular.ttf'))
TYPE = skia.Typeface.MakeFromFile(os.path.join(F, 'SpecialElite-Regular.ttf'))
PAPER = (.945, .912, .84); INK = (.10, .10, .11); GREY = (.42, .41, .39); HI = (1.0, .87, .18); RED = (.86, .19, .16)
CARD = (.78, .66, .50)
def C(col, a=1.0): return skia.Color4f(col[0], col[1], col[2], a)
def paint(col, a=1.0, **kw):
    p = skia.Paint(Color=C(col, a), AntiAlias=True)
    for k, v in kw.items(): getattr(p, 'set' + k)(v)
    return p
def stroke(col, w, a=1.0, cap=True):
    p = skia.Paint(Color=C(col, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w)
    if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def step(t, fps=12): return math.floor(t * fps) / fps

# ---------------- textures ----------------
def _noise(h, w, scale, seed):
    r = np.random.default_rng(seed); n = r.random((h // scale + 2, w // scale + 2)).astype(np.float32)
    return np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
def paper_tex(col=PAPER, seed=0, stains=True):
    """newsprint: multi-scale mottling + fibres + a few coffee-ish stains, as a skia image"""
    k = ('docu_paper', col, seed, stains)
    if k in PK.__dict__.setdefault('_DCACHE', {}): return PK._DCACHE[k]
    h, w = H + 200, W + 200
    m = 0.55 * _noise(h, w, 240, seed) + 0.3 * _noise(h, w, 60, seed + 1) + 0.15 * _noise(h, w, 8, seed + 2)
    m = (m - m.mean()) * 0.09
    r = np.random.default_rng(seed + 3); fib = np.zeros((h, w), np.float32)
    for _ in range(900):
        x, y = r.integers(0, w), r.integers(0, h); L = r.integers(10, 40); a = r.uniform(0, math.pi)
        xs = (x + np.arange(L) * math.cos(a)).astype(int).clip(0, w - 1); ys = (y + np.arange(L) * math.sin(a)).astype(int).clip(0, h - 1)
        fib[ys, xs] -= r.uniform(0.03, 0.07)
    m += nd.gaussian_filter(fib, 0.6)
    if stains:
        yy, xx = np.mgrid[0:h, 0:w]
        for _ in range(2):
            cx, cy, R = r.integers(0, w), r.integers(0, h), r.integers(160, 300)
            d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / R
            ring = np.exp(-((d - 1) ** 2) / 0.003) * 0.022 + np.clip(1 - d, 0, 1) * 0.012
            m -= ring.astype(np.float32)
    img = np.clip(np.array(col, np.float32)[None, None, :] + m[..., None] * np.array([1, .95, .85], np.float32), 0, 1)
    arr = np.dstack([(img * 255).astype(np.uint8), np.full((h, w), 255, np.uint8)])
    PK._DCACHE[k] = PK._img(arr); return PK._DCACHE[k]
def grid_tex(seed=0):
    """engineering-paper grid on newsprint"""
    base = paper_tex(PAPER, seed)
    surf = skia.Surface(W + 200, H + 200); c = surf.getCanvas(); c.drawImage(base, 0, 0)
    for i in range(0, W + 200, 60):
        c.drawLine(i, 0, i, H + 200, stroke((.35, .5, .6), 2 if i % 300 else 3, .18, cap=False))
    for j in range(0, H + 200, 60):
        c.drawLine(0, j, W + 200, j, stroke((.35, .5, .6), 2 if j % 300 else 3, .18, cap=False))
    return surf.makeImageSnapshot()
GRAINS = None
def grains():
    global GRAINS
    if GRAINS is None:
        GRAINS = []
        for s in range(6):
            r = np.random.default_rng(100 + s); g = (r.normal(128, 40, (H // 2, W // 2))).clip(0, 255).astype(np.uint8)
            dust = np.zeros_like(g)
            for _ in range(25): y, x = r.integers(0, H // 2), r.integers(0, W // 2); dust[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = 1
            g[dust > 0] = 30
            im = Image.fromarray(g).resize((W, H), Image.BILINEAR).convert('RGBA'); GRAINS.append(PK._img(np.asarray(im)))
    return GRAINS
VIG = None
def vignette():
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2)
        a = (np.clip(d - 0.55, 0, 1) ** 1.6 * 200).clip(0, 160).astype(np.uint8)
        VIG = PK._img(np.dstack([np.full((H, W, 3), 20, np.uint8), a]))
    return VIG

# ---------------- halftone photo cutouts ----------------
_HT = {}
def halftone(name, maxd=600, tint=None, cell=7, edge=18, seed=0):
    """library/<name>.png -> duotone halftone cutout on a torn newsprint backing. tint=(r,g,b) colours the dots' mid-tones."""
    k = (name, maxd, tint, cell, edge)
    if k in _HT: return _HT[k]
    im = Image.open(os.path.join(LIB, name + '.png')).convert('RGBA'); im = im.crop(im.getbbox())
    sc = maxd / max(im.size); im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    a = np.asarray(im)[..., 3].astype(np.float32) / 255
    g = np.asarray(im.convert('L'), np.float32) / 255
    g = np.clip((g - 0.5) * 1.25 + 0.55, 0, 1)                          # punchier contrast
    h, w = g.shape
    # rotated (15 deg) dot screen
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); th = math.radians(15)
    u = (xx * math.cos(th) + yy * math.sin(th)) / cell; v = (-xx * math.sin(th) + yy * math.cos(th)) / cell
    d = np.sqrt((u - np.round(u)) ** 2 + (v - np.round(v)) ** 2)       # 0 at dot centre .. ~0.7
    dark = 1 - nd.gaussian_filter(g, cell * 0.35)
    ink = np.clip((dark * 0.62 - d) * 6 + 0.5, 0, 1)                    # dot coverage grows with darkness
    paper = np.array(PAPER, np.float32) * 1.03
    inkc = np.array(INK, np.float32) if tint is None else np.array(tint, np.float32) * 0.55
    rgb = paper[None, None] * (1 - ink[..., None]) + inkc[None, None] * ink[..., None]
    if tint is not None:   # light colour wash under the dots
        rgb = rgb * (1 - 0.35 * a[..., None]) + np.array(tint, np.float32)[None, None] * 0.35 * a[..., None]
    pad = edge + 10; H2, W2 = h + 2 * pad, w + 2 * pad
    A = np.zeros((H2, W2), np.float32); A[pad:pad + h, pad:pad + w] = a
    rng = np.random.default_rng(abs(hash(name)) % 999 + seed)
    back_m = nd.binary_dilation(A > 0.3, iterations=edge)
    rough = nd.gaussian_filter(rng.random((H2, W2)).astype(np.float32), 2.0)
    back_m = nd.binary_erosion(back_m, iterations=3) | (nd.binary_dilation(A > .3, iterations=edge - 6) & True)
    back_m = back_m & (rough > 0.47) | nd.binary_dilation(A > .3, iterations=edge - 8)
    back_m = nd.binary_fill_holes(back_m)
    out = np.zeros((H2, W2, 4), np.float32)
    bp = np.array([.96, .945, .9], np.float32) + (nd.gaussian_filter(rng.random((H2, W2)), 1)[..., None] - .5) * 0.05
    out[..., :3] = bp; out[..., 3] = back_m
    sub = out[pad:pad + h, pad:pad + w]; sub[..., :3] = sub[..., :3] * (1 - a[..., None]) + rgb * a[..., None]
    sh = np.zeros((H2, W2, 4), np.uint8); sh[..., 3] = (back_m * 255).astype(np.uint8)
    arr = (out.clip(0, 1) * 255).astype(np.uint8)
    _HT[k] = (PK._img(arr), PK._img(sh), W2, H2); return _HT[k]
def photo(c, name, x, y, s=1.0, rot=0, k=1.0, maxd=600, tint=None, tape=True, seed=0):
    """halftone cutout dropped into place (stepped), soft shadow, optional tape strip"""
    if k <= 0: return
    img, sh, w, h = halftone(name, maxd, tint)
    kk = eo(min(1, k)); dy = (1 - kk) * -60; s2 = s * lerp(1.08, 1.0, kk)
    c.save(); c.translate(x, y + dy); c.rotate(rot); c.scale(s2, s2); c.translate(-w / 2, -h / 2)
    c.save(); c.translate(10, 16)
    c.drawImage(sh, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(ImageFilter=skia.ImageFilters.Blur(10, 10), Alphaf=0.35 * min(1, k * 2))); c.restore()
    c.drawImage(img, 0, 0, skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint(Alphaf=min(1, k * 3)))
    if tape and k >= 1: tape_strip(c, w / 2, 8, 150, -4 + (seed % 3 - 1) * 5)
    c.restore()
def tape_strip(c, x, y, L, rot):
    c.save(); c.translate(x, y); c.rotate(rot); r = random.Random(int(x * 7 + y))
    p = skia.Path(); p.moveTo(-L / 2, -22)
    for i in range(6): p.lineTo(-L / 2 + i * L / 5, -22 + r.uniform(-2, 2))
    p.lineTo(L / 2 + r.uniform(-4, 4), 0)
    for i in range(6): p.lineTo(L / 2 - i * L / 5, 22 + r.uniform(-2, 2))
    p.lineTo(-L / 2 + r.uniform(-4, 4), 0); p.close()
    c.drawPath(p, paint((.93, .9, .78), .78)); c.drawPath(p, stroke((.7, .66, .55), 1.5, .5)); c.restore()

# ---------------- type ----------------
def font(tf, size): f = skia.Font(tf, size); f.setEdging(skia.Font.Edging.kAntiAlias); return f
def text(c, s, x, y, size, tf=None, col=INK, a=1.0, align='c'):
    f = font(tf or SANS, size); w = f.measureText(s)
    xx = x - w / 2 if align == 'c' else (x - w if align == 'r' else x)
    c.drawString(s, xx, y, f, paint(col, a)); return w
def fit(s, size, tf, maxw):
    f = font(tf, size); w = f.measureText(s)
    return size * min(1, maxw / w) if w > 0 else size
def highlight(c, x0, y0, x1, y1, k, col=HI, seed=0):
    """marker swipe from x0 to x1 (rough ends), drawn with Multiply so the text stays black"""
    if k <= 0: return
    r = random.Random(seed); xe = lerp(x0, x1, eo(min(1, k)))
    p = skia.Path(); p.moveTo(x0 + r.uniform(-6, 0), y0 + r.uniform(0, 6))
    n = max(2, int((xe - x0) / 40))
    for i in range(1, n + 1): p.lineTo(x0 + (xe - x0) * i / n, y0 + r.uniform(-3, 3))
    p.lineTo(xe + r.uniform(0, 8), (y0 + y1) / 2);
    for i in range(n, -1, -1): p.lineTo(x0 + (xe - x0) * i / n, y1 + r.uniform(-3, 3))
    p.close()
    pt = paint(col, .9); pt.setBlendMode(skia.BlendMode.kMultiply); c.drawPath(p, pt)
def hl_text(c, words, x, y, size, k_hl, tf=None, hl=(), seed=0, col=INK, align='c'):
    """a line of words; words whose index is in hl get a highlighter swipe (progress k_hl)"""
    tf = tf or SERIF; size = fit(' '.join(words), size, tf, 900); f = font(tf, size); sp = f.measureText(' ')
    ws = [f.measureText(w) for w in words]; tot = sum(ws) + sp * (len(words) - 1)
    xx = x - tot / 2 if align == 'c' else x; cap = f.getMetrics().fCapHeight; pos = []
    for w, wd in zip(words, ws): pos.append((xx, wd)); xx += wd + sp
    for i in hl:
        if i < len(pos): highlight(c, pos[i][0] - 10, y - cap - 16, pos[i][0] + pos[i][1] + 10, y + 14, k_hl, seed=seed + i)
    for (px, _), w in zip(pos, words): c.drawString(w, px, y, f, paint(col))
    return pos
def underline(c, x0, x1, y, k, col=RED, w=10, seed=0):
    """hand-drawn marker underline that draws on"""
    if k <= 0: return
    r = random.Random(seed); p = skia.Path(); p.moveTo(x0, y)
    for i in range(1, 9): p.lineTo(x0 + (x1 - x0) * i / 8, y + r.uniform(-5, 5) + math.sin(i) * 3)
    drawon(c, p, k, stroke(col, w))
def drawon(c, path, k, pnt):
    """draw the first k (0..1) of a path"""
    if k <= 0: return
    if k >= 1: c.drawPath(path, pnt); return
    meas = skia.PathMeasure(path, False); out = skia.Path(); L = 0; segs = []
    while True:
        segs.append(meas.getLength())
        if not meas.nextContour(): break
    tot = sum(segs); want = tot * k; meas = skia.PathMeasure(path, False)
    for sl in segs:
        take = min(sl, want)
        if take > 0: meas.getSegment(0, take, out, True)
        want -= take
        if not meas.nextContour() or want <= 0: break
    c.drawPath(out, pnt)
def callout(c, x0, y0, x1, y1, label, k, size=40, side='r', col=INK):
    """dot on the object + thin line + label at the end"""
    if k <= 0: return
    c.drawCircle(x0, y0, 9 * min(1, k * 3), paint(col))
    p = skia.Path(); p.moveTo(x0, y0); p.lineTo(x1, y1)
    drawon(c, p, min(1, k * 1.6), stroke(col, 4))
    if k > 0.6:
        f = font(SANS, size); w = f.measureText(label); a = min(1, (k - .6) * 4)
        tx = x1 + 14 if side == 'r' else x1 - 14 - w
        c.drawRect(skia.Rect(tx - 10, y1 - size * .78, tx + w + 10, y1 + size * .28), paint(PAPER, .92 * a))
        c.drawString(label, tx, y1 + size * .02, f, paint(col, a))
def kicker(c, s, x, y, k=1):
    """small yellow tab (series label)"""
    if k <= 0: return
    f = font(SANS, 40); w = f.measureText(s)
    c.drawRect(skia.Rect(x, y - 44, x + (w + 36) * eo(min(1, k)), y + 14), paint(HI))
    if k > .5: c.drawString(s, x + 18, y, f, paint(INK))
def headline(c, s, x, y, size, k, tf=None, col=INK, maxw=920):
    """headline that types on word by word (stepped)"""
    if k <= 0: return
    words = s.split(' '); n = max(1, math.ceil(len(words) * min(1, k)))
    size = fit(s, size, tf or SERIF, maxw)
    text(c, ' '.join(words[:n]), x, y, size, tf or SERIF, col, align='c') if n == len(words) else \
        text(c, ' '.join(words[:n]), x - font(tf or SERIF, size).measureText(s) / 2, y, size, tf or SERIF, col, align='l')
def doc_page(c, x, y, w, h, rot, k, title='', lines=12, seed=0):
    """a newspaper/document page: serif title + grey body lines"""
    if k <= 0: return
    c.save(); c.translate(x, y + (1 - eo(min(1, k))) * 80); c.rotate(rot)
    c.drawRect(skia.Rect(-w / 2 + 12, -h / 2 + 18, w / 2 + 12, h / 2 + 18), paint((0, 0, 0), .25, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12)))
    c.drawRect(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), paint((.965, .95, .91)))
    r = random.Random(seed)
    if title: text(c, title, -w / 2 + 40, -h / 2 + 90, 54, SERIF, INK, align='l')
    c.drawLine(-w / 2 + 40, -h / 2 + 120, w / 2 - 40, -h / 2 + 120, stroke(INK, 3, cap=False))
    for i in range(lines):
        yy = -h / 2 + 170 + i * 46
        if yy > h / 2 - 40: break
        L = (w - 80) * (r.uniform(.75, 1) if i % 5 != 4 else r.uniform(.3, .6))
        c.drawRect(skia.Rect(-w / 2 + 40, yy, -w / 2 + 40 + L, yy + 14), paint(GREY, .45))
    c.restore()

# ---------------- the kit ----------------
class Docu(PK.Kit):
    """paperkit.Kit with the docu-collage frame: per-scene background, slow smooth push-in, blurred zoom transition,
    12 fps stepped element motion, flickering grain + vignette."""
    def __init__(s, starts, dur, backs, voice_files, music='timeless', kicker_text='HOW IT WORKS'):
        PK.Kit.__init__(s, starts, dur, ['navy'], voice_files=voice_files, music=music)
        s.BG = backs; s.kick = kicker_text
    def frame(s, c, t, scene):
        f = PK.Frame(t, s); f.tq = step(t); f.r = random.Random(int(f.tq * 12))
        f.jx = f.jy = 0; f.jr = f.r.uniform(-.25, .25)
        b = max(i for i in range(len(s.B)) if t >= s.B[i]); f.beat = b
        b0 = s.B[b]; b1 = s.B[b + 1] if b + 1 < len(s.B) else s.DUR
        u = (t - b0) / max(.1, b1 - b0)
        zoom = 1.0 + 0.06 * eio(u)                              # slow smooth push-in over the whole scene
        tin = clamp((t - b0) / 0.28) if b > 0 else 1            # incoming: from 1.18 -> 1, blur 22 -> 0
        tout = clamp((t - (b1 - 0.22)) / 0.22) if b + 1 < len(s.B) else 0
        zoom *= lerp(1.18, 1.0, eo(tin)) * lerp(1.0, 1.35, tout ** 2)
        blur = 22 * (1 - eo(tin)) + 26 * tout ** 2
        if blur > 0.5: c.saveLayer(paint=skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur, blur)))
        else: c.save()
        c.translate(W / 2, H / 2); c.scale(zoom, zoom); c.translate(-W / 2, -H / 2)
        c.drawImage(s.BG[b], -100, -100)
        scene(c, t, f)
        c.restore()
        if s.kick: kicker(c, s.kick, 60, 318, 1)
        c.drawImage(vignette(), 0, 0)
        c.drawImage(grains()[int(f.tq * 12) % 6], 0, 0, skia.SamplingOptions(), skia.Paint(BlendMode=skia.BlendMode.kOverlay, Alphaf=0.16))
