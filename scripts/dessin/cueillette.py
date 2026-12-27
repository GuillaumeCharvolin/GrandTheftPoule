"""La cueillette : une grosse touffe d'herbes qui se mangent, en fleur (l'ail des ours) ; une main la tient, la serpe tire dessus pour rien, plusieurs fois, tout pareil ; et d'un coup, boum, tout le bouquet vient dans la main (le rythme demandé par l'utilisateur).
Ce qui se cueille est en fleur. Repousse en trois images : coupée, des feuilles sans fleurs (on ne cueille pas), en fleur.
Comme pour la faux : chaque feuille et chaque épi est une courbe recalculée ; le corps est une image qui existe déjà, déplacée de quelques pixels et tournée.
python3 cueillette.py -> cueillette.gif ; `cycle` -> cueillette.png ; avec `lin` : le même geste sur le lin (lin.gif, lin.png)"""
from base import art_
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, moisson as M, outils as O, rochers as R_
from arbres import N, gam, hx
TIGE = gam('2c5c20 5a9a34'); CREUX = hx('16301a')
# feuille : cinq verts frais ; fleur : quatre tons et le cœur ; large, long, combien : les feuilles ; pied : le bas des tiges, blanc comme un légume
PLANTES = {'ail': dict(nom="l'ail des ours", feuille=gam('1c4a1e 357a28 5cac38 94d454 d0f090'), fleur=gam('5c8c50 b8ccc0 e8f0ec ffffff f0c830'), W=6.5),
           'lin': dict(nom='le lin', feuille=gam('1e4a30 34703c 549a4c 84c068 c0e494'), fleur=gam('2440a0 3c68d8 6498f4 a8ccff fff4c8'), W=4.2)}

# ─── la plante ───
def courbe(x, y, a0, a1, L):
    """une tige : de l'angle a0 (0 : droit en l'air, plus : vers la droite) à l'angle a1"""
    n = 2*L; c = np.radians(a0+(a1-a0)*(np.linspace(0, 1, n+1)**1.3)); return x+np.concatenate([[0], np.cumsum(np.sin(c[:-1]))/2]), y-np.concatenate([[0], np.cumsum(np.cos(c[:-1]))/2]), c
def feuille(S, x, y, a0, a1, L, W, T, sombre=0):
    """une feuille large : la nervure claire, un côté à la lumière (en haut à droite), l'autre à l'ombre, un bord foncé qui la détache des autres"""
    X, Y, c = courbe(x, y, a0, a1, L); n = len(X)-1; F = {}
    for i in range(math.floor(X.min()-W), math.ceil(X.max()+W)+1):
        for j in range(math.floor(Y.min()-W), math.ceil(Y.max()+W)+1):
            D = (X-i)**2+(Y-j)**2; k = int(np.argmin(D)); t = k/n; v = (i-X[k])*math.cos(c[k])+(j-Y[k])*math.sin(c[k]); e = D[k]**.5
            if e-abs(v) > .7: continue
            w = W/2*math.sin(math.pi*min(1, .08+t*.92)**.85)+.35
            if abs(v) > w: continue
            clair = v*(math.cos(c[k])-math.sin(c[k])) > 0      # de quel côté tombe la lumière
            q = 3 if abs(v) < .5 and .1 < t < .85 else (2 if clair else 1)+(1 if clair and t > .55 and abs(v) < w-.8 else 0)
            if abs(v) > w-.75 and W > 3: q = max(0, q-1)
            F[i, j] = T[max(0, min(4, q-sombre))]
    S.update(F)
