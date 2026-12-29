"""Le cachot de la place forte (R, 29/12 : le puits géant, « ça peut être bien réalisé franchement, et oui ce serait original, mais oublie pas de penser aussi à l'aspect interieur du batiment »).
Le plan, le même dehors et dedans : un anneau = dix parts de 36° : huit cellules, l'escalier au fond (au nord), l'entrée devant (au sud). Le premier anneau est au niveau du sol ; chaque palier en creuse un de plus dessous : 8, 16, 24 prisonniers.
Devant, le châtelet : la salle de garde et le coffre des saisies, on y passe forcément. À gauche, la tour du geôlier. À droite, la grue : elle descend dans la cage les prisonniers assommés et la soupe.
Repère : (0, 0) = le milieu du puits, au sol. À l'écran : y = Y - Z. python3 cachot.py <palier> [<png>] : rangé dans `art/batiments/`"""
import sys; sys.dont_write_bytecode = True
from maisons_du_roi import *
K = .62
TAILLES = {1: dict(R=122, e=20, n=1), 2: dict(R=146, e=25, n=2), 3: dict(R=180, e=30, n=3)}; HR = 60; H = 64
TERRE = gam('1a120e 2e2018 4a3626 6a5038 8c6e4e')
def arche_(du, v, w, h, b=0): return (np.abs(du) < w+b) & (v > -1) & ((v < h-w) | (np.hypot(du, v-(h-w)) < w+b))
@functools.lru_cache(None)
def puits(palier):
    """le dedans du puits, vu d'en haut : la paroi du nord et ses cellules, les galeries, le fond ; rend l'image et où est son (0, 0)"""
    T = TAILLES[palier]; R, n = T['R'], T['n']; gal = 17; Rg = R-gal; zf = H-n*HR; ox, oy = R+3, round(K*R)+H+3; h, w = oy+round(K*R)-H+4, 2*R+6; Yp, Xp = np.mgrid[:h, :w]; X = Xp-ox+.5; S = Yp-oy+.5
    trou = np.hypot(X, (S+H)/K) < R; V = -1e6; Yw = -K*np.sqrt(np.maximum(0, R*R-X*X)); zw = Yw-S; Z = np.where((zw <= H) & (zw >= zf) & (np.abs(X) < R), zw, V); Q = np.where(Z > V, 1, 0); N_ = np.zeros((h, w), int)
    for i in range(1, n):
        zg = H-i*HR; r = np.hypot(X, (S+zg)/K); m = (r < R) & (r >= Rg) & (zg > Z); Z[m] = zg; Q[m] = 2; N_[m] = i; Yf = -K*np.sqrt(np.maximum(0, Rg*Rg-X*X)); z = Yf-S; m = (np.abs(X) < Rg) & (z <= zg) & (z > zg-7) & (z > Z); Z[m] = z[m]; Q[m] = 3; N_[m] = i
    m = (np.hypot(X, (S+zf)/K) < R) & (zf > Z); Z[m] = zf; Q[m] = 4; Y = S+Z
    # la lumière : ce que le bord du puits laisse passer
    dd = (H-Z)/.78; lit_f = np.hypot(X+.3*dd, (Y+.55*dd)/K) < R; lit_h = np.hypot(X+.5*dd, (Y-.36*dd)/K) < R; a = np.zeros((h, w, 4), np.uint8); C, B, F = rgb(CREME), rgb(SOMBRE), rgb(FER)
    if palier == 1: C, B = rgb(CHENE), rgb(gam('2a1a0e 4a2e18 6a4426 8a5c34 aa7844'))
    BAR = F if palier == 3 else rgb(gam('1e130c 382214 54351f 7c5434 a87c4c')); GAL = C if palier == 3 else rgb(CHENE)
    # la paroi
    ang = np.degrees(np.arcsin(np.clip(X/R, -1, 1))); u = np.radians(ang)*R; sc = 1/np.maximum(np.cos(np.radians(ang)), .2); i_ = np.clip(np.floor((H-Z)/HR).astype(int), 0, n-1); v = Z-(H-(i_+1)*HR); s = np.round(ang/36).astype(int); du = np.radians(ang-36*s)*R; cel = (np.abs(s) >= 1) & (np.abs(s) <= 2)
    if palier == 1: f1, j1 = VO.bois(v+60., u+500, 3, 9); d, j = np.minimum(f1, 0)+(np.floor((u+500)/9).astype(int) % 3 == 0)*0, j1
    else: d, j = maconnerie(u+900, v+100+i_*60, 11, 8, 17)
    pro = lit_f*1-(i_ == 2)*1; tor = np.minimum.reduce([np.hypot(u-np.radians(q)*R, (v-36)*1.1) for q in (-54, -18, 18, 54)]); t = 1+d+pro+(tor < 15)*1; q = B[np.clip(np.where(j, 0, t), 0, 4)]
    du2 = np.minimum.reduce([np.abs(u-np.radians(p_)*R) for p_ in (-90, -54, -18, 18, 54, 90)]); pil = (du2 < 7) & (v > 0); d3, j3 = maconnerie(u*0+3, v*1., 5, 10, 99); q = np.where(pil[..., None], C[np.clip(np.where(np.floor(v) % 10 == 0, 1, 2+pro+(tor < 13)-(du2 > 5)), 0, 4)], q); q = np.where((np.abs(du2-7) < .55*sc)[..., None], 0, q)      # les piliers entre deux cellules
    hw, hh = 13.5, 41; m = cel & arche_(du, v, hw, hh, 6.5); an = np.degrees(np.arctan2(v-(hh-hw), du)); q = np.where(m[..., None], C[np.clip(np.where((an % 26 < 4) & (v > hh-hw) | (v < hh-hw) & (np.floor(v) % 9 == 0), 1, 2+pro+(np.floor(an/26) % 2 == 0)), 0, 4)], q); m = cel & arche_(du, v, hw, hh, 6.5+.7*sc) & ~arche_(du, v, hw, hh, 6.5); q = np.where(m[..., None], 0, q)
    m = cel & arche_(du, v, hw, hh, .8*sc); q = np.where(m[..., None], 0, q); m = cel & arche_(du, v, hw, hh); D0 = rgb(gam('0e0a0c 1c1416 2e2222 443430 5c483e')); PA = rgb(gam('4a3410 7c5a1c a8802c cca848 ecd078')); fond = D0[np.clip(3-np.floor(np.hypot(du*.9, v-24)/8).astype(int), 0, 3)]
    fond = np.where(((v < 11) & (du > -hw+3))[..., None], PA[np.clip(1+(v > 8)*1+((np.floor(u*1.3)+np.floor(v)) % 3 == 0), 0, 4)], fond); fond = np.where((np.abs(v-11) < .6)[..., None], 0, fond); q = np.where(m[..., None], fond, q)      # la paillasse au fond
    for b in (-8.8, -2.9, 2.9, 8.8): q = np.where((m & (np.abs(du-b) < 1.9*np.minimum(sc, 1.6)))[..., None], 0, q); q = np.where((m & (np.abs(du-b) < 1.05*np.minimum(sc, 1.6)))[..., None], BAR[np.where(du-b > 0, 4, 2)], q)
    for y in (14, 28): q = np.where((m & (np.abs(v-y) < 2))[..., None], 0, q); q = np.where((m & (np.abs(v-y) < 1.1))[..., None], BAR[np.where(v > y, 4, 2)], q)
    co = v > HR-9; q = np.where(co[..., None], C[np.clip(np.where((np.floor(u/9).astype(int) % 2 == 0) & (v < HR-4), 1, 2+pro), 0, 4)], q); q = np.where((np.abs(v-HR+9) < .55)[..., None], 0, q); q = np.where((v < 5)[..., None], C[np.clip(np.where(np.floor(u/15) == np.floor((u-1)/15), 1+pro, 0), 0, 4)], q); q = np.where((np.abs(v-5) < .5)[..., None], 0, q); m = Q == 1; a[m, :3] = q[m]
    # les galeries, leur tranche, le fond
    r = np.hypot(X, Y/K); an = np.arctan2(Y/K, X)
    if palier == 3: d, j = maconnerie(an*R+900, r-Rg+.5, 7, gal/2, 21); t = 2+np.minimum(d, 1)+lit_h*1
    else: j = np.floor(an*R/6).astype(int) != np.floor((an*R+1)/6).astype(int); t = 2+lit_h*1-(np.floor(an*R/6).astype(int) % 5 == 0)
    m = Q == 2; a[m, :3] = GAL[np.clip(np.where(j, 1, t), 0, 4)][m]; m = Q == 3; uf = np.arcsin(np.clip(X/Rg, -1, 1))*Rg; a[m, :3] = GAL[np.clip(np.where(np.floor(uf/14) == np.floor((uf-1)/14), 2, 1), 0, 4)][m]
    b_ = np.floor(r/13); d, j = maconnerie(an*(b_*13+7).clip(20)+900+b_*7, r, 13, 13, 23); om = np.hypot(X-6, (Y+3)/K) > R*.94; t = np.where(j, 1, 2+d+lit_h*1-om*1)-(palier == 3); G_ = rgb(TERRE) if palier == 1 else rgb(gam('241c1a 3e322c 5c4c40 7c6856 9c8870'))
    if palier == 1: b1 = np.sin(X*.09+Y*.05)*np.sin(Y*.21+1)+np.sin(X*.045-Y*.13); p_ = (np.floor(X+300) % 19 < 2) & ((np.floor(Y+300)+np.floor((X+300)/19)*7) % 13 < 1); t = 1+(b1 > 1.05)+(p_*2)+lit_h*(r > 30)*0-(np.hypot(X-10, (Y+6)/K) > R*.9)*1+1*(lit_h & (b1 > -.4))
    m = Q == 4; a[m, :3] = G_[np.clip(t, 0, 4)][m]
    if palier > 1:      # la bouche d'égout du fond, sa grille
        m = (Q == 4) & (r < 24); a[m, :3] = C[np.where(np.floor(np.degrees(an)/30) % 2 == 0, 2, 1)][m]; m = (Q == 4) & (r < 17); a[m, :3] = 0; m = (Q == 4) & (r < 15) & ((np.floor(X+100) % 6 < 2) | (np.floor(Y+100) % 5 < 1)); a[m, :3] = F[2][None]
    # les traits noirs, les garde-corps
    g = Q*100+N_*10+np.where(Q == 1, i_, 0); e = np.zeros((h, w), bool); e[1:] |= g[1:] != g[:-1]; e[:, 1:] |= g[:, 1:] != g[:, :-1]; a[e, :3] = 0; a[..., 3] = 255*trou
    for i in range(1, n):
        zg = H-i*HR; ps = np.degrees(np.arcsin(np.clip(X/Rg, -1, 1))); z = -K*np.sqrt(np.maximum(0, Rg*Rg-X*X))-S-zg; ok = (np.abs(X) < Rg-1) & (z > -1) & (z < 16) & (np.abs(ps) > (18 if i < n else 0)); us = np.radians(ps)*Rg; po = np.abs((us+5) % 20-10); sc2 = 1/np.maximum(np.cos(np.radians(ps)), .2)
        m = ok & (po < 1.9*np.minimum(sc2, 1.8)); a[m, :3] = 0; m = ok & (np.abs(z-13) < 2.2) | ok & (np.abs(z-6) < 1.6); a[m, :3] = 0; m = ok & (po < .9*np.minimum(sc2, 1.8)); a[m, :3] = BAR[3]; m = ok & (np.abs(z-13) < 1.2); a[m, :3] = BAR[np.where(z > 13, 4, 2)][m]; m = ok & (np.abs(z-6) < .7); a[m, :3] = BAR[2]
    im = Image.fromarray(a).copy(); d = im.load()
    for i in range(n):      # les torches, sur les piliers
        for q in (-54, -18, 18, 54):
            x, y = round(ox+R*math.sin(math.radians(q))*.985-.5), round(oy-K*R*math.cos(math.radians(q))-(H-(i+1)*HR)-30)
            for j, l in enumerate(('..k..', '.kYk.', '.kYk.', 'kYWYk', 'kOWYk', 'kOYOk', '.kkk.', '.kbk.', '.kbk.', '..k..')):
                for k_, c in enumerate(l):
                    if c != '.' and 0 <= x-2+k_ < w and 0 <= y-5+j < h and a[y-5+j, x-2+k_, 3]: d[x-2+k_, y-5+j] = dict(k=N, Y=(255, 200, 60, 255), W=(255, 246, 200, 255), O=(240, 120, 24, 255), b=(130, 84, 46, 255))[c]
    return im, ox, oy
