"""De la maçonnerie de n'importe quelle forme, vue d'en haut : chaque couche dit où elle est au sol et entre quelles hauteurs ; ce qu'on voit, les traits, les ombres portées se calculent.
À l'écran : y = Y - Z, la lumière vient d'en haut à droite. Une seule règle, donc un rempart, une tour, un pont ou un ponton tournent dans tous les sens sans être redessinés."""
import sys; sys.dont_write_bytecode = True
import math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import volumes as V
from facades import MOELLON, TAILLE, PIERRE
from arbres import gam
arr = lambda P: np.array(P, np.uint8)[:, :3]; H_ = V.hasard(17); lit = lambda t: np.zeros(0) if t is None else t
def cale(m, dy, dx):
    o = np.zeros_like(m); h, w = m.shape
    if abs(dy) < h and abs(dx) < w: o[max(dy, 0):h+min(dy, 0), max(dx, 0):w+min(dx, 0)] = m[max(-dy, 0):h-max(dy, 0), max(-dx, 0):w-max(dx, 0)]
    return o
class Masse:
    def __init__(s, x0, y0, x1, y1): s.x, s.y = int(x0), int(y0); s.w, s.h = max(0, int(x1)-s.x), max(0, int(y1)-s.y); s.Y, s.X = np.mgrid[s.y:s.y+s.h, s.x:s.x+s.w].astype(float); s.L = []; s.zero = np.zeros((s.h, s.w))
    def ajoute(s, M, z0, z1, peint, g=0, nx=0., plein=None):
        """M : où, au sol ; z0, z1 : de quelle hauteur à quelle hauteur ; peint(q) : les couleurs ; g : le groupe (un trait noir entre deux groupes) ; nx : la face regarde à droite (1) ou à gauche (-1) ; plein(z) : ce qui est percé"""
        f = lambda a: np.broadcast_to(np.asarray(a, float), (s.h, s.w)); s.L.append((M, f(z0), f(z1), peint, g, f(nx), plein)); return s
    def rend(s, ombre=.55):
        """l'image, la profondeur de chaque pixel (son Y au sol), et l'ombre qu'elle jette sur le sol"""
        haut = int(max(l[2][l[0]].max() if l[0].any() else 0 for l in s.L)); qui = np.full((s.h, s.w), -1); Z = np.zeros((s.h, s.w)); libre = np.ones((s.h, s.w), bool); sol = np.zeros((s.h, s.w), bool); boites = []
        for M, z0, z1, *_ in s.L:
            ys, xs = np.nonzero(M); boites.append((ys.min(), ys.max()+1, xs.min(), xs.max()+1, z0[M].min(), z1[M].max()) if len(ys) else None)
        for z in range(haut, -1, -1):
            for i, (M, z0, z1, _, _, _, plein) in enumerate(s.L):
                if boites[i] is None or not boites[i][4] <= z <= boites[i][5]: continue
                a, b, c, d, _, _ = boites[i]; m = M[a:b, c:d] & (z0[a:b, c:d] <= z) & (z <= z1[a:b, c:d])
                if plein is not None: m &= plein(z)[a:b, c:d]
                k = max(0, z-a); m = m[k:]; A = np.s_[a+k-z:b-z, c:d]
                if m.size: t = m & libre[A]; qui[A][t] = i; Z[A][t] = z; libre[A][t] = False
                if z % 3 == 0 and z: dy, dx = round(z*.26), round(z*.5); m0 = M[a:b, c:d] & (z0[a:b, c:d] <= z) & (z <= z1[a:b, c:d]); y1, x0 = min(s.h, b+dy), max(0, c-dx); sol[a+dy:y1, x0:d-dx] |= m0[:y1-a-dy, x0+dx-c:] if d-dx > 0 and y1 > a+dy else False
        vu = qui >= 0; im = np.zeros((s.h, s.w, 4), np.uint8); ys, xs = np.nonzero(vu); z = Z[vu].astype(int); G = np.minimum(ys+z, s.h-1); q = qui[vu]; prof = np.full((s.h, s.w), -1.); prof[vu] = G; dessus = np.zeros((s.h, s.w), bool); C = np.zeros((len(ys), 3))
        for i, (M, z0, z1, peint, g, nx, _) in enumerate(s.L):
            k = np.nonzero(q == i)[0]
            if len(k): a, b = G[k], xs[k]; d = z[k] >= np.floor(z1[a, b]-.001); dessus[ys[k], b] = d; C[k] = peint(dict(g=a, x=b, X=b+s.x, Y=a+s.y, Z=z[k], haut=d, face=~d, nx=nx[a, b], z1=z1[a, b]))
        # l'ombre d'une tour sur le mur d'à côté : on remonte vers la lumière
        noir = np.zeros(len(ys), bool)
        for k in range(5, 95, 5):
            a, b, c = np.clip(G-round(k*.26), 0, s.h-1), np.clip(xs+round(k*.5), 0, s.w-1), z+k
            for M, z0, z1, *_ in s.L: noir |= M[a, b] & (z0[a, b] <= c) & (c <= z1[a, b])
        C[noir] *= .74; im[vu] = np.concatenate([np.clip(C, 0, 255), np.full((len(ys), 1), 255)], 1).astype(np.uint8)
        gr = np.array([l[4] for l in s.L]+[-9])[qui]; trait = np.zeros((s.h, s.w), bool); P = np.where(vu, prof, -999)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            a, b, v = cale(P, dy, dx), cale(gr, dy, dx), cale(vu, dy, dx); trait |= vu & (~v | (((b != gr) & (a <= P)) | (a < P-9)))
        im[trait] = (0, 0, 0, 255); arete = dessus & ~trait & cale(~dessus & vu, -1, 0); im[arete, :3] = np.minimum(255, im[arete, :3]*1.22+8).astype(np.uint8); return Image.fromarray(im), prof+s.y, sol & ~vu
