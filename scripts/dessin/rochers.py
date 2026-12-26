"""Les rochers de l'île et de la carrière, à la taille du PNJ de base (28 px). La lumière vient d'en haut à droite.
Un rocher = quelques blocs taillés par des plans, en volume (x à droite, y vers nous, z en haut ; à l'écran, y - z). Chaque face a un seul ton, décidé par
la lumière ; on n'ajoute que des arêtes, des fissures et des éclats. Miner = retirer un `creux` du volume, puis redessiner : jamais une image retouchée.
`python3 scripts/dessin/rochers.py` → art/patrons/rochers.png (les formes), rochers-signes.png (où piocher), carriere.png (l'ensemble)"""
import sys; sys.dont_write_bytecode = True
import math, os, random
import numpy as np
from PIL import Image, ImageDraw
import arbres as A
from arbres import N, gam, D
W, H, CX, SOL = 144, 136, 72, 112
ROC = gam('20222e 3c4254 626a7c 8e96a2 c4c8c6'); FRAIS = gam('68625c a29a8c d2cab8 f2ecdc ffffff'); MOUSSE = gam('1c3010 38561c 5a7e2a 86a840 a8c458'); NEIGE = gam('5c7ca8 94b8d4 d4e8f8 f4fcff ffffff')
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
def boite(x0, x1, y0, y1, z0, z1, biais=0):
    """un creux droit, comme on les taille"""
    b = biais; L = [(1, 0, b, x1), (-1, 0, b, -x0), (0, 1, 0, y1), (0, -1, b, -y0), (0, 0, 1, z1), (0, 0, -1, -z0)]; return np.array(L, float)

def coupe(plans, sx, sy, bas=-1e9, tremble=0):
    """le long du regard : d'où à où on est dans le volume, et par quelle face on y entre et on en sort"""
    hi = np.full(sx.shape, 1e9); lo = np.full(sx.shape, float(bas)); fh = np.full(sx.shape, -1); fl = np.full(sx.shape, -1); ok = np.ones(sx.shape, bool)
    for k, (a, b, c, d) in enumerate(plans):
        q = b+c; B = d+tremble-a*sx-b*sy
        if q > 1e-6: t = B/q; m = t < hi; hi[m] = t[m]; fh[m] = k
        elif q < -1e-6: t = B/q; m = t > lo; lo[m] = t[m]; fl[m] = k
        else: ok &= B >= 0
    return lo, hi, fl, fh, ok & (hi > lo)

