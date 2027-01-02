# REFUSÉ PAR GUILLAUME, NE PAS REPRENDRE : ses scènes (entrer, monter) (2/1/2027 ; `reserve.md`). Gardé seulement parce que d'autres programmes ou le plan s'en servent encore, ou pour mémoire.
"""Entrer et monter : la porte s'ouvre quand on s'en approche, on passe, elle se referme ; une porte de côté : on monte sur le porche et on disparaît derrière le mur ; un navire : la passerelle, le pont, la porte de la cabine ; une échelle : on grimpe, on regarde au loin.
Une seule règle pour toutes les portes : les pixels de la porte dessinée sur la façade se resserrent contre leur gond (`ouvre`), et le noir de la maison paraît derrière ; aucune porte n'est redessinée.
python3 passages.py -> entrer.gif, monter.gif ; python3 passages.py vue <png> <scène> <t,t,…>"""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facades import *
from volumes import NOIR
import village as VI, flotte as FL, vie as V, sols as SO, outils as O, arbres as AR, decor as DE
from vie import Q, colle
from vie_scenes import va
SEUIL = tuple(NOIR[1]); FOND = tuple(NOIR[0])
def ouvre(facade, r, k, double=False, gond=1):
    """la façade, sa porte ouverte de k (0 : fermée, 1 : grande ouverte) ; r : le rectangle de la porte ; gond : 1, à droite ; -1, à gauche"""
    if k <= 0: return facade
    im = facade.copy(); x0, y0, x1, y1 = r; w = x1-x0; p = im.crop(r); im.paste(tuple(NOIR[0][:3])+(255,), r); d = ImageDraw.Draw(im); d.rectangle((x0, y1-3, x1-1, y1-1), fill=tuple(NOIR[2][:3])+(255,))      # le plancher, dans l'ombre
    L = [(0, w//2, -1), (w//2, w, 1)] if double else [(0, w, gond)]
    for a, b, g in L:
        n = max(3, round((b-a)*(1-k*.84))); q = p.crop((a, 0, b, p.height)).resize((n, p.height), 0); X = x0+(b-n if g > 0 else a); im.paste(q, (X, y0)); d.line((X if g > 0 else X+n-1, y0, X if g > 0 else X+n-1, y1-1), fill=(0, 0, 0, 255))
    return im
@functools.lru_cache(None)
def bat(nom, stade, pays, var=0, navire=False): return (FL.NAVIRES[nom](stade, var=var) if navire else VI.BATIMENTS[nom](stade, pays, var=var))
def suit(P, t):
    """un trajet : des points (t, x, y) ; où l'on est, et s'il marche"""
    for (a, x0, y0), (b, x1, y1) in zip(P, P[1:]):
        if a <= t < b: u = (t-a)/(b-a); return x0+(x1-x0)*u, y0+(y1-y0)*u, (x0, y0) != (x1, y1)
    return (*P[-1][1:], False)
def coupe(corps, x, y, dans):
    """le corps, seulement là où `dans` dit qu'on le voit"""
    a = np.array(corps); Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]]; a[~dans(X+x, Y+y)] = 0; return Image.fromarray(a)
