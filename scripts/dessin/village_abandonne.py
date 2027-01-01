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
import rempart as RP, facades as FA
[RP.CINQ.setdefault(tuple(map(tuple, BR.cinq('chapelle')[k])), ('chapelle', k)) for k in (0, 1)]
from arbres import gam, N
from volumes import pave, taille, penche, PIERRE, CHENE, FONCE, NOIR
from facades import groupe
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
# ─── les ruines ───
def mur(x0, x1, y0, y1, haut, pays, trous=(), long='x', pas=9, pied=10, g=None):
    """un mur cassé : des tranches de hauteurs différentes, de la brique de la muraille ; haut : la hauteur selon la place ; trous : (a, b, f) où f(u) rend (bas, haut) de l'ouverture"""
    S_, C = BR.cinq(pays); g = g or groupe(); g2 = groupe(); L = []; a, b = (x0, x1) if long == 'x' else (y0, y1); u = a
    while u < b-.1:
        t = next((t for t in trous if t[0] <= u < t[1]), None); v = min(b, u+3, t[1]) if t else min([b, u+pas]+[q[0] for q in trous if q[0] > u]); h = max(4, round(haut((u+v)/2)/7)*7+1); bo = (lambda z0, z1, p=0, c=S_, gg=g, **k: L.append(pave(*((u, v, y0, y1+p) if long == 'x' else (x0-p, x1+p, u, v)), z0, z1, c, 'maconne', g=gg, dt=1, **k)))
        if t and (q := t[2]((u+v)/2)):
            q = sorted(q) if isinstance(q, list) else [q]; z = 0
            for z0, z1 in q+[(h, h)]:
                if min(z0, h) > z+1: bo(z, min(z0, h)); z < pied and bo(0, min(pied, z0), 1.4, C, g2, h=pied, l=21)
                z = z1
        else: bo(0, h); bo(0, min(pied, h), 1.4, C, g2, h=pied, l=21)
        u = v
    return L
