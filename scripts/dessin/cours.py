"""La cour des maisons : une seule par maison, et c'est elle qui s'enrichit quand la maison grandit (R, 28/12 : « pas trop fan des champs qui deviennent deux champs, avec l'amélioration, tu me proposes d'autre idée ? »).
Trois idées, chacune à ses trois stades : A le potager, B le rucher, C la cour de travail. Pas de poules (R, 28/12). `cour(sorte, stade)` rend l'image, son milieu, son pied. python3 cours.py → art/kit/cours.png"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from arbres import N, gam
from volumes import pave
from facades import CHENE, FONCE, PAYS, groupe, rends, toit, usage
import bourg as BG, copies as CO, escaliers as ES, meubles as M
W, H, CX, SOL = 156, 118, 78, 104      # une cour : 96 de large, une soixantaine de profondeur ; son pied
T4 = gam('33200f 50351b 6d4a28 8a6238 a87c4c'); F4 = gam('0c3018 1a5a28 34862f 63b040 9ad860'); ROSE = gam('6a1838 b03a5e e07a94 f8c0cc'); BLE = gam('6a3c0c a06a18 d09a34 ecc45c fae89c'); BLANC = gam('8c8478 c0b8a8 e8e2d4 fffcf4 ffffff'); B4 = gam('3a2010 6e4020 9a6032 c88c50 e8b878')
def vide(): return Image.new('RGBA', (W, H))
def pose(im, x, y, L, T, s=1):
    """une pièce dessinée à la main : x son milieu, y son pied ; k le noir"""
    for j, l in enumerate(L):
        for i, c in enumerate(l if s > 0 else l[::-1]):
            X, Y = x-len(l)//2+i, y-len(L)+1+j
            if c != '.' and 0 <= X < im.width and 0 <= Y < im.height: im.putpixel((X, Y), N if c == 'k' else T[c])
def ombre(im, x, y, l, h): o = Image.new('RGBA', im.size); ImageDraw.Draw(o).ellipse((x-l-2, y-h, x+l-2, y+h), fill=(0, 0, 0, 80)); im.alpha_composite(o)
def lettres(t, g, d=0): return dict(zip(t, g[d:]))
# ─── les plantes, une de chaque, recopiées partout ───
PL_ = {**lettres('0123', gam('17503a 3f8f5c 86c88a c4ecb8')), **lettres('abcde', F4), **lettres('uvw', gam('8a4212 d87a1e f8b048')), **lettres('rstx', ROSE), **lettres('BCDE', B4, 1), 'y': (255, 236, 150, 255)}
CHOU = ('..kkkkk..', '.k21232k.', 'k2123212k', 'k1213121k', 'k1121211k', 'k0112110k', '.k01110k.', '..kkkkk..')
COURGE = ('....bc....', '..kkkbkk..', '.kvwwvvvk.', 'kvwywvwvvk', 'kvwwvvwvuk', 'kuvwvvwvuk', 'kuuvvuvuuk', '.kuuuuuuk.', '..kkkkkk..')
CAROTTE = ('d..c.d', '.c.dc.', 'cdcdcd', '.cbbc.', '..bb..')
POUSSE = ('d...d', 'cd.dc', '.cbc.', '..b..')
SALADE = ('..kkkk..', '.kdedek.', 'kdeedddk', 'kcdddcdk', 'kbcddcbk', '.kbccbk.', '..kkkk..')
def rames(im, x, y, g=0):
    """des haricots qui grimpent sur trois perches liées en haut"""
    r = random.Random(g+5); ombre(im, x, y-1, 9, 3); h = 30
    for a in (-8, 7, 0):
        for z in range(h): u = x+round(a*(1-z/(h-3))); [im.putpixel((u+i, y-z), c) for i, c in ((-1, N), (2, N), (0, B4[2]), (1, B4[3]))]
    P = [(x+round(a*(1-z/(h-3)))+b, y-z) for z in range(2, h-6, 4) for a, b in ((-8, 0), (0, 1), (7, 0))]; P.sort(key=lambda q: (q[1], r.random()))      # de grosses feuilles, des gousses entre elles
    for u, v in P: pose(im, u+r.randint(-1, 1), v+2, ('.kkkk.', 'kcddek', 'kbcddk', '.kbck.', '..kk..'), PL_, r.choice((1, -1)))
    for u, v in P[1::3]: [im.putpixel((u+r.choice((-3, 3)), v+k), gam('9ad860 63b040 34862f')[k]) for k in range(3)]
    [im.putpixel((x+i, y-h+4), BLE[3]) for i in range(-1, 3)]; [im.putpixel((x+i, y-h+5), BLE[1]) for i in range(-1, 3)]
def tremiere(im, x, y, g=0):
    """une rose trémière : une haute tige, ses fleurs de plus en plus petites"""
    for z in range(24): im.putpixel((x, y-z), F4[1 if z < 6 else 2]); im.putpixel((x+1, y-z), F4[0])
    pose(im, x-3, y-2, ('.ccd', 'bccc', '.bb.'), PL_); pose(im, x+4, y-3, ('dcc.', 'cccb', '.bb.'), PL_)
    for z, k, a in ((8, 1, -1), (13, 1, 1), (18, 0, 0), (22, 0, 0)): pose(im, x+a, y-z+2, ('.kkkk.', 'kstxsk', 'ksyxtk', 'krsssk', '.kkkk.') if k else ('.kkk.', 'kstxk', 'krssk', '.kkk.'), PL_)
def terre(w, h, n, g=1):
    """la terre retournée : n buttes au jour, l'ombre des sillons entre elles"""
    Y, X = np.mgrid[:h, :w]; r = np.random.default_rng(g); e = h/n; v = ((Y+np.sin(X*.21+g)*1.2) % e)/e; k = np.where(v < .18, 0, np.where(v < .42, 3, np.where(v < .78, 2, 1))); mo = (X//3*7+Y//2*13+(X//3)*(Y//2)) % 29; k = np.where((mo == 3) & (k > 0), k-1, np.where((mo == 11) & (k < 3) & (k > 0), k+1, k)); return Image.fromarray(np.array(T4, np.uint8)[k])
# ─── A : le potager ───
def potager(s):
    im = vide(); x0, x1 = CX-44, CX+45
    if s == 1:      # deux buttes, de jeunes pousses, une clôture de branches
        w, h = 84, 40; ombre(im, CX, SOL-2, 44, 5); t = terre(w, h, 2, 3); m = np.zeros((h, w), bool); Y, X = np.mgrid[:h, :w]; m = (X > 1+1.5*np.sin(Y*.4)) & (X < w-2+1.5*np.sin(Y*.5+1)) & (Y > 1+1.3*np.sin(X*.24)) & (Y < h-2+1.3*np.sin(X*.2+2)); a = np.array(t); a[~m] = 0; p = np.pad(m, 1); b = m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]); a[b] = T4[0]; im.alpha_composite(Image.fromarray(a), (CX-w//2, SOL-h))
        for i, y in ((0, SOL-24), (1, SOL-5)): [pose(im, x, y, CAROTTE if i else SALADE, PL_) for x in range(CX-33, CX+37, 11)]
        c = CO.cloture(4); im.alpha_composite(c[0], (CX-c[1], SOL-h+7-c[2])) if CX-c[1] >= 0 and SOL-h+7-c[2] >= 0 else colle(im, c, CX, SOL-h+7); return im
    n, h = (3, 52) if s == 2 else (4, 62); im.alpha_composite(terre(x1-x0, h, n, 5), (x0, SOL-h)); d = ImageDraw.Draw(im); y0 = SOL-h; L = [y0+round((k+.55)*h/n) for k in range(n)]
    cadre = lambda: bordure(im, x0, y0, x1, SOL, s)
    cadre()
    if s == 2:
        [rames(im, x, L[0]+4, k) for k, x in enumerate((CX-27, CX, CX+27))]; [pose(im, x, L[1]+3, CHOU, PL_) for x in range(CX-33, CX+36, 13)]; [pose(im, x, L[2]+2, CAROTTE, PL_) for x in range(CX-34, CX+38, 10)]
    else:
        [rames(im, x, L[0]+4, k) for k, x in enumerate((CX-30, CX+30))]; [tremiere(im, x, L[0]+5, k) for k, x in enumerate((CX-14, CX-5, CX+11))]
        [pose(im, x, L[1]+4, SALADE if k % 2 else CHOU, PL_) for k, x in enumerate((CX-34, CX-22, CX+18, CX+30))]; [pose(im, x, L[2]+4, COURGE, PL_) for x in (CX-32, CX-18, CX+20, CX+34)]; [pose(im, x, L[3]+2, CAROTTE, PL_) for x in range(CX-34, CX+38, 10)]
        import moisson as MO; MO.epouvantail(im, CX+1, L[2]+3)
    return im
def colle(im, c, x, y): a = c[0]; u, v = x-c[1], y-c[2]; im.alpha_composite(a, (max(0, u), max(0, v)), (max(0, -u), max(0, -v)))
def bordure(im, x0, y0, x1, y1, s):
    """le tour d'un carré de culture : des planches (2) ou les blocs clairs des murs (3) ; on voit leur dessus, et devant leur face"""
    a = np.array(im).astype(int)
    if s == 2:
        def pl(u0, v0, u1, v1, T): a[v0-1:v1+1, u0-1:u1+1] = (0, 0, 0, 255); a[v0:v1, u0:u1, :3] = T
        C = [np.array(c[:3]) for c in B4]; pl(x0-3, y0-3, x1+3, y0, C[3]); pl(x0-3, y0, x0, y1, C[2]); pl(x1, y0, x1+3, y1, C[3]); pl(x0-3, y1-2, x1+3, y1+5, C[2]); a[y1-2, x0-3:x1+3, :3] = C[4]; a[y1-1, x0-3:x1+3, :3] = C[3]; a[y1+3:y1+5, x0-3:x1+3, :3] = C[1]
        for u in (x0+28, x0+61): a[y1-2:y1+5, u, :3] = 0
        for u in (x0-3, x1-1): a[y0-5:y0, u-1:u+5] = (0, 0, 0, 255); a[y0-4:y0, u:u+4, :3] = C[3]; a[y1-5:y1+6, u-1:u+5] = (0, 0, 0, 255); a[y1-4:y1+5, u:u+4, :3] = C[3]; a[y1-4, u:u+4, :3] = C[4]; a[y1-4:y1+5, u, :3] = C[2]
    else:
        T = np.array([c[:3] for c in gam('4a4640 7c766c a49c8e c4bcac e4dcca')])
        def b(u, v, l, h): ES.pose_(a, ES.bloc(l, h, T), u, v)
        r = random.Random(4)
        for v, hh in ((y0-6, 6),):
            u = x0-5
            while u < x1+4: l = min(r.randint(10, 16), x1+5-u); l = x1+5-u if x1+5-u-l < 8 else l; b(u, v, l-1, hh); u += l
        for u in (x0-5, x1-1+1):
            v = y0+1
            while v < y1-3: k = min(r.randint(9, 13), y1-2-v); k = y1-2-v if y1-2-v-k < 6 else k; b(u, v, 5, k-1); v += k
        u = x0-5
        while u < x1+4: l = min(r.randint(11, 17), x1+5-u); l = x1+5-u if x1+5-u-l < 8 else l; b(u, y1-2, l-1, 9); u += l
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
def toit_(a, b, D, z): return toit(a, b, D, z, 'plaines', stade=2, e=4, dx=4)
# ─── B : le rucher ───
RUCHE = ('......kkkkk......', '....kkEDEDDkk....', '...kDEEDEDDCDk...', '..kCCkkCkCkkCBk..', '..kDEDEDEDDCDCk..', '.kDEEDEEDEDDCDCk.', '.kCCkCCkCCkCkCBk.', '.kDEEDEDEEDDCDCk.', 'kDEDEEDEDEDDCDCCk', 'kCCkCCkkkkkCkCCBk', 'kDEDEDknnnkDDCDCk', 'kDDEDDknnnkDCDCCk', 'kBCCBCCkkkCBCCBBk', '.kkkkkkkkkkkkkkk.')
def ruches(im, L):
    T = {**lettres('ABCDE', BLE), 'n': (30, 16, 8, 255)}
    for x, y in L: pose(im, x, y, RUCHE, T)
    for x, y in L: [im.putpixel((x+i, y+j), c) for i, j, c in ((11, -15, BLE[4]), (12, -15, N), (-10, -19, BLE[4]), (-9, -19, N), (3, 5, BLE[3]), (4, 5, N))]      # trois abeilles
def planche_(im, x0, x1, y, h=9):
    """un banc : une planche et ses pieds"""
    d = ImageDraw.Draw(im); o = Image.new('RGBA', im.size); ImageDraw.Draw(o).rectangle((x0-3, y-2, x1-3, y+2), fill=(0, 0, 0, 80)); im.alpha_composite(o); d = ImageDraw.Draw(im)
    for x in (x0+3, x1-7): d.rectangle((x, y-h, x+5, y+1), fill=N); d.rectangle((x+1, y-h, x+4, y), fill=B4[2]); d.line((x+4, y-h, x+4, y), fill=B4[3])
    d.rectangle((x0, y-h-6, x1, y-h+2), fill=N); d.rectangle((x0+1, y-h-5, x1-1, y-h-2), fill=B4[3]); d.line((x0+1, y-h-5, x1-1, y-h-5), fill=B4[4]); d.rectangle((x0+1, y-h-1, x1-1, y-h+1), fill=B4[1]); [im.putpixel((x, y-h-3), B4[2]) for x in range(x0+4, x1-2, 5)]
def abri(n):
    """un petit toit de tuiles sur quatre poteaux, contre la pluie"""
    a, b = -n, n; return rends([pave(u, u+4, v, v+4, 0, 40, FONCE, axe='z', g=groupe(), dt=1) for u in (a, b-4) for v in (-18, -4)]+[pave(a, b, -19, -16, 0, 40, CHENE, axe='z', lame=6, g=groupe(), dt=0)]+usage('maison')(toit_)(a, b, 18, 40), 130, 110, bas=20)
def rucher(s):
    import moisson as MO, monde as MD, arbres as A
    im = vide(); r = random.Random(s); y0 = SOL-(44 if s < 3 else 50)
    im.alpha_composite(MD.arbre_('6C').crop((A.CX-34, A.SOL-84, A.CX+34, A.SOL+8)), (CX+(-6, -4, 8)[s-1], SOL-100))
    if s == 1: planche_(im, CX-36, CX-10, SOL-6); ruches(im, [(CX-23, SOL-17)])
    if s == 2: planche_(im, CX-46, CX+2, SOL-6); ruches(im, [(CX-34, SOL-17), (CX-11, SOL-17)])
    if s == 3: q = abri(34); colle(im, q, CX-13, SOL-8); planche_(im, CX-43, CX+18, SOL-7); ruches(im, [(CX-32, SOL-18), (CX-12, SOL-18), (CX+8, SOL-18)])
    for k in range((0, 7, 15, 26)[s]): MO.fleur(im, CX-46+r.randint(0, 92), SOL+r.randint(-4, 6), ('coquelicot', 'bleuet')[k % 2] if 'bleuet' in MO.FLEURS else 'coquelicot', k)
    return im
# ─── C : la cour de travail ───
def travail(s):
    from facades import linge
    im = vide(); ombre(im, CX-20, SOL-4, 24, 5) if 0 else None
    if s > 1:      # la lessive, au fond
        y = SOL-30 if s < 3 else SOL-16; x0 = CX-44 if s < 3 else CX+2; p = CO.piquet(40, 2.6); [colle(im, p, x, y) for x in (x0, CX+47)]; linge(im, x0+1, CX+47, y-36, [BLANC, PAYS['plaines']['tissu'], BLANC, gam('5a3416 8a5628 b87c44 dca468 f4d0a0')])
    if s < 3: billot(im, CX-26, SOL-4); [colle(im, CO.buche(k), CX+14+dx, SOL-4+dy) for k, dx, dy in ((0, 0, 0), (1, 20, 4), (2, 9, -7))]
    if s == 3:
        q = bucher(); colle(im, q, CX-24, SOL-10); billot(im, CX+26, SOL-1)
    return im
def billot(im, x, y):
    """le billot et sa hache, plantée"""
    ombre(im, x-1, y, 11, 4); T = {**lettres('BCDE', B4, 1), 'F': (150, 168, 196, 255), 'G': (214, 226, 240, 255), 'H': (94, 108, 136, 255)}
    pose(im, x, y, ('..............kkk....', '.............kDEk....', '............kDEk.....', '...........kDEk......', '...kkkk...kDEk.......', '..kGFFHkkkDEk........', '..kGFFFFFkCk.........', '..kGGFFHkkk..........', '...kkGFkkkkkk........', '.kkEEkkEDEEDDkkk.....', 'kEEDEDDEEDEDEDDEk....', 'kDEEDEEDDEDDEDDDk....', '.kkDDEDDEDDDDkkk.....', 'kCkkkkkkkkkkkkkCk....', 'kCDCCDCCDCCDCCDCk....', 'kCDCCDCCBCCDCCDDk....', 'kBCCBCCCBCCCBCCCk....', '.kBCCBCCBCCBCCCk.....', '..kkkkkkkkkkkkk......'), T)
@functools.lru_cache(None)
def bucher():
    """le bois de l'hiver, rangé sous un petit toit"""
    a, b = -24, 24; L = [pave(u, u+4, v, v+4, 0, 34, FONCE, axe='z', g=groupe(), dt=1) for u in (a, b-4) for v in (-16, -3)]+[pave(a, b, -17, -14, 0, 34, CHENE, axe='z', lame=6, g=groupe(), dt=0)]+usage('recolte')(toit_)(a, b, 17, 34)
    def f(im, ox, oy):      # les bûches, toutes entre les poteaux, chaque rang posé dans le creux de l'autre
        T = lettres('BCDE', B4, 1); r = random.Random(3)
        for k in range(4):
            for i in range(5-k % 2):
                pose(im, ox-15+i*8+(k % 2)*4, oy-k*7, r.choice((('..kkkkk..', '.kDEEEDk.', 'kDECCEEDk', 'kDCEECEDk', 'kDCEECEDk', 'kDECCEDCk', 'kCDEEDDCk', '.kCDDCCk.', '..kkkkk..'), ('..kkkkk..', '.kDEEDCk.', 'kDEEDEDCk', 'kDEDCDEDk', 'kEEDCDEDk', 'kDEEDEEDk', 'kCDEEEDCk', '.kCCDDCk.', '..kkkkk..'))), T)
    return rends(L, 110, 90, bas=20, peint=[f])
SORTES = {'potager': ('A', 'le potager', potager), 'rucher': ('B', 'le rucher', rucher), 'travail': ('C', 'la cour de travail', travail)}
@functools.lru_cache(None)
def cour(sorte, stade): return SORTES[sorte][2](stade), CX, SOL
def planche():
    from base import ecrit
    from paysages import Lieu
    CW, CH = 268, 186; o = Lieu((CW*3)//16+3, (CH*3)//16+2).rend().convert('RGBA').crop((0, 0, CW*3+12, CH*3))
    for j, (k, (l, nom, _)) in enumerate(SORTES.items()):
        for s in (1, 2, 3):
            X, Y = (s-1)*CW, j*CH; im, ox, oy, _ = BG.maison(s, 'plaines', 0); x, y = X+(72 if s < 3 else 66), Y+164; o.alpha_composite(im.crop((max(0, ox-70), max(0, oy-140), ox+90, oy+16)), (x-min(ox, 70), y-min(oy, 140))); q, cx, cy = cour(k, s); o.alpha_composite(q, (X+(192 if s < 3 else 197)-cx, y-4-cy))
    o = o.resize((o.width*2, o.height*2), 0)
    for j, (l, nom, _) in enumerate(SORTES.values()): ecrit(o, 12, j*CH*2+10, f'{l}. {nom}')
    [ecrit(o, (s-1)*CW*2+(180 if s == 1 else 12), 10 if s > 1 else 10, f'stade {s}') for s in (2, 3)]; return o
if __name__ == '__main__': o = planche(); o.convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'kit', 'cours.png')); print(o.size)
