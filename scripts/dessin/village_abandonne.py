"""Le village abandonné autour de l'arbre géant : l'ancien royaume des trois familles (`docs/jeu/narration.md`).
Un grand arbre en torons (`Bois`), sa couronne (`couronne`), ses ruines : les maisons du jeu, crevées (`maison_ruinee`).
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
# ─── les ruines : les maisons du jeu (`village.py`, `chantier.py`), crevées ───
import facades as FA, village as VI, chantier as CN, meubles as ME
from facades import murs, toit, pignon, porte, fenetre, cheminee, tour_, porche, poteau, rends, pave, rondin, buche, groupe, PIERRE, MOELLON, TAILLE, CHENE, FONCE, NOIR, FER, CREPI, PLANCHE, gam as gam_
FONCE_ = [*FONCE[:5]] if len(FONCE) >= 5 else FONCE
VIEUX_BOIS = gam_('1c120a 38230f 573819 755026 916a38')      # le bois des maisons du jeu, grisé par les années
def dessus_(a, x0, x1, y0, y1, T, g=1, debout=False):
    """l'épaisseur d'un mur sans toit, vue d'en haut : des pierres (ou des bouts de sablière) bout à bout, chacune son ton, un joint sombre, le jour en haut ; debout : un mur de côté, qui va du fond vers nous"""
    n = (y1-y0) if debout else (x1-x0); u = k = 0
    while u < n:
        l = 8+int(hache(k, g, 11)*6); l = n-u if n-u-l < 5 else l; c = T[(2, 3, 2, 3, 2)[(k+g) % 5]]; A, B, C, D = (x0, x1, y0+u, y0+u+l) if debout else (x0+u, x0+u+l, y0, y1); A, B, C, D = max(0, A), min(a.shape[1], B), max(0, C), min(a.shape[0], D)
        if A < B and C < D: a[C:D, A:B] = (*c[:3], 255); a[C, A:B, :3] = T[4][:3] if not debout or u else c[:3]; a[D-1, A:B, :3] = T[1][:3]; a[C:D, B-1, :3] = T[1][:3] if not debout else T[4][:3]
        u += l; k += 1
def coupe_(im, ox, oy, prof, garde=(), dessus=None, mur=0, g=1, large=None, rang=8, ep=6, lim=None):
    """ne garde d'une façade que ce qui est sous le profil cassé prof(x) ; garde : des morceaux qui restent entiers (x0, x1). Le mur casse entre deux pierres, rang par rang (rang : la hauteur d'une pierre), et là où il n'a plus de toit on voit son épaisseur (dessus : ses tons ; ep) ; un seul trait noir tout autour"""
    a = np.array(im); h, w = a.shape[:2]; o = (a[..., 3] > 0) & (a[..., 3] < 255); p = np.full(w, 999); u = -ox; k = 0; X = []
    while u < w-ox:
        v = prof(u+5); m = dessus is not None and v < mur+4; l = (9 if m else 5)+int(hache(k, g)*6); l = lim-u+3 if lim and u < lim and lim-u-l < 5 else l; v = prof(u+l/2); q = min(mur-(8 if lim else 0), round(v/rang)*rang) if m else round(v+(hache(k, g, 5)-.5)*5); A, B = max(0, u+ox), max(0, min(w, u+l+ox)); p[A:B] = q; m and q > 0 and X.append((A, B, int(q))); u += l; k += 1
    for c, d in garde: p[c+ox:d+ox] = 999
    po = p.copy()
    if large: q = np.abs(np.arange(w)-ox) > large; p[q & (p < mur+14)] = 10      # le bord du toit ne reste pas en l'air
    Y = oy-np.arange(h)[:, None]; coupe = (a[..., 3] == 255) & (Y > p[None]); a[coupe | o & (Y > np.maximum(0, po)[None])] = 0
    for n, (A, B, q) in enumerate(X):
        y = oy-q; c = [x for x in range(A, B) if 0 < y < h-3 and a[y+2, x, 3] == 255 and p[x] == q and abs(x-ox+.5) < (lim or 999)]
        if len(c) > 2: dessus_(a, c[0], c[-1]+1, y-ep+1, y+1, dessus, g+n)
    m = a[..., 3] == 255; noir = m & (a[..., :3].sum(-1) == 0); b = ~m & (decale(m & ~noir, 1, 0) | decale(m & ~noir, -1, 0) | decale(m & ~noir, 0, 1) | decale(m & ~noir, 0, -1)); a[b] = N
    return Image.fromarray(a)
def ferme_(im):
    """le trait du dehors ne fait qu'un pixel : un pixel noir qui ne borde aucune couleur s'en va"""
    a = np.array(im); m = a[..., 3] == 255; n = m & (a[..., :3].sum(-1) == 0); c = m & ~n; v = decale(c, 1, 0, False) | decale(c, -1, 0, False) | decale(c, 0, 1, False) | decale(c, 0, -1, False); ext = ~m
    for _ in range(3): q = n & ~v & (decale(ext, 1, 0, False) | decale(ext, -1, 0, False) | decale(ext, 0, 1, False) | decale(ext, 0, -1, False)); a[q] = 0; ext |= q
    return Image.fromarray(a)
def cerne_(im):
    """un trait noir autour de ce qui n'en a pas"""
    a = np.array(im); m = (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0); b = ~m & (decale(m, 1, 0) | decale(m, -1, 0) | decale(m, 0, 1) | decale(m, 0, -1)); a[b] = N; return Image.fromarray(a)
def simple_(im, long=3):
    """un seul trait noir là où deux corps se touchent : d'un trait double, debout ou couché, il ne reste que la moitié"""
    a = np.array(im)
    for q in (a, a.transpose(1, 0, 2)):
        n = (q[..., 3] == 255) & (q[..., :3].sum(-1) == 0); c = (q[..., 3] == 255) & ~n; d = np.zeros_like(n); d[:, 1:-2] = n[:, 1:-2] & n[:, 2:-1] & c[:, :-3] & c[:, 3:]
        for x in np.nonzero(d.any(0))[0]:
            y = 0; k = d[:, x]
            while y < len(k):
                z = y
                while z < len(k) and k[z]: z += 1
                if z-y >= long: q[y:z, x+1] = q[y:z, x+2]
                y = z+1
    return Image.fromarray(a)
def troue_(im, ox, oy, L):
    """des trous dans le toit : les lattes à nu, le noir dessous ; (x, z, large, haut)"""
    for x, z, w, h in L:
        for j in range(h):
            for i in range(w):
                bord = i in (0, w-1) or j in (0, h-1); c = (i < 5 and j < 4 and hache(x, z) < .5) or (i > w-5 and j > h-5)
                if c: continue
                pt_(im, ox+x+i, oy-z+j, N if bord or (i == 5 and j < 5 and hache(x, z) < .5) else VIEUX_BOIS[3 if j % 6 == 1 else 2] if j % 6 in (1, 2) else VIEUX_BOIS[2] if i % 11 == 6 else CREUX['bois'][0 if j % 6 == 3 or i == 1 else 1])
