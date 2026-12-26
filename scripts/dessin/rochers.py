"""Les rochers de l'île et de la carrière, à la taille du PNJ de base (28 px). La lumière vient d'en haut à droite.
Un rocher = quelques blocs taillés par des plans, en volume (x à droite, y vers nous, z en haut ; à l'écran, y - z). Chaque face a un seul ton, décidé par
la lumière ; on n'ajoute que des arêtes, des fissures et des éclats. On mine un `morceau` qui dépasse d'un côté : cassé, on redessine le rocher sans lui, jamais une image retouchée.
`python3 scripts/dessin/rochers.py` → art/patrons/rochers.png (les formes), rochers-morceaux.png et rochers-en-jeu.png (ce qu'on mine), carriere.png (l'ensemble)"""
import sys; sys.dont_write_bytecode = True
import math, os, random
import numpy as np
from PIL import Image, ImageDraw
import arbres as A
from arbres import N, gam, D
W, H, CX, SOL = 144, 136, 72, 112
ROC = gam('20222e 3c4254 626a7c 8e96a2 c4c8c6'); MOUSSE = gam('1c3010 38561c 5a7e2a 86a840 a8c458'); NEIGE = gam('5c7ca8 94b8d4 d4e8f8 f4fcff ffffff')
LUM = np.array((.5, .3, .81)); SEUILS = (.02, .4, .74)

def cellules(g, w, h, pas, ecrase=.7):
    """de petites cassures : chaque point prend la valeur du germe le plus proche, entre -1 et 1 (des bords droits, pas des taches)"""
    r = np.random.RandomState(g % 2**31); a, b = int(w/pas)+2, int(h/pas/ecrase)+2; x, y = np.meshgrid(np.arange(w), np.arange(h)); mieux = np.full((h, w), 1e9); v = np.zeros((h, w))
    for j in range(b):
        for i in range(a):
            px, py, q = (i+r.uniform(-.1, 1.1)-.5)*pas, (j+r.uniform(-.1, 1.1)-.5)*pas*ecrase, r.uniform(-1, 1); k = int(pas*2.6); f = np.s_[max(0, int(py)-k):max(0, int(py)+k), max(0, int(px)-k):max(0, int(px)+k)]     # chaque germe ne joue qu'autour de lui
            d = (x[f]-px+(y[f]-py)*.35)**2+((y[f]-py)/ecrase)**2; m = d < mieux[f]; mieux[f][m] = d[m]; v[f][m] = q
    return v
def bruit(g, w, h, pas):
    """des taches douces entre -1 et 1"""
    r = np.random.RandomState(g % 2**31); a, b = int(w/pas)+3, int(h/pas)+3; G = r.uniform(-1, 1, (b, a)); x, y = np.meshgrid(np.arange(w)/pas, np.arange(h)/pas); i, j = x.astype(int), y.astype(int); u, v = x-i, y-j
    return (G[j, i]*(1-u)+G[j, i+1]*u)*(1-v)+(G[j+1, i]*(1-u)+G[j+1, i+1]*u)*v

# ─── les volumes : des listes de plans (nx, ny, nz, d), le dedans est n·p <= d ───
def plan(az, nz, R, l, o):
    """le plan tourné vers l'azimut az (0 = droite, 90 = vers nous), penché de nz, à la part R du bord de la boîte l = (large, profond, haut)"""
    a = math.radians(az); n = np.array((math.cos(a), math.sin(a), nz)); n = n/np.linalg.norm(n); return (*n, R*(abs(n[0])*l[0]/2+abs(n[1])*l[1]/2+max(n[2], 0)*l[2])+n @ np.array(o))
def bloc(x, y, w, p, h, g=0, effile=.16, coupe=.84, z=0, tourne=0, pente=(0, 0), haut=5, irr=1):
    """un bloc cassé : quatre côtés un peu de travers, les angles et le dessus abattus"""
    r = random.Random(g); l = (w, p, h); o = (x, y, z); L = []
    for az in (0, 90, 180, 270): L.append(plan(az+tourne+r.uniform(-14, 14)*irr, effile+r.uniform(-.08, .12)*irr, r.uniform(.93, 1), l, o))
    for az in (45, 135, 225, 315): L.append(plan(az+tourne+r.uniform(-16, 16)*irr, effile+r.uniform(0, .35)*irr, coupe+r.uniform(-.05, .07), l, o))
    for k in range(haut): L.append(plan(k*360/haut+r.uniform(-30, 30), r.uniform(.7, 1.9), coupe+r.uniform(-.06, .08), l, o))
    n = np.array((pente[0]+r.uniform(-.1, .1)*irr, pente[1]+r.uniform(-.05, .1)*irr, 1)); n = n/np.linalg.norm(n); L.append((*n, n[2]*h+n @ np.array(o))); return dict(p=np.array(L), z=z)
