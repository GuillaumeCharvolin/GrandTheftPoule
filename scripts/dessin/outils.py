"""Ce qu'on tient en main (la place « outils / armes ») : une COUCHE à part, que le corps ignore (26/12).
Le corps n'a jamais de mains : elles sont deux pièces à part, comme l'objet. En marche, elles suivent la manche.
Un geste est donc une liste de (lever, frapper) pour l'objet seul : la même pour tous les habits, toutes les protections, tous les sacs.
python3 outils.py -> art/patrons/outils-marche.gif (et -lente), outils-couper.gif (le premier geste : couper du bois)"""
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
CORDE = lambda u, v: [('n', barre(u, u+1, -2, 2)), ('n', barre(v, v+1, -2, 2))]      # la pierre est irrégulière, liée au manche
PIERRE = {'hache': [('b', barre(-6, 13)), ('m', [(8, -3), (11, -3), (12, 1), (14, 4), (13, 6), (11, 6), (10, 7), (7, 7), (5, 5), (7, 1)])]+CORDE(7, 10),
          'pioche': [('b', barre(-6, 13)), ('m', [(14, -3), (15, 1), (13, 5), (9, 8), (9, 6), (10, 3), (10, -3), (11, -5), (13, -5)])]+CORDE(10, 12), 'marteau': [('b', barre(-5, 10)), ('m', [(8, -3), (13, -4), (14, 0), (13, 5), (9, 6), (7, 3), (7, -2)])]+CORDE(8, 11)}
METIERS = {'bûcheron': 'hache', 'carrier': 'pioche', 'mineur': 'pioche', 'outilleur': 'marteau', 'armurier': 'marteau', 'fermier': 'faux', 'herboriste': 'serpe', 'pêcheur': 'canne', 'berger': 'houlette', 'meunier': 'pelle', 'tavernier': 'louche', 'tisserand': 'aiguille',
           **{x: 'épée' for x in ('roi', 'capitaine', 'chevalier', 'garde', 'chef de bande', 'bandit')}}
def dessin(objet, palier, cote, angle, serre=1):
    """l'objet : {(x, y): couleur}, (0, 0) = le coin haut gauche de la main qui le tiendrait ; cote : le tranchant à gauche (-1) ou à droite (1) ; la lumière vient toujours d'en haut à droite"""
    a = radians(angle); Z, R = 8, 26; l = {}; pts = np.zeros((R*2*Z, R*2*Z), 'uint8'); F = PIERRE.get(objet) if palier == 2 else None; F = F or OBJETS[objet]
    for k, (_, poly) in enumerate(F, 1):
        im = Image.new('L', (R*2*Z, R*2*Z)); p = [(u, w*serre if abs(w) > 1 else w) for u, w in poly]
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
# un geste passe par trois poses : 0 prêt, 1 levé (LEVE), 2 l'impact (PORTEE), 3 de nouveau prêt. Par direction : (x, y) de la main dans la case, l'angle à l'écran (0 : vers le haut, dans le sens des aiguilles)
LEVE = {'S': (5, 18, -6), 'SE': (6, 18, -6), 'E': (22, 16, -20), 'NE': (25, 17, -8), 'N': (24, 15, 6), 'NO': (24, 16, 6), 'O': (8, 16, 20), 'SO': (6, 18, 6)}
PORTEE = {'S': (12, 27, -175), 'SE': (22, 25, 122), 'E': (24, 20, 98), 'NE': (25, 17, 62), 'N': (23, 8, -14), 'NO': (6, 17, -62), 'O': (6, 20, -98), 'SO': (8, 25, -122)}
FACE = {'S': (0, 1), 'SE': (1, 1), 'E': (1, 0), 'NE': (1, -1), 'N': (0, -1), 'NO': (-1, -1), 'O': (-1, 0), 'SO': (-1, 1)}
# (où en est l'objet de 0 à 3, le corps qui part en avant, les éclats, la durée en ms) ; deux : l'autre main vient aussi sur le manche
GESTES = {'couper': dict(deux=1, t=[(0, 0, 0, 140), (.35, 0, 0, 70), (.75, 0, 0, 70), (1, -1, 0, 90), (1.03, -1, 0, 170), (1.45, 0, 0, 40), (2, 1, 1, 60), (1.96, 1, 2, 70), (2, 1, 3, 90), (2, 1, 0, 110), (2.4, 0, 0, 80), (2.75, 0, 0, 80)])}
def corps(me, ou, dir, niv, sac, pas, marche, qui): return CO.bandit(me, ou, dir, niv, pas, marche, qui, sac) if ou in CO.BANDES else P.porte(me, ou, dir, niv, sac, pas, marche, qui)
def main_de(me, ou, niv, qui, memo={}):
    """les quatre pixels de sa main : sa peau ou son gant"""
    if (me, ou, niv, qui) not in memo:
        L.COUPE.clear(); im = corps(me, ou, 'S', niv, 0, 0, None, qui); L.rendu('A'); L.perso('2', 'S', nu=True); memo[me, ou, niv, qui] = [im.getpixel(w) for _, w in sorted((w[::-1], w) for w, z in L.DERNIER['q'].items() if z[0] == ('main', 0))]
    return memo[me, ou, niv, qui]
