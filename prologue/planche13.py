"""Le prologue, planche 13 : la guerre des familles, sous l'arbre géant en feu. Puis l'aube sur les cendres : le village se vide, chaque famille part fonder son royaume,
l'ours vers les montagnes (le nord), la belette vers la mer (l'ouest), le renard vers les plaines (l'est). La poule reste là. python3 prologue/planche13.py image|film"""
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
from planche7 import feu
SOIR = [c(x) for x in ('1c1026', '3a1830', '64243a', '9a3a3a', 'd0603a', 'f09848', 'fcd078')]; SOL = [c(x) for x in ('0e0a16', '1e1220', '3a1e2a', '5e3030', '94503a', 'd08848')]; NOIR = c('080610')
AUBE = [c(x) for x in ('2a2a40', '4a4a66', '6c7088', '989aa4', 'c8b8ac', 'e8d0ac', 'fbeac4')]; NEIGE = [c(x) for x in ('26222e', '3e363e', '5c5050', '7c6c60', 'a08a6e', 'c8b084')]
L0 = lambda x: 150 + 5 * np.sin(x / 41) - 16 * np.exp(-((x - 60) / 70) ** 2)
@functools.lru_cache(None)
def decor(paix):
    C, S = (AUBE, NEIGE) if paix else (SOIR, SOL); im = Image.new('RGB', (W, HI)); n = bruit(131, 80, 20, 5); e = np.hypot((XX - 300) / 1.9, YY - 146); peint(im, crans(5.8 - e / 27 + (n - .5) * 3.6, 0, 6), C)
    n1 = bruit(132, 26, 30, 4)
    if paix:                             # au nord, les montagnes où l'ours s'en va
        H_ = np.max([h - np.abs(XX - x) * s for x, h, s in ((214, 84, 1.5), (176, 66, 1.3), (250, 60, 1.4), (146, 44, 1.1), (282, 34, 1.), (120, 30, .8))], 0); H = 146 - H_ - (n1 - .5) * 12; peint(im, crans(1.4 + (bruit(135, 8, 34, 4) - .5) * 5 + ((YY < 104 + (n1 - .5) * 34) * 2.6), 0, 4), [c(x) for x in ('6c7088', '8488a0', 'a4a8b4', 'e4dcd4', 'fbf2e4')], (YY >= H) & (YY < 152))
    peint(im, crans(1.6 + (n1 - .5) * 3, 0, 3), C, YY >= (136 - 8 * np.exp(-((XX - 420) / 60) ** 2) - (n1 - .5) * 14 if paix else 122 - 40 * np.exp(-((XX - 420) / 60) ** 2) - 24 * np.exp(-((XX - 250) / 50) ** 2) - (n1 - .5) * 22)); d = ImageDraw.Draw(im)
    # l'arbre géant, le village brûlé
    N_ = C[0]; d.polygon([(262, 156), (286, 144), (292, 112), (284, 84), (256, 58), (224, 46), (258, 52), (288, 72), (290, 40), (278, 14), (296, 36), (302, 66), (312, 40), (336, 12), (326, 44), (318, 74), (350, 52), (386, 46), (350, 62), (322, 88), (320, 116), (328, 146), (352, 156)], fill=N_)
    for a, b, x, y in ((256, 58, 236, 34), (278, 26, 262, 6), (330, 24, 350, 2), (356, 52, 372, 30), (240, 50, 216, 58), (372, 48, 398, 56), (288, 60, 266, 40), (330, 66, 340, 44)): d.line((a, b, x, y), fill=N_, width=2)
    nf = bruit(133, 22, 14, 4); q = np.hypot((XX - 308) / 104, (YY - 38) / 50); peint(im, crans(1 + (nf - .5) * 4 + (0 if paix else (YY - 30) / 26), 0, 3), C, (q < 1) & (YY < 60) & (nf > (.66 if paix else .54))); d = ImageDraw.Draw(im)
    for x, w, h in ((196, 14, 14), (228, 12, 12), (392, 15, 16), (430, 14, 13), (464, 16, 15)): d.polygon([(x - w, 158), (x - w, 146 - h * .6), (x - w * .4, 142 - h * 1.3), (x, 148 - h), (x + w * .4, 144 - h * .8), (x + w, 147 - h * .4), (x + w, 158)], fill=C[1]); d.rectangle((x - 3, 146, x + 2, 156), fill=C[0] if paix else C[5]); (paix) and d.line((x - w * .4, 142 - h * 1.3, x, 148 - h), fill=C[6])
    d.polygon([(356, 156), (356, 88), (362, 80), (366, 90), (372, 84), (374, 156)], fill=C[1]); n = bruit(134, 40, 6, 4); v = 1.6 + (n - .5) * 3.6 + np.clip(2.6 - np.abs(XX - 300) / 90, 0, 3) * (1.1 if not paix else .6) + (1.3 if paix else 0) - (YY - 150) / 50; peint(im, crans(v, 0, 5), S, YY >= L0(XX)); return im
