"""La poule d'or, le dessin le plus important du jeu (R, 29/12). Avant : quinze pixels de jaune, « pas assez stylé » (27/12).
Chaque poule est faite de formes posées l'une sur l'autre ; chacune est gonflée comme un ballon, et la lumière d'en haut à droite tombe dessus en bandes nettes (six tons d'or) : on peut donc la retourner sans que la lumière change de côté.
Repère : en pixels, (0, 0) en haut à gauche ; elle regarde à droite. python3 poule_d_or.py <png>"""
import sys, functools, math
import numpy as np
from PIL import Image, ImageDraw
hx = lambda s: np.array([tuple(int(q[i:i+2], 16) for i in (0, 2, 4)) for q in s.split()])
OR = hx('5a2606 a4560c dc8c12 fbbc28 ffe070 fffbd8'); RUBIS = hx('4a060e 8c0f1c c81e28 ee4038 ff8a6a ffe0d0'); BEC = hx('6a2c06 b45c10 e88a1c ffb444 ffdc90 fff4d0'); PATTE = hx('5a2404 9c4a0a d47414 f89c30 ffc868 fff0c0'); SOMBRE = hx('2c1004 5a2606 8c440a c07410 e8a020 ffd860')
K = 5
def lisse(P, n=3):
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [r for a, b in zip(P, P[1:]+P[:1]) for r in (a*.75+b*.25, a*.25+b*.75)]
    return P
def rond(x, y, rx, ry=None, a=0, n=28):
    ry = ry or rx; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return ('p', *[(x+rx*math.cos(t)*c-ry*math.sin(t)*s, y+rx*math.cos(t)*s+ry*math.sin(t)*c) for t in np.linspace(0, 2*math.pi, n, endpoint=False)])
def plume(x, y, a, l, w, courbe=0.):
    """une plume : elle part de (x, y) dans la direction a (0 : à droite, 90 : en haut), longue de l, large de w au bout, et se courbe"""
    G, D = [], []
    for t in np.linspace(0, 1, 9):
        an = math.radians(a+courbe*t); cx = x+l*t*math.cos(math.radians(a+courbe*t*.5)); cy = y-l*t*math.sin(math.radians(a+courbe*t*.5)); e = w/2*(.34+.9*t**.8)*(1 if t < .8 else max(0, 1-((t-.8)/.2)**2)**.5); G.append((cx-e*math.sin(an), cy-e*math.cos(an))); D.append((cx+e*math.sin(an), cy+e*math.cos(an)))
    return ('p', *G, *D[::-1])
TAILLE = [.76]      # on la porte dans les bras : elle arrive à la poitrine de quelqu'un
DX = [0, 0]      # le décalage du dessin en cours : la place des longues plumes et de la crête
def poly(w, h, F, mir):
    im = Image.new('L', (w*K, h*K)); d = ImageDraw.Draw(im)
    for q in F:
        P = lisse(q[1:]) if q[0] == 'c' else q[1:]; d.polygon([((w-x if mir else x)*K, y*K) for x, y in [((x+DX[0])*TAILLE[0], (y+DX[1])*TAILLE[0]) for x, y in P]], fill=255)
    return np.asarray(im) > 127
def gonfle(M, bombe):
    """la hauteur d'un ballon de cette forme : d'après la distance au bord"""
    h, w = M.shape; p = np.pad(M, 1); b = M & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]); by, bx = np.nonzero(b); y, x = np.nonzero(M); d = np.full(len(y), 1e9)
    for i in range(0, len(by), 256): d = np.minimum(d, ((y[:, None]-by[None, i:i+256])**2+(x[:, None]-bx[None, i:i+256])**2).min(1))
    d = np.sqrt(d); m = max(1., min(d.max(), bombe*K)); u = np.minimum(1, d/m); H = np.zeros((h, w)); H[y, x] = np.sqrt(1-(1-u)**2)*m; return H
def flou(a, n):
    for _ in range(n): p = np.pad(a, 1, mode='edge'); a = (p[:-2, 1:-1]+p[2:, 1:-1]+p[1:-1, :-2]+p[1:-1, 2:]+a*2)/6
    return a
def net(t, m):
    """un ton perdu tout seul prend celui de ses voisins"""
    for _ in range(2):
        p = np.pad(np.where(m, t, -9), 1, constant_values=-9); V = np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]); seul = m & ((V == t).sum(0) == 0) | m & ((V == t).sum(0) == 1) & ((V == V[0]).sum(0) >= 3); s = np.sort(np.where(V < 0, 99, V), 0); q = s[1]; t = np.where(seul & (q < 9), q, t)
    return t
