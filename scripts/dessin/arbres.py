"""Les arbres de l'île, dessinés à la taille du PNJ de base (28 px). La lumière vient d'en haut à droite.
Un arbre = un tronc et ses branches (`bois`), puis des touffes posées du fond vers l'avant (`touffe`) ; une touffe est faite de feuilles, et c'est
la feuille entière qui est claire ou sombre : le bord d'un ton suit donc les feuilles. `python3 scripts/dessin/arbres.py` → art/patrons/arbres-1.png à -5 (les variantes) et arbres-zones.png"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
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

def bois(im, chemins, tons, rides=0, g=0, taches=0, sur=None):
    """un tronc, ses branches et ses racines : des lignes brisées (x, y, demi-épaisseur) ; la lumière tourne autour du bois"""
    r = random.Random(g); plein = {}; part = {}
    for ch in chemins:
        for i_, ((x0, y0, a), (x1, y1, b)) in enumerate(zip(ch, ch[1:])):
            n = int(max(abs(x1-x0), abs(y1-y0))*3)+1; L = math.hypot(x1-x0, y1-y0) or 1; nx, ny = -(y1-y0)/L, (x1-x0)/L
            if nx*1-ny*.6 < 0: nx, ny = -nx, -ny
            for k in range(n+1):
                t = k/n; w = a+(b-a)*t; m = int(w*4)+1
                for j in range(-m, m+1):
                    s = j/m; x, y = x0+(x1-x0)*t+nx*w*s, y0+(y1-y0)*t+ny*w*s
                    plein[(round(x), round(y))] = (s, w); part[(round(x), round(y))] = i_/max(1, len(ch)-1)
    if sur:
        px = im.load(); plein = {p: v for p, v in plein.items() if p not in sur or part[p] > .5}
        for p in plein:
            for q in voisins(p):
                if q not in plein and 0 <= q[0] < W and 0 <= q[1] < H and not (q in sur and q[0] == p[0]): px[q] = tons[0] if q in sur else N
    else: trait(im, plein)
    px = im.load()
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

def courbe(*pts, n=6):
    """une ligne qui passe par tous les points sans angle (x, h, demi-épaisseur)"""
    P = [pts[0]]+list(pts)+[pts[-1]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(n):
            t = k/n; out.append(tuple(.5*(2*b[i]+(c[i]-a[i])*t+(2*a[i]-5*b[i]+4*c[i]-d[i])*t*t+(3*b[i]-a[i]-3*c[i]+d[i])*t**3) for i in range(3)))
    return [(x, y, max(.6, w)) for x, y, w in out]+[pts[-1]]

def bouche(T, c=0):
    """un trou enfermé dans le feuillage se remplit de feuilles sombres"""
    if not T: return
    x0, x1, y0, y1 = min(q[0] for q in T)-1, max(q[0] for q in T)+1, min(q[1] for q in T)-1, max(q[1] for q in T)+1; dehors, pile = {(x0, y0)}, [(x0, y0)]
    while pile:
        for q in voisins(pile.pop()):
            if q not in T and q not in dehors and x0 <= q[0] <= x1 and y0 <= q[1] <= y1: dehors.add(q); pile.append(q)
    for x in range(x0, x1+1):
        for y in range(y0, y1+1):
            if (x, y) not in T and (x, y) not in dehors: T[(x, y)] = c

def eclats(T, mini):
    """un petit éclat perdu d'un ton prend celui de ses voisins"""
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

def lance(x, y, dx, dy, l, w):
    """une feuille en pointe : les pixels d'une amande, de (x, y) vers (dx, dy)"""
    n = math.hypot(dx, dy) or 1; dx, dy = dx/n, dy/n; out = set()
    for k in range(int(l*3)+1):
        t = k/(l*3); e = w*math.sin(math.pi*min(1, .22+t*.78))**.8
        for j in range(-3, 4):
            if abs(j/2) <= e: out.add((round(x+dx*l*t-dy*j/2), round(y+dy*l*t+dx*j/2)))
    return out

def pointes(T, touffes, volume=None, g=0, chute=.55, l=5.5, w=1.25, pas=3.1, base=0., ombre=2):
    """des touffes de feuilles en pointe : le CONTOUR a les mêmes pics que l'intérieur (demande de l'utilisateur, sur le bouleau).
    volume : (x, y, rx, ry) de toute la couronne ; ce qui est à gauche et en bas de l'arbre est plus sombre, c'est ce qui donne la profondeur"""
    r = random.Random(g)
    for cx, cy, rx, ry in touffes:
        neuf = {}; fs = []; y = -ry
        while y <= ry:
            x = -rx+r.random()*pas
            while x <= rx:
                u, v = (x+r.uniform(-.7, .7))/rx, (y+r.uniform(-.7, .7))/ry
                if u*u+v*v <= 1: fs.append((v+abs(u)*.15, u, v))
                x += pas
            y += pas*.8
        for _, u, v in sorted(fs, reverse=True):
            x, y = cx+u*rx, cy+v*ry; lum = u*.5-v*.95+base+r.uniform(-.1, .1)
            if volume: lum = lum*.72+.62*((x-volume[0])/volume[2]*.55-(y-volume[1])/volume[3]*.8)
            c = 3 if lum > .72 else 2 if lum > .1 else 1 if lum > -.5 else 0
            for q in lance(x, y, u*.9+r.uniform(-.25, .25), v*.8+chute, l*r.uniform(.85, 1.15), w): neuf[q] = c
        for q in list(T):
            if q not in neuf and any((q[0]+d, q[1]-e) in neuf for d, e in ((0, 1), (0, ombre), (1, 1), (1, ombre))): T[q] = max(0, T[q]-1)
        T.update(neuf)
    return T

def rameaux(T, liste, volume=None, g=0, w=2.1):
    """des rameaux qui pendent, un par un : (x, y du haut, y du bas, penche) ; clair en haut à droite, sombre en bas, une pointe au bout"""
    r = random.Random(g)
    for x0, y0, y1, d in liste:
        neuf = {}; n = max(1, round(y1-y0)); f = r.randint(0, 3)
        for k in range(n+1):
            t = k/n; x = x0+d*t*t+math.sin(t*2.2+f)*.5; e = w*(1 if t < .75 else max(.35, (1-t)/.25))
            lum = .55-t*1.25
            if volume: lum = lum*.8+.6*((x-volume[0])/volume[2]*.7)
            for j in range(-4, 5):
                if abs(j) <= e+.2+(.9 if .06 < t < .8 and (k+f+(3 if j < 0 else 0)) % 6 < 2 else 0):
                    v = lum+j*.2; neuf[(round(x+j), round(y0+k))] = 3 if v > .62 else 2 if v > .08 else 1 if v > -.5 else 0
        for q in list(T):      # chaque rameau se détache du voisin par une ombre à sa gauche
            if q not in neuf and ((q[0]+1, q[1]) in neuf or (q[0], q[1]-1) in neuf): T[q] = max(0, T[q]-1)
        T.update(neuf)
    return T

def peint(im, T, tons, sur=None, mini=4):
    """pose un feuillage fini : trous bouchés, éclats fondus, le bois dessous à l'ombre, un contour d'un pixel"""
    for (x, y) in list(T):
        if (x+1, y) not in T and (x+2, y) in T: T[(x+1, y)] = 0
    for _ in range(2):
        for (x, y) in [q for q in T if not any(all((q[0]+a+i, q[1]+b+j) in T for i in (0, 1) for j in (0, 1)) for a in (-1, 0) for b in (-1, 0))]: del T[(x, y)]
    bouche(T); eclats(T, mini); px = im.load()
    for (x, y) in sur or ():
        if (x, y) not in T and any((x, y-k) in T for k in (1, 2, 3, 4)) and 0 <= x < W and 0 <= y < H and px[x, y][:3] != (0, 0, 0): px[x, y] = tuple(int(c*.62) for c in px[x, y][:3])+(255,)
    trait(im, T); px = im.load()
    for (x, y), c in T.items():
        if 0 <= x < W and 0 <= y < H: px[x, y] = tons[c]
    return T

