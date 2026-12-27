"""L'écriture du jeu : une petite police faite à la main, dans les mêmes pixels que le reste (jamais une police d'ordinateur collée sur du pixel art). Une minuscule fait 5 px, une majuscule 7 ; les accents sont à part, posés dessus.
ecrit(im, x, y, texte, encre, contour=None, gras=False) : y est le haut des majuscules ; largeur(texte) ; coupe(texte, w) : passe à la ligne. python3 lettres.py -> art/patrons/lettres.png"""
import sys; sys.dont_write_bytecode = True
import os, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
from PIL import Image
# (la ligne où commence le dessin, puis ses rangées ; la ligne 0 est le haut d'une majuscule, la 6 est la ligne d'écriture)
G = {}
def _(ligne, **k): G.update({c: (ligne, r.split('/')) for c, r in k.items()})
_(2, a='.xx./...x/.xxx/x..x/.xxx', c='.xx/x../x../x../.xx', e='.xx./x..x/xxxx/x.../.xxx', g='.xxx/x..x/x..x/x..x/.xxx/...x/xxx.', m='xxxx./x.x.x/x.x.x/x.x.x/x.x.x', n='xxx./x..x/x..x/x..x/x..x', o='.xx./x..x/x..x/x..x/.xx.', p='xxx./x..x/x..x/x..x/xxx./x.../x...',
  q='.xxx/x..x/x..x/x..x/.xxx/...x/...x', r='x.x/xx./x../x../x..', s='.xxx/x.../.xx./...x/xxx.', u='x..x/x..x/x..x/x..x/.xxx', v='x...x/x...x/.x.x./.x.x./..x..', w='x.x.x/x.x.x/x.x.x/x.x.x/.x.x.', x='x..x/x..x/.xx./x..x/x..x', y='x..x/x..x/x..x/x..x/.xxx/...x/xxx.', z='xxxx/...x/.xx./x.../xxxx', œ='.xxxx./x..x.x/x..xxx/x..x../.xxxxx')
_(0, b='x.../x.../xxx./x..x/x..x/x..x/xxx.', d='...x/...x/.xxx/x..x/x..x/x..x/.xxx', f='..x/.x./xxx/.x./.x./.x./.x.', h='x.../x.../xxx./x..x/x..x/x..x/x..x', i='x/./x/x/x/x/x', j='.x/../.x/.x/.x/.x/.x/.x/x.', k='x.../x.../x..x/x.x./xx../x.x./x..x', l='x./x./x./x./x./x./.x',
  A='.xxx./x...x/x...x/xxxxx/x...x/x...x/x...x', B='xxxx./x...x/x...x/xxxx./x...x/x...x/xxxx.', C='.xxx./x...x/x..../x..../x..../x...x/.xxx.', D='xxxx./x...x/x...x/x...x/x...x/x...x/xxxx.', E='xxxx/x.../x.../xxx./x.../x.../xxxx', F='xxxx/x.../x.../xxx./x.../x.../x...', G='.xxx./x...x/x..../x.xxx/x...x/x...x/.xxx.', H='x...x/x...x/x...x/xxxxx/x...x/x...x/x...x',
  I='xxx/.x./.x./.x./.x./.x./xxx', J='..xx/...x/...x/...x/...x/x..x/.xx.', K='x...x/x..x./x.x../xx.../x.x../x..x./x...x', L='x.../x.../x.../x.../x.../x.../xxxx', M='x...x/xx.xx/x.x.x/x.x.x/x...x/x...x/x...x', N='x...x/xx..x/xx..x/x.x.x/x..xx/x..xx/x...x', O='.xxx./x...x/x...x/x...x/x...x/x...x/.xxx.', P='xxxx./x...x/x...x/xxxx./x..../x..../x....',
  Q='.xxx./x...x/x...x/x...x/x...x/x..x./.xx.x', R='xxxx./x...x/x...x/xxxx./x.x../x..x./x...x', S='.xxxx/x..../x..../.xxx./....x/....x/xxxx.', T='xxxxx/..x../..x../..x../..x../..x../..x..', U='x...x/x...x/x...x/x...x/x...x/x...x/.xxx.', V='x...x/x...x/x...x/x...x/.x.x./.x.x./..x..', W='x...x/x...x/x...x/x.x.x/x.x.x/xx.xx/x...x', X='x...x/x...x/.x.x./..x../.x.x./x...x/x...x',
  Y='x...x/x...x/.x.x./..x../..x../..x../..x..', Z='xxxxx/....x/...x./..x../.x.../x..../xxxxx')
