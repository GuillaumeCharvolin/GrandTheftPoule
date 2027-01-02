"""Le prologue, planche 4 : l'épée de l'aïeul. Vu depuis l'armée : une forêt de lances, un col, et un seul homme devant la lune.
Un style à part (pas celui du jeu) : 480 x 270, teintes sombres de légende, l'or pour seule couleur chaude.
python3 prologue/planche4.py image -> planche4.png ; … film -> planche4.gif et planche4.mp4"""
import functools, math, random, sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw
W, H, HI = 480, 270, 224            # HI : le bas de l'image, puis la bande du texte
ICI = os.path.dirname(os.path.abspath(__file__))
N = 48                             # images de la boucle
TAU = 2 * math.pi
def c(h): return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
CIEL = [c(x) for x in ('0d0f24', '13172f', '1b213e', '26304f', '354564', '4a5f7c', '688096', '8da3ae')]
LUNE = [c(x) for x in ('e9ede2', 'cfd9d6', 'aebfc6', '8fa5b3')]
OR = [c(x) for x in ('5a3318', '9a5a1e', 'd8922a', 'f7c948', 'fff2b0')]
MX, MY, MR = 240, 78, 47           # la lune
R0 = random.Random(4)

def lisse(vals, x):                # une suite de points (x, y), en segments droits
    for (a, b), (d, e) in zip(vals, vals[1:]):
        if a <= x <= d: return b + (e - b) * (x - a) / max(1, d - a)
    return vals[-1][1]

YY, XX = np.mgrid[0:HI, 0:W].astype(float)
def bruit(graine, ex, ey, octaves=4):            # un bruit doux, étiré en largeur : la matière des nuages
    r = np.random.RandomState(graine); out = 0; amp = 1; tot = 0
    for o in range(octaves):
        g = r.rand(64, 64); u = XX / ex * 2 ** o; v = YY / ey * 2 ** o
        i, j = u.astype(int), v.astype(int); f, h = u - i, v - j; f = f * f * (3 - 2 * f); h = h * h * (3 - 2 * h)
        q = lambda a, b: g[(j + b) % 64, (i + a) % 64]
        out = out + amp * ((q(0, 0) * (1 - f) + q(1, 0) * f) * (1 - h) + (q(0, 1) * (1 - f) + q(1, 1) * f) * h); tot += amp; amp *= .5
    return out / tot
def plages(idx, tours=2):                         # pas de pixel seul : chaque pixel prend le ton le plus fréquent autour de lui
    n = idx.max() + 1
    for _ in range(tours):
        p = np.pad(idx, 1, mode='edge'); votes = np.zeros((n,) + idx.shape)
        for dy in range(3):
            for dx in range(3):
                v = p[dy:dy + HI, dx:dx + W]
                for k in range(n): votes[k] += v == k
        votes[idx, np.arange(HI)[:, None], np.arange(W)[None]] += .5
        idx = votes.argmax(0)
    return idx
def peint(im, idx, tons, masque=None):
    a = np.array(im); col = np.array(tons, dtype=np.uint8)[idx]
    if masque is None: a = col
    else: a[masque] = col[masque]
    im.paste(Image.fromarray(a))

def ciel(im):
    dist = np.hypot((XX - MX) / 1.25, YY - MY)
    n = bruit(3, 90, 26, 5); n2 = bruit(9, 90, 26, 5)
    lueur = 6.6 - 6.4 * np.clip((dist - 30) / 215, 0, 1) ** .62
    masse = np.clip((n - .47) * 7, 0, 1)                       # l'épaisseur du nuage
    bord = np.clip((n - np.roll(n, (3 , 0), (0, 1))) * 26, -1.1, 1.5)   # son dessus prend la lumière
    v = lueur - masse * 1.7 + masse * bord * np.clip(1.5 - dist / 260, .35, 1.3) + (n2 - .5) * .9
    peint(im, plages(np.clip(np.round(v), 0, 7).astype(int)), CIEL)
    d = ImageDraw.Draw(im); r = random.Random(1)
    libre = (masse < .1) & (dist > 120)
    for _ in range(170):
        x, y = r.randrange(W), r.randrange(95)
        if libre[y, x]: d.point((x, y), fill=r.choice([CIEL[4], CIEL[5], CIEL[5], CIEL[7]]))
    # la lune : de grandes mers aux bords irréguliers, un croissant d'ombre
    dl = np.hypot(XX - MX + .5, YY - MY + .5); m = dl < MR
    mers = bruit(31, 26, 22, 4); ombre = np.hypot(XX - MX - 7, YY - MY + 7)
    i = np.zeros((HI, W), int); i[mers > .53] = 1; i[mers > .62] = 2; i[ombre > MR - 1] += 1
    peint(im, plages(np.clip(i, 0, 3)), LUNE, m)

