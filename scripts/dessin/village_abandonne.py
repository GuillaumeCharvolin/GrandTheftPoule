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
VIEUX_BOIS = gam_('1c120a 38230f 573819 755026 916a38')      # le bois des maisons du jeu, grisé par les années
def coupe_(im, ox, oy, prof, garde=(), dessus=None, mur=0, g=1, large=None):
    """ne garde d'une façade que ce qui est sous le profil cassé prof(x) ; garde : des morceaux qui restent entiers (x0, x1) ; là où c'est le mur qui est cassé, on voit son épaisseur (dessus : ses tons) ; un seul trait noir tout autour"""
    a = np.array(im); h, w = a.shape[:2]; o = (a[..., 3] > 0) & (a[..., 3] < 255); p = np.full(w, 999); u = -ox; k = 0; X = []
    while u < w-ox:
        l = 5+int(hache(k, g)*6); q = round(prof(u+l/2)+(hache(k, g, 5)-.5)*5); p[max(0, u+ox):max(0, u+l+ox)] = q; X.append(u+ox); u += l; k += 1
    for c, d in garde: p[c+ox:d+ox] = 999
    if large: q = np.abs(np.arange(w)-ox) > large; p[q & (p < mur+14)] = -99      # le bord du toit ne reste pas en l'air
    Y = oy-np.arange(h)[:, None]; coupe = (a[..., 3] == 255) & (Y > p[None]); a[coupe | o & (Y > np.maximum(0, p)[None])] = 0
    if dessus is not None:
        for x in range(w):
            if p[x] >= mur or p[x] <= 0: continue
            y = oy-p[x]
            if 4 <= y < h-2 and a[y+2, x, 3] == 255:
                t = dessus[2 if x not in X else 0]
                for j in range(4): a[y-j, x] = (*(dessus[3] if j == 3 else t)[:3], 255)
                a[min(h-1, y+1), x, :3] = dessus[0][:3]
    m = a[..., 3] == 255; noir = m & (a[..., :3].sum(-1) == 0); b = ~m & (decale(m & ~noir, 1, 0) | decale(m & ~noir, -1, 0) | decale(m & ~noir, 0, 1) | decale(m & ~noir, 0, -1)); a[b] = N
    return Image.fromarray(a)
def cerne_(im):
    """un trait noir autour de ce qui n'en a pas"""
    a = np.array(im); m = (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0); b = ~m & (decale(m, 1, 0) | decale(m, -1, 0) | decale(m, 0, 1) | decale(m, 0, -1)); a[b] = N; return Image.fromarray(a)
def simple_(im, long=5):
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
                pt_(im, ox+x+i, oy-z+j, N if bord or (i == 5 and j < 5 and hache(x, z) < .5) else VIEUX_BOIS[3 if j % 6 == 1 else 2] if j % 6 in (1, 2) else VIEUX_BOIS[2] if i % 11 == 6 else VIEUX_BOIS[0])
def tuiles_(im, x, y, P, n, l, g=1):
    """les tuiles du toit, tombées par terre : chacune a son ton, aucune ne se touche"""
    T = P['toit']; r = random.Random(g); Q = []
    for _ in range(300):
        if len(Q) == n: break
        w, h = r.choice(((6, 4), (7, 4), (5, 5), (8, 4))); a, b = round(x+max(-1, min(1, r.gauss(0, .5)))*l), y+r.randint(-4, 6)
        if all(a > u+m+1 or u > a+w+1 or b-h-1 > v or v-o-1 > b for u, v, m, o in Q): Q.append((a, b, w, h))
    for k, (a, b, w, h) in enumerate(sorted(Q, key=lambda q: q[1])):
        for j in range(-1, h+1):
            for i in range(-1, w+1):
                if (i in (-1, w)) and (j in (-1, h)): continue
                pt_(im, a+i, b-j, N if i in (-1, w) or j in (-1, h) else T[min(4, (4 if j == h-1 else 1 if j == 0 or i == 0 else 3 if i == w-1 else 2)-(k % 3 == 0)+0)])