def allege(im):
    """les noirs qui s'accumulent : un noir enfermé dans un bloc de 2 × 2, et dont l'arbre peut se passer, prend le ton le plus sombre d'à côté"""
    px = im.load(); noir = lambda x, y: px[x, y] == N; vide = lambda x, y: px[x, y][3] < 255
    for y in range(1, H-2):
        for x in range(1, W-2):
            if not all(noir(x+i, y+j) for i in (0, 1) for j in (0, 1)): continue
            for a, b in ((x, y), (x+1, y), (x, y+1), (x+1, y+1)):
                v = [q for q in voisins((a, b))]; bord = [q for q in v if vide(*q)]; tons = [px[q] for q in v if not vide(*q) and not noir(*q)]
                if not bord and tons: px[a, b] = min(tons, key=lambda c: sum(c[:3])); break
                if bord and not tons: px[a, b] = px[bord[0]]; break
    return im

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

def feuillage(im, touffes, tons, feuille='ronde', g=0, pas=(3, 2), plat=1., ombre=3, sur=None, sans=()):
    """des touffes (x, y, rayon x, rayon y), du fond vers l'avant ; chacune fait de l'ombre sur celles de derrière"""
    r = random.Random(g); T = {}; F = FEUILLES[feuille]
    for rang, (cx, cy, rx, ry) in enumerate(touffes):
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
        if rang in sans: continue      # une touffe tombée : les autres gardent leurs feuilles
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

def interne(tons):
    """le feuillage du fond, vu entre les branches : plus sombre, mais avec ses quatre tons, sinon c'est un aplat (remarque de l'utilisateur, 26/12)"""
    m = lambda a, b, k: tuple(round(x*(1-k)+y*k) for x, y in zip(a[:3], b[:3]))+(255,)
    return [m(tons[0], N, .35), tons[0], m(tons[0], tons[1], .75), m(tons[1], tons[2], .25)]
def garnit(im, T, tons, feuille='ronde', g=0):
    """le feuillage du fond redessiné feuille par feuille, un peu plus claires vers le haut : même forme, même contour"""
    if not T: return
    r = random.Random(g); px = im.load(); t = interne(tons); y0, y1 = min(q[1] for q in T), max(q[1] for q in T); C = {}
    for x, y in sorted(T, key=lambda q: (-q[1], q[0])):
        if r.random() < .3:
            c = min(3, max(0, int(2.6-(y-y0)/(y1-y0+1)*1.5+r.uniform(-1.3, 1.3))))
            for i, j in FEUILLES[feuille]:
                if (x+i-1, y+j-1) in T: C[(x+i-1, y+j-1)] = c
    C = {q: C.get(q, 1) for q in T}; eclats(C, 3)
    for (x, y), c in C.items():
        if 0 <= x < W and 0 <= y < H: px[x, y] = t[c]
def pose(tronc, devant=(), fond=(), tons=VERT, ecorce=ECORCE, feuille='ronde', ombre=(26, 7, 0), fentes=9, taches=0, creux=None, fruits=(), champi=(), derriere=None, pas=(3, 2), plat=1., creuse=3, pf=None, g=(3, 5, 11), dx=0):
    """un arbre décrit depuis son pied : tout est (à droite, en haut, taille…)"""
    im = neuve(*ombre); X = CX+dx; bas = lambda l: [(X+q[0], SOL-q[1])+tuple(q[2:]) for q in l]
    if fond: garnit(im, feuillage(im, bas(fond), derriere or [tons[0], tons[0], tons[1], tons[1]], feuille, g[0], pf or pas), tons, feuille)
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

def resineux(etages, tronc=26, large=4.4, tons=SAPIN, fleche=4, g=4, ombre=(20, 6, 0), manque=(), ecorce=ECORCE, seches=(), pied_=None, rides=7):
    """des branches une à une, étage par étage, du bas vers le haut. Un étage : (haut, demi-largeur, hauteur, épaisseur des branches)"""
    im = neuve(*ombre); x, y = CX, SOL; r = random.Random(g); haut_ = max(e[0] for e in etages)
    t = bois(im, [[(x+q[0], y-q[1], q[2]) for q in c] for c in pied_] if pied_ else [[(x, y-1, large), (x, y-9, large*.84), (x, y-haut_+6, large*.4)], [(x-1, y-5, large*.6), (x-7, y, 1.5), (x-10, y+1, .7)], [(x+1, y-5, large*.6), (x+7, y+1, 1.5), (x+10, y+2, .7)]]+[[(x+q[0], y-q[1], q[2]) for q in c] for c in seches], ecorce, rides, 2)
    T = {}
    for e, (haut, l, h, *gros) in enumerate(etages):
        haut = y-haut; neuf = {}; n = 7 if l > 13 else 5 if l > 8 else 3
        for k in sorted(range(n), key=lambda k: -abs(k-(n-1)/2)):      # les branches de côté d'abord, celles de devant par-dessus
            if (e, k) in manque: continue
            a = (k-(n-1)/2)/((n-1)/2); bx, by = x+a*l+r.uniform(-1, 1), haut+h*(1-.3*a*a)+r.uniform(-1, 1); m = 26
            for i in range(m+1):
                s = i/m; px_, py = x+(bx-x)*s, haut+(by-haut)*(s**(.8 if abs(a) > .3 else 1)); w = (1.6+3.6*math.sin(min(1, s*1.2)*math.pi*.6))*(1 if s < .7 else (1-s)/.3)*(gros[0] if gros else min(1.05, .75+l*.012))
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


# --- la deuxième tournée (26/12) : les dix-huit refusés, refaits ---
def bas(l, X=CX): return [(X+q[0], SOL-q[1])+tuple(q[2:]) for q in l]
def pend(l, X=CX): return [(X+x, SOL-h0, SOL-h1, d) for x, h0, h1, d in l]
def arbre(ombre, tronc, tons, ecorce, derriere=None, devant=None, rac_fond=(), rac_devant=(), fentes=8, taches=0, creux=None, champi=(), g=1, dx=0, fond_tons=None, mini=4):
    """derriere et devant : des fonctions qui remplissent un feuillage ; rac_fond, rac_devant : les racines derrière et devant le tronc"""
    im = neuve(*ombre); X = CX+dx
    if derriere: T = derriere({}, X); bouche(T); peint(im, T, fond_tons or [tons[0], tons[0], tons[1], tons[1]], None, mini); mini == 2 or garnit(im, T, tons, 'petite', g)
    if rac_fond: bois(im, [bas(c, X) for c in rac_fond], [ecorce[0], ecorce[0], ecorce[1], ecorce[1]], 0, g)
    t = bois(im, [bas(c, X) for c in tronc], ecorce, fentes, g, taches)
    for c in rac_devant: t = {**t, **bois(im, [bas(c, X)], ecorce, 0, g, 0, t)}
    if devant: T = devant({}, X); bouche(T); peint(im, T, tons, t, mini)
    allege(im)
    if creux: trou(im, *creux, ecorce, X)
    return champignons(im, champi, X)
def trou(im, x, h, l, m, ecorce, X=CX): d = ImageDraw.Draw(im); x += X; y = SOL-h; d.ellipse((x, y, x+l, y+m), fill=N); d.line((x+l, y+1, x+l+1, y+m-1), fill=ecorce[3]); return im
def champignons(im, champi, X):
    px = im.load()
    for x, y in bas(champi, X):
        for j, l in enumerate(('.###.', '#crr#', 'crrrs', '#bbb#', '.###.')):
            for i, c in enumerate(('#' if j == 2 else '')+l+('#' if j == 2 else '')):
                if c != '.': px[x+i-(j == 2), y+j] = {'#': N, 'c': hx('ffd890'), 'r': hx('e0782c'), 's': hx('a84414'), 'b': hx('7c3010')}[c]
    return im
