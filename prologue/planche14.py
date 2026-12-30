"""Le prologue, planche 14 : le réveil. Trois cents ans plus tard, tout près : la poule grise de poussière, prise dans les racines ; un œil s'ouvre, l'or revient, un œuf roule. python3 prologue/planche14.py image|film"""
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
OMBRE = [c(x) for x in ('070b14', '0d1620', '14242c', '1f3838', '34544a', '5a7c58', '98a86a')]; RACINE = [c(x) for x in ('0c0d14', '1a1820', '2c2628', '483a30', '6c5638', '9a7e48')]; MOUSSE = [c(x) for x in ('1c3a30', '2f5a3c', '4f7e44', '86a850')]; o = P8.ORP; NOIR = c('06080e')
K, X, Y = 4.1, 150, 296; EX, EY = X + round(17 * K), Y - round(49 * K)          # l'œil
@functools.lru_cache(None)
def fond():
    im = Image.new('RGB', (W, HI)); n = bruit(141, 44, 34, 5); r = np.clip(1.4 - np.abs((XX - 400) + (YY - 0) * .62) / 62, 0, 1); v = 1 + (n - .5) * 4.2 + r * 2.6 - np.clip(YY - 150, 0, 80) / 60; peint(im, crans(v, 0, 6), OMBRE)
    im2 = np.array(im); n2 = bruit(142, 7, 40, 4)
    for x0, a, w, p in ((300, 14, 20, 0), (356, -20, 13, 1), (440, 18, 26, 2), (24, 12, 22, 3), (398, 8, 9, 4)):
        cx = x0 + a * np.sin(YY / 44 + p) + 5 * np.sin(YY / 13 + p); q = (XX - cx) / (w * (.75 + YY / 420)); m = np.abs(q) < 1; i = Image.fromarray(im2); peint(i, crans(2.1 + q * 1.1 + (n2 - .5) * 3.4 + r * 1.4, 0, 5), RACINE, m); im2 = np.array(i); im2[(np.abs(np.abs(q) - 1) < .07)] = NOIR
    im = Image.fromarray(im2); n3 = bruit(143, 34, 7, 4); peint(im, crans(1.4 + (n3 - .5) * 4 + np.clip((XX - 250) / 130, 0, 1.2), 0, 3), MOUSSE, YY > 198 + 5 * np.sin(XX / 37) + (n3 - .5) * 14); return im
@functools.lru_cache(None)
def poules():
    a = Image.new('RGBA', (W, HI)); g = lambda f: lambda p, l: f(lambda z, h: p([(u * K, v * K) for u, v in z], h), lambda z, h, w=1: l([(u * K, v * K) for u, v in z], h, max(2, round(w * 2.4))))
    piece(a, X, Y, g(lambda p, l: P8.roue(p, l, 0))); piece(a, X, Y, g(lambda p, l: P8.corps(p, l, False))); or_ = np.array(a); n, n2 = bruit(144, 26, 16, 5), bruit(145, 8, 6, 4)
    # la même, sous trois siècles de poussière et de mousse
    L = or_[..., :3].mean(2); q = np.clip(np.round(L / 255 * 5 + (n2 - .5) * 1.6), 0, 5).astype(int); G = np.array([c(x) for x in ('1c2224', '343c3a', '50584e', '707562', '969678', 'bcb890')], np.uint8)[q]; vieux = or_.copy(); noir = or_[..., :3].sum(2) < 60; vieux[..., :3] = np.where(noir[..., None], or_[..., :3], G)
    m = (n > .56) & ~noir; vieux[m, :3] = np.array(MOUSSE, np.uint8)[np.clip(np.round((n2[m] - .5) * 4 + 1.4 + L[m] / 255), 0, 3).astype(int)]; return or_, vieux, n
def oeil(im, t, u, eclat):
    d = ImageDraw.Draw(im); T = (lambda h, g: tuple(int(a * eclat + b * (1 - eclat)) for a, b in zip(c(h), c(g)))); E = lambda r, k=1.: (EX - r, EY - r * k, EX + r, EY + r * k); d.ellipse(E(17), fill=T('d48a24', '50584e'))
    if u > .05:
        h = 13 * u; d.ellipse((EX - 13, EY - h, EX + 13, EY + h), fill=c('fff6d0')); r = 9; m = Image.new('L', (W, HI)); q = ImageDraw.Draw(m); q.ellipse((EX - 13, EY - h, EX + 13, EY + h), fill=1); i = im.copy(); q = ImageDraw.Draw(i); q.ellipse((EX - 5, EY - 10, EX + 13, EY + 10), fill=c('d8861c')); q.ellipse((EX - 3, EY - 8, EX + 11, EY + 8), fill=c('f8c040')); q.ellipse((EX, EY - 6, EX + 9, EY + 6), fill=NOIR); q.rectangle((EX + 1, EY - 5, EX + 4, EY - 2), fill=c('ffffff')); q.rectangle((EX + 6, EY + 2, EX + 7, EY + 3), fill=c('f8d880')); im.paste(i, (0, 0), m.point(lambda v: v * 255)); d = ImageDraw.Draw(im); d.arc((EX - 16, EY - h - 3, EX + 16, EY + h + 3), 185, 355, fill=NOIR, width=3)
    else: d.ellipse(E(14, .95), fill=T('f3b838', '707562')); d.arc((EX - 14, EY - 12, EX + 14, EY + 8), 15, 165, fill=NOIR, width=3); [d.line((EX + a, EY + 8 - abs(a) * .3, EX + a * 1.25, EY + 12 - abs(a) * .3), fill=NOIR) for a in (-9, 0, 9)]
