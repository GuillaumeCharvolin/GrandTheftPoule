"""Les rochers de l'île et de la carrière, à la taille du PNJ de base (28 px). La lumière vient d'en haut à droite.
Un rocher = quelques blocs taillés par des plans, en volume (x à droite, y vers nous, z en haut ; à l'écran, y - z). Chaque face a un seul ton, décidé par
la lumière ; on n'ajoute que des arêtes, des fissures et des éclats. On mine une bosse, sur un côté : un assemblage de vraies pierres. Ce qui bouge est redessiné en volume, jamais une image retouchée.
`python3 scripts/dessin/rochers.py` → art/patrons/rochers.png (les formes), carriere.png (l'ensemble). La bosse qu'on casse : `carrier.py`"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
import numpy as np
from PIL import Image, ImageDraw
import arbres as A
from arbres import N, gam, D
W, H, CX, SOL = 144, 136, 72, 112
ROC = gam('20222e 3c4254 626a7c 8e96a2 c4c8c6'); MOUSSE = gam('14280e 28481a 44702a 6c9836 9cc04c'); NEIGE = gam('5c7ca8 94b8d4 d4e8f8 f4fcff ffffff')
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

def tombe(m, I):
    """la mousse part toujours du haut d'un bloc et descend ; une tache au milieu d'une face n'existe pas"""
    dessus = np.pad(I, ((1, 0), (0, 0)), constant_values=-1)[:-1]; o = m & (dessus != I)
    for _ in range(26): q = np.pad(o, 1); o = m & (o | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:])
    return o
def nappe(m, n=3):
    """une nappe d'un seul tenant : le bord lissé, sans miettes ni trous"""
    for _ in range(n): q = np.pad(m, 2).astype(int); m = sum(np.roll(q, (a, b), (0, 1)) for a in range(-2, 3) for b in range(-2, 3))[2:-2, 2:-2] >= 13
    return m
