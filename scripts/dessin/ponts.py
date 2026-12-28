"""Les ponts et les pontons. Un pont ne bouge jamais : il est à la taille de sa rivière et de sa route, et chacun a son allure (`ALLURES`), mais tous suivent la même construction :
un tablier qui monte un peu, des arches sous lesquelles on voit l'eau, des piles à bec, des garde-corps, quatre bornes. Un ponton est droit, sur des pieux."""
from masse import *
from facades import PAYS, LAUZE
from volumes import CHENE, FONCE, FER, NOIR, OR
from remparts import MOELLON, mene, STYLES, drapeau
import copies as K_, plan as PL
VIEUX = gam('24180f 46301c 6a4a2c 8c6840 ac8a5c')      # du bois lavé par la pluie
GRIS = gam('3c3a3c 5c5a5a 807e7a a4a298 c8c6b8'); FEU = gam('8c2c08 d86414 f8a828 ffe27a fffbe0')
# matière, monte (px), arches, garde-corps, bornes, pays
ALLURES = {'le pont du rocher': dict(m=MOELLON, monte=26, arches=3, garde='creneaux', borne='vasque', pays='hors'),
           'le pont de la guilde': dict(m=MOELLON, monte=20, arches=2, garde='bois', borne='lanterne', pays='hors', bois=1),
           'le grand pont des cascades': dict(m=TAILLE, monte=34, arches=3, garde='plein', borne='obelisque', pays='montagnes'),
           'le pont de la reine': dict(m=TAILLE, monte=22, arches=1, garde='balustre', borne='boule', pays='montagnes'),
           'le pont du roi': dict(m=TAILLE, monte=22, arches=1, garde='chaines', borne='vasque', pays='montagnes'),
           'le pont du port': dict(m=PIERRE, monte=24, arches=3, garde='cordes', borne='mat', pays='port', bois=1),
           **{f'le moulin-pont {i}': dict(m=MOELLON, monte=6, arches=0, garde='bois', borne='lanterne', pays='plaines', bois=1) for i in (1, 2, 3)},      # bas et plat : le moulin s'appuie dessus (`moulin_pont.py`)
           **{n: dict(m=MOELLON, monte=12, arches=1, garde='bois', borne='poteau', pays='hors', bois=1) for n in PL.PETITS},
           'le pont-levis': dict(m=CHENE, monte=3, arches=0, garde='', borne='', pays='plaines', bois=2),
           'le petit pont caché des bandits': dict(m=FONCE, monte=2, arches=0, garde='', borne='', pays='hors', bois=2),
           'le pont de corde': dict(m=CHENE, monte=-12, arches=0, garde='cordes', borne='poteau', pays='hors', bois=2)}
def hauteur(nom, t):
    """la hauteur du tablier ; t : de -1 (une rive) à 1 (l'autre)"""
    A = ALLURES[nom]; t = np.maximum(0, np.abs(t)-.05)/.95; return (6 if A['arches'] else 5)+A['monte']*(1-t*t) if A['monte'] > 0 else 14+A['monte']*(1-t*t)
