"""Snow on every letter. It lands on whatever faces the sky, so it is worked out from the outline and never drawn by hand."""
import math, zlib
import pathops
from fontTools.pens.basePen import BasePen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL
STEP = 8
class Flat(BasePen):
    "Collects an outline as straight segments."
    def __init__(s): super().__init__(None); s.segs = []
    def _moveTo(s, p): s.at = s.start = p
    def _lineTo(s, p): s.segs.append((s.at, p)); s.at = p
    def _qCurveToOne(s, c, q):
        p = s.at
        for k in range(1, 13): t = k / 12; s._lineTo(tuple((1-t)**2 * p[j] + 2*t*(1-t) * c[j] + t*t * q[j] for j in (0, 1)))
    def _closePath(s): s._lineTo(s.start)
def edges(font, name):
    gs = font.getGlyphSet(); path = pathops.Path(); gs[name].draw(path.getPen(glyphSet=gs)); path.simplify(); pen = Flat(); path.draw(pen); return pen.segs
def skyline(segs):
    "For each x: the highest ink, and how thick it is there."
    xs = [p[0] for s in segs for p in s]; out = {}
    for i in range(int(min(xs) // STEP), int(max(xs) // STEP) + 1):
        x = i * STEP + STEP / 2 + .013; hits = sorted((a[1] + (x - a[0]) / (b[0] - a[0]) * (b[1] - a[1]) for a, b in segs if (a[0] - x) * (b[0] - x) < 0), reverse=True)
        if len(hits) > 1: out[i] = (hits[0], hits[0] - hits[1])
    return out
def drifts(sky, steep=1.3):
    runs, run = [], []
    for i in sorted(sky):
        if run and (i != run[-1] + 1 or abs(sky[i][0] - sky[run[-1]][0]) > STEP * steep): runs.append(run); run = []
        run.append(i)
    return [r for r in runs + [run] if len(r) * STEP >= 100]
def blob(run, sky, seed, grow=0, drop=0):
    "One drift: a soft top, round drips below, round ends. grow and drop make the shade that sits behind it."
    x0, x1 = run[0] * STEP - 16 - grow, run[-1] * STEP + STEP + 16 + grow; w = x1 - x0; r = min(120, w / 2); top = 84 * min(1, .5 + w / 600); rnd = lambda k: (zlib.crc32(f'{seed}{k}'.encode()) % 997) / 997
    def T(x): v = [sky[min(max(int(x // STEP) + d, run[0]), run[-1])][0] for d in range(-5, 6)]; return sum(v) / 11
    core = (run[-1] - run[0]) * STEP; drips = max(1, round(core / 200)); turn = rnd(1) * 6.28; sway = rnd(2) * 6.28
    up, down, n = [], [], max(6, round(w / 34))
    for k in range(n + 1):
        x = x0 + w * k / n; t = min(x - x0, x1 - x) / r; e = math.sqrt(max(0, 1 - (1 - min(1, t)) ** 2)); y, thick = T(x), sky[min(max(int(x // STEP), run[0]), run[-1])][1]
        up.append((x, y + 4 + grow + top * e * (1 + .1 * math.sin(sway + x / 60))))
        wave = .5 - .5 * math.cos(turn * (drips > 1) + (x - run[0] * STEP) / core * 6.28 * drips); tall = .55 + .45 * math.sin(sway + x / 130)
        d = min(44 + 135 * wave ** 1.4 * tall, thick * .7 if thick > 60 else 44); down.append((x, y - d * e - drop * min(1, t * 2 + .3) + 4 * (1 - e)))
    return up + down[::-1]
def spline(pen, pts):
    "A closed B-spline: every point is a control point, as TrueType allows."
    pen.qCurveTo(*[(round(x), round(y)) for x, y in pts], None); pen.closePath()
def fall(font):
    glyphs = [g for g in dict.fromkeys(font.getBestCmap().values()) if font['glyf'][g].numberOfContours]; layers, new = {}, {}
    for g in glyphs:
        segs = edges(font, g)
        if not segs: continue
        sky = skyline(segs); runs = drifts(sky)
        if not runs: continue
        for kind, size in (('snow', (0, 0)), ('shade', (13, 34))):
            pen = TTGlyphPen(None)
            for k, r in enumerate(runs): spline(pen, blob(r, sky, f'{g}{k}', *size))
            new[f'{g}.{kind}'] = pen.glyph()
        layers[g] = [(g, 0xFFFF), (g + '.shade', 1), (g + '.snow', 0)]
    order = font.getGlyphOrder(); font.setGlyphOrder(order + sorted(new, key=lambda n: n.endswith('shade')))
    for n, gl in new.items(): font['glyf'][n] = gl; font['hmtx'][n] = (0, 0)
    for n in sorted(new, key=lambda n: n.endswith('shade')): gl = font['glyf'][n]; gl.recalcBounds(font['glyf']); font['hmtx'][n] = (font['hmtx'][n.rsplit('.', 1)[0]][0], gl.xMin)
    font['COLR'] = buildCOLR(layers, version=0, glyphMap=font.getReverseGlyphMap()); font['CPAL'] = buildCPAL([[(1, 1, 1, 1), (.70, .82, .95, 1)]])
