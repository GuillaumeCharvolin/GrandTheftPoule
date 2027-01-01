"""Le prologue, planche 6 : la boussole qui n'indiquait pas le nord. La mer vue d'en haut : la flotte s'éloigne vers l'orage, une barque vient vers nous.
Ni l'épée (de face, immobile), ni la course (de côté) : une diagonale, un visage. python3 prologue/planche6.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P
from planche4 import W, HI, N, TAU, c, OR, XX, YY, bruit, plages, peint
MER = [c(x) for x in ('060c1b', '0a1728', '0f2437', '163548', '1f4a5c', '35697a', '6b9ea4', 'c3dcd4')]
ORAGE = [c(x) for x in ('070a18', '0c1122', '141c30', '1f2d42', '304757', '50707a', '8aa9a4', 'c5d6c6')]
NOIR = c('060913'); HZ = 50; BX, BY = 176, 0
def s_(t, k, p=0.): return math.sin(TAU * k * t / N + p)

def eclair(t): return {30: 2, 31: 1, 33: 2, 34: 2, 35: 1}.get(t % N, 0)
@functools.lru_cache(None)
def ciel(force):
    im = Image.new('RGB', (W, HI)); n = bruit(14, 120, 16, 5); n2 = bruit(19, 40, 12, 4); d0 = np.hypot((XX - 400) / 2.6, (YY - 46) * 1.4)
    masse = np.clip((n - .42) * 6, 0, 1); bord = np.clip((np.roll(n, (-3, 0), (0, 1)) - n) * -26, -1, 1.6)
    v = 1.2 + 4.6 * np.clip(1 - d0 / 62, 0, 1) + np.clip((YY - 26) / 24, 0, 1) * 2.2 - masse * 1.5 + masse * bord * .9 + (n2 - .5) * 1.4 + force * 1.1 * np.clip(1 - d0 / 90, 0, 1)
    tour = 25 + 9 * np.sin(XX / 21.) + 5 * np.sin(XX / 8. + 1) + (n2 - .5) * 26 - np.clip((330 - XX) / 5, 0, 40)          # l'enclume du nuage
    dans = YY < tour; ar = np.clip((tour - YY) / 5, 0, 1); v = np.where(dans, 1.9 - ar * 1.6 + (n2 - .47) * 9 * ar + force * 1.3 * np.clip(1 - d0 / 80, 0, 1), v)
    peint(im, plages(np.clip(np.round(v), 0, 7).astype(int)), ORAGE); d = ImageDraw.Draw(im); r = random.Random(3)
    for _ in range(40):
        x, y = r.randrange(170), r.randrange(34)
        if masse[y, x] < .3: d.point((x, y), fill=ORAGE[6])
    if force == 2:
        r = random.Random(8)
        def foudre(x, y, bas, w):
            while y < bas:
                x2, y2 = x + r.randint(-7, 7), y + r.randint(4, 8); d.line((x, y, x2, min(bas, y2)), fill=c('f4fbf0'), width=w)
                if w > 1 and r.random() < .4: foudre(x2, y2, min(bas, y2 + 16), 1)
                x, y = x2, y2
        foudre(418, 0, HZ, 2)
    return im

PR = np.maximum(YY - HZ, 0); W0 = 60. / (PR + 45); U0 = (XX - 240) * W0; D1, D2 = bruit(41, 60, 22, 4), bruit(43, 34, 12, 4)
def mer(im, t, force):                  # de grandes houles en perspective, qui avancent ; l'écume sur les crêtes
    a = TAU * t / N; z = -15 * np.log(PR + 9); pr = np.clip(PR / 70, .06, 1)      # de près, la houle est cassée ; au loin, elle se range
    h = 1.15 * np.sin(U0 * .05 + z * .7 + D1 * 9 * pr + a) + .7 * pr ** .4 * np.sin(-U0 * .1 + z * 1.4 + D2 * 7 * pr + a * 2) + .5 * pr * np.sin(U0 * .28 + z * 2.9 + D1 * 12 * pr - a * 2)
    pente = np.roll(h, 2, 0) - h; loin = np.clip(1 - (YY - HZ) / 70, 0, 1)
    reflet = np.exp(-((XX - 408 + PR * .9) / (16 + PR * .5)) ** 2)       # la lueur de l'orage, sur l'eau
    v = 2.1 + h * .75 + pente * 1.3 + loin * 1.2 + reflet * (1.5 + force * .7) - np.clip((YY - 170) / 54, 0, 1) * .9
    v = np.where((h > 1.45) & (D2 > .5), v + 1.6, v); m = YY >= HZ; peint(im, plages(np.clip(np.round(v), 0, 7).astype(int)), MER, m)
    ImageDraw.Draw(im).line((250, HZ, W, HZ), fill=ORAGE[6])

FLOTTE = [(441, 61, .2, 5), (404, 64, .24, 1), (468, 72, .34, 2), (366, 74, .36, 3), (425, 82, .46, 4), (326, 92, .54, 0), (462, 112, .76, 6), (376, 122, .92, 7)]
def navire(im, t, x, y, k, i, force):   # de poupe : ils nous tournent le dos
    d = ImageDraw.Draw(im); a = .045 * s_(t, 1, i * 1.7) + .03; y += 2.2 * k * s_(t, 1, i * 1.7 + 1); co, si = math.cos(a), math.sin(a); f = max(0, .8 - k) * .8
    mix = lambda q: tuple(round(u + (v - u) * f) for u, v in zip(q, ORAGE[4])); Q = lambda pts: [(x + (u * co - v * si) * k, y + (u * si + v * co) * k) for u, v in pts]
    p = lambda pts, q: d.polygon(Q(pts), fill=mix(q)); l = lambda pts, q, w=1: d.line(Q(pts), fill=mix(q), width=w); H, B, V, V2, V3 = NOIR, c('121b2e'), c('26394b'), c('3b5563'), c('7f9d9c'); r = random.Random(i)
    for j in range(9):                  # le sillage, qui vient vers nous
        u = (j + (t / N) * 2 % 1) * 6; g = (5 + u * .55) * k; xx, yy = x - u * k * 1.1, y + (3 + u * .62) * k
        if k > .3: d.line((xx - g, yy, xx - g * .35, yy), fill=MER[6 if j < 4 else 5]); d.line((xx + g * .35, yy, xx + g, yy), fill=MER[6 if j < 4 else 5])
    l([(0, -20), (0, -112)], H, max(1, round(2 * k)))
    b = 1.5 * s_(t, 1, i)
    for y0, y1, w0, w1 in ((-34, -62, 30, 25), (-65, -88, 23, 18), (-91, -104, 15, 11)):       # trois voiles gonflées, vues par derrière
        p([(-w0, y0 + 2), (-w0 - 2 - b * .3, (y0 + y1) / 2), (-w1, y1), (w1, y1), (w0 + 2 + b * .3, (y0 + y1) / 2), (w0, y0 + 2), (w0 * .5, y0 - 3), (0, y0 - 4), (-w0 * .5, y0 - 3)], V)
        p([(w0 * .25, y0 - 3), (w1 * .3, y1), (w1, y1), (w0 + 2, (y0 + y1) / 2), (w0, y0 + 2), (w0 * .5, y0 - 3)], V2)
        l([(-w1 - 2, y1), (w1 + 2, y1)], H, max(1, round(2 * k))); l([(w1, y1), (w0 + 2, (y0 + y1) / 2), (w0, y0 + 2)], V3)
        if k > .5: l([(-w0 * .4, y0 - 4), (-w1 * .4, y1 + 2)], B)
    if k > .4: l([(-16, -28), (-2, -104)], H); l([(16, -28), (2, -104)], H)
    j = [1.8 * s_(t, 2, -n * .8 + i) * n / 2 for n in range(4)]; p([(0, -112), (9, -113 + j[1]), (18, -110 + j[2]), (26, -111 + j[3]), (18, -106 + j[2]), (0, -105)], c('6d3346'))
    p([(-13, 3), (-18, -8), (-19, -20), (-15, -33), (-9, -36), (9, -36), (15, -33), (19, -20), (18, -8), (13, 3)], H); p([(3, -34), (13, -32), (17, -20), (16, -8), (11, 2), (3, 2)], B); l([(15, -33), (19, -20), (18, -8), (13, 3)], V3)
    l([(-18, -18), (18, -18)], V2); l([(-17, -8), (17, -8)], V)
    if k > .3:
        for u in (-10, -3, 4, 11): p([(u - 2, -29), (u + 1, -29), (u + 1, -23), (u - 2, -23)], c('9a6a48'))
    p([(-2, -43), (2, -43), (2, -37), (-2, -37)], c('c98d55'))

def pluie(im, t):
    d = ImageDraw.Draw(im); r = random.Random(4)
    for _ in range(70):
        x, y, p = r.uniform(300, W + 20), r.uniform(0, 150), r.random(); q = (y + 150 * ((t / N * 4 + p) % 1)) % 150; f = (x - 300) / 180
        if q < 40 + 110 * f: d.line((x - q * .2, q, x - q * .2 - 1, q + 5), fill=ORAGE[5])

def barque(im, t):
    """Elle vient vers nous. Une barque rapiécée, un manteau de toile ; et dans ses mains, une boussole de reine."""
    d = ImageDraw.Draw(im); by = 2.6 * s_(t, 1); a = .03 * s_(t, 1, .9); co, si = math.cos(a), math.sin(a); ox, oy = 200, 176
    Q = lambda pts: [(ox + (x - ox) * co - (y - oy) * si, oy + (x - ox) * si + (y - oy) * co + by) for x, y in pts]
    p = lambda pts, f: d.polygon(Q(pts), fill=f); l = lambda pts, f, w=1: d.line(Q(pts), fill=f, width=w)
    G = [c(v) for v in ('3a2230', '6b3f34', 'a86c3c', 'dda256', 'f8d793')]; B = [c(v) for v in ('0c0f1e', '1a1a2c', '2c2738', '473743', '6d5049')]
    for j in range(12):                 # son sillage à elle : il part de l'autre côté
        u = (j + (t / N) * 2 % 1) * 9; x, y = 268 + u * .75, 160 - u * .34; g = max(1, 15 - u * .11); d.line((x - g, y, x - g * .3, y), fill=MER[6 if j < 5 else 5]); d.line((x + g * .3, y - 1, x + g, y - 1), fill=MER[5])
    r = random.Random(5)                # l'or sur l'eau, devant l'étrave
    for _ in range(44):
        x, y = 150 + r.gauss(0, 34), 208 + r.gauss(0, 9); g = r.uniform(1, 6) * (1 + .5 * s_(t, 2, r.random() * TAU))
        if y < HI and g > .8: d.line((x - g, y, x + g, y), fill=r.choice((G[1], G[2], G[1], G[3])))
    # la coque : le bord du fond, l'intérieur, puis notre bord
    p([(132, 170), (152, 158), (190, 144), (232, 132), (262, 128), (276, 134), (270, 152), (240, 176), (204, 188), (168, 190), (146, 184)], B[1])
    p([(140, 170), (156, 161), (192, 148), (232, 136), (260, 132), (258, 140), (230, 148), (196, 160), (164, 172), (150, 178)], B[3]); p([(150, 169), (164, 161), (196, 150), (212, 145), (214, 152), (196, 160), (164, 172)], G[1])
    for q in (((146, 168), (190, 151), (258, 136)),): l(q, B[1])
    p([(222, 146), (258, 156), (250, 163), (214, 153)], B[2]); l(((222, 146), (258, 156)), B[4])        # le banc
    elle(p, l, d, t, G, im)
    p([(132, 170), (146, 183), (168, 189), (204, 187), (240, 175), (268, 152), (277, 133), (276, 152), (262, 178), (232, 200), (196, 210), (164, 209), (146, 198)], B[2])
    p([(132, 170), (146, 183), (168, 189), (190, 189), (186, 210), (164, 209), (146, 198)], B[3]); p([(132, 170), (146, 183), (158, 187), (156, 206), (146, 198)], G[0])
    p([(146, 198), (164, 209), (196, 210), (232, 200), (262, 178), (258, 190), (232, 208), (196, 218), (164, 216), (150, 208)], B[0])
    for q in (((138, 180), (150, 192), (170, 197), (204, 196), (242, 183), (271, 156)), ((143, 191), (156, 201), (174, 204), (204, 203), (240, 190), (267, 168))): l(q, B[0])
    l(((132, 169), (146, 182), (168, 188), (204, 186), (240, 174), (268, 151), (277, 132)), B[4], 2); l(((133, 169), (146, 181), (168, 187), (196, 186)), G[3]); l(((250, 167), (268, 151), (277, 132)), MER[6])
    p([(212, 189), (228, 184), (230, 193), (214, 198)], B[4]); l(((212, 189), (228, 184), (230, 193), (214, 198), (212, 189)), B[0])       # une planche clouée
    p([(127, 158), (133, 156), (139, 172), (150, 200), (145, 202), (133, 176)], B[2]); l(((127, 158), (133, 176), (145, 202)), B[0]); l(((133, 157), (139, 171), (149, 198)), G[2])       # l'étrave
    l(((258, 146), (286, 172), (296, 186)), B[0], 3); l(((258, 145), (286, 171)), B[4]); p([(292, 180), (303, 190), (300, 200), (290, 190)], B[1])          # la rame, rentrée
    r = random.Random(7)                # l'écume, tout autour
    for j in range(40):
        u = j / 39; x = 140 + 130 * u; y = 206 + 14 * math.sin(math.pi * min(1, u * 1.5)) - 38 * max(0, u - .55) + r.uniform(-1.5, 2); g = r.uniform(1, 5) * (1 + .4 * s_(t, 2, j)); d.line((x - g, y, x + g, y), fill=G[3] if u < .3 and j % 3 == 0 else MER[r.choice((6, 7, 5))])

def elle(p, l, d, t, G, im):
    w = [2 * s_(t, 2, -k * .8) * k / 3 for k in range(6)]; M = [c(v) for v in ('0b0e1d', '151a2f', '232a42', '35405a')]; X = 200
    q = lambda pts: [(X + u, 176 + v) for u, v in pts]
    p(q([(10, -58), (24, -56 + w[1]), (40, -60 + w[2]), (58, -54 + w[4]), (50, -48 + w[3]), (62, -40 + w[5]), (46, -38 + w[3]), (50, -28 + w[4]), (34, -28 + w[2]), (22, -14)]), M[1]); l(q([(10, -58), (24, -56 + w[1]), (40, -60 + w[2]), (58, -54 + w[4])]), MER[6]); l(q([(20, -48), (36, -48 + w[2]), (50, -48 + w[3])]), M[0])
    p(q([(-12, -59), (-19, -50), (-21, -34), (-24, 6), (24, 6), (23, -30), (20, -50), (13, -59)]), M[1]); p(q([(-12, -59), (-19, -50), (-21, -34), (-24, 6), (-10, 6), (-11, -30), (-7, -50)]), M[2]); p(q([(6, -58), (13, -59), (20, -50), (23, -30), (24, 6), (14, 6), (13, -30)]), M[0]); l(q([(13, -59), (20, -50), (23, -30), (24, -6)]), MER[6])
    p(q([(-10, -58), (0, -48), (11, -58), (15, -44), (10, -22), (-10, -22), (-15, -44)]), G[0]); p(q([(-9, -52), (0, -44), (9, -52), (11, -40), (7, -28), (-7, -28), (-11, -40)]), G[1])            # la lumière sur sa poitrine
    # les cheveux derrière, le cou, le visage penché, éclairé par en dessous
    p(q([(-4, -86), (6, -88), (14, -82), (24, -84 + w[1]), (36, -78 + w[2]), (50, -82 + w[4]), (40, -73 + w[3]), (44, -66 + w[4]), (28, -68 + w[2]), (18, -62 + w[1]), (10, -60)]), M[0]); l(q([(6, -88), (14, -83), (24, -85 + w[1]), (36, -79 + w[2]), (50, -83 + w[4])]), MER[5])
    p(q([(-4, -64), (5, -64), (7, -56), (0, -50), (-6, -56)]), G[1])
    p(q([(-9, -78), (-7, -84), (-1, -87), (5, -85), (8, -80), (8, -72), (5, -65), (0, -62), (-5, -65), (-9, -72)]), c('5e3c42')); p(q([(-9, -74), (-5, -74), (-2, -72), (2, -72), (5, -74), (8, -75), (8, -72), (5, -65), (0, -62), (-5, -65), (-9, -72)]), c('935a45'))
    p(q([(-7, -70), (-3, -70), (0, -67), (3, -70), (7, -71), (4, -65), (0, -62), (-4, -65)]), G[2]); l(q([(-3, -64), (0, -62), (3, -64)]), G[4]); l(q([(-7, -72), (-5, -72)]), G[3]); l(q([(4, -72), (6, -73)]), G[3])
    l(q([(-1, -76), (-1, -72)]), c('7a4a40')); l(q([(-1, -70), (1, -70)]), G[3]); l(q([(-7, -76), (-3, -75)]), M[0]); l(q([(2, -75), (6, -76)]), M[0]); l(q([(-7, -79), (-3, -78)]), c('33202c')); l(q([(2, -78), (6, -79)]), c('33202c')); l(q([(-2, -67), (2, -67)]), c('5b2a2c'))
    p(q([(-12, -72), (-13, -82), (-7, -91), (2, -93), (10, -89), (14, -80), (13, -66), (10, -62), (9, -74), (7, -82), (0, -85), (-6, -83), (-9, -76)]), M[0]); l(q([(2, -93), (10, -89), (14, -80), (13, -67)]), MER[6]); l(q([(-9, -76), (-10, -70)]), M[0], 2)
    # les bras, les mains ouvertes sous la boussole
    p(q([(-19, -50), (-13, -46), (-14, -32), (-7, -25), (-12, -19), (-22, -27), (-23, -40)]), M[2]); p(q([(20, -50), (14, -46), (15, -32), (8, -25), (13, -19), (23, -27), (24, -40)]), M[0]); l(q([(-13, -44), (-14, -32), (-7, -26)]), G[2]); l(q([(14, -44), (15, -32), (8, -26)]), G[2])
    boussole(p, l, q, d, t, G, im)
    for m in (-1, 1):                   # les mains en coupe, dessous ; un pouce de chaque côté
        z = lambda pts: q([(m * u * .8, -34 + (v + 34) * .8) for u, v in pts]); g = m < 0; H = (G[2], G[3], G[1]) if g else (c('8f5a36'), G[2], c('5a3228'))
        p(z([(24, -29), (25, -22), (21, -14), (13, -9), (5, -9), (4, -12), (10, -14), (16, -18), (20, -24)]), H[0]); l(z([(21, -25), (16, -18), (10, -14), (4, -12)]), H[1]); l(z([(25, -22), (21, -14), (13, -9), (5, -9)]), H[2])
        for u, v in ((9, -10), (14, -11)): l(z([(u, v), (u, v - 2)]), H[2])
        p(z([(25, -27), (23, -32), (20, -31), (20, -26), (23, -22)]), H[1])
        p(z([(23, -44), (31, -30), (32, -18), (25, -8), (20, -12), (25, -20), (25, -30), (20, -38)]), M[2] if g else M[0]); l(z([(25, -8), (20, -12)]), H[1])
        if not g: l(z([(23, -44), (31, -30), (32, -18), (25, -8)]), MER[6])

RX, RY = 18, 13.4
@functools.lru_cache(None)
def cadran():
    """Dessinée point par point : le boîtier ciselé, l'émail bleu nuit, la rose des vents en or."""
    w, h = 35, 32; im = Image.new('RGBA', (2 * w + 1, 2 * h + 1)); E = [c(v) for v in ('0b1430', '132450', '1d3b74', '2f5c98')]; R = [c(v) for v in ('5a1020', 'a82238', 'e8596a', 'ffd0c8')]
    pose = lambda x, y, f: im.putpixel((x + w, y + h), f + (255,))
    for y in range(-h, h + 1):
        for x in range(-w, w + 1):
            r = math.hypot(x / RX, y / RY); a = math.atan2(y / RY, x / RX); bas = math.hypot(x / RX, (y - 5) / RY); f = None
            lob = min(math.hypot(x - u, y - v) for u, v in ((0, -RY - 1), (0, RY + 1)))
            if bas < 1.04 and r >= 1: f = NOIR if bas > .97 else OR[1] if (x + 40) % 5 else OR[0]          # la tranche du boîtier, godronnée
            if lob < 5 and r > .93: f = NOIR if lob > 4 else OR[3] if x + y < -abs(lob) else OR[2]
            if r < 1.03: f = NOIR
            if r < .985:
                lum = -math.cos(a - math.radians(50)); f = OR[4] if lum > .86 else OR[3] if lum > .15 else OR[2] if lum > -.6 else OR[1]
                if .86 < r < .9: f = OR[2] if lum > .15 else OR[1] if lum > -.6 else OR[0]          # un filet gravé
            if r < .79: f = OR[0]
            if r < .745:
                f = E[2] if x + y * 1.2 < -7 else E[1] if x + y < 14 else E[0]
                if any(round(.63 * RX * math.cos(k * TAU / 16)) == x and round(.63 * RY * math.sin(k * TAU / 16)) == y for k in range(16) if k % 4): f = OR[3]
                for base, long, larg in ((math.pi / 4, .42, .3), (0, .66, .34)):              # la rose : huit branches, une face claire, une face sombre
                    b = (a - base + math.pi / 4) % (math.pi / 2) - math.pi / 4; u, v = r * math.cos(b), r * math.sin(b)
                    if u < long and abs(v) < larg * .5 * (1 - u / long) * (1 if u > .08 else 2): f = (OR[3] if v < 0 else OR[1]) if base == 0 else (OR[2] if v < 0 else OR[0])
            if f: pose(x, y, f)
    for u, v in ((0, -RY - 1),):         # un rubis serti
        for dx, dy, f in ((-1, -1, 2), (0, -1, 2), (1, -1, 1), (-1, 0, 2), (0, 0, 1), (1, 0, 1), (-1, 1, 1), (0, 1, 1), (1, 1, 0), (-2, 0, 1), (2, 0, 0), (0, -2, 1), (0, 2, 0)): pose(u + dx, round(v) + dy, R[f])
        pose(u - 1, round(v) - 1, R[3])
    return im
