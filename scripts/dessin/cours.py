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
# ─── C : la cour de travail ─── (R, 28/12 : « ma préférée c'est la troisième mais faut la retravailler »)
def rondin_(im, x, y, l, w, g):
    """un rondin couché, son écorce fendue, son bout scié : la bûche acceptée (`copies.buche`), sans son moignon"""
    import arbres as A
    dest, X_, Y_ = im, x, y; im, x, y = CO.vide(); A.bois(im, [[(x-l, y-w, w), (x, y-w+.4, w*.98), (x+l, y-w, w*.95)]], A.ECORCE, 0, g); px = im.load()
    for k in range(6):
        a, b = x-l+4+round(k*(2*l-9)/6), y-round(w*(.5+(k*7 % 5)*.28))
        for i in range(3+k % 3): px[a+i, b] in A.ECORCE and px.__setitem__((a+i, b), A.ECORCE[max(0, A.ECORCE.index(px[a+i, b])-1)])
    CO.coupe(im, x+l, y-w, 2.6, w-.3); colle(dest, (im, x, y), X_, Y_)
def grumes(im, x, y):
    """trois rondins à fendre : deux par terre, le troisième posé dans leur creux ; du fond vers l'avant, puis celui du dessus"""
    ombre(im, x-1, y, 25, 4); rondin_(im, x+3, y-9, 20, 5.4, 3); rondin_(im, x-2, y, 21, 5.8, 1); rondin_(im, x+1, y-12, 18, 5.2, 5)
FER_ = gam('3c4456 5c6880 8894ac c4ccd8 eef2f8')
def hache(im, x, y):
    """la hache du bûcheron, le fer planté dans le bois, le manche en l'air"""
    pose(im, x+9, y, ('...............kkk..', '..............kEDk..', '.............kEDCk..', '............kEDCk...', '...........kEDCk....', '..........kEDCk.....', '....kk...kEDCk......', '...k43kkkEDCk.......', '..k4433k2DCk........', '.k44332221k.........', 'k443322110k.........', 'k43322110k..........', '.k322110k...........', '..k2110k............', '...kkkk.............'), {**lettres('CDE', B4, 1), **lettres('01234', FER_)})
