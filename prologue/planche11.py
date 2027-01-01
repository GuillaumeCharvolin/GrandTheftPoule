"""Le prologue, planche 11 : l'éveil. La veillée des morts, après la guerre contre l'Empire, sous l'arbre géant du royaume des trois familles ; la poule préside, en bout de table.
Les lanternes s'éteignent, deux yeux s'allument, la roue s'ouvre et l'or inonde les visages, tous levés vers elle. python3 prologue/planche11.py image|film"""
import functools, math, multiprocessing, random, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import planche4 as P, planche8 as P8, planche9 as P9
from planche4 import W, HI, N, TAU, c, XX, YY, bruit, plages, peint
from planche7 import s_
from planche8 import piece
import emblemes
NUIT = [c(x) for x in ('070915', '0d1326', '172038', '28304a', '4c4048', '8a5a34', 'd0923a', 'f8d470')]
FEUILLE = [c(x) for x in ('07121a', '0e2126', '173a30', '2c5a38', '6a8038', 'bfa040', 'f8dc78')]
TRONC = [c(x) for x in ('0d0a16', '1c1422', '34222a', '5a3830', '8e5c38', 'd09a48', 'fbdc80')]
BOIS = [c(x) for x in ('0e0a16', '1c131f', '34212a', '5a3830', '94603a', 'd89c4a', 'fce08c')]
NOIR = c('080712'); X0, PY, K, PIED = 240, 113, .74, 157; LY = PY - 26        # la poule sur son perchoir, le pied du perchoir sur la table ; le cœur de la lumière
BOUT = 149                                                         # le bout de la table, juste derrière le perchoir
larg = lambda y: 44 + (y - BOUT) * 1.7                             # la demi-largeur de la table à cette hauteur
ech = lambda y: .5 + (y - 134) / 106                               # la taille des gens à cette hauteur
LANT = [(18, 52), (52, 74), (88, 58), (120, 84), (154, 70), (176, 94), (304, 94), (326, 70), (360, 84), (392, 58), (428, 74), (462, 52)]
functools.lru_cache(None)
def matiere():
    n = bruit(121, 30, 20, 5); n2 = bruit(122, 9, 6, 3); dx = np.abs(XX - X0); L = 90 - 66 * np.exp(-(dx / 92) ** 4) + 12 * np.sin(XX / 38 + .4) + (n - .5) * 52 + (n2 - .5) * 16; feuille = (YY < L, .9 + np.clip(1 - (L - YY) / 34, 0, 1) * 1.6 + (n2 - .5) * 3.6 + (n - .5) * 2)
    m = Image.new('1', (W, HI)); ImageDraw.Draw(m).polygon([(126, 148), (160, 138), (178, 118), (184, 88), (174, 66), (146, 50), (104, 44), (108, 34), (150, 38), (184, 48), (196, 38), (180, 8), (196, 4), (218, 30), (232, 26), (236, 0), (254, 0), (254, 28), (268, 32), (290, 4), (304, 8), (290, 38), (300, 48), (336, 36), (376, 32), (378, 42), (336, 52), (308, 66), (298, 88), (302, 118), (320, 138), (354, 148)], fill=1); tronc = (np.array(m), 1.6 + (bruit(123, 5, 40, 4) - .5) * 5)
    return feuille, tronc, .9 + (bruit(124, 90, 24, 4) - .5) * 2.2 + YY / 160, 1.7 + (bruit(125, 44, 5, 4) - .5) * 2.4, 1.6 + (bruit(126, 60, 4, 4) - .5) * 2.6
def lueur(t, ecl):                       # l'or qui vient d'elle, avec ses rayons qui tournent lentement
    e = np.hypot((XX - X0) / 1.15, YY - LY); a = np.arctan2(YY - LY, XX - X0); r = np.sin(a * 14 - TAU * t / N) > .25; return e, ecl * (np.clip(4.7 - e / 48, 0, 5) + 1.1 * r * np.clip(1.4 - e / 210, 0, 1))