def escaliers_(palier, leve=140):
    """(leve : dessiné plus haut, le moteur a son sol en z = 0) un escalier par anneau, contre la paroi du fond, un coup à gauche un coup à droite : il monte à l'anneau du dessus, et le premier au chemin de ronde"""
    R, n = TAILLES[palier]['R'], TAILLES[palier]['n']; m = CREME if palier == 3 else CHENE; L = []; run = {1: 8, 2: 9, 3: 10}[palier]
    for i in range(n):
        zb = H-(i+1)*HR+leve; y0 = -K*R-1+(10.5 if i else 0); s = 1 if i % 2 == 0 else -1; g = groupe()
        for k in range(8):
            x = s*(k-4)*run; a, b = sorted((x, x+s*run)); zt = zb+(k+1)*HR/8; L += [pave(a, b, y0, y0+14, zb, zt-2.4, SOMBRE if palier == 3 else m, 'maconne' if palier == 3 else 'bois', **(dict(h=8, l=19) if palier == 3 else dict(axe='z', lame=6)), g=g, dt=1 if palier == 3 else 0, graine=4), pave(a-.8, b+.8, y0, y0+15.4, zt-2.4, zt, m, 'uni', g=groupe(), dt=2)]
    return L
@functools.lru_cache(None)
def disque(r=17, ton=1):
    """le médaillon des maisons du roi : un disque de nuit cerclé de pierre ; dessus, ce qu'on y fait (les clés du cachot, la lune du dortoir)"""
    R = r+6; n = 2*R+3; Y, X = np.mgrid[:n, :n]; c = R+1; q = np.hypot(X-c, Y-c); L = (X-c)-(Y-c); a = np.zeros((n, n, 4), np.uint8); a[q < R+1] = (0, 0, 0, 255); C, B = rgb(CREME), rgb(gam('0c1434 16244e 20366e 2e4c90 4668b0')); an = np.degrees(np.arctan2(Y-c, X-c)); m = (q < R) & (q > r+.8); a[m, :3] = C[np.where((an % 30) < 2.4, 1, np.where(L > 4, 4, np.where(L < -12, 2, 3)))][m]
    m = q < r; a[m, :3] = B[np.where(L > r*.7, 2, np.where(L < -r*.6, 0, 1))][m]; return a
