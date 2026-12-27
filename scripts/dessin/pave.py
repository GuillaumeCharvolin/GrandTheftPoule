"""Les routes : UN seul champ de pierres pour toute l'île, attaché à la carte. Une route, un chemin, une place, l'entrée d'un pont, une pente ne sont pas des dessins différents : c'est la même pierre, plus ou moins serrée.
Donc rien ne se raccorde, tout se touche déjà (R, 27/12 : « les connections sont pas bonnes », « la texture est cool », « plus de pierre, avec des éléments en métal entre les pierres »).
Une pierre n'est jamais coupée : le bord d'une route est fait de ses pierres de bordure, une pente de ses rangs de pierres."""
import sys; sys.dont_write_bytecode = True
import math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from arbres import gam, N
from masse import cale, lisse
PAVE_ = gam('3e3a36 5c574f 7c766a 9c9586 bcb5a4 d6d0c0'); FER_ = gam('1c2028 3c4450 667280 9aa8b4 d4dee4'); BOIS_ = gam('2a160a 4e3018 75491f a06c34 c8954e'); MORTIER = (70, 64, 56)
def tire(*k):
    """un hasard qui ne dépend que de l'endroit de la carte"""
    n = 1469598103
    for q in k: n = ((n ^ (int(q) & 0xffffffff))*16777619) & 0xffffffff; n ^= n >> 13
    n = (n*2654435761) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff)/65536.
def ecart(M, r):
    """à combien du bord est chaque point de M (jusqu'à r)"""
    h, w = M.shape; I = np.arange(w)[None, :]; g = np.minimum(I-np.maximum.accumulate(np.where(M, -9999, I), 1), np.minimum.accumulate(np.where(M, 9999, I)[:, ::-1], 1)[:, ::-1]-I); g = np.where(M, np.minimum(g, r+1), 0).astype(np.float32)**2; o = g.copy()
    for d in range(1, r+1):
        for k in (d, -d): o = np.minimum(o, cale(g, k, 0, 1e9)+d*d)      # hors de l'image, on ne sait pas : ce n'est pas un bord
    return np.sqrt(o)
def germes(s, pas, ecr, g, jeu=.5):
    """une grille de germes calée sur l'île : (x, y, numéro)"""
    b = pas*ecr
    for j in range(math.floor((s.gy-40)/b), math.ceil((s.gy+s.h+40)/b)):
        for i in range(math.floor((s.gx-40)/pas), math.ceil((s.gx+s.w+40)/pas)): yield (i+.5+(tire(i, j, g)-.5)*2*jeu)*pas-s.gx, (j+.5+(tire(i, j, g+1)-.5)*2*jeu)*b-s.gy, i*7919+j*104729+g
def pavage(h, w, G, ou, ecr=.82, biais=.35, r=34):
    """chaque point va à la pierre la plus proche : le rang de la pierre, l'écart au joint, vers où est le joint (à l'écran). G : (x, y, …)"""
    un, deux = np.full((h, w), 1e9, np.float32), np.full((h, w), 1e9, np.float32); a, b = np.full((h, w), -1, np.int32), np.full((h, w), -1, np.int32)
    for i, q in enumerate(G):
        x, y = q[0], q[1]; x0, x1, y0, y1 = max(0, int(x)-r), min(w, int(x)+r+1), max(0, int(y)-r), min(h, int(y)+r+1)
        if x1 <= x0 or y1 <= y0 or not ou[y0:y1, x0:x1].any(): continue
        f = np.s_[y0:y1, x0:x1]; dx, dy = np.arange(x0, x1, dtype=np.float32)[None, :]-x, np.arange(y0, y1, dtype=np.float32)[:, None]-y; d = (dx+dy*biais)**2+(dy/ecr)**2; u, v = un[f], deux[f]; m = d < u; n = ~m & (d < v)
        v[m] = u[m]; b[f][m] = a[f][m]; u[m] = d[m]; a[f][m] = i; v[n] = d[n]; b[f][n] = i
    X, Y = np.array([q[0] for q in G]+[0.]), np.array([q[1] for q in G]+[0.]); vx, vy = X[b]-X[a], Y[b]-Y[a]; l = np.sqrt((vx+vy*biais)**2+(vy/ecr)**2)+1e-6; e = np.where(b >= 0, (deux-un)/(2*l), 99.); l2 = np.hypot(vx, vy)+1e-6; return a, e, vx/l2, vy/l2, b
