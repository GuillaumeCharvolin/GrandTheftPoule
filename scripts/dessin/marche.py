"""Le marché (à juger par l'utilisateur). Un étal, trois tiers : une place de plus à chaque niveau du marché, trois étals par camp (décidé, 28/12) ; `etal` aux couleurs d'un camp, `comptoir` : celui de la guilde, en dur. Un montant fin sépare deux places : on les compte même quand elles sont libres.
Le premier marchand arrivé déroule la toile, le dernier parti l'enroule. La place du marché : plus tard (`stand34`, l'ancien étal de trois quarts, à refaire sur le nouveau).
python3 marche.py -> art/kit/etals.png, etals-camps.png, etals-guilde.png"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
import numpy as np
from PIL import Image
import copies as CO, meubles as M, dehors as DH, briques as BR, facades as F
from dehors import referme, vide, rgb, autour, mets, grille, rect, ell, colle, piece, sol, lettres, fini, planche, trace, parure, sigle, rends, groupe, T_, BOIS, FER, CORDE, LAINE, PLANCHE, PAYS, BALANCE
from meubles import gam, pave, tour
LIVRE = ('.kkkkk.kkkkk.', 'kDDDDDkDDDDDk', 'kDBBBDkDBBBDk', 'kDDDDDkDDDDDk', 'kDBBDDkDBBBDk', 'kCDDDDkDDDDCk', '.kkkkkkkkkkk.')
PLUME = ('.......kk', '.....kkWk', '....kWWk.', '...kWDk..', '.kkkWk...', 'kEEEEEk..', 'kABBBAk..', 'kAABAAk..', '.kkkkk...')
OUTILS = lambda: (T_('CDE', FER, 3), T_('BCD', gam('a08a60 d8c89c f6ecd0')), dict(A=(28, 32, 52), B=(52, 60, 92), E=(120, 132, 168), W=(244, 238, 220), D=(196, 184, 158)))
@functools.lru_cache(None)
def stand34(pays='plaines', sens=1, part='tout', etat='ouvert', postes=(1, 1, 1)):
    """le même étal, de trois quarts (« peut être avec des étales de 3/4 ? ») : redessiné sur la pente nette de `porte34.py`, deux pixels de côté pour un vers le haut. sens = 1 : il regarde le sud-est ; -1 : le sud-ouest (la forme retournée, le jour refait). Pas de tête brodée : sur une pente, elle aurait l'air de travers.
    p : le long du comptoir ; b : vers le fond ; z : la hauteur. Le pied rendu est le coin du comptoir le plus près de nous. part : 'fond' (les poteaux derrière les marchands), 'devant', ou 'tout'"""
    a = vide(210, 210); cx, y0 = (70 if sens > 0 else 139), 190; Y, X = grille(a); U = (X-cx)*sens; L, D, ZC, ZF, TT = 104, 33, 17, 73, 40; T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']
    kf, kb = (1.06, .74) if sens > 0 else (.9, 1.04)      # le jour vient de droite : sur le comptoir, ou sur le bout de l'étal
    def pose(m, c, trait=True):
        if trait: a[autour(m) & ~m] = (0, 0, 0, 255)
        a[m, :3] = np.clip(c[m], 0, 255); a[m, 3] = 255
    devant = lambda p0, p1, z0, z1, b=0: (lambda q, v: ((q >= p0) & (q < p1) & (v >= z0) & (v < z1), q, v))(U+b, y0-(U+b)//2-b//2-(b % 2)*0-Y)
    bout = lambda b0, b1, z0, z1, p=0: (lambda q, v: ((q >= b0) & (q < b1) & (v >= z0) & (v < z1), q, v))(p-1-U, y0-p//2-(p-1-U)//2-Y)
    def dessus(p0, p1, b0, b1, z): Z = y0-z-Y; q, b = Z+(U+1)//2, Z-U//2; return (q >= p0) & (q < p1) & (b >= b0) & (b < b1), q, b
    def poteau(p, b, h, k=1.):
        """un poteau vu par l'angle : une face à l'ombre, une au jour"""
        u = U-(p-b); m = (np.abs(u) <= 3) & (Y <= y0-(p+b)//2+1-np.abs(u)//2) & (Y > y0-(p+b)//2-h); r = np.random.RandomState(p+b+7); fil = r.rand(13)[(Y//5+u) % 13] < .22; c = rgb(BOIS)[np.where(u*sens > 0, 3, 1)-(fil & (u*sens > 0))]*k; pose(m, c)
    if part != 'devant': [poteau(p, D, ZF+16, .62) for p in (3, L-3)]
    if part == 'fond': return fini(a, cx, y0)
    if etat == 'ouvert':
     sm, _, _ = dessus(0, L, 0, D, 0); a[sm & (a[..., 3] == 0)] = (0, 0, 0, 84); v_ = (U > -D) & (U < L) & (Y > y0-ZF+8+np.where(U < 0, U, -U//2)) & (Y < y0-np.abs(U)//2); a[v_ & (a[..., 3] == 0)] = (0, 0, 0, 84)      # tout ce qui est sous la toile est à l'ombre
    # le comptoir : ses planches debout (chacune la sienne), son bout, son plateau
    r = random.Random(3); t = np.zeros((ZC, L, 3)); x = k = 0
    while x < L:
        l = min((8, 10, 8, 12)[k % 4], L-x); c = (2, 1, 2, 3, 1, 2, 2)[k % 7]; P = rgb(PLANCHE); t[:, x:x+l] = P[c]; t[:, x+l-2:x+l-1] = P[min(4, c+1)]; t[:, x] = P[c-1]; t[:, x+l-1] = 0; k += 1
        for _ in range(3): i_, j_ = x+r.randint(1, max(1, l-3)), r.randint(1, ZC-7); t[j_:j_+r.randint(2, 5), i_] = P[c-1]
        x += l
    m, q, v = devant(0, L, 0, ZC); c = t[ZC-1-v.clip(0, ZC-1), q.clip(0, L-1)]*kf; c[v >= ZC-3] *= .62; pose(m, c)
    m, q, v = bout(0, 10, 0, ZC); c = rgb(PLANCHE)[np.where(q % 6 == 5, 0, np.where(q // 6 == 0, 2, 1))]*kb; c[v >= ZC-3] *= .62; pose(m, c)
    for z in (ZC,):
        m, q, b = dessus(-1, L+1, -2, 10, z+4); n, q1, v1 = devant(-1, L+1, z, z+4, -2); e, q2, v2 = bout(-2, 10, z, z+4, -1); tout = m | n | e; c = np.zeros(m.shape+(3,)); P = rgb(PLANCHE); fil = (q*7//5+b*31) % 23 < 5
        c[m] = P[np.where(b < 4, 3, 2)-(fil & (b % 3 == 1))][m]; c[m & (b == 4)] = P[0]; c[m & (b == -2)] = P[4]; c[n] = P[np.where(v1 >= z+3, 3, 1)][n]; c[e & ~n] = P[np.where(v2 >= z+3, 2, 1)][e & ~n]*(kb+.1); pose(tout, c)
        for w_ in (8, L//2, L-10): f = m & (np.abs(q-w_) <= 1) & (b == 2); a[f, :3] = rgb(FER)[4]
    for u in (35, 70):      # les deux montants : trois postes
        m = (np.abs(U-u) <= 1) & (Y < y0-u//2-ZC-6) & (Y > y0-u//2-ZF+(5 if etat == 'ferme' else -2)); pose(m, rgb(BOIS)[np.where((U-u)*sens > 0, 3, np.where(U == u, 2, 1))])
    if etat == 'ferme':      # une housse liée sur le comptoir ; l'armature ; la toile roulée sur la perche du faîte
        m, q, b = dessus(-1, L+1, -2, 10, ZC+5); n, q1, v1 = devant(-1, L+1, ZC-8, ZC+5, -2); e, q2, v2 = bout(-2, 10, ZC-7, ZC+5, -1); creux = np.round(1.5*np.sin(q1*.22)+.8*np.sin(q1*.6)); n &= v1 >= ZC-6+creux; c = np.zeros(m.shape+(3,)); R = rgb(T)
        c[m] = R[np.where(b < 0, 4, np.where(b > 7, 2, 3))][m]; c[n] = R[np.where((q1*3+v1) % 23 < 4, 0, 2 if sens > 0 else 1)][n]; c[n & (v1 < ZC-4+creux)] = rgb(A_)[2]; e &= ~n; c[e] = R[1 if sens > 0 else 2]; c[e & (v2 < ZC-5)] = rgb(A_)[2]; pose(m | n | e, c)
        for w_ in (17, L//2, L-18): f = (m & (np.abs(q-w_) <= 1)) | (n & (np.abs(q1-w_) <= 1)); pose(f, rgb(CORDE)[np.where(Y % 3 == 0, 1, 3)])
        for w_ in (3, L-3):      # les deux chevrons
            u0, u1 = w_-D, w_; yl = y0-(w_+D)//2-ZF-15+(U-u0)*((w_+D)//2+15-w_//2-1)/(u1-u0); f = (U >= u0) & (U <= u1) & (np.abs(Y-yl) <= 2); pose(f, rgb(BOIS)[np.where(Y-yl < -1, 3, np.where(Y-yl > 1, 1, 2))]*.86)
        for w_ in (0, L): poteau(w_, 0, ZF+4)
        f, q1, v1 = devant(-5, L+5, ZF-5, ZF, -4); pose(f, rgb(BOIS)[np.where(v1 == ZF-1, 4, np.where(v1 == ZF-5, 1, 3))])
        for w_ in (0, L): f = (np.abs(U-w_) <= 4) & (np.abs(Y-(y0-ZF+4-w_//2)) <= 4); pose(f, rgb(CORDE)[np.where((Y+U) % 3 == 0, 1, 3)])
        d = Y-(y0-ZF+4-U//2-np.ceil(1.5*TT)); W = L+8; f = (U >= -TT-3) & (U < W-TT+3) & (d > -4) & (d <= 0); pose(f, rgb(BOIS)[np.where(d == -3, 4, np.where(d == 0, 1, 3))])
        f = (U >= -TT+4) & (U < W-TT-4) & (d > -8) & (d <= 6); k = np.where(d < -5, 3, np.where(d < -2, 4, np.where(d < 2, 3, np.where(d < 5, 2, 1))))-(sens < 0)*(d > -2); T1 = (U+TT-4)//9 % 2 == 0; pose(f, np.where(T1[..., None], rgb(T)[k.clip(0, 4)], rgb(LAINE)[k.clip(0, 4)]))
        for w_ in (-TT+18, W//2-TT, W-TT-18): f = (np.abs(U-w_) <= 1) & (d > -9) & (d <= 7); pose(f, rgb(CORDE)[np.where(Y % 3 == 0, 1, 3)])
        sol(a, np.roll(dessus(0, L, 0, 14, 0)[0], (3, -7), (0, 1))); return fini(a, cx, y0)
    # ce que chaque royaume pend à son comptoir : la même parure, ses points d'attache sur la pente
    o = vide(150, 60); o[:] = (1, 2, 3, 255); [parure(o, 75+u, 50, pays) for u in ((-29, 29) if pays != 'montagnes' else (-30, 30))]
    for u in range(L-4):
        for j in range(60):
            q = o[j, 75-L//2+2+u] if 0 <= 75-L//2+2+u < 150 else (0,)*4
            if tuple(q[:3]) != (1, 2, 3): x_, y_ = cx+sens*(u+2), y0-(u+2)//2-50+j; a[y_, x_] = q
    [lettres(a, cx+sens*u, y0-ZC-7-u//2, L, t) for u, L, t, q in zip((9, 53, 96), (BALANCE, LIVRE, PLUME), OUTILS(), postes) if q]
    for p in (0, L): poteau(p, 0, ZF+4)
    q, qx, qy = CO.lanterne(); colle(a, q, cx+sens*(L-14)-qx, y0-(L-14)//2-52-qy)
    # la toile : rayée du faîte au bord, un grand pan uni au milieu, un galon de chaque côté
    K = y0-ZF-Y; t_ = (K+4-U//2)/1.5; p = U+t_-4; W = L+8; c0 = 15; l = (W/2-c0)/6; h = p+4-W/2; f = np.abs(h); b = np.where(f <= c0, 0, 1+np.floor((f-c0)/l)).clip(0, 6).astype(int); u = np.where(b == 0, (h+c0)/(2*c0), np.where(h > 0, (f-c0)/l-(b-1), b-(f-c0)/l)); i_ = b*np.sign(h).astype(int)
    m = (t_ >= 0) & (t_ <= TT) & (h >= -W/2) & (h < W/2); vv = 1-t_/TT; onde = .64+.09*np.sin(i_*2.3+1)+.1*(np.abs(u-.5)*2)**2; k = np.where(vv < .1, 4, np.where(vv < onde, 3, 2)); e = np.where(b == 0, .1, .22); k = np.where((u < e) & (vv > .1), k-1, k); k = np.where((u > 1-e*1.2) & (vv > .16) & (vv < onde-.1), 4, k); k = k-(sens < 0)*(vv > .1)*(k > 2)*(u < .5)
    T1 = b % 2 == 0; col = np.where(T1[..., None], rgb(T)[k.clip(0, len(T)-1)], rgb(LAINE)[k.clip(0, 4)]); g = (b == 0) & (f >= c0-2.6) & (f < c0-1.2); col[g] = rgb(A_)[3 if len(A_) > 3 else -1]
    # le bout de la toile, qui retombe sur le côté ; puis le feston, le long du comptoir
    ye = y0-ZF+4+U; d = Y-ye; cote = (U >= -TT) & (U < 0) & (d > 0) & (d <= 8+((U//6) % 2)); a[autour(cote) & ~cote] = (0, 0, 0, 255); mets(a, cote, T, np.where(d > 6, 0, 1) if sens > 0 else np.where(d > 6, 1, 2), False); a[cote & (d >= 8), :3] = rgb(A_)[2]
    ph = U-4; h = ph+4-W/2; f = np.abs(h); bf = np.where(f <= c0, 0, 1+np.floor((f-c0)/l)).clip(0, 6).astype(int); uf = np.where(bf == 0, (h+c0)/(2*c0), np.where(h > 0, (f-c0)/l-(bf-1), bf-(f-c0)/l)); tr = np.abs(uf-.5)*np.where(bf == 0, 2*c0, l); d = Y-(y0-ZF-U//2+4); long = np.where(bf == 0, 15-np.floor(f*.55).astype(int), 9-np.where(tr > l/2-1.5, 3, np.where(tr > l/2-2.7, 1, 0)))
    g = (U >= 0) & (U < W) & (d > 0) & (d <= long); F1 = bf % 2 == 0; k = 2 if sens > 0 else 1; a[autour(g) & ~g] = (0, 0, 0, 255); mets(a, g & F1, T, np.where(d == 1, k-1, k), False); mets(a, g & ~F1, LAINE, np.where(d == 1, 0, k-(sens < 0)*0), False); mets(a, g & (d >= long-1), A_, np.where(d == long, 2, 3), False)
    i2 = bf*np.sign(h).astype(int); a[g & (np.roll(i2, sens, 1) != i2) & (d > 1), :3] = 0; a[autour(m) & ~m & ~g & ~cote] = (0, 0, 0, 255); pose(m, col, False)
    # la perche du faîte
    d = Y-(y0-ZF+4-U//2-np.ceil(1.5*TT)); n = (U >= -TT-3) & (U < W-TT+3) & (d > -4) & (d <= 0); c = rgb(BOIS)[np.where(d == -3, 4, np.where(d == 0, 1, 3))]; pose(n, c)
    sol(a, np.roll(dessus(0, L, 0, 14, 0)[0], (3, -7), (0, 1))); return fini(a, cx, y0)
# ─── l'étal en trois tiers (R, 28/12 : « un poil plus impressionnante », « un visuel différent entre tier 1, 2 et 3 », « +1 place sur chaque étal à chaque niveau ») ───
TIERS = {1: (33, (0,)), 2: (49, (-23, 23)), 3: (67, (-43, 0, 43))}      # la demi-largeur, et où se tient chaque marchand
def pendue(a, x, y, s=1, l=10):
    """une lanterne accrochée : un bras de fer part du poteau (x), une chaînette, la lanterne au bout ; rien ne flotte (« ce truc vole »)"""
    b = rect(a, min(x, x+s*l), y, max(x, x+s*l), y+1); mets(a, b, FER, np.where(grille(a)[0] == y, 4, 2)); u = x+s*(l-2); [a.__setitem__((y+2+j, slice(u-1, u+2)), (0, 0, 0, 255)) for j in range(3)]; a[y+2:y+5, u, :3] = rgb(FER)[3]
    for j in range(5): a[y+2+j, x+s*(5-j)] = (0, 0, 0, 255); a[y+2+j, x+s*(4-j), :3] = rgb(FER)[2]; a[y+2+j, x+s*(4-j), 3] = 255      # l'équerre qui le porte
    q, qx, qy = CO.lanterne(); colle(a, q, u-qx, y+4)
def flamme(a, x, y, pays, l=13, h=8, mat_=15):
    """un petit mât et sa flamme, aux couleurs du camp ; elle ne flotte que si l'étal est tenu"""
    T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; Y, X = grille(a); mets(a, rect(a, x-1, y-mat_, x+1, y), BOIS, np.where(X > x, 4, np.where(X < x, 1, 3))); d = X-x-2; y_ = y-mat_+1; dem = np.where(d < l*.62, h/2-(d//4)*.5, h/2-(d//4)*.5); m = (d >= 0) & (d < l) & (np.abs(Y-y_-h/2) <= dem) & ~((d > l*.6) & (np.abs(Y-y_-h/2) < (d-l*.6)*.75)); mets(a, m, T, np.where(d % 6 < 3, 3, 2)); a[m & (d < 2), :3] = rgb(A_)[2]
    a[y-mat_-2:y-mat_+1, x-1:x+2] = (0, 0, 0, 255); a[y-mat_-1:y-mat_+1, x, :3] = rgb(DH.OR_)[3]
def toile(a, cx, h0, h1, w, n, c, pays, embleme=True):
    """la toile rayée, bande par bande, son pan uni au milieu (demi-largeur c), le feston et son galon"""
    T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; Y, X = grille(a); U = X-cx; demi = lambda y: w-1+(y-h0)*5/(h1-h0); f = U/demi(Y); p = np.abs(f)*(w+4); l = (w+4-c)/n; b = np.where(p <= c, 0, 1+np.floor((p-c)/l)).clip(0, n).astype(int); u = np.where(b == 0, (f*(w+4)+c)/(2*c), np.where(U > 0, (p-c)/l-(b-1), b-(p-c)/l)); i_ = b*np.sign(U).astype(int)
    creux = np.where(b == 0, 1, np.round(2*np.cos(p*.2))).astype(int); bas = h1+creux; m = (np.abs(f) <= 1) & (Y >= h0) & (Y <= bas); v = (Y-h0)/(h1-h0); onde = .62+.09*np.sin(i_*2.3+1)+.1*(np.abs(u-.5)*2)**2; k = np.where(v < .08, 4, np.where(v < onde, 3, 2)); e = np.where(b == 0, .1, .2)
    k = np.where((u < e) & (v > .08), k-1, k); k = np.where((u > 1-e*1.2) & (v > .14) & (v < onde-.1), 4, k); T1 = b % 2 == 0
    a[autour(m) & ~m] = (0, 0, 0, 255); mets(a, m & T1, T, k, False); mets(a, m & ~T1, LAINE, k, False); g = m & (b == 0) & ((p >= c-2.4) & (p < c-1.2)); a[g & embleme, :3] = rgb(A_)[3 if len(A_) > 3 else -1]
    if embleme: sigle(a, cx, h0+(9 if pays == 'hors' else 14), 'guilde' if pays == 'hors' else pays)
    d = Y-bas; tour_ = np.abs(u-.5)*np.where(b == 0, 2*c, l); long = np.where(b == 0, 15-np.floor(np.abs(U)*.55).astype(int), 9-np.where(tour_ > l/2-1.5, 3, np.where(tour_ > l/2-2.7, 1, 0))); v3 = lambda q, f: f(f(np.roll(q, 1, 1), np.roll(q, -1, 1)), q); long = v3(v3(long, np.minimum), np.maximum); g = (np.abs(U) <= w+4) & (d > 0) & (d <= long); a[autour(g) & ~g & (d > 0)] = (0, 0, 0, 255); mets(a, g & T1, T, np.where(d == 1, 1, 2), False); mets(a, g & ~T1, LAINE, np.where(d == 1, 0, 1), False); mets(a, g & (d >= long-1), A_, np.where(d == long, 2, 3), False)
    s_ = g & (np.roll(i_, 1, 1) != i_) & (np.abs(U) > 2); a[s_, :3] = 0; return m
def pignon(a, cx, h1, pays, g=27, ouvert=True):
    """le pignon du tier 3 : deux chevrons qui se croisent au faîte, un pan de toile tendu entre eux, la tête du camp, le galon"""
    T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; Y, X = grille(a); U = X-cx; ap = h1-2*g; e = (Y-ap)/2.; m = (np.abs(U) <= e) & (Y <= h1+1)
    if ouvert:
        o = (U < -e) & (U >= -e-5) & (Y <= h1) & (Y > ap+10) & (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0); a[o, :3] = (a[o, :3]*.66).astype(int)      # son ombre, sur la toile de gauche
        onde = h1-15-np.round(2.4*np.sin(U*.2+1)); mets(a, m, T, np.where(Y > onde, 2, np.where(U > e-11, 4, 3)-(U < -e+11)*1)); d = e-np.abs(U); a[m & (d >= 5) & (d < 6.5), :3] = rgb(A_)[3 if len(A_) > 3 else -1]
        n = 'guilde' if pays == 'hors' else pays; import fort as FO; H = len(FO.TETE[n].strip().split('\n')); sigle(a, cx, h1-4-H+(n == 'guilde'), n)
        d = Y-h1-1; long = np.where(np.abs(U) <= g, 14-np.floor(np.abs(U)*.36).astype(int), 0); f = (np.abs(U) <= g) & (d > 0) & (d <= long); a[autour(f) & ~f & (d > 0)] = (0, 0, 0, 255); mets(a, f, T, np.where(d == 1, 1, 2), False); mets(a, f & (d >= long-1), A_, np.where(d == long, 2, 3), False)
    for s in (-1, 1):      # les deux chevrons, l'un devant l'autre
        q = s*U-(Y-ap)/2.; f = (q > -4.2) & (q <= .5) & (Y >= ap-13) & (Y <= h1+2); mets(a, f, BOIS, np.where(q > -1, 4 if s > 0 else 2, np.where(q > -3, 3 if s > 0 else 2, 1)))
    b = rect(a, cx-3, ap-1, cx+2, ap+5); mets(a, b, FER, np.where(Y == ap-1, 4, np.where(X > cx, 3, 2))); a[ap+2, cx-1:cx+1, :3] = rgb(FER)[5]      # le fer qui les tient
BLE = gam('7a4a0c b07c18 e0b038 fce078'); EPI = ('..E..', 'E.E.E', '.EDE.', 'E.D.E', '.EDE.', '..D..', '..C..'); MONT = ('....W....', '...WWW...', '..WDWEW..', '.CDDDEEE.', 'CCDDDEEEE')
GERBE = ('....kkk....', '.kkkEDEkkk.', 'kEDkDEDkEEk', 'kDEkEDEkDEk', 'kEDDkDEkEDk', '.kDEkEDkDk.', '..kCDCDCk..', '...kDCDk...', '..kabbbck..', '..kabbbck..', '...kDCEk...', '..kDCDCEk..', '.kCDkDCkDk.', '.kkk.kk.kk.')
PEAU = ('.kkk.....kkk.', 'kCDDkkkkkDDDk', 'kCDDDDCDDDDDk', '.kkCDDDDDCkk.', '..kCDCDDDDk..', '..kBCDDDCDk..', '..kBCCDDDCk..', '..kBCBCDDCk..', '..kABCCCCCk..', '.kkABBCBCCkk.', 'kBBBABBCCBCCk', 'kABkkABBCkkBk', '.kk..kkkk..k.')      # une toison entière, tendue par ses quatre pattes
def couture(a, cx, y0, pays):
    """une par place : la pièce tissée que le marchand pend devant lui (elle dit : ici, il y a une place). Les épis des plaines, les écailles du port, les sommets des montagnes ; à la guilde, en dur : un rayon de miel dans son cadre de chêne"""
    Y, X = grille(a); u = X-cx; h = y0-19
    if pays == 'hors':
        W_ = gam('3a1c08 5c3210 7c4a1e a4682e c88c48'); m = (np.abs(u) <= 14) & (Y >= h-6) & (Y <= h+11); mets(a, m, W_, np.where((Y == h-6) | (u == 14), 4, np.where((Y == h+11) | (u == -14), 1, 3))); v = m & (np.abs(u) <= 12) & (Y >= h-4) & (Y <= h+9); a[v, :3] = rgb(W_)[0]      # un cadre de chêne
        L = ('..####......', '.#....#.....', '#......#....', '........####', '#......#....', '.#....#.....'); t = np.array([[c == '#' for c in l] for l in L]); q, w = u+15, Y-(h-3); f = v & t[w % 6, q % 12]; ax, ay = np.floor(q/12.+.0).astype(int), np.floor(w/6.).astype(int)
        A = (q % 12 >= 1) & (q % 12 <= 6) | ((q % 12 == 0) | (q % 12 == 7)) & (w % 6 == 3); by = np.floor((w-3)/6.).astype(int); bx = np.where(q % 12 >= 6, ax, ax-1); c = np.where(A, (ax*2+ay*5) % 7, (bx*2+by*5+3) % 7); plein = v & ~f & ~np.isin(c, (1, 6)); M_ = gam('8a4c10 b86c18 e09c2c f8cc68')
        hy = np.where(A, w % 6, (w-3) % 6); a[v & ~f, :3] = rgb(W_)[1]; a[plein, :3] = rgb(M_)[2]; a[plein & (hy >= 5), :3] = rgb(M_)[1]; a[plein & (hy == 1), :3] = rgb(M_)[3]; a[v & f, :3] = rgb(W_)[0]
        for x, y in ((-14, h-6), (14, h-6), (-14, h+11), (14, h+11)): a[y, cx+x] = (0, 0, 0, 255)
        return
    T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; A = A_ if pays != 'plaines' else BLE; n = len(A)-1; m = (np.abs(u) <= 14) & (Y >= h-6) & (Y <= h+9)
    mets(a, m, T, np.where(Y < h-1, 3, np.where((Y == h-1) | (Y == h+9), 1, 2))); b = m & ((np.abs(u) == 12) & (Y < h+8) | ((Y == h+7) | (Y == h-4)) & (np.abs(u) <= 12)); a[b, :3] = rgb(A)[n-1]; a[b & (Y < h-1), :3] = rgb(A)[n]
    if pays == 'plaines': [lettres(a, cx+x, h+5, EPI, dict(zip('CDE', A[1:]))) for x in (-8, 0, 8)]
    elif pays == 'port':
        for j in range(3):      # des écailles, un rang décalé sur l'autre
            for x in range(-9-(j % 2)*3, 13, 6):
                for i, v, k in ((-3, 0, n-1), (-2, 1, n-1), (-1, 2, n), (0, 2, n), (1, 2, n), (2, 1, n-1)):
                    if abs(x+i) <= 10: a[h-2+j*3+v, cx+x+i, :3] = rgb(A)[k]
    else: [lettres(a, cx+x, h+5, MONT, dict(W=LAINE[3], C=A[1], D=A[2], E=A[min(3, n)])) for x in (-7, 7)]; lettres(a, cx, h+5, MONT, dict(W=LAINE[4], C=A[1], D=A[2], E=A[min(3, n)]))
    f = (np.abs(u) <= 14) & (Y >= h+10) & (Y <= h+12)
    if pays == 'montagnes':      # un bord de laine
        z = (np.abs(u) <= 14) & (Y >= h+9) & (Y <= h+11+np.round(np.abs(np.sin((u+15)*math.pi/6.)))); mets(a, z, TOISON, np.where(Y < h+11, 3, np.where((u+60) % 6 < 2, 1, 2)))
    else: f &= X % 3 != 0; a[autour(f) & ~f & (Y > h+9)] = (0, 0, 0, 255); mets(a, f, A, np.where(Y == h+12, n-2, n-1), False)
TOISON = gam('8c8494 c0b4b4 e8dccc fffaf0')      # la laine de son mouton (`berger.py`)
def accroche(a, x, y0, pays):
    """ce que le camp pend entre deux places : une gerbe, un bout de filet et ses flotteurs, une toison. Les couleurs disent le royaume, rien n'est à vendre"""
    Y, X = grille(a); h = y0-20
    if pays == 'plaines': lettres(a, x, h+13, GERBE, {**dict(zip('CDE', BLE[1:])), **dict(zip('abc', PAYS[pays]['tissu'][1:]))})
    elif pays == 'port':
        u = X-x; bas = h+10-np.round((u/6.5)**2*5).astype(int); m = (np.abs(u) <= 6) & (Y >= h) & (Y <= bas); q = m & (((u+Y-h) % 6 == 0) | ((u-Y+h) % 6 == 0)); a[m, :3] = (a[m, :3]*.55).astype(int); a[q, :3] = rgb(CORDE)[3]; b = (np.abs(u) <= 6) & (np.abs(Y-bas) <= 1); a[b] = (0, 0, 0, 255); a[(np.abs(u) <= 6) & (Y == bas), :3] = rgb(CORDE)[4]
        for i in (-5, 0, 5): y = h+10-round((i/6.5)**2*5); lettres(a, x+i, y+2, ('.kkk.', 'kEDCk', 'kDCBk', '.kkk.'), T_('BCDE', gam('6a2a10 a84a1c e08038 f8c078')))
    elif pays == 'montagnes':
        lettres(a, x, h+12, PEAU, dict(zip('ABCD', TOISON)))
def entre(tier, w): return {1: (-22, 22), 2: (0,), 3: (-21, 22)}[tier]      # le milieu de ce qui sépare deux places (seul : ses deux côtés)
def garnis(a, cx, y0, pays, tier, places, dy=0):
    """le comptoir : une couture par place ; entre deux places, ce que le camp y pend et ce qui sert à compter (la balance, le livre, la plume)"""
    B = {1: (0, 2), 2: (0,), 3: (0, 1)}[tier]; [couture(a, cx+u, y0, pays) for u in places]; [accroche(a, cx+u, y0, pays) for u in entre(tier, 0) if not dy]
    for u, k in zip(entre(tier, 0), B): lettres(a, cx+u, y0-25-dy, (BALANCE, LIVRE, PLUME)[k], OUTILS()[k])
LIN = gam('2e281e 463e30 625844 80745c 9c907a')
@functools.lru_cache(None)
def etal(tier=1, pays='plaines', etat='ouvert', postes=(1, 1, 1), part='tout'):
    """tier 1 : une place, du bois et de la toile. Tier 2 : deux places, un pied de pierre du camp, une flamme à chaque bout. Tier 3 : trois places, un pignon et son drapeau, du fer aux poteaux. Une tenture de lin ferme le fond.
    part : 'fond' (derrière les marchands), 'devant', ou 'tout'. Le marchand se tient à (TIERS[tier][1], -22)"""
    w, places = TIERS[tier]; a = vide(230, 220); cx, y0 = 115, 200; h1, h0 = y0-84, y0-126; T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; Y, X = grille(a); U = X-cx; ouvert = etat == 'ouvert'; C = BR.cinq(pays)[1]
    if part != 'devant':
        for s in (-1, 1): mets(a, rect(a, cx+s*(w-5)-2, h0, cx+s*(w-5)+2, y0-14), BOIS, np.where(U == s*(w-5)+2, 2, 1))
        if ouvert:      # la tenture : ses plis, l'ombre de la toile en haut
            pli = np.array([1, 2, 2, 3, 3, 2, 2, 1, 2, 2, 2, 3, 2, 2, 1, 1, 2, 3, 3, 3, 2, 2, 2])[(U+230) % 23]; m = rect(a, cx-w+8, h1-2, cx+w-8, y0-22); mets(a, m, LIN, pli-(Y < h1+15+(U % 17 > 8)*2))
        if part == 'fond': return fini(a, cx, y0)
    pied = 7 if tier > 1 else 0; r = random.Random(3); x = cx-w+4; k = 0; fin = cx+w-4
    while x < fin: l = min((8, 10, 9, 11)[k % 4], fin-x+1); planche(a, x, y0-19, x+l-1, y0-1-pied, g=k, ton=(2, 1, 2, 3, 1, 2, 2)[k % 7], debout=True); x += l+1; k += 1
    if pied:      # le pied de pierre claire du camp
        x = cx-w+3; k = 0
        while x < cx+w-3: l = min((15, 12, 17, 13)[k % 4], cx+w-3-x); l += (cx+w-3-x-l) if cx+w-3-x-l < 7 else 0; DH.pose_pierre(a, x, y0, l-1, pied, C, g=k); x += l; k += 1
    m = rect(a, cx-w+4, y0-19, cx+w-4, y0-16) & (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0); a[m, :3] = (a[m, :3]*.62).astype(int)
    planche(a, cx-w+1, y0-22, cx+w-1, y0-20, g=5, ton=1); [planche(a, cx-w+1, y0-29+j*4, cx+w-1, y0-27+j*4, g=j, ton=(3, 2)[j], trait=j == 0) for j in range(2)]; a[y0-26, cx-w+1:cx+w, :3] = rgb(PLANCHE)[1]
    if ouvert: garnis(a, cx, y0, pays, tier, places)
    elif etat == 'ferme':      # une housse liée sur le comptoir
        b_ = y0-12+np.round(1.5*np.sin(U*.22)+.8*np.sin(U*.6)).astype(int); m = (np.abs(U) <= w-6) & (Y >= y0-31) & (Y <= b_); mets(a, m, T, np.where(Y < y0-27, 3, np.where((U*3+Y) % 23 < 4, 1, 2))); a[m & (Y >= b_-1), :3] = rgb(A_)[2]
        for u in ((0,) if tier == 1 else (-w//2, w//2) if tier == 2 else (-w//2-4, 0, w//2+4)): mets(a, rect(a, cx+u-1, y0-32, cx+u+1, y0-13), CORDE, np.where(Y % 3 == 0, 1, 3))
    for s in (-1, 1):
        l = (8, 9, 10)[tier-1]; piece(a, CO.poteau(y0-h1+3, l), cx+s*w, y0, True)
        if tier > 1: DH.pose_pierre(a, cx+s*w-7-(tier > 2), y0+1, 14+2*(tier > 2), 9, C, g=3+s)
        if tier > 2: [mets(a, rect(a, cx+s*w-5, y, cx+s*w+5, y+3), FER, np.where(X > cx+s*w+2, 4, np.where(X < cx+s*w-2, 2, 3))) for y in (y0-15, h1+16)]; [a.__setitem__((y+1, cx+s*w, slice(0, 3)), rgb(FER)[5]) for y in (y0-15, h1+16)]
    if not ouvert:      # l'armature : les deux chevrons, la perche de devant
        for s in (-1, 1): trace(a, [((cx+s*(w-5), h0, 2), (cx+s*w, h1-3, 2))], CO.POTEAU, cx, h0)
        planche(a, cx-w-4, h1-6, cx+w+4, h1-2, g=2, T=BOIS, ton=3); [DH.ligature(a, cx+s*w, h1-4, 4, 3) for s in (-1, 1)]
    else:
        for s in ((1,) if tier == 1 else (-1, 1)): pendue(a, cx+s*(w-5), h1+13, -s)
        toile(a, cx, h0, h1, w, (4, 4, 6)[tier-1], (12.5, 14.5, 14.5)[tier-1], pays, tier < 3)
    planche(a, cx-w, h0-4, cx+w, h0-1, g=9, T=BOIS, ton=3); [mets(a, rect(a, cx+s*(w+2)-1, h0-5, cx+s*(w+2)+1, h0), BOIS, 2) for s in (-1, 1)]
    if not ouvert:      # la toile roulée sur sa perche, ses liens
        m = (np.abs(U) <= w-4) & (Y >= h0-7) & (Y <= h0+5); b = np.floor((np.abs(U)+4)/8.5).astype(int) % 2 == 0; k = np.where(Y < h0-5, 3, np.where(Y < h0-2, 4, np.where(Y < h0+2, 3, np.where(Y < h0+4, 2, 1)))); mets(a, m, T, k); a[m & ~b, :3] = rgb(LAINE)[k][m & ~b]
        for u in (-w+24, w-24) if tier < 3 else (-46, 46): mets(a, rect(a, cx+u-1, h0-8, cx+u+1, h0+6), CORDE, np.where(Y % 3 == 0, 1, 3)); a[h0+7:h0+13, cx+u+1] = (*CORDE[2][:3], 255)
    if tier > 1 and ouvert: [flamme(a, cx+s*(w+2), h0-3, pays) for s in (-1, 1)]
    if tier > 2:
        if ouvert: flamme(a, cx, h1-54-2, pays, 22, 13, 24)
        pignon(a, cx, h1, pays, ouvert=ouvert)
    sol(a, rect(a, cx-w-9, y0-6, cx+w-4, y0+3)); referme(a); return fini(a, cx, y0)
DUR = {1: (35, (0,)), 2: (51, (-23, 23)), 3: (69, (-43, 0, 43))}
@functools.lru_cache(None)
def comptoir(tier=1, part='tout', postes=(1, 1, 1)):
    """l'étal de la guilde, en dur : un comptoir de brique, un toit de bardeaux, au fond un mur de petits tiroirs à boutons de cuivre. Tier 1 : des poteaux de bois, une place. Tier 2 : des piliers de brique, deux places, l'abeille sur le toit. Tier 3 : trois places, un pignon de brique et de bois où l'abeille trône, deux épis de cuivre au faîte. Le marchand se tient à (DUR[tier][1], -29)"""
    w, places = DUR[tier]; a = vide(240, 230); cx, y0 = 120, 206; Y, X = grille(a); U = X-cx; B, C = BR.cinq('guilde'); T, A_ = PAYS['hors']['tissu'], PAYS['hors']['accent']; O = gam('5a2a10 8a4a1c c07c34 eab45c ffe6a4'); h = 80
    if part != 'devant':
        m = rect(a, cx-w+4, y0-h-6, cx+w-4, y0-24); mets(a, m, M.FONCE, 1); r = random.Random(5); y = y0-h-3
        for j in range(6):      # les tiroirs : jamais tout à fait les mêmes, un bouton ou deux
            x = cx-w+7
            while x < cx+w-7:
                l = min(r.choice((9, 11, 13, 17)), cx+w-7-x)
                if l < 6: break
                d = rect(a, x, y, x+l-1, y+7); t = r.choice((1, 2, 2, 3)); mets(a, d, PLANCHE, np.where(Y == y, min(4, t+1), np.where(Y == y+7, max(0, t-1), t)), False)
                for u in ((x+l//2,) if l < 15 else (x+4, x+l-5)): a[y+3:y+5, u:u+2, :3] = rgb(O)[3]; a[y+3, u+1, :3] = rgb(O)[4]; a[y+5, u:u+2, :3] = rgb(PLANCHE)[0]
                x += l+1
            y += 9
        o = m & (Y < y0-h+14); a[o, :3] = (a[o, :3]*.62).astype(int); o = m & (np.abs(U) > w-12); a[o, :3] = (a[o, :3]*.8).astype(int)      # l'ombre du toit
        if part == 'fond': return fini(a, cx, y0)
    L = [pave(-w+6, w-6, -13, -1, 0, 7, C, 'maconne', h=7, l=17, g=(g := groupe()), dt=0), pave(-w+6, w-6, -13, -1.6, 7, 21, B, 'maconne', h=7, l=15, g=g, dt=1, graine=4), pave(-w+4, w-4, -9, 1, 21, 26, C, 'uni', g=groupe(), dt=1)]
    for s in (-1, 1):
        x = s*w; q = groupe(); L += [pave(x-8, x+8, -3, 2.6, 0, 9, C, 'uni', g=q, dt=1)]
        if tier > 1: L += [pave(x-6.5, x+6.5, -11, 1, 9, h-6, B, 'maconne', h=7, l=13, g=q, dt=1, graine=9+s), pave(x-8, x+8, -3, 2.6, h-6, h, C, 'uni', g=q, dt=1)]
    i, ox, oy = rends(L, 230, 190); colle(a, i, cx-ox, y0-oy)
    if tier == 1: [piece(a, CO.poteau(h-6, 10), cx+s*w, y0-8, True) for s in (-1, 1)]
    i, ox, oy = rends(F.toit(-w-6, w+6, 34, h, 'hors', y=0, stade=2, p=.62, e=5, dx=4), 230, 200); colle(a, i, cx-ox, y0-oy)
    yb = y0-h+2; W = w-(9 if tier > 1 else 7); 
    f = np.abs(U) <= W; d = Y-yb; b_ = np.floor((U+W)/7.).astype(int); lg = 10-np.where(np.abs((U+W) % 7-3) > 2, 2, 0); g = f & (d >= 0) & (d <= lg); a[autour(g) & ~g & (d >= 0)] = (0, 0, 0, 255); pr = b_ % 2 == 0; mets(a, g & pr, T, np.where(d < 3, 1, 2), False); mets(a, g & ~pr, LAINE, np.where(d < 3, 1, 2), False); mets(a, g & (d >= lg-1), A_, np.where(d == lg, 2, 3), False)      # le lambrequin, tout le long
    garnis(a, cx, y0-2, 'hors', tier, places, 2)
    for s in ((1,) if tier == 1 else (-1, 1)): pendue(a, cx+s*(w-(5 if tier == 1 else 7)), yb+13, -s)
    def medaille(y, r_=14.5):
        z = np.hypot(U/r_, (Y-y)/r_) <= 1; mets(a, z, O, np.where(U*.5-(Y-y) > 3, 3, np.where(U*.5-(Y-y) > -6, 2, 1))); z2 = np.hypot(U/(r_-2.4), (Y-y)/(r_-2.4)) <= 1; mets(a, z2, T, np.where(U*.5-(Y-y) > 3, 2, 1)); sigle(a, cx, y-11, 'guilde')
    if tier == 2: medaille(y0-h-18)
    if tier == 3:      # le pignon : des briques entre deux chevrons, une corniche, l'abeille au milieu
        bas, g_ = y0-h+1, 40; ap = bas-round(g_*1.5); e = (Y-ap)/1.5; m = (np.abs(U) <= e) & (Y <= bas); o = (U < -e) & (U >= -e-7) & (Y <= bas-4) & (Y > ap+8) & (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0); a[o, :3] = (a[o, :3]*.66).astype(int)
        br = BR.brique(90, 70, 7, T=BR.MURS['guilde'][0]).astype(int); a[autour(m) & ~m] = (0, 0, 0, 255); a[m, :3] = br[(Y-ap).clip(0, 69), (U+45).clip(0, 89)][m]; a[m, 3] = 255; medaille(bas-20, 14.5)
        mets(a, rect(a, cx-g_-3, bas-3, cx+g_+3, bas+1), BOIS, np.where(Y == bas-3, 4, np.where(Y == bas+1, 1, 3)))
        for s in (-1, 1): q = s*U-(Y-ap)/1.5; f = (q > -5) & (q <= 1.2) & (Y >= ap+1) & (Y <= bas-4); mets(a, f, BOIS, np.where(q > -1, 4 if s > 0 else 3, np.where(q > -3.6, 3 if s > 0 else 2, 1)))
        lettres(a, cx, ap+1, ('...kk...', '..kEDk..', '..kDCk..', '...kk...', '..kEDk..', '.kEEDCk.', '.kEDDCk.', '..kDCk..', '.kEDDBk.', 'kkkkkkkk'), T_('BCDE', O, 1))
    if tier > 1:
        yf = np.nonzero((a[:, cx+w-4, 3] == 255))[0][0]; [lettres(a, cx+s*(w-4), yf+2, ('..kk..', '.kEDk.', '.kDCk.', '..kk..', '.kEDk.', 'kEDDCk', '.kDCk.', 'kEDDBk'), T_('BCDE', O, 1)) for s in (-1, 1)]      # les épis de cuivre
    sol(a, rect(a, cx-w-16, y0-8, cx+w, y0+3)); return fini(a, cx, y0)
# ─── ce qui habite une place : ce qui sert au marché ───
@functools.lru_cache(None)
def mat(pays='plaines'):
    """un mât de place : le poteau de l'île, une traverse, la bannière du royaume"""
    import fort as FO
    a = vide(80, 150); cx, y0 = 40, 136; Y, X = grille(a); planche(a, cx-14, y0-104, cx+14, y0-101, g=4, T=BOIS, ton=3); piece(a, CO.poteau(112, 8), cx, y0, True); e = FO.etendard(pays, 58); colle(a, e, cx-e.width//2, y0-101)
    mets(a, rect(a, cx-8, y0-5, cx+7, y0-1), M.PIERRE, np.where(Y == y0-5, 4, np.where(X > cx+3, 3, 2))); sol(a, rect(a, cx-17, y0-4, cx+5, y0+2)); return fini(a, cx, y0)
@functools.lru_cache(None)
def tas(var=0):
    """ce qu'un marchand décharge à côté de son étal : des caisses clouées, un tonneau, des sacs, un panier"""
    a = vide(100, 90); cx, y0 = 50, 72
    if var == 0:
        for x, y, l, h in ((-15, 0, 28, 17), (-17, -17, 21, 13)):      # des caisses clouées : le corps, un cadre plus clair, une écharpe
            g = groupe(); L = [pave(x-l/2, x+l/2, -14, 0, 0, h, PLANCHE, lame=5, g=g, dt=1)]+[pave(x-l/2, x+l/2, 0, 1.4, z, z+3, M.CHENE, g=(q := groupe()), dt=1) for z in (0, h-3)]+[pave(u, u+3.4, 0, 1.6, 0, h, M.CHENE, axe='z', g=groupe(), dt=1) for u in (x-l/2, x+l/2-3.4)]
            i, ox, oy = rends(L, 90, 80, bas=6); colle(a, i, cx-ox, y0+y-oy)
        i, ox, oy = rends(M.tonneau(16, -2), 90, 80, bas=6); colle(a, i, cx-ox, y0-oy); sol(a, rect(a, cx-36, y0-5, cx+20, y0+2))
    else:
        im = Image.fromarray(a.astype(np.uint8)).copy(); [M.colle_(im, cx+u, y0+v, M.SAC) for u, v in ((-12, -12), (10, -12), (-1, -2))]; a = np.array(im).astype(int); sol(a, ell(a, cx-6, y0-3, 30, 7))
    return fini(a, cx, y0)
@functools.lru_cache(None)
def charrette():
    """la charrette à bras des carriers, chargée des sacs d'un marchand"""
    import chantier_carriere as CH
    i, ox, oy = CH.charrette(2); q = np.array(i).astype(int); q[q[..., 3] < 255] = 0; sol(q, ell(q, ox-4, oy-1, 33, 6)); sol(q, rect(q, ox+28, oy-3, ox+44, oy)); a = vide(q.shape[1], q.shape[0]+20); a[20:] = q; c = Image.new('RGBA', (a.shape[1], a.shape[0])); [M.colle_(c, ox+u, oy+20+v, M.SAC) for u, v in ((-14, -30), (13, -30), (-1, -24))]
    c = np.array(c).astype(int); bord = oy+20-30; Y, X = grille(a); z = (c[..., 3] > 0) & (Y < bord); a[z] = c[z]; return Image.fromarray(a.astype(np.uint8)), ox, oy+20
@functools.lru_cache(None)
def fanions(l=194, h=108, creux=17):
    """les fanions du marché, aux couleurs des quatre camps, d'un mât à l'autre"""
    a = vide(l+30, h+20); cx, y0 = l//2+15, h+12; Y, X = grille(a); U = X-cx; y_ = y0-h+np.round(creux*(1-(U/(l/2))**2)).astype(int); T = [PAYS[p]['tissu'] for p in ('plaines', 'port', 'montagnes', 'hors')]
    n = 13; k0 = (l-16)//n
    for k in range(k0):
        c = -k0*n//2+k*n+n//2; yc = y0-h+round(creux*(1-(c/(l/2))**2)); d = Y-yc; m = (d >= 1) & (d <= 11) & (np.abs(U-c) <= 5-d*.45); mets(a, m, LAINE if k % 2 else T[(k//2) % 4], np.where(U-c > 1, 3, np.where(d < 3, 1, 2)))
    f = (np.abs(U) <= l//2) & (np.abs(Y-y_) <= 1); a[f] = (0, 0, 0, 255); g = (np.abs(U) <= l//2) & (Y == y_); a[g, :3] = rgb(CORDE)[3]; return fini(a, cx, y0)
def scene(coin, objets, gens, poses, out, e=2, m=140):
    """la vraie place, avec ce qu'on y pose : la maquette ne touche pas au plan de l'île. poses : (image, x, y) en pixels"""
    import plan as PL, monde as MO
    garde = PL.OBJETS; PL.OBJETS = objets
    try: c = MO.lieu(*coin)
    finally: PL.OBJETS = garde
    for f, x, y in poses:
        x += m; y += m; c.mets(y, f if f.__code__.co_argcount else (lambda I, f=f, x=x, y=y: DH.dans(I, f(), x, y)))
    import vie as VI
    for i, x, y, v, *k in gens: c.qui(i, x+m, y+m, v) if not k else c.mets(y+m, lambda I, i=i, x=x+m, y=y+m, v=v, k=k[0]: VI.pose_(I, x, y, ('marchand', k, i), v))      # k : quelqu'un habillé en marchand de ce royaume
    a = c.rend().convert('RGB'); a.resize((a.width*e, a.height*e), 0).save(out)
GENS9 = dict(plaines=('perrine_troquet', 'josse_sillon', 'guillemette_sillon', 'arnoul_glaneur', 'ermessinde_motte', 'thomas_javelle', 'alix_javelle', 'raoul_gerbier', 'berthe_gerbier'), port=('alan_comptoir', 'corentin_plume', 'erell_sansport', 'judikael_rouille', 'morwenna_rouille', 'kristen_pioche', 'annick_filon', 'pol_grisou', 'mikael_godet'),
             montagnes=('mahiet_bourse', 'eudes_grattepapier', 'mathurin_lepierre', 'gilles_lepierre', 'evrard_rabot', 'hersent_martelot', 'hugues_caillou', 'guiraud_lachope', 'foulque_machefer'))
# ─── les planches ───
HORS9 = ('ysengrin_bonmarche', 'pacome_batier', 'ermeline_colporte')
def planche_etals(out, W, H, L, Z=4):
    """des étals sur l'herbe, avec leurs marchands. L : (tier, camp, 'ouvert' ou 'ferme' ou 'dur', les places tenues, x, y, le titre)"""
    from PIL import ImageDraw, ImageFont
    import sols as SO, vie as VI
    g = np.array(SO.matiere('herbe'))[..., :3].astype(np.uint8); Y, X = np.mgrid[:H, :W]; o = Image.fromarray(g[Y % 256, X % 256]).convert('RGBA')
    for t, p, e, q, x, y, _ in sorted(L, key=lambda l: l[5]):
        f = (lambda part: comptoir(t, part, q)) if e == 'dur' else (lambda part: etal(t, p, e, q, part)); D_ = DUR if e == 'dur' else TIERS; G = HORS9 if p == 'hors' else GENS9[p]; DH.dans(o, f('fond'), x, y)
        if e != 'ferme': [VI.pose_(o, x+u, y-(29 if e == 'dur' else 22), ('marchand', p, G[k]), 'S') for k, u in enumerate(D_[t][1]) if q[k]]
        DH.dans(o, f('devant'), x, y)
    o = o.resize((W*Z, H*Z), 0); d = ImageDraw.Draw(o); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    for *_, x, y, t in L:
        if t: w = d.textlength(t, font=f)/2; d.rectangle((x*Z-w-8, y*Z+16, x*Z+w+8, y*Z+54), fill=(18, 16, 20)); d.text((x*Z-w, y*Z+19), t, font=f, fill=(255, 236, 190))
    o.convert('RGB').save(out)
if __name__ == '__main__':
    A_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art/kit/'); T3 = (1, 1, 1)
    planche_etals(A_+'etals.png', 440, 208, [(1, 'plaines', 'ouvert', T3, 60, 184, 'Tier 1'), (2, 'plaines', 'ouvert', T3, 184, 184, 'Tier 2'), (3, 'plaines', 'ouvert', T3, 346, 184, 'Tier 3')])
    planche_etals(A_+'etals-camps.png', 530, 380, [(3, 'port', 'ouvert', (1, 0, 1), 92, 180, 'une place libre'), (3, 'montagnes', 'ouvert', T3, 265, 180, ''), (3, 'hors', 'ouvert', (1, 1, 0), 438, 180, ''), (1, 'port', 'ferme', T3, 66, 354, 'sans marchand'), (2, 'montagnes', 'ferme', T3, 216, 354, 'sans marchand'), (3, 'hors', 'ferme', T3, 420, 354, 'sans marchand')], 3)
    planche_etals(A_+'etals-guilde.png', 460, 200, [(1, 'hors', 'dur', T3, 64, 176, 'Tier 1'), (2, 'hors', 'dur', T3, 190, 176, 'Tier 2'), (3, 'hors', 'dur', T3, 356, 176, 'Tier 3')])
