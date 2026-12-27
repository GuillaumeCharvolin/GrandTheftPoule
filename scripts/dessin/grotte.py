"""Une salle creusée dans la roche : la même `Salle`, mais ses murs sont la paroi, au bord irrégulier. Pour la salle du trône des montagnes et les grottes des bandits.
taille : combien la paroi ondule (une caverne, 12 ; une salle taillée, 4) ; sol : 'roche' (une caverne) ou 'dalles' (une salle). python3 grotte.py <png> : vide."""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from volumes import NOIR, OR, hasard
import meubles as M
ROCHE = gam('2a282c 45424a 66626a 8a868a b0aaa6')
class Grotte(Salle):
    def __init__(s, W, H, porte, feux=(), tissu=VERT, accent=OR, stade=1, ondule=12, sol_='roche', graine=5, cote=None):
        s.W, s.H, s.porte, s.fenetres, s.feux, s.tissu, s.accent, s.stade, s.mains, s.cote = W, H, porte, [], feux, tissu, accent, stade, [], cote; r = hasard(graine); o = ondule
        def bord(k, n, pas):      # une ligne brisée : des pans de roche, plus ou moins longs
            X, V, x, i = [], [], -10, 0
            while x < n+40: X.append(x); V.append(r[i % 97, k]*o); x += pas*(.55+r[i % 97, k+9]); i += 1
            return np.interp(np.arange(n), X, V)
        coin = lambda n: np.maximum(0, 1-np.minimum(np.arange(n), n-1-np.arange(n))/(16+o*2.4))**2*(6+o*1.6)      # les coins arrondis
        s.F = np.round(FOND+bord(1, W, 26)*.8+coin(W)).astype(int); s.G = np.round(MUR+bord(2, H+HAUT+4, 24)).astype(int); s.D = np.round(W-MUR-bord(3, H+HAUT+4, 24)).astype(int); s.V = np.round(H+HAUT-9-bord(4, W, 26)*.7-coin(W)).astype(int)
        if porte[1] > porte[0]: s.V[porte[0]-14:porte[1]+14] = H+HAUT-9
        if cote: a, b = cote[1]+HAUT+3, cote[2]+HAUT+3; (s.G if cote[0] == 'G' else s.D)[a:b] = 0 if cote[0] == 'G' else W
        f = dict(m=TERRE, t='terre') if sol_ == 'roche' else dict(m=DALLE, t='maconne', h=15, l=31, calme=1, dt=s.sol)
        s.L = [pave(0, W, FOND, H+90, -5, 0, g=1, graine=4, **f)]; x = 0
        while x < W:
            p = 1
            while x+p < W and s.F[x+p] == s.F[x]: p += 1
            y = int(s.F[x]); pente = s.F[min(W-1, x+6)]-s.F[max(0, x-6)]; s.L.append(pave(x, x+p, y-9, y, 0, HAUT+2.9, ROCHE, 'roche', graine=3, g=2, dt=1-(pente > 3)-(pente > 9)+(pente < -4), ombre=1)); s.L.append(pave(x, x+p, y-90, y, HAUT+2.96, HAUT+3, ROCHE, 'roche', graine=9, g=5, sans_ombre=1, dt=-2, l=26, h=20)); x += p
        H2 = H+HAUT+3
        for y in range(FOND-60, H2):
            for a, b in ((0, s.G[y]), (s.D[y], W)): a < b and s.L.append(pave(a, b, y, y+1, HAUT+2.96, HAUT+3, ROCHE, 'roche', graine=9, g=5, pied=999, sans_ombre=1, dt=-2, l=26, h=20))
        x = 0
        while x < W:
            p = 1
            while x+p < W and s.V[x+p] == s.V[x] and x+p not in porte: p += 1
            if not porte[0] <= x < porte[1]: s.L.append(pave(x, x+p, int(s.V[x]), H+90, HAUT+2.96, HAUT+3, ROCHE, 'roche', graine=9, g=5, pied=999, sans_ombre=1, dt=-2, l=26, h=20))
            x += p
        s.libre = lambda x, y: s.F[int(x)] < y and s.G[int(y)] < x < s.D[int(y)]
    def sol(s, X, Y):
        h, w = X.shape; C = R_.cellules(8, w, h, 21, .4)+R_.cellules(9, w, h, 9, .4)*.5; F = s.F[np.clip(np.floor(X).astype(int), 0, s.W-1)]; return np.where(C > 1.15, 1, np.where(C < -1.1, -1, 0))-(Y < F+7)