def monts(im):                      # au loin, des sommets enneigés à demi noyés dans la brume
    d = ImageDraw.Draw(im); r = random.Random(12); tons = (CIEL[3], CIEL[4], CIEL[6])
    base = 160
    for px, py in ((96, 92), (150, 84), (196, 112), (296, 106), (340, 86), (392, 96)):
        l = (base - py) * .9; v = 1 if px < MX else -1
        d.polygon([(px - l, base), (px - l * .45, py + (base - py) * .52), (px, py), (px + l * .5, py + (base - py) * .42), (px + l, base)], fill=tons[0])
        pts = [(px, py)]; y = py
        while y < base: y += r.randint(4, 9); pts.append((px - v * (y - py) * .12 + r.randint(-4, 4), y))
        d.polygon(pts + [(px + v * l, base), (px + v * l * .5, py + (base - py) * .42)], fill=tons[1])
        n = (base - py) * .36
        d.polygon([(px, py), (px + v * n * .9, py + n * .85), (px + v * n * .6, py + n * .75), (px + v * n * .42, py + n * 1.2), (px + v * n * .2, py + n * .8), (px, py + n * 1.1)], fill=tons[2])

ROCHE = [c(x) for x in ('070917', '0d1125', '151c36', '20294a', '2f3f60', '46607e', '7390a4', 'b4c6ca')]
def paroi(im, cote):
    """Une falaise taillée à facettes : un relief de pyramides, éclairé par la lune, rendu en tons nets ; la neige sur ce qui regarde le ciel."""
    r = np.random.RandomState(50 + cote); X0 = XX if cote == 0 else W - 1 - XX
    plans = [([(0, 14), (40, 26), (74, 30), (104, 62), (128, 74), (150, 112), (172, 134), (200, 178)], 1.3), ([(0, 66), (30, 62), (60, 92), (90, 104), (116, 144), (150, 186)], .3), ([(0, 118), (30, 128), (52, 158), (92, 200)], -.7)]
    for np_, (prof, clair) in enumerate(plans):
        xs, ys = zip(*prof); crete = np.interp(X0[0], xs, ys)
        dent = np.interp(X0[0], np.arange(0, 260, 7), r.uniform(-7, 7, len(np.arange(0, 260, 7)))) + np.interp(X0[0], np.arange(0, 260, 3), r.uniform(-1.6, 1.6, len(np.arange(0, 260, 3))))
        crete = crete + dent; m = (YY >= crete[None]) & (X0 < xs[-1])
        z = np.full((HI, W), -1e9); fx = np.zeros((HI, W)); fy = np.zeros((HI, W))
        for _ in range(230):         # chaque point est le sommet d'un éclat de roche, haut et étroit, à quatre faces
            px, py = r.uniform(-10, 215), r.uniform(0, 240); h = r.uniform(0, 13); sx, sy = r.uniform(.8, 1.5), r.uniform(.28, .5); inc = r.uniform(-.35, .35)
            u = (X0 - px) + inc * (YY - py); w = YY - py
            zz = h - np.maximum(np.abs(u) * sx, np.abs(w) * sy + np.abs(u) * .35)
            g = zz > z; z[g] = zz[g]; cote_u = np.abs(u) * sx > np.abs(w) * sy + np.abs(u) * .35
            fx[g] = np.where(cote_u, np.sign(u), np.sign(u) * .3)[g]; fy[g] = np.where(cote_u, 0, np.sign(w))[g]
        prof_ = np.clip((YY - crete[None]) / 100, 0, 1.4)
        v = 2.2 + clair + fx * 1.15 - fy * .8 - prof_ * 1.5 + np.clip((X0 - 60) / 90, -.5, .7)
        neige = (fy < 0) & (fx > -.9) & (z > -7) & (prof_ < .8 - .1 * np_)
        v = np.where(neige, 5.2 + clair * .7 + fx * 1.2 - prof_ * 1.6, v)
        bordure = (YY - crete[None]) < 3.2 + 2 * np.sin(X0 / 5)
        v = np.where(bordure, 5.9 + clair * .6, v)
        idx = plages(np.clip(np.round(v), 0, 7).astype(int), 2)
        peint(im, idx, ROCHE, m)

