"""Des formes rondes, en petit : boules, boudins, plaques, anneaux. Chacune a sa hauteur vers nous et sa normale ; la plus haute cache les autres, la lumière vient d'en haut à droite, cinq tons par matière, un trait noir dehors et entre deux groupes.
Pour ce qui n'est ni un meuble ni un bâtiment (`volumes.py`) : les icônes des objets (`objets.py`), les bêtes (`betes.py`)."""
import sys; sys.dont_write_bytecode = True
import math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from arbres import N
LUM = np.array((.46, -.62, .64)); LUM = LUM/np.linalg.norm(LUM); SEUILS = (-.08, .34, .70, .925)
# ─── les formes : chacune rend sa hauteur et sa normale ───
def toile(n):
    """la taille de l'image où l'on dessine (32 px pour une icône)"""
    global T_, X, Y
    T_ = n; Y, X = np.mgrid[0:n, 0:n]+.5
toile(32)
def boule(x, y, rx, ry, m, a=0, z=0., e=None, g=0, **k):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); e = e or min(rx, ry); U, V = ((X-x)*c+(Y-y)*s)/rx, ((Y-y)*c-(X-x)*s)/ry; q = 1-U*U-V*V; h = np.sqrt(np.maximum(q, 0)); nu, nv, nz = U/rx, V/ry, h/e
    return dict(k, m=m, g=g, z=np.where(q > 0, z+e*h, -99), n=(nu*c-nv*s, nu*s+nv*c, nz), u=(X-x)*c+(Y-y)*s, v=(Y-y)*c-(X-x)*s)
def boudin(x0, y0, r0, x1, y1, r1, m, z=0., g=0, plat=1., zb=None, **k):
    dx, dy = x1-x0, y1-y0; L = math.hypot(dx, dy) or 1; t = np.clip(((X-x0)*dx+(Y-y0)*dy)/L/L, 0, 1); r = r0+(r1-r0)*t; ux, uy = X-x0-t*dx, Y-y0-t*dy; q = 1-(ux*ux+uy*uy)/(r*r); h = np.sqrt(np.maximum(q, 0))
    return dict(k, m=m, g=g, z=np.where(q > 0, z+((zb if zb is not None else z)-z)*t+r*h*plat, -99), n=(ux/r, uy/r, h*plat+.02), u=((X-x0)*dx+(Y-y0)*dy)/L, v=((Y-y0)*dx-(X-x0)*dy)/L)
def plaque(P, m, z=0., h=1.6, b=1.6, g=0, **k):
    """une plaque au bord biseauté : un contour, une épaisseur, la largeur du biseau"""
    P = [(float(a), float(b_)) for a, b_ in P]; d = np.full(X.shape, 1e9); dans = np.zeros(X.shape, bool); nx, ny = np.zeros(X.shape), np.zeros(X.shape); cx, cy = np.mean(P, 0)
    for (a, b_), (c, e) in zip(P, P[1:]+P[:1]):
        t = np.clip(((X-a)*(c-a)+(Y-b_)*(e-b_))/((c-a)**2+(e-b_)**2+1e-9), 0, 1); ux, uy = X-a-t*(c-a), Y-b_-t*(e-b_); q = np.hypot(ux, uy); w = q < d; d = np.where(w, q, d); nx = np.where(w, -ux/(q+1e-9), nx); ny = np.where(w, -uy/(q+1e-9), ny)
        dans ^= ((b_ > Y) != (e > Y)) & (X < (c-a)*(Y-b_)/(e-b_+1e-12)+a)
    p = d < b; return dict(k, m=m, g=g, z=np.where(dans, z+h*np.minimum(d/b, 1), -99), n=(np.where(p, nx*.8, 0), np.where(p, ny*.8, 0), np.where(p, .55, 1)), u=X-cx, v=Y-cy)
def anneau(x, y, rx, ry, r, m, a0=0, a1=360, n=26, **k): L = [(x+rx*math.cos(math.radians(a0+(a1-a0)*i/n)), y+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]; return [boudin(*p, r, *q, r, m, **k) for p, q in zip(L, L[1:])]
def rends(L, retouche=None, contour=True):
    """les formes, de la plus basse à la plus haute ; deux groupes `g` se séparent d'un trait noir, dans un même groupe la jonction s'assombrit. Une forme peut porter `dt(u, v)` : un ton de plus ou de moins"""
    H = np.full(X.shape, -99.); I = np.zeros(X.shape+(4,), np.uint8); G_ = np.full(X.shape, -1); Q = np.full(X.shape, -1); ton = np.zeros(X.shape, int); MA = np.zeros(X.shape+(5, 3), np.uint8)
    for i, f in enumerate(L):
        w = f['z'] > np.maximum(H, -98); n = np.stack(f['n'], -1); n = n/(np.linalg.norm(n, axis=-1, keepdims=True)+1e-9); l = n @ LUM; t = np.digitize(l, SEUILS)
        if 'dt' in f: t = t+np.vectorize(f['dt'])(f['u'], f['v']).astype(int)
        if 'ton' in f: t = np.where(np.vectorize(lambda a, b: f['ton'](a, b) is not None)(f['u'], f['v']), np.vectorize(lambda a, b: f['ton'](a, b) or 0)(f['u'], f['v']), t)
        t = np.clip(t, *f.get('borne', (0, 4))); H = np.where(w, f['z'], H); G_ = np.where(w, f['g'], G_); Q = np.where(w, i, Q); ton = np.where(w, t, ton); MA[w] = np.array(f['m'], np.uint8)[:, :3]
    p = Q >= 0; im = Image.new('RGBA', (T_, T_)); px = im.load()
    for y in range(T_):
        for x in range(T_):
            if not p[y, x]: continue
            c = tuple(int(v) for v in MA[y, x][ton[y, x]])+(255,)
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = x+i, y+j
                if 0 <= a < T_ and 0 <= b < T_ and p[b, a] and Q[b, a] != Q[y, x] and H[b, a] > H[y, x]+.35:
                    if G_[b, a] != G_[y, x]: c = N; break
                    c = tuple(int(v) for v in MA[y, x][max(0, ton[y, x]-1)])+(255,)
            px[x, y] = c
    if retouche: retouche(px)
    if contour:
        q = {(x, y) for x in range(T_) for y in range(T_) if px[x, y][3]}
        for x, y in q:
            for a, b in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if (a, b) not in q and 0 <= a < T_ and 0 <= b < T_: px[a, b] = N
    return im