def racine(l, h=13, w=3.4, bas_=-1): s = 1 if l > 0 else -1; return courbe((s*1.5, h, w), (l*.32, h*.42, w*.85), (l*.66, 1.4, w*.55), (l, bas_, .7))      # elle descend le long du tronc avant de s'écarter

def bouleau2(troncs, touffes, vol, ombre=(17, 5, 0), taches=9, tons=BOULEAU, fond=(), pendent=(), chute=.55, g=9, sombre=None):
    V = lambda X: (X+vol[0], SOL-vol[1])+tuple(vol[2:])
    return arbre(ombre, troncs, tons, BLANC, (lambda T, X: pointes(T, bas(fond, X), None, 5, .8)) if fond else None,
                 lambda T, X: rameaux(pointes(T, bas(touffes, X), V(X), g, chute), pend(pendent, X), V(X), g), fentes=0, taches=taches, g=3, fond_tons=sombre or gam('0c2c10 0c2c10 1c4410 1c4410'))
B_T = [courbe((-1, 1, 3.4), (-1, 9, 2.7), (1, 30, 2.4), (0, 54, 2), (1, 76, 1.2)), courbe((1, 32, 1.7), (6, 44, 1.3), (11, 58, .8)), courbe((0, 40, 1.6), (-6, 50, 1.2), (-10, 62, .7)), [(-2, 3, 1.8), (-6, 0, 1)], [(0, 3, 1.8), (5, -1, 1)]]
B_F = [(1, 92, 7, 7), (-7, 82, 8, 7), (8, 81, 8, 7), (0, 75, 9, 7), (-12, 70, 7, 7), (13, 69, 8, 7), (1, 64, 9, 6), (-10, 59, 7, 6), (11, 57, 7, 6)]
PREMIER = [(35, 26, 22, 1.05), (47, 22.5, 21, 1.), (59, 19, 20, .95), (70, 15, 18, .9), (81, 11, 17, .85), (91, 7, 14, .8)]
def sapin(etages=PREMIER, large=1., **k):
    """le tout premier sapin (e205642), que l'utilisateur a préféré : les branches descendent bas, il reste un petit bout de tronc"""
    return resineux(etages, pied_=[[(0, 1, 4*large), (0, 8, 3.4*large), (0, 40, 2.6*large)], [(-1, 4, 2.4*large), (-6, 0, 1.4*large), (-8, -1, .7)], [(1, 4, 2.4*large), (6, -1, 1.4*large), (8, -2, .7)]], rides=4, **k)
def sapin_neige():
    """la neige est posée SUR chaque branche, d'un bout à l'autre : blanche à droite, bleutée à gauche, un bord irrégulier dessous"""
    im = sapin(g=3); px = im.load(); r = random.Random(2); vert = {c: i for i, c in enumerate(SAPIN)}
    for x in range(W):
        y = 0; e = 0
        while y < H-1:
            if px[x, y] in vert and px[x, y-1] in (N, SAPIN[0], SAPIN[1]) and px[x, y-1] != px[x, y] and vert[px[x, y]] >= 1 or (px[x, y] in vert and px[x, y-1] == N):
                l = 2+(x*7+y*3) % 3+(1 if abs(x-CX) < 14 else 0); cache = [k for k in range(l) if px[x, y+k] in vert]
                for k in cache: px[x, y+k] = hx('ffffff') if x > CX-2 and k < l-1 else hx('d4e6f4') if (x > CX-12 and k < l-1) else hx('9cc0dc')
                y += l+4
            else: y += 1
    return im
def peuplier():
    V = lambda X: (X, SOL-66, 12, 40); t = [(0, 97, 3.2, 5), (-3, 90, 4.6, 5), (4, 84, 5, 6), (-5, 77, 6, 6), (5, 70, 6.6, 7), (-6, 64, 7, 6), (6, 56, 7.4, 7), (-6, 50, 7.6, 6), (5, 43, 7, 6), (-4, 38, 6, 4)]
    return arbre((16, 5, 0), [courbe((0, 1, 4), (0, 10, 3.2), (0, 40, 2.6), (0, 80, 1.2)), courbe((0, 22, 1.6), (-5, 33, 1.1), (-8, 44, .7)), courbe((0, 20, 1.6), (5, 30, 1.1), (8, 40, .7)), racine(-9, 9, 2.4), racine(9, 9, 2.4, -2)], PEUPLIER, ECORCE,
                 lambda T, X: pointes(T, bas([(-7, 40, 5, 6), (8, 40, 5, 6), (-9, 56, 4, 8), (10, 60, 4, 8)], X), None, 2, -.7), lambda T, X: pointes(T, bas(t, X), V(X), 6, -.75, 5, 1.3, 3, .05, 5), fentes=6, g=2)
def paletuvier():
    """les racines partent du bas du tronc, une à une : celles du fond d'abord, plus sombres, puis le tronc, puis celles de devant"""
    r = lambda x, h, w=2.4, y=0: courbe((x*.02, h+6, w*1.3), (x*.14, h-3, w*1.2), (x*.5, h*.7, w), (x*.82, h*.34, w*.75), (x, y, w*.45))
    return arbre((30, 7, 0), [courbe((0, 14, 3.6), (0, 24, 4.8), (1, 34, 4.2), (0, 48, 3.4), (0, 60, 2.6), (0, 78, 1.6)), courbe((0, 44, 2.6), (-8, 55, 2), (-19, 66, 1)), courbe((1, 46, 2.6), (10, 56, 2), (20, 65, 1))], MARAIS, VASE, None,
                 lambda T, X: T, rac_fond=[r(-17, 22, 2, 6), r(18, 22, 2, 6), r(-6, 20, 1.8, 6), r(8, 20, 1.8, 6)], rac_devant=[r(-26, 25), r(26, 25, 2.4, -1), r(-12, 21, 2.4, -3), r(14, 21, 2.4, -3), courbe((0, 26, 3.6), (0, 16, 3), (0, 6, 2.2), (-1, -4, 1.2))], fentes=6)
def olivier():
    """un seul pied, trapu et tordu, qui s'ouvre en deux"""
    im = arbre((25, 7, 0), [courbe((0, 0, 8), (-1, 7, 7), (0, 15, 6.4), (1, 21, 5.4)), courbe((-1, 13, 4.6), (-6, 24, 3.6), (-9, 36, 2.8), (-14, 50, 1.4)), courbe((2, 14, 4.4), (9, 24, 3.4), (10, 36, 2.6), (15, 50, 1.4)), courbe((-7, 26, 2), (-16, 34, 1.5), (-23, 45, .8)), courbe((10, 32, 1.8), (19, 39, 1.3), (24, 47, .8))], OLIVE, GRIS,
               rac_devant=[racine(-17, 13, 4.6), racine(17, 12, 4.4, -2), courbe((1, 11, 3.6), (2, 4, 2.6), (4, -4, 1.2))], fentes=18)
    return couronne(im, [(-9, 68, 13, 7), (9, 67, 13, 7), (-23, 56, 11, 7), (23, 56, 11, 7), (0, 58, 13, 7), (-13, 50, 11, 5), (14, 49, 11, 5)], OLIVE)
