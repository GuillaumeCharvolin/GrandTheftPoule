"""Le prologue, planche 7 : la forge. Les trois trésors, posés dans la gueule du four, s'affaissent ; l'or coule vers nous.
Derrière, hors de la scène, le paon rêvé, immense, fait de braises. python3 prologue/planche7.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P, planche5 as P5, planche6 as P6
from planche4 import W, HI, N, TAU, c, OR, XX, YY, bruit, plages, peint
FEU = [c(x) for x in ('0a0812', '160d19', '28131f', '431d25', '672c27', '96472a', 'c56f30', 'eba643')]
METAL = [c(x) for x in ('b45a1c', 'd8862a', 'f2b23c', 'fbd35e', 'fff0a4', 'fffbe2')]
NOIR = c('070610')
def s_(t, k, p=0.): return math.sin(TAU * k * t / N + p)
def feu(t): return .5 * s_(t, 3) + .3 * s_(t, 7, 1) + .2 * s_(t, 11, 2)

def poly(d, x, y, k):
    q = lambda pts: [(x + a * k, y + b * k) for a, b in pts]
    return (lambda pts, f: d.polygon(q(pts), fill=f)), (lambda pts, f, w=1: d.line(q(pts), fill=f, width=w))

def formes(t):                          # le forgeron, pièce par pièce ; son ombre a exactement les mêmes
    b = .8 * s_(t, 1); r = 1.6 * s_(t, 1, .8); h = lambda pts: [(u, v + b) for u, v in pts]
    return dict(jambe2=[(2, -26), (15, -28), (17, -4), (19, 0), (6, 0), (7, -5)], jambe=[(-13, -26), (4, -26), (1, -5), (1, 0), (-15, 0), (-11, -5)],
        buste=h([(-13, -22), (-16, -42), (-14, -60), (-6, -69), (7, -69), (16, -61), (18, -44), (15, -22)]), tablier=h([(-15, -56), (-8, -61), (-4, -46), (-1, -10), (-15, -10), (-15, -28), (-17, -42)]),
        tete=h([(-12, -72), (-13, -81), (-10, -88), (-3, -91), (4, -88), (7, -81), (6, -72), (0, -66), (-8, -66)]), nez=h([(-12, -80), (-18, -76), (-17, -74), (-12, -74)]), bonnet=h([(-13, -82), (-11, -89), (-3, -93), (5, -90), (9, -82), (7, -78), (3, -83)]),
        barbe=h([(-13, -74), (-18, -67), (-16, -59), (-9, -54), (-1, -60), (5, -70), (6, -77), (2, -78), (0, -72), (-7, -73)]), baton=[(14, -61 + r), (-68, -37 - r)],
        bras2=[(-11, -62 + b), (-6, -56 + b), (-20, -47 + r * .3), (-29, -46), (-30, -51), (-22, -54)], manche=h([(0, -67), (11, -65), (13, -55), (7, -44), (-1, -46), (-3, -56)]), bras=[(8, -46 + b), (2, -41 + b), (-12, -46 + r * .4), (-16, -51 + r * .4), (-11, -55 + r * .4), (-2, -51 + b)])
def corps(p, l, f, k, t):
    F = formes(t)
    for n, q in F.items(): p(q, f) if n != 'baton' else l(q, f, max(2, round(2 * k)))

SX, FY = 240, 172                        # le milieu du four, le seuil de sa gueule
def paon(im, t, eveil):
    """Le paon rêvé : pas dans la pièce, derrière elle. Immense, fait de braises ; une onde d'or court dans sa roue."""
    d = ImageDraw.Draw(im); oy = 150; T = [(FEU[1], FEU[2], c('1a1622'), FEU[1]), (FEU[2], FEU[3], c('17252e'), FEU[2]), (FEU[2], FEU[4], c('173a42'), FEU[3]), (FEU[3], FEU[5], c('1f5a5e'), FEU[4]), (FEU[3], FEU[6], c('3a8a84'), FEU[5]), (FEU[4], FEU[7], c('7cc4b0'), FEU[6])]
    for rang, (rx, ry, n, g) in enumerate(((226, 134, 21, 11.5), (184, 109, 18, 10), (144, 85, 15, 8.5), (106, 62, 12, 7))):
        for q in range(n):
            a = math.pi * (.015 + .97 * (q + .5 * (rang % 2) * (0 < q < n - 1) * 0) / (n - 1)); ca, sa = math.cos(a), math.sin(a); x, y = SX + rx * ca, oy - ry * sa
            onde = .5 + .5 * math.sin(TAU * (t / N - (3 - rang) * .16) - abs(q - (n - 1) / 2) * .22); f = min(5, max(0, int(1.1 + 2.2 * onde + 1.5 * eveil))); fond, or_, oeil, tige = T[f]
            u, v = sa * g * .8, ca * g * .8; d.polygon([(SX, oy), (x - u, y - v), (x + u, y + v)], fill=fond)
            for z in range(-4, 5): b_ = a + z * .3; d.line((x, y, x + (g + 3.2) * math.cos(b_), y - (g + 3.2) * math.sin(b_)), fill=fond)
            for m in (.45, .56, .67, .78):          # les barbes de la plume
                xx, yy = SX + rx * ca * m, oy - ry * sa * m; w = g * .75 * m; d.line((xx - sa * w - ca * 4, yy - ca * w + sa * 4, xx, yy), fill=T[max(0, f - 1)][1]); d.line((xx + sa * w - ca * 4, yy + ca * w + sa * 4, xx, yy), fill=T[max(0, f - 1)][1])
            d.line((SX, oy, x, y), fill=tige)
            rond = lambda dec, e, h: d.ellipse((x - ca * dec - e, y + sa * dec - e, x - ca * dec + e, y + sa * dec + e), fill=h)
            rond(0, g - 1, or_); rond(.7, g - 2.6, T[max(0, f - 1)][1]); rond(g * .1, g * .56, oeil); rond(g * .24, g * .33, T[0][2]); d.point((x + ca * g * .3, y - sa * g * .3), fill=T[min(5, f + 1)][2])
    # le cou et la tête, au-dessus du four : l'or qu'on espère
    h = 1.2 * s_(t, 1); A, B, C, D = FEU[3], FEU[5 if eveil < .6 else 6], FEU[6 if eveil < .6 else 7], METAL[2 if eveil < .6 else 4]; q = lambda pts: [(SX + u, v + (h if v < 50 else 0)) for u, v in pts]
    G_ = [(-23, 96), (-21, 82), (-13, 66), (-6, 54), (-4, 44), (-7, 35), (-6, 28), (-1, 24)]; D_ = [(5, 26), (8, 31), (6, 38), (5, 47), (8, 56), (16, 68), (23, 83), (24, 96)]
    d.polygon(q([(u - 3, v) for u, v in G_] + [(-1, 21), (4, 22)] + [(u + 3, v) for u, v in D_]), fill=FEU[0]); d.polygon(q(G_ + D_), fill=B); d.polygon(q(G_ + [(-1, 33), (1, 44), (-1, 56), (-6, 70), (-8, 84), (-8, 96)]), fill=C); d.polygon(q([(8, 56), (16, 68), (23, 83), (24, 96), (14, 96), (13, 80), (7, 66)]), fill=A); d.line(q(G_), fill=D)
    for r_ in range(5):                 # les écailles du poitrail
        for u in range(-3, 4): x, y = u * 7 + (r_ % 2) * 3.5, 68 + r_ * 6; w = 7 + r_ * 4; (d.arc((SX + x - 3, y - 3, SX + x + 3, y + 3), 0, 180, fill=A) if abs(x) < w else None)
    d.polygon(q([(7, 29), (15, 34), (13, 35), (7, 34)]), fill=D); d.rectangle(q([(1, 29), (3, 30)]), fill=FEU[0]); d.line(q([(-3, 27), (4, 27)]), fill=D); d.line(q([(-2, 32), (3, 32)]), fill=D)
    for u in (-11, -5, 1, 7): d.line(q([(0, 24), (u, 8 + abs(u + 2) * .4)]), fill=C); x, y = q([(u, 7 + abs(u + 2) * .4)])[0]; d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=D); d.point((x, y), fill=c('1f5a5e'))

