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
def referme(a):
    """le trait noir ne s'interrompt jamais : là où une couleur touche le vide, on pose le noir"""
    p = a[..., 3] == 255; z = autour(p & (a[..., :3].sum(-1) > 0)) & ~p; a[z] = (0, 0, 0, 255); return a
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
    lettres(a, cx-19, y0-25, BALANCE, T_('CDE', FER, 3))      # la balance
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
    a = vide(80, 90); cx, y0 = 26, 80; p = y0-5; h = p-47; F4 = [FER[k] for k in (1, 2, 4, 5)]; trace(a, [((cx+3, h+17, 1.3), (cx+8, h+15, 1.3), (cx+13, h+9, 1.3), (cx+14, h+3, 1.2)), ((cx+13, h+9, 1.1), (cx+9, h+9, 1), (cx+9, h+6, .9))], F4, cx, h+30)
    trace(a, [((cx+2, h, 1.6), (cx+14, h, 1.6), (cx+25, h, 1.5), (cx+30, h-2, 1.2), (cx+29, h-5, 1), (cx+26, h-5, .9))], F4, cx, h+30); piece(a, CO.poteau(58, 9), cx, p, True); mets(a, rect(a, cx-4, h-1, cx+4, h+1), FER, 3); a[h, cx-2, :3] = a[h, cx+2, :3] = rgb(FER)[5]
    lettres(a, cx+23, h+19, LANTERNE, LUEUR)
    # le socle : un bloc taillé dans la pierre du pays, le poteau planté dedans, un collier de fer au ras de la pierre
    import briques as BR
    C = BR.cinq(pays)[1]; Y, X = grille(a); q = np.zeros_like(a); m = rect(q, cx-9, p-4, cx+9, p+3) & ~((np.abs(X-cx) == 9) & (Y == p-4)); mets(q, m, C, np.where(X-cx > 3, 4, 3)); f = rect(q, cx-10, p+4, cx+10, p+10); mets(q, f, C, np.where(Y == p+4, 3, np.where((X-cx+Y*3) % 17 < 4, 1, 2))); q[f & (X > cx+7) & (Y > p+4), :3] = rgb(C)[3]; q[p+4:p+6, cx-10, :3] = q[p+9:p+11, cx+10, :3] = 0; o = rect(q, cx-9, p-1, cx-5, p+2) | rect(q, cx-5, p+1, cx+3, p+2); q[o, :3] = rgb(C)[2]
    z = q[..., 3] == 255; w = z & ~((np.abs(X-cx) <= 4) & (Y <= p)); a[w] = q[w]; mets(a, rect(a, cx-4, p-4, cx+4, p-1), FER, np.where(Y == p-4, 4, np.where(X > cx+2, 3, np.where(X < cx-2, 1, 2)))); a[p-3, cx, :3] = rgb(FER)[5]
    sol(a, ell(a, cx-6, p+9, 14, 3)); return fini(a, cx, p+8)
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
COUVERTURES = dict(rouge=(gam('3a100c 641c14 8c2e20 b04a34 d07858'), gam('6a4a1c 9a7430 c49c4c e0c070 f6e4a8')), verte=(gam('14281a 24442a 38603a 55804e 80a670'), gam('6a5c30 988850 c4b478 e0d49c f4eccc')), grise=(gam('22262e 383e4a 545c6c 78828e a0a8b2'), gam('5a2018 86342a b0503c d07c60 eaa88c')))
def coins(a, cx, y0, l):
    """les bouts sciés des deux rondins, leur écorce, et la corde qui tient la traverse de tête"""
    r = random.Random(l); peint = lambda: (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0)
    for s in (-1, 1):
        x = cx+s*11; m = ell(a, x, y0-3.5, 3.3, 3.3) & peint(); a[m, :3] = rgb(FRAIS)[1]; a[ell(a, x+.6, y0-4, 1.7, 1.7) & m, :3] = rgb(FRAIS)[2]; a[y0-3, x, :3] = rgb(FRAIS)[0]
        for k, v in enumerate(range(y0-l+4, y0-10, 5)):      # le fil de l'écorce
            u = cx+s*(12+(1, 2, 1)[k % 3]); n = r.randint(3, 6); q = np.zeros(m.shape, bool); q[v:min(v+n, y0-8), u] = 1; q &= peint() & (a[..., 0]-a[..., 2] > 24); a[q, :3] = rgb(BOIS)[(1, 3, 1)[k % 3]]
        q = rect(a, *((cx-15, y0-l-6, cx-11) if s < 0 else (cx+11, y0-l-6, cx+15)), y0-l+1) & peint() & (a[..., 0]-a[..., 2] > 24); Y, X = grille(a); d = (X*s+Y*2) % 6; a[q, :3] = rgb(CORDE)[np.where(d < 2, 3, np.where(d < 4, 2, 1))][q]      # la corde, ses tours en biais