def couronne(im, touffes, tons, feuille='ronde', g=11, X=CX): feuillage(im, bas(touffes, X), tons, feuille, g); return allege(im)
def gros_chene(tons, ecorce, creux, branches=False):
    """le tronc du milieu monte jusque DANS la couronne"""
    F = [(-6, 80, 18, 10), (14, 78, 17, 10), (-30, 66, 14, 9), (32, 67, 14, 9), (-12, 66, 17, 9), (13, 64, 18, 9), (-37, 53, 11, 7), (38, 53, 11, 7), (-23, 51, 13, 6), (24, 50, 13, 6), (0, 54, 13, 7)]
    im = neuve(36, 8, 0); garnit(im, feuillage(im, bas([(-24, 48, 14, 7), (24, 48, 14, 7), (0, 49, 18, 7)]), [tons[0], tons[0], tons[0], tons[1]], 'ronde', 3), tons)
    t = bois(im, [bas(c) for c in [courbe((0, 0, 10), (-1, 9, 8.4), (0, 20, 7.6), (0, 34, 6.4), (-1, 48, 5), (0, 62, 3)), courbe((-3, 20, 4.8), (-13, 32, 3.8), (-25, 42, 2.6), (-32, 52, 1.4)), courbe((3, 18, 4.8), (14, 30, 3.8), (26, 42, 2.6), (33, 53, 1.4)), courbe((-1, 32, 3), (-8, 42, 2.2), (-13, 54, 1.2)), courbe((1, 32, 3), (9, 43, 2.2), (13, 54, 1.2))]], ecorce, 20, 5)
    for c in (racine(-24, 15, 5.4), racine(23, 15, 5.4, -2), courbe((1, 10, 4), (2, 3, 3), (3, -5, 1.4))): t.update(bois(im, [bas(c)], ecorce, 0, 5, 0, t))
    feuillage(im, bas(F), tons, 'ronde', 11, sur=t); return trou(allege(im), *creux, ecorce)



SOLS = {'herbe': '2e6a22 3c822c 245718', 'noire': '16301c 1e4024 10241a', 'marais': '34502a 446434 263e20', 'mont': '55643c 66764a 46542f', 'dune': 'b89c60 cdb478 a08448'}
# ce qui pousserait dans chaque zone de la carte (docs/donnees/cartes/carte.json) : le sol, les arbres (à droite, en bas), une mare, quelqu'un
ZONES = [
 ('Le bois et le bois des plaines', 'herbe', [('1A', 40, 118), ('4A', 92, 112), ('1D', 140, 120), ('1C', 186, 112), ('4C', 226, 116), ('1E', 70, 166), ('1C', 110, 170), ('1A', 216, 168)], [], ('bûcheron', 'plaines', 'hache', 'E', 184, 170)),
 ('Les champs et les hameaux', 'herbe', [('6A', 20, 116), ('6A', 44, 116), ('6A', 68, 116), ('6A', 92, 116), ('1B', 160, 126), ('6C', 232, 118), ('6C', 52, 168), ('6C', 110, 166)], [], ('fermier', 'plaines', 'faux', 'S', 206, 160)),
 ('La forêt du nord', 'herbe', [('2A', 30, 112), ('4C', 62, 118), ('2B', 96, 112), ('2A', 136, 120), ('4B', 178, 114), ('2C', 230, 122), ('2E', 66, 164), ('2B', 20, 168), ('2A', 164, 170), ('4E', 200, 166)], [], ('bandit', None, None, 'S', 112, 164)),
 ("Les Monts Brumeux et l'alpage", 'mont', [('2F', 32, 114), ('2D', 76, 112), ('2F', 122, 118), ('2E', 158, 112), ('2F', 204, 114), ('2D', 238, 122), ('2C', 50, 168), ('3F', 196, 168)], [], ('berger', 'montagnes', 'houlette', 'S', 130, 166)),
 ('Le marécage', 'marais', [('7C', 30, 114), ('7A', 90, 112), ('7D', 156, 112), ('9D', 224, 118), ('7E', 40, 170), ('7B', 124, 168), ('7E', 206, 172)], [(66, 128, 26, 7), (178, 136, 34, 9), (82, 164, 18, 6), (168, 162, 14, 5), (250, 148, 18, 6)], None),
 ('La forêt noire', 'noire', [('8A', 24, 112), ('8B', 74, 110), ('8F', 146, 114), ('8A', 196, 112), ('8E', 228, 110), ('8B', 254, 116), ('8D', 46, 170), ('8C', 202, 174)], [], None),
 ('Les plages et les falaises', 'dune', [('3B', 48, 116), ('3C', 104, 112), ('3E', 168, 118), ('6F', 230, 114), ('3F', 36, 166), ('3C', 196, 168)], [], ('pêcheur', 'port', 'canne', 'S', 120, 164)),
 ('Le jardin du roi', 'herbe', [('6D', 22, 112), ('6E', 66, 116), ('6D', 108, 112), ('6D', 152, 112), ('5F', 204, 118), ('6D', 246, 112), ('6C', 44, 168), ('4F', 178, 170)], [], ('roi', 'montagnes', None, 'S', 120, 160))]
def pol(c): from PIL import ImageFont; return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', c)
def ecrit(im, textes, K):
    d = ImageDraw.Draw(im)
    for x, y, t, c in textes: d.multiline_text((x*K, y*K), t, font=pol(c), fill=(255, 255, 255, 255), anchor='ma', align='center', stroke_width=3, stroke_fill=N)
def coller(im, a, x, y): im.alpha_composite(a, (max(0, x-CX), max(0, y-SOL)), (max(0, CX-x), max(0, SOL-y), W, H))
def quel(code, memo={}):
    if code not in memo: memo[code] = ESPECES[int(code[:-1])-1][1]['ABCDEF'.index(code[-1])][1]()
    return memo[code]

def barbe(x, h, l): return [(x-4, h-1, h-l*.45, 0), (x+4, h-1, h-l*.6, 0), (x-2, h, h-l*.8, 0), (x+2, h, h-l, .5)]
def mousse(im, l, tons, X=CX, w=1.6, g=3): peint(im, rameaux({}, pend([r for b in l for r in barbe(*b)], X), None, g, w), tons); return im
P7 = [courbe((2, 1, 6.4), (1, 9, 5), (-4, 20, 4.4), (-3, 31, 4), (4, 42, 3.4), (5, 54, 2.4), (0, 66, 1.4), (3, 78, .7)), courbe((-4, 26, 3), (-13, 35, 2.4), (-20, 46, 1.7), (-29, 52, .8)), courbe((-19, 45, 1.4), (-19, 55, 1), (-23, 64, .6)), courbe((3, 40, 2.6), (14, 45, 2), (21, 54, 1.4), (31, 60, .7)), courbe((5, 54, 1.4), (12, 66, 1), (13, 75, .6)), courbe((1, 62, 1.2), (-7, 69, .9), (-10, 79, .6)), racine(-17, 13, 4), racine(18, 12, 4, 0)]
def moussu(im, ecorce, tons, taches, X=CX):
    """la mousse posée sur l'écorce : le même dessin, en vert, par plaques (x, h, rx, ry)"""
    px = im.load(); r = random.Random(4); vert = dict(zip(ecorce, tons))
    for x0, h, rx, ry in taches:
        for x in range(X+x0-rx, X+x0+rx+1):
            for y in range(SOL-h-ry, SOL-h+ry+1):
                if ((x-X-x0)/rx)**2+((y-SOL+h)/ry)**2 <= r.uniform(.75, 1.05) and 0 <= x < W and px[x, y] in vert: px[x, y] = vert[px[x, y]]
    return im
def mort_champignons():
    im = arbre((24, 6, 0), P7+[[(2, 4, 3), (4, -4, 1.4)]], MARAIS, VASE, fentes=12, g=7)
    return champignons(moussu(im, VASE, gam('1c3010 38561c 5a7e2a 86a840'), [(-3, 32, 5, 7), (-15, 38, 6, 4), (3, 50, 5, 6), (17, 48, 7, 3), (-8, 5, 7, 4), (9, 7, 5, 4)]), [(-3, 18), (-7, 11), (0, 39)], CX)
