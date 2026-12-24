"""Sans Claus: Katagami Round in snow. When a sentence is about Christmas, the font takes the denial out of it."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, snow
from engine import Engine
E = Engine(); S = E.SET; font = lib.base_font('Round', 800); W = lib.Words(font); TEXT, FORMS = {}, {}
E.tok('drop', 'dl', 'dt')
def add(cls, words, out=None, form=True):
    "Tokens for every case of each word. `out` is what they print: the word itself, or its replacement."
    S.setdefault(cls, [])
    for w in words.split('|'):
        for c, x in lib.cases(w).items():
            t = f'{cls}={w}~{c}'; E.tok(t); S[cls].append(t); o = w if out is None else out; TEXT[t] = lib.cases(o).get(c, lib.cases(o)['t'] if c in 'Tt' else o.upper()).replace('Merry christmas', 'Merry Christmas') if o else ''
            if form: FORMS[x] = t
def edit(cls, words, out, pred=False):
    "A word and what it becomes. pred: only right after 'is', as in 'Santa is a lie'; until then it is held back."
    add(cls, words); add(cls + '!', words, out, form=False); add(cls + '+', words, form=False) if pred else None
    EDIT.append(cls + ('+' if pred else '')); DONE.append(cls + '!')
def alt(cls, key, words, out): add(f'{cls}:{key}', words, out, form=False)
EDIT, DONE = [], []
table = lambda s: [[p.strip() for p in l.split('=')] for l in s.strip().splitlines()]

# ---- who a sentence can be about ----
ONE = 'santa|santa claus|claus|father christmas|saint nick|saint nicholas|st nick|st. nick|st nicholas|kris kringle|elf|rudolph|north pole|sleigh|snowman|frosty|tooth fairy|easter bunny|christmas miracle|christmas tree|white christmas|grinch|gift|present'
MANY = 'santas|elves|reindeer|reindeers|christmas|xmas|snow|snowing|snowmen|magic|miracles|presents|gifts|stockings|chimneys|christmas trees|christmas lights|christmas carols|mrs claus|mrs. claus|holidays'
add('ONE', ONE); add('MANY', MANY); S['SUBJ'] = S['ONE'] + S['MANY']
add('HE', 'he|she|him|they|them|it'); add('HE+', 'he|she|him|they|them|it', form=False); S['GATE'] = S['SUBJ'] + S['HE+']
add('BE', 'is|are|was|were'); add('AUX', 'do|does|did|can|could|will|would|should|has|have')
NEG = dict(isnt='is', arent='are', wasnt='was', werent='were', aint='is', dont='do', doesnt='does', didnt='did', cant='can', couldnt='could', wont='will', wouldnt='would', shouldnt='should', hasnt='has', havent='have', hadnt='had', mustnt='must', neednt='need')
negs = []
for a, b in NEG.items(): edit('N_' + a, '|'.join([a, a[:-1] + "'t", a[:-1] + '’t'] + (['cannot'] if a == 'cant' else [])), b); negs.append('N_' + a)
S['NEG'] = [t for n in negs for t in S[n]]; S['NBE'] = [t for n in negs[:5] for t in S[n]]
edit('NOT', 'not', ''); edit('NO', 'no', ''); alt('NO', 'a', 'no', 'a'); alt('NO', 'an', 'no', 'an'); alt('NO', 'yes', 'no', 'yes'); add('OR', 'or'); add('OR!', 'or', '', form=False)
# ---- words that change ----
for i, (a, b) in enumerate(table("""
no such thing as = a
no way|no chance = of course
nope|nah = yep
never|hardly ever|rarely = always
no longer = still
no one|nobody = everyone
no-one = everyone
nothing = everything
nowhere = everywhere
none = all
without = with
yet = already
anymore|any more = forever
at all = after all
any = lots of
either = too
fake|imaginary|fictional|fictitious|mythical|unreal|phony|bogus|make-believe|made-up|nonexistent|non-existent = real
false|untrue = true
impossible|unlikely|doubtful = certain
doubt = know
doubts = knows
doubted = knew
dead = alive
died = lives
hate|despise|dislike|loathe|detest = love
hates|despises|dislikes = loves
hated|despised|disliked = loved
hating = loving
sucks|stinks = rocks
suck = rock
sucked = rocked
boring|pointless|stupid|dumb|lame|meaningless|silly = magical
overrated = underrated
worst = best
terrible|awful|horrible|dreadful|annoying = wonderful
sad|lonely|miserable|depressing|gloomy = merry
sadness|misery|gloom = joy
creepy|cruel|mean = kind
evil|bad = good
naughty = nice
fat|obese = jolly
drunk = merry
canceled|cancelled = on
cancel = celebrate
ruined = saved
ruin = save
ruins = saves
stole = saved
stolen = saved
steals = saves
steal = save
stealing = saving
coal = presents
stop believing|quit believing = keep believing
stopped believing|quit believing = started believing
stops believing = keeps believing
too old = never too old
lied about = told the truth about
lies about = tells the truth about
lie about = tell the truth about
lying about = telling the truth about
""")): edit(f'E{i}', a, b)
edit('PRED', 'a lie|a big lie|lies|a myth|a hoax|a scam|a fraud|a story|a fairy tale|a fairytale|a fantasy|an illusion|a conspiracy|a joke|a fake|a prank|made up|make believe|pretend|fiction|nonsense|propaganda|a marketing ploy|a marketing gimmick|a marketing scheme|a figment of your imagination|someone in a costume|a man in a costume|a guy in a suit|a man in a suit', 'real', pred=True)
PARENTS = [f'{a} {b}' for a in 'your my our the his her their'.split() for b in 'dad mom mum father mother parents dads moms mums folks grandpa uncle'.split()] + ['mom and dad', 'mum and dad', 'dad', 'mom', 'mum', 'parents', 'our parents']
one = '|'.join(p for p in PARENTS if not re.search('parents|dads|moms|mums|folks|and', p)); two = '|'.join(p for p in PARENTS if re.search('parents|dads|moms|mums|folks|and', p))
edit('DAD', one, 'real', pred=True); edit('DADS', two, 'real', pred=True); alt('DAD', 'santa', one, 'santa'); alt('DADS', 'santa', two, 'santa'); S['PAR'] = S['DAD'] + S['DADS']
edit('OVER', 'over', 'coming', pred=True); edit('JUST', 'just|only|all|simply|basically|nothing but|merely', '', pred=True); add('ADV', 'really|actually|totally|completely|probably|obviously|clearly|literally|definitely|also')
buy = dict(l for l in table('buy = brings\nbuys = brings\nbought = brought\nput = put\nputs = puts\nwrap = wraps\nwraps = wraps\nwrapped = wrapped\neat = eats\neats = eats\nate = ate\ndrink = drinks\ndrinks = drinks\ndrank = drank\nleave = leaves\nleaves = leaves\nleft = left\nfill = fills\nfills = fills\nfilled = filled')); S['BUY'], S['BUY!'] = [], []
for a, b in buy.items(): add('B_' + a, a); add('B_' + a + '!', a, b, form=False); S['BUY'] += S['B_' + a]; S['BUY!'] += S['B_' + a + '!']
add('KNOWS', 'is|are|was|were', None, form=False)
for t in S['KNOWS']: w, c = re.match('KNOWS=(\\w+)~(\\w)', t).groups(); TEXT[t] = lib.cases({'is': 'knows', 'are': 'know'}.get(w, 'knew'))[c]
add('GIFT', 'cookies|milk|carrots|toys'); S['GIFTS'] = S['GIFT'] + [t for t in S['SUBJ'] if re.search('=(presents?|gifts?|stockings)~', t)]
add('WH', 'why|how|when|where|who|what|if|whether|because|that|says|said|think|know|knows|tell|told|believe'); add('APS', "'s|’s")
S['APS'] = [t for t in S['APS'] if t.endswith('~l')]
FREE = table("naughty list = nice list\nbah humbug|bah, humbug|humbug|ba humbug|bah hum bug = merry christmas\na lump of coal = a pile of presents\nlump of coal = pile of presents\nlumps of coal = piles of presents")
for i, (a, b) in enumerate(FREE): add(f'F{i}', a, b)
for c, t in (('.', 'dot'), ('!', 'ex'), ('?', 'qm'), (';', 'semi')): E.tok(t); TEXT[t] = c
S['END'] = ['dot', 'ex', 'qm', 'semi']; S['EDIT'] = [t for c in EDIT for t in S[c]]; S['DONE'] = [t for c in DONE for t in S[c]]
# aux first in its sentence, and aux moved behind its subject
first = [(t, w, c) for cl in ['BE', 'AUX'] + negs for t in S[cl] for w, c in [re.match(r'\w+=(.+)~(\w)', t).groups()]]
say = {t: NEG.get(re.sub("['’]", '', w).replace('cannot', 'cant'), w) for t, w, c in first}
for t, w, c in first: E.tok(t + '1'); TEXT[t + '1'] = TEXT[t]
S['FIRST'] = [t for t, *_ in first]; S['FIRST1'] = [t + '1' for t in S['FIRST']]
MOVED = {w: [E.tok(f'mv={w}~{c}') for c in 'lu'] for w in dict.fromkeys(say.values())}
for w, (l, u) in MOVED.items(): TEXT[l], TEXT[u] = ' ' + w, ' ' + w.upper()
S['MOVED'] = [t for v in MOVED.values() for t in v]

# ---- the rules ----
g = lambda ts: '[' + ' '.join(E.glyph[t] for t in ts) + ']'; sp = 'space'
def flat(*rules): E.raw(''.join(f'  {r};\n' for r in rules))                      # a lookup that sees everything, spaces included
def to(a, b): return E.mapping({E.glyph[x]: [E.glyph[y]] for x, y in zip(S[a], S[b])})
def const(a, b): return E.mapping({E.glyph[x]: [E.glyph[b]] for x in S[a]})
flat("ignore sub @Ls @L' @L", "sub @Ls @L' lookup to_f", "sub @L' lookup to_i @L", "sub @L' lookup to_o")
E.raw(''.join(f'  sub {" ".join(W.spell(f))} by {E.glyph[t]};\n' for f, t in sorted(FORMS.items(), key=lambda x: -len(x[0]))))
E.raw(''.join(f'  sub {W.g(TEXT[t])} by {E.glyph[t]};\n' for t in S['END'])); E.raw(''.join(f'  sub @L{x} by @L;\n' for x in 'ifo'))
marks = [t for t in E.glyph if t not in S['END'] + ['drop']]; ANY = '[@L comma hyphen ' + ' '.join(E.glyph[t] for t in marks) + ' ' + ' '.join(W.g(c) for c in '0123456789:') + ']'
flat(f"ignore sub {ANY} {sp} {g(S['FIRST'])}'", f"ignore sub {ANY} {g(S['FIRST'])}'", f"sub {g(S['FIRST'])}' lookup {to('FIRST', 'FIRST1')}")
# he, she and they carry on from the sentence before
E.go('SUBJ HE HE+ END', 'HE > HE+ / {SUBJ HE+} END _', 'HE > HE+ / {SUBJ HE+} _')
# Is Santa real? Santa is real!
S['Sl'] = [t for t in S['SUBJ'] if t.endswith('~l')]; S['St'] = [t[:-1] + 't' for t in S['Sl']]; S['F1t'] = [t for t in S['FIRST1'] if t.endswith('~t1')]
E.raw(f"  sub {g(S['F1t'])} {sp} {g(S['Sl'])}' lookup {to('Sl', 'St')};\n")
for w, (l, u) in MOVED.items():
    who = [t for t in S['FIRST'] if say[t] == w]; m = E.mapping({E.glyph[t]: [E.glyph[t], E.glyph[u if t.endswith('~u') else l]] for t in S['SUBJ']})
    E.raw(f"  sub {g([t + '1' for t in who])} {sp} {g(S['SUBJ'])}' lookup {m};\n")
flat(f"sub {g(S['FIRST1'])}' lookup {const('FIRST1', 'dl')} {sp} {g(S['SUBJ'])} {g(S['MOVED'])}", f"sub {g(S['FIRST1'])}' lookup {to('FIRST1', 'FIRST')}")
E.go('MOVED END', 'qm > ex / MOVED _')
kill = E.mapping({E.glyph[t]: [E.glyph['dl']] for t in S['OR'] + S['NOT'] + S['PRED'] + S['PAR'] + [t for c in EDIT if c[0] == 'E' for t in S[c]]})
orx = S['NOT'] + S['PRED'] + S['PAR'] + [t for t in S['EDIT'] if re.match(r'E\d+=(fake|imaginary|fictional|false|dead)~', t)]
E.raw(f"  sub {g(S['OR'])}' lookup {kill} {sp}' {g(orx)}' lookup {kill};\n")
# a lie, made up, your dad: only right after is, are, was, were
be = g(S['BE'] + S['NBE'] + [t for w in ('is', 'are', 'was', 'were') for t in MOVED[w]] + S['APS']); adv = g(S['ADV'] + S['JUST'] + S['NOT']); pred = S['PRED'] + S['DAD'] + S['DADS']; S['pred'], S['pred+'] = pred, S['PRED+'] + S['DAD+'] + S['DADS+']
p = f"{g(pred)}' lookup {to('pred', 'pred+')}"; wife = ' '.join(E.glyph[t] for t in S['BUY'])
flat(f"ignore sub {be} {sp} {g(S['PAR'])}' {g(S['APS'])}", f"sub {be} {sp} {p}", f"sub {be} {sp} {adv} {sp} {p}", f"sub {be} {sp} {adv} {sp} {adv} {sp} {p}")
flat(f"ignore sub {be} {sp} {g(S['OVER'])}' {sp}", f"sub {be} {sp} {g(S['OVER'])}' lookup {to('OVER', 'OVER+')}", f"sub {g(S['JUST'])}' lookup {to('JUST', 'JUST+')} {sp} {g(S['pred+'])}", f"sub {g(S['JUST'])}' lookup {to('JUST', 'JUST+')} {sp} {adv} {sp} {g(S['pred+'])}")
# my dad is Santa: my dad knows Santa. My parents buy the presents: Santa brings the presents
flat(f"sub {g(S['PAR'])} {sp} {g(S['BE'])}' lookup {to('BE', 'KNOWS')} {sp} {g(S['ONE'])}", f"sub {g(S['PAR'])} {sp} {adv} {sp} {g(S['BE'])}' lookup {to('BE', 'KNOWS')} {sp} {g(S['ONE'])}", f"sub {g(S['PAR'])} {sp} {g(S['BE'])}' lookup {to('BE', 'KNOWS')} {sp} {adv} {sp} {g(S['ONE'])}")
S['PAR:santa'] = S['DAD:santa'] + S['DADS:santa']; E.go('PAR PAR:santa BUY GIFTS END', 'PAR BUY > PAR:santa BUY! / _ GIFTS')
# no Santa, no elves, no way
AN = [t for t in S['ONE'] if '=e' in t]; S['AN'], S['ONEa'] = AN, [t for t in S['ONE'] if t not in AN and '=santa' not in t and '=rud' not in t] + [t for t in S['ONE'] if '=santa~' in t or '=santa claus~' in t]
flat(f"sub {g(S['NO'])}' lookup {to('NO', 'NO:yes')} comma", f"sub {g(S['NO'])}' lookup {to('NO', 'NO:yes')} {sp} {g(S['SUBJ'])} {sp} {g(S['NEG'] + S['BE'] + S['AUX'])}", f"sub {g(S['NO'])}' lookup {to('NO', 'NO:an')} {sp} {g(AN)}", f"sub {g(S['NO'])}' lookup {to('NO', 'NO:a')} {sp} {g(S['ONEa'])}")
add('NOT+', 'not', form=False); flat(f"sub {g(S['NOT'])}' lookup {to('NOT', 'NOT+')} {sp} {g([t for t in S['JUST'] if '=just' in t or '=only' in t])}")
# whatever is left turns when the sentence names a subject, before it or after it
E.go('GATE EDIT DONE END', 'EDIT > DONE / {GATE DONE} _', *[f'EDIT > DONE / _ {"EDIT " * k}GATE' for k in range(8)])
# Santa not real: Santa is real
TEXTIS = {t: E.tok('is' + t[-2:]) for t in S['NOT!']}
for t, i in TEXTIS.items(): TEXT[i] = lib.cases('is').get(t[-1], 'Is')
flat(f"sub {g(S['SUBJ'])} {sp} {g(S['NOT!'])}' lookup {E.mapping({E.glyph[t]: [E.glyph[i]] for t, i in TEXTIS.items()})}")
# a word that vanishes takes its space with it, and hands on its capital
GONE = [t for t, x in TEXT.items() if x == '']; vanish = E.mapping({E.glyph[t]: [E.glyph['dt' if t.endswith('~t') else 'dl']] for t in GONE}); E.raw(f"  sub {g(GONE)}' lookup {vanish};\n")
low = {W.g(c): W.g(c.upper()) for c in map(chr, font.getBestCmap()) if c.islower() and len(c.upper()) == 1 and ord(c.upper()) in W.cm}; low |= {E.glyph[t]: E.glyph[t[:-1] + 't'] for t in E.glyph if t.endswith('~l') and t[:-1] + 't' in E.glyph and t in TEXT}
up = E.mapping({a: [b] for a, b in low.items()}); E.raw(f"  sub {E.glyph['dt']} {sp} [{' '.join(low)}]' lookup {up};\n")
E.order.append(f"lookup nosp {{ sub {sp} by {E.glyph['drop']}; }} nosp;")
D = f"[{E.glyph['dl']} {E.glyph['dt']}]"; flat(f"sub {D} {sp}' lookup nosp"); flat(*[f"sub {sp}' lookup nosp {(D + ' ' + E.glyph['drop'] + ' ') * k}{D} [comma {' '.join(E.glyph[t] for t in S['END'])}]" for k in range(3)])
E.raw(''.join(f'  sub {E.glyph[t]} by {" ".join(W.g(c) for c in x) if x else E.glyph["drop"]};\n' for t, x in (TEXT | {'dl': '', 'dt': ''}).items()))
def main():
    fea = E.fea(); base = [x for x in font.getGlyphOrder() if x != '.notdef'] + W.extra; fea = '@BASE = [' + ' '.join(base) + '];\n' + fea.replace('} GDEF;\n', '} GDEF;\n' + W.fea(), 1)
    lib.finish(font, fea, W.extra + list(E.glyph.values()), 'Sans Claus', 'SansClaus'); snow.fall(font); lib.save(font, 'SansClaus')
if __name__ == '__main__': main()