COL = [(120, 190), (150, 172), (178, 152), (205, 138), (226, 130), (252, 129), (272, 136), (300, 151), (330, 172), (362, 190)]
def neige_du_col(im):
    T = [c(x) for x in ('26334f', '3b4f6d', '587389', '86a0ae', 'bccac9', 'e3e6da')]
    xs, ys = zip(*COL); crete = np.interp(XX[0], xs, ys) + np.interp(XX[0], np.arange(0, W, 6), np.random.RandomState(2).uniform(-1.2, 1.2, 80))
    crete[222:258] = np.round(crete[222:258].mean()); m = (YY >= crete[None]) & (XX > 118) & (XX < 364)
    e = np.abs(XX - 241 - 9 * np.sin((YY - 128) / 13)) / (16 + (YY - 128) * .55)        # le couloir de lumière descend vers nous en serpentant
    n = bruit(41, 34, 9, 3); v = 4.3 - e * 2.1 + (n - .5) * 3.2 - (YY - 128) / 60
    v = np.where(YY - crete[None] < 1.6, 5 - np.abs(XX - MX) / 60, v)
    peint(im, plages(np.clip(np.round(v), 0, 5).astype(int), 2), T, m)
    d = ImageDraw.Draw(im)
    for x, y, i in ((192, 160, -5), (208, 171, 4), (291, 165, 6), (276, 175, -4)):      # ceux qui ont déjà essayé
        d.line((x, y, x + i, y - 17), fill=ROCHE[1]); d.polygon([(x + i - 1, y - 17), (x + i, y - 21), (x + i + 1, y - 17)], fill=ROCHE[1]); d.line((x - 7, y + 1, x + 1, y + 1), fill=T[1])

