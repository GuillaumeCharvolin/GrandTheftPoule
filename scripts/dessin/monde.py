"""La nouvelle île à sa vraie taille (1 unité du plan = 160 px, un homme fait 28 px), peinte d'après le plan (`plan.py`) : rien n'est dessiné par morceau de carte, tout est une règle.
Le sol et ses passages (la forêt s'éclaircit, le sol change par taches), les trois routes, les parois, les escaliers, les pentes, les cascades. Les remparts : `fort.py`, `porte34.py` ; les ponts et les pontons : `ponts.py`.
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
import place as PC_, pave as PV, falaises as FA, copies as K_, rives as RI, lac as LC, arbre_roche as AR, antre as AN, carriere as CR, marecage as MG, marais as MA, cachettes as CH, seve as SV, ponceaux as PC, bourg as BG, guet as GU, ecueils as EC, champs as CP, moulin_pont as MP
sys.argv = _v
U = 160
# À la vraie taille, une paroi est deux fois moins haute que sur le plan (qui la grossit pour qu'on la lise). Les routes ont la largeur du plan : un marchand et deux gardes de front sur un chemin, deux convois qui se croisent sur une route (l'utilisateur, 27/12).
PL.passages()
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
@functools.lru_cache(None)
def amas(l, h, g, mat='roche', mousse=.1):
    """des blocs tombés ensemble : un gros, large et bas, deux plus petits qui s'appuient dessus. Une seule pièce ; jamais une rangée de petits cubes"""
    mousse *= l >= 44      # sur un caillou, la mousse n'est qu'une pastille plate (R, 28/12 : « la mousse est moche »)
    r = random.Random(g); k = 1 if g % 2 else -1; t = {'roche': R_.ROC, 'terre': TERRE_, 'sable': SABLE_}[mat]; b = [R_.bloc(k*l*.1, -l*.2, l*.66, l*.34, h, 500+g, .14, .84, irr=.8), R_.bloc(-k*l*.32, -l*.09, l*.42, l*.24, h*r.uniform(.5, .7), 520+g, .12, .84, irr=.8)]
    if l > 44: b.append(R_.bloc(k*l*.4, -l*.06, l*.27, l*.17, h*r.uniform(.3, .45), 540+g, .1, .84, irr=.8))
    W_, H_ = l+110, h+l+130; return R_.rocher(b, 500+g, tons=t, mousse=mousse, taille=(W_, H_, W_//2, H_-70), calme=True), W_//2, H_-70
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
    def nettes(s, r=44):
        """autour des allées dessinées : leurs coins restent nets, pas de pavé en vrac dans l'angle"""
        X, Y = np.meshgrid(np.arange(s.w), np.arange(s.h)); m = np.zeros((s.h, s.w), bool)
        for nom, a, b, e, d in PL.PLACES:
            if PL.COEURS.get(nom, (0, 0, ''))[2] in ('allee', 'terrasse', 'entree', 'pas'): (x0, y0), (x1, y1) = s.P(a, b), s.P(e, d); m |= (X > x0-r) & (X < x1+r) & (Y > y0-r) & (Y < y1+r)
        return m
    def coins(s, place=False, r=26):
        """deux routes qui se croisent : le coin entre elles est rond, jamais à angle droit (l'usure des roues) ; il est à la plus proche des deux"""
        C = s.C; R = C.route[2]|C.route[3]|place
        if not R.any(): return R
        gros = R | (PV.ecart(~R, r+1) <= r); coin = (PV.ecart(gros, r+1) > r) & ~R & C.terre & ~C.riv & ~C.lac & ~C.eau & ~C.paroi & ~C.marche & ~s.nettes()
        if coin.any(): a = PV.ecart(~C.route[3], r+2) < PV.ecart(~C.route[2], r+2); C.route[3] |= coin & a; C.route[2] |= coin & ~a; C.toutes |= coin
        return coin
    def sol(s):
        """chaque milieu passe dans le suivant : une valeur douce, et des taches (des plaques d'herbe) qui basculent l'une après l'autre ; jamais un trait"""
        s.geo(); s.queues(); s.bout_digue(); BG.seuils(s); s.coins(); C, t, c = s.C, s.tuile, SO.CODE; n = t(SO.cel(71, 30, .5))*.55+t(SO.cel(72, 13, .5))*.3+(PL.bruit(C.X, C.Y, .9, 91)-.5)*1.1; S = np.full((s.h, s.w), c['herbe']); passe = lambda f, seuil=.5, k=.24: f+k*n > seuil
        S[passe(PL.bruit(C.X, C.Y, 2.6, 92), .8, .1)] = c['prairie']; bois = np.max([C.doux(p, r=1.1) for _, _, p in PL.FORETS], 0); S[passe(bois, .46, .3)] = c['bois']; S[passe(C.doux(PL.FORETS[3][2], r=.9), .6, .3)] = c['noire']
        S[passe(C.doux(PL.MARAIS, r=.7), .5, .3)] = c['marais']; haut = passe(C.doux(PL.MONT, r=.8), .42, .3); pres = passe(C.doux(*PL.PRES, *PL.VALLONS, PL.PATURE, PL.VILLE, r=.5), .5, .3); S[haut] = c['mont']; S[haut & pres] = c['alpage']; S[passe(C.doux(PL.VILLE, r=.8), .8, .25)] = c['prairie']
        for q, X0, Y0 in PL.OBJETS:      # autour d'un antre, l'herbe est malade
            if q == 'antre' and C.x0-4 < X0 < C.x1+4 and C.y0-4 < Y0 < C.y1+4: r_ = 2.3 if (X0, Y0) == PL.ENERVE else 1.; S[(np.isin(S, [c['herbe'], c['prairie'], c['bois']])) & passe(np.clip(1.25-np.hypot((C.X-X0)/r_, (C.Y-Y0-.25*r_)/(r_*.78))*.75, 0, 1), .5, .34)] = c['mont']
        S[passe(C.doux(PL.CARRIERE, r=.3), .5, .2)] = c['poussiere']; 
        mer = ~C.terre[s.nat]; dur_ = C.net(PL.ILOT, *[q[5] for q in PL.ETAGES if q[4] and q[2] > 0]); dur_ = PL.elargi(dur_ | C.net(PL.COIN_HAUT, lis=False), 8); mer = np.where(dur_, ~C.terre, mer); loin = np.array(Image.fromarray((C.terre*255).astype(np.uint8)).resize((s.w//8, s.h//8)).filter(ImageFilter.GaussianBlur(.3*U/8)).resize((s.w, s.h), Image.BILINEAR))/255.; bord = (loin+.05*n < .9) & (C.niv < 1) & ~C.net(PL.ILOT) & ~passe(C.doux(*[q[5] for q in PL.ETAGES if q[4] and q[2] > 0], r=.4), .5, .3); S[bord | passe(C.doux(*[p for _, p in PL.PLAGES], r=.4), .5, .25) & (C.niv < 1)] = c['sable']
        s.poudre = C.net(PL.CARRIERE); s.perd = s.effile(); ch_, rt_ = C.route[1][s.nat] & ~s.perd, C.route[2] | C.route[3]; ch_ |= ~PL.elargi(~PL.elargi(ch_ | rt_, 4), 4) & PL.elargi(ch_, 6) & ~rt_ & ~C.riv & ~C.lac; S[ch_] = c['chemin']; S[rt_] = c['route']; X_, Y_ = np.meshgrid(np.arange(s.w), np.arange(s.h)); s.dalles = np.zeros((s.h, s.w), bool); s.cours = s.dalles.copy(); s.belles = []
        for nom_, a, b, e, d in PL.PLACES:
            (x0, y0), (x1, y1) = s.P(a, b), s.P(e, d); dx, dy = np.minimum(X_-x0, x1-X_), np.minimum(Y_-y0, y1-Y_); rr = min(PC_.RAYON if nom_ in PL.COEURS else 70, (x1-x0)/2-1, (y1-y0)/2-1); f = PC_.marge(PL.COEURS.get(nom_, (0, 0, ''))[2], dx, dy, rr); f = f-9-8*t(SO.bru(35, 60)) if PC_.PALIER == 1 and PL.COEURS.get(nom_, (0, 0, 'trone'))[2] != 'trone' else f; s.dalles |= f > 0; s.cours |= f > -30
            if nom_ in PL.COEURS: s.cours |= (dx > -34) & (Y_ > y0-140) & (Y_ < y0+9)      # le toit des étals du fond monte au-dessus de la place : pas d'arbre derrière
            if nom_ in PL.COEURS and (f > 0).any(): X0, Y0, ou_ = PL.COEURS[nom_][:3]; s.belles.append((f > 0, *s.P(X0, Y0), ou_, (x0, y0, x1, y1), nom_))
        s.dalles |= s.abord & ~(C.lac|C.riv); q_ = PL.elargi(s.dalles, 34); s.dalles |= ~PL.elargi(~q_, 34) & (C.route[2]|C.route[3]) & ~(C.lac|C.riv); S[s.dalles] = c['route']; S[s.coins(s.dalles)] = c['route']
        big = np.array(Image.fromarray(((C.lac|C.riv)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(15))) > 127; eau = big[s.nat] & False | C.lac | C.riv | (C.filet | C.riv & PL.elargi(C.mare, 16))[s.nat] & ~(C.filet & (C.route[2]|C.route[3])); eau &= ~(PL.elargi(C.filet, 9) & (C.route[2]|C.route[3]) & ~C.riv & ~C.lac); eau |= ~PL.elargi(~PL.elargi(eau, 12), 12) & PL.elargi(C.filet, 34) & PL.elargi(C.riv, 34) & C.terre & ~(C.route[2]|C.route[3]); S[eau] = c['eau']; S[(C.filet & PL.elargi(C.route[1], 3))[s.nat]] = c['gue']; S[mer | C.riv & (loin < .97) & (loin+.22*n < .82)] = c['mer']; s.mole_ = (C.mole & (s.seuil_ < 0)) | PL.elargi(C.mole & ~C.cote, 26) & (S == c['sable']) & ~PL.elargi(C.cote, 24) & ~C.net(PL.COIN_HAUT, lis=False); S[s.mole_] = c['pave']; [C.route[q].__iand__(~s.mole_) for q in (1, 2, 3)]; s.S = S; s.im = np.array(SO.habille(S, s.gx, s.gy)); s.eau = np.isin(S, (c['eau'], c['mer'], c['gue']))
        LC.hauts_fonds(s); MG.eau(s); peu_ = s.eau & PL.elargi(~s.eau, 13) & (t(SO.cel(43, 12, .5)) > -.35) & (PL.glisse(s.eau, 5)); clair_ = np.array([88, 176, 196]); s.im[peu_, :3] = (s.im[peu_, :3]*.72+clair_*.28).astype(np.uint8); s.vert = np.isin(S, [c[k] for k in ('herbe', 'prairie', 'bois', 'noire', 'marais', 'alpage', 'mont')]); s.routes(); PC.faire(s); CP.sol(s); FA.parois(s); [FA.monte(s, q) for q in sorted(s.pas_ici(), key=lambda q: q['rect'][3])]; im = Image.fromarray(s.im).copy(); [touffe(im, *q) for q in getattr(s, 'touffes', [])]; [herbe(im, x, y, g, SO.CODE['herbe']) for x, y, g in getattr(s, 'brins', [])]; s.im = np.array(im); s.epure()
    def bout_digue(s):
        """la digue touche la terre : la route s'y élargit peu à peu jusqu'à elle ; rien ne déborde sur les côtés (R, 28/12 : « pas de route ici »)"""
        C = s.C; x, y, ux, uy = PL.SEUIL_MOLE; s.seuil_ = (C.X-x)*ux+(C.Y-y)*uy; z = np.zeros((s.h, s.w), bool); L = [q for q in PL.echantillon(PL.lisse(next(q for _, nom, q in PL.R if nom == 'digue')), .05) if (q[0]-x)*ux+(q[1]-y)*uy > .5 and q[1] < 54]; P = [(x+ux*.1*k, y+uy*.1*k) for k in range(-3, 6)]+L[::-1]; n = len(P)
        if not C.mole.any() and not ((C.X > 16) & (C.X < 20.5) & (C.Y > 51) & (C.Y < 54.5)).any(): return
        for k, (a, b) in enumerate(P): t = max(0, min(1, (k-6)/(n-12))); z |= np.hypot(C.X-a, C.Y-b) < .6+(PL.DEMI[2]-.6)*t*t*(3-2*t)
        pres = (np.hypot(C.X-18.3, C.Y-52.7) < 1.5) & (s.seuil_ > -.4); C.route[2] |= z & (s.seuil_ >= 0) & C.cote; C.route[2] &= ~(pres & (s.seuil_ >= 0) & ~z & (C.X < 18.3)); C.mole &= ~(C.cote & (s.seuil_ >= 0) & ~z)
    def queues(s):
        """le bout libre d'un chemin pavé : les pierres s'arrêtent, la terre continue un peu et se perd (jamais une langue ronde)"""
        C = s.C; Y, X = np.mgrid[:s.h, :s.w]; g = (PL.bruit(C.X, C.Y, .3, 55)-.5)*26+(PL.bruit(C.X, C.Y, .09, 56)-.5)*16
        for i, (n, nom, p) in enumerate(PL.R):
            for k in (0, -1):
                if n < 2 or nom in ('digue', 'perron', 'perron est', 'grand escalier') or any(a-.5 < p[k][0] < c+.5 and b-.5 < p[k][1] < d+.5 for _, a, b, c, d in PL.PLACES) or any(j != i and m > 1 and any(math.dist(p[k], a) < 1.05 for a in PL.echantillon(PL.lisse(q), .2)) for j, (m, _, q) in enumerate(PL.R)): continue
                (a, b), (c, e) = s.P(*p[k]), s.P(*(lambda L: L[min(9, len(L)-1)] if k == 0 else L[max(0, len(L)-10)])(PL.echantillon(PL.lisse(p), .05)))
                if not (-300 < a < s.w+300 and -300 < b < s.h+300): continue
                l = math.dist((a, b), (c, e)) or 1; ux, uy = (c-a)/l, (e-b)/l; D = PL.DEMI[n]*U; t = (X-a)*ux+(Y-b)*uy; w = np.abs((Y-b)*ux-(X-a)*uy); pres = np.hypot(X-a, Y-b) < D*2.4+110
                autre = np.zeros((s.h, s.w), bool); [autre.__ior__(C.trait(q, PL.DEMI[m])) for j, (m, _, q) in enumerate(PL.R) if j != i and m > 1 and min(math.dist(p[k], z) for z in PL.echantillon(PL.lisse(q), .3)) < 4]
                sable_ = C.net(*[z[-1] for z in PL.PLAGES]); u_ = np.clip((t-4)/(D*1.9), 0, 1); u_ = u_*u_*(3-2*u_)      # les pierres se resserrent peu à peu, la terre garde la largeur de la route, puis s'amincit : aucun cran (R, 28/12 : « la transition n'est pas parfaite »)
                for q in (2, 3): C.route[q] &= ~(pres & (t < D*1.9+4) & ((w > D*(.3+.75*u_)+g*.34*(1-u_)) | (t < 22+g*np.where(sable_, 3, 1)))) | autre
                C.route[1] |= pres & (t < D*1.9+8) & (t > -D*.7-40) & (w < np.minimum(D-1, D*np.clip((t+D*.7+34)/(D*1.25+34), 0, 1)**.62+g*.22)) & ~sable_ & ~C.route[2] & ~C.route[3] & ~C.riv & ~C.lac
                tout = C.route[1] | C.route[2] | C.route[3]; C.route[1] |= ~PL.elargi(~PL.elargi(tout, 5), 5) & pres & ~tout & ~sable_ & ~C.riv & ~C.lac      # pas un brin d'herbe oublié entre deux pierres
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
        C = s.C; n = 1; D = PL.DEMI[n]*U; trou = np.zeros((s.h, s.w), bool); [trou.__setitem__(np.s_[max(0, q['rect'][1]):max(0, q['rect'][3]), max(0, q['rect'][0]):max(0, q['rect'][2])], True) for q in s.pas_ici() if q['k'] != 'n']; s.trou = trou; digue = s.mole_; dur = (C.route[2]|C.route[3]|s.dalles|digue) & ~s.eau & ~s.tab & ~trou; dur |= PL.elargi(digue, 60) & ~PL.elargi(~PL.elargi(dur, 26), 26) & ~s.eau & ~s.tab & ~trou if digue.any() else False; tout = [(s.suivre(PL.echantillon(PL.lisse(p), .04), D, ((j, 0) in LIE, (j, -1) in LIE))) for j, (k, nom, p) in enumerate(PL.R) if k == n and nom not in PL.LARGES and any(0 <= a*U-s.gx+D and a*U-s.gx-D <= s.w for a, _ in p)]; tout = [q for q in tout if q[0].min() < D]
        if tout:
            d = np.stack([q[0] for q in tout]); k = np.argmin(d, 0); pr = lambda i: np.take_along_axis(np.stack([q[i] for q in tout]), k[None], 0)[0]; T, W_ = pr(1), pr(2); E = D-d.min(0); croise = PL.elargi(((d < D).sum(0) > 1) | dur, 10); s.sentier(T, W_, E, croise, (E > 0) & ~s.eau & ~dur & ~s.perd & ~trou)
        loin = PV.ecart(~dur, 90); f_ = s.tuile(SO.bru(35, 60)); passe = ~s.eau & ~s.tab & ~trou & ~s.perd & ~C.paroi; sent = C.route[1] & ~dur & passe & np.isin(s.S, [SO.CODE[q] for q in ('chemin', 'route', 'sentier')])      # là où il y a vraiment de la terre : l'herbe de ses bords reste de l'herbe
        # un sentier qui arrive sur une route s'évase, ses deux coins sont ronds ; sa terre prend peu à peu la couleur de celle de la route (R, 28/12 : « devant les maisons aux plaines, les transitions des chemins en sentier est pas ouf »)
        M_ = dur | sent; r_ = 24; gros = M_ | (PV.ecart(~M_, r_+1) <= r_); coin = (PV.ecart(gros, r_+1) > r_) & ~M_ & passe & (loin < 40) & (PV.ecart(~sent, 32) < 30); coin &= PL.elargi(~PL.elargi(~coin, 1), 1); C.route[1] |= coin; sent |= coin
        if sent.any():
            Y, X = np.mgrid[:s.h, :s.w]; t_ = np.array(SO.matiere('route'))[..., :3][(Y+s.gy) % 256, (X+s.gx) % 256]; k_ = np.clip((loin-10+f_*8)/64, 0, 1); k_ = np.round(k_*k_*(3-2*k_)*6)/6; k_[coin] = np.minimum(k_[coin], .5); s.im[coin, :3] = np.array(SO.matiere('chemin'))[..., :3][(Y+s.gy) % 256, (X+s.gx) % 256][coin]; s.im[sent, :3] = (s.im[sent, :3]*k_[sent][:, None]+t_[sent]*(1-k_[sent][:, None])).astype(np.uint8); s.S[coin] = SO.CODE['chemin']; b_ = coin & PL.elargi(~M_ & ~coin, 1); s.fonce(b_, .82)
        bouche = sent & (loin < 46)
        mele = np.where(PL.elargi(digue, 150) & ~C.route[3], np.clip(.5-s.seuil_/1.3+.08, 0, 1), 0) if digue.any() else None      # la digue et le chemin s'échangent leurs pierres une à une (R, 28/12 : « travaille la transition entre les deux routes »)
        pav = C.route[3] | s.dalles
        if (pav & dur).any() and (C.route[2] & dur & ~pav).any(): m_ = np.where(C.route[2] & ~pav, np.clip(.95-PV.ecart(~pav, 64)/62, 0, 1), 0); mele = m_ if mele is None else np.maximum(mele, m_)      # la même règle partout où une grande route (ou les dalles d'une place) rencontre un chemin
        if mele is not None: Y, X = np.mgrid[:s.h, :s.w]; z = dur & (mele > 0) & (digue | ~np.isin(s.S, [SO.CODE['route'], SO.CODE['chemin']])); s.im[z, :3] = np.array(SO.matiere('route'))[..., :3][(Y+s.gy) % 256, (X+s.gx) % 256][z]      # dessous, la terre du chemin : pas un brin d'herbe entre deux pavés
        PV.pierres(s, dur, (C.route[3] | digue & (s.seuil_ < -.7) if digue.any() else C.route[3]) & dur & ~s.dalles, s.dalles & dur, bouche, loin, mele); [(PC_.NOM_.__setitem__(0, n_), PC_.pose(s.im, m & ~s.eau, a, b, o, r)) for m, a, b, o, r, n_ in s.belles]; [PC_.seuil(s.im, max(0, q['rect'][0]), q['rect'][3], min(s.w, q['rect'][2]), min(s.h, int(r[1])+1), o) for *_, o, r, _ in s.belles for q in s.pas_ici() if q['k'] != 'n' and 0 <= q['rect'][3] < r[1] < q['rect'][3]+30 and r[0] < q['rect'][0] and q['rect'][2] < r[2]]; s.touffes = [q for q in getattr(s, 'touffes', []) if not (sent | (dur & (mele > 0) if mele is not None else False))[min(s.h-1, q[1]), min(s.w-1, q[0])]]; s.dur = dur
    def sentier(s, T, W_, E, croise, M):
        """la terre battue, usée par les pas : deux ornières, quelques pierres prises dans le sol, l'herbe au milieu"""
        t = s.tuile; a = np.abs(W_+t(SO.bru(9, 60))*5); C4 = SO.T4['chemin']; m = M & ~croise; f = t(SO.bru(35, 60))
        orn = m & (np.abs(a-15) < 3.2+f*1.6) & (E > 5); s.met(orn, C4, np.full(T.shape, 1)); s.met(orn & ~PL.glisse(orn, 1), C4, np.full(T.shape, 0)); s.met(m & PL.glisse(orn, 1) & ~orn, C4, np.full(T.shape, 3))      # deux ornières creusées : le bord du haut à l'ombre, celui du bas au jour
        v, e = (t(q) for q in SO.cel(33, 17, .8, True)); coupee = np.unique(v[(v > .9) & (e > 1) & ~(m & (E > 4))]); st = lisse(m & (np.abs(a-15) > 5) & (v > .9) & (e > 2.4) & ~np.isin(v, coupee)); s.fonce(m & (PL.glisse(st, 2)|PL.glisse(st, 1)) & ~st, .62); s.met(st, PAVE_, np.where(~PL.glisse(st, 2), 3, np.where(~PL.glisse(st, -2), 1, 2))); pris = PL.elargi(st, 5)
        for r_, x, y in s.semis(30, 31, .4):      # l'herbe tient par touffes au milieu, là où personne ne marche, et au bord ; jamais sur une pierre
            i, j = int(y), int(x)
            if 6 < x < s.w-6 and 14 < y < s.h-2 and m[i, j] and not pris[i, j] and not s.poudre[i, j] and (a[i, j] < 7 or 23 < a[i, j] and E[i, j] > 4) and r_.random() < .62:
                f_ = s.S[max(0, i-90):i+90, max(0, j-90):j+90]; f_ = f_[np.isin(f_, [SO.CODE[k] for k in ('herbe', 'prairie', 'bois', 'noire', 'mont', 'alpage', 'marais')])]; s.touffes = getattr(s, 'touffes', [])+[(round(x), round(y), r_.randint(0, 99), int(np.bincount(f_).argmax()) if len(f_) else SO.CODE['herbe'])]
    def bornes(s):
        """au bord des routes, de petites choses : des piquets, un rondin, une branche (le sentier) ; des bornes de bois (le chemin) ; des bornes de pierre cerclées de fer (la route)"""
        C = s.C; M = C.route[1]|s.dur|C.route[3]|C.route[2]; non = PL.elargi(s.eau|s.tab|s.dalles|C.quai|s.face|C.passe|s.trou, 22)|PL.elargi(s.mur_, 8); tout = [(i, n, PL.echantillon(PL.lisse(p), .05)) for i, (n, nom, p) in enumerate(PL.R) if nom not in PL.LARGES]
        non |= s.poudre
        for nat, _, x, y in PL.TOURS: x, y = map(round, s.P(x, y)); non[max(0, y-(290 if nat == 'phare' else 200)):max(0, y), max(0, x-56):max(0, x+56)] = True      # rien derrière une tour : un piquet qui dépasse du toit fait cheminée
        for i, n, L in tout:
            pas = {1: 1.15, 2: 1.9, 3: 2.6}[n]; k = round(.55*pas/.05)+(i*7) % 9
            while k < len(L)-8:
                (a, b), (c, d) = s.P(*L[k]), s.P(*L[k+1]); l = math.dist((a, b), (c, d)) or 1; h_ = PV.tire(i, k, 5); D = PL.DEMI[n]*U
                for cote in ((1 if (k//7+i) % 2 else -1,) if n < 3 else (1, -1)):
                    x, y = a-(d-b)/l*cote*(D+(9 if n > 1 else 7)), b+(c-a)/l*cote*(D+(9 if n > 1 else 7)); y += 4
                    if not (12 < x < s.w-12 and 30 < y < s.h-12) or non[int(y), int(x)] or (M[int(y)-9:int(y)+2, int(x)-8:int(x)+9] if n == 2 else M[int(y)-3, int(x)-6:int(x)+7]).any() or any(j != i and any(math.hypot((q[0]-L[k][0]), q[1]-L[k][1]) < PL.DEMI[m]+PL.DEMI[n]+.35 for q in W_[::3]) for j, m, W_ in tout): continue
                    plat = abs(c-a) > abs(d-b)*2.6
                    if n == 3: s.mets(y, lambda I, x=x, y=y: PV.pieu(I, x, y, 21, 11, 1, True))
                    elif n == 2: s.mets(y, lambda I, x=x, y=y: K_.borne(I, x, y))
                    elif h_ < .4 and plat: s.mets(y, lambda I, x=x, y=y, g=k: K_.pose(I, K_.buche(g % 3) if g % 4 else K_.souche(g % 3), x, y))
                    elif h_ < .8 and plat and s.S[int(y), int(x)] not in (SO.CODE['noire'], SO.CODE['bois']): s.mets(y, lambda I, x=x, y=y, g=k: K_.pose(I, K_.cloture(3+g % 3), x, y))
                    elif h_ < .8: s.mets(y, lambda I, x=x, y=y: K_.pose(I, K_.piquet(), x, y))
                    else: s.mets(y-6, lambda I, x=x, y=y, g=k: K_.pose(I, K_.branche(g), x, y))
                k += max(20, int(pas/.05*(.75+h_*.5)))
    # ─── les parois ───
    def pas_ici(s):
        """les passages de ce coin ; rect : la place de la pièce (elle est droite : vers nous, vers le fond, ou de côté)"""
        if not hasattr(s, 'pas_'):
            s.pas_ = []
            for q in PL.PASSAGES:
                x, y = s.P(q['x'], q['y']); (a, b), (c, d) = q['pts'][1], q['pts'][-1]; k = PL.cote_(math.degrees(math.atan2(d-b, c-a))); H, D = q['h']*U, q['demi']*U; L = max(44, H*1.05); x, y = round(x), round(y)
                R = {'s': (x-D, y-5, x+D, y+H+3), 'n': (x-D, y-max(24, H*.45), x+D, y+5), 'e': (x-4, y-D, x+L, y+D), 'o': (x-L, y-D, x+4, y+D)}[k]
                if -200 < x < s.w+200 and -260 < y < s.h+200: s.pas_.append(dict(q, rect=(*map(round, R), k), k=k))
        return s.pas_
    def fonce_boite(s, x0, y0, x1, y1): f = np.s_[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]; s.im[f][..., :3] = (s.im[f][..., :3]*.6).astype(np.uint8)
    def ombres(s):
        C = s.C
        for nom, n, h, mat, mer, p in PL.ETAGES:
            Q = C.net(p, lis=mat != 'taille') & C.terre
            if not Q.any(): continue
            H = (Q & (C.niv >= n)) if h > 0 else ~Q; o = np.zeros_like(Q); l = int(abs(h)*U*.5)
            for k in range(2, l, 2): o |= PL.glisse(H, int(k*.4), -k)
            o = lisse(o, 2) & ~H & C.terre & (C.niv < n if h > 0 else Q) & ~PL.elargi(C.mont, 30); s.fonce(o, .7)
    def masse(s, x0, y0, x1, y1): from masse import Masse; return Masse(max(0, x0), max(0, y0), min(s.w, x1), min(s.h, y1))
    def pose(s, m, plancher=None):
        """une maçonnerie dans le paysage : son ombre au sol, puis elle, tranche par tranche, à sa profondeur : on passe devant, derrière, et sous une porte"""
        if m.w < 4 or m.h < 4 or not any(l[0].any() for l in m.L): return
        im, prof, sol = m.rend(); f = np.zeros((s.h, s.w), bool); f[m.y:m.y+m.h, m.x:m.x+m.w] = sol; s.fonce(f, .62); a = np.array(im); k = np.where(a[..., 3] > 0, prof.astype(int)//6, -1)
        if plancher is not None: t = a.copy(); z = (a[..., 3] > 0) & (prof.astype(int)-np.mgrid[:m.h, :m.w][0]-m.y*0 == plancher); t[~z] = 0; k[z] = -1; t = Image.fromarray(t); s.mets(-880, lambda I, t=t, q=(m.x, m.y): I.alpha_composite(t, q))      # un ponton est un sol : il ne passe jamais devant ce qui se tient dessus
        for b in np.unique(k[k >= 0]):
            ys, xs = np.nonzero(k == b); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; t = a[y0:y1, x0:x1].copy(); t[k[y0:y1, x0:x1] != b] = 0; t = Image.fromarray(t); s.mets(b*6+5, lambda I, t=t, q=(m.x+int(x0), m.y+int(y0)): I.alpha_composite(t, q))
    def remparts(s):
        """les murailles du plan, faites des pièces choisies (`fort.py`, `porte34.py`), aux couleurs de chez elles"""
        import fort as FO
        for nom, P, portes, arches in PL.MURS:
            X, Y = zip(*(s.P(*a) for a in P)); q = lambda L: [tuple(map(round, s.P(*a))) for a in L]
            if min(X)-120 > s.w or min(Y)-240 > s.h or max(X)+120 < 0 or max(Y)+140 < 0: continue
            pays = next((k for m, k in (('forte', 'plaines'), ('montagnes', 'montagnes'), ('port', 'port'), ('guilde', 'guilde')) if nom.endswith(m)), 'plaines'); ferme = P[0] == P[-1]; c = P[:-1] if ferme else P
            c = [a for i, a in enumerate(c) if not ferme and i in (0, len(c)-1) or not (c[i-1][0] == a[0] == c[(i+1) % len(c)][0] or c[i-1][1] == a[1] == c[(i+1) % len(c)][1])]      # un point au milieu d'un mur droit n'est pas un angle
            FO.Fort(q(c), q(portes), [(*q([(x, y)])[0], k) for x, y, k in PL.MONTEES.get(nom, ())], s=FO.style(pays), ouvert=not ferme, arches=q(arches), pays=pays).pose(s)
    def geo(s):
        """où est chaque pont de ce coin : son milieu, son sens, sa longueur (toute l'eau qu'il passe), sa demi-largeur"""
        s.tab, s.abord, s.lesponts = np.zeros((s.h, s.w), bool), np.zeros((s.h, s.w), bool), []; Yy, Xx = np.mgrid[:s.h, :s.w]
        for x, y, l, p, k, nom in PL.PONTS:
            X, Y = s.P(x, y)
            if not (-400 < X < s.w+400 and -400 < Y < s.h+400): continue
            if k == 't':      # de trois quarts : le bois et sa culée, aux mesures de la porte (`pontlevis.py`)
                (ux, uy), c = PL.BIAIS, PL.CULEE; pl = s.C.net(PL.tablier(x, y, l, p), c, lis=False); s.tab |= pl; s.abord |= pl; s.lesponts.append((nom, k, *s.P(*PL.ROI), ux, uy, 0, 0)); continue
            ux, uy = {'h': (1, 0), 'p': (1, 0), 'v': (0, 1), 'd': (.8, .6), 'a': (.87, -.5)}[k]
            if k in 'dap':      # le sens de la route qui y passe
                L = min((PL.echantillon(PL.lisse(q), .05) for _, _, q in PL.R), key=lambda L: min(math.dist((x, y), a) for a in L)); i = min(range(len(L)), key=lambda i: math.dist((x, y), L[i])); a, b = L[max(0, i-9)], L[min(len(L)-1, i+9)]; d = math.dist(a, b); ux, uy = (b[0]-a[0])/d, (b[1]-a[1])/d
                if ux < 0: ux, uy = -ux, -uy
            r_ = min((min(math.dist((x, y), a) for a in PL.echantillon(q, .1)), -n) for n, _, q in PL.R); D = PL.DEMI[-r_[1]]*U; hw = max(p*U/2, D+(9 if nom in getattr(PL, 'AJUSTES', ()) else 14 if k != 'p' else 4)); E = s.C.lac|s.C.riv|~s.C.terre; dans = [t for t in range(-420, 421, 4) if 0 <= int(X+t*ux) < s.w and 0 <= int(Y+t*uy) < s.h and E[int(Y+t*uy), int(X+t*ux)]]; dans = [t for t in dans if abs(t) < l*U*.5+110]
            if dans: c = (min(dans)+max(dans))/2; X, Y, long = X+c*ux, Y+c*uy, max(max(dans)-min(dans)+(64 if k != 'p' else 30), l*U*.75)
            else: long = l*U
            if k == 'v' and dans and 0 <= int(Y-long/2-12) < s.h and 0 <= int(X+hw+14) < s.w and s.C.paroi[int(Y-long/2-12), int(X+hw+14)]: Y, long = Y+9, long-18      # au pied d'une falaise : les bornes se posent sur la bande de terre, pas contre la roche (R, 28/12)
            T, W = np.abs((Xx-X)*ux+(Yy-Y)*uy)-long/2, np.abs(-(Xx-X)*uy+(Yy-Y)*ux); s.tab |= (T < 0) & (W < hw)
            if D > 40: s.abord |= (T > -20) & (T < 60) & (W < D+(hw-10-D)*np.clip(1-T/60, 0, 1)**1.6)      # la route s'ouvre jusqu'à la largeur du pont
            s.lesponts.append((nom, k, X, Y, ux, uy, long, hw))
    def met_ponts(s):
        import ponts as PO
        for nom, k, X, Y, ux, uy, long, hw in s.lesponts:
            if k == 't': import pontlevis as LE; LE.pose(s, X, Y); continue
            m = s.masse(X-abs(ux)*long/2-abs(uy)*hw-90, Y-abs(uy)*long/2-abs(ux)*hw-190, X+abs(ux)*long/2+abs(uy)*hw+90, Y+abs(uy)*long/2+abs(ux)*hw+60)
            if m.w > 9 and m.h > 9: [s.mets(b+(p[0] if p else 7), lambda I, q=q, a=a, b=b, z=z: K_.pose(I, q, a, b-z)) for q, a, b, z, *p in PO.pont(m, nom, X, Y, ux, uy, long, hw, s.eau)]; s.pose(m)
    # ─── ce qui pousse ───
    def libre(s):
        """ce qui est pris : les routes, l'eau, les murs, les ponts, les bâtiments (leur place au plus grand stade)"""
        C = s.C; e = PL.elargi; M = e(C.route[2]|C.route[3]|s.cours|C.quai|s.tab|C.passe, 26)|e(C.route[1], 22)|e(s.eau, 10); lev = C.net(*PL.CHAMPS)|C.net(PL.CARRIERE); bat = np.zeros((s.h, s.w), bool)
        for a, b, c, d in [PL.emprise(q, .2) for q in PL.B]+PL.TENUS: (x0, y0), (x1, y1) = s.P(a, b), s.P(c, d+.25); bat[max(0, int(y0)):max(0, int(y1)), max(0, int(x0)):max(0, int(x1))] = True
        mur = np.zeros((s.h, s.w), bool)
        for _, p, _, _ in PL.MURS: mur |= C.trait(p, .42, False)
        for a, b, c, d in PL.pieds_montees(): mur |= (C.X >= a) & (C.X <= c) & (C.Y >= b) & (C.Y <= d)
        s.mur_ = bat|mur|PL.glisse(mur, -40)|e(mur, 24); ciel_ = np.zeros_like(mur); [ciel_.__ior__(PL.glisse(e(mur, 14), -k)) for k in range(30, 190, 30)]; vide = e(getattr(s, 'omb_', np.zeros_like(mur)), 16); pierre_ = e(s.maconne, 10); [pierre_.__ior__(PL.glisse(e(s.maconne, 6), k)) for k in range(12, 61, 12)]; return ~(M|lev|bat|mur|e(mur, 20)|ciel_|vide|pierre_|e(s.mole_, 6)), bat|mur|s.mole_      # la grosse ombre d'un profil, c'est le vide : rien n'y pousse, ni à son bord (R, 28/12 : « arbre qui lévite »)
    def semis(s, pas, g, dec=.42):
        """une grille calée sur l'île entière, avec son hasard : deux vues voisines plantent les mêmes arbres"""
        for j in range(math.floor(s.gy/pas)-1, math.ceil((s.gy+s.h)/pas)+2):
            for i in range(math.floor(s.gx/pas)-1, math.ceil((s.gx+s.w)/pas)+2): r = random.Random(i*92821+j*689287+g); yield r, (i+.5+r.uniform(-dec, dec))*pas-s.gx, (j+.5+r.uniform(-dec, dec))*pas-s.gy
    def pousse(s):
        C = s.C; ok, dur = s.libre(); s.arbres_ = []; h, w = s.h, s.w; at = lambda m, x, y: bool(0 <= x < w and 0 <= y < h and m[int(y), int(x)]); bois = {k: C.doux(p, r=1.5) for k, _, p in PL.FORETS}; face = PL.elargi(s.maconne|s.face, 7)|PL.elargi(s.chutes_, 40)
        for x, y, mat, H_ in s.pieds:      # au pied d'une paroi : ce qui en est tombé
            h_ = PV.tire((x+s.gx)//23, 5); y += 9
            if mat != 'taille' and h_ < .13 and at(ok, x, y+10) and at(ok, x-20, y+10) and at(ok, x+20, y+10) and H_ > 26: l = (36, 46, 58, 70)[int(h_*30.7)]; q = amas(l, int(l*.36), int(h_*9999) % 9, 'sable' if mat == 'sable' else 'roche', 0 if mat == 'sable' else .08); s.image(q[0], round(x), round(y), *q[1:])
        s.pied_roc = np.zeros((h, w), bool); ok &= ~PL.elargi(BG.poser(s, ok, at), 6); MP.poser(s); s.antres(ok, at); s.choses(); s.carriere(); s.marecage(ok, at); CP.pousse(s, ok, at); s.cachettes(ok, at); s.guets(ok, at); s.nes_au_pied(ok, at); [s.image(q[0], *map(round, s.P(x, y)), *q[1:]) for x, y, g, s_ in PL.EBOULIS for q in [EC.dans(s, *s.P(x, y), s_, g)] if -200 < s.P(x, y)[0] < w+200 and -200 < s.P(x, y)[1] < h+200]; [s.image(q[0], *map(round, s.P(x, y)), *q[1:]) for x, y, k, g in PL.ECUEILS if -90 < s.P(x, y)[0] < w+90 and -20 < s.P(x, y)[1] < h+110 for q in (EC.dans(s, *s.P(x, y), k, g),)]
        for x, y, sens, H_ in getattr(s, 'flancs', []):      # au pied d'un profil, de loin en loin, quelques rochers tombés
            h_ = PV.tire((x+s.gx)//29+(y+s.gy)//131*7, 5); l = (40, 52, 64)[int(h_*40) % 3]; x += sens*(l//2-6)
            if H_ > 40 and h_ < .34 and all(at(ok, x+a, y+b) for a in (-l//2-(4 if sens < 0 else -8), 0, l//2+(4 if sens > 0 else -8)) for b in (-l//2, -8, 10)): s.rocher_(amas(l, int(l*.5), int(h_*9999) % 9, 'roche', .2), x, y, l)
        s.masse_roche(face, dur); s.noeuds(); roche = PL.elargi(C.mont, 8); trou = PL.bruit(C.X, C.Y, 2.1, 51); pont = PL.elargi(s.tab, 66)
        L = {'nord': ('2A', '2B', '2C', '2A', '2E', '2D', '2A', '1a', '2B', '2C', '1d', '4A'), 'bois': ('1a', '1d', '1a', '1e', '1C', '2A', '1d'), 'chenes': ('1a', '1d', '1e', '1a', '1B', '1C'), 'noire': ('8A', '8B', '8A', '8E', '8C', '8D', '8B', '2B'), 'pre': ('1C', '1a', '6C', '2E'), 'alpe': ('2E', '2B', '3F', '2C')}
        def met(code, x, y): s.arbres_.append((x, y)); or_ = code in ('1a', '1d', '1e') and bois['chenes'][min(h-1, int(y)), min(w-1, int(x))] > .3 and PV.tire(int(x+s.gx)//7, int(y+s.gy)//7, 21) < .3; s.image(SV.chene(code) if or_ else arbre_(code), round(x), round(y), A.CX, A.SOL)      # dans le bois des plaines, un chêne sur trois donne sa sève d'or
        plage = PL.elargi(s.S == SO.CODE['sable'], 8)      # rien ne pousse dans le sable
        for r, x, y in s.semis(74, 5):      # la forêt : pleine au milieu, puis de plus en plus claire, et des arbres seuls tout autour
            if not at(ok, x, y) or at(face, x, y) or at(roche, x, y) or at(s.pied_roc, x, y) or at(s.vase, x, y) or at(plage, x, y): continue
            k, v = max(((k, m[int(y), int(x)]) for k, m in bois.items()), key=lambda q: q[1]); haut = C.mont[int(y), int(x)] or C.Y[int(y), int(x)] < 26; u = r.random(); dens = np.clip((v-.3)*1.75, 0, .84)*((.34 if trou[int(y), int(x)] > .66 else 1) if k != 'noire' else (.5 if trou[int(y), int(x)] > .72 else 1)); dens = max(dens, .05 if v < .1 else .1)
            if u > dens or any((x-a)**2+((y-b)*1.25)**2 < (50 if k == 'noire' else 56)**2 or abs(x-a) < 17 and abs(y-b) < 96 for a, b in s.arbres_[-120:]) or at(pont, x, y): continue
            z = 'alpe' if v < .16 and haut else 'pre' if v < .16 else k; l = L[z]
            if .16 <= v < .5 and r.random() < .55: l = ('2E', '1C', '2E') if z in ('nord', 'noire') else ('1C', '1C', '2E')      # au bord : les jeunes
            met(r.choice(l), x, y)
        sombre = np.max([m for m in bois.values()], 0)
        for r, x, y in s.semis(40, 6):      # le sous-bois, puis la prairie
            if not (24 < x < w-24 and 40 < y < h-24) or not at(ok, x, y) or at(face, x, y) or at(roche, x, y) or at(s.pied_roc, x, y) or any(abs(x-a) < 13 and -4 < y-b < 10 for a, b in s.arbres_): continue
            v = sombre[int(y), int(x)]; k = max(bois, key=lambda q: bois[q][int(y), int(x)]); u = r.random(); g = r.randint(0, 40); X, Y = round(x), round(y); d = s.S[int(y), int(x)]
            if d in (SO.CODE['sable'], SO.CODE['pave'], SO.CODE['chemin']): continue
            if at(s.vase, x, y):
                if u < .3: s.mets(Y, lambda I, X=X, Y=Y, g=g, d=d: herbe(I, X, Y, g, d))
            elif v > .28:
                bord = v < .55
                if u < (.2 if bord else .1): s.bat('buisson', X, Y, 1, 'hors', 1 if k == 'noire' else 0)
                elif u < .34: s.mets(Y, lambda I, X=X, Y=Y, g=g: CU.fougere(I, X, Y, g))
                elif u < .4: s.mets(Y, lambda I, X=X, Y=Y, g=g: CU.champignon(I, X, Y, g % 3))
                elif u < .44: s.mets(Y, lambda I, X=X, Y=Y, g=g: poser(I, *amas((24, 30, 38)[g % 3], (9, 11, 14)[g % 3], g % 7, 'roche', .3), X, Y))
                elif u < .62: s.mets(Y, lambda I, X=X, Y=Y, g=g, d=d: herbe(I, X, Y, g, d))
            else:
                if u < .3: s.mets(Y, lambda I, X=X, Y=Y, g=g, d=d: herbe(I, X, Y, g, d))
                elif u < .315: s.fleurs(X, Y, r.randint(3, 6), g, r.choice((('coquelicot', 'bleuet'), ('bleuet',), ('coquelicot',))))
                elif u < .33: s.mets(Y, lambda I, X=X, Y=Y, g=g: poser(I, *amas((22, 28, 36)[g % 3], (8, 10, 13)[g % 3], g % 7), X, Y))
                elif u < .345 and not at(dur, x, y): s.bat('buisson', X, Y, 1, 'hors', 2 if haut_(s, x, y) else 0)
        rive = PL.elargi(s.eau, 12) & ~s.eau & ~s.poudre & ~PL.elargi(C.toutes|s.tab|C.quai|s.cours, 14) & ~PL.elargi(s.face, 40) & RI.au_niveau(s) & np.isin(s.S, [SO.CODE[q] for q in RI.VERTS]) & ~PL.elargi(np.isin(s.S, [SO.CODE[q] for q in ('route', 'chemin', 'pave', 'sable')]), 10) & ~PL.elargi(s.chutes_, 34)
        LC.plantes(s)
        for r, x, y in s.semis(30, 8):      # les roseaux, par bouquets
            if at(rive, x, y) and PL.bruit(np.array([C.X[int(y), int(x)]]), np.array([C.Y[int(y), int(x)]]), .8, 77)[0] > .56: s.mets(y, lambda I, X=round(x), Y=round(y), g=r.randint(0, 99): roseau(I, X, Y, g))
        ec = [(s.C.ronce, 34, 1), (s.C.haie, 30, 0)]      # les ronces et les haies
        for m, pas, v in ec:
            for r, x, y in s.semis(pas, 9+v, .25):
                if at(m, x, y) and at(ok, x, y) and not at(face, x, y): s.bat('buisson', round(x), round(y+8), 1, 'hors', v)
        for r, x, y in s.semis(62, 12, .3):      # les rochers épars : des tas larges et bas
            if at(s.C.roc, x, y) and at(ok, x, y) and not at(face, x, y): l = r.choice((54, 66, 78)); im = amas(l, r.choice((24, 30, 38)), r.randint(0, 9)); s.image(im[0], round(x), round(y), im[1], im[2])
        for x, y, l in s.sources(): q = amas(l, int(l*.5), int(x+s.gx) % 9, 'roche', .12); s.image(q[0], round(x), round(y), *q[1:])
    def noeuds(s):
        """là où deux choses se rejoignent mal, un rocher fait la jonction : le bout d'une paroi contre la montagne, les deux côtés d'une cascade, à son pied"""
        c = s.face & PL.elargi(s.C.mont, 34) & ~PL.elargi(s.mur_, 22); ys, xs = np.nonzero(c); vus = {}
        for x, y in zip(xs.tolist(), ys.tolist()): vus.setdefault((x//84, y//150), []).append((x, y))
        for (i, j), L in vus.items():
            if len(L) < 60: continue
            x, y0, y1 = sum(a for a, _ in L)//len(L), min(b for _, b in L), max(b for _, b in L); s.rocher_(gros(80, int(min(70, max(44, y1-y0+22)))//10*10, (i+j) % 6, 0), x, y1+8, 80)
        xs = np.nonzero(s.chutes_.any(0))[0]
        for L in np.split(xs, np.nonzero(np.diff(xs) > 3)[0]+1) if len(xs) else []:
            if len(L) < 12: continue
            for x, k in ((L[2], -1), (L[-3], 1)): y = int(np.nonzero(s.chutes_[:, x])[0].max()); l = 40 if len(L) < 90 else 56; s.rocher_(amas(l, l//2, int(x+s.gx) % 7, 'roche', .3), int(x)+k*(l//2-3), y+l//2-10, l)      # au pied, jamais sur la lèvre : là-haut, ils flottaient (R, 28/12)
    def antres(s, ok, at):
        """les antres des monstres, et ce qui les entoure : rien ne pousse devant la gueule ; autour de l'antre énervé (à l'est du port), des arbres morts et des blocs"""
        s.creux_ = np.zeros((s.h, s.w), bool); s.morts = []
        for i, (sorte, X, Y) in enumerate(PL.OBJETS):
            if sorte != 'antre': continue
            x, y = map(round, s.P(X, Y))
            if not (-260 < x < s.w+260 and -260 < y < s.h+300): continue
            grand = (X, Y) == PL.ENERVE; l = 250 if grand else 160; s.creux_[max(0, y-60):max(0, y+(170 if grand else 110)), max(0, x-l//2-20):max(0, x+l//2+20)] = True; s.rocher_(AN.piece(i % 5, grand), x, y, l); s.pied_roc |= s.creux_
            for dx, dy, q in (((-196, -34, '5B'), (-160, 96, '5B'), (188, 70, '5B'), (206, -60, '5B'), (-226, 40, 84), (170, 128, 66), (246, 16, 78), (-104, 150, 48), (40, -150, '5B')) if grand else ()):
                if at(ok, x+dx, y+dy): (s.image(arbre_(q), x+dx, y+dy, A.CX, A.SOL), s.arbres_.append((x+dx, y+dy))) if isinstance(q, str) else s.rocher_(amas(q, int(q*.55), q % 9, 'roche', .1), x+dx, y+dy, q)
    def choses(s):
        """ce qui se tient sur les places et sur les plages (`dehors.py`) : les puits, les étals, les réverbères, les épaves ; rien ne pousse dessous"""
        import dehors as DH
        for nom, q in PL.COEURS.items():      # une place dessinée a ses étals et ses meubles à elle
            x, y = map(round, s.P(*q[:2]))
            if -760 < x < s.w+760 and -560 < y < s.h+1400: [s.mets(y+p if p > -800 else p, lambda I, f=f, x=x, y=y: f(I, x, y)) for p, f in PC_.garnie(nom)]      # sous -800 : à plat, sur le sol
        for sorte, X, Y in PL.OBJETS:
            if sorte not in ('puits', 'etal', 'reverbere', 'epave') or X > 99 and 55 < Y < 73 or (X, Y) == (65.2, 42.2): continue      # la place forte des plaines se dessine à part ; le vieux puits du village abandonné aussi (`village_abandonne.puits`)
            x, y = map(round, s.P(X, Y))
            if not (-120 < x < s.w+120 and -20 < y < s.h+170): continue
            ou = 'hors' if math.dist((X, Y), (55, 57)) < 8 else 'montagnes' if Y < 25 else 'port' if X < 45 else 'plaines'; q = DH.PIECES[sorte](1, ou); s.image(q[0], x, y, *q[1:]); l = q[0].getbbox(); s.pied_roc[max(0, y-34):max(0, y+12), max(0, x-(l[2]-l[0])//2):max(0, x+(l[2]-l[0])//2)] = True
    def carriere(s):
        """les éperons au pied des parois de la carrière et leurs bosses à piocher (`carriere.sites`) ; la pierre tombée reste devant"""
        if s.C.x1 < 58 or s.C.x0 > 78 or s.C.y0 > 19: return
        for k, (X, Y, g, l, haut, c) in enumerate(CR.sites()[0]):
            x, y = map(round, s.P(X, Y))
            if not (-150 < x < s.w+150 and -60 < y < s.h+260): continue
            s.rocher_(CR.eperon(g, l, haut, c), x, y, l); s.pied_roc[max(0, y-60):max(0, y+16), max(0, x-l):max(0, x+l)] = True
            if k % 3 == 1 and len(c) < 2: i = -1 if 1 in c else 1; s.image(R_.pierre(k), x+i*(l//2+10), y+16, R_.CX, R_.SOL)
        import chantier_carriere as CC
        for n, g, X, Y, l in PL.DECORS:      # ce que les carriers ont laissé
            x, y = map(round, s.P(X, Y))
            if -150 < x < s.w+150 and -40 < y < s.h+200: q = amas(g, int(g*.42), g % 9, 'roche', 0) if n == 'gravats' else CC.PIECES[n](g); s.image(q[0], x, y, *q[1:]); s.pied_roc[max(0, y-60):max(0, y+16), max(0, x-round(l*160)-8):max(0, x+round(l*160)+8)] = True
    def flaque(s, x, y, l, h):
        """un creux humide : une flaque plate, un bord de terre"""
        Y, X = np.mgrid[:s.h, :s.w]; e = ((X-x)/l)**2+((Y-y)/h)**2+.1*np.sin(X*.13+x)+.07*np.sin(X*.31); m = e < 1; s.im[(e < 1.22) & ~m & ~s.eau, :3] = (62, 56, 34); s.im[m, :3] = MG.EAU[2]; s.im[m & (np.sin(X*.21+Y*1.1)+np.sin(X*.07-Y*.8) > 1.1), :3] = MG.EAU[3]; s.im[m & (e > .84) & (Y < y), :3] = MG.EAU[1]
    def guets(s, ok, at):
        """les tours, les phares, les arbres et les rochers de guet (`guet.py`), là où le plan les met ; rien ne pousse devant"""
        import village_abandonne as VA; VA.hameau(s); import vie_ile; vie_ile.decors(s)
        for k, (nat, nom, X, Y) in enumerate(PL.TOURS):
            x, y = map(round, s.P(X, Y))
            if not (-900 < x < s.w+900 and -700 < y < s.h+800 if nat == 'geant' else -220 < x < s.w+220 and -60 < y < s.h+400): continue
            if nat == 'geant': VA.poser(s, x, y); continue      # l'arbre géant et les ruines du village abandonné
            l = {'geant': 150, 'guet': 50, 'phare': 80}.get(nat, 64); q = GU.piece(nat, (1 if Y < 26 else 0) if nat == 'guet' else 1+k % 2); s.pied_roc[max(0, y-70):max(0, y+(110 if nat == 'geant' else 40)), max(0, x-l):max(0, x+l)] = True
            if nat in ('b_roche', 'guet'): s.rocher_(q, x, y, 110) if nat == 'b_roche' else s.image(q[0], x, y, *q[1:])
            else: s.image(q[0], x, y, *q[1:])      # le phare est seul sur son sol : rien contre son pied, on en fait le tour (R, 28/12)
    def cachettes(s, ok, at):
        """au bout des sentiers des bandits, de quoi se cacher, selon le lieu (`cachettes.py`) ; à l'étang un mur de roseaux, au pré un roncier"""
        for k, (_, X, Y, nat) in enumerate(PL.POSTES):
            x, y = map(round, s.P(X, Y)); g = k % 2
            if not (-130 < x < s.w+130 and -80 < y < s.h+130): continue
            q = CH.piece(nat, g); s.pied_roc[max(0, y-50):max(0, y+34), max(0, x-84):max(0, x+84)] = True
            if q: s.rocher_(q, x, y+6, 110) if nat in ('roche', 'corde') else s.image(q[0], x, y+6, *q[1:])
            elif nat == 'eau':
                s.flaque(x, y+14, 62, 15)
                for i in range(15): a = math.pi*(.02+.96*i/14); b = 46+(i % 3)*7; s.mets(y+math.sin(a)*b*.42-6, lambda I, X=round(x-math.cos(a)*b), Y=round(y+math.sin(a)*b*.42-6), g=k*17+i: roseau(I, X, Y, g))
            else:
                for i, (dx, dy) in enumerate(((-54, -12), (52, -10), (-34, 12), (34, 14), (0, 22))): s.bat('buisson', x+dx, y+dy, 1, 'hors', 1)
    def marecage(s, ok, at):
        """le marais du port : le fer (une motte, sa mare rousse), l'arbre violet et ses voisins, la bruyère, les iris"""
        C = s.C; s.vase = np.zeros((s.h, s.w), bool)
        if C.x1 < 38 or C.x0 > 47 or C.y1 < 54 or C.y0 > 67: return
        m = C.doux(PL.MARAIS, r=.7) > .5; libre = m & ok & ~s.eau & ~PL.elargi(s.face|s.tab, 10); pris = np.zeros_like(m)
        for X, Y, c in MG.sites():
            x, y = map(round, s.P(X, Y))
            if -60 < x < s.w+60 and -60 < y < s.h+60: pris[max(0, y-34):max(0, y+30), max(0, x-52):max(0, x+52)] = True; s.mets(y+10, lambda I, x=x, y=y, c=c: 60 < x < I.width-60 and 70 < y < I.height-60 and MA.paire(I, x, y, c))
        s.pied_roc |= pris; ok &= ~pris; s.vase = m; C.roc = C.roc & ~m
        for r, x, y in s.semis(104, 61, .4):
            if at(libre, x, y) and not any(at(pris, x+a, y-b) for a in (-20, 0, 20) for b in (0, 30, 60, 84)) and all(at(ok, x+a, y+b) for a, b in ((-14, 0), (14, 0), (0, 10))): k = r.choice(('5F', '7A', '5F', '7C', '7B', '5F', '7D')); s.arbres_.append((x, y)); s.image(arbre_(k), round(x), round(y), A.CX, A.SOL)
        for r, x, y in s.semis(27, 62, .45):
            g = r.randint(0, 40); X, Y = round(x), round(y)
            if not at(libre, x, y) or at(pris, x, y) or not at(m, x, y+6): continue
            Y_, X_ = min(Y, s.h-1), min(X, s.w-1); n = PL.bruit(np.array([C.X[Y_, X_]]), np.array([C.Y[Y_, X_]]), .75, 63)[0]
            if n > .6: s.mets(Y, lambda I, X=X, Y=Y, g=g: MG.bruyere(I, X, Y, g))
            elif at(PL.elargi(s.eau, 30), x, y) and r.random() < .5 or r.random() < .05: s.mets(Y, lambda I, X=X, Y=Y, g=g: MG.iris(I, X, Y, g))
    def nes_au_pied(s, ok, at):
        """de loin en loin, au pied d'une haute falaise, un bloc tombé qu'un arbre a fendu (jamais seul au milieu d'un pré : R, 28/12)"""
        for x, y, mat, H_ in s.pieds:
            i = (x+s.gx)//560
            if mat != 'roche' or H_ < 70 or not 0 <= (x+s.gx)-(i*560+int(PV.tire(i, 3, 5)*400)+80) < 23 or PV.tire(i, (y+s.gy)//400, 7) > .5: continue
            y += 34
            if all(at(ok, x+a, y+b) for a in (-84, -42, 0, 42, 84) for b in (-14, 8)): s.rocher_(AR.piece(('chene', 'noueux')[i % 2] if s.C.Y[0, 0]*U+y > 26*U else 'noueux', i % 3), x, y, 130)
    def rocher_(s, q, x, y, l):
        """un rocher et sa place au sol : rien ne pousse dedans ; à son pied, quelques touffes, jamais un trait droit sur l'herbe"""
        x, y = round(x), round(y); s.image(q[0], x, y, *q[1:]); r = random.Random(x*7+y); al = np.array(q[0])[..., 3] > 0; bas = lambda a: int(np.nonzero(al[:, a-x+q[1]])[0].max())-q[2] if 0 <= a-x+q[1] < al.shape[1] and al[:, a-x+q[1]].any() else None; ys, xs = np.nonzero(al); s.pied_roc[max(0, y-34):max(0, y+int(ys.max())-q[2]+6), max(0, x+int(xs.min())-q[1]-9):max(0, x+int(xs.max())-q[1]+9)] = True
        for k in range(max(2, l//22)):
            a = round(x-l*.42+l*.84*(k+r.random()*.7)/max(1, l//22)); b = bas(a)
            if b is None: continue
            b += y+r.randint(3, 5)
            if 4 < a < s.w-4 and 12 < b < s.h-2 and s.vert[b, a]: s.mets(b, lambda I, a=a, b=b, g=r.randint(0, 40): herbe(I, a, b, g, s.S[b, a]))
    def sources(s):
        """une rivière ne commence pas au milieu d'un champ : elle sort de dessous un tas de rochers (x, y, largeur)"""
        o = []; mares = [PL.echantillon(p, .3) for p in getattr(PL, 'MARES', [])]
        for l, p in [(v[0], v[1]) for v in PL.RIV.values()]+[(.36, p) for p in PL.RUISSEAUX]:
            x, y = p[0]; X, Y = s.P(x, y)
            if 46 < x < 54 and 5.8 < y < 7: continue      # celles-là sortent du château des montagnes
            if not (-200 < X < s.w+200 and -200 < Y < s.h+200) or any(FA.PL._dans((x, y), m+[m[0]]) or min(math.dist((x, y), a) for a in m) < .5 for m in mares) or any(p is not v[1] and min(math.dist((x, y), a) for a in PL.echantillon(PL.lisse(v[1]), .2)) < v[0]*.6 for v in PL.RIV.values()): continue
            w = l*U; o += [(X-w*.42, Y+w*.02+8, int(w*.8)//10*10+10), (X+w*.44, Y+w*.06+8, int(w*.7)//10*10+10), (X+w*.02, Y-w*.1+4, int(w*1.05)//10*10+10)]
        return o
    def masse_roche(s, face, dur):
        """les massifs : de grands blocs, jamais plus hauts que la roche qu'ils ont derrière eux, la neige sur les hauteurs, et des pins qui sortent de la pierre"""
        M = s.C.mont & ~s.creux_ & ~PL.elargi(dur|s.tab, 20) & ~PL.elargi(s.mur_, 12) & ~face      # jamais un rocher contre une muraille : on en voit le pied
        if not M.any(): return
        from ile import loin_; N_, O_, E_ = loin_(M, 0, 1), loin_(M, 1, 1), loin_(M, 1, -1)
        creux = (PL.bruit(s.C.X, s.C.Y, 1.35, 77) > .55) & (np.minimum(np.minimum(N_, loin_(M, 0, -1)), np.minimum(O_, E_)) > 58); cote_ = PL.elargi((~s.C.terre & ~s.C.riv & ~s.C.lac)[s.nat][::16, ::16], 14); alt = lambda y, x: .5 if s.C.Y[int(y), 0] < (14 if s.C.X[0, int(x)] < 60 else 4.4) and not cote_[min(int(y)//16, cote_.shape[0]-1), min(int(x)//16, cote_.shape[1]-1)] else 0      # au bord de la mer, la neige ne tient pas
        dans = lambda m, x, y: 0 <= x < s.w and 0 <= y < s.h and m[int(y), int(x)]; cote = lambda x, y: min(O_[int(y), int(x)], E_[int(y), int(x)]); pris = []
        for r, x, y in s.semis(170, 19, .36):      # les pics : on les voit de loin, il y en a peu
            if not dans(M, x, y) or dans(creux, x, y): continue
            l, h = int(min(150, 2*cote(x, y)+30))//10*10, int(min(r.choice((150, 180, 210, 240)), N_[int(y), int(x)]*.8))//10*10
            if l < 90 or h < 100: continue
            g = r.randint(0, 5); s.rocher_(pic(l, h, g, alt(y, x)), x, y, l); pris.append((x, y, l))
        vus = []
        S_ = loin_(M, 0, -1)
        for pas, petit in ((68, 0), (34, 1)):      # au large au milieu, serrés tout autour : on ne passe que par les entrées
            for r, x, y in s.semis(pas, 20+petit, .3):
                if not dans(M, x, y) or dans(creux, x, y) or any(abs(x-a) < l*.42 and -26 < y-b < 8 for a, b, l in pris): continue
                n_, o_ = N_[int(y), int(x)], cote(x, y)
                if petit: l, h = 34, int(min(26, n_+10)); bon = min(n_, o_, S_[int(y), int(x)]) < 46
                else: l = int(min(r.choice((58, 76, 92, 108)), 2*o_+18)); h = min(r.choice((44, 60, 84, 112)), int(n_*.85)); bon = l > 44 and h > 30
                if not bon: continue
                for a, b in vus:      # un arbre sorti de la roche se voit : rien ne monte devant lui
                    if abs(x-a) < l*.5+30 and 0 < y-b < h+40: h = min(h, int(y-b-14))
                if h < 14: continue
                g = r.randint(0, 5); l, h = l//10*10, max(14, h//10*10)
                if not petit and l > 70 and n_ > 70 and o_ > 44 and r.random() < .3: vus.append((x, y)); q = AR.piece('pin blanc' if alt(y, x) else ('pin', 'noueux', 'pin', 'chene')[g % 4], g % 3)
                elif petit: l = r.choice((28, 38, 50)); q = amas(l, max(12, min(h, int(l*.5))), r.randint(0, 9), 'roche', .16)      # au bord du massif, des éboulis, jamais deux pareils
                else: q = gros(l, h, g, alt(y, x) if h > 40 else 0)
                s.rocher_(q, x, y, l)
        for r, x, y in s.semis(52, 23, .4):      # dans les creux
            if dans(M & creux & ~s.pied_roc, x, y) and r.random() < .7 and not any(abs(x-a) < 20 and abs(y-b) < 80 for a, b in s.arbres_[-40:]): s.arbres_.append((x, y)); s.image(arbre_(r.choice(('2E', '2B', '2C', '2A', '3F'))), round(x), round(y), A.CX, A.SOL)
    def qui(s, id_, x, y, vue='S', pas=None):
        """quelqu'un ; sur un pont, ses pieds sont sur le tablier"""
        import ponts as PO
        for nom, k, X, Y, ux, uy, L, hw in s.lesponts:
            if k == 't': continue      # à plat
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
        if R: m = s.masse(min(q[0] for q in R)-60, min(q[1] for q in R)-60, max(q[2] for q in R)+60, max(q[3] for q in R)+60); P = PO.ponton(m, R, s.dalles[m.y:m.y+m.h, m.x:m.x+m.w]); s.pose(m, 11)
        for k, (x, y, sens) in enumerate(PL.BARQUES):
            X, Y = s.P(x, y); ux, uy = PL.CAP[sens]
            if not (-80 < X < s.w+80 and -80 < Y < s.h+80): continue
            import barques as BA; im, ox, oy, (ax, ay) = BA.barque(sens, 3 if k in (3, 6) else k % 3, 'port' if y > 55 else None); X, Y = round(X), round(Y); al = np.array(im)[..., 3] > 0
            if not (-40 < X < s.w+40 and -70 < Y < s.h+70) or X-ox >= s.w or X-ox+im.width <= 0 or Y-oy >= s.h or Y-oy+im.height <= 0: continue
            C = np.zeros((s.h, s.w), bool); H_ = im.height; a, b = X-ox, Y-oy; B = max(0, a), max(0, b), min(s.w, a+im.width), min(s.h, b+H_); C[B[1]:B[3], B[0]:B[2]] = al[B[1]-b:B[3]-b, B[0]-a:B[2]-a]; C[:max(0, Y-BA.L//2-14)] = False
            s.fonce(PL.glisse(PL.glisse(C, 5).T, -9).T & ~C & s.eau, .68); o = PL.elargi(C, 2) & ~PL.elargi(C, 1) & s.eau; o[:max(0, Y-BA.L//2+12)] = False; s.im[o, :3] = EAU7[4][:3]; s.image(im, X, Y, ox, oy); a, b, z = X+ax, Y+ay, 0
            if P: p = min(P, key=lambda q: math.dist(q, (a, b))); math.dist(p, (a, b)) < 90 and s.mets(max(p[1], Y)+70, lambda I, a=a, b=b, z=z, p=p: amarre_(I, (a, b-z), (p[0], p[1]-15)))
    def rend(s):
        im = Image.fromarray(s.im).copy(); deja = getattr(s, 'omb_', np.zeros((s.h, s.w), bool)).copy()
        for y, _, f in sorted(s.L, key=lambda q: q[:2]):
            if y > -900: f(im); continue
            a = np.array(im); f(im); b = np.array(im); neuf = (a != b).any(-1)      # au sol : l'ombre d'une falaise, d'un mur, d'un pont ; deux ombres ne s'additionnent pas
            if y in (-999, -9e5): b[deja & neuf] = a[deja & neuf]; im.paste(Image.fromarray(b)); deja |= neuf
            else: deja &= ~neuf      # le bois du pont est au jour
        x0, y0, x1, y1 = s.cadre; a, b = s.P(x0, y0); return im.crop((round(a), round(b), round(a)+round((x1-x0)*U), round(b)+round((y1-y0)*U)))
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
@functools.lru_cache(None)
def touffe_roseau(g):
    """un bouquet de roseaux : des feuilles courbes, larges au pied, en pointe en haut, devant et derrière ; les massettes sur leur tige ; le pied dans l'eau"""
    r = random.Random(g); T = gam('14240e 2c4a1a 4c7426 749a34 a4c454'); M_ = gam('3a1c0a 6e3a16 9c5a26 c88444'); W_, H_ = 60, 56; im = Image.new('RGBA', (W_, H_)); px = im.load(); cx, sol = 30, 48
    def trace(S, c):
        for a, b in {(a+i, b+j) for a, b in S for i, j in ((0, 1), (1, 0), (-1, 0), (0, -1))}-set(S): 0 <= a < W_ and 0 <= b < H_ and px.__setitem__((a, b), (*T[0][:3], 255))
        for (a, b), t in S.items(): 0 <= a < W_ and 0 <= b < H_ and px.__setitem__((a, b), (*c[t][:3], 255))
    n = r.randint(8, 11); F = [((i+.5)/n*2-1+r.uniform(-.1, .1), i) for i in range(n)]; r.shuffle(F); tiges = {i for _, i in F[2:2+r.choice((1, 2, 2, 3))]}
    for rang, (u, i) in enumerate(F):
        tige = i in tiges; h = r.randint(26, 36) if tige else r.randint(15, 27)-abs(u)*5; c = u*(6 if tige else 13)+r.uniform(-1.5, 1.5); S = {}; t0 = 1 if rang < n*.4 else 2
        for k in range(int(h)):
            q = k/h; a = cx+u*8+c*q*q; w = 1 if tige or q > .62 else 2; b = sol-k+round(max(0, q-.8)*8*abs(u)) if not tige else sol-k
            for z in range(w): S[round(a)+z, round(b)] = min(4, t0+(z == w-1)+(q > .45))
        trace(S, T)
        if tige: a, b = round(cx+u*8+c), sol-int(h)+2; trace({(a+i, b+j): (3 if i > 0 and j < 3 else 2 if i > 0 else 1 if i < 0 else 2) for i in (-1, 0, 1) for j in range(0, 9)}, M_); trace({(a, b-3+j): 3 for j in range(2)}, T)
    a = np.array(im); M = a[..., 3] > 0; pied = M.copy(); pied[:sol-9] = False; q = random.Random(g+500)      # le pied (R, 27/12 : « pas de rupture nette quand c'est des tiges ») : chaque tige s'arrête à sa hauteur, et l'ombre est dessous
    for x in range(W_):
        if q.random() < .5: k = q.randint(1, 3); a[sol-k+1:sol+2, x] = 0
        elif q.random() < .5 and M[sol, x] and a[sol, x, :3].sum() > 150: a[sol+1, x] = a[sol, x]; a[sol+2, x] = (*T[0][:3], 255)
    M = a[..., 3] > 0; o = np.zeros_like(M); b_ = np.nonzero(pied.any(0))[0]
    for y, d0, d1 in ((sol-2, 1, 1), (sol-1, 0, 3), (sol, 1, 5), (sol+1, 3, 4), (sol+2, 6, 9)): o[y, max(0, b_.min()-3+d0):b_.max()+1-d1] = True
    a[o & ~M] = (0, 0, 0, 104); return Image.fromarray(a), cx, sol
def roseau(I, x, y, g): i, cx, cy = touffe_roseau(g % 14); poser(I, i, cx, cy, x, y)
def amarre_(I, a, b):
    """une amarre : une corde qui pend un peu, du taquet de la proue au pieu ; deux pixels de chanvre, un trait autour"""
    n = max(2, round(max(abs(a[0]-b[0]), abs(a[1]-b[1])))); L = [(round(a[0]+(b[0]-a[0])*k/n), round(a[1]+(b[1]-a[1])*k/n+7*(1-(2*k/n-1)**2))) for k in range(n+1)]; px = I.load(); W_, H_ = I.size
    def p(x, y, c): 0 <= x < W_ and 0 <= y < H_ and px.__setitem__((x, y), c)
    [p(x+i, y+j, (*N[:3], 255)) for x, y in L for i in (-1, 0, 1, 2) for j in (-1, 0, 1, 2) if (i, j) not in ((-1, -1), (2, 2), (-1, 2), (2, -1))]; [p(x+i, y+j, (216, 188, 128, 255) if j or i else (240, 220, 172, 255)) for x, y in L for i in (0, 1) for j in (0, 1)]
def haut_mur(k): return {'M': 83, 'P': 111}.get(k) or int(k)      # sur le chemin de ronde, au-dessus de la grande porte
def alt_(s, y): return .5 if s.C.Y[int(y), 0] < 14 else 0
def D_(E, W_): return E+np.abs(W_)
def lieu(x0, y0, x1, y1, gens=()):
    """un coin de l'île, tout ce que le plan y met (sans ses bâtiments) ; gens : (qui, x, y, vue), pour l'échelle"""
    c = Coin(x0, y0, x1, y1); [c.qui(i, *map(round, c.P(float(x), float(y))), vue, int(p[0]) if p and p[0] not in ('', None) else None) if len(p) < 2 else c.garde_haut(i, *c.P(float(x), float(y)), vue, haut_mur(p[1])) for i, x, y, vue, *p in gens]; c.remparts(); c.met_ponts(); c.met_pontons(); c.pousse(); c.bornes(); return c
if __name__ == '__main__':
    import time; t0 = time.time(); v = _v[1:]; c = lieu(*map(float, v[1:5]), [q.split(':') for q in v[6:]]); t1 = time.time(); a = c.rend().convert('RGB'); e = float(v[5]) if len(v) > 5 else 1; (a if e == 1 else a.resize((round(a.width*e), round(a.height*e)), 0 if e > 1 else Image.BOX)).save(v[0]); print(a.size, round(t1-t0, 1), round(time.time()-t1, 1))