def boule(x, y, a, b, c, g=0, n=30, z=None):
    """un galet : beaucoup de petites faces"""
    r = random.Random(g); L = []; z = c*.45 if z is None else z
    for k in range(n):
        nz = 1-1.5*(k+.5)/n; q = math.sqrt(max(0, 1-nz*nz)); t = k*2.39996+r.uniform(-.25, .25); v = np.array((math.cos(t)*q, math.sin(t)*q, nz)); L.append((*v, math.sqrt((a*v[0])**2+(b*v[1])**2+(c*v[2])**2)*r.uniform(.93, 1.03)+v @ np.array((x, y, z))))
    return dict(p=np.array(L), z=0)
def coupe(plans, sx, sy, bas=-1e9, tremble=0):
    """le long du regard : d'où à où on est dans le volume, et par quelle face on y entre et on en sort"""
    hi = np.full(sx.shape, 1e9); lo = np.full(sx.shape, float(bas)); fh = np.full(sx.shape, -1); fl = np.full(sx.shape, -1); ok = np.ones(sx.shape, bool)
    for k, (a, b, c, d) in enumerate(plans):
        q = b+c; B = d+tremble-a*sx-b*sy
        if q > 1e-6: t = B/q; m = t < hi; hi[m] = t[m]; fh[m] = k
        elif q < -1e-6: t = B/q; m = t > lo; lo[m] = t[m]; fl[m] = k
        else: ok &= B >= 0
    return lo, hi, fl, fh, ok & (hi > lo)

