"""Trois directions pour le camp du lac (janvier 2027), en esquisse à taille réelle, sur la vraie carte ; rien n'est encore dans le plan.
a : le village sur pilotis (une grande allée droite, deux maisons de chaque côté, le bateau de la cheffe au bout) ; b : le bateau échoué (un grand navire sur la grève, le camp à l'abri de sa coque) ; c : les radeaux (un grand radeau au milieu, quatre autour, des ponts suspendus).
Repris : les pontons et les barques, la coque, les mâts et la cabine de `flotte`, les radeaux et le carrelet de `flottants`, les cabanes, tentes, ponts suspendus, râteliers et étendoirs du camp de la forêt, la vasque, le sapin de guet.
python3 camp_lac.py a|b|c|pieces <png>"""
import sys; sys.dont_write_bytecode = True
import functools, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from camp_foret2 import *
import camp_foret2 as CF, flotte as FL, flottants as FT, galion as G, barques as BQ, peche as PE
BOIS_N = A.gam('241a18 40302a 604a3e 846856 a88c74'); EAU_V = A.gam('0c3434 145454 1e7c78 3cb0a4 90dccc'); ECRU = A.gam('6e5a3c 9c8660 c8b086 e2d0a4 f4e8c8')
def voile_(w, h, g=1):
    """une grande voile carrée, rapiécée, l'arête de poisson de la bande peinte dessus"""
    a = np.zeros((h+16, w+16, 4), int); Y, X = grille(a); x, y = X-8-w/2, Y-6; r = random.Random(g); larg = w/2-3*np.sin(np.clip(y/h, 0, 1)*np.pi); bas_ = h-5+5*(np.abs(x)/(w/2))**2
    m = (np.abs(x) <= larg) & (y >= 0) & (y <= bas_); u = x/(w/2); c = 2+(np.sin(u*7.5+y*.02) > .25)*1+(u > .1)*(np.sin(u*7.5+y*.02) > .8)-(y > h-11)*1; c = np.where(y < 4, 1, c); mets(a, m, ECRU, np.clip(c, 0, 4))
    for k in (1, 2): mets(a, m & (np.abs(y-h*k/3) < .6), ECRU, 1, False)
    for px, py, l in ((-w*.34, h*.62, 13), (w*.27, h*.12, 11)):
        q = (np.abs(x-px) <= l/2) & (np.abs(y-py-l/2) <= l/2); mets(a, q, EAU_V, 1, False); mets(a, autour(q) & ~q & ((X+Y) % 2 == 0), ECRU, 4, False)
    k = 3; xx, yy = np.floor((x+k*9)/k), np.floor((y-h*.36)/k); B = ('...............##.', '.##....#..#..#.###', '####...#..#..#.##.', '#.##############..', '####...#..#..#.##.', '.##....#..#..#.###', '...............##.'); z = np.zeros(X.shape, bool)
    for j, l in enumerate(B):
        for i, t in enumerate(l):
            if t == '#': z |= (xx == i) & (yy == j)
    mets(a, z & m, EAU_V, 1, False); return U8(a)
