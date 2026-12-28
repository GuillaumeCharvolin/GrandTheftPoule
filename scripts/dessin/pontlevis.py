"""Le pont-levis de trois quarts (28/12) : il prolonge la porte de `porte34.py`, sur les mêmes pentes (deux pixels de côté pour un vers le bas). Un seul grand tablier de chêne, baissé d'une rive à l'autre ; un seuil de pierre et deux vasques du côté de la terre ; deux chaînes, qui montent à 45° jusqu'au mur.
a : en travers (vers la droite et vers nous) ; b : le long du pont (0 : contre la porte ; négatif : vers la terre) ; z : la hauteur.
python3 pontlevis.py sortie.png"""
import sys; sys.dont_write_bytecode = True
import os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import copies as K_, fort as FO, matiere as MT
from base import cerne, affine, colle
from porte34 import ton
from briques import MURS
from volumes import CHENE, FONCE, FER
D, M, C, L = [np.array(q) for q in MURS['plaines'][1]]      # la culée : la pierre de la muraille
CHENE, FONCE, FER = [np.array([tuple(k)[:3] for k in q]) for q in (CHENE, FONCE, FER)]
BOIS, TERRE = -250, -334      # où finit le tablier, où finit le seuil
A0, A1 = 14, 186; BOUT = -9      # les bords du tablier, et où il touche la porte : pas plus large que l'arche (de 12 à 188), jamais sous le pied d'une tour (R, 28/12)
W, H, OX, OY = 660, 470, 400, 140
Y, X = np.mgrid[:H, :W]; P = X-OX
neuf = lambda: np.zeros((H, W, 4), int)
def dessus(a0, a1, b0, b1, z=0): Z = Y+z-OY; A, B = P//2+Z, P//2-Z; return (A >= a0) & (A < a1) & (B >= b0) & (B < b1), A, B
def so(a, b, w, z0, z1): u = P-a-b; v = OY+(a-b)//2+u//2-Y; return (u >= 0) & (u < w) & (v >= z0) & (v < z1), u, v
def se(a, b, w, z0, z1): u = P-a-b; v = OY+(a-b)//2-1-u//2-Y; return (u >= 0) & (u < w) & (v >= z0) & (v < z1), u, v
def met(q, m, t): q[m, :3] = (t[m] if getattr(t, 'ndim', 1) == 3 else t); q[m, 3] = 255
def ou(a, b, z=0): return OX+a+b, OY+(a-b)//2-z
def poutre(o, a0, a1, b0, b1, z0, z1, fers=()):
    """une poutre : le dessus au jour, le bout et le flanc ; des plaques de fer clouées"""
    q = neuf(); t, A, B = dessus(a0, a1, b0, b1, z1); long = b1-b0 > a1-a0; k, e, n = (B, A-a0, a1-a0) if long else (A, b1-1-B, b1-b0)
    met(q, t, FONCE[3]); q[t & (e == 0), :3] = FONCE[4]; q[t & (e == n-1), :3] = FONCE[2]; q[t & (e == n//2) & ((k*7//23) % 5 < 2), :3] = FONCE[2]
    for (m, u, v), c in ((so(a0, b0, a1-a0, z0, z1), 1), (se(a1, b0, b1-b0, z0, z1), 2)): met(q, m, FONCE[c]); q[m & (v == z1-1), :3] = FONCE[c+1]; q[m & (v < z0+3), :3] = FONCE[c-1]; q[m & (v == (z0+z1)//2) & ((u*5//31) % 4 < 2), :3] = FONCE[c-1]
    f_ = se(a1, b0, b1-b0, z0, z1)
    for b in fers:
        for m, u in ((t, B-b), (f_[0], f_[1]+b0-b)): n = m & (u >= 0) & (u < 9); q[n, :3] = FER[1]; q[n & ((u == 0) | (u == 8)), :3] = FER[0]; q[n & (u == 7), :3] = FER[2]
        n = f_[0] & np.isin(f_[1]+b0-b, (3, 4)) & np.isin(f_[2], (z1-4, z1-5, z0+3, z0+4)); q[n, :3] = FER[3]
    colle(o, cerne(q), 0, 0)
def planches(o):
    """le tablier : des madriers en travers, chacun son ton, son fil, ses clous sur les longerons"""
    q = neuf(); t, A, B = dessus(A0, A1, BOIS, -2); r = random.Random(5); n = (-BOIS)//14+1; I = (-B-1)//14; V = (-B-1) % 14; av = 0
    for i in range(n):
        k = r.choice([c for c in (0, 1, 1, 2, 3) if c != av]); av = k; T = [np.array(CHENE[j]) for j in (1, 2, 3, 4)]; base = [T[1], (T[1]+T[2])//2, T[2], (T[0]+T[1])//2][k]; m = t & (I == i); met(q, m, base); q[m & (V == 0), :3] = ton(base, 1.17); q[m & (V == 12), :3] = ton(base, .8); q[m & (V == 13), :3] = CHENE[0]*2//3
        for _ in range(4):      # le fil du bois
            a, l, v = r.randint(A0, A1-40), r.randint(16, 60), r.choice((3, 5, 7, 9)); q[m & (V == v) & (A >= a) & (A < a+l), :3] = ton(base, .87)
        if i % 3 == 1: j = r.randint(70, 130); q[m & (A == j) & (V < 13), :3] = CHENE[0]*2//3; q[m & (A == j+1) & (V < 12), :3] = ton(base, 1.14); q[m & np.isin(A, (j-5, j-4, j+5, j+6)) & np.isin(V, (4, 9)), :3] = CHENE[0]
        if i % 4 == 2: a = r.randint(24, 170); n_ = m & (abs(A-a) < 4) & (abs(V-6) < 2); q[n_, :3] = ton(base, .72); q[n_ & (abs(A-a) < 2) & (V == 6), :3] = CHENE[0]
    for a in (44, 146):      # deux bandes de fer, un clou sur chaque madrier
        n_ = t & (A >= a) & (A < a+10); q[n_, :3] = FER[1]; q[n_ & (A == a), :3] = FER[2]; q[n_ & (A == a+9), :3] = FER[0]; q[t & (A == a+10), :3] = ton(q[t & (A == a+10), :3], .55); c = n_ & (A >= a+3) & (A < a+7) & (V >= 5) & (V < 9); q[c, :3] = FER[3]; q[c & (A < a+5) & (V < 7), :3] = FER[4]; q[n_ & (A >= a+3) & (A < a+8) & (V == 9), :3] = FER[0]
    q[t & (B > -26), :3] = ton(q[t & (B > -26), :3], .8); q[t & (B > -12), :3] = ton(q[t & (B > -12), :3], .8); m = t & (A < A0+17); q[m, :3] = ton(q[m, :3], .82)      # l'ombre de la porte, celle de la poutre du fond
    colle(o, cerne(q), 0, 0)
PALE = np.array([ton(D, .8), ton(M, 1.12), ton(C, .86), C, ton(C, 1.13), (62, 112, 44)])      # la pierre verte de la porte : le joint, le creux, l'ombre, la pierre, le jour ; la mousse
def seuil(o):
    """le seuil : un sol de grandes dalles (`matiere.dallage`), usé au milieu par les pas ; il est épais, et la culée descend sous lui jusqu'au sol : rien ne flotte"""
    q = neuf(); T = MT.dallage(236, BOIS-TERRE, 11, 28, (40, 170)); t, A, B = dessus(-18, 218, TERRE, BOIS); V = BOIS-1-B
    met(q, t, PALE[T[np.clip(V, 0, T.shape[0]-1), np.clip(A+18, 0, 235)]]); q[t & (V < 6), :3] = ton(q[t & (V < 6), :3], .7)      # l'ombre du bois
    F = MT.dallage(236, 24, 5, 12)
    for (m, u, v), k in ((so(-18, TERRE, 236, -9, 0), .86), (se(218, TERRE, BOIS-TERRE, -9, 0), 1.02)): met(q, m, ton(PALE[F[np.clip(-1-v, 0, 23), np.clip(u, 0, 235)]], k)); q[m & (v == -1), :3] = ton(L, k)
    colle(o, cerne(q), 0, 0)
def bloc(o, a, b, c, z0, z1, rang=0):
    q = neuf(); t, A, B = dessus(a, a+c, b, b+c, z1); T = MT.face(c, c, a*7+z1); met(q, t, PALE[np.clip(T[np.clip(b+c-1-B, 0, c-1), np.clip(A-a, 0, c-1)], 2, 4)]); q[t & ((B == b+c-1) | (A == a+c-1)), :3] = L
    for (m, u, v), k in ((so(a, b, c, z0, z1), .98), (se(a+c, b, c, z0, z1), 1.16)):
        h = z1-z0; T = MT.dallage(c, h, a*3+z0+int(k*9), rang or h, larg=(9, 13) if rang else (c,), mousse=.8 if rang else 2); met(q, m, ton(PALE[T[np.clip(z1-1-v, 0, h-1), np.clip(u, 0, c-1)]], k*.9)); q[m & (v == z1-1), :3] = ton(C, k)
    colle(o, cerne(q), 0, 0)
def pilier(a, b):
    """un pilier et sa vasque de braises ; l'image et son pied"""
    o = neuf(); bloc(o, a-3, b-3, 28, 0, 7); bloc(o, a, b, 22, 7, 34, 9); bloc(o, a-3, b-3, 28, 34, 40); return FO.img(affine(o, D)), ou(a+11, b+11, 40), ou(a+11, b+11)
MAILLE = ('.....KKKK.', '....KHHMMK', '...KHKKKMK', '..KHK..KMK', '.KHK..KDK.', 'KHK..KDK..', 'KMKKKDK...', 'KMMDDK....', '.KKKK.....'), ('....KK', '...KHK', '..KHDK', '.KHDK.', 'KHDK..', 'KDK...', 'KK....')      # sur la pente de 45° : de face un anneau, de profil un trait
def maille(k): v = dict(K=(0, 0, 0), H=FER[4], M=FER[2], D=FER[1]); return np.array([[(*map(int, v[c]), 255) if c != '.' else (0, 0, 0, 0) for c in l] for l in MAILLE[k]])
def chaine(a):
    """une chaîne, du mur au tablier : la liste de ses morceaux (image, y du pied), pour qu'on passe devant ou derrière ; le premier est contre le mur, le dernier tient au tablier"""
    x0, y0 = ou(a, 0, 92); R = []; F, Pr = maille(0), maille(1)
    for i in range(0, 168, 48):
        o = neuf(); n = range(i, min(168, i+48), 12); [colle(o, Pr, x0-k-9, y0+k+3) for k in n]; [colle(o, F, x0-k-5, y0+k-4) for k in n]; R.append((o, ou(a, -i-24)[1]))
    o = R[0][0]; q = neuf(); m = np.hypot(X-x0-2, Y-y0+2) < 6.2; met(q, m, FER[1]); q[m & (np.hypot(X-x0-3, Y-y0+3) < 4.2), :3] = FER[2]; q[np.hypot(X-x0-1.5, Y-y0+1.5) < 2.3, :3] = 0; colle(o, cerne(q), 0, 0); colle(o, F, x0-5, y0-4); R[0] = o, ou(100, 0)[1]+32      # l'anneau scellé dans le mur
    x1, y1 = x0-168, y0+168; o = R[-1][0]; q = neuf(); m = (np.abs(X-x1) < 7) & (np.abs(Y-y1-1) < 4); met(q, m, FER[1]); q[m & (Y == y1-2), :3] = FER[3]; q[m & (Y == y1+4), :3] = FER[0]; q[m & np.isin(np.abs(X-x1), (4, 5)) & np.isin(Y-y1, (0, 1)), :3] = FER[4]; colle(o, cerne(q), 0, 0)
    return [(FO.img(q), y) for q, y in R]
def ombre():
    """sous le tablier : l'eau et le rocher à l'ombre, en contrebas"""
    o = neuf(); o[dessus(A0+20, A1+44, BOIS+4, -34, -8)[0]] = (6, 14, 34, 120); return FO.img(o)
def tablier():
    o = neuf(); seuil(o); poutre(o, A0-6, A1+6, BOIS-6, BOIS+4, -6, 2); planches(o); poutre(o, A0-2, A0+9, BOIS+2, BOUT, 0, 8, (-60, -166, -240)); poutre(o, A1-9, A1+2, BOIS+2, BOUT, -13, 8, (-60, -166, -240)); return FO.img(affine(o, CHENE[0]))
def pose(c, x, y):
    """le pont dans le paysage ; (x, y) : le milieu de sa porte, en pixels"""
    ox, oy = round(x)-ou(100, 20)[0], round(y)-ou(100, 20)[1]; im = lambda y_, i, dx=ox, dy=oy: c.mets(y_, lambda I: K_.pose(I, (i, 0, 0), dx, dy)); im(-9e5, ombre()); im(-8e5, tablier())
    for a in (-15, 193): i, (hx_, hy), (px, py) = pilier(a, -306); im(py+oy, i); f = K_.feu(); c.mets(py+oy+.1, lambda I, f=f, X=hx_+ox, Y_=hy+oy: K_.pose(I, f, X, Y_))
    for a in (19, 181): [im(y_+oy, i) for i, y_ in chaine(a)]
if __name__ == '__main__':
    import porte34 as Q
    class Seul:
        L = []
        def mets(s, y, f): s.L.append((y, f))
    s = Seul(); o = Image.new('RGBA', (720, 560), (42, 96, 140, 255)); p = Q.Porte(1, 'plaines'); x, y = 500, 250; pose(s, x, y); mx, my = p.ou(100, 20); F, Mu, Av = p.couches(); [s.mets(v, lambda I, i=i: K_.pose(I, (i, 0, 0), x-mx, y-my)) for v, i in ((y-50, F), (y-10, Mu), (y-9, Av))]
    [f(o) for _, f in sorted(s.L, key=lambda q: q[0])]; o.convert('RGB').save(sys.argv[1]); print(o.size)