@functools.lru_cache(None)
def cles(r=17):
    """l'emblème du cachot : deux clés croisées sur leur médaillon"""
    a = disque(r).copy(); n = len(a); Y, X = np.mgrid[:n, :n]; c = n//2; l = r*1.06; k = l/24; F = rgb(FER); s2 = 2**.5; dans = np.hypot(X-c, Y-c) < r
    for s in (-1, 1):
        u = ((X-c)*s-(Y-c))/s2; v = ((X-c)*s+(Y-c))/s2; h = np.hypot(u+l*.6, v); f = lambda e: (np.abs(v) < 1.5+e) & (u > -l*.4) & (u < l*.86+e) | (h < 5.6+e) & (h > 2.6-e) | (u > l*.42-e) & (u < l*.56+e) & (v > -1) & (v < 5.4+e) | (u > l*.72-e) & (u < l*.86+e) & (v > -1) & (v < 6.4+e)
        o = f(1.1) & dans; a[o] = (0, 0, 0, 255); m = f(0) & dans; a[m, :3] = F[np.where(v*s < -.6, 4, np.where(v*s < .8, 3, 2))][m]
    return a
@functools.lru_cache(None)
def cage(palier=3, w=34, h=48):
    """la cage de la grue : son dôme, ses barreaux, son plancher, son anneau"""
    F = rgb(FER if palier == 3 else gam('1e130c 482c18 70482a 9c6c3e c89860')); W, H_ = w+4, h+8; Y, X = np.mgrid[:H_, :W]; a = np.zeros((H_, W, 4), np.uint8); c = (W-1)/2; r = w/2; dh = 13
    haut = 6+dh-dh*np.sqrt(np.maximum(0, 1-((X-c)/r)**2)); dans = (np.abs(X-c) <= r) & (Y >= haut) & (Y < H_-2)
    def met(m, t): a[m, :3] = F[np.clip(t, 0, 4)][m] if not np.isscalar(t) else F[t]; a[m, 3] = 255
    arr = dans & (Y > haut+1) & (Y < H_-9); a[arr] = (0, 0, 0, 74)      # l'air de la cage, un peu sombre
    for x in np.linspace(-r+1.5, r-1.5, 7):
        xx = np.where(Y < 6+dh, x*np.sqrt(np.clip((Y-6)/dh, 0, 1)), x); m = dans & (np.abs(X-c-xx) < 1.9); a[m] = (0, 0, 0, 255)
    for x in np.linspace(-r+1.5, r-1.5, 7):
        xx = np.where(Y < 6+dh, x*np.sqrt(np.clip((Y-6)/dh, 0, 1)), x); m = dans & (np.abs(X-c-xx) < 1); met(m, 3 if x > -4 else 2)
    for y, e in ((6+dh, 3), (H_-22, 2.4), (H_-6, 4)): m = (np.abs(X-c) <= r+1.4) & (np.abs(Y-y) <= e); a[m] = (0, 0, 0, 255); m = (np.abs(X-c) <= r) & (np.abs(Y-y) < e-.6); met(m, np.where(Y-y < -.5, 4, np.where(Y-y > .8, 1, 2)))
    q = np.hypot(X-c, Y-4.5); m = (q < 4.6) & (q > 1.2); a[m] = (0, 0, 0, 255); m = (q < 3.6) & (q > 2); met(m, 3); return a
