"""Le blé : des petits coups de faux tous pareils, le blé ondule et reste debout ; et d'un coup, boum, tout le carré part et retombe en gerbes liées (le rythme demandé par l'utilisateur).
Ce qui saute est ce qu'on voyait : un carré, ce sont trois touffes ; coupée, chaque touffe se resserre à la taille et devient une gerbe. Il repousse en trois images : chaume, vert, doré.
Comme pour la hache : le corps est une image qui existe déjà, déplacée de quelques pixels.
python3 moisson.py -> moisson.gif ; `cycle` -> moisson.png"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, outils as O
from arbres import N, gam, hx
BLE = gam('7c4c18 b8842c e2b850 faE6a0'.lower()); VERT = gam('28501a 487c24 78aa38 b0d468'); LIEN = gam('5a2c14 9c5424'); TERRE = gam('4a3020 5e4029 74522f')
PAS_X, PAS_Y, TAILLE = 13, 13, (64, 60, 32, 50)      # l'écart entre deux touffes, entre deux rangs ; l'image d'une touffe, et son pied
TIGES = [(bx+random.Random(k*7+j).choice((-1, 0, 0, 1)), by, 14+random.Random(k*3+j*5).randint(0, 3)) for j, by in enumerate((-4, 0, 4)) for k, bx in enumerate((-6, -3, 0, 3, 6) if j % 2 else (-5, -2, 1, 5))]
EPI = ('.d.', '.ad', 'ba.', '.ad', 'ba.', '.ad', 'ba.', '.b.')      # des grains en quinconce
def largeur(z, serre):
    """la taille de la gerbe : pincée au milieu, évasée en bas et en haut"""
    return 1-serre*(.68*math.exp(-((z-.42)/.24)**2)-.16*max(0, z-.7)/.3)
@functools.lru_cache(None)
def touffe(etat='doré', penche=0, serre=0., g=0):
    """les pixels d'une touffe, comptés depuis son pied : {(x, y): couleur}. penche : de combien les épis partent sur le côté"""
    S = {}; r = random.Random(g+11); ble = etat == 'doré'; tons = BLE if etat != 'vert' else VERT
    H = {'doré': 13, 'vert': 8, 'chaume': 2}[etat]
    for z in range(-3, H+1):
        u = largeur(max(0, z)/20, serre); d = penche*(max(0, z)/20)**1.6; l = 7 if z > -2 else 5
        for x in range(round(-l*u+d), round(l*u+d)+1): S[x, -z] = tons[0 if z < 2 or etat == 'chaume' else 1]
    for bx, by, h in TIGES:
        h = {'doré': h, 'vert': h-6, 'chaume': 3+h % 3}[etat]; bx += r.choice((-1, 0, 0, 1)) if g else 0; X = lambda z: bx*largeur(z/20, serre)+penche*(z/20)**1.6; c = r.randint(0, 1); Y = lambda z: by*(1-.6*serre)-z
        for z in range(h+1): S[round(X(z)), round(Y(z))] = tons[(2*c if z > 1 else c) if etat != 'chaume' else 3 if z == h else 1+c]
        if etat == 'vert':
            for z, d in ((h-3, 1), (h-6, -1)): S[round(X(z))+d, round(Y(z))-1] = tons[2]; S[round(X(z))+2*d, round(Y(z))-2] = tons[3 if d > 0 else 2]
        if ble:
            x, y = round(X(h+3)), round(Y(h))-5; P = {(x-1+i, y+j-1): 'cbad'.index(q) for j, l in enumerate(EPI) for i, q in enumerate(l) if q != '.'}
            for p in P:
                for v in A.voisins(p):
                    if v not in P and v in S: S[v] = tons[0]
            for p, q in P.items(): S[p] = tons[q]
    if serre > .55:
        y = -9; L = [x for x, v in S if v == y]
        for x in range(min(L), max(L)+1): S[x, y] = LIEN[1]; S[x, y+1] = LIEN[0]
    return S
