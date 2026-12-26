"""L'excroissance refaite : un assemblage de vraies pierres, soudées par les veines blanches. Ce qui tombe est ce qu'on voyait, aucune pierre n'apparaît. Trois façons de la casser, sur le même rocher, pour choisir :
A coup par coup (chaque coup décroche des pierres), B l'éboulement (deux coups ouvrent les veines, au troisième tout s'écroule), C elle bascule d'un bloc comme l'arbre et se sépare en touchant le sol.
`python3 scripts/dessin/casses.py` → art/patrons/casses.gif ; `… casses.py lent` → casses-lent.gif"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, carrier as K, outils, rochers as R
from rochers import N, ROC, VEINE, bloc
COUPS, CASSE, G_ = K.COUPS, K.CASSE, .8; TAILLE = (150, 190, 75, 112); G0 = 5
# ─── la forme : une coque, et le milieu de chaque pierre (vers celui qui frappe, vers nous, vers le haut). Une pierre = tout ce qui est plus près de son milieu que des autres ───
COQUE = np.vstack((bloc(1, 0, 32, 10, 25, 41, .1, .84, irr=.7)['p'], (0, 0, -1, 0)))
GERMES = np.array(((-10, -1, 3), (7, 1, 5.5), (10, -.5, 18), (-4, 1, 12), (-5, -1, 22.5)), float); TALON, BAS, HAUT, COEUR, CIME = range(5); TOUTES = (0, 1, 2, 3, 4)
def pierre(i):
    """les plans d'une pierre : ceux de la coque, et un entre elle et chaque voisine"""
    d = np.delete(GERMES, i, 0)-GERMES[i]; l = np.linalg.norm(d, axis=1); return np.vstack((COQUE, np.column_stack((d/l[:, None], (np.delete((GERMES**2).sum(1), i)-(GERMES[i]**2).sum())/2/l))))
@functools.lru_cache(None)
def points(i):
    """la pierre en points : pour savoir où elle touche le sol"""
    x, y, z = np.meshgrid(np.arange(-17, 19), np.arange(-9, 10), np.arange(0, 30), indexing='ij'); q = np.stack((x, y, z), -1).reshape(-1, 3).astype(float); p = pierre(i); return q[(q @ p[:, :3].T <= p[:, 3]).all(1)]
@functools.lru_cache(None)
def centre(i): return points(i).mean(0)
def bords(p):
    """pour chaque point : à quelle distance est la pierre voisine la plus proche, puis la suivante ; et laquelle"""
    d = ((p[..., None, :]-GERMES)**2).sum(-1); o = np.argsort(d, -1); a = np.take_along_axis(d, o, -1); l = np.linalg.norm(GERMES[o[..., 1:3]]-GERMES[o[..., :1]], axis=-1); e = (a[..., 1:3]-a[..., :1])/2/l; return e[..., 0], e[..., 1], o[..., 0], o[..., 1]
def tache(p, k=0): return np.sin(p[..., 0]*.9+p[..., 2]*.35+k)+np.sin(p[..., 2]*1.1-p[..., 1]*.8+k*2)+np.sin(p[..., 1]*1.3+p[..., 0]*.4+k*3)      # un bruit doux, attaché à la pierre
BRINS = [(lambda n: n/np.linalg.norm(n))(np.array(n, float)) for n in ((.6, .3, .7), (.8, -.5, .5), (-.5, .4, .8), (.62, .7, .35), (.9, .3, .3))]; DECALE = np.array((99, 1.5, 1.5, 99, 1.5))      # dans chaque pierre, une veine fine la traverse (99 : aucune)
def peau(ouvert=(), assemble=False):
    """la texture : la roche ; du blanc le long des joints ; sur une face cassée, la pierre fraîche et un reste de veine. ouvert : les joints (paires) déjà fendus"""
    def f(p, t, g, b):
        q = b['droit'](p) if 'droit' in b else p; e, e2, i, j = bords(q); t = np.clip(t, 0, 4); n = tache(q); large = 1.15+.35*n; brin = R.groupes(abs(((q-GERMES[i])*np.array(BRINS)[i]).sum(-1)+n*.45+DECALE[i]) < np.where(e < .3, .8, .45))
        blanc = np.where(t > 1, 9, 8); r = np.where(R.groupes(e < large) | brin, blanc, t); casse = (e < .3) & (not assemble)
        r = np.where(casse, np.where((e2 < .8) | brin, blanc, np.clip(t, 1, 3)), r)
        for a, c in ouvert:
            m = ((i == a) & (j == c)) | ((i == c) & (j == a)); s = i == a; r = np.where(m & (e < 1.2) & ((s != np.roll(s, -1, 0)) | (s != np.roll(s, -1, 1))), 10, r)
        return r
    return R.ROCHE[0], f
