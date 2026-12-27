"""Les bâtiments du port posés dans l'eau : des navires, vus du dehors, à quai (la boîte à outils : `facades.py`). La proue est à droite, comme à l'intérieur (`navire.py`).
Une coque = un contour vu d'en haut (`contour`), tranché en étages (`tranche`), son bordé, ses préceintes, son plat-bord ; dessus, des gaillards (`gaillard`), des mâts à voile ferlée (`mat`), une passerelle vers le quai. NAVIRES[nom](stade) ; python3 flotte.py <png> <nom:stade> …"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facades import *
from volumes import NOIR
import meubles as M, peche
from meubles import BRAISE, CORDE
BORDE = gam('38200e 6a401e 966030 bc8448 deac70'); PONT = gam('5a3c22 805a34 a47c4c c49c68 dcbc8c'); TOILE = gam('8a7c6c b4a690 d8ccb4 f0e8d4 fffaf0'); NOIRE = gam('121016 24202a 3a3442 565060 7a7484')
def contour(L, l, pointe=.9, poupe=.34):
    """le bateau vu d'en haut : la poupe arrondie à gauche, la proue pointue à droite ; le bord du quai est en y = 0"""
    a, b, c = -L/2, L/2, -l/2; q = l*poupe; p = l*pointe; av = [(a, c+l*.22), (a+q*.35, -l*.12), (a+q, 0), (b-p, 0), (b-p*.55, -l*.12), (b-p*.2, -l*.3), (b, c)]; return av+[(x, -l-y) for x, y in reversed(av[:-1])]
def aretes(P):
    """les côtés du contour : la normale vers le dehors, la distance ; la proue est plus penchée que les flancs"""
    n = len(P); R = []
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[(i+1) % n]; v = np.array((y1-y0, -(x1-x0)), float); v /= np.linalg.norm(v); m = np.mean(P, 0); v = v if v @ (np.array(P[i])-m) > 0 else -v; R.append((v[0], v[1], v @ np.array(P[i]), .2+.5*max(0, v[0])**2))
    return R
def tranche(P, H, z0, z1, m=BORDE, gros=0, t='bois', x0=None, x1=None, g=None, **k):
    """une tranche du bateau, de z0 à z1 : la coque s'évase jusqu'à H ; gros : ce qu'elle dépasse ; x0, x1 : seulement un bout (un gaillard)"""
    L = []
    for a, b, d, p in aretes(P):
        p = 0 if z0 >= H else p; v = np.array((a, b, -p)); w = np.linalg.norm(v); L.append((*(v/w), (d-p*H+gros)/w))
    L += [(0, 0, 1, z1), (0, 0, -1, -z0)]+([(1, 0, 0, x1)] if x1 is not None else [])+([(-1, 0, 0, -x0)] if x0 is not None else []); return taille(L, m, t, g or groupe(), **{**dict(lame=5, dt=1), **k})
def bastingue(P, H, z, h=8, m=BORDE, x0=None, x1=None, trou=None, lisse=FONCE, e=2.4):
    """le plat-bord : un mur bas qui suit le contour, coupé là où passe la passerelle (trou) ; ce qui est devant montre son dehors"""
    L = []; g, q = groupe(), groupe(); n = len(P); X0, X1 = -1e4 if x0 is None else x0, 1e4 if x1 is None else x1; A_ = aretes(P)
    for i in range(n):
        p, r = np.array(P[i], float), np.array(P[(i+1) % n], float); a, b, d, s = A_[i]; t = (r-p)/np.linalg.norm(r-p); u, v = sorted((float(t @ p), float(t @ r)))
        for c0, c1 in ([(-1e4, trou[0]), (trou[1], 1e4)] if trou and b > .9 else [(-1e4, 1e4)]):
            dec = s*min(0, z-H); base = [(a, b, 0, d+dec), (-a, -b, 0, -d-dec+e), (t[0], t[1], 0, v+.6), (-t[0], -t[1], 0, -u+.6), (1, 0, 0, min(X1, c1)), (-1, 0, 0, -max(X0, c0))]
            if max(X0, c0, min(p[0], r[0])) < min(X1, c1, max(p[0], r[0]))+.01: L += [taille(base+[(0, 0, 1, z+h), (0, 0, -1, -z)], m, 'bois', g, lame=4, dt=1), taille([(k[0], k[1], 0, k[3]+(1. if j < 2 else 0)) for j, k in enumerate(base)]+[(0, 0, 1, z+h+2), (0, 0, -1, -z-h)], lisse, 'uni', q, dt=1)]
    return L