def billot(im, x, y):
    """le billot : un gros tronçon debout, l'écorce en côtes, le pied qui s'évase ; son dessus scié, ses cernes, les entailles de la hache ; deux quartiers fendus et des éclats autour"""
    import arbres as A
    ombre(im, x-1, y-1, 16, 4); px = im.load(); T = A.ECORCE; h, rx, ry = 11, 12, 4.6; yc = y-h-2
    for a in range(-rx-2, rx+3):
        for b in range(0, h+6):
            e = rx+(1 if b > h-3 else 0)+(1 if b > h-1 else 0); v = a/e
            if abs(v) > 1: continue
            f = b-ry*math.sqrt(max(0, 1-min(1, abs(a)/rx)**2))      # la profondeur sous le bord du dessus
            if f < -1 or f > h: continue
            k = 0 if v < -.62 else 1 if v < -.1 else 2 if v < .55 else 3 if v < .86 else 2; c = (a*5+3) % 7; k = max(0, k-1) if c in (0, 4) and (b+a) % 9 > 1 else k; px[x+a, yc+b] = T[k] if abs(v) < 1-1/e and f < h-1 else N
    CO.coupe(im, x, yc, rx, ry)
    for a, b, n in ((-6, -1, 4), (-3, 2, 5), (2, -2, 3)): [px.__setitem__((x+a+i, yc+b-(i > n//2)), CO.COEUR[0]) for i in range(n)]
    hache(im, x-2, yc+1)
def quartier(im, x, y, s=1): pose(im, x, y, ('....kkkkkkkk.', '..kkEDDEDDDEk', '.kEEkDCDDCDDk', 'kEDDEkCCDCCCk', 'kDEDDkBCBBCBk', '.kkkkkkkkkkk.'), lettres('BCDE', B4, 1), s)      # une bûche fendue : sa face claire, son écorce
def eclats(im, x, y, n, g=0): r = random.Random(g); [[im.putpixel((x+u+i, y+v), B4[4 if i else 3]) for i in range(r.choice((1, 2, 2, 3)))] for u, v in ((r.randint(-20, 20), r.randint(-3, 5)) for _ in range(n))]
def poteau(im, x, y, h):
    """un poteau équarri et son chapeau à quatre pans, qui le garde de la pluie (R, 28/12 : « tu peux mettre un chapeau au morceau de bois ? »)"""
    ombre(im, x-1, y, 6, 2); d = ImageDraw.Draw(im); d.rectangle((x-3, y-h, x+3, y), fill=N); [d.line((x+i, y-h, x+i, y-1), fill=B4[k]) for i, k in ((-2, 1), (-1, 2), (0, 2), (1, 3), (2, 2))]; [im.putpixel((x+i, y-z), B4[1]) for i, z in ((0, 8), (0, 9), (0, 10), (1, 17), (1, 18), (-1, 24), (-1, 25))]
    d.rectangle((x-3, y-3, x+3, y), fill=N); d.line((x-2, y-3, x+2, y-3), fill=T4[2]); d.line((x-2, y-2, x+2, y-2), fill=T4[1]); d.line((x-2, y-1, x+2, y-1), fill=T4[0])
    pose(im, x, y-h+2, ('.....k.....', '....kEk....', '...kDEDk...', '..kCDEDCk..', '.kCCDEDCCk.', 'kBBCCDCCBBk', 'kkkkkkkkkkk', '.kAABBBAAk.', '..kkkkkkk..'), lettres('ABCDE', B4))
def lessive(im, x0, x1, y, h=38, T=None):
    """une corde entre deux poteaux, le linge qui sèche, tenu par ses pinces ; il pend, son bas est à l'ombre"""
    T = T or [BLANC, PAYS['plaines']['tissu'], BLANC, gam('5a3416 8a5628 b87c44 dca468 f4d0a0')]; d = ImageDraw.Draw(im); o = Image.new('RGBA', im.size); ImageDraw.Draw(o).rectangle((x0+5, y-2, x1-8, y+1), fill=(0, 0, 0, 70)); im.alpha_composite(o); [poteau(im, x, y, h) for x in (x0, x1)]; d = ImageDraw.Draw(im)
    z = y-h+7; L = x1-x0-7; n = max(2, L//12); w = (L-1)//n-2; c = lambda x: z+round(2.2*(1-((x-(x0+x1)/2)/((x1-x0)/2))**2))
    [im.putpixel((x, c(x)), N) for x in range(x0+4, x1-3)]
    for k in range(n):
        a = x0+4+(L-n*(w+2)+2)//2+k*(w+2); t = T[k % len(T)]; H = (19, 23, 17, 21)[k % 4]; v = c(a+w//2)
        d.rectangle((a, v, a+w-1, v+H), fill=N); d.rectangle((a+1, v+1, a+w-2, v+H-1), fill=t[2])
        for u in range(1, w-1): q = (u*3+k) % 7; k_ = 1 if q in (0, 1) else 3 if q == 4 else 2; d.line((a+u, v+4+q % 3, a+u, v+H-1), fill=t[k_])
        d.line((a+1, v+1, a+w-2, v+1), fill=t[3]); d.line((a+1, v+2, a+w-2, v+2), fill=t[2]); d.line((a+1, v+H-3, a+w-2, v+H-3), fill=t[1]); d.line((a+1, v+H-1, a+w-2, v+H-1), fill=t[1]); [im.putpixel((a+u, v+j), B4[4] if j < 1 else B4[2]) for u in (2, w-3) for j in (-1, 0, 1)]
def panier(im, x, y):
    """le panier à linge, un drap qui dépasse"""
    ombre(im, x-1, y, 10, 2); pose(im, x, y, ('.....kkkkkkk.....', '...kk4433443kk...', '..k334423443322k.', '.kE3312234421133Ek', 'kEDkk1223321kkkEDk', 'kDCDDkkkkkkkDDEDCk', 'kCBDDCEDDCEDDCDCBk', '.kDCBDDCBDDCBDDCk.', '.kBDDCBDDCBDDCBDk.', '.kDCBDDCBDDCBDDCk.', '..kBCCBBCCBBCCBk..', '...kkkkkkkkkkkk...'), {**lettres('BCDE', gam('5a3416 7e5024 a87238 d09c58')), **lettres('01234', BLANC)})
@functools.lru_cache(None)
def stere(w, h, g=2):
    """le bois rangé, vu du bout : des rondins et des quartiers de toutes les tailles, serrés les uns contre les autres ; chacun a son écorce, son bois clair, ses cernes et sa fente"""
    r = random.Random(g); P = []; pas = 9.2; j = 0; y = h-4.4
    while y > -2:
        x = 4.2+(pas/2 if j % 2 else 0)
        while x < w: P.append((x+r.uniform(-.8, .8), y+r.uniform(-.6, .6), r.uniform(-.7, .9), r.randrange(99))); x += pas
        y -= pas*.84; j += 1
    Y, X = np.mgrid[:h, :w]; D = np.stack([np.hypot(X-a, Y-b)-c for a, b, c, _ in P]); A_ = np.argsort(D, 0)[:2]; d0, d1 = np.take_along_axis(D, A_, 0); q = A_[0]; e = (d1-d0)/2; cx, cy, gr = (np.array([p[i] for p in P])[q] for i in (0, 1, 3)); dx, dy = X-cx, Y-cy; e = np.minimum(e, np.minimum(np.minimum(X+.6, w-.4-X), h-.4-Y)); l = (dx-dy)*.5
    k = np.where(e < .5, 0, np.where(e < 1.15, np.where(l > .8, 2, 1), np.where(l > 1.3, 5, np.where(l < -1.8, 3, 4)))); c = np.hypot(dx, dy); k = np.where((e >= 1.2) & (np.abs(c-2.3) < .5) & (gr % 3 != 0), 3, k); k = np.where((c < .8) & (e > 1.2), 2, k); an = gr*.7; f = np.abs(dx*np.sin(an)-dy*np.cos(an)); k = np.where((e > 1.1) & (f < .55) & (dx*np.cos(an)+dy*np.sin(an) > .5) & (gr % 2 == 0), 2, k)
    haut = np.array([min(p[1]-p[2] for p in P if abs(p[0]-x) < 4.6)-3.4 for x in range(w)]); vide_ = Y < np.maximum(1, haut)[None]; a = np.zeros((h, w, 4), np.uint8); a[..., :3] = np.array([c_[:3] for c_ in (N, *gam('4a2610 7a4a22 b07a3e d8a35c f0cc8c'))], np.uint8)[k]; a[..., 3] = 255; a[Y < 6, :3] = (a[Y < 6, :3]*.74).astype(np.uint8); a[Y < 3, :3] = (a[Y < 3, :3]*.8).astype(np.uint8); a[vide_] = (30, 16, 8, 255); return Image.fromarray(a, 'RGBA')
@functools.lru_cache(None)
def bucher(n=25):
    """le bois de l'hiver, sous un appentis : le toit de bardeaux des granges, un mur de planches au fond, deux poteaux ; le bois remplit tout l'espace entre eux"""
    a, b = -n, n; h = 33; L = [pave(u, u+4, v, v+4, 0, h, FONCE, axe='z', g=groupe(), dt=1) for u in (a, b-4) for v in (-16, -3)]+[pave(a, b, -17, -14, 0, h, CHENE, axe='z', lame=6, g=groupe(), dt=0), pave(a+4, b-4, -3, 1, 0, 3, FONCE, g=groupe(), dt=0)]+usage('recolte')(toit_)(a, b, 17, h)
    def f(im, ox, oy): q = stere(2*n-9, 27); im.paste(q, (ox-n+5, oy-28))
    return rends(L, 2*n+70, 90, bas=20, peint=[f])
def travail(s):
    im = vide()
    if s == 1: billot(im, CX-26, SOL-3); quartier(im, CX-39, SOL+3); eclats(im, CX-26, SOL+1, 9); grumes(im, CX+20, SOL-2)
    if s == 2: colle(im, bucher(), CX-20, SOL-9); billot(im, CX+30, SOL-2); quartier(im, CX+16, SOL+3); quartier(im, CX+45, SOL+2, -1); eclats(im, CX+30, SOL+2, 11, 2)
    if s == 3: colle(im, bucher(), CX-28, SOL-9); lessive(im, CX+14, CX+57, SOL-30); panier(im, CX+24, SOL-20); billot(im, CX+42, SOL); quartier(im, CX+26, SOL+4); eclats(im, CX+40, SOL+4, 9, 4)
    return im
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
