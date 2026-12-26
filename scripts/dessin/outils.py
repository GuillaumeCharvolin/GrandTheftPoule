"""Ce qu'on tient en main (la place « outils / armes ») : une COUCHE à part, que le corps ignore (26/12).
Le corps n'a jamais de mains : elles sont deux pièces à part, comme l'objet. En marche, elles suivent la manche.
Une animation par outil (`GESTES`), la même pour tous les habits : décrite UNE fois en volume (devant, à droite, en haut), puis projetée dans les 8 directions.
Le corps participe en pivotant : on reprend ses vues tournées d'un huitième de tour, sans rien dessiner de plus. Une seule animation pour marcher.
python3 outils.py -> art/patrons/gestes-1.gif à gestes-3.gif (tous les outils), outils-marche.gif (et -lente)"""
import sys; sys.dont_write_bytecode = True
import os
from math import cos, sin, radians
import numpy as np
import lambda_ as L, protections as P, combattants as CO, tenues8 as U
from PIL import Image, ImageDraw
hx, N, gam = P.hx, P.N, P.gam
W, H, DX, DY = 84, 76, 26, 18                                                   # plus grand que le personnage seul : l'objet dépasse
# --- les objets : une seule fois chacun, debout, en formes (u : le long du manche depuis la main, w : vers le tranchant) ---
FIXE = {'b': gam('c08c50 8c5a2c 5a3416'), 'c': gam('8a4a20 6a3414 442008'), 'o': gam('ffe070 ffa800 b06a00'), 'f': gam('f4f8fc b4bcc8 687080'), 'r': gam('ff6a50 d02c20 801410'), 'n': gam('f4ecd8 d0c4a4 a09070')}
MATIERE = {1: gam('f0c880 cc9654 a06c34 6c4420'), 2: gam('b4a898 8c8074 645a50 443c36'), 3: gam('ffffff c4d4e4 8098b4 4c6080')}      # m : bois veiné, pierre mouchetée, fer poli
def barre(u0, u1, a=-1, b=1): return [(u0, a), (u1, a), (u1, b), (u0, b)]
OBJETS = {
 'hache': [('b', barre(-6, 13)), ('m', [(7, -2), (12, -2), (12, 1.4), (15, 5), (15, 6.6), (4, 6.6), (4, 5), (7, 1.4)]), ('M', [(4, 5.4), (15, 5.4), (15, 6.6), (4, 6.6)])],
 'pioche': [('b', barre(-6, 13)), ('m', [(12, -2), (14, -2), (14, 2), (12.6, 5), (10, 7.4), (8.4, 7), (10.4, 4), (11, 1.6), (11, -1.6), (11, -3.4), (12, -4), (13, -3.4), (14, -2)])],
 'marteau': [('b', barre(-5, 10)), ('m', barre(8, 13, -3, 5)), ('M', barre(8, 13, 4, 5))],
 'faux': [('b', barre(-9, 17)), ('m', [(16, -2), (18, -2), (18, 5), (16, 9), (11.4, 12), (13.4, 8.4), (14.4, 5), (15, 2)]), ('M', [(11.4, 12), (13.4, 8.4), (14.4, 5), (15, 2), (15.8, 2), (15.4, 5), (14.4, 9)])],
 'serpe': [('b', barre(-3, 4)), ('m', [(4, -1), (6, -2), (10, -2), (13, 1), (13, 5), (10, 8), (7.6, 8), (10, 5), (10.4, 3), (9, 1), (6, 1), (4, 1)])],
 'canne': [('b', barre(-4, 19, 0, 1)), ('c', barre(-5, 5)), ('b', [(17, 0), (20, 1), (20, 5), (19, 5), (18, 1)]), ('m', barre(19, 21, 4, 6))],
 'houlette': [('b', barre(-9, 13)), ('m', [(12, -1), (16, -1), (18, 1), (18, 5), (16, 7), (12.6, 7), (12.6, 5), (15, 5), (16, 4), (16, 2.4), (15, 1), (12, 1)])],
 'pelle': [('b', barre(-8, 9)), ('m', [(8, -2), (9, -3), (16, -3), (17, -2), (17, 2), (16, 3), (9, 3), (8, 2)])],
 'louche': [('b', barre(-4, 8)), ('m', [(15, -4), (15, 4), (12, 4.6), (9, 3), (7.4, 1), (7.4, -1), (9, -3), (12, -4.6)]), ('c', [(14.4, -2.6), (14.4, 2.6), (12, 2.6), (11, 1), (11, -1), (12, -2.6)])],
 'aiguille': [('f', barre(-5, 13)), ('f', [(-8, 0), (-5, -1), (-5, 1)]), ('f', [(12, -2), (15, -2), (17, 0), (15, 2), (12, 2)]), ('r', barre(13, 15, -.5, .5)), ('r', [(13, 0), (15, 0), (14, 5), (8, 7), (2, 5), (2, 4), (8, 5.6), (13, 4)])],
 'épée': [('o', barre(-4, -2)), ('c', barre(-2, 2)), ('f', [(3, -1), (15, -1), (17, 0), (17, .4), (15, 1), (3, 1)]), ('o', barre(2, 4, -4, 4))],
}
OBJETS['aiguille au travail'] = [('f', barre(-6, 9)), ('f', [(13, 0), (9, -1), (9, 1)]), ('f', [(-5, -2), (-8, -2), (-10, 0), (-8, 2), (-5, 2)]), ('r', barre(-8, -6, -.5, .5))]      # la pointe devant, le chas derrière
CORDE = lambda u, v: [('n', barre(u, u+1, -2, 2)), ('n', barre(v, v+1, -2, 2))]      # la pierre est irrégulière, liée au manche
PIERRE = {'hache': [('b', barre(-6, 13)), ('m', [(8, -3), (11, -3), (12, 1), (14, 4), (13, 6), (11, 6), (10, 7), (7, 7), (5, 5), (7, 1)])]+CORDE(7, 10),
          'pioche': [('b', barre(-6, 13)), ('m', [(14, -3), (15, 1), (13, 5), (9, 8), (9, 6), (10, 3), (10, -3), (11, -5), (13, -5)])]+CORDE(10, 12), 'marteau': [('b', barre(-5, 10)), ('m', [(8, -3), (13, -4), (14, 0), (13, 5), (9, 6), (7, 3), (7, -2)])]+CORDE(8, 11)}