def coule(T, touffes, volume, sens, g=0, l=7.5, w=1.3, pas=3.1, base=0., ombre=2, grain=.34):
    """comme pointes, mais toutes les feuilles suivent le même courant (sens(x, y) : vers où elles tombent), du sommet jusqu'aux bouts : pas de raccord"""
    r = random.Random(g)
    for cx, cy, rx, ry in touffes:
        neuf = {}; fs = []; y = -ry
        while y <= ry:
            x = -rx+r.random()*pas
            while x <= rx:
                u, v = (x+r.uniform(-.7, .7))/rx, (y+r.uniform(-.7, .7))/ry
                if u*u+v*v <= 1: fs.append((v, u))
                x += pas
            y += pas*.8
        for v, u in sorted(fs, reverse=True):      # le grain : même à l'ombre, une feuille se détache de sa voisine
            x, y = cx+u*rx, cy+v*ry; dx, dy = sens(x, y); lum = (u*.5-v*.8)*.7+r.uniform(-grain, grain)+base+.62*((x-volume[0])/volume[2]*.6-(y-volume[1])/volume[3]*.8)
            c = 3 if lum > .74 else 2 if lum > .1 else 1 if lum > -.5 else 0
            for q in lance(x, y, dx, dy, l*r.uniform(.8, 1.2), w): neuf[q] = c
        for q in list(T):
            if q not in neuf and any((q[0]+d, q[1]-e) in neuf for d, e in ((0, 1), (0, ombre), (1, 1), (1, ombre))): T[q] = max(0, T[q]-1)
        T.update(neuf)
    return T
# trois saules : une seule matière du sommet aux pointes (l'utilisateur a refusé quatre fois « un dôme, puis un rideau » : le raccord se voit)
TR = [courbe((0, 1, 6.4), (-1, 10, 5.2), (1, 26, 4.6), (0, 44, 3.8), (0, 80, 2.2)), courbe((-1, 30, 3.2), (-9, 46, 2.4), (-20, 72, 1.4)), courbe((1, 28, 3.2), (10, 44, 2.4), (21, 72, 1.4)), racine(-16, 14, 4), racine(15, 14, 4, -2), [(0, 6, 3), (1, -3, 1.6)]]
def fontaine(tons=SAULE, ecorce=ECORCE, g=3):
    """A : des mèches entières, chacune part du haut de l'arbre et tombe jusqu'à sa pointe"""
    V = lambda X: (X, SOL-62, 36, 36)
    def S(X):
        def s(x, y): d = max(0, (y-(SOL-94))/26); return (x-X)/30*max(.05, 1-d), .3+d
        return s
    haut = lambda x: 96-(abs(x)/36)**2*20
    M = [(-31, 40), (31, 41), (-22, 31), (22, 42), (-11, 58), (12, 62), (0, 66), (-37, 38), (37, 44), (-27, 25), (27, 28), (-17, 49), (17, 36), (35, 29), (-6, 69), (6, 70)]
    F = [(x, (haut(x)+b)/2, 6 if abs(x) < 8 else 4 if abs(x) < 30 else 3.4, (haut(x)-b)/2) for x, b in M]
    return arbre((33, 8, 0), TR, tons, ecorce, lambda T, X: coule(T, bas([(x, (84+b)/2, 4.4, (84-b)/2) for x, b in ((-24, 42), (-13, 38), (0, 48), (13, 37), (24, 43), (-18, 40), (-7, 43), (7, 42), (18, 40), (-28, 38), (28, 39))], X), V(X), S(X), 2, 4.2, .95, 2.2, .12, 2, .62), lambda T, X: coule(T, bas(F, X), V(X), S(X), g, 6, 1.15, 2.6, .1, 3), fentes=12, fond_tons=interne(tons), mini=2)
def retombant(tons=SAULE, ecorce=ECORCE, g=5):
    """B : une couronne ronde, faite partout des mêmes longues feuilles qui tombent ; le bas se termine en mèches"""
    V = lambda X: (X, SOL-60, 38, 34); S = lambda X: (lambda x, y: ((x-X)*.012, 1))
    M = [(-36, 40, 3, 8), (-30, 34, 3.4, 9), (-24, 41, 3, 7), (36, 40, 3, 8), (31, 33, 3.4, 9), (24, 40, 3, 8), (-17, 51, 3.4, 7), (18, 50, 3.4, 8)]
    F = M+[(-33, 53, 6, 9), (34, 54, 6, 9), (-24, 54, 7, 9), (25, 54, 7, 9), (-30, 64, 9, 8), (31, 65, 9, 8), (-18, 66, 9, 8), (19, 66, 9, 8), (-6, 72, 9, 6), (8, 71, 9, 6), (-23, 77, 10, 8), (24, 78, 10, 8), (-9, 82, 11, 7), (11, 83, 11, 7), (-12, 91, 10, 6), (13, 90, 10, 6), (0, 94, 11, 6)]
    return arbre((33, 8, 0), TR, tons, ecorce, lambda T, X: coule(T, bas([(-26, 50, 10, 9), (26, 50, 10, 9), (-13, 58, 9, 8), (13, 58, 9, 8), (0, 66, 9, 7), (-20, 46, 6, 7), (20, 46, 6, 7), (-7, 52, 5, 8), (7, 53, 5, 8), (-14, 46, 4, 8), (14, 46, 4, 8), (0, 56, 5, 7)], X), V(X), S(X), 2, 4.2, .95, 2.2, .15, 2, .62), lambda T, X: coule(T, bas(F, X), V(X), S(X), g, 7, 1.2, 2.8, .06), fentes=12, fond_tons=interne(tons), mini=2)
def tetard(tons=SAULE, ecorce=ECORCE, g=4):
    """C : le saule têtard, taillé chaque hiver : un tronc court, une grosse tête d'où les rameaux jaillissent avant de retomber"""
    V = lambda X: (X, SOL-60, 34, 32)
    def S(X):
        def s(x, y): dx, dy = x-X, y-(SOL-50); n = math.hypot(dx, dy) or 1; return dx/n, dy/n+(n/30)**1.5*.9
        return s
    tr = [courbe((0, 1, 7), (1, 10, 6), (0, 24, 5.8), (0, 34, 6.4), (0, 44, 7.4)), courbe((-3, 36, 4.6), (-10, 44, 3.8), (-14, 54, 1.8)), courbe((3, 36, 4.6), (10, 44, 3.8), (14, 54, 1.8)), courbe((0, 42, 3.4), (-2, 56, 2.4), (-3, 68, 1)), racine(-16, 13, 4.4), racine(16, 13, 4.4, -2), [(0, 6, 3.4), (2, -4, 1.6)]]
    F = [(-36, 45, 3, 8), (36, 46, 3, 8), (-31, 55, 5, 7), (31, 56, 5, 7), (-21, 58, 6, 5), (22, 58, 6, 5), (-28, 68, 7, 7), (28, 69, 7, 7), (-13, 66, 8, 6), (14, 66, 8, 6), (-21, 79, 8, 7), (22, 80, 8, 7), (0, 72, 9, 7), (-9, 86, 9, 7), (11, 87, 9, 7), (0, 91, 9, 6)]
    return arbre((31, 8, 0), tr, tons, ecorce, lambda T, X: coule(T, bas([(-24, 54, 9, 7), (24, 54, 9, 7), (-10, 62, 9, 6), (10, 62, 9, 6), (0, 66, 8, 6), (-19, 55, 6, 6), (19, 55, 6, 6), (-7, 56, 6, 5), (7, 56, 6, 5)], X), V(X), S(X), 2, 4.2, .95, 2.2, .15, 2, .62), lambda T, X: coule(T, bas(F, X), V(X), S(X), 5, 7, 1.2, 2.8, .06), fentes=16, fond_tons=interne(tons), mini=2)
def tres_haut():
    im = neuve(26, 7, 0); garnit(im, feuillage(im, bas([(0, 78, 14, 7)]), [NUIT[0]]*4, 'ronde', 3), NUIT)
    t = bois(im, [bas(c) for c in [courbe((0, 1, 6), (0, 10, 4.8), (1, 40, 4), (0, 70, 3.2), (0, 92, 2)), courbe((0, 56, 2.6), (-9, 69, 1.9), (-18, 82, 1)), courbe((0, 52, 2.6), (10, 66, 1.9), (20, 82, 1)), courbe((0, 40, 1.6), (6, 44, 1.1), (10, 50, .7)), courbe((1, 28, 1.6), (-6, 33, 1.1), (-9, 39, .7)), racine(-15, 14, 4), racine(15, 13, 4, -2), [(0, 5, 3), (2, -4, 1.4)]]], MORT, 14, 5)
    feuillage(im, bas([(-3, 101, 14, 8), (12, 97, 13, 8), (-18, 90, 13, 8), (22, 88, 13, 8), (2, 87, 16, 8), (-11, 79, 11, 6), (12, 78, 11, 6)]), NUIT, 'ronde', 11, sur=t); return allege(im)