def tourne(im, f, x, y):                 # la même figure, regardant à gauche
    a = Image.new('RGBA', (W, HI)); f(a, W - 1 - x, y); a = a.transpose(Image.FLIP_LEFT_RIGHT); im.paste(a, (0, 0), a)
G = [(222, 164, .72, 'ours', 1), (246, 172, .8, 'ours', 1), (206, 178, .84, 'ours', 1), (232, 190, .95, 'ours', 1), (262, 160, .66, 'renard', 1), (290, 168, .76, 'renard', -1), (276, 182, .9, 'belette', -1), (312, 178, .84, 'renard', 1), (342, 170, .76, 'belette', -1), (330, 190, .95, 'belette', -1), (366, 180, .86, 'renard', -1), (390, 170, .74, 'belette', 1), (398, 192, .98, 'renard', -1), (436, 182, .86, 'belette', -1), (420, 168, .72, 'ours', 1), (456, 194, 1., 'belette', -1), (296, 200, 1.05, 'ours', 1), (362, 204, 1.08, 'renard', -1)]
def bataille(im, t):
    avant = np.array(im)
    for x, y, q, ph in ((214, 170, 'ours', 0), (322, 164, 'renard', 2), (430, 172, 'belette', 4)): P9.etendard(im, t, x + round(2 * s_(t, 1, ph)), y, q, ph)
    for i, (x, y, h, q, g) in enumerate(sorted(G, key=lambda z: z[1])):
        e = max(0, s_(t, 2, i * 1.9)); X = x + round(5 * e * g); f = lambda im, x, y: P9.chevalier(im, t, x, y, h, q, i % 5 == 0, 'ecu' if i % 3 == 1 else 'epee'); f(im, X, y) if g > 0 else tourne(im, f, X, y)
        if e > .93: d = ImageDraw.Draw(im); u, v = X + g * 20 * h, y - 30 * h; [d.line((u, v, u + 7 * math.cos(z), v + 7 * math.sin(z)), fill=c('fff4c0')) for z in (.3, 1.5, 2.6, 3.9, 5.2)]
    d = ImageDraw.Draw(im); r = random.Random(4)
    for i in range(16): f = (t / N * r.choice((1, 2)) + r.random()) % 1; g = r.choice((-1, 1)); x0 = r.uniform(250, 420); x = x0 + g * 190 * (f - .5); y = 150 - 250 * f * (1 - f) + r.uniform(0, 40); y2 = y + 250 * (1 - 2 * f) * .035; d.line((x, y, x - g * 7, y + (1 - 2 * f) * 8), fill=c('2a1420')); 
    for _ in range(90): x, p, w = r.uniform(170, W), r.random(), r.uniform(4, 18); f = (t / N * r.choice((1, 2)) + p) % 1; d.point((x + w * math.sin(f * 7 + p * 9) - 30 * f, 170 - 170 * f), fill=c('fcd078') if p < .5 else c('f08a40'))
    A = np.array(im).astype(float); m = (np.array(im) != avant).any(2) & (YY > 100); A[m] = A[m] * np.array((1.0, .76, .72)); im.paste(Image.fromarray(A.astype(np.uint8)))
def flammes(im, t):
    for x, y, w, h in ((228, 140, 12, 30), (430, 140, 13, 34), (250, 52, 12, 26), (366, 44, 13, 26), (296, 26, 12, 24), (330, 34, 10, 22)):
        n = bruit(116, 13, 22, 3); a = TAU * t / N; q = (y - YY) / h; u = (XX - x - 2 * np.sin(q * 6 - a * 2 + x) * q) / w; v = 5 - q * 4.6 - np.abs(u) * (2.6 + q * 2) + 2.4 * np.sin(n * 14 + q * 9 + a * 3 + x) * (.35 + q * .5) - np.clip(.3 - q, 0, 1) * np.abs(u) * 16; peint(im, crans(v, 0, 4), [c(z) for z in ('a83e24', 'd8662a', 'f49a3c', 'fcc85c', 'fff0b0')], (v > 0) & (q > -.05) & (q < 1.2))
