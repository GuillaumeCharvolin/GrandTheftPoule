"""Le prologue, planche 10 : la victoire. Le petit matin, une immense voile au paon déchirée sur la plage ; un enfant la regarde.
Le hameau de la côte est debout, au loin. On ne montre rien de la bataille. python3 prologue/planche10.py image|film"""
import functools, math, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P, planche9 as P9
from planche4 import W, HI, N, TAU, c, XX, YY, bruit, plages, peint
from planche7 import s_
from planche8 import piece
AUBE = [c(x) for x in ('3e4a78', '5e5c8e', '8a719e', 'b98aa2', 'e0a498', 'f6c498', 'fce0ae', 'fff5d6')]
MER = [c(x) for x in ('34406c', '4d5686', '77709a', 'ac8aa2', 'e2a998', 'fad3a0', 'fff3d0')]
SABLE = [c(x) for x in ('4a3a58', '6e5068', '9a6e76', 'c49482', 'e4bc92', 'f7dcae')]
VOILE = [c(x) for x in ('2c1226', '4a1a2e', '741f34', 'a03238', 'cc5440', 'f08c5c')]
BOIS = [c(x) for x in ('1c1424', '38242e', '64403a', 'a06a48', 'e8ac6c')]
NOIR = c('120e1c'); HZ, SX = 112, 176     # l'horizon, le soleil

@functools.lru_cache(None)
def ciel():
    im = Image.new('RGB', (W, HI)); n = bruit(101, 120, 18, 5); n2 = bruit(102, 60, 10, 4); e = np.hypot((XX - SX) / 1.9, YY - HZ + 4)
    masse = np.clip((n - .48) * 8, 0, 1); dessous = np.clip((np.roll(n, -3, 0) - n) * -26, -1.2, 1.5); v = 7.2 - e / 17 - masse * (1.1 - dessous * 1.1) + (n2 - .5) * .6 + np.clip((YY - 60) / 60, 0, 1) * 1.2
    peint(im, plages(np.clip(np.round(v), 0, 7).astype(int)), AUBE); d = ImageDraw.Draw(im); d.ellipse((SX - 17, HZ - 22, SX + 17, HZ + 12), fill=c('fffdf0')); return im
RIVE = lambda t: 158 - 14 * np.clip((XX - 60) / 300, 0, 1) + 3 * np.sin(XX / 31) + 1.6 * np.sin(XX / 13 + 1) + 2.2 * s_(t, 1)
def mer(im, t):
    n = bruit(103, 30, 3.4, 4); a = TAU * t / N; pr = (YY - HZ) / 50; e = np.abs(XX - SX - 3 * np.sin(YY / 3 + a)) / (10 + pr * 34)
    v = 3.4 - pr * 1.5 + (n - .5) * 3.6 + np.clip(2.9 - e * 1.7, 0, 3) + .6 * np.sin(n * 20 + YY / 2 + a * 2) - np.abs(XX - SX) / 210; peint(im, plages(np.clip(np.round(v), 0, 6).astype(int), 1), MER, YY >= HZ); d = ImageDraw.Draw(im); d.line((0, HZ, W, HZ), fill=AUBE[6])
def epaves(im, t):                       # la flotte, ce qu'il en reste
    d = ImageDraw.Draw(im); F = c('5c4a72'); G = c('7c5e80'); R = c('9a4a5a')
    for i, (x, y, k, a) in enumerate(((214, 116, .5, -.5), (284, 119, .8, .42), (122, 115, .4, .35), (452, 118, .7, -.36))):
        y += round(.5 * s_(t, 1, i)); q = lambda *p: [(x + k * (u * math.cos(a) - v * math.sin(a)), y + k * (u * math.sin(a) + v * math.cos(a))) for u, v in p]
        d.polygon(q((-17, -12), (12, -9), (17, 3), (-10, 6)), fill=F); d.line(q((-17, -12), (12, -9)), fill=G); d.line(q((-4, -9), (-2, -48)), fill=F, width=2 if k > .6 else 1); d.line(q((-12, -38), (9, -36)), fill=F); d.polygon(q((-11, -37), (7, -36), (4, -24), (0, -28), (-3, -18), (-7, -26)), fill=R); d.line((x - 13 * k, y + 3, x + 15 * k, y + 3), fill=MER[5]); d.rectangle((x - 14 * k, y + 4, x + 16 * k, y + 7), fill=MER[3])
