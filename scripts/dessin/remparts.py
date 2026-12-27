"""Les remparts : un tracé (à plat, debout ou à 45°), son épaisseur, sa hauteur. Des tours à chaque angle, une vraie porte (deux tours, une herse levée, des gardes au-dessus), et une règle : un mur qui finit descend en escalier, c'est par là qu'on monte.
Les créneaux et les corbeaux sont des blocs droits posés un par un, à pas entiers, centrés entre deux tours : ils sont tous pareils, même en biais (rien de penché, rien de coupé)."""
from masse import *
from facades import PAYS, LAUZE, CHAUME, BARDEAUX
from volumes import CHENE, FONCE, FER, NOIR, OR
E2, HM, HT, RT = 23, 92, 158, 44      # la demi-épaisseur du mur (deux gardes s'y croisent), sa hauteur (plus de trois hommes), celle d'une tour, son rayon
HP = HT-22                            # le chemin de ronde au-dessus d'une porte
STYLES = {'plaines': dict(m=MOELLON, tour='rond', toit=CHAUME), 'hors': dict(m=MOELLON, tour='octo', toit=None), 'montagnes': dict(m=TAILLE, tour='carre', toit=None), 'port': dict(m=PIERRE, tour='rond', toit=BARDEAUX)}
# les trois prédateurs des poules, un par royaume (décidé le 27/12) : la tête du renard, celle du vison, celle de l'aigle au bec crochu ; o : l'œil, le museau
BETES = {'plaines': ['X.........X', 'XX.......XX', 'XXX.....XXX', 'XXXXXXXXXXX', 'XXXXXXXXXXX', 'XXoXXXXXoXX', '.XXXXXXXXX.', '..XXXXXXX..', '...XXXXX...', '....XoX....'],
         'port': ['.XX.....XX.', 'XXXX...XXXX', 'XXXXXXXXXXX', '.XXXXXXXXX.', 'XXoXXXXXoXX', 'XXXXXXXXXXX', '.XXXXoXXXX.', '..XXXXXXX..', '...XXXXX...', '....XXX....'],
         'hors': ['......X......', '.XXXXXXXXXXX.', '.X....X....X.', '.X....X....X.', 'X.X...X...X.X', 'XXXX..X..XXXX', '.XX...X...XX.', '......X......', '....XXXXX....'],      # la guilde : la balance des marchands
         'montagnes': ['...XXXXXX...', '..XXXXXXXX..', '.XXXoXXXXXX.', 'XXXXXXXXXXX.', 'XXXXXXXXXXXX', 'X..XXXXXXXXX', 'X...XXXXXXXX', '....XXXXXXX.', '...XXXXXXXXX', '...X.XX.XX.X']}