def rocher(blocs, g=0, fissures=(), mousse=0, neige=0, tons=ROC, taille=(W, H, CX, SOL), usure=1, eclats=1):
    """l'image d'un tas de blocs. fissures : (plan, [plans qui la bornent], force). Un bloc peut être d'une autre `roche`, ou en laisser voir (`affleure`)"""
    w, h, cx, sol = taille; X, Y = np.meshgrid(np.arange(w), np.arange(h)); sx, sy = X-cx+0., Y-sol+0.; Z = np.full((h, w), -1e9); I = np.full((h, w), -1); F = np.full((h, w), -1); NO = np.zeros((h, w, 3)); M = np.zeros((h, w), int)
    grain = bruit(g+1, w, h, 8)*1.1*usure+bruit(g+2, w, h, 4)*.5*usure
    for k, b in enumerate(blocs):
        lo, hi, _, f, ok = coupe(b['p'], sx, sy, b['z'], grain); n = b['p'][f][..., :3]; 
        q = ok & (hi > Z); Z[q] = hi[q]; I[q] = k; F[q] = f[q]; NO[q] = n[q]
    plein = I >= 0; P = np.stack((sx, sy+Z, Z), -1)
    dec = lambda a, dx, dy, v: np.roll(a, (-dy, -dx), (0, 1)) if v is None else np.pad(a, 1, constant_values=v)[1+dy:1+dy+h, 1+dx:1+dx+w]
    base = NO @ LUM; T0 = np.digitize(base, SEUILS); C = cellules(g+3, w, h, 13)+cellules(g+4, w, h, 7)*.5; T = np.where(C > 1, T0+1, np.where(C < -1, T0-1, T0)); T = np.clip(T, 0, 3)
    # la mousse et la neige : sur ce qui regarde le ciel
    ciel = NO[..., 2]+bruit(g+5, w, h, 7)*.5+bruit(g+6, w, h, 2)*.2
    if mousse: M[plein & (M == 0) & (ciel > 1.35-mousse)] = 1
    if neige: M[plein & (ciel > 1.25-neige)] = 2
    # les arêtes : la face la plus claire prend un filet encore plus clair, interrompu
    trou = bruit(g+7, w, h, 4); arete = np.zeros((h, w), bool); id_ = I*1000+F
    for dx, dy in ((0, 1), (-1, 0)):
        v, l2 = dec(id_, dx, dy, -1), dec(NO @ LUM, dx, dy, 9.); arete |= plein & (dec(I, dx, dy, -1) == I) & (v != id_) & (NO @ LUM > l2+.12)
    T = np.where(arete & (trou > -.35), np.minimum(T+1, 4), T); r = random.Random(g)
    # les éclats : une petite marche, un trait clair et son ombre
    ys, xs = np.nonzero(plein); calme = bruit(g+8, w, h, 15)-.12
    for _ in range(int(len(xs)/110*eclats)):
        k = r.randrange(len(xs)); x, y = xs[k], ys[k]
        if calme[y, x] < 0: continue
        l = r.choice((3, 4, 5)); v = r.choice((0, 0, 1))     # couché, ou debout
        for i in range(l):
            a, b = (x, y+i) if v else (x+i, y); o = (a-1, b) if v else (a, b+1)
            for (e, q), dt in (((a, b), -1), (o, 1 if i < l-1 else 0)):
                if 0 <= e < w and 0 <= q < h and plein[q, e] and id_[q, e] == id_[y, x]: T[q, e] = min(3, max(0, T0[q, e]+dt))
    # un bloc devant un autre : le trait noir est sur celui de derrière ; le bord d'un creux aussi
    noir = np.zeros((h, w), bool); lever = np.zeros((h, w), bool)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        zi, ii = dec(Z, dx, dy, -1e9), dec(I, dx, dy, -1); noir |= plein & (ii >= 0) & (ii != I) & (zi > Z)
    for q, bornes, force, seul in [(*f, None) for f in fissures]+[(*f, k) for k, b in enumerate(blocs) for f in b.get('fissures', ())]:
        f = P @ np.array(q[:3])-q[3]+bruit(g+11, w, h, 5)*2.2; o = plein & np.all([P @ np.array(b[:3]) <= b[3] for b in bornes] or [plein], axis=0)
        if seul is not None: o &= I == seul
        li = o & (((f > 0) != (dec(f, 0, 1, None) > 0)) | ((f > 0) != (dec(f, 1, 0, None) > 0))) & (dec(I, 0, 1, -1) == I) & (dec(I, 1, 0, -1) == I)
        lever |= dec(li, 0, -1, False) & ~li; noir |= li & (force > 1); T = np.where(li & (force < 2), 0, T)
    T = np.where(lever & plein, np.minimum(T+1, 3), T); G = [tons, MOUSSE, NEIGE]
    for k, b in enumerate(blocs):       # l'autre roche affleure sur le rocher, autour de ce qui dépasse
        for x_, z_, rx, rz, ro, ici, s_ in b.get('affleure', ()):
            e = np.hypot((P[..., 0]-x_)/rx, (P[..., 2]-z_)/rz)+cellules(g+21+k, w, h, 7, .8)*.4; q = (I == k) & (e < 1)
            M[q] = len(G); G.append(ro[0]); T = np.where(q, ro[1](P-np.array(ici), T, g+k, dict(s=s_, partout=1)), T)
    for k, b in enumerate(blocs):       # une autre roche : ses couleurs, et sa texture (elle rend l'indice de la couleur de chaque pixel)
        if 'roche' in b: q = I == k; M[q] = len(G); G.append(b['roche'][0]); T = np.where(q, b['roche'][1](P-np.array(b['ici']), T, g+k, b), T)
    im = Image.new('RGBA', (w, h)); px = im.load()
    for y, x in zip(ys, xs): px[int(x), int(y)] = N if noir[y, x] else G[M[y, x]][T[y, x]]
    S = {(int(x), int(y)) for y, x in zip(ys, xs)}
    for p in S:
        for q in A.voisins(p):
            if q not in S and 0 <= q[0] < w and 0 <= q[1] < h: px[q] = N
    return im

