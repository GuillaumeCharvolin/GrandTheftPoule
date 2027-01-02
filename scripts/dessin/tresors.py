"""Les trésors cachés : un objet oublié par quelqu'un, un par paysage. Trois états : fermé, ouvert (les œufs d'or), vidé. À la craie, la marque de la bande qui y cache son butin (`marques.py`).
R (28/12, dixième revue) : « tout les trésors caché sont super moche, la barrique j'aime bien l'idée le reste pas fan ». Donc : un objet fait de main d'homme, à moitié pris par l'endroit, bâti comme les tonneaux et les murs validés ; plus de souche, de jarre, de dalle, de sac ni de cairn. Les quatre premiers sont validés (quinzième revue : « niquel, travaille sur quelque autre et on sera bon »).
python3 tresors.py out.png -> la planche"""
import sys; sys.dont_write_bytecode = True
import functools, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import copies as CO, meubles as M, sols as SO
from dehors import vide, rgb, autour, mets, grille, rect, ell, colle, piece, sol, lettres, fini, planche, oeufs, rends, groupe, BOIS, FRAIS, FER, CORDE, OR_
import marques as _MQ
BANDE = None      # la marque demandée par `cache_de` ; sinon, celle que chaque cachette porte d'habitude
def marque(a, x, y, bande, *q): return _MQ.marque(a, x, y, BANDE or bande, *q)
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
def barrique(o=0):      # o : 0 fermée, 1 ouverte, 2 vidée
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
    marque(a, cx, y0-36, 'lac')
    if o:      # le fond, tombé devant ; un œuf qui a roulé, à moitié pris dans le sable
        e = ell(a, cx+22, y0+3, 9, 4.6); mets(a, e, CHENE, np.where(X < cx+17, 2, np.where(X > cx+27, 4, 3))); [a.__setitem__((e & (X == cx+u), slice(0, 3)), rgb(CHENE)[1]) for u in (18, 23, 27)]; b = np.roll(e, 2, 0) & ~e; mets(a, b, CHENE, 0)
        if o == 1: q = a.copy(); oeuf(q, cx-13, y0+5, 'o'); z = ell(a, cx-13, y0+1, 7, 7) & (Y < y0+3+np.round(np.sin(X*.9))); cache(a, q, z); eclat_(a, cx+1, yc+1)
        else: e = ell(a, cx-13, y0+2, 5, 2.4); a[e, :3] = (a[e, :3]*.8).astype(int)      # le creux qu'il a laissé
    if not o: lettres(a, cx+20, y0+2, ('...kk...', '.kkWWkk.', 'kWSSWSWk', 'kSWSWSSk', '.kSkSkk.', '..kkk...'), dict(W=gam('f8e8d0')[0], S=gam('dca888')[0]))      # un coquillage
    sol(a, ell(a, cx-13, y0-16, 10, 16) & (Y < y0-1)); return fini(a, cx, y0)
