"""Le fer du marais : on ne casse rien, on retourne une motte (l'utilisateur, 26/12 : ne pas gâcher cette originalité avec l'animation de la pierre).
Des petits coups de bêche tous pareils : la motte bouge à peine, le marais la ravale ; et d'un coup, boum, elle se retourne et le fer saute hors de la tourbe (le rythme demandé par l'utilisateur).
Rien ne disparaît : la motte et sa mare échangent leurs places. Elle tombe dans la mare d'à côté, en laisse une à la sienne, l'herbe repousse dessus, et on la retourne dans l'autre sens.
Comme pour la hache : le corps est une image qui existe déjà, déplacée de quelques pixels. La motte est un volume : une seule description, tournée autour de son bord du fond.
python3 marais.py -> fer-du-marais.gif ; `cycle` -> fer-du-marais.png"""
from base import art_
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, outils as O
from arbres import N, gam, hx
HERBE = gam('223a16 3c6020 5c882c 8ab444'); TOURBE = gam('1a100e 2e1c16 46301f 654630'); FER = gam('3c4c68 6c84a4 a8bed4 ffffff')      # argenté comme les outils (l'utilisateur), un ton plus sombre : il est brut
EAU = gam('44201a 74351e 9c5426 d09058'); IRISE = gam('5cb8a8 c87c9c')
JONC = gam('34501c 6c8e34 a4bc54')
LONG, FOND, HAUT, BAS = 27, 21, 7, 5      # la motte : sa longueur, sa profondeur, ce qui dépasse du sol, ce qui est pris dedans
TAILLE = (150, 110, 84, 78)               # l'image d'une motte, et où tombe la charnière (au ras du sol, au milieu de la profondeur)
u_ = lambda *n: tuple(q/math.sqrt(sum(k*k for k in n)) for q in n)
def plan(n, p): n = u_(*n); return (*n, sum(a*b for a, b in zip(n, p)))
F2 = FOND/2
PLANS = [plan((0, 0, 1), (0, 0, HAUT)), plan((0, 0, -1), (0, 0, -BAS)), plan((-1, 0, .12), (-LONG, 0, 0)), plan((1, 0, .12), (0, 0, 0)), plan((0, 1, .12), (0, F2, 0)), plan((0, -1, .12), (0, -F2, 0)),
         plan((-1, 1.15, .1), (-LONG+12, F2, 0)), plan((1, 1.2, .1), (-5, F2, 0)), plan((-1, -1.4, .1), (-LONG+6, -F2, 0)), plan((1, -.8, .1), (-7, -F2, 0)),      # les coins coupés ; celui de devant, côté bêche, est la coupe fraîche
         plan((0, .8, 1), (0, F2-3, HAUT)), plan((-.8, 0, 1), (-LONG+3, 0, HAUT)), plan((.8, 0, 1), (-3, 0, HAUT)), plan((0, -.8, 1), (0, -F2+3, HAUT))]      # le bord arrondi de l'herbe
COUPE, DESSUS, DESSOUS = 6, 0, 1
# le fer : quelques vrais morceaux, un gros au milieu ; (x, y, lequel) sous la motte
FERS = {'gros': ('..aaad..', '.baaaada', 'bbbaaaaa', 'cbbbbaab', 'ccbbbbb.', '.cccc...'), 'long': ('.aad..', 'bbaaad', 'cbbbbb', '.ccc..'), 'moyen': ('.aad.', 'bbaaa', 'cbbbb', '.ccc.'), 'petit': ('.ad', 'bba', 'cb.'), 'grain': ('ad', 'cb')}
DEDANS = [(-15, 0, 'gros'), (-21, -4, 'moyen'), (-7, -4, 'long'), (-7, 5, 'moyen'), (-16, 7, 'petit'), (-14, -7, 'petit')]
DEVANT = [(-9, F2, 1.5, 'petit')]; TAILLADE = [(-LONG+4, F2-7.5, 3, 'petit'), (-LONG+9, F2-2.8, 1.5, 'moyen')]      # ce qui s'en voit avant, dans la tranche et dans la coupe fraîche
RACINES = [[(-25, 2), (-21, 4), (-18, 2), (-15, 5)], [(-10, -7), (-12, -3), (-10, 0), (-11, 3)], [(-4, 1), (-6, 0), (-7, 7)], [(-19, -7), (-17, -5), (-18, -1)]]
TOUFFES = [(-20, -5, 8), (-7, -6, 11), (-12, 0, 6), (-4, 2, 7)]; GERMES = [(x, y) for x, y, _ in TOUFFES]+[(-19, 4), (-10, 7), (-23, 0), (-2, -4), (-15, -8)]
def tourne(p, a, s, dz=0.):
    x, y, z = p; c, q = math.cos(a), math.sin(a); return s*(x*c+z*q), y, -x*q+z*c+dz