def fleur(S, x, y, a0, a1, L, e, g, petit=0):
    """une tige et sa fleur : un bouquet d'étoiles blanches au cœur jaune ; un creux sombre la détache des autres"""
    X, Y, c = courbe(x, y, a0, a1, L); T = PLANTES[e]['fleur']; F = {}; a, b, t = X[-1], Y[-1], c[-1]*.6; u, v = math.cos(t), math.sin(t)
    for k in range(len(X)): S[round(X[k]), round(Y[k])] = TIGE[1 if k % 6 else 0]
    ici = lambda i, h: (round(a+u*i+v*h), round(b+v*i-u*h))
    if e == 'ail':
        u, v = 1, 0; E = ((-2, 0), (2, 0), (0, 3)) if petit else ((-2, 0), (2, 0), (-4, 3), (0, 3), (4, 3), (-2, 6), (2, 6))      # rangées comme des alvéoles
        for i, h in E:      # derrière, un fond vert pâle qui les rassemble
            for q in (-1, 0, 1):
                for w in (-1, 0, 1): p = ici(i, h); F.setdefault((p[0]+q, p[1]+w), T[0])
        for i, h in E:
            p = ici(i, h); clair = i-(3-h)*.6 > -2.5
            for q, w in ((-1, 0), (0, 1), (0, -1), (1, 0)): F[p[0]+q, p[1]+w] = T[3 if clair and (q, w) in ((0, -1), (1, 0)) else 2 if clair else 1 if (q, w) in ((-1, 0), (0, 1)) else 2]
            F[p] = T[4]
    if e == 'lin':      # cinq pétales bleus autour d'un cœur pâle, ou un bouton encore fermé
        b -= 1; x0, y0 = round(a), round(b)
        for i, j, k in ((0, -1, 3), (1, 0, 2), (0, 1, 1), (-1, 0, 1), (1, -1, 3), (0, 0, 2)) if petit else ((0, -2, 3), (1, -2, 3), (-1, -1, 2), (0, -1, 3), (1, -1, 3), (2, -1, 2), (-2, 0, 1), (-1, 0, 2), (1, 0, 3), (2, 0, 2), (-1, 1, 1), (0, 1, 2), (1, 1, 1)): F[x0+i, y0+j] = T[k]
        if not petit: F[x0, y0] = T[4]
    for p in F:
        for w in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            w = p[0]+w[0], p[1]+w[1]
            if w not in F and w in S: S[w] = CREUX
    S.update(F)
def graine(g, e):
    """la forme d'une touffe : ses feuilles (l'ordre du fond vers l'avant) et ses fleurs"""
    r = random.Random(g*7+1); u = lambda a: r.uniform(-a, a); W = PLANTES[e]['W']
    if e == 'ail':      # de grandes feuilles larges et tendres, qui montent puis retombent
        F = [(-1, -34+u(4), -70+u(8), 19, W, 1), (1, 36+u(4), 72+u(8), 19, W, 1), (0, -12+u(4), -30+u(6), 19, W, 1), (0, 14+u(4), 32+u(6), 19, W, 1)]
        D = [(-2, -56+u(4), -104+u(8), 15, W, 0), (2, 56+u(4), 104+u(8), 15, W, 0), (-1, -24+u(4), -62+u(8), 15, W, 0), (1, 26+u(4), 64+u(8), 15, W, 0), (0, u(4), 10+u(8), 12, W, 0)]
        E = [(-1, -22+u(3), -34+u(4), 22+r.randint(-1, 1), 1), (1, 23+u(3), 35+u(4), 21+r.randint(-1, 1), 1), (0, u(3), 3+u(5), 26+r.randint(-1, 1), 0)]
    if e == 'lin':      # une gerbe de tiges fines et serrées, presque droites, les fleurs tout en haut
        F = [(s*(1+q*1.2), s*(6+q*11)+u(4), s*(10+q*15)+u(6), 20-q*1.5+u(1), W, 1) for q in range(3) for s in (-1, 1)]
        D = [(s*(1.2+q*1.6), s*(5+q*13)+u(4), s*(12+q*20)+u(7), 13-q*1.6+u(1), W, 0) for q in range(3) for s in (-1, 1)]
        E = [(x, a+u(4), a*1.35+u(5), L+r.randint(-2, 2), q) for x, a, L, q in ((-3, -29, 20, 1), (3, 30, 20, 1), (-1, -9, 27, 1), (2, 10, 28, 1), (-2, -21, 24, 0), (2, 22, 24, 0), (0, 1, 24, 0), (-1, -11, 20, 0), (1, 13, 19, 0))]
    return F, D, E
@functools.lru_cache(None)
def touffe(etat='fleur', plie=0, g=0, e='ail'):
    """la touffe : {(x, y): couleur}, (0, 0) = son pied. plie : où elle penche (degrés)"""
    F, D, E = graine(g, e); S = {}; k = 1 if etat == 'fleur' else .62; T = PLANTES[e]['feuille']; pl = lambda a0, a1: (a0+plie*.4, a1+plie); large = lambda W: W*(1 if k == 1 else .8 if W > 4 else 1) if e != 'lin' else W*(1 if k == 1 else .75)
    for x, a0, a1, L, W, q in F: feuille(S, x, -1, *pl(a0, a1), round(L*k), large(W), T, q)
    if etat == 'fleur':
        for i, (x, a0, a1, L, petit) in enumerate(E): fleur(S, x, -2, *pl(a0, a1*.9), L, e, g*10+i, petit)
    for x, a0, a1, L, W, q in D: feuille(S, x, 0, *pl(a0, a1), round(L*k), large(W), T, q)
    return S
