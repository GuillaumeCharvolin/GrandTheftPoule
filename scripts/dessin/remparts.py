"""Les remparts, à n'importe quel angle : un tracé, son épaisseur, sa hauteur. Des tours à chaque angle, une vraie porte (deux tours, une herse levée, des gardes au-dessus), et une règle : un mur qui finit descend en escalier, c'est par là qu'on monte."""
from masse import *
from facades import PAYS, LAUZE, CHAUME, BARDEAUX
from volumes import CHENE, FONCE, FER, NOIR, OR
E2, HM, HT = 23, 78, 128      # la demi-épaisseur du mur (deux gardes s'y croisent), sa hauteur (presque trois hommes), celle d'une tour
STYLES = {'plaines': dict(m=MOELLON, tour='rond', toit=CHAUME), 'hors': dict(m=MOELLON, tour='octo', toit=None), 'montagnes': dict(m=TAILLE, tour='carre', toit=None), 'port': dict(m=PIERRE, tour='rond', toit=BARDEAUX)}
def mene(P, X, Y):
    """le long du tracé (T), à combien de l'axe (signé), et vers où regarde la face qu'on voit"""
    d = np.full(X.shape, 1e9); T, W, N_ = (np.zeros(X.shape) for _ in range(3)); t = 0.; n = len(P)-1
    for i, ((a, b), (c, e)) in enumerate(zip(P, P[1:])):
        l = math.hypot(c-a, e-b) or 1; ux, uy = (c-a)/l, (e-b)/l; k = (X-a)*ux+(Y-b)*uy; k2 = np.clip(k, 0, l); r = np.hypot(X-a-k2*ux, Y-b-k2*uy); g = r < d; d[g] = r[g]; T[g] = (t+k)[g] if n == 1 or i in (0, n-1) else (t+k2)[g]; W[g] = (-(X-a)*uy+(Y-b)*ux)[g]; N_[g] = -uy*(1 if ux > 0 else -1); t += l
    return d, T, W, N_, t
def distance(forme, X, Y, x, y): a, b = np.abs(X-x), np.abs(Y-y); return np.hypot(a, b) if forme == 'rond' else np.maximum(a, b) if forme == 'carre' else np.maximum(np.maximum(a, b), (a+b)*.7071)
def tour(m, x, y, r, h, style, pays, toit=True, fanion=True, etoffe=False):
    """une tour : un pied qui s'évase, un fût, une couronne qui déborde sur ses consoles ; un toit pointu, ou des créneaux"""
    S = STYLES[style]; X, Y = m.X, m.Y; f = S['tour']; d = distance(f, X, Y, x, y); a = np.arctan2(X-x, Y-y+.01); u = a*r if f != 'carre' else np.where(np.abs(X-x) > np.abs(Y-y), Y-y, X-x); nx = np.sin(a)*1. if f != 'carre' else np.zeros(X.shape); p = S['m']; k = 90+int(x+y) % 7
    if f == 'octo': nx = np.where(np.abs(a) < .4, 0, np.sign(a)*.6)
    def fente(q, u_, w_, c):
        z = q['Z']
        if etoffe: return banniere(q, u_, c, z, 0, pays, 9, 52, h-18)
        v = np.abs(u_-0) < 1.6; b = np.abs(u_) < 4.4; o = q['face'] & (np.abs(z-h*.62) < 13); c[o & b & (np.abs(z-h*.62) < 13)] = arr(p)[4]; c[o & v & (np.abs(z-h*.62) < 10)] = (16, 18, 24); return c
    m.ajoute(d <= r+5, 0, 14-np.maximum(0, d-r), macon(PIERRE, u, d, 7, 17), k, nx); m.ajoute(d <= r, 0, h, macon(p, u, d, plus=fente), k+1, nx)
    dents = np.floor((u+900)/8).astype(int) % 2 == 0; m.ajoute(d <= r+6, np.where((d <= r+1) | dents, h-14, h-8), h, macon(p, u, d, 8, 15), k+2, nx); bord = (d <= r+6) & (d > r-2)
    if toit and S['toit'] is not None: R = r+11; m.ajoute(d <= R, h+10+np.maximum(0, 0*d), h+10+(R-d)*1.35, rangs(S['toit'], a, d), k+4, nx); m.ajoute((d <= r-4), h, h+12, uni(FONCE, 1, 1), k+3, nx); sommet = h+10+R*1.35
    else: m.ajoute(bord & (np.floor((u+903)/11).astype(int) % 2 == 0), h, h+12, macon(p, u, d, 12, 30), k+3, nx); sommet = h
    if fanion: s_ = distance('rond', X, Y, x, y); m.ajoute(s_ <= 1.5, sommet-4, sommet+34, uni(FONCE, 2, 3), k+5); T = PAYS[pays]['tissu']; m.ajoute((np.abs(Y-y) < 1) & (X < x-1) & (X > x-26), sommet+20-(x-X)*.12, sommet+33-(x-X)*.32, lambda q: ton(T, 2+(np.floor((q['X']-x)/5) % 2)), k+6)
