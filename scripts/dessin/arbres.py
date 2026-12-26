"""Les arbres de l'île : cinq espèces, dessinées à la taille du PNJ de base (28 px). La lumière vient d'en haut à droite.
Un arbre = un tronc et ses branches (`bois`), puis des touffes posées du fond vers l'avant (`touffe`) ; une touffe est faite de feuilles, et c'est
la feuille entière qui est claire ou sombre : le bord d'un ton suit donc les feuilles. `python3 scripts/dessin/arbres.py` → art/patrons/arbres.png"""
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

def chene():
    im = neuve(26, 7); x, y = CX, SOL
    feuillage(im, [(x-16, y-50, 13, 9), (x+16, y-51, 13, 9), (x, y-47, 14, 9)], [VERT[0], VERT[0], VERT[1], VERT[1]], g=3)
    t = bois(im, [[(x-1, y-1, 6.4), (x-1, y-9, 5.4), (x, y-22, 5), (x-1, y-32, 5), (x, y-46, 3.6)], [(x-2, y-28, 3.4), (x-10, y-38, 2.6), (x-15, y-46, 1.8)], [(x+1, y-26, 3.4), (x+10, y-37, 2.6), (x+16, y-46, 1.8)],
                  [(x-3, y-6, 3.6), (x-9, y-1, 2.4), (x-15, y+1, .8)], [(x+2, y-6, 3.6), (x+9, y-1, 2.4), (x+14, y+2, .8)], [(x, y-4, 3), (x+1, y+3, 1.6)]], ECORCE, 9, 5)
    feuillage(im, [(x-3, y-85, 15, 9), (x+12, y-80, 14, 10), (x-17, y-75, 14, 10), (x+25, y-66, 12, 10), (x-27, y-60, 12, 9), (x+2, y-70, 17, 11), (x-13, y-56, 13, 8), (x+16, y-55, 14, 8), (x+1, y-50, 9, 5)], VERT, g=11, sur=t)
    return im

def sapin():
    """des branches une à une, étage par étage, du bas vers le haut"""
    im = neuve(20, 6); x, y = CX, SOL; r = random.Random(4)
    t = bois(im, [[(x, y-1, 4), (x, y-8, 3.4), (x, y-40, 2.6)], [(x-1, y-4, 2.4), (x-6, y, 1.4), (x-8, y+1, .7)], [(x+1, y-4, 2.4), (x+6, y+1, 1.4), (x+8, y+2, .7)]], ECORCE, 4, 2)
    T = {}
    etages = [(y-35, 26, 22), (y-47, 22.5, 21), (y-59, 19, 20), (y-70, 15, 18), (y-81, 11, 17), (y-91, 7, 14)]      # le haut de l'étage, sa demi-largeur, sa hauteur
    for e, (haut, l, h) in enumerate(etages):
        neuf = {}; n = 7 if e < 4 else 5 if e < 5 else 3
        ordre = sorted(range(n), key=lambda k: -abs(k-(n-1)/2))      # les branches de côté d'abord, celles de devant par-dessus
        for k in ordre:
            a = (k-(n-1)/2)/((n-1)/2); bx, by = x+a*l+r.uniform(-1, 1), haut+h*(1-.3*a*a)+r.uniform(-1, 1); m = 26
            for i in range(m+1):
                s = i/m; px_, py = x+(bx-x)*s, haut+(by-haut)*(s**(.8 if abs(a) > .3 else 1)); w = (1.6+3.6*math.sin(min(1, s*1.2)*math.pi*.6))*(1 if s < .7 else (1-s)/.3)*(.8+.05*(5-e))
                for j in range(-6, 7):
                    if abs(j) <= w+.2:
                        q = (round(px_+j), round(py)); lum = a*.42+j/6*.5-abs(s-.42)*1.5+.42-(.5 if s > .72 else 0)
                        neuf[q] = 3 if lum > .55 else 2 if lum > .08 else 1 if lum > -.42 else 0
        for q in list(T):
            if q not in neuf and any((q[0]+d, q[1]-f) in neuf for d, f in ((0, 1), (0, 2), (0, 3), (1, 2))): T[q] = max(0, T[q]-(2 if (q[0], q[1]-1) in neuf else 1))
        T.update(neuf)
    for k in range(4): T[(x, y-94+k)] = 2
    px = im.load()
    for (a, b) in t:
        if any((a, b-k) in T for k in range(1, 6)) and (a, b) not in T and px[a, b][:3] != (0, 0, 0): px[a, b] = tuple(int(c*.6) for c in px[a, b][:3])+(255,)
    for q in [q for q in T if sum(v in T for v in voisins(q)) <= 1 and q[1] > y-88]: del T[q]
    propre(T, 5)
    trait(im, T); px = im.load()
    for q, c in T.items(): px[q] = SAPIN[c]
    return im

