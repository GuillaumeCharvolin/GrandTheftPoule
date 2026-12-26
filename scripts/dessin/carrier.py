"""Le coup de pioche : on tape X fois (le jeu dira combien), les veines s'ouvrent de l'entaille au plus loin, et au dernier coup la bosse dégringole, chaque pierre à son tour.
Le carrier fait le coup de hache tel quel (`bucheron.py`), rien n'est dessiné pour lui. La bosse est un assemblage de vraies pierres (`rochers.py`) : ce qui tombe est ce qu'on voyait. Une pierre glisse,
bascule, tombe et s'arrête à plat, redessinée en volume à chaque image, en aplats et en traits nets (rien ne grouille) ; la poussière sort de dessous, derrière les pierres, et ne cache jamais rien.
`python3 scripts/dessin/carrier.py` → art/patrons/coup-de-pioche.gif ; `… carrier.py lent` → coup-de-pioche-lent.gif ; `… carrier.py cycle` → rochers-morceaux.png ; `… carrier.py verifie` : aucune pierre n'entre dans une autre"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, outils, rochers as R
from rochers import N, ROC, VEINE, TALON, BAS, HAUT, COEUR, CIME, bloc, centre, dessous
TAILLE = (150, 130, 75, 112); GRAVITE = .8; PENCHE = 3      # l'image d'un rocher, son pied ; les pixels par image, par image ; une pierre se redessine tous les 3 degrés
# ─── la dégringolade : chacune son tour. Quand elle part (images après le coup), où elle s'arrête (vers le carrier, vers nous), de combien elle tourne à plat, en combien d'images, son élan vers le haut, ce qui la porte au départ (jusqu'où, à quelle hauteur) ───
CASCADE = {HAUT: (2, (9, 30), -14, 14, 1.2, (12, 11)), CIME: (9, (-22, 18), 15, 13, 1., (9, 17)), BAS: (17, (21, 12), 12, 11, .6, None), COEUR: (25, (0, 17), -7, 11, .4, None)}
@functools.lru_cache(None)
def chute(f, i):
    """à chaque image depuis le dernier coup : (basculée de, tournée de, où est son milieu) ; et l'image où elle touche le sol"""
    dep, but, z, duree, v, porte = CASCADE[i]; c = centre(f, i); L = [(0., 0., tuple(c))]*dep; h, choc = c[2], None
    for n in range(1, 40):
        u = min(1, n/duree); p = 1-(1-u)**1.7; a = round(90*min(1, max(0, u*1.18-.08))**1.25/PENCHE)*float(PENCHE); w = float(round(z*u)); x, y = c[0]+(but[0]-c[0])*p, c[1]+(but[1]-c[1])*p; sol = porte[1] if porte and y < porte[0] else 0; v -= GRAVITE; h += v; m = sol+dessous(f, i, a, w)
        if h <= m:
            if not sol and choc is None and (v < -1.5 or a >= 90): choc = len(L)
            v = -v*.28 if v < -2.2 else 0.; h = m
        L.append((a, w, (round(x*2)/2, round(y*2)/2, round(h*2)/2)))
    return L, choc
def verifie(f):
    """de combien une pierre entre dans une autre, au pire (en pixels), et combien d'images ça dure"""
    pire = [0.]
    def dans(i, p, j, q): L = ((R.points(f, i)-centre(f, i)) @ R.tourne(*p[:2]).T+np.array(p[2])-np.array(q[2])) @ R.tourne(*q[:2])+centre(f, j); k = R.taillee(f, j); return float((k[:, 3]-L @ k[:, :3].T).min(1).max())
    for t in range(45): P = {TALON: R.debout(f, TALON)[1:], **{i: chute(f, i)[0][min(t, len(chute(f, i)[0])-1)] for i in CASCADE}}; pire.append(max(dans(i, P[i], j, P[j]) for i in P for j in P if i != j))
    return round(max(pire), 1), sum(v > 1.05 for v in pire)

# ─── les petites choses ───
def ombre(im, x, y, l):
    o = Image.new('RGBA', im.size); ImageDraw.Draw(o).ellipse((x-l, y-l*.4, x+l+2, y+l*.4), fill=(0, 0, 0, 90)); im.alpha_composite(o)
POUDRE = R.gam('b6b29c cac6b2')
def souffle(im, x, y, s, chocs):
    """la poussière d'un choc : quelques bouffées au ras du sol, qui filent de chaque côté"""
    d = ImageDraw.Draw(im); L = []
    for j, (e, cx, cy) in enumerate(chocs):
        r = random.Random(j+3)
        for k in range(8):
            c, l, vie, loin, haut, dy = (-1, 1)[k % 2], r.uniform(2.6, 4.4), r.randint(8, 13), r.uniform(5, 15), r.uniform(0, 2.5), r.uniform(-4, 2)
            if 0 <= e < vie: u = 1-math.exp(-(e+1)/2.5); L.append((x+s*cx+c*(6+loin*u), y+cy+dy-haut*u-e*.15, l*min(1, (e+2)/4)*(1-(e/vie)**2)))
    for c, dx, dy, m in ((POUDRE[0], 0, 0, 0), (POUDRE[1], .6, -1, 1.1)):      # l'ombre dessous, la lumière dessus à droite
        for X, Y, k in L:
            if k-m > .6: d.ellipse((round(X+dx-k+m), round(Y+dy-(k-m)*.75), round(X+dx+k-m), round(Y+dy+(k-m)*.75)), fill=c)