def bordure(s, E, g=3, pas=18):
    """les pierres du bord, une à une, à la même distance du bord ; d'abord une sur deux, puis on bouche les trous"""
    ys, xs = np.nonzero((E > 5.4) & (E < 7.4)); X, Y = xs+s.gx, ys+s.gy; o = np.argsort([(int(a)*73856093 ^ int(b)*19349663) % 1000003 for a, b in zip(X, Y)]) if len(xs) else []; pris = {}; L = []
    for d in (pas, pas*.72):
        for i in o:
            x, y = float(xs[i]), float(ys[i]); u, v = int(x//pas), int(y//pas)
            if all((x-a)**2+((y-b)*1.12)**2 >= d*d for k in range(-1, 2) for m in range(-1, 2) for a, b in pris.get((u+k, v+m), ())): pris.setdefault((u, v), []).append((x, y)); L.append((x, y, (int(x)+s.gx)*31+(int(y)+s.gy)*17))
    return L, pris
def agrafe(im, x, y, sens, k):
    """une agrafe de fer, à cheval sur deux pierres : un trait, deux talons, un éclat"""
    x, y = round(x), round(y); B = {0: [(i, j) for i in range(-6, 7) for j in (-1, 0, 1)]+[(i, j) for i in (-6, -5, 5, 6) for j in (-3, -2, 2, 3)], 1: [(j, i) for i in range(-6, 7) for j in (-1, 0, 1)]+[(j, i) for i in (-6, -5, 5, 6) for j in (-3, -2, 2, 3)]}
    B[2] = [(i, -i+j) for i in range(-5, 6) for j in (-1, 0, 1)]+[(i+a, -i+a+b) for i in (-5, 5) for a in (-2, -1, 1, 2) for b in (0, 1)]; B[3] = [(-i, j) for i, j in B[2]]; P = set(B[sens]); h, w = im.shape[:2]
    for i, j in {(i+a, j+b) for i, j in P for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0))}-P:
        if 0 <= x+i < w and 0 <= y+j < h: im[y+j, x+i, :3] = FER_[0][:3]
    for i, j in P:
        if 0 <= x+i < w and 0 <= y+j < h: im[y+j, x+i, :3] = FER_[4 if (i, j-1) not in P and k % 3 and abs(i)+abs(j) > 1 else 3 if (i, j-1) not in P else 1 if (i, j+1) not in P else 2][:3]