def pin():
    im = neuve(18, 5, -3); x, y = CX-6, SOL
    feuillage(im, [(x+22, y-60, 11, 5)], PIN[:3]+PIN[2:3], 'aiguille', 2, (4, 2))
    t = bois(im, [[(x, y-1, 4.4), (x, y-10, 3.6), (x+3, y-28, 3.2), (x+8, y-46, 2.8), (x+8, y-64, 2.2), (x+5, y-78, 1.4)], [(x+7, y-42, 2), (x+15, y-51, 1.5), (x+22, y-56, 1)], [(x+8, y-54, 1.8), (x-3, y-60, 1.4), (x-11, y-62, 1)],
                  [(x-2, y-4, 2.4), (x-7, y, 1.4), (x-10, y+1, .7)], [(x+2, y-4, 2.4), (x+7, y+1, 1.4)]], ROUX, 9, 6)
    feuillage(im, [(x-13, y-65, 13, 6), (x+24, y-62, 13, 6), (x+18, y-80, 13, 6), (x-2, y-83, 15, 7), (x+8, y-90, 14, 6), (x+7, y-74, 9, 4)], PIN, 'aiguille', 8, (4, 2), 1.1, 2, t)
    return im

def bouleau():
    im = neuve(17, 5); x, y = CX, SOL
    feuillage(im, [(x-10, y-52, 9, 12), (x+11, y-54, 10, 13), (x, y-56, 9, 9)], gam('0c2c10 0c2c10 1c4410 1c4410'), 'pendante', 5, (3, 2))
    t = bois(im, [[(x-1, y-1, 3.4), (x-1, y-8, 2.7), (x+1, y-30, 2.4), (x, y-52, 2), (x+1, y-70, 1.2)], [(x+1, y-34, 1.6), (x+8, y-46, 1.2), (x+11, y-56, .8)], [(x, y-42, 1.5), (x-7, y-52, 1.1), (x-10, y-60, .7)],
                  [(x-2, y-3, 1.8), (x-6, y, 1)], [(x, y-3, 1.8), (x+5, y+1, 1)]], BLANC, 0, 3, 9)
    feuillage(im, [(x+2, y-90, 8, 9), (x-6, y-80, 9, 9), (x+10, y-78, 9, 10), (x-12, y-68, 8, 11), (x+3, y-70, 9, 9), (x+15, y-63, 7, 11), (x-15, y-55, 6, 9), (x-3, y-60, 7, 8)], BOULEAU, 'pendante', 9, (3, 2), .95, 3, t)
    return im