def decor(im, t, lamp, ecl):
    (F, vf), (M, vt), vc, vs, vb = matiere(); e, L = lueur(t, ecl); d = ImageDraw.Draw(im)
    peint(im, plages(np.clip(np.round(vc + L * .8), 0, 7).astype(int), 1), NUIT); d = ImageDraw.Draw(im)
    for x, w, h in ((24, 18, 22), (74, 15, 19), (118, 13, 17), (362, 13, 17), (406, 15, 19), (454, 18, 22)):          # le village autour
        q = min(6, 2 + round(ecl * 2.4)); g = 1 if x < X0 else -1; d.rectangle((x - w, 138 - h, x + w, 140), fill=NUIT[q]); d.rectangle((x + g * w - 4 * (g > 0), 138 - h, x + g * w + 4 * (g < 0), 140), fill=NUIT[min(7, q + 1 + round(ecl))]); d.polygon([(x - w - 4, 138 - h), (x - w + 5, 124 - h), (x + w - 5, 124 - h), (x + w + 4, 138 - h)], fill=NUIT[max(1, q - 1)])
        for u in (-7, 5): d.rectangle((x + u - 2, 143 - h, x + u + 2, 149 - h), fill=c('f2b050') if lamp > .3 else NUIT[1])
    v = vs + 1.1 * lamp + L * 1.1; peint(im, plages(np.clip(np.round(v), 0, 7).astype(int), 1), NUIT, YY >= 139)
    peint(im, plages(np.clip(np.round(vt + .9 * lamp + L * .78 - np.abs(XX - X0) / 60), 0, 6).astype(int), 1), TRONC, M); peint(im, plages(np.clip(np.round(vf + .7 * lamp + L * .95 - np.abs(XX - X0) / 230), 0, 6).astype(int), 1), FEUILLE, F)
def bannieres(im, t, lamp, ecl):         # les trois familles, pendues aux branches
    for x, q in ((150, 'ours'), (330, 'renard'), (434, 'belette')):
        F = P9.FAM[q]; g = .55 + .2 * lamp + .5 * ecl; T = [tuple(min(255, int(z * g)) for z in u) for u in F]; d = ImageDraw.Draw(im); o = 1.4 * s_(t, 1, x); y = 72; d.polygon([(x - 11, y), (x + 11, y), (x + 11 + o, y + 34), (x + o, y + 42), (x - 11 + o, y + 34)], fill=T[1], outline=NOIR); d.polygon([(x - 10, y + 1), (x - 5, y + 1), (x - 5 + o, y + 37), (x - 10 + o, y + 34)], fill=T[2]); d.line((x - 13, y, x + 13, y), fill=c('f8d470') if ecl > .5 else c('8a5a34'), width=2); emblemes.pose(im, x + o * .5, y + 18, q, False, min(1, g))
def allume(i, n, lamp): return lamp * (n + 2) - (i * 5 % n) > .5    # elles s'éteignent une à une
def lanternes(im, t, lamp):
    A = np.array(im).astype(int); on = [allume(i, len(LANT), lamp) for i in range(len(LANT))]; P_ = [(x + 1.2 * s_(t, 1, i), y) for i, (x, y) in enumerate(LANT)]
    for (x, y), o in zip(P_, on):
        if o: e = np.hypot(XX - x, YY - y); A[e < 15] += np.array((26, 14, 3)); A[e < 9] += np.array((44, 24, 5))
    im.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8))); d = ImageDraw.Draw(im)
    for i, ((x, y), o) in enumerate(zip(P_, on)): x = round(x); d.line((LANT[i][0], y - 26, x, y - 4), fill=NOIR); d.rectangle((x - 3, y - 3, x + 3, y + 4), fill=c('d8702c') if o else c('2a1c28')); d.line((x - 2, y - 4, x + 2, y - 4), fill=NOIR); d.rectangle((x - 1, y - 2, x + 1, y + 3), fill=c('ffdc80') if o else c('3a2830'))

