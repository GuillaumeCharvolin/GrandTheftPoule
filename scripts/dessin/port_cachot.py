"""Le cachot du port, palier 3 (R, 2/1/2027 : « pas assez beau, ajoute de la ferraille, de la rouille », « attaqué par le sel, par la rouille, et fais un truc grandiose », « les bernacles, encore plus, un bateau un peu rongé »).
Un vaisseau de guerre à la retraite, blindé de plaques qui rouillent, mangé par la mer. Repris : grilles, cage et roue du cachot, portail et sa herse, hune, caillebotis, brasero, tonneaux, fanal. Neuf : plaques, rouille, bernacles, trous, éperon. python3 port_cachot.py <png>"""
import sys; sys.dont_write_bytecode = True
from port_herbo import *
from navires_port import _G
ROU = t3('2c120a 5a2410 8c4018 bc6a2c e0a060'); FE = [c[:3] for c in M.FER]; FEN = t3('14181e 2a323c 444e5c 64707e 8c98a6'); BOIN = gam('16100e 2a1e18 463428 604a38 7c644c'); BN = [c[:3] for c in BOIN]
def bruit(h, w, pas, g):
    R = np.random.RandomState(g); q = Image.fromarray((R.rand(h//pas+3, w//pas+3)*255).astype(np.uint8)).resize((w+2*pas, h+2*pas), 3); return np.array(q)[:h, :w]/255.
def plaque(s, m, x0, x1, z0, z1, B, g=0):
    """une plaque de fer rivetée : le fer sombre, mangé de rouille, un liseré clair en haut, des rivets"""
    p = m & s.rect(x0, x1, z0, z1); R = np.random.RandomState(g+7); k = R.rand()*.25; t = np.where(s.Z >= z1-2, 4, np.where(s.Z < z0+2, 1, 2+(g % 2))); s.met(p, FEN, t); ro = p & (B > .56-k); s.met(ro, ROU, np.where(B > .78-k, 3, np.where(B > .66-k, 2, 1))); s.noir(autour(p) & m)
    for x in range(x0+5, x1-3, 12):
        for z in (z0+5, z1-6): e = p & (np.abs(s.X-x-.5) < 1.1) & (np.abs(s.Z-z-.5) < 1.1); s.met(e, FE, np.where(s.X > x, 1, 4))
def coulures(s, m, L, g=0):
    """la rouille qui coule sous les plaques et les ferrures"""
    R = np.random.RandomState(g)
    for x0, x1, z in L:
        for x in range(x0+2, x1-2, 5):
            if R.rand() < .6: l = R.randint(6, 26); c = m & (np.abs(s.X-x) < (2 if R.rand() < .3 else 1)) & (s.Z < z) & (s.Z > z-l); s.a[c, :3] = (s.a[c, :3]*.45+np.array(ROU[2])*.55).astype(np.uint8)
def bernacles(s, pl, zw, haut, g=0, n=420):
    """les coquillages : serrés au ras de l'eau, plus rares en montant"""
    R = np.random.RandomState(g); xs = np.nonzero(pl.any(0))[0]
    L = sorted(((R.choice(xs)-s.cx, 2+haut*R.rand()**2.1, R.choice((2.2, 3, 3.9), p=(.4, .4, .2))) for _ in range(n)), key=lambda q: -q[1]); T = t3('4c4438 8a7e68 bcae90 e4d8bc fffaf0')
    for x, z, r in L:
        d = np.hypot(s.X-x, zw-z); b = d < r+1; 
        if not (pl & b).any(): continue
        s.noir(pl & b); e = pl & (d < r); s.met(e, T, np.where((s.X-x)+(zw-z) > r*.5, 4, np.where((s.X-x)+(zw-z) < -r*.5, 2, 3))); s.met(pl & (d < r*.38), T, 0)
def trou_(s, pl, zw, x, z, a, b, g=0):
    """un trou rongé : le bord déchiqueté, les membrures, et le fond de la cale derrière"""
    an = np.arctan2(s.Z-z, s.X-x); q = np.hypot((s.X-x)/a, (s.Z-z)/b)+.13*np.sin(an*5+g)+.09*np.sin(an*11+g*2); m = pl & (q < 1); bord = pl & (q < 1.2) & ~m; s.met(bord, BN, np.where((s.X+s.Z) % 5 < 2, 1, 0)); bordage(s, m, s.X+900., 0, t3('0a0706 18100c 281a12 38261a 483424'), 8, 300, g+2); h = m & (q > .8) & (s.Z > z); s.met(h, t3('060404'), 0)
    for u in range(int(-a), int(a), 17): r = m & (np.abs(s.X-x-u) < 3.5); s.met(r, BO, np.where(s.X-x-u > 1, 2, 1)); s.noir(autour(r) & m)
    s.noir(autour(m) & pl)
def cellules(s_im, L): g = cellule(); [colle(s_im, g, x, y) for x, y in L]
def cachot4():
    L, l, H = 900, 200, 156; v = G.BORDE; G.BORDE = BOIN; vis = G.VIOLET
    try: im, ox, oy = G.profil(L=L, l=l, H=H, etages=((212, 250), (262, 150)), avant=(40, 160), mats=(), voiles=(), roi=False, canots=(), fenetres=False)
    finally: G.BORDE = v
    o = Image.new('RGBA', (im.width, im.height+330)); o.paste(im, (0, 330)); im, oy = o, oy+330; p = Pont((im, ox, oy), L, l, H)
    s = toile_de(im, ox, oy); X, Z = s.X, s.Z; a0 = np.array(im); co = a0[..., 3] > 250; Y = np.mgrid[:im.height, :im.width][0]; fond = co.shape[0]-1-np.argmax(co[::-1], 0); zw = np.where(co.any(0), fond, 0)[None, :]-Y
    # le flanc : ce qui est sous le bord avant (et sous l'étage de poupe)
    fl = co & p.avant & (Z < H-16+np.where(X > L/2-250, 46, 0)); flb = co & p.avant & (Z < H-16); B = bruit(im.height, im.width, 9, 3)*.6+bruit(im.height, im.width, 4, 5)*.4; s.a = a0.copy(); s.a[..., 3] = 0
    zz = 30; PL = [(-330, -270, 92, 128), (-262, -206, 60, 84), (-120, -74, 100, 132), (196, 262, 96, 130), (270, 338, 40, 76), (348, 408, 70, 122), (-392, -336, 110, 136)]
    s.a = a0.copy(); vio = (a0[..., 2].astype(int) > a0[..., 0]+30) & (B > .56); s.met(vio, BN, 2); bp = co & (X < -L/2+14) & (a0[..., 0] > 120) & (a0[..., 0].astype(int) > a0[..., 2]+40); s.a[bp, :3] = (s.a[bp, :3]*np.array((.5, .48, .5))).astype(np.uint8)
    bs = [x for x in range(-300, 420, 90)]
    coulures(s, flb, [(a, b, z0) for a, b, z0, z1 in PL], 4)
    for k, q in enumerate(PL): plaque(s, fl, q[0], q[1], q[2], q[3], B, k)
    # la ceinture blindée à la ligne d'eau, et les grandes membrures de fer
    c = flb & (zw >= 0) & (zw < 30); xs = range(-420, 440, 58)
    for k, x in enumerate(xs): q = c & (X >= x) & (X < x+58); s.met(q, FEN, np.where(zw > 27, 4, np.where(zw < 4, 1, 2+(k % 3 == 0)))); r_ = q & (B > .5); s.met(r_, ROU, np.where(B > .7, 3, np.where(B > .6, 2, 1))); s.noir(q & (X == x)); [s.met(q & (np.abs(X-u-.5) < 1.1) & (np.abs(zw-w-.5) < 1.1), FE, np.where(X > u, 1, 4)) for u in (x+7, x+29, x+50) for w in (23,)]
    s.noir(flb & (np.abs(zw-30.5) < .6))
    for x in (-236, -166, 212, 284): b_ = flb & (np.abs(X-x) < 5) & (zw > 30); s.met(b_, FEN, np.where(X-x > 1, 3, np.where(X-x < -2, 1, 2))); r_ = b_ & (B > .55); s.met(r_, ROU, np.where(B > .68, 3, 2)); s.noir(autour(b_) & flb); [s.met(b_ & (np.hypot(X-x, Z-z) < 1.5), FE, 4) for z in range(44, 150, 14)]
    al = flb & (zw < 9+5*np.sin(X*.05)+5*np.sin(X*.13+1)); s.met(al & (B > .42), t3('10241a 1c3c28 30583a 4c7c4c 78a468'), np.where((X*3+Z*5) % 11 < 3, 3, np.where((X+Z*3) % 7 < 2, 1, 2))); bernacles(s, flb, zw, 62, 4, 520)
    sec = flb & (zw > 10); trou_(s, sec, zw, -296, 54, 50, 25, 1); trou_(s, sec, zw, 372, 56, 42, 24, 5); trou_(s, flb, zw, 240, 78, 22, 15, 9)
    im = s.image()
    # les cellules, le portail
    cel = [(x, 46) for x in (-198, -130, 98, 160)]; g = cellule(); [colle(im, g, ox+x, oy-z) for x, z in cel]; por = P_('le portail : arc, herse, vantaux'); colle(im, por, ox-16, oy-30)
    s = toile_de(im, ox, oy)
    for x in (-218, -182, -146, 76, 112, 148, 184): q = s.rect(x-10, x+11, 110, 124); creux(s, q, x-10, x+11, 110, 124, 2); [s.met(s.rect(x+d, x+d+2, 110, 124), FE, np.where(X > x+d, 2, 4)) for d in (-6, 0, 5)]; s.noir(autour(q)); w = s.rect(x-13, x+14, 107, 127) & ~q & ~autour(q); s.met(w, FEN, np.where(Z > 124, 4, 2)); s.noir(autour(w | q | autour(q)))
    ajoute(im, s); [colle(im, g, ox+x, oy-164) for x in (236, 306, 376)]; [colle(im, G.croisee(21, 30), ox+x, oy-224) for x in (338, 376)]
    for x, y in ((-352, 0), (420, 0)): chaine(im, ox+x, oy-122, ox+x+(18 if x < 0 else -14), oy-24)
    # l'éperon de fer
    s = toile_de(im, ox, oy); xe, ze = -L/2+84, 92; e = (X < xe+46) & (X > xe-64) & (np.abs(Z-ze+(X-xe)*.1) < 15*(X-xe+64)/110+1); s.met(e, FEN, np.where(Z-ze+(X-xe)*.1 > 3, 4, np.where(Z-ze+(X-xe)*.1 < -4, 1, 2))); s.met(e & (B > .6), ROU, np.where(B > .72, 3, 2)); s.noir(autour(e)); [s.met(np.hypot(X-xe-d, Z-ze+d*.1) < 1.8, FE, 4) for d in (-20, 0, 18, 36)]; ajoute(im, s)
    p.im = im; p.base = im.copy(); R_ = lambda L_, W=120, H_=140, b=20: rend(L_, W, H_, b)
    # le pont
    C_ = Image.fromarray(CA.cage(3)).convert('RGBA'); ro = Image.fromarray(CA.roue(38, 3)).convert('RGBA'); T = P_('le tonneau')
    for x in (70, 124): p.pose(R_(F.ecoutille(0, 0, 0, 46, 30, True)), x, -40)
    p.pose(ro, -170, -70, 8); p.pose(C_, -96, -44, 6); p.pose(P_('le brasero'), 20, -44, 5); p.pose(T, -232, -110, 4); p.pose(T, -216, -102, 4); gens(Image.new('RGBA', (40, 60)), [(20, 50)]); p.pose(_G[1], -126, -50, 4); p.pose(_G[0], 172, -60, 4)
    def mat_(h, w=15): t = Image.new('RGBA', (60, h+30)); barre(t, 30, h+10, 30, 10, w, SOMB); q = toile_de(t, 30, h+10); [(q.met(b := q.rect(-w//2-2, w//2+3, z, z+7), FEN, np.where(q.Z > z+4, 4, 2)), q.noir(autour(b))) for z in (2, h//3, 2*h//3)]; ajoute(t, q); return t, 30, h+10
    YM = -100
    p.pose(mat_(330), -30, YM, 8, 20); p.pose(mat_(232), -250, YM, 8, 20); im = p.fini(); yb = oy+YM-H
    p2 = mat_(210); pose3(im, p2, ox+330, oy+YM-262)
    # les vergues, les voiles en loques, les cages pendues
    loques(im, ox-30, yb-262, 210, 104); barre(im, ox-150, yb-266, ox+96, yb-262, 11, SOMB); barre(im, ox-96, yb-318, ox+36, yb-316, 9, SOMB); [corde(im, ox-30, yb-330, ox+x, yb-266) for x in (-148, 94)]
    loques(im, ox+330, oy+YM-262-166, 150, 92, 21, False); barre(im, ox+246, oy+YM-262-170, ox+414, oy+YM-262-166, 10, SOMB); corde(im, ox+330, oy+YM-262-206, ox+248, oy+YM-262-170); corde(im, ox+330, oy+YM-262-206, ox+412, oy+YM-262-166)
    barre(im, ox-250, yb-110, ox-496, yb-214, 11, SOMB); corde(im, ox-250, yb-228, ox-494, yb-212, 5); corde(im, ox-250, yb-228, ox-170, oy-H-70-60, 0)
    for x, y0, n in ((-492, yb-210, 250), (-140, yb-262, 60), (88, yb-260, 84)):
        chaine(im, ox+x, y0, ox+x, y0+n) if n > 90 else corde(im, ox+x, y0, ox+x, y0+n); colle(im, C_, ox+x, y0+n+52)
    hu = rend(F.vigie(0, 0, 0), 60, 60, 20); pose3(im, hu, ox-30, yb-300); colle(im, _G[2], ox-30, yb-300-4); hh = hu[0].crop((0, hu[2]-12, hu[0].width, hu[0].height)); pose3(im, (hh, hu[1], 12), ox-30, yb-300)
    colle(im, G.fanal(60), ox+418, oy-300); gens(im, [(ox+270, oy-246)]); planche_(im, ox-16, oy-31, oy-4, 58); return fin(im, ox, oy)
TOUT['cachot'] = cachot4
if __name__ == '__main__': montre('cachot', sys.argv[1])