def peins(w, h, couches, mir=False, seuils=(-.18, .22, .62, .9), dx=0, dy=0):
    """couches : dict(f=formes, m=matière, dt=tons en plus, b=la rondeur en pixels, s=seuils, trait=le bord intérieur) ; du fond vers le devant"""
    DX[:] = dx, dy; w, h = math.ceil(w*TAILLE[0]), math.ceil(h*TAILLE[0]); a = np.zeros((h, w, 3), int); tout = np.zeros((h, w), bool); L = np.array((.52, -.62, .59)); L /= np.linalg.norm(L)
    for c in couches:
        M = poly(w, h, c['f'], mir); H = flou(gonfle(M, c.get('b', 6)), 6); gy, gx = np.gradient(H); q = 1/np.sqrt(gx**2+gy**2+1); lum = (-gx*L[0]-gy*L[1]+L[2])*q
        g = lambda A: A.reshape(h, K, w, K).mean((1, 3)); m = g(M.astype(float)) > .5; l = g(np.where(M, lum, 0))/np.maximum(g(M.astype(float)), .01); s = c.get('s', seuils); t = 1+sum((l > v).astype(int) for v in s)+c.get('dt', 0); T = c.get('m', OR)
        t = net(np.clip(t, 1, 5), m); n = np.pad(m, 1); bord = ~m & (n[:-2, 1:-1] | n[2:, 1:-1] | n[1:-1, :-2] | n[1:-1, 2:]) & tout
        if c.get('trait', True): a[bord] = T[0]
        a[m] = T[np.clip(t, 1, 5)][m]; tout |= m
    n = np.pad(tout, 2); v = ~np.pad(tout, 1) & (n[:-2, 1:-1] | n[2:, 1:-1] | n[1:-1, :-2] | n[1:-1, 2:]); r = np.zeros((h+2, w+2, 4), np.uint8); r[1:-1, 1:-1, :3] = a; r[1:-1, 1:-1, 3] = tout*255; r[v] = (0, 0, 0, 255); return r
def pts(im, P, c, mir=False):
    for x, y in P: x = int((x+.5+DX[0])*TAILLE[0]); y = int((y+.5+DX[1])*TAILLE[0]); x = im.shape[1]-3-x if mir else x; im[y+1, x+1] = (*c, 255)
def oeil(im, x, y, mir=False, fier=True):
    """l'œil : deux pixels sur deux, son éclat à droite, le sourcil froncé"""
    x, y = round((x+DX[0])*TAILLE[0]), round((y+DX[1])*TAILLE[0]); W = im.shape[1]-2
    def p(i, j, c): u = W-1-(x+i) if mir else x+i; im[y+j+1, u+1] = (*c, 255)
    for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)): p(i, j, (14, 4, 2))
    p(0 if mir else 1, 0, (255, 255, 255))
    if fier: p(-1, -1, OR[1]); p(0, -1, OR[1])
def pattes(X, y, l=3): return [q for x in X for q in (('p', (x, y), (x+1.2, y), (x+1.2, y+l), (x, y+l)), ('p', (x-1, y+l), (x+3.2, y+l), (x+3.2, y+l+1), (x-1, y+l+1)))]
# ─── les directions ───
def bouts(im, P, mir=False):
    """l'œil d'une plume : une goutte claire au bout"""
    for x, y in P: pts(im, [(x, y), (x, y+1)], OR[5], mir)
def reine(mir=False):
    """1. la reine : le cou droit, le poitrail bombé, une grande roue de plumes, une collerette, une couronne de rubis"""
    A = ((190, 11), (100, 17.5), (168, 14), (123, 18), (146, 16.6)); Q = [dict(f=[plume(11.5, 20, a, l, 5.8)], b=2.6, s=(-.1, .35, .85, 2), dt=-1 if i % 2 else 0) for i, (a, l) in enumerate(A)]
    im = peins(35, 34, Q+[dict(f=pattes((15, 19.4), 27), m=PATTE, b=1), dict(f=[('c', (7, 20), (11, 16.6), (18, 15), (24, 14), (27.4, 19), (25.4, 25), (18.6, 28.8), (11.6, 27.6), (7, 24))], b=9, s=(-.1, .34, .8, 2)), dict(f=[('c', (9, 20), (15, 18.4), (19.4, 20.4), (17.4, 24), (12, 26), (8, 23.6))], b=3, s=(-.1, .3, .84, 2)),
        dict(f=[('p', (18.6, 9), (19.6, 5), (22.6, 3.6), (25.8, 4.8), (27, 8), (26.6, 12), (28.4, 17.6), (26.4, 17), (25.6, 20), (23.4, 18), (21.6, 20.4), (20, 17.6), (17, 18.4), (18.4, 14))], b=5, s=(-.2, .1, .6, .93)), dict(f=[('p', (19, 5.4), (17.8, -.4), (20.4, 2.2), (22.2, -1), (24, 2.2), (26.8, -.4), (25.8, 5.4))], m=RUBIS, b=1.8), dict(f=[('p', (26.4, 7.4), (30.6, 9.8), (26.6, 11))], m=BEC, b=1), dict(f=[rond(26.2, 13.2, 1.4, 2.3)], m=RUBIS, b=1.2)], mir, dx=4, dy=2); oeil(im, 21.6, 7, mir)
    pts(im, [(19, 2), (22, 1), (25, 2)], RUBIS[5], mir); ecailles(im, [(11, 22), (14, 21), (13, 24)], mir); return im