@functools.lru_cache(None)
def place(): return R.miner(K.SCENE[0][0](), 1, 0, G0)[1]
def tourne(a, z=0.):
    """basculer vers nous de a degrés, puis tourner à plat de z degrés"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); u, v = math.cos(math.radians(z)), math.sin(math.radians(z)); return np.array(((u, -v, 0), (v, u, 0), (0, 0, 1))) @ np.array(((1, 0, 0), (0, c, s), (0, -s, c)))
def corps(plans, T, o, vers, **k):
    """un bloc tourné par T autour de o, puis mené en `vers` (tout est compté depuis le pied de la bosse) ; sa texture le suit"""
    x, y = place(); n = plans[:, :3] @ T.T; droit = lambda P: (P-vers) @ T+o; ici = (x, y, 0)
    return dict(p=R.cote(np.column_stack((n, plans[:, 3]-plans[:, :3] @ o+n @ vers)), 1, x, y), z=-60, ici=ici, s=1, droit=droit, **k)
def ancre(L):
    """où est chaque point sur l'image de la bosse au repos, selon la pierre à laquelle il appartient"""
    def f(P, I):
        u, v = np.zeros(I.shape), np.zeros(I.shape)
        for k, b in enumerate(L): q = b['droit'](P-np.array(b['ici'])); m = I == k; u[m] = (q[..., 1]+b['ici'][1]-q[..., 2]+112)[m]; v[m] = (q[..., 0]+b['ici'][0]+75)[m]
        return u, v
    return f
@functools.lru_cache(4096)
def tas(L):
    """des pierres, chacune (laquelle, basculée de, tournée de, où est son milieu), dessinées ensemble : celle de devant cache les autres"""
    B_ = [corps(pierre(i), tourne(a, z), centre(i), np.array(vers), roche=peau()) for i, a, z, vers in L]; return R.rocher(B_, 33, taille=TAILLE, usure=0, eclats=0, ancre=ancre(B_))
@functools.lru_cache(None)
def dessous(i, a, z): return -float(((points(i)-centre(i)) @ tourne(a, z).T)[:, 2].min())
@functools.lru_cache(None)
def entiere(etat):
    """la bosse : 0 intacte, 1 fendue de l'entaille au cœur, 2 fendue partout"""
    J = ((), ((1, 2), (1, 3), (2, 3)), tuple((a, c) for a in TOUTES for c in TOUTES if a < c))[etat]; b = corps(COQUE, np.eye(3), np.zeros(3), np.zeros(3), roche=peau(J, True)); return R.rocher([b], 33, taille=TAILLE, usure=0, eclats=0)
@functools.lru_cache(None)
def hote():
    """le rocher seul, avec les veines qui y entrent"""
    return R.rocher(R.miner(K.SCENE[0][0](), 1, 0, G0)[0][:1], 33, taille=TAILLE)
@functools.lru_cache(None)
def coche_():
    """là où la veine atteint le bord, du côté du carrier : l'endroit à frapper"""
    px = entiere(0).load(); x, y = place(); L = []
    for Y in range(-24, -3):
        X = next(i for i in range(149, 0, -1) if px[i, 112+y+Y][3] and px[i, 112+y+Y] != N)
        if any(px[X-i, 112+y+Y] in VEINE[3:] for i in range(3)): L.append((abs(Y+9), X-75-x, Y))
    return min(L)[1:]
def coche(im, l=5):
    px = im.load(); X, Y = coche_(); x, y = place(); X += 75+x; Y += 112+y
    for i in range(l+2):
        for d in (-1, 0, 1, 2):
            q = X-i, Y+d+(i > 2)
            if px[q][3] and (px[q] != N or 0 < i): px[q] = N if i < l and (d == 0 or d == 1 and i < l-2) else VEINE[4 if d < 1 else 3]
    return im
