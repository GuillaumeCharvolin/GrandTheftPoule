"""Le relief : une paroi est UNE face continue, pas une rangée de rochers posés ; elle se calcule d'un seul tenant autour de tout l'étage, puis on y taille la pierre (R, 27/12 : « manque de texture », « cassure dans la continuité »).
Un escalier et une pente sont des pièces à angle fixe (vers nous, de côté, ou vers le fond) : c'est le chemin qui vient dessus droit (voir `plan.aimante`)."""
import sys; sys.dont_write_bytecode = True
import math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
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
    for nom, n, h, mat, mer, p in PL.ETAGES:
        y0, y1, x0, x1 = cadre(s, p, h)
        if y1-y0 < 4 or x1-x0 < 4: continue
        f = np.s_[y0:y1, x0:x1]; Q = C.net(p, lis=mat != 'taille')[f] & C.terre[f]; niv = C.niv[f]
        if not Q.any() and h > 0: continue
        if h > 0: haut, bas = Q & (niv >= n), (niv < n) & ((niv > -5) | (mer > 0))
        else: haut, bas = ~Q & (niv > n), Q & (niv == n)
        if not (haut.any() and bas.any()): continue
        v = Vue(s.gx+x0, s.gy+y0, x1-x0, y1-y0); X = C.X[y0, x0:x1]; hx = abs(h)*U*PL.fondu(nom, X)*(1+(0 if mat == 'taille' else .2)*(PL.bruit(X[None, :], X[None, :]*0+n, .9, 62)[0]-.5)); hx = np.broadcast_to(hx, (x1-x0,)).copy()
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
    cascades(s)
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
    if mat != 'sable':      # la mousse descend du bord
        zone = PL.bruit((X+v.gx)/U, (Y+v.gy)/U*.35, .42, 88); prof = (zone-.42)*{'roche': 96, 'terre': 70}[mat]; M, t, b = PV.coussins(h, w, v.gx, v.gy, F, lambda x, y, k: D[y, x] < (prof[y, x]+(k-.5)*14)*(1 if cote[y, x] == 0 else 0)); met(s, f, M, MOUSSE, t); met(s, f, b, MOUSSE, np.zeros_like(t)); b2 = F & ~M & ~b & cale(b, 1, 0); s.im[f][b2, :3] = (s.im[f][b2, :3]*.62).astype(np.uint8)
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
def levre(s, v, f, F, D, haut, mat):
    """l'herbe du dessus déborde : des festons francs, un fil clair en haut, un trait sombre dessous"""
    h, w = F.shape; X = np.arange(w)+v.gx; k = X//9; hz = np.array([PV.tire(int(q), 77) for q in k]); hz2 = np.array([PV.tire(int(q), 78) for q in k]); u = (X % 9)/9.; r = 3+np.round((hz*4+3)*np.sqrt(np.clip(1-(2*u-1)**2, 0, 1))); r = np.where(hz2 < .22, r+3*(np.abs(u-.5) < .3), r)
    vert = np.isin(s.S[f], [SO.CODE[c] for c in ('herbe', 'prairie', 'bois', 'noire', 'marais', 'alpage', 'mont')]); code = np.where(haut, s.S[f], -1)
    for d in range(1, 14): m = (code < 0) & (D > 0) & (D <= 13); a = cale(code, 1, 0, -1); code = np.where(m & (a >= 0), a, code)
    if mat == 'sable': r = r*.4
    H_ = F & (s.tranche < .5) & (D <= r[None, :]) & (code >= 0) & np.isin(code, [SO.CODE[c] for c in ('herbe', 'prairie', 'bois', 'noire', 'marais', 'alpage', 'mont')]); T = np.array([arr(SO.T4[n]) for n in SO.NOMS]); t = np.where(cale(~H_ & F, -1, 0), 1, np.where(D == 1, 3, np.where((X[None, :] % 9 > 5) & (D < 5), 3, 2))); s.im[f][H_, :3] = T[code[H_], t[H_]]; b = F & ~H_ & (cale(H_, 1, 0) | cale(H_, 0, 1) | cale(H_, 0, -1)); s.im[f][b, :3] = (T[np.maximum(code, 0)][..., 0, :][b]*.55).astype(np.uint8); b2 = F & ~H_ & ~b & (cale(b, 1, 0) | cale(b, 2, 0)); s.im[f][b2, :3] = (s.im[f][b2, :3]*.66).astype(np.uint8)
