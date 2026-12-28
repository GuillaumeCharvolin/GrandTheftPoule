"""Les trésors cachés : un objet oublié par quelqu'un, un par paysage. Trois états : fermé, ouvert (les œufs d'or), vidé. À la craie, la marque de la bande qui y cache son butin (`marques.py`).
R (28/12, dixième revue) : « tout les trésors caché sont super moche, la barrique j'aime bien l'idée le reste pas fan ». Donc : un objet fait de main d'homme, à moitié pris par l'endroit, bâti comme les tonneaux et les murs validés ; plus de souche, de jarre, de dalle, de sac ni de cairn.
python3 tresors.py out.png -> la planche"""
import sys; sys.dont_write_bytecode = True
import functools, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import copies as CO, meubles as M, sols as SO
from dehors import vide, rgb, autour, mets, grille, rect, ell, colle, piece, sol, lettres, fini, planche, oeufs, rends, groupe, BOIS, FRAIS, FER, CORDE, OR_
from marques import marque
from meubles import CHENE, FONCE, NOIR, gam, pave, tour
from volumes import buche, rondin
def matiere(n, X, Y): g = np.array(SO.matiere(n))[..., :3].astype(int); return g[(Y+30) % 256, (X+11) % 256]
def tas(a, m, n, d=None):
    """le sol qui recouvre : du sable, de la terre, sa crête au jour, un peu d'ombre dessous"""
    Y, X = grille(a); g = matiere(n, X, Y); med = np.median(g.reshape(-1, 3), 0); g[g.sum(-1) < med.sum()-20] = med.astype(int); a[m, :3] = g[m]; a[m, 3] = 255; h = m & ~np.roll(m, 1, 0); a[h, :3] = np.minimum(255, a[h, :3]*1.14+8).astype(int); h2 = m & np.roll(h, 2, 0) & (X % 7 < 4); a[h2, :3] = (a[h2, :3]*.88).astype(int); return a
def cache(a, q, m): a[m] = q[m]; return a
PAILLE = gam('3e3218 645028 8a7238 b09650')
# un œuf d'or, à la main, dans quatre positions : debout, penché à droite, penché à gauche, couché. Le jour vient toujours d'en haut à droite
POSES = dict(d=('...kk...', '..kDEk..', '.kCDEEk.', '.kCDWEk.', 'kBCDEEDk', 'kBCDDEDk', 'kBCCDDDk', 'kABCCCCk', '.kABBBk.', '..kkkk..'),
    e=('.....kkk.', '...kkDEEk', '..kCDEWEk', '.kBCDEEDk', 'kBCDDEDk.', 'kBCCDDDk.', 'kABCCCk..', '.kABBk...', '..kkk....'),
    o=('.kkk.....', 'kCDEkk...', 'kCDEEDk..', 'kBCDEWEk.', '.kBCDEEDk', '.kBCDDDDk', '..kBCCCCk', '...kABBk.', '....kkk..'),
    c=('..kkkkk...', '.kCDEEDkk.', 'kBCDEWEEDk', 'kBCDDEEDDk', 'kBCCDDDDCk', 'kABCCCCCk.', '.kABBBkk..', '..kkkk....'))
ORS = dict(zip('ABCDEW', gam('8a4c04 c07a10 e8a820 f8cc48 ffe88c fffbe0'))); FONDS = dict(zip('ABCDEW', gam('5e3004 8a5208 b47c14 d8a42c ecc458 f8dc80')))
def oeuf(a, x, y, pose='d', fond=0, m=None, k=(0, 0, 0)):
    """un œuf d'or posé comme il est tombé (x : son milieu, y : son pied) ; fond : derrière les autres, il reçoit moins de jour. m : là où l'on peut le voir"""
    L = POSES[pose]; T = FONDS if fond else ORS
    for j, l in enumerate(L):
        for i, c in enumerate(l):
            v, u = y-len(L)+1+j, x-len(l)//2+i
            if c != '.' and (m is None or m[v, u]): a[v, u] = (*(k if c == 'k' else T[c][:3]), 255)
    return a