def bout(im, x, y, l, g=0, m=None):
    """une poutre couchée par terre, comme celles du chantier (`chantiers.poutre`) : un bout coupé net, l'autre cassé en escalier"""
    T = m or VIEUX_BOIS; h = 7; D = {}
    for i in range(l):
        d = (i-(l-5) if g % 2 == 0 else 4-i)
        for j in range(h):
            if d >= 0 and (1, 4, 2, 0, 3, 5, 1)[(j+g) % 7] < d: continue
            D[x+i, y-j] = T[4 if j == h-1 else 1 if j == 0 else 2 if (i*3+j*7+g*5) % 23 < 7 else 3]
    s = l-1 if g % 2 else 0      # le bout coupé : le bois clair
    for j in range(h): D[x+s, y-j] = T[4]
    [pt_(im, a+c, b+d, N) for a, b in D for c, d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (a+c, b+d) not in D]; [pt_(im, a, b, c) for (a, b), c in D.items()]
def maison_ruinee(pays, w=52, D=50, h=42, stade=2, prof=None, fond=None, garde=(), porte_=-1, ouvert=None, dedans=None, chev=(), chem=None, g=1, plein=None, noir=(), debris=(), W=None, trous=(), H=230, devant=(), faitage=None):
    """une maison du jeu après la guerre : sa façade et son toit crevés selon prof, et dessous son plancher, son mur du fond, ses chevrons, ce qui y est resté"""
    P = FA.couvert(pays); W = W or 2*w+100; kw = dict(W=W, H=H, bas=44)
    q = groupe(); fm, ft = (MOELLON, dict(t='maconne', h=8, l=17)) if stade == 2 else (PLANCHE, dict(t='bois', lame=5, long=46)) if pays == 'port' else (CREPI, dict(t='crepi'))
    base = rends([pave(-w, w, -D, 0, 0, 2, VIEUX_BOIS, 'bois', lame=5, g=groupe(), dt=0), pave(-w, w, -D, -D+5, 0, h, fm, g=q, dt=0, graine=9, **ft), pave(-w, -w+5, -D+5, 0, 0, 9, PIERRE, 'maconne', h=9, l=12, g=q, dt=1), pave(w-5, w, -D+5, 0, 0, 9, PIERRE, 'maconne', h=9, l=12, g=q, dt=1), pave(-w, w, -2, 0, 0, 7, PIERRE, 'maconne', h=7, l=16, g=groupe(), dt=1)], **kw)
    i, ox, oy = base; a = np.array(i); f = fond or (lambda u: h)      # le mur du fond, cassé lui aussi
    sol_z = oy+(-D+5); mur_ = Image.fromarray(a.copy()); b = a.copy(); b[:sol_z] = 0; a2 = a.copy(); a2[sol_z:] = 0; fond_ = coupe_(Image.fromarray(a2), ox, sol_z, f, dessus=PIERRE if stade > 1 else VIEUX_BOIS, mur=h-2, g=g+3); s = Image.fromarray(b)
    im = Image.new('RGBA', i.size); im.alpha_composite(s); im.alpha_composite(fond_); z = np.array(im)
    k = (z[..., 3] == 255) & (np.mgrid[:H, :W][0] >= sol_z) & (np.mgrid[:H, :W][0] < sol_z+6); z[k, :3] = (z[k, :3]*.6).astype(np.uint8); im = Image.fromarray(z)
    if chem: c = rends(chem, **kw)[0]; im.alpha_composite(c)
    if dedans:
        c = rends(dedans(), **kw)[0]; im.alpha_composite(c)
    [f(im, ox, oy) for f in debris]
    if chev: im.alpha_composite(cerne_(rends(chevrons_(chev, h, D), **kw)[0]))
    if faitage: x0, x1, c = faitage; bout(im, ox+x0, oy-round(h+D+3), x1-x0, c)
    if plein is None:
        d = porte_*(w-19); plein = murs(-w, w, h, D, pays, stade, sauf=[(d, 9)])+toit(-w, w, D, h, pays, stade=stade)+porte(d, stade=stade)+[x for c in noir for x in vide_(c)]
    F = rends(plein, **kw)[0]; F = coupe_(F, ox, oy, prof, garde, PIERRE if stade > 1 else VIEUX_BOIS, h, g, w+2 if H == 230 else None); troue_(F, ox, oy, trous)
    im.alpha_composite(F); im = simple_(im); [f(im, ox, oy) for f in devant]; return im, ox, oy