def boussole(p, l, q, d, t, G, im):
    (cx, cy), = q([(0, -34)]); by = 2.6 * s_(t, 1); cx, cy = round(cx), round(cy + by); s = cadran(); im.paste(s, (cx - 35, cy - 32), s)
    a = math.radians(140 + 7 * s_(t, 2) + 3 * s_(t, 3, 1)); f = lambda r, o: (cx + r * RX * math.cos(a + o), cy + r * RY * math.sin(a + o))       # l'aiguille : vers nous, à l'opposé de la flotte
    d.polygon([f(.7, 0), f(.13, 1.57), f(.13, -1.57)], fill=c('d8344a')); d.line([f(.7, 0), f(.13, 1.57)], fill=c('ff9a90')); d.polygon([f(-.5, 0), f(.13, 1.57), f(.13, -1.57)], fill=c('c9dbe2')); d.rectangle((cx - 1, cy - 1, cx + 1, cy + 1), fill=OR[3]); d.point((cx, cy), fill=OR[0])
    k = t / N * 1.7; g = round(15 * max(0, 1 - abs(k - 1.12) * 4)); x, y = cx - 12, cy - 10
    if g: d.line((x - g, y, x + g, y), fill=OR[4]); d.line((x, y - g, x, y + g), fill=OR[4]); d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=(255, 255, 255))

@functools.lru_cache(None)
def image(t):
    f = eclair(t); im = ciel(f).copy(); mer(im, t, f)
    for a in FLOTTE: navire(im, t, *a, f)
    pluie(im, t); barque(im, t); out = Image.new('RGB', (W, P.H), c('05060e')); out.paste(im, (0, 0)); return out
TEXTE = ("La troisième donna une boussole d'or qui n'indiquait pas le nord. Une ancêtre fut", "la seule de son expédition à s'y fier, et la seule à en revenir vivante.")
def film():
    T = 170
    for f in range(T): yield P.fondu(P.ecrire(image(f % N), int((f - 14) * 2.8), TEXTE), min(1, f / 14, (T - 1 - f) / 14))
if __name__ == '__main__': P.sortir('planche6', image, TEXTE)
