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
    import joyaux as TR
    for x, y, q, k in ((NX[0], 70, 'epee', 1.1), (NX[1], 74, 'coupe', 1.08), (NX[2], 72, 'boussole', 1.04)): TR.dessine(im, q, x, y, k, t)
    d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(((106, 38), (226, 54), (356, 58))):
        f = (t / N + i / 3) % 1
        if f < .22: r = round(11 * math.sin(math.pi * f / .22)); d.line((x - r, y, x + r, y), fill=o[5]); d.line((x, y - r, x, y + r), fill=o[5])
def noble(im, t, x, y, qui):             # de dos, tout près de nous, à contre-jour : la lumière de la niche borde la tête et les épaules
    F = P9.FAM[qui]; b = round(.8 * s_(t, 1, x)); S = [tuple(int(v * k) for v in F[0]) for k in (.55, .85)] + [tuple(int(v * .62) for v in F[1]), F[1]]; L = c('ffd88a'); M_ = c('c8843c'); a = Image.new('RGBA', (W, HI))
    def f(p, l):
        k = lambda *q: [(u, v + b) for u, v in q]
        if qui == 'ours':
            p(k((-44, 70), (-42, 18), (-38, -4), (-26, -16), (26, -16), (38, -4), (42, 18), (44, 70)), S[1]); p(k((-8, 70), (-10, 0), (10, 0), (8, 70)), S[2]); K = [c(z) for z in ('1e1318', '32201f', '4c3028', '74482f')]
            p(k((-45, 22), (-42, -4), (-30, -17), (-12, -23), (12, -23), (30, -17), (42, -4), (45, 22), (38, 15), (33, 27), (25, 17), (18, 30), (8, 19), (0, 33), (-8, 19), (-18, 30), (-25, 17), (-33, 27), (-38, 15)), K[1]); [p(k((u - 3, v), (u + 3, v - 1), (u + 1, v + 8)), K[2 if (u + v) % 3 else 3]) for u, v in ((-32, -6), (-20, -10), (-8, -8), (6, -10), (18, -8), (30, -6), (-26, 5), (-13, 4), (0, 6), (13, 4), (26, 5), (-36, 8), (36, 8))]
            p(k((-13, -14), (-15, -32), (-12, -43), (-5, -48), (5, -48), (12, -43), (15, -32), (13, -14), (5, -8), (-5, -8)), K[0]); [l(k((u, -44 + abs(u) * .5), (u * 1.1, -12)), K[2]) for u in (-9, -4, 2, 8)]; p(k((-15, -37), (-14, -41), (14, -41), (15, -37), (0, -34)), c('b87a30')); l(k((-13, -40), (13, -40)), L)
        if qui == 'renard':
            p(k((-32, 70), (-26, 24), (-24, 0), (-16, -12), (16, -12), (24, 0), (26, 24), (32, 70)), S[1]); p(k((-10, 70), (-7, 10), (7, 10), (10, 70)), S[2]); K = [c(z) for z in ('2c1418', '5c2a20', '96482a')]; p(k((-11, -10), (-12, -28), (-8, -35), (8, -35), (12, -28), (11, -10), (7, 22), (0, 30), (-7, 22)), K[0]); [l(k((u, -30), (u * 1.2, -4), (u * .5, 24)), K[1 + (u == 3)]) for u in (-7, -3, 3, 7)]
            p(k((-13, -28), (0, -76), (13, -28), (0, -24)), S[2]); p(k((0, -74), (13, -28), (4, -25)), S[3]); p(k((0, -76), (8, -52), (24, -22), (34 + 2 * s_(t, 1), 20), (28, 22), (16, -14), (4, -48)), S[3]); l(k((1, -74), (9, -50), (25, -20), (34 + 2 * s_(t, 1), 19)), M_); l(k((-13, -28), (0, -25), (13, -28)), c('e8b048'), 2)
        if qui == 'belette':
            p(k((-34, 70), (-30, 22), (-28, 0), (-18, -12), (18, -12), (28, 0), (30, 22), (34, 70)), S[1]); p(k((-9, 70), (-8, 6), (8, 6), (9, 70)), S[2]); p(k((-29, 4), (-24, -9), (-10, -18), (10, -18), (24, -9), (29, 4), (14, 0), (0, 9), (-14, 0)), c('6e665c')); [l(k((u, -8), (u + 1, -4)), c('2c2830')) for u in (-20, -11, -2, 8, 18)]; p(k((-9, -12), (-10, -30), (10, -30), (9, -12)), c('2a1a1c'))
            p(k((-28, -30), (-14, -35), (14, -35), (28, -30), (14, -26), (-14, -26)), S[2]); p(k((-13, -33), (-12, -46), (-5, -50), (6, -49), (13, -44), (13, -33), (0, -30)), S[3]); l(k((-13, -35), (0, -32), (13, -35)), c('e8b048'), 2); w = 2 * s_(t, 1, 2); p(k((10, -38), (20, -58), (36, -66), (48 + w, -56), (36, -52), (20, -40)), c('a8a094')); l(k((10, -38), (24, -55), (46 + w, -57)), c('f0e4cc'))
    f2 = ImageDraw.Draw(a); f(lambda z, h: f2.polygon([(x + u, y + v) for u, v in z], fill=h), lambda z, h, w=1: f2.line([(x + u, y + v) for u, v in z], fill=h, width=w)); A = np.array(a); m = A[..., 3] > 0; E = m & ~np.roll(m, 1, 0); E2 = m & np.roll(E, 1, 0); cx = np.abs(XX - x) < 40; A[E2 & cx, :3] = M_; A[E & (YY < y + 4)] = L + (255,); V = m & (~np.roll(m, 1, 1) | ~np.roll(m, -1, 1)) & (YY < y + 30); A[V & ~E] = M_ + (255,); im.paste(Image.fromarray(A), (0, 0), m_ := Image.fromarray((m * 255).astype(np.uint8)))