def coupee(im, x, y, e='ail'):
    """ce qui reste : des bouts de tiges, sans contour noir, on marche dessus"""
    px = im.load()
    for i, j, h, d in ((-5, 0, 2, -1), (-2, -2, 3, 0), (1, 1, 2, 0), (4, -1, 3, 1), (-3, 3, 2, 0), (6, 2, 2, 0)):
        px[x+i-1, y+j+1] = px[x+i, y+j+1] = px[x+i+1, y+j+1] = hx('1c3a1c')
        for z in range(h+1): X = x+i+(d if z > 1 else 0); px[X, y+j-z] = hx('c8e0a0') if z == h else TIGE[1]; px[X-1, y+j-z] = TIGE[0]
    for i, j in ((-9, 2), (9, 0), (2, 5)): px[x+i, y+j] = PLANTES[e]['feuille'][2]; px[x+i+1, y+j] = PLANTES[e]['feuille'][3]
def dessine(im, x, y, P): M.rang(im, [(x, y, P)])
@functools.lru_cache(None)
def bouquet(penche=0, g=0, e='ail'):
    """ce qu'on a en main : (0, 0) = la main ; les tiges coupées dessous, quelques feuilles, les fleurs au-dessus"""
    F, D, E = graine(g, e); S = {}; f, W = PLANTES[e]['feuille'], PLANTES[e]['W']
    for k, a in enumerate((-16, -7, 2, 10, 18)):
        X, Y, _ = courbe(0, 0, 180+penche*.8+a, 180+penche*.8+a*1.2, 6+k % 2)
        for u, v in zip(X, Y): S[round(u), round(v)] = TIGE[k % 2]
        S[round(X[-1]), round(Y[-1])] = hx('e4f4c0')
    for a0, a1, L, q in ((-40, -74, 10, 1), (42, 76, 10, 1), (-14, -26, 12, 1), (16, 30, 12, 1)): feuille(S, 0, -1, a0+penche, a1+penche*1.2, L, W*.85, f, q)
    for i, (x, a0, a1, L, petit) in enumerate(E): fleur(S, x*.4, -1, a0*.75+penche, a1*.85+penche*1.15, L-5, e, g*10+i, petit if e == 'lin' else 1)
    for a0, a1, L in ((-30, -58, 9), (28, 60, 9), (2, 6, 8)): feuille(S, 0, 0, a0+penche, a1+penche*1.2, L, W*.85, f, 0)
    return S

# ─── le geste : une main tient la touffe, l'autre tire la serpe vers soi ───
PAS = 24      # de l'herboriste à la touffe
# (la vue du corps, son pas, son avancée, la main qui coupe : x, hauteur, angle de la serpe (moins : tournée de l'autre côté) ; la main qui tient : x, hauteur)
POSES = {'repos': ('E', None, 0, (8, 11, 112.5), (4, 9)), 'approche': ('E', 4, 2, (9, 13, 67.5), (14, 10)), 'leve': ('E', 4, 3, (10, 18, 22.5), (15, 10)), 'accroche': ('E', 4, 4, (11, 8, 90), (16, 12)), 'tire': ('E', 4, 2, (8, 9, 90), (16, 12)), 'lache': ('E', None, 0, (7, 11, 90), (12, 10)),
         'haut': ('SE', 4, 1, (10, 21, 0), (16, 10)), 'plante': ('E', 4, 5, (12, 8, 90), (15, 12)), 'force': ('E', 4, 1, (9, 9, 90), (16, 12)), 'force2': ('E', 4, 0, (9, 9, 90), (17, 12)), 'boum': ('SE', 0, -4, (4, 8, 112.5), (15, 18)), 'montre': ('SE', None, -3, (-9, 9, -135), (13, 18)), 'range': ('E', None, -1, (8, 11, 112.5), (6, 11))}
