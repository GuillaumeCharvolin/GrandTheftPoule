"""Un bâtiment du port posé dans l'eau est un navire (décidé, 27/12). Vu de l'intérieur : une `Salle` qui a la forme d'une coque, la proue à droite, la poupe à gauche ; des membrures, des hublots, un mât par travée, une passerelle pour porte.
Les trois stades : 1, tout en bois ; 2, du lest et un foyer de pierre le long de la coque ; 3, les membrures et le plat-bord ferrés, le pont doublé de dalles sous le feu. Chaque stade ajoute une travée, donc un mât.
Les meubles, les postes et les gens s'y posent comme dans n'importe quelle salle (`salle.py`). python3 navire.py <png> <stade> : une coque vide."""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from volumes import NOIR, OR, rondin, tour
import meubles as M
PONT = gam('483022 664630 805c3c 98744e b48e64'); BORD = gam('3a2418 5a3a24 7a5232 966a42 b48858'); MER = gam('0e3c64 1c5c8c 2f7fb0 5aa8d0 a8dcf0'); CORDE = gam('5a4420 8a6c38 b89858 d8bc80 f0dcac')
PROUE, POUPE = 138, 30      # la longueur de la pointe ; celle des coins arrondis de l'arrière
class Navire(Salle):
    """comme `Salle` ; X : où la coque commence à se resserrer"""
    def __init__(s, W, H, porte, hublots, mats, feux=(), tissu=VERT, accent=OR, stade=1):
        s.W, s.H, s.porte, s.fenetres, s.feux, s.tissu, s.accent, s.stade, s.mains = W, H, porte, hublots, feux, tissu, accent, stade, []; s.X = W-PROUE; s.pointe = (FOND+H+HAUT-9)/2; V = s.fond_, s.avant
        s.L = [pave(0, W, FOND, H+90, -5, 0, PONT, lame=7, long=74, g=1, dt=s.sol, graine=4)]; P = lambda a, y0, y1, z0, z1, m, t='bois', g=2, **k: s.L.append(pave(a, a+p, y0, y1, z0, z1, m, t, g=g, **k)); f = lambda x: round(s.fond_(x)); v = lambda x: round(s.avant(x))
        x = 0
        while x < W:      # colonne par colonne : la coque suit sa courbe
            p = 1 if x < POUPE or x >= s.X else min(20, s.X-x); y, w = f(x+p/2), v(x+p/2); ombre = -(x >= s.X+30)+(x < POUPE)*0; passe = porte[0] <= x < porte[1]
            if y-HAUT < w-HAUT+4:
                P(x, y-9, y, 0, HAUT, BORD, lame=8, long=58, graine=7, dt=1+ombre); P(x, y-9, y+3, 0, 7, FONCE, g=3, dt=1+ombre, graine=3, pied=1); P(x, y-9, y+3, HAUT-13, HAUT-7, FONCE, g=4, dt=1+ombre, graine=5, pied=1)      # le bordé, la serre du bas, celle du haut
                P(x, y-9, y, HAUT, HAUT+1, FONCE, lame=4, g=5, sans_ombre=1, graine=2)
            if porte[0] <= x < porte[1] or x < porte[0] < x+p or x < porte[1] < x+p:
                for a, b in ((x, porte[0]), (porte[1], x+p)): b > a and s.L.append(pave(a, b, w, w+9, HAUT-1, HAUT, FONCE, lame=4, g=5, pied=999, sans_ombre=1, dt=-1))
            else: P(x, w, w+9, HAUT-1, HAUT, FONCE, lame=4, g=5, pied=999, sans_ombre=1, dt=-1)
            x += p
        s.L.append(pave(0, MUR, f(0)-9, v(0)+9, HAUT-1, HAUT, FONCE, lame=4, axe='y', g=5, pied=999, sans_ombre=1, dt=-1))
        for x in range(40, W-46, 58):      # les membrures, plus épaisses au pied
            if all(abs(x-h) > 15 for h in hublots): s.membrure(x, f(x))
        for x in hublots: s.pose(0, hublot(x, f(x), 36))
        if stade > 1: s.lest()
        for x, y in mats: s.pose(y, mat(x, y, stade))
        if stade == 3: s.fers()
    def fond_(s, x):
        """le pied de la coque au fond, selon x"""
        u = max(0, (x-s.X)/PROUE); w = max(0, (POUPE-x)/POUPE); return FOND+(s.pointe-FOND)*min(1, u)**2.1+14*w**2
    def avant(s, x):
        """le pied de la coque devant nous (on n'en voit que le dessus)"""
        u = max(0, (x-s.X)/PROUE); w = max(0, (POUPE-x)/POUPE); y = s.H+HAUT-9; return y-(y-s.pointe)*min(1, u)**2.1-22*w**2
    def membrure(s, x, y):
        g = M.groupe(); L = [pave(x-3, x+3, y, y+4, 0, HAUT-7, FONCE, axe='z', g=g, dt=1), pave(x-3, x+3, y, y+8, 0, 5, FONCE, axe='y', g=g, dt=1), taille([(1, 0, 0, x+3), (-1, 0, 0, -x+3), (0, 1, .8, y+4+5*.8+3), (0, -1, 0, -y), (0, 0, 1, 12), (0, 0, -1, -4)], FONCE, 'bois', g, axe=(0, 0, 1), dt=1), pave(x-3, x+3, y, y+7, HAUT-13, HAUT-7, FONCE, axe='y', g=g, dt=1)]
        s.stade == 3 and L.extend(M.ferrure(M.ferrure([], x-4, x+4, y+5, HAUT-28, HAUT-24, g), x-4, x+4, y+5, 17, 21, g)); s.pose(1, L)
    def lest(s, l=12):
        """le lest de pierre, calé le long de la coque par une lisse"""
        x = MUR
        while x < s.W and s.fond_(x) < s.avant(x)-HAUT+6:
            p = 1 if x < POUPE or x >= s.X else min(20, s.X-x); y = round(s.fond_(x+p/2))+3; s.L += [pave(x, x+p, y, y+l, 0, .3, DALLE, 'maconne', g=1, h=l, l=25, graine=9, pied=0, y00=y), pave(x, x+p, y+l-1, y+l, 0, .35, FONCE, 'uni', g=1, dt=-3, pied=0), pave(x, x+p, y+l, y+l+4, 0, .4, FONCE, 'bois', g=1, dt=-1, graine=5, pied=0), pave(x, x+p, y+l+4, y+l+5, 0, .45, FONCE, 'uni', g=1, dt=-3, pied=0)]; x += p
    def fers(s):
        """au stade 3 : des agrafes de fer sur le plat-bord"""
        [s.L.append(pave(x, x+(p := 1 if x < POUPE or x >= s.X else 2), round(s.fond_(x+.5))+1, round(s.fond_(x+.5))+3.6, HAUT-11.4, HAUT-8.6, FER, 'uni', g=4, dt=-1-(x >= s.X+30), pied=1)) for x in [*range(MUR, POUPE), *range(POUPE, s.X, 2), *range(s.X, s.W)] if s.fond_(x) < s.avant(x)]      # un cerclage de fer tout le long
        for x in range(52, s.X, 116):
            if not s.porte[0]-20 < x < s.porte[1]+6: s.L.append(clou_(pave(x, x+13, s.H+HAUT-6, s.H+HAUT-2, HAUT-1, HAUT+.5, FER, 'uni', g=6, pied=999, sans_ombre=1, dt=-2)))
            s.L.append(clou_(pave(x+30, x+43, FOND-7, FOND-3, HAUT, HAUT+1.5, FER, 'uni', g=6, sans_ombre=1, dt=-2)))
    def sol(s, X, Y):
        """le jour des hublots sur le pont (des ronds en biais), et des taches"""
        h, w = X.shape; C = R_.cellules(8, w, h, 21, .4)+R_.cellules(9, w, h, 9, .4)*.5; d = np.where(C > 1.25, 1, np.where(C < -1.25, -1, 0))
        for a in s.fenetres: y = Y-s.fond_(a); d[(((X+y*.5-a)/9)**2+((y-26)/12)**2 < 1)] = 3
        return d
    def tapis(s):
        """la passerelle : des planches clouées sur deux longerons, puis le tapis du royaume"""
        a, b = s.porte; y = s.H-9; s.L += [pave(a, b, y, s.H+90, 0, .8, PONT, 'bois', axe='x', lame=5, g=1, pied=0, dt=1)]+[pave(c, c+3, y, s.H+90, .8, 2, FONCE, axe='y', g=1, pied=0) for c in (a, b-3)]; super().tapis()
    @functools.cached_property
    def fond(s):
        im, pied = Salle.fond.func(s); a = np.array(im); Y, X = np.mgrid[0:s.H, 0:s.W]; f = np.array([round(s.fond_(x+.5)) for x in range(s.W)]); v = np.array([round(s.avant(x+.5)) for x in range(s.W)]); dehors = (Y < f[X]-HAUT-10) | (Y > v[X]-HAUT+8) | (f[X]-HAUT >= v[X]-HAUT+4); dehors &= ~((X >= s.porte[0]) & (X < s.porte[1]) & (Y > s.H-20)); a[dehors] = N
        pied = np.where(dehors, 999, pied); return Image.fromarray(a).copy(), pied
