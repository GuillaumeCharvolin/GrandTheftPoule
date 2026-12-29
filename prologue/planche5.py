"""Le prologue, planche 5 : la grande course. Le dernier gagnait un sac de blé, par moquerie ; elle avait faim, elle vint à dos d'âne, et gagna.
Composée comme l'épée (planche 4) : un astre immense, une silhouette seule, la foule vue de dos. L'âne est digne : c'est une statue équestre.
python3 prologue/planche5.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P
from planche4 import W, HI, N, TAU, c, OR, XX, YY, bruit, plages, peint
SOIR = [c(x) for x in ('0e0f24', '181733', '261f42', '392a50', '543759', '76465f', '9c5c62', 'c07c66')]
SOLEIL = [c(x) for x in ('f4e3c0', 'ecc99c', 'dda983', 'c98a72')]
TERRE = [c(x) for x in ('151330', '211b3b', '332647', '4c3450', '6e4756', '96635c', 'c58d6c')]
NOIR = c('080816'); BORD = c('e9b483'); SX, SY, SR = 240, 90, 57; CRETE = 152
def s_(t, k, p=0.): return math.sin(TAU * k * t / N + p)
def crete(x): return CRETE + np.maximum(0, np.abs(x - 240) - 26) ** 1.35 / 14

def ciel(im):
    dist = np.hypot((XX - SX) / 1.35, YY - SY); n = bruit(12, 120, 15, 5); n2 = bruit(9, 90, 20, 5)
    masse = np.clip((n - .48) * 7, 0, 1); bord = np.clip((np.roll(n, (-3, 0), (0, 1)) - n) * -26, -1.1, 1.4)      # le dessous des nuages prend la lumière : l'astre est bas
    v = 7.2 - 6.6 * np.clip((dist - 36) / 205, 0, 1) ** .6 - masse * 1.5 + masse * bord * np.clip(1.5 - dist / 260, .35, 1.2) + (n2 - .5) * .9
    peint(im, plages(np.clip(np.round(v), 0, 7).astype(int)), SOIR); d = ImageDraw.Draw(im); r = random.Random(2)
    for _ in range(90):
        x, y = r.randrange(W), r.randrange(70)
        if dist[y, x] > 130 and masse[y, x] < .1: d.point((x, y), fill=r.choice(SOIR[4:7]))
    m = np.hypot(XX - SX + .5, YY - SY + .5) < SR; b = (YY - SY) / SR
    i = np.clip(np.round(.9 + b * 1.7 + (bruit(31, 60, 7, 4) - .5) * 3.2), 0, 3).astype(int); peint(im, plages(i), SOLEIL, m)
    for k, (h, ton, cl) in enumerate(((141, SOIR[5], SOIR[7]), (150, SOIR[3], SOIR[5]))):       # les plaines, jusqu'au bout
        cr = h + 4 * np.sin(XX[0] / (44 - 9 * k) + 2 * k) + 2 * np.sin(XX[0] / 13 + k); peint(im, np.where(YY < cr[None] + 1.5, 1, 0), (ton, cl), YY >= cr[None])

def colline(im):
    cr = crete(XX[0].astype(float))[None]; m = YY >= cr; prof = YY - cr
    v = 4.6 - prof / 13 - np.abs(XX - 240) / 62 + (bruit(41, 34, 12, 4) - .5) * 3.4; v = np.where(prof < 1.5, 6, v)
    peint(im, plages(np.clip(np.round(v), 0, 5).astype(int)), TERRE, m); a = np.array(im); a[m & (prof < 1.4) & (np.abs(XX - 240) < 150)] = BORD; im.paste(Image.fromarray(a))
    d = ImageDraw.Draw(im); r = random.Random(8)
    for _ in range(60):                 # le chaume coupé, la trace des sabots
        x = r.randint(110, 370); y = int(crete(float(x))) + r.randint(5, 36); d.line((x, y, x + r.choice((-1, 1)), y - 3), fill=TERRE[r.choice((1, 2, 5))])

def tente(im, t, x, y, w, h, cote, i):
    """Les pavillons des nobles : ils ferment l'image comme les falaises de l'épée. cote : de quel côté est le soleil."""
    d = ImageDraw.Draw(im); A, B, C = ((c('1c1735'), c('2a1c3b'), c('43283f')), (c('131229'), c('20162f'), c('331f36')))[i]
    n = 7; bas = y - h * .52; pan = lambda f, u: (x + (f * w) * (u ** 1.7), y - h + (h * .48) * u)       # le toit se creuse
    d.polygon([(x - w * .9, bas), (x + w * .9, bas), (x + w * .98, HI), (x - w * .98, HI)], fill=A)
    for k in range(n):
        f0, f1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n; pts = [pan(f0, u / 8) for u in range(9)] + [pan(f1, u / 8) for u in range(8, -1, -1)]; clair = (f0 + f1) / 2 * cote > .35
        d.polygon(pts, fill=(C if clair else B) if k % 2 == 0 else (B if clair else A)); d.polygon([(x + f0 * w * .9, bas), (x + f1 * w * .9, bas), (x + f1 * w * .98, HI), (x + f0 * w * .98, HI)], fill=(B if k % 2 == 0 else A))
        a, b = x + f0 * w, x + f1 * w; g = s_(t, 1, k * .8 + x) * .8; d.polygon([(a, bas - 1), (b, bas - 1), (b, bas + 4), ((a + b) / 2, bas + 9 + g), (a, bas + 4)], fill=C if k % 2 == 0 else B); d.line([(a, bas + 4), ((a + b) / 2, bas + 9 + g), (b, bas + 4)], fill=TERRE[4] if clair else TERRE[3])
    d.line([pan(cote, u / 8) for u in range(9)], fill=BORD if i == 0 else SOIR[7]); d.line((x + cote * w * .9, bas + 6, x + cote * w * .98, HI), fill=SOIR[6])
    d.line((x, y - h, x, y - h - 20), fill=A, width=2); f = [(x + 4 * j, y - h - 19 + 1.7 * s_(t, 2, -j * .8 + x) * j / 5 + j * .3) for j in range(7)]
    d.polygon(f + [(x + 17, y - h - 13), (x + 24, y - h - 9), (x, y - h - 10)], fill=c('6d3346')); d.line(f, fill=c('a5565c'))

def cavaliers(im, t):                   # les pur-sang, vaincus, qui montent encore la côte
    d = ImageDraw.Draw(im); T = c('100e22')
    for i, (x, k) in enumerate(((128, .36), (160, .32))):
        y = float(crete(float(x))) - 1 + .8 * s_(t, 3, i * 2); e = 5 * s_(t, 3, i * 2); q = lambda *p: [(x + a * k, y + (b - a * .16) * k) for a, b in p]
        for pts in (((-26, -44), (-40, -26), (-52 + e, -4)), ((-20, -42), (-26, -22), (-38 - e, -3)), ((24, -42), (42, -30), (52 + e, -10)), ((18, -40), (32, -24), (36 - e, -4))): d.line(q(*pts), fill=T, width=2)
        d.polygon(q((-34, -48), (-30, -60), (-14, -62), (6, -60), (22, -66), (40, -86), (48, -92), (50, -88), (60, -80), (70, -72), (66, -66), (50, -72), (42, -60), (34, -46), (24, -38), (0, -34), (-20, -38)), fill=T)
        d.line(q((-31, -58), (-48, -60), (-62, -48 + e)), fill=T, width=2); d.polygon(q((-8, -58), (-4, -88), (12, -94), (18, -80), (10, -56)), fill=T); d.ellipse(q((4, -112), (20, -92)), fill=T); d.line(q((22, -66), (40, -86), (48, -92)), fill=BORD); d.line(q((8, -94), (17, -96)), fill=BORD)
        d.line(q((-4, -66), (30, -140)), fill=T); d.line(q((8, -112), (-6, -124), (-16, -116 + e)), fill=c('6d3346'), width=2)
    r = random.Random(5)
    for tons, dy in ((TERRE[3], 0), (TERRE[4], -1.4)):
        r = random.Random(5)
        for _ in range(26):
            x, p, g = r.uniform(96, 170), r.random(), r.uniform(3, 6.5); f = (t / N * 2 + p) % 1; R = g * math.sin(math.pi * min(1, f * .85 + .15)) * (1 if dy == 0 else .66); a = x - 12 * f; b = float(crete(a)) - 1 - 6 * f + dy
            if R > 1: d.ellipse((a - R, b - R * .6, a + R, b + R * .6), fill=tons)

def coupe(d, x, y, t):                  # au bout du bras, devant le soleil : cernée de noir, comme l'épée
    q = lambda *p: [(x + a, y + b) for a, b in p]; S = [c(v) for v in ('4a4a66', '7f8199', 'bcc3cb', 'f2efe4')]
    d.polygon(q((-11, -23), (11, -23), (11, -17), (8, -11), (3, -9), (2, -5), (7, -2), (7, 1), (-7, 1), (-7, -2), (-2, -5), (-3, -9), (-8, -11), (-11, -17)), fill=NOIR)
    d.polygon(q((-9, -18), (9, -18), (7, -12), (3, -10), (-3, -10), (-7, -12)), fill=S[1]); d.polygon(q((3, -18), (9, -18), (7, -12), (3, -10)), fill=S[0]); d.polygon(q((-8, -18), (-5, -18), (-4, -11), (-6, -12)), fill=S[2]); d.line(q((-7, -17), (-6, -14)), fill=S[3])
    for a in (-4, 0, 4): d.line(q((a, -16), (a, -14)), fill=OR[2])
    d.rectangle((x - 10, y - 22, x + 10, y - 19), fill=OR[2]); d.line((x - 10, y - 22, x + 10, y - 22), fill=OR[4]); d.line((x - 10, y - 21, x + 10, y - 21), fill=OR[3]); d.line((x - 10, y - 19, x + 10, y - 19), fill=OR[1])
    d.rectangle((x - 1, y - 9, x + 1, y - 3), fill=S[1]); d.rectangle((x - 2, y - 7, x + 2, y - 6), fill=OR[3]); d.rectangle((x - 6, y - 1, x + 6, y), fill=OR[2]); d.line((x - 6, y - 1, x + 3, y - 1), fill=OR[3])
    k = t / N * 1.7
    if k < 1: xx = round(x - 9 + 16 * k); d.rectangle((xx, y - 22, xx + 2, y - 21), fill=(255, 255, 255))
    g = round(14 * max(0, 1 - abs(k - 1.12) * 4)); X, Y = x + 7, y - 21
    if g: d.line((X - g, Y, X + g, Y), fill=OR[4]); d.line((X, Y - g, X, Y + g), fill=OR[4]); d.rectangle((X - 1, Y - 1, X + 1, Y + 1), fill=(255, 255, 255))

def heroine(im, t, leve=1., eclat=None):          # leve : 0, le bras baissé, sans la coupe ; 1, la coupe au soleil
    d = ImageDraw.Draw(im); x, y = 236, CRETE + 1; b = .5 * s_(t, 1); D = c('1b1833'); E = c('332a48')
    p = lambda pts, f: d.polygon([(x + u, y + v) for u, v in pts], fill=f); l = lambda pts, f, w=1: d.line([(x + u, y + v) for u, v in pts], fill=f, width=w)
    # l'âne : campé, une jambe levée, la tête droite
    p([(-19, -28), (-10, -26), (-14, -15), (-17, -10), (-15, -2), (-13, 0), (-19, 0), (-20, -10), (-19, -16), (-22, -22)], D)
    p([(19, -28), (26, -31), (33, -22), (30, -12), (28, -7), (24, -7), (26, -12), (27, -19), (20, -20)], D)
    v = [s_(t, 1, -j * .7) * j for j in range(4)]
    p([(-29, -38), (-34, -33), (-36 + v[1] * .5, -22), (-39 + v[2] * .6, -10), (-34 + v[2] * .6, -8), (-32 + v[1] * .5, -20), (-29, -31)], NOIR)
    p([(-31, -30), (-28, -38), (-19, -41), (-5, -38), (9, -39), (17, -44), (23, -53), (29, -60), (38, -59), (45, -52), (52, -46), (52, -41), (47, -39), (39, -43), (34, -45), (30, -36), (26, -27), (19, -22), (8, -19), (-8, -19), (-18, -22), (-28, -22)], NOIR)
    p([(-31, -32), (-15, -30), (-20, -17), (-25, -11), (-23, -2), (-21, 0), (-28, 0), (-29, -10), (-27, -17), (-32, -24)], NOIR); p([(10, -28), (21, -28), (18, -13), (18, -2), (20, 0), (13, 0), (13, -13)], NOIR)
    o = round(s_(t, 1, 1) * .6); p([(27, -57), (20, -70 + o), (18, -82 + o), (21, -84 + o), (27, -77 + o), (31, -67), (33, -58)], D); p([(31, -57), (30, -71), (34, -85), (37, -85), (40, -75), (39, -65), (37, -57)], NOIR); l(((35, -80), (35, -64)), c('6d4650'))
    p([(8, -38), (10, -45), (13, -45), (13, -49), (16, -49), (17, -54), (20, -54), (21, -59), (24, -59), (25, -63), (30, -62), (28, -54), (18, -40)], NOIR)            # la crinière en brosse
    l(((-18, -36), (-24, -30), (-22, -23)), D); l(((8, -34), (16, -28), (20, -34)), D); l(((-12, -23), (6, -22)), D); l(((38, -57), (40, -45)), c('6d3346')); l(((44, -51), (43, -42)), c('6d3346')); l(((41, -47), (24, -44), (9, -49)), c('6d3346')); d.point((x + 40, y - 54), fill=E)
    # le manteau troué, au vent
    m = [2.2 * s_(t, 2, -k * .7) * k / 5 for k in range(7)]
    p([(4, -63 + b), (-6, -62 + b), (-18, -58 + m[2]), (-32, -57 + m[3]), (-47, -50 + m[4]), (-62, -47 + m[6]), (-54, -42 + m[5]), (-57, -36 + m[6]), (-46, -37 + m[5]), (-44, -30 + m[4]), (-34, -34 + m[3]), (-26, -30 + m[2]), (-12, -36), (3, -40)], NOIR)
    l(((-12, -54 + m[1]), (-28, -50 + m[3]), (-42, -45 + m[4])), D); l(((-10, -48), (-24, -43 + m[2]), (-36, -39 + m[3])), D); p([(-33, -47 + m[3]), (-29, -48 + m[3]), (-30, -44 + m[3])], SOLEIL[2])
    # elle : droite, la main sur la bride, la coupe levée
    p([(-6, -42), (7, -42), (13, -30), (11, -19), (17, -17), (16, -14), (7, -15), (6, -28), (-5, -33)], NOIR); l(((-3, -40), (6, -39), (12, -30), (10, -20)), D)
    p([(-5, -40), (-6, -53 + b), (-3, -62 + b), (6, -62 + b), (8, -52 + b), (7, -40)], NOIR); l(((0, -58 + b), (1, -44)), D); l(((-5, -45), (6, -45)), c('6d5a52'))
    p([(5, -60 + b), (10, -54 + b), (14, -49), (11, -47), (5, -52 + b)], NOIR)
    if leve >= 1: p([(3, -62 + b), (-4, -63 + b), (-12, -70 + b), (-12, -83 + b), (-8, -83 + b), (-8, -72 + b), (-3, -67 + b), (2, -58 + b)], NOIR)
    p([(0, -61 + b), (1, -65 + b), (0, -70 + b), (1, -75 + b), (4, -78 + b), (9, -78 + b), (12, -75 + b), (12, -72 + b), (14, -70 + b), (12, -69 + b), (11, -65 + b), (7, -64 + b), (6, -60 + b)], NOIR)     # la tête haute
    h = [1.8 * s_(t, 2, -k * .8 + 1) * k / 3 for k in range(4)]; p([(3, -76 + b), (0, -72 + b), (-6, -66 + b), (-15, -64 + h[1]), (-25, -66 + h[2]), (-33, -62 + h[3]), (-24, -60 + h[2]), (-12, -57 + h[1]), (0, -58 + b), (5, -66 + b)], NOIR)
    if leve >= 1: coupe(d, x - 10, round(y - 83 + b), t if eclat is None else eclat)
    elif leve > 0:                      # le bras monte, par derrière
        a = math.radians(255 - 142 * leve); u, v = -1 + 23 * math.cos(a), -60 - 23 * math.sin(a); l(((0, -59 + b), (u, v + b)), NOIR, 5); coupe(d, round(x + u), round(y + v + b), 4)

def noble(d, x, y, k, so, T, bord, cote, dodo=0.):
    """Vu de dos : les épaules, la nuque, un chapeau trop grand. cote : de quel côté vient la lumière."""
    q = lambda *p: [(x + a * k * (1 if cote > 0 else -1), y + b * k + dodo) for a, b in p]; H, G = T
    d.polygon(q((-17, 40), (-17, 10), (-14, 4), (-6, 0), (6, 0), (14, 4), (17, 10), (17, 40)), fill=G); d.line(q((6, 0), (14, 4), (17, 10), (17, 40)), fill=bord); d.line(q((0, 6), (0, 30)), fill=H)
    d.polygon(q((-5, 1), (-6, -9), (6, -9), (5, 1)), fill=H)
    if so == 0: d.polygon(q((-8, -4), (-9, -11), (1, -40), (4, -40), (9, -11), (8, -4)), fill=H); d.line(q((4, -40), (9, -11), (8, -4)), fill=bord); d.polygon(q((3, -39), (-10, -20), (-16, 6), (-11, 8), (-6, -12)), fill=G)     # le hennin et son voile
    elif so == 1: d.polygon(q((-17, -8), (-10, -12), (-9, -20), (8, -21), (10, -12), (17, -8), (10, -5), (-10, -5)), fill=H); d.line(q((8, -21), (10, -12), (17, -8)), fill=bord); d.line(q((-7, -14), (-18, -28), (-27, -29), (-31, -24)), fill=c('6d3346') if k > .9 else G, width=2 if k > .6 else 1)   # la plume
    elif so == 2: d.polygon(q((-9, -4), (-15, -24), (-6, -16), (0, -19), (6, -16), (15, -24), (9, -4)), fill=H); d.line(q((6, -16), (15, -24), (9, -4)), fill=bord)    # les cornes
    elif so == 3: d.polygon(q((-13, -8), (-13, -15), (-7, -20), (7, -20), (13, -15), (13, -8), (8, -5), (-8, -5)), fill=H); d.line(q((7, -20), (13, -15), (13, -8)), fill=bord); d.polygon(q((-9, -8), (-13, 8), (-7, 10), (-5, -6)), fill=H)     # le chaperon
    else: d.polygon(q((-8, -3), (-8, -14), (-10, -21), (-5, -16), (0, -23), (5, -16), (10, -21), (8, -14), (8, -3)), fill=H); d.line(q((5, -16), (10, -21), (8, -14), (8, -3)), fill=bord)     # une couronne

def foule(im, t):
    d = ImageDraw.Draw(im); r = random.Random(21)
    for y, k, pas, T, bo in ((189, .52, 15, (c('221b3a'), c('2a2042')), SOIR[5]), (203, .74, 24, (c('16142d'), c('1d1834')), SOIR[6])):
        x = -4
        while x < W + 10:
            x += pas * r.uniform(.8, 1.2); yy = y + abs(x - 240) ** 1.2 * -.012 + r.uniform(-2, 2); so = r.randrange(4); ph = r.random() * TAU
            if k > .7 and 292 < x < 340: continue           # la place du sac
            noble(d, x, yy, k, so, T, bo, 1 if x < 240 else -1, .5 * s_(t, 1, ph))
        if k < .6: sac(d, 316, 205, t)
    for x, y, k, so in ((22, 200, 1.15, 1), (76, 212, 1.05, 0), (134, 214, 1.05, 3), (196, 219, 1.0, 1), (262, 219, 1.0, 2), (372, 215, 1.05, 3), (424, 210, 1.1, 0), (470, 203, 1.15, 1)):
        noble(d, x, y, k, so, (NOIR, c('0f0e20')), SOIR[7] if abs(x - 240) < 120 else SOIR[6], 1 if x < 240 else -1, .5 * s_(t, 1, x))

def sac(d, x, y, t):
    """Le prix du dernier, sur un fût renversé, avec son ruban. Personne ne l'a gagné."""
    q = lambda *p: [(x + a * .82, y + b * .82) for a, b in p]; B = [c(v) for v in ('17122a', '4f3b4a', '7c5d5c', 'a98571', 'd8b48c')]
    d.rectangle((x - 21, y, x + 21, HI), fill=B[0]); d.rectangle((x - 21, y, x + 21, y + 3), fill=TERRE[4]); d.line((x - 21, y, x + 21, y), fill=BORD)
    d.polygon(q((-24, 1), (-26, -8), (-23, -23), (-12, -33), (-8, -39), (-12, -46), (-4, -44), (1, -47), (6, -44), (12, -45), (8, -39), (12, -33), (23, -23), (26, -8), (24, 1)), fill=B[0])
    d.polygon(q((-22, 0), (-24, -8), (-21, -22), (-11, -32), (11, -32), (21, -22), (24, -8), (22, 0)), fill=B[1]); d.polygon(q((-22, 0), (-24, -8), (-21, -22), (-11, -32), (3, -32), (0, -20), (-3, 0)), fill=B[2]); d.polygon(q((-23, -7), (-20, -22), (-11, -31), (-6, -31), (-14, -20), (-17, -6)), fill=B[3]); d.line(q((-23, -10), (-20, -22), (-11, -32)), fill=B[4])
    d.polygon(q((-9, -44), (-3, -42), (1, -45), (5, -42), (9, -43), (6, -37), (-6, -37)), fill=B[2])
    d.line(q((-9, -36), (9, -36)), fill=c('8a3f4c'), width=2); d.line(q((2, -35), (6, -24), (4 + s_(t, 2), -17)), fill=c('8a3f4c'), width=2)
    for a, b, e in ((-3, -46, -7), (1, -47, 1), (5, -46, 8)): d.line(q((a, b + 2), (e, b - 9)), fill=B[3]); d.line(q((e, b - 9), (e * 1.1, b - 13)), fill=B[4], width=2)       # des épis qui dépassent

