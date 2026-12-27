"""La pêche : le bouchon tremble, le pêcheur ferre pour rien, plusieurs fois, tout pareil ; et d'un coup, boum, le bouchon plonge, la canne plie, et le poisson jaillit par-dessus sa tête et retombe sur les planches (le rythme demandé par l'utilisateur).
Où ça se pêche : quatre ombres de poissons sous un anneau d'écume. Ça revient en trois images : rien, une ombre seule (sans écume : on ne pêche pas), le banc et son écume. Pas de vagues : les animations de repos viendront avec « rendre le monde vivant ».
Comme pour la faux : le corps est une image qui existe déjà, déplacée de quelques pixels et tournée ; la canne et le poisson sont des courbes recalculées à chaque pose.
python3 peche.py -> peche.gif ; `cycle` -> peche.png"""
from base import art_
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, moisson as M, outils as O, rochers as R_
from arbres import N, gam, hx
EAU = gam('17456e 1f5682 2a6a98 4a90b8 a8dcec'); BOIS = gam('4a3020 6e4c30 8c6440 a87c50 c49c6c'); CANNE = gam('6a3e1c b07c40'); FIL = hx('dfe8ee'); POISSON = gam('24405e 4a7898 8cb8cc e0f0f0'); NAGEOIRE = gam('b8562c e88a48')
PIERRE = gam('3c4254 626a7c 8e96a2 b4b8bc')