def hublot(x, y, z, r=9):
    """un hublot rond : un cercle de laiton boulonné, le ciel et la mer derrière"""
    g, q = M.groupe(), M.groupe(); C = lambda R, a, b: [(0, 1, 0, y+a), (0, -1, 0, -y+b), *[(math.cos(math.radians(t)), 0, math.sin(math.radians(t)), x*math.cos(math.radians(t))+z*math.sin(math.radians(t))+R) for t in np.arange(0, 360, 22.5)]]
    return [taille(C(r+2.6, 2, 2), FONCE, 'uni', M.groupe(), dt=1), M.clous([taille(C(r+.6, 3, 2), LAITON, 'uni', g, dt=1)], *((x-.5+(r-.6)*math.cos(t), y+3, z+.5+(r-.6)*math.sin(t)) for t in np.arange(math.pi/8, 6.2, math.pi/4)), m=LAITON)[0], taille(C(r-2, 3.4, 2), M.CIEL, 'vitre', q), taille(C(r-2, 3.6, 2)+[(0, 0, 1, z-1)], MER, 'uni', q, dt=lambda X, Y: np.where(np.floor(X*.5+Y).astype(int) % 5 == 0, 1, 0))]
LAITON = gam('4a2c08 7e5010 b07c20 d8a840 f8dc8c')
def mat(x, y, stade=1, r=8):
    """un mât qui traverse le pont : son pied cerclé, une corde lovée autour ; des frettes de fer au stade 3"""
    g = M.groupe(); k = .62; L = [tour(x, y-r*k, 0, HAUT-1, ((0, r), (90, r-.6)), BORD, 'douves', g=g, k_=k, pas=40, dt=1, fond=1), tour(x, y-r*k, HAUT-1, HAUT, ((0, r-.5), (90, r-.5)), FONCE, 'uni', g=g, k_=k, dt=-1), tour(x, y-r*k, HAUT, HAUT+.2, ((0, r*.55), (90, r*.55)), FONCE, 'uni', g=g, k_=k, dt=0), tour(x, y-r*k, 0, 5, ((0, r+4), (5, r+3)), FONCE, 'douves', g=M.groupe(), k_=k, dt=1, fond=1)]
    L += [tour(x, y-r*k, z, z+2.6, ((0, r+1.4), (99, r+1.4)), CORDE, 'uni', g=(q := M.groupe()), k_=k, dt=lambda X, Y: np.where(np.floor(X*1.3+Y).astype(int) % 3 == 0, -1, 0)) for z in (26, 29, 32)]
    if stade > 1: L += [tour(x, y-r*k, z, z+4, ((0, r+1), (99, r+1)), FER, 'uni', g=M.groupe(), k_=k) for z in ((14, 46) if stade == 3 else (14,))]
    return L
def salle_ou_navire(mats=(), **k):
    """la même pièce, à terre ou dans une coque : `fenetres` deviennent des hublots, `poteaux` des membrures"""
    return Navire(k['W'], k['H'], k['porte'], k['fenetres'], mats, k['feux'], k['tissu'], k['accent'], k['stade']) if mats else Salle(k['W'], k['H'], k['porte'], k['fenetres'], k['poteaux'], k['feux'], k['tissu'], k['accent'], k['stade'], k.get('cote'), roche=k.get('roche', 0))
if __name__ == '__main__':
    e = int(sys.argv[2]); W = 500+116*(e-1); S = Navire(W, 352, (220, 260), [70+116*k for k in range(2+e)], [(150+150*k, 250) for k in range(e)], stade=e); S.tapis(); a = S.image([]); a.resize((a.width*3, a.height*3), 0).convert('RGB').save(sys.argv[1])
