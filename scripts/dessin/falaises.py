"""Le relief : une paroi est UNE face continue, pas une rangée de rochers posés ; elle se calcule d'un seul tenant autour de tout l'étage, puis on y taille la pierre (R, 27/12 : « manque de texture », « cassure dans la continuité »).
Un escalier et une pente sont des pièces à angle fixe (vers nous, de côté, ou vers le fond) : c'est le chemin qui vient dessus droit (voir `plan.aimante`)."""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import RENDUS
import numpy as np
from PIL import Image
import plan as PL, pave as PV, sols as SO, rochers as R_
from arbres import gam, N
from facades import TAILLE
from masse import cale, lisse, dallage
U = 160; TERRE_ = gam('241610 402818 5e3e26 7e5838 a07a50'); SABLE_ = gam('6a5230 94763e b89a5c d6bc80 eedaa6'); MOUSSE = gam('14280e 28481a 44702a 6c9836 9cc04c'); TONS = {'roche': R_.ROC, 'terre': TERRE_, 'sable': SABLE_, 'taille': TAILLE}
MAT = {'roche': (31, .84, .24), 'terre': (25, .56, .3), 'sable': (40, .3, .55)}      # la taille des blocs, leur aplatissement, le fruit de la paroi
arr = lambda P: np.array(P, np.uint8)[:, :3]
class Vue:
    def __init__(s, gx, gy, w, h): s.gx, s.gy, s.w, s.h = gx, gy, w, h
def colonne(H):
    """pour chaque point : à combien au-dessous du bord on est, droit au-dessus"""
    Y = np.arange(H.shape[0])[:, None]; return Y-np.maximum.accumulate(np.where(H, Y, -9999), 0)
def cadre(s, p, h):
    xs, ys = zip(*p); a, b, c, d = (min(ys))*U-s.gy-50, max(ys)*U-s.gy+abs(h)*U*1.4+60, min(xs)*U-s.gx-90, max(xs)*U-s.gx+90; return int(max(0, a)), int(min(s.h, b)), int(max(0, c)), int(min(s.w, d))
def parois(s):
    C = s.C; s.face, s.maconne, s.pieds = (np.zeros((s.h, s.w), bool) for _ in range(3)); s.pieds = []; s.ombres(); s.chutes_ = np.zeros((s.h, s.w), bool); trou = np.zeros((s.h, s.w), bool)
    for q in s.pas_ici(): x0, y0, x1, y1, k = q['rect']; trou[max(0, int(y0)):max(0, int(y1)), max(0, int(x0)):max(0, int(x1))] = True
    import rives as RI; RI.herbe_du_haut(s, np.s_[0:s.h, 0:s.w], (C.niv >= 1) & C.terre)      # d'un coup pour toute la vue : deux plateaux voisins à la même hauteur ont la même herbe
    for nom, n, h, mat, mer, p in PL.ETAGES:
        y0, y1, x0, x1 = cadre(s, p, h)
        if y1-y0 < 4 or x1-x0 < 4: continue
        f = np.s_[y0:y1, x0:x1]; Q = C.net(p, lis=mat != 'taille')[f] & C.terre[f] & (~C.riv[f] | (nom not in PL.SUR_RIVE)); niv = C.niv[f]
        if not Q.any() and h > 0: continue
        if h > 0: haut, bas = Q & (niv >= n), ~Q & (niv < n) & ((niv > -5) | (mer > 0))      # un creux au milieu a sa propre paroi
        else: haut, bas = ~Q & (niv > n), Q & (niv == n)
        if mat == 'taille': bas |= ~C.terre[f] & ~Q      # un mur au bord de la mer a aussi son couronnement
        if not (haut.any() and bas.any()): continue
        v = Vue(s.gx+x0, s.gy+y0, x1-x0, y1-y0); X = C.X[y0, x0:x1]
        if mat in ('roche', 'terre'):      # la falaise acceptée (`rives.py`)
            import rives as RI; L = round(abs(h)*U/8)*8; e_ = (C.lac | C.riv | C.filet & ~C.mare)[f]; H_ = haut & ~e_; d_ = colonne(haut & e_); ch = (d_ > 0) & (d_ <= L) & ~haut & e_; ch &= cale(ch, 0, 9) | cale(ch, 0, -9); s.chutes_[f] |= ch      # l'eau qui passe le bord : une cascade, aussi haute que la falaise
            F = RI.bord(s, f, v, H_ | C.mont[f] & haut, bas | (e_ & ~haut), L, trou[f] | ch | C.quai[f] | C.mont[f] & ~haut | s.tab[f], fond=PL.fondu(nom, X) if nom in PL.FONDU else None); s.face[f] |= F; continue
        hx = abs(h)*U*PL.fondu(nom, X)*(1+(0 if mat == 'taille' else .2)*(PL.bruit(X[None, :], X[None, :]*0+n, .9, 62)[0]-.5)); hx = np.broadcast_to(hx, (x1-x0,)).copy()
        for q in s.pas_ici():
            a, _, b, _, k = q['rect']; i = np.arange(x0, x1); w = np.clip(1-np.maximum(np.maximum(a-i, i-b), 0)/90, 0, 1); hx = hx*(1-w)+w*q['h']*U*(nom in q['sur'])+w*hx*(nom not in q['sur'])
        if hx.max() < 7: continue
        eau = (C.riv | C.filet)[f]; lean = 0 if mat == 'taille' else MAT[mat][2]; D = np.zeros(haut.shape, np.int32); cur = haut.copy(); k0 = 0
        for d in range(1, int(hx.max())+2):
            cur = cale(cur, 1, 0)
            if int(lean*d) > k0: k0 += 1; cur = cur | cale(cur, 0, 1) | cale(cur, 0, -1)
            D[cur & (D == 0) & ~haut & (d <= hx)] = d
        col = colonne(haut); front = col <= D*1.02+2; W = eau & (cale(eau, 0, 0)); im_eau = np.zeros_like(haut); yy, xx = np.nonzero((D > 0) & front & bas); im_eau[yy, xx] = (eau & haut)[np.maximum(0, yy-col[yy, xx]-2), xx]; im_eau = lisse(im_eau, 1)
        F = (D > 0) & bas & ~trou[f] & ~C.quai[f] & ~(C.lac[f] | C.riv[f]) & ~C.mont[f] & ~im_eau; F &= ~((C.route[2]|C.route[3])[f] & PL.elargi(trou[f], 3)); s.chutes_[f] |= im_eau & bas
        F = lisse(F, 2) & ~haut
        if not F.any(): continue
        est = np.zeros_like(F)
        for k in (4, 9, 16): est |= cale(haut, 0, k)
        cote = np.where(front, 0, np.where(est & ~cale(haut, 0, -9), 1, -1)); s.face[f] |= F
        (taille_ if mat == 'taille' else roche_)(s, v, f, F, D, haut & ~trou[f], bas, hx, cote, mat, nom, col)
        base = F & ~cale(F, -1, 0) & front; ys, xs = np.nonzero(base); s.pieds += [(x+x0, y+y0, mat, (D[y, x])) for y, x in zip(ys[::1], xs[::1]) if (x+v.gx) % 23 == 0]
    import rives as RI; RI.berges(s, trou); RI.quai(s); cascades(s)
