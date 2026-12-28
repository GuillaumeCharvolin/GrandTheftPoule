"""Là où un ruisseau croise un chemin : le chemin pavé passe dessus (un ponceau : deux parapets bas, une voûte où l'eau disparaît) ; le sentier passe à gué, de pierre plate en pierre plate."""
import sys; sys.dont_write_bytecode = True
import math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from pave import PAVE_
P = [tuple(int(v) for v in c[:3])+(255,) for c in PAVE_]; NOIR = (14, 14, 18, 255); VOUTE = [(8, 20, 30, 255), (16, 38, 54, 255), (26, 60, 82, 255)]
def px(I, x, y, c):
    if 0 <= x < I.width and 0 <= y < I.height: I.putpixel((int(x), int(y)), c)
def bloc(I, x0, y0, x1, y1, t=3, coin=True):
    """une pierre : le noir autour, le jour en haut et à droite, l'ombre en bas"""
    for y in range(y0, y1+1):
        for x in range(x0, x1+1): bord = x in (x0, x1) or y in (y0, y1); px(I, x, y, NOIR if bord else P[min(5, t+1)] if y == y0+1 or x == x1-1 and y < y1-2 else P[t-1] if y >= y1-1 or x == x0+1 else P[t])
def parapet(I, X, Y, g, arche=None):
    """un parapet le long du bord du chemin : X, une suite de colonnes ; Y, la ligne du sol à chacune ; arche : (a, b), d'où à où passe l'eau"""
    r = random.Random(g); n = len(X)
    if arche:      # la voûte, sous le bord : des claveaux autour du noir, l'eau à l'ombre devant
        a, b = arche; c, w = (a+b)/2, (b-a)/2+1
        for x, y in zip(X, Y):
            if not a-7 <= x <= b+7: continue
            u = (x-c)/w; h = 12; o = round(10*math.sqrt(max(0, 1-u*u))) if abs(u) < 1 else -1; dans = a-3 <= x <= b+3
            for j in range(h+(3 if dans else 0)):
                z = h-j; q = o >= 0 and z <= o; anneau = not q and math.hypot(u*w/(w+4), z/14.) < 1.02
                if q: px(I, x, y+j, VOUTE[0 if z > 5 or abs(u) > .8 else 1])
                elif dans or j < h-3: ang = math.atan2(z, (x-c)*.8); px(I, x, y+j, NOIR if j == h-1 and not dans else P[1] if anneau and int(ang*5.2+9) != int(math.atan2(z, (x+1-c)*.8)*5.2+9) else P[4 if u > 0 else 3] if anneau else P[2 if (x//9+j//6) % 2 else 1])
    k = 0
    while k < n-4:      # une assise de pierres couchées, chacune la sienne
        l = min(r.randint(11, 17), n-1-k); l = l if n-1-k-l > 7 else n-1-k; y = Y[k+l//2]; bloc(I, X[k], y-9, X[k]+l, y+1, 3+(r.random() < .3)); k += l
    for k in (0, n-1): bloc(I, X[k]-6, Y[k]-15, X[k]+6, Y[k]+3, 4); [px(I, X[k]+i, Y[k]-10, P[2]) for i in range(-5, 6)]
def amas(T, r=9):
    """les points de T, groupés de proche en proche"""
    P_ = [(int(x), int(y)) for y, x in zip(*np.nonzero(T))]; libre = {}; out = []
    for x, y in P_: libre.setdefault((x//r, y//r), []).append((x, y))
    while libre:
        k, l = libre.popitem(); g = l; file = [k]
        while file:
            a, b = file.pop()
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    q = libre.pop((a+i, b+j), None)
                    if q: g = g+q; file.append((a+i, b+j))
        out.append(g)
    return out
def faire(s):
    """trouve les croisements dans la vue et y pose les ponceaux et les gués"""
    C = s.C; R = C.route[2] | C.route[3]; f = C.filet & ~C.mare
    if not (f & (R | C.route[1])).any(): return
    from plan import elargi; H, W = R.shape
    for sens in (1, -1):      # 1 : le bord du bas, où l'on voit la voûte ; -1 : celui du haut
        eau = s.eau & ~R; T = R & (np.roll(eau, -4*sens, 0) | np.roll(eau, -7*sens, 0)) & ~np.roll(R, -sens, 0) & elargi(f, 6); T[:8] = False; T[-8:] = False;
        for G in amas(T):      # un amas par croisement : deux chemins l'un sous l'autre ne se mélangent pas
            G = np.array(G); a, b = int(G[:, 0].min()), int(G[:, 0].max())
            if b-a < 14: continue
            m0 = np.polyfit(G[:, 0], G[:, 1], 1); X = list(range(a-17, b+18)); Y = [round(float(np.polyval(m0, x))) for x in X]
            s.mets(max(Y)+(2 if sens > 0 else -6), lambda I, X=X, Y=Y, a=a, b=b, sens=sens: parapet(I, X, Y, a+s.gx, (a, b) if sens > 0 else None))
    g = elargi(f, 2) & C.route[1] & s.eau; import plan as PL
    for i, (n, _, p) in enumerate(PL.R):
        if n != 1: continue
        L = PL.echantillon(PL.lisse(p), .19)
        for k, q in enumerate(L):
            x, y = map(round, s.P(*q))
            if 6 < x < W-6 and 6 < y < H-6 and g[y, x]: r = random.Random(k*7+i); pierre(s, x+r.randint(-3, 3), y+r.randint(-4, 4), r)
def pierre(s, x, y, r):
    """une pierre plate du gué, à fleur d'eau : son dessus au jour, un clapot dessous"""
    w, h = r.randint(10, 13), r.randint(6, 8); Y, X = np.mgrid[-h-3:h+4, -w-2:w+3]; e = (np.abs(X/w)**2.4+np.abs(Y/h)**2.4)+.12*np.sin(X*.9+x); m = e < 1; f = np.s_[y-h-3:y+h+4, x-w-2:x+w+3]
    if s.im[f].shape[:2] != m.shape: return
    o = np.roll(m, 3, 0) & ~m; s.im[f][o, :3] = (18, 58, 80); c = np.roll(m, 4, 0) & ~m & ~o; s.im[f][c, :3] = (140, 200, 214); b = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); t = np.where(X*.5-Y > 2, 4, np.where(Y > h*.35, 2, 3)); s.im[f][m, :3] = np.array([c_[:3] for c_ in P])[t][m]; s.im[f][b, :3] = P[1][:3]
