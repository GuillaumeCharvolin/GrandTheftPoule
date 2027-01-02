"""Le prologue, planche 12 : la dispute. La table vue de dessus, la poule au milieu, trois mains qui se tendent, une par famille. python3 prologue/planche12.py image|film"""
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
BOIS = [c(x) for x in ('120c18', '221622', '3a2428', '5a3830', '8c5638', 'c88a48', 'f8cc78')]; TAPIS = [c(x) for x in ('2a0f1c', '4a1826', '7a2832', 'a83e38', 'd8683e', 'f8b85c')]; o = P8.ORP; NOIR = c('080712'); PE = [c('8a4f3c'), c('c88458'), c('f0ba82')]; X0, Y0 = 240, 112
@functools.lru_cache(None)
def bois(): return bruit(121, 70, 3, 4), bruit(122, 9, 6, 3)
def table(im, t):
    n, n2 = bois(); e = np.hypot(XX - X0, YY - Y0) - 2 * s_(t, 2); L = np.clip(4 - e / 38, 0, 4); v = 1.4 + (n - .5) * 3 + L * .85; v = np.where(YY.astype(int) % 28 == 6, v - 1.6, v); v = np.where((XX.astype(int) + (YY.astype(int) + 22) // 28 * 97) % 190 == 0, v - 1.4, v); peint(im, crans(v, 0, 6), BOIS)
    R = np.abs(XX - X0) < 62; peint(im, crans(1.1 + (n2 - .5) * 1.2 + L * .8, 0, 5), TAPIS, R); A = np.array(im); A[(np.abs(np.abs(XX - X0) - 58) < 1.6)] = c('d89c40'); im.paste(Image.fromarray(A)); d = ImageDraw.Draw(im)
    def rond(x, y, r, h): d.ellipse((x - r, y - r, x + r, y + r), fill=h)
    def ombre(x, y, r): a = math.atan2(y - Y0, x - X0); rond(x + 6 * math.cos(a), y + 6 * math.sin(a), r, BOIS[0])
    for x, y, q in ((66, 40, 'plat'), (150, 28, 'chope'), (412, 48, 'plat'), (338, 24, 'chope'), (438, 176, 'verse'), (150, 196, 'pain'), (36, 116, 'bougie'), (446, 112, 'bougie'), (328, 200, 'plat')):
        r = dict(plat=24, chope=12, verse=1, pain=15, bougie=7)[q]; ombre(x, y, r)
        if q == 'plat': rond(x, y, 25, NOIR); rond(x, y, 24, c('9a96a4')); rond(x, y, 19, c('6a6678')); d.arc((x - 23, y - 23, x + 23, y + 23), 190, 280, fill=c('e8dcc8'), width=2); d.ellipse((x - 12, y - 9, x + 9, y + 9), fill=c('9c5a2c'), outline=NOIR); d.ellipse((x - 8, y - 7, x + 2, y), fill=c('d89048')); d.line((x + 8, y + 5, x + 17, y + 11), fill=c('f0e4c8'), width=3)
        if q == 'chope': rond(x, y, 13, NOIR); rond(x, y, 12, c('8a5a34')); rond(x, y, 9, c('f0e0c0')); rond(x - 2, y - 2, 4, c('fffaf0')); d.rectangle((x + 12, y - 4, x + 18, y + 4), fill=c('6a4430'), outline=NOIR)
        if q == 'pain': d.ellipse((x - 21, y - 11, x + 21, y + 11), fill=c('b87838'), outline=NOIR); d.ellipse((x - 17, y - 9, x + 10, y + 3), fill=c('dca050')); [d.line((x - 10 + j * 9, y - 7, x - 6 + j * 9, y + 5), fill=c('7a4a24'), width=2) for j in range(3)]
        if q == 'bougie': rond(x, y, 8, NOIR); rond(x, y, 7, c('b8a890')); rond(x, y, 4, c('f0e4c8')); rond(x, y, 2.5 + .6 * s_(t, 5, x), c('ffd060'))
        if q == 'verse':                 # une chope renversée : la première goutte versée
            d.polygon([(388, 170), (404, 160), (424, 168), (430, 182), (416, 196), (394, 192), (376, 184)], fill=c('7a4a28')); d.polygon([(394, 172), (406, 165), (420, 171), (414, 178)], fill=c('c88a48')); d.polygon([(428, 164), (456, 160), (458, 188), (430, 188)], fill=c('8a5a34'), outline=NOIR); d.rectangle((434, 163, 452, 169), fill=c('c08a50')); d.ellipse((422, 164, 434, 188), fill=c('2a1820'), outline=NOIR)
def poule(im, t):                        # vue de dessus : la roue ouverte derrière elle, la tête vers nous
    d = ImageDraw.Draw(im); d.ellipse((X0 - 46, Y0 - 30, X0 + 46, Y0 + 48), fill=TAPIS[1]); q_ = 1.2 * s_(t, 1)
    def f(p, l):
        for rang, (n, r) in enumerate(((13, 74), (9, 54))):
            for q in sorted(range(n), key=lambda q: -abs(q - (n - 1) / 2)):
                a = math.radians(14 + 152 * q / (n - 1)); ca, sa = math.cos(a), math.sin(a); e = 7.6 - rang; B = lambda m, w: (m * ca - w * sa, -8 - m * sa * .92 - w * ca); p([B(6, -2), B(r * .7, -5), B(r * .92, -e), B(r + 6, -e * .7), B(r + 9, 0), B(r + 6, e * .7), B(r * .92, e), B(r * .7, 5), B(6, 2)], o[0]); p([B(6, -1), B(r * .7, -4), B(r * .92, -e + 1), B(r + 5, -e * .6), B(r + 7.5, 0), B(r + 5, e * .6), B(r * .92, e - 1), B(r * .7, 4), B(6, 1)], o[2 + (q + rang) % 2]); l([B(8, 0), B(r * .85, 0)], o[4]); u, v = B(r, 0); C = lambda s: [(u + s * math.cos(z * TAU / 12), v + s * math.sin(z * TAU / 12)) for z in range(12)]; p(C(6), o[4]); p(C(4.2), c('2f9a90')); p(C(2), c('12304a'))
        E = lambda rx, ry, cx, cy: [(cx + rx * math.cos(z * TAU / 20), cy + ry * math.sin(z * TAU / 20)) for z in range(20)]
        p(E(25, 32, 0, 2), o[2]); p(E(19, 27, -2, 0), o[3]); p(E(10, 20, -3, -2), o[4])
        for g in (-1, 1): p([(g * 10, -18), (g * 26, -8), (g * 28, 10), (g * 17, 25), (g * 9, 12)], o[1]); p([(g * 12, -14), (g * 24, -6), (g * 25, 9), (g * 17, 21), (g * 11, 10)], o[3]); [l([(g * (14 + j * 3), -6 + j * 2), (g * (16 + j * 2), 14)], o[1]) for j in range(3)]
        p(E(13, 14, q_, 33), o[2]); p(E(11, 12, q_ - 1, 32), o[4]); p([(q_ - 4, 44), (q_ + 4, 44), (q_, 55)], c('fff0b0')); l([(q_, 45), (q_, 53)], o[1]); p([(q_ - 3, 22), (q_, 17), (q_ + 3, 22), (q_ + 4, 30), (q_ + 2, 41), (q_ - 2, 41), (q_ - 4, 30)], c('c4303a')); l([(q_ - 1, 20), (q_ - 1, 38)], c('f0705a'))
        for g in (-1, 1): p([(q_ + g * 7, 34), (q_ + g * 11, 35), (q_ + g * 9, 40), (q_ + g * 6, 39)], NOIR); l([(q_ + g * 8, 36), (q_ + g * 9, 36)], c('ffffff'))
    piece(im, X0, Y0, f)
def main(im, t, qui, bx, by, tx, ty, avance, k=1.):
    """Un bras vu de dessus : du bord (bx, by) vers la poule (tx, ty)."""
    T = P9.FAM[qui]; a = math.atan2(ty - by, tx - bx); L = math.hypot(tx - bx, ty - by) * avance + 1.6 * s_(t, 1, bx); ca, sa = math.cos(a), math.sin(a); s = 1 if qui != 'belette' else -1; ov = 2 * s_(t, 2, by)
    def f(p, l, ombre=0):
        Q = lambda *z: [((L + u * k) * ca - v * k * s * sa, (L + u * k) * sa + v * k * s * ca) for u, v in z]; h = (lambda x: BOIS[0]) if ombre else (lambda x: x)
        for u0, v0, u1, v1, w in ((-6, -13, 20, -21 - ov, 6), (-2, -5, 30, -8 - ov * .5, 6), (-2, 4, 31, 5, 6), (-4, 12, 25, 17 + ov, 6)): p(Q((u0, v0 - w / 2), (u1, v1 - w * .42), (u1 + 3, v1), (u1, v1 + w * .42), (u0, v0 + w / 2)), h(PE[1])); l(Q((u0 + 4, v0 - 1), (u1, v1 - 1)), h(PE[2]), 2)
        p(Q((-26, 10), (-12, 27), (2, 34 + ov), (5, 30 + ov), (-4, 20), (-6, 10)), h(PE[1])); l(Q((-14, 22), (1, 31 + ov)), h(PE[2]), 2)
        p(Q((-36, -11), (-24, -17), (-2, -17), (4, -8), (4, 9), (-6, 17), (-24, 15), (-36, 11)), h(PE[1])); p(Q((-34, -10), (-24, -15), (-4, -15), (0, -8), (-8, 0), (-34, 2)), h(PE[2])); [l(Q((0, v), (-9, v * .9)), h(PE[0])) for v in (-9, -1, 8)]
        if qui == 'ours': [l(Q((-28 + j * 5, -8 + j % 3 * 6), (-25 + j * 5, -6 + j % 3 * 6)), h(c('6a4028'))) for j in range(5)]
        if qui == 'renard': p(Q((8, -12), (13, -13), (13, -5), (8, -4)), h(o[3])); p(Q((9, -10), (12, -10), (12, -7), (9, -7)), h(c('2f9a90')))
        F = c('ece0cc') if qui == 'belette' else T[2] if qui == 'renard' else c('6a4028'); p(Q((-300, -40), (-60, -27), (-38, -20), (-38, 20), (-60, 27), (-300, 40)), h(T[1])); p(Q((-300, -40), (-60, -27), (-38, -20), (-38, -8), (-300, -14)), h(T[2])); p(Q((-300, 40), (-60, 27), (-38, 20), (-38, 10), (-300, 20)), h(T[0])); [l(Q((-290, v), (-60, v * .6)), h(T[0])) for v in (-6, 6)]
        p(Q((-48, -24), (-34, -21), (-34, 21), (-48, 24)), h(F)); l(Q((-34, -20), (-34, 20)), h(o[3]), 2); l(Q((-49, -24), (-49, 24)), h(o[3]), 2)
    m = Image.new('RGBA', (W, HI)); d = ImageDraw.Draw(m); dx, dy = 11 * -ca, 11 * -sa + 9; f(lambda p, h: d.polygon([(bx + u + dx, by + v + dy) for u, v in p], fill=BOIS[0]), lambda p, h, w=1: None, 1); M = np.array(m)[..., 3] > 0; A = np.array(im); A[M] = (A[M] * .42).astype(np.uint8); im.paste(Image.fromarray(A)); piece(im, round(bx), round(by), f)
def oeuf(im, x, y):                      # celui de la veillée, resté sur la nappe
    A = np.array(im); e = lambda a, b, r, h: ((XX - a) / r) ** 2 + ((YY - b) / h) ** 2 < 1
    A[e(x - 4, y + 3, 11, 8)] = c('3c1420'); M = e(x, y, 11, 8.4); A[M] = c('6c3410')
    for a, b, r, h, k in ((0, 0, 10, 7.4, 'b06c18'), (1, -1, 8.6, 6.2, 'e8a828'), (2, -2, 6, 4, 'ffdc60'), (3.5, -3, 2.4, 1.6, 'fffbd8')): A[e(x + a, y + b, r, h)] = c(k)
    im.paste(Image.fromarray(A))
def image(t, u=1.):
    im = Image.new('RGB', (W, HI)); table(im, t); oeuf(im, 212, 186); poule(im, t); main(im, t, 'renard', 362, 292, 290, 163, .35 + .65 * u); main(im, t, 'ours', -50, 176, 160, 128, .3 + .7 * u, 1.18); main(im, t, 'belette', 520, 30, 318, 100, .3 + .7 * u, .96)
    e = np.hypot((XX - 240) / 1.25, YY - 112); q = np.select([e > 212, e > 182, e > 152], [.45, .62, .82], 1.); return cadre(Image.fromarray((np.array(im) * q[..., None]).astype(np.uint8)))
TEXTE = ("Comme elle était née de l'épée, de la coupe et de la boussole, chaque famille", "tendit la main vers elle, en jurant qu'elle lui revenait."); T = 160
def une(f): u = min(1, max(0, (f - 62) / 20)); return P.lu(image(f % N, 1 - (1 - u) ** 3), f, T, TEXTE)
if __name__ == '__main__': P.filme('planche12', une, T) if sys.argv[1:2] == ['film'] else P.sortir('planche12', image, TEXTE)