SAC = '1c1420 3a2434 5c3448 86566a b48890'
def sac_(a, x, y, vide_=0):
    """le gros sac de toile, couché au fond du tronc creux : il le remplit, la gueule vers nous ; ce qu'il contient le bosselle. Vide, un tas de toile, sa gueule ouverte (x : son milieu, y : son bas)"""
    from sculpture import boules, chaine
    from dehors import rgb
    T = gam(SAC); C = gam('5a4424 8a6a38 c49a58 ecc888 fcecc0')
    if vide_:
        boules(a, x, y, [*chaine(2, ((-13, 1, 1.4, 0), (-9, -1, 1.5, 0), (-3, 0, 1.5, 0), (2, -2, 1.4, 0)))], C)
        f, _, k = boules(a, x, y, [(0, -1, 5, 10.5, 3.6, 0), (0, 6, 5.6, 6, 3.6, 1), (0, -8, 4, 5, 2.6, 1), *chaine(1, ((2, 6, 2.2, 4), (6, 9, 2.6, 4), (11, 9, 2.4, 4), (12, 6, 2.2, 5), (8, 4, 2.4, 6), (3, 4, 2.2, 6)))], T); Y, X = grille(a); g = ((X-x-7)/3.8)**2+((Y-y+6.6)/1.6)**2 < 1; a[g, :3] = (12, 8, 14)      # la gueule, retroussée
        for dx, dy, n in ((-10, 5, 5), (-6, 3, 6), (-3, 6, 3), (-9, 2, 3)):
            for q in range(n):
                if f[y-dy+q//3, x+dx+q]: a[y-dy+q//3, x+dx+q, :3] = rgb(T)[1 if q % 4 else 0]
        return
    f, _, k = boules(a, x, y, [(0, 0, 7, 10.8, 8.4, 0, 8), (0, -5, 5, 6, 5.6, 3, 6), (0, 5.4, 5, 5.6, 5.4, 4, 6), (0, 0, 9, 6, 5.2, 5, 6)], T)
    Y, X = grille(a); u, v = X-x, y-Y      # les plis partent du lien, entre les bosses
    for p, q, l in ((-3, 11, -5), (0, 10, 0), (3, 11, 5)):
        for i in range(6): m = f & (u == p+round(l*i/6)) & (v == q-i); a[m, :3] = rgb(T)[np.maximum(0, k-1)][m]
    boules(a, x, y, [(1, -3.4, 15.6, 3.2, 2.4, 9), (1, 3.4, 16, 3.2, 2.6, 9), (1, 0, 16.2, 3, 2.8, 10)], T); a[y-16:y-14, x-1:x+2, :3] = rgb(T)[0]; boules(a, x, y, [*chaine(2, ((-4.4, 13, 1.4, 12), (0, 12.3, 1.6, 13), (4.4, 13, 1.4, 12)))], C)      # la gueule froncée, tournée vers nous, et la corde qui la serre
@functools.lru_cache(None)
def tronc(o=0):
    """au bois : un tronc tombé, creux, le bout vers nous ; fermé, un gros sac de toile est rentré dedans, à l'ombre (R, 28/12 : « fais un sac plus gros qui correspond », puis « fais rentrer le sac dans le rondin de bois »)"""
    import dehors as DH
    a = vide(100, 86); cx, y0 = 44, 68; Y, X = grille(a); E = [CO.ECORCE[k] for k in (0, 1, 2, 3)]; E = [E[0], E[0], E[1], E[2], E[3]]; r = random.Random(3); yc = y0-14
    n = 32; corps = np.zeros(X.shape, bool)
    for k in range(n): corps |= ell(a, cx+k*.28, yc-k, 15-k*.05+.5*math.sin(k*.6), 14-k*.05)
    s = (X-cx-(yc-Y)*.28); k = np.where(s > 0, 3, np.where(s > -9, 2, 1)); k = np.where((s > 3) & (s < 9), 4, k); mets(a, corps, E, k)
    for _ in range(38):      # l'écorce : de longues fentes dans le sens du tronc
        u, v, l = r.randint(-14, 14), r.randint(4, 36), r.randint(3, 8)
        for j in range(l):
            x, y = cx+u+round((v+j)*.28), yc-v-j
            if corps[y, x] and corps[y, x+1] and corps[y-1, x]: a[y, x, :3] = rgb(E)[0 if j % 3 else 1]; a[y, x+1, :3] = rgb(E)[4 if u > -2 else 3]
    b = ell(a, cx, yc, 14.6, 13.6); mets(a, b, FRAIS, np.where((X-cx)-(Y-yc) > 7, 2, np.where((X-cx)-(Y-yc) < -12, 0, 1))); c = b & (np.abs(np.hypot((X-cx)/14.6, (Y-yc)/13.6)-.89) < .035); a[c, :3] = rgb(FRAIS)[0]      # la tranche, un cerne
    h = ((X-cx)/11.4)**2+((Y-yc-.6)/10.6)**2 <= 1+.1*np.sin(np.arctan2(Y-yc, X-cx)*5); mets(a, h, FONCE, 0); a[h & (Y < yc-4), :3] = (18, 10, 6); creux(a, h, cx, yc+.6, 11.4, 10.6, 2, -3.2, .5, DEDANS)
    if o == 1: lueur(a, h & (Y > yc), cx, yc+7, 10); tresor(a, cx, yc, ((-6, 3, 'o', 1), (1, 2, 'e', 1), (7, 4, 'd', 1), (-7, 9, 'd', 0), (0, 8, 'c', 0), (6, 10, 'o', 0)), h)
    elif o == 0:      # le sac entier dans le trou : le bord du bois le coupe, l'ombre du tronc tombe dessus
        q = a.copy(); sac_(q, cx, y0-5); cache(a, q, h); d = np.minimum.reduce([np.roll(h, (i, j), (0, 1)) for i, j in ((3, 0), (0, 2), (0, -2))]); z = h & ~d; a[z, :3] = (a[z, :3]*.55).astype(int); z = h & (Y < yc-3); a[z, :3] = (a[z, :3]*.75).astype(int)
        C = gam('5a4424 8a6a38 c49a58 ecc888')      # les deux bouts de la corde pendent sur le sac, courts : rien ne passe par-dessus le bord (R, 28/12 : « la lanière du sac va trop loin et passe derrière une plante »)
        for s_, n in ((-1, 5), (1, 7)):
            for p in range(n): x, y = cx+s_*(2+p//3), yc-2+p; a[y, x-1:x+2] = [(0, 0, 0, 255), (*rgb(C)[3 if p % 3 else 2], 255), (0, 0, 0, 255)]
            a[yc-2+n, cx+s_*(2+(n-1)//3), :3] = rgb(C)[1]
    V = gam('16351c 285c2a 459038 86c050')
    for u, v, n in ((-16, 1, 3), (15, 0, 3), (-12, 3, 2), (11, 3, 2), (18, 2, 2)):      # l'herbe a poussé au pied
        for i in range(-n, n+1):
            hh = 7-abs(i)*2+(i*7+u) % 3
            for j in range(max(2, hh)): x = cx+u+i+(j//3)*(1 if i > 0 else -1 if i < 0 else 0); a[y0+v-j, x] = (*V[min(3, j//2+(i > 0))][:3], 255)
    m = corps & (s < 1) & (Y < yc-9) & ~rect(a, cx-2, yc-29, cx+16, yc-13) & (np.sin(X*.8)+np.sin(Y*.55+X*.3) > .25); a[m, :3] = rgb(V)[np.where(s > -4, 2, 1)][m]; a[m & ~np.roll(m, 1, 0), :3] = rgb(V)[3]      # la mousse, du côté de l'ombre
    marque(a, cx+7, yc-26, 'foret', corps)
    if o == 1: oeuf(a, cx+18, y0+3, 'c'); eclat_(a, cx+1, yc+1)
    if o: sac_(a, cx-22, y0+5, 1)      # le sac, vide, jeté à côté
    sol(a, ell(a, cx-8, y0-6, 15, 8)); return fini(a, cx, y0)
@functools.lru_cache(None)
def wagonnet(o=0):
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
    marque(a, cx, y0-25, 'massif')
    if o:      # les pierres qu'on a sorties
        [piece(a, MD.amas(l, h, k), cx+x, y0+y, True) for x, y, l, h, k in ((-31, 0, 14, 8, 4), (-24, 4, 12, 7, 7), (28, 3, 11, 6, 5))]
        if o == 1: oeuf(a, cx+1, y0+7, 'e'); eclat_(a, cx-3, y0-34)
    sol(a, rect(a, cx-25, y0-12, cx+16, y0+1)); return fini(a, cx, y0)
@functools.lru_cache(None)
def ruine(o=0, bande='foret', pays='plaines'):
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
    marque(a, bx+bw//2+1, by-13-6*(o > 0), bande, av)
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
def touffes(a, y0, L, cx):
    """l'herbe qui a poussé au pied"""
    V = gam('16351c 285c2a 459038 86c050')
    for u, v, n in L:
        for i in range(-n, n+1):
            for z in range(max(2, 7-abs(i)*2+(i*7+u) % 3)): a[y0+v-z, cx+u+i+(z//3)*(1 if i > 0 else -1 if i < 0 else 0)] = (*V[min(3, z//2+(i > 0))][:3], 255)
@functools.lru_cache(None)
def barque(o=0):
    """au bord du lac : une barque retournée, que personne n'est venu rechercher ; deux planches clouées en travers bouchent un trou de sa coque"""
    from facades import PAYS
    a = vide(110, 80); cx, y0 = 54, 60; Y, X = grille(a); b_ = 8; T = CHENE; VI_ = PAYS['port']['tissu']; r = np.random.RandomState(4); qui = np.full(X.shape, -1.); col = np.zeros(X.shape)
    forme = lambda x: (lambda s: (16*(1-max(0, (s-.45)/.55)**2.3)*(1-.28*max(0, (.28-s)/.28)**2)+.6, 19*(1-.66*max(0, (s-.5)/.5)**2.6)*(1-.12*max(0, (.25-s)/.25))))((x+33)/67)
    for x in range(-33, 35):
        b, h = forme(x)
        for f in np.linspace(math.pi, 0, 160): y = round(y0-b_+.6*b*math.cos(f)-h*math.sin(f)); qui[y, cx+x] = f/(math.pi/2); col[y, cx+x] = x
    m = qui >= 0; p = np.clip(qui, 0, .999)*4; k = np.floor(p); f = p-k; g = r.rand(8, 40)[np.clip(k, 0, 7).astype(int), ((col+40)//7).astype(int) % 40]; t = np.where(k == 0, 1, np.where(k < 3, 2, 3))+(g > .8)-(g < .2)+((col > 24) & (k > 0)); t = np.where(qui > .97, 4, t); t = np.where(f < .17, t-2, np.where(f > .87, t+1, t)); mets(a, m, T, np.clip(t, 0, 4))      # les bordages, chacun posé sur l'autre
    fil = m & (np.sin(X*.55+k*2.4)+np.sin(X*.21+k*5) > 1.25) & (f > .3) & (f < .7); a[fil, :3] = rgb(T)[np.clip(t-1, 0, 4)][fil]; v = m & (k == 0) & (f >= .4); a[v, :3] = rgb(VI_)[np.clip(np.where(col > 10, 3, 2)-(g < .3)+(f > .87), 0, 4)][v]; v &= (r.rand(*X.shape) > .86) & (X % 3 > 0); a[v, :3] = rgb(T)[2]      # une bande de peinture violette, écaillée
    for x in range(-28, 28, 9):      # les clous de chaque membrure
        for n in range(1, 4):
            z = m & (col == x) & (k == n) & (np.abs(f-.55) < .14); a[z, :3] = rgb(FER)[1]
    for x in range(-35, 33):      # la quille, d'un bout à l'autre
        b, h = forme(max(-33, min(34, x))); y = round(y0-b_-h); a[y-3:y+1, cx+x] = [(0, 0, 0, 255), (*T[4][:3], 255), (*T[2 if x % 13 else 0][:3], 255), (*T[0][:3], 255)]
    a[round(y0-b_-forme(-33)[1])-2:round(y0-b_-forme(-33)[1])+1, cx-36] = (0, 0, 0, 255); a[:, cx-36:cx-33][a[:, cx-36:cx-33, 3] == 0] = 0
    trou = np.zeros(m.shape, bool)
    for n, x0, x1 in ((1, -22, -5), (2, -25, -2), (3, -20, -7)): trou |= m & (k == n) & (qui < .93) & (col >= x0+np.floor(f*3)) & (col <= x1+np.floor((1-f)*3.4))      # trois bordages cassés, chacun à sa longueur
    if o:
        # dedans, on voit l'autre flanc de la coque : ses bordages, deux membrures épaisses, la terre battue dessous (R, 28/12 : « l'intérieur fait slop »)
        a[autour(trou) & m & ~trou, :3] = (0, 0, 0); D = rgb(gam('160d08 2a180e 432817 5e3a20 7e5230')); v = Y-(y0-35); rang = v//5; sol__ = trou & (Y >= y0-17); t = np.where(rang < 1, 1, np.where(rang < 3, 2, 3))-(X < cx-20)-((X*2+rang*11) % 29 < 7); t = np.where(v % 5 == 4, 0, np.where(v % 5 == 0, t+1, t)); a[trou, :3] = D[np.clip(t, 0, 4)][trou]
        e = matiere('chemin', X, Y); clair = ((X-cx+12)/8.)**2+((Y-y0+11)/4.6)**2 <= 1; a[sol__, :3] = (e*.46).astype(int)[sol__]; z = sol__ & clair; a[z, :3] = (e*.68).astype(int)[z]; z = trou & (Y == y0-17); a[z, :3] = D[0]
        for u in (-19, -8):      # une membrure : son ombre, ses trois tons, son pied dans la terre
            for i, c_ in ((-1, 0), (0, 2), (1, 3), (2, 4)): z = trou & (X-cx-u == i) & (Y < y0-15); a[z, :3] = D[c_]
            z = trou & (X-cx-u >= -1) & (X-cx-u <= 2) & (Y == y0-15); a[z, :3] = D[0]
        z = trou & (np.roll(~trou, 1, 0) | np.roll(~trou, 2, 0)); a[z, :3] = (a[z, :3]*.6).astype(int)      # l'ombre du bordage du dessus
        if o == 1: z = trou & ell(a, cx-13, y0-10, 11, 2.6); a[z, :3] = (a[z, :3]*.5).astype(int); tresor(a, cx-13, y0-13, ((-6, -1, 'o', 1), (1, -2, 'd', 1), (7, -1, 'e', 1), (-3, 4, 'e', 0), (4, 4, 'c', 0)), trou); eclat_(a, cx-12, y0-18); oeuf(a, cx-24, y0+7, 'c')
        b = trou & ~np.roll(trou, -1, 0); a[b, :3] = rgb(T)[4]; b = trou & ~b & np.roll(b, -1, 0) & (X % 9 < 6); a[b, :3] = rgb(T)[2]      # l'épaisseur du bois, en bas, au jour
        for x, y, l, s_ in ((4, 4, 25, -.12), (12, 9, 22, .1)):      # les planches arrachées
            c = np.abs(X-cx-x) <= l/2; z = c & (np.abs(Y-y0-y-(X-cx-x)*s_) <= 2.4); mets(a, z, FRAIS, np.where(Y-y0-y-(X-cx-x)*s_ > 1, 1, np.where((X+Y) % 9 == 0, 1, 2))); [a.__setitem__((round(y0+y+u*s_), cx+x+u, slice(0, 3)), rgb(FER)[1]) for u in (-l//2+3, l//2-2)]
    else:
        for x, y, l, s_ in ((-13, -24, 29, -.1), (-12, -16.5, 27, .12)):
            c = np.abs(X-cx-x) <= l/2; w = Y-y0-y-(X-cx-x)*s_; z = c & (np.abs(w) <= 3.2); mets(a, z, FRAIS, np.where(w > 1.9, 0, np.where(w < -1.9, 3, np.where((X*3+Y) % 11 == 0, 1, 2)))); [a.__setitem__((round(y0+y+u*s_), cx+x+u, slice(0, 3)), rgb(FER)[0]) for u in (-l//2+3, l//2-2)]
    marque(a, cx+14, y0-22, 'lac', m); touffes(a, y0, ((-33, 0, 3), (30, -1, 3), (35, 1, 2), (22, 2, 2), (-26, 3, 2)), cx); sol(a, ell(a, cx-7, y0-3, 33, 9)); return fini(a, cx, y0)
@functools.lru_cache(None)
def cloche(o=0):
    """au village abandonné : la cloche tombée de son clocher, son joug de bois cassé encore dessus ; fermée, elle est posée de travers sur l'herbe ; ouverte, renversée vers nous"""
    from fontaines import BRONZE
    a = vide(110, 90); cx, y0 = 52, 70; Y, X = grille(a); T = gam(BRONZE); R = lambda u: np.interp(u, (0, 3, 8, 18, 27, 32, 35), (8, 11.5, 13, 14.5, 17.5, 21, 21.5)); r = np.random.RandomState(3)
    def bronze(m, s, u):
        k = np.where(s > .86, 2, np.where(s > .22, 4, np.where(s > -.12, 3, np.where(s > -.62, 2, 1)))); k = np.where((s > .22) & (s < .62), 4, np.where(s >= .62, 3, k)); mets(a, m, T, np.clip(k-1, 0, 4)); c = m & (s > .28) & (s < .52); a[c, :3] = rgb(T)[4]
        for v in (6, 9, 26, 29): z = m & (np.abs(u-v) < .55); a[z, :3] = rgb(T)[np.clip(k-3, 0, 4)][z]; z = m & (np.abs(u-v-1) < .5); a[z, :3] = rgb(T)[np.clip(k, 0, 4)][z]
        z = m & (np.sin(s*11+1)+np.sin(s*23)+u*.03 > 1.75) & (u > 10) & (u < 25); a[z, :3] = (a[z, :3]*.8).astype(int)      # la pluie y a coulé
    def joug(x, y, s_):      # le mouton de bois où pendait la cloche, cassé net d'un côté
        w = (Y-y)-(X-x)*s_; z = (X >= x-19) & (X <= x+15+np.round(np.sin(Y*2.2)*2)) & (np.abs(w) <= 3.6); mets(a, z, FONCE, np.where(w < -1.6, 4, np.where(w > 1.6, 1, 2+((X*2+Y) % 13 < 2)))); [mets(a, z & (np.abs(X-x-u) <= 1.4), FER, np.where(w < -1, 4, 2), False) for u in (-6, 6)]
    if not o:
        an = -.13; dx, dy = X-cx, Y-(y0-6); ux, uy = dx*math.cos(an)+dy*math.sin(an), -dx*math.sin(an)+dy*math.cos(an); m = np.zeros(X.shape, bool); s = np.zeros(X.shape); U = np.zeros(X.shape)
        for u in np.arange(35, -.1, -.25): e = (ux/R(u))**2+((uy+35-u)/(R(u)*.36))**2 <= 1; m |= e; s[e] = (ux/R(u))[e]; U[e] = u
        joug(cx-6, y0-46, .13); bronze(m, s, U); z = m & (U == 0); a[z, :3] = rgb(T)[3]; a[z & (ux < -2), :3] = rgb(T)[2]
        for j, (x0, x1) in enumerate(((9, 10), (9, 9), (8, 9), (9, 10), (10, 10), (9, 10), (8, 9), (8, 8))): a[y0-7-j, cx+x0+3:cx+x1+4, :3] = 0; a[y0-7-j, cx+x1+4, :3] = rgb(T)[4]      # sa fêlure
        marque(a, cx-3, y0-31, 'massif', m)
        d = y0-1.5-np.round(np.sin(X*.5)*1.2)-np.clip(np.abs(X-cx)-15, 0, 9)*.45; z = (Y >= d) & (Y <= y0+3-np.abs(X-cx+1)*.09) & (np.abs(X-cx+1) < 26); tas(a, z, 'herbe'); touffes(a, y0, ((-22, 1, 3), (21, 0, 3), (-10, 3, 2), (6, 3, 2)), cx)
        [piece(a, __import__('monde').amas(l, h, k), cx+x, y0+y, True) for x, y, l, h, k in ((31, 4, 13, 8, 4),)]; sol(a, ell(a, cx-9, y0-5, 23, 9))
    else:
        yc = y0-16; m = np.zeros(X.shape, bool); s = np.zeros(X.shape); U = np.zeros(X.shape); joug(cx+4, y0-48, -.1)
        for u in np.arange(0, 35.1, .25): e = ((X-cx-(35-u)*.1)/R(u))**2+((Y-yc+(35-u)*.72)/(R(u)*.8))**2 <= 1; m |= e; s[e] = ((X-cx-(35-u)*.1)/R(u))[e]*.9; U[e] = u
        bronze(m, s, U); marque(a, cx+2, yc-32, 'massif', m); b = ell(a, cx, yc, 21.5, 17.2); mets(a, b, T, np.where((X-cx)-(Y-yc)*.9 > 12, 4, np.where((X-cx)-(Y-yc)*.9 > -8, 3, 2))); h = ell(a, cx, yc, 17.4, 13.6); a[autour(h) & ~h, :3] = rgb(T)[1]
        creux(a, h, cx, yc, 17.4, 13.6, 2.5, -3.5, .42, gam('0c1a18 142c2a 1e4240 2c5c56 40786a'))
        if o == 1: lueur(a, h & (Y > yc+1), cx, yc+9, 15); tresor(a, cx, yc+2, ((-8, 1, 'o', 1), (0, -1, 'd', 1), (8, 1, 'e', 1), (-12, 7, 'd', 0), (11, 7, 'e', 0), (-4, 8, 'e', 0), (4, 9, 'c', 0)), h); eclat_(a, cx+1, yc-3); oeuf(a, cx-24, y0+5, 'o')
        for y in range(yc-11, yc-1): a[y, cx+2:cx+4, :3] = rgb(FER)[[1, 3]]      # son battant
        e = ell(a, cx+3, yc+1, 3.6, 3.6); mets(a, e, FER, np.where(X-cx-3 > Y-yc-1, 3, 1)); touffes(a, y0, ((-21, 1, 3), (22, 1, 3), (27, 3, 2)), cx)
        [piece(a, __import__('monde').amas(l, h_, k), cx+x, y0+y, True) for x, y, l, h_, k in ((31, 4, 13, 8, 4),)]; sol(a, ell(a, cx-8, y0-7, 24, 10))
    return fini(a, cx, y0)
PAILLE_ = gam('a8681c dca02c f6cc50')
@functools.lru_cache(None)
def epouvantail(o=0):
    """aux champs : l'épouvantail de l'île, mais celui-là a trop mangé ; une grosse couture lui ferme le ventre"""
    import moisson as MO
    a = vide(90, 90); cx, y0 = 44, 72; Y, X = grille(a); H = MO.EPOUVANTAIL; P = dict(zip('bcd', gam('5a3416 8a5628 a87038')), **dict(zip('osS', gam('8c6c42 b89460 dcbc88'))), **dict(zip('uvw', gam('2e3c50 48607a 6c88a0'))), **dict(zip('rR', gam('8a5a20 c08838'))), **dict(zip('qpP', gam('a8681c dca02c f6cc50'))), n=(42, 26, 20), l=(106, 74, 34)); TU = gam('1e2838 2e3c50 48607a 6c88a0 8ca8bc')
    def rangs(j0, j1, y, dx=0):
        z = np.zeros(X.shape, bool); L = []
        for j in range(j0, j1):
            for i, c in enumerate(H[j]):
                if c != '.' and not (10 < j < 16 and abs(i-13) > 6): z[y+j-j0, cx+i-13+dx] = True; L.append((y+j-j0, cx+i-13+dx, P[c]))
        a[autour(z) & ~z] = (0, 0, 0, 255)
        for v, u, c in L: a[v, u] = (*c[:3], 255)
    rangs(28, 35, y0-7); yb = y0-22; b = (((X-cx)/15.5)**2+((Y-yb)/np.where(Y > yb, 14.5, 15))**2 <= 1) | (np.abs(X-cx) <= 11+(Y-yb-9)*.4) & (Y > yb+6) & (Y < yb+15+np.array([0, 2, 1, -1, 2, 0, 1, 2, -1, 1])[X % 10]); lum = (X-cx)*.8-(Y-yb)*.75
    mets(a, b, TU, np.where(lum > 10, 4, np.where(lum > 1, 3, np.where(lum > -11, 2, 1)))); pli = b & (np.abs(np.abs(X-cx)-13+np.maximum(0, Y-yb)*.3-np.maximum(0, yb-Y)*.5) < .6) & (np.abs(Y-yb) < 11) & (Y % 7 < 5); a[pli, :3] = rgb(TU)[1]
    # sa pièce : un carré de grosse toile ocre, ses carreaux tissés, son bord à l'ombre, cousu à grands points (R, 28/12 : « retravaille un poil la texture de ce carré »)
    u_, v_ = X-cx-5, Y-yb+7; z = b & (u_ >= 0) & (u_ <= 7) & (v_ >= 0) & (v_ <= 7); C_ = rgb(gam('5c3610 94601e b8802e d0a04c e8c47c')); w = np.where((u_ % 3 == 2) ^ (v_ % 3 == 2), 2, 3); w = np.where((u_ % 3 == 2) & (v_ % 3 == 2), 1, w); w = np.where((u_ == 0) | (v_ == 7), 1, np.where((v_ == 0) | (u_ == 7), 4, w)); a[z, :3] = C_[w][z]; o_ = b & ~z & np.roll(z, (1, -1), (0, 1)); a[o_, :3] = rgb(TU)[0]
    for i, j in ((1, -1), (5, -1), (1, 7), (5, 7), (-1, 2), (-1, 5), (7, 2), (7, 5)):
        for q in (0, 1): f = b & (u_ == i+(q if j in (2, 5) else 0)) & (v_ == j+(q if j in (-1, 7) else 0)); a[f, :3] = rgb(CORDE)[4]
    yo = yb+6; t = ((X-cx)/10.5)**2+((Y-yo)/7.)**2 <= 1; c_ = [(u, round(yo-3+2.6*(1-(u/10)**2))) for u in range(-10, 11)]
    if o:
        # la couture a lâché, d'un bout à l'autre : la lèvre du bas pend sous le poids, celle du haut reste tendue. Aucun rabat de côté : rien ne s'ouvre par là (R, 28/12)
        w = np.abs(X-cx)/11.; haut = yo+np.round(2.6*(1-w**2))-4; bas = haut+np.round(9*np.sqrt(np.clip(1-w**2.4, 0, 1))); t = (w < 1) & (Y >= haut) & (Y <= bas) & b; I_ = rgb(gam('0c1018 161e2c 222e42 30405a')); l_ = Y-haut
        a[t, :3] = I_[np.clip(np.where(l_ < 3, 0, np.where(l_ < 6, 1, 2))+((X-cx) % 7 == 3)*1-((X-cx) % 7 == 1)*1, 0, 3).astype(int)][t]      # dedans : l'envers de la tunique, ses plis, l'ombre sous la lèvre du haut
        for i, c in ((-2, None), (-1, 1), (0, 2), (1, 3), (2, None)): q = t & (X-cx == i); a[q, :3] = 0 if c is None else rgb(FONCE)[c]; q &= l_ < 3; a[q, :3] = (a[q, :3]*.6).astype(int)      # le piquet
        if o == 1: tresor(a, cx, yo+1, ((-4, 0, 'o', 1), (4, 0, 'e', 1), (-6, 5, 'o', 0), (6, 5, 'e', 0), (0, 6, 'd', 0)), t); eclat_(a, cx+2, yo+2); oeuf(a, cx+17, y0+4, 'c')
        q = (w < 1.06) & (Y >= haut-1) & (Y < haut) & b; a[q, :3] = rgb(TU)[0]; q = (w < 1.02) & (Y > bas) & (Y <= bas+4) & b; a[q, :3] = rgb(TU)[np.where(Y-bas <= 1, 0, np.where(Y-bas <= 2, 4, np.where(Y-bas <= 3, 3, 0)).astype(int))][q]      # l'ourlet du bas, retourné
        for u in range(-9, 10, 3):      # les points cassés : un bout de fil en haut, un en bas
            y1 = int(haut[0, cx+u]); y2 = int(bas[0, cx+u]); a[y1-3:y1+(1 if u % 2 else 2), cx+u, :3] = rgb(CORDE)[3]; a[y1-3, cx+u, :3] = rgb(CORDE)[4]
            if abs(u) < 9: q = b[y2+2:y2+5, cx+u] & b[y2+3:y2+6, cx+u]; a[y2+2:y2+5, cx+u, :3][q] = rgb(CORDE)[[4, 3, 2]][q]
        for x, y in ((-20, 3), (-15, 5), (-23, 5)): a[y0+y, cx+x:cx+x+4, :3] = P['p'][:3]; a[y0+y, cx+x:cx+x+4, 3] = 255; a[y0+y+1, cx+x+1:cx+x+5] = (*P['q'][:3], 255)
    else:
        for u, v in c_: a[v+3, cx+u, :3] = rgb(TU)[0]; a[v+4, cx+u, :3] = rgb(TU)[1]
        for u in range(-9, 10, 3): v = round(yo-3+2.6*(1-(u/10)**2))+3; a[v-2:v+3, cx+u, :3] = rgb(CORDE)[[4, 3, 3, 3, 2]]      # la couture, à grands points
        for x, y in ((-6, 9), (8, 8)): a[yo+y-3:yo+y, cx+x, :3] = P['P'][:3]      # la paille dépasse
    marque(a, cx+0-4*(BANDE == 'massif'), yb-11, 'foret', b)
    for s_ in (-1, 1):      # les bras : la traverse, la manche en loques, la paille au bout
        u = (X-cx)*s_; z = (u > 8) & (u < 24) & (np.abs(Y-y0+38) <= 1); mets(a, z, FONCE, np.where(Y < y0-38, 4, 2)); z = (u > 17) & (u < 23) & (np.abs(Y-y0+38-((u*7) % 3-1)) <= 2.6-(u-18)*.3); mets(a, z, PAILLE_, np.where((X*5+Y*3) % 7 < 3, 2, np.where((X+Y*2) % 5 < 2, 0, 1)))
        z = (u > 6) & (u < 19) & (Y >= y0-41+(u > 14)) & (Y <= y0-34+np.array([0, 1, -1, 1, 0, 2, -1])[X % 7]); mets(a, z, TU, np.where(Y < y0-39, 3, 2)+(s_ > 0)-(Y > y0-36))
    rangs(11, 16, y0-41, 0); z = (np.abs(X-cx) <= 8+(Y-y0+36)*.6) & (Y >= y0-37) & (Y <= y0-34) & (a[..., :3].sum(-1) == 0); a[z, :3] = rgb(TU)[np.where(X > cx+4, 3, 2)][z]; rangs(0, 11, y0-52); sol(a, ell(a, cx-4, y0, 13, 4)); return fini(a, cx, y0)
TOUS = dict(barrique=barrique, tronc=tronc, wagonnet=wagonnet, ruine=ruine, barque=barque, cloche=cloche, epouvantail=epouvantail)
@functools.lru_cache(None)
def cache_de(nom, o=0, bande=None, **k):
    """une cachette à la marque d'une bande (`foret`, `massif`, `lac`) : celle du camp le plus proche (R, 2/1/2027), quelle que soit la cachette ; k : le royaume ou l'appareil du mur, pour `ruine`"""
    global BANDE
    BANDE = bande
    try: return TOUS[nom].__wrapped__(o, **k)
    finally: BANDE = None
NOMS = dict(barrique=('la barrique échouée', 'sable'), tronc=('le tronc creux', 'bois'), wagonnet=('le wagonnet oublié', 'mont'), ruine=('la brique qui bouge', 'herbe'), barque=('la barque retournée', 'herbe'), cloche=('la cloche tombée', 'herbe'), epouvantail=('le gros épouvantail', 'champ'))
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