def image(t, u=1., eclat=1., oeuf=1.):
    im = fond().copy(); d = ImageDraw.Draw(im); r = random.Random(3)
    if eclat > 0:                        # la lueur revient
        A = np.array(im).astype(float); e = np.hypot(XX - 220, YY - 110)
        for q, h in ((250, .08), (190, .10), (140, .14)): m = e < q * eclat + 2 * s_(t, 2); A[m] = A[m] * (1 - h) + np.array((255, 200, 90)) * h
        im = Image.fromarray(A.astype(np.uint8))
    or_, vieux, n = poules(); e = np.hypot(XX - EX, YY - EY) / 330 + (n - .5) * .5; M = (e < eclat * 1.35 - .12)[..., None]; bord = (np.abs(e - (eclat * 1.35 - .12)) < .02) & (or_[..., 3] > 0) & (eclat < 1); A = np.where(M, or_, vieux); A[bord, :3] = c('fff6c0'); a = Image.fromarray(A.astype(np.uint8)); im.paste(a, (0, 0), a); oeil(im, t, u, eclat); d = ImageDraw.Draw(im)
    # la toile d'araignée, entre la crête et la racine
    fil = c('b8c4b4'); w = 1.2 * s_(t, 1); C = (292, 26 + w); P_ = [(238, 8), (252, 44), (290, 74), (336, 60), (346, 16), (310, -8), (264, -8)]
    [d.line((*C, *p), fill=fil) for p in P_]
    for k in (.3, .55, .8): d.line([(C[0] + (x - C[0]) * k, C[1] + (y - C[1]) * k + 2 * k) for x, y in P_ + P_[:1]], fill=c('8a988c'))
    # le lierre qui pend, les racines devant
    for x, L, ph in ((66, 70, 0), (96, 44, 1), (366, 92, 2), (404, 60, 3), (462, 110, 4), (18, 96, 5)):
        g = [(x + 3 * math.sin(y / 14 + ph) + y / 60 * 1.6 * s_(t, 1, ph), y) for y in range(0, L, 4)]; d.line(g, fill=MOUSSE[0], width=2)
        for j, (a, b) in enumerate(g[1::2]): s = 1 if j % 2 else -1; d.polygon([(a, b), (a + s * 4, b - 3), (a + s * 9, b), (a + s * 5, b + 5)], fill=MOUSSE[1 + (j + ph) % 3], outline=NOIR)
    d.line([(0, 190), (60, 178), (130, 192), (196, 186), (262, 206)], fill=NOIR, width=17); d.line([(0, 190), (60, 178), (130, 192), (196, 186), (262, 206)], fill=RACINE[3], width=14); d.line([(0, 185), (60, 173), (130, 187), (196, 181), (258, 201)], fill=RACINE[5 if eclat > .5 else 4], width=4)
    if oeuf > 0:                         # l'œuf roule depuis elle, tout neuf
        x, y, an = 262 + 98 * oeuf, 193 + 4 * math.sin(oeuf * 3), 2.2 * TAU * (oeuf - 1) * .5 - .25; B = np.array(im).astype(int); e = np.hypot((XX - x) / 1.3, YY - y)
        for q, h in ((66, 8), (48, 12), (34, 20)): B[e < q + 1.5 * s_(t, 2)] += np.array((h * 2, int(h * 1.5), h // 3))
        im.paste(Image.fromarray(np.clip(B, 0, 255).astype(np.uint8))); ca, sa = math.cos(an), math.sin(an)
        def f(p, l):
            E = lambda rx, ry, cx=0, cy=0: [(u * ca - v * sa, u * sa + v * ca) for z in range(28) for u, v in [(cx + rx * math.cos(z * TAU / 28) * (1 + .13 * math.sin(z * TAU / 28)), cy + ry * math.sin(z * TAU / 28))]]; p(E(18, 23), o[1]); p(E(17, 22, -1, -1), o[2]); p(E(14.5, 19, -2, -2.5), o[3]); p(E(10, 13.5, -4, -6), o[4]); p(E(3.6, 5, -7, -11), o[5])
        piece(im, round(x), round(y), f); z = (t / N * 2) % 1; d = ImageDraw.Draw(im)
        if z < .35 and oeuf >= 1: r_ = round(16 * math.sin(math.pi * z / .35)); d.line((x - 7 - r_, y - 12, x - 7 + r_, y - 12), fill=c('ffffff')); d.line((x - 7, y - 12 - r_, x - 7, y - 12 + r_), fill=c('ffffff'))
    d = ImageDraw.Draw(im)
    for _ in range(80): x, p, w = r.uniform(180, 440), r.random(), r.uniform(1, 6); f = (t / N + p) % 1; yy = 210 * f; d.point((x - yy * .4 + w * math.sin(TAU * f), yy), fill=c('d8d49a') if p < .4 else c('8a9a74'))
    return cadre(im)
TEXTE = ("Trois cents ans plus tard, elle se réveilla,", "et pondit à nouveau !"); T = 176
def une(f):
    m = lambda a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (f - a) / (b - a)))); n = min(len(TEXTE[0]), int((f - 14) * 2.8)) if f < 98 else len(TEXTE[0]) + int((f - 98) * 2.8); v = m(48, 53) if f < 64 else 1 - m(64, 66) if f < 67 else m(67, 70); return P.lu(image(f % N, v, m(66, 92), m(98, 124)), f, T, TEXTE, n)
if __name__ == '__main__': P.filme('planche14', une, T) if sys.argv[1:2] == ['film'] else P.sortir('planche14', image, TEXTE)
