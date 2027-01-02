"""Le prologue, planche 2 : le tribut. Vu depuis les rangs de l'Empire : les casques, les hallebardes, le messager de dos, le rouleau levé ; en face, tout petits devant leur village, les trois familles. Le soleil est derrière l'arbre géant. python3 prologue/planche2.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import batiments as B, lumiere as LU, planche4 as P, planche9 as P9
from planche4 import W, HI, N, TAU, c, XX, YY, bruit, plages, peint
from planche7 import s_
from planche8 import piece
cadre = lambda im: (lambda o: (o.paste(im, (0, 0)), o)[1])(Image.new("RGB", (W, P.H), c("05060e")))
crans = LU.crans; NOIR = c('0a1218'); LX, LY = 286, 84                # le soleil, derrière le tronc
PO = [c(x) for x in ('9a5a1e', 'e0a030', 'f7cf58', '1f6a70', 'fff0b0')]
G = [c(x) for x in ('0a1820', '12262c', '1d3a3c', '2f554c', '4e7658', '7d9a66', 'b4bc78', 'e0d890', 'faf0bc', 'fffbe2')]      # toute l'image tient dans cette gamme ; le rouge de l'Empire est le seul accent
@functools.lru_cache(None)
def decor():
    im = Image.new('RGB', (W, HI)); n = bruit(21, 90, 24, 5); r = np.hypot((XX - LX) / 1.35, YY - LY); b = np.clip((n - np.roll(n, 3, 0)) * 26, -1.1, 1.5); m = np.clip((n - .46) * 7, 0, 1); peint(im, crans(8.6 - 4.6 * np.clip((r - 22) / 190, 0, 1) ** .7 - m * 1.3 + m * b, 3, 9), G)
    # au loin : la montagne, puis trois rangs de toits qui sortent de la brume
    n1 = bruit(132, 26, 30, 4); H = 118 - np.max([h - np.abs(XX - x) * s for x, h, s in ((60, 74, .9), (120, 60, 1.), (430, 78, .9), (372, 54, 1.), (0, 60, .8), (480, 66, .8))], 0) - (n1 - .5) * 14; peint(im, crans(6.1 + (bruit(135, 8, 34, 4) - .5) * 3.2 + (YY > H + 30) * .6, 5, 7), G, (YY >= H) & (YY < 140))
    n, n2 = bruit(18, 20, 15, 4), bruit(19, 7, 5, 3)
    def rang(L, lo, hi, bord, bas):
        for x, a in L: LU.pose(im, LU.gamme(a[0], G, lo, hi, LX, bord, x, (G[8], G[9], G[9]), bas=bas), x, a[1])
    pt = lambda w, to, g, y: (B.petite(w, 'rouge', to, g, 'lampe'), y); gr = lambda w, to, e, g, y, vo='vert': (B.grande(w, to, 'bleu' if g % 2 else 'rouge', vo, e, g, 'lampe', enseigne='x' if g % 3 == 0 else ''), y)
    rang([(150, pt(30, 'long', 2, 128)), (182, pt(28, 'pignon', 3, 130)), (212, pt(32, 'long', 4, 128)), (352, pt(30, 'pignon', 5, 129)), (384, pt(34, 'long', 6, 127)), (416, pt(30, 'pignon', 7, 130)), (118, pt(32, 'pignon', 9, 130))], 4.6, 7.2, G[8], 20); LU.pose(im, LU.gamme(B.clocher(18, 62, 30, 'bleu', 'lampe'), G, 4.4, 7., LX, G[8], 398), 398, 132)
    # l'arbre géant : le tronc contre le soleil, les masses de feuilles
    m = Image.new('1', (W, HI)); ImageDraw.Draw(m).polygon([(226, 156), (250, 142), (262, 118), (262, 86), (250, 62), (226, 40), (246, 40), (266, 58), (272, 26), (290, 26), (294, 56), (316, 36), (334, 40), (308, 66), (304, 92), (308, 122), (322, 144), (350, 156), (312, 150), (286, 157), (258, 151)], fill=1); m = np.array(m); e = np.minimum(np.abs(XX - 258), np.abs(XX - 312)); peint(im, crans(1.9 + (bruit(17, 4, 30, 4) - .5) * 4 + np.clip(1.6 - e / 7, 0, 1.6) + (YY - 90) / 40, 1, 6), G, m)
    LU.feuillage(im, ((286, -2, 110, 40), (186, 20, 60, 30), (386, 20, 62, 30), (232, 26, 52, 26), (342, 26, 52, 26), (150, 42, 34, 17), (424, 42, 34, 17), (286, 30, 46, 18)), G[:8], LX, LY + 16, n, n2, 2.0, G[8], 3.)
    # le premier rang de maisons : deux masses qui encadrent la place
    rang([(150, gr(76, 'long', 1, 5, 160)), (428, gr(78, 'pignon', 1, 6, 160, 'rouge'))], 2.6, 6.4, G[8], 26); rang([(92, gr(80, 'pignon', 1, 8, 174, 'ocre')), (478, gr(88, 'long', 1, 9, 172))], 1.6, 5.4, G[7], 20); rang([(18, gr(90, 'long', 2, 11, 192, 'rouge'))], .6, 4.4, G[6], 0)
    # la place : la lumière coule vers nous sous l'arbre
    L = 152 + np.abs(XX - LX) * .03; Y_ = np.maximum(YY, 150); q = np.abs(XX - LX - 7 * np.sin((Y_ - 150) / 11)) / (30 + (Y_ - 150) * 1.5); v = 7.4 - q * 3. + (bruit(41, 30, 6, 3) - .5) * 3.2 - (Y_ - 150) / 30; k = (Y_ - 150) ** 1.0; rg = np.floor((Y_ - 150) / (3 + (Y_ - 150) / 16)); u = (XX - LX) / (5 + (Y_ - 150) * .16) + rg % 2 * .5; v = v - ((u - np.floor(u)) < .14) * 1. - (((Y_ - 150) / (3 + (Y_ - 150) / 16)) % 1 < .25) * .7; peint(im, crans(v, 1, 8), G, (YY >= L) & ~((XX < 64) & (YY < 192)) & ~((XX < 132) & (YY < 174)) & ~((XX > 434) & (YY < 172)) | (YY > 192)); return im
def noble(im, t, x, y, qui, g):          # les trois familles, à contre-jour : trois silhouettes qu'on reconnaît
    F = P9.FAM[qui]; w = 1.2 * s_(t, 1, x); D = G[1]; o = PO[2]; R = G[8]
    def f(p, l):
        if qui == 'ours': p([(-15, 0), (-17, -30), (-15, -44), (15, -44), (17, -30), (16, 0)], F[1]); p([(2, 0), (4, -40), (15, -40), (17, -30), (16, 0)], F[2]); p([(-19, -26), (-18, -42), (-10, -50), (10, -50), (18, -42), (19, -26), (12, -32), (6, -25), (0, -31), (-6, -25), (-12, -32)], c('2a1e26')); p([(6, -48), (10, -50), (18, -42), (19, -26), (12, -32)], c('6a4a3a')); p([(-7, -46), (-8, -56), (-4, -62), (5, -62), (9, -56), (8, -45), (4, -36), (-4, -38)], c('2a1e26')); p([(-8, -55), (-11, -52), (-7, -49)], c('a8745a')); l([(-8, -58), (8, -58)], o); l([(18, -42), (19, -27)], R); l([(-18, -41), (-10, -50), (-8, -57), (-4, -62), (5, -62)], R)
        if qui == 'renard': p([(-6, -40), (6, -40), (8, -24), (17 + w * .4, 0), (-13 + w * .4, 0), (-7, -24)], F[1]); p([(2, -40), (6, -40), (8, -24), (17 + w * .4, 0), (6, 0)], F[2]); p([(-5, -38), (-6, -48), (-2, -53), (5, -52), (7, -46), (5, -36)], c('7a3c24')); p([(-6, -48), (-9, -46), (-5, -42)], c('c08a68')); p([(-5, -51), (7, -50), (10, -74)], F[2]); p([(10, -74), (7, -50), (12, -30), (19 + w, -22), (16 + w * .5, -44)], F[1]); l([(10, -74), (16 + w * .5, -44), (19 + w, -22)], R); l([(-5, -51), (10, -74)], R); l([(-7, -24), (8, -24)], o); l([(8, -24), (17 + w * .4, 0)], R)
        if qui == 'belette': p([(-9, 0), (-9, -30), (-7, -42), (7, -42), (11, -30), (12, 0)], F[1]); p([(3, 0), (4, -40), (7, -42), (11, -30), (12, 0)], F[2]); p([(-10, -38), (-6, -46), (7, -46), (11, -37), (0, -33)], c('8c9488')); p([(-4, -44), (-6, -52), (-2, -56), (6, -54), (6, -44)], c('3a2822')); p([(-6, -52), (-12, -49), (-5, -46)], c('b88464')); p([(-14, -53), (-6, -56), (-5, -61), (6, -61), (8, -55), (14, -53), (0, -52)], F[2]); p([(4, -60), (14, -69), (24 + w, -66), (16, -59)], c('c8ccb0')); l([(4, -60), (14, -69), (24 + w, -66)], R); l([(7, -42), (11, -30), (12, 0)], R); l([(-13, 0), (-12, -32)], c('4a3430'), 2); l([(-14, -53), (-6, -56), (-5, -61), (6, -61)], R)
    piece(im, x, y, f)
def foule(im, t):                        # les villageois, serrés de part et d'autre, liserés de soleil
    d = ImageDraw.Draw(im); r = random.Random(8)
    for y0, k, lo, n in ((157, .78, 3, 30), (164, .95, 2, 26)):
        for i in range(n):
            x = r.uniform(118, 236) if i % 2 else r.uniform(352, 452); y = y0 + r.uniform(-2, 3) + (i % 2 and max(0, 140 - x) * .1); h = k * (r.uniform(.85, 1.05) if i % 7 else .62); w = .7 * s_(t, 1, i * 1.3); s = 1 if x < LX else -1; q = lambda *z: [(x + a * h + (w if b < -14 else 0), y + b * h) for a, b in z]; C = G[lo]; K = r.randrange(4)
            d.polygon(q((-6, 0), (-5, -16), (-3, -20), (3, -20), (5, -16), (6, 0)), fill=C); d.ellipse((*q((-3.4, -27))[0], *q((3.4, -19))[0]), fill=C); K == 0 and d.polygon(q((-7, -24), (-3, -26), (-2, -30), (2, -30), (3, -26), (7, -24)), fill=C); K == 1 and d.polygon(q((-4, -18), (-4, -26), (0, -29), (4, -26), (4, -18)), fill=G[lo + 1])
            i % 5 == 0 and (d.line(q((7, 2), (7, -36)), fill=C), d.line(q((4, -36), (4, -32), (10, -32), (10, -36)), fill=C)); d.line(q((s * 3, -25), (s * 3, -20), (s * 5, -16), (s * 6, -4)), fill=G[8 if abs(x - LX) < 130 else 7])
def rangs(im, t):                        # l'armée, de dos, au premier plan
    d = ImageDraw.Draw(im); r = random.Random(31)
    for n, (y0, k, pas, tons, haut) in enumerate(((203, 1.15, 21, (G[2], G[6], G[3]), 62), (214, 1.9, 38, (G[1], G[5], G[2]), 96))):
        x = -6 + n * 12
        while x < W + pas:
            X, Y = x + r.randint(-2, 2), y0 + r.randint(-1, 2); s = 1 if X < LX - 14 else -1 if X > LX + 14 else 0; h = haut * r.uniform(.85, 1.1) * (.3 if 236 < X < 390 else 1); lx = X + 8 * k; b = .7 * s_(t, 1, x); hx, hy = lx + b, Y - h; v = 1 if lx < LX else -1; d.line((lx, Y + 20, hx, hy), fill=tons[0], width=1 + n); n and d.line((lx + v, Y + 20, hx + v, hy), fill=tons[1]); q = lambda *z: [(hx + a * k * .8, hy + b_ * k * .8) for a, b_ in z]
            d.polygon(q((-1, 2), (-1.6, -4), (0, -12), (1.6, -4), (1, 2)), fill=tons[0]); d.polygon(q((1, 1), (7, -3), (8, 6), (4, 9), (1, 7)), fill=tons[0]); d.line(q((7, -3), (8, 6), (4, 9)), fill=tons[1]); d.line(q((v * 1.6, -4), (0, -12)), fill=tons[1])
            if r.random() < .3 and not 236 < X < 390: e = [1.2 * s_(t, 2, j * .8 + x) * (j + 1) / 4 for j in range(4)]; z = [(hx - 1 - j * 5 * k * .6, hy + 12 * k * .8 + e[j]) for j in range(4)]; d.polygon(z + [(a, b_ + 10 * k * .8) for a, b_ in z[::-1]], fill=c(('7a2a34', '5c1c2c')[n])); d.line(z, fill=c(('c0584c', '983a3c')[n]))
            P.casque(d, X, Y, k, r.randrange(3), tons[0], tons[1], tons[2], s); x += pas
def messager(im, t):                     # de dos, immense : la cape au paon d'or, le rouleau levé
    w = 2.6 * s_(t, 1); w2 = 1.6 * s_(t, 2, 1); C = [c(x) for x in ('2a0d1c', '4c1426', '741f30', '9c3138', 'c8503f')]; o = PO; PL = [c(x) for x in ('1a1222', '2c2036', '443250', '6a5070')]
    def f(p, l):
        # le bras, la manche à crevés, le gant, le rouleau déplié et ses sceaux
        p([(17, -119), (33, -124), (56, -152), (47, -161), (26, -136)], C[2]); p([(19, -128), (28, -137), (48, -161), (51, -157), (32, -131)], C[4]); [l([(30 + j * 7, -124 - j * 8), (25 + j * 7, -134 - j * 8)], o[1]) for j in range(3)]; p([(44, -163), (49, -168), (62, -155), (57, -148)], o[1]); l([(45, -163), (49, -167)], o[4]); p([(50, -166), (56, -172), (66, -167), (67, -159), (60, -154)], PL[2])
        p([(50, -204), (76, -207), (80, -160 + w2 * .5), (76, -138 + w2), (56, -136 + w2), (54, -166)], c('ecd6a4')); p([(68, -206), (76, -207), (80, -160 + w2 * .5), (76, -138 + w2), (69, -137 + w2), (71, -164)], c('c4a474')); [l([(56 + j * .4, -196 + j * 6), (70 + j * .4 - (j % 3) * 3, -197.5 + j * 6)], c('8a6a50')) for j in range(8)]
        p([(47, -208), (79, -212), (80, -206), (48, -202)], c('a86c34')); l([(48, -207), (79, -211)], c('f0c878')); p([(45, -209), (48, -210), (49, -201), (46, -200)], o[2]); p([(79, -213), (82, -213), (83, -205), (80, -204)], o[2]); p([(53, -138 + w2), (78, -140 + w2), (79, -134 + w2), (54, -132 + w2)], c('a86c34')); p([(61, -132 + w2), (68, -133 + w2), (69, -124 + w2), (65, -120 + w2), (61, -124 + w2)], c('c0303a'))
        # la cape, ses longs plis, sa doublure
        B = lambda a: 20 + 2 * math.cos(a / 7.); p([(-27, -117), (-12, -127), (12, -127), (26, -117), (36 + w * .4, -60), (50 + w, 22), (-54 + w, 22), (-39 + w * .4, -60)], C[1])
        for a0, a1, b0, b1, k in ((-26, -19, -54, -38, 3), (-19, -14, -38, -30, 2), (-13, -8, -28, -18, 3), (-8, -3, -18, -8, 2), (2, 6, 2, 10, 2), (9, 12, 18, 25, 2), (17, 20, 34, 39, 0), (21, 26, 41, 50, 0), (13, 16, 27, 32, 0)): p([(a0, -116 - 9 * (abs(a0) < 14)), (a1, -116 - 9 * (abs(a1) < 14)), (a1 * 1.35 + w * .4, -60), (b1 + w, 22), (b0 + w, 22), (a0 * 1.4 + w * .4, -60)], C[k])
        l([(-27, -116), (-39 + w * .4, -60), (-54 + w, 22)], C[4], 2); l([(-50 + w, 16), (48 + w, 16)], o[1], 2); l([(-50 + w, 13), (48 + w, 13)], o[0])
        p([(-30, -113), (-25, -121), (-11, -129), (11, -129), (25, -121), (29, -113), (15, -119), (0, -112), (-15, -119)], PL[1]); p([(-30, -113), (-25, -121), (-11, -129), (-4, -129), (-14, -120)], PL[3]); l([(-30, -112), (-15, -118), (0, -111), (15, -118), (29, -112)], o[2], 2)          # le col de fourrure sombre, sa chaîne
        # la tête, les cheveux tressés, le grand chapeau, trois plumes de paon
        p([(-11, -124), (-13, -141), (13, -141), (11, -124), (0, -120)], c('4a2a26')); [l([(a, -139), (a * .8, -124)], c('7a4a34')) for a in (-9, -5, 1)]; p([(-3, -126), (3, -126), (2, -106), (0, -102), (-2, -106)], c('6a3c2c')); l([(-2, -122), (2, -118), (-2, -114), (1, -110)], c('a8683e')); p([(-2, -106), (2, -106), (1, -102), (-1, -102)], o[2])
        p([(-36, -139), (-20, -148), (-14, -151), (14, -152), (22, -149), (37, -142), (22, -137), (0, -135), (-20, -136)], PL[1]); p([(-36, -139), (-20, -148), (-14, -151), (-4, -151), (-16, -143), (-22, -138)], PL[3]); p([(-14, -149), (-15, -163), (-8, -169), (6, -170), (15, -164), (15, -150), (0, -147)], PL[1]); p([(-14, -149), (-15, -163), (-8, -169), (-3, -169), (-7, -150)], PL[2]); p([(-15, -154), (0, -151), (15, -155), (15, -150), (0, -146), (-14, -149)], o[1]); l([(-15, -154), (0, -151), (15, -155)], o[4])
        for j, (a, b) in enumerate(((-46, -184), (-33, -198), (-15, -205))):
            e = w2 * (j + 1) * .5; q = [(-9 + (a + e + 9) * z + math.sin(z * 3.1) * -4, -156 + (b + 156) * z) for z in (0, .25, .5, .75, 1)]; l(q, o[0], 2); [l([q[z], (q[z][0] - 4, q[z][1] + 1)], o[1]) for z in (2, 3)]; [l([q[z], (q[z][0] + 4, q[z][1] + 2)], o[0]) for z in (2, 3)]; E = lambda s: [(a + e + s * .8 * math.cos(z * TAU / 12), b + s * math.sin(z * TAU / 12)) for z in range(12)]; p(E(8), c('3c7a48')); p(E(6.4), o[2]); p(E(4.2), c('2fa0a0')); p(E(2), c('122a50'))
    piece(im, 160, 212, f); P9.paon(ImageDraw.Draw(im), 159 + round(w * .3), 160, 25, o)
def etendard(im, t, x, y):               # planté devant les gardes, à gauche
    w = lambda v: 3 * (v / 110) * s_(t, 1, v / 40); R = [c(z) for z in ('3a1222', '6a1c2e', '962e38', 'c24c40')]
    def f(p, l):
        l([(0, 0), (0, -208)], c('3c2430'), 3); l([(-1, 0), (-1, -208)], c('9a6a44')); p([(-4, -208), (0, -220), (4, -208), (0, -204)], PO[2]); l([(-27, -198), (27, -198)], c('9a6a44'), 3); V = range(0, 121, 10); G_, D_ = [(-24 + w(v), -196 + v) for v in V], [(24 + w(v), -196 + v) for v in V]; p(G_ + [(-12 + w(130), -62), (w(120), -74), (12 + w(130), -62)] + D_[::-1], R[1]); p(G_ + [(-14 + w(125), -66)] + [(-14 + w(v), -196 + v) for v in V][::-1], R[2]); p([(12 + w(v), -196 + v) for v in V] + D_[::-1], R[0]); l(G_, R[3]); l([(a + 3, b) for a, b in G_], PO[1]); l([(a - 3, b) for a, b in D_], PO[0]); [p([(a - 2, -201), (a + 2, -201), (a + 2, -194), (a - 2, -194)], PO[1]) for a in (-20, 0, 20)]
    piece(im, x, y, f); P9.paon(ImageDraw.Draw(im), x + round(w(50)), y - 142, 18, PO)
def eclaire(im, f, n=1):                  # dessine f, puis l'assombrit à contre-jour, avec un liseré de soleil du bon côté
    a = Image.new('RGBA', (W, HI)); f(a); A = np.array(a).astype(float); m = A[..., 3] > 0; s = np.where(XX < LX, 1, -1); L = np.clip(1.08 - np.abs(XX - LX) / 420, .5, 1.); A[..., :3] *= (np.array((.84, .80, .80)) * L[..., None]); v1 = ~np.roll(m, -1, 1); v2 = ~np.roll(m, 1, 1); E = m & ((v1 & (s > 0)) | (v2 & (s < 0)) | ~np.roll(m, 1, 0)); im.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)), (0, 0), a); return E
def borde(im, E, h): A = np.array(im); A[E] = h; im.paste(Image.fromarray(A))
def image(t, u=1.):
    im = decor().copy(); R_ = im.copy(); LU.rayons(R_, LX, LY, G[9], .16, 11, .5 * s_(t, 1)); im.paste(R_, (0, 0), Image.fromarray(((np.hypot(XX - LX, YY - LY) > 54) * 255).astype(np.uint8))); foule(im, t); d = ImageDraw.Draw(im)
    for k, (w, y) in enumerate(((74, 166), (82, 170), (90, 174))): d.rectangle((LX + 8 - w, y, LX + 8 + w, y + 4), fill=G[5 - k]); d.line((LX + 8 - w, y, LX + 8 + w, y), fill=G[9 - k]); d.line((LX + 8 - w, y + 4, LX + 8 + w, y + 4), fill=G[2])      # les marches de la halle
    for q, x in (('ours', 262), ('renard', 300), ('belette', 336)): noble(im, t, x, 168, q, 1)
    rangs(im, t); E = eclaire(im, lambda a: etendard(a, t, 30, 232)); borde(im, E, c('d8a468')); E = eclaire(im, lambda a: messager(a, t)); borde(im, E, c('f4cc88')); r = random.Random(5); d = ImageDraw.Draw(im)
    for _ in range(60): x, p, w = r.uniform(120, 470), r.random(), r.uniform(3, 9); f = (t / N + p) % 1; d.point((x + w * math.sin(TAU * f + p * 9), 190 - 170 * f), fill=G[9])       # le pollen dans la lumière
    return cadre(im)
TEXTE = ("Là-bas régnait un Empire qui avait pris le paon pour emblème, et à qui", "rien ne suffisait. Il envoya donc un messager réclamer un tribut."); T = 140
def une(f): u = min(1, max(0, (f - 22) / 40)); return P.lu(image(f % N, u * u * (3 - 2 * u)), f, T, TEXTE)
if __name__ == '__main__': P.filme('planche2', une, T) if sys.argv[1:2] == ['film'] else P.sortir('planche2', image, TEXTE)