def tresor(a, x, y, L, m=None):
    """un tas d'œufs d'or : ceux du fond d'abord, à l'ombre, puis ceux de devant ; entre eux, un brun presque noir"""
    for u, v, p, f in L: oeuf(a, x+u, y+v, p, f, m, (52, 26, 4))
    return a
def eclat_(a, x, y):
    """le reflet qui accroche l'œil : une petite croix blanche"""
    for u, v in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (0, -2), (2, 0)): a[y+v, x+u] = (255, 255, 244, 255)
def lueur(a, m, x, y, r):
    """l'or éclaire ce qui l'entoure : deux tons chauds, le plus clair au plus près"""
    Y, X = grille(a); d = np.hypot(X-x, (Y-y)*1.2); a[m & (d < r), :3] = (74, 42, 12); a[m & (d < r*.72), :3] = (112, 66, 18); return a
def creux(a, m, x, y, l, h, dx, dy, k, T, lames=0, fond=None):
    """l'intérieur d'une chose ronde et creuse : la paroi court du bord (l, h) jusqu'au fond, plus petit (k) et décalé (dx, dy). Le bas reçoit le jour, le haut est à l'ombre, tout s'assombrit en s'enfonçant ; lames : les douves qu'on compte ; fond : ses planches"""
    Y, X = grille(a); t = np.zeros(X.shape)
    for q in np.arange(.02, 1.001, .02): t[((X-x-dx*q)/(l*(1-q*(1-k))))**2+((Y-y-dy*q)/(h*(1-q*(1-k))))**2 <= 1] = q
    an = np.arctan2((Y-y-dy*t)/h, (X-x-dx*t)/l); jour = np.sin(an)*.9-np.cos(an)*.35; n = np.where(jour > .55, 3, np.where(jour > -.1, 2, 1))-(t > .5); n = np.where(t >= 1, 0, np.clip(n, 0, 4)); a[m, :3] = rgb(T)[n][m]
    if lames:      # entre deux douves, un trait d'un pixel, du bord jusqu'au fond
        for q in range(lames):
            w = (q+.5)/lames*2*math.pi
            for e in np.arange(0, 1, .03): u, v = round(x+dx*e+l*(1-e*(1-k))*math.cos(w)), round(y+dy*e+h*(1-e*(1-k))*math.sin(w)); a[v, u, :3] = rgb(T)[max(0, n[v, u]-1)] if m[v, u] else a[v, u, :3]
    g = m & (t >= 1)
    if fond: a[g, :3] = rgb(T)[1]; a[g & np.isin(X-round(x+dx), fond), :3] = rgb(T)[0]; b = g & ~np.roll(g, 1, 0); a[b, :3] = rgb(T)[0]
    return a