def rocher(blocs, g=0, fissures=(), mousse=0, neige=0, tons=ROC, frais=FRAIS, taille=(W, H, CX, SOL), usure=1, eclats=1):
    """l'image d'un tas de blocs. Un bloc peut avoir des `creux` (volumes retirés, faces fraîches), des zones `clair` (la croûte est partie), des `fissures` (plan, [plans qui la bornent], force), et m=1 : de la pierre fraîche partout"""
    w, h, cx, sol = taille; X, Y = np.meshgrid(np.arange(w), np.arange(h)); sx, sy = X-cx+0., Y-sol+0.; Z = np.full((h, w), -1e9); I = np.full((h, w), -1); F = np.full((h, w), -1); NO = np.zeros((h, w, 3)); M = np.zeros((h, w), int)
    grain = bruit(g+1, w, h, 8)*1.1*usure+bruit(g+2, w, h, 4)*.5*usure
    for k, b in enumerate(blocs):
        lo, hi, _, f, ok = coupe(b['p'], sx, sy, b['z'], grain); n = b['p'][f][..., :3]; m = np.full((h, w), b.get('m', 0))
        for j, c in enumerate(b.get('creux', ())):
            l2, h2, a2, _, o2 = coupe(c, sx, sy); q = ok & o2 & (hi > l2) & (hi <= h2+.01); hi = np.where(q, l2, hi); n = np.where(q[..., None], -c[a2][..., :3], n); m = np.where(q, 1, m); f = np.where(q, 100+10*j+a2, f); ok &= hi > lo
        q = ok & (hi > Z); Z[q] = hi[q]; I[q] = k; F[q] = f[q]; NO[q] = n[q]; M[q] = m[q]
    plein = I >= 0; P = np.stack((sx, sy+Z, Z), -1)
    for k, b in enumerate(blocs):
        for c in b.get('clair', ()): M[(I == k) & np.all([P @ q[:3] <= q[3]+grain*1.5 for q in c], axis=0)] = 1
    dec = lambda a, dx, dy, v: np.roll(a, (-dy, -dx), (0, 1)) if v is None else np.pad(a, 1, constant_values=v)[1+dy:1+dy+h, 1+dx:1+dx+w]
    base = NO @ LUM; T0 = np.digitize(base, SEUILS); C = cellules(g+3, w, h, 13)+cellules(g+4, w, h, 7)*.5; s_ = np.where(M == 1, .62, 1); T = np.where(C > s_, T0+1, np.where(C < -s_, T0-1, T0)); T = np.clip(T, 0, 3)
    # la mousse et la neige : sur ce qui regarde le ciel
    ciel = NO[..., 2]+bruit(g+5, w, h, 7)*.5+bruit(g+6, w, h, 2)*.2
    if mousse: M[plein & (M == 0) & (ciel > 1.35-mousse)] = 2
    if neige: M[plein & (ciel > 1.25-neige)] = 3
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
        zi, ii, mi = dec(Z, dx, dy, -1e9), dec(I, dx, dy, -1), dec(M, dx, dy, 0); noir |= plein & (ii >= 0) & (ii != I) & (zi > Z); noir |= plein & (ii == I) & (F >= 100) & (dec(F, dx, dy, 0) < 60) & (zi > Z+1.5)
        T = np.where(plein & (ii == I) & (M == 1) & (mi == 0) & (zi <= Z+2.5) & ((dy == -1) | (dx == 1)), 0 if dy == -1 else 1, T)
    for q, bornes, force, seul in [(*f, None) for f in fissures]+[(*f, k) for k, b in enumerate(blocs) for f in b.get('fissures', ())]:
        f = P @ np.array(q[:3])-q[3]+bruit(g+11, w, h, 5)*2.2; o = plein & np.all([P @ np.array(b[:3]) <= b[3] for b in bornes] or [plein], axis=0)
        if seul is not None: o &= I == seul
        li = o & (((f > 0) != (dec(f, 0, 1, None) > 0)) | ((f > 0) != (dec(f, 1, 0, None) > 0))) & (dec(I, 0, 1, -1) == I) & (dec(I, 1, 0, -1) == I)
        lever |= dec(li, 0, -1, False) & ~li; noir |= li & (force > 1); T = np.where(li & (force < 2), 0, T)
    T = np.where(lever & plein, np.minimum(T+1, 3), T); G = [tons, frais, MOUSSE, NEIGE]; im = Image.new('RGBA', (w, h)); px = im.load()
    for y, x in zip(ys, xs): px[int(x), int(y)] = N if noir[y, x] else G[M[y, x]][T[y, x]]
    S = {(int(x), int(y)) for y, x in zip(ys, xs)}
    for p in S:
        for q in A.voisins(p):
            if q not in S and 0 <= q[0] < w and 0 <= q[1] < h: px[q] = N
    for b in blocs:         # les trous de coins : une ligne de petits trous qu'on enfonce pour fendre la pierre droit
        for x0, x1, z0, z1 in b.get('trous', ()):
            n = max(1, round(math.hypot(x1-x0, z1-z0)/4))
            for k in range(n+1): x = round(cx+x0+(x1-x0)*k/n); col = np.where(plein[:, x], abs(Z[:, x]-(z0+(z1-z0)*k/n)), 1e9); y = int(col.argmin()); px[x, y] = px[x, y-1] = N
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
def pierre(g, x=0, y=-6, l=17, h=11, m=1, z=0): return dict(bloc(x, y, l, 9, h, g, .04, .95, z, irr=.4), m=m)

# ─── où piocher : quatre signes, sur la face avant de n'importe quel bloc ; e = 0 : prêt, 1 : un morceau est parti ───
def devant(b, x, z): return min((d-nx*x-nz*z)/ny for nx, ny, nz, d in b['p'] if ny > .5)
def volume(x, z, l, h, y0, g, n=7, fond=.25, bas=2):
    """un volume cassé à n côtés, plus étroit au fond ; y0 : jusqu'où il s'enfonce ; il s'arrête `bas` pixels au-dessus du sol"""
    r = random.Random(g); L = [(0, -1, 0, -y0), (0, 0, -1, -bas)]
    for k in range(n): a = 2*math.pi*k/n+r.uniform(-.25, .25); v = np.array((math.cos(a), -fond, math.sin(a))); q = np.linalg.norm(v); L.append((*(v/q), ((abs(v[0])*l/2+abs(v[2])*h/2)*r.uniform(.86, 1.04)+v[0]*x+v[2]*z-fond*(y0+10))/q))
    return np.array(L, float)
def saillie(b, v, d=2):
    """le morceau du bloc compris dans le volume v, avancé de d pixels vers nous : il se détache, entouré de noir"""
    p = b['p'].copy(); p[:, 3] += p[:, 1]*d; return dict(p=np.concatenate((p, v)), z=b['z'], m=1)
