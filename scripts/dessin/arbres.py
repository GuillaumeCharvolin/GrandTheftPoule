"""Les arbres de l'île, dessinés à la taille du PNJ de base (28 px). La lumière vient d'en haut à droite.
Un arbre = un tronc et ses branches (`bois`), puis des touffes posées du fond vers l'avant (`touffe`) ; une touffe est faite de feuilles, et c'est
la feuille entière qui est claire ou sombre : le bord d'un ton suit donc les feuilles. `python3 scripts/dessin/arbres.py` → art/patrons/arbres-1.png à -4 (les variantes) et arbres-zones.png"""
import sys; sys.dont_write_bytecode = True
import math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'patrons')
hx = lambda s, a=255: tuple(int(s[i:i+2], 16) for i in (0, 2, 4))+(a,)
gam = lambda s: [hx(c) for c in s.split()]
N = (0, 0, 0, 255); W, H, CX, SOL = 112, 128, 56, 116
# du plus sombre au plus clair
VERT = gam('00300c 005216 0a7a22 34a02c'); SAPIN = gam('00241c 00402c 0a5e3a 2c8048'); PIN = gam('0c3410 1c5418 3a7c1e 74a42c')
BOULEAU = gam('1c4a10 3c7414 6ca01c a8c83c'); NOIR = gam('10142c 1e2644 344268 5c74a0')
ECORCE = gam('3c1c08 62340f 8a5220 b47a3c'); ROUX = gam('4c1c0c 803414 b05424 dc8444'); BLANC = gam('686c78 a4a8b0 dcdcd8 ffffff'); MORT = gam('1c1424 34283c 544458 7c6c7c')
FEUILLES = {'ronde': ((1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2), (2, 2)), 'petite': ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)),
            'aiguille': ((1, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (2, 2), (3, 2)), 'pendante': ((1, 0), (0, 1), (1, 1), (0, 2), (1, 2), (0, 3))}

def voisins(p): x, y = p; return (x+1, y), (x-1, y), (x, y+1), (x, y-1)
def trait(im, plein, dedans=None):
    """le contour noir, autour d'une forme"""
    px = im.load()
    for p in plein:
        for q in voisins(p):
            if q not in plein and 0 <= q[0] < W and 0 <= q[1] < H: px[q] = N