F_ = lambda az, nz, d: (*(lambda n: n/np.linalg.norm(n))(np.array((math.cos(math.radians(az)), math.sin(math.radians(az)), nz))), d)
ROCHERS = {
 # 1. les gros blocs cassés
 '1A': lambda **k: rocher([bloc(0, -16, 74, 28, 46, 3)], 3, **{'fissures': [(F_(20, .2, 8), [], 1)], **k}),
 '1B': lambda **k: rocher([bloc(-14, -26, 54, 24, 58, 5), bloc(22, -18, 42, 20, 34, 9)], 5, **{'fissures': [(F_(-20, .5, 12), [], 1)], **k}),
 '1C': lambda **k: rocher([bloc(16, -21, 50, 24, 62, 12, effile=.24), bloc(-22, -18, 46, 22, 40, 14)], 7, **k),
 '1D': lambda **k: rocher([bloc(0, -18, 84, 28, 34, 21, pente=(.35, 0))], 9, **{'fissures': [(F_(10, .1, -10), [], 1), (F_(0, -.3, 14), [], 1)], **k}),
 '1E': lambda **k: rocher([bloc(-26, -20, 40, 22, 36, 23), bloc(4, -24, 44, 26, 52, 24), bloc(34, -16, 34, 20, 28, 25), bloc(-6, -7, 24, 12, 15, 27)], 10, **k),
 # 2. les couches : des dalles empilées
 '2A': lambda **k: rocher([bloc(0, -16, 80, 28, 14, 31, .05, .9), bloc(-6, -17, 68, 25, 13, 32, .05, .9, 13), bloc(4, -18, 58, 23, 15, 33, .05, .9, 25), bloc(-8, -19, 40, 20, 12, 34, .1, .88, 39)], 11, **k),
 '2B': lambda **k: rocher([bloc(0, -16, 90, 26, 11, 41, .05, .9), bloc(8, -17, 70, 23, 10, 42, .05, .9, 10), bloc(16, -18, 48, 20, 11, 43, .05, .9, 19)], 13, **k),
 '2C': lambda **k: rocher([bloc(0, -15, 46, 26, 18, 51, .02, .88), bloc(6, -15, 40, 24, 16, 52, .02, .9, 17), bloc(-2, -16, 44, 24, 14, 53, .02, .9, 32), bloc(4, -16, 34, 22, 16, 54, .08, .86, 45), bloc(-1, -17, 26, 18, 12, 55, .1, .86, 60)], 15, **k),
 '2D': lambda **k: rocher([bloc(-6, -18, 92, 24, 16, 56, .04, .92, pente=(-.12, 0)), bloc(-2, -18, 92, 24, 17, 57, .04, .92, 15, pente=(-.12, 0)), bloc(-12, -20, 78, 22, 17, 58, .04, .92, 31, pente=(-.12, 0)), bloc(-18, -20, 60, 20, 15, 59, .06, .9, 47, pente=(-.12, 0))], 16, **k),
 '2E': lambda **k: rocher([bloc(-20, -14, 48, 22, 12, 111, .05, .9), bloc(24, -18, 40, 22, 24, 112, .05, .9), bloc(-12, -18, 58, 20, 12, 113, .05, .9, 11), bloc(20, -19, 34, 20, 12, 114, .05, .9, 23)], 18, **k),
 # 3. les ronds, usés
 '3A': lambda **k: rocher([boule(0, -17, 38, 17, 24, 61)], 17, eclats=.6, **k),
 '3B': lambda **k: rocher([boule(-14, -18, 30, 16, 28, 63), boule(24, -11, 20, 10, 15, 64), boule(4, -6, 10, 5, 7, 65, 18)], 19, eclats=.6, **k),
 '3C': lambda **k: rocher([boule(-4, -17, 34, 16, 20, 66), boule(8, -18, 25, 14, 15, 67, z=32)], 21, eclats=.6, **k),
 '3D': lambda **k: rocher([boule(-24, -16, 22, 13, 17, 121), boule(16, -20, 34, 16, 34, 122), boule(-6, -9, 13, 8, 9, 123, 20)], 22, eclats=.6, **k),
 '3E': lambda **k: rocher([boule(-20, -8, 10, 6, 7, 124, 18), boule(0, -11, 15, 9, 12, 125, 22), boule(20, -7, 8, 5, 6, 126, 16), boule(12, -3, 5, 3, 4, 127, 14)], 20, eclats=.6, **k),
 # 4. les aiguilles
 '4A': lambda **k: rocher([bloc(-4, -27, 40, 22, 80, 71, .2, .8, haut=6), bloc(20, -22, 28, 16, 46, 72, .25), bloc(-26, -18, 22, 12, 26, 73, .25)], 23, **k),
 '4B': lambda **k: rocher([bloc(-20, -20, 32, 18, 60, 74, .22, tourne=10), bloc(8, -21, 36, 20, 78, 75, .22, tourne=-8), bloc(32, -16, 26, 14, 44, 76, .25)], 25, **k),
 '4C': lambda **k: rocher([bloc(0, -15, 34, 20, 64, 131, .06, .86, pente=(.3, .1))], 26, **{'fissures': [(F_(0, 3, 26), [], 1)], **k}),
 '4D': lambda **k: rocher([bloc(-30, -16, 22, 14, 34, 132, .12), bloc(-14, -19, 22, 16, 56, 133, .08), bloc(4, -21, 24, 18, 74, 134, .08), bloc(22, -19, 22, 16, 50, 135, .1), bloc(37, -15, 18, 12, 28, 136, .14)], 28, **k),
 '4E': lambda **k: rocher([bloc(-24, -19, 26, 20, 62, 137, .1, tourne=6), bloc(24, -19, 28, 20, 58, 138, .1), bloc(2, -20, 74, 18, 15, 139, .06, .9, 56)], 24, **k),
}
# ─── les excroissances : un morceau d'une autre roche, qui dépasse du côté d'un rocher ; on le frappe de profil, comme un chêne ───
# de la pierre, pas un minerai (l'utilisateur) : ni couleur vive ni motif serré ; ce qui le convainc le plus est l'éclaircissement, la pierre fraîche sous la croûte
CLAIR = gam('5a5450 8c8578 b6ae9e d6cebc f2ecdc'); FROID = gam('40475a 6a7284 969eaa c0c6cc e6eaec'); MI = gam('34384a 5a6074 868d9c b2b8c0 dde0e0')
def _facettes(t, p, g, w, h, seuil=.62):
    """de grandes cassures aux bords droits, comme sur le premier essai"""
    c = cellules(g, w, h, 13)+cellules(g+1, w, h, 7)*.5; return np.clip(np.where(c > seuil, t+1, np.where(c < -seuil, t-1, t)), 0, 3)