def cote(im, t):                         # la falaise d'hier : une tour, trois maisons (un hameau de la côte, pas le royaume, qui est au milieu de l'île), les trois bannières
    R = [c(x) for x in ('4a4064', '66527a', '8a688a', 'b88890', 'e8b498')]; m = Image.new('1', (W, HI)); L = [(0, 70), (24, 71), (52, 76), (80, 79), (98, 83)]; ImageDraw.Draw(m).polygon(L + [(96, 92), (101, 101), (97, 113), (0, 116)], fill=1); M = np.array(m); n = bruit(104, 6, 26, 4)
    v = 1.2 + (n - .5) * 5 + (XX - 60) / 45; peint(im, plages(np.clip(np.round(v), 0, 4).astype(int), 1), R, M); d = ImageDraw.Draw(im); d.polygon(L + [(96, 87), (74, 84), (50, 82), (22, 77), (0, 77)], fill=c('5f7560')); d.line(L, fill=c('d8c484')); d.line((0, 116, 100, 114), fill=MER[6])
    for x, y, w in ((8, 71, 5), (28, 73, 6), (49, 76, 5)):
        d.rectangle((x - w, y - 5, x + w, y + 1), fill=c('8f7a88')); d.rectangle((x + w - 2, y - 5, x + w, y + 1), fill=c('f4c89c')); d.polygon([(x - w - 1, y - 5), (x - w + 2, y - 11), (x + w - 2, y - 11), (x + w + 1, y - 5)], fill=c('8a5a54')); d.line((x + w - 2, y - 11, x + w + 1, y - 5), fill=c('f6c498'))
        if w > 4:                        # les cheminées fument
            for z in range(12): f = z / 12; u = x + 1 - 9 * f + 2 * f * math.sin(TAU * (t / N - f)); d.ellipse((u - 1.6 * f, y - 13 - 15 * f - 1.4 * f, u + 1.6 * f, y - 13 - 15 * f + 1.4 * f), fill=c('d9c2cc') if f < .55 else c('b49ab0'))
    d.rectangle((15, 50, 20, 72), fill=c('8f7a88')); d.line((20, 50, 20, 72), fill=c('f4c89c')); d.polygon([(13, 50), (17.5, 40), (22, 50)], fill=c('34305c')); d.line((18, 41, 22, 50), fill=c('f6c498'))
    for i, (x, h) in enumerate(((73, 79), (82, 80), (91, 82))): T = P9.FAM[('ours', 'renard', 'belette')[i]]; w = s_(t, 2, i); d.line((x, h, x, h - 17), fill=c('3e3050')); d.polygon([(x - 1, h - 17), (x - 9, h - 16 + w), (x - 7, h - 13), (x - 9, h - 10 + w), (x - 1, h - 11)], fill=T[2] if i < 2 else T[1])

def plage(im, t):
    r = RIVE(t); n = bruit(105, 70, 7, 4); v = 4.1 + (n - .5) * 3.4 - np.abs(XX - SX) / 190 - np.clip((YY - 185) / 26, 0, 1.4); mouille = np.clip((r + 11 - YY) / 6, 0, 1.6); v = v - mouille * 1.1
    peint(im, plages(np.clip(np.round(v), 0, 5).astype(int), 1), SABLE, YY >= r); A = np.array(im); b = YY - r; e = 1.4 + bruit(106, 11, 9, 2) * 3; A[(b >= -e * .6) & (b < e * .5)] = c('fff5e0'); A[(b >= e * .5) & (b < e * .5 + 2)] = SABLE[1]; g = np.abs(XX - SX) < 26 + (YY - r) * 1.5; A[(b > 3) & (b < 11) & g & (np.sin(YY * 2.1 + XX / 9) > .2)] = c('f6c498'); im.paste(Image.fromarray(A)); d = ImageDraw.Draw(im); q = random.Random(6)
    for _ in range(70): x, y = q.randrange(W), q.randrange(172, 224); d.line((x, y, x + q.randrange(2, 6), y), fill=SABLE[q.choice((2, 3, 5))])

