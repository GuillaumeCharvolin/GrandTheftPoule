# Le personnage lambda : plusieurs versions à comparer, 8 directions x 3 poses (debout, un pas, l'autre pas).
# Chaque partie est une forme, posée de l'arrière vers l'avant avec son contour ; la lumière est calculée APRES le retournement :
# elle vient toujours d'en haut à droite, dans les 8 directions. python3 scripts/dessin/lambda_.py -> art/patrons/lambda.png
import sys; sys.dont_write_bytecode = True
import os
from math import sqrt
from PIL import Image
from pieces import hx
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'patrons')
W, H, CX, SOL = 32, 40, 16, 36
NOIR = hx('000000')
TONS = {k: [hx(c) for c in v.split()] for k, v in {'poil': '7a4420 54290f 321607', 'peau': 'ffb888 ffb888 e89a6c', 'main': 'ffb888 e89a6c a86440', 'habit': '4a86d8 2c5cac 1a3878', 'braies': '8a6440 644426 422a14', 'botte': '4a3424 33221a 20140e'}.items()}
DIRS = ['S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO']
VERS = {'NO': 'NE', 'O': 'E', 'SO': 'SE'}
#        demi-tête, haut. tête, début du visage, demi-torse, haut. torse, larg. bras, jambes (haut., larg., écart), taille serrée, yeux
VERSIONS = {
 'A': dict(h=5, n=10, f=6, t=4, b=8, a=3, j=(4, 3, 2), v=0, yeux='large'),   # les proportions de son garde
 'B': dict(h=5, n=10, f=6, t=4, b=8, a=3, j=(4, 3, 2), v=1, yeux='petit'),   # le même, taille serrée, yeux plus petits
 'C': dict(h=5, n=10, f=6, t=3, b=8, a=2, j=(6, 2, 1), v=0, yeux='petit'),   # mince, haut sur jambes
 'D': dict(h=6, n=12, f=7, t=4, b=7, a=2, j=(3, 3, 1), v=0, yeux='grand'),   # grosse tête, petit corps
 'E': dict(h=4, n=9, f=5, t=4, b=9, a=2, j=(6, 3, 1), v=1, yeux='point'),    # petite tête, adulte
 'F': dict(h=5, n=10, f=5, t=3, b=7, a=2, j=(4, 2, 1), v=0, yeux='point'),   # le plus simple
 'G': dict(h=5, n=11, f=6, t=3, b=8, a=3, j=(5, 3, 1), v=0, yeux='grand'),   # visage plus haut, grands yeux
 'H': dict(h=5, n=10, f=6, t=4, b=8, a=3, j=(4, 3, 2), v=1, yeux='carre'),   # yeux noirs carrés
}
OEIL = {'large': ['##w', 'bbb'], 'petit': ['#w', 'bb'], 'grand': ['##', 'bw', 'bb'], 'point': ['#', '#'], 'carre': ['##', '##']}   # le même pour les deux yeux, dans toutes les vues

class Dessin:
    def __init__(s, miroir): s.p, s.m = {}, miroir
    def x(s, x): return -x if s.m else x
    def forme(s, rangs, y0, nuance=0, zones=None, base='habit', trait=NOIR):
        """rangs : [(x0, x1)...] de haut en bas ; zones(x, y relatifs) -> matière ; nuance > 0 : à l'ombre d'une autre partie"""
        f = {(x, y0+y) for y, r in enumerate(rangs) if r for x in range(r[0], r[1]+1)}
        mat = {q: (zones(q[0], q[1]-y0) if zones else None) or base for q in f}
        f2 = {(s.x(x), y): mat[x, y] for x, y in f}
        for x, y in f2:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x+a, y+b) not in f2: s.p[x+a, y+b] = trait
        for m in set(f2.values()):
            z = [q for q in f2 if f2[q] == m]; xs, ys = [q[0] for q in z], [q[1] for q in z]
            cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2; rx, ry = (max(xs)-min(xs))/2+.8, (max(ys)-min(ys))/2+.8
            for x, y in z:
                u, v = (x-cx)/rx, (y-cy)/ry; d = .55*u-.62*v+.55*sqrt(max(0, 1-u*u-v*v))
                k = 0 if d > .56 else 1 if d > -.02 else 2
                if m == 'peau': k = 2 if u < -.72 or (u < -.3 and v > .75) else 0
                if m == 'main': k = 0 if u > 0 > v else 2 if u < 0 < v else 1
                s.p[x, y] = TONS[m][min(2, k+nuance)]