def chene_noir():
    """un tronc vrillé, des branches qu'on voit, et des paquets de feuilles séparés : la lumière accroche le haut droit de chacun"""
    im = neuve(33, 8, 0)
    t = bois(im, [bas(c) for c in [courbe((0, 0, 10), (-2, 9, 8.6), (2, 20, 7.6), (0, 30, 6.6), (3, 42, 4.6), (0, 56, 3.4), (3, 72, 1.6)), courbe((-2, 24, 5), (-14, 31, 3.8), (-22, 42, 2.8), (-34, 48, 1.4)), courbe((-15, 32, 2.4), (-14, 46, 1.8), (-21, 60, 1)), courbe((3, 26, 5), (16, 32, 3.8), (24, 44, 2.8), (35, 48, 1.4)), courbe((20, 38, 2.4), (19, 52, 1.8), (25, 64, 1)), courbe((-3, 30, 1.8), (-8, 36, 1.2), (-9, 43, .7))]], MORT, 22, 5)
    for c in (racine(-25, 15, 5.4), racine(24, 15, 5.4, -2), courbe((1, 10, 4), (2, 3, 3), (3, -5, 1.4))): t.update(bois(im, [bas(c)], MORT, 0, 5, 0, t))
    feuillage(im, bas([(-29, 73, 10, 6), (-20, 69, 10, 7), (-35, 56, 12, 7), (-26, 51, 9, 5), (26, 73, 13, 7), (17, 68, 9, 5), (37, 56, 12, 7), (28, 51, 9, 5), (-6, 86, 13, 8), (9, 84, 13, 7), (2, 77, 12, 6)]), NUIT, 'ronde', 9, (3, 2), 1.05, 3, t); return trou(allege(im), -4, 24, 6, 10, MORT)
def sapin_mourant():
    """le haut vit encore ; dessous, des branches sèches qui tombent"""
    im = resineux([(70, 19, 17), (80, 14.5, 17), (89, 11, 15), (97, 7.5, 13), (104, 5, 10)], tons=NUIT, ecorce=MORT, large=4.4, g=8, fleche=3, manque=((0, 0), (0, 2), (0, 5), (1, 6)),
                  seches=[courbe((0, 54, 1.8), (12, 55, 1.3), (22, 47, .7)), courbe((0, 47, 1.9), (-13, 49, 1.4), (-24, 40, .7)), courbe((-12, 48, 1), (-17, 51, .6)), courbe((0, 38, 1.8), (10, 39, 1.3), (17, 33, .7)), courbe((0, 32, 1.6), (-7, 34, 1.1), (-11, 31, .7))])
    return allege(im)
def bouleaux3():
    T3 = [courbe((0, 2, 2.6), (0, 30, 2.1), (1, 70, 1.3)), courbe((-1, 5, 2.6), (-6, 20, 2.1), (-10, 36, 1.8), (-17, 60, 1.1)), courbe((1, 5, 2.6), (7, 20, 2.1), (12, 38, 1.8), (18, 60, 1.1)), racine(-10, 8, 2), racine(10, 8, 2, -2), [(0, 4, 2), (1, -3, 1.2)]]
    return bouleau2(T3, [(1, 91, 8, 7), (-9, 83, 9, 7), (10, 82, 9, 7), (0, 76, 10, 7), (-18, 71, 8, 7), (19, 70, 8, 7), (-9, 66, 9, 6), (10, 65, 9, 6), (-20, 60, 7, 5), (21, 59, 7, 5), (0, 62, 8, 5)], (1, 74, 26, 24), (21, 6, 0), 8, fond=[(-13, 56, 9, 6), (14, 56, 9, 6), (0, 58, 9, 6)])
B_HAUT = [courbe((0, 1, 3), (0, 9, 2.4), (-1, 44, 2), (1, 90, 1)), courbe((-1, 46, 1.4), (4, 56, 1.1), (8, 68, .7)), courbe((-1, 54, 1.4), (-5, 64, 1), (-8, 74, .7)), [(-1, 3, 1.6), (-5, 0, 1)], [(1, 3, 1.6), (5, -1, 1)]]
B_JEUNE = [courbe((0, 1, 2.2), (0, 8, 1.8), (1, 32, 1.4), (0, 52, .9)), courbe((0, 25, 1.1), (4, 32, .9), (6, 40, .6)), [(-1, 2, 1.2), (-4, 0, .8)], [(1, 2, 1.2), (4, -1, .8)]]
# les seuls qu'on coupe (l'utilisateur, 26/12) ; `chute.py` en tire la souche et la chute
def dit(tronc, devant=(), fond=(), **k): return dict(tronc=tronc, devant=devant, fond=fond, **k)
NU = dict(zip(ECORCE, gam('9c6428 cc9450 ecc484 fce4b4')))      # le bois sous l'écorce, ton pour ton
@functools.lru_cache(None)
def ecorcee(code):
    """la partie du tronc sans écorce : {(à droite, en haut) depuis le pied: est-ce le bord du haut}, déchirée en haut et en bas"""
    c = COUPES[code]['tronc'][0]; px = pose(**COUPES[code]).load(); R = {}; a0 = None
    for h in range(26, 10, -1):
        (x0, h0, _), (x1, h1, _) = next((p, q) for p, q in zip(c, c[1:]) if p[1] <= h <= q[1]); y = SOL-h; a = b = round(CX+x0+(x1-x0)*(h-h0)/(h1-h0))
        while px[a-1, y] in NU: a -= 1
        while px[b+1, y] in NU: b += 1
        a0 = a0 or a
        for x in range(a, b+1):
            d = (0, 1, 2, 1, 0, 1, 1, 2, 0, 1, 2, 0, 1, 0, 1, 2)[(x-a0) % 16]      # la même dent sur toute la hauteur, même là où le tronc s'élargit
            if 12+d % 2 <= h <= 25-d: R[x-CX, h] = h == 25-d
    nu = lambda q: R.get(q) is False
    return {(x, h): haut for (x, h), haut in R.items() if (nu((x, h-1)) if haut else nu((x, h-1)) or nu((x, h+1)))}      # aucun pixel clair tout seul là où le bord du tronc fait une marche
def ecorce_nue(im, code, cote=0, fente=3, ou=None, dans=()):
    """le signe « ça se coupe » (choisi par l'utilisateur, 26/12) : le bas du tronc est écorcé, le bois clair se voit de loin.
    cote (-1 : à gauche, 1 : à droite) : une fente de hache, fine, là où l'on se place pour frapper ; `fente` : sa longueur, elle s'allonge à chaque coup.
    Pour un arbre qui penche, `ou` : (à droite, en haut) → le même point, `dans` : les pixels de son tronc"""
    px = im.load(); R = ecorcee(code); pres = {}
    if not ou: pres = {(CX+x, SOL-h): (0, haut) for (x, h), haut in R.items()}
    else:
        for i in range(-36, 37):      # chaque pixel du tronc penché prend la matière du point qui tombe le plus près de son centre ; sous l'écorce enlevée, le bois est nu jusqu'à la coupe
            for j in range(27, 97):
                x, h = i/3, j/3; X, Y = ou((x, h)); X += CX; Y = SOL-Y; q = round(X), round(Y); d = (X-q[0])**2+(Y-q[1])**2
                if q in dans and (q not in pres or d < pres[q][0]): pres[q] = d, False if h < 14 else R.get((round(x), round(h)))
    clair = {q for q, (_, haut) in pres.items() if haut is False}
    for q, (_, haut) in pres.items():
        if haut is not None and px[q] in NU and not (ou and haut is False and sum(v in clair for v in voisins(q)) < 2): px[q] = ECORCE[0] if haut else NU[px[q]]
    if cote:
        bord = CX+cote*max(cote*x for x, h in R if h == 14); y = SOL-14; px[bord, y-1] = N
        for k in range(fente+1):
            px[bord-cote*k, y] = N if k < fente else ECORCE[1]
            if k < fente and px[bord-cote*k, y+1] != N: px[bord-cote*k, y+1] = NU[ECORCE[3]]      # la lèvre du bas prend la lumière
    return im
