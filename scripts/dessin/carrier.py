"""Le coup de pioche : la pierre casse le long de ses veines. Trois coups comme pour un chêne : la veine s'ouvre de l'entaille au nœud, puis partout, puis la bosse s'éboule.
Le carrier fait le coup de hache tel quel (`bucheron.py`), rien n'est dessiné pour lui. La bosse est découpée une fois pour toutes en éclats qui s'emboîtent au pixel près ; ensuite un éclat ne fait
que se déplacer (il tombe, rebondit, glisse) : jamais redessiné, jamais tourné, sinon il scintille.
`python3 scripts/dessin/carrier.py` → art/patrons/coup-de-pioche.gif ; `… carrier.py lent` → coup-de-pioche-lent.gif ; `… carrier.py cycle` → rochers-morceaux.png"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, outils, rochers as R
from rochers import N, ROC, VEINE, bloc
TAILLE = (150, 130, 75, 112); GRAVITE = .8      # l'image d'un rocher, son pied ; les pixels par image, par image
LACHE = {0: 2, 1: 5}; ELAN = {0: (.5, 1.1), 1: (-.3, 1.3)}      # quand un morceau lâche (images après le dernier coup), et son élan
AFFAISSE = {0: 8, 3: 8, 1: 11, 2: 9}; SORT = 12      # quand il s'affaisse dans la poussière ; quand les pierres en sortent
PIERRES = ((2, 20, 0), (20, 10, 1), (-15, 15, 2))      # où elles s'arrêtent : vers le carrier, vers nous, laquelle
@functools.lru_cache(None)
def dessin(n, k):
    """le morceau k du rocher n, à sa place dans l'image du rocher : les pixels mêmes de la bosse"""
    f, s, g, _ = SCENE[n]; bl, _ = R.miner(f(), s, 2, g); b = {a: v for a, v in bl[-1].items() if a != 'fendu'}; return R.rocher([dict(b, part=(lambda p: R.secteur(p, g), k, R.cassure))], 33+n, taille=TAILLE)
@functools.lru_cache(None)
def trajets(g):
    """pour chaque morceau : son milieu, l'image du choc, sa place à chaque image (vers le carrier, vers nous, vers le haut)"""
    x, y, z = np.meshgrid(np.arange(-16, 18), np.arange(-11, 12), np.arange(0, 32), indexing='ij'); P = np.stack((x, y, z), -1).reshape(-1, 3).astype(float); pl = R.bloc_a_casser(g); P = P[(P @ pl[:, :3].T <= pl[:, 3]).all(1)]; S = R.secteur(P[None], g)[0]; M = {k: (P[S == k].mean(0), 0, [(0, 0, 0)]) for k in (2, 3)}
    for k in LACHE:
        q = P[S == k]; bas = q[:, 2].min(); L = [(0, 0, 0)]*LACHE[k]; x = y = z = vz = 0.
        while z > -bas: vz -= GRAVITE; x += ELAN[k][0]; y += ELAN[k][1]; z = max(-bas, z+vz); L.append((x, y, z))
        M[k] = (q.mean(0), len(L)-1, L+[(x, y, z+1), (x, y+1, z)])
    return M
def affaisse(im, a, x, y, f):
    """l'image a, enfoncée de f pixels : le bas disparaît sous sa ligne de sol"""
    b = a.getbbox()
    if f < b[3]-b[1]: im.alpha_composite(a.crop((b[0], b[1], b[2], b[3]-f)), (x+b[0], y+b[1]+f))
def ombre(im, x, y, l):
    o = Image.new('RGBA', im.size); ImageDraw.Draw(o).ellipse((x-l, y-l*.4, x+l+2, y+l*.4), fill=(0, 0, 0, 90)); im.alpha_composite(o)
POUDRE = R.gam('98947e b6b29c cac6b2')
@functools.lru_cache(None)
def bouffees(g, chocs):
    """la poussière, au ras du sol : (son départ, d'où elle part, où elle va, sa taille, sa durée, éclairée ?)"""
    r = random.Random(g); L = []
    for j, (t0, cx, cy) in enumerate(chocs):
        for k in range(8): a = math.pi*2*(k+.5*j)/8+r.uniform(-.2, .2); L.append((t0+r.uniform(0, 1.5), cx, cy, cx+math.cos(a)*r.uniform(13, 19), cy+1+math.sin(a)*r.uniform(4, 7), r.uniform(6.5, 9), r.uniform(12, 18), k % 2))
        L += [(t0-.5, cx+d, cy+2, cx+d*1.3, cy-1, 9.5, 14, 0) for d in (-7, 0, 7)]
    return L
