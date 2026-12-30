"""Le prologue, planche 13 : la guerre des familles. Les trois bannières se battent sous l'arbre géant en feu ; la poule regarde, puis s'endort : les armes restent plantées,
la neige tombe, chaque famille s'en va de son côté. python3 prologue/planche13.py image|film"""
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
from planche7 import feu
SOIR = [c(x) for x in ('1c1026', '3a1830', '64243a', '9a3a3a', 'd0603a', 'f09848', 'fcd078')]; SOL = [c(x) for x in ('0e0a16', '1e1220', '3a1e2a', '5e3030', '94503a', 'd08848')]; NOIR = c('080610')
AUBE = [c(x) for x in ('1c2438', '2a3650', '40506c', '5e708a', '8698a8', 'aebcc4', 'd8e0de')]; NEIGE = [c(x) for x in ('1c2436', '34425a', '5a6c84', '8a9cae', 'b8c6ce', 'e4ecec')]
L0 = lambda x: 150 + 5 * np.sin(x / 41) - 16 * np.exp(-((x - 60) / 70) ** 2)
@functools.lru_cache(None)
def decor(paix):
    C, S = (AUBE, NEIGE) if paix else (SOIR, SOL); im = Image.new('RGB', (W, HI)); n = bruit(131, 80, 20, 5); e = np.hypot((XX - 300) / 1.9, YY - 146); peint(im, crans(5.8 - e / 27 + (n - .5) * 3.6, 0, 6), C)
    n1 = bruit(132, 26, 30, 4); peint(im, crans(1.6 + (n1 - .5) * 3, 0, 3), C, YY >= 122 - 40 * np.exp(-((XX - 420) / 60) ** 2) - 24 * np.exp(-((XX - 250) / 50) ** 2) - (n1 - .5) * 22); d = ImageDraw.Draw(im)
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
def paix(im, t):                         # les armes plantées, la neige ; les trois familles s'en vont, chacune de son côté
    d = ImageDraw.Draw(im); r = random.Random(7)
    for x, y, q, g in ((206, 158, 'ours', -1), (306, 150, 'renard', 1), (452, 158, 'belette', 1)):
        for j in range(4): X = x + j * 8 * -g; d.ellipse((X - 2, y - 11 + j % 2, X + 2, y - 7 + j % 2), fill=AUBE[1]); d.polygon([(X - 3, y), (X - 2, y - 8), (X + 2, y - 8), (X + 3, y)], fill=P9.FAM[q][1])
        F = P9.FAM[q]; w = 1.3 * s_(t, 2, x); d.line((x, y, x, y - 28), fill=AUBE[0]); d.polygon([(x, y - 28), (x + 13, y - 27 + w), (x + 11, y - 23 + w), (x + 13, y - 19 + w), (x, y - 19)], fill=F[2]); d.line((x, y - 28, x + 13, y - 27 + w), fill=c('d8b060'))
        for j in range(9): X = x - g * (34 + j * 7); d.point((X, y + 2 + j * 2.2), fill=NEIGE[1]); d.point((X + 1, y + 3 + j * 2.2), fill=NEIGE[1])
    for i in range(17):
        x, y = 196 + i * 16.5 + r.uniform(-5, 5), r.uniform(172, 214); h = 15 + (y - 165) * .3; p = r.uniform(-.35, .35); k = i % 4
        def f(p_, l):
            tx = p * h
            if k < 2: l([(0, 0), (tx, -h)], P9.FER[1], 2); l([(1, 0), (tx + 1, -h)], P9.FER[3]); l([(tx - 5, -h - 1 - p * 5), (tx + 5, -h - 1 + p * 5)], c('b8842e'), 2); l([(tx, -h), (tx * 1.3, -h - 6)], c('5a3a34'), 2)
            elif k == 2: l([(0, 0), (tx * 1.8, -h * 1.9)], c('6a4c3c'), 2); p_([(tx * 1.8 - 2, -h * 1.9), (tx * 1.95, -h * 1.9 - 8), (tx * 1.8 + 2, -h * 1.9)], P9.FER[2])
            else: F = P9.FAM[('ours', 'renard', 'belette')[i % 3]]; p_([(-7, 0), (-8, -9), (-2, -13), (6, -10), (8, 0)], F[1]); p_([(-7, -4), (-8, -9), (-2, -13), (0, -12), (-2, -4)], F[2]); l([(-8, -9), (-2, -13), (6, -10)], NEIGE[5], 2)
        piece(im, round(x), round(y), f); d = ImageDraw.Draw(im); d.ellipse((x - 6, y - 1, x + 6, y + 2), fill=NEIGE[4])