PL = [(P.R0.randrange(W), P.R0.randrange(20, HI), P.R0.random() * TAU, P.R0.choice((1, 1, 2))) for _ in range(46)]
def paille(im, t):                      # des brins de paille dans le vent du soir
    d = ImageDraw.Draw(im)
    for x, y, p, v in PL: a = (x - W * t / N) % W if v == 1 else (x - 2 * W * t / N) % W; b = y + 5 * math.sin(TAU * t / N + p); d.line((a, b, a + v, b), fill=SOLEIL[2] if v == 2 else SOIR[7])

@functools.lru_cache(None)
def decor():
    im = Image.new('RGB', (W, HI)); ciel(im); return im
@functools.lru_cache(None)
def butte():
    im = decor().copy(); colline(im); return im, Image.fromarray(((YY >= crete(XX.astype(float))) * 255).astype(np.uint8))
def image(t, leve=1., eclat=None):
    im = decor().copy(); b, m = butte(); im.paste(b, (0, 0), m); cavaliers(im, t)
    for a in ((88, 206, 38, 100, 1, 0), (394, 206, 40, 108, -1, 0), (34, 214, 58, 176, 1, 1), (450, 214, 60, 186, -1, 1)): tente(im, t, *a)
    heroine(im, t, leve, eclat); paille(im, t); foule(im, t)
    out = Image.new('RGB', (W, P.H), c('05060e')); out.paste(im, (0, 0)); return out
TEXTE = ("Chez la deuxième, l'aïeule avait couru sur l'âne de la famille,", "pour le sac de blé promis, par moquerie, au dernier.")
CHUTE = ("Elle gagna la course, et la coupe.",)
def film():
    """Le contexte, un silence, puis la chute : le bras se lève pendant qu'elle s'écrit, l'or brille sur le dernier mot."""
    fin1 = 14 + round(sum(map(len, TEXTE)) / 1.5) + 22; T = fin1 + 100
    for f in range(T):
        g = f - fin1; leve = min(1, max(0, (g - 6) / 9)); im = image(f % N, leve, (g + 5) % N)
        im = P.ecrire(im, int((f - 14) * 1.5), TEXTE) if g < 0 else P.ecrire(im, int(g * 1.5), CHUTE); yield P.fondu(im, min(1, f / 14, (T - 1 - f) / 14))
if __name__ == '__main__':
    ou = os.path.join(P.ICI, 'planche5')
    if sys.argv[1:2] == ['film']: P.encode(ou, film())
    else: P.ecrire(image(round(N * 1.12 / 1.7)), 999, CHUTE).resize((W * 4, P.H * 4), 0).save(sys.argv[2] if len(sys.argv) > 2 else ou + '.png')