def rang(im, T):
    """des touffes côte à côte, un seul contour pour toutes : [(x, y, pixels)]"""
    px = im.load(); S = {(round(x)+i, round(y)+j): c for x, y, P in T for (i, j), c in P.items()}
    for p in S:
        for v in A.voisins(p):
            if v not in S and 0 <= v[0] < im.width and 0 <= v[1] < im.height: px[v] = N
    for p, c in S.items():
        if 0 <= p[0] < im.width and 0 <= p[1] < im.height: px[p] = c
def labour(im, x0, y0, x1, y1):
    """la terre du champ, en sillons"""
    d = ImageDraw.Draw(im); d.polygon([(x0+5, y0), (x1-5, y0), (x1, y0+5), (x1, y1-5), (x1-5, y1), (x0+5, y1), (x0, y1-5), (x0, y0+5)], fill=TERRE[1], outline=TERRE[0])
    for k, y in enumerate(range(y0+4, y1-2, 6)): d.line((x0+4, y, x1-4, y), fill=TERRE[0]); d.line((x0+4+k*7 % 11, y+2, x1-8-k*5 % 13, y+2), fill=TERRE[2])

# ─── le geste : la faux se balance, la lame au ras du sol ───
# (l'image du corps, son déplacement, la main devant lui et au-dessus du sol, l'angle : 180 la lame sous la main, moins : devant, plus : derrière)
POSES = {'repos': (None, 0, 10, 17, 180), 'recule': (None, -1, 10, 18, 180), 'arme': (0, -3, 10, 20, 202.5), 'passe': (None, 0, 10, 18, 180), 'coupe': (4, 3, 11, 17, 180), 'suit': (4, 3, 13, 17, 157.5), 'revient': (None, 1, 11, 17, 180)}
COUP = ['recule', 'arme', 'arme', 'arme', 'passe', 'coupe', 'suit', 'suit', 'suit', 'revient', 'repos', 'repos', 'repos', 'repos']; IMPACT = 5; PAS = 19; DEBUT = 6
def lui(im, x, y, s, nom, me, ou):
    pas, d, a, h, v = POSES[nom]; im.alpha_composite(A.ombre(), (x-9, y-2)); im.alpha_composite(B.corps(me, ou, 'E' if s > 0 else 'O', pas), (x+s*d-(16 if s > 0 else 15), y-36)); px = im.load(); r = math.radians(v)
    mx = x+a+d-1 if s > 0 else x-a-d-1; my = y-h; dx, dy = -round(s*math.cos(r)), -round(math.sin(r))      # la main reste entre le corps et le manche
    for (i, j), c in O.dessin('faux', 3, -s, -v).items():
        if my+dy+j <= y+2: px[mx+dx+i, my+dy+j] = c
    for (i, j), c in O.dessin_main(O.main_de(me, ou, 0, None)).items(): px[mx+i, my+j] = c
def eclair(im, x, y, s, t, long):
    """le trait clair de la lame : un croissant au ras du sol, large à l'avant, fin derrière"""
    if t not in (0, 1): return
    a, b = (0, .82) if t == 0 else (.5, 1); px = im.load(); Y = lambda c: y+1+5*math.sqrt(max(0, 1-(2*c-1)**2))
    for i in range(round(long)+1):
        c = i/long; q = 1-math.acos(max(-1, min(1, 2*c-1)))/math.pi; k = (q-a)/(b-a)
        if not 0 <= k <= 1: continue
        bas = round(Y(c)); e = max(1, round(3.6*k**1.3*(1 if t == 0 else .7))); haut = min(bas-e+1, round(Y(min(1, c+1/long))) if c > .5 else round(Y(max(0, c-1/long)))); X = round(x+s*i)
        for v in range(haut, bas+1):
            if 0 <= X < im.width: px[X, v] = hx('ffffff') if v == bas and k > .5 and haut < bas else hx('c4d4e4')
def brindille(im, x, y, k):
    px = im.load()
    for i, j, c in [(-1, 0, 1), (0, 0, 2), (1, -1, 3)] if k % 2 else [(0, 1, 1), (0, 0, 2), (0, -1, 3), (1, -1, 2)]:
        for v in A.voisins((round(x)+i, round(y)+j)):
            if 0 <= v[0] < im.width and 0 <= v[1] < im.height and px[v][:3] not in [b[:3] for b in BLE]: px[v] = N
        px[round(x)+i, round(y)+j] = BLE[c]