# ─── le lieu ───
def eau(w, h, g=2):
    """l'eau : la façon du sol de la carrière, des plaques très couchées, quelques traits de lumière"""
    C = R_.cellules(g+53, w, h, 22, .26)+R_.cellules(g+54, w, h, 9, .26)*.5; k = np.select([C > .95, C < -1.], [2, 0], 1); im = Image.fromarray(np.array(EAU, np.uint8)[k]).convert('RGBA'); r = random.Random(g); px = im.load()
    for _ in range(w*h//900):
        x, y, l = r.randrange(4, w-9), r.randrange(3, h-3), r.randint(2, 5)
        for i in range(l): px[x+i, y] = EAU[3]
        if l > 3: px[x+l//2, y] = EAU[4]
    return im
FOND = gam('0c2440 113052 184070'); PILE = gam('2e1e14 4a3020 6e4c30 946a42 b88a58')
def pilotis(im, x, y0, y1, l=9):
    """un pieu rond, de y0 à l'eau en y1 : la lumière à droite, le bas mouillé et verdi, l'écume autour, son reflet dessous"""
    px = im.load(); T = PILE; g = l//2
    for i in range(-g, g+1):
        u = i/g; c = 0 if u < -.7 else 1 if u < -.25 else 2 if u < .3 else 3 if u < .8 else 2; b = y1+round((1-u*u)**.5*2)
        for y in range(y0, b+1): px[x+i, y] = N if abs(i) == g else T[max(0, c-1)] if y > b-5 else T[c]
        if abs(i) < g:
            if i % 3 != 1: px[x+i, b-5] = hx('4c6a34')
            if i % 4 == 2: px[x+i, b-4] = hx('3a5428')
        for k in range(1, 8):      # le reflet, coupé par les rides
            if k % 3 and abs(i) < g-k//4: px[x+i+(k//3 % 2), b+2+k] = FOND[0]
    for y in range(y0+3, y1-6, 5): px[x-1, y] = px[x-1, y+1] = T[1]
    px[x+1, y0+4] = T[4]; px[x+1, y0+5] = T[4]
    for k in range(60):
        t = math.pi*k/59; X, Y = x+(g+2)*math.cos(t), y1+1+3*math.sin(t); px[round(X), round(Y)] = EAU[4]
        if k % 14 < 8: px[round(x+(g+4)*math.cos(t)), round(y1+2+4*math.sin(t))] = EAU[3]
def ponton(im, x0, x1, y0, y1, g=1, haut=21, rive=0):
    """un ponton de planches qui vient vers nous. Dessous : une poutre, des pieux ronds plantés dans l'eau, et une seule ombre, celle du ponton sur l'eau (rive : jusqu'où il repose sur le sable)"""
    d = ImageDraw.Draw(im); r = random.Random(g); px = im.load(); bas = y1+haut; B1 = R_.bruit(g+3, im.width, im.height, 7); C = R_.cellules(g+71, im.width, im.height, 13, .24)
    for y in range(max(0, y0, rive), min(im.height, bas+4)):      # la lumière vient d'en haut à droite : l'ombre déborde un peu à gauche et devant, d'un bord d'eau, pas d'une règle
        for x in range(max(0, x0-6), min(im.width, x1+1)):
            if x >= x0-4+B1[y, x]*2 and y <= bas+1+B1[y, x]*2.5: px[x, y] = FOND[2 if C[y, x] > .72 else 0 if C[y, x] < -.6 else 1]
    n = max(3, round((x1-x0)/32)+1); X = [round(x0+7+(x1-x0-14)*k/(n-1)) for k in range(n)]
    d.rectangle((X[0], y1+10, X[-1], y1+14), fill=N); d.rectangle((X[0], y1+11, X[-1], y1+13), fill=PILE[1]); d.line((X[0], y1+11, X[-1], y1+11), fill=PILE[2])
    for a in X: pilotis(im, a, y1+4, bas-1)
    d.rectangle((x0, y1, x1, y1+7), fill=N); d.rectangle((x0+1, y1+1, x1-1, y1+6), fill=BOIS[1]); d.line((x0+1, y1+1, x1-1, y1+1), fill=BOIS[3]); d.line((x0+1, y1+2, x1-1, y1+2), fill=BOIS[2]); d.line((x0+1, y1+6, x1-1, y1+6), fill=BOIS[0])      # la poutre
    for _ in range((x1-x0)//9):
        u, v, c = r.randrange(x0+3, x1-12), y1+r.choice((3, 4, 5)), BOIS[r.choice((0, 2))]; d.line((u, v, u+r.randint(3, 8), v), fill=c)
    for a in X: d.rectangle((a-1, y1+3, a, y1+4), fill=hx('8098b4')); px[a, y1+3] = hx('c4d4e4'); px[a-1, y1+5] = px[a, y1+5] = BOIS[0]      # un boulon par pieu
    y = y0
    while y < y1:
        h = min(7, y1-y); coupes = sorted([x0+1, r.randrange(x0+24, x1-24), x1])
        for a, b in zip(coupes, coupes[1:]):
            t = r.choice((2, 2, 2, 3, 1)); d.rectangle((a, y, b-1, y+h-1), fill=BOIS[t]); d.line((a, y, b-1, y), fill=BOIS[min(4, t+1)]); d.line((a, y+h-1, b-1, y+h-1), fill=BOIS[0]); d.line((b-1, y, b-1, y+h-1), fill=BOIS[0])
            for _ in range((b-a)//14): u = r.randrange(a+2, max(a+3, b-9)); v = y+r.randint(2, h-3) if h > 5 else y+1; d.line((u, v, u+r.randint(2, 6), v), fill=BOIS[max(0, t-1)])
            for u in (a+2, b-4): im.putpixel((u, y+min(3, h-1)), BOIS[0])
        y += h
    d.line((x0, y1, x1, y1), fill=N); d.rectangle((x0, y0, x1, y1), outline=N)
def borne(im, x, y):
    """une borne d'amarrage posée sur les planches : son ombre, son pied cerclé de corde"""
    o = Image.new('RGBA', im.size); ImageDraw.Draw(o).ellipse((x-9, y-3, x+4, y+2), fill=(0, 0, 0, 90)); im.alpha_composite(o); objet(im, x, y, PIEU, TON)
def objet(im, x, y, L, T):
    """un petit objet dessiné en lettres, le milieu de son pied en (x, y)"""
    M.rang(im, [(x, y, {(i-len(L[0])//2, j-len(L)+1): T[q] for j, l in enumerate(L) for i, q in enumerate(l) if q != '.'})])
PIEU = ('..dddddd..', '.dccccccd.', 'dcddddddcd', 'dcdccccdcd', 'ddcddddcdd', 'aaddddddcb', 'aabbbcccbb', 'aabbbcccbb', 'ffeeeeeeee', 'ffffeeeeee', 'aabbbcccbb', '.abbbcccb.')      # le dessus coupé net, avec ses cernes ; la lumière à droite
PANIER = ('...cccccc...', '.ccaaaaaacc.', 'cagggaagggac', 'cahhgaghhhac', 'bccccccccccb', 'abcbcbcbcbcb', '.abcbcbcbcb.', '.aabcbcbcbb.', '..aabbbbbb..')
CORDE = ('...eeeeee...', '.eeffffffee.', 'eeffeeeeffee', 'effe....effe', 'eeffeeeeffee', 'feeffffffeef', '.ffeeeeeeff.', '...ffffff...')
TON = dict(a=BOIS[0], b=BOIS[1], c=BOIS[3], d=BOIS[4], e=hx('d8c090'), f=hx('a88858'), g=POISSON[2], h=POISSON[1])

# ─── le poisson, son ombre, l'eau qui bouge ───
def poisson(x, y, angle, plie=0., L=19):
    """le poisson, son milieu en (x, y) : angle de la tête, en degrés (0 : à droite, 90 : en l'air) ; plie : il se cambre"""
    n = 4*L; a = math.radians(angle); t = np.linspace(0, 1, n+1); c = a+math.radians(plie)*(t-.5); X = np.concatenate([[0], np.cumsum(np.cos(c[:-1]))/4]); Y = -np.concatenate([[0], np.cumsum(np.sin(c[:-1]))/4]); X += x-X[n//2]; Y += y-Y[n//2]
    S = {}; dos = -1 if math.cos(a) < -.01 else 1; ox, oy = round(x), round(y)
    for i in range(ox-14, ox+15):
        for j in range(oy-14, oy+15):
            D = (X-i)**2+(Y-j)**2; k = int(np.argmin(D)); u = t[k]*L
            v = ((j-Y[k])*math.cos(c[k])+(i-X[k])*math.sin(c[k]))*dos; e = D[k]**.5
            if e-abs(v) > .7: continue
            q = max(0, min(1, (u-3)/(L-3))); w = 3.6*min(1, .25+q*1.7)*min(1, (1-q)*4.2)**.5 if u >= 3 else 0
            if u < 4.5 and max(0, 1.9-u)*1.1 <= abs(v) <= 4.2-u*.75: S[i, j] = NAGEOIRE[1 if v < 0 else 0]
            elif abs(v) <= max(w, .8): S[i, j] = POISSON[0 if v < -w*.5 else 1 if v < -w*.05 else 2 if v < w*.5 else 3]
            elif -w-1.7 < v < 0 and L*.42 < u < L*.66: S[i, j] = NAGEOIRE[1]
    o = int(n*.86); P = lambda k, v: (round(X[k]+math.sin(c[k])*v*dos), round(Y[k]+math.cos(c[k])*v*dos)); S[P(o, -.8)] = N; S[P(o-3, -.8)] = hx('ffffff')
    nageoire = int(n*.6); S[round(X[nageoire]+math.sin(c[nageoire])*dos), round(Y[nageoire]+math.cos(c[nageoire])*dos)] = NAGEOIRE[1]; return S
def bouche(x, y, angle): a = math.radians(angle); return x+math.cos(a)*9, y-math.sin(a)*9
def ombre_poisson(im, x, y, s, l=11):
    """une ombre sous la surface : ce qui brille sur l'eau (écume, éclats, ronds) reste par-dessus"""
    px = im.load(); P = [(x+s*(i-l//2), v) for i in range(l+1) for w in (0 if i/l < .12 else round(2.3*math.sin(math.pi*((i/l-.12)/.88)**.75)),) for v in range(-w, w+1)]+[(x-s*(l//2+abs(v)-1), v) for v in (-2, -1, 1, 2)]
    for i, v in P:
        q = i, round(y+v*.8)
        if px[q] not in (EAU[3], EAU[4], hx('ffffff')): px[q] = hx('10304e')
BANC = [(-7, -6, 1), (9, -3, -1), (-7, 4, 1), (7, 6, 1)]
def ecume(im, x, y):
    """ça bouillonne : on peut pêcher ici (jamais autour d'un poisson seul)"""
    px = im.load()
    for a, b, R, Q in ((196, 246, 22, 13), (282, 338, 22, 13), (18, 64, 22, 13), (106, 160, 22, 13)):      # un anneau brisé, autour d'eux
        for k in range(a, b, 2): t = math.radians(k); X, Y = round(x+R*math.cos(t)), round(y+Q*math.sin(t)); px[X, Y+1] = EAU[3]; px[X, Y] = EAU[4]
    for i, j, l in ((-1, -1, 4), (-14, 0, 3), (12, 2, 3)): [px.__setitem__((x+i+u, y+j), EAU[3 if u else 4]) for u in range(l)]
    for i, j, l in ((-18, -3, 2), (-20, 0, 1), (18, 2, 2), (20, 0, 1), (1, -11, 2), (4, -10, 1), (-2, 11, 2), (1, 12, 1), (3, 1, 1)):      # des bulles
        for u in range(l):
            for v in range(l): px[x+i+u, y+j+v] = EAU[4]
        if l > 1: px[x+i+1, y+j] = hx('ffffff')
def banc(im, x, y, etat, s=1):
    """0 : rien ; 1 : un poisson, trop peu pour pêcher ; 2 : le banc et son écume, on pêche"""
    for i, j, c in BANC[:(0, 1, 4)[etat]]: ombre_poisson(im, x+s*i, y+j, s*c, 11 if etat == 2 else 8)
    if etat == 2: ecume(im, x, y)      # l'écume est à la surface : par-dessus les poissons
def rond(im, x, y, t, fort=1.):
    """un rond dans l'eau, t images après"""
    if not 0 <= t < 14: return
    px = im.load(); R = 2+t*1.15*fort; c = EAU[4] if t < 5 else EAU[3] if t < 10 else EAU[2]; n = 90
    for k in range(n):
        a = 2*math.pi*k/n
        if t > 6 and (k//9) % 3 == 0: continue
        px[round(x+R*math.cos(a)), round(y+R*.5*math.sin(a))] = c
def gouttes(im, x, y, t, n, force, g, large=1.):
    """de l'eau qui saute : des gouttes rondes"""
    r = random.Random(g); px = im.load()
    for k in range(n):
        u, w, e = r.uniform(-1, 1)*large, force*r.uniform(.5, 1.1), t-r.randint(0, 2)
        if e < 0 or e > 2*w/.3: continue
        X, Y, gros = round(x+u*e), round(y+r.uniform(-1, 2)-w*e+.15*e*e), r.random() < .6
        for i, j, c in ((0, 0, 3), (1, 0, 4), (0, 1, 2), (1, 1, 3)) if gros else ((0, 0, 4), (0, 1, 3)): px[X+i, Y+j] = EAU[c]

# ─── le geste : la canne tenue à deux mains, le corps recule avec elle ───
PAS = 46      # du pêcheur au bouchon
# (la vue du corps, son pas, son avancée, l'angle de la canne au-dessus du sol, comme elle plie (moins : vers l'eau), la hauteur des mains)
POSES = {'repos': ('E', None, 0, 34, -8, 12), 'mord': ('E', None, 1, 28, -8, 11), 'ferre': ('E', 4, -2, 64, -34, 13), 'leve': ('E', 4, -2, 70, -6, 13), 'rend': ('E', None, -1, 50, 6, 12),
         'plonge': ('E', 4, 3, 24, -52, 11), 'tire': ('SE', 4, -3, 66, -88, 13), 'tire2': ('SE', 4, -4, 70, -94, 13), 'arrache': ('SE', 0, -5, 84, -30, 14), 'envole': ('S', None, -3, 84, 26, 14), 'suit': ('SO', None, -1, 80, 8, 13), 'regarde': ('SO', None, 0, 72, 0, 12)}
COUP = ['mord', 'mord', 'ferre', 'leve', 'leve', 'rend']+['repos']*8; TIRE = 9; DERNIER = ['mord', 'mord']+['plonge']*3+['tire', 'tire', 'tire2']*3+['arrache']*2+['envole']*6+['suit']*7+['regarde']*18+['rend']*2
DEBUT, BOUM, SORT, VOL = 6, 2, 14, 13      # avant le premier coup ; dans le dernier : le bouchon plonge, le poisson sort, combien d'images il vole
def canne(x, y, angle, plie, L=29):
    """la canne, de la main avant (x, y) : (ses pixels, son bout, la main arrière). Elle plie surtout au bout"""
    a = math.radians(angle); P = [(x, y)]; n = 2*L
    for k in range(n): c = a+math.radians(plie)*((k/n)**2.2); P.append((P[-1][0]+math.cos(c)/2, P[-1][1]-math.sin(c)/2))
    B_ = [(x-math.cos(a)*k/2, y+math.sin(a)*k/2) for k in range(1, 17)]; G = {}
    for k, (u, v) in enumerate(B_[::-1]+P):
        q = k-len(B_); c = CANNE[1]
        if q < n*.42: p = (round(u), round(v)); r = (p[0], p[1]+1) if abs(math.cos(a)) > .7 else (p[0]-1, p[1]); G.setdefault(r, CANNE[0]); G[p] = c
        else: G[round(u), round(v)] = c if q % 9 else CANNE[0]
    return G, P[-1], B_[11]
def ligne(im, a, b, mou):
    """le fil : tendu (mou = 0) ou qui pend"""
    px = im.load(); n = 3*round(math.hypot(b[0]-a[0], b[1]-a[1]))+1; c = ((a[0]+b[0])/2, (a[1]+b[1])/2+mou*2)
    for k in range(n+1): t = k/n; px[round((1-t)**2*a[0]+2*t*(1-t)*c[0]+t*t*b[0]), round((1-t)**2*a[1]+2*t*(1-t)*c[1]+t*t*b[1])] = FIL
def bouchon(im, x, y, z=0, fond=0):
    """le bouchon de liège, rouge et blanc ; fond : ce que l'eau en cache"""
    T = [(0, -4, 'f4ece0'), (-1, -3, 'e8482c'), (0, -3, 'e8482c'), (1, -3, 'ff8a5c'), (-1, -2, 'b02a18'), (0, -2, 'e8482c'), (1, -2, 'e8482c'), (-1, -1, 'c8c0b4'), (0, -1, 'f4ece0'), (1, -1, 'f4ece0'), (0, 0, 'c8c0b4')]; M.rang(im, [(round(x), round(y)-z+fond, {(i, j): hx(c) for i, j, c in T if j+fond <= 0 or z})])
def lui(im, x, y, s, nom, me, ou, qui=None):
    """le pêcheur : son corps, puis la canne, puis ses deux mains ; rend le bout de la canne"""
    vue, pas, d, an, pl, h = POSES[nom]; vue = vue if s > 0 else {'SO': 'SE', 'SE': 'SO', 'E': 'O'}.get(vue, vue); X = x+s*d; im.alpha_composite(A.ombre(), (X-9, y-2)); im.alpha_composite(B.corps(me, ou, vue, pas, qui=qui), (X-(16 if s > 0 else 15), y-36))
    G, b, m2 = canne(0, 0, an, pl); mx, my = X+s*9, y-h; R = lambda p: (mx+s*p[0], my+p[1]); M.rang(im, [(0, 0, {(mx+s*i, my+j): c for (i, j), c in G.items()})]); px = im.load()
    for u, v in (R(m2), (mx, my)):
        for (i, j), c in O.dessin_main(O.main_de(me, ou, 0, qui)).items(): px[round(u)+i, round(v)+j] = c
    return R(b)
def duree(n): return DEBUT+len(COUP)*(n-1)+len(DERNIER)      # tout le geste, pour n coups
def pose(t, n):
    """(la pose, le numéro du coup, l'image dans ce coup)"""
    if t < DEBUT: return 'repos', -1, 0
    q, i = divmod(t-DEBUT, len(COUP)); 
    if q < n-1: return COUP[i], q, i
    i = t-DEBUT-len(COUP)*(n-1); return (DERNIER[i] if i < len(DERNIER) else 'repos'), n-1, i
def dessous(im, x, y, s, t, n):
    """ce qui est dans l'eau : les ombres, les ronds, l'écume"""
    nom, q, i = pose(t, n); X, Y = x+s*PAS, y+3; der = q == n-1; fuite = i-SORT if der else -1
    if fuite < 0: banc(im, X, Y, 2, s)
    elif fuite < 9:
        for a, b, c in BANC[1:]: L_ = math.hypot(a, b); ombre_poisson(im, round(X+s*(a+a/L_*fuite*2.2)), round(Y+b+b/L_*fuite*1.3), s if a > 0 else -s, 11 if fuite < 5 else 8)
    if q >= 0 and not der: rond(im, X, Y, i, .7); rond(im, X, Y, i-5, 1)
    if der: rond(im, X, Y, i, .7); rond(im, X, Y, i-BOUM, 1.2); [rond(im, X+s*((k*5) % 4-1), Y, i-BOUM-4-3*k, .8) for k in range(3)]; rond(im, X, Y, i-SORT, 1.7); rond(im, X, Y, i-SORT-4, 1.4)
SOL_ = (-33, 8)      # où il retombe sur les planches, derrière le pêcheur
def geste(im, x, y, s, t, n, qui):
    nom, q, i = pose(t, n); X, Y = x+s*PAS, y+3; der = q == n-1; secoue = 1 if der and nom == 'tire2' else 0; vol = i-SORT if der else -1; b = lui(im, x, y, s, nom, *qui)
    if vol < 0:
        fond = {0: 1, 1: 2}.get(i, 0) if q >= 0 else 0; saut = {'ferre': 3, 'leve': 7 if i == 3 else 6, 'rend': 2}.get(nom, 0) if q >= 0 else 0
        if der and i >= BOUM:
            k = X+s*(0, 2, -1)[i % 3]; ligne(im, b, (k, Y+1), 0); M.rang(im, []); gouttes(im, k, Y, i-BOUM, 9, 1.7, 5); gouttes(im, k, Y, (i-BOUM-4) % 4+1, 5, 1.3, i//4)
        else: ligne(im, b, (X-(s*2 if saut else 0), Y-4-saut+fond), 0 if saut > 2 else 3); bouchon(im, X-(s*2 if saut else 0), Y, saut, fond); saut and gouttes(im, X, Y, i-1, 5, 1.4, q+2)
        return
    gouttes(im, X, Y, vol+1, 26, 2.9, 11, 1.3); ax, ay = x+s*SOL_[0], y+SOL_[1]
    if vol <= VOL:      # il passe par-dessus la tête du pêcheur
        p = vol/VOL; fx = X+(ax-X)*p; z = 4*60*p*(1-p); fy = Y+(ay-Y)*p-z-3; an = 78+(200-78)*p**1.2; an = an if s > 0 else 180-an; T = poisson(fx, fy, an, (50 if vol % 4 < 2 else -50)*s)
        if vol < VOL-2: ligne(im, b, bouche(fx, fy, an), 2 if vol > 5 else 0)
        M.rang(im, [(0, 0, T)]); im2 = im.load(); r = random.Random(vol)
        for k in range(3): im2[round(fx+r.uniform(-7, 7)), round(fy+r.uniform(5, 13))] = EAU[4]
        return
    f = vol-VOL; bout = (round(b[0])+s*(6, 9, 10, 8, 5, 4, 6, 7)[min(f, 7)], y-17); ligne(im, b, (bout[0], bout[1]-4), 0); bouchon(im, *bout, 1)
    if i >= len(DERNIER)-3: return
    k = f % 9; saute = (0, 3, 5, 6, 5, 3, 0, 0, 0)[k] if f < 18 else 0; fort = 1 if f < 9 else .6; o = Image.new('RGBA', im.size); ImageDraw.Draw(o).ellipse((ax-8, ay+1, ax+8, ay+5), fill=(0, 0, 0, 80)); im.alpha_composite(o)
    M.rang(im, [(0, 0, poisson(ax, ay-round(saute*fort), 180 if s > 0 else 0, ((60 if k < 4 else -45) if saute else 0)*(1 if f < 9 else -1)))])

# ─── le rivage et la scène ───
SABLE = gam('8a6c3c a08448 b89c60 cdb478 e2cc94')
def rivage(w, h, e, g=4):
    """e : la distance au bord (plus : dans l'eau) ; de haut en bas : l'herbe, le sable, le sable mouillé, un filet d'écume, l'eau claire du bord, l'eau"""
    a = np.array(eau(w, h, g)); C = R_.cellules(g+61, w, h, 20, .3)+R_.cellules(g+62, w, h, 8, .3)*.5; T = np.array(EAU+SABLE); n = R_.bruit(g+5, w, h, 6); herbe = np.array(A.herbe(w, h))
    a[(e > 0) & (e < 9+n*3)] = T[2]; a[(e > 0) & (e < 4+n*2)] = T[3]; a[(e > 0) & (e < 1.6)] = T[4]; s = e <= 0
    a[s] = T[5+np.select([e > -1.2, e > -5+n*1.5, C > .95, C < -1.05], [0, 1, 3, 1], 2)][s]; m = e < -27+n*3; a[m] = herbe[m]; m2 = (e >= -27+n*3) & (e < -25.6+n*3); a[m2] = T[6]
    im = Image.fromarray(a).copy(); r = random.Random(g); q = im.load()
    for _ in range(w//5):
        x = r.randrange(3, w-4); y = r.randrange(2, h//3)
        if -22 < e[y, x] < -8: k = r.random(); q[x, y] = SABLE[4] if k < .6 else hx('f4ece0'); q[x+1, y] = SABLE[4] if k < .6 else hx('e0a890'); q[x, y+1] = q[x+1, y+1] = SABLE[1]
    for _ in range(w*2):      # des oyats au bord du sable, sans contour : on marche dedans
        x = r.randrange(3, w-4); y = r.randrange(4, h//3)
        if -31 < e[y, x] < -23 and r.random() < .5: M.touffe(im, x, y, r.randrange(999))
    return im
def filet(im, x, y, l=44, h=17):
    """un filet qui sèche entre deux piquets, ses flotteurs en haut"""
    o = Image.new('RGBA', im.size); ImageDraw.Draw(o).ellipse((x-l//2-3, y-3, x+l//2+7, y+3), fill=(0, 0, 0, 70)); im.alpha_composite(o); px = im.load(); c1, c2 = gam('7a6a50 a89470'); bas = lambda u: round(3*math.sin(math.pi*u))
    for i in range(l+1):
        u = i/l; X = x-l//2+i; t = y-h+2+bas(u); b = y-3+round(2*math.sin(math.pi*u*3))
        for Y in range(t, b+1):
            if (i+Y-t) % 4 == 0 or (i-Y+t) % 4 == 0: px[X, Y] = c2 if Y-t < 5 else c1
        px[X, t] = hx('d8c090')
    for k in range(1, 6): X = x-l//2+l*k//6; t = y-h+2+bas(k/6); M.rang(im, [(X, t, {(0, 0): hx('e8482c'), (1, 0): hx('ff8a5c'), (0, 1): hx('b02a18'), (1, 1): hx('e8482c')})])
    for X in (x-l//2, x+l//2): M.rang(im, [(X, y, {(i, -j): BOIS[(1, 3)[i]] if j < h+1 else BOIS[4] for i in (0, 1) for j in range(h+3)})])
def recif(im, x, y, g, l=9):
    """un rocher qui dépasse de l'eau : les blocs de la carrière, le pied sous l'eau, l'écume tout autour"""
    R = rocs(g, l); a = np.array(R); ys, xs = np.nonzero(a[:, :, 3]); c, rx = (xs.min()+xs.max())/2, (xs.max()-xs.min())/2+1; bas = ys.max()-2; ry = rx*.42; o = Image.new('RGBA', R.size); q, s = o.load(), R.load(); noyes = lambda i: bas-ry+ry*math.sqrt(max(0, 1-((i-c)/rx)**2))
    for i in range(R.width):
        for j in range(R.height):
            if s[i, j][3] and j < noyes(i): q[i, j] = s[i, j]
    px = im.load(); X, Y = x-24, y-32
    for k in range(120):
        t = 2*math.pi*k/120
        for d, e in ((1.5, EAU[4]), (3.5, EAU[3])):
            if d < 2 or (k//8+g) % 3: px[round(X+c+(rx+d)*math.cos(t)), round(Y+bas-ry+(ry+d*.7)*math.sin(t))] = e
    im.alpha_composite(o, (X, Y))
    for i in range(math.floor(c-rx), math.ceil(c+rx)+1): j = round(noyes(i)); px[X+i, Y+j] = EAU[4]
@functools.lru_cache(None)
def rocs(g, l): return R_.rocher([R_.bloc(-l*.25, 0, l*1.1, l*.8, l*.95, g), R_.bloc(l*.55, 2, l*.7, l*.6, l*.5, g+7)], g, taille=(48, 40, 24, 32))
PRISES = {(196, 92): (1, 4, ('pêcheur', 'port')), (124, 134): (-1, 5, ('pêcheur', 'port', 'jopic_ecaille'))}; IMAGE = 18
def film(Z=3):
    """un ponton du port : un pêcheur de chaque côté"""
    w, h, m = 320, 210, 60; X, Y = np.meshgrid(np.arange(w+2*m), np.arange(h+2*m)); e = (Y-m)-46-R_.bruit(8, w+2*m, h+2*m, 46)*6-R_.bruit(9, w+2*m, h+2*m, 14)*1.6-((X-m-150)/90.)**2*2; f = rivage(w+2*m, h+2*m, e); F = []; P = lambda x, y: (m+x, m+y)
    fin = duree(5); [banc(f, *P(x, y), q, s) for x, y, q, s in ((36, 98, 2, 1), (292, 136, 2, -1), (268, 176, 1, 1), (58, 190, 1, -1), (284, 78, 1, -1))]; [recif(f, *P(x, y), g, l) for x, y, g, l in ((22, 72, 3, 9), (300, 104, 5, 10), (244, 200, 8, 7))]
    QUI = sorted(PRISES.items(), key=lambda p: p[0][1]); BORNES = [(x, y) for y in (54, 160) for x in (115, 205)]
    for t in range(fin+3*IMAGE):
        im = f.copy()
        for (x, y), (s, n, qui) in QUI:
            if t < fin: dessous(im, *P(x, y), s, t, n)
            else: banc(im, *P(x+s*PAS, y+3), (t-fin)//IMAGE, s)
        ponton(im, *P(107, 0)[:1], *P(212, 0)[:1], *P(0, 34)[1:], *P(0, 167)[1:], rive=m+48); filet(im, *P(60, 38)); objet(im, *P(150, 62), CORDE, TON); objet(im, *P(178, 161), PANIER, TON); objet(im, *P(262, 34), PANIER, TON)
        for (x, y), v in sorted([*PRISES.items(), *((q, None) for q in BORNES)], key=lambda p: p[0][1]):
            if v is None: borne(im, *P(x, y)); continue
            geste(im, *P(x, y), v[0], t if t < fin else 0, v[1], v[2])
        F.append(im.crop((m, m, m+w, m+h)).resize((w*Z, h*Z), 0))
    return F
if __name__ == '__main__' and len(sys.argv) == 1: O.gif('peche.gif', film(), 50, 18)
def cycle():
    """le banc, du premier coup au retour"""
    K = 4; l, h, n = 110, 84, 4; d = DEBUT+len(COUP)*(n-1); noms = ('il attend', 'des petits coups', 'boum', 'il jaillit', 'sur les planches', 'plus rien', 'une ombre', 'le banc'); im = Image.new('RGBA', (l*4, h*2)); T = []
    for k, nom in enumerate(noms):
        o = eau(300, 240, k+3); x, y = 110, 120; t = (0, DEBUT+3, d+9, d+SORT+2, d+SORT+VOL+4)[min(k, 4)]
        if k < 5: dessous(o, x, y, 1, t, n); ponton(o, 20, x+13, 20, 190, k+1); geste(o, x, y, 1, t, n, ('pêcheur', 'port')); a = x-46 if k == 4 else x-38
        else: banc(o, x+PAS, y+3, k-5); a = x+PAS-l//2
        im.alpha_composite(o.crop((a, y-58, a+l, y-58+h)), (k % 4*l, k//4*h)); T.append((k % 4*l+l//2, k//4*h+2, nom, 24))
    d_ = ImageDraw.Draw(im); [d_.rectangle(b, fill=N) for b in ((l-1, 0, l, h*2), (2*l-1, 0, 2*l, h*2), (3*l-1, 0, 3*l, h*2), (0, h-1, l*4, h))]
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(art_('peche.png'))
if __name__ == '__main__' and 'cycle' in sys.argv: cycle()
if __name__ == '__main__' and 'geste' in sys.argv:
    T = [int(q) for q in sys.argv[3].split(',')]; s = int(sys.argv[4]); w, h = 130, 84; W = Image.new('RGBA', (w*4, h*((len(T)+3)//4)))
    for k, t in enumerate(T):
        im = eau(260, 200); x, y = 110, 120; dessous(im, x, y, s, t, 4); a, b = (40, x+13) if s > 0 else (x-13, 180); ponton(im, a, b, 60, 170); geste(im, x, y, s, t, 4, ('pêcheur', 'port')); a = x-48 if s > 0 else x-82; W.alpha_composite(im.crop((a, 52, a+w, 52+h)), (k % 4*w, k//4*h))
    W.resize((W.width*4, W.height*4), 0).convert('RGB').save(sys.argv[2])
if __name__ == '__main__' and 'essai' in sys.argv:
    im = eau(300, 170); ponton(im, 20, 120, -2, 110); [objet(im, x, y, PIEU, TON) for x, y in ((21, 40), (120, 40), (21, 108), (120, 108))]; objet(im, 60, 60, PANIER, TON); objet(im, 88, 64, CORDE, TON)
    banc(im, 170, 60, 2); banc(im, 170, 110, 1); rond(im, 220, 60, 4); rond(im, 220, 60, 9); gouttes(im, 220, 60, 5, 12, 2.6, 3)
    for k, (a, p) in enumerate(((0, 0), (0, 70), (0, -70), (45, 30), (90, 0), (135, 30), (180, 0), (200, -60), (270, 0))): M.rang(im, [(0, 0, poisson(28+k*30, 145, a, p))])
    im.resize((1500, 850), 0).convert('RGB').save(sys.argv[2])