def tordu():
    im = neuve(24, 6); x, y = CX, SOL
    t = bois(im, [[(x+2, y-1, 6.4), (x+1, y-9, 5), (x-4, y-20, 4.4), (x-3, y-31, 4), (x+4, y-42, 3.4), (x+5, y-54, 2.4), (x, y-66, 1.4), (x+2, y-74, .7)], [(x-4, y-27, 2.8), (x-14, y-36, 2.2), (x-20, y-47, 1.6), (x-27, y-50, .8)], [(x-19, y-45, 1.3), (x-19, y-57, .7)],
                  [(x+3, y-41, 2.4), (x+15, y-45, 2), (x+21, y-55, 1.4), (x+28, y-58, .7)], [(x+19, y-51, 1.2), (x+17, y-63, .7)], [(x+5, y-54, 1.4), (x+12, y-66, .8)], [(x, y-62, 1.2), (x-8, y-70, .7)],
                  [(x, y-6, 3.4), (x-8, y-2, 2.4), (x-17, y+1, 1)], [(x+4, y-6, 3.4), (x+12, y-1, 2.2), (x+19, y-1, .9)], [(x+2, y-4, 3), (x+4, y+4, 1.4)]], MORT, 12, 7)
    px = im.load(); d = ImageDraw.Draw(im); d.ellipse((x-5, y-26, x-1, y-19), fill=N); d.line((x-1, y-25, x, y-20), fill=MORT[3])      # le creux
    feuillage(im, [(x-21, y-62, 10, 7), (x-29, y-55, 10, 6), (x-16, y-55, 9, 5), (x+18, y-70, 11, 7), (x+29, y-62, 10, 6), (x+19, y-62, 8, 4), (x+2, y-84, 13, 7), (x-10, y-77, 11, 6), (x+8, y-77, 9, 5)], NOIR, 'ronde', 6, (3, 2), 1., 2, t)
    return im
ARBRES = [('le chêne', chene), ('le sapin', sapin), ('le pin', pin), ('le bouleau', bouleau), ("l'arbre tordu", tordu)]

def planche():
    """les cinq, seuls avec le bûcheron pour la taille ; dessous, un bois où ils se mélangent"""
    import outils
    from PIL import ImageFont
    pol = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20); K = 3; pas = 106; L_, H_ = pas*5, 376
    im = herbe(L_, H_); gens = {d: outils.tient('bûcheron', 'plaines', 'hache', d) for d in ('S', 'E', 'O', 'SE')}
    def pose(a, x, y): im.alpha_composite(a, (max(0, x-CX), y-SOL), (max(0, CX-x), 0))
    def lui(d, x, y): im.alpha_composite(ombre(), (x-9, y-4)); im.alpha_composite(gens[d], (x-42, y-54))
    for i, (n, f) in enumerate(ARBRES): pose(f(), i*pas+48, 122); lui('S', i*pas+88, 124)
    bois_ = [(0, 44, 268), (1, 94, 256), (3, 142, 264), (0, 200, 260), (1, 256, 254), (1, 290, 264), (2, 344, 258), (3, 394, 266), (4, 440, 260), (0, 486, 270),
             (1, 28, 336), (0, 100, 342), (3, 186, 346), (2, 322, 344), (1, 392, 350), (4, 454, 356), (1, 500, 362)]
    choses = sorted([(y, 0, k, x) for k, x, y in bois_]+[(345, 1, 'O', 126), (347, 1, 'E', 296)], key=lambda c: c[0])
    faits = [f() for _, f in ARBRES]
    for y, g, k, x in choses: lui(k, x, y) if g else pose(faits[k], x, y)
    im = im.resize((L_*K, H_*K), 0); d = ImageDraw.Draw(im)
    for i, (n, _) in enumerate(ARBRES): d.text((i*pas*K+K*48, 134*K), f'{i+1}. {n}', font=pol, fill=(255, 255, 255, 255), anchor='mt', stroke_width=3, stroke_fill=N)
    im.convert('RGB').save(os.path.join(D, 'arbres.png'))

def ombre(): o = Image.new('RGBA', (18, 8)); ImageDraw.Draw(o).polygon([(3, 0), (14, 0), (17, 3), (17, 4), (14, 7), (3, 7), (0, 4), (0, 3)], fill=(0, 0, 0, 120)); return o
def herbe(w, h):
    r = random.Random(5); im = Image.new('RGBA', (w, h), hx('2e6a22')); d = ImageDraw.Draw(im)
    for _ in range(w*h//330): x, y = r.randrange(w), r.randrange(h); c = hx(r.choice(('3c822c', '3c822c', '245718'))); d.line((x, y, x, y+2), fill=c); d.line((x+2, y+1, x+2, y+2), fill=c)
    return im
if __name__ == '__main__': planche()
