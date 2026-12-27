"""Le plan de la nouvelle île (v0.4) : un schéma à valider avant les vrais dessins. La vieille carte n'est qu'une intention : mêmes royaumes, mêmes lieux, mêmes noms, à peu près aux mêmes endroits ; les routes, les murailles, les pontons et la place des bâtiments sont repensés.
    python3 scripts/dessin/plan.py              -> art/plan/ile.png, un détail par grand lieu, et le contrôle
    python3 scripts/dessin/plan.py vue <png> x0 y0 x1 y1 <pixels par unité>
Les données sont ici, en unités de la carte (x vers l'est, y vers le sud, 1 unité = 20 cases, environ 11 m) ; elles sortent dans art/plan/ile.json. Le jeu ne lit rien de tout ça."""
import sys, os, json, math, random
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import lettres as LE
hx = lambda c, a=255: (int(c[:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)
def P_(t): return [tuple(float(q) for q in m.split(',')) for m in t.split()]

# ================================================================== la géométrie
def lisse(p, ferme=False, n=8):
    """une courbe qui passe par tous les points (Catmull-Rom)"""
    q = [np.array(a, float) for a in p]; N = len(q); out = []
    if N < 3: return [tuple(a) for a in q]
    for i in range(N if ferme else N-1):
        a, b_, c, d = (q[(i-1) % N], q[i], q[(i+1) % N], q[(i+2) % N]) if ferme else (q[max(i-1, 0)], q[i], q[i+1], q[min(i+2, N-1)])
        for k in range(n): t = k/n; out.append(tuple(.5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3)))
    if not ferme: out.append(tuple(q[-1]))
    return out
def echantillon(p, pas):
    out = []
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        n = max(1, int(math.hypot(x1-x0, y1-y0)/pas)); out += [(x0+(x1-x0)*k/n, y0+(y1-y0)*k/n) for k in range(n)]
    return out+[p[-1]]
# ------------------------------------------------------------------ le relief et l'eau
COTE = P_('22.4,15.4 23.6,11.4 26.6,8 31,5.5 37,3.8 44,2.7 50,2.2 56,3 62,4.4 68,6.8 71,11 72.6,16.4 76.4,22.4 79.8,27 81.8,31.4 84.2,35 87,37 88.4,35.4 87.4,33 88.8,31 91,32 92.5,30 95.2,30 96.8,32.4 95.8,36.4 94.2,38.6 97,41 98.6,43.6 98.8,46 100.6,48 101.8,50 100.4,52.4 97.8,54 96.3,57 95.8,60.4 95.6,63.6 94,66.8 92,70 89.8,74 87,77.6 84.6,80.2 81.5,81.6 79,79.8 79.4,76.8 76,75.2 72.5,75.8 69.6,76.6 68.6,79.2 66,80.8 63,82.6 54,83.2 44,83 38.5,82.2 35.2,80.4 32.4,80.2 30.4,79.2 29.8,77.2 31,75.8 31.6,74 32.6,72 32.7,69 32.7,64 32.7,59.4 31.8,56.9 29,55.7 25.4,55.7 21.6,54.6 17.6,53 16.4,51 18.4,48.8 18,43 18.7,35 19.7,27 21.4,20')
ILOT = P_('97.7,60.4 97.4,57 98.8,54.8 101.4,53.7 105.4,53.8 108,55.6 108.8,59.4 108.7,64.6 107.4,68 104,69.4 100,68.9 97.9,66.6 97.5,63.4')      # la place forte du roi : une île, un seul pont
MOLE = P_('18,52.4 15.4,53.6 13.6,56 12.8,59.2 12.8,62.6')      # la digue de pierre qui abrite le palais flottant
LACS = {'le lac du camp': P_('27.6,38.8 28.8,36.4 31.6,35.5 35,36.3 38.4,35.7 41.2,36.7 41.9,39.2 40.2,41.7 36.8,42.7 32.8,43.2 29.6,42.5 27.9,41'), "l'étang de l'ouest": P_('20.2,40.2 22,40.5 23.7,42.8 24.2,45 22.8,46.5 20.8,46 19.7,43.9 19.3,41.6'), "l'étang des collines": P_('22.2,31.4 23.8,29.8 26,29.5 27,31 25.8,32.8 24.2,34.4 22.6,33.7'), 'le lac de la guilde': P_('52,36.6 54.4,34.5 57,34.9 58.6,37 58.2,39.6 56,41.5 53,42 51,40.6 51,38.4')}
RIV = {'la cascade ouest': (.95, P_('46.7,8.8 46.3,10.6 46.6,12.4 47.7,14.2 50,15.7')), 'la cascade est': (.95, P_('53.3,8.8 53.7,10.6 53.4,12.4 52.3,14.2 50,15.7')),
       'la grande rivière': (1.6, P_('50,15.5 50,19 50,22.6 48,25.4 44.6,28 43,31 44.6,34.6 47,37.4 46.2,41 44.6,44.6 45.4,48 46.5,51.6 46.5,56 46,60 44.6,63.2 42,65.6 39,67.4 36.7,69.8 34.6,72.8 32.4,75 30.2,76.6')),
       'la rivière des moulins': (1.25, P_('72.6,25.2 75.4,29.6 77.6,34 79.4,38.6 81.8,43 82.2,47 81.8,51.6 82.6,56 82.2,60 79.6,63.4 75.4,65.4 70,66.3 64,67.4 58,68 52,67.6 47.4,66.3 42.4,65.7'))}
MONT = P_('21.6,21 22.6,14.6 24.6,9.6 30,5.6 38,2.8 50,1.4 62,3.4 69,6.8 71.4,11.6 72.8,17 76,22.8 79.4,27.6 81.6,32 83.4,35.4 79,36.4 72,37.2 64,35.8 57,33.6 51.8,33 47,32.8 42,31 38.4,27.6 31,25 23.6,23.4')
FORETS = [('nord', 'la forêt du nord', P_('19.4,37 21,27.6 25,25.4 31,28 38,31 43,32.2 45.4,34.6 46.6,37.6 46,41 44.4,45.4 41,48 32,48.4 23,48 19.4,45')),
          ('bois', 'le bois', P_('52,34 60,35 67.6,38 69.4,42 66.4,46.4 62,48.4 56,47.4 50,45.4 47.4,42 47.4,38.6 49.6,36.4')),
          ('chenes', 'le bois des plaines', P_('63.4,58 66.6,55 70.8,54.4 72.6,57 74.6,60 76.4,62.4 71.6,64.6 66,65.8 61.6,65 61.4,61.4')),
          ('noire', 'la forêt noire', P_('37.6,73 41,72 47,71.9 54,71.9 62,71.2 68,70.6 72.6,72 72,73.8 68.4,75 66.4,78.6 63,81.2 54,81.9 45,81.8 38.6,81 35.4,78.4 35.8,75'))]
MARAIS = P_('39.4,61 39.6,57.2 42.6,55.4 45.4,56 45.4,59.6 44.4,62 45.6,64.2 49.4,64.8 48.6,66 44,64.6 40.6,65.4 39.2,64')
PRES = [P_('25,13 28.4,10.4 32.6,10.8 36.4,8.8 40.8,9.6 42.6,12.2 42.6,19 41,21 39.4,23.8 35.4,25 31,23.8 30,20.6 27,19.2 24.9,16.4')]      # les alpages : un seul grand pré
PATURE = P_('53.2,25.4 57,24.2 61,23.8 63.6,25.2 63.4,27.6 63.8,30.6 61.8,33.4 57.4,32.4 56,29.4 53.8,28')
VILLE = P_('42.8,10.8 46,9.8 50,10.2 54,9.8 58,11.6 60.8,13.6 61.6,17.4 61.4,20.6 59.4,22.4 44.6,22.4 42.6,20.4 42.2,17.4')
CARRIERE = P_('60.2,12 59.4,9.4 60.8,7.2 63.8,6.3 67,7.4 69.2,9.8 70.2,12.8 69.2,15.6 66.2,16.4 63.4,15.3 61.6,13.9')
ILOTS_ROCHE = [(62.7, 9.7, .95, .7), (66.2, 9.4, 1.1, .65), (67.7, 12.7, .8, .95), (64.6, 12.9, .95, .65)]      # les piles de roche laissées debout : ce qui fait les couloirs et les alcôves de la carrière
PLAGES = [("la plage d'arrivée", P_('94,66.6 92,70 89.8,74 87,77.6 84.6,80.2 82.6,80.8 82.4,78.4 84.6,75.2 87.2,72.6 88.8,69.4 91,66.6')), ('la plage des gorges', P_('72,17.6 76,22.4 79.4,27 80.2,29.6 78,29.4 75,25 72,21.4')), ("l'anse de l'est", P_('87.4,33 88.8,31 91,32 92.5,30 95.2,30 96.8,32.4 95.8,36.4 93.4,37.4 90,36.6 88,35.8'))]
CHAMPS = [P_('73,46.6 75.6,44.4 79,43.9 80.6,46 80.8,49 78.6,50.6 74.8,50.4 72.8,49'), P_('74,53 77.4,52.5 80.2,52.9 81.2,55.6 80.8,58 78,58.4 75.8,57 74.2,55'), P_('83.8,46.4 85.6,45.4 87.8,46 88.6,48 87.4,49.7 84,49.8'), P_('83.8,53.2 85.4,52.8 86.2,54.6 86,57 84.4,57.8 83.9,56')]
# ------------------------------------------------------------------ les routes : 3 = pierre, bois et fer ; 2 = bois et pierre ; 1 = terre et bois
R = [
 (3, 'route du Sud', '35.6,65.4 36,66.3 36.9,67.4 38.1,68.6 40,70 45,70.6 54,70.2 62,69.6 70,68.8 77,68.2 83,66.6 86.6,65.1 90.4,64.9 91.4,63.6 92.2,62.6'),
 (3, 'route des Lacs', '31.4,50 29.8,47 26.8,43.4 25.8,39 27,34.8 28.8,31 31,26.8 33.2,23.6 36.2,20.4 39.4,18.1 43,17.4 46,17.4 50,17.4 56,17.4 61,17.4'),
 (3, 'rue du quai', '31.4,50 31.5,53 32.2,55.4 33.6,57.4 33.9,59.6 33.9,62.4'),
 (3, 'route Victoire', '61,17.4 63.4,18.3 64.8,20.6 67,21.8 68.6,24.2 67.4,27.2 69,29.8 71,32.4 73.2,36.2 76.4,40.4 79.4,43 82,43.9 84.4,44 87.8,44.3 90,46.4 90,49.6 91,52.6 90.8,55.6 92.4,58.6'),
 (3, "avenue du roi", '95.6,60.4 97,60.4 98.6,60.4 99.6,61.2 100.2,62.6'),
 (3, 'route 1', '88.6,73.4 89,70.4 90.2,67.4 90.6,64.9'),
 (2, 'route de la Guilde', '60.2,55.6 62.8,54.6 66.4,52.4 69.6,50 71.2,46.6 71.6,42 73.2,36.2'),
 (2, 'champs', '90.6,51.7 85,51.7 81.8,51.6 77,51.5 73.6,51.7 72.4,53.6 72.7,56.8 74,59.4 75,60.9'),

 (2, 'détour ouest', '25.9,38.4 24.3,37.4 21.6,36.2 20.3,33.4 20.8,29.6 22.8,27.6 26,26.2 31,26.8'), (2, 'détour est', '71,32.4 73.4,31.2 75.6,30 77.4,28.8 76.6,26 74.4,22.6 72.2,19.4 69.6,17.6 66.4,17.6 63.4,18.3'), (2, 'détour sud', '38.4,68.9 37,72.2 35.8,75.8 36.4,79 39.6,81.1 45,82.1 53,82.3 60,81.9 64.6,80.2 67,77.6 68.4,75.2 71.4,74.2 74.4,72.6 76.4,68.3'),
 (2, 'traverse', '54.2,60 54.2,61 55,63 57.6,64.8 60.2,66 60.8,67.75 61,69.7'), (2, 'bûcherons', '92.4,60.6 88,60.2 82.4,60.3 78,61 75,60.9 72,60 68.6,59.2 65.6,59.8 64.4,61.6 66.6,63.4 70.4,63.4 73.6,62.4 75,60.9'),
 (2, 'anneau', '54.2,51.1 51.4,51.4 50,52.9 49.6,55.6 50,58.2 51.6,59.8 54.2,60 56.8,59.8 58.4,58.2 58.8,55.6 58.4,52.9 57,51.4 54.2,51.1'), (2, 'g1', '49.6,55.6 51.4,55.8'), (2, 'g2', '57,55.8 60.2,55.6'), (2, 'g3', '54.2,49.8 54.2,51.1'),
 (2, 'hameau', '89.9,48.2 91.4,46.8 94,46.4 96.5,47 97.6,48.8 96.8,50.8 94.6,51.9 90.6,51.7'), (2, 'rue du four', '91,54 93.2,54.3 95,54.7'), (2, 'rue des meules', '90.8,55.8 89,56.7 87.6,56.8 86.5,58 86.4,60.2'),
 (2, 'digue', '20,53.7 18,52.4 15.4,53.6 13.6,56 12.8,59.2 12.8,62'), (2, 'rue des filets', '20,53.7 23,54.2 26,54.5 29,54.3 32,55.1'), (2, 'rue des mineurs', '32.1,55.2 34.2,54.9 36,55.3 37.3,56.5 37.4,58.3 36.2,59.6 33.9,59.6'), (2, 'chemin des fosses', '36.4,64 38,63.8 39.6,63.2 41,62.4'), (2, 'rivage', '36,66.4 35.4,67.1 34.2,67.3 33.7,68.6 33.4,70.2'),
 (2, 'montée de la reine', '43.7,17.4 43.9,15 45,13.6 46.9,13.2'), (2, 'esplanade', '46.9,13.2 50,13.2 53.1,13.2'), (2, 'montée du roi', '53.1,13.2 53.6,13.6 53.5,15.3'), (2, 'bas ouest', '44.1,17.6 44.3,19.8 45.8,20.9 47.6,20.8 48.5,19.6 48.4,17.6'), (2, 'bas est', '51.7,17.6 51.7,19.8 53,20.8 56,20.6 58.6,20.8 60,19.6 60.2,17.6'),
 (2, 'carrière', '57.4,16.4 57.5,14 58.6,12 60.6,11.2'), (2, 'grand tour', '60.8,11.2 61.2,8.9 63.8,7.7 66.8,8.1 68.6,10.4 69,13 67.8,15.1 65.4,15.2 62.8,14.1 61.4,12.7 60.8,11.2'), (2, 'c1', '63.8,7.9 64.3,11 67.6,11.1 68.9,11.2'), (2, 'c2', '61,11.3 64.3,11'), (2, 'c3', '66.3,11 66.1,15.1'),
 (2, 'chemin des Bergers', '40.4,17.8 38,16.6 34.6,16.5 31.6,17.4 30.4,17.6'), (2, 'la combe', '35,21.6 33.4,22.3 31.6,22'),
 (1, 'camp du lac', '28.1,45 31.8,45.4 36,45 40,43.9 42.8,41.8 43,39.2'), (1, 'le lac vers la guilde', '43.4,38.9 45,39.4 46.8,39.6 48.4,40.4 49.8,42.8 52,45.2 53.6,47.4 54.2,49.8'), (1, 'sentier du lac', '42.8,38.2 42.6,34.9 39.4,33.9 34,33.4 28.8,31'),
 (1, 'dun est', '67.4,27.2 65.2,28.4 63,30.6 60.6,30.9 58.6,30.9'), (1, 'dun nord', '58.6,30.9 57,30.2 56.6,28.4 58,26 61.2,25.2 62.8,26.8 64,29.4'), (1, 'la caverne', '62.1,31.9 63.6,32.9 65.1,32.8'), (1, 'dun sud', '62,31.8 60.8,34.4 60.6,40 58.4,44.4 55.8,46.8 53.6,47.6'),
 (1, 'camp de la forêt', '57.4,70 56.6,72 56.5,74.4 55.2,75.7'), (1, 'noire ouest', '54.6,76.4 52.4,76.3 50,75 47.6,74.9 44.6,75.8 41.6,75.2 39.2,74 39.6,72 40.6,70.3'), (1, 'noire sud', '54.8,77.2 54.3,78.7 52.4,79.2 50,78.8 47,79.4 43.6,78.6 41.6,77.4 41.6,75.2'), (1, 'labyrinthe', '44.6,75.8 45.4,77.4 44.2,78.7'), (1, 'labyrinthe', '47.6,74.9 48.6,77 47,79.4'), (1, 'labyrinthe', '39.2,74 37.6,75.6 38.6,77.6 41.6,77.4'), (1, 'labyrinthe', '38.6,77.6 38,79.4 40.6,80.2 43.6,78.6'), (1, 'labyrinthe', '47,79.4 48.6,81 52,80.8 52.4,79.2'), (1, 'labyrinthe', '52.4,79.2 56.6,80 60.6,79.2 61.6,77.2'), (1, 'labyrinthe', '60.6,79.2 63.8,79.4 65,75.6'), (1, 'labyrinthe', '61.6,77.2 60.4,74.4 63.6,72.8 69,73.2'), (1, 'noire est', '55.8,76.6 58,76.4 61.6,77.2 65,75.6 69,73.2 73,70.6 74,68.6'),
 (1, "l'anse", '91.8,46.7 92.2,43 91.6,39.6 92.4,36'), (1, 'phare du sud', '35.7,76.2 33.8,77.3 32.2,78.3'), ]
R = [(n, nom, P_(t)) for n, nom, t in R]
DEMI = {3: .46, 2: .31, 1: .17}
# ------------------------------------------------------------------ les ponts : chacun le sien, on y passe à plusieurs de front (x, y, longueur, largeur, sens, nom)
PONTS = [(96.75, 60.4, 2.2, 1.6, 'h', 'le pont-levis'), (46.95, 13.2, 1.9, 1.25, 'h', 'le pont de la reine'), (53.05, 13.2, 1.9, 1.25, 'h', 'le pont du roi'), (50, 17.4, 2.8, 1.8, 'h', 'le grand pont des cascades'), (38.1, 68.6, 2.7, 1.6, 'd', 'le pont du port'), (46.75, 39.55, 2.1, .5, 'p', 'le petit pont caché des bandits'), (60.8, 67.75, 2.4, 1.2, 'v', 'le pont du bois'), (75.6, 30, 2.8, 1.1, 'a', 'le pont de corde')]
# ------------------------------------------------------------------ les murailles : des morceaux droits ou à 45 degrés, une tour à chaque angle ; puis les portes, et les arches où passe une rivière
MURS = [('la place forte', P_('98.2,60.4 98.2,57.2 100.2,55.2 105.2,55.2 107.2,57.2 107.2,65.8 105.2,67.8 100.2,67.8 98.2,65.8 98.2,60.4'), [(98.2, 60.4)], []),
        ('la ville des montagnes', P_('43,12 43,19.6 45,21.6 59,21.6 61,19.6 61,14.6'), [(43, 17.4), (61, 17.4)], [(50, 21.6)]),
        ('le comptoir', P_('50.4,49.8 58,49.8 60.2,52 60.2,58.8 58,61 50.4,61 48.2,58.8 48.2,52 50.4,49.8'), [(54.2, 49.8), (60.2, 55.6), (54.2, 61)], []),
        ('le port', P_('17.9,50 35.6,50 38.6,53 38.6,56.6'), [(31.4, 50)], [])]
# ------------------------------------------------------------------ les pontons : des lignes droites, à angle droit, tournées vers le large (x0, y0, x1, y1, demi-largeur)
QUAIS = [(33, 58.4, 33, 70.6, .42), (33, 60, 23.4, 60, .4), (33, 64.4, 16.4, 64.4, .55), (33, 69, 18.4, 69, .4), (27.4, 60, 27.4, 61.6, .22), (30.4, 60, 30.4, 61.6, .22), (30.4, 69, 30.4, 71, .22), (27, 69, 27, 71.4, .22), (23.6, 69, 23.6, 71.4, .22), (20.2, 69, 20.2, 71, .22),
         (42.4, 39.2, 34, 39.2, .34), (39.9, 37.2, 39.9, 41.2, .22), (37.4, 37, 37.4, 41.6, .22), (34.8, 39.2, 34.8, 41.9, .22), (26.4, 40, 29.8, 40, .22), (31.8, 45.2, 31.8, 41.6, .22)]
PLACES = [('la place des plaines', 92, 58.6, 95.6, 62.8), ('la place du port', 33.5, 62.4, 36.4, 65.4), ('le marché des montagnes', 51.9, 15.3, 56.9, 17), ('la place de la guilde', 51.4, 55.1, 57, 56.9), ('la cour du roi', 99.6, 61.4, 106, 64.2), ("l'esplanade du trône", 48.3, 10.7, 51.7, 13.9)]
# ------------------------------------------------------------------ les bâtiments (sorte, nom, x, y, largeur, profondeur, côté de la porte, royaume)
B = []
def b(sorte, nom, x, y, w, h, porte='s', ou=None): B.append(dict(sorte=sorte, nom=nom, x=round(x, 2), y=round(y, 2), w=w, h=h, porte=porte, ou=ou))
RUE = {nom: (DEMI[n], lisse(p)) for n, nom, p in R}
def bord(rue, x, w, bas=False):      # le bord nord d'une rue, sur la largeur d'une façade (bas : la moitié sud d'une rue en anneau)
    d, p = RUE[rue]; L = [v for u, v in echantillon(p, .1) if abs(u-x) <= w/2]; return min(v for v in L if not bas or v > (min(L)+max(L))/2)-d
def rang(rue, ou, noms, sorte='maison', w=1.2, h=.9, bas=False):      # des façades au nord d'une rue : elles en suivent la courbe, la porte donne dessus
    for t in noms.split(' ; '): n, x = t.split('@'); b(sorte, ('Maison ' if sorte == 'maison' else '')+n, float(x), bord(rue, float(x), w, bas)-h/2-.16, w, h, 's', ou)
P, Q, M, G = 'plaines', 'port', 'montagnes', 'guilde'
b('chateau', 'Le château et son donjon', 102, 59, 4.8, 2.8, 's', P); b('caserne', 'La caserne et le cachot', 101.1, 65.6, 2.6, 1.5, 's', P); b('noble', 'Maison de Hautepierre', 105, 65.8, 1.5, 1.1, 's', P); b('ecurie', "L'écurie", 105.3, 62.2, 1.6, 1.1, 's', P); R.append((2, 'basse-cour', P_('100.7,66.9 102.8,66.9 105.2,66.9'))); R.append((2, 'b2', P_('102.8,64.2 102.8,66.9')))
b('chene', 'La taverne du chêne', 94.3, 57.7, 2.5, 1.5, 's', P); rang('bûcherons', P, "La halle de l'outilleur@89.9", 'halle_forge', 2, 1.3)
rang('route Victoire', P, 'Le moulin 1@83.9', 'moulin', 1.9, 1.5); rang('champs', P, 'Le moulin 2@83.9', 'moulin', 1.8, 1.4); rang('bûcherons', P, 'Le moulin 3@84.2', 'moulin', 1.8, 1.4)
rang('route Victoire', P, 'La grange des moulins@86.5', 'grange', 1.8, 1.1); b('grange', 'La grange de la plage', 87.9, 68.6, 1.8, 1.1, 'e', P)
rang('route Victoire', P, 'Meule@88.5'); rang('hameau', P, 'Gerbier@93.4 ; Labêche@95.2'); rang('hameau', P, 'Motte@92.2 ; Javelle@93.8 ; à vendre (hameau)@95.4', bas=True); rang('champs', P, 'Sillon@86.8 ; Glaneur@88.6'); rang('rue du four', P, 'Pétrin@92.7 ; Troquet@94.4'); rang('rue des meules', P, 'Farinier@87.8 ; Blutoir@89.3')
rang('route du Sud', P, 'Copeau@84.8 ; Tenaille@86.7 ; à vendre (ville)@88.6'); rang('bûcherons', P, 'Cognée@87.6 ; Souche@79.6 ; Lécorce@77.8')
b('trone', 'La salle du trône', 50, 9.2, 5.4, 2.4, 's', M); b('caverne', 'La taverne-caverne', 55.5, 13.6, 2.7, 1.5, 's', M); b('caserne', 'La caserne, dans la roche', 59.2, 15.9, 2, 1.6, 's', M); b('tissage', 'Le tissage suspendu', 46, 16.1, 2.2, 1.3, 's', M)
rang('bas ouest', M, 'Fuseau@45.7 ; Bourse@47.3'); rang('bas est', M, 'Croûton@53 ; Rabot@54.5 ; Caillou@56 ; Gravier@57.5 ; Lépierre@59'); rang('montée de la reine', M, 'Martelot@45.1'); rang('route des Lacs', M, 'Bêlant@41.6'); rang('chemin des Bergers', M, 'Toison@37.6 ; Houlette@36'); b('maison', 'Maison Bergerette', 34.8, 19.9, 1.2, .9, 'e', M); rang('chemin des Bergers', M, 'à vendre (faubourg)@39.4')
rang('chemin des Bergers', M, "La bergerie de l'ouest@32.6", 'bergerie', 1.9, 1.2); rang('la combe', M, 'La bergerie de la combe@32.7', 'bergerie', 1.9, 1.2)
b('halle', 'La halle de la guilde', 54.2, 53.5, 4.4, 2.8, 's', G); rang('anneau', G, 'Le Poney Fringant@56', 'auberge', 3, 1.7, bas=True); rang('anneau', G, 'Colporte@52 ; Bonmarché@53.5', bas=True)
b('navire', 'Le palais, un galion royal', 20.6, 62.5, 7.4, 2.7, 's', Q); b('navire', 'Taverne « Le Gosier salé »', 30, 58.7, 3.2, 1.7, 's', Q); b('navire', 'La capitainerie, un ponton-prison', 25.6, 58.6, 3, 1.9, 's', Q); b('navire', 'Le grand bateau des Filet', 20.8, 67.7, 3, 1.6, 's', Q); b('navire', "L'herboristerie, un jardin flottant", 29.6, 67.7, 3.2, 1.7, 's', Q); b('navire', 'La forge du quai (à décider)', 25, 67.8, 2.6, 1.5, 's', Q)
rang('rue des filets', Q, 'Serpolet@21.6 ; Écaille@23.4 ; Racine@25.2 ; Goémon@27 ; vide@28.8'); rang('rue des mineurs', Q, 'Rouille@33.8 ; Pioche@35.6'); rang('rue des mineurs', Q, 'Enclume@34.95 ; Martel@36.35', bas=True); rang('chemin des fosses', Q, 'Comptoir@37.3 ; à vendre (port)@38.7 ; Grisou@40.1')
b('maison', 'Maison Filet', 35.2, 61.8, 1.2, .9, 's', Q); b('maison', 'Maison Filon', 37.2, 65, 1.2, .9, 'o', Q); rang('rivage', Q, 'Bigorneau@34.4'); b('maison', 'Maison Marée', 34.9, 69, 1.2, .9, 'o', Q)
b('navire', 'Le bateau de la cheffe', 34.4, 38, 2.6, 1.4, 's', 'lac'); b('tente', 'Tente de Gaston', 44, 37.6, .9, .8, 's', 'lac'); b('tente', 'Tente de Rosalie', 44.1, 40.3, .9, .8, 'o', 'lac')
b('grotte', 'La grotte du chef', 58.5, 29.7, 2, 1.2, 's', 'dun'); b('grotte', 'La grotte de Frida', 60.6, 29.8, 1.2, .9, 's', 'dun'); b('grotte', 'La grande caverne', 65.1, 32, 1.9, 1.2, 's', 'dun')
for n, x, y in (('La cabane du chef', 55.2, 74.3), ('Cabane de Mordrec', 57.7, 75.2), ('Cabane de Bertrade', 57.3, 77.8), ('Cabane de Fulk', 53.1, 77.6), ("Cabane d'Odilon", 52.4, 75.3)): b('perchee', n, x, y, 1.1, .9, 's', 'foret')
TOURS = [('guet', 'la tour du nord', 33.2, 50.9), ('guet', "la tour de l'est", 38.6, 57), ('guet', 'la tour du marais', 38.4, 66), ('guet', "la tour de l'alpage", 30, 17.4), ('phare', 'le phare du nord', 12.8, 62.6), ('phare', 'le phare du sud', 31.6, 78.4), ('arbre', 'le grand sapin de guet', 28.9, 44.2), ('rocher', 'le guet du rocher', 68.6, 32), ('arbre', "l'arbre noir de guet", 43.6, 73.4)]
BARQUES = P_('28.6,62.4 26.2,62.6 28.8,70.9 25.4,70.8 21.9,70.7 36.2,41.1 38.7,37.9')
PASSERELLES = [('La cabane du chef', 'Cabane de Mordrec'), ('La cabane du chef', "Cabane d'Odilon"), ("Cabane d'Odilon", 'Cabane de Fulk'), ('Cabane de Mordrec', 'Cabane de Bertrade'), ('Cabane de Fulk', 'Cabane de Bertrade')]      # des ponts de corde d'arbre en arbre
EMBUSCADES = P_('27,35.2 30,29.4 21,35.2 25.6,26.8 68.2,28.2 66,21.8 74.4,30.2 75.6,24.8 47.6,70 56.4,69.6 50.6,82 62.4,81')      # deux chemins par trajet : le chef de bande choisit où il attend
OBJETS = [('puits', 94.6, 61.6), ('etal', 93, 61.9), ('etal', 93, 59.6), ('puits', 35.6, 64.6), ('etal', 34.4, 64.4), ('puits', 53, 16), ('etal', 54.4, 16.2), ('etal', 55.8, 16.2), ('puits', 54.2, 56.3), ('etal', 52.3, 56.4), ('etal', 56.1, 56.4), ('etal', 56.1, 55.7), ('puits', 102.8, 63), ('feu', 43.2, 38.7), ('feu', 61.8, 31.6), ('feu', 55.2, 76.4), ('epave', 94.4, 32.2), ('epave', 88.2, 74.8), ('epave', 75.4, 22.8), ('epave', 21.6, 55.5), ('jardin', 105.9, 58.9), ('exercice', 100.8, 63),
          ('antre', 65.9, 35.8), ('antre', 30.4, 9.4), ('antre', 24.2, 17.8), ('antre', 70.4, 19.8), ('antre', 79, 30.6), ('antre', 72.6, 24), ('antre', 42, 52), ('antre', 37.6, 78.6), ('antre', 43.6, 80.8), ('antre', 62, 75.2)]
# ------------------------------------------------------------------ ce qui se récolte : (nom, combien au moins, où, écart entre deux places)
ZONES_ = {'noire_ouest': [P_('44.6,74 48.8,73.6 49.6,76.2 47,77.2 44.4,76.6'), P_('38.2,74.6 41,73.6 42.4,76 41,78.2 38.6,77.2'), P_('44.6,78.2 48.4,78 49.6,80.2 46.4,81 44.2,80.2')], 'noire_est': [P_('59.6,73 64,72.4 66.8,73.4 65.4,75.4 61.4,76'), P_('59.4,78.4 63,77.4 64.8,78.6 62.4,80.6 59,80.6')]}
SPOTS = [('pierre', 30, [CARRIERE], .95), ('mouton', 30, PRES, 1.75), ('mouton', 10, [PATURE], 1.6), ('ail', 30, ZONES_['noire_ouest'], .92), ('lin', 20, ZONES_['noire_est'], .92), ('chene', 30, [FORETS[2][2]], 1.55), ('ble', 40, CHAMPS, .85), ('fer', 24, [MARAIS], 1.0)]

BRUIT = {}
def bruit(X, Y, pas, g):
    """un bruit doux, le même à toutes les échelles (il est attaché à la carte)"""
    if g not in BRUIT: BRUIT[g] = np.random.default_rng(g).random((256, 256))
    B_ = BRUIT[g]; u, v = X/pas+40, Y/pas+40; i, j = np.floor(v).astype(int), np.floor(u).astype(int); fy, fx = v-i, u-j; fy, fx = fy*fy*(3-2*fy), fx*fx*(3-2*fx); q = lambda a, b_: B_[a % 256, b_ % 256]
    return (q(i, j)*(1-fx)+q(i, j+1)*fx)*(1-fy)+(q(i+1, j)*(1-fx)+q(i+1, j+1)*fx)*fy
class Champ:
    """les masques d'un morceau de carte, à s pixels par unité"""
    def __init__(s, x0, y0, x1, y1, e):
        s.x0, s.y0, s.x1, s.y1, s.e = x0, y0, x1, y1, e; s.w, s.h = round((x1-x0)*e), round((y1-y0)*e); s.m = 4
        yy, xx = np.mgrid[0:s.h, 0:s.w]; s.X, s.Y = x0+xx/e, y0+yy/e; s.n1, s.n2, s.n3 = bruit(s.X, s.Y, 2.2, 1), bruit(s.X, s.Y, .8, 2), bruit(s.X, s.Y, .3, 3); s.n = s.n1*.5+s.n2*.32+s.n3*.18; s.faire()
    def poly(s, *ps, lis=True, marge=4):
        M_ = int(marge*s.e); im = Image.new('L', (s.w+2*M_, s.h+2*M_)); d = ImageDraw.Draw(im); [d.polygon([((x-s.x0)*s.e+M_, (y-s.y0)*s.e+M_) for x, y in (lisse(p, True) if lis else p)], fill=255) for p in ps]; return im, M_
    def net(s, *ps, lis=True): im, m = s.poly(*ps, lis=lis); return np.array(im)[m:m+s.h, m:m+s.w] > 0
    def doux(s, *ps, r=1.1, lis=True): im, m = s.poly(*ps, lis=lis); k = max(1, int(s.e/5)); pt = im.resize((im.width//k, im.height//k), Image.BOX).filter(ImageFilter.GaussianBlur(r*s.e/k)).resize(im.size, Image.BILINEAR); return np.array(pt)[m:m+s.h, m:m+s.w]/255.
    def trait(s, p, demi, lis=True):
        im = Image.new('L', (s.w, s.h)); d = ImageDraw.Draw(im); q = [((x-s.x0)*s.e, (y-s.y0)*s.e) for x, y in (lisse(p) if lis else p)]; r = demi*s.e; d.line(q, fill=255, width=max(1, round(2*r)), joint='curve'); [d.ellipse((x-r, y-r, x+r, y+r), fill=255) for x, y in q] if r > 1 else None; return np.array(im) > 0
    def faire(s):
        z = lambda: np.zeros((s.h, s.w), bool)
        s.mole = s.trait(MOLE, .6); s.terre = s.net(COTE)|s.net(ILOT)|s.mole; s.lac = s.net(*LACS.values()); s.riv = z()
        for l, p in RIV.values(): s.riv |= s.trait(p, l/2)
        s.eau = ~s.terre|s.lac|s.riv; s.route = {}
        for n in (1, 2, 3):
            s.route[n] = z()
            for k, _, p in R:
                if k == n: s.route[n] |= s.trait(p, DEMI[n])
        s.toutes = s.route[1]|s.route[2]|s.route[3]; s.place = z()
        for _, a, b_, c, d in PLACES: s.place |= (s.X >= a) & (s.X <= c) & (s.Y >= b_) & (s.Y <= d)
        s.quai = z()
        for a, b_, c, d, r in QUAIS: s.quai |= (s.X >= min(a, c)-r) & (s.X <= max(a, c)+r) & (s.Y >= min(b_, d)-r) & (s.Y <= max(b_, d)+r)
        libre = s.net(*PRES, PATURE, VILLE, CARRIERE, PLAGES[1][1]); 
        for k, _, p in R: libre |= s.trait(p, DEMI[k]+(.62 if k > 1 else .45))
        for l, p in RIV.values(): libre |= s.trait(p, l/2+.3)
        mont = s.net(MONT) & ~libre
        for x, y, rx, ry in ILOTS_ROCHE: mont |= ((s.X-x)/rx)**2+((s.Y-y)/ry)**2 < 1
        s.mont = mont & ~s.eau
# ================================================================== les places de récolte
def semis(polys, ecart, C, interdit, g=5):
    """des places bien réparties, jamais collées, jamais sur une route, une eau ou un bâtiment"""
    r = random.Random(g); pts = []; dans = C.net(*polys) & ~interdit; ys, xs = np.where(dans)
    if not len(xs): return []
    for _ in range(9000):
        k = r.randrange(len(xs)); x, y = C.X[ys[k], xs[k]], C.Y[ys[k], xs[k]]
        if all((x-a)**2+(y-b_)**2 > ecart**2 for a, b_ in pts): pts.append((round(float(x), 2), round(float(y), 2)))
    return pts
def elargi(m, px): return np.array(Image.fromarray(m.astype(np.uint8)*255).filter(ImageFilter.MaxFilter(2*px+1))) > 0
def emprise(b_, m=0.): return (b_['x']-b_['w']/2-m, b_['y']-b_['h']/2-m, b_['x']+b_['w']/2+m, b_['y']+b_['h']/2+m)
def porte(b_): x, y, w, h = b_['x'], b_['y'], b_['w']/2, b_['h']/2; return {'s': (x, y+h), 'n': (x, y-h), 'o': (x-w, y), 'e': (x+w, y)}[b_['porte']]
def toutes_places(C):
    bat = np.zeros((C.h, C.w), bool)
    for b_ in B: a, c, d, e = emprise(b_, .35); bat |= (C.X >= a) & (C.X <= d) & (C.Y >= c) & (C.Y <= e)
    dur = elargi(C.eau, 5)|elargi(C.toutes|C.place|C.quai, 7)|bat; roche = elargi(C.mont, 4); S = {}
    for i, (nom, n, ou, ec) in enumerate(SPOTS): S.setdefault(nom, []).append((n, semis(ou, ec, C, dur if nom in ('pierre',) else dur|roche, 11+i)))
    # la pêche : de part et d'autre des petits pontons, et au bord des étangs
    P__ = []; nav = [emprise(b_, .35) for b_ in B if b_['sorte'] == 'navire']
    for a, b_, c, d, r in QUAIS:
        if (a, c) == (33, 33): continue
        n = int(math.hypot(c-a, d-b_)/.95)
        for k in range(n+1):
            x, y = a+(c-a)*(k+.35)/(n+.7), b_+(d-b_)*(k+.35)/(n+.7)
            for q in (-1, 1):
                u, v = (x, y+q*(r+.42)) if b_ == d else (x+q*(r+.42), y); i, j = int((v-C.y0)*C.e), int((u-C.x0)*C.e)
                if 0 <= i < C.h and 0 <= j < C.w and C.pur[i, j] and not any(e[0] < u < e[2] and e[1] < v < e[3] for e in nav) and all(math.hypot(u-f, v-g) > .8 for f, g in P__): P__.append((round(u, 2), round(v, 2)))
    S['poisson'] = [(30, P__)]; return S
# ================================================================== le contrôle
def controle():
    C = Champ(10, 0, 111, 85, 20); C.pur = ~elargi((~C.eau)|C.quai, 5); S = toutes_places(C); E = []
    at = lambda m, x, y: bool(m[min(C.h-1, max(0, int((y-C.y0)*20))), min(C.w-1, max(0, int((x-C.x0)*20)))])
    sur = elargi(C.toutes|C.place|C.quai, 1); pont = np.zeros((C.h, C.w), bool)
    for x, y, l, w, s_, _ in PONTS:
        u, v = ((C.X-x), (C.Y-y)) if s_ != 'd' else (((C.X-x)+(C.Y-y))/2**.5, ((C.Y-y)-(C.X-x))/2**.5)
        if s_ == 'v': u, v = v, u
        if s_ == 'a': u, v = (C.X-x)*.87-(C.Y-y)*.5, (C.X-x)*.5+(C.Y-y)*.87
        pont |= (abs(u) <= l/2) & (abs(v) <= w/2+.1)
    moul = np.zeros((C.h, C.w), bool)
    for b_ in B:
        if b_['sorte'] == 'moulin': moul |= (abs(C.X-b_['x']+2.2) < 2.2) & (abs(C.Y-b_['y']-b_['h']/2-.6) < 1.1)
    sec = elargi(pont, 3)|moul|C.quai
    for n, nom, p in R:
        q = C.trait(p, DEMI[n]*.7) & C.eau & ~sec; ys, xs = np.where(q)
        if len(xs) > 6: E.append(f"{nom} : dans l'eau sans pont vers {C.X[ys[0], xs[0]]:.1f},{C.Y[ys[0], xs[0]]:.1f} ({len(xs)} cases)")
    mur = np.zeros((C.h, C.w), bool)
    for _, p, g, _ in MURS: mur |= C.trait(p, .3, False)
    for _, p, g, _ in MURS:
        for x, y in g: mur &= ~((abs(C.X-x) < .7) & (abs(C.Y-y) < .7))
    croise = mur & (C.route[2]|C.route[3])
    if croise.sum() > 4: ys, xs = np.where(croise); E.append(f'une route traverse une muraille vers {C.X[ys[0], xs[0]]:.1f},{C.Y[ys[0], xs[0]]:.1f}')
    for i, a in enumerate(B):
        e = emprise(a); r = (C.X >= e[0]) & (C.X <= e[2]) & (C.Y >= e[1]) & (C.Y <= e[3]); flotte = a['sorte'] == 'navire'
        if not flotte and a['sorte'] != 'moulin' and (r & C.eau).sum() > 0: E.append(f"{a['nom']} est dans l'eau ({(r & C.eau).sum()} cases)")
        if flotte and (r & ~C.eau).sum() > 0: E.append(f"{a['nom']} touche la terre")
        if (r & mur).any(): E.append(f"{a['nom']} empiète sur une muraille")
        if (r & C.toutes).sum() > 8: E.append(f"{a['nom']} est sur une route ({(r & C.toutes).sum()})")
        x, y = porte(a); u, v = {'s': (0, 1), 'n': (0, -1), 'o': (-1, 0), 'e': (1, 0)}[a['porte']]
        if a['ou'] in (P, Q, M, G) and not any(at(sur, x+u*k*.05, y+v*k*.05) for k in range(24)): E.append(f"{a['nom']} ({a['x']:.1f},{a['y']:.1f}) : aucune route devant la porte")
        for b_ in B[i+1:]:
            f = emprise(b_, .12)
            if e[0] < f[2] and f[0] < e[2] and e[1] < f[3] and f[1] < e[3]: E.append(f"{a['nom']} touche {b_['nom']}")
    for nom, L in S.items():
        for n, p in L:
            if len(p) < n: E.append(f'{nom} : {len(p)} places, il en faut {n}')
    nav = [q for q in B if q['sorte'] == 'navire' and q['ou'] == Q]      # chaque bateau du port gagne la mer
    for a in nav:
        plein = ~C.eau|C.quai
        for q in nav:
            if q is not a: e = emprise(q); plein |= (C.X >= e[0]) & (C.X <= e[2]) & (C.Y >= e[1]) & (C.Y <= e[3])
        im = Image.fromarray((~elargi(plein, 11)*255).astype(np.uint8)).copy(); ImageDraw.floodfill(im, (20, 80*20), 128); e = emprise(a, .3)
        if not ((np.array(im) == 128) & (C.X >= e[0]) & (C.X <= e[2]) & (C.Y >= e[1]) & (C.Y <= e[3])).any(): E.append(f"{a['nom']} ne peut pas gagner la mer")
    # tout se rejoint : on marche de la plage d'arrivée à chaque porte, par les routes
    libre = Image.fromarray(((elargi(C.toutes|C.place|C.quai, 2)) * 255).astype(np.uint8)).copy(); ImageDraw.floodfill(libre, (int((88.65-C.x0)*20), int(73*20)), 128); L_ = np.array(libre) == 128; L_ = elargi(L_, 8)
    for a in B:
        x, y = porte(a)
        if a['ou'] in (P, Q, M, G) and not any(at(L_, x+dx, y+dy) for dx in (-.4, 0, .4) for dy in (-.4, 0, .4, .8)): E.append(f"{a['nom']} : pas relié au reste de l'île")
    return S, E
# ================================================================== le dessin du plan
C_ = dict(mer='1f5d86', cote='2f7fa6', eau='3a93b8', herbe='4f8f3a', alpage='7fa04a', mont='8d8a86', montc='a5a29c', monts='6b6864', bois='356f2e', noire='1f4a30', marais='5b6b3c', sable='d9c48c', champ='d8b24a', dun='8f8f4e', carr='b3aca0')
TOIT = {'plaines': ('3f8a3c', 'e0b43c'), 'port': ('6a4a9c', '45c8d8'), 'montagnes': ('b8402f', '4f7fd0'), 'guilde': ('b98a3a', 'f0e0b0'), 'lac': ('8a6a48', 'd0b080'), 'dun': ('77706a', 'c0b8a8'), 'foret': ('6b4a2c', 'a8c060'), None: ('8a6a48', 'd0b080')}
RES = {'pierre': ('e8e6e0', '5a5650'), 'mouton': ('ffffff', '3a3a3a'), 'ail': ('c8f070', '2c4a14'), 'lin': ('7fa8ff', '1c2c60'), 'chene': ('d08a3a', '3a2410'), 'ble': ('ffe070', '7a5a10'), 'fer': ('e87848', '4a1c10'), 'poisson': ('9ff0ff', '0c3c58')}
def dessine(x0, y0, x1, y1, e, noms=2, res=True, S=None):
    """noms : 0 rien, 1 les grands lieux, 2 tout"""
    C = Champ(x0, y0, x1, y1, e); n = C.n-.5; A = np.zeros((C.h, C.w, 3), float); col = lambda c: np.array(hx(C_[c])[:3], float)
    # la mer et la terre
    A[:] = col('mer'); d = C.doux(COTE, ILOT, r=1.6); A += (d[..., None]*1.6).clip(0, 1)*(col('cote')-col('mer')); T = C.terre
    A[T] = col('herbe')+(np.round(n*5)/5*26)[T][:, None]
    def fond(m, c, f=9, var=22):      # une matière qui se fond dans sa voisine, avec un bord en taches (jamais un trait)
        a = ((m-.5)*3.4+.5+n*2.2).clip(0, 1); a = np.round(a*4)/4; a = a*(T); q = col(c)+(np.round(n*5)/5*var)[..., None]; A[:] = A*(1-a[..., None])+q*a[..., None]
    for p in PRES: fond(C.doux(p, r=1.4), 'alpage')
    fond(C.doux(MONT, r=1.2), 'alpage')
    for k, _, p in FORETS: fond(C.doux(p, r=1.5), 'noire' if k == 'noire' else 'bois')
    fond(C.doux(MARAIS, r=1.3), 'marais'); fond(C.doux(PATURE, r=1.2), 'dun')
    for _, p in PLAGES: fond(C.doux(p, r=.9), 'sable')
    bord = T & ~(np.array(Image.fromarray((T*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.35*e))) > 236); A[bord & ~C.mole] = col('sable')
    for p in CHAMPS: q = C.net(p); A[q] = col('champ')+(((C.X[q]*3).astype(int) % 2)*18)[:, None]
    # la roche : trois tons en marches, un bord noir, une ombre au pied
    q = C.net(VILLE, lis=True) & T; A[q] = col('alpage')*.55+col('montc')*.45+(n[q]*18)[:, None]; q = C.net(CARRIERE); A[q] = col('carr')+(n[q]*26)[:, None]
    m = C.mont; k = max(1, round(.42*e)); base = m & ~np.roll(m, -k, 0); A[m] = col('mont')+(np.round((C.n2[m]-.5)*4)/4*42)[:, None]; hi = m & (C.n1 > .6); A[hi] = col('montc')+((C.n3[hi]-.5)*16)[:, None]; neige = m & (C.n*9+(9.5-C.Y) > 7.4); A[neige] = (236, 240, 246); A[base] = col('monts'); omb = ~m & np.roll(m, round(.3*e), 0) & T; A[omb] *= .72
    q = C.mole; A[q] = col('montc')+((C.n3[q]-.5)*50)[:, None]
    # l'eau
    w = C.lac|C.riv; A[w & T] = col('eau')+(np.round(C.n3[w & T]*3)/3*18-8)[:, None]; b0 = elargi(w, max(1, round(.07*e))) & ~w & T; A[b0] = (43, 60, 40)
    b0 = elargi(T, max(1, round(.07*e))) & ~T; A[b0] = (20, 40, 60)
    # les routes : la terre battue, le chemin de bois et de pierre, la route pavée cerclée de fer
    for niv, c, bo in ((1, 'a67c4c', None), (2, 'c0935a', '6e4a28'), (3, 'cfc8ba', '3c3a40')):
        r = C.route[niv]
        if niv == 1: q = r & (C.n3 > .22); A[q] = hx(c)[:3]; continue
        A[elargi(r, max(1, round(.07*e)))] = hx(bo)[:3]
    for niv, c, bo in ((2, 'c0935a', 'a67846'), (3, 'cfc8ba', 'b2aa9a')):
        r = C.route[niv]; A[r] = hx(c)[:3]; pas = .36 if niv == 2 else .5; q = r & (((C.X/pas).astype(int)+(C.Y/pas).astype(int)) % 2 == 0); A[q] = hx(bo)[:3]
    for nom, a, b_, c, d_ in PLACES:
        q = (C.X >= a) & (C.X <= c) & (C.Y >= b_) & (C.Y <= d_); A[elargi(q, max(1, round(.07*e)))] = hx('3c3a40')[:3]; A[q] = hx('d9d2c4')[:3]; g = q & (((C.X*2).astype(int)+(C.Y*2).astype(int)) % 2 == 0); A[g] = hx('c6bdac')[:3]
    q = C.quai; A[elargi(q, max(1, round(.07*e)))] = hx('2c1c10')[:3]; A[q] = hx('a8743c')[:3]; g = q & ((((C.X+C.Y*0)*4).astype(int) % 2) == 0); A[g] = hx('98662f')[:3]
    im = Image.fromarray(A.clip(0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im); t = lambda x, y: ((x-x0)*e, (y-y0)*e); noir = hx('140c0a'); tr = max(1, round(.06*e))
    def bloc(a, b_, c, d_, f, o=noir): d.rectangle((*t(min(a, c), min(b_, d_)), *t(max(a, c), max(b_, d_))), fill=hx(f) if isinstance(f, str) else f, outline=o, width=tr)
    def poly(p, f, o=noir): q = [t(*k) for k in p]; d.polygon(q, fill=hx(f)); d.line(q+[q[0]], fill=o, width=tr)
    def rond(x, y, r, f, o=noir): a, b_ = t(x, y); r *= e; d.ellipse((a-r, b_-r, a+r, b_+r), fill=hx(f), outline=o, width=tr)
    # les ponts, larges, avec leurs parapets
    for x, y, l, w_, s_, nom in PONTS:
        v = {'h': (1, 0), 'v': (0, 1), 'd': (.707, .707), 'a': (.87, -.5), 'p': (1, 0)}[s_]; u = (-v[1], v[0]); P4 = lambda L, W: [(x+v[0]*L*i+u[0]*W*j, y+v[1]*L*i+u[1]*W*j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if s_ == 'p': bloc(x-l/2, y-w_/2, x+l/2, y+w_/2, '7a5a34'); [bloc(x-l/2+k*.3, y-w_/2, x-l/2+.12+k*.3, y+w_/2, '5e4426', hx('5e4426')) for k in range(1, 7)]; continue
        if s_ == 'a': poly(P4(l/2+.1, w_/2+.1), '4a2c18'); poly(P4(l/2, w_/2-.05), 'b98a4a'); [poly(P4(0, 0) and [(x+v[0]*(-l/2+.2+k*.32)+u[0]*j*w_/2*.85, y+v[1]*(-l/2+.2+k*.32)+u[1]*j*w_/2*.85) for j in (-1, 1)], '7a4c28', hx('7a4c28')) for k in range(8)]; [rond(x+v[0]*l/2*i+u[0]*w_/2*j, y+v[1]*l/2*i+u[1]*w_/2*j, .18, '4a2c18') for i in (-1, 1) for j in (-1, 1)]; continue
        poly(P4(l/2+.15, w_/2+.14), '5a4a40'); poly(P4(l/2, w_/2-.06), 'e0d6c0' if s_ != 'd' else 'e0d6c0', hx('8a7c68'))
        for i in (-1, 1):
            for j in (-1, 1): rond(x+v[0]*(l/2+.05)*i+u[0]*(w_/2+.05)*j, y+v[1]*(l/2+.05)*i+u[1]*(w_/2+.05)*j, .2, 'c9bda8')
    if S is None: S = toutes_places_(e)
    # ce qui se récolte, puis les arbres et le bâti, du fond vers l'avant
    file = []
    r = random.Random(3); clair = elargi(C.route[2]|C.route[3]|C.place|C.quai|C.eau|C.mont, max(1, round(.42*e)))|elargi(C.route[1], max(1, round(.16*e))); pris = [q for v in S.values() for _, p in v for q in p]
    grille = {}
    [grille.setdefault((int(a), int(b_)), []).append((a, b_)) for a, b_ in pris]
    libre = lambda x, y, m_: all((x-a)**2+(y-b_)**2 > m_*m_ for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b_ in grille.get((int(x)+i, int(y)+j), ()))
    m_ = np.zeros((C.h, C.w), bool)
    for _, p, _, _ in MURS: m_ |= C.trait(p, .9, False)
    for _, x, y in OBJETS: m_ |= (C.X-x)**2+(C.Y-y-.3)**2 < .9
    clair |= m_; bois = {k: C.doux(p, r=1.7) for k, _, p in FORETS}; champ_ = C.net(*CHAMPS)|C.net(PATURE, VILLE, CARRIERE)
    file += [(y, 'arbre', (x, y, .42, 'nord')) for x, y in ((45.7, 39.15), (45.75, 40.75), (47.95, 39.1), (47.7, 40.55), (45.2, 40.3), (48.4, 39.5))]      # ce qui cache le petit pont
    pas = .74
    for j in range(int(y0/pas), int(y1/pas)+1):
        for i in range(int(x0/pas), int(x1/pas)+1):
            r.seed(i*7919+j*104729); x, y = (i+.5+r.uniform(-.38, .38))*pas, (j+.5+r.uniform(-.38, .38))*pas; h = r.random(); a, b_ = int((y-y0)*e), int((x-x0)*e)
            if not (0 <= a < C.h and 0 <= b_ < C.w) or clair[a, b_] or champ_[a, b_] or not C.terre[a, b_]: continue
            if any(emprise(q, .45)[0] < x < emprise(q, .45)[2] and emprise(q, .45)[1] < y < emprise(q, .45)[3] for q in B): continue
            k, v = max(((k, m_[a, b_]) for k, m_ in bois.items()), key=lambda q: q[1]); dens = (v*1.7-.25)*(1.0 if k == 'noire' else .8)
            dens = max(dens, .045)      # quelques arbres partout : une forêt n'a pas de bord
            if h > dens or not libre(x, y, .56 if k == 'noire' else .7): continue
            if v < .12: k = 'pre'
            file.append((y, 'arbre', (x, y, .3+.12*r.random(), k)))
    lib = lambda x, y, m_: not any(q['x']-q['w']/2-m_ < x < q['x']+q['w']/2+m_ and q['y']-q['h']/2-m_-.6 < y < q['y']+q['h']/2+m_ for q in B) and all((x-o[1])**2+(y-o[2])**2 > 1.6 for o in OBJETS+[(0, 68.6, 32)])
    dedans = C.net(CARRIERE)
    for j in range(int(y0/1.5)-1, int(y1/1.5)+2):      # les pics : la montagne monte vraiment, et sa neige reste en haut
        for i in range(int(x0/1.7)-1, int(x1/1.7)+2):
            r.seed(i*3331+j*7177); x, y, g = (i+.5+r.uniform(-.4, .4))*1.7, (j+.5+r.uniform(-.35, .35))*1.5, r.uniform(.75, 1.25)*(1.25 if j < 7 else .85); ok = lib(x, y, 1)
            for dx, dy in ((0, 0), (-g*.8, 0), (g*.8, 0), (0, .35), (0, -g*.8)): a, b_ = int((y+dy-y0)*e), int((x+dx-x0)*e); ok = ok and (not (0 <= a < C.h and 0 <= b_ < C.w) or C.mont[a, b_])
            a, b_ = int((y-y0)*e), int((x-x0)*e); ok = ok and 0 <= a < C.h and 0 <= b_ < C.w and not dedans[a, b_]
            if ok and r.random() < .8: file.append((y, 'pic', (x, y, g)))
    for nom, L in S.items():
        for _, p in L: file += [(b_, 'res', (a, b_, nom)) for a, b_ in p] if res else []
    file += [(b_['y']+b_['h']/2, 'bat', b_) for b_ in B]+[(y, 'tour', (s_, n_, x, y)) for s_, n_, x, y in TOURS]+[(y, 'objet', (s_, x, y)) for s_, x, y in OBJETS+[('embuscade', *q) for q in EMBUSCADES]+[('barque', *q) for q in BARQUES]]
    for nom, p, g, arches in MURS:
        for (a, b_), (c, d_) in zip(p, p[1:]):
            trous = [q for q in g if min(a, c) <= q[0] <= max(a, c) and min(b_, d_) <= q[1] <= max(b_, d_) and (a == c or b_ == d_)]; L_ = math.hypot(c-a, d_-b_); u = ((c-a)/L_, (d_-b_)/L_); k0 = 0.
            for k in sorted((q[0]-a)*u[0]+(q[1]-b_)*u[1] for q in trous)+[L_+.9]:
                k1 = min(L_, k-.9)
                if k1 > k0+.1: q0, q1 = (a+u[0]*k0, b_+u[1]*k0), (a+u[0]*k1, b_+u[1]*k1); file.append((max(q0[1], q1[1]), 'mur', (*q0, *q1)))
                k0 = k+.9
        for q in p[:-1] if p[0] == p[-1] else p:
            if q not in g: file.append((q[1]+.05, 'tourelle', q))
        for q in g: file.append((q[1]+.1, 'porte', (q, p)))
        for q in arches: file.append((q[1]+.1, 'arche', q))
    lieu = {q['nom']: q for q in B}; file += [(max(lieu[a]['y'], lieu[c]['y'])-.4, 'corde', (lieu[a], lieu[c])) for a, c in PASSERELLES]
    for _, sorte, q in sorted(file, key=lambda f: f[0]):
        if sorte == 'arbre':
            x, y, r_, k = q; f, cl = {'noire': ('16382a', '24523a'), 'nord': ('2a5c3a', '3c7848'), 'chenes': ('3c7a2c', '58983a'), 'bois': ('387430', '52923e'), 'pre': ('4a8a34', '68a844')}[k]; rond(x, y-r_*.6, r_, f); a, b_ = t(x+r_*.18, y-r_*.85); z = r_*.45*e; d.ellipse((a-z, b_-z, a+z, b_+z), fill=hx(cl))
        elif sorte == 'corde':
            a, c = ((k['x'], k['y']+.35) for k in q); m = ((a[0]+c[0])/2, (a[1]+c[1])/2+.22); d.line([t(*a), t(*m), t(*c)], fill=noir, width=max(3, round(.2*e)), joint='curve'); d.line([t(*a), t(*m), t(*c)], fill=hx('c89a5a'), width=max(1, round(.1*e)), joint='curve')
        elif sorte == 'pic':
            x, y, g = q; h = g*1.5; nei = y < 10.5+C.n2.mean()*0; poly([(x-g, y+.2), (x-g*.45, y-h*.55), (x+g*.05, y-h), (x+g*.5, y-h*.5), (x+g, y+.2)], '78756f'); d.polygon([t(x+g*.05, y-h+.08), t(x+g*.47, y-h*.5), t(x+g*.93, y+.14), t(x+g*.25, y+.14), t(x-g*.05, y-h*.4)], fill=hx('aaa69e'))
            if nei: d.polygon([t(x-g*.42, y-h*.52), t(x+g*.05, y-h+.06), t(x+g*.47, y-h*.48), t(x+g*.22, y-h*.4), t(x+g*.05, y-h*.52), t(x-g*.12, y-h*.36)], fill=hx('f2f5fa'))
        elif sorte == 'res':
            a, b_, nom = q; f, o = RES[nom]; z = .2 if nom != 'mouton' else .26
            if nom == 'mouton': rond(a, b_, z, 'ffffff', hx('2a2a2a')); rond(a+.2, b_-.05, .11, '3a3230')
            elif nom == 'chene': rond(a, b_-.3, .44, '4a7a24'); rond(a, b_-.3, .16, f, hx(o))
            elif nom == 'pierre': poly([(a-.26, b_+.14), (a-.16, b_-.18), (a+.12, b_-.24), (a+.28, b_+.14)], f, hx(o))
            else: poly([(a, b_-z), (a+z, b_), (a, b_+z), (a-z, b_)], f, hx(o))
        elif sorte == 'mur':
            a, b_, c, d_ = q; l_ = math.hypot(c-a, d_-b_); u = (-(d_-b_)/l_*.24, (c-a)/l_*.24); h = .5
            if abs(d_-b_) < .01: bloc(a, b_-.24-h, c, b_+.24-h, 'c9c2b4'); bloc(a, b_+.24-h, c, b_+.24, '7c756a')
            else: poly([(a+u[0], b_+u[1]), (c+u[0], d_+u[1]), (c-u[0], d_-u[1]), (a-u[0], b_-u[1])], '7c756a'); poly([(a+u[0], b_+u[1]-h), (c+u[0], d_+u[1]-h), (c-u[0], d_-u[1]-h), (a-u[0], b_-u[1]-h)], 'c9c2b4')
        elif sorte == 'tourelle': x, y = q; bloc(x-.42, y-.9, x+.42, y+.42, '8a8276'); rond(x, y-.95, .46, 'd6cfc0')
        elif sorte == 'porte':
            (x, y), p = q; vert = any(abs(a-x) < .01 and abs(c-x) < .01 for (a, _), (c, _) in zip(p, p[1:])) and not any(abs(b_-y) < .01 and abs(d_-y) < .01 and min(a, c) <= x <= max(a, c) and abs(a-c) > .01 for (a, b_), (c, d_) in zip(p, p[1:]))
            if vert: [bloc(x-.45, y+s_-.8, x+.45, y+s_+.3, '8a8276') or bloc(x-.5, y+s_-1.15, x+.5, y+s_-.6, 'e2b23c') for s_ in (-.95, 1.25)]
            else: [bloc(x+s_-.4, y-1, x+s_+.4, y+.4, '8a8276') or bloc(x+s_-.46, y-1.4, x+s_+.46, y-.8, 'e2b23c') for s_ in (-1.05, 1.05)]; bloc(x-.65, y-.55, x+.65, y+.4, 'cfc8ba')
        elif sorte == 'arche': x, y = q; bloc(x-1.25, y-1, x-.75, y+.35, '8a8276'); bloc(x+.75, y-1, x+1.25, y+.35, '8a8276'); bloc(x-.75, y-.3, x+.75, y+.28, '1d4a66'); [bloc(x-.62+k*.3, y-.3, x-.56+k*.3, y+.28, '3c3a40', hx('3c3a40')) for k in range(5)]
        elif sorte == 'bat': batiment(q, d, t, e, bloc, poly, rond)
        elif sorte == 'tour':
            s_, _, x, y = q
            if s_ == 'phare': bloc(x-.3, y-1.7, x+.3, y+.2, 'f0ece4'); bloc(x-.3, y-1.1, x+.3, y-.7, 'c8483a'); rond(x, y-1.9, .3, 'ffd860')
            elif s_ == 'guet': bloc(x-.42, y-1.2, x+.42, y+.3, '9a8f80'); poly([(x-.6, y-1.1), (x, y-1.8), (x+.6, y-1.1)], '6b4a2c')
            elif s_ == 'arbre': bloc(x-.16, y-1, x+.16, y+.2, '6b4a2c'); rond(x, y-1.4, .75, '24502c'); bloc(x-.45, y-1.1, x+.45, y-.85, 'b98a4a')
            else: poly([(x-.6, y+.2), (x-.35, y-1), (x+.3, y-1.2), (x+.65, y+.2)], '9a968e')
        else:
            s_, x, y = q
            if s_ == 'puits': rond(x, y, .3, '9a968e'); rond(x, y, .17, '3a93b8')
            elif s_ == 'barque': poly([(x-.55, y-.12), (x+.55, y-.12), (x+.35, y+.24), (x-.35, y+.24)], '8f5c30')
            elif s_ == 'embuscade': [d.line((*t(x-.3*k, y-.3), *t(x+.3*k, y+.3)), fill=c_, width=w_) for c_, w_ in ((noir, 5*tr), (hx('ff4a3a'), 3*tr)) for k in (-1, 1)]
            elif s_ == 'etal': bloc(x-.4, y-.35, x+.4, y+.2, 'a8743c'); bloc(x-.45, y-.5, x+.45, y-.15, 'd8b24a')
            elif s_ == 'feu': rond(x, y, .3, '5a5650'); rond(x, y-.05, .17, 'ff9a30')
            elif s_ == 'epave': poly([(x-.7, y), (x-.4, y+.35), (x+.5, y+.35), (x+.8, y-.1)], '6b4a2c')
            elif s_ == 'antre': rond(x, y, .42, '4a4644'); rond(x, y+.05, .26, '0c0608'); a, b_ = t(x, y+.02); z = max(1, .05*e); [d.rectangle((a+k*.11*e-z, b_-z, a+k*.11*e+z, b_+z), fill=hx('ff4030')) for k in (-1, 1)]
            elif s_ == 'jardin': bloc(x-1, y-.75, x+1, y+.75, '4c8c3a'); [rond(x+dx, y+dy, .2, c_) for dx, dy, c_ in ((-.6, -.4, 'e86a8a'), (.6, -.4, 'e86a8a'), (-.6, .4, 'f0d050'), (.6, .4, 'f0d050'))]; rond(x, y, .28, '3a93b8')
            elif s_ == 'exercice': bloc(x-.7, y-.6, x+.7, y+.6, 'c8a870'); [d.line((*t(x+dx, y-.3), *t(x+dx, y+.3)), fill=hx('5a3a20'), width=2*tr) for dx in (-.35, 0, .35)]
    if noms: ecrire(im, x0, y0, x1, y1, e, noms)
    return im
def batiment(b_, d, t, e, bloc, poly, rond):
    x0, y0, x1, y1 = emprise(b_); s, (to, ac) = b_['sorte'], TOIT[b_['ou']]; w, h = x1-x0, y1-y0; cx = (x0+x1)/2; f = y0+h*.6; px, py = porte(b_)
    def maison(x0, y0, x1, y1, to=to, mur='d8c8a4', cr=1): f = y0+(y1-y0)*.58; bloc(x0, f, x1, y1, mur); bloc(x0-.08, y0, x1+.08, f, to); d.line((*t(x0-.08, (y0+f)/2), *t(x1+.08, (y0+f)/2)), fill=hx(ac), width=max(1, round(.07*e)))
    if s in ('chateau',):
        bloc(x0, y0+.7, x1, y1, 'c9c2b4'); bloc(x0, y0+1.9, x1, y1, 'a39b8c'); bloc(cx-1, y0-.5, cx+1, y1-.3, 'd9d2c4'); bloc(cx-1.1, y0-.9, cx+1.1, y0+.2, to); d.rectangle((*t(cx-1.1, y0-.35), *t(cx+1.1, y0-.2)), fill=hx(ac))
        for x in (x0+.2, x1-.2): bloc(x-.55, y0, x+.55, y1, 'b8b0a0'); poly([(x-.7, y0+.1), (x, y0-1), (x+.7, y0+.1)], to)
    elif s == 'navire':
        poly([(x0+.5, y0+h*.45), (x1-.1, y0+h*.45), (x1+.25, y0+h*.3), (x1-.4, y1), (x0+.7, y1), (x0, y0+h*.35)], '7a4c28'); d.line((*t(x0+.4, y0+h*.68), *t(x1-.2, y0+h*.68)), fill=hx(ac), width=max(1, round(.1*e)))
        for k in range(1 if w < 3.4 else 3): x = x0+w*((k+1)/(2 if w < 3.4 else 4)); bloc(x-.06, y0-h*.35, x+.06, y0+h*.5, '4a2c18'); bloc(x-w*.1-.25, y0-h*.3, x+w*.1+.25, y0+h*.22, to)
        if w > 4: bloc(x0+.1, y0-.1, x0+1.7, y0+h*.5, '8f5c30'); bloc(x0, y0-.4, x0+1.8, y0+.1, to)
    elif s == 'trone':
        bloc(x0-.6, y0-1.2, x1+.6, y1, '9a968e'); bloc(cx-1.7, y0-.3, cx+1.7, y1, 'c9c2b4'); poly([(cx-2, y0-.2), (cx, y0-1.3), (cx+2, y0-.2)], to); bloc(cx-.45, y1-1.3, cx+.45, y1, '20140e'); [bloc(cx+q-.12, y0+.1, cx+q+.12, y1, 'e8e2d4') for q in (-1.4, -.85, .85, 1.4)]; [bloc(cx+q-.35, y1-1.9, cx+q+.35, y1, 'b8b2a6') or rond(cx+q, y1-2.1, .32, 'c9c2b4') for q in (-2.35, 2.35)]
    elif s in ('caverne', 'grotte') or (s == 'caserne' and b_['ou'] == 'montagnes'):
        poly([(x0-.2, y1), (x0+.1, y0+.1), (cx-.3, y0-.4), (x1-.2, y0), (x1+.2, y1)], '8d8a86'); rond(cx, y1-.35, .42, '20140e'); bloc(cx-.42, y1-.35, cx+.42, y1, '20140e')
        if s != 'grotte': bloc(cx-1, y0+.25, cx+1, y0+.55, to)
    elif s == 'chene': maison(x0, y0, x1, y1); rond(cx, y0-.2, 1.05, '3f7f2c'); rond(cx+.2, y0-.45, .5, '62a03e', hx('62a03e'))
    elif s == 'moulin':
        u = 1 if b_['nom'][-1] == '1' else .85; poly([(x0-2.2, y1+.62-u), (x0+.6, y1+.62-u), (x0+.6, y1+.62+u), (x0-2.2, y1+.62+u)], 'b98a4a'); [bloc(x0-2.2+k*.4, y1+.62-u, x0-2+k*.4, y1+.62+u, 'a67846', hx('a67846')) for k in range(7)]; maison(x0, y0, x1, y1); rond(x0-.5, y1-.75, .7, '7a4c28'); rond(x0-.5, y1-.75, .45, 'a8743c'); rond(x0-.5, y1-.75, .16, '3a2010')
    elif s == 'tissage': [poly([(x-.5, y1+.2), (x-.3, y0-.5), (x+.3, y0-.6), (x+.5, y1+.2)], '9a968e') for x in (x0+.1, x1-.1)]; poly([(x0+.3, y0+.2), (cx, y0-.2), (x1-.3, y0+.2), (x1-.4, y1-.2), (x0+.4, y1-.2)], to); d.line((*t(x0+.4, y0+.7), *t(x1-.4, y0+.7)), fill=hx(ac), width=max(1, round(.14*e)))
    elif s == 'halle_forge': [bloc(x-.12, y0+.2, x+.12, y1, '6b4a2c') for x in (x0+.1, x1-.1)]; bloc(x0-.1, y0-.1, x1+.1, y0+.65, to); bloc(cx-.4, y0-1.1, cx+.4, y1-.1, '8a8276'); rond(cx, y1-.35, .22, 'ff9a30')
    elif s == 'auberge': maison(x0, y0, x1, y1); maison(cx-.7, y0-.35, cx+.7, y1-.75); bloc(x1-.6, y0-.4, x1-.3, y0+.25, '8a8276')
    elif s == 'halle': maison(x0, y0+.2, x1, y1); bloc(cx-.55, y0-.7, cx+.55, y0+h*.55, 'e8dcc0'); poly([(cx-.75, y0-.6), (cx, y0-1.5), (cx+.75, y0-.6)], to)
    elif s == 'perchee': [bloc(x-.07, y1-.2, x+.07, y1+.35, '4a2c18') for x in (x0+.15, x1-.15)]; bloc(x0-.15, y1-.3, x1+.15, y1-.1, '8a6a3a'); maison(x0, y0-.1, x1, y1-.25)
    elif s == 'tente': poly([(x0, y1), (cx, y0-.2), (x1, y1)], 'c8a878'); poly([(cx-.18, y1), (cx, y0+.3), (cx+.18, y1)], '20140e')
    elif s == 'grange': maison(x0, y0, x1, y1, 'b8863a', '8f5c30')
    elif s == 'bergerie': maison(x0, y0, x1, y1, '8f8a80', 'b0a890')
    else: maison(x0, y0, x1, y1); s == 'caserne' and (bloc(x1-.7, y0-.8, x1, y1, 'a39b8c'), bloc(x1-.8, y0-1.1, x1+.1, y0-.6, to))
    if s not in ('trone', 'caverne', 'grotte', 'navire', 'tente', 'chateau') and not (s == 'caserne' and b_['ou'] == 'montagnes'):
        if b_['porte'] == 's': bloc(px-.15-w*.03, py-.34-h*.08, px+.15+w*.03, py, '3a2010')
        elif b_['porte'] == 'n': bloc(px-.15, py-.02, px+.15, py+.1, '3a2010')
        else: bloc(px-.08, py-.2, px+.08, py+.2, '3a2010')
    if s == 'chateau': bloc(cx-.4, y1-1, cx+.4, y1, '3a2010')
GRANDS = [('LE ROYAUME DES MONTAGNES', 47.4, 5.2, 3), ('LE ROYAUME PORTUAIRE', 20.8, 73.4, 3), ('LE ROYAUME DES PLAINES', 101.4, 44, 3), ('LA PLACE FORTE DU ROI', 103, 52.4, 2), ('LE COMPTOIR DE LA GUILDE', 54.2, 62.2, 2), ('LA FORÊT NOIRE', 50, 80.6, 2), ('LA FORÊT DU NORD', 35, 30.6, 2), ('LE BOIS', 60, 42, 2), ('LE BOIS DES PLAINES', 70.4, 58.2, 2), ('LE MARAIS', 42.2, 61, 2), ('LE PAYS DE DUN', 58.6, 26.6, 2), ('LE CAMP DU LAC', 38, 34.6, 2), ('LE CAMP DE LA FORÊT', 55.4, 72.9, 2), ('LES ALPAGES', 34.6, 12.6, 2), ('LA CARRIÈRE', 66.4, 5.7, 2), ("LA PLAGE D'ARRIVÉE", 93.4, 76.6, 2)]
def ecrire(im, x0, y0, x1, y1, e, noms):
    pris = []
    def mot(x, y, txt, ech, coul=(255, 255, 255, 255), force=False):
        w = LE.largeur(txt, True)+4; c = Image.new('RGBA', (w+4, 18)); LE.ecrit(c, w//2+2, 5, txt, coul, contour=(20, 12, 10, 255), gras=True, ou='c'); bb = c.getbbox(); c = c.crop(bb).resize(((bb[2]-bb[0])*ech, (bb[3]-bb[1])*ech), Image.NEAREST); u, v = int((x-x0)*e-c.width/2), int((y-y0)*e-c.height/2)
        if not (0 <= (x-x0)*e < im.width and 0 <= (y-y0)*e < im.height): return
        u = min(max(2, u), im.width-c.width-2)
        for dv in (0, c.height, -c.height, 2*c.height):
            if not any(u < q[2] and q[0] < u+c.width and v+dv < q[3] and q[1] < v+dv+c.height for q in pris): v += dv; break
        else:
            if not force: return
        pris.append((u, v, u+c.width, v+c.height)); im.alpha_composite(c, (u, max(0, v)))
    if noms == 1:
        legende(im, e)
        for n, x, y, ech in GRANDS: mot(x, y, n, ech-1 if e < 16 else ech, (255, 236, 170, 255) if ech == 3 else (255, 255, 255, 255), True)
    if noms >= 2:
        k = 2
        for b_ in B:
            if b_['sorte'] != 'maison': mot(b_['x'], b_['y']+b_['h']/2+.45, b_['nom'], k, (255, 236, 170, 255), True)
        for q in PONTS: mot(q[0], q[1]+(1.1 if q[4] == 'h' else 1.5), q[5], k, (190, 235, 255, 255))
        for s_, n, x, y in TOURS: mot(x, y+.6, n, k)
        for b_ in B:
            if b_['sorte'] == 'maison': mot(b_['x'], b_['y']+b_['h']/2+.3, b_['nom'].replace('Maison ', ''), max(1, k-1))
def legende(im, e):
    L = [('r3', 'la route : pierre, bois et fer'), ('r2', 'le chemin : bois et pierre'), ('r1', 'le sentier de terre'), ('embuscade', 'une embuscade possible'), ('antre', 'un antre'), ('pierre', 'la pierre'), ('mouton', 'les moutons'), ('ail', "l'ail des ours"), ('lin', 'le lin'), ('chene', 'les chênes à couper'), ('ble', 'le blé'), ('fer', 'le fer'), ('poisson', 'la pêche')]
    d = ImageDraw.Draw(im); x, y = im.width-470, 30; d.rectangle((x, y, x+440, y+320), fill=hx('16303f'), outline=hx('e2b23c'), width=3); noir = hx('140c0a')
    for i, (k, t) in enumerate(L):
        u, v = x+38, y+22+i*23
        if k[0] == 'r' and k[1].isdigit(): d.rectangle((u-22, v-(4 if k == 'r1' else 7), u+22, v+(4 if k == 'r1' else 7)), fill=hx({'r3': 'cfc8ba', 'r2': 'c0935a', 'r1': 'a67c4c'}[k]), outline=None if k == 'r1' else hx({'r3': '3c3a40', 'r2': '6e4a28'}[k]), width=2)
        elif k == 'embuscade': [d.line((u-7*q, v-7, u+7*q, v+7), fill=hx('ff4a3a'), width=4) for q in (-1, 1)]
        elif k == 'antre': d.ellipse((u-9, v-9, u+9, v+9), fill=hx('0c0608'), outline=hx('6a6462'), width=3); [d.rectangle((u+q-1, v-1, u+q+1, v+1), fill=hx('ff4030')) for q in (-3, 3)]
        elif k == 'chene': d.ellipse((u-10, v-10, u+10, v+10), fill=hx('4a7a24'), outline=noir); d.ellipse((u-4, v-4, u+4, v+4), fill=hx('d08a3a'))
        elif k == 'mouton': d.ellipse((u-7, v-6, u+6, v+6), fill=hx('ffffff'), outline=noir); d.ellipse((u+3, v-4, u+9, v+3), fill=hx('3a3230'))
        else: d.polygon([(u, v-7), (u+7, v), (u, v+7), (u-7, v)], fill=hx(RES[k][0]), outline=noir)
        c = Image.new('RGBA', (230, 14)); LE.ecrit(c, 1, 2, t, (255, 244, 214, 255), gras=True); c = c.resize((460, 28), Image.NEAREST); im.alpha_composite(c.crop((0, 0, 372, 28)), (x+72, v-13))
def toutes_places_(e=20): C = Champ(10, 0, 111, 85, 20); C.pur = ~elargi((~C.eau)|C.quai, 5); return toutes_places(C)
VUES = {'ile': (10, 0, 111, 85, 20, 1), 'plaines': (72, 40, 110, 70, 40, 2), 'montagnes': (28, 1, 72, 25, 40, 2), 'port': (11, 48, 48, 77, 40, 2), 'comptoir': (45, 47, 64, 64, 60, 2), 'camps': (26, 22, 66, 48, 36, 2), 'foret': (34, 68, 76, 84, 40, 2)}
if __name__ == '__main__' and sys.argv[1:2] != ['controle']:
    S = toutes_places_()
    if sys.argv[1:2] == ['vue']: dessine(*map(float, sys.argv[3:7]), int(sys.argv[7]), S=S).save(sys.argv[2])
    else:
        for n, (a, b_, c, d_, e, k) in VUES.items():
            if not sys.argv[1:] or n in sys.argv[1:]: dessine(a, b_, c, d_, e, k, S=S).save(f'art/plan/{n}.png'); print(n)
def exporte(S):
    pt = lambda p: [list(q) for q in p]; z = lambda t, n, p: dict(type=t, nom=n, forme=pt(p))
    json.dump(dict(_lisez_moi="Le plan de la nouvelle île (v0.4), écrit par scripts/dessin/plan.py, dans les coordonnées de docs/donnees/cartes/carte.json. Le jeu ne le lit pas.", depart=[88.6, 73.4], contour=pt(COTE), ilot=pt(ILOT), digue=pt(MOLE), lacs=[dict(nom=n, forme=pt(p)) for n, p in LACS.items()], rivieres=[dict(nom=n, largeur=l, points=pt(p)) for n, (l, p) in RIV.items()],
        zones=[z('montagne', 'les Monts Brumeux', MONT)]+[z('foret', n, p) for _, n, p in FORETS]+[z('marais', 'le marais', MARAIS), z('prairie', 'le Pays de Dun', PATURE), z('ville', 'la ville des montagnes', VILLE), z('carriere', 'la carrière', CARRIERE)]+[z('prairie', 'les alpages', p) for p in PRES]+[z('plage', n, p) for n, p in PLAGES]+[z('champs', None, p) for p in CHAMPS],
        chemins=[dict(niveau={3: 'route', 2: 'chemin', 1: 'sentier'}[n], nom=nom, points=pt(p)) for n, nom, p in R], ponts=[dict(zip(('x', 'y', 'longueur', 'largeur', 'sens', 'nom'), q)) for q in PONTS], murailles=[dict(nom=n, points=pt(p), portes=pt(g), arches=pt(a)) for n, p, g, a in MURS], quais=pt(QUAIS), places=[dict(nom=n, x0=a, y0=b_, x1=c, y1=d) for n, a, b_, c, d in PLACES],
        batiments=B, tours=pt(TOURS), objets=pt(OBJETS), barques=pt(BARQUES), embuscades=pt(EMBUSCADES), passerelles=pt(PASSERELLES), recoltes={k: [list(q) for _, p in v for q in p] for k, v in S.items()}), open('art/plan/ile.json', 'w'), ensure_ascii=False, indent=0)
if __name__ == '__main__' and sys.argv[1:2] == ['controle']:
    S, E = controle(); exporte(S); print({k: [len(p) for _, p in v] for k, v in S.items()}); print(len(E), 'défauts'); [print(' -', e) for e in E]