def fend(T, id_, M, r, n):
    """de vraies fissures : elles partent du haut d'une face, descendent en se brisant, et s'arrêtent avant le pied ; un trait sombre, son arête claire à gauche"""
    h, w = M.shape; haut = M & ~np.pad(M & (np.roll(id_, 1, 0) == id_), 0); ys, xs = np.nonzero(haut)
    if not len(ys): return
    faits = []
    for _ in range(min(9, 1+n//2600)):
        for essai in range(12):
            k = r.randrange(len(ys)); x, y = int(xs[k]), int(ys[k]); f = id_[y, x]; col = id_[y:, x] == f; prof_ = int(col.argmin()) if not col.all() else len(col)
            if prof_ > 22 and all(abs(x-a) > 16 for a in faits): break
        else: continue
        faits.append(x); reste = r.randint(prof_//3, max(prof_//3+1, int(prof_*.7))); sens = r.choice((-1, 1))
        while reste > 0:
            l = min(reste, r.randint(4, 9))
            for _ in range(l):
                if not (0 <= x < w and 0 <= y < h and M[y, x] and id_[y, x] == f): reste = 0; break
                T[y, x] = max(0, T[y, x]-2)
                if x and M[y, x-1] and id_[y, x-1] == f: T[y, x-1] = min(3, T[y, x-1]+1)
                y += 1
            reste -= l; p = r.randint(1, 3)
            for _ in range(p):
                x += sens
                if reste > 0 and 0 <= x < w and 0 <= y < h and M[y, x] and id_[y, x] == f: T[y, x] = max(0, T[y, x]-2)
            sens = -sens if r.random() < .6 else sens
def rocher(blocs, g=0, fissures=(), mousse=0, neige=0, tons=ROC, taille=(W, H, CX, SOL), usure=1, eclats=1, calme=False):
    """l'image d'un tas de blocs. fissures : (plan, [plans qui la bornent], force) ; calme : les grands rochers du paysage, une face = un aplat, quelques vraies fissures, la mousse et la neige en nappes (pas de mouchetures)"""
    w, h, cx, sol = taille; X, Y = np.meshgrid(np.arange(w), np.arange(h)); sx, sy = X-cx+0., Y-sol+0.; Z = np.full((h, w), -1e9); I = np.full((h, w), -1); F = np.full((h, w), -1); NO = np.zeros((h, w, 3)); M = np.zeros((h, w), int)
    grain = bruit(g+1, w, h, 8)*1.1*usure+bruit(g+2, w, h, 4)*.5*usure
    for k, b in enumerate(blocs):
        lo, hi, _, f, ok = coupe(b['p'], sx, sy, b['z'], grain); n = b['p'][f][..., :3]
        q = ok & (hi > Z); Z[q] = hi[q]; I[q] = k; F[q] = f[q]; NO[q] = n[q]
    if not usure: I[(I >= 0) & (sum(np.roll(I >= 0, k, (0, 1)) for k in ((0, 1), (0, -1), (1, 0), (-1, 0))) < 2)] = -1      # pas de pixel tout seul au bord
    plein = I >= 0; P = np.stack((sx, sy+Z, Z), -1)
    dec = lambda a, dx, dy, v: np.roll(a, (-dy, -dx), (0, 1)) if v is None else np.pad(a, 1, constant_values=v)[1+dy:1+dy+h, 1+dx:1+dx+w]
    base = NO @ LUM; T0 = np.digitize(base, SEUILS); C = cellules(g+3, w, h, 13)+cellules(g+4, w, h, 7)*.5; T = T0 if calme else np.where(C > 1, T0+1, np.where(C < -1, T0-1, T0)); T = np.clip(T, 0, 3)
    # la mousse et la neige : sur ce qui regarde le ciel
    ciel = NO[..., 2]+bruit(g+5, w, h, 7)*.5+bruit(g+6, w, h, 2)*.2
    if calme: ciel = NO[..., 2]+bruit(g+5, w, h, 19)*.34
    n_ = int(plein.sum()); dt = None
    if calme and n_ > 420:      # la même pierre que les parois : des blocs, un plan au jour, un plan à l'ombre ; plus le rocher est gros, plus ils sont grands
        import pave as PV
        pas = 14 if n_ < 1500 else 24 if n_ < 5000 else 38; dt, ej, ef, _, strie, _ = PV.taille_roche(h, w, g*517 % 9001, g*311 % 9001, plein, pas, 1.05, 31, .72, pas*3); dt = np.where(plein, np.round(dt+(base-np.array((-.3, .21, .57, .9))[T0])*1.1), 0); T = np.clip(T0+dt-strie, 0, 3).astype(int); T = np.where(T0 == 0, np.minimum(T, 1), T); T = np.where((ej < .7) & (T > 0) & ((np.roll(ej, 7, 1) > pas*.16) | (n_ < 1500)), np.maximum(0, np.minimum(T, T0)-1), T); T = np.where(ef < 1, 0, T) if n_ > 1500 else T
    if mousse: M[(lambda m: tombe(nappe(m), I) if calme else m)(plein & (M == 0) & (ciel > (1.16 if calme else 1.35)-mousse))] = 1
    if neige: M[(lambda m: tombe(nappe(m, 5), I) if calme else m)(plein & (ciel > (.98 if calme else 1.25)-neige))] = 2
    # les arêtes : la face la plus claire prend un filet encore plus clair, interrompu
    trou = bruit(g+7, w, h, 4); arete = np.zeros((h, w), bool); id_ = I*1000+F
    for dx, dy in ((0, 1), (-1, 0)):
        v, l2 = dec(id_, dx, dy, -1), dec(NO @ LUM, dx, dy, 9.); arete |= plein & (dec(I, dx, dy, -1) == I) & (v != id_) & (NO @ LUM > l2+.12)
    T = np.where(groupes(arete & (trou > -.35)), np.minimum(T+1, 4), T); r = random.Random(g)
    # les éclats : une petite marche, un trait clair et son ombre
    ys, xs = np.nonzero(plein); repos = bruit(g+8, w, h, 15)-.12
    if calme:
        ng = M == 2; bas1, bas3 = [~(np.pad(ng, ((0, k), (0, 0)))[k:]) for k in (1, 4)]; hautn = ~np.pad(ng, ((2, 0), (0, 0)))[:-2]; cn = cellules(g+31, w, h, 15, .5); T = np.where(plein & ng, np.where(bas1, 0, np.where(bas3, 1, np.where(NO @ LUM > .62, np.where(cn > .35, 4, 3), np.where(NO @ LUM > .3, 2, 1)))), T); T = np.where(plein & ng & hautn & ~bas3 & (NO @ LUM > .45), 4, T); fend(T, id_, plein & (M == 0), r, len(xs)) if dt is None else None; b_ = plein & (M > 0) & (dec(M, 0, 1, 0) == 0) & (dec(I, 0, 1, -1) >= 0); T[b_] = np.maximum(0, np.minimum(T, 2)-1)[b_]
        o_ = plein & (M == 0) & (dec(M, 0, -1, 0) > 0); T[o_] = 0
        if (M == 1).any():      # la mousse : des coussins, pas un aplat
            import pave as PV
            v_ = M == 1; M[v_] = 0
            for n_b in np.unique(I[v_]):      # bloc par bloc : la mousse d'une pierre ne passe jamais sur sa voisine
                ou_ = I == n_b; q_, t_, b2 = PV.coussins(h, w, g*517 % 9001, g*311 % 9001, ou_, lambda x, y, k: v_[y, x] and ou_[y, x], 6.5); b2 &= ou_; M[q_ | b2] = 1; T[q_] = t_[q_]; T[b2] = 0
    for _ in range(0 if calme else int(len(xs)/110*eclats)):
        k = r.randrange(len(xs)); x, y = xs[k], ys[k]
        if repos[y, x] < 0: continue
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
# ─── les excroissances : cinq vraies pierres soudées par des veines blanches, sur le côté d'un rocher ; on les frappe de profil, comme un chêne ───
# Quatre tomberont, le TALON reste contre le rocher : ce qui tombe est exactement ce qu'on voyait. Tout se compte depuis le pied de la bosse : vers celui qui frappe, vers nous, vers le haut.
VEINE = gam('5a5450 8c8578 b6ae9e d6cebc f2ecdc'); ROCHE = ROC+VEINE+[N]; BOSSE = (124, 124, 62, 68); TALON, BAS, HAUT, COEUR, CIME = range(5)      # les couleurs ; l'image d'une bosse, son pied
MILIEUX = ((-10, -1, 3), (7, 1, 5.5), (10, -.5, 18), (-4, 1, 12), (-5, -1, 22.5)); FORMES = (41, 0), (48, 4), (63, 4), (57, 4)      # le milieu de chaque pierre ; chaque forme de bosse : sa coque, et de combien les milieux bougent
def groupes(m):
    """sans les pixels tout seuls"""
    q = np.pad(m, 1); return m & (sum(np.roll(q, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)[1:-1, 1:-1] > 0)
def cote(plans, s, x=0, y=0): p = np.array(plans, float); p[:, 0] *= s; p[:, 3] += p[:, 0]*x+p[:, 1]*y; return p
def forme(g): return g % len(FORMES)
def polyedre(p):
    """les faces d'un volume : pour chaque plan, ses sommets, dans l'ordre"""
    t = np.array([(a, b, c) for a in range(len(p)) for b in range(a) for c in range(b)]); M = p[t][..., :3]; t = t[abs(np.linalg.det(M)) > 1e-6]; V = np.linalg.solve(p[t][..., :3], p[t][..., 3:])[..., 0]; V = np.unique(np.round(V[(V @ p[:, :3].T <= p[:, 3]+1e-6).all(1)], 4), axis=0); L = []
    for n in p:
        v = V[abs(V @ n[:3]-n[3]) < 1e-3]; c = v.mean(0) if len(v) else 0; u = np.cross(n[:3], (.3, .5, .8)); w = np.cross(n[:3], u); L.append(v[np.argsort(np.arctan2((v-c) @ w, (v-c) @ u))] if len(v) > 2 else v[:0])
    return L
def aire(v): return np.linalg.norm(sum((np.cross(v[k]-v[0], v[k+1]-v[0]) for k in range(1, len(v)-1)), np.zeros(3)))/2 if len(v) > 2 else 0.
@functools.lru_cache(None)
def coque(f):
    p = np.vstack((bloc(1, 0, 32, 10, 25, FORMES[f][0], .1, .84, irr=.7)['p'], (0, 0, -1, 0)))
    while True:      # sans ses toutes petites faces : en tournant, elles feraient des miettes
        A_ = [aire(v) for v in polyedre(p)]; k = int(np.argmin(A_))
        if A_[k] > 30: return p
        p = np.delete(p, k, 0)
@functools.lru_cache(None)
def milieux(f): r = random.Random(FORMES[f][1]); return np.array(MILIEUX, float)+[[r.uniform(-k, k)*(f > 0) for k in (1.6, .6, 1.4)] for _ in MILIEUX]
@functools.lru_cache(None)
def taillee(f, i):
    """les plans de la pierre i : ceux de la coque, et un entre elle et chaque voisine"""
    G = milieux(f); d = np.delete(G, i, 0)-G[i]; l = np.linalg.norm(d, axis=1); return np.vstack((coque(f), np.column_stack((d/l[:, None], (np.delete((G**2).sum(1), i)-(G[i]**2).sum())/2/l))))
@functools.lru_cache(None)
def points(f, i):
    """la pierre en points : pour savoir où elle touche"""
    q = np.stack(np.meshgrid(np.arange(-17, 19), np.arange(-9, 10), np.arange(0, 32), indexing='ij'), -1).reshape(-1, 3).astype(float); p = taillee(f, i); return q[(q @ p[:, :3].T <= p[:, 3]).all(1)]
@functools.lru_cache(None)
def centre(f, i): return points(f, i).mean(0)
def tourne(a, z=0.):
    """basculer vers nous de a degrés, puis tourner à plat de z degrés"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); u, v = math.cos(math.radians(z)), math.sin(math.radians(z)); return np.array(((u, -v, 0), (v, u, 0), (0, 0, 1))) @ np.array(((1, 0, 0), (0, c, s), (0, -s, c)))
@functools.lru_cache(None)
def dessous(f, i, a, z): return -float(((points(f, i)-centre(f, i)) @ tourne(a, z).T)[:, 2].min())
@functools.lru_cache(None)
def gravure(f, i):
    """ce qui est tracé sur la pierre i, une fois pour toutes : à quelle face se rattache chaque face (les minuscules suivent leur voisine), et des traits (d'où, à où, les deux faces qu'il sépare, la sorte : 0 une arête, un peu plus claire ; 1 le bord d'une cassure, un reste de veine blanche)"""
    p = taillee(f, i); m = len(coque(f)); P = polyedre(p); A_ = [aire(v) for v in P]; E = []
    for a in range(len(p)):
        for b in range(a):
            q = [v for v in P[a] if (abs(P[b]-v).max(1) < 1e-3).any()] if len(P[a]) and len(P[b]) else []
            if len(q) == 2: E.append((q[0], q[1], a, b))
    chef = list(range(len(p)))
    for a in np.argsort(A_):
        if A_[a] < 34: v = [((k < m) == (a < m), np.linalg.norm(x-y), k) for x, y, b, c in E if a in (b, c) for k in (c if b == a else b,) if A_[k] > A_[a]]; chef[a] = max(v)[2] if v and max(v)[0] else a
    for _ in range(4): chef = [chef[k] for k in chef]
    return tuple(chef), sorted([(x, y, chef[a], chef[b], int((chef[a] < m) != (chef[b] < m))) for x, y, a, b in E if chef[a] != chef[b] and ((chef[a] < m) != (chef[b] < m) or np.linalg.norm(x-y) > 4.5)], key=lambda e: e[4])
JOINTS = sorted(((a, c) for a in range(5) for c in range(a+1, 5)), key=lambda k: np.linalg.norm((np.array(MILIEUX[k[0]])+MILIEUX[k[1]])/2-(16, 0, 11)))      # du plus près de l'entaille au plus loin
@functools.lru_cache(4096)
def tas(f, s, L, taille=BOSSE, soude=False, ouverts=(), qui=False):
    """des pierres, chacune (laquelle, basculée de, tournée de, où est son milieu), dessinées ensemble : celle de devant cache les autres. Une face = un aplat, une veine = un trait d'un pixel accroché à la pierre : rien ne se calcule
    pixel par pixel, sinon ça grouille quand elle roule. soude : elles tiennent encore ensemble, sauf aux joints `ouverts`. qui : rend seulement à quelle pierre est chaque pixel"""
    w, h, cx, sol = taille; X, Y = np.meshgrid(np.arange(w), np.arange(h)); sx, sy = X-cx+0., Y-sol+0.; Z = np.full((h, w), -1e9); I = np.full((h, w), -1); T = np.zeros((h, w), int); TOUT = []
    for k, (i, a, z, vers) in enumerate(L):
        R_ = tourne(a, z)*np.array((s, 1, 1))[:, None]; o = centre(f, i); v = np.array(vers)*(s, 1, 1); p = taillee(f, i); n = p[:, :3] @ R_.T; chef, traits = gravure(f, i)
        _, hi, _, fh, ok = coupe(np.column_stack((n, p[:, 3]-p[:, :3] @ o+n @ v)), sx, sy, -60)
        for _ in range(2): ok &= sum(np.roll(ok, (b, c), (0, 1)) for b in (-1, 0, 1) for c in (-1, 0, 1) if b or c) > 3      # pas de pixel qui dépasse tout seul
        ton = np.array([max(int(q >= len(coque(f))), np.digitize(n[q] @ LUM, SEUILS)) for q in chef]); m = ok & (hi > Z); Z[m] = hi[m]; I[m] = k; T[m] = ton[fh[m]]; TOUT.append((ok, n, ton, a == 0 and tuple(vers) == tuple(o), [((R_ @ (a_-o)+v), (R_ @ (b_-o)+v), fa, fb, c) for a_, b_, fa, fb, c in traits]))
    if qui: return np.array([i for i, *_ in L]+[-1])[I]
    dec = lambda a, dx, dy, v: np.pad(a, 1, constant_values=v)[1+dy:1+dy+h, 1+dx:1+dx+w]; B_ = T.copy()
    for k, (ok, n, ton, tient, traits) in enumerate(TOUT):
        devant = n[:, 1]+n[:, 2] > .02
        for a, b, fa, fb, c in traits:
            bord_ = devant[fa] != devant[fb]
            if not (devant[fa] or devant[fb]) or bord_ and (not c or not tient): continue      # sur son bord, une pierre qui roule n'a que son trait noir
            p, q = np.array((a[0]+cx, a[1]-a[2]+sol)), np.array((b[0]+cx, b[1]-b[2]+sol)); u = int(abs(q-p)[1] > abs(q-p)[0]); p, q = (p, q) if p[u] <= q[u] else (q, p); d0, d1 = math.ceil(p[u]-.5), math.floor(q[u]+.5)
            if d1-d0 < 3 and not tient: continue
            for g in range(d0, d1+1):      # un pixel par pas : un trait net, jamais des miettes
                e = p[1-u]+(q[1-u]-p[1-u])*min(1, max(0, (g-p[u])/(q[u]-p[u]))); L_ = [round(e)] if not bord_ else sorted(range(round(e)-2, round(e)+3), key=lambda t: abs(t-e)); x = next(((t, g) if u else (g, t) for t in L_ if 0 <= g < (h if u else w) and 0 <= t < (w if u else h) and ok[(g, t) if u else (t, g)]), None)
                if x is None or I[x[1], x[0]] != k: continue
                if bord_:      # un joint : du blanc des deux côtés, plus épais là où les veines se rejoignent ; rien là où la pierre ne touche personne
                    c1 = [(x[0]+m*u, x[1]+m*(1-u)) for m in (1, -1)]; V_ = [I[y_, x_] if 0 <= x_ < w and 0 <= y_ < h else -1 for x_, y_ in c1]
                    if not any(v_ >= 0 and v_ != k for v_ in V_): continue
                    if min(g-d0, d1-g) < 3+(d1-d0)*.22:
                        for (x_, y_), v_ in zip(c1, V_):
                            if v_ == k: B_[y_, x_] = 9
                B_[x[1], x[0]] = 9 if c else min(4, max(ton[fa], ton[fb])+1)
    noir = np.zeros((h, w), bool); fente_ = noir.copy(); N_ = np.array([i for i, *_ in L]+[-1]); sorte = N_[I]; fixe = np.array([q[3] for q in TOUT]+[False]); J_ = [max(q)*9+min(q) for q in ouverts] if soude else [a*9+b for a in range(5) for b in range(a)]
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        zi, ii = dec(Z, dx, dy, -1e9), dec(I, dx, dy, -1); la = (I >= 0) & (ii >= 0) & (ii != I); j = N_[ii]; joint = la & fixe[I] & fixe[ii]; fente_ |= joint & (sorte > j) & np.isin(sorte*9+j, J_); noir |= la & ~joint & (zi > Z)
    pres = sum(dec(fente_, a, b, False).astype(int) for a in (-1, 0, 1) for b in (-1, 0, 1)) > 0; autre = np.zeros((h, w), bool)      # un joint ouvert : un trait noir plein, et le blanc d'un seul côté, plein lui aussi
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): autre |= dec(fente_, a, b, False) & (dec(sorte, a, b, -1) > sorte) & (I >= 0)
    B_ = np.where(pres & (B_ == 9), T, B_); B_[autre & fixe[I]] = 9; noir |= fente_
    im = Image.new('RGBA', (w, h)); px = im.load(); C = ROCHE; S = {(int(x), int(y)) for y, x in zip(*np.nonzero(I >= 0))}
    for x, y in S: px[x, y] = N if noir[y, x] else C[B_[y, x]]
    for q in S:
        for v in A.voisins(q):
            if v not in S and 0 <= v[0] < w and 0 <= v[1] < h: px[v] = N
    return im
def soudee(f, s, ouverts=()): return tas(f, s, tuple(debout(f, i) for i in range(5)), soude=True, ouverts=tuple(ouverts)).copy()
def debout(f, i): return i, 0., 0., tuple(centre(f, i))
@functools.lru_cache(None)
def bosse(f, s, etat=0.):
    """la bosse : de 0 (intacte) à 1 (fendue partout) ; 'talon' : cassée, il ne reste que la pierre du fond ; 'revient' : petite et grise, pas de veines, pas d'entaille, on ne la casse pas encore"""
    if etat == 'talon': return tas(f, s, (debout(f, TALON),))
    if etat == 'revient': p = coque(f).copy(); p[:, 3] *= .62; return rocher([dict(p=cote(p, s, -5*s), z=-60)], 33, taille=BOSSE, usure=0, eclats=.6)
    im = soudee(f, s, JOINTS[:math.ceil(etat*len(JOINTS))])
    px = im.load(); X, Y = fente(f, s); X += BOSSE[2]; Y += BOSSE[3]; l = 5 if etat else 4      # l'entaille : une fente noire au bout de la grande veine, comme sur les chênes
    for i in range(l+2):
        for d in (-1, 0, 1, 2):
            q = X-s*i, Y+d+(i > 2)
            if px[q][3] and (px[q] != N or 0 < i): px[q] = N if i < l and (d == 0 or d == 1 and i < l-2) else VEINE[4 if d < 1 else 3]
    return im
@functools.lru_cache(None)
def fente(f, s):
    """l'endroit où frapper, compté depuis le pied de la bosse : là où la veine entre la pierre du haut et celle du bas atteint le bord"""
    w, h, cx, sol = BOSSE; Q = tas(f, s, tuple(debout(f, i) for i in range(5)), qui=True)[:, ::-s]; L = [(Y, int((Q[Y] >= 0).argmax())) for Y in range(h) if (Q[Y] >= 0).any()]
    Y, X = next((Y, X) for Y, X in L if Q[Y, X] == BAS); return ((w-1-X if s > 0 else X)-cx, Y-sol)
def bord(b, s, y, z): return min((d-ny*y-nz*z)/(nx*s) for nx, ny, nz, d in b['p'] if nx*s > .3)*s
def miner(b, s):
    """où est le pied de la bosse, sur le côté s du rocher b (1 : droite, -1 : gauche)"""
    y = max(v for v in range(-200, 60) if all(ny*v <= d-nx*bord(b, s, v, 8)*.96-nz*8+.5 for nx, ny, nz, d in b['p']))-9; return round(bord(b, s, y, 10)+s*6), y
def place_mineur(x, y, g, s):
    """où il pose le pied pour que sa pioche tombe pile dans l'entaille"""
    import bucheron as B
    X, Y = fente(forme(g), s); return round(x)+X+s*(B.portee('pioche')-3), round(y)+Y+15
def poser_bosse(im, x, y, g, s, etat=0.): im.alpha_composite(bosse(forme(g), s, etat), (round(x)-BOSSE[2], round(y)-BOSSE[3]))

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
@functools.lru_cache(None)
def pierre(i):
    """la pierre qu'on ramasse : une de celles qui tombent d'une bosse, à plat ; le milieu de son pied est en (CX, SOL - 6)"""
    f, k, z = forme(i), (BAS, HAUT, CIME)[i % 3], (-12., 15., 8., -20., 25.)[i % 5]; return tas(f, 1, ((k, 90., z, (0, -6, dessous(f, k, 90., z))),), (W, H, CX, SOL))
def terre(w, h, g, e=None):
    """le sol de la carrière : de la poussière tassée, des cailloux ; e > 0 : là où il n'y en a pas (l'herbe reste)"""
    im = A.herbe(w, h, A.SOLS['mont'].split(), 8); r = random.Random(g); e = np.full((h, w), -9.) if e is None else e; C = cellules(g+53, w, h, 16, .5)+cellules(g+54, w, h, 7, .5)*.5; S = gam('6e6a5c 7e7a6a 928e7c a8a490')
    px = np.array(im); sol = np.select([e > 0, e > -3, C > .85, C < -1.05], [-1, 0, 2, 0], 1); m = sol >= 0; px[m] = np.array(S)[sol[m]]; im = Image.fromarray(px).copy(); q = im.load()
    for _ in range(w*h//600):
        x, y = r.randrange(4, w-4), r.randrange(4, h-4)
        if e[y, x] < -6: c = r.choice((S[3], ROC[3], S[2], VEINE[3])); q[x, y] = q[x+1, y] = c; q[x, y+1] = q[x+1, y+1] = S[0]
    return im
def planches():
    K = 3; l, h = 128, 142; im = A.herbe(l*5+36, h*4, A.SOLS['mont'].split()); T = []
    for k, c in enumerate(ROCHERS):
        i, j = k % 5, k//5; poser(im, ROCHERS[c](), i*l+66, j*h+119); T.append((i*l+66, j*h+130, c, 19))
        if not i: T.append((l*5//2, j*h+3, f'{j+1}. {FAMILLES[j+1]}', 26)); quelqu_un(im, 'prêt', -1, l*5+18, j*h+122)
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(D, 'rochers.png'))
def carriere():
    """la grande carrière : un mur au fond, deux bords, des couloirs entre des murs de rochers, des rochers au milieu ; on mine partout, toujours sur un côté"""
    K = 2; w, h = 840, 640; r = random.Random(4); L = []     # un rocher : x, y du pied, large, profond, haut, graine, côtés à miner
    for k in range(13): L.append((36+k*64, 128+(k % 3)*9-(k % 2)*6, 74, 34, r.randint(76, 108), 400+k, ()))
    for k in range(9): L += [(44+(k % 2)*8-(k > 6)*10, 172+k*50, 84+r.randint(-6, 14), 40, 66-k*3+r.randint(-14, 14), 420+k, (1,) if k % 2 == 0 and k < 8 else ()), (796-(k % 2)*8+(k > 6)*10, 172+k*50, 84+r.randint(-6, 14), 40, 66-k*3+r.randint(-14, 14), 430+k, (-1,) if k % 2 == 1 or k == 0 else ())]
    for m, (x, y, n, c) in enumerate(((222, 206, 5, ((1,), (-1,), (), (1,), (-1,))), (418, 262, 5, ((-1,), (1,), (), (-1,), (1,))), (614, 200, 5, ((-1,), (1,), (), (1,), (-1,))))):
        for k in range(n): L.append((x+r.randint(-8, 8), y+k*42, 62+r.randint(-8, 10), 38, 48+r.randint(-14, 14), 440+m*10+k, c[k]))
    L += [(330, 250, 46, 24, 32, 471, (-1,)), (520, 214, 48, 24, 36, 472, (-1,)), (176, 508, 58, 28, 44, 473, (1,)), (318, 528, 66, 30, 50, 474, (-1, 1)), (520, 556, 60, 28, 46, 475, (1,)), (664, 498, 58, 28, 44, 476, (-1, 1)), (418, 188, 40, 22, 26, 477, ())]
    casses = {(446, -1), (451, -1), (472, -1), (424, 1), (476, 1)}; au_travail = {(420, 1), (450, -1), (464, -1), (461, 1), (474, 1), (475, 1), (433, -1), (473, 1), (454, 1), (437, -1)}; F = []; gens = []; sites = 0; metiers = [('carrier', 'montagnes'), ('carrier', 'montagnes'), ('journalier', 'plaines'), ('carrier', 'montagnes'), ('journalier', 'port')]
    for x, y, l, p, q, g, cotes in L:
        b = bloc(0, -p*.62, l, p, q, g, .09, .87, irr=.75); W_, H_ = l+110, q+p+50; bosses = []
        for s in cotes:
            la = (g, s) in au_travail; a, v = miner(b, s); sites += 1; bosses.append((W_//2+a, H_-18+v, g+s, s, 'talon' if (g, s) in casses else len(gens) % 3/2 if la else 0.))
            if la: X, Y = place_mineur(x+a, y+v, g+s, s); gens.append((max(Y, y+v+1), X, -s, ('touche', 'haut', 'touche', 'prêt', 'élan')[len(gens) % 5], metiers[len(gens) % 5]))
        i = rocher([b], g, taille=(W_, H_, W_//2, H_-18)); [poser_bosse(i, *k) for k in bosses]; F.append((y, x, i, W_//2, H_-18))
    # le sol : la poussière, et une seule ombre pour tout le monde
    Xs, Ys = np.meshgrid(np.arange(w), np.arange(h)); b1 = bruit(51, w, h, 24)*16+bruit(52, w, h, 7)*7; e = np.maximum(abs(Xs-420)-372, np.maximum(100-Ys, Ys-566))+b1; e = np.minimum(e, np.maximum(abs(Xs-420)-52, 560-Ys)+b1*.7); im = terre(w, h, 0, e)
    o = np.zeros((h+80, w+260), bool)
    for y, x, a, cx, by in F:
        z = np.array(a)[..., 3] > 0; z = z[-52:]; H0 = y-by+a.height-52
        for d in range(0, 9): o[H0+d+2:H0+d+2+z.shape[0], x-cx+130+d//2:x-cx+130+d//2+z.shape[1]] |= z & (np.arange(z.shape[0])[:, None] > 20)
    voile = np.zeros((h, w, 4), np.uint8); voile[..., 3] = o[:h, 130:130+w]*95; im.alpha_composite(Image.fromarray(voile)); D_ = []
    def colle(a, x, y): im.alpha_composite(a, (max(0, x), max(0, y)), (max(0, -x), max(0, -y), min(a.width, w-x), min(a.height, h-y)))
    for y, x, a, cx, by in F: D_.append((y, lambda a=a, x=x-cx, y=y-by: colle(a, x, y)))
    for y, x, s, n, (me, ou) in gens: D_.append((y, lambda x=x, y=y, s=s, n=n, me=me, ou=ou: quelqu_un(im, n, s, x, y, me, ou)))
    for i, (x, y) in enumerate(((392, 586), (412, 588), (402, 579), (134, 560), (152, 563), (556, 330), (300, 372), (700, 556))): D_.append((y, lambda x=x, y=y, i=i: poser(im, pierre(i), x, y)))
    D_.append((604, lambda: marcheur(im, 452, 604))); D_.append((440, lambda: marcheur(im, 322, 440)))
    for _, d in sorted(D_, key=lambda t: t[0]): d()
    im.resize((w*K, h*K), 0).convert('RGB').save(os.path.join(D, 'carriere.png')); print(sites, 'endroits où piocher')
if __name__ == '__main__': planches(); carriere()