def charrette(im, x, y, h, g, tour):      # ce qu'ils emportent
    def f(p, l):
        k = lambda *q: [(a * h * g, b * h) for a, b in q]; l(k((8, -10), (30, -13)), c('5a4030'), 2); p(k((-22, -20), (12, -20), (9, -8), (-19, -8)), c('7a5234')); l(k((-22, -20), (12, -20)), c('b88850'), 2); l(k((-20, -14), (10, -14)), c('4a3028'))
        p(k((-18, -20), (-18, -32), (-6, -32), (-6, -20)), c('8e6a44')); l(k((-18, -32), (-6, -32)), c('d0a468')); p(k((-5, -20), (-3, -29), (6, -29), (9, -20)), c('c4b496')); l(k((-3, -29), (6, -29)), c('f0e4c8'))
        R = lambda s: [(-6 * h * g + s * h * math.cos(z * TAU / 16), (-8 + s * math.sin(z * TAU / 16)) * h) for z in range(16)]; p(R(9), c('3a2822')); p(R(6.4), c('6c6270')); [l([(-6 * h * g, -8 * h), (-6 * h * g + 7 * h * math.cos(tour + z * TAU / 6), (-8 + 7 * math.sin(tour + z * TAU / 6)) * h)], c('3a2822'), 2) for z in range(6)]
    piece(im, round(x), round(y), f)
def paix(im, t, va):                     # les armes plantées ; les trois familles s'en vont, chacune de son côté
    d = ImageDraw.Draw(im); r = random.Random(7)
    # le nord : l'ours, tout petit sur le sentier de la montagne ; l'ouest : la belette ; l'est : le renard
    for q, x0, y0, dx, dy, g, h in (('ours', 276, 163, -50, -9, -1, .56), ('renard', 366, 180, 74, 4, 1, .86), ('belette', 262, 197, -50, 3, -1, .9)):
        k = h * (1 - .22 * va if q == 'ours' else 1); X, Y = x0 + dx * va, y0 + dy * va; pas = lambda i: abs(s_(t, 3, i * 1.3)) * 2 * k * min(1, (1 - va) * 12); L = [(0, 'etendard'), (15, 'chef'), (34, 'soldat'), (54, 'char'), (80, 'paysan'), (94, 'paysan2')]
        for u, quoi in L[::-1]:
            x, y = X - g * u * k, Y - pas(u) * (quoi != 'char') + (u * .12 * k if q == 'ours' else 0); x, y = round(x), round(y)
            if x < 168: continue          # derrière la poule
            if quoi == 'char': charrette(im, x, y, k, g, g * va * dx / (9 * k) * g); continue
            if quoi == 'etendard': P9.etendard(im, t, x, y, q, 0); continue
            f = (lambda im, x, y: P9.chevalier(im, t, x, y, k, q, quoi == 'chef', 'lance' if quoi == 'soldat' else 'ecu')) if quoi in ('chef', 'soldat') else (lambda im, x, y: P9.paysan(im, t, x, y, 7 if quoi == 'paysan' else 14))
            f(im, x, y) if g > 0 else tourne(im, f, x, y)
    d = ImageDraw.Draw(im)
    for i in range(10):
        x, y = 182 + i * 30 + r.uniform(-6, 6), r.uniform(204, 219); h = 15 + (y - 165) * .3; p = r.uniform(-.35, .35); k = i % 4
        def f(p_, l):
            tx = p * h
            if k < 2: l([(0, 0), (tx, -h)], P9.FER[1], 2); l([(1, 0), (tx + 1, -h)], P9.FER[3]); l([(tx - 5, -h - 1 - p * 5), (tx + 5, -h - 1 + p * 5)], c('b8842e'), 2); l([(tx, -h), (tx * 1.3, -h - 6)], c('5a3a34'), 2)
            elif k == 2: l([(0, 0), (tx * 1.8, -h * 1.9)], c('6a4c3c'), 2); p_([(tx * 1.8 - 2, -h * 1.9), (tx * 1.95, -h * 1.9 - 8), (tx * 1.8 + 2, -h * 1.9)], P9.FER[2])
            else: F = P9.FAM[('ours', 'renard', 'belette')[i % 3]]; p_([(-7, 0), (-8, -9), (-2, -13), (6, -10), (8, 0)], F[1]); p_([(-7, -4), (-8, -9), (-2, -13), (0, -12), (-2, -4)], F[2]); l([(-8, -9), (-2, -13), (6, -10)], NEIGE[5], 2)
        piece(im, round(x), round(y), f); d = ImageDraw.Draw(im); d.ellipse((x - 6, y - 1, x + 6, y + 2), fill=NEIGE[4])
