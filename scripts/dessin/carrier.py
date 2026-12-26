"""Le coup de pioche : la pierre casse le long de ses veines. Trois coups comme pour un chêne : la veine s'ouvre de l'entaille au nœud, puis partout, puis les morceaux tombent.
Le carrier fait le coup de hache tel quel (`bucheron.py`), rien n'est dessiné pour lui. Un morceau est un volume : on le tourne, on le pose, on le redessine ; la lumière reste en haut à droite.
`python3 scripts/dessin/carrier.py` → art/patrons/coup-de-pioche.gif ; `… carrier.py lent` → coup-de-pioche-lent.gif ; `… carrier.py cycle` → rochers-morceaux.png"""
import sys; sys.dont_write_bytecode = True
import functools, itertools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, outils, rochers as R
from rochers import N, ROC, VEINE, bloc
# où va chaque morceau : (quand il part, combien d'images il met, de combien il avance vers le carrier et vers nous, la face de cassure sur laquelle il se pose : None reste d'aplomb)
CHUTE = {3: (1, 5, 5, 1, None), 0: (1, 8, 7, 17, 0), 1: (3, 9, -5, 20, 1)}
def sommets(p):
    """les coins d'un bloc, d'après ses faces"""
    L = []
    for t in itertools.combinations(range(len(p)), 3):
        m = p[list(t)]
        if abs(np.linalg.det(m[:, :3])) < 1e-4: continue
        q = np.linalg.solve(m[:, :3], m[:, 3])
        if (p[:, :3] @ q <= p[:, 3]+1e-3).all(): L.append(q)
    return np.array(L)
@functools.lru_cache(None)
def piece(g, k): p = np.vstack((R.bloc_a_casser(g), R.coupes(k), (0, 0, -1, 0))); v = sommets(p); return p, v, v.mean(0)
def tour(a): c, s = math.cos(a), math.sin(a); return np.array(((c, 0, s), (0, 1, 0), (-s, 0, c)))
def pose_finale(k):
    """l'angle qui met la face de cassure à plat sur le sol"""
    f = CHUTE[k][4]
    if f is None: return 0
    n = R.coupes(k)[f]; return next(a for a in np.linspace(-math.pi, math.pi, 1441) if (tour(a) @ n[:3])[2] < -.99999)
@functools.lru_cache(None)
def dessine(g, k, s, a):
    """le morceau k tourné de a, le milieu au milieu de l'image ; et la hauteur de son milieu quand il touche le sol"""
    p, v, c = piece(g, k); M = tour(a); haut = np.array((0, 0, 24.)); q = p.copy(); q[:, :3] = p[:, :3] @ M.T; q[:, 3] += q[:, :3] @ haut-p[:, :3] @ c
    return R.rocher([R.morceau(R.cote(q, s, 0, 0), 0, 0, s, g=g, fendu=0, coupes=R.coupes(k), tour=(M, c, haut))], g+k, taille=(64, 64, 32, 56)), -((v-c) @ M.T)[:, 2].min()
def ou(g, k, t):
    """t images après le dernier coup : (avance, vers nous, hauteur du milieu, angle, posé ?)"""
    t0, n, dx, dy, _ = CHUTE[k]; u = min(1, max(0, (t-t0)/n)); a = round(pose_finale(k)*u**1.3, 3); c = piece(g, k)[2]; z = dessine(g, k, 1, a)[1]; r = t-t0-n
    saut = 3*math.sin(math.pi*u)*(1-u)+(2 if 0 < r < 3 and k != 3 else 0); return c[0]+dx*u, c[1]+dy*u, max(z, c[2]+(z-c[2])*u*u)+saut, a, r
def ombre(im, x, y, l):
    o = Image.new('RGBA', im.size); ImageDraw.Draw(o).ellipse((x-l, y-l*.4, x+l+2, y+l*.4), fill=(0, 0, 0, 90)); im.alpha_composite(o)
