"""Le dortoir des gardes (R, 29/12 : « je veux que ça marche comme une taverne au premier etage visuellement et tout les lits sont au dessus, avec une tour de guet peut être à coté » ; 10, 20, 30 lits).
Une cour d'auberge à galeries. Le plan, le même dehors et dedans : en bas la grande salle, ouverte sur la cour (la longue table à gauche, le feu à droite, les tonneaux et la vaisselle au fond) ; la tour de guet au milieu, l'escalier est dedans. Au-dessus, un étage de dix lits par palier : une fenêtre par lit, deux dans chaque aile, trois de chaque côté de la tour, derrière leur galerie ; ça se compte d'en bas.
Refusé par Claude avant de le montrer : une longue maison droite à dix fenêtres de front (« un immeuble », un grand toit vide).
Le cachot descend, le dortoir monte (Claude, 29/12).
Repère : (0, 0) = le milieu de l'entrée de la cour. python3 dortoir.py <palier> <png>"""
import sys; sys.dont_write_bytecode = True
from cachot import *
import meubles as ME
@functools.lru_cache(None)
def salle(w=96, h=58, cadre=9, quoi='table', bois=False):
    """une large ouverture sur la grande salle : l'arche de pierre, ou les poteaux de bois ; dedans, le mur blanc et ses poutres, le plancher, la longue table ou le feu"""
    W, H_ = w+2*cadre, h+cadre; Y, X = np.mgrid[:H_, :W]; c = (W-1)/2; r = w/2; D = np.abs(X-c); a = np.zeros((H_, W, 4), np.uint8); C, F_, P_, S_ = rgb(CREME), rgb(FONCE), rgb(CREPI), rgb(SOL); fond = 24; z = H_-fond-Y
    if bois: dans = lambda e: (D < r+e) & (Y >= cadre-e); cad = np.ones_like(D, bool); f1, _ = VO.bois(Y*1., X*1.+.01, 3); f2, _ = VO.bois(X*1., Y*1.+.01, 5); a[..., :3] = np.where((Y < cadre)[..., None], F_[np.clip(3+f2+(Y == 1), 0, 4)], F_[np.clip(3+f1, 0, 4)]); a[..., 3] = 255
    else:
        k = .56; hr = r*k; y0 = cadre+hr; dans = lambda e: np.where(Y < y0, ((X-c)/(r+e))**2+((Y-y0)/(hr+e))**2 < 1, D < r+e); cad = dans(cadre); an = np.degrees(np.arctan2((y0-Y)/k, X-c)); q = np.floor(an/11).astype(int); d = np.hypot(X-c, (Y-y0)/k); cl = X > c-20
        t = np.where(Y < y0, np.where(cl, 3, 2)+(q % 2 == 0)*cl, np.where(X > c, 3, 2)+((Y//10) % 2 == 0)*(X > c)); t = np.where(np.where(Y < y0, (an % 11) < 60/np.maximum(d, 1), Y % 10 == 9), 1, t); a[cad, :3] = C[np.clip(t, 0, 4)][cad]; a[cad, 3] = 255; l = cad & ~np.roll(cad, 1, 0); a[l, :3] = C[4]
    a[dans(1.2), :3] = 0; p = dans(0); lu = np.hypot((X-c)/(r*1.1), (Y-H_*.5)/(h*.75)); M_ = P_[np.clip(np.where(lu < .55, 3, np.where(lu < .95, 2, 1)), 0, 4)]
    for x in np.arange(-r+12, r, 24): m = np.abs(X-c-x) < 2.6; M_ = np.where((np.abs(X-c-x) < 3.4)[..., None], 0, M_); M_ = np.where(m[..., None], F_[np.where(X-c-x > .6, 3, 2)], M_)
    m = np.abs(z-19) < 2.6; M_ = np.where((np.abs(z-19) < 3.4)[..., None], 0, M_); M_ = np.where(m[..., None], F_[np.where(z > 19.5, 4, 3)], M_)
    f4, j4 = VO.bois(X*1., Y*1.+.01, 6, 6, 46); so = S_[np.clip(np.where(j4, 0, 3+np.minimum(f4, 0)-(Y < H_-fond+4)-(lu > .95)), 0, 4)]; M_ = np.where((z < 0)[..., None], so, M_); M_ = np.where((np.abs(z) < .6)[..., None], 0, M_); a[p, :3] = M_[p]
    im = Image.fromarray(a); dd = Image.new('RGBA', im.size)
    def pose_(L, x, y, f=None):
        T = ME.rends(L, (160, 120, 80, 92)); f and f(T); dd.alpha_composite(T, (max(0, round(c+x-80)), max(0, round(y-92))), (max(0, round(80-c-x)), max(0, round(92-y))))
    if quoi == 'table':
        pose_(ME.etagere(-22, 22, 0, 0), 0, H_-fond-6) if not bois else None; pose_(ME.banc(-36, 36, -22), 0, H_-6); pose_(ME.table(-38, 38, -4, 15, 12), 0, H_-6, lambda T: [ME.colle_(T, 80+x, 92-4-12-y, ME.CHOPE) for x, y in ((-27, 5), (-8, 8), (13, 4), (29, 7))]); pose_(ME.banc(-36, 36, 4), 0, H_-5)
    elif quoi == 'tonneaux': pose_(ME.foudre(-12, 0, 12, 16)+ME.foudre(14, 0, 12, 16), 0, H_-8)
    elif quoi == 'etagere': pose_(ME.vaisselier(0, 0, 40), 0, H_-fond+6); pose_(ME.tabouret(-12, 0)+ME.tabouret(14, 0), 0, H_-4)
    else: pose_(ME.cheminee(0, 0), 17, H_-fond+18, lambda T: ME.braises(T, 80-14, 80+13, 92-12, 92-6)); pose_(ME.foudre(0, 0, 13, 16), -31, H_-fond+12); pose_(ME.tabouret(0, 0), -14, H_-3); pose_(ME.tabouret(0, 0), 36, H_-3)
    A = np.array(dd); A[~p] = 0; im.alpha_composite(Image.fromarray(A)); a = np.array(im)
    if bois:
        for s in (-1, 1): q = np.where(s < 0, X < c, X > c); v = (r-D+(Y-cadre)-15)/2**.5; m = q & p & (np.abs(v) < 3.6); a[m, :3] = 0; m = q & p & (np.abs(v) < 2.6); a[m, :3] = F_[np.where(v < -.6, 4, 3)][m]
    return a
@functools.lru_cache(None)
def lune(r=17):
    """l'emblème du dortoir : une lune d'argent et trois étoiles sur un disque de nuit, cerclé de pierre"""
    R = r+6; n = 2*R+3; Y, X = np.mgrid[:n, :n]; c = R+1; q = np.hypot(X-c, Y-c); L = (X-c)-(Y-c); a = np.zeros((n, n, 4), np.uint8); a[q < R+1] = (0, 0, 0, 255); C, F, B = rgb(CREME), rgb(FER), rgb(gam('0c1434 16244e 20366e 2e4c90 4668b0')); an = np.degrees(np.arctan2(Y-c, X-c)); m = (q < R) & (q > r+.8); a[m, :3] = C[np.where((an % 30) < 2.4, 1, np.where(L > 4, 4, np.where(L < -12, 2, 3)))][m]
    m = q < r; a[m, :3] = B[np.where(L > r*.7, 2, np.where(L < -r*.6, 0, 1))][m]; f = lambda e: (np.hypot(X-c+2, Y-c) < r*.68+e) & (np.hypot(X-c-4.4, Y-c+2.6) > r*.56-e); a[f(1.1) & (q < r), :3] = 0; m = f(0) & (q < r); a[m, :3] = F[np.where(np.hypot(X-c+2, Y-c) > r*.5, 4, 3)][m]
    for x, y in ((7, -7), (10, 1), (5, 6)):
        for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): a[c+y+j, c+x+i, :3] = F[4]
    return a
def couverture_(T, w=11, h=15):
    """une couverture pliée sur la main courante : deux raies, un ourlet"""
    Y, X = np.mgrid[:h, :w]; a = np.zeros((h, w, 4), np.uint8); a[..., 3] = 255; m = (X > 0) & (X < w-1) & (Y > 0) & (Y < h-1); q = rgb(T); t = np.where(Y < 3, 4, np.where((Y == 9) | (Y == 11), 4, np.where(X > w-4, 3, np.where(X < 3, 1, 2)))); a[m, :3] = q[t][m]; a[h-1, 0, 3] = a[h-1, w-1, 3] = 0; return a
def cloche_(w=17):
    a = np.zeros((20, w, 4), np.uint8); Y, X = np.mgrid[:20, :w]; c = (w-1)/2; F = rgb(gam('4a3410 7c5a1c b08a30 dcb850 fff0a8')); L_ = np.interp(Y, (0, 2, 5, 11, 15, 16), (1.4, 4, 5, 5.8, 8, 8)); m = (np.abs(X-c) < L_+.8) & (Y < 17); a[m] = (0, 0, 0, 255); m = (np.abs(X-c) < L_-.4) & (Y > 0) & (Y < 16); a[m, :3] = F[np.where(Y == 13, 1, np.where(X-c > 1.5, 4, np.where(X-c < -3, 1, 2)))][m]; m = np.hypot(X-c, Y-17) < 2.4; a[m] = (0, 0, 0, 255); m = np.hypot(X-c, Y-17) < 1.4; a[m, :3] = F[2]; return a
@functools.lru_cache(None)
def pan_bois(w, h, motif='v'):
    """un panneau de colombage : l'enduit et ses écharpes ; x : une croix ; /, \\ : une écharpe"""
    Y, X = np.mgrid[:h, :w]; a = np.zeros((h, w, 4), np.uint8); a[..., 3] = 255; C, F_ = rgb(CREPI), rgb(FONCE); a[..., :3] = C[3]; a[:3, :, :3] = C[2]; a[:, :1, :3] = C[2]
    for s in {'x': (1, -1), '/': (-1,), '\\': (1,), '.': ()}[motif]: u = ((X-(w-1)/2)*s*h/w-(Y-(h-1)/2))/math.hypot(h/w, 1); m = np.abs(u) < 3.2; a[m, :3] = 0; m = np.abs(u) < 2.2; a[m, :3] = np.where((u*s > .5)[..., None], F_[3], F_[2])[m]
    return a
def etage(x0, x1, y, D, z, h, cases, m=CREPI, haut=0):
    """un étage de colombage ; cases : (largeur, quoi) de gauche à droite ; f : une fenêtre allumée"""
    T = sum(w for w, _ in cases); k = (x1-x0)/T; g = groupe(); L = [pave(x0, x1, y-D, y, z, z+h, m, 'uni', g=groupe(), dt=1)]+[pave(x0-1, x1+1, y, y+2.4, w, w+5, FONCE, 'bois', g=g, dt=1) for w in (z, z+h-5)]; x = x0
    for i, (w, q) in enumerate(cases):
        w *= k; L.append(pave(x-2.4, x+2.4, y, y+2.8, z+5, z+h-5, FONCE, 'bois', axe='z', g=g, dt=1))
        if q == 'f': L += pose_tampon(fenetre_bois(min(17, round(w-8)), 19), x+w/2, z+(h-23)/2+haut, y, 2)
        else: L += pose_tampon(pan_bois(max(4, round(w-5)), round(h-10), q), x+w/2, z+5, y, 1.4)
        x += w
    return L+[pave(x1-2.4, x1+2.4, y, y+2.8, z+5, z+h-5, FONCE, 'bois', axe='z', g=g, dt=1)]
def saillie(x0, x1, y, e, z, n=5):
    """les bouts de poutres qui portent l'étage du dessus"""
    return [pave(x0+(i+.5)*(x1-x0)/n-3, x0+(i+.5)*(x1-x0)/n+3, y-4, y+e, z-6, z, FONCE, 'bois', axe='y', g=groupe(), dt=1) for i in range(n)]
def balcon(x0, x1, y, z, e=13, fer=False):
    """une galerie : son plancher, ses poteaux, sa main courante, ses balustres"""
    M_ = FER if fer else CHENE; n = max(2, round((x1-x0)/9)); g = groupe(); L = [pave(x0, x1, y, y+e, z-4, z, CHENE, 'bois', axe='y', lame=6, g=groupe(), dt=1), pave(x0, x1, y+e, y+e+1.6, z-6, z+.6, FONCE, 'bois', g=groupe(), dt=1)]+[pave(x0+(i+.5)*(x1-x0)/n-1.1, x0+(i+.5)*(x1-x0)/n+1.1, y+e-2, y+e, z, z+10, M_, 'uni', g=g, dt=0) for i in range(n)]
    return L+[pave(x0, x1, y+e-2.6, y+e+.8, z+9.5, z+12, M_, 'uni' if fer else 'bois', g=g, dt=1)]
def beffroi(palier, yb, zc):
    """la tour de guet, au milieu : l'escalier est dedans ; en haut, la plateforme des veilleurs, la cloche, le toit pointu ; zc : jusqu'où monte son fût"""
    r = 30; y0, y1 = yb-46, yb+14; L = []; bois = palier == 1
    if bois: L += pans(-r, r, y0, y1, 0, zc)+[tronc(s*r, y1-1, 0, zc, 7, FONCE, 0) for s in (-1, 1)]
    else: L += [mur(-r, r, y0, y1, 0, zc), taille([(0, 1, .3, y1+8), (0, -1, 0, -y0), (1, 0, .3, r+8), (-1, 0, .3, r+8), (0, 0, 1, 16), (0, 0, -1, 0)], CREME, 'maconne', groupe(), dt=0, h=11, l=27, graine=5)]+[pave(s*r-5, s*r+5, y1-8, y1+4, 14, zc, CREME, 'maconne', h=11, l=26, g=groupe(), dt=1) for s in (-1, 1)]
    e = 9; h = zc; L += [pave(-r+4+i*13, -r+11+i*13, y1, y1+9, h-14, h-2, CREME if palier == 3 else FONCE, 'uni', g=groupe(), dt=1) for i in range(5)]+[pave(-r-e, r+e, y0-4, y1+e+1, h-2, h+5, CREME if palier == 3 else CHENE, 'maconne' if palier == 3 else 'bois', **(dict(h=8, l=24) if palier == 3 else dict(long=50)), g=groupe(), dt=1)]
    if palier < 3: L += palis(-r-e+1, r+e-1, y1+e-3, h+5, h+23, 4.6, liens=(.5,))
    else: L += [pave(-r-e, r+e, y1+e-5, y1+e+1, h+5, h+10, CREME, 'uni', g=groupe(), dt=1)]+[pave(-r-e+i*16.5, -r-e+12+i*16.5, y1+e-5, y1+e+1, h+10, h+20, CREME, 'uni', g=groupe(), dt=1) for i in range(5)]
    ht = 56; L += [pave(-r+2, r-2, y0+2, y0+6, h+5, h+ht, FONCE, 'uni', g=groupe(), dt=0)]+[pave(u-3.4, u+3.4, v-6, v, h+5, h+ht, CHENE, 'bois', axe='z', g=groupe(), dt=1) for u in (-r+3, r-3) for v in (y0+10, y1-3)]+[pave(-r, r, y1-8, y1-3, h+ht-7, h+ht, CHENE, 'bois', g=groupe(), dt=1)]; F_, ar = fleche(-r, r, y0+4, y1-2, h+ht, 2.5, 9); L += F_+pose_tampon(cloche_(), 0, h+13, y1-5, 2)+[pave(-r+1, r-1, y0+7, y1-1, h+5, h+5.4, FONCE, 'bois', lame=6, g=groupe(), dt=-1), pave(-1, 1, y1-6, y1-4, h+29, h+ht-6, FER, 'uni', g=groupe(), dt=1)]
    return L, ar
@functools.lru_cache(None)
def dortoir(palier=3):
    """le dortoir en entier : une cour d'auberge à galeries ; rend l'image et où est son (0, 0) : le milieu de l'entrée de la cour"""
    n = palier; bois = palier == 1; hb, he = {1: 62, 2: 72, 3: 78}[palier], 42; X1, X2, yb, D = 108, 202, -96, 66; xw = (X1+X2)/2; zt = hb+n*he; L = [pave(-X1, X1, yb, 6, 0, 2, CREME if not bois else SOL, 'maconne' if not bois else 'bois', **(dict(h=13, l=25) if not bois else dict(lame=8, long=70)), g=groupe(), dt=0 if not bois else 0)]
    # le corps du fond : la grande salle en bas, trois fenêtres et une galerie de chaque côté de la tour
    if bois: L += pans(-X1, X1, yb-D, yb, 0, hb)
    else: L += [mur(-X1, X1, yb-D, yb, 0, hb), pave(-X1, X1, yb, yb+3, 0, 9, CREME, 'maconne', h=9, l=27, g=groupe(), dt=0)]
    for s in (-1, 1):
        a, b = sorted((s*31, s*X1)); L += pose_tampon(salle(48, 44, 7, 'tonneaux' if s > 0 else 'etagere', bois), (a+b)/2, 2, yb+3, 3)
        for i in range(n):
            z = hb+i*he; L += etage(a, b, yb, D, z, he, [(5, '.'), (20, 'f'), (20, 'f'), (20, 'f'), (11, '.')][::s], haut=-4)+balcon(a, b, yb+2, z+2, 11, palier == 3)+[pave(u-2.4, u+2.4, yb+9, yb+13, z+2, z+he, FONCE, 'bois', axe='z', g=groupe(), dt=1) for u in (s*51.2, s*71.4)]
    L += vert(-X1-2, X1+2, D+16, zt, yb+11, .95)
    # les deux ailes, leur pignon vers nous
    for s in (-1, 1):
        a, b = sorted((s*X1, s*X2)); De = -(yb-D)
        if bois: L += pans(a, b, yb-D, 0, 0, hb)
        else: L += [mur(a, b, yb-D, 0, 0, hb), pave(a-3, b+3, yb-D, 4, 0, 10, CREME, 'maconne', h=9, l=27, g=groupe(), dt=0)]+[pave(u-6, u+6, -7, 5, 0, hb, CREME, 'maconne', h=11, l=28, g=groupe(), dt=1) for u in (a+3, b-3)]
        L += pose_tampon(salle(64 if bois else 66, 46 if bois else 52, 8, 'table' if s < 0 else 'feu', bois), s*xw, 0, 4, 3); z = hb
        for i in range(n):
            e = 4*(i+1); L += saillie(a+4, b-4, e-4, 4, z)+[pave(a-2, b+2, yb-D, e+1, z, z+4, FONCE, 'bois', long=60, g=groupe(), dt=1)]+etage(a-1, b+1, e, De, z+4, he-4, [(13, '\\'), (26, 'f'), (18, 'x'), (26, 'f'), (13, '/')]); z += he
        e = 4*n; w = (X2-X1)/2+2; p = 1.45; g = groupe(); L += [taille([(p, 0, 1, z+p*(s*xw+w)), (-p, 0, 1, z+p*(w-s*xw)), (0, 1, 0, e), (0, -1, 0, -e+4), (0, 0, -1, -z)], CREPI, 'uni', groupe(), dt=1), pave(a-3, b+3, e, e+3, z-3, z+3, FONCE, 'bois', g=g, dt=1), pave(s*xw-21, s*xw+21, e, e+2.4, z+34, z+39, FONCE, 'bois', g=g, dt=1)]+[poutre_xz(s*xw+q*3, z+4, s*xw+q*26, z+27, 5, e-1, e+2, FONCE) for q in (-1, 1)]+[pave(s*xw-2.6, s*xw+2.6, e, e+2.6, z+3, z+p*w-8, FONCE, 'bois', axe='z', g=g, dt=1)]
        L += usage('roi')(pignon)(a-3, b+3, De+e, z, 'plaines', e, p=p, e=8, dx=8, mur=False, stade=palier)
        if palier < 3: b0 = 10; L += [taille([(p, 0, 1, z+p*(s*xw+w)+b0), (-p, 0, 1, z+p*(w-s*xw)+b0), (-q*p, 0, -1, -z-p*(w+q*s*xw)+b0-5), (0, 1, 0, e+9), (0, -1, 0, -e-5), (q, 0, 0, q*s*xw+w+9), (-q, 0, 0, -q*s*xw)], FONCE, 'uni', groupe(), dt=1) for q in (-1, 1)]
    zr = zt+1.45*49; L += [mur(xw-11, xw+11, yb-34, yb-10, zt+20, zr+34), pave(xw-14, xw+14, yb-37, yb-7, zr+34, zr+41, CREME, 'maconne', h=7, l=17, g=groupe(), dt=1)]+[q for u in (-6, 6) for q in (tour(xw+u, yb-22, zr+41, zr+51, ((zr+41, 4.4), (zr+51, 3.4)), BRIQUE, 'uni', g=groupe(), dt=1), tour(xw+u, yb-22, zr+51, zr+51.2, ((zr+51, 2.2), (zr+51.2, 2.2)), NOIR, 'uni', g=1, dt=-2))]
    if palier > 1: L += lanternon(-xw, yb-22, zr+2, 10, 15)
    B_, ar = beffroi(palier, yb, zt+{1: 58, 2: 70, 3: 84}[palier]); L += B_; po = grand_portail(36, 48, 7, 1); L += pose_tampon(bois_portail(po) if bois else po, 0, 2, yb+16, 4)
    # la cour : deux longues tables, leurs bancs, un muret devant
    for s in (-1, 1): L += [q for v in ME.banc(s*52-26, s*52+26, -42)+ME.table(s*52-28, s*52+28, -26, 15, 12)+ME.banc(s*52-26, s*52+26, -13) for q in (v,)]
    for s in (-1, 1):
        a, b = sorted((s*30, s*(X1-2))); L += [pave(a, b, 0, 8, 0, 15, CREME if not bois else CHENE, 'maconne' if not bois else 'bois', **(dict(h=8, l=23) if not bois else dict(lame=5)), g=groupe(), dt=1), pave(a-1, b+1, -1, 9, 15, 19, CREME if not bois else FONCE, 'uni', g=groupe(), dt=1), pave(s*30-6, s*30+6, -2, 10, 0, 30, CREME if not bois else CHENE, 'maconne' if not bois else 'bois', **(dict(h=8, l=23) if not bois else dict(axe='z')), g=groupe(), dt=1), pave(s*30-7.5, s*30+7.5, -3.5, 11.5, 30, 34, CREME if not bois else FONCE, 'uni', g=groupe(), dt=1)]+ME.lanterne(s*30, 1, 34)
    zg = zt+1.45*49
    def peint(im, ox, oy):
        ar(im, ox, oy); l_ = Image.fromarray(lune({1: 13, 2: 14, 3: 17}[palier])); yl = oy+yb+14-(zt+{1: 26, 2: 34, 3: 40}[palier]); im.alpha_composite(l_, (round(ox-l_.width/2+.5), round(yl-l_.height/2))); q = Image.fromarray(np.array(FO.etendard('plaines', {1: 40, 2: 58, 3: 80}[palier]))); im.alpha_composite(q, (round(ox-q.width/2+.5), round(oy+yb+18-(hb+{1: 34, 2: 62, 3: 106}[palier]))))
        for s in (-1, 1):
            for x, v in ((-18, 5), (2, 9), (19, 4)): ME.colle_(im, round(ox+s*52+x), round(oy-26-12-v), ME.CHOPE)
        for i in range(n):      # les couvertures des lits, qui prennent l'air sur les galeries
            for s, k in (((-1, 0),), ((1, 1),), ((-1, 1), (1, 0)))[(i+n) % 3]: T = (TOILE, gam('3c1410 6c2418 9c3c24 c4603c e09060'))[(i+k) % 2]; c_ = Image.fromarray(couverture_(T)); im.alpha_composite(c_, (round(ox+s*(41.3+20.2*k)-c_.width/2), round(oy+yb+14-(hb+i*he+2)-11)))
    im, ox, oy = rends(L, 2*(X2+60), 760, bas=60, peint=[peint]); return ombre_propre(im), ox, oy
if __name__ == '__main__':
    i, ox, oy = dortoir(int(sys.argv[1])); b = i.getbbox(); i = i.crop(b); print(i.size, 'pied', oy-b[1], 'axe', ox-b[0]); i.save(sys.argv[2])