METIERS = {'bûcheron': 'hache', 'carrier': 'pioche', 'mineur': 'pioche', 'outilleur': 'marteau', 'armurier': 'marteau', 'fermier': 'faux', 'herboriste': 'serpe', 'pêcheur': 'canne', 'berger': 'houlette', 'meunier': 'pelle', 'tavernier': 'louche', 'tisserand': 'aiguille',
           **{x: 'épée' for x in ('roi', 'capitaine', 'chevalier', 'garde', 'chef de bande', 'bandit')}}
def dessin(objet, palier, cote, angle, serre=1, long=1):
    """l'objet : {(x, y): couleur}, (0, 0) = le coin haut gauche de la main qui le tiendrait ; cote : le tranchant à gauche (-1) ou à droite (1) ; la lumière vient toujours d'en haut à droite"""
    a = radians(angle); Z, R = 8, 26; l = {}; pts = np.zeros((R*2*Z, R*2*Z), 'uint8'); F = PIERRE.get(objet) if palier == 2 else None; F = F or OBJETS[objet]
    for k, (_, poly) in enumerate(F, 1):
        im = Image.new('L', (R*2*Z, R*2*Z)); p = [(u*long, w*serre if abs(w) > 1 else w) for u, w in poly]
        ImageDraw.Draw(im).polygon([((R+cote*(w*cos(a)+u*sin(a)))*Z-.5, (R-(u*cos(a)-w*sin(a)))*Z-.5) for u, w in p], fill=1); pts[np.asarray(im) > 0] = k
    for y in range(R*2):
        for x in range(R*2):
            n = np.bincount(pts[y*Z:y*Z+Z, x*Z:x*Z+Z].ravel(), minlength=len(F)+1)
            if n[1:].sum() >= Z*Z*.5: l[x-R+1, y-R+1] = F[int(n[1:].argmax())][0]
    g = lambda w: l.get(w, '').lower(); m = [w for w in l if g(w) == 'm']; o = {}
    if m: x0, x1, y0, y1 = min(w[0] for w in m), max(w[0] for w in m), min(w[1] for w in m), max(w[1] for w in m); cx, cy, rx, ry = (x0+x1)/2, (y0+y1)/2, max(1, (x1-x0)/2), max(1, (y1-y0)/2)
    for (x, y), c in l.items():
        k = c.lower()
        if k == 'm':
            d = .5*(x-cx)/rx-.6*(y-cy)/ry; t = 0 if d > .55 else 1 if d > .05 else 2 if d > -.5 else 3
            if palier == 3: t = 0 if c == 'M' or x+y == round(cx+cy) else min(t, 2)
            elif (x*7+y*13+x*y) % 5 == 0 if palier == 2 else (x-y) % 3 == 0: t = min(3, t+1)
            o[x, y] = MATIERE[palier][t]
        elif k in 'bcf': o[x, y] = FIXE[k][0 if (cote*(x-.5)*cos(a)+(y-.5)*sin(a))*(1 if cote*cos(a)-sin(a) > .01 else -1) > 0 else 1]      # une moitié claire, l'autre plus sombre, sur toute la longueur
        else: clair, sombre = g((x+1, y)) != k or g((x, y-1)) != k, g((x-1, y)) != k or g((x, y+1)) != k; o[x, y] = FIXE[k][0 if clair and not sombre else 2 if sombre and not clair else 1]
    for x, y in list(o):
        for w in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if w not in o and (x, y) in l: o[w] = N
    return o