def trait_(x0, z0, x1, z1):
    """une fissure verticale dans la face, du point 0 au point 1"""
    n = np.array((z1-z0, 0, -(x1-x0)))/math.hypot(x1-x0, z1-z0); u = np.array((x1-x0, 0, z1-z0))/math.hypot(x1-x0, z1-z0); return ((*n, n[0]*x0+n[2]*z0), [(*-u, -(u[0]*x0+u[2]*z0)), (*u, u[0]*x1+u[2]*z1)], 2)
def ecorche(b, x, e, g=5):
    """la croûte est partie : de la pierre claire, fendue en trois"""
    y = devant(b, x, 18); c = volume(x, 18, 46, 34, y-10, g, bas=1); c[0] = (0, -1, 0, -(y-60)); F = [trait_(x+1, 21, x+6, 40), trait_(x+1, 21, x+24, 13), trait_(x+1, 21, x-22, 11)]
    if e: s_ = [(*q[:3], q[3]) for q, _, _ in F[1:]]; a, d = np.array(s_[0]), np.array(s_[1]); v = np.array([-a, d, (0, -1, 0, -(y-9)), (0, 0, -1, -2), (.92, 0, .4, .92*(x+20)+2), (-.92, 0, .4, -.92*(x-20)+2)]); return [dict(b, clair=[c], creux=[v], fissures=F[:1])]
    return [dict(b, clair=[c], fissures=F)]
def taillee(b, x, e, g=5):
    """on la coupe droit : un angle déjà ouvert, et le bloc suivant marqué d'une ligne de trous"""
    y = devant(b, x, 18); x0 = x-22; k = 16 if e else 0; v = lambda a, c, d=9: np.array([(1, 0, 0, c), (-1, 0, 0, -a), (0, -1, 0, -(y-d)), (0, 0, 1, 34), (0, 0, -1, -3.)]); q = v(x0+14+k, x0+30+k, 60)
    return [dict(b, creux=[v(x0, x0+14+k)], clair=[q], trous=[(x0+30+k, x0+30+k, 5, 34), (x0+16+k, x0+28+k, 34, 34)])]
def fendue(b, x, e, g=5):
    """des morceaux qui se détachent, entourés de fentes noires"""
    y = devant(b, x, 18); v = volume(x-9, 17, 30, 32, y-9, 12, 6); w = volume(x+16, 25, 24, 26, y-9, 15, 5); return [dict(b, creux=[v] if e else ()), saillie(b, w)]+([] if e else [saillie(b, v)])
def dalles(b, x, e, g=5):
    """des couches, comme un mille-feuille : une dalle s'enlève à la fois"""
    y = devant(b, x, 18); v = np.array([(1, 0, 0, x+23), (-1, 0, 0, -(x-23)), (0, -1, 0, -(y-12)), (0, 0, 1, 40), (0, 0, -1, -3.)]); return [dict(b, creux=[v])]+[(lambda q: dict(q, p=np.concatenate((q['p'], v[:2])), m=1))(bloc(x+d, y-4, 52, 12, 11.5, 150+k, .02, .97, 3+k*12, irr=.25)) for k, d in enumerate((0, 1, -1)[:2 if e else 3])]