@functools.lru_cache(None)
def toile():                             # la voile à plat : son contour déchiré, le paon, les trous
    TW, TH = 220, 200; m = Image.new('L', (TW, TH)); d = ImageDraw.Draw(m); r = random.Random(12); bas = [(212, 168), (204, 150), (196, 176), (184, 158), (176, 190), (160, 170), (150, 196), (134, 172), (122, 184), (112, 150), (103, 196), (88, 178), (76, 198), (64, 168), (50, 190), (40, 160), (28, 178), (16, 142), (6, 158)]
    d.polygon([(16, 6), (204, 6), (207, 40), (198, 46), (209, 58), (214, 110)] + bas + [(4, 110), (12, 84), (5, 72), (13, 50)], fill=1)
    for p in ([(150, 58), (163, 50), (170, 66), (160, 84), (166, 100), (152, 118), (146, 92), (152, 76)], [(40, 30), (50, 26), (54, 40), (44, 46)], [(48, 122), (58, 112), (66, 128), (56, 146), (52, 136)], [(186, 20), (194, 18), (190, 34)], [(112, 150), (118, 128), (121, 152), (118, 184)]): d.polygon(p, fill=0)
    e = Image.new('L', (TW, TH)); O = [(k, k, k) for k in (1, 2, 3, 4, 5)]; rgb = Image.new('RGB', (TW, TH)); P9.paon(ImageDraw.Draw(rgb), 106, 88, 62, O); e = np.array(rgb)[..., 0]; return np.array(m), e
OX, OY, ANG = 238, 40, -.13             # le coin de la voile, sa pente
def tissu(t):
    ca, sa = math.cos(ANG), math.sin(ANG); X, Y = XX - OX, YY - OY; u, v = X * ca + Y * sa, -X * sa + Y * ca; a = TAU * t / N; q = np.clip(v / 190, 0, 1.1)
    u2 = u + q * (3.2 * np.sin(v / 24 - a) + 1.5 * np.sin(u / 30 - a)); v2 = v + q * 4 * np.sin(u / 26 - a); return u, v, u2, v2