DEDANS = gam('1c100a 341e10 50301a 744824 9a6636')
@functools.lru_cache(None)
def barrique(o=0, signe='A'):      # o : 0 fermée, 1 ouverte, 2 vidée
    """au bord de la mer : une barrique échouée, couchée vers nous, le sable jusqu'au ventre ; ouverte, son fond est par terre"""
    a = vide(90, 70); cx, y0 = 40, 54; Y, X = grille(a); g = groupe(); Z = 7; prof = ((-32, -28, 10.4), (-28, -22, 11.8), (-22, -10, 12.6), (-10, -4, 11.8), (-4, 0, 10.8))
    L = [buche(0, Z, r, a_, b_, CHENE, g=g) for a_, b_, r in prof]+[dict(f='buche', x=0, z=Z, r=r, y0=a_, y1=b_, m=M.FER, t='uni', g=g, dt=-1) for a_, b_, r in ((-29.4, -27.2, 11.6), (-21, -19, 13), (-4.8, -2.4, 12.2))]+[dict(f='buche', x=0, z=Z, r=9.2, y0=-1, y1=.4, m=NOIR if o else CHENE, t='uni', g=groupe())]
    for q in L[:5]: q.update(t='bois', axe='y')
    i, ox, oy = rends(L, 80, 70, bas=20); colle(a, i, cx-ox, y0-oy); yc = y0-Z; f = ell(a, cx, yc, 9.2, 9.2)
    if o: creux(a, f, cx, yc, 9.2, 9.2, 0, -2.6, .5, DEDANS, 10, (-2, 2))
    if o == 1: lueur(a, f & (Y > yc+1), cx, yc+6, 9); tresor(a, cx, yc, ((-5, 3, 'o', 1), (5, 3, 'e', 1), (0, 2, 'd', 1), (-6, 9, 'c', 0), (7, 9, 'd', 0), (1, 8, 'e', 0)), f)
    elif o == 2: pass
    else:
        for x0, x1, t in ((-9, -5, 1), (-4, 0, 2), (1, 4, 3), (5, 9, 2)): z = f & (X >= cx+x0) & (X <= cx+x1); a[z, :3] = rgb(CHENE)[t]; a[f & (X == cx+x0), :3] = rgb(CHENE)[0]
        for u, v, l in ((-7, -3, 5), (-2, -6, 4), (2, 0, 6), (7, -4, 3), (-2, 2, 4)): a[yc+v:yc+v+l, cx+u, :3] = rgb(CHENE)[1]
        z = f & (np.abs(Y-yc+4) <= 1); a[z, :3] = rgb(CHENE)[np.where(Y == yc-5, 4, np.where(Y == yc-4, 3, 1))][z]      # la barre du fond
    d = y0-3.4-1.6*np.sin((X-cx)*.22+.6)-np.clip(np.abs(X-cx)-9, 0, 9)*.62*np.where(X < cx, 1.25, .8)+np.clip(np.abs(X-cx)-19, 0, 20)*.8; m = (Y >= d) & (Y <= y0+5-((X-cx+2)/27.)**2*7) & (np.abs(X-cx+2) < 27); tas(a, m, 'sable')
    marque(a, cx, y0-36, 'lac', signe)
    if o:      # le fond, tombé devant ; un œuf qui a roulé, à moitié pris dans le sable
        e = ell(a, cx+22, y0+3, 9, 4.6); mets(a, e, CHENE, np.where(X < cx+17, 2, np.where(X > cx+27, 4, 3))); [a.__setitem__((e & (X == cx+u), slice(0, 3)), rgb(CHENE)[1]) for u in (18, 23, 27)]; b = np.roll(e, 2, 0) & ~e; mets(a, b, CHENE, 0)
        if o == 1: q = a.copy(); oeuf(q, cx-13, y0+5, 'o'); z = ell(a, cx-13, y0+1, 7, 7) & (Y < y0+3+np.round(np.sin(X*.9))); cache(a, q, z); eclat_(a, cx+1, yc+1)
        else: e = ell(a, cx-13, y0+2, 5, 2.4); a[e, :3] = (a[e, :3]*.8).astype(int)      # le creux qu'il a laissé
    if not o: lettres(a, cx+20, y0+2, ('...kk...', '.kkWWkk.', 'kWSSWSWk', 'kSWSWSSk', '.kSkSkk.', '..kkk...'), dict(W=gam('f8e8d0')[0], S=gam('dca888')[0]))      # un coquillage
    sol(a, ell(a, cx-13, y0-16, 10, 16) & (Y < y0-1)); return fini(a, cx, y0)