@functools.lru_cache(None)
def roue(r=38, palier=3):
    """la roue où l'on marche pour lever la cage : sa jante de planches, ses rayons, son moyeu"""
    n = 2*r+5; Y, X = np.mgrid[:n, :n]; c = n//2; q = np.hypot(X-c, Y-c); an = np.degrees(np.arctan2(Y-c, X-c)); a = np.zeros((n, n, 4), np.uint8); C, F_, F = rgb(CHENE), rgb(FONCE), rgb(FER); L = (X-c)-(Y-c)
    m = q < r+1.4; a[m] = (0, 0, 0, 255); m = q < r-7; a[m, :3] = F_[np.where((np.abs(np.floor(an/12)) % 2 == 0), 1, 0)][m]; m = (q < r) & (q > r-7); t = np.where(an % 30 < 2.2, 0, np.where(L > r*.5, 4, np.where(L < -r*.7, 2, 3))); a[m, :3] = C[t][m]; m = np.abs(q-r+7.4) < .8; a[m, :3] = 0
    for k in range(4):
        t = math.radians(k*45+12); v = -(X-c)*math.sin(t)+(Y-c)*math.cos(t); m = (np.abs(v) < 3.2) & (q < r-6); a[m, :3] = 0; m = (np.abs(v) < 2.1) & (q < r-6); a[m, :3] = C[np.where(v < 0, 3, 2)][m]
    m = q < 8; a[m, :3] = 0; m = q < 6.8; a[m, :3] = (F if palier == 3 else C)[np.where(L > 3, 4, np.where(L < -4, 1, 3))][m]; m = q < 2; a[m, :3] = 0; return a
def poutre_xz(ax, az, bx, bz, w, y0, y1, m=CHENE):
    """une poutre penchée, dans le plan de l'écran"""
    l = math.hypot(bx-ax, bz-az); dx, dz = (bx-ax)/l, (bz-az)/l; nx, nz = -dz, dx; return taille([(dx, 0, dz, dx*bx+dz*bz), (-dx, 0, -dz, -dx*ax-dz*az), (nx, 0, nz, nx*ax+nz*az+w/2), (-nx, 0, -nz, -nx*ax-nz*az+w/2), (0, 1, 0, y1), (0, -1, 0, -y0)], m, 'bois', groupe(), axe=(dx, 0, dz), dt=1)
def merlons(R, e, k=K, z=H, sauf=()):
    n = round(2*math.pi*(R+e)/21); L = []
    for i in range(n):
        t = 360*i/n
        if any(a < t < b for a, b in sauf): continue
        u, v = (R+e-4)*math.cos(math.radians(t)), k*(R+e-4)*math.sin(math.radians(t)); L.append(pave(u-6.4, u+6.4, v-3.6, v+3.6, z, z+13, CREME, 'uni', g=groupe(), dt=1))
    return L
