"""Les guets des bandits (R, 27/12 : « l'arbre de guet doit être plus grand que ça », « raccord avec la forêt dans laquelle il est »). L'arbre est de la même espèce que ses voisins, deux fois plus haut ; un plancher de récupération autour du tronc, à demi caché par les branches ; des barreaux cloués pour y monter. En montagne : le plus haut rocher du coin, un muret de pierres sèches en haut, une corde à nœuds. python3 guet.py <png>"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import arbres as A
from arbres import gam, N
W, H, CX, SOL = 230, 330, 115, 312
PL_ = gam('2e180a 5a3416 7e4c22 a26c36 c49458'); CORDE = gam('4a3418 a07c40 d8b878'); CLOU = (30, 26, 28, 255); TOILE = gam('3a1414 7a2620 a84434'); TERNE = gam('2c2a1c 5a5234 7c7248 a09664')
class Grand:
    """les outils d'`arbres.py` sur une plus grande toile (ils lisent la taille au moment de dessiner)"""
    def __enter__(s): s.v = A.W, A.H, A.CX, A.SOL; A.W, A.H, A.CX, A.SOL = W, H, CX, SOL
    def __exit__(s, *q): A.W, A.H, A.CX, A.SOL = s.v
def bas(l): return [(CX+q[0], SOL-q[1])+tuple(q[2:]) for q in l]
def pt(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((int(x), int(y)), c)
def planche(im, x0, x1, y, h, t, g, pente=0.):
    """une planche couchée : le noir autour, un fil de jour dessus, l'ombre dessous, un nœud"""
    for x in range(x0, x1+1):
        yy = round(y+pente*(x-x0))
        for j in range(h): pt(im, x, yy+j, N if x in (x0, x1) or j in (0, h-1) else PL_[min(4, t+1)] if j == 1 else PL_[t-1] if j == h-2 and h > 4 else PL_[t-1 if (x*3+g*7+j*5) % 17 < 3 else t])
def plancher(im, X, Y, l, g=1):
    """le plancher : quatre planches dépareillées, vues d'un peu haut, deux jambes de force qui reviennent au tronc"""
    r = random.Random(g)
    for s in (-1, 1):      # les jambes de force
        for k in range(27):
            for w in range(-3, 4): u = k/26; x, y = X+s*(l*.72*(1-u)+7*u), Y+13+k; pt(im, round(x+w), round(y), N if abs(w) == 3 else PL_[2 if w*1 > 0 else 1])
    y = Y
    for i, (h, t) in enumerate(((5, 2), (5, 3), (6, 2), (6, 3))): planche(im, X-l+r.randint(-5, 4), X+l+r.randint(-4, 6), y, h, t, g+i); y += h-1
    for x in range(X-l+1, X+l): [pt(im, x, y+1+j, (*PL_[0][:3], 255) if j < 2 else N) for j in range(3)]      # la tranche
    for x in (X-l+7, X+l-8): [pt(im, x+i, Y+j, CLOU) for i in (0, 1) for j in (2, 7, 12, 17)]
def rampe(im, X, Y, l, g=1):
    """devant : des piquets de travers, une branche attachée en guise de rampe, un bout de toile pour ne pas être vu"""
    r = random.Random(g*7); P = [X-l+3, X-l//3-2, X+l//3+3, X+l-4]; h = [round(17+r.uniform(-2, 3)) for _ in P]
    for i in range(len(P)-1):      # la branche
        n = P[i+1]-P[i]
        for k in range(n+1):
            y = Y+17-h[i]+4+(h[i]-h[i+1])*k/n+round(math.sin(k/n*3.14)*1.4)
            for j, c in enumerate((N, PL_[3], PL_[2], PL_[1], N)): pt(im, P[i]+k, round(y)+j, c)
    a, b = P[0]+4, P[1]-3      # la toile
    for x in range(a, b+1):
        y0 = Y+17-h[0]+8; bas_ = Y+17+round(math.sin(x*.7)*1.3)
        for y in range(y0, bas_): pt(im, x, y, N if x in (a, b) or y == bas_-1 else TOILE[0 if (x-a) % 7 == 0 else 2 if (x-a) % 7 in (3, 4) and y < bas_-3 else 1])
    for p, q in zip(P, h):
        for y in range(Y+17-q, Y+21): [pt(im, p+i, y, c) for i, c in enumerate((N, PL_[1], PL_[3], N), -1)]
        [pt(im, p+i, Y+16-q, N) for i in (0, 1)]; [pt(im, p+i, Y+17-q+j, CORDE[1+(i+j) % 2]) for i in (-1, 0, 1, 2) for j in (5, 7)]
def barreaux(im, X, y0, y1, g=1, l=8):
    """les barreaux cloués sur le tronc, un peu de travers"""
    r = random.Random(g); y = y0
    while y > y1: k = r.uniform(-.12, .12); u = r.randint(-1, 1); planche(im, X-l+u, X+l+u, round(y-k*l), 5, 3, int(y), k); [pt(im, X+i+u, round(y)+2, CLOU) for i in (-3, 3)]; y -= 11
def tronc_devant(im, avant, X, y0, y1, l):
    """le tronc traverse le plancher : on le repose, tel qu'il était, du milieu du plancher jusqu'aux branches"""
    im.alpha_composite(avant.crop((X-l, y0, X+l, y1)), (X-l, y0))
@functools.lru_cache(None)
def sapin(g=1):
    with Grand():
        pied_ = [[(0, 0, 11), (-1, 14, 9), (0, 60, 7.4), (1, 120, 6), (0, 180, 4)], [(-3, 12, 6), (-13, 3, 4), (-24, -1, 1.2)], [(3, 12, 6), (13, 2, 4), (25, 0, 1.2)], [(1, 9, 5), (4, 0, 3.4), (7, -6, 1.2)]]
        B = [(70, 39, 30), (85, 42, 32), (99, 35, 30)]; Ht = [(158, 45, 38), (172, 41, 35), (187, 36, 32), (202, 31, 30), (216, 26, 27), (229, 20, 23), (240, 14, 19), (249, 10, 15), (257, 6, 11)]; k = dict(tons=A.BLEUTE if g == 2 else A.SAPIN, ombre=(40, 11, 0))
        im = A.resineux(B, pied_=pied_, g=6+g, fleche=0, rides=26, seches=[[(5, 40, 2), (17, 46, 1.4), (24, 44, .7)], [(-5, 32, 2), (-15, 36, 1.2)]], **k)
        avant = im.copy(); Y = SOL-116; barreaux(im, CX, SOL-16, SOL-50, g); plancher(im, CX, Y, 36, g); tronc_devant(im, avant, CX, Y-30, Y+9, 7); rampe(im, CX, Y, 36, g)
        ht = np.array(A.resineux(Ht, pied_=[[(1, 132, 5.6), (0, 180, 4), (0, 250, 1.6)]], g=6+g, fleche=6, **k)); ht[SOL-60:] = 0; im.alpha_composite(Image.fromarray(ht))      # les branches du dessus retombent devant : le guetteur est à demi caché
    return im, CX, SOL
@functools.lru_cache(None)
def noir(g=1):
    with Grand():
        c = A.courbe; m = -1 if g == 2 else 1; f = lambda L: [(m*q[0],)+tuple(q[1:]) for q in L]
        im = A.neuve(44, 12); T = [f(c((0, 0, 17), (-4, 18, 14.6), (3, 40, 13), (0, 66, 12), (6, 92, 9), (2, 124, 7), (8, 158, 4.4), (5, 196, 1.8))), f(c((-4, 60, 8), (-24, 74, 6), (-38, 98, 4.6), (-60, 112, 2))), f(c((-32, 88, 3.6), (-32, 118, 2.8), (-46, 146, 1.2))), f(c((6, 64, 8), (28, 76, 6), (42, 104, 4.4), (62, 114, 2))), f(c((36, 92, 3.8), (34, 122, 2.8), (46, 150, 1.2))), f(c((4, 128, 4.4), (-12, 146, 3), (-20, 168, 1.4)))]
        t = A.bois(im, [bas(q) for q in T], A.MORT, 40, 5)
        for q in (f(A.racine(-42, 24, 8.6)), f(A.racine(41, 24, 8.6, -3)), f(c((3, 16, 6.4), (5, 5, 5), (8, -9, 2)))): t.update(A.bois(im, [bas(q)], A.MORT, 0, 5, 0, t))
        avant = im.copy(); Y = SOL-104; barreaux(im, CX+m*1, SOL-22, SOL-82, g); plancher(im, CX+m*4, Y, 37, g+4); tronc_devant(im, avant, CX+m*4, Y-46, Y+9, 12); rampe(im, CX+m*4, Y, 37, g+4)
        A.feuillage(im, bas(f([(-52, 156, 17, 10), (-38, 150, 15, 10), (-64, 124, 18, 10), (-50, 116, 14, 7), (50, 160, 19, 11), (34, 152, 14, 8), (66, 126, 18, 10), (54, 116, 14, 7), (-24, 178, 18, 11), (-8, 170, 16, 9), (10, 204, 21, 12), (-6, 196, 17, 10), (24, 192, 17, 10), (6, 184, 18, 9)])), A.NUIT, 'ronde', 9, (3, 2), 1.05, 3, t); A.allege(im)
    return im, CX, SOL
@functools.lru_cache(None)
def roche(g=1, neige=False):
    """le guet du rocher : un bloc haut et large, dont le dessus est assez plat pour s'y coucher ; en haut, un muret de pierres sèches et une toile tendue ; une corde à nœuds pour y monter"""
    import monde as M
    im, X, Y0 = M.pic(104, 156, 4, neige); im = im.copy(); L = np.array(im)[..., 3] == 255; haut = int(np.nonzero(L[:, X-12:X+13].all(1))[0][0]); y = haut+16; w = np.nonzero(L[y+4])[0]; c = int(w.mean())
    def met(i, cx, cy, u, v): im.alpha_composite(i, (max(0, u-cx), max(0, v-cy)), (max(0, cx-u), max(0, cy-v)))
    [met(*M.amas(l, h, (g+k) % 7), X+dx, Y0+dy) for k, (dx, dy, l, h) in enumerate(((-62, 2, 60, 34), (52, 6, 46, 24)))]
    for i, z in ((-1, 25), (1, 30)): [pt(im, c-1+i*17+j, y-6-k, q) for k in range(z) for j, q in enumerate((N, PL_[1], PL_[3], N))]      # la toile, sur deux perches : un toit bas, qui pend devant
    for u in range(c-24, c+25):
        y0 = y-29-round((u-c)*.12)+round(2*math.sin((u-c)*.13)); f = 11+(u % 8 in (0, 1))
        for v in range(y0, y0+f): pt(im, u, v, N if u in (c-24, c+24) or v in (y0, y0+f-1) else TERNE[3 if v < y0+3 else 0 if (u-c) % 8 == 0 else 2 if (u-c) % 8 in (3, 4) else 1])
    [met(*M.amas(l, h, (g+k) % 7), c+dx, y+dy) for k, (dx, dy, l, h) in enumerate(((-24, 1, 20, 11), (24, 0, 20, 12), (-8, 5, 20, 10), (10, 6, 22, 11)))]
    x = c+16
    for j in range(y+7, Y0+2):      # la corde, un nœud tous les treize pixels
        n = (j-y) % 13 < 4; xx = x+round(1.5*math.sin(j*.07)); [pt(im, xx+i, j, N if i in ((-2, 3) if n else (-1, 2)) else CORDE[2 if i > 0 else 1]) for i in (range(-2, 4) if n else range(-1, 3))]
    return im, X, Y0
@functools.lru_cache(None)
def geant():
    """l'arbre géant du village abandonné : un chêne de plusieurs siècles, un tronc large comme une maison, creux, des racines qui soulèvent la terre, une couronne en étages où passe le ciel"""
    w = 400, 400, 200, 372; v = A.W, A.H, A.CX, A.SOL; A.W, A.H, A.CX, A.SOL = w; c = A.courbe; b_ = lambda l: [(200+q[0], 372-q[1])+tuple(q[2:]) for q in l]
    try:
        im = A.neuve(92, 20)
        fond = [(-84, 150, 34, 17), (84, 152, 34, 17), (-40, 140, 34, 15), (40, 142, 34, 15), (0, 150, 40, 18)]; A.garnit(im, A.feuillage(im, b_(fond), [A.VERT[0], A.VERT[0], A.VERT[0], A.VERT[1]], 'ronde', 3), A.VERT)
        T = [c((0, 0, 34), (-3, 26, 28), (0, 62, 25), (2, 104, 20), (-2, 160, 14), (0, 220, 7)), c((-12, 66, 15), (-42, 98, 12), (-80, 126, 9), (-108, 160, 5)), c((14, 60, 15), (44, 92, 12), (84, 124, 9), (110, 164, 5)), c((-4, 104, 10), (-28, 142, 8), (-44, 190, 4)), c((6, 100, 10), (32, 140, 8), (48, 192, 4)), c((-62, 112, 6), (-66, 146, 5), (-58, 178, 3))]
        t = A.bois(im, [b_(q) for q in T], A.ECORCE, 90, 5)
        for q in (A.racine(-92, 44, 17), A.racine(90, 44, 17, -5), A.racine(-58, 24, 11, -12), A.racine(56, 24, 11, -13), c((2, 28, 12), (6, 8, 9), (12, -16, 3))): t.update(A.bois(im, [b_(q)], A.ECORCE, 6, 5, 0, t))
        F = [(-10, 268, 44, 21), (38, 254, 40, 20), (-56, 250, 40, 20), (84, 224, 38, 20), (-98, 222, 38, 20), (10, 232, 46, 21), (-34, 214, 40, 19), (52, 208, 40, 19), (-126, 190, 34, 17), (124, 192, 34, 17), (-86, 180, 34, 16), (88, 182, 34, 16), (-136, 164, 24, 12), (136, 166, 24, 12), (4, 192, 34, 15), (-46, 182, 26, 12), (44, 184, 26, 12)]
        A.feuillage(im, b_(F), A.VERT, 'ronde', 11, (3, 2), 1., 3, t); A.allege(im); A.trou(im, -9, 50, 17, 27, A.ECORCE, 200)
    finally: A.W, A.H, A.CX, A.SOL = v
    return im, 200, 372
def piece(nature, g=1):
    """le guet qu'il faut, selon le lieu (`plan.TOURS`)"""
    if nature == 'guet': import fort as FO; return FO.tour(FO.style({0: 'port', 1: 'montagnes'}.get(g, 'plaines')), 0, 'fenetre')
    if nature == 'phare': import village as VI; return VI.BATIMENTS['phare'](1, 'port')
    return {'b_foret': sapin, 'b_noire': noir, 'b_roche': roche}[nature](g) if nature != 'geant' else geant()
if __name__ == '__main__':
    o = Image.new('RGBA', (760, 330), (28, 66, 32, 255)); x = 0
    for q in (sapin(1), roche(1), noir(1)): o.alpha_composite(q[0], (x, 0)); x += 215
    import monde as M; o.alpha_composite(A.quel('2A'), (640, 196)); g_ = geant()[0]; o2 = Image.new('RGBA', (1160, 400), (28, 66, 32, 255)); o2.alpha_composite(o, (0, 60)); o2.alpha_composite(g_, (760, 0)); o2.resize((1740, 600), 0).convert('RGB').save(sys.argv[1])