def bois(im, chemins, tons, rides=0, g=0, taches=0):
    """un tronc, ses branches et ses racines : des lignes brisées (x, y, demi-épaisseur) ; la lumière tourne autour du bois"""
    r = random.Random(g); plein = {}
    for ch in chemins:
        for (x0, y0, a), (x1, y1, b) in zip(ch, ch[1:]):
            n = int(max(abs(x1-x0), abs(y1-y0))*3)+1; L = math.hypot(x1-x0, y1-y0) or 1; nx, ny = -(y1-y0)/L, (x1-x0)/L
            if nx*1-ny*.6 < 0: nx, ny = -nx, -ny
            for k in range(n+1):
                t = k/n; w = a+(b-a)*t; m = int(w*4)+1
                for j in range(-m, m+1):
                    s = j/m; x, y = x0+(x1-x0)*t+nx*w*s, y0+(y1-y0)*t+ny*w*s
                    plein[(round(x), round(y))] = (s, w)
    trait(im, plein); px = im.load()
    for (x, y), (s, w) in plein.items():
        c = 0 if s < -.55 else 1 if s < .05 else 2 if s < .62 or w < 1.6 else 3
        if (x, y) not in plein or not (0 <= x < W and 0 <= y < H): continue
        px[x, y] = tons[c]
    gros = [p for p, (s, w) in plein.items() if w > 2.5 and abs(s) < .75]; gros.sort()
    for _ in range(rides):      # l'écorce : quelques fentes le long du tronc
        x, y = r.choice(gros); l = r.randint(3, 6)
        for k in range(l):
            if (x, y+k) in plein and plein[(x, y+k)][1] > 2.5: px[x, y+k] = tons[max(0, tons.index(px[x, y+k])-1)] if px[x, y+k] in tons else px[x, y+k]
    for k in range(taches):     # le bouleau : des entailles noires, d'un bord ou de l'autre
        y = SOL-8-k*5-r.randint(0, 2); bord = sorted(x for x, yy in plein if yy == y and plein[(x, yy)][1] > 1.5)
        if len(bord) < 3: continue
        l = r.randint(1, max(1, len(bord)//2)); xs = bord[:l] if k % 2 else bord[-l:]
        for x in xs: px[x, y] = hx('282830')
        if l > 2: px[xs[0 if k % 2 else -1], y+1] = hx('282830')
    return plein

def propre(T, mini=6):
    """les feuilles d'un même ton se tiennent : ni trou, ni entaille d'un pixel, ni petit éclat perdu"""
    gros = {(x+i, y+j) for x, y in T for i in (-1, 0, 1) for j in (-1, 0, 1)}
    for p in gros-set(T):
        if all((p[0]+i, p[1]+j) in gros for i in (-1, 0, 1) for j in (-1, 0, 1)): T[p] = min(T[q] for q in ((p[0]+i, p[1]+j) for i in (-1, 0, 1) for j in (-1, 0, 1)) if q in T)
    if T:      # un trou enfermé dans le feuillage se remplit de feuilles sombres
        x0, x1, y0, y1 = min(q[0] for q in T)-1, max(q[0] for q in T)+1, min(q[1] for q in T)-1, max(q[1] for q in T)+1; dehors, pile = {(x0, y0)}, [(x0, y0)]
        while pile:
            for q in voisins(pile.pop()):
                if q not in T and q not in dehors and x0 <= q[0] <= x1 and y0 <= q[1] <= y1: dehors.add(q); pile.append(q)
        for x in range(x0, x1+1):
            for y in range(y0, y1+1):
                if (x, y) not in T and (x, y) not in dehors: T[(x, y)] = 0
    for _ in range(3):
        vus = set()
        for p in sorted(T):
            if p in vus: continue
            tas, pile, bord = {p}, [p], []
            while pile:
                for q in voisins(pile.pop()):
                    if q not in T or q in tas: continue
                    if T[q] == T[p]: tas.add(q); pile.append(q)
                    else: bord.append(T[q])
            vus |= tas
            if len(tas) < mini and bord:
                c = max(sorted(set(bord)), key=bord.count)
                for q in tas: T[q] = c

def feuillage(im, touffes, tons, feuille='ronde', g=0, pas=(3, 2), plat=1., ombre=3, sur=None):
    """des touffes (x, y, rayon x, rayon y), du fond vers l'avant ; chacune fait de l'ombre sur celles de derrière"""
    r = random.Random(g); T = {}; F = FEUILLES[feuille]
    for cx, cy, rx, ry in touffes:
        neuf = {}; fs = []
        y = -ry
        while y <= ry:
            x = -rx+r.random()*pas[0]
            while x <= rx:
                u, v = (x+r.uniform(-.8, .8))/rx, (y+r.uniform(-.6, .6))/ry
                if u*u+v*v <= 1: fs.append((v, u, cx+u*rx, cy+v*ry))
                x += pas[0]
            y += pas[1]
        for v, u, x, y in sorted(fs, reverse=True):      # les feuilles du haut recouvrent celles du bas
            l = u*.5-v*plat+r.uniform(-.13, .13); c = 3 if l > .74 else 2 if l > .12 else 1 if l > -.5 else 0
            for i, j in F: neuf[(round(x)+i-1, round(y)+j-1)] = c
        for (x, y) in list(T):      # l'ombre de la touffe sur ce qu'elle cache à moitié
            if (x, y) not in neuf and any((x+d, y-e) in neuf for d, e in ((0, 1), (0, ombre), (1, 1), (1, ombre))): T[(x, y)] = max(0, T[(x, y)]-1)
        T.update(neuf)
    # ni trou d'un pixel, ni pixel qui dépasse seul
    for _ in range(2):
        for x in range(1, W-1):
            for y in range(1, H-1):
                v = [T[q] for q in voisins((x, y)) if q in T]
                if (x, y) not in T and len(v) >= 3: T[(x, y)] = min(v)
                elif (x, y) in T and len(v) <= 1: del T[(x, y)]
    propre(T)
    if sur:      # le bois sous le feuillage est à l'ombre
        px = im.load()
        for (x, y) in sur:
            if any((x, y-k) in T for k in (1, 2, 3, 4)) and (x, y) not in T and px[x, y][:3] != (0, 0, 0): px[x, y] = tuple(int(c*.62) for c in px[x, y][:3])+(255,)
    trait(im, T); px = im.load()
    for (x, y), c in T.items():
        if 0 <= x < W and 0 <= y < H: px[x, y] = tons[c]
    return T

def neuve(l, h=5, dx=0):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); x0, x1, y0, y1 = CX-l+dx, CX+l+dx, SOL-h, SOL+h; k = h-1
    d.polygon([(x0+k, y0), (x1-k, y0), (x1, y0+k), (x1, y1-k), (x1-k, y1), (x0+k, y1), (x0, y1-k), (x0, y0+k)], fill=(0, 0, 0, 120)); return im

def pose(tronc, devant=(), fond=(), tons=VERT, ecorce=ECORCE, feuille='ronde', ombre=(26, 7, 0), fentes=9, taches=0, creux=None, fruits=(), champi=(), derriere=None, pas=(3, 2), plat=1., creuse=3, pf=None, g=(3, 5, 11), dx=0):
    """un arbre décrit depuis son pied : tout est (à droite, en haut, taille…)"""
    im = neuve(*ombre); X = CX+dx; bas = lambda l: [(X+q[0], SOL-q[1])+tuple(q[2:]) for q in l]
    if fond: feuillage(im, bas(fond), derriere or [tons[0], tons[0], tons[1], tons[1]], feuille, g[0], pf or pas)
    t = bois(im, [bas(c) for c in tronc], ecorce, fentes, g[1], taches)
    if creux:
        d = ImageDraw.Draw(im); (x, y), l, h = bas([creux[:2]])[0], creux[2], creux[3]; d.ellipse((x, y, x+l, y+h), fill=N); d.line((x+l, y+1, x+l+1, y+h-1), fill=ecorce[3])
    if devant: feuillage(im, bas(devant), tons, feuille, g[2], pas, plat, creuse, t)
    px = im.load()
    for x, y in [(X+f[0], SOL-f[1]) for f in champi]:      # un champignon en étagère sur l'écorce : bombé dessus, sombre dessous
        for j, l in enumerate(('.###.', '#crr#', 'crrrs', '#bbb#', '.###.')):
            for i, c in enumerate(('#' if 0 < j < 4 and l[0] != '#' else '')+l+('#' if 0 < j < 4 and l[-1] != '#' else '')):
                if c != '.': px[x+i-(1 if j == 2 else 0), y+j] = {'#': N, 'c': hx('ffd890'), 'r': hx('e0782c'), 's': hx('a84414'), 'b': hx('7c3010')}[c]
    for x, y, *r in [(X+f[0], SOL-f[1])+tuple(f[2:]) for f in fruits]:      # une pomme : trois tons, un éclat
        c = r[0] if r else gam('8c0c08 d8241c ff9c80')
        for i in range(-1, 3):
            for j in range(-1, 3):
                if (i in (0, 1) or j in (0, 1)) and px[x+i, y+j][3]: px[x+i, y+j] = c[0]
        px[x, y] = px[x+1, y] = px[x, y+1] = c[1]; px[x+1, y] = c[2]
    return im
def pied(l, w, h=6, r=None): r = r or l; return [[(-w*.5, h, w*.56), (-l*.6, 1, w*.38), (-l, -1, .8)], [(w*.4, h, w*.56), (r*.6, 1, w*.38), (r, -2, .8)]]

def resineux(etages, tronc=26, large=4.4, tons=SAPIN, fleche=4, g=4, ombre=(20, 6, 0), manque=(), ecorce=ECORCE):
    """des branches une à une, étage par étage, du bas vers le haut ; `tronc` : la hauteur dégagée, pour la hache. Un étage : (haut, demi-largeur, hauteur)"""
    im = neuve(*ombre); x, y = CX, SOL; r = random.Random(g); haut_ = max(e[0] for e in etages)
    t = bois(im, [[(x, y-1, large), (x, y-9, large*.84), (x, y-haut_+6, large*.4)], [(x-1, y-5, large*.6), (x-7, y, 1.5), (x-10, y+1, .7)], [(x+1, y-5, large*.6), (x+7, y+1, 1.5), (x+10, y+2, .7)]], ecorce, 7, 2)
    T = {}
    for e, (haut, l, h) in enumerate(etages):
        haut = y-haut; neuf = {}; n = 7 if l > 13 else 5 if l > 8 else 3
        for k in sorted(range(n), key=lambda k: -abs(k-(n-1)/2)):      # les branches de côté d'abord, celles de devant par-dessus
            if (e, k) in manque: continue
            a = (k-(n-1)/2)/((n-1)/2); bx, by = x+a*l+r.uniform(-1, 1), haut+h*(1-.3*a*a)+r.uniform(-1, 1); m = 26
            for i in range(m+1):
                s = i/m; px_, py = x+(bx-x)*s, haut+(by-haut)*(s**(.8 if abs(a) > .3 else 1)); w = (1.6+3.6*math.sin(min(1, s*1.2)*math.pi*.6))*(1 if s < .7 else (1-s)/.3)*min(1.05, .75+l*.012)
                for j in range(-6, 7):
                    if abs(j) <= w+.2:
                        q = (round(px_+j), round(py)); lum = a*.42+j/6*.5-abs(s-.42)*1.5+.42-(.5 if s > .72 else 0)
                        neuf[q] = 3 if lum > .55 else 2 if lum > .08 else 1 if lum > -.42 else 0
        for q in list(T):
            if q not in neuf and any((q[0]+d, q[1]-f) in neuf for d, f in ((0, 1), (0, 2), (0, 3), (1, 2))): T[q] = max(0, T[q]-(2 if (q[0], q[1]-1) in neuf else 1))
        T.update(neuf)
    for k in range(fleche): T[(x, y-haut_-3+k)] = 2
    px = im.load()
    for (a, b) in t:
        if any((a, b-k) in T for k in range(1, 6)) and (a, b) not in T and px[a, b][:3] != (0, 0, 0): px[a, b] = tuple(int(c*.6) for c in px[a, b][:3])+(255,)
    for q in [q for q in T if sum(v in T for v in voisins(q)) <= 1 and q[1] > y-haut_+3]: del T[q]
    propre(T, 5); trait(im, T); px = im.load()
    for q, c in T.items():
        if 0 <= q[0] < W and 0 <= q[1] < H: px[q] = tons[c]
    return im

ROUILLE = gam('4c1400 8c2c00 c85408 f08c20'); OR = gam('5c3400 a06400 d89808 ffd438'); ROUGE = gam('48040c 80101c b8242c e8584c'); NEIGE = gam('00241c 0c4a3c 94b8d4 f4fcff'); BLEUTE = gam('08262c 144448 2c6c6c 60a098')
NUIT = gam('06141c 0c2430 163a44 2c5c60'); MARAIS = gam('18220e 2e3e1a 50622a 86964a'); VASE = gam('20180c 3c3018 5c4c2c 847048')
SOMBRE = gam('081c14 10301c 1c4c28 3c7440'); MAUVE = gam('240c30 40184c 682c70 9c549c'); OLIVE = gam('283818 48582c 748450 a8b880'); SAULE = gam('1c3c0c 34601c 5c9028 98c044'); PEUPLIER = gam('103c14 1c6420 3c9428 7cc83c'); GRIS = gam('302c28 58504a 847a70 b4a89c')
def tronc_chene(h, w, l=15): return [[(-1, 1, w), (-1, 9, w*.85), (0, h*.65, w*.78), (-1, h, w*.78), (0, h+12, w*.55)]]+pied(l, w)+[[(0, 4, w*.5), (1, -3, 1.6)]]
P5 = [[(2, 1, 6.4), (1, 9, 5), (-4, 20, 4.4), (-3, 31, 4), (4, 42, 3.4), (5, 54, 2.4), (0, 66, 1.4), (2, 74, .7)], [(-4, 27, 2.8), (-14, 36, 2.2), (-20, 47, 1.6), (-27, 50, .8)], [(-19, 45, 1.3), (-19, 57, .7)], [(3, 41, 2.4), (15, 45, 2), (21, 55, 1.4), (28, 58, .7)], [(19, 51, 1.2), (17, 63, .7)],
      [(5, 54, 1.4), (12, 66, .8)], [(0, 62, 1.2), (-8, 70, .7)], [(0, 6, 3.4), (-8, 2, 2.4), (-17, -1, 1)], [(4, 6, 3.4), (12, 1, 2.2), (19, 1, .9)], [(2, 4, 3), (4, -4, 1.4)]]
F5 = [(-21, 62, 10, 7), (-29, 55, 10, 6), (-16, 55, 9, 5), (18, 70, 11, 7), (29, 62, 10, 6), (19, 62, 8, 4), (2, 84, 13, 7), (-10, 77, 11, 6), (8, 77, 9, 5)]
tordu = lambda **k: pose(**{**dict(tronc=P5, devant=F5, tons=NOIR, ecorce=MORT, ombre=(24, 6, 0), fentes=12, creux=(-5, 26, 4, 7), creuse=2, g=(0, 7, 6)), **k})
P1 = [[(-1, 1, 6.4), (-1, 9, 5.4), (0, 22, 5), (-1, 32, 5), (0, 46, 3.6)], [(-2, 28, 3.4), (-10, 38, 2.6), (-15, 46, 1.8)], [(1, 26, 3.4), (10, 37, 2.6), (16, 46, 1.8)], [(-3, 6, 3.6), (-9, 1, 2.4), (-15, -1, .8)], [(2, 6, 3.6), (9, 1, 2.4), (14, -2, .8)], [(0, 4, 3), (1, -3, 1.6)]]
F1 = [(-3, 85, 15, 9), (12, 80, 14, 10), (-17, 75, 14, 10), (25, 66, 12, 10), (-27, 60, 12, 9), (2, 70, 17, 11), (-13, 56, 13, 8), (16, 55, 14, 8), (1, 50, 9, 5)]; D1 = [(-16, 50, 13, 9), (16, 51, 13, 9), (0, 47, 14, 9)]
chene = lambda **k: pose(**{**dict(tronc=P1, devant=F1, fond=D1), **k})
D3 = [(22, 60, 11, 5)]
P3 = [[(0, 1, 4.4), (0, 10, 3.6), (3, 28, 3.2), (8, 46, 2.8), (8, 64, 2.2), (5, 78, 1.4)], [(7, 42, 2), (15, 51, 1.5), (22, 56, 1)], [(8, 54, 1.8), (-3, 60, 1.4), (-11, 62, 1)], [(-2, 4, 2.4), (-7, 0, 1.4), (-10, -1, .7)], [(2, 4, 2.4), (7, -1, 1.4)]]
F3 = [(-13, 65, 13, 6), (24, 62, 13, 6), (18, 80, 13, 6), (-2, 83, 15, 7), (8, 90, 14, 6), (7, 74, 9, 4)]
pin = lambda **k: pose(**{**dict(tronc=P3, devant=F3, fond=D3, derriere=PIN[:3]+PIN[2:3], tons=PIN, ecorce=ROUX, feuille='aiguille', ombre=(18, 5, -3), pas=(4, 2), plat=1.1, creuse=2, g=(2, 6, 8), dx=-6), **k})
P4 = [[(-1, 1, 3.4), (-1, 8, 2.7), (1, 30, 2.4), (0, 52, 2), (1, 70, 1.2)], [(1, 34, 1.6), (8, 46, 1.2), (11, 56, .8)], [(0, 42, 1.5), (-7, 52, 1.1), (-10, 60, .7)], [(-2, 3, 1.8), (-6, 0, 1)], [(0, 3, 1.8), (5, -1, 1)]]
F4 = [(2, 90, 8, 9), (-6, 80, 9, 9), (10, 78, 9, 10), (-12, 68, 8, 11), (3, 70, 9, 9), (15, 63, 7, 11), (-15, 55, 6, 9), (-3, 60, 7, 8)]; D4 = [(-10, 52, 9, 12), (11, 54, 10, 13), (0, 56, 9, 9)]
bouleau = lambda **k: pose(**{**dict(tronc=P4, devant=F4, fond=D4, tons=BOULEAU, ecorce=BLANC, feuille='pendante', ombre=(17, 5, 0), fentes=0, taches=9, plat=.95, derriere=gam('0c2c10 0c2c10 1c4410 1c4410'), g=(5, 3, 9)), **k})

def pleut(l, h, haut, n, r=2):
    """des rameaux qui tombent (saule, bouleau pleureur) : des touffes étroites et longues, de plus en plus courtes vers le milieu"""
    q = random.Random(r); return [(round(-l+2*l*k/(n-1)), haut-h*.5-q.randint(0, 5)-(0 if k in (0, n-1) else 5), 4.6, h*.5+q.randint(-2, 3)) for k in sorted(range(n), key=lambda k: (k % 2, k))]

ESPECES = [
 ('Le chêne', [
  ('comme avant', lambda: chene()),
  ('vieux, énorme', lambda: pose(tronc_chene(24, 9.4, 22)+[[(-3, 22, 4.6), (-15, 33, 3.4), (-26, 41, 2)], [(3, 20, 4.6), (15, 32, 3.4), (27, 42, 2)]], [(-6, 78, 18, 10), (14, 76, 17, 10), (-30, 64, 15, 10), (32, 65, 15, 10), (-12, 65, 17, 10), (13, 63, 18, 10), (-37, 50, 12, 8), (38, 51, 12, 8), (-20, 49, 14, 7), (20, 48, 14, 7), (0, 51, 13, 7)], [(-24, 44, 15, 8), (24, 45, 15, 8), (0, 45, 18, 8)], ombre=(36, 8, 0), fentes=18, creux=(-5, 19, 5, 8))),
  ('jeune', lambda: pose([[(0, 1, 3.6), (0, 8, 2.8), (0, 24, 2.4), (1, 40, 1.8)], [(0, 24, 1.6), (-6, 33, 1.2), (-9, 38, .8)], [(0, 22, 1.6), (7, 32, 1.2), (10, 38, .8)]]+pied(8, 3.2, 4), [(-2, 62, 11, 7), (9, 55, 10, 7), (-11, 52, 10, 7), (1, 48, 12, 7), (-7, 41, 8, 4), (9, 42, 8, 5)], [(0, 39, 12, 5)], ombre=(16, 5, 0), fentes=4)),
  ('haut, deux étages', lambda: pose([[(0, 1, 5.4), (-1, 9, 4.4), (1, 30, 4), (-1, 52, 3.2), (1, 76, 2)], [(0, 36, 2.6), (11, 44, 2), (20, 50, 1.2)], [(0, 42, 2.6), (-10, 50, 2), (-18, 56, 1.2)]]+pied(13, 4.6), [(0, 99, 13, 8), (-12, 90, 12, 8), (13, 89, 12, 8), (1, 83, 14, 8), (-20, 62, 12, 7), (22, 57, 12, 7), (-12, 54, 9, 5), (14, 50, 9, 5)], [(0, 76, 12, 7)], ombre=(22, 6, 0))),
  ('ajouré', lambda: pose([[(0, 1, 6), (0, 9, 5), (-2, 22, 4.6), (2, 38, 3.6), (0, 56, 2.6), (3, 74, 1.4)], [(-2, 24, 3.2), (-14, 36, 2.4), (-26, 46, 1.4)], [(2, 34, 3), (14, 42, 2.2), (26, 54, 1.4)], [(1, 54, 2), (-9, 64, 1.4), (-14, 72, 1)]]+pied(15, 5.4)+[[(0, 4, 3), (2, -3, 1.6)]], [(-28, 54, 13, 8), (-20, 47, 9, 5), (28, 62, 13, 8), (20, 55, 9, 5), (6, 85, 14, 8), (-14, 78, 12, 8), (3, 76, 10, 5)])),
  ('automne', lambda: chene(tons=ROUILLE)),
 ]),
 ('Le sapin', [
  ('le même, dégagé en bas', lambda: resineux([(48, 25, 22), (59, 21.5, 20), (70, 18, 19), (81, 14, 17), (91, 10, 15), (99, 6.5, 12)])),
  ('élancé', lambda: resineux([(46, 16, 18), (56, 15, 17), (66, 13.5, 17), (76, 11.5, 16), (86, 9, 15), (95, 7, 13), (103, 5, 11)], large=3.6, ombre=(15, 5, 0), g=7)),
  ('large', lambda: resineux([(50, 33, 24), (63, 27, 23), (76, 20, 21), (88, 12, 17)], large=5.4, ombre=(28, 7, 0), g=9)),
  ('vieux, il lui manque des branches', lambda: resineux([(44, 21, 15), (57, 24, 16), (70, 17, 16), (80, 14, 15), (91, 9, 15), (98, 6, 11)], large=4.8, manque=((0, 1), (0, 2), (0, 3), (0, 5), (1, 0), (1, 5), (2, 6)), tons=BLEUTE, g=12, ombre=(20, 6, 0), ecorce=GRIS)),
  ('jeune', lambda: resineux([(36, 16, 15), (45, 13, 14), (54, 9.5, 13), (62, 6, 11)], large=3, ombre=(13, 4, 0), g=5)),
  ('sous la neige', lambda: resineux([(48, 25, 22), (59, 21.5, 20), (70, 18, 19), (81, 14, 17), (91, 10, 15), (99, 6.5, 12)], tons=NEIGE, g=3)),
 ]),
 ('Le pin', [
  ('comme avant', lambda: pin()),
  ('parasol', lambda: pin(fond=(), tronc=[[(0, 1, 4.6), (0, 10, 3.8), (-2, 34, 3.2), (0, 60, 2.8)], [(0, 54, 2.2), (-13, 66, 1.6), (-22, 72, 1)], [(0, 52, 2.2), (13, 65, 1.6), (22, 72, 1)], [(0, 58, 2), (2, 72, 1.4)]]+pied(10, 4), devant=[(-10, 88, 17, 6), (12, 88, 17, 6), (-26, 79, 15, 6), (27, 79, 15, 6), (0, 80, 20, 7), (-13, 73, 12, 4), (14, 73, 12, 4)], dx=0, ombre=(22, 6, 0))),
  ('couché par le vent', lambda: pin(fond=(), tronc=[[(0, 1, 4.6), (1, 10, 3.8), (8, 26, 3.2), (20, 40, 2.8), (30, 52, 2), (38, 60, 1.2)], [(10, 28, 2), (12, 42, 1.6), (18, 54, 1)], [(20, 40, 1.8), (32, 42, 1.4), (42, 46, .8)]]+pied(10, 4), devant=[(19, 59, 15, 6), (28, 53, 9, 4), (40, 66, 14, 6), (32, 61, 10, 4), (46, 50, 11, 5)], dx=-20, ombre=(20, 5, -14))),
  ('grand et droit', lambda: pin(fond=(), tronc=[[(0, 1, 4.8), (0, 10, 4), (0, 50, 3), (1, 84, 1.6)], [(0, 50, 1.8), (-11, 56, 1.2), (-15, 58, .8)], [(0, 58, 1.8), (12, 64, 1.2), (16, 66, .8)], [(0, 68, 1.6), (-10, 74, 1), (-13, 76, .7)]]+pied(11, 4.2), devant=[(-16, 60, 12, 5), (17, 68, 12, 5), (-12, 79, 12, 5), (10, 86, 11, 5), (-2, 97, 11, 6), (2, 90, 11, 4)], dx=0, ombre=(18, 5, 0))),
  ('deux troncs', lambda: pin(fond=(), tronc=[[(2, 1, 3.8), (4, 12, 3.2), (10, 36, 2.8), (18, 60, 2), (20, 72, 1.2)], [(-2, 1, 4), (-4, 12, 3.4), (-9, 34, 2.8), (-8, 56, 2.2), (-12, 78, 1.2)], [(-9, 44, 1.6), (-20, 54, 1), (-24, 56, .7)], [(-4, 5, 2.4), (-11, 0, 1.4)], [(3, 5, 2.4), (10, -1, 1.4)]], devant=[(-25, 60, 11, 5), (-14, 87, 14, 6), (-6, 80, 12, 5), (-20, 79, 10, 5), (21, 80, 13, 6), (28, 73, 11, 5), (15, 72, 11, 5)], dx=0, ombre=(20, 6, 0))),
  ('petit, noueux', lambda: pin(fond=(), tronc=[[(0, 1, 5), (-1, 8, 4.2), (-7, 18, 3.8), (-3, 28, 3.2), (6, 36, 2.6), (6, 46, 1.6)], [(-6, 20, 2.2), (-16, 28, 1.6), (-22, 32, 1)], [(4, 34, 2), (15, 37, 1.4), (20, 40, .8)]]+pied(12, 4.6), devant=[(-23, 38, 12, 5), (21, 45, 12, 5), (0, 57, 13, 6), (11, 53, 11, 5), (3, 50, 9, 4)], dx=2, ombre=(22, 6, 2))),
 ]),
 ('Le bouleau', [
  ('comme avant', lambda: bouleau()),
  ('trois troncs', lambda: bouleau(tronc=[[(0, 2, 2.6), (0, 30, 2.1), (1, 60, 1.4)], [(-2, 3, 2.6), (-7, 20, 2.1), (-14, 52, 1.3)], [(2, 3, 2.6), (8, 22, 2.1), (16, 52, 1.3)], [(-3, 4, 2), (-10, 0, 1)], [(3, 4, 2), (10, -1, 1)], [(0, 3, 2), (1, -3, 1.2)]], devant=[(1, 88, 10, 9), (-11, 78, 10, 10), (13, 77, 10, 10), (1, 72, 11, 10), (-19, 65, 9, 11), (21, 64, 9, 11), (-8, 60, 8, 8), (9, 59, 8, 8)], fond=[(-14, 54, 10, 9), (15, 54, 10, 9), (0, 56, 12, 9)], ombre=(21, 6, 0), taches=8)),
  ('fin et haut', lambda: bouleau(tronc=[[(0, 1, 3), (0, 8, 2.4), (-1, 44, 2), (1, 84, 1)], [(-1, 48, 1.3), (6, 58, 1), (8, 64, .7)], [(-1, 56, 1.3), (-7, 66, .9)], [(-1, 3, 1.6), (-5, 0, 1)], [(1, 3, 1.6), (5, -1, 1)]], devant=[(1, 100, 6, 8), (-5, 90, 7, 8), (7, 87, 7, 9), (-7, 77, 7, 9), (3, 77, 7, 8), (9, 69, 6, 9), (-3, 67, 6, 7)], fond=[(-6, 66, 7, 9), (7, 64, 7, 9)], ombre=(14, 4, 0), taches=11)),
  ('pleureur', lambda: bouleau(devant=[(0, 92, 10, 8), (-11, 86, 10, 8), (12, 86, 10, 8)]+pleut(21, 40, 86, 9), fond=[(-9, 56, 12, 14), (10, 56, 12, 14)], ombre=(21, 6, 0))),
  ('jeune', lambda: bouleau(tronc=[[(0, 1, 2.2), (0, 8, 1.8), (1, 34, 1.4), (0, 50, .9)], [(0, 26, 1), (6, 36, .7)], [(-1, 2, 1.2), (-4, 0, .8)], [(1, 2, 1.2), (4, -1, .8)]], devant=[(0, 62, 6, 7), (-5, 53, 7, 7), (6, 51, 7, 8), (-7, 43, 6, 7), (1, 44, 6, 6), (8, 41, 5, 7)], fond=[(0, 40, 9, 7)], ombre=(12, 4, 0), taches=6)),
  ('automne', lambda: bouleau(tons=OR, derriere=gam('5c3400 5c3400 8a5204 8a5204'))),
 ]),
 ("L'arbre tordu", [
  ('comme avant', lambda: tordu()),
  ('mort, sans feuilles', lambda: tordu(devant=[], ecorce=GRIS, tronc=P5+[[(-27, 50, .9), (-33, 58, .6)], [(28, 58, .9), (35, 66, .6)], [(17, 62, .8), (12, 72, .6)], [(2, 73, .9), (7, 84, .6)], [(-8, 70, .8), (-13, 80, .6)], [(-19, 56, .8), (-24, 66, .6)]])),
  ('vert très sombre', lambda: tordu(tons=SOMBRE)),
  ('penché, avec de la mousse', lambda: tordu(tronc=[[(0, 1, 6.4), (2, 9, 5.2), (9, 20, 4.4), (7, 33, 3.8), (-4, 44, 3.2), (-14, 54, 2.2), (-22, 66, 1.2)], [(6, 34, 2.6), (17, 44, 2), (22, 56, 1.4), (30, 62, .8)], [(-6, 46, 2), (0, 60, 1.4), (4, 70, .8)]]+pied(18, 6), devant=[(-24, 74, 13, 7), (-33, 66, 9, 6), (-14, 68, 10, 6), (5, 78, 13, 7), (12, 71, 9, 5), (30, 68, 12, 7), (21, 62, 9, 5), (-34, 57, 3, 9), (-25, 60, 2.6, 8), (11, 63, 2.6, 8), (34, 56, 3, 9), (25, 55, 2.6, 7)], tons=SOMBRE, creux=(4, 21, 4, 7), dx=2, ombre=(24, 6, 2))),
  ('trapu, grand creux', lambda: tordu(tronc=[[(0, 1, 10), (0, 12, 8.6), (1, 26, 8), (0, 34, 6.4)], [(-4, 30, 4.4), (-15, 40, 3), (-21, 52, 2), (-29, 56, 1)], [(3, 30, 4.4), (14, 42, 3), (16, 54, 2), (25, 62, 1)], [(0, 32, 3.4), (-3, 48, 2.2), (2, 62, 1.2)]]+pied(24, 9)+[[(1, 5, 4), (4, -4, 1.8)]], devant=[(-28, 63, 12, 7), (-18, 58, 9, 5), (1, 73, 14, 8), (-9, 66, 9, 5), (26, 69, 13, 7), (15, 62, 10, 5)], creux=(-5, 24, 8, 12), ombre=(32, 8, 0), fentes=20)),
  ('feuilles violettes', lambda: tordu(tons=MAUVE)),
 ]),
 ('De nouvelles espèces', [
  ('peuplier', lambda: pose([[(0, 1, 4), (0, 9, 3.2), (0, 50, 2.4), (0, 80, 1.2)]]+pied(9, 3.6, 5), [(0, 102, 5, 8), (-3, 92, 7, 9), (5, 86, 7, 10), (-5, 77, 8, 10), (5, 71, 8, 10), (-6, 61, 8, 10), (5, 55, 8, 10), (-3, 45, 8, 9), (5, 41, 6, 7)], tons=PEUPLIER, feuille='petite', ombre=(16, 5, 0), fentes=6)),
  ('saule pleureur', lambda: pose([[(0, 1, 6), (-1, 9, 5), (1, 24, 4.4), (0, 40, 3.6), (0, 58, 2.4)], [(-1, 34, 3), (-13, 48, 2), (-20, 58, 1.2)], [(1, 32, 3), (13, 46, 2), (20, 57, 1.2)]]+pied(15, 5.2), [(-5, 82, 17, 9), (13, 78, 16, 9), (2, 66, 16, 10), (-20, 71, 14, 9), (25, 69, 14, 9)]+pleut(35, 42, 70, 13, 4), [(-20, 42, 14, 15), (20, 42, 14, 15), (0, 50, 16, 12)], tons=SAULE, feuille='pendante', ombre=(34, 8, 0))),
  ('pommier', lambda: pose([[(0, 1, 4.6), (0, 8, 3.8), (-1, 20, 3.6), (0, 30, 3), (0, 42, 2.4)], [(-1, 22, 2.6), (-10, 32, 2), (-16, 38, 1.2)], [(0, 20, 2.6), (10, 31, 2), (16, 38, 1.2)]]+pied(11, 4), [(-4, 67, 14, 8), (12, 61, 13, 8), (-18, 55, 12, 8), (22, 50, 11, 8), (1, 53, 14, 8), (-13, 44, 12, 7), (11, 42, 13, 7)], [(0, 39, 15, 6)], tons=PEUPLIER, ombre=(24, 6, 0), fruits=[(-17, 57), (-8, 47), (3, 60), (14, 51), (24, 53), (6, 43), (-20, 45), (-6, 70), (16, 65)])),
  ('cyprès', lambda: pose([[(0, 1, 3.6), (0, 9, 3), (0, 50, 2)]]+pied(8, 3.2, 4), [(0, 100, 2, 6), (0, 96, 3.4, 7), (0, 90, 5, 9), (2, 82, 6.5, 11), (-2, 72, 7.5, 11), (3, 60, 8, 11), (-3, 50, 8.5, 11), (3, 40, 8.5, 9), (-3, 34, 7, 6)], tons=SOMBRE, feuille='pendante', ombre=(14, 5, 0), fentes=4)),
  ('érable rouge', lambda: pose([[(0, 1, 5), (0, 9, 4), (-1, 28, 3.6), (0, 46, 2.8), (1, 64, 1.6)], [(-1, 32, 2.4), (-10, 43, 1.8), (-18, 52, 1)], [(0, 30, 2.4), (11, 42, 1.8), (18, 51, 1)]]+pied(13, 4.4), [(0, 96, 9, 8), (-9, 86, 12, 9), (11, 84, 12, 9), (-20, 71, 12, 9), (21, 69, 13, 9), (1, 74, 14, 9), (-14, 58, 13, 8), (14, 57, 13, 8), (0, 55, 9, 6)], [(-10, 50, 12, 7), (11, 50, 12, 7)], tons=ROUGE, ecorce=GRIS, ombre=(23, 6, 0))),
  ('olivier', lambda: pose([[(-2, 1, 6), (-3, 9, 5), (-8, 20, 4), (-6, 32, 3), (-10, 44, 1.8)], [(3, 1, 5.4), (4, 10, 4.4), (10, 22, 3.2), (9, 34, 2.4), (14, 46, 1.4)], [(-8, 24, 2), (-19, 33, 1.4), (-24, 40, .8)]]+pied(16, 5.4), [(-9, 66, 13, 7), (9, 65, 13, 7), (-23, 54, 12, 7), (23, 55, 12, 7), (0, 56, 13, 7), (-26, 46, 9, 5), (-13, 47, 11, 5), (14, 47, 11, 5)], [(0, 47, 13, 6)], tons=OLIVE, ecorce=GRIS, feuille='petite', ombre=(26, 7, 0), fentes=16)),
 ]), ('Le marécage', [
  ('tordu, la mousse pend', lambda: tordu(tons=MARAIS, ecorce=VASE, devant=F5+[(-33, 47, 2.6, 8), (-26, 46, 2.6, 9), (-14, 48, 2.4, 6), (33, 53, 2.6, 9), (26, 54, 2.6, 7), (13, 64, 2.4, 7), (-14, 68, 2.4, 7)])),
  ('sur ses racines', lambda: pose([[(0, 22, 4.6), (1, 34, 4), (-2, 50, 3), (0, 66, 1.8)], [(0, 26, 3.4), (-9, 16, 2.4), (-13, 0, 1.4)], [(0, 26, 3.4), (9, 17, 2.4), (14, 1, 1.4)], [(-1, 28, 3), (-18, 16, 2), (-25, 1, 1.2)], [(1, 28, 3), (19, 17, 2), (26, 0, 1.2)], [(0, 24, 3), (-3, 12, 2), (-2, -3, 1.4)], [(1, 24, 2.6), (5, 12, 1.8), (6, -2, 1.2)], [(-1, 46, 2.2), (-13, 56, 1.5), (-18, 62, 1)], [(0, 42, 2.2), (13, 54, 1.5), (19, 61, 1)]], [(-20, 66, 13, 6), (21, 66, 13, 6), (0, 82, 15, 7), (-11, 75, 11, 6), (12, 75, 11, 6), (0, 71, 11, 5)], tons=MARAIS, ecorce=VASE, ombre=(32, 7, 0), fentes=6)),
  ('le pied enflé', lambda: pose([[(0, 0, 11), (0, 6, 9), (0, 16, 5.6), (1, 30, 4), (0, 60, 3), (0, 88, 1.6)], [(0, 54, 2), (-12, 60, 1.4), (-19, 60, .8)], [(0, 60, 2), (13, 68, 1.4), (20, 68, .8)], [(0, 74, 1.6), (-10, 80, 1)], [(-5, 8, 4), (-15, 0, 1.6)], [(5, 8, 4), (15, -1, 1.6)], [(0, 6, 4), (0, -4, 1.8)]], [(-18, 62, 11, 5), (-24, 53, 2.6, 8), (-16, 53, 2.6, 9), (-10, 55, 2.4, 6), (19, 70, 11, 5), (25, 61, 2.6, 8), (17, 60, 2.6, 9), (11, 62, 2.4, 6), (-10, 84, 11, 5), (-15, 76, 2.4, 7), (4, 97, 10, 7), (9, 88, 8, 5)], tons=SOMBRE, ecorce=VASE, ombre=(28, 7, 0), fentes=16)),
  ('mort, des champignons', lambda: tordu(devant=[(-24, 53, 8, 4), (-29, 45, 2.4, 6), (-21, 46, 2.4, 7), (19, 64, 7, 4), (23, 57, 2.4, 6)], tons=MARAIS, ecorce=VASE, champi=[(-3, 18), (-7, 11), (-1, 38)], creux=None, tronc=P5+[[(28, 58, .9), (35, 66, .6)], [(2, 73, .9), (7, 84, .6)], [(-8, 70, .8), (-13, 80, .6)]])),
  ('cassé', lambda: pose([[(0, 1, 8), (0, 9, 6.6), (-1, 26, 6), (0, 40, 5.4)], [(-4, 38, 1.8), (-5, 52, .7)], [(0, 38, 2), (1, 47, .7)], [(4, 38, 1.8), (5, 57, .7)], [(4, 26, 2.6), (15, 34, 1.8), (22, 45, 1)], [(-5, 20, 2), (-13, 25, 1.2), (-16, 31, .7)]]+pied(20, 7)+[[(0, 5, 3.6), (3, -4, 1.6)]], [(22, 50, 9, 5), (17, 45, 6, 3), (26, 42, 2.4, 6)], tons=MARAIS, ecorce=VASE, champi=[(-6, 14), (0, 25)], ombre=(27, 7, 0), fentes=16)),
  ('saule du marais', lambda: pose([[(0, 1, 6), (-3, 9, 5), (-6, 24, 4.2), (-1, 40, 3.4), (4, 60, 2.2)], [(-4, 34, 2.8), (-16, 46, 2), (-22, 58, 1.2)], [(0, 40, 2.6), (13, 50, 1.8), (22, 60, 1.2)]]+pied(17, 5.6), [(4, 80, 15, 8), (-16, 72, 13, 8), (22, 70, 12, 8), (3, 68, 14, 8)]+pleut(33, 38, 70, 8, 6), [(3, 56, 16, 9)], tons=MARAIS, ecorce=VASE, feuille='pendante', ombre=(32, 8, 0))),
 ]),
 ('La forêt noire', [
  ('sapin noir', lambda: resineux([(50, 22, 20), (60, 19.5, 19), (70, 17, 18), (80, 14, 17), (89, 10.5, 15), (97, 7.5, 13), (104, 5, 10)], tons=NUIT, ecorce=MORT, large=4, g=8, fleche=3)),
  ('très haut', lambda: pose([[(0, 1, 6), (0, 9, 4.8), (1, 40, 4), (-1, 70, 3)], [(0, 58, 2.4), (-10, 70, 1.8), (-17, 78, 1)], [(0, 54, 2.4), (11, 67, 1.8), (18, 77, 1)], [(0, 40, 1.4), (8, 44, .8)], [(1, 30, 1.4), (-7, 35, .8)]]+pied(15, 5.4), [(-3, 101, 14, 8), (12, 97, 13, 8), (-18, 90, 13, 8), (22, 88, 13, 8), (2, 87, 16, 8), (-11, 79, 11, 6), (12, 78, 11, 6)], [(0, 76, 14, 7)], tons=NUIT, ecorce=MORT, ombre=(26, 7, 0), fentes=14)),
  ('chêne noir, énorme', lambda: pose(tronc_chene(24, 9.4, 22)+[[(-3, 22, 4.6), (-15, 33, 3.4), (-26, 41, 2)], [(3, 20, 4.6), (15, 32, 3.4), (27, 42, 2)]], [(-6, 78, 18, 10), (14, 76, 17, 10), (-30, 64, 15, 10), (32, 65, 15, 10), (-12, 65, 17, 10), (13, 63, 18, 10), (-37, 50, 12, 8), (38, 51, 12, 8), (-20, 49, 14, 7), (20, 48, 14, 7), (0, 51, 13, 7)], [(-24, 44, 15, 8), (24, 45, 15, 8), (0, 45, 18, 8)], tons=NUIT, ecorce=MORT, ombre=(36, 8, 0), fentes=18, creux=(-5, 20, 6, 10))),
  ('griffu', lambda: tordu(devant=[], creux=(-4, 27, 4, 7), tronc=[[(1, 1, 7), (0, 9, 5.6), (-4, 22, 4.8), (1, 36, 4), (7, 50, 3), (4, 64, 2), (-4, 74, 1.2), (-12, 74, .7)], [(-3, 24, 3), (-15, 34, 2.4), (-25, 34, 1.6), (-31, 25, .7)], [(-18, 34, 1.6), (-26, 44, 1.2), (-34, 42, .6)], [(4, 42, 3), (17, 50, 2.2), (28, 47, 1.5), (34, 37, .7)], [(18, 50, 1.6), (27, 60, 1.2), (36, 58, .6)], [(5, 58, 2), (13, 71, 1.4), (23, 72, .7)], [(3, 66, 1.4), (5, 80, 1), (-1, 87, .6)]]+pied(21, 6.6)+[[(1, 4, 3.4), (4, -4, 1.4)]])),
  ('sapin mort', lambda: pose([[(0, 1, 4.6), (0, 9, 3.6), (0, 50, 2.6), (0, 100, .8)]]+[[(0, h+2, 1.5), (d*l*.6, h+3, 1.1), (d*l, h-3, .6)] for h, d, l in ((34, 1, 20), (40, -1, 23), (50, 1, 17), (57, -1, 14), (65, 1, 14), (73, -1, 12), (82, 1, 8), (88, -1, 7))]+pied(12, 4), [(-19, 37, 6, 3), (-20, 30, 2.4, 6), (13, 51, 5, 3), (14, 45, 2.2, 5)], tons=NUIT, ecorce=MORT, ombre=(18, 5, 0), fentes=8)),
  ("en arche", lambda: tordu(tons=NUIT, creux=None, dx=-22, ombre=(22, 6, -20), tronc=[[(0, 1, 6.4), (-1, 9, 5.2), (-3, 26, 4.6), (2, 44, 4), (14, 58, 3.2), (30, 62, 2.6), (44, 52, 2), (51, 38, 1.2), (52, 28, .7)], [(1, 42, 2.4), (-5, 56, 1.6), (-6, 66, 1)], [(20, 60, 2), (24, 74, 1.2)], [(38, 58, 1.6), (50, 64, 1)]]+pied(18, 6), devant=[(-5, 72, 12, 6), (22, 79, 14, 7), (10, 71, 11, 5), (47, 66, 11, 6), (36, 71, 10, 5), (51, 40, 5, 4), (49, 31, 2.4, 7), (54, 32, 2.2, 6), (31, 53, 2.4, 7), (24, 54, 2.2, 6)])),
 ]),
]

SOLS = {'herbe': '2e6a22 3c822c 245718', 'noire': '16301c 1e4024 10241a', 'marais': '34502a 446434 263e20', 'mont': '55643c 66764a 46542f', 'dune': 'b89c60 cdb478 a08448'}
# ce qui pousserait dans chaque zone de la carte (docs/donnees/cartes/carte.json) : le sol, les arbres (à droite, en bas), une mare, quelqu'un
ZONES = [
 ('Le bois et le bois des plaines', 'herbe', [('1A', 40, 118), ('4A', 92, 112), ('1D', 140, 120), ('1C', 186, 112), ('4C', 226, 116), ('1E', 70, 166), ('1C', 150, 160), ('1A', 216, 168)], [], ('bûcheron', 'plaines', 'hache', 'E', 184, 170)),
 ('Les champs et les hameaux', 'herbe', [('6A', 20, 116), ('6A', 44, 116), ('6A', 68, 116), ('6A', 92, 116), ('1B', 160, 126), ('6C', 232, 118), ('6C', 52, 168), ('6C', 110, 166)], [], ('fermier', 'plaines', 'faux', 'S', 206, 160)),
 ('La forêt du nord', 'herbe', [('2A', 30, 112), ('4C', 62, 118), ('2B', 96, 112), ('2A', 136, 120), ('4B', 178, 114), ('2C', 230, 122), ('2E', 66, 164), ('2B', 20, 168), ('2A', 164, 170), ('4E', 200, 166)], [], ('bandit', None, None, 'S', 112, 164)),
 ("Les Monts Brumeux et l'alpage", 'mont', [('2F', 32, 114), ('2D', 76, 112), ('2F', 122, 118), ('2E', 158, 112), ('2F', 204, 114), ('2D', 238, 122), ('2C', 50, 168), ('3F', 196, 168)], [], ('berger', 'montagnes', 'houlette', 'S', 130, 166)),
 ('Le marécage', 'marais', [('7C', 30, 114), ('7A', 90, 112), ('7D', 156, 112), ('7F', 224, 118), ('7E', 40, 170), ('7B', 124, 168), ('7E', 206, 172)], [(66, 128, 26, 7), (178, 136, 34, 9), (82, 164, 18, 6), (168, 162, 14, 5), (250, 148, 18, 6)], None),
 ('La forêt noire', 'noire', [('8A', 24, 112), ('8B', 74, 110), ('8F', 146, 114), ('8A', 196, 112), ('8E', 228, 110), ('8B', 254, 116), ('8D', 46, 170), ('8C', 202, 174)], [], None),
 ('Les plages et les falaises', 'dune', [('3B', 48, 116), ('3C', 104, 112), ('3E', 168, 118), ('6F', 230, 114), ('3F', 36, 166), ('3C', 196, 168)], [], ('pêcheur', 'port', 'canne', 'S', 120, 164)),
 ('Le jardin du roi', 'herbe', [('6D', 22, 112), ('6E', 66, 116), ('6D', 108, 112), ('6D', 152, 112), ('5F', 204, 118), ('6D', 246, 112), ('6C', 44, 168), ('4F', 178, 170)], [], ('roi', 'montagnes', None, 'S', 120, 160))]
def pol(c): from PIL import ImageFont; return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', c)
def ecrit(im, textes, K):
    d = ImageDraw.Draw(im)
    for x, y, t, c in textes: d.multiline_text((x*K, y*K), t, font=pol(c), fill=(255, 255, 255, 255), anchor='ma', align='center', stroke_width=3, stroke_fill=N)
def coller(im, a, x, y): im.alpha_composite(a, (max(0, x-CX), max(0, y-SOL)), (max(0, CX-x), max(0, SOL-y), W, H))
def quel(code, memo={}):
    if code not in memo: memo[code] = ESPECES[int(code[0])-1][1]['ABCDEF'.index(code[1])][1]()
    return memo[code]

def planches():
    """pour chaque espèce, six arbres ; le chiffre dit l'espèce, la lettre dit lequel"""
    import outils
    K = 3; pas = 104; h = 162; lui = outils.tient('bûcheron', 'plaines', 'hache', 'S')
    for p in range(len(ESPECES)//2):
        L_, H_ = pas*6, h*2; im = herbe(L_, H_); textes = []
        for r, (nom, liste) in enumerate(ESPECES[p*2:p*2+2]):
            y = r*h+136; textes.append((L_//2, r*h+3, f'{p*2+r+1}. {nom}', 26))
            for i, (n, f) in enumerate(liste):
                x = i*pas+50; c = f'{p*2+r+1}{"ABCDEF"[i]}'; coller(im, quel(c), x, y); k = n.rfind(' ', 0, 20); textes.append((x+2, y+9, f'{c}. {n}' if len(n) < 21 else f'{c}. {n[:k]}\n{n[k+1:]}', 17))
        im.alpha_composite(ombre(), (L_-20, 132)); im.alpha_composite(lui, (L_-53, 82))
        im = im.resize((L_*K, H_*K), 0); ecrit(im, textes, K); im.convert('RGB').save(os.path.join(D, f'arbres-{p+1}.png'))

def zones():
    """huit coins de l'île, avec les arbres qu'on y verrait"""
    import outils
    K = 3; l, h = 264, 178; im = Image.new('RGBA', (l*2+4, (h+4)*4-4), N); textes = []
    for i, (nom, sol, arbres, mares, qui) in enumerate(ZONES):
        c = herbe(l, h, SOLS[sol].split(), i+3); d = ImageDraw.Draw(c); X, Y = i % 2*(l+4), i//2*(h+4); textes.append((X+l//2, Y+3, nom, 24))
        for x, y, a, b in mares:
            for m, t in ((0, '101c14'), (1, '1c4440'), (3, '28605a')): d.polygon([(x-a+b+m, y-b+m), (x+a-b-m, y-b+m), (x+a-m, y), (x+a-b-m, y+b-m), (x-a+b+m, y+b-m), (x-a+m, y)], fill=hx(t))
            for k in (-1, 1): d.line((x+k*a//3-3, y+k*b//3, x+k*a//3+4, y+k*b//3), fill=hx('58a094'))
        choses = [(y, 0, quel(a), x) for a, x, y in arbres]
        if qui: choses.append((qui[5], 1, outils.tient(qui[0], qui[1] or outils.CO.BANDES[0], qui[2], qui[3]), qui[4]))
        for y, g, a, x in sorted(choses, key=lambda q: q[0]):
            if g: c.alpha_composite(ombre(), (x-9, y-4)); c.alpha_composite(a, (x-42, y-54))
            else: coller(c, a, x, y)
        im.alpha_composite(c, (X, Y))
    im = im.resize((im.width*K, im.height*K), 0); ecrit(im, textes, K); im.convert('RGB').save(os.path.join(D, 'arbres-zones.png'))

def ombre(): o = Image.new('RGBA', (18, 8)); ImageDraw.Draw(o).polygon([(3, 0), (14, 0), (17, 3), (17, 4), (14, 7), (3, 7), (0, 4), (0, 3)], fill=(0, 0, 0, 120)); return o
def herbe(w, h, t=('2e6a22', '3c822c', '245718'), g=5):
    r = random.Random(g); im = Image.new('RGBA', (w, h), hx(t[0])); d = ImageDraw.Draw(im)
    for _ in range(w*h//330): x, y = r.randrange(w), r.randrange(h); c = hx(r.choice((t[1], t[1], t[2]))); d.line((x, y, x, y+2), fill=c); d.line((x+2, y+1, x+2, y+2), fill=c)
    return im
if __name__ == '__main__': planches(); zones()
