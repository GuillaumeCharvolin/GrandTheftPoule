"""Un essai de style (l'histoire est refusée) : la coupe contre du pain. Une nuit d'hiver, un roi affamé à genoux devant une porte, une paysanne qui rompt son pain.
La même main que la planche 4 (son ciel, sa neige, ses tons) ; la lumière vient de la porte. python3 prologue/essai_pain.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P
from planche4 import W, HI, N, TAU, c, OR, XX, YY, CIEL, ROCHE, bruit, plages, peint
FEU = [c(x) for x in ('2a1a2a', '4a2a2c', '7d4630', 'b06f3a', 'd9a055', 'f3d592')]
NEIGE = [c(x) for x in ('1b2542', '26334f', '3b4f6d', '587389', '86a0ae', 'bccac9')]
SOL = 192; KX, WX = 236, 340                       # le roi, la paysanne
PORTE = (352, 98, 398, SOL - 3)

def loin(im):
    v = 4.3 - YY / 42 + (bruit(3, 110, 24, 5) - .5) * 6; v = 1 + np.clip((YY + 20) / 42, 0, 4) + (bruit(23, 120, 20, 5) - .5) * 4.2 - np.clip((XX - 250) / 260, 0, 1)
    peint(im, plages(np.clip(np.round(v), 0, 6).astype(int)), CIEL)
    d = ImageDraw.Draw(im); r = random.Random(6)
    for _ in range(60):
        x, y = r.randrange(330), r.randrange(60)
        if im.getpixel((x, y)) in CIEL[:2]: d.point((x, y), fill=r.choice([CIEL[4], CIEL[5], CIEL[7]]))
    for i, (h, ton, clair, gr) in enumerate(((112, CIEL[3], CIEL[4], 4), (124, c('2c3b58'), CIEL[4], 9))):      # des collines basses : les plaines
        cr = h + 7 * np.sin(XX[0] / (46 - 9 * i) + i * 2) + 3 * np.sin(XX[0] / 17 + i); m = YY >= cr[None]
        peint(im, np.where(YY < cr[None] + 1.6, 1, 0), (ton, clair), m)
    x, y = 184, 103                                # un moulin arrêté, une aile cassée
    d.polygon([(x - 6, y + 14), (x - 4, y - 6), (x + 4, y - 6), (x + 6, y + 14)], fill=ROCHE[2]); d.polygon([(x - 5, y - 6), (x, y - 12), (x + 5, y - 6)], fill=ROCHE[2]); d.line((x - 5, y - 6, x, y - 12, x + 5, y - 6), fill=CIEL[5])
    for a, l in ((.6, 17), (.6 + math.pi / 2, 17), (.6 + math.pi, 17), (.6 - math.pi / 2, 8)):
        ux, uy = math.cos(a), math.sin(a); d.line((x, y - 6, x + ux * l, y - 6 + uy * l), fill=ROCHE[1])
        d.polygon([(x + ux * 5, y - 6 + uy * 5), (x + ux * l, y - 6 + uy * l), (x + ux * l - uy * 3, y - 6 + uy * l + ux * 3), (x + ux * 5 - uy * 3, y - 6 + uy * 5 + ux * 3)], fill=ROCHE[2])

def sol(im):
    cr = 137 + 3 * np.sin(XX[0] / 41) + 2 * np.sin(XX[0] / 13 + 1); m = YY >= cr[None]
    v = 2.6 + (bruit(47, 85, 15, 4) - .5) * 4.4 - np.clip((YY - 185) / 26, 0, 1.6) - np.abs(XX - 250) / 210
    v = np.where(YY < cr[None] + 1.5, 4, v); peint(im, plages(np.clip(np.round(v), 0, 4).astype(int)), NEIGE, m)
    d = ImageDraw.Draw(im)                         # ses pas, depuis l'horizon : il vient de loin, et il boitait
    for k in range(27):
        f = k / 26; x = 92 + 118 * f ** 1.5 + 13 * math.sin(f * 7) * (1 - f); y = 141 + (SOL - 145) * f ** 1.35; g = .5 + 2.6 * f; x += g * (1 if k % 2 else -1)
        d.ellipse((x - g, y - g * .4, x + g, y + g * .4), fill=NEIGE[0]); 
        if f > .3: d.line((x - g, y + g * .4 + 1, x + g * .6, y + g * .4 + 1), fill=NEIGE[4])

def lueur(im, t):                                  # la nappe de lumière sur la neige, qui respire avec le feu
    s = 1.5 * math.sin(TAU * 3 * t / N) + 1 * math.sin(TAU * 5 * t / N + 1)
    e = np.clip((YY - (SOL - 6)) / 40, -1, 2); a = np.array(im); prof = (XX - 392) / -(190 + 4 * s)
    m0 = (YY > SOL - 17 + 13 * np.clip((398 - XX) / 60 * -1 + 1, 0, 1) * 0) & (YY > 141) & (XX < 401 - np.clip(YY - SOL, 0, 60) * 1.6)
    larg = 5 + 30 * np.clip(prof, 0, 1) ** .7; cy = SOL + 3 + 6 * prof; d = np.abs(YY - cy) / larg + np.clip(prof, 0, 2) ** 2 * .8 + (bruit(61, 30, 7, 3) - .5) * .5
    for seuil, ton in ((1.02, c('5b4a5c')), (.78, c('8a6458')), (.5, c('bd8a5c')), (.24, c('e6be82'))):
        a[m0 & (prof > -.05) & (d < seuil)] = ton
    im.paste(Image.fromarray(a))

def maison(im, t):
    d = ImageDraw.Draw(im); r = random.Random(3); x0 = 318
    d.rectangle((x0, 92, W, SOL), fill=ROCHE[1])                      # le mur : des pierres, une par une
    y = 94; rang = 0
    while y < SOL:
        x = x0 - r.randint(0, 9); h = r.randint(8, 11)
        while x < W:
            w = r.randint(12, 23); pres = max(0, 1 - min(abs(x + w / 2 - 352), abs(x + w / 2 - 398)) / 42)
            tons = (ROCHE[2], ROCHE[3], ROCHE[4]); q = r.choice((0, 0, 1)); xa, xb = max(x0, x), min(W, x + w - 2)
            if xb - xa > 3:
                d.polygon([(xa + 1, y), (xb - 1, y), (xb, y + 1), (xb, y + h - 3), (xb - 1, y + h - 2), (xa + 1, y + h - 2), (xa, y + h - 3), (xa, y + 1)], fill=tons[q])
                d.line((xa + 1, y, xb - 2, y), fill=tons[q + 1]); 
                if pres > .55: d.line((xb, y + 1, xb, y + h - 3) if x + w / 2 < 375 else (xa, y + 1, xa, y + h - 3), fill=FEU[2])
            x += w
        y += h; rang += 1
    d.polygon([(x0, 92), (x0 + 4, 92), (x0 + 4, SOL), (x0, SOL)], fill=ROCHE[3])
    a, b, e, f = PORTE                              # la porte ouverte : la pièce, l'âtre au fond
    d.rectangle((a - 5, b - 6, e + 5, f), fill=c('1a1420')); d.rectangle((a - 4, b - 5, e + 4, b - 1), fill=FEU[1]); d.line((a - 4, b - 1, e + 4, b - 1), fill=FEU[3])
    d.rectangle((a - 4, b, a - 1, f), fill=FEU[1]); d.line((a - 1, b, a - 1, f), fill=FEU[3]); d.rectangle((e + 1, b, e + 4, f), fill=FEU[1]); d.line((e + 1, b, e + 1, f), fill=FEU[3])
    d.rectangle((a, b, e, f), fill=FEU[2])
    s = 1.3 * math.sin(TAU * 3 * t / N) + math.sin(TAU * 5 * t / N + 1); cx, cy = 384, 160
    for ray, ton in ((46 + s, FEU[3]), (29 + s, FEU[4]), (14 + s, FEU[5])):
        pts = [(min(e, max(a, cx + ray * math.cos(q * TAU / 28) * .8)), min(f, max(b, cy + ray * math.sin(q * TAU / 28)))) for q in range(28)]; d.polygon(pts, fill=ton)
    for yy in (b + 6,): d.rectangle((a, yy, e, yy + 3), fill=FEU[1]); d.line((a, yy + 4, e, yy + 4), fill=FEU[3])     # une poutre, des herbes qui sèchent
    for xx, l in ((376, 9), (383, 12), (391, 8)): d.line((xx, b + 9, xx, b + 9 + l), fill=FEU[1]); d.polygon([(xx - 2, b + 11 + l), (xx, b + 12), (xx + 2, b + 11 + l)], fill=FEU[1])
    d.rectangle((a, f - 3, e, f), fill=FEU[4]); d.line((a, f, e, f), fill=FEU[2])
    d.polygon([(e + 4, b - 1), (e + 25, b + 5), (e + 25, f + 5), (e + 4, f)], fill=c('201823'))                        # le battant, ouvert vers nous
    for k in range(1, 4): d.line((e + 4 + 5 * k, b + 1.4 * k, e + 4 + 5 * k, f + 1.2 * k), fill=FEU[1])
    for yy in (b + 16, f - 24): d.line((e + 5, yy, e + 24, yy + 2), fill=ROCHE[4], width=2)
    d.line((e + 25, b + 5, e + 25, f + 5), fill=ROCHE[3])
    d.rectangle((444, 118, 466, 142), fill=c('1a1420')); d.rectangle((446, 120, 464, 140), fill=FEU[3]); d.polygon([(446, 140), (446, 128), (455, 124), (464, 130), (464, 140)], fill=FEU[4])     # la fenêtre
    d.line((455, 120, 455, 140), fill=c('1a1420')); d.line((446, 130, 464, 130), fill=c('1a1420')); d.polygon([(442, 142), (468, 142), (469, 145), (441, 145)], fill=NEIGE[5])
    # le toit de chaume sous la neige : un ourlet épais, des brins qui pendent
    toit = Image.new('1', (W, HI)); ImageDraw.Draw(toit).polygon([(304, 95), (322, 62), (338, 38), (350, 18), (400, 13), (W, 10), (W, 95)], fill=1); m = np.array(toit)
    n = bruit(72, 44, 16, 3); biais = (XX - 350) + (YY - 18) * .55
    v = 3.6 + (n - .5) * 2.6 - (YY - 14) / 60 - np.clip((XX - 380) / 160, 0, .8); v = np.where(biais < 9 + 3 * np.sin(YY / 6), 5, v); v = np.where(YY < 18 + 3 * np.sin(XX / 11), 4.6, v)
    trou = (n < .335) & (YY > 48) & (YY < 84) & (biais > 22)
    peint(im, plages(np.where(trou, 0, np.clip(np.round(v), 1, 5)).astype(int)), NEIGE, m); d = ImageDraw.Draw(im)
    for yy, xx in zip(*np.nonzero(trou & (XX % 4 == 0))): d.point((int(xx), int(yy)), fill=ROCHE[4])
    d.polygon([(436, 16), (436, -2), (458, -2), (458, 15)], fill=ROCHE[2]); d.rectangle((436, 0, 439, 14), fill=ROCHE[4]); d.line((443, 5, 455, 5), fill=ROCHE[1]); d.line((441, 10, 452, 10), fill=ROCHE[1]); d.polygon([(430, 17), (440, 12), (456, 12), (466, 16)], fill=NEIGE[5])
    d.polygon([(302, 92), (W, 90), (W, 97), (302, 99)], fill=NEIGE[4]); d.line((303, 92, W, 90), fill=NEIGE[5])
    x = 303
    while x < W:
        l = r.randint(3, 8); w = r.randint(3, 6); ch = 346 < x < 402
        d.polygon([(x, 97), (x + w, 97), (x + w - 1, 97 + l), (x + 1, 97 + l - 2)], fill=FEU[1] if ch else ROCHE[2]); 
        if ch: d.line((x + 1, 97 + l - 1, x + w - 1, 97 + l), fill=FEU[3])
        x += w
    for x, l in ((311, 6), (316, 10), (322, 5), (412, 10), (419, 6), (436, 12), (471, 8)): d.polygon([(x - 1, 99), (x + 1, 99), (x, 99 + l)], fill=NEIGE[5])   # des glaçons
    d.polygon([(306, SOL + 3), (316, SOL - 5), (336, SOL - 3), (350, SOL + 2), (346, SOL + 5)], fill=NEIGE[3]); d.line((316, SOL - 5, 336, SOL - 3), fill=NEIGE[5])
    d.polygon([(424, SOL + 6), (432, SOL - 6), (456, SOL - 9), (W, SOL - 7), (W, SOL + 8)], fill=NEIGE[2]); d.line((432, SOL - 6, 456, SOL - 9, W, SOL - 7), fill=NEIGE[4])

def paysanne(im, t):
    d = ImageDraw.Draw(im); x, y = WX, SOL + 2; b = .6 * math.sin(TAU * t / N)
    p = lambda pts, f: d.polygon([(x + u, y + v + (b if v < -48 else 0)) for u, v in pts], fill=f)
    l = lambda pts, f, w=1: d.line([(x + u, y + v + (b if v < -48 else 0)) for u, v in pts], fill=f, width=w)
    J = (c('17182d'), c('242a47'), c('36415f'), c('4b5a76'))          # la laine
    p([(-17, -1), (-14, -20), (-9, -48), (8, -48), (14, -24), (19, -1), (12, 2), (-10, 2)], J[1])       # la jupe
    p([(-17, -1), (-14, -20), (-9, -48), (-5, -48), (-8, -22), (-9, 2)], J[2]); p([(4, -46), (8, -48), (14, -24), (19, -1), (12, 2), (8, -20)], J[0])
    for q in (((-2, -44), (-4, -20), (-3, 0)), ((3, -44), (4, -22), (7, 0))): l(q, J[0])
    l(((8, -48), (14, -24), (19, -1)), FEU[4]); l(((13, -24), (18, -1)), FEU[3])
    p([(-9, -47), (3, -47), (1, -14), (-11, -14)], c('6f7f8d')); p([(-9, -47), (-5, -47), (-8, -14), (-11, -14)], c('93a5ac')); l(((-11, -14), (1, -14)), J[1])   # le tablier
    p([(-10, -48), (-8, -56), (-10, -66), (-6, -73), (6, -73), (11, -66), (9, -55), (8, -48)], J[1])    # le buste sous le châle
    CH = (c('3a2438'), c('573349'), c('7a4a58'))
    p([(-9, -58), (-11, -66), (-7, -73), (0, -75), (7, -73), (12, -65), (11, -54), (4, -44), (-1, -53)], CH[1]); p([(3, -72), (7, -73), (12, -65), (11, -54), (4, -44), (5, -56)], CH[0])
    l(((-8, -64), (-2, -58), (3, -48)), CH[2]); l(((-9, -60), (-3, -54)), CH[2]); l(((8, -72), (12, -65), (11, -54), (4, -44)), FEU[4])
    # la tête : de profil, un peu penchée vers lui ; le fichu
    p([(-9, -84), (-8, -89), (-4, -92), (2, -92), (6, -88), (7, -81), (4, -75), (-1, -74), (-3, -76), (-7, -76), (-8, -78), (-8, -80), (-10, -81)], c('8a5f55'))
    p([(-9, -84), (-7, -88), (-5, -86), (-6, -80), (-7, -76), (-8, -78), (-8, -80), (-10, -81)], c('a97b66')); l(((-7, -83), (-6, -83)), c('2a1a2a')); l(((-7, -78), (-6, -78)), c('5e3a3c'))
    p([(-8, -88), (-6, -92), (0, -95), (6, -92), (9, -85), (8, -77), (10, -72), (5, -73), (1, -73), (-1, -78), (-3, -86)], c('4b5a76')); p([(3, -93), (6, -92), (9, -85), (8, -77), (10, -72), (5, -73), (4, -82)], c('2c3a58')); l(((-7, -89), (-5, -92), (0, -94)), c('7390a4')); l(((6, -92), (9, -85), (8, -77), (10, -72)), FEU[5])
    # les bras : elle vient de rompre le pain, une moitié contre elle, l'autre tendue
    p([(-7, -68), (-3, -64), (-7, -57), (-15, -56), (-16, -60), (-10, -62)], J[2]); l(((-9, -66), (-11, -62), (-16, -60)), J[3]); p([(-15, -60), (-20, -60), (-21, -57), (-15, -56)], c('a97b66'))
    pain(d, x - 25, y - 60 + b, -1)
    p([(2, -66), (5, -58), (-1, -52), (-6, -53), (-5, -57), (-1, -58)], J[0]); p([(-5, -57), (-8, -56), (-7, -53), (-4, -53)], c('8a5f55')); pain(d, x - 9, y - 55 + b, 1)

def pain(d, x, y, s):                              # une demi-miche : la croûte, la mie du côté rompu
    x, y = round(x), round(y); q = lambda *p: [(x + s * u, y + v) for u, v in p]
    d.polygon(q((-5, 3), (-6, 0), (-5, -3), (-2, -5), (3, -5), (5, -3), (4, 0), (5, 3)), fill=c('5b3426')); d.polygon(q((-5, 1), (-4, -3), (-1, -4), (2, -4), (2, 2), (-4, 2)), fill=c('9a5f38')); d.line(q((-4, -3), (-1, -4)), fill=c('d39a5a'))
    d.polygon(q((2, -4), (4, -3), (3, 0), (4, 2), (2, 2), (1, -1)), fill=c('f0dcae'))

def enfant(im):                                    # derrière la jupe, on regarde aussi
    d = ImageDraw.Draw(im); x, y = 368, SOL - 1; T = (c('2a1a2a'), c('4a2a2c'))
    d.polygon([(x - 8, y), (x - 6, y - 14), (x - 7, y - 21), (x - 4, y - 24), (x + 4, y - 24), (x + 7, y - 21), (x + 6, y - 13), (x + 9, y)], fill=T[0]); d.polygon([(x - 5, y - 28), (x - 6, y - 32), (x - 4, y - 36), (x, y - 37), (x + 4, y - 36), (x + 5, y - 32), (x + 4, y - 28), (x + 2, y - 26), (x + 2, y - 23), (x - 3, y - 23), (x - 3, y - 26)], fill=T[0])
    d.line((x + 4, y - 24, x + 7, y - 21, x + 6, y - 13, x + 9, y), fill=FEU[5]); d.line((x + 3, y - 36, x + 5, y - 32, x + 4, y - 28), fill=FEU[5]); d.polygon([(x - 4, y - 21), (x - 14, y - 26), (x - 14, y - 23), (x - 5, y - 17)], fill=T[0])

def roi(im, t):
    d = ImageDraw.Draw(im); x, y = KX, SOL + 4
    v = [1.6 * math.sin(TAU * 2 * t / N - k * .9) * k / 5 for k in range(6)]; b = .5 * math.sin(TAU * 2 * t / N)
    p = lambda pts, f: d.polygon([(x + u, y + w + (b if w < -38 else 0)) for u, w in pts], fill=f)
    l = lambda pts, f, g=1: d.line([(x + u, y + w + (b if w < -38 else 0)) for u, w in pts], fill=f, width=g)
    M = (c('1c1226'), c('351d33'), c('4f2b45'), c('6f4058')); G = (c('10152a'), c('1c2541'), c('2c3a58'))
    # la jambe arrière, à genou, et la botte percée
    p([(-24, 0), (-25, -5), (-19, -7), (-4, -8), (6, -4), (7, 0)], G[0]); p([(-6, -22), (20, -22), (18, -4), (15, 0), (-8, 0)], G[0]); p([(-4, -22), (8, -20), (9, -6), (5, 0), (-6, -2)], G[1])
    # la jambe avant
    p([(0, -24), (20, -26), (24, -22), (23, -8), (24, -4), (31, -2), (31, 0), (16, 0), (17, -16), (4, -14)], G[1]); p([(17, -25), (20, -26), (24, -22), (23, -8), (24, -4), (21, -4), (20, -20)], G[2]); l(((20, -26), (24, -22), (23, -8), (24, -4), (31, -2)), FEU[3])
    # le buste, penché ; le manteau de roi, usé, qui traîne loin derrière
    p([(-6, -20), (-7, -38), (-2, -51), (8, -52), (13, -44), (11, -30), (12, -20)], G[1]); p([(8, -50), (13, -44), (11, -30), (12, -20), (7, -20), (7, -34)], G[2]); l(((-5, -27), (12, -26)), c('5b3426'), 2); d.rectangle((x + 8, y - 28, x + 10, y - 26), fill=c('7390a4'))
    p([(6, -53), (-3, -53), (-11, -44), (-17, -28), (-25, -13), (-42, -4), (-60 , -3 + v[4]), (-55, 0), (-66, 1 + v[5]), (-50, 3), (-34, 2), (-28, 4), (-10, 2), (-4, -14), (1, -32), (5, -44)], M[1])
    p([(6, -53), (-3, -53), (-11, -44), (-17, -28), (-25, -13), (-42, -4), (-34, -4), (-20, -9), (-10, -27), (-5, -42), (1, -48)], M[2]); l(((-3, -53), (-11, -44), (-17, -28), (-25, -13), (-42, -4), (-60, -3 + v[4])), M[3])
    for q in (((-3, -40), (-9, -20), (-20, -2)), ((-1, -32), (-6, -14), (-12, 0)), ((-20, -10), (-34, -1))): l(q, M[0])
    p([(-24, -8), (-20, -10), (-19, -5), (-23, -4)], c('5a5f6c')); l(((-23, -8), (-20, -5)), M[0])             # une pièce recousue
    # le col d'hermine, mité
    p([(-7, -49), (-5, -55), (2, -58), (9, -56), (13, -50), (10, -45), (6, -48), (3, -44), (-1, -47), (-4, -44)], c('86a0ae')); p([(-7, -49), (-5, -55), (0, -57), (0, -50), (-4, -44)], c('587389')); l(((9, -56), (13, -50), (10, -45)), FEU[5])
    for u, w in ((-3, -51), (2, -53), (4, -48), (8, -52)): d.line((x + u, y + w, x + u, y + w + 1), fill=G[0])
    # la tête levée vers elle : la barbe longue, la joue creuse, la couronne cabossée
    p([(1, -57), (0, -66), (3, -72), (10, -73), (14, -70), (15, -67), (18, -64), (15, -62), (14, -58), (8, -55)], c('8a5f55')); p([(10, -72), (14, -70), (15, -67), (18, -64), (15, -62), (14, -60), (11, -62), (11, -67)], c('c4906c')); l(((12, -67), (13, -67)), c('10152a')); l(((9, -62), (10, -61)), c('5e3a3c'))
    p([(6, -62), (10, -60), (15, -61), (18, -55), (17, -48), (13, -44), (11, -49), (7, -53), (4, -57)], c('6f7f8d')); p([(12, -60), (15, -61), (18, -55), (17, -48), (14, -46), (14, -54)], c('bccac9'))
    p([(1, -57), (-2, -61), (-2, -68), (1, -73), (5, -74), (6, -68), (4, -62), (5, -57), (2, -54)], c('587389')); l(((-2, -61), (-2, -68), (1, -73)), c('86a0ae'))
    p([(0, -72), (-1, -80), (3, -77), (5, -82), (8, -77), (12, -80), (13, -72), (7, -71)], c('46607e')); l(((0, -72), (7, -71), (13, -72)), c('7390a4')); l(((8, -77), (12, -80), (13, -72)), c('b4c6ca')); l(((3, -77), (5, -82), (8, -77)), c('7390a4'))   # du fer : l'or, il n'en a plus que dans les mains
    # les bras, et la coupe
    p([(3, -50), (9, -51), (19, -43), (31, -51), (34, -48), (20, -36), (14, -37), (4, -43)], M[2]); p([(9, -51), (19, -43), (31, -51), (32, -50), (20, -40), (13, -45)], M[3]); l(((10, -51), (19, -44), (30, -51)), FEU[3]); p([(16, -37), (20, -36), (25, -40), (22, -33), (19, -35), (17, -31)], M[1])
    coupe(d, x + 38, round(y - 53 + b), t)
    p([(30, -52), (34, -54), (37, -52), (42, -53), (43, -50), (38, -47), (32, -47)], c('8a5f55')); l(((34, -54), (37, -52), (42, -53), (43, -50)), c('c4906c')); l(((36, -50), (41, -51)), c('5e3a3c'))

def coupe(d, x, y, t):
    """Un calice large et bas : l'argent, et l'or au bord, au nœud et au pied."""
    q = lambda *p: [(x + u, y + v) for u, v in p]; S = [c(v) for v in ('0d1125', '2f3f60', '587389', '9fb6be', 'e9ede2')]
    d.polygon(q((-12, -20), (12, -20), (12, -15), (9, -10), (4, -8), (3, -4), (3, -1), (8, 1), (8, 4), (-8, 4), (-8, 1), (-3, -1), (-3, -4), (-4, -8), (-9, -10), (-12, -15)), fill=S[0])
    d.polygon(q((-10, -16), (10, -16), (8, -11), (3, -9), (-3, -9), (-8, -11)), fill=S[2]); d.polygon(q((-10, -16), (-5, -16), (-4, -10), (-8, -11)), fill=S[1]); d.polygon(q((4, -16), (9, -16), (7, -12), (3, -10)), fill=S[3]); d.line(q((8, -15), (6, -12)), fill=S[4])
    for u in (-6, -2, 2, 6): d.line(q((u, -14), (u + 1, -12)), fill=OR[2])                    # une frise d'épis
    d.rectangle((x - 11, y - 19, x + 11, y - 17), fill=OR[2]); d.line((x - 11, y - 19, x + 11, y - 19), fill=OR[3]); d.line((x + 2, y - 19, x + 9, y - 19), fill=OR[4]); d.line((x - 11, y - 17, x + 11, y - 17), fill=OR[1])
    d.rectangle((x - 2, y - 6, x + 2, y - 4), fill=OR[2]); d.line((x - 1, y - 6, x + 2, y - 6), fill=OR[4]); d.line((x, y - 8, x, y - 7), fill=S[3]); d.line((x, y - 3, x, y), fill=S[3]); d.rectangle((x - 7, y + 1, x + 7, y + 3), fill=OR[2]); d.line((x - 5, y + 1, x + 7, y + 1), fill=OR[3]); d.line((x - 7, y + 3, x + 7, y + 3), fill=OR[1])
    k = t / N * 1.7
    if k < 1: xx = round(x - 10 + 18 * k); d.line((xx, y - 19, xx + 2, y - 19), fill=OR[4]); d.line((xx, y - 18, xx + 1, y - 18), fill=OR[4])
    g = round(10 * max(0, 1 - abs(k - 1.12) * 4))
    if g: d.line((x + 9 - g, y - 19, x + 9 + g, y - 19), fill=OR[4]); d.line((x + 9, y - 19 - g, x + 9, y - 19 + g), fill=OR[4]); d.rectangle((x + 8, y - 20, x + 10, y - 18), fill=(255, 255, 255))

def arbre(im):                                     # au premier plan à gauche, un vieil arbre nu qui ferme l'image
    d = ImageDraw.Draw(im); r = random.Random(15)
    def branche(x, y, a, l, w):
        n = 5; px, py = x, y
        for k in range(n):
            a += r.uniform(-.24, .24); x2, y2 = px + math.cos(a) * l / n, py - math.sin(a) * l / n; ww = max(1, round(w * (1 - .55 * k / n)))
            d.line((px, py, x2, y2), fill=ROCHE[0], width=ww)
            if ww > 1 and w < 12: d.line((px, py - ww // 2, x2, y2 - ww // 2), fill=NEIGE[4 if abs(math.cos(a)) > .5 else 2])
            px, py = x2, y2
            if k > 0 and w > 1.6 and r.random() < .85: branche(px, py, a + r.choice((-1, 1)) * r.uniform(.45, .95), l * .55, w * .55)
        if w > 1.6: branche(px, py, a + .3, l * .5, w * .5); branche(px, py, a - .4, l * .5, w * .5)
    branche(27, 128, 1.45, 60, 9); branche(28, 118, .75, 66, 7); branche(22, 112, 2.3, 50, 7)
    d.polygon([(4, HI), (12, 204), (18, 170), (18, 128), (22, 108), (33, 110), (35, 132), (38, 172), (46, 204), (62, HI)], fill=ROCHE[0]); d.polygon([(31, 112), (33, 110), (35, 132), (38, 172), (46, 204), (62, HI), (52, HI), (40, 206), (33, 172), (32, 132)], fill=ROCHE[2]); d.line([(34, 112), (36, 134), (39, 172), (47, 204), (62, HI - 1)], fill=ROCHE[4])
    for x, y, l in ((24, 128, 24), (21, 150, 20), (27, 172, 26), (29, 136, 13), (17, 184, 18), (33, 186, 20), (23, 190, 9)): d.line((x, y, x + r.randint(-2, 2), y + l), fill=ROCHE[2]); d.point((x + 1, y + 2), fill=ROCHE[4])
    d.polygon([(0, 208), (20, 203), (44, 207), (74, 216), (96, HI), (0, HI)], fill=NEIGE[1]); d.line([(0, 208), (20, 203), (44, 207), (74, 216), (96, HI)], fill=NEIGE[3])

FL = [(P.R0.randrange(W), P.R0.randrange(HI), P.R0.choice((1, 1, 2)), P.R0.random() * TAU) for _ in range(110)]
def flocons(im, t):
    d = ImageDraw.Draw(im)
    for x, y, v, p in FL:
        yy = (y + HI * t / N) % HI if v < 3 else 0; xx = (x + 6 * math.sin(TAU * t / N + p)) % W
        if xx > 345 and yy > 95: continue           # rien sous l'avancée du toit
        t_ = (CIEL[5], c('dfe6e2'))[v - 1]
        if sum(im.getpixel((int(xx), int(yy)))) < sum(t_): d.point((xx, yy), fill=t_)
def souffle(im, t):                                # son haleine, dans le froid
    d = ImageDraw.Draw(im)
    for q in (0, .5):
        f = (t / N + q) % 1
        if f < .5:
            x, y = KX + 21 + 14 * f, SOL - 57 - 10 * f; g = 1 + 5 * f; d.ellipse((x - g, y - g * .6, x + g, y + g * .6), fill=CIEL[4 if f > .3 else 5])

@functools.lru_cache(None)
def decor():
    im = Image.new('RGB', (W, HI)); loin(im); sol(im); return im
def image(t):
    im = decor().copy(); maison(im, t); lueur(im, t); enfant(im)
    d = ImageDraw.Draw(im); d.polygon([(KX - 70, SOL + 5), (KX + 20, SOL + 2), (KX + 26, SOL + 6), (KX - 20, SOL + 9), (KX - 90, SOL + 9)], fill=NEIGE[0]); d.polygon([(WX - 60, SOL + 5), (WX + 12, SOL + 1), (WX + 14, SOL + 5), (WX - 20, SOL + 7)], fill=c('5b4a5c'))
    paysanne(im, t); souffle(im, t); roi(im, t); arbre(im); flocons(im, t)
    out = Image.new('RGB', (W, P.H), c('05060e')); out.paste(im, (0, 0)); return out
if __name__ == '__main__': P.sortir('essai_pain', image, ("La deuxième, la coupe qu'un roi affamé avait jadis cédée", "à leurs ancêtres, contre un morceau de pain."))
