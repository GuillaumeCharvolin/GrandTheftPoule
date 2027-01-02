"""Le prologue, planche 9 : la flotte. En plein jour, de loin : les trois familles nobles en armure au bord de la falaise,
les paysans derrière elles ; huit vaisseaux au paon tiennent la moitié de l'horizon.
python3 prologue/planche9.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P
from planche4 import W, HI, N, TAU, c, XX, YY, bruit, plages, peint
from planche7 import s_
from planche8 import piece
import emblemes
CIEL = [c(x) for x in ('3f4a63', '4f6480', '5f86a0', '79a9b8', '9cc6c8', 'c4dcd0', 'e8ead2', 'fbf6e0')]
MER = [c(x) for x in ('12304a', '17425c', '1f5a70', '2f7884', '4f9c9a', '8cc4b4', 'dcecd4')]
ROC = [c(x) for x in ('2a2838', '46404c', '6b5f60', '95857a', 'c2b096', 'ead9b4')]
HERBE = [c(x) for x in ('1f3a34', '2f5a3c', '4a7c42', '7aa24c', 'b4c662')]
BRUME = c('8fb0b8'); HZ = 112; NOIR = c('0b0c18')
mel = lambda a, b, u: tuple(round(p + (q - p) * u) for p, q in zip(a, b))

@functools.lru_cache(None)
def fond():
    im = Image.new('RGB', (W, HI)); n = bruit(91, 95, 34, 5); n2 = bruit(92, 60, 14, 4)
    masse = np.clip((n - .44) * 8, 0, 1); bord = np.clip((n - np.roll(n, (4, 3), (0, 1))) * 24, -1.2, 1.6); orage = np.clip(1.15 - np.hypot((XX - 240) / 190, (YY - 40) / 90), 0, 1) * .8
    v = 2.2 + YY / 34 + masse * (2.2 + bord * 1.3) - orage * (2.4 + masse * 2.6) + (n2 - .5) * .8; peint(im, plages(np.clip(np.round(v), 0, 7).astype(int)), CIEL); return im
def mer(im, t):
    n = bruit(93, 34, 5, 4); n2 = bruit(94, 70, 9, 3); pr = (YY - HZ) / (HI - HZ); a = TAU * t / N
    v = 4.3 - pr * 3.4 + (n - .5) * 4.5 + .7 * np.sin(n2 * 16 + YY / 5 + a) ; peint(im, plages(np.clip(np.round(v), 0, 6).astype(int), 1), MER, YY >= HZ); d = ImageDraw.Draw(im); d.line((0, HZ, W, HZ), fill=CIEL[5])

def paon(d, x, y, r, o):                 # l'emblème de l'Empire : la roue, le corps, l'aigrette
    if r < 2.2: d.rectangle((x - 1, y - 1, x + (r > 1.4), y), fill=o[1]); return
    if r < 5:
        for q in range(5): a = math.pi * (.06 + .22 * q); d.line((x, y + r * .4, x + r * math.cos(a), y + r * .4 - r * 1.25 * math.sin(a)), fill=o[1])
        d.line((x, y - r * .5, x, y + r * .7), fill=o[2]); return
    n = 9 if r > 12 else 7
    for q in range(n):
        a = math.pi * (.02 + .96 * q / (n - 1)); ca, sa = math.cos(a), math.sin(a); u, v = x + r * ca, y + r * .3 - r * 1.05 * sa; w = r * .17
        d.polygon([(x, y + r * .5), (u - sa * w, v - ca * w), (u + sa * w, v + ca * w)], fill=o[0]); d.line((x, y + r * .4, u, v), fill=o[1]); d.ellipse((u - w * 1.15, v - w * 1.15, u + w * 1.15, v + w * 1.15), fill=o[1])
        if r > 12: d.ellipse((u - w * .5, v - w * .5, u + w * .5, v + w * .5), fill=o[3])
        else: d.point((u, v), fill=o[3])
    q = lambda *p: [(x + a * r, y + b * r) for a, b in p]
    d.polygon(q((-.2, .62), (-.24, .25), (-.1, -.02), (-.09, -.3), (0, -.42), (.1, -.32), (.09, -.02), (.24, .25), (.2, .62), (0, .8)), fill=o[2]); d.polygon(q((.09, -.33), (.24, -.25), (.09, -.22)), fill=o[1])
    if r > 12: d.line(q((-.2, .62), (-.24, .25), (-.1, -.02), (-.09, -.3), (0, -.42)), fill=o[4]); [d.line(q((0, -.4), (e, -.62)), fill=o[2]) for e in (-.1, 0, .1)]

def navire(im, t, x, y, k, u, ph):
    """Vu de l'avant. k : la taille ; u : la brume (0 tout près, 1 à l'horizon)."""
    d = ImageDraw.Draw(im); y = y + (round(.8 * s_(t, 1, ph))); T = lambda h: mel(c(h), BRUME, u * .72); q = lambda *p: [(x + a * k, y + b * k) for a, b in p]
    V = [T(h) for h in ('3c1626', '641f2f', '8f2f38', 'b84c44')]; O = [T(h) for h in ('9a5a1e', 'e0a030', 'f7cf58', '1f6a70', 'fff0b0')]; B = [T(h) for h in ('140f1c', '2a1d2a', '4a3036', '7a4e40')]
    if k < .2:                           # à l'horizon : une voile, un éclat d'or
        d.line(q((0, -10), (0, -135)), fill=B[1]); [(d.polygon(q((-g, h), (-g - 5, b), (g + 5, b), (g, h)), fill=V[2]), d.polygon(q((3, h), (3, b), (g + 5, b), (g, h)), fill=V[1])) for g, h, b in ((29, -66, -16), (19, -104, -76), (11, -132, -114))]; d.polygon(q((-18, -14), (18, -14), (12, 0), (-12, 0)), fill=B[1]); d.point((x, y - 48 * k), fill=O[2]); return
    sil = Image.new('L', (W, HI)); ds = ImageDraw.Draw(sil); ds.polygon(q((-22, 1), (22, 1), (30, 12), (14, 30), (-16, 30), (-30, 12)), fill=1); A = np.array(im); M = (np.array(sil) > 0) & ((YY.astype(int) + (XX / 9).astype(int)) % 3 > 0); A[M] = (A[M] * .55).astype(np.uint8); im.paste(Image.fromarray(A)); d = ImageDraw.Draw(im)        # le reflet
    lw = max(1, round(1.6 * k))
    def voile(cx, haut, bas, wh, wb, em, dos=0):
        g = 2.2 * s_(t, 1, ph + haut) ; pts = q((cx - wh, haut), (cx + wh, haut), (cx + wb * .96, (haut + bas) / 2), (cx + wb, bas), (cx + wb * .5, bas - 4 + g * .3), (cx, bas - 5.5 + g * .3), (cx - wb * .5, bas - 4 + g * .3), (cx - wb, bas), (cx - wb * .96, (haut + bas) / 2)); d.polygon(pts, fill=V[max(0, 2 - dos)])
        d.polygon(q((cx - wh, haut), (cx - wh * .5, haut), (cx - wb * .62, bas - 4), (cx - wb, bas), (cx - wb * .96, (haut + bas) / 2)), fill=V[3 - dos]); d.polygon(q((cx + wh * .45, haut), (cx + wh, haut), (cx + wb * .96, (haut + bas) / 2), (cx + wb, bas), (cx + wb * .5, bas - 4)), fill=V[max(0, 1 - dos)])
        if k > .45: d.line(pts[2:8], fill=V[0]); d.line(q((cx - wh * .15, haut + 1), (cx - wb * .2, bas - 6)), fill=V[max(0, 1 - dos)])
        d.line(q((cx - wh - 3, haut), (cx + wh + 3, haut)), fill=B[0], width=lw)
        if em: paon(d, *q((cx, (haut + bas) / 2 - 1))[0], em * k, O)
    for cx in (-30, 31):                 # les mâts de derrière
        d.line(q((cx, -20), (cx, -118)), fill=B[0], width=lw); voile(cx, -62, -28, 17, 21, 0, 1); voile(cx, -90, -63, 13, 17, 7 if k > .4 else 0, 1); voile(cx, -110, -91, 9, 12, 0, 1)
    d.line(q((0, -14), (0, -142)), fill=B[0], width=max(1, round(2.6 * k)))
    voile(0, -132, -108, 13, 18, 6 if k > .4 else 0); voile(0, -106, -74, 20, 27, 11 if k > .4 else 9); voile(0, -72, -26, 29, 37, 18 if k > .4 else 21)
    for cx, h, l in ((0, -142, 1), (-30, -118, .7), (31, -118, .7)): w = 2 * s_(t, 2, ph + cx); d.polygon(q((cx, h), (cx - 24 * l, h + 3 + w), (cx - 17 * l, h + 5), (cx - 23 * l, h + 9 - w), (cx, h + 8)), fill=V[3])
    # la coque, l'étrave vers nous
    d.polygon(q((-27, -27), (-29, -17), (-22, -3), (-8, 3), (0, 5), (8, 3), (22, -3), (29, -17), (27, -27), (12, -23), (0, -30), (-12, -23)), fill=B[1]); d.polygon(q((-27, -27), (-29, -17), (-22, -3), (-8, 3), (0, 5), (0, -30), (-12, -23)), fill=B[2]); d.polygon(q((8, 3), (22, -3), (29, -17), (27, -27), (18, -24), (14, -10)), fill=B[0])
    d.line(q((-27, -27), (-12, -23), (0, -30), (12, -23), (27, -27)), fill=O[1], width=lw); d.line(q((-28, -17), (-12, -12), (0, -16), (12, -12), (28, -17)), fill=O[0]); d.line(q((0, -30), (0, 4)), fill=B[3], width=lw)
    if k > .4:
        for a in (-22, -16, -10, 10, 16, 22): e = q((a, -14 + abs(a) * -.12 + 3))[0]; r = max(1, 1.5 * k); d.rectangle((e[0] - r, e[1] - r, e[0] + r, e[1] + r), fill=B[0]); d.point(e, fill=O[1])
        paon(d, *q((0, -27))[0], 8 * k, O)     # la figure de proue
    w = .8 * s_(t, 2, ph); d.line(q((-26, 0 + w), (-12, 5), (0, 7 + w), (12, 5), (26, 0 - w)), fill=mel(MER[6], BRUME, u * .5), width=lw); d.line(q((-32, 5 - w), (-18, 9)), fill=MER[5]); d.line(q((16, 9), (34, 4 + w)), fill=MER[5])

def flotte():                            # huit, sur la moitié de l'horizon, le plus grand au milieu
    return sorted([(124, 119, .24, .34), (157, 121, .27, .28), (191, 120, .28, .26), (226, 124, .34, .16), (263, 121, .3, .24), (297, 121, .28, .27), (330, 120, .27, .29), (360, 118, .23, .36)], key=lambda q: q[2])
BORD = [(0, 160), (60, 163), (130, 167), (200, 171), (262, 175), (306, 178), (322, 182)]
sol_y = lambda x: P.lisse(BORD, x)
def falaise(im):
    m = Image.new('1', (W, HI)); ImageDraw.Draw(m).polygon(BORD + [(318, 188), (324, 196), (313, 204), (318, 214), (306, 224), (0, 224)], fill=1); M = np.array(m); L = np.interp(XX[0], [p[0] for p in BORD], [p[1] for p in BORD])[None]
    n = bruit(95, 9, 34, 4); n2 = bruit(96, 40, 10, 4); v = 2.7 + (n - .5) * 9 + (XX - 260) / 210 - (YY - L) / 40; peint(im, plages(np.clip(np.round(v), 0, 5).astype(int), 1), ROC, M)
    h = L + 25 + (bruit(97, 12, 40, 3) - .5) * 26 - np.clip((XX - 250) / 5, 0, 12); v = 2.6 + (n2 - .5) * 5 - (YY - L) / 14; peint(im, plages(np.clip(np.round(v), 0, 4).astype(int), 1), HERBE, M & (YY < h)); d = ImageDraw.Draw(im)
    d.line(BORD, fill=HERBE[4]); r = random.Random(3)
    for _ in range(170): x = r.uniform(0, 314); y = sol_y(x) + r.uniform(0, 20) * (x < 280); d.line((x, y, x + 1, y - 2), fill=HERBE[r.choice((1, 3, 4))])

PEAU = [c('8a4f3c'), c('d79a68')]
FAM = dict(ours=[c(x) for x in ('43182a', '7a2832', 'b04a40')], renard=[c(x) for x in ('1a332f', '2f5c42', '5f9152')], belette=[c(x) for x in ('2b2048', '4e3874', '8262aa')])
FER = [c(x) for x in ('3a4256', '6e7c90', 'a9b8c4', 'eef4f0')]
def chevalier(im, t, x, y, h, qui, chef, arme):      # la cuirasse, la cape de la famille ; les chefs gardent ce qui les fait reconnaître
    T = FAM[qui]; w = 1.6 * s_(t, 2, x * .3); g = 1.28 if qui == 'ours' else .92 if qui == 'belette' else 1
    def f(p, l):
        k = lambda *q: [(a * h * g, b * h) for a, b in q]
        if arme == 'lance': l(k((9, 0), (9, -52)), c('7a5434')); p(k((7.5, -51), (9, -59), (10.5, -51)), FER[3])
        p(k((-5, -30), (-1, -32), (0, -10), (-6 + w * .3, -3), (-15 + w, -5), (-11 + w * .5, -16)), T[1]); p(k((-5, -30), (-3, -31), (-7, -14), (-13 + w, -5), (-15 + w, -5), (-11 + w * .5, -16)), T[2])       # la cape au vent
        p(k((-4, -13), (0, -13), (0, 0), (-5, 0)), FER[1]); p(k((1, -13), (5, -13), (5, -2), (7, 0), (1, 0)), FER[0]); l(k((-4, -12), (-4, 0)), FER[2]); l(k((.5, -11), (.5, 0)), NOIR)
        p(k((-6, -12), (-5, -30), (5, -30), (7, -12)), T[1]); p(k((3, -12), (3, -30), (5, -30), (7, -12)), T[0]); p(k((-5, -22), (-5, -30), (5, -30), (6, -22)), FER[1]); p(k((-5, -22), (-5, -30), (0, -30), (-1, -22)), FER[2]); l(k((-6, -19), (6, -19)), c('d8a23a'))
        p(k((-7, -25), (-6, -31), (-1, -31), (0, -26)), FER[2]); l(k((-6, -31), (-2, -31)), FER[3])
        if qui == 'ours' and chef: p(k((-9, -22), (-9, -31), (-4, -36), (5, -36), (9, -30), (9, -22), (5, -26), (2, -21), (-1, -26), (-5, -21)), c('583527')); p(k((-9, -22), (-9, -31), (-4, -36), (-1, -36), (-3, -27), (-5, -21)), c('8d5a34'))
        if qui == 'renard' and chef: p(k((-7, -26), (-5, -33), (5, -33), (7, -27), (2, -25), (-3, -25)), c('b55c2a'))
        if chef and qui == 'ours': p(k((-4, -34), (-5, -41), (-1, -45), (4, -44), (6, -40), (5, -33)), c('583527')); p(k((4, -40), (7, -38), (5, -36)), PEAU[1]); l(k((-5, -41), (6, -41)), c('f2b23c'))
        elif chef and qui == 'renard': p(k((-3, -32), (-5, -38), (-2, -43), (3, -43), (5, -39), (3, -32)), c('9c4a22')); p(k((-4, -38), (-10 + w, -31), (-9 + w, -25), (-4, -31)), c('b55c2a')); p(k((3, -40), (6, -37), (4, -34)), PEAU[1]); l(k((-3, -41), (5, -40)), c('f2b23c'))
        else:
            p(k((-4, -31), (-5, -38), (-2, -42), (3, -42), (5, -38), (4, -31)), FER[1]); p(k((-4, -31), (-5, -38), (-2, -42), (0, -42), (-1, -31)), FER[2]); p(k((2, -38), (6, -37), (5, -33), (2, -34)), PEAU[1] if qui != 'ours' else FER[0]); l(k((-3, -41), (1, -42)), FER[3])
            if qui == 'belette' and chef: p(k((0, -42), (-5, -49), (-14 + w, -50), (-7, -43)), c('d6dcd8'))
            elif int(x) % 2: p(k((1, -42), (-3, -46), (-9 + w, -44), (-3, -41)), T[2])
        if arme == 'lance': p(k((0, -27), (4, -28), (10, -24), (9, -20), (2, -23)), FER[2]); p(k((7, -24), (11, -24), (11, -20), (7, -20)), FER[1])
        elif arme == 'epee': p(k((0, -28), (4, -29), (8, -22), (8, -18), (4, -20)), FER[2]); l(k((8, -20), (19, -30)), FER[3], 2 if chef else 1); l(k((8, -23), (11, -19)), c('d8a23a'))
        elif arme == 'ecu': p(k((3, -26), (12, -26), (12, -17), (7.5, -10), (3, -17)), T[1]); p(k((3, -26), (7, -26), (7, -11), (3, -17)), T[2]); l(k((3, -26), (12, -26), (12, -17), (7.5, -10), (3, -17), (3, -26)), c('d8a23a'))
    piece(im, x, y, f)
def porte(im, t, x, y, h, qui, ph, g=1):  # un chevalier qui tient l'étendard des deux mains, le drap au vent derrière lui
    def f(im, x, y):
        T = FAM[qui]; hx, hy = x + 9 * h, y - 64 * h; o = lambda u: 1.5 * math.sin(TAU * t / N * 2 + ph + u / 5) * u / 20; n = round(30 * h)
        def d_(p, l):
            l([(hx - x, 0), (hx - x, hy - y)], c('5c4030')); R = range(0, n + 1, max(1, n // 6)); H = [(hx - x - u, hy - y + 2 + o(u)) for u in R]; B_ = [(a, b + 17 * h - (2 if i == len(H) - 1 else 0)) for i, (a, b) in enumerate(H)]; m = ((H[-1][0] + 6 * h), (H[-1][1] + B_[-1][1]) / 2); p(H + [m] + B_[::-1], T[1]); [p([H[a], H[a + 1], B_[a + 1], B_[a]], T[2]) for a in (0, 2, 3)]; l(H, c('d8a23a')); l(B_, c('d8a23a')); p([(hx - x - 1, hy - y - 3), (hx - x + 1, hy - y - 3), (hx - x + 1, hy - y), (hx - x - 1, hy - y)], c('f2b23c'))
        piece(im, x, y, d_); chevalier(im, t, x, y, h, qui, 0, 'lance')
    if g > 0: f(im, round(x), round(y))
    else: a = Image.new('RGBA', (W, HI)); f(a, W - 1 - round(x), round(y)); a = a.transpose(Image.FLIP_LEFT_RIGHT); im.paste(a, (0, 0), a)
def etendard(im, t, x, y, qui, ph):      # une bannière par famille, dans le vent de mer
    T = FAM[qui]; o = lambda u: 1.4 * math.sin(TAU * t / N * 2 + ph + u / 5) * u / 20
    def f(p, l):
        l([(0, 0), (0, -52)], c('5c4030')); H = [(-u, -51 + o(u)) for u in range(0, 25, 4)]; B = [(-u, -39 + o(u) - (2 if u == 24 else 0)) for u in range(0, 25, 4)]; p(H + [(-19, -45 + o(19))] + B[::-1], T[1])
        for a in (0, 3): p([H[a], H[a + 1], H[a + 2], B[a + 2], B[a + 1], B[a]], T[2])
        l(H, c('d8a23a')); l(B, c('d8a23a')); p([(-1, -54), (1, -54), (1, -52), (-1, -52)], c('f2b23c'))
    piece(im, x, y, f)
def village(im):                         # un hameau de la côte : une tour, trois maisons (le royaume est au milieu de l'île)
    d = ImageDraw.Draw(im); d.polygon([(0, 128), (26, 131), (58, 141), (96, 154), (140, 168), (0, 168)], fill=HERBE[2]); d.polygon([(0, 128), (26, 131), (58, 141), (96, 154), (60, 148), (0, 138)], fill=HERBE[3]); d.line([(0, 128), (26, 131), (58, 141), (96, 154)], fill=HERBE[4])
    import batiments as B
    B.pose(im, B.clocher(14, 36, 20, 'bleu', 'brume', False), 24, 134)
    for x, y, w, g, k in ((6, 138, 28, 3, 'paille'), (42, 143, 28, 4, 'rouge'), (74, 152, 24, 5, 'paille')): B.pose(im, B.petite(w, k, 'pignon' if g % 2 else 'long', g, 'brume'), x, y)

def paysan(im, t, x, y, i, taille=None):
    r = random.Random(i * 7 + 1); h = r.uniform(.64, .76) if i % 7 != 3 else .45; h = h if taille is None else taille * (.94 + .12 * h) * (.66 if i % 7 == 3 else 1); T = r.choice((('7a5a3a', 'a8804e', '4e3828'), ('5a6474', '8494a0', '3a4252'), ('8a6a4a', 'c09a66', '5c4432'), ('6a4038', '9c6450', '44282a'), ('56683e', '86965a', '37452e'))); T = [c(z) for z in T]; outil = i % 4 if i % 7 != 3 else 3; coiffe = r.randrange(4); w = 1.2 * s_(t, 2, i)
    def f(p, l):
        k = lambda *q: [(a * h, b * h) for a, b in q]
        if outil == 0: l(k((9, 0), (9, -46)), c('8a6038')); l(k((5, -52), (5, -47), (13, -47), (13, -52)), c('c8ccc4')); l(k((9, -53), (9, -47)), c('c8ccc4'))
        if outil == 1: l(k((-9, 0), (-9, -44)), c('8a6038')); l(k((-9, -44), (-2, -46), (4, -42)), c('c8ccc4'))
        p(k((-5, -9), (-1, -9), (-1, 0), (-5, 0)), c('3a2a2c')); p(k((1, -9), (5, -9), (5, 0), (7, 0), (1, 0)), c('2a1e26')); l(k((5, 0), (7, 0)), c('2a1e26'))
        p(k((-8, -7), (-6, -15), (-6, -26), (5, -26), (5, -15), (8 + w * .4, -7)), T[0]); p(k((-8, -7), (-6, -15), (-6, -26), (-2, -26), (-3, -7)), T[1]); p(k((4, -7), (3, -15), (4, -26), (5, -26), (5, -15), (8 + w * .4, -7)), T[2]); l(k((-6, -14), (5, -14)), c('2e2226'))
        if outil == 0: p(k((1, -25), (5, -25), (9.5, -20), (8, -17), (3, -20)), T[1]); p([(7, -23 * h), (11, -23 * h), (11, -18 * h), (7, -18 * h)], PEAU[1])
        elif outil == 1: p(k((-3, -25), (-6, -25), (-10, -20), (-8, -17), (-4, -20)), T[1]); p([(-11, -23 * h), (-7, -23 * h), (-7, -18 * h), (-11, -18 * h)], PEAU[1])
        elif outil == 2: p(k((1, -25), (5, -25), (10, -28), (12, -34), (9, -35), (7, -30), (2, -22)), T[1]); p(k((9, -34), (12, -33), (14, -37), (11, -38)), PEAU[1])
        else: p(k((-5, -25), (-1, -24), (-1, -13), (-5, -13)), T[1]); p(k((-5, -13), (-2, -13), (-2, -10), (-5, -10)), PEAU[1]); l(k((-1, -24), (-1, -13)), T[2])
        p(k((-4, -26), (-5, -32), (-2, -35), (3, -35), (5, -31), (4, -26)), c(('5a3424', '3a2822', 'a8703a', '8d8088')[i % 4])); p(k((4, -31), (7, -29), (4, -27)), PEAU[1])
        if coiffe == 0: p(k((-9, -32), (-4, -34), (-1, -39), (3, -38), (4, -33), (9, -32), (0, -30)), c('d8b45c')); l(k((-4, -33), (4, -33)), c('9a6a2e'))
        elif coiffe == 1: p(k((-6, -25), (-6, -33), (-1, -37), (4, -35), (5, -31), (2, -28), (3, -25)), T[2]); p(k((-6, -25), (-6, -33), (-1, -37), (-2, -28)), T[0])
        elif coiffe == 2: p(k((-5, -30), (-4, -36), (3, -36), (4, -32), (-2, -30), (-9 + w, -26)), c('e8e0cc'))
    piece(im, x, y, f)
def foule(im, t):
    r = random.Random(23); G = []
    for i in range(40): x = 4 + i * 3.95 + r.uniform(-2, 2); G.append((x, sol_y(x) + (0, 8, 16)[i % 3] + r.uniform(-1, 2), i))
    for x, q, ph in ((184, 'belette', 0), (228, 'renard', 1.6), (276, 'ours', 3.1)): porte(im, t, x, round(sol_y(x)) + 1, .82, q, ph)
    for x, y, i in sorted(G, key=lambda g: g[1]): paysan(im, t, round(x), round(y), i)
    # trois familles : les fils et les filles derrière, le chef devant
    L = [(172, 3, .8, 'belette', 0, 'lance'), (187, 2, .84, 'belette', 0, 'ecu'), (180, 11, .66, 'belette', 0, 'epee'), (200, 9, .95, 'belette', 1, 'epee'), (215, 2, .84, 'renard', 0, 'lance'), (229, 3, .78, 'renard', 0, 'epee'), (222, 11, .62, 'renard', 0, 'ecu'), (243, 9, .95, 'renard', 1, 'epee'), (259, 2, .82, 'ours', 0, 'lance'), (272, 2, .86, 'ours', 0, 'lance'), (265, 11, .66, 'ours', 0, 'ecu'), (291, 7, .98, 'ours', 1, 'epee')]
    for x, dy, h, q, chef, arme in sorted(L, key=lambda g: g[1]): chevalier(im, t, x, round(sol_y(x)) + dy, h * .86, q, chef, arme)

def image(t):
    im = fond().copy(); mer(im, t)
    for i, s in enumerate(flotte()): navire(im, t, *s, i * 1.7)
    d = ImageDraw.Draw(im)
    for i in range(7):                   # les mouettes
        x = 330 + i * 17 + 9 * s_(t, 1, i); y = 44 + (i * 19) % 34; e = 2 * s_(t, 4, i); d.line((x - 4, y - e, x, y), fill=c('2c3a50')); d.line((x, y, x + 4, y - e), fill=c('2c3a50'))
    falaise(im); village(im); foule(im, t); out = Image.new('RGB', (W, P.H), c('05060e')); out.paste(im, (0, 0)); return out
TEXTE = ("Quand l'Empire apprit qu'on lui offrait une poule, il crut qu'on se moquait de lui,", "et bientôt, toute sa flotte apparut à l'horizon.")
def film():
    for f in range(130): yield P.fondu(P.ecrire(image(f % N), int((f - 24) * 2.8), TEXTE), min(1, f / 14, (129 - f) / 14))
if __name__ == '__main__':
    if sys.argv[1:2] == ['film']: P.encode(os.path.join(P.ICI, 'planche9'), film())
    else: P.sortir('planche9', image, TEXTE)