def nuage(im, x, y, s, e, g, chocs):
    """des bouffées d'un seul tenant, en aplat : l'ombre dessous, la lumière dessus à droite ; elles gonflent en trois images, puis s'étalent et rapetissent"""
    d = ImageDraw.Draw(im); L = []
    for t0, cx, cy, X, Y, l, vie, clair in bouffees(g, chocs):
        t = e-t0
        if 0 <= t < vie: u = 1-math.exp(-(t+1)/2.2); k = l*min(1, (t+1.5)/3.5)*(1-(t/vie)**2.2); L.append((x+s*(cx+(X-cx)*u*(1+.02*t)), y+cy+(Y-cy)*u-t*.25, k, clair))
    def rond(X, Y, k, c): k > 1 and d.ellipse((round(X-k), round(Y-k*.78), round(X+k), round(Y+k*.78)), fill=c)
    for X, Y, k, _ in L: rond(X, Y, k, POUDRE[0])
    for X, Y, k, _ in L: rond(X+1, Y-2, k-1, POUDRE[1])
    for X, Y, k, clair in L:
        if clair: rond(X+k*.25, Y-2-k*.25, k*.5, POUDRE[2])
CAILLOUX = (('.##.', '#aa#', '#bb#', '.##.'), ('.###.', '#aaa#', '#bbb#', '.###.'), ('.##.', '#ca#', '.##.'))
def gravats(g, chocs):
    """de petits cailloux sautent du nuage, rebondissent, roulent un peu : pour chacun, son départ, sa durée, sa forme et ses places"""
    r = random.Random(g); L = []
    for j in range(7):
        t0, cx, cy = chocs[j % len(chocs)]; a = r.uniform(.1, math.pi-.1); v = r.uniform(2, 4.2); vx, vy, w = math.cos(a)*v*1.25, math.sin(a)*v*.8, r.uniform(1.6, 3.2); X, Y, z, f, P = cx+math.cos(a)*12, cy+3+math.sin(a)*5, 0., 1., []
        for _ in range(60):
            X += vx*f; Y += vy*f; w -= GRAVITE; z += w; f *= .93
            if z <= 0: z = 0.; f *= .55; w = -w*.4 if w < -1.5 else 0
            P.append((X, Y, z))
        L.append((t0+1, r.randint(26, 40), j, P))
    return L
def caillou(im, x, y, j):
    px = im.load(); c = {'#': N, 'a': ROC[3], 'b': ROC[2 if j % 3 else 1], 'c': VEINE[4]}
    for b, l in enumerate(CAILLOUX[j % 3]):
        for a, q in enumerate(l):
            u, v = round(x)+a-2, round(y)+b-3
            if q != '.' and 0 <= u < im.width and 0 <= v < im.height: px[u, v] = c[q]

COUPS = [5+B.IMPACT+len(B.COUP)*k for k in range(3)]; CASSE = COUPS[2]; FIN = CASSE+44; TOTAL = FIN+14; TREMBLE = (1, -1, 1, 0)
SCENE = ((lambda: bloc(0, -20, 60, 28, 46, 303, .1, .88, irr=.6), 1, 5, ('carrier', 'montagnes')), (lambda: bloc(0, -22, 52, 30, 58, 402, .12, .84, irr=.7), -1, 9, ('carrier', 'montagnes')), (lambda: bloc(0, -20, 70, 28, 38, 21, .08, .9, irr=.7), 1, 12, ('journalier', 'port')))
@functools.lru_cache(None)
def rocher(n, etat, tremble=0):
    f, s, g, _ = SCENE[n]; b, (a, q) = R.miner(f(), s, etat, g, tremble=tremble*s); im = R.rocher(b, 33+n, taille=TAILLE)
    return (R.entaille(im, 75+a+tremble*s, 112+q, g, s, (4, 5, 5)[etat]) if etat < 3 else im), a, q
