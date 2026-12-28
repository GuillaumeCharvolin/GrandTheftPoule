"""Les couvertures de toit, une pièce à la fois : une tuile, un bardeau, une planche a un seul ton, son trait dessous, un filet clair sur son bord, l'ombre du rang du dessus.
`VARIANTES` : les six essais pour les plaines (28/12, « j'aime pas vraiment le toit en paille ») ; python3 couvertures.py <png> : la planche, les mêmes maisons sous chaque toit.
`grain(t, u, v, g)` est appelé par `volumes.grain` : u le long du faîte, v en montant le toit (au pixel), depuis la gouttière ; sous 0, c'est la tranche du toit."""
import sys; sys.dont_write_bytecode = True
import functools
import numpy as np
import rochers as R_
@functools.lru_cache(None)
def hasard(g): return np.random.RandomState(g).rand(97, 97)
@functools.lru_cache(None)
def coupes(g, mini, maxi, n=900):
    """des pièces de largeurs inégales, rang par rang : (n° de la pièce, place dans la pièce, sa largeur)"""
    A = np.random.RandomState(g); I, F, W = (np.zeros((61, n), int) for _ in range(3))
    for k in range(61):
        x = -A.randint(0, maxi); i = 0
        while x < n:
            l = A.randint(mini, maxi+1); a, b = max(0, x), min(n, x+l)
            if b > a: I[k, a:b] = i; F[k, a:b] = np.arange(a, b)-x; W[k, a:b] = l
            x += l; i += 1
    return I, F, W
def ecaille(u, v, g):
    """la tuile plate au bout rond, un rang décalé sur l'autre"""
    a, b = 10, 8; k, f = v//b, v % b; U = u+(k % 2)*5; fu, i = U % a, U//a; p = np.array([3, 2, 1, 0, 0, 0, 0, 0, 1, 2])[fu]; sous = f < p; r = hasard(g)[(i*7) % 97, k % 97]
    d = np.where(r < .2, -1, np.where(r > .82, 1, 0)); d = np.where((f == p+1) & (fu > 1) & (fu < 8), d+1, d); d = np.where(f == b-1, d-1, d); return np.where(sous, -1, d), (f == p) | (fu == 0) & (f > 3)
def canal(u, v, g):
    """la tuile canal : des rangs bombés qui descendent, un creux sombre entre deux"""
    a, b = 9, 12; fu, c = u % a, u//a; V = v+(c % 2)*6; k, f = V//b, V % b; dos = (fu > 0) & (fu < 7); r = hasard(g)[(c*5) % 97, k % 97]; p = np.array([0, 1, 0, 0, 0, 0, 1, 0, 0])[fu]
    d = np.array([-1, 0, 1, 1, 0, 0, -1, -2, -2])[fu]+np.where(dos, np.where(r < .22, -1, np.where(r > .84, 1, 0)), 0); d = np.where(dos & (f == p+1) & (fu > 1) & (fu < 6), d+1, d); d = np.where(dos & (f == b-1), d-1, d); return d, (fu == 0) | dos & (f == p)
def fendu(u, v, g):
    """le bardeau fendu à la hache : des largeurs inégales, le bout pas tout à fait droit, le fil du bois"""
    b = 10; k, f = v//b, v % b; I, F, W = (t[k % 61, u % 900] for t in coupes(g, 6, 11)); H = hasard(g); r, s, z = H[I*3 % 97, k % 97], H[I*5 % 97, (k+9) % 97], H[I*11 % 97, (k+31) % 97]
    p = np.where(s < .5, 0, np.where(s < .82, 1, 2)); d = np.where(r < .24, -1, np.where(r > .74, 1, 0)); d = np.where((F == 2+(z*(W-3)).astype(int)) & (f > p+1+(z*3).astype(int)) & (f < b-1), d-1, d)
    d = np.where((f == p+1) & (F > 0), d+1, d); d = np.where(f == b-1, d-1, d); return np.where(f < p, -1, d), (f == p) | (F == 0) & (f > p)
