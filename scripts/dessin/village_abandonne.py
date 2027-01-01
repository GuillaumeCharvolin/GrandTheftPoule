"""Le village abandonné autour de l'arbre géant : l'ancien royaume des trois familles (`docs/jeu/narration.md`). Un grand arbre en torons (`Bois`), sa couronne (`couronne`), des murs cassés de la brique des murailles (`mur`).
python3 village_abandonne.py sol.png dossier a b c -> les esquisses des directions ; sol.png : le terrain nu, (60, 36.5) à (69.5, 46.5) (`python3 village_abandonne.py sol sol.png`)"""
import sys; sys.dont_write_bytecode = True
import math, os, random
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
def maison(pays, g=1, s=1, W=52, D=78):
    """une maison de famille : le mur du fond et son pignon tiennent encore, la façade est tombée d'un côté ; s : le côté debout"""
    q = lambda P, k: casse(sorted((s*u, h) for u, h in P), g+k); L = mur(-W, W, -D, -D+9, q([(-W, 30), (-20, 58), (6, 84), (22, 76), (W, 62)], 1), pays, [arc(s*8, 8, 30, 44)])
    L += mur(s*W-9*(s > 0), s*W+9*(s < 0), -D+9, 0, casse([(-D, 62), (-30, 46), (0, 52)], g+2), pays, long='y')+mur(-s*W-9*(s < 0), -s*W+9*(s > 0), -D+9, 0, casse([(-D, 30), (-40, 14), (0, 9)], g+3, 3), pays, long='y')
    L += mur(-W, W, -9, 0, q([(-W, 9), (-16, 16), (-8, 38), (20, 50), (W, 52)], 4), pays, [(*sorted((-s*14, -s*-6)), lambda u: (0, 200)), arc(s*28, 7, 20, 30)])
    L += [poutre(-s*40, -50, 3, s*34, -62, 50), poutre(-s*30, -22, 3, -s*2, -58, 6, 5)]+gravats(-s*36, 6, pays, 7, 26, g); return RP.rends(L, 2*W+90, 250, bas=46)
