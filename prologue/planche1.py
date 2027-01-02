"""Le prologue, planche 1 : le village. L'aube sur la vallée : le soleil se lève derrière les neiges, les toits s'allument autour de l'arbre géant ; au premier plan, à contre-jour, ceux qui partent faucher. python3 prologue/planche1.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import batiments as B, lumiere as LU, planche4 as P, planche9 as P9
from planche4 import W, HI, N, TAU, c, XX, YY, bruit, plages, peint
from planche7 import s_
from planche8 import piece
cadre = lambda im: (lambda o: (o.paste(im, (0, 0)), o)[1])(Image.new("RGB", (W, P.H), c("05060e")))
crans = LU.crans; LX, LY = 138, 74
CIEL = [c(x) for x in ('2c4a80', '44709c', '6c9cb4', 'a4c4bc', 'dcdcb0', 'f8e0a0', 'ffeebc', 'fffae0')]
ROCHE = [c(x) for x in ('34507c', '486c94', '6890ac', '94b4bc', 'ccd8c4', 'fbf2d0')]
PRE = [c(x) for x in ('12283c', '1c4048', '2c5c50', '4c7e50', '84a254', 'c0c464', 'f0e08c', 'fff4bc')]
TOIT = [c(x) for x in ('2a2038', '4c2c40', '7c3c44', 'b05c48', 'd88c54', 'f4c078', 'ffe8b0', 'fff8dc')]
TRONC = [c(x) for x in ('1c1c34', '342c40', '584044', '8c6048', 'c89058', 'f4cc80')]
NUIT = [c(x) for x in ('0a1428', '10203a', '1a3248', '8c9c60', 'f4dc88')]; BLE = [c(x) for x in ('1a2438', '3c3a40', '7c6040', 'bc8c40', 'ecc45c', 'fff0a8')]
@functools.lru_cache(None)
def decor():
    np.seterr(all='ignore'); im = Image.new('RGB', (W, HI)); n = bruit(11, 90, 22, 5); r = np.hypot((XX - LX) / 1.5, YY - LY); m = np.clip((n - .46) * 8, 0, 1); b = np.clip((n - np.roll(n, 3, 0)) * 28, -1.1, 1.6); peint(im, crans(6.9 - 6. * np.clip((r - 16) / 200, 0, 1) ** .62 + m * (.5 + b), 0, 7), CIEL); d = ImageDraw.Draw(im); d.ellipse((LX - 15, LY - 15, LX + 15, LY + 15), fill=c('fffdf0'))
    LU.montagnes(im, ((18, 42, 1.0), (62, 62, 1.1), (98, 84, 1.2), (176, 86, 1.1), (214, 66, 1.), (372, 58, 1.), (424, 32, 1.), (470, 52, .9)), ROCHE, LX, 5, 142, c('f0dca4'), .44)
    n, n2 = bruit(15, 50, 9, 4), bruit(19, 7, 5, 3); L = 124 - 5 * np.sin(XX / 58); d_ = np.hypot((XX - LX - 60) / 2.4, YY - 128); peint(im, crans(5.9 - d_ / 26 + (n - .5) * 3.4, 1, 7), PRE, YY >= L); d = ImageDraw.Draw(im); r = random.Random(4)
    for x, y, w, k in ((20, 138, 36, 0), (78, 133, 30, 1), (112, 146, 34, 0), (398, 138, 34, 1), (452, 146, 36, 0), (364, 131, 22, 0), (440, 130, 24, 1)):       # les champs
        Q = [(x - w, y + 5), (x - w * .5, y - 5), (x + w, y - 4), (x + w * .6, y + 6)]; d.polygon(Q, fill=(BLE[4], BLE[3])[k]); [d.line((x - w + q * 7 + 4, y + 5, x - w * .5 + q * 7, y - 4), fill=(BLE[3], BLE[2])[k]) for q in range(int(w * 1.5 / 7))]; d.line(Q[:2] + Q[1:3], fill=BLE[5]); d.line([Q[0], Q[3], Q[2]], fill=PRE[2], width=2)
    for _ in range(86): x, y = r.randrange(W), r.uniform(126, 152); (abs(x - 262) > 104) and (d.ellipse((x - 4, y - 6, x + 4, y + 1), fill=PRE[1]), d.ellipse((x - 4, y - 6, x + 2, y - 2), fill=PRE[3]), d.line((x - 2, y - 6, x + 1, y - 6), fill=PRE[6]))
    L = 168 - 30 * np.exp(-((XX - 262) / 112) ** 2) + 2 * np.sin(XX / 17); q = np.abs(XX - 246 - 16 * np.sin((YY - 150) / 15)) / (9 + (YY - 150) * .5); peint(im, crans(4.5 + (bruit(16, 30, 8, 4) - .5) * 3.6 - (XX - 200) / 130 - (YY - L) / 26 + (YY - L < 2) * 1.6, 1, 7), PRE, YY >= L); peint(im, crans(5.6 - q * .8 + (n - .5) * 2, 3, 6), TOIT, (YY > 166) & (q < 1))
    # l'arbre géant
    m = Image.new('1', (W, HI)); ImageDraw.Draw(m).polygon([(206, 152), (230, 141), (240, 118), (238, 90), (216, 62), (230, 60), (250, 76), (256, 46), (272, 46), (276, 76), (288, 70), (296, 76), (288, 92), (286, 118), (296, 140), (320, 152), (286, 147), (264, 152), (238, 147)], fill=1); m = np.array(m); peint(im, crans(2.1 - (XX - 254) / 14 + (bruit(17, 4, 30, 4) - .5) * 4.2 - np.clip(86 - YY, 0, 30) / 18, 0, 5), TRONC, m)
    LU.feuillage(im, ((262, 30, 74, 40), (182, 54, 46, 26), (340, 56, 48, 26), (216, 28, 52, 30), (310, 28, 54, 30), (160, 70, 26, 13), (364, 72, 28, 13), (262, 66, 38, 15)), PRE, LX - 20, LY - 60, bruit(18, 20, 15, 4), n2, 2.7, PRE[7], 3.4); return im
def banniere(im, t, x, y, qui):
    d = ImageDraw.Draw(im); F = P9.FAM[qui]; d.line((x, y, x, y - 26), fill=TRONC[0], width=2); w = [1.4 * s_(t, 2, j * .8 + x) * j / 4 for j in range(5)]; H = [(x + 1 + j * 4, y - 26 + w[j]) for j in range(5)]; d.polygon(H + [(x + 13, y - 20 + w[3])] + [(a, b + 12) for a, b in H[::-1]], fill=F[1]); d.polygon(H[:2] + [(a, b + 12) for a, b in H[:2][::-1]], fill=F[2]); d.line(H, fill=c('ffe8b0'))
def village(im, t):
    def m(x, y, w, k, g, lo=.6, hi=6.4, coul='rouge', clo=0): LU.pose(im, LU.gamme(B.clocher(18, 62, 30, 'bleu', 'lampe') if clo else B.petite(w, coul, k, g, 'lampe'), TOIT, lo, hi, LX, c('fff4cc'), x, (c('ffd870'), c('fff0a8'), c('fffbe0'))), x, y)
    for q in ((186, 150, 28, 'long', 2, 2., 7.), (214, 147, 26, 'pignon', 3, 2., 7.), (318, 148, 28, 'long', 4, 1.8, 6.6), (376, 156, 30, 'pignon', 7, 1.6, 6.4)): m(*q)
    m(346, 158, 0, '', 0, 1.2, 6.6, clo=1); banniere(im, t, 196, 138, 'renard'); banniere(im, t, 240, 146, 'ours'); banniere(im, t, 312, 142, 'belette')
    for q in ((160, 163, 32, 'pignon', 5), (196, 163, 38, 'long', 6), (322, 163, 38, 'pignon', 1), (398, 169, 32, 'long', 8), (364, 173, 36, 'pignon', 9), (132, 174, 32, 'long', 11), (172, 177, 36, 'pignon', 13), (286, 169, 32, 'long', 14), (326, 180, 38, 'long', 10), (240, 174, 46, 'pignon', 12)): m(*q)
    d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(((205, 136), (171, 146), (376, 150), (297, 148), (142, 152))):              # les fumées, prises par le soleil
        for j in range(7): f = ((t / N + j / 7 + i * .13) % 1); r = 1 + 3.4 * f; X = x + 12 * f + 2 * math.sin(TAU * f + i); (f < .9) and (d.ellipse((X - r, y - 34 * f - r, X + r, y - 34 * f + r), fill=c('a8b8b0')), d.ellipse((X - r, y - 34 * f - r, X + r * .3, y - 34 * f + r * .4), fill=c('fbeec4')))
def faucheur(im, t, x, y, k, i, g=1):      # de dos, sur la colline : un trait de soleil les détache
    b = .8 * s_(t, 1, i)
    def f(p, l):
        q = lambda *z: [(a * k * g, e * k + (b if e < -20 else 0)) for a, e in z]; C, D = NUIT[1], NUIT[2]
        if i == 0: l(q((10, 2), (22, -74)), D, 2); p(q((22, -74), (2, -80), (-18, -72), (-28, -60), (-14, -70), (4, -74), (21, -70)), c('5c7480'))
        if i == 1: l(q((-13, 2), (-15, -68)), D, 2); [l(q((-15 + a, -64), (-15 + a, -78)), D) for a in (-4, 0, 4)]; l(q((-20, -64), (-10, -64)), D)
        if i == 2: p(q((-16, -14), (-15, -44), (-2, -48), (2, -16)), c('3a3038')); [l(q((-15, a), (1, a - 1)), c('5c4838')) for a in (-20, -28, -36)]; [l(q((a, -46), (a - 2, -60)), BLE[3]) for a in range(-14, 1, 3)]
        p(q((-8, 2), (-7, -22), (-1, -22), (-1, 2)), C); p(q((1, 2), (1, -22), (7, -22), (9, 2)), C); p(q((-11, -14), (-9, -40), (-6, -48), (6, -48), (10, -40), (12, -14)), D); p(q((1, -14), (2, -46), (6, -48), (10, -40), (12, -14)), C); l(q((-10, -26), (11, -26)), NUIT[0], 2)
        if i == 0: p(q((8, -46), (16, -36), (18, -28), (13, -28), (6, -36)), D)
        if i == 1: p(q((-8, -46), (-17, -40), (-16, -32), (-10, -36)), D)
        p(q((-5, -46), (-6, -55), (-3, -60), (4, -60), (6, -55), (5, -46)), c('3c2c34'))
        if i != 2: p(q((-15, -55), (-6, -58), (-5, -66), (5, -66), (7, -58), (16, -55), (0, -51)), c('4c4440')); l(q((-5, -59), (6, -59)), NUIT[0])
        else: p(q((-7, -46), (-7, -58), (0, -64), (7, -58), (7, -46)), c('445468'))
    LU.contrejour(im, lambda a: trait(a, x, y, f), LX + (900 if x < LX else -900) * 0, 1., c('ffe49c'))
def trait(a, x, y, f): d = ImageDraw.Draw(a); f(lambda z, h: d.polygon([(x + u, y + v) for u, v in z], fill=h), lambda z, h, w=1: d.line([(x + u, y + v) for u, v in z], fill=h, width=w))
def devant(im, t):
    L = 200 + 15 * np.cos((XX - 246) / 84) - 12 * np.exp(-((XX - 70) / 60) ** 2); peint(im, crans(1.6 + (bruit(20, 26, 7, 4) - .5) * 2.4 - (YY - L) / 12 + (YY - L < 1.5) * 4, 0, 4), NUIT, YY >= L)
    for x, y, k, i, g in ((54, 201, .92, 0, 1), (88, 199, .84, 2, 1), (112, 203, .56, 1, 1)): faucheur(im, t, x, y, k, i, g)
    d = ImageDraw.Draw(im); r = random.Random(6)
    for i in range(1100):                # le blé au premier plan, à contre-jour : les épis prennent l'or
        x = r.uniform(-4, W); e = min(x, W - x)
        if e > 190: continue
        h = 30 + r.uniform(-8, 8) - e * .11; y = 228 + r.uniform(0, 14) - (190 - e) * .02; w = 3.2 * s_(t, 1, x / 30) + 1.2 * s_(t, 3, x / 9); k = r.choice((0, 0, 1, 2)); z = r.random(); d.line((x, y, x + w, y - h), fill=BLE[k]); d.line((x + w, y - h, x + w * 1.3 + 1, y - h - 6), fill=BLE[k + 1 + (z > .5) + (z > .86)], width=2)
def image(t):
    im = decor().copy(); LU.rayons(im, LX, LY, c('fff0b8'), .17, 9, 1. + .3 * s_(t, 1), 300); village(im, t); devant(im, t); d = ImageDraw.Draw(im)
    for i in range(7): x, y, e = 60 + i * 15 + 10 * s_(t, 1, i), 30 + (i * 17) % 26, 2 * s_(t, 4, i); d.line((x - 4, y - e, x, y, x + 4, y - e), fill=c('2c4468'))
    r = random.Random(5)
    for _ in range(50): x, p, w = r.uniform(0, W), r.random(), r.uniform(3, 9); f = (t / N + p) % 1; d.point((x + w * math.sin(TAU * f + p * 9), 214 - 90 * f), fill=c('ffeeb0'))
    return cadre(im)
TEXTE = ("Il y a bien longtemps, sur une île loin de tout, trois familles nobles veillaient", "sur un village si prospère que sa renommée finit par traverser la mer."); T = 144
def une(f): return P.lu(image(f % N), f, T, TEXTE)
if __name__ == '__main__': P.filme('planche1', une, T) if sys.argv[1:2] == ['film'] else P.sortir('planche1', image, TEXTE)