def etape(im, n, x, y, t, qui=True):
    """le rocher n de la scène, le pied en (x, y), à l'instant t, et celui qui le frappe"""
    f, s, g, (me, ou_) = SCENE[n]; etat = sum(t >= c for c in COUPS[:2]); k = next((t-c for c in COUPS if 0 <= t-c < 4), None); casse = t > CASSE; r, a, q = rocher(n, 3 if casse else etat, 0 if k is None or casse else TREMBLE[k]); D = []
    im.alpha_composite(r, (x-75, y-112)); X, Y = x+a, y+q
    if casse:
        M = trajets(g); e = t-CASSE; chocs = tuple((M[k][1], M[k][0][0]+M[k][2][-1][0], M[k][0][1]+M[k][2][-1][1]+9) for k in LACHE)
        for k, (m, _, L) in M.items():      # il glisse, touche, puis s'affaisse : il s'enfonce dans la poussière, derrière sa ligne de sol
            v = L[min(e, len(L)-1)]; c = max(0, e-AFFAISSE[k]); f = round(1.2*c+.55*c*c); D.append((min(12, {2: -9, 3: 0, 0: 6, 1: 7}[k]+v[1]), lambda k=k, v=v, f=f: affaisse(im, dessin(n, k), x-75+round(s*v[0])+(f and (-1, 1)[e % 2]), y-112+round(v[1]-v[2]), f)))
        for i, (px, py, j) in enumerate(PIERRES):      # elles sortent de derrière la poussière, et sautent par-dessus
            c = e-SORT-(0, 1, 2)[i]
            if c >= 0 and t < FIN+6*i: u = math.exp(-c/2.6); h = max(0, (3.2*c-.8*c*c)*.9); D += [(-50, lambda px=px, py=py, u=u: ombre(im, X+s*px*(1-.35*u), Y+py-9*u+1, 10)), (12.5+py/100+(c > 2), lambda px=px, py=py, j=j, u=u, h=h: im.alpha_composite(R.pierre(j+n), (X+round(s*px*(1-.35*u))-R.CX, Y+round(py-9*u-h)-R.SOL+6)))]
        for t0, vie, j, P in gravats(g, chocs):
            if t0 <= e < vie: D.append((P[e-t0][1], lambda v=P[e-t0], j=j: caillou(im, X+s*v[0], Y+v[1]-v[2], j)))
        D.append((13, lambda: nuage(im, X, Y, s, e, g, chocs)))
    fx, fy = R.fente(g, s)[:2]
    for c in COUPS: D.append((12.9 if casse else 99, lambda c=c: B.copeaux(im, X+fx, Y+fy-3, -s, t-c+1 if t > c else -1, c+n, [ROC[1], ROC[2], ROC[3], VEINE[4]])))
    if qui:
        ux, uy = R.place_mineur(X, Y, g, s); nom = lui(t); D.append((uy-Y, lambda: (im.alpha_composite(A.ombre(), (ux-9, uy-2)), im.alpha_composite(B.pose(nom, -s, me, ou_, 'pioche', plante=0 if t > CASSE+LACHE[0] else 3), (ux-B.X0, uy-B.SOL)))))
    for _, d in sorted(D, key=lambda v: v[0]): d()
    for c in COUPS:
        if 0 <= t-c < 2: etincelle(im, X+fx, Y+fy, t-c)
def etincelle(im, x, y, t):
    """l'acier sur la pierre : un éclair de deux images"""
    px = im.load(); l = 4-2*t
    for i in range(1, l+1):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): px[x+dx*i, y+dy*i] = VEINE[4]
        if i < l-1:
            for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)): px[x+dx*i, y+dy*i] = VEINE[4]
def lui(t):
    if t < 5: return 'prêt'
    k = t-5; return B.COUP[k % len(B.COUP)] if k < 3*len(B.COUP) else 'sort' if k < 3*len(B.COUP)+3 else 'prêt'
def film(w, plan):
    """la scène : plan = (le rocher, son pied, son retard)"""
    h = 152; fond = R.terre(w, h, 7); F = []
    for i in range(TOTAL+max(p[2] for p in plan)):
        im = fond.copy()
        for n, x, dec in plan: etape(im, n, x, 121, max(0, min(TOTAL-1, i-dec)))
        F.append(im.resize((w*2, h*2), 0))
    return F
def cycle():
    """le morceau, du premier coup au retour"""
    K = 3; l, h = 134, 132; noms = ('prêt', 'deux coups', 'cassé', 'ramassé', 'revient', 'prêt'); im = R.terre(l*6, h*2, 9); T = []
    for j, n in enumerate((0, 1)):
        f, s, g, _ = SCENE[n]
        for i, nom in enumerate(noms):
            x, y = i*l+l//2-s*22, j*h+98; T.append((i*l+l//2, 2, nom, 20)) if not j else None
            if i == 4: b, (a, q) = R.miner(f(), s, 4, g); im.alpha_composite(R.rocher(b, 33+n, taille=(150, 130, 75, 112)), (max(0, x-75), max(0, y-112)), (max(0, 75-x), max(0, 112-y)))
            else:
                o = Image.new('RGBA', (400, 300)); etape(o, n, 200, 180, (0, COUPS[1]+12, CASSE+30, TOTAL, 0, 0)[i], qui=i < 3); X, Y = 200-x, 180-y; im.alpha_composite(o.crop((X+i*l, Y+j*h, X+i*l+l, Y+j*h+h)), (i*l, j*h))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(A.D, 'rochers-morceaux.png'))
if __name__ == '__main__':
    if 'cycle' in sys.argv: cycle()
    elif 'lent' in sys.argv: outils.gif('coup-de-pioche-lent.gif', film(300, ((0, 50, 0), (1, 254, 0)))[COUPS[1]-3:FIN+4], 130, 18)
    else: outils.gif('coup-de-pioche.gif', film(420, ((0, 50, 0), (1, 236, 12), (2, 312, 24))), 50, 18)      # les couleurs se prennent dans 18 images : la poussière ne dure pas