def met(s, f, m, P, t): s.im[f][m, :3] = arr(P)[np.clip(t, 0, len(P)-1).astype(int)][m]
def roche_(s, v, f, F, D, haut, bas, hx, cote, mat, nom, col):
    """la face : de grandes masses fendues, dans chacune des blocs, sur chaque bloc un plan au jour, un plan à l'ombre ; des éclats, des lits, la mousse qui descend du bord"""
    P = TONS[mat]; pas, ecr, _ = MAT[mat]; h, w = F.shape; Y, X = np.mgrid[:h, :w]; g0 = {'roche': 11, 'terre': 23, 'sable': 37}[mat]
    # le rebord, vu d'en haut (là où la paroi descend de l'autre côté) : un ourlet de pierres, d'un seul tenant
    R = etendue(F); R = np.where((R > 0) & (R < 40) & (etendue(((R > 0) & (R < 40)).T).T < 36), 40, R); mince = np.clip((40-R)/18, 0, 1); mince = np.where(R > 0, mince, 1.); hors_ = bas | (~haut & (s.C.niv[f] < -5)); vide = hors_; E = PV.ecart(~vide, 16); n_ = PL.bruit((X+v.gx)/U, (Y+v.gy)/U, .16, 71); larg = {'roche': 7+n_*9, 'terre': 6+n_*5, 'sable': 6+n_*4}[mat]; pr = np.ones(F.shape)      # une paroi vue presque par la tranche : l'ourlet la prolonge, il ne se casse jamais
    for k in range(1, 18): pr = np.minimum(pr, np.minimum(cale(mince, 0, k, 1.), cale(mince, 0, -k, 1.)))
    c_ = np.cumsum(np.pad(pr, ((41, 40), (0, 0)), mode='edge'), 0); pr = (c_[81:]-c_[:-81])/81 if pr.shape[0] > 1 else pr
    larg = larg*np.clip(pr*1.5-.25, 0, 1); fin_ = np.zeros(F.shape, bool)
    for k in range(1, 41): fin_ |= cale((R > 0) & (R < 40), -k, 0)      # juste au-dessus d'une paroi vue par la tranche, l'ourlet reste ; au-dessus d'une paroi de face, jamais
    devant = (colonne_bas(haut) < 40) & ~fin_; O = haut & (E < larg) & (larg > 4) & ~devant; O = lisse(O, 3) & haut; O &= autour(O, 11) > 90; O |= ~haut & ~F & bas & PL.elargi(O, 3) & PL.elargi(F & (R > 0), 3); O = lisse(O, 1); t_ = np.zeros(F.shape, bool)
    for k in range(-9, 10): t_ |= cale(O, 0, k)      # la lèvre d'herbe ne commence que là où l'ourlet finit
    s.tranche = t_*1.
    t, e, e2, vy2, strie, G = PV.taille_roche(h, w, v.gx, v.gy, F, pas, ecr, g0, {'roche': 1, 'terre': .72, 'sable': .5}[mat]); t = t+{'roche': 1.55, 'terre': 1.7, 'sable': 2.2}[mat]+np.where(cote == 1, .55, np.where(cote == -1, -.35, 0))+np.where(D < 13, .45, 0)-np.where(D/np.maximum(hx[None, :], 1) > .8, .55, 0); t = np.round(t); t = np.where(strie, t-1, t); t = np.clip(t, 1, 4 if mat != 'sable' else 3)
    t = np.where(e < (.8 if mat != 'sable' else .45), 0 if mat != 'sable' else 1, t); t = np.where(e2 < (1.4 if mat == 'roche' else .8), 0, np.where((e2 < 3.2) & (vy2 < 0) & (mat == 'roche'), np.minimum(t+1, 4), t)); met(s, f, F, P, t)
    if mat == 'terre':      # des cailloux pris dans la terre
        for q in G:
            x, y = int(q[0]), int(q[1])
            if PV.tire(q[2], 9) < .2 and 6 < x < w-7 and 6 < y < h-6 and F[y-5:y+5, x-6:x+7].all(): galet(s.im[f], x, y, q[2])
    vide = vide & ~F
    if O.any():
        t, e, _, _, _, _ = PV.taille_roche(h, w, v.gx, v.gy, O, 17, .8, g0+5, .8); met(s, f, O, P, np.where(e < .8, 0 if mat != 'sable' else 1, np.clip(np.round(t+2.5), 1, 4)))
        s.im[f][O & (cale(vide, 1, 0) | cale(vide, 0, 1) | cale(vide, 0, -1) | cale(vide, -1, 0)), :3] = 0; int_ = haut & ~O & (cale(O, 1, 0) | cale(O, 0, 1) | cale(O, 0, -1)); s.im[f][int_, :3] = (s.im[f][int_, :3]*.5).astype(np.uint8); s.face[f] |= O
    contour(s, f, F, haut); levre(s, v, f, F, D, haut, mat)
