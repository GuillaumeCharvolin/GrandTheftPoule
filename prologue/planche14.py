"""Le prologue, planche 14 : de main en main. Des siècles plus tard, l'île d'aujourd'hui, la nuit, vue du sud : le palais flottant du port à l'ouest (la belette), la salle du trône dans les neiges au nord (l'ours),
le château des plaines à l'est (le renard), l'arbre géant du village abandonné au milieu. Un voleur s'enfuit du port, la poule sous le bras ; elle pond en route. python3 prologue/planche14.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P, planche8 as P8, planche9 as P9
from planche4 import W, HI, N, TAU, c, XX, YY, bruit, plages, peint
from planche7 import s_
from planche8 import piece
import lumiere as LU
cadre = lambda im: (lambda o: (o.paste(im, (0, 0)), o)[1])(Image.new("RGB", (W, P.H), c("05060e")))
crans = lambda v, a, b: plages(np.clip(np.round(v), a, b).astype(int), 1)
NUIT = [c(x) for x in ('070b1e', '0c1430', '142046', '20325e', '34507c', '5878a0', '90b0c4')]; ROC = [c(x) for x in ('101a38', '1a284c', '2c4068', '6484a8', 'b4cfdc')]; TERRE = [c(x) for x in ('081420', '0e202c', '163238', '20463e', '35604a')]; EAU = [c(x) for x in ('0a1636', '12244c', '1c3a66', '3c6a90', '9cc4d0')]
MUR = [c(x) for x in ('1c2242', '343c60', '5a6484', '8c98ac')]; FENETRE = c('ffc860'); NOIR = c('050813'); o = P8.ORP; SOL = 200
LX, LY, LR = 196, 84, 60                  # la lune, énorme, derrière le voleur
@functools.lru_cache(None)
def fond():
    im = Image.new('RGB', (W, HI)); n = bruit(171, 90, 20, 5); e = np.hypot((XX - LX) / 1.25, YY - LY); b = np.clip((n - np.roll(n, 3, 0)) * 26, -1., 1.5); m = np.clip((n - .48) * 8, 0, 1); peint(im, crans(5.6 - 4.6 * np.clip((e - LR) / 170, 0, 1) ** .6 + m * (b * 1.1 - .2), 0, 6), NUIT); d = ImageDraw.Draw(im); r = random.Random(5)
    for _ in range(110): x, y = r.randrange(W), r.randrange(100); math.hypot(x - LX, y - LY) > LR + 30 and d.point((x, y), fill=c('dce8f0') if r.random() < .4 else c('6c88b0'))
    L = [c(x) for x in ('b4b8b0', 'd4d0b8', 'eee6c8', 'fbf4dc', 'fffdf0')]; q = np.hypot(XX - LX, YY - LY) / LR; v = 3.4 - np.clip(((XX - LX) * .5 + (YY - LY) * .8) / LR, -1, 1) * .9 + (bruit(177, 26, 20, 4) - .5) * 5 - (q > .965) * 1.
    for x, y, a in ((168, 62, 9), (214, 48, 6), (226, 92, 12), (184, 110, 8), (200, 74, 4), (150, 92, 5)): z = np.hypot(XX - x, YY - y) / a; v = np.where(z < 1, v - 1.3, np.where(z < 1.25, v + .7, v))
    peint(im, crans(v, 0, 4), L, q < 1); n3 = bruit(178, 70, 7, 4); K = np.abs(YY - 108 - 4 * np.sin(XX / 30)) < (n3 - .5) * 34; peint(im, crans(4.2 + (n3 - .5) * 4, 3, 5), NUIT, K & (np.abs(XX - LX) < 110))      # un voile de nuages devant elle
    LU.montagnes(im, ((322, 26, 1.), (288, 52, 1.1), (360, 50, 1.), (394, 72, 1.), (258, 80, 1.1), (232, 104, 1.1), (430, 92, .9)), [c(x) for x in ('12204a', '1e3060', '345080', '5c80a8', '9cc0d0', 'e4f0ec')], LX, 7, 150, c('2c4470'), .44); nord(im); mer(im); plaines(im); chateau(im); return im
MO = [c(x) for x in ('141a3a', '242e54', '3e4c74', '8098b4')]; F_ = lambda q: [c(x) for x in dict(ours=('3c1424', '5c1e2c', '8a3036', 'c4605a'), renard=('10282c', '1a4038', '2c5e48', '6a9c78'), belette=('1e1840', '30265c', '4c3c80', '8a7cb8'))[q]]
def nord(im):                            # la salle du trône, taillée dans la montagne
    d = ImageDraw.Draw(im); x, y = 322, 118; T = F_('ours')
    d.polygon([(x - 46, y + 10), (x - 40, y), (x + 40, y), (x + 46, y + 10)], fill=MO[1]); d.line((x - 40, y, x + 40, y), fill=MO[3]); d.rectangle((x - 34, y - 30, x + 34, y), fill=MO[0])
    for i in range(18): d.polygon([(x - 7 - i * .9, y + i * 2), (x + 7 + i * .9, y + i * 2), (x + 8 + i * .9, y + i * 2 + 2), (x - 8 - i * .9, y + i * 2 + 2)], fill=MO[3 if i % 2 == 0 else 1]) if y + i * 2 < 146 else None
    d.rectangle((x - 7, y - 23, x + 7, y), fill=c('d07830')); d.rectangle((x - 5, y - 21, x + 5, y), fill=c('ffc860')); d.rectangle((x - 2, y - 16, x + 2, y), fill=c('fff0b0')); d.polygon([(x - 5, y), (x + 5, y), (x + 9, y + 10), (x - 9, y + 10)], fill=c('e0a050'))
    for u in (-30, -22, -14, 14, 22, 30): d.rectangle((x + u - 2, y - 30, x + u + 2, y), fill=MO[2]); d.line((x + u - 2, y - 30, x + u - 2, y), fill=MO[3]); d.line((x + u + 2, y - 30, x + u + 2, y), fill=MO[0]); abs(u) < 20 and d.line((x + u - (2 if u > 0 else -2), y - 28, x + u - (2 if u > 0 else -2), y), fill=c('f0a850'))
    d.rectangle((x - 37, y - 35, x + 37, y - 30), fill=MO[1]); d.line((x - 37, y - 35, x + 37, y - 35), fill=MO[3]); d.polygon([(x - 40, y - 35), (x, y - 54), (x + 40, y - 35)], fill=T[1]); d.polygon([(x - 40, y - 35), (x, y - 54), (x, y - 50), (x - 30, y - 35)], fill=T[2]); d.line((x - 40, y - 35, x, y - 54), fill=T[3]); d.polygon([(x - 20, y - 37), (x, y - 47), (x + 20, y - 37)], fill=MO[1])
    for u, h in ((-47, 46), (47, 46)): LU.tour(d, x + u, y + 8, 6, h, 16, MO, T, -1, ((0, 12),))
def mer(im):                             # l'ouest : la mer, et le palais flottant du port
    n = bruit(174, 34, 3, 3); v = 1.6 + (n - .5) * 4.6 + np.clip(2.4 - np.abs(XX - 150) / 34, 0, 2.4) - (YY - 140) / 40; peint(im, crans(v, 0, 4), EAU, (YY >= 138) & (XX < 190)); a = Image.new('RGBA', (W, HI)); d = ImageDraw.Draw(a); B_ = [c(x) for x in ('1a1224', '33202e', '573640', '8c6050')]; T = F_('belette')
    d.polygon([(0, 122), (14, 128), (22, 136), (104, 136), (124, 126), (142, 112), (138, 130), (118, 158), (20, 158), (0, 150)], fill=B_[1]); d.polygon([(0, 122), (14, 128), (22, 136), (104, 136), (124, 126), (142, 112), (139, 120), (110, 142), (18, 142), (0, 130)], fill=B_[2]); [d.line([(0, y - 4), (18, y), (112, y), (136 - (y - 142), y - 14)], fill=B_[0]) for y in (146, 151)]; [(d.rectangle((24 + j * 12, 143, 28 + j * 12, 148), fill=FENETRE), d.point((26 + j * 12, 145), fill=c('fff0b0'))) for j in range(8)]; d.line([(0, 130), (18, 142), (110, 142), (139, 119)], fill=c('c89040'))
    for x, w, h, k in ((30, 15, 20, 12), (92, 17, 24, 13), (62, 20, 34, 15)):
        d.rectangle((x - w, 136 - h, x + w, 137), fill=MO[1]); d.rectangle((x + w - 5, 136 - h, x + w, 137), fill=MO[2]); [d.line((x + u, 136 - h, x + u, 136), fill=B_[1]) for u in range(-w, w + 1, 7)]; [(d.rectangle((x + u, 142 - h, x + u + 3, 148 - h), fill=FENETRE), h > 30 and d.rectangle((x + u, 156 - h, x + u + 3, 162 - h), fill=FENETRE)) for u in range(-w + 3, w - 3, 7)]
        d.polygon([(x - w - 5, 137 - h), (x - w + 3, 136 - h - k), (x + w - 3, 136 - h - k), (x + w + 5, 137 - h)], fill=T[1]); d.polygon([(x + w - 8, 136 - h - k), (x + w - 3, 136 - h - k), (x + w + 5, 137 - h), (x + w - 4, 137 - h)], fill=T[2]); [d.line((x - w, 136 - h - j, x + w, 136 - h - j), fill=T[0]) for j in range(4, k, 4)]; d.line((x - w + 3, 136 - h - k, x + w - 3, 136 - h - k), fill=T[3])
    for x, h in ((14, 54), (50, 34), (112, 60)): d.line((x, h, x, 138), fill=B_[1], width=3); d.line((x + 1, h, x + 1, 138), fill=B_[3])
    m = np.array(a)[..., 3] > 0; im.paste(a, (0, 0), a); A = np.array(im); E = m & ~np.roll(m, -1, 1); A[E] = c('a8c0cc'); A[m & ~np.roll(m, 1, 0) & (XX > 60)] = c('8ca8c0'); im.paste(Image.fromarray(A))
def voiles(im, t):
    T = F_('belette'); d = ImageDraw.Draw(im)
    for x, y, w, h in ((14, 60, 15, 30), (50, 40, 21, 40), (112, 66, 16, 30), (50, 24, 12, 13)):
        g = 2 * s_(t, 1, x); R = range(-w, w + 1, 1)
        for i in R: q = i / w; z = math.sin((q + 1) * math.pi * 1.5 + .3 * g); b = y + h - 4 * (1 - q * q) + g * .4; d.line((x + i, y, x + i + (1 - q * q) * (2 + g * .5), b), fill=T[3 if q > .82 else 2 if z > .35 or q > .6 else 1 if z > -.6 else 0])
        d.line((x - w - 2, y, x + w + 2, y), fill=c('8c6050'), width=2); d.line((x - w - 2, y - 1, x + w + 2, y - 1), fill=c('b8a890'))
def plaines(im):                         # les collines, les bois, l'arbre géant du village abandonné
    n2, n = bruit(175, 34, 7, 4), bruit(179, 9, 5, 3); L = 143 - 6 * np.sin((XX - 130) / 66) - np.clip(XX - 400, 0, 90) * .14; G = [c(x) for x in ('0a1830', '12263c', '1c3a48', '2e5658', '5c8a7c')]; M = (YY >= L) & (XX > 176 - (YY - 142) * 1.5); peint(im, crans(2.2 + (n2 - .5) * 4 + (n - .5) * 1.4 - (YY - L) / 24 + np.clip(1.3 - np.abs(XX - LX) / 120, 0, 1.3) + (YY - L < 1.5) * 1.6, 0, 4), G, M); d = ImageDraw.Draw(im); r = random.Random(9)
    for i in range(60): x = r.uniform(240, 480); y = 146 + r.uniform(0, 16); h = r.uniform(7, 12) * (1 + (y - 146) / 30); d.polygon([(x - h * .35, y), (x, y - h), (x + h * .35, y)], fill=G[0]); d.line((x, y - h, x - h * .3, y - 1), fill=G[3])
    for a, w, g in ((252, 20, 1), (286, 22, 4)): LU.pose(im, LU.ruine(w, 'long', [MO[0], MO[1], MO[2], MO[3]], LX, a, MO[3], g, 0, 2), a, 153)
    LU.arbre_nu(im, 270, 156, .42, G[:4] + [c('7ca0ac')], LX, 5, etages=3); LU.feuillage(im, ((270, 104, 34, 15), (246, 112, 18, 9), (294, 112, 20, 10), (268, 96, 20, 9)), [c(x) for x in ('0c1c30', '14303c', '1e4848', '386a5c', '6c9c84')], LX, LY - 20, bruit(176, 12, 9, 4), bruit(19, 7, 5, 3), 1.9, c('b4d4cc'), 2.6)
def chateau(im):                         # l'est : le château des plaines, sur sa colline
    a = Image.new('RGBA', (W, HI)); d = ImageDraw.Draw(a); T = F_('renard'); y = 136
    for x, w, h, k in ((440, 11, 74, 30), (414, 7, 52, 20), (466, 7, 56, 22)): LU.tour(d, x, y, w, h, k, MO, T, -1, ((0, 10), (0, 28)) if w > 8 else ((0, 9),))
    for x0, x1, h in ((398, 480, 30),): d.rectangle((x0, y - h, x1, y), fill=MO[1]); [d.line((x + (j % 2) * 5, y - h + 4 + j * 5, x + 4 + (j % 2) * 5, y - h + 4 + j * 5), fill=MO[2]) for j in range(5) for x in range(x0, x1, 11)]; [d.rectangle((x, y - h - 4, x + 3, y - h), fill=MO[2]) for x in range(x0, x1, 7)]; d.line((x0, y - h, x1, y - h), fill=MO[3])
    for x, w, h, k in ((396, 8, 46, 20), (428, 7, 40, 17), (452, 7, 40, 17), (478, 8, 46, 20)): LU.tour(d, x, y + 3, w, h, k, MO, T, -1, ((0, 8),))
    d.pieslice((433, y - 18, 447, y + 8), 180, 360, fill=c('0a0c1e')); d.rectangle((433, y - 5, 447, y + 3), fill=c('0a0c1e')); [d.line((x, y - 14, x, y + 2), fill=c('c08040')) for x in (437, 440, 443)]; im.paste(a, (0, 0), a); d = ImageDraw.Draw(im); [(d.line((x, 32 if x == 440 else 0, x, 32), fill=MO[3])) for x in (440,)]
def drapeaux(im, t):
    voiles(im, t)
    for x, y, q in ((322, 64, 'ours'), (440, 30, 'renard')):
        d = ImageDraw.Draw(im); w = [1.3 * s_(t, 2, j * .8 + x) * j / 3 for j in range(5)]; F = F_(q); d.line((x, y, x, y - 18), fill=MO[3]); H = [(x + 1 + j * 4, y - 18 + w[j]) for j in range(5)]; d.polygon(H + [(x + 13, y - 13 + w[3])] + [(a, b + 9) for a, b in H[::-1]], fill=F[2]); d.line(H, fill=F[3])
    d = ImageDraw.Draw(im); r = random.Random(2)
    for i in range(46): x, y, p = (r.gauss(150, 14), r.uniform(141, 196), r.random()) if i % 2 else (r.uniform(2, 130), r.uniform(160, 190), r.random()); (x < 176 - (y - 142) * .9) and (t / N * 2 + p) % 1 < .5 and d.line((x - 3, y, x + 3, y), fill=c('eee6c8') if i % 2 else c('c89040'))
def crete(im, t):                        # la crête où il court : elle défile sous lui
    dx = 240 * t / N; L = lambda x: SOL + 2 * np.sin((x + dx) * TAU / 120) + np.sin((x + dx) * TAU / 48); peint(im, crans(1.3 - (YY - L(XX)) / 11 + (YY < L(XX) + 2) * 1.6, 0, 3), [c(x) for x in ('04070f', '081018', '10222a', '2c5048')], YY >= L(XX)); d = ImageDraw.Draw(im)
    for i in range(48): x = (i * 12.5 * 1.0 + (i * 37 % 11) - dx) % 600 - 50; h = 5 + i * 7 % 6; y = L(x); [d.line((x + a, y + 1, x + a * 1.9 - 1, y - h + abs(a)), fill=c('10222a') if a else c('2c5048')) for a in (-2, 0, 2)]
def jambes(p, l, a, teinte, botte, k=1.):
    for ph, q in ((math.pi, 0), (0, 1)):
        u = math.sin(a + ph); v = math.cos(a + ph); g = (13 * u * k, (-21 + 2 * abs(u)) * k); f = (g[0] + (-15 if v > 0 else -6) * k * (.5 + .5 * abs(v)) + 8 * u * k, min(0, (-5 - 9 * max(0, v)) * k)); l([(0, -38 * k), g, f], teinte[q], round(9 * k)); l([f, (f[0] + 8 * k, f[1] + (1 if v < 0 else 3))], botte[q], round(6 * k))
def voleur(im, t):
    a = TAU * 4 * t / N; b = -3 * abs(math.sin(a)); X, Y = 188, SOL + 1; w = 3 * s_(t, 4); C = [c(x) for x in ('12131f', '23263a', '3c4460', '6a7c98')]
    LU.halo(im, X + 6, Y - 50, 62, (255, 190, 90), .5); avant = np.array(im)
    def cape(p, l): p([(-2, -76 + b), (8, -72 + b), (2, -44 + b), (-16, -30 + w + b), (-40, -34 - w + b), (-58, -26 + w + b), (-50, -44 + b), (-26, -60 + b)], C[1]); p([(-2, -76 + b), (-26, -60 + b), (-50, -44 + b), (-54, -38 + b), (-28, -50 + b), (0, -64 + b)], C[2])
    piece(im, X, Y, cape); piece(im, X, Y, lambda p, l: jambes(p, l, a, [C[0], C[1]], [c('2a1a1c'), c('5a3a2c')]))
    def buste(p, l):
        p([(-9, -36 + b), (-5, -58 + b), (2, -74 + b), (14, -74 + b), (18, -60 + b), (10, -35 + b)], C[1]); p([(6, -74 + b), (14, -74 + b), (18, -60 + b), (10, -35 + b), (6, -35 + b), (11, -58 + b)], C[2]); l([(-8, -38 + b), (10, -37 + b)], c('8a5a34'), 3); p([(0, -41 + b), (4, -41 + b), (4, -35 + b), (0, -35 + b)], o[3])
        p([(6, -74 + b), (4, -84 + b), (8, -93 + b), (19, -93 + b), (24, -84 + b), (21, -74 + b), (12, -71 + b)], c('c48a5c')); p([(4, -87 + b), (24, -87 + b), (25, -81 + b), (4, -81 + b)], c('0c0d16')); p([(18, -86 + b), (22, -86 + b), (22, -83 + b), (18, -83 + b)], c('fffbe2')); l([(21, -85 + b), (21, -84 + b)], NOIR); l([(16, -77 + b), (21, -78 + b)], c('fffbe2'))        # le masque, le sourire
        p([(4, -74 + b), (0, -84 + b), (2, -95 + b), (12, -101 + b), (22, -96 + b), (24, -88 + b), (14, -91 + b), (7, -86 + b), (8, -75 + b)], C[1]); p([(2, -95 + b), (12, -101 + b), (22, -96 + b), (12, -96 + b)], C[2])
    piece(im, X, Y, buste)
    # la poule sous le bras, sa roue au vent
    k = .78; x, y = X + 9, round(Y - 24 + b); r_ = Image.new('RGBA', (W, HI)); g = lambda f: lambda p, l: f(lambda z, h: p([(u * k, v * k) for u, v in z], h), lambda z, h, w=1: l([(u * k, v * k) for u, v in z], h, w)); piece(r_, x, y, g(lambda p, l: P8.roue(p, l, t))); piece(r_, x, y, g(lambda p, l: P8.corps(p, l, False))); im.paste(r_, (0, 0), r_); d = ImageDraw.Draw(im); ex, ey = x + round(17 * k), y - round(49 * k); d.ellipse((ex - 3, ey - 3, ex + 3, ey + 3), fill=c('fffbe2'), outline=o[0]); d.rectangle((ex, ey - 1, ex + 1, ey), fill=NOIR)
    def bras(p, l): l([(8, -68 + b), (-6, -46 + b), (16, -34 + b)], C[1], 8); l([(6, -69 + b), (-8, -47 + b)], C[2], 2); p([(14, -38 + b), (22, -38 + b), (24, -32 + b), (17, -29 + b), (13, -31 + b)], c('c48a5c'))
    piece(im, X, Y, bras); A = np.array(im); m = (A != avant).any(2); E = m & (~np.roll(m, 1, 0) | ~np.roll(m, 1, 1)) & np.roll(m, -1, 0); A[E] = c('dfe8e4'); im.paste(Image.fromarray(A))      # la lune le détache
def oeufs(im, t):                        # elle pond en route ; les œufs restent derrière
    for i in range(2):
        f = (t / N + i / 2) % 1; x = 166 - 240 * f; y = SOL - 30 + 32 * min(1, f * 6) ** 2 - 9 * abs(math.sin(min(1, max(0, f - .166) * 5) * math.pi)) * (f > .166); an = -f * 16; ca, sa = math.cos(an), math.sin(an); E = lambda rx, ry, cx=0, cy=0: [(u * ca - v * sa, u * sa + v * ca) for z in range(16) for u, v in [(cx + rx * math.cos(z * TAU / 16), cy + ry * math.sin(z * TAU / 16) * 1.1)]]
        A = np.array(im).astype(int); e = np.hypot(XX - x, YY - y); A[e < 15] += np.array((26, 18, 4)); A[e < 10] += np.array((34, 24, 6)); im.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8))); piece(im, round(x), round(y - 3), lambda p, l: (p(E(4.6, 6), o[2]), p(E(3.6, 4.8, -.5, -.6), o[4]), p(E(1.4, 1.8, -1.2, -2), o[5])))
def gardes(im, t):                       # ceux du port, avec leurs torches
    for i, (x, k) in enumerate(((84, .68), (47, .74), (10, .70))):
        a = TAU * 4 * t / N + i * 2.1; X = x + 3 * s_(t, 1, i); Y = SOL + 2; b = -2 * abs(math.sin(a)); F = P9.FAM['belette']; fx, fy = X + 20 * k, Y - 74 * k + b
        A = np.array(im).astype(int); e = np.hypot(XX - fx, YY - fy); A[e < 22 + s_(t, 5, i)] += np.array((26, 14, 2)); A[e < 13] += np.array((40, 22, 4)); im.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)))
        def f(p, l):
            q = lambda *z: [(u * k, v * k + b) for u, v in z]; jambes(p, l, a, [P9.FER[0], P9.FER[1]], [c('1c1822'), c('3a2a2c')], k); p(q((-4, -72), (-14, -56), (-30, -46 + 2 * s_(t, 4, i)), (-26, -38), (-8, -40)), F[1]); p(q((-9, -36), (-6, -72), (10, -72), (11, -36)), F[1]); p(q((4, -36), (6, -72), (10, -72), (11, -36)), F[2]); l(q((-9, -40), (11, -40)), c('d8a23a'), 2)
            p(q((-5, -72), (-5, -88), (3, -94), (11, -88), (11, -72)), P9.FER[1]); p(q((4, -72), (5, -92), (11, -88), (11, -72)), P9.FER[2]); l(q((3, -84), (11, -84)), NOIR, 2); l(q((4, -66), (20, -58), (20, -72)), P9.FER[2], 4); l(q((20, -56), (20, -74)), c('6a4a34'), 2)
        piece(im, round(X), Y, f); d = ImageDraw.Draw(im); w = 1.5 * s_(t, 6, i); d.polygon([(fx - 4, fy + 3), (fx - 5 + w, fy - 5), (fx + w, fy - 13), (fx + 4 + w * .5, fy - 5), (fx + 4, fy + 3)], fill=c('f08a30')); d.polygon([(fx - 2, fy + 3), (fx - 2, fy - 2), (fx + w * .5, fy - 7), (fx + 2, fy - 1), (fx + 2, fy + 3)], fill=c('ffe48a'))
def image(t): im = fond().copy(); drapeaux(im, t); crete(im, t); gardes(im, t); oeufs(im, t); voleur(im, t); return cadre(im)
TEXTE = ("Depuis ce jour, la poule passe de main en main. Celui qui la possède", "connaît la gloire et la richesse, jusqu'au jour où on la lui vole."); T = 160
def une(f): return P.lu(image(f % N), f, T, TEXTE)
if __name__ == '__main__': P.filme('planche14', une, T) if sys.argv[1:2] == ['film'] else P.sortir('planche14', image, TEXTE)