def coque(L, l, H, tissu=VIOLET, accent=CYAN, stade=1, ferrures=True, trou=None, m=BORDE, pointe=.9):
    """la coque entière : le bordé, deux préceintes sombres, un liston aux couleurs, le pont, le plat-bord ; au stade 2, du cuivre à la flottaison ; au 3, des ferrures"""
    P = contour(L, l, pointe); K = [tranche(P, H, 0, H, m, graine=5), tranche(P, H, H-5, H-1, tissu, .9, 'uni', dt=1), tranche(P, H, H-6.4, H-5, accent, 1.1, 'uni', dt=0), tranche(P, H, H*.42, H*.42+3.4, FONCE, 1.4, graine=3)]
    if stade > 1: K.append(tranche(P, H, 0, 5, M.CUIVRE, .8, 'uni', dt=lambda A, B: np.where((np.floor(A).astype(int)+1000) % 11 == 0, -1, 0)))
    if stade > 2 and ferrures: K += [tranche(P, H, H*.42-1, H*.42+4.4, FER, 1.8, 'fer', x0=x, x1=x+9, dt=0) for x in np.arange(-L/2+34, L/2-l*.7, 46)]
    K.append(tranche(P, H, H-1, H, PONT, -1.4, lame=5, dt=0, graine=2)); return K+bastingue(P, H, H, trou=trou), P
def gaillard(P, H, z0, z1, x0, x1, m=BORDE, tissu=VIOLET, face=None, garde=True):
    """un étage de plus, à la poupe ou à la proue : il suit la coque, et porte son propre pont"""
    L = [tranche(P, H, z0, z1, m, x0=x0, x1=x1, graine=8), tranche(P, H, z1-3, z1-.6, tissu, 1, 'uni', x0=x0, x1=x1, dt=1), tranche(P, H, z1-1, z1, PONT, -1, x0=x0, x1=x1, lame=5, dt=0, graine=4)]; return L+(bastingue(P, H, z1, 7, m, x0, x1) if garde else [])
def cabine(x0, x1, y0, y1, z, h, stade=1, pays='port', pente=.55, tuiles=None):
    """une cabane posée sur le pont, son toit de bardeaux"""
    m, t, k = (PLANCHE, 'bois', dict(lame=5)) if stade < 3 else (BORDE, 'bois', dict(lame=5)); L = [pave(x0, x1, y0, y1, z, z+h, m, t, g=groupe(), dt=1, graine=9, **k)]; q = groupe(); L += [pave(a, a+4, y1, y1+1.4, z, z+h, FONCE, axe='z', g=q, dt=1) for a in (x0, x1-4)]+[pave(x0, x1, y1, y1+1.6, z+h-4, z+h, FONCE, g=q, dt=1)]
    if stade > 2: L.append(pave(x0-.8, x1+.8, y1, y1+2.2, z+h-7, z+h-4, FER, 'fer', g=groupe(), dt=0))
    T = toit(x0, x1, y1-y0, z+h, pays, y=y1, p=pente, e=4, dx=5)
    if tuiles: T[0]['m'] = tuiles; T[1].update(m=OR, t='uni')
    return L+T