def vole(im, x, y, s, t, n, force, g):
    r = random.Random(g)
    for k in range(n):
        u, v, w = s*r.uniform(-.5, 1.5), r.uniform(0, .5), force*r.uniform(.6, 1.1); e = t-k % 3
        if 0 <= e < 2*w/.3+3: brindille(im, x+u*min(e, 2*w/.3)+s*k*2, y+v*e-max(0, w*e-.15*e*e), k)

# ─── le carré ───
VOL, HOP = 14, 21; NB = 3
def coupe(n): return DEBUT+len(COUP)*(n-1)+IMPACT      # l'image du dernier coup, pour n coups
def onde(t, i, n):
    """le blé ondule à chaque coup, de proche en proche ; il ne tombe pas"""
    e = min((t-(DEBUT+len(COUP)*k+IMPACT+2*i) for k in range(n-1) if t >= DEBUT+len(COUP)*k+IMPACT+2*i), default=99); return round(5*math.exp(-e/4)*math.cos(e*.95)) if e < 14 else 0
def carre(x, y, s, t, n):
    """les touffes du carré (le bord côté faux en x) à l'instant t : ([celles qui tiennent], [les gerbes], [le chaume])"""
    c = coupe(n); D, G, C = [], [], []
    for i in range(NB):
        X = x+s*(PAS_X*i+7); e = t-c-i
        if e < 0: D.append((X, y, touffe('doré', s*(onde(t, i, n) if t < c else 3), 0., i))); continue
        C.append((X, y, touffe('chaume', 0, 0., i))); p = min(1, e/VOL); z = HOP*4*p*(1-p) if e <= VOL else 4*4*(e-VOL)/6*(1-(e-VOL)/6) if e < VOL+6 else 0; serre = round(min(1, e/6), 1)
        G.append((X+s*(i-1)*5*p, y+9*p-z, touffe('doré', round(s*(4*(1-p)-2*math.sin(p*math.pi)))+(i-1)*s, serre, i), y+9*p))
    return D, G, C
def etape(im, x, y, s, t, n, qui):
    """un carré à couper, son bord en (x, y), et celui qui le fauche"""
    D, G, C = carre(x, y, s, t, n); c = coupe(n); k = t-DEBUT; nom = 'repos' if k < 0 else COUP[k % len(COUP)] if k < n*len(COUP) else 'repos'
    if k // len(COUP) == n-1 and k % len(COUP) > IMPACT+1: nom = 'suit' if t-c < 14 else 'revient' if t-c < 16 else 'repos'      # au dernier, il regarde tomber les gerbes
    rang(im, C)
    for X, _, _, pied in G: o = Image.new('RGBA', im.size); ImageDraw.Draw(o).ellipse((X-8, pied-2, X+8, pied+4), fill=(0, 0, 0, 90)); im.alpha_composite(o)
    lui(im, x-s*PAS, y, s, nom, *qui); rang(im, D)
    for X, Y, P, _ in G: rang(im, [(X, Y, P)])
    for j in range(n): e = t-(DEBUT+len(COUP)*j+IMPACT); eclair(im, x-s*PAS+s*3, y, s, e, 27 if j < n-1 else 58); j < n-1 and vole(im, x+s*3, y-6, s, e, 3, 1.6, j)
    vole(im, x+s*8, y-10, s, t-c, 12, 2.6, 77)
