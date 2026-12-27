"""Le blé : une grosse motte. Des petits coups de faux tous pareils, elle plie et se redresse ; et d'un coup, boum, tous les brins sautent et tombent par terre, chacun à son tour, dans tous les sens (le rythme demandé par l'utilisateur).
Chaque brin est une courbe en volume avec son épi : on la recalcule à chaque pose, on ne tourne jamais une image. Repousse en trois images : chaume, vert, mûr. Pas de vent : ce sera pour « rendre le monde vivant ».
La vie du champ, sans contour noir parce qu'on marche dedans : du blé clairsemé, des fleurs des moissons, des touffes, de la paille. Ce qui a un contour noir est un objet.
Comme pour la hache : le corps est une image qui existe déjà, déplacée de quelques pixels ; ici il tourne avec la faux, par ses vues déjà dessinées.
La version où la motte se nouait en gerbe : art/archives/moisson-gerbe.gif (le code : commit 7eb9edd).
python3 moisson.py -> moisson.gif ; `cycle` -> moisson.png"""
from base import art_
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, outils as O, rochers as R_
from arbres import N, gam, hx
MUR = gam('6a3a10 a8681c dca02c f6cc50 fff0a8'); JEUNE = gam('1c4416 33701f 5a9a2c 8cc440 c8e878')
COUPE = 3      # où passe la lame
# l'allure : pied (demi-largeur), ouverture en degrés, retombée de l'épi, longueur et demi-largeur de l'épi, et les brins : (place de gauche à droite, rang : fond -1 à devant 1, longueur de la tige)
def eventail(n, L, bord, g, d): r = random.Random(g); return [((2*k+1)/n-1+r.uniform(-.06, .06), d, round(L-bord*abs((2*k+1)/n-1)**1.7+r.uniform(-1.2, 1.2))) for k in range(n)]
ALLURES = [dict(pied=8, ouvre=26, tombe=30, epi=9, w=1.75, brins=eventail(6, 19, 6, a, -1)+eventail(7, 14, 5, b, 0)+eventail(6, 9, 3, c, 1)) for a, b, c in ((1, 2, 3), (21, 8, 13), (34, 27, 5))]      # trois mottes un peu différentes
def courbe(M, s, d, L, plie, epi):
    """les points d'un brin debout, du pied à la pointe de l'épi, un par pixel : (x, y écran)"""
    x, z = s*M['pied'], 0.; P = []
    for i in range(L+epi+1):
        P.append((x, d*3.5*(1-s*s*.5)-z)); a = math.radians(angle(M, s, i, L, epi)+plie*min(1.4, i/L)**1.3*(1.1-.2*d)); x += math.sin(a); z += math.cos(a)
    return P
def angle(M, s, i, L, epi): u = i/L; return s*M['ouvre']*min(1, .15+.85*u*u)+((s*.8+(.2 if s > 0 else -.2))*M['tombe']*(i-L*.8)/epi if i > L*.8 else 0)
def epi_(S, C, T, w, feuille=False):
    """un épi le long de sa courbe : des grains en quinconce, le côté de la lumière plus clair, un trait sombre autour"""
    G = {}; n = len(C)-1; X = [p[0] for p in C]; Y = [p[1] for p in C]
    for i in range(math.floor(min(X))-4, math.ceil(max(X))+5):
        for j in range(math.floor(min(Y))-4, math.ceil(max(Y))+5):
            k = min(range(n+1), key=lambda k: (i-X[k])**2+(j-Y[k])**2); a, b = max(0, k-1), min(n, k+1); ux, uy = X[b]-X[a], Y[b]-Y[a]; l = math.hypot(ux, uy) or 1; v = ((i-X[k])*-uy+(j-Y[k])*ux)/l; h = ((i-X[k])*ux+(j-Y[k])*uy)/l; u = k+h
            if abs(h) > .75 or abs(v) > w*min(1, .55+u*.35, .3+(n-u)*.36): continue
            nx, ny = -uy/l, ux/l; c = v*(1 if nx-ny > 0 else -1); q = (u-abs(v)*.8+(1.5 if v > 0 else 0)) % 3
            G[i, j] = (3 if c > -.3 else 2) if feuille and u < n*.75 else 4 if feuille else (4 if q >= 1.9 else 3) if c > .1 else 1 if q < 1.1 else 2
    for x, y in G:
        for v in A.voisins((x, y)):
            if v not in G and v in S: S[v] = T[0]
    for p_, c in G.items(): S[p_] = T[c]
