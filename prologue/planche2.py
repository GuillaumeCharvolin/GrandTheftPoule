"""Le prologue, planche 2 : le tribut. Le messager de l'Empire, de dos ; l'ombre d'une voile au paon couvre le village et ses trois familles. python3 prologue/planche2.py image|film"""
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
import planche1 as P1
MUR = [c(x) for x in ('5a4a58', '7c665e', 'a48a70', 'cfb48a', 'f2dcac')]; PAVE = [c(x) for x in ('4e4654', '6c6062', '938272', 'bba686', 'e6d2a4')]; NOIR = c('0e0b16')
@functools.lru_cache(None)
def decor():
    im = Image.new('RGB', (W, HI)); n = bruit(21, 80, 22, 5); peint(im, crans(1.2 + YY / 34 + np.clip((n - .5) * 9, 0, 1) * 1.8, 0, 6), P1.CIEL)
    n, n2 = bruit(18, 20, 15, 4), bruit(19, 7, 5, 3); q = np.hypot((XX - 196) / 92, (YY - 40) / 62) + (n - .5) * .4 + (n2 - .5) * .2; m = Image.new('1', (W, HI)); ImageDraw.Draw(m).polygon([(160, 176), (176, 140), (172, 70), (224, 70), (218, 140), (236, 176)], fill=1); peint(im, crans(2 - (XX - 192) / 16 + (bruit(17, 4, 30, 4) - .5) * 4, 0, 4), P1.TRONC, np.array(m)); peint(im, crans(2.6 - (XX - 196) / 92 - (YY - 40) / 40 + (n2 - .5) * 3.4, 0, 5), P1.FEU, q < 1)
    d = ImageDraw.Draw(im)
    for q in ((20, 172, 30, 40, P1.O), (92, 170, 26, 32, P1.V_), (146, 170, 18, 24, P1.O), (252, 172, 20, 28, P1.O)): P1.maison(d, *q)
    # la halle des trois familles, à droite
    peint(im, crans(2.8 + (bruit(22, 22, 7, 3) - .5) * 3.4 - (YY < 30) + np.where((YY % 13 < 1) | ((XX + (YY // 13 % 2) * 11) % 23 < 1), -1.3, 0), 0, 4), MUR, (XX >= 292) & (YY < 187)); d = ImageDraw.Draw(im); d.line((291, 0, 291, 187), fill=NOIR); d.polygon([(330, 186), (330, 82), (346, 52), (376, 38), (406, 52), (422, 82), (422, 186)], fill=c('2a2030'), outline=NOIR); d.line([(328, 186), (328, 82), (344, 50), (376, 35), (408, 50), (424, 82), (424, 186)], fill=MUR[4], width=2)
    for x, q in ((310, 'ours'), (440, 'belette'), (466, 'renard')): F = P9.FAM[q]; d.polygon([(x - 9, 34), (x + 9, 34), (x + 9, 108), (x, 118), (x - 9, 108)], fill=F[1], outline=NOIR); d.rectangle((x - 8, 35, x - 3, 108), fill=F[2]); d.line((x - 12, 33, x + 12, 33), fill=c('f4c850'), width=2); emblemes.pose(im, x, 54, q)
    n = bruit(23, 34, 5, 4); v = 3 + (n - .5) * 3; L = 168 + (YY * 0); pr = (YY - 160) / 9; v = np.where(((YY - 168) ** 1.0 % 11 < 1) | (((XX - 240) / np.maximum(pr, .5) + (YY - 168) // 11 % 2 * 6) % 12 < .8), v - 1.2, v); peint(im, crans(v, 0, 4), PAVE, (YY >= L) & (XX < 292) | (YY >= 206))
    for i, (x, y) in enumerate(((284, 186), (272, 195), (260, 204))): d.rectangle((x, y, W, y + 9), fill=MUR[2 - i % 2]); d.line((x, y, W, y), fill=MUR[4]); d.line((x, y + 9, W, y + 9), fill=NOIR); d.line((x, y, x, y + 9), fill=NOIR)
    return im
def messager(im, t):                     # de dos, immense : la cape au paon d'or, le rouleau levé
    w = 2.2 * s_(t, 1); w2 = 1.6 * s_(t, 2, 1); C = [c(x) for x in ('30101f', '5a1a2c', '8c2a36', 'c04a44')]; o = [c(x) for x in ('9a5a1e', 'e0a030', 'f7cf58', '1f6a70', 'fff0b0')]
    def f(p, l):
        p([(20, -118), (34, -122), (58, -150), (52, -158), (28, -134)], C[2]); l([(32, -132), (52, -156)], C[3], 2); p([(51, -160), (58, -150), (64, -154), (62, -163), (56, -166)], c('d79a68')); p([(50, -182), (58, -184), (66, -142), (58, -140)], c('f0dcae')); p([(60, -170), (63, -171), (66, -142), (62, -141)], c('b89a74')); [l([(52 + j * .8, -176 + j * 6), (60 + j * .8, -178 + j * 6)], c('8a6a50')) for j in range(6)]; p([(54, -150), (59, -152), (61, -145), (56, -143)], c('b02c38'))
        p([(-26, -118), (-12, -128), (12, -128), (26, -118), (34 + w * .4, -60), (46 + w, 20), (-48 + w, 20), (-36 + w * .4, -60)], C[1]); p([(-26, -118), (-12, -128), (-4, -128), (-14, -60), (-20 + w, 20), (-48 + w, 20), (-36 + w * .4, -60)], C[2]); p([(14, -126), (26, -118), (34 + w * .4, -60), (46 + w, 20), (28 + w, 20), (20, -60)], C[0]); [l([(a, -112), (a * 1.5 + w * .6, 20)], C[0]) for a in (-17, 5, 13)]; l([(-26, -118), (-36 + w * .4, -60), (-48 + w, 20)], C[3], 2)
        l([(-26, -117), (-12, -126), (12, -126), (26, -117)], o[1], 2); p([(-12, -122), (-13, -138), (13, -138), (12, -122)], c('4a2c26')); p([(-13, -136), (-14, -146), (14, -146), (13, -134)], c('6a4030'))
        p([(-30, -144), (-14, -150), (-13, -164), (12, -166), (15, -150), (31, -146), (14, -141), (-12, -140)], c('241828')); p([(-30, -144), (-14, -150), (-13, -164), (-6, -165), (-6, -147), (-14, -143)], c('46304a')); l([(-14, -151), (15, -151)], o[1], 2)
        for j, (a, b) in enumerate(((-34, -186), (-24, -196), (-10, -200))): e = w2 * (j + 1) * .5; l([(-8, -160), (a * .6, b * .92), (a + e, b)], o[0], 2); p([(a + e - 5, b), (a + e, b - 7), (a + e + 5, b), (a + e, b + 6)], o[1]); p([(a + e - 2, b), (a + e, b - 3), (a + e + 2, b), (a + e, b + 3)], c('1f7a80'))
    piece(im, 96, 214, f); P9.paon(ImageDraw.Draw(im), 97, 150, 23, o)
def roue(d, x, y, r):                    # l'emblème, réduit à son ombre
    for q in range(9):
        a = math.pi * (.02 + .12 * q); ca, sa = math.cos(a), math.sin(a); X, Y = x + r * ca, y + 10 - r * sa; w = r * .12
        d.polygon([(x - 6, y + 30), (x + 6, y + 30), (X + sa * w, Y + ca * w), (X - sa * w, Y - ca * w)], fill=2); d.ellipse((X - w * 1.2, Y - w * 1.2, X + w * 1.2, Y + w * 1.2), fill=2)
    for q in range(9): a = math.pi * (.02 + .12 * q); X, Y = x + r * math.cos(a), y + 10 - r * math.sin(a); d.ellipse((X - 6, Y - 6, X + 6, Y + 6), fill=1); d.ellipse((X - 3, Y - 3, X + 3, Y + 3), fill=2)
    k = lambda *z: [(x + a, y + b) for a, b in z]; d.polygon(k((-26, 40), (-24, 6), (-11, -14), (-10, -40), (0, -52), (10, -42), (24, -34), (10, -30), (11, -14), (24, 6), (26, 40), (0, 62)), fill=2); d.line(k((-27, 34), (-25, 6), (-12, -14), (-11, -40), (0, -53), (11, -42), (25, -34), (11, -29), (12, -14), (25, 6), (27, 34)), fill=1, width=2)
def image(t, u=1.):
    im = decor().copy(); r = random.Random(3)
    for i in range(13): P9.paysan(im, t, 172 + i * 9 + r.randrange(4) - (i % 3) * 3, 192 + (i % 3) * 8, i + 2)
    for f in (P8.belette, P8.renard, P8.ours): f(im, t)
    # l'ombre de la voile, qui avance
    m = Image.new('L', (W, HI)); d = ImageDraw.Draw(m); X = 262 + (1 - u) * 420 + 3 * s_(t, 1); d.polygon([(X - 118, -4), (X + 128, -4), (X + 176, 150), (X + 190, 224), (X + 90, 212), (X, 220), (X - 90, 212), (X - 186, 224), (X - 166, 150)], fill=1); roue(ImageDraw.Draw(m), X, 128, 104); M = np.array(m); A = np.array(im).astype(float)
    A[M == 1] = A[M == 1] * np.array((.64, .62, .76)); A[M == 2] = A[M == 2] * np.array((.32, .30, .46)); im = Image.fromarray(A.astype(np.uint8)); messager(im, t); return cadre(im)
TEXTE = ("Ce village devint si riche que la nouvelle traversa la mer. L'Empire,", "dont l'emblème était un paon, exigea un tribut."); T = 140
def une(f): u = min(1, max(0, (f - 22) / 40)); return P.lu(image(f % N, u * u * (3 - 2 * u)), f, T, TEXTE)
if __name__ == '__main__': P.filme('planche2', une, T) if sys.argv[1:2] == ['film'] else P.sortir('planche2', image, TEXTE)
