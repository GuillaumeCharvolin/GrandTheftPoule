"""Le village abandonné autour de l'arbre géant : l'ancien royaume des trois familles (`docs/jeu/narration.md`). Un grand arbre en torons (`Bois`), sa couronne (`couronne`), des murs cassés de la brique des murailles (`mur`).
`poser` met tout à sa place sur l'île (`monde.py`, `guets`). python3 village_abandonne.py <png> : les pièces seules"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import arbres as A, briques as BR
from base import hx
BR.MURS.setdefault('chapelle', (hx('1c1e1e 2a2c2a 48483f 59584c 6c6a5b 8f8a76 b3ac94'), hx('5c584a 8a846e b6ae94 e0dac2')))      # la vieille pierre du village, d'avant les trois royaumes : ni la brique de l'un, ni celle de l'autre

from arbres import gam, N
ECORCE = gam('2a1206 3c1c08 62340f 8a5220 b47a3c'); CHARBON = gam('0e0c12 1c1820 322c38 4c4452 70667a'); CENDRE = CHARBON
VIEUX = gam('00260c 00400f 0a6420 2a8c2e 62b43c')      # la couronne : les verts des chênes, un de plus en haut pour une si grande masse
def hache(a, b=0, g=0): k = (np.asarray(a, np.int64)*7919+np.asarray(b, np.int64)*6151+g*104729+13) % 1000003; return ((k*k+k*31) % 1000003 % 1000)/1000.
def decale(a, dx, dy, v=0): h, w = a.shape[:2]; return np.pad(a, [(abs(dy),)*2, (abs(dx),)*2], constant_values=v)[abs(dy)-dy:abs(dy)-dy+h, abs(dx)-dx:abs(dx)-dx+w]
class Bois:
    """du bois en torons : chacun est un tuyau qui suit une courbe (x, y à l'écran, demi-épaisseur) ; ils se recouvrent selon leur hauteur, la lumière et l'écorce suivent leur fil"""
    def __init__(s, w, h): s.w, s.h = w, h; s.Z = np.full((h, w), -1e9); s.L = np.zeros((h, w)); s.I = np.full((h, w), -1); s.G = np.zeros((h, w), int); s.B = np.zeros((h, w), bool); s.n = 0
    def toron(s, pts, z=0., z1=None, brule=False, n=16, creux=0):
        P = A.courbe(*pts, n=n); z1 = z if z1 is None else z1; Q = []; v = 0.
        for (x0, y0, a), (x1, y1, b) in zip(P, P[1:]):
            l = math.hypot(x1-x0, y1-y0); k = max(1, round(l/1.2)); t = (x1-x0)/(l or 1), (y1-y0)/(l or 1)
            for i in range(k): u = i/k; Q.append((x0+(x1-x0)*u, y0+(y1-y0)*u, a+(b-a)*u, v+l*u, t))
            v += l
        for x, y, r, d, (tx, ty) in Q:
            a, b, c, e = max(0, int(y-r)), min(s.h, int(y+r)+2), max(0, int(x-r)), min(s.w, int(x+r)+2)
            if a >= b or c >= e: continue
            Y, X = np.mgrid[a:b, c:e]; dx, dy = (X-x)/r, (Y-y)/r; q = dx*dx+dy*dy; zz = np.where(q < 1, z+(z1-z)*d/v+r*np.sqrt(np.maximum(0, 1-q)), -1e9); m = zz > s.Z[a:b, c:e]
            if not m.any(): continue
            nz = np.sqrt(np.maximum(0, 1-q)); nx_ = dx*-ty+dy*tx; lum = .52*dx-.42*dy*.7+.66*nz; u = np.arcsin(np.clip(nx_, -1, 1))*r; w_ = u+2.1*math.sin(d/11+s.n)+1.2*math.sin(d/5.3+s.n*2); c_ = np.floor(w_/6.2).astype(int); f = w_/6.2-c_; h = hache(c_+50, np.floor((d+hache(c_+50, 7, s.n)*40)/24).astype(int), s.n)
            g = np.where((f < .17) & (h > .25), -1, np.where(h < .16, -1, np.where(h > .87, 1, 0)))*(r > 4)
            s.Z[a:b, c:e][m] = zz[m]; s.L[a:b, c:e][m] = lum[m]; s.I[a:b, c:e][m] = s.n; s.G[a:b, c:e][m] = g[m]; s.B[a:b, c:e][m] = brule
        s.n += 1
    def rend(s, tons=ECORCE, brule=None):
        """brule : une fonction (X, Y) -> là où le feu est passé"""
        plein = s.I >= 0; T = np.digitize(s.L, (-.12, .3, .62, .86))+s.G
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): z2 = decale(s.Z, dx, dy, -1e9); i2 = decale(s.I, dx, dy, -1); T = np.where(plein & (i2 >= 0) & (i2 != s.I) & (z2 > s.Z+1.2), 0, T)
        for k in (3, 6, 9): z2 = decale(s.Z, -k, k//2, -1e9); T = np.where(plein & (decale(s.I, -k, k//2, -1) != s.I) & (z2 > s.Z+5+k*.7), T-1, T)      # un toron fait de l'ombre sur celui de gauche
        T = np.clip(T, 0, 4); Y, X = np.mgrid[:s.h, :s.w]; B = s.B | (brule(X, Y) if brule else False); a = np.zeros((s.h, s.w, 4), np.uint8); a[plein] = np.array(tons, np.uint8)[T][plein]; a[plein & B] = np.array(CHARBON, np.uint8)[T][plein & B]
        bord = ~plein & (decale(plein, 1, 0) | decale(plein, -1, 0) | decale(plein, 0, 1) | decale(plein, 0, -1)); a[bord] = N; s.plein = plein; return Image.fromarray(a)
def couronne(w, h, touffes, tons=VIEUX, g=5, vol=None, pas=(3, 2)):
    """des touffes (x, y, rx, ry, jour), du fond vers l'avant, feuille par feuille comme les chênes (`arbres.feuillage`), sur une grande toile ; vol : (x, y, rx, ry) de toute la masse, plus sombre à gauche et en bas"""
    r = np.random.RandomState(g); T = np.full((h, w), -1, int); F = A.FEUILLES['ronde']
    for cx, cy, rx, ry, *j in touffes:
        n = int(4*rx*ry/(pas[0]*pas[1])); u, v = np.meshgrid(np.arange(-rx, rx, pas[0]), np.arange(-ry, ry, pas[1])); u, v = (u.ravel()+r.uniform(-1.2, 1.2, u.size))/rx, (v.ravel()+r.uniform(-.8, .8, v.size))/ry; k = u*u+v*v <= 1; u, v = u[k], v[k]; o = np.argsort(-v); u, v = u[o], v[o]
        l = u*.45-v*.95+r.uniform(-.13, .13, u.size)+(j[0] if j else 0)
        if vol: l = l*.85+.04+.42*((cx+u*rx-vol[0])/vol[2]*.6-(cy+v*ry-vol[1])/vol[3]*.85)
        c = np.digitize(l, (-.55, -.05, .42, .92)); neuf = np.full((h, w), -1, int); X, Y = np.round(cx+u*rx).astype(int), np.round(cy+v*ry).astype(int)
        for x, y, t in zip(X, Y, c):
            if 2 < x < w-5 and 2 < y < h-4:
                for a, b in F: neuf[y+b-1, x+a-1] = t
        m = neuf >= 0; om = (decale(m, 0, 1) | decale(m, 0, 3) | decale(m, -1, 2) | decale(m, -2, 4)) & ~m & (T >= 0); T[om] = np.maximum(0, T[om]-1); T[m] = neuf[m]
    for _ in range(3):
        v = [decale(T, a, b, -1) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; n = sum(q >= 0 for q in v); T = np.where((T < 0) & (n >= 3), 0, T); T = np.where((T >= 0) & (n <= 1), -1, T)
    for _ in range(3):      # un pixel, une paire perdus dans un autre ton se fondent
        v = np.stack([decale(T, a, b, -1) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]); seul = (v == T).sum(0) <= 1; med = np.sort(v, 0)[2]; T = np.where((T >= 0) & seul & (med >= 0), med, T)
    m = T >= 0; a = np.zeros((h, w, 4), np.uint8); a[m] = np.array(tons, np.uint8)[T][m]; bord = ~m & (decale(m, 1, 0) | decale(m, -1, 0) | decale(m, 0, 1) | decale(m, 0, -1)); a[bord] = N; return Image.fromarray(a)
def masses(L, g=3, r0=(30, 15)):
    """chaque masse (x, y, rx, ry) devient une dizaine de touffes, du fond vers l'avant"""
    r = random.Random(g); o = []
    for x, y, rx, ry, *j in L:
        q = []; m = r.uniform(-.3, .16)
        for k in range(max(5, int(rx*ry/(r0[0]*r0[1]*.47)))): a = r.uniform(0, 6.283); d = math.sqrt(r.random()); q.append((x+rx*.78*d*math.cos(a), y+ry*.74*d*math.sin(a), r0[0]*r.uniform(.8, 1.2), r0[1]*r.uniform(.85, 1.15), (j[0] if j else 0)+m+.34*math.sin(a)*-d))
        o += sorted(q, key=lambda t: t[1])
    return o
def assombrit(im, sur, k=.6, dy=16, dx=-6):
    """le bois juste sous le feuillage est dans son ombre"""
    a = np.array(im); m = np.array(sur)[..., 3] > 0; o = np.zeros_like(m)
    for q in range(1, dy): o |= decale(m, round(dx*q/dy), q)
    o &= a[..., 3] > 0; a[o, :3] = (a[o, :3]*k).astype(np.uint8); return Image.fromarray(a)
# ─── les ruines : des pans de mur comme `tresors.ruine` (validée) ───
class Pans:
    """des murs cassés, dessinés à plat : la brique de la muraille de face (`briques.brique`), le dessus de chaque pierre d'un ton à elle, le pied de pierre claire, des chaînes d'angle comme la tour de la porte ; deux murs qui se touchent ne font qu'un : un seul trait, et seulement là où un mur passe devant un autre.
    x vers la droite, y vers nous, z vers le haut (1 pour 1)"""
    def __init__(s, w, h, bas, pays, g=1): s.w, s.h, s.ox, s.oy, s.L, s.g, s.pays = w, h, w//2, h-bas, [], g, pays; s.T, s.B = [np.array(q, int) for q in BR.MURS[pays]]
    def mur(s, x0, x1, y0, y1, haut, trous=(), long='x', coins=(1, 1), k=1., bandes=(), suie=False):
        """haut : la hauteur selon la place ; trous : (a, b, f, cadre) où f(u) rend une liste d'ouvertures (bas, haut)"""
        x0, x1, y0, y1 = map(round, (x0, x1, y0, y1)); a, b = (x0, x1) if long == 'x' else (y0, y1); n = b-a; g = s.g*17+len(s.L); r = random.Random(g); Z = 320; M = np.zeros((Z, n), bool); cadre = np.zeros((Z, n), bool); bloc = np.zeros(n, int); u = k_ = 0
        coupe = sorted({n, *(round(v)-a for c, d, f, *ca in trous if not ca for v in (c, d) if a < round(v) < b)})
        while u < n:
            fin = next(c for c in coupe if c > u); l = r.randint(8, 13); l = fin-u if fin-u-l < 6 else l; h = haut(a+u+l/2); q = max(0, round((h-10)/6.5)); M[:10+q//2*13+q % 2*6, u:u+l] = True; bloc[u:u+l] = k_; u += l; k_ += 1
        for c, d, f, *ca in trous:
            for v in range(max(a, round(c)), min(b, round(d))):
                for z0, z1 in f(v): M[max(0, round(z0)):round(z1), v-a] = False; cadre[max(0, round(z0)):round(z1), v-a] = bool(ca and ca[0])
        q = cadre.copy()
        for _ in range(4): q |= decale(q, 1, 0, False) | decale(q, -1, 0, False) | decale(q, 0, 1, False) | decale(q, 0, -1, False)
        q &= M; T, B = s.T, s.B; C = np.zeros((Z, n, 3), int); C[10:] = BR.brique(n, 312, g, T=BR.MURS[s.pays][0])[::-1][:Z-10]; zz, uu = np.mgrid[:Z, :n]
        for c, p in ((0, coins[0]), (1, coins[1])):      # la chaîne d'angle
            if p: d = n-1-uu if c else uu; i = (zz-10)//13; l = np.where(i % 2, 8, 13); m = (zz >= 10) & (d < l); e = np.where((zz-10) % 13 == 0, 0, np.where(d == l-1, 0, np.where((zz-10) % 13 == 12, 2, 1))); C[m] = (B[e]*(.84 if c == 0 else 1.)).astype(int)[m]
        for z in bandes: m = (zz >= z) & (zz < z+6) & M; C[m] = B[np.where(zz == z, 0, np.where(zz == z+5, 3, np.where((uu+5) % 21 == 0, 0, 2)))][m]
        C[:10] = B[np.where(zz == 9, 3, np.where(zz < 2, 0, np.where((uu+g*5) % 17 == 0, 0, 1)))][:10]; C[q] = B[np.where((zz+uu//5) % 7 == 0, 0, np.where(uu % 7 == 0, 1, 2))][q]
        if suie: C = np.zeros_like(C)+T[0]; C[(zz % 6 == 0) | ((uu+zz//6*5) % 11 == 0)] = T[0]*6//10
        C[(M & ~np.pad(M, ((0, 1), (0, 0)))[1:]).nonzero()[0], (M & ~np.pad(M, ((0, 1), (0, 0)))[1:]).nonzero()[1]] = T[1]; C = (C*k).astype(int)
        D = T[np.array([4, 5, 3, 4, 3, 5])[(bloc+g) % 6]].copy(); s.L.append(dict(x0=x0, x1=x1, y0=y0, y1=y1, long=long, M=M, C=C, D=(D*k).astype(int), bloc=bloc, sombre=T[2], clair=T[5], g=g))
    def rend(s, sol=None):
        """sol : ce qui est par terre dans la ruine, f(image, ox, oy), dessiné sous les murs"""
        W, H = s.w, s.h; im = np.zeros((H, W, 3), int); P = np.full((H, W), -9999); O = np.zeros((H, W), bool); ys = [q['y0'] for q in s.L]+[q['y1'] for q in s.L]
        for y in range(min(ys), max(ys)):
            for q in s.L:
                if not q['y0'] <= y < q['y1']: continue
                x0, x1, lx = q['x0']+s.ox, q['x1']+s.ox, q['long'] == 'x'; M = q['M'] if lx else np.repeat(q['M'][:, [y-q['y0']]], x1-x0, 1); haut = M & ~np.pad(M, ((0, 1), (0, 0)))[1:]; C = (q['C'] if lx else q['C'][:, np.arange(x1-x0) % q['C'].shape[1]]).copy()
                if lx:
                    c = np.repeat(q['D'][None], len(M), 0); b = q['bloc']; c[:, np.r_[b[1:] != b[:-1], False]] = q['sombre']
                    if y == q['y0']+1: c = np.where((np.arange(x1-x0) % 11 < 4)[None, :, None], q['clair'], c)
                else: i = y-q['y0']; b = q['bloc']; c = np.zeros_like(C)+(q['sombre'] if i+1 < len(b) and b[i+1] != b[i] else q['D'][i]); c[:, -2:] = np.minimum(255, c[:, -2:]*1.12).astype(int)
                C[haut] = c[haut]; z, x = np.nonzero(M); v = s.oy+y-z; k = (v >= 0) & (v < H); z, x, v = z[k], x[k], v[k]; im[v, x+x0] = C[z, x]; P[v, x+x0] = y
                for h in np.unique(t := M.sum(0)):      # l'ombre au sol, à gauche
                    if h and s.oy+y < H:
                        for x in np.nonzero(t == h)[0]: O[s.oy+y, max(0, x+x0-min(15, int(h*.3))):x+x0] = True
        m = P > -9999; a = np.zeros((H, W, 4), np.uint8); a[O & ~m] = (0, 0, 0, 88); i = Image.fromarray(a)
        if sol:
            sol(i, s.ox, s.oy); a = np.array(i); k = O & ~m & (a[..., 3] == 255); a[k, :3] = (a[k, :3]*.68).astype(np.uint8)
        a = np.array(i); a[m, :3] = np.clip(im, 0, 255)[m]; a[m, 3] = 255; noir = np.zeros_like(m)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): p2 = decale(P, dx, dy, -9999); noir |= ~m & (p2 > -9999) | m & (p2 > P+9)
        a[noir] = N; return Image.fromarray(a), s.ox, s.oy
def casse(P, g=1, d=5):
    """un profil cassé : des points (place, hauteur), et de petites dents"""
    X, H = zip(*P); return lambda u: float(np.interp(u, X, H))+(hache(int(u//9)+90, g)-.5)*2*d
def arc(c, l, z0, z1): return (c-l, c+l, lambda u: [(z0, z1+math.sqrt(max(0, l*l-(u+.5-c)**2))*1.15)], 1)
def breche(a, b, z=0): return (a, b, lambda u: [(z, 320)])
def briques_(im, x, y, pays, rangs=(4, 2), g=1, seules=2):
    """les briques tombées (celles de `tresors.ruine`) : rangées l'une contre l'autre, un seul trait entre deux, jamais deux voisines du même ton ; le jour dessus et à droite"""
    T, B = BR.MURS[pays]; r = random.Random(g)
    def une(a, b, w, h, k):
        t = (T[2], T[3], T[4], T[6]) if k % 4 == 0 else (T[3], T[4], T[5], T[6]) if k % 4 == 1 else (B[0], B[1], B[2], B[3]) if k % 4 == 2 else (T[1], T[2], T[3], T[5])
        for j in range(-1, h+1):
            for i in range(-1, w+1): pt_(im, a+i, b-j, N if i in (-1, w) or j in (-1, h) else t[2 if j >= h-2 else 0 if i == 0 or j == 0 else 1] if not (j == h-1 and i > w//2) else t[3])
    Q = []; n = sum(rangs)+seules; l = rangs[0]*9
    for e in range(400):
        if len(Q) == n: break
        w, h = r.choice(((9, 5), (11, 5), (12, 6), (8, 4), (7, 4))); a, b = round(x+max(-1, min(1, r.gauss(0, .5)))*l)-w//2, y+r.randint(-3, 9)
        if all(a > u+m+2 or u > a+w+2 or b-h-2 > v or v-o-2 > b for u, v, m, o in Q): Q.append((a, b, w, h))
    for k, q in enumerate(sorted(Q, key=lambda q: q[1])): une(*q, k+g)
def herbes_(im, x0, x1, y, g=1, pas=23):
    """l'herbe au pied des murs (`tresors.touffes`, validée)"""
    import tresors as TR; a = np.array(im).astype(int); L = [(u, round(hache(u, g)*3), 2+int(hache(u, g, 2)*2)) for u in range(x0+4, x1-4, pas) if hache(u, g, 7) > .3]; TR.touffes(a, y, [q for q in L if 9 < q[0] < im.width-9], 0); return Image.fromarray(a.astype(np.uint8))
def sol_(W, D, g=1, part=.5):
    """dans la ruine : ce qui reste du dallage"""
    return lambda im, ox, oy: [vieille_dalle(im, ox-W+13+i*19, oy-D+13+j*12, 18, 11, i*3+j*7+g) for j in range(int((D-22)//12)) for i in range(int((2*W-24)//19)) if hache(i, j, g) < part]
def chapelle(pays='chapelle'):
    """la chapelle effondrée : sa façade et sa rosace vide, la nef ouverte au ciel, le clocher cassé net, d'un seul tenant avec elle"""
    W, D = 84, 168; s = Pans(440, 390, 52, pays, 4); s.mur(-W, W, -D, -D+11, casse([(-W, 66), (-36, 108), (0, 124), (36, 84), (W, 60)], 3), [arc(0, 12, 38, 78), arc(-42, 8, 38, 60)], k=.86)
    s.mur(-W, -W+13, -D+11, 0, casse([(-D, 60), (-90, 66), (-60, 26), (0, 90)], 5), long='y'); s.mur(W-13, W, -D+11, -11, casse([(-D, 50), (-100, 20), (-40, 10), (-11, 36)], 6), long='y')
    rose = (-24, 24, lambda u: [(128-math.sqrt(max(0, 576-(u+.5)**2)), 128+math.sqrt(max(0, 576-(u+.5)**2)))], 1); s.mur(-W, W, -11, 0, lambda u: min(202-abs(u)*1.15, float(np.interp(u, (-W, 16, 32, 52, W), (240, 240, 130, 70, 36)))), [arc(-54, 8, 36, 64), rose, arc(0, 17, 0, 42)])
    x0, x1 = -W-52, -W+6; h = casse([(x0, 230), (x0+18, 272), (x0+34, 250), (x1, 200)], 9, 6)      # le clocher : il avance un peu, la façade vient buter contre lui
    s.mur(x0, x1, -52, -42, lambda u: h(u)+14, k=.86); s.mur(x0, x0+11, -42, -6, lambda u: 226, long='y'); s.mur(x1-11, x1, -42, -6, lambda u: 176, long='y'); s.mur(x0, x1, -6, 5, h, [arc((x0+x1)/2, 11, 150, 180)], bandes=(70, 136))
    i, ox, oy = s.rend(sol_(W, D, 4, .45)); i = herbes_(i, ox+x0, ox-W, oy+6, 3); i = herbes_(i, ox-W+6, ox-22, oy+1, 5); i = herbes_(i, ox+24, ox+W, oy+1, 6); briques_(i, ox+62, oy+14, pays, (5, 3, 1), 3); return i, ox, oy
# ─── l'arbre ───
def tronc(cx, cy, w, h, racines=(), branches=(), R=62, H=232, vrille=26):
    """le tronc : neuf torons qui montent des racines en tournant un peu, puis s'ouvrent en branches ; racines et branches : des listes de (points, z, brûlé)"""
    b = Bois(w, h); b.toron([(cx, cy-4, R*.95), (cx-5, cy-H*.5, R*.74), (cx+3, cy-H, R*.62), (cx, cy-H*1.5, R*.3)], -20)
    for k, o in enumerate((-.96, .98, -.74, .78, -.46, .52, -.16, .22)):
        x = cx+o*R; z = 46*math.cos(o*1.45); dx = (hache(k, 3)-.5)*10; e = R*(.3+.1*hache(k, 9))
        b.toron([(x+o*52, cy+9+10*(1-abs(o)), 5), (x+o*16+dx*.4, cy-9, e*.95), (x+dx*.3, cy-44, e), (x*.55+cx*.45+vrille*.3, cy-H*.52, e*.86), (x*.6+cx*.4+vrille*.8, cy-H*.86, e*.82), (cx+o*R*1.1+vrille*.3, cy-H*1.22, e*.55)], z-8, z-16)
    for P, z, *q in racines: b.toron([(cx+x, cy+y, r) for x, y, r in P], z, brule=bool(q))
    for P, z, *q in branches: b.toron([(cx+x, cy-y, r) for x, y, r in P], z, brule=bool(q))
    return b
def creux_(im, cx, cy, l, h, g=1, tons=ECORCE):
    """l'entrée du tronc : une fente haute entre deux torons, son bord usé au jour à droite, le fond dans l'ombre, pas noir"""
    a = np.array(im); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; v = (cy-Y)/h; q = (v >= -.1) & (v <= 1); d = np.abs(X-cx-5*np.sin(v*3)); lar = l*np.sqrt(np.clip(np.where(v < 0, 1-(v/.1)**2, 1-np.abs(v)**2.2), 0, 1)); m = q & (d < lar); e = q & (d < lar+4) & ~m | (v > 1) & (v < 1.03) & (d < 5)
    a[e & (X > cx), :3] = tons[4][:3]; a[e & (X <= cx), :3] = tons[1][:3]; a[m, :3] = tons[0][:3]; a[m, :3] = np.where((d < lar*.55)[..., None], np.array(tons[0][:3])*.55, np.array(tons[0][:3])*.95)[m].astype(np.uint8); b = m & ~(decale(m, 1, 0) & decale(m, -1, 0) & decale(m, 0, 1)); a[b, :3] = 0; return Image.fromarray(a)
def colle_(I, im, cx, cy, x, y): I.alpha_composite(im, (max(0, x-cx), max(0, y-cy)), (max(0, cx-x), max(0, cy-y))) if x-cx < I.width and y-cy < I.height else None
def pt_(a, x, y, c):
    if 0 <= x < a.width and 0 <= y < a.height: a.putpixel((x, y), (*c[:3], 255))
def epee(I, x, y):
    """une épée de la guerre, plantée là : la vieille épée rouillée de `denrees` (son contour, sa taille), la pointe dans la terre"""
    import denrees as DN; T = {**dict(zip('ABCDE', DN.FER[1:])), **dict(zip('abR', (*DN.ROUILLE[1:3], DN.ROUILLE[2])))}; G = DN.EPEE[:17]
    for j, l in enumerate(G): [pt_(I, x-4+i, y-len(G)+1+j, N if c == 'k' else T[c]) for i, c in enumerate(l) if c != '.']
    for i, h in ((-4, 3), (-3, 5), (-2, 2), (2, 4), (3, 2), (5, 3)): [pt_(I, x+i, y+1-k, c_) for k, c_ in zip(range(h), gam('16351c 285c2a 459038 86c050'))]
# ─── l'arbre géant ───
CX, CY = 450, 640      # son pied sur sa toile (900 × 780)
BRANCHES = [([(-6, 150, 32), (-70, 262, 27), (-150, 318, 20), (-236, 352, 9)], 8), ([(12, 150, 32), (78, 256, 27), (160, 318, 20), (250, 348, 9)], 4), ([(-4, 190, 30), (-44, 320, 22), (-92, 430, 10)], 20), ([(8, 190, 30), (52, 316, 22), (100, 440, 10)], 18), ([(-104, 290, 15), (-120, 360, 11), (-160, 430, 5)], 6), ([(112, 288, 15), (140, 360, 11), (190, 420, 5)], 6), ([(0, 220, 30), (6, 360, 20), (0, 500, 8)], 10)]
RACINES = [([(-44, -30, 20), (-92, 2, 15), (-150, 8, 10), (-214, 26, 3)], 6), ([(44, -30, 20), (94, 0, 15), (156, 12, 10), (222, 8, 3)], 6), ([(-26, -22, 18), (-52, 22, 14), (-96, 50, 9), (-120, 84, 3)], 24), ([(28, -22, 18), (50, 24, 14), (84, 46, 9), (128, 82, 3)], 24), ([(0, -20, 17), (-4, 26, 13), (12, 58, 8), (4, 92, 3)], 30)]
COURONNE = [(x, round(y*.9+20), a, b) for x, y, a, b in ((0, 560, 150, 60), (-130, 512, 130, 56), (142, 518, 130, 56), (-236, 440, 110, 52), (248, 444, 110, 52), (0, 470, 190, 62), (-130, 420, 130, 50), (136, 420, 130, 50), (-290, 372, 84, 40), (302, 378, 84, 40), (-200, 352, 90, 36), (206, 354, 90, 36), (0, 400, 120, 40), (-84, 352, 66, 26), (92, 352, 66, 26))]
def feuilles(s, L, g=3, r0=(30, 15), **k): x0, y0 = s.o; return couronne(s.im.width, s.im.height, masses([(CX+x-x0, CY-y-y0, a, b, *j) for x, y, a, b, *j in L], g, r0), vol=(CX-x0, CY-450-y0, 380, 190), g=g, **k)
def grand(s, racines=(), branches=BRANCHES, feuilles_=COURONNE, fond=True, brule=None, creux=True, devant=None, R=62):
    """l'arbre entier, posé à son pied ; devant : ce qui se glisse entre le tronc et la couronne"""
    x0, y0 = s.o; w, h = s.im.size; b = tronc(CX-x0, CY-y0, w, h, list(racines), branches, R=R); t = b.rend(brule=brule)
    if creux: t = creux_(t, CX-x0+4, CY-y0+12, 18, 74)
    f = feuilles(s, feuilles_); i = Image.new('RGBA', (w, h))
    if fond: d = feuilles(s, [(x, y-34, a*.86, b_*.9, -.9) for x, y, a, b_, *_ in feuilles_ if y < 480], 8, tons=[*A.interne(A.VERT), A.VERT[1]]); i.alpha_composite(d)
    i.alpha_composite(assombrit(t, f)); i.alpha_composite(f); devant and devant(i); s.met(CY+14, lambda I: I.alpha_composite(i)); return b
RACINES_ = [([(-40, -44, 20), (-92, -8, 16), (-150, 14, 12), (-206, 22, 8), (-262, 48, 3)], 30), ([(40, -44, 20), (94, -8, 16), (160, 8, 12), (196, 30, 7), (230, 42, 3)], 30), ([(-26, -22, 20), (-62, 24, 16), (-112, 54, 12), (-146, 96, 8), (-190, 112, 3)], 30), ([(28, -22, 20), (62, 26, 16), (106, 48, 12), (136, 88, 8), (186, 118, 3)], 30), ([(66, 26, 11), (80, 62, 8), (74, 104, 3)], 26), ([(-62, 24, 11), (-70, 66, 8), (-58, 112, 3)], 26), ([(0, -20, 18), (-6, 30, 13), (10, 62, 8), (2, 98, 3)], 30)]
class Toile:
    def __init__(s, w, h): s.o = 0, 0; s.im = Image.new('RGBA', (w, h)); s.L = []
    def met(s, y, f): s.L.append(f)
@functools.lru_cache(None)
def geant():
    """l'arbre géant : plus haut que l'écran, un tronc de neuf torons, creux au pied"""
    s = Toile(900, 780); grand(s, RACINES_); [f(s.im) for f in s.L]; return s.im, CX, CY
@functools.lru_cache(None)
def ombre_():
    """l'ombre de sa couronne au sol, au bord de feuilles"""
    m = np.array(couronne(900, 400, [(390, 200, 300, 120), (210, 190, 120, 70), (600, 190, 150, 90)]))[..., 3] > 0; a = np.zeros((400, 900, 4), np.uint8); a[m] = (0, 0, 0, 84); return Image.fromarray(a), 450, 180
# ─── les maisons ───
def famille(pays, porte='s', g=1, W=74, D=100, k=1.):
    """la maison d'une des trois familles ; porte : le côté où l'on entrait ; le pignon du fond tient encore"""
    c = lambda P, *a: (lambda f: lambda u: k*f(u))(casse([(u*W/74 if abs(u) < 74 else u/74*W, h) for u, h in P], *a)); E = 74; s = Pans(2*W+110, 260, 40, pays, g); f = W/74
    s.mur(-W, W, -D, -D+11, c([(-E, 48), (-50, 74), (-22, 98), (8, 112), (30, 92), (E, 70)], g+1), [arc(-44*f, 11, 0, 38*k)]*(porte == 'n')+[arc(W-28, 7, 34*k, 34*k+14)], k=.86)
    o = [(-62, -38, lambda u: [(0, 300)])] if porte == 'o' else []; c2 = lambda P, q: (lambda f: lambda u: k*f(u))(casse([(y*D/100, h) for y, h in P], q, 3))
    s.mur(-W, -W+13, -D+11, -11, c2([(-100, 50), (-70, 38), (-36, 14), (-11, 20)], g+2), o, 'y'); s.mur(W-13, W, -D+11, -11, c2([(-100, 66), (-46, 50), (-11, 56)], g+3), long='y')
    P, tr = {'s': ([(-E, 22), (-46, 16), (-20, 30), (6, 46), (40, 62), (E, 56)], [breche(-16*f, 10*f), arc(W-32*f, 8, 20, 32*k)]), 'n': ([(-E, 58), (-40, 62), (-14, 46), (16, 24), (40, 14), (E, 30)], [arc(-40*f, 9, 20, 32*k)]), 'o': ([(-E, 20), (-50, 34), (-20, 20), (20, 44), (E, 58)], [arc(40*f, 9, 20, 32*k)])}[porte]
    s.mur(-W, W, -11, 0, c(P, g+4), tr if k == 1 else [q for q in tr if len(q) == 3]);      # un mur trop bas n'a pas de fenêtre
    i, ox, oy = s.rend(sol_(W, D, g, .5)); i = herbes_(i, ox-W, ox+W, oy+1, g)
    briques_(i, ox+round({'s': -48, 'n': 40, 'o': -30}[porte]*f), oy+13, pays, (4, 2) if k == 1 else (3, 1), g); return i, ox, oy
def forge(W=70, D=92):
    """la forge où l'on fondit les trois trésors : la grande cheminée est restée debout, l'enclume aussi"""
    import meubles as ME; p = 'chapelle'; s = Pans(2*W+110, 300, 40, p, 21); C = lambda P, q, d=5: casse(P, q, d)
    s.mur(-W, W, -D, -D+11, C([(-W, 30), (-30, 44), (10, 66), (W, 52)], 21), [breche(-57, -28)], k=.86); s.mur(-W, -W+13, -D+11, -11, C([(-D, 30), (-50, 14), (-11, 16)], 22, 3), long='y'); s.mur(W-13, W, -D+11, -11, C([(-D, 52), (-50, 24), (-11, 20)], 23, 3), long='y')
    s.mur(-W, W, -11, 0, C([(-W, 18), (-30, 22), (0, 16), (36, 28), (W, 20)], 24, 3), [breche(-20, 10)]); s.mur(20, 52, -D+11, -D+20, lambda u: 150+(hache(int(u//9), 5)-.5)*22); s.mur(18, 54, -D+20, -D+24, lambda u: 50, coins=(0, 0), suie=True); s.mur(12, 60, -D+24, -D+38, lambda u: 75, [arc(36, 14, 9, 26)], bandes=(65,))
    e, ex, ey = ME.rends(ME.enclume(0, 0), (110, 90, 55, 70)), 55, 70; sol = sol_(W, D, 9, .5)
    def f(im, ox, oy): sol(im, ox, oy); colle_(im, e, ex, ey, ox-12, oy-26)
    i, ox, oy = s.rend(f); i = herbes_(i, ox-W, ox+W, oy+1, 4); briques_(i, ox+44, oy+13, p, (4, 2), 8); return i, ox, oy
def puits():
    """le puits du village : celui de la réserve, tel quel"""
    import dehors as DE; return DE.puits(1, 'plaines')
def tour_cassee(W=38, D=62, p='chapelle'):
    """la tour du hameau de la côte : elle guettait la mer ; un coin est tombé, on voit dedans"""
    s = Pans(2*W+130, 380, 46, p, 31); s.mur(-W, W, -D, -D+11, casse([(-W, 250), (-10, 236), (12, 214), (W, 176)], 31, 6), [arc(6, 7, 150, 172)], k=.86); s.mur(-W, -W+11, -D+11, -11, lambda u: 222, long='y'); s.mur(W-11, W, -D+11, -11, casse([(-D, 166), (-30, 128), (0, 92)], 33), long='y')
    s.mur(-W, W, -11, 0, casse([(-W, 222), (-20, 200), (-6, 166), (10, 128), (24, 104), (W, 88)], 34, 6), [arc(0, 13, 0, 34), arc(-14, 5, 92, 108)], bandes=(64,)); i, ox, oy = s.rend(); i = herbes_(i, ox-W, ox+W, oy+1, 2); briques_(i, ox+34, oy+13, p, (3, 2), 12); return i, ox, oy
# ─── à sa place sur l'île (`monde.py` l'appelle) ───
@functools.lru_cache(None)
def piece(n): return dict(chapelle=chapelle, ours=lambda: famille('montagnes', 's', 11), renard=lambda: famille('plaines', 'o', 4), vison=lambda: famille('port', 'n', 7), forge=forge, remise=lambda: famille('chapelle', 's', 19, 52, 70, .66), puits=puits, tour=tour_cassee, h1=lambda: famille('chapelle', 's', 15, 64, 84, .8), h2=lambda: famille('chapelle', 'n', 8, 52, 70, .62), h3=lambda: famille('chapelle', 'o', 24, 56, 92, .7))[n]()
LIEUX = (('chapelle', 64.2, 37.9, 130), ('ours', 61.85, 38.4, 84), ('renard', 67.3, 42.05, 84), ('vison', 62.3, 45.1, 84), ('forge', 64.5, 45.2, 84), ('remise', 64.62, 41.1, 130))      # le milieu du pied de chaque ruine ; sur le plan : `plan.py`, « La chapelle effondrée », « Une ruine (1) » à « (4) »
HAMEAU = (('tour', 96.03, 31.5, 60), ('h1', 94.15, 31.2, 70), ('h3', 92.46, 32.3, 70), ('h2', 95.15, 33.2, 70))      # le hameau abandonné du cap de l'est : une tour et trois maisons (décidé, 1/1/2027)
def bords(s, a, b, c, d):
    """rien ne pousse sur un changement de hauteur (R, 1/1/2027) : une bande nue de chaque côté du bord, dans ce coin de l'île"""
    import plan as PL; n = s.C.niv; (x0, y0), (x1, y1) = s.P(a, b), s.P(c, d); q = (slice(max(0, int(y0)), max(0, int(y1))), slice(max(0, int(x0)), max(0, int(x1))))
    if n[q].size: m = np.zeros(n.shape, bool); m[:, 1:] |= n[:, 1:] != n[:, :-1]; m[1:] |= n[1:] != n[:-1]; s.pied_roc[q] |= PL.elargi(m, 30)[q]; s.C.roc = s.C.roc.copy(); s.C.roc[q] &= ~PL.elargi(m, 48)[q]; s.flancs = [k for k in getattr(s, 'flancs', []) if not (x0 < k[0] < x1 and y0 < k[1] < y1)]      # ni arbre, ni rocher
def cloche(s, a, b):
    import tresors as TR; t = TR.TOUS['cloche'](0); a, b = map(round, s.P(a, b)); s.image(t[0], a, b, *t[1:]); s.pied_roc[max(0, b-60):max(0, b+130), max(0, a-60):max(0, a+60)] = True
def hameau(s):
    bords(s, 91, 29, 98, 35); cloche(s, 95.42, 31.38)      # la cloche au trésor (R, 1/1/2027)
    for n, a, b, l in HAMEAU:
        u, v = map(round, s.P(a, b))
        if -260 < u < s.w+260 and -60 < v < s.h+340: p = piece(n); s.image(p[0], u, v, *p[1:]); s.pied_roc[max(0, v-110):max(0, v+135), max(0, u-l-10):max(0, u+l+10)] = True
def vieille_dalle(I, x, y, w, h, g):
    """une dalle d'autrefois, à fleur d'herbe"""
    T = BR.MURS['chapelle'][1]; P = [tuple(int(v*k) for v in T[j]) for j, k in ((0, .7), (1, .72), (1, .86), (2, .86))]
    for j in range(h):
        for i in range(w):
            if (i in (0, w-1)) and (j in (0, h-1)) or hache(g, 4) < .4 and i+j < 5 or hache(g, 5) < .3 and w-i+h-j < 6: continue
            pt_(I, x+i, y+j, P[0] if j == h-1 or i == 0 else P[3] if j == 0 and 2 < i < w-3 else P[1 if hache(i//5, j//4, g) < .22 else 2])
def poser(s, x, y):
    """tout le village : l'arbre en (x, y), ses ruines, ce que la guerre a laissé ; s : le coin de l'île (`monde.Coin`)"""
    R = s.pied_roc; Q = lambda a, b: tuple(map(round, s.P(a, b)))
    def vide(x0, y0, x1, y1): R[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True
    i, cx, cy = ombre_(); haut = s.C.niv >= 1
    def ombre(I):      # elle s'arrête au bord de la butte : le sol d'en dessous est plus bas
        o = Image.new('RGBA', I.size); colle_(o, i, cx, cy, x, y); q = np.array(o); q[~haut] = 0; I.alpha_composite(Image.fromarray(q))
    s.mets(-9000, ombre); g = geant(); s.image(g[0], x, y+12, CX, CY+12); vide(x-290, y-250, x+290, y+190); vide(x-390, y-520, x+390, y-240)
    for n, a, b, l in LIEUX:
        u, v = Q(a, b); p = piece(n)
        if -260 < u < s.w+260 and -60 < v < s.h+340: s.image(p[0], u, v, *p[1:])
        vide(u-l-26, v-(170 if n == 'chapelle' else 120), u+l+26, v+96)
    u, v = Q(64.2, 37.9)
    for k in range(7):      # l'allée de la chapelle : de la porte au sentier, deux dalles de front, quelques-unes manquent
        for q in (0, 1):
            if hache(k, q, 6) > .24: s.mets(-8000, lambda I, k=k, q=q: vieille_dalle(I, u-19+q*20, v+8+k*13, 18, 11, k*2+q))
    cloche(s, 62.92, 37.92); bords(s, 60, 35.6, 69, 46.6)      # la cloche tombée du clocher (validée)
    a, b = Q(65.25, 42.2); p = piece('puits'); s.image(p[0], a, b, *p[1:]); vide(a-70, b-60, a+70, b+70)      # rien contre le puits
    for a, b, t in ((66.1, 37.6, 0), (62.75, 42.95, 0), (64.95, 42.95, 0)): a, b = Q(a, b); s.mets(b, lambda I, a=a, b=b: epee(I, a, b)); vide(a-16, b-30, a+16, b+10)
if __name__ == '__main__':      # les pièces seules, sur de l'herbe
    o = Image.new('RGBA', (1500, 1160), (40, 94, 34, 255)); colle_(o, *geant(), 480, 660)
    for n, x, y in (('chapelle', 1180, 380), ('ours', 1060, 760), ('renard', 1330, 760), ('vison', 1060, 1080), ('forge', 1330, 1080)): colle_(o, *piece(n), x, y)
    o.convert('RGB').save(sys.argv[1])
