"""Les couvertures de toit, une pièce à la fois : une tuile, un bardeau, une planche a un seul ton, son trait dessous, un filet clair sur son bord, l'ombre du rang du dessus.
`USAGES` : les quatre toits des plaines, choisis par l'utilisateur ; un bâtiment dit le sien par `@facades.usage('metier')`, sans rien c'est une maison. python3 couvertures.py <png> : la planche.
`grain(t, u, v, g)` est appelé par `volumes.grain` : u le long du faîte, v en montant le toit (au pixel), depuis la gouttière ; sous 0, c'est la tranche du toit."""
import sys; sys.dont_write_bytecode = True
import functools
import numpy as np
from arbres import gam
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
SORTES = dict(ecaille=ecaille, canal=canal, fendu=fendu, planches=planches)
def grain(t, u, v, g): u, v = np.floor(u).astype(int)+90, np.floor(v).astype(int); d, c = SORTES[t](u, v, g); return np.where(v < 0, -1, d), c & (v >= 0)
# le toit dit le royaume, et aux plaines, à quoi sert le bâtiment (R, 28/12 : « A, B, C, D sont super beau, je pense que D c'est le meilleur pour les maisons de base, mais ce serait dommage de pas utilisé A, B et C ailleurs »)
TERRE = dict(toit=gam('4a2018 7a3822 a6552e cc7c46 e8aa70'), t='canal', b=4, faite='tuile', clair=0)      # les maisons : des tuiles rondes de terre cuite
CHENE_ = dict(toit=gam('3a2114 5e3820 855230 ae7242 d49a5e'), t='fendu', b=4, faite='poutre')      # la taverne, les ateliers, et tout ce qui n'est à aucun royaume (la guilde, l'auberge) : des bardeaux de chêne
LONGUES = dict(toit=gam('4a2c18 744826 9c6636 c48a4c e6b470'), t='planches', b=3, faite='poutre')      # les granges et les moulins : de longues planches
VERNIES = dict(toit=gam('0a2c16 12481f 1c6a30 2f8c44 58b060'), t='ecaille', b=3, faite='tuile', clair=0)      # ce qui est au roi : les tuiles vertes des tours
USAGES = dict(maison=TERRE, metier=CHENE_, recolte=LONGUES, roi=VERNIES)
def planche():
    """chaque toit sur les bâtiments qui le portent"""
    from PIL import Image
    import village as V, monde as M, arbres as A
    from base import ecrit
    L = (('les maisons : tuiles rondes de terre cuite', ('maison', 1, 'plaines', 0), ('maison', 2, 'plaines', 2), ('maison', 2, 'plaines', 1), ('maison', 3, 'plaines', 3)), ('la taverne, les ateliers, la guilde : bardeaux de chêne', ('taverne', 2, 'plaines', 0), ('outilleur', 2, 'plaines', 0), ('maison', 2, 'hors', 0)),
         ('les granges et les moulins : longues planches', ('grange', 1, 'plaines', 0), ('moulin_pont',)), ('ce qui est au roi : tuiles vertes', ('caserne', 2, 'plaines', 0), ('noble', 3, 'plaines', 1), ('ecurie', 2, 'plaines', 0))); o = []
    for titre, *B in L:
        I = []
        for n in B:
            if n[0] == 'moulin_pont': import moulin_pont as MP; q = MP.piece(2, 0)[0]
            else: q = {'noble': V.usage('roi')(V.maison_nue), 'ecurie': V.usage('roi')(V.grange.__wrapped__)}.get(n[0], V.BATIMENTS.get(n[0]))(*n[1:])[0]
            I.append(q.crop(q.getbbox()))
        h = max(q.height for q in I)+34; r = A.herbe(640, h).convert('RGBA'); x = 8
        for q in I: r.alpha_composite(q, (x, h-8-q.height)); x += q.width+12
        if x < 610: M.pose_(r, 622, h-8, M.Q('hugo_ferrand'), 'S')
        ecrit(r, 8, 5, titre, 11); o.append(r)
    f = Image.new('RGB', (640, sum(r.height for r in o))); y = 0
    for r in o: f.paste(r.convert('RGB'), (0, y)); y += r.height
    return f
if __name__ == '__main__': import couvertures; i = couvertures.planche(); i.resize((i.width*2, i.height*2), 0).save(sys.argv[1])