def geolier(x, y, palier):
    """la tour du geôlier : son fût, sa galerie allumée, son haut toit vert"""
    r, h = {2: (34, 132), 3: (42, 176)}[palier]; c = dict(k_=K); L = [tour(x, y, 0, 24, ((0, r+9), (24, r+2)), CREME, 'briques', h=12, l=19, r=r+3, g=groupe(), dt=0, **c), tour(x, y, 24, h, ((24, r), (h, r)), SOMBRE, 'briques', h=8, l=19, r=r, g=groupe(), dt=1, **c)]+[tour(x, y, z, z+6, ((z, r+2), (z+6, r+2)), CREME, 'briques', h=7, l=15, r=r, g=groupe(), dt=1, **c) for z in ((h*.55,) if palier == 2 else (h*.4, h*.72))]
    if palier == 3:
        L += [tour(x, y, h-22, h-9, ((h-22, r+.5), (h-9, r+8)), CREME, 'briques', h=14, l=9, r=r, g=groupe(), dt=0, **c), tour(x, y, h-9, h, ((h-9, r+8), (h, r+8)), CREME, 'briques', h=10, l=19, r=r+6, g=groupe(), dt=1, **c)]
        for i in range(16): t = math.radians(i*22.5+11); u, v = x+(r+5)*math.cos(t), y+K*(r+5)*math.sin(t); L.append(pave(u-5, u+5, v-3, v+3, h, h+12, CREME, 'uni', g=groupe(), dt=1))
    r2 = r-8 if palier == 3 else r+4; hg = 36; L += [tour(x, y, h, h+hg, ((h, r2), (h+hg, r2)), CREPI, 'uni', g=groupe(), dt=0, **c)]+cone(x, y, r2, h+hg, 84 if palier == 3 else 74)
    def peint(im, ox, oy):
        colombage(im, ox, oy, x, y, r2, h+2, h+hg)
        for t in (-32, 0, 32): sur_rond(im, ox, oy, x+r2*math.sin(math.radians(t)), y, r2*math.cos(math.radians(t)), h+11, Image.fromarray(fenetre_bois(9, 14)))
        for z in ((h*.55+18,) if palier == 2 else (h*.4+14, h*.4-40)): sur_rond(im, ox, oy, x, y, r, z, Image.fromarray(verriere(9, 28, 4)))
    return L, peint
def chatelet(palier, y0, y1):
    """la salle de garde, devant : une porte bardée, deux meurtrières allumées, les deux clés"""
    m, hg = {2: (56, 86), 3: (66, 94)}[palier]; w, h, c_ = {2: (48, 56, 9), 3: (54, 64, 10)}[palier]; L = [mur(-m, m, y0, y1, 0, hg), pave(-m-3, m+3, y0, y1+4, 0, 13, CREME, 'maconne', h=12, l=27, g=groupe(), dt=0)]+[pave(s*m-7, s*m+7, y1-8, y1+6, 0, hg, CREME, 'maconne', h=11, l=30, g=groupe(), dt=1) for s in (-1, 1)]
    if palier == 3: n = int((2*m-16)/15); L += [pave(-m+10+i*15, -m+18+i*15, y1, y1+8, hg-12, hg, CREME, 'uni', g=groupe(), dt=1) for i in range(n)]
    L += [pave(-m-8, m+8, y0-4, y1+9, hg, hg+8, CREME, 'maconne', h=9, l=27, g=groupe(), dt=1)]; c0 = 31; n = round((m+8-c0)/20); p = (m+8-c0)/n; L += [pave(*sorted((s*(c0+i*p+3+2), s*(c0+(i+1)*p-3+2))), y1+2, y1+9, hg+8, hg+20, CREME, 'uni', g=groupe(), dt=1) for i in range(n) for s in (-1, 1)]
    L += [pave(-c0+3, c0-3, y1-4, y1+8, hg+8, hg+31, CREME, 'maconne', h=9, l=23, g=groupe(), dt=1), pave(-c0, c0, y1-6, y1+10, hg+31, hg+35, CREME, 'uni', g=groupe(), dt=1)]      # le fronton qui porte les deux clés : aucun créneau n'est coupé par le médaillon
    L += [pave(-w/2-8, w/2+8, y1, y1+12-4*k, 0, 4+4*k, CREME, 'maconne', h=99, l=24, g=groupe(), dt=1) for k in range(2)]+pose_tampon(grand_portail(w, h, c_, palier), 0, 8, y1+4, 4)+[q for s in (-1, 1) for q in pose_tampon(verriere(8, 30, 4), s*(m-13), 34, y1, 3)]
    xt = -(m+30)/2; L += [pave(xt-12, xt+12, y0+8, y0+24, hg+8, hg+10, FONCE, 'bois', g=groupe(), dt=1), pave(xt-9, xt+9, y0+10, y0+22, hg+10, hg+11, CHENE, 'bois', lame=5, g=groupe(), dt=1)]      # la trappe du toit
    def peint(im, ox, oy): e = Image.fromarray(cles(19 if palier == 3 else 17)); im.alpha_composite(e, (round(ox-e.width/2), round(oy+y1+10-(hg+1)-e.height/2)))
    return L, peint
