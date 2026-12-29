"""Le prologue, planche 5 : la grande course. Le dernier gagnait un sac de blé, pour rire ; elle avait faim, elle s'est inscrite à dos d'âne. L'âne a gagné.
Un soir de prune et de braise ; l'or n'est que sur la coupe, au premier plan. python3 prologue/planche5.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P
from planche4 import W, HI, N, TAU, c, OR, XX, YY, bruit, plages, peint
SOIR = [c(x) for x in ('11112a', '1f1a3a', '33244b', '4e3057', '74405f', '9c5660', 'c57a62', 'e3a878')]
TERRE = [c(x) for x in ('1a1530', '2a1e3a', '3f2a45', '5a3a4e', '7c5257', 'a57464')]
NOIR = c('0c0b1c'); SX, SY = 84, 116
def s_(t, k, p=0.): return math.sin(TAU * k * t / N + p)

def ciel(im):
    dist = np.hypot((XX - SX) / 1.9, (YY - SY)); n = bruit(5, 110, 15, 5)
    v = 7.3 - 6.6 * np.clip(dist / 190, 0, 1) ** .6 + (n - .5) * 4.4 * np.clip(dist / 60, .2, 1) + np.clip((YY - 60) / 70, 0, 1) * .8
    peint(im, plages(np.clip(np.round(v), 0, 6).astype(int)), SOIR); d = ImageDraw.Draw(im)
    d.ellipse((SX - 24, SY - 24, SX + 24, SY + 24), fill=SOIR[7]); d.ellipse((SX - 19, SY - 21, SX + 21, SY + 19), fill=c('f6d9a6'))
    for i, (h, ton, cl) in enumerate(((122, SOIR[4], SOIR[5]), (131, SOIR[3], SOIR[4]))):
        cr = h + 5 * np.sin(XX[0] / (38 - 7 * i) + i) + 2 * np.sin(XX[0] / 11); peint(im, np.where(YY < cr[None] + 1.5, 1, 0), (ton, cl), YY >= cr[None])

def tribune(im, t):
    """Les nobles : ils riaient. Trois gradins, un dais rayé, des chapeaux ridicules ; plus personne ne bouge."""
    d = ImageDraw.Draw(im); r = random.Random(9); x0, x1 = 262, W + 6
    d.rectangle((x0, 72, x1, 150), fill=SOIR[1])
    for g, (y, k) in enumerate(((98, .8), (114, .95), (131, 1.1))):
        corps, bord = ((SOIR[2], SOIR[4]), (c('2b1f42'), SOIR[4]), (c('231a38'), SOIR[5]))[g]; x = x0 + 6 + g * 3
        while x < W + 8:
            so = r.randrange(5); h = r.randint(-2, 1); q = lambda *p: [(x + a * k, y + h + b * k) for a, b in p]
            d.polygon(q((-6, 14), (-6, 3), (-3, 0), (3, 0), (6, 3), (6, 14)), fill=corps); d.polygon(q((-3, 0), (-3.5, -4), (-2, -7), (2, -7), (3.5, -4), (3, 0)), fill=c('6b4454') if g else SOIR[3])
            T = r.choice((c('4a2338'), c('2f2a52'), c('3d2c4a')))
            if so == 0: d.polygon(q((-5, -6), (5, -6), (1, -17), (7, -13), (0, -19)), fill=T)                 # le hennin
            elif so == 1: d.polygon(q((-8, -6), (8, -6), (5, -10), (-4, -11)), fill=T); d.line(q((3, -10), (9, -16), (12, -14)), fill=bord)   # la plume
            elif so == 2: d.polygon(q((-6, -5), (-8, -13), (-2, -8), (0, -12), (2, -8), (8, -13), (6, -5)), fill=T)      # les cornes
            elif so == 3: d.ellipse(q((-7, -12), (7, -5)), fill=T)
            else: d.rectangle(q((-4, -13), (4, -6)), fill=T); d.line(q((-7, -6), (7, -6)), fill=T)
            d.line(q((-6, 9), (-6, 3), (-3, 0)), fill=bord); d.line(q((-3.5, -4), (-2, -7)), fill=c('c57a62'))
            if g == 2: d.point(q((-1, -3), (1, -3)), fill=SOIR[0]); d.point(q((0, -1),), fill=SOIR[0])
            x += r.randint(13, 18) * k
        d.rectangle((x0, y + 12 * k, x1, y + 15 * k), fill=TERRE[1]); d.line((x0, y + 12 * k, x1, y + 12 * k), fill=TERRE[3])
    y = 62                              # le dais
    d.polygon([(x0 - 10, 76), (x0 + 12, 50), (x1, 50), (x1, 76)], fill=c('4a2338'))
    for k in range(0, 15, 2): a = x0 - 10 + k * 17; d.polygon([(a, 76), (a + 22 - k * .4, 50), (a + 37 - k * .4, 50), (a + 17, 76)], fill=c('6d3346'))
    d.line((x0 - 10, 76, x0 + 12, 50, x1, 50), fill=SOIR[6])
    for k in range(15): a = x0 - 10 + k * 17; ton = c('6d3346') if k % 2 == 0 else c('4a2338'); b = round(1.2 * s_(t, 2, k * .7)); d.polygon([(a, 76), (a + 16, 76), (a + 14, 82 + b), (a + 8, 85 + b), (a + 2, 82 + b)], fill=ton); d.line((a + 2, 82 + b, a + 8, 85 + b, a + 14, 82 + b), fill=SOIR[5] if k % 2 == 0 else SOIR[4])
    for x in (x0 - 4, 344, 428): d.rectangle((x, 78, x + 3, 152), fill=TERRE[0]); d.line((x, 78, x, 152), fill=SOIR[5])
    for i, x in enumerate((276, 340, 404, 468)):
        d.line((x, 50, x, 24), fill=TERRE[0]); h = [(x + 5 * j, 25 + 1.8 * s_(t, 2, -j * .9 + i) * j / 4 + j * .4) for j in range(6)]; d.polygon([h[0]] + h[1:] + [(x + 14, 33), (x, 35)], fill=c('8a3f4c')); d.line(h, fill=SOIR[6])

def piste(im):
    m = YY >= 148; v = 3.6 - (YY - 148) / 26 + (bruit(27, 80, 8, 4) - .5) * 3.4 + np.clip((200 - XX) / 200, -.8, 1) * .9; v = np.where(YY < 150, 4.4, v)
    peint(im, plages(np.clip(np.round(v), 0, 5).astype(int)), TERRE, m); d = ImageDraw.Draw(im); r = random.Random(4)
    for x in range(-8, 480, 38):        # la lice
        d.rectangle((x, 138, x + 3, 157), fill=TERRE[0]); d.line((x, 138, x, 157), fill=SOIR[6] if x < 260 else SOIR[4])
    for y in (141, 149): d.rectangle((0, y, W, y + 2), fill=TERRE[1]); d.line((0, y, 262, y), fill=SOIR[6]); d.line((262, y, W, y), fill=SOIR[4])
    for _ in range(26):
        x, y = r.randrange(W), r.randint(166, 216); d.ellipse((x, y, x + r.randint(2, 6), y + 2), fill=TERRE[0]); d.line((x, y + 3, x + 4, y + 3), fill=TERRE[4])

def poussiere(im, t, bandes):          # des bouffées rondes qui roulent en arrière et s'effacent ; la boucle se referme
    d = ImageDraw.Draw(im)
    for tons, dy in ((bandes[0], 0), (bandes[1], -2.5)):
        for x, y, g, p, vx in BOUF:
            f = (t / N * 2 + p) % 1; R = g * math.sin(math.pi * min(1, f * .85 + .15)) * (1 if dy == 0 else .72)
            if R > 1: a, b = x - vx * f, y - 9 * f + dy; d.ellipse((a - R, b - R * .62, a + R, b + R * .62), fill=tons)
_r = random.Random(3)
BOUF = []
def bouffees(liste): global BOUF; BOUF = liste
LOIN = [(_r.uniform(-10, 190), _r.uniform(160, 171), _r.uniform(7, 16), _r.random(), _r.uniform(10, 34)) for _ in range(34)]
PRES = [(168 - 150 * u ** 1.2 + _r.uniform(-6, 6), 205 - 9 * u * _r.random() + _r.uniform(-2, 2), 5 + 11 * u ** .6 * _r.uniform(.6, 1.1), _r.random(), _r.uniform(22, 48)) for u in [k / 45 for k in range(46)]] + [(_r.uniform(270, 298), _r.uniform(201, 205), _r.uniform(2, 5), _r.random(), _r.uniform(24, 44)) for _ in range(10)]

def patte(d, x, y, pts, larg, ton, bord, k=1.):  # une jambe : cuisse large, canon fin, sabot
    q = [(x + a * k, y + b * k) for a, b in pts]
    for (a, b), (e, f), w0, w1 in zip(q, q[1:], larg, larg[1:]):
        L = math.hypot(e - a, f - b) or 1; nx, ny = -(f - b) / L, (e - a) / L; w0 *= k / 2; w1 *= k / 2
        d.polygon([(a + nx * w0, b + ny * w0), (e + nx * w1, f + ny * w1), (e - nx * w1, f - ny * w1), (a - nx * w0, b - ny * w0)], fill=ton)
        if bord:
            s = 1 if ny < 0 or (ny == 0 and nx < 0) else -1; d.line((a + s * nx * w0, b + s * ny * w0, e + s * nx * w1, f + s * ny * w1), fill=bord)
    (a, b), (e, f) = q[-2:]; L = math.hypot(e - a, f - b) or 1; ux, uy = (e - a) / L, (f - b) / L
    d.polygon([(e - uy * 2.2 * k, f + ux * 2.2 * k), (e + uy * 2.2 * k, f - ux * 2.2 * k), (e + ux * 5 * k + uy * 3 * k, f + uy * 5 * k - ux * 3 * k), (e + ux * 5 * k - uy * 3 * k, f + uy * 5 * k + ux * 3 * k)], fill=NOIR)

def pursang(im, t, x, y, k, i):
    d = ImageDraw.Draw(im); y += 1.5 * s_(t, 4, i * 2); T, B = (c('1d1631'), c('d58c67')); q = lambda *p: [(x + a * k, y + b * k) for a, b in p]; e = 2 * s_(t, 4, i)
    for pts in (((-26, -46), (-42, -32), (-56, -30), (-66, -18 + e)), ((-22, -44), (-34, -28), (-50, -22), (-60, -10 - e)), ((24, -44), (42, -38), (58, -30), (68, -18 - e)), ((20, -42), (38, -30), (50, -34), (60, -24 + e))): patte(d, x, y, pts, (15, 8, 4, 3), T, None, k)
    d.polygon(q((-34, -48), (-30, -60), (-14, -62), (6, -60), (22, -66), (40, -86), (48, -92), (50, -88), (60, -80), (70, -72), (68, -67), (62, -68), (50, -72), (42, -60), (34, -46), (24, -38), (0, -34), (-20, -38)), fill=T)
    d.line(q((-34, -48), (-30, -60), (-14, -62), (-6, -61)), fill=B); d.line(q((22, -66), (40, -86), (48, -92)), fill=B)
    v = [s_(t, 3, -j * .9 + i) * j for j in range(4)]
    d.polygon(q((-31, -58), (-44, -62 + v[1]), (-58, -56 + v[2]), (-68, -58 + v[3]), (-56, -50 + v[2]), (-42, -52 + v[1])), fill=T); d.line(q((-31, -58), (-44, -62 + v[1]), (-58, -56 + v[2]), (-68, -58 + v[3])), fill=B)
    d.polygon(q((-8, -60), (-6, -78), (2, -90), (12, -92), (16, -84), (26, -78), (24, -74), (12, -76), (10, -62), (18, -48), (12, -46), (2, -58)), fill=c('2a1a36')); d.ellipse(q((6, -106), (18, -90)), fill=c('2a1a36')); d.line(q((-8, -60), (-6, -78), (2, -90), (7, -93)), fill=B)
    d.polygon(q((2, -100), (22, -100), (16, -108), (8, -109)), fill=T); d.line(q((9, -108), (-2, -114 + v[1]), (-14, -110 + v[2]), (-20, -104 + v[2])), fill=B, width=2 if k > .55 else 1)

def ane(im, t):
    """L'âne, au comble du bonheur. Elle tire sur les rênes de toutes ses forces."""
    d = ImageDraw.Draw(im); x, y = 232, 200 + round(1.4 * s_(t, 4)); e = 1.6 * s_(t, 4, .6)
    G = [c(v) for v in ('1b1730', '2e2744', '473d59', '675a70', '94808a')]; CL = c('cdb8a8'); B = c('f0b183')
    p = lambda pts, f: d.polygon([(x + a, y + b) for a, b in pts], fill=f); l = lambda pts, f, w=1: d.line([(x + a, y + b) for a, b in pts], fill=f, width=w)
    d.ellipse((x - 62, 204, x + 62, 211), fill=TERRE[0])
    patte(d, x, y, ((-26, -42), (-40, -28), (-54, -29), (-66, -16 + e)), (18, 10, 6, 5), G[0], None); patte(d, x, y, ((22, -40), (36, -32), (48, -36), (58, -26 - e)), (13, 8, 6, 5), G[0], None)     # les jambes du fond
    v = [s_(t, 3, -j * .8) * j for j in range(4)]
    l(((-37, -52), (-47, -57 + v[1]), (-56, -53 + v[2])), G[1], 3); p([(-54, -56 + v[2]), (-64, -59 + v[3]), (-71, -52 + v[3]), (-62, -49 + v[2]), (-55, -50 + v[2])], G[0]); l(((-37, -54), (-47, -59 + v[1]), (-56, -55 + v[2])), B)
    # le corps : rond, le ventre clair, le dos au soleil
    p([(-38, -44), (-38, -54), (-32, -61), (-20, -63), (-4, -59), (12, -61), (24, -66), (34, -58), (33, -46), (26, -37), (12, -31), (-6, -29), (-20, -32), (-32, -37)], G[2])
    p([(-38, -46), (-38, -54), (-32, -61), (-20, -63), (-10, -61), (-18, -55), (-26, -52), (-30, -44), (-33, -40)], G[3]); p([(-22, -33), (-6, -29), (12, -31), (26, -37), (31, -43), (18, -38), (0, -36), (-14, -37)], CL); p([(-22, -36), (-14, -38), (0, -37), (18, -40), (31, -46), (33, -50), (20, -46), (2, -43), (-16, -43)], G[1])
    l(((-38, -46), (-38, -54), (-32, -61), (-20, -63), (-12, -61)), B)
    # les jambes de devant et de derrière, lancées
    patte(d, x, y, ((-27, -45), (-44, -33), (-56, -20), (-70, -8 - e)), (22, 12, 7, 6), G[2], B); l(((-52, -26), (-49, -20)), G[0]); l(((-56, -21), (-53, -16)), G[0])
    patte(d, x, y, ((23, -45), (42, -38), (57, -26), (71, -18 + e)), (17, 10, 7, 6), G[2], G[4]); l(((46, -39), (43, -32)), G[0]); l(((51, -35), (48, -29)), G[0])
    # l'encolure et la crinière en brosse
    p([(12, -60), (20, -68), (33, -83), (44, -90), (52, -80), (48, -66), (36, -52), (28, -46)], G[2]); p([(20, -56), (34, -62), (46, -74), (50, -70), (36, -52), (28, -46)], G[1])
    p([(8, -61), (14, -70), (20, -72), (23, -79), (29, -82), (33, -90), (41, -94), (44, -90), (33, -82), (20, -66)], G[0]); l(((14, -70), (20, -72), (23, -79), (29, -82), (33, -90), (41, -94)), B)
    # les oreilles, couchées par le vent
    o = 2 * s_(t, 3, 1)
    p([(43, -92), (33, -101 + o), (18, -108 + o), (13, -105 + o), (24, -96 + o), (38, -88)], G[1]); p([(47, -93), (40, -106 + o), (27, -117 + o), (21, -116 + o), (29, -103 + o), (41, -89)], G[2]); p([(44, -94), (38, -104 + o), (28, -113 + o), (32, -103 + o), (41, -92)], c('8a5a60')); l(((40, -106 + o), (27, -117 + o), (21, -116 + o)), B)
    # la tête tendue, l'œil fou, tout le râtelier dehors
    p([(38, -90), (46, -95), (55, -92), (66, -83), (78, -77), (82, -72), (80, -67), (72, -66), (62, -68), (52, -70), (44, -76)], G[2]); p([(38, -90), (46, -95), (55, -92), (66, -83), (60, -83), (50, -87), (42, -86)], G[3]); p([(68, -81), (78, -77), (82, -72), (80, -67), (72, -67), (67, -72)], CL); d.ellipse((x + 76, y - 75, x + 78, y - 73), fill=G[0])
    p([(56, -69), (66, -67), (79, -66), (75, -59), (66, -57), (58, -61)], c('4a1c30')); p([(66, -67), (79, -67), (78, -64), (67, -64)], c('f1e6cf')); p([(63, -59), (74, -60), (72, -57), (65, -56)], c('f1e6cf'))
    for a in (70, 74): l(((a, -67), (a, -65)), c('a58f8a'))
    p([(52, -70), (58, -61), (66, -56), (74, -57), (71, -53), (62, -53), (54, -59), (48, -68)], G[3]); p([(66, -60), (71, -60), (64, -51 + v[1]), (57, -50 + v[1]), (60, -55)], c('c26a6a'))
    d.ellipse((x + 53, y - 89, x + 61, y - 81), fill=c('f1e6cf')); d.rectangle((x + 58, y - 86, x + 60, y - 84), fill=NOIR); l(((52, -90), (57, -92), (61, -89)), G[0])
    l(((47, -92), (50, -80), (55, -70)), c('6d3346'), 2); l(((62, -84), (60, -70)), c('6d3346'), 2)     # la bride
    # elle : arc-boutée en arrière, les talons plantés, l'effroi
    p([(-20, -64), (-6, -68), (9, -64), (7, -50), (-4, -46), (-16, -50)], c('5d2f42')); l(((-20, -64), (-16, -50), (-4, -46), (7, -50)), c('8d5160'))     # une couverture en guise de selle
    R = [c(z) for z in ('241d3a', '3a3154', '574a6b', '7c6a80')]
    p([(-16, -66), (-14, -76), (-4, -78), (8, -70), (22, -58), (31, -46), (26, -42), (16, -48), (4, -56), (-8, -58), (-15, -60)], R[1]); p([(-14, -76), (-4, -78), (8, -70), (22, -58), (18, -57), (4, -68), (-8, -72)], R[2]); p([(4, -62), (10, -58), (8, -53), (2, -57)], c('8d6f66')); l(((4, -62), (10, -58), (8, -53)), R[0])
    p([(26, -48), (31, -46), (40, -42), (40, -38), (33, -39), (25, -42)], c('4a2f38')); l(((31, -46), (40, -42)), B)     # le sabot
    j = [1.6 * s_(t, 3, -k * .9) * k for k in range(4)]
    p([(-14, -70), (-24, -68 + j[1]), (-36, -70 + j[2]), (-46, -64 + j[3]), (-36, -60 + j[2]), (-26, -58 + j[1]), (-15, -58)], R[1]); l(((-14, -70), (-24, -68 + j[1]), (-36, -70 + j[2]), (-46, -64 + j[3])), B)
    p([(-16, -72), (-22, -90), (-26, -103), (-20, -109), (-11, -108), (-7, -98), (-6, -86), (-4, -76)], c('2f4650')); p([(-16, -72), (-22, -90), (-26, -103), (-20, -109), (-17, -104), (-18, -90), (-12, -72)], c('547069')); l(((-16, -72), (-22, -90), (-26, -103), (-20, -109)), B); l(((-17, -76), (-5, -79)), c('1c2433'), 2); p([(-20, -109), (-11, -109), (-8, -103), (-13, -101), (-19, -104)], c('cdb8a8')); p([(-14, -92), (-9, -93), (-8, -87), (-13, -86)], c('6d5a52')); l(((-14, -92), (-9, -93), (-8, -87), (-13, -86), (-14, -92)), c('1c2433'))
    for bras, ton in ((((-12, -105), (4, -99), (20, -91)), c('22333f')), (((-15, -103), (0, -94), (17, -87)), c('41605f'))): l(bras, ton, 5); d.ellipse((x + bras[-1][0] - 2, y + bras[-1][1] - 3, x + bras[-1][0] + 3, y + bras[-1][1] + 2), fill=c('c08a78'))
    l(((-15, -106), (0, -97), (16, -90)), c('8fa184'))
    l(((20, -88), (40, -80), (59, -72)), c('a5665f')); l(((22, -91), (42, -84), (60, -75)), c('6d3346'))      # les rênes tendues
    h = [2 * s_(t, 3, -k * .8) * k / 2 for k in range(5)]
    p([(-20, -124), (-30, -127 + h[1]), (-42, -122 + h[2]), (-54, -126 + h[3]), (-64, -119 + h[4]), (-52, -117 + h[3]), (-58, -111 + h[4]), (-44, -112 + h[2]), (-32, -111 + h[1]), (-22, -110)], c('4a2a30')); l(((-20, -125), (-30, -127 + h[1]), (-42, -122 + h[2]), (-54, -126 + h[3]), (-64, -119 + h[4])), B)
    p([(-23, -113), (-24, -122), (-19, -128), (-11, -129), (-6, -124), (-6, -119), (-4, -117), (-6, -115), (-7, -109), (-12, -107), (-18, -108)], c('b07c6c')); p([(-12, -128), (-6, -124), (-6, -119), (-4, -117), (-6, -115), (-7, -109), (-12, -107), (-10, -114), (-11, -121)], c('d3a088'))
    p([(-24, -112), (-26, -122), (-20, -130), (-10, -131), (-6, -125), (-12, -125), (-17, -121), (-18, -112)], c('4a2a30')); l(((-26, -122), (-20, -130), (-12, -131)), B)
    d.rectangle((x - 10, y - 121, x - 8, y - 118), fill=c('f1e6cf')); d.point((x - 8, y - 119), fill=NOIR); l(((-11, -124), (-7, -123)), c('4a2a30')); d.ellipse((x - 10, y - 115, x - 7, y - 111), fill=c('4a1c30'))