ARC = lambda rx, ry, n=30: [(SX + rx * math.cos(math.pi * k / n), 130 - ry * math.sin(math.pi * k / n)) for k in range(n + 1)]
def sol(im, t):
    e = np.hypot((XX - SX) / 1.9, (YY - 190) * 1.5); y0 = 184 - 0 * XX; v = 5.4 + .3 * feu(t) - e / 21 + (bruit(27, 46, 5, 3) - .5) * 2.2; pers = (XX - SX) / np.maximum(YY - 150., 1) ; joint = (np.abs((pers * 1.4) % 1) < .035) | np.isin(YY.astype(int), (190, 198, 209)); v = np.where(joint, v - 1.2, v)
    peint(im, plages(np.clip(np.round(v), 0, 6).astype(int), 1), FEU, YY >= y0); a = np.array(im); a[184, np.abs(XX[0] - SX) < 190] = FEU[4]; im.paste(Image.fromarray(a))

def four(im, t, fond):
    d = ImageDraw.Draw(im); m = Image.new('1', (W, HI)); g = ImageDraw.Draw(m)
    g.polygon([(128, 198), (132, 128), (142, 104), (162, 86), (192, 76), (288, 76), (318, 86), (338, 104), (348, 128), (352, 198)], fill=1); M = np.array(m); R = ((YY - 76) // 12).astype(int); X = XX.astype(int) + (R % 2) * 11 + (R * 5) % 7; G = np.random.default_rng(5).normal(0, .5, (20, 40))
    e = np.hypot(np.maximum(np.abs(XX - SX) - 66, 0), np.maximum(66 - YY + 0 * XX, 0)); v = 5.0 + .35 * feu(t) - np.hypot((XX - SX) / 1.1, (YY - 150)) / 27 + G[R, (X // 21) % 40] + (bruit(23, 18, 7, 3) - .5) * 1.4; joint = ((YY - 76) % 12 < 1) | (X % 21 < 1); v = np.where(joint, v - 1.3, v); v = np.where(((YY - 76) % 12 == 1) & ~joint, v + .6, v)
    d.line([(127, 198), (131, 128), (141, 103), (161, 85), (192, 75), (288, 75), (319, 85), (339, 103), (349, 128), (353, 198)], fill=FEU[0], width=3); peint(im, plages(np.clip(np.round(v + 1), 0, 6).astype(int), 1), FEU, M); d = ImageDraw.Draw(im)
    n = 13                              # les claveaux de l'arche, éclairés par dessous
    for k in range(n):
        a0, a1 = math.pi * k / n + .015, math.pi * (k + 1) / n - .015; q = lambda r0, r1, a: (SX + r0 * math.cos(a), 130 - r1 * math.sin(a)); o = FEU[4 if k % 2 else 5]; d.polygon([q(74, 46, a0), q(74, 46, a1), q(88, 58, a1), q(88, 58, a0)], fill=o, outline=FEU[1]); d.line([q(75, 47, a0), q(75, 47, a1)], fill=FEU[7])
    for x0, x1 in ((SX - 88, SX - 74), (SX + 74, SX + 88)):
        for y in (131, 145, 159): d.rectangle((x0, y, x1, y + 12), fill=FEU[4 if y == 145 else 5], outline=FEU[1])
        x = x1 if x0 < SX else x0; d.line((x, 131, x, FY), fill=FEU[7])
    # la gueule : la fournaise
    b = Image.new('1', (W, HI)); ImageDraw.Draw(b).polygon(ARC(74, 46) + [(SX - 74, FY), (SX + 74, FY)], fill=1); B = np.array(b); a = TAU * t / N; n1 = bruit(33, 16, 30, 4); hh = (FY - YY) / 88
    v = 5.6 - hh * 5.4 - np.abs(XX - SX) / 70 + 1.5 * np.sin(n1 * 17 + YY / 9 + a * 2) * .8 + .35 * feu(t); peint(im, plages(np.clip(np.round(v), 0, 6).astype(int), 1), [FEU[3], FEU[4], FEU[4], FEU[5], FEU[6], FEU[7], METAL[3]], B)
    dedans = im.copy()
    for o, (x, y, bas, ch) in zip([tresors()[i] for i in (1, 0, 2)], ((190, 165, 113, 62), (234, 165, 88, 78), (285, 165, 104, 52))):       # posés sur la sole ; ils s'affaissent dans l'or
        A = np.array(o); L = bas - round(fond * ch); A[max(0, L):, :, 3] = 0; K = np.arange(160)[:, None]; r_ = A[..., 3] > 0
        if fond > .02: A[r_ & (K > L - 5)] = METAL[2] + (255,); A[r_ & (K > L - 3)] = METAL[4] + (255,)
        r0 = random.Random(x)           # les coulures : l'or perle le long de l'objet
        for _ in range(int(9 * min(1, fond * 3))):
            cx = r0.randrange(52, 108); col = np.nonzero(A[:, cx, 3])[0]
            if len(col) > 12: h0 = col[0] + r0.randrange(3, max(4, len(col) - 6)); h1 = h0 + 4 + int(8 * ((t / N + r0.random()) % 1)); A[h0:min(h1, L), cx, :3] = np.where(A[h0:min(h1, L), cx, 3:] > 0, np.array(METAL[3]), A[h0:min(h1, L), cx, :3])
        I = Image.fromarray(A); im.paste(I, (x - 80, y - bas + round(fond * ch)), I)
    out = np.array(dedans); src = np.array(im); out[B] = src[B]; im.paste(Image.fromarray(out)); d = ImageDraw.Draw(im)
    # le bain d'or au ras du seuil
    n2 = bruit(35, 14, 4, 3); v = 2.8 + 1.5 * np.sin(n2 * 12 + a) + .8 * np.sin(XX / 9 - a * 2); nv = 164 - 2 * min(1, fond * 2) + .8 * np.sin(XX / 11 + a * 2); peint(im, plages(np.clip(np.round(v), 0, 5).astype(int), 1), METAL, B & (YY >= nv)); d = ImageDraw.Draw(im)
    d.rectangle((SX - 92, FY, SX + 92, FY + 7), fill=FEU[4]); d.line((SX - 92, FY, SX + 92, FY), fill=METAL[3]); d.line((SX - 92, FY + 1, SX + 92, FY + 1), fill=FEU[7]); d.line((SX - 92, FY + 7, SX + 92, FY + 7), fill=FEU[1])
    for x in range(SX - 92, SX + 92, 23): d.line((x, FY + 2, x, FY + 7), fill=FEU[1])
    coulee(im, t, min(1, .25 + fond * 1.6))

def coulee(im, t, deb):                 # l'or déborde, tombe du seuil et vient vers nous dans sa rigole
    y = YY; a = TAU * t / N; w = np.where(y < 196, 9 * deb + 2 + .8 * np.sin(y / 3. - a * 4), (10 + (y - 196) * 1.15) * (.45 + .55 * deb) + 1.5 * np.sin(y / 4. + a)); cx = SX + np.where(y < 196, 0, 5 * np.sin((y - 196) / 14.)); m = (y >= FY - 1) & (np.abs(XX - cx) < w); bord = (y >= 194) & (np.abs(XX - cx) < w + 4) & ~m
    v = 3.2 + 1.3 * np.sin(bruit(39, 5, 16, 3) * 13 - y / 5. + a * 3) - 1.6 * (np.abs(XX - cx) / w) ** 3; A = np.array(im); A[bord] = FEU[1]; A[bord & (np.abs(XX - cx) > w + 2.6)] = FEU[6]; im.paste(Image.fromarray(A)); peint(im, np.clip(np.round(v), 0, 5).astype(int), METAL, m)
    d = ImageDraw.Draw(im); r = random.Random(4)
    for _ in range(14):                 # les éclaboussures, au pied de la chute
        p, u = r.random(), r.uniform(-1, 1); f = (t / N * 3 + p) % 1; d.point((SX + u * (8 + 16 * f), 195 - 26 * f * (1 - f) * r.uniform(.5, 1.6)), fill=METAL[4])

def soufflet(im, t):                    # à gauche, le grand soufflet qui respire
    d = ImageDraw.Draw(im); a = 5 + 5 * s_(t, 2); q = lambda f, v: (138 - 82 * f, v)
    d.line((62, 208, 62, 172), fill=FEU[0], width=5); d.line((108, 208, 108, 178), fill=FEU[0], width=5); d.line((111, 208, 111, 178), fill=FEU[5])
    haut, bas = [(134, 160), (112, 154 - a * .5), (52, 142 - a * 2)], [(134, 166), (112, 172), (52, 180)]; d.polygon(haut + bas[::-1], fill=FEU[1])
    for k in range(1, 7): f = k / 7; x = 112 - 60 * f; y0 = 154 - a * .5 + (-12 - a * 1.5) * f; y1 = 172 + 8 * f; d.line((x, y0, x + 4, (y0 + y1) / 2, x, y1), fill=FEU[3 if k > 3 else 4], width=2)
    d.line(haut, fill=FEU[0], width=5); d.line([(u, v - 2) for u, v in haut], fill=FEU[5]); d.line(bas, fill=FEU[0], width=5); d.line([(52, 142 - a * 2), (30, 136 - a * 2.6)], fill=FEU[0], width=4); d.line([(52, 139 - a * 2), (30, 133 - a * 2.6)], fill=FEU[4]); d.polygon([(132, 158), (150, 161), (150, 166), (132, 169)], fill=FEU[5])

def forgeron(im, t):
    d = ImageDraw.Draw(im); k = 1.12; x, y = 366, 207; p, l = poly(d, x, y, k); F = formes(t); b = .8 * s_(t, 1); h = lambda pts: [(u, v + b) for u, v in pts]
    d.ellipse((x - 22, y - 4, x + 44, y + 5), fill=NOIR)
    for u, v in ((-1, 0), (1, 0), (0, -1)): corps(*poly(d, x + u, y + v, k), NOIR, k, t)
    p(F['jambe2'], c('170f1c')); p(F['jambe'], c('33202c')); p([(-13, -26), (-7, -26), (-9, 0), (-15, 0), (-11, -5)], c('7d4030')); p(F['buste'], c('38212c')); p(h([(4, -69), (7, -69), (16, -61), (18, -44), (15, -22), (8, -22), (10, -46)]), c('1f1420'))
    p(F['bras2'], c('a45c3c')); l(F['bras2'][3:] + [F['bras2'][0]], c('eba66a'))
    p(F['tablier'], c('6b3a2a')); p(h([(-15, -56), (-11, -58), (-10, -40), (-9, -10), (-15, -10), (-15, -28), (-17, -42)]), c('b0673a')); l(h([(-15, -56), (-17, -42), (-15, -28), (-15, -10)]), c('eba643')); l(h([(-16, -34), (16, -35)]), NOIR)
    p(F['tete'], c('7a4334')); p(h([(-12, -72), (-13, -81), (-10, -88), (-5, -89), (-4, -72)]), c('d08a58')); p(F['nez'], c('f0b878')); l(h([(-11, -80), (-8, -80)]), NOIR); l(h([(-13, -83), (-7, -83)]), c('e6dccb')); p(h([(1, -80), (4, -80), (4, -75), (1, -75)]), c('a05a42'))
    p(F['bonnet'], c('3a2226')); p(h([(-13, -82), (-11, -89), (-3, -93), (-4, -87), (-5, -83)]), c('7a4a32')); l(h([(-13, -82), (-11, -89), (-3, -93)]), c('d9945a'))
    p(F['barbe'], c('8d8088')); p(h([(-13, -74), (-18, -67), (-16, -59), (-9, -54), (-8, -64), (-7, -73)]), c('dcc4a0')); l(h([(-13, -72), (-13, -60)]), c('b09a86')); l(h([(-4, -70), (-6, -58)]), c('6a5f6c'))
    l(F['baton'], NOIR, 4); l(F['baton'], c('7a4a34'), 2); l([F['baton'][1], (-30, F['baton'][1][1] - 11)], c('eba643'))
    p(F['manche'], c('4a2a34')); l(h([(0, -67), (-3, -56), (-1, -46)]), c('b0673a')); p(F['bras'], c('b56a42')); l([F['bras'][0], F['bras'][5], F['bras'][4]], c('eba66a')); l(h([(-1, -47), (7, -44)]), c('d9b48a'), 2)
    for u, v in ((-15, -51), (-29, -48)): p([(u - 3, v - 4), (u + 3, v - 5), (u + 4, v + 2), (u - 2, v + 4)], c('dc9459')); l([(u - 3, v - 4), (u + 3, v - 5)], c('f6c890'))

@functools.lru_cache(None)
def tresors():
    """Les mêmes objets que sur les planches d'avant, penchés ; chacun sur sa petite image, le bas au centre."""
    v = lambda: Image.new('RGBA', (160, 160)); e = v(); d = ImageDraw.Draw(e); S = [c(x) for x in ('1a2236', '4a5f7c', '8da3ae', 'dfe8e4')]
    x = 80; d.rectangle((x - 5, 40, x + 5, 150), fill=NOIR); d.rectangle((x - 4, 40, x - 1, 150), fill=S[2]); d.rectangle((x + 1, 40, x + 4, 150), fill=S[1]); d.line((x - 4, 40, x - 4, 150), fill=S[3]); d.line((x, 40, x, 150), fill=OR[3])
    d.rectangle((x - 17, 32, x + 17, 40), fill=NOIR); d.rectangle((x - 16, 33, x + 16, 39), fill=OR[2]); d.line((x - 16, 33, x + 16, 33), fill=OR[4]); d.line((x - 16, 34, x + 16, 34), fill=OR[3]); d.line((x - 16, 39, x + 16, 39), fill=OR[1])
    d.rectangle((x - 4, 14, x + 4, 32), fill=NOIR); d.rectangle((x - 3, 14, x + 3, 32), fill=OR[0]); [d.line((x - 3, yy, x + 3, yy - 2), fill=OR[1]) for yy in range(17, 33, 4)]; d.ellipse((x - 7, 2, x + 7, 15), fill=NOIR); d.ellipse((x - 6, 3, x + 6, 14), fill=OR[2]); d.ellipse((x - 5, 4, x + 1, 9), fill=OR[4])
    g = v(); P5.coupe(ImageDraw.Draw(g), 80, 110, .84, 45); b = v(); g0 = P6.RX, P6.RY; P6.RX, P6.RY = 21, 19; P6.cadran.cache_clear(); s = P6.cadran(); P6.RX, P6.RY = g0; P6.cadran.cache_clear(); b.paste(s, (45, 48), s); n = c('d8344a'); dd = ImageDraw.Draw(b); dd.polygon([(69, 88), (78, 78), (82, 82)], fill=n); dd.polygon([(90, 73), (78, 78), (82, 82)], fill=c('c9dbe2')); dd.rectangle((79, 79, 81, 81), fill=OR[3])
    return e.rotate(-13, 0, center=(80, 80)), g.rotate(-6, 0, center=(80, 80)), b

def premier_plan(im, t):
    d = ImageDraw.Draw(im); x, y = 436, 224      # l'enclume et son billot, à contre-jour
    d.polygon([(x - 24, y), (x - 20, y - 20), (x + 24, y - 20), (x + 28, y)], fill=FEU[2]); d.line((x - 24, y, x - 20, y - 20), fill=FEU[5])
    d.polygon([(x - 46, y - 43), (x - 20, y - 46), (x + 34, y - 46), (x + 34, y - 38), (x + 12, y - 33), (x + 10, y - 27), (x + 20, y - 20), (x - 20, y - 20), (x - 10, y - 27), (x - 13, y - 33), (x - 26, y - 37)], fill=FEU[1]); d.line((x - 46, y - 43, x - 20, y - 46, x + 30, y - 46), fill=FEU[7]); d.line((x - 46, y - 43, x - 26, y - 37, x - 13, y - 33, x - 10, y - 27, x - 20, y - 20), fill=FEU[5])
    r = random.Random(12)               # les étincelles
    for _ in range(60):
        a, p, v, w = SX + r.gauss(0, 46), r.random(), r.choice((1, 1, 2)), r.uniform(4, 16); f = (t / N * v + p) % 1; yy = 160 - 160 * f; xx = a + w * math.sin(f * 7 + p * 9) + (a - SX) * f
        if f < .9: d.point((xx, yy), fill=METAL[4] if f < .35 else FEU[7] if f < .65 else FEU[6])

def image(t, fond=.14):
    im = Image.new('RGB', (W, HI), FEU[0]); paon(im, t, min(1, fond)); sol(im, t); soufflet(im, t); four(im, t, fond); forgeron(im, t); premier_plan(im, t); out = Image.new('RGB', (W, P.H), c('05060e')); out.paste(im, (0, 0)); return out
TEXTE = ("« Un paon d'or pour l'Empereur ! »", "On fondit les trois trésors en un seul, et l'on s'en remit au forgeron.")
def film():
    """Les trésors sombrent pendant qu'on lit ; à la fin, il ne reste que l'or."""
    T = 175
    for f in range(T):
        u = min(1, max(0, (f - 26) / 108)); u = u * u * (3 - 2 * u); yield P.fondu(P.ecrire(image(f % N, u * 1.3), int((f - 14) * 1.5), TEXTE), min(1, f / 14, (T - 1 - f) / 14))
if __name__ == '__main__':
    if sys.argv[1:2] == ['film']: P.encode(os.path.join(P.ICI, 'planche7'), film())      # pas de boucle : les trésors disparaissent
    else: P.sortir('planche7', image, TEXTE)