COUP = ['approche', 'leve', 'leve', 'accroche', 'tire', 'tire', 'lache']+['repos']*7; IMPACT = 3
DERNIER = ['approche', 'leve']+['haut']*5+['plante']+['force', 'force2']*4+['boum']*3+['montre']*20+['range']*2; CHOC, BOUM = 7, 16; DEBUT = 6
PLI = {0: 8, 1: -9, 2: -13, 3: 9, 4: 5, 5: -4, 6: 2}      # la touffe suit la serpe, puis revient
MIROIR = M.MIROIR
def duree(n): return DEBUT+len(COUP)*(n-1)+len(DERNIER)
def pose(t, n):
    if t < DEBUT: return 'repos', -1, 0
    q, i = divmod(t-DEBUT, len(COUP))
    if q < n-1: return COUP[i], q, i
    i = t-DEBUT-len(COUP)*(n-1); return (DERNIER[i] if i < len(DERNIER) else 'repos'), n-1, i
def brin(im, x, y, k, e):
    """une feuille ou deux pétales, sans contour : ils tombent et restent"""
    px = im.load(); x, y = round(x), round(y); f, v = PLANTES[e]['fleur'], PLANTES[e]['feuille']; T = (f[1], f[3]) if k % 3 else (v[2], v[3]); px[x, y] = T[0]; px[x+1, y] = T[1]
    if k % 3 == 0: px[x+1, y+1] = T[0]
def vole(im, x, y, sol, s, t, n, force, g, plante):
    r = random.Random(g)
    for k in range(n):
        u, v, w = r.uniform(-1.1, 1.1), r.uniform(-.3, .8), force*r.uniform(.5, 1.1); e = t-k % 3; bas = sol+v*8
        if e < 0: continue
        fin = (w+math.sqrt(w*w+.44*max(0, bas-y)))/.22; e = min(e, fin); brin(im, x+u*e+(math.sin(e*.7+k) if e < fin else 0), y-w*e+.11*e*e if e < fin else bas, k, plante)
def lui(im, x, y, s, nom, qui, devant=None, bras=True):
    """le corps, la touffe (devant : ce qu'on dessine entre le corps et les mains), la serpe et les deux mains"""
    vue, pas, d, (sx, sz, an), (hx_, hz) = POSES[nom]; vue = vue if s > 0 else MIROIR[vue]; X = x+s*d; me, ou, id_ = qui; im.alpha_composite(A.ombre(), (X-9, y-2)); im.alpha_composite(B.corps(me, ou, vue, pas, qui=id_), (X-(16 if s > 0 else 15), y-36)); P = O.main_de(me, ou, 0, id_)
    def main(u, z): px = im.load(); [px.__setitem__((X+s*u-1+i, y-z-1+j), c) for (i, j), c in O.dessin_main(P).items()]
    if devant: devant(X+s*hx_, y-hz)
    main(hx_, hz); px = im.load(); [px.__setitem__((X+s*sx-1+i, y-sz-1+j), c) for (i, j), c in O.dessin('serpe', 3, s if an >= 0 else -s, abs(an)).items()]; main(sx, sz)
def etape(im, x, y, s, t, n, qui, g=0, p='ail'):
    """(x, y) : le pied de la touffe ; s : de quel côté regarde l'herboriste"""
    nom, q, i = pose(t, n); der = q == n-1; cou = lambda X, Y: None; hy = x-s*PAS
    if der and i >= BOUM:
        e = i-BOUM; coupee(im, x, y, p)
        if i < len(DERNIER)-2: cou = lambda X, Y: dessine(im, X, Y, bouquet(s*(34, 6, -4)[e] if e < 3 else s*(12 if e < 5 else 16), g, p))
        lui(im, hy, y, s, nom, qui, cou); vole(im, x, y-14, y+3, s, e, 16, 2.1, 5, p)
    else:
        if der: plie = {CHOC: 10}.get(i, (-15 if i % 2 else -19) if i > CHOC else 0)
        else: plie = PLI.get(i-IMPACT, 0) if q >= 0 else 0
        M.ombre(im, x, y+1, 14); dessine(im, x, y, touffe('fleur', s*plie, g, p)); lui(im, hy, y, s, nom, qui)
    for c in range(n-1): vole(im, x, y-15, y+3, s, t-(DEBUT+len(COUP)*c+IMPACT+1), 2, 1.3, c+11, p)

