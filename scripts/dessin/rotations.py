# Les têtes dans les 8 directions et en marche. La face est dessinée à la main (tetes.py) ; les autres vues en sont déduites : chaque colonne de la vue
# lit une colonne de la face (le côté proche s'élargit, le côté du fond se serre), puis on ajoute à la main ce qui ne se voit pas de face (COUCHES).
# Pour une vue en reflet, c'est la face qu'on retourne d'abord : une mèche ou une cicatrice reste du bon côté ; les tons se calculent à la fin (lumière en haut à droite).
# python3 scripts/dessin/rotations.py -> art/patrons/tetes/ (hommes, femmes, barbes, accessoires)
import sys; sys.dont_write_bytecode = True
import os
from math import cos, radians, sin, sqrt
from PIL import Image, ImageDraw, ImageFont
from pieces import hx
import lambda_ as L, tetes as T
from habiller import POIL, PEAU
N = (0, 0, 0, 255); POILS = set('cr')
SE = {3: 3, 4: 3, 5: 3, 6: 4, 7: 5, 8: 6, 9: 7, 10: 9, 11: 10, 12: 11, 13: 12}; EST = {**{c: 3 for c in range(3, 8)}, 8: 4, 9: 4, 10: 5, 11: 6, 12: 7, 13: 8, 14: 8}
COL = {'S': None, 'SE': lambda c, y: c if y <= 10 else SE.get(c, c) if y < 20 else c-1, 'E': lambda c, y: c if y <= 10 else EST.get(c, c) if y < 20 else c-2}
YEUX = {'SE': (7, 11), 'E': (10,)}
def dedans(v, c, y): return y == 10 and 5 <= c <= 11 or 11 <= y <= 18 and 3 <= c <= (14 if v == 'E' and y > 16 else 13) or y == 19 and 4 <= c <= (11 if v == 'E' else 12)
def grille(rangs, sorte):
    """la face, en sortes : c cheveux, r rasé, a accent, p peau, ou la lettre telle quelle"""
    return {(i+8-len(r)//2, y): sorte.get(k, k) for y, r in rangs.items() for i, k in enumerate(r) if k not in '.#'}
CHEVEU = {**dict.fromkeys('HMD', 'c'), **dict.fromkeys('hi', 'r'), **dict.fromkeys('sqP', 'p'), 'A': 'a'}
def retourne(g): return {(16-c, y): k for (c, y), k in g.items()}
# ce qu'on ajoute : (d derrière la tête, f devant avec son trait, l devant sans trait dans la tête ; haut ; gauche ; rangées) ; une clef 'E*' : seulement dans la vue en reflet, 'E!' : seulement dans l'autre
R = lambda s, n: ' '.join([s]*n)
COUCHES = {
 'F1c': {'SE!': [('l', 13, 10, '.ccc. cccc. cccc. cccc. cccc. .ccc.')], 'SE*': [('l', 13, 3, 'cccc... ccccc.. cccccc. cccccc. cccccc. ccccc..')], 'E*': [('l', 12, 8, 'cccc. ccccc ccccc ccccc cccc. cccc. ccc..')]},
 'F8': {'SE': [('d', 17, 1, 'HHH jHM HMj jHM HMj aaa .M.')], 'E': [('d', 17, 1, 'HHHM jHHM HMj. jHM. HMj. jHM. aaa. .M..')], 'NE': [('f', 15, 5, 'HHH jHM HHj jHM HHj jHM HHj aaa HHM .M.')], 'N': [('f', 15, 7, 'HHH jHM HHj jHM HHj jHM HHj aaa HHM .M.')]},
 'chignon_h': {'SE': [('f', 5, 5, 'cccc cccc cccc .aa.')], 'E': [('f', 6, 3, 'cccc cccc cccc .aa.')], 'NE': [('f', 7, 4, 'cccc cccc cccc .aa.')], 'N': [('f', 7, 6, '.ccc. ccccc ccccc .aaa.')]},      # une boule, à l'arrière du crâne
 'queue': {'SE': [('d', 9, 0, '.ccc cccc ccc. ccc. ccc. cc.. cc.. .c..')], 'E': [('d', 9, -1, '..ccc ccccc cccc. ccc.. ccc.. ccc.. .cc.. .cc.. .c...')], 'NE': [('f', 9, 3, '.ccc. ccccc ccccc ccccc cccc. cccc. cccc. cccc. ccc.. .cc..')], 'N': [('f', 9, 6, '.ccc. ccccc ccccc ccccc .ccc. .ccc. .ccc. .ccc. .ccc. ..c..')]},
 'N2': {'SE': [('d', 17, 1, 'cc cc aa cc .c')], 'E': [('d', 17, 1, 'cc cc aa cc cc .c')], 'NE': [('f', 18, 5, 'ccc ccc aaa ccc .c.')], 'N': [('f', 18, 7, 'ccc ccc aaa ccc .c.')]},
 'N6': {'SE': [('d', 7, 11, 'ccc ccc .c.'), ('f', 6, 3, '.cc. cccc cccc .cc.')], 'E': [('f', 6, 5, '.ccc. ccccc ccccc .ccc.')], 'NE': [('d', 7, 3, 'ccc ccc .c.'), ('f', 6, 10, '.cc. cccc cccc .cc.')], 'N': [('f', 6, 2, 'ccc cccc .ccc'), ('f', 6, 11, '.ccc cccc ccc.')]},
 'F4a': {'SE': [('f', 17, 3, 'cc cc cc aa cc'), ('d', 18, 14, 'c c a c')], 'E': [('f', 16, 5, 'cc cc cc cc aa cc')], 'NE': [('d', 18, 13, 'cc cc aa cc'), ('d', 18, 2, 'cc cc aa')], 'N': [('d', 18, 1, 'cc cc aa cc'), ('d', 18, 14, 'cc cc aa cc')]},
 'crete': {'SE': [('l', 6, 7, 'cccc ccccc ccccc ccccc ccccc ccccc ccccc .cccc .ccc.')], 'E': [('l', 6, 3, '...ccccccc. .cccccccccc ccccccccccc ccccccccccc ccccccccccc cccc....... ccc........ ccc........ cc......... cc......... cc.........')],
           'NE': [('l', 6, 5, 'cccc. '+R('ccccc', 11)+' .ccc.')], 'N': [('l', 6, 6, 'ccccc '+R('ccccc', 11)+' .ccc.')]},
}
COUCHES['F3'] = COUCHES['F3b'] = COUCHES['chignon_h']
NOEUD = {'SE': [('d', 13, 1, 'aa aa')], 'E': [('d', 13, 0, '.aa aaa .a.')], 'NE': [('l', 14, 5, 'aaa a.a a.a')], 'N': [('l', 14, 7, 'aaa a.a a.a')]}
# les retouches à la main, posées sur la vue déduite : c cheveux, j mèche sombre, u r rasé (haut, bas), p peau, n ombre, « . » ne change rien
RETOUCHE = {
 'F1b': {'SE!': T.T(13, '............ccc..  .............cc..  .............cc..  .............cc..  ............ccc..  ............ccc..  ............ccc..  ............ccc..  .............c...'), 'SE*': T.T(16, '..cccc...........  ..cccc...........  ..cccc...........  ..cccc...........  ..cccc...........  ...ccc...........  ....c............'), 'E*': T.T(14, '..ccccccc........  ..ccccccc........  ..ccccccc........  ..ccccccc........  ..ccccccc........  ..ccccccc........  ...cccccc........  .....cccc........  .......c.........'), 'NE!': T.T(17, '..ccccccccc......  ..ccccccccc......  ..cccccccc.......  ..cccccc.........  ...ccc...........  ...c.............'), 'NE*': T.T(11, '...ccccccccccc...  ...ccccccccccc...  ...ccccccccccc...  ...ccccccccccc...  ...cccccccccccc..  ...cccccccccccc..  ...cccccccccccc..  ....ccccccccccc..  ....ccccccccccc..  ........ccccccc..  ..........ccccc..  ...........ccc...'), 'N': T.T(17, '..cccccccccccc...  ..cccccccccccc...  ..ccccccccccc....  ..ccccccc........  ...cccc..........  ...cc............')},
 'N7': {'SE!': T.T(10, '.....ccccccc.....  ...ccccccccccc...  ...jjjjcccccccc..  ...rrrrpjjccccc..  ...rrrrpppppccc..  ...rrrppppppppc..  ...rrrppppppppc..  ...rrpppppppp....  ...rppppppppp....  ....ppppppppp....'), 'E!': T.T(10, '.....ccccccc.....  ...ccccccccccc...  ...jjjjjjjcccc...  ...rrrrrrrjjcc...  ...rrrrrrppppp...  ...rrrrrrppppp...  ...rrrpprppppp...  ...rrrpnpppppp...  ...rrrppppppp....  ....rrppppp......'), 'NE!': T.T(10, '.....ccccccc.....  ...ccccccccccc...  ...ccccccccjjj...  ...ccccccccrrr...  ...ccccccccrrr...  ...ccccccccrrr...  ...ccccccccrrp...  ...ccccccccrrp...  ...ccccccccrpp...  ....ccccccrpp....'), 'NE*': T.T(10, '.....ccccccc.....  ...ccccccccccc...  ...ccccccccccc...  ...ccccccccccc...  ...ccccccccccc...  ...ccccccccccc...  ...ccccccccccc...  ...ccccccccccc...  ...ccccccccccc...  ....ccccccccc....'), 'N': T.T(10, '.....ccccccc.....  ...ccccccccccc...  ...cccccccccjj...  ...cccccccccrr...  ...cccccccccrr...  ...cccccccccrr...  ...cccccccccrr...  ...cccccccccrr...  ...cccccccccrr...')},
 'N7b': {'SE': T.T(12, '...jjjccccccjc...  ...rrrpppppppr...  ...rrrpppppppp...  ...rrrpppppppp...  ...rrpppppppp....  ...rrpppppppp....  ...rppppppppp....  ....ppppppppp....'), 'E': T.T(12, '...jjjjjjccccc...  ...rrrrrrrpppp...  ...rrrrrrppppp...  ...rrrrrrppppp...  ...rrrpprpppp....  ...rrrpnpppp.....  ...rrrpppppp.....  ....rrppppp......'), 'NE': T.T(12, '...cjcjcjcjccc...  ...rrrrrrrrrrr...  ...rrrrrrrrrrr...  ...rrrrrrrrrrr...  ...rrrrrrrrrrp...  ...rrrrrrrrrpp...  ...rrrrrrrrrpp...  ....rrrrrrrpp....'), 'N': T.T(12, '...cjcjcjcjcjc...  ...rrrrrrrrrrr...  ...rrrrrrrrrrr...  ...rrrrrrrrrrr...  ...rrrrrrrrrrr...  ...rrrrrrrrrrr...  ...rrrrrrrrrrr...')},
 'N7c': {'SE!': T.T(12, '...jjjjcccccccc..  ...rrrpjjcccccc..  ...rrrpppjj.ccc..  ...rrrpppppp.cc..  ...rrpppp....cc..  ...rrpppp...ccc..  ...rpppppppppcc..  ............ccc..  ............ccc..  .............c...'), 'SE*': T.T(16, '..cccc...........  ..cccc...........  ..cccc...........  ..cccc...........  ..cccc...........  ...ccc...........  ....c............'), 'E*': T.T(14, '..ccccccc........  ..ccccccc........  ..ccccccc........  ..ccccccc........  ..ccccccc........  ..ccccccc........  ...cccccc........  .....cccc........  .......c.........'), 'NE!': T.T(12, '...ccccccccjjj...  ...ccccccccrrr...  ...ccccccccrrr...  ...ccccccccrrr...  ...ccccccccrrp...  ..ccccccccc......  ..ccccccccc......  ..cccccccc.......  ..cccccc.........  ...ccc...........  ...c.............'), 'NE*': T.T(11, '...ccccccccccc...  ...ccccccccccc...  ...ccccccccccc...  ...ccccccccccc...  ...cccccccccccc..  ...cccccccccccc..  ...cccccccccccc..  ....ccccccccccc..  ....ccccccccccc..  ........ccccccc..  ..........ccccc..  ...........ccc...'), 'N': T.T(12, '...cccccccccjj...  ...cccccccccrr...  ...cccccccccrr...  ...cccccccccrr...  ...cccccccccrr...  ..ccccccccccrr...  ..cccccccccccc...  ..ccccccccccc....  ..ccccccc........  ...cccc..........  ...cc............'), 'E!': T.T(12, '...jjjjjjccccc...  ...rrrrrrjjccc...  ...rrrrrrppjpp...  ...rrrrrrppppp...  ...rrrpprpppp....  ...rrrpnpppp.....  ...rrrpppppp.....  ....rrppppp......')},
 'N3': {'SE': T.T(10, '.....cccccjc.....  ...cccccccjccc...  ...ccccccjpjcc...  ...cccccjpppcc...  ...ccccjpppppc...  ...ccccppppppc...  ...cccpppppppc...  ...cccppppppp....'),
        'E': T.T(10, '.....ccccccc.....  ...cccccccccjc...  ...cccccccccjp...  ...ccccccccjpp...  ...cccccccccpp...  ...ccccccccppp...  ...ccccccpp......  ...ccccccp.......  ...cccccp........'),
        'NE': T.T(10, '........jc.......  .......jc........  .......j.........'), 'N': T.T(10, '........j........  ........j........  ........j........  .......j.........')},
}
# les barbes vues de trois quarts et de profil (y z barbe rase)
JOUES = {
 'pleine': {'SE': T.T(17, '...c.............  ...cccc.....cc...  ....ccccccccc....  .....cccccccc....'), 'E': T.T(16, '.....cc..........  .....cc..........  .....cccc........  .....cccccccc....  ......ccccccc....')},
 'B5a': {'SE': T.T(18, '.......cccccc....  .......ccnncc....  ........cccc.....'), 'E': T.T(18, '.........ccccc...  .........ccnc....  .........cccc....')},
 'B5c': {'SE': T.T(17, '...c.............  ...cc........c...  ....ccccccccc....  ........ccc......'), 'E': T.T(16, '.....cc..........  .....cc..........  .....ccc.........  ......ccccccc....  .........cccc....')},
 'B6a': {'SE': T.T(16, '...cc........c...  ...cc........c...  ...cc........c...'), 'E': T.T(15, '......cc.........  ...ccpcc.........  ...ccpcc.........  ...cppcc.........')},
 'B6b': {'SE': T.T(16, '...cc........c...  ...cc........c...  ...cccc.....cc...  ....ccc.....c....'), 'E': T.T(15, '......cc.........  ...ccpcc.........  ...ccpccc........  ...cppcccc.......  ....ppcccc.......')},
 'B6c': {'SE': T.T(16, '...cc........c...  ...cc........c...  ...ccccccccccc...  ....ccc.....c....'), 'E': T.T(15, '......cc.........  ...ccpcc.........  ...ccpccc........  ...cppcccccccc...  ....ppccc........')},
 'B4b': {'SE': T.T(18, '.......cccccc....  ......ccc...cc...  ......cc....c....'), 'E': T.T(18, '..........cccc...  .........ccc.....  .........cc......')},
 'B5b': {'SE': T.T(18, '........ccccc....  .........ccc.....  .........ccc.....  ..........c......'), 'E': T.T(18, '..........cccc...  .........cccc....  ..........ccc....  ..........cc.....')},
 'trois jours': {'SE': T.T(17, '...zz........y...  ...zzyy.yyy.yy...  ....zyyypnpyy....'), 'E': T.T(16, '......zz.........  .....zzy.........  .....zzyyy.yyy...  .....zyyyyyn.....')},
}
PLIS = {'SE': {(4, 13), (4, 14), (5, 15), (5, 16), (5, 17), (6, 18)}, 'E': {(5, 12), (6, 13), (6, 14), (7, 15), (7, 16), (7, 17), (4, 16), (5, 17), (5, 18)}, 'NE': {(5, 13), (5, 14), (6, 15), (6, 16), (6, 17), (9, 14), (9, 15), (8, 16), (8, 17), (7, 18)}, 'N': {(5, 13), (5, 14), (6, 15), (6, 16), (7, 17), (7, 18), (11, 13), (11, 14), (10, 15), (10, 16), (9, 17), (9, 18)}}      # les plis du fichu descendent vers le nœud
COUPE_NET = {**dict.fromkeys(('F3', 'F3b'), lambda c, y: y < 10), **dict.fromkeys(('F1b', 'N7c'), lambda c, y: c > 13 or y > 17), 'chignon_h': lambda c, y: y < 10, 'pics': lambda c, y: y < 10 or not 3 <= c <= 13, 'epi': lambda c, y: y < 10, 'queue': lambda c, y: c > 13 or y < 10, 'N2': lambda c, y: y > 17, 'N6': lambda c, y: y < 10, 'F4a': lambda c, y: y > 17, 'crete': lambda c, y: True}
# les épis : chaque pic a sa place sur le crâne et tourne avec la tête ; ceux des tempes ont leur hauteur selon où ils poussent
ANGLE = {'S': 0, 'SE': 45, 'E': 90, 'NE': 135, 'N': 180, 'NO': 225, 'O': 270, 'SO': 315}
PICS = {'SE': '5b 9 12', 'E': '4 7b 11', 'NE': '4 7 10b', 'N': '5 9 12b', 'NO': '4b 7 11', 'O': '4 7 10b', 'SO': '5 9 12b', 'S': '4b 7 11'}      # les colonnes des pics (b : bas) : à chaque huitième de tour ils glissent un peu, l'un sort d'un côté, un autre arrive
TEMPES = {0: 0, 45: 10, 90: 11, 135: 13, 180: 12, 225: 10, 270: 11, 315: 13}
def ecran(x, z, dir): t = radians(ANGLE[dir]); return 8+x*cos(t)+z*sin(t)
def epis(coupe, dir):
    """les pics tels qu'on les voit de cette direction, colonnes à l'écran"""
    G = {}
    if coupe == 'epi':                                   # un seul épi : sa racine et sa pointe tournent, il penche donc autrement selon la vue
        a, b = ecran(1, -2, dir), ecran(3, -4, dir); b = max(a-2, min(a+2, b))
        for i, y in enumerate((9, 8, 7, 6)):
            c = round(a+(b-a)*i/3); G[c, y] = 'c'
            if i < 2: G[c-(1 if b >= a else -1), y] = 'c'
        return G
    for c in range(4, 13): G[c, 9] = 'c'
    for pic in PICS[dir].split():
        c = int(pic.rstrip('b')); G[c, 8] = 'c'
        if 'b' not in pic: G[c, 7] = G[c+(1 if c < 9 else -1), 8] = 'c'
    for bord, angle in ((13, 90-ANGLE[dir]), (3, 270-ANGLE[dir])):
        y = TEMPES[angle % 360]; s = 1 if bord == 13 else -1
        if y: G[bord+s, y] = 'c'
    return G
GRAIN = {**dict.fromkeys(('boucles', 'frise', 'N1'), lambda c, y: (c*c*3+y*7+c*y) % 5 == 0), 'N5': lambda c, y: c % 3 == 0 and y > 9, 'N8': lambda c, y: c % 2 == 0}
MECHES = {(6, 13), (6, 14), (6, 15), (5, 16), (5, 17), (10, 14), (10, 15), (11, 16), (11, 17), (11, 18), (8, 17), (8, 18)}      # quelques mèches plus sombres, au dos et de profil
def vue(F, v, coupe):
    """les pixels pleins de la tête vue de v (jamais en reflet ici), depuis la face F"""
    G = {}; cheveu = lambda c, y: F.get((c, y)) in ('c', 'r', 'a')
    if coupe not in ('H6a', 'couronne', 'crete'):                                      # une coupe courte descend quand même sur la nuque
        F = dict(F); cotes = {c: next((F[c, y] for y in range(17, 10, -1) if cheveu(c, y)), None) for c in (3, 13)}
        for c, k in cotes.items():
            for y in range(12, 18 if v in ('N', 'NE') else 17):
                if k and not cheveu(c, y): F[c, y] = k
    if v in ('SE', 'E'):
        for y in range(3, 27):
            for c in range(-2, 19):
                k = F.get((c, y)) if y < 10 else F.get((COL[v](c, y), y)) if y < 20 else F.get((c, y))
                if y in range(10, 20) and dedans(v, c, y): k = k or F.get((max(4, min(12, COL[v](c, y))), y)) or 'p'
                elif y in range(10, 20) and k == 'p': k = None                         # une oreille : elle passe dans la tête
                if v == 'E' and (c > 13 and 8 <= y < 17 or c > 14 and y > 16): k = None               # les cheveux du côté du fond ne passent pas devant le visage
                if k: G[c, y] = k
        bas = F.get((3, 17)); court = bas not in ('c', 'r', 'a')
        if court and cheveu(3, 16):
            for c, y in (((3, 17), (4, 17), (3, 18)) if v == 'SE' else ((3, 17), (4, 17), (5, 17), (3, 18), (4, 18), (4, 19))): G[c, y] = F[3, 16]
        if bas in ('c', 'r', 'a'):
            for c, y in (((3, 18), (4, 18), (4, 19)) if v == 'SE' else ((3, 18), (4, 18), (5, 18), (6, 18), (4, 19), (5, 19), (6, 19))): G[c, y] = bas
        if v == 'E':                                                                   # les cheveux longs tombent dans le dos
            for y in range(18, 27):
                for c in range(-2, 19):
                    if y > 19: G.pop((c, y), None)
                if any(cheveu(c, y) for c in (1, 2, 3)) and F.get((2, y)) != 'p':
                    for c in range(2 if cheveu(2, y) or cheveu(1, y) else 3, 8 if y < 20 else 7 if y < 21 else 6): G[c, y] = F.get((2, y)) or F.get((3, y)) or 'c'
        return G
    f = retourne(F)
    for y in range(3, 27):
        l = {c: k for c in range(-2, 19) if (k := f.get((c, y)))}; poil = [k for k in l.values() if k in ('c', 'r', 'a')]
        if 10 <= y < 20:
            plein = 'a' if poil.count('a') > 3 or 'a' in (l.get(3), l.get(13)) else 'c' if 'c' in poil else 'r' if poil else None
            if y in (18, 19) and not plein: plein = next((k for k in (f.get((3, 17)), f.get((13, 17))) if k in ('c', 'r', 'a')), None); ras = y == 19
            else: ras = False
            l = {c: k for c, k in l.items() if k != 'p' or not plein}
            for c in range(-1, 18):
                if dedans('N', c, y) and c not in l: l[c] = plein or 'p'
            if ras and v == 'N': l.update({c: 'n' for c in range(5, 12)})
        elif y >= 20 and poil and min(l) < 5 and max(l) > 11: l = {c: 'c' for c in range(min(l), max(l)+1) if any(f.get((i, y+1)) for i in range(-2, 19)) or c % 4 != 1}      # la dernière rangée en mèches
        elif y >= 20: l = {}
        G.update({(c, y): k for c, k in l.items()})
    if v == 'NE' and not (cheveu(3, 18) or cheveu(4, 18) and cheveu(4, 17)):
        for c, y in ((13, 16), (12, 17), (13, 17), (12, 18), (13, 18), (12, 19)): G[c, y] = 'p'
    return G
MARQUES = {'cicatrice', 'rousseur', 'A9a', 'A9b', 'A9c'}
DOUX = {'F4b', 'F1b', 'F1c', 'N7c', 'B6a', 'B6b', 'B6c'}
CREUX = {(6, 13), (6, 14), (6, 15), (5, 16), (5, 17), (5, 18), (9, 14), (9, 15), (9, 16), (8, 17), (8, 18), (8, 19), (8, 20), (12, 15), (12, 16), (12, 17), (11, 18), (11, 19)}      # le creux entre deux mèches
ECLAT = {(8, 11), (9, 11), (10, 11), (9, 12), (10, 12), (11, 12), (12, 12), (11, 13), (10, 15), (10, 16), (12, 14), (13, 15), (13, 16)}                                          # un arc au sommet, puis le bord éclairé de deux mèches
def douce(im, h, ras, place):
    """refait les tons des cheveux mèche par mèche : un ton moyen, un petit éclat au sommet, du sombre entre les mèches, aux pointes et du côté à l'ombre"""
    p = im.load(); lu = lambda c, y: p[8+c+place[0], y+place[1]]; S = {(c, y) for y in range(3, 27) for c in range(-3, 19) if lu(c, y) in h}; reste, gros = set(S), set()
    while reste:                                         # les sourcils (deux pixels tout seuls) ne sont pas des cheveux
        tas = [reste.pop()]; k = 0
        while k < len(tas):
            c, y = tas[k]; k += 1
            for q in ((c+1, y), (c-1, y), (c, y+1), (c, y-1)):
                if q in reste: reste.remove(q); tas.append(q)
        if len(tas) > 2: gros |= set(tas)
    for c, y in gros:
        haut = (c, y-1) not in gros; bas = (c, y+1) not in gros; g = (c-1, y) not in gros; t = 1
        if (c, y) in ECLAT and not haut: t = 0
        if (c, y) in CREUX or c < 5 and y > 11 or g and y > 11 and c < 8 or bas or y > 19 and c < 7: t = 2
        p[8+c+place[0], y+place[1]] = h[t]
    for y in range(10, 20):                              # le crâne rasé : plus sombre sous les cheveux et du côté à l'ombre
        for c in range(3, 14):
            if lu(c, y) in ras: p[8+c+place[0], y+place[1]] = ras[1 if c < 5 or lu(c, y-1) in h else 0]
    return im
def _peindre(im, dir, coupe, poil='brun', peau='claire', barbe=None, objets=(), accent=T.ROUGE, yeux='bleu', place=(0, 0), couleurs=None, **_):
    """pose la tête sur un corps nu (perso(..., nu=True)), à l'endroit que dit lambda_.DERNIER['tete']"""
    m = dir in L.VERS; v = L.VERS.get(dir, dir); p = im.load(); a, h = ([hx(c) for c in (t[n] if n in t else n).split()] for t, n in ((PEAU, peau), (POIL, poil))); mix = lambda a, b, f: tuple(round(a[i]*(1-f)+b[i]*f) for i in range(3))+(255,)
    ac = [hx(c) for c in accent.split()]; chauve = coupe in ('H6a', 'couronne', 'crete')
    COUL = {'K': hx('1a161e'), 'G': hx('ffdc30'), 'g': hx('c88410'), 'F': hx('ff7aa8'), 'r': hx('c4583c'), 'W': hx('ffffff'), 'L': hx('ffd050'), 'e': hx('8a5408'), 'k': hx('463f54'), 'b': mix(ac[1], N, .32), 'y': mix(a[0], h[2], .26), 'z': mix(a[0], h[2], .4)}; reflet, demi, ras = mix(a[0], hx('ffe0b8'), .22 if peau in ('foncée', 'mate') else .5), mix(a[0], a[2], .5), (mix(a[0], h[2], .4), mix(a[0], h[2], .6))
    COUL.update({k: hx(c) for k, c in (couleurs or {}).items()})                                 # une autre couleur de cicatrice (r), de métal (G g L e), de cuir (K k)
    def met(c, y, k):
        x, y = 8+c+place[0], y+place[1]
        if 0 <= x < L.W and 0 <= y < L.H: p[x, y] = k
    def matiere(o, S):
        """la matière d'un accessoire, sur ses cases à l'écran : la lumière vient toujours d'en haut à droite"""
        if o == 'cache-œil':                                                                  # du cuir : le bord du haut à droite accroche la lumière
            for c, y in S: met(c, y, COUL['k'] if y == 15 and c > 11 or y > 15 and ((c+1, y) not in S and y < 18 or (c+1, y+1) not in S and y == 16) else COUL['K'])
        if o == 'serre-tête':                                                                 # un ruban : un éclat, un bout sombre, et son ombre sur les cheveux
            for c, y in S:
                met(c, y, mix(ac[0], (255, 255, 255), .22) if c in (10, 11) and y < 13 else COUL['b'] if c < 4 else ac[1] if c < 7 or c % 3 == 0 and len(S) > 6 or len(S) < 6 and y == 12 else ac[0])
                x_, y_ = (c, y+1) if len(S) > 6 else (c-1, y); z = p[8+x_+place[0], y_+place[1]]
                if z in h[:2]: met(x_, y_, h[h.index(z)+1])
    peau_ = lambda c, y: coupe in ('H6a', 'H6b', 'couronne', 'crete') or p[8+c+place[0], y+place[1]] not in h                                 # une marque est sur la peau : elle passe sous les cheveux
    if v == 'S':
        lettres = {'#': N, 'K': COUL['K'], 'H': h[0], 'M': h[1], 'D': h[2], 'p': a[0], 's': a[2], 'W': COUL['W'], 'x': hx('c8c4bc'), 'B': hx(T.YEUX[yeux]), 'A': ac[0], 'a': ac[1], 'G': COUL['G'], 'g': COUL['g'], 'F': COUL['F'], 'r': COUL['r'], 'P': reflet, 'q': demi, 'h': ras[0], 'i': ras[1], **{q: COUL[q] for q in 'Lebyz'}}
        for g, sous in ((T.VISAGE, 0), (T.COUPES[coupe], 0), (T.BARBES.get(barbe, {}), 0), *((T.OBJETS[o], o in MARQUES) for o in objets)):
            for y, r in g.items():
                for i, k in enumerate(r):
                    if k != '.' and (not sous or peau_(i+8-len(r)//2, y)): met(i+8-len(r)//2, y, lettres[k])
        for o in objets: matiere(o, {q for q in grille(T.OBJETS[o], {})})
        return im
    net = COUPE_NET.get(coupe, lambda c, y: False); F = {(c, y): 'p' for y in range(10, 20) for c in range(3, 14) if dedans('N', c, y)}
    F.update({q: k for q, k in grille(T.COUPES[coupe], CHEVEU).items() if not net(*q) and not (k == 'c' and q[1] == 15 and coupe in ('H6a', 'H6b', 'couronne', 'arriere') and 4 < q[0] < 12)})
    sourcils = coupe in ('H6a', 'H6b', 'couronne', 'arriere', 'crete')
    for o in objets:
        if o in ('fichu', 'foulard'): F.update({(c, y): k for (c, y), k in grille(T.OBJETS[o], CHEVEU).items() if (c < 14 and y < 20)}); F.update({(c, y): 'a' for y in range(11, 14) for c in range(3, 14) if o == 'foulard'})
    if m: F = retourne(F)
    if barbe or objets: pass
    G = vue(F, v, coupe if 'fichu' not in objets else ''); C = COUCHES.get(coupe, {}) if 'fichu' not in objets else {}; couches = [*C.get(v, []), *C.get(v+('*' if m else '!'), [])]
    if 'bandeau' in objets or 'foulard' in objets: couches += NOEUD[v]
    if 'bandeau' in objets: G.update({(c, y): 'a' for y in (13, 14) for c in range(3, 14) if (c, y) in G})
    if coupe in ('pics', 'epi') and 'fichu' not in objets: G.update({(16-c if m else c, y): k for (c, y), k in epis(coupe, dir).items()})
    if 'fichu' in objets and v in ('N', 'NE'): G = {q: 'a' if k in 'cn' else k for q, k in G.items()}
    if 'fichu' in objets: G.update({q: 'b' for q in PLIS[v] if G.get(q) == 'a'})
    else:
        for w in (v, v+('*' if m else '!')): G.update({q: k for q, k in grille(RETOUCHE.get(coupe, {}).get(w, {}), {}).items() if G.get(q) != 'a'})
    if 'fichu' in objets: couches += [('l', 20, 6, 'aaaaa .aaa. ..a..')] if v == 'N' else [('l', 20, 4, 'aaaaa .aaa. ..a..')] if v == 'NE' else [('l', 20, 9 if v == 'SE' else 8, 'aaa .a.')]
    grain = GRAIN.get(coupe)
    def ton(c, y, k, boite=None):
        """le ton d'un pixel, à l'écran (c déjà retourné)"""
        if boite: x0, y0, x1, y1 = boite; u, w = (c-(x0+x1)/2)/((x1-x0)/2+.8), (y-(y0+y1)/2)/((y1-y0)/2+.8)
        else: u, w = (c-8)/5.8, (y-14)/5.3
        d = .55*u-.62*w+.55*sqrt(max(0, 1-u*u-w*w)); t = 0 if d > .56 else 1 if d > -.02 else 2
        if not boite and y > 18: t = 0 if u > .6 else 2 if u < -.6 else 1
        if boite and y1-y0 > 4: t = 2 if u < -.5 or y == y1 and y1-y0 > 5 else 0 if u > .2 and y < y1-1 else 1
        if boite and k == 'm': k, t = 'c', min(2, t+1)
        if k == 'c':
            if grain and not boite and grain(c, y) or not grain and not boite and v != 'SE' and (c, y) in MECHES: t = min(2, t+1)
            return h[t]
        if k == 'a': return ac[0 if t == 0 or t == 1 and u > -.2 else 1]
        if k == 'r': return ras[0 if u > -.45 else 1]
        if k == 'n': return a[2]
        if k in 'HMj': return h['HMj'.index(k)]
        if k == 'b' and t == 0: return ac[1]
        if k == 'u': return ras[1]
        return COUL[k]
    e = (lambda c: 16-c) if m else (lambda c: c)
    def pose(cases, trait, boite=None):
        S = {(e(c), y): k for (c, y), k in cases.items()}
        for c, y in S:
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (c+i, y+j) not in S and (trait or (c+i, y+j) not in tete): met(c+i, y+j, N)
        for (c, y), k in S.items():
            if k != 'p': met(c, y, ton(c, y, k, boite)); continue
            haut, gauche = S.get((c, y-1)), S.get((c-1, y)); w = a[0]
            if haut in ('c', 'r', 'a', 'j', 'u', 'b') and y <= 16 or gauche != 'p' and (y > 15 or not chauve): w = a[2]
            elif chauve and y <= 15 and c < 7: w = a[2] if c < 4 or y > 12 and c < 5 else demi if c < 6 else a[0]
            elif chauve and (c, y) in ((10, 11), (11, 11), (10, 12), (11, 12), (12, 12), (11, 13)): w = reflet
            elif chauve and y > 17 and c < 7: w = demi
            met(c, y, w)
        return S
    def lit(t):
        s, y0, x0, r = t; cases = {(x0+i, y0+j): k for j, l in enumerate(r.split()) for i, k in enumerate(l) if k != '.'}; xs, ys = [e(c) for c, _ in cases], [y for _, y in cases]; return cases, (min(xs), min(ys), max(xs), max(ys))
    tete = set()
    for t in couches:
        if t[0] == 'd': cases, b = lit(t); pose(cases, True, b)
    tete = set(pose(G, True))
    if chauve and v in ('E', 'SE') and coupe != 'couronne':                                       # l'oreille
        for c, y in ((6, 16), (7, 16), (6, 17)) if v == 'E' else ((4, 16), (4, 17)): met(e(c), y, a[2])
    if v in YEUX:
        for c in YEUX[v]:
            c0 = 15-c if m else c; met(c0, 16, N); met(c0+1, 16, COUL['W']); [met(c0+i, 17, hx(T.YEUX[yeux])) for i in (0, 1)]
        if sourcils:
            for c in ((7, 8, 11, 12) if v == 'SE' else (10, 11)): met(e(c), 15, h[2 if e(c) < 8 else 1])
    for t in couches:
        if t[0] != 'd': cases, b = lit(t); pose(cases, t[0] == 'f', b if coupe != 'crete' or t[3][0] == 'a' else None)
    if barbe in JOUES and v in YEUX:
        B = grille(JOUES[barbe][v], {}); garde = {(e(c), y): p[8+e(c)+place[0], y+place[1]] for c in range(17) for y in (16, 17) if any(c in (x, x+1) for x in YEUX[v])}
        pose({q: k for q, k in B.items() if k != 'n'}, False, (3, 15, 13, 21))
        for (c, y), k in B.items(): met(e(c), y, a[2] if k == 'n' else a[0] if k == 'p' else h[0 if e(c) > 10 else 1 if e(c) > 5 else 2] if k == 'c' else COUL.get(k) if k in 'yz' else ton(e(c), y, k))
        for (c, y), k in garde.items(): met(c, y, k)
    elif barbe and v in YEUX:
        B = grille(T.BARBES[barbe], CHEVEU); B = retourne(B) if m else B; haut_, bas_ = {}, {}
        for y in range(16, 27):
            for c in range(-1, 18):
                k = B.get((COL[v](c, y), y))
                if k in ('c', 'r', 'a') and (y > 19 or dedans(v, c, y) and c >= (5 if v == 'SE' else 7)) and not (v == 'E' and c > (12 if y > 19 else 13)): (haut_ if y < 20 else bas_)[c, y] = k
        cy = [y for _, y in {**haut_, **bas_}]; b = (3, min(cy)-3, 13, max(cy)+1)
        if bas_: tete |= {(e(c), y) for c, y in haut_}; pose(bas_, False, b); [met(e(c), y, ton(e(c), y, k, None)) for (c, y), k in bas_.items() if y == 20 and dedans(v, c, 19)]
        for (c, y), k in haut_.items():
            if not (y < 18 and any(c in (x, x+1) for x in YEUX[v])): met(e(c), y, h[0 if e(c) > 9 else 1 if e(c) > 6 else 2] if k == 'c' else ton(e(c), y, k))
    for o in objets:
        if o in ('fichu', 'foulard', 'bandeau', 'lunettes'): continue
        O = grille(T.OBJETS[o], {'A': 'a'}); O = retourne(O) if m else O
        if o == 'boucles d\'oreilles':
            for c in {'SE': (4,), 'E': (7,), 'NE': (12,), 'N': (2, 14)}[v]: met(e(c), 17, COUL['G']); met(e(c), 18, COUL['g'])
        elif o == 'serre-tête': matiere(o, {(e(c), y) for c, y in {'SE': [(c, 11) for c in range(3, 14)], 'E': [(8, y) for y in range(10, 15)], 'NE': [(12, 11), (13, 12), (13, 13)], 'N': []}[v]})
        elif o in ('fleur', 'ruban'):                                                           # à la gauche de la personne : loin dans une vue, près dans son reflet
            cx = {'SE': (13, 4), 'E': (None, 6), 'N': (4, 4), 'NE': (4, 12)}[v][m] if o == 'fleur' else {'SE': (11, 5), 'E': (9, 6), 'N': (5, 5), 'NE': (5, 11)}[v][m]
            if cx is None: continue
            if o == 'fleur': [met(e(cx)+i, 11+j, COUL['G' if not i and not j else 'F']) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
            else: cases, b = lit(('f', 9, cx-2, 'aa.aa aaaaa')); pose(cases, True, b); met(e(cx), 10, ac[1])
        elif o == 'cache-œil': matiere(o, {(e(c), 15) for c in range(3, 14)} | {(e(c), y) for y in range(16, 20) for c in range(3, 15) if v in YEUX and O.get((COL[v](c, y), y)) and dedans(v, c, y)})
        elif v in YEUX:
            for y in range(12, 21):
                for c in range(3, 15):
                    k = O.get((COL[v](c, y) if y < 20 else c, y))
                    if k and dedans(v, c, y) and not (v == 'E' and c == 8) and peau_(e(c), y): met(e(c), y, COUL[k] if k == 'r' else ton(e(c), y, k))      # r : la peau rougie (une cicatrice, des taches), pas des cheveux rasés
    return im
# les lunettes de corne : une monture autour de chaque œil, le pont sur le nez, les branches jusqu'aux oreilles
MONTURE = {15: '.oO.', 16: 'o..O', 17: 'o..O', 18: '.oo.'}; CORNE = {'o': '3c2414', 'O': '6a4424'}
BRANCHES = {'S': (3, 8, 13), 'SE': (3, 4, 5), 'E': (6, 7, 8, 13), 'NE': (12, 13), 'N': ()}
def lunettes(im, dir, place, peau):
    m = dir in L.VERS; v = L.VERS.get(dir, dir); p = im.load(); a = [hx(c) for c in PEAU.get(peau, peau).split()]; o = lambda c, y: (8+(16-c if m else c)+place[0], y+place[1])
    for c in BRANCHES[v]:
        if v != 'NE' or p[o(c, 16)] in a: p[o(c, 16)] = hx(CORNE['o'])
    for x in {'S': (5, 10), **YEUX}.get(v, ()):
        for y, r in MONTURE.items():
            for i, k in enumerate(r):
                if k != '.': p[o(x-1+(3-i if m else i), y)] = hx(CORNE[k])
def peindre(im, dir, coupe, poil='brun', peau='claire', barbe=None, place=(0, 0), **k):
    """la tête, dessinée à part puis posée sur le corps ; ses cheveux refaits par mèches si elle est dans DOUX"""
    t = _peindre(Image.new('RGBA', im.size), dir, coupe, poil=poil, peau=peau, barbe=barbe, place=place, **k)
    if coupe in DOUX or barbe in DOUX:
        a, h = ([hx(c) for c in (d[n] if n in d else n).split()] for d, n in ((PEAU, peau), (POIL, poil))); mix = lambda f: tuple(round(a[0][i]*(1-f)+h[2][i]*f) for i in range(3))+(255,)
        douce(t, h, [mix(.4), mix(.6)], place)
    if 'lunettes' in k.get('objets', ()): lunettes(t, dir, place, peau)
    im.alpha_composite(t); return im
def habille(dir, pas=0, marche=None, habit='6a5a4c 4a3c32 2a201a', **k):
    """un habitant : le corps en habit uni, et sa tête"""
    L.rendu('A'); L.TONS['main'] = T.MAINS[k.get('peau', 'claire')]; L.TONS['habit'] = [hx(c) for c in habit.split()]
    im = L.perso('2', dir, pas, marche, nu=True); return peindre(im, dir, place=L.DERNIER['tete'], **k)
# les coiffures attachées, dessinées en partant du dos
def attachees():
    MIR = lambda s: ' '.join(r[::-1] for r in s.split())
    SOMBRE = str.maketrans('HM', 'MD')
    def natte(c, y, k='j'):
        """une natte couchée, trois rangs de haut : des brins en biais, séparés d'un trait sombre ; plus sombre à gauche"""
        t = ('HMj', 'HHj', 'jHM')[y % 3][(c+y//3) % 3]
        if c < 6: t = {'H': 'M', 'M': 'j'}.get(t, t)
        return k if t == 'j' else t
    def rang(y, a=3, b=13, k='j'): return ''.join(natte(c, y, k) if a <= c <= b else '.' for c in range(17))
    def face(base, *couches):
        """la vue de face : la tête, et des pièces derrière elle (d) ou devant (f), cernées de noir"""
        g = {(i+8-len(r)//2, y): k for y, r in base.items() for i, k in enumerate(r) if k != '.'}
        for s, y0, x0, r in couches:
            P = {(x0+i, y0+j): k for j, l in enumerate(r.split()) for i, k in enumerate(l) if k != '.'}
            if s == 'd': P = {q: k for q, k in P.items() if q not in g}
            for (c, y) in list(P):
                for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (c+i, y+j)
                    if q not in P and (s == 'f' or q not in g): g[q] = '#'
            g.update(P)
        ys = [y for _, y in g]; return {y: ''.join(g.get((c, y), '.') for c in range(-4, 21)) for y in range(min(ys), max(ys)+1)}
    def coupe(nom, base, avant=(), couches=None, retouche=None, net=None, doux=False):
        T.COUPES[nom] = face(base, *avant); COUCHES[nom] = couches or {}; RETOUCHE[nom] = retouche or {}
        if net: COUPE_NET[nom] = net
        if doux: DOUX.add(nom)
    G = lambda y, s: {y+i: r for i, r in enumerate(s.split())}
    hors = lambda c, y: not 3 <= c <= 13 or y < 10
    # --- F10 : des nattes roulées sur les oreilles
    B3 = G(9, '.....#######..... ...##MHHDHHH##... ..#DMMHHDHHHHH#.. ..#DMMHDsDHHHH#.. ..#DMMDsppDHHH#.. ..#DMDsppppsHH#.. ..#DDsppppppsM#.. ...D.........M...')
    ROND = '.HHH. HMjjH HjHMj HMjjM .MMM.'; RONDg = '.MMM. MjjjM MjMjj jMjjj .jjj.'
    D_ = lambda s: s.replace('j', 'D')
    coupe('F10', B3, [('d', 13, -1, D_(RONDg)), ('d', 13, 13, D_(ROND))], {'SE': [('f', 13, 1, RONDg), ('d', 13, 13, '.HH. HjjH HjHM MjjM .MM.')], 'E': [('f', 13, 4, ROND)], 'NE': [('f', 13, 11, ROND), ('d', 13, 0, '.MM. MjjM MjMj jjMj .jj.')], 'N': [('d', 13, -1, RONDg), ('d', 13, 13, ROND)]}, net=hors)
    # --- F9 : les couettes. De dos : une raie, chaque moitié tirée vers son élastique, la nuque dégagée
    F = G(9, '.....#######..... ...##MMHDHHH##... ..#DMMHHDHHHHH#.. ..#DMHHMDHHHHH#.. ..#DMMMDsHHHHM#.. ..#DMMDsppHHMM#.. ..#DMsppppppMM#.. ...D.........M...')
    def eclaire(rangs, raie):
        """la même vue en reflet : la lumière reste à droite de l'écran, les deux moitiés échangent leurs tons"""
        a, b = str.maketrans('MjH', 'HMH'), str.maketrans('HM', 'Mj'); return {y: r[:raie].translate(a)+r[raie]+r[raie+1:].translate(b) for y, r in rangs.items()}
    HN = G(10, '.....MMMjHHH..... ...MMMMMjHHHHH... ...jMMMMjHHHHM... ...MjMMMjHHHMH... ...MMjMMjHHMHH... ...jMMjMjHMHHM... ...MjMMjjMHHMM... ...njMMnpnHMMn... ...nnnpppppppn... ....npppppppp....')
    HNE = G(10, '.....MjHHHHH..... ...MMMjHHHHHHH... ...jMMjHHHHHHM... ...MjMjHHHHHMH... ...MMjjHHHHMHH... ...jMMjHHHMHHM... ...MjMjHHMHHMp... ...njMnnMHHMnp... ...nnnppppppp.... ....nppppppp.....')
    HE = G(11, '.......jcc....... ......j..jc...... ...j.jc...jc..... ....jc.j...jc.... ...jc...j........ ....jccc......... ...nnjcc......... ...nnnn..........')
    HAUT = {'N': HN, 'NE!': HNE, 'NE*': eclaire(HNE, 6), 'E': HE}
    def queue(l, sens=1):
        """une couette qui jaillit de l'élastique, s'arrondit et tombe en pointe ; ses mèches suivent la courbe"""
        r = {'d': '.HHM aHHHM aHMHH .HMHM ..HMM ..MHM ..HM. ..Mj. ...j.', 'g': '.MMj aMMMj ajMMM .jMMj ..jMj ..jMj ..jj. ..jj. ...j.'}[l]; r = ' '.join(x.ljust(5, '.') for x in r.split()); return r if sens > 0 else MIR(r)
    DV = lambda s: s.replace('j', 'D')
    coupe('F9a', F, [('d', 9, -2, DV(queue('g', -1))), ('d', 9, 14, DV(queue('d')))], {
     'SE': [('d', 9, -1, MIR('.ccc. acccc acccc .cccc ..ccc ..ccc ..cc. ...c.')), ('d', 10, 14, 'acc .cc .cc .c.')],
     'E': [('f', 9, 1, '...cc.. .cccca. ccccca. cccc... cccc... .ccc... .ccc... ..cc... ..c....')],
     'NE': [('d', 10, 0, '.cca ccca ccc. .cc. .c..'), ('f', 10, 11, 'aa.... cccc. acccc .cccc ..ccc ..ccc ..cc. ...c.')],
     'N': [('d', 9, -2, queue('g', -1)), ('d', 9, 14, queue('d'))]}, HAUT, net=hors)
    BN = G(10, '.....MMMjHHH..... ...MMMMMjHHHHH... ...MMMMjjHHHHH... ...MMMjMjHMHHH... ...MMjMMjHHMHH... ...jMjMMjHHMHM... ...jjMMjnMHHMM... ...jjMjnpnHHMM... ...njjnpppnMMn... ....nnppppppn....')
    BNE = G(10, '.....MjHHHHH..... ...MMMjHHHHHHH... ...MMjjHHHHHHH... ...MjMjHMHHHHH... ...jMMjHHMHHHH... ...jMMjHHHMHHM... ...jMjjMHHHMHp... ...jjnnnMHHMMp... ...njnppnMMMn.... ....nppppnnn.....')
    coupe('F9b', F, [('f', 17, 0, '.aa. .MM. MMMD DMMD DMD. .DD. ..D.'), ('f', 17, 13, '.AA. .HH. MHHH MHHM .HHM .HM. .M..')], {
     'SE': [('f', 17, 2, '.aa. .cc. cccc cccc ccc. .cc. ..c.'), ('d', 17, 13, 'aa. .cc ccc .cc .c.')],
     'E': [('f', 17, 4, '.aa. .cc. cccc cccc cccc .cc. .c..')],
     'NE': [('f', 17, 10, '.aa. .cc. cccc cccc .ccc .cc. .c..'), ('d', 17, 1, '.aa .cc ccc cc. .c.')],
     'N': [('f', 17, 1, '.aa. .cc. cccc cccc ccc. .cc. ..c.'), ('f', 17, 12, '.aa. .cc. cccc cccc .ccc .cc. .c..')]},
     {'N': BN, 'NE!': BNE, 'NE*': eclaire(BNE, 6)}, net=lambda c, y: not 3 <= c <= 13 or y > 19)
    # --- F4a, les tresses : le même dos ; la tresse proche passe devant, celle du fond derrière la tête
    TG, TD = 'Mj jM Mj jM aa .j', 'HM MH HM MH aa H.'
    COUCHES['F4a'].pop('NE'); COUCHES['F4a'].update({'NE!': [('f', 17, 12, TD), ('d', 17, 1, 'MM jM Mj jM')], 'NE*': [('f', 17, 12, 'jM Mj jM Mj aa j.'), ('d', 17, 1, 'HH HM MH HM')], 'N': [('f', 17, 2, TG), ('f', 17, 13, TD)]})
    RETOUCHE['F4a'] = {'N': BN, 'NE!': BNE, 'NE*': eclaire(BNE, 6)}
attachees()
C_ = T.CHATAIN; t = T
GENS = [('H1 bol', dict(coupe='bol')), ('H2 court', dict(coupe='court', poil='noir', peau='mate', yeux='marron', habit=t.bleu)), ('H3 mèche', dict(coupe='meche', poil='blond', habit=t.mousse)), ('H4 en pics', dict(coupe='pics', poil='roux', habit=t.brun)), ('H5a dans le cou', dict(coupe='H5a', poil='noir', habit=t.prune)), ('H5b derrière', dict(coupe='H5b', poil=C_, habit=t.bleu)),
 ('H6a chauve', dict(coupe='H6a', poil='noir', peau='foncée', yeux='marron', habit=t.ocre)), ('H6b rasé', dict(coupe='H6b', poil='noir', habit=t.gris)), ('H7 crête', dict(coupe='crete', poil='roux', peau='rose', habit=t.gris)), ('H8 chignon', dict(coupe='chignon_h', poil=C_, peau='mate', habit=t.bleu)), ('H9 dégarni', dict(coupe='couronne', habit=t.mousse)), ('H10 en arrière', dict(coupe='arriere', poil='noir', habit=t.prune)),
 ('H11 frisé', dict(coupe='frise', poil='noir', peau='foncée', yeux='marron', habit=t.ocre)), ('H12 épi', dict(coupe='epi', poil='roux', habit=t.bleu)), ('N1 bouclé', dict(coupe='N1', peau='mate', yeux='marron', habit=t.mousse)), ('N2 catogan', dict(coupe='N2', poil='noir', yeux='gris', habit=t.bleu)), ('N3 raie', dict(coupe='N3', poil='blond', habit=t.brun)), ('N4 banane', dict(coupe='N4', poil='noir', peau='rose', habit=t.ocre)),
 ('F1a épaules', dict(coupe='F1a', poil='roux', habit=t.mousse)), ('F1b carré penché', dict(coupe='F1b', yeux='marron', habit=t.ocre)), ('F1c mèche sur l\'œil', dict(coupe='F1c', yeux='marron', habit=t.ocre)), ('F2 queue', dict(coupe='queue', poil='blond', habit=t.bleu)), ('F3a chignon', dict(coupe='F3', habit=t.prune)), ('F3b et lâchés', dict(coupe='F3b', habit=t.prune)), ('F4a tresses', dict(coupe='F4a', poil='noir', peau='mate', yeux='marron', habit=t.ocre)), ('F4b couronne', dict(coupe='F4b', poil='blond', habit=t.prune)),
 ('F5a plongeant', dict(coupe='F5a', poil='noir', habit=t.gris)), ('F5b ondulé', dict(coupe='F5b', poil='roux', yeux='vert', habit=t.mousse)), ('F6 boucles', dict(coupe='boucles', peau='foncée', yeux='marron', habit=t.ocre)), ('F7 garçonne', dict(coupe='garconne', poil=C_, peau='rose', habit=t.brun)), ('F8 tresse', dict(coupe='F8', poil='blond', accent=t.CYAN, habit=t.prune)), ('F9a couettes hautes', dict(coupe='F9a', habit=t.gris)), ('F9b couettes basses', dict(coupe='F9b', poil='roux', habit=t.gris)), ('F10 nattes roulées', dict(coupe='F10', poil='blond', habit=t.mousse)),
 ('N5 dreads', dict(coupe='N5', peau='foncée', yeux='marron', habit=t.gris)), ('N6 macarons', dict(coupe='N6', poil='roux', yeux='vert', habit=t.bleu)), ('N7a un côté rasé', dict(coupe='N7', poil='blond', habit=t.prune)), ('N7b côtés rasés', dict(coupe='N7b', poil='blond', habit=t.prune)), ('N7c rasé et long', dict(coupe='N7c', poil='blond', habit=t.prune)), ('N8 nattes', dict(coupe='N8', poil='noir', peau='foncée', yeux='marron', habit=t.mousse))]
OBJETS = [('B1 courte', dict(coupe='court', barbe='courte')), ('B2 pleine', dict(coupe='court', poil='roux', barbe='pleine', habit=t.mousse)), ('B4a moustache', dict(coupe='meche', poil=C_, barbe='B4a', yeux='vert', habit=t.prune)), ('B4b tombante', dict(coupe='court', poil='roux', barbe='B4b', yeux='vert', habit=t.mousse)),
 ('B5a bouc', dict(coupe='court', barbe='B5a', habit=t.gris)), ('B5c collier', dict(coupe='court', barbe='B5c', habit=t.gris)), ('B5b pointu', dict(coupe='N3', barbe='B5b', habit=t.bleu)), ('B6a pattes', dict(coupe='arriere', barbe='B6a', habit=t.ocre)), ('B6b côtelettes', dict(coupe='arriere', barbe='B6b', habit=t.ocre)), ('B6c et moustache', dict(coupe='arriere', barbe='B6c', habit=t.ocre)), ('B7 trois jours', dict(coupe='pics', poil='noir', barbe='trois jours', yeux='gris', habit=t.brun)), ('A1 bandeau', dict(coupe='bol', poil='noir', peau='mate', objets=['bandeau'], habit=t.brun)), ('A2 cache-œil', dict(coupe='H5a', objets=['cache-œil'], habit=t.gris)),
 ('A3 boucles', dict(coupe='garconne', poil='noir', peau='foncée', yeux='marron', objets=['boucles d\'oreilles'], habit=t.prune)), ('A4 lunettes', dict(coupe='meche', poil='gris', objets=['lunettes'], habit=t.bleu)), ('A5 cicatrice', dict(coupe='court', poil='blond', peau='rose', objets=['cicatrice'], habit=t.brun)), ('A6 fleur', dict(coupe='F1a', objets=['fleur'], habit=t.mousse)), ('A7 fichu', dict(coupe='bol', peau='rose', objets=['fichu'], habit=t.ocre)), ('A9a bande', dict(coupe='crete', poil='noir', objets=['A9a'], habit=t.gris)),
 ('A9b griffes', dict(coupe='pics', objets=['A9b'], yeux='gris', habit=t.brun)), ('A9c trait', dict(coupe='H6a', poil='noir', peau='rose', objets=['A9c'], habit=t.gris)), ('A10 rousseur', dict(coupe='garconne', poil='roux', objets=['rousseur'], yeux='vert', habit=t.mousse)), ('A11 ruban', dict(coupe='queue', poil='roux', objets=['ruban'], accent=t.CYAN, habit=t.bleu)), ('A14 foulard', dict(coupe='F1b', poil='noir', peau='mate', objets=['foulard'], habit=t.ocre)), ('A15 serre-tête', dict(coupe='F1a', poil='blond', objets=['serre-tête'], habit=t.gris))]
OBJETS = [g for g in OBJETS if g[0].split()[0] not in ('A7', 'A14')]      # fichu et foulard retirés : ils cachent les cheveux, donc la personne
def planche(nom, gens, colonnes=3, Z=4):
    CW, CH, G, TI = 24, 36, 30, 6; n = -(-len(gens)//colonnes); W, H = (G+CW*8)*colonnes, TI+CH*n; o = Image.new('RGBA', (W, H), hx('5a8a3c')); g = ImageDraw.Draw(o); g.rectangle((0, 0, W, TI-1), fill=hx('16240f'))
    for i, (_, k) in enumerate(gens):
        x0, y0 = (i//n)*(G+CW*8), TI+(i % n)*CH; g.rectangle((x0, y0, x0+G-1, y0+CH), fill=hx('16240f'))
        for j, d in enumerate(L.DIRS): o.alpha_composite(habille(d, **k).crop((4, 2, 28, 38)), (x0+G+CW*j, y0))
    o = o.convert('RGB').resize((W*Z, H*Z), 0); g = ImageDraw.Draw(o); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13 if Z < 6 else 19)
    for i, (t, _) in enumerate(gens): a, *b = t.split(' ', 1); g.multiline_text((((i//n)*(G+CW*8)+G/2)*Z, (TI+(i % n)*CH+CH/2)*Z), '\n'.join([a, *b]), font=f, fill='#ffd84a', anchor='mm', align='center')
    for c in range(colonnes):
        for j, t in enumerate(('face', 'face dr.', 'droite', 'dos dr.', 'dos', 'dos g.', 'gauche', 'face g.')): g.text(((c*(G+CW*8)+G+CW*j+CW/2)*Z, TI*Z/2), t, font=f, fill='#ffffff', anchor='mm')
    o.save(os.path.join(L.D, nom)); print(nom, o.size)
def planches():
    """toutes les têtes, en planches courtes"""
    femme = lambda n: n[0] == 'F' or n[:2] in ('N6', 'N7', 'N8'); h, f = [g for g in GENS if not femme(g[0])], [g for g in GENS if femme(g[0])]; b, a = [g for g in OBJETS if g[0][0] in 'BL'], [g for g in OBJETS if g[0][0] == 'A']
    os.makedirs(os.path.join(L.D, 'tetes'), exist_ok=True)
    for i, (nom, g) in enumerate((('hommes', h[:9]), ('hommes', h[9:]), ('femmes', f[:9]), ('femmes', f[9:]), ('barbes', b), ('accessoires', a[:7]), ('accessoires', a[7:]))): planche(f'tetes/{i+1}-{nom}.png', g, 1, 6); print('   ', ', '.join(n for n, _ in g))
if __name__ == '__main__': planches()