def ligne(f): return (f > 0) != (np.roll(f, -1, 1) > 0)
def _fentes(p, g, w, h):
    """trois fissures qui se rejoignent : elles dessinent les morceaux"""
    x, z = p[..., 0], p[..., 2]; b = bruit(g+3, w, h, 6)*3+bruit(g+4, w, h, 3)*.8; haut = z > 14; return (x < 13) & ((haut & ligne(x-1-(z-14)*.2+b)) | (~haut & (x > 1) & (ligne((z-14)+(x-1)*.45+b) | ((z-14+(x-1)*.45+b > 0) != (np.roll(z-14+(x-1)*.45+b, -1, 0) > 0)))) | (~haut & (x <= 1) & ((z-14-(x-1)*.7+b > 0) != (np.roll(z-14-(x-1)*.7+b, -1, 0) > 0))))
def fraiche(tons, tex, ou=None):
    """la roche ordinaire, puis la pierre fraîche là où `ou` le dit (par défaut : partout sauf contre le rocher et un reste de croûte en haut)"""
    def f(p, t, g, b):
        h, w = t.shape; q = p.copy(); q[..., 0] *= b['s']; t = np.clip(t, 0, 3); n = cellules(g+5, w, h, 8, .8)*4+bruit(g+6, w, h, 4)*2
        if b.get('partout') and tex is _debut: tex_ = _facettes
        else: tex_ = tex
        m = np.ones((h, w), bool) if b.get('partout') else (ou or (lambda q, n: q[..., 0]+9+n > 0))(q, n); r_ = tex_(t, q, g, w, h); return np.where(m, r_+5, np.where(np.roll(m, -1, 0), 0, t))     # la tranche de la croûte, sombre
    return ROC+tons, f
def _debut(t, p, g, w, h): return np.where(_fentes(p, g, w, h), -5, _facettes(t, p, g, w, h))
def _degrade(t, p, g, w, h):
    """trois paliers, du gris au presque blanc, vers le bout qu'on frappe"""
    n = cellules(g+7, w, h, 9, .8)*7; k = np.where(p[..., 0]+n > 4, 1, 0); return _facettes(t, p, g, w, h, .9)+np.where(k, 5, 0)
def _pic(t, p, g, w, h):
    """des traces de pic : des coups en biais, en rangs, comme sur les vrais fronts de taille"""
    u = p[..., 0]*.8+p[..., 2]; v = p[..., 2]-p[..., 0]*.8; rang = np.floor(v/8); f = (u+rang*2.5) % 5; plein = (v % 8) < 6; return np.clip(np.where(plein & (f < 1.1), t-1, np.where(plein & (f < 2.2), t+1, t)), 0, 4)
def _veines(t, p, g, w, h):
    """la même roche grise, traversée de veines blanches"""
    x, z = p[..., 0], p[..., 2]; b = bruit(g+3, w, h, 9)*5+bruit(g+4, w, h, 4)*1.2; v = (abs(z-13-x*.55+b) < 1.7) | ((abs(z-24+x*.7+b*.8) < .9)) | ((abs(x-6+(z-10)*.35+b*.7) < .8) & (z < 16)); return np.where(v, np.where(t > 1, 4, 3), t-5)
def _blocs(t, p, g, w, h):
    """la même roche, en gros morceaux descellés : des fentes larges, un liseré clair"""
    c = cellules(g+2, w, h, 12, .9); d = (c != np.roll(c, -1, 0)) | (c != np.roll(c, -1, 1)); l = np.roll(d, 1, 0) & ~d; return np.where(d, -5, np.where(l, 3, np.clip(t+(c > .4), 1, 3)))