def planches(u, v, g):
    """de longues planches, deux par pente, celles du haut sur celles du bas ; le fil, les nœuds, leurs clous"""
    b = 23; k, f = v//b, v % b; I, F, W = (t[k % 61, u % 900] for t in coupes(g, 8, 12)); H = hasard(g); r, s = H[I*3 % 97, k % 97], H[I*5 % 97, (k+9) % 97]; p = (s*3).astype(int)
    fil = hasard(g+3)[(u*7) % 97, ((v+(u*13) % 29)//7) % 97]; d = np.where(r < .25, -1, np.where(r > .72, 1, 0)); d = np.where((fil < .16) & (F > 1), d-1, np.where((fil > .9) & (F > 1), d+1, d)); d = np.where((F == 1) | (f == p+1), d+1, d); d = np.where(f >= b-2, d-1, d)
    clou = (f == p+5) & ((F == 2) | (F == W-2)); return np.where(clou, d-2, np.where(f < p, -1, d)), (f == p) | (F == 0) & (f > p)
def herbe(u, v, g):
    """le toit vert : de la terre sur l'écorce, l'herbe a repris ; des touffes, jamais des rangs"""
    v = np.maximum(v, 0); n = lambda c, e: np.asarray(R_.cellules(g+e, 700, 700, c, .5))[v % 700, u % 700]; C = n(19, 3)+n(9, 4)*.6; H = hasard(g+7); i, j = (u+(v//6 % 2)*5)//10, v//6; h = H[i % 97, j % 97]; x, y = (u+(j % 2)*5) % 10, v % 6; q = 2+(h*17 % 1*4).astype(int)
    d = np.where(C > .95, 1, np.where(C < -.95, -1, 0)); brin = (h < .5) & ((x == q) & (y < 4) | (x == q+2) & (y < 3)); pied = (h < .5) & (y == 0) & (x > q-2) & (x < q+4); return np.where(brin, d+1, np.where(pied, d-1, d)), np.zeros(u.shape, bool)
def bottes(u, v, g):
    """le chaume en couches épaisses, taillées en festons ; les brins descendent, jamais éparpillés"""
    b = 15; k, f = v//b, v % b; H = hasard(g); a = 22; U = u+(k % 2)*11; F = U % a; m = np.minimum(F, a-1-F); p = np.array([4, 3, 2, 2, 1, 1, 0, 0, 0, 0, 0])[m]; s = H[(u*7) % 97, k % 97]; s2 = H[(u*7+31) % 97, k % 97]
    d = np.where(s < .3, -1, np.where(s > .8, 1, 0))*(f > p+3+(s2*5).astype(int)); d = np.where((f > p) & (f < p+3), d+1, d); d = np.where(f >= b-3, d-1, d); return np.where(f < p, -2, d), (f == p) & (H[(u//2*3) % 97, k % 97] > .08)
SORTES = dict(ecaille=ecaille, canal=canal, fendu=fendu, planches=planches, herbe=herbe, bottes=bottes)
def grain(t, u, v, g):
    u, v = np.floor(u).astype(int)+90, np.floor(v).astype(int); d, c = SORTES[t](u, v+(1200 if t in ('herbe',) else 0), g); tranche = v < 0
    if t == 'herbe': frange = v >= -2-(hasard(g+2)[(u*3) % 97, 5]*5).astype(int); return np.where(tranche, np.where(frange, d-1+(v > -2), -2), d), c      # l'herbe retombe sur la terre
    return np.where(tranche, -1, d), c & ~tranche
def variantes():
    from arbres import gam
    import porte34 as Q
    return dict(
        A=('tuiles vertes, comme les tours', dict(toit=Q.PAYS['plaines'][0], t='ecaille', b=3, faite='tuile', clair=0)),
        B=('bardeaux de chêne', dict(toit=gam('3a2114 5e3820 855230 ae7242 d49a5e'), t='fendu', b=4, faite='poutre')),
        C=('longues planches', dict(toit=gam('4a2c18 744826 9c6636 c48a4c e6b470'), t='planches', b=3, faite='poutre')),
        D=('tuiles rondes de terre cuite', dict(toit=gam('4a2018 7a3822 a6552e cc7c46 e8aa70'), t='canal', b=4, faite='tuile', clair=0)),
        E=("toit d'herbe", dict(toit=gam('2c2a18 3e5a22 5c8428 82aa36 b4d058'), t='herbe', b=7, faite='aucun')),
        F=('paille refaite, plus sombre, en festons', dict(toit=gam('2e2014 4e3820 74562e 9a7840 c4a060'), t='bottes', b=6, faite='bottes')))
def pose(k):
    """met la couverture k sur les bâtiments des plaines, le temps d'une planche"""
    import facades as F; F.PAYS['plaines'].update(variantes()[k][1])
def fleurit(im):
    """des fleurs sur le toit d'herbe : trois pixels, espacées, jamais sur un trait"""
    T = variantes()['E'][1]['toit'][2:4]; a = np.array(im); ok = np.zeros(a.shape[:2], bool)
    for c in T: ok |= (a[..., :3] == np.array(c[:3])).all(-1)
    P = []; R = np.random.RandomState(4)
    for y, x in R.permutation(np.argwhere(ok)):
        if 2 < x < a.shape[1]-3 and 2 < y < a.shape[0]-3 and ok[y-1:y+2, x-1:x+2].all() and all(abs(x-i)*.6+abs(y-j) > 11 for j, i in P): P.append((y, x)); c = ((232, 72, 60), (244, 236, 214), (250, 206, 72))[len(P) % 3]; a[y, x, :3] = c; a[y, x+1, :3] = c; a[y-1, x, :3] = [min(255, v+14) for v in c]; a[y+1, x, :3] = variantes()['E'][1]['toit'][1][:3]
    from PIL import Image; return Image.fromarray(a)
def planche(cles='ABCDEF'):
    from PIL import Image
    import facades as F, village as V, monde as M, arbres as A
    from base import ecrit
    H = 206; o = A.herbe(640, H*len(cles)+4).convert('RGBA')
    for j, k in enumerate(cles):
        pose(k); x = 8; y = (j+1)*H-10
        for n in (('maison', 1, 'plaines', 0), ('maison', 2, 'plaines', 2), ('maison', 2, 'plaines', 1), ('taverne', 2, 'plaines', 0)):
            q = V.BATIMENTS[n[0]](*n[1:])[0]; q = q.crop(q.getbbox()); q = fleurit(q) if k == 'E' else q; o.alpha_composite(q, (x, y-q.height)); x += q.width+10
        M.pose_(o, 628, y, M.Q('hugo_ferrand'), 'S'); ecrit(o, 8, y-H+16, f'{k} : {variantes()[k][0]}', 11)
    return o.convert('RGB')
if __name__ == '__main__': import couvertures; i = couvertures.planche(*sys.argv[2:]); i.resize((i.width*2, i.height*2), 0).save(sys.argv[1])