def table(im, t, lamp, ecl, oeuf):
    vb = matiere()[4]; e, L = lueur(t, ecl); M = (YY >= BOUT) & (np.abs(XX - X0) < larg(YY)); pers = (XX - X0) / np.maximum(larg(YY), 1); v = vb + .7 * lamp + np.clip(L, 0, 5) * 1.0; v = np.where(np.abs((pers * 3.5) % 1) < .05, v - 1.2, v); peint(im, plages(np.clip(np.round(v), 0, 6).astype(int), 1), BOIS, M)
    R = M & (np.abs(pers) < .27); r = [c(x) for x in ('2a0f1c', '4a1826', '7a2832', 'a83e38', 'd8683e', 'f8b85c')]; peint(im, plages(np.clip(np.round(1.5 + (vb - 1.6) * .6 + .6 * lamp + L * .8), 0, 5).astype(int), 1), r, R)      # le chemin de table, rouge comme leurs voiles
    A = np.array(im); b = R & (np.abs(pers) > .245); A[b] = c('b87a30') if ecl < .5 else c('fbdc80'); b = M & (np.abs(pers) > 1 - 2.2 / larg(YY)); A[b] = BOIS[4 if ecl < .5 else 6] if lamp + ecl > .3 else BOIS[2]; im.paste(Image.fromarray(A)); d = ImageDraw.Draw(im); d.line((X0 - 44, BOUT, X0 + 44, BOUT), fill=BOIS[4 if ecl < .5 else 6])
    ton = .5 + .3 * lamp + .5 * ecl; T = lambda h: tuple(min(255, int(z * ton)) for z in c(h))
    for i, (p, y, quoi) in enumerate(((-.44, 163, 'bougie'), (.44, 163, 'bougie'), (-.42, 174, 'bougie'), (.42, 174, 'bougie'), (.62, 186, 'renard'), (-.36, 190, 'bougie'), (.36, 190, 'bougie'), (-.66, 201, 'belette'), (.52, 205, 'chope'), (-.36, 211, 'bougie'), (.36, 211, 'bougie'), (-.6, 219, 'chope'), (.62, 220, 'ours'))):
        x, k = X0 + p * larg(y), ech(y) * 1.05; g = 1 if p > 0 else -1; q = lambda *z: [(x + a * k, y + b * k) for a, b in z]; d.ellipse((x - 9 * k + g * 9 * k * ecl, y - 2 * k, x + 9 * k + g * 14 * k * ecl, y + 3 * k), fill=BOIS[0 if ecl < .5 else 3])
        if quoi == 'plat': d.ellipse((x - 14 * k, y - 4 * k, x + 14 * k, y + 4 * k), fill=T('8a8698'), outline=NOIR); d.ellipse((x - 9 * k, y - 9 * k, x + 8 * k, y + 1 * k), fill=T('a8602e'), outline=NOIR); d.ellipse((x - 6 * k * g - 3 * k, y - 8 * k, x - 6 * k * g + 5 * k, y - 3 * k), fill=T('f0a850'))
        if quoi in FAM:                  # le casque d'un mort, aux couleurs de sa famille, et son épée
            F = [tuple(min(255, int(z * ton)) for z in u) for u in FAM[quoi]]; d.line(q((-19 * g, 3), (17 * g, -1)), fill=NOIR, width=4); d.line(q((-19 * g, 3), (17 * g, -1)), fill=T('b8c4cc'), width=2); d.line(q((-12 * g, -1), (-10 * g, 6)), fill=T('e0a838'), width=2)
            d.polygon(q((-8, 0), (-9, -11), (-4, -18), (4, -18), (9, -11), (8, 0)), fill=T('6e7c90'), outline=NOIR); d.polygon(q((-7 * g, -1), (-8 * g, -11), (-3 * g, -17), (-1 * g, -17), (-3 * g, -1)), fill=T('c4d0d8')); d.line(q((-7, -7), (7, -7)), fill=NOIR, width=2); d.polygon(q((0, -18), (-3, -25), (-13, -25), (-16, -17), (-8, -19)), fill=F[2], outline=NOIR); d.line(q((-8, -1), (8, -1)), fill=T('e0a838'))
        if quoi == 'pain': d.ellipse((x - 12 * k, y - 9 * k, x + 12 * k, y + 2 * k), fill=T('b87838'), outline=NOIR); d.line(q((-6, -7), (-3, -3)), fill=T('f4c878')); d.line(q((0, -8), (3, -4)), fill=T('f4c878'))
        if quoi == 'chope': d.polygon(q((-6, 0), (-7, -15), (7, -15), (6, 0)), fill=T('8a5a34'), outline=NOIR); d.polygon(q((-5 * g, -1), (-6 * g, -14), (-2 * g, -14), (-2 * g, -1)), fill=T('e8a050')); d.ellipse((x - 7 * k, y - 18 * k, x + 7 * k, y - 13 * k), fill=T('fff0d0'), outline=NOIR); d.arc((x + g * 9 * k - 4 * k, y - 12 * k, x + g * 9 * k + 4 * k, y - 4 * k), 0, 360, fill=T('6a4430'))
        if quoi == 'bougie':
            d.rectangle((x - 2 * k, y - 15 * k, x + 2 * k, y), fill=T('f0e0c0'), outline=NOIR)
            if allume(i, 12, lamp): f = 1.2 * s_(t, 5, i); d.polygon(q((-2.5, -17), (f * .5, -25), (2.5, -17)), fill=c('fcb040')); d.point((x, y - 19 * k), fill=c('fff6c8'))
            elif lamp + ecl < 1.2 and ecl < .4: d.line(q((0, -17), (1.5, -22), (-1, -28)), fill=c('4a4a5e'))