@functools.lru_cache(None)
def bateau(L=340, quai=True, echoue=False):
    """le bateau de la cheffe : le bois noirci, le liston vert de la bande, son logis à la poupe, la grande voile rapiécée, une hune pour le guet"""
    l, H = 84, 36; a = -L/2; K, P = FL.coque(L, l, H, EAU_V, ECRU, 1, trou=(-14, 14) if quai else None, m=BOIS_N); y = -24
    K += FL.gaillard(P, H, H, H+28, a-20, a+112, BOIS_N, EAU_V)+FL.cabine(a+22, a+92, -l+16, -22, H+28, 30, 1)+FL.gaillard(P, H, H, H+14, L/2-78, L/2+24, BOIS_N, EAU_V)+FL.cabestan(L/2-50, -l/2+4, H+14)+FL.barre(a+102, -14, H+28)[:0]
    K += FL.porte_(a+57, -22, H+28, 18, 24)+sum((FL.fen_(x, -22, H+36, 12, 12) for x in (a+35, a+79)), [])+sum((FL.fen_(x, .4, H+8, 12, 13, forme='ronde') for x in (a+44, a+66, a+88)), [])
    K += FL.ecoutille(52, -16, H)+FL.mat(20, -l/2, H, 176, FL.TOILE, 96, vergue=())+FL.vigie(20, -l/2, H+138)+FL.mat(L/2-92, -l/2-8, H, 120, ECRU, 54, 2)+FL.beaupre(P, H+14, 50)+(FL.passerelle(0, H, 20, 34) if quai else [])
    K += [rondin(20-54, 20+54, -l/2+5, H+132, 2, FONCE, 'uni', g=groupe(), dt=1)]
    v = voile_(100, 82); W = L+120
    i, ox, oy = FL.monte(K, P, H, W, 300, bas=60, peint=[lambda im, ox, oy: FL.haubans(im, ox, oy, 20, H+128, l, (-8, 0), H), lambda im, ox, oy: im.alpha_composite(v, (ox+20-58, oy+round(-l/2+5)-H-132-5)), FL.peint(FL.ANCRE, L//2-52, -10), lambda im, ox, oy: FL.flamme(im, ox+21, oy-l//2-H-178, EAU_V, 34)])
    return i, ox, oy
def planche_():
    """la planche du bateau, seule : elle se pose par-dessus le bord du ponton"""
    i, ox, oy = bateau(340); a = np.array(i); Y, X = grille(a); a[(np.abs(X-ox) > 11) | (Y < oy-37)] = 0; return U8(a), ox, oy
@functools.lru_cache(None)
def radeau_(w, d):
    """le radeau de tonneaux, son écume"""
    im, ox, oy = FT.radeau(w, d); G.ecume_g(im, ox, oy, None, 200); return G.propre((im, ox, oy))
@functools.lru_cache(None)
def coque_echouee(L=420):
    """le même bateau, tiré sur la grève : ni écume ni passerelle, des planches clouées sur ses trous, une porte ouverte au ras du sable, des étais"""
    g0 = FL.ecume; FL.ecume = lambda P, H: lambda im, ox, oy: None
    try: i, ox, oy = bateau.__wrapped__(L, False)
    finally: FL.ecume = g0
    i = i.copy(); p, px, py = VI.rends(FA.porte(0, h=24, w=17), 90, 90, bas=30); i.alpha_composite(coupe(p), (ox-62, oy-coupe(p).height-4))
    a = np.array(i).astype(int); Y, X = grille(a)
    for x, y, l, k in ((-4, -27, 34, 0), (2, -20, 28, 1), (-2, -13, 31, 0), (96, -24, 26, 1), (92, -17, 30, 0)): m = rect(a, ox+x, oy+y, ox+x+l, oy+y+5); mets(a, m, BOIS, np.where(Y == oy+y, 4, np.where(Y == oy+y+5, 1, 3-k))); a[oy+y+2, [ox+x+2, ox+x+l-2]] = N
    i = U8(affine(a.astype(np.uint8)))
    return i, ox, oy
X0_, Y0_, X1_, Y1_ = 32.5, 34.8, 44.5, 44.
def base_(quais, barques, place=(), lac=None, plage=None, routes=()):
    """le vrai bout d'île, avec d'autres pontons (et, pour b, une autre rive) ; rend la vue et ses raccourcis"""
    import monde as M, plan as PL
    PL.QUAIS[:] = [q for q in PL.QUAIS if not (32.9 < q[0] < 43 and 36 < q[1] < 43)]+list(quais); PL.BARQUES[:] = list(barques); PL.R += list(routes)
    if lac: PL.LACS['le lac du camp'] = PL.rive_nat(PL.P_(lac), 40)
    if plage: PL.PLAGES.append(('la grève de la bande', PL.P_(plage)))
    libre = M.Coin.libre
    def libre_(s):
        ok, dur = libre(s); gx, gy = s.P(X0_, Y0_); Y, X = np.mgrid[:s.h, :s.w]; X = X-gx; Y = Y-gy; z = np.zeros(ok.shape, bool)
        for a, b, c, d in place: z |= (X > a) & (X < c) & (Y > b) & (Y < d)
        return ok & ~z, dur
    M.Coin.libre = libre_
    try: c = M.lieu(X0_, Y0_, X1_, Y1_)
    finally: M.Coin.libre = libre
    gx, gy = map(round, c.P(X0_, Y0_))
    class V: pass
    v = V(); v.c = c; v.at = lambda rang, f: c.mets(gy+rang, lambda im: f(im)); v.gx, v.gy = gx, gy
    v.met = lambda q, x, y, rang=None: v.at(y+v.haut if rang is None else rang, lambda im: souder(im, gx+x, gy+y, q))
    v.nu = lambda f, x, y, rang=None: v.met((lambda i: (i, i.width//2, i.height-2))(coupe(ME.rends(f, (170, 130, 85, 105)))), x, y, rang)
    v.haut = 0      # sur un ponton, tout se pose par-dessus ses planches : un rang plus haut
    v.homme = lambda x, y, r='bandit', vue='S', rang=None: v.met((gens(r, vue), 16, 36), x, y, rang)
    v.pont = lambda rang, x0, y0, x1, y1, cr=14, g=1: v.at(rang, lambda im: pont(im, gx+x0, gy+y0, gx+x1, gy+y1, cr, 17, g))
    return v
B_ = lambda x, y, sens: (X0_+x/160, Y0_+y/160, sens)
Q_ = lambda x0, y0, x1, y1: (X0_+(x0+min(x1-x0, y1-y0)/2)/160, Y0_+(y0+min(x1-x0, y1-y0)/2)/160, X0_+(x1-min(x1-x0, y1-y0)/2)/160, Y0_+(y1-min(x1-x0, y1-y0)/2)/160, min(x1-x0, y1-y0)/320)      # un ponton donné par ses quatre bords, en pixels
def table_(v, x, y, rang=None):
    r = y+v.haut if rang is None else rang; v.nu(ME.table(-32, 32, 0, 24), x, y, r); v.at(r+.5, lambda im: im.alpha_composite(q := ME.carte_ile(26, 48), (v.gx+x-q.width//2, v.gy+y-14-q.height)))
def a():
    """le village sur pilotis : une seule grande allée droite, trois travées égales, le bateau de la cheffe au bout"""
    C = (544, 928, 1344); L = [Q_(300, 650, 1590, 758), Q_(828, 620, 1028, 788)]      # l'allée, et sa place au milieu
    L += [Q_(C[1]-36, 500, C[1]+36, 640), Q_(C[2]-36, 500, C[2]+36, 660), Q_(C[0]-36, 750, C[0]+36, 900), Q_(C[1]-36, 780, C[1]+36, 900), Q_(C[2]-36, 750, C[2]+36, 930)]
    P = ((C[1], 420), (C[2], 420), (C[0], 980), (C[1], 980)); L += [Q_(x-120, y-88, x+120, y+88) for x, y in P]
    v = base_(L, [B_(C[2]-66, 850, 's'), B_(350, 830, 's'), B_(C[1]+190, 900, 's'), B_(1120, 540, 'n')]); 
    v.haut = 200
    for k, (x, y) in enumerate(P):
        v.met(murs(100, -16 if k % 2 else 14, 16 if k % 2 else -18), x, y+4); s = 1 if k % 2 else -1
        v.met((DE.piece('sechoir'), viandes(), viandes(), DE.piece('sechoir'))[k], x+s*62, y+66); v.nu(ME.tonneau(0, 0), x-s*100, y+10)
        if k in (1, 2): v.met(DE.piece('poisson'), x-s*66, y+66)
        if k != 3: v.homme(x-s*16, y+58, 'bandit', 'S')
    v.pont(640, C[1]+124, 404, C[2]-124, 404, 12, 2); v.pont(1200, C[0]+124, 964, C[1]-124, 964, 12, 3)
    v.met(bateau(340), 540, 634, 640); v.met(planche_(), 540, 634, 900); v.homme(540-30, 584, 'chef de bande', 'S', 641)
    v.met(K.feu(), 928, 706); table_(v, 985, 760); v.homme(880, 700, 'bandit', 'E')
    v.nu(ME.tonneau(0, 0), 1010, 668); v.met(ratelier(), 1160, 700); v.nu(ME.tonneau(0, 0), 330, 678); v.met(DE.piece('poisson'), 380, 740); v.haut = 0; v.met(pieux(5, 4), 1560, 640); v.met(pieux(5, 9), 1560, 800); v.met(GU.sapin(), 1480, 1120)
    return v.c.rend()
def b():
    """le bateau échoué : un grand navire tiré sur la grève, sa coque abrite le camp"""
    lac = '27.6,38.8 28.8,36.4 31.6,35.5 35,36.3 37.6,35.9 39.2,36.7 39.5,37.8 38.9,39.2 39.2,40.3 38.5,41.9 36.8,42.7 32.8,43.2 29.6,42.5 27.9,41'; gr = '39,36.9 38.6,39.2 38.7,40.4 38.2,41.9 40,42 41.5,41.5 42.4,40.4 42.3,38.4 41.7,37.2 40.4,36.7'
    v = base_([Q_(560, 900, 1120, 990), Q_(620, 980, 690, 1180), Q_(820, 980, 890, 1160), Q_(820, 740, 890, 910)], [B_(590, 1090, 's'), B_(920, 1080, 's'), B_(790, 800, 'n')], [(960, 300, 1600, 1160)], lac, gr)
    v.met(ombre_(200), 1230, 676, 1); v.met(coque_echouee(420), 1230, 680)
    for x, s in ((1050, 1), (1160, -1), (1330, 1), (1400, -1)): v.at(684, lambda im, x=x, s=s: perche(im, v.gx+x, v.gy+638, v.gx+x-s*16, v.gy+694, 2.6))
    v.at(685, lambda im: echelle2(im, v.gx+1290, v.gy+700, 66)); v.homme(1210, 640, 'chef de bande', 'S', 686)
    for q, x, y in ((tente2(58, 72, 46, 1), 1210, 900), (cone(46, 104, 1, False, False), 1380, 880), (tente2(50, 64, 40, 3, 'rouge', False), 1500, 1020), (cone(42, 92, 3, False, False), 1180, 1090), (DE.piece('sechoir'), 1300, 810), (DE.piece('sechoir'), 1085, 765), (viandes(), 1480, 760), (ratelier(), 1330, 1100), (DE.piece('poisson'), 1120, 800)): v.met(q, x, y)
    v.met(K.feu(), 1340, 980); table_(v, 1205, 757)
    for x, y, g in ((1290, 1000, 1), (1390, 1000, 0), (1342, 1030, 2)): v.met(K.souche(g), x, y)
    for x, y in ((1470, 690), (1496, 700), (1390, 745)): v.nu(ME.tonneau(0, 0), x, y)
    for x, y, d in ((1305, 970, 'E'), (1375, 960, 'O'), (1100, 830, 'S')): v.homme(x, y, 'bandit', d)
    v.haut = 200; v.homme(700, 950, 'bandit', 'O'); v.nu(ME.tonneau(0, 0), 1096, 930); v.haut = 0
    v.met(GU.sapin(), 1490, 560); v.met(pieux(5, 4), 1560, 900); v.met(pieux(5, 9), 1540, 640)
    return v.c.rend()
def c():
    """les radeaux : le camp flotte ; un grand radeau au milieu, le bateau amarré derrière, tout se rejoint par des ponts suspendus"""
    v = base_([], []); R = ((820, 850, 360, 230), (250, 690, 220, 130), (1270, 690, 220, 130), (1250, 970, 220, 130)); r = 2000
    v.met(bateau(340), 820, 590, 590); v.met(planche_(), 820, 590, r)
    for x, y, w, d in R: v.met(radeau_(w, d), x, y)
    v.met(FT.carrelet(), 368, 960)
    v.pont(r, 362, 595, 638, 680, 18, 1); v.pont(r, 475, 880, 638, 792, 8, 2); v.pont(r, 1002, 680, 1158, 595, 12, 3); v.pont(r, 1002, 792, 1138, 860, 8, 4); v.pont(r, 1382, 600, 1540, 606, 14, 5)
    for q, x, y in ((murs(96, -16, 16), 716, 706), (tente2(58, 72, 46, 1), 242, 640), (tente2(50, 64, 40, 3, 'rouge', False), 1262, 640), (murs(96, 14, -18), 1240, 892), (K.feu(), 840, 750), (DE.piece('sechoir'), 920, 806), (viandes(), 710, 806), (DE.piece('sechoir'), 1290, 934)): v.met(q, x, y, r+y)
    table_(v, 940, 700, r+700)
    for x, y in ((970, 750), (334, 640), (1350, 650), (1330, 884)): v.nu(ME.tonneau(0, 0), x, y, r+y)
    v.homme(806, 742, 'bandit', 'E', r+742); v.homme(876, 738, 'bandit', 'O', r+738); v.homme(1220, 930, 'bandit', 'S', r+930); v.homme(790, 545, 'chef de bande', 'S', 591); v.homme(330, 905, 'bandit', 'O', r+905)
    for x, y, d, k in ((112, 620, 'n', 0), (1112, 990, 's', 1)): v.met(BQ.barque(d, k), x, y)
    v.met(GU.sapin(), 1480, 1180)
    return v.c.rend()
def pieces():
    im = Image.new('RGBA', (1000, 700), (36, 110, 145, 255)); souder(im, 300, 330, bateau()); im.alpha_composite(voile_(100, 82), (600, 20)); souder(im, 640, 600, FT.radeau(260, 130)); souder(im, 800, 300, GU.sapin()); return im
if __name__ == '__main__': globals()[sys.argv[1]]().convert('RGB').save(sys.argv[2])