def grue(palier, R, e):
    """la grue, sur son bastion : la roue où marche un garde, le mât, la flèche au-dessus du puits, la cage au bout de sa chaîne"""
    x0, x1, y0, y1 = R+6, R+e+(86 if palier == 3 else 74), -46, 38; L = [taille([(0, 1, .1, y1+.1*H), (0, -1, 0, -y0), (1, 0, .06, x1+.06*H), (-1, 0, 0, -x0), (0, 0, 1, H-8), (0, 0, -1, 0)], SOMBRE, 'maconne', groupe(), dt=1, h=8, l=21, x0=x0, graine=5), taille([(0, 1, .4, y1+16), (0, -1, 0, -y0), (1, 0, .3, x1+12), (-1, 0, 0, -x0), (0, 0, 1, 20), (0, 0, -1, 0)], CREME, 'maconne', groupe(), dt=0, h=10, l=27, x0=x0, graine=9), pave(x0, x1+6, y0-2, y1+8, H-8, H, CREME, 'maconne', h=9, l=25, g=groupe(), dt=1)]
    n = round((x1+6-x0-e)/19); L += [pave(x0+e+2+i*19, x0+e+14+i*19, y1+1, y1+8, H, H+13, CREME, 'uni', g=groupe(), dt=1) for i in range(n)]+[pave(x1-1, x1+6, y0+6+i*19, y0+17+i*19, H, H+13, CREME, 'uni', g=groupe(), dt=1) for i in range(4)]
    G_ = []; r = 38 if palier == 3 else 33; xr = R+e+(38 if palier == 3 else 32); zr = H+r+10; yr = 6; xm = R+15; bx, bz = 58, H+(150 if palier == 3 else 128)
    G_ += [pave(xr-r-8, xr+r+8, yr-20, yr+10, H, H+6, FONCE, 'bois', g=groupe(), dt=1)]+[poutre_xz(xr+s*(r+2), H+6, xr+s*3, zr+4, 7, yr-17, yr-11, FONCE) for s in (-1, 1)]+pose_tampon(roue(r, palier), xr, zr-r-2, yr, 1.6)+[poutre_xz(xr+s*(r*.62), H+6, xr+s*2, zr+3, 6, yr+3, yr+8, CHENE) for s in (-1, 1)]
    G_ += [pave(xm-7, xm+7, -8, 6, H, H+112, CHENE, 'bois', axe='z', g=groupe(), dt=1), pave(xm-11, xm+11, -12, 10, H, H+7, FONCE, 'bois', g=groupe(), dt=1), poutre_xz(xm+46, H+36, bx, bz, 11, -6, 5), poutre_xz(xm-2, H+44, xm-52, H+36+98*(bz-H-36)/(xm+46-bx)-4, 7, -4, 3, FONCE)]
    if palier == 3: G_ += [pave(xm-9, xm+9, -10, 8, H+z, H+z+6, FER, 'uni', g=groupe(), dt=1) for z in (30, 74)]
    G_ += pose_tampon(poulie(), bx+2, bz-13, 7, 2); return L, G_, (bx+2, bz-4), (xr, zr+r-4)
@functools.lru_cache(None)
def poulie(r=9):
    n = 2*r+3; Y, X = np.mgrid[:n, :n]; c = n//2; q = np.hypot(X-c, Y-c); L = (X-c)-(Y-c); a = np.zeros((n, n, 4), np.uint8); a[q < r+1] = (0, 0, 0, 255); F, C = rgb(FER), rgb(CHENE); m = q < r; a[m, :3] = C[np.where(L > 4, 4, np.where(L < -5, 1, 3))][m]; m = (q < r-3); a[m, :3] = 0; m = q < r-4; a[m, :3] = F[np.where(L > 1, 4, 2)][m]; a[q < 1.4, :3] = 0; return a
def corde(im, a, b, e=2):
    d = ImageDraw.Draw(im); a, b = tuple(map(round, a)), tuple(map(round, b)); d.line((*a, *b), fill=N, width=e+3); d.line((*a, *b), fill=tuple(CORDE_[2]), width=e+1); n = int(math.hypot(b[0]-a[0], b[1]-a[1])/4)
    for i in range(n): d.point((round(a[0]+(b[0]-a[0])*i/n), round(a[1]+(b[1]-a[1])*i/n)), fill=tuple(CORDE_[4 if i % 2 else 1]))
@functools.lru_cache(None)
def cachot(palier=3):
    """le cachot en entier ; rend l'image et où est son (0, 0)"""
    if palier == 1: return cachot1()
    if palier == 3: import cachot3 as C3; return C3.cachot3()
    T = TAILLES[palier]; R, e, n = T['R'], T['e'], T['n']; Re = R+e; c = dict(k_=K); W, HT, bas = 2*Re+300, 520, 190
    # le mur rond, ses contreforts, ses merlons
    L = [tour(0, 0, 0, 24, ((0, Re+12), (24, Re+2)), CREME, 'briques', h=12, l=27, r=Re, g=groupe(), dt=0, **c), tour(0, 0, 24, H-8, ((24, Re), (H-8, Re)), SOMBRE, 'briques', h=8, l=23, r=Re, g=groupe(), dt=1, **c), tour(0, 0, H-8, H, ((H-8, Re+4), (H, Re+4)), CREME, 'briques', h=9, l=27, r=Re, g=groupe(), dt=1, **c)]
    for t in (28, 48, 132, 152, 10, 170): u, v = (Re+2)*math.cos(math.radians(t)), K*(Re+2)*math.sin(math.radians(t)); L.append(taille([(0, 1, .22, v+18), (0, -1, 0, -v+16), (1, 0, 0, u+9), (-1, 0, 0, -u+9), (0, 0, 1, H-8), (0, 0, -1, 0)], CREME, 'maconne', groupe(), dt=1, h=11, l=30))
    L += merlons(R, e+4, sauf=((68, 112), (-1, 14), (346, 361))); xt = -(Re+(24 if palier == 2 else 30)); G1, p1 = geolier(xt, 8, palier); B_, G_, bout, tambour = grue(palier, R, e); ych = round(K*Re)+(46 if palier == 3 else 40); C_, p2 = chatelet(palier, K*Re+(2 if palier == 3 else 0), ych)
    im, ox, oy = rends(L+G1+B_, W, HT, bas=bas, peint=[p1]); im = ombre_propre(im); P, px, py = puits(palier)
    b = Image.fromarray(np.array(FO.etendard('plaines', 44))); [sur_rond(im, ox, oy, s*(Re+2)*math.sin(math.radians(q)), 0, (Re+2)*math.cos(math.radians(q)), 8, b) for s in (-1, 1) for q in (52,)]
    es, ex, ey = rends(escaliers_(palier), W, HT, bas=bas); ey -= 140; q = np.array(es); q[q[..., 3] < 255] = 0; m = np.array(P)[..., 3]; M_ = np.zeros(q.shape[:2], np.uint8); fen = Image.new('L', es.size); fen.paste(Image.fromarray(m), (ex-px, ey-py)); q[np.array(fen) == 0] = 0
    im.alpha_composite(P, (ox-px, oy-py)); im.alpha_composite(Image.fromarray(q), (ox-ex, oy-ey)); bord_(im, ox, oy, R, palier)
    for L_, p_ in ((G_, None), (C_, p2)):
        g, gx, gy = rends(L_, W, HT, bas=bas, peint=[p_] if p_ else []); q = np.array(g); o = q[..., 3] < 255; q[o] = 0
        if p_ is p2: im.alpha_composite(ombre_propre(g), (ox-gx, oy-gy))
        else: im.alpha_composite(Image.fromarray(q), (ox-gx, oy-gy))
        if p_ is None:      # la chaîne et sa cage
            x, z = bout; zc = H-44; corde(im, (ox+tambour[0], oy+4-tambour[1]), (ox+x+4, oy+2-z-8), 1); k = Image.fromarray(cage(palier)); a_, b_ = (ox+x, oy+6-z), (ox+x, oy-zc-k.height+3)
            if palier == 3: grosse_chaine(im, a_, b_, 0, 9)
            else: corde(im, a_, b_)
            im.alpha_composite(k, (round(ox+x-k.width/2), round(oy-zc-k.height)))
    return im, ox, oy