somb_ = lambda T, k: [tuple(int(v*k) for v in c[:3]) for c in T]
CREUX = dict(pierre=somb_(PIERRE, .55), bois=somb_(VIEUX_BOIS, .72), brique=somb_(gam_('3a1a14 5e2a1e 7c3a28 964c34 b06044'), .6), sol=somb_(CHENE, .62))
def creuse_(a, x0, x1, y0, y1, mat='pierre', sol=0, ep=3, g=1, ou=None):
    """le dedans d'un creux (faute 8 du skill) : la paroi du fond, ses pierres ou ses planches en sombre, l'ombre du linteau en haut, l'épaisseur du mur à gauche, là où le jour tombe ; sol : la hauteur du plancher qui entre, plus clair près du seuil ; ou : seulement ces pixels"""
    T = CREUX[mat]; P = CREUX['pierre' if mat == 'pierre' else 'bois']; S = CREUX['sol']; w, h = x1-x0, y1-y0; f = h-sol
    for j in range(h):
        for i in range(w):
            if ou is not None and not ou[y0+j, x0+i]: continue
            e = ep-(1 if j >= f+2 else 0)
            if j >= f and i >= e-(j-f)//4:      # le plancher, les lames dans le sens de la façade
                k = j-f; l = k//4; n = 0 if k == 0 or k % 4 == 3 else 1+(k > 3)+(k > 8 and i > w*.3)+(hache(l, (i+l*7)//11, g) > .7); c = S[min(n, 3)]
            elif i < e: c = P[3 if j > 4 else 2] if (j+g) % 7 else P[1]      # l'épaisseur du mur
            elif i == e: c = T[0]
            else:
                R = 4 if mat == 'brique' else 6; L = 7 if mat == 'brique' else 10 if mat == 'pierre' else 23; k = j//R; u = i+(k % 2)*L//2+k*3*(mat == 'bois'); n = 0 if j % R == R-1 or u % L == 0 else 1+(hache(k, u//L, g) > .4)+(hache(k, u//L, g) > .78)+(j % R == 0 and hache(k, u//L, g+1) > .4); n -= j < 3; n -= 3 <= j < 7 and n > 2; c = T[max(0, min(n, 3))]
            a[y0+j, x0+i, :3] = c
NOIRS = {tuple(c[:3]) for c in NOIR}
def sombre_(a): return (a[..., 3] == 255) & np.isin(a[..., 0]*65536+a[..., 1]*256+a[..., 2], [x*65536+y*256+z for x, y, z in NOIRS])
def bouche_(im):
    """la bouche d'une cheminée : les briques du conduit, qui descendent dans le noir"""
    a = np.array(im).astype(int); m = sombre_(a); y = np.nonzero((a[..., 3] == 255).any(1))[0][0]; m[y+12:] = False; Y, X = np.nonzero(m); Y.size and creuse_(a, X.min(), X.max()+1, Y.min(), Y.max()+1, 'brique', ou=m, ep=2); return Image.fromarray(a.astype(np.uint8))