def poule(im, t, oeil, eclat):           # au premier plan, sur son perchoir
    k, X, Y = 1.55, 84, 168; a = Image.new('RGBA', (W, HI)); g = lambda f: lambda p, l: f(lambda z, h: p([(u * k, v * k) for u, v in z], h), lambda z, h, w=1: l([(u * k, v * k) for u, v in z], h, max(1, round(w * 1.3)))); o = P8.ORP
    piece(a, X, Y, g(lambda p, l: P8.roue(p, l, 0))); piece(a, X, Y, g(lambda p, l: P8.corps(p, l, False)))
    def socle(p, l): p([(-34, 0), (34, 0), (34, 6), (-34, 6)], o[3]); l([(-34, 0), (34, 0)], o[5]); p([(-28, 6), (-23, 6), (-23, 70), (-28, 70)], o[2]); p([(23, 6), (28, 6), (28, 70), (23, 70)], o[3]); p([(-34, 34), (34, 34), (24, 52), (-24, 52)], o[2]); l([(-34, 34), (34, 34)], o[4], 2); p([(-24, 34), (-16, 27), (16, 27), (24, 34)], c('8e2434'))
    piece(a, X, Y, socle); d = ImageDraw.Draw(a); x0, y0 = X + round(17 * k), Y - round(49 * k)
    if oeil < .5: d.ellipse((x0 - 3, y0 - 2, x0 + 3, y0 + 3), fill=o[3]); d.arc((x0 - 4, y0 - 3, x0 + 4, y0 + 2), 10, 170, fill=o[0])
    else: d.ellipse((x0 - 4, y0 - 3, x0 + 4, y0 + 4), fill=o[1]); d.ellipse((x0 - 3, y0 - 2, x0 + 3, y0 + 3), fill=c('fffbe2')); d.rectangle((x0, y0 - 1, x0 + 2, y0 + 2), fill=NOIR); (oeil < 1) and d.rectangle((x0 - 3, y0 - 3, x0 + 3, y0), fill=o[3])
    A = np.array(a).astype(float); g_ = A[..., :3].mean(2, keepdims=True); A[..., :3] = np.where(A[..., 3:] > 0, A[..., :3] * (.35 + .6 * eclat) + g_ * np.array((.30, .36, .48)) * (1 - eclat), 0); a = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8))
    if eclat > .05: B = np.array(im).astype(float); e = np.hypot(XX - X, YY - 116); [B.__setitem__(e < r, B[e < r] * (1 - h) + np.array((255, 206, 110)) * h) for r, h in ((104 * eclat, .10), (84 * eclat, .14))]; im.paste(Image.fromarray(B.astype(np.uint8)))
    im.paste(a, (0, 0), a)
def neige(im, t, k):
    d = ImageDraw.Draw(im); r = random.Random(8)
    for i in range(int(170 * k)): x, p, w = r.uniform(0, W), r.random(), r.uniform(2, 8); f = (t / N * (1 + i % 2) + p) % 1; X, Y = x + w * math.sin(TAU * f + p * 9), HI * f; d.rectangle((X, Y, X + (i % 5 == 0), Y + (i % 5 == 0)), fill=c('e8eef0') if i % 3 else c('a8b8c4'))
def image(t, oeil=0., eclat=0., calme=1.):
    a = b = None
    if calme < 1: a = decor(False).copy(); flammes(a, t); bataille(a, t)
    if calme > 0: b = decor(True).copy(); paix(b, t)
    im = a if b is None else b if a is None else Image.blend(a, b, round(calme * 8) / 8); poule(im, t, oeil, eclat); neige(im, t, calme); return cadre(im)
TEXTE = ("Les alliés d'hier prirent les armes,", "et ne les déposèrent que lorsque la poule s'endormit."); T = 200
def une(f):
    m = lambda a, b: min(1, max(0, (f - a) / (b - a))); n = min(len(TEXTE[0]), int((f - 14) * 1.2)) if f < 82 else len(TEXTE[0]) + int((f - 82) * 1.2); return P.lu(image(f % N, 1. if f < 118 else .7 if f < 128 else 0., 1 - m(112, 136), m(122, 148)), f, T, TEXTE, n)
if __name__ == '__main__': P.filme('planche13', une, T) if sys.argv[1:2] == ['film'] else P.sortir('planche13', image, TEXTE)
