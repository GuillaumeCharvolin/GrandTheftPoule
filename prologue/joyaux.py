"""Les trois trésors : un seul modèle chacun, le même sur toutes les planches (3, 4, 5, 6, 7). `dessine(im, quoi, x, y, k)` : (x, y) le milieu de l'objet, k sa taille (1 = la niche de la planche 3)."""
import functools, math
from PIL import Image, ImageDraw
from planche4 import W, HI, N, TAU, c
from planche7 import s_
import planche8 as P8
from planche8 import piece
o = P8.ORP; RUBIS, EMERAUDE = c('c4303a'), c('2f9a90')
def epee(p, l, t=0):
    p([(-4, 10), (-5, -34), (0, -46), (5, -34), (4, 10)], o[2]); p([(-4, 10), (-5, -34), (0, -46), (0, 10)], o[4]); l([(0, -36), (0, 8)], o[1]); p([(-16, 9), (-13, 15), (13, 15), (16, 9), (6, 11), (-6, 11)], o[3]); l([(-15, 10), (-6, 11), (6, 11)], o[5]); p([(-2, 15), (2, 15), (2, 29), (-2, 29)], c('6a3a2c')); p([(-4, 28), (4, 28), (5, 33), (0, 37), (-5, 33)], o[3]); p([(-2, 31), (2, 31), (0, 34)], RUBIS)
def coupe(p, l, t=0):
    for g in (-1, 1): l([(g * 17, -14), (g * 27, -12), (g * 25, 0), (g * 12, 7)], o[2], 3)
    p([(-20, -20), (20, -20), (17, 0), (8, 11), (-8, 11), (-17, 0)], o[2]); p([(-20, -20), (4, -20), (3, 0), (0, 11), (-8, 11), (-17, 0)], o[3]); p([(-16, -17), (-8, -17), (-8, 4), (-13, -1)], o[4]); p([(-21, -24), (21, -24), (21, -19), (-21, -19)], o[4]); p([(-3, 11), (3, 11), (4, 24), (-4, 24)], o[2]); p([(-13, 29), (-9, 24), (9, 24), (13, 29), (13, 33), (-13, 33)], o[3]); l([(-19, -23), (19, -23)], o[5]); p([(-4, -10), (0, -14), (4, -10), (0, -5)], EMERAUDE)
MOD = dict(epee=epee, coupe=coupe)
@functools.lru_cache(None)
def cadran(rx, ry):                      # celle de la planche 6, à la taille voulue
    import planche6 as P6
    g = P6.RX, P6.RY; P6.RX, P6.RY = rx, ry; P6.cadran.cache_clear(); s = P6.cadran().copy(); P6.RX, P6.RY = g; P6.cadran.cache_clear(); return s
def boussole(im, x, y, k, t=0):
    r = round(25 * k); s = cadran(r, r); im.paste(s, (round(x) - 35, round(y) - 32), s); d = ImageDraw.Draw(im); a = math.radians(140 + 7 * s_(t, 2) + 3 * s_(t, 3, 1)); f = lambda q, b: (x + q * r * math.cos(a + b), y + q * r * math.sin(a + b)); d.polygon([f(.7, 0), f(.13, 1.57), f(.13, -1.57)], fill=c('d8344a')); d.polygon([f(-.5, 0), f(.13, 1.57), f(.13, -1.57)], fill=c('c9dbe2')); d.rectangle((x - 1, y - 1, x, y), fill=o[4])
def dessine(im, quoi, x, y, k=1., t=0): boussole(im, x, y, k, t) if quoi == 'boussole' else piece(im, x, y, lambda p, l: MOD[quoi](lambda z, h: p([(a * k, b * k) for a, b in z], h), lambda z, h, w=1: l([(a * k, b * k) for a, b in z], h, max(1, round(w * k))), t))
def vignette(quoi, k, t=0): a = Image.new('RGBA', (W, HI)); dessine(a, quoi, 80, 80, k, t); return a.crop((0, 0, 160, 160))