def bloc_(im, x, y, T, l, p, h, an, g=1):
    """un morceau tombé là : une pierre, une tuile, un éclat de bois, tourné de an, un coin cassé. Vu d'en haut : son dessus clair, ses deux faces, un trait autour. x, y : le milieu de son pied"""
    c, s = math.cos(an), math.sin(an); q = .12+.26*hache(g, 5); C = [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]; k = int(hache(g, 6)*4); a, b, d = C[k-1], C[k], C[(k+1) % 4]
    C[k:k+1] = [(b[0]+(a[0]-b[0])*q, b[1]+(a[1]-b[1])*q), (b[0]+(d[0]-b[0])*q, b[1]+(d[1]-b[1])*q)]; P = [((u*l*c-v*p*s), (u*l*s+v*p*c)*.62) for u, v in C]; n = len(P)
    R = int(max(l, p))+2; Y, X = np.mgrid[-R-h:R+1, -R:R+1]; din = lambda dy: np.all([((P[(i+1) % n][0]-P[i][0])*(Y+dy-P[i][1])-(P[(i+1) % n][1]-P[i][1])*(X-P[i][0])) >= 0 for i in range(n)], 0)
    top = din(h); m = np.any([din(e) for e in range(h+1)], 0)
    for _ in range(3): m &= (decale(m, 1, 0, False).astype(int)+decale(m, -1, 0, False)+decale(m, 0, 1, False)+decale(m, 0, -1, False)) > 1; top &= m      # pas de pointe d'un pixel
    if m.sum() < 6: return
    bas = np.where(m, Y, -999).max(0); pente = np.zeros(bas.size); pente[1:-1] = bas[2:]-bas[:-2]; face = m & ~top; z = np.array([2]*Y.size).reshape(Y.shape); z[face] = np.where(pente[None] > .5, 0, 1).repeat(Y.shape[0], 0)[face]
    z[top] = 3; z[top & ~decale(top, 0, 1, False)] = 4; grain = top & (hache(X//3+40, Y//2+40, g) > .8); z[grain] = 2; d = (0, 0, 1, -1)[g % 4]; tr = decale(m, 1, 0) | decale(m, -1, 0) | decale(m, 0, 1) | decale(m, 0, -1)
    for v, u in zip(*np.nonzero((tr > 0) & ~m)): pt_(im, x+u-R, y+v-R-h, N)
    for v, u in zip(*np.nonzero(m)): pt_(im, x+u-R, y+v-R-h, T[max(0, min(4, z[v, u]+d))])
def gravier_(im, x, y, T, g): [pt_(im, x+i, y+j, c) for i, j, c in ((0, 0, T[3]), (1, 0, T[2]), (0, 1, T[1]), (1, 1, N), (2, 1, N))[:5 if hache(g, 1) > .4 else 3]]
def eboule_(im, x, y, L, n=14, large=30, g=1, s=1, loin=34):
    """un éboulis : le mur a coulé devant lui. Serré et haut contre le mur, puis de plus en plus petit et épars en s'éloignant ; jamais deux morceaux pareils. L : les matières (tons, longueur, largeur, hauteur)"""
    Q = []; al = random.Random(g*97+n); pris = []
    def libre(u, v, d): ok = all(((u-a)/d)**2+((v-b)/(d*.62))**2 > 1 for a, b in pris); ok and pris.append((u, v)); return ok      # chaque morceau garde la moitié de son dessus à l'air
    for k in range(n*12):      # le cœur : des morceaux en vrac, chevauchés
        r, v = (al.random()+al.random())/2-.5, al.random(); u = s*r*large*(.75+v*.6); z = round(8*max(0, 1-abs(r)*2.6)*(1-v)); w_ = round(v*13-4)
        if len(Q) < n and libre(u, w_-z, 9.5): Q.append((w_, 1, x+round(u), z, k))
    n1 = len(Q)
    for k in range(n*12, n*20):      # ceux qui ont roulé, plus petits, jamais collés
        r, v = al.random(), al.random(); u = s*(r-.34)*large*1.9; w_ = round(5+v*15)
        if len(Q) < n1+n//2+1 and libre(u, w_, 11): Q.append((w_, .66, x+round(u), 0, k))
    a = np.array(im); h, w = a.shape[:2]; Yy, Xx = np.mgrid[:h, :w]; e = (((Xx-x+3)/(large*.72))**2+((Yy-y-4)/10)**2+(hache(Xx//4, Yy//3, g)-.5)*.4 < 1) & (a[..., 3] == 0); a[e] = (0, 0, 0, 80); im.paste(Image.fromarray(a))
    for k in range(n): gravier_(im, x+round(s*(hache(k, g, 41)-.38)*large*2.3), y+2+round(hache(k, g, 42)*18), L[k % len(L)][0], k+g)
    for v, f, u, z, k in sorted(Q):
        T, l, p, h_ = L[al.randrange(len(L))]; f *= al.uniform(.75, 1.25); bloc_(im, u, y+v-z, T, max(5, l*f), max(3.5, p*f), max(2, round(h_*f)) if h_ > 2 else 2, al.uniform(-.8, .8), k*3+g)
def poutre_(im, ox, oy, x0, x1, y, casse=1, m=None):
    """une poutre du toit, couchée par terre : le bois des maisons (`volumes`, son fil, ses deux faces), un bout arraché en échardes"""
    i = rends([pave(x0, x1, y-5, y, 0, 6, m or CHENE, 'bois', lame=6, g=groupe(), dt=0)], W=im.width, H=im.height, bas=im.height-oy)[0]; a = np.array(i); Y = np.arange(a.shape[0]); q = np.array((0, 5, 2, 7, 3, 1, 6, 2, 4, 0, 5))[(Y+x0) % 11]; X = np.arange(a.shape[1])[None]-ox
    z = (X > x1-q[:, None]) if casse > 0 else (X < x0+q[:, None]); a[z] = 0; im.alpha_composite(cerne_(Image.fromarray(a)))
def baie_(x, stade=2, w=18, h=31):
    """l'entrée sans sa porte : il n'en reste que le cadre et le seuil (ceux de `facades.porte`) ; le passage, `maison_ruinee` le perce"""
    a, b = x-w/2, x+w/2; L = [pave(a-5, b+5, 0, 7, 0, 2.4, PIERRE, 'maconne', h=8, l=15, g=groupe(), dt=1)]
    if stade > 1: e = groupe(); return L+[pave(c, c+5, 0, 3.6, k*8, min(h+4, k*8+8), PIERRE, 'uni', g=e, dt=1+(k+j) % 2) for j, c in enumerate((a-5, b)) for k in range(int(h//8)+1)]+[pave(a-6, b+6, 0, 4, h, h+7, PIERRE, 'maconne', h=9, l=13, g=e, dt=1)]
    q = groupe(); return L+[pave(c, c+3, 0, 4, 0, h+3, FONCE, axe='z', g=q, dt=1) for c in (a-3, b)]+[pave(a-4, b+4, 0, 4.6, h, h+4, FONCE, g=q, dt=1)]
def maison_ruinee(pays, w=52, D=50, h=42, stade=2, prof=None, fond=None, garde=(), porte_=-1, dedans=None, chem=None, g=1, plein=None, noir=(), debris=(), W=None, trous=(), H=230, devant=(), baie=None, creux=()):
    """une maison du jeu après la guerre, sans sa porte : sa façade et son toit crevés selon prof, et dessous son plancher, ses murs du fond et des côtés, dont on voit l'épaisseur, ce qui y est resté ; baie : l'entrée (milieu, largeur, hauteur)"""
    W = W or 2*w+100; kw = dict(W=W, H=H, bas=44); f = fond or (lambda u: h); baie = baie or (porte_*(w-19), 18, 31); tons, rang = (PIERRE, 8) if stade > 1 else (FONCE_, 5)
    q = groupe(); fm, ft = (MOELLON, dict(t='maconne', h=8, l=17)) if stade == 2 else (PLANCHE, dict(t='bois', lame=5, long=46)) if pays == 'port' else (CREPI, dict(t='crepi'))
    L = [pave(-w, w, -D, 0, 0, 2, VIEUX_BOIS, 'bois', lame=5, g=groupe(), dt=0), pave(-w, w, -D, -D+6, 0, h, fm, g=q, dt=0, graine=9, **ft)]
    if fm is CREPI: p_ = groupe(); L += [pave(x-2.5, x+2.5, -D+6, -D+7.4, 0, h, FONCE, axe='z', g=p_, dt=0) for x in np.linspace(-w+9, w-9, 4)]+[pave(-w, w, -D+6, -D+7.6, 0, 4, FONCE, g=p_, dt=0)]
    i, ox, oy = rends(L, **kw); a = np.array(i); s_ = oy-D+6; b = a.copy(); b[:s_+2] = 0; a[s_+2:] = 0; fond_ = coupe_(Image.fromarray(a), ox, s_, f, dessus=tons, mur=h, g=g+3, rang=rang)
    im = Image.new('RGBA', i.size); im.alpha_composite(Image.fromarray(b)); im.alpha_composite(fond_); z = np.array(im); Yy = np.mgrid[:H, :W][0]; k = (z[..., 3] == 255) & (Yy >= s_+2) & (Yy < s_+8); z[k, :3] = (z[k, :3]*.6).astype(np.uint8)
    for s in (-1, 1):      # les murs de côté : on n'en voit que le dessus, qui descend du fond vers la façade
        A = ox-w if s < 0 else ox+w-6; c = A+3; haut_ = np.nonzero(z[:s_, c, 3] == 255)[0]; y0 = (haut_[0]+1 if len(haut_) else s_-h); y1 = oy-max(6, round(prof(s*(w-3)))) if prof(s*(w-3)) < h+4 else oy-h
        if y1 > y0+4: dessus_(z, A, A+6, y0, y1+1, tons, g+s+5, debout=True); z[y0:y1+1, A+6 if s < 0 else A-1] = N; k = z[y0:y1+1, A-1 if s < 0 else A+6]; k[:] = N; u = A+6 if s < 0 else A-1; v = u+(1 if s < 0 else -1); q = [y for y in range(y0, y0+6) if z[y, v, 3] == 255 and z[y, v, :3].sum() > 0]; [z.__setitem__((y, u), (*tons[0 if y < y0+5 else 1][:3], 255)) for y in q]      # au coin, un joint, pas un trait
    im = Image.fromarray(z); chem and im.alpha_composite(bouche_(rends(chem, **kw)[0])); dedans and im.alpha_composite(rends(dedans(), **kw)[0]); [f_(im, ox, oy) for f_ in debris]
    plein = plein or murs(-w, w, h, D, pays, stade, sauf=[(baie[0], baie[1]/2)])+toit(-w, w, D, h, pays, stade=stade)+baie_(baie[0], stade)+[x for c in noir for x in vide_(c)]
    F = coupe_(rends(plein, **kw)[0], ox, oy, prof, garde, tons, h, g, w+2, rang, lim=w); troue_(F, ox, oy, trous); a = np.array(F); x, l, e = baie; c = np.s_[oy-e+1:oy-3, round(ox+x-l/2)+1:round(ox+x+l/2)-1]; a[c if e else np.s_[:0]] = 0
    mat = 'pierre' if stade > 1 else 'bois'; no = sombre_(a.astype(int))
    for n_, (x_, z_, l_, h_) in enumerate([*creux, *((q, 17, 7, 15) for q in noir)]):
        q = np.zeros_like(no); q[oy-z_-h_-4:oy-z_+1, round(ox+x_-l_)-1:round(ox+x_+l_)+1] = True; Y_, X_ = np.nonzero(q & no); Y_.size and creuse_(a, X_.min(), X_.max()+1, Y_.min(), Y_.max()+1, mat, ou=no, g=n_+g, ep=1 if l_ < 3 else 3)
    if not e: im.alpha_composite(Image.fromarray(a)); return ferme_(simple_(im)), ox, oy      # pas d'entrée
    z = np.array(im); creuse_(z, c[1].start, c[1].stop, c[0].start, c[0].stop, mat, 11, 4, g); z[c][..., 3] = 255
    im = Image.fromarray(z); im.alpha_composite(Image.fromarray(a)); z = np.array(im); u0, u1 = c[1].start-1, c[1].stop; z[c[0], u0] = z[c[0], u1] = N; z[c[0].start-1, u0:u1+1] = N; z[c[0].stop, u0:u1+1] = N
    
    for s in (-1, 1):      # au coin de devant non plus : le dessus du côté rejoint celui de la façade par un joint
        if prof(s*(w-3)) < h+4:
            A = ox-w if s < 0 else ox+w-6; n_ = lambda y: z[y, A+1:A+5, :3].sum(-1) == 0
            for y in range(oy-h-8, oy-6):
                if n_(y).all() and not n_(y-1).any() and not n_(y+1).any() and (z[y-1:y+2, A+1:A+5, 3] == 255).all(): z[y, A+(s > 0):A+5+(s < 0), :3] = tons[1][:3]; break
    im = ferme_(simple_(Image.fromarray(z))); [f_(im, ox, oy, baie) if hasattr(f_, 'herbe') else f_(im, ox, oy) for f_ in devant]; return im, ox, oy
def vide_(x, z=17, l=7, h=15):
    """une fenêtre sans vitre, comme sur le chantier : son cadre, le noir dedans"""
    g = groupe(); return [pave(x-l, x+l, 0, .6, z, z+h, NOIR, 'uni', g=groupe(), dt=0)]+[pave(x-l-2, x+l+2, 0, 3, a, a+3, VIEUX_BOIS, g=g, dt=1) for a in (z-3, z+h)]+[pave(x+a, x+a+3, 0, 3, z, z+h, VIEUX_BOIS, axe='z', g=g, dt=1) for a in (-l-3, l)]
def herbes_(im, x0, x1, y, g=1, pas=23, sauf=None):
    """l'herbe au pied des murs (`tresors.touffes`, validée)"""
    import tresors as TR; a = np.array(im).astype(int); L = [(u, round(hache(u, g)*3), 2+int(hache(u, g, 2)*2)) for u in range(x0+4, x1-4, pas) if hache(u, g, 7) > .3]; TR.touffes(a, y, [q for q in L if 9 < q[0] < im.width-9 and (sauf is None or not sauf[y+q[1]-3:y+q[1]+2, q[0]-4:q[0]+5].any())], 0); return Image.fromarray(a.astype(np.uint8))
# ─── l'arbre ───
PIEDS = [      # chaque racine est le bas d'un toron du tronc : elle sort de terre, se redresse et monte sans couture (R, 2/1/2027 : « la base de l'arbre est à retravailler »)
    ([(-262, 46, 2.5), (-206, 30, 8), (-146, 16, 14), (-96, -12, 20), (-66, -66, 22), (-46, -140, 20), (-30, -230, 16)], 16), ([(250, 38, 2.5), (192, 26, 8), (138, 10, 14), (94, -16, 20), (68, -70, 22), (54, -140, 20), (48, -230, 16)], 16),
    ([(-186, 108, 2.5), (-142, 82, 8), (-102, 44, 14), (-72, -2, 19), (-52, -64, 20), (-30, -140, 18), (-14, -230, 14)], 30), ([(190, 104, 2.5), (142, 84, 8), (108, 44, 14), (78, -2, 19), (58, -64, 20), (46, -140, 18), (40, -230, 14)], 30),
    ([(-92, 128, 2.5), (-72, 96, 7), (-56, 54, 12), (-42, 6, 16), (-34, -56, 17), (-14, -140, 16), (2, -230, 12)], 42), ([(98, 130, 2.5), (80, 96, 7), (62, 54, 12), (48, 6, 16), (40, -56, 17), (32, -140, 16), (28, -230, 12)], 42)]
def tronc(cx, cy, w, h, racines=(), branches=(), R=62, H=232, vrille=26):
    """le tronc : des torons qui montent en tournant un peu, puis s'ouvrent en branches ; racines (`PIEDS`) et branches : des listes de (points, z)"""
    b = Bois(w, h); b.toron([(cx, cy-46, R*.95), (cx-5, cy-H*.5, R*.74), (cx+3, cy-H, R*.62), (cx, cy-H*1.5, R*.3)], -20)
    for k, o in enumerate((-.96, .98, -.74, .78, -.46, .52, -.16, .22)):
        x = cx+o*R; z = 46*math.cos(o*1.45); dx = (hache(k, 3)-.5)*10; e = R*(.3+.1*hache(k, 9))
        b.toron([(x+dx*.3, cy-60, e), (x*.55+cx*.45+vrille*.3, cy-H*.52, e*.86), (x*.6+cx*.4+vrille*.8, cy-H*.86, e*.82), (cx+o*R*1.1+vrille*.3, cy-H*1.22, e*.55)], z-8, z-16)
    for P, z in racines: b.toron([(cx+x, cy+y, r) for x, y, r in P], z, z-22)
    for P, z, *q in branches: b.toron([(cx+x, cy-y, r) for x, y, r in P], z)
    return b
def terre_(w, h):
    """la terre battue des chemins (`sols`)"""
    import sols as SO; q = np.array(SO.matiere('chemin'))[..., :3]; return q[np.arange(h)[:, None] % q.shape[0], np.arange(w)[None] % q.shape[1]]
DEDANS = gam('140a06 26140a 3a2010 54301a 74462a')
def creux_(im, cx, sol, l, h, tons=ECORCE):
    """l'entrée du tronc, entre les deux racines de devant : un bourrelet d'écorce autour ; dedans, le bois creusé en longues fibres, plus clair à gauche où le jour entre, plus sombre en haut ; par terre, de la terre battue et quelques copeaux"""
    a = np.array(im); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; v = (sol-Y)/h; d = X-cx-5*np.sin(np.clip(v, 0, 1)*3); L = l*np.sqrt(np.clip(1-np.clip(v, 0, 1)**2.6, 0, 1)); m = (v >= 0) & (v < 1) & (np.abs(d) < L); e = m.copy()
    for _ in range(5): e |= decale(e, 1, 0, False) | decale(e, -1, 0, False) | decale(e, 0, 1, False) | decale(e, 0, -1, False)
    e &= ~m & (v >= 0); f = (np.floor((Y+X*.6)/7).astype(int)+np.where(X > cx, 3, 0)) % 5; a[e, :3] = np.array(tons)[np.where(d > 0, np.where(f == 0, 2, np.where(f == 3, 4, 3)), np.where(f == 0, 1, 2))][e][:, :3]
    u = d/np.maximum(L, 1); w = (d+1.6*np.sin(Y/11.))/5.2; fib = np.floor(w).astype(int); q = hache(fib+20, np.floor((Y+hache(fib+20, 3)*40)/26).astype(int), 4); j = w-fib < .2      # de longues fibres de cinq pixels, comme l'écorce (`Bois`)
    T = np.where(u < -.66, 3, np.where(u < -.25, 2, np.where(u < .6, 1, 2)))+(q > .74)-(v > .66+.2*hache(fib+9, 1))-j; T = np.clip(T, 0, 4); a[m, :3] = np.array(DEDANS)[T][m][:, :3]
    a[m, 3] = 255; s = m & (v < .2-.05*u*u*2); a[s, :3] = (terre_(a.shape[1], a.shape[0])[s]*np.where(v > .1, .42, np.where(v > .05, .54, .67))[..., None][s]).astype(np.uint8); z = m & ~s & decale(s, 0, -1, False); a[z, :3] = DEDANS[0][:3]
    b = e & (decale(m, 1, 0, False) | decale(m, -1, 0, False) | decale(m, 0, 1, False)); a[b, :3] = 0; return Image.fromarray(a)
def colle_(I, im, cx, cy, x, y): I.alpha_composite(im, (max(0, x-cx), max(0, y-cy)), (max(0, cx-x), max(0, cy-y))) if x-cx < I.width and y-cy < I.height else None
def pt_(a, x, y, c):
    if 0 <= x < a.width and 0 <= y < a.height: a.putpixel((x, y), (*c[:3], 255))
def epee(I, x, y, herbe=True, plus=0):
    """une épée de la guerre, plantée là : la vieille épée rouillée de `denrees` (son contour, sa taille), la pointe dans la terre"""
    import denrees as DN; T = {**dict(zip('ABCDE', DN.FER[1:])), **dict(zip('abR', (*DN.ROUILLE[1:3], DN.ROUILLE[2])))}; G = DN.EPEE[:17]; G = G[:8]+(DN.EPEE[8:10]*9)[:plus]+G[8:]
    for j, l in enumerate(G): [pt_(I, x-4+i, y-len(G)+1+j, N if c == 'k' else T[c]) for i, c in enumerate(l) if c != '.']
    for i, h in () if not herbe else ((-4, 3), (-3, 5), (-2, 2), (2, 4), (3, 2), (5, 3)): [pt_(I, x+i, y+1-k, c_) for k, c_ in zip(range(h), gam('16351c 285c2a 459038 86c050'))]
# ─── l'arbre géant ───
CX, CY = 450, 640      # son pied sur sa toile (900 × 780)
BRANCHES = [([(-6, 150, 32), (-70, 262, 27), (-150, 318, 20), (-236, 352, 9)], 8), ([(12, 150, 32), (78, 256, 27), (160, 318, 20), (250, 348, 9)], 4), ([(-4, 190, 30), (-44, 320, 22), (-92, 430, 10)], 20), ([(8, 190, 30), (52, 316, 22), (100, 440, 10)], 18), ([(-104, 290, 15), (-120, 360, 11), (-160, 430, 5)], 6), ([(112, 288, 15), (140, 360, 11), (190, 420, 5)], 6), ([(0, 220, 30), (6, 360, 20), (0, 500, 8)], 10)]
COURONNE = [(x, round(y*.9+20), a, b) for x, y, a, b in ((0, 560, 150, 60), (-130, 512, 130, 56), (142, 518, 130, 56), (-236, 440, 110, 52), (248, 444, 110, 52), (0, 470, 190, 62), (-130, 420, 130, 50), (136, 420, 130, 50), (-290, 372, 84, 40), (302, 378, 84, 40), (-200, 352, 90, 36), (206, 354, 90, 36), (0, 400, 120, 40), (-84, 352, 66, 26), (92, 352, 66, 26))]
def feuilles(s, L, g=3, r0=(30, 15), **k): x0, y0 = s.o; return couronne(s.im.width, s.im.height, masses([(CX+x-x0, CY-y-y0, a, b, *j) for x, y, a, b, *j in L], g, r0), vol=(CX-x0, CY-450-y0, 380, 190), g=g, **k)
def grand(s, racines=(), branches=BRANCHES, feuilles_=COURONNE, fond=True, brule=None, creux=True, devant=None, R=62):
    """l'arbre entier, posé à son pied ; devant : ce qui se glisse entre le tronc et la couronne"""
    x0, y0 = s.o; w, h = s.im.size; b = tronc(CX-x0, CY-y0, w, h, list(racines), branches, R=R); t = b.rend(brule=brule)
    if creux: t = creux_(t, CX-x0+4, CY-y0+28, 24, 80)
    f = feuilles(s, feuilles_); i = Image.new('RGBA', (w, h))
    if fond: d = feuilles(s, [(x, y-34, a*.86, b_*.9, -.9) for x, y, a, b_, *_ in feuilles_ if y < 480], 8, tons=[*A.interne(A.VERT), A.VERT[1]]); i.alpha_composite(d)
    i.alpha_composite(assombrit(t, f)); i.alpha_composite(f); devant and devant(i); s.met(CY+14, lambda I: I.alpha_composite(i)); return b
class Toile:
    def __init__(s, w, h): s.o = 0, 0; s.im = Image.new('RGBA', (w, h)); s.L = []
    def met(s, y, f): s.L.append(f)
@functools.lru_cache(None)
def geant():
    """l'arbre géant : plus haut que l'écran, un tronc de neuf torons, creux au pied"""
    s = Toile(900, 780); grand(s, PIEDS); [f(s.im) for f in s.L]; a = np.array(s.im); m = a[..., 3] == 255; o = np.zeros_like(m)      # l'ombre des racines, collée à elles ; de la terre devant l'entrée ; l'herbe qui les borde
    for k in range(1, 7): o |= decale(m, -k, k//2, False)
    yy, xx = np.mgrid[:780, :900]; o &= ~m & (yy > CY-60) & ~((np.abs(xx-CX-4) < 46) & (yy > CY-8) & (yy < CY+72)); a[o] = (0, 0, 0, 110); im = Image.fromarray(a); g = Image.new('RGBA', im.size); Y, X = np.mgrid[:780, :900]; q = np.hypot((X-CX-4)/46, np.maximum(Y-CY-36, 0)/34+(Y < CY-6)*9)+(hache(X//5, Y//3, 5)-.5)*.16; b = np.array(g); b[q < 1, :3] = (terre_(900, 780)*np.where(Y < CY+20, .42, np.where(Y < CY+24, .54, .67))[..., None])[q < 1]; b[q < 1, 3] = 255; g = Image.fromarray(b.astype(np.uint8)); g.alpha_composite(im); im = g
    for x0, x1, y, k in ((-250, -190, 42, 1), (-170, -100, 22, 2), (-60, -38, 62, 3), (-128, -90, 60, 4), (40, 62, 64, 5), (104, 170, 20, 6), (100, 140, 70, 7), (-160, -130, 104, 8), (196, 240, 42, 9)): im = herbes_(im, CX+x0, CX+x1, CY+y, k, 15, m)
    return im, CX, CY
@functools.lru_cache(None)
def ombre_():
    """l'ombre de sa couronne au sol, au bord de feuilles"""
    m = np.array(couronne(900, 400, [(390, 200, 300, 120), (210, 190, 120, 70), (600, 190, 150, 90)]))[..., 3] > 0; a = np.zeros((400, 900, 4), np.uint8); a[m] = (0, 0, 0, 84); return Image.fromarray(a), 450, 180
# ─── chaque ruine ───
def profil(*P): X, H = zip(*P); return lambda u: float(np.interp(u, X, H))
bo = lambda x, y, l, c=1, m=None: lambda im, ox, oy: poutre_(im, ox, oy, x, x+l, y, c, m)
def ta(x, y, pays, forme='petit', g=1, s=1, pierre=True):
    """l'éboulis devant un mur crevé : ses pierres, les tuiles du royaume, des éclats de bois"""
    L = [(PIERRE, 13, 9, 5), (MOELLON, 10, 8, 5), (PIERRE, 9, 8, 4)]+([(FA.couvert(pays)['toit'], 12, 8, 2)]*2 if pays else [])+[(VIEUX_BOIS, 17, 4, 2)]; n, w = dict(grand=(17, 46), petit=(12, 36), bas=(9, 32))[forme]; return lambda im, ox, oy: eboule_(im, ox+x, oy+y-3, L, n, w, g, s)
def he(x0, x1, g=1):
    def f(im, ox, oy, b=None):
        m = np.zeros((im.height, im.width), bool)
        if b and b[2]: m[:, round(ox+b[0]-b[1]/2-10):round(ox+b[0]+b[1]/2+10)] = True      # rien ne pousse sur le seuil
        im.paste(herbes_(im, ox+x0, ox+x1, oy+1, g, 13, m))
    f.herbe = True; return f
def sol_(pays, *Q):
    """ce qui est tombé dedans, sur le plancher : (x, y, 't'uile du toit ou 'p'ierre du mur, longueur, angle)"""
    def f(im, ox, oy):
        for k, (x, y, c, l, an) in enumerate(sorted(Q, key=lambda q: q[1])): bloc_(im, ox+x, oy+y, FA.couvert(pays)['toit'] if c == 't' else PIERRE, l, l*.7, 2 if c == 't' else 4, an, k*3+l)
    return f
def foyer_(x, y, z1, pays, w=14):
    """la cheminée d'une maison : son âtre de pierre au pied (celui de la forge, en petit), le conduit de briques dessus"""
    return cheminee(x, y-5, 0, z1, pays, w=w)+[pave(x-13, x+13, y-14, y, 0, 26, PIERRE, 'maconne', h=7, l=11, g=groupe(), dt=1), pave(x-15, x+15, y-15, y+1.6, 26, 30, PIERRE, 'maconne', h=5, l=13, g=groupe(), dt=1), pave(x-7.5, x+7.5, y, y+.6, 4, 20, NOIR, 'maconne', h=5, l=8, g=groupe(), dt=1)]
def ours():
    """la maison de l'ours : pierre et lauze, le toit crevé à droite"""
    w = 60; return maison_ruinee('montagnes', w, 64, prof=profil((-70, 200), (-22, 200), (-20, 110), (-8, 94), (0, 74), (8, 44), (22, 20), (44, 12), (w, 34)), fond=profil((-w, 42), (14, 42), (20, 36), (34, 34), (36, 28), (46, 28), (48, 40), (w, 42)), g=3, trous=((-48, 84, 17, 15),), noir=(-9,),
        dedans=lambda: ME.tonneau(42, -46)+ME.caisse(17, -48), debris=[bo(4, -30, 30, 1), sol_('montagnes', (44, -26, 'p', 10, .4), (38, -37, 't', 10, -.3))], devant=[he(-w, w, 3), ta(36, 12, 'montagnes', 'grand', 7, 1)])
def renard():
    """la maison du renard : torchis et pans de bois, les tuiles de terre cuite ; l'autre moitié s'est effondrée, la cheminée tient encore"""
    w = 62; return maison_ruinee('plaines', w, 64, stade=1, prof=profil((-70, 34), (-50, 26), (-30, 10), (-8, 16), (0, 40), (4, 66), (12, 84), (20, 108), (22, 200), (80, 200)), fond=profil((-w, 40), (-40, 42), (-10, 34), (20, 42), (w, 42)), porte_=1, g=5, trous=((38, 88, 18, 14),),
        chem=foyer_(-40, -42, 92, 'plaines'), dedans=lambda: ME.table(-20, 8, -30)+ME.tabouret(-44, -24), debris=[sol_('plaines', (-27, -25, 't', 10, .5),)], devant=[he(-w, w, 6), ta(-34, 12, 'plaines', 'grand', 3, -1)])
def vison():
    """la maison du vison : des planches et des bardeaux gris, l'avant ouvert"""
    w = 60; return maison_ruinee('port', w, 64, stade=1, prof=profil((-70, 200), (-28, 200), (-26, 112), (-14, 92), (-6, 62), (0, 40), (8, 14), (30, 8), (42, 20), (w, 38)), fond=profil((-w, 42), (4, 42), (20, 37), (30, 32), (w, 30)), g=8, trous=((-52, 76, 16, 15),),
        dedans=lambda: ME.planches(8, -52, 3, 34)+ME.tonneau_couche(24, 48, -40, 9), debris=[bo(6, -24, 28, 1), sol_('port', (38, -31, 't', 9, .5))], devant=[he(-w, w, 9), ta(28, 12, 'port', 'petit', 9, 1)])
def forge():
    """la forge où l'on fondit les trois trésors : celle de l'outilleur (`village.outilleur`), son toit tombé ; la grosse cheminée et l'enclume sont restées"""
    w, h, D = 66, 44, 60; x = w-30; q = groupe(); L = murs(-w, w, h, D, 'hors', 2, sauf=[(-w+24, 9), (x, 20)])+toit(-w, w, D, h, 'hors', stade=2)+baie_(-w+24)
    foyer = cheminee(x, -36, 0, 128, 'plaines', 2, w=30)+[pave(x-20, x+20, -54, -28, 0, 34, PIERRE, 'maconne', h=8, l=13, g=q, dt=1), pave(x-22, x+22, -55, -26, 34, 38, PIERRE, 'maconne', h=8, l=16, g=groupe(), dt=1), pave(x-11, x+11, -28, -27.4, 8, 26, NOIR, 'maconne', h=5, l=9, g=groupe(), dt=1)]
    return maison_ruinee('hors', w, D, h, prof=profil((-80, 200), (-38, 200), (-36, 104), (-26, 92), (-18, 70), (-8, 42), (2, 20), (16, 8), (54, 6), (w, 28)), fond=profil((-w, 44), (0, 44), (20, 30), (w, 40)), plein=L, baie=(-w+24, 18, 31), chem=foyer, g=4, trous=((-58, 84, 17, 15),), dedans=lambda: ME.enclume(x-2, -8)+ME.caisse(-3, -40, 'pierre'), debris=[sol_('hors', (8, -23, 't', 10, .4),)], devant=[he(-w, w, 4), ta(0, 12, 'hors', 'petit', 5, 1)])
def remise():
    """une petite grange de planches, sous l'arbre : le pignon tient, un pan du toit est tombé (`village.grange`)"""
    FA.USAGE.append('recolte'); w, h, D = 38, 36, 52; L = murs(-w, w, h, D, 'plaines', 1, sauf=[(0, 14)])+pignon(-w, w, D, h, 'plaines', stade=1)+[pave(-13, 13, 0, .8, 0, 32, NOIR, 'uni', g=groupe(), dt=-1)]+[pave(a, a+3, 0, 3, 0, 34, FONCE, axe='z', g=groupe(), dt=1) for a in (-16, 13)]+[pave(-17, 17, 0, 4, 32, 36, FONCE, g=groupe(), dt=1)]
    i = maison_ruinee('plaines', w, D, h, stade=1, prof=profil((-60, 200), (10, 200), (11, 118), (17, 100), (20, 62), (26, 36), (w, 30)), fond=profil((-w, 36), (w, 36)), plein=L, baie=(0, 26, 32), dedans=lambda: ME.tonneau(28, -24), debris=[], devant=[he(-w, w, 8), ta(28, 11, 'plaines', 'bas', 6, 1)], g=6); FA.USAGE.pop(); return i
def tour_cassee():
    """la tour du hameau : celle de la caserne (`village.caserne`), un coin tombé ; elle guettait la mer"""
    w, h, D = 27, 136, 44; L = tour_(-w, w, -D, 0, h, 2, socle=False)+[pave(-w-1, w+1, -3, 1.6, 0, 10, PIERRE, 'maconne', h=10, l=18, g=groupe(), dt=1)]+baie_(0)+[pave(-3.4, 3.4, 0, 1.4, z-2, z+15, PIERRE, 'uni', g=groupe(), dt=2) for z in (58,)]+[pave(-1.2, 1.2, 0, 1.8, z, z+13, NOIR, 'uni', g=groupe(), dt=-2) for z in (58,)]
    return maison_ruinee('hors', w, D, h, prof=profil((-w, 128), (-14, 128), (-12, 120), (0, 112), (8, 96), (w, 80)), fond=profil((-w, 136), (0, 136), (12, 112), (w, 96)), plein=L, baie=(0, 18, 31), creux=((0, 58, 2, 13),), debris=[], devant=[he(-w, w, 2), ta(29, 10, None, 'petit', 4, 1)], g=7, H=290, W=180)
def h1():
    w = 52; return maison_ruinee('port', w, 58, prof=profil((-70, 200), (-18, 200), (-16, 104), (-4, 84), (4, 62), (10, 42), (24, 22), (w, 30)), fond=profil((-w, 42), (w, 42)), g=11, trous=((-42, 78, 16, 14),), dedans=lambda: ME.tonneau(33, -38), debris=[sol_('port', (22, -35, 't', 10, .4))], devant=[he(-w, w, 5), ta(26, 12, 'port', 'petit', 2, 1)])
def h2():
    """il n'en reste presque que les murs"""
    w = 48; return maison_ruinee('port', w, 58, stade=2, prof=profil((-60, 42), (-44, 40), (-20, 46), (0, 30), (16, 12), (30, 10), (w, 26)), fond=profil((-w, 42), (-12, 42), (8, 36), (26, 30), (w, 28)), g=13, noir=(), dedans=lambda: ME.caisse(-30, -42)+ME.tonneau_couche(16, 38, -40, 8), debris=[bo(-18, -32, 30, 1), sol_('port', (28, -22, 'p', 11, .4), (16, -17, 't', 10, -.5), (34, -32, 't', 9, .2), (2, -22, 'p', 9, -.2))], devant=[he(-w, w, 7), ta(20, 12, None, 'petit', 3, 1)])
def h3():
    w = 50; return maison_ruinee('port', w, 58, stade=1, prof=profil((-60, 30), (-36, 12), (-12, 16), (-2, 42), (2, 66), (10, 88), (16, 104), (18, 200), (70, 200)), fond=profil((-w, 36), (-20, 42), (w, 42)), porte_=1, g=12, chem=foyer_(-28, -38, 84, 'port'), dedans=lambda: ME.tabouret(-4, -30), debris=[bo(-38, -20, 26, 1), sol_('port', (-9, -27, 't', 10, .4))], devant=[he(-w, w, 11), ta(-28, 12, 'port', 'bas', 8, -1)])
def chapelle():
    """la chapelle effondrée : la nef sous son pignon de pierre, sa rosace vide, le toit crevé ; son clocher (la tour de la caserne) a perdu le haut, et sa cloche"""
    w, h, D = 56, 74, 104; q = groupe(); L = murs(-w, w, h, D, 'hors', 2, sauf=[(0, 14)])+pignon(-w, w, D, h, 'hors', stade=2)+baie_(0, 2, 26, 40)
    L += vide_(-36, 20, 6, 24)+vide_(36, 20, 6, 24)
    v = 25; T = tour_(-v, v, -46, 0, 176, 2, socle=False)+[pave(-v-1, v+1, -3, 1, 0, 10, PIERRE, 'maconne', h=10, l=18, g=groupe(), dt=1)]+[pave(-8, 8, 0, 1, 124, 148, PIERRE, 'uni', g=q, dt=2), pave(-5, 5, 0, 1.6, 126, 145, NOIR, 'uni', g=groupe(), dt=-2)]+[pave(-v-1, v+1, -1, 1.6, z, z+4, PIERRE, 'maconne', h=4, l=14, g=groupe(), dt=1) for z in (58, 112)]
    clocher = maison_ruinee('hors', v, 46, 176, prof=profil((-v, 168), (-10, 168), (-8, 160), (8, 152), (v, 160)), fond=profil((-v, 168), (-12, 168), (-4, 160), (10, 150), (v, 146)), plein=T, baie=(0, 0, 0), creux=((0, 126, 5, 19),), g=2, H=300, W=160)[0]
    def rosace(im, ox, oy):
        for y in range(-15, 16):
            for x in range(-15, 16):
                d = math.hypot(x, y)
                if d < 14.6: pt_(im, ox+x, oy-98+y, N if d > 13.6 else PIERRE[3 if x+y < 4 else 2] if d > 10.6 else N if d > 9.6 else PIERRE[2] if min(abs(x), abs(y)) < 1 or d < 2.4 else CREUX['pierre'][3] if math.hypot(x-2, y+1) > 9.4 else CREUX['bois'][0 if y < -6 or (x+20) % 5 == 0 else 1+(hache((x+20)//5, 2) > .5)+(y > 3)])
    return maison_ruinee('hors', w, D, h, prof=profil((-110, 400), (20, 400), (21, 206), (27, 190), (29, 140), (34, 120), (36, 74), (46, 50), (w, 44)), fond=profil((-w, 74), (10, 74), (30, 60), (w, 74)), plein=L, baie=(0, 26, 40), creux=((-36, 20, 6, 24), (36, 20, 6, 24)), debris=[sol_('hors', (43, -74, 't', 8, -.3), (44, -93, 'p', 8, .1))], devant=[rosace, lambda im, ox, oy: im.alpha_composite(clocher, (ox-76-80, oy+8-256)), he(-102, w, 3), ta(44, 14, 'hors', 'grand', 4, 1), ta(-60, 20, None, 'petit', 3, -1)], g=9, H=340, W=300)
RUINES = dict(chapelle=chapelle, ours=ours, renard=renard, vison=vison, forge=forge, remise=remise, tour=tour_cassee, h1=h1, h2=h2, h3=h3)
def puits():
    """le puits du village : celui de la réserve, tel quel"""
    import dehors as DE; return DE.puits(1, 'plaines')
# ─── à sa place sur l'île (`monde.py` l'appelle) ───
@functools.lru_cache(None)
def piece(n): return puits() if n == 'puits' else autel() if n == 'autel' else RUINES[n]()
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
def autel():
    """l'autel des épées : deux marches et une table de pierre (les pierres des murs, `facades`), l'épée du chef plantée dessus, celles des soldats autour"""
    q = lambda *b, **k: pave(*b, PIERRE, 'maconne', g=groupe(), **k)
    i, ox, oy = rends([q(-34, 34, -24, 0, 0, 5, h=5, l=15, dt=0), q(-26, 26, -21, -5, 5, 10, h=5, l=13, dt=1), q(-16, 16, -18, -9, 10, 28, h=6, l=11, dt=2), q(-20, 20, -19, -7, 28, 33, h=5, l=14, dt=2)], W=170, H=130, bas=40)
    for x, z, k in ((-12, 46, 0), (12, 46, 0), (0, 43, 9)): epee(i, ox+x, oy-z+1, herbe=False, plus=k); [pt_(i, ox+x+u, oy-z+2, N if abs(u) < 2 else PIERRE[1]) for u in range(-2, 3)]      # la fente où elle est enfoncée
    i = herbes_(i, ox-36, ox+36, oy+1, 5)
    for x, y in ((-43, -16), (47, -11), (-54, 3), (-40, 14)): epee(i, ox+x, oy+y)
    for k, (x, y) in enumerate(((-19, 9), (22, 7), (38, 10))): bloc_(i, ox+x, oy+y, PIERRE, 8+k, 6, 3, k*1.1+.4, k+2)
    return i, ox, oy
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
        vide(u-l-26, v-(170 if n == 'chapelle' else 120), u+l+26, v+160)
    u, v = Q(64.2, 37.9)
    for k in range(7):      # l'allée de la chapelle : de la porte au sentier, deux dalles de front, quelques-unes manquent
        for q in (0, 1):
            if hache(k, q, 6) > .24: s.mets(-8000, lambda I, k=k, q=q: vieille_dalle(I, u-19+q*20, v+8+k*13, 18, 11, k*2+q))
    cloche(s, 62.92, 37.92); bords(s, 60, 35.6, 69, 46.6)      # la cloche tombée du clocher (validée)
    a, b = Q(64.8, 42.88); p = piece('autel'); s.image(p[0], a, b, *p[1:]); vide(a-80, b-60, a+80, b+80)
    a, b = Q(65.42, 42.2); p = piece('puits'); s.image(p[0], a, b, *p[1:]); vide(a-70, b-60, a+70, b+70)      # rien contre le puits
    for a, b, t in ((66.1, 37.6, 0), (62.75, 42.95, 0)): a, b = Q(a, b); s.mets(b, lambda I, a=a, b=b: epee(I, a, b)); vide(a-16, b-30, a+16, b+10)
if __name__ == '__main__':      # les pièces seules, sur de l'herbe
    o = Image.new('RGBA', (1500, 1160), (40, 94, 34, 255)); colle_(o, *geant(), 480, 660)
    for n, x, y in (('chapelle', 1180, 380), ('ours', 1060, 760), ('renard', 1330, 760), ('vison', 1060, 1080), ('forge', 1330, 1080)): colle_(o, *piece(n), x, y)
    o.convert('RGB').save(sys.argv[1])
