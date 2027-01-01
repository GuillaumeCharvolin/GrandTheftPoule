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
import emblemes
cadre = lambda im: (lambda o: (o.paste(im, (0, 0)), o)[1])(Image.new("RGB", (W, P.H), c("05060e")))
crans = lambda v, a, b: plages(np.clip(np.round(v), a, b).astype(int), 1)
NUIT = [c(x) for x in ('070b1e', '0c1430', '142046', '20325e', '34507c', '5878a0', '90b0c4')]; ROC = [c(x) for x in ('101a38', '1a284c', '2c4068', '6484a8', 'b4cfdc')]; TERRE = [c(x) for x in ('081420', '0e202c', '163238', '20463e', '35604a')]; EAU = [c(x) for x in ('0a1636', '12244c', '1c3a66', '3c6a90', '9cc4d0')]
MUR = [c(x) for x in ('1c2242', '343c60', '5a6484', '8c98ac')]; FENETRE = c('ffc860'); NOIR = c('050813'); o = P8.ORP; SOL = 200
def toit(d, pts, q): F = P9.FAM[q]; d.polygon(pts, fill=F[1], outline=NOIR); (x0, y0), (x1, y1), *_ = pts; d.line((x0, y0, x1, y1), fill=F[2])
@functools.lru_cache(None)
def fond():
    im = Image.new('RGB', (W, HI)); n = bruit(171, 80, 18, 5); e = np.hypot(XX - 372, YY - 34); v = 1.2 + YY / 46 + np.clip((n - .5) * 9, 0, 1) * 1.3 + np.clip(2.2 - e / 34, 0, 2.2); peint(im, crans(v, 0, 6), NUIT); d = ImageDraw.Draw(im); r = random.Random(5)
    for _ in range(90): x, y = r.randrange(W), r.randrange(84); d.point((x, y), fill=c('dce8f0') if r.random() < .4 else c('6c88b0'))
    d.ellipse((352, 14, 392, 54), fill=c('f6efd0')); d.ellipse((355, 16, 384, 46), fill=c('fffbe8')); [d.ellipse(z, fill=c('dcd4b8')) for z in ((368, 24, 375, 30), (378, 34, 386, 41), (362, 38, 367, 42))]
    # le nord : la chaîne enneigée, et la salle du trône taillée dedans
    n1 = bruit(172, 22, 26, 4); H_ = np.max([h - np.abs(XX - x) * s for x, h, s in ((262, 96, 1.5), (222, 82, 1.4), (302, 76, 1.3), (182, 60, 1.1), (336, 50, 1.), (150, 34, .8), (364, 28, .8))], 0); H = 142 - H_ - (n1 - .5) * 10
    peint(im, crans(1.5 + (bruit(173, 8, 34, 4) - .5) * 4.4 + (YY < 96 + (n1 - .5) * 40) * 2.2 + np.clip((XX - 262) / 90, -.5, .5), 0, 4), ROC, (YY >= H) & (YY < 158)); d = ImageDraw.Draw(im)
    x = 262; d.rectangle((x - 30, 122, x + 30, 128), fill=MUR[2], outline=NOIR); d.rectangle((x - 24, 96, x + 24, 122), fill=MUR[0], outline=NOIR); d.rectangle((x - 5, 102, x + 5, 122), fill=FENETRE); [(d.rectangle((x + u - 2, 97, x + u + 2, 121), fill=MUR[3]), d.line((x + u + 2, 97, x + u + 2, 121), fill=MUR[1])) for u in (-20, -11, 11, 20)]; toit(d, [(x - 30, 96), (x, 80), (x + 30, 96)], 'ours'); d.rectangle((x - 9, 128, x + 9, 140), fill=MUR[2]); [d.line((x - 9, y, x + 9, y), fill=MUR[1]) for y in (131, 134, 137)]
    # l'ouest : la mer, et le palais flottant
    peint(im, crans(1.4 + (bruit(174, 34, 3, 3) - .5) * 4, 0, 4), EAU, (YY >= 132) & (XX < 142 - (YY - 132) * .7)); d = ImageDraw.Draw(im)
    d.polygon([(4, 134), (16, 150), (98, 150), (116, 128), (104, 130), (96, 136), (22, 136), (14, 126), (4, 124)], fill=c('3a2836'), outline=NOIR); d.line([(6, 137), (20, 142), (98, 142), (110, 132)], fill=c('6a4a48'), width=2); d.line([(16, 149), (98, 149)], fill=c('e0a848')); [d.rectangle((26 + j * 11, 143, 29 + j * 11, 146), fill=FENETRE) for j in range(6)]
    d.rectangle((26, 118, 52, 136), fill=MUR[1], outline=NOIR); d.rectangle((64, 114, 92, 136), fill=MUR[1], outline=NOIR); [d.rectangle((a, 123, a + 3, 129), fill=FENETRE) for a in (32, 42, 70, 78, 86)]; toit(d, [(22, 118), (30, 108), (48, 108), (56, 118)], 'belette'); toit(d, [(60, 114), (69, 102), (87, 102), (96, 114)], 'belette')
    for a, h in ((20, 74), (58, 62), (100, 80)): d.line((a, h, a, 132), fill=NOIR, width=3); d.line((a, h, a, 132), fill=c('7a5a50'))
    for a, y, w, h in ((20, 82, 13, 26), (58, 70, 17, 32), (100, 88, 11, 24)): F = P9.FAM['belette']; d.polygon([(a - w, y), (a + w, y), (a + w + 3, y + h), (a, y + h - 4), (a - w + 3, y + h)], fill=F[1], outline=NOIR); d.polygon([(a - w + 1, y + 1), (a - w * .3, y + 1), (a - w * .2, y + h - 4), (a - w + 4, y + h - 1)], fill=F[2]); d.line((a - w - 2, y, a + w + 2, y), fill=c('b8842e'))
    emblemes.pose(im, 59, 84, 'belette', False, .95)
    # l'est : la falaise et le château des plaines
    d = ImageDraw.Draw(im); d.polygon([(384, 156), (390, 138), (474, 136), (W, 138), (W, 160)], fill=ROC[1], outline=NOIR); d.line((390, 138, W, 137), fill=TERRE[4], width=2); d.rectangle((398, 112, 470, 137), fill=MUR[1], outline=NOIR); d.line((399, 113, 469, 113), fill=MUR[3]); [d.rectangle((a, 108, a + 4, 112), fill=MUR[2]) for a in range(400, 470, 8)]; d.pieslice((426, 120, 442, 150), 180, 360, fill=c('2a1a20')); d.rectangle((426, 134, 442, 137), fill=c('2a1a20'))
    for a, h, w in ((400, 92, 9), (468, 92, 9), (434, 84, 14)): d.rectangle((a - w, h, a + w, 137 if w < 12 else 120), fill=MUR[2], outline=NOIR); d.rectangle((a - w + 1, h + 1, a - w + 4, 119), fill=MUR[3]); toit(d, [(a - w - 3, h), (a, h - 22 - (w > 12) * 4), (a + w + 3, h)], 'renard'); d.rectangle((a - 1, h + 8, a + 2, h + 14), fill=FENETRE)
    # le milieu : les champs, le bois, l'arbre géant et les ruines du village
    n2 = bruit(175, 34, 7, 4); L = 146 - 5 * np.sin(XX / 52) + (XX < 130) * 10; peint(im, crans(2.2 + (n2 - .5) * 4 - (YY - L) / 26, 0, 4), TERRE, (YY >= L) & (XX > 130 - (YY - 142) * .9)); d = ImageDraw.Draw(im)
    d.polygon([(308, 154), (316, 148), (318, 132), (314, 120), (334, 120), (330, 132), (333, 148), (342, 154)], fill=c('241c2c'), outline=NOIR); m = bruit(176, 12, 9, 4); q = np.minimum(np.hypot((XX - 324) / 32, (YY - 108) / 19), np.minimum(np.hypot((XX - 302) / 18, (YY - 117) / 11), np.hypot((XX - 347) / 18, (YY - 116) / 11))) + (m - .5) * .5; peint(im, crans(2 + (XX - 324) / 30 - (YY - 108) / 13 + (m - .5) * 4, 0, 4), TERRE[:1] + TERRE[2:] + [c('5a8868')], q < 1); d = ImageDraw.Draw(im)
    for a in (292, 350): d.polygon([(a - 7, 155), (a - 7, 146), (a - 3, 141), (a, 146), (a + 4, 144), (a + 7, 149), (a + 7, 155)], fill=MUR[0], outline=NOIR)
    return im