regard_ = lambda t: -2 if 20 < t % N < 32 else 0
def poule(im, t, oeil, eclat):           # au premier plan, sur son perchoir
    k, X, Y = 1.55, 84, 168; a = Image.new('RGBA', (W, HI)); g = lambda f: lambda p, l: f(lambda z, h: p([(u * k, v * k) for u, v in z], h), lambda z, h, w=1: l([(u * k, v * k) for u, v in z], h, max(1, round(w * 1.3)))); o = P8.ORP
    piece(a, X, Y, g(lambda p, l: P8.roue(p, l, 0))); piece(a, X, Y, g(lambda p, l: P8.corps(p, l, False)))
    def socle(p, l): p([(-34, 0), (34, 0), (34, 6), (-34, 6)], o[3]); l([(-34, 0), (34, 0)], o[5]); p([(-28, 6), (-23, 6), (-23, 70), (-28, 70)], o[2]); p([(23, 6), (28, 6), (28, 70), (23, 70)], o[3]); p([(-34, 34), (34, 34), (24, 52), (-24, 52)], o[2]); l([(-34, 34), (34, 34)], o[4], 2); p([(-24, 34), (-16, 27), (16, 27), (24, 34)], c('8e2434'))
    piece(a, X, Y, socle); d = ImageDraw.Draw(a); x0, y0 = X + round(17 * k), Y - round(49 * k)
    if oeil < .5: d.ellipse((x0 - 3, y0 - 2, x0 + 3, y0 + 3), fill=o[3]); d.arc((x0 - 4, y0 - 3, x0 + 4, y0 + 2), 10, 170, fill=o[0])
    else: regard = regard_(t); d.ellipse((x0 - 4, y0 - 3, x0 + 4, y0 + 4), fill=o[1]); d.ellipse((x0 - 3, y0 - 2, x0 + 3, y0 + 3), fill=c('fffbe2')); d.rectangle((x0 + regard, y0 - 1, x0 + 2 + regard, y0 + 2), fill=NOIR); (oeil < 1) and d.rectangle((x0 - 3, y0 - 3, x0 + 3, y0), fill=o[3])
    A = np.array(a).astype(float); g_ = A[..., :3].mean(2, keepdims=True); A[..., :3] = np.where(A[..., 3:] > 0, A[..., :3] * (.35 + .6 * eclat) + g_ * np.array((.30, .36, .48)) * (1 - eclat), 0); a = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8))
    if eclat > .05: B = np.array(im).astype(float); e = np.hypot(XX - X, YY - 116); [B.__setitem__(e < r, B[e < r] * (1 - h) + np.array((255, 206, 110)) * h) for r, h in ((104 * eclat, .10), (84 * eclat, .14))]; im.paste(Image.fromarray(B.astype(np.uint8)))
    im.paste(a, (0, 0), a)
def cendres(im, t, k):                   # les dernières cendres retombent
    d = ImageDraw.Draw(im); r = random.Random(8)
    for i in range(int(60 * k)): x, p, w = r.uniform(0, W), r.random(), r.uniform(3, 10); f = (t / N + p) % 1; d.point((x + w * math.sin(TAU * f + p * 9), HI * f), fill=c('fbeac4') if i % 4 == 0 else c('5c5050'))
def image(t, calme=1., va=1.):
    a = b = None
    if calme < 1: a = decor(False).copy(); flammes(a, t); bataille(a, t)
    if calme > 0: b = decor(True).copy(); paix(b, t, va)
    im = a if b is None else b if a is None else Image.blend(a, b, round(calme * 8) / 8); poule(im, t, 1., 1 - .25 * calme); cendres(im, t, calme); return cadre(im)
TEXTE = ("Les alliés d'hier prirent les armes les uns contre les autres. Le village", "fut abandonné, et chaque famille partit fonder son propre royaume."); T = 236; COUPE = len("Les alliés d'hier prirent les armes les uns contre les autres.")
def une(f):
    m = lambda a, b: min(1, max(0, (f - a) / (b - a))); n = min(COUPE, int((f - 14) * 2.8)) if f < 104 else COUPE + int((f - 104) * 2.8); return P.lu(image(f % N, m(96, 116), m(104, T)), f, T, TEXTE, n)
if __name__ == '__main__': P.filme('planche13', une, T) if sys.argv[1:2] == ['film'] else P.sortir('planche13', image, TEXTE)
