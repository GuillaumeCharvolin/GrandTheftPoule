"""Des styles de muraille à choisir : le même bout de mur et la même tour, six façons de bâtir. python3 kit_styles.py → art/archives/styles/styles-mur.png"""
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]      # archivé : lit les scripts du dossier d'au-dessus
from base import ART
import sys; sys.dont_write_bytecode = True
import os, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import kit_mur as KM
ICI = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(ICI, '..', '..', 'art')
hx = lambda t: [np.array([int(c[i:i+2], 16) for i in (0, 2, 4)]) for c in t.split()]
lire = lambda f: np.array(Image.open(os.path.join(ART, f)).convert('RGB')).astype(int)
def nuance(a, m, k):
    """un cran d'ombre (vers le violet) ou de jour (vers le crème) : k = -2, -1, 1"""
    f = {-3: (.42, .4, .5), -2: (.6, .57, .68), -1: (.8, .78, .85), 1: (1.13, 1.12, 1.06), 2: (1.24, 1.22, 1.12)}[k]; a[m] = np.clip(a[m]*np.array(f), 0, 255).astype(int)
def cerne(a):
    """un seul trait noir autour de la forme, jamais dedans, jamais double"""
    p = np.pad(a[..., 3] > 0, 1); z = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~p[1:-1, 1:-1]; a[z] = (0, 0, 0, 255); return a
def colle(o, a, x, y):
    h, w = a.shape[:2]; X0, Y0, X1, Y1 = max(0, x), max(0, y), min(o.shape[1], x+w), min(o.shape[0], y+h)
    if X1 > X0 and Y1 > Y0: s = a[Y0-y:Y1-y, X0-x:X1-x]; m = s[..., 3] > 0; o[Y0:Y1, X0:X1][m] = s[m]
def plein(rgb): return np.dstack([rgb, np.full(rgb.shape[:2], 255)])
# ─── les matières : (largeur, hauteur) → une image, sans bord ───
def rangs(w, h, hauts, longs, tons, joint, jour, g, part=.8, ombre=None):
    """des pierres en rangs : un joint dessous et à droite, un filet de jour dessus qui s'arrête avant le bout, un ton par pierre"""
    r = random.Random(g); a = np.zeros((h, w, 3), int); y = 0; k = 0
    while y < h:
        H = hauts[k % len(hauts)]; x = -r.randint(0, longs[0]); k += 1
        while x < w:
            L = r.randint(*longs); c = r.choices(tons, [6, 3, 2][:len(tons)])[0]; a[y:y+H, max(0, x):x+L] = c
            if ombre is not None: a[max(y, y+H-3):y+H, max(0, x):x+L] = np.clip(c*np.array((.84, .82, .88)), 0, 255)
            a[y:y+1, max(0, x):max(0, x+int(L*part))] = jour; a[y+H-1:y+H, max(0, x):x+L] = joint; a[y:y+H, max(0, x+L-1):max(0, x+L)] = joint; x += L
        y += H
    return a
def ses_blocs():
    n = lire('patrons/rendus/escalier.png'); noir = lambda y: n[y, 10:19].sum(-1).max() < 60; Y = [y for y in range(20, 97) if noir(y)]; B = []
    for a, b in zip(Y, Y[1:]):
        if b-a > 8: q = n[a+1:b, 6:23]; ok = [x for x in range(17) if q[:, x].sum(-1).max() > 60]; B.append(q[:, ok[0]:ok[-1]+1])
    return B
def blocs(w, h, g=1):
    """les blocs du montant de son escalier, ses pixels, élargis au milieu et posés en quinconce"""
    B = ses_blocs(); r = random.Random(g); J = np.array((44, 42, 52)); a = np.zeros((h, w, 3), int)+J; y = 0; k = 0
    while y < h:
        x = -r.randint(2, 16); H = 14
        while x < w:
            b = r.choice(B); L = r.choice((20, 24, 28, 32)); l = b.shape[1]; ix = np.concatenate([np.arange(5), np.linspace(5, l-7, L-1-11).round().astype(int), np.arange(l-6, l)]); iy = np.minimum(np.arange(H-1), b.shape[0]-1); q = b[iy][:, ix]
            for X in range(max(0, x), min(w, x+L-1)): a[y:min(h, y+H-1), X] = q[:min(h, y+H-1)-y, X-x]
            x += L
        y += H; k += 1
    return a
