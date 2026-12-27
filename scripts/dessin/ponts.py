"""Les ponts et les pontons. Un pont ne bouge jamais : il est à la taille de sa rivière et de sa route, et chacun a son allure (`ALLURES`), mais tous suivent la même construction :
un tablier qui monte un peu, des arches sous lesquelles on voit l'eau, des piles à bec, des garde-corps, quatre bornes. Un ponton est droit, sur des pieux."""
from masse import *
from facades import PAYS, LAUZE
from volumes import CHENE, FONCE, FER, NOIR, OR
from remparts import MOELLON, mene, STYLES
GRIS = gam('3c3a3c 5c5a5a 807e7a a4a298 c8c6b8'); FEU = gam('8c2c08 d86414 f8a828 ffe27a fffbe0')
# matière, monte (px), arches, garde-corps, bornes, pays
ALLURES = {'le pont du rocher': dict(m=MOELLON, monte=26, arches=3, garde='creneaux', borne='vasque', pays='hors'),
           'le pont de la guilde': dict(m=MOELLON, monte=20, arches=2, garde='bois', borne='lanterne', pays='hors', bois=1),
           'le grand pont des cascades': dict(m=TAILLE, monte=34, arches=3, garde='plein', borne='obelisque', pays='montagnes'),
           'le pont de la reine': dict(m=TAILLE, monte=22, arches=1, garde='balustre', borne='boule', pays='montagnes'),
           'le pont du roi': dict(m=TAILLE, monte=22, arches=1, garde='chaines', borne='vasque', pays='montagnes'),
           'le pont du port': dict(m=PIERRE, monte=24, arches=3, garde='cordes', borne='mat', pays='port', bois=1),
           'le pont-levis': dict(m=CHENE, monte=3, arches=0, garde='', borne='', pays='plaines', bois=2),
           'le petit pont caché des bandits': dict(m=FONCE, monte=2, arches=0, garde='', borne='', pays='hors', bois=2),
           'le pont de corde': dict(m=CHENE, monte=-12, arches=0, garde='cordes', borne='poteau', pays='hors', bois=2)}
def hauteur(nom, t):
    """la hauteur du tablier ; t : de -1 (une rive) à 1 (l'autre)"""
    A = ALLURES[nom]; return (6 if A['arches'] else 5)+A['monte']*(1-t*t) if A['monte'] > 0 else 14+A['monte']*(1-t*t)