def _silex(t, p, g, w, h):
    """de grands éclats lisses, presque blancs au cœur, une croûte grise autour"""
    c = cellules(g+2, w, h, 9, 1.2); d = (c != np.roll(c, 1, 0)) | (c != np.roll(c, 1, 1)); return np.where(d, 3, np.where(c > .3, 2, np.where(c > -.4, 1, 0)))
ecorce_ = lambda q, n: (q[..., 0]+8+n*.6 > 0) & (q[..., 2]-q[..., 1]*.35 < 19+n*.5)
def cote(plans, s, x, y): p = np.array(plans, float); p[:, 0] *= s; p[:, 3] += p[:, 0]*x+p[:, 1]*y; return p
def morceau(p, roche, x, y, s, z=0): return dict(p=p, z=z, roche=roche, ici=(x, y, 0), s=s)
def bosse(x, y, s, e, roche, g=0):
    """le morceau : une grosse bosse et une petite à son pied ; cassé, il ne reste que l'affleurement et un talon"""
    if e: return [morceau(cote(bloc(-3, 0, 13, 13, 8, g+2, .3, .8)['p'], s, x, y), roche, x, y, s)]
    return [morceau(cote(bloc(1, 0, 30, 18, 29, g, .1, .8, irr=.8)['p'], s, x, y), roche, x, y, s), morceau(cote(bloc(15, 6, 14, 10, 11, g+1, .2, .8)['p'], s, x, y), roche, x, y, s)]
ROCHES = {'A': ("L'éclaircissement du début", fraiche(CLAIR, _debut)), 'B': ('Le même, en gris clair', fraiche(FROID, _debut)), 'C': ('Dessous clair, croûte dessus', fraiche(CLAIR, _facettes, ecorce_)), 'D': ('De plus en plus clair', fraiche(MI+CLAIR, _degrade)),
          'E': ('Les traces de pic', fraiche(CLAIR, _pic)), 'F': ('Les veines blanches', fraiche(CLAIR, _veines)), 'G': ('Les gros morceaux fendus', fraiche(MI, _blocs)), 'H': ('Les éclats de silex', fraiche(FROID, _silex, ecorce_))}
def bord(b, s, y, z): return min((d-ny*y-nz*z)/(nx*s) for nx, ny, nz, d in b['p'] if nx*s > .3)*s
def miner(b, code, s, e=0, g=0, y=None):
    """le rocher b avec, sur son côté s (1 : droite, -1 : gauche), un morceau à casser. Rend les blocs et l'endroit du morceau"""
    y = max(v for v in range(-200, 60) if all(ny*v <= d-nx*bord(b, s, v, 8)*.96-nz*8+.5 for nx, ny, nz, d in b['p']))-9 if y is None else y; ro = ROCHES[code][1]; x0 = bord(b, s, y, 10); x = x0+s*6
    return [dict(b, affleure=[*b.get('affleure', ()), (x0+s*2, 12, 21, 18, ro, (x, y, 0), s)])]+bosse(x, y, s, e, ro, g), (x, y)

# ─── les planches ───
FAMILLES = {1: 'Les gros blocs cassés', 2: 'Les couches', 3: 'Les ronds, usés', 4: 'Les hauts'}
def ombre(im, x, y, l, h=16):
    """un aplat au sol, qui dépasse à droite et devant"""
    o = Image.new('RGBA', im.size); q = h//2; ImageDraw.Draw(o).polygon([(x-l//2+q, y-h), (x+l//2, y-h), (x+l//2+q, y-q), (x+l//2, y), (x-l//2+2, y), (x-l//2-4, y-q)], fill=(0, 0, 0, 105)); im.alpha_composite(o)
