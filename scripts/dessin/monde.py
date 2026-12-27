"""La nouvelle île à sa vraie taille (1 unité du plan = 160 px, un homme fait 28 px), peinte d'après le plan (`plan.py`) : rien n'est dessiné par morceau de carte, tout est une règle.
Le sol et ses passages (la forêt s'éclaircit, le sol change par taches), les trois routes, les parois, les escaliers, les pentes, les cascades. Les remparts : `remparts.py` ; les ponts et les pontons : `ponts.py`.
python3 monde.py <png> x0 y0 x1 y1 (en unités du plan) [échelle]"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_v = sys.argv; sys.argv = _v[:1]
import plan as PL
from paysages import *
from PIL import Image, ImageDraw, ImageFilter
from arbres import gam, N
import volumes as V, rochers as R_, sols as SO, arbres as A, cueillette as CU
from facades import MOELLON, TAILLE, LAUZE
from masse import dallage, rangs_, lisse
sys.argv = _v
U = 160
# À la vraie taille, une paroi est deux fois moins haute que sur le plan (qui la grossit pour qu'on la lise). Les routes ont la largeur du plan : un marchand et deux gardes de front sur un chemin, deux convois qui se croisent sur une route (l'utilisateur, 27/12).
PL.ETAGES = [(a, b, c*.5, d, e, f) for a, b, c, d, e, f in PL.ETAGES]; PL.passages()
LIE = {}      # (le rang de la route, son bout) : elle arrive sur une autre, son bout est coupé droit
def relie():
    """un bout de route qui touche le bord d'une autre s'avance jusqu'à son milieu"""
    F = [(n, nom, PL.echantillon(PL.lisse(p), .1)) for n, nom, p in PL.R]; LIE.clear()
    for i, (n, nom, p) in enumerate(PL.R):
        q = list(p)
        for k in (0, -1):
            x, y = p[k]; m = [(math.hypot(a-x, b-y), a, b, j) for j, (_, _, f) in enumerate(F) if j != i for a, b in f]
            if not m: continue
            d, a, b, j = min(m); e = PL.R[j][2]
            if d < .75 and min(math.dist((a, b), e[0]), math.dist((a, b), e[-1])) > .3: LIE[i, k] = 1
            if .02 < d < .75: q = [(a, b)]+q[1 if d < .45 and len(q) > 2 else 0:] if k == 0 else q[:-1 if d < .45 and len(q) > 2 else None]+[(a, b)]
        PL.R[i] = (n, nom, q)
