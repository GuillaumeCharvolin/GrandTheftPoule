"""Le titre « Belle-Plume » et « Rien n'est écrit... » : lettres gothiques (New Rocker, licence OFL, prologue/polices/) taillées au pixel, en or forgé ; une plume de paon les souligne ; un éclat passe."""
import functools, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from planche4 import c
POL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'polices', 'NewRocker.woff2'); NOIR = c('1a0c14')
def masque(txt, taille, marge=8):
    f = ImageFont.truetype(POL, taille); x0, y0, x1, y1 = f.getbbox(txt); a = Image.new('L', (x1 - x0 + marge * 2, y1 - y0 + marge * 2)); ImageDraw.Draw(a).text((marge - x0, marge - y0), txt, font=f, fill=255); return np.array(a) > 118
dec = lambda m, dx, dy: np.roll(m, (dy, dx), (0, 1))
def gros(m, r): return np.any([dec(m, x, y) for x in range(-r, r + 1) for y in range(-r, r + 1) if x * x + y * y <= r * r + 1], 0)
OR = [c(x) for x in ('5a2410', '8c3e14', 'c46e1c', 'eca02c', 'fcd050', 'fff0a0', 'fffdea')]
@functools.lru_cache(None)
def lettres_():
    m = masque('Belle-Plume', 56, 12); m = np.pad(m, ((0, 22), (0, 0))); H, L = m.shape; ys = np.nonzero(m.any(1))[0]; q = (np.arange(H) - ys[0])[:, None] / (ys[-1] - ys[0]); p = np.zeros(m.shape, int); e = m.copy()
    for _ in range(4): e = e & dec(e, 1, 0) & dec(e, -1, 0) & dec(e, 0, 1) & dec(e, 0, -1); p += e          # la profondeur dans la lettre : le biseau
    r = np.random.RandomState(4); g = np.repeat(r.normal(0, .5, (H, L // 5 + 1)), 5, 1)[:, :L]; v = np.where(q < .5, 4.6 - q * 2.2, 2.4 + (q - .5) * 2.4) + np.round(g * .7); v = np.where(p == 0, 3, v)          # un horizon au milieu, comme dans le métal poli
    haut = m & ~dec(m, 0, 1); gauche = m & ~dec(m, 1, 0); bas = m & ~dec(m, 0, -1); droite = m & ~dec(m, -1, 0); v = np.where(droite | bas, 1.4, v); v = np.where(gauche, 5, v); v = np.where(haut, 6, v); return m, np.clip(np.round(v), 0, 6).astype(int)
@functools.lru_cache(None)
def plume(L):                            # elle souligne le nom : la hampe, les barbes, l'œil
    a = Image.new('RGBA', (L, 30)); d = ImageDraw.Draw(a); y = lambda x: 15 + 5 * math.sin((x / L - .1) * 3.4) - 3; V = [c(x) for x in ('0c3c3c', '14605a', '2a9480', '7cd8b0')]
    for x in range(20, L - 30): k = min(1, (x - 20) / 60) * 5.5 + 1.2 * math.sin(x * .9); s = V[1 + (x // 3) % 2]; d.line((x, y(x), x - 6, y(x) - k), fill=V[3] if x % 7 == 0 else s); d.line((x, y(x), x - 6, y(x) + k), fill=V[0] if x % 5 == 0 else V[1])
    X = L - 26; Y = y(X)
    for rx, ry, h in ((17, 10, V[1]), (15, 8.6, V[2]), (11, 6.8, OR[3]), (8, 5, c('1c7c8c')), (5, 3.2, c('141c4c'))): d.ellipse((X - rx, Y - ry, X + rx, Y + ry), fill=h)
    d.arc((X - 14, Y - 8, X + 14, Y + 8), 190, 300, fill=V[3]); d.line((X - 3, Y - 2, X - 1, Y - 2), fill=c('dffcf0')); d.line([(x, y(x)) for x in range(4, L - 36)], fill=OR[4], width=2); return a
def cerne(R, m, r, h): e = gros(m, r) & ~m & (R[..., 3] == 0); R[e] = (*h, 255)
@functools.lru_cache(None)
def nom(eclat=-1):                       # eclat : 0..1, la lumière qui traverse les lettres
    m, v = lettres_(); H, L = m.shape; X = np.arange(L)[None] + (H - np.arange(H)[:, None]) * .6; v = v.copy()
    if eclat >= 0: z = np.abs(X - eclat * (L + H)); v = np.where(z < 5, 6, np.where(z < 11, np.maximum(v, 5), v))
    R = np.zeros((H, L, 4), np.uint8); p = np.zeros((H, L), bool); P_ = plume(L - 50); im = Image.fromarray(R); im.paste(P_, (28, 54), P_); R = np.array(im); pm = R[..., 3] > 0; cerne(R, pm, 2, NOIR)
    o = np.any([dec(m, 0, k) for k in range(1, 5)], 0) | m; R[gros(o, 2)] = (*NOIR, 255); R[o] = (*OR[0], 255); R[dec(m, 0, 1) | dec(m, 0, 2)] = (*OR[1], 255); R[m] = np.concatenate([np.array(OR, np.uint8)[v], np.full((H, L, 1), 255, np.uint8)], 2)[m]; return Image.fromarray(R)
@functools.lru_cache(None)
def sous_titre(k=1.):                    # il s'écrit de gauche à droite
    m = masque("Rien n'est écrit...", 24, 5); H, L = m.shape; R = np.zeros((H, L, 4), np.uint8); R[gros(m, 2) | dec(gros(m, 2), 0, 1)] = (*NOIR, 255); R[dec(m, 0, 1)] = (*c('b07a3c'), 255); R[m] = (*c('fff6dc'), 255); ys = np.nonzero(m.any(1))[0]; R[m & (np.arange(H)[:, None] > ys[0] + 11)] = (*c('f6dca0'), 255); R[:, round(L * k):] = 0; return Image.fromarray(R)