def autour(M, r):
    """combien de points de M dans le carré de demi-côté r : une miette en a peu, une bande continue en a toujours assez"""
    c = np.cumsum(np.cumsum(np.pad(M, ((r+1, r), (r+1, r))).astype(np.int32), 0), 1); k = 2*r+1; return c[k:, k:]-c[:-k, k:]-c[k:, :-k]+c[:-k, :-k]
def etendue(F):
    """sur chaque rangée, la largeur du morceau de paroi où l'on est"""
    h, w = F.shape; X = np.broadcast_to(np.arange(w)[None, :], F.shape); g = np.maximum.accumulate(np.where(F, -1, X), 1); d = np.minimum.accumulate(np.where(F, w, X)[:, ::-1], 1)[:, ::-1]; return np.where(F, d-g-1, 0)
def colonne_bas(H):
    """à combien au-dessus du bord du bas on est (dans le sol du haut)"""
    return -colonne(~H[::-1])[::-1]*-1
def galet(I, x, y, g):
    a, b = 3+int(PV.tire(g, 11)*3), 2+int(PV.tire(g, 12)*3)
    for j in range(-b, b+1):
        for i in range(-a, a+1):
            r = (i/(a+.3))**2+(j/(b+.3))**2
            if r <= 1: r2 = ((abs(i)+1)/(a+.3))**2+(j/(b+.3))**2 > 1 or (i/(a+.3))**2+((abs(j)+1)/(b+.3))**2 > 1; I[y+j, x+i, :3] = (0, 0, 0) if r2 else R_.ROC[3 if j < 0 and i > -a+1 else 1 if j > 0 and i < 1 else 2][:3]