def banniere(q, u, c, z, u0, pays, l=8, h=40, y0=88):
    """une étoffe pendue sur une face, à ses couleurs, la pointe en bas"""
    T, A = PAYS[pays]['tissu'], PAYS[pays]['accent']; e = np.abs(u-u0); b = y0-h+np.where(e < l, (e)*.9, 0); o = q['face'] & (e <= l) & (z <= y0) & (z > b); c[o] = ton(T, 2+(u[o]-u0 > 2)-(u[o]-u0 < -4)); c[o & ((e > l-2.2) & (e < l-.8))] = arr(A)[2]; c[o & (e < 3) & (np.abs(z-(y0-15)) < 4-e)] = arr(A)[3]; c[o & (e > l-.8) | (o & (z < b+1.2))] = 0; c[q['face'] & (e <= l+2) & (np.abs(z-y0) < 1.6)] = arr(FONCE)[3]; return c
def rempart(m, P, style, pays, portes=(), libre=(True, True), tours=None, haut=HM, arches=()):
    """P : le tracé (en pixels) ; portes : [(x, y, demi-largeur)] ; libre : ses deux bouts descendent-ils en escalier ? ; tours : lesquels de ses angles en ont une"""
    if P[0] == P[-1]:      # une enceinte fermée : on la commence à un angle, jamais au milieu d'un mur (c'est là qu'est la porte)
        P = P[1:-1]+[P[1]] if abs((P[1][0]-P[0][0])*(P[-2][1]-P[0][1])-(P[1][1]-P[0][1])*(P[-2][0]-P[0][0])) < 9 else P; tours = tours or range(len(P)-1)
    S = STYLES[style]; X, Y = m.X, m.Y; p = S['m']; d, T, W, N_, L = mene(P, X, Y); A = np.abs(W); dans = (d <= E2+14) & (T >= 0) & (T <= L); long = haut*1.18; H = np.full(X.shape, float(haut))
    for bout, k in zip(libre, (T, L-T)):
        if bout: H = np.minimum(H, np.floor(k/9+1)*9/1.18)
    descend = H < haut-1; trou = np.zeros(X.shape, bool); G = []
    for gx, gy, g in portes:
        i = int(np.argmin([abs((e-b)*(gx-a)-(c-a)*(gy-b))/(math.hypot(c-a, e-b) or 1)+(0 if min(a, c)-9 <= gx <= max(a, c)+9 and min(b, e)-9 <= gy <= max(b, e)+9 else 1e6) for (a, b), (c, e) in zip(P, P[1:])])); (a, b), (c, e) = P[i], P[i+1]; l = math.hypot(c-a, e-b); ux, uy = (c-a)/l, (e-b)/l; t0 = sum(math.dist(*q) for q in zip(P[:i], P[1:i+1]))+(gx-a)*ux+(gy-b)*uy; G.append((gx, gy, g, ux, uy, t0))
        if abs(ux) > .5: trou |= np.abs(T-t0) < g
        else:      # une porte vue par le côté : au sud du passage, le mur redescend en escalier pour ne pas la cacher
            bas = 1 if uy > 0 else -1; k = (T-t0)*bas; trou |= (k > -g) & (k < g+16); H = np.where((k >= g+16) & (k < g+400), np.minimum(H, np.floor((k-g-16)/9+1)*9/1.05), H); descend |= (k >= g+16) & (H < haut-1)
    for ax, ay, g in arches: k = np.hypot(X-ax, Y-ay); trou_eau = (np.abs(X-ax) < g); dans &= True; G.append((ax, ay, g, 0, 0, None))
    z0 = np.zeros(X.shape)
    for ax, ay, g in arches: e = np.abs(X-ax); z0 = np.where(e < g, 30+26*np.sqrt(np.clip(1-(e/g)**2, 0, 1)), z0)
    M = dans & ~trou; t150 = (T-40) % 156; contre = (t150 < 26) & (A > E2) & (A <= E2+10) & ~descend
    def fentes(q, u, w, c): z = q['Z']; e = np.abs((u-40-91) % 156-0); e = np.minimum(e, 156-e); o = q['face'] & (np.abs(z-44) < 12) & (np.abs(q['nx']) < 2) & ~descend[q['g'], q['x']]; c[o & (e < 4.4)] = arr(p)[4]; c[o & (e < 1.6) & (np.abs(z-44) < 9)] = (16, 18, 24); return c
    m.ajoute(M & (A <= E2+5), z0, np.minimum(H, 13-np.maximum(0, A-E2)), macon(PIERRE, T, W, 7, 17), 10, N_); m.ajoute(M & contre, z0, 60-(A-E2)*1.6, macon(p, T, W, g=6), 11, N_); m.ajoute(M & (A <= E2), z0, np.where(descend, H, haut-2), macon(p, T, W, plus=fentes, dessus=p), 12, N_)
    pres = np.zeros(X.shape, bool); [pres.__ior__(np.hypot(X-a, Y-b) < 45) for i, (a, b) in enumerate(P) if (tours is None or i in tours) and not (i == 0 and libre[0] or i == len(P)-1 and libre[1])]; dents = np.floor(T/8).astype(int) % 2 == 0; C = M & ~descend & ~pres; m.ajoute(C & (A <= E2+5), np.maximum(z0, np.where((A <= E2) | dents, haut-13, haut-7)), haut, macon(p, T, W, 8, 15), 13, N_); m.ajoute(C & (A <= E2+5) & (A > E2-3) & (np.floor((T+5)/12).astype(int) % 2 == 0), haut, haut+12, macon(p, T, W, 12, 40), 14, N_)
    for gx, gy, g, ux, uy, t0 in G:
        if t0 is None: continue
        r = 36
        if abs(ux) > .5:      # la porte de face
            u = X-gx; w = Y-gy; e = np.abs(u); K = (e < g+8) & (np.abs(w) < 34); voute = np.where(e < g, 52+30*np.sqrt(np.clip(1-(e/g)**2, 0, 1)), 0); h = HT-14
            def fronton(q, u_, w_, c):
                z = q['Z']; a = np.sqrt((u_/g)**2+(np.maximum(0, z-52)/30)**2); o = q['face'] & (a > 1) & (a < 1.22) & (z > 50); c[o] = ton(TAILLE, 3-(np.floor(np.arctan2(z-52, u_)*7) % 2))[o]; return c
            m.ajoute(K, voute, h, macon(p, u, w, plus=fronton), 20); dents = np.floor((u+900)/8).astype(int) % 2 == 0; C_ = (e < g+8) & (np.abs(w) < 40); m.ajoute(C_, np.maximum(voute, np.where((np.abs(w) < 35) | dents, h-14, h-8)), h, macon(p, u, w, 8, 15), 21); m.ajoute(C_ & (np.abs(w) > 32) & (np.floor((u+904)/12).astype(int) % 2 == 0), h, h+12, macon(p, u, w, 12, 40), 22)
            herse = (e < g) & (np.abs(w-24) < 1.6); barre = np.floor(u+900).astype(int) % 9 < 3; m.ajoute(herse, np.maximum(40, voute-24), 82, lambda q: ton(FER, np.where((np.floor(q['X']-gx+900).astype(int) % 9) == 1, 3, 1)), 23, plein=lambda z: barre | ((z % 11 < 3) & (z > 46)) | (voute <= z))
            for k in (-1, 1): tour(m, gx+k*(g+r), gy+4, r, HT, style, pays, etoffe=True)
        else:      # la porte de côté : une grosse tour au nord, un linteau, un pilier au sud d'où le mur remonte
            nord, sud = gy-g, gy+g; tour(m, gx, nord-r, r, HT, style, pays, fanion=True); e = np.abs(X-gx); w = Y-gy
            pil = np.maximum(e, np.abs(Y-sud-13)); m.ajoute(pil <= 18, 0, 12, macon(PIERRE, X-gx, w, 7, 15), 23); m.ajoute(pil <= 14, 0, 80, macon(p, X-gx, w, 9, 15), 24); pont_ = (Y >= nord-8) & (Y < sud+26)
            # au-dessus de la route, une passerelle de bois : c'est de là qu'un garde lève la herse
            for k in (-13, 13): m.ajoute((np.abs(X-gx-k) < 3.4) & pont_, 80, 86, uni(FONCE, 2, 3), 25)
            m.ajoute((e < 17) & pont_, 86, 89, planches(CHENE, w, X-gx, 9), 26); m.ajoute((np.abs(e-16) < 1.6) & pont_, 101, 103, uni(FONCE, 2, 4), 27); m.ajoute((np.abs(e-16) < 2.4) & pont_ & (np.abs((w+900) % 34-17) < 2.4), 89, 105, uni(FONCE, 2, 4), 28)
            m.ajoute((e < 2) & (Y >= nord) & (Y < sud), 50, 80, uni(FER, 1, 2), 22, plein=lambda z: (np.floor(w+900).astype(int) % 11 < 3) | (z % 12 < 3) & (z > 56))
    N = len(P)
    for i in range(N) if tours is None else tours:
        if (i == 0 and libre[0]) or (i == N-1 and libre[1]): continue
        tour(m, *P[i], 34, HT-10, style, pays)