SIGNES = {'A': ("La croûte partie", ecorche), 'B': ("La pierre taillée", taillee), 'C': ("Les blocs fendus", fendue), 'D': ("Les dalles", dalles)}
FACE = bloc(0, -20, 92, 30, 58, 141, .07, .9, irr=.6)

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
def signes():
    K = 3; l, h = 138, 138; im = A.herbe(l*4, h*2+22, A.SOLS['mont'].split()); T = [(l*2, 22+h-6, 'puis, quand un morceau est parti', 19)]
    for k, (c, (t, f)) in enumerate(SIGNES.items()):
        T.append((k*l+l//2, 2, f'{c}. {t}', 23))
        for e in (0, 1):
            x, y = k*l+l//2+4, 22+e*(h+2)+106; poser(im, rocher(f(FACE, 8, e), 31), x, y); quelqu_un(im, 'touche' if not e else 'prêt', 1, x-37, y+6)
            if e: poser(im, rocher([pierre(161+k)], 40+k, usure=.5), x+46, y+12)
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(D, 'rochers-signes.png'))
def carriere(signe='A', nom='carriere.png'):
    """la carrière entière, à sa vraie taille : un cirque de rochers ouvert vers nous, un sol de poussière, des endroits où piocher"""
    K = 3; w, h, cx, sol = 420, 300, 210, 262; f = SIGNES[signe][1]; r = random.Random(4); im = A.herbe(w, h, A.SOLS['mont'].split(), 8); px = im.load()
    # le sol : la poussière et les gravats
    Xs, Ys = np.meshgrid(np.arange(w), np.arange(h)); b1 = bruit(51, w, h, 22)*.16+bruit(52, w, h, 7)*.1; e = ((Xs-cx)/182)**2+((Ys-190)/88)**2+b1; e = np.minimum(e, ((Xs-cx-20)/46)**2+b1*2+np.where(Ys > 200, 0, 9)); C = cellules(53, w, h, 16, .5)+cellules(54, w, h, 7, .5)*.5; S = gam('6e6a5c 7e7a6a 928e7c a8a490')
    for y in range(h):
        for x in range(w):
            if e[y, x] < 1: px[x, y] = S[0] if e[y, x] > .95 else S[2] if C[y, x] > .8 else S[0] if C[y, x] < -1.05 else S[1]
    def cailloux(n, tons):
        for _ in range(n):
            x, y = r.randrange(20, w-20), r.randrange(110, h-8)
            if e[y, x] < .9: c = r.choice(tons); px[x, y] = px[x+1, y] = c; px[x, y+1] = px[x+1, y+1] = px[x+2, y+1] = S[0]
    cailloux(150, [S[3], ROC[3], S[2]])
    # le cirque : les gros blocs du fond, puis les côtés qui descendent ; un seul volume, donc rien ne se colle
    fond = [(-182, -46, 44, 32, 42, 3), (-164, -88, 50, 34, 72, 5), (-98, -114, 78, 36, 92, 7), (-44, -136, 50, 30, 78, 11), (12, -130, 82, 34, 106, 12), (70, -136, 50, 30, 84, 14), (118, -112, 78, 36, 96, 17), (174, -82, 44, 34, 64, 19), (186, -44, 40, 30, 38, 23)]
    B_ = [bloc(x, y, l+8, p, q, 200+g, .07, .88, irr=.7) for x, y, l, p, q, g in fond]; ou = {2: 0, 4: 1, 6: 0}; tout = []; lieu = {}
    for k, b in enumerate(B_):
        x = fond[k][0]+(4 if k < 6 else -5); tout += f(b, x, ou[k]) if k in ou else [b]; lieu[k] = (cx+x, sol+round(devant(b, x, 0)))
    for x, y, l, p, q, g in ((-34, -114, 24, 14, 16, 33), (172, -52, 24, 14, 15, 37), (-186, -20, 28, 18, 17, 39), (190, -18, 26, 16, 16, 41)): tout.append(bloc(x, y, l, p, q, 300+g))
    mur = rocher(tout, 61, taille=(w, h, cx, sol)); o = Image.new('RGBA', im.size); a = np.array(mur)[..., 3] > 0; q = np.zeros((h, w, 4), np.uint8)
    for d in range(1, 9): q[d:, d//2:, 3] |= (a[:h-d, :w-d//2]*105).astype(np.uint8)
    im.alpha_composite(Image.fromarray(q)); im.alpha_composite(mur)
    # devant : des rochers isolés, un bloc qu'on pioche au milieu, les pierres sorties, les gens
    seul = bloc(0, -18, 82, 26, 42, 143, .08, .9, irr=.6); D_ = [(0, lambda: quelqu_un(im, 'touche', 1, lieu[2][0]-45, lieu[2][1]+5)), (0, lambda: quelqu_un(im, 'haut', 1, lieu[6][0]-45, lieu[6][1]+5)), (0, lambda: poser(im, rocher([pierre(163)], 43, usure=.5), lieu[4][0]+26, lieu[4][1]+14)),
        (250, lambda: poser(im, rocher(f(seul, -2, 0), 64), 296, 259)), (265, lambda: quelqu_un(im, 'prêt', -1, 296-2+47, 265, 'journalier', 'plaines')), (252, lambda: poser(im, ROCHERS['1E'](), 52, 268)), (276, lambda: poser(im, ROCHERS['3E'](), 382, 276)), (290, lambda: poser(im, ROCHERS['3E'](), 126, 290)),
        *[(226+i, lambda x=x, y=y, i=i: poser(im, rocher([pierre(170+i)], 70+i, usure=.5), x, y)) for i, (x, y) in enumerate(((122, 214), (113, 224), (132, 225), (152, 229)))], (244, lambda: marcheur(im, 200, 246))]
    for _, d in sorted(D_, key=lambda t: t[0]): d()
    im = im.resize((w*K, h*K), 0); im.convert('RGB').save(os.path.join(D, nom))
if __name__ == '__main__': planches(); signes(); carriere()