def moellons(w, h, g=1): n = lire('kit/matieres/pierre-route.png'); x = (g*67) % max(1, 338-min(w, 338)); y = (g*41) % (220-h); return np.concatenate([n[y:y+h, x:x+338]]*(w//338+2), 1)[:, :w]
def briques(w, h, g=1): t = hx('3e4658 4a5468 343b4b'); return rangs(w, h, (7, 6, 7, 5, 7, 6), (14, 26), t, hx('20242f')[0], hx('7c8a9e')[0], g, .75)
def gres(w, h, g=1):
    a = rangs(w, h, (11,), (22, 34), hx('d6a862 cc9c56 deb470'), hx('8e6034')[0], hx('f0cc8c')[0], g, .7, 1)
    b = rangs(w, h, (11,), (18, 28), hx('a8523a 9a4632 b45e42'), hx('5e261c')[0], hx('cc7a58')[0], g+5, .7, 1); r = (np.arange(h)//11) % 3 == 1; a[r] = b[r]; return a
def enduit(w, h, g=1):
    """un enduit clair, uni, avec deux ou trois coups de taloche ; ici et là il est tombé, on voit les pierres"""
    a = np.zeros((h, w, 3), int)+hx('ecdcb8')[0]; r = random.Random(g); p = rangs(w, h, (7,), (12, 20), hx('a8937c 9a8570 b6a28a'), hx('6e5a4c')[0], hx('ccbaa0')[0], g); Y, X = np.mgrid[:h, :w]
    for _ in range(w//26+1): x, y, l = r.randint(0, w), r.randint(4, h-6), r.randint(8, 20); a[y:y+2, max(0, x):x+l] = hx('dcc8a0')[0]; a[y+2:y+3, max(0, x+3):x+l-4] = hx('dcc8a0')[0]
    for i in range(max(1, w//70)):      # l'enduit tombé : quelques pierres entières, en grappe, avec l'épaisseur de l'enduit au-dessus
        cx, cy = r.randint(10, max(11, w-44)), r.randrange(3, max(4, h//7-3))*7; m = np.zeros((h, w), bool)
        for k, (u, v) in enumerate(((5, 24), (0, 34), (9, 30))): m[cy+k*7:cy+k*7+7, max(0, cx+u):cx+v] = True
        a[m] = p[m]; a[m & ~np.roll(m, 1, 0)] = hx('7c6650')[0]; a[m & ~np.roll(m, -1, 1)] = hx('7c6650')[0]; a[np.roll(m, 1, 0) & ~m] = hx('fbf0d4')[0]
    return a
ECO = hx('3c1c08 62340f 8a5220 a9702f cc9650')
def rondins(w, h, g=1, l=9):
    """des troncs debout, l'écorce des arbres : l'ombre à gauche, le jour à droite, un nœud de loin en loin"""
    r = random.Random(g); a = np.zeros((h, w, 3), int)
    for x in range(0, w, l):
        c = [ECO[0], ECO[1], ECO[1], ECO[2], ECO[2], ECO[2], ECO[3], ECO[3], ECO[2]][:l]
        for i in range(l):
            if x+i < w: a[:, x+i] = c[i]
        for _ in range(h//11):
            y, i, L = r.randint(0, h-4), r.randint(2, l-2), r.randint(3, 8)
            if x+i < w: a[y:y+L, x+i] = ECO[1] if i > 4 else ECO[0]
    return a
def planches(w, h, g=1):
    r = random.Random(g); a = np.zeros((h, w, 3), int); x = 0
    while x < w: L = r.choice((9, 10, 12)); a[:, x:x+L] = r.choice((ECO[3], hx('b87e3a')[0], hx('9c6428')[0])); a[:, x:x+1] = ECO[1]; a[:, x+L-2:x+L-1] = ECO[4]; x += L
    return a
def dalles(t, j, l):
    def f(w, h, g=1):
        a = np.zeros((h, w, 3), int)+t; m = h//2; a[m] = j
        for x in range(10, w, 34): a[:m, x:x+1] = j; a[m:, x+17:x+18] = j; a[1:2, x+2:x+12] = l; a[m+1:m+2, x+19:x+28] = l
        return a
    return f
# ─── les briques sombres (B) ───
NUIT = hx('20242f 2b3140 363e4f 404a5d 4c586d 6f7f94 93a3b4')
def brique(w, h, g=1, hauts=(7, 6, 7, 6), longs=(15, 25), part=.45):
    """des briques en rangs : trois tons voisins, un filet de jour sur une brique sur deux, jamais jusqu'au bout"""
    r = random.Random(g); a = np.zeros((h, w, 3), int); y = k = 0
    while y < h:
        H = hauts[k % len(hauts)]; x = -r.randint(2, longs[0]); k += 1
        while x < w:
            L = r.randint(*longs); c = r.choices((3, 2, 4), (6, 3, 2))[0]; a[y:y+H, max(0, x):max(0, x+L)] = NUIT[c]
            if r.random() < part: a[y:y+1, max(0, x+1):max(0, x+int(L*r.uniform(.5, .85)))] = NUIT[5]
            a[y+H-1:y+H, max(0, x):max(0, x+L)] = NUIT[1]; a[y:y+H, max(0, x+L-1):max(0, x+L)] = NUIT[1]; x += L
        y += H
    return a
def grosses(w, h, g=1):
    """de gros blocs : un reflet en L en haut à droite, le bas plus sombre"""
    r = random.Random(g); a = np.zeros((h, w, 3), int); y = k = 0
    while y < h:
        H = (12, 10, 13)[k % 3]; x = -r.randint(4, 24); k += 1
        while x < w:
            L = r.randint(24, 40); c = r.choices((3, 2, 4), (5, 3, 3))[0]; X0, X1 = max(0, x), max(0, x+L-1); a[y:y+H, X0:X1] = NUIT[c]; a[y+H-4:y+H, X0:X1] = NUIT[c-1]; m = max(0, x+int(L*.35))
            if c > 2: a[y:y+1, m:X1] = NUIT[5]; a[y:y+5, max(0, X1-1):X1] = NUIT[5]; a[y:y+1, max(0, X1-4):X1] = NUIT[6]
            a[y+H-1:y+H, X0:max(0, x+L)] = NUIT[1]; a[y:y+H, X1:max(0, x+L)] = NUIT[1]; x += L
        y += H
    return a
def unie(w, h, g=1):
    """presque unie : de grandes nappes, et des briques seulement par petits groupes"""
    r = random.Random(g); a = np.zeros((h, w, 3), int)+NUIT[3]; H, L = 7, 16
    for _ in range(max(2, w*h//1500)):
        x, k, c = r.randrange(-1, w//L+1)*L, r.randrange(0, h//H), r.choice((2, 4, 4))
        for dx, dk in r.sample(((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (0, -1)), 4):
            X, K = x+dx*L+((k+dk) % 2)*8, k+dk; Y = K*H
            if Y < 0 or Y >= h: continue
            c_ = max(2, min(4, c+r.choice((0, 0, -1)))); a[Y:Y+H, max(0, X):max(0, X+L)] = NUIT[c_]; a[Y+H-1:Y+H, max(0, X):max(0, X+L)] = NUIT[1]; a[Y:Y+H, max(0, X+L-1):max(0, X+L)] = NUIT[1]
            if c_ == 4: a[Y:Y+1, max(0, X):max(0, X+L-5)] = NUIT[5]
    return a
def rang_clair(a, y0, y1, bord, g=0):
    """un rang de pierres claires dans la matière : il tourne avec elle"""
    d, m, c, l = bord; a[y0:y1] = m; a[y0] = c; a[y1-1] = d
    for i, x in enumerate(range(5+g*7, a.shape[1], 21)):
        a[y0:y1, x] = d; a[y0, x+1:x+8] = l
        if i % 3 == 1: a[y0+1:y1-1, x+1:x+21] = (np.array(m)*.88).astype(int)
def contrefort(s, h=58, w=15):
    """un contrefort : la brique du mur, un chapeau de pierre en pente, un pied clair"""
    d, m, c, l = s['bord']; a = np.zeros((h+2, w+2, 4), int); f = s['face'](w, h, 11); f[:, :4] = (f[:, :4]*.8).astype(int); f[:, -2:] = np.minimum(255, f[:, -2:]*1.18).astype(int); f[:9] = c; f[:2] = l; f[7:9] = m; f[9:11] = NUIT[0]; f[-8:] = m; f[-8] = c; f[-2:] = d; a[1:-1, 1:-1, :3] = f; a[1:-1, 1:-1, 3] = 255; a[1:4, 1:3, 3] = 0; a[1:4, -3:-1, 3] = 0; a[1:2, 3:4, 3] = 0; return cerne(a)
VERTG = hx('2f4a44 4c6e60 739684 a4c6b2'); VT = KM.gam('0a2c16 12481f 1c6a30 2f8c44 58b060')
B_ = {
 'B1': dict(nom="La même, fignolée", face=brique, tour='carree', haut='pyramide', chaine=1, socle=1),
 'B2': dict(nom='Tour ronde', face=brique, tour='ronde', haut='cone', fin=1, socle=1),
 'B3': dict(nom='Gros blocs', face=grosses, tour='carree', haut='pyramide', hp=36, socle=1),
 'B4': dict(nom='Presque unie', face=unie, tour='carree', haut='pyramide', chaine=1, socle=1, hp=58),
 'B5': dict(nom='Terrasse, rangs clairs', face=brique, tour='carree', haut='terrasse', bandes=1, socle=1),
 'B6': dict(nom="Contreforts, arêtes d'or", face=brique, tour='carree', haut='pyramide', hp=74, arete='or', contreforts=1, fenetre=1, corps=112, socle=1)}
for v in B_.values(): v.update(sol=dalles(*hx('7a9c8a 547466 a0c0ac')), bord=VERTG, merlon='carre', toit=VT)
# ─── les styles ───
S_ = {
 'A': dict(nom='Tes blocs', face=blocs, sol=dalles(*hx('a09ea8 7e7c86 c4c2ca')), bord=hx('5a5862 8a8892 b4b2bc d8d6dc'), merlon='carre', tour='ronde', haut='terrasse'),
 'B': dict(nom='Brique sombre', face=briques, sol=dalles(*hx('7a9c8a 547466 a0c0ac')), bord=hx('34504a 547466 7a9c8a a8c8b4'), merlon='carre', tour='carree', haut='pyramide', toit=KM.gam('0a2c16 12481f 1c6a30 2f8c44 58b060')),
 'C': dict(nom='Pierre et bois', face=moellons, sol=planches, bord=hx('4a240a 7a4618 a9702f d8a65c'), merlon='pieux', tour='carree', haut='hourd', toit=KM.gam('2c1408 4a240e 6c3a18 8c5226 b07838')),
 'D': dict(nom='Pierre des routes', face=moellons, sol=dalles(*hx('a8a290 807a6c c8c2ae')), bord=hx('5c564c 8a8474 b0aa96 d2ccb8'), merlon='carre', tour='ronde', haut='cone', toit=KM.OR),
 'E': dict(nom='Enduit clair', face=enduit, sol=dalles(*hx('cdbb9c a8937c e8d8b8')), bord=hx('7c6652 a8937c ccb898 f2e4c4'), merlon='rond', tour='ronde', haut='cone', toit=KM.gam('0a3018 135028 1f7a3c 36a050 7cd07c'), fin=1),
 'F': dict(nom='Grès rayé', face=gres, sol=dalles(*hx('dcb274 b4844c f4d49c')), bord=hx('8e6034 b8884a dcb06a f6d898'), merlon='queue', tour='carree', haut='terrasse')}
def merlon(s, w=18, h=15):
    """un merlon : son dessus au jour, sa face d'un ton plus sombre ; ouvert en bas"""
    d, m, c, l = s['bord']; Y, X = np.mgrid[:h, :w]; t = np.abs((X-(w-1)/2)/(w/2)); top = {'carre': 0*t, 'queue': np.round(6*(1-t)*1.0), 'rond': np.round(6*(1-np.sqrt(np.maximum(0, 1-t**2)))), 'pieux': np.round(np.abs((X % 9)-4)*.9)}[s['merlon']]; p = Y >= top; a = np.zeros((h, w, 4), int)
    if s['merlon'] == 'pieux': a[..., :3] = rondins(w, h, 3); a[(Y >= top) & (Y < top+2), :3] = l
    else:
        ep = 5; a[..., :3] = m; a[Y < top+ep, :3] = c; a[(Y < top+2) & (X > w*.45), :3] = l; a[(Y < top+ep) & (X >= w-3), :3] = l; a[(Y >= top+ep) & (X < 3), :3] = d; a[np.round(Y-top) == ep, :3] = d; a[(Y > top+ep) & (X >= w-2), :3] = c
    a[..., 3] = np.where(p, 255, 0); q = np.zeros((h+1, w+2, 4), int); q[1:, 1:-1] = a; return cerne(q)
def creneaux(x0, x1, P, l=18):
    """des merlons répartis entre deux bouts : aucun n'est coupé, le même vide partout"""
    n = max(1, round((x1-x0-8)/(P-4))); v = (x1-x0-n*l)/(n+1); return [round(x0+v*(i+1)+l*i) for i in range(n)]
def mur(s, w, g=1, vu=None):
    a = np.zeros((106, w, 4), int); d, m, c, l = s['bord']; P = 27 if s['merlon'] == 'pieux' else 32; M = merlon(s); xs = creneaux(*(vu or (0, w)), P)
    b = np.zeros((10, w, 4), int); b[5:, :, :3] = m; b[5:, :, 3] = 255; b[7:, :, :3] = d; q = np.pad(b, ((1, 0), (0, 0), (0, 0))); q = cerne(q)
    colle(a, q, 0, 0)
    for x in xs: colle(a, M[:10], x-1, 0)
    a[10:36, :, :3] = s['sol'](w, 26, g); a[10:36, :, 3] = 255; f = a[10:14, :, :3]; nuance(f, np.ones(f.shape[:2], bool), -2); a[9:10, :, :] = np.where(a[9:10, :, 3:] > 0, a[9:10], (0, 0, 0, 255))
    a[36, :] = (0, 0, 0, 255); a[37:39, :, :3] = c; a[39, :, :3] = m; a[37:40, :, 3] = 255; f = s['face'](w, 66, g).copy(); s.get('bandes') and [rang_clair(f, y, y+7, s['bord'], y) for y in (15, 36)]; s.get('socle') and rang_clair(f, 56, 66, s['bord']); X = np.arange(w); n = np.ones(f.shape[:2], bool); Y = np.arange(66)[:, None]*np.ones(w, int)
    nuance(f, Y < 4, -2); nuance(f, (Y >= 4) & (Y < 9+(X//7*5 % 4)), -1); nuance(f, Y > 59, -1); a[40:, :, :3] = f; a[40:, :, 3] = 255; a[40, :, :3] = np.minimum(a[40, :, :3], d//2)
    if s['merlon'] == 'pieux':      # une lisse de bois et ses abouts de poutre
        a[37:44, :, :3] = ECO[2]; a[37, :, :3] = ECO[4]; a[43, :, :3] = ECO[0]
        for x in range(8, w, 27): a[44:51, x:x+7, :3] = ECO[1]; a[45:50, x+1:x+6, :3] = ECO[3]; a[45, x+1:x+6, :3] = ECO[4]; a[51:53, x:x+7, :3] = (a[51:53, x:x+7, :3]*.6).astype(int)
    for x in xs: colle(a, M, x-1, 25-(2 if s['merlon'] == 'pieux' else 0))
    a[105] = (0, 0, 0, 255)
    if s.get('contreforts'):      # entre deux merlons, jamais dessous
        a = np.pad(a, ((0, 4), (0, 0), (0, 0)))
        for x in ([(p+18+q)//2 for p, q in zip(xs, xs[1:])] or [w//2])[::2]:
            z = a[50:105, max(0, x-13):x-8, :3]; z[:] = (z*.7).astype(int); colle(a, contrefort(s), x-8, 48)
    return a
def fente(a, x, y, s):
    d, m, c, l = s['bord']; a[y:y+20, x:x+8, :3] = c; a[y:y+20, x+7, :3] = l; a[y, x:x+8, :3] = l; a[y+19, x:x+8, :3] = d; a[y:y+20, x, :3] = m; a[y+3:y+17, x+3:x+5, :3] = 14; a[y+8:y+10, x+1:x+7, :3] = 14
def tour(s, w=74, corps=None):
    """la tour : une matière qui tourne avec elle si elle est ronde ; le sommet change avec le style. Rend l'image et son pied"""
    corps = corps or s.get('corps', 104); W, H = 150, 250; cx, b = W//2, H-10; y0 = b-corps; r = w//2; a = np.zeros((H, W, 4), int); Y, X = np.mgrid[:H, :W]; d, m, c, l = s['bord']; D = (X-cx+.5)/r; dans = np.abs(D) < 1; rond = s['tour'] == 'ronde'; sag = np.round(7*np.sqrt(np.maximum(0, 1-D**2))).astype(int) if rond else 0*X
    tx = s['face'](260, corps+20, 4); s.get('bandes') and [rang_clair(tx, corps+6-y, corps+13-y, s['bord'], y) for y in (30, 51, 72)]; V = np.clip(Y-y0-sag+7, 0, corps+19); U = (130+np.arcsin(np.clip(D, -1, 1))*r*1.0).astype(int) if rond else np.clip(130+X-cx, 0, 259); corps_ = dans & (Y >= y0-4) & (Y < b+sag-(0 if rond else 0)); a[corps_, :3] = tx[V[corps_], U[corps_]]; a[corps_, 3] = 255; k = ((V//7) % 2)*.07; f = a[..., :3]
    if rond: nuance(f, corps_ & (D < -.74+k), -2); nuance(f, corps_ & (D >= -.74+k) & (D < -.25+k), -1); nuance(f, corps_ & (D > .38+k) & (D < .82), 1)
    else: nuance(f, corps_ & (X < cx-r+5), -1); nuance(f, corps_ & (X >= cx+r-4), 1)
    nuance(f, corps_ & (Y-sag < y0+16), -2); nuance(f, corps_ & (Y-sag >= y0+16) & (Y-sag < y0+22), -1); nuance(f, corps_ & (Y-sag > b-7), -1); cerne(a)
    if s.get('socle'):      # le pied : un rang de pierres qui dépasse de trois pixels
        e = r+3; De = (X-cx+.5)/e; se = np.round(7*np.sqrt(np.maximum(0, 1-De**2))).astype(int) if rond else 0*X; q = np.zeros_like(a); ty = np.zeros((12, 2*W, 3), int); rang_clair(ty, 0, 12, s['bord'], 1); vy = Y-(b-11)-se; z = (np.abs(De) < 1) & (vy >= 0) & (vy < 12); q[z, :3] = ty[vy[z], X[z]]; q[z, 3] = 255; f = q[..., :3]
        if rond: nuance(f, z & (De < -.6), -2); nuance(f, z & (De >= -.6) & (De < -.15), -1)
        else: nuance(f, z & (X < cx-e+6), -1)
        colle(a, cerne(q), 0, 0)
    if s['haut'] in ('terrasse', 'cone'):      # un collier qui dépasse
        e = r+5; De = (X-cx+.5)/e; se = np.round(8*np.sqrt(np.maximum(0, 1-De**2))).astype(int) if rond else 0*X; q = np.zeros_like(a); z = (np.abs(De) < 1) & (Y >= y0-6+se-8) & (Y < y0+8+se); t = np.where(De < -.55, 0, np.where(De < 0, 1, np.where(De < .8, 2, 1))) if rond else np.ones_like(X); q[z, :3] = np.array(s['bord'])[t[z]]; q[z, 3] = 255
        z2 = z & (Y >= y0-6+se) & (Y < y0-4+se); q[z2, :3] = np.array(s['bord'])[np.minimum(3, t[z2]+1)]; z3 = z & (Y >= y0+5+se); q[z3, :3] = np.array(s['bord'])[np.maximum(0, t[z3]-1)]
        for x in range(cx-e+7, cx+e-4, 11): z4 = z & (X >= x) & (X < x+2) & (Y >= y0+se); q[z4, :3] = d
        colle(a, cerne(q), 0, 0)
    if s['haut'] == 'terrasse':
        M = lambda mw: merlon(s, mw, 15); e = r+5; q = np.zeros_like(a); yc = y0-7
        if rond:
            z = ((X-cx+.5)/e)**2+((Y-yc)/15.)**2 < 1; q[z, :3] = c; q[z & (Y < yc-6), :3] = d; q[z & (Y >= yc-6) & (Y < yc-4), :3] = m; z = z & (np.abs(Y-yc-2) < .5); q[z, :3] = m; z = ((X-cx+.5)/e)**2+((Y-yc)/15.)**2 < 1; q[z, 3] = 255; colle(a, cerne(q), 0, 0); L = []
            for i in range(10): an = math.radians(i*36+18); L.append((yc+13*math.cos(an), cx+(e-5)*math.sin(an), max(7, int(18*abs(math.cos(an))))))
            for y, x, mw in sorted(L): M_ = M(mw); colle(a, M_, int(x-mw/2)-1, int(y)-12)
        else:
            z = (X >= cx-e) & (X < cx+e) & (Y >= yc-22) & (Y < yc+3); q[z, :3] = c; q[z & (Y < yc-14), :3] = d; q[z & (np.abs(X-cx-8) < .6), :3] = m; q[z & (Y == yc-4), :3] = m; q[z, 3] = 255; colle(a, cerne(q), 0, 0)
            for x in (cx-e, cx-9, cx+e-18): colle(a, M(18), x-1, yc-34)
            for y in (yc-18,):
                for x in (cx-e, cx+e-10): colle(a, M(10), x-1, y-4)
            for x in (cx-e, cx-9, cx+e-18): colle(a, M(18), x-1, yc-9)
        im = Image.fromarray(a.astype(np.uint8)); dr = ImageDraw.Draw(im); px, py = cx+2, yc-2; dr.rectangle((px-1, py-46, px+1, py), fill=(0, 0, 0)); dr.line((px, py-45, px, py-1), fill=(176, 122, 60)); F = [(px+1, py-45), (px+27, py-41), (px+20, py-36), (px+27, py-31), (px+1, py-29)]; dr.polygon(F, fill=(31, 122, 60), outline=(0, 0, 0)); dr.line((px+3, py-32, px+19, py-34), fill=(240, 192, 72)); dr.line((px+3, py-42, px+19, py-40), fill=(58, 164, 84)); a = np.array(im).astype(int)
    if s['haut'] == 'cone':
        t = KM.Toile(W, H); fin = s.get('fin'); KM.toit(t, cx, y0-(98 if fin else 70), r+(7 if fin else 10), 88 if fin else 60, s['toit']); colle(a, np.array(t.im).astype(int), 0, 0)
    if s['haut'] in ('pyramide', 'hourd'):
        e = r+(6 if s['haut'] == 'pyramide' else 9); F = y0+2; pr = 34; hp = s.get('hp', 46)
        if s['haut'] == 'hourd':      # l'étage de bois : des troncs, une galerie, deux jambes de force
            q = np.zeros_like(a); z = (np.abs(X-cx+.5) < e) & (Y >= y0-26) & (Y < y0+18); q[z, :3] = np.pad(rondins(2*e, 44, 5), ((y0-26, H-y0-18), (cx-e, W-cx-e), (0, 0)))[z]; q[z, 3] = 255; f = q[..., :3]; nuance(f, z & (Y < y0-14), -2); nuance(f, z & (X < cx-e+9), -1)
            for x in range(cx-e+8, cx+e-12, 20): q[y0-10:y0-1, x:x+11, :3] = 16; q[y0-1, x-1:x+12, :3] = ECO[4]; q[y0-11, x-1:x+12, :3] = ECO[1]
            q[y0+4:y0+8, cx-e:cx+e, :3] = ECO[2]; q[y0+4, cx-e:cx+e, :3] = ECO[4]; q[y0+7, cx-e:cx+e, :3] = ECO[0]; q[y0+15:y0+18, cx-e:cx+e, :3] = ECO[1]; q[y0+15, cx-e:cx+e, :3] = ECO[3]; colle(a, cerne(q), 0, 0)
            f = a[..., :3]; nuance(f, (np.abs(X-cx+.5) < r) & (Y > y0+18) & (Y < y0+25), -2); F = y0-22; e += 5
        ap = (cx, F-pr//2-hp); q = np.zeros_like(a); T_ = np.array([list(v)[:3] for v in s['toit']]); im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im); dr.polygon([(cx-e, F-pr), ap, (cx-e, F)], fill=1); dr.polygon([(cx+e-1, F-pr), ap, (cx+e-1, F)], fill=3); dr.polygon([(cx-e, F), ap, (cx+e-1, F)], fill=2); P_ = np.array(im); v = (F-Y)/(pr/2+hp); rg = ((F-Y+200)//9); br = (F-Y+200) % 9
        z = P_ > 0; tn = np.where(P_ == 1, 1, np.where(P_ == 3, 3, 2)); jt = z & (br == 0); tu = z & (((X-cx+rg*6) % 13) == 0) & (br < 5) & (P_ == 2); ha = z & (br == 8) & (P_ >= 2) & (((X+rg*17) % 29) < 15); tn = np.where(jt | tu, tn-1, np.where(ha, np.minimum(4, tn+1), tn)); ar = z & (np.roll(P_, 1, 1) != P_) & (np.roll(P_, 1, 1) > 0); tn = np.where(ar, 4 if s['haut'] == 'pyramide' else 3, tn); q[z, :3] = T_[tn[z]]; s.get('arete') and q.__setitem__((ar, slice(0, 3)), hx('f0c048')[0]); s.get('arete') and q.__setitem__((z & (F-Y < 3) & (P_ == 2), slice(0, 3)), hx('d09024')[0]); q[z, 3] = 255; colle(a, cerne(q), 0, 0)
        o = np.zeros((9, 7, 4), int); o[1:8, 1:6] = (*hx('f0c048')[0], 255); o[1:4, 3:5, :3] = hx('fff0a0')[0]; o[1:8, 1, :3] = hx('9c5c10')[0]; o[(0, 0, -1, -1), (0, -1, 0, -1)] = 0; colle(a, cerne(o), ap[0]-3, ap[1]-5)
    if s.get('chaine'):      # les angles en pierres claires, une longue, une courte
        for i, y in enumerate(range(y0+22, b-(16 if s.get('socle') else 3), 9)):
            l_ = 13 if i % 2 else 8
            for x in (cx-r, cx+r-l_): a[y:y+8, x:x+l_, :3] = m; a[y, x:x+l_, :3] = c; a[y+7, x:x+l_, :3] = d; a[y:y+8, x+l_-1 if x < cx else x, :3] = d; f = a[..., :3]
        nuance(f, corps_ & (X < cx-r+13) & (Y > y0+21) & (f[..., 1] > f[..., 2]), -1)
    if s.get('fenetre'):      # une fenêtre allumée : le cœur crème, le bord orange, le cadre noir
        x, y = cx-6, y0+34; q = np.zeros((22, 14, 4), int); q[1:-1, 1:-1] = (*VERTG[2], 255); q[1, 1:-1, :3] = VERTG[3]; q[1:-1, -2, :3] = VERTG[3]; q[-2, 1:-1, :3] = VERTG[0]; q[4:18, 4:10, :3] = 0; q[5:17, 5:9, :3] = hx('f08c28')[0]; q[6:15, 6:8, :3] = hx('fff0b0')[0]; q[1, (1, -2), 3] = 0; colle(a, cerne(q), x, y)
    elif s.get('fenetre') != 0: (fente(a, cx-3, y0+(48 if s['haut'] != 'hourd' else 56), s))
    return affine(a, d).astype(np.uint8), cx, b+4
def affine(a, d):
    """plus jamais de trait noir double : le pixel de trop, celui de l'intérieur, prend le ton sombre de la pierre"""
    for x, y in doubles(a):
        u, v = max(((x, y+1), (x, y), (x+1, y+1), (x+1, y)), key=lambda q: (a[max(0, q[1]-1):q[1]+2, max(0, q[0]-1):q[0]+2, 3] > 0).sum())
        if a[v, u, :3].sum() == 0: a[v, u, :3] = d
    return a
def ecrit(o, x, y, t, taille=13):
    d = ImageDraw.Draw(o); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', taille); l = d.textlength(t, font=f); d.rectangle((x, y, x+l+12, y+taille+7), fill=(20, 18, 24)); d.text((x+6, y+2), t, font=f, fill=(246, 238, 214))
def planche(S_=S_):
    import monde as M, sols as SO
    from paysages import Lieu
    CW, CH = 310, 262; o = Lieu((CW*2)//16+2, (CH*3)//16+2).rend().convert('RGBA').crop((0, 0, CW*2, CH*3)); G = ('hugo_ferrand', 'thibaut_lagrille', 'roland_grosbras')
    for i, (k, s) in enumerate(S_.items()):
        X, Y = i % 2*CW, i//2*CH; y = Y+240; T, tx, ty = tour(s); L = mur(s, 100, i+2, (0, 91)); f = L[..., :3]; yy, xx = np.mgrid[:L.shape[0], :100]; nuance(f, (xx > 78+(yy//9 % 2)) & (yy > 39), -2); nuance(f, (xx > 83) & (yy > 9) & (yy < 36), -1); L = Image.fromarray(L.astype(np.uint8)); R = Image.fromarray(mur(s, 100, i+7, (9, 100)).astype(np.uint8)); c = o.crop((X, Y, X+CW, Y+CH)); KM.ombre(c, [(118, 243), (62, 218), (62, 176), (124, 170)]); c.alpha_composite(L, (22, 240-106)); c.alpha_composite(R, (188, 240-106)); M.pose_(c, 236, 240-72, M.Q(G[i % 3]), 'S'); c.alpha_composite(Image.fromarray(T), (155-tx, 246-ty), (0, 0)) if ty <= 246 else c.alpha_composite(Image.fromarray(T).crop((0, ty-246, T.shape[1], T.shape[0])), (155-tx, 0)); KM.drap(c, 155, 246-60 if s['haut'] != 'hourd' else 246-52) if False else 0; M.pose_(c, 60, 256, M.Q(G[(i+1) % 3]), 'S'); o.paste(c, (X, Y)); ecrit(o, X+8, Y+8, f"{k}. {s['nom']}")
    return o
# ─── la roche ───
def strates(L=320, h=80, g=2):
    """des bancs couchés : le dessus au jour, le creux noir dessous, cassés de travers de loin en loin"""
    r = random.Random(g); P = hx('20222e 2c3040 3c4254 626a7c 8e96a2 b8bec6'); a = np.zeros((h, L, 3), int)+P[1]; y = -4; k = 0
    while y < h:
        H = (15, 9, 19, 12, 16, 10)[k % 6]; x = -r.randint(0, 40); k += 1
        while x < L:
            l = r.randint(34, 88); dy = r.randint(-2, 2); av = r.choice((0, 0, 1, -1))
            for X in range(max(0, x), min(L, x+l)):
                w = dy+(1 if (X-x) > l*.55 else 0)+(1 if X-x < 3 or x+l-X < 4 else 0)
                for j in range(H):
                    Y = y+w+j
                    if not 0 <= Y < h: continue
                    u = j/H; c = 4 if j < 2 else 3 if u < .42+.12*((X-x)/l) else 2; c += av; c = 0 if j >= H-2 else c-1 if j == H-3 else c
                    if X-x < 2: c = 0 if X == x else 1
                    elif x+l-X < 4 and c > 1: c += 1
                    a[Y, X] = P[max(0, min(5, c))]
            x += l
        y += H
    return a
def orgues(L=320, h=80, g=4):
    """des colonnes debout : une face à l'ombre, une face claire, une arête au jour ; elles s'arrêtent à des hauteurs différentes"""
    r = random.Random(g); P = hx('20222e 2c3040 3c4254 626a7c 8e96a2 b8bec6'); a = np.zeros((h, L, 3), int)+P[1]; x = 0
    while x < L:
        l = min(L-x, r.choice((17, 24, 31, 20, 14))); l = L-x if L-x-l < 9 else l; top = r.choice((0, 0, 6, 12, 20)); av = r.choice((0, 0, 0, -1)); f = [r.randint(18, 40), r.randint(48, 72)]
        for i in range(l):
            u = i/l; c = 0 if i == 0 else 2 if u < .4 else 3 if u < .8 else 4 if i < l-1 else 3
            for j in range(top, h):
                q = c+av if c else 0; q = 4+(u > .5) if top and j-top < 4 and c else q
                if c and any(abs(j-F-(1 if u > .5 else 0)) < 1 for F in f): q = 0
                elif c and any(j-F-(1 if u > .5 else 0) == 1 for F in f): q += 1
                a[j, x+i] = P[max(0, min(5, q))]
        x += l
    return a
def plaques(L=320, h=80, g=9):
    """de grandes plaques cassées à arêtes vives : chacune prend la lumière à sa façon, un éclat au bord, des petites dans les coins"""
    r = random.Random(g); P = hx('20222e 2c3040 3c4254 626a7c 8e96a2 b8bec6'); Y, X = np.mgrid[:h, :L].astype(float); G = [(x+r.uniform(-10, 10), y+r.uniform(-8, 8)) for x0, y in ((0, 10), (27, 42), (6, 74)) for x in range(x0, L-10, 54)]; G += [(r.uniform(0, L), r.uniform(0, h)) for _ in range(7)]
    d = np.array([np.hypot(np.abs((X-x+L/2) % L-L/2), (Y-y)*1.15) for x, y in G]); o = np.sort(d, 0); q = d.argmin(0); J = o[1]-o[0]; I = np.zeros((h, L), int)
    for k, (x, y) in enumerate(G):
        m = q == k; dx = (X-x+L/2) % L-L/2; dy = Y-y; an = r.uniform(-.5, .9); s = dx*math.cos(an)*.8-dy*math.sin(an+.9); s = (s-s[m].min())/max(1, np.ptp(s[m])); base = r.choice((2, 2, 3, 3)); I[m] = base+(s[m] > .56)+(s[m] > .86)-(s[m] < .2)
        s2 = dx*.5-dy; b = m & (J < 4.2) & (s2 > 0); I[b] = np.minimum(5, I[b]+1)
    for _ in range(20):      # des cassures fines dans les grandes plaques
        x, y, l, p = r.uniform(0, L), r.uniform(6, h-6), r.randint(7, 17), r.choice((-.5, .35, .8))
        for i in range(l):
            u, v = int(x+i) % L, int(y+i*p)
            if 0 <= v < h and J[v, u] > 3: I[v, u] = max(0, I[v, u]-2)
    I[J < 1.7] = 0; return np.array(P)[I]
def cassee(L=300, h=80): n = lire('pieces/parois.png'); return np.roll(n[470:550, 0:300], 127, 1)
def decor(): import kit_falaise as KF; return KF.rochers()
def terre():
    f = os.path.join(ART, 'kit', 'matieres', 'terre.png'); return np.array(Image.open(f).convert('RGB')).astype(int)
ROCHES = {'1': ('Roche cassée', cassee), '2': ('Les rochers du décor', decor), '3': ('En bancs couchés', strates), '4': ('En colonnes', orgues), '5': ('Grandes plaques', plaques), '6': ('Terre et cailloux', terre)}
def planche_roche():
    import monde as M, kit_falaise as KF
    from paysages import Lieu
    CW, CH = 310, 262; o = Lieu((CW*2)//16+2, (CH*3)//16+2).rend().convert('RGBA').crop((0, 0, CW*2, CH*3)); G = ('hugo_ferrand', 'guillemette_sillon', 'alan_comptoir')
    for i, (k, (nom, f)) in enumerate(ROCHES.items()):
        X, Y = i % 2*CW, i//2*CH; c = o.crop((X, Y, X+CW, Y+CH)); KF.butte(c, [(50, 40), (160, 26), (270, 44), (286, 100), (262, 120), (180, 158), (90, 156), (30, 122), (30, 70)], pas=(150, 200), g=1, tex=f()); M.pose_(c, 205, 92, M.Q(G[i % 3]), 'S'); M.pose_(c, 246, 244, M.Q(G[(i+1) % 3]), 'O'); o.paste(c, (X, Y)); ecrit(o, X+8, Y+8, f'{k}. {nom}')
    return o
def doubles(a):
    """le contrôle : où un trait noir est-il épais de deux pixels ? (des carrés de quatre pixels noirs)"""
    a = np.array(a); n = (a[..., :3].astype(int).sum(-1) == 0) & (a[..., 3] > 0); q = n[:-1, :-1] & n[1:, :-1] & n[:-1, 1:] & n[1:, 1:]; return [(int(x), int(y)) for y, x in zip(*np.nonzero(q))]
if __name__ == '__main__':
    if 'controle' in sys.argv:
        for k, s in {**B_, **S_}.items(): T, tx, ty = tour(s); c = np.zeros((262, 310, 4), int); colle(c, mur(s, 100, 2, (0, 91)), 22, 134); colle(c, mur(s, 100, 7, (9, 100)), 188, 134); colle(c, T.astype(int), 155-tx, 246-ty); print(k, doubles(c))
        sys.exit()
    for n, f in (('styles-mur', planche), ('variantes-B', lambda: planche(B_)), ('styles-roche', planche_roche)):
        if len(sys.argv) < 2 or n in sys.argv: f().convert('RGB').save(os.path.join(ART, 'kit', n+'.png')); print(n)
