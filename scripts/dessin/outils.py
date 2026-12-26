"""Ce qu'on tient en main (la place « outils / armes »), dans les 8 directions (26/12, la règle de l'utilisateur : on enlève la main du corps et on la colle sur le manche).
Un objet est dessiné une seule fois, debout, en formes (u : le long du manche depuis la main, w : vers le tranchant) ; chaque direction le place, le penche et recalcule sa lumière.
Tout le monde est droitier : tourné vers la gauche, la main droite est de l'autre côté du corps, et l'objet passe derrière.
python3 outils.py -> art/patrons/outils.png, outils-1-marche.gif, outils-2-marche.gif, outils-paliers.png"""
import sys; sys.dont_write_bytecode = True
import os
from math import atan, cos, sin, pi
import numpy as np
import lambda_ as L, protections as P, combattants as CO, tenues8 as U
from PIL import Image, ImageDraw
hx, N, gam = P.hx, P.N, P.gam
W, H, DX, DY = 80, 54, 24, 12                                                   # plus grand que le personnage seul : l'objet dépasse
BOIS, PALIERS = gam('c08c50 8c5a2c 5a3416'), {1: gam('e8bc78 c08c50 8c5a2c'), 2: gam('b8b4a8 8a867c 5c5850'), 3: gam('f4f8fc b4bcc8 687080')}
FIXE = {'b': BOIS, 'c': gam('8a4a20 6a3414 442008'), 'o': gam('ffe070 ffa800 b06a00'), 'l': gam('fffaf0 e4dcc8 b0a48c'), 'f': PALIERS[3], 'r': gam('ff6a50 d02c20 801410'), 'n': gam('f4ecd8 d0c4a4 a09070')}
def barre(u0, u1, a=-1, b=1): return [(u0, a), (u1, a), (u1, b), (u0, b)]
# m : la matière du palier (bois, pierre, fer) ; les autres lettres sont fixes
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
 'quenouille': [('b', barre(-6, 16)), ('l', [(5, -1), (6, -3), (12, -3), (14, -1), (14, 1), (12, 3), (6, 3), (5, 1)]), ('m', barre(8, 10, -3, 3))],
 'épée': [('o', barre(-4, -2)), ('c', barre(-2, 2)), ('f', [(3, -1), (15, -1), (17, 0), (17, .4), (15, 1), (3, 1)]), ('o', barre(2, 4, -4, 4))],
}
METIERS = {'bûcheron': 'hache', 'carrier': 'pioche', 'mineur': 'pioche', 'outilleur': 'marteau', 'armurier': 'marteau', 'fermier': 'faux', 'herboriste': 'serpe', 'pêcheur': 'canne', 'berger': 'houlette', 'meunier': 'pelle', 'tavernier': 'louche', 'tisserand': 'quenouille',
           **{x: 'épée' for x in ('roi', 'capitaine', 'chevalier', 'garde', 'chef de bande', 'bandit')}}
PENTE, DIAG = atan(.5), pi/4
#      quel bras, son élan et sa hauteur, le côté du tranchant, le penché, le décalage de la main, devant ou derrière le corps, l'objet vu un peu de biais
VUES = {'S': (0, (0, 1), -1, 0, (-4, 0), True, 1), 'SE': (0, (0, 1), -1, 0, (-4, 0), True, .8), 'E': (0, (4, 1), 1, DIAG, (4, -1), True, 1), 'NE': (1, (1, 1), 1, PENTE, (4, 0), True, .8),
        'N': (1, (0, 1), 1, 0, (4, 0), False, 1), 'NO': (0, (0, 1), 1, 0, (4, 0), False, .8), 'O': (None, None, -1, DIAG, (-1, -1), False, 1), 'SO': (1, (1, 1), -1, PENTE, (-4, 0), False, .8)}