relie()
TT = SO.TT; PAVE_ = gam('3e3a36 5c574f 7c766a 9c9586 bcb5a4'); TERRE_ = gam('241610 402818 5e3e26 7e5838 a07a50'); SABLE_ = gam('5c4828 80683c a48a54 c4a970 dfca96'); EAU7 = gam('124256 1a5a74 236e8c 3488a4 58b0c0 a4e0ea f4fdff'); RONDIN = gam('2a160a 4e3018 75491f a06c34 c8954e')
arr = lambda P: np.array(P, np.uint8)[:, :3]
@functools.lru_cache(None)
def bloc_(w, p, h, g, mat, mousse=0):
    """un bloc de la paroi : large, profond, haut ; son pied, son image"""
    W_, H_ = w+100, h+p+140; t = {'roche': R_.ROC, 'terre': TERRE_, 'sable': SABLE_}[mat]; irr, coupe_ = {'roche': (.7, .9), 'terre': (.5, .93), 'sable': (.4, .94)}[mat]
    return R_.rocher([R_.bloc(0, -p/2, w, p, h, g, effile=.05, coupe=coupe_, irr=irr)], g, tons=t, taille=(W_, H_, W_//2, H_-70), mousse=mousse, calme=True), W_//2, H_-70
class Coin(Lieu):
    def __init__(s, x0, y0, x1, y1, marge=.9):
        s.cadre = x0, y0, x1, y1; s.gx, s.gy = round((x0-marge)*U), round((y0-marge)*U); s.w, s.h = round((x1-x0+2*marge)*U), round((y1-y0+2*marge)*U); s.L, s.bats, s.ponts, s.feux = [], [], [], []
        s.C = PL.Champ(s.gx/U, s.gy/U, s.gx/U+s.w/U, s.gy/U+s.h/U, U); t = s.tuile; f = lambda a, b, c: t(SO.bru(a, 51))*7+t(SO.bru(b, 21))*4+t(SO.bru(c, 7))*2
        Y, X = np.mgrid[:s.h, :s.w]; dx, dy = f(3, 4, 7), f(5, 6, 8); s.nat = np.clip(Y+dy, 0, s.h-1).astype(int), np.clip(X+dx, 0, s.w-1).astype(int); s.peu = np.clip(Y+dy*.3, 0, s.h-1).astype(int), np.clip(X+dx*.3, 0, s.w-1).astype(int)
        s.sol()
    def epure(s):
        """aucun pixel tout seul dans le décor : il prend la couleur de son voisin"""
        for _ in range(2):
            L = s.im[..., :3].astype(int) @ np.array([3, 6, 1])/10; P = np.pad(L, 1, mode='edge'); seul = np.ones(L.shape, bool)
            for dy in (0, 1, 2):
                for dx in (0, 1, 2):
                    if (dy, dx) != (1, 1): seul &= np.abs(P[dy:dy+s.h, dx:dx+s.w]-L) > 5
            seul[:, 0] = False; g = np.roll(s.im, 1, 1); s.im[seul] = g[seul]
    def tuile(s, a): return a[(s.gy+np.arange(s.h)) % TT][:, (s.gx+np.arange(s.w)) % TT]
    def P(s, x, y): return x*U-s.gx, y*U-s.gy
    # ─── le sol ───
    def sol(s):
        """chaque milieu passe dans le suivant : une valeur douce, et des taches (des plaques d'herbe) qui basculent l'une après l'autre ; jamais un trait"""
        s.geo(); C, t, c = s.C, s.tuile, SO.CODE; n = t(SO.cel(71, 30, .5))*.55+t(SO.cel(72, 13, .5))*.3+(PL.bruit(C.X, C.Y, .9, 91)-.5)*1.1; S = np.full((s.h, s.w), c['herbe']); passe = lambda f, seuil=.5, k=.24: f+k*n > seuil
        S[passe(PL.bruit(C.X, C.Y, 2.6, 92), .8, .1)] = c['prairie']; bois = np.max([C.doux(p, r=1.1) for _, _, p in PL.FORETS], 0); S[passe(bois, .46, .3)] = c['bois']; S[passe(C.doux(PL.FORETS[3][2], r=.9), .6, .3)] = c['noire']
        S[passe(C.doux(PL.MARAIS, r=.7), .5, .3)] = c['marais']; haut = passe(C.doux(PL.MONT, r=.8), .42, .3); pres = passe(C.doux(*PL.PRES, *PL.VALLONS, PL.PATURE, PL.VILLE, r=.5), .5, .3); S[haut] = c['mont']; S[haut & pres] = c['alpage']; S[passe(C.doux(PL.VILLE, r=.8), .8, .25)] = c['prairie']
        S[passe(C.doux(PL.CARRIERE, r=.3), .5, .2)] = c['poussiere']; S[C.net(*PL.CHAMPS)[s.peu]] = c['champ']
        mer = ~C.terre[s.nat]; loin = np.array(Image.fromarray((C.terre*255).astype(np.uint8)).resize((s.w//8, s.h//8)).filter(ImageFilter.GaussianBlur(.3*U/8)).resize((s.w, s.h), Image.BILINEAR))/255.; bord = (loin+.05*n < .9) & (C.niv < 1) & ~C.net(PL.ILOT); S[bord | passe(C.doux(*[p for _, p in PL.PLAGES], r=.4), .5, .25)] = c['sable']
        s.perd = s.effile(); S[C.route[1][s.nat] & ~s.perd] = c['chemin']; S[C.route[2] | C.route[3]] = c['route']; v_ = t(SO.cel(38, 19, .85)); X_, Y_ = np.meshgrid(np.arange(s.w), np.arange(s.h)); s.dalles = np.zeros((s.h, s.w), bool); s.cours = s.dalles.copy(); R_a = 70
        for _, a, b, e, d in PL.PLACES:
            (x0, y0), (x1, y1) = s.P(a, b), s.P(e, d); dx, dy = np.minimum(X_-x0, x1-X_), np.minimum(Y_-y0, y1-Y_); rr = min(R_a, (x1-x0)/2-1, (y1-y0)/2-1); f = np.minimum(np.minimum(dx, dy), np.where((dx < rr) & (dy < rr), rr-np.hypot(rr-dx, rr-dy), 1e3)); s.dalles |= f > 14-v_*13; s.cours |= f > -30
        s.dalles |= s.abord & (t(SO.cel(39, 19, .85)) > -9) & ~(C.lac|C.riv); s.dalles = lisse(s.dalles, 3); S[s.dalles] = c['pave']
        big = np.array(Image.fromarray(((C.lac|C.riv)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(15))) > 127; eau = (big|C.filet)[s.nat]; S[eau] = c['eau']; S[(C.filet & PL.elargi(C.route[1], 3))[s.nat]] = c['gue']; S[mer] = c['mer']; S[C.mole] = c['pave']; s.S = S; s.im = np.array(SO.habille(S, s.gx, s.gy)); s.eau = np.isin(S, (c['eau'], c['mer'], c['gue']))
        peu_ = s.eau & PL.elargi(~s.eau, 13) & (t(SO.cel(43, 12, .5)) > -.35) & (PL.glisse(s.eau, 5)); clair_ = np.array([88, 176, 196]); s.im[peu_, :3] = (s.im[peu_, :3]*.72+clair_*.28).astype(np.uint8); s.vert = np.isin(S, [c[k] for k in ('herbe', 'prairie', 'bois', 'noire', 'marais', 'alpage', 'mont')]); v, e = (t(q) for q in SO.cel(38, 19, .85, True)); haut_, bas_ = np.roll(e, -2, 0) < 2.2, np.roll(e, 2, 0) < 1.6; k = s.dalles & (e > 1.5); bz = ~s.dalles & PL.elargi(s.dalles, 3) & ~s.eau; s.fonce(bz, .7); s.met(s.dalles, PAVE_, np.where(k, np.where(v > .8, 3, 2)+bas_*1-haut_*1, 1)); s.routes(); s.parois(); [s.monte(q) for q in PL.PASSAGES]; im = Image.fromarray(s.im); [touffe(im, *q) for q in getattr(s, 'touffes', [])]; s.im = np.array(im); s.epure()
    def effile(s):
        """le bout libre d'un sentier (il n'arrive ni sur une route, ni chez quelqu'un) s'amincit et se perd"""
        o = np.zeros((s.h, s.w), bool); Y, X = np.mgrid[:s.h, :s.w]; D = PL.DEMI[1]*U+6; n_ = s.tuile(SO.bru(77, 21))
        for i, (n, _, p) in enumerate(PL.R):
            for k in (0, -1):
                if n != 1 or (i, k) in LIE or min([math.dist(p[k], (b['x'], b['y'])) for b in PL.B]+[9]) < 1.6 or any(j != i and any(math.dist(p[k], a) < .7 for a in PL.echantillon(PL.lisse(q), .2)) for j, (_, _, q) in enumerate(PL.R)): continue
                (a, b), (c, e) = s.P(*p[k]), s.P(*(lambda L: L[min(25, len(L)-1)] if k == 0 else L[max(0, len(L)-26)])(PL.echantillon(PL.lisse(p), .04)))
                if not (-200 < a < s.w+200 and -200 < b < s.h+200): continue
                l = math.dist((a, b), (c, e)) or 1; ux, uy = (c-a)/l, (e-b)/l; t = (X-a)*ux+(Y-b)*uy; w = np.abs((Y-b)*ux-(X-a)*uy); o |= (np.hypot(X-a, Y-b) < 150) & (t < 130) & (t > -D-9) & (w > D*np.sqrt(np.clip(t/130, 0, 1))+n_*3-2)
        return o
    # ─── les routes : le long (T), de côté (E : à combien du bord) ───
    def suivre(s, P, D, plat=(0, 0)):
        """pour chaque point : où il en est le long du tracé, et à combien de l'axe (à gauche ou à droite)"""
        q = np.array([s.P(*a) for a in P]); d = np.full((s.h, s.w), 1e9); T, W_ = np.zeros((s.h, s.w)), np.zeros((s.h, s.w)); t = 0.; m = D+12
        for i, ((a, b), (c, e)) in enumerate(zip(q, q[1:])):
            l = math.hypot(c-a, e-b)
            if l < 1e-6: continue
            x0, x1, y0, y1 = int(max(0, min(a, c)-m)), int(min(s.w, max(a, c)+m)), int(max(0, min(b, e)-m)), int(min(s.h, max(b, e)+m))
            if x1 > x0 and y1 > y0:
                f = np.s_[y0:y1, x0:x1]; Y, X = np.ogrid[y0:y1, x0:x1]; ux, uy = (c-a)/l, (e-b)/l; k0 = (X-a)*ux+(Y-b)*uy; k = np.clip(k0, 0, l); r = np.hypot(X-a-k*ux, Y-b-k*uy); r = np.where((plat[0] and i < 1) & (k0 < -1) | (plat[1] and i > len(q)-3) & (k0 > l+1), 1e8, r) if any(plat) else r; g = r < d[f]; d[f][g] = r[g]; T[f] = np.where(g, t+k, T[f]); W_[f] = np.where(g, (X-a)*-uy+(Y-b)*ux, W_[f])
            t += l
        return d, T, W_
    def met(s, m, tons, ton): s.im[m, :3] = arr(tons)[np.clip(ton, 0, len(tons)-1)][m]
    def fonce(s, m, k): s.im[m, :3] = (s.im[m, :3]*k).astype(np.uint8)
    def routes(s):
        C = s.C
        for n in (1, 2, 3):
            D = PL.DEMI[n]*U; tout = [(s.suivre(PL.echantillon(PL.lisse(p), .04), D, ((j, 0) in LIE, (j, -1) in LIE))) for j, (k, nom, p) in enumerate(PL.R) if k == n and nom not in PL.LARGES and any(0 <= a*U-s.gx+D and a*U-s.gx-D <= s.w for a, _ in p)]; tout = [q for q in tout if q[0].min() < D]
            if not tout: continue
            d = np.stack([q[0] for q in tout]); k = np.argmin(d, 0); pr = lambda i: np.take_along_axis(np.stack([q[i] for q in tout]), k[None], 0)[0]; T, W_ = pr(1), pr(2); E = D-d.min(0); croise = ((d < D).sum(0) > 1) | PL.elargi(s.dalles, 9); croise = PL.elargi(croise | C.route[2] | C.route[3], 10) if n == 1 else croise | (C.route[1] if n == 2 else C.route[1]|C.route[2])
            s.route(n, T, W_, E, croise, (E > 0) & ~s.eau & ~s.dalles & (~s.perd if n == 1 else True))
    def route(s, n, T, W_, E, croise, M):
        """1 : la terre battue, usée par les pas ; 2 : des pierres dans un cadre de rondins ; 3 : la pierre taillée entre deux poutres tenues par du fer"""
        t = s.tuile; H = V.hasard(41); O_ = lambda k: PL.glisse(M, k) & ~M & ~s.eau & ~s.dalles
        if n == 1:
            gue = M & PL.elargi(s.C.lac|s.C.riv|s.C.net(*PL.MARES), 12) & ~PL.elargi(s.tab, 3) & ~s.eau; a = np.abs(W_+t(SO.bru(9, 60))*5); C4 = SO.T4['chemin']; m = M & ~gue & ~croise; f = t(SO.bru(35, 60))
            orn = m & (np.abs(a-15) < 3.2+f*1.6) & (E > 5); s.met(orn, C4, np.full(T.shape, 1)); s.met(orn & ~PL.glisse(orn, 1), C4, np.full(T.shape, 0)); s.met(m & PL.glisse(orn, 1) & ~orn, C4, np.full(T.shape, 3))      # deux ornières creusées : le bord du haut à l'ombre, celui du bas au jour
            v, e = (t(q) for q in SO.cel(33, 17, .8, True)); st = lisse(m & (np.abs(a-15) > 5) & (v > .9) & (e > 2.4)); s.fonce(m & (PL.glisse(st, 2)|PL.glisse(st, 1)) & ~st, .62); s.met(st, PAVE_, np.where(~PL.glisse(st, -2), 2, 3))      # quelques pierres prises dans le sol
            for r_, x, y in s.semis(30, 31, .4):      # l'herbe tient par touffes au milieu, là où personne ne marche, et au bord
                i, j = int(y), int(x)
                if 6 < x < s.w-6 and 14 < y < s.h-2 and m[i, j] and (a[i, j] < 7 or 23 < a[i, j] and E[i, j] > 4) and r_.random() < .62:
                    f_ = s.S[max(0, i-90):i+90, max(0, j-90):j+90]; f_ = f_[np.isin(f_, [SO.CODE[k] for k in ('herbe', 'prairie', 'bois', 'noire', 'mont', 'alpage', 'marais')])]; s.touffes = getattr(s, 'touffes', [])+[(round(x), round(y), r_.randint(0, 99), int(np.bincount(f_).argmax()) if len(f_) else SO.CODE['herbe'])]
            if gue.any():      # une mare se passe sur un ponton de planches, entre deux rondins
                k = np.floor(T/11).astype(int); s.fonce(PL.glisse(gue, 4) & ~gue, .55); s.met(gue, RONDIN, dallage(gue, np.where(E < 6, 500000+(W_ > 0)*7+np.floor(T/64).astype(int)*20, k+900), np.where(E < 6, 3, 2.), (.3, .8)))
            return
        s.fonce(O_(4), .62); d0, _ = V.bois(T, E*1.7, 3)
        if n == 2:
            v, e = (t(q) for q in SO.cel(33, 14, .82, True)); haut, bas = np.roll(e, -2, 0) < 2, np.roll(e, 2, 0) < 1.6; st = lisse(M & (v > -.62) & (e > 1.9) & (E > 9)); ton = np.where(v > .5, 3, np.where(v < -.2, 1, 2)); ton = np.where(bas, ton+1, np.where(haut, ton-1, ton)); s.fonce(M & (E > 6), .9); s.fonce(PL.glisse(st, 2) & M & ~st, .66); s.met(st, PAVE_, ton)
            L, l = 58, 9; b = np.floor(T/L).astype(int); f = T % L; e = E-.5+(H[b % 97, 6]-.5)*2.4; r = M & (e < l) & (f > 2) & ~croise; ton = np.array([0, 1, 2, 3, 3, 2, 1, 1, 0])[np.clip(e, 0, l-1).astype(int)]; s.fonce(M & (E < 11) & ~croise, .74); s.met(r, RONDIN, ton); p = M & (np.abs(f-L/2) < 3.4) & (E > l-2) & (E < l+5) & ~croise; s.met(p, RONDIN, np.where((np.abs(f-L/2) > 2.4) | (E > l+4) | (E < l-1), 0, np.where(E < l+2, 4, 2)))
            return
        rang = rangs_(W_+4000, T, 14, 21, 5); s.met(M & (E > 6), PAVE_, dallage(M & (E > 6), rang, np.full(T.shape, 2.), (.16, .93)))      # des rangs de pierres taillées, en travers
        v, e = (t(q) for q in SO.cel(38, 15, .9, True)); s.met(M & croise, PAVE_, np.where(e < 1.7, 1, np.where(v > .5, 3, 2)))
        L, l = 88, 9; f = T % L; m = M & (E < l) & ~croise; prof = np.array([0, 3, 4, 3, 3, 2, 2, 1, 0])[np.clip(E, 0, l-1).astype(int)]; s.met(m, V.CHENE, np.where((f < 1) & (prof > 0), 0, prof)); fer = m & ((f < 7) | (f > L-6)) & (T > .5); s.met(fer, V.FER, np.where((E < 1) | (E > l-1), 0, np.where((f >= 6) & (f < 7) | (f < L-5) & (f > L-6), 0, np.where(np.abs(np.where(f < 7, f, f-L)) > 3.6, np.where(np.abs(E-4) < 1, 3, 1), 1))))
    # ─── les parois ───
    def bords(s):
        """tous les bords d'étage de ce coin : (x, y) à l'écran, vers où c'est plus bas (nx, ny), la hauteur en pixels, la matière, l'étage"""
        C = s.C; q = lambda m, x, y: m[min(s.h-1, max(0, int(y))), min(s.w-1, max(0, int(x)))]
        for nom, n, h, mat, mer, p in PL.ETAGES:
            P = p if mat == 'taille' else PL.lisse(p, True); P = PL.echantillon(P+P[:1], 4/U); a = sum(x0*y1-x1*y0 for (x0, y0), (x1, y1) in zip(P, P[1:])); sens = (1 if a > 0 else -1)*(1 if h > 0 else -1); run = []; N_ = len(P)
            for i in range(N_):
                x, y = s.P(*P[i]); ok = -60 < x < s.w+60 and -abs(h)*U-60 < y < s.h+60; nx = ny = 0.; H_ = 0.
                if ok:
                    (x0, y0), (x1, y1) = P[max(0, i-3)], P[min(N_-1, i+3)]; l = math.hypot(x1-x0, y1-y0) or 1; nx, ny = (y1-y0)/l*sens, -(x1-x0)/l*sens; H_ = abs(h)*U*float(PL.fondu(nom, P[i][0]))
                    ok = H_ > 9 and 0 <= x < s.w and 0 <= y < s.h and (q(C.niv, x+nx*16, y+ny*16) < q(C.niv, x-nx*14, y-ny*14)) and not q(C.riv|C.lac, x, y) and not q(C.filet, x, y) and (q(C.niv, x+nx*16, y+ny*16) > -5 or mer)
                    ok = ok and not any((x-a)**2+(y-b_)**2 < (k['demi']*U+(6 if ny > .3 else 2))**2 for k in s.pas_ici() for a, b_ in k['px'])
                if ok: run.append((x, y, nx, ny, H_))
                elif run: yield run, mat, nom; run = []
            if run: yield run, mat, nom
    def pas_ici(s):
        if not hasattr(s, 'pas_'):
            s.pas_ = []
            for q in PL.PASSAGES:
                px = [s.P(*a) for a in q['pts']]
                if any(-200 < a < s.w+200 and -200 < b < s.h+200 for a, b in px): s.pas_.append(dict(q, px=px))
        return s.pas_
    def ombres(s):
        C = s.C
        for nom, n, h, mat, mer, p in PL.ETAGES:
            Q = C.net(p, lis=mat != 'taille') & C.terre
            if not Q.any(): continue
            H = (Q & (C.niv >= n)) if h > 0 else ~Q; o = np.zeros_like(Q); l = int(abs(h)*U*.5)
            for k in range(2, l, 2): o |= PL.glisse(H, int(k*.4), -k)
            o = lisse(o, 2) & ~H & C.terre & (C.niv < n if h > 0 else Q); s.fonce(o, .7)
    def parois(s):
        s.ombres()
        F, fonds, avant = [], [], s.im.copy(); LEV = {}; s.maconne = np.zeros((s.h, s.w), bool)
        for run, mat, nom in s.bords():
            if mat == 'taille': s.terrasse(run); continue
            lev = LEV.setdefault(nom, np.zeros((s.h, s.w), bool))
            fonds.append([(x, y, H_, mat) for x, y, nx, ny, H_ in run if ny > .12])
            r = random.Random(int(run[0][0]+s.gx)//50*7+int(run[0][1]+s.gy)//50*13); u, but = 0., 0.
            for i, (x, y, nx, ny, H_) in enumerate(run):
                u += math.hypot(x-run[i-1][0], y-run[i-1][1]) if i else 0
                if u < but: continue
                g = (int(x+s.gx)*31+int(y+s.gy)*17) % 9973
                if ny > -.2:      # on voit la face : de grands blocs, l'un devant l'autre
                    face = min(1, max(0, ny)*1.4); w = r.choice((44, 52, 60, 70))*(.7+.3*face)*(.8 if mat != 'roche' else 1); w = min(w, H_*1.1+22); w, h, p = int(w)//6*6, max(8, int(H_*r.uniform(.93, 1.04))//4*4), 22; but = u+w*.62/max(ny, .66); X_, Y_ = x+nx*w*(.3 if abs(nx) > .8 else -.1), y+h-2; F.append((Y_, X_, w, p, h, g % 40, mat))
                    if r.random() < .5 and H_ > 26: w2 = r.choice((18, 24, 30, 36)); h2 = max(8, int(h*r.uniform(.18, .5))//4*4); F.append((Y_+r.randint(5, 9), X_+nx*12+r.randint(-14, 14), w2, 12, h2, g % 23, mat))
                    for k in range(-w//2-34, w//2+34):
                        a, b = int(X_+k), int(y)
                        if 0 <= a < s.w: lev[max(0, b-84):max(0, b+int(H_)), a] = True      # la roche d'un bord ne couvre jamais le sol du haut
                else:
                    w = r.choice((18, 24, 30, 38, 46) if abs(nx) > .8 else (16, 20, 26, 32)); but = u+w*(.5 if abs(nx) > .8 else .72)+(r.choice((0, 0, 0, 26, 44)) if abs(nx) > .8 and ny <= .1 else 0); dec_ = r.randint(-9, 9) if abs(nx) > .8 else 0; x += dec_; h = r.choice((8, 12, 12, 16)) if ny < -.2 else max(12, int(H_*(.3+max(0, ny)*1.2)*r.uniform(.8, 1.1))//4*4); F.append((y+4+h*.4*(ny > -.2), x-nx*5, w, 12, h, g % 31, mat))      # le bord, vu d'en haut : une rangée de pierres
        im = Image.fromarray(s.im); d = ImageDraw.Draw(im); T3 = {'roche': R_.ROC, 'terre': TERRE_, 'sable': SABLE_}
        for q in fonds:      # d'abord la paroi d'un seul tenant, à l'ombre : entre deux blocs on voit de la roche, jamais le sol
            for (x0, y0, h0, mat), (x1, y1, h1, _) in zip(q, q[1:]): d.polygon([(x0, y0-2), (x1, y1-2), (x1, y1+h1-5), (x0, y0+h0-5)], fill=T3[mat][0][:3]+(255,))
        for Y_, X_, w, p, h, g, mat in sorted(F):
            if X_ < -80 or X_ > s.w+80 or Y_ < -40 or Y_-h > s.h+40: continue
            i, cx, cy = bloc_(w, p, h, g, mat, .25 if mat == 'terre' and h > 16 else .12 if g % 3 == 0 else 0); o = Image.new('RGBA', im.size) if 0 else None; R_.ombre(im, X_-5, Y_+1, round(w*1.1), 10); x, y = round(X_-cx), round(Y_-cy); im.alpha_composite(i, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
        avant = s.im; s.im = np.array(im); s.F = F; v = (s.C.route[1]|s.C.route[2]|s.C.route[3]) & PL.elargi(s.C.passe, 30); s.im[v] = avant[v]; bati = (s.im != avant).any(-1)
        # l'herbe du dessus déborde sur la pierre, en brins ; dessous, son ombre
        C = s.C
        al = s.tuile(SO.bru(61, 21))*3; o_ = np.arange(s.gx, s.gx+s.w); br = np.random.RandomState(4).randint(0, 97, 97)[(o_//5) % 97]; al = al+np.array([0, 2, 4, 3, 1])[o_ % 5][None, :]*(.5+(br % 3)*.4)[None, :]
        k = np.clip(6+al, 2, 13).astype(int); garde = np.zeros((s.h, s.w), bool)
        for nom, n, h, mat, mer, p in PL.ETAGES:      # étage par étage : le sol du haut d'une falaise est aussi le sol du bas d'une autre
            if nom not in LEV: continue
            Q = C.net(p); dedans = haut = (Q & (C.niv >= n)) if h > 0 else (~Q & (C.niv > n) & PL.elargi(Q, 40))
            dents = np.array([1, 3, 2, 4, 2, 1, 3, 2])[((np.arange(s.gy, s.gy+s.h)//3) % 97 * 7) % 8][:, None]; net = haut.copy()
            for t in range(1, 5): net &= PL.glisse(haut, 0, t) & PL.glisse(haut, 0, -t) | (dents < t)      # sur les côtés aussi, le bord de l'herbe est en dents
            for t in range(1, 14): dedans = dedans & PL.glisse(haut, -t); garde |= dedans & (k == t) & net & LEV[nom]
        garde &= s.vert & bati; s.im[garde] = avant[garde]; bord = PL.glisse(garde, 1) & ~garde & bati; s.im[bord, :3] = (avant[PL.glisse(bord, -1) & garde][:0] if 0 else (s.im[bord, :3]*.45)).astype(np.uint8); b2 = PL.glisse(garde, 2) & ~garde & ~bord & bati; s.fonce(b2, .7); cote = (PL.glisse(garde, 0, 1) | PL.glisse(garde, 0, -1)) & ~garde & ~bord & bati; s.fonce(cote, .45)
        cl = garde & ~PL.glisse(garde, -1); s.im[cl, :3] = np.minimum(255, avant[cl, :3]*1.35).astype(np.uint8); s.cascades()
    def terrasse(s, run):
        """une terrasse maçonnée : la pierre taillée, des contreforts, un couronnement clair"""
        cote = [(q[0], q[1]) for q in run if q[3] <= .3]
        if len(cote) > 3:      # les autres bords : une margelle, vue d'en haut
            avant = s.im; im = Image.fromarray(s.im); d = ImageDraw.Draw(im); bouts = [[cote[0]]]; [bouts[-1].append(b) if math.dist(a, b) < 14 else bouts.append([b]) for a, b in zip(cote, cote[1:])]
            for b in bouts:
                if len(b) > 1: d.line(b, fill=N, width=13); d.line(b, fill=TAILLE[3], width=11); d.line([(x-3, y+1) for x, y in b], fill=TAILLE[2], width=4); [d.line((x-5, y, x+5, y) if abs(b[-1][1]-b[0][1]) > abs(b[-1][0]-b[0][0]) else (x, y-5, x, y+5), fill=TAILLE[1]) for x, y in b[::6]]
            s.im = np.array(im); s.maconne |= (s.im != avant).any(-1)
        X_ = [q for q in run if q[3] > .3]
        if not X_: return
        col = {}; [col.__setitem__(int(x), (y, h)) for x, y, _, _, h in X_]; a, b = max(0, min(col)), min(s.w-1, max(col)); Xs = np.arange(a, b+1); K = sorted(col); y = np.interp(Xs, K, [col[k][0] for k in K]); h = np.interp(Xs, K, [col[k][1] for k in K])
        Y = np.arange(s.h)[:, None]; z = y[None, :]+h[None, :]-Y; m = (z >= 0) & (Y >= y[None, :]-5); contre = ((Xs+s.gx) % 150 < 22)[None, :]; d, creux = V.maconnerie(np.broadcast_to(Xs+s.gx, z.shape), z+(contre*4), 7, 11, 23, 1); ton = np.where(creux, 0, 1+(z > h*.35)+np.clip(d, -1, 1)+contre*1); ton = np.where(z < 5, np.minimum(ton, 1), ton)
        cour = z > h[None, :]-4; ton = np.where(cour, np.where((Xs+s.gx)[None, :] % 26 == 0, 1, 4), ton); ton = np.where((z > h[None, :]-6) & ~cour, 0, ton); q = np.zeros((s.h, s.w), bool); q[:, a:b+1] = m; t2 = np.zeros((s.h, s.w), int); t2[:, a:b+1] = ton; s.maconne |= q; s.fonce(PL.glisse(q, 7) & ~q & ~s.eau, .6); s.met(q, TAILLE, t2)
    def cascades(s):
        """l'eau tombe en lames : chacune a son ton et sa largeur, un filet clair d'un côté ; une lèvre brillante en haut, des coussins d'écume au pied"""
        m = PL.elargi(s.C.chute, 1) & (s.C.riv|s.C.filet)
        if not m.any(): return
        r = np.random.RandomState(5); bords = np.cumsum(r.choice((4, 5, 6, 7, 9), 1200)); X, Y = np.meshgrid(np.arange(s.w)+s.gx, np.arange(s.h)+s.gy); k = np.searchsorted(bords, X % 6000, side='right'); pas_ = X % 6000-np.where(k > 0, bords[np.maximum(k-1, 0)], 0); H = V.hasard(12); a, b = H[k % 97, 4], H[k % 97, 11]; ton = np.where(a < .3, 3, np.where(a > .7, 5, 4)); ton = np.where(pas_ == 0, np.maximum(2, ton-1), ton)
        l = 26+(b*30).astype(int); u = (Y-(a*300).astype(int)) % l; ton = np.where((u < l*.42) & (pas_ > 1) & (pas_ < 4), np.minimum(ton+1, 6), ton); s.met(m, EAU7, ton); haut = m & ~PL.glisse(m, 4); s.met(haut, EAU7, np.full(m.shape, 5)); s.met(haut & ~PL.glisse(m, 2), EAU7, np.full(m.shape, 6)); bas = m & ~PL.glisse(m, -1); ys, xs = np.nonzero(bas); pied = {}; [pied.__setitem__(x, max(y, pied.get(x, 0))) for x, y in zip(xs, ys)]; pied = {x: y for x, y in pied.items() if y >= max(pied.get(x+k, 0) for k in range(-24, 25))-9}; xs, ys = np.array(sorted(pied)), np.array([pied[x] for x in sorted(pied)]); o = np.arange(len(xs)); q = random.Random(3); im = Image.fromarray(s.im); d = ImageDraw.Draw(im); L = []
        for x, y in zip(xs[o], ys[o]):
            if not L or x-L[-1][0] > 8: L.append((x, y, q.choice((6, 7, 8, 9)), q.randint(-2, 3)))
        for c, dy, dr in ((EAU7[4], 4, 2), (EAU7[5], 1, 0), (EAU7[6], -2, -3)): [d.ellipse((x-(z+dr), y+e+dy-(z+dr)*.7, x+(z+dr), y+e+dy+(z+dr)*.7), fill=c) for x, y, z, e in L]
        for x, y, z, e in L[::3]: l = q.randint(9, 18); a, b = x+q.randint(-9, 9), y+q.randint(17, 30); s.eau[min(s.h-1, b), min(s.w-1, max(0, a))] and s.eau[min(s.h-1, b), min(s.w-1, max(0, a+l))] and d.line((a, b, a+l, b), fill=EAU7[4])
        s.im = np.array(im)
    # ─── monter ───
    def monte(s, q):
        """un passage : des marches (de pierre, ou de rondins dans la terre) ou une pente (la route, en longues marches basses), tenues de chaque côté"""
        px = [s.P(*a) for a in q['pts']]; D = q['demi']*U
        if not any(-D < a < s.w+D and -D < b < s.h+D for a, b in px): return
        P = PL.echantillon(PL.lisse(q['pts']) if len(q['pts']) > 2 else q['pts'], .02); d, T, W_ = s.suivre(P, D); fin = sum(math.dist(a, b) for a, b in zip(P, P[1:]))*U; M = (d < D) & (T > .01) & (T < fin-.01); E = D-d; (a, b), (c, e) = P[0], P[-1]; l = math.dist(P[0], P[-1]) or 1; uy = (e-b)/l
        bois_ = any(k[3] in ('terre', 'sable') for k in PL.ETAGES if k[0] in q['sur']); H = V.hasard(23); t = s.tuile
        if q['pente']: pas = 27; s.route(q['cl'], T, W_, E, np.zeros_like(M), M & ~s.eau | M)
        else: pas = 10 if not bois_ else 17
        k = np.floor(T/pas).astype(int); f = T-k*pas; chute = 2+3.4*max(0., uy) if not q['pente'] else 2+3*max(0., uy); nez = 2 if not bois_ else 0
        if not q['pente'] and not bois_: d_, creux = V.maconnerie(W_+400+k*7, np.full(T.shape, 3.), 5, 9, 27, 1); ton = np.where((np.floor(W_+400+H[k % 97, 3]*27).astype(int) % 27) == 0, 1, np.where(H[k % 97, (np.floor((W_+400+H[k % 97, 3]*27)/27).astype(int)) % 97] < .25, 2, 3)); ton = np.where(f > pas-chute, 0+(f < pas-1), np.where(f > pas-chute-nez, 4, ton)); s.met(M, TAILLE if any(k[3] == 'taille' for k in PL.ETAGES if k[0] in q['sur']) else PAVE_, ton)
        elif not q['pente']: s.met(M, SO.T4['chemin'], np.where(f < 3, 1, 2)); e_ = f-(pas-7); r = M & (e_ >= 0) & (E > 3); s.met(M & (E <= 3), SO.T4['chemin'], np.full(T.shape, 1)); s.met(r, RONDIN, np.where(E < 4, 0, np.array([0, 3, 4, 3, 2, 1, 0])[np.clip(e_, 0, 6).astype(int)])); q_ = M & (np.abs(E-13) < 2.6) & (e_ >= 3) | M & (np.abs(E-13) < 2.6) & (f < 5); s.met(q_, RONDIN, np.where((np.abs(E-13) > 1.6) | (f >= 4) & (f < 5), 0, 3))
        else: g = 10 if q['cl'] == 3 else 12; dc = (H[(np.floor(W_/24).astype(int)+k*5) % 97, 8]*4).astype(int); e_ = f+dc-pas; s.fonce(M & (e_ > -chute) & (e_ <= 0) & (E > g), .5); m = M & (e_ > -chute-7) & (e_ <= -chute) & (E > g); j = np.floor(W_+dc*9).astype(int) % 24 == 0; s.met(m, PAVE_, np.where(j, 1, np.where(e_ > -chute-2, 4, 3)))
        # les côtés : de gros blocs taillés, du haut jusqu'en bas
        for cote in (-1, 1):
            v = 0.; bon = 0.
            for (a, b), (c, e) in zip(P, P[1:]):
                l = math.dist((a, b), (c, e))*U or 1e-6; v += l
                if v < bon: continue
                x, y = s.P(a, b)
                if 0 <= x < s.w and 0 <= y < s.h and s.tab[int(y), int(x)]: continue
                nx, ny = -(e-b)*U/l*cote, (c-a)*U/l*cote; z = 9 if q['cl'] == 1 else 13; bon = v+(13 if q['cl'] == 1 else 17); X_, Y_ = x+nx*(D+3), y+ny*(D+3)+5
                def f_(I, X_=X_, Y_=Y_, g=int(v)): i, cx, cy = bloc_(16 if q['cl'] == 1 else 22, 12, z+(g % 3)*2, 50+g % 11, 'roche'); R_.ombre(I, X_-3, Y_+1, 18, 7); I.alpha_composite(i, (max(0, round(X_-cx)), max(0, round(Y_-cy))), (max(0, -round(X_-cx)), max(0, -round(Y_-cy)))) if -30 < X_ < s.w+30 and -20 < Y_ < s.h+40 else None
                s.mets(Y_, f_)
    def masse(s, x0, y0, x1, y1): from masse import Masse; return Masse(max(0, x0), max(0, y0), min(s.w, x1), min(s.h, y1))
    def pose(s, m):
        """une maçonnerie dans le paysage : son ombre au sol, puis elle, tranche par tranche, à sa profondeur : on passe devant, derrière, et sous une porte"""
        if m.w < 4 or m.h < 4 or not any(l[0].any() for l in m.L): return
        im, prof, sol = m.rend(); f = np.zeros((s.h, s.w), bool); f[m.y:m.y+m.h, m.x:m.x+m.w] = sol; s.fonce(f, .62); a = np.array(im); k = np.where(a[..., 3] > 0, prof.astype(int)//6, -1)
        for b in np.unique(k[k >= 0]):
            ys, xs = np.nonzero(k == b); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; t = a[y0:y1, x0:x1].copy(); t[k[y0:y1, x0:x1] != b] = 0; t = Image.fromarray(t); s.mets(b*6+5, lambda I, t=t, q=(m.x+int(x0), m.y+int(y0)): I.alpha_composite(t, q))
    def remparts(s):
        import remparts as RP
        for nom, P, portes, arches in PL.MURS:
            p = [s.P(*a) for a in P]; X, Y = zip(*p); a, b, c, d = min(X)-90, min(Y)-240, max(X)+90, max(Y)+110
            if a > s.w or b > s.h or c < 0 or d < 0: continue
            st = {'la place forte': 'plaines', 'la ville des montagnes': 'montagnes', 'le port': 'port'}.get(nom, 'hors'); m = s.masse(a, b, c, d); large = lambda q: max([PL.DEMI[n]*U+1 for n, _, L in PL.R if any(math.dist(q, z) < .25 for z in PL.echantillon(L, .2))] or [46])
            RP.rempart(m, p, st, st, [(*s.P(*q), large(q)) for q in portes], libre=(P[0] != P[-1],)*2, arches=[(*s.P(*q), 58) for q in arches]); s.pose(m)
    def geo(s):
        """où est chaque pont de ce coin : son milieu, son sens, sa longueur (toute l'eau qu'il passe), sa demi-largeur"""
        s.tab, s.abord, s.lesponts = np.zeros((s.h, s.w), bool), np.zeros((s.h, s.w), bool), []; Yy, Xx = np.mgrid[:s.h, :s.w]
        for x, y, l, p, k, nom in PL.PONTS:
            X, Y = s.P(x, y)
            if not (-400 < X < s.w+400 and -400 < Y < s.h+400): continue
            ux, uy = {'h': (1, 0), 'p': (1, 0), 'v': (0, 1), 'd': (.8, .6), 'a': (.87, -.5)}[k]
            if k in 'dap':      # le sens de la route qui y passe
                L = min((PL.echantillon(PL.lisse(q), .05) for _, _, q in PL.R), key=lambda L: min(math.dist((x, y), a) for a in L)); i = min(range(len(L)), key=lambda i: math.dist((x, y), L[i])); a, b = L[max(0, i-9)], L[min(len(L)-1, i+9)]; d = math.dist(a, b); ux, uy = (b[0]-a[0])/d, (b[1]-a[1])/d
                if ux < 0: ux, uy = -ux, -uy
            r_ = min((min(math.dist((x, y), a) for a in PL.echantillon(q, .1)), -n) for n, _, q in PL.R); D = PL.DEMI[-r_[1]]*U; hw = max(p*U/2, D+(14 if k != 'p' else 4)); E = s.C.lac|s.C.riv|~s.C.terre; dans = [t for t in range(-420, 421, 4) if 0 <= int(X+t*ux) < s.w and 0 <= int(Y+t*uy) < s.h and E[int(Y+t*uy), int(X+t*ux)]]; dans = [t for t in dans if abs(t) < l*U*.5+110]
            if dans: c = (min(dans)+max(dans))/2; X, Y, long = X+c*ux, Y+c*uy, max(max(dans)-min(dans)+(64 if k != 'p' else 30), l*U*.75)
            else: long = l*U
            T, W = np.abs((Xx-X)*ux+(Yy-Y)*uy)-long/2, np.abs(-(Xx-X)*uy+(Yy-Y)*ux); s.tab |= (T < 0) & (W < hw)
            if k not in 'pa': v = s.tuile(SO.cel(38, 19, .85)); s.abord |= (T > -20) & (T+v*9 < 58) & (W-v*9 < hw-14-(np.clip(T, 0, 70)/70)**1.5*(hw-D-4))
            s.lesponts.append((nom, k, X, Y, ux, uy, long, hw))
    def met_ponts(s):
        import ponts as PO
        for nom, k, X, Y, ux, uy, long, hw in s.lesponts:
            m = s.masse(X-abs(ux)*long/2-abs(uy)*hw-90, Y-abs(uy)*long/2-abs(ux)*hw-190, X+abs(ux)*long/2+abs(uy)*hw+90, Y+abs(uy)*long/2+abs(ux)*hw+60)
            if m.w > 9 and m.h > 9: [s.mets(b+7, lambda I, a=a, b=b, z=z: feu(I, a, b-z)) for a, b, z in PO.pont(m, nom, X, Y, ux, uy, long, hw, s.eau)]; s.pose(m)
    # ─── ce qui pousse ───
    def libre(s):
        """ce qui est pris : les routes, l'eau, les murs, les ponts, les bâtiments (leur place au plus grand stade)"""
        C = s.C; e = PL.elargi; M = e(C.route[2]|C.route[3]|s.cours|C.quai|s.tab|C.passe, 26)|e(C.route[1], 22)|e(s.eau, 10); lev = C.net(*PL.CHAMPS)|C.net(PL.CARRIERE); bat = np.zeros((s.h, s.w), bool)
        for q in PL.B: a, b, c, d = PL.emprise(q, .2); (x0, y0), (x1, y1) = s.P(a, b), s.P(c, d+.25); bat[max(0, int(y0)):max(0, int(y1)), max(0, int(x0)):max(0, int(x1))] = True
        mur = np.zeros((s.h, s.w), bool)
        for _, p, _, _ in PL.MURS: mur |= C.trait(p, .42, False)
        return ~(M|lev|bat|mur|e(mur, 20)|PL.glisse(mur, -100)), bat|mur
    def semis(s, pas, g, dec=.42):
        """une grille calée sur l'île entière, avec son hasard : deux vues voisines plantent les mêmes arbres"""
        for j in range(math.floor(s.gy/pas)-1, math.ceil((s.gy+s.h)/pas)+2):
            for i in range(math.floor(s.gx/pas)-1, math.ceil((s.gx+s.w)/pas)+2): r = random.Random(i*92821+j*689287+g); yield r, (i+.5+r.uniform(-dec, dec))*pas-s.gx, (j+.5+r.uniform(-dec, dec))*pas-s.gy
    def pousse(s):
        C = s.C; ok, dur = s.libre(); s.arbres_ = []; h, w = s.h, s.w; at = lambda m, x, y: bool(0 <= x < w and 0 <= y < h and m[int(y), int(x)]); bois = {k: C.doux(p, r=1.5) for k, _, p in PL.FORETS}; face = PL.elargi(s.maconne, 7)
        if hasattr(s, 'F'):
            for Y_, X_, l, p, H_, g, mat in s.F: face[max(0, int(Y_-H_-6)):max(0, int(Y_+8)), max(0, int(X_-l/2)):max(0, int(X_+l/2))] = True
        s.masse_roche(face, dur); roche = PL.elargi(C.mont, 8); trou = PL.bruit(C.X, C.Y, 2.1, 51); pont = PL.elargi(s.tab, 66)
        L = {'nord': ('2A', '2B', '2C', '2A', '2E', '2D', '2A', '1a', '2B', '2C', '1d', '4A'), 'bois': ('1a', '1d', '1a', '1e', '1C', '2A', '1d'), 'chenes': ('1a', '1d', '1e', '1a', '1B', '1C'), 'noire': ('8A', '8B', '8A', '8E', '8C', '8D', '8B', '2B'), 'pre': ('1C', '1a', '6C', '2E'), 'alpe': ('2E', '2B', '3F', '2C')}
        def met(code, x, y): s.arbres_.append((x, y)); s.image(arbre_(code), round(x), round(y), A.CX, A.SOL)
        for r, x, y in s.semis(74, 5):      # la forêt : pleine au milieu, puis de plus en plus claire, et des arbres seuls tout autour
            if not at(ok, x, y) or at(face, x, y) or at(roche, x, y): continue
            k, v = max(((k, m[int(y), int(x)]) for k, m in bois.items()), key=lambda q: q[1]); haut = C.mont[int(y), int(x)] or C.Y[int(y), int(x)] < 26; u = r.random(); dens = np.clip((v-.3)*1.75, 0, .84)*((.34 if trou[int(y), int(x)] > .66 else 1) if k != 'noire' else (.5 if trou[int(y), int(x)] > .72 else 1)); dens = max(dens, .05 if v < .1 else .1)
            if u > dens or any((x-a)**2+((y-b)*1.25)**2 < (50 if k == 'noire' else 56)**2 or abs(x-a) < 17 and abs(y-b) < 96 for a, b in s.arbres_[-120:]) or at(pont, x, y): continue
            z = 'alpe' if v < .16 and haut else 'pre' if v < .16 else k; l = L[z]
            if .16 <= v < .5 and r.random() < .55: l = ('2E', '1C', '2E') if z in ('nord', 'noire') else ('1C', '1C', '2E')      # au bord : les jeunes
            met(r.choice(l), x, y)
        sombre = np.max([m for m in bois.values()], 0)
        for r, x, y in s.semis(40, 6):      # le sous-bois, puis la prairie
            if not (24 < x < w-24 and 40 < y < h-24) or not at(ok, x, y) or at(face, x, y) or at(roche, x, y) or any(abs(x-a) < 13 and -4 < y-b < 10 for a, b in s.arbres_): continue
            v = sombre[int(y), int(x)]; k = max(bois, key=lambda q: bois[q][int(y), int(x)]); u = r.random(); g = r.randint(0, 40); X, Y = round(x), round(y); d = s.S[int(y), int(x)]
            if d in (SO.CODE['sable'], SO.CODE['pave'], SO.CODE['chemin']): continue
            if v > .28:
                bord = v < .55
                if u < (.2 if bord else .1): s.bat('buisson', X, Y, 1, 'hors', 1 if k == 'noire' else 0)
                elif u < .34: s.mets(Y, lambda I, X=X, Y=Y, g=g: CU.fougere(I, X, Y, g))
                elif u < .4: s.mets(Y, lambda I, X=X, Y=Y, g=g: CU.champignon(I, X, Y, g % 3))
                elif u < .44: s.mets(Y, lambda I, X=X, Y=Y, g=g: poser(I, *bloc_((14, 18, 24)[g % 3], 10, (6, 9, 12)[g % 3], g, 'roche', .5), X, Y))
                elif u < .62: s.mets(Y, lambda I, X=X, Y=Y, g=g, d=d: herbe(I, X, Y, g, d))
            else:
                if u < .3: s.mets(Y, lambda I, X=X, Y=Y, g=g, d=d: herbe(I, X, Y, g, d))
                elif u < .315: s.fleurs(X, Y, r.randint(3, 6), g, r.choice((('coquelicot', 'bleuet'), ('bleuet',), ('coquelicot',))))
                elif u < .33: s.mets(Y, lambda I, X=X, Y=Y, g=g: poser(I, *bloc_((12, 16, 22)[g % 3], 10, (5, 8, 11)[g % 3], g, 'roche', .2), X, Y))
                elif u < .345 and not at(dur, x, y): s.bat('buisson', X, Y, 1, 'hors', 2 if haut_(s, x, y) else 0)
        rive = PL.elargi(s.eau, 12) & ~s.eau & ~PL.elargi(C.toutes|s.tab|C.quai|s.cours, 14) & ~face & (s.S != SO.CODE['sable']) & ~PL.elargi(C.chute, 34)
        for r, x, y in s.semis(26, 8):      # les roseaux, par bouquets
            if at(rive, x, y) and PL.bruit(np.array([C.X[int(y), int(x)]]), np.array([C.Y[int(y), int(x)]]), .8, 77)[0] > .56: s.mets(y, lambda I, X=round(x), Y=round(y), g=r.randint(0, 99): roseau(I, X, Y, g))
        ec = [(s.C.ronce, 34, 1), (s.C.haie, 30, 0)]      # les ronces et les haies
        for m, pas, v in ec:
            for r, x, y in s.semis(pas, 9+v, .25):
                if at(m, x, y) and at(ok, x, y) and not at(face, x, y): s.bat('buisson', round(x), round(y+8), 1, 'hors', v)
        for r, x, y in s.semis(38, 12, .3):
            if at(s.C.roc, x, y) and at(ok, x, y) and not at(face, x, y): l = r.choice((26, 34, 42)); im = bloc_(l, 18, r.choice((16, 24, 32)), r.randint(0, 12), 'roche', .3); s.image(im[0], round(x), round(y), im[1], im[2])
    def masse_roche(s, face, dur):
        """les massifs : de grands blocs, jamais plus hauts que la roche qu'ils ont derrière eux, la neige sur les hauteurs, et des pins qui sortent de la pierre"""
        M = s.C.mont & ~PL.elargi(dur|s.tab, 20) & ~face
        if not M.any(): return
        from ile import loin_; N_, O_, E_ = loin_(M, 0, 1), loin_(M, 1, 1), loin_(M, 1, -1)
        creux = (PL.bruit(s.C.X, s.C.Y, 1.35, 77) > .66) & (N_ > 40); alt = lambda y: .5 if s.C.Y[int(y), 0] < 14 else 0
        dans = lambda m, x, y: 0 <= x < s.w and 0 <= y < s.h and m[int(y), int(x)]; cote = lambda x, y: min(O_[int(y), int(x)], E_[int(y), int(x)]); pris = []
        for r, x, y in s.semis(170, 19, .36):      # les pics : on les voit de loin, il y en a peu
            if not dans(M, x, y) or dans(creux, x, y): continue
            l, h = int(min(150, 2*cote(x, y)+30))//10*10, int(min(r.choice((150, 180, 210, 240)), N_[int(y), int(x)]*.8))//10*10
            if l < 90 or h < 100: continue
            g = r.randint(0, 5); s.image(*(q := pic(l, h, g, alt(y)))[:1], round(x), round(y), *q[1:]); pris.append((x, y, l))
        for pas, petit in ((58, 0), (34, 1)):
            for r, x, y in s.semis(pas, 20+petit, .3):
                if not dans(M, x, y) or dans(creux, x, y) or any(abs(x-a) < l*.42 and -26 < y-b < 8 for a, b, l in pris): continue
                n_, o_ = N_[int(y), int(x)], cote(x, y)
                if petit: l, h = 34, int(min(26, n_+10)); bon = n_ < 60 or o_ < 40
                else: l = int(min(r.choice((58, 76, 92, 108)), 2*o_+18)); h = min(r.choice((44, 60, 84, 112)), int(n_*.85)); bon = l > 44 and h > 30
                if not bon: continue
                g = r.randint(0, 5); l, h = l//10*10, max(14, h//10*10); i, cx, cy = gros(l, h, g, alt(y) if h > 40 else 0); s.image(i, round(x), round(y), cx, cy)
                if not petit and h > 40 and l > 70 and r.random() < .16: X, Y = round(x+r.randint(-l//7, l//7)), round(y); z = round(h+min(l, 60)*.3); s.mets(Y+.5, lambda I, X=X, Y=Y, z=z, k=r.choice(('3F', '2E', '3C', '2C')), g=g, n=alt(y): perche(I, k, X, Y-z, g, n))
        for r, x, y in s.semis(52, 23, .4):      # dans les creux
            if dans(M & creux, x, y) and r.random() < .7 and not any(abs(x-a) < 20 and abs(y-b) < 80 for a, b in s.arbres_[-40:]): s.arbres_.append((x, y)); s.image(arbre_(r.choice(('2E', '2B', '2C', '2A', '3F'))), round(x), round(y), A.CX, A.SOL)
    def qui(s, id_, x, y, vue='S', pas=None):
        """quelqu'un ; sur un pont, ses pieds sont sur le tablier"""
        import ponts as PO
        for nom, k, X, Y, ux, uy, L, hw in s.lesponts:
            t = ((x-X)*ux+(y-Y)*uy)/(L/2)
            if abs(t) <= 1 and abs(-(x-X)*uy+(y-Y)*ux) <= hw: z = round(PO.hauteur(nom, t)); return s.mets(y+5, lambda I: pose_(I, x, y-z, Q(id_), vue, pas))
        if 0 <= x < s.w and 0 <= y < s.h and s.C.quai[int(y), int(x)]: return s.mets(y+60, lambda I: pose_(I, x, y-11, Q(id_), vue, pas))
        return super().qui(id_, x, y, vue, pas)
    def garde_haut(s, i, x, y, vue, z):
        """quelqu'un debout sur un rempart ou une passerelle, à z pixels du sol"""
        s.mets(y+44, lambda I: pose_(I, round(x), round(y-z), Q(i), vue))
    def met_pontons(s):
        import ponts as PO
        R = []
        for a, b, c, d, r in PL.QUAIS: (x0, y0), (x1, y1) = s.P(min(a, c)-r, min(b, d)-r), s.P(max(a, c)+r, max(b, d)+r); R.append((x0, y0, x1, y1))
        R = [q for q in R if q[2] > 0 and q[0] < s.w and q[3] > 0 and q[1] < s.h]
        if R: m = s.masse(min(q[0] for q in R)-60, min(q[1] for q in R)-60, max(q[2] for q in R)+60, max(q[3] for q in R)+60); P = PO.ponton(m, R); s.pose(m)
        for k, (x, y, sens) in enumerate(PL.BARQUES):
            X, Y = s.P(x, y); ux, uy = PL.CAP[sens]
            if not (-80 < X < s.w+80 and -80 < Y < s.h+80): continue
            import barques as BA; im, ox, oy, (ax, ay) = BA.barque(sens, k % 3, 'port' if y > 55 else None); X, Y = round(X), round(Y); al = np.array(im)[..., 3] > 0
            if not (-40 < X < s.w+40 and -70 < Y < s.h+70) or X-ox >= s.w or X-ox+im.width <= 0 or Y-oy >= s.h or Y-oy+im.height <= 0: continue
            C = np.zeros((s.h, s.w), bool); H_ = im.height; a, b = X-ox, Y-oy; B = max(0, a), max(0, b), min(s.w, a+im.width), min(s.h, b+H_); C[B[1]:B[3], B[0]:B[2]] = al[B[1]-b:B[3]-b, B[0]-a:B[2]-a]; C[:max(0, Y-BA.L//2-14)] = False
            s.fonce(PL.glisse(PL.glisse(C, 5).T, -9).T & ~C & s.eau, .68); o = PL.elargi(C, 2) & ~PL.elargi(C, 1) & s.eau; o[:max(0, Y-BA.L//2+12)] = False; s.im[o, :3] = EAU7[4][:3]; s.image(im, X, Y, ox, oy); a, b, z = X+ax, Y+ay, 0
            if P: p = min(P, key=lambda q: math.dist(q, (a, b))); math.dist(p, (a, b)) < 90 and s.mets(max(p[1], Y)+70, lambda I, a=a, b=b, z=z, p=p: amarre_(I, (a, b-z), (p[0], p[1]-15)))
    def rend(s):
        im = Image.fromarray(s.im).copy(); [f(im) for _, _, f in sorted(s.L, key=lambda q: q[:2])]; x0, y0, x1, y1 = s.cadre; a, b = s.P(x0, y0); return im.crop((round(a), round(b), round(a)+round((x1-x0)*U), round(b)+round((y1-y0)*U)))
MEMO = {}
def arbre_(code):
    """les chênes ordinaires ('1a', '1d', '1e') : les mêmes que ceux qu'on coupe, sans l'entaille qui dit « à couper »"""
    if code not in MEMO: MEMO[code] = A.chene() if code == '1a' else A.pose(**A.COUPES[code.upper()]) if code.islower() else A.quel(code)
    return MEMO[code]
def haut_(s, x, y): return s.C.mont[int(y), int(x)] or s.C.Y[int(y), int(x)] < 26
@functools.lru_cache(None)
def gros(l, h, g, neige): W_, H_ = l+130, h+180; return R_.rocher([R_.bloc(0, -min(l, 60)*.35, l, min(l, 60)*.62, h, 900+g*7+l+h, .09, .87, irr=.75)], 900+g*7+l+h, neige=neige, mousse=0 if neige else .1, taille=(W_, H_, W_//2, H_-90), calme=True), W_//2, H_-90
@functools.lru_cache(None)
def pic(l, h, g, neige):
    """un pic : trois blocs serrés, celui du milieu bien plus haut"""
    W_, H_ = l+190, h+230; d = 56; k = 1 if g % 2 else -1; b = [R_.bloc(k*l*.06, -d*.5, l*.62, d*.7, h, 700+g, .2, .8, irr=.8), R_.bloc(-k*l*.3, -d*.3, l*.46, d*.6, h*.62, 710+g, .16, .84, irr=.8), R_.bloc(k*l*.32, -d*.22, l*.42, d*.55, h*.4, 720+g, .14, .84, irr=.8)]
    return R_.rocher(b, 700+g, neige=neige, mousse=0 if neige else .08, taille=(W_, H_, W_//2, H_-90), calme=True), W_//2, H_-90
def poser(I, i, cx, cy, x, y):
    B = (max(0, cx-x), max(0, cy-y), min(i.width, I.width-x+cx), min(i.height, I.height-y+cy))
    if B[2] > B[0] and B[3] > B[1]: I.alpha_composite(i, (max(0, x-cx), max(0, y-cy)), B)
def herbe(I, x, y, g, sol):
    """une touffe : quelques brins courbés, le pied à l'ombre, la pointe claire ; pas de trait noir, on marche dessus"""
    r = random.Random(g); T = SO.T4[next((k for k, c in SO.CODE.items() if c == sol and k in ('prairie', 'mont', 'bois', 'noire', 'marais', 'alpage')), 'herbe')]; H_ = [tuple(int(v) for v in np.clip(np.array(T[3][:3])*k, 0, 255))+(255,) for k in (.5, .8, 1.15, 1.55)]; px = I.load()
    for k in range(-3, 4):
        h = r.randint(5, 10)-abs(k)//2; c = k*.16
        for j in range(h):
            a, b = round(x+k*1.5+c*j), y-j
            if 0 <= a < I.width and 0 <= b < I.height: px[a, b] = H_[min(3, round(3*j/max(1, h-1)))] if j else H_[0]
def touffe(I, x, y, g, sol):
    """une touffe ronde qui a poussé dans la terre : un coussin sombre, des brins en éventail"""
    r = random.Random(g); T = SO.T4[SO.NOMS[sol]]; d = ImageDraw.Draw(I); c = [tuple(int(v) for v in np.clip(np.array(T[3][:3])*k, 0, 255))+(255,) for k in (.55, .85, 1.2)]; l = r.randint(5, 8); d.ellipse((x-l, y-2, x+l, y+2), fill=c[0])
    for k in range(-l+1, l, 2): h = r.randint(4, 8)-abs(k)//3; d.line((x+k, y, x+k+round(k*.35), y-h), fill=c[1 if k % 4 else 2])
def roseau(I, x, y, g):
    """trois à six tiges au bord de l'eau, quelques-unes avec leur massette"""
    r = random.Random(g); T = gam('2a3c14 4c6420 7a9434 a8c058'); d = ImageDraw.Draw(I)
    for k in range(r.randint(3, 6)):
        a = x+r.randint(-8, 8); h = r.randint(13, 24); c = r.uniform(-.12, .12); d.line((a, y, a+c*h, y-h), fill=T[1 if k % 2 else 2]); d.line((a+1, y, a+1+c*h, y-h+4), fill=T[0 if k % 2 else 1])
        if h > 19: b = round(a+c*h); d.rectangle((b-1, y-h-2, b+1, y-h+4), fill=(0, 0, 0, 255)); d.line((b, y-h-1, b, y-h+3), fill=(138, 82, 32, 255))
def perche(I, code, x, y, g, neige=0):
    """un pin debout sur un rocher : ses pieds dans un coussin d'herbe"""
    M_ = SO.T4['alpage'] if not neige else gam('5c7ca8 94b8d4 d4e8f8 f4fcff'); d = ImageDraw.Draw(I); l = 17+g % 5; d.ellipse((x-l-1, y-6, x+l+1, y+8), fill=(*M_[0][:3], 255)); d.ellipse((x-l, y-6, x+l, y+6), fill=(*M_[2][:3], 255)); d.ellipse((x-l+5, y-5, x+l-1, y+2), fill=(*M_[3][:3], 255)); im = arbre_(code); a = np.array(im); a[(a[..., 3] > 0) & (a[..., 3] < 255)] = 0; poser(I, Image.fromarray(a), A.CX, A.SOL, x, y+2)
def amarre_(I, a, b):
    """une amarre : une corde qui pend un peu, du taquet de la proue au pieu ; deux pixels de chanvre, un trait autour"""
    n = max(2, round(max(abs(a[0]-b[0]), abs(a[1]-b[1])))); L = [(round(a[0]+(b[0]-a[0])*k/n), round(a[1]+(b[1]-a[1])*k/n+7*(1-(2*k/n-1)**2))) for k in range(n+1)]; px = I.load(); W_, H_ = I.size
    def p(x, y, c): 0 <= x < W_ and 0 <= y < H_ and px.__setitem__((x, y), c)
    [p(x+i, y+j, (*N[:3], 255)) for x, y in L for i in (-1, 0, 1, 2) for j in (-1, 0, 1, 2) if (i, j) not in ((-1, -1), (2, 2), (-1, 2), (2, -1))]; [p(x+i, y+j, (216, 188, 128, 255) if j or i else (240, 220, 172, 255)) for x, y in L for i in (0, 1) for j in (0, 1)]
def feu(I, x, y):
    """une flamme de braise dans une vasque"""
    d = ImageDraw.Draw(I); x, y = round(x), round(y); F_ = gam('8c2c08 d86414 f8a828 ffe27a')
    for k, (l, h) in enumerate(((7, 15), (5, 11), (3, 7), (1, 3))): d.polygon([(x-l, y), (x-l+1, y-h*.45), (x-1, y-h), (x+1, y-h*.72), (x+l-1, y-h*.5), (x+l, y)], fill=F_[k])
def haut_mur(k): import remparts as RP; return {'M': RP.HM-2, 'P': RP.HP-2}.get(k) or int(k)
def D_(E, W_): return E+np.abs(W_)
def lieu(x0, y0, x1, y1, gens=()):
    """un coin de l'île, tout ce que le plan y met (sans ses bâtiments) ; gens : (qui, x, y, vue), pour l'échelle"""
    c = Coin(x0, y0, x1, y1); [c.qui(i, *map(round, c.P(float(x), float(y))), vue, int(p[0]) if p and p[0] not in ('', None) else None) if len(p) < 2 else c.garde_haut(i, *c.P(float(x), float(y)), vue, haut_mur(p[1])) for i, x, y, vue, *p in gens]; c.remparts(); c.met_ponts(); c.met_pontons(); c.pousse(); return c
if __name__ == '__main__':
    import time; t0 = time.time(); v = _v[1:]; c = lieu(*map(float, v[1:5]), [q.split(':') for q in v[6:]]); t1 = time.time(); a = c.rend().convert('RGB'); e = float(v[5]) if len(v) > 5 else 1; (a if e == 1 else a.resize((round(a.width*e), round(a.height*e)), 0 if e > 1 else Image.BOX)).save(v[0]); print(a.size, round(t1-t0, 1), round(time.time()-t1, 1))