def mat(x, y, z, h, voile=TOILE, l=46, k=1, vergue=None, T=VIOLET):
    """un mât, sa hune, ses vergues et leur voile serrée dessus par des garcettes"""
    L = [tour(x, y, z, z+h, ((z, 3.4), (z+h, 1.8)), CHENE, 'uni', g=groupe(), k_=.8, dt=1), tour(x, y, z, z+3, ((z, 6), (z+3, 5)), FONCE, 'uni', g=groupe(), k_=.8, dt=1)]
    for i, (v, w) in enumerate(((z+h*.56, l), (z+h*.86, l*.7))[:k] if vergue is None else vergue):
        L.append(rondin(x-w/2, x+w/2, y+4, v, 1.8, FONCE, 'uni', g=groupe(), dt=1)); g = groupe(); n = max(3, round(w/9)); a = w-7
        L += [rondin(x-a/2+a/n*j, x-a/2+a/n*(j+1), y+5.4, v-3.2, 3.1 if j % 2 else 3.7, voile, 'uni', g=g, dt=lambda A, B: np.where((np.floor(A).astype(int)+1000) % 5 == 0, -1, 0)) for j in range(n)]
        L += [rondin(x-a/2+a/n*j-.8, x-a/2+a/n*j+.8, y+5.6, v-2.8, 4.4, CORDE, 'uni', g=groupe(), dt=0) for j in range(1, n)]
    return L
def beaupre(P, H, l=40): x = max(p[0] for p in P); y = -(max(-p[1] for p in P))/2; return [penche((x+l/2-10, y, H+12), (l, 3.6, 3.6), ry=-20, m=CHENE, t='uni', g=groupe(), dt=1)]
def passerelle(x, H, w=15, l=30):
    """la planche qui descend du pont au quai, ses tasseaux"""
    p = (H-3)/l; g = groupe(); L = [taille([(0, p, 1, H+.5), (0, -p, -1, -H+2.5), (1, 0, 0, x+w/2), (-1, 0, 0, -x+w/2), (0, 1, 0, l), (0, -1, 0, 3)], PONT, 'bois', g, axe=(0, 1, 0), lame=5, dt=0)]; return L+[taille([(0, p, 1, H+1.6), (0, -p, -1, -H-.2), (1, 0, 0, x+w/2-1), (-1, 0, 0, -x+w/2-1), (0, 1, 0, y+1.6), (0, -1, 0, -y)], FONCE, 'uni', g, dt=0) for y in range(4, l-2, 6)]
def planche_nord(x, l, H, w=15, k=58):
    """la même, du côté du large : elle passe par-dessus le plat-bord du fond et descend sur un quai au nord du navire"""
    p = (H+7)/k; g = groupe(); L = [taille([(0, -p, 1, H+12+p*l), (0, p, -1, -H-10-p*l), (1, 0, 0, x+w/2), (-1, 0, 0, -x+w/2), (0, 1, 0, -l+4), (0, -1, 0, l+k)], [*PONT[1:], PONT[-1]], 'uni', g, dt=1)]
    return L+[taille([(0, -p, 1, H+13+p*l), (0, p, -1, -H-11-p*l), (1, 0, 0, x+w/2-1), (-1, 0, 0, -x+w/2-1), (0, 1, 0, -l-y+1), (0, -1, 0, l+y)], FONCE, 'uni', g, dt=0) for y in range(8, k-2, 13)]
def haubans(im, ox, oy, x, z, P, X, H, y=0):
    """les cordages : du haut du mât au plat-bord, et leurs enfléchures"""
    d = ImageDraw.Draw(im); t = (ox+x, oy-round(P/2)-z); B = [(ox+a, oy+y-H-9) for a in X]; [d.line((*t, *b), fill=N) for b in B]; n = 9
    for j in range(3, n): u = j/n; a, b = B[0], B[-1]; f = lambda c: (round(t[0]+(c[0]-t[0])*u), round(t[1]+(c[1]-t[1])*u)); d.line((*f(a), *f(b)), fill=N)
def flamme(im, x, y, T, l=26):
    """la longue flamme en haut du mât"""
    d = im.load()
    for i in range(l): h = max(1, round(5*(1-i/l))); o = round(np.sin(i*.34)*1.6); [d.__setitem__((x+i, y+o+j), N if j in (-1, h) or i == l-1 else T[3 if j == 0 else 2 if i % 9 < 6 else 1]) for j in range(-1, h+1) if 0 <= x+i < im.width and 0 <= y+o+j < im.height]