# ─── la chute d'une pierre : elle glisse, bascule sur l'arête de celle de dessous, tombe, rebondit un peu, s'arrête à plat sur sa face ───
def chute(i, dep, but, z=0., tours=1, duree=13, saut=0., marche=()):
    """à chaque image depuis le choc : (basculée, tournée, son milieu), et l'image où elle touche le sol. marche : (jusqu'où vers nous, à quelle hauteur) elle est encore portée"""
    c = centre(i); L = [(0., 0., tuple(c))]*dep; h, v, choc = c[2], saut, None; n = 0; fin = 90.*tours
    while n < 40:
        n += 1; u = min(1, n/duree); p = 1-(1-u)**1.7; a = fin*min(1, max(0, u*1.18-.08))**1.25; y = c[1]+(but[1]-c[1])*p; x = c[0]+(but[0]-c[0])*p; sol = next((k for j, k in marche if y < j), 0.); v -= G_; h += v; m = sol+dessous(i, round(a/3)*3., round(z*u))
        if h <= m:
            if sol == 0 and choc is None and v < -1.5: choc = len(L)
            v = -v*.28 if v < -2.2 else 0.; h = m
        L.append((round(a/3)*3., float(round(z*u)), (round(x*2)/2, round(y*2)/2, round(h*2)/2)))
    return L, choc
SENS = {HAUT: ((8, 29), -12, 14), CIME: ((-19, 19), 12, 13), COEUR: ((-3, 15), -7, 11), BAS: ((19, 13), 9, 10)}      # où chacune s'arrête, de combien elle tourne, en combien d'images
def lance(i, dep, saut=.6, marche=()): b, z, d = SENS[i]; return chute(i, dep, b, z, 1, d, saut, marche)
@functools.lru_cache(None)
def programme(v):
    """la version v : pour chaque pierre, l'instant du coup qui la décroche et sa chute"""
    if v == 'A': return {HAUT: (0, *lance(HAUT, 1, 1.2, ((12, 11),))), CIME: (1, *lance(CIME, 2, 1., ((7, 16),))), BAS: (2, *lance(BAS, 1)), COEUR: (2, *lance(COEUR, 4, .4))}
    return {BAS: (2, *lance(BAS, 2, .3)), COEUR: (2, *lance(COEUR, 4, .2)), HAUT: (2, *lance(HAUT, 5, .2, ((7, 9),))), CIME: (2, *lance(CIME, 8, .2, ((6, 12),)))}
def angles():
    a, w, L = 0., .35, []
    while a < 90: L.append(a); w += 1.2*math.sin(math.radians(a+13)); a += w
    return L+[90, 87, 86, 88, 90]
ANGLES = angles(); TOUCHE = ANGLES.index(90); OUVRE = TOUCHE+3; PIVOT = np.array((0, 5.5, 0)); ECART = {HAUT: (-1, 7, -13), CIME: (-13, -5, 16), COEUR: (0, -2, -5), BAS: (12, 2, 9)}
def penchee(e):
    """C : les quatre pierres tournent ensemble autour de l'arête du bas, puis s'écartent"""
    a = ANGLES[min(e, len(ANGLES)-1)]; T = tourne(a); u = 1-math.exp(-max(0, e-OUVRE)/2.2); L = []; bas = -min(((points(i)-PIVOT) @ T.T)[:, 2].min() for i in SENS)
    for i in sorted(SENS):
        c = (centre(i)-PIVOT) @ T.T+PIVOT; dx, dy, z = ECART[i]; z = float(round(z*u)); h = c[2]+bas if e < OUVRE else dessous(i, a, z)
        L.append((i, a, z, (round((c[0]+dx*u)*2)/2, round((c[1]+dy*u)*2)/2, round(h*2)/2)))
    return L
