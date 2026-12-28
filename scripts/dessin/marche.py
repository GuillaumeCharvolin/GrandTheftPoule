"""Le marché (essai, à juger par l'utilisateur). Un étal a trois postes (deux montants fins partagent le comptoir : on les compte même quand il est vide) ; il est aux couleurs d'un camp. Le marché entier monte de niveau : un, deux, puis trois étals par camp.
Le premier marchand arrivé déroule la toile, le dernier parti l'enroule.
python3 marche.py out.png [1 | 2 | 3 | guilde] -> la place des plaines à ce niveau, ou la place de la guilde"""
import sys; sys.dont_write_bytecode = True
import functools, math, random
import numpy as np
from PIL import Image
import copies as CO, meubles as M, dehors as DH, briques as BR, facades as F
from dehors import vide, rgb, autour, mets, grille, rect, ell, colle, piece, sol, lettres, fini, planche, trace, parure, sigle, rends, groupe, T_, BOIS, FER, CORDE, LAINE, PLANCHE, PAYS, BALANCE
from meubles import gam, pave, tour
LIVRE = ('.kkkkk.kkkkk.', 'kDDDDDkDDDDDk', 'kDBBBDkDBBBDk', 'kDDDDDkDDDDDk', 'kDBBDDkDBBBDk', 'kCDDDDkDDDDCk', '.kkkkkkkkkkk.')
PLUME = ('.......kk', '.....kkWk', '....kWWk.', '...kWDk..', '.kkkWk...', 'kEEEEEk..', 'kABBBAk..', 'kAABAAk..', '.kkkkk...')
OUTILS = lambda: (T_('CDE', FER, 3), T_('BCD', gam('a08a60 d8c89c f6ecd0')), dict(A=(28, 32, 52), B=(52, 60, 92), E=(120, 132, 168), W=(244, 238, 220), D=(196, 184, 158)))
@functools.lru_cache(None)
def stand(pays='plaines', etat='ouvert', w=60, postes=(1, 1, 1)):
    """l'étal d'un marchand : la toile rayée sur ses poteaux, au milieu un grand pan uni où est brodée la tête du royaume ; dessous, son comptoir"""
    a = vide(190, 150); cx, y0 = 95, 136; h0, h1 = 16, 58; T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; Y, X = grille(a); U = X-cx; ouvert = etat == 'ouvert'
    for s in (-1, 1): mets(a, rect(a, cx+s*(w-5)-2, h0, cx+s*(w-5)+2, y0-14), BOIS, np.where(U == s*(w-5)+2, 2, 1))      # les poteaux du fond, à l'ombre
    r = random.Random(3); x = cx-w+4; k = 0; fin = cx+w-4
    while x < fin: l = min((8, 10, 9, 11)[k % 4], fin-x); planche(a, x, y0-19, x+l-1, y0-1, g=k, ton=(2, 1, 2, 3, 1, 2, 2)[k % 7], debout=True); x += l+1; k += 1
    m = rect(a, cx-w+4, y0-19, cx+w-4, y0-16) & (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0); a[m, :3] = (a[m, :3]*.62).astype(int)
    planche(a, cx-w+1, y0-22, cx+w-1, y0-20, g=5, ton=1); [planche(a, cx-w+1, y0-29+j*4, cx+w-1, y0-27+j*4, g=j, ton=(3, 2)[j], trait=j == 0) for j in range(2)]; a[y0-26, cx-w+1:cx+w, :3] = rgb(PLANCHE)[1]
    for u in (-w+6, 0, w-6): a[y0-21, cx+u, :3] = rgb(FER)[4]
    if ouvert:
        [lettres(a, cx+u, y0-25, L, t) for u, L, t, q in zip((-w+15, 2, w-13), (BALANCE, LIVRE, PLUME), OUTILS(), postes) if q]      # ce que chaque marchand pose devant lui
        if pays in ('plaines', 'port'): [parure(a, cx+s*29, y0, pays) for s in (-1, 1)]
        else: [parure(a, cx+c, y0, pays) for c in ((-30, 30) if pays == 'montagnes' else (0,))]
    elif etat == 'ferme':      # une housse sur le comptoir, liée
        b_ = y0-12+np.round(1.5*np.sin(U*.22)+.8*np.sin(U*.6)).astype(int); m = (np.abs(U) <= w-6) & (Y >= y0-31) & (Y <= b_); mets(a, m, T, np.where(Y < y0-27, 3, np.where((U*3+Y) % 23 < 4, 1, 2))); a[m & (Y >= b_-1), :3] = rgb(A_)[2]
        for u in (-34, 0, 34): c = rect(a, cx+u-1, y0-32, cx+u+1, y0-13); mets(a, c, CORDE, np.where(Y % 3 == 0, 1, 3))
    for s in (-1, 1): mets(a, rect(a, cx+s*17-1, h1-2, cx+s*17+1, y0-30), BOIS, np.where(U == s*17+1, 3, np.where(U == s*17-1, 1, 2)))      # les deux montants : trois postes
    for s in (-1, 1): piece(a, CO.poteau(y0-h1+3, 8), cx+s*w, y0, True)
    if not ouvert:      # l'armature : les deux chevrons, la perche de devant
        for s in (-1, 1): trace(a, [((cx+s*(w-5), h0, 2), (cx+s*w, h1-3, 2))], CO.POTEAU, cx, h0)
        planche(a, cx-w-4, h1-6, cx+w+4, h1-2, g=2, T=BOIS, ton=3)
        for s in (-1, 1): DH.ligature(a, cx+s*w, h1-4, 4, 3)
    if ouvert:
        q, qx, qy = CO.lanterne(); colle(a, q, cx+w-14-qx, y0-50-qy)
        demi = lambda y: w-1+(y-h0)*5/(h1-h0); f = U/demi(Y); p = np.abs(f)*(w+4); c = 14.5; l = (w+4-c)/6; b = np.where(p <= c, 0, 1+np.floor((p-c)/l)).clip(0, 6).astype(int); u = np.where(b == 0, (f*(w+4)+c)/(2*c), np.where(U > 0, (p-c)/l-(b-1), b-(p-c)/l)); i_ = b*np.sign(U).astype(int)
        creux = np.where(b == 0, 1, np.round(2*np.cos(p*.2))).astype(int); bas = h1+creux; m = (np.abs(f) <= 1) & (Y >= h0) & (Y <= bas); v = (Y-h0)/(h1-h0); onde = .62+.09*np.sin(i_*2.3+1)+.1*(np.abs(u-.5)*2)**2; k = np.where(v < .08, 4, np.where(v < onde, 3, 2)); e = np.where(b == 0, .1, .2)
        k = np.where((u < e) & (v > .08), k-1, k); k = np.where((u > 1-e*1.2) & (v > .14) & (v < onde-.1), 4, k); T1 = b % 2 == 0
        a[autour(m) & ~m] = (0, 0, 0, 255); mets(a, m & T1, T, k, False); mets(a, m & ~T1, LAINE, k, False); g = m & (b == 0) & ((p >= c-2.4) & (p < c-1.2)); a[g, :3] = rgb(A_)[3 if len(A_) > 3 else -1]; sigle(a, cx, h0+(9 if pays == 'hors' else 14), 'guilde' if pays == 'hors' else pays)
        # le feston, et sous l'emblème un pan plus long, en pointe
        d = Y-bas; tour_ = np.abs(u-.5)*np.where(b == 0, 2*c, l); long = np.where(b == 0, 15-np.floor(np.abs(U)*.55).astype(int), 9-np.where(tour_ > l/2-1.5, 3, np.where(tour_ > l/2-2.7, 1, 0))); g = (np.abs(U) <= w+4) & (d > 0) & (d <= long); a[autour(g) & ~g & (d > 0)] = (0, 0, 0, 255); mets(a, g & T1, T, np.where(d == 1, 1, 2), False); mets(a, g & ~T1, LAINE, np.where(d == 1, 0, 1), False); mets(a, g & (d >= long-1), A_, np.where(d == long, 2, 3), False)
        s_ = g & (np.roll(i_, 1, 1) != i_) & (np.abs(U) > 2); a[s_, :3] = 0
        v_ = (a[..., 3] == 0) & (Y >= h1+8) & (Y < y0-24) & (np.abs(U) <= w-3); a[v_] = (0, 0, 0, 84)
    planche(a, cx-w, h0-4, cx+w, h0-1, g=9, T=BOIS, ton=3)
    if etat == 'ferme':      # la toile roulée sur sa perche, trois liens
        m = (np.abs(U) <= w-4) & (Y >= h0-7) & (Y <= h0+5); b = np.floor((np.abs(U)+4)/8.5).astype(int) % 2 == 0; k = np.where(Y < h0-5, 3, np.where(Y < h0-2, 4, np.where(Y < h0+2, 3, np.where(Y < h0+4, 2, 1)))); mets(a, m, T, k); a[m & ~b, :3] = rgb(LAINE)[k][m & ~b]
        for u in (-36, 0, 36): mets(a, rect(a, cx+u-1, h0-8, cx+u+1, h0+6), CORDE, np.where(Y % 3 == 0, 1, 3)); a[h0+7:h0+13, cx+u+1] = (*CORDE[2][:3], 255)
    for s in (-1, 1): mets(a, rect(a, cx+s*(w+2)-1, h0-5, cx+s*(w+2)+1, h0), BOIS, 2)
    sol(a, rect(a, cx-w-9, y0-6, cx+w-4, y0+3)); return fini(a, cx, y0)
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
@functools.lru_cache(None)
def comptoir(part='tout', w=62):
    """l'étal de la guilde, en dur : des piliers et un comptoir de brique, un toit, au fond un mur de petits tiroirs à boutons de cuivre ; l'abeille sur le lambrequin. part : 'fond' (derrière le marchand), 'devant', ou 'tout'"""
    a = vide(200, 170); cx, y0 = 100, 150; Y, X = grille(a); U = X-cx; B, C = BR.cinq('guilde'); T, A_ = PAYS['hors']['tissu'], PAYS['hors']['accent']; O = gam('5a2a10 8a4a1c c07c34 eab45c ffe6a4'); h = 76
    if part != 'devant':
        z0 = y0-30-10; m = rect(a, cx-w+4, y0-30-56, cx+w-4, y0-24); mets(a, m, M.FONCE, 1); r = random.Random(5); y = y0-30-53
        for j in range(6):      # les tiroirs : jamais tout à fait les mêmes, un bouton ou deux
            x = cx-w+7; k = 0
            while x < cx+w-7:
                l = min(r.choice((9, 11, 13, 17)), cx+w-7-x)
                if l < 6: break
                d = rect(a, x, y, x+l-1, y+7); t = r.choice((1, 2, 2, 3)); mets(a, d, PLANCHE, np.where(Y == y, min(4, t+1), np.where(Y == y+7, max(0, t-1), t)), False)
                for u in ((x+l//2,) if l < 15 else (x+4, x+l-5)): a[y+3:y+5, u:u+2, :3] = rgb(O)[3]; a[y+3, u+1, :3] = rgb(O)[4]; a[y+5, u:u+2, :3] = rgb(PLANCHE)[0]
                x += l+1
            y += 9
        a[m & (Y < y0-30-42), :3] = (a[m & (Y < y0-30-42), :3]*.62).astype(int); a[m & (np.abs(U) > w-12), :3] = (a[m & (np.abs(U) > w-12), :3]*.8).astype(int)      # l'ombre du toit
    if part != 'fond':
        L = [pave(-w+6, w-6, -13, -1, 0, 7, C, 'maconne', h=7, l=17, g=(g := groupe()), dt=0), pave(-w+6, w-6, -13, -1.6, 7, 21, B, 'maconne', h=7, l=15, g=g, dt=1, graine=4), pave(-w+4, w-4, -9, 1, 21, 26, C, 'uni', g=groupe(), dt=1)]
        for s in (-1, 1): x = s*w; q = groupe(); L += [pave(x-8, x+8, -3, 2.6, 0, 9, C, 'uni', g=q, dt=1), pave(x-6.5, x+6.5, -11, 1, 9, h-6, B, 'maconne', h=7, l=13, g=q, dt=1, graine=9+s), pave(x-8, x+8, -3, 2.6, h-6, h, C, 'uni', g=q, dt=1)]
        i, ox, oy = rends(L, 190, 160); colle(a, i, cx-ox, y0-oy)
        i, ox, oy = rends(F.toit(-w-6, w+6, 34, h, 'hors', y=0, stade=2, p=.62, e=5, dx=4), 190, 170); colle(a, i, cx-ox, y0-oy)
        yb = y0-h-1+3; long = np.where(np.abs(U) <= 17, 40-np.floor(np.abs(U)*.5).astype(int), 0)
        for c_, l_ in ((-41, 17), (41, 17)):      # deux lambrequins courts, à languettes
            f = np.abs(U-c_) <= l_; d = Y-yb; b_ = np.floor((U-c_+l_)/7.).astype(int); lg = 11-np.where(np.abs((U-c_+l_) % 7-3) > 2, 2, 0); g = f & (d >= 0) & (d <= lg); a[autour(g) & ~g & (d >= 0)] = (0, 0, 0, 255); pr = b_ % 2 == 0; mets(a, g & pr, T, np.where(d < 3, 1, 2), False); mets(a, g & ~pr, LAINE, np.where(d < 3, 1, 2), False); mets(a, g & (d >= lg-1), A_, np.where(d == lg, 2, 3), False)
        [mets(a, rect(a, cx+s*17-1, y0-h+2, cx+s*17+1, y0-27), M.FONCE, np.where(U == s*17+1, 4, np.where(U == s*17-1, 2, 3))) for s in (-1, 1)]
        [lettres(a, cx+u, y0-25, L, t) for u, L, t in zip((-w+18, 2, w-16), (BALANCE, LIVRE, PLUME), (T_('CDE', O, 2),)+OUTILS()[1:])]
        parure(a, cx, y0-2, 'hors')
        for s in (-1, 1): q, qx, qy = CO.lanterne(); colle(a, q, cx+s*(w)-qx, y0-32-qy)
        i = Image.new('RGBA', (60, 60)); ox, oy = 30, 30
        ec = ((U/14.5)**2+((Y-(y0-h-20))/14.5)**2) <= 1; mets(a, ec, O, np.where(U*.5-(Y-(y0-h-20)) > 3, 2, 1)); ec2 = ((U/12.3)**2+((Y-(y0-h-20))/12.3)**2) <= 1; mets(a, ec2, T, np.where(U*.5-(Y-(y0-h-20)) > 2, 2, 1)); sigle(a, cx, y0-h-20-11, 'guilde')
        sol(a, rect(a, cx-w-16, y0-8, cx+w, y0+3))
    return fini(a, cx, y0)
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
    i, ox, oy = CH.charrette(2); q = np.array(i).astype(int); q[q[..., 3] < 255] = 0; sol(q, ell(q, ox-4, oy-1, 33, 6)); sol(q, rect(q, ox+28, oy-3, ox+44, oy)); i = Image.fromarray(q.astype(np.uint8)); o = Image.new('RGBA', (i.width, i.height+20)); c = Image.new('RGBA', o.size); [M.colle_(c, ox+u, oy+20+v, M.SAC) for u, v in ((-14, -30), (13, -30), (-2, -22))]
    o.alpha_composite(i, (0, 20)); q = np.array(c); q[oy+20-28:] = 0; o.alpha_composite(Image.fromarray(q)); return o, ox, oy+20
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
GENS9 = dict(plaines=('perrine_troquet', 'josse_sillon', 'guillemette_sillon', 'arnoul_glaneur', 'ermessinde_motte', 'thomas_javelle', 'alix_javelle', 'raoul_gerbier', 'berthe_gerbier'), port=('alan_comptoir', 'corentin_plume', 'erell_sansport', 'judikael_rouille', 'morwenna_rouille', 'kristen_pioche', 'annick_filon', 'pol_grisou', 'youenn_galerie'),
             montagnes=('mahiet_bourse', 'eudes_grattepapier', 'mathurin_lepierre', 'gilles_lepierre', 'evrard_rabot', 'hersent_martelot', 'oriane_truelle', 'jacquot_sanslier', 'foulque_machefer'))
PLACE = [('plaines', 0, 368, 55, 1), ('port', 1, -62, 240, 1), ('montagnes', -1, 543, 436, 1), ('hors', 0, 262, 395, 1), ('port', -1, 543, 276, 2), ('montagnes', 1, -22, 543, 2), ('plaines', -1, 543, 596, 2), ('hors', 0, 262, 565, 2), ('port', 0, 222, 55, 3), ('montagnes', 0, 514, 55, 3), ('plaines', 1, -175, 100, 3), ('hors', 0, 262, 225, 3)]
LA = {1: ('110', '010', '', '101'), 2: ('101', '', '011', '110', '010', '100', '001', ''), 3: ('111', '010', '110', '011', '', '101', '010', '110', '001', '100', '', '010')}      # qui est là : les trois postes de chaque étal ; '' : personne, la toile est roulée
def niveau(out, n=3):
    """la place des plaines, le marché au niveau 1, 2 ou 3 : un étal de plus par camp à chaque niveau (quatre, huit, douze), aucun ne bouge quand la place grandit. Au 2, deux mâts à l'entrée du sud ; au 3, les fanions"""
    P = lambda f, *k: (lambda: f(*k)); ox, oy = 230, 112; G = dict(GENS9, hors=('ysengrin_bonmarche', 'pacome_batier', 'ermeline_colporte', 'bertrade_houx', 'ursule_carpe', 'leon_perche', 'rosalie_ablette')); vus = dict.fromkeys(G, 0); poses, gens = [], []
    for (pays, sens, x, y, nv), la in zip([e for e in PLACE if e[4] <= n], LA[n]):
        etat, t = ('ouvert' if la else 'ferme'), tuple(int(c) for c in la or '000')
        if sens: poses += [(lambda I, pays=pays, sens=sens, x=x+ox+140, y=y+oy+140: DH.dans(I, stand34(pays, sens, 'fond'), x, y), x+ox, y+oy-70), (P(stand34, pays, sens, 'devant', etat, t), x+ox, y+oy)]
        else: poses.append((P(stand, pays, etat, 60, t), x+ox, y+oy))
        for k in range(3):
            if t[k]: i = G[pays][vus[pays]]; vus[pays] += 1; u = (19, 52, 84)[k]; gens.append((i, x+ox+(sens*u if sens else (-33, 1, 34)[k]), y+oy-((u+42)//2 if sens else 22), 'SE' if sens > 0 else 'SO' if sens else 'S', pays))
    poses += [(P(charrette), ox+462, oy+664), (P(tas, 1), ox+172, oy+438)]+[(P(tas, 0), ox+372, oy+561)]*(n > 1)+[(P(mat, 'plaines'), ox+x, oy+732) for x in (212, 406)]*(n > 1)+[(P(fanions), ox+309, oy+733)]*(n > 2)
    C = [('gervais_labeche', 130, 306, 'E', 1), ('odilon_fourre', 352, 96, 'N', 1), ('agnes_rudebrise', 236, 434, 'N', 1), ('margot_labeche', 312, 712, 'N', 1), ('josse_sillon', 408, 418, 'NE', 1), ('fulk_ronce', 440, 262, 'E', 2), ('barnabe_plumet', 74, 566, 'NO', 2), ('colin_labeche', 246, 606, 'N', 2), ('mordrec_sombrelame', 398, 98, 'N', 3), ('wala_crevasse', 252, 264, 'N', 3), ('hodierne_vadrouille', 62, 176, 'SO', 3), ('tiphaine_javelle', 128, 470, 'S', 3), ('jehanne_labeche', 392, 520, 'E', 3)]
    gens += [(i, x+ox, y+oy, v) for i, x, y, v, nv in C if nv <= n]
    scene((90.5625, 57.9, 96.0625, 63.42), [('puits', 92.94, 62.7), ('reverbere', 92.72, 61.12), ('reverbere', 95.4, 62.78)], gens, poses, out)
def guilde(out):
    """la place de la guilde : ses étals à elle, en dur"""
    P = lambda f, *k: (lambda: f(*k)); q, g = [], []; G = iter(('ysengrin_bonmarche', 'pacome_batier', 'ermeline_colporte', 'ursule_carpe', 'leon_perche'))
    for x, la in ((220, '111'), (470, '011')):
        q += [(lambda I, x=x: DH.dans(I, comptoir('fond'), x+140, 420), x, 240), (P(comptoir, 'devant'), x, 280)]; g += [(next(G), x+u, 246, 'S', 'hors') for u, c in zip((-34, 1, 35), la) if c == '1']
    scene((51, 55.6, 55.8, 58.8), [], g+[('alan_comptoir', 250, 330, 'N'), ('rosalie_ablette', 420, 390, 'NE')], q+[(P(tas, 0), 348, 272), (P(charrette), 590, 300), (P(mat, 'guilde'), 104, 330)], out)
if __name__ == '__main__': o, n = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '3'; guilde(o) if n == 'guilde' else niveau(o, int(n))