# --- où la main lévite, par direction : (x, y) dans la case du corps, le côté du tranchant, l'angle au repos, devant ou derrière le corps, l'objet vu de biais, le bras droit du dessin
VUES = {'S': (5, 27, -1, 0, True, 1, 0), 'SE': (5, 27, -1, 0, True, .8, 0), 'E': (22, 26, 1, 45, True, 1, 0), 'NE': (25, 27, 1, 27, True, .8, 1),
        'N': (25, 27, 1, 0, False, 1, 1), 'NO': (25, 27, 1, 0, False, .8, 0), 'O': (8, 26, -1, 45, False, 1, 1), 'SO': (5, 27, -1, 27, False, .8, 1)}
# --- les gestes : (instant, tour, devant, droite, haut, lacet, tangage, avance, saut), un instant = 60 ms, entre deux on interpole
# tour : le corps pivote (en huitièmes, + vers sa droite) ; devant, droite, haut : la main, en pixels depuis les pieds ; lacet (+ à droite) et tangage (90 : debout) : l'objet ; avance, saut : le corps
def rond(n=8, d=10): return [(k*d/n, 0, 9+3*cos(2*np.pi*k/n), 5+4*sin(2*np.pi*k/n), 19, 12*sin(2*np.pi*k/n), -52, 0, 0) for k in range(n+1)]
GESTES = {      # roulis : 0, le tranchant suit un coup de haut en bas ; 90, un coup de droite à gauche. coups : les instants d'impact
 'hache': dict(n=20, roulis=50, coups=[10], loin=21, cible='tronc', t=[(0, 0, 5, 9, 12, 0, 50, 0, 0), (5, 1, 0, 11, 18, 55, 65, 0, 0), (8, 1, -1, 12, 19, 75, 70, -1, 0), (10, 0, 8, 9, 16, -8, 12, 1, 0), (13, 0, 8, 9, 16, -8, 12, 1, 0), (20, 0, 5, 9, 12, 0, 50, 0, 0)]),
 'pioche': dict(n=20, roulis=0, coups=[11], loin=21, cible='rocher', t=[(0, 0, 5, 9, 12, 0, 50, 0, 0), (6, 0, 2, 9, 21, 0, 95, 0, 1), (9, 0, 1, 9, 22, 0, 110, -1, 2), (11, 0, 8, 9, 17, -8, 5, 1, 0), (14, 0, 8, 9, 17, -8, 5, 1, 0), (20, 0, 5, 9, 12, 0, 50, 0, 0)]),
 'marteau': dict(n=10, roulis=0, coups=[5], loin=18, cible='enclume', t=[(0, 0, 6, 8, 14, 0, 40, 0, 0), (3, 0, 4, 9, 19, 0, 85, 0, 0), (5, 0, 7, 9, 16, -8, 10, 0, 0), (7, 0, 7, 9, 17, -6, 28, 0, 0), (10, 0, 6, 8, 14, 0, 40, 0, 0)]),
 'faux': dict(n=20, roulis=90, coups=[8], loin=25, cible='blé', trace=(7, 11), t=[(0, 1, 4, 10, 12, 70, -16, 0, 0), (4, 1, 1, 11, 13, 90, -12, 0, 0), (8, 0, 8, 2, 11, 0, -22, 1, 0), (11, -1, 5, -6, 11, -70, -18, 1, 0), (14, -1, 5, -6, 11, -75, -18, 0, 0), (20, 1, 4, 10, 12, 70, -16, 0, 0)]),
 'serpe': dict(n=20, roulis=90, coups=[8], loin=18, cible='plante', t=[(0, 0, 6, 8, 11, 20, 0, 0, 0), (5, 0, 7, 11, 12, 60, 5, 0, 0), (8, 0, 10, 4, 8, -10, -15, 1, 0), (11, 0, 4, 3, 12, -50, 10, 0, 0), (14, 0, 4, 3, 12, -50, 10, 0, 0), (20, 0, 6, 8, 11, 20, 0, 0, 0)]),
 'canne': dict(n=40, roulis=0, coups=[9, 33], loin=23, cible='eau', fil='canne', t=[(0, 0, 5, 9, 12, 0, 70, 0, 0), (5, 1, 0, 10, 18, 20, 115, 0, 0), (7, 0, 8, 9, 14, 0, 48, 1, 0), (9, 0, 7, 9, 12, 0, 64, 0, 0), (20, 0, 7, 9, 11, 0, 62, 0, 0), (28, 0, 7, 9, 12, 0, 64, 0, 0), (30, 0, 8, 9, 11, 0, 54, 0, 0), (32, 0, 8, 9, 11, 0, 54, 0, 0), (35, 0, 3, 9, 17, 10, 95, -1, 0), (40, 0, 5, 9, 12, 0, 70, 0, 0)]),
 'houlette': dict(n=20, roulis=0, coups=[7, 13], loin=14, cible=None, t=[(0, 0, 7, 9, 11, 0, 84, 0, 0), (4, 0, 7, 9, 17, 0, 78, 0, 0), (7, 0, 7, 9, 11, 0, 84, 0, 0), (10, 0, 7, 9, 16, 0, 78, 0, 0), (13, 0, 7, 9, 11, 0, 84, 0, 0), (20, 0, 7, 9, 11, 0, 84, 0, 0)]),
 'pelle': dict(n=20, roulis=0, coups=[7], loin=21, cible='tas', charge=(8, 15), t=[(0, 0, 5, 8, 13, 0, -20, 0, 0), (4, 0, 2, 9, 14, 0, -25, -1, 0), (7, 0, 9, 5, 10, 0, -25, 1, 0), (10, 0, 6, 6, 15, 0, 5, 0, 0), (14, -1, 6, 0, 17, -75, 15, 0, 0), (16, -1, 7, -2, 16, -90, -15, 0, 0), (20, 0, 5, 8, 13, 0, -20, 0, 0)]),
 'louche': dict(n=20, roulis=0, coups=[], loin=16, cible='marmite', t=[(a+d, *r) for d in (0, 10) for a, *r in rond()][:9]+[(a+10, *r) for a, *r in rond()][1:]),
 'aiguille': dict(n=20, roulis=0, coups=[], loin=16, cible='tissu', fil='aiguille', t=[(0, 0, 6, 6, 14, -20, 0, 0, 0), (4, 0, 9, 2, 12, -30, -8, 0, 0), (6, 0, 9, 2, 12, -30, -8, 0, 0), (12, 0, 3, 12, 20, -20, 25, 0, 0), (14, 0, 3, 12, 20, -20, 25, 0, 0), (20, 0, 6, 6, 14, -20, 0, 0, 0)]),
 'épée': dict(n=20, roulis=90, coups=[9], loin=21, cible='mannequin', trace=(7, 11), t=[(0, 0, 5, 9, 13, 0, 45, 0, 0), (4, 1, 0, 11, 18, 80, 45, -1, 0), (7, 1, 0, 11, 18, 90, 45, -1, 0), (9, 0, 8, 7, 13, 0, 5, 3, 0), (10, -1, 9, -2, 12, -50, -5, 3, 0), (14, -1, 9, -3, 12, -60, -8, 2, 0), (20, 0, 5, 9, 13, 0, 45, 0, 0)]),
}
ORDRE = ['S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO']; SOL = .7      # la profondeur au sol, écrasée par la vue de dessus
def volume(dir, devant, droite, haut=0):
    """un point (devant, à droite, en haut de lui) -> à l'écran, et sa profondeur au sol (> 0 : devant le corps)"""
    a = radians(45*ORDRE.index(dir)); X, Y = devant*sin(a)-droite*cos(a), devant*cos(a)+droite*sin(a); return X, Y*SOL-haut, Y