def trace(px, w, h, S, tons):
    """des pixels de couleur, avec leur contour noir"""
    for p in S:
        for v in A.voisins(p):
            if v not in S and 0 <= v[0] < w and 0 <= v[1] < h: px[v] = N
    for (x, y), c in S.items():
        if 0 <= x < w and 0 <= y < h: px[x, y] = tons[c]
def brins(S, x, y, dirs, l):
    """une touffe : des feuilles qui partent d'un point, deux pixels de large, un au bout"""
    for k, (dx, dy) in sorted(enumerate(dirs), key=lambda q: -abs(q[0]-len(dirs)//2)):
        L = l*(1 if k == len(dirs)//2 else .72); n = max(2, round(L*1.6))
        for i in range(n+1):
            t = i/n; X, Y = round(x+dx*L*t), round(y+dy*L*t+.25*L*t*t*abs(dx)); S[X, Y] = 2 if t > .55 else 1
            if t < .7: S[X-1, Y] = 0 if t < .4 else 1
@functools.lru_cache(None)
def ouverture(s):
    """le trou au ras du sol : {(x, y)}"""
    w, h, cx, cy = TAILLE; return frozenset((x, y) for x in range(w) for y in range(h) if all(n[0]*s*(x-cx+.5*0)+n[1]*(y-cy) <= n[3]+.01 for n in PLANS))
@functools.lru_cache(None)
def trou(s):
    """ce que la motte laisse : une paroi de tourbe au fond, l'eau rousse"""
    w, h, _, _ = TAILLE; im = Image.new('RGBA', (w, h)); px = im.load(); T = ouverture(s); bas = max(y for _, y in T)
    for x, y in T: px[x, y] = EAU[1] if (x, y-5) in T else TOURBE[2] if (x, y-2) not in T else TOURBE[1]
    for x, y in T:
        if (x, y-5) in T and (x, y-6) not in T: px[x, y] = EAU[0]
    r = random.Random(3)
    for k, (x0, y0, l) in enumerate(((-21, 0, 6), (-11, 5, 7), (-9, -2, 4), (-15, 8, 4))):
        for i in range(l):
            p = TAILLE[2]+s*(x0+i)+k % 3-1, TAILLE[3]+y0
            if p in T and (p[0], p[1]-6) in T: px[p] = EAU[2+k % 2]
    for x0, y0, l, c in ((-17, 3, 4, 0), (-14, 4, 3, 1)):
        for i in range(l): px[TAILLE[2]+s*(x0+i), TAILLE[3]+y0] = IRISE[c]
    for p in T:
        for v in A.voisins(p):
            if v not in T: px[v] = N
    return im
@functools.lru_cache(None)
def motte(angle, s=1, dz=0., fer=9, pousse=1., sol=True):
    """la motte levée de `angle` degrés. fer : combien de morceaux il reste dessous ; pousse : l'herbe, de 0 (de la tourbe nue) à 1 ; sol : ce qui est sous terre ne se voit que par le trou"""
    w, h, cx, cy = TAILLE; a = math.radians(angle); c, q = math.cos(a), math.sin(a); ys, xs = np.mgrid[0:h, 0:w]; X, Y0 = xs-cx, ys-cy; hi, lo = np.full((h, w), 1e9), np.full((h, w), -1e9); face = np.zeros((h, w), int); ton = []
    for i, (nx, ny, nz, d) in enumerate(PLANS):
        mx, mz = nx*c+nz*q, -nx*q+nz*c; e = d+mz*dz; k = ny+mz; v = e-mx*s*X-ny*Y0; ton.append(.5*mx*s+.3*ny+.8*mz)
        if k > 1e-6: m = v/k < hi; hi = np.where(m, v/k, hi); face = np.where(m, i, face)
        elif k < -1e-6: lo = np.maximum(lo, v/k)
        else: lo = np.where(v < 0, 1e9, lo)
    ok = hi > lo; Z = hi; T = ouverture(s); im = Image.new('RGBA', (w, h)); px = im.load(); S = {}; lx = s*X*c-(Z-dz)*q; lz = s*X*q+(Z-dz)*c; ly = Y0+Z
    for y, x in zip(*np.nonzero(ok)):
        if sol and Z[y, x] < 0 and (angle > 90 or (x, y) not in T): continue
        i = face[y, x]; f = ton[i]; le_long = ly[y, x] if i in (2, 3) else lx[y, x]; frange = 0 if i == COUPE else 2.6*abs(((le_long*.21) % 1)*2-1)+1.2*(math.sin(le_long*1.7) > .3)
        if i == DESSOUS: g = TOURBE[1 if f > .3 else 0]
        elif lz[y, x] > HAUT-1.6-1.4*pousse-frange*pousse and (pousse >= 1 or min(math.hypot(lx[y, x]-a_, (ly[y, x]-b_)*1.1) for a_, b_ in GERMES)+1.2*math.sin(x*1.3+y*2.1) < 12*pousse**1.3): g = HERBE[3 if f > .9 and i != DESSUS else 2 if f > .5 else 1 if f > .1 else 0]
        else: g = TOURBE[3 if i == COUPE and angle < 60 else 2 if f > .3 else 1 if f > -.1 else 0]
        S[int(x), int(y)] = g
    k = -c      # le dessous : des racines, et les creux que laisse le fer
    def dessous(x0, y0): wx, wy, wz = tourne((x0, y0, -BAS), a, s, dz); return cx+wx, cy+wy-wz
    if k > .3:
        for R in RACINES:
            for (x0, y0), (x1, y1) in zip(R, R[1:]):
                (u0, v0), (u1, v1) = dessous(x0, y0), dessous(x1, y1); n = max(1, round(max(abs(u1-u0), abs(v1-v0))))
                for i in range(n+1):
                    p = round(u0+(u1-u0)*i/n), round(v0+(v1-v0)*i/n)
                    if p in S: S[p] = TOURBE[2]
        if fer < 0:
            for x0, y0, r in DEDANS:
                u, v = dessous(x0, y0); l = {'gros': 3, 'petit': 1}.get(r, 2)
                for i in range(-l, l+1):
                    for j in (-1, 0, 1):
                        p = round(u)+i, round(v)+j
                        if p in S and (abs(i) < l or j == 0): S[p] = TOURBE[2 if j == 1 else 0]
    def grains(L, i):
        k = PLANS[i][1]-PLANS[i][0]*q+PLANS[i][2]*c
        if k < .25: return
        for x0, y0, z0, r in L:
            wx, wy, wz = tourne((x0, y0, z0), a, s, dz); G = FERS[r if k > .7 else {'gros': 'long', 'long': 'petit', 'moyen': 'petit'}.get(r, 'grain')]; X0, Y1 = round(cx+wx)-len(G[0])//2, round(cy+wy-wz)-len(G)//2; P = {(X0+i_, Y1+j): 'dabc'.index(b) for j, l in enumerate(G) for i_, b in enumerate(l) if b != '.'}
            if all(p in S for p in P):
                for p in P:
                    for v in A.voisins(p):
                        if v in S and v not in P: S[v] = N
                for p, b in P.items(): S[p] = FER[3-b]
    grains(DEVANT[:max(0, fer-8)], 4); grains(TAILLADE[:max(0, fer-6)], COUPE); grains([(x, y, -BAS, r) for x, y, r in DEDANS[:max(0, fer)]], DESSOUS)
    J = {}; long = pousse*(1 if angle < 120 else .55)
    if long > .1:
        for k, (x0, y0, l) in enumerate(sorted(TOUFFES, key=lambda t: t[1])):
            wx, wy, wz = tourne((x0, y0, HAUT), a, s, dz); D = []
            for o in (-.62, .1, .7) if k % 2 else (-.75, -.12, .55): D.append((q*s+o*c, -(c-o*s*q)))
            brins(J, cx+wx, cy+wy-wz, D, l*long)
        if sol: J = {p: b for p, b in J.items() if p[1] <= cy+8 or p in S}
    derriere = c < .05
    if derriere: trace(px, w, h, J, JONC)
    for p in S:
        for v in A.voisins(p):
            if v not in S and 0 <= v[0] < w and 0 <= v[1] < h: px[v] = N
    for p, g in S.items(): px[p] = g
    if not derriere: trace(px, w, h, J, JONC)
    return im

# ─── ce que fait la boue ───
GOUTTES = [('.#.', '#c#', '.#.'), ('.##.', '#bc#', '#ab#', '.##.'), ('..##..', '.#bc#.', '#abbc#', '#aabb#', '.#aa#.', '..##..')]
def goutte(im, x, y, g, tons):
    px = im.load(); G = GOUTTES[g]
    for j, l in enumerate(G):
        for i, c in enumerate(l):
            q = round(x)+i-len(l)//2, round(y)+j-len(G)//2
            if c != '.' and 0 <= q[0] < im.width and 0 <= q[1] < im.height: px[q] = N if c == '#' else tons['abc'.index(c)+1]
def gicle(im, x, y, t, force, tons, g=0, large=10, n=6, vide=-1.):
    """schlop : des gouttes rondes, chacune à sa hauteur ; ni pointes ni orange vif, sinon on dirait du feu"""
    r = random.Random(g)
    for k in range(n):
        q = (k-(n-1)/2)/max(1, (n-1)/2); part = r.randint(0, 2); gros = (1, 2, 0, 1, 2, 0, 1)[(k+g) % 7]; u, v, w = q*force*.15+r.uniform(-.3, .3), r.uniform(-.1, .5), force*(.36-.14*abs(q))*r.uniform(.65, 1.15); e = t-part+.7; z = w*e-.21*e*e
        if t >= part and z > -1 and abs(q) > vide: goutte(im, x+q*large*.6+u*e, y+v*e-z+r.uniform(-2, 2), max(0, gros-(e > w*3.2)), tons)
def bulle(im, x, y, t, tons=EAU):
    """une bulle monte dans l'eau, puis crève"""
    if not 0 <= t < 12: return
    d = ImageDraw.Draw(im); q = min(3, 1+t//3)
    if t < 10: d.ellipse((x-q, y-q, x+q, y+q), fill=tons[1], outline=N); q > 1 and d.point((x+q-2, y-q+2), fill=tons[3])
    else: [d.point((x+a*(q+1), y+b*(q+1)), fill=tons[3]) for a, b in ((-1, -1), (1, -1), (0, -1.4))]
def filets(im, x, y, angle, s):
    """la boue qui retient la motte : des filets entre elle et le trou ; ils s'amincissent et lâchent"""
    a = math.radians(angle); d = ImageDraw.Draw(im)
    for k, v in enumerate((-4, 1, 5)):
        wx, wy, wz = tourne((-LONG+4+k*2, v, -BAS), a, s); bas = (x+s*(-LONG+7+k*3), y+v+3); haut = (x+wx, y+wy-wz); l = haut[1]-bas[1]; lache = 34+k*7
        if angle < 14: continue
        for i in range(int(abs(l))+1):
            t = i/max(1, abs(l)); q = abs(t-.5)*2
            if angle > lache and q < (angle-lache)/16: continue
            e = 1+round(2*q*q) if angle < 26 else round(2.4*q*q); X, Y = bas[0]+(haut[0]-bas[0])*t, bas[1]+l*t; d.line((X-e//2-1, Y, X+(e+1)//2+1, Y), fill=N); d.line((X-e//2, Y, X+(e+1)//2, Y), fill=TOURBE[2 if k % 2 else 1])
# ─── le geste ───
PAS, L_ = 21, 17      # de son pied au bord de la motte ; de la main au bout de la bêche
TOUT = len(DEDANS)+len(TAILLADE)+len(DEVANT)      # les morceaux de fer
MONTE = [(None, 0, 9, 12, 135), (None, 0, 10, 19, 157.5), (0, -2, 11, 24, 157.5), (0, -2, 11, 25, 157.5), (4, 3, 11, 13, 157.5), (4, 3, 11, 11, 157.5)]; PLANTE = 4
LEVE, TIENT, RAVALE = (.6, 1.), 4, (.3, 0, 0, 0); COUP = len(MONTE)+len(LEVE)+TIENT+len(RAVALE)      # un petit coup : 16 images, la motte se lève de quelques degrés
BASCULE = [9, 24, 48, 70, 84, 92, 104, 130, 162, 180]; TOMBE = len(BASCULE)-1      # le dernier : une demi-seconde
def debut(n): return 6+COUP*(n-1)
def chute(n): return debut(n)+len(MONTE)+TOMBE      # l'image où la motte retombe sur le dos
def angle(t, n):
    """de combien la motte est levée : presque rien, jusqu'au dernier coup"""
    t -= 6
    if t < 0: return 0.
    k, e = divmod(t, COUP)
    if k >= n-1: e = t-COUP*(n-1)-len(MONTE); return 0. if e < 0 else float(BASCULE[min(e, TOMBE)])
    e -= len(MONTE); haut = 8
    if e < 0: return 0.
    if e < len(LEVE): return haut*LEVE[e]
    e -= len(LEVE)
    if e < TIENT: return haut+(1.5 if e % 2 else -.5)
    return haut*RAVALE[e-TIENT]
def pose(t, n):
    """(l'image du corps, son déplacement, la main devant lui et au-dessus du sol, l'angle de la bêche) ; sous la motte, la main se déduit du point où la bêche la porte"""
    a = angle(t, n); e = t-6
    if e < 0: return MONTE[0]
    k = min(e//COUP, n-1); e -= k*COUP; dernier = k == n-1
    if e < len(MONTE): return MONTE[e]
    e -= len(MONTE)
    if dernier and e > 3:      # elle lui échappe : il suit le mouvement, puis se redresse
        return [(4, 3, 13, 17, 67.5), (4, 3, 13, 17, 67.5), (4, 3, 12, 16, 67.5), (4, 3, 11, 15, 90), (4, 2, 10, 14, 90), (None, 0, 9, 14, 112.5), (None, 0, 9, 14, 112.5), MONTE[0]][min(7, (e-4)//2)]
    if not dernier and e >= len(LEVE)+TIENT+2: return (None, 0, 9, 11, 135)
    b = math.radians(a); wx, _, wz = tourne((-LONG+3, 0, 3-BAS), b, 1); wz = max(wz, -3); v = 135 if a < 4 else 112.5 if a < 17 else 90 if a < 38 else 67.5; r = math.radians(v); x, h = wx+LONG+PAS-L_*math.sin(r), wz-L_*math.cos(r); d = 2 if a < 4 else 3 if a > 38 else -2
    return (4 if d > 0 else 0, d, round(x-d), round(h), v)
def lui(im, x, y, s, t, n, me, ou, creux):
    """lui et sa bêche, le pied en (x, y) ; ce qui est sous la terre ne se voit pas"""
    pas, d, a, h, v = pose(t, n); im.alpha_composite(B.corps(me, ou, 'E' if s > 0 else 'O', pas), (x+s*d-(16 if s > 0 else 15), y-36)); px = im.load(); mx = x+a+d-1 if s > 0 else x-a-d-1; my = y-h; r = math.radians(v); dx, dy = -round(s*math.cos(r)), -round(math.sin(r))      # la tête de la bêche est en bas : la main reste du côté du corps, sous le manche
    for (i, j), c in O.dessin('bêche', 3, s, v).items():
        q = mx+dx+i, my+dy+j
        if q[1] <= y+(3 if q in creux else 0) and 0 <= q[0] < im.width and 0 <= q[1] < im.height: px[q] = c
    for (i, j), c in O.dessin_main(O.main_de(me, ou, 0, None)).items(): px[mx+i, my+j] = c
# où retombe chaque morceau, compté depuis la charnière : devant la motte ; dans l'ordre de DEDANS, TAILLADE, DEVANT
TOMBEES = [(13, 18), (24, 15), (4, 16), (8, 22), (20, 21), (30, 13), (27, 20), (15, 24), (33, 17)]; VOL = 13
def morceaux(im, x, y, s, e, la=None):
    """boum : au choc, le fer saute hors de la tourbe, retombe devant et rebondit une fois"""
    px = im.load(); L = [(a, b, -BAS, q) for a, b, q in DEDANS]+TAILLADE+DEVANT
    for k, ((a, b, c, q), (u, v)) in sorted(enumerate(zip(L, TOMBEES)), key=lambda z: z[1][1][1]):
        t = e-k % 3
        if la is not None and u <= la: continue      # ramassé en passant
        wx, wy, wz = tourne((a, b, c), math.pi, s, HAUT); t = max(0, t); p = min(1, t/VOL); X, Y = x+wx+(s*u-wx)*p, y+wy+(v-wy)*p; Z = wz*(1-p)+(24+k*5 % 13)*4*p*(1-p) if t <= VOL else 5*4*(t-VOL)/6*(1-(t-VOL)/6) if t < VOL+6 else 0
        G = FERS[q]; X0, Y0 = round(X)-len(G[0])//2, round(Y-Z)-len(G); P = {(X0+i, Y0+j): FER[3-'dabc'.index(l)] for j, r in enumerate(G) for i, l in enumerate(r) if l != '.'}
        if t >= VOL: o = Image.new('RGBA', im.size); n = len(G[0]); ImageDraw.Draw(o).ellipse((X0-1, round(Y)-2, X0+n+1, round(Y)+1), fill=(0, 0, 0, 110)); im.alpha_composite(o); px = im.load()
        for w in P:
            for z in A.voisins(w):
                if z not in P: px[z] = N
        for w, z in P.items(): px[w] = z
def ombre_motte(im, x, y, s, a):
    l = -LONG*math.cos(math.radians(a)); o = Image.new('RGBA', im.size); d = ImageDraw.Draw(o); u = max(6, l+4) if a > 60 else 0
    if u: d.polygon([(x+s*p, y+q) for p, q in ((0, -F2+4), (u-4, -F2+4), (u+2, -F2+9), (u+2, F2-4), (u-4, F2+3), (0, F2+3))], fill=(0, 0, 0, 90)); im.alpha_composite(o)
def paire(im, x, y, s, pousse=1.):
    """une motte et sa mare, la charnière en (x, y) ; s = 1 : la motte à gauche. pousse < 1 : l'herbe revient, pas encore de fer"""
    coin = (x-TAILLE[2], y-TAILLE[3]); im.alpha_composite(trou(-s), coin); im.alpha_composite(motte(0, s, 0., TOUT if pousse >= 1 else 0, pousse), coin)
CHEMIN = 1.5; ATTEND, SOUFFLE = 20, 12      # sa marche, en pixels par image ; ce qu'il regarde avant de ramasser, puis avant de recommencer
def trajet(x, y, s):
    """il ramasse en passant devant, et finit de l'autre côté"""
    P = [(x-s*(LONG+PAS), y), (x-s*(LONG+8), y+18), (x-s*3, y+19), (x+s*(LONG+8), y+19), (x+s*(LONG+PAS), y)]; L = []; reste = 0.
    for (a, b), (c, d) in zip(P, P[1:]):
        l = math.hypot(c-a, d-b); u, v = c-a, d-b; o = ('E' if u > 0 else 'O') if abs(v) < .55*abs(u) else ('S' if v > 0 else 'N')+('' if abs(u) < .4*abs(v) else 'E' if u > 0 else 'O')
        while reste < l: L.append((a+u*reste/l, b+v*reste/l, o)); reste += CHEMIN
        reste -= l
    return L
def duree(n): return chute(n)+ATTEND+len(trajet(0, 0, 1))+SOUFFLE
def etape(im, x, y, s, t, n, qui, marche=True):
    """un aller : la motte passe du côté s à l'autre ; à la fin, tout est prêt pour le retour"""
    a = angle(t, n); w, h, cx, cy = TAILLE; coin = (x-cx, y-cy); c = chute(n); e = t-c; f = x-s*(LONG+PAS); creux = {(p+x-cx, q+y-cy) for p, q in ouverture(s)} if a > 3 else (); T = trajet(x, y, s) if marche else []; k = e-ATTEND
    chocs = [(t-(6+COUP*k_+PLANTE), k_) for k_ in range(n)]; schlops = [(t-(6+COUP*k_+len(MONTE)+len(LEVE)+TIENT+1), k_) for k_ in range(n-1)]
    im.alpha_composite(trou(-s), coin)
    if a > 0: im.alpha_composite(trou(s), coin)
    if 0 < a < 75: filets(im, x, y, a, s)
    if 0 <= e < 60: [bulle(im, x+s*(-LONG+8+k_*7), y+(3, 7, 1)[k_], (e-4-k_*9) % 60) for k_ in range(3)]
    if 0 < a < 180: ombre_motte(im, x, y, s, a)
    if k < 0: im.alpha_composite(A.ombre(), (f-9, y-2)); lui(im, f, y, s, t, n, *qui, creux)
    if e < 0: im.alpha_composite(motte(round(a, 1), s, round(-HAUT*math.cos(math.radians(a)) if a > 90 else 0., 1), TOUT), coin)
    else:
        L = len(trajet(0, 0, 1)); p = 0. if k < L*.3 else .5 if k < L*.75 else 1.      # trois images, comme l'arbre et la pierre : nue, à moitié, prête
        if k >= len(T) > 0: im.alpha_composite(A.ombre(), (2*x-f-9, y-2)); lui(im, 2*x-f, y, -s, 0, n, *qui, ())      # arrivé de l'autre côté
        im.alpha_composite(motte(180, s, (HAUT, 1, 2)[e] if e < 3 else 3, -1) if p < .1 else motte(0, -s, 0., TOUT if p >= 1 else 0, p), coin)
    for d, k_ in chocs: gicle(im, x-s*(LONG+1), y+3, d, 5, TOURBE, k_, 6, 4)
    for d, k_ in schlops: gicle(im, x-s*(LONG-3), y+5, d, 6, TOURBE, k_+9, 10, 5)
    gicle(im, x+s*LONG/2, y+F2-4, e, 12, TOURBE, 4, 28, 10, .5)      # au choc, la boue part des deux côtés, jamais devant le fer
    if e >= 0: morceaux(im, x, y, s, e, None if k < 0 else s*(T[min(k, len(T)-1)][0]-x)+3 if T else None)
    if 0 <= k < len(T): X, Y, o = T[k]; X, Y = round(X), round(Y); im.alpha_composite(A.ombre(), (X-9, Y-2)); im.alpha_composite(O.tient(*qui, 'bêche', o, 3, pas=k//2 % 8, marche='V1'), (X-42, Y-54))

# ─── la scène ───
def mare(d, x, y, a, b, tons=('101c14', '1c4440', '28605a', '58a094')):
    for m, t in ((0, tons[0]), (1, tons[1]), (3, tons[2])): d.polygon([(x-a+b+m, y-b+m), (x+a-b-m, y-b+m), (x+a-m, y), (x+a-b-m, y+b-m), (x-a+b+m, y+b-m), (x-a+m, y)], fill=hx(t))
    for k in (-1, 1): d.line((x+k*a//3-3, y+k*b//3, x+k*a//3+4, y+k*b//3), fill=hx(tons[3]))
def film(Z=3):
    """un aller, un retour : la boucle se referme toute seule. Autour, d'autres mottes et leurs mares, à d'autres moments"""
    w, h = 300, 184; f = A.herbe(w, h, A.SOLS['marais'].split(), 7); d = ImageDraw.Draw(f); o = Image.new('RGBA', (w+300, h+300)); mare(d, 16, 160, 26, 7); mare(d, 262, 172, 24, 6); F = []
    for c, x, y in (('7D', 22, 84), ('9D', 92, 78), ('7A', 284, 76)): f.alpha_composite(A.quel(c), (max(0, x-A.CX), max(0, y-A.SOL)), (max(0, A.CX-x), max(0, A.SOL-y), 112, 128))
    o.alpha_composite(f, (150, 150)); paire(o, 150+186, 150+52, 1, .5); paire(o, 150+250, 150+98, -1)
    for s, n in ((1, 4), (-1, 3)):
        for t in range(duree(n)): im = o.copy(); etape(im, 150+138, 150+124, s, t, n, ('mineur', 'port')); F.append(im.crop((150, 150, 150+w, 150+h)).resize((w*Z, h*Z), 0))
    return F
if __name__ == '__main__' and len(sys.argv) == 1: O.gif('fer-du-marais.gif', film(), 50, 18)
def cycle():
    """la motte et sa mare, du premier coup jusqu'à la fois suivante"""
    K = 4; l, h = 122, 96; n = 4; c = chute(n); D = duree(n); noms = ('prête', 'des petits coups', 'boum', 'le fer saute', 'à ramasser', "l'herbe repousse", "prête, de l'autre côté", 'et on la retourne'); im = A.herbe(l*4, h*2, A.SOLS['marais'].split(), 7); T = []; x, y = 152, 152
    for k, nom in enumerate(noms):
        o = Image.new('RGBA', (320, 300))
        if k == 5: paire(o, x, y, -1, .5)
        elif k == 7: etape(o, x, y, -1, c-3, n, ('mineur', 'port'))
        else: etape(o, x, y, 1, (0, 6+len(MONTE)+3, c-3, c+7, c+ATTEND-1, 0, D-1)[k], n, ('mineur', 'port'))
        im.alpha_composite(o.crop((x-61, y-58, x-61+l, y-58+h)), (k % 4*l, k//4*h)); T.append((k % 4*l+l//2, k//4*h+2, nom, 24))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(art_('fer-du-marais.png'))
if __name__ == '__main__' and 'cycle' in sys.argv: cycle()
if __name__ == '__main__' and 'geste' in sys.argv:
    n = 3; T = [int(q) for q in sys.argv[3].split(',')]; w, h = 130, 90; im = A.herbe(w*4, h*((len(T)+3)//4), A.SOLS['marais'].split(), 7)
    for k, t in enumerate(T):
        o = Image.new('RGBA', (240, 200)); etape(o, 120, 120, int(sys.argv[4]), t, n, ('mineur', 'port')); im.alpha_composite(o.crop((50, 60, 180, 150)), (k % 4*w, k//4*h))
    im.resize((im.width*3, im.height*3), 0).convert('RGB').save(sys.argv[2])
if __name__ == '__main__' and 'essai' in sys.argv:
    E = [0, 12, 24, 45, 65, 90, 115, 145, 180]; w, h, cx, cy = TAILLE; im = A.herbe(w*5, h*4, A.SOLS['marais'].split(), 7)
    for k, e in enumerate(E):
        for s in (1, -1): o = (k % 5*w, (k//5+(0 if s > 0 else 2))*h); im.alpha_composite(trou(s), o) if e else 0; im.alpha_composite(motte(e, s, -5*math.cos(math.radians(e)) if e > 90 else 0.), o)
    im.resize((im.width*2, im.height*2), 0).convert('RGB').save(sys.argv[-1])
