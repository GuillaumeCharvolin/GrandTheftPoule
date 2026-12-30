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
L34 = {1: (62, (31,)), 2: (94, (24, 70)), 3: (132, (22, 66, 110))}      # de trois quarts : la longueur du comptoir, et chaque place
@functools.lru_cache(None)
def tenture(l, h, pays, g=0):
    """la toile tendue derrière les marchands : du lin clair pendu à sa perche, de grands plis inégaux qui s'ouvrent vers le bas, une bande tissée aux couleurs du camp. Des plis serrés et réguliers faisaient une tôle ondulée"""
    T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; r = random.Random(7+g); y, x = np.mgrid[:h, :l].astype(float); v = y/h; c, q = [], -r.randint(2, 9)
    while q < l+20: e = r.choice((13, 17, 15, 21, 18)); c.append((q, e)); q += e
    k = np.full((h, l), 2); o = np.zeros((h, l, 3))
    for i, (q, e) in enumerate(c):      # un pli : son ventre au jour, à droite ; son creux à gauche, qui naît et meurt à sa hauteur à lui
        q_ = q+2.6*np.sin(v*2.4+i*2.1)+(v-.5)*((i*5 % 7)-3); d = x-q_; f = (d >= 0) & (d < e); w = e*(.3+.14*np.sin(v*3.4+i*1.3)); k[f & (d > e*.5-w*.5) & (d < e*.5+w)] = 3; k[f & (d > e*.55) & (d < e*.55+w*.45) & (v > .1+.08*(i % 4)) & (v < .55+.1*(i % 4))] = 4
        a0, a1 = .04+.1*(i*3 % 4), 1.05-.12*(i*2 % 3); g_ = np.clip(np.minimum(v-a0, a1-v)*7, 0, 1); k[f & (d < g_*(2.2+2*v))] = 1
    o[:] = rgb(LIN)[k]; y1 = h-11 if g else 23; b = (y >= y1) & (y < y1+4); o[b] = rgb(T)[np.clip(k, 1, 3)][b]; b = (y == y1-1) | (y == y1+4); o[b] = rgb(A_)[np.clip(k-1, 1, 2)][b]; return o
@functools.lru_cache(None)
def tete_couchee(pays, sens, ech=1.):
    """la tête du camp couchée sur une toile vue de trois quarts (R, 28/12 : « les sigles, tu dois les tourner de 3/4 aussi ») : le long du comptoir, deux pixels de côté pour un vers le haut ; dans l'autre sens, la diagonale des rayures. On la grossit d'abord huit fois en gardant ses angles nets, puis chaque pixel prend la couleur la plus présente sous lui"""
    o = vide(80, 80); sigle(o, 40, 20, 'guilde' if pays == 'hors' else pays); q = np.argwhere(o[..., 3] == 255); (h0, w0), (h1, w1) = q.min(0), q.max(0); o = o[h0-1:h1+2, w0-1:w1+2]; T = sorted({tuple(int(k) for k in c) for c in o[o[..., 3] == 255]}, key=sum); n = np.zeros(o.shape[:2], int)
    for k, c in enumerate(T): n[(o == c).all(-1)] = k+1
    for _ in range(3):      # « Scale2x » : les escaliers d'un pixel deviennent des pentes
        p = np.pad(n, 1, mode='edge'); A, B, C, D, E = p[:-2, 1:-1], p[1:-1, 2:], p[1:-1, :-2], p[2:, 1:-1], n; g = np.zeros((n.shape[0]*2, n.shape[1]*2), int)
        g[::2, ::2] = np.where((C == A) & (C != D) & (A != B), A, E); g[::2, 1::2] = np.where((A == B) & (A != C) & (B != D), B, E); g[1::2, ::2] = np.where((D == C) & (D != B) & (C != A), C, E); g[1::2, 1::2] = np.where((B == D) & (B != A) & (D != C), D, E); n = g
    H, W = n.shape; R = 30; r = np.zeros((2*R, 2*R, 4), np.uint8); s = (np.arange(6)+.5)/6-.5
    for y in range(-R, R):
        for x in range(-R, R):
            dx, dy = np.meshgrid(x*sens+s, y+s); h = (dx-dy)/1.5; v = dx-h; j, i = np.floor(H/2+v*8/ech).astype(int), np.floor(W/2+h*sens*8/ech).astype(int); d = (j >= 0) & (j < H) & (i >= 0) & (i < W); c = np.bincount(n[j[d], i[d]], minlength=len(T)+1); c[0] += (~d).sum()
            if c[0] <= 18: c[0] = 0; c = c*np.array([0]+[1.35 if sum(t[:3]) < 200 else 1 for t in T]); r[y+R, x+R] = T[int(c.argmax())-1]
    return r
def tete34(a, cx, y1, W, TT, pays, sens):
    """au milieu du pan uni"""
    r = tete_couchee(pays, sens, {'plaines': 1.2, 'port': 1.2}.get(pays, 1.05)); t = TT*.45; u = W/2-t; x, y = math.floor(cx+sens*u)-30, math.floor(y1+4-u/2-1.5*t)-30; z = r[..., 3] == 255; a[y:y+60, x:x+60][z] = r[z]
