"""Le prologue, planche 5 : la grande course, sur l'âne de la famille. Vue de côté : un ravin, le saut, les chevaliers cabrés au bord, la coupe en face.
L'opposé de l'épée : pas d'astre, pas de foule, du vide au milieu. python3 prologue/planche5.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P
from planche4 import W, HI, N, TAU, c, OR, XX, YY, bruit, plages, peint
SOIR = [c(x) for x in ('12122a', '1d1a3a', '2e244c', '46305a', '693d62', '955062', 'c8745f', 'eaa973', 'f8dba6')]
PIERRE = [c(x) for x in ('0a0a1a', '12112a', '1c1838', '2a2147', '3d2b52', '5a3a59', '85505c', 'c07b62')]
NOIR = c('070714'); BORD = c('f3bd84'); HZ = 134; LX = 262
def s_(t, k, p=0.): return math.sin(TAU * k * t / N + p)
def bordg(x): return 121 + 2 * np.sin(x / 15) + 1.5 * np.sin(x / 6)      # le plateau des chevaliers
def bordd(x): return 146 - (x - 330) * .05 + 1.5 * np.sin(x / 9)          # l'autre bord

def ciel(im):
    dist = np.hypot((XX - LX) / 2.3, (YY - HZ) * .74); n = bruit(16, 150, 13, 5); n2 = bruit(9, 90, 16, 4)
    masse = np.clip((n - .47) * 8, 0, 1); bord = np.clip((np.roll(n, (-3, 0), (0, 1)) - n) * -28, -1., 1.6)
    v = 9.0 - 8.6 * np.clip(dist / 128, 0, 1) ** .8 - masse * 1.3 + masse * bord * np.clip(1.5 - dist / 150, .3, 1.3) + (n2 - .5) * .9
    peint(im, plages(np.clip(np.round(v), 0, 8).astype(int)), SOIR); d = ImageDraw.Draw(im); r = random.Random(2)
    for _ in range(70):
        x, y = r.randrange(W), r.randrange(50)
        if dist[y, x] > 110: d.point((x, y), fill=r.choice(SOIR[4:7]))

def gorge(im):                          # le ravin qui s'enfonce vers la lumière : des murs de plus en plus pâles, un fleuve tout en bas
    a = np.array(im); X = XX[0].astype(float); r = np.random.default_rng(4)
    cr = HZ + 2 * np.sin(X / 37) + 1.2 * np.sin(X / 11); a[YY >= cr[None]] = SOIR[5]; a[(YY >= cr[None]) & (YY < cr[None] + 1)] = SOIR[8]
    f = (bruit(51, 9, 44, 3) - .5) * 26
    for k, (haut, demi, pente, tons) in enumerate(((139, 16, .28, (SOIR[5], c('ad5f60'), SOIR[7])), (146, 38, .36, (c('743f5e'), c('8a4a60'), SOIR[6])), (156, 64, .42, (c('50315a'), c('62395c'), c('a95c60'))))):
        for cote in (-1, 1):
            lim = demi - (YY - haut) * pente + f * (.35 + .25 * k) + 5 * np.sin(YY / 9 + k * 2 + cote); ecart = (XX - LX - 6 * k) * cote - lim; h = haut + 2 * np.sin(X / 17 + k + cote)[None]
            m = (ecart > 0) & (YY >= h); st = bruit(60 + k, 7, 30, 3) > .52; a[m] = tons[0]; a[m & st] = tons[1]; a[m & (YY < h + 1.3)] = tons[2]; a[m & (ecart < 2.4) & (bruit(80 + k, 6, 9, 3) > .5)] = tons[2]
    im.paste(Image.fromarray(a))

def fleuve(im, t):
    d = ImageDraw.Draw(im); r = random.Random(3)
    d.polygon([(LX - 3, 188), (LX + 5, 188), (LX + 14, 200), (LX + 8, 210), (LX + 40, HI), (LX - 34, HI), (LX - 12, 210), (LX - 2, 200)], fill=SOIR[6])
    for k in range(34):
        y = r.uniform(190, HI - 1); w = 2 + (y - 188) * .5; x = LX + 4 + r.uniform(-1, 1) * w * .8; g = (1 + .5 * s_(t, 2, r.random() * TAU)) * w * .22; d.line((x - g, y, x + g, y), fill=r.choice((SOIR[7], SOIR[8], SOIR[5])))

@functools.lru_cache(None)
def roches():
    """Les deux falaises du premier plan : des facettes hautes et étroites, la lumière sur les arêtes qui regardent le vide."""
    g = np.random.default_rng(11); px, py = g.uniform(-20, W + 20, 520), g.uniform(100, 250, 520); X, Y = XX[..., None], YY[..., None]
    dd = np.abs(X + (Y - 120) * .12 - px) * 1.0 + np.abs(Y - py) * .36; i = dd.argmin(2); ton = g.normal(0, .8, 520)
    f = (bruit(71, 200, 12, 3) - .5) * 22
    eg = (178 - (YY - 121) * .34 + 5 * np.sin(YY / 13) + f) - XX; ed = XX - (326 + (YY - 146) * .26 + 5 * np.sin(YY / 11 + 1) + f)
    out = []
    for e, h, seuil in ((eg, bordg(XX.astype(float)), 0), (ed, bordd(XX.astype(float)), 0)):
        m = (e > 0) & (YY >= h); prof = YY - h
        v = 5.0 + ton[i] - np.minimum(e, 80) / 34 - prof / 46; v = np.where(e < 3, v + 1.4, v); v = np.where((prof > 7) & (prof < 10), v - 1, v)
        out.append((m, plages(np.clip(np.round(v), 0, 7).astype(int)), prof, e))
    return out
def falaises(im):
    for m, v, prof, e in roches():
        peint(im, v, PIERRE, m); a = np.array(im); a[m & (prof < 5) & (prof >= 1.2)] = PIERRE[4]; a[m & (prof < 1.2)] = BORD; a[m & (e < 1.1) & (YY < 200)] = SOIR[7]; im.paste(Image.fromarray(a))
    d = ImageDraw.Draw(im); r = random.Random(7)
    for x in list(range(2, 168, 4)) + list(range(336, 480, 4)):     # l'herbe rase, le chaume
        y = float(bordg(float(x)) if x < 200 else bordd(float(x))); h = r.randint(1, 4); d.line((x, y, x + r.choice((0, 1, 2)), y - h), fill=PIERRE[r.choice((3, 5, 7))])

def poly(d, x, y, k, rot=0.):
    co, si = math.cos(rot), math.sin(rot); q = lambda pts: [(x + (a * co - b * si) * k, y + (a * si + b * co) * k) for a, b in pts]
    return (lambda pts, f: d.polygon(q(pts), fill=f)), (lambda pts, f, w=1: d.line(q(pts), fill=f, width=w))

def chevalier(p, l, t, i, incl):        # l'armure, le heaume au plumet, la lance et sa flamme
    F = c('7a3444'); j = [1.6 * s_(t, 2, -n * .8 + i) * n / 2 for n in range(4)]; a = incl
    p([(-6, -50), (-9 + a, -66), (-7 + a, -76), (1 + a, -80), (9 + a, -76), (10 + a, -64), (8, -48)], NOIR); p([(-2 + a, -79), (-3 + a, -88), (1 + a, -94), (7 + a, -93), (10 + a, -87), (9 + a, -79)], NOIR); l([(4 + a, -87), (10 + a, -86)], BORD)
    l([(2 + a, -93), (-5 + a, -99), (-14 + a, -98 + j[1]), (-21 + a, -92 + j[2])], F, 2); p([(6 + a, -76), (14 + a, -66), (21 + a, -70), (22 + a, -66), (14 + a, -59), (5 + a, -66)], NOIR)
    l([(24 + a, -52), (13 + a, -128)], NOIR); p([(13 + a, -128), (1 + a, -129 + j[1]), (-13 + a, -124 + j[2]), (-6 + a, -121 + j[2]), (-12 + a, -115 + j[3]), (15 + a, -117)], F); l([(13 + a, -128), (1 + a, -129 + j[1]), (-13 + a, -124 + j[2])], c('b05a58'))

def cabre(im, t, x, y, k, i):           # au bord du vide, le cheval refuse
    d = ImageDraw.Draw(im); p, l = poly(d, x, y, k, .05 * s_(t, 1, i)); e = 3 * s_(t, 2, i)
    p([(-12, -34), (-24, -32), (-32, -18), (-33, -4), (-25, -10), (-20, -22), (-11, -24)], NOIR)
    p([(-6, 0), (2, 0), (0, -9), (2, -18), (10, -26), (20, -32), (28, -44), (31, -56), (36, -66), (45, -64), (51, -67), (51, -72), (44, -79), (37, -84), (34, -91), (31, -85), (22, -78), (13, -64), (1, -52), (-11, -40), (-16, -26), (-11, -14), (-9, -8)], NOIR); p([(6, 0), (13, 0), (10, -10), (12, -20), (4, -28), (-4, -20), (4, -12)], c('0f0e22'))
    p([(24, -48), (38, -50), (48, -58 + e), (54, -51 + e), (51, -48 + e), (47, -52 + e), (39, -44), (26, -38)], NOIR); p([(22, -40), (34, -38), (43, -44 - e), (48, -37 - e), (45, -34 - e), (41, -38 - e), (34, -32), (20, -32)], c('0f0e22'))
    l([(31, -56), (36, -66), (45, -64), (51, -67)], BORD); l([(20, -32), (28, -44), (31, -56)], SOIR[7]); l([(2, -18), (10, -26), (20, -32)], SOIR[6]); l([(44, -68), (30, -62), (12, -64)], c('7a3444'))
    chevalier(p, l, t, i, -5)

def arrive(im, t, x, y, k, i):          # ceux de derrière, encore lancés
    d = ImageDraw.Draw(im); p, l = poly(d, x, y + 1.2 * s_(t, 2, i * 2), k); e = 5 * s_(t, 2, i * 2); T = NOIR if k > .55 else c('14122a')
    for pts in (((-26, -44), (-42, -26), (-56 + e, -6)), ((-20, -42), (-28, -22), (-40 - e, -3)), ((24, -42), (42, -32), (54 + e, -14)), ((18, -40), (34, -26), (40 - e, -5))): l(pts, T, max(2, round(7 * k)))
    p([(-34, -48), (-30, -58), (-14, -60), (6, -58), (22, -64), (38, -82), (45, -91), (48, -85), (58, -77), (67, -69), (63, -63), (50, -69), (42, -58), (34, -44), (24, -36), (0, -32), (-20, -36)], T); p([(-31, -56), (-46, -58), (-60, -48 + e), (-46, -48), (-33, -46)], T)
    l([(42, -58), (50, -69), (63, -63), (67, -69)], SOIR[7]); chevalier(p, l, t, i, 0)

def poussiere(im, t):
    d = ImageDraw.Draw(im)
    for tons, dy in ((c('4a3052'), 0), (c('6f4359'), -2)):
        r = random.Random(5)
        for _ in range(34):
            x, p, g = r.uniform(4, 138), r.random(), r.uniform(4, 9); f = (t / N + p) % 1; R = g * math.sin(math.pi * f) * (1 if dy == 0 else .68); a = x - 14 * f; b = float(bordg(a)) - 1 - 8 * f + dy
            if R > 1: d.ellipse((a - R, b - R * .6, a + R, b + R * .6), fill=tons)
    r = random.Random(12)               # des pierres qui se détachent du bord
    for _ in range(7):
        x, p = r.uniform(166, 186), r.random(); f = (t / N + p) % 1; y = 124 + 104 * f * f; d.rectangle((x + 9 * f, y, x + 9 * f + r.randint(0, 2), y + 1), fill=PIERRE[2])

def ane(im, t):
    """Le saut. Elle est couchée sur l'encolure, le manteau au vent ; lui, les oreilles droites, regarde l'autre bord."""
    d = ImageDraw.Draw(im); p, l = poly(d, 258, 92 + 2.4 * s_(t, 1), 1.0, -.12 + .035 * s_(t, 1, 1)); D = c('2b1c38'); F = c('a34a52'); v = [1.8 * s_(t, 2, -j * .8) * j / 2 for j in range(6)]
    p([(-20, 0), (-32, 10), (-44, 17), (-52, 27), (-56, 24), (-48, 13), (-34, 3), (-26, -4)], D); p([(16, 0), (31, 1), (38, 8), (32, 17), (28, 15), (32, 9), (27, 7), (13, 6)], D)
    p([(-28, -12), (-41, -17 + v[1]), (-53, -13 + v[2]), (-66, -16 + v[3]), (-58, -8 + v[3]), (-42, -10 + v[1]), (-29, -5)], NOIR)
    p([(-30, -6), (-28, -13), (-19, -17), (-5, -14), (9, -15), (18, -20), (25, -30), (32, -37), (41, -38), (49, -33), (58, -27), (58, -22), (52, -20), (43, -23), (37, -24), (33, -15), (29, -5), (22, 3), (10, 6), (-8, 5), (-18, 2), (-27, 3)], NOIR)
    p([(-31, -8), (-15, -2), (-26, 7), (-41, 11), (-53, 18), (-59, 23), (-62, 19), (-55, 12), (-42, 4), (-33, 1)], NOIR); p([(13, -5), (28, -9), (43, -8), (57, -12), (67, -9), (67, -5), (57, -6), (43, -1), (28, 3), (15, 5)], NOIR)
    p([(11, -14), (13, -21), (17, -21), (17, -26), (21, -26), (21, -32), (25, -32), (26, -37), (31, -38), (30, -30), (20, -18)], NOIR)
    o = .6 * v[2]; p([(30, -36), (20, -47 + o), (14, -59 + o), (17, -61 + o), (27, -53 + o), (34, -44), (36, -37)], D); p([(34, -36), (28, -50 + o), (26, -63 + o), (30, -64 + o), (37, -52 + o), (39, -37)], NOIR); l([(29, -59 + o), (35, -41)], c('7d4a55'))
    # le manteau et les cheveux
    p([(6, -37), (-10, -39 + v[1]), (-26, -36 + v[2]), (-43, -42 + v[3]), (-64, -37 + v[5]), (-53, -32 + v[4]), (-60, -25 + v[5]), (-45, -27 + v[3]), (-40, -20 + v[3]), (-24, -23 + v[2]), (-9, -16)], NOIR); l([(-8, -32 + v[1]), (-26, -30 + v[2]), (-44, -34 + v[3])], D); l([(-10, -25), (-24, -27 + v[2]), (-42, -24 + v[3])], D); p([(-37, -34 + v[3]), (-32, -34 + v[2]), (-34, -30 + v[3])], SOIR[7])
    p([(-7, -16), (6, -16), (12, -5), (7, 6), (13, 9), (11, 12), (2, 9), (2, -3), (-6, -8)], NOIR); p([(-9, -13), (-6, -26), (2, -37), (10, -38), (13, -31), (7, -20), (6, -12)], NOIR)
    p([(9, -36), (20, -29), (26, -28), (25, -24), (17, -24), (7, -30)], NOIR); p([(4, -36), (3, -44), (5, -51), (10, -54), (16, -53), (19, -49), (19, -46), (21, -44), (19, -43), (17, -39), (11, -38), (12, -32)], NOIR)
    p([(11, -54), (2, -52), (-8, -53 + v[1]), (-18, -49 + v[2]), (-30, -52 + v[4]), (-20, -45 + v[3]), (-9, -46 + v[1]), (4, -42)], NOIR)
    # la lumière du ravin, par en dessous
    l([(-41, 11), (-26, 7), (-18, 2), (-8, 5), (10, 6), (22, 3)], SOIR[6]); l([(28, 3), (43, -1), (57, -6), (67, -5)], SOIR[7]); l([(29, -5), (33, -15), (37, -24), (43, -23), (52, -20), (58, -22)], BORD); l([(41, -37), (43, -24)], F); l([(49, -32), (49, -21)], F); l([(48, -24), (36, -25), (24, -26)], F); l([(17, -39), (19, -43), (21, -44), (19, -46)], BORD); l([(-9, -13), (6, -13)], c('6d5a52'))

def coupe(d, x, y, k, t):
    S = [c(v) for v in ('0c0b1c', '8a4c1a', 'c8822a', 'f3b838', 'ffeeb0')]; q = lambda *p: [(x + a * k, y + b * k) for a, b in p]
    d.polygon(q((-26, -64), (26, -64), (26, -52), (21, -38), (12, -29), (5, -26), (4, -12), (8, -7), (18, -3), (18, 5), (-18, 5), (-18, -3), (-8, -7), (-4, -12), (-5, -26), (-12, -29), (-21, -38), (-26, -52)), fill=S[0])
    d.polygon(q((-23, -54), (23, -54), (19, -40), (11, -32), (0, -29), (-11, -32), (-19, -40)), fill=S[1]); d.polygon(q((-23, -54), (6, -54), (2, -40), (-4, -31), (-11, -32), (-19, -40)), fill=S[2]); d.polygon(q((-21, -53), (-12, -53), (-10, -40), (-6, -33), (-11, -33), (-17, -40)), fill=S[3]); d.line(q((-19, -52), (-16, -42), (-12, -36)), fill=S[4], width=2)
    for a in range(-15, 18, 6): d.polygon(q((a, -51), (a + 2, -47), (a, -43), (a - 2, -47)), fill=c('2f9a90'))
    X0, X1, Y0 = round(x - 24 * k), round(x + 24 * k), round(y - 62 * k); d.rectangle((X0, Y0, X1, Y0 + 4), fill=OR[2]); d.line((X0, Y0, X1, Y0), fill=OR[4]); d.line((X0, Y0 + 1, X1, Y0 + 1), fill=OR[3]); d.line((X0, Y0 + 4, X1, Y0 + 4), fill=OR[1])
    d.rectangle(q((-2, -28), (2, -8)), fill=S[2]); d.polygon(q((-6, -20), (-3, -24), (3, -24), (6, -20), (3, -16), (-3, -16)), fill=OR[2]); d.line(q((-5, -20), (-3, -23), (2, -23)), fill=OR[4])
    d.polygon(q((-7, -6), (7, -6), (15, -1), (-15, -1)), fill=S[2]); d.line(q((-7, -6), (-14, -2)), fill=S[4]); d.rectangle(q((-16, -1), (16, 3)), fill=OR[2]); d.line(q((-16, -1), (10, -1)), fill=OR[3])
    f = t / N * 1.7
    if f < 1: xx = round(X0 + 1 + (X1 - X0 - 5) * f); d.rectangle((xx, Y0, xx + 3, Y0 + 2), fill=(255, 255, 255))
    g = round(17 * max(0, 1 - abs(f - 1.12) * 4)); X, Y = X0 + 5, Y0 + 1
    if g: d.line((X - g, Y, X + g, Y), fill=OR[4]); d.line((X, Y - g, X, Y + g), fill=OR[4]); d.rectangle((X - 1, Y - 1, X + 1, Y + 1), fill=(255, 255, 255))

def arrivee(im, t):                     # l'autre bord : un autel de pierre, deux grands étendards, la coupe
    d = ImageDraw.Draw(im); A = PIERRE
    for x, h, l_, i in ((460, 128, 40, 0), (386, 104, 28, 1)):
        y = float(bordd(float(x))); d.rectangle((x, y - h, x + 2, y), fill=NOIR); d.line((x, y - h, x, y), fill=SOIR[6]); n = 12
        haut = [(x - 1 - l_ * j / n, y - h + 3 + 2.6 * s_(t, 1, -j * .55 + i * 2) * j / n + j * .25) for j in range(n + 1)]; b = 30 if i else 40; bas = [(a - 2 * j / n, z + b - 5 * j / n) for j, (a, z) in enumerate(haut)]
        for j in range(n): lum = math.cos(-j * .55 + i * 2 + TAU * t / N); d.polygon([haut[j], haut[j + 1], bas[j + 1], bas[j]], fill=(c('4a2338'), c('5f2b3f'), c('7a3444'))[1 + (lum > .35) - (lum < -.35)])
        d.polygon([bas[n], haut[n], (haut[n][0] + 7, (haut[n][1] + bas[n][1]) / 2)], fill=c('5f2b3f')) if False else None; d.line(haut, fill=c('b05a58')); d.line([haut[n], bas[n]], fill=BORD)
    x, y = 424, float(bordd(424.)) + 3
    for x0, x1, y0, y1 in ((-30, 30, -8, 0), (-24, 24, -15, -8), (-17, 17, -34, -15), (-21, 21, -39, -34)):
        d.rectangle((x + x0, y + y0, x + x1, y + y1), fill=A[3]); d.rectangle((x + x0 + (x1 - x0) * .6, y + y0, x + x1, y + y1), fill=A[1]); d.line((x + x0, y + y0, x + x1, y + y0), fill=A[6]); d.line((x + x0, y + y0, x + x0, y + y1), fill=BORD)
    d.line((x - 11, y - 30, x - 11, y - 19), fill=A[1]); d.line((x - 5, y - 30, x - 5, y - 19), fill=A[1]); d.line((x - 16, y - 24, x + 4, y - 24), fill=A[2]); coupe(d, x, y - 42, .74, t)

def oiseaux(im, t):                     # tout petits, dans le ravin : ils disent la hauteur
    d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(((236, 168), (247, 173), (229, 176), (285, 160), (294, 164))): x += 5 * s_(t, 1, i); a = round(1.5 * s_(t, 4, i * 1.3)); d.line((x - 3, y - a, x, y, x + 3, y - a), fill=PIERRE[2])

@functools.lru_cache(None)
def decor():
    im = Image.new('RGB', (W, HI)); ciel(im); gorge(im); return im
@functools.lru_cache(None)
def devant():
    im = decor().copy(); falaises(im); m = (np.array(im) != np.array(decor())).any(2); return im, Image.fromarray((m * 255).astype(np.uint8))
def image(t):
    im = decor().copy(); fleuve(im, t); oiseaux(im, t); b, m = devant()
    for a in ((22, 122, .42, 3), (66, 122, .44, 4)): arrive(im, t, *a)
    im.paste(b, (0, 0), m); poussiere(im, t)
    for a in ((4, 124, .66, 0), (58, 124, .7, 1)): arrive(im, t, *a)
    cabre(im, t, 128, 122, .82, 2); arrivee(im, t); ane(im, t)
    out = Image.new('RGB', (W, P.H), c('05060e')); out.paste(im, (0, 0)); return out
TEXTE = ("La deuxième offrit une coupe d'or. Une de ses ancêtres, simple paysanne,", "l'avait remportée à dos d'âne, contre les meilleurs chevaux du pays.")
def film():
    T = 150
    for f in range(T): yield P.fondu(P.ecrire(image(f % N), int((f - 14) * 2.8), TEXTE), min(1, f / 14, (T - 1 - f) / 14))
if __name__ == '__main__': P.sortir('planche5', image, TEXTE)