CAILLOUX = (('.##.', '#aa#', '#bb#', '.##.'), ('.###.', '#aaa#', '#bbb#', '.###.'), ('.##.', '#ca#', '.##.'))
def caillou(im, x, y, j, mat='pierre'):
    px = im.load(); r, v = R.MATIERES[mat][:2]; c = {'#': N, 'a': r[3], 'b': r[2 if j % 3 else 1], 'c': v[4]}
    for b, l in enumerate(CAILLOUX[j % 3]):
        for a, q in enumerate(l):
            u, v = round(x)+a-2, round(y)+b-3
            if q != '.' and 0 <= u < im.width and 0 <= v < im.height: px[u, v] = c[q]
def miettes(im, x, y, s, chocs, mat):
    """trois petits cailloux sautent à chaque choc ; ils passent derrière les pierres, jamais dessus"""
    r = random.Random(7)
    for e, cx, cy in chocs:
        for m in range(3):
            u, v, w, vie = r.choice((-1, 1))*r.uniform(1.2, 2.8), r.uniform(.2, 1.4), r.uniform(2, 3.4), r.randint(16, 34); t = min(e, w*2/GRAVITE)
            if 0 <= e < vie: caillou(im, x+s*(cx+u*t), y+cy+v*t-max(0, w*t-GRAVITE*t*t/2), m, mat)
def etincelle(im, x, y, t):
    """l'acier sur la pierre : un éclair de deux images"""
    px = im.load(); l = 4-2*t
    for i in range(1, l+1):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): px[x+dx*i, y+dy*i] = VEINE[4]
        if i < l-1:
            for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)): px[x+dx*i, y+dy*i] = VEINE[4]

# ─── la scène ───
def coups(n): return [5+B.IMPACT+len(B.COUP)*k for k in range(n)]      # les images où la pioche touche, pour n coups
def lui(t, n):
    if t < 5: return 'prêt'
    k = t-5; return B.COUP[k % len(B.COUP)] if k < n*len(B.COUP) else 'sort' if k < n*len(B.COUP)+3 else 'prêt'
TREMBLE = (1, -1, 1, 0); REPOS = 58; ORDRE = (HAUT, BAS, COEUR, CIME)      # la bosse frappée ; quand on ramasse (images après le dernier coup), et dans quel ordre
SCENE = ((lambda: bloc(0, -20, 60, 28, 46, 303, .1, .88, irr=.6), 1, 0, ('carrier', 'montagnes'), 3, 'pierre'), (lambda: bloc(0, -22, 52, 30, 58, 402, .12, .84, irr=.7), -1, 1, ('carrier', 'montagnes'), 3, 'pierre'), (lambda: bloc(0, -20, 70, 28, 38, 21, .08, .9, irr=.7), 1, 2, ('journalier', 'port'), 5, 'pierre'),
         *((lambda: bloc(0, -20, 62, 28, 42, 310, .1, .88, irr=.6), 1, 0, ('mineur', 'port'), 3, m) for m in 'ABCDE'))      # le rocher, le côté, la forme de la bosse, qui la frappe, en combien de coups, ce qu'on y trouve
@functools.lru_cache(None)
def hote(n):
    """le rocher sans sa bosse, et l'endroit de celle-ci"""
    f, s, g, _, _, mat = SCENE[n]; b = f(); return R.rocher([b], 33+min(n, 3), taille=TAILLE, tons=R.MATIERES[mat][0]), R.miner(b, s)