def pont(m, nom, x, y, ux, uy, L, hw, eau):
    """x, y : son milieu (px) ; (ux, uy) : son sens ; L : sa longueur ; hw : sa demi-largeur"""
    x, y, hw = round(x), round(y), round(hw)      # des pièces copiées : tout ce qui se répète tombe sur un pixel entier
    A = ALLURES[nom]; X, Y = m.X, m.Y; T = (X-x)*ux+(Y-y)*uy; W = -(X-x)*uy+(Y-y)*ux; t = np.abs(T)/(L/2); a_ = np.abs(W); p = A['m']; bois = A.get('bois', 0); M = (t <= 1); nx = -uy*(1 if ux > 0 else -1); ch = hauteur(nom, t)
    n_arches = A['arches']; cache = nom == 'le petit pont caché des bandits'; sur = planches(VIEUX if cache else CHENE, T+L/2+3000, W, 10, 80) if bois else macon(p, T, W, 8, 17, dalle=(12, 23)); n = A['arches']; z0 = np.zeros(X.shape)
    if n:
        pas = L*.86/n; k = np.clip(np.floor((T+L*.43)/pas), 0, n-1); c = T+L*.43-(k+.5)*pas; r = pas/2-9; e = np.abs(c)/r; h = np.minimum(ch-9, 40); z0 = np.where((e < 1) & (np.abs(T) < L*.43), h*np.sqrt(np.clip(1-e*e, 0, 1)), 0)
        def flanc(q, u, w, c_): e2 = e[q['g'], q['x']]; z = q['Z']; v = q['face'] & (z < z0[q['g'], q['x']]+4.5) & (e2 < 1.08); c_[v] = ton(p, 4-(np.floor((u+900)/6) % 2))[v]; return c_
        m.ajoute(M & (a_ <= hw), z0, ch-2, macon(p, T, W, 7, 15, plus=flanc), 1, nx)
        for i in range(1, n):      # les piles, avec un bec de chaque côté pour fendre l'eau, et un refuge au-dessus
            ti = -L*.43+pas*i; s = np.abs(T-ti); bec = np.maximum(0, a_-hw); m.ajoute((s+bec*.62 < 14) & (a_ > hw-1), 0, ch[m.h//2, m.w//2]*.62 if 0 else np.maximum(8, ch-10-bec*.8), macon(p, W, T, 7, 13), 2, np.sign(T-ti)*.6, pente=True)
        M2 = M & (a_ <= hw); m.ajoute(M2, np.maximum(z0, ch-4), ch, sur, 3, nx, pente=True)
    else:
        jour = T+L/2
        if cache:      # deux troncs jetés d'une rive à l'autre, des planches de récupération : aucune n'a la même longueur, une est cassée, une manque
            k = np.floor(jour/10).astype(int); r_ = lambda g: H_[np.clip(k, 0, 96), g]; d_, g_ = hw-1-r_(3)*7, hw-1-r_(5)*7; n_ = int(L//10); casse = (k == n_*3//5) & (W < -hw*.1); trou = k == n_//3
            for c in (-.56, .56): m.ajoute((np.abs(T) <= L/2+4) & (np.abs(W-hw*c) < 5.5), 0, 6-((W-hw*c)/5.5)**2*2, planches(VIEUX, W, T, 6, 9000), 1, nx)
            m.ajoute(M & (W <= d_) & (W >= -g_) & ~casse & ~trou & (jour < L//10*10), ch-3, ch+np.round(r_(8)*1.4), sur, 3, nx, pente=True)
        else: m.ajoute(M & (a_ <= hw) & (jour % 13 < (10 if nom == 'le pont de corde' else 14)) & (jour < L//13*13), ch-3, ch, sur, 3, nx, pente=True)
        if not cache: m.ajoute((np.abs(np.abs(T)-L/2+1) < 5.5) & (a_ <= hw+3), 0, ch+2, planches(FONCE, W, T, 12, 9000), 4, nx)      # une grosse poutre à chaque bout : la route s'arrête contre elle
        if A['monte'] > 0 and not cache: [m.ajoute(M & (np.abs(a_-hw*.7) < 4), 0, ch-3, planches(FONCE, W, T, 9), 2, nx)]
    if nom == 'le pont-levis':      # des bandes de fer cloutées, une poutre de chaque côté, et les deux chaînes qui le relèvent
        for k in (.25, .74): m.ajoute(M & (np.abs(a_-hw*k) < 5), ch, ch+2, lambda q: ton(FER, np.where((np.floor(T[q['g'], q['x']]+900) % 26 < 3) & (np.abs(np.abs(W[q['g'], q['x']])-hw*(.25 if k < 0 else k)) < 9), 4, np.where(q['haut'], 2, 1))), 4, nx)
        m.ajoute(M & (a_ <= hw+3) & (a_ > hw-8), 0, ch+7, planches(FONCE, W, T, 9), 5, nx); u_ = (T+L*.22)/(L*.72+30); z_ = ch+7+u_*78; m.ajoute((u_ >= 0) & (u_ <= 1) & (np.abs(a_-hw+4) < 2), z_-2.4, z_+2.4, uni(FER, 1, 3), 9, nx, plein=lambda zz: np.floor((T+900)/4).astype(int) % 2 == 0); m.ajoute(M & (np.hypot(T+L*.22, a_-hw+4) < 6), ch+7, ch+10, uni(FER, 1, 2), 8, nx)
    g = A['garde']; M_ = M; M = M & (np.abs(T) < L/2-6) if A['borne'] in ('vasque', 'obelisque', 'boule') else M; b = M & (a_ <= hw) & (a_ > hw-9); u = T+900      # le parapet s'arrête contre son pilier
    if bois == 1: m.ajoute(M & (a_ <= hw+2) & (a_ > hw-6), ch, ch+4, planches(FONCE, W, T, 9), 4, nx)
    if g in ('plein', 'creneaux'):
        m.ajoute(b, ch, ch+13, macon(p, T, W, 7, 19, dalle=(12, 24)), 5, nx, pente=True)
        if g == 'creneaux': m.ajoute(b & (np.floor(u/17).astype(int) % 2 == 0) & (np.abs(T) < L/2-20), ch+13, ch+21, macon(p, T, W, 9, 30), 6, nx, pente=True)
        else: m.ajoute(M & (a_ <= hw+1) & (a_ > hw-10), ch+13, ch+16, uni(p, 2, 4), 6, nx, pente=True)
    if g == 'balustre':      # une semelle, des balustres ventrus à pas entier, une main courante en dalles
        k_ = int((L/2-20)//12); loc = [(round(x+i*12*ux-j*(hw-4)*uy), round(y+i*12*uy+j*(hw-4)*ux)) for i in range(-k_, k_+1) for j in (-1, 1)]; m.ajoute(M & (a_ <= hw+1) & (a_ > hw-10), ch, ch+2, macon(p, T, W, 9, 30, dalle=(14, 30)), 5, nx, pente=True)
        modele(m, loc, 2, 2, ch+2, ch+13, p, 2, 6); m.ajoute(M & (a_ <= hw+1) & (a_ > hw-10), ch+13, ch+17, macon(p, T+15, W, 9, 34, dalle=(14, 34)), 7, nx, pente=True)
    pieces = []; haut_ = lambda x_, y_: float(hauteur(nom, np.array([min(1., abs((x_-x)*ux+(y_-y)*uy)/(L/2))]))[0])
    if g in ('bois', 'cordes', 'chaines'):
        q = 34 if g == 'bois' else 52; s = np.abs((T+q*20) % q-q/2); P_ = FONCE if g != 'chaines' else p
        if g != 'chaines':      # le même piquet que partout, avec l'écorce des arbres
            for i in range(-20, 20):
                for j in (-1, 1):
                    if abs(tx := q*(i+.5)) < L/2-14: a, b_ = round(x+tx*ux-j*(hw-4)*uy), round(y+tx*uy+j*(hw-4)*ux); pieces.append((K_.piquet(22, 2.8), a, b_, round(haut_(a, b_))))
        else: m.ajoute(M & (np.abs(a_-hw+4) < 3.4) & (s < 3.4), ch, ch+(21 if g != 'chaines' else 24), uni(P_, 2, 4), 7, nx)
        if g == 'bois':
            for z in (9, 17): m.ajoute(M & (np.abs(a_-hw+4) < 1.6), ch+z, ch+z+2.4, uni(CHENE, 3, 4), 8, nx)
        else: f = 1-(s/(q/2))**2; z = ch+20-9*(1-(1-s/(q/2))**2)*0-9*np.clip(1-((q/2-s)/(q/2)), 0, 1)*0-9*(1-((q/2-s)/(q/2))**2)*(s > 0); cr = gam('4a3820 7a6034 b09054 d8bc80 f0dcac') if g == 'cordes' else FER; pl = (lambda zz: (np.floor((T+900)/3).astype(int) % 2 == 0)) if g == 'chaines' else None; m.ajoute(M & (np.abs(a_-hw+4) < 1.4), z-2, z, uni(cr, 2, 3), 8, nx, plein=pl)
    # les quatre bornes, à l'entrée et à la sortie
    B = A['borne']; feux = pieces
    for i in (-1, 1):
        for j in (-1, 1):
            if not B: continue
            tx, wy = i*(L/2+(6 if B in ('vasque', 'obelisque', 'boule') else -6)), j*(hw+(-4 if B in ('vasque', 'obelisque', 'boule') else 2 if B != 'mat' else 4)); bx, by = round(x+tx*ux-wy*uy), round(y+tx*uy+wy*ux); dx, dy = X-bx, Y-by; d = np.maximum(np.abs(dx), np.abs(dy)); r = np.hypot(dx, dy); cz = 6
            if B in ('vasque', 'obelisque', 'boule'):
                m.ajoute(d <= 13, 0, 10, macon(p, dx, dy, 10, 13), 20); hh = {'vasque': 34, 'obelisque': 84, 'boule': 30}[B]; m.ajoute(d <= 10, 10, hh if B != 'obelisque' else np.where(d <= 7, 66+(7-d)*2.4, 20), macon(p, dx, dy, 8, 11), 21, np.sign(dx)*(np.abs(dx) > np.abs(dy))*.6)
                if B == 'vasque': feux.append((K_.feu(), bx, by, 29))      # le feu est une pièce copiée (copies.feu)
                if B == 'obelisque': m.ajoute((d <= 7.6), 50, 56, uni(PAYS[A['pays']]['tissu'], 2, 3), 24); m.ajoute(d <= 7.6, 56, 58, uni(FER, 2, 3), 25)
                if B == 'boule':
                    m.ajoute(d <= 13, hh-3, hh, uni(p, 3, 4), 22); sphere(m, dx, dy, hh+7, 9.4, p, 23)
            elif B in ('poteau', 'lanterne'):      # planté dans l'herbe, pas dans le tablier : ceux du fond passent derrière les planches, ceux de devant passent devant et descendent jusqu'au sol (R, 28/12 : « le poteau lévite »)
                fond = j*ux < 0; o = hw+1+(1 if fond else 5)*abs(ux); a, b_ = round(x+i*(L/2-1)*ux-j*o*uy), round(y+i*(L/2-1)*uy+j*o*ux); h_, l_ = (48, 52)[not fond], 13 if B == 'poteau' else 9; feux.append((K_.poteau(h_, l_), a, b_, 0, -1 if fond else 7)); B == 'lanterne' and feux.append((K_.lanterne(), a, b_, h_-5, -1 if fond else 7))
            elif B == 'mat':
                hh = 104; m.ajoute(r <= 6, 0, 12, uni(FONCE, 1, 3), 20, np.clip(dx/5, -1, 1)); m.ajoute(r <= 4.4, 0, hh, uni(CHENE, 2, 4), 21, np.clip(dx/3, -1, 1))
                sphere(m, dx, dy, hh+4, 6.6, OR, 25); drapeau(m, bx, by, hh-34, A['pays'], g=93)      # le pavillon du royaume, à chaque coin
    return feux
def ponton(m, rects, quai=None):
    """des planches sur des pieux : [(x0, y0, x1, y1)] en pixels ; les planches vont en travers, la plus longue dimension est le sens de la marche"""
    fait = np.zeros(m.X.shape, bool); pieux = []
    for i, (x0, y0, x1, y1) in enumerate(rects):
        l, h = x1-x0, y1-y0; M = (m.X >= x0) & (m.X < x1) & (m.Y >= y0) & (m.Y < y1); long = l >= h; T, W = (m.X-x0, m.Y-(y0+y1)/2) if long else (m.Y-y0, m.X-(x0+x1)/2); hw = (h if long else l)/2; L = max(l, h); m.ajoute(M & ~fait, 6, 11, planches(CHENE, T, W, 10, 80), 3, 0)
        n = max(1, round(L/84)); d, DX, DY = np.full(M.shape, 1e9), np.zeros(M.shape), np.zeros(M.shape)      # les pieux : aux deux bouts, puis régulièrement ; aucun là où un autre ponton commence
        for k in range(n+1):
            for c in (-1, 1):
                u, v = min(L-7, max(7, k*L/n)), c*(hw+1); X, Y = (x0+u, (y0+y1)/2+v) if long else ((x0+x1)/2+v, y0+u)
                if quai is not None and not long and c > 0 and quai[int(min(m.h-1, max(0, Y-m.y))), int(min(m.w-1, max(0, X+8-m.x)))]: continue      # contre un quai de pierre : pas de pieu
                if not any(j != i and a-9 < X < e+9 and b-9 < Y < f+9 for j, (a, b, e, f) in enumerate(rects)): X, Y = round(X), round(Y); e_ = np.hypot(m.X-X, m.Y-Y); p_ = e_ < d; d, DX, DY = np.where(p_, e_, d), np.where(p_, m.X-X, DX), np.where(p_, m.Y-Y, DY); pieux.append((X, Y))
        m.ajoute(d <= 6, 0, 24, planches(FONCE, DX*3, DY, 9, debout=True), 5+i % 2); m.ajoute((d <= 7.6) & (d > 4), 12, 17, uni(gam('4a3820 7a6034 b09054 d8bc80 f0dcac'), 2, 3), 9); fait |= M
    return pieux
