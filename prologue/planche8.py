"""Le prologue, planche 8 : la poule. Dans la grande salle, le petit forgeron tend les mains et présente son œuvre aux trois familles.
La poule d'or est la seule lumière ; les nobles, sur les marches, ne disent rien. python3 prologue/planche8.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import emblemes, planche4 as P, planche7 as P7
from planche4 import W, HI, N, TAU, c, XX, YY, bruit, plages, peint
from planche7 import METAL, NOIR, s_
SALLE = [c(x) for x in ('090a15', '10111f', '19192b', '252339', '392c40', '583a40', '835038', 'b5762f')]
VERRE = [c(x) for x in ('16203c', '22345a', '35507c', '5476a0', '86a6c0')]
LX, LY = 220, 90                         # la poule : d'elle vient la lumière

def salle(im, t, ecl):
    e = np.hypot((XX - LX) / 1.35, YY - LY); lueur = np.clip(6.1 - e / 27, 0, 7) * ecl + .22 * s_(t, 2)
    R = (YY // 14).astype(int); X = (XX + (R % 2) * 15).astype(int); G = np.random.default_rng(8).normal(0, .3, (20, 40)); v = 1.3 + lueur * .72 + G[R, (X // 30) % 40] + (bruit(81, 40, 30, 4) - .5) * 1.5 - (YY < 50) * (50 - YY) / 40
    v = np.where((YY % 14 < 1) | (X % 30 < 1), v - .9, v); peint(im, plages(np.clip(np.round(v), 0, 7).astype(int), 1), SALLE)
    # la haute fenêtre, à gauche : la nuit bleue
    m = Image.new('1', (W, HI)); g = ImageDraw.Draw(m); g.polygon([(34, 158), (34, 62), (39, 42), (49, 25), (62, 12), (75, 25), (85, 42), (90, 62), (90, 158)], fill=1); M = np.array(m)
    d = ImageDraw.Draw(im); d.line([(30, 162), (30, 62), (35, 40), (46, 22), (62, 6), (78, 22), (89, 40), (94, 62), (94, 162)], fill=SALLE[0], width=5); d.line([(33, 160), (33, 62), (38, 41), (48, 24), (62, 10), (76, 24), (86, 41), (91, 62), (91, 160), (33, 160)], fill=SALLE[4])
    n = bruit(82, 50, 16, 4); peint(im, plages(np.clip(np.round(1.2 + (n - .5) * 6 + (1 - np.hypot(XX - 70, YY - 62) / 60)), 0, 3).astype(int)), VERRE, M); d = ImageDraw.Draw(im)
    d.ellipse((50, 42, 74, 66), fill=c('cfd9d6')); d.ellipse((52, 43, 74, 64), fill=c('e9ede2')); d.ellipse((57, 48, 62, 52), fill=c('cfd9d6')); d.ellipse((65, 55, 69, 59), fill=c('cfd9d6'))
    for x in (48, 62, 76): d.line((x, 26 if x != 62 else 12, x, 158), fill=SALLE[0], width=2)
    for y in range(64, 158, 24): d.line((34, y, 90, y), fill=SALLE[0])
    d.rectangle((28, 158, 96, 163), fill=SALLE[3]); d.line((28, 158, 96, 158), fill=SALLE[5])
    # les piliers, si hauts qu'on n'en voit pas la fin
    for x, w in ((8, 15), (134, 13), (270, 13), (352, 11), (444, 13)):
        q = (XX - x) / w; vers = np.sign(LX - x); f = np.clip(e / 60, 0, 3); v = 2.2 + lueur * .8 + q * vers * 1.7 - (YY < 40) * (40 - YY) / 25; v = np.where(np.abs(((XX - x) % 6) - 0) < 1, v - .8, v); peint(im, np.clip(np.round(v), 0, 7).astype(int), SALLE, (np.abs(q) <= 1) & (YY < 190)); d = ImageDraw.Draw(im)
        d.line((x - w - 1, 0, x - w - 1, 190), fill=SALLE[0]); d.line((x + w + 1, 0, x + w + 1, 190), fill=SALLE[0]); d.rectangle((x - w - 4, 178, x + w + 4, 192), fill=SALLE[2], outline=SALLE[0]); d.line((x - w - 3, 179, x + w + 3, 179), fill=SALLE[5 if abs(x - LX) < 100 else 4])

FAM = dict(ours=[c(x) for x in ('200f1c', '43182a', '6f2632', '9f3f3a', 'd98a4a')], renard=[c(x) for x in ('0f1a1e', '1a332f', '2b5140', '4c7848', 'c9a850')], belette=[c(x) for x in ('17122a', '2b2048', '463268', '6a4e8c', 'c79a8a')])
def bannieres(im, t):                    # une couleur par famille, au-dessus d'elle
    d = ImageDraw.Draw(im)
    for (nom, x), ph in zip((('ours', 307), ('renard', 398), ('belette', 466)), (0, 1.9, 3.6)):
        T = FAM[nom]; w = 17; bas = 62; o = lambda y, p=0: 1.6 * (y / bas) * s_(t, 1, ph + p)
        d.polygon([(x - w, 0), (x + w, 0), (x + w + o(bas), bas), (x + o(bas, .4), bas + 13), (x - w + o(bas), bas)], fill=T[1], outline=SALLE[0]); d.polygon([(x - w + 1, 0), (x - 5, 0), (x - 5 + o(bas), bas + 7), (x - w + 1 + o(bas), bas)], fill=T[2])
        d.line([(x - w + 3, 0), (x - w + 3 + o(bas), bas - 2), (x + o(bas, .4), bas + 9), (x + w - 3 + o(bas), bas - 2), (x + w - 3, 0)], fill=T[4]); d.line([(x - w + 1, 0), (x - w + 1 + o(bas), bas)], fill=T[3]); emblemes.tisse(im, nom, x, 22, (T[3], T[4], tuple(min(255, int(v * 1.22)) for v in T[4]), T[0]), o)

def sol(im, t, ecl):
    e = np.hypot((XX - LX) / 1.7, (YY - 200) * 1.8); pers = (XX - LX) / np.maximum(YY - 150., 1); v = 4.9 * ecl - e / 34 + (bruit(83, 60, 5, 3) - .5) * 2 + .2 * s_(t, 2) + .6; v = np.where((np.abs((pers * 1.1) % 1) < .03) | np.isin(YY.astype(int), (196, 206, 218)), v - 1, v)
    peint(im, plages(np.clip(np.round(v), 0, 6).astype(int), 1), SALLE, YY >= 190); d = ImageDraw.Draw(im); d.line((0, 190, W, 190), fill=SALLE[0])
    for k, (x, y) in enumerate(((246, 204), (258, 194), (270, 184))):              # trois marches : les nobles sont au-dessus
        v = np.clip(np.round(4.4 * ecl - (XX - x) / 52 - k * .2), 1, 5).astype(int); peint(im, v, SALLE, (XX >= x) & (YY >= y) & (YY < y + 10)); d = ImageDraw.Draw(im); d.line((x, y, W, y), fill=SALLE[5]); d.line((x, y, x + 90, y), fill=SALLE[7]); d.line((x, y + 1, x + 150, y + 1), fill=SALLE[5]); d.line((x, y, x, y + 10), fill=SALLE[7]); d.line((x, y + 9, W, y + 9), fill=SALLE[1])
    peint(im, np.clip(np.round(3.6 * ecl - (XX - 246) / 60), 1, 4).astype(int), SALLE, (XX >= 246) & (YY >= 213))

def piece(im, x, y, f):                  # un corps dessiné à part, puis cerné de noir
    a = Image.new('RGBA', (W, HI)); d = ImageDraw.Draw(a); p = lambda pts, t: d.polygon([(x + u, y + v) for u, v in pts], fill=t); l = lambda pts, t, w=1: d.line([(x + u, y + v) for u, v in pts], fill=t, width=w); f(p, l)
    A = np.array(a)[..., 3] > 0; B = A.copy(); B[1:] |= A[:-1]; B[:-1] |= A[1:]; B[:, 1:] |= A[:, :-1]; B[:, :-1] |= A[:, 1:]; n = np.zeros((HI, W, 4), np.uint8); n[B] = NOIR + (255,); n = Image.fromarray(n); im.paste(n, (0, 0), n); im.paste(a, (0, 0), a)
PEAU = [c(x) for x in ('4d2a30', '8a4f3c', 'c88452', 'f0b878')]
cligne = lambda t, k: (t - k) % N < 3

def ours(im, t):                         # large, la peau de l'ours sur les épaules, bras croisés
    T = FAM['ours']; F = [c(x) for x in ('1c1218', '35211f', '583527', '8d5a34')]; b = round(.6 * s_(t, 1)); x, y = 312, 184
    def f(p, l):
        p([(-20, 0), (-25, -40), (-24, -78 + b), (24, -78 + b), (28, -40), (27, 0)], T[1]); p([(-20, 0), (-25, -40), (-24, -72 + b), (-8, -72 + b), (-9, -30), (-7, 0)], T[2]); p([(12, 0), (13, -40), (10, -74), (24, -74), (28, -40), (27, 0)], T[0]); l([(-20, 0), (-25, -40), (-24, -64)], T[4]); l([(-3, -34), (-1, 0)], T[0]); l([(6, -34), (8, 0)], T[0])
        p([(-24, -40), (22, -40), (23, -34), (-24, -34)], F[1]); p([(-14, -42), (-5, -42), (-5, -32), (-14, -32)], METAL[1]); l([(-14, -42), (-5, -42)], METAL[4])
        # la peau : des mèches
        p([(-30, -58 + b), (-33, -70 + b), (-26, -84 + b), (-12, -91 + b), (12, -91 + b), (27, -84 + b), (34, -70 + b), (33, -54 + b), (27, -60 + b), (24, -50 + b), (18, -61 + b), (12, -53 + b), (6, -62 + b), (-1, -54 + b), (-7, -62 + b), (-14, -53 + b), (-19, -62 + b), (-25, -52 + b)], F[1])
        p([(-30, -58 + b), (-33, -70 + b), (-26, -84 + b), (-12, -91 + b), (-8, -78 + b), (-14, -70 + b), (-19, -62 + b), (-25, -52 + b)], F[2]); l([(-30, -58 + b), (-33, -70 + b), (-26, -84 + b), (-14, -90 + b)], F[3]); [l([(u, v + b), (u + 2, v + 6 + b)], F[3 if u < -8 else 2]) for u, v in ((-26, -74), (-20, -79), (-22, -67), (-13, -82), (-4, -72), (4, -80), (13, -71), (20, -79), (24, -67))]
        p([(-26, -58 + b), (-20, -64 + b), (14, -54 + b), (13, -46 + b), (-22, -50 + b)], T[2]); p([(20, -62 + b), (25, -56 + b), (-8, -45 + b), (-14, -49 + b)], T[3]); l([(-26, -58 + b), (-20, -63 + b), (4, -57 + b)], T[4]); p([(-19, -52 + b), (-12, -54 + b), (-8, -47 + b), (-14, -44 + b)], PEAU[2])
        p([(-11, -88 + b), (-13, -103 + b), (-8, -112 + b), (6, -113 + b), (13, -105 + b), (12, -88 + b)], F[1]); p([(-13, -104 + b), (-9, -109 + b), (1, -109 + b), (1, -94 + b), (-10, -94 + b)], PEAU[2]); p([(-13, -102 + b), (-18, -97 + b), (-12, -96 + b)], PEAU[3]); p([(-13, -97 + b), (-2, -98 + b), (3, -104 + b), (9, -98 + b), (8, -84 + b), (-2, -76 + b), (-11, -80 + b), (-15, -90 + b)], F[2]); l([(-14, -96 + b), (-15, -90 + b), (-11, -81 + b)], F[3]); l([(-13, -92 + b), (-8, -92 + b)], F[0])
        l([(-12, -106 + b), (-5, -104 + b)], F[0], 2); l([(-10, -102 + b), (-8, -102 + b)], PEAU[1] if cligne(t, 30) else NOIR, 1 if cligne(t, 30) else 2)
        p([(-14, -106 + b), (-11, -114 + b), (-3, -118 + b), (8, -117 + b), (15, -108 + b), (15, -90 + b), (10, -96 + b), (6, -107 + b)], F[1]); p([(-14, -106 + b), (-11, -114 + b), (-3, -118 + b), (1, -117 + b), (-2, -108 + b)], F[2]); l([(-14, -107 + b), (-11, -114 + b), (-3, -118 + b)], F[3]); l([(-14, -107 + b), (0, -109 + b), (15, -106 + b)], METAL[1], 2); l([(-14, -107 + b), (0, -109 + b)], METAL[4]); p([(-10, -110 + b), (-7, -110 + b), (-7, -106 + b), (-10, -106 + b)], c('c4303a'))
    piece(im, x, y, f)

def renard(im, t):                       # haute et droite, le col de renard, la main devant la bouche
    T = FAM['renard']; F = [c(x) for x in ('3a1c1c', '743420', 'b55c2a', 'e99b4a')]; b = round(.6 * s_(t, 1, 1.5)); x, y = 377, 184
    def f(p, l):
        p([(-23, 0), (-17, -34), (-11, -58), (-12, -78 + b), (10, -78 + b), (13, -56), (20, -30), (27, 0)], T[1]); p([(-23, 0), (-17, -34), (-11, -58), (-12, -76 + b), (-5, -76 + b), (-4, -56), (-7, -30), (-9, 0)], T[2]); p([(10, 0), (8, -34), (6, -56), (7, -76), (10, -78), (13, -56), (20, -30), (27, 0)], T[0]); l([(-23, 0), (-17, -34), (-11, -58), (-12, -70 + b)], T[4]); l([(-2, -50), (0, 0)], T[0]); l([(-22, -3), (24, -3)], METAL[1]); l([(-22, -3), (-8, -3)], METAL[3])
        l([(-11, -57), (12, -57)], METAL[1], 2); p([(-15, -74 + b), (-9, -83 + b), (6, -84 + b), (14, -76 + b), (15, -68 + b), (8, -71 + b), (4, -65 + b), (-2, -71 + b), (-8, -65 + b), (-11, -71 + b)], F[1]); p([(-15, -74 + b), (-9, -83 + b), (-2, -83 + b), (-5, -72 + b), (-8, -65 + b), (-11, -71 + b)], F[2]); l([(-15, -74 + b), (-9, -83 + b)], F[3]); p([(10, -72 + b), (15, -70 + b), (21, -52 + b), (18, -42 + b), (13, -50 + b)], F[1]); p([(16, -48 + b), (20, -50 + b), (18, -42 + b)], c('d8c4b0'))
        p([(-4, -82 + b), (-3, -90 + b), (4, -90 + b), (5, -82 + b)], PEAU[1]); p([(-9, -100 + b), (-7, -107 + b), (4, -107 + b), (5, -92 + b), (-3, -87 + b), (-8, -90 + b)], PEAU[2]); p([(-9, -99 + b), (-12, -96 + b), (-8, -95 + b)], PEAU[3]); l([(-8, -105 + b), (-9, -100 + b)], PEAU[3]); p([(0, -107 + b), (7, -107 + b), (9, -92 + b), (3, -88 + b), (2, -98 + b)], F[1])
        l([(-9, -104 + b), (-4, -105 + b)], F[0]); l([(-7, -101 + b), (-5, -101 + b)], PEAU[1] if cligne(t, 12) else NOIR, 1 if cligne(t, 12) else 2)
        p([(-9, -105 + b), (-3, -112 + b), (9, -138 + b), (12, -137 + b), (12, -104 + b), (5, -106 + b)], T[2]); p([(4, -108 + b), (10, -136 + b), (12, -137 + b), (12, -104 + b)], T[1]); l([(-9, -105 + b), (-3, -112 + b), (9, -138 + b)], T[4]); l([(-9, -105 + b), (5, -107 + b), (12, -104 + b)], METAL[2]); u = 1.5 * s_(t, 1, 2); p([(10, -138 + b), (15, -126 + b), (24, -106 + b), (31 + u, -80 + b), (37 + u, -46 + b), (29 + u, -52 + b), (22 + u, -44 + b), (15, -62 + b), (11, -90 + b), (11, -110 + b)], c('2c3a3c')); p([(11, -134 + b), (13, -112 + b), (16, -86 + b), (22 + u, -48 + b), (15, -62 + b), (11, -90 + b)], c('43544f')); l([(20, -108 + b), (27 + u, -80 + b), (30 + u, -54 + b)], c('1f2b2e'))
        p([(3, -76 + b), (9, -70 + b), (-3, -58 + b), (-10, -64 + b)], T[2]); p([(-11, -66 + b), (-4, -62 + b), (-6, -80 + b), (-11, -80 + b)], T[3]); l([(-11, -66 + b), (-11, -80 + b)], T[4]); p([(-12, -80 + b), (-6, -80 + b), (-5, -88 + b), (-7, -92 + b), (-12, -93 + b), (-13, -86 + b)], PEAU[3]); l([(-10, -91 + b), (-10, -86 + b)], PEAU[1])
    piece(im, x, y, f)

def belette(im, t):                      # maigre, penché en avant pour mieux voir, le chapeau à plume
    T = FAM['belette']; b = round(.6 * s_(t, 1, 3)); x, y = 440, 184
    def f(p, l):
        p([(-11, 0), (-12, -34), (-17, -66 + b), (-10, -78 + b), (4, -80 + b), (13, -70 + b), (17, -44), (22, 0)], T[1]); p([(-11, 0), (-12, -34), (-17, -66 + b), (-10, -77 + b), (-4, -74 + b), (-6, -40), (-3, 0)], T[2]); p([(8, 0), (8, -40), (5, -78), (13, -70), (17, -44), (22, 0)], T[0]); l([(-11, 0), (-12, -34), (-17, -66 + b)], T[4]); p([(-11, -9), (22, -9), (22, 0), (-11, 0)], c('5e5262')); p([(-11, -9), (-1, -9), (-1, 0), (-11, 0)], c('b7a48e')); [l([(u, -6), (u, -4)], NOIR) for u in (-6, 1, 9, 17)]
        p([(-19, -72 + b), (-10, -80 + b), (5, -82 + b), (13, -73 + b), (3, -70 + b), (-10, -66 + b)], c('5e5262')); p([(-19, -72 + b), (-10, -80 + b), (-3, -80 + b), (-10, -67 + b)], c('b7a48e')); l([(-9, -74 + b), (-8, -72 + b)], NOIR); l([(2, -77 + b), (3, -75 + b)], NOIR)
        p([(-21, -91 + b), (-20, -99 + b), (-8, -101 + b), (-3, -92 + b), (-5, -80 + b), (-14, -78 + b), (-18, -82 + b)], PEAU[2]); p([(-21, -93 + b), (-28, -88 + b), (-20, -87 + b)], PEAU[3]); p([(-9, -100 + b), (-1, -99 + b), (2, -84 + b), (-4, -78 + b), (-8, -88 + b)], c('4a2c26')); l([(-20, -96 + b), (-20, -90 + b)], PEAU[3]); p([(-19, -83 + b), (-13, -81 + b), (-17, -76 + b)], c('4a2c26')); l([(-23, -86 + b), (-15, -85 + b)], c('4a2c26'))
        l([(-21, -96 + b), (-15, -97 + b)], c('4a2c26')); l([(-19, -93 + b), (-17, -93 + b)], PEAU[1] if cligne(t, 38) else NOIR, 1 if cligne(t, 38) else 2)
        p([(-29, -98 + b), (-21, -103 + b), (-22, -108 + b), (3, -109 + b), (3, -102 + b), (12, -96 + b), (0, -97 + b), (-14, -99 + b)], T[2]); p([(-6, -109 + b), (3, -109 + b), (3, -102 + b), (12, -96 + b), (0, -97 + b), (-6, -99 + b)], T[1]); l([(-29, -98 + b), (-21, -103 + b), (-22, -108 + b), (-4, -109 + b)], T[4]); l([(-19, -103 + b), (0, -102 + b)], METAL[2]); u = 1.5 * s_(t, 1, 1); p([(-4, -104 + b), (6, -118 + b), (18 + u, -121 + b), (26 + u, -114 + b), (16, -112 + b), (4, -103 + b)], c('8f9cb0')); l([(-3, -104 + b), (8, -115 + b), (20 + u, -117 + b)], c('d6dcd8'))
        p([(4, -68 + b), (11, -64 + b), (4, -46 + b), (-14, -44), (-14, -50), (-2, -54)], T[2]); l([(-14, -50), (-2, -54)], T[3]); l([(-14, -47), (-16, 0)], c('6b4228'), 2); l([(-15, -47), (-17, 0)], c('c88452')); p([(-18, -50), (-12, -50), (-11, -43), (-18, -43)], PEAU[3]); p([(-18, -55), (-13, -55), (-13, -50), (-18, -50)], METAL[2]); l([(-18, -55), (-15, -55)], METAL[5])
    piece(im, x, y, f)

def forgeron(im, t):                     # le même qu'à la forge, un genou au sol, il lève son œuvre vers eux
    F = P7.formes(t); b = .8 * s_(t, 1); k = 1.2; X, Y = 147, 211; h = lambda pts: [(u, v + b + 12) for u, v in pts]; F = {n: [(u, v + 12) for u, v in q] for n, q in F.items()}
    ImageDraw.Draw(im).ellipse((X - 42, Y - 3, X + 40, Y + 4), fill=SALLE[0])
    def f(p0, l0):
        q = lambda pts: [(-u * k - (v * k + 30) * .1 * (v < -25), v * k) for u, v in pts]; p = lambda pts, t_: p0(q(pts), t_); l = lambda pts, t_, w=1: l0(q(pts), t_, w); r = lambda pts, t_: p0([(u - X, v - Y) for u, v in pts], t_); rl = lambda pts, t_, w=1: l0([(u - X, v - Y) for u, v in pts], t_, w); hx, hy = main(t)
        r([(158, 146), (164, 139), (182, 137), (hx - 12, hy - 4), (hx - 10, hy + 3), (181, 146)], c('6b3a2a'))         # le bras du fond
        p([(-6, -17), (14, -17), (13, -7), (25, -6), (31, -9), (33, -3), (31, 0), (-2, 0), (-5, -5)], c('22151f')); p([(-4, -4), (24, -5), (24, -1), (-2, -1)], c('33202c')); p(F['buste'], c('38212c')); p(h([(4, -69), (7, -69), (16, -61), (18, -44), (15, -22), (8, -22), (10, -46)]), c('1f1420'))
        p([(-4, -18), (-19, -21), (-25, -17), (-24, -4), (-26, -4), (-33, -3), (-34, 0), (-17, 0), (-16, -9), (-2, -6)], c('4a2a34')); p([(-25, -17), (-21, -19), (-22, -3), (-33, -2), (-34, 0), (-33, -3), (-26, -4)], c('b0673a')); l([(-25, -17), (-26, -4), (-33, -3)], c('eba643'))      # le pied devant
        p(h([(-15, -56), (-8, -61), (-4, -46), (-2, -26), (-15, -30), (-17, -42)]), c('6b3a2a')); p([(-3, -15), (-15, -19), (-22, -20), (-24, -13), (-17, -11), (-13, -5), (-4, -8)], c('6b3a2a')); p(h([(-15, -56), (-11, -58), (-10, -40), (-10, -28), (-15, -30), (-17, -42)]), c('b0673a')); p([(-11, -18), (-15, -19), (-22, -20), (-24, -13), (-17, -11), (-14, -13)], c('b0673a')); l(h([(-15, -56), (-17, -42), (-15, -31)]) + [(-22, -20), (-24, -13)], c('eba643')); l(h([(-16, -33), (16, -34)]), NOIR)
        p(F['tete'], c('7a4334')); p(h([(-12, -72), (-13, -81), (-10, -88), (-5, -89), (-4, -72)]), c('d08a58')); p(F['nez'], c('f0b878')); l(h([(-11, -81), (-9, -81)]), c('8a4f3c') if cligne(t, 21) else NOIR, 1 if cligne(t, 21) else 2); l(h([(-13, -85), (-7, -84)]), c('e6dccb')); p(h([(1, -80), (4, -80), (4, -75), (1, -75)]), c('a05a42'))
        p(F['bonnet'], c('3a2226')); p(h([(-13, -82), (-11, -89), (-3, -93), (-4, -87), (-5, -83)]), c('7a4a32')); l(h([(-13, -82), (-11, -89), (-3, -93)]), c('d9945a')); p(F['barbe'], c('8d8088')); p(h([(-13, -74), (-18, -67), (-16, -59), (-9, -54), (-8, -64), (-7, -73)]), c('dcc4a0')); l(h([(-13, -72), (-13, -60)]), c('b39c86')); l(h([(-3, -72), (-4, -60)]), c('6d6270'))
        # le bras de devant : la manche retroussée, l'avant-bras, la paume
        r([(143, 150), (150, 142), (161, 143), (177, 146), (178, 157), (157, 163)], c('4a2a34')); rl([(151, 142), (161, 143), (177, 146)], c('9a5a44')); r([(174, 144), (180, 143), (183, 154), (176, 158)], c('8d8088')); r([(180, 143), (hx - 13, hy + 1), (hx - 10, hy + 8), (183, 153)], c('a8623e')); rl([(181, 143), (hx - 12, hy + 1)], c('f0b878'))
    piece(im, X, Y, f); E = emblemes.MINI['abeille'].split('|'); [im.putpixel((138 - 5 + i, 176 + round(b) - 4 + j), c({'D': 'b8803c', 'W': '8a5c3c', 'N': '1f1420'}[z])) for j, g in enumerate(E) for i, z in enumerate(g) if z != '.']      # brodée dans le dos, au fil sombre : il est de ceux qui fonderont la guilde
HX, HY = 221, 122
def main(t): return HX, HY + round(.7 * s_(t, 1) + .35 * s_(t, 6))      # il tremble un peu

ORP = [c(x) for x in ('5e2c14', '9c5418', 'd48a24', 'f3b838', 'ffe07a', 'fffbe2')]        # l'or de la poule
def roue(p, l, t):
    o = ORP
    n = 7
    for q in list(range(n))[::-1]:
        a = math.radians(80 + q * 14.2); r = 41 - (3 if q in (0, 6) else 0); r = 33 if q == 2 else r; ca, sa = math.cos(a), math.sin(a); bx, by = -9, -20
        tx, ty = bx + r * ca, by - r * sa; nx, ny = -sa, -ca; e = 7.4 if q != 2 else 6.4; pt = lambda m, w: (bx + m * ca + w * nx, by - m * sa + w * ny); B = lambda s: [pt(4, -1.5 * s), pt(r * .72, -4.6 * s), pt(r * .92, -e * s), pt(r + 4 * s, -e * .72 * s), pt(r + 7 * s, 0), pt(r + 4 * s, e * .72 * s), pt(r * .92, e * s), pt(r * .72, 4.6 * s), pt(4, 1.5 * s)]
        p([(bx + (u - bx) * 1.0, v) for u, v in B(1.12)], o[0]); p(B(.98), o[3 if q % 2 == 0 else 2]); p([pt(4, 0), pt(r * .72, 4), pt(r * .92, e * .85), pt(r + 3, e * .6), pt(r + 6, 0)], o[2 if q % 2 == 0 else 1]); l([pt(6, 0), pt(r * .8, 0)], o[4])
        g = .5 + .5 * s_(t, 1, -q * .6); C = lambda m, w: [(tx + ca * -1 + w * math.cos(z * TAU / 10), ty - sa * -1 + w * math.sin(z * TAU / 10)) for z in range(10)]; p(C(0, 4.6), o[4 if g > .6 else 3]); p(C(0, 3.4), c('2f8f8a') if g < .6 else c('5fc4b0')); p([(tx - ca * 2 + 1.7 * math.cos(z * TAU / 8), ty + sa * 2 + 1.7 * math.sin(z * TAU / 8)) for z in range(8)], c('15324a'))
def corps(p, l, yeux=True):
    o = ORP
    for u in (-3, 5): l([(u, -8), (u, -2)], o[1], 2); l([(u - 1, -2), (u + 4, -2)], o[2])
    p([(-17, -24), (-12, -31), (-2, -34), (6, -40), (8, -49), (13, -54), (20, -53), (23, -47), (22, -38), (23, -28), (19, -15), (9, -7), (-5, -7), (-14, -14)], o[2]); p([(-1, -33), (6, -40), (8, -49), (13, -54), (20, -53), (23, -47), (22, -38), (23, -28), (19, -16), (13, -11), (14, -26), (8, -32)], o[3]); p([(15, -52), (20, -53), (23, -47), (22, -38), (23, -28), (19, -17), (18, -30), (17, -42)], o[4]); p([(-14, -14), (-5, -7), (9, -7), (16, -12), (4, -11), (-8, -15), (-17, -24)], o[1]); l([(20, -52), (23, -47), (22, -38), (23, -28), (20, -18)], o[5])
    p([(-14, -24), (-6, -29), (5, -27), (9, -20), (3, -13), (-6, -13)], o[1]); p([(-13, -24), (-6, -28), (4, -26), (8, -20), (2, -16), (-5, -16)], o[3]); [l([(u, v), (u + 5, v + 3), (u + 9, v + 1)], o[1]) for u, v in ((-9, -23), (-5, -19))]; l([(-12, -24), (-6, -28), (4, -26)], o[4])
    [l([(u, v), (u + 1, v + 1), (u + 3, v)], o[2]) for u, v in ((12, -35), (16, -31), (12, -27), (17, -23), (14, -19))]
    p([(9, -53), (8, -59), (11, -57), (13, -62), (16, -57), (20, -60), (20, -53), (14, -55)], c('c4303a')); l([(8, -59), (11, -56)], c('f0705a')); l([(13, -61), (15, -57)], c('f0705a')); p([(19, -45), (23, -45), (23, -38), (20, -37)], c('c4303a')); l([(23, -44), (23, -39)], c('f0705a'))
    p([(22, -50), (29, -47), (22, -45)], o[4]); l([(22, -46), (27, -47)], o[1])
    if yeux: p([(16, -50), (18, -50), (18, -48), (16, -48)], NOIR); l([(16, -50), (16, -50)], o[5]); l([(15, -52), (19, -51)], o[1])
def poule(im, t, ecl):
    """La paonne du jeu, en grand : le corps rond, la crête, la roue aux yeux turquoise. Belle… mais une poule."""
    hx, hy = main(t); o = ORP; x, y = hx, hy
    # le velours rouge, tombé sur les mains
    def drap(p, l):
        w = 1.2 * s_(t, 1, 1); p([(-20, -2), (20, -2), (25, 3), (23 + w, 22), (17 + w, 15), (12 + w, 30), (5 + w, 20), (-2 + w, 33), (-9 + w, 21), (-15 + w, 27), (-22, 3)], c('6f1f30')); p([(-6, 0), (20, -2), (25, 3), (23 + w, 22), (17 + w, 15), (12 + w, 30), (6 + w, 20)], c('9c2f38')); l([(-20, -2), (20, -2), (25, 3), (23 + w, 21)], c('e0704a')); [l([(u, 3), (u + 1 + w, v)], c('45152a')) for u, v in ((-13, 18), (-3, 22), (6, 17), (15, 13))]
    piece(im, x, y, drap)
    piece(im, x, y, lambda p, l: roue(p, l, t)); piece(im, x, y, corps); d = ImageDraw.Draw(im)
    d.rectangle((x - 22, y - 1, x - 11, y + 4), fill=NOIR); d.polygon([(x - 23, y + 1), (x - 12, y - 1), (x - 5, y + 2), (x - 6, y + 5), (x - 14, y + 7), (x - 22, y + 7)], fill=c('dc9459')); d.line((x - 22, y + 1, x - 12, y - 1), fill=c('ffdca0')); d.line((x - 13, y + 3, x - 6, y + 3), fill=c('8a4f3c'))
    f = (t / N * 2) % 1                  # un éclat, qui court sur l'or
    if f < .3 and ecl > .6:
        r = round(8 * math.sin(math.pi * f / .3)); u, v = (x + 20, y - 52) if t < N / 2 else (x - 37, y - 47); d.line((u - r, v, u + r, v), fill=o[4]); d.line((u, v - r, u, v + r), fill=o[4]); d.rectangle((u - 1, v - 1, u + 1, v + 1), fill=o[5])

def poussiere(im, t):
    d = ImageDraw.Draw(im); r = random.Random(5)
    for _ in range(46):
        a, m, p = r.uniform(0, TAU), r.uniform(46, 120), r.random(); f = (t / N + p) % 1; x, y = LX + m * math.cos(a) + 5 * math.sin(TAU * f), LY + m * .7 * math.sin(a) - 12 * f
        if .1 < f < .85: d.point((x, y), fill=SALLE[7] if m < 85 else SALLE[6])

def image(t, ecl=1.):
    im = Image.new('RGB', (W, HI), SALLE[0]); salle(im, t, ecl); bannieres(im, t); sol(im, t, ecl); belette(im, t); renard(im, t); ours(im, t); poussiere(im, t); forgeron(im, t); poule(im, t, ecl); out = Image.new('RGB', (W, P.H), c('05060e')); out.paste(im, (0, 0)); return out
TEXTE = ("Il travailla jour et nuit. Mais le temps lui manqua,", "et son paon, il faut bien le dire, ressemblait à une poule.")
def film():
    for f in range(130): yield P.fondu(P.ecrire(image(f % N), int((f - 30) * 2.8), TEXTE), min(1, f / 14, (129 - f) / 14))
if __name__ == '__main__':
    if sys.argv[1:2] == ['film']: P.encode(os.path.join(P.ICI, 'planche8'), film())
    else: P.sortir('planche8', image, TEXTE)
