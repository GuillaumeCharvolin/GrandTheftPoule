"""Le camp du lac choisi par l'utilisateur (2/1/2027) : le bateau échoué (l'idée B de `camp_lac`), avec plus de pontons : la terrasse et le cabanon de l'idée A, un coin de pêche, un pont suspendu.
Chaque porte a son chemin : la coque s'ouvre au ras du sable, une planche monte au pont, des marches vont du pont au logis de la cheffe ; rien devant les tentes ni le cabanon.
Repris : tout ce que liste `camp_lac`. Neuf : les marches du pont, le sable remonté contre la coque.
python3 camp_lac2.py pieces|camp <png>"""
import sys; sys.dont_write_bytecode = True
import functools, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from camp_lac import *
import camp_lac as CL
PLANCHE_X, PORTE_X = -34, 62      # où la planche arrive au plat-bord ; où s'ouvre la coque
VERT_N = A.gam('0a2a2c 124446 1e6466 2f8684 58b0a6'); BRUN = A.gam('2a1810 4c2e1a 6e4626 8e6238 b08654')
def arete(L=84):
    """l'arête de poisson de la bande, la même que sur les trésors (`marques.MARQUES['lac']`) : une échine épaisse, trois côtes, une grosse tête, la queue fourchue ; dessinée quatre fois trop grande puis réduite, pour des bords nets"""
    from PIL import ImageDraw
    Z = 8; k = L/17*Z; W_, H_ = round(17*k), round(10.4*k); im = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(im); cy = H_/2; P = lambda x, y: (x*k, cy+y*k)
    r = random.Random(11)
    def trait_(pts, e0, e1, tr=.14):      # un coup de brosse : la main tremble, l'épaisseur aussi, le bout s'effiloche
        n = 60; q = [np.array(P(*p)) for p in pts]; f, g = r.uniform(0, 6), r.uniform(.14, .24)
        for i in range(n+1): t = i/n; c = q[0]*(1-t)**2+2*q[1]*t*(1-t)+q[2]*t*t; e = (e0+(e1-e0)*t+tr*np.sin(i*g+f)+tr*.7*np.sin(i*.55+f*2))*k/2; c = c+k*.1*np.array((np.sin(i*.21+f), np.cos(i*.17+f))); d.ellipse((c[0]-e, c[1]-e*.9, c[0]+e, c[1]+e), fill=255)
    trait_([(2.6, .3), (7, -.5), (12.5, .1)], .95, 1.2)
    for p in ([(3.1, .1), (2.4, -1.5), (.5, -3.3)], [(3.3, .2), (2.5, 1.2), (1.4, 3.9)]): trait_(p, 1.25, .75)      # la queue, de travers
    for p, e in (([(5.9, 0), (6, -1.6), (4.5, -3.4)], 1.1), ([(5.6, .1), (5.7, 1.7), (4.9, 2.6)], 1.), ([(8.4, -.2), (8.7, -2.2), (7.3, -3.9)], 1.15), ([(8.2, 0), (8, 2.2), (6.9, 3.7)], 1.05), ([(10.6, 0), (11, -1.6), (9.9, -2.9)], 1.), ([(10.9, .2), (10.7, 2), (9.3, 3.9)], 1.1)): trait_(p, e, e*.66)      # six arêtes, aucune pareille, une cassée court
    d.polygon([P(x, y) for x, y in ((11.9, -.9), (12.5, -2.3), (13.9, -2.9), (15.2, -2.5), (16.3, -1.4), (16.9, -.1), (14.9, .4), (16.5, 1.3), (15.7, 2.3), (14.2, 2.7), (12.7, 2.2), (11.8, 1))], fill=255)
    for u, v in ((-.75, -.75), (.75, .7), (-.7, .75), (.7, -.75)): d.line([P(13.9, -1), P(13.9+u, -1+v)], fill=0, width=round(k*.5))      # l'œil : une croix
    for x, y, l in ((7.1, 3.4, 1.3), (13.6, 2.4, 1.5), (1.5, 3.7, .9)): d.line([P(x, y), P(x, y+l)], fill=255, width=round(k*.3))      # la peinture a coulé
    return np.array(im.resize((W_//Z, H_//Z), Image.BOX)) > 127
def grande_voile(w=112, h=88):
    """la grande voile : écrue, cousue en trois lés, une pièce de cuir, l'arête peinte"""
    a = np.zeros((h+16, w+16, 4), int); Y, X = grille(a); x, y = X-8-w/2, Y-6; u = x/(w/2); larg = w/2-3*np.sin(np.clip(y/h, 0, 1)*np.pi); m = (np.abs(x) <= larg) & (y >= 0) & (y <= h-5+5*u**2)
    c = np.where(np.abs(((u+1)*3) % 1-.5) < .18, 3, 2)+(u > .1)*(np.abs(((u+1)*3) % 1-.62) < .1); c = np.where((y < 4) | (y > h-9), 1, c); mets(a, m, ECRU, np.clip(c, 0, 4))
    for v in (1, 2): mets(a, m & (np.abs(y-h*v/3) < .6), ECRU, 1, False)
    q = (np.abs(x+w*.36) <= 7) & (np.abs(y-h*.76) <= 6); mets(a, q, CUIR_, 2, False); mets(a, autour(q) & ~q & ((X+Y) % 3 > 0), ECRU, 4, False)
    z = arete(round(w*.76)); hh, ww = z.shape; X0, Y0 = 8+w//2-ww//2, 6+round(h*.43)-hh//2; M_ = np.zeros(X.shape, bool); M_[Y0:Y0+hh, X0:X0+ww] = z; fil = (np.floor(Y*.9+np.sin(X*.13)*1.5).astype(int)*7+X//5*3) % 19 == 0; mets(a, M_ & m & ~(fil & (c >= 3)), VERT_N, np.where(c > 2, 2, 1)+((Y*5+X//4*3) % 9 == 0), False); return U8(a)      # la brosse accroche la trame de la toile
def rond_(L, l, pointe=.9, poupe=.34):
    """le contour de la coque sans pan coupé : la poupe en arc, les joues de la proue qui se referment doucement jusqu'à l'étrave"""
    a, b, c = -L/2, L/2, l/2; q, p = l*.5, l*1.15; t = np.linspace(0, np.pi/2, 9); D = [(a+q-q*np.cos(u)**.9, -c+c*np.sin(u)**.9) for u in t[1:]]; D[-1] = (a+q, 0.)
    G = [(b-p+p*np.sin(u), -c+c*np.cos(u)**.8) for u in np.linspace(0, np.pi/2, 12)[:-1]]; G[0] = (b-p, 0.); av = [(a, -c)]+D+G+[(b, -c)]
    return av+[(x, -l-y) for x, y in reversed(av[1:-1])]
def borde(a, ox, oy, P, H, tops, gap):
    """le bordé repeint à plat : chaque virure suit la courbe de la coque d'un bout à l'autre, un joint net, quelques veines ; rien ne bave aux angles. tops(x) : la hauteur du pont"""
    C_ = [q for q in FL.aretes(P) if q[1] > .05]; D_ = [q for q in FL.aretes(P) if q[1] < -.05]; fait = np.zeros(a.shape[:2], bool); x0, x1 = int(min(p[0] for p in P)), int(max(p[0] for p in P))+1; bas = {}; KI = np.full(a.shape[:2], -1)
    for x in range(x0, x1+1):
        t = tops(x); fin = t+(0 if gap[0] <= x <= gap[1] else 7)
        for z4 in range(0, int(fin*3)):
            z = z4/3; dec = lambda p: p*min(0, z-H); L = [((d+dec(p)-n*(x+.5))/b, n) for n, b, d, p in C_]; y, n = min(L); fond = max((d+dec(p)-n_*(x+.5))/b for n_, b, d, p in D_)
            if y < fond: continue
            zi = int(z); k = zi//6; r_ = zi % 6; lum = (n > .42)*1+(n > .8)*1-(n < -.42)*1; g = (k*37) % 50; u = (x+300+g*3); ton = (0, 0, 1, 0, -1, 0, 1)[(k*3+u//74*5) % 7]; serre = abs(n) > .42; ton *= not serre
            if zi >= t: T, c = BRUN, 2 if zi > t else 0
            elif t-5 <= zi < t-1: T, c = VERT_N, 2+(zi == t-2)
            elif zi == t-1 or zi == t-6: T, c = BRUN, 0
            elif 17 <= zi <= 20: T, c = BRUN, 3 if zi == 20 else 1 if zi == 17 else 2
            else: T, c = BOIS_N, 0 if r_ == 0 and not serre else 2+(ton > 0)+(r_ == 5 and not serre)-((u//9) % 5 == 0 and r_ == 2 and not serre)-((u//7) % 6 == 1 and r_ == 4 and not serre)-(ton < 0); c = 0 if u % 74 == 0 and not serre else max(1, c) if r_ or serre else 0
            Y_ = oy+int(round(y-z)); X_ = ox+x
            if 0 <= Y_ < a.shape[0] and 0 <= X_ < a.shape[1]: a[Y_, X_, :3] = rgb(T)[max(0, min(4, c+lum if c else 0))]; a[Y_, X_, 3] = 255; fait[Y_, X_] = True; KI[Y_, X_] = k if serre and T is BOIS_N else -1; bas[x] = max(bas.get(x, 0), Y_)
    j_ = (KI >= 0) & (np.roll(KI, 1, 0) >= 0) & (KI != np.roll(KI, 1, 0)); a[j_, :3] = rgb(BOIS_N)[0]      # là où la coque tourne, le joint se lit entre deux virures : un trait continu
    vide_ = a[..., 3] < 255; a[fait & autour(vide_ & ~fait)] = N
    return bas
def poupe_(i, ox, oy, a, l, H, bas):
    """à l'arrière, dans l'eau : le gouvernail, ses planches et ses trois ferrures ; l'écume au pied de la coque"""
    im = Image.new('RGBA', i.size); b = np.array(im).astype(int); Y, X = grille(b); x = X-ox-a; z = oy-l//2+12-Y; FERM = A.gam('14161c 2a2e38 444a58 666e7e 969eac')
    L = np.interp(z, (0, 6, 16, 30, 44, 60), (17, 21, 22, 18, 12, 10)); m = (x >= -L) & (x <= 14) & (z >= 0) & (z <= 58)      # le safran : large et rond en bas, mince en haut
    u = x+L; k = np.floor((x+40)/7).astype(int); c = np.where((x+40) % 7 < 1, 0, 2+(k % 3 == 1)-((z*2+k*23) % 31 < 2)); c = np.where(u < 3, 4-(z < 14), c); c = np.where(z < 9+np.sin(x*.6)*1.5, np.maximum(0, c-1), c); mets(b, m, BOIS_N, c)
    for v in (14, 30, 46):      # trois pentures de fer, leurs clous
        w = np.interp(v, (0, 16, 44, 60), (17, 22, 12, 10))-3; q = (np.abs(z-v) <= 1.6) & (x >= -w) & (x <= 14); mets(b, q, FERM, np.where(z > v, 3, 2)); [mets(b, (np.abs(z-v) < 1) & (x == n_), FERM, 4, False) for n_ in range(-round(w)+2, 0, 5)]
    t_ = (np.abs(z-62-(x+10)*.12) <= 2) & (x >= -13) & (x <= 16); mets(b, t_, BRUN, np.where(z-62-(x+10)*.12 > .6, 4, 3))      # la tête du gouvernail et sa barre, qui rentre sur le pont
    im = U8(b); im.alpha_composite(i); b = np.array(im).astype(int); E = FL.EAU
    for x_ in range(int(a)-22, int(a)+36):      # l'écume, seulement là où la coque trempe ; l'ombre de la coque n'a rien à faire sur l'eau
        y_ = bas.get(x_, oy-l//2+12) if x_ > a else oy-l//2+12; c_ = b[:, ox+x_]; c_[(c_[:, 3] < 255) & (np.arange(len(c_)) > y_-30)] = 0; s_ = (x_*7+x_//5) % 13
        for j, c in ((1, 4 if s_ < 8 else 3), (2, 4 if s_ < 5 else 3), (4, 3 if s_ in (3, 4, 5, 6) else None), (6, 4 if s_ in (8, 9, 10) else None)):
            if c is not None and y_+j < len(c_) and c_[y_+j, 3] < 255: c_[y_+j] = (*E[c][:3], 255)
    im = U8(b); sx, sy = ox+int(a)-10, oy+8; perche(im, sx+1, sy+14, sx-1, sy-16, 3.2, NOIR_)      # l'amarre : du plat-bord à un pieu planté dans l'eau
    b = np.array(im).astype(int); x0, y0, x1, y1 = ox+int(a)+14, oy-l//2-H+13, sx, sy-8; n = 90; pts = [(x0+(x1-x0)*t, y0+(y1-y0)*t+9*4*t*(1-t)) for t in np.linspace(0, 1, n)]
    for e in (0, 1):
        for k, (x_, y_) in enumerate(pts):
            for dx in ((-1, 0, 1, 2) if e == 0 else (0, 1)): b[round(y_), round(x_)+dx] = N if e == 0 else (*CORDE[2 if k // 2 % 3 == 0 else 4 if dx else 3][:3], 255)
    for v in range(-11, -3): b[sy+v, sx-4:sx+5] = [N]+[(*CORDE[1 if (v+11) % 3 == 2 else 4 if q > 3 else 3][:3], 255) for q in range(7)]+[N]
    for q in range(-9, 10): b[sy+15+(abs(q) < 7), sx+q] = (*E[4 if q % 5 else 3][:3], 255)
    return U8(b)
@functools.lru_cache(None)
def epave(L=430):
    """le bateau de la cheffe tiré au sec : son logis à la poupe, des marches pour y monter, une planche jusqu'au sable, la coque ouverte d'une porte ; il tient parce qu'il est ensablé"""
    import tresors as TR
    l, H = 88, 38; a = -L/2; xp, xq = PLANCHE_X, PORTE_X; c0 = FL.contour; FL.contour = rond_
    try: K, P = FL.coque(L, l, H, EAU_V, ECRU, 1, trou=(xp-12, xp+12), m=BOIS_N)
    finally: FL.contour = c0
    g1 = a+118; HG = 28
    K += FL.gaillard(P, H, H, H+HG, a-20, g1, BOIS_N, EAU_V)+FL.cabine(a+24, a+94, -l+16, -26, H+HG, 30, 1)+FL.gaillard(P, H, H, H+14, L/2-80, L/2+24, BOIS_N, EAU_V)+FL.cabestan(L/2-50, -l/2+4, H+14); n = 5
    for k in range(n): z_ = H+HG-(k+1)*HG/(n+1); x_ = g1+k*9; K += [pave(x_, x_+9, -52, -28, H, z_-2.4, BOIS_N, 'bois', lame=5, g=groupe(), dt=1), pave(x_-1, x_+9.6, -52, -26.6, z_-2.4, z_, FL.PONT, 'bois', axe='y', lame=5, g=groupe(), dt=0)]      # les marches, du pont au gaillard
    K += []; [k.update(m=BOIS_N) for k in K if isinstance(k, dict) and k.get('m') is FL.PLANCHE]; K += sum((FL.fen_(x, -26, H+HG+8, 12, 12) for x in (a+41, a+77)), [])
    K += FL.mat(22, -l/2, H, 184, FL.TOILE, 96, vergue=())+FL.vigie(22, -l/2, H+146)+FL.mat(L/2-100, -l/2-8, H, 124, ECRU, 54, 2)+FL.beaupre(P, H+14, 50)+[rondin(22-60, 22+60, -l/2+5, H+140, 2, FONCE, 'uni', g=groupe(), dt=1)]
    v = grande_voile(); g0 = FL.ecume; FL.ecume = lambda P, H: lambda im, ox, oy: None
    try: i, ox, oy = FL.monte(K, P, H, L+120, 345, bas=70, peint=[lambda im, ox, oy: im.alpha_composite(v, (ox+22-v.width//2, oy+round(-l/2+5)-H-140-5)), lambda im, ox, oy: FL.flamme(im, ox+23, oy-l//2-H-186, EAU_V, 34)])
    finally: FL.ecume = g0
    a_ = np.array(i).astype(int); bas = borde(a_, ox, oy, P, H, lambda x: H+HG if x <= g1 else H+14 if x >= L/2-80 else H, (xp-12, xp+12))
    for xx, zz in ((g1, H+HG+7), (L/2-80, H+21)):      # le bout de chaque gaillard : un montant
        X_ = ox+int(xx)+(1 if xx < 0 else -1); a_[oy-int(zz)+1:oy-H, X_] = N
    i = U8(a_); pose = lambda q, x, z: souder(i, ox+x, oy-z, net(q))
    for x in (a+46, a+68, a+90): pose(VI.rends(FL.fen_(0, 0, 0, 12, 13, forme='ronde'), 60, 60, bas=20), x, H+8)
    p = coupe(VI.rends(FA.porte(0, h=25, w=18), 90, 90, bas=30)[0]); i.alpha_composite(p, (ox+xq-p.width//2, oy-p.height-1))
    # l'ensablement : le sable des trésors (`tresors.tas`), en longues congères contre la coque, ouvertes devant la porte et la planche
    a_ = np.array(i).astype(int); Y, X = grille(a_); u = X-ox; B = np.array([bas.get(x-ox, -999) for x in range(a_.shape[1])])[None].repeat(a_.shape[0], 0); m = np.zeros(X.shape, bool)
    for x0, x1, h in ((a+40, xp-22, 6), (xp+19, xq-22, 3), (xq+22, L/2-40, 6)):      # une seule congère, creusée devant la planche et la porte ; son pied se perd dans la plage
        d = np.minimum(u-x0, x1-u); dome = np.clip(d/26, 0, 1)**.6; s_ = (1.4*np.sin(u*.06+1)+1.*np.sin(u*.15)+.6*np.sin(u*.33))*dome; pied = np.maximum(B, oy-14)+15+2*np.sin(u*.21)+1.5*np.sin(u*.5); m |= (d >= 0) & (Y >= B-h*dome-s_) & (Y <= pied-6*(1-dome))
    bord = m & ~np.roll(m, 1, 0); oh = (np.roll(bord, -1, 0) | np.roll(bord, -2, 0)) & ~m & (a_[..., 3] == 255); a_[oh, :3] = (a_[oh, :3]*.72).astype(int)
    loin = (np.abs(u-xq) > 16) & (u > a+34); a_[loin & (a_[..., 3] < 255) & (Y > B)] = 0      # sous la congère, plus d'ombre de coque
    TR.tas(a_, m, 'sable'); i = U8(affine(a_.clip(0, 255).astype(np.uint8))); i = poupe_(i, ox, oy, a, l, H, bas)
    for x, s_ in ((a+50, 1), (a+118, 1), (116, -1), (166, -1)): etai(i, ox+x-s_*9, oy+19, ox+x+s_*7, oy-25+(x > 150)*-2)
    souder(i, ox, oy, net(VI.rends(FL.passerelle(xp, H, 22, 38), 200, 200, bas=70))); return i, ox, oy
def etai(im, x0, y0, x1, y1, e=4.2):
    """une bûche calée contre la coque : un tronc écorcé à la hache au bout, l'écorce et ses tons des barricades validées, le pied dans un petit tas de sable"""
    import tresors as TR
    n = np.hypot(x1-x0, y1-y0); ux, uy = (x1-x0)/n, (y1-y0)/n; a = np.array(im).astype(int); Y, X = grille(a)
    s_ = np.sign(x1-x0); p_ = np.array((x0, y0+1.)); q_ = np.array((x1+s_*21, y1+11.)); w_ = q_-p_; n_ = np.hypot(*w_); t_ = ((X-p_[0])*w_[0]+(Y-p_[1])*w_[1])/n_; e_ = np.abs((X-p_[0])*w_[1]-(Y-p_[1])*w_[0])/n_; o = (e_ <= e*.95) & (t_ >= -2) & (t_ <= n_)      # l'ombre : elle part du pied de la coque et rejoint celui de la bûche
    a[o & (a[..., 3] == 0)] = (0, 0, 0, 84); o &= a[..., 3] == 255; a[o, :3] = (a[o, :3]*.66).astype(int)
    z = (X-x0)*ux+(Y-y0)*uy; v = (X-x0)*-uy+(Y-y0)*ux; v = v if uy < 0 and -uy > 0 else -v; m = (np.abs(v) <= e+.3*np.sin(z*.3)) & (z >= -2) & (z <= n)
    k = np.where(v > e*.5, 4, np.where(v > -e*.1, 3, np.where(v > -e*.6, 2, 1)))-((np.floor(z/6)+np.floor(v/2)*3) % 5 == 0); mets(a, m, NOIR_, np.clip(k, 0, 4))
    t = m & (z > n-7+v*.5); mets(a, t, BOIS, np.where(v > 0, 4, 3)-(np.floor(z) % 4 == 0), False)
    for q in (.42,): s_ = m & (np.abs(z-n*q) <= 1.5) & (np.abs(v) <= 1.5); mets(a, s_, NOIR_, np.where(np.abs(v)+np.abs(z-n*q) < 1.3, 0, 1), False)      # un nœud
    s_ = (((X-x0)/10)**2+((Y-y0-2)/4.5)**2 <= 1+.15*np.sin(X*.9)) & (Y >= y0-3); TR.tas(a, s_, 'sable'); im.paste(U8(a))
def lie(im, x, y, lx, ly, sens=1):
    """deux bois attachés : la corde passe en diagonale par-dessus le croisement, en deux tours ; elle s'arrête au bord du bois et tourne derrière"""
    a = np.array(im).astype(int); Y, X = grille(a); u, v = X-x, (Y-y)*sens; plein = a[..., 3] == 255
    zone = (np.abs(u) <= lx) & (np.abs(v) <= ly) & autour(plein)
    for s_, l in ((1, 3.1),):
        w = (v-s_*u*ly/lx)/np.hypot(1, ly/lx); m = zone & (np.abs(w) <= l)
        t = np.floor(w+l+.5).astype(int) % 3; c_ = zone & (np.abs(w) <= l+1.2); a[c_] = N; mets(a, m, CORDE, np.where((t == 2) & (s_ > 0), 1, np.where((X+t) % 4 == 0, 2, np.where(t == 0, 4, 3)))-(u < -lx*.6)*(t != 2), False)
    px, py = round(x+lx*.5), round(y+ly); a[py:py+6, px-1:px+3] = N; a[py:py+5, px:px+2] = (*CORDE[3][:3], 255); a[py+2:py+3, px:px+2] = (*CORDE[1][:3], 255); im.paste(U8(a))
@functools.lru_cache(None)
def barricade(n=5, g=0):
    """la barricade de la forêt (`pieux`), ses deux bois liés en diagonale"""
    r = random.Random(g); im = Image.new('RGBA', (n*17+54, 100)); y0 = 84; P = []; x = 27
    for k in range(n): P.append((x, x+r.choice((-6, -4, -2, 2, 3, 5)), r.randint(34, 54), r.choice((3.4, 4, 4.6)), y0-r.choice((0, 2, 4)), r.random() < .3)); x += r.choice((14, 15, 17))
    l = x-14; br = (14, y0-r.randint(15, 18), l+13, y0-r.randint(24, 28))
    for a_, b, h, e, p, casse in sorted(P, key=lambda q: q[4]):
        a = np.array(im).astype(int); Y, X = grille(a); z = p-Y; v = X-a_-(b-a_)*z/h; bout = 3*np.sin(X*1.9)+h-3 if casse else h-np.abs(v-1)*1.9+e; m = (np.abs(v) <= e) & (z >= 0) & (z <= bout); k = np.where(v > e*.45, 4, np.where(v > -e*.1, 3, np.where(v > -e*.6, 2, 1)))-((np.floor(z/5)+a_) % 4 == np.floor(v/2) % 4); mets(a, m, NOIR_, np.clip(k, 0, 4)); mets(a, m & (z > h-(3 if casse else 6)+v*.5), BOIS, np.where(v > 0, 4, 3), False); im = U8(a)
    perche(im, *br, 2.6, BOIS)
    for k, (a_, b, h, e, p, _) in enumerate(P):
        if k not in ((0, n-1) if g % 2 else (1, n-1)): continue      # deux liens suffisent
        yb = br[1]; xb = a_
        for _ in range(4): xb = a_+(b-a_)*(p-yb)/h; yb = br[1]+(br[3]-br[1])*(xb-br[0])/(br[2]-br[0])
        lie(im, round(xb), round(yb), round(e)+1, 6, 1 if k % 2 else -1)
    a = affine(np.array(im)).astype(int); pl = a[..., 3] == 255; cl = pl & (a[..., :3].sum(-1) > 0); a[autour(cl) & ~pl] = N; DH.sol(a, rect(a, 16, y0-5, l+6, y0+3)); return DH.fini(a, a.shape[1]//2, y0)
@functools.lru_cache(None)
@cadre(340, 420, 165, 390)
def guet_(z=112, w=40, g=2, nu=False):
    """l'arbre de guet : celui des cabanes de la forêt (même tronc, mêmes branches qui tiennent le plancher, mêmes cordes, même échelle), sans cabane ; une toile tendue pour l'ombre"""
    c = lambda *q: A.courbe(*q, n=14); au_ = lambda l: [(A.CX+q[0], A.SOL-q[1])+tuple(q[2:]) for q in l]; im = A.neuve(54, 13); cx, sol = A.CX, A.SOL; fy = sol-z
    bois_ = Image.new('RGBA', im.size)
    T = [c((0, 0, 23), (-2, 20, 18), (2, 55, 15), (-2, z-4, 13), (-1, z+40, 11), (2, z+78, 8), (0, z+118, 4)),
         c((-5, z-66, 9), (-28, z-44, 8), (-w-3, z-20, 7), (-w-10, z+24, 5.6), (-w-2, z+66, 4), (-w+12, z+92, 2)), c((6, z-60, 9), (30, z-40, 8), (w+4, z-16, 7), (w+10, z+28, 5.6), (w+1, z+70, 4), (w-12, z+94, 2)),
         c((0, z+60, 7), (-18, z+82, 5), (-26, z+108, 2)), c((1, z+66, 7), (20, z+86, 5), (28, z+112, 2))]
    R_ = [A.racine(-54, 20, 11), A.racine(52, 23, 11, -4), A.racine(-34, 10, 8, -6), A.racine(31, 11, 9, -6), c((3, 18, 8), (8, 4, 6), (13, -11, 2))]
    A.garnit(im, A.feuillage(im, au_([(-w*.9, z+84, 30, 15), (w*.9, z+86, 30, 15), (0, z+98, 36, 17)]), [A.VERT[0]]*3+[A.VERT[1]], 'ronde', 3+g), A.VERT)
    t = A.bois(bois_, [au_(q) for q in T[1:]+R_+T[:1]], A.ECORCE, 90, 5+g); b = np.array(bois_); Y, X = grille(b); x0, x1 = -w-14, w+14; ech = 27
    o = (b[..., 3] > 0) & (X > cx+x0) & (X < cx+x1) & (Y > fy+PROF) & (Y < fy+PROF+20+3*np.sin(X*.5)); b[o & (not nu), :3] = (b[o & (not nu), :3]*.55).astype(np.uint8); im.alpha_composite(U8(b))
    gal = Image.new('RGBA', im.size); nu or souder(gal, cx, fy, net(palier(x0, x1, [(ech-11, ech+11)]))); G = np.array(gal)
    pied = (b[..., 3] > 0) & (Y < fy+10-np.minimum(4, ((X-cx)/13.)**2)*(np.abs(X-cx) < 26)); om = np.roll(b[..., 3] > 0, 5, 1) & ~(b[..., 3] > 0) & (Y >= fy) & (Y < fy+10) & (G[..., 3] > 0); G[om, :3] = (G[om, :3]*.6).astype(np.uint8); G[pied] = 0; im.alpha_composite(U8(G))
    a = np.array(im).astype(int); bord_ = (np.array(gal)[..., 3] > 0) & pied; bord_ &= np.roll((G[..., 3] > 0) & ~pied, -1, 0); a[bord_] = N; im = U8(a)
    for s in (() if nu else (-1, 1)): collier(im, bois_, cx+s*(w+7), fy-9, 10, 1)
    if not nu: collier(im, bois_, cx-1, fy-34, 11, 0); echelle2(im, cx+ech, sol+4, z-PROF+22)
    fe = Image.new('RGBA', im.size); F = [(-w-10, z+80, 30, 15), (w+10, z+82, 30, 15), (-w+18, z+98, 34, 17), (w-16, z+100, 34, 17), (0, z+112, 40, 19), (-w-20, z+64, 20, 10), (w+21, z+66, 20, 10), (-24, z+126, 31, 15), (25, z+130, 31, 15), (1, z+142, 28, 13)]
    A.feuillage(fe, au_(F), A.VERT, 'ronde', 9+g, (3, 2), 1., 3, None); e = np.array(fe)[..., 3] > 0; i = np.array(im)[..., 3] > 0; assombrir(im, np.roll(e, 8, 0) & ~e & i, .62); im.alpha_composite(fe); return im, cx, sol
def du_lac(q, x, y):
    """une tente de la bande du lac : l'arête de poisson à la craie"""
    i, ox, oy = q[:3]; return Image.fromarray(np.array(MQ.marque(np.array(i).copy(), ox+x, oy+y, 'lac', T=(38, 92, 92))).astype(np.uint8)), ox, oy
def pieces():
    im = Image.new('RGBA', (900, 820), (196, 164, 100, 255)); souder(im, 290, 360, epave()); souder(im, 640, 250, du_lac(tente2(58, 72, 46, 1), 30, -40))
    souder(im, 120, 560, barricade(5, 4)); souder(im, 260, 560, barricade(5, 9)); souder(im, 400, 560, barricade(4, 12)); souder(im, 650, 780, guet_()); return im
def camp(niveau=0):
    """niveau 1 : le bateau, le cabanon, une tente (6 places) ; 2 : trois tentes et une neuve, l'arbre de guet, les barricades (10) ; 3 : un deuxième cabanon sur l'eau, trois tentes au nord (14) ; 0 : le camp validé (9). La forêt et la rive ne changent pas d'un niveau à l'autre."""
    n = int(niveau); moyen, grand = n != 1, n in (0, 3)
    lac = '27.6,38.8 28.8,36.4 31.6,35.5 35,36.3 37.6,35.9 39.2,36.7 39.5,37.8 38.9,39.2 39.2,40.3 38.5,41.9 36.8,42.7 32.8,43.2 29.6,42.5 27.9,41'; gr = '39,36.9 38.6,39.2 38.7,40.4 38.2,41.9 40,42 41.5,41.5 42.4,40.4 42.3,38.4 41.7,37.2 40.4,36.7'
    L = [Q_(260, 900, 1120, 990), Q_(620, 760, 692, 910), Q_(536, 572, 776, 764), Q_(560, 980, 630, 1140)]      # la jetée, la terrasse du cabanon, un petit ponton
    if moyen: L += [Q_(820, 980, 890, 1170)]
    if grand: L += [Q_(*((196, 640, 396, 800) if n == 0 else (150, 600, 396, 800))), Q_(260, 790, 332, 910)]      # le coin de pêche, relié des deux côtés
    bq = [B_(590-66, 1060, 's'), B_(826, 690, 'n')]+[B_(920, 1080, 's')]*moyen+[B_(166 if n == 0 else 120, 740, 's')]*grand
    v = base_(L, bq, [(960, 300, 1640, 1160), (1190, 1100, 1310, 1240)] if n else [(960, 300, 1640, 1160)], lac, gr, [(1, 'camp', [(X0_+x/160, Y0_+y/160) for x, y in ((1668, 810), (1610, 800), (1580, 803))])])
    v.met(epave(430), 1240, 680)
    for x, y in ((1290, 606), (1312, 612)): v.nu(ME.tonneau(0, 0), x, y, 687)
    v.homme(1240, 634, 'chef de bande', 'S', 686)
    TE = [(du_lac(tente2(58, 72, 46, 1), 38, -34), 1200, 916)]; OB = [(DE.piece('sechoir'), 1092, 772), (DE.piece('poisson'), 1116, 812)]
    if moyen:
        TE += [(cone(46, 104, 1, False, False), 1400, 890), (du_lac(tente2(50, 64, 40, 3, 'rouge', False), 33, -30), 1480, 1046), (cone(42, 92, 3, False, False), 1150, 1100)]
        OB += [(DE.piece('sechoir'), 1310, 800), (viandes(), 1440, 762), (ratelier(), 1330, 1112), (cible(), 1390, 430), (barricade(5, 4), 1560, 736), (barricade(5, 9), 1572, 890)]
    if n > 1: TE += [(cone(42, 92, 6, False, False), 1250, 1152)]
    if n == 3: TE += [(cone(40, 90, 8, False, False), 1238, 372), (cone(44, 98, 5), 1324, 396), (du_lac(tente2(46, 62, 38, 4, 'rouge', False), 30, -28), 1456, 382)]
    if grand: OB += [(DE.piece('farine'), 1470, 450)]
    for q, x, y in TE+OB: v.met(q, x, y)
    v.met(K.feu(), 1330, 990); table_(v, 1244, 1040)
    for x, y, g in ((1284, 1000, 1), (1380, 1006, 0), (1334, 1040, 2)): v.met(K.souche(g), x, y)
    if moyen:
        for x, y in ((1462, 684), (1488, 696)): v.nu(ME.tonneau(0, 0), x, y)
        v.homme(1366, 972, 'bandit', 'O'); v.homme(1521, 440, 'bandit', 'O', 549)
    v.homme(1298, 980, 'bandit', 'E'); v.met(guet_(nu=not moyen), 1548, 548)
    # ce qui traîne sur la plage
    for x, y, k in ((1060, 1060, 0), (1420, 330, 1))+(((1400, 880, 2), (1470, 760, 0)) if n == 1 else ()):
        if n != 3 or y != 330: v.met(K.branche(k), x, y)
    # les pontons
    v.haut = 200; v.met(murs(100, -16, 16), 694, 664); v.met(DE.piece('sechoir'), 728, 740); v.nu(ME.tonneau(0, 0), 562, 680); v.met(DE.piece('poisson'), 578, 736); v.homme(672, 706, 'bandit', 'S'); v.nu(ME.tonneau(0, 0), 1096, 926)
    if moyen: v.nu(ME.tonneau(0, 0), 496, 932)
    if grand: v.pont(960, 400, 690, 532, 660, 10, 3)
    if n == 0: v.met(DE.piece('sechoir'), 250, 706); v.met(DE.piece('sechoir'), 342, 706); v.met(DE.piece('poisson'), 350, 768); v.nu(ME.tonneau(0, 0), 222, 776); v.homme(232, 738, 'bandit', 'O')
    if n == 3: v.met(murs(100, -16, 16), 300, 692); v.met(DE.piece('sechoir'), 340, 776); v.met(DE.piece('poisson'), 212, 776); v.nu(ME.tonneau(0, 0), 182, 690); v.nu(ME.tonneau(0, 0), 206, 700); v.homme(268, 748, 'bandit', 'O')
    v.haut = 0
    return v.c.rend()
if __name__ == '__main__': globals()[sys.argv[1]](*map(int, sys.argv[3:])).convert('RGB').save(sys.argv[2])