def pierres(s, dur, fort, place=None):
    """dur : tout ce qui est empierré ; fort : là où la pierre est serrée et tenue par du fer (les routes) ; place : les grandes dalles"""
    s.E = E = ecart(dur, 26)
    if not dur.any(): return
    h, w = dur.shape; at = lambda m, x, y, d=0: m[int(min(h-1, max(0, y))), int(min(w-1, max(0, x)))]; K, pris = bordure(s, E); G, sorte = [], []
    loin = lambda x, y, d: all((x-a)**2+(y-b)**2 >= d*d for i in range(-1, 2) for j in range(-1, 2) for a, b in pris.get((int(x//18)+i, int(y//18)+j), ()))
    place = np.zeros_like(dur) if place is None else place
    for x, y, i in K: G.append((x, y, i)); sorte.append(1)
    for pas, m in ((14.2, ~place), (21, place)):
        for x, y, i in germes(s, pas, .82, 5 if pas < 20 else 9):
            if 0 <= x < w and 0 <= y < h and at(E, x, y) > 12.5 and at(m, x, y) and loin(x, y, 8.5 if pas < 20 else 13): G.append((x, y, i)); sorte.append(0 if pas < 20 else 3)
    A, e, vx, vy, B = pavage(h, w, G, dur); S = np.array(sorte+[0]); v = np.array([tire(q[2], 7) for q in G]+[0.])*2-1; f = np.array([bool(at(fort, q[0], q[1]) or at(place, q[0], q[1])) for q in G]+[False]); pres = ecart(~(fort | place), 26) if (fort | place).any() else np.full((h, w), 26.); pr = np.array([float(at(pres, q[0], q[1])) for q in G]+[26.])
    manque = ~f & (((S == 0) & (v < -.62) & (pr > 24)) | ((S == 1) & (np.abs(v) < .1)))      # un chemin n'est pas tout empierré : ici et là, la terre
    joint = np.where(f, 1.25, 1.75); joint = np.where((S == 1) & ~f, 1.4, joint); st = lisse(dur & (e > joint[A]) & ~manque[A] & (E > .8))
    serre = dur & (f[A] | (pr[A] < 20)); s.im[serre, :3] = MORTIER; s.im[serre & (cale(st, 1, 0) | cale(st, 0, -1)) & ~st, :3] = tuple(int(c*.72) for c in MORTIER); t0 = np.where(v > .5, 3, np.where(v < -.2, 1, 2)); t0 = np.where(S == 1, np.where(v > .1, 3, 2), t0); t0 = np.where((S == 3), np.where(v > .4, 3, np.where(v < -.75, 1, 2)), t0); ton = t0[A]
    # le jour et l'ombre de chaque pierre viennent du côté où est son joint : jamais un éclat du côté sombre
    bord = E < 2.6; haut = (e < joint[A]+1.5) & ((vy < -.45) | (vx > .62) & (vy < .5)); bas = (e < joint[A]+1.7) & ((vy > .45) | (vx < -.62)) & ~haut; oy = cale(E, 2, 0) < .8; oy2 = cale(E, -2, 0) < .8; haut |= bord & oy; bas = (bas & ~(bord & oy)) | (bord & oy2); ton = np.where(haut & ~bas, ton+1, np.where(bas, ton-1, ton))
    s.fonce(dur & ~serre & cale(st, 2, -1) & ~st, .7); s.met(st, PAVE_, ton); s.pave_ = st
    # la tranche : la route est un peu plus haute que l'herbe, on voit le côté de ses pierres
    tr = np.zeros_like(dur); c = st.copy()
    for k in range(1, 5): tr |= cale(st, k, 0)
    tr &= ~dur & ~s.eau; s.met(tr, PAVE_, np.where(cale(st, 4, 0) & ~cale(st, 1, 0) & ~cale(st, 2, 0), 0, 1)); fin = (cale(tr, 1, 0) | cale(tr, 0, 1) | cale(tr, 0, -1)) & ~dur & ~tr & ~s.eau; s.fonce(fin, .4); o = (cale(dur, 7, -2) | cale(dur, 5, -3)) & ~dur & ~tr & ~fin & ~s.eau; s.fonce(o, .74); cote = ecart(~dur, 2); s.fonce((cote > 0) & (cote < 1.5) & ~tr & ~fin & ~s.eau & ~dur, .5)
    # le fer : des agrafes entre deux pierres, surtout au bord
    vus = []
    for i, q in enumerate(G):
        if not at(fort, q[0], q[1]) or S[i] not in (0, 1) or tire(q[2], 21) > (.62 if S[i] == 1 else .16): continue
        V_ = [(math.dist(q[:2], p[:2]), p) for j, p in enumerate(G) if j != i and abs(p[0]-q[0]) < 26 and abs(p[1]-q[1]) < 26 and S[j] == S[i] and math.dist(q[:2], p[:2]) > 11]
        if not V_: continue
        d, p = min(V_, key=lambda z: z[0]); x, y = (q[0]+p[0])/2, (q[1]+p[1])/2
        if d > 25 or at(E, x, y) < 4.6 or any(math.dist((x, y), z) < (34 if S[i] == 1 else 46) for z in vus): continue
        an = math.degrees(math.atan2(p[1]-q[1], p[0]-q[0])) % 180; vus.append((x, y)); agrafe(s.im, x, y, 0 if an < 22 or an > 158 else 1 if 68 < an < 112 else 3 if an < 90 else 2, i)
# ─── la roche et la mousse : les mêmes sur une paroi et sur un rocher ───
MOUSSE_ = gam('14280e 28481a 44702a 6c9836 9cc04c'); _G = np.random.RandomState(9).rand(128, 128)
def onde(h, w, gx, gy, pas, amp, g=0):
    """un léger tremblé : une cassure n'est jamais tirée à la règle"""
    Y, X = np.mgrid[:h, :w]; q = lambda a, b: _G[a % 128, b % 128]
    def n(d): v, u = (Y+gy)/pas+d, (X+gx)/pas+d*1.7+g; i, j = np.floor(v).astype(int), np.floor(u).astype(int); f, k = v-i, u-j; f, k = f*f*(3-2*f), k*k*(3-2*k); return ((q(i, j)*(1-k)+q(i, j+1)*k)*(1-f)+(q(i+1, j)*(1-k)+q(i+1, j+1)*k)*f-.5)*2*amp
    return np.clip(np.round(Y+n(3)), 0, h-1).astype(int), np.clip(np.round(X+n(41)), 0, w-1).astype(int)
def taille_roche(h, w, gx, gy, ou, pas, ecr, g, force=1., grand=104):
    """la roche fendue en grandes masses, chaque masse en blocs, chaque bloc avec un plan au jour et un plan à l'ombre ; rend ce qu'il faut ajouter au ton, les joints, les grandes fentes, et la pierre de chaque point"""
    v = type('Vue', (), dict(gx=gx, gy=gy, w=w, h=h)); n = int(pas*1.1); pres = lambda q, n: -n < q[0] < w+n and -n < q[1] < h+n and ou[max(0, int(q[1])-n):max(0, int(q[1])+n), max(0, int(q[0])-n):max(0, int(q[0])+n)].any()
    G = [q for q in germes(v, pas, ecr, g, .46) if pres(q, n)]; B = [q for q in germes(v, grand, 1.05, g+9, .42) if -90 < q[0] < w+90 and -90 < q[1] < h+90]; Y, X = np.mgrid[:h, :w]; Yo, Xo = onde(h, w, gx, gy, 9, 1.6); Yg, Xg = onde(h, w, gx, gy, 13, 4.2, 5)
    A, e, vx, vy, _ = pavage(h, w, G, np.ones_like(ou), ecr, .22, int(pas*1.5)); A, e, vx, vy = (q[Yo, Xo] for q in (A, e, vx, vy)); A2, e2, _, vy2, _ = pavage(h, w, B, np.ones_like(ou), 1.05, .1, int(grand*1.3)); A2, e2, vy2 = (q[Yg, Xg] for q in (A2, e2, vy2))
    H = [np.array([tire(q[2], k) for q in G]+[.5])[A] for k in (1, 2, 3)]; gx_, gy_ = np.array([q[0] for q in G]+[0.])[A], np.array([q[1] for q in G]+[0.])[A]; lx, ly = (X-gx_)/pas, (Y-gy_)/(pas*ecr); M2 = np.array([tire(q[2], 4) for q in B]+[.5])[A2]; pl = ly+(H[0]-.5)*1.7*lx
    t = (M2-.5)*1.0+(H[1]-.5)*1.1+np.where(pl < -.12-H[2]*.12, 1.05, np.where(pl > .3, -.75, 0)); lum = (e < 2.5) & ((vy < -.4) | (vx > .6) & (vy < .45)); omb = (e < 2.6) & ((vy > .4) | (vx < -.6)) & ~lum; t = (t+np.where(lum & (t > -.45), .9, np.where(omb, -.9, 0)))*force
    lit = np.floor((Y+gy+(X+gx)*.2+H[0]*9)/11).astype(int); gl = np.floor((X+gx)/19).astype(int); hz = ((lit*7919+gl*104729+A*31) % 1000003*31 % 997)/997.; strie = ((Y+gy+(X+gx)*.2+H[0]*9) % 11 < 1) & (e > 3) & (hz < .32); return t, e, e2, vy2, strie, G
def coussins(h, w, gx, gy, ou, veut, pas=7.5, g=61):
    """la mousse : des coussins entiers, serrés, clairs dessus, sombres dessous ; rend où, le ton, et le trait d'ombre autour. veut(x, y, hasard) : y en a-t-il un ici ?"""
    v = type('Vue', (), dict(gx=gx, gy=gy, w=w, h=h)); m = [q for q in germes(v, pas, .9, g, .45) if 0 <= q[0] < w and 0 <= q[1] < h and ou[int(q[1]), int(q[0])] and veut(int(q[0]), int(q[1]), tire(q[2], 3))]; z = np.zeros((h, w), bool)
    if not m: return z, np.zeros((h, w), int), z
    A, e, vx, vy, _ = pavage(h, w, m, ou, .9, .1, 7); M = lisse((A >= 0) & ou & (np.hypot(np.arange(w)[None, :]-np.array([q[0] for q in m]+[0.])[A], np.arange(h)[:, None]-np.array([q[1] for q in m]+[0.])[A]) < pas*.86), 1); k = np.array([tire(q[2], 5) for q in m]+[0.])[A]
    t = np.where(k > .62, 3, np.where(k < .2, 1, 2))+np.where((e < 1.7) & ((vy < -.3) | (vx > .7)), 1, 0)-np.where((e < 1.8) & (vy > .3), 1, 0); t = np.where(cale(~M, 1, 0) & (k > .3), 4, t); t = np.where(cale(~M, -1, 0) | cale(~M, -2, 0), 1, t); return M, np.clip(t, 1, 4), ou & ~M & (cale(M, 1, 0) | cale(M, 0, 1) | cale(M, 0, -1))
# ─── ce qui borde les routes : de petites pièces, toujours les mêmes ───
def pieu(I, x, y, h=13, l=5, bague=0, pierre=False):
    """un piquet (le sentier), une borne de bois (le chemin), une borne de pierre cerclée de fer (la route) : un pied, un corps à trois tons, un dessus"""
    P = PAVE_ if pierre else BOIS_; px = I.load(); W, H = I.size; x, y = round(x), round(y); r = l//2
    def p(a, b, c): 0 <= x+a < W and 0 <= y+b < H and px.__setitem__((x+a, y+b), (*c[:3], 255))
    for b in range(0, 4):
        for a in range(-r-5+b, r+2-b//2):
            if 0 <= x+a < W and 0 <= y+b-1 < H: q = px[x+a, y+b-1]; px[x+a, y+b-1] = tuple(int(c*.6) for c in q[:3])+(255,)
    for b in range(-h, 1):
        for a in range(-r-1, r+2):
            coin = abs(a) == r+1 and b in (-h, 0); bord = abs(a) == r+1 or b in (-h, 0)
            if coin: continue
            t = 4 if a > r-1 else 3 if a > r//3 else 2 if a > -r+l//5 else 1; t -= l > 9 and b >= -h+1+max(2, l//2); t = (4 if a > -r else 3) if b < -h+1+max(2, l//2) else min(t, 1) if b == -h+1+max(2, l//2) else t; p(a, b, N if bord else P[t])
    if bague:
        for b in (-h+8, -h+9, -h+10): [p(a, b, FER_[1 if b == -h+10 else 4 if a > r-2 and b == -h+8 else 3 if a > 0 else 2]) for a in range(-r, r+1)]
def garde_corps(I, x, y, l=34):
    """trois piquets et leur corde, au bord d'un sentier"""
    px = I.load(); W, H = I.size; x, y = round(x), round(y)
    for a in (0, l//2, l): pieu(I, x+a, y+(a == l//2), 15, 5)
    for a in range(3, l-2):
        if abs(a-l//2) < 3: continue
        b = -9+round(3*(1-((a % (l//2))/(l/4)-1)**2))
        for j, c in ((-1, (0, 0, 0)), (0, (222, 194, 132)), (1, (160, 124, 72)), (2, (0, 0, 0))): 0 <= x+a < W and 0 <= y+b+j < H and px.__setitem__((x+a, y+b+j), (*c, 255))
def rondin(I, x, y, l=30):
    """un bout de rondin couché, calé par deux piquets : il retient la terre"""
    px = I.load(); W, H = I.size; x, y = round(x), round(y)
    def p(a, b, c): 0 <= x+a < W and 0 <= y+b < H and px.__setitem__((x+a, y+b), (*c[:3], 255))
    for a in range(-l//2-3, l//2):
        for b in (1, 2):
            if 0 <= x+a < W and 0 <= y+b < H: q = px[x+a, y+b]; px[x+a, y+b] = tuple(int(c*.6) for c in q[:3])+(255,)
    for a in range(-l//2, l//2+1):
        for b in range(-7, 1):
            if abs(a) == l//2 and b in (-7, 0): continue
            t = {-6: 4, -5: 3, -4: 3, -3: 2, -2: 2, -1: 1}.get(b, 0); p(a, b, N if b in (-7, 0) or abs(a) == l//2 else BOIS_[t-1 if b in (-4, -3) and (a*7+x) % 13 < 4 else t])
    for a, b, t in ((l//2-1, -6, 3), (l//2-1, -5, 4), (l//2-1, -4, 2), (l//2-1, -3, 4), (l//2-1, -2, 4), (l//2-1, -1, 3), (l//2-2, -6, 4), (l//2-2, -5, 4), (l//2-2, -4, 4), (l//2-2, -3, 4), (l//2-2, -2, 3), (l//2-2, -1, 3), (l//2-3, -6, 0), (l//2-3, -5, 0), (l//2-3, -4, 0), (l//2-3, -3, 0), (l//2-3, -2, 0), (l//2-3, -1, 0)): p(a, b, BOIS_[t])
    for a in (-l//2+6, l//2-9): pieu(I, x+a, y+3, 11, 3)
def branche(I, x, y, g):
    """une branche tombée"""
    px = I.load(); W, H = I.size; x, y = round(x), round(y); r = random.Random(g); s_ = r.choice((-1, 1)); L = [(i*s_, round(math.sin(i*.35+g)*1.2)) for i in range(-9, 10)]+[(s_*(2+k), -1-k) for k in range(5)]+[(s_*(-3-k), 1+k) for k in range(4)]; S = set(L) | {(a, b+1) for a, b in L[:19]}
    for a, b in {(a+i, b+j) for a, b in S for i, j in ((0, 1), (1, 0), (0, -1), (-1, 0))}: 0 <= x+a < W and 0 <= y+b < H and px.__setitem__((x+a, y+b), (*BOIS_[0][:3], 255))
    for a, b in S: 0 <= x+a < W and 0 <= y+b < H and px.__setitem__((x+a, y+b), (*BOIS_[3 if (a, b-1) not in S else 2][:3], 255))
