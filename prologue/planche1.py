"""Le prologue, planche 1 : le royaume. Un matin d'or : le village au pied de l'arbre géant, au milieu de l'île. python3 prologue/planche1.py image|film"""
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
CIEL = [c(x) for x in ('4a86b4', '68a4c4', '8cc0d0', 'b4d8d4', 'dce8cc', 'f8eec0', 'fffbe4')]
LOIN = [c(x) for x in ('6a8cac', '86a6bc', 'a8c2c8', 'd4e0d4', 'fbf6e2')]
PRE = [c(x) for x in ('1f4a3a', '35683e', '558a40', '80aa48', 'b2c858', 'e2e07c')]
FEU = [c(x) for x in ('123428', '1e4c32', '34703a', '589244', '8cb84e', 'cadc6a')]
TRONC = [c(x) for x in ('3a2430', '5c3a34', '8a5a3c', 'bc8648', 'ecc070')]
BLE = [c(x) for x in ('7a4a24', 'b07a2c', 'dca63c', 'f6cc5c', 'fff0a0')]
NOIR = c('1c1826')
def colline(im, L, n, pal, base, pente=26): peint(im, crans(base + (n - .5) * 4 - (YY - L) / pente, 0, len(pal) - 1), pal, YY >= L)
@functools.lru_cache(None)
def decor():
    im = Image.new('RGB', (W, HI)); n = bruit(11, 90, 22, 5); d_ = np.clip((np.roll(n, 4, 0) - n) * 24, -1.2, 1.4); v = 1 + YY / 30 + np.clip((n - .5) * 9, 0, 1) * (1.8 + d_) - np.hypot((XX - 70) / 120, (YY - 62) / 70) * .8 + .8; peint(im, crans(v, 0, 6), CIEL)
    n = bruit(12, 16, 26, 4); L = 118 - 62 * np.exp(-((XX - 90) / 46) ** 2) - 44 * np.exp(-((XX - 20) / 40) ** 2) - 52 * np.exp(-((XX - 168) / 42) ** 2) - 30 * np.exp(-((XX - 330) / 50) ** 2) - (n - .5) * 26
    v = 1.4 + (bruit(13, 9, 40, 4) - .5) * 5 - np.clip((XX % 77 - 38) / 40, -1, 1) * .5 + (YY < L + 16 + (n - .5) * 24) * 2.2; peint(im, crans(v, 0, 4), LOIN, YY >= L)
    peint(im, crans(2 + (bruit(14, 30, 3, 3) - .5) * 5, 0, 3), [c(x) for x in ('3f86a4', '5aa0b4', '86c0c4', 'd0e8d8')], (YY >= 110) & (XX > 352) & (YY < 134)); n = bruit(15, 50, 9, 4)
    colline(im, 122 - 6 * np.sin(XX / 60) + np.clip((XX - 340) / 9, 0, 12), n, PRE, 3.4, 40); d = ImageDraw.Draw(im); r = random.Random(4)
    for x, y, w, k in ((22, 136, 34, 0), (72, 130, 26, 1), (92, 143, 36, 0), (398, 142, 34, 0), (446, 150, 30, 1), (372, 134, 20, 1)):       # les champs, les haies
        P_ = [(x - w, y + 5), (x - w * .5, y - 5), (x + w, y - 4), (x + w * .6, y + 6)]; d.polygon(P_, fill=BLE[2 if k else 3]); [d.line((x - w + q * 7 + 4, y + 5, x - w * .5 + q * 7, y - 4), fill=BLE[1 if k else 2]) for q in range(int(w * 1.5 / 7))]; d.line(P_[:3], fill=FEU[1], width=2)
    for _ in range(70): x, y = r.randrange(W), r.uniform(126, 156); (abs(x - 246) > 90) and (d.ellipse((x - 4, y - 6, x + 4, y + 1), fill=FEU[1]), d.ellipse((x - 4, y - 6, x + 1, y - 2), fill=FEU[3]))
    colline(im, 164 - 26 * np.exp(-((XX - 246) / 106) ** 2) + 2 * np.sin(XX / 17), bruit(16, 30, 8, 4), PRE, 3.5, 24)
    # l'arbre géant
    m = Image.new('1', (W, HI)); ImageDraw.Draw(m).polygon([(192, 150), (214, 140), (224, 118), (222, 92), (200, 66), (212, 62), (234, 78), (240, 50), (256, 50), (260, 78), (284, 60), (296, 66), (272, 94), (270, 118), (280, 140), (304, 150), (270, 146), (248, 151), (222, 146)], fill=1); peint(im, crans(2.2 - (XX - 236) / 17 + (bruit(17, 4, 30, 4) - .5) * 4.5 - np.clip(86 - YY, 0, 30) / 16, 0, 4), TRONC, np.array(m))
    n, n2 = bruit(18, 20, 15, 4), bruit(19, 7, 5, 3); M = np.zeros((HI, W), bool); V = np.zeros((HI, W))
    for x, y, a, b in ((246, 40, 62, 38), (170, 62, 40, 24), (322, 64, 42, 24), (204, 38, 46, 30), (290, 38, 48, 30), (150, 76, 24, 13), (346, 78, 26, 13), (246, 72, 34, 15)):
        q = np.hypot((XX - x) / a, (YY - y) / b) + (n - .5) * .5 + (n2 - .5) * .22; u = q < 1; M |= u; V = np.where(u, 2.7 - (XX - x) / a * 1.2 - (YY - y) / b * 1.7, V)
    peint(im, crans(V + (n2 - .5) * 3.4, 0, 5), FEU, M); return im
