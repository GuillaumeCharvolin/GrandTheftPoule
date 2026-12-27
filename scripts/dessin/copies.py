# Les pièces qu'on dessine une fois et qu'on copie partout (R, 27/12 : « tu en fait 1 et ensuite sur l'incruste la ou il doit être »).
# Le bois est celui des arbres (« le bois des arbres est cool ») : la même écorce, la même lumière (arbres.bois), la même souche que celle qu'on laisse en coupant (chute.souche).
# Le feu garde l'idée de l'utilisateur (rendus/pilier.png : les braises du four, le fer sombre, l'ombre dessous), redessiné à sa demande. Chaque pièce : (image, x du pied, y du pied) ; son ombre au sol est dans l'image.
import sys; sys.dont_write_bytecode = True
import os, functools, math
import numpy as np
from PIL import Image
import arbres as A, chute as C
RENDUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'patrons', 'rendus')
N = (0, 0, 0, 255); COEUR = C.COEUR; ECORCE, MORT = A.ECORCE, A.MORT
def vide(): return Image.new('RGBA', (A.W, A.H)), 56, 96      # une toile, et le pied au milieu
def ombre(im, dx=-4, dy=1, bas=7):
    """l'ombre portée : ce qui touche le sol, glissé à gauche et vers nous ; un seul ton, bord franc"""
    a = np.array(im); M = a[..., 3] > 0; ys = np.nonzero(M.any(1))[0]; sol = ys.max(); P = M.copy(); P[:sol-bas] = False; o = np.zeros_like(M)
    for k in range(abs(dx)+1): o |= np.roll(np.roll(P, -k, 1), round(k*dy/abs(dx)), 0)
    o &= ~M; o[:sol-bas+2] = False; a[o] = (0, 0, 0, 96); return Image.fromarray(a)
def coupe(im, x, y, rx, ry):
    """un bout scié : les cernes, le bord noir, le jour en haut à droite (comme la souche)"""
    px = im.load(); d = lambda a, b, u, v: ((a-x)/u)**2+((b-y)/v)**2 <= 1; F = {(a, b) for a in range(int(x-rx-1), int(x+rx+2)) for b in range(int(y-ry-1), int(y+ry+2)) if d(a, b, rx+.2, ry+.2)}
    for q in F:
        for v in A.voisins(q):
            if v not in F: px[v] = N
    for a, b in F: px[a, b] = COEUR[1] if d(a, b, rx*.7, ry*.7) and not d(a, b, rx*.42, ry*.42) else COEUR[3] if a > x and b < y else COEUR[2]
    px[round(x), round(y)] = COEUR[0]
@functools.lru_cache(None)
def buche(g=0):
    """une bûche couchée, oubliée par le bûcheron ; un moignon de branche"""
    im, x, y = vide(); l = (15, 19, 13)[g % 3]; w = (5, 5.6, 4.4)[g % 3]; A.bois(im, [[(x-l, y-w, w), (x, y-w+.5, w*.97), (x+l, y-w, w*.94)]], ECORCE, 0, g); A.bois(im, [[(x-l*.3, y-w*1.5, 1.7), (x-l*.3-3, y-w*2.3-1, 1.3)]], ECORCE, 0, g); px = im.load()
    for k in range(5):      # les fentes de l'écorce suivent le bois
        a, b = x-l+4+round(k*(2*l-9)/5), y-round(w*(.55+(k*7 % 5)*.28))
        for i in range(3+k % 3): px[a+i, b] in ECORCE and px.__setitem__((a+i, b), ECORCE[max(0, ECORCE.index(px[a+i, b])-1)])
    coupe(im, x+l, y-w, 2.6, w-.3); return ombre(im), x, y
@functools.lru_cache(None)
def souche(g=0):
    """la souche que laisse un arbre coupé, telle quelle"""
    im = Image.new('RGBA', (C.LARGE, C.HAUT)); C.grand(C.souche)(im, sorted(C.COUPES)[g % len(C.COUPES)]); return ombre(im, -6), C.X0, C.SOL
@functools.lru_cache(None)
def branche(g=0):
    """une branche morte tombée : fourchue, plus grosse au bout cassé"""
    im, x, y = vide(); s = 1 if g % 2 else -1; c = lambda *p: A.courbe(*[(x+s*a, y-b, w) for a, b, w in p], n=4); A.bois(im, [c((-13, 2, 2.3), (-4, 3, 2), (5, 2, 1.5), (13, 4, .9)), c((-3, 3, 1.5), (3, 8, 1.2), (6, 12, .7)), c((5, 2, 1.2), (10, 0, .7))], MORT if g % 3 == 2 else ECORCE, 0, g); return ombre(im, -3, 1, 4), x, y