def voile(im, t):
    M, E = toile(); u, v, u2, v2 = tissu(t); i, j = np.round(u2).astype(int), np.round(v2).astype(int); ok = (i >= 0) & (i < M.shape[1]) & (j >= 0) & (j < M.shape[0]); i, j = np.clip(i, 0, M.shape[1] - 1), np.clip(j, 0, M.shape[0] - 1); S = ok & (M[j, i] > 0) & (YY < 208); a = TAU * t / N
    pli = 1.05 * np.sin(u2 / 11 + v2 / 70 - a * np.clip(v2 / 160, 0, 1) * 0 + .8 * np.sin(v2 / 30 - a)) + .6 * np.sin(u2 / 5.5 - v2 / 40); lum = 3.0 + pli - (u2 - 60) / 75 + (bruit(107, 26, 40, 3) - .5) * 1.6; idx = plages(np.clip(np.round(lum), 0, 5).astype(int), 1)
    d0 = np.zeros((HI, W), bool); d0[1:] |= S[:-1]; d0[:-1] |= S[1:]; d0[:, 1:] |= S[:, :-1]; d0[:, :-1] |= S[:, 1:]; A = np.array(im); A[d0 & ~S] = VOILE[0]; col = np.array(VOILE, np.uint8)[idx]; A[S] = col[S]
    e = E[j, i] * S; ORS = [[c(x) for x in l] for l in (('5a3018', '8a5220', 'b87a2c', '17404c', 'd8a040'), ('8a4e1e', 'c88a2c', 'e8b440', '1f6a70', 'f7d878'), ('b06a24', 'efb240', 'fbd868', '2f8f8a', 'fff2b8'))]; z = np.clip(idx // 2, 0, 2)
    for k in range(3):
        for h in range(5): A[(e == h + 1) & (z == k)] = ORS[k][h]
    b = S & ~np.roll(S, 1, 1); A[b & (idx > 1)] = VOILE[5]; im.paste(Image.fromarray(A))
def mat(im, t):                          # le mât brisé, planté dans le sable ; la vergue
    ca, sa = math.cos(ANG), math.sin(ANG); G = lambda u, v: (OX + u * ca - v * sa, OY + u * sa + v * ca)
    def f(p, l):
        a, b = G(112, -13), G(101, 176); w = 5; p([(a[0] - w + 1, a[1]), (a[0] - 2, a[1] - 9), (a[0], a[1] - 1), (a[0] + 2, a[1] - 5), (a[0] + 3, a[1] + 2), (a[0] + w, a[1] + 5), (b[0] + w + 2, b[1]), (b[0] - w - 2, b[1])], BOIS[1]); p([(a[0] - w + 1, a[1]), (a[0] - 2, a[1] - 9), (a[0] - 1, a[1]), (b[0] - 1, b[1]), (b[0] - w - 2, b[1])], BOIS[2]); l([(a[0] - w + 1, a[1]), (b[0] - w - 2, b[1])], BOIS[4], 2)
    piece(im, 0, 0, f)
def vergue(im, t):
    ca, sa = math.cos(ANG), math.sin(ANG); G = lambda u, v: (OX + u * ca - v * sa, OY + u * sa + v * ca)
    def f(p, l):
        p([G(-8, 1), G(-8, 5), G(222, 9), G(226, 3), G(219, 1)], BOIS[1]); p([G(-8, 1), G(-8, 3), G(222, 4), G(219, 1)], BOIS[3]); l([G(-8, 1), G(120, 1)], BOIS[4]); [l([G(u, 0), G(u, 9)], c('d8b890')) for u in range(18, 208, 17)]
        a = G(110, 4); p([(a[0] - 7, a[1] - 6), (a[0] + 7, a[1] - 8), (a[0] + 8, a[1] + 5), (a[0] - 6, a[1] + 7)], c('8a6a50')); [l([(a[0] - 7, a[1] + z), (a[0] + 7, a[1] + z - 2)], c('d8b890')) for z in (-4, 0, 4)]
        w = 1.5 * s_(t, 1); l([G(-8, 3), (G(-8, 3)[0] - 2 + w, 70), (G(-8, 3)[0] + 1 + w * 1.6, 96)], c('5a4450')); a = G(115, -5); l([a, (420, 34 + w), (456 + w, 92), (468, 206)], c('5a4450'))
        x, y = G(204, 0); p([(x - 5, y - 4), (x - 2, y - 7), (x + 1, y - 9), (x + 3, y - 7), (x + 2, y - 3), (x - 2, y - 1)], c('f8ecdc')); p([(x - 8, y - 2), (x - 3, y - 6), (x, y - 3)], c('a09cb4')); l([(x + 3, y - 8), (x + 5, y - 7)], c('f0a040'))          # une mouette s'est posée
    piece(im, 0, 0, f)
def tas(im, t):                          # le bas de la voile, tombé sur le sable
    m = Image.new('1', (W, HI)); H = [(262, 206), (274, 196), (292, 198), (308, 187), (330, 192), (352, 183), (376, 189), (398, 180), (424, 187), (446, 178), (480, 184)]; ImageDraw.Draw(m).polygon(H + [(480, 212), (440, 217), (410, 210), (372, 218), (338, 211), (306, 216), (284, 209)], fill=1); M = np.array(m); A = np.array(im); o = np.roll(np.roll(M, 5, 0), 14, 1) & ~M; A[o] = SABLE[1]; o = np.zeros_like(M); o[1:] |= M[:-1]; o[:-1] |= M[1:]; o[:, :-1] |= M[:, 1:]; A[o & ~M] = VOILE[0]; im.paste(Image.fromarray(A))
    n = bruit(108, 22, 9, 3); L = np.interp(XX[0], [p[0] for p in H], [p[1] for p in H])[None]; v = 3.7 + 2.6 * np.sin(n * 15 + XX / 16) * .55 - (YY - L) / 9 - (XX - 300) / 130; peint(im, plages(np.clip(np.round(v), 0, 5).astype(int), 1), VOILE, M); d = ImageDraw.Draw(im); d.line(H[:7], fill=VOILE[4])
def debris(im, t):
    def f(p, l):
        p([(62, 196), (104, 189), (107, 193), (66, 201)], BOIS[2]); l([(62, 196), (104, 189)], BOIS[4]); p([(30, 178), (52, 182), (51, 185), (29, 181)], BOIS[1]); l([(30, 178), (52, 182)], BOIS[3])
        p([(136, 208), (131, 200), (136, 192), (147, 190), (156, 196), (157, 205), (149, 211)], c('741f34')); p([(136, 208), (131, 200), (136, 192), (144, 191), (143, 209)], c('a03238')); l([(136, 208), (131, 200), (136, 192), (147, 190), (156, 196), (157, 205), (149, 211), (136, 208)], c('e8b440'))
        p([(14, 212), (14, 199), (18, 195), (30, 195), (35, 199), (35, 212), (30, 216), (18, 216)], BOIS[2]); p([(27, 195), (30, 195), (35, 199), (35, 212), (30, 216), (27, 216)], BOIS[3]); l([(14, 200), (35, 200)], NOIR); l([(14, 211), (35, 211)], NOIR); l([(35, 199), (35, 212)], BOIS[4])
    A = np.array(im)
    for x0, x1, y in ((64, 112, 199), (132, 166, 211), (12, 40, 216)): A[y:y + 3, x0:x1] = SABLE[1]
    im.paste(Image.fromarray(A)); piece(im, 0, 0, f); P9.paon(ImageDraw.Draw(im), 144, 201, 7, [c(x) for x in ('9a5a1e', 'e0a030', 'f7cf58', '1f6a70', 'fff0b0')])
def enfant(im, t):                       # il est venu voir ; une épée de bois à la main
    x, y = 226, 206; d = ImageDraw.Draw(im); d.polygon([(x - 2, y - 1), (x + 5, y - 1), (x + 40, y + 9), (x + 30, y + 11)], fill=SABLE[1]); w = 1.2 * s_(t, 2)
    def f(p, l):
        l([(-7, -10), (-11, 1)], c('c89058'), 1); l([(-9, -9), (-5, -8)], c('c89058')); p([(-4, -8), (-1, -8), (-1, 0), (-4, 0)], c('4a3040')); p([(1, -8), (4, -8), (4, 0), (1, 0)], c('30203a')); p([(-6, -7), (-5, -19), (4, -19), (6, -7)], c('4a6a58')); p([(-6, -7), (-5, -19), (-2, -19), (-3, -7)], c('9ab07a')); p([(-5, -18), (-3, -17), (-6, -9), (-8, -10)], c('b4c48a')); p([(-8, -11), (-6, -11), (-6, -8), (-8, -8)], c('f0b888')); l([(-5, -12), (5, -12)], c('2c3a38'))
        p([(-2, -21), (3, -21), (3, -18), (-2, -18)], c('c88860')); p([(-5, -21), (-6, -26), (-4, -30), (3, -30), (5, -26), (4, -21)], c('5a3034')); p([(-5, -21), (-6, -26), (-4, -30), (0, -30), (-2, -21)], c('9a5a40')); p([(4, -26), (6, -25), (6, -22), (4, -21)], c('e0a078')); l([(-6, -26), (-4, -30), (-1, -30)], c('f6c498'))
    piece(im, x, y, f)

def image(t):
    im = ciel().copy(); mer(im, t); epaves(im, t); cote(im, t); d = ImageDraw.Draw(im)
    for i in range(5): x = 112 + i * 21 + 8 * s_(t, 1, i); y = 42 + (i * 23) % 31; e = 2 * s_(t, 4, i); d.line((x - 4, y - e, x, y), fill=c('6a5a80')); d.line((x, y, x + 4, y - e), fill=c('6a5a80'))
    plage(im, t); mat(im, t); voile(im, t); vergue(im, t); tas(im, t); debris(im, t); enfant(im, t); out = Image.new('RGB', (W, P.H), c('05060e')); out.paste(im, (0, 0)); return out
TEXTE = ("Nul ne raconte la bataille de la même façon, mais tous s'accordent sur la fin :", "au matin, l'Empire était vaincu, et ses voiles gisaient sur le sable.")
def film():
    for f in range(145): yield P.fondu(P.ecrire(image(f % N), int((f - 18) * 2.8), TEXTE), min(1, f / 14, (144 - f) / 14))
if __name__ == '__main__':
    if sys.argv[1:2] == ['film']: P.encode(os.path.join(P.ICI, 'planche10'), film())
    else: P.sortir('planche10', image, TEXTE)