def ecume(P, H):
    """l'écume le long de la flottaison : posée sur l'eau, sous la coque"""
    A_ = aretes(P)
    def f(im, ox, oy):
        d = im.load()
        for x in range(int(min(p[0] for p in P)), int(max(p[0] for p in P))):
            Y = [(dd-p*H-a*(x+.5))/b for a, b, dd, p in A_ if b > .05]; Z = [(dd-p*H-a*(x+.5))/b for a, b, dd, p in A_ if b < -.05]
            if not Y or min(Y) < max(Z)+2: continue
            y = oy+int(round(min(Y))); s = (x*7+x//5) % 13
            for j, c in ((1, EAU[4] if s < 8 else EAU[3]), (2, EAU[3] if s < 6 else None), (3, EAU[4] if s in (3, 4) else None)):
                if c and 0 <= ox+x < im.width and 0 <= y+j < im.height and d[ox+x, y+j][3] < 255: d[ox+x, y+j] = c
    return f
def monte(L, P, H, W, h, bas=52, peint=()): return rends(L, W, h, bas=bas, peint=[ecume(P, H), *peint])
def sabord(x, z, y=0, r=5): g = groupe(); return [pave(x-r-1.6, x+r+1.6, y, y+1.8, z-r-1.6, z+r+1.6, LAITON, 'uni', g=g, dt=1), pave(x-r, x+r, y, y+2.4, z-r, z+r, VITRE, 'vitre', g=g, dt=1)]
# ─── ce qui sert à bord ───
def barre(x, y, z):
    """la roue du timonier, sur son pied (la roue se peint : `peint_barre`)"""
    g = groupe(); return [pave(x-2.6, x+2.6, y-6, y, z, z+11, CHENE, 'uni', g=g, dt=0), pave(x-4, x+4, y-7, y+1, z, z+2, FONCE, 'uni', g=groupe(), dt=1)]
BARRE = grille(('......kk......', '......kk......', '..kk.kkkk.kk..', '..kkkfeekkkk..', '...kekkkkek...', '..kekkfkkkek..', '..kfkkfkkkfk..', 'kkkekffffkekkk', 'kkkekffffkekkk', '..kfkkfkkkfk..', '..kekkfkkkek..', '...kekkkkek...', '..kkkkeekkkk..', '..kk.kkkk.kk..', '......kk......', '......kk......'), dict(e=CHENE[2], f=CHENE[4]))
def ecoutille(x, y, z, w=26, p=16, fer_=False):
    """une trappe : son cadre, son caillebotis (fer_ : des barreaux, c'est le cachot dessous)"""
    q = groupe(); L = [pave(x-w/2, x+w/2, y-p, y, z, z+4, FONCE, 'bois', g=groupe(), dt=1), pave(x-w/2+3, x+w/2-3, y-p+3, y-3, z+4, z+4.2, NOIR, 'uni', g=q, dt=-2)]; m = FER if fer_ else CHENE
    return L+[pave(a, a+1.6, y-p+3, y-3, z+4.2, z+5, m, 'uni', g=q, dt=0) for a in np.arange(x-w/2+5.4, x+w/2-4, 4.4)]+[pave(x-w/2+3, x+w/2-3, b, b+1.4, z+4.2, z+5, m, 'uni', g=q, dt=0) for b in np.arange(y-p+5.6, y-4, 4.4)]
def echelle(x, y, z0, z1, w=10): g = groupe(); return [pave(a, a+1.8, y, y+2, z0, z1+3, CHENE, 'uni', g=g, dt=1) for a in (x-w/2, x+w/2-1.8)]+[pave(x-w/2+1, x+w/2-1, y+.4, y+1.6, z, z+1.5, CHENE, 'uni', g=g, dt=1) for z in np.arange(z0+3, z1+1, 5)]
def cabestan(x, y, z):
    """le cabestan : on le tourne à plusieurs pour lever l'ancre"""
    g = groupe(); return [tour(x, y, z, z+13, ((z, 7), (z+3, 5), (z+9, 5), (z+10, 7), (z+13, 7)), CHENE, 'douves', g=g, k_=.7, dt=1)]+[penche((x, y, z+11.4), (25, 2, 2), rz=r, m=FONCE, t='uni', g=groupe(), dt=1) for r in (20, 100)]
def chaloupe(x, y, z, L=46, l=17):
    """le canot, retourné sur le pont, prêt à servir"""
    P = [(a+x, b+y) for a, b in contour(L, l, 1.1, .5)]; K = [tranche(P, z+10, z+2, z+9, BORDE, graine=5, lame=4), tranche(P, z+10, z+6, z+8, VIOLET, .8, 'uni', dt=1)]
    for q in bastingue(P, z+10, z+9, 2, e=2, lisse=CHENE): K.append(q)
    return K+[tranche(P, z+10, z+5, z+9.6, PONT, -2, lame=4, dt=-1)]+[pave(x+u, x+u+5, y-l+2, y-2, z+9, z+11, CHENE, 'bois', axe='y', g=groupe(), dt=1) for u in (-11, 6)]
ANCRE = grille(('....kkk....', '...kekfk...', '...kfkek...', '.kkkkfkkkk.', 'kfeeefeeefk', '.kkkkekkkk.', '....kek....', 'kk..kek..kk', 'kfk.kek.kfk', 'kfekkekkefk', '.kfeeeeefk.', '..kkkekkk..', '....kkk....'), dict(e=FER[2], f=FER[4]))
def bouclier(T, A_): return grille(('...kkkkk...', '.kkdeeeekk.', 'kdddeeeeeek', 'kddakkkaeek', 'kddkoOokeek', 'kcdkoOokeek', 'kcdkoookdek', 'kcdakkkaddk', 'kccddddddck', '.kkccccckk.', '...kkkkk...'), dict(c=T[1], d=T[2], e=T[3], a=A_[2], o=OR[2], O=OR[4]))
def peint(o, x, y): return lambda im, ox, oy: colle(im, ox+x, oy+y, o)
def vigie(x, y, z): return [tour(x, y, z, z+11, ((z, 6), (z+11, 9)), CHENE, 'douves', g=groupe(), k_=.6, dt=1), tour(x, y, z+11, z+11.2, ((z, 7), (z+11.2, 7)), FONCE, 'uni', g=groupe(), k_=.6, dt=-1)]
# ─── les navires ───
def barque(stade=1, var=0):
    """la barque des pêcheurs : un banc, deux rames, un panier"""
    L, l, H = 54, 24, 10; P = contour(L, l, 1.1, .5); T = (VIOLET, CYAN, gam('5c1c14 8c2c20 b84830 dc7850 f4ac84'))[var % 3]; K = [tranche(P, H, 0, H-1, BORDE, graine=5, lame=4), tranche(P, H, H-4, H-2, T, .8, 'uni', dt=1)]+bastingue(P, H, H-1, 3, e=2, lisse=CHENE)+[tranche(P, H, H-6, H-4+3.4, PONT, -2, lame=4, dt=-1)]
    K += [pave(x, x+6, -l+2, -2, H-1, H+1.4, CHENE, 'bois', axe='y', g=groupe(), dt=1) for x in (-14, 6)]+[penche((2, -l/2+1, H+3), (40, 1.8, 1.8), rz=0, m=FONCE, t='uni', g=groupe(), dt=1), penche((-20, -l/2+1, H+3), (9, 4.6, 1.6), rz=0, m=FONCE, t='uni', g=groupe(), dt=1)]; return monte(K, P, H, 90, 60, bas=20)
def voilier(stade=2, var=0):
    """les grands bateaux des hors-la-loi : 0, celui du Filet, sombre, la voile bordeaux ; 1, celui de la bande du lac ; +2 : la passerelle vers un quai au nord ; +4 : sans passerelle, au mouillage"""
    st = stade; quai, var = var//2, var % 2; L, l, H = 190, 52, 28; T, A_, V = ((gam('2a0c14 541828 84283c b04c58 d88884'), OR, gam('3c1018 6a1c28 963040 bc5058 dc8c88')), (gam('0c3434 145454 1e7c78 3cb0a4 90dccc'), OR, TOILE))[var]; m = (gam('241a18 40302a 604a3e 846856 a88c74'), BORDE)[var]; K, P = coque(L, l, H, T, A_, st, trou=None if quai else (-12, 5), m=m)
    K += gaillard(P, H, H, H+18, -L/2-20, -50, m, T)+gaillard(P, H, H, H+9, 52, L/2+20, m, T)+cabestan(66, -l/2+3, H+9)+barre(-70, -20, H+18)+ecoutille(12, -20, H)+M.glene(66, -20)[:0]+mat(-22, -l/2, H, 104, V, 60, 2)+mat(36, -l/2, H, 82, V, 44, 1)+beaupre(P, H+12, 44)+(passerelle(-3.5, H) if not quai else planche_nord(12, l, H) if quai == 1 else [])+[k for x in (-70, -57) for k in sabord(x, H+8, -.4, 2.6)]
    return monte(K, P, H, 300, 230, peint=[lambda im, ox, oy: haubans(im, ox, oy, -22, H+45, l, (-42, -34), H), lambda im, ox, oy: haubans(im, ox, oy, 36, H+34, l, (19, 27), H), peint(BARRE, -70, -20-H-24), peint(ANCRE, 62, -8), lambda im, ox, oy: flamme(im, ox-21, oy-l//2-H-106, T)])
def porte_(x, y, z, w=16, h=26):
    L = porte(x, w=w, h=h, stade=1, z=0)[:-1]; PORTES[-1] = ('navire', round(x-w/2), round(y-z-h), round(x+w/2), round(y-z)+2, False); return [dict(q, **{k: q[k]+z for k in ('z0', 'z1')}, y0=q['y0']+y, y1=q['y1']+y) for q in L]
def fen_(x, y, z, w=13, h=13, stade=1, T=VIOLET, volets=False): return fenetre(x, z, y=y, w=w, h=h, stade=1, T=T, volets=volets)
def ens_(x, y, z): return [dict(q, y0=q['y0']+y, y1=q['y1']+y) for q in enseigne(x, z)]
def taverne(stade=1, pays='port', var=0):
    """le Gosier salé : une grosse coque ventrue, deux étages de cabines, la fumée du poêle, l'enseigne à la chope"""
    L, l, H = 210+34*stade, 66, 26; a = -L/2; K, P = coque(L, l, H, stade=stade, trou=(-10, 10)); y = -20; K += cabine(a+26, 56, -l+10, y, H, 34, stade)+passerelle(0, H, 19); z = H+34
    w1 = 10; K += cabine(a+34, -14, -l+14, y-6, H+34, 30, stade) if stade > 1 or 1 else []
    K += porte_(0, y, H, 20, 27)+sum((fen_(x, y, H+11, 16, 14, stade) for x in np.linspace(a+42, -34, 2+(stade > 1)+(stade > 2))), [])+fen_(30, y, H+11, 16, 14)+sum((fen_(x, y-6, H+44, 12, 13, T=VIOLET, volets=stade > 1) for x in np.linspace(a+52, -34, 2+(stade > 2))), [])
    K += ens_(48, y, H+13)+cheminee(44, -42, H+30, H+84, 'port', stade, w=11)+mat(L/2-60, -l/2, H, 118, TOILE, 50, 2)+cabestan(L/2-32, -l/2+3, H)+beaupre(P, H+10, 36)+M.lanterne(-16, y+1, H+22)
    return monte(K, P, H, L+90, 240, peint=[lambda im, ox, oy: icone(im, ox+48, oy+y-H-12, 'chope'), lambda im, ox, oy: peint(ANCRE, L//2-44, -7), lambda im, ox, oy: flamme(im, ox+L//2-59, oy-l//2-H-120, VIOLET)])
def herboristerie(stade=1, pays='port', var=0):
    """le pont est un jardin : des bacs de plantes, une serre vitrée, l'alambic qui dépasse"""
    L, l, H = 190+30*stade, 60, 22; a = -L/2; K, P = coque(L, l, H, stade=stade, trou=(-9, 9), tissu=VIOLET, accent=gam('1c5c2a 2f8c3c 54bc58 8ce07c d0f8b0')); y = -20; K += cabine(-26, 30, -l+8, y, H, 32, stade)+passerelle(0, H)+porte_(0, y, H, 18, 25); X = []
    x0, x1 = a+22, -33; g = groupe(); K += [pave(x0, x1, -l+10, y-2, H, H+9, BRIQUE, 'maconne', h=4, l=8, g=groupe(), dt=1), pave(x0+1, x1-1, -l+11, y-3, H+9, H+27, VITRE, 'vitre', g=g, dt=1)]+[pave(x, x+1.6, y-3, y-1.6, H+9, H+27, FER if stade > 2 else CHENE, 'uni', g=g, dt=1) for x in np.linspace(x0+1, x1-2.6, 3+stade)]+[pave(x0, x1, y-3, y-1.2, H+17, H+18.6, CHENE, 'uni', g=g, dt=1)]
    K += [taille([(0, .7, 1, H+27+.7*(y-1)), (0, -.7, 1, H+27+.7*(l-9)), (1, 0, 0, x1+1), (-1, 0, 0, -x0+1), (0, 0, -1, -H-26)], VITRE, 'uni', g, dt=lambda A, B, u=(x1-x0)/(2+stade): np.where((A-x0) % u < 1.8, -9, np.where((A-B*1.2) % 27 < 6, 0, -2+(np.floor(A-B*1.2) % 27 < 9)*1)))]
    for x, y_ in [(x, -7) for x in np.arange(46, L/2-40, 32)]+[(x, -l+17) for x in np.arange(62, L/2-34, 32)]: X.append((x, y_)); K += [pave(x-14, x+14, y_-9, y_, H, H+8, CHENE, g=groupe(), dt=1), pave(x-12.6, x+12.6, y_-7.6, y_-1.4, H+8, H+8.2, gam('24140a 3a2212 523420 6e4a30 8a6444'), 'uni', g=groupe(), dt=0)]
    K += M.alambic(L/2-l*.9-16, -l+18)[:0]+ens_(21, y, H+12)+mat(43, -l+16, H, 86, TOILE, 40, 1)+beaupre(P, H, 30)
    return monte(K, P, H, L+80, 210, peint=[lambda im, ox, oy: icone(im, ox+21, oy+y-H-11, 'feuille'), lambda im, ox, oy: [fleurs(im, ox+int(x), oy+y_-3-H-8, 26, g=int(x), T=(gam('5030a0 7c54d0 b490f0'), gam('c89018 f0c840 fff0a0'), gam('c03020 e85c40 ffb080'))[k % 3]) or fleurs(im, ox+int(x), oy+y_-2-H-7, 25, g=int(x)+5, T=(gam('5030a0 7c54d0 b490f0'), gam('c89018 f0c840 fff0a0'), gam('c03020 e85c40 ffb080'))[k % 3]) for k, (x, y_) in enumerate(X)], lambda im, ox, oy: flamme(im, ox+44, oy-l+16-H-88, VIOLET)])
def capitainerie(stade=1, pays='port', var=0):
    """le navire de la garde : des boucliers au plat-bord, des sabords à barreaux pour le cachot, la hune du guetteur"""
    L, l, H = 200+32*stade, 60, 34; a = -L/2; K, P = coque(L, l, H, stade=stade, ferrures=False, trou=(-9, 9)); y = -20; K += gaillard(P, H, H, H+30, a-20, a+66)+cabine(a+20, a+58, -l+14, -18, H+30, 24, stade)+passerelle(0, H, 16, 34)+gaillard(P, H, H, H+12, L/2-58, L/2+20)+cabestan(L/2-38, -l/2+3, H+12)+(chaloupe(L/2-90, -l+34, H) if stade > 1 else [])
    X = [round(x) for x in np.arange(22, L/2-l*.9+4, 19)]; K += ecoutille(-14, -30, H, 30, 18, True)+barre(a+66, -9, H+30)[:0]
    for x in np.arange(-36, L/2-l*.9-4, 23):
        if abs(x) > 14: K += [dict(q, y0=q['y0']-5, y1=q['y1']-4.4) for q in __import__('village').soupirail(x, 17)]
    K += sum((sabord(x, H+13, -.6, 4.4) for x in (a+30, a+50)), [])+fen_(a+39, -18, H+37, 14, 12)+mat(10, -l/2, H, 128, TOILE, 58, 2)+vigie(10, -l/2, H+92)+beaupre(P, H+12, 42)+M.lanterne(a+8, 1, H+40)[:0]+M.banniere(a+72+4, -3, H+28, VIOLET, CYAN, w=13, h=24)[:0]
    return monte(K, P, H, L+100, 250, bas=56, peint=[lambda im, ox, oy: [colle(im, ox+x, oy-H+4, bouclier(*((VIOLET, CYAN), (CYAN, VIOLET))[k % 2])) for k, x in enumerate(X)], peint(ANCRE, L//2-40, -10), lambda im, ox, oy: flamme(im, ox+11, oy-l//2-H-130, VIOLET, 34)])
def palais(stade=3, pays='port', var=0):
    """le palais flottant : trois mâts, un château arrière à deux étages de fenêtres, de l'or"""
    L, l, H = 400, 96, 36; a = -L/2; K, P = coque(L, l, H, stade=3, trou=(-16, 16), accent=OR); K += gaillard(P, H, H, H+30, a-20, a+122, tissu=OR)+gaillard(P, H, H+30, H+56, a-20, a+82, tissu=OR)+gaillard(P, H, H, H+16, L/2-92, L/2+30, tissu=OR)
    K += cabine(-62, 62, -l+16, -30, H, 38, 3, tuiles=ROI)+porte_(0, -30, H, 26, 30)+sum((fen_(x, -30, H+13, 16, 16) for x in (-46, -26, 26, 46)), [])+passerelle(0, H, 28, 36)+cabine(a+16, a+72, -l+18, -26, H+56, 26, 3, tuiles=ROI)+sum((fen_(x, -26, H+64, 13, 12) for x in (a+30, a+58)), [])
    K += sum((fen_(x, .4, H+9, 13, 14) for x in (a+44, a+64, a+84, a+104)), [])+sum((fen_(x, .4, H+37, 13, 12) for x in (a+44, a+64)), [])+barre(a+104, -24, H+30)+cabestan(L/2-58, -l/2+4, H+16)+chaloupe(86, -14, H)
    M_ = ((a+100, -l/2-20, H+30, 118, 66), (26, -l+6, H, 186, 92), (L/2-112, -l/2-14, H, 142, 70))
    for x, y, z, h, w in M_: K += mat(x, y, z, h, TOILE, w, 2)
    K += beaupre(P, H+16, 58)
    return monte(K, P, H, L+130, 390, bas=60, peint=[peint(ANCRE, 122, -12), peint(BARRE, int(a+104), -24-H-30-6), lambda im, ox, oy: [flamme(im, ox+round(x)+1, round(oy+y-z-h)-2, T, 34) for (x, y, z, h, w), T in zip(M_, (VIOLET, OR, VIOLET))]])
ROI = gam('241446 3c2470 5c3ca4 8460d0 b498f0')
NAVIRES = dict(barque=barque, voilier=voilier, taverne=taverne, herboristerie=herboristerie, capitainerie=capitainerie, palais=palais)
def planche(noms, large=1100, marge=16):
    I = []
    for n in noms: q = n.split(':'); im, ox, oy = NAVIRES[q[0]](int(q[1]) if len(q) > 1 else 1, **({'var': int(q[2])} if len(q) > 2 else {})); b = im.getbbox(); I.append((im.crop(b), oy-b[1]))
    R, x = [[]], marge
    for i in I:
        if x+i[0].width+marge > large: R.append([]); x = marge
        R[-1].append((x, i)); x += i[0].width+marge
    H = [max(p for _, (_, p) in r)+max(i.height-p for _, (i, p) in r)+marge for r in R]; e = peche.eau(large, sum(H)+marge); out = Image.fromarray(np.asarray(e)).convert('RGBA') if not isinstance(e, Image.Image) else e.convert('RGBA'); y = marge
    for r, h in zip(R, H): p0 = max(p for _, (_, p) in r); [out.alpha_composite(i, (x, y+p0-p)) for x, (i, p) in r]; y += h
    return out
if __name__ == '__main__':
    v = sys.argv[1:] or [os.path.join(A.D, 'facades-navires.png'), 'barque:1', 'barque:1:1', 'barque:1:2', 'voilier:2', 'voilier:2:1', 'taverne:1', 'taverne:2', 'taverne:3', 'herboristerie:1', 'herboristerie:2', 'herboristerie:3', 'capitainerie:1', 'capitainerie:2', 'capitainerie:3', 'palais:3']; a = planche(v[1:]); a.resize((a.width*2, a.height*2), 0).convert('RGB').save(v[0])