def duree(n): return coups(SCENE[n][4])[-1]+REPOS+34
def etape(im, n, x, y, t, qui=True):
    """le rocher n de la scène, le pied en (x, y), à l'instant t, et celui qui le frappe"""
    _, s, g, (me, ou_), nb, mat = SCENE[n]; f = R.forme(g); roc, veine, _ = R.MATIERES[mat]; r, (a, q) = hote(n); C = coups(nb); e = t-C[-1]-1; X, Y = x+a, y+q; fx, fy = R.fente(f, s); dt = next((t-c for c in C if 0 <= t-c < 4), None); tr = 0 if dt is None else TREMBLE[dt]
    def copeaux(devant):      # en l'air ils passent devant ; retombés, ils restent sous les pierres
        for c in C:
            if (e < 0 or t-c < 7) == devant: B.copeaux(im, X+fx, Y+fy-3, -s, t-c+1 if t > c else -1, c+n, [roc[1], roc[2], roc[3], veine[4]])
    im.alpha_composite(r, (x-TAILLE[2], y-TAILLE[3]))
    if e < 0: R.poser_bosse(im, X+tr*s, Y, g, s, sum(t > c for c in C)/(nb-1) if nb > 1 else 0., mat)
    else:
        P, chocs = [R.debout(f, TALON)], []
        for i in CASCADE:
            L, c = chute(f, i); p = L[min(e, len(L)-1)]; chocs.append((e-c, L[c][2][0], L[c][2][1]+7))
            if e < REPOS+6*ORDRE.index(i): P.append((i, *p[:2], (p[2][0]+tr*.6, *p[2][1:]) if p[0] == 0 else p[2])); p[2][1] > 7 and ombre(im, X+s*p[2][0], Y+p[2][1]+4, 9)
        souffle(im, X, Y, s, chocs); miettes(im, X, Y, s, chocs, mat); copeaux(False); im.alpha_composite(R.tas(f, s, tuple(sorted(P)), mat=mat), (X-R.BOSSE[2], Y-R.BOSSE[3]))
    if qui: ux, uy = R.place_mineur(X, Y, g, s); im.alpha_composite(A.ombre(), (ux-9, uy-2)); im.alpha_composite(B.pose(lui(t, nb), -s, me, ou_, 'pioche', plante=0 if e >= 0 else 3), (ux-B.X0, uy-B.SOL))
    copeaux(True)
    if dt is not None and dt < 2: etincelle(im, X+fx, Y+fy, dt)
def film(w, plan, a=0, b=None, Z=2, h=166):
    """la scène : plan = (le rocher, son pied, son retard)"""
    fond = R.terre(w, h, 7); F = []; fin = max(duree(n)+d for n, _, d in plan)
    for i in range(a, b or fin):
        im = fond.copy()
        for n, x, dec in plan: etape(im, n, x, 121, max(0, min(duree(n)-1, i-dec)))
        F.append(im.resize((w*Z, h*Z), 0))
    return F
def cycle():
    """la bosse, du premier coup au retour"""
    K = 3; l, h = 144, 144; noms = ('prête', 'deux coups', 'ça dégringole', 'par terre', 'ramassé', 'elle revient', 'prête'); im = R.terre(l*7, h*3, 9); T = []
    for n in range(3):
        _, s, g, _, nb, _ = SCENE[n]; c = coups(nb)
        for i, nom in enumerate(noms):
            x, y = i*l+l//2-(18, -24, 34)[n], n*h+98; T.append((i*l+l//2, 2, nom, 20)) if not n else None; o = Image.new('RGBA', (400, 300))
            if i == 5: r, (a, q) = hote(n); o.alpha_composite(r, (200-TAILLE[2], 180-TAILLE[3])); R.poser_bosse(o, 200+a, 180+q, g, s, 'revient')
            else: etape(o, n, 200, 180, (0, c[1]+12, c[-1]+16, c[-1]+REPOS-4, duree(n), 0, 0)[i], qui=i < 4)
            X, Y = 200-x, 180-y; im.alpha_composite(o.crop((X+i*l, Y+n*h, X+i*l+l, Y+n*h+h)), (i*l, n*h))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(A.D, 'rochers-morceaux.png'))
def minerai():
    """les couleurs du minerai, à choisir : la bosse prête, fendue, qui tombe, par terre"""
    K = 3; l, h = 144, 138; im = R.terre(l*4, h*5, 9); T = []; c = coups(3)
    for j, m in enumerate('ABCDE'):
        for i, t in enumerate((0, c[1]+12, c[2]+14, c[2]+REPOS-4)):
            o = Image.new('RGBA', (400, 300)); etape(o, 3+j, 200, 180, t); x, y = i*l+54, j*h+96; im.alpha_composite(o.crop((200-54, 180-96, 200-54+l, 180-96+h)), (i*l, j*h))
        T.append((10, j*h+4, m, 30))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(A.D, 'minerai-choix.png'))
    F = film(144*5, [(3+j, 48+144*j, 0) for j in range(5)], h=160); [A.ecrit(i, [(48+144*j, 4, m, 26) for j, m in enumerate('ABCDE')], 2) for i in F]; outils.gif('minerai-choix.gif', F, 50, 18)
if __name__ == '__main__':
    if 'cycle' in sys.argv: cycle()
    elif 'minerai' in sys.argv: minerai()
    elif 'verifie' in sys.argv: print('au pire, une pierre entre dans une autre de (pixels), pendant (images) :', {f: verifie(f) for f in range(len(R.FORMES))})
    elif 'lent' in sys.argv: c = coups(3); outils.gif('coup-de-pioche-lent.gif', film(300, ((0, 50, 0), (1, 254, 0)), c[1]-3, c[2]+48, 3), 130, 18)
    else: outils.gif('coup-de-pioche.gif', film(420, ((0, 50, 0), (1, 236, 12), (2, 312, 4))), 50, 18)      # les couleurs se prennent dans 18 images : la poussière ne dure pas