def volume(S, T, x0, y0, rx, ry):
    """la motte est une boule : l'éclat en haut à droite, l'ombre en bas à gauche ; chaque ton descend d'un cran, puis de deux"""
    for (x, y), c in list(S.items()):
        l = .55*(x-x0)/rx-.83*(y-y0)/ry; k = T.index(c) if c in T else None
        if k is None or l > .3: continue
        S[x, y] = T[min(k, 3) if l > -.05 else {4: 3, 3: 2, 2: 2, 1: 1, 0: 0}[k] if l > -.5 else max(0, min(k, 3)-1)]
def trait(S, P, tons):
    for k, (x, y) in enumerate(P): S[round(x), round(y)] = tons[min(len(tons)-1, k*len(tons)//len(P))]
PIED = [(-7, 0, -5, 7), (7, 0, 5, 8), (-5, 2, -5, 4), (6, 2, 5, 5), (-2, 3, -3, 6), (2, 4, 3, 5), (0, 3, -1, 8), (4, 3, 1, 7), (-5, 3, -1, 6)]
def pied(S, T, n=9):
    """les feuilles du bas : de petites pointes qui s'ouvrent"""
    for x, y, dx, h in PIED[:n]:
        G = {}
        for k in range(h+1): u = k/h; X = round(x+dx*u**1.5); G[X, y-k] = T[1 if u < .35 else 2 if u < .8 else 3]; (u < .5) and G.setdefault((X-1, y-k), T[1]); (u < .3) and G.setdefault((X+1, y-k), T[2])
        for p in G:
            for v in A.voisins(p):
                if v not in G and v in S: S[v] = T[0]
        S.update(G)
@functools.lru_cache(None)
def motte(etat='mûr', plie=0., g=0):
    """les pixels de la motte debout, comptés depuis son pied. plie : en degrés"""
    M = ALLURES[g]; S = {}; mur = etat == 'mûr'; T = MUR if mur else JEUNE; E = M['epi']
    R = [(s*(1 if mur else .8), d, max(3, round(L*(1 if mur else .38)))) for s, d, L in M['brins']]; C = [courbe(M, s, d, L, plie, E) for s, d, L in R]
    for rang_ in (-1, 0, 1):
        K = sorted((k for k in range(len(R)) if R[k][1] == rang_), key=lambda k: R[k][0]); m = Image.new('1', (160, 160)); q = ImageDraw.Draw(m)
        for a, b in zip(K, K[1:]): q.polygon([(x+80, y+100) for x, y in C[a][:round(R[a][2]*.9)]+C[b][:round(R[b][2]*.9)][::-1]], fill=1)
        w = m.load()
        for x in range(160):
            for y in range(160):
                if w[x, y] and (rang_ < 1 or (x-80, y-100) not in S): S[x-80, y-100] = T[0]
        for k in K: s, d, L = R[k]; trait(S, C[k][:L+1], ([T[0], T[1]], [T[1], T[1], T[2]], [T[1], T[2], T[3 if s > -.3 else 2]])[d+1])
        for k in sorted(K, key=lambda k: -abs(R[k][0])): epi_(S, C[k][R[k][2]:], T, M['w'] if mur else 1.2, not mur)      # les bords d'abord, le milieu par-dessus
    pied(S, T); X = [x for x, y in S]; Y = [y for x, y in S]; volume(S, T, (min(X)+max(X))/2, (min(Y)+max(Y))/2, (max(X)-min(X))/2, (max(Y)-min(Y))/2)
    return S
TOMBE = 24      # en combien d'images tout est par terre
@functools.lru_cache(None)
def tombee(e, s, g=0):
    """la motte coupée, e images après : chaque brin saute, bascule du côté s et se pose à plat, les plus loin de la lame d'abord"""
    M = ALLURES[g]; E = M['epi']; T = MUR; S = {}; r = random.Random(g+5); B_ = []
    for a, d, L in M['brins']: B_.append((d, a, L, round(2.2*(1-a*s))+r.randint(0, 2), d*17+r.uniform(-20, 20)+(r.choice((-28, 28)) if r.random() < .25 else 0), r.uniform(-4, 13), r.uniform(8, 14), r.uniform(-8, 8)))
    for n, (d, a, L, attend, az, loin, haut, courbure) in enumerate(sorted(B_, key=lambda b: (b[0], -b[1]*s))):
        t = max(0, e-attend-2); u_ = min(1, e/9); q = min(1, t/11); f = q**1.7; rebond = 9*math.sin(math.pi*(t-11)/5) if 11 < t < 16 else 0; p = min(1, t/11); saut = haut*4*u_*(1-u_); ca, sa = math.cos(math.radians(az)), math.sin(math.radians(az))
        x, y, z = a*M['pied']+s*(7+loin)*p, d*3.5*(1-a*a*.5)+3*p, COUPE*(1-p)+saut+n*.16*p; C = []
        for i in range(COUPE, L+E+1):
            C.append((x, y-z)); an = math.radians(min(92, max(-92, (angle(M, a, i, L, E)+s*24*min(1.4, i/L)**1.3)*(1-f)+s*(90*f-rebond)+s*courbure*(i/L-.5)*f))); x += math.sin(an)*(1+(ca-1)*f); y += abs(math.sin(an))*sa*f*.85; z = max(z+math.cos(an), n*.16*p)
        k = L-COUPE; G = {}; trait(G, C[:k+1], [T[1], T[2]] if d < 0 else [T[2], T[3], T[2]] if n % 2 else [T[2], T[2], T[1]])
        for q_ in list(G):
            for v in A.voisins(q_):
                if v not in G and v in S: S[v] = T[0]
        S.update(G); epi_(S, C[k:], T, M['w']); S[round(C[0][0]), round(C[0][1])] = T[4]
    if e < 7: X = [x for x, y in S]; Y = [y for x, y in S]; volume(S, T, (min(X)+max(X))/2, (min(Y)+max(Y))/2, (max(X)-min(X))/2, (max(Y)-min(Y))/2)
    return S
def chaume(im, x, y):
    """ce qui reste : quelques bouts de tiges coupés net ; on marche dessus, donc pas de contour noir"""
    px = im.load()
    for i, j, h, d in ((-6, -1, 3, -1), (-2, -3, 4, 0), (3, -2, 3, 0), (7, 0, 4, 1), (-4, 3, 3, 0), (1, 2, 4, 0), (5, 4, 3, 1)):
        px[x+i-1, y+j+1] = px[x+i, y+j+1] = px[x+i+1, y+j+1] = hx('4a2e1c')
        for z in range(h+1): X = x+i+(d if z > 1 else 0); px[X, y+j-z] = MUR[4 if z == h else 2]; px[X-1, y+j-z] = MUR[0 if z < h else 1]
def rang(im, T):
    """des touffes côte à côte, un seul contour pour toutes : [(x, y, pixels)]"""
    px = im.load(); S = {(round(x)+i, round(y)+j): c for x, y, P in T for (i, j), c in P.items()}
    for p in S:
        for v in A.voisins(p):
            if v not in S and 0 <= v[0] < im.width and 0 <= v[1] < im.height: px[v] = N
    for p, c in S.items():
        if 0 <= p[0] < im.width and 0 <= p[1] < im.height: px[p] = c
def champ(w, h, e, g=3):
    """le sol du champ : la façon de la carrière (de petites plaques tassées, un bord usé dans l'herbe), en terre ; e > 0 : l'herbe reste"""
    im = A.herbe(w, h); r = random.Random(g); T = gam('5e3e28 71492e 835a38 a07a50'); C = R_.cellules(g+53, w, h, 15, .42)+R_.cellules(g+54, w, h, 7, .42)*.5; px = np.array(im)
    sol = np.select([e > 0, e > -3, C > .85, C < -1.05], [-1, 0, 2, 0], 1); m = sol >= 0; px[m] = np.array(T)[sol[m]]; im = Image.fromarray(px).copy(); q = im.load()
    for _ in range(w*h//420):
        x, y = r.randrange(4, w-4), r.randrange(4, h-4)
        if e[y, x] < -5: q[x, y] = q[x+1, y] = T[r.choice((2, 3, 3))]; q[x, y+1] = q[x+1, y+1] = T[0]
    return im
# ─── la vie du champ : rien de tout ça ne se récolte, on marche dedans, donc pas de contour noir ───
PALE = gam('6a4a1c 94702a c09a40 e0c468'); VERTS = gam('1f4a1a 2f6a22 4a8a2e 74aa42'); FLEURS = {'coquelicot': gam('8e1410 d42a1c f4664a 240a0c'), 'bleuet': gam('2a3490 4468dc 8cacff 1c2060')}
def clair(im, x, y, g):
    """du blé clairsemé : deux à quatre brins maigres, trop peu pour la faux"""
    r = random.Random(g); px = im.load(); vert = r.random() < .1
    for k in range(r.randint(2, 4)):
        X, Y, h, d = x+k*3+r.randint(-1, 1), y+r.randint(-1, 2), r.randint(6, 10), r.choice((-1, 0, 1)); T = PALE if not vert else VERTS[1:]+[PALE[3]]
        for z in range(h): px[X+(d if z > h*.6 else 0), Y-z] = T[0 if z < 2 else 1]
        a = X+d; b = Y-h
        for i, j, c in ((0, 0, 2), (0, -1, 2), (0, -2, 3), (0, -3, 3), (1, 0, 1), (1, -1, 3), (1, -2, 2), (-1, -1, 1)): px[a+i, b+j] = T[c]
def touffe(im, x, y, g, T=VERTS):
    """une touffe d'herbe basse"""
    r = random.Random(g); px = im.load()
    for k in range(r.randint(3, 5)):
        X = x+k*2-3; h = r.randint(2, 5); d = -1 if k < 2 else 1 if k > 2 else 0
        for z in range(h+1): px[X+(d if z > h/2 else 0), y-z] = T[0 if z == 0 else 3 if z == h else 1+(k % 2)]
def fleur(im, x, y, sorte, g):
    """une fleur des moissons, sur sa tige"""
    r = random.Random(g); px = im.load(); h = r.randint(4, 8); C = FLEURS[sorte]
    for z in range(h): px[x, y-z] = VERTS[1 if z < 2 else 2]
    px[x-1, y-1] = VERTS[2]; px[x+1, y-2] = VERTS[3]; b = y-h
    D_ = {'coquelicot': ((-1, 0, 0), (0, 0, 0), (1, 0, 1), (-2, -1, 0), (-1, -1, 1), (0, -1, 3), (1, -1, 1), (2, -1, 2), (-1, -2, 1), (0, -2, 1), (1, -2, 2)), 'bleuet': ((0, 0, 0), (-1, -1, 1), (0, -1, 3), (1, -1, 2), (0, -2, 1), (-1, -3, 1), (1, -3, 2))}[sorte]
    for i, j, c in D_: px[x+i, b+j] = C[c]
def paille(im, x, y, g):
    r = random.Random(g); px = im.load(); d = r.choice((-1, 0, 1))
    for i in range(r.randint(3, 5)): px[x+i, y+(d if i > 1 else 0)] = PALE[2]; px[x+i, y+1+(d if i > 1 else 0)] = hx('4e3220')
def vie(w, h, e, mottes, chemin, g=1):
    """ce qui pousse entre les mottes : [(y du pied, dessin)]. mottes : à éviter ; chemin(x, y) : là où on marche, seulement de la paille"""
    r = random.Random(g); L = []; B1, B2 = R_.bruit(g+70, w, h, 34), R_.bruit(g+71, w, h, 26); pris = [(x, y, 17, 8) for x, y in mottes]
    def libre(x, y, a, b): return 12 < x < w-14 and 22 < y < h-4 and all(((x-X)/(A_+a))**2+((y-Y)/(B__+b))**2 > 1 for X, Y, A_, B__ in pris)
    def pose(x, y, a, b, f): pris.append((x, y, a, b)); L.append((y, f))
    # le bord : l'herbe mange la terre
    for k in range(1700):
        x, y = r.randrange(8, w-8), r.randrange(10, h-3)
        if -3.5 < e[y, x] < 2.5 and libre(x, y, 2, 1): pose(x, y, 1.5, 1, lambda im, x=x, y=y, k=k: touffe(im, x, y, k, gam('2a621f 327426 3c822c 4c983a')))
    # les fleurs, par familles, surtout au bord et entre les mottes
    for f in range(20):
        x0, y0 = r.randrange(16, w-16), r.randrange(30, h-8); q = e[y0, x0]
        if q > 7 or chemin(x0, y0): continue
        sorte = 'bleuet' if B1[y0, x0] < -.3 else 'coquelicot'
        for k in range(r.randint(2, 4)):
            x, y = x0+r.randint(-9, 9), y0+r.randint(-5, 5)
            if libre(x, y, 3, 2) and not chemin(x, y): pose(x, y, 2, 1.5, lambda im, x=x, y=y, s_=sorte, k=k*7+f: fleur(im, x, y, s_, k))
    # le blé clairsemé, partout sauf là où on marche ; et dans les allées, de la paille
    for j in range(8, h, 5):
        for i in range(8, w, 8):
            x, y = i+r.randint(-3, 3)+(j % 2)*4, j+r.randint(-2, 2)
            if not (0 <= x < w and 0 <= y < h) or e[y, x] > -2 or not libre(x+4, y, 4, 1): continue
            if chemin(x+4, y): r.random() < .3 and pose(x, y, 2.5, .8, lambda im, x=x, y=y, k=i*7+j: paille(im, x, y, k)); continue
            t = r.random()
            if t < .84+.2*B2[y, x]: pose(x+4, y, 3, 1.2, lambda im, x=x, y=y, k=i*31+j: clair(im, x, y, k))
            elif t < .93: pose(x, y, 3, 1, lambda im, x=x, y=y, k=i*7+j: paille(im, x, y, k))
            else: pose(x+3, y, 3, 1.5, lambda im, x=x, y=y, k=i*13+j: touffe(im, x+3, y, k))
    return L
EPOUVANTAIL = (      # . rien, b c d le bois, s S o le sac, n les yeux et la couture, u v w la tunique, d'un bleu passé pour qu'on ne le prenne pas pour quelqu'un, r R la pièce, p P q la paille, l la corde
    '...........pq.Pq..........', '..........qpPpPPq.........', '.........pqPpqPPPq........', '.........osssSSSq.........', '........ossssSSSSp........', '........osnnssnnSS........', '........osnnssnnSS........', '........oosssssSSs........', '........oosnsnsnSs........', '.........oosssnSs.........', '..........llllll..........',
    '.....uuuvvvpqPpvvvvww.....', '.P.uuuvvvvvvpPvvvvvvwww.P.', 'pqPuuvvvvvvvvvvvvvvvwwwPqp', 'qPpuuvvvvvvvvvvvvvvvwwwqpP', '.p.uuuvuuvvvvvvvvvvwwww.q.', '...u.uu.uvvvvvvvvvw.ww.w..', '........uvvvrRRRvvw.......', '........uuvvrrRRvvw.......', '........uuvvrrrRvww.......', '........llllllllllp.......', '........uuvvvvvvvww.......', '........uuuvvvvvvvww......', '.......uuuvvvvvvvvww......', '.......uuuvvvuvvvvvw......', '.......uu.uvvu.vvw.w......', '........u..uv..vw.........', '...........pPq............',
    '............bc............', '............bc............', '............bd............', '............bc............', '............bc............', '............bc............', '...........bbcd...........')
def epouvantail(im, x, y):
    """un vieil habit sur deux bouts de bois, bourré de paille"""
    T = dict(zip('bcd', gam('5a3416 8a5628 a87038')), **dict(zip('osS', gam('8c6c42 b89460 dcbc88'))), **dict(zip('uvw', gam('2e3c50 48607a 6c88a0'))), **dict(zip('rR', gam('8a5a20 c08838'))), **dict(zip('qpP', gam('a8681c dca02c f6cc50'))), n=hx('2a1a14'), l=hx('6a4a22')); H = len(EPOUVANTAIL)
    ombre(im, x, y, 9, 4); rang(im, [(x, y, {(i-13, j-H+2): T[q] for j, l in enumerate(EPOUVANTAIL) for i, q in enumerate(l) if q != '.'})])
def ombre(im, x, y, l, h=5): o = Image.new('RGBA', im.size); ImageDraw.Draw(o).ellipse((x-l, y-h, x+l, y+h), fill=(0, 0, 0, 80)); im.alpha_composite(o)
# ─── le geste : la faux balaie au ras du sol, le corps tourne avec elle ───
# (la vue du corps, son pas, son avancée, où pointe la faux : 90 vers nous, 0 devant lui, moins : derrière le blé, la hauteur des mains)
POSES = {'repos': ('E', None, 0, 50, 9), 'recule': ('SE', None, 0, 58, 9), 'arme': ('SE', 4, -1, 82, 9), 'passe': ('SE', None, 1, 48, 10), 'coupe': ('E', 4, 3, 12, 9), 'suit': ('E', 4, 3, 5, 9), 'tremble': ('E', 4, 2, 9, 9),
         'elan': ('S', 0, -2, 106, 8), 'elan2': ('S', 0, -3, 114, 8), 'fend': ('E', 4, 4, 0, 9), 'fini': ('NE', 0, 4, -8, 9), 'revient': ('E', None, 1, 30, 9)}
MIROIR = {'E': 'O', 'SE': 'SO', 'NE': 'NO', 'S': 'S', 'N': 'N'}
COUP = ['recule', 'arme', 'arme', 'arme', 'passe', 'coupe', 'suit', 'tremble', 'suit', 'revient', 'repos', 'repos', 'repos', 'repos']; DERNIER = ['recule', 'arme', 'elan']+['elan2']*6+['arme', 'passe', 'fend']+['fini']*14+['revient']*3; IMPACT, CHOC = 5, 11; PAS = 26; DEBUT = 6
SOL, MANCHE, BOUT = .65, 16, 7      # la profondeur du sol à l'écran ; le manche de la main avant à la lame, et derrière elle
BOIS, FER = gam('8c5a2c c08c50'), gam('8098b4 c4d4e4 ffffff')
def faux(x, y, s, angle, haut, BOUT=BOUT):
    """la faux en volume, tenue à deux mains : (ses pixels, la main avant, la main arrière). angle : où elle pointe, au sol ; haut : la hauteur de la main avant"""
    a = math.radians(angle); ux, uy = math.cos(a), math.sin(a); d = 5; h = math.sqrt(MANCHE**2-(haut-2)**2); ecran = lambda r, l, z: (x+s*(ux*r+uy*l), y+(uy*r-ux*l)*SOL-z)      # r : vers l'avant ; l : vers où va la lame
    P = lambda k: ecran(d+h*k/MANCHE, 0, haut-(haut-2)*k/MANCHE); G = {}; m = Image.new('1', (120, 120)); q = ImageDraw.Draw(m)
    bord = [(d+h+1-b*b*.03, b) for b in range(-1, 13)]; fil = [(r-3.6*(1-max(0, b)/13)**.6, b) for r, b in bord]; E = lambda L: [(u-x+60, v-y+60) for u, v in (ecran(r, b, 1.5) for r, b in L)]
    q.polygon(E(bord)+E(fil)[::-1], fill=1); w = m.load(); F_ = E(fil)
    for i in range(120):
        for j in range(120):
            if w[i, j]: G[i-60+x, j-60+y] = FER[(lambda e: 2 if e < .8 else 1 if e < 1.9 else 0)(min(math.hypot(i-u, j-v) for u, v in F_))]
    A_, B__ = P(-BOUT), P(MANCHE); raide = abs(B__[1]-A_[1]) > abs(B__[0]-A_[0]); n = 2*(MANCHE+BOUT)
    for k in range(n+1): u, v = A_[0]+(B__[0]-A_[0])*k/n, A_[1]+(B__[1]-A_[1])*k/n; X, Y = round(u), round(v); G[X, Y] = BOIS[0 if raide else 1]; G[(X+1, Y) if raide else (X, Y+1)] = BOIS[1 if raide else 0]
    return G, P(0), P(-BOUT+2)
def lui(im, x, y, s, nom, me, ou, qui=None):
    vue, pas, d, an, h = POSES[nom]; vue = vue if s > 0 else MIROIR[vue]; X = x+s*d; petit = sum(B.TAILLE.manque(qui)) if B.TAILLE and qui else 0; G, m1, m2 = faux(X, y, s, an, h-petit*2//3, BOUT-petit//2); px = im.load(); im.alpha_composite(A.ombre(), (x-9, y-2))
    corps = lambda: im.alpha_composite(B.corps(me, ou, vue, pas, qui=qui), (X-(16 if s > 0 else 15), y-36)); main = O.dessin_main(O.main_de(me, ou, 0, qui))
    if an < 0: rang(im, [(0, 0, G)]); corps(); return      # la faux est passée derrière lui
    corps(); rang(im, [(0, 0, G)]); px = im.load()
    for mx, my in (m2, m1):
        for (i, j), c in main.items(): px[round(mx)+i, round(my)+j] = c
def eclair(im, x, y, s, de, a, fin):
    """le trait clair de la lame au ras du sol, de l'angle de à l'angle a : fin derrière, large devant"""
    px = im.load(); n = 90
    for k in range(n+1):
        c = k/n; an = math.radians(de+(a-de)*c); e = 1+round((2.4 if not fin else 1)*c**1.5)
        for r in range(e): R = 20-r; X, Y = round(x+s*R*math.cos(an)), round(y+R*math.sin(an)*SOL)-1; px[X, Y] = hx('ffffff' if r == 0 and c > .4 else 'c4d4e4')
def brindille(im, x, y, k):
    px = im.load()
    for i, j, c in [(-1, 0, 1), (0, 0, 2), (1, -1, 3)] if k % 2 else [(0, 1, 1), (0, 0, 2), (0, -1, 3), (1, -1, 2)]:
        for v in A.voisins((round(x)+i, round(y)+j)):
            if 0 <= v[0] < im.width and 0 <= v[1] < im.height and px[v][:3] not in [b[:3] for b in MUR]: px[v] = N
        px[round(x)+i, round(y)+j] = MUR[c]
def vole(im, x, y, sol, s, t, n, force, g):
    """des brins de paille : ils sautent, retombent et restent par terre"""
    r = random.Random(g)
    for k in range(n):
        u, v, w = s*r.uniform(-.9, 1.3), r.uniform(-.1, .75), force*r.uniform(.55, 1.1); e = t-k % 3; bas = sol+r.uniform(-1, 1)+v*9
        if e < 0: continue
        fin = (w+math.sqrt(w*w+.6*max(0, bas-y)))/.3; e = min(e, fin); brindille(im, x+u*e, y-w*e+.15*e*e if e < fin else bas, k)

# ─── la motte ───
PLI = (9, 17, 15, 7, -2, -8, -8, -4, 1, 4, 3, 1); ARRET = 2      # comme elle plie après un petit coup ; les images d'arrêt au contact du dernier
def coupe(n): return DEBUT+len(COUP)*(n-1)+CHOC      # l'image du dernier coup, pour n coups
def dessine(im, x, y, P): rang(im, [(x, y, P)])
def etape(im, x, y, s, t, n, qui, g=0):
    """une motte à couper, son pied en (x, y), et celui qui la fauche du côté -s"""
    c = coupe(n); k = t-DEBUT; j = min(k//len(COUP), n-1) if k >= 0 else 0; u = k-j*len(COUP); L = COUP if j < n-1 else DERNIER; nom = L[u] if 0 <= u < len(L) else 'repos'; e = t-c
    if e < ARRET:
        i = [t-(DEBUT+len(COUP)*q+IMPACT) for q in range(n-1)]; i = min([q for q in i if q >= 0], default=99); p = 24 if e >= 0 else PLI[i] if i < len(PLI) else 0
        ombre(im, x, y, 13); lui(im, x-s*PAS, y, s, nom, *qui); dessine(im, x, y, motte('mûr', float(s*p), g))
    else:
        f = e-ARRET; p = min(1, f/12); chaume(im, x, y); ombre(im, x+s*15*p, y+3, 13+round(5*p), 5); lui(im, x-s*PAS, y, s, nom, *qui); dessine(im, x, y, tombee(min(f, TOMBE), s, g))
    for q in range(n-1):
        i = t-(DEBUT+len(COUP)*q+IMPACT); X = x-s*PAS+s*3
        if i in (0, 1): eclair(im, X, y, s, *((74, 14) if i == 0 else (40, 12)), i)
        vole(im, x-s*4, y-8, y+4, s, i, 2, 1.7, q+3)
    vole(im, x, y-10, y+3, s, e-ARRET, 9, 2.6, 77)
    if e in (0, 1): eclair(im, x-s*PAS+s*4, y, s, *((100, 6) if e == 0 else (48, 4)), e)
REPOS, IMAGE = 46, 16      # ce qu'on regarde de la gerbe ; puis chaque image de la repousse
def film(Z=3):
    """un champ des plaines : des mottes par deux et des allées, puisqu'on fauche toujours sur le côté"""
    w, h, m = 320, 204, 150; Xs, Ys = np.meshgrid(np.arange(w), np.arange(h)); e = ((abs(Xs-168)/124)**5+(abs(Ys-124)/64)**5)**.2*70-70+R_.bruit(8, w, h, 30)*13+R_.bruit(9, w, h, 9)*2.5; f = champ(w, h, e); F = []
    ARBRES = [(v, lambda im, x=x, v=v: im.alpha_composite(A.quel('6A'), (max(0, x-A.CX), max(0, v-A.SOL)), (max(0, A.CX-x), max(0, A.SOL-v), 112, 128))) for x, v in ((14, 74), (42, 66), (278, 64), (306, 76))]
    P = {(94, 99): 'mûr', (132, 96): 'jeune', (206, 98): 'mûr', (247, 95): 'mûr', (90, 134): 'mûr', (129, 132): 'mûr', (256, 131): 'mûr', (82, 166): 'chaume', (207, 174): 'jeune', (252, 171): 'mûr'}; G = {(209, 135): (1, 4, ('fermier', 'plaines'), 1), (131, 170): (-1, 5, ('journalier', 'plaines'), 0)}; fin = coupe(5)+REPOS
    EP = (167, 90); chemin = lambda x, y: abs(x-168-4*math.sin(y/17)) < 17 and y > 60 or any(-PAS-10 < (x-X)*q[0] < 42 and -7 < y-Y < 18 for (X, Y), q in G.items())
    Q = vie(w, h, e, [*P, *G, EP], chemin); o = Image.new('RGBA', (w+300, h+300))
    o.alpha_composite(f, (m, m)); Q += [*ARBRES, (EP[1], lambda im: epouvantail(im, *EP))]; bandes = {}
    for y, d in Q: bandes.setdefault(y, Image.new('RGBA', (w, h))); d(bandes[y])      # une couche par ligne du sol : ce qui est devant passe devant
    for t in range(fin+3*IMAGE):
        im = o.copy()
        for (x, y) in sorted([*P, *G, *((None, y) for y in bandes)], key=lambda p: p[1]+(11 if p in G and coupe(G[p][1])+ARRET <= t < fin else 0)):      # ce qui est tombé passe devant les brins
            if x is None: im.alpha_composite(bandes[y], (m, m)); continue
            if (x, y) in P: P[x, y] != 'chaume' and ombre(im, m+x, m+y, 13); (chaume(im, m+x, m+y) if P[x, y] == 'chaume' else dessine(im, m+x, m+y, motte(P[x, y], g=(x+y) % 3))); continue
            s, n, qui, g = G[x, y]
            if t < fin: etape(im, m+x, m+y, s, t, n, qui, g)
            else: q = ('chaume', 'jeune', 'mûr')[(t-fin)//IMAGE]; lui(im, m+x-s*PAS, m+y, s, 'repos', *qui); q != 'chaume' and ombre(im, m+x, m+y, 13); chaume(im, m+x, m+y) if q == 'chaume' else dessine(im, m+x, m+y, motte(q, g=g))
        F.append(im.crop((m, m, m+w, m+h)).resize((w*Z, h*Z), 0))
    return F
def cycle():
    """la motte, du premier coup au retour"""
    K = 4; l, h, n = 110, 84, 4; c = coupe(n); noms = ('prête', 'des petits coups', 'boum', 'ça saute', 'par terre', 'coupée', 'jeune', 'mûre'); e = np.full((h*2, l*4), -9.); im = champ(l*4, h*2, e); T = []
    for k, nom in enumerate(noms):
        o = Image.new('RGBA', (300, 260)); x, y = 140, 140
        if k < 5: etape(o, x, y, 1, (0, DEBUT+IMPACT+1, c, c+10, c+30)[k], n, ('fermier', 'plaines'))
        else: k > 5 and ombre(o, x, y, 13); dessine(o, x, y, motte(('jeune', 'mûr')[k-6])) if k > 5 else chaume(o, x, y)
        a = x-62 if k < 5 else x-l//2; im.alpha_composite(o.crop((a, y-66, a+l, y-66+h)), (k % 4*l, k//4*h)); T.append((k % 4*l+l//2, k//4*h+2, nom, 24))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(art_('moisson.png'))
if __name__ == '__main__' and len(sys.argv) == 1: O.gif('moisson.gif', film(), 50, 18)
if __name__ == '__main__' and 'cycle' in sys.argv: cycle()
if __name__ == '__main__' and 'geste' in sys.argv:
    T = [int(q) for q in sys.argv[3].split(',')]; s = int(sys.argv[4]); w, h = 110, 80; im = champ(w*4, h*((len(T)+3)//4), np.full((h*((len(T)+3)//4), w*4), -9.))
    for k, t in enumerate(T): o = Image.new('RGBA', (240, 200)); etape(o, 120, 115, s, t, 4, ('fermier', 'plaines')); a = 120-62 if s > 0 else 120-48; im.alpha_composite(o.crop((a, 50, a+w, 50+h)), (k % 4*w, k//4*h))
    im.resize((im.width*4, im.height*4), 0).convert('RGB').save(sys.argv[2])