@functools.lru_cache(None)
def etal34(tier=3, pays='plaines', sens=1, etat='ouvert', postes=(1, 1, 1), part='tout'):
    """le même étal, de trois quarts (« peut être avec des étales de 3/4 ? »), aux mêmes trois tiers : redessiné sur la pente nette de `porte34.py`, deux pixels de côté pour un vers le haut. sens = 1 : il regarde le sud-est ; -1 : le sud-ouest (la forme retournée, le jour refait). La tête du camp reste droite sur son pan (`tete34`).
    p : le long du comptoir ; b : vers le fond ; z : la hauteur. Le pied rendu est le coin du comptoir le plus près de nous. part : 'fond' (les poteaux derrière les marchands), 'devant', ou 'tout'"""
    a = vide(250, 250); cx, y0 = (76 if sens > 0 else 173), 226; Y, X = grille(a); U = (X-cx)*sens; L, D, ZC, ZF, TT = L34[tier][0], 33, 20, 82, 40; places = L34[tier][1]; T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']
    kf, kb = (1.04, .82) if sens > 0 else (.97, 1.04)      # le jour vient de droite : sur le comptoir, ou sur le bout de l'étal
    def pose(m, c, trait=True):
        if trait: a[autour(m) & ~m] = (0, 0, 0, 255)
        a[m, :3] = np.clip(c[m], 0, 255); a[m, 3] = 255
    devant = lambda p0, p1, z0, z1, b=0: (lambda q, v: ((q >= p0) & (q < p1) & (v >= z0) & (v < z1), q, v))(U+b, y0-(U+b)//2-b//2-(b % 2)*0-Y)
    bout = lambda b0, b1, z0, z1, p=0: (lambda q, v: ((q >= b0) & (q < b1) & (v >= z0) & (v < z1), q, v))(p-1-U, y0-p//2-(p-1-U)//2-Y)
    def dessus(p0, p1, b0, b1, z): Z = y0-z-Y; q, b = Z+(U+1)//2, Z-U//2; return (q >= p0) & (q < p1) & (b >= b0) & (b < b1), q, b
    def poteau(p, b, h, k=1.):
        """un poteau vu par l'angle : une face à l'ombre, une au jour"""
        u = U-(p-b); m = (np.abs(u) <= 3) & (Y <= y0-(p+b)//2+1-np.abs(u)//2) & (Y > y0-(p+b)//2-h); r = np.random.RandomState(p+b+7); fil = r.rand(13)[(Y//5+u) % 13] < .22; c = rgb(BOIS)[np.where(u*sens > 0, 3, 1)-(fil & (u*sens > 0))]*k; pose(m, c)
        if tier > 2 and k == 1:      # deux cercles de fer
            z_ = y0-(p+b)//2+1-np.abs(u)//2-Y; f = (np.abs(u) <= 4) & (np.abs(z_-h+22) <= 1); pose(f, rgb(FER)[np.where(u*sens > 0, 4, 2)]); f = m & (z_ < 6); a[f, :3] = rgb(FER)[np.where(z_ == 5, 4, np.where(u*sens > 0, 3, 1))][f]; a[m & (z_ == 6), :3] = 0      # en bas, un sabot de fer
    if part != 'devant':
        if etat == 'ouvert': m, q, v = devant(4, L-4, 3, ZF+10, D); t = tenture(L-8, ZF+7, pays, 1); q = q-4 if sens > 0 else L-9-q; c = t[(ZF+9-v).clip(0, ZF+6), q.clip(0, L-9)]*(1 if sens > 0 else .95); c[v > ZF-14] *= .88; pose(m, c)      # la tenture du fond, la même que de face
        [poteau(p, D, ZF+16, .84) for p in (3, L-3)]
    if part == 'fond': return fini(a, cx, y0)
    if etat == 'ouvert' and part != 'devant':
     sm, _, _ = dessus(0, L, 0, D, 0); a[sm & (a[..., 3] == 0)] = (0, 0, 0, 44)      # une ombre légère, au sol seulement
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
        for w_ in (8, L-10): f = m & (np.abs(q-w_) <= 1) & (b == 2); a[f, :3] = rgb(FER)[4]
    def pied():      # le socle de pierre : à fleur du comptoir, d'un poteau à l'autre, il ne dépasse nulle part (R, 28/12 : « la pierre blanche va trop loin »)
        C = np.array([q[:3] for q in BR.cinq(pays)[1]], float); m, q, v = devant(0, L, 0, 7); n, q1, v1 = bout(0, 10, 0, 7); c = np.zeros(m.shape+(3,)); nb = (q+7)//19
        c[m] = (C[np.where(v >= 6, 4, np.where(v < 2, 1, 2+(nb*7 % 3 == 0)))]*(1 if sens > 0 else .9))[m]; c[m & ((q+7) % 19 == 0) & (v < 6)] = C[0]*.6; c[n] = (C[np.where(v1 >= 6, 3, np.where(v1 < 2, 1, 2))]*(.84 if sens > 0 else 1.04))[n]; pose(m | n, c)
    if etat == 'ferme':      # une housse liée sur le comptoir ; l'armature ; la toile roulée sur la perche du faîte
        m, q, b = dessus(-1, L+1, -2, 10, ZC+5); n, q1, v1 = devant(-1, L+1, ZC-8, ZC+5, -2); e, q2, v2 = bout(-2, 10, ZC-7, ZC+5, -1); creux = np.round(1.5*np.sin(q1*.22)+.8*np.sin(q1*.6)); n &= v1 >= ZC-6+creux; c = np.zeros(m.shape+(3,)); R = rgb(T)
        c[m] = R[np.where(b < 0, 4, np.where(b > 7, 2, 3))][m]; c[n] = R[np.where((q1*3+v1) % 23 < 4, 0, 2 if sens > 0 else 1)][n]; c[n & (v1 < ZC-4+creux)] = rgb(A_)[2]; e &= ~n; c[e] = R[1 if sens > 0 else 2]; c[e & (v2 < ZC-5)] = rgb(A_)[2]; pose(m | n | e, c)
        for w_ in ((L//2,) if tier == 1 else (17, L//2, L-18)): f = (m & (np.abs(q-w_) <= 1)) | (n & (np.abs(q1-w_) <= 1)); pose(f, rgb(CORDE)[np.where(Y % 3 == 0, 1, 3)])
        for w_ in (3, L-3):      # les deux chevrons
            u0, u1 = w_-D, w_; yl = y0-(w_+D)//2-ZF-15+(U-u0)*((w_+D)//2+15-w_//2-1)/(u1-u0); f = (U >= u0) & (U <= u1) & (np.abs(Y-yl) <= 2); pose(f, rgb(BOIS)[np.where(Y-yl < -1, 3, np.where(Y-yl > 1, 1, 2))]*.86)
        if tier > 1: pied()
        for w_ in (0, L): poteau(w_, 0, ZF+4)
        f, q1, v1 = devant(-5, L+5, ZF-5, ZF, -4); pose(f, rgb(BOIS)[np.where(v1 == ZF-1, 4, np.where(v1 == ZF-5, 1, 3))])
        for w_ in (0, L): f = (np.abs(U-w_) <= 4) & (np.abs(Y-(y0-ZF+4-w_//2)) <= 4); pose(f, rgb(CORDE)[np.where((Y+U) % 3 == 0, 1, 3)])
        d = Y-(y0-ZF+4-U//2-np.ceil(1.5*TT)); W = L+8; f = (U >= -TT-3) & (U < W-TT+3) & (d > -4) & (d <= 0); pose(f, rgb(BOIS)[np.where(d == -3, 4, np.where(d == 0, 1, 3))])
        f = (U >= -TT+4) & (U < W-TT-4) & (d > -8) & (d <= 6); k = np.where(d < -5, 3, np.where(d < -2, 4, np.where(d < 2, 3, np.where(d < 5, 2, 1))))-(sens < 0)*(d > -2); T1 = (U+TT-4)//9 % 2 == 0; pose(f, np.where(T1[..., None], rgb(T)[k.clip(0, 4)], rgb(LAINE)[k.clip(0, 4)]))
        for w_ in (-TT+18, W//2-TT, W-TT-18): f = (np.abs(U-w_) <= 1) & (d > -9) & (d <= 7); pose(f, rgb(CORDE)[np.where(Y % 3 == 0, 1, 3)])
        sol(a, np.roll(dessus(0, L, 0, 14, 0)[0], (3, -7), (0, 1))); return fini(a, cx, y0)
    if tier > 1: pied()
    # devant : une couture par place, et ce que le camp pend entre deux places. Une image plate mise de travers n'a pas de volume (R, 28/12) : le drap passe par-dessus le plateau et retombe, le rayon de miel est un coffret, la toison est une masse
    entre_ = {1: (L//2-22, L//2+22), 2: (L//2,), 3: (44, 88)}[tier]; ombre_ = lambda m: a.__setitem__((o_ := np.roll(m, (2, -2), (0, 1)) & ~m & (a[..., 3] == 255), slice(0, 3)), (a[o_, :3]*.7).astype(int))
    plein = lambda m: m | np.roll(m, 1, 0) & np.roll(m, -1, 0)
    for u in places:
        o = vide(60, 60); couture(o, 30, 40, pays, True); f0 = 40-19-6      # le même tissage que de face : 16 rangs, du bord du plateau au bas
        if pays == 'hors':      # un coffret de chêne, vissé au comptoir : sa face, son dessus, son bout
            W_ = rgb(gam('3a1c08 5c3210 7c4a1e a4682e c88c48')).astype(float); m, q, v = devant(u-14, u+15, 6, 24, -5); n, q1, v1 = bout(-5, -1, 6, 24, u-14); e, _, b = dessus(u-14, u+15, -5, -1, 24); ombre_(m | n | e); c = np.zeros(m.shape+(3,)); k = (q-u) if sens > 0 else (u-q); c[m] = (o[(f0+23-v).clip(0, 59), (30+k).clip(0, 59), :3]*(1 if sens > 0 else .96))[m]; c[n] = W_[1 if sens > 0 else 2]; z = plein(m | n | e); c[z & ~m & ~n] = W_[4]; d = np.abs(q-u); f = m & (d <= 12) & (v >= 8) & (v <= 22); c[m & ~f] = W_[3]; c[m & (v == 6)] = W_[1]; c[f] = W_[0]*1.15; pose(z, c)
            Y_, X_ = grille(a); t = np.argwhere(m & (q == u) & (v == 15))[0]; P_ = [(6*i, 3*sens*i+6*j) for i in range(-3, 4) for j in range(-5, 6)]; ds = np.stack([(X_-t[1]-x)**2+(Y_-t[0]-y)**2*1.1 for x, y in P_]); n_ = ds.argmin(0)      # les alvéoles : un vrai nid d'abeilles dont les rangs suivent la pente ; chaque point va à son alvéole la plus proche
            dx, dy = X_-t[1]-np.array(P_)[n_][..., 0], Y_-t[0]-np.array(P_)[n_][..., 1]; mur = (np.roll(n_, -1, 1) != n_) | (np.roll(n_, -1, 0) != n_); w_ = f & ~mur; vide_ = np.isin(n_, [P_.index((6*i, 3*sens*i+6*j)) for i, j in ((1, 0), (-2, -1))]); M_ = rgb(gam('4a2408 b86c18 e09c2c f8cc68')); k = np.where(vide_, 0, np.where((dy <= -2) | (dy <= -1) & (dx >= 1), 3, np.where((dy >= 2) | (dx <= -2) & (dy >= 1), 1, 2))); a[w_, :3] = M_[k][w_]
            # par-dessus, un drap brun galonné d'or : il couvre le plateau et retombe sur le haut du coffret en trois pointes (R, 28/12 : « les autres ont tous un tapis qui remonte »)
            m, q, v = devant(u-13, u+14, 0, 26, -6); w = ((q-u)+13.5) % 9; bas = 18+np.round(np.abs(w-4.5)*1.05).astype(int); m &= v >= bas; e, qe, b = dessus(u-13, u+14, -6, 7, 26); ombre_(m); R, G = rgb(T).astype(float), rgb(A_).astype(float); c = np.zeros(m.shape+(3,)); c[m] = R[2]; c[m & (v == 25)] = R[4]; z = plein(m | e); c[z & ~m] = R[3]; c[z & ~m & ~e] = R[4]
            c[e & ~m & ((np.abs(qe-u) == 11) | (b == 5))] = G[-1]; c[m & (v < bas+2)] = G[2]; c[m & (v < bas+1)] = G[1]; pose(z, c)
            continue
        m, q, v = devant(u-14, u+15, 0, 25, -3); bas = 9+np.round(1.3*np.sin((q-u)*.52+.6)).astype(int); m &= v >= bas; e, qe, b = dessus(u-14, u+15, -3, 6, 25); ombre_(m); c = np.zeros(m.shape+(3,)); k = (q-u) if sens > 0 else (u-q); R, G = rgb(T).astype(float), rgb(A_ if pays != 'plaines' else BLE).astype(float)
        c[m] = o[(f0+24-v).clip(0, f0+15), (30+k).clip(16, 44), :3][m]; pl = np.sin((q-u)*.52+.6); c[m & (v < 16) & (pl > .75)] *= .84; c[m & (v == 24)] = R[4]      # il plie sur l'arête, il fait trois vagues en bas
        z = plein(m | e); c[z & ~m] = R[3]; c[z & ~m & ~e] = R[4]; g = e & ~m & ((np.abs(qe-u) == 12) | (b == 4)); c[g] = G[-1]; h_ = m & (v < bas+2); c[h_] = G[np.where(v == bas, len(G)-3, len(G)-2)][h_]; pose(z, c)
        for x, y in SIGNES[pays]: motif(a, cx+sens*(u+x+3), y0-(u+x)//2-10-(pays == 'montagnes')+y, pays)
        if pays == 'montagnes': laine34(a, cx, y0, u, sens)
    for u in entre_[:1] if tier == 1 else entre_:      # au premier niveau, celui du fond passerait derrière le poteau (R, 28/12 : « le foin rentre dans la poutre »)
        x, y = cx+sens*(u+3), y0-u//2+1      # le bas du comptoir, à cet endroit
        if pays == 'plaines': o = vide(*a.shape[1::-1]); accroche(o, x, y-2, pays); z = o[..., 3] == 255; ombre_(z); a[z] = o[z]
        elif pays == 'port': filet34(a, cx, y0, u, sens, devant)
        elif pays == 'montagnes': toison34(a, cx, y0, u, sens)
    [lettres(a, cx+sens*u, y0-ZC-6-(u+2)//2, (BALANCE, LIVRE, PLUME)[k], OUTILS()[k]) for u, k in zip(entre_, {1: (0, 2), 2: (0,), 3: (0, 1)}[tier])]
    for p in (0, L): poteau(p, 0, ZF+4)
    q, qx, qy = CO.lanterne(); [colle(a, q, cx+sens*u-qx, y0-u//2-ZF+21-qy) for u in ((L-13,) if tier == 1 else (13, L-13))]
    # la toile : rayée du faîte au bord, un grand pan uni au milieu, un galon de chaque côté
    K = y0-ZF-Y; t_ = (K+4-U//2)/1.5; p = U+t_-4; W = L+8; c0 = 15; l = (W/2-c0)/6; h = p+4-W/2; f = np.abs(h); b = np.where(f <= c0, 0, 1+np.floor((f-c0)/l)).clip(0, 6).astype(int); u = np.where(b == 0, (h+c0)/(2*c0), np.where(h > 0, (f-c0)/l-(b-1), b-(f-c0)/l)); i_ = b*np.sign(h).astype(int)
    m = (t_ >= 0) & (t_ <= TT) & (h >= -W/2) & (h < W/2); vv = 1-t_/TT; onde = .8+.07*np.sin(i_*2.3+1)+.1*(np.abs(u-.5)*2)**2; k = np.where(vv < .1, 4, np.where(vv < onde, 3, 2)); e = np.where(b == 0, .07, .2); k = np.where((u < e) & (vv > .1), k-1, k); k = np.where((u > 1-e*1.2) & (vv > .16) & (vv < onde-.1), 4, k)
    T1 = b % 2 == 0; col = np.where(T1[..., None], rgb(T)[k.clip(0, len(T)-1)], rgb(LAINE)[k.clip(0, 4)]); g = (b == 0) & (f >= c0-2.6) & (f < c0-1.2); col[g] = rgb(A_)[3 if len(A_) > 3 else -1]
    # le bout de la toile, qui retombe sur le côté ; puis le feston, le long du comptoir
    ye = y0-ZF+4+U; d = Y-ye; cote = (U >= -TT) & (U < 0) & (d > 0) & (d <= 8+((U//6) % 2)); a[autour(cote) & ~cote] = (0, 0, 0, 255); mets(a, cote, T, np.where(d > 6, 1, 2), False); a[cote & (d >= 8), :3] = rgb(A_)[2]
    ph = U-4; h = ph+4-W/2; f = np.abs(h); bf = np.where(f <= c0, 0, 1+np.floor((f-c0)/l)).clip(0, 6).astype(int); uf = np.where(bf == 0, (h+c0)/(2*c0), np.where(h > 0, (f-c0)/l-(bf-1), bf-(f-c0)/l)); tr = np.abs(uf-.5)*np.where(bf == 0, 2*c0, l); d = Y-(y0-ZF-U//2+4); long = np.where(bf == 0, 15-np.floor(f*.55).astype(int), 9-np.where(tr > l/2-1.5, 3, np.where(tr > l/2-2.7, 1, 0)))
    g = (U >= 0) & (U < W) & (d > 0) & (d <= long); F1 = bf % 2 == 0; k = 2; a[autour(g) & ~g & ~cote] = (0, 0, 0, 255); mets(a, g & F1, T, np.where(d == 1, k-1, k), False); mets(a, g & ~F1, LAINE, np.where(d == 1, 0, k-(sens < 0)*0), False); mets(a, g & (d >= long-1), A_, np.where(d == long, 2, 3), False)
    i2 = bf*np.sign(h).astype(int); a[g & (np.roll(i2, sens, 1) != i2) & (d > 1), :3] = 0; a[autour(m) & ~m & ~g & ~cote] = (0, 0, 0, 255); pose(m, col, False)
    # la tête du camp, brodée sur le pan uni, comme de face (R, 28/12 : « sur les étals latéraux, il n'y a pas le sigle »)
    tete34(a, cx, y0-ZF, W, TT, pays, sens)
    # les mêmes flammes que de face, au bout du faîte : le mât passe derrière la perche, une ligature de corde les tient ensemble (R, 28/12 : « leur layer est bizarre »)
    F_ = () if tier < 2 else (-TT, W-TT-1) if tier == 2 else (-TT, (W-2*TT)//2, W-TT-1); yb = lambda u: int(y0-ZF+4-u//2-math.ceil(1.5*TT))
    for u in F_: flamme(a, cx+sens*u, yb(u), pays, *((17, 11, 27) if tier == 3 and u not in (-TT, W-TT-1) else (13, 8, 22)))
    # la perche du faîte
    d = Y-(y0-ZF+4-U//2-np.ceil(1.5*TT)); n = (U >= -TT-3) & (U < W-TT+3) & (d > -4) & (d <= 0); c = rgb(BOIS)[np.where(d == -3, 4, np.where(d == 0, 1, 3))]; pose(n, c)
    for u in F_: q = (np.abs(X-cx-sens*u) <= 1) & n; q |= np.roll(q, -1, 0) & (np.abs(X-cx-sens*u) <= 1); a[(np.abs(X-cx-sens*u) == 2) & n] = (0, 0, 0, 255); a[q, :3] = rgb(CORDE)[np.where((Y+X) % 3 == 0, 1, np.where((Y+X) % 3 == 1, 4, 3))][q]; a[q, 3] = 255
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
    creux = np.where(b == 0, 1, np.round(2*np.cos(p*.2))).astype(int); bas = h1+creux; m = (np.abs(f) <= 1) & (Y >= h0) & (Y <= bas); v = (Y-h0)/(h1-h0); onde = .74+.08*np.sin(i_*2.3+1)+.1*(np.abs(u-.5)*2)**2; k = np.where(v < .08, 4, np.where(v < onde, 3, 2)); e = np.where(b == 0, .1, .2)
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
def motif(a, x, y, pays, bord=99):
    """un seul signe tissé, posé sur sa ligne (x, y) : un épi, un sommet, une écaille. Toujours droit : sur un étal de trois quarts, c'est la ligne qui penche, pas le signe"""
    T, A = PAYS[pays]['tissu'], PAYS[pays]['accent'] if pays != 'plaines' else BLE; n = len(A)-1
    if pays == 'plaines': lettres(a, x, y, EPI, dict(zip('CDE', A[1:])))
    elif pays == 'montagnes': lettres(a, x, y, MONT, dict(W=LAINE[4], C=A[1], D=A[2], E=A[min(3, n)]))
    else:
        E = [(i, v) for v, w in enumerate((2, 2, 1, 0)) for i in range(-w, w+1)]
        for i, v in {(i+p, v+q) for i, v in E for p, q in ((-1, 0), (1, 0), (0, 1))}:
            if abs(i) <= bord: a[y-3+v, x+i, :3] = rgb(T)[0]
        for i, v in E: a[y-3+v, x+i, :3] = rgb(A)[n if i > 0 and v < 2 else n-2 if i == -2 or v > 2 else n-1]
SIGNES = {'plaines': [(-8, 0), (0, 0), (8, 0)], 'montagnes': [(-7, 0), (7, 0), (0, 0)], 'port': [(x, 0) for x in (-6, 0, 6)]+[(x, -3) for x in (-9, -3, 3, 9)]}
def couture(a, cx, y0, pays, nu=False, haut=4, l=14):
    """une par place : la pièce tissée que le marchand pend devant lui (elle dit : ici, il y a une place). Les épis des plaines, les écailles du port, les sommets des montagnes ; à la guilde, en dur : un rayon de miel dans son cadre de chêne"""
    Y, X = grille(a); u = X-cx; h = y0-19
    if pays == 'hors':
        W_ = gam('3a1c08 5c3210 7c4a1e a4682e c88c48'); m = (np.abs(u) <= 14) & (Y >= h-6) & (Y <= h+11); mets(a, m, W_, np.where((Y == h-6) | (u == 14), 4, np.where((Y == h+11) | (u == -14), 1, 3))); v = m & (np.abs(u) <= 12) & (Y >= h-4) & (Y <= h+9); a[v, :3] = rgb(W_)[0]      # un cadre de chêne
        L = ('..####......', '.#....#.....', '#......#....', '........####', '#......#....', '.#....#.....'); t = np.array([[c == '#' for c in l] for l in L]); q, w = u+15, Y-(h-3); f = v & t[w % 6, q % 12]; ax, ay = np.floor(q/12.+.0).astype(int), np.floor(w/6.).astype(int)
        A = (q % 12 >= 1) & (q % 12 <= 6) | ((q % 12 == 0) | (q % 12 == 7)) & (w % 6 == 3); by = np.floor((w-3)/6.).astype(int); bx = np.where(q % 12 >= 6, ax, ax-1); c = np.where(A, (ax*2+ay*5) % 7, (bx*2+by*5+3) % 7); plein = v & ~f & ~np.isin(c, (1, 6)); M_ = gam('8a4c10 b86c18 e09c2c f8cc68')
        hy = np.where(A, w % 6, (w-3) % 6); a[v & ~f, :3] = rgb(W_)[1]; a[plein, :3] = rgb(M_)[2]; a[plein & (hy >= 5), :3] = rgb(M_)[1]; a[plein & (hy == 1), :3] = rgb(M_)[3]; a[v & f, :3] = rgb(W_)[0]
        for x, y in ((-14, h-6), (14, h-6), (-14, h+11), (14, h+11)): a[y, cx+x] = (0, 0, 0, 255)
        if not nu:      # le drap brun galonné d'or des étals de côté (R, 28/12 : « le petit truc que t'as rajouté, mets-le de face aussi, et sur les étals ++ de la guilde ») : il couvre le plateau (haut : sa profondeur) et retombe sur le cadre en trois pointes
            R, G = rgb(PAYS['hors']['tissu']), rgb(PAYS['hors']['accent']); y1 = h-6; bas = y1+6-np.round(np.abs((u+13.5) % 9-4.5)*1.05).astype(int); m = (np.abs(u) <= 13) & (Y >= y1-haut) & (Y <= bas); a[autour(m) & ~m] = (0, 0, 0, 255)
            a[m, :3] = R[np.where(Y < y1, 3, np.where(Y == y1, 4, 2))][m]; a[m, 3] = 255; a[m & (Y < y1) & ((np.abs(u) == 11) | (Y == y1-haut+1) & (np.abs(u) < 11)), :3] = G[-1]; a[m & (Y > bas-2), :3] = G[2]; a[m & (Y == bas), :3] = G[1]
        return
    T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; A = A_ if pays != 'plaines' else BLE; n = len(A)-1; m = (np.abs(u) <= l) & (Y >= h-6) & (Y <= h+9)
    mets(a, m, T, np.where(Y < h-1, 3, np.where((Y == h-1) | (Y == h+9), 1, 2))); b = m & ((np.abs(u) == l-2) & (Y < h+8) | ((Y == h+7) & (not nu) | (Y == h-4)) & (np.abs(u) <= l-2)); a[b, :3] = rgb(A)[n-1]; a[b & (Y < h-1), :3] = rgb(A)[n]
    if not nu: [motif(a, cx+x+d, h+5+y, pays) for d in range(-(l-14)//24*24, (l-14)//24*24+1, 24) for x, y in SIGNES[pays]]      # l : sa demi-largeur ; une seule grande pièce pour une grande place
    f = (np.abs(u) <= l) & (Y >= h+10) & (Y <= h+12)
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
def laine34(a, cx, y0, u, sens):
    """le bord de laine du drap des montagnes : un bourrelet épais, son dessus au jour, son dessous à l'ombre ; il dépasse du drap et porte son ombre sur la pierre"""
    Y, X = grille(a); W = (X-cx)*sens-u-3; V = y0-(X-cx)*sens//2+7-Y; b = np.round(np.abs(np.sin((W+15)*math.pi/7.4))*1.6); m = (W >= -15) & (W <= 14) & (V >= 10-b) & (V <= 14+(b > .8)); o = np.roll(m, 2, 0) & ~m & (a[..., 3] == 255); a[o, :3] = (a[o, :3]*.62).astype(int)
    a[autour(m) & ~m] = (0, 0, 0, 255); f = (W+15) % 7.4; k = np.where(V >= 14, 3, np.where(V >= 12, 3, np.where(V >= 11, 2, 1))); k = np.where((f < 1.3) & (V < 14), k-1, k); k = np.where((V <= 9) | (V == 10) & (f < 2.4), 0, k); a[m, :3] = rgb(TOISON)[np.clip(k, 0, 3)][m]; a[m, 3] = 255
def toison34(a, cx, y0, u, sens):
    """une toison jetée sur le comptoir, de trois quarts : une masse épaisse, qui couvre l'arête du plateau et retombe en deux pattes ; de grands tons, quelques mèches"""
    Y, X = grille(a); W = (X-cx)*sens-u-3; V = y0-(X-cx)*sens//2+2-Y      # le long du comptoir, la hauteur
    g = np.where(W < 0, 0, 2.1); bord = 5.4+1.5*np.abs(np.sin((V+g)*math.pi/5.2)); bas = 6-np.round(1.9*np.abs(np.sin((W+7.2)*math.pi/4.9))).astype(int)+np.where(np.abs(W) > 4.9, 2, 0); m = (np.abs(W) <= bord) & (V >= bas) & (V <= 26) | (np.abs(W-1) <= 5.6) & (V > 25) & (V <= 30-np.abs(W-1)*.5)      # le tour en boucles : fendue en bas, elle faisait un pantalon
    o = np.roll(m, (2, -2), (0, 1)) & ~m & (a[..., 3] == 255); a[o, :3] = (a[o, :3]*.62).astype(int); a[autour(m) & ~m] = (0, 0, 0, 255); D = (X-cx)-sens*(u+3)
    k = np.full(m.shape, 2); k[(V > 21+np.sin(W*.9)) & (V < 27)] = 3; k[(D > .5+1.2*np.sin(V*.8)) & (V > 13+np.sin(W)) & (V < 27)] = 3; k[(D < -3+1.2*np.sin(V*.7+1)) & (V < 22)] = 1; z = (V < bas+4) & (k > 1); k[z] -= 1; k[(V < bas+2) & (D < 3)] = 0; a[m, :3] = rgb(TOISON)[k][m]; a[m, 3] = 255
    for p, v in ((1, 19), (-2, 15), (3, 12)):      # trois boucles, pas plus : la masse d'abord
        x_ = cx+sens*(u+3+p); y_ = y0-(u+3+p)//2+2-v
        for i, j, t in ((-1, -1, 1), (-1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 0, 3), (1, 0, 3)):
            if m[y_+j, x_+i]: a[y_+j, x_+i, :3] = rgb(TOISON)[t]
def filet34(a, cx, y0, u, sens, devant):
    """un bout de filet pendu à deux clous, de trois quarts : il fait un ventre, ses flotteurs de liège pèsent en bas"""
    m, q, v = devant(u-7, u+7, 0, 23, -3); w = (q-u)/6.5; bas = 9+np.round(w*w*6).astype(int); z = m & (v >= bas) & (np.abs(w) <= 1); ventre = np.round(np.cos(w*1.5)*2).astype(int); f = z & ((v+ventre+(q-u)//2) % 5 == 0); f2 = z & ((q-u+ventre*(v < 17)) % 5 == 0); a[z, :3] = (a[z, :3]*.62).astype(int); a[f2, :3] = rgb(CORDE)[2]; a[f, :3] = rgb(CORDE)[np.where(w*sens > .1, 4, 3)][f]
    b = m & (np.abs(v-22) <= 1); a[b] = (0, 0, 0, 255); a[m & (v == 22), :3] = rgb(CORDE)[4]; b = m & (np.abs(v-bas) <= 1); a[b] = (0, 0, 0, 255); a[m & (v == bas), :3] = rgb(CORDE)[3]
    for p in (-6, 0, 6): lettres(a, cx+sens*(u+p+3), y0-(u+p)//2+3-(9+round((p/6.5)**2*6))+3, ('.kkkk.', 'kDEECk', 'kCDDBk', 'kBCCAk', '.kkkk.'), T_('ABCDE', gam('5a200c 7c3212 b0521e e08038 f8c078')))
def entre(tier, w): return {1: (-22, 22), 2: (0,), 3: (-21, 22)}[tier]      # le milieu de ce qui sépare deux places (seul : ses deux côtés)
def garnis(a, cx, y0, pays, tier, places, dy=0):
    """le comptoir : une couture par place ; entre deux places, ce que le camp y pend et ce qui sert à compter (la balance, le livre, la plume)"""
    B = {1: (0, 2), 2: (0,), 3: (0, 1)}[tier]; [couture(a, cx+u, y0, pays) for u in places]; [accroche(a, cx+u, y0, pays) for u in entre(tier, 0) if not dy]
    for u, k in zip(entre(tier, 0), B): lettres(a, cx+u, y0-25-dy, (BALANCE, LIVRE, PLUME)[k], OUTILS()[k])
LIN = gam('6e5a40 927a58 b09872 c6b08a d8c6a2')      # le lin écru
@functools.lru_cache(None)
def etal(tier=1, pays='plaines', etat='ouvert', postes=(1, 1, 1), part='tout'):
    """tier 1 : une place, du bois et de la toile. Tier 2 : deux places, un pied de pierre du camp, une flamme à chaque bout. Tier 3 : trois places, un pignon et son drapeau, du fer aux poteaux. Une tenture de lin ferme le fond.
    part : 'fond' (derrière les marchands), 'devant', ou 'tout'. Le marchand se tient à (TIERS[tier][1], -22)"""
    w, places = TIERS[tier]; a = vide(230, 220); cx, y0 = 115, 200; h1, h0 = y0-84, y0-126; T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; Y, X = grille(a); U = X-cx; ouvert = etat == 'ouvert'; C = BR.cinq(pays)[1]
    if part != 'devant':
        for s in (-1, 1): mets(a, rect(a, cx+s*(w-5)-2, h0, cx+s*(w-5)+2, y0-14), BOIS, np.where(U == s*(w-5)+2, 2, 1))
        if ouvert:      # la tenture : ses plis, l'ombre de la toile en haut
            m = rect(a, cx-w+8, h1-2, cx+w-8, y0-22); t = tenture(2*w-15, y0-h1-19, pays); a[autour(m) & ~m] = (0, 0, 0, 255); a[m, :3] = t[(Y-h1+2).clip(0, t.shape[0]-1), (U+w-8).clip(0, 2*w-16)][m]; a[m, 3] = 255; o = m & (Y < h1+16); a[o, :3] = (a[o, :3]*.84).astype(int)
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
def porte_coffre(a, x, bas):
    """un coffre de fer pris dans le mur de tiroirs : un cadre rivé, une porte à deux barres, sa serrure de cuivre"""
    Y, X = grille(a); m = rect(a, x-9, bas-22, x+9, bas); mets(a, m, FER, np.where((Y == bas-22) | (X == x+9), 4, np.where((Y == bas) | (X == x-9), 1, 2))); d = rect(a, x-7, bas-20, x+7, bas-2); mets(a, d, FER, np.where(Y < bas-18, 3, np.where(X > x+4, 3, 2)))
    for y in (bas-16, bas-7): b = rect(a, x-7, y, x+7, y+1); a[b, :3] = rgb(FER)[np.where(Y == y, 4, 1)][b]
    for u, v in ((-8, -21), (8, -21), (-8, -1), (8, -1)): a[bas+v, x+u, :3] = rgb(FER)[4]
    lettres(a, x, bas-9, ('.kkk.', 'kEDCk', 'kDkCk', 'kCkBk', '.kkk.'), T_('BCDE', gam('5a2a10 8a4a1c c07c34 eab45c ffe6a4'), 1))
def volet(a, cx, l, h0, h1):
    """le volet d'un comptoir fermé : des planches couchées, deux barres de fer, un cadenas"""
    Y, X = grille(a); y = h0; k = 0
    while y < h1: e = min(7, h1-y); planche(a, cx-l+1, y, cx+l-1, y+e-1, g=k, ton=(2, 1, 2, 3, 1)[k % 5]); y += e+1; k += 1
    o = rect(a, cx-l, h0, cx+l, h0+14); a[o, :3] = (a[o, :3]*.66).astype(int)
    for s in (-1, 1): x = cx+s*(l-12); m = rect(a, x-1, h0+8, x+1, h1-1); mets(a, m, FER, np.where(X > x, 4, np.where(X < x, 1, 3)))
    lettres(a, cx, h1-8, ('..kkk..', '.kDDDk.', '.kDkDk.', 'kkkkkkk', 'kEEDDCk', 'kEDkDCk', 'kEDkCCk', 'kDCCCBk', 'kkkkkkk'), T_('BCDE', gam('5a2a10 8a4a1c c07c34 eab45c ffe6a4'), 1))
@functools.lru_cache(None)
def comptoir(tier=1, pays='hors', etat='ouvert', postes=(1, 1, 1), part='tout', grand=False):
    """le comptoir de la guilde, en dur, comme un guichet de banque : un pied de brique, un toit de bardeaux, au fond un mur de petits tiroirs à boutons de cuivre. La guilde le bâtit, le camp qui le tient l'habille : son auvent rayé, sa couture devant chaque place, ce qu'il pend entre deux, sa tête d'animal au pignon, ses flammes. Niveau 1 : des poteaux de bois, une place. Niveau 2 : des piliers de brique, deux places, un coffre de fer pris dans le mur. Niveau 3 : trois places, deux coffres, un pignon. Fermé : un volet de bois barré de fer. Le marchand se tient à (DUR[tier][1], -29)"""
    w, places = DUR[tier]; a = vide(240, 230); cx, y0 = 120, 206; Y, X = grille(a); U = X-cx; B, C = BR.cinq('guilde'); camp = 'guilde' if pays == 'hors' else pays; T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; O = gam('5a2a10 8a4a1c c07c34 eab45c ffe6a4'); h = 80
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
        for u in {1: (), 2: (0,), 3: (-21, 21)}[tier]: porte_coffre(a, cx+u, y0-31)
        if part == 'fond': return fini(a, cx, y0)
    L = [pave(-w+6, w-6, -13, -1, 0, 7, C, 'maconne', h=7, l=17, g=(g := groupe()), dt=0), pave(-w+6, w-6, -13, -1.6, 7, 21, B, 'maconne', h=7, l=15, g=g, dt=1, graine=4), pave(-w+4, w-4, -9, 1, 21, 26, C, 'uni', g=groupe(), dt=1)]
    for s in (-1, 1):
        x = s*w; q = groupe(); L += [pave(x-8, x+8, -3, 2.6, 0, 9, C, 'uni', g=q, dt=1)]
        if tier > 1: L += [pave(x-6.5, x+6.5, -11, 1, 9, h-6, B, 'maconne', h=7, l=13, g=q, dt=1, graine=9+s), pave(x-8, x+8, -3, 2.6, h-6, h, C, 'uni', g=q, dt=1)]
    i, ox, oy = rends(L, 230, 190); colle(a, i, cx-ox, y0-oy)
    if tier == 1: [piece(a, CO.poteau(h-6, 10), cx+s*w, y0-8, True) for s in (-1, 1)]
    if etat == 'ferme': volet(a, cx, w-(8 if tier > 1 else 6), y0-h+6, y0-28)
    i, ox, oy = rends(F.toit(-w-6, w+6, 34, h, 'hors', y=0, stade=2, p=.62, e=5, dx=4), 230, 200); colle(a, i, cx-ox, y0-oy)
    yb = y0-h+2; W = w-(9 if tier > 1 else 7); 
    f = np.abs(U) <= W; d = Y-yb; b_ = np.floor((U+W)/7.).astype(int); lg = 10-np.where(np.abs((U+W) % 7-3) > 2, 2, 0); g = f & (d >= 0) & (d <= lg); a[autour(g) & ~g & (d >= 0)] = (0, 0, 0, 255); pr = b_ % 2 == 0; mets(a, g & pr, T, np.where(d < 3, 1, 2), False); mets(a, g & ~pr, LAINE, np.where(d < 3, 1, 2), False); mets(a, g & (d >= lg-1), A_, np.where(d == lg, 2, 3), False)      # le lambrequin, tout le long
    if grand: couture(a, cx, y0-2, pays, haut=8, l=38)      # une seule grande place (R, 29/12 : le guichet du trésor) : ni balance, ni gerbe
    elif etat == 'ouvert':
        [couture(a, cx+u, y0-2, pays, haut=8) for u in places]
        for u, k in zip(entre(tier, 0), {1: (0, 2), 2: (0,), 3: (0, 1)}[tier]): accroche(a, cx+u, y0-2, pays) if tier > 1 else 0; lettres(a, cx+u, y0-29, (BALANCE, LIVRE, PLUME)[k], OUTILS()[k])
    for s in ((1,) if tier == 1 else (-1, 1)): pendue(a, cx+s*(w-(5 if tier == 1 else 7)), yb+13, -s)
    def medaille(y, r_=14.5):
        z = np.hypot(U/r_, (Y-y)/r_) <= 1; mets(a, z, O, np.where(U*.5-(Y-y) > 3, 3, np.where(U*.5-(Y-y) > -6, 2, 1))); z2 = np.hypot(U/(r_-2.4), (Y-y)/(r_-2.4)) <= 1; mets(a, z2, T, np.where(U*.5-(Y-y) > 3, 2, 1)); sigle(a, cx, y-{'plaines': 7, 'port': 6, 'montagnes': 9}.get(camp, 11), camp)
    if tier == 2: medaille(y0-h-18)
    if tier == 3:      # le pignon : des briques entre deux chevrons, une corniche, l'abeille au milieu
        bas, g_ = y0-h+1, 40; ap = bas-round(g_*1.5); e = (Y-ap)/1.5; m = (np.abs(U) <= e) & (Y <= bas); o = (U < -e) & (U >= -e-7) & (Y <= bas-4) & (Y > ap+8) & (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0); a[o, :3] = (a[o, :3]*.66).astype(int)
        br = BR.brique(90, 70, 7, T=BR.MURS['guilde'][0]).astype(int); a[autour(m) & ~m] = (0, 0, 0, 255); a[m, :3] = br[(Y-ap).clip(0, 69), (U+45).clip(0, 89)][m]; a[m, 3] = 255; medaille(bas-20, 14.5)
        mets(a, rect(a, cx-g_-3, bas-3, cx+g_+3, bas+1), BOIS, np.where(Y == bas-3, 4, np.where(Y == bas+1, 1, 3)))
        for s in (-1, 1): q = s*U-(Y-ap)/1.5; f = (q > -5) & (q <= 1.2) & (Y >= ap+1) & (Y <= bas-4); mets(a, f, BOIS, np.where(q > -1, 4 if s > 0 else 3, np.where(q > -3.6, 3 if s > 0 else 2, 1)))
        lettres(a, cx, ap+1, ('...kk...', '..kEDk..', '..kDCk..', '...kk...', '..kEDk..', '.kEEDCk.', '.kEDDCk.', '..kDCk..', '.kEDDBk.', 'kkkkkkkk'), T_('BCDE', O, 1))
    if tier > 1:
        yf = np.nonzero((a[:, cx+w-4, 3] == 255))[0][0]; [flamme(a, cx+s*(w-3), yf+2, pays) if etat == 'ouvert' else lettres(a, cx+s*(w-4), yf+2, ('..kk..', '.kEDk.', '.kDCk.', '..kk..', '.kEDk.', 'kEDDCk', '.kDCk.', 'kEDDBk'), T_('BCDE', O, 1)) for s in (-1, 1)]      # tenu : les flammes du camp ; fermé : deux épis de cuivre
    sol(a, rect(a, cx-w-16, y0-8, cx+w, y0+3)); return fini(a, cx, y0)
# ─── ce qui habite une place : ce qui sert au marché ───
@functools.lru_cache(None)
def mat(pays='plaines'):
    """un mât de place : le poteau de l'île, une traverse, la bannière du royaume"""
    import fort as FO
    a = vide(80, 150); cx, y0 = 40, 136; Y, X = grille(a); planche(a, cx-14, y0-104, cx+14, y0-101, g=4, T=BOIS, ton=3); piece(a, CO.poteau(112, 8), cx, y0, True); e = FO.etendard(pays, 58); colle(a, e, cx-e.width//2, y0-101)
    mets(a, rect(a, cx-8, y0-5, cx+7, y0-1), M.PIERRE, np.where(Y == y0-5, 4, np.where(X > cx+3, 3, 2))); sol(a, rect(a, cx-17, y0-4, cx+5, y0+2)); return fini(a, cx, y0)
POT = ('..kkkkk..', '.kLMMMHk.', 'kLMMMHHSk', 'kLLMMMLSk', '.kcCcCck.', '.kATTBBk.', 'kATTTBBDk', 'kATTBBBDk', 'kATTBBDDk')
POT_T = dict(zip('LMHScCATBD', gam('c8b890 e8dcbc fbf4e0 a08e68 5a3c1c a87c40 8a4422 b4622e d08444 9a4e26')))
def caisse_(a, x, yb, w, h, d, ouverte=False, graine=1):
    """une caisse de marchand (x : son bord gauche, yb : son pied) : des planches veinées, des montants de chêne sombre cloués aux deux bouts, une écharpe en travers ; fermée, son couvercle déborde un peu et deux tasseaux le tiennent ; ouverte, on voit ses parois et ce qu'elle contient (des pots, ou ce que dessine `ouverte(a, x0, x1, y)`) (R, 28/12 : « les deux caisses de carton font slop »)"""
    P, B, F = rgb(PLANCHE), rgb(BOIS), rgb(FER); r = random.Random(graine); yt = yb-h
    def bloc_(x0, y0, x1, y1): a[y0-1:y1+1, x0-1:x1+1] = (0, 0, 0, 255)
    def lame(x0, y0, x1, y1, k):      # une planche : son arête claire, sa veine, son joint
        a[y0:y1, x0:x1, :3] = P[k]; a[y0, x0:x1, :3] = P[min(4, k+1)]; a[y1-1, x0:x1, :3] = P[0]
        for _ in range(max(1, (x1-x0)//11)):
            if y1-y0 > 3: u, l, v = r.randint(x0, x1-4), r.randint(4, 9), r.randint(y0+1, y1-2); a[v, u:min(x1, u+l), :3] = P[k-1]
    bloc_(x, yt-d, x+w, yb)
    if ouverte:
        a[yt-d:yt, x:x+w, :3] = P[3]; a[yt-d, x:x+w, :3] = P[4]; a[yt-d+1:yt, x:x+2, :3] = P[2]; a[yt-d+3:yt, x+3:x+w-3, :3] = 0; a[yt-d+4:yt, x+4:x+w-4, :3] = P[0]; a[yt-d+4:yt-d+8, x+4:x+w-4, :3] = P[1]; a[yt-d+7, x+4:x+w-4, :3] = P[0]; a[yt-d+4:yt, x+4:x+6, :3] = P[0]
        if callable(ouverte): ouverte(a, x+4, x+w-5, yt)
        else: [lettres(a, x+4+(w-8-(w-8)//9*9)//2+4+k*9, yt+1, POT, POT_T) for k in range((w-8)//9)]      # des pots de terre coiffés d'un linge noué ; le bord de devant leur passe devant
    n = max(2, round(h/6)); y = yt
    for k in range(n): y1 = yt+round(h*(k+1)/n); lame(x, y, x+w, y1, (3, 2, 2, 1)[k % 4]); y = y1
    a[yb-1, x:x+w, :3] = P[0]
    if ouverte: yt += 4      # le bord de devant : une planche posée à plat sur le haut de la face, d'un montant à l'autre (R, 28/12 : « elle se coupe sans bord »)
    if w > 30:      # l'écharpe, d'un coin à l'autre
        Y, X = grille(a); q = (X >= x+6) & (X < x+w-6) & (Y >= yt) & (Y < yb); c = yb-2-(X-x-6)*(h-4)/(w-13); e = Y-c; m = q & (np.abs(e) <= 3); a[m, :3] = 0; m = q & (np.abs(e) <= 2); a[m, :3] = B[np.where(e < -1, 3, np.where(e > 1, 1, 2))][m]
    for u in (x, x+w-5):      # les montants, leurs clous
        a[yt:yb, u-(u > x):u+5+(u == x), :3] = 0; a[yt:yb, u:u+5, :3] = B[2]; a[yt:yb, u, :3] = B[1]; a[yt:yb, u+3:u+5, :3] = B[3]
        for v in (yt+3, yb-4): a[v:v+2, u+1:u+3, :3] = F[1]; a[v, u+2, :3] = F[4]
    if not ouverte:
        x0, x1, y0 = x-1, x+w+1, yt-d; bloc_(x0, y0, x1, yt+3); n = max(2, d//5)
        for k in range(n): lame(x0, y0+d*k//n, x1, y0+d*(k+1)//n, 3)
        a[y0, x0:x1, :3] = P[4]
        for u in (x+5, x+w-9): a[y0:yt, u-1:u+5, :3] = 0; a[y0:yt, u:u+4, :3] = B[3]; a[y0:yt, u, :3] = B[2]; a[y0+2, u+2, :3] = F[4]; a[yt-3, u+2, :3] = F[4]
        a[yt:yt+3, x0:x1, :3] = P[2]; a[yt, x0:x1, :3] = P[4]; a[yt+2, x0:x1, :3] = P[1]; a[yt+4, x+6:x+w-6, :3] = (a[yt+4, x+6:x+w-6, :3]*.7).astype(int)
    else:      # le bord, puis la poignée de corde
        a[yt-5, x:x+w, :3] = 0; a[yt-4:yt-1, x:x+w, :3] = P[3]; a[yt-4, x:x+w, :3] = P[4]; a[yt-2, x:x+w, :3] = P[2]; a[yt-1, x:x+w, :3] = 0; a[yt, x+5:x+w-5, :3] = P[0]
        for u in (x+2, x+w-4): a[yt-3, u:u+2, :3] = F[1]; a[yt-3, u+1, :3] = F[4]
        c = x+w//2; Y, X = grille(a); q = (np.abs(X-c) <= 5) & (np.abs(Y-(yt+3+np.round(3*(1-((X-c)/5.)**2)))) <= 1); a[q, :3] = 0; q = (np.abs(X-c) <= 5) & (Y == yt+3+np.round(3*(1-((X-c)/5.)**2))); a[q, :3] = rgb(CORDE)[np.where((X[q]) % 3 == 0, 1, 3)]
@functools.lru_cache(None)
def tas(var=0):
    """ce qu'un marchand décharge à côté de son étal : une grande caisse fermée, une petite ouverte, un tonneau ; ou des sacs"""
    a = vide(110, 90); cx, y0 = 55, 72
    if var == 0:
        i, ox, oy = rends(M.tonneau(23, -9), 100, 80, bas=6); colle(a, i, cx-ox, y0-oy); caisse_(a, cx-35, y0-5, 40, 19, 15, graine=4); caisse_(a, cx-9, y0+3, 28, 15, 13, True, graine=2)
        sol(a, rect(a, cx-42, y0-9, cx-2, y0-2)); sol(a, rect(a, cx-14, y0-1, cx+16, y0+6)); sol(a, ell(a, cx+18, y0-10, 13, 4))
    else:
        im = Image.fromarray(a.astype(np.uint8)).copy(); [M.colle_(im, cx+u, y0+v, M.SAC) for u, v in ((-12, -12), (10, -12), (-1, -2))]; a = np.array(im).astype(int); [sol(a, ell(a, cx+u-4, y0+v, 11, 3)) for u, v in ((-12, -12), (10, -12), (-1, -2))]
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
        c = -k0*n//2+k*n+n//2
        if abs(c) > l//2-26: continue      # près du mât, la corde est nue
        yc = y0-h+round(creux*(1-(c/(l/2))**2)); d = Y-yc; m = (d >= 1) & (d <= 11) & (np.abs(U-c) <= 5-d*.45); mets(a, m, LAINE if k % 2 else T[(k//2) % 4], np.where(U-c > 1, 3, np.where(d < 3, 1, 2)))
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
        f = (lambda part: comptoir(t, 'hors', 'ouvert', q, part)) if e == 'dur' else (lambda part: etal(t, p, e, q, part)); D_ = DUR if e == 'dur' else TIERS; G = HORS9 if p == 'hors' else GENS9[p]; DH.dans(o, f('fond'), x, y)
        if e != 'ferme': [VI.pose_(o, x+u, y-(29 if e == 'dur' else 22), ('marchand', p, G[k]), 'S') for k, u in enumerate(D_[t][1]) if q[k]]
        DH.dans(o, f('devant'), x, y)
    o = o.resize((W*Z, H*Z), 0); d = ImageDraw.Draw(o); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    for *_, x, y, t in L:
        if t: w = d.textlength(t, font=f)/2; d.rectangle((x*Z-w-8, y*Z+16, x*Z+w+8, y*Z+54), fill=(18, 16, 20)); d.text((x*Z-w, y*Z+19), t, font=f, fill=(255, 236, 190))
    o.convert('RGB').save(out)
def planche_34(out, W=780, H=500):
    """les étals de trois quarts : les trois tiers, les quatre camps, l'étal sans marchand"""
    import sols as SO, vie as VI
    g = np.array(SO.matiere('herbe'))[..., :3].astype(np.uint8); Y, X = np.mgrid[:H, :W]; o = Image.fromarray(g[Y % 256, X % 256]).convert('RGBA')
    for x, y, t, p, s, e, n in ((70, 232, 1, 'plaines', 1, 'ouvert', 0), (236, 236, 2, 'plaines', 1, 'ouvert', 1), (430, 242, 3, 'plaines', 1, 'ouvert', 3), (738, 242, 3, 'port', -1, 'ferme', 0), (200, 480, 3, 'port', -1, 'ouvert', 0), (430, 480, 3, 'montagnes', -1, 'ouvert', 0), (580, 480, 3, 'hors', 1, 'ouvert', 0)):
        DH.dans(o, etal34(t, p, s, e, part='fond'), x, y); G = HORS9 if p == 'hors' else GENS9[p][n:]
        if e == 'ouvert': [VI.pose_(o, x+s*(u-6), y-(u+44)//2, ('marchand', p, G[k]), 'SE' if s > 0 else 'SO') for k, u in list(enumerate(L34[t][1]))[::-1]]
        DH.dans(o, etal34(t, p, s, e, part='devant'), x, y)
    o.convert('RGB').resize((W*2, H*2), 0).save(out)
if __name__ == '__main__':
    A_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art/kit/'); T3 = (1, 1, 1)
    planche_etals(A_+'etals.png', 440, 208, [(1, 'plaines', 'ouvert', T3, 60, 184, 'Tier 1'), (2, 'plaines', 'ouvert', T3, 184, 184, 'Tier 2'), (3, 'plaines', 'ouvert', T3, 346, 184, 'Tier 3')])
    planche_etals(A_+'etals-camps.png', 530, 380, [(3, 'port', 'ouvert', (1, 0, 1), 92, 180, 'une place libre'), (3, 'montagnes', 'ouvert', T3, 265, 180, ''), (3, 'hors', 'ouvert', (1, 1, 0), 438, 180, ''), (1, 'port', 'ferme', T3, 66, 354, 'sans marchand'), (2, 'montagnes', 'ferme', T3, 216, 354, 'sans marchand'), (3, 'hors', 'ferme', T3, 420, 354, 'sans marchand')], 3)
    planche_etals(A_+'etals-guilde.png', 460, 200, [(1, 'hors', 'dur', T3, 64, 176, 'Tier 1'), (2, 'hors', 'dur', T3, 190, 176, 'Tier 2'), (3, 'hors', 'dur', T3, 356, 176, 'Tier 3')])
    planche_34(A_+'etals-trois-quarts.png')