def pose_de(objet, i):
    k = GESTES[objet]['t']; i = i % GESTES[objet]['n']; a, b = next((p, q) for p, q in zip(k, k[1:]) if p[0] <= i <= q[0]); f = (i-a[0])/max(1e-6, b[0]-a[0]); return [p+(q-p)*f for p, q in zip(a, b)][1:]
def projete(objet, dir, i):
    """l'image i du geste, vue de cette direction : où est la main, l'angle et la longueur vue de l'objet, son tranchant, sa vue de corps"""
    tour, f, r, z, lac, tan, av, saut = pose_de(objet, i); L_, T, o = radians(lac), radians(tan), radians(GESTES[objet]['roulis'])
    D = (cos(T)*cos(L_), cos(T)*sin(L_), sin(T)); bas = (sin(T)*cos(L_), sin(T)*sin(L_), -cos(T)); cote_ = (sin(L_), -cos(L_), 0); B = [cos(o)*p+sin(o)*q for p, q in zip(bas, cote_)]
    X, Y, prof = volume(dir, f, r, z); dx, dy, dp = volume(dir, *D); bx, by, _ = volume(dir, *B); A = np.arctan2(dx, -dy); b = bx*cos(A)+by*sin(A); av_ = volume(dir, av, 0, saut)
    return dict(x=round(15+X), y=round(35+Y), angle=np.degrees(A), long=max(.62, min(1, np.hypot(dx, dy))), b=b, devant=prof+5*dp > -1, main_devant=prof > -1, corps=(round(av_[0]), round(av_[1])), vue=ORDRE[(ORDRE.index(dir)-round(tour)) % 8], bout=lambda u: (16+X+dx*u, 36+Y+dy*u))