class Tente(Salle):
    """l'intérieur d'une tente : la toile monte tout autour jusqu'au mât, on n'en voit que le fond ; les perches se croisent en haut"""
    def __init__(s, W, H, porte, feux=(), tissu=VERT, accent=OR):
        s.W, s.H, s.porte, s.fenetres, s.feux, s.tissu, s.accent, s.stade, s.mains, s.cote = W, H, porte, [], feux, tissu, accent, 0, [], None; c = W/2; T = gam('6a543a 947a56 baa078 d8c49c f0e2c0')
        s.L = [pave(0, W, FOND, H+90, -5, 0, TERRE, 'terre', g=1, graine=4)]; R = W/2-7; pli = lambda x: int(math.floor((x-c)/R*7+40)) % 2
        for x in range(0, W):
            u = min(1, abs(x+.5-c)/R); y = FOND+round(26*(1-math.sqrt(1-u*u))); z = round(HAUT*(1-u*.34)) if u < 1 else 0; k = (x+.5-c)/R*7; joint = abs(k-round(k)) < .075
            if u < 1: s.L.append(pave(x, x+1, y-9, y, 0, z, T, 'uni', g=2, dt=-3 if joint else (0 if pli(x) else 1)-(u > .8)+(x > c and u > .55), ombre=1))
        def dehors(im, _):
            Y, X = np.mgrid[-8:H+8, 0:W]; u = np.minimum(1, np.abs(X+.5-c)/R); haut = FOND+26*(1-np.sqrt(1-u*u))-HAUT*(1-u*.34); bas = H-9-34*(1-np.sqrt(1-u*u)); d = ((Y < haut) | (Y > bas) | (u >= 1)) & ~((X >= porte[0]) & (X < porte[1]) & (Y > H-20)); a = np.zeros((H+16, W, 4), np.uint8); a[8:-8] = np.array(im); bord = d & ~(np.roll(d, 1, 0) & np.roll(d, -1, 0) & np.roll(d, 1, 1) & np.roll(d, -1, 1)); ep = np.zeros_like(d); q = d.copy()
            for _k in range(5): q = q & np.roll(q, 1, 0) & np.roll(q, -1, 0) & np.roll(q, 1, 1) & np.roll(q, -1, 1)
            a[d] = N; a[d & ~q] = T[1]; a[d & ~q & (np.roll(d, -1, 0) & np.roll(d, -2, 0)) & (Y > H/2)] = T[2]; a[bord] = N; im.paste(Image.fromarray(a[8:-8]), (0, 0))
        s.peint(dehors, 900)
def stalagmite(x, y, r=6, h=16, g=0):
    """une dent de roche"""
    q = M.groupe(); a = .3+(g % 3)*.12; return [taille([(1, 0, r/h, x+r), (-1, .2, r/h, -x+r+.2*y-1), (a, 1, r/h, y+a*x+1), (.4, -1, r/h, -y+r*1.6+.4*x), (0, 0, -1, 0)], ROCHE, 'uni', q, dt=1)]
if __name__ == '__main__': S = Grotte(300, 240, (130, 170), [(150, 130, 60)]); S.tapis(); a = S.image([]); a.resize((a.width*3, a.height*3), 0).convert('RGB').save(sys.argv[1])
