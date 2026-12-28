"""Sculpter : une statue, une ancre, un poisson ne se collent pas à plat, ils se modèlent (R, 28/12 : « l'ours est un peu brouillon », « l'ancre est trop simple », « le poisson sort un peu de nulle part »).
On pose des boules, chacune sa place et sa profondeur ; celle de devant cache l'autre, un trait sombre les sépare, et une seule lumière (en haut à droite) leur donne leurs cinq tons. Les détails (yeux, truffe, griffes) se posent ensuite à la main.
python3 sculpture.py out.png : les pièces, côte à côte"""
import sys; sys.dont_write_bytecode = True
import functools, math
import numpy as np
from PIL import Image
LUM = np.array((.5, -.62, .6)); SEUILS = (-.08, .3, .62, .87)
def gam_(t):
    from arbres import gam
    return gam(t)
def boules(a, x, y, P, T, seuils=SEUILS, usure=0., trait=True, lignes=1.3):
    """P : des boules (groupe, dx, dy, rx, ry, z, rz, angle) ; dx, dy : son milieu, vers la droite et vers le haut depuis (x, y) ; z : vers nous. Rend (ce qui est peint, le groupe de chaque pixel, les tons)"""
    from dehors import autour, rgb, grille
    Y, X = grille(a); Z = np.full(X.shape, -1e9); G = np.full(X.shape, -1); N = np.zeros(X.shape+(3,))
    for g, dx, dy, rx, ry, z, *r in P:
        rz = r[0] if r else min(rx, ry); w_ = math.radians(r[1]) if len(r) > 1 else 0; c, s = math.cos(w_), math.sin(w_); p, q = X-x-dx, Y-y+dy; u, v = (p*c+q*s)/rx, (-p*s+q*c)/ry; d = u*u+v*v; m = d < .985; w = np.sqrt(np.clip(1-d, 0, 1)); h = z+rz*w; m &= h > Z
        nu, nv, nz = u/rx, v/ry, w/rz; n = np.stack((nu*c-nv*s, nu*s+nv*c, nz), -1); n /= np.maximum(1e-6, np.linalg.norm(n, axis=-1, keepdims=True)); Z[m], G[m], N[m] = h[m], g, n[m]
    f = G >= 0; f &= sum(np.roll(f, d_, (0, 1)).astype(int) for d_ in ((1, 0), (-1, 0), (0, 1), (0, -1))) > 1; G = np.where(f, G, -1); k = np.digitize(N@(LUM/np.linalg.norm(LUM)), seuils)
    if usure: from place import tire; k = np.where((tire(X//3, Y//2) < usure) & (k > 0), k-1, k)      # martelé, piqué par le temps
    if trait: a[autour(f) & ~f] = (0, 0, 0, 255)
    a[f, :3] = rgb(T)[k][f]; a[f, 3] = 255; l = np.zeros(f.shape, bool)
    for d_ in ((1, 0), (-1, 0), (0, 1), (0, -1)): l |= f & (np.roll(G, d_, (0, 1)) != G) & (np.roll(Z, d_, (0, 1)) > Z+lignes)
    a[l, :3] = (rgb(T)[0]*.62).astype(int); return f, G, k
def chaine(g, L, n=14):
    """un membre, une corde, une tige : des boules qui se suivent. L : (dx, dy, rayon, z)"""
    L = np.array(L, float); t = np.linspace(0, len(L)-1, n*(len(L)-1)+1); return [(g, *(np.interp(t_, range(len(L)), L[:, i]) for i in (0, 1)), *(np.interp(t_, range(len(L)), L[:, 2]),)*2, np.interp(t_, range(len(L)), L[:, 3])) for t_ in t]
def points(a, x, y, L, T):
    """des détails posés à la main : (dx, dy, des lettres) ; k : le noir, sinon un ton"""
    from dehors import rgb
    for dx, dy, s in L:
        for i, c in enumerate(s):
            if c != '.': a[y-dy, x+dx+i, :3] = 0 if c == 'k' else rgb(T)[int(c)]
# ─── les bêtes des fontaines : la façon du renard (validé), élégante et subtile (R, 28/12 : « fais le visage un peu comme le renard, ce n'est pas mignon pour être mignon, c'est élégant et subtil »).
# Une tête en masque, le front moyen, les joues claires qui descendent en pointe vers la truffe, deux petits yeux sombres ; un corps assis bien droit, en longs pans, les pattes séparées d'un trait. On n'écrit que la moitié gauche des têtes.
TETES = {
 'montagnes': ('..kkk.....', '.kEEEkkkkk', 'kEAAEEEEEE', 'kDAACCCCCC', '.kDCCCCCCC', '.kCCCCCCCC', '.kCCCAACCC', '.kCCCAACCC', '.kECCCCCCC', '.kEECCCCEE', '..kEECCEAA', '..kEEECEEA', '...kEEEEEA', '....kkEEEE', '......kkkk'),
 'port': ('..kk..kkk', '.kEEkkEEE', '.kDAECCCC', '..kDCCCCC', '..kCCCCCC', '..kCCAACC', '..kCCAACC', '..kECCCCC', '..kEECCCC', '...kEECCA', '....kEEEA', '.....kEEE', '......kkk')}
CORPS_ = {
 'montagnes': ('.....kBCDEEEDDEk.....', '....kBCDDEEEDDDEk....', '....kBCDDEEEDDDEk....', '...kBCCDDDEDDDDDEk...', '...kBCCDDDEDDDDDEk...', '..kBCCCDDDDDDDDDDEk..', '..kBCCCDDDDDDDDDDEk..', '..kBCCkCDDDDDDkDDEk..', '.kBBCCkBCDDDDCkDDDEk.', '.kBBCCkBCDDDDCkDDDEk.', '.kBBCCkBCDkDDCkDDDEk.', '.kBBCCkBCDkDDCkDDDEk.', '.kABBCkBCDkDDCkDDDDk.', '.kABBkBCDDkDDDCkDDDk.', '..kABkBCDEkDDEDkDDk..', '...kkkkkkkkkkkkkkk...'),
 'port': ('.....kCEEEDk...........', '.....kCEEEDk...........', '....kBCEEEDDk..........', '....kBCDEEDDk..........', '....kBCDEEDDk..........', '...kBCCDEEDDDk.........', '...kBCCDDEDDDk....kkk..', '...kBCCDDEDDDk...kDEEk.', '..kBCCCDDEDDDDk..kDDEEk', '..kBCCCDDEDDDDk...kDDEk', '..kBCCDDDDDDDDk...kCDEk', '..kBCCDDDDDDDDk..kkCDEk', '..kBCCkCDDDCkDDk.kCDDEk', '..kBCCkBCkDCkDDkkCCDDk.', '..kABCkBCkDCkDDkBCDDk..', '..kABBkBCkDCkCCkBCDk...', '...kkkBCDkDDDkkkkkk....', '.....kkkkkkkkk.........')}
POISSON_ = ('..........kkkkkk........', 'kkk.....kkEEEEEEkkk.....', 'kEDkk.kkDEDDEDDEEEEkk...', '.kDDDkDDCDDCDDCDBEEEDk..', '..kCDDDCCDCCDCCDBDAAEDk.', '.kCDCkCCBCCBCCBCBDDDDkk.', 'kCCkk.kkBBCBBCBBCDDDCk..', 'kkk.....kkBBBBBCCCkkk...', '..........kkkkkkkk......')
def bete(a, x, y, pays, T):
    """l'ours ou le vison, assis (x : son milieu, y : ses pieds)"""
    from dehors import lettres, T_, rgb
    C = CORPS_[pays]; n = max(len(l) for l in C); d = n//2-C[0].index('E')-1 if pays == 'port' else 0; lettres(a, x+d, y, C, T_('ABCDE', T)); H = TETES[pays]; m = len(H[0]); G = [l+l[-2::-1] for l in H]; G = [''.join('D' if q == 'C' and i > m+1 else q for i, q in enumerate(l)) for l in G]; lettres(a, x, y-len(C)+1, G, T_('ABCDE', T))
OURSON = (('..kkk...', '.kEEEkkk', '.kDAAEEE', '.kDACCCC', '..kCCCCC', '..kCCACC', '..kCCACC', '..kECCCC', '..kEECCE', '...kEECA', '....kEEE', '.....kkk'),
          ('...kCDEEEDk...', '..kBCDEEEDDk..', '..kBCDDEEDDk..', '.kBCCDDEEDDDk.', '.kBCCDDDEDDDk.', '.kBCkCDDDCkDDk', 'kBCCkCDkDCkDDk', 'kBBCkCDkDCkDDk', '.kBCkCDkDCkDk.', '..kkkkkkkkkkk.'))
def ourson(a, x, y, T):
    """le petit de l'ourse, assis comme elle"""
    from dehors import lettres, T_
    H, C = OURSON; lettres(a, x, y, C, T_('ABCDE', T)); lettres(a, x, y-len(C)+2, [''.join('D' if q == 'C' and i > len(l) else q for i, q in enumerate(l+l[-2::-1])) for l in H], T_('ABCDE', T))
def ours(a, x, y, T): bete(a, x, y, 'montagnes', T)
def vison(a, x, y, T, P=None):
    """le vison assis, une patte posée sur le poisson qu'il vient de prendre (P : le bronze du poisson)"""
    from dehors import lettres, T_
    bete(a, x, y-3, 'port', T); lettres(a, x+3, y+1, POISSON_, T_('ABCDE', P or T)); lettres(a, x-1, y-4, ('kCDEk', 'kCDEk', 'kDDEk', '.kkk.'), T_('ABCDE', T))
VERT2 = '0e2630 1a4450 2c6a78 549aa0 a4dcd4'      # le poisson : le même bronze, une patine plus bleue
if __name__ == '__main__':
    from dehors import vide, gam
    from fontaines import BRONZE, bete as renard, abeille
    T = gam(BRONZE); a = vide(170, 50); a[:] = (110, 110, 112, 255); renard(a, 22, 42, 'plaines', 30); ours(a, 62, 42, T); vison(a, 100, 42, T, gam(VERT2)); abeille(a, 146, 40, T); Image.fromarray(a.astype(np.uint8)).resize((1700, 500), 0).save(sys.argv[1])
