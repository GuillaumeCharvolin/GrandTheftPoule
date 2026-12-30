"""Le prologue, planche 11 : le réveil. La fête, la nuit, sous l'arbre géant du royaume des trois familles.
Devant, oubliée au bout d'une table, la poule ouvre les yeux et pond un œuf d'or ; personne ne regarde. python3 prologue/planche11.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P, planche8 as P8, planche9 as P9
from planche4 import W, HI, N, TAU, c, XX, YY, bruit, plages, peint
from planche7 import s_, feu
from planche8 import piece
SOIR = [c(x) for x in ('0a0d1c', '121a30', '1c2842', '2f3650', '55424c', '8e5038', 'cc7c38', 'f4b858')]
FEUILLE = [c(x) for x in ('0a171f', '102a2c', '1a4234', '30603a', '67833c', 'c0a044')]
TRONC = [c(x) for x in ('150f1c', '2a1b28', '4a2e30', '7c4a34', 'c07c40')]
BOIS = [c(x) for x in ('100c18', '1e1522', '33222a', '523430', '8a5636', 'd8954a')]
FLAMME = [c(x) for x in ('a83e24', 'd8662a', 'f49a3c', 'fcc85c', 'fff0b0')]
NOIR = c('090813'); FX, FY = 86, 160; TX, TY = 326, 197          # le feu ; la poule

LANT = [(38, 74), (62, 92), (90, 80), (112, 98), (136, 84), (152, 104), (264, 100), (280, 82), (300, 92), (330, 80), (356, 90), (384, 74), (412, 84), (244, 86), (20, 88)]
@functools.lru_cache(None)
def decor():
    im = Image.new('RGB', (W, HI)); n = bruit(111, 90, 24, 4); e = np.hypot((XX - FX) / 1.5, YY - FY); v = 1.1 + (n - .5) * 2.4 + YY / 130 - e / 260; peint(im, plages(np.clip(np.round(v), 0, 3).astype(int)), SOIR); d = ImageDraw.Draw(im); r = random.Random(5)
    for _ in range(50): d.point((r.randrange(W), r.randrange(20, 120)), fill=c('5a6a8a'))
    # le village tout autour : la tour, les toits, les fenêtres allumées
    def maison(x, y, w, h, jour):
        cote = 1 if x < FX else -1; d.polygon([(x - w, y - h), (x + w, y - h), (x + w, y), (x - w, y)], fill=SOIR[2]); d.rectangle((x + w - 5 if cote > 0 else x - w, y - h, x + w if cote > 0 else x - w + 5, y), fill=SOIR[4]); d.polygon([(x - w - 4, y - h), (x - w + 5, y - h - 15), (x + w - 5, y - h - 15), (x + w + 4, y - h)], fill=SOIR[1]); d.line((x - w - 4, y - h, x + w + 4, y - h), fill=SOIR[5 if abs(x - FX) < 120 else 3])
        for u in jour: d.rectangle((x + u - 2, y - h + 5, x + u + 2, y - h + 11), fill=c('f2b050')); d.line((x + u, y - h + 5, x + u, y - h + 11), fill=c('8e5038'))
    maison(20, 146, 17, 20, (-6, 5)); maison(132, 146, 16, 18, (4,)); maison(292, 146, 20, 22, (-10, 0, 10)); maison(466, 148, 18, 24, (-7,)); maison(392, 146, 17, 19, (-5, 6))
    d.rectangle((424, 66, 444, 148), fill=SOIR[2]); d.rectangle((424, 66, 428, 148), fill=SOIR[4]); d.polygon([(420, 66), (434, 38), (448, 66)], fill=SOIR[1]); d.line((420, 66, 448, 66), fill=SOIR[3]); d.ellipse((428, 74, 440, 86), fill=c('d8b070')); d.line((434, 80, 434, 76), fill=NOIR); d.line((434, 80, 437, 82), fill=NOIR); d.rectangle((432, 104, 436, 112), fill=c('f2b050'))
    # la place
    n = bruit(112, 50, 6, 4); e = np.hypot((XX - FX) / 2.1, (YY - 164) * 1.7); v = 6.6 - e / 19 + (n - .5) * 2.4; peint(im, plages(np.clip(np.round(v), 1, 7).astype(int)), SOIR, YY >= 145 + 2 * np.sin(XX / 40)); d = ImageDraw.Draw(im)
    # l'arbre géant
    m = Image.new('1', (W, HI)); g = ImageDraw.Draw(m); g.polygon([(150, 180), (176, 168), (186, 142), (188, 104), (172, 74), (140, 50), (150, 44), (184, 62), (196, 30), (222, 30), (232, 62), (268, 44), (278, 52), (244, 78), (234, 106), (236, 142), (248, 168), (276, 182), (232, 176), (212, 184), (190, 176)], fill=1); M = np.array(m)
    n = bruit(113, 5, 40, 4); v = 2.9 - (XX - 180) / 22 + (n - .5) * 5 - np.clip(90 - YY, 0, 60) / 40; peint(im, plages(np.clip(np.round(v), 0, 4).astype(int), 1), TRONC, M)
    n = bruit(114, 34, 22, 5); n2 = bruit(115, 9, 6, 3); L = 74 + 16 * np.sin(XX / 47 + .6) + (n - .5) * 58 + (n2 - .5) * 16 - np.clip(np.abs(XX - 212) - 170, 0, 90) * .9; bas = np.clip(1 - (L - YY) / 34, 0, 1); v = .9 + bas * 2.4 + (n2 - .5) * 4.2 + (n - .5) * 2 - np.abs(XX - 150) / 210
    peint(im, plages(np.clip(np.round(v), 0, 4).astype(int), 1), FEUILLE, YY < L); return im
def lanternes(im, t):
    A = np.array(im).astype(int)
    for i, (x, y) in enumerate(LANT):
        x += 1.2 * s_(t, 1, i); e = np.hypot(XX - x, YY - y); r = 13 + 1.5 * s_(t, 3, i * 2); A[e < r] = A[e < r] * .82 + np.array((42, 24, 6)); A[e < r * .55] = A[e < r * .55] * .8 + np.array((60, 34, 8))
    im.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8))); d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(LANT):
        x = round(x + 1.2 * s_(t, 1, i)); d.line((LANT[i][0], y - 24, x, y - 4), fill=c('1a1420')); T = [(c('d85c30'), c('fcb050')), (c('d8902c'), c('ffe08a'))][i % 2]; d.rectangle((x - 3, y - 3, x + 3, y + 4), fill=T[0]); d.rectangle((x - 1, y - 2, x + 1, y + 3), fill=T[1]); d.line((x - 2, y - 4, x + 2, y - 4), fill=NOIR); d.line((x - 1, y + 5, x + 1, y + 5), fill=NOIR)
    for x0, y0, x1, y1 in ((0, 112, 186, 108), (236, 106, 426, 98)):      # les fanions aux trois couleurs
        pts = [(x0 + (x1 - x0) * z / 14, y0 + (y1 - y0) * z / 14 + 13 * math.sin(math.pi * z / 14)) for z in range(15)]; d.line(pts, fill=c('5a4448'))
        for z, (x, y) in enumerate(pts[1:-1]): w = .9 * s_(t, 2, z); d.polygon([(x - 3, y), (x + 3, y), (x + w, y + 7)], fill=P9.FAM[('ours', 'renard', 'belette')[z % 3]][2])

def brasier(im, t):
    A = np.array(im).astype(int); e = np.hypot((XX - FX) / 1.2, YY - FY + 14); f = 1 + .05 * feu(t)
    for r, k in ((62, 10), (44, 14), (30, 22)): A[e < r * f] += np.array((k * 2, k, 2))
    im.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8))); d = ImageDraw.Draw(im)
    for a, b in (((-20, 3), (14, -4)), ((20, 3), (-14, -4)), ((-10, 5), (12, 0))): d.line((FX + a[0], FY + a[1], FX + b[0], FY + b[1]), fill=BOIS[1], width=4); d.line((FX + a[0], FY + a[1] - 2, FX + b[0], FY + b[1] - 2), fill=BOIS[4])
    a = TAU * t / N; h = (FY - YY) / 52; n = bruit(116, 13, 22, 3); u = (XX - FX - 3 * np.sin(h * 6 - a * 2) * h) / 17; v = 5.4 - h * 4.6 - np.abs(u) * (2 + h * 3.2) + 2.2 * np.sin(n * 14 + h * 9 + a * 3) * (.35 + h * .5); m = (v > 0) & (h > -.02) & (h < 1.15); peint(im, plages(np.clip(np.round(v), 0, 4).astype(int), 1), FLAMME, m); d = ImageDraw.Draw(im); r = random.Random(8)
    for _ in range(34): p, x, w = r.random(), r.gauss(0, 9), r.uniform(3, 12); f = (t / N * r.choice((1, 2)) + p) % 1; d.point((FX + x + w * math.sin(f * 6 + p * 9) + 14 * f, FY - 30 - 90 * f), fill=FLAMME[3 if f < .4 else 1])
def danseurs(im, t, devant):             # la ronde : huit, qui avancent d'un huitième de tour par boucle
    for i in range(8):
        a = TAU * (i + t / N) / 8; x, y = FX + 54 * math.cos(a), FY + 7 + 11 * math.sin(a)
        if (math.sin(a) > 0) != devant: continue
        h = 4 * abs(math.sin(TAU * t / N * 2 + i * math.pi / 2)); lum = c('f0a04a'); T = (c('2a1a28'), c('5a3434')) if devant else (c('6a3a34'), c('b8683a')); g = 1 if x < FX else -1; j = 3 * math.sin(TAU * t / N * 2 + i * math.pi / 2); fille = i % 2
        def f(p, l):
            l([(-2, -10), (-3 - j, 0 + h)], T[0], 2); l([(2, -10), (3 + j, 0 + h)], T[0], 2); p([(-4, -22), (4, -22), (6 + 3 * fille + j * .4, -7), (-6 - 3 * fille + j * .4, -7)], T[0]); p([(2 * g, -22), (4 * g, -22), ((6 + 3 * fille) * g + j * .4, -7), (3 * g, -7)], T[1]); l([(-4, -20), (-12, -27 - j * .5)], T[0], 2); l([(4, -20), (12, -27 + j * .5)], T[0], 2)
            p([(-2, -22), (-3, -24), (-3, -27), (-1, -30), (1, -30), (3, -27), (3, -24), (2, -22)], T[1]); l([(3 * g, -28), (3 * g, -23)], lum); l([(4 * g, -21), ((5 + 3 * fille) * g + j * .4, -8)], lum)
            if fille: p([(-4, -25), (-4, -28), (-1, -31), (2, -31), (4, -28), (0, -28)], T[0])
        piece(im, round(x), round(y - h), f)

def toast(im, t):                        # les trois familles trinquent, pour la dernière fois
    b = max(0, s_(t, 2)) * 2; MX, MY = 181, 118 - round(b); PE = [c('7a4434'), c('dc9a62')]
    def bras(p, l, a, T, m): l([a, (m[0], m[1] + 3)], T[1], 5); l([(a[0], a[1] - 2), (m[0], m[1] + 1)], T[2], 1); p([(m[0] - 2, m[1]), (m[0] + 2, m[1]), (m[0] + 2, m[1] + 5), (m[0] - 2, m[1] + 5)], PE[1]); p([(m[0] - 4, m[1] - 8), (m[0] + 4, m[1] - 8), (m[0] + 3, m[1] + 1), (m[0] - 3, m[1] + 1)], c('9a6a3a')); l([(m[0] - 4, m[1] - 8), (m[0] - 3, m[1] + 1)], c('f0b458')); l([(m[0] - 4, m[1] - 9), (m[0] + 4, m[1] - 9)], c('fff0d0'), 2)
    def renard(p, l):
        T = P9.FAM['renard']; p([(-12, 0), (-7, -24), (-7, -40), (7, -40), (7, -24), (12, 0)], T[1]); p([(-12, 0), (-7, -24), (-7, -40), (-3, -40), (-5, 0)], T[2]); l([(-7, -26), (7, -26)], c('d8a23a')); p([(-10, -31), (-7, -38), (7, -38), (10, -31), (4, -28), (-4, -28)], c('9a4c26')); l([(-10, -31), (-7, -38)], c('d8803c')); p([(-2, -42), (2, -42), (2, -36), (-2, -36)], PE[0]); p([(-4, -43), (-5, -50), (4, -50), (5, -43), (2, -40), (-1, -40)], PE[1]); p([(-1, -52), (6, -50), (7, -36), (4, -38), (3, -48)], c('8a4020')); p([(-6, -47), (-5, -52), (0, -54), (5, -52), (2, -49)], c('c86a30')); l([(-5, -51), (5, -51)], c('f2b23c')); l([(-3, -46), (-2, -46)], NOIR); l([(1, -46), (2, -46)], NOIR); l([(-2, -43), (1, -43)], PE[0]); bras(p, l, (8, -37), T, (MX - 181 + 7, MY - 176 - 3))
    def ours(p, l):
        T = P9.FAM['ours']; F = (c('3a2420'), c('6a4028'), c('a86a3a')); p([(-15, 0), (-14, -36), (13, -36), (14, 0)], T[1]); p([(-15, 0), (-14, -36), (-8, -36), (-9, 0)], T[2]); l([(-14, -16), (14, -16)], c('d8a23a')); p([(-18, -26), (-17, -40), (-8, -47), (9, -47), (16, -38), (16, -27), (9, -31), (4, -26), (-1, -31), (-6, -26), (-11, -31)], F[1]); p([(-18, -26), (-17, -40), (-8, -47), (-4, -46), (-8, -36), (-11, -31)], F[2]); p([(-7, -46), (-8, -58), (-3, -62), (5, -61), (9, -56), (8, -45)], F[1]); p([(1, -57), (9, -57), (13, -53), (8, -51), (2, -51)], PE[1]); p([(1, -52), (9, -51), (7, -41), (0, -43)], F[1]); l([(-8, -58), (9, -57)], c('f2b23c')); l([(5, -55), (6, -55)], NOIR); l([(-8, -56), (-7, -46)], F[2]); bras(p, l, (10, -40), T, (MX - 2 - 156, MY + 1 - 178))
    def belette(p, l):
        T = P9.FAM['belette']; p([(-10, 0), (-8, -38), (6, -38), (12, 0)], T[1]); p([(-10, 0), (-8, -38), (-4, -38), (-5, 0)], T[2]); p([(-10, -36), (-6, -42), (6, -42), (9, -35)], c('b7a48e')); p([(-6, -42), (-7, -51), (5, -52), (6, -41)], PE[1]); p([(-6, -48), (-12, -45), (-6, -44)], PE[1]); p([(1, -52), (7, -51), (7, -39), (3, -40)], c('4a2c26')); l([(-5, -48), (-4, -48)], NOIR); p([(-12, -51), (-7, -53), (-7, -58), (5, -58), (6, -53), (11, -50)], T[2]); p([(2, -56), (9, -66), (18, -65), (11, -58)], c('d6dcd8')); bras(p, l, (-7, -35), T, (MX + 16 - 210, MY + 1 - 178))
    piece(im, 181, 176, renard); piece(im, 156, 178, ours); piece(im, 210, 178, belette)
def convives(im, t):                     # au fond à droite, on rit autour d'un tonneau
    avant = np.array(im)
    for i, (x, y) in enumerate(((388, 174), (404, 172), (420, 175), (437, 173), (456, 176), (470, 173))): P9.paysan(im, t, x, y - round(1.5 * max(0, s_(t, 2, i * 2))), (3, 6, 9, 10, 14, 18)[i])
    A = np.array(im); m = (A != avant).any(2); A[m] = A[m] * np.array((.8, .62, .6)); im.paste(Image.fromarray(A))

def table(im, t, l_):
    e = np.hypot((XX - TX + 22) / 1.8, (YY - 196) * 1.6); n = bruit(117, 60, 3, 4); v = 1.7 + (n - .5) * 3 - np.clip(YY - 186, 0, 30) / 26 + np.clip(4.2 - e / 17, 0, 4) * l_ + np.clip(1.2 - np.abs(XX - 90) / 90, 0, 1.2) * (YY < 192); v = np.where(np.isin(YY.astype(int), (190, 200)), v - 1, v)
    peint(im, plages(np.clip(np.round(v), 0, 5).astype(int), 1), BOIS, (YY >= 183) & (YY < 211)); d = ImageDraw.Draw(im); d.line((0, 183, W, 183), fill=BOIS[5]); d.line((0, 182, W, 182), fill=NOIR); v = 1.4 + (bruit(118, 70, 3, 3) - .5) * 2 + np.clip(2.2 - e / 26, 0, 3) * l_; peint(im, plages(np.clip(np.round(v), 0, 4).astype(int), 1), BOIS, YY >= 211); d = ImageDraw.Draw(im); d.line((0, 211, W, 211), fill=BOIS[4 if l_ > .5 else 3]); d.line((0, 212, W, 212), fill=NOIR)
def couvert(im, t):                      # ce qu'il reste du repas
    K = [c(x) for x in ('2a1a24', '4e3230', '8a5838', 'd8964c')]
    def chope(x, y, ecume=1):
        def f(p, l): p([(-8, 0), (-9, -20), (9, -20), (8, 0)], K[1]); p([(-8, 0), (-9, -20), (-4, -20), (-4, 0)], K[2]); l([(-9, -19), (-8, 0)], K[3]); l([(-9, -15), (9, -15)], K[0]); l([(-8, -5), (8, -5)], K[0]); l([(9, -16), (14, -15), (14, -7), (8, -5)], K[2], 2); p([(-10, -20), (-8, -25), (-2, -24), (3, -26), (9, -23), (10, -19), (4, -17), (1, -14), (-2, -18)], c('c8a888')); l([(-10, -21), (-8, -25), (-2, -24)], c('fbe4b8'))
        piece(im, x, y, f)
    chope(28, 203); chope(448, 206)
    def os_(p, l):
        p([(-30, 0), (-24, 4), (24, 4), (30, 0), (24, -4), (-24, -4)], c('5e5a6a')); p([(-24, -1), (-20, 2), (20, 2), (24, -1), (18, -3), (-18, -3)], c('3a3646')); l([(-30, 0), (-24, -4), (4, -4)], c('e0b080')); p([(-16, -1), (-14, -9), (-5, -13), (5, -11), (11, -4), (8, 0)], c('9a5a30')); p([(-16, -1), (-14, -9), (-5, -13), (-3, -8), (-8, -2)], c('d8904a')); [l([(u, -12 + abs(u) * .4), (u + 3, -3)], c('4e2a20')) for u in (-8, -3, 2)]; l([(9, -3), (22, -9)], c('e8d8b8'), 2); p([(21, -12), (24, -12), (25, -9), (23, -7), (20, -8)], c('fbf0d8'))
    piece(im, 118, 201, os_)
    def pomme(p, l): p([(-5, 0), (-6, -5), (-3, -9), (3, -9), (6, -5), (4, 0)], c('7a2430')); p([(-5, 0), (-6, -5), (-3, -9), (-1, -8), (-3, -1)], c('c8483a')); l([(0, -9), (1, -12)], K[0])
    piece(im, 72, 205, pomme); piece(im, 402, 201, pomme)
    def bouteille(p, l): p([(-22, -4), (-22, 4), (6, 5), (12, 2), (24, 2), (24, -2), (12, -2), (6, -5)], c('1e4038')); p([(-22, -4), (-22, -1), (6, -2), (12, -1), (24, -1), (24, -2), (12, -2), (6, -5)], c('3e7a5c')); l([(-20, -4), (5, -4)], c('d8c070')); p([(-14, -3), (-3, -3), (-3, 4), (-14, 4)], c('b89c70'))
    piece(im, 192, 202, bouteille)

def poule(im, t, oeil, oeuf, saut):
    """oeil : 0 fermé, 1 entrouvert, 2 ouvert ; oeuf : 0 rien, 1 pondu (entre les deux, il tombe et roule)."""
    k = 1.6; a = Image.new('RGBA', (W, HI)); y = TY - round(saut); g = lambda f: lambda p, l: f(lambda pts, h: p([(u * k, v * k) for u, v in pts], h), lambda pts, h, w=1: l([(u * k, v * k) for u, v in pts], h, max(1, round(w * 1.4))))
    piece(a, TX, y, g(lambda p, l: P8.roue(p, l, 0))); piece(a, TX, y, g(lambda p, l: P8.corps(p, l, False))); d = ImageDraw.Draw(a); x0, y0 = TX + 27, y - 79; o = P8.ORP
    d.ellipse((x0 - 4, y0 - 3, x0 + 4, y0 + 4), fill=o[1])
    if oeil == 0: d.ellipse((x0 - 3, y0 - 2, x0 + 3, y0 + 3), fill=o[3]); d.arc((x0 - 3, y0 - 3, x0 + 3, y0 + 2), 10, 170, fill=o[0])
    else:
        d.ellipse((x0 - 3, y0 - 2, x0 + 3, y0 + 3), fill=c('fffbe2')); d.rectangle((x0, y0 - 1, x0 + 2, y0 + 2), fill=NOIR); d.point((x0 + 1, y0 - 1), fill=c('ffffff')); d.line((x0 - 4, y0 - 3 if oeil > 1 else y0, x0 + 4, y0 - 2 if oeil > 1 else y0), fill=o[1], width=1)
        if oeil == 1: d.rectangle((x0 - 3, y0 - 3, x0 + 3, y0 - 1), fill=o[3])
    A = np.array(a).astype(float); r = np.hypot(XX - (TX - 30), YY - 190); l_ = np.clip(1.25 - r / 80, 0, 1) * oeuf; ton = np.round((.56 + .5 * l_ + .12 * (XX < TX - 40)) * 6) / 6; ton = np.where((np.hypot(XX - x0, YY - y0) < 5) & (oeil > 0), 1, ton); bleu = np.stack([ton, ton * .96 + .0, ton * .86 + .14], 2); A[..., :3] = np.clip(A[..., :3] * bleu, 0, 255); a = Image.fromarray(A.astype(np.uint8))
    s = ImageDraw.Draw(im); s.ellipse((TX - 34, TY - 3, TX + 30, TY + 4), fill=BOIS[0])
    if oeuf > 0:
        f = min(1, oeuf * 2.5); x, yy = TX - 14 - 26 * oeuf, TY - 4 - 16 * (1 - f) ** 2; e = np.hypot(XX - x, (YY - yy + 4) * 1.1); B = np.array(im).astype(int)
        for q, h in ((34, 12), (24, 18), (17, 30)): B[e < q * oeuf * (1 + .04 * s_(t, 2))] += np.array((h * 2, int(h * 1.4), h // 4))
        im.paste(Image.fromarray(np.clip(B, 0, 255).astype(np.uint8)))
        def fo(p, l):
            E = lambda rx, ry, cx=0, cy=0: [(cx + rx * math.cos(z * TAU / 20) * (1 + .12 * math.sin(z * TAU / 20)), cy + ry * math.sin(z * TAU / 20)) for z in range(20)]; p(E(8, 10), c('c87a20')); p(E(7, 9, -.6, -.8), c('f3b838')); p(E(5, 6.5, -1.6, -2.4), c('ffe07a')); p(E(1.8, 2.6, -3, -5), c('fffbe2'))
        im.paste(a, (0, 0), a); piece(im, round(x), round(yy) - 5, fo); f = (t / N * 2) % 1
        if f < .35 and oeuf >= 1: r = round(9 * math.sin(math.pi * f / .35)); d = ImageDraw.Draw(im); u, v = round(x) - 3, round(yy) - 11; d.line((u - r, v, u + r, v), fill=c('fff2b0')); d.line((u, v - r, u, v + r), fill=c('fff2b0'))
    else: im.paste(a, (0, 0), a)

def image(t, oeil=2, oeuf=1., saut=0.):
    im = decor().copy(); lanternes(im, t); danseurs(im, t, False); brasier(im, t); danseurs(im, t, True); convives(im, t); toast(im, t); table(im, t, oeuf); couvert(im, t); poule(im, t, oeil, oeuf, saut); out = Image.new('RGB', (W, P.H), c('05060e')); out.paste(im, (0, 0)); return out
TEXTE = ("On fêtait encore la victoire quand la poule ouvrit les yeux,", "et pondit un œuf d'or.")
def film():
    """Les yeux s'ouvrent quand on le lit, l'œuf tombe quand on le lit."""
    T = 180
    for f in range(T):
        oeil = 0 if f < 52 else 1 if f < 58 or 64 <= f < 66 else 2; u = min(1, max(0, (f - 84) / 16)); saut = 5 * math.sin(math.pi * min(1, max(0, (f - 78) / 14)))
        yield P.fondu(P.ecrire(image(f % N, oeil, u, saut), int((f - 14) * 1.15), TEXTE), min(1, f / 14, (T - 1 - f) / 14))
if __name__ == '__main__':
    if sys.argv[1:2] == ['film']: P.encode(os.path.join(P.ICI, 'planche11'), film())
    else: P.sortir('planche11', image, TEXTE)
