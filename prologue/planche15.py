"""Le prologue, planche 15 : le présent, l'île du jeu. Le plein jour ; le joueur seul dans sa barque, de dos, la voile gonflée, l'île à l'horizon. Pas de texte ; puis le titre. python3 prologue/planche15.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P, planche8 as P8, planche9 as P9
from planche4 import W, HI, N, TAU, c, XX, YY, bruit, plages, peint
from planche7 import s_
from planche8 import piece
cadre = lambda im: (lambda o: (o.paste(im, (0, 0)), o)[1])(Image.new("RGB", (W, P.H), c("05060e")))
crans = lambda v, a, b: plages(np.clip(np.round(v), a, b).astype(int), 1)
CIEL = [c(x) for x in ('1f74c0', '3a92d4', '62b0e2', '94d0ec', 'c8ecf0', 'f2fbec', 'ffffff')]; MER = [c(x) for x in ('0c4a80', '12629a', '1c80b0', '34a2c0', '6cc8cc', 'b4ecdc', 'fbfff4')]; NOIR = c('101426'); VOILE = [c(x) for x in ('a8906c', 'd4bc90', 'f2e2b8', 'fffbe4')]; BOIS = [c(x) for x in ('2c1a20', '5a3428', '8c5832', 'c08a48', 'ecc27c')]; HZ = 140
@functools.lru_cache(None)
def ciel():
    im = Image.new('RGB', (W, HI)); v = .2 + YY / 30; n, n2 = bruit(151, 70, 26, 5), bruit(152, 18, 12, 4); m = np.clip((n - .5 + (YY - 60) / 420) * 9, 0, 1); d_ = np.clip((np.roll(n, (4, -3), (0, 1)) - n) * 26, -1.4, 1.4); peint(im, crans(np.where(m > .35, 5 + d_ + (n2 - .5) * 1.6, v), 0, 6), CIEL)
    # l'île du jeu (art/plan/ile.png), vue du sud : le phare et le port à l'ouest, les neiges et la salle du trône au nord, l'arbre géant au milieu, la forêt noire devant, les champs puis le château des plaines à l'est, la plage d'arrivée
    nn = bruit(154, 6, 20, 4); n1 = bruit(153, 12, 16, 4); H_ = np.max([h - np.abs(XX - x) * s for x, h, s in ((286, 42, 1.1), (262, 34, 1.), (312, 36, .9), (240, 24, .8), (338, 24, .7), (364, 12, .5))], 0); H = 134 - H_ - (n1 - .5) * 8
    peint(im, crans(1.6 + (nn - .5) * 5 + (YY < 112 + (n1 - .5) * 22) * 2.4, 0, 4), [c(x) for x in ('5a86b0', '7ca4c4', 'a4c4d4', 'eef4ee', 'ffffff')], (YY >= H) & (YY < 136) & (XX > 218) & (XX < 380)); d = ImageDraw.Draw(im)
    d.rectangle((279, 112, 293, 119), fill=c('f0ece0')); [d.line((x, 113, x, 119), fill=c('8ca0b4')) for x in (281, 284, 288, 291)]; d.polygon([(276, 112), (286, 106), (296, 112)], fill=c('c8443c'))
    L = 130 - 3 * np.sin((XX - 206) / 226 * math.pi) - (nn - .5) * 4; b = (XX > 204) & (XX < 434); peint(im, crans(2.3 + (nn - .5) * 4 - (YY - L) / 9, 0, 4), [c(x) for x in ('2a6e64', '3e8c60', '62ac5c', '98cc60', 'd4e87c')], b & (YY >= L) & (YY < HZ - 1)); d = ImageDraw.Draw(im)
    for x, w in ((376, 9), (396, 8)): d.polygon([(x - w, 134), (x - w + 4, 129), (x + w, 129), (x + w - 3, 134)], fill=c('f0c050')); d.line((x - w + 2, 131, x + w - 2, 131), fill=c('c8902c'))
    for x in range(252, 312, 5): d.polygon([(x - 4, 138), (x, 127 + x * 7 % 4), (x + 4, 138)], fill=c('1c4a44')); d.line((x + 1, 130 + x * 7 % 4, x + 3, 136), fill=c('2f6a54'))
    d.polygon([(326, 134), (330, 128), (330, 116), (340, 116), (340, 128), (344, 134)], fill=c('7a5a44')); [d.ellipse((x - r * 1.35, y - r, x + r * 1.35, y + r), fill=c(h)) for x, y, r, h in ((335, 106, 13, '2a6e4c'), (319, 111, 8, '2a6e4c'), (351, 111, 8, '2a6e4c'), (333, 102, 10, '4c9a50'), (317, 109, 5, '4c9a50'), (347, 109, 6, '4c9a50'), (329, 98, 5, '8cc85c'), (343, 105, 4, '8cc85c'))]
    for x, h in ((222, '8262aa'), (230, '6a4e9c'), (239, '8262aa')): d.line((x, 122, x, 138), fill=c('5a4038')); d.polygon([(x - 4, 124), (x + 4, 124), (x + 4, 132), (x - 4, 132)], fill=c(h))       # les voiles du port
    d.line((218, 137, 246, 137), fill=c('7a5438'), width=2); d.rectangle((207, 118, 211, 138), fill=c('fbf6e8')); d.rectangle((207, 124, 211, 128), fill=c('d8483c')); d.rectangle((206, 114, 212, 118), fill=c('f8d458'))
    for x in (384, 406, 415): d.rectangle((x - 3, 131, x + 3, 135), fill=c('f4e6c4')); d.polygon([(x - 4, 131), (x, 127), (x + 4, 131)], fill=c('3f8a4a'))
    d.line((312, HZ - 1, 432, HZ - 1), fill=c('f6e4a8'), width=3); d.line((206, HZ - 1, 312, HZ - 1), fill=c('b8a888'))
    d.polygon([(438, 140), (440, 131), (474, 131), (477, 140)], fill=c('8ca0a8')); d.line((440, 131, 474, 131), fill=c('78b858'), width=2); d.line((430, 133, 441, 132), fill=c('8a5a38'), width=2); d.rectangle((447, 119, 467, 130), fill=c('e4dcc8')); d.rectangle((460, 120, 467, 130), fill=c('b8b4a8')); d.rectangle((455, 124, 459, 130), fill=c('5a4038'))      # la place forte du roi, sur son îlot
    for x in (446, 468): d.rectangle((x - 3, 114, x + 3, 130), fill=c('f0e8d4')); d.line((x + 3, 114, x + 3, 130), fill=c('a8a8a0')); d.polygon([(x - 5, 114), (x, 105), (x + 5, 114)], fill=c('3f8a4a'))
    return im
def mer(im, t):
    n, n2 = bruit(155, 40, 5, 4), bruit(156, 64, 8, 3); pr = (YY - HZ) / (HI - HZ); a = TAU * t / N; v = 4 - pr * 2.7 + (n - .5) * 4 + 1. * np.sin(n2 * 17 + YY / 5 - a * 2 + XX / 40) + np.clip(1.6 - np.abs(XX - 334) / (18 + 60 * pr), 0, 1.2) * .7; peint(im, crans(v, 0, 6), MER, YY >= HZ); d = ImageDraw.Draw(im); d.line((0, HZ, W, HZ), fill=MER[5]); r = random.Random(3)
    for i in range(44): x, y, p = r.uniform(0, W), HZ + 3 + (HI - HZ) * r.random() ** 1.5, r.random(); f = (t / N * 2 + p) % 1; w = 1 + (y - HZ) / 14; (f < .4) and d.line((x - w, y, x + w, y), fill=MER[6])
def barque(im, t):
    b = 2.4 * s_(t, 1); g = 3 * s_(t, 1, 1.1); X, Y = 104, 196 + round(b); d = ImageDraw.Draw(im); m = Image.new('L', (W, HI)); ImageDraw.Draw(m).polygon([(X - 46, Y + 10), (X + 50, Y + 10), (X + 74, 240), (X - 66, 240)], fill=1); A = np.array(im); M = np.array(m) > 0; A[M] = (A[M] * .62).astype(np.uint8); im.paste(Image.fromarray(A)); d = ImageDraw.Draw(im)
    for s in (-1, 1):                    # le sillage
        for j in range(5): q = ((t / N * 2 + j / 5) % 1); d.line([(X + s * (34 + 44 * q + 3 * u), Y + 6 + 34 * q + u) for u in range(0, 9)], fill=MER[6] if q < .5 else MER[5], width=2)
    def f(p, l):
        # le mât et la voile, gonflée vers l'île
        l([(4, -8), (4, -186)], BOIS[0], 5); l([(3, -8), (3, -186)], BOIS[3], 2); p([(4, -178), (56 + g * .4, -164), (92 + g, -128), (98 + g, -84), (84 + g * .5, -52), (6, -44)], VOILE[2]); p([(4, -178), (30, -171), (40, -128), (36, -80), (26, -46), (6, -44)], VOILE[1]); p([(56 + g * .4, -164), (92 + g, -128), (98 + g, -84), (84 + g * .5, -52), (66 + g * .5, -50), (80 + g, -86), (76 + g, -128)], VOILE[3]); [l([(5, y), (50, y + 5), (94 + g - abs(y + 105) * .25, y + 14)], VOILE[0]) for y in (-148, -114, -80)]
        p([(48, -112), (66, -109), (67, -92), (50, -94)], c('c89858')); [l([(48 + j * 5, -113 + j), (49 + j * 5, -109 + j)], c('7a5430')) for j in range(4)]; l([(-2, -44), (90 + g * .5, -51)], BOIS[1], 4); l([(-2, -46), (90 + g * .5, -53)], BOIS[3], 1); l([(88 + g * .5, -50), (40, -4)], c('e0cc9c')); l([(4, -184), (-34, -6)], c('d8c494')); w = 2.4 * s_(t, 3); p([(4, -192), (28, -188 + w), (22, -184 + w), (30, -179 - w), (4, -180)], c('e0483c')); p([(4, -192), (28, -188 + w), (24, -186 + w), (4, -187)], c('ff8460'))
        # la coque, vue de l'arrière : l'étrave au loin
        p([(-40, -8), (-24, -26), (-6, -36), (2, -39), (10, -36), (30, -26), (46, -8), (40, 0), (-34, 0)], BOIS[0]); p([(-32, -8), (-20, -22), (-4, -31), (2, -33), (8, -31), (25, -22), (38, -8)], BOIS[1]); [l([(-30 + j * 6, -9 - j * 7), (36 - j * 6, -9 - j * 7)], BOIS[2], 3) for j in range(3)]
        p([(-42, -9), (48, -9), (44, 12), (32, 26), (-26, 26), (-38, 12)], BOIS[2]); p([(20, -9), (48, -9), (44, 12), (32, 26), (14, 26)], BOIS[1]); p([(-42, -9), (-20, -9), (-22, 26), (-26, 26), (-38, 12)], BOIS[3]); [l([(-40 + j * 5, 1 + j * 9), (46 - j * 5, 1 + j * 9)], BOIS[0]) for j in range(3)]; l([(-42, -10), (48, -10)], BOIS[4], 3); p([(-12, 5), (6, 5), (6, 15), (-12, 15)], c('d8a460')); l([(-10, 7), (-10, 8)], NOIR); l([(4, 13), (4, 14)], NOIR)
        p([(28, -13), (34, -14), (52, 30), (46, 32)], BOIS[2]); l([(29, -13), (48, 30)], BOIS[4])
    piece(im, X, Y, f)
    def joueur(p, l):                    # debout, une main au mât, le pied sur le banc : il regarde l'île
        w = 2.6 * s_(t, 2); v = 1.8 * s_(t, 3, 1); T = [c(x) for x in ('1c3a4c', '2c6070', '4c94a0')]
        p([(-9, 0), (-8, -24), (-1, -24), (-2, 0)], c('4a3430')); p([(1, 0), (0, -24), (8, -24), (12, -12), (9, 0)], c('35262a')); p([(-11, 2), (-10, -6), (-1, -6), (-1, 2)], c('6a4630')); p([(1, 2), (2, -6), (11, -6), (12, 2)], c('54362a'))
        p([(7, -52), (12, -54), (24, -66), (22, -71), (6, -58)], T[1]); p([(21, -66), (25, -72), (29, -70), (26, -64)], c('d79a68')); p([(-12, -22), (-11, -46), (-7, -56), (7, -56), (11, -46), (12, -22)], T[1]); p([(-12, -22), (-11, -46), (-7, -56), (-2, -56), (-4, -40), (-4, -22)], T[2]); p([(6, -22), (6, -54), (11, -46), (12, -22)], T[0]); l([(-12, -26), (12, -26)], c('6a4028'), 3); p([(-2, -28), (2, -28), (2, -24), (-2, -24)], c('f0c050')); l([(-10, -52), (10, -30)], c('8a5a34'), 2); p([(5, -34), (15, -36), (17, -22), (7, -20)], c('a8743c')); l([(5, -31), (16, -32)], c('6a4028'))
        p([(-11, -50), (-7, -53), (-12, -36), (-15, -26), (-19, -28), (-16, -40)], T[2]); p([(-19, -29), (-14, -27), (-15, -22), (-20, -24)], c('d79a68'))
        p([(-7, -57), (-8, -66), (-5, -73), (5, -73), (8, -66), (7, -57)], c('6a3c24')); p([(-7, -57), (-8, -66), (-5, -73), (-1, -73), (-3, -58)], c('9c6034')); p([(-5, -72), (-9 - w * .3, -76), (-2, -76), (2, -79), (5, -75), (9, -73), (6, -70)], c('7c4a2a')); p([(-9, -52), (-8, -59), (8, -59), (9, -52), (0, -50)], c('d8483c')); p([(-8, -58), (-22, -60 + w), (-36, -54 - w), (-46, -58 + v), (-42, -50 + v), (-32, -47 - w), (-20, -52 + w), (-8, -52)], c('d8483c')); p([(-8, -58), (-22, -60 + w), (-36, -54 - w), (-46, -58 + v), (-34, -51 - w), (-20, -56 + w)], c('ff7a58'))
    piece(im, X - 18, Y - 18, joueur)
def image(t, titre=0., sous=1.):
    im = ciel().copy(); mer(im, t); barque(im, t); d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(((66, 52), (92, 40), (112, 62), (396, 54), (420, 40), (442, 66))):        # les mouettes
        x += 16 * s_(t, 1, i); y += 4 * s_(t, 1, i + 1); e = 4 * s_(t, 3, i); d.line((x - 8, y - e, x - 3, y - 2, x, y), fill=c('ffffff'), width=2); d.line((x, y, x + 3, y - 2, x + 8, y - e), fill=c('d4e4ec'), width=2)
    out = cadre(im)
    if titre > 0: a = nom(); m = a.getchannel('A').point(lambda v: int(v * round(titre * 5) / 5)); out.paste(a, (334 - a.width // 2, 12), m)
    if titre > 0 and sous > 0: a = sous_titre(); m = a.getchannel('A').point(lambda v: int(v * round(sous * 5) / 5)); out.paste(a, (334 - a.width // 2, 69), m)
    return out
@functools.lru_cache(None)
def sous_titre():
    sys.path.insert(0, os.path.join(P.ICI, '..', 'scripts', 'dessin')); import lettres
    L = "Rien n'est écrit"; k = 2; w = lettres.largeur(L); a = Image.new('RGBA', (w + 4, 18)); lettres.ecrit(a, 2, 3, L, (255, 255, 255, 255)); m = np.array(a.resize((a.width * k, a.height * k), 0))[..., 3] > 0; e = np.zeros_like(m)
    for x in range(-2, 3):
        for y in range(-2, 4): e |= np.roll(m, (y, x), (0, 1))
    R = np.zeros((*m.shape, 4), np.uint8); R[e] = (*NOIR, 255); R[m] = (*c('fffbe2'), 255); return Image.fromarray(R)
@functools.lru_cache(None)
def nom():                               # le nom du jeu et de l'île (décidé, 1/1/2027)
    sys.path.insert(0, os.path.join(P.ICI, '..', 'scripts', 'dessin')); import lettres
    L = 'Belle-Plume'; k = 5; w = lettres.largeur(L); a = Image.new('RGBA', (w + 4, 18)); lettres.ecrit(a, 2, 3, L, (255, 255, 255, 255)); m = np.array(a.resize((a.width * k, a.height * k), 0))[..., 3] > 0; R = np.zeros((*m.shape, 4), np.uint8); e = np.zeros_like(m)
    for x in range(-3, 4):
        for y in range(-3, 6): e |= np.roll(m, (y, x), (0, 1))
    R[e] = (*NOIR, 255); s = np.roll(m, 3, 0); R[s] = (*c('9c5418'), 255); ys = np.nonzero(m.any(1))[0]; q = (np.arange(m.shape[0]) - ys[0]) / (ys[-1] - ys[0]); T = np.array([c('fffbe2'), c('ffe07a'), c('f3b838'), c('e09a2c')])[np.clip((q * 4).astype(int), 0, 3)]; R[m] = np.concatenate([np.repeat(T[:, None], m.shape[1], 1), np.full((*m.shape, 1), 255)], 2)[m]; return Image.fromarray(R)
TEXTE = ("",); T = 200
def une(f): return P.lu(image(f % N, min(1, max(0, (f - 96) / 14)), min(1, max(0, (f - 124) / 12))), f, T, TEXTE, 0)
if __name__ == '__main__': P.filme('planche15', une, T) if sys.argv[1:2] == ['film'] else P.sortir('planche15', lambda t: image(t, 1.), TEXTE)