# ─── les matières ───
def ton(P, t): return arr(P)[np.clip(t, 0, len(P)-1).astype(int)].astype(float)
def macon(P, U_, W_, h=9, l=19, calme=1, g=5, dessus=None, plus=None, dalle=(13, 21)):
    """des pierres en rangs : U_ : le long du mur, W_ : en travers ; plus(q, u) : ce qu'on ajoute sur la face"""
    D = dessus or P
    def f(q):
        u, w = U_[q['g'], q['x']], W_[q['g'], q['x']]; d, c = V.maconnerie(u+3000, q['Z']+.0, g, h, l, calme); t = 2+np.clip(d, -1, 1)-(q['nx'] < -.35)+(q['nx'] > .35)*1; t = np.where(c, 0+(q['nx'] > .35), t); t = np.where((q['Z'] < 5) & ~c, np.maximum(0, t-1), t); a = ton(P, t); d, c = V.maconnerie(u+3000, w+800, g+2, dalle[0], dalle[1], 1); b = ton(D, np.where(c, 1, 3+np.clip(d, -1, 0))); a = np.where(q['haut'][:, None], b, a)
        return a if plus is None else plus(q, u, w, a)
    return f
def planches(P, U_, W_, lame=8, long=70, g=4, debout=False):
    """des planches : posées en travers (le dessus d'un pont) ; debout ou couchées, sur une face"""
    def f(q):
        u, w = U_[q['g'], q['x']], W_[q['g'], q['x']]; d, c = V.bois(w+500, u+3000, g, lame); a = ton(P, np.where(c, 0, 2+d+((np.floor((u+3000)/lame) % 3) == 1)*1-(H_[(np.floor((u+3000)/lame) % 97).astype(int), 7] < .25))); d, c = V.bois(u+500, q['Z'], g+1, 7) if not debout else V.bois(q['Z']+90, u+3000, g+1, 7); b = ton(P, np.where(c, 0, 1+d-(q['nx'] < -.35)+(q['nx'] > .35))); return np.where(q['haut'][:, None], a, b)
    return f
def uni(P, t=2, haut=3): return lambda q: ton(P, np.where(q['haut'], haut, t-(q['nx'] < -.35)+(q['nx'] > .35)))
def rangs(P, A_, R_, pas=(7, 13), g=3):
    """un toit pointu : des rangs de tuiles qui tournent ; A_ : l'angle fois le rayon, R_ : la distance au centre"""
    def f(q):
        u, v = A_[q['g'], q['x']], R_[q['g'], q['x']]; k = np.floor(v/pas[0]).astype(int); h = H_[k % 97, 3]*pas[1]; i = np.floor((u*20+h)/pas[1]).astype(int); n = np.sin(u); f_ = np.floor(v).astype(int) % pas[0]; r = H_[i % 97, k % 97]; t = 2+(n > .25)*1-(n < -.3)*1+np.where(r < .2, -1, np.where(r > .82, 1, 0)); return ton(P, np.where(f_ == 0, 0, np.where(np.floor(u*20+h).astype(int) % pas[1] == 0, np.maximum(0, t-2), t)))
    return f