PE = [c('74402f'), c('b87048'), c('e8ae76')]
FAM = dict(P9.FAM, bois=[c(x) for x in ('3a2a28', '64463a', '9a7048')], bleu=[c(x) for x in ('262e42', '43506a', '7284a0')], vert=[c(x) for x in ('2a3426', '4a5a38', '7a8a50')])
#       le côté, la rangée, la tenue, les cheveux, la coiffe, la barbe
GENS = [(-1, 176, 'bois', '4a2e24', '', 0), (1, 176, 'bleu', 'a8a0a4', '', 1), (-1, 187, 'vert', '8a5030', '', 0), (1, 187, 'bois', '3a2420', 'coiffe', 0), (-1, 200, 'belette', '3a2420', '', 0), (1, 200, 'ours', '5a3426', '', 1), (-1, 216, 'renard', 'c0602a', '', 0), (1, 216, 'belette', '3e2822', '', 0), (-1, 236, 'ours', '5a3828', 'cercle', 1), (1, 236, 'renard', 'b8582a', 'cercle', 0)]
VIDES = (3, 4)                            # deux places vides : ceux qui ne sont pas revenus
def convive(im, t, i, lamp, ecl, leve, bras):
    if i in VIDES: return
    cote, y, tenue, cheveu, coiffe, barbe = GENS[i]; k = ech(y) * 1.12; T = FAM[tenue]; H = c(cheveu); H1 = tuple(min(255, int(z * 1.5)) for z in H); x = X0 + cote * (larg(y) + 6 * k); g = -cote; gros = 1.25 if coiffe == 'cercle' and tenue == 'ours' else 1
    vise = min(40, math.degrees(math.atan2(y - 48 * k - (PY - 45), abs(x - X0))))      # le regard va droit sur la poule
    a = Image.new('RGBA', (W, HI)); an = math.radians((27 + 2.5 * s_(t, 1, i * 2)) * (1 - leve) - vise * leve); ca, sa = math.cos(an), math.sin(an); rec = -3 * leve; by = .6 * s_(t, 1, i)
    def f(p, l):
        B = lambda *z: [(g * u * k * gros + (g * rec * k if v < -20 else 0), v * k + (by if v < -10 else 0)) for u, v in z]; h = lambda *z: [(g * (rec + 1 + u * ca - v * sa) * k, (-37 + u * sa + v * ca) * k + by) for u, v in z]
        if bras: p(B((-2, -26), (6, -27), (19, -6), (16, 0), (4, -8)), T[1]); l(B((6, -27), (19, -6)), T[2]); p(B((15, -5), (19, -7), (26, -3), (25, 1), (17, 1)), PE[2]); return
        p(B((-14, 26), (-15, -18), (-11, -32), (-3, -37), (5, -36), (11, -28), (12, 26)), T[1]); p(B((4, 26), (5, -34), (11, -28), (12, 26)), T[2]); p(B((-14, 26), (-15, -18), (-11, -32), (-7, -34), (-9, -10), (-8, 26)), T[0])
        if tenue == 'ours' and coiffe: p(B((-17, -12), (-16, -28), (-8, -38), (8, -38), (15, -26), (14, -14), (8, -19), (2, -13), (-5, -19), (-11, -13)), c('5a3828')); p(B((4, -38), (8, -38), (15, -26), (14, -14), (8, -19), (6, -28)), c('a06c40'))
        if tenue == 'renard' and coiffe: p(B((-14, -22), (-11, -33), (-3, -38), (7, -37), (13, -26), (10, -20), (-4, -18)), c('8a4422')); p(B((3, -37), (7, -37), (13, -26), (10, -20), (5, -24)), c('d07c3c'))
        # la tête : baissée, puis elle se lève
        p(h((-4, 3), (-4, -4), (5, -4), (5, 4)), PE[0]); p(h((-7, -1), (-8, -11), (-5, -18), (5, -18), (9, -11), (8, -3), (3, 1)), PE[1]); p(h((2, 0), (3, -17), (5, -18), (9, -11), (8, -3), (3, 1)), PE[2]); p(h((8, -11), (13, -7), (8, -5)), PE[2])
        p(h((-7, 3), (-10, -2), (-10, -13), (-6, -20), (4, -21), (8, -15), (2, -15), (-1, -11), (-2, -4), (-4, 3)), H); l(h((-6, -20), (4, -21), (8, -15)), H1)
        if barbe: p(h((-3, -4), (3, -4), (8, -4), (10, -1), (6, 8), (-1, 7)), H); p(h((4, -3), (8, -4), (10, -1), (6, 8)), H1)
        if leve > .5:                    # les yeux ronds, la bouche ouverte
            e = h((5.5, -10))[0]; r = 1.9 * k; p([(e[0] - r, e[1] - r), (e[0] + r, e[1] - r), (e[0] + r, e[1] + r), (e[0] - r, e[1] + r)], c('fffbe8')); r2 = .9 * k; p([(e[0] + g * r2 - r2, e[1] - r), (e[0] + g * r2 + r2, e[1] - r), (e[0] + g * r2 + r2, e[1] + .4 * r), (e[0] + g * r2 - r2, e[1] + .4 * r)], NOIR); p(h((5, -3), (8, -4), (8, 0), (5, 0)), c('4a1c20'))
        else: l(h((4, -10), (7, -10)), NOIR, max(1, round(k))); l(h((5, -3), (8, -3)), PE[0])
        if coiffe == 'cercle': l(h((-9, -15), (8, -15)), c('f2b23c'), max(1, round(1.6 * k)))
        if coiffe == 'paille': p(h((-14, -14), (-7, -17), (-4, -25), (4, -25), (7, -17), (14, -15), (0, -13)), c('c89a48')); l(h((-14, -14), (0, -13), (14, -15)), c('7a5224'))
        if coiffe == 'coiffe': p(h((-10, -4), (-11, -15), (-5, -23), (5, -22), (8, -15), (0, -14), (-4, -4)), c('d8ccb8'))
        if coiffe == 'plume': p(h((-13, -14), (-8, -17), (-8, -24), (6, -24), (8, -17), (15, -15), (0, -14)), T[1]); p(h((3, -24), (6, -24), (8, -17), (15, -15), (3, -15)), T[2]); p(h((-4, -20), (-13, -32), (-22, -31), (-14, -24)), c('d6dcd8'))
    piece(a, round(x), round(y), f); A = np.array(a).astype(float); s = np.select([g * (XX - x) > 6 * k, g * (XX - x) > -3 * k], [.9, .15], -.75); e = np.hypot(XX - X0, YY - LY); L = ecl * np.clip(1.45 - e / 260, .3, 1.2); ton = (.40 + .30 * lamp + np.round(L * 6) / 6 * (.45 + .42 * s)); m = A[..., 3] > 0; noir = A[..., :3].sum(2) < 40; A[..., :3] *= ton[..., None]
    or_ = np.clip(np.round(L * 6) / 6 * (.08 + .26 * s), 0, .45); A[..., :3] = np.where(noir[..., None], A[..., :3], A[..., :3] * (1 - or_[..., None]) + np.array((255, 214, 110)) * or_[..., None]); A[..., :3] = np.clip(A[..., :3], 0, 255); a = Image.fromarray(A.astype(np.uint8)); im.paste(a, (0, 0), a)

