"""Les pièces du dehors, redessinées une à une (R, 28/12 : « ya beaucoup de texture que j'aime pastrop », « trop simple », « trop aplat »). Peintes à plat, avec les matières qu'il a acceptées :
le bois du poteau (`copies.POTEAU`), la pierre des marches (`escaliers.bloc`), l'eau des rivières (`sols`), les toits (`facades.toit`), les braises et la lanterne (`copies`, `meubles`).
Règles : un objet n'est jamais d'un seul ton (chaque planche, chaque bloc a le sien) ; un trait noir autour de chaque pièce ; un seul endroit clair, celui qui compte.
Chaque fonction rend (l'image, x du milieu, y du pied). python3 dehors.py sortie.png [nom…] → la planche"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import arbres as A, copies as CO, escaliers as ES, meubles as M, sols as SO
from arbres import N, gam
from facades import PAYS, groupe, rends, toit, usage
from volumes import PIERRE, tour
BOIS = CO.POTEAU; FRAIS = CO.TRANCHE; FER = CO.FER; CORDE = gam('4a3820 7a6034 b09054 d8bc80 f0dcac'); LAINE = gam('8c8478 c0b8a8 e4dccc f6f0e4 ffffff'); OR_ = gam('6a3a00 a86200 f0a010 ffd850 fff6c0')
PLANCHE = gam('3a200e 6a4020 8e5a2c b47a40 d29c5c')      # une planche sciée, entre le bois sombre du poteau et la coupe fraîche
def vide(w=140, h=130): return np.zeros((h, w, 4), int)
def rgb(T): return np.array([c[:3] for c in T], int)
def autour(m, n=1):
    o = m.copy()
    for _ in range(n): p = np.pad(o, 1); o = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return o
def mets(a, m, T, k, trait=True):
    """une pièce : son trait noir, puis ses tons (un nombre ou un tableau)"""
    if trait: a[autour(m) & ~m] = (0, 0, 0, 255)
    T = rgb(T); k = np.broadcast_to(np.asarray(k), m.shape); a[m, :3] = T[np.clip(k, 0, len(T)-1).astype(int)][m]; a[m, 3] = 255; return a
def grille(a): return np.mgrid[:a.shape[0], :a.shape[1]]
def rect(a, x0, y0, x1, y1): Y, X = grille(a); return (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
def ell(a, x, y, rx, ry): Y, X = grille(a); return ((X-x)/rx)**2+((Y-y)/ry)**2 <= 1
def bosse(n): return lambda *q: int(CO.PV.tire(*q)*n) if hasattr(CO, 'PV') else random.Random(hash(q)).randrange(n)
def planche(a, x0, y0, x1, y1, g=0, T=PLANCHE, ton=2, debout=False, trait=True):
    """une planche et son fil : une arête au jour, une à l'ombre, quelques veines, parfois un nœud"""
    r = random.Random(g*7+x0*31+y0*17); Y, X = grille(a); m = rect(a, x0, y0, x1, y1); k = np.full(m.shape, ton)
    if debout: k[X == x1] = ton+1; k[X == x0] = ton-1
    else: k[Y == y0] = ton+1; k[Y == y1] = ton-1
    n = max(1, (x1-x0)*(y1-y0)//34)
    for _ in range(n):
        u, v, l = r.randint(x0+(1 if debout else 0), x1-(1 if debout else 0)), r.randint(y0+1, max(y0+1, y1-1)), r.randint(2, 6); c = ton-1 if r.random() < .75 else ton+1
        for i in range(l):
            p, q = (u, v+i) if debout else (u+i, v)
            if x0 <= p <= x1 and y0 <= q <= y1: k[q, p] = c
    return mets(a, m, T, k, trait)
def colle(a, i, x, y):
    """pose une image PIL, son coin en haut à gauche"""
    b = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); b.alpha_composite(i, (max(0, x), max(0, y)), (max(0, -x), max(0, -y))); a[:] = np.array(b); return a
def piece(a, q, x, y, nue=False):
    i = q[0]
    if nue: b = np.array(i); b[b[..., 3] < 255] = 0; i = Image.fromarray(b)      # sans son ombre, quand elle tomberait sur une autre pièce
    return colle(a, i, x-q[1], y-q[2])
def trace(a, chemins, T, x=0, y=0):
    """un trait épais et rond (du fer, une branche, une corde) : des lignes courbes (x, y, demi-épaisseur)"""
    i = Image.new('RGBA', (A.W, A.H)); A.bois(i, [A.courbe(*[(u-x+56, v-y+90, w) for u, v, w in c], n=6) for c in chemins], T, 0, 1); return colle(a, i, x-56, y-90)
def sol(a, m, f=96):
    """l'ombre au sol, à gauche et vers nous, derrière tout ce qui est déjà là"""
    l = m & (a[..., 3] == 0); a[l] = (0, 0, 0, f); return a
def lettres(a, x, y, L, T, s=1):
    for j, l in enumerate(L):
        for i, c in enumerate(l if s > 0 else l[::-1]):
            if c != '.': a[y-len(L)+1+j, x-len(l)//2+i] = (0, 0, 0, 255) if c == 'k' else (*T[c][:3], 255)
    return a
def fini(a, x, y): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), x, y
T_ = lambda t, g, d=0: dict(zip(t, g[d:]))
# ─── l'étal ───
BALANCE = ('......kkk......', '......kEk......', '.kkkkkkEkkkkkk.', '.kDEDDDCDDDEDk.', '.kkkkkkDkkkkkk.', '..k.k.kDk.k.k..', '.k...kkDkk...k.', 'kkkkk.kDk.kkkkk', 'kEDCk.kDk.kEDCk', '.kkk..kCk..kkk.', '.....kkDkk.....', '....kCDEDCk....', '....kkkkkkk....')
def parure(a, cx, y0, pays):
    """ce que chaque royaume pend à son comptoir : une tresse de blé (plaines), un filet et ses flotteurs (port), une toison (montagnes)"""
    Y, X = grille(a); u = X-cx; h = y0-19
    if pays == 'port':
        bas = h+7+np.round(4*np.abs(np.sin(u*math.pi/29.))).astype(int); m = (np.abs(u) <= 28) & (Y >= h) & (Y <= bas); v = Y-h; f = m & (((u+v) % 5 == 0) | ((u-v) % 5 == 0)); a[f, :3] = rgb(CORDE)[3]; b = (np.abs(u) <= 28) & (np.abs(Y-bas) <= 1); a[b] = (0, 0, 0, 255); a[(np.abs(u) <= 28) & (Y == bas), :3] = rgb(CORDE)[4]
        for x in (-22, -11, 0, 11, 22): y = h+7+round(4*abs(math.sin(x*math.pi/29.))); lettres(a, cx+x, y+2, ('.kkk.', 'kEDCk', 'kDCBk', '.kkk.'), T_('BCDE', gam('6a2a10 a84a1c e08038 f8c078')))
    elif pays == 'plaines':
        for c in (-19, 0, 19):
            for i in range(-9, 10):
                y = h+2+round(6*(1-(i/9.5)**2)); x = cx+c+i
                if abs(x-cx) <= 28: a[y-2:y+3, x] = (0, 0, 0, 255)
            for i in range(-9, 10):
                y = h+2+round(6*(1-(i/9.5)**2)); x = cx+c+i
                if abs(x-cx) <= 28: k = (i+(9 if c else 10)) % 3; T = gam('8a5a10 c08a20 ecc048 ffe890'); a[y-1:y+2, x, :3] = rgb(T)[list(((3, 2, 0), (2, 1, 1), (0, 2, 1))[k])]
        for x in (-10, 10, -28, 28): lettres(a, cx+x, h+5, ('.kkk.', 'kEDCk', 'kDCCk', '.kDk.', 'kDkCk', 'kk.kk'), T_('CDE', PAYS[pays]['tissu'], 1))      # un nœud vert à chaque attache
    elif pays == 'hors':      # la guilde : un tapis de voyage, ses losanges, ses franges
        T, O = gam('2a0e12 5a1a20 86282c a84038'), gam('8a5a18 c89030 f0c860'); m = (np.abs(u) <= 14) & (Y >= h-6) & (Y <= h+9); mets(a, m, T, np.where(Y < h, 3, 2)); b = m & ((np.abs(u) == 12) | (Y == h+7) | (Y == h-4)); a[b, :3] = rgb(O)[1]; z = np.abs((u+44) % 8-4)+np.abs(Y-(h+2)); a[m & (z == 3) & (np.abs(u) < 11), :3] = rgb(O)[2]; a[m & (z == 0) & (np.abs(u) < 11), :3] = rgb(LAINE)[2]; f = (np.abs(u) <= 14) & (Y >= h+10) & (Y <= h+12) & (X % 3 != 0); a[autour(f) & ~f & (Y > h+9)] = (0, 0, 0, 255); mets(a, f, O, np.where(Y == h+12, 0, 1), False)
    else:
        r = random.Random(3); t = np.round(2*np.abs(np.sin(u*.5+.6))).astype(int); m = (np.abs(u) <= 14+(Y % 5 < 3)) & (Y >= h-6) & (Y <= h+8+t-(np.abs(u) > 12)*3); mets(a, m, LAINE, np.where(Y > h+5+t, 1, 2))
        for j in range(5):
            for i in range(8):      # des boucles serrées, jamais alignées
                x, y = cx-15+i*4+(j % 2)*2+r.randint(0, 1), h-5+j*3+r.randint(0, 1)
                for q, w, k in ((0, 0, 3), (1, 0, 4), (2, 0, 3), (-1, 1, 1), (0, 1, 3), (2, 1, 1), (0, 2, 1), (1, 2, 1)):
                    if 0 <= y+w < a.shape[0] and m[y+w, x+q] and Y[y+w, 0] < h+7: a[y+w, x+q, :3] = rgb(LAINE)[k-(j > 3)*(k > 1)]