def drapeaux(im, t):
    for x, y, q in ((262, 80, 'ours'), (434, 58, 'renard')):
        d = ImageDraw.Draw(im); w = [1.3 * s_(t, 2, j * .8 + x) * j / 3 for j in range(4)]; F = P9.FAM[q]; d.line((x, y, x, y - 22), fill=NOIR, width=2); H = [(x + 1 + j * 5, y - 22 + w[j]) for j in range(4)]; d.polygon(H + [(a, b + 11) for a, b in H[::-1]], fill=F[1], outline=NOIR); d.line([(a, b + 11) for a, b in H], fill=c('e0a848')); emblemes.pose(im, x + 9, y - 16 + w[2], q, True)
    d = ImageDraw.Draw(im); r = random.Random(2)
    for i in range(26): x, y, p = r.uniform(2, 124), r.uniform(152, 176), r.random(); (x < 134 - (y - 132) * .8) and (t / N * 2 + p) % 1 < .5 and d.line((x - 3, y, x + 3, y), fill=EAU[4] if i % 3 else c('e0a848'))
def crete(im, t):                        # la crête où il court : elle défile sous lui
    dx = 240 * t / N; L = lambda x: SOL + 2 * np.sin((x + dx) * TAU / 120) + np.sin((x + dx) * TAU / 48); peint(im, crans(1.3 - (YY - L(XX)) / 11 + (YY < L(XX) + 2) * 1.6, 0, 3), [c(x) for x in ('04070f', '081018', '10222a', '2c5048')], YY >= L(XX)); d = ImageDraw.Draw(im)
    for i in range(48): x = (i * 12.5 * 1.0 + (i * 37 % 11) - dx) % 600 - 50; h = 5 + i * 7 % 6; y = L(x); [d.line((x + a, y + 1, x + a * 1.9 - 1, y - h + abs(a)), fill=c('10222a') if a else c('2c5048')) for a in (-2, 0, 2)]