@functools.lru_cache(None)
def piquet(h=15, w=2.4):
    """un piquet : un bout de branche planté, son écorce, le haut taillé"""
    im, x, y = vide(); A.bois(im, [[(x, y, w+.2), (x-.3, y-h*.5, w), (x, y-h, w)]], ECORCE, 0, h); px = im.load(); [px.__setitem__((x+a, y-b-i), ECORCE[1]) for a, b, l in ((-1, 3, 4), (1, 8, 3)) if w > 3 for i in range(l)]; coupe(im, x, y-h, w, 1.4+(w > 3)); return ombre(im), x, y
@functools.lru_cache(None)
def cloture(n=3):
    """un bout de clôture : le même piquet, copié, et deux perches posées dedans"""
    im, x, y = vide(); p, a, b = piquet(16); pas = 19; x0 = x-pas*(n-1)//2; s = np.array(p); s[(s[..., 3] < 255)] = 0; p = Image.fromarray(s)
    for z, d in ((5, 1), (11, -1)): A.bois(im, [[(x0-5, y-z+d*.6, 1.6), (x, y-z, 1.7), (x0+pas*(n-1)+5, y-z-d*.6, 1.4)]], ECORCE, 0, z)
    for k in range(n): im.alpha_composite(p, (0, 0)) if x0+k*pas == a else im.alpha_composite(p.crop((a-8, 0, a+9, A.H)), (x0+k*pas-8, 0))
    return ombre(im, -4, 1, 4), x, y
FER = A.gam('14161e 262b38 3c4456 5c6880 8894ac c4ccd8'); FEU = A.gam('5c120c a02410 d8501a f88c28 ffc848 fff2b0')
def flammes(px, L, base, W, H, seuils=(.1, .27, .46, .66, .86)):
    """des langues de feu (x du pied, hauteur, demi-largeur, où elle penche, son ondulation) : le cœur est clair en bas, la pointe rouge ; six tons qui se suivent"""
    for y in range(H):
        for x in range(W):
            v = -1
            for x0, h, w, lean, onde in L:
                t = (base-y)/h
                if not 0 <= t <= .96: continue
                c = x0+lean*t*t+onde*math.sin(t*math.pi*1.5); l = w*(.72+.5*t if t < .3 else .87*(1-((t-.3)/.7)**1.25)+.02); d = 1-abs(x+.5-c)/max(.5, l); v = max(v, d*(1-t*.62)+(1-t)*.18) if d >= 0 else v
            if v >= 0: px[x, y] = FEU[sum(v >= s for s in seuils)]