def vide_(x, z=17, l=7, h=15):
    """une fenêtre sans vitre, comme sur le chantier : son cadre, le noir dedans"""
    g = groupe(); return [pave(x-l, x+l, 0, .6, z, z+h, NOIR, 'uni', g=groupe(), dt=0)]+[pave(x-l-2, x+l+2, 0, 3, a, a+3, VIEUX_BOIS, g=g, dt=1) for a in (z-3, z+h)]+[pave(x+a, x+a+3, 0, 3, z, z+h, VIEUX_BOIS, axe='z', g=g, dt=1) for a in (-l-3, l)]
def chevrons_(X, h, D):
    """les chevrons qui restent (`chantier.chevrons`) : (x, longueur) ; 1 : il monte jusqu'au faîte, moins : il est cassé"""
    from volumes import taille; L = []; c = h+4
    for x, l in X: L.append(taille([(0, 1, 1, c+2.4), (0, -1, -1, -c+1), (1, 0, 0, x+1.9), (-1, 0, 0, -x+1.9), (0, 1, 0, 4), (0, -1, 0, D/2*l)], VIEUX_BOIS, 'uni', groupe(), dt=1))
    return L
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
def epee(I, x, y):
    """une épée de la guerre, plantée là : la vieille épée rouillée de `denrees` (son contour, sa taille), la pointe dans la terre"""
    import denrees as DN; T = {**dict(zip('ABCDE', DN.FER[1:])), **dict(zip('abR', (*DN.ROUILLE[1:3], DN.ROUILLE[2])))}; G = DN.EPEE[:17]
    for j, l in enumerate(G): [pt_(I, x-4+i, y-len(G)+1+j, N if c == 'k' else T[c]) for i, c in enumerate(l) if c != '.']
    for i, h in ((-4, 3), (-3, 5), (-2, 2), (2, 4), (3, 2), (5, 3)): [pt_(I, x+i, y+1-k, c_) for k, c_ in zip(range(h), gam('16351c 285c2a 459038 86c050'))]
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
    yy, xx = np.mgrid[:780, :900]; o &= ~m & (yy > CY-60) & ~((np.abs(xx-CX-4) < 26) & (yy > CY+18) & (yy < CY+46)); a[o] = (0, 0, 0, 110); im = Image.fromarray(a); g = Image.new('RGBA', im.size); Y, X = np.mgrid[:780, :900]; q = np.hypot((X-CX-4)/40, (Y-CY-44)/26)+(hache(X//5, Y//3, 5)-.5)*.16; b = np.array(g); b[q < 1, :3] = terre_(900, 780)[q < 1]*.67; b[q < 1, 3] = 255; g = Image.fromarray(b.astype(np.uint8)); g.alpha_composite(im); im = g
    for x0, x1, y, k in ((-250, -190, 42, 1), (-170, -100, 22, 2), (-60, -38, 62, 3), (-128, -90, 60, 4), (40, 62, 64, 5), (104, 170, 20, 6), (100, 140, 70, 7), (-160, -130, 104, 8), (196, 240, 42, 9)): im = herbes_(im, CX+x0, CX+x1, CY+y, k, 15, m)
    return im, CX, CY
@functools.lru_cache(None)
def ombre_():
    """l'ombre de sa couronne au sol, au bord de feuilles"""
    m = np.array(couronne(900, 400, [(390, 200, 300, 120), (210, 190, 120, 70), (600, 190, 150, 90)]))[..., 3] > 0; a = np.zeros((400, 900, 4), np.uint8); a[m] = (0, 0, 0, 84); return Image.fromarray(a), 450, 180
# ─── chaque ruine ───
def profil(*P): X, H = zip(*P); return lambda u: float(np.interp(u, X, H))
bo = lambda x, y, l, g=0: lambda im, ox, oy: bout(im, ox+x, oy+y, l, g)
tu = lambda x, y, pays, n, l, g=1: lambda im, ox, oy: tuiles_(im, ox+x, oy+y, FA.couvert(pays), n, l, g)
pi = lambda x, y, n, l, g=1: lambda im, ox, oy: tuiles_(im, ox+x, oy+y, dict(toit=PIERRE), n, l, g)
def he(x0, x1, g=1):
    def f(im, ox, oy): im.paste(herbes_(im, ox+x0, ox+x1, oy+1, g))
    return f
def ours():
    """la maison de l'ours : pierre et lauze, le toit crevé à droite"""
    w = 60; return maison_ruinee('montagnes', w, 64, prof=profil((-70, 200), (-22, 200), (-20, 110), (-8, 94), (0, 74), (8, 44), (22, 20), (44, 12), (w, 34)), fond=profil((-w, 42), (6, 42), (24, 30), (44, 40), (w, 42)), chev=((-3, .9), (9, .45)), faitage=(-30, 4, 0), g=3, trous=((-48, 84, 17, 15),), noir=(-14,),
        dedans=lambda: ME.tonneau(47, -42)+ME.caisse(24, -46), debris=[bo(8, -21, 42, 0)], devant=[tu(36, 12, 'montagnes', 9, 24, 7), he(-w, w, 3)])
def renard():
    """la maison du renard : torchis et pans de bois, les tuiles de terre cuite ; l'autre moitié s'est effondrée, la cheminée tient encore"""
    w = 62; return maison_ruinee('plaines', w, 64, stade=1, prof=profil((-70, 34), (-50, 26), (-30, 10), (-8, 16), (0, 40), (4, 66), (12, 84), (20, 108), (22, 200), (80, 200)), fond=profil((-w, 40), (-40, 42), (-10, 34), (20, 42), (w, 42)), porte_=1, chev=((9, .8), (-3, .4)), faitage=(-4, 30, 1), g=5, trous=((38, 88, 18, 14),),
        chem=cheminee(-42, -50, 0, 92, 'plaines', w=16), dedans=lambda: ME.table(-30, 0, -34)+ME.tabouret(-46, -22), debris=[bo(-36, -14, 34, 1)], devant=[tu(-34, 12, 'plaines', 9, 24, 3), he(-w, w, 6)])
def vison():
    """la maison du vison : des planches et des bardeaux gris, l'avant ouvert"""
    w = 60; return maison_ruinee('port', w, 64, stade=1, prof=profil((-70, 200), (-28, 200), (-26, 112), (-14, 92), (-6, 62), (0, 40), (8, 14), (30, 8), (42, 20), (w, 38)), fond=profil((-w, 42), (10, 42), (30, 24), (w, 38)), chev=((-9, .9), (3, .5)), faitage=(-36, -2, 0), g=8, trous=((-52, 76, 16, 15),),
        dedans=lambda: ME.tonneau_couche(22, 46, -38, 9)+ME.caisse(6, -46), debris=[bo(6, -16, 46, 0)], devant=[tu(28, 12, 'port', 8, 24, 9), he(-w, w, 9)])
def forge():
    """la forge où l'on fondit les trois trésors : celle de l'outilleur (`village.outilleur`), son toit tombé ; la grosse cheminée et l'enclume sont restées"""
    w, h, D = 66, 44, 60; x = w-30; q = groupe(); L = murs(-w, w, h, D, 'hors', 2, sauf=[(-w+24, 9), (x, 20)])+toit(-w, w, D, h, 'hors', stade=2)+porte(-w+24, stade=2)
    foyer = cheminee(x, -36, 0, 128, 'plaines', 2, w=30)+[pave(x-20, x+20, -54, -28, 0, 34, PIERRE, 'maconne', h=8, l=13, g=q, dt=1), pave(x-22, x+22, -55, -26, 34, 38, PIERRE, 'maconne', h=8, l=16, g=groupe(), dt=1), pave(x-11, x+11, -28, -27.4, 8, 26, NOIR, 'maconne', h=5, l=9, g=groupe(), dt=1)]
    return maison_ruinee('hors', w, D, h, prof=profil((-80, 200), (-38, 200), (-36, 104), (-26, 92), (-18, 70), (-8, 42), (2, 20), (16, 8), (54, 6), (w, 28)), fond=profil((-w, 44), (0, 44), (20, 30), (w, 40)), plein=L, chem=foyer, chev=((-18, .8), (-6, .4)), faitage=(-46, -12, 0), g=4, trous=((-58, 84, 17, 15),), dedans=lambda: ME.enclume(x-2, -8)+ME.caisse(0, -36), debris=[bo(-16, -14, 30, 0)], devant=[tu(0, 12, 'hors', 8, 26, 5), he(-w, w, 4)])
def remise():
    """une petite grange de planches, sous l'arbre : le pignon tient, un pan du toit est tombé (`village.grange`)"""
    FA.USAGE.append('recolte'); w, h, D = 38, 36, 52; L = murs(-w, w, h, D, 'plaines', 1, sauf=[(0, 14)])+pignon(-w, w, D, h, 'plaines', stade=1)+[pave(-13, 13, 0, .8, 0, 32, NOIR, 'uni', g=groupe(), dt=-1)]+[pave(a, a+3, 0, 3, 0, 34, FONCE, axe='z', g=groupe(), dt=1) for a in (-16, 13)]+[pave(-17, 17, 0, 4, 32, 36, FONCE, g=groupe(), dt=1)]
    i = maison_ruinee('plaines', w, D, h, stade=1, prof=profil((-60, 200), (10, 200), (11, 118), (17, 100), (20, 62), (26, 36), (w, 30)), fond=profil((-w, 36), (w, 36)), plein=L, dedans=lambda: ME.tonneau(28, -24), debris=[], devant=[tu(28, 11, 'plaines', 7, 18, 6), he(-w, w, 8)], g=6); FA.USAGE.pop(); return i
def tour_cassee():
    """la tour du hameau : celle de la caserne (`village.caserne`), un coin tombé ; elle guettait la mer"""
    w, h, D = 27, 136, 44; L = tour_(-w, w, -D, 0, h, 2, socle=False)+[pave(-w-1, w+1, -3, 1.6, 0, 10, PIERRE, 'maconne', h=10, l=18, g=groupe(), dt=1)]+porte(0, stade=2)+[pave(-3.4, 3.4, 0, 1.4, z-2, z+15, PIERRE, 'uni', g=groupe(), dt=2) for z in (58, 96)]+[pave(-1.2, 1.2, 0, 1.8, z, z+13, NOIR, 'uni', g=groupe(), dt=-2) for z in (58, 96)]
    return maison_ruinee('hors', w, D, h, prof=profil((-40, 300), (-12, 300), (-10, 150), (-4, 132), (6, 118), (14, 92), (w, 78)), fond=profil((-w, 136), (4, 128), (w, 96)), plein=L, debris=[], devant=[pi(20, 12, 9, 22, 4), he(-w, w, 2)], g=7, H=290, W=180)
def h1():
    w = 52; return maison_ruinee('port', w, 58, prof=profil((-70, 200), (-18, 200), (-16, 104), (-4, 84), (4, 62), (10, 42), (24, 22), (w, 30)), fond=profil((-w, 42), (w, 42)), chev=((4, .7),), faitage=(-26, 10, 0), g=11, trous=((-42, 78, 16, 14),), dedans=lambda: ME.tonneau(36, -36), debris=[bo(6, -18, 36, 0)], devant=[tu(26, 12, 'port', 8, 22, 2), he(-w, w, 5)])
def h2():
    """il n'en reste presque que les murs"""
    w = 48; return maison_ruinee('port', w, 58, stade=2, prof=profil((-60, 42), (-44, 40), (-20, 46), (0, 30), (16, 12), (30, 10), (w, 26)), fond=profil((-w, 42), (-10, 26), (20, 42), (w, 42)), g=13, noir=(), dedans=lambda: ME.caisse(-30, -42)+ME.tonneau_couche(16, 38, -40, 8), debris=[bo(-14, -30, 40, 0), bo(4, -16, 36, 1)], devant=[pi(20, 12, 8, 24, 3), he(-w, w, 7)])
def h3():
    w = 50; return maison_ruinee('port', w, 58, stade=1, prof=profil((-60, 30), (-36, 12), (-12, 16), (-2, 42), (2, 66), (10, 88), (16, 104), (18, 200), (70, 200)), fond=profil((-w, 36), (-20, 42), (w, 42)), porte_=1, chev=((6, .7), (-5, .4)), faitage=(-4, 26, 1), g=12, chem=cheminee(-30, -46, 0, 84, 'port', w=14), dedans=lambda: ME.tabouret(-12, -28), debris=[bo(-36, -14, 32, 1)], devant=[tu(-28, 12, 'port', 7, 20, 8), he(-w, w, 11)])
def chapelle():
    """la chapelle effondrée : la nef sous son pignon de pierre, sa rosace vide, le toit crevé ; son clocher (la tour de la caserne) a perdu le haut, et sa cloche"""
    w, h, D = 56, 74, 104; q = groupe(); L = murs(-w, w, h, D, 'hors', 2, sauf=[(0, 14)])+pignon(-w, w, D, h, 'hors', stade=2)+porte(0, w=26, h=40, stade=2, double=True)
    L += vide_(-36, 20, 6, 24)+vide_(36, 20, 6, 24)
    a = -w-46; L += tour_(a, -w+4, -46, 8, 176, 2, socle=False)+[pave(a-1, -w+5, 5, 9, 0, 10, PIERRE, 'maconne', h=10, l=18, g=groupe(), dt=1)]+[pave(a+17, a+33, 8, 9, 140, 164, PIERRE, 'uni', g=q, dt=2), pave(a+20, a+30, 8, 9.6, 142, 161, NOIR, 'uni', g=groupe(), dt=-2)]+[pave(a-1, -w+5, 7, 9.6, z, z+4, PIERRE, 'maconne', h=4, l=14, g=groupe(), dt=1) for z in (70, 126)]
    def rosace(im, ox, oy):
        for y in range(-15, 16):
            for x in range(-15, 16):
                d = math.hypot(x, y)
                if d < 14.6: pt_(im, ox+x, oy-98+y, N if d > 13.6 else PIERRE[3 if x+y < 4 else 2] if d > 10.6 else N if d > 9.6 else PIERRE[2] if min(abs(x), abs(y)) < 1 or d < 2.4 else NOIR[1])
    return maison_ruinee('hors', w, D, h, prof=profil((-110, 190), (-96, 196), (-84, 176), (-70, 186), (-49, 168), (-48, 400), (20, 400), (21, 206), (27, 190), (29, 140), (34, 120), (36, 74), (46, 50), (w, 44)), fond=profil((-w, 74), (10, 74), (30, 60), (w, 74)), plein=L, debris=[bo(22, -40, 32, 1), bo(28, -62, 28, 0)], devant=[rosace, tu(44, 14, 'hors', 9, 22, 4), pi(-60, 20, 7, 24, 3), he(-102, w, 3)], g=9, H=340, W=300)
RUINES = dict(chapelle=chapelle, ours=ours, renard=renard, vison=vison, forge=forge, remise=remise, tour=tour_cassee, h1=h1, h2=h2, h3=h3)
def puits():
    """le puits du village : celui de la réserve, tel quel"""
    import dehors as DE; return DE.puits(1, 'plaines')
# ─── à sa place sur l'île (`monde.py` l'appelle) ───
@functools.lru_cache(None)
def piece(n): return puits() if n == 'puits' else RUINES[n]()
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
    a, b = Q(65.42, 42.2); p = piece('puits'); s.image(p[0], a, b, *p[1:]); vide(a-70, b-60, a+70, b+70)      # rien contre le puits
    for a, b, t in ((66.1, 37.6, 0), (62.75, 42.95, 0), (64.95, 42.95, 0)): a, b = Q(a, b); s.mets(b, lambda I, a=a, b=b: epee(I, a, b)); vide(a-16, b-30, a+16, b+10)
if __name__ == '__main__':      # les pièces seules, sur de l'herbe
    o = Image.new('RGBA', (1500, 1160), (40, 94, 34, 255)); colle_(o, *geant(), 480, 660)
    for n, x, y in (('chapelle', 1180, 380), ('ours', 1060, 760), ('renard', 1330, 760), ('vison', 1060, 1080), ('forge', 1330, 1080)): colle_(o, *piece(n), x, y)
    o.convert('RGB').save(sys.argv[1])