def pont(m, nom, x, y, ux, uy, L, hw, eau):
    """x, y : son milieu (px) ; (ux, uy) : son sens ; L : sa longueur ; hw : sa demi-largeur"""
    A = ALLURES[nom]; X, Y = m.X, m.Y; T = (X-x)*ux+(Y-y)*uy; W = -(X-x)*uy+(Y-y)*ux; t = np.abs(T)/(L/2); a_ = np.abs(W); p = A['m']; bois = A.get('bois', 0); M = (t <= 1); nx = -uy*(1 if ux > 0 else -1); ch = hauteur(nom, t)
    sur = planches(CHENE if nom != 'le petit pont caché des bandits' else FONCE, T, W, 11 if bois == 1 else 13, 90) if bois else macon(p, T, W, 8, 17, dalle=(12, 23)); n = A['arches']; z0 = np.zeros(X.shape)
    if n:
        pas = L*.86/n; k = np.clip(np.floor((T+L*.43)/pas), 0, n-1); c = T+L*.43-(k+.5)*pas; r = pas/2-9; e = np.abs(c)/r; h = np.minimum(ch-9, 40); z0 = np.where((e < 1) & (np.abs(T) < L*.43), h*np.sqrt(np.clip(1-e*e, 0, 1)), 0)
        def flanc(q, u, w, c_): e2 = e[q['g'], q['x']]; z = q['Z']; v = q['face'] & (z < z0[q['g'], q['x']]+4.5) & (e2 < 1.08); c_[v] = ton(p, 4-(np.floor((u+900)/6) % 2))[v]; return c_
        m.ajoute(M & (a_ <= hw), z0, ch-2, macon(p, T, W, 7, 15, plus=flanc), 1, nx)
        for i in range(1, n):      # les piles, avec un bec de chaque côté pour fendre l'eau, et un refuge au-dessus
            ti = -L*.43+pas*i; s = np.abs(T-ti); bec = np.maximum(0, a_-hw); m.ajoute((s+bec*.62 < 14) & (a_ > hw-1), 0, ch[m.h//2, m.w//2]*.62 if 0 else np.maximum(8, ch-10-bec*.8), macon(p, W, T, 7, 13), 2, np.sign(T-ti)*.6)
        M2 = M & (a_ <= hw); m.ajoute(M2, np.maximum(z0, ch-4), ch, sur, 3, nx)
    else:
        m.ajoute(M & (a_ <= hw) & (np.floor(T+900) % 13 < (10 if nom == 'le pont de corde' else 14)), ch-3, ch, sur, 3, nx)
        if A['monte'] > 0: [m.ajoute(M & (np.abs(a_-hw*.7) < 4), 0, ch-3, planches(FONCE, W, T, 9), 2, nx)]
    if nom == 'le pont-levis':      # des bandes de fer cloutées, une poutre de chaque côté, et les deux chaînes qui le relèvent
        for k in (.25, .74): m.ajoute(M & (np.abs(a_-hw*k) < 5), ch, ch+2, lambda q: ton(FER, np.where((np.floor(T[q['g'], q['x']]+900) % 26 < 3) & (np.abs(np.abs(W[q['g'], q['x']])-hw*(.25 if k < 0 else k)) < 9), 4, np.where(q['haut'], 2, 1))), 4, nx)
        m.ajoute(M & (a_ <= hw+3) & (a_ > hw-8), 0, ch+7, planches(FONCE, W, T, 9), 5, nx); u_ = (T+L*.22)/(L*.72+30); z_ = ch+7+u_*78; m.ajoute((u_ >= 0) & (u_ <= 1) & (np.abs(a_-hw+4) < 2), z_-2.4, z_+2.4, uni(FER, 1, 3), 9, nx, plein=lambda zz: np.floor((T+900)/4).astype(int) % 2 == 0); m.ajoute(M & (np.hypot(T+L*.22, a_-hw+4) < 6), ch+7, ch+10, uni(FER, 1, 2), 8, nx)
    g = A['garde']; b = M & (a_ <= hw) & (a_ > hw-9); u = T+900
    if bois == 1: m.ajoute(M & (a_ <= hw+2) & (a_ > hw-6), ch, ch+4, planches(FONCE, W, T, 9), 4, nx)
    if g in ('plein', 'creneaux'):
        m.ajoute(b, ch, ch+13, macon(p, T, W, 7, 19, dalle=(12, 24)), 5, nx)
        if g == 'creneaux': m.ajoute(b & (np.floor(u/17).astype(int) % 2 == 0), ch+13, ch+21, macon(p, T, W, 9, 30), 6, nx)
        else: m.ajoute(M & (a_ <= hw+1) & (a_ > hw-10), ch+13, ch+16, uni(p, 2, 4), 6, nx)
    if g == 'balustre': m.ajoute(b & (np.floor(u/5).astype(int) % 2 == 0), ch, ch+12, uni(p, 2, 3), 5, nx); m.ajoute(M & (a_ <= hw+1) & (a_ > hw-10), ch+12, ch+16, uni(p, 3, 4), 6, nx)
    if g in ('bois', 'cordes', 'chaines'):
        q = 34 if g == 'bois' else 52; s = np.abs((T+q*20) % q-q/2); P_ = FONCE if g != 'chaines' else p; m.ajoute(M & (np.abs(a_-hw+4) < 3.4) & (s < 3.4), ch, ch+(21 if g != 'chaines' else 24), uni(P_, 2, 4), 7, nx)
        if g == 'bois':
            for z in (9, 17): m.ajoute(M & (np.abs(a_-hw+4) < 1.6), ch+z, ch+z+2.4, uni(CHENE, 3, 4), 8, nx)
        else: f = 1-(s/(q/2))**2; z = ch+20-9*(1-(1-s/(q/2))**2)*0-9*np.clip(1-((q/2-s)/(q/2)), 0, 1)*0-9*(1-((q/2-s)/(q/2))**2)*(s > 0); cr = gam('4a3820 7a6034 b09054 d8bc80 f0dcac') if g == 'cordes' else FER; pl = (lambda zz: (np.floor((T+900)/3).astype(int) % 2 == 0)) if g == 'chaines' else None; m.ajoute(M & (np.abs(a_-hw+4) < 1.4), z-2, z, uni(cr, 2, 3), 8, nx, plein=pl)
    # les quatre bornes, à l'entrée et à la sortie
    B = A['borne']; feux = []
    for i in (-1, 1):
        for j in (-1, 1):
            if not B: continue
            tx, wy = i*(L/2-6), j*(hw+(2 if B != 'mat' else 4)); bx, by = x+tx*ux-wy*uy, y+tx*uy+wy*ux; dx, dy = X-bx, Y-by; d = np.maximum(np.abs(dx), np.abs(dy)); r = np.hypot(dx, dy); cz = 6
            if B in ('vasque', 'obelisque', 'boule'):
                m.ajoute(d <= 13, 0, 10, macon(p, dx, dy, 10, 13), 20); hh = {'vasque': 34, 'obelisque': 84, 'boule': 30}[B]; m.ajoute(d <= 10, 10, hh if B != 'obelisque' else np.where(d <= 7, 66+(7-d)*2.4, 20), macon(p, dx, dy, 8, 11), 21, np.sign(dx)*(np.abs(dx) > np.abs(dy))*.6)
                if B == 'vasque': m.ajoute(r <= 13, hh-2, hh+6-(r < 10)*3, uni(FER, 1, 1), 22, np.clip(dx/9, -1, 1)); feux.append((bx, by, hh+3))
                if B == 'obelisque': m.ajoute((d <= 7.6), 50, 56, uni(PAYS[A['pays']]['tissu'], 2, 3), 24); m.ajoute(d <= 7.6, 56, 58, uni(FER, 2, 3), 25)
                if B == 'boule': m.ajoute(d <= 13, hh-3, hh, uni(p, 3, 4), 22); m.ajoute(r <= 9, hh, hh+2+2*np.sqrt(np.clip(81-r*r, 0, 81)), lambda q, dx=dx, dy=dy, p=p: ton(p, 2+(dx[q['g'], q['x']]-dy[q['g'], q['x']]*.3 > 1)+(dx[q['g'], q['x']] > 5)*0-(dx[q['g'], q['x']] < -5)), 23)
            elif B in ('mat', 'poteau', 'lanterne'):
                hh = {'mat': 104, 'poteau': 40, 'lanterne': 46}[B]; m.ajoute(r <= 6, 0, 12, uni(FONCE, 1, 3), 20, np.clip(dx/5, -1, 1)); m.ajoute(r <= (4.4 if B == 'mat' else 3.8), 0, hh, uni(CHENE, 2, 4), 21, np.clip(dx/3, -1, 1))
                if B == 'mat': T_ = PAYS[A['pays']]['tissu']; A2 = PAYS[A['pays']]['accent']; m.ajoute((np.abs(dy) < 1.2) & (dx < -3) & (dx > -44), hh-34-dx*.05*0+(-dx-3)*.33, hh-4-(-dx-3)*.33, lambda q, dx=dx, hh=hh: ton(T_, 2+(np.floor((dx[q['g'], q['x']]+80)/7) % 2)), 24); m.ajoute(r <= 6, hh-2, hh+2, uni(OR, 2, 3), 25); m.ajoute((np.abs(dy) < 1.6) & (np.abs(dx) < 15), hh-40, hh-37, uni(FONCE, 2, 3), 22)
                if B == 'lanterne': m.ajoute(r <= 5.4, hh, hh+2, uni(NOIR, 1, 2), 22); m.ajoute(r <= 4.4, hh+2, hh+11, uni(FEU, 3, 3), 23); m.ajoute(r <= 6.6, hh+11, hh+17-r*.9, uni(NOIR, 1, 2), 24)
    return feux
def barque(m, x, y, ux, uy, var=0, bande=None):
    """une barque de pêche, dans n'importe quel sens (ux, uy : vers sa proue) : une longue coque à clins, trois bancs, deux rames couchées ; var 1 : un filet à l'arrière, var 2 : une voile roulée ; bande : la couleur du bord"""
    L, hw = 124, 20; T = (m.X-x)*ux+(m.Y-y)*uy; W = -(m.X-x)*uy+(m.Y-y)*ux; t = T/(L/2); nx = -uy*np.sign(W)*1. if abs(uy) > .5 else 0; a = np.clip((t+.2)/1.2, 0, 1); b = np.clip((-.2-t)/.8, 0, 1); w = hw*np.where(t > -.2, 1-a**2.5, 1-.3*b*b); D_ = np.abs(W); C = (np.abs(t) <= 1) & (D_ <= w)
    bord = C & ((D_ > w-3.4) | (T < -L/2+4) | (T > L/2-9)); zb = 13+8*np.clip(t, 0, 1)**2+3*np.clip(-t, 0, 1)**2; dans = C & ~bord
    m.ajoute(bord, 0, zb-4, planches(CHENE, T, W, 60, 200, 11), 1, nx); m.ajoute(bord, zb-4, zb, uni(FONCE, 2, 3), 2, nx); m.ajoute(bord, zb, zb+2, uni(bande or CHENE, 2 if bande else 3, 3 if bande else 4), 3, nx); m.ajoute(dans, 0, 3, planches(FONCE, W, T, 8, 90, 7), 4)
    for c in (-30, 2, 32): m.ajoute(dans & (np.abs(T-c) < 4.5), 8, 11, uni(CHENE, 1, 3), 5)
    for k in (-1, 1):      # les rames, posées sur les bancs
        e = np.abs(W-k*(6-T*.05)); m.ajoute(dans & (T > -42) & (T < 20) & (e < 1.3), 11, 13, uni(CHENE, 2, 4), 7); m.ajoute(dans & (T >= 20) & (T < 42) & (e < 3.2), 11, 13, uni(CHENE, 1, 3), 7)
    if var == 1: q = np.hypot((T+45)/11, W/10); F = gam('20303c 3c5464 5c7c8c 88a8b4 b8d0d4'); m.ajoute(dans & (q < 1), 3, 6+7*np.sqrt(np.clip(1-q*q, 0, 1)), lambda z: ton(F, 1+((np.floor((T+W)[z['g'], z['x']]/3)+np.floor((T-W)[z['g'], z['x']]/3)) % 2).astype(int)+z['haut']), 8)
    if var == 2:
        V_ = gam('7a6a50 a89878 d0c4a4 ece4cc fcf8ec'); e = np.abs(W); m.ajoute(dans & (T > -44) & (T < 12) & (e < 4.6-np.abs(T+16)*.06), 11, 18, lambda z: ton(V_, np.where(np.floor(T[z['g'], z['x']]+900) % 13 < 2, 1, 2+z['haut'])), 11)
    return C, (x+ux*(L/2-7), y+uy*(L/2-7), 24)
def ponton(m, rects):
    """des planches sur des pieux : [(x0, y0, x1, y1)] en pixels ; les planches vont en travers, la plus longue dimension est le sens de la marche"""
    fait = np.zeros(m.X.shape, bool); pieux = []
    for i, (x0, y0, x1, y1) in enumerate(rects):
        l, h = x1-x0, y1-y0; M = (m.X >= x0) & (m.X < x1) & (m.Y >= y0) & (m.Y < y1); long = l >= h; T, W = (m.X-x0, m.Y-(y0+y1)/2) if long else (m.Y-y0, m.X-(x0+x1)/2); hw = (h if long else l)/2; L = max(l, h); m.ajoute(M & ~fait, 6, 11, planches(CHENE, T, W, 10, 80), 3, 0)
        n = max(1, round(L/84)); d = np.full(M.shape, 1e9)      # les pieux : aux deux bouts, puis régulièrement ; aucun là où un autre ponton commence
        for k in range(n+1):
            for c in (-1, 1):
                u, v = min(L-7, max(7, k*L/n)), c*(hw+1); X, Y = (x0+u, (y0+y1)/2+v) if long else ((x0+x1)/2+v, y0+u)
                if not any(j != i and a-9 < X < e+9 and b-9 < Y < f+9 for j, (a, b, e, f) in enumerate(rects)): d = np.minimum(d, np.hypot(m.X-X, m.Y-Y)); pieux.append((X, Y))
        m.ajoute(d <= 6, 0, 24, planches(FONCE, W*3, T, 9, debout=True), 5+i % 2); m.ajoute((d <= 7.6) & (d > 4), 12, 17, uni(gam('4a3820 7a6034 b09054 d8bc80 f0dcac'), 2, 3), 9); fait |= M
    return pieux