def premier_plan(im, t):
    """La table des prix : la coupe du premier ; et pour le dernier, un sac de blé et son gros nœud moqueur."""
    d = ImageDraw.Draw(im); S = [c(v) for v in ('0c0b1c', '39304f', '6a5f7e', 'a79bb0', 'ece6e2')]; x, y = 388, 178
    d.polygon([(352, 186), (W, 186), (W, HI), (352, HI)], fill=c('3b1c30')); d.polygon([(346, 182), (W, 182), (W, 189), (346, 189)], fill=c('6d3346')); d.line((346, 182, W, 182), fill=SOIR[6]); d.line((352, 189, 352, HI), fill=SOIR[5])
    for a in range(362, 480, 17): d.line((a, 190, a - 3, HI), fill=c('25122a')); d.line((a + 6, 190, a + 5, HI), fill=c('542839'))
    q = lambda *p: [(x + a, y + b) for a, b in p]
    d.polygon(q((-25, -62), (25, -62), (25, -52), (21, -39), (12, -30), (5, -27), (4, -12), (7, -7), (17, -3), (17, 5), (-17, 5), (-17, -3), (-7, -7), (-4, -12), (-5, -27), (-12, -30), (-21, -39), (-25, -52)), fill=S[0])
    d.polygon(q((-23, -54), (23, -54), (19, -40), (11, -32), (0, -29), (-11, -32), (-19, -40)), fill=S[2]); d.polygon(q((8, -54), (23, -54), (19, -40), (11, -32), (4, -30), (12, -40)), fill=S[1]); d.polygon(q((-21, -53), (-13, -53), (-11, -40), (-6, -33), (-11, -33), (-17, -40)), fill=S[3]); d.line(q((-19, -52), (-16, -42), (-12, -36)), fill=S[4]); d.line(q((-18, -52), (-15, -42)), fill=S[4])
    for a in range(-15, 18, 6): d.polygon(q((a, -51), (a + 2, -47), (a, -43), (a - 2, -47)), fill=OR[2]); d.point(q((a - 1, -48),), fill=OR[4])
    d.rectangle((x - 24, y - 61, x + 24, y - 56), fill=OR[2]); d.rectangle((x - 24, y - 61, x + 24, y - 60), fill=OR[3]); d.line((x - 21, y - 61, x - 4, y - 61), fill=OR[4]); d.line((x - 24, y - 56, x + 24, y - 56), fill=OR[1])
    d.rectangle((x - 2, y - 27, x + 2, y - 8), fill=S[2]); d.line((x - 2, y - 27, x - 2, y - 8), fill=S[3]); d.polygon(q((-6, -20), (-3, -24), (3, -24), (6, -20), (3, -16), (-3, -16)), fill=OR[2]); d.line(q((-5, -20), (-3, -23), (2, -23)), fill=OR[4]); d.line(q((-3, -16), (3, -16)), fill=OR[1])
    d.polygon(q((-7, -6), (7, -6), (15, -1), (-15, -1)), fill=S[2]); d.line(q((-7, -6), (-14, -2)), fill=S[4]); d.rectangle((x - 16, y - 1, x + 16, y + 3), fill=OR[2]); d.line((x - 16, y - 1, x + 10, y - 1), fill=OR[3]); d.line((x - 16, y + 3, x + 16, y + 3), fill=OR[1])
    k = t / N * 1.7
    if k < 1: xx = round(x - 22 + 42 * k); d.rectangle((xx, y - 61, xx + 4, y - 58), fill=OR[4])
    g = round(16 * max(0, 1 - abs(k - 1.12) * 4)); X, Y = x + 19, y - 60
    if g: d.line((X - g, Y, X + g, Y), fill=OR[4]); d.line((X, Y - g, X, Y + g), fill=OR[4]); d.rectangle((X - 1, Y - 1, X + 1, Y + 1), fill=(255, 255, 255))
    B = [c(v) for v in ('2a1f30', '5b4550', '836a68', 'ab8f7e')]; x = 446      # le sac
    d.polygon(q((-25, 4), (-28, -8), (-25, -24), (-14, -34), (-9, -40), (-14, -49), (-5, -46), (0, -50), (6, -46), (14, -48), (9, -40), (14, -34), (25, -24), (28, -8), (25, 4)), fill=B[0])
    d.polygon(q((-23, 3), (-26, -8), (-23, -23), (-12, -33), (12, -33), (23, -23), (26, -8), (23, 3)), fill=B[2]); d.polygon(q((6, -33), (12, -33), (23, -23), (26, -8), (23, 3), (10, 3), (17, -10), (14, -24)), fill=B[1]); d.polygon(q((-23, -3), (-25, -8), (-22, -22), (-12, -32), (-6, -31), (-15, -22), (-18, -8)), fill=B[3])
    d.polygon(q((-11, -47), (-5, -44), (0, -48), (6, -44), (11, -46), (7, -40), (-7, -40)), fill=B[2]); d.line(q((-3, -30), (-5, -22)), fill=B[1]); d.line(q((4, -31), (5, -24)), fill=B[1])
    for a in (0, -1): d.line(q((0, -21), (0, -3)), fill=B[1])                    # un épi peint
    for b in range(-20, -8, 4): d.line(q((-4, b - 2), (0, b + 2), (4, b - 2)), fill=B[1])
    r1, r2 = c('b5485a'), c('7d2f45'); b = round(s_(t, 2))                          # le nœud
    d.polygon(q((0, -37), (-15, -45), (-17, -34), (-12, -31)), fill=r1); d.polygon(q((0, -37), (15, -45), (17, -34), (12, -31)), fill=r2); d.polygon(q((-2, -36), (-10, -20 + b), (-5, -21 + b), (1, -34)), fill=r1); d.polygon(q((2, -36), (11, -21 + b), (6, -20 + b), (0, -34)), fill=r2); d.rectangle((x - 3, y - 40, x + 3, y - 34), fill=c('d8707a')); d.line(q((-13, -42), (-4, -38)), fill=c('e39a90'))