COUPES = {
 '1A': dit(P1, F1, D1),
 '1D': dit([[(0, 1, 5.4), (-1, 9, 4.4), (1, 30, 4), (-1, 52, 3.2), (1, 76, 2)], [(0, 36, 2.6), (11, 44, 2), (20, 50, 1.2)], [(0, 42, 2.6), (-10, 50, 2), (-18, 56, 1.2)]]+pied(13, 4.6), [(0, 99, 13, 8), (-12, 90, 12, 8), (13, 89, 12, 8), (1, 83, 14, 8), (-20, 62, 12, 7), (22, 57, 12, 7), (-12, 54, 9, 5), (14, 50, 9, 5)], [(0, 76, 12, 7)], ombre=(22, 6, 0)),
 '1E': dit([[(0, 1, 6), (0, 9, 5), (-2, 22, 4.6), (2, 38, 3.6), (0, 56, 2.6), (3, 74, 1.4)], [(-2, 24, 3.2), (-14, 36, 2.4), (-26, 46, 1.4)], [(2, 34, 3), (14, 42, 2.2), (26, 54, 1.4)], [(1, 54, 2), (-9, 64, 1.4), (-14, 72, 1)]]+pied(15, 5.4)+[[(0, 4, 3), (2, -3, 1.6)]], [(-28, 54, 13, 8), (-20, 47, 9, 5), (28, 62, 13, 8), (20, 55, 9, 5), (6, 85, 14, 8), (-14, 78, 12, 8), (3, 76, 10, 5)]),
}
ESPECES = [
 ('Le chêne', [
  ('à couper', lambda: ecorce_nue(chene(), '1A', cote=-1)),
  ('vieux, énorme', lambda: gros_chene(VERT, ECORCE, (-4, 24, 5, 9))),
  ('jeune', lambda: pose([[(0, 1, 3.6), (0, 8, 2.8), (0, 24, 2.4), (1, 40, 1.8)], [(0, 24, 1.6), (-6, 33, 1.2), (-9, 38, .8)], [(0, 22, 1.6), (7, 32, 1.2), (10, 38, .8)]]+pied(8, 3.2, 4), [(-2, 62, 11, 7), (9, 55, 10, 7), (-11, 52, 10, 7), (1, 48, 12, 7), (-7, 41, 8, 4), (9, 42, 8, 5)], [(0, 39, 12, 5)], ombre=(16, 5, 0), fentes=4)),
  ('à couper, haut', lambda: ecorce_nue(pose(**COUPES['1D']), '1D', cote=1)),
  ('à couper, ajouré', lambda: ecorce_nue(pose(**COUPES['1E']), '1E', cote=-1)),
  ('automne', lambda: chene(tons=ROUILLE)),
 ]),
 ('Le sapin', [
  ('normal', sapin),
  ('élancé', lambda: sapin([(34, 18.5, 20), (45, 17, 18), (56, 15, 17), (66, 13.5, 17), (76, 11.5, 16), (86, 9, 15), (95, 7, 13), (103, 5, 11)], .9, ombre=(16, 5, 0), g=7)),
  ('large', lambda: sapin([(38, 35, 24), (51, 30, 24), (64, 24, 22), (76, 17.5, 20), (87, 10.5, 16)], 1.25, ombre=(28, 7, 0), g=9)),
  ('vieux', lambda: sapin([(33, 23, 20), (45, 25, 18), (58, 21, 17), (70, 17, 16), (80, 13, 15), (90, 9, 15), (97, 6, 11)], 1.1, manque=((0, 1), (0, 5), (1, 0), (2, 6)), tons=BLEUTE, g=12, ecorce=GRIS)),
  ('jeune', lambda: sapin([(25, 17, 16), (34, 14.5, 15), (43, 11.5, 14), (52, 8, 12), (59, 5, 10)], .75, ombre=(14, 4, 0), g=5)),
  ('sous la neige', sapin_neige),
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
  ('normal', lambda: bouleau2(B_T, B_F, (1, 74, 20, 26), fond=[(-9, 55, 7, 6), (10, 55, 8, 7), (0, 60, 9, 6)])),
  ('trois troncs', bouleaux3),
  ('fin et haut', lambda: bouleau2(B_HAUT, [(1, 102, 5, 5), (-4, 94, 6, 6), (6, 91, 6, 6), (-6, 84, 6.5, 6), (4, 81, 7, 6), (-5, 74, 6.5, 6), (8, 71, 6, 6), (0, 68, 6, 5)], (1, 84, 14, 24), (14, 4, 0), 11, fond=[(-5, 67, 5, 5), (7, 66, 5, 5)])),
  ('pleureur', None),
  ('jeune', lambda: bouleau2(B_JEUNE, [(0, 63, 4.5, 5), (-4, 56, 5, 5), (5, 54, 5, 5), (-5, 48, 5, 5), (6, 46, 5, 5), (0, 44, 5, 4)], (0, 52, 12, 14), (12, 4, 0), 6, fond=[(0, 40, 6, 4)])),
  ('automne', lambda: bouleau2(B_T, B_F, (1, 74, 20, 26), tons=OR, fond=[(-9, 55, 7, 6), (10, 55, 8, 7), (0, 60, 9, 6)], sombre=gam('5c3400 5c3400 8a5204 8a5204'))),
 ]),
 ("L'arbre tordu", [
  ('comme avant', lambda: tordu()),
  ('mort, sans feuilles', lambda: tordu(devant=[], ecorce=GRIS, tronc=P5+[[(-27, 50, .9), (-33, 58, .6)], [(28, 58, .9), (35, 66, .6)], [(17, 62, .8), (12, 72, .6)], [(2, 73, .9), (7, 84, .6)], [(-8, 70, .8), (-13, 80, .6)], [(-19, 56, .8), (-24, 66, .6)]])),
  ('vert très sombre', lambda: tordu(tons=SOMBRE)),
  ('penché, avec de la mousse', None),
  ('trapu, grand creux', lambda: tordu(tronc=[[(0, 1, 10), (0, 12, 8.6), (1, 26, 8), (0, 34, 6.4)], [(-4, 30, 4.4), (-15, 40, 3), (-21, 52, 2), (-29, 56, 1)], [(3, 30, 4.4), (14, 42, 3), (16, 54, 2), (25, 62, 1)], [(0, 32, 3.4), (-3, 48, 2.2), (2, 62, 1.2)]]+pied(24, 9)+[[(1, 5, 4), (4, -4, 1.8)]], devant=[(-28, 63, 12, 7), (-18, 58, 9, 5), (1, 73, 14, 8), (-9, 66, 9, 5), (26, 69, 13, 7), (15, 62, 10, 5)], creux=(-5, 24, 8, 12), ombre=(32, 8, 0), fentes=20)),
  ('feuilles violettes', lambda: tordu(tons=MAUVE)),
 ]),
 ('De nouvelles espèces', [
  ('peuplier', peuplier),
  ('saule pleureur', None),
  ('pommier', lambda: pose([[(0, 1, 4.6), (0, 8, 3.8), (-1, 20, 3.6), (0, 30, 3), (0, 42, 2.4)], [(-1, 22, 2.6), (-10, 32, 2), (-16, 38, 1.2)], [(0, 20, 2.6), (10, 31, 2), (16, 38, 1.2)]]+pied(11, 4), [(-4, 67, 14, 8), (12, 61, 13, 8), (-18, 55, 12, 8), (22, 50, 11, 8), (1, 53, 14, 8), (-13, 44, 12, 7), (11, 42, 13, 7)], [(0, 39, 15, 6)], tons=PEUPLIER, ombre=(24, 6, 0), fruits=[(-17, 57), (-8, 47), (3, 60), (14, 51), (24, 53), (6, 43), (-20, 45), (-6, 70), (16, 65)])),
  ('cyprès', lambda: pose([[(0, 1, 3.6), (0, 9, 3), (0, 50, 2)]]+pied(8, 3.2, 4), [(0, 100, 2, 6), (0, 96, 3.4, 7), (0, 90, 5, 9), (2, 82, 6.5, 11), (-2, 72, 7.5, 11), (3, 60, 8, 11), (-3, 50, 8.5, 11), (3, 40, 8.5, 9), (-3, 34, 7, 6)], tons=SOMBRE, feuille='pendante', ombre=(14, 5, 0), fentes=4)),
  ('érable rouge', lambda: pose([[(0, 1, 5), (0, 9, 4), (-1, 28, 3.6), (0, 46, 2.8), (1, 64, 1.6)], [(-1, 32, 2.4), (-10, 43, 1.8), (-18, 52, 1)], [(0, 30, 2.4), (11, 42, 1.8), (18, 51, 1)]]+pied(13, 4.4), [(0, 96, 9, 8), (-9, 86, 12, 9), (11, 84, 12, 9), (-20, 71, 12, 9), (21, 69, 13, 9), (1, 74, 14, 9), (-14, 58, 13, 8), (14, 57, 13, 8), (0, 55, 9, 6)], [(-10, 50, 12, 7), (11, 50, 12, 7)], tons=ROUGE, ecorce=GRIS, ombre=(23, 6, 0))),
  ('olivier', olivier),
 ]),
 ('Le marécage', [
  ('tordu, la mousse pend', lambda: tordu(tons=MARAIS, ecorce=VASE, devant=F5+[(-33, 47, 2.6, 8), (-26, 46, 2.6, 9), (-14, 48, 2.4, 6), (33, 53, 2.6, 9), (26, 54, 2.6, 7), (13, 64, 2.4, 7), (-14, 68, 2.4, 7)])),
  ('sur ses racines', lambda: couronne(paletuvier(), [(-20, 68, 13, 6), (21, 67, 13, 6), (0, 84, 15, 7), (-11, 77, 11, 6), (12, 76, 11, 6), (0, 73, 11, 5)], MARAIS)),
  ('le pied enflé', lambda: pose([[(0, 0, 11), (0, 6, 9), (0, 16, 5.6), (1, 30, 4), (0, 60, 3), (0, 88, 1.6)], [(0, 54, 2), (-12, 60, 1.4), (-19, 60, .8)], [(0, 60, 2), (13, 68, 1.4), (20, 68, .8)], [(0, 74, 1.6), (-10, 80, 1)], [(-5, 8, 4), (-15, 0, 1.6)], [(5, 8, 4), (15, -1, 1.6)], [(0, 6, 4), (0, -4, 1.8)]], [(-18, 62, 11, 5), (-24, 53, 2.6, 8), (-16, 53, 2.6, 9), (-10, 55, 2.4, 6), (19, 70, 11, 5), (25, 61, 2.6, 8), (17, 60, 2.6, 9), (11, 62, 2.4, 6), (-10, 84, 11, 5), (-15, 76, 2.4, 7), (4, 97, 10, 7), (9, 88, 8, 5)], tons=SOMBRE, ecorce=VASE, ombre=(28, 7, 0), fentes=16)),
  ('mort, des champignons', mort_champignons),
  ('cassé', lambda: pose([[(0, 1, 8), (0, 9, 6.6), (-1, 26, 6), (0, 40, 5.4)], [(-4, 38, 1.8), (-5, 52, .7)], [(0, 38, 2), (1, 47, .7)], [(4, 38, 1.8), (5, 57, .7)], [(4, 26, 2.6), (15, 34, 1.8), (22, 45, 1)], [(-5, 20, 2), (-13, 25, 1.2), (-16, 31, .7)]]+pied(20, 7)+[[(0, 5, 3.6), (3, -4, 1.6)]], [(22, 50, 9, 5), (17, 45, 6, 3), (26, 42, 2.4, 6)], tons=MARAIS, ecorce=VASE, champi=[(-6, 14), (0, 25)], ombre=(27, 7, 0), fentes=16)),
  ('saule du marais', None),
 ]),
 ('La forêt noire', [
  ('sapin noir', lambda: resineux([(50, 22, 20), (60, 19.5, 19), (70, 17, 18), (80, 14, 17), (89, 10.5, 15), (97, 7.5, 13), (104, 5, 10)], tons=NUIT, ecorce=MORT, large=4, g=8, fleche=3)),
  ('très haut', tres_haut),
  ('chêne noir, vrillé', chene_noir),
  ('griffu', lambda: tordu(devant=[], creux=(-4, 27, 4, 7), tronc=[[(1, 1, 7), (0, 9, 5.6), (-4, 22, 4.8), (1, 36, 4), (7, 50, 3), (4, 64, 2), (-4, 74, 1.2), (-12, 74, .7)], [(-3, 24, 3), (-15, 34, 2.4), (-25, 34, 1.6), (-31, 25, .7)], [(-18, 34, 1.6), (-26, 44, 1.2), (-34, 42, .6)], [(4, 42, 3), (17, 50, 2.2), (28, 47, 1.5), (34, 37, .7)], [(18, 50, 1.6), (27, 60, 1.2), (36, 58, .6)], [(5, 58, 2), (13, 71, 1.4), (23, 72, .7)], [(3, 66, 1.4), (5, 80, 1), (-1, 87, .6)]]+pied(21, 6.6)+[[(1, 4, 3.4), (4, -4, 1.4)]])),
  ('sapin mourant', sapin_mourant),
  ("en arche", lambda: tordu(tons=NUIT, creux=None, dx=-22, ombre=(22, 6, -20), tronc=[[(0, 1, 6.4), (-1, 9, 5.2), (-3, 26, 4.6), (2, 44, 4), (14, 58, 3.2), (30, 62, 2.6), (44, 52, 2), (51, 38, 1.2), (52, 28, .7)], [(1, 42, 2.4), (-5, 56, 1.6), (-6, 66, 1)], [(20, 60, 2), (24, 74, 1.2)], [(38, 58, 1.6), (50, 64, 1)]]+pied(18, 6), devant=[(-5, 72, 12, 6), (22, 79, 14, 7), (10, 71, 11, 5), (47, 66, 11, 6), (36, 71, 10, 5), (51, 40, 5, 4), (49, 31, 2.4, 7), (54, 32, 2.2, 6), (31, 53, 2.4, 7), (24, 54, 2.2, 6)])),
 ]),
 ('Le saule', [
  ('en mèches', fontaine), ('en boule', retombant), ('têtard', tetard),
  ('en mèches, au marais', lambda: fontaine(MARAIS, VASE)), ('en boule, au marais', lambda: retombant(MARAIS, VASE)), ('têtard, au marais', lambda: tetard(MARAIS, VASE)),
 ]),]

def planches():
    """pour chaque espèce, six arbres ; le chiffre dit l'espèce, la lettre dit lequel"""
    import outils
    K = 3; pas = 104; h = 162; lui = outils.tient('bûcheron', 'plaines', 'hache', 'S')
    for p in range((len(ESPECES)+1)//2):
        L_, H_ = pas*6, h*len(ESPECES[p*2:p*2+2]); im = herbe(L_, H_); textes = []
        for r, (nom, liste) in enumerate(ESPECES[p*2:p*2+2]):
            y = r*h+136; textes.append((L_//2, r*h+3, f'{p*2+r+1}. {nom}', 26))
            for i, (n, f) in enumerate(liste):
                if not f: continue      # refusé : la case reste vide, les autres gardent leur lettre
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
