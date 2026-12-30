"""Ce qu'on accroche à un mur, dessiné une fois à la main puis copié partout (R, 28/12 : « fais une fenêtre, applique-toi, et ensuite tu la copies ailleurs, et ça tu devrais le faire pour tout ») : les fenêtres, le volet, le bac de fleurs, la pancarte et ses emblèmes. Le jour vient d'en haut à droite. (Le bois du dehors : `copies.py`.)
`image(nom, T)` : sans son trait noir (la façade le met) ; `pancarte(nom)` : avec. python3 copies_mur.py <png> : la planche (`art/kit/fenetres.png`)"""
import sys; sys.dont_write_bytecode = True
import functools, math
import numpy as np
from PIL import Image
hx = lambda t: [tuple(int(c[i:i+2], 16) for i in (0, 2, 4)) for c in t.split()]
BOIS = dict(zip('01234', hx('3a200e 623a1a 925c2e c48a4e e8ba78'))); VERRE = dict(zip('abcde', hx('162c54 264c86 487cba 84bae2 dcf2fc'))); FER = dict(zip('mnop', hx('2c3444 566274 8c9aac d0dae4')))
PIECES = {'volet': """
BCCACCB
BCDACDB
wxxxxyy
vwwwwwx
BCDACDB
BCDACCB
BCCACDB
BCDACDB
BCDACCB
ACDACDB
BCDACDB
BCCACDB
BCDACCB
wxxxxyy
vwwwwwx
ACDACDB
AABAABA
""", 'bac': """
344444444444444444444
233333333333333333334
212222221222222122223
111111111111111111112
""", 'fleurs': """
.....t........t......
..r..rRr...t.rRr.tr..
.rRrt.r.ttut..r.trRr.
.trttuTttTtttuttTurt.
tTtuTtTtuTtuTtTtuTtTu
TtTTtTuTtTtTTuTtTtTtT
"""}
FEUILLE = dict(zip('tTu', hx('1c5220 348a30 6cbc48'))); FLEUR = dict(r=hx('d83c2c')[0], R=hx('ffc45c')[0])
@functools.lru_cache(None)
def image(nom, T=None, n=0):
    """la pièce, en couleurs (T : le tissu du royaume, pour les volets ; n : sa longueur, si elle change) ; un point : rien"""
    C = {**BOIS, **VERRE, **FEUILLE, **FLEUR, 'k': (0, 0, 0)}
    if T: C.update(zip('ABCDE', [t[:3] for t in T])); C.update(zip('vwxy', [T[0][:3], *(t[:3] for t in T[2:])]))
    L = PIECES[nom].strip('\n').split('\n'); L = long_(PIECES[nom], n) if n and n != len(L[0]) else L; a = np.zeros((len(L), len(L[0]), 4), np.uint8)
    for y, l in enumerate(L):
        assert len(l) == len(L[0]), (nom, y, l)
        for x, q in enumerate(l):
            if q != '.': a[y, x] = (*C[q], 255)
    return a
@functools.lru_cache(None)
def fleurs(n=21):
    a = np.pad(image('fleurs', None, n), ((1, 0), (1, 1), (0, 0))); p = np.pad(a[..., 3] > 0, 1); b = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & (a[..., 3] == 0); a[b] = (0, 0, 0, 255); return Image.fromarray(a)
