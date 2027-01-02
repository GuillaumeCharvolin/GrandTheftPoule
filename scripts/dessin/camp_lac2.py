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
def sable_(h, w): t = np.array(SO.matiere('sable'))[..., :3]; Y, X = np.mgrid[:h, :w]; return t[Y % t.shape[0], X % t.shape[1]]
@functools.lru_cache(None)
def epave(L=430):
    """le bateau de la cheffe tiré au sec : son logis à la poupe, des marches pour y monter, une planche jusqu'au sable, la coque ouverte d'une porte, ses trous bouchés"""
    l, H = 88, 38; a = -L/2; xp, xq = PLANCHE_X, PORTE_X; K, P = FL.coque(L, l, H, EAU_V, ECRU, 1, trou=(xp-12, xp+12), m=BOIS_N); g1 = a+118; HG = 28
    K += FL.gaillard(P, H, H, H+HG, a-20, g1, BOIS_N, EAU_V)+FL.cabine(a+24, a+94, -l+16, -26, H+HG, 30, 1)+FL.gaillard(P, H, H, H+14, L/2-80, L/2+24, BOIS_N, EAU_V)+FL.cabestan(L/2-50, -l/2+4, H+14)
    n = 5
    for k in range(n): z_ = H+HG-(k+1)*HG/(n+1); x_ = g1+k*9; K += [pave(x_, x_+9, -52, -28, H, z_-2.4, BOIS_N, 'bois', lame=5, g=groupe(), dt=1), pave(x_-1, x_+9.6, -52, -26.6, z_-2.4, z_, FL.PONT, 'bois', axe='y', lame=5, g=groupe(), dt=0)]      # les marches, du pont au gaillard
    K += FL.porte_(a+59, -26, H+HG, 18, 24)+sum((FL.fen_(x, -26, H+HG+8, 12, 12) for x in (a+37, a+81)), [])+sum((FL.fen_(x, .4, H+8, 12, 13, forme='ronde') for x in (a+46, a+68, a+90)), [])
    K += FL.ecoutille(66, -34, H)+FL.mat(22, -l/2, H, 184, FL.TOILE, 96, vergue=())+FL.vigie(22, -l/2, H+146)+FL.mat(L/2-100, -l/2-8, H, 124, ECRU, 54, 2)+FL.beaupre(P, H+14, 50)+FL.passerelle(xp, H, 22, 38)+[rondin(22-58, 22+58, -l/2+5, H+140, 2, FONCE, 'uni', g=groupe(), dt=1)]
    v = voile_(108, 86); g0 = FL.ecume; FL.ecume = lambda P, H: lambda im, ox, oy: None
    try: i, ox, oy = FL.monte(K, P, H, L+120, 345, bas=70, peint=[lambda im, ox, oy: FL.haubans(im, ox, oy, 22, H+136, l, (34, 42), H), lambda im, ox, oy: im.alpha_composite(v, (ox+22-62, oy+round(-l/2+5)-H-140-5)), lambda im, ox, oy: FL.flamme(im, ox+23, oy-l//2-H-186, EAU_V, 34)])
    finally: FL.ecume = g0
    i = i.copy(); p = coupe(VI.rends(FA.porte(0, h=25, w=18), 90, 90, bas=30)[0]); i.alpha_composite(p, (ox+xq-p.width//2, oy-p.height-1))
    a_ = np.array(i).astype(int); Y, X = grille(a_)
    for x, y, w, k in ((104, -27, 32, 0), (109, -20, 27, 1), (103, -13, 31, 0), (-96, -18, 30, 1), (-101, -11, 33, 0)): m = rect(a_, ox+x, oy+y, ox+x+w, oy+y+5); mets(a_, m, BOIS, np.where(Y == oy+y, 4, np.where(Y == oy+y+5, 1, 3-k))); a_[oy+y+2, [ox+x+2, ox+x+w-2]] = N
    # le sable remonté contre la coque, sauf devant la porte et sous la planche
    al = (a_[..., 3] == 255); T = sable_(*al.shape); xs = np.arange(al.shape[1]); haut_ = 3+2.2*np.sin(xs*.07+1)+1.4*np.sin(xs*.19); loin = np.minimum(np.abs(xs-ox-xq)-13, np.abs(xs-ox-xp)-14); haut_ = np.minimum(haut_, np.maximum(0, loin*.5))
    for x in xs:
        c = np.nonzero(al[:oy+4, x])[0]
        if not len(c) or not ox-L/2+46 < x < ox+L/2-86 or haut_[x] < 1: continue
        b = c.max(); h = int(haut_[x]); a_[b-h+1:b+1, x, :3] = T[b-h+1:b+1, x]; a_[b-h+1, x, :3] = (T[b-h+1, x]*1.12).clip(0, 255); a_[b-h, x, :3] = 0
    return U8(affine(a_.astype(np.uint8))), ox, oy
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
    v.met(ombre_(200), 1240, 678, 1); v.met(epave(430), 1240, 680)
    for x, s in ((1062, 1), (1152, -1), (1352, 1), (1420, -1)): v.at(684, lambda im, x=x, s=s: perche(im, v.gx+x, v.gy+640, v.gx+x-s*14, v.gy+692, 2.6))
    v.homme(1240, 634, 'chef de bande', 'S', 686)
    TE = ((du_lac(tente2(58, 72, 46, 1), 38, -34), 1200, 916), (cone(46, 104, 1, False, False), 1400, 890), (du_lac(tente2(50, 64, 40, 3, 'rouge', False), 33, -30), 1480, 1046), (cone(42, 92, 3, False, False), 1150, 1100))
    OB = ((DE.piece('sechoir'), 1092, 772), (DE.piece('poisson'), 1116, 812), (DE.piece('sechoir'), 1310, 800), (viandes(), 1440, 762), (ratelier(), 1330, 1112), (cible(), 1390, 430), (DE.piece('farine'), 1470, 450), (pieux(5, 4), 1560, 736), (pieux(5, 9), 1572, 890))
    for q, x, y in TE+OB: v.met(q, x, y)
    v.met(K.feu(), 1330, 990); table_(v, 1244, 1040)
    for x, y, g in ((1284, 1000, 1), (1380, 1006, 0), (1334, 1040, 2)): v.met(K.souche(g), x, y)
    for x, y in ((1480, 690), (1506, 700)): v.nu(ME.tonneau(0, 0), x, y)
    for x, y, d in ((1298, 980, 'E'), (1366, 972, 'O')): v.homme(x, y, 'bandit', d)
    v.met(GU.sapin(), 1544, 540)
    # ce qui traîne sur la plage
    for x, y, k in ((1060, 1060, 0), (1420, 330, 1)): v.met(K.branche(k), x, y)
    # les pontons
    v.haut = 200; v.met(murs(100, -16, 16), 656, 672); v.met(DE.piece('sechoir'), 728, 740); v.nu(ME.tonneau(0, 0), 562, 680); v.met(DE.piece('poisson'), 578, 736); v.homme(650, 712, 'bandit', 'S')
    v.met(DE.piece('sechoir'), 250, 706); v.met(DE.piece('sechoir'), 342, 706); v.met(DE.piece('poisson'), 350, 768); v.nu(ME.tonneau(0, 0), 222, 776); v.homme(232, 738, 'bandit', 'O')
    v.nu(ME.tonneau(0, 0), 1096, 926); v.nu(ME.tonneau(0, 0), 496, 932); v.pont(960, 400, 690, 532, 660, 10, 3); v.haut = 0
    return v.c.rend()
if __name__ == '__main__': globals()[sys.argv[1]]().convert('RGB').save(sys.argv[2])