def poser(im, r, x, y):
    """un rocher et son ombre, le pied en (x, y)"""
    b = r.getbbox()[3]; h, w = r.size[::-1]; m = np.array(r)[b-22:b, :, 3].any(0).nonzero()[0]; ombre(im, x+(int(m[0])+int(m[-1]))//2-CX, y+b-SOL-1, int(m[-1]-m[0])); X, Y = x-CX, y-SOL; im.alpha_composite(r, (max(0, X), max(0, Y)), (max(0, -X), max(0, -Y), min(w, im.width-X), min(h, im.height-Y)))
def quelqu_un(im, nom, sens, x, y, me='carrier', ou='montagnes', objet='pioche', sac=0):
    import bucheron as B
    im.alpha_composite(A.ombre(), (x-9, y-2)); im.alpha_composite(B.pose(nom, sens, me, ou, objet, sac=sac, plante=0), (max(0, x-B.X0), max(0, y-B.SOL)), (max(0, B.X0-x), max(0, B.SOL-y)))
def marcheur(im, x, y):
    """un carrier qui repart, son sac sur le dos"""
    import outils
    a = outils.tient('carrier', 'montagnes', 'pioche', 'S', sac=1); im.alpha_composite(A.ombre(), (x-9, y-2)); im.alpha_composite(a, (x-42, y-54))
def planches():
    K = 3; l, h = 128, 142; im = A.herbe(l*5+36, h*4, A.SOLS['mont'].split()); T = []
    for k, c in enumerate(ROCHERS):
        i, j = k % 5, k//5; poser(im, ROCHERS[c](), i*l+66, j*h+119); T.append((i*l+66, j*h+130, c, 19))
        if not i: T.append((l*5//2, j*h+3, f'{j+1}. {FAMILLES[j+1]}', 26)); quelqu_un(im, 'prêt', -1, l*5+18, j*h+122)
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(D, 'rochers.png'))
def place_mineur(x, y, s): return round(x+s*37), round(y+10)
def morceaux():
    """ce qu'on mine : la même bosse, huit façons de dire « ça se casse » ; prête, puis cassée"""
    K = 3; l, h = 212, 122; im = A.herbe(l*4, h*2, A.SOLS['mont'].split()); T = []
    for k, (c, (nom, ro)) in enumerate(ROCHES.items()):
        i, j = k % 4*l, k//4*h; T.append((i+l//2, j+4, f'{c}. {nom}', 22))
        for e in (0, 1):
            b, (a, q) = miner(bloc(-12, -20, 50, 26, 40, 303, .1, .88, irr=.6), c, 1, e, 5); x, y = i+e*104+43, j+100; poser(im, rocher(b, 33), x, y)
            if not e: quelqu_un(im, 'touche', -1, *place_mineur(x+a+2, y+q, 1))
            else: d = bloc(0, -6, 19, 10, 13, 171+k, .05, .92, irr=.6); poser(im, rocher([dict(d, roche=ro, ici=(0, -6, 0), s=1, partout=1)], 9+k), round(x+a+22), y+q+16)
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(D, 'rochers-morceaux.png'))
def carriere(code, nom=None, zone=None):
    """la grande carrière : un mur au fond, deux bords, des couloirs entre des murs de rochers, des rochers au milieu ; on mine partout, toujours sur un côté"""
    K = 2; w, h = 840, 640; r = random.Random(4); im = A.herbe(w, h, A.SOLS['mont'].split(), 8); L = []     # un rocher : x, y du pied, large, profond, haut, graine, côtés à miner
    for k in range(13): L.append((36+k*64, 128+(k % 3)*9-(k % 2)*6, 74, 34, r.randint(76, 108), 400+k, ()))
    for k in range(9): L += [(44+(k % 2)*8-(k > 6)*10, 172+k*50, 84+r.randint(-6, 14), 40, 66-k*3+r.randint(-14, 14), 420+k, (1,) if k % 2 == 0 and k < 8 else ()), (796-(k % 2)*8+(k > 6)*10, 172+k*50, 84+r.randint(-6, 14), 40, 66-k*3+r.randint(-14, 14), 430+k, (-1,) if k % 2 == 1 or k == 0 else ())]
    for m, (x, y, n, c) in enumerate(((222, 206, 5, ((1,), (-1,), (), (1,), (-1,))), (418, 262, 5, ((-1,), (1,), (), (-1,), (1,))), (614, 200, 5, ((-1,), (1,), (), (1,), (-1,))))):
        for k in range(n): L.append((x+r.randint(-8, 8), y+k*42, 62+r.randint(-8, 10), 38, 48+r.randint(-14, 14), 440+m*10+k, c[k]))
    L += [(330, 250, 46, 24, 32, 471, (-1,)), (520, 214, 48, 24, 36, 472, (-1,)), (176, 508, 58, 28, 44, 473, (1,)), (318, 528, 66, 30, 50, 474, (-1, 1)), (520, 556, 60, 28, 46, 475, (1,)), (664, 498, 58, 28, 44, 476, (-1, 1)), (418, 188, 40, 22, 26, 477, ())]
    casses = {(446, -1), (451, -1), (472, -1), (424, 1), (476, 1)}; au_travail = {(420, 1), (450, -1), (464, -1), (461, 1), (474, 1), (475, 1), (433, -1), (473, 1), (454, 1), (437, -1)}; F = []; gens = []; sites = 0; metiers = [('carrier', 'montagnes'), ('carrier', 'montagnes'), ('journalier', 'plaines'), ('carrier', 'montagnes'), ('journalier', 'port')]
    for x, y, l, p, q, g, cotes in L:
        if zone and not (zone[0]-90 < x < zone[2]+90 and zone[1]-20 < y < zone[3]+110): continue
        b = [bloc(0, -p*.62, l, p, q, g, .09, .87, irr=.75)]
        for s in cotes:
            e = (g, s) in casses; n, (a, v) = miner(b[0], code, s, e, g+s); b = [n[0]]+b[1:]+n[1:]; sites += 1
            if (g, s) in au_travail: X, Y = place_mineur(x+a, y+v, s); gens.append((Y, X, -s, ('touche', 'haut', 'touche', 'prêt', 'élan')[len(gens) % 5], metiers[len(gens) % 5]))
        W_, H_ = l+110, q+p+50; F.append((y, x, rocher(b, g, taille=(W_, H_, W_//2, H_-18)), W_//2, H_-18))
    # le sol : la poussière, et une seule ombre pour tout le monde
    Xs, Ys = np.meshgrid(np.arange(w), np.arange(h)); b1 = bruit(51, w, h, 24)*16+bruit(52, w, h, 7)*7; e = np.maximum(abs(Xs-420)-372, np.maximum(100-Ys, Ys-566))+b1; e = np.minimum(e, np.maximum(abs(Xs-420)-52, 560-Ys)+b1*.7); C = cellules(53, w, h, 16, .5)+cellules(54, w, h, 7, .5)*.5; S = gam('6e6a5c 7e7a6a 928e7c a8a490')
    px = np.array(im); sol = np.select([e > 0, e > -3, C > .85, C < -1.05], [-1, 0, 2, 0], 1); m = sol >= 0; px[m] = np.array(S)[sol[m]]; im = Image.fromarray(px).copy(); q = im.load()
    for _ in range(900):
        x, y = r.randrange(4, w-4), r.randrange(100, h-4)
        if e[y, x] < -6: c = r.choice((S[3], ROC[3], S[2], ROCHES[code][1][0][8])); q[x, y] = q[x+1, y] = c; q[x, y+1] = q[x+1, y+1] = S[0]
    o = np.zeros((h+80, w+260), bool)
    for y, x, a, cx, by in F:
        z = np.array(a)[..., 3] > 0; z = z[-52:]; H0 = y-by+a.height-52
        for d in range(0, 9): o[H0+d+2:H0+d+2+z.shape[0], x-cx+130+d//2:x-cx+130+d//2+z.shape[1]] |= z & (np.arange(z.shape[0])[:, None] > 20)
    voile = np.zeros((h, w, 4), np.uint8); voile[..., 3] = o[:h, 130:130+w]*95; im.alpha_composite(Image.fromarray(voile)); D_ = []
    def colle(a, x, y): im.alpha_composite(a, (max(0, x), max(0, y)), (max(0, -x), max(0, -y), min(a.width, w-x), min(a.height, h-y)))
    for y, x, a, cx, by in F: D_.append((y, lambda a=a, x=x-cx, y=y-by: colle(a, x, y)))
    for y, x, s, n, (me, ou) in gens: D_.append((y, lambda x=x, y=y, s=s, n=n, me=me, ou=ou: quelqu_un(im, n, s, x, y, me, ou)))
    ro = ROCHES[code][1]
    for i, (x, y) in enumerate(((392, 586), (412, 588), (402, 579), (134, 560), (152, 563), (556, 330), (300, 372), (700, 556))): d = dict(bloc(0, -6, 18, 10, 12, 180+i, .05, .93, irr=.5), roche=ro, ici=(0, -6, 0), s=1, partout=1); D_.append((y, lambda d=d, x=x, y=y, i=i: poser(im, rocher([d], 90+i), x, y)))
    D_.append((604, lambda: marcheur(im, 452, 604))); D_.append((440, lambda: marcheur(im, 322, 440)))
    for _, d in sorted(D_, key=lambda t: t[0]): d()
    if zone: return im.crop(zone)
    im.resize((w*K, h*K), 0).convert('RGB').save(os.path.join(D, nom)); print(nom, sites, 'endroits où piocher')
def situation():
    """les mêmes, vues de loin, comme en jeu"""
    K = 2; z = (262, 402, 518, 600); l, h = z[2]-z[0]+2, z[3]-z[1]+2; im = Image.new('RGBA', (l*4-2, h*2-2), N); T = []
    for k, c in enumerate(ROCHES): im.paste(carriere(c, zone=z), (k % 4*l, k//4*h)); T.append((k % 4*l+14, k//4*h+4, c, 30))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(D, 'rochers-en-jeu.png'))
if __name__ == '__main__': planches(); morceaux(); situation(); carriere('C', 'carriere.png')