def chapelle(pays='chapelle'):
    """la chapelle effondrée : sa façade et sa rosace vide, la nef ouverte au ciel, le clocher cassé net"""
    W, D = 66, 150; L = mur(-W, W, -D, -D+10, casse([(-W, 60), (-30, 92), (0, 104), (30, 70), (W, 50)], 3), pays, [arc(0, 11, 34, 66), arc(-34, 7, 34, 54)])
    L += mur(-W, -W+10, -D+10, 0, casse([(-D, 60), (-90, 66), (-60, 26), (0, 90)], 5), pays, long='y')+mur(W-10, W, -D+10, 0, casse([(-D, 50), (-100, 20), (-40, 10), (0, 34)], 6), pays, long='y')
    def nef(u): return ([(0, 44)] if abs(u) < 15 else [])+([rond(0, 19, 112)[2](u)] if abs(u) < 19 else [])
    L += mur(-W, W, -10, 0, lambda u: min(168-abs(u)*1.15, float(np.interp(u, (-W, 14, 26, 40, W), (200, 200, 112, 62, 34)))+(hache(int(u//9)+80)-.5)*8), pays, [arc(-46, 7, 34, 62), (-21, 21, nef)], pas=8)
    C = BR.cinq(pays)[1]; L += [pave(*sorted((s*16, s*21)), 0, 3, 0, 44, C, 'maconne', h=9, l=21, g=groupe(), dt=1) for s in (-1, 1)]+[pave(-23, 23, 0, 4, 44, 51, C, 'uni', g=groupe(), dt=1)]
    x0, x1 = -W-52, -W-4; h = casse([(x0, 196), (x0+18, 232), (x0+34, 214), (x1, 168)], 9, 6)      # le clocher
    L += mur(x0, x1, -52, -4, h, pays, [arc((x0+x1)/2, 9, 128, 158)], pas=8)+[pave(x0-3, x1+3, -55, -1, z, z+5, C, 'uni', g=groupe(), dt=1) for z in (64, 118)]
    return RP.rends(L+gravats(44, 12, pays, 12, 40, 4), 420, 330, bas=52)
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
    for x, y, l, h in L: o += [(x, y, l, 6, .1)]+[(x+(hache(k, g)-.5)*l*1.2, y+k*6, max(4, l*(1-k*6/h)*.7), 5, 0) for k in range(1, int(h/6))]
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
class Scene:
    """le terrain nu, puis tout ce qu'on y pose, du fond vers l'avant selon son pied"""
    def __init__(s, sol, cadre): x0, y0, x1, y1 = cadre; s.o = x0, y0; s.im = Image.open(sol).convert('RGBA').crop(cadre); s.L = []
    def met(s, y, f): s.L.append((y-s.o[1], f))
    def image(s, i, x, y): im, cx, cy = i; x, y = x-s.o[0], y-s.o[1]; s.L.append((y, lambda I: colle_(I, im, cx, cy, x, y)))
    def arbre(s, code, x, y): import monde as M; s.image((M.arbre_(code), A.CX, A.SOL), x, y)
    def buisson(s, x, y): import village as VI; s.image(VI.BATIMENTS['buisson'](1, 'hors'), x, y)
    def qui(s, id_, x, y, vue='S'): import monde as M; x, y = x-s.o[0], y-s.o[1]; s.L.append((y, lambda I: M.pose_(I, x, y, M.Q(id_), vue, None)))
    def touffe(s, x, y, g=0):
        x, y = x-s.o[0], y-s.o[1]; V = VIEUX
        def f(I):
            for i in range(-4, 5):
                for z in range(max(2, 9-abs(i)*2+(i*7+g) % 4)): pt_(I, x+i+(z//3)*(1 if i > 0 else -1 if i < 0 else 0), y-z, V[min(4, 1+z//3+(i > 0))])
        s.L.append((y, f))
    def ombre(s, L, k=.66):
        """l'ombre de la couronne au sol : son bord a la forme des feuilles"""
        m = np.array(couronne(s.im.width, s.im.height, [(x-s.o[0], y-s.o[1], a, b) for x, y, a, b in L]))[..., 3] > 0; q = np.array(s.im); q[m, :3] = (q[m, :3]*k).astype(np.uint8); s.im = Image.fromarray(q)
    def rend(s):
        for _, f in sorted(s.L, key=lambda q: q[0]): f(s.im)
        return s.im
# ─── les trois directions (esquisses du 1/1/2027) ───
CX, CY = 560, 1165; CADRE = (60, 210, 1180, 1500)      # le pied de l'arbre sur le terrain, et ce qu'on montre
BRANCHES = [([(-6, 150, 32), (-70, 262, 27), (-150, 318, 20), (-236, 352, 9)], 8), ([(12, 150, 32), (78, 256, 27), (160, 318, 20), (250, 348, 9)], 4), ([(-4, 190, 30), (-44, 320, 22), (-92, 430, 10)], 20), ([(8, 190, 30), (52, 316, 22), (100, 440, 10)], 18), ([(-104, 290, 15), (-120, 360, 11), (-160, 430, 5)], 6), ([(112, 288, 15), (140, 360, 11), (190, 420, 5)], 6), ([(0, 220, 30), (6, 360, 20), (0, 500, 8)], 10)]
RACINES = [([(-44, -30, 20), (-92, 2, 15), (-150, 8, 10), (-214, 26, 3)], 6), ([(44, -30, 20), (94, 0, 15), (156, 12, 10), (222, 8, 3)], 6), ([(-26, -22, 18), (-52, 22, 14), (-96, 50, 9), (-120, 84, 3)], 24), ([(28, -22, 18), (50, 24, 14), (84, 46, 9), (128, 82, 3)], 24), ([(0, -20, 17), (-4, 26, 13), (12, 58, 8), (4, 92, 3)], 30)]
COURONNE = [(0, 560, 150, 60), (-130, 510, 130, 56), (140, 515, 130, 56), (-236, 440, 110, 52), (246, 442, 110, 52), (0, 470, 190, 62), (-130, 420, 130, 50), (136, 420, 130, 50), (-290, 372, 84, 40), (300, 374, 84, 40), (-200, 352, 90, 36), (206, 354, 90, 36), (0, 400, 120, 40), (-84, 352, 66, 26), (92, 352, 66, 26)]
def feuilles(s, L, g=3, r0=(30, 15), **k): x0, y0 = s.o; return couronne(s.im.width, s.im.height, masses([(CX+x-x0, CY-y-y0, a, b, *j) for x, y, a, b, *j in L], g, r0), vol=(CX-x0, CY-450-y0, 380, 190), g=g, **k)
def grand(s, racines=(), branches=BRANCHES, feuilles_=COURONNE, fond=True, brule=None, creux=True, devant=None, R=62):
    """l'arbre entier, posé à son pied ; devant : ce qui se glisse entre le tronc et la couronne"""
    x0, y0 = s.o; w, h = s.im.size; b = tronc(CX-x0, CY-y0, w, h, list(racines), branches, R=R); t = b.rend(brule=brule)
    if creux: t = creux_(t, CX-x0+4, CY-y0+12, 18, 74)
    f = feuilles(s, feuilles_); i = Image.new('RGBA', (w, h))
    if fond: d = feuilles(s, [(x, y-34, a*.86, b_*.9, -.9) for x, y, a, b_, *_ in feuilles_ if y < 480], 8, tons=[*A.interne(A.VERT), A.VERT[1]]); i.alpha_composite(d)
    i.alpha_composite(assombrit(t, f)); i.alpha_composite(f); devant and devant(i); s.met(CY+14, lambda I: I.alpha_composite(i)); return b
def bois_(s, evite=()):
    """les arbres et les buissons du bois autour, tenus loin des ruines"""
    for c, x, y in (('1B', 860, 330), ('2A', 470, 320), ('3A', 380, 330), ('3A', 930, 420), ('2A', 130, 420), ('1B', 250, 360), ('1E', 1110, 420), ('2C', 1010, 330), ('1B', 1130, 640), ('2A', 1150, 900), ('1A', 130, 1330), ('2C', 250, 1370), ('1B', 1050, 1440), ('3A', 1090, 1300), ('3A', 110, 690), ('2A', 1040, 560), ('3A', 1160, 1130)): s.arbre(c, x, y)
    for x, y in ((190, 440), (1060, 440), (300, 1385), (960, 1440), (1130, 1010), (1120, 700), (160, 1120), (420, 300), (840, 270), (1000, 500)): s.buisson(x, y)
def touffes_(s, n=46, g=4):
    r = random.Random(g)
    for k in range(n): a, d = r.uniform(0, 6.28), r.uniform(.35, 1); s.touffe(round(CX+330*d*math.cos(a)), round(CY+40+150*d*math.sin(a)), k)
def ruine(s, im, x, y, L=(), g=1): i, cx, cy = im; s.image((lierre(i, [(cx+a, cy-b, l, h) for a, b, l, h in L], g) if L else i, cx, cy), x, y)
OMBRE = [(CX-60, CY+20, 300, 120), (CX-240, CY+10, 120, 70), (CX+150, CY+10, 150, 90)]
def a(sol):
    """A. L'arbre a avalé le village : la chapelle et les maisons sont prises dans ses racines"""
    s = Scene(sol, CADRE); s.ombre(OMBRE); bois_(s); touffes_(s)
    def prise(im, x, y, L, g): s.met(CY+12, lambda I, q=(lierre(im[0], [(im[1]+a, im[2]-b, l, h) for a, b, l, h in L], g), *im[1:]): colle_(I, *q, x-s.o[0], y-s.o[1]))      # dessous : les racines passent par-dessus
    prise(chapelle(), 760, 1140, ((34, 100, 12, 30), (60, 34, 9, 18), (-30, 130, 10, 26)), 2); prise(maison('montagnes', 11, -1, 46, 90), 330, 1150, ((24, 128, 12, 28),), 3)
    prise(maison('plaines', 1, 1), 380, 1360, ((30, 50, 12, 24), (-30, 110, 10, 20)), 4); prise(maison('port', 6, -1, 60, 66), 772, 1370, ((-30, 50, 12, 24), (20, 130, 10, 24)), 5)
    L = [([(104, -296, 10), (112, -230, 12), (104, -150, 12), (118, -70, 11), (112, -6, 10), (134, 34, 3)], 34), ([(150, -318, 8), (146, -240, 10), (160, -150, 10), (150, -60, 9), (164, 0, 8), (196, 40, 2)], 36), ([(226, -344, 6), (222, -260, 8), (236, -170, 8), (228, -80, 7), (244, -10, 6), (270, 22, 2)], 30), ([(132, -226, 7), (140, -160, 7), (134, -90, 6), (142, -20, 5)], 30),      # elles pendent des branches et descendent le long des murs
         ([(-150, -318, 8), (-156, -240, 10), (-146, -150, 10), (-160, -60, 9), (-154, 0, 8), (-182, 36, 2)], 30), ([(-222, -344, 7), (-214, -250, 9), (-228, -160, 9), (-216, -60, 8), (-226, 4, 7), (-256, 34, 2)], 28), ([(-40, -44, 20), (-92, -8, 16), (-150, 18, 12), (-206, 54, 8), (-276, 70, 3)], 30), ([(40, -44, 20), (94, -8, 16), (150, 30, 11), (226, 62, 3)], 30),
         ([(-26, -22, 20), (-62, 24, 17), (-120, 60, 14), (-168, 104, 11), (-196, 168, 8), (-258, 226, 3)], 30), ([(-62, 24, 13), (-90, 76, 11), (-110, 140, 9), (-140, 210, 6), (-136, 260, 2)], 26),
         ([(28, -22, 20), (66, 26, 17), (128, 58, 14), (186, 88, 11), (214, 150, 8), (286, 214, 3)], 30), ([(66, 26, 13), (104, 84, 11), (150, 140, 9), (170, 200, 6), (214, 250, 2)], 26), ([(0, -20, 18), (-6, 30, 14), (14, 70, 9), (2, 116, 3)], 30)]
    grand(s, L); s.qui('hugo_ferrand', 570, 1370, 'N'); return s.rend()
def b(sol):
    """B. L'arbre a survécu à la guerre : une moitié brûlée, noire et nue, l'autre immense et verte ; les armes sont restées"""
    s = Scene(sol, CADRE); s.ombre([(CX+60, CY+20, 230, 110), (CX+230, CY+10, 130, 80)]); bois_(s); touffes_(s)
    ruine(s, chapelle(), 672, 540, ((-96, 190, 14, 40), (34, 100, 12, 30)), 2); ruine(s, maison('montagnes', 11, -1, 46, 90), 300, 620, ((24, 128, 12, 28),), 3); ruine(s, maison('plaines', 1, 1), 1085, 1190, ((30, 50, 12, 24),), 4); ruine(s, maison('port', 6, -1, 60, 66), 340, 1400, ((-30, 50, 12, 24), (20, 130, 10, 24)), 5)
    M = [([(-60, 246, 20), (-150, 330, 17), (-232, 420, 11), (-262, 520, 3)], 9), ([(-170, 346, 11), (-262, 372, 8), (-330, 440, 3)], 8), ([(-226, 410, 7), (-300, 486, 5), (-316, 560, 2)], 8), ([(-44, 300, 20), (-96, 420, 14), (-120, 520, 9), (-104, 610, 2)], 20), ([(-100, 430, 10), (-176, 500, 7), (-196, 590, 2)], 19), ([(-112, 500, 7), (-60, 566, 4), (-50, 620, 1.5)], 19), ([(-210, 396, 6), (-214, 470, 4), (-180, 520, 1.5)], 9), ([(-290, 400, 5), (-346, 392, 3), (-372, 410, 1.5)], 8)]
    br = [BRANCHES[0][:1]+(8, 1), BRANCHES[1], BRANCHES[2][:1]+(20, 1), BRANCHES[3], BRANCHES[5], BRANCHES[6]]+[(*q, 1) for q in M]
    F = [(70, 590, 120, 52), (190, 545, 130, 56), (290, 470, 110, 52), (80, 500, 120, 56), (190, 450, 140, 54), (350, 392, 84, 40), (250, 374, 110, 40), (110, 400, 110, 44), (150, 350, 70, 26), (50, 440, 60, 34)]
    X0 = CX-s.o[0]; feu = lambda X, Y: X < X0-2+14*np.sin(Y/23.)+7*np.sin(Y/9.)+(CY-s.o[1]-Y)*.06-26*np.clip((Y-(CY-s.o[1])+70)/70, 0, 1.6)
    def repousse(i): i.alpha_composite(feuilles(s, [(-212, 440, 34, 16), (-152, 338, 24, 11), (-322, 452, 16, 8)], 6, (13, 7)))
    grand(s, RACINES, br, F, brule=feu, devant=repousse)
    for x, y, t, *d in ((410, 1270, -1), (436, 1290, .8), (476, 1300, -.5, 'montagnes'), (398, 1318, 1), (668, 1312, 1), (700, 1296, .4, 'port'), (734, 1330, -1), (648, 1350, .5), (850, 1236, .8), (884, 1222, -.6, 'plaines'), (908, 1258, -1), (520, 1385, -.7), (545, 1400, 1.1)): s.met(y, lambda I, x=x-s.o[0], y=y-s.o[1], t=t, d=d: arme(I, x, y, t, *d, g=x))
    s.qui('hugo_ferrand', 560, 1310, 'N'); return s.rend()
def trone_(pays, g=1):
    """un siège de pierre, un par famille : son dossier à sa bête, son assise usée ; l'un d'eux est fendu"""
    S_, C = BR.cinq(pays); L = [pave(-30, 30, -34, 8, 0, 8, C, 'maconne', h=8, l=21, g=groupe(), dt=1), pave(-24, 24, -34, -22, 8, 92, S_, 'maconne', g=groupe(), dt=1), pave(-27, 27, -35, -20, 92, 98, C, 'uni', g=groupe(), dt=1), pave(-16, 16, -34, -21, 98, 108, C, 'uni', g=groupe(), dt=1), pave(-15, 15, -22, 0, 8, 28, C, 'maconne', h=10, l=21, g=groupe(), dt=1)]+[pave(*sorted((q*15, q*25)), -22, 3, 8, 42, S_, 'maconne', g=groupe(), dt=1) for q in (-1, 1)]+[pave(*sorted((q*14, q*26)), -23, 4, 42, 47, C, 'uni', g=groupe(), dt=1) for q in (-1, 1)]
    import fort as FO; i, cx, cy = RP.rends(L, 110, 160); D = [l for l in FO.TETE[pays].split('\n') if l]; n = len(D[0]); T = [np.array(c, float) for c in BR.MURS[pays][1]]; q = {'D': T[2], 'I': T[0], 'W': T[3], 'E': T[0]*.5, 'N': T[0]*.5}; y0 = cy-22-87
    for j, l in enumerate(D):
        for k in range(1-n, n):
            c = l[n-1-abs(k)]; e = lambda a, b: 0 <= b < len(D) and abs(a) < n and D[b][n-1-abs(a)] != '.'
            if c != '.': pt_(i, cx+k, y0+j, tuple(map(int, q.get(c, T[2])*(.86 if k < 0 and c == 'D' else 1))))
            elif any(e(k+a, j+b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): pt_(i, cx+k, y0+j, N)
    return i, cx, cy
def c(sol):
    """C. La cour des trois trônes : l'arbre au milieu d'un grand rond de pierre, les sièges des trois familles à son pied"""
    s = Scene(sol, CADRE); q = np.array(s.im).astype(float); Y, X = np.mgrid[:s.im.height, :s.im.width]; px, py = CX-s.o[0], CY+20-s.o[1]; d = np.hypot(X-px, Y-py); t = np.arctan2(Y-py, X-px); R = 270; B, C = [np.array(v, float) for v in BR.MURS['guilde']]; P = np.array([(74, 72, 70), (104, 102, 98), (126, 122, 116), (148, 144, 136), (172, 168, 158)], float)
    k = np.floor(d/26).astype(int); n = np.maximum(6, np.round(2*np.pi*(k*26+13)/38)).astype(int); w = (t/(2*np.pi)+.5)*n+(k % 2)*.5; i = np.floor(w).astype(int) % n; h = hache(i, k, 3); u = (w-np.floor(w))*2*np.pi*(k*26+13)/n; v = d-k*26
    parti = (h < .08+.3*(d > 234)) | (hache(i//3, k//2, 8) < .1) | (X-px > 40) & (Y-py > 205); g = np.where(h > .8, 3, np.where(h < .36, 1, 2)); col = P[g]; bord = (k == int(R//26)) | (k == 6); col[bord] = col[bord]*np.array((1.1, 1.04, .9)); jour = (v < 2) & (Y > py) | (v > 24) & (Y < py); col[jour] = col[jour]*1.16; col[(u < 1.5) | (v < 1.2)] = P[0]*.8
    dans = (d < (int(R//26)+1)*26); m = dans & ~parti; q[m, :3] = col[m]; o = dans & parti; q[o, :3] *= .84; e = m & (decale(~m, 0, 1, True) | decale(~m, 1, 0, True)); q[e, :3] = q[e, :3]*.72
    s.im = Image.fromarray(q.astype(np.uint8))
    s.ombre([(CX-60, CY+20, 250, 110), (CX+110, CY+10, 180, 90)], .7); bois_(s)
    ruine(s, chapelle(), 672, 540, ((-96, 190, 14, 40), (34, 100, 12, 30)), 2); ruine(s, maison('montagnes', 11, -1, 46, 90), 200, 610, ((30, 128, 12, 28),), 3); ruine(s, maison('plaines', 1, 1), 1085, 1190, ((30, 50, 12, 24),), 4); ruine(s, maison('port', 6, -1, 60, 66), 410, 540, ((-30, 50, 12, 24), (20, 130, 10, 24)), 5)
    grand(s, RACINES, creux=False)
    for p, x, y in (('montagnes', -150, 76), ('plaines', 0, 122), ('port', 150, 76)): s.image(trone_(p), CX+x, CY+y)
    r = random.Random(3); [s.touffe(CX+round(x), CY+round(y), j) for j, (x, y) in enumerate((r.uniform(-300, 300), r.uniform(-60, 250)) for _ in range(30)) if x*x+y*y < 290**2]; s.qui('hugo_ferrand', 560, 1390, 'N'); return s.rend()
if __name__ == '__main__':
    if sys.argv[1] == 'sol': import monde as M; c_ = M.Coin(60, 34.5, 69.5, 44); c_.remparts(); c_.met_ponts(); c_.met_pontons(); c_.rend().convert('RGB').save(sys.argv[2])
    else: [globals()[n](sys.argv[1]).convert('RGB').save(os.path.join(sys.argv[2], f'esquisse-village-{n}.png')) for n in sys.argv[3:]]