FIN = CASSE+50; TOTAL = FIN+24; ORDRE = (HAUT, BAS, COEUR, CIME)
def miettes(im, X, Y, chocs):
    """trois petits cailloux sautent à chaque choc ; ils passent derrière les pierres, jamais dessus"""
    r = random.Random(7)
    for e, cx, cy in chocs:
        for m in range(3):
            u = r.choice((-1, 1))*r.uniform(1.2, 2.8), r.uniform(.2, 1.4), r.uniform(2, 3.4); vie = r.randint(16, 34); s_ = min(e, u[2]*2/G_)
            if 0 <= e < vie: K.caillou(im, X+cx+u[0]*s_, Y+cy+u[1]*s_-max(0, u[2]*s_-G_*s_*s_/2), m)
def scene(im, v, x, y, t, qui=True):
    """le rocher, son pied en (x, y), à l'instant t, selon la version v"""
    a, q = place(); X, Y = x+a, y+q; fx, fy = coche_(); o = (x-75, y-112); dt = next((t-c for c in COUPS if 0 <= t-c < 4), 9); tr = 0 if dt > 3 else K.TREMBLE[dt]; n = sum(t > c for c in COUPS); L = [(TALON, 0., 0., tuple(centre(TALON)))]; bouge = v == 'A' and n or n > 2; chocs = []
    def copeaux(devant):      # en l'air ils passent devant ; retombés, ils restent sous les pierres
        for c in COUPS:
            if (not bouge or t-c < 7) == devant: B.copeaux(im, X+fx, Y+fy-3, -1, t-c+1 if t > c else -1, c, [ROC[1], ROC[2], ROC[3], VEINE[4]])
    im.alpha_composite(hote(), o)
    if not bouge: im.alpha_composite(coche(entiere(n).copy(), 5 if n else 4), (o[0]+tr, o[1]))
    else:
        if v == 'C': P = penchee(t-CASSE-1); chocs = [(t-CASSE-1-TOUCHE, -8, 30), (t-CASSE-1-TOUCHE, 10, 28)]
        else:
            P = []
            for i, (k, F, c) in programme(v).items():
                e = t-COUPS[k]-1; j = F[min(e, len(F)-1)] if e >= 0 else F[0]; P.append((i, *(j if e >= 0 else (0., 0., tuple(centre(i)+(tr*.6, 0, 0))))))
                if c is not None: f = F[c][2]; chocs.append((e-c, f[0], f[1]+7))
        L += [p for p in P if t < FIN+5*ORDRE.index(p[0])]
        if v == 'C' and t-CASSE-1 < OUVRE: a_ = math.sin(math.radians(ANGLES[max(0, t-CASSE-1)])); K.ombre(im, X, Y+5+15*a_, 17)
        else:
            for i, b, z, (cx, cy, cz) in L:      # l'ombre de ce qui est tombé
                if i and cy > 7: K.ombre(im, X+cx, Y+cy+4, 9)
        miettes(im, X, Y, chocs); copeaux(False)
        im.alpha_composite(tas(tuple(sorted(L))), o)
    if qui:
        ux, uy = X+fx+B.portee('pioche')-3, Y+fy+15; im.alpha_composite(A.ombre(), (ux-9, uy-2)); im.alpha_composite(B.pose(K.lui(t), -1, 'carrier', 'montagnes', 'pioche', plante=0 if (n and v == 'A') or t > CASSE else 3), (ux-B.X0, uy-B.SOL))
        copeaux(True)
    if dt < 2: K.etincelle(im, X+fx, Y+fy, dt)
def film(a=0, b=TOTAL, quoi='ABC', Z=3):
    w, h = 136, 160; fond = R.terre(w*len(quoi), h, 7); F = []
    for t in range(a, b):
        im = fond.copy()
        for i, v in enumerate(quoi): c = Image.new('RGBA', (400, 300)); scene(c, v, 200, 150, t); im.alpha_composite(c.crop((200-48, 150-104, 200-48+w, 150-104+h)), (i*w, 0))
        im = im.resize((im.width*Z, h*Z), 0); A.ecrit(im, [(i*w+w//2, 2, v, 26) for i, v in enumerate(quoi)], Z) if len(quoi) > 1 else None; F.append(im)
    return F
if __name__ == '__main__':
    if 'lent' in sys.argv: outils.gif('casses-lent.gif', film(COUPS[0]-3, CASSE+44), 120, 18)
    else: outils.gif('casses.gif', film(), 50, 18)