# ─── le sous-bois : rien de tout ça ne se cueille, on marche dedans, donc pas de contour noir ───
SOLEIL = gam('2c6420 3e8028 509634 78b84a'); MOUSSE = gam('1c3f18 255520 2e6a22 3c7e2a'); HUMUS = gam('33291a 44351f 584527 7a5c30'); FOUGERE = gam('1f4a1c 2f6c26 4a9234 78b84c')
def sol(w, h, pieds, g=6, soleil=()):
    """le sol de la forêt : la façon de la carrière, en mousse ; de la terre et des feuilles mortes au pied des arbres"""
    Xs, Ys = np.meshgrid(np.arange(w), np.arange(h)); C = R_.cellules(g+53, w, h, 17, .42)+R_.cellules(g+54, w, h, 8, .42)*.5; e = R_.bruit(g, w, h, 26)*9+R_.bruit(g+1, w, h, 8)*4; pres = np.min([np.hypot(Xs-x, (Ys-y)*1.7) for x, y in pieds], 0)-26+e
    T = np.array(MOUSSE+HUMUS, np.uint8); a = T[np.where(pres < 0, 4+np.select([C > .85, C < -.9], [2, 0], 1), np.where(pres < 2.5, 0, np.select([C > 1.05, C < -.95], [3, 1], 2)))]
    if soleil:      # là où le soleil passe entre les arbres : les mêmes plaques, plus claires
        lu = (np.min([np.hypot(Xs-x, (Ys-y)*1.55)-r_ for x, y, r_ in soleil], 0)+e*1.3 < 0) & (pres >= 2.5); a = np.where(lu[..., None], np.array(SOLEIL, np.uint8)[np.select([C > 1.05, C < -.95], [3, 1], 2)], a)
    im = Image.fromarray(a).convert('RGBA'); r = random.Random(g); q = im.load(); F = gam('8a5a24 b07830 6a3e1c c89040')
    for _ in range(w*h//110):      # des feuilles mortes, seulement sous les arbres ; ailleurs, des brins d'herbe
        x, y = r.randrange(3, w-5), r.randrange(3, h-4)
        if pres[y, x] < -5:
            c, d = r.choice(((F[0], F[1]), (F[2], F[0]), (F[1], F[3]))); m = r.choice((1, -1))
            for u, v, k in ((0, 0, c), (m, 0, d), (0, 1, HUMUS[0]), (m, -1, d), (2*m, -1, c)): q[x+u, y+v] = k
        elif pres[y, x] > 4 and r.random() < .6: c = SOLEIL[3] if soleil and lu[y, x] else MOUSSE[3]; q[x, y] = q[x, y+1] = c; q[x+2, y+1] = c
    return im
def fougere(im, x, y, g):
    """des frondes en arc, pleines, au bord denté"""
    r = random.Random(g); px = im.load(); D_ = [(s*a+r.uniform(-6, 6), s*(a+58), L) for a, s, L in ((66, -1, 12), (64, 1, 12), (8, 1 if g % 2 else -1, 11), (36, -1, 13), (38, 1, 13))]
    for X in range(-7, 8): px[x+X, y+1] = MOUSSE[0]; abs(X) < 5 and px.__setitem__((x+X, y+2), MOUSSE[0])
    for a0, a1, L in D_:
        X, Y, c = courbe(x, y, a0, a1, L); n = len(X)-1; T = {}
        for k in range(1, n+1):
            t = k/n; l = max(0, round(3.1*math.sin(math.pi*min(1, .12+t*.88))**.8)-(k//2 % 2)); u, v = math.cos(c[k]), math.sin(c[k]); haut = u-v > 0
            for q in range(1, l+1):
                T[round(X[k]+u*q), round(Y[k]+v*q)] = FOUGERE[2 if haut else 1]; T[round(X[k]-u*q), round(Y[k]-v*q)] = FOUGERE[1 if haut else 2]
        for k in range(1, n+1): T[round(X[k]), round(Y[k])] = FOUGERE[3 if k > n*.25 else 0]
        for p, k in T.items():      # une ombre fine dessous la détache de la fronde de derrière
            b = p[0], p[1]+1
            if b not in T: px[b] = FOUGERE[0]
        for p, k in T.items(): px[p] = k
def champignon(im, x, y, k):
    """un petit cèpe, ou une amanite : un chapeau rond, un pied, son ombre"""
    px = im.load(); T = gam('7a3c1c b0622c d89048') if k % 3 else gam('8e1410 d42a1c f4664a')
    for i in range(-3, 4): px[x+i, y+1] = MOUSSE[0]
    for i, j, c in [(i, j, ('b8a47c', 'd8c8a0', 'f0e4c4')[i+1]) for i in (-1, 0, 1) for j in (0, -1, -2)]: px[x+i, y+j] = hx(c)
    for j, a, b in ((-3, -3, 3), (-4, -3, 3), (-5, -2, 2), (-6, -1, 1)):
        for i in range(a, b+1): px[x+i, y+j] = T[0 if j == -3 or i == a else 2 if i >= b-1 and j < -3 else 1]
    if k % 3 == 0:
        for i, j in ((-1, -5), (1, -4), (-2, -4)): px[x+i, y+j] = hx('ffffff')
@functools.lru_cache(None)
def pierre(g, l): return R_.rocher([R_.bloc(-l*.2, 0, l*1.15, l*.8, l*.7, g), R_.bloc(l*.6, 2, l*.6, l*.55, l*.4, g+5)], g, mousse=.8, taille=(48, 40, 24, 32))
def arbre(im, code, x, y): im.alpha_composite(A.quel(code), (max(0, x-A.CX), max(0, y-A.SOL)), (max(0, A.CX-x), max(0, A.SOL-y), 400, 400))
IMAGE = 18
# (les arbres ; les plantes : état, forme ; ceux qui cueillent : côté, combien de fois, qui, forme ; les champignons ; les pierres ; le soleil)
SCENES = {'ail': ([('2A', 24, 74), ('4C', 62, 62), ('2B', 104, 56), ('2E', 142, 50), ('4B', 190, 58), ('2A', 238, 56), ('2C', 288, 72), ('2B', 8, 150), ('2E', 306, 158), ('4E', 316, 112)],
                  {(76, 104): ('fleur', 2), (150, 100): ('jeune', 0), (268, 118): ('fleur', 1), (196, 178): ('fleur', 2), (52, 176): ('coupée', 0), (256, 172): ('jeune', 1)},
                  {(214, 116): (1, 4, ('herboriste', 'port', 'griselidis_racine'), 0), (118, 164): (-1, 5, ('herboriste', 'port', 'tugdual_serpolet'), 1)},
                  ((42, 90, 0), (49, 93, 1), (288, 192, 0), (280, 195, 0), (100, 196, 1), (108, 199, 2), (93, 200, 2)), ((180, 84, 3, 8), (30, 122, 5, 9), (232, 200, 8, 8)), ()),
          'lin': ([('4B', 18, 70), ('2A', 56, 56), ('4C', 96, 60), ('2E', 226, 50), ('4E', 262, 60), ('2B', 300, 76), ('2C', 4, 146), ('4F', 318, 140), ('2E', 312, 196)],
                  {(104, 100): ('fleur', 1), (150, 86): ('fleur', 3), (254, 104): ('jeune', 0), (66, 128): ('jeune', 1), (190, 194): ('fleur', 2), (238, 166): ('fleur', 0), (70, 184): ('coupée', 0), (270, 172): ('coupée', 1)},
                  {(208, 122): (1, 4, ('herboriste', 'port', 'griselidis_racine'), 0), (122, 154): (-1, 5, ('bandit', 'bande_foret', 'bertrade_houx'), 1)},
                  ((30, 96, 1), (37, 99, 2), (286, 94, 0)), ((282, 122, 5, 9), (24, 196, 3, 8)), ((166, 134, 104),))}
def film(Z=3, plante='ail'):
    """une clairière de la forêt du nord : des touffes en fleur, d'autres qui repoussent (ail) ; le soleil y entre (lin)"""
    w, h, m = 320, 210, 130; P = lambda x, y: (m+x, m+y); AR, PL, CUEILLE, CH, PI, SO = SCENES[plante]; fin = duree(5)+4; occ = [*PL, *CUEILLE, *((X-v[0]*PAS, Y) for (X, Y), v in CUEILLE.items())]
    f = sol(w+2*m, h+2*m, [P(x, y) for _, x, y in AR], soleil=[(*P(x, y), r_) for x, y, r_ in SO]); r = random.Random(4); Q = []; pris = []
    def libre(x, y, d): return all(math.hypot(x-a, (y-b)*1.5) > d for a, b in occ) and all(math.hypot(x-a, (y-b)*1.5) > d*.72 for a, b in pris)
    for _ in range(900):
        x, y = r.randint(6, w-8), r.randint(56, h-6); bord = min(math.hypot(x-a, (y-b)*1.6) for _, a, b in AR)
        if len(pris) < 17 and bord < 48 and bord > 9 and libre(x, y, 26): pris.append((x, y)); Q.append((y, lambda im, x=x, y=y, k=_: fougere(im, *P(x, y), k)))
    for x, y, k in CH: Q.append((y, lambda im, x=x, y=y, k=k: champignon(im, *P(x, y), k)))
    Q += [(y, lambda im, x=x, y=y, g=g, l=l: (M.ombre(im, *P(x, y-1), l+4, 5), im.alpha_composite(pierre(g, l), (m+x-24, m+y-32)))) for x, y, g, l in PI]
    Q += [(y, lambda im, c=c, x=x, y=y: arbre(im, c, *P(x, y))) for c, x, y in AR]; bandes = {}
    for y, d in Q: bandes.setdefault(y, Image.new('RGBA', f.size)); d(bandes[y])
    F = []
    for t in range(fin+3*IMAGE):
        im = f.copy()
        for x, y in sorted([*PL, *CUEILLE, *((None, y) for y in bandes)], key=lambda p: p[1]):
            if x is None: im.alpha_composite(bandes[y]); continue
            if (x, y) in PL: (e, g), p = PL[x, y], plante; X, Y = P(x, y)
            else:
                (s, n, qui, g), p = CUEILLE[x, y], plante; X, Y = P(x, y)
                if t < fin: etape(im, X, Y, s, t, n, qui, g, p); continue
                e = ('coupée', 'jeune', 'fleur')[(t-fin)//IMAGE]
            if e == 'coupée': coupee(im, X, Y, p)
            else: M.ombre(im, X, Y+1, 14 if e == 'fleur' else 10); dessine(im, X, Y, touffe(e, 0, g, p))
            if (x, y) in CUEILLE: lui(im, X-s*PAS, Y, s, 'repos', qui)
        F.append(im.crop((m, m, m+w, m+h)).resize((w*Z, h*Z), 0))
    return F
def cycle(p='ail'):
    """du premier coup au retour"""
    K = 4; l, h, n = 110, 84, 4; d = DEBUT+len(COUP)*(n-1); im = sol(l*4, h*2, [(-99, -99)], 9); T = []; qui = ('herboriste', 'port', 'griselidis_racine')
    for k, nom in enumerate(('en fleur', 'des petits coups', 'il prend son élan', 'boum', 'tout le bouquet', 'coupé', 'sans fleurs', 'en fleur')):
        o = Image.new('RGBA', (300, 260)); x, y = 150, 150
        if k < 5: etape(o, x, y, 1, (0, DEBUT+IMPACT+2, d+5, d+BOUM, d+BOUM+7)[k], n, qui, 0, p)
        elif k == 5: coupee(o, x, y, p)
        else: M.ombre(o, x, y+1, 10 if k == 6 else 14); dessine(o, x, y, touffe('jeune' if k == 6 else 'fleur', 0, 0, p))
        a = x-66 if k < 5 else x-l//2; im.alpha_composite(o.crop((a, y-68, a+l, y-68+h)), (k % 4*l, k//4*h)); T.append((k % 4*l+l//2, k//4*h+2, nom, 24))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(art_({'ail': 'cueillette', 'lin': 'lin'}[p]+'.png'))
QUOI = 'lin' if 'lin' in sys.argv else 'ail'
if __name__ == '__main__' and 'cycle' in sys.argv: cycle(QUOI)
elif __name__ == '__main__' and 'geste' not in sys.argv: O.gif({'ail': 'cueillette.gif', 'lin': 'lin.gif'}[QUOI], film(3, QUOI), 50, 18)
if __name__ == '__main__' and 'geste' in sys.argv:
    T = [int(q) for q in sys.argv[3].split(',')]; s = int(sys.argv[4]); w, h = 100, 72; W = A.herbe(w*4, h*((len(T)+3)//4))
    for k, t in enumerate(T): o = Image.new('RGBA', (240, 200)); etape(o, 120, 130, s, t, 4, ('herboriste', 'port', 'griselidis_racine')); a = 120-60 if s > 0 else 120-40; W.alpha_composite(o.crop((a, 70, a+w, 70+h)), (k % 4*w, k//4*h))
    W.resize((W.width*4, W.height*4), 0).convert('RGB').save(sys.argv[2])