def casse(P, g=1, d=5):
    """un profil cassé : des points (place, hauteur), et de petites dents"""
    X, H = zip(*P); return lambda u: float(np.interp(u, X, H))+(hache(int(u//9)+90, g)-.5)*2*d
def arc(c, l, z0, z1): return (c-l, c+l, lambda u: (z0, z1+math.sqrt(max(0, l*l-(u-c)**2))*1.15))
def rond(c, r, z): return (c-r, c+r, lambda u: (z-math.sqrt(max(0, r*r-(u-c)**2)), z+math.sqrt(max(0, r*r-(u-c)**2))))
def gravats(x, y, pays, n=7, l=40, g=1):
    r = random.Random(g); S_, C = BR.cinq(pays); return [penche((x+r.uniform(-l, l), y+r.uniform(-5, 9), r.uniform(2, 4)), (r.uniform(9, 15), 7, 7), rz=r.uniform(-35, 35), ry=r.uniform(-14, 14), m=C if k % 3 == 0 else S_, t='uni', g=groupe(), dt=r.choice((0, 1))) for k in range(n)]
def poutre(x0, y0, z0, x1, y1, z1, w=6, m=FONCE, g=None):
    d = np.array((x1-x0, y1-y0, z1-z0), float); l = np.linalg.norm(d); d /= l; h = np.cross(d, (0, 1, 0)); h /= np.linalg.norm(h); k = np.cross(d, h); c = np.array((x0+x1, y0+y1, z0+z1))/2; return taille([(*(s*q), float(s*q @ c+e/2)) for q, e in ((d, l), (h, w), (k, w)) for s in (1, -1)], m, 'bois', g or groupe(), axe=d, dt=1)
def chapelle(pays='chapelle'):
    """la chapelle effondrée : sa façade et sa rosace vide, la nef ouverte au ciel, le clocher cassé net"""
    W, D = 84, 168; L = mur(-W, W, -D, -D+10, casse([(-W, 66), (-36, 108), (0, 124), (36, 84), (W, 60)], 3), pays, [arc(0, 12, 38, 78), arc(-42, 8, 38, 60)])
    L += mur(-W, -W+10, -D+10, 0, casse([(-D, 60), (-90, 66), (-60, 26), (0, 90)], 5), pays, long='y')+mur(W-10, W, -D+10, 0, casse([(-D, 50), (-100, 20), (-40, 10), (0, 34)], 6), pays, long='y')
    def nef(u): return ([(0, 48)] if abs(u) < 18 else [])+([rond(0, 24, 128)[2](u)] if abs(u) < 24 else [])
    L += mur(-W, W, -10, 0, lambda u: min(202-abs(u)*1.15, float(np.interp(u, (-W, 16, 32, 52, W), (240, 240, 130, 70, 36)))+(hache(int(u//9)+80)-.5)*8), pays, [arc(-54, 8, 36, 70), (-24, 24, nef)], pas=8)
    C = BR.cinq(pays)[1]; L += [pave(*sorted((s*18, s*24)), 0, 3, 0, 48, C, 'maconne', h=9, l=21, g=groupe(), dt=1) for s in (-1, 1)]+[pave(-26, 26, 0, 4, 48, 55, C, 'uni', g=groupe(), dt=1)]
    x0, x1 = -W-60, -W-4; h = casse([(x0, 230), (x0+18, 276), (x0+34, 250), (x1, 196)], 9, 6)      # le clocher
    L += mur(x0, x1, -52, -4, h, pays, [arc((x0+x1)/2, 11, 150, 184)], pas=8)+[pave(x0-3, x1+3, -55, -1, z, z+5, C, 'uni', g=groupe(), dt=1) for z in (70, 136)]
    return RP.rends(L+gravats(58, 12, pays, 13, 40, 4), 480, 390, bas=52)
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
def lierre(im, L, g=1, tons=VIEUX):
    """des feuilles qui retombent d'un mur : (x, y, large, haut) depuis le coin de l'image"""
    o = []
    for n, (x, y, l, h) in enumerate(L):      # un paquet sur la crête, puis deux ou trois mèches inégales, chacune droite, plus fine en bas
        q = g*13+n; o.append((x, y, l*1.15, 6, .1))
        for m in range(2+(l > 11)):
            u = x+(m-.9)*l*.72+(hache(m, q)-.5)*3; b = h*(.45+.65*hache(m, q, 5)); o += [(u+math.sin(k*.8+m+q)*1.3, y+2+k*4, max(3, 5.5*(1-k*4/b*.5)), 4, .06 if k % 3 == 0 else -.1) for k in range(int(b/4))]
    c = couronne(im.width, im.height, o, tons, g, pas=(2, 2)); r = im.copy(); r.alpha_composite(c); return r
def colle_(I, im, cx, cy, x, y): I.alpha_composite(im, (max(0, x-cx), max(0, y-cy)), (max(0, cx-x), max(0, cy-y))) if x-cx < I.width and y-cy < I.height else None
def pt_(a, x, y, c):
    if 0 <= x < a.width and 0 <= y < a.height: a.putpixel((x, y), (*c[:3], 255))
ROUILLE = gam('3a1c14 6c3820 98583a c08a60'); TISSU = dict(plaines=gam('0a2c12 125024 1c7434 3a9a4c'), port=gam('1e1450 32247c 4c38a8 7464cc'), montagnes=gam('4c080c 7a1014 ac1c1c d84030'))
def arme(I, x, y, s=0, drap=None, g=0):
    """une arme de la guerre, plantée là depuis : une épée mangée de rouille, ou une lance et ce qui reste de son drapeau"""
    h = 24 if not drap else 62; X = lambda k: x+round(s*k*.22)
    for k in range(h):
        for i, c in ((-2, N), (-1, ROUILLE[1] if not drap else FONCE[2]), (0, ROUILLE[2] if k % 7 else ROUILLE[1]) if not drap else (0, CHENE[2]), (1, ROUILLE[3] if k % 9 > 2 else ROUILLE[1]) if not drap else (1, N)): pt_(I, X(k)+i, y-k, c)
        if not drap: pt_(I, X(k)+2, y-k, N)
    if not drap:
        for i in range(-7, 9): [pt_(I, X(h)+i, y-h-j, c) for j, c in ((-1, N), (0, ROUILLE[1]), (1, ROUILLE[2]), (2, N))]
        for k in range(3, 10): [pt_(I, X(h+k)+i, y-h-k, c) for i, c in ((-2, N), (-1, FONCE[1]), (0, FONCE[3]), (1, N))]
        [pt_(I, X(h+k)+i, y-h-k, N if abs(i) == 3 or k in (9, 13) else ROUILLE[2]) for k in range(9, 14) for i in range(-3, 4)]
    else:
        T = TISSU[drap]
        for k in range(10): l = [0, 1, 2, 3, 3, 3, 2, 2, 1, 1][9-k]; [pt_(I, X(h+k)+i, y-h-k, N if abs(i) > l else ROUILLE[3 if i > 0 else 2]) for i in range(-l-1, l+2)]
        L = 34
        for i in range(L):
            b = 22-round(i*.22)+round(4*math.sin(i*1.7+g))*(i > 8); w = round(1.6*math.sin(i/5.))
            for j in range(-1, b+1): pt_(I, X(h-4)+2+i, y-h+4+j+w, N if j in (-1, b) or i == L-1 else T[0 if (i % 12) in (0, 1) else 3 if (i % 12) in (6, 7) and j < b-5 else 1 if (i % 12) < 4 or j > b-4 else 2])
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
def embleme(i, cx, y0, pays):
    """la tête de la famille, sculptée dans la vieille pierre du pignon"""
    import fort as FO; D = [l for l in FO.TETE[pays].split('\n') if l]; n = len(D[0]); T = [np.array(c, float) for c in BR.MURS[pays][1]]; q = {'D': T[2], 'I': T[0], 'W': T[3], 'E': T[0]*.5, 'N': T[0]*.5}; e = lambda a, b: 0 <= b < len(D) and abs(a) < n and D[b][n-1-abs(a)] != '.'
    for j in range(-1, len(D)+1):
        for k in range(-n, n+1):
            if e(k, j): c = D[j][n-1-abs(k)]; pt_(i, cx+k, y0+j, tuple(map(int, q.get(c, T[2])*(.86 if k < 0 and c == 'D' else 1))))
            elif any(e(k+a, j+b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): pt_(i, cx+k, y0+j, N)
def famille(pays, porte='s', g=1, W=74, D=100, k=1.):
    """la maison d'une des trois familles ; porte : le côté où l'on entrait ; le pignon du fond tient encore, avec la tête de la famille"""
    casse = lambda P, *a: (lambda f: lambda u: k*f(u))(globals()["casse"]([(u*(W/74 if abs(u) < W else 1), h) for u, h in P] if k != 1 else P, *a)); L = mur(-W, W, -D, -D+10, casse([(-W, 48), (-50, 74), (-22, 98), (8, 112), (30, 92), (W, 70)], g+1), pays, [(a-11, a+11, lambda u: (0, 46)) for a in (-44,) if porte == 'n']+[arc(W-26, 7, 30*k, 30*k+14)])
    O = [(-62, -38, lambda u: (0, 300))] if porte == 'o' else []
    L += mur(-W, -W+10, -D+10, 0, casse([(-D, 56), (-70, 40), (-36, 14), (0, 22)], g+2, 3), pays, O, long='y')+mur(W-10, W, -D+10, 0, casse([(-D, 70), (-46, 56), (0, 60)], g+3), pays, long='y')
    if porte == 's': L += mur(-W, W, -10, 0, casse([(-W, 22), (-46, 12), (-20, 30), (6, 52), (40, 66), (W, 58)], g+4), pays, [(-16, 10, lambda u: (0, 300)), arc(W-28, 8, 20, 32)])
    elif porte == 'n': L += mur(-W, W, -10, 0, casse([(-W, 60), (-40, 66), (-14, 48), (16, 24), (40, 12), (W, 30)], g+4), pays, [arc(-44, 9, 22, 36)])
    else: L += mur(-W, W, -10, 0, casse([(-W, 20), (-50, 34), (-20, 20), (20, 44), (W, 62)], g+4), pays, [arc(44, 9, 22, 36)])
    s = 1 if g % 2 else -1; L += [poutre(-s*(W-22), -40, 3, s*(W-28), -D+24, 62*k, 7), poutre(s*20, -24, 3, -s*24, -60, 5, 6), poutre(-s*10, -18, 3, s*50, -34, 4, 6)]
    i, cx, cy = RP.rends(L+gravats({'s': -50, 'n': 44, 'o': -56}[porte], 8, pays, 9, 26, g), 2*W+110, 290, bas=56); pays == 'chapelle' or embleme(i, cx+8, cy+D*-1+10-90, pays); return i, cx, cy
def forge(W=70, D=92):
    """la forge où l'on fondit les trois trésors : la grande cheminée est restée debout, l'enclume aussi"""
    import meubles as ME; p = 'chapelle'; C = BR.cinq(p)[1]; S_ = BR.cinq(p)[0]
    L = mur(-W, W, -D, -D+10, casse([(-W, 30), (-30, 44), (10, 66), (W, 52)], 21), p, [(-52, -30, lambda u: (0, 300))])+mur(-W, -W+10, -D+10, 0, casse([(-D, 30), (-50, 12), (0, 8)], 22, 3), p, long='y')+mur(W-10, W, -D+10, 0, casse([(-D, 52), (-50, 24), (0, 14)], 23, 3), p, long='y')+mur(-W, W, -10, 0, casse([(-W, 8), (-30, 16), (0, 8), (36, 22), (W, 14)], 24, 3), p, [(-20, 8, lambda u: (0, 300))])
    L += mur(14, 58, -D+10, -D+38, casse([(14, 76), (58, 76)], 1, 0), p, [arc(36, 13, 8, 24)], pied=8)+mur(22, 50, -D+10, -D+30, lambda u: 150+(hache(int(u//7), 5)-.5)*26, p, pas=7)+[pave(11, 61, -D+10, -D+41, 76, 82, C, 'uni', g=groupe(), dt=1), pave(24, 48, -D+11, -D+36, 0, 40, NOIR, 'maconne', h=7, l=17, g=groupe(), dt=0)]
    L += [{**q} for q in ME.enclume(-14, -34)]+[poutre(-58, -26, 3, -24, -74, 34, 6)]; return RP.rends(L+gravats(44, 8, p, 9, 30, 8), 2*W+110, 320, bas=56)
def puits():
    """le vieux puits : sa margelle ébréchée, l'eau au fond ; le toit et le treuil ont disparu depuis longtemps"""
    from volumes import tour, EAU; S_, C = BR.cinq('chapelle'); L = [tour(0, -12, 0, 15, ((0, 22), (15, 22)), S_, 'maconne', g=groupe(), r=22, dt=1), tour(0, -12, 15, 19, ((15, 24), (19, 24)), C, 'bord', g=groupe(), r=24, dt=1), tour(0, -12, 19, 19.4, ((19, 17), (19.4, 17)), NOIR, 'uni', g=groupe(), dt=-3), tour(1, -10, 19.4, 19.6, ((19.4, 13), (19.6, 13)), EAU, 'uni', g=groupe(), dt=-3)]
    return RP.rends(L+[penche((25, 2, 3), (13, 8, 7), rz=20, m=C, t='uni', g=groupe(), dt=1), penche((-27, 1, 3), (10, 7, 6), rz=-15, m=S_, t='uni', g=groupe(), dt=1)], 110, 90, bas=30)
def tour_cassee(W=38, D=62, p='chapelle'):
    """la tour du hameau de la côte : elle guettait la mer ; un coin est tombé, on voit dedans"""
    C = BR.cinq(p)[1]; d = groupe(); L = mur(-W, W, -D, -D+10, casse([(-W, 250), (-10, 236), (12, 214), (W, 176)], 31, 6), p, [arc(0, 7, 150, 176)])+mur(-W, -W+10, -D+10, 0, casse([(-D, 246), (-30, 232), (0, 222)], 32), p, long='y')+mur(W-10, W, -D+10, 0, casse([(-D, 170), (-30, 128), (0, 92)], 33), p, long='y')
    L += mur(-W, W, -10, 0, casse([(-W, 222), (-20, 200), (-6, 166), (10, 128), (24, 104), (W, 88)], 34, 6), p, [arc(0, 13, 0, 34), (-27, -21, lambda u: (84, 106)), (-27, -21, lambda u: (150, 172))][:2], pas=8)+[pave(-W-3, W+3, 0, 3, 64, 69, C, 'uni', g=d, dt=1)]
    return RP.rends(L+[poutre(10, -30, 70, 34, -20, 112, 6)]+gravats(44, 6, p, 12, 26, 12), 2*W+130, 340, bas=46)
# ─── à sa place sur l'île (`monde.py` l'appelle) ───
FEUILLES_ = dict(chapelle=((-120, 200, 16, 46), (44, 120, 13, 34), (76, 40, 10, 20), (-40, 76, 9, 22)), ours=((52, 84, 13, 32), (-62, 30, 11, 20)), renard=((-58, 64, 12, 30), (56, 60, 12, 26)), vison=((-60, 66, 13, 30), (60, 150, 11, 26)), forge=((24, 190, 12, 40), (-58, 110, 12, 22)), puits=((-17, 22, 8, 12),), tour=((-28, 130, 11, 34),), h1=((40, 52, 11, 24),), h2=((-44, 50, 11, 24),), h3=((36, 120, 10, 24),))
@functools.lru_cache(None)
def piece(n):
    i, cx, cy = dict(chapelle=chapelle, ours=lambda: famille('montagnes', 's', 11), renard=lambda: famille('plaines', 'o', 4), vison=lambda: famille('port', 'n', 7), forge=forge, puits=puits, tour=tour_cassee, h1=lambda: famille('chapelle', 's', 15, 60, 84, .8), h2=lambda: famille('chapelle', 'n', 8, 58, 80, .74), h3=lambda: famille('chapelle', 's', 24, 56, 84, .7))[n](); return lierre(i, [(cx+a, cy-b, l, h) for a, b, l, h in FEUILLES_[n]], 3), cx, cy
LIEUX = (('chapelle', 64.2, 37.9, 130), ('ours', 61.85, 38.4, 84), ('renard', 67.3, 42.05, 84), ('vison', 62.3, 45.1, 84), ('forge', 64.5, 45.2, 84))      # le milieu du pied de chaque ruine ; sur le plan : `plan.py`, « La chapelle effondrée », « Une ruine (1) » à « (4) »
HAMEAU = (('tour', 96.03, 31.5, 60), ('h1', 94.15, 31.2, 70), ('h3', 92.46, 32.3, 70), ('h2', 95.15, 33.2, 70))      # le hameau abandonné du cap de l'est : une tour et trois maisons (décidé, 1/1/2027)
def hameau(s):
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
    i, cx, cy = ombre_(); s.mets(-9000, lambda I: colle_(I, i, cx, cy, x, y)); g = geant(); s.image(g[0], x, y+12, CX, CY+12); vide(x-290, y-250, x+290, y+190); vide(x-390, y-520, x+390, y-240)
    for n, a, b, l in LIEUX:
        u, v = Q(a, b); p = piece(n)
        if -260 < u < s.w+260 and -60 < v < s.h+340: s.image(p[0], u, v, *p[1:])
        vide(u-l-26, v-(170 if n == 'chapelle' else 120), u+l+26, v+96)
    u, v = Q(64.2, 37.9)
    for k in range(7):      # l'allée de la chapelle : de la porte au sentier, deux dalles de front, quelques-unes manquent
        for q in (0, 1):
            if hache(k, q, 6) > .24: s.mets(-8000, lambda I, k=k, q=q: vieille_dalle(I, u-19+q*20, v+8+k*13, 18, 11, k*2+q))
    import dehors as DE
    for k, (a, b, p) in enumerate(((65.6, 37.25, 'montagnes'), (65.95, 37.25, 'plaines'), (66.3, 37.25, 'port'), (65.6, 37.7, 'plaines'), (65.95, 37.7, 'port'), (66.3, 37.7, 'montagnes'))): t = DE.tombe(1, p); a, b = Q(a, b); s.image(t[0], a, b, *t[1:]); vide(a-24, b-50, a+24, b+110)      # les morts de la guerre, familles mêlées
    import tresors as TR; t = TR.TOUS['cloche'](0); a, b = Q(62.92, 37.92); s.image(t[0], a, b, *t[1:]); vide(a-60, b-60, a+60, b+130)      # la cloche tombée du clocher (validée)
    a, b = Q(65.25, 42.2); p = piece('puits'); s.image(p[0], a, b, *p[1:]); vide(a-70, b-60, a+70, b+70)      # rien contre le puits
    for a, b, t in ((66.68, 37.72, -.6), (62.75, 42.95, .8), (64.95, 42.95, -.9)): a, b = Q(a, b); s.mets(b, lambda I, a=a, b=b, t=t: arme(I, a, b, t)); vide(a-16, b-30, a+16, b+10)
if __name__ == '__main__':      # les pièces seules, sur de l'herbe
    o = Image.new('RGBA', (1500, 1160), (40, 94, 34, 255)); colle_(o, *geant(), 480, 660)
    for n, x, y in (('chapelle', 1180, 380), ('ours', 1060, 760), ('renard', 1330, 760), ('vison', 1060, 1080), ('forge', 1330, 1080)): colle_(o, *piece(n), x, y)
    o.convert('RGB').save(sys.argv[1])