REPOS, IMAGE = 44, 16      # ce qu'on regarde des gerbes ; puis chaque image de la repousse
def film(Z=3):
    """un champ des plaines : des carrés de blé et des allées de terre, puisqu'on fauche toujours sur le côté ; deux personnes, un peu de vent ; à la fin, les deux carrés repoussent en trois images"""
    w, h = 320, 204; f = A.herbe(w, h); F = []; m = 150; L = PAS_X*NB+1; COL, RANGS = (60, 134, 208), (92, 131, 170); qui1, qui2 = ('fermier', 'plaines'), ('journalier', 'plaines'); G = ((COL[1], RANGS[1], 1, 4, qui1), (COL[2]+L, RANGS[2], -1, 5, qui2)); fin = coupe(5)+REPOS; T = fin+3*IMAGE
    ETATS = {(0, 0): 'doré', (1, 0): 'doré', (2, 0): 'vert', (0, 1): 'chaume', (2, 1): 'doré', (0, 2): 'vert', (1, 2): 'doré'}
    for c, x, v in (('6A', 14, 76), ('6A', 40, 70), ('6A', 280, 70), ('6A', 306, 76)): f.alpha_composite(A.quel(c), (max(0, x-A.CX), max(0, v-A.SOL)), (max(0, A.CX-x), max(0, A.SOL-v), 112, 128))
    labour(f, COL[0]-10, RANGS[0]-20, COL[2]+L+34, RANGS[2]+16); o = Image.new('RGBA', (w+300, h+300)); o.alpha_composite(f, (m, m))
    for t in range(T):
        im = o.copy(); vent = lambda x, y: round(1.4*math.sin(2*math.pi*(4*t/T-x*.012-y*.016)))
        for j, y in enumerate(RANGS):
            for i, x in enumerate(COL):
                if (i, j) in ETATS: e = ETATS[i, j]; rang(im, [(m+x+PAS_X*k+7, m+y, touffe(e, vent(x+PAS_X*k, y) if e != 'chaume' else 0, 0., (k+i+j) % 3)) for k in range(NB)])
            for x, v, s, n, qui in G:
                if v != y: continue
                if t < fin: etape(im, m+x, m+y, s, t, n, qui)
                else: lui(im, m+x-s*PAS, m+y, s, 'repos', *qui); rang(im, [(m+x+s*(PAS_X*i+7), m+y, touffe(('chaume', 'vert', 'doré')[(t-fin)//IMAGE], 0, 0., i)) for i in range(NB)])
        F.append(im.crop((m, m, m+w, m+h)).resize((w*Z, h*Z), 0))
    return F
def cycle():
    """le carré, du premier coup au retour"""
    K = 4; l, h = 110, 88; n = 4; c = coupe(n); noms = ('prêt', 'des petits coups', 'boum', 'ça saute', 'en gerbes', 'chaume', 'vert', 'doré'); im = A.herbe(l*4, h*2); T = []
    for k, nom in enumerate(noms):
        o = Image.new('RGBA', (300, 260)); x, y = 140, 140; labour(o, x-6, y-12, x+PAS_X*NB+7, y+16)
        if k < 5: etape(o, x, y, 1, (0, DEBUT+IMPACT+3, c, c+7, c+34)[k], n, ('fermier', 'plaines'))
        else: rang(o, [(x+PAS_X*i+7, y, touffe(('chaume', 'vert', 'doré')[k-5], 0, 0., i)) for i in range(NB)])
        im.alpha_composite(o.crop((x-42, y-62, x-42+l, y-62+h)), (k % 4*l, k//4*h)); T.append((k % 4*l+l//2, k//4*h+2, nom, 24))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(A.D, 'moisson.png'))
if __name__ == '__main__' and len(sys.argv) == 1: O.gif('moisson.gif', film(), 50, 18)
if __name__ == '__main__' and 'cycle' in sys.argv: cycle()
if __name__ == '__main__' and 'geste' in sys.argv:
    T = [int(q) for q in sys.argv[3].split(',')]; w, h = 110, 76; im = A.herbe(w*4, h*((len(T)+3)//4))
    for k, t in enumerate(T):
        o = Image.new('RGBA', (240, 200)); labour(o, 98, 102, 144, 128) if sys.argv[4] == '1' else labour(o, 56, 102, 102, 128); etape(o, 100, 115, int(sys.argv[4]), t, 4, ('fermier', 'plaines')); a = 62 if sys.argv[4] == '1' else 28; im.alpha_composite(o.crop((a, 60, a+w, 60+h)), (k % 4*w, k//4*h))
    im.resize((im.width*4, im.height*4), 0).convert('RGB').save(sys.argv[2])