@functools.lru_cache(None)
def decor():
    im = Image.new('RGB', (W, HI)); ciel(im); return im
@functools.lru_cache(None)
def sol():
    im = Image.new('RGB', (W, HI), (255, 0, 255)); piste(im); a = np.array(im); return Image.fromarray(a), Image.fromarray(((a != (255, 0, 255)).any(2) * 255).astype(np.uint8))
def image(t):
    im = decor().copy(); tribune(im, t); s, m = sol(); im.paste(s, (0, 0), m)
    pursang(im, t, 128, 172, .56, 1); pursang(im, t, 28, 176, .66, 0); pursang(im, t, 78, 181, .74, 2)
    bouffees(LOIN); poussiere(im, t, (TERRE[3], TERRE[4])); ane(im, t); bouffees(PRES); poussiere(im, t, (TERRE[4], TERRE[5])); premier_plan(im, t)
    out = Image.new('RGB', (W, P.H), c('05060e')); out.paste(im, (0, 0)); return out
TEXTE = ("La deuxième, la coupe d'une course dont le dernier, par moquerie, recevait un sac de blé.", "Leur aïeule avait faim. Elle s'y présenta à dos d'âne et, par malheur, gagna.")
if __name__ == '__main__': P.sortir('planche5', image, TEXTE)