@functools.lru_cache(None)
def feu():
    """la vasque des ponts et des portes : une coupe de fer sur son pied, cerclée et rivée (le cerclage casse la grande face), les braises du four (meubles.braises) et trois flammes ; son ombre sur la pierre"""
    import meubles as M
    W, H, cx, r0, rx, ry = 40, 62, 19.5, 34, 13.5, 5.; im = Image.new('RGBA', (W, H)); px = im.load(); w_ = {44: 4.5, 45: 3.5, 46: 3, 47: 3, 48: 3, 49: 3.5, 50: 5, 51: 7, 52: 7.5, 53: 7.5}
    for y, w in w_.items():      # le pied
        for x in range(W):
            d = (x-cx)/w
            if abs(d) <= 1+1/w: px[x, y] = N if abs(d) > 1 or y == 53 else FER[1 if d < -.35 else 2 if d < .3 else 4 if d < .72 and y in (50, 51) else 3]
    for y in range(r0, 47):      # la coupe : la lumière tourne autour
        z = y-r0; r = rx*math.sqrt(max(0, 1-(max(0, z-2)/11.5)**2))
        for x in range(W):
            if abs(x-cx) <= r+1 and z <= 11.5: v = .5+(x-cx)/max(1, r)*.42-(z-3)*.062; px[x, y] = N if abs(x-cx) > r-.2*(r < rx) or z > 10.6 else FER[1 if v < .28 else 2 if v < .52 else 3 if v < .78 else 4]
    for x in range(W):      # le cerclage, qui suit la courbe du bord, et ses trois rivets
        d = (x-cx)/rx
        if abs(d) > 1: continue
        y = round(r0+ry*math.sqrt(1-d*d))
        for k, c in ((0, 4 if d > -.2 else 3), (1, 3 if d > -.1 else 2), (2, 2 if d > .1 else 1), (3, 0)):
            if px[x, y+k][3]: px[x, y+k] = FER[min(5, c+(k == 0 and .3 < d < .75))]
        if x in (round(cx-9), round(cx), round(cx+9)): px[x, y+1] = FER[5]; px[x, y+2] = FER[0]
    for y in range(r0-7, r0+7):      # l'anneau du bord, vu d'en haut, et le noir du creux
        for x in range(W):
            a, b = (x-cx)/rx, (y-r0)/ry
            if math.hypot((x-cx)/(rx-2.2), (y-r0)/(ry-1.3)) <= 1: px[x, y] = FER[0]
            elif math.hypot(a, b) <= 1: px[x, y] = FER[3 if a < -.3 and b > 0 else 4 if b > -.2 else 2]
            elif b < 0 and math.hypot((x-cx)/(rx+1), (y-r0)/(ry+1)) <= 1: px[x, y] = N
    lit = Image.new('RGBA', (24, 14)); M.braises(lit, 0, 23, 0, 13, g=7); q = lit.load(); tas = lambda x, y, m=0: math.hypot((x-11.5)/(10.6+m), (y-8)/((7 if y < 8 else 4.2)+m*.9)) <= 1
    for y in range(14):
        for x in range(24):
            if tas(x, y): px[x+8, y+r0-8] = q[x, y]
            elif y < 9 and tas(x, y, 1): px[x+8, y+r0-8] = FEU[0] if y < 7 else FER[0]
    flammes(px, ((13.5, 14, 3.6, -2.5, 1), (20, 25, 5.4, 1.5, -1.6), (26, 16, 3.6, 2.4, -1)), r0-1, W, H)
    for y in range(7, 13):      # le devant du tas passe devant les flammes
        for x in range(24):
            if tas(x, y) and (y > 9 or abs(x-11.5) > 6): px[x+8, y+r0-8] = q[x, y]
    a = np.array(im); P = a[..., 3] > 0; vois = sum(np.roll(np.roll(P, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1))-1; a[P & (vois < 2)] = 0; P = a[..., 3] > 0; o = np.zeros_like(P)
    for y, u, v in ((49, 11, 20), (50, 8, 20), (51, 6, 20), (52, 6, 24), (53, 7, 25), (54, 10, 24)): o[y, u:v] = True
    a[o & ~P] = (0, 0, 0, 110); return Image.fromarray(a), 20, 53
def pose(I, q, x, y):
    i, cx, cy = q; x, y = round(x), round(y); B = (max(0, cx-x), max(0, cy-y), min(i.width, I.width-x+cx), min(i.height, I.height-y+cy))
    if B[2] > B[0] and B[3] > B[1]: I.alpha_composite(i, (max(0, x-cx), max(0, y-cy)), B)
@functools.lru_cache(None)
def rondin(l, g=0):
    """un rondin de toute la largeur d'une marche, un peu tordu ; rend l'image et sa hauteur (sans les bouts : des pierres les tiennent)"""
    A_, H = A.W, A.H; A.W, A.H = l+20, 20
    try:
        im = Image.new('RGBA', (A.W, A.H)); k = 1 if g % 2 else -1; A.bois(im, [[(2, 10, 2.6), (l*.35, 10+k*.4, 2.8), (l*.7, 10-k*.3, 2.5), (l+16, 10, 2.7)]], ECORCE, 0, g); px = im.load()
        for i in range(l//11):
            a = 12+(i*37+g*13) % max(1, l-14); b = 9+(i*5+g) % 3
            for j in range(4+i % 4): px[a+j, b] in ECORCE and px.__setitem__((a+j, b), ECORCE[max(0, ECORCE.index(px[a+j, b])-1)])
        if g % 3 == 0: u = 14+(g*29) % max(1, l-20); [px.__setitem__((u+a, 9+b), c) for a, b, c in ((0, 0, ECORCE[0]), (1, -1, ECORCE[0]), (2, -1, ECORCE[0]), (3, 0, ECORCE[0]), (1, 1, ECORCE[0]), (2, 1, ECORCE[3]), (1, 0, ECORCE[1]), (2, 0, ECORCE[2]))]      # un nœud
        return np.array(im)[:, 10:10+l]
    finally: A.W, A.H = A_, H
def borne(I, x, y): pose(I, piquet(17, 3.8), x, y)      # au bord du chemin : le même piquet, plus gros