def ecailles(im, P, mir=False, clair=()):
    """des bouts de plumes, posés à la main : un petit creux sombre, un point clair au-dessus"""
    for x, y in P: pts(im, [(x, y), (x+1, y+1), (x+2, y)], OR[2], mir)
    pts(im, clair, OR[5], mir)
def oeuf(mir=False):
    """2. la poule-œuf : son corps est un œuf d'or poli, comme ceux des tours ; toute ronde, minuscules ailes, l'air vexé"""
    im = peins(25, 27, [dict(f=[plume(5.4, 17, 158, 5.6, 4.4), plume(5.4, 16.6, 128, 6.6, 4.4)], b=2, dt=-1), dict(f=pattes((8.6, 13.6), 23.4, 2), m=PATTE, b=1), dict(f=[('c', (2.6, 18), (3.4, 11), (7.6, 5), (13, 3), (18.4, 5), (21, 11), (21.6, 18), (17.6, 23.6), (12, 24.6), (6, 23.6))], b=12, s=(-.1, .3, .72, .965)), dict(f=[('c', (4.6, 15), (11, 14), (13.6, 17), (10.6, 20.6), (6, 20.4))], b=2.6, s=(-.1, .3, .8, 2)), dict(f=[rond(11.4, 3, 1.7, 2.1), rond(14.6, 1.9, 1.7, 2.3), rond(17.6, 3.4, 1.5, 1.9)], m=RUBIS, b=1.4), dict(f=[('p', (20.2, 9.4), (24.6, 11.6), (20.6, 12.8))], m=BEC, b=1), dict(f=[rond(19.6, 14.4, 1.3, 1.9)], m=RUBIS, b=1)], mir); oeil(im, 16, 9, mir); return im
def feu(mir=False):
    """3. l'oiseau de feu : de longues plumes qui montent et retombent jusqu'au sol, un cou de cygne, une huppe en flamme"""
    Q = [dict(f=[plume(17, 20, a, l, w, c)], b=1.8, s=(-.1, .35, .85, 2), dt=d) for a, l, w, c, d in ((168, 15, 3.6, 66, -1), (146, 21, 3.8, 92, 0), (122, 26, 3.8, 116, -1), (100, 30, 3.8, 132, 0), (84, 19, 3.6, 84, -1))]
    im = peins(46, 38, Q+[dict(f=pattes((22, 26.4), 28.6), m=PATTE, b=1), dict(f=[('c', (14, 20.6), (20, 18), (26, 16), (31, 16), (33.6, 20), (31.6, 25.6), (25, 29.6), (18, 28), (14, 24))], b=9, s=(-.1, .34, .8, 2)), dict(f=[('c', (16, 21), (23, 19.4), (26.6, 21.6), (23.4, 25), (17, 29), (18.4, 25.6), (13, 26.4), (15.4, 23))], b=2.6, s=(-.1, .3, .84, 2)), dict(f=[('c', (27, 20.6), (24.4, 13), (26.4, 6), (30.6, 4.6), (33.6, 7), (33, 11.6), (34.6, 19), (31, 23.6))], b=4.6, s=(-.2, .1, .6, .93)),
        dict(f=[plume(28.6, 6, 158, 9, 3, -44)], m=RUBIS, b=1.4, dt=-1), dict(f=[plume(29.4, 5.4, 132, 8.4, 3, -40)], m=RUBIS, b=1.4), dict(f=[plume(30.6, 5, 104, 6.6, 3, -24)], m=RUBIS, b=1.4), dict(f=[('p', (33.2, 7), (37.6, 9.6), (33.2, 10.6))], m=BEC, b=1), dict(f=[rond(32.8, 12.8, 1.3, 2.2)], m=RUBIS, b=1.2)], mir, dx=8, dy=4); oeil(im, 28.8, 7, mir); ecailles(im, [(18, 23), (21, 22), (19, 25)], mir); return im
CHOIX = reine      # celle posée dans les images, en attendant son choix
TOUTES = dict(reine=reine, oeuf=oeuf, feu=feu)
def pose(im, q, x, y):
    """(x, y) : le milieu de ses pattes, au sol"""
    q = Image.fromarray(q); im.alpha_composite(q, (round(x-q.width/2), round(y-q.height+1)))