# ─── les fenêtres : une famille (R, 28/12 : « différente forme et différente texture à utiliser sur différent bâtiment en fonction de la place que tu as ») ───
# La forme suit la place : `etroite` entre deux choses, `simple` d'ordinaire, `large` sur un grand mur, `ronde` au pignon, `arc` pour ce qui est noble. La matière suit le mur : `bois` sur le bois et le torchis, `chene` (un linteau de chêne sur de la pierre) et `pierre` sur la pierre. Une même sorte est la même au pixel près, partout.
CADRE = {**dict(zip('01234', hx('2a170c 482a16 68421f 8a5e30 b0803f'))), **dict(zip('GHIJL', hx('3e3a40 625e62 8a847e aea698 cec6b4'))), **VERRE, 'k': (0, 0, 0)}
# une fenêtre toute en bois a trois bois (R, 28/12 : « mériterait une petite nuance, là ça fait gros cadre de texture pareille ») : le linteau, sombre comme les poutres du mur, tenu par deux chevilles ; les montants et la croisée, un bois clair raboté ; l'appui, entre les deux, usé sur le dessus
CADRE |= {**dict(zip('VWXYZ', hx('1c0e07 2f1b0e 4a2c16 664022 845832'))), **dict(zip('pqrst', hx('4e2c12 8a5a2a b27c3e d2a058 ecc684')))}; CLAIR = str.maketrans('01234', 'pqrst'); SOMBRE = str.maketrans('01234', 'VWXYZ')
LINTEAU = {'bois': """
YYYYYYYZYYYYYYYYYZYYYYZ
XXtrXXXXXWXXXXXXXXXtrXY
XWqpWWXXXXXWWWXXXWWqpWX
WWWWWWWWVWWWWWWWWVWWWWX""", 'chene': """
33343333333433333334334
23322233332223333222334
22212222322222112223223
12221122212222222122213
11110111111101111111012""", 'pierre': """
JJLLLGLLLLLLLLLLLGLLLLL
IIJJIGJJJJJJLJJJJGIJJJL
IHIIIGIIJJIIIIJJIGIIIIJ
HHHHHGHHHIIIIHHHHGHHHHI"""}
APPUI = {'bois': """
44443444444444344444444
22322232222222232222323
11111111110111111111112""", 'pierre': """
LLLLLJLLGLLLLJGLLLLLLLL
IJJIIIIIGIIJIIGIIIIIIJJ
HHHHHHHHGHHHHHGHHHHHHHI"""}; APPUI['chene'] = APPUI['pierre']
MONTANT = {'bois': ('122 122 112 122 121 122 022 122 112 122 122 121 122 112 122 022 122 122 121 122 112'.split(), '223 233 223 232 223 233 203 223 233 223 232 223 233 223 223 203 233 223 232 223 223'.split()),
           'pierre': ('HIJ HII GHI GGG HIJ HIJ HHI GHI GGG IJJ HII HHI GGG HIJ HII HII GHH GGG HIJ HII GHI'.split(), 'JLL IJL IJJ GGG JJL IJL IIJ HIJ GGG JLL IJL HIJ GGG JLL IJL IIJ HII GGG JLL IJL IIJ'.split())}; MONTANT['chene'] = MONTANT['pierre']