def coffres(im, t):
    def coffre(x, y, k, g, plein=0):       # renversé, le couvercle ouvert
        def f(p, l): q = lambda *z: [(a * g * k, b * k) for a, b in z]; p(q((-20, 0), (-24, -20), (4, -26), (8, -4)), BOIS[1]); p(q((4, -26), (24, -20), (26, 0), (8, -4)), NOIR); p(q((4, -26), (24, -20), (22, -17), (6, -22)), BOIS[3]); p(q((8, -4), (26, 0), (40, 4), (20, 6)), BOIS[2]); [l(q((a, -21 - a * -.05 - 1), (a + 4, -2)), o[2], 2) for a in (-16, -5)]; l(q((-24, -20), (4, -26)), BOIS[3], 2); l(q((4, -26), (8, -4)), o[3])
        piece(im, x, y, f)
    coffre(54, 194, 1.1, 1); coffre(196, 186, .8, -1); coffre(432, 196, 1.15, -1); coffre(306, 188, .85, 1); coffre(22, 218, 1.5, 1); coffre(452, 222, 1.5, -1); d = ImageDraw.Draw(im); r = random.Random(12)
    for _ in range(46): x, y = r.choice((r.gauss(98, 24), r.gauss(384, 26), r.gauss(240, 60))), r.uniform(196, 220); d.ellipse((x - 2, y - 1, x + 2, y + 1), fill=o[2]); d.line((x - 1, y - 1, x + 1, y - 1), fill=o[4])
    for x, y, a in ((150, 208, 3), (330, 212, -3), (226, 214, 2)): d.polygon([(x - 9, y), (x + 7, y - 3 + a), (x + 10, y + 3 + a), (x - 6, y + 6)], fill=c('b8a488'), outline=NOIR); d.line((x - 4, y + 1, x + 5, y + a), fill=c('6a5850'))
def lum(im, t):                          # l'or des niches descend en faisceaux jusqu'aux dalles
    A = np.array(im).astype(float)
    for x in NX: k = np.clip(1 - np.abs(XX - x) / (30 + (YY - 60) * .24), 0, 1) * np.clip(1 - (YY - 60) / 190, 0, 1) * (YY > 20); k = np.round(k * 5) / 5 * (.17 + .02 * s_(t, 1, x)); A = A * (1 - k[..., None]) + np.array((255, 206, 120)) * k[..., None]
    v = np.clip(1.12 - np.hypot((XX - 240) / 330, (YY - 90) / 190) ** 2 * .7, .45, 1); im.paste(Image.fromarray(np.clip(A * v[..., None], 0, 255).astype(np.uint8)))
def image(t):
    im = decor(t); tresors(im, t)
    coffres(im, t); lum(im, t)
    for x, q in zip(NX, FAMS): noble(im, t, x, 190 if q == 'renard' else 180, q)
    d = ImageDraw.Draw(im); r = random.Random(5)
    for _ in range(70): x, p, w = r.uniform(70, 410), r.random(), r.uniform(1, 5); f = (t / N + p) % 1; d.point((x + w * math.sin(TAU * f), 20 + 140 * f), fill=c('e8c070') if p < .5 else c('9a7850'))
    return cadre(im)
TEXTE = ("Le village eut beau vider ses coffres, l'Empire en voulait davantage,", "si bien que chaque famille dut donner ce qu'elle avait de plus précieux."); T = 156
def une(f): return P.lu(image(f % N), f, T, TEXTE)
if __name__ == '__main__': P.filme('planche3', une, T) if sys.argv[1:2] == ['film'] else P.sortir('planche3', image, TEXTE)