@functools.lru_cache(None)
def etal(stade=1, pays='plaines', var=0):
    """un étal de marché : la toile rayée tendue sur quatre poteaux, ses plis, son feston bordé de la couleur du royaume ; dessous, la place du marchand derrière son comptoir (on voit son buste)"""
    a = vide(120, 130); cx, y0 = 60, 118; T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; Y, X = grille(a)
    fond = rect(a, cx-31, 48, cx+31, y0-20)
    for s in (-1, 1): m = rect(a, cx+s*28-2, 44, cx+s*28+2, y0-14); mets(a, m, BOIS, np.where(X == cx+s*28+2, 2, 1))      # les poteaux du fond, à l'ombre
    # le comptoir : des planches debout, chacune son ton, une tablette épaisse
    r = random.Random(3); x = cx-29; k = 0
    while x < cx+29: w = min((8, 10, 9, 11)[k % 4], cx+29-x); planche(a, x, y0-19, x+w-1, y0-1, g=k, ton=(2, 1, 2, 3, 1, 2, 2)[k % 7], debout=True); x += w+1; k += 1
    m = rect(a, cx-29, y0-19, cx+29, y0-16) & (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0); a[m, :3] = (a[m, :3]*.62).astype(int)      # l'ombre de la tablette
    planche(a, cx-32, y0-22, cx+32, y0-20, g=5, ton=1); [planche(a, cx-32, y0-29+j*3+j, cx+32, y0-27+j*3+j, g=j, ton=(3, 2)[j], trait=j == 0) for j in range(2)]; a[y0-26, cx-32:cx+33, :3] = rgb(PLANCHE)[1]
    for u in (cx-27, cx+27): a[y0-21, u, :3] = rgb(FER)[4]
    lettres(a, cx-19, y0-25, BALANCE, T_('CDE', FER, 3)); mets(a, rect(a, cx+14, y0-33, cx+25, y0-27), PLANCHE, np.where(Y < y0-31, 3, 1)); a[y0-30:y0-28, cx+19:cx+21, :3] = rgb(FER)[4]      # la balance, le coffret
    parure(a, cx, y0, pays)
    for s in (-1, 1): piece(a, CO.poteau(66, 7), cx+s*33, y0, True)
    q, qx, qy = CO.lanterne(); colle(a, q, cx+22-qx, y0-48-qy)      # une lanterne sous la toile
    # la toile
    h0, h1 = 12, 45; n = 9; demi = lambda y: 32+(y-h0)*5/(h1-h0); f = (X-cx)/demi(Y); creux = np.round(2.2*np.cos(f*math.pi*.5)).astype(int); bas = h1+creux; m = (np.abs(f) <= 1) & (Y >= h0) & (Y <= bas); b = np.clip(np.floor((f+1)/2*n), 0, n-1).astype(int); u = (f+1)/2*n-b
    v = (Y-h0)/(h1-h0); onde = .6+.09*np.sin(b*2.3+1)+.1*(np.abs(u-.5)*2)**2; k = np.where(v < .09, 4, np.where(v < onde, 3, 2)); k = np.where((u < .2) & (v > .09), k-1, k); k = np.where((u > .74) & (v > .16) & (v < onde-.1), 4, k)      # chaque bande se gonfle un peu : à l'ombre à gauche, au jour à droite, et l'ombre du bas ondule avec elle
    pair = b % 2 == 0; a[autour(m) & ~m] = (0, 0, 0, 255); mets(a, m & pair, T, k, False); mets(a, m & ~pair, LAINE, np.where(k == 4, 4, k), False)
    # le feston : une languette ronde par bande, à l'ombre, bordée
    d = Y-bas; larg = 2*37/n; w_ = np.abs(u-.5)*larg; long = 9-np.where(w_ > larg/2-1.6, 3, np.where(w_ > larg/2-2.8, 1, 0)); g = (np.abs(X-cx) <= 37) & (d > 0) & (d <= long); f2 = (X-cx)/37; b2 = np.clip(np.floor((f2+1)/2*n), 0, n-1).astype(int); a[autour(g) & ~g & (d > 0)] = (0, 0, 0, 255); p2 = b2 % 2 == 0
    kk = np.where(d == 1, 1, 2); mets(a, g & p2, T, kk-(0), False); mets(a, g & ~p2, LAINE, np.where(d == 1, 0, 1), False); mets(a, g & (d >= long-1), A_, np.where(d == long, 2, 3), False); sep = g & (np.abs(u-0) < .5/larg*1.6) & (b > 0); a[sep, :3] = 0
    planche(a, cx-32, h0-4, cx+32, h0-1, g=9, T=BOIS, ton=3)      # la perche du fond, où la toile est roulée
    for s in (-1, 1): mets(a, rect(a, cx+s*34-1, h0-5, cx+s*34+1, h0), BOIS, 2)
    v_ = (a[..., 3] == 0) & (Y >= 54) & (Y < y0-24) & (np.abs(X-cx) <= 30); a[v_] = (0, 0, 0, 84)      # l'ombre sous la toile
    sol(a, rect(a, cx-42, y0-6, cx+28, y0+3)); return fini(a, cx, y0)