def poussiere(im, x, y, t, g):
    """là où une pierre touche le sol"""
    if not 0 <= t < 8: return
    r = random.Random(g); o = Image.new('RGBA', im.size); d = ImageDraw.Draw(o)
    for k in range(7): a = math.pi*2*k/7+r.uniform(-.3, .3); l = r.uniform(3, 5)*(1-t/9); X, Y = x+math.cos(a)*(11+t*1.5), y+math.sin(a)*(4+t*.5)-t*.6; d.ellipse((X-l, Y-l*.75, X+l, Y+l*.75), fill=A.hx(r.choice(('a8a490', '928e7c', 'bcb8a6')), 190-t*18))
    im.alpha_composite(o)

COUPS = [5+B.IMPACT+len(B.COUP)*k for k in range(3)]; CASSE = COUPS[2]; FIN = CASSE+44; TOTAL = FIN+14; TREMBLE = (1, -1, 1, 0)
SCENE = ((lambda: bloc(0, -20, 60, 28, 46, 303, .1, .88, irr=.6), 1, 5, ('carrier', 'montagnes')), (lambda: bloc(0, -22, 52, 30, 58, 402, .12, .84, irr=.7), -1, 9, ('carrier', 'montagnes')), (lambda: bloc(0, -20, 70, 28, 38, 21, .08, .9, irr=.7), 1, 12, ('journalier', 'port')))
@functools.lru_cache(None)
def rocher(n, etat, tremble=0):
    f, s, g, _ = SCENE[n]; b, (a, q) = R.miner(f(), s, etat, g, tremble=tremble*s); im = R.rocher(b, 33+n, taille=(150, 130, 75, 112))
    return (R.entaille(im, 75+a+tremble*s, 112+q, g, s, (4, 5, 5)[etat]) if etat < 3 else im), a, q
def etape(im, n, x, y, t, qui=True):
    """le rocher n de la scène, le pied en (x, y), à l'instant t, et celui qui le frappe"""
    f, s, g, (me, ou_) = SCENE[n]; etat = sum(t >= c for c in COUPS[:2]); k = next((t-c for c in COUPS if 0 <= t-c < 4), None); casse = t > CASSE; r, a, q = rocher(n, 3 if casse else etat, 0 if k is None or casse else TREMBLE[k]); D = []
    im.alpha_composite(r, (x-75, y-112)); X, Y = x+a, y+q
    if casse:
        for m in CHUTE:
            dx, dy, z, an, pose = ou(g, m, t-CASSE)
            if t < FIN+4*list(CHUTE).index(m): D.append((dy+z*.1, lambda m=m, dx=dx, dy=dy, z=z, an=an: im.alpha_composite(dessine(g, m, s, an)[0], (round(X+s*dx)-32, round(Y+dy-z)-56+24))))
            D.append((dy-30, lambda dx=dx, dy=dy, pose=pose, m=m: (t < FIN+4*list(CHUTE).index(m) and ombre(im, X+s*dx, Y+dy+2, 9), poussiere(im, X+s*dx, Y+dy+3, pose, g*7+m))))
    if qui:
        ux, uy = R.place_mineur(X, Y, g, s); nom = lui(t); D.append((uy-Y, lambda: (im.alpha_composite(A.ombre(), (ux-9, uy-2)), im.alpha_composite(B.pose(nom, -s, me, ou_, 'pioche'), (ux-B.X0, uy-B.SOL)))))
    for _, d in sorted(D, key=lambda v: v[0]): d()
    fx, fy = R.fente(g, s)[:2]
    for c in COUPS: B.copeaux(im, X+fx, Y+fy-3, -s, t-c, c+n, [ROC[1], ROC[2], ROC[3], VEINE[4]])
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
    elif 'lent' in sys.argv: outils.gif('coup-de-pioche-lent.gif', film(300, ((0, 50, 0), (1, 254, 0)))[COUPS[1]-3:FIN+4], 130)
    else: outils.gif('coup-de-pioche.gif', film(420, ((0, 50, 0), (1, 236, 12), (2, 312, 24))), 50)