@functools.lru_cache(None)
def couchette(couv='rouge', l=36, roule=True):
    """un lit de camp, bas, comme les lits des maisons : deux rondins, deux traverses liées à la corde, une paillasse de toile, un oreiller, une couverture tissée"""
    a = vide(60, 80); cx, y0 = 30, 68; T, A_ = COUVERTURES[couv]; g, m, o, c = groupe(), groupe(), groupe(), groupe(); B = BOIS
    L = [M.rondin(-13.5, 13.5, -l-1, 6.4, 2.6, B, 'bois', g=g), M.pave(-10.5, 10.5, -l, -2, 2, 5.4, M.TOILE, 'uni', g=m, dt=1)]+[M.buche(s*11.6, 3.4, 3.2, -l-3, 0, B, g=groupe()) for s in (-1, 1)]
    L += [M.taille([(1, 0, .3, 8+9*.3), (-1, 0, .3, 8+9*.3), (0, 1, .4, -l+10+9*.4), (0, -1, .4, l-1+9*.4), (0, 0, 1, 9.4), (0, 0, -1, -5)], M.MOUSSE, 'uni', o, dt=0), M.pave(-10.6, 10.6, -l+15, -2.6, 5, 8.4, T, 'uni', g=c), M.pave(-10.8, 10.8, -l+12, -l+16.4, 5, 9.2, M.MOUSSE, 'uni', g=c, dt=-1)]
    i, ox, oy = rends(L, 60, 80, bas=10); colle(a, i, cx-ox, y0-oy); colle(a, M.couverture(22, l-18, T, A_, l), cx-11, y0-l+8); coins(a, cx, y0, l); sol(a, rect(a, cx-18, y0-l+3, cx+11, y0+1)); return fini(a, cx, y0)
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
def sigle(a, x, y, pays, T=None):
    """la tête du royaume (celle de sa bannière), brodée d'or ; ou, avec les tons d'une pierre, gravée dedans (x, y : son milieu, son haut)"""
    import fort as FO
    G = FO.TETE[pays].strip('\n').split('\n'); n = len(G[0]); O = [c[:3] for c in gam('7a4a10 b87a1c e0a838 f8d070')]
    for j, g in enumerate(G):
        for i in range(1-n, n):
            q = g[n-1-abs(i)]; jour = i > 0
            if q == '.': continue
            c = {'D': O[2+jour] if j < 9 else O[1+jour], 'I': O[0], 'W': (255, 244, 214) if jour else (232, 210, 160), 'E': (44, 26, 14), 'N': (44, 26, 14), 'K': (26, 24, 38)}[q] if T is None else T[{'D': 1, 'I': 0, 'W': 4, 'E': 0, 'N': 0, 'K': 0}[q]][:3]
            a[y+j, x+i, :3] = c; a[y+j, x+i, 3] = 255
    return len(G), 2*n-1
FEUILLE = gam('12301a 24542a 3e8038 74b04c'); FLEURS = (gam('6a1010 b02018 e2402c'), gam('1c2c7a 3458c0 7ea0f4'), gam('a8a088 e8e2cc fffdf0'))
BOUQUET = ('....kkk.kkk...', '..kkRRkkWWkk..', '.kWkRrRkWwkBk.', 'kWWWkrkGkkBBBk', 'kWwWkkGGgkBbBk', '.kkkGRRGGkkbk.', '..kGRRrRGgGkk.', '..kkgRrGGGgk..', '...kGgGGggk...', '....kkCCkk....', '....kcCCck....', '....kGgGgk....', '...kGgkGkgk...', '...kkk.k.kk...')
TONS_B = dict(R=gam('e2402c')[0], r=gam('a01818')[0], W=gam('fffdf0')[0], w=gam('d8c468')[0], B=gam('5a7ee0')[0], b=gam('2c44a0')[0], G=FEUILLE[2], g=FEUILLE[1], C=gam('f0dcac')[0], c=gam('b09054')[0])      # un bouquet des champs, lié
def fleurette(a, x, y, T):
    """une petite fleur piquée : cinq pixels, son cœur, une ombre dessous"""
    for i, j, k in ((0, 0, 0), (-1, 0, 1), (1, 0, 2), (0, -1, 2), (0, 1, 1)): a[y+j, x+i] = (*T[k][:3], 255)
    return a