def heros(im, t):
    """À contre-jour, 48 px : le col de fourrure, la cape déchirée au vent, l'épée de l'aïeul levée."""
    d = ImageDraw.Draw(im); x, y = 238, 131
    N0, N1, N2, B = c('080a18'), c('151b33'), c('2a3654'), c('dfe8e4')
    v = [2.4 * math.sin(TAU * 2 * t / N - k * .85) * (k / 6) for k in range(9)]
    haut = [(x + 4 + 5.2 * k, y - 33 + 1.15 * k + .16 * k * k + v[k]) for k in range(9)]
    bas = [(x + 2, y - 5), (x + 9, y - 6 + v[2]), (x + 15, y - 4 + v[3]), (x + 20, y - 8 + v[4]), (x + 27, y - 5 + v[5]), (x + 31, y - 10 + v[6]), (x + 41, y - 8 + v[8]), (x + 39, y - 12 + v[7])]
    d.polygon(haut + bas[::-1], fill=N0)
    for q, tn in ((7, N1), (13, N2), (19, N1)):       # les plis suivent le vent
        d.line([(x + 6 + 5 * k, y - 33 + q + 1.0 * k + v[k]) for k in range(1, 6 if q < 19 else 4)], fill=tn)
    d.line(haut[1:], fill=c('8fa5b3'))
    # les jambes, bien campées
    d.polygon([(x - 5, y - 17), (x + 1, y - 17), (x - 2, y - 8), (x - 4, y), (x - 10, y), (x - 9, y - 2), (x - 7, y - 3), (x - 7, y - 9)], fill=N0)
    d.polygon([(x, y - 17), (x + 6, y - 17), (x + 7, y - 9), (x + 8, y - 3), (x + 12, y - 1), (x + 12, y), (x + 5, y), (x + 3, y - 8)], fill=N0)
    # le buste, la ceinture, la tunique
    d.polygon([(x - 7, y - 34), (x + 7, y - 34), (x + 6, y - 28), (x + 4, y - 23), (x + 6, y - 14), (x + 3, y - 15), (x, y - 13), (x - 3, y - 15), (x - 6, y - 14), (x - 4, y - 23), (x - 6, y - 28)], fill=N0)
    d.line((x - 4, y - 23, x + 4, y - 23), fill=N2); d.point((x, y - 23), fill=OR[2])
    d.line((x - 1, y - 32, x - 1, y - 25), fill=N1); d.line((x - 6, y - 30, x - 5, y - 25), fill=N2)
    # le bras gauche et le bouclier rond au dos de la main
    d.polygon([(x + 6, y - 34), (x + 10, y - 30), (x + 11, y - 24), (x + 9, y - 19), (x + 7, y - 20), (x + 8, y - 25), (x + 5, y - 29)], fill=N0)
    # la fourrure, en pointes
    d.polygon([(x - 9, y - 32), (x - 8, y - 35), (x - 5, y - 37), (x + 5, y - 37), (x + 9, y - 35), (x + 10, y - 31), (x + 7, y - 33), (x + 6, y - 30), (x + 3, y - 33), (x + 1, y - 31), (x - 2, y - 33), (x - 4, y - 30), (x - 6, y - 33)], fill=N1)
    # la tête : cheveux au vent, barbe
    d.polygon([(x - 3, y - 38), (x - 4, y - 42), (x - 3, y - 45), (x, y - 46), (x + 3, y - 45), (x + 5, y - 43), (x + 9, y - 42 + v[4]), (x + 6, y - 40), (x + 9, y - 38 + v[5]), (x + 4, y - 37), (x, y - 35), (x - 2, y - 36)], fill=N0)
    # le bras levé
    d.polygon([(x - 6, y - 31), (x - 5, y - 36), (x - 10, y - 41), (x - 10, y - 48), (x - 13, y - 48), (x - 14, y - 40), (x - 10, y - 34)], fill=N0); d.line((x - 14, y - 41, x - 13, y - 47), fill=N2)
    # l'épée : un trait sombre la détache de la lune
    ex, ey = x - 12, y - 49; L = 30
    d.polygon([(ex - 3, ey - 3), (ex - 3, ey - L + 3), (ex, ey - L - 3), (ex + 3, ey - L + 3), (ex + 3, ey - 3)], fill=c('0d1125'))
    d.rectangle((ex - 7, ey - 4, ex + 7, ey), fill=c('3b2418')); d.rectangle((ex - 2, ey, ex + 2, ey + 6), fill=c('3b2418'))
    d.polygon([(ex - 2, ey - 4), (ex - 2, ey - L + 3), (ex, ey - L), (ex + 2, ey - L + 3), (ex + 2, ey - 4)], fill=c('c07a24'))
    d.line((ex - 2, ey - 4, ex - 2, ey - L + 3), fill=c('fff0b0')); d.line((ex - 1, ey - 4, ex - 1, ey - L + 2), fill=c('f3b838')); d.line((ex + 2, ey - 4, ex + 2, ey - L + 4), fill=c('7a4418'))     # toute en or : elle sera fondue
    d.line((ex - 6, ey - 2, ex + 6, ey - 2), fill=OR[2]); d.line((ex - 6, ey - 3, ex + 6, ey - 3), fill=OR[3]); d.line((ex, ey, ex, ey + 2), fill=OR[1])
    d.rectangle((ex - 1, ey + 3, ex + 1, ey + 5), fill=OR[2]); d.point((ex - 1, ey + 3), fill=OR[4])
    k = t / N * 1.7
    if k < 1:
        yy = round(ey - 4 - (L - 4) * k)
        for q in range(3): d.line((ex - 2, yy - q, ex + 2, yy - q - 1), fill=OR[4])
    g = round(11 * max(0, 1 - abs(k - 1.12) * 4))
    if g:
        yy = ey - L
        d.line((ex - g, yy, ex + g, yy), fill=OR[4]); d.line((ex, yy - g, ex, yy + g), fill=OR[4]); d.rectangle((ex - 1, yy - 1, ex + 1, yy + 1), fill=(255, 255, 255))

