"""Les bâtiments du prologue, en pixel art à plat, vus de face : de grandes faces simples, peu de tons, un trait noir. `grande(...)` pour les places (une porte de 30 px), `petite(...)` pour les villages au loin (une porte de 8 px), `clocher(...)`.
Chacun rend une image transparente ; `pose(im, a, x, y)` la pose, le milieu de sa base en (x, y). La lumière vient d'en haut à droite."""
import functools, math, random
import numpy as np
from PIL import Image, ImageDraw
from planche4 import c
T_ = lambda s: tuple(c(x) for x in s.split())
JOUR = dict(crepi=T_('9c7c6c ccaa84 ecd4a4 fbedc8'), pierre=T_('4c4454 746670 9c8c84 c4b49c'), bois=T_('3a2028 62382e 8c5638 bc8450'), verre=T_('2a3a58 4a6c8c 8cb8c4'), noir=c('1a1222'), fleurs=T_('3c7040 c43c48 f48870'), fer=c('2c2434'), lum=None)
TOITS = dict(rouge=T_('5c2034 983844 cc5444 f08858'), bleu=T_('2a3458 44587c 6884a0 9cbcc4'), vert=T_('1e4238 34684a 5c944c 98bc5c'), violet=T_('32264e 54427c 7c64a8 ac94cc'), paille=T_('74482c a8743a d4a04c f4d078'))
VOLETS = dict(vert=T_('2c5450 4a8478 7cb49c'), rouge=T_('6c2434 a84040 d87058'), bleu=T_('2c4068 4c6c98 80a4c0'), ocre=T_('7c4c28 b87c38 e4b058'))
def ferme(a, noir):                      # le trait : un pixel noir tout autour
    A = np.array(a)[..., 3] > 0; B = A.copy(); B[1:] |= A[:-1]; B[:-1] |= A[1:]; B[:, 1:] |= A[:, :-1]; B[:, :-1] |= A[:, 1:]; n = np.zeros(A.shape + (4,), np.uint8); n[B] = tuple(noir) + (255,); o = Image.fromarray(n); o.paste(a, (0, 0), a); return o