def bord_(im, ox, oy, R, palier):
    """le bord du puits : sa margelle claire, et au palier de fer, les pointes tournées vers le dedans"""
    a = np.array(im); Y, X = np.mgrid[:im.height, :im.width]; x = X-ox+.5; r = np.hypot(x, (Y-oy+.5+H)/K); an = np.degrees(np.arctan2((Y-oy+.5+H)/K, x)); C = rgb(CREME); m = (r >= R) & (r < R+9); j = (an % 6) < .5; a[m, :3] = C[np.where(j, 1, np.where(np.floor(an/6) % 3 == 0, 3, 4))][m]; m = (np.abs(r-R-9.4) < .8) | (np.abs(r-R+.2) < 1.); a[m, :3] = 0; im.paste(Image.fromarray(a))
    if palier < 3: return
    d = ImageDraw.Draw(im)
    for t in range(0, 360, 9):
        c, s = math.cos(math.radians(t+4)), math.sin(math.radians(t+4)); A, B_ = (ox+R*c, oy-H+K*R*s), (ox+(R-13)*c, oy-H+K*(R-13)*s); px, py = -s*3.4, c*3.4*K
        d.polygon([(A[0]+px*1.5, A[1]+py*1.5), (A[0]-px*1.5, A[1]-py*1.5), (B_[0]-c*2, B_[1]-s*2)], fill=N); d.polygon([(A[0]+px*.75, A[1]+py*.75), (A[0]-px*.75, A[1]-py*.75), B_], fill=tuple(FER[3 if c < .3 else 2])); d.line((*A, *B_), fill=tuple(FER[4]))
