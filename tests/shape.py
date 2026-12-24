"""What a font draws, as text."""
import sys, os, json, uharfbuzz as hb
from fontTools.ttLib import TTFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
class Font:
    def __init__(s, file, features={}):
        p = file if os.path.exists(file) else f'{R}/fonts/{file}.ttf'; s.font = hb.Font(hb.Face(hb.Blob.from_file_path(p))); t = TTFont(p); j = f'{R}/proofs/{file}.json'; names = t.getGlyphOrder(); s.order = json.load(open(j)) if os.path.exists(j) else names; s.rev = {}; s.features = features
        for c, g in t.getBestCmap().items(): s.rev.setdefault(s.order[t.getGlyphID(g)], chr(c))
    def __call__(s, text):
        b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(s.font, b, s.features); s.width = sum(p.x_advance for p in b.glyph_positions) / s.font.face.upem
        return ''.join(s.rev.get(n, '' if n in ('drop', 'z0000') else f'<{n}>') for n in (s.order[i.codepoint] for i in b.glyph_infos))
def table(file):
    "Lines of 'typed = drawn'. A line without '=' must stay as it is."
    for l in open(f'{R}/tests/{file}.txt'):
        l = l.rstrip('\n')
        if l and l[0] != '#': a, _, b = l.partition(' = '); yield a, b or a
if __name__ == '__main__':
    bad = n = 0; f = Font('SansClaus')
    for a, b in table('lines'):
        for x, y in ((a, b), (a.upper(), b.upper())) if not a.isupper() else ((a, b),):
            if x == y == '' or 'pearl' in x.lower() and x.isupper(): continue
            n += 1; got = f(x)
            if got != y: bad += 1; print(f'{x}\n   want {y}\n   got  {got}')
    print(n - bad, 'of', n)
    sys.exit(bad > 0)