def porte_de_face(im, t, x, y, nom, stade, pays, r, qui, double=False, var=0, navire=False, chemin=None, sol=0):
    """il arrive, la porte s'ouvre, il entre, elle se referme ; r : la porte, depuis le pied de la façade (x0, haut, x1, bas)"""
    f, ox, oy = bat(nom, stade, pays, var, navire); R = (ox+r[0], oy+r[1], ox+r[2], oy+r[3]); k = va(t, 26, 32)*(1-va(t, 58, 64)); im.alpha_composite(ouvre(f, R, k, double), (x-ox, y-oy)); cx = x+(r[0]+r[2])/2; by = y+r[3]
    P = chemin or [(0, cx, by+34), (24, cx, by+7), (34, cx, by+7), (56, cx, by-16)]; X, Y, bouge = suit(P, t)
    if t >= 56: return
    c = V.corps(Q(qui), 'N', (t//2) % 8 if bouge else None); H = (round(X)-16, round(Y)-36)
    if t < 34: V.ombre(im, X, round(Y))
    else: c = coupe(c, *H, lambda a, b: ((a >= x+r[0]+1) & (a < x+r[2]-1) & (b >= y+r[1]) & (b < by)) | (b >= by) & (round(Y) > by))      # passé le seuil, on ne le voit plus que par la porte
    im.alpha_composite(c, H)
def porte_de_cote(im, t, x, y, nom, stade, pays, var, qui, s, w, dy):
    """s : 1, l'entrée est à droite ; w : où est le mur ; dy : où l'on marche sur le porche"""
    f, ox, oy = bat(nom, stade, pays, var); P = [(0, x+s*(w+62), y+dy+4), (24, x+s*(w+34), y+dy+4), (28, x+s*(w+28), y+dy), (52, x+s*(w-14), y+dy)]; X, Y, bouge = suit(P, t); im.alpha_composite(f, (x-ox, y-oy))
    if t >= 52: return
    vue = 'O' if s > 0 else 'E'; H = (round(X)-(15 if vue == 'O' else 16), round(Y)-36); toit_ = np.array(f)[..., 3] > 0
    if t < 24: V.ombre(im, X, round(Y))
    c = V.corps(Q(qui), vue, (t//2) % 8); mur = x+s*(w+6); pente = lambda a, b: b >= y+dy-29+0*a      # caché par le mur, et par le bord du petit toit
    im.alpha_composite(coupe(c, *H, lambda a, b: ((a > mur) if s > 0 else (a < mur)) & (pente(a, b) | (abs(a-mur) > 34))), H)
@functools.lru_cache(None)
def fond_(w, h, nom='herbe', bande=None):
    G, zone, _ = SO.peint_carte((w+15)//16, (h+15)//16, nom)
    if bande: zone(*bande)
    return SO.terrain(np.array(G)).crop((0, 0, w, h)).convert('RGBA')
def entrer(t):
    w, h = 684, 210; im = fond_(w, h, 'herbe', ('mer', ((23, -1), (44, -1), (44, 10), (23, 10)))).copy(); y = 166
    s = 1; W = 34+8*2; d = -(W-19); porte_de_face(im, t, 76, y, 'maison', 2, 'plaines', (d-9, -29, d+9, 2), 'perrin_sansterre')
    porte_de_cote(im, (t-6) % DUREE if t >= 6 else 0, 256, y, 'maison', 1, 'montagnes', 3, 'hodierne_vadrouille', 1, 34, -20)
    navire(im, t, 510, y+4); return im
def navire(im, t, x, y):
    """la passerelle, le pont, la porte de la cabine"""
    H = 26; r = (-10, -20-H-25, 10, -20-H+2); P = [(0, x, y+27), (26, x, y-24), (30, x, y-34), (38, x, y-34), (56, x, y-52)]; porte_de_face(im, t, x, y, 'taverne', 1, 'port', r, 'gwenola_serpolet', navire=True, chemin=P)
DUREE = 92
# ─── monter ───
def devant(im, ox, oy, R):
    """ce qui passe devant lui, là-haut : le garde-corps, le bord du plancher, l'avancée du toit"""
    a = np.array(im); g = np.zeros(a.shape[:2], bool)
    for x0, y0, x1, y1 in R: g[max(0, oy+y0):max(0, oy+y1), max(0, ox+x0):ox+x1] = 1
    a[~g] = 0; return Image.fromarray(a)
def grimpe(im, t, x, y, qui, haut, dx, f, R, c=4):
    """à l'échelle : de dos, un barreau après l'autre, une main puis l'autre ; en haut il se tourne et regarde au loin ; c : les images par barreau ; R : ce qui passe devant lui"""
    a, ox, oy = f; n = haut//4; me = Q(qui); P = V.main(me); u = t-16; bord = lambda: im.alpha_composite(devant(a, ox, oy, R), (x-ox, y-oy))
    if t < 16: X, Y, _ = suit([(0, x+dx, y+32), (16, x+dx, y+8)], t); V.pose_(im, X, round(Y), me, 'N', (t//2) % 8); return
    if u < n*c:
        k = u//c; Y = y+4-k*4-(2 if u % c >= c/2 else 0); b = k % 2; im.alpha_composite(V.corps(me, 'N', (1, 5)[b]), (x+dx-16, Y-36)); [colle(im, x+dx+q, Y-20-(4 if (q > 0) == bool(b) else 0), P) for q in (-6, 5)]; bord(); return
    v = u-n*c; Y = y-haut; vue = next(w for m, w in ((4, 'N'), (10, 'NE'), (16, 'E'), (22, 'SE'), (48, 'S'), (54, 'SE'), (82, 'E'), (88, 'SE'), (94, 'S'), (100, 'SO'), (128, 'O'), (134, 'SO'), (999, 'S')) if v < m); im.alpha_composite(V.corps(me, vue), (x+dx-(15 if vue in ('O', 'SO', 'NO') else 16), Y-36)); bord()
def monter(t):
    w, h = 300, 236; im = fond_(w, h).copy(); y = 200
    f = VI.BATIMENTS['grand_arbre'](); x = 84; im.alpha_composite(f[0], (x-f[1], y-f[2])); grimpe(im, t, x, y, 'perrin_sansterre', 55, 0, f, [(-26, -80, -7, -44), (7, -80, 26, -44), (-8, -51, 8, -44)])
    f = VI.BATIMENTS['guet'](2, 'montagnes'); x = 212; im.alpha_composite(f[0], (x-f[1], y-f[2])); grimpe(im, t, x, y, 'garin_houlette', 92, 9, f, [(-34, -240, 34, -126), (-26, -105, 26, -98), (-27, -130, -20, -84), (20, -130, 27, -84), (-27, -89, 27, -84)], c=3); return im
SCENES = {'entrer': (entrer, DUREE), 'monter': (monter, 16+23*3+140)}
if __name__ == '__main__':
    v = sys.argv[1:]
    if v[:1] == ['vue']: f = SCENES[v[2]][0]; F = [f(int(q)) for q in v[3].split(',')]; w, h = F[0].size; c = 2; W = Image.new('RGB', (w*c, h*((len(F)+c-1)//c))); [W.paste(i.convert('RGB'), (k % c*w, k//c*h)) for k, i in enumerate(F)]; W.resize((W.width*2, W.height*2), 0).save(v[1])
    else:
        for n, (f, d) in SCENES.items(): O.gif(n+'.gif', [(lambda a: a.resize((a.width*2, a.height*2), 0))(f(t)) for t in range(d)], 50, 10)