def premier_rang(im):
    """Tout près de nous, trois ou quatre tons : la calotte bombée, l'arête, le cerclage riveté, le camail, l'épaulière."""
    T = [c(x) for x in ('05070f', '0b0f20', '141b34', '22304e', '3f5a78', '7f9db0')]
    a = np.array(im)
    for x0, y0, R, so in ((22, 207, 21, 0), (100, 212, 20, 1), (176, 217, 18, 0), (304, 217, 18, 1), (382, 211, 20, 0), (459, 207, 21, 1)):
        s = 1 if x0 < MX else -1; u = (XX - x0) / R; w = (YY - y0) / R
        # les épaules et le dos
        ep = w - .32 - .42 * np.clip(np.abs(u) - .45, 0, 9) ** 1.5; m = (ep > 0) & (np.abs(u) < 1.75)
        a[m] = T[1]; a[m & (ep < .1) & (u * s > .1)] = T[4]; a[m & (ep >= .1) & (ep < .2) & (u * s > .3)] = T[3]
        # le camail : des mailles en quinconce
        m = (np.abs(u) < .8 + .12 * w) & (w > -.12) & (w < .62 - .15 * u * u); a[m] = T[1]
        g = m & ((YY.astype(int) % 3) == 0) & (((XX.astype(int) + (YY.astype(int) // 3) * 2) % 4) < 2); a[g] = T[2]; a[g & (u * s > .42)] = T[3]
        # la calotte, en pointe
        ht = 1.02 if so == 0 else 1.16; forme = (np.abs(u) / .86) ** (2.3 if so == 0 else 1.75) + np.clip(-w / ht, 0, 9) ** (2.0 if so == 0 else 1.35)
        m = (forme < 1) & (w < 0); lum = u * s * .95 - w * .55
        i = np.digitize(lum, (.12, .58, .88)); a[m] = np.array(T[0:4], np.uint8)[i][m]
        a[m & (forme > .86) & (lum > .55)] = T[4]; a[m & (forme > .91) & (lum > .95)] = T[5]
        ar = m & (np.abs(XX - x0 - .5) < 1.1); a[ar] = T[2]; a[ar & (XX > x0) if s > 0 else ar & (XX <= x0)] = T[3]
        # le cerclage et ses rivets
        b = (np.abs(u) < .92) & (np.abs(w + .06) < .1); a[b] = T[2]; a[b & (w < -.1)] = T[3]; a[b & (u * s > .6)] = T[4]
        for k in range(-3, 4):
            rx = round(x0 + k * R * .26)
            if 0 <= rx < W: a[y0 - 1, rx] = T[5] if k * s > 0 else T[4]
        if so == 1: a[int(y0 - R * ht) - 4:int(y0 - R * ht) + 2, x0 - 1:x0 + 1] = T[3]
    im.paste(Image.fromarray(a))

def casque(d, x, y, k, sorte, corps, bord, reflet, cote):
    """Un soldat de dos (k : sa taille) : la tête, le casque, les épaules ; la lune accroche le côté qui la regarde."""
    q = lambda *p: [(x + a * k, y + b * k) for a, b in p]
    d.polygon(q((-9, 30), (-9, 6), (-7, 2), (-3, 0), (3, 0), (7, 2), (9, 6), (9, 30)), fill=corps)
    tete = {0: ((-4, 1), (-5, -3), (-4, -7), (-2, -9.5), (0, -11), (2, -9.5), (4, -7), (5, -3), (4, 1)),
            1: ((-4, 1), (-4, -3), (-7, -3), (-4, -6), (-2, -9), (2, -9), (4, -6), (7, -3), (4, -3), (4, 1)),
            2: ((-4, 1), (-5, -4), (-3, -8), (-1, -9), (-1, -13), (1, -13), (1, -9), (3, -8), (5, -4), (4, 1))}[sorte]
    d.polygon(q(*tete), fill=corps)
    s = cote; m = len(tete) // 2
    lum = tete[m:-1] if s > 0 else tete[1:m + 1]
    if s == 0: lum = tete[2:-2]
    d.line(q(*lum), fill=bord, width=2 if k > 1.6 else 1)
    ep = ((3, 0), (7, 2), (9, 6)) if s > 0 else ((-3, 0), (-7, 2), (-9, 6)) if s < 0 else ((-8, 3), (-3, 0), (3, 0), (8, 3))
    d.line(q(*ep), fill=bord, width=2 if k > 1.6 else 1)
    if k > 1:
        d.line(q((-5 , -2.5), (5, -2.5)), fill=reflet)
        if k > 1.6:
            d.line(q((0, -9), (0, -3)), fill=reflet)
            for j in (6, 10): d.line(q((-7, j), (-3, j + 1.5), (3, j + 1.5), (7, j)), fill=reflet)

RANGS = [  # y des épaules, taille, écart, (corps, bord, reflet), haut des lances, la brume derrière le rang
    (184, .6, 10, ('3c4f6b', '7f99a7', '3c4f6b'), 30, None), (196, 1.05, 18, ('222d48', '5b7690', '2c3a58'), 50, '4a5f7c'),
    (208, 1.7, 33, ('182140', '4e6c8a', '293757'), 84, '2f3f5c')]
def lance(d, x0, y0, x1, y1, w, corps, bord, g):
    d.line((x0, y0, x1, y1), fill=corps, width=w); v = 1 if x1 < MX else -1
    if w > 1: d.line((x0 + v * (w // 2), y0, x1 + v * (w // 2), y1), fill=bord)
    q = lambda *p: [(x1 + a * g, y1 + b * g) for a, b in p]
    d.polygon(q((-1, 0), (-1.7, -2.4), (0, -8), (1.7, -2.4), (1, 0)), fill=corps)
    d.line(q((v * 1, 0), (v * 1.7, -2.4), (0, -8)), fill=bord)
def armee(im, t):
    d = ImageDraw.Draw(im); r = random.Random(77)
    for n, (y0, k, pas, tons, haut, brume) in enumerate(RANGS):
        corps, bord, reflet = map(c, tons); x = -pas // 2 + (4, 9, 14, 24)[n]; gens = []
        if brume:                  # des nappes de brume, le dessus en vagues
            for xx in range(W):
                yb = y0 - 9 * k ** .5 + 2.5 * math.sin(xx / 17 + n * 2) + 1.5 * math.sin(xx / 7 + n)
                a = im.getpixel((xx, 0)); d.line((xx, round(yb), xx, HI), fill=c(brume))
        while x < W + pas:
            gens.append((x + r.randint(-2, 2), y0 + r.randint(-2, 2) - abs(x - MX) * .035, r.randrange(3), r.uniform(-.06, .06), r.random(), r.random())); x += pas
        for i, (x, y, so, pente, dr, hs) in enumerate(gens):
            if not haut: break
            lx = x + 8 * k; h = haut * (.8 + .4 * hs)
            if n == 2 and abs(lx - 240) < 66: h *= .4
            if n < 2 and abs(lx - 240) < 30: h *= .62
            bal = math.sin(TAU * t / N + i * 1.7 + n) * (.4 if n < 2 else .8); hx, hy = lx + pente * h + bal, y - h
            if n > 0 and dr < .3 and abs(lx - 240) > 80:           # une bannière à deux pointes
                L = (0, 15, 27)[n]; Hh = (0, 9, 15)[n]; v = 1
                e = [math.sin(TAU * 2 * t / N - j * 1.2 + i) * (.4 + j * .55) for j in range(5)]
                hb = [(hx + L * j / 4, hy + 3 + e[j]) for j in range(5)]; bb = [(px, py + Hh - j * .5) for j, (px, py) in enumerate(hb)]
                T = (('4b2e48', '6b4159'), ('351d33', '54304a'))[n - 1]
                d.polygon(hb + [(hx + L * .78, hy + 3 + Hh / 2 + e[3])] + bb[::-1], fill=c(T[0]))
                d.polygon([hb[1], hb[2], bb[2], bb[1]], fill=c(T[1])); d.line(hb, fill=c(T[1]))
            lance(d, lx, y + 12 * k, hx, hy, (1, 1, 3)[n], corps, bord, (.7, .95, 1.6)[n])
        for x, y, so, *_ in gens: casque(d, x, y, k, so, corps, bord, reflet, 0 if abs(x - MX) < 14 * k else (1 if x < MX else -1))

FL = [(R0.randrange(W), R0.randrange(HI), R0.choice((1, 1, 1, 2, 2, 3)), R0.random() * TAU) for _ in range(150)]
def flocons(im, t):
    d = ImageDraw.Draw(im)
    for x, y, v, p in FL:           # chaque flocon tombe un nombre entier de fois : la boucle se referme
        yy = (y + HI * v * t / N / (1)) % HI if v > 1 else (y + HI * t / N) % HI
        xx = (x + W * (0) + 10 * math.sin(TAU * t / N + p) + yy * .35) % W
        t_ = (CIEL[5], CIEL[7], c('dfe6e2'))[v - 1]
        if sum(im.getpixel((int(xx), int(yy)))) >= sum(t_): continue
        if v < 3: d.point((xx, yy), fill=t_)
        else: d.rectangle((xx, yy, xx + 1, yy + 1), fill=t_)

@functools.lru_cache(None)
def decor():
    im = Image.new('RGB', (W, HI)); ciel(im); monts(im); paroi(im, 0); paroi(im, 1); neige_du_col(im); return im
def image(t):
    im = Image.new('RGB', (W, HI)); im.paste(decor()); heros(im, t); armee(im, t); premier_rang(im); flocons(im, t)
    out = Image.new('RGB', (W, H), c('05060e')); out.paste(im, (0, 0)); return out

TEXTE = ("La première donna l'épée d'or d'un ancêtre qui, disait-on, s'était dressé seul", "face à une armée entière, et l'avait fait reculer.")
def ecrire(im, n, TEXTE, force=1):         # l'écriture du jeu ; les lettres arrivent une à une
    sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', 'scripts', 'dessin'))
    import lettres
    im = im.convert('RGBA'); encre = tuple(round(5 + (v - 5) * force) for v in c('e6dcc0')) + (255,)
    for i, l in enumerate(TEXTE):
        k = max(0, min(len(l), n - (len(TEXTE[0]) if i else 0)))
        if k: lettres.ecrit(im, (W - lettres.largeur(l)) // 2, HI + 13 + 14 * i, l[:k], encre)
    return im.convert('RGB')
def fondu(im, f):                   # le noir vient par crans, comme sur une vieille machine
    f = round(f * 6) / 6; return im if f >= 1 else im.point(lambda v: int(v * f))

def encode(ou, images):             # un film, en gif (une image sur deux) et en mp4
    images = list(images); g = [x.resize((W * 2, H * 2), 0).quantize(200, dither=0) for x in images[::2]]
    g[0].save(ou + '.gif', save_all=True, append_images=g[1:], duration=160, loop=0)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '12.5', '-i', '-', '-vf', 'scale=1920:1080:flags=neighbor', '-r', '25', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', ou + '.mp4'], stdin=subprocess.PIPE)
    for x in images: ff.stdin.write(x.tobytes())
    ff.stdin.close(); ff.wait()
def film():
    T = 140
    for t in range(T): yield fondu(ecrire(image(t % N), int((t - 14) * 2.8), TEXTE), min(1, t / 14, (T - 1 - t) / 14))
def sortir(nom, image, texte):      # la même sortie pour toutes les planches : l'image fixe, la boucle, le film
    quoi = sys.argv[1] if len(sys.argv) > 1 else 'image'; ou = os.path.join(ICI, nom)
    if quoi == 'image':
        ecrire(image(round(N * 1.12 / 1.7)), 999, texte).resize((W * 4, H * 4), 0).save(sys.argv[2] if len(sys.argv) > 2 else ou + '.png'); return
    boucle = [image(t) for t in range(N)]
    g = [ecrire(b, 999, texte).resize((W * 2, H * 2), 0) for b in boucle[::2]]
    pal = g[int(N * .33)].quantize(255); g = [x.quantize(palette=pal, dither=0) for x in g]
    g[0].save(ou + '.gif', save_all=True, append_images=g[1:], duration=160, loop=0)
    T = 3 * N; ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '12.5', '-i', '-', '-vf', 'scale=1920:1080:flags=neighbor', '-r', '25', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', ou + '.mp4'], stdin=subprocess.PIPE)
    for t in range(T): ff.stdin.write(fondu(ecrire(boucle[t % N], int((t - 14) * 2.8), texte), min(1, t / 14, (T - 1 - t) / 14)).tobytes())
    ff.stdin.close(); ff.wait()
def rythme(f, TEXTE, arret=7):       # combien de lettres à l'image f : 35 par seconde, et un souffle à la fin de chaque phrase, un plus court aux virgules
    n = 0; x = 14
    for l in TEXTE:
        for k, a in enumerate(l):
            if x > f: return n
            n += 1; x += 1 / 2.8 + (arret if a in '.:' and l[k + 1:k + 2] in ('', ' ') else 3 if a == ',' else 0)
    return n
def lu(im, f, T, TEXTE, n=None):    # l'image f d'un film de T images : le texte qui s'écrit, le noir au début et à la fin
    return fondu(ecrire(im, rythme(f, TEXTE) if n is None else n, TEXTE), min(1, f / 14, (T - 1 - f) / 14))
def filme(nom, une, T):             # les images se dessinent en parallèle
    import multiprocessing
    with multiprocessing.Pool() as p: encode(os.path.join(ICI, nom), p.map(une, range(T), 8))
if __name__ == '__main__': sortir('planche4', image, TEXTE)