G.update({c: (0, r.split('/')) for c, r in {'0': '.xx./x..x/x..x/x..x/x..x/x..x/.xx.', '1': '.x/xx/.x/.x/.x/.x/.x', '2': '.xx./x..x/...x/..x./.x../x.../xxxx', '3': 'xxx./...x/...x/.xx./...x/...x/xxx.', '4': '..x./.xx./x.x./x.x./xxxx/..x./..x.', '5': 'xxxx/x.../xxx./...x/...x/x..x/.xx.', '6': '.xx./x.../x.../xxx./x..x/x..x/.xx.',
  '7': 'xxxx/...x/...x/..x./..x./.x../.x..', '8': '.xx./x..x/x..x/.xx./x..x/x..x/.xx.', '9': '.xx./x..x/x..x/.xxx/...x/...x/.xx.', '!': 'x/x/x/x/x/./x', '?': '.xx./x..x/...x/..x./.x../..../.x..', '/': '...x/...x/..x./..x./.x../x.../x...', '(': '.x/x./x./x./x./x./.x', ')': 'x./.x/.x/.x/.x/.x/x.', '%': 'xx..x/xx.x./...x./..x../.x.../.x.xx/x..xx',
  "'": 'x/x', '’': 'x/x', '[': 'xx/x./x./x./x./x./xx', ']': 'xx/.x/.x/.x/.x/.x/xx', '°': '.x./x.x/.x.'}.items()})
G.update({'t': (1, '.x./xxx/.x./.x./.x./..x'.split('/')), '.': (6, ['x']), ',': (6, ['.x', 'x.']), ':': (3, ['x', '.', '.', 'x']), ';': (3, ['.x', '..', '..', '.x', 'x.']), '-': (4, ['xxx']), '–': (4, ['xxxx']), '+': (2, '..x../..x../xxxxx/..x../..x..'.split('/')), '×': (3, 'x.x/.x./x.x'.split('/')), '·': (4, ['x']), '…': (6, ['x.x.x']), '«': (3, '.x.x/x.x./.x.x'.split('/')), '»': (3, 'x.x./.x.x/x.x.'.split('/')),
  '→': (2, '...x./....x/xxxxx/....x/...x.'.split('/')), '←': (2, '.x.../x..../xxxxx/x..../.x...'.split('/')), 'ı': (2, ['x']*5), ' ': (0, ['..'])})
ACCENT = {'\u0301': ('..x/.x.'), '\u0300': ('x../.x.'), '\u0302': ('.x./x.x'), '\u0308': ('x.x')}
def glyphe(c):
    """les pixels d'une lettre : (x, y), et sa largeur"""
    d = unicodedata.normalize('NFD', c); b, a = d[0], d[1:]
    if a and b == 'i': b = 'ı'
    y, R = G.get(b, G['?']); P = {(i, y+j) for j, r in enumerate(R) for i, k in enumerate(r) if k == 'x'}; w = len(R[0])
    for q in a:
        if q == '\u0327': P |= {(w//2, 7), (w//2-1, 8)}; continue
        A = ACCENT.get(q, '').split('/'); h = y-1-len(A); l = len(A[0]); e = max(0, l-w); P = {(x+e//2, k) for x, k in P}; w = max(w, l); P |= {((w-l+(w > l and q == '\u0301'))//2+i, h+j) for j, r in enumerate(A) for i, k in enumerate(r) if k == 'x'}
    return P, w
def largeur(t, gras=False): return max(0, sum(glyphe(c)[1]+1+gras for c in t)-1)
def coupe(t, w, gras=False):
    L = ['']
    for m in t.replace(' :', '\u00a0:').replace(' !', '\u00a0!').replace(' ?', '\u00a0?').replace('« ', '«\u00a0').replace(' »', '\u00a0»').split(' '):
        q = f'{L[-1]} {m}'.strip()
        if largeur(q.replace('\u00a0', ' '), gras) > w and L[-1]: L.append(m)
        else: L[-1] = q
    return [l.replace('\u00a0', ' ') for l in L]
def ecrit(im, x, y, t, encre=(43, 28, 18, 255), contour=None, gras=False, ou='g'):
    """ou : g, le texte part de x ; c, il est centré ; d, il finit à x"""
    x = round(x-(0 if ou == 'g' else largeur(t, gras)/2 if ou == 'c' else largeur(t, gras))); P = set(); px = im.load()
    for c in t.replace('\u00a0', ' '):
        g, w = glyphe(c); P |= {(x+a+k, y+b) for a, b in g for k in range(1+gras)}; x += w+1+gras
    ok = lambda a, b: 0 <= a < im.width and 0 <= b < im.height
    if contour:
        for a, b in P:
            for u in (-1, 0, 1):
                for v in (-1, 0, 1):
                    if (a+u, b+v) not in P and ok(a+u, b+v): px[a+u, b+v] = contour
    for a, b in P:
        if ok(a, b): px[a, b] = encre
    return x
if __name__ == '__main__':
    L = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz œ', '0123456789 . , : ; ! ? ( ) [ ] + - × / % ° … « »', 'é è ê ë à â ù û ü î ï ô ö ç É È Ê À Ç Î Ô', "« Au nom du royaume, rends-toi ! » Tu achètes 3 pains (12 œufs d'or).", 'Le forgeron a goûté la brochette de mouton aux herbes : où est-ce déjà ?']
    im = Image.new('RGBA', (400, 14*len(L)+34), (240, 226, 192, 255))
    for i, l in enumerate(L): ecrit(im, 8, 10+14*i, l)
    ecrit(im, 8, 10+14*len(L), 'Grand Theft Poule : la taverne des plaines', gras=True); im.resize((im.width*4, im.height*4), 0).save(sys.argv[1] if len(sys.argv) > 1 else art_('lettres.png'))