def tuiles(d, X, rangs, T, h, l, g):     # le toit : une face unie, quelques tuiles plus claires ou plus sombres, le bord de chaque rang ; X(y) rend le bord gauche et le bord droit
    r = random.Random(g)
    for i, y in enumerate(rangs):
        x0, x1 = X(y); e = (i % 2) * (l // 2)
        for x in range(int(x0) - l + e, int(x1) + 1, l):
            u = r.random(); a, b = max(x, math.ceil(x0)), min(x + l - 2, math.floor(x1))
            if b < a: continue
            if u < .13: d.rectangle((a, y - h + 2, b, y - 1), fill=T[1])
            elif u > .84: d.rectangle((a, y - h + 2, b, y - 1), fill=T[3])
            d.line((a, y, b, y), fill=T[1])
            if u < .5: d.point((a, y - 1), fill=T[1])
def moellons(d, x0, y0, x1, y1, S, g, n):  # la pierre : une face unie et quelques blocs
    r = random.Random(g); w, h = x1 - x0, y1 - y0
    for _ in range(n):
        a, b = r.randint(x0 + 1, max(x0 + 1, x1 - 8)), y0 + 1 + 5 * r.randint(0, max(0, h // 5 - 1)); k = r.choice((1, 1, 3)); e = r.randint(5, 8); d.rectangle((a + 1, b, min(a + e, x1 - 1), b + 3), fill=S[k]); d.line((a, b + 1, a, b + 2), fill=S[k])
def fenetre(d, x, y, w, h, P, volet=None, fleurs=False, arc=False):
    F, B = P['verre'], P['bois']; L = P['lum']
    if volet:
        for s in (-1, 1):
            a = x - 7 if s < 0 else x + w + 1; d.rectangle((a, y, a + 5, y + h), fill=volet[1], outline=P['noir']); d.rectangle((a + 1, y + 1, a + 4, y + h - 1), fill=volet[1 if s < 0 else 2]); [d.line((a + 2, v, a + 3, v), fill=volet[0]) for v in range(y + 2, y + h - 1, 3)]
    d.rectangle((x, y, x + w, y + h), fill=B[2], outline=P['noir']); d.rectangle((x + 2, y + 2, x + w - 2, y + h - 2), fill=(L or F)[1]); d.polygon([(x + 2, y + h // 2), (x + w // 2, y + 2), (x + w // 2 + 2, y + 2), (x + 2, y + h // 2 + 3)], fill=(L or F)[2]); d.line((x + 2, y + 2, x + w - 2, y + 2), fill=(L or F)[0])
    d.line((x + w // 2, y + 2, x + w // 2, y + h - 2), fill=B[1]); d.line((x + 2, y + h // 2, x + w - 2, y + h // 2), fill=B[1]); d.line((x + 1, y + 1, x + w - 1, y + 1), fill=B[3])
    if fleurs:
        r = random.Random(x + y); d.rectangle((x - 2, y + h + 1, x + w + 2, y + h + 4), fill=B[1], outline=P['noir'])
        for a in range(x - 2, x + w + 2, 2): k = r.choice((0, 1, 1, 2)); v = y + h - r.randint(0, 2); d.rectangle((a, v, a + 1, v + 1), fill=P['fleurs'][k])
def porte(d, x, y, w, h, P):
    B, S = P['bois'], P['pierre']; q = w // 2; d.pieslice((x - q - 4, y - h - 4, x + q + 4, y - h + w + 4), 180, 360, fill=S[3], outline=P['noir']); d.rectangle((x - q - 4, y - h + q, x + q + 4, y), fill=S[3]); d.line((x - q - 4, y - h + q, x - q - 4, y), fill=P['noir']); d.line((x + q + 4, y - h + q, x + q + 4, y), fill=P['noir'])
    for v in range(y - 5, y - h + q - 2, -6): d.line((x - q - 3, v, x + q + 3, v), fill=S[1])
    for a in (-.5, -1.05, -1.57, -2.1, -2.65): d.line((x + (q + 1) * math.cos(a), y - h + q + (q + 1) * math.sin(a), x + (q + 3) * math.cos(a), y - h + q + (q + 3) * math.sin(a)), fill=S[1])
    d.pieslice((x - q, y - h, x + q, y - h + w), 180, 360, fill=B[1], outline=P['noir']); d.rectangle((x - q, y - h + q, x + q, y), fill=B[1], outline=None); d.line((x - q, y - h + q, x - q, y), fill=P['noir']); d.line((x + q, y - h + q, x + q, y), fill=P['noir']); d.rectangle((x + 1, y - h + 4, x + q - 1, y - 1), fill=B[2]); [d.line((a, y - h + 3 + abs(a - x) // 3, a, y), fill=B[0]) for a in range(x - q + 4, x + q - 1, 4)]
    for v in (y - h + q + 1, y - 7): d.line((x - q + 1, v, x + q - 3, v), fill=P['fer'], width=2)
    d.rectangle((x + q - 4, y - h // 2 + 1, x + q - 3, y - h // 2 + 2), fill=c('f0c050')); d.rectangle((x - q - 6, y - 1, x + q + 6, y + 1), fill=S[2], outline=P['noir'])
@functools.lru_cache(None)
def grande(w=84, toit='pignon', couleur='rouge', volet='vert', etages=1, g=1, cle='jour', cheminee=1, enseigne=''):
    P = PALS[cle]; T = P.get('toits', TOITS)[couleur]; V = P.get('volets', VOLETS)[volet]; K, S, B, O = P['crepi'], P['pierre'], P['bois'], P['noir']; R, E = 40, 36; rt = round(w * .56) if toit == 'pignon' else 44; H = R + E * etages + rt + 20; L = w + 40; a = Image.new('RGBA', (L, H)); d = ImageDraw.Draw(a); x0, x1, y = 20, 20 + w, H - 2; r = random.Random(g); xm = (x0 + x1) // 2
    yt = y - R - E * etages                 # le haut des murs
    if cheminee:
        u = x1 - 22 if toit == 'pignon' else x0 + 14; v = yt - (rt * .62 if toit == 'pignon' else rt + 10); v = round(v); d.rectangle((u, v, u + 12, yt), fill=S[2], outline=O); d.rectangle((u + 1, v, u + 4, yt), fill=S[1]); d.rectangle((u + 9, v, u + 11, yt), fill=S[3]); [d.rectangle((u + 5 + i % 2 * 2, v + 5 + i * 6, u + 9 + i % 2, v + 7 + i * 6), fill=S[1 + i % 2 * 2]) for i in range(4)]; d.rectangle((u - 2, v - 4, u + 14, v), fill=S[3], outline=O)
    # le rez-de-chaussée
    d.rectangle((x0, y - R, x1, y), fill=S[2], outline=O); d.rectangle((x0 + 1, y - R + 1, x0 + w // 8, y - 1), fill=S[1]); moellons(d, x0 + 2, y - R + 6, x1, y - 6, S, g, w // 6); d.rectangle((x0 + 1, y - 5, x1 - 1, y - 1), fill=S[1]); [d.line((u, y - 5, u, y - 1), fill=S[0]) for u in range(x0 + 9, x1, 11)]; d.line((x0 + 1, y - 6, x1 - 1, y - 6), fill=S[3]); d.rectangle((x0 + 1, y - R + 1, x1 - 1, y - R + 4), fill=S[0])
    pg = r.random() < .5; px = x0 + round(w * (.3 if pg else .7)); fx = x0 + round(w * (.72 if pg else .28)); porte(d, px, y - 1, 15, 29, P); fenetre(d, fx - 7, y - 28, 14, 13, P); d.line((fx - 9, y - 14, fx + 9, y - 14), fill=S[3], width=2)
    # les étages, un peu en avant
    for e in range(etages):
        b = y - R - E * e; j = 3 + 2 * e; a0, a1 = x0 - j, x1 + j; h = b - E; d.rectangle((a0, h, a1, b), fill=K[2], outline=O); d.rectangle((a1 - w // 5, h, a1 - 1, b - 1), fill=K[3]); d.rectangle((a0 + 1, h, a0 + w // 7, b - 1), fill=K[1]); d.rectangle((a0 + 1, h + 1, a1 - 1, h + 5), fill=K[1])
        n = max(2, round(w / 34)); pas = (a1 - a0) / n
        for i in range(n):                   # les croix de bois, sous les fenêtres
            u0, u1 = a0 + i * pas + 2, a0 + (i + 1) * pas; g_ = (i + e) % 2
            p = [(u0, b - 4), (u0 + 4, b - 4), (u0 + 11, h + 3), (u0 + 7, h + 3)] if g_ == 0 else [(u1, b - 4), (u1 - 4, b - 4), (u1 - 11, h + 3), (u1 - 7, h + 3)]; d.polygon(p, fill=B[2]); d.line(p[1:3], fill=B[1])
        for i in range(n + 1): u = round(a0 + i * pas); u = min(max(u, a0 + 1), a1 - 4); d.rectangle((u, h, u + 3, b), fill=B[2]); d.line((u, h, u, b), fill=B[1]); d.line((u + 3, h, u + 3, b), fill=B[3])
        d.rectangle((a0, b - 4, a1, b), fill=B[2], outline=O); d.line((a0 + 1, b - 3, a1 - 1, b - 3), fill=B[3]); [d.rectangle((u, b - 1, u + 3, b + 3), fill=B[1], outline=O) for u in range(a0 + 3, a1 - 3, 12)]
        for i in range(n): u = round(a0 + (i + .5) * pas) + (3 if (i + e) % 2 == 0 else -2); fenetre(d, u - 6, h + 8, 12, 15, P, V, r.random() < .7)
    j = 3 + 2 * (etages - 1)
    if toit == 'pignon':
        a0, a1 = x0 - j, x1 + j; s = yt - rt; f = lambda q: [(a0 - 7, yt + 5 - q), (xm, s - q), (a1 + 7, yt + 5 - q)]; d.polygon([(a0, yt), (xm, s), (a1, yt)], fill=K[2]); d.polygon([(xm + 4, s + 8), (a1, yt), (a1 - w // 4, yt)], fill=K[3]); d.polygon([(a0, yt), (xm, s), (xm, s + 15), (a0 + 20, yt)], fill=K[1])
        d.rectangle((xm - 2, s, xm + 1, yt), fill=B[2]); d.line((xm + 1, s, xm + 1, yt), fill=B[3]); v = yt - round(rt * .42); z = round((a1 - a0) / 2 * .58); d.rectangle((xm - z, v, xm + z, v + 3), fill=B[2]); d.line((xm - z, v, xm + z, v), fill=B[3])
        for q in (-1, 1): d.line((xm + q * 3, yt - 2, xm + q * round(z * .75), v + 2), fill=B[2], width=4)
        d.rectangle((a0, yt - 2, a1, yt + 2), fill=B[2], outline=O); d.line((a0 + 1, yt - 1, a1 - 1, yt - 1), fill=B[3]); fenetre(d, xm - 6, yt - round(rt * .36), 12, 13, P)
        for q, k in ((0, 2), (1, 1)):        # les deux rampants, épais, leurs tuiles vues par la tranche
            e = f(0); lo, hi = (e[1], e[2]) if q == 0 else (e[0], e[1]); d.polygon([lo, hi, (hi[0], hi[1] - 10 if q == 0 else hi[1] - 10), (lo[0], lo[1] - 10)], fill=T[k], outline=O); n = 11
            for i in range(1, n): u = lo[0] + (hi[0] - lo[0]) * i / n; v = lo[1] + (hi[1] - lo[1]) * i / n; d.line((u, v - 1, u, v - 5), fill=T[max(0, k - 1)]); (i % 4 == 1) and d.line((u + 2, v - 7, u + 4, v - 7 + (2 if q == 0 else -2)), fill=T[k + 1])
            d.line((lo[0], lo[1] - 9, hi[0], hi[1] - 9), fill=T[k + 1]); d.line((lo[0], lo[1] - 2, hi[0], hi[1] - 2), fill=T[max(0, k - 1)])
        d.rectangle((xm - 2, s - 16, xm + 2, s - 4), fill=T[2], outline=O); d.ellipse((xm - 3, s - 20, xm + 3, s - 14), fill=T[3], outline=O)
    else:
        a0, a1 = x0 - j - 7, x1 + j + 7; s = yt - rt; k = 15; q = [(a0, yt + 3), (a0 + k, s), (a1 - k, s), (a1, yt + 3)]; d.polygon(q, fill=T[2], outline=O); X = lambda v: (a0 + 1 + k * (yt + 3 - v) / (rt + 3), a1 - 1 - k * (yt + 3 - v) / (rt + 3)); d.polygon([(a0 + 2, yt + 2), (a0 + k, s + 1), (a0 + k + 9, s + 1), (a0 + 12, yt + 2)], fill=T[1]); tuiles(d, X, range(yt + 1, s + 4, -6), T, 6, 9, g); d.line([q[0], q[1], q[2], q[3], q[0]], fill=O); d.rectangle((a0 + k - 2, s - 3, a1 - k + 2, s + 1), fill=T[3], outline=O); [d.line((u, s - 2, u, s), fill=T[1]) for u in range(a0 + k + 5, a1 - k, 8)]; d.line((a0 + 1, yt + 2, a1 - 1, yt + 2), fill=T[0])
        for u in ((xm,) if w < 92 else (xm - w // 4, xm + w // 4)):                    # les lucarnes
            v = yt - 8; d.rectangle((u - 9, v - 16, u + 9, v), fill=K[2], outline=O); d.rectangle((u - 8, v - 16, u - 6, v - 1), fill=K[1]); fenetre(d, u - 5, v - 14, 10, 11, P); z = [(u - 14, v - 15), (u, v - 30), (u + 14, v - 15)]; d.polygon(z, fill=T[2], outline=O); d.polygon([(u - 12, v - 16), (u, v - 28), (u, v - 16)], fill=T[1]); d.line(z[1:], fill=T[3], width=2); d.line(z, fill=O)
    if enseigne:
        u = x1 + 3 if not pg else x0 - 3; q = 1 if u > xm else -1; v = y - 34; d.line((u, v, u + q * 14, v), fill=P['fer'], width=2); d.rectangle((min(u + q * 3, u + q * 13), v + 3, max(u + q * 3, u + q * 13), v + 13), fill=B[2], outline=O); d.ellipse((u + q * 8 - 3, v + 5, u + q * 8 + 3, v + 11), fill=c('f0c050'))
    return ferme(a, O)
@functools.lru_cache(None)
def petite(w=30, couleur='rouge', toit='pignon', g=1, cle='jour'):
    P = PALS[cle]; T = P.get('toits', TOITS)[couleur]; K, S, B, O = P['crepi'], P['pierre'], P['bois'], P['noir']; F = P['lum'] or P['verre']; h, rt = 15, round(w * .48) if toit == 'pignon' else 13; H = h + rt + 9; a = Image.new('RGBA', (w + 14, H)); d = ImageDraw.Draw(a); x0, x1, y = 7, 7 + w, H - 2; xm = (x0 + x1) // 2; yt = y - h; s = yt - rt; r = random.Random(g)
    u = x1 - 9; v = yt - round(rt * (.95 if toit == 'pignon' else 1.35)); d.rectangle((u, v, u + 4, yt), fill=S[2], outline=O); d.line((u + 3, v + 1, u + 3, yt), fill=S[3]); d.line((u - 1, v, u + 5, v), fill=O)
    d.rectangle((x0, yt, x1, y), fill=K[2], outline=O); d.rectangle((x1 - w // 4, yt, x1 - 1, y - 1), fill=K[3]); d.rectangle((x0 + 1, yt, x0 + w // 6, y - 1), fill=K[1]); d.rectangle((x0 + 1, y - 3, x1 - 1, y - 1), fill=S[2]); [d.point((q, y - 2), fill=S[1]) for q in range(x0 + 2, x1, 4)]; d.line((x0 + 1, y - 4, x1 - 1, y - 4), fill=B[2])
    n = max(2, w // 11)
    for i in range(n + 1): q = min(x1 - 1, max(x0 + 1, round(x0 + i * w / n))); d.line((q, yt, q, y - 4), fill=B[2])
    pi = r.randrange(n)
    for i in range(n):
        q = round(x0 + (i + .5) * w / n)
        if i == pi: d.rectangle((q - 3, y - 9, q + 2, y), fill=B[1], outline=O); d.point((q, y - 10), fill=O); d.line((q + 1, y - 7, q + 1, y - 1), fill=B[2])
        else: d.rectangle((q - 3, yt + 4, q + 2, yt + 9), fill=F[1], outline=B[1]); d.line((q - 1, yt + 5, q - 1, yt + 8), fill=B[1]); d.point((q + 1, yt + 5), fill=F[2])
    if toit == 'pignon':
        d.polygon([(x0, yt), (xm, s), (x1, yt)], fill=K[2]); d.polygon([(x0, yt), (xm, s), (xm - 2, yt)], fill=K[1]); d.line((x0, yt, x1, yt), fill=B[2]); d.line((xm, s, xm, yt), fill=B[2]); d.rectangle((xm - 2, yt - 7, xm + 2, yt - 3), fill=F[1], outline=B[1])
        for q, k in ((1, 2), (-1, 1)): e = [(xm + q * (w // 2 + 4), yt + 3), (xm, s), (xm, s - 5), (xm + q * (w // 2 + 4), yt - 2)]; d.polygon(e, fill=T[k], outline=O); d.line((e[3][0] - q, e[3][1], xm, s - 4), fill=T[k + 1]); [d.point((xm + q * (w // 2 + 4) * i / 7, s + (yt + 3 - s) * i / 7 - 2), fill=T[k - 1]) for i in range(1, 7)]
    else:
        q = [(x0 - 4, yt + 2), (x0 + 3, s), (x1 - 3, s), (x1 + 4, yt + 2)]; d.polygon(q, fill=T[2], outline=O); d.polygon([(x0 - 2, yt + 1), (x0 + 3, s + 1), (x0 + 8, s + 1), (x0 + 4, yt + 1)], fill=T[1]); d.line((x0 + 4, s + 1, x1 - 4, s + 1), fill=T[3])
        for i, v in enumerate(range(yt - 1, s + 2, -4)): [d.line((e, v, e + 2, v), fill=T[1 if r.random() < .7 else 3]) for e in range(x0 + 2 + i % 2 * 3, x1 - 1, 6)]
    return ferme(a, O)
@functools.lru_cache(None)
def clocher(w=20, h=54, rt=26, couleur='bleu', cle='jour', horloge=True):
    P = PALS[cle]; T = P.get('toits', TOITS)[couleur]; K, S, B, O = P['crepi'], P['pierre'], P['bois'], P['noir']; H = h + rt + 12; a = Image.new('RGBA', (w + 16, H)); d = ImageDraw.Draw(a); x0, x1, y = 8, 8 + w, H - 2; xm = (x0 + x1) // 2; yt = y - h
    d.rectangle((x0, yt, x1, y), fill=S[2], outline=O); d.rectangle((x0 + 1, yt, x0 + w // 4, y - 1), fill=S[1]); d.rectangle((x1 - w // 4, yt, x1 - 1, y - 1), fill=S[3]); moellons(d, x0 + 1, yt + h // 2, x1, y - 1, S, 4, w // 3); m = yt + round(h * .46); d.rectangle((x0 - 1, m, x1 + 1, m + 2), fill=S[3], outline=O)
    q = max(3, w // 5); d.pieslice((xm - q, yt + 5, xm + q, yt + 5 + 2 * q), 180, 360, fill=O); d.rectangle((xm - q, yt + 5 + q, xm + q, yt + 8 + 2 * q), fill=O); d.ellipse((xm - q + 2, yt + 6 + q, xm + q - 2, yt + 7 + 2 * q), fill=c('e0a840'))
    if horloge: q = max(4, w // 4); z = m + 5 + q; d.ellipse((xm - q, z - q, xm + q, z + q), fill=K[3], outline=O); d.line((xm, z, xm, z - q + 2), fill=O); d.line((xm, z, xm + q - 2, z), fill=O)
    d.polygon([(x0 - 5, yt + 2), (xm, yt - rt), (x1 + 5, yt + 2)], fill=T[2], outline=O); d.polygon([(x0 - 3, yt + 1), (xm, yt - rt + 2), (xm - 2, yt + 1)], fill=T[1]); d.line((xm + 1, yt - rt + 3, x1 + 3, yt + 1), fill=T[3]); [d.line((xm - (i * 5 + 4) * (w / 2 + 5) / rt + 2, yt - rt + 6 + i * 5, xm + (i * 5 + 4) * (w / 2 + 5) / rt - 2, yt - rt + 6 + i * 5), fill=T[1]) for i in range(1, (rt - 5) // 5)]; d.line((xm, yt - rt - 7, xm, yt - rt), fill=O); d.rectangle((xm - 1, yt - rt - 4, xm + 1, yt - rt - 2), fill=c('f0c050')); return ferme(a, O)
def teinte(P, m, lum=None, noir=None):   # la même palette sous une autre lumière ; lum : les fenêtres allumées
    f = lambda t: tuple(min(255, int(v * k)) for v, k in zip(t, m)); q = lambda T: tuple(f(t) for t in T); return dict({k: q(P[k]) for k in ('crepi', 'pierre', 'bois', 'verre', 'fleurs')}, noir=noir or P['noir'], fer=f(P['fer']), lum=lum and T_(lum), toits={k: q(v) for k, v in TOITS.items()}, volets={k: q(v) for k, v in VOLETS.items()})
PALS = dict(jour=JOUR, lampe=dict(JOUR, lum=T_('c07030 f4b450 ffe490')), brume=teinte(JOUR, (.80, .80, .84)), soir=teinte(JOUR, (.72, .6, .74)), nuit=teinte(JOUR, (.26, .32, .5), 'c07030 f4b450 ffe490', c('080a18')), eclaire=teinte(JOUR, (.62, .46, .42), '2a1c28 3a2830 5a4038', c('080a18')))
def pose(im, a, x, y): im.paste(a, (round(x) - a.width // 2, round(y) - a.height + 2), a)
if __name__ == '__main__':
    im = Image.new('RGB', (480, 224), c('a8ccd0')); ImageDraw.Draw(im).rectangle((0, 190, 480, 224), fill=c('a89478'))
    pose(im, grande(84, 'pignon', 'rouge', 'vert', 1, 1), 60, 196); pose(im, grande(96, 'long', 'bleu', 'rouge', 1, 2, enseigne='x'), 170, 196); pose(im, grande(72, 'pignon', 'vert', 'ocre', 2, 4), 282, 196); pose(im, clocher(20, 54), 350, 196); [pose(im, petite(28 + 4 * i, k, 'pignon' if i % 2 else 'long', i), 386 + 34 * i, 196 - 50 * (i % 2)) for i, k in enumerate(('rouge', 'paille', 'violet'))]
    im.resize((1920, 896), 0).save('/tmp/claude-0/s/067989852530/scratchpad/b.png')