def taille_(s, v, f, F, D, haut, bas, hx, cote, mat, nom, col):
    """la pierre taillée : des rangs réguliers jusqu'aux coins, et tout autour un couronnement de dalles"""
    h, w = F.shape; Y, X = np.mgrid[:h, :w]; from masse import rangs_; F = F | (haut & False); z = np.maximum(hx[None, :]-D, 0); ids = rangs_(X+v.gx+3000., z, 11, 24, 7); ton = dallage(F, ids, np.where(z < 11, 1.4, 2.), (.13, .93)); met(s, f, F, TAILLE, ton); o = F & (D > 0) & (D < 7); s.im[f][o, :3] = (s.im[f][o, :3]*.6).astype(np.uint8); contour(s, f, F, haut)
    E = PV.ecart(haut | ~(bas | haut), 14); O = haut & (E < 13) & (E > 0); a = colonne_bas(haut) < 14; g = PV.ecart(haut | ~(bas | haut), 14); hor = (cale(~haut & bas, 13, 0) | cale(~haut & bas, -13, 0) | a); ids = np.where(hor, (X+v.gx)//27+5000, (Y+v.gy)//23+90000); ton = dallage(O, ids, np.full(F.shape, 3.), (.22, .86), joint=1); met(s, f, O, TAILLE, ton); s.im[f][O & (E <= 1), :3] = 0; i = haut & ~O & (cale(O, 1, 0) | cale(O, -1, 0) | cale(O, 0, 1) | cale(O, 0, -1)); s.im[f][i, :3] = (s.im[f][i, :3]*.5).astype(np.uint8)
    l = O & (E > 1) & (E <= 2.5) & ~a; met(s, f, l, TAILLE, np.full(F.shape, 2)); s.maconne[f] |= O | F
# ─── les passages : des pièces droites ───
def dalle_(I, x0, y0, x1, y1, P, t, bas=0, coin=True):
    """un bloc franc : contour noir, un dessus au jour, une tranche plus sombre dessous (bas : sa hauteur)"""
    h, w = I.shape[:2]; a, b, c, d = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
    if c <= a or d <= b: return
    I[b:d, a:c, :3] = 0; q = lambda X0, Y0, X1, Y1, t: I.__setitem__((slice(max(0, Y0), max(0, min(h, Y1))), slice(max(0, X0), max(0, min(w, X1))), slice(0, 3)), P[max(0, min(len(P)-1, t))][:3])
    q(x0+1, y0+1, x1-1, y1-1, t); q(x0+1, y0+1, x1-1, y0+2, t+1); q(x1-2, y0+1, x1-1, y1-1-bas, t+1); q(x0+1, y1-2-bas, x1-1, y1-1-bas, t-1); q(x0+1, y0+2, x0+2, y1-1-bas, t-1)
    if bas: q(x0+1, y1-1-bas, x1-1, y1-1, t-1); q(x0+1, y1-2, x1-1, y1-1, t-2); q(x0+1, y1-1-bas, x1-1, y1-bas, t-2)
def monte(s, q):
    x0, y0, x1, y1, k = q['rect']; x0, y0, x1, y1 = map(round, (x0, y0, x1, y1)); mats = {e[0]: e[3] for e in PL.ETAGES}; mat = next((mats[n] for n in q['sur'] if n in mats), 'roche'); mat = 'taille' if any(mats.get(n) == 'taille' for n in q['sur']) else mat; P = TONS[mat] if mat not in ('terre', 'sable') else R_.ROC; g = int(x0+s.gx)*31+int(y0+s.gy)
    if x1 < 0 or y1 < 0 or x0 > s.w or y0 > s.h: return
    if k in 'eo': flanc(s, q, mat, P)
    (pente(s, x0, y0, x1, y1, k, g) if q['pente'] else marches(s, x0, y0, x1, y1, k, mat, P, g))
    joues(s, x0, y0, x1, y1, k, mat, PV.PAVE_ if q['pente'] else P, g, q['pente'])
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
                l = 24+int(PV.tire(g, i, j)*20); e = x1 if x1-(x+l) < 18 else x+l; marche(I, x, a-(i > 0), e+(e < x1), b, P, 3-(PV.tire(g, i, j, 4) < .2)+som, k == 's'); j += 1; x = e
    else:
        L = x1-x0; n = max(2, round(L/14))
        for i in (range(n) if k == 'e' else range(n-1, -1, -1)):
            a, b = x0+round(L*i/n), x0+round(L*(i+1)/n); y = y0; j = 0; r = i if k == 'e' else n-1-i
            while y < y1-1:
                l = 20+int(PV.tire(g, i, j)*14); e = y1 if y1-(y+l) < 14 else y+l; dalle_(I, a-(1 if k == 'o' and i else 0) if 1 else a, y, b+1, e+(e < y1), PV.BOIS_ if bois and 0 else P, 3-(PV.tire(g, i, j, 4) < .3)-(r > n*.6), 0); m = np.s_[max(0, y+1):max(0, e), max(0, (b-3 if k == 'e' else a+1)):max(0, (b if k == 'e' else a+4))]; I[m][..., :3] = P[1][:3]; j += 1; y = e
def marche(I, x0, y0, x1, y1, P, t, face=True):
    """une dalle de marche : le dessus au jour, le nez brillant, la contremarche à l'ombre"""
    h, w = I.shape[:2]; q = lambda X0, Y0, X1, Y1, c: I.__setitem__((slice(max(0, Y0), max(0, min(h, Y1))), slice(max(0, X0), max(0, min(w, X1))), slice(0, 3)), c[:3]); n = y1-y0; m = y0+1+round((n-2)*(.52 if face else .8)); q(x0, y0, x1, y1, N); q(x0+1, y0+1, x1-1, m, P[max(1, t)]); q(x0+1, y0+1, x1-1, y0+2, P[max(1, t)-1]); q(x0+1, m-1, x1-1, m, P[min(4, t+1)]); q(x0+1, m, x1-1, y1-1, P[1]); q(x0+1, y1-2, x1-1, y1-1, P[0]); q(x0+1, m, x0+2, y1-1, P[0])
def pente(s, x0, y0, x1, y1, k, g):
    """une pente pour les charrettes : des pavés en rangs, et tous les trois rangs un arrêt de pierre plus haut, qui retient les roues"""
    a, b, c, d = max(0, y0), max(0, min(s.h, y1)), max(0, x0), max(0, min(s.w, x1))
    if b <= a or d <= c: return
    f = np.s_[a:b, c:d]; Y, X = np.mgrid[a:b, c:d]; Y, X = Y-y0, X-x0; u, v, L = (X, Y, y1-y0) if k in 'sn' else (Y, X, x1-x0); n = max(3, round(L/12)); h_ = L/n; r = np.clip((v/h_).astype(int), 0, n-1); l = np.where(r % 3 == 1, 27, 16); dec = np.array([PV.tire(g, i, 6) for i in range(n)])[r]*20; F = np.ones(X.shape, bool); ids = (r+1)*1000+((u+dec)/l).astype(int); ton = dallage(F, ids, np.where(r % 3 == 1, 3., 2.), (.2, .9)); met(s, f, F, PV.PAVE_, ton)
    w = v-r*h_; ap = (r % 3 == 2) & ((w < 2.5) if k in 'se' else (w > h_-2.5)); s.im[f][ap, :3] = (s.im[f][ap, :3]*.55).astype(np.uint8)
def poutre(s, x0, a, x1, b, g, som=0):
    """une marche de terre battue derrière une poutre équarrie"""
    I = s.im; h, w = I.shape[:2]; f = lambda X0, Y0, X1, Y1, c: I.__setitem__((slice(max(0, Y0), max(0, min(h, Y1))), slice(max(0, X0), max(0, min(w, X1))), slice(0, 3)), c[:3]); T = SO.T4['chemin']; B = PV.BOIS_; c = b-7
    f(x0, a, x1, c, T[2]); f(x0, a, x1, a+1, T[0]); [f(x0+3+int(PV.tire(g, i)*(x1-x0-9)), a+2+int(PV.tire(g, i, 2)*max(1, c-a-3)), x0+6+int(PV.tire(g, i)*(x1-x0-9)), a+3+int(PV.tire(g, i, 2)*max(1, c-a-3)), T[1 if i % 2 else 3]) for i in range(9)]
    f(x0, c, x1, b, N); f(x0+1, c+1, x1-1, c+3, B[4]); f(x0+1, c+3, x1-1, b-1, B[2]); f(x0+1, b-2, x1-1, b-1, B[1])
    for i in range(int((x1-x0)/17)): u = x0+4+int((i+PV.tire(g, i, 3))*17); f(u, c+4, min(u+5+int(PV.tire(g, i, 5)*6), x1-3), c+5, B[1]); f(u+3, c+2, min(u+8, x1-3), c+3, B[3])
    for u in (x0+7, x1-10): f(u, c-3, u+5, b, N); f(u+1, c-2, u+4, c, B[4]); f(u+1, c, u+4, b-1, B[3]); f(u+1, c, u+2, b-1, B[1])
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
    f = np.s_[c:d, a:b]; X = np.arange(a, b)[None, :]; Y = np.arange(c, d)[:, None]-y1; u = (X-x0)/(x1-x0); u = u if k == 'e' else 1-u; L = H*np.clip(1-u, 0, 1); F = np.broadcast_to((Y >= 0) & (Y < L), (d-c, b-a)).copy(); from masse import rangs_; z = L-Y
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