def cachot1():
    """palier 1, tout en bois : un rond de gros troncs, les huit cellules sous le chemin de planches ; la porte et sa plateforme, le poste du geôlier sur ses pilotis, un treuil à bras"""
    T = TAILLES[1]; R, e = T['R'], T['e']; Re = R+e; W, HT, bas = 2*Re+260, 500, 170; rd = random.Random(2); n = 62; L = [tour(0, 0, 0, H, ((0, Re-3), (H, Re-3)), FONCE, 'uni', g=groupe(), k_=K)]
    for i in range(n):
        t = 360*i/n+1.5
        if 73 < t < 107: continue
        u, v = Re*math.cos(math.radians(t)), K*Re*math.sin(math.radians(t)); L.append(tronc(u, v, 0, H+13+rd.choice((-3, 0, 0, 2)), 7.6, dt=rd.choice((0, 1, 1))))
    L += [tour(0, 0, z, z+5, ((z, Re+7.6), (z+5, Re+7.6)), CORDE_, 'osier', g=groupe(), k_=K*1.01, dt=1) for z in (20, 50)]
    # le poste du geôlier
    x, y = -(Re+24), 14; a, b, D, za = x-36, x+36, 56, 104; L += pans(a, b, y-D, y, 0, za)+[pave(a-8, b+8, y-D-5, y+10, za, za+6, CHENE, 'bois', long=60, g=groupe(), dt=1)]+palis(a-7, b+7, y+6, za+6, za+27, 5, liens=(.5,))+[tronc(q, y+6-k*9.5, za+6, za+26+(k % 2)*2, 5, dt=k % 2) for q in (a-6, b+6) for k in range(1, 7)]
    F_, aretes = fleche(a+6, b-6, y-D+8, y-9, za+60, 2.1, 8); L += pans(a+6, b-6, y-D+8, y-9, za+6, za+60)+F_+pose_tampon(fenetre_bois(11, 15), x-15, za+32, y-9, 2.4)+pose_tampon(fenetre_bois(11, 15), x+15, za+32, y-9, 2.4)+pose_tampon(fenetre_bois(11, 15), x, 60, y, 2.4)
    def p1(im, ox, oy): aretes(im, ox, oy)
    im, ox, oy = rends(L, W, HT, bas=bas, peint=[p1]); im = ombre_propre(im); P, px, py = puits(1)
    # le chemin de planches, puis le dedans
    A = np.array(im); Y, X = np.mgrid[:im.height, :im.width]; xx = X-ox+.5; r = np.hypot(xx, (Y-oy+.5+H)/K); an = np.degrees(np.arctan2((Y-oy+.5+H)/K, xx)); m = (r >= R-1) & (r < R+13); C = rgb(CHENE); f, _ = VO.bois(r*1.4, an*2.2+400, 4); j = (an % 4) < .45; A[m, :3] = C[np.clip(np.where(j, 0, 3+np.minimum(f, 0)-(np.floor(an/4) % 4 == 0)), 0, 4)][m]; m = np.abs(r-R-13.4) < .8; A[m & (Y-oy+H < K*R*.9), :3] = 0
    m = (r >= R-3) & (r < R+2.4); A[m, :3] = rgb(FONCE)[np.where(r > R, 4, 3)][m]; m = (np.abs(r-R-2.8) < .7) | (np.abs(r-R+3.2) < .8); A[m, :3] = 0; im.paste(Image.fromarray(A))
    es, ex, ey = rends(escaliers_(1), W, HT, bas=bas); ey -= 140; q = np.array(es); q[q[..., 3] < 255] = 0; fen = Image.new('L', es.size); fen.paste(Image.fromarray(np.array(P)[..., 3]), (ex-px, ey-py)); q[np.array(fen) == 0] = 0
    P_ = np.array(P); Yp, Xp = np.mgrid[:P.height, :P.width]; P_[np.hypot(Xp-px+.5, (Yp-py+.5+H)/K) > R-3] = 0; im.alpha_composite(Image.fromarray(P_), (ox-px, oy-py)); im.alpha_composite(Image.fromarray(q), (ox-ex, oy-ey))
    # le treuil
    xm = R+14; bx, bz = 52, H+96; G_ = [pave(xm-6, xm+6, -7, 5, H, H+74, CHENE, 'bois', axe='z', g=groupe(), dt=1), pave(xm-16, xm+16, -12, 9, H, H+6, FONCE, 'bois', g=groupe(), dt=1), poutre_xz(xm+15, H+50, bx, bz, 9, -5, 4), poutre_xz(xm-1, H+34, xm-36, H+50+46*51/(xm+15-bx)-5, 6, -4, 3, FONCE)]+[poutre_xz(xm+s*14, H+6, xm+s*2, H+30, 5, 3, 7, FONCE) for s in (-1, 1)]+[rondin(xm-13, xm+13, 9, H+20, 5, CHENE, 'bois', g=groupe(), dt=1), rondin(xm-8, xm+8, 9, H+20, 6.4, CORDE_, 'bois', g=groupe(), dt=1)]+pose_tampon(poulie(7), bx+2, bz-11, 6, 2)
    # la porte
    m, hg, y0, y1 = 44, 76, K*Re+2, round(K*Re)+34; Q_ = pans(-m, m, y0, y1, 0, hg)+[tronc(s*m, y1-1, 0, hg+4, 8, FONCE, 0) for s in (-1, 1)]+[pave(-m-10, m+10, y0-3, y1+9, hg, hg+6, CHENE, 'bois', long=60, g=groupe(), dt=1)]+palis(-m-9, m+9, y1+5, hg+6, hg+24, 5, liens=(.5,))+[tronc(q, y1+5-k*9.5, hg+6, hg+24+(k % 2)*2, 5, dt=k % 2) for q in (-m-8, m+8) for k in range(1, 5)]
    Q_ += [pave(-28, 28, y1, y1+11-4*k, 0, 4+4*k, CHENE, 'bois', long=30, g=groupe(), dt=1) for k in range(2)]+pose_tampon(bois_portail(grand_portail(44, 52, 8, 1)), 0, 8, y1+3, 4)
    def p2(im, ox, oy): e_ = Image.fromarray(cles(15)); im.alpha_composite(e_, (round(ox-e_.width/2), round(oy+y1+10-(hg+12)-e_.height/2)))
    g, gx, gy = rends(G_, W, HT, bas=bas); q = np.array(g); q[q[..., 3] < 255] = 0; im.alpha_composite(Image.fromarray(q), (ox-gx, oy-gy)); k = Image.fromarray(cage(1, 30, 40)); zc = H-46; corde(im, (ox+xm-2, oy+9-H-24), (ox+bx+4, oy+2-bz+1), 1); corde(im, (ox+bx+2, oy+6-bz+6), (ox+bx+2, oy-zc-k.height+3)); im.alpha_composite(k, (round(ox+bx+2-k.width/2), round(oy-zc-k.height)))
    g, gx, gy = rends(Q_, W, HT, bas=bas, peint=[p2]); im.alpha_composite(ombre_propre(g), (ox-gx, oy-gy)); b_ = Image.fromarray(np.array(FO.etendard('plaines', 42))); [sur_rond(im, ox, oy, s*(Re+7)*math.sin(math.radians(46)), 0, (Re+7)*math.cos(math.radians(46)), 8, b_) for s in (-1, 1)]; return im, ox, oy
if __name__ == '__main__': import maisons_du_roi as MR; MR.garde('cachot', int(sys.argv[1]), cachot(int(sys.argv[1])), *sys.argv[2:3])