def couronne(a, x, y, r=5):
    """une couronne de feuillage tressé, piquée de fleurs"""
    Y, X = grille(a); d = np.hypot(X-x, (Y-y)*1.05); t = np.arctan2(Y-y, X-x); m = (d <= r+.5) & (d >= r-2.7); mets(a, m, FEUILLE, np.where((X-x)-(Y-y) > 3, 3, np.where((X-x)-(Y-y) < -4, 1, 2))-(np.sin(t*11+d) > .55))
    for k, (q, T) in enumerate(((-2.5, 0), (-1.2, 2), (.2, 0), (1.5, 1), (2.6, 2))): fleurette(a, round(x+math.cos(q)*(r-1.2)), round(y+math.sin(q)*(r-1.2)), FLEURS[T])
    return a
@functools.lru_cache(None)
def tombe(stade=1, pays='plaines', var=0):
    """rien qu'on ait creusé : une croix du bois des poteaux, calée par les pierres du coin, une couronne au bras (0) ; ou une stèle taillée, la tête du royaume gravée dessus, un bouquet lié posé devant (1)"""
    import monde as MD, rochers as RO
    a = vide(60, 70); cx, y0 = 30, 58; Y, X = grille(a); P = RO.ROC
    if var == 0:
        piece(a, CO.poteau(40, 7), cx, y0-4, True); m = rect(a, cx-12, y0-35, cx+12, y0-30); mets(a, m, BOIS, np.where(Y == y0-35, 4, np.where(Y == y0-30, 1, np.where((X*3+Y*5) % 17 < 2, 2, 3)))); a[y0-33, cx-10:cx-6, :3] = a[y0-32, cx+6:cx+10, :3] = rgb(BOIS)[1]; a[y0-34:y0-30, cx-12, :3] = rgb(FRAIS)[0]; a[y0-34:y0-30, cx+12, :3] = rgb(FRAIS)[2]
        for t in range(-4, 5):      # la corde, en croix sur les deux bois
            for s in (-1, 1): a[y0-33+t, cx+s*t-1:cx+s*t+2, :3] = rgb(CORDE)[[1, 3, 2]]
        couronne(a, cx-7, y0-25, 6)
        for x, y, l, h, g in ((8, -1, 16, 9, 6), (-5, 1, 22, 9, 4)): piece(a, MD.amas(l, h, g), cx+x, y0+y, True)
        sol(a, ell(a, cx-5, y0-3, 17, 5))
    else:
        l_ = 13 if pays in ('hors', 'guilde') else 11; d = np.abs(X-cx); face = (d <= l_) & (Y <= y0-7) & (Y >= y0-36-(l_ > 11)*2+np.round((d/l_)**2.4*7)); cote_ = np.roll(face, -3, 1) & ~face; mets(a, face | cote_, P, 1); k = np.where((X-cx)-(Y-(y0-24))*.5 > 9, 4, np.where((X-cx)-(Y-(y0-24))*.5 > -8, 3, 2)); a[face, :3] = rgb(P)[np.clip(k, 0, 4)][face]; a[cote_ & (np.roll(face, -1, 1)), :3] = rgb(P)[0]
        b = face & ~(np.roll(face, 2, 1) & np.roll(face, -2, 1) & np.roll(face, 2, 0) & np.roll(face, -2, 0)); f = b & ~(face & ~(np.roll(face, 1, 1) & np.roll(face, -1, 1) & np.roll(face, 1, 0) & np.roll(face, -1, 0))); a[b & ~f, :3] = rgb(P)[4]; a[f, :3] = rgb(P)[1]      # l'arête au jour, le filet gravé
        h, w = sigle(a, cx, y0-34, 'guilde', (P[1], P[0], P[2], P[3], P[1])) if l_ > 11 else sigle(a, cx+1, y0-31, pays, P)      # l'abeille est plus large : ses ailes aussi sont en creux
        for u, v, l in ((-4, -14, 9), (-3, -11, 7))[l_ > 11:]: a[y0+v, cx+u+1:cx+u+l+1, :3] = rgb(P)[1]; a[y0+v+1, cx+u+2:cx+u+l+1, :3] = rgb(P)[4]
        m = rect(a, cx-15, y0-8, cx+14, y0-1); mets(a, m, P, np.where(Y < y0-5, np.where(X > cx+2, 4, 3), np.where(X > cx+7, 2, 1))); a[y0-3, cx-9:cx-3, :3] = a[y0-2, cx+2:cx+6, :3] = rgb(P)[0]      # le socle
        lettres(a, cx-8, y0+1, BOUQUET, TONS_B); sol(a, rect(a, cx-19, y0-6, cx+10, y0+1))
    return fini(a, cx, y0)