def geste_de(objet, dir, i):
    g = projete(objet, dir, i); n = GESTES[objet]['n']; b = g['b'] if abs(g['b']) > .25 else max((projete(objet, dir, k)['b'] for k in range(n)), key=abs); g.update(cote=1 if b > 0 else -1, serre=max(.75, min(1, abs(g['b'])))); return g      # vue par la tranche : le côté qu'on voit le plus dans tout le geste
def corps(me, ou, dir, niv, sac, pas, marche, qui): return CO.bandit(me, ou, dir, niv, pas, marche, qui, sac) if ou in CO.BANDES else P.porte(me, ou, dir, niv, sac, pas, marche, qui)
def main_de(me, ou, niv, qui, memo={}):
    """les quatre pixels de sa main : sa peau ou son gant"""
    if (me, ou, niv, qui) not in memo:
        L.COUPE.clear(); im = corps(me, ou, 'S', niv, 0, 0, None, qui); L.rendu('A'); L.perso('2', 'S', nu=True); memo[me, ou, niv, qui] = [im.getpixel(w) for _, w in sorted((w[::-1], w) for w, z in L.DERNIER['q'].items() if z[0] == ('main', 0))]
    return memo[me, ou, niv, qui]
ECART = {'S': (-1, .5), 'SE': (-1, .5), 'E': (1, 0), 'NE': (1, .5), 'N': (1, .5), 'NO': (1, .5), 'O': (-1, 0), 'SO': (-1, .5)}      # de quel côté la main s'éloigne de la manche
PENCHE = 2.5      # degrés par pixel de balancement : l'objet penche un peu du côté où va la manche
def tient(me, ou, objet, dir, palier=3, niv=0, sac=0, pas=0, marche=None, qui=None, geste=None, ecart=1, place=1, milieu=None):
    """le corps n'a jamais de mains : ce sont deux pièces à part. ecart : de la manche à la main ; place : de la main au manche de l'objet (0 : dessus ; 1 : à moitié dessus, à moitié dehors, du côté du corps)."""
    g = geste_de(objet, dir, pas) if geste else None; dir = g['vue'] if geste else dir
    _, _, cote, angle, devant, serre, bras = VUES[dir]; long = 1; m = dessin_main(main_de(me, ou, niv, qui)); U.face(me); L.COUPE.update({0: 5, 1: 5})
    try:
        c = corps(me, ou, dir, niv, sac, pas if marche else 0, marche, qui); L.rendu('A'); L.perso('2', dir, nu=True); repos = dict(L.DERNIER['mains']); L.perso('2', dir, pas if marche else 0, marche, nu=True); mains, v = dict(L.DERNIER['mains']), L.DERNIER['v']
    finally: L.COUPE.clear()
    r = L.pose(marche, pas)['r'] if marche else 0; ex, ey = ECART[dir]; im = Image.new('RGBA', (W, H)); avant, apres = [], []
    for q, (x, y) in mains.items():
        if objet and q == bras: continue
        s = ex if q == bras and v != 'E' else 0 if v == 'E' else (1 if x > 15 else -1); (avant if (v, q) in (('SE', 1), ('NE', 0)) else apres).append((m, x+s*ecart, y+round(.5*ecart)))
    if objet:
        x, y = {'E': (19, 26), 'O': (11, 26)}.get(dir) or repos[bras]; x += round(ex*ecart); y += round(ey*ecart)-r; 
        if marche:                                        # la main et l'objet suivent la manche, au pixel près ; vers la gauche, la manche qu'on voit
            k = bras if bras in repos else 0; mx, my = mains[k][0]-repos[k][0], mains[k][1]-repos[k][1]; x += mx; y += my+r
            angle += PENCHE*cote*mx if dir not in 'SN' else -PENCHE*(my+r)
        if geste: x, y, cote, devant, serre, long = (g[k] for k in ('x', 'y', 'cote', 'devant', 'serre', 'long')); angle = g['angle']*cote
        dx, dy = round(place*cote*cos(radians(angle))), round(place*sin(radians(angle)))
        (apres if devant else avant).append((dessin('aiguille au travail' if geste and objet == 'aiguille' else objet, palier, cote, angle, serre, long), x+dx, y+dy)); (apres if (g['main_devant'] if geste else devant or dir == 'N') else avant).append((m, x, y))
    def pose(o, x, y): p = im.load(); [p.__setitem__((DX+x+i, DY+y+j), k) for (i, j), k in o.items() if 0 <= DX+x+i < W and 0 <= DY+y+j < H]
    for l in avant: pose(*l)
    b = g['corps'] if objet and geste else (0, 0); im.alpha_composite(c, (DX+b[0], DY+b[1]))
    if milieu: im.alpha_composite(*milieu)          # ce qu'il travaille passe devant lui, mais derrière l'outil
    for l in apres: pose(*l)
    return im