def maison(d, x, y, w, h, toit, fen=1):
    d.rectangle((x - w, y - h, x + w, y), fill=c('ecd8ac'), outline=NOIR); d.rectangle((x + w * .3, y - h + 1, x + w - 1, y - 1), fill=c('b89a7c')); q = h * .95; a, b, e = [c(z) for z in toit]
    d.polygon([(x - w - 3, y - h), (x - w + 4, y - h - q), (x + w - 4, y - h - q), (x + w + 3, y - h)], fill=b, outline=NOIR); d.polygon([(x - w - 1, y - h - 1), (x - w + 5, y - h - q + 1), (x + w * .1, y - h - q + 1), (x + w * .3, y - h - 1)], fill=e); d.line((x - w - 1, y - h - 1, x + w + 1, y - h - 1), fill=a)
    d.rectangle((x - 2, y - h * .55, x + 1, y - 1), fill=c('5a3630'))
    if fen: [d.rectangle((x + u - 1, y - h * .7, x + u + 1, y - h * .7 + 3), fill=c('48607a')) for u in (-w * .6, w * .62)]
R, V_, B = ('6a2030', 'a83c3c', 'dc6c50'), ('20482e', '3c7a48', '7cb058'), ('3a2a5c', '644a90', '9c7ec0'); O = ('7a4420', 'b87434', 'eab45c')
def village(im, t):
    d = ImageDraw.Draw(im); d.rectangle((318, 96, 330, 146), fill=c('ecd8ac'), outline=NOIR); d.rectangle((325, 97, 329, 145), fill=c('b89a7c')); d.polygon([(314, 96), (324, 74), (334, 96)], fill=c('4a6a8c'), outline=NOIR); d.polygon([(316, 95), (323, 77), (323, 95)], fill=c('8cb8c8')); d.ellipse((320, 100, 326, 106), fill=c('fff4d0'), outline=NOIR)
    for q in ((172, 150, 9, 9, O), (344, 152, 10, 9, O), (300, 151, 9, 9, O), (150, 160, 11, 10, O), (196, 158, 12, 12, V_), (364, 164, 11, 10, O), (322, 163, 13, 13, B), (128, 170, 11, 10, O), (174, 171, 12, 11, O), (346, 176, 12, 11, O), (290, 169, 11, 10, O), (222, 170, 16, 16, R)): maison(d, *q)
    for x, y, q in ((222, 139, 'ours'), (196, 134, 'renard'), (322, 137, 'belette')):
        d.line((x, y, x, y - 27), fill=NOIR, width=2); w = [1.3 * s_(t, 2, j * .8 + x) * j / 3 for j in range(4)]; T = P9.FAM[q]; H = [(x + 1 + j * 5, y - 27 + w[j]) for j in range(4)]; d.polygon(H + [(a, b + 11) for a, b in H[::-1]], fill=T[1], outline=NOIR); d.line([(a, b + 11) for a, b in H], fill=c('f4c850')); emblemes.pose(im, x + 9, y - 21 + w[2], q, True)
    for i, (x, y) in enumerate(((180, 138), (140, 148), (352, 162), (298, 156))):              # les fumées
        for j in range(5): f = ((t / N + j / 5 + i * .13) % 1); r = 1 + 3 * f; X = x + 9 * f + 2 * math.sin(TAU * f + i); (f < .85) and d.ellipse((X - r, y - 26 * f - r, X + r, y - 26 * f + r), fill=c('dfe4d8') if f < .5 else c('c4d8d4'))
def devant(im, t):
    L = 186 + 9 * np.cos((XX - 250) / 80); colline(im, L, bruit(20, 26, 7, 4), PRE, 3.3, 15); d = ImageDraw.Draw(im); d.polygon([(232, 172), (244, 172), (262, 186), (250, 200), (286, 224), (206, 224), (222, 200), (240, 187)], fill=c('d8b078')); d.polygon([(240, 172), (244, 172), (262, 186), (250, 200), (286, 224), (262, 224), (238, 200), (252, 187)], fill=c('b08a60'))
    for x, y, i in ((214, 206, 5), (270, 210, 2), (283, 212, 10), (236, 196, 14)): P9.paysan(im, t, x + round(2 * s_(t, 1, i)), y, i)
    d = ImageDraw.Draw(im); r = random.Random(6)                         # le blé au premier plan, dans le vent
    for i in range(900):
        x = r.uniform(-4, W); e = min(x, W - x); 
        if e > 176: continue
        h = 26 + r.uniform(-7, 7) - e * .09; y = 226 + r.uniform(0, 12) - (176 - e) * .03; w = 3.2 * s_(t, 1, x / 30) + 1.2 * s_(t, 3, x / 9); k = r.choice((0, 1, 1, 2)); d.line((x, y, x + w, y - h), fill=BLE[k]); d.line((x + w, y - h, x + w * 1.3 + 1, y - h - 6), fill=BLE[k + 2], width=2)
def image(t):
    im = decor().copy(); village(im, t); devant(im, t); d = ImageDraw.Draw(im)
    for i in range(6): x, y, e = 60 + i * 15 + 10 * s_(t, 1, i), 34 + (i * 17) % 26, 2 * s_(t, 4, i); d.line((x - 4, y - e, x, y, x + 4, y - e), fill=c('3a5070'))
    return cadre(im)
TEXTE = ("Il y a bien longtemps, sur une île loin de tout, prospérait un village", "que gouvernaient trois familles nobles."); T = 144
def une(f): return P.lu(image(f % N), f, T, TEXTE)
if __name__ == '__main__': P.filme('planche1', une, T) if sys.argv[1:2] == ['film'] else P.sortir('planche1', image, TEXTE)