# ─── le chantier ───
def ligature(a, x, y, l=4, h=5):
    """une corde serrée autour d'une perche : des tours en biais, un peu inégaux, un bout qui pend"""
    Y, X = grille(a); d = (Y-y)+np.floor((X-x)/3.).astype(int); t = (d+30) % 3; m = (np.abs(X-x) <= l-(t == 0)) & (np.abs(Y-y) <= h); mets(a, m, CORDE, np.where(t == 0, 0, np.where(t == 1, 3, 2))+np.where(X > x+l//2, (t == 1)*1, 0)-np.where(X < x-l//2, (t > 0)*1, 0))
    for j in range(5): u = x+l-2+(j > 2); a[y+h+1+j, u] = (*CORDE[3 if j < 2 else 2][:3], 255); [a.__setitem__((y+h+1+j, w), (0, 0, 0, 255)) for w in (u-1, u+1)]
    a[y+h+6, x+l-1] = (0, 0, 0, 255); return a
@functools.lru_cache(None)
def chantier(stade=2, pays='plaines', var=0):
    """l'échafaudage qu'on monte contre un mur : des perches de bois brut liées à la corde, deux planchers, une échelle, une poulie et son panier ; à côté, ce qui sert : le tonneau d'eau, les planches, les pierres taillées"""
    a = vide(260, 140); cx, y0 = 96, 118; Y, X = grille(a); XS = (-44, -15, 15, 44)
    perche = lambda x, h, y, T=CO.ECORCE: trace(a, [((x, y, 2.4), (x-.5, y-h*.5, 2.2), (x+.3, y-h, 2))], T, x, y)
    def plancher(y, d):      # trois planches vues d'en haut, inégales, et la tranche de celle de devant
        for j in range(3): planche(a, cx-51+(j*5 % 7), y-d+j*4, cx+50-(j*3 % 5), y-d+j*4+2, g=j+y, ton=(2, 3, 2)[j], trait=True)
        planche(a, cx-50, y-d+12, cx+49, y-d+13, g=9, ton=1)
    def noeud(x, y): ligature(a, x, y)
    for x in XS: trace(a, [((cx+x+4, y0-16, 1.8), (cx+x+4, y0-40, 1.8), (cx+x+4, y0-84, 1.6))], [CO.ECORCE[0], CO.ECORCE[0], CO.ECORCE[1], CO.ECORCE[2]], cx+x, y0-10)      # les perches du fond, à l'ombre
    for z in (36, 66): plancher(y0-z+4, 12)
    trace(a, [((cx+42, y0-38, 1.8), (cx+16, y0-62, 1.8))], CO.ECORCE, cx+30, y0-10)
    for x in XS: perche(cx+x, 82+(x % 5), y0)
    for z in (31, 61):
        trace(a, [((cx-52, y0-z, 1.9), (cx, y0-z+.6, 1.9), (cx+52, y0-z, 1.8))], CO.ECORCE, cx, y0-10)
        for x in XS: noeud(cx+x, y0-z)
    ex = cx-34; pen = lambda z: z*.13      # l'échelle : deux perches appuyées, penchées, qui se rapprochent en haut ; des barreaux de branche, liés, jamais tout à fait droits
    Z_ = (5, 12, 19, 25, 32, 39, 45)
    for k, z in enumerate(Z_):
        w = 8.6-z*.06; u = ex+pen(z); q = (.6, -.5, 0, .8, -.7, .3, 0)[k]; trace(a, [((u-w-1.4, y0-z+q, 1.2), (u, y0-z, 1.4), (u+w+1.4, y0-z-q, 1.1))], [BOIS[1], BOIS[2], BOIS[3], BOIS[4]], round(u), y0-z)
    for s, f in ((-1, .8), (1, -.6)): trace(a, [((ex+s*8.6, y0+1, 2.1), (ex+s*7.2+pen(26)+f, y0-26, 1.9), (ex+s*5.6+pen(53), y0-53, 1.6))], CO.ECORCE, ex, y0-20)
    for z in Z_:
        for s in (-1, 1): u = round(ex+pen(z)+s*(8.6-z*.057)); q = rect(a, u-1, y0-z-1, u+1, y0-z+1); a[q, :3] = rgb(CORDE)[np.where((X+Y) % 3 == 0, 1, np.where(X > u, 3, 2))][q]
    px = cx+30; planche(a, px-14, y0-84, px+31, y0-81, g=2, T=BOIS, ton=3); mets(a, ell(a, px+27, y0-78, 3.4, 3.4), FER, np.where(X > px+27, 4, 3)); a[y0-78, px+27, :3] = 0      # la poulie
    for y in range(y0-75, y0-25): a[y, px+29:px+32] = (0, 0, 0, 255); a[y, px+30, :3] = rgb(CORDE)[3 if y % 2 else 2]
    lettres(a, px+30, y0-10, ('.....kEk.....', '....kkEkk....', '...kMSSMk....', '....kkkSk....', '.....kSMk....', '.....kMk.....', '....kkEkk....', '...kEDkDEk...', '..kEkk.kkDk..', '.kEk.....kDk.', '.kkkkkkkkkkk.', 'kEDEEDEEDEECk', 'kkkkkkkkkkkkk', '.kEDCEDCEDCk.', '.kCDECDECDBk.', '.kEDCEDCEDBk.', '..kDECDECBk..', '...kkkkkkk...'), {**T_('BCDE', gam('6a4416 94682c c0924c e4bc74')), 'M': FER[2], 'S': FER[4]})      # le crochet de fer, l'anse et son panier tressé
    bx = cx+86      # le tas de pierres : posées, pas alignées
    for x, y, w, h in ((-22, 0, 18, 12), (-3, 0, 14, 12), (12, 0, 19, 11), (-17, -13, 15, 10), (-1, -13, 20, 11), (-12, -24, 17, 10), (36, 5, 13, 9)): pose_pierre(a, bx+x, y0+2+y, w, h, g=x+40)      # serrées, de tailles différentes, une encore par terre
    L = CO.vide(); T = M.tonneau(-62, 30); i, ox, oy = rends(T, 230, 140, bas=60); colle(a, i, cx-ox-22, y0-oy-28); i, ox, oy = rends([dict(q) for q in M.planches(64, 24, 5, 40)], 230, 140, bas=60); colle(a, i, cx-ox+22, y0-oy-56)
    sol(a, rect(a, cx-58, y0-6, cx+44, y0+2)); sol(a, rect(a, bx-29, y0-6, bx+46, y0+7)); return fini(a, cx, y0)
# ─── l'épave ───
LAVE = gam('241f1c 453c34 6a5d4c 8e7e64 b4a484'); ROUX_ = gam('2a1a12 4a3020 6c4a30 8e6844 b08a60')
def eclat(a, x, y, l, an, w, g, sable):
    """un bout de bordage cassé : ses deux bouts en échardes, deux trous de clou, un coin sous le sable"""
    Y, X = grille(a); r = random.Random(g*9+3); p = (X-x)*math.cos(an)+(Y-y)*math.sin(an); q = -(X-x)*math.sin(an)+(Y-y)*math.cos(an); T = ROUX_ if g == 1 else LAVE
    dt = [r.choice((0, 1, 2, 4, 6)) for _ in range(12)]; dg = [r.choice((0, 1, 3, 5)) for _ in range(12)]; b = np.clip(np.floor(q+w/2+2), 0, 11).astype(int); m = (np.abs(q) <= w/2) & (p < l/2-np.array(dt)[b]) & (p > -l/2+np.array(dg)[b]); s = m & (p < -l*.3+1.2*np.sin(q*1.7+g)); m = m & ~s
    k = np.where(q < -w/2+1.2, 4, np.where(q > w/2-1.2, 1, np.where((np.floor(p*.35+g).astype(int)+b) % 3 == 0, 2, 3))); mets(a, m, T, k)
    for c in (-l*.22, l*.2):
        if l > 15: z = m & (np.abs(p-c) < .8) & (np.abs(q) < .8); a[z, :3] = (24, 18, 16)
    d = autour(m, 2) & ~m & (p < -l*.22) & (q > -w/2-1.4) & (q < w/2+2.4); a[d, :3] = sable[(Y+30) % 256, (X+11) % 256][d]; a[d, 3] = 255; h = d & ~np.roll(d, 1, 0); a[h, :3] = np.minimum(255, a[h, :3]*1.12+6).astype(int)      # au bout enfoui, pas de trait : le sable monte dessus
    return a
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
    # le sable qui monte
    enfoui = (v > 1) & (u > 24) & (u < 90); a[enfoui & (v < 7)] = 0; d = -3-4*np.exp(-((u+20)/16.)**2)-6*np.exp(-((u-38)/13.)**2)-3*np.exp(-((u-70)/9.)**2)-5*np.exp(-((u+44)/9.)**2)+np.sin(u*.5)*.8; m = (v >= d) & (v <= 7-(np.abs(u-8)/78.)**4*9) & (np.abs(u-8) < 80) & ~((v >= 7) & (u > 42)); a[m, :3] = sable[(Y+30) % 256, (X+11) % 256][m]; a[m, 3] = 255; c = m & (v < d+1.2); a[c, :3] = np.minimum(255, a[c, :3]*1.12+6).astype(int); c = m & (v > d+1.2) & (v < d+2.4) & (u % 7 < 4); a[c, :3] = (a[c, :3]*.9).astype(int)
    # les bordages arrachés : cassés net, éparpillés, à moitié pris dans le sable
    for x, y, l, an, w, g in ((44, 7, 34, -.07, 5, 0), (86, 3, 22, .32, 5, 1), (70, 14, 17, -.42, 4, 2), (-34, 10, 24, .1, 4, 3), (12, 12, 10, .5, 3, 4)): eclat(a, cx+x, y0+y, l, an, w, g, sable)
    sol(a, ell(a, cx-48, y0-2, 27, 7)); return fini(a, cx, y0)
# ─── les trésors cachés : `tresors.py` ───
OEUF = ('..kkk..', '.kDEEk.', '.kEWEk.', 'kDEWEDk', 'kDDEEDk', 'kCDDDCk', '.kBCBk.', '..kkk..')
def oeufs(a, x, y, L): [lettres(a, x+u, y+v, OEUF, {**T_('BCDE', OR_, 1), 'W': OR_[4]}) for u, v in L]; return a
def butin(stade=1, pays='hors', var=0):
    """stade 1 : fermé ; stade 2 : ouvert. var : lequel (l'ordre de `tresors.TOUS`)"""
    import tresors as TR
    return list(TR.TOUS.values())[var % len(TR.TOUS)](max(0, stade-1))
def dans(im, q, x, y): im.alpha_composite(q[0], (int(x-q[1]), int(y-q[2]))) if x >= q[1] and y >= q[2] else im.alpha_composite(q[0].crop((max(0, int(q[1]-x)), max(0, int(q[2]-y)), *q[0].size)), (max(0, int(x-q[1])), max(0, int(y-q[2])))); return im
def pose_en(S, q, x, y): S.peint(lambda im, _: dans(im, q, x, y), y)      # la même pièce, dans une salle
PIECES = dict(etal=etal, puits=puits, reverbere=reverbere, brasero=brasero, abri=abri, tombe=tombe, chantier=chantier, epave=epave, butin=butin)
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
if __name__ == '__main__':
    v = sys.argv[1:]; L = []
    for n in v[1:] or PIECES: n, *p = n.split(':'); L.append(functools.partial(dict(PIECES, couchette=couchette)[n], *([int(p[0])] if p else []), *p[1:2], *map(int, p[2:3])))
    planche_(L).convert('RGB').save(v[0])