def dessin_main(m): return {(x, y): m[y*2+x] if x in (0, 1) and y in (0, 1) else N for x in range(-1, 3) for y in range(-1, 3) if x in (0, 1) or y in (0, 1)}
def fond(w, h, ga, ti): im = Image.new('RGBA', (w, h), hx('4f7c34')); g = ImageDraw.Draw(im); g.rectangle((0, 0, w, ti-1), fill=hx('16240f')); g.rectangle((0, 0, ga-1, h), fill=hx('16240f')); return im
def gif(nom, f, ms): f = [x.convert('RGB') for x in f]; pal = f[0].quantize(255, dither=0); g = [x.quantize(palette=pal, dither=0) for x in f]; g[0].save(os.path.join(L.D, nom), save_all=True, append_images=g[1:], duration=ms, loop=0)
ESSAIS = [('bûcheron', 'plaines', 'hache', 0), ('mineur', 'port', 'pioche', 0), ('garde', 'montagnes', 'épée', 2)]
def marche_(i=0):
    CW, CH, GA, TI = 50, 43, 26, 9; im = fond(GA+CW*8, TI+CH*3, GA, TI); txt = [(GA+CW*(k+.5), TI/2, d, 16, '#ffd84a') for k, d in enumerate(U.NOMS)]
    for j, (me, ou, o, n) in enumerate(ESSAIS):
        txt.append((GA/2, TI+CH*(j+.5), me, 17, '#ffffff'))
        for k, d in enumerate(L.DIRS): im.alpha_composite(tient(me, ou, o, d, niv=n, pas=i, marche='V1').crop((17, 15, 67, 58)), (GA+CW*k, TI+CH*j))
    return P.ecrit(im, txt, 4)