def contour(s, f, F, haut):
    """un trait noir au pied et sur les côtés ; dessous, l'ombre du pied, sur le sol"""
    b = F & ~haut & (cale(~F & ~haut, -1, 0) | cale(~F & ~haut, 0, 1) | cale(~F & ~haut, 0, -1)); s.im[f][b, :3] = 0; o = np.zeros_like(F)
    for k in range(1, 6): o |= cale(F, k, -k//2)
    o &= ~F & ~haut & ~s.eau[f]; s.im[f][o, :3] = (s.im[f][o, :3]*.62).astype(np.uint8)
@functools.lru_cache(None)
def son_herbe():
    """l'herbe qui déborde, dessinée par l'utilisateur (art/patrons/rendus/falaise.png) : coupée en touffes là où elle est courte, puis remise bout à bout au hasard ; 0 rien, 1 à 4 les tons de l'herbe, 5 la terre, 6 le trait, 7 la fente, 8 la roche à l'ombre"""
    a = np.array(Image.open(os.path.join(RENDUS, 'falaise.png')).convert('RGB')).astype(int)[26:39]; C_ = {'1c4a14': 1, '2f6e24': 2, '3c822c': 3, '509a38': 4, '47692a': 5, '14320f': 6, '20222e': 7, '252834': 8}; L = np.vectorize(lambda r, g, b: C_.get('%02x%02x%02x' % (r, g, b), 0))(a[..., 0], a[..., 1], a[..., 2])
    for x in range(L.shape[1]):      # dessous, la roche est à lui : on ne garde que son ombre
        q = np.nonzero(np.isin(L[:, x], (1, 2, 3, 4, 5, 6)))[0].max(); n = q+1
        while n < L.shape[0] and L[n, x] in (7, 8) and n < q+5: L[n, x] = 8; n += 1
        L[n:, x] = 0
        if n < q+3: L[q+1:q+3, x] = 8
    T = [L[:, u:v] for u, v in ((4, 13), (13, 20), (20, 35), (35, 47), (4, 20), (20, 47))]; r = random.Random(12); S_ = []; avant = -1
    while sum(q.shape[1] for q in S_) < 4096: k = r.choice([k for k in range(len(T)) if k != avant]); avant = k; S_.append(T[k])
    return np.concatenate(S_, 1)[:, :4096]
def levre(s, v, f, F, D, haut, mat):
    """l'herbe du dessus déborde : des touffes de toutes les longueurs, un fil clair en haut, un trait sombre dessous, et son ombre sur la roche"""
    h, w = F.shape; X = (np.arange(w)+v.gx) % 4096; LV = son_herbe(); vert = [SO.CODE[c] for c in ('herbe', 'prairie', 'bois', 'noire', 'marais', 'alpage', 'mont')]; code = np.where(haut, s.S[f], -1)
    for d in range(1, 18): m = (code < 0) & (D > 0) & (D <= 17); a = cale(code, 1, 0, -1); code = np.where(m & (a >= 0), a, code)
    d_ = np.where((D > 0) & (D <= LV.shape[0]), D, 0).astype(int); K = np.where(d_ > 0, LV[np.maximum(d_-1, 0), X[None, :]], 0)
    if mat == 'sable': K = np.where(D <= 3, np.minimum(K, 4), 0)
    H_ = F & (s.tranche < .5) & (K > 0) & (code >= 0) & np.isin(code, vert); T = np.array([arr(SO.T4[n])[:, :3] for n in SO.NOMS]).astype(int); pre = SO.CODE['prairie']; code = np.where(code == SO.CODE['herbe'], pre, code)      # il a dessiné avec les tons du pré
    k = np.clip(K-1, 0, 3); c = T[np.maximum(code, 0), k]; c = np.where((K == 5)[..., None], np.clip(T[np.maximum(code, 0), 1]+[24, -5, 6], 0, 255), c); c = np.where((K == 6)[..., None], (T[np.maximum(code, 0), 0]*.53).astype(int), c)
    g_ = H_ & (K <= 6); s.im[f][g_, :3] = c[g_].astype(np.uint8); g_ = H_ & (K > 6); s.im[f][g_, :3] = (s.im[f][g_, :3]*.62).astype(np.uint8)
@functools.lru_cache(None)
def mur_taille(n=1024, h=416):
    """un mur de pierre taillée, vu de face, qui se répète en largeur : des rangs de deux hauteurs, des blocs de toutes les longueurs, chacun avec ses coins de jour et d'ombre (`dalle_`) ; un joint sombre, jamais noir ; une fêlure de loin en loin. Le bas du mur est en bas de l'image"""
    r = random.Random(31); I = np.zeros((h, n*2, 3), np.uint8); y = h; k = 0; P = TAILLE
    while y > 0:
        H = 16 if k == 0 else r.choice((11, 11, 14)); x = 0; coupes = [0]
        while x < n: l = r.choice((17, 22, 27, 34)) if k else r.choice((30, 38, 46)); x = n if n-(x+l) < 15 else x+l; coupes.append(x)
        d = r.randrange(n)
        for a, b in zip(coupes, coupes[1:]):
            t = r.choice((1, 2, 2, 2, 2, 3) if k else (1, 1, 2)); dalle_(I, a+d, y-H, b+d+1, y+1, P, t, 0)
            if a+d+l > n: dalle_(I, a+d-n, y-H, b+d-n+1, y+1, P, t, 0)
            if r.random() < .03 and b-a > 20:
                for q, u, L_ in FELURE[3:]:
                    for i, c in enumerate(L_): c in '01' and y-H+q-1 >= 0 and I.__setitem__((y-H+q-1, (a+d+(b-a)//2+u+i) % n), P[0][:3])
        y -= H; k += 1
    I = I[:, :n]; I[(I == 0).all(-1)] = (np.array(P[0][:3])*.72).astype(np.uint8); return I
def taille_(s, v, f, F, D, haut, bas, hx, cote, mat, nom, col):
    """la pierre taillée : un mur de blocs qui ont chacun leur lumière, l'ombre du couronnement, et tout autour un couronnement de dalles franches"""
    h, w = F.shape; Y, X = np.mgrid[:h, :w]; z = np.maximum(hx[None, :]-D, 0).astype(int); A_ = mur_taille() if nom in PL.NOBLES else mur_rustique(); s.im[f][F, :3] = A_[np.clip(A_.shape[0]-1-z, 0, None), (X+v.gx) % A_.shape[1]][F]; o = F & (D > 0) & (D < 6); s.im[f][o, :3] = (s.im[f][o, :3]*.6).astype(np.uint8); o = F & (D == 6) & ((X+v.gx)//7 % 3 > 0); s.im[f][o, :3] = (s.im[f][o, :3]*.6).astype(np.uint8); contour(s, f, F, haut)
    E = PV.ecart(haut | ~(bas | haut), 14); O = haut & (E < 14) & (E > 0); vide_ = ~haut & bas; a = colonne_bas(haut) < 15      # un mur a son couronnement tout autour, au fond aussi (R, 28/12 : « bordure de muret ici ? »)
    hor = cale(~haut & bas, 13, 0) | cale(~haut & bas, -13, 0) | a; C_ = couronne(nom in PL.NOBLES); s.im[f][O, :3] = np.where(hor[..., None], C_[0][np.clip((E-1).astype(int), 0, 12), (X+v.gx) % 1024], C_[1][(Y+v.gy) % 1024, np.clip((E-1).astype(int), 0, 12)])[O]; s.im[f][O & (E <= 1), :3] = 0
    i = haut & ~O & (cale(O, 1, 0) | cale(O, -1, 0) | cale(O, 0, 1) | cale(O, 0, -1)); s.im[f][i, :3] = (s.im[f][i, :3]*.5).astype(np.uint8); s.maconne[f] |= O | F; m = O | F; mer = ~s.C.terre[f] & ~haut & ~F; i = m & (cale(mer, 0, 1) | cale(mer, 0, -1) | cale(mer, 1, 0)); s.im[f][i, :3] = 0      # au bord de la mer, un trait net
RUDE = np.array([PV.PAVE_[i][:3] for i in range(5)]).astype(int)
@functools.lru_cache(None)
def mur_rustique(n=1024, h=416):
    """le mur des gens (R, 28/12 : « un mur qui ressemble à cet escalier ») : la pierre des chemins, en rangs inégaux ; chaque bloc a la taille d'une marche (des facettes, des coups de ciseau, une arête ébréchée), son pied à l'ombre ; un peu de mousse dans les joints"""
    import escaliers as ES, matiere as MT
    r = random.Random(17); S = ES.sept(RUDE); I = np.zeros((h, n, 3), int)+S[0]; y = h; k = 0; pris = ()
    def bloc(x, y0, l, H, g, t):
        q = np.random.default_rng(g*13+5); K = np.array([2, 3, 4, 5, 5])[MT.face(H, l, g*7+3, (.5, .8), 1.2)]+t; K = np.minimum(K, 5)
        for _ in range(max(1, l*H//60)): u, v, m = int(q.integers(2, max(3, l-5))), int(q.integers(2, max(3, H-3))), int(q.integers(2, 5)); K[v, u:u+m] -= 1; K[min(H-1, v+1), u+1:u+m+1] = np.minimum(6, K[min(H-1, v+1), u+1:u+m+1]+1)
        K[0] = 6; K[0, :l//4] = 5; K[:, -1] = np.minimum(6, K[:, -1]+1); K[:, 0] = np.maximum(1, K[:, 0]-1); K[H-1] = 1; K[H-2] = np.maximum(1, K[H-2]-1); u = int(q.integers(2, max(3, l-6))); K[0, u:u+3] = 3; K[1, u:u+3] = 5
        for a, b in ((0, 0), (0, -1), (-1, 0), (-1, -1)): K[a, b] = 0      # les coins sont usés
        I[y0:y0+H, np.arange(x, x+l) % n] = S[np.clip(K, 0, 7)]*.86      # debout, donc plus sombre que les marches : l'escalier s'en détache
    while y > 0:
        H = 15 if k == 0 else r.choice((10, 12, 13)); H = min(H, y); d = r.randrange(n); J = ES.coupes(n, r, 17, 38, pris) if k else ES.coupes(n, r, 26, 46); pris = J
        for i, (a, b) in enumerate(zip(J, J[1:])):
            g = k*97+i; t = (0, 0, -1, 0, -2, 0, -1)[g*5 % 7]
            if H < 10: continue
            bloc(a, y-H, b-a-1, H-1, g, t)
            if r.random() < (.2 if k == 0 else .05): m = r.randint(4, 9); [I.__setitem__((y-1-int(q % 3 == 1), (a+q) % n), ES.MOUSSE[1+q % 2]) for q in range(m)]; [I.__setitem__((y-1, (a+q) % n), ES.MOUSSE[0]) for q in range(1, m, 2)]
        y -= H; k += 1
    return np.clip(I, 0, 255).astype(np.uint8)
@functools.lru_cache(None)
def couronne(noble=True):
    """les dalles du couronnement, de face et de côté : les mêmes blocs, 13 px de large"""
    r = random.Random(9); K = np.zeros((13, 1024, 3), np.uint8); V_ = np.zeros((1024, 13, 3), np.uint8)
    if not noble:
        import escaliers as ES
        S = ES.sept(RUDE)
        for I, cote in ((K, 0), (V_, 1)):
            x = 0; g = 40+cote*300
            while x < 1024:
                l = r.randint(19, 40); e = 1024 if 1024-(x+l) < 18 else x+l; g += r.choice((1, 2, 3)); q = ES.dalle(e-x, 13, 0, g, S) if not cote else ES.dalle(13, e-x, 0, g, S)
                if cote: I[x:e] = q; I[x] = S[0]; I[x+1] = S[6]
                else: I[:, x:e] = q; I[:, x] = S[0]
                x = e
        return K[::-1], V_
    for I, cote in ((K, 0), (V_, 1)):
        x = 0
        while x < 1024: l = r.choice((25, 31, 38)); e = 1024 if 1024-(x+l) < 20 else x+l; t = r.choice((3, 3, 2)); dalle_(I, *((x, 0, e+1, 13) if not cote else (0, x, 13, e+1)), TAILLE, t, 0); x = e
    return K[::-1], V_
# ─── les passages : des pièces droites ───
def dalle_(I, x0, y0, x1, y1, P, t, bas=0, coin=True):
    """un bloc franc, avec sa lumière à lui (art/patrons/rendus/escalier.png) : le dessus, un coin de jour en haut à droite, un coin d'ombre en bas à gauche ; la face, plus sombre, son coin d'ombre en haut à gauche et un autre en bas à droite. Des coins qui fondent par paliers, jamais une ligne droite"""
    h, w = I.shape[:2]; a, b, c, d = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
    if c <= a or d <= b: return
    I[b:d, a:c, :3] = 0; q = lambda X0, Y0, X1, Y1, t: X1 > X0 and Y1 > Y0 and I.__setitem__((slice(max(0, Y0), max(0, min(h, Y1))), slice(max(0, X0), max(0, min(w, X1))), slice(0, 3)), P[max(0, min(len(P)-1, t))][:3])
    L, H = x1-x0-2, y1-y0-2-bas; k = PV.tire(x1-x0, x0*7+y0*13, y1); g, e = x0+1, x1-1; q(g, y0+1, e, y1-1-bas, t); lu = (.5, .32, .62)[int(k*3)]; om = (.3, .45, .2)[int(k*7) % 3]
    for r in range(H):      # le coin de jour, puis le coin d'ombre
        z = r/max(1, H-1); l = L if r == 0 else round(L*lu*max(0, 1-z*1.9)**1.6)+(2 if z < .55 else 1); q(e-l, y0+1+r, e, y0+2+r, t+1)
        l = L if r == H-1 else round(L*om*max(0, z*1.9-.9)**1.6)+(1 if r else 0); q(g, y0+1+r, g+l, y0+2+r, t-1)
    if bas:
        y = y1-1-bas; q(g, y, e, y1-1, t-1)
        for r in range(bas): z = r/max(1, bas-1); l = L if r == 0 else round(L*.36*max(0, 1-z*1.6)**1.4)+(z < .8); q(g, y+r, g+l, y+r+1, t-2); l = round(L*(.5 if k > .4 else .25)*max(0, z*2-1)**1.5); q(e-l, y+r, e, y+r+1, t-2)
def monte(s, q):
    x0, y0, x1, y1, k = q['rect']; x0, y0, x1, y1 = map(round, (x0, y0, x1, y1)); mats = {e[0]: e[3] for e in PL.ETAGES}; mat = next((mats[n] for n in q['sur'] if n in mats), 'roche'); mat = 'taille' if any(mats.get(n) == 'taille' for n in q['sur']) else mat; P = TONS[mat] if mat not in ('terre', 'sable') else R_.ROC; g = int(x0+s.gx)*31+int(y0+s.gy)
    if x1 < 0 or y1 < 0 or x0 > s.w or y0 > s.h: return
    if k == 'n': return      # une montée vue de dos : la hauteur la cache, on n'y dessine rien (le chemin passe)
    return acceptes(s, q, mat, g)
    (pente(s, x0, y0, x1, y1, k, g) if q['pente'] else marches(s, x0, y0, x1, y1, k, mat, P, g))
    joues(s, x0, y0, x1, y1, k, mat, PV.PAVE_ if q['pente'] else P, g, q['pente'])
    if k == 's' and not q['pente']: s.brins = getattr(s, 'brins', [])+[(a, b, c) for a, b, c in [(x0+9+int(PV.tire(g, 1)*8), y1+2, g % 97), (x1-9-int(PV.tire(g, 2)*8), y1+3, g % 89)] if not s.poudre[min(s.h-1, max(0, int(b))), min(s.w-1, max(0, int(a)))]]      # l'herbe pousse au pied des marches, contre les bords (son dessin)
TONS_NOBLES, TONS_RUSTIQUES = np.array([c[:3] for c in TAILLE]).astype(int), np.array([PV.PAVE_[i][:3] for i in range(5)]).astype(int)
def acceptes(s, q, mat, g):
    """les escaliers acceptés le 27/12 (`escaliers.py`), à la largeur du chemin et à la hauteur du bord : taillé dans la roche pour un sentier, de petites marches entre deux rampes pour un chemin, avec un palier pour une grande route ; de longues dalles basses là où passent les charrettes. De côté, la même roche en gradins"""
    import escaliers as ES, rives as RI, matiere as MT
    x0, y0, x1, y1, k = q['rect']; H = round(q['h']*U); T = TONS_RUSTIQUES if q['pente'] else ES.GRIS; niv = max(q['de'], q['a'])
    if k == 's':
        w = x1-x0; noble = any(n in PL.NOBLES for n in q['sur']); genre = 'noble' if noble else 'pente' if q['pente'] or q['cl'] > 1 or mat == 'taille' else '4'; im, h0 = ES.droit(genre, w, y1-y0, ES.ROCHE if genre == '4' else TONS_NOBLES if noble else TONS_RUSTIQUES, g % 9973); X, Y = x0-(im.shape[1]-w)//2, y0-h0; z = np.zeros_like(s.face); z[max(0, y0+4):max(0, Y+im.shape[0]-2), max(0, X-5):max(0, X)] = True; z &= s.face; s.im[z, :3] = (s.im[z, :3]*.6).astype(np.uint8)
    else:
        roc = ES.GRIS[np.clip(MT.dallage(400, H, g % 997, 11, larg=(14, 20, 28), mousse=2), 0, 4)] if mat == 'taille' else RI.roche(max(8, H)); im = ES.cote(y1-y0, x1-x0, H, T, roc, k == 'e', q['pente'], g % 9973); X, Y = x0-1, y0-1
    a, b, c, d = max(0, Y), min(s.h, Y+im.shape[0]), max(0, X), min(s.w, X+im.shape[1])
    if b <= a or d <= c: return
    f = np.s_[a:b, c:d]; im = im[a-Y:b-Y, c-X:d-X]; m = im[..., 3] > 0
    if k != 's': m &= ~((np.arange(a, b)[:, None] > y1+1) & (s.C.niv[f] >= niv))      # contre un rocher, on ne voit pas ce qui porte les marches
    s.im[f][m, :3] = np.clip(im[m, :3], 0, 255).astype(np.uint8); s.maconne[f] |= m
    if k == 's': s.brins = getattr(s, 'brins', [])+[(a, b, c) for a, b, c in [(x0+9+int(PV.tire(g, 1)*8), y1+4, g % 97), (x1-9-int(PV.tire(g, 2)*8), y1+5, g % 89)] if not s.poudre[min(s.h-1, max(0, int(b))), min(s.w-1, max(0, int(a)))]]
def marches(s, x0, y0, x1, y1, k, mat, P, g):
    """un escalier : de la pierre taillée dans la roche ; de grosses poutres équarries qui tiennent la terre"""
    I = s.im; bois = mat in ('terre', 'sable')
    if k in 'sn':
        L = y1-y0; n = max(2, round(L/(13 if k == 's' else 9)))
        for i in (range(n) if k == 's' else range(n-1, -1, -1)):
            a, b = y0+round(L*i/n), y0+round(L*(i+1)/n); som = 0 if k == 's' else -(1 if i < n//2 else 0)
            if bois: poutre(s, x0, a, x1, b, g+i, som); continue
            x = x0; j = 0
            while x < x1-1:
                l = 24+int(PV.tire(g, i, j)*20); e = x1 if x1-(x+l) < 18 else x+l; marche(I, x, a-(i > 0), e+(e < x1), b, P, 3-(PV.tire(g, i, j, 4) < .2)+som, k == 's', fel=PV.tire(g, i, j, 8) < .025); j += 1; x = e
    else:
        L = x1-x0; n = max(2, round(L/14))
        for i in (range(n) if k == 'e' else range(n-1, -1, -1)):
            degre(I, x0+round(L*i/n), x0+round(L*(i+1)/n), y0, y1, P, k, g+i*17, 0)
FELURE = ((0, 0, '333'), (1, 0, '313'), (2, 0, '3113'), (3, 1, '313'), (4, 1, '101'), (5, 0, '1001'), (6, -1, '1001'), (7, -1, '101'), (8, -1, '101'), (9, -1, '101'))      # sa fêlure, pixel par pixel (0 : noir)
def marche(I, x0, y0, x1, y1, P, t, face=True, nez=None, fel=0.):
    """une dalle de marche (art/patrons/rendus/escalier.png) : au fond l'ombre de la marche d'au-dessus, puis quatre tons qui montent jusqu'au nez brillant ; dessous, la contremarche à l'ombre. Un éclat en biais ou une fêlure, une dalle de temps en temps"""
    h, w = I.shape[:2]; q = lambda X0, Y0, X1, Y1, c: X1 > X0 and Y1 > Y0 and I.__setitem__((slice(max(0, Y0), max(0, min(h, Y1))), slice(max(0, X0), max(0, min(w, X1))), slice(0, 3)), c[:3]); n = y1-y0; H = round((n-2)*(nez or (.52 if face else .8))); m = y0+1+H; k = PV.tire(x0*3+x1, y0*7, 11); g, e = x0+1, x1-1; T_ = lambda k: P[max(0, min(len(P)-1, k))]
    q(x0, y0, x1, y1, N); q(g, y0+1, e, m, T_(t)); o = 2 if H > 4 else 1; q(g, y0+1, e, y0+1+o, T_(1)); q(g, y0+1+o, e, y0+2+o, T_(t-1)); q(g, m-1, e, m, T_(t+1)); L = e-g
    if k < .34 and H > 4: q(e-round(L*.62), m-2, e, m-1, T_(t+1)); q(e-round(L*.22), m-3, e, m-2, T_(t+1))      # le jour glisse le long du nez
    elif k > .72 and H > 4: q(g, y0+1+o, g+round(L*.4), y0+2+o, T_(1)); q(g, y0+2+o, g+round(L*.16), y0+3+o, T_(t-1))
    if H > 9:      # une grande dalle a aussi ses deux coins, comme un bloc
        lu, om = (.5, .3, .62)[int(k*3)], (.3, .5, .2)[int(k*7) % 3]; q(g, y0+1+o, g+1, m-1, T_(t-1)); q(e-1, y0+1+o, e, m-1, T_(t+1))
        for r in range(3, H-1): z = r/(H-1); l = round(L*lu*max(0, 1-z*2)**1.4); q(e-l, y0+1+r, e, y0+2+r, T_(t+1)); l = round(L*om*max(0, z*2-1)**1.6); q(g, y0+1+r, g+l, y0+2+r, T_(t-1))
    q(g, m, e, y1-1, T_(1)); q(g, y1-2, e, y1-1, T_(0)); q(g, m, g+1, y1-1, T_(0))
    if fel and L > 20:
        u = g+round(L*(.25+k*.5)); v = max(y0+3, y1-1-len(FELURE)); mir = k*10 % 1 < .5; [q(u+(a+i)*(-1 if mir else 1), v+r, u+(a+i)*(-1 if mir else 1)+1, v+r+1, N if c == '0' else T_(int(c)-1)) for r, a, l in FELURE if v+r < y1-1 for i, c in enumerate(l)]
def pente(s, x0, y0, x1, y1, k, g):
    """une pente pour les charrettes : un pas-d'âne, de longues dalles de la route, basses et profondes, avec la même lumière que les marches ; la roue passe, le sabot tient"""
    a, b, c, d = max(0, y0), max(0, min(s.h, y1)), max(0, x0), max(0, min(s.w, x1)); I = s.im; P = PV.PAVE_
    if b <= a or d <= c: return
    if k in 'sn':
        L = y1-y0; n = max(2, round(L/23))
        for i in (range(n) if k == 's' else range(n-1, -1, -1)):
            u, v = y0+round(L*i/n), y0+round(L*(i+1)/n); x = x0; j = 0
            while x < x1-1: l = 26+int(PV.tire(g, i, j)*22); e = x1 if x1-(x+l) < 20 else x+l; marche(I, x, u-(i > 0), e+(e < x1), v, P, 3-(PV.tire(g, i, j, 4) < .25), nez=.74 if k == 's' else .9, fel=PV.tire(g, i, j, 8) < .04); j += 1; x = e
    else:
        L = x1-x0; n = max(2, round(L/25))
        for i in (range(n) if k == 'e' else range(n-1, -1, -1)): u, v = x0+round(L*i/n), x0+round(L*(i+1)/n); degre(I, u, v, y0, y1, P, k, g+i*17, 3)
def degre(I, a, b, y0, y1, P, k, g, bas):
    """une marche vue de côté : elle descend vers k ; au fond l'ombre de celle d'au-dessus, au bord le nez brillant"""
    h, w = I.shape[:2]; q = lambda X0, Y0, X1, Y1, c: X1 > X0 and Y1 > Y0 and I.__setitem__((slice(max(0, Y0), max(0, min(h, Y1))), slice(max(0, X0), max(0, min(w, X1))), slice(0, 3)), c[:3]); y = y0; j = 0; T_ = lambda k: P[max(0, min(len(P)-1, k))]
    while y < y1-1:
        l = 20+int(PV.tire(g, j)*14); e = y1 if y1-(y+l) < 14 else y+l; t = 3-(PV.tire(g, j, 4) < .3); dalle_(I, a, y, b+1, e+(e < y1), P, t, 0); col = lambda i, L, t: q(a+1+i, y+1, a+1+i+L, e, T_(t)) if k == 'e' else q(b-i-L, y+1, b-i, e, T_(t)); n = b-a-1; col(0, 3, 1); col(3, 1, t-1); col(n-1, 1, t+1); j += 1; y = e
def poutre(s, x0, a, x1, b, g, som=0):
    """une marche de terre battue, retenue par un rondin (le bois des arbres : copies.rondin) ; l'ombre du rondin d'au-dessus au fond"""
    import copies as K_; I = s.im; h, w = I.shape[:2]; f = lambda X0, Y0, X1, Y1, c: X1 > X0 and Y1 > Y0 and I.__setitem__((slice(max(0, Y0), max(0, min(h, Y1))), slice(max(0, X0), max(0, min(w, X1))), slice(0, 3)), c[:3]); T = SO.T4['chemin']; c = b-5
    f(x0, a, x1, c+3, T[2]); f(x0, a, x1, a+2, T[0]); f(x0, a+2, x1, a+3, T[1]); L = x1-x0; u = round(L*(.1+PV.tire(g, 2)*.5)); f(x0+u, a+3, x0+u+round(L*.3), a+4, T[1]); u = round(L*(.1+PV.tire(g, 3)*.5)); f(x0+u, c-2, x0+u+round(L*.34), c-1, T[3])
    r = K_.rondin(L, int(g) % 6); y0 = c-6; X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y0+20)
    if X1 > X0 and Y1 > Y0: q = r[Y0-y0:Y1-y0, X0-x0:X1-x0]; m = q[..., 3] > 0; I[Y0:Y1, X0:X1, :3][m] = q[..., :3][m]
def joues(s, x0, y0, x1, y1, k, mat, P, g, pente):
    """ce qui borde le passage : deux files de blocs qui descendent marche à marche (la pierre), deux poutres (la terre)"""
    if k == 's':
        for cote in (-1, 1):
            a = x0-15 if cote < 0 else x1-1; n = max(2, round((y1-y0+6)/15))
            for i in range(n): u, v = y0-9+round((y1-y0+12)*i/n), y0-9+round((y1-y0+12)*(i+1)/n); fin = i in (0, n-1); bloc(s, a-(2 if fin else 0), u-(3 if fin else 0), a+16+(2 if fin else 0), v+(2 if fin else 0), P, 3-(PV.tire(g, i, cote+3) < .35))
    elif k == 'n':
        for cote in (-1, 1): a = x0-13 if cote < 0 else x1-1; [bloc(s, a, y0-4+i*13, a+14, y0+11+i*13, P, 3-(PV.tire(g, i, cote+3) < .35)) for i in range(max(1, round((y1-y0)/13)))]
    else:
        n = max(2, round((x1-x0)/15)); [bloc(s, x0+round((x1-x0)*i/n), y0-11, x0+round((x1-x0)*(i+1)/n)+1, y0+3, P, 3-(PV.tire(g, i, 9) < .35)) for i in range(n)]
def bloc(s, x0, y0, x1, y1, P, t):
    """un bloc de bordure : son dessus au jour, sa face à l'ombre"""
    m = s.fonce_boite(x0-4, y0+4, x0, y1+3); dalle_(s.im, x0, y0, x1, y1, P, t, max(4, round((y1-y0)*.42))); s.maconne[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True
def flanc(s, q, mat, P):
    """de côté, on voit le mur qui porte la montée : un triangle de pierres, de plus en plus bas"""
    x0, y0, x1, y1, k = q['rect']; H = q['h']*U; a, b = max(0, int(x0)), min(s.w, int(x1)); c, d = max(0, int(y1)-1), min(s.h, int(y1+H)+2)
    if b <= a or d <= c: return
    f = np.s_[c:d, a:b]; X = np.arange(a, b)[None, :]; Y = np.arange(c, d)[:, None]-y1; u = (X-x0)/(x1-x0); u = u if k == 'e' else 1-u; L = H*np.clip(1-u, 0, 1); F = np.broadcast_to((Y >= 0) & (Y < L), (d-c, b-a)).copy(); from masse import rangs_; z = np.broadcast_to(np.ceil(H)-Y, F.shape)      # des rangs à plat, comme tous les murs : seul le pied monte avec le sol (jamais des pierres penchées)
    F &= ~s.C.riv[f] & (s.C.niv[f] < max(q['de'], q['a']))      # contre un rocher, on ne le voit pas
    if not F.any(): return
    ton = dallage(F, rangs_(np.broadcast_to(X+s.gx+3000., F.shape), np.broadcast_to(z+0., F.shape), 11, 21, 9), np.full(F.shape, 1.7), (.2, .88)); met(s, f, F, P, ton); o = F & (Y < 3); s.im[f][np.broadcast_to(o, F.shape), :3] = 0; o = F & (Y >= 3) & (Y < 7); s.im[f][o, :3] = (s.im[f][o, :3]*.62).astype(np.uint8); s.face[f] |= F; contour(s, f, F, np.zeros_like(F))
# ─── les cascades ───
def cascades(s):
    """l'eau tombe droit, en lames : chacune a son ton et sa largeur ; une lèvre brillante en haut, des coussins d'écume dans l'eau du bas"""
    from PIL import Image, ImageDraw
    import random, volumes as V
    m = s.chutes_
    if not m.any(): return
    E7 = gam('124256 1a5a74 236e8c 3488a4 58b0c0 a4e0ea f4fdff'); r = np.random.RandomState(5); bords = np.cumsum(r.choice((4, 5, 6, 7, 9), 1200)); X, Y = np.meshgrid(np.arange(s.w)+s.gx, np.arange(s.h)+s.gy); k = np.searchsorted(bords, X % 6000, side='right'); pas_ = X % 6000-np.where(k > 0, bords[np.maximum(k-1, 0)], 0); H = V.hasard(12); a, b = H[k % 97, 4], H[k % 97, 11]; ton = np.where(a < .3, 3, np.where(a > .7, 5, 4)); ton = np.where(pas_ == 0, np.maximum(2, ton-1), ton); l = 26+(b*30).astype(int); u = (Y-(a*300).astype(int)) % l; ton = np.where((u < l*.42) & (pas_ > 1) & (pas_ < 4), np.minimum(ton+1, 6), ton)
    haut = m & ~cale(m, 5, 0); ton = np.where(haut, 5, ton); ton = np.where(haut & ~cale(m, 2, 0), 6, ton); cote = m & (cale(~m, 0, 1) | cale(~m, 0, -1)); s.met(m, E7, np.where(cote, 1, ton)); bas = m & ~cale(m, -1, 0); ys, xs = np.nonzero(bas); q = random.Random(3); im = Image.fromarray(s.im); d = ImageDraw.Draw(im); L = []
    for x, y in sorted(zip(xs.tolist(), ys.tolist())):
        if not L or x-L[-1][0] > 8 or abs(y-L[-1][1]) > 30: L.append((x, y, q.choice((6, 7, 8)), q.randint(-1, 3)))
    for c, dy, dr in ((E7[4], 4, 2), (E7[5], 1, 0), (E7[6], -2, -3)): [d.ellipse((x-(z+dr), y+e+dy-(z+dr)*.7, x+(z+dr), y+e+dy+(z+dr)*.7), fill=c) for x, y, z, e in L]
    for x, y, z, e in L[::3]:
        l = q.randint(8, 15); a, b = x+q.randint(-7, 3), y+q.randint(17, 30)
        if all(0 <= t < s.w and b < s.h and s.eau[b, t] for t in (a, a+l)): d.line((a, b, a+l, b), fill=E7[4])
    s.im = np.array(im)
