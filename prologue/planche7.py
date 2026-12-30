"""Le prologue, planche 7 : la forge. Les trois trésors s'enfoncent dans l'or ; un petit forgeron remue, son ombre emplit le mur.
Un quatrième plan : dedans, au ras du creuset, la lumière vient d'en bas. python3 prologue/planche7.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P, planche5 as P5, planche6 as P6
from planche4 import W, HI, N, TAU, c, OR, XX, YY, bruit, plages, peint
FEU = [c(x) for x in ('0a0812', '160d19', '28131f', '431d25', '672c27', '96472a', 'c56f30', 'eba643')]
METAL = [c(x) for x in ('b45a1c', 'd8862a', 'f2b23c', 'fbd35e', 'fff0a4', 'fffbe2')]
NOIR = c('070610'); CX, CY, RX, RY = 178, 160, 96, 21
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

def mur(im, t):
    v0 = feu(t); d = np.hypot((XX - CX) / 1.25, (YY - CY) * 1.05); R = ((YY + 4) // 17).astype(int); X = XX.astype(int) + (R % 2) * 15 + (R * 7) % 11
    g = np.random.default_rng(3).normal(0, .42, (20, 40)); ton = g[R, (X // 29) % 40]; joint = ((YY + 4) % 17 < 1) | (X % 29 < 1); haut = (YY + 4) % 17 == 1
    v = 6.9 + v0 * .28 - 5.9 * np.clip(d / 300, 0, 1) ** .72 + ton + (bruit(21, 26, 9, 4) - .5) * 1.9
    om = Image.new('1', (W, HI)); q = 2.6 + .035 * v0; p, l = poly(ImageDraw.Draw(om), 396 + 2 * v0, 252, q); corps(p, l, 1, q, t); o = np.array(om)
    v = np.where(o, v * .16, v); v = np.where(joint, v - 1.1, v); v = np.where(haut & ~joint, v + .35, v)
    peint(im, plages(np.clip(np.round(v), 0, 6).astype(int), 1), FEU)
    sol = 200 + (XX - 178) * .006; s = 4.6 - np.abs(XX - 178) / 62 + v0 * .25 + (bruit(27, 46, 5, 3) - .5) * 2.4 - np.where((YY.astype(int) - 200) % 9 == 8, 1.2, 0); s = np.where(YY < sol + 1.4, s + 1.2, s); s = np.where(o, s * .4, s); peint(im, plages(np.clip(np.round(s), 0, 6).astype(int), 1), FEU, YY >= sol)      # le sol dallé

@functools.lru_cache(None)
def modele():
    """Le paon visé, peint sur un grand parchemin : la roue ouverte, tout en or. C'est ce que l'Empereur attend."""
    w, h = 92, 88; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); C = [c(v) for v in ('3a1f1c', '7a4a2e', 'b07c4c', 'cf9f68', 'e6c08a')]; Q = [c(v) for v in ('123c48', '1f6a70', '56b0a0')]
    d.polygon([(3, 5), (89, 3), (87, 40), (90, 82), (60, 85), (30, 83), (4, 86), (6, 45)], fill=C[3]); d.polygon([(3, 5), (12, 5), (14, 45), (12, 85), (4, 86), (6, 45)], fill=C[4]); d.polygon([(78, 4), (89, 3), (87, 40), (90, 82), (80, 83), (82, 40)], fill=C[2])
    d.rectangle((1, 1, 90, 5), fill=C[0]); d.line((1, 1, 90, 1), fill=FEU[5]); d.rectangle((3, 83, 88, 86), fill=C[0]); d.line((3, 87, 88, 87), fill=FEU[6]); d.line((46, 7, 46, 80), fill=C[2]); d.arc((5, 13, 87, 95), 200, 340, fill=C[2])     # les traits du dessinateur
    ox, oy = 46, 62
    for rang, (ray, n, g) in enumerate(((43, 13, 5), (32, 11, 4.4), (22, 8, 3.6))):           # trois rangs de plumes, un œil au bout de chacune
        for k in range(n):
            a = math.pi * (.02 + .96 * k / (n - 1)); x, y = ox + ray * .86 * math.cos(a), oy - ray * math.sin(a); u, v = math.sin(a) * g * .55, math.cos(a) * g * .55
            d.polygon([(ox, oy), (x - u, y - v), (x + u, y + v)], fill=OR[1 if k % 2 else 2]); d.line((ox, oy, x, y), fill=OR[0])
            d.ellipse((x - g, y - g, x + g, y + g), fill=OR[0]); d.ellipse((x - g + 1, y - g + 1, x + g - 1, y + g - 1), fill=OR[3 if math.cos(a) < .3 else 2]); q = g * .5; d.ellipse((x - q, y - q, x + q, y + q), fill=Q[1]); d.point((x, y), fill=Q[0]); d.point((x - 1, y - 1), fill=Q[2])
    d.polygon([(39, 70), (37, 62), (40, 54), (43, 48), (42, 40), (44, 35), (48, 34), (51, 38), (50, 47), (53, 54), (55, 62), (53, 70), (46, 74)], fill=OR[0]); d.polygon([(40, 69), (39, 62), (42, 54), (45, 48), (44, 40), (46, 36), (48, 36), (49, 39), (48, 48), (51, 55), (53, 62), (51, 69), (46, 72)], fill=OR[3]); d.polygon([(41, 68), (40, 62), (43, 54), (45, 49), (45, 58), (44, 70)], fill=OR[4]); d.polygon([(49, 55), (51, 55), (53, 62), (51, 69), (48, 71)], fill=OR[2])
    d.polygon([(51, 38), (55, 40), (50, 41)], fill=OR[0]); d.point((48, 38), fill=C[0]); d.line((40, 60, 46, 63, 52, 60), fill=OR[1]); d.line((41, 65, 46, 68, 51, 65), fill=OR[1])
    for x in (42, 46, 50): d.line((47, 35, x, 29), fill=OR[0]); d.rectangle((x - 1, 27, x, 28), fill=Q[1])
    for x in (43, 49): d.line((x, 73, x, 79), fill=OR[0]); d.line((x - 2, 79, x + 2, 79), fill=OR[0])
    return im
def poutres(im, t):
    d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (W, 0), (W, 12), (0, 16)], fill=FEU[1]); d.line((0, 16, W, 12), fill=FEU[4]); d.line((0, 17, W, 13), fill=NOIR)
    for x in (-6, 126, 292, 440): d.polygon([(x, 0), (x + 20, 0), (x + 17, 26), (x + 3, 26)], fill=FEU[0]); d.line((x + 3, 26, x + 17, 26), fill=FEU[5]); d.line(((x + 17, 26, x + 20, 0) if x < CX else (x + 3, 26, x, 0)), fill=FEU[3])
    # la nuit, par une lucarne ; dehors il fait froid
    d.rectangle((16, 34, 50, 66), fill=NOIR); d.rectangle((19, 37, 47, 63), fill=P.CIEL[3]); d.polygon([(19, 63), (19, 55), (28, 50), (36, 56), (47, 52), (47, 63)], fill=P.CIEL[5]); d.line((33, 37, 33, 63), fill=NOIR, width=2); d.line((19, 50, 47, 50), fill=NOIR, width=2); d.line((16, 67, 50, 67), fill=FEU[5])
    for x, y in ((23, 41), (29, 45), (40, 40), (44, 46)): d.point((x, y), fill=P.CIEL[7])
    b = modele(); im.paste(b, (190 + round(.6 * s_(t, 1)), 16), b); d = ImageDraw.Draw(im)
    d.line((0, 84, 56, 84), fill=NOIR, width=3); d.line((0, 86, 56, 86), fill=FEU[5])           # les outils, au râtelier
    for x, s in ((8, 0), (26, 1), (44, 2)):
        d.line((x, 86, x, 118), fill=NOIR, width=2); d.line((x + 1, 88, x + 1, 118), fill=FEU[4])
        if s == 0: d.rectangle((x - 6, 114, x + 7, 122), fill=NOIR); d.line((x + 7, 114, x + 7, 122), fill=FEU[6]); d.line((x - 6, 122, x + 7, 122), fill=FEU[5])
        elif s == 1: d.line((x, 98, x - 4, 112, x - 1, 124), fill=NOIR, width=2); d.line((x, 98, x + 4, 112, x + 1, 124), fill=NOIR, width=2); d.line((x + 5, 110, x + 5, 114), fill=FEU[6])
        else: d.polygon([(x - 3, 112), (x + 4, 112), (x + 7, 128), (x - 5, 128)], fill=NOIR); d.line((x + 4, 112, x + 7, 128), fill=FEU[6])

def forgeron(im, t):
    d = ImageDraw.Draw(im); k = 1.2; x, y = 318, 211; p, l = poly(d, x, y, k); F = formes(t); b = .8 * s_(t, 1); h = lambda pts: [(u, v + b) for u, v in pts]
    d.ellipse((x - 22, y - 4, x + 44, y + 5), fill=NOIR)
    for u, v in ((-1, 0), (1, 0), (0, -1)): corps(*poly(d, x + u, y + v, k), NOIR, k, t)
    p(F['jambe2'], c('170f1c')); p(F['jambe'], c('33202c')); p([(-13, -26), (-7, -26), (-9, 0), (-15, 0), (-11, -5)], c('7d4030')); p(F['buste'], c('38212c')); p(h([(4, -69), (7, -69), (16, -61), (18, -44), (15, -22), (8, -22), (10, -46)]), c('1f1420'))
    p(F['bras2'], c('a45c3c')); l(F['bras2'][3:] + [F['bras2'][0]], c('eba66a'))
    p(F['tablier'], c('6b3a2a')); p(h([(-15, -56), (-11, -58), (-10, -40), (-9, -10), (-15, -10), (-15, -28), (-17, -42)]), c('b0673a')); l(h([(-15, -56), (-17, -42), (-15, -28), (-15, -10)]), c('eba643')); l(h([(-16, -34), (16, -35)]), NOIR)
    p(F['tete'], c('7a4334')); p(h([(-12, -72), (-13, -81), (-10, -88), (-5, -89), (-4, -72)]), c('d08a58')); p(F['nez'], c('f0b878')); l(h([(-11, -80), (-8, -80)]), NOIR); l(h([(-13, -83), (-7, -83)]), c('e6dccb')); p(h([(1, -80), (4, -80), (4, -75), (1, -75)]), c('a05a42'))
    p(F['bonnet'], c('5a2230')); p(h([(-13, -82), (-11, -89), (-3, -93), (-4, -87), (-5, -83)]), c('9c3a3e')); l(h([(-13, -82), (-11, -89), (-3, -93)]), c('e08a5a'))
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
    g = v(); P5.coupe(ImageDraw.Draw(g), 80, 110, .92, 45); b = v(); g0 = P6.RX, P6.RY; P6.RX, P6.RY = 26, 22; P6.cadran.cache_clear(); s = P6.cadran(); P6.RX, P6.RY = g0; P6.cadran.cache_clear(); b.paste(s, (45, 48), s); n = c('d8344a'); dd = ImageDraw.Draw(b); dd.polygon([(67, 90), (78, 78), (82, 82)], fill=n); dd.polygon([(91, 71), (78, 78), (82, 82)], fill=c('c9dbe2')); dd.rectangle((79, 79, 81, 81), fill=OR[3])
    return e.rotate(17, 0, center=(80, 80)), g.rotate(-19, 0, center=(80, 80)), b

def creuset(im, t, fond):
    d = ImageDraw.Draw(im); v0 = feu(t)
    d.polygon([(CX - RX - 7, CY), (CX + RX + 7, CY), (CX + RX - 2, CY + 40), (CX + RX - 22, HI), (CX - RX + 22, HI), (CX - RX + 2, CY + 40)], fill=FEU[0]); d.ellipse((CX - RX - 7, CY - RY - 6, CX + RX + 7, CY + RY + 8), fill=NOIR); d.ellipse((CX - RX - 5, CY - RY - 5, CX + RX + 5, CY + RY + 5), fill=FEU[4]); d.ellipse((CX - RX - 2, CY - RY - 2, CX + RX + 2, CY + RY + 2), fill=FEU[2])
    e = np.hypot((XX - CX) / RX, (YY - CY) / RY); m = e < 1; a = TAU * t / N; n1, n2 = bruit(33, 34, 9, 3), bruit(35, 20, 6, 3)
    v = 2.6 + 1.2 * np.sin(n1 * 13 + a + e * 2) + .9 * np.sin(n2 * 11 - a * 2) + (1 - e) * .9 - np.where((e > .93) & (YY < CY), 1.6, 0); peint(im, plages(np.clip(np.round(v), 0, 5).astype(int), 1), METAL, m)
    for o, (x, y, bas, ch, inc) in zip(tresors(), ((118, 157, 100, 74, 0), (180, 154, 92, 64, 0), (240, 159, 92, 46, 0))):     # chacun coule derrière sa ligne de flottaison
        chute = round(fond * ch + 1.2 * s_(t, 1, x)); ys = y + 1; A = np.array(o); ligne = bas - chute; A[max(0, ligne):, :, 3] = 0; lig = max(0, ligne - 1)
        chaud = np.arange(160)[:, None] > ligne - 5 ; r_ = A[..., 3] > 0; A[r_ & chaud] = METAL[2] + (255,); A[(r_ & (np.arange(160)[:, None] > ligne - 4))] = METAL[4] + (255,)
        larg = np.nonzero(A[lig, :, 3])[0]; B = Image.fromarray(A); im.paste(B, (x - 80, ys - ligne), B); d = ImageDraw.Draw(im)
        if len(larg):
            avant = im.copy()
            g0, g1 = x - 80 + larg.min(), x - 80 + larg.max()
            for k in range(3): w = 3 + 5 * ((k + t / N * 3) % 3); d.arc((g0 - w, ys - 3 - w * .28, g1 + w, ys + 3 + w * .28), 0, 180, fill=METAL[5 if k == 0 else 4])
            im.paste(avant, (0, 0), Image.fromarray(((e >= .97) * 255).astype(np.uint8))); d = ImageDraw.Draw(im)      # rien ne sort du creuset
    r = random.Random(2)                # les bulles
    for _ in range(9):
        x, y, p = CX + r.uniform(-.8, .8) * RX, CY + r.uniform(.1, .7) * RY, r.random(); f = (t / N * 2 + p) % 1
        if abs((x - CX) / RX) ** 2 + ((y - CY) / RY) ** 2 < .8 and f < .5: R = 1 + 5 * f; d.ellipse((x - R, y - R * .7, x + R, y + R * .7), outline=METAL[5], fill=METAL[3])
    # le bord de devant, épais, qui rougeoie ; la fonte, ses rivets, son anneau
    d.arc((CX - RX - 5, CY - RY - 5, CX + RX + 5, CY + RY + 5), 0, 180, fill=FEU[7], width=3); d.arc((CX - RX - 6, CY - RY - 1, CX + RX + 6, CY + RY + 10), 4, 176, fill=FEU[5], width=2)
    d.arc((CX - RX - 5, CY + 4, CX + RX + 5, CY + RY + 32), 12, 168, fill=FEU[2], width=2)
    for k in range(9): an = math.pi * (.14 + .72 * k / 8); x, y = CX + (RX + 2) * math.cos(an), CY + 6 + (RY + 6) * math.sin(an); d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=FEU[3]); d.point((x - 1, y - 1), fill=FEU[6])
    d.polygon([(CX - RX - 7, CY + 4), (CX - RX + 3, CY + 12), (CX - RX + 26, HI), (CX - RX + 21, HI), (CX - RX + 1, CY + 40)], fill=FEU[4]); d.polygon([(CX + RX + 7, CY + 4), (CX + RX - 3, CY + 12), (CX + RX - 26, HI), (CX + RX - 21, HI), (CX + RX - 1, CY + 40)], fill=FEU[3])

def flammes(im, t):
    d = ImageDraw.Draw(im); r = random.Random(9); L = [(r.uniform(-116, 116), r.uniform(14, 36), r.random() * TAU, r.choice((2, 3, 3, 4))) for _ in range(44)]
    for k, (ton, h) in enumerate(((FEU[5], 1.), (FEU[7], .7), (METAL[4], .4))):
        for x, g, p, v in L:
            z = 1 if abs(x) > 74 else .42; H = g * h * z * (1 + .28 * s_(t, v, p)); w = 7 * h; u = 3 * s_(t, v, p + 1); a = CX + x; d.polygon([(a - w, HI), (a - w * .8, HI - H * .4), (a + u, HI - H), (a + w * .8, HI - H * .35), (a + w, HI)], fill=ton)

def premier_plan(im, t):
    d = ImageDraw.Draw(im); x, y = 420, 224      # l'enclume et son billot, à contre-jour
    d.polygon([(x - 26, y), (x - 22, y - 22), (x + 24, y - 22), (x + 28, y)], fill=FEU[0]); d.line((x - 26, y, x - 22, y - 22), fill=FEU[5])
    d.polygon([(x - 48, y - 47), (x - 20, y - 50), (x + 34, y - 50), (x + 34, y - 41), (x + 12, y - 36), (x + 10, y - 29), (x + 20, y - 22), (x - 20, y - 22), (x - 10, y - 29), (x - 13, y - 36), (x - 26, y - 40)], fill=NOIR); d.line((x - 48, y - 47, x - 20, y - 50, x + 30, y - 50), fill=FEU[7]); d.line((x - 48, y - 47, x - 26, y - 40, x - 13, y - 36, x - 10, y - 29, x - 20, y - 22), fill=FEU[5])
    d.line((x - 4, y - 53, x + 26, y - 56), fill=c('3a2226'), width=3); d.line((x - 4, y - 54, x + 26, y - 57), fill=FEU[5]); d.rectangle((x - 12, y - 60, x - 3, y - 51), fill=NOIR); d.line((x - 12, y - 60, x - 12, y - 51), fill=FEU[7]); d.line((x - 12, y - 60, x - 3, y - 60), fill=FEU[5])
    r = random.Random(12)               # les étincelles
    for _ in range(46):
        a, p, v, w = CX + r.gauss(0, 60), r.random(), r.choice((1, 1, 2)), r.uniform(4, 16); f = (t / N * v + p) % 1; yy = 158 - 150 * f; xx = a + w * math.sin(f * 7 + p * 9) + 26 * f
        if f < .9: d.point((xx, yy), fill=METAL[4] if f < .35 else FEU[7] if f < .65 else FEU[6]); 
        if f < .3: d.point((xx, yy + 1), fill=METAL[3])

@functools.lru_cache(None)
def fond_(t):
    im = Image.new('RGB', (W, HI)); mur(im, t); poutres(im, t); forgeron(im, t); return im
def image(t, fond=.18):
    im = fond_(t).copy(); creuset(im, t, fond); flammes(im, t); premier_plan(im, t); out = Image.new('RGB', (W, P.H), c('05060e')); out.paste(im, (0, 0)); return out
TEXTE = ("« Un paon d'or pour l'Empereur ! »", "On fondit les trois trésors en un seul, et l'on s'en remit au forgeron.")
def film():
    """Les trésors sombrent pendant qu'on lit ; à la fin, il ne reste que l'or."""
    T = 175
    for f in range(T):
        u = min(1, max(0, (f - 26) / 108)); u = u * u * (3 - 2 * u); yield P.fondu(P.ecrire(image(f % N, u * 1.45), int((f - 14) * 1.5), TEXTE), min(1, f / 14, (T - 1 - f) / 14))
if __name__ == '__main__':
    if sys.argv[1:2] == ['film']: P.encode(os.path.join(P.ICI, 'planche7'), film())      # pas de boucle : les trésors disparaissent
    else: P.sortir('planche7', image, TEXTE)