def perso(nom, dir, pas=0):
    q = VERSIONS[nom]; v = VERS.get(dir, dir); d = Dessin(dir in VERS)
    h, n, f, t, b, a = (q[k] for k in 'hnftba'); jh, jl, je = q['j']
    ybas = SOL-1; yj = ybas-jh+1; yt = yj-1-b; ytete = yt-1-n; r = 1 if pas else 0      # au pas, le corps monte d'un pixel
    g = 1 if pas == 1 else -1 if pas == 2 else 0
    prof = v == 'E'; dos = v in ('N', 'NE')
    # jambes : (bord gauche, levée, avancée)
    if prof: jambes = [(-jl//2-g*3, 1 if g else 0, 1), (-jl//2+1+g*3, 0, 0)] if g else [(-jl//2+2, 0, 1), (-jl//2, 0, 0)]
    else:
        e = je if v in 'NS' else max(0, je-1); dec = 1 if v == 'SE' else 0
        jambes = [(-e-jl+dec, 2 if g > 0 else 0, 0), (e+1+dec, 2 if g < 0 else 0, 0)]
        if v in ('N', 'S'): jambes[1] = (e, jambes[1][1], 0); jambes[0] = (-e-jl+1, jambes[0][1], 0)
    for x, leve, ombre in jambes:
        haut = yj-1-r; bas = ybas-leve; bout = 1 if v in ('SE', 'E', 'NE') else 0
        rg = [(x, x+jl-1)]*(bas-haut); rg.append((x, x+jl-1+bout)); k = len(rg)
        cote = 1 if (d.x(x+jl/2) < 0 and not prof) else 0
        d.forme(rg, haut, max(ombre, cote), lambda X, Y, k=k: 'botte' if Y >= k-2 else 'braies')
    yt -= r; ytete -= r
    def bras(x, balance=0, ombre=0, monte=0, cote=0):
        # la main : 2 x 2, donc 4 x 4 avec son contour, comme sur son garde ; du côté extérieur du bras
        L = b-3-monte; o = [round(balance*y/(L+2)) for y in range(L+3)]
        xm = x+o[-1]+(a-2 if cote > 0 else 0); d.forme([(xm, xm+1)]*2, yt+L+1, 0, base='main')
        d.forme([(x+o[y]+(y == 0 and cote < 0), x+o[y]+a-1-(y == 0 and cote > 0)) for y in range(L)], yt, ombre)
    T = {'S': t, 'N': t, 'SE': t-1, 'NE': t-1, 'E': 3}[v]
    torse = [(-T, T)]*(b-3)+[(-T+q['v'], T-q['v'])]*3 if not prof else [(-T, T)]*b
    def omb(x): return 1 if d.x(x) < 0 else 0
    if v in ('S', 'N'):
        d.forme(torse, yt)
        for x, s in ((-T-a-1+(a > 2), 1), (T+2-(a > 2), -1)): bras(x, 0, omb(x), 1 if g*s > 0 else 0, -s)
    elif v == 'SE': bras(T+2-(a > 2), g, omb(1), 1, 1); d.forme(torse, yt); bras(-T-a+1, -g*2, omb(-1), 0, -1)
    elif v == 'NE': bras(-T-a-1+(a > 2), -g, omb(-1), 1, -1); d.forme(torse, yt); bras(T, g*2, omb(1), 0, 1)
    else: d.forme(torse, yt); bras(-1, -g*3, 0, 0)
    # l'ombre du menton sur l'habit
    for x in range(-h+1, h):
        if d.p.get((x, yt)) in TONS['habit']: d.p[x, yt] = TONS['habit'][2]
    # la tête
    tr = [(-h+2, h-2)]+([(-h+1, h-1)] if h > 5 else [])+[(-h, h)]*(n-2-(h > 5))+[(-h+1, h-1)]
    if prof: tr[f+1] = tr[f+2] = (-h, h+1)
    def zone(x, y):
        if v == 'S': vis = y >= f and (abs(x) < h or y > f+1)
        elif v == 'SE': vis = y >= f and x >= -h+2+(y < f+2)
        elif prof: vis = y >= f and x >= (0 if y < f+2 else -1)
        elif v == 'NE': vis = y >= f and x >= h-1+(y == f)
        else: vis = y == n-1 and abs(x) <= h-3
        return 'peau' if vis else 'poil'
    d.forme(tr, ytete, 0, zone)
    if v == 'N':
        for x in range(-h+3, h-2): d.p[x, ytete+n-1] = TONS['main'][1]
    if not dos:
        o = OEIL[q['yeux']]; l = len(o[0])
        pos = {'S': {1: (-2, 2), 2: (2-h, h-3), 3: (1-h, h-3)}, 'SE': {1: (h-5, h-2), 2: (h-6, h-2), 3: (h-8, h-3)}, 'E': {1: (h-2,), 2: (h-3,), 3: (h-4,)}}[v][l]
        for x in pos:
            x0 = -x-l+1 if d.m else x                    # l'éclat blanc reste du côté de la lumière
            for y, z in enumerate(o):
                for k, c in enumerate(z): d.p[x0+k, ytete+f+y] = {'#': NOIR, 'w': hx('ffffff'), 'b': hx('2a6cf0')}[c]
        # l'ombre de la frange entre les yeux
        for x in range(-h, h+1):
            if d.p.get((x, ytete+f)) == TONS['peau'][0]: d.p[x, ytete+f] = TONS['peau'][2]
    im = Image.new('RGBA', (W, H))
    for (x, y), c in d.p.items(): im.putpixel((CX+x, y), c)
    return im
def planche(nom):
    im = Image.new('RGBA', (W*8, H*3))
    for k, v in enumerate(DIRS):
        for p in range(3): im.alpha_composite(perso(nom, v, p), (W*k, H*p))
    return im
if __name__ == '__main__':
    im = Image.new('RGBA', (W*8, H*3*len(VERSIONS)))
    for j, v in enumerate(VERSIONS): im.alpha_composite(planche(v), (0, H*3*j))
    im.save(os.path.join(D, 'lambda.png')); print(im.size)