def forme(objet, cote, angle, serre):
    """{(x, y): lettre} autour de la main (son coin haut gauche est (0, 0)) : chaque pixel prend la matière qui le couvre le plus"""
    Z, R = 8, 26; l = {}; pts = np.zeros((R*2*Z, R*2*Z), 'uint8'); noms = []
    for mat, poly in OBJETS[objet]:
        noms.append(mat); im = Image.new('L', (R*2*Z, R*2*Z)); q = []
        for u, w in poly:
            w = w*serre if abs(w) > 1 else w; q.append(((R+cote*(w*cos(angle)+u*sin(angle)))*Z-.5, (R-(u*cos(angle)-w*sin(angle)))*Z-.5))
        ImageDraw.Draw(im).polygon(q, fill=1); pts[np.asarray(im) > 0] = len(noms)
    for y in range(R*2):
        for x in range(R*2):
            n = np.bincount(pts[y*Z:y*Z+Z, x*Z:x*Z+Z].ravel(), minlength=len(noms)+1)
            if n[1:].sum() >= Z*Z*.5: l[x-R+1, y-R+1] = noms[int(n[1:].argmax())]
    return l
def peint(im, l, x0, y0, palier, cote, angle):
    """la lumière vient d'en haut à droite : le bord droit ou haut d'une matière est clair, le bord gauche ou bas est sombre ; puis le trait noir"""
    p = im.load(); g = lambda w: l.get(w, '').lower(); ok = lambda x, y: 0 <= x < W and 0 <= y < H
    for (x, y) in l:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x+a, y+b) not in l and ok(x0+x+a, y0+y+b): p[x0+x+a, y0+y+b] = N
    for (x, y), c in l.items():
        k = c.lower(); t = PALIERS[palier] if k == 'm' else FIXE[k]; clair = g((x+1, y)) != k or g((x, y-1)) != k; sombre = g((x-1, y)) != k or g((x, y+1)) != k
        if k in 'bcf' and not c.isupper():                                       # un manche, une lame : une moitié claire, l'autre plus sombre, sur toute la longueur
            w = cote*(x-.5)*cos(angle)+(y-.5)*sin(angle); s = 1 if cote*cos(angle)-sin(angle) > .01 else -1; clair, sombre = w*s > 0, False
        if ok(x0+x, y0+y): p[x0+x, y0+y] = t[0 if c.isupper() or clair and not sombre else 2 if sombre and not clair else 1]
def corps(me, ou, dir, niv, sac, pas, marche, qui): return CO.bandit(me, ou, dir, niv, pas, marche, qui, sac) if ou in CO.BANDES else P.porte(me, ou, dir, niv, sac, pas, marche, qui)
GANT = {}
def gant(me, ou, niv, qui):
    """la main, 2 x 2, avec sa peau ou son gant : celle du corps, de face"""
    if (me, ou, niv, qui) not in GANT:
        L.TIENT.clear(); im = corps(me, ou, 'S', niv, 0, 0, None, qui).load(); L.rendu('A'); L.perso('2', 'S', nu=True); x, y = L.DERNIER['prises'][0]; GANT[me, ou, niv, qui] = [im[x+a, y+b] for b in (0, 1) for a in (0, 1)]
    return GANT[me, ou, niv, qui]
def main(im, x, y, c):
    p = im.load()
    for a in range(-1, 3):
        for b in range(-1, 3):
            if a in (0, 1) or b in (0, 1): p[x+a, y+b] = c[b*2+a] if a in (0, 1) and b in (0, 1) else N