# --- ce qu'on travaille : des formes simples, juste pour juger les gestes ---
def decor(nom, i=0, haut_=30):
    """la chose, son pied au milieu en bas (20, 34) de l'image"""
    im = Image.new('RGBA', (41, 41)); g = ImageDraw.Draw(im); f = lambda c: hx(c)
    if nom == 'tronc': g.rectangle((15, 16, 25, 33), fill=f('6e4420')); g.rectangle((22, 16, 25, 33), fill=f('8a5a2c')); g.rectangle((15, 16, 17, 33), fill=f('5a3416')); g.ellipse((15, 13, 25, 19), fill=f('e0b068')); g.ellipse((18, 15, 22, 17), fill=f('cc9654'))
    elif nom == 'rocher': g.polygon([(11, 33), (10, 27), (14, 21), (20, 19), (27, 22), (30, 28), (29, 33)], fill=f('787c88')); g.polygon([(14, 22), (20, 19), (27, 22), (24, 25), (17, 25)], fill=f('a8acb8')); g.polygon([(11, 33), (10, 27), (13, 25), (15, 33)], fill=f('54586a'))
    elif nom == 'enclume': g.rectangle((16, 28, 24, 33), fill=f('6e4420')); g.rectangle((12, 21, 28, 24), fill=f('687080')); g.rectangle((12, 20, 28, 21), fill=f('b4bcc8')); g.rectangle((17, 25, 23, 27), fill=f('4c5468')); g.rectangle((17, 18, 22, 19), fill=f('ff8a30'))
    elif nom == 'blé':
        for x in range(10, 31): k = x % 4; h = 18+(x//4*3) % 4; g.line((x, h+(k == 3)*3, x, 33), fill=f(('ffd050', 'fff0a0', 'e0a830', 'b88420')[k] if k < 3 else 'b88420')); g.line((x, h+8, x, 33), fill=f(('c89428', 'e0a830', 'b88420', '8a6018')[k]))
    elif nom == 'plante':
        for x, y in ((14, 28), (19, 25), (24, 28), (17, 31), (23, 31)): g.ellipse((x-3, y-3, x+3, y+3), fill=f('2c8a3c')); g.point((x, y-1), fill=f('70d060'))
        g.rectangle((18, 24, 20, 26), fill=f('e080ff'))
    elif nom == 'eau': g.ellipse((3, 21, 37, 38), fill=f('2c78c8')); g.ellipse((7, 24, 33, 36), fill=f('3c90e0')); g.line((12, 28, 17, 28), fill=f('a0dcff')); g.line((24, 33, 28, 33), fill=f('a0dcff'))
    elif nom == 'tas': g.polygon([(9, 33), (14, 26), (20, 23), (26, 26), (31, 33)], fill=f('e8d4a0')); g.polygon([(9, 33), (14, 26), (16, 33)], fill=f('c0a468'))
    elif nom == 'marmite': g.ellipse((10, 19, 30, 35), fill=f('4c5468')); g.ellipse((10, 17, 30, 25), fill=f('687080')); g.ellipse((12, 18, 28, 24), fill=f('d07830')); g.point([(16+i % 3, 21), (23-i % 2, 20)], fill=f('ffc070'))
    elif nom == 'tissu': g.rectangle((11, 21, 29, 32), fill=f('6c50c8')); g.rectangle((11, 21, 29, 23), fill=f('9080e8')); [g.point((x, 27), fill=f('ff6a50')) for x in range(13, 28, 2)]
    elif nom == 'mannequin': g.rectangle((19, 24, 21, 33), fill=f('6e4420')); g.rectangle((14, 13, 26, 26), fill=f('d8b060')); g.rectangle((14, 13, 16, 26), fill=f('a87c34')); g.ellipse((15, 4, 25, 13), fill=f('e8c880')); g.rectangle((14, 19, 26, 20), fill=f('8a4a20'))
    p = im.load(); plein = [(x, y) for x in range(41) for y in range(41) if p[x, y][3]]
    if nom != 'eau': contour(im, plein)
    return im
def contour(im, plein):
    p, e = im.load(), set(plein)
    for x, y in plein:
        for w in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if w not in e and 0 <= w[0] < 41 and 0 <= w[1] < 41: p[w] = N
ECLATS = {'hache': 'f0c880 cc9654', 'pioche': 'c8ccd8 8c90a0', 'marteau': 'fff080 ff8a30', 'faux': 'ffd050 b88420', 'serpe': '70d060 2c8a3c', 'canne': 'd0f0ff 80c8ff', 'houlette': 'd8c090 b09860', 'pelle': 'fff0c8 e8d4a0', 'épée': 'e8c880 a87c34'}
CX, CY = 118, 112
def scene(me, ou, objet, dir, i, palier=3, niv=0, sac=0):
    """le geste devant ce qu'il travaille : la chose tremble à l'impact, des éclats partent"""
    G = GESTES[objet]; i %= G['n']; im = Image.new('RGBA', (CX, CY)); ox, oy = 17, 18; X, Y, prof = volume(dir, G['loin'], 0); bx, by = round(ox+DX+16+X), round(oy+DY+36+Y/SOL*.9); e = next((i-c+1 for c in G['coups'] if 0 <= i-c < 5), 0)
    c = decor(G['cible'], i//3) if G['cible'] else None; tremble = {1: 1, 2: -1}.get(e, 0) if objet not in ('canne', 'houlette') else 0; avant = prof <= 0 or objet == 'canne'
    w = (bx-20+tremble, by-34)
    if c and avant: im.alpha_composite(c, w)
    im.alpha_composite(tient(me, ou, objet, dir, palier, niv, sac, i, None, geste=True, milieu=(c, (w[0]-ox, w[1]-oy)) if c and not avant else None), (ox, oy))
    p = im.load(); g = projete(objet, dir, i); pt = lambda w: (round(ox+DX+w[0]), round(oy+DY+w[1])); ok = lambda w: 0 <= w[0] < CX and 0 <= w[1] < CY
    if 'trace' in G and G['trace'][0] < i <= G['trace'][1]:      # la traînée : là où le bout vient de passer
        u = 19 if objet == 'faux' else 18
        for k in range(61):
            q = projete(objet, dir, i-1.8*(1-k/60))
            for v in range(max(1, k//12)):
                w = pt(q['bout'](u+1-v))
                if ok(w) and p[w][3] == 0: p[w] = (255, 255, 255, 255)
    if G.get('fil'):
        a = pt(g['bout'](19 if objet == 'canne' else -8)); peche = objet == 'canne'
        b = (bx, by-6+(2 if 28 <= i < 33 and i % 2 else 0)) if not peche or 9 <= i < 33 else (a[0], a[1]+9)
        if not peche: b = (bx, by-8)
        for k in range(61): f = k/60; w = (round(a[0]+(b[0]-a[0])*f), round(a[1]+(b[1]-a[1])*f+(4 if peche else 2)*4*f*(1-f)*.5)); p.__setitem__(w, hx('f4f8fc' if peche else 'ff6a50')) if ok(w) else None
        if peche: [p.__setitem__((b[0]+u, b[1]+v), hx('ff4030') if v < 0 else hx('ffffff')) for u in (0, 1) for v in (-1, 0, 1) if ok((b[0]+u, b[1]+v))]
    if 'charge' in G and G['charge'][0] <= i <= G['charge'][1]: a = pt(g['bout'](13)); [p.__setitem__((a[0]+u, a[1]+v-1), hx('fff0c8' if v < 0 else 'e8d4a0')) for u in range(-2, 3) for v in range(-2, 1) if abs(u)+abs(v) < 4]
    if e:
        ec = [hx(k) for k in ECLATS[objet].split()]; hy = by-{'houlette': 1, 'canne': 6, 'épée': 18, 'enclume': 14}.get(objet, 13)
        for k, (a, b) in enumerate(((-4, -4), (4, -5), (-7, -2), (7, -2), (1, -7))):
            q = e*.6+.8; x, y = round(bx+a*q), round(hy+b*q+(e-1)**2*.7)
            for u in range(-1, 3):
                for v in range(-1, 3):
                    if ok((x+u, y+v)) and (u in (0, 1) or v in (0, 1)): p[x+u, y+v] = ec[(u+v+k) % 2] if u in (0, 1) and v in (0, 1) else N
    return im
PLANCHES = [[('bûcheron', 'plaines', 'hache', 3, 0, 0), ('mineur', 'port', 'pioche', 2, 0, 1), ('armurier', 'port', 'marteau', 3, 0, 0), ('fermier', 'plaines', 'faux', 3, 0, 0)],
            [('herboriste', 'port', 'serpe', 3, 0, 0), ('pêcheur', 'port', 'canne', 3, 0, 0), ('berger', 'montagnes', 'houlette', 3, 0, 0), ('meunier', 'plaines', 'pelle', 3, 0, 0)],
            [('tavernier', 'montagnes', 'louche', 3, 0, 0), ('tisserand', 'montagnes', 'aiguille', 3, 0, 0), ('garde', 'montagnes', 'épée', 3, 2, 0)]]
def planche(k, i, memo={}):
    CW, CH, GA, TI, R = 84, 84, 32, 9, PLANCHES[k]; im = fond(GA+CW*8, TI+CH*len(R), GA, TI); txt = [(GA+CW*(j+.5), TI/2, d, 15, '#ffd84a') for j, d in enumerate(U.NOMS)]
    for j, (me, ou, o, pal, niv, sac) in enumerate(R):
        txt.append((GA/2, TI+CH*(j+.5), f'{me}\n({o})', 13, '#ffffff'))
        for d_, d in enumerate(L.DIRS):
            c = (o, d, i % GESTES[o]['n'])
            if c not in memo: memo[c] = scene(me, ou, o, d, i, pal, niv, sac).crop((17, 14, 101, 98))
            im.alpha_composite(memo[c], (GA+CW*d_, TI+CH*j))
    return P.ecrit(im, txt, 3)
if __name__ == '__main__':
    for k in range(3) if len(sys.argv) < 2 else map(int, sys.argv[1:]): gif(f'gestes-{k+1}.gif', [planche(k, i) for i in range(40 if k == 1 else 20)], 60)
    gif('outils-marche.gif', f := [marche_(i) for i in range(8)], 80); gif('outils-marche-lente.gif', f, 320)
