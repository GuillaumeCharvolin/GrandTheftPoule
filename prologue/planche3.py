"""Le prologue, planche 3 : ce qui n'a pas de prix. Les coffres sont vides, retournés ; au-dessus, l'épée, la coupe et la boussole ; les trois familles, de dos. python3 prologue/planche3.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P, planche8 as P8, planche9 as P9
from planche4 import W, HI, N, TAU, c, XX, YY, bruit, plages, peint
from planche7 import s_
from planche8 import piece
import emblemes
cadre = lambda im: (lambda o: (o.paste(im, (0, 0)), o)[1])(Image.new("RGB", (W, P.H), c("05060e")))
crans = lambda v, a, b: plages(np.clip(np.round(v), a, b).astype(int), 1)
PIERRE = [c(x) for x in ('0c0a18', '17142a', '25213c', '3a3248', '5e4a4c', '96704e', 'd8a85a', 'ffe49a')]; o = [c(x) for x in ('5e2c14', '9c5418', 'd48a24', 'f3b838', 'ffe07a', 'fffbe2')]; NOIR = c('080712'); BOIS = [c(x) for x in ('1a101c', '3a2228', '64402e', '9a6a3c')]
NX = (112, 240, 368); FAMS = ('ours', 'renard', 'belette')
@functools.lru_cache(None)
def fonds():
    n = bruit(31, 26, 9, 4); joint = np.where((YY % 17 < 1) | ((XX + (YY // 17 % 2) * 19) % 38 < 1), -1.1, 0); sol = bruit(32, 44, 6, 4); return n, joint, sol
def decor(t):
    im = Image.new('RGB', (W, HI)); n, j, sol = fonds(); e = np.min([np.hypot((XX - x) / 1., (YY - 66) * .92) for x in NX], 0) - 1.5 * s_(t, 1); L = np.clip(4 - e / 21, 0, 4); peint(im, crans(1.5 + (n - .5) * 2.4 + j + L * .8, 0, 7), PIERRE); d = ImageDraw.Draw(im)
    for x in (48, 176, 304, 432): d.rectangle((x - 11, 0, x + 11, 160), fill=PIERRE[2], outline=NOIR); d.rectangle((x - 10, 0, x - 5, 160), fill=PIERRE[5 if x > 48 else 3]); d.rectangle((x + 6, 0, x + 10, 160), fill=PIERRE[5 if x < 432 else 3]); d.rectangle((x - 15, 146, x + 15, 160), fill=PIERRE[3], outline=NOIR); d.line((x - 14, 147, x + 14, 147), fill=PIERRE[5])
    for x in NX:
        d.polygon([(x - 30, 114), (x - 30, 52), (x - 20, 28), (x, 14), (x + 20, 28), (x + 30, 52), (x + 30, 114)], fill=c('6e4e30'), outline=NOIR); d.line([(x - 32, 114), (x - 32, 51), (x - 21, 26), (x, 11), (x + 21, 26), (x + 32, 51), (x + 32, 114)], fill=PIERRE[6], width=2)
        for r, h in ((27, 'a87838'), (20, 'dca84c'), (12, 'f8d880')): r += s_(t, 2, x) * .8; d.ellipse((x - r, 66 - r * 1.3, x + r, 66 + r * 1.3), fill=c(h))
        d.rectangle((x - 34, 114, x + 34, 121), fill=PIERRE[5], outline=NOIR); d.line((x - 33, 115, x + 33, 115), fill=PIERRE[7])
    v = 2 + (sol - .5) * 3 + np.max([np.clip(2.6 - np.abs(XX - x - (XX - 240) * 0) / (16 + (YY - 150) * .35), 0, 2) for x in NX], 0) * 1.3 - (YY - 160) / 40; v = np.where((YY.astype(int) % 15 == 10) | (np.abs((XX - 240) / np.maximum(1 + (YY - 150) / 50, .5) % 40) < 1), v - 1, v); peint(im, crans(v, 0, 7), PIERRE, YY >= 160); d = ImageDraw.Draw(im); d.line((0, 160, W, 160), fill=NOIR); return im
def tresors(im, t):
    def epee(p, l): p([(-4, 10), (-5, -34), (0, -46), (5, -34), (4, 10)], o[2]); p([(-4, 10), (-5, -34), (0, -46), (0, 10)], o[4]); l([(0, -36), (0, 8)], o[1]); p([(-16, 9), (-13, 15), (13, 15), (16, 9), (6, 11), (-6, 11)], o[3]); l([(-15, 10), (-6, 11), (6, 11)], o[5]); p([(-2, 15), (2, 15), (2, 29), (-2, 29)], c('6a3a2c')); p([(-4, 28), (4, 28), (5, 33), (0, 37), (-5, 33)], o[3]); p([(-2, 31), (2, 31), (0, 34)], c('c4303a'))
    def coupe(p, l):
        for g in (-1, 1): l([(g * 17, -14), (g * 27, -12), (g * 25, 0), (g * 12, 7)], o[2], 3)
        p([(-20, -20), (20, -20), (17, 0), (8, 11), (-8, 11), (-17, 0)], o[2]); p([(-20, -20), (4, -20), (3, 0), (0, 11), (-8, 11), (-17, 0)], o[3]); p([(-16, -17), (-8, -17), (-8, 4), (-13, -1)], o[4]); p([(-21, -24), (21, -24), (21, -19), (-21, -19)], o[4]); p([(-3, 11), (3, 11), (4, 24), (-4, 24)], o[2]); p([(-13, 29), (-9, 24), (9, 24), (13, 29), (13, 33), (-13, 33)], o[3]); l([(-19, -23), (19, -23)], o[5]); p([(-4, -10), (0, -14), (4, -10), (0, -5)], c('2f9a90'))
    def bous(p, l):
        E = lambda r: [(r * math.cos(z * TAU / 24), r * math.sin(z * TAU / 24)) for z in range(24)]; p([(-5, -25), (5, -25), (5, -33), (0, -37), (-5, -33)], o[3]); p([(-2, -29), (0, -33), (2, -29), (0, -26)], c('c4303a')); p(E(26), o[1]); p(E(24), o[3]); p(E(19), c('1a2c5c')); [p([(16 * math.cos(z * TAU / 8) - 1, 16 * math.sin(z * TAU / 8) - 1), (16 * math.cos(z * TAU / 8) + 1, 16 * math.sin(z * TAU / 8)), (16 * math.cos(z * TAU / 8), 16 * math.sin(z * TAU / 8) + 1)], o[4]) for z in range(8)]; a = 2.6 + .1 * s_(t, 2); q = lambda r, b: (r * math.cos(a + b), r * math.sin(a + b)); p([q(15, 0), q(4, 1.57), q(4, -1.57)], c('e0404a')); p([q(-15, 0), q(4, 1.57), q(4, -1.57)], c('f4f8ff')); l([(-20, -12), (-12, -20)], o[5], 2)
    piece(im, NX[0], 72, epee); piece(im, NX[1], 78, coupe); piece(im, NX[2], 78, bous); d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(((106, 40), (228, 58), (356, 62))):
        f = (t / N + i / 3) % 1
        if f < .22: r = round(9 * math.sin(math.pi * f / .22)); d.line((x - r, y, x + r, y), fill=o[5]); d.line((x, y - r, x, y + r), fill=o[5])
def noble(im, t, x, y, qui):             # de dos, la tête levée
    T = P9.FAM[qui]; b = .7 * s_(t, 1, x); g = 1.3 if qui == 'ours' else .92 if qui == 'belette' else 1
    def f(p, l):
        k = lambda *q: [(a * g, e + (b if e < -30 else 0)) for a, e in q]
        p(k((-19, 0), (-13, -36), (-13, -56), (-6, -62), (6, -62), (13, -56), (13, -36), (19, 0)), T[0]); p(k((-9, 0), (-6, -58), (6, -58), (9, 0)), T[1]); l(k((-14, -54), (-6, -61)), c('f0c060'), 2); l(k((6, -61), (14, -54)), c('f0c060'), 2); l(k((-18, -2), (18, -2)), c('b8842e'))
        if qui == 'ours': p(k((-15, -40), (-14, -58), (-7, -64), (7, -64), (14, -58), (15, -40), (8, -46), (0, -38), (-8, -46)), c('4e3024')); l(k((-14, -57), (-7, -63), (7, -63), (14, -57)), c('d8944c')); p(k((-7, -62), (-8, -74), (-4, -79), (4, -79), (8, -74), (7, -62)), c('583527')); l(k((-8, -73), (8, -73)), c('f2b23c'), 2); l(k((-4, -79), (4, -79)), c('d8944c'))
        if qui == 'renard': p(k((-14, -50), (-10, -62), (10, -62), (14, -50), (0, -46)), c('9c4a22')); p(k((-7, -60), (-8, -74), (-4, -79), (4, -79), (8, -74), (7, -60), (3, -44), (-3, -44)), c('b55c2a')); l(k((-8, -74), (8, -74)), c('f2b23c'), 2); l(k((-4, -79), (4, -79)), c('ffb060'))
        if qui == 'belette': p(k((-13, -54), (-7, -63), (7, -63), (13, -54), (0, -50)), c('d8ccb8')); p(k((-6, -61), (-6, -70), (6, -70), (6, -61)), c('3e2822')); p(k((-15, -68), (-8, -71), (-8, -80), (8, -80), (8, -71), (15, -68), (0, -66)), T[1]); l(k((-8, -80), (8, -80)), c('d8a0e0')); p(k((6, -76), (15, -90), (24, -89), (14, -78)), c('f0ecdc'))
    d = ImageDraw.Draw(im); d.polygon([(x - 18, y), (x + 18, y), (x + 26, y + 16), (x - 26, y + 16)], fill=NOIR); piece(im, x, y, f); emblemes.pose(im, x, y - 20, qui)          # brodé dans le dos
def coffres(im, t):
    def coffre(x, y, k, g, plein=0):       # renversé, le couvercle ouvert
        def f(p, l): q = lambda *z: [(a * g * k, b * k) for a, b in z]; p(q((-20, 0), (-24, -20), (4, -26), (8, -4)), BOIS[1]); p(q((4, -26), (24, -20), (26, 0), (8, -4)), NOIR); p(q((4, -26), (24, -20), (22, -17), (6, -22)), BOIS[3]); p(q((8, -4), (26, 0), (40, 4), (20, 6)), BOIS[2]); [l(q((a, -21 - a * -.05 - 1), (a + 4, -2)), o[2], 2) for a in (-16, -5)]; l(q((-24, -20), (4, -26)), BOIS[3], 2); l(q((4, -26), (8, -4)), o[3])
        piece(im, x, y, f)
    coffre(54, 194, 1.1, 1); coffre(196, 186, .8, -1); coffre(432, 196, 1.15, -1); coffre(306, 188, .85, 1); coffre(22, 218, 1.5, 1); coffre(452, 222, 1.5, -1); d = ImageDraw.Draw(im); r = random.Random(12)
    for _ in range(46): x, y = r.choice((r.gauss(98, 24), r.gauss(384, 26), r.gauss(240, 60))), r.uniform(196, 220); d.ellipse((x - 2, y - 1, x + 2, y + 1), fill=o[2]); d.line((x - 1, y - 1, x + 1, y - 1), fill=o[4])
    for x, y, a in ((150, 208, 3), (330, 212, -3), (226, 214, 2)): d.polygon([(x - 9, y), (x + 7, y - 3 + a), (x + 10, y + 3 + a), (x - 6, y + 6)], fill=c('b8a488'), outline=NOIR); d.line((x - 4, y + 1, x + 5, y + a), fill=c('6a5850'))
def image(t):
    im = decor(t); tresors(im, t)
    for x, q in zip(NX, FAMS): noble(im, t, x, 190, q)
    coffres(im, t); d = ImageDraw.Draw(im); r = random.Random(5)
    for _ in range(70): x, p, w = r.uniform(70, 410), r.random(), r.uniform(1, 5); f = (t / N + p) % 1; d.point((x + w * math.sin(TAU * f), 20 + 140 * f), fill=c('e8c070') if p < .5 else c('9a7850'))
    return cadre(im)
TEXTE = ("Les coffres furent vidés, mais l'Empire voulait davantage.", "Chaque famille dut alors sacrifier son bien le plus précieux."); T = 156
def une(f): return P.lu(image(f % N), f, T, TEXTE)
if __name__ == '__main__': P.filme('planche3', une, T) if sys.argv[1:2] == ['film'] else P.sortir('planche3', image, TEXTE)
