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
def arete(L=78, T=EAU_V):
    """l'arête de poisson de la bande (`marques.MARQUES['lac']`, celle des trésors), en grand, au pinceau : la tête et son œil à droite, quatre côtes couchées, la queue en éventail"""
    from PIL import ImageDraw
    k = L/17; im = Image.new('L', (L+8, round(k*8)+8), 0); d = ImageDraw.Draw(im); o = 4; cy = o+k*4; e = max(3, round(k*.72)); P = lambda x, y: (o+x*k, cy+y*k)
    d.line([P(2, 0), P(6, -.12), P(10, .05), P(13, 0)], fill=255, width=e)
    for s in (-1, 1):
        d.polygon([P(2.6, 0), P(1.6, s*1.3), P(.2, s*3.1), P(.9, s*1.2), P(1.2, 0)], fill=255)      # la queue
        for x, h in ((5.4, 2.6), (8, 3.1), (10.6, 2.9)): d.line([P(x+.5, 0), P(x+.1, s*h*.55), P(x-.9, s*h)], fill=255, width=max(2, e-1))
    d.polygon([P(12.2, -.6), P(12.9, -2), P(14.4, -2.1), P(16.1, -1), P(16.8, .2), P(15.2, .5), P(16.4, 1.1), P(14.6, 2.1), P(12.9, 1.9), P(12.2, .6)], fill=255); d.ellipse([*P(13.9, -1.1), *P(14.9, -.1)], fill=0)
    return np.array(im) > 127
def grande_voile(w=112, h=88):
    """la grande voile : écrue, cousue en trois lés, une pièce de cuir, l'arête peinte"""
    a = np.zeros((h+16, w+16, 4), int); Y, X = grille(a); x, y = X-8-w/2, Y-6; u = x/(w/2); larg = w/2-3*np.sin(np.clip(y/h, 0, 1)*np.pi); m = (np.abs(x) <= larg) & (y >= 0) & (y <= h-5+5*u**2)
    c = np.where(np.abs(((u+1)*3) % 1-.5) < .18, 3, 2)+(u > .1)*(np.abs(((u+1)*3) % 1-.62) < .1); c = np.where((y < 4) | (y > h-9), 1, c); mets(a, m, ECRU, np.clip(c, 0, 4))
    for v in (1, 2): mets(a, m & (np.abs(y-h*v/3) < .6), ECRU, 1, False)
    q = (np.abs(x+w*.36) <= 7) & (np.abs(y-h*.76) <= 6); mets(a, q, CUIR_, 2, False); mets(a, autour(q) & ~q & ((X+Y) % 3 > 0), ECRU, 4, False)
    z = arete(round(w*.7)); hh, ww = z.shape; X0, Y0 = 8+w//2-ww//2, 6+round(h*.43)-hh//2; M_ = np.zeros(X.shape, bool); M_[Y0:Y0+hh, X0:X0+ww] = z; use = (X*7+Y*13+X*Y) % 23 == 0; mets(a, M_ & m & ~use, VERT_N, np.where(c > 2, 2, 1), False); return U8(a)
