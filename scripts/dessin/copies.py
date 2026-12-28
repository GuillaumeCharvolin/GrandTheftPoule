# Les pièces qu'on dessine une fois et qu'on copie partout (R, 27/12 : « tu en fait 1 et ensuite sur l'incruste la ou il doit être »).
# Le bois est celui des arbres (« le bois des arbres est cool ») : la même écorce, la même lumière (arbres.bois), la même souche que celle qu'on laisse en coupant (chute.souche).
# Le feu garde l'idée de l'utilisateur (rendus/pilier.png : les braises du four, le fer sombre, l'ombre dessous), redessiné à sa demande. Chaque pièce : (image, x du pied, y du pied) ; son ombre au sol est dans l'image.
import sys; sys.dont_write_bytecode = True
import os, functools, math
import numpy as np
from PIL import Image
import arbres as A, chute as C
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
FER = A.gam('14161e 262b38 3c4456 5c6880 8894ac c4ccd8')
@functools.lru_cache(None)
def feu():
    """la vasque des ponts et des portes : une coupe de fer sur son pied, cerclée et rivée (le cerclage casse la grande face), le tas de braises du four (meubles.braises), sans flamme : rien n'est animé pour l'instant, une flamme figée sonnerait faux (l'utilisateur, 27/12) ; son ombre sur la pierre"""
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
    lit = Image.new('RGBA', (24, 17)); M.braises(lit, 0, 23, 0, 16, g=8); q = lit.load(); tas = lambda x, y, m=0: math.hypot((x-11.5)/(10.8+m), (y-11)/((9 if y < 11 else 4)+m)) <= 1      # un tas bombé, qui dépasse du bord
    for y in range(-1, 16):
        for x in range(-1, 25):
            if 0 <= x < 24 and y >= 0 and tas(x, y): px[x+8, y+r0-11] = q[x, max(1, y)]
            elif y < 10 and tas(x, y, 1): px[x+8, y+r0-11] = N
    a = np.array(im); P = a[..., 3] > 0; vois = sum(np.roll(np.roll(P, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1))-1; a[P & (vois < 2)] = 0; P = a[..., 3] > 0; o = np.zeros_like(P)
    for y, u, v in ((49, 11, 20), (50, 8, 20), (51, 6, 20), (52, 6, 24), (53, 7, 25), (54, 10, 24)): o[y, u:v] = True
    a[o & ~P] = (0, 0, 0, 110); return Image.fromarray(a), 20, 53
LANTERNE = ('.....kk.....', '....kSSk....', '...kMMSSk...', '..kDMMMSSk..', '.kDDMMMMSSk.', '.kkkkkkkkkk.', '..koYkkYYk..', '..koYWWYYk..', '..kooWWYYk..', '..kroYkYok..', '..kkkkkkkk..', '...kDMSk....', '....kkkk....')
@functools.lru_cache(None)
def lanterne():
    """une lanterne de fer au bout d'un poteau : son chapeau cerné de noir, comme tout le reste (R, 28/12) ; l'image, et le milieu de son pied"""
    C = dict(k=(0, 0, 0), D=(34, 44, 62), M=(64, 82, 110), S=(132, 152, 178), r=(196, 84, 20), o=(236, 142, 34), Y=(255, 208, 84), W=(255, 246, 196)); o = Image.new('RGBA', (len(LANTERNE[0]), len(LANTERNE))); [o.putpixel((i, j), (*C[c], 255)) for j, l in enumerate(LANTERNE) for i, c in enumerate(l) if c != '.']; return o, 6, len(LANTERNE)-1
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
# ─── le chapeau d'un poteau (R, 28/12 : « est-ce que tu peux généraliser ce petit bout », « un peu plus écrasé sur le pic », « propose-moi le chapeau avant de le généraliser ») ───
CHAPEAUX = {      # la forme : ses rangées, pour un poteau mince (9), moyen (11), gros (13) ; k le noir, A à E du bois sombre au bois clair
 'écrasé': {9: ('....k....', '..kkEkk..', 'kkCDEDCkk', 'kBCCDCCBk', 'kkkkkkkkk'), 11: ('.....k.....', '...kkEkk...', '.kkCDEDCkk.', 'kBCCDEDCCBk', 'kkkkkkkkkkk', '.kABBBBBAk.'), 13: ('......k......', '....kkEkk....', '..kkCDEDCkk..', 'kkBCCDEDCCBkk', 'kABBCCDCCBBAk', 'kkkkkkkkkkkkk', '.kABBBBBBBAk.')},
 'presque plat': {9: ('.kkkkkkk.', 'kCDEEEEDk', 'kABBBBBCk', '.kkkkkkk.'), 11: ('.kkkkkkkkk.', 'kCDDEEEEEDk', 'kABBBBBBBCk', '.kkkkkkkkk.'), 13: ('.kkkkkkkkkkk.', 'kCDDEEEEEEEDk', 'kBCCCCCCCCDCk', 'kAABBBBBBBBBk', '.kkkkkkkkkkk.')},
 'arrondi': {9: ('..kkkkk..', '.kCDEEDk.', 'kBCCDDDCk', '.kkkkkkk.'), 11: ('...kkkkk...', '.kkCDEEDkk.', 'kBCCDDDEDCk', 'kABBCCCCCBk', '.kkkkkkkkk.'), 13: ('....kkkkk....', '..kkCDEEDkk..', '.kBCCDDEEDDk.', 'kABCCCDDDDDCk', 'kAABBBBCCCCBk', '.kkkkkkkkkkk.')},
 "aujourd'hui": {l: ('.....k.....', '....kEk....', '...kDEDk...', '..kCDEDCk..', '.kCCDEDCCk.', 'kBBCCDCCBBk', 'kkkkkkkkkkk', '.kAABBBAAk.', '..kkkkkkk..') for l in (9, 11, 13)}}
CHAPEAU = None      # celui qu'il choisira va partout : clôtures, bornes de bois, poteaux
def coiffe(im, x, y, l, forme):
    """le chapeau posé en haut d'un poteau : x son milieu, y le haut du bois"""
    G = CHAPEAUX[forme][l]; C = dict(zip('ABCDE', A.gam('33200f 50351b 6d4a28 8a6238 a87c4c')[1:]+A.gam('c8a06a'))); C['k'] = (0, 0, 0, 255); px = im.load(); n = len(G[0]); b = 4 if l == 13 else 3 if l == 9 else 2      # il couvre tout le bois clair de la coupe
    for j, L in enumerate(G):
        for i, c in enumerate(L): c != '.' and px.__setitem__((x-n//2+i, y-len(G)+b+j), tuple(C[c][:3])+(255,))
    for i in range(n-4):      # son ombre sur le bois
        q = px[x-n//2+2+i, y+b]
        if q[3] == 255 and sum(q[:3]): px[x-n//2+2+i, y+b] = tuple(int(v*.6) for v in q[:3])+(255,)
def borne(I, x, y): pose(I, piquet(17, 3.8), x, y)      # au bord du chemin : le même piquet, plus gros