def bete(c, dx, dz, pays, coul, ou, oeil=None):
    """la bête du royaume, peinte : (dx, dz) : à combien de son milieu"""
    B = BETES.get(pays)
    if not B: return c
    h, w = len(B), len(B[0]); G = np.array([[' X.o'.index(q) if q != '.' else 0 for q in l] for l in B]); i, j = (h//2-np.floor(np.asarray(dz)+.5)).astype(int), (np.floor(np.asarray(dx)+.5)+w//2).astype(int); o = ou & (i >= 0) & (i < h) & (j >= 0) & (j < w); v = np.where(o, G[np.clip(i, 0, h-1), np.clip(j, 0, w-1)], 0); c[v == 1] = np.broadcast_to(coul, c.shape)[v == 1]
    if oeil is not None: c[v == 3] = oeil
    return c
def or_(A, pli): pli = np.asarray(pli); c = arr(A)[np.where(pli < 0, 3, 4)].astype(float); return np.where((pli > 0)[..., None], c+(255-c)*.45, c)      # la bête brodée prend la lumière et les plis de l'étoffe
def mene(P, X, Y):
    """le long du tracé (T), à combien de l'axe (signé), et vers où regarde la face qu'on voit"""
    d = np.full(X.shape, 1e9); T, W, N_ = (np.zeros(X.shape) for _ in range(3)); t = 0.; n = len(P)-1
    for i, ((a, b), (c, e)) in enumerate(zip(P, P[1:])):
        l = math.hypot(c-a, e-b) or 1; ux, uy = (c-a)/l, (e-b)/l; k = (X-a)*ux+(Y-b)*uy; k2 = np.clip(k, 0, l); r = np.hypot(X-a-k2*ux, Y-b-k2*uy); g = r < d; d[g] = r[g]; T[g] = (t+k)[g] if n == 1 or i in (0, n-1) else (t+k2)[g]; W[g] = (-(X-a)*uy+(Y-b)*ux)[g]; N_[g] = -uy*(1 if ux > 0 else -1); t += l
    return d, T, W, N_, t
def distance(forme, X, Y, x, y): a, b = np.abs(X-x), np.abs(Y-y); return np.hypot(a, b) if forme == 'rond' else np.maximum(a, b) if forme == 'carre' else np.maximum(np.maximum(a, b), (a+b)*.7071)
def blocs(m, L, hx, hy):
    """des blocs droits : [(x, y)] leurs milieux, hx, hy : leur demi-taille"""
    o = np.zeros((m.h, m.w), bool)
    for x, y in L:
        x, y = round(x)-m.x, round(y)-m.y
        if x+hx >= 0 and y+hy >= 0: o[max(0, y-hy):y+hy+1, max(0, x-hx):x+hx+1] = True
    return o
def suite(a, b, c, d, w, pas, marge):
    """des milieux à pas entier le long d'un mur, décalés de w sur le côté, centrés entre ses deux bouts"""
    l = math.hypot(c-a, d-b); ux, uy = (c-a)/l, (d-b)/l; p = pas if abs(ux*uy) < .1 else round(pas*.7071)*1.41421; n = max(0, int((l-2*marge)/p)+1); return [(a+ux*(l/2+(k-(n-1)/2)*p)-uy*w, b+uy*(l/2+(k-(n-1)/2)*p)+ux*w) for k in range(n)]
def meurtriere(c, dx, z, h, ou):
    """une croix d'arbalète : le noir de la fente, un filet clair du côté du jour"""
    v, e = np.round(dx), np.abs(z-h); o = ou & ((np.abs(v) < 1) & (e < 9) | (np.abs(v) < 4) & (np.abs(z-h-2) < 1)); f = ou & ((v == -1) & (e < 9) & (np.abs(z-h-2) >= 1)); c[f] = c[f]*.62; c[o] = (14, 14, 20); return c
def banniere(c, dx, z, ou, pays, l=11, h=62, y0=88):
    """une étoffe pendue, à ses couleurs, deux pointes en bas, sa bête au milieu ; pendue à une barre de bois"""
    T, A = PAYS[pays]['tissu'], PAYS[pays]['accent']; v = np.round(dx); e = np.abs(v); b = y0-h+np.maximum(0, 6-np.abs(e-l*.5)*1.4)*0+np.where(e < l*.5, (l*.5-e)*1.2, (e-l*.5)*1.2)*.9; o = ou & (e <= l) & (z <= y0) & (z >= b)
    pli = np.where((v > 4) & (v < 8), 1, np.where((v < -6) | (v == 3) | (v == 9), -1, 0)); c[o] = ton(T, 2+pli[o]); g = o & (e > l-3) & (e < l); c[g] = arr(A)[np.clip(2+(v[g] > 0)-(z[g] < b[g]+9), 1, 3)]; h0 = o & (z > y0-4); c[h0] *= .7; c = bete(c, v, z-(y0-h*.42), pays, or_(A, np.where(v > 0, 1, np.where(v < -3, -1, 0))), o, arr(T)[0]); c[o & ((e == l) | (z < b+1))] = 0
    k = ou & (e <= l+3) & (z > y0) & (z <= y0+4); c[k] = arr(CHENE)[2]; c[k & (z > y0+3)] = 0; c[k & (z < y0+2)] = 0; c[k & (e > l+2)] = 0; return c
def drapeau(m, x, y, z, pays, l=30, h=18, g=90):
    """un drapeau au bout de son mât, qui flotte vers la gauche ; sa bête dessus"""
    X, Y = m.X, m.Y; x, y = round(x), round(y); T, A = PAYS[pays]['tissu'], PAYS[pays]['accent']; m.ajoute((np.abs(X-x) < 2) & (np.abs(Y-y) < 1), z-6, z+30, uni(CHENE, 2, 3), g); m.ajoute((np.abs(X-x) < 3) & (np.abs(Y-y) < 2), z+30, z+33, uni(OR, 3, 4), g+1)
    k = x-1-X; onde = np.where(k < 8, 0, np.where(k < 18, -1, np.where(k < 25, 0, 1))); fin = np.where(k > l-7, 0, 0); haut = z+28+onde; bas = haut-h+1
    def f(q):
        i = q['g'], q['x']; k_ = k[i]; pli = np.where(k_ < 9, 1, np.where((k_ > 13) & (k_ < 20), -1, 0)); c = ton(T, 2+pli); r = haut[i]-q['Z']; b_ = (r < 3) | (r > h-4); c[b_] = ton(A, 2+pli-(r > h-4))[b_]; return bete(c, -(k_-l*.5), q['Z']-(z+27-h/2+.5), pays, or_(A, pli), np.ones(len(k_), bool), arr(T)[0])
    m.ajoute((np.abs(Y-y) < 1) & (k >= 1) & (k <= l) & ~((k > l-6) & False), bas, haut, f, g+2)
def tour(m, x, y, r, h, style, pays, toit=True, fanion=True, etoffe=False):
    """une tour : un pied à deux marches, un fût ceint d'un cordon, des corbeaux, un parapet ; un toit pointu, ou des créneaux"""
    S = STYLES[style]; X, Y = m.X, m.Y; x, y = round(x), round(y); f = S['tour']; d = distance(f, X, Y, x, y); a = np.arctan2(X-x, Y-y+.01); carre = f == 'carre'; u = np.where(np.abs(X-x) > np.abs(Y-y), Y-y+900, X-x) if carre else a*r; nx = np.zeros(X.shape) if carre else np.sin(a); p = S['m']; k = 30+int(x*3+y) % 7*9
    e_ = 15 if toit and S['toit'] is not None else 9
    if f == 'octo': nx = np.where(np.abs(a) < math.pi/8, 0, np.sign(a)*.6)
    def face(q, u_, w_, c):
        dx, z = q['X']-x, q['Z']; o = q['face'] & (np.abs(q['nx']) < .75) & (q['Y'] > y); c[q['face'] & (z > h-e_-6)] *= .66
        if etoffe: return banniere(c, dx, z, o, pays, 11, 64, h-24)
        return meurtriere(c, dx, z, round(h*.68), o)
    m.ajoute(d <= r+6, 0, 9, macon(PIERRE, u*1.1, d, 9, 21), k, nx); m.ajoute(d <= r+3, 0, 17, macon(PIERRE, u*1.05, d, 8, 21), k, nx); m.ajoute(d <= r, 0, h-3, macon(p, u, d, 9, 21, plus=face), k+1, nx); m.ajoute(d <= r+2, round(h*.38), round(h*.38)+4, macon(p, u, d, 9, 26), k+2, nx)
    if carre: C = [(x+i*12, y+r+3) for i in range(-3, 4)]
    else: C = [(x+i*12, y+math.sqrt((r+3)**2-(i*12)**2)) for i in range(-3, 4)]
    couvert = toit and S['toit'] is not None; e_ = 15 if couvert else 9      # sous un toit : une seule assise, bien haute
    modele(m, C, 3, 2, h-e_-11, h-e_, p, 2, k+3); m.ajoute((d <= r+7) & ((d > r) | couvert), h-e_, h+(0 if couvert else 4), macon(p, u*1.12, d, 15 if couvert else 13, 26), k+4, nx)
    if toit and S['toit'] is not None: R = r+12; m.ajoute(d <= R, h, h+2+(R-d)*1.45, rangs(S['toit'], a, d, 7, 20, R), k+6, nx, pente=True); m.ajoute(np.hypot(X-x, Y-y) <= 3, h+R*1.45-6, h+R*1.45+5, uni(OR, 2, 3), k+7, np.clip((X-x)/3, -1, 1)); s_ = h+R*1.45+4
    else:
        m.ajoute(d <= r, h-9, h, macon(p, X-x, Y-y, 9, 21, dalle=(15, 23)), k+4, nx); c = r+3
        if carre: L = [(x+i*q, y+j*c) for i in (-1, 0, 1) for q in (c,) for j in (-1, 1)]+[(x+j*c, y) for j in (-1, 1)]+[(x+i*c*.5, y+j*c) for i in (-1, 1) for j in (-1, 1)]+[(x+j*c, y+i*c*.5) for i in (-1, 1) for j in (-1, 1)]
        else: L = [(x+c*math.sin(t), y+c*math.cos(t)) for t in [(i+.5)*math.pi/6 for i in range(12)]]
        modele(m, L, 5, 4, h+4, h+15, p, 2, k+7); s_ = h
    if fanion: drapeau(m, x, y, s_, pays)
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
    for ax, ay, g in arches: G.append((ax, ay, g, 0, 0, None))
    z0 = np.zeros(X.shape)
    for ax, ay, g in arches: e = np.abs(X-ax); z0 = np.where(e < g, 30+26*np.sqrt(np.clip(1-(e/g)**2, 0, 1)), z0)
    M = dans & ~trou; droit = ~descend; places, fentes = [], []; milieu = sum(b for _, b in P)/len(P)      # où sont les contreforts et les meurtrières de chaque pan, réguliers entre ses deux bouts
    for (a, b), (c, e) in zip(P, P[1:]):
        l = math.hypot(c-a, e-b); n = max(1, round((l-120)/150)); ux, uy = (c-a)/l, (e-b)/l; s_ = 1 if ux > 0 or ux == 0 and uy < 0 else -1
        for k in range(n+1): t = l/2+(k-n/2)*(l-150)/n if n > 0 and l > 260 else None; t is not None and places.append((a+ux*t, b+uy*t)); t is not None and k < n and (b+e)/2 > milieu-9 and fentes.append((a+ux*(t+(l-150)/n/2), b+uy*(t+(l-150)/n/2)))
    def orne(q, u, w, c):
        z = q['Z']; o = q['face'] & droit[q['g'], q['x']]; c[o & (z > haut-15)] *= .66
        for fx, fy in fentes: o2 = o & (np.abs(q['X']-fx) < 9); c = meurtriere(c, q['X']-round(fx), z, 50, o2) if o2.any() else c
        return c
    m.ajoute(M & (A <= E2+5), z0, np.minimum(H, 12), macon(PIERRE, T, W, 12, 23), 10, N_); m.ajoute(M & (A <= E2), z0, np.where(descend, H, haut-2), macon(p, T, W, 10, 21, plus=orne), 12, N_)
    loin_porte = np.ones(X.shape, bool); [loin_porte.__iand__(np.abs(X-gx)+np.abs(Y-gy)*.8 > g+100) for gx, gy, g, *_ in G]; B = lambda hx, hy: blocs(m, places, hx, hy) & M & (A > E2-2) & droit & loin_porte
    m.ajoute(B(11, 60) & (A <= E2+11), z0, 34, macon(p, T, W, 11, 24), 11, N_); m.ajoute(B(9, 60) & (A <= E2+6), z0, 62, macon(p, T, W, 10, 20), 11, N_)
    pres = np.zeros(X.shape, bool); [pres.__ior__(np.hypot(X-a, Y-b) < RT) for i, (a, b) in enumerate(P) if (tours is None or i in tours) and not (i == 0 and libre[0] or i == len(P)-1 and libre[1])]; C = M & droit & ~pres; seg = list(zip(P, P[1:]))
    J = lambda w, pas, g: [q for (a, b), (c, e) in seg for s_ in (-1, 1) for q in suite(a, b, c, e, s_*w, pas, g)]
    modele(m, J(E2+3, 12, RT+4), 2, 2, np.maximum(z0, haut-19), haut-9, p, 2, 13, C); m.ajoute(C & (A <= E2+6) & (A > E2-1), np.maximum(z0, haut-9), haut+4, macon(p, T, W, 13, 24), 14, N_); modele(m, J(E2+2, 24, RT+12), 5, 4, haut+4, haut+15, p, 2, 15, C)
    for gx, gy, g, ux, uy, t0 in G:
        if t0 is None: continue
        r = 42; gx, gy, g = round(gx), round(gy), round(g)
        if abs(ux) > .5: porte(m, gx, gy, g, r, p, style, pays)
        else:      # la porte de côté : une grosse tour au nord, un linteau, un pilier au sud d'où le mur remonte
            nord, sud = gy-g, gy+g; tour(m, gx, nord-r, r, HT, style, pays, fanion=True); e = np.abs(X-gx); w = Y-gy
            pil = np.maximum(e, np.abs(Y-sud-14)); m.ajoute(pil <= 20, 0, 10, macon(PIERRE, X-gx, w, 10, 19), 23); m.ajoute(pil <= 16, 0, 86, macon(p, X-gx, w, 10, 17), 24); m.ajoute(pil <= 19, 86, 90, macon(p, X-gx, w, 10, 19), 25); pont_ = (Y >= nord-8) & (Y < sud+24)
            # au-dessus de la route, une passerelle de bois : c'est de là qu'un garde lève la herse
            for k in (-13, 13): m.ajoute((np.abs(X-gx-k) < 3.4) & pont_, 90, 96, uni(FONCE, 2, 3), 26)
            m.ajoute((e < 18) & pont_, 96, 99, planches(CHENE, w, X-gx, 9), 27); m.ajoute((np.abs(e-17) < 1.6) & pont_, 111, 113, uni(FONCE, 2, 4), 28); m.ajoute((np.abs(e-17) < 2.4) & pont_ & (np.abs((w+900) % 34-17) < 2.4), 99, 115, uni(FONCE, 2, 4), 29)
    N = len(P)
    for i in range(N) if tours is None else tours:
        if (i == 0 and libre[0]) or (i == N-1 and libre[1]): continue
        x, y = P[i]; tour(m, x, y+(14 if STYLES[style]['tour'] != 'carre' else 8), RT, HT-10, style, pays)
def porte(m, gx, gy, g, r, p, style, pays):
    """la porte de face : deux tours, un corps haut entre les deux, une voûte à claveaux, la herse levée dont on ne voit que les pointes, sa bête sur la clef"""
    X, Y = m.X, m.Y; u = X-gx; w = Y-gy; e = np.abs(u); K = (e < g+8) & (np.abs(w) <= 30); arc = lambda k, o=0: 44+o*0+(46+o)*np.sqrt(np.clip(1-(e/(k+o))**2, 0, 1)); voute = np.where(e < g, arc(g), 0); h = HP
    def sombre(q, u_, w_, c): c[q['face'] & (q['Z'] > h-15)] *= .66; return c
    m.ajoute(K, voute, h-2, macon(p, u+7, w, 10, 21, plus=sombre), 20); t = np.arctan2((arc(g)-44)/46, u/g); ext = np.where(e < g+11, 44+58*np.sqrt(np.clip(1-(e/(g+11.5))**2, 0, 1)), 0); n = 19
    m.ajoute((e < g+5) & (np.abs(w-31) <= 1), np.where(e < g, voute, 30), np.maximum(ext, 44), lambda q: dict(id=np.floor(np.arctan2(np.maximum(0, q['Z']-44)/52, u[q['g'], q['x']]/(g+5))/math.pi*n).astype(int)+5, ton=3.+0*q['Z'], P=p, alea=(.3, .95)), 21)
    if pays in BETES: clef = (e <= 12) & (np.abs(w-34) <= 1); m.ajoute(clef, 84+np.maximum(0, e-6)*1.1, 112, lambda q: (lambda c: bete(c, u[q['g'], q['x']], q['Z']-100., pays, or_(PAYS[pays]['accent'], np.where(u[q['g'], q['x']] > 1, 1, np.where(u[q['g'], q['x']] < -3, -1, 0))), np.ones(len(c), bool), arr(PAYS[pays]['tissu'])[0]))(ton(PAYS[pays]['tissu'], 2+(u[q['g'], q['x']] > 7)-(u[q['g'], q['x']] < -7))), 25)
    C_ = (e < g+8) & (np.abs(w) <= 37); k = int((g-6)//12); modele(m, [(gx+i*12, gy+s_*33) for i in range(-k, k+1) for s_ in (-1, 1)], 2, 2, h-19, h-9, p, 2, 22); m.ajoute(C_ & (np.abs(w) > 29), h-9, h+4, macon(p, u+3, w, 13, 24), 23); k = int((g-4)//24); modele(m, [(gx+i*24, gy+s_*33) for i in range(-k, k+1) for s_ in (-1, 1)], 5, 4, h+4, h+15, p, 2, 24)
    F = lambda q: ton(FER, np.where((u[q['g'], q['x']].astype(int)+1200) % 12 == 1, 3, np.where((np.floor(q['Z']) % 16 == 15), 3, 1))); barre = (u.astype(int)+1200) % 12 < 4; pointe = np.abs((u.astype(int)+1200) % 12-1.5); m.ajoute((e < g) & (np.abs(w-20) < 1.6), np.maximum(58+pointe*3, 0)*1., 92, F, 19, plein=lambda z: (barre & (z >= 58+pointe*3) | ((z % 16 < 5) & (z > 62))) & (z < voute+2))
    for s_ in (-1, 1): tour(m, gx+s_*(g+r), gy+18, r, HT, style, pays, etoffe=True)