def jambes(p, l, a, teinte, botte, k=1.):
    for ph, q in ((math.pi, 0), (0, 1)):
        u = math.sin(a + ph); v = math.cos(a + ph); g = (13 * u * k, (-21 + 2 * abs(u)) * k); f = (g[0] + (-15 if v > 0 else -6) * k * (.5 + .5 * abs(v)) + 8 * u * k, min(0, (-5 - 9 * max(0, v)) * k)); l([(0, -38 * k), g, f], teinte[q], round(9 * k)); l([f, (f[0] + 8 * k, f[1] + (1 if v < 0 else 3))], botte[q], round(6 * k))
def voleur(im, t):
    a = TAU * 4 * t / N; b = -3 * abs(math.sin(a)); X, Y = 188, SOL + 1; w = 3 * s_(t, 4); C = [c(x) for x in ('12131f', '23263a', '3c4460', '6a7c98')]
    A = np.array(im).astype(float); e = np.hypot(XX - X - 4, YY - (Y - 56))               # elle éclaire tout autour
    for q, h in ((92, .07), (68, .10), (46, .15)): m = e < q + 2 * s_(t, 2); A[m] = A[m] * (1 - h) + np.array((255, 200, 96)) * h
    im.paste(Image.fromarray(A.astype(np.uint8)))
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
    piece(im, X, Y, bras)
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