def borde(a, ox, oy, P, H, tops, gap):
    """le bordé repeint à plat : chaque virure suit la courbe de la coque d'un bout à l'autre, un joint net, quelques veines ; rien ne bave aux angles. tops(x) : la hauteur du pont"""
    C_ = [q for q in FL.aretes(P) if q[1] > .05]; D_ = [q for q in FL.aretes(P) if q[1] < -.05]; fait = np.zeros(a.shape[:2], bool); x0, x1 = int(min(p[0] for p in P)), int(max(p[0] for p in P))+1; bas = {}
    for x in range(x0, x1+1):
        t = tops(x); fin = t+(0 if gap[0] <= x <= gap[1] else 7)
        for z4 in range(0, int(fin*3)):
            z = z4/3; dec = lambda p: p*min(0, z-H); L = [((d+dec(p)-n*(x+.5))/b, n) for n, b, d, p in C_]; y, n = min(L); fond = max((d+dec(p)-n_*(x+.5))/b for n_, b, d, p in D_)
            if y < fond: continue
            zi = int(z); k = zi//6; r_ = zi % 6; lum = 1 if n > .45 else -1 if n < -.45 else 0; g = (k*37) % 50; u = (x+300+g*3)
            if zi >= t: T, c = BRUN, 2 if zi > t else 0
            elif t-5 <= zi < t-1: T, c = VERT_N, 2+(zi == t-2)
            elif zi == t-1 or zi == t-6: T, c = BRUN, 0
            elif 17 <= zi <= 20: T, c = BRUN, 3 if zi == 20 else 1 if zi == 17 else 2
            elif lum: T, c = BOIS_N, 0 if zi % 12 == 0 else 2      # de biais, le bois se tasse : un joint sur deux, pas de veine
            else: T, c = BOIS_N, 0 if r_ == 0 else 3 if r_ == 5 else 2-((u//9) % 5 == 0 and r_ == 2)-((u//7) % 6 == 1 and r_ == 4); c = 0 if u % 74 == 0 else c
            Y_ = oy+int(round(y-z)); X_ = ox+x
            if 0 <= Y_ < a.shape[0] and 0 <= X_ < a.shape[1]: a[Y_, X_, :3] = rgb(T)[max(0, min(4, c+lum if c else 0))]; a[Y_, X_, 3] = 255; fait[Y_, X_] = True; bas[x] = max(bas.get(x, 0), Y_)
    vide_ = a[..., 3] < 255; a[fait & autour(vide_ & ~fait)] = N
    return bas
@functools.lru_cache(None)
def epave(L=430):
    """le bateau de la cheffe tiré au sec : son logis à la poupe, des marches pour y monter, une planche jusqu'au sable, la coque ouverte d'une porte ; il tient parce qu'il est ensablé"""
    import tresors as TR
    l, H = 88, 38; a = -L/2; xp, xq = PLANCHE_X, PORTE_X; K, P = FL.coque(L, l, H, EAU_V, ECRU, 1, trou=(xp-12, xp+12), m=BOIS_N); g1 = a+118; HG = 28
    K += FL.gaillard(P, H, H, H+HG, a-20, g1, BOIS_N, EAU_V)+FL.cabine(a+24, a+94, -l+16, -26, H+HG, 30, 1)+FL.gaillard(P, H, H, H+14, L/2-80, L/2+24, BOIS_N, EAU_V)+FL.cabestan(L/2-50, -l/2+4, H+14); n = 5
    for k in range(n): z_ = H+HG-(k+1)*HG/(n+1); x_ = g1+k*9; K += [pave(x_, x_+9, -52, -28, H, z_-2.4, BOIS_N, 'bois', lame=5, g=groupe(), dt=1), pave(x_-1, x_+9.6, -52, -26.6, z_-2.4, z_, FL.PONT, 'bois', axe='y', lame=5, g=groupe(), dt=0)]      # les marches, du pont au gaillard
    K += FL.porte_(a+59, -26, H+HG, 18, 24)+sum((FL.fen_(x, -26, H+HG+8, 12, 12) for x in (a+37, a+81)), [])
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
    for x0, x1, h in ((a+38, xp-16, 13), (xp+15, xq-15, 8), (xq+15, L/2-34, 15)):      # une seule congère, creusée devant la planche et la porte ; son pied se perd dans la plage
        d = np.minimum(u-x0, x1-u); dome = np.clip(d/26, 0, 1)**.6; s_ = (1.8*np.sin(u*.06+1)+1.2*np.sin(u*.15)+.8*np.sin(u*.33))*dome; pied = np.maximum(B, oy-14)+15+2*np.sin(u*.21)+1.5*np.sin(u*.5); m |= (d >= 0) & (Y >= B-h*dome-s_) & (Y <= pied-6*(1-dome))
    bord = m & ~np.roll(m, 1, 0); oh = (np.roll(bord, -1, 0) | np.roll(bord, -2, 0)) & ~m & (a_[..., 3] == 255); a_[oh, :3] = (a_[oh, :3]*.72).astype(int)
    loin = (np.abs(u-xq) > 16) & (u > a+40); a_[loin & (a_[..., 3] < 255) & (Y > B)] = 0      # sous la congère, plus d'ombre de coque
    TR.tas(a_, m, 'sable'); i = U8(affine(a_.clip(0, 255).astype(np.uint8))); souder(i, ox, oy, net(VI.rends(FL.passerelle(xp, H, 22, 38), 200, 200, bas=70))); return i, ox, oy
def du_lac(q, x, y):
    """une tente de la bande du lac : l'arête de poisson à la craie"""
    i, ox, oy = q[:3]; return Image.fromarray(np.array(MQ.marque(np.array(i).copy(), ox+x, oy+y, 'lac', T=(38, 92, 92))).astype(np.uint8)), ox, oy
def pieces():
    im = Image.new('RGBA', (900, 420), (196, 164, 100, 255)); souder(im, 290, 360, epave()); souder(im, 640, 250, du_lac(tente2(58, 72, 46, 1), 30, -40)); return im
def camp():
    lac = '27.6,38.8 28.8,36.4 31.6,35.5 35,36.3 37.6,35.9 39.2,36.7 39.5,37.8 38.9,39.2 39.2,40.3 38.5,41.9 36.8,42.7 32.8,43.2 29.6,42.5 27.9,41'; gr = '39,36.9 38.6,39.2 38.7,40.4 38.2,41.9 40,42 41.5,41.5 42.4,40.4 42.3,38.4 41.7,37.2 40.4,36.7'
    L = [Q_(260, 900, 1120, 990), Q_(620, 760, 692, 910), Q_(536, 572, 776, 764), Q_(820, 980, 890, 1170), Q_(560, 980, 630, 1140),      # la jetée, la terrasse du cabanon, deux petits pontons
         Q_(196, 640, 396, 800), Q_(260, 790, 332, 910)]      # le coin de pêche, relié des deux côtés
    import plan as PL
    v = base_(L, [B_(590-66, 1060, 's'), B_(920, 1080, 's'), B_(826, 690, 'n'), B_(166, 740, 's')], [(960, 300, 1640, 1160)], lac, gr, [(1, 'camp', [(X0_+x/160, Y0_+y/160) for x, y in ((1668, 810), (1610, 800), (1580, 803))])])
    r = random.Random(4)
    v.met(epave(430), 1240, 680)
    for x, y in ((1290, 606), (1312, 612)): v.nu(ME.tonneau(0, 0), x, y, 687)
    v.homme(1240, 634, 'chef de bande', 'S', 686)
    TE = ((du_lac(tente2(58, 72, 46, 1), 38, -34), 1200, 916), (cone(46, 104, 1, False, False), 1400, 890), (du_lac(tente2(50, 64, 40, 3, 'rouge', False), 33, -30), 1480, 1046), (cone(42, 92, 3, False, False), 1150, 1100))
    OB = ((DE.piece('sechoir'), 1092, 772), (DE.piece('poisson'), 1116, 812), (DE.piece('sechoir'), 1310, 800), (viandes(), 1440, 762), (ratelier(), 1330, 1112), (cible(), 1390, 430), (DE.piece('farine'), 1470, 450), (pieux(5, 4, True), 1560, 736), (pieux(5, 9, True), 1572, 890))
    for q, x, y in TE+OB: v.met(q, x, y)
    v.met(K.feu(), 1330, 990); table_(v, 1244, 1040)
    for x, y, g in ((1284, 1000, 1), (1380, 1006, 0), (1334, 1040, 2)): v.met(K.souche(g), x, y)
    for x, y in ((1480, 690), (1506, 700)): v.nu(ME.tonneau(0, 0), x, y)
    for x, y, d in ((1298, 980, 'E'), (1366, 972, 'O')): v.homme(x, y, 'bandit', d)
    v.met(GU.sapin(), 1544, 540)
    # ce qui traîne sur la plage
    for x, y, k in ((1060, 1060, 0), (1420, 330, 1)): v.met(K.branche(k), x, y)
    # les pontons
    v.haut = 200; v.met(murs(100, -16, 16), 694, 664); v.met(DE.piece('sechoir'), 728, 740); v.nu(ME.tonneau(0, 0), 562, 680); v.met(DE.piece('poisson'), 578, 736); v.homme(672, 706, 'bandit', 'S')
    v.met(DE.piece('sechoir'), 250, 706); v.met(DE.piece('sechoir'), 342, 706); v.met(DE.piece('poisson'), 350, 768); v.nu(ME.tonneau(0, 0), 222, 776); v.homme(232, 738, 'bandit', 'O')
    v.nu(ME.tonneau(0, 0), 1096, 926); v.nu(ME.tonneau(0, 0), 496, 932); v.pont(960, 400, 690, 532, 660, 10, 3); v.haut = 0
    return v.c.rend()
if __name__ == '__main__': globals()[sys.argv[1]]().convert('RGB').save(sys.argv[2])