@functools.lru_cache(None)
def tronc(o=0, signe='A'):
    """au bois : un tronc tombé, creux, le bout vers nous ; fermé, un paquet d'écorce et de fougère bouche le trou"""
    import dehors as DH
    a = vide(90, 70); cx, y0 = 40, 54; Y, X = grille(a); E = [CO.ECORCE[k] for k in (0, 1, 2, 3)]; E = [E[0], E[0], E[1], E[2], E[3]]; r = random.Random(3); yc = y0-10
    n = 30; corps = np.zeros(X.shape, bool)
    for k in range(n): corps |= ell(a, cx+k*.28, yc-k, 11.4-k*.05+.5*math.sin(k*.6), 10.6-k*.05)
    s = (X-cx-(yc-Y)*.28); k = np.where(s > 7, 3, np.where(s > 0, 4 if 0 else 3, np.where(s > -7, 2, 1))); k = np.where((s > 2) & (s < 7), 4, k); mets(a, corps, E, k)
    for _ in range(26):      # l'écorce : de longues fentes dans le sens du tronc
        u, v, l = r.randint(-10, 10), r.randint(4, 32), r.randint(3, 8)
        for j in range(l):
            x, y = cx+u+round((v+j)*.28), yc-v-j
            if corps[y, x] and corps[y, x+1] and corps[y-1, x]: a[y, x, :3] = rgb(E)[0 if j % 3 else 1]; a[y, x+1, :3] = rgb(E)[4 if u > -2 else 3]
    b = ell(a, cx, yc, 11, 10.2); mets(a, b, FRAIS, np.where((X-cx)-(Y-yc) > 5, 2, np.where((X-cx)-(Y-yc) < -9, 0, 1))); c = b & (np.abs(np.hypot((X-cx)/11., (Y-yc)/10.2)-.86) < .05); a[c, :3] = rgb(FRAIS)[0]      # la tranche, un cerne
    h = ((X-cx)/7.8)**2+((Y-yc-.6)/7.2)**2 <= 1+.12*np.sin(np.arctan2(Y-yc, X-cx)*5); mets(a, h, FONCE, 0); a[h & (Y < yc-3), :3] = (18, 10, 6)
    if o == 1: creux(a, h, cx, yc+.6, 7.8, 7.2, 1.6, -2.4, .5, DEDANS); lueur(a, h & (Y > yc), cx, yc+5, 8); tresor(a, cx, yc, ((-3, 2, 'o', 1), (4, 2, 'e', 1), (-4, 6, 'd', 0), (4, 7, 'c', 0)), h)
    elif o == 2: creux(a, h, cx, yc+.6, 7.8, 7.2, 1.6, -2.4, .5, DEDANS)
    else:
        creux(a, h, cx, yc+.6, 7.8, 7.2, 1.6, -2.4, .5, DEDANS); q = a.copy(); lettres(q, cx, yc+7, ('...kk.kk...', '..kSdkdSk..', '...kDcDk...', '..kkcdSkk..', '.kbcdDSDSk.', 'kbcdDDSSDSk', 'kbccdDDDDck', 'kabbccddccb', '.kaabbbccb.'), dict(zip('abcdDS', gam('1c1420 3a2434 5c3448 804c5c a87078 d0a09c')))); cache(a, q, h)      # un baluchon noué
    V = gam('16351c 285c2a 459038 86c050')
    for u, v, n in ((-13, 1, 3), (11, 0, 3), (-9, 3, 2), (8, 3, 2), (14, 2, 2)):      # l'herbe a poussé au pied
        for i in range(-n, n+1):
            hh = 7-abs(i)*2+(i*7+u) % 3
            for j in range(max(2, hh)): x = cx+u+i+(j//3)*(1 if i > 0 else -1 if i < 0 else 0); a[y0+v-j, x] = (*V[min(3, j//2+(i > 0))][:3], 255)
    m = corps & (s < 1) & (Y < yc-9) & ~rect(a, cx-2, yc-29, cx+16, yc-13) & (np.sin(X*.8)+np.sin(Y*.55+X*.3) > .25); a[m, :3] = rgb(V)[np.where(s > -4, 2, 1)][m]; a[m & ~np.roll(m, 1, 0), :3] = rgb(V)[3]      # la mousse, du côté de l'ombre
    marque(a, cx+7, yc-26, 'foret', signe, corps)
    if o == 1: oeuf(a, cx+18, y0+3, 'c'); eclat_(a, cx+1, yc+1)
    if o: lettres(a, cx-20, y0+3, ('..kk....kkk...', '.kdSkkkkDSDk..', 'kcdDDSdDDkbck.', 'kbccdDDSSdkkbk', '.kabbccddccbk.', '..kkkkkkkkkk..'), dict(zip('abcdDS', gam('1c1420 3a2434 5c3448 804c5c a87078 d0a09c'))))
    sol(a, ell(a, cx-8, y0-6, 15, 8)); return fini(a, cx, y0)
@functools.lru_cache(None)
def wagonnet(o=0, signe='A'):
    """à la montagne : un wagonnet abandonné, plein de cailloux ; ouvert, il a versé son or"""
    import monde as MD
    a = vide(100, 80); cx, y0 = 46, 62; Y, X = grille(a); g, f, w = groupe(), groupe(), groupe()
    L = [pave(-18, 18, -22, -2, 6, 9, FONCE, 'bois', g=w), pave(-19, 19, -24, -21, 9, 24, CHENE, 'bois', g=g, lame=5), pave(-19, -16, -24, 0, 9, 24, CHENE, 'bois', g=g, lame=5), pave(16, 19, -24, 0, 9, 24, CHENE, 'bois', g=g, lame=5), pave(-19, 19, -3, 0, 9, 24, CHENE, 'bois', g=g, lame=5), pave(-16, 16, -21, -3, 9, 13, FONCE, 'uni', g=groupe(), dt=-1)]
    L += [pave(x-1.6, x+1.6, -.2, .8, 8, 24.6, M.FER, 'uni', g=groupe()) for x in (-17, 17)]+[pave(-19.6, 19.6, .2, 1, 8, 10.4, M.FER, 'uni', g=groupe())]
    i, ox, oy = rends(L, 90, 90, bas=20); colle(a, i, cx-ox, y0-4-oy)
    for s in (-1, 1):      # les roues de fer, à rayons
        x = cx+s*11; e = ell(a, x, y0-6, 6.4, 6.4); mets(a, e, FER, np.where((X-x)-(Y-y0+6) > 3, 4, np.where((X-x)-(Y-y0+6) < -4, 1, 2))); v = np.hypot(X-x, Y-y0+6); t = np.arctan2(Y-y0+6, X-x); a[(v < 4.4) & (v > 1.8) & (np.abs(np.sin(t*2)) > .55), :3] = (16, 16, 22); a[v < 1.5, :3] = rgb(FER)[4]
    for x in (-17, 17):
        for z in (12, 21): a[y0-4-z, cx+x, :3] = rgb(FER)[4]; a[y0-3-z, cx+x, :3] = 0
    av = a.copy(); q = a.copy(); bord = y0-28; fond = rect(a, cx-15, y0-41, cx+15, bord-1); sol_ = fond & (Y > y0-37); mets(q, fond & ~sol_, DEDANS, np.where(Y == y0-38, 1, 2), False); mets(q, sol_, DEDANS, np.where(Y == y0-36, 0, np.where((X-cx+40) % 8 == 0, 1, np.where(X < cx-12, 2, 3))), False)      # la paroi du fond, puis le plancher de la caisse, ses planches vers nous ; l'ombre au creux et à gauche
    if not o:
        for x, y, l, h, k in ((-8, -31, 17, 9, 4), (9, -31, 14, 8, 6), (1, -29, 18, 9, 1), (-10, -25, 11, 8, 7), (10, -25, 11, 8, 6), (0, -24, 12, 7, 5)):
            if (x, y) == (-10, -25): oeuf(q, cx-2, y0-33, 'e')      # un œuf dépasse, à peine (demandé, 28/12)
            piece(q, MD.amas(l, h, k), cx+x, y0+y, True)
    elif o == 1: lueur(q, sol_, cx, y0-31, 15); tresor(q, cx, y0-31, ((-7, -3, 'o', 1), (1, -5, 'd', 1), (8, -3, 'e', 1), (-11, 3, 'd', 0), (11, 3, 'o', 0), (-3, 2, 'e', 0), (4, 3, 'c', 0)))
    z = (Y < bord-1) & (np.abs(X-cx) <= 15); cache(a, q, z)      # ce qu'il contient s'arrête au bord de devant : son trait noir, puis son dessus au jour
    a[bord-1, cx-15:cx+16] = (0, 0, 0, 255); a[bord:bord+2, cx-15:cx+16] = [[(*CHENE[4][:3], 255)]*31, [(*CHENE[3][:3], 255)]*31]; a[bord+2, cx-15:cx+16] = (*CHENE[0][:3], 255); [a.__setitem__((bord+1, cx+u), (*CHENE[2][:3], 255)) for u in (-11, -10, -3, 5, 6, 12)]
    marque(a, cx, y0-25, 'massif', signe)
    if o:      # les pierres qu'on a sorties
        [piece(a, MD.amas(l, h, k), cx+x, y0+y, True) for x, y, l, h, k in ((-31, 0, 14, 8, 4), (-24, 4, 12, 7, 7), (28, 3, 11, 6, 5))]
        if o == 1: oeuf(a, cx+1, y0+7, 'e'); eclat_(a, cx-3, y0-34)
    sol(a, rect(a, cx-25, y0-12, cx+16, y0+1)); return fini(a, cx, y0)
@functools.lru_cache(None)
def ruine(o=0, signe='A', bande='foret', pays='plaines'):
    """dans les ruines : ce qui reste d'un angle de mur, du même appareil que les murailles ; une brique y joue. Ouvert : elle est par terre, et derrière, l'or"""
    import briques as BR
    a = vide(120, 100); cx, y0 = 58, 82; Y, X = grille(a); T, B = [np.array(q, int) for q in BR.MURS[pays]]; r = random.Random(5); e = 7      # e : l'épaisseur du mur, vue d'en haut
    L = [(-32, -23, 58), (-22, -13, 52), (-12, -4, 53), (-3, 6, 40), (7, 14, 33), (15, 22, 20), (23, 33, 13)]; av = np.zeros(X.shape, bool); haut = np.zeros(X.shape, bool); ton = np.zeros(X.shape, int)
    for k, (x0, x1, h) in enumerate(L): av |= rect(a, cx+x0, y0-h, cx+x1, y0); z = rect(a, cx+x0, y0-h-e, cx+x1, y0-h-1); haut |= z; ton[z] = (4, 5, 4, 3, 4, 5, 4)[k]
    haut &= ~av; t = BR.brique(70, 66, 3, T=BR.MURS[pays][0]).astype(int); m = av | haut; a[autour(m) & ~m] = (0, 0, 0, 255); a[m, 3] = 255
    a[av, :3] = t[np.clip(Y-y0+65, 0, 65), np.clip(X-cx+35, 0, 69)][av]; a[haut, :3] = T[np.clip(ton, 0, len(T)-1)][haut]; jt = haut & ((X-cx+34) % 11 == 0); a[jt, :3] = T[2]; b = av & np.roll(haut, 1, 0); a[b, :3] = T[1]
    for k, (x0, x1, h) in enumerate(L):      # l'arête de chaque cassure, et quelques éclats
        a[y0-h-e:y0-h, cx+x1, :3] = T[2]; [a.__setitem__((y0-h-r.randint(1, e-1), slice(cx+(w := r.randint(x0+1, x1-4)), cx+w+3), slice(0, 3)), T[5] if len(T) > 5 else T[-1]) for _ in range(2)]
    sb = av & (Y > y0-10); c = B[2] if len(B) > 2 else B[-1]; a[sb, :3] = np.where((Y < y0-8)[..., None], B[3 if len(B) > 3 else -1], np.where((Y > y0-2)[..., None], (B[0]+B[1])//2, c))[sb]; a[av & (Y == y0-10), :3] = T[1]; a[sb & ((X-cx+40) % 17 == 0), :3] = B[0]      # le pied, de pierre claire
    bx, by, bw, bh = cx-22, y0-31, 15, 7
    if not o: q = rect(a, bx, by, bx+bw, by+bh); mets(a, q, [(*c_, 255) for c_ in T], np.where(Y == by, 6 if len(T) > 6 else len(T)-1, np.where(Y == by+bh, 2, 4))); a[by+2:by+bh+2, bx-2] = (0, 0, 0, 255)
    else:
        q = rect(a, bx-1, by-6, bx+bw+1, by+bh); a[autour(q) & ~q, :3] = T[0]; a[q, :3] = T[0]*6//10; a[q & (Y >= by+bh-2), :3] = T[3]; a[q & (Y >= by+bh-2) & (X < bx+2), :3] = T[2]; a[q & (Y == by+bh-3), :3] = T[0]*4//10; a[q & (X >= bx+bw) & (Y < by+bh-2), :3] = T[2]; a[q & (Y == by-6), :3] = T[0]*3//10      # l'épaisseur du mur : le bas et le côté reçoivent le jour, le haut est à l'ombre
    marque(a, bx+bw//2+1, by-13-6*(o > 0), bande, signe, av)
    if o == 1: lueur(a, q & (Y < by+bh-2) & (X < bx+bw), bx+8, by+3, 9); tresor(a, bx+7, by+1, ((-3, 1, 'o', 1), (4, 1, 'e', 1), (-4, 5, 'd', 0), (4, 6, 'c', 0)), q); eclat_(a, bx+8, by+1)
    TT = [(*c_, 255) for c_ in T]; P = [(-20, 5, 0), (18, 4, 1), (30, 6, 2), (40, 1, 3)] if not o else [(-26, 6, 9), (18, 4, 1), (30, 6, 2), (40, 1, 3)]
    for x, y, g in P:      # les briques tombées
        w, h = (12, 6) if g == 9 else ((9, 5), (11, 5), (8, 4), (7, 4))[g]; q = rect(a, cx+x-w//2, y0+y-h, cx+x+w//2, y0+y); mets(a, q, TT, np.where(Y < y0+y-h+2, 5, np.where(X > cx+x+w//2-2, 4, 2+(g % 2))))
    if o == 1: oeuf(a, cx-9, y0+8, 'c')
    V = gam('16351c 285c2a 459038 86c050')
    for u, v, n in ((-30, 1, 3), (-9, 1, 2), (8, 1, 3), (24, 7, 2), (34, 2, 3)):
        for i in range(-n, n+1):
            for z in range(max(2, 7-abs(i)*2+(i*7+u) % 3)): x = cx+u+i+(z//3)*(1 if i > 0 else -1 if i < 0 else 0); a[y0+v-z, x] = (*V[min(3, z//2+(i > 0))][:3], 255)
    sol(a, rect(a, cx-42, y0-34, cx-30, y0+1)); sol(a, rect(a, cx-42, y0-2, cx+30, y0+3)); return fini(a, cx, y0)
TOUS = dict(barrique=barrique, tronc=tronc, wagonnet=wagonnet, ruine=ruine)
NOMS = dict(barrique=('la barrique échouée', 'sable'), tronc=('le tronc creux', 'bois'), wagonnet=('le wagonnet oublié', 'mont'), ruine=('la brique qui bouge', 'herbe'))
def essai(out, noms, Z=5, L=100, H=92):
    """la planche : ce qu'on remarque en passant, ce qu'on y trouve, ce qu'il en reste"""
    n_ = len(noms); o = Image.new('RGBA', (L*3, (H+4)*n_-4), (0, 0, 0, 255)); T = []
    for j, n in enumerate(noms):
        x0, y0 = 0, j*(H+4); g = np.array(SO.matiere(NOMS[n][1]))[..., :3]; Yy, Xx = np.mgrid[:H, :L*3]; o.paste(Image.fromarray(g[(Yy+j*31) % 256, Xx % 256].astype(np.uint8)), (x0, y0)); T.append((x0, y0, NOMS[n][0]))
        for k in (0, 1, 2): q, x, y = TOUS[n](k); o.alpha_composite(q, (x0+50+L*k-x, y0+H-14-y))
    o = o.resize((o.width*Z, o.height*Z), 0); d = ImageDraw.Draw(o); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
    for i, (x, y, t) in enumerate(T): t = f'{i+1}  {t}'; d.rectangle((x*Z+10, y*Z+10, x*Z+32+d.textlength(t, font=f), y*Z+50), fill=(18, 16, 20)); d.text((x*Z+20, y*Z+13), t, font=f, fill=(255, 236, 190))
    o.convert('RGB').save(out)
if __name__ == '__main__': essai(sys.argv[1], sys.argv[2:] or list(TOUS))