CORBEAU = """
2223
1123
0112"""
def long_(t, n):
    """la même poutre, plus courte ou plus longue : on en ôte ou on en double le milieu, ses deux bouts ne changent pas"""
    return [l[:(n+1)//2]+l[-(n//2):] if n <= 23 else l[:n-12]+l[-12:] for l in t.strip('\n').split('\n')]
def jour(x, y, w, h):
    """la vitre : du bleu, l'ombre du linteau en haut, le jour qui la traverse en biais (un trait franc, un filet), plus sourd en bas"""
    if y == 0 or y == 1 and x < 2: return 'a'
    s = x+y-(w+1); q = 'e' if s == 0 else 'd' if s == 1 else 'c' if s in (-1, 2, 5) else 'b'
    return {'e': 'd', 'd': 'c'}.get(q, q) if y > h*.62 else 'a' if q == 'b' and x+(h-1-y) < 3 else q
def vitre(w, h, V=(), H=()): return [''.join('3' if x in V and y in H else '2' if x in V or y in H else 'a' if y-1 in H else jour(x, y, w, h) for x in range(w)) for y in range(h)]
FORMES = {'etroite': (5, 17, (), (5, 11)), 'simple': (11, 13, (5,), (6,)), 'large': (21, 13, (4, 16), (6,))}
def _corps(forme, mat):
    w, h, V, H = FORMES[forme]; v = vitre(w, h, V, H); g, d = MONTANT[mat]
    if forme == 'large': q = vitre(9, h, (4,), H); v = [l+'k'+('2' if y % 5 else '1')+'k'+l for y, l in enumerate(q)]      # deux vantaux, le même deux fois
    k = 'k'*(w+2)
    if mat == 'bois': g, d, v = ([l.translate(CLAIR) for l in q] for q in (g, d, v))
    return [g[0]+k+d[0]]+[g[y+1]+'k'+l+'k'+d[y+1] for y, l in enumerate(v)]+[g[h+1]+k+d[h+1]]
def _anneau(mat, w, r1, r2, yc, H):
    """une ouverture ronde ou en arc : des claveaux (ou quatre bois chantournés) autour de la vitre ; sous le milieu d'un arc, ses montants"""
    v = vitre(w-8, H, ((w-9)//2,), (yc-4 if H == w else yc,)); g, d = MONTANT[mat]; o = []; c = (w-1)/2
    for y in range(H):
        l = ''
        for x in range(w):
            dx, dy = x-c, y-yc; r = math.hypot(dx, dy) if y < yc or H == w else abs(dx); q = '.'
            if r <= r1-1: q = v[max(0, min(len(v)-1, y-4))][x-4]
            elif r <= r1: q = 'k'
            elif r <= r2:
                if y >= yc and H != w: q = (g if dx < 0 else d)[(y-yc) % 21][x if dx < 0 else x-(w-3)]
                else:
                    n = 9 if mat != 'bois' else 4; a = (math.degrees(math.atan2(-dy, dx))+(0 if H != w else 360/16 if mat != 'bois' else 45)) % 360; p = (180/7 if H != w else 360/8) if mat != 'bois' else 90; j = a % p < 60/r; i = int(a//p); clair = dx+-dy > 3 or r > r2-1.1 and -dy > 0 and dx > -4; bas = dy-dx > 6
                    q = ('G' if j and (H == w or 4 < a < 176) else 'L' if clair and r > r2-1.2 else 'J' if clair or i % 3 == 1 and not bas else 'H' if bas and r < r1+1.2 else 'I') if mat != 'bois' else ('0' if j else '4' if clair and r > r2-1.2 else '3' if clair else '1' if bas else '2')
            l += q
        o.append(l.translate(CLAIR) if mat == 'bois' else l)
    return o
@functools.lru_cache(None)
def fenetre(forme, mat):
    """les morceaux de la fenêtre : (image, décalage du milieu en x, bas en z, relief) ; z = 0 : le bas de la vitre"""
    I = lambda L: _peint(L, CADRE); L = lambda t: t.strip('\n').split('\n')
    if forme == 'ronde': s = I(_anneau(mat, 17, 5.6, 8.6, 8, 17)); return [(s, -8, -4, 3.6)]
    if forme == 'arc': s = I(_anneau(mat, 19, 6.4, 9.6, 9, 21)); a = I(long_(APPUI[mat], 23)); return [(s, -9, -1, 3.6), (a, -11, -4, 5.4)]
    c = _corps(forme, mat); w = len(c[0]); m = w//2; q = I(long_(LINTEAU[mat], w+4)); a = I(long_(APPUI[mat], w+4)); o = [(I(c), -m, -1, 3.6), (q, -m-2, len(c)-1, 4.6), (a, -m-2, -4, 5.4)]
    if mat == 'bois': b = I([l.translate(SOMBRE) for l in L(CORBEAU)]); o += [(b, -m+1, -7, 3.8), (b, m-4, -7, 3.8)]
    return o
def _peint(L, C):
    a = np.zeros((len(L), len(L[0]), 4), np.uint8)
    for y, l in enumerate(L):
        assert len(l) == len(L[0]), (y, l)
        for x, q in enumerate(l):
            if q != '.': a[y, x] = (*C[q], 255)
    return a
# ─── les emblèmes ───
E_ = {'chope': (dict(f='d8c8a0', w='fff8e4', **{'1': '5c3014', '2': '8a4c20', '3': 'b87434', '4': 'e0a45c'}, m='3c4658', n='8c9aac', o='d8e2ec'), """
..kkkkkkkkk......
.kwwwfwwwwfk.....
kwwwwwwfwwwwk....
kfwwfwwwwwwfkkkk.
.kffkfwwwffk3444k
.k223kfwwk44kkk4k
.k2233kkk344k.k4k
kmmmnnnnnnook.k4k
.k2233k3344k..k3k
.k2233k3344k.k33k
.k2233k3344kkk3k.
kmmmnnnnnnook3k..
.k2233k3344kkk...
.k1223k2334k.....
..kkkkkkkkk......"""), 'marteau': (dict(m='4a566a', n='8492a6', o='c4d0dc', p='f4f8fc', **{'1': '5c3014', '2': '8a4c20', '3': 'b87434', '4': 'e0a45c'}), """
kkkkkkkkkkkkk....
kppooooooooookk..
kponnnnnnnnnnook.
konnnnnnnnnnnnnok
kmnnnnnnnnnnnmmk.
kmmmmmmmmmmmkkk..
kkkkkk134kkk.....
.....k134k.......
.....k234k.......
.....k234k.......
.....k234k.......
.....k234k.......
.....k234k.......
.....k111k.......
.....k234k.......
.....k111k.......
.....kkkkk......."""), 'bobine': (dict(q='6c1010', r='a82018', s='dc4030', t='ff8c70', **{'1': '5c3014', '2': '8a4c20', '3': 'c4843e', '4': 'ecb870'}), """
kkkkkkkkkkkkkkk
k3444444444444k
k2333333333332k
kkkkkkkkkkkkkkk
..krrssttssrk..
..kqqqrrrrrqk..
..krsssttssrk..
..kqqrrrrrqqk..
..krrssttssrk..
..kqqqrrrrrqkk.
..krsssttssrksk
..kqqrrrrrqqkrk
kkkkkkkkkkkkkrk
k3444444444444k
k2333333333332k
kkkkkkkkkkkkkkk"""), 'epi': (dict(c='8a5a18', d='c08824', e='e8b83c', f='f8dc74', g='fff4b8'), """
......kkk......
.....kfggk.....
.....keffk.....
..kkkkeefkkkk..
.kfggkkekkfggk.
.kkeefkdkeffkk.
...kkddcddkk...
..kkkkkckkkkk..
.kfggkkckkfggk.
.kkeefkckeffkk.
...kkddcddkk...
..kkkkkckkkkk..
.kfggkkckkfggk.
.kkeefkckeffkk.
...kkddcddkk...
.....kkckk.....
......kck......
......kck......
......kkk......"""), 'feuille': (dict(b='5c3014', c='1c5c24', d='348a34', e='62b84c', f='b4e884'), """
..........kkkk.
.......kkkeffk.
.....kkeeefdek.
....keeeefdeek.
...keeeefdeeek.
..keeedfdeeedk.
..keedfdeeeddk.
..kedfdeeeddk..
..kdfdeedddkk..
..kfddddddk....
.kfkddddkk.....
kbkkkkkk.......
kbk............
.k............."""), 'poney': (dict(b='3a2010', c='b87438', d='8a5226', e='e0a464', w='ffffff'), """
......k...kk.....
.....kck.kbck....
.....kcckkbbbk...
....kecccccbbbk..
...kecccccdbbbk..
..kecckkccdbbbbk.
..keckwkccddcbbk.
.keccccccdddcbbbk
.keccccccddcccbbk
keecccccdddcccbbk
kkeccccddkdcccbbk
keccccdk.kdcccbbk
kecccdk..kdcccebk
.kkkkk...kdcccebk
........kddccceek
........kddccceek
........kkkkkkkkk"""), 'balance': (dict(e='9c5c10', f='e0a838', g='ffe48c'), """
........kkk........
........kgk........
kkkkkkkkkgkkkkkkkkk
kgggggffgffgfffffek
kkkkkkkkkfkkkkkkkkk
..kek...kfk...kek..
.ke.ek..kfk..ke.ek.
.ke.ek..kfk..ke.ek.
kkkkkkk.kfk.kkkkkkk
kgggffk.kfk.kgggffk
.kffek..kfk..kffek.
..kkk...kfk...kkk..
........kfk........
.....kkkkfkkkk.....
....kggggffffek....
....kkkkkkkkkkk...."""), 'oeuf': (dict(a='9c5c10', b='e09a18', c='ffd850', d='fff6c0'), """
....kkkk....
...kbcck....
..kbccddk...
.kbbccddck..
.kbbcccdck..
kabbbcccccbk
kabbbbccccbk
kaabbbbccbbk
kaabbbbbbbbk
kaaabbbbbbbk
.kaaabbbbbk.
.kkaaaaabkk.
...kkkkkk..."""), 'bourse': (dict(a='7a4a1c', b='a8702c', c='d09a4c', d='eec07c', e='fce4b4', f='ffd850', g='e09a18', h='fff6c0'), """
....kkk.kkk....
...kddkkkedk...
...kcddkeedk...
....kcddddk....
....kggffhk....
...kkbcddkkk...
..kbbccdddedk..
.kbbccccdddedk.
.kbbcckkkddeek.
kbbbckffhkdddek
kbbbckfffkdddek
kabbckgffkccddk
kabbbckkkcccddk
kaabbbccccccbbk
.kaaabbbbbbbbk.
..kkaaaaaaakk..
....kkkkkkk...."""), 'cle': (dict(a='4a566a', b='8492a6', c='c4d0dc', d='f4f8fc'), """
....kkkkk....
...kcddddk...
..kcdkkkcdk..
..kbk...kck..
..kbk...kck..
..kabkkkbck..
...kabbbbk...
....kkbkk....
....kbck.....
....kbck.....
....kbck.....
....kbckkkk..
....kbccddk..
....kbckkkk..
....kbck.....
....kbckkkkk.
....kbcccddk.
....kabkkkkk.
.....kk......"""), 'coffre': (dict(a='5a2c10', b='8a4c20', c='b0682c', d='4a566a', e='8492a6', f='d4dee8', g='e0a838', h='ffe48c'), """
...kkkkkkkkkkkkk...
..kfcccccccccccfk..
.kffcccccccccccffk.
.kefbbbbbbbbbbbfek.
.kefcccccccccccfek.
.kefbbbbbbbbbbbfek.
.kkkkkkkkkkkkkkkkk.
.kffeeekkkkkeeeffk.
.kkkkkkkhhgkkkkkkk.
.kdebbbkhkgkbbbedk.
.kdeccckgggkcccedk.
.kdebbbkkkkkbbbedk.
.kdeaaaaaaaaaaaedk.
.kddddddddddddddek.
.kkkkkkkkkkkkkkkkk."""), 'epee': (dict(a='4a566a', b='8492a6', c='c4d0dc', d='f4f8fc', e='9c5c10', f='e0a838', g='ffe48c', h='5c3014', i='8a4c20'), """
.....k.....
....kck....
....kdck...
...kbdck...
...kbdck...
...kbdck...
...kbdck...
...kbdck...
...kbdck...
...kbdck...
...kbdck...
...kbdck...
.kkkaackkk.
kfgffffggfk
kefeeeeefek
.kkkhikkkk.
...khik....
...khik....
...kefk....
....kk.....""")}
def embleme(nom):
    C, G = E_[nom]; C = {k: hx(v)[0] for k, v in C.items()}; C['k'] = (0, 0, 0); L = G.strip('\n').split('\n'); w = max(map(len, L)); a = np.zeros((len(L), w, 4), np.uint8)
    for y, l in enumerate(L):
        assert len(l) == w, (nom, y, len(l), l)
        for x, q in enumerate(l):
            if q != '.': a[y, x] = (*C[q], 255)
    return a
FOND_ = hx('2a160a 4a2a14 603a1e 7c5230')      # le fond : du noyer sombre, pour que l'emblème saute aux yeux
@functools.lru_cache(None)
def pancarte(nom):
    """la pancarte : une potence de fer et ses deux anneaux, un gros écu de bois cerclé, l'emblème bien gros au milieu, son ombre sur les planches. Rend l'image et où est le haut de la potence (x du milieu)"""
    W, H, h0 = 29, 37, 6; a = np.zeros((H, W, 4), np.uint8); b = {k: (*v, 255) for k, v in {**BOIS, **FER}.items()}; K = (0, 0, 0, 255)
    a[0:4, 0:W] = K; a[1, 1:W-1] = b['p']; a[2, 1:W-1] = b['n']; a[1:3, (1, W-2)] = b['o']      # la potence
    for x in (6, W-9): a[4:h0+1, x:x+3] = K; a[4:h0+1, x+1] = b['o']
    h = H-h0; Y, X = np.mgrid[:h, :W]; X2 = np.minimum(X, W-1-X); bas = h-1-np.maximum(0, 7-X2); m = (Y <= bas) & ~((Y < 1) & (X2 < 1)); q = np.zeros((h, W, 4), np.uint8)
    e = lambda z: np.pad(z, 1)[:-2, 1:-1] & np.pad(z, 1)[2:, 1:-1] & np.pad(z, 1)[1:-1, :-2] & np.pad(z, 1)[1:-1, 2:] & z
    m1 = e(m); m2 = e(m1); m3 = e(m2); m4 = e(m3); q[m] = K; q[m1] = b['2']; droite = X > W-6; dessous = Y > h-9; q[m2 & (X < 5)] = b['1']; q[m1 & ~m2 & droite & ~dessous] = b['4']; q[m2 & droite & ~dessous] = b['3']; q[m2 & (Y < 3)] = b['3']; q[m1 & ~m2 & (Y < 3)] = b['4']; q[m1 & ~m2 & dessous] = b['1']; q[m2 & dessous & droite] = b['3']; q[m3] = K      # le cadre, clair en haut et à droite
    for y, x in zip(*np.nonzero(m4)):      # les planches : un joint tous les huit rangs, du fil, des clous
        r = (y-4) % 8; k = (y-4)//8; f = (x*5+k*11) % 23; q[y, x] = (30, 16, 8, 255) if r == 7 else (*FOND_[1], 255) if r == 6 or (r == 3 and f < 7) or (r == 5 and 10 < f < 15) else (*FOND_[3], 255) if r == 0 and f < 15 else (*FOND_[2], 255)
    im = Image.new('RGBA', (W, H)); im.alpha_composite(Image.fromarray(a)); im.alpha_composite(Image.fromarray(q), (0, h0))
    s = embleme(nom); x0, y0 = (W-s.shape[1])//2+(nom == 'chope'), h0+2+(h-5-s.shape[0])//2; o = np.zeros((H, W, 4), np.uint8); O = np.zeros((H, W), bool)
    for y, x in zip(*np.nonzero(s[..., 3])): O[min(H-1, y0+y+2), max(0, x0+x-1)] = True
    d4 = np.zeros((H, W), bool); d4[h0:] = m4; o[O & d4] = (20, 8, 0, 110); im.alpha_composite(Image.fromarray(o)); im.alpha_composite(Image.fromarray(s), (x0, y0)); return im
def embleme_(im, x, y, nom): q = Image.fromarray(embleme(nom)); im.alpha_composite(q, (x-q.width//2, y-q.height))      # un emblème sans sa pancarte ; x : son milieu, y : le bas
def ombre_portee(im, x, y, q):
    """l'ombre d'une pièce peinte, sur le mur derrière elle : deux pixels à gauche et dessous ; jamais sur le vide"""
    a = np.array(im); m = np.array(q)[..., 3] > 0; H, W = a.shape[:2]
    for j, i in zip(*np.nonzero(m)):
        for d in (1, 2):
            Y, X = y+j+d, x+i-d
            if 0 <= Y < H and 0 <= X < W and a[Y, X, 3] == 255 : a[Y, X, 3] = 254
    z = a[..., 3] == 254; a[z, :3] = (a[z, :3]*.62).astype(np.uint8); a[z, 3] = 255; return Image.fromarray(a).copy()
def accroche(im, x, y, nom):
    """la pancarte sur une façade déjà peinte ; x : son milieu, y : le bas"""
    q = pancarte(nom); X, Y = x-q.width//2, y-q.height; im.paste(ombre_portee(im, X, Y, q)); im.alpha_composite(q, (X, Y))
def planche():
    """la famille de fenêtres sur ses trois murs, puis des bâtiments qui s'en servent"""
    import facades as F, village as V
    from base import ecrit
    noms = 'étroite', 'simple', 'large', 'ronde', 'en arc'; o = Image.new('RGBA', (560, 960), (34, 36, 46, 255)); e = 2
    for i, n in enumerate(noms): ecrit(o, 78+i*96+48-len(n)*4, 4, n, 9)
    for j, (nom, pays, st, to, m, t) in enumerate((('torchis', 'plaines', 1, 1, F.CREPI, 'crepi'), ('pierre', 'plaines', 2, 0, F.MOELLON, 'maconne'), ('montagne', 'montagnes', 3, 0, F.TAILLE, 'maconne'))):
        ecrit(o, 4, 60+j*96, nom, 9)
        for i, f in enumerate(('etroite', 'simple', 'large', 'ronde', 'arc')): im, ox, oy = F.rends([F.pave(-24, 24, -4, 0, 0, 47, m, t, h=9, l=16, g=F.groupe(), dt=1)]+F.fenetre(0, 14, forme=f, h=17, stade=st, pays=pays, torchis=to), 80, 100)[:3]; o.paste(im.crop((ox-23, oy-46, ox+23, oy-1)).resize((92, 90), 0), (80+i*96, 24+j*94))
    o.paste((44, 100, 34, 255), (0, 312, 560, 960)); x, y, h = 8, 320, 0
    for n in (('maison', 2, 'plaines', 1), ('maison', 2, 'montagnes', 1), ('maison', 1, 'montagnes', 0), ('taverne', 2, 'plaines', 0), ('auberge', 2, 'hors', 0), ('tissage', 2, 'montagnes', 0), ('outilleur', 2, 'plaines', 0)):
        q = V.BATIMENTS[n[0]](*n[1:])[0]; q = q.crop(q.getbbox())
        if x+q.width > 556: x, y, h = 8, y+h+8, 0
        o.alpha_composite(q, (x, y)); x += q.width+12; h = max(h, q.height)
    return o.crop((0, 0, 560, y+h+8)).convert('RGB').resize((1120, (y+h+8)*2), 0)
if __name__ == '__main__': planche().save(sys.argv[1])