def tient(me, ou, objet, dir, palier=3, niv=0, sac=0, pas=0, marche=None, qui=None):
    bras, elan, cote, angle, (ax, ay), devant, serre = VUES[dir]; c = gant(me, ou, niv, qui); U.face(me)
    L.TIENT.clear()
    if bras is not None: L.TIENT[bras] = elan
    try:
        i = corps(me, ou, dir, niv, sac, pas, marche, qui); L.rendu('A'); L.perso('2', dir, pas, marche, nu=True); D = L.DERNIER; x, y = D['prises'][bras] if bras is not None else (7, D['yt']+5)
    finally: L.TIENT.clear()
    x += DX+ax; y += DY+ay; im = Image.new('RGBA', (W, H)); f = forme(objet, cote, angle, serre)
    if not devant: peint(im, f, x, y, palier, cote, angle); main(im, x, y, c)
    im.alpha_composite(i, (DX, DY))
    if devant: peint(im, f, x, y, palier, cote, angle); main(im, x, y, c)
    if objet == 'canne':                                                        # la ligne pend du bout, avec son bouchon
        p = im.load(); bx, by = max(((a, b) for a, b in f if f[a, b] == 'm'), key=lambda w: (cote*w[0], w[1])); X = x+bx
        for k in range(2, 14):
            if 0 <= X < W and p[X, y+by+k][3] == 0: p[X, y+by+k] = FIXE['n'][0]
        for a, b, k in ((0, 14, 'r'), (0, 15, 'l')):
            if 0 <= X < W and p[X, y+by+b][3] == 0: p[X, y+by+b] = FIXE[k][0]
    return im
LOTS = [[('bûcheron', 'plaines'), ('mineur', 'port'), ('fermier', 'plaines'), ('outilleur', 'plaines'), ('pêcheur', 'port'), ('berger', 'montagnes')],
        [('herboriste', 'port'), ('meunier', 'plaines'), ('tavernier', 'montagnes'), ('tisserand', 'montagnes'), ('garde', 'port'), ('bandit', 'bande_foret')]]
CW, CH, GA, TI, BO = 60, 45, 32, 8, (10, 7, 70, 52)
def image(lot, pas=0, marche=None):
    im = Image.new('RGBA', (GA+CW*8, TI+CH*len(lot)), hx('4f7c34')); g = ImageDraw.Draw(im); g.rectangle((0, 0, im.width, TI-1), fill=hx('16240f')); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f'))
    for j, (me, ou) in enumerate(lot):
        for k, d in enumerate(L.DIRS): im.alpha_composite(tient(me, ou, METIERS[me], d, pas=pas, marche=marche).crop(BO), (GA+CW*k, TI+CH*j))
    return im
def textes(lot): return [(GA+CW*(k+.5), TI/2, d, 14, '#ffd84a') for k, d in enumerate(U.NOMS)]+[(GA/2, TI+CH*(j+.5), f'{me}\n{METIERS[me]}', 15, '#ffffff') for j, (me, _) in enumerate(lot)]
def tout():
    lot = LOTS[0]+LOTS[1]; im = P.ecrit(image(lot), textes(lot), 4); im.save(os.path.join(L.D, 'outils.png')); print(im.size)
    for n, lot in enumerate(LOTS, 1):
        f = [P.ecrit(image(lot, i, 'V1'), textes(lot), 4).convert('RGB') for i in range(8)]; pal = f[0].quantize(255, dither=0); g = [x.quantize(palette=pal, dither=0) for x in f]
        g[0].save(os.path.join(L.D, f'outils-{n}-marche.gif'), save_all=True, append_images=g[1:], duration=80, loop=0)
    l = [(me, o) for me, o in METIERS.items() if o != 'épée' and me not in ('carrier', 'armurier')]; OU = dict(LOTS[0]+LOTS[1]); im = Image.new('RGBA', (GA+CW*len(l), TI+CH*3), hx('4f7c34')); g = ImageDraw.Draw(im); g.rectangle((0, 0, im.width, TI-1), fill=hx('16240f')); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f'))
    for k, (me, o) in enumerate(l):
        for j in range(3): im.alpha_composite(tient(me, OU[me], o, 'S', j+1).crop(BO), (GA+CW*k, TI+CH*j))
    P.ecrit(im, [(GA+CW*(k+.5), TI/2, o, 14, '#ffd84a') for k, (_, o) in enumerate(l)]+[(GA/2, TI+CH*(j+.5), n, 17, '#ffffff') for j, n in enumerate(('bois', 'pierre', 'fer'))], 4).save(os.path.join(L.D, 'outils-paliers.png'))
if __name__ == '__main__': tout()