ECART = {'S': (-1, .5), 'SE': (-1, .5), 'E': (1, 0), 'NE': (1, .5), 'N': (1, .5), 'NO': (1, .5), 'O': (-1, 0), 'SO': (-1, .5)}      # de quel côté la main s'éloigne de la manche
PENCHE = 2.5      # degrés par pixel de balancement : l'objet penche un peu du côté où va la manche
def tient(me, ou, objet, dir, palier=3, niv=0, sac=0, pas=0, marche=None, qui=None, geste=None, ecart=1, place=1):
    """le corps n'a jamais de mains : ce sont deux pièces à part. ecart : de la manche à la main ; place : de la main au manche de l'objet (0 : dessus ; 1 : à moitié dessus, à moitié dehors, du côté du corps)."""
    _, _, cote, angle, devant, serre, bras = VUES[dir]; m = dessin_main(main_de(me, ou, niv, qui)); U.face(me); L.COUPE.update({0: 5, 1: 5})
    try:
        c = corps(me, ou, dir, niv, sac, pas if marche else 0, marche, qui); L.rendu('A'); L.perso('2', dir, nu=True); repos = dict(L.DERNIER['mains']); L.perso('2', dir, pas if marche else 0, marche, nu=True); mains, v = dict(L.DERNIER['mains']), L.DERNIER['v']
    finally: L.COUPE.clear()
    r = L.pose(marche, pas)['r'] if marche else 0; ex, ey = ECART[dir]; im = Image.new('RGBA', (W, H)); avant, apres = [], []
    for q, (x, y) in mains.items():
        if objet and q == bras or geste and GESTES[geste].get('deux'): continue
        s = ex if q == bras and v != 'E' else 0 if v == 'E' else (1 if x > 15 else -1); (avant if (v, q) in (('SE', 1), ('NE', 0)) else apres).append((m, x+s*ecart, y+round(.5*ecart)))
    if objet:
        x, y = {'E': (19, 26), 'O': (11, 26)}.get(dir) or repos[bras]; x += round(ex*ecart); y += round(ey*ecart)-r; 
        if marche:                                        # la main et l'objet suivent la manche, au pixel près ; vers la gauche, la manche qu'on voit
            k = bras if bras in repos else 0; mx, my = mains[k][0]-repos[k][0], mains[k][1]-repos[k][1]; x += mx; y += my+r
            angle += PENCHE*cote*mx if dir not in 'SN' else -PENCHE*(my+r)
        if geste:
            t_ = k = GESTES[geste]['t'][pas][0]; pret, h, f = (x, y-3, cote*angle), LEVE[dir], PORTEE[dir]; a, b, k = ((pret, h, k), (h, f, k-1), (f, pret, k-2))[min(2, int(k))]
            x, y, ecran = (p+(q-p)*k for p, q in zip(a, b)); x, y = round(x), round(y); cote = cote if t_ <= 1.1 or t_ > 2.5 else 1 if f[2] > 0 or dir == 'N' else -1; angle = ecran*cote      # le tranchant se retourne au départ du coup
        dx, dy = round(place*cote*cos(radians(angle))), round(place*sin(radians(angle)))
        (apres if devant else avant).append((dessin(objet, palier, cote, angle, serre), x+dx, y+dy)); (apres if devant or dir == 'N' and not geste else avant).append((m, x, y))
        if geste and GESTES[geste].get('deux'): (apres if devant else avant).append((m, round(x-cote*sin(radians(angle))*4.4), round(y+cos(radians(angle))*4.4)))
    def pose(o, x, y): p = im.load(); [p.__setitem__((DX+x+i, DY+y+j), k) for (i, j), k in o.items() if 0 <= DX+x+i < W and 0 <= DY+y+j < H]
    for l in avant: pose(*l)
    av = GESTES[geste]['t'][pas][1] if geste else 0; im.alpha_composite(c, (DX+FACE[dir][0]*av, DY+(FACE[dir][1]*av if dir in 'SN' else 0)))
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
RONDIN = ['..#######..', '.#eeeeeee#.', '#eabbbbbae#', '#ebaaaabbe#', '#caeeeeeac#', '#lccccccdd#', '#lcclccdcd#', '#lcccccdcd#', '#llcccccdd#', '#lcclccdcd#', '#lccccccdd#', '#lcccccdcd#', '#lcclcccdd#', '.#lcccddd#.', '..#######..']
BOIS_ = {'#': N, **{k: hx(c) for k, c in dict(e='f0c880', a='cc9654', b='e0b068', l='5a3416', c='6e4420', d='8a5a2c').items()}}
def scene(me, ou, objet, dir, i, palier=3, niv=0, sac=0, geste='couper'):
    """le geste devant un rondin : il tremble à l'impact, des éclats partent"""
    C = (100, 100); im = Image.new('RGBA', C); p = im.load(); _, _, e, _ = GESTES[geste]['t'][i]; ox, oy = 8, 14; vx, vy = FACE[dir]; n = 1 if vx and vy else 0
    bx, by = ox+DX+16+vx*(19 if n else 24), oy+DY+36+(vy*(12 if n else 20) if vy > 0 else vy*(9 if n else 29)); tremble = {1: 1, 2: -1}.get(e, 0)
    def rondin():
        for y, r in enumerate(RONDIN):
            for x, c in enumerate(r):
                if c != '.': p[bx-5+x+(tremble if y < 12 else 0), by-14+y] = BOIS_[c]
    if vy <= 0: rondin()
    t = tient(me, ou, objet, dir, palier, niv, sac, i, None, geste=geste)
    if vy > 0: rondin(); im.alpha_composite(t, (ox, oy))
    else: im.alpha_composite(t, (ox, oy))
    if e:
        p = im.load()
        for k, (a, b) in enumerate(((-4, -4), (4, -5), (-7, -2), (7, -2), (1, -7))):      # des copeaux de 2 x 2, clairs, avec leur trait
            x, y = bx+a*(e+1)//2, by-14+b*(e+1)//2+(e-1)**2*2
            for u in range(-1, 3):
                for w in range(-1, 3):
                    if u in (0, 1) and w in (0, 1): p[x+u, y+w] = BOIS_['eb'[(u+w+k) % 2]]
                    elif (u in (0, 1) or w in (0, 1)): p[x+u, y+w] = N
    return im
COUPEURS = [('bûcheron', 'plaines', 3, 0, 0), ('journalier', 'port', 2, 0, 1), ('garde', 'montagnes', 1, 3, 0)]
def coupe_(i):
    CW, CH, GA, TI = 72, 78, 30, 9; im = fond(GA+CW*8, TI+CH*3, GA, TI); txt = [(GA+CW*(k+.5), TI/2, d, 16, '#ffd84a') for k, d in enumerate(U.NOMS)]
    for j, (me, ou, pal, n, sa) in enumerate(COUPEURS):
        txt.append((GA/2, TI+CH*(j+.5), f"{me}\n({('bois', 'pierre', 'fer')[pal-1]})", 14, '#ffffff'))
        for k, d in enumerate(L.DIRS): im.alpha_composite(scene(me, ou, 'hache', d, i, pal, n, sa).crop((14, 14, 86, 92)), (GA+CW*k, TI+CH*j))
    return P.ecrit(im, txt, 3)
if __name__ == '__main__': gif('outils-marche.gif', f := [marche_(i) for i in range(8)], 80); gif('outils-marche-lente.gif', f, 320); T = GESTES['couper']['t']; gif('outils-couper.gif', [coupe_(i) for i in range(len(T))], [x[3] for x in T])