def poule(im, t, lamp, yeux, ecl, oeuf):
    """De face. Endormie : la roue serrée, l'or éteint. Éveillée : deux rangs de plumes, la roue entière."""
    o = P8.ORP; haut = 3 * ecl + ecl * s_(t, 1); y0 = PY - haut; a = Image.new('RGBA', (W, HI)); g = lambda f: lambda p, l: f(lambda z, h: p([(u * K, v * K) for u, v in z], h), lambda z, h, w=1: l([(u * K, v * K) for u, v in z], h, w))
    ouv = 1 - (1 - ecl) ** 2
    def roue(p, l):
        for rang, (n, r0, r1, a0, a1) in enumerate(((13, 40, 74, 52, 4), (9, 38, 55, 48, 12))):
            r = r0 + (r1 - r0) * ouv; amin = a0 + (a1 - a0) * ouv; ordre = sorted(range(n), key=lambda q: -abs(q - (n - 1) / 2))
            for q in ordre:
                an = math.radians(amin + (180 - 2 * amin) * q / (n - 1)); ca, sa = math.cos(an), math.sin(an); bx, by = 0, -22; e = 6.6 + 1.3 * ouv - rang; pt = lambda m, w: (bx + m * ca - w * sa, by - m * sa - w * ca)
                p([pt(4, -1.5), pt(r * .7, -4), pt(r * .92, -e), pt(r + 5, -e * .7), pt(r + 8, 0), pt(r + 5, e * .7), pt(r * .92, e), pt(r * .7, 4), pt(4, 1.5)], o[0]); p([pt(4, -1), pt(r * .7, -3), pt(r * .92, -e + 1), pt(r + 4, -e * .6), pt(r + 6.6, 0), pt(r + 4, e * .6), pt(r * .92, e - 1), pt(r * .7, 3), pt(4, 1)], o[2 + (q + rang) % 2]); l([pt(6, 0), pt(r * .85, 0)], o[4])
                br = .5 + .5 * s_(t, 1, -abs(q - (n - 1) / 2) * .8 + rang); C = lambda m, w: [(bx + (r - m) * ca + w * math.cos(z * TAU / 12), by - (r - m) * sa + w * math.sin(z * TAU / 12)) for z in range(12)]; p(C(0, e * .74), o[5 if br > .7 and ecl > .5 else 4]); p(C(0, e * .54), c('8ff0d0') if br > .6 and ecl > .5 else c('2f9a90')); p(C(1.4, e * .27), c('12304a'))
    def corps(p, l):
        for u in (-7, 7): l([(u, -8), (u, -1)], o[1], 2); l([(u - 4, 0), (u, -2), (u + 4, 0)], o[2])
        p([(-22, -20), (-20, -32), (-11, -42), (-8, -52), (8, -52), (11, -42), (20, -32), (22, -20), (15, -8), (0, -4), (-15, -8)], o[2]); p([(-15, -20), (-12, -34), (-6, -46), (6, -46), (12, -34), (15, -20), (9, -9), (0, -6), (-9, -9)], o[3]); p([(-8, -22), (-6, -38), (6, -38), (8, -22), (0, -11)], o[4])
        for g_ in (-1, 1): p([(g_ * 22, -20), (g_ * 21, -31), (g_ * 14, -34), (g_ * 14, -18), (g_ * 17, -11)], o[1]); p([(g_ * 21, -21), (g_ * 20, -30), (g_ * 15, -32), (g_ * 15, -19), (g_ * 17, -13)], o[3]); l([(g_ * 20, -28), (g_ * 16, -17)], o[1])
        for r in range(3): [l([(u - 2, -30 + r * 6), (u, -28 + r * 6), (u + 2, -30 + r * 6)], o[2]) for u in ((-4, 1, 6) if r % 2 else (-7, -2, 3, 8))]
        p([(-9, -50), (-10, -58), (-6, -64), (6, -64), (10, -58), (9, -50), (0, -46)], o[3]); p([(-6, -51), (-7, -60), (0, -63), (7, -60), (6, -51), (0, -48)], o[4]); p([(-7, -62), (-9, -70), (-4, -67), (0, -74), (4, -67), (9, -70), (7, -62)], c('c4303a')); l([(-4, -66), (0, -72)], c('f0705a')); p([(-3, -55), (3, -55), (0, -49)], c('fff0b0')); l([(-3, -55), (0, -49), (3, -55)], o[1]); p([(-3, -49), (0, -48), (-1, -42), (-4, -44)], c('c4303a')); p([(3, -49), (0, -48), (1, -42), (4, -44)], c('a02430'))
    piece(a, X0, round(y0), g(roue)); piece(a, X0, round(y0), g(corps)); clair = .30 + .36 * lamp + .72 * ecl * (1 - .36 * lamp)
    def eclaire(a): A = np.array(a).astype(float); A[..., :3] = np.clip(A[..., :3] * clair * np.array((1, .98, 1.05)), 0, 255); return Image.fromarray(A.astype(np.uint8))
    d = ImageDraw.Draw(im); d.ellipse((X0 - 24, PIED - 4, X0 + 24, PIED + 6), fill=BOIS[0] if ecl < .5 else c('8a4a26'))
    if ecl > 0:                          # le halo, derrière elle
        B = np.array(im).astype(float); e = np.hypot(XX - X0, YY - LY)
        for r, h in ((88, .13), (70, .2)): B[e < r * ecl * (1 + .02 * s_(t, 2))] = B[e < r * ecl * (1 + .02 * s_(t, 2))] * (1 - h) + np.array((255, 226, 130)) * h
        im.paste(Image.fromarray(np.clip(B, 0, 255).astype(np.uint8)))
    # le perchoir : un pied, une coupe et son coussin ; deux montants portent la barre où elle dort, l'œuf tombe dessous
    CP = PY + 23; s = Image.new('RGBA', (W, HI)); v = Image.new('RGBA', (W, HI))
    def fond(p, l):
        p([(-15, 5), (-6, 0), (-3, -6), (-3, -14), (3, -14), (3, -6), (6, 0), (15, 5)], o[2]); p([(1, -14), (3, -14), (3, -6), (6, 0), (15, 5), (4, 5)], o[4]); l([(-4, -7), (4, -7)], o[1])
        for u in (-15, 15): p([(u - 1, -21), (u - 1, PY - PIED), (u + 1, PY - PIED), (u + 1, -21)], o[3 if u > 0 else 2])
        p([(-15, -21), (-10, -25), (10, -25), (15, -21), (10, -17), (-10, -17)], c('8e2434')); p([(-11, -22), (-7, -24), (7, -24), (11, -22), (6, -20), (-6, -20)], c('c4404a'))
    def devant(p, l): p([(-19, -21), (-12, -18), (0, -17), (12, -18), (19, -21), (15, -14), (7, -10), (-7, -10), (-15, -14)], o[2]); p([(0, -17), (12, -18), (19, -21), (15, -14), (7, -10), (0, -10)], o[3]); l([(-18, -20), (-12, -17), (0, -16), (12, -17), (18, -20)], o[5]); p([(-2, -15), (0, -16), (2, -15), (2, -13), (0, -11), (-2, -13)], c('2f9a90'))
    def barre(p, l): p([(-19, PY - PIED), (19, PY - PIED), (19, PY - PIED + 2), (-19, PY - PIED + 2)], o[3]); l([(-19, PY - PIED), (19, PY - PIED)], o[5]); [p([(u - 2, PY - PIED - 1), (u + 2, PY - PIED - 1), (u + 2, PY - PIED + 3), (u - 2, PY - PIED + 3)], o[4]) for u in (-19, 19)]
    piece(s, X0, PIED, fond); s = eclaire(s); im.paste(s, (0, 0), s)
    if oeuf > 0:
        f = min(1, oeuf * 1.6); x, y = X0, PY - 8 + (CP - PY + 1) * f - 5 * abs(math.sin(math.pi * 2 * max(0, f - .5))); B = np.array(im).astype(int); e = np.hypot((XX - x) / 1.1, YY - y)
        for r, h in ((26, 12), (18, 20), (12, 32)): B[e < r * oeuf * (1 + .05 * s_(t, 2))] += np.array((h * 2, int(h * 1.6), h // 2))
        im.paste(Image.fromarray(np.clip(B, 0, 255).astype(np.uint8))); E = lambda rx, ry, u=0, v=0: [(u + rx * math.cos(z * TAU / 20) * (1 + .12 * math.sin(z * TAU / 20)), v + ry * math.sin(z * TAU / 20)) for z in range(20)]
        piece(im, round(x), round(y), lambda p, l: (p(E(6, 7.6), c('d08420')), p(E(5, 6.6, -.5, -.6), c('f8c840')), p(E(3.6, 4.8, -1, -1.6), c('ffe88a')), p(E(1.5, 2.2, -2, -3.4), c('ffffff'))))
    piece(v, X0, PIED, devant); piece(v, X0, PIED, barre); v = eclaire(v); im.paste(v, (0, 0), v); a = eclaire(a); im.paste(a, (0, 0), a); d = ImageDraw.Draw(im); ye = round(y0 - 57 * K)
    for g_ in (-1, 1):
        x = X0 + g_ * 4
        if yeux <= 0: d.line((x - 1, ye, x + 1, ye), fill=NOIR); continue
        if ecl < .6:                     # dans le noir : deux braises d'or
            B = np.array(im).astype(int); e = np.hypot(XX - x, YY - ye); B[e < 6 * yeux] += np.array((50, 34, 8)); B[e < 3 * yeux] += np.array((90, 66, 20)); im.paste(Image.fromarray(np.clip(B, 0, 255).astype(np.uint8))); d = ImageDraw.Draw(im); d.rectangle((x - 1, ye - round(yeux), x + 1, ye + round(yeux)), fill=c('fff6b8'))
        else: d.rectangle((x - 1, ye - 1, x + 1, ye + 1), fill=c('ffffff')); d.line((x - 1, ye - 2, x + 1, ye - 2), fill=c('7a3c14')); d.point((x + 2 * g_, ye - 1), fill=c('7a3c14'))
    if oeuf >= 1 and (z := (t / N * 2) % 1) < .35: r = round(10 * math.sin(math.pi * z / .35)); u, w = X0 - 2, round(y) - 4; d.line((u - r, w, u + r, w), fill=c('ffffff')); d.line((u, w - r, u, w + r), fill=c('ffffff'))
def poussiere(im, t, ecl):               # l'or qui monte dans l'air
    d = ImageDraw.Draw(im); r = random.Random(9)
    for _ in range(int(120 * ecl)):
        x, p, w, v = r.uniform(0, W), r.random(), r.uniform(2, 9), r.choice((1, 1, 2)); f = (t / N * v + p) % 1; y = 200 - 200 * f; u = x + w * math.sin(TAU * f + p * 9)
        if .08 < f < .92: d.point((u, y), fill=c('fff2b0') if r.random() < .5 else c('f8c850')); (d.point((u + 1, y), fill=c('f8c850')) if p < .2 else None)

def image(t, lamp=0., yeux=1., ecl=1., oeuf=1., leve=1., onde=0.):
    im = Image.new('RGB', (W, HI)); decor(im, t, lamp, ecl); bannieres(im, t, lamp, ecl); lanternes(im, t, lamp)
    for i in range(len(GENS)): convive(im, t, i, lamp, ecl, leve, False)
    table(im, t, lamp, ecl, oeuf)
    for i in range(len(GENS)): convive(im, t, i, lamp, ecl, leve, True)
    poule(im, t, lamp, yeux, ecl, oeuf)
    poussiere(im, t, ecl)
    if onde > 0:                         # le choc : un anneau de lumière traverse la nuit
        A = np.array(im).astype(int); e = np.hypot(XX - X0, YY - LY); r = 330 * onde; b = np.abs(e - r) < 13 * (1.15 - onde); A[b] += np.array((130, 105, 50)); A[e < r] += np.array((90, 72, 34)) * int(100 * max(0, 1 - onde * 1.1)) // 100; im.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)))
    out = Image.new('RGB', (W, P.H), c('05060e')); out.paste(im, (0, 0)); return out
TEXTE = ("On pleurait encore les morts quand la poule, devant tant de bravoure,", "s'éveilla, et se mit à pondre des œufs d'or.")
T = 205
def une(f):
    """La veillée ; les lanternes meurent une à une ; deux yeux ; le choc ; les visages se lèvent ; l'œuf."""
    m = lambda a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (f - a) / (b - a)))); n = min(len(TEXTE[0]), int((f - 14) * 2.8)) if f < 108 else len(TEXTE[0]) + int((f - 108) * 2.8)
    return P.fondu(P.ecrire(image(f % N, .8 * (1 - min(1, max(0, (f - 40) / 16))), m(64, 68), m(80, 90), m(112, 124), m(84, 93), min(1, (f - 80) / 13) if 80 < f < 93 else 0), n, TEXTE), min(1, f / 14, (T - 1 - f) / 14))
def film():                              # les images se dessinent en parallèle
    with multiprocessing.Pool() as p: return p.map(une, range(T), 8)
if __name__ == '__main__':
    if sys.argv[1:2] == ['film']: P.encode(os.path.join(P.ICI, 'planche11'), film())
    else: P.sortir('planche11', image, TEXTE)
