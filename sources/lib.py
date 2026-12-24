"""Katagami letters at one weight, word edges, and words in three cases."""
import os, sys, json
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib.tables._g_l_y_f import Glyph
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LET = 'abcdefghijklmnopqrstuvwxyz'
CHARS = [*range(32, 127), *range(0xA1, 0x180), *map(ord, '‘’‚“”„–—…•€™‹›′″−×÷')]
def base_font(family, wght):
    "The letters are kept beside this file. Without them, they are cut again from a Katagami checkout."
    p = f'{ROOT}/sources/Katagami{family}{wght}.ttf'
    if not os.path.exists(p):
        f = instantiateVariableFont(TTFont(os.path.expanduser(f'~/repos/Katagami/fonts/{family.lower()}/Katagami{family}[wght].ttf')), {'wght': wght})
        o = subset.Options(); o.layout_features = ['kern']; o.name_IDs = ['*']; o.notdef_outline = True; s = subset.Subsetter(o); s.populate(unicodes=CHARS); s.subset(f); f.save(p)
    f = TTFont(p)
    for t in f['cmap'].tables:
        if t.isUnicode(): t.cmap[0x202F] = t.cmap[0xA0] = t.cmap[32]; t.cmap[0x2011] = t.cmap[45]      # WebKit redraws a typed space at full width, so a page sends these unbreakable forms
    return f
class Words:
    """Letters know their place in a word: a.i starts one, a.f ends one, a.o stands alone. A rule can then name a whole word, and 'color' never fires inside 'Colorado'."""
    def __init__(s, font):
        s.cm = font.getBestCmap(); s.letters = [s.cm[c] for c in s.cm if chr(c).isalpha()]; s.letters = list(dict.fromkeys(s.letters)); s.extra = [f'{g}.{k}' for k in 'ifo' for g in s.letters]
    def g(s, ch): return s.cm[ord(ch)]
    def spell(s, text):
        "The glyphs of a text, with its word edges."
        out = []
        for i, ch in enumerate(text):
            a, b = i > 0 and text[i-1].isalpha(), i + 1 < len(text) and text[i+1].isalpha(); n = s.g(ch); out.append(n if not ch.isalpha() or (a and b) else n + ('.i' if b else '.f' if a else '.o'))
        return out
    def fea(s):
        L = ' '.join(s.letters); k = lambda x: ' '.join(f'{g}.{x}' for g in s.letters)
        return f'@L = [{L}]; @Li = [{k("i")}]; @Lf = [{k("f")}]; @Lo = [{k("o")}]; @Ls = [@L @Li];\n' + ''.join(f'lookup to_{x} {{ sub @L by @L{x}; }} to_{x};\n' for x in 'ifo')
def cases(w):
    "lower, First word only, Each Word, ALL. Forms that look alike appear once."
    out = {'l': w, 't': w[:1].upper() + w[1:], 'T': ' '.join(x[:1].upper() + x[1:] for x in w.split(' ')), 'u': w.upper()}
    if out['T'] == out['t']: del out['T']
    if out['u'] == out['t']: del out['u']
    return out
def finish(font, fea, new, name, file, widths={}):
    order = font.getGlyphOrder(); font.setGlyphOrder(order + new)
    for g in new: font['glyf'][g] = Glyph(); font['hmtx'][g] = (0, 0)
    for t in ('GDEF', 'GSUB'):
        if t in font: del font[t]
    open(f'{ROOT}/proofs/{file}.fea', 'w').write(fea); addOpenTypeFeaturesFromString(font, fea, tables=['GSUB', 'GDEF'])
    ids = {1: name, 3: file, 4: name, 6: file + '-Regular', 16: name, 5: 'Version 1.0'}
    font['name'].names = [r for r in font['name'].names if r.nameID in (0, 1, 2, 3, 4, 5, 6, 13, 14)]
    for r in font['name'].names:
        if r.nameID in ids: r.string = ids[r.nameID]
        if r.nameID == 2: r.string = 'Regular'
    font['OS/2'].fsSelection = font['OS/2'].fsSelection & ~0x21 | 0x40; font['head'].macStyle = 0; font['OS/2'].usWeightClass = 400
def save(font, file):
    os.makedirs(f'{ROOT}/proofs', exist_ok=True); json.dump(font.getGlyphOrder(), open(f'{ROOT}/proofs/{file}.json', 'w'))
    font.save(f'{ROOT}/fonts/{file}.ttf'); font['post'].formatType = 3.0; font.flavor = 'woff2'; font.save(f'{ROOT}/fonts/{file}.woff2')
    print(file, len(font.getGlyphOrder()), 'glyphs', len(font['GSUB'].table.LookupList.Lookup), 'lookups', os.path.getsize(f'{ROOT}/fonts/{file}.ttf') // 1024, 'KB ttf', os.path.getsize(f'{ROOT}/fonts/{file}.woff2') // 1024, 'KB woff2')