# ─── le puits ───
SEAU = ('.kkkkkkk.', 'kEDCCCDEk', 'kkkkkkkkk', 'kCEDDCBBk', 'kFGGFFfFk', 'kCEDDCBBk', '.kCEDCBk.', '.kFGFFfk.', '.kCDDBBk.', '..kkkkk..')
@functools.lru_cache(None)
def puits(stade=2, pays='plaines', var=0):
    """le puits : la margelle ronde, l'eau des rivières au fond, à l'ombre ; un treuil, sa corde enroulée, sa manivelle, le seau ; les poteaux de l'île, un petit toit"""
    L = [tour(0, -11, 0, 13, ((0, 16), (13, 16)), PIERRE, 'briques', g=(g := groupe()), h=6, l=9, k_=.7, dt=1, r=16), tour(0, -11, 13, 16, ((0, 17.4), (16, 17.4)), PIERRE, 'uni', g=g, k_=.7, dt=1)]; i, ox, oy = rends(L, 100, 130); a = vide(100, 130); cx, y0 = 50, 116; colle(a, i, cx-ox, y0-oy); Y, X = grille(a)
    e = SO.matiere('eau'); e = np.array(e)[..., :3].astype(int); ex, ey = cx, y0-27; m = ell(a, ex, ey, 13.4, 9.4); a[autour(m) & ~m] = (0, 0, 0, 255); a[m, :3] = e[(Y*1+40) % 256, (X+90) % 256][m]; a[m, 3] = 255
    haut = m & ~ell(a, ex-1, ey+5.4, 13.6, 9.6); a[haut, :3] = rgb(PIERRE)[1]; a[haut & (Y % 4 == 0), :3] = rgb(PIERRE)[0]; a[haut & ((X+(Y//4)*4) % 8 == 0), :3] = rgb(PIERRE)[0]      # la paroi du fond : on regarde dans le trou
    bord = m & ~haut & autour(haut, 2); a[bord, :3] = (12, 44, 60); s_ = m & ~haut & (X < ex-6-(Y-ey)*.3); a[s_, :3] = (a[s_, :3]*.72).astype(int)
    for x, y, l, c in ((ex-3, ey+5, 6, '58b0c0'), (ex-1, ey+6, 3, 'c0ecf0'), (ex+5, ey+3, 4, '58b0c0'), (ex-7, ey+3, 3, '3488a4')): a[y, x:x+l, :3] = rgb(gam(c))[0]
    for s in (-1, 1): piece(a, CO.poteau(50, 7), cx+s*20, y0-7)
    z = y0-7-34; m = rect(a, cx-19, z, cx+19, z+4) & ~rect(a, cx-22, z, cx-17, z+4) & ~rect(a, cx+17, z, cx+22, z+4); mets(a, m, BOIS, np.where(Y == z, 4, np.where(Y == z+4, 1, 2+(X % 9 == 3))))      # le treuil
    for x in range(cx-6, cx+7): a[z-1:z+6, x] = (0, 0, 0, 255); a[z:z+5, x, :3] = rgb(CORDE)[[3, 3, 2, 2, 1] if x % 3 else [1, 1, 1, 0, 0]]
    for y in range(z+6, ey-7): a[y, cx-1:cx+2] = (0, 0, 0, 255); a[y, cx, :3] = rgb(CORDE)[3 if y % 2 else 2]
    lettres(a, cx, ey+3, SEAU, {**T_('BCDE', PLANCHE, 1), 'F': FER[3], 'G': FER[5], 'f': FER[2]})
    for m, k in ((rect(a, cx+24, z+1, cx+28, z+2), 4), (rect(a, cx+27, z+1, cx+28, z+9), 3)): mets(a, m, FER, k)
    mets(a, rect(a, cx+26, z+9, cx+31, z+11), FRAIS, np.where(Y == z+9, 2, 1))      # la manivelle et sa poignée
    i, ox, oy = rends(toit(-21, 21, 14, 48, pays, y=-7, stade=1, e=4, dx=4), 100, 130); colle(a, i, cx-ox, y0-oy); sol(a, ell(a, cx-6, y0-5, 20, 8)); return fini(a, cx, y0)
# ─── le réverbère ───
LANTERNE = ('......kkk......', '.....kSkSk.....', '.....kMkSk.....', '....kkkMkkk....', '...kDMMSSSSk...', '..kDDMMMSSSSk..', '.kDDMMMMMSSSSk.', '.kkkkkkkkkkkkk.', '..kMroaaaorSk..', '..kMoaYYYaoSk..', '..kMoaYWYYoSk..', '..kMaYWWWYaSk..', '..kMaYWWWYaSk..', '..kMoaYWYaoSk..', '..kMroaaaorSk..', '.kkkkkkkkkkkkk.', '.kDDMMMMSSSSSk.', '..kkkkkkkkkkk..')
LUEUR = dict(D=(34, 44, 62), M=(64, 82, 110), S=(132, 152, 178), r=(150, 52, 14), o=(214, 108, 24), a=(246, 166, 48), Y=(255, 218, 104), W=(255, 250, 218))
@functools.lru_cache(None)
def reverbere(stade=1, pays='plaines', var=0):
    """le poteau de l'île, une potence de fer forgé et sa volute, une vraie lanterne : la flamme claire au cœur, de plus en plus sombre vers les vitres"""
    a = vide(80, 90); cx, y0 = 26, 80; h = y0-47; F4 = [FER[k] for k in (1, 2, 4, 5)]; trace(a, [((cx+3, h+17, 1.3), (cx+8, h+15, 1.3), (cx+13, h+9, 1.3), (cx+14, h+3, 1.2)), ((cx+13, h+9, 1.1), (cx+9, h+9, 1), (cx+9, h+6, .9))], F4, cx, h+30)
    trace(a, [((cx+2, h, 1.6), (cx+14, h, 1.6), (cx+25, h, 1.5), (cx+30, h-2, 1.2), (cx+29, h-5, 1), (cx+26, h-5, .9))], F4, cx, h+30); piece(a, CO.poteau(58, 9), cx, y0); mets(a, rect(a, cx-4, h-1, cx+4, h+1), FER, 3); a[h, cx-2, :3] = a[h, cx+2, :3] = rgb(FER)[5]
    lettres(a, cx+23, h+19, LANTERNE, LUEUR)
    for x, l, q in ((-9, 8, 0), (0, 9, 1), (-4, 8, 2)): pose_pierre(a, cx+x, y0-(1 if q < 2 else -1), l, 5)      # calé par trois pierres
    sol(a, ell(a, cx-5, y0+1, 11, 3)); return fini(a, cx, y0)
def pose_pierre(a, x, y, w, h, T=None, g=1):
    """un bloc taillé, sa texture (la pierre des marches, « j'aime bien cette texture »)"""
    T = rgb(T or gam("4a4846 6c6862 8c867c aca496 ccc4b4")); b = ES.bloc(w, h, T); b = ES.tache(b, T, g+x*3+y) if w > 7 and h > 7 else b; b = np.array(b).astype(int); a[y-h:y+2, x-1:x+w+1] = (0, 0, 0, 255); a[y-h+1:y+1, x:x+w] = b; return a
# ─── le brasero ───
@functools.lru_cache(None)
def brasero(stade=1, pays='plaines', var=0):
    """une corbeille de fer sur trois pieds : entre les barreaux et par-dessus le bord, les braises du four"""
    a = vide(50, 60); cx, y0 = 25, 50; Y, X = grille(a); lit = Image.new('RGBA', (32, 30)); M.braises(lit, 0, 31, 0, 29, g=8); B = np.array(lit).astype(int)
    for s, l in ((-1, 1), (1, 1), (0, 1)):      # les pieds
        for j in range(0, 17): x = cx+s*(6+j*.42); m = rect(a, round(x)-1, y0-16+j, round(x)+1, y0-16+j); a[autour(m) & ~m & (a[..., 3] == 0)] = (0, 0, 0, 255); a[m] = (*FER[3][:3], 255); a[y0-16+j, round(x)-1, :3] = rgb(FER)[2]; a[y0-16+j, round(x)+1, :3] = rgb(FER)[4]
    mets(a, rect(a, cx-9, y0-8, cx+9, y0-7), FER, np.where(X > cx+3, 4, 3))      # la traverse
    r = lambda y: 13.4-(y-(y0-32))*.33; pan = (Y >= y0-32) & (Y <= y0-17) & (np.abs(X-cx) <= r(Y)); a[autour(pan) & ~pan] = (0, 0, 0, 255); a[pan] = B[(Y-(y0-34)) % 30, (X-cx+16) % 32][pan]; a[pan, 3] = 255; f = pan & (X < cx-5); a[f, :3] = (a[f, :3]*.7).astype(int)
    for i in range(-3, 4):      # les barreaux, qui suivent la corbeille
        for y in range(y0-32, y0-16): x = round(cx+i/3.2*r(y)); a[y, x-1:x+1, :3] = [rgb(FER)[2 if i < 0 else 3], rgb(FER)[3 if i < 0 else 5 if y % 5 == 1 else 4]]
    for y, d, k in ((y0-25, 0, 0), (y0-18, 0, 0)):
        for x in range(cx-14, cx+15):
            v = (x-cx)/r(y)
            if abs(v) <= 1: j = round(2.2*math.sqrt(1-v*v)); a[y+j-1:y+j+2, x, :3] = rgb(FER)[[4 if v > -.2 else 3, 3 if v > 0 else 2, 0]]
    an = ell(a, cx, y0-33, 15, 5.4) & ~ell(a, cx, y0-33.4, 12.4, 3.8); a[autour(ell(a, cx, y0-33, 15, 5.4)) & ~ell(a, cx, y0-33, 15, 5.4) & (Y < y0-28)] = (0, 0, 0, 255); d_ = ell(a, cx, y0-33, 15, 5.4) & ~an; a[d_] = (*FER[0][:3], 255); a[an] = (*FER[3][:3], 255); a[an & (X > cx+2) & (Y > y0-34), :3] = rgb(FER)[4]; a[an & (X > cx+6) & (Y > y0-32), :3] = rgb(FER)[5]; a[an & (Y < y0-35), :3] = rgb(FER)[2]
    tas = ((X-cx)/11.4)**2+((Y-(y0-34))/np.where(Y < y0-34, 8.6, 3.2))**2 <= 1; a[autour(tas) & ~tas & (Y < y0-34)] = (0, 0, 0, 255); a[tas] = B[(Y-(y0-43)) % 30, (X-cx+16) % 32][tas]; sol(a, ell(a, cx-5, y0, 14, 3.4)); return fini(a, cx, y0)
# ─── la couchette ───
@functools.lru_cache(None)
def couchette(couv='rouge', l=30, roule=True):
    """un lit de paille par terre : la paille qui dépasse tout autour, une couverture de laine (ses rayures, ses plis, le coin rabattu), un sac roulé pour la tête"""
    T = {'rouge': gam('3a100c 641c14 8c2e20 b04a34 d07858'), 'verte': gam('14281a 24442a 38603a 55804e 80a670'), 'grise': gam('26262c 40404a 5c5c68 7e7e8a a6a6ae')}[couv]; P = gam('5c3c10 8a621c b88c30 dcb454 f4dc8c'); a = vide(60, 80); cx, y0 = 30, 66; Y, X = grille(a); r = random.Random(l)
    m = rect(a, cx-12, y0-l-6, cx+12, y0); m |= (np.abs(X-cx) <= 13+((Y*7) % 5 == 0)+((Y*3) % 7 == 0)) & (Y >= y0-l-5) & (Y <= y0-1); mets(a, m, P, 2)
    for _ in range(90):      # les brins
        x, y, n, s = r.randint(cx-13, cx+13), r.randint(y0-l-5, y0), r.randint(2, 5), r.choice((-1, 0, 1)); c = r.choice((1, 1, 3, 3, 4))
        for i in range(n):
            u, v = x+i, y+(s if i > n//2 else 0)
            if m[v, u]: a[v, u, :3] = rgb(P)[c]
    for k in range((l+4)//4): y = y0-l-3+k*4; s = (-1, 1)[k % 2]; x = cx+s*(14+(k % 3 > 0)); [a.__setitem__((y+j, x+i*s), (*P[3 if j == 0 else 1][:3], 255)) for i in range(-1, 2) for j in (0,)]
    b = np.abs(X-cx) <= 10+(Y > y0-6); m = b & (Y >= y0-l+6) & (Y <= y0-2); v = Y-(y0-l+6); k = np.full(m.shape, 2); k[X > cx+6] = 3; k[X < cx-7] = 1; pli = np.round(1.6*np.sin(X*.42)).astype(int); k[((v+pli) % 11 == 0)] -= 1; k[((v+pli) % 11 == 1) & (X > cx-6)] += 1; mets(a, m, T, k)
    sag = np.round(1.6*((X-cx)/10.)**2).astype(int); ray = m & ((v+sag == l-12) | (v+sag == l-10)); a[ray, :3] = rgb(LAINE)[1]; bas = m & (Y == y0-2); a[bas, :3] = rgb(T)[1]
    m = b & (Y >= y0-l+5) & (Y <= y0-l+8); mets(a, m, LAINE, np.where(Y == y0-l+5, 3, np.where(X < cx-6, 1, 2)))      # le drap rabattu
    if roule: m = rect(a, cx-8, y0-l-4, cx+8, y0-l+2) & ~((np.abs(X-cx) == 8) & ((Y == y0-l-4) | (Y == y0-l+2))); mets(a, m, gam('4a3a24 6e5a3a 97805a c0a87c e0d0a8'), np.where(Y < y0-l-2, 4, np.where(Y > y0-l, 1, np.where(X > cx+4, 3, 2)))); a[y0-l-3:y0-l+2, [cx-5, cx+5], :3] = rgb(CORDE)[0]      # le sac roulé, ses deux liens
    sol(a, rect(a, cx-17, y0-l+2, cx+9, y0+2)); return fini(a, cx, y0)
# ─── l'abri ───
@functools.lru_cache(None)
def abri(stade=1, pays='hors', var=0):
    """un toit sur quatre poteaux au bord du chemin : on y dort sur la paille quand on n'a rien"""
    a = vide(110, 110); cx, y0 = 55, 92; Y, X = grille(a); a[rect(a, cx-22, y0-34, cx+22, y0-4)] = (0, 0, 0, 96)
    for s in (-1, 1): m = rect(a, cx+s*20-2, y0-46, cx+s*20+2, y0-18); mets(a, m, BOIS, np.where(X == cx+s*20+2, 2, 1))
    piece(a, couchette(('rouge', 'verte', 'grise')[var % 3], 26), cx, y0-3, True)
    for s in (-1, 1): piece(a, CO.poteau(44, 9), cx+s*24, y0, True)
    for s in (-1, 1):      # les goussets, taillés dans une branche
        for j in range(9): u = cx+s*(20-j); a[y0-32+(-j)-1:y0-32-j+4, u] = (0, 0, 0, 255); a[y0-32-j:y0-32-j+3, u, :3] = rgb(BOIS)[[4, 3, 1]]
    i, ox, oy = rends(toit(-26, 26, 26, 40, 'hors', y=0, p=.55, e=3, dx=4), 110, 110); colle(a, i, cx-ox, y0-oy); sol(a, rect(a, cx-34, y0-10, cx+22, y0+3)); return fini(a, cx, y0)
# ─── la tombe ───
@functools.lru_cache(None)
def tombe(stade=1, pays='plaines', var=0):
    """un tertre à la taille d'un corps, sa terre bêchée, des pierres autour ; à la tête une croix du bois des poteaux (0) ou une stèle (1) ; des fleurs cueillies, liées"""
    import moisson as MO
    a = vide(60, 70); cx, y0 = 30, 58; Y, X = grille(a); r = random.Random(4+var); TE = gam('2e1a10 4c2e1a 6a4426 8a5e38 a87c50')
    if var == 0:
        piece(a, CO.poteau(34, 7), cx, y0-19, True); m = rect(a, cx-10, y0-43, cx+10, y0-39); mets(a, m, BOIS, np.where(Y == y0-43, 4, np.where(Y == y0-39, 1, 2))); a[y0-41, cx-8:cx-4, :3] = a[y0-41, cx+5:cx+8, :3] = rgb(BOIS)[1]
        for k in range(-3, 4): a[y0-41+k, cx+k, :3] = a[y0-41-k, cx+k, :3] = rgb(CORDE)[3 if k > 0 else 2]      # liée d'une corde en croix
    else:
        P = gam('3a3a42 5c5c66 82828a a8a8ac ccccca'); m = (np.abs(X-cx) <= 9) & (Y <= y0-19) & (Y >= y0-44+np.round((np.abs(X-cx)/9.)**2*6)); k = np.where(X > cx+5, 4, np.where(X < cx-6, 1, np.where((X-cx)*.8+(Y-(y0-32))*.6 < -4, 2, 3))); k = np.where((Y > y0-24), 2, k); mets(a, m, P, k)
        for u, v, l in ((-4, -36, 9), (-4, -33, 6), (-4, -30, 8)): a[y0+v, cx+u:cx+u+l, :3] = rgb(P)[1]; a[y0+v+1, cx+u+1:cx+u+l+1, :3] = rgb(P)[4]
        for u, v in ((6, -41), (6, -40), (5, -39), (6, -38), (-7, -27), (-6, -26), (-7, -25)): a[y0+v, cx+u, :3] = rgb(P)[0]
    e = ((X-cx)/12.5)**4+((Y-(y0-11))/11.)**4 <= 1; k = np.where(X-cx > 5, 3, np.where((X-cx) < -8, 1, 2)); k = np.where(Y > y0-4, 1, k); k = np.where((Y < y0-18) & (X > cx-4), 3, k); mets(a, e, TE, k)
    for _ in range(26):      # les mottes
        x, y = r.randint(cx-9, cx+8), r.randint(y0-19, y0-4); a[y, x:x+3, :3] = rgb(TE)[3 if x > cx-3 else 2]; a[y+1, x:x+2, :3] = rgb(TE)[1]
    for x, y, w, h in ((-14, -15, 7, 6), (-15, -7, 6, 5), (-12, 0, 8, 6), (-3, 3, 9, 6), (7, 2, 7, 5), (13, -3, 7, 6), (14, -12, 6, 5)):      # quelques pierres pour tenir la terre, jamais deux pareilles
        u, v = cx+x, y0-1+y; m = (np.abs((X-u)/(w/2+.4))**2.6+np.abs((Y-(v-h/2))/(h/2+.4))**2.6) <= 1; q_ = (X-u)*.9-(Y-(v-h/2))*1.1; mets(a, m, gam('4a4850 6a6870 8e8e94 b2b2b4 d2d0cc'), np.where(q_ > w*.28, 4, np.where(q_ > -w*.2, 3, np.where(q_ > -w*.62, 2, 1))))
    q = Image.new('RGBA', (60, 70))
    for k, (x, y, n) in enumerate(((-4, -9, 'coquelicot'), (0, -7, 'bleuet'), (3, -9, 'coquelicot'), (-1, -11, 'coquelicot'))): MO.fleur(q, cx+x, y0+y, n, k)
    colle(a, q, 0, 0); a[y0-6, cx-2:cx+3, :3] = rgb(CORDE)[3]; sol(a, ell(a, cx-4, y0-6, 14, 9)); return fini(a, cx, y0)
# ─── le chantier ───
@functools.lru_cache(None)
def chantier(stade=2, pays='plaines', var=0):
    """l'échafaudage qu'on monte contre un mur : des perches de bois brut liées à la corde, deux planchers, une échelle, une poulie et son panier ; à côté, ce qui sert : le tonneau d'eau, les planches, les pierres taillées"""
    a = vide(260, 140); cx, y0 = 96, 118; Y, X = grille(a); XS = (-44, -15, 15, 44)
    perche = lambda x, h, y, T=CO.ECORCE: trace(a, [((x, y, 2.4), (x-.5, y-h*.5, 2.2), (x+.3, y-h, 2))], T, x, y)
    def plancher(y, d):      # trois planches vues d'en haut, inégales, et la tranche de celle de devant
        for j in range(3): planche(a, cx-51+(j*5 % 7), y-d+j*4, cx+50-(j*3 % 5), y-d+j*4+2, g=j+y, ton=(2, 3, 2)[j], trait=True)
        planche(a, cx-50, y-d+12, cx+49, y-d+13, g=9, ton=1)
    def noeud(x, y):
        a[y-4:y+5, x-4:x+5] = (0, 0, 0, 255); a[y-3:y+4, x-3:x+4, :3] = rgb(CORDE)[2]
        for u in range(-3, 4):
            for v in range(-3, 4): d = (u+v*2) % 5; a[y+v, x+u, :3] = rgb(CORDE)[0 if d == 0 else 3 if d == 2 or u > 1 and d == 3 else 2 if u > -2 else 1]
    for x in XS: trace(a, [((cx+x+4, y0-16, 1.8), (cx+x+4, y0-40, 1.8), (cx+x+4, y0-84, 1.6))], [CO.ECORCE[0], CO.ECORCE[0], CO.ECORCE[1], CO.ECORCE[2]], cx+x, y0-10)      # les perches du fond, à l'ombre
    for z in (36, 66): plancher(y0-z+4, 12)
    trace(a, [((cx-42, y0-4, 1.8), (cx-14, y0-34, 1.8))], CO.ECORCE, cx-28, y0-4); trace(a, [((cx+42, y0-38, 1.8), (cx+16, y0-62, 1.8))], CO.ECORCE, cx+30, y0-10)
    for x in XS: perche(cx+x, 82+(x % 5), y0)
    for z in (31, 61):
        trace(a, [((cx-52, y0-z, 1.9), (cx, y0-z+.6, 1.9), (cx+52, y0-z, 1.8))], CO.ECORCE, cx, y0-10)
        for x in XS: noeud(cx+x, y0-z)
    ex = cx-30      # l'échelle
    for s in (-5, 5): planche(a, ex+s-1, y0-44, ex+s+1, y0+2, g=s+8, T=BOIS, ton=3, debout=True)
    for z in range(3, 42, 7): m = rect(a, ex-3, y0-z, ex+3, y0-z+1); mets(a, m, BOIS, np.where(Y == y0-z, 4, 2))
    px = cx+30; planche(a, px-14, y0-84, px+31, y0-81, g=2, T=BOIS, ton=3); mets(a, ell(a, px+27, y0-78, 3.4, 3.4), FER, np.where(X > px+27, 4, 3)); a[y0-78, px+27, :3] = 0      # la poulie
    for y in range(y0-75, y0-22): a[y, px+29:px+32] = (0, 0, 0, 255); a[y, px+30, :3] = rgb(CORDE)[3 if y % 2 else 2]
    lettres(a, px+30, y0-12, ('....kEk....', '...kD.Dk...', '..kD...Dk..', 'kkkkkkkkkkk', 'kEDEDDEDDCk', 'kCkCCkCCkBk', 'kEDEDDEDDCk', '.kCCkCCkBk.', '.kDEDDEDCk.', '..kkkkkkk..'), T_('BCDE', gam('6a4416 94682c c0924c e4bc74')))      # le panier
    bx = cx+86      # le tas de pierres : posées, pas alignées
    for x, y, w, h in ((-22, 0, 18, 12), (-3, 0, 14, 12), (12, 0, 19, 11), (-17, -13, 15, 10), (-1, -13, 20, 11), (-12, -24, 17, 10), (36, 5, 13, 9)): pose_pierre(a, bx+x, y0+2+y, w, h, g=x+40)      # serrées, de tailles différentes, une encore par terre
    L = CO.vide(); T = M.tonneau(-62, 30); i, ox, oy = rends(T, 230, 140, bas=60); colle(a, i, cx-ox-22, y0-oy-28); i, ox, oy = rends([dict(q) for q in M.planches(64, 24, 5, 40)], 230, 140, bas=60); colle(a, i, cx-ox+22, y0-oy-56)
    sol(a, rect(a, cx-58, y0-6, cx+44, y0+2)); sol(a, rect(a, bx-29, y0-6, bx+46, y0+7)); return fini(a, cx, y0)
# ─── l'épave ───
LAVE = gam('241f1c 453c34 6a5d4c 8e7e64 b4a484'); ROUX_ = gam('2a1a12 4a3020 6c4a30 8e6844 b08a60')
@functools.lru_cache(None)
def epave(stade=1, pays='port', var=0):
    """un bateau jeté à la côte : la proue debout, le flanc ouvert, les membrures nues comme des côtes, le mât penché et sa voile en loques ; le sable l'a déjà à moitié pris"""
    a = vide(220, 170); cx, y0 = 100, 146; Y, X = grille(a); u = X-cx; v = Y-y0; r = random.Random(5); sable = np.array(SO.matiere('sable'))[..., :3].astype(int); som = [LAVE[0], *LAVE[:3]]
    haut = np.where(u < -8, -30-15*(np.clip(-u-8, 0, 70)/56.)**2, -30-.0*u); bas = np.where(u < -36, -(np.clip(-u-36, 0, 40)/25.)**2*24, 0)
    # l'autre bord, vu par-dedans : à l'ombre, ses membrures
    m = (u > -56) & (u < 30) & (v >= haut-13) & (v < haut+6) & (v < bas-4); k = np.where((v-haut+13) % 6 < 1, 0, 1); k = np.where(v < haut-11, 2, k); mets(a, m, LAVE, k)
    for q in range(-48, 26, 12): mets(a, m & (np.abs(u-q) <= 1), LAVE, np.where(u-q == 1, 3, 2))
    for q, h in ((38, 34), (51, 28), (63, 18)): trace(a, [((cx+q, y0-12, 2.2), (cx+q+5, y0-22, 2.1), (cx+q+3, y0-12-h, 1.5))], som, cx+q, y0-8)
    # le mât, sa vergue, la voile
    trace(a, [((cx-14, y0-22, 4), (cx+10, y0-62, 3.4), (cx+30, y0-96, 2.8))], [ROUX_[k] for k in (0, 1, 2, 3)], cx, y0-50); mets(a, (np.abs(u-31) <= 2) & (v > -101) & (v < -95) & ((u+v) % 3 != 0), ROUX_, 4)
    xa, ya, xb, yb = -16, -66, 58, -84; t = (u-xa)/(xb-xa); ligne = ya+(yb-ya)*t; dech = 27+7*np.sin(t*9+1)+5*np.sin(t*23)+(np.abs(t-.33) < .035)*-16+(np.abs(t-.71) < .03)*-12; m = (t > .05) & (t < .95) & (v > ligne) & (v < ligne+dech); trou = ell(a, cx+8, y0-58, 4, 5) | ell(a, cx+37, y0-65, 3, 3.6) | ell(a, cx+22, y0-72, 2, 2); m &= ~trou
    onde = np.sin(t*21+(v-ligne)*.05); k = np.where(onde > .45, 4, np.where(onde > -.35, 3, 2)); k = np.where(v > ligne+dech-3, 1, np.where(v < ligne+4, 2, k)); mets(a, m, gam('5a5040 8a7e68 b8ac90 dcd2b4 f2ecd6'), k)
    trace(a, [((cx+xa, y0+ya, 1.8), (cx+(xa+xb)/2, y0+(ya+yb)/2-1, 2.4), (cx+xb, y0+yb, 1.6))], [ROUX_[k] for k in (0, 1, 2, 3)], cx+20, y0-60)
    for q in (.1, .36, .62, .88): x = round(cx+xa+(xb-xa)*q); y = round(y0+ya+(yb-ya)*q); a[y-3:y+4, x-1:x+2] = (0, 0, 0, 255); a[y-2:y+3, x, :3] = rgb(CORDE)[3]
    # le flanc : des virures courbes, chaque bordage son ton, la cassure à droite, le trou
    n = 6; p = (v-haut)/np.maximum(1, bas-haut)*n; b = np.clip(np.floor(p), 0, n-1).astype(int); fin = np.array([22, 34, 17, 29, 38, 46])[b]; flanc = (u > -64) & (v >= haut) & (v <= bas) & (u < fin+(v % 3)-1); troue = (b >= 1) & (b <= 3) & (u > np.array([0, -21, -26, -17, 0, 0])[b]+(v % 3)) & (u < np.array([0, 1, 6, -3, 0, 0])[b]-(v % 2)*2); mets(a, flanc, LAVE, 1)
    for i in range(n):
        x = -66+(i*13) % 19; j = 0
        while x < 48:
            l = r.randint(22, 36); q = flanc & (b == i) & (u >= x) & (u < x+l); T = ROUX_ if (i*3+j*5) % 7 == 0 else LAVE; g = 2+((i+j*2) % 3 == 0)-((i*2+j) % 4 == 1)*1; f = p-i; c = np.where(f < .22, g+1, np.where(f > .8, g-1, g)); mets(a, q, T, c, False)
            for _ in range(l//5): xx, yy = r.randint(x+1, x+l-4), r.randint(-44, 0); w = q & (u >= xx) & (u < xx+r.randint(2, 6)) & (v == yy); a[w, :3] = rgb(T)[max(0, g-1)]
            jt = flanc & (b == i) & (u == x); a[jt, :3] = 0; x += l; j += 1
    a[flanc & (np.abs(p-np.round(p)) < .09) & (p > .3) & (p < n-.3), :3] = (20, 16, 14); a[autour(flanc & troue) & flanc, :3] = 0; a[flanc & troue, :3] = (22, 17, 18)
    for q in (-20, -9, 1): w = flanc & troue & (np.abs(u-q) <= 1); a[w, :3] = rgb(LAVE)[1]; a[w & (u == q+1), :3] = rgb(LAVE)[2]
    m = (u > -62) & (u < 20) & (v >= haut-3) & (v < haut+1) & ~((u > -4) & (u < 3)); mets(a, m, LAVE, np.where(v < haut-1.5, 4, 3))      # le plat-bord
    trace(a, [((cx-39, y0-1, 3), (cx-55, y0-16, 3), (cx-63, y0-40, 3), (cx-66, y0-62, 2.6), (cx-60, y0-68, 2.2))], [ROUX_[k] for k in (0, 1, 2, 3)], cx-50, y0)      # l'étrave
    for q, h, d in ((30, 36, 5), (45, 31, 6), (59, 23, 6), (71, 15, 4)): trace(a, [((cx+q, y0-3, 2.7), (cx+q+d+2, y0-h*.4, 2.6), (cx+q+d, y0-h, 1.7))], [LAVE[k] for k in (0, 1, 2, 4)], cx+q, y0)      # les membrures
    for x, y, l in ((-50, -26, 9), (-30, -9, 7), (-27, -9, 11), (14, -19, 8), (33, -6, 7), (-52, -29, 5)):      # le goémon
        for j in range(l): a[y0+y+j, cx+x+(j//3 % 2)] = (*gam('2c4a24 4a7034 6c9440')[2 if j < 2 else 1 if j < l-2 else 0][:3], 255)
    # une planche arrachée, et le sable qui monte
    planche(a, cx+44, y0+8, cx+82, y0+12, g=4, T=LAVE, ton=2)
    enfoui = (v > 1) & (u > 24) & (u < 90); a[enfoui & (v < 7)] = 0; d = -3-4*np.exp(-((u+20)/16.)**2)-6*np.exp(-((u-38)/13.)**2)-3*np.exp(-((u-70)/9.)**2)-5*np.exp(-((u+44)/9.)**2)+np.sin(u*.5)*.8; m = (v >= d) & (v <= 7-(np.abs(u-8)/78.)**4*9) & (np.abs(u-8) < 80) & ~((v >= 7) & (u > 42)); a[m, :3] = sable[(Y+30) % 256, (X+11) % 256][m]; a[m, 3] = 255; c = m & (v < d+1.2); a[c, :3] = np.minimum(255, a[c, :3]*1.12+6).astype(int); c = m & (v > d+1.2) & (v < d+2.4) & (u % 7 < 4); a[c, :3] = (a[c, :3]*.9).astype(int)
    sol(a, ell(a, cx-48, y0-2, 27, 7)); return fini(a, cx, y0)
# ─── les trésors cachés : six cachettes, fermée (ce qu'on remarque en passant), ouverte (ce qu'on y trouve) ───
OEUF = ('..kkk..', '.kDEEk.', '.kEWEk.', 'kDEWEDk', 'kDDEEDk', 'kCDDDCk', '.kBCBk.', '..kkk..'); TERRE_ = gam('2e1a10 4c2e1a 6a4426 8a5e38 a87c50')
def oeufs(a, x, y, L): [lettres(a, x+u, y+v, OEUF, {**T_('BCDE', OR_, 1), 'W': OR_[4]}) for u, v in L]; return a
def remuee(a, x, y, rx, ry, g=1, T=TERRE_):
    """de la terre remuée : un bord irrégulier, des mottes"""
    r = random.Random(g); Y, X = grille(a); t = np.arctan2(Y-y, X-x); m = ((X-x)/rx)**2+((Y-y)/ry)**2 <= 1+.16*np.sin(t*5+g)+.1*np.sin(t*9); k = np.where((X-x)*.5-(Y-y) > ry*.35, 3, np.where((X-x)*.5-(Y-y) < -ry*.45, 1, 2)); mets(a, m, T, k, False); b = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); a[b, :3] = rgb(T)[0]
    for _ in range(int(rx*ry/7)):
        u, v = r.randint(int(x-rx), int(x+rx)), r.randint(int(y-ry), int(y+ry))
        if m[v, u] and m[min(v+1, a.shape[0]-1), u] and m[v, min(u+2, a.shape[1]-1)]: a[v, u:u+3, :3] = rgb(T)[4 if r.random() < .3 else 3]; a[v+1, u:u+2, :3] = rgb(T)[1]
    return a
def trou(a, x, y, rx, ry, T=TERRE_): m = ell(a, x, y, rx, ry); mets(a, m, T, 0); h = m & ~ell(a, x, y+2.4, rx, ry); a[h, :3] = rgb(T)[1]; return a
def fronde(a, x, y, s, l, T): 
    """une fougère : une tige courbe, ses folioles de plus en plus courtes"""
    for i in range(l):
        t = i/l; u, v = x+s*i, y-round(math.sin(t*2.6)*l*.42); w = max(1, round((1-t)*4.4)); a[v, u] = (*T[1][:3], 255)
        if i % 2 == 0: [a.__setitem__((v-j, u-s*(j//2)), (*T[3 if j > 1 else 2][:3], 255)) for j in range(1, w+1)]; [a.__setitem__((v+j, u-s*(j//2)), (*T[1 if j > 1 else 2][:3], 255)) for j in range(1, w)]
def noircis(a, m0):
    """le trait noir autour de tout ce qu'on vient de peindre"""
    m = (a[..., 3] == 255) & ~m0; b = autour(m) & ~m & ~m0; a[b] = (0, 0, 0, 255); return a
FOUG = gam('12301a 1e4c24 34783a 5ca84c')
@functools.lru_cache(None)
def tresor(ouvert=0, sorte='souche', var=0):
    a = vide(80, 60); cx, y0 = 36, 46; Y, X = grille(a); o = ouvert
    if sorte == 'souche':
        import cours as CR
        i = Image.new('RGBA', (80, 60)); f = CR.hache, CR.eclats; CR.hache = lambda *q: None
        try: CR.billot(i, cx, y0)
        finally: CR.hache = f[0]
        colle(a, i, 0, 0); yc = y0-13; [lettres(a, cx+x, y0+y, L, T_('abcd', FOUG)) for x, y, L in ((-13, 1, ('.kk..', 'kcdkk', 'kbccdk', '.kbbk.')), (12, 2, ('..kk.', '.kddk', 'kbcck', '.kkk.')))]
        if not o:      # un couvercle d'écorce, mal remis : il dépasse
            m = ell(a, cx+2, yc-1, 9.6, 3.6); mets(a, m, CO.ECORCE, np.where((X-cx)*.4-(Y-yc) > 2, 3, np.where((X+Y*2) % 7 == 0, 1, 2))); a[yc+2, cx-9:cx-6, :3] = 0; a[yc+1, cx-9:cx-7, :3] = rgb(OR_)[3]
        else: trou(a, cx, yc, 8.6, 3.4, CO.ECORCE); (w := a.copy(), oeufs(w, cx, yc+3, ((-5, 0), (4, 0), (0, 1))), a.__setitem__((z := (Y <= yc+3) & ~((np.abs(X-cx) > 7) & (Y > yc+2)), ), w[z])); m = ell(a, cx+19, y0-1, 8, 3.2); mets(a, m, CO.ECORCE, np.where((X-cx-19)*.4-(Y-y0) > 2, 3, np.where((X+Y*2) % 7 == 0, 1, 2)))
        sol(a, ell(a, cx-5, y0, 17, 4))
    elif sorte == 'jarre':
        T = gam('4a1e10 7c3a1e ac5a30 d0804c ecaa78'); L = gam('4e4230 7e6e50 a89670 ccbc92 eae0bc'); remuee(a, cx, y0-3, 17, 6.6, 3); r = np.where(Y < y0-17, 5, 5+8*np.sin(np.clip((Y-(y0-17))/13., 0, 1)*2.3)); s_ = (X-cx)/np.maximum(1, r)
        for s in (-1, 1): trace(a, [((cx+s*5, y0-21, 1.3), (cx+s*12, y0-21, 1.3), (cx+s*11, y0-13, 1.3))], [T[1], T[1], T[2], T[3]], cx, y0-6)      # les anses
        m = (Y <= y0-3) & (Y >= y0-23) & (np.abs(X-cx) <= r); mets(a, m, T, np.where(s_ > .5, 3, np.where(s_ > -.55, 2, 1))); a[m & (np.abs(s_-.42) < .13) & (Y > y0-16) & (Y < y0-9), :3] = rgb(T)[4]
        for y, p in ((y0-13, 1), (y0-10, 0)): z = m & (Y == y+(0 if p else (X//2 % 2))); a[z, :3] = np.where((X > cx+5)[..., None], rgb(T)[4], rgb(T)[1])[z]      # un filet et une frise, gravés
        if not o:
            m = (ell(a, cx, y0-25, 6.6, 3.4) | (np.abs(X-cx) <= 7-(X % 3 == 0)) & (Y > y0-25) & (Y < y0-19-(X % 4 == 0)*2)); mets(a, m, L, np.where(X > cx+2, 4, np.where(X < cx-4, 2, 3))); a[y0-22, cx-6:cx+7, :3] = rgb(CORDE)[2]; a[y0-23, cx-6:cx+7, :3] = rgb(CORDE)[0]; lettres(a, cx+3, y0-18, ('.kkk', 'kDCk', '.kCk', '..kk'), T_('CD', CORDE, 2))      # le bouchon de toile, sa corde et son nœud
        else:
            mets(a, ell(a, cx, y0-24, 7.4, 3.4), T, np.where(X > cx+1, 4, 3)); trou(a, cx, y0-24, 5.6, 2.2, T); q = np.zeros_like(a); oeufs(q, cx, y0-20, ((-2, 0), (3, -1))); w = (q[..., 3] > 0) & (Y < y0-22); a[w] = q[w]; oeufs(a, cx, y0-1, ((-15, 1), (15, 2))); mets(a, ell(a, cx+27, y0-1, 6, 2.6), L, np.where(X > cx+28, 4, np.where((X+Y) % 5 == 0, 2, 3)))
        sol(a, ell(a, cx-6, y0-3, 17, 4))
    elif sorte == 'dalle':
        P = gam('3e3e46 5e5e68 84848e a8a8ae ccccce'); d = 13 if o else 0
        if o: trou(a, cx-3, y0-7, 13, 6.4); oeufs(a, cx-3, y0-3, ((-7, -2), (0, 0))); m = rect(a, cx-9, y0-15, cx+3, y0-13) & (a[..., 3] == 255); a[m, :3] = rgb(TERRE_)[1]
        else: remuee(a, cx, y0-5, 18, 7.6, 7)
        x0 = cx+d; m = (np.abs(X-x0+(Y-y0)*.3+2) <= 13-(Y < y0-13)*2-(Y > y0-5)*1) & (Y >= y0-14) & (Y <= y0-3); k = np.where(Y > y0-6, 1, np.where((X-x0)*.6-(Y-y0+9) > 5, 4, np.where((X-x0)*.6-(Y-y0+9) > -4, 3, 2))); mets(a, m, P, k); [a.__setitem__((y0-13+j, x0-3+(j//2)-(j == 4)*1, slice(0, 3)), rgb(P)[1]) for j in range(8)]
        for u, v in ((4, -11), (5, -10), (6, -9), (7, -8), (7, -11), (6, -10), (5, -9), (4, -8)): a[y0+v, x0+u, :3] = rgb(P)[1]      # une croix grattée : celui qui l'a caché s'en souvient
        lettres(a, x0-10, y0-12, ('.kkk.', 'kcddk', 'kbcck', '.kkk.'), T_('abcd', FOUG)); sol(a, ell(a, cx-4+d//2, y0-4, 19, 6))
    elif sorte == 'barrique':
        T = gam('2c1a10 54331c 7c5230 a47644 c89c64'); S_ = [tuple(int(v) for v in c[:3])+(255,) for c in gam('8c7440 b09858 d0b878 e4d094 f4e6b4')]
        l = 34; m = (np.abs(X-cx) <= l/2) & (np.abs(Y-(y0-9)) <= 9.4-((X-cx)/(l/2.))**2*2.4) & (Y < y0-1); u = Y-(y0-9); k = np.where(u < -6, 4, np.where(u < -2, 3, np.where(u < 4, 2, 1))); k = np.where((u+20) % 5 == 0, 0, k); mets(a, m, T, k)
        for x in (-12, -5, 6, 13): c = m & (np.abs(X-cx-x) <= 1); a[c, :3] = rgb(FER)[np.where(u < -5, 5, np.where(u < 2, 3, 2))][c]; a[m & (X == cx+x-2), :3] = 0; a[m & (X == cx+x+2), :3] = 0
        if o: h = ell(a, cx+17, y0-9, 4.4, 7.6); mets(a, h, T, 0); oeufs(a, cx+17, y0-1, ((0, -3), (6, 0), (15, 1)))
        else: h = ell(a, cx+17, y0-9, 4.4, 7.6); mets(a, h, T, np.where(X > cx+18, 4, 3)); a[h & (Y % 4 == 1), :3] = rgb(T)[1]
        r = np.random.RandomState(2); d_ = y0-4-2.6*np.sin((X-cx+16)*.19)-1.5*np.sin(X*.5); d_ = d_+np.clip(np.abs(X-cx)-14, 0, 9)**1.5*.26; g = (Y >= d_) & (Y <= y0+3-((X-cx)/24.)**2*3) & (np.abs(X-cx) < 23) & ~((X > cx+13) & (o == 1) & (Y < y0+1)); mets(a, g, S_, np.where(Y < d_+1.4, 4, np.where((X*3+Y*7) % 13 == 0, 1, 3)), False); f = g & ~autour(~g) ; sol(a, ell(a, cx-6, y0-1, 21, 5))
    elif sorte == 'buisson':
        import decor as DE
        C = gam('2e1a0e 54301a 7e4e2a a8703e cc9a62'); q, qx, qy = DE.buisson(1, 'hors', var); colle(a, q, cx-qx-(6 if o else 0), y0-qy-2); px, py = (cx+20, y0+3) if o else (cx+12, y0+2)
        z = (Y-(py-7))/7.4; r = np.where(Y > py-13, 10.4*np.sqrt(np.clip(1-np.abs(z)**2.6*.62, 0, 1)), np.where(Y > py-16, 3.4, 3.4+(py-16-Y+1)*.9)); m = (Y <= py) & (Y >= py-(20 if not o else 11)) & (np.abs(X-px-(Y > py-5)) <= r); q_ = (X-px)*.8-(Y-(py-7))*.9; mets(a, m, C, np.where(q_ > 7, 4, np.where(q_ > 1, 3, np.where(q_ > -6, 2, 1))))      # le sac de cuir
        for u, v, l, w in ((-2, -12, 5, -1), (2, -12, 4, 1), (0, -12, 3, 0), (-6, -4, 3, -1)): [a.__setitem__((py+v+j, px+u+w*(j//2), slice(0, 3)), rgb(C)[1]) for j in range(l)]      # les fronces, sous le lien
        if not o: a[py-15:py-12, px-4:px+5] = (0, 0, 0, 255); a[py-14, px-4:px+5, :3] = rgb(CORDE)[3]; a[py-13, px-3:px+4, :3] = rgb(CORDE)[1]; lettres(a, px+5, py-9, ('kk..', 'kDk.', '.kDk', '.kCk', '..k.'), T_('CD', CORDE, 2))
        else: mets(a, ell(a, px+1, py-12, 10, 4), C, np.where(X > px+3, 4, 3)); trou(a, px+1, py-12, 7.8, 2.6, C); w = a.copy(); oeufs(w, px+1, py-8, ((-5, -1), (4, -1), (0, 0))); z = (Y <= py-10) & (np.abs(X-px-1) < 9); a[z] = w[z]
    elif sorte == 'cairn':
        P = gam('3e3e46 5e5e68 84848e a8a8ae d0d0d0'); L = ((-9, 0, 14, 8), (6, 1, 15, 8), (-3, -6, 15, 8), (4, -11, 11, 7), (-1, -16, 9, 6)) if not o else ((-17, 0, 12, 7), (15, 1, 13, 8), (17, -8, 10, 6), (-14, -8, 13, 8), (3, 4, 10, 6))
        if o: remuee(a, cx, y0-5, 15, 6.6, 5); trou(a, cx, y0-6, 9, 4.4); oeufs(a, cx, y0-3, ((-5, -1), (4, -2), (-1, 1)))
        for x, y, w, h in L:
            u, v = cx+x, y0+y-h/2; m = (np.abs((X-u)/(w/2+.4))**2.4+np.abs((Y-v)/(h/2+.4))**2.4) <= 1; q = (X-u)*.7-(Y-v)*1.3; mets(a, m, P, np.where(q > w*.3, 4, np.where(q > -w*.12, 3, np.where(q > -w*.42, 2, 1)))); a[m & (np.abs((X-u)*.8+(Y-v)-1) < .6) & (X > u-3), :3] = rgb(P)[1]
        if not o: a[y0-13, cx-4:cx-2, :3] = rgb(OR_)[3]; a[y0-12, cx-4, :3] = rgb(OR_)[2]
        sol(a, ell(a, cx-5, y0-1, 18, 4))
    return fini(a, cx, y0)
CACHETTES = ('souche', 'jarre', 'dalle', 'barrique', 'buisson', 'cairn')
def butin(stade=1, pays='hors', var=0): return tresor(max(0, stade-1), CACHETTES[var % len(CACHETTES)])
def dans(im, q, x, y): im.alpha_composite(q[0], (int(x-q[1]), int(y-q[2]))) if x >= q[1] and y >= q[2] else im.alpha_composite(q[0].crop((max(0, int(q[1]-x)), max(0, int(q[2]-y)), *q[0].size)), (max(0, int(x-q[1])), max(0, int(y-q[2])))); return im
def pose_en(S, q, x, y): S.peint(lambda im, _: dans(im, q, x, y), y)      # la même pièce, dans une salle
PIECES = dict(etal=etal, puits=puits, reverbere=reverbere, brasero=brasero, abri=abri, tombe=tombe, chantier=chantier, epave=epave, butin=butin)
SOLS_ = dict(souche='bois', jarre='prairie', dalle='mont', barrique='sable', buisson='herbe', cairn='alpage')
def planche_(L, Z=5, W=230, S=None):
    """la planche : chaque pièce sur son sol"""
    I = [f() for f in L]; X, y, h, R = 10, 0, 0, []
    for q in I:
        b = q[0].getbbox(); w = b[2]-b[0]+14
        if X+w > W: X, y, h = 10, y+h+12, 0
        R.append((q, X-b[0], y, b)); X += w; h = max(h, b[3]-b[1])
    H = y+h+14; g = np.array(SO.matiere('herbe'))[..., :3]; Yy, Xx = np.mgrid[:H, :W]; o = Image.fromarray(g[Yy % 256, Xx % 256].astype(np.uint8)).convert('RGBA'); lig = {}
    for q, x, y, b in R: lig[y] = max(lig.get(y, 0), b[3]-b[1])
    for q, x, y, b in R: o.alpha_composite(q[0].crop(b), (x+b[0], y+6+lig[y]-(b[3]-b[1])))
    return o.resize((W*Z, H*Z), 0)
def cachettes(Z=4, L=96, H=74):
    """la planche des trésors : à gauche ce qu'on remarque en passant, à droite ce qu'on y trouve"""
    o = Image.new('RGBA', (L*4+12, H*3+8), (0, 0, 0, 255))
    for i, n in enumerate(CACHETTES):
        x0, y0 = 2+(i % 2)*(L*2+4)+4*(i % 2), 2+(i//2)*(H+2); g = np.array(SO.matiere(SOLS_[n]))[..., :3]; Yy, Xx = np.mgrid[:H, :L*2]; o.paste(Image.fromarray(g[(Yy+i*31) % 256, (Xx+i*57) % 256].astype(np.uint8)), (x0, y0))
        for k in (0, 1): q, x, y = tresor(k, n); o.alpha_composite(q, (x0+L*k+L//2-x-(4*k), y0+H-16-y))
    o = o.resize((o.width*Z, o.height*Z), 0); d = ImageDraw.Draw(o); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    for i, n in enumerate(('la souche creuse', 'la jarre enterrée', 'la dalle déplacée', 'la barrique ensablée', 'le sac dans le buisson', 'le tas de pierres')): x, y = (2+(i % 2)*(L*2+8))*Z+10, (2+(i//2)*(H+2))*Z+10; t = f'{i+1}  {n}'; w = d.textlength(t, font=f); d.rectangle((x, y, x+w+20, y+38), fill=(18, 16, 20)); d.text((x+10, y+3), t, fill=(240, 236, 224), font=f)
    return o
if __name__ == '__main__':
    v = sys.argv[1:]; L = []
    if v[1:] == ['cachettes']: cachettes().convert('RGB').save(v[0]); sys.exit()
    for n in v[1:] or PIECES: n, *p = n.split(':'); L.append(functools.partial(dict(PIECES, tresor=tresor, couchette=couchette)[n], *([int(p[0])] if p else []), *p[1:2], *map(int, p[2:3])))
    planche_(L).convert('RGB').save(v[0])
