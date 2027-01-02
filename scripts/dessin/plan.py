"""Le plan de la nouvelle île (v0.4) : un schéma à valider avant les vrais dessins. La vieille carte n'est qu'une intention : mêmes royaumes, mêmes lieux, mêmes noms, à peu près aux mêmes endroits ; les routes, les murailles, les pontons et la place des bâtiments sont repensés.
    python3 scripts/dessin/plan.py              -> art/plan/ile.png, un détail par grand lieu, et le contrôle
    python3 scripts/dessin/plan.py vue <png> x0 y0 x1 y1 <pixels par unité>
Les données sont ici, en unités de la carte (x vers l'est, y vers le sud, 1 unité = 20 cases, environ 11 m) ; elles sortent dans art/plan/ile.json. Le jeu ne lit rien de tout ça."""
from base import ART, DONNEES, art_
import sys, os, json, math, random, heapq, functools
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import lettres as LE
hx = lambda c, a=255: (int(c[:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)
def P_(t): return [tuple(float(q) for q in m.split(',')) for m in t.split()]

# ================================================================== la géométrie
@functools.lru_cache(8192)
def _lisse(p, ferme, n):
    N = len(p); out = []
    if N < 3: return p
    for i in range(N if ferme else N-1):
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = (p[(i-1) % N], p[i], p[(i+1) % N], p[(i+2) % N]) if ferme else (p[max(i-1, 0)], p[i], p[i+1], p[min(i+2, N-1)]); m = min(n, max(1, math.ceil(math.hypot(cx-bx, cy-by)/.07)))
        for k in range(m): t = k/m; u = t*t; v = u*t; out.append((.5*(2*bx+(cx-ax)*t+(2*ax-5*bx+4*cx-dx)*u+(3*bx-ax-3*cx+dx)*v), .5*(2*by+(cy-ay)*t+(2*ay-5*by+4*cy-dy)*u+(3*by-ay-3*cy+dy)*v)))
    if not ferme: out.append(p[-1])
    return tuple(out)
def lisse(p, ferme=False, n=8):
    """une courbe qui passe par tous les points (Catmull-Rom)"""
    return list(_lisse(tuple((float(a), float(b)) for a, b in p), ferme, n))
@functools.lru_cache(8192)
def _echantillon(p, pas):
    out = []
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        n = max(1, int(math.hypot(x1-x0, y1-y0)/pas)); out += [(x0+(x1-x0)*k/n, y0+(y1-y0)*k/n) for k in range(n)]
    return tuple(out)+(p[-1],)
def echantillon(p, pas): return list(_echantillon(tuple(map(tuple, p)), pas))
# ------------------------------------------------------------------ le relief et l'eau
COTE = P_('22.4,15.4 23.6,11.4 26.6,8 31,5.5 37,3.8 40.2,2 42.6,-.6 46,-2 50,-2.4 54,-2 57.4,-.8 59.4,.6 62,1 66,.6 70,.8 73.4,2 75.8,4.2 77,7.4 76.9,11 76,14 75.2,16.6 75,19 76.4,22.4 79.8,27 81.8,31.4 84.2,35 87,37 88.4,35.4 87.4,33 88.8,31 91,32 92.5,30 95.2,30 96.8,32.4 95.8,36.4 94.2,38.6 97,41 98.6,43.6 98.8,46 100.6,48 101.8,50 100.4,52.4 97.8,54 96.3,57 95.8,60.4 95.8,61.6 96,62.5 96.7,63.05 97.45,63.43 98.62,64.02 98.62,64.5 98.62,65.2 97.2,65.9 96.2,66.1 95.2,66.3 94,66.9 92,70 89.8,74 87,77.6 84.6,80.2 81.5,81.6 79,79.8 79.4,76.8 76,75.2 72.5,75.8 69.6,76.6 68.6,79.2 66.8,81.4 64.4,83.6 60,84.9 54,85.4 47,85.3 40,84.4 37.4,83.3 35.9,82.3 34.9,82.5 34,81.5 33.1,81.6 32.5,80.6 31.5,80.8 30.7,79.8 29.7,79.6 29.2,78.5 29.6,77.5 30.7,77 31.9,76.9 32.7,76 33.3,75.2 32.2,74.6 31.6,73.6 32.6,72 32.7,69 32.7,64 32.7,59.4 31.8,56.9 29,55.7 25.4,56.2 21.4,55.6 17.8,53.8 17.4,53.35 17,52.9 16.42,52.7 16.14,52.42 16.08,52.1 16.25,51.76 16.6,51.2 18,48.8 17.2,43 16.8,35 17.8,27.6 20.6,20.6')
ILOT = P_('98.06,62.48 98.06,55.1 111.54,55.1 111.54,72.8 99.56,72.8 99.56,63.23')      # la place forte du roi : une île, un seul pont, devant sa porte, à l'ouest, face à la place (R, 28/12)
COIN_HAUT = [(16.22, 50.2), (17.4, 50.2), (17.4, 51.8), (16.22, 51.8)]; SEUIL_MOLE = (17.05, 52.84, .908, -.419)      # la rue haute finit dans la mer par un coin d'équerre (R, 28/12 : « une coupe nette serait mieux ») ; là où la digue touche la terre, son pavé s'arrête droit et la route commence (x, y, son sens)
MOLE = P_('18,52.4 15.4,53.6 13.6,56 12.8,59.2 12.8,62.6')      # la digue de pierre qui abrite le palais flottant
LACS = {'le lac du camp': P_('27.6,38.8 28.8,36.4 31.6,35.5 35,36.3 37.6,35.9 39.2,36.7 39.5,37.8 38.9,39.2 39.2,40.3 38.5,41.9 36.8,42.7 32.8,43.2 29.6,42.5 27.9,41'), "l'étang de l'ouest": P_('21.2,40 23,40.3 24.7,42.6 25.2,44.6 23.8,46.1 21.8,45.6 20.7,43.7 20.3,41.4'), "l'étang des collines": P_('22.2,31.4 23.8,29.8 26,29.5 27,31 25.8,32.8 24.2,34.4 22.6,33.7'), 'le lac de la cathédrale': P_('46.51,8.6 46.51,10 46.18,10.48 45.83,11.1 45.68,11.79 45.68,12.48 45.73,13.1 45.73,13.76 45.99,14.18 46.51,14.5 48.2,15.1 50,15.7 51.8,15.1 53.49,14.5 54.01,14.18 54.27,13.76 54.27,13.1 54.32,12.48 54.32,11.79 54.17,11.1 53.82,10.48 53.49,10 53.49,8.6 52.51,8.6 52.51,9.9 51.71,10.31 48.29,10.31 47.49,9.9 47.49,8.6'), 'le lac de la guilde': P_('52,36.6 54.4,34.5 57,34.9 58.6,37 58.2,39.6 56,41.5 53,42 51,40.6 51,38.4')}
RIV = {'la cascade ouest': (.95, P_('47,5.9 47,6.6 47,7.4 47,8.8 47,12 47.4,14.2 50,15.5')), 'la cascade est': (.95, P_('53,5.9 53,6.6 53,7.4 53,8.8 53,12 52.6,14.2 50,15.5')),
       'la grande rivière': (1.6, P_('50,15.3 50,19 50,22.6 48,25.4 44.6,28 43,31 44.6,34.6 47,37.4 46.2,41 44.6,44.6 45.4,48 46.5,51.6 46.5,56 46.5,60 46.6,63.8 45.6,65.1 42.4,65.2 40.5,65.4 39.05,66.3 38.6,67.3 38.5,68.4 37.6,69.6 36.2,71.2 34.6,72.8 32.4,75 30.2,76.5 28.4,76.6')),
       'le bras de la guilde': (.8, P_('66.4,44.7 66.4,46.4 66.1,47.5 64.5,47.8 62.8,48 62.55,50.2 62.55,55 62.55,59.85 60.62,60.815 60.62,63 60.62,67.6')),
       'la rivière des moulins': (1.25, P_('72.6,25.2 75.4,29.6 77.6,34 79.4,38.6 81.8,43 82.2,47 81.8,51.6 82.6,56 82.2,60 79.6,63.4 75.4,65.4 70,66.3 64,67.4 58,68 52,67.6 47.4,66.3 42.4,65.7'))}
MONT = P_('21.6,21 22.6,14.6 24.6,9.6 30,5.6 38,2.8 41,1 43.4,-1.4 50,-3 56,-1.6 58.8,0 62,.8 66,.3 70,.5 73.8,1.7 76.4,4 77.6,7.4 77.4,11.2 76.4,14.4 75.4,17.2 76,22.8 79.4,27.6 81.6,32 83.4,35.4 79,36.4 72,37.2 64,35.8 57,33.6 51.8,33 47,32.8 42,31 38.4,27.6 31,25 23.6,23.4')
FORETS = [('nord', 'la forêt du nord', P_('19.4,37 21,27.6 25,25.4 31,28 38,31 43,32.2 45.4,34.6 46.6,37.6 46,41 44.4,45.4 41,48 32,48.4 23,48 19.4,45')),
          ('bois', 'le bois', P_('52,34 60,35 67.6,38 69.4,42 66.4,46.4 62,48.4 56,47.4 50,45.4 47.4,42 47.4,38.6 49.6,36.4')),
          ('chenes', 'le bois des plaines', P_('63.4,58 66.6,55 70.8,54.4 72.6,57 74.6,60 76.4,62.4 71.6,64.6 66,65.8 61.6,65 61.4,61.4')),
          ('noire', 'la forêt noire', P_('37.6,73 41,72 47,71.9 54,71.9 62,71.2 68,70.6 72.6,72 72,73.8 68.4,75 66.4,78.6 63,81.2 54,81.9 45,81.8 38.6,81 35.4,78.4 35.8,75'))]
MARAIS = P_('39.4,61 39.6,57.2 42.6,55.4 45.4,56 45.2,59.6 44.4,62 43.4,63.6 42.2,64.6 40.6,65.4 39.2,64')
PRES = [P_('25,13 28.4,10.4 32.6,10.8 36.4,8.8 38.2,9.1 39.1,10.4 39.4,12 39.6,13.6 40.1,14.6 40.1,17.5 42.3,18.8 42.4,19.6 41,21 39.4,23.8 35.4,25 31,23.8 30,20.6 27,19.2 24.9,16.4')]      # les alpages : un seul grand pré ; la montagne descend entre lui et la ville, jusqu'à la muraille : on ne saute pas dedans (R, 28/12)
PATURE = P_('53.2,25.4 57,24.2 61,23.8 63.6,25.2 63.4,27.6 63.8,30.6 61.8,33.4 57.4,32.4 56,29.4 53.8,28')
VILLE = P_('42.8,10.8 44.4,7.4 46,5.8 50,6.2 54,5.8 55.6,7.4 58,11.6 60.8,13.6 61.6,17.4 61.4,21 59.4,22.8 44.6,22.8 42.6,21 42.2,17.4')
CARRIERE = P_('59.8,12.2 60.3,10.2 60.9,8 61.3,5.6 61.7,4.2 63.6,3.75 65,3.05 69.8,3.05 71.2,3.75 73.2,4 73.8,5.4 74,7 73.8,10 73.6,12.8 72.8,14.7 70.6,15.4 67,15.4 64.8,14.4 63,13.4 61.2,12.9')      # taillée dans la montagne (R, 28/12)
ILES = [P_('53.5,38.9 53.75,38.35 54.35,38.2 54.7,37.7 55.35,37.75 55.75,38.2 56.35,38.35 56.4,38.75 55.85,39 55.5,39.35 54.95,39.2 54.35,39.45 53.8,39.35')]      # une île au milieu du lac de la guilde : trois arbres, personne
ILOTS_ROCHE = []      # les piles de roche laissées debout : ce qui fait les couloirs et les alcôves de la carrière
PLAGES = [('la grève de la bande du lac', P_('39,36.9 38.6,39.2 38.7,40.4 38.2,41.9 40,42 41.5,41.5 42.4,40.4 42.3,38.4 41.7,37.2 40.4,36.7')), ("la plage d'arrivée", P_('94,66.9 92,70 89.8,74 87,77.6 84.6,80.2 82.6,80.8 82.4,78.4 84.6,75.2 87.2,72.6 88.8,69.4 91,66.9')), ('la plage des gorges', P_('72,17.6 76.9,21.9 80.5,26.6 81.6,30 78,29.4 75,25 72,21.4')), ("l'anse de l'est", P_('87.4,33 88.8,31 91,32 92.5,30 95.2,30 96.8,32.4 95.8,36.4 93.4,37.4 90,36.6 88,35.8'))]
PARCELLES = [(e, P_(p)) for e, p in (      # des lanières séparées par des bandes d'herbe ; mûr, vert (il repousse), en jachère (la terre se repose)
    ('mûr', '73.3,47.1 74.5,45.3 76.2,44.6 76.3,50.3 74.6,50.5 73.2,50'), ('mûr', '76.75,44.4 78.5,44.3 78.6,50.5 76.8,50.4'), ('jachère', '79,44.5 80.7,44.9 80.8,47.2 79.05,47.3'), ('mûr', '79.05,47.7 80.8,47.6 80.85,50.4 79.1,50.5'),
    ('mûr', '74.3,52.9 81,52.8 81.05,54.5 74.8,54.7'), ('vert', '75.05,55.1 81.05,54.95 81.05,56.5 76,56.7'), ('mûr', '76.6,57.1 81.05,56.95 81,58.4 77.9,58.5'),
    ('mûr', '83.9,45.2 86,45.1 86.05,49.1 83.9,49'), ('vert', '86.45,45.2 88.3,45.9 88.7,47.5 88.5,49.2 86.5,49.1'), ('mûr', '83.8,52.9 86.1,52.8 86.2,55 83.8,55.1'), ('jachère', '83.8,55.5 86,55.4 85.6,57.2 83.8,57.3'))]
CHAMPS = [p for _, p in PARCELLES]; EPOUVANTAILS = [(77.65, 46.1), (78.4, 53.9), (85, 46.7)]
# ------------------------------------------------------------------ ce qui casse les zones : de l'eau, des marches, des haies, des vallons (et, par règle : des rochers et des ronces, voir Champ.reliefs)
RUISSEAUX = [P_('38.4,11.2 36.4,11.5 35,12.6 34.45,14 34.35,16.5 33.6,18.4 31.4,19.2 30,21.4 28.8,24 27,26.6 25.4,29.8'), P_('94.8,41.2 91.8,41.8 88.8,41.2 85.8,40.4 83,40.8 80.8,41'), P_('79.4,70.6 78,72.4 77.8,74 78.2,76.4'), P_('46.55,76.3 46.55,77.1 46.55,78.2 46.5,80 45.8,82.4 46,85.6'), P_('48.55,6.28 47.9,6.28 47,6.28'), P_('51.45,6.28 52.1,6.28 53,6.28')]      # les deux derniers : au pied du château des montagnes, ce qui coule des logis rejoint les cascades
def mare(x, y, a, b, g=0): q = random.Random(g+int(x*97+y*31)); return [(x+a*q.uniform(.78, 1.16)*math.cos(k*.785), y+b*q.uniform(.78, 1.16)*math.sin(k*.785)) for k in range(8)]
MARES = [mare(38.6, 10.9, 1.1, .75), mare(94.6, 49.3, .95, .6), mare(95.2, 41, 1, .65), mare(79.8, 70.4, 1.15, .7), mare(58.9, 27.5, .7, .45), mare(41, 57.6, .8, .5), mare(43.4, 58.6, .9, .55), mare(41.6, 60, .75, .5), mare(43.4, 61.1, .7, .45), mare(46.55, 76.28, .84, .36), mare(63, 74.3, .9, .55), mare(38.9, 75.9, .55, .4), mare(41.9, 26.7, .75, .5), mare(66.2, 44.6, .9, .55), mare(85.9, 71.2, .7, .45), mare(70.95, 13.3, .62, .4, 32)]
FALAISES = [P_('27.4,20.4 29.6,19.6'), P_('36.6,22.6 38.8,21.8 40.2,20.2'), P_('85.8,39 88.6,38 90.8,38.8'), P_('92.8,39.2 95,39.8 96.2,41.4'), P_('66,55.6 67.8,53.9 69.6,53.8'), P_('82,69 84.4,68.6 86,69.8'), P_('34.8,47.2 37.8,46.8 40,47.6')]      # une marche de terre et de roche : on la contourne
# ------------------------------------------------------------------ les étages (R, 27/12 : « jouer avec l'altitude ») : UNE règle partout. Un bord ne se franchit pas ; un sentier le passe par un escalier,
# un chemin ou une route par une pente ; une rivière en tombe en cascade. (nom, niveau, hauteur de la paroi (négative : un creux), matière, tombe dans la mer ?, le contour)
NOBLES = 'la ville haute', 'la terrasse du château', 'le parvis du trône'      # les plateformes d'un roi : la pierre grise taillée net, au mur et à l'escalier ; partout ailleurs, la pierre des chemins (R, 28/12 : « deux types de mur et deux types d'escalier »)
ETAGES = [
 ('les alpages', 1, 1.1, 'roche', 0, P_('17,18 21,21 24.6,22.9 27.8,23.8 30.4,24.2 32.8,24.4 35.4,24.4 38,23.6 40.6,22.8 42.2,22.3 42.6,21.4 42.6,20 42.6,18.2 43,16.6 45,12 45,0 30,-3 17,0')),
 ('la ville haute', 1, .75, 'taille', 0, P_('41.6,-7 41.6,18.6 61.8,18.6 61.8,-7')),
 ('les hauts de la carrière', 1, 1.1, 'roche', 0, P_('61.4,-2 61.4,19.1 63.6,19.1 67.2,17.3 70.8,17.3 73.2,16.1 80,16.1 80,-3')),      # sa falaise passe entre la carrière et la route des gorges : on n'y monte que par la ville (R, 28/12)
 ('le gradin de la carrière', 2, 1, 'roche', 0, P_('60,-3 60,8.9 61.8,8.9 63.4,9.7 65.8,9.7 67.8,8.7 69.6,8.7 71.6,9.7 80,9.7 80,-3')),      # la montagne descend vers la ville en trois marches ; la pierre se pioche au pied de chacune (R, 28/12)
 ('le haut gradin', 3, 1, 'roche', 0, P_('60,-3 60,6.4 62.4,6.4 63.8,7.1 66.2,7.1 67.6,6.4 69.2,6.4 70.4,7 72.4,7 73.4,6.5 80,6.5 80,-3')),
 ('la paroi du fond', 4, 1.9, 'roche', 0, P_('60,-3 60,3.9 63.6,3.9 65,3.2 69.8,3.2 71.2,3.9 80,3.9 80,-3')),
 ('le trou de la carrière', 0, -1, 'roche', 0, P_('66.8,12.4 68,11.8 70.8,11.8 72,12.4 72,13.9 70.9,14.45 67.9,14.45 66.8,13.9')),
 ("l'alpage d'en haut", 2, .75, 'roche', 0, P_('20,-3 21,12.4 24,13.7 27.6,14.2 31,14.1 34.8,14.2 38.2,14 39.9,14 41.2,13.1 42.1,11.7 42.6,10.2 42.9,8.4 41,-3')),
 ('le parvis du trône', 2, 1.1, 'roche', 0, P_('44.2,0 44.2,5.6 45.4,7 48,7.2 52,7.2 54.6,7 55.8,5.6 55.8,0 50,-2')),
 ('le Pays de Dun', 1, 1, 'roche', 0, P_('64.99,24.26 64.99,25.6 65.9,26.05 65.9,27.6 64.99,27.6 64.99,29.89 66.85,30.82 66.85,33.3 65.75,33.3 65.75,34.1 64.1,34.1 62.96,34.69 57.79,34.69 53.95,32.77 53.95,31.39 53,30.91 53,29.74 52.05,29.26 52.05,25 53.15,24.45 54.36,24.45 55.84,23.71 63.89,23.71')),
 ('la corniche des grottes', 2, 1.2, 'roche', 0, P_('58.9,26.8 62.6,26.8 62.6,28.3 61.6,28.3 60.7,28.75 58.9,28.75 57.6,28.1 57.6,27.45')),
 ('la colline du lac', 1, 1, 'terre', 0, P_('32.4,28.4 34.4,26.9 37,28.2 39.4,29.2 41.2,30.4 41.5,32.2 41.9,33.6 41,34.5 38.6,34.8 36,34.7 33.6,34.6 32.2,33.6 32,31')),
 ('la butte du village abandonné', 1, 0.9, 'terre', 0, P_('60.3,36.95 61.6,36.3 65.85,36.3 68.25,37.5 68.25,45.4 67.5,45.78 62.1,45.78 61.45,45.45 61.45,39.9 60.3,39.9')),
 ('le rocher de la guilde', 1, 1.9, 'roche', 0, P_('46.8,51.1 62.6,51.1 62.6,58.45 60.2,59.65 60.2,66.01 51.62,66.01 46.8,63.6')),      # contre ses deux rivières (R) : son bord, c'est leur rive
 ('la rue haute', 1, 0.6, 'taille', 0, P_('16.22,50.2 30.3,50.2 30.3,52.25 19.9,52.25 19.9,51.5 16.22,51.5')),
 ('la butte du hameau', 1, 0.7, 'terre', 1, P_('92.9,43.85 99.3,43.85 103.55,45.97 103.55,54.05 102.25,54.7 101.2,54.7 96.9,52.55 92.2,52.55 91.6,52.25 91.6,44.5')),
 ('le rocher du roi', 0, 1.4, 'roche', 1, P_('98,54.2 101.5,53 105.5,52.5 114.1,53.5 115.1,60 114.5,73.4 112,76.4 100.5,76.4 97.4,73.8 97,63 97.1,58.6 97.2,56')),
 ('la tête du pont', 0, 1.4, 'roche', 1, P_('95.2,62.8 95.2,61.6 98.2,61.6 98.75,63.9 98.7,66 95.4,67.6 94.2,67.4 94.2,65.6')),      # la rive en face de la porte : la même roche, à la même hauteur ; le pont-levis est à plat
 ('la terrasse du château', 1, 0.7, 'taille', 0, P_('99.1,55.85 110.8,55.85 110.8,59.6 99.1,59.6')),
 ('le bas de la forêt noire', -1, -.55, 'terre', 0, P_('36,85 39.6,81.4 41,80.3 42.4,80.3 43.7,79.6 45.6,79.45 46.1,78 46.8,77.05 48.4,76.9 49.8,77.7 50.9,78.5 52.6,78.2 54.2,78.4 55.6,79.2 57.4,79.4 59,79 60.2,78 61.6,77.9 62.8,78.5 63.9,78.1 64.6,77 65.8,76.5 67.4,77 70,76.6 74,78 70,88 50,90 38,89')), # une marche basse qui serpente à travers la forêt, sous le camp
 ('les fosses du marais', -1, -.55, 'terre', 0, P_('39.7,58.3 40.3,56.7 42.2,56 44.7,56.4 45,59.2 44.3,61.4 43.8,62.4 43,62.3 42.5,61.4 40.2,60.6')), ('le creux perdu', -1, -.8, 'roche', 0, P_('39.2,26.2 41,25 43,25.3 43.4,26.8 41.8,28.2 39.6,27.9')),
 ('le cap du phare', 0, 1.1, 'roche', 1, P_('28,77.4 30.6,77.3 32.6,77.3 33.3,78 33,79.2 33.4,82 28,82')),
 ("le cap de l'est", 1, 1, 'roche', 1, P_('91,28 97,28 99,32 96.6,34 94.4,34.3 92.2,33.7 91,32.4'))]
FONDU = {'le bas de la forêt noire': (41.6, 44.2, 64.8, 66.9), 'les fosses du marais': (41.9, 42.8, 98, 99), 'la tête du pont': (93.8, 94.3, 120, 121)}      # une marche qui meurt en douceur à ses deux bouts (x : rien, pleine, pleine, rien) : on en fait le tour à pied
def fondu(nom, x):
    if nom not in FONDU: return 1.
    a, b_, c, d = FONDU[nom]; return np.clip(np.minimum((x-a)/(b_-a), (d-x)/(d-c)), 0, 1)
TENUS = [(99.1, 55.85, 110.8, 59.6), (100.2, 68, 104.4, 71.1), (107, 67.7, 110.7, 71.1)]      # là où rien ne se pose tout seul : derrière une haute maison, ou parmi ce qu'on a rangé à la main
LARGES = {'grand escalier': 1.05, 'perron': .5, 'perron est': .5}      # les escaliers d'apparat (demi-largeur)
PASSAGES = []
HAIES = [P_('72.2,46.4 73.6,44.2 76,42.9'), P_('72,48.2 72.1,50.6'), P_('78.6,43 80.2,43'), P_('73.6,54.6 74.4,56.6 76.2,58.4'), P_('80,70.8 82.4,71.6 82.8,73.8'), P_('84.6,71.4 84.4,74.4'), P_('80.4,77.4 82,75.4'), P_('72.4,66.7 75.4,66.6 77.6,66'), P_('66.6,48.8 68.6,48.2 69.6,46.4'), P_('86.6,62 89.4,61.9'), P_('88,54.4 89.8,54.2'), P_('26.4,39.6 26,42.2'), P_('45.6,68.9 49.4,68.8'), P_('65.4,68.1 69.4,67.7')]
VALLONS = [P_('38.8,25.8 40.6,24.8 43,25.2 43.4,26.8 41.8,28.4 39.4,28'), P_('70.6,26.6 72.2,25.9 73,27.4 72.4,29 70.8,28.8'), P_('27,22.6 29,21.8 30,23.2 28.8,24.8 27,24.2'), P_('63.9,17.9 67.2,17.8 70.8,17.8 72.2,17.6 71.8,18.6 68.4,18.7 63.9,19.3')]      # des creux verts cachés dans la roche, et le pied de la falaise de la carrière
# ------------------------------------------------------------------ les routes : 3 = pierre, bois et fer ; 2 = bois et pierre ; 1 = terre et bois
R = [
 (3, 'route du Sud', '35.4,66.5 36.2,66.85 37.2,67.25 38.6,67.3 40,67.3 41.2,67.5 42.4,68.8 44,70 46.4,70.6 54,70.2 62,69.6 70,68.8 77,68.2 83,66.6 86.6,65.1 90.2,64.95 91,64.55 91.3,63.8'),
 (3, 'route des Lacs', '31.4,50 31.35,49.2 30.7,48.1 29.8,47 26.8,43.4 25.8,39 27,34.8 28.8,31 31,26.8 33.2,23.6 36.2,20.4 38.6,19.7 40.6,19.35 41.4,18.7 41.85,17.9 42.5,17.45 44.2,17.4 46,17.4 50,17.4 56,17.4 59.8,17.4 61.5,17.45 62.15,17.9'),
 (3, 'rue du quai', '31.4,50 31.5,53 32.2,55.4 33.6,57.4 33.9,59.6 34.2,60.7 34.42,62'),
 (3, 'route Victoire', '62.15,17.9 62.65,18.6 62.7,19.4 62.9,20.3 64.4,21.2 67,21.9 68.7,24.2 67.75,27.2 69,29.8 71,32.4 73.2,36.2 76.4,40.4 79,42.8 80.6,43.8 82,44 84.4,44 87.8,44.3 90,46.4 90,49.6 91,52.6 90.75,55 90.85,56.6 90.95,58.2'),
 (3, "avenue du roi", '94.55,63.8 94.68,64.3 95.2,64.5 96.35,64 99.15,62.6 99.9,62.25 100.6,62.2 101.2,62.2'),
 (3, 'route 1', '88.6,73.4 89,70.4 90.2,67.4 90.6,64.9'),
 (2, 'route de la Guilde', '59.1,55.4 59.95,55.95 60.52,56.45 60.95,57.15 61.6,57.65 62.55,57.7 64.5,56.6 66.6,53 69.6,50 71.2,46.6 71.6,42 73.2,36.2'),
 (2, 'champs', '90.6,51.7 85,51.7 83,51.6 81,51.6 77,51.5 73.6,51.7 72.4,53.6 72.7,56.8 74,59.4 75,60.9'),

 (2, 'détour ouest', '30.3,47.9 27.4,48 24,48.1 20.6,47.4 18.8,45 18.6,41 19.2,37 20.3,33.4 20.8,29.6 22.8,27.6 26,26.2 31,26.8'), (2, 'détour est', '71,32.4 73.4,31.2 75.6,30 77.4,28.8 76.6,26 74.4,22.6 72.2,19.4 69.8,18.35 67,18.35 65.9,18.9 65.1,19.9 64.6,21.2'), (2, 'détour sud', '41.9,68.2 41,69.6 39,71.4 36.9,73.2 35.9,75.9 36.4,79 39.6,81.1 45,82.1 53,82.3 60,81.9 64.6,80.2 67,77.6 68.4,75.2 71.4,74.2 74.4,72.6 76.4,68.3'),
 (2, 'traverse', '54.2,63.7 54.2,64.3 54.2,65 54.2,67 54.2,70'), (2, 'bûcherons', '90.6,60.5 88,60.2 83.6,60.3 80.8,60.3 78,61 75,60.9 72,60 68.6,59.2 65.6,59.8 64.4,61.6 66.6,63.4 70.4,63.4 73.6,62.4 75,60.9'),
 (2, 'anneau', '54.2,52.6 50.9,52.8 49.3,54.4 48.95,57.1 49.3,61.8 50.9,63.5 54.2,63.7 57.5,63.5 58.65,62 58.6,58 58.72,56.9 59.02,55.5 58.95,54.2 57.5,52.8 54.2,52.6'), (2, 'g1', '48.95,57.72 51.7,57.72'), (2, 'g2', '56.7,57.72 58.6,57.72'), (2, 'g3', '54.2,50.8 54.2,52.6'), (2, 'g4', '54.2,60 54.2,63.7'),
 (2, 'hameau', '92.75,46.7 94,46.2 97,46.6 98.8,48.3 98.5,50.4 97,51.75 94,52 92.7,51.9'), (2, 'rue du four', '91,54.9 93.2,55.2 94.8,55.35 95.8,54.9 96.1,54 96.1,52.6 96.1,51.7'), (2, 'perron', '101,59.43 101,60.9'), (2, 'perron est', '109.95,59.43 109.95,60.9'), (2, 'rue des meules', '90.8,55.8 89,56.7 87.6,56.8 86.45,58 86.28,60.2'),
 (2, 'digue', '19.6,53.2 18,52.4 15.4,53.6 13.6,56 12.8,59.2 12.8,62'), (2, 'rue des filets', '19.6,53.2 20.8,54.35 23,54.85 26,55.05 29,54.95 32,55.3'), (1, 'escalier des filets', '25,51.8 25,53 25,54.9'), (2, 'rue des mineurs', '32.1,55.2 34.2,54.9 36,55.3 37.3,56.5 37.4,58.3 36.2,59.6 33.9,59.6'), (2, 'chemin des fosses', '35.9,63.3 37,63.36 38.6,63.36 39.8,63.2 40.6,63.12'), (2, 'descente des fosses', '37.3,56.5 38.4,55.5 40.2,54.95 41.8,54.95 42.3,55.3 42.3,56 42.3,56.5'), (1, 'entre les mares', '42.3,56.4 42.3,57.2 42.15,58.2 42.5,59.4 42.5,60.2 42.2,60.8 41.6,61.3 41.05,61.8 40.75,62.4 40.6,63.12'),
 (2, 'montée de la reine', '47,9.2 46.3,9.2 45.86,9.34 45.58,9.66 45.4,10.1 45.22,10.7 45.1,11.4 45.06,12.2 45.06,13 45.1,13.7 45.34,14.35 45.8,14.85 46.3,15.2 46.6,15.5'), (3, 'grand escalier', '50,6.1 50,7.6 50,9'), (2, 'esplanade', '47,9.2 50,9.2 53,9.2'), (2, 'montée du roi', '53,9.2 53.7,9.2 54.14,9.34 54.42,9.66 54.6,10.1 54.78,10.7 54.9,11.4 54.94,12.2 54.94,13 54.9,13.7 54.66,14.35 54.2,14.85 53.7,15.2 53.4,15.5'), (2, 'bas ouest', '43.92,17.6 43.92,19.8 44.56,20.88 45.7,21.47 47.8,21.47 48.72,20.3 48.72,17.6'), (2, 'bas est', '51.45,17.6 51.45,20.2 52.3,21.5 55.8,21.45 58.4,21.46 59.52,20.92 60.05,19.8 60.05,17.6'),
 (2, 'carrière', '57.5,17.2 57.48,16.2 57.48,15.6 57.62,15.1 58.12,14.4 58.5,13.2 58.85,12.05 60.6,11.2'), (1, 'la piste de la carrière', '60.6,11.2 62,11.7 63.6,11.6 64.5,11.1 64.6,10.4 64.6,9.6 64.6,9 65.2,8.4 67,8 69.4,7.95 70.9,8.4 71.4,8 71.4,7.2 71.4,6.4 70.8,5.6 68.6,5.3 66,5.5 63.8,5.7'), (1, 'le trou', '63.6,11.6 65.4,11.5 67.4,11 68.8,10.8 69.4,11.2 69.4,12 69.4,12.6 69.42,13.3'),
 (2, 'haut hameau', '38.95,16.9 38.97,15 38.95,14.1 38.1,13.45 36.4,13.1 34.6,13 32.4,13.25 31.1,14.2 30.95,15.9 31.6,17.4'), (2, 'rue haute', '31.6,52.7 30.7,53 29.9,52.95 29.62,52.6 29.62,52 28.9,51.8 26,51.8 22,51.8 21,51.85 20.6,52.1 20.6,52.7 20.3,53 19.6,53.2'), (1, 'vallon', '32.4,24.8 35.6,26.6 38.4,26.9 40.6,27.1'), (1, 'vallon est', '69,29.6 70.8,28.4'), (1, 'village perdu', '59.5,41.7 60.3,41.75 60.86,41.35 60.88,40.8 60.88,39.7 61.2,39.05 62.6,38.95 65,39 66.2,40.8 65.8,43 64,43.7 63.42,44.5 63.4,45.7 63.4,46.75 62.8,47.5 60.6,47.4 58.6,46 57.4,45.2'), (2, 'chemin des Bergers', '38.9,19.6 39.2,17.8 38,16.6 34.6,16.5 31.6,17.4 30.4,17.6'), (2, 'la combe', '35,21.6 33.4,22.3 31.6,22'),
 (1, 'la grève du lac', '42.93,39.86 42.56,39.8 42.38,39.82'), (1, 'le ponton du lac', '25.8,40.05 26.7,39.95 27.8,40'), (1, 'camp du lac', '28.1,45 31.8,45.4 36,45 40,43.9 42.8,41.8 43,39.2'), (1, 'le lac vers la guilde', '43.4,38.9 45,39.4 46.8,39.6 48.4,40.4 49.8,42.8 52,45.2 53.6,47.4 54.2,49.6 54.2,51.2'), (1, 'sentier du lac', '42.8,38.2 42.6,34.9 39.4,33.9 34,33.4 32.9,32.4 32,32.3 31.4,31.8'),
 (1, 'dun est', '68.5,28.9 66.6,29.15 65.6,28.95 65.45,28.4 65.45,27.2 65.1,26.6 64.3,26.9 63.7,28.4 63,30.6 60.6,30.9 58.6,30.9'), (1, 'dun nord', '58.6,30.9 57,30.2 56.6,28.4 57.6,26 61.2,25.4 62.9,25.9 63.5,27.2 63.6,28.6'), (1, 'la corniche', '62.7,30.7 62.2,30 62.1,29.2 62.1,28.1 61.6,27.5 60.2,27.6'), (1, 'la caverne', '62.1,31.9 63.6,32.97 65.1,32.87'), (1, 'dun sud', '62,31.8 60.9,33.6 60.77,34.6 60.75,35.8 59.8,37.2 59.4,39.2 59.5,41.6 58.6,44.2 55.8,46.8 53.6,47.6'),
 (1, 'camp de la forêt', '57.4,70 56.6,72 56.5,74.4 55.2,75.7'), (1, 'le tronc du chef', '54.9,76.1 54.7,75.7 54.6,75.35'), (1, 'noire ouest', '54.6,76.4 52.4,76.3 50,75 47.6,74.9 44.6,75.8 41.6,75.2 39.2,74 39.6,72 40.6,70.3'), (1, 'noire sud', '54.8,77.2 54.3,78.7 52.4,79.2 50,78.8 47,79.5 45.8,80.35 45,80.4 44.85,79.5 44.7,78.6 43.6,78.5 41.6,77.4 41.6,75.2'), (1, 'labyrinthe', '44.6,75.8 45.2,77.2 44.6,78.6'), (1, 'labyrinthe', '47.6,74.9 48.6,77 47,79.4'), (1, 'labyrinthe', '39.2,74 37.6,75.6 38.6,77.6 41.6,77.4'), (1, 'labyrinthe', '38.6,77.6 38,79.4 40.6,80.2 43.6,78.6'), (1, 'labyrinthe', '47,79.4 48.6,81 52,80.8 52.4,79.2'), (1, 'labyrinthe', '52.4,79.2 56.6,80 60.6,79.2 61.6,77.2'), (1, 'labyrinthe', '60.6,79.2 63.8,79.4 65,75.6'), (1, 'labyrinthe', '61.6,77.2 60.4,74.4 63.6,72.8 69,73.2'), (1, 'noire est', '55.8,76.6 58,76.4 61.6,77.2 65,75.6 69,73.2 73,70.6 74,68.6'),
 (1, 'le cap', '92.4,36 93,34.9 93.5,32.6'), (1, "l'anse", '89.5,45.6 90.5,44.2 91.2,42 91.6,39.6 92.4,36'), (1, 'phare du sud', '35.7,76.2 34,77.5 32.8,78.4 31.6,78.6'), ]
R = [(n, nom, P_(t)) for n, nom, t in R]
DEMI = {3: .55, 2: .38, 1: .2}
# ------------------------------------------------------------------ les ponts : chacun le sien, on y passe à plusieurs de front (x, y, longueur, largeur, sens, nom) ; « t » : de trois quarts, dans l'axe de sa porte (`porte34.py`), ses bouts parallèles à la porte
BIAIS = (.894, -.447)
def de_porte(q, a, b_): return round(q[0]+(a-100+b_-20)/160, 3), round(q[1]+(a-100-b_+20)/320, 3)      # un point du sol dans les mesures de `porte34.py` (a : le long de la porte, b : en profondeur)
ROI = (99.15, 62.6); LEVIS = -250, -334      # la porte du roi ; où finit le bois, où finit la pierre
CULEE = [de_porte(ROI, a, b_) for a, b_ in ((0, LEVIS[0]), (200, LEVIS[0]), (200, LEVIS[1]), (0, LEVIS[1]))]
def tablier(x, y, l, w): return [(x+BIAIS[0]*l/2*i+w/2*j, y+BIAIS[1]*l/2*i+w/4*j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
PONTS = [*((82.1, y, 2.1, w, 'h', f'le moulin-pont {i}') for i, y, w in ((1, 44, 1.28), (2, 51.6, .94), (3, 60.3, .94))), (*de_porte(ROI, 100, (LEVIS[0]-4)/2), 1.72, 1.15, 't', 'le pont-levis'), (47, 9.2, 1.35, 1.25, 'h', 'le pont de la reine'), (53, 9.2, 1.35, 1.25, 'h', 'le pont du roi'), (50, 17.4, 2.8, 1.8, 'h', 'le grand pont des cascades'), (38.6, 67.3, 2.7, 1.6, 'h', 'le pont du port'), (46.75, 39.55, 2.1, .5, 'h', 'le petit pont caché des bandits'), (54.2, 67.8, 2, 1.3, 'v', 'le pont du rocher'), (62.55, 57.7, 1.6, 1.1, 'h', 'le pont de la guilde'), (75.6, 30, 2.8, 1.1, 'h', 'le pont de corde'), (34.68, 13, 1, .94, 'h', 'le petit pont du hameau'), (34.32, 16.5, 1, .94, 'h', 'le petit pont des bergers'), (27.2, 26.2, 1, .94, 'h', "le petit pont de l'ouest"), (45.83, 82.15, 1, .94, 'h', 'le petit pont du sud')]
PETITS = 'le petit pont du hameau', 'le petit pont des bergers', "le petit pont de l'ouest", 'le petit pont du sud'      # une route passe un ruisseau : le pont de bois de la guilde, en petit
# ------------------------------------------------------------------ les murailles : des morceaux droits, à angle droit, dans le sens des aiguilles d'une montre (`fort.py`), une tour à chaque angle qui sort ; le seul pan en biais est celui d'une porte de trois quarts, toujours de 1,5 sur 0,75 (`porte34.py`) ; puis les portes, et les arches où passe une rivière
MURS = [('la place forte', P_('98.4,62.225 98.4,55.8 111.2,55.8 111.2,72.7 99.9,72.7 99.9,62.975 98.4,62.225'), [(99.15, 62.6)], []),
        ('la ville des montagnes', P_('62.9,15.8 62.9,17.525 61.4,18.275 61.4,22.4 42.6,22.4 42.6,18.275 41.1,17.525 41.1,13'), [(41.85, 17.9), (62.15, 17.9)], [(50, 22.4)]),
        ('le rocher de la guilde', P_('47.8,55.2 47.8,51.2 61.27,51.2 61.27,56.075 59.77,56.825 59.77,65.95 52,65.95'), [(54.2, 51.2), (60.52, 56.45), (54.2, 65.95)], []),
        ('le port', P_('28.2,50 34.6,50'), [(31.4, 50)], [])]      # une ville ouverte (R, 28/12) : une porte sur la route du nord et deux bouts de mur ; à l'est, des rochers et l'antre
# Monter sur la muraille (R, 28/12 : « des escaliers pour monter proche des entrées des différents royaumes […] ça permettra de monter en haut de la porte ») : près de chaque porte, du côté de la ville.
# 'face', 'longe' : contre un mur qui nous fait face ; 'est', 'ouest' : de ce côté d'un mur vu de côté ; 'pied' : une petite porte au pied d'une tour de la porte. Du chemin de ronde, on entre dans les tours par leurs petites portes. (x du mur, y, sorte)
MONTEES = {'la place forte': [(99.9, 64.05, 'est')], 'la ville des montagnes': [(42.6, 20.9, 'est'), (61.4, 20.9, 'ouest')],
           'le rocher de la guilde': [(56.5, 51.2, 'face'), (61.27, 54.6, 'ouest'), (59.77, 64.7, 'ouest')], 'le port': [(33.3, 50, 'longe'), (30.58, 50, 'pied')]}
def pieds_montees():
    """la place au sol de chaque escalier de rempart (x0, y0, x1, y1), avec de quoi venir au pied des marches"""
    o = []
    for L in MONTEES.values():
        for x, y, k in L: o += {'face': [(x-.3, y, x+.3, y+.55)], 'longe': [(x-.7, y, x+.36, y+.32)], 'est': [(x+.34, y-.3, x+1, y+.12)], 'ouest': [(x-1, y-.3, x-.34, y+.12)], 'pied': [(x-.2, y+.06, x+.2, y+.6)]}[k]
    return o
# Ce que les carriers ont laissé (R, 28/12 : « c'est assez vide […] travaille sur des décors »), dessiné par `chantier_carriere.py` : (pièce, variante, x, y du pied, demi-largeur). Le carrier vivait près du trou ; la pierre se fend au pied des gradins, attend au bord de la piste, descend par la chèvre.
DECORS = [('pousses', 2, 64.72, 13.2, .1), ('cabane', 0, 65.05, 13.3, .3), ('depot', 0, 65.68, 13.42, .28), ('pousses', 3, 64.68, 13.42, .06), ('gravats', 34, 66.0, 13.78, .1), ('grue', 0, 66.31, 13.35, .39), ('blocs', 0, 65.7, 14.2, .26), ('blocs', 1, 66.13, 14.42, .18),      # le camp du carrier : sa cabane, ses caisses, la grue au bord du trou, qui en sort un bloc
          ('charrette', 0, 65.4, 12.1, .3),
          ('pousses', 0, 61.62, 12.42, .1), ('fendue', 1, 62.1, 12.5, .26), ('gravats', 40, 62.5, 12.62, .13), ('blocs', 2, 62.95, 12.72, .26), ('pousses', 1, 63.32, 12.78, .1),      # où l'on fendait, où l'on taillait
          ('fendue', 0, 69.0, 10.45, .26), ('gravats', 46, 69.42, 10.6, .14), ('depot', 1, 69.8, 10.68, .24), ('pousses', 1, 70.1, 10.95, .08),
          ('blocs', 3, 70.75, 11.0, .22), ('charrette', 3, 71.35, 11.15, .3), ('pousses', 0, 70.42, 11.06, .1), ('pousses', 2, 72.75, 11.4, .13), ('pousses', 3, 73.0, 11.5, .06), ('fendue', 1, 72.6, 13.2, .26), ('pousses', 1, 72.2, 13.3, .1),
          ('pousses', 2, 61.1, 10.3, .13), ('pousses', 3, 61.36, 10.4, .06), ('pousses', 1, 63.62, 11.0, .1), ('gravats', 38, 63.86, 11.08, .12), ('pousses', 0, 65.36, 10.62, .1),
          ('pousses', 2, 61.4, 8.2, .13), ('fendue', 0, 62.0, 8.4, .26), ('gravats', 44, 62.4, 8.55, .14), ('blocs', 1, 62.8, 8.6, .18), ('depot', 2, 63.4, 8.8, .28), ('pousses', 3, 63.72, 8.86, .06),
          ('charrette', 3, 66.0, 8.8, .3), ('pousses', 0, 66.5, 8.72, .1), ('pousses', 3, 69.6, 8.4, .06), ('pousses', 1, 69.78, 8.45, .1), ('blocs', 2, 72.3, 8.6, .26), ('pousses', 0, 72.65, 8.62, .1),
          ('blocs', 0, 62.9, 5.95, .26), ('pousses', 2, 63.3, 6.05, .13), ('pousses', 1, 66.1, 6.25, .1), ('charrette', 0, 66.7, 6.05, .3), ('depot', 1, 69.6, 5.85, .24), ('gravats', 40, 69.95, 5.95, .12), ('pousses', 0, 72.6, 6.1, .1),
          ('depot', 1, 67.6, 13.45, .24), ('gravats', 48, 67.95, 13.62, .15), ('blocs', 3, 68.35, 13.7, .22), ('pousses', 0, 67.28, 13.5, .1), ('pousses', 2, 70.15, 13.62, .13), ('pousses', 3, 70.38, 13.75, .06), ('pousses', 1, 71.25, 13.85, .1)]      # au fond du trou
CLOSES = [('la place forte', 105.75, 67), ('la ville des montagnes', 52.5, 16.2), ('la carrière', 60.6, 11.2), ('la guilde', 54.2, 57.9)]      # ce que les murs ferment (le port est ouvert : la mer, et son pont)
# ------------------------------------------------------------------ les pontons : des lignes droites, à angle droit, tournées vers le large (x0, y0, x1, y1, demi-largeur)
QUAIS = [(32.07, 62.77, 32.07, 66.13, 1.37), (33, 58.4, 33, 61, .42), (33, 67.92, 33, 71.8, .42), (32.6, 60, 23.4, 60, .4), (30.2, 64.4, 16.4, 64.4, .55), (32.6, 70.2, 18.4, 70.2, .4), (27.4, 60, 27.4, 61.6, .22), (30.4, 70.2, 30.4, 72.2, .22), (27, 70.2, 27, 72.6, .22), (23.6, 70.2, 23.6, 72.6, .22), (20.2, 70.2, 20.2, 72.2, .22),
         (34.41, 40.71, 39.22, 40.71, 0.28), (36.6, 39.77, 36.6, 40.26, 0.23), (36.45, 38.97, 36.75, 38.97, 0.6), (37.84, 41.14, 37.84, 41.89, 0.22), (36.22, 41.14, 36.22, 41.71, 0.22), (34.06, 39.17, 34.35, 39.17, 0.62), (34.35, 39.96, 34.35, 40.26, 0.23), (27.45, 40, 30, 40, .22), (31.8, 45.2, 31.8, 41.6, .22)]
PLACES = [('le seuil du trône', 48.85, 6.2, 51.15, 7.2), ('la terrasse du chêne', 91.42, 57.5, 95.1, 57.93), ('la place des plaines', 90.35, 57.95, 95.65, 64), ('la place du port', 30.7, 61.4, 36.2, 67.5), ('le marché des montagnes, à l\'est du pont', 51.0, 15.3, 57.5, 18.12), ('le marché des montagnes, à l\'ouest du pont', 42.5, 15.3, 49.0, 18.12), ('la place de la guilde', 51.7, 56.5, 56.7, 60), ('la cour du roi', 100.02, 60.07, 110.7, 67.65), ('la rue des gardes', 105.3875, 67.5, 106.1125, 69.0), ('le devant des gardes', 101.62, 71.27, 109.4, 71.93), ("le pas de la porte", 98.74, 62.12, 99.36, 62.41), ("l'entrée du roi", 98.55, 60.07, 100.35, 62.19), ("l'allée d'honneur", 100.4, 58.79, 110.55, 59.54), ("la cour d'honneur", 102.46, 57.9, 109.04, 59.54), ('le jardin du roi', 100.83, 55.95, 102.48, 58.8), ('le potager du roi', 109.02, 55.95, 110.67, 58.8), ("le terrain d'exercice", 104.62, 68.9, 106.88, 71.29), ("l'esplanade du trône", 47.72, 7.82, 52.28, 10.15)]
ILE_TRESOR = [[(49.9+x/160, 13.325+y/160) for x, y in __import__('ile_tresor').QUAI], [(49.9+x/160, 13.325+y/160) for x, y in __import__('ile_tresor').PONT], *([(49.9+x/160, 13.325+y/160) for x, y in q] for q in (__import__('esplanade').BELVEDERE, __import__('esplanade').BOUCHE))]      # le quai de la cathédrale et son pont : de la pierre sur l'eau du lac
# ------------------------------------------------------------------ la guilde (R, 27/12) : pas de roi, mais personne ne l'attaque. Un rocher au carrefour : l'eau et la falaise tiennent trois côtés,
# les murs ne ferment que le reste (le nord, où la pente est douce) et ce qui mène aux deux ponts. Deux gardes par porte : ceux qui escortent les marchands.
GARDES_G = [(53, 50.3), (55.4, 50.3), (60.3, 54.9), (60.1, 58.3), (52.8, 64.65), (55.6, 64.65)]
# ------------------------------------------------------------------ les bâtiments (sorte, nom, x, y, largeur, profondeur, côté de la porte, royaume)
B = []
def b(sorte, nom, x, y, w, h, porte='s', ou=None): B.append(dict(sorte=sorte, nom=nom, x=round(x, 2), y=round(y, 2), w=w, h=h, porte=porte, ou=ou))
RUE = {nom: (DEMI[n], lisse(p)) for n, nom, p in R}
def bord(rue, x, w, bas=False):      # le bord nord d'une rue, sur la largeur d'une façade (bas : la moitié sud d'une rue en anneau)
    d, p = RUE[rue]; L = [v for u, v in echantillon(p, .1) if abs(u-x) <= w/2]; return min(v for v in L if not bas or v > (min(L)+max(L))/2)-d
# LA PLACE DU PLUS GRAND STADE (R, 27/12) : chaque stade ajoute une travée (maison : 1,2 puis 1,45 puis 1,7 de large, jamais plus profonde) ; partout la place du stade 3 est réservée,
# et le contrôle la vérifie. Dessinée, une maison est à son stade d'aujourd'hui, sur sa place. Ateliers, tavernes, casernes, bergeries, navires : dessinés au stade 3. Un palais, la halle, une ruine, un camp n'ont pas de stade.
MAXI = 1.7; STADES = {b_['nom'].replace('Maison ', '').split(' (dans')[0]: b_.get('stade', 1) for b_ in json.load(open(DONNEES+'/cartes/carte.json'))['batiments'] if (b_.get('nom') or '')[:6] == 'Maison'}
def rang(rue, ou, noms, sorte='maison', w=MAXI, h=.9, bas=False):      # des façades au nord d'une rue : elles en suivent la courbe, la porte donne dessus
    for t in noms.split(' ; '): n, x = t.split('@'); b(sorte, ('Maison ' if sorte == 'maison' else '')+n, float(x), bord(rue, float(x), w, bas)-h/2-.16, w, h, 's', ou)
P, Q, M, G = 'plaines', 'port', 'montagnes', 'guilde'
b('chateau', 'Le château et son donjon', 105.75, 57.55, 6.2, 2.8, 's', P); b('tresor', 'Le grand trésor', 105.75, 63.2, 6.8, 2.4, 's', P); b('cachot', 'Le cachot', 102.3, 69.8, 3.6, 2.6, 's', P); b('dortoir', 'Le dortoir des gardes', 108.6, 70.5, 2.5, 1.6, 's', P); R.append((1, 'le tour du trésor', P_('101,62.2 101,66.2 105.75,66.2 109.95,66.2 109.95,60.9'))); R.append((1, 'le devant des gardes', P_('102.3,71.6 105.75,71.6 108.6,71.6'))); R.append((1, 'la rue des gardes', P_('105.75,66.2 105.75,71.6')))      # la place forte : ses bâtiments et ses cours sont dans `chateau.py` et `cour_du_roi.py`
b('chene', 'La taverne du chêne', 93.55, 57.47, 2.9, 1.5, 's', P); rang('bûcherons', P, "La halle de l'outilleur@88.2", 'halle_forge', 2.9, 1.3)
rang('route Victoire', P, 'Le moulin 1@83.42', 'moulin', 1.15, 1.2); rang('champs', P, 'Le moulin 2@83.42', 'moulin', 1.15, 1.2); rang('bûcherons', P, 'Le moulin 3@83.42', 'moulin', 1.15, 1.2)
rang('route Victoire', P, 'La grange des moulins@86.5', 'grange', 1.8, 1.1); b('grange', 'La grange de la plage', 87.9, 68.6, 1.8, 1.1, 'e', P)
rang('route Victoire', P, 'Meule@88.55'); rang('hameau', P, 'Gerbier@92.95 ; Labêche@94.8'); rang('hameau', P, 'Motte@92.75 ; Javelle@94.6 ; à vendre (hameau)@96.45', bas=True); rang('champs', P, 'Sillon@85.95 ; Glaneur@88.1'); rang('rue du four', P, 'Pétrin@92.4 ; Troquet@94.3'); rang('rue des meules', P, 'Farinier@87.35 ; Blutoir@89.2')
rang('route du Sud', P, 'Copeau@84.8 ; Tenaille@86.7 ; à vendre (ville)@88.6'); rang('bûcherons', P, 'Cognée@85.05 ; Souche@79.75 ; Lécorce@77.8')
b('trone', 'La salle du trône', 50, 4.8, 4.9, 2.4, 's', M); b('caverne', 'La taverne-caverne', 56.5, 13.6, 2.3, 1.5, 's', M); b('caserne', 'La caserne, dans la roche', 59.42, 15.9, 2.75, 1.6, 's', M); b('tissage', 'Le tissage suspendu', 43.1, 13.75, 2.9, 1.3, 's', M)
rang('bas ouest', M, 'Fuseau@45.4 ; Bourse@47.25'); rang('bas est', M, 'Croûton@52.9 ; Rabot@54.72 ; Caillou@56.54 ; Gravier@58.36'); b('maison', 'Maison Martelot', 57.3, 11.75, MAXI, .9, 'e', M); b('maison', 'Maison Lépierre', 59.75, 13.4, MAXI, .9, 'o', M); b('maison', 'Maison Bêlant', 37.6, 18.2, MAXI, .9, 'e', M); rang('chemin des Bergers', M, 'Toison@37.62 ; Houlette@35.76'); b('maison', 'Maison Bergerette', 35, 19.45, MAXI, .9, 's', M); b('maison', 'Maison à vendre (faubourg)', 40.6, 20.75, MAXI, .9, 'n', M)
b('bergerie', "La bergerie de l'ouest", 32.7, 15.36, 2.4, 1.2, 's', M); rang('la combe', M, 'La bergerie de la combe@32.6', 'bergerie', 2.4, 1.2)
b('halle', 'La halle de la guilde', 54.2, 55, 4.4, 2.8, 's', G); rang('anneau', G, 'Le Poney Fringant@56.28', 'auberge', 3.15, 2.5, bas=True)      # la grande auberge : elle loge les douze marchands de la guilde (R, 28/12)
rang('anneau', G, 'Colporte@50.95 ; Bonmarché@52.9', bas=True)
b('escorte', 'La maison des escortes', 57.53, 55.6, 2, 1.1, 's', G)
b('navire', 'Le palais, un galion royal', 20.6, 62.5, 7.4, 2.7, 's', Q); b('navire', 'Taverne « Le Gosier salé »', 29.9, 58.7, 4.2, 1.7, 's', Q); b('navire', 'La capitainerie, un ponton-prison', 25.5, 58.6, 4, 1.9, 's', Q); b('navire', 'Le grand bateau des Filet', 20.9, 68.9, 3, 1.6, 's', Q); b('navire', "L'herboristerie, un jardin flottant", 30.3, 68.9, 4.2, 1.7, 's', Q); b('navire', 'La forge du quai (à décider)', 25.6, 69, 4, 1.5, 's', Q)
rang('rue des filets', Q, 'Serpolet@21.95 ; Écaille@23.8 ; Racine@26.2 ; Goémon@28.05 ; vide@29.9'); rang('rue des mineurs', Q, 'Rouille@33.65 ; Pioche@35.5'); rang('rue des mineurs', Q, 'Enclume@35.4', bas=True); b('maison', 'Maison Martel', 35.1, 56.9, MAXI, .9, 'o', Q); rang('chemin des fosses', Q, 'Comptoir@37.4 ; à vendre (port)@39.25'); b('maison', 'Maison Grisou', 41.85, 62.6, MAXI, .9, 'o', Q)
b('maison', 'Maison Filet', 35.98, 60.72, MAXI, .9, 's', Q); b('maison', 'Maison Filon', 37.28, 64.85, MAXI, .9, 'o', Q); b('maison', 'Maison Bigorneau', 34.6, 70.3, MAXI, .9, 'o', Q); b('maison', 'Maison Marée', 34.6, 68.85, MAXI, .9, 'o', Q)
b('navire', 'Le bateau de la cheffe', 40.25, 38.75, 2.7, .6, 's', 'lac'); b('tente', 'Tente de Gaston', 40, 40.15, .9, .8, 's', 'lac'); b('tente', 'Tente de Rosalie', 41.75, 40.95, .9, .8, 'o', 'lac')
b('grotte', 'La grotte du chef', 58.5, 29.7, 2, 1.2, 's', 'dun'); b('grotte', 'La grotte de Frida', 60.6, 29.8, 1.2, .9, 's', 'dun'); b('grotte', 'La grande caverne', 65.1, 32, 1.9, 1.2, 's', 'dun')
for n, x, y in (('La cabane du chef', 54.65, 74.5), ('Cabane de Mordrec', 57.7, 75.2), ('Cabane de Bertrade', 57.3, 77.8), ('Cabane de Fulk', 53.1, 77.6), ("Cabane d'Odilon", 51.7, 74.95)): b('perchee', n, x, y, 1.1, .9, 's', 'foret')
rang('hameau', P, 'à vendre (la mare)@96.65'); rang('route du Sud', P, 'à vendre (la prairie)@82.9 ; à vendre (le ruisseau)@81')
rang('rue haute', Q, 'à vendre (rue haute)@22.8 ; à vendre (rue haute, 2)@25.6 ; à vendre (rue haute, 3)@28.4'); rang('haut hameau', M, 'à vendre (haut hameau)@37.7 ; à vendre (haut hameau, 2)@33'); b('maison', 'Maison à vendre (les gorges)', 67.4, 19.45, MAXI, .9, 'n', M)
b('ruine', 'La chapelle effondrée', 64, 37.25, 1.9, 1.3, 's', None); [b('ruine', f'Une ruine ({k+1})', x, y, 1.2, .9, d, None) for k, (x, y, d) in enumerate(((61.85, 37.95, 's'), (67.3, 41.6, 'o'), (62.3, 44.8, 'n'), (64.5, 44.9, 'n')))]; b('ruine', 'Une ruine (5)', 64.62, 40.85, .7, .45, 's', None); b('ruine', 'La tour du hameau abandonné', 96.03, 31.3, .8, .5, 's', None); [b('ruine', f'Une maison du hameau abandonné ({k+1})', x, y, .9, .6, d, None) for k, (x, y, d) in enumerate(((94.15, 30.9, 's'), (92.46, 32, 's'), (95.15, 32.9, 'n')))]      # une idée pour le bois : le village abandonné (le repère de l'utilisateur), autour d'un arbre géant
b('maison', 'Maison à vendre (guilde, 2)', 50.5, 58.8, MAXI, .9, 'n', G); b('maison', 'Maison à vendre (guilde)', 50.5, 56.1, MAXI, .9, 's', G)
TOURS = [('guet', 'la tour du nord', 37.1, 52.7), ('guet', "la tour de l'est", 38.6, 57), ('guet', 'la tour du marais', 39.2, 64.45), ('guet', "la tour de l'alpage", 30, 17.4), ('phare', 'le phare du nord', 12.8, 62.6), ('phare', 'le phare du sud', 31.6, 78.4), ('geant', "l'arbre géant du village abandonné", 63.5, 41.8)]
CAP = {'n': (0, -1), 's': (0, 1), 'e': (1, 0), 'o': (-1, 0)}      # vers où regarde la proue
def amarrees():
    """les barques, à couple le long des petits pontons, la proue vers le large : (x, y, sens) ; du décor pour l'instant"""
    L = []; d = .22+.19
    for x, y, cote, sens in ((27.4, 61.02, -1, 's'), (30.4, 71.45, -1, 's'), (27, 71.65, 1, 's'), (23.6, 71.65, -1, 's'), (20.2, 71.45, 1, 's'), (30.92, 62.5, -1, 'n'), (30.92, 66.6, -1, 's'), (31.8, 42.4, 1, 'n')): L.append((round(x+cote*d, 2), y, sens))
    return L
BARQUES = amarrees()+[(round(32.5+x/160, 2), round(34.8+y/160, 2), k) for x, y, k in ((524, 1060, 's'), (920, 1080, 's'), (826, 690, 'n'), (120, 740, 's'))]      # celles du camp du lac
PASSERELLES = [('La cabane du chef', 'Cabane de Mordrec'), ('La cabane du chef', "Cabane d'Odilon"), ("Cabane d'Odilon", 'Cabane de Fulk'), ('Cabane de Mordrec', 'Cabane de Bertrade'), ('Cabane de Fulk', 'Cabane de Bertrade')]      # des ponts de corde d'arbre en arbre
# les embuscades (deux chemins par trajet : le chef de bande choisit où il attend) : la route, le lieu, sa nature. Autour, par règle (postes) : un guet de chaque côté de la route, un dans chaque sens, et un sentier de l'un à l'autre qui passe par les deux cachettes et coupe la route
# Les embuscades (R, 27/12) : entre deux royaumes, deux chemins. Chaque bande a DEUX guets, un à chaque bout, là où les chemins se séparent : on y voit
# lequel prennent les marchands. Du camp, on y va par l'intérieur, sans prendre la route ; tout le monde peut y grimper.
# (nom, le camp, où est le feu, la route, le détour, les deux fourches, les deux guets (nature, nom, x, y), la fenêtre de la planche)
TRAJETS = [
 ('Du port aux montagnes', 'la bande du lac', (43, 38.9), 'route des Lacs', 'détour ouest', [(31, 26.8), (30.3, 47.9)], [('foret', 'le sapin de guet du nord', 33.9, 28), ('foret', 'le grand sapin de guet', 33.2, 46.2)], (15, 21, 47, 51)),
 ('Des montagnes aux plaines', 'la bande de Dun', (61.8, 31.3), 'route Victoire', 'détour est', [(64.6, 21.2), (71, 32.4)], [('roche', 'le guet de la corniche', 64, 22.6), ('roche', 'le guet du rocher', 68.7, 32.6)], (52, 13, 84, 38.5)),
 ('Du port aux plaines', 'la bande de la forêt', (55.2, 76), 'route du Sud', 'détour sud', [(41.9, 68.2), (76.4, 68.3)], [('noire', "l'arbre noir de guet", 41.2, 71.9), ('noire', "l'arbre noir de l'est", 73.4, 70.5)], (24.4, 64, 88.8, 86.5))]
EMB = [('route des Lacs', 27.4, 44.4, 'foret'), ('route des Lacs', 28.05, 32.9, 'roche'), ('détour ouest', 19.9, 35, 'eau'), ('détour ouest', 24.2, 27.1, 'foret'), ('route Victoire', 69, 29.9, 'roche'), ('route Victoire', 67.6, 22.6, 'roche'), ('détour est', 73.6, 31.1, 'corde'), ('détour est', 75.6, 24.6, 'greve'), ('route du Sud', 47.6, 70.4, 'noire'), ('route du Sud', 68.6, 69, 'pre'), ('détour sud', 50.6, 82.2, 'noire'), ('détour sud', 63.8, 80.5, 'noire')]
ENERVE = (42, 52)      # l'antre énervé, à l'est du port : plus grand, il rougeoie
EMBUSCADES = [(x, y) for _, x, y, _ in EMB]; POSTES = []; PISTES = []      # PISTES : (la bande, où elle va, le chemin suivi, combien de fois il traverse une route)
# LES PLACES DESSINÉES (R, 28/12 : « essaie d'améliorer la place du marché au lieu d'être juste une route tier 3 classique ») : leur cœur, leur royaume (`place.py` en dessine le sol), et leurs douze étals, trois par camp,
# jamais deux du même camp côte à côte (« pas toutes les étales plaines au même endroit »). sens : 0 de face, 1 vers le sud-est, -1 vers le sud-ouest ; x, y : le pied, en pixels depuis le cœur ; puis ce qui meuble la place
COEURS = {
    # la place forte des plaines (R : « Faut faire une vraie cours du Roi ») : la cour du roi derrière la porte, le grand escalier, la cour d'honneur entre les ailes du château, un jardin à gauche, le potager à droite ; en bas, la caserne et son terrain
    "la cour d'honneur": (105.75, 59.21, 'honneur', [], [('chateau', 0, -132), ('ailes', 0, -42), ('parterre', -112, -104), ('parterre', 112, -104), ('reverbere_g', -88, 46), ('reverbere', 88, 46), ('parterre', -384, -34), ('parterre', 384, -34), ('chene', -190, -470), ('chene2', 196, -500), ('chene3', -330, -404), ('buisson', -440, -390), ('buisson', -262, -372), ('chene', 356, -412), ('buisson', 446, -372), ('buisson', 272, -390)]),
    "l'allée d'honneur": (105.75, 59.21, 'honneur', [], [('chene', -985, -440), ('buisson', -868, -452), ('chene2', -878, -330), ('buisson', -992, -330), ('chene3', -980, -210), ('buisson', -872, -218), ('banc', -927, -96)]),      # le bosquet du roi, entre le jardin et la muraille
    'le jardin du roi': (101.655, 57.375, 'jardin', [], [('bronze', 0, 16), *((n, s*59, y) for s in (-1, 1) for n, y in (('arbre_roi', -100), ('parterre2', -46), ('arbre_roi', 122), ('parterre2', 170))), ('mat_roi', -36, 194), ('mat_roi', 36, 194), ('banc', 0, -200)]),
    'le potager du roi': (109.845, 57.375, 'jardin', [], [('puits_roi', 0, 18), ('haut_mat', -88, 194), ('haut_mat', 88, 194), ('banc', 0, -200), *(('fruitier', s*58, y) for s in (-1, 1) for y in (-126, -42, 100, 184))]),
    'la cour du roi': (105.75, 66.2, 'roi', [], [('tresor', 0, -288), ('arbre', -330, -118), ('arbre', 330, -118), ('chene', -790, 156), ('parterre', -655, 160), ('chene3', -520, 156), ('parterre', -385, 160), ('chene', -250, 156), ('parterre', 255, 160), ('chene', 390, 156), ('chene3', 525, 156), ('parterre', 660, 160), ('reverbere_g', -150, -150), ('reverbere', 150, -150), ('reverbere_g', -100, 190), ('reverbere', 100, 190), ('reverbere_g', -672, -110), ('reverbere', 584, -110), ('caisses', 546, -440), ('charrette', 548, -520), ('chene2', -590, -760), ('chene', -400, -640), ('buisson', -500, -850), ('buisson', -640, -600), ('chene3', 520, -760), ('chene', 380, -650), ('buisson', 420, -850), ('buisson', 536, -640)]),
    'la rue des gardes': (105.75, 68.25, 'allee', [], [('cachot', -552, 294), ('dortoir', 456, 477), ('puits', -262, 40), ('chene2', 226, 60), ('chene', 716, 120), ('buisson', -420, -20), ('buisson', -560, 10), ('buisson', 330, 4), ('buisson', 676, 10), ('buisson', 742, 250), ('bois', 752, 372), ('tonneau', 700, 440)]),
    'le devant des gardes': (105.51, 71.6, 'allee', [], []),
    "l'entrée du roi": (99.45, 61.73, 'entree', [], []), 'le pas de la porte': (99.05, 62.26, 'pas', [], []),
    'la terrasse du chêne': (93.55, 57.47, 'terrasse', [], [('taverne', 0, 0), ('bois', 272, -36), ('buisson', 300, -190), ('buisson', -262, -170), ('reverbere_g', -290, 36), ('reverbere', 238, 40)]),      # la taverne est hors de la place forte, au-dessus du marché ; on y entre par le chêne creux (l'idée est de Claude)
    "le terrain d'exercice": (105.75, 70.05, 'sable', [], [('tribune', -121, -150), ('armes', 121, -150), ('homme', -122, 0), ('homme2', -122, 82), ('butte', 123, -34), ('cible1', 104, -10), ('cible2', 142, -10), ('banc', 120, 150), ('banc', -120, 150)]),
    # la guilde : seulement ses marchands à elle (R, 28/12 : « les marchands des royaumes n'ont pas le droit d'aller à la guilde »), quatre comptoirs en dur (« peut-être qu'on passe à 4 étals pour les marchands de guilde »), la balance au milieu
    'la place de la guilde': (54.2, 58.25, 'guilde', [('hors', 0, -265, -112), ('hors', 0, 265, -112), ('hors', 0, -265, 160), ('hors', 0, 265, 160)], [('fontaine', 0, 44), ('reverbere_g', -112, -168), ('reverbere', 112, -168), ('arbre', -124, 218), ('arbre', 124, 218), ('sacs', -160, -98), ('caisses', 162, -98), ('tableau', -268, 2), ('charrette', 270, 4)]),
    'le seuil du trône': (50, 6.7, 'seuil', [], [('brasier', -146, -12), ('brasier', 146, -12)]),
    "l'île du trésor": (49.9, 13.325, 'ile_m', [], __import__('ile_tresor').MEUBLES),      # le trésor des montagnes : une cathédrale sur une île, entre le château et le marché ; un seul pont, fait pour s'y battre (R, 30/12)
    "l'esplanade du trône": (50, 9.2, 'trone', [], [('chateau', 0, -480), ('ours', -232, -52), ('ours', 232, -52), ('brasier', -150, 76), ('brasier', 150, 76), ('arbre', -300, -44), ('arbre', 300, -44), ('mat', -170, -74), ('mat', 170, -74)]),
    'la place des plaines': (93, 60.975, 'plaines', [('plaines', 0, -140, -330), ('montagnes', 0, 20, -330), ('port', 0, 180, -330), ('hors', -1, 358, -138), ('plaines', -1, 358, 52), ('montagnes', -1, 358, 242), ('port', 1, -358, 144), ('hors', 1, -358, 340), ('montagnes', 0, -85, 236), ('hors', 0, 85, 236), ('plaines', 0, -85, 412), ('port', 0, 85, 412)],
    [('fontaine', 0, 38), ('fanions', 0, -100), ('reverbere_g', -178, -100), ('reverbere', 178, -100), ('reverbere_g', -262, -398), ('reverbere', -394, 6), ('reverbere_g', -178, 458), ('mat', 180, 456), ('mat', 338, 456), ('arbre', -356, -246), ('arbre', 340, -352), ('arbre', 387, 358), ('charrette', -318, -176), ('paille', -262, -140), ('lin', -376, -150), ('caisses', -338, 436), ('bois', -46, -204), ('charrette', 62, -190), ('caisses', 168, -200), ('grumes', 262, 392), ('farine', 284, -318)]),
    'la place du port': (33.45, 64.4, 'port', [('montagnes', 0, -205, -330), ('hors', 0, -35, -330), ('plaines', 0, 335, -330), ('plaines', 1, -358, -138), ('port', 1, -358, 290), ('hors', 1, -358, 474), ('montagnes', -1, 358, 95), ('port', -1, 358, 283), ('port', 0, -85, 262), ('montagnes', 0, 85, 262), ('hors', 0, -85, 440), ('plaines', 0, 85, 440)], [('fontaine', 0, 42), ('fanions', 0, -118), ('reverbere_g', -178, -118), ('reverbere', 178, -118), ('reverbere', 58, -420), ('reverbere_g', 404, 356), ('mat', -412, -92), ('mat', -412, 104), ('filet', -364, -398), ('poisson', -344, -322), ('sechoir', -200, 84), ('prises', -188, 126), ('ferraille', 60, -214), ('ail', 276, -224), ('lin', 318, 434), ('ancre', 404, -246), ('arbre', 214, -306), ('arbre', 236, 470)]),      # à cheval sur le quai : la moitié sur l'eau
    "le marché des montagnes, à l'est du pont": (53.27, 16.675, 'montagnes', [('port', 1, -281, -32), ('montagnes', 0, 215, -161), ('hors', 0, 381, -161), ('plaines', 0, 215, 15), ('port', 0, 381, 15), ('montagnes', -1, 627, -2)], [('fontaine', 0, 44), ('reverbere', -104, -172), ('reverbere', 470, -166), ('mat', 648, 214), ('arbre', 76, 222), ('arbre', 498, 222), ('viande', 214, 212), ('pierres', 318, 222), ('caisses', -188, 196), ('laines', 108, -124)]), "le marché des montagnes, à l'ouest du pont": (46.73, 16.675, 'montagnes', [('plaines', -1, 281, -32), ('hors', 0, -215, -161), ('montagnes', 0, -381, -161), ('port', 0, -215, 15), ('plaines', 0, -381, 15), ('hors', 1, -627, -2)], [('fontaine', 0, 44), ('reverbere_g', 104, -172), ('reverbere_g', -470, -166), ('arbre', -76, 222), ('arbre', -498, 222), ('chariot', -330, 224), ('caisses', -188, 196), ('laines', -108, -124), ('viande', 64, 212), ('pierres2', 160, 218)])}      # le grand pont des cascades est leur milieu, dans l'axe du trône
OBJETS = [('puits', 104.11, 68.5), ('puits', 65.2, 42.2), ('feu', 43.2, 38.7), ('feu', 61.8, 31.6), ('feu', 55.2, 76.4), ('epave', 94.6, 35.4), ('epave', 88.2, 74.8), ('epave', 76.05, 22.9), ('jardin', 101.66, 57.38), ('exercice', 105.75, 70.05),
          ('antre', 65.9, 35.8), ('antre', 30.4, 9.4), ('antre', 24.2, 17.8), ('antre', 69.7, 19.9), ('antre', 79, 30.6), ('antre', 71, 21.4), ('antre', 42, 52), ('antre', 37.6, 78.6), ('antre', 43.6, 80.8), ('antre', 62, 75.2)]
# ------------------------------------------------------------------ ce qui se récolte : (nom, combien au moins, où, écart entre deux places)
ZONES_ = {'noire_ouest': [P_('44.2,72.8 49,72.6 49.6,76.2 47,77.2 44.4,76.6'), P_('38.2,74.6 41,73.6 42.4,76 41,78.2 38.6,77.2'), P_('44.6,78.2 48.4,78 49.6,80.2 46.4,81 44.2,80.2')], 'noire_est': [P_('59.6,73 64,72.4 66.8,73.4 65.4,75.4 61.4,76'), P_('59.4,78.4 63,77.4 64.8,78.6 62.4,80.6 59,80.6')]}
SPOTS = [('pierre', 30, [CARRIERE], .8), ('mouton', 30, PRES, 1.62), ('mouton', 10, [PATURE], 1.6), ('ail', 30, ZONES_['noire_ouest'], .7), ('lin', 20, ZONES_['noire_est'], .68), ('chene', 30, [FORETS[2][2]], 1.5), ('ble', 40, CHAMPS, .85), ('fer', 24, [MARAIS], .85)]

# ------------------------------------------------------------------ les arbres plantés exprès : ce qui cache le petit pont des bandits, (on n'en coupe pas : du décor)
PLANTES = [(x, y, 'nord') for x, y in ((45.7, 39.15), (45.75, 40.75), (47.95, 39.1), (47.7, 40.55), (45.2, 40.3), (48.4, 39.5))]
BRUIT = {}
def glisse(m, dy, dx=0):      # déplace un masque vers le bas (dy, ou vers le haut) et de côté (dx), sans faire le tour
    o = np.zeros_like(m); h, w = m.shape
    if abs(dy) < h and abs(dx) < w: o[max(dy, 0):h+min(dy, 0), max(dx, 0):w+min(dx, 0)] = m[max(-dy, 0):h-max(dy, 0), max(-dx, 0):w-max(dx, 0)]
    return o
# ------------------------------------------------------------------ LES AIMANTS (R, 27/12 : « fixer la forme des ponts, et faire venir les routes dessus ») : ce qui est difficile à dessiner (un pont, un escalier, une pente,
# une cascade) n'existe que droit, vu de face ou de côté. C'est la route, la rivière et le bord de la falaise qui se redressent pour y arriver.
def redresse(p, c, u, l, g, ferme=False):
    """la ligne p passe tout droit par c, dans le sens u, sur l de chaque côté ; elle a g de plus pour tourner"""
    D = echantillon(lisse(p, ferme)+([lisse(p, ferme)[0]] if ferme else []), .04); S = [0.]
    for a, b_ in zip(D, D[1:]): S.append(S[-1]+math.dist(a, b_))
    k = min(range(len(D)), key=lambda i: math.dist(D[i], c)); s0, fin = S[k], S[-1]; a, b_ = D[max(0, k-8)], D[min(len(D)-1, k+8)]; ux, uy = u if (b_[0]-a[0])*u[0]+(b_[1]-a[1])*u[1] >= 0 else (-u[0], -u[1]); pt = lambda t: (round(c[0]+ux*t, 3), round(c[1]+uy*t, 3)); r2 = lambda a: (round(float(a[0]), 3), round(float(a[1]), 3))
    if ferme and all(abs((q[0]-c[0])*uy-(q[1]-c[1])*ux) < .04 for i, q in enumerate(D) if abs((S[i]-s0+fin/2) % fin-fin/2) < l*.8): return p      # déjà droit : on n'y touche pas, ses coins restent nets
    pas = [i for i in range(0, len(D), 3 if ferme else 11)]; pas = pas+[len(D)-1] if not ferme and pas[-1] != len(D)-1 else pas      # partout ailleurs, la ligne ne bouge pas d'un cheveu
    if ferme: rel = sorted(((S[i]-s0+fin/2) % fin-fin/2, r2(D[i])) for i in pas if abs((S[i]-s0+fin/2) % fin-fin/2) > l+g); return [a for t, a in rel if t < 0]+[pt(l*k_) for k_ in (-1, -.5, 0, .5, 1)]+[a for t, a in rel if t > 0]
    av, ap = s0, fin-s0; l0, l1 = (l if av > l+.25 else av*.7), (l if ap > l+.25 else ap*.7); A = [r2(D[i]) for i in pas if S[i] < s0-l0-g] or ([p[0]] if av > .3 else []); Z = [r2(D[i]) for i in pas if S[i] > s0+l1+g] or ([p[-1]] if ap > .3 else [])
    return A+([pt(-l0), pt(-l0/2)] if l0 > .1 else [])+[pt(0)]+([pt(l1/2), pt(l1)] if l1 > .1 else [])+Z
def cote_(a): return 's' if 40 <= a <= 140 else 'n' if -140 <= a <= -40 else 'e' if abs(a) < 40 else 'o'
SENS = {'s': (0, 1), 'n': (0, -1), 'e': (1, 0), 'o': (-1, 0)}; CHUTES = []      # (x, y, demi-largeur, l'étage) : une cascade tombe toujours vers le sud
def bord_(nom, c, u, l, g):
    """le bord de l'étage passe droit par c"""
    for i, (nm, n, h, mat, mer, p) in enumerate(ETAGES):
        if nm == nom and mat != 'taille': ETAGES[i] = (nm, n, h, mat, mer, redresse(p, c, u, l, g, True))
def ouvertures():
    """chaque porte : son milieu, le sens où l'on passe, la demi-largeur entre les deux pieds de l'arche (un peu d'air de chaque côté)"""
    o = []
    for _, p, g, _ in MURS:
        for q in g: b = pan_biais(p, q); s_ = 0 if not b else (1 if (b[1][0]-b[0][0])*(b[1][1]-b[0][1]) > 0 else -1); o.append((*q, (.894, -.447*s_), .455) if b else (*q, (0, 1), .535))
    return o
def aimante_portes():
    """la route arrive droit dans la porte"""
    for x, y, u, h in ouvertures():
        for i, (n, nm, p) in enumerate(R):
            if min(math.dist((x, y), a) for a in echantillon(lisse(p), .1)) < .3: R[i] = (n, nm, redresse(p, (x, y), u, .5, .3+DEMI[n]*.7))
COURBES = 'le pont de la reine', 'le pont du roi'      # la route part en courbe dès la dernière pile (R, 28/12 : « le chemin est trop en angle droit »)
def aimante():
    for x, y, l, w, k, nom in PONTS:
        u = BIAIS if k == 't' else (1, 0) if k == 'h' else (0, 1)
        for i, (n, nm, p) in enumerate(R):
            if min(math.dist((x, y), a) for a in echantillon(lisse(p), .1)) < .3: R[i] = (n, nm, redresse(p, (x, y), u, l/2+(.06 if nom in COURBES else .42), .05 if nom in COURBES else .3+DEMI[n]*.7))
        for nm, (l_, p) in list(RIV.items()):
            if k != 't' and min(math.dist((x, y), a) for a in echantillon(lisse(p), .1)) < 1: q = min(echantillon(lisse(p), .05), key=lambda a: math.dist(a, (x, y))); RIV[nm] = (l_, redresse(p, (x, y), (u[1], u[0]), w/2+.4, .7))
        for i, p in enumerate(RUISSEAUX):
            if nom in PETITS and min(math.dist((x, y), a) for a in echantillon(lisse(p), .1)) < .5: RUISSEAUX[i] = redresse(p, (x, y), (u[1], u[0]), w/2+.3, .6)
    e = [(nom, h, echantillon(lisse(p, True)+[lisse(p, True)[0]], .08)) for nom, n, h, mat, mer, p in ETAGES if mat != 'taille']; CHUTES.clear()
    eaux = [('riv', k, v[1], v[0]/2) for k, v in RIV.items()]+[('ru', k, p, .2) for k, p in enumerate(RUISSEAUX)]
    for sorte, k, p, d in eaux:
        L = echantillon(lisse(p), .06)
        for nom, h, B_ in e:
            dedans = [_dans(a, B_) for a in L]
            for i in range(len(L)-1):
                if dedans[i] == dedans[i+1] or not 1 < i < len(L)-3 or fondu(nom, L[i][0]) < .2: continue
                haut_bas = 1 if dedans[i] == (h > 0) else -1; c = (round(L[i][0], 2), round(L[i][1], 2)); a = math.degrees(math.atan2((L[i+2][1]-L[i-1][1])*haut_bas, (L[i+2][0]-L[i-1][0])*haut_bas)); CHUTES.append((*c, d, nom, round(a), sorte))
                if cote_(a) == 's': bord_(nom, c, (1, 0), d+.6, .5); q = redresse(L[::9]+L[-1:], c, (0, 1), abs(h)+.35, .5); eau_met(sorte, k, q); L = echantillon(lisse(q), .06); break
CARRE = {e[0]: e[5] for e in ETAGES if e[0] in ('le rocher de la guilde', 'les hauts de la carrière', 'la butte du village abandonné', 'la butte du hameau', 'la corniche des grottes', 'le Pays de Dun', 'le gradin de la carrière', 'le haut gradin', 'la paroi du fond', 'le trou de la carrière')}      # tracé droit à la main ; la rivière le borde, elle ne passe pas dessus
LITS = {}
def ecueils_(x, y, k):      # un rocher et ses petits, jamais en ligne : quatre façons de se grouper
    return [(round(x+a, 2), round(y+b_, 2), s_, k*3+i) for i, (a, b_, s_) in enumerate((((0, 0, 'grand'), (.72, .3, 'petit'), (-.62, .42, 'plat')), ((0, 0, 'dent'), (-.5, .26, 'moyen'), (.62, -.2, 'petit')), ((0, 0, 'moyen'), (.6, .3, 'plat')), ((0, 0, 'plat'), (-.55, -.22, 'dent'), (.52, .24, 'petit')))[k % 4])]
ECUEILS = [q for k, (x, y) in enumerate(P_('10.95,61.15 15,57.9 11.2,58.4 11.3,63.55 27.5,80.3 29.6,82.5 14.9,44.6 15.4,35.2 16.6,27.4 18.6,20.4 21.4,13.4 26.6,5.4 38.4,1.6 50.6,-3.9 79.2,7.4 78.6,14.6 80.9,24.2 84.4,33.4 97.9,33.1 98.6,38.2 101.2,43.6 98.2,78.2 94.6,76.2 89.7,80.8 75.2,79.2 71.8,82.4 61.6,85.7 48,86.2 37.6,84.6')) for q in ecueils_(x, y, (k*3+k//4) % 4)]      # au large des caps et des falaises, devant la digue ; jamais devant les bateaux ni les pontons (R, 28/12)
EBOULIS = [(33.3, 82.18, 0, 'geant'), (94.4, 67.5, 1, 'haut'), (17.3, 53.52, 2, 'moyen')]      # un très gros rocher de mer, seulement là où une falaise s'écrase sur un endroit plat (x, y, forme, sorte ; R, 28/12) ; au bout du quai du port, un petit suffit. Une falaise posée sur le sable de toute sa hauteur n'en a pas besoin
NATUREL = ('le bas de la forêt noire', 'les fosses du marais')      # du sable, une marche basse : leur bord reste une courbe
def hauteur(h, mat): return h/2 if mat in ('taille', 'sable') else (1 if h > 0 else -1)*(.2 if abs(h) < .6 else .5 if abs(h) < 1.35 else 1)      # une marche, une falaise, deux falaises : la même partout
ETAGES[:] = [(nom, n, hauteur(h, mat), mat, mer, p) for nom, n, h, mat, mer, p in ETAGES]
def cote_nat(L, dur, g=71):
    """la côte de terre et de sable : des anses et des pointes, comme la rive d'un lac (R, 28/12 : « trop brute, pas assez naturelle ») ; elle ne bouge ni devant la roche, ni là où quelque chose la touche : une route, un ponton, un bâtiment, un mur, une rivière"""
    n = len(L); r = random.Random(g); A = np.array(L); F = [a for q in QUAIS for a in echantillon([(q[0], q[1]), (q[2], q[3])], .4)]+[a for _, _, q in R for a in echantillon(lisse(q), .4)]+[a for _, p, _, _ in MURS for a in echantillon(p, .4)]+echantillon(MOLE, .4)+echantillon(ILOT+ILOT[:1], .4)+[a for l, q in RIV.values() for a in echantillon(lisse(q), .4)]+[(b_['x']+i*b_['w']/2, b_['y']+j*b_['h']/2) for b_ in B for i in (-1, 0, 1) for j in (-1, 0, 1)]+[(x, y) for _, _, x, y in TOURS]+[a for a, k in zip(L[::4], dur[::4]) if k]
    F = np.array(F); d = np.concatenate([np.sqrt(((A[i:i+200, None]-F[None])**2).sum(-1)).min(1) for i in range(0, n, 200)]); k = np.clip((d-1.1)/1.6, 0, 1); i = np.arange(n); e = sum(m*np.sin(2*math.pi*max(2, round(n*.05/l))*i/n+r.uniform(0, 6.28)) for l, m in ((11, .34), (6.3, .32), (3.7, .22), (2.2, .12), (1.2, .05)))*k
    T = np.roll(A, -8, 0)-np.roll(A, 8, 0); T /= np.maximum(1e-6, np.hypot(*T.T))[:, None]; return [tuple(q) for q in (A+np.stack([T[:, 1], -T[:, 0]], 1)*e[:, None]).tolist()]
def rive_nat(p, g):
    """la rive d'un lac (R, 28/12 : « ronds et naturels ») : de grandes anses, des pointes, puis de petites. Là où un chemin, un ponton, une rivière l'approchent, elle reste où elle est"""
    L = echantillon(lisse(p, True)+[lisse(p, True)[0]], .1)[:-1]; n = len(L); r = random.Random(g); fixe = [a for q in QUAIS for a in echantillon([(q[0], q[1]), (q[2], q[3])], .5)]+[a for _, _, q in R for a in echantillon(lisse(q), .4) if min(math.dist(a, b) for b in L[::6]) < 2.2]+[a for _, q in RIV.values() for a in echantillon(lisse(q), .4) if min(math.dist(a, b) for b in L[::6]) < 2.2]
    O = [(max(2, round(n*.1/l)), a, r.uniform(0, 6.28)) for l, a in ((7.5, .3), (5.2, .34), (3.3, .22), (2.1, .12), (1.1, .05))]; out = []
    for i, (x, y) in enumerate(L):
        (a, b), (c, d) = L[i-4], L[(i+4) % n]; l = math.hypot(c-a, d-b) or 1; k = min(1, max(0, (min([math.dist((x, y), q) for q in fixe]+[9])-1)/1.6)); e = sum(m*math.sin(2*math.pi*h*i/n+f) for h, m, f in O)*k; out.append((x+(d-b)/l*e, y-(c-a)/l*e))
    return out[::2]
LIT_MAIN = {'le bras de la guilde': [(66.4, 44.7), (66.4, 47.2), (62.55, 49), (62.55, 59.85), (60.62, 60.815), (60.62, 67.6)]}      # tracé à la main : il longe la muraille de la guilde ; il tourne au pied de la falaise, une hauteur plus bas que le bord du rocher (R, 28/12)
COTE_MAIN = [[(33.2, 81.35), (32.55, 81.35), (31.55, 80.75), (31.55, 80.3), (30.95, 80.3), (30.2, 80.75), (29.75, 80.75), (29.75, 79.95), (29, 79.5), (29, 78.3), (29.5, 78), (29.5, 77.55)],
             [(95.79, 62.5), (96.3, 62.75), (98.2, 63.7), (98.2, 65.26), (96.1, 66.31), (94.3, 66.31)]]      # près de la plage d'arrivée : la falaise reste haute et presque de face jusqu'au gros rocher, qui cache sa fin (R, 28/12) ; avant, le cap du phare, tracé à la main : une avancée, une crique, jamais un seul grand trait (R, 28/12)
JONCTIONS = []      # là où la côte passe de la roche à la terre ou au sable
SUR_RIVE = ('le rocher de la guilde', 'les hauts de la carrière')      # la rivière les longe : elle ne passe pas dessus ; ailleurs, elle en tombe
def droits():
    """la rivière, la côte de roche et les falaises : des bouts droits et des crans (`crans.py`). Un lac, une mare, un marais restent ronds (R, 28/12) : leur rive est à fleur d'eau, elle n'a rien à montrer de côté"""
    from crans import crans, serre, biais, d_un_trait
    LITS.clear()
    for nm, (l_, p) in list(RIV.items()):
        if 'cascade' in nm: x = p[0][0]; LITS[nm] = K = [(x, p[0][1]), (x, 14.2), (50, 15.7)]; RIV[nm] = (l_, serre(K, 0)); continue      # les deux bras du trône : tout droit, puis la diagonale
        if nm in LIT_MAIN: LITS[nm] = K = LIT_MAIN[nm]; RIV[nm] = (l_, serre(K, 0)); continue
        f = [(x, y, 'x' if k in 'hp' else 'y') for x, y, _, _, k, _ in PONTS if k in 'hpv' and min(math.dist((x, y), a) for a in echantillon(lisse(p), .1)) < .6]; K = d_un_trait(biais(crans(echantillon(lisse(p), .05), .45, 1.2, 1.1, fixes=f), 1.8)); LITS[nm] = K; RIV[nm] = (l_, serre(K, 0))
    K = LITS['la rivière des moulins']; y = LITS['la grande rivière']; y = max((a[1] for a, b in zip(y, y[1:]) if a[1] == b[1] and 64 < a[1] < 67), default=65.2)+(RIV['la grande rivière'][0]-RIV['la rivière des moulins'][0])/2; a = K[-3]; K[-2:] = [(round(a[0]-(a[1]-y)/((a[1]-K[-2][1])/(a[0]-K[-2][0])), 3), y), (45.6, y)]; RIV['la rivière des moulins'] = (RIV['la rivière des moulins'][0], serre(K, 0))      # au confluent, une seule rive droite : ni pointe de terre, ni cran
    dur = [lisse(q[5], True) for q in ETAGES if q[4] and q[2] > 0]
    def tour(p): return serre(biais(crans(echantillon(lisse(p, True)+[lisse(p, True)[0]], .05)[:-1], tol=.3, ferme=True), ferme=True), 0, .11, ferme=True)
    for i_, k in enumerate([q for q in LACS if 'cathédrale' not in q]): LACS[k] = rive_nat(LACS[k], 40+i_)      # celui de la cathédrale est tracé à la main : les barques passent tout autour
    ILOT[:] = serre(biais(ILOT, .16, ferme=True), 0, .11, ferme=True); L = echantillon(lisse(COTE, True)+[lisse(COTE, True)[0]], .05)[:-1]; d = [any(_dans(a, q) for q in dur) for a in L]; L = cote_nat(L, d); k = d.index(False); L, d = L[k:]+L[:k], d[k:]+d[:k]; out = []; i = 0; JONCTIONS[:] = [(*L[i], d[i]) for i in range(1, len(L)) if d[i] != d[i-1]]
    while i < len(L):
        j = i
        while j < len(L) and d[j] == d[i]: j += 1
        main = next((q for q in COTE_MAIN if d[i] and j-i > 20 and min(math.dist(q[2], a) for a in L[i:j]) < 1.5), None); out += serre([L[i], *main, L[j-1]], 0, .11) if main else serre(d_un_trait(biais(crans(L[i:j], tol=.3)), 1.), 0, .11) if d[i] and j-i > 20 else L[i:j:8]; i = j
    COTE[:] = out
    for i, (nom, n, h, mat, mer, p) in enumerate(ETAGES):
        if nom in CARRE: ETAGES[i] = (nom, n, h, mat, mer, serre(biais(CARRE[nom], .16, ferme=True), 0, .11, ferme=True))
def decroche(nom, K, q):
    """un escalier se monte toujours de face (R, 28/12 : on fixe la forme qui marche, le chemin vient à elle). Là où un chemin descendait de côté, le bord fait un décrochement : il avance de la largeur de l'escalier, et l'escalier descend de ce rebord vers nous ; le chemin y arrive par le haut et repart par le bas. Rend le contour, et ce qu'il faut garder droit"""
    k = cote_(math.degrees(math.atan2(q['pts'][-1][1]-q['pts'][0][1], q['pts'][-1][0]-q['pts'][0][0])))
    if k not in 'eo' or nom in SANS_DECROCHE: return K, None
    d, W, H = 1 if k == 'e' else -1, 2*q['demi']+.5, abs(q['h']); x, y = q['x'], q['y']; bord_y = round(y-H/2-.1, 2); n = len(K); N = [(abs(K[i][0]-x), i) for i in range(n) if abs(K[i][0]-K[(i+1) % n][0]) < .02 and min(K[i][1], K[(i+1) % n][1]) < y < max(K[i][1], K[(i+1) % n][1])]
    if not N or min(N)[0] > .45: return K, None
    i = min(N)[1]; j = (i+1) % n; X = K[i][0]; X2 = round(X+d*W, 2); K = list(K); haut, bas = (i, j) if K[i][1] < K[j][1] else (j, i); c = [(X2, bord_y), (X, bord_y)]; top = round(bord_y-1.35, 2)
    if K[haut][1] > top-.6: K[haut] = (X2, K[haut][1])
    else: c = [(X, top), (X2, top)]+c      # une avancée, pas tout le côté
    K[j:j] = c if haut == i else c[::-1]
    K = [a for i_, a in enumerate(K) if math.dist(a, K[i_-1]) > .02]; K = [a for i_, a in enumerate(K) if abs((a[0]-K[i_-1][0])*(K[(i_+1) % len(K)][1]-a[1])-(a[1]-K[i_-1][1])*(K[(i_+1) % len(K)][0]-a[0])) > 1e-4]
    xs = X+d*W/2; l = [(xs, bord_y-.7), (xs, bord_y-.12), (xs, bord_y+H/2), (xs, bord_y+H+.12), (xs, bord_y+H+.45)]
    for m, (cl, nm, p) in enumerate(R):
        if nm == q['nom'] and min(math.dist((x, y), z) for z in echantillon(lisse(p), .1)) < .2:
            L = echantillon(lisse(p), .1); a = min(range(len(L)), key=lambda u: math.dist(L[u], (x, y))); vers = (L[min(len(L)-1, a+3)][0]-L[max(0, a-3)][0])*d > 0; r = W/2+.75; u, v = a, a
            while u > 0 and math.dist(L[u], (x, y)) < r: u -= 1
            while v < len(L)-1 and math.dist(L[v], (x, y)) < r: v += 1
            R[m] = (cl, nm, L[:u+1:4]+(l if vers else l[::-1])+(L[v::4]+[L[-1]] if v < len(L)-1 else [])); break
    return K, (xs, bord_y, q['demi']+.2)
SANS_DECROCHE = ('le rocher de la guilde',)      # sa route sort par la porte de trois quarts
def droits_etages():
    """les hauteurs, une fois les passages en place : les mêmes trois directions ; le bord reste droit sous un escalier, une pente, une cascade"""
    from crans import crans, serre, biais, d_un_trait
    for i, (nom, n, h, mat, mer, p) in enumerate(ETAGES):
        if mat == 'taille' or nom in NATUREL or nom in CARRE or nom == 'la tête du pont': continue
        g = [(q['x'], q['y'], q['demi']+.1, 'x' if cote_(math.degrees(math.atan2(q['pts'][-1][1]-q['pts'][0][1], q['pts'][-1][0]-q['pts'][0][0]))) in 'eo' else 'y') for q in PASSAGES if nom in q['sur']]+[(c[0], c[1], c[2]+.6, 'y') for c in CHUTES if c[3] == nom]
        L = echantillon(lisse(p, True)+[lisse(p, True)[0]], .05)[:-1]; K = crans(L, tol=.3, ferme=True, fixes=[(x, y, a) for x, y, _, a in g])
        for q in [q for q in PASSAGES if nom in q['sur'] and nom == q['sur'][-1 if q['h'] > 0 and len(q['sur']) > 1 else 0]]: K, z = decroche(nom, K, q); g += [(*z, 'y')] if z else []
        K = d_un_trait(biais(K, ferme=True, garde=[q[:3] for q in g]), ferme=True); ETAGES[i] = (nom, n, h, mat, mer, serre(K, 0, .11, ferme=True))
def rentrant(p, q):
    """l'angle q rentre-t-il ? (une tour aux angles qui sortent et aux bouts, rien aux angles rentrants ; le tracé tourne dans le sens des aiguilles)"""
    ferme = p[0] == p[-1]; c = p[:-1] if ferme else p; i = c.index(q)
    if not ferme and i in (0, len(c)-1): return False
    (a, b_), (x, y), (c_, d_) = c[i-1], q, c[(i+1) % len(c)]; return (x-a)*(d_-y)-(y-b_)*(c_-x) < 0
def pan_biais(p, q):
    """la porte q est-elle sur un pan en biais (une porte de trois quarts) ? Rend ce pan"""
    return next(((a, c) for a, c in zip(p, p[1:]) if a[0] != c[0] and a[1] != c[1] and min(a[0], c[0]) < q[0] < max(a[0], c[0]) and min(a[1], c[1]) < q[1] < max(a[1], c[1])), None)
def _dans(a, P):
    """le point est-il dans le contour ?"""
    x, y = a; o = False
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        if (y0 > y) != (y1 > y) and x < (x1-x0)*(y-y0)/(y1-y0)+x0: o = not o
    return o
def eau_met(sorte, k, q):
    if sorte == 'riv': RIV[k] = (RIV[k][0], q)
    else: RUISSEAUX[k] = q
def aimante_passages():
    """chaque passage est vu de face ou de côté : son chemin arrive droit, son bord est droit"""
    passages()
    for q in list(PASSAGES):
        a, b_ = q['pts'][0], q['pts'][-1]; k = cote_(math.degrees(math.atan2(b_[1]-a[1], b_[0]-a[0]))); u = SENS[k]; c = (q['x'], q['y']); long = q['h']*(1.1 if k == 's' else .75)
        for i, (n, nm, p) in enumerate(R):
            if nm == q['nom'] and min(math.dist(c, z) for z in echantillon(lisse(p), .1)) < .15: m = (c[0]+u[0]*long/2, c[1]+u[1]*long/2); R[i] = (n, nm, redresse(p, m, u, long/2+.3, .35+DEMI[n]))
        nom = min((e for e in ETAGES if e[0] in q['sur']), key=lambda e: min(math.dist(c, z) for z in echantillon((lisse(e[5], True) if e[3] != 'taille' else e[5])+[e[5][0]], .1)))[0]; bord_(nom, c, (abs(u[1]), abs(u[0])), q['demi']+.35, .5)
    passages()
def passages():
    """là où un chemin change d'étage : un escalier pour un sentier, une pente pour le reste ; il descend du bord jusqu'au pied de la paroi"""
    e = 20; im = Image.new('L', (111*e, 90*e), 100); d = ImageDraw.Draw(im); quel = Image.new('L', im.size, 0); g = ImageDraw.Draw(quel)
    for i, (nom, n, h, mat, mer, p) in enumerate(ETAGES):
        if nom not in ('le rocher du roi', 'la tête du pont'): q = [(x*e, y*e) for x, y in (lisse(p, True) if mat != 'taille' else p)]; d.polygon(q, fill=100+n); g.polygon(q, fill=i+1)
    N, K = np.array(im).astype(int)-100, np.array(quel); at = lambda m, q: int(m[min(90*e-1, max(0, int(q[1]*e))), min(111*e-1, max(0, int(q[0]*e)))]); PASSAGES.clear()
    for cl, nom, p in R:
        L = echantillon(lisse(p), .05); v = [at(N, q) for q in L]
        for i in range(len(L)-1):
            if v[i] == v[i+1] or any(fondu(ETAGES[at(K, q)-1][0], q[0]) < .2 for q in L[i:i+2] if at(K, q)): continue
            s_ = 1 if v[i+1] < v[i] else -1; bas, haut = (i+1, i) if s_ == 1 else (i, i+1); k = [at(K, L[bas]), at(K, L[haut])]; E = [ETAGES[q-1] for q in k if q]; h = min(abs(q[2]) for q in E if (q[2] > 0) == (q is not (ETAGES[k[0]-1] if k[0] else None))) if any((q[2] > 0) == (q is not (ETAGES[k[0]-1] if k[0] else None)) for q in E) else .8
            if any(math.hypot(q['x']-L[i][0], q['y']-L[i][1]) < .7 for q in PASSAGES) or any(k_ in 'hv' and abs(L[i][0]-x_) < (l_/2 if k_ == 'h' else w_) and abs(L[i][1]-y_) < (w_ if k_ == 'h' else l_/2) for x_, y_, l_, w_, k_, _ in PONTS): continue      # un pont part du bord d'en haut et se pose en bas : c'est lui qui descend
            j = max(0, min(len(L)-1, bas+s_*8)); ux, uy = L[j][0]-L[haut][0], L[j][1]-L[haut][1]; l = math.hypot(ux, uy) or 1; ux, uy = ux/l, uy/l; long = h*(1.12 if uy > .4 else .95 if uy > -.4 else .3)+(.12 if uy > -.4 else .35); pts = [L[haut]]; n = haut
            while (reste := long-math.hypot(pts[-1][0]-L[haut][0], pts[-1][1]-L[haut][1])) > 0:
                n += s_
                if 0 <= n < len(L): pts.append(L[n])
                else: pts.append((pts[-1][0]+ux*reste, pts[-1][1]+uy*reste)); break
            m = haut-s_*2; pts = ([L[m]] if 0 <= m < len(L) else [])+pts
            PASSAGES.append(dict(x=round(L[haut][0], 2), y=round(L[haut][1], 2), pts=pts, demi=LARGES.get(nom, {3: .58, 2: .41, 1: .28}[cl]), pente=cl > 1 and nom not in LARGES, h=h, cl=cl, nom=nom, de=v[haut], a=v[bas], sur=[q[0] for q in E]))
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
    def lit(s, nom, p, demi):
        """le lit d'une rivière : un ruban, dont les deux rives ont les mêmes trois directions ; une cascade reste ronde"""
        from crans import large
        return s.net(large(LITS[nom], 2*demi), lis=False) if nom in LITS else s.trait(p, demi)
    def serre(s, p, n):
        """une route ; elle se resserre pour entrer dans une porte, jamais sous ses tours (R, 28/12)"""
        m = s.trait(p, DEMI[n]); L = np.array(echantillon(lisse(p), .04)) if any(h < DEMI[n] for *_, h in ouvertures()) else None
        for x, y, u, h in ouvertures():
            if h >= DEMI[n]: continue
            d = np.hypot(L[:, 0]-x, L[:, 1]-y)
            if d.min() > .3: continue
            c = (slice(max(0, int((y-1.7-s.y0)*s.e)), max(0, int((y+1.7-s.y0)*s.e))), slice(max(0, int((x-1.7-s.x0)*s.e)), max(0, int((x+1.7-s.x0)*s.e)))); X, Y = s.X[c], s.Y[c]
            if not X.size: continue
            t = np.clip((d-.42)/1.1, 0, 1); r = h+(DEMI[n]-h)*t*t*(3-2*t); z = np.zeros(X.shape, bool)
            for (a, b_), q, k in zip(L, r, d):
                if k < 2.6: z |= (X-a)**2+(Y-b_)**2 <= q*q
            m[c] &= z | ((X-x)**2+(Y-y)**2 > 1.6**2)
        return m
    def faire(s):
        z = lambda: np.zeros((s.h, s.w), bool)
        s.mole = s.trait(MOLE, .6); s.cote = s.net(COTE); s.terre = s.cote|s.net(ILOT)|s.mole|s.net(COIN_HAUT, lis=False); s.lac = s.net(*LACS.values()) & ~s.net(*ILES); s.riv = z()
        for nm, (l, p) in RIV.items(): s.riv |= s.lit(nm, p, l/2)
        s.eau = ~s.terre|s.lac|s.riv; s.route = {}
        for n in (1, 2, 3):
            s.route[n] = z()
            for k, nm, p in R:
                if k == n and nm not in LARGES: s.route[n] |= s.serre(p, n)
        s.toutes = s.route[1]|s.route[2]|s.route[3]; s.place = z()
        for _, a, b_, c, d in PLACES: s.place |= (s.X >= a) & (s.X <= c) & (s.Y >= b_) & (s.Y <= d)
        s.quai = z()
        for a, b_, c, d, r in QUAIS: s.quai |= (s.X >= min(a, c)-r) & (s.X <= max(a, c)+r) & (s.Y >= min(b_, d)-r) & (s.Y <= max(b_, d)+r)
        s.quai |= s.net(*ILE_TRESOR, lis=False)
        s.filet = z()      # les ruisseaux et les mares : un sentier les passe à gué, une route sur une dalle
        for p in RUISSEAUX: s.filet |= s.trait(p, .2)
        s.mare = s.net(*MARES) & ~s.toutes & s.terre; s.filet |= s.mare; s.filet &= s.terre & ~s.lac & ~s.riv
        for x, y, l, w, _, nom in PONTS:
            if nom in PETITS: b_ = s.filet & (abs(s.X-x) < l/2) & (abs(s.Y-y) < w/2+.12); s.riv |= b_; s.filet &= ~b_
        if (s.mare & s.riv).any() or (elargi(s.mare, 2) & s.riv).any():      # une rivière qui sort d'un étang : la rive s'évase, jamais deux angles droits
            k = max(1, int(s.e/16)); w = s.mare | s.riv; f = Image.fromarray((w*255).astype(np.uint8)).resize((s.w//k, s.h//k), Image.BOX).filter(ImageFilter.GaussianBlur(.3*s.e/k)).resize((s.w, s.h), Image.BILINEAR); s.riv |= (np.asarray(f) > 127) & elargi(s.mare & elargi(s.riv, 3), max(2, round(.5*s.e))) & s.terre & ~s.toutes; s.mare &= ~s.riv; s.filet &= ~s.riv
        libre = s.net(*PRES, *VALLONS, PATURE, VILLE, CARRIERE, PLAGES[1][1])
        for k, _, p in R: libre |= s.trait(p, DEMI[k]+(.62 if k > 1 else .45))
        for l, p in RIV.values(): libre |= s.trait(p, l/2+.3)
        for q in PASSAGES: libre |= (s.X-q['x'])**2+(s.Y-q['y'])**2 < (1.8 if q['pente'] else 1)**2      # au pied d'une pente, la roche s'écarte : on voit la paroi
        mont = s.net(MONT) & ~libre
        for x, y, rx, ry in ILOTS_ROCHE: mont |= ((s.X-x)/rx)**2+((s.Y-y)/ry)**2 < 1
        for p in RUISSEAUX: mont &= ~s.trait(p, .45)
        s.mont = mont & ~s.eau; s.etages()
        s.reliefs()
    def etages(s):
        """niv : l'étage de chaque point ; paroi : la face qu'on voit (vers le sud) ; chute : l'eau qui en tombe ; trace : le bord, partout ailleurs"""
        z = lambda: np.zeros((s.h, s.w), bool); s.niv = np.where(s.terre, 0, -9).astype(np.int8); s.paroi, s.chute, s.trace, s.passe = z(), z(), z(), z(); s.mat = np.zeros((s.h, s.w), np.int8); s.teinte = np.zeros((s.h, s.w)); P__ = {}
        def cadre(p, h): xs, ys = zip(*p); a, b_, c, d = (int((min(ys)-2-s.y0)*s.e), int((max(ys)+3+abs(h)-s.y0)*s.e), int((min(xs)-3-s.x0)*s.e), int((max(xs)+3-s.x0)*s.e)); return slice(max(0, a), max(0, min(s.h, b_))), slice(max(0, c), max(0, min(s.w, d)))
        for nom, n, h, mat, mer, p in ETAGES:
            c = cadre(p, h)
            if c[0].start < c[0].stop and c[1].start < c[1].stop: P__[nom] = s.net(p, lis=mat != 'taille') & s.terre & ~(s.riv if nom in SUR_RIVE else z()); s.niv[P__[nom]] = n; s.teinte[P__[nom]] = {2: 15, 1: 8, -1: -11}.get(n, 0)*fondu(nom, s.X[P__[nom]])
        for q in PASSAGES: s.passe |= s.trait(q['pts'], q['demi']+.05, False)
        W = s.riv|s.filet; bx = bruit(s.X, s.Y*0, .9, 62)*.7+bruit(s.X, s.Y*0, .3, 63)*.3
        for nom, n, h, mat, mer, p in ETAGES:
            if nom not in P__: continue
            c = cadre(p, h); v = s.niv[c]; P_c = P__[nom][c]; T = s.terre[c]; f, ch = np.zeros_like(P_c), np.zeros_like(P_c)
            if h > 0: H, bas = P_c & (v >= n), (v < n) & (T|(mer > 0))
            else: H, bas = v > n, P_c & (v == n)
            w = W[c]; H_ = H & ~w; fo = fondu(nom, s.X[c]); haut_ = abs(h)*s.e*(1 if mat == 'taille' else .8+.42*bx[c])*fo
            stop = s.riv[c]|s.lac[c]; k0 = 0 if mat == 'taille' else round(.18*s.e); C3 = [(H_, 0), (glisse(H_, 0, k0), k0), (glisse(H_, 0, -k0), -k0)]
            for q in range(1, round(abs(h)*1.25*s.e)+1):
                for i, (m, k) in enumerate(C3): k1 = 0 if not k else (1 if k > 0 else -1)*(k0+round(q*.28)); m = glisse(m, 1, k1-k) & ~stop; C3[i] = (m, k1 or k); f |= m & (q < haut_)
                ch |= glisse(H & w, q) & w & (q < haut_)
            ch &= bas; f &= bas & ~ch & ~s.riv[c] & ~s.lac[c] & ~s.mont[c] & ~s.quai[c]; tr_ = elargi(H, max(1, round(.07*s.e))) & bas & ~w & ~s.mont[c] & (fo > .2)
            s.paroi[c] |= f; s.chute[c] |= ch; s.trace[c] |= tr_ & (T|f); s.mat[c][f] = ('roche', 'terre', 'sable', 'taille').index(mat)
        s.paroi &= ~s.passe & ~s.route[2] & ~s.route[3]; s.trace &= ~s.passe & ~s.route[2] & ~s.route[3]; s.filet &= ~s.paroi; s.mare &= ~s.paroi
    def reliefs(s):
        """ce qui arrête la marche, par une même règle partout : des rochers (plus nombreux dans les prés de montagne), des ronces en forêt, des haies, des marches de terre. Jamais sur une route, un bâtiment, un pont."""
        loin = elargi(s.toutes|s.place|s.quai|s.eau|s.filet, max(1, round(.4*s.e)))
        for q in B: a, b_, c, d = emprise(q, .55); loin |= (s.X >= a) & (s.X <= c) & (s.Y >= b_-.3) & (s.Y <= d+.5)
        for _, x, y in OBJETS+[t[1:] for t in TOURS]+[('garde', *q) for q in GARDES_G]: loin |= (s.X-x)**2+(s.Y-y)**2 < 1.1
        for _, x, y, *_ in POSTES: loin |= (s.X-x)**2+(s.Y-y)**2 < .8
        for _, p, _, _ in MURS: loin |= s.trait(p, .8, False)
        dedans = s.net(CARRIERE, *CHAMPS, [q for q in ETAGES if 'guilde' in q[0]][0][5])|s.net(ILOT)|elargi(s.paroi|s.trace|s.passe, max(1, round(.3*s.e)))
        libre = s.terre & ~loin & ~dedans & ~s.mont; g = bruit(s.X, s.Y, 1.15, 21)*.72+bruit(s.X, s.Y, .45, 22)*.28; bois = s.doux(*[p for _, _, p in FORETS], r=.9) > .55; noire = s.net(FORETS[3][2]); pres = s.net(*PRES, *VALLONS, PATURE, VILLE)
        s.roc = libre & (g > np.where(pres, .69, np.where(bois, .8, .765))); h = bruit(s.X, s.Y, 1.0, 31)*.7+bruit(s.X, s.Y, .4, 32)*.3; s.ronce = libre & bois & ~s.roc & (h > np.where(noire, .635, .68))
        s.haie, s.marche = np.zeros_like(s.mont), np.zeros_like(s.mont)
        for p in HAIES: s.haie |= s.trait(p, .2)
        for p in FALAISES: s.marche |= s.trait(p, .26)
        pas = ~elargi(s.toutes|s.place, max(1, round(.12*s.e))) & ~s.eau & s.terre; s.haie &= pas; s.marche &= pas; s.barre = s.mont|s.roc|s.ronce|s.haie|s.marche|s.mare|s.paroi|s.trace
# ================================================================== les embuscades : deux guets, deux cachettes, un sentier
def pister(cout, x0, y0, a, e=5, but=None):
    """les chemins les plus faciles depuis a (Dijkstra sur la grille des coûts) : rend une fonction z -> (chemin, prix)"""
    h, w = cout.shape; k = lambda q: (min(h-1, max(0, round((q[1]-y0)*e))), min(w-1, max(0, round((q[0]-x0)*e)))); A = k(a); L = cout.tolist(); D = {A: 0.}; de = {}; tas = [(0., A)]; fait = set()
    while tas:
        c, n = heapq.heappop(tas)
        if n in fait: continue
        fait.add(n)
        if but and n == k(but): break      # une courte distance : on s'arrête dès qu'on y est
        for di, dj, l in ((0, 1, 1), (1, 0, 1), (0, -1, 1), (-1, 0, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            i, j = n[0]+di, n[1]+dj
            if not (0 <= i < h and 0 <= j < w) or L[i][j] > 1e6: continue
            v = c+l*(L[n[0]][n[1]]+L[i][j])/2
            if v < D.get((i, j), 1e18): D[i, j] = v; de[i, j] = n; heapq.heappush(tas, (v, (i, j)))
    def vers(z):
        Z = k(z)
        if Z not in de: return None, 1e9
        p = [Z]
        while p[-1] != A: p.append(de[p[-1]])
        return p[::-1], D[Z]
    return vers
def postes():
    """du camp, un sentier mène à chaque guet et à chaque cachette, par le terrain le plus facile : jamais sur la route ; pour atteindre le détour, on la traverse une fois, à un seul endroit"""
    for nom, bande, feu, rue, det, _, guets, (x0, y0, x1, y1) in TRAJETS:
        e = 5; C = Champ(x0, y0, x1, y1, e); dur = elargi(~C.terre|C.lac|C.riv|C.mare, 2)|elargi(C.place, 2)
        for q in B: a, b_, c, d = emprise(q, .5); dur |= (C.X >= a) & (C.X <= c) & (C.Y >= b_) & (C.Y <= d)
        for _, p, _, _ in MURS: dur |= C.trait(p, .7, False)
        dur |= elargi(C.paroi, 1); saut = np.zeros_like(dur); saut[1:] |= C.niv[1:] != C.niv[:-1]; saut[:, 1:] |= C.niv[:, 1:] != C.niv[:, :-1]; dur |= elargi(saut, 1); route = C.route[2]|C.route[3]; cout = 1+C.n1*1.6+C.n2*.8; cout[C.trace] += 30; cout[C.mont] += 1.4; cout[C.filet] += 3; cout[C.haie|C.marche] += 6; cout[elargi(route, 4)] += 2.5; P_e = C.passe.copy(); P_e[:, 1:] &= C.passe[:, :-1]; P_e[:, :-1] &= C.passe[:, 1:]; dur |= C.passe & ~P_e; vieux = C.route[1] & ~((elargi(saut, 1) | C.passe) & ~P_e);      # on passe un escalier dans son sens, jamais par le côté
        cout[vieux] = .5; cout[route] = 40; cout[dur & ~vieux & ~route] = 1e9; cher = np.zeros_like(dur)
        def aller(z, quoi, vers=None):
            p, prix = (vers or pister(cout, x0, y0, feu, but=z))(z)
            if p is None: print('on ne peut pas y aller :', bande, quoi); return
            neuf, bouts, dernier = [], [], None
            for i, j in p:
                if vieux[i, j]:
                    if neuf: neuf.append((i, j)); bouts.append(neuf); neuf = []
                    dernier = (i, j)
                else: neuf = neuf or ([dernier] if dernier else []); neuf.append((i, j))
            if neuf: bouts.append(neuf)
            u = lambda q: (round(x0+q[1]/e, 2), round(y0+q[0]/e, 2))
            for q in bouts:
                if len(q) > (5 if quoi.startswith('embuscade') else 2): k = max(1, round((len(q)-1)/6)); pts = [u(q[round(m*(len(q)-1)/k)]) for m in range(k+1)]; R.append((1, f'piste de {bande}', pts))
            for i, j in p:
                if not route[i, j]:
                    cout[i, j] = .3; vieux[i, j] = True
                    for di in range(-4, 5):      # longer une piste à deux pas coûte cher : on la prend, elles ne courent plus côte à côte
                        for dj in range(-4, 5):
                            a_, b2 = i+di, j+dj
                            if 0 <= a_ < cout.shape[0] and 0 <= b2 < cout.shape[1] and not vieux[a_, b2] and not route[a_, b2] and cout[a_, b2] < 1e6 and not cher[a_, b2]: cher[a_, b2] = True; cout[a_, b2] += 2.2
                else: cout[i, j] = 8
            tr = [bool(route[q]) for q in p]; PISTES.append((bande, quoi, [u(q) for q in p], sum(b_ and not a for a, b_ in zip(tr, tr[1:]))))
        for nat, n, x, y in guets:      # on monte au rocher par devant : la piste en fait le tour
            if nat == 'roche': cout[(abs(C.X-x) < .6) & (C.Y > y-.7) & (C.Y < y+.12) & ~vieux] += 60
            aller((x, y+(.35 if nat == 'roche' else .1)), n)
        for r_ in (rue, det):
            for nom_, x, y, nat in EMB:
                if nom_ != r_: continue
                p = echantillon(RUE[nom_][1], .1); i = min(range(len(p)), key=lambda k: (p[k][0]-x)**2+(p[k][1]-y)**2); larg = RUE[nom_][0]
                def pt(k, off): k = max(3, min(len(p)-4, k)); (a, b_), (c, d) = p[k-3], p[k+3]; l = math.hypot(c-a, d-b_) or 1; return p[k][0]-(d-b_)/l*off, p[k][1]+(c-a)/l*off
                bon = lambda q: not dur[min(C.h-1, max(0, int((q[1]-y0)*e))), min(C.w-1, max(0, int((q[0]-x0)*e)))]
                vers = pister(cout, x0, y0, feu); choix = [(vers(pt(i, c*(larg+f)))[1]+20*n_, c, ec_, f) for n_, (ec_, f) in enumerate(((10, 1.5), (7, 1.5), (10, 1.1), (7, 1.1))) for c in (1, -1) if all(bon(pt(i+k, c*(larg+q))) for k, q in ((-ec_, .8), (ec_, .8), (0, f)))]
                if not choix or min(choix)[0] > 1e8: print('embuscade sans place :', nom_, x, y); continue
                _, c, ec_, f = min(choix); ici = pt(i, c*(larg+f)); aller(ici, f'embuscade {x},{y}', vers)
                for k in (-ec_, ec_): q = pt(i+k, c*(larg+.8)); POSTES.append(('cachette', round(q[0], 2), round(q[1], 2), nat)); aller(q, f'embuscade {x},{y}', pister(cout, x0, y0, ici, but=q))
        TOURS.extend([('b_'+nat, n, x, y) for nat, n, x, y in guets])
# ================================================================== les places de récolte
def semis(polys, ecart, C, interdit, g=5):
    """des places bien réparties, jamais collées, jamais sur une route, une eau ou un bâtiment"""
    r = random.Random(g); pts = []; dans = C.net(*polys) & ~interdit; ys, xs = np.where(dans)
    if not len(xs): return []
    for _ in range(9000):
        k = r.randrange(len(xs)); x, y = C.X[ys[k], xs[k]], C.Y[ys[k], xs[k]]
        if all((x-a)**2+(y-b_)**2 > ecart**2 for a, b_ in pts): pts.append((round(float(x), 2), round(float(y), 2)))
    return pts
def elargi(m, px):      # un carré de 2 px + 1 autour de chaque point (par sommes cumulées : le temps ne dépend pas de px)
    for axe in (0, 1):
        n = m.shape[axe]; c = np.concatenate([np.zeros_like(m[:1] if axe == 0 else m[:, :1], np.int32), np.cumsum(m, axis=axe, dtype=np.int32)], axis=axe); i = np.arange(n); m = c.take(np.minimum(n, i+px+1), axis=axe) > c.take(np.maximum(0, i-px), axis=axe)
    return m
def remplir(libre, x, y):      # tout ce qu'on atteint depuis (x, y), de proche en proche : par bandes horizontales, bien plus vite que point par point
    h, w = libre.shape; P_ = np.pad(libre, ((0, 0), (1, 1))).astype(np.int8); D = np.diff(P_, axis=1); ya, a = np.where(D == 1); yb, b_ = np.where(D == -1); lig = np.searchsorted(ya, np.arange(h+1)); A, Z = a.tolist(), b_.tolist(); L = lig.tolist(); n = len(A); vois = [[] for _ in range(n)]
    for y0 in range(h-1):
        i, j, i1, j1 = L[y0], L[y0+1], L[y0+1], L[y0+2]
        while i < i1 and j < j1:
            if A[i] < Z[j] and A[j] < Z[i]: vois[i].append(j); vois[j].append(i)
            if Z[i] < Z[j]: i += 1
            else: j += 1
    ici = next((k for k in range(L[y], L[y+1]) if A[k] <= x < Z[k]), None); vu = np.zeros((h, w), bool)
    if ici is None: return vu
    fait, pile = {ici}, [ici]
    while pile:
        for k in vois[pile.pop()]:
            if k not in fait: fait.add(k); pile.append(k)
    lignes = ya.tolist()
    for k in fait: vu[lignes[k], A[k]:Z[k]] = True
    return vu
def emprise(b_, m=0.): return (b_['x']-b_['w']/2-m, b_['y']-b_['h']/2-m, b_['x']+b_['w']/2+m, b_['y']+b_['h']/2+m)
def porte(b_): x, y, w, h = b_['x'], b_['y'], b_['w']/2, b_['h']/2; return {'s': (x, y+h), 'n': (x, y-h), 'o': (x-w, y), 'e': (x+w, y)}[b_['porte']]
def toutes_places(C):
    bat = np.zeros((C.h, C.w), bool)
    for b_ in B: a, c, d, e = emprise(b_, .35); bat |= (C.X >= a) & (C.X <= d) & (C.Y >= c) & (C.Y <= e)
    dur = elargi(C.paroi|C.trace|C.passe, 6)|elargi(C.eau|C.filet, 5)|elargi(C.toutes|C.place|C.quai, 7)|bat|elargi(C.roc|C.ronce|C.haie|C.marche, 5); roche = elargi(C.mont, 4); S = {}
    for i, (nom, n, ou, ec) in enumerate(SPOTS): S.setdefault(nom, []).append((n, semis(ou, ec, C, dur if nom in ('pierre',) else dur|roche, 11+i)))
    import carriere; S['pierre'] = [(30, carriere.sites()[1])]      # les veines sortent des parois : là où se tient le mineur
    import marecage; S['fer'] = [(24, [q[:2] for q in marecage.sites()])]      # les mottes telles qu'elles sont dessinées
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
    C = Champ(10, -5, 111, 87, 20); C.pur = ~elargi((~C.eau)|C.quai, 5); S = toutes_places(C); E = []
    at = lambda m, x, y: bool(m[min(C.h-1, max(0, int((y-C.y0)*20))), min(C.w-1, max(0, int((x-C.x0)*20)))])
    sur = elargi(C.toutes|C.place|C.quai|C.passe, 1); pont = np.zeros((C.h, C.w), bool)
    for x, y, l, w, s_, _ in PONTS:
        if s_ == 't': pont |= C.net(tablier(x, y, l+.3, w), CULEE, lis=False); continue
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
        for x, y in g: mur &= ~((abs(C.X-x) < (1.05 if pan_biais(p, (x, y)) else .7)) & (abs(C.Y-y) < .7))
    croise = mur & (C.route[2]|C.route[3])
    for nom, p, g, _ in MURS:      # on monte sur le mur près de chaque porte
        for x, y in g: any(math.hypot(x-a, y-b_) < 5.8 for a, b_, _ in MONTEES.get(nom, ())) or E.append(f'{nom} : pas d\'escalier près de la porte {x}, {y}')
    for q in pieds_montees():
        r = (C.X >= q[0]) & (C.X <= q[2]) & (C.Y >= q[1]) & (C.Y <= q[3])
        if (r & (C.eau | C.paroi | C.trace)).any(): E.append(f"un escalier du rempart mal posé vers {q[0]:.1f},{q[1]:.1f}")
    for n_, _, x, y, l in DECORS:      # le chantier abandonné : à plat, hors des pistes, jamais où l'on pioche ni devant un escalier
        r = (C.X >= x-l) & (C.X <= x+l) & (C.Y >= y-l*.7) & (C.Y <= y+.05); m = min(math.dist((x, y), q) for _, p in S['pierre'] for q in p)
        if (r & (C.toutes | C.eau | C.paroi | C.trace | C.mont | C.passe)).any() or len(np.unique(C.niv[r])) > 1: E.append(f'décor {n_} mal posé en {x}, {y}')
        if m < l+.2: E.append(f"décor {n_} là où l'on pioche, en {x}, {y}")
    if croise.sum() > 4: ys, xs = np.where(croise); E.append(f'une route traverse une muraille vers {C.X[ys[0], xs[0]]:.1f},{C.Y[ys[0], xs[0]]:.1f}')
    for i, a in enumerate(B):
        e = emprise(a); r = (C.X >= e[0]) & (C.X <= e[2]) & (C.Y >= e[1]) & (C.Y <= e[3]); flotte = a['sorte'] == 'navire'
        if not flotte and a['sorte'] != 'moulin' and (r & C.eau).sum() > 0: E.append(f"{a['nom']} est dans l'eau ({(r & C.eau).sum()} cases)")
        if flotte and a['ou'] != 'lac' and (r & ~C.eau).sum() > 0: E.append(f"{a['nom']} touche la terre")
        if not flotte and (r & C.filet).sum() > 6: E.append(f"{a['nom']} est sur un ruisseau")
        if (r & mur).any(): E.append(f"{a['nom']} empiète sur une muraille")
        if any(e[0] < q[2] and q[0] < e[2] and e[1] < q[3] and q[1] < e[3] for q in pieds_montees()): E.append(f"{a['nom']} bouche un escalier du rempart")
        if (r & C.toutes).sum() > 8: E.append(f"{a['nom']} est sur une route ({(r & C.toutes).sum()})")
        x, y = porte(a); u, v = {'s': (0, 1), 'n': (0, -1), 'o': (-1, 0), 'e': (1, 0)}[a['porte']]
        if a['ou'] in (P, Q, M, G) and not any(at(sur, x+u*k*.05, y+v*k*.05) for k in range(24)): E.append(f"{a['nom']} ({a['x']:.1f},{a['y']:.1f}) : aucune route devant la porte")
        for b_ in B[i+1:]:
            f = emprise(b_, .12)
            if e[0] < f[2] and f[0] < e[2] and e[1] < f[3] and f[1] < e[3]: E.append(f"{a['nom']} touche {b_['nom']}")
    for nom, L in S.items():
        for n, p in L:
            if len(p) < n: E.append(f'{nom} : {len(p)} places, il en faut {n}')
    mur_ = np.zeros((C.h, C.w), bool)
    for _, p, g, _ in MURS: mur_ |= C.trait(p, .25, False)
    ferme = (C.terre|C.quai|pont|moul) & ~(C.eau & ~pont & ~moul & ~C.quai) & ~C.mont & ~C.paroi & ~C.trace & ~mur_; dehors = remplir(ferme, int((88.65-C.x0)*20), int((73-C.y0)*20))      # toutes les portes fermées : on n'entre pas à pied (R, 28/12 : la carrière, l'est de la guilde)
    bord = (C.paroi|C.trace) & ~mur_ & ~C.mont; saute = np.zeros((C.h, C.w), bool)      # ni en sautant : d'un bord, on ne tombe pas dans une place fermée
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        de = np.where(dehors, C.niv, -99).astype(np.int8)
        for _ in range(36):
            g = np.full_like(de, -99); a, b_ = max(dy, 0), max(dx, 0); g[a:C.h+min(dy, 0), b_:C.w+min(dx, 0)] = de[max(-dy, 0):C.h-a, max(-dx, 0):C.w-b_]; saute |= ferme & ~dehors & (g > C.niv); de = np.where(bord, g, -99).astype(np.int8)
            if not (de > -99).any(): break
    for nom, x, y in CLOSES:
        at(dehors, x, y) and E.append(f'{nom} : on y entre sans passer par une porte'); q = remplir(ferme, int((x-C.x0)*20), int((y-C.y0)*20)) & saute
        if q.any(): ys, xs = np.nonzero(q); E.append(f'{nom} : on y saute depuis un bord vers {C.X[ys[0], xs[0]]:.1f},{C.Y[ys[0], xs[0]]:.1f} et {C.X[ys[-1], xs[-1]]:.1f},{C.Y[ys[-1], xs[-1]]:.1f} ({len(xs)})')
    for _, p, g, _ in MURS:
        for x, y in g: mur_ &= ~((abs(C.X-x) < (1.05 if pan_biais(p, (x, y)) else .7)) & (abs(C.Y-y) < .7))
    passe = (C.terre|C.quai|pont|moul) & ~(C.eau & ~pont & ~moul & ~C.quai) & ~C.barre & ~mur_
    for a in B:
        if a['sorte'] != 'navire': e = emprise(a, -.1); passe &= ~((C.X >= e[0]) & (C.X <= e[2]) & (C.Y >= e[1]) & (C.Y <= e[3]))
    va = elargi(remplir(~elargi(~passe, 2), int((88.65-C.x0)*20), int((73-C.y0)*20)), 12); perdus = {}
    for nom, L in S.items():
        for _, p in L: k = [q for q in p if not at(va, *q)]; nom != 'poisson' and k and perdus.setdefault(nom, []).extend(k)
    # la place de récolter (R, 28/12) : un corps entier (48 pixels de large, rochers, arbres et décor compris) vient depuis la plage jusqu'à portée de main de chaque place ; pour la pierre, jusque là où se tient le mineur
    import carriere; gene = np.zeros((C.h, C.w), bool); boite = lambda x0, y0, x1, y1: (C.X >= x0) & (C.X <= x1) & (C.Y >= y0) & (C.Y <= y1)
    for x, y, g, l, h_, c in carriere.sites()[0]:
        gene |= boite(x-l/320, y-.2, x+l/320, y)
        for k in c: gene |= boite(x+k*(l/320+.03)-.13, y-.12, x+k*(l/320+.03)+.13, y+.05)
    for _, _, x, y, l in DECORS: gene |= boite(x-l, y-.15, x+l, y)
    corps = remplir(~elargi(~passe|gene, 3), int((88.65-C.x0)*20), int((73-C.y0)*20)); pres_ = {1: elargi(corps, 1), 6: elargi(corps, 6)}
    for nom in ('mouton', 'ail', 'lin', 'chene', 'ble'): S[nom] = [(n, [q for q in p if at(pres_[6], *q)]) for n, p in S[nom]]; [E.append(f'{nom} : {len(p)} places où l\'on tient, il en faut {n}') for n, p in S[nom] if len(p) < n]      # semées par le plan : on ne garde que celles où l'on tient
    serre = {nom: k for nom, L in S.items() if nom != 'poisson' for k in [[q for _, p in L for q in p if not at(pres_[1 if nom == 'pierre' else 6], *q)]] if k}
    for k, v in serre.items(): E.append(f'{k} : pas la place de récolter en {v[:8]} ({len(v)})')
    for nom, bande, _, _, _, fourches, guets, _ in TRAJETS:      # les guets : deux par trajet, chacun voit sa fourche (la grande portée du jeu : 7,3)
        for (a, b_), (_, n, x, y) in zip(fourches, guets): math.hypot(a-x, b_-y) > 6.5 and E.append(f'{n} : trop loin de la fourche')
    for bande, quoi, _, k in PISTES:
        det = any(quoi == f'embuscade {x},{y}' and n[:2] == 'dé' and n != 'détour sud' for n, x, y, _ in EMB); k > det and E.append(f'{bande} : {k} traversée(s) de route pour aller à {quoi}')
    len(PISTES) == 42 and len(POSTES) == 24 or E.append(f'embuscades : {len(PISTES)} pistes, {len(POSTES)} cachettes')
    for nom, x, y, _ in POSTES+[('le guet', x, y, 0) for s_, _, x, y in TOURS if s_[:2] == 'b_']: at(va, x, y) or perdus.setdefault(nom, []).append((round(x, 1), round(y, 1)))
    for a in B: x, y = porte(a); a['sorte'] != 'navire' and not any(at(va, x+dx, y+dy) for dx in (-.3, 0, .3) for dy in (0, .4)) and perdus.setdefault('porte', []).append(a['nom'])
    for k, v in perdus.items(): E.append(f'{k} : on ne peut pas y aller à pied : {v[:6]}')
    pres = elargi(~C.eau | C.quai | C.lac | C.riv, 6); large = elargi(np.logical_or.reduce([(C.X >= e[0]) & (C.X <= e[2]) & (C.Y >= e[1]) & (C.Y <= e[3]) for e in (emprise(q, .6) for q in B if q['sorte'] == 'navire')]) | C.quai, 14)
    for x, y, s_, _ in ECUEILS:      # un écueil est dans la mer, sans toucher la rive, à l'écart des bateaux et des pontons
        if 10 < x < 111 and 0 < y < 87 and (at(pres, x, y) or at(large, x, y)): E.append(f'écueil {s_} mal posé en {x}, {y}')
    nav = [q for q in B if q['sorte'] == 'navire' and q['ou'] == Q]      # chaque bateau du port gagne la mer
    for a in nav:
        plein = ~C.eau|C.quai
        for q in nav:
            if q is not a: e = emprise(q); plein |= (C.X >= e[0]) & (C.X <= e[2]) & (C.Y >= e[1]) & (C.Y <= e[3])
        mer_ = remplir(~elargi(plein, 11), 20, 80*20); e = emprise(a, .3)
        if not (mer_ & (C.X >= e[0]) & (C.X <= e[2]) & (C.Y >= e[1]) & (C.Y <= e[3])).any(): E.append(f"{a['nom']} ne peut pas gagner la mer")
    P_a = elargi(C.paroi, 1)      # les étages : rien dans une paroi, chacun a son accès, on y va vraiment à pied
    for a in B:
        e = emprise(a, -.05); (P_a & (C.X >= e[0]) & (C.X <= e[2]) & (C.Y >= e[1]) & (C.Y <= e[3])).sum() > 6 and a['sorte'] not in ('grotte', 'caverne', 'trone') and E.append(f"{a['nom']} est dans une paroi ({[(round(float(C.X[i, j]), 1), round(float(C.Y[i, j]), 1)) for i, j in zip(*np.where(P_a & (C.X >= e[0]) & (C.X <= e[2]) & (C.Y >= e[1]) & (C.Y <= e[3])))][0]})")
    for n, x, y in OBJETS+[t[1:] for t in TOURS]+[('un garde', *q) for q in GARDES_G]+[q[:3] for q in POSTES]: at(P_a, x, y) and E.append(f'{n} ({x},{y}) est dans une paroi')
    (P_a & C.place).sum() > 6 and E.append('une place touche une paroi')
    for nom, n, h, mat, mer, p in ETAGES:
        m = C.net(p, lis=mat != 'taille') & (C.niv == n) & passe; k = [q for q in PASSAGES if nom in q['sur']]; nom != 'la paroi du fond' and n and not k and E.append(f'{nom} : aucun accès'); nom != 'la paroi du fond' and (m & va).sum() < .3*m.sum() and E.append(f'{nom} : on ne peut pas y monter ({(m & va).sum()/max(1, m.sum()):.0%})')
    # tout se rejoint : on marche de la plage d'arrivée à chaque porte, par les routes
    L_ = elargi(remplir(elargi(C.toutes|C.place|C.quai|C.passe, 2), int((88.65-C.x0)*20), int((73-C.y0)*20)), 8)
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
    for p in VALLONS: fond(C.doux(p, r=.8), 'alpage')
    for g, pas, k in ((41, 2.7, (-16, -9, -9)), (42, 3.3, (22, 8, 4)), (43, 1.7, (7, 9, -3))): a = (np.round(((bruit(C.X, C.Y, pas, g)*.75+C.n3*.25-.56)*7).clip(0, 1)*3)/3)*T; A += a[..., None]*np.array(k, float)
    for _, p in PLAGES: fond(C.doux(p, r=.9)*((C.niv < 1) & ~C.net(ILOT)), 'sable')
    A += (C.teinte*T)[..., None]
    bord = T & (C.niv < 1) & ~C.net(ILOT, *[q[5] for q in ETAGES if q[0] in ('le cap du phare', 'la tête du pont')]) & ~(np.array(Image.fromarray((T*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.35*e))) > 236); A[bord & ~C.mole] = col('sable')
    for p in CHAMPS: q = C.net(p); A[q] = col('champ')+(((C.X[q]*3).astype(int) % 2)*18)[:, None]
    # la roche : trois tons en marches, un bord noir, une ombre au pied
    q = C.net(VILLE, lis=True) & T; A[q] = col('alpage')*.55+col('montc')*.45+(n[q]*18)[:, None]; q = C.net(CARRIERE); A[q] = col('carr')+(n[q]*26)[:, None]
    m = C.mont; k = max(1, round(.42*e)); base = m & ~np.roll(m, -k, 0); A[m] = col('mont')+(np.round((C.n2[m]-.5)*4)/4*42)[:, None]; hi = m & (C.n1 > .6); A[hi] = col('montc')+((C.n3[hi]-.5)*16)[:, None]; neige = m & (C.n*9+(9.5-C.Y) > 7.4); A[neige] = (236, 240, 246); A[base] = col('monts'); omb = ~m & np.roll(m, round(.3*e), 0) & T; A[omb] *= .72
    k = max(1, round(.26*e)); m = C.roc; noir_ = elargi(m, max(1, round(.05*e))) & ~m; omb = ~m & (np.roll(m, round(.22*e), 0)|np.roll(m, -round(.12*e), 1)) & T; A[omb] *= .74; A[noir_] = (38, 34, 32); A[m] = col('montc')+(np.round((C.n3[m]-.5)*3)/3*46)[:, None]; b0 = m & ~np.roll(m, -k, 0); A[b0] = col('monts')
    m = C.marche; k = max(1, round(.5*e)); A[elargi(m, max(1, round(.05*e)))] = (38, 30, 24); A[m] = np.array((122, 100, 76), float)+(np.round((C.n3[m]-.5)*4)/4*40)[:, None]; h_ = m & ~np.roll(m, max(1, round(.13*e)), 0); A[h_] = (150, 178, 92)
    q = C.mole; A[q] = col('montc')+((C.n3[q]-.5)*50)[:, None]
    # l'eau
    w = C.lac|C.riv|C.filet; A[w & T] = col('eau')+(np.round(C.n3[w & T]*3)/3*18-8)[:, None]; b0 = elargi(w, max(1, round(.07*e))) & ~w & T; A[b0] = (43, 60, 40)
    b0 = elargi(T, max(1, round(.07*e))) & ~T; A[b0] = (20, 40, 60)
    # les parois : la lèvre claire du bord, la face en trois tons, l'ombre au pied ; l'eau en tombe en cascade
    f = C.paroi; ep = max(1, round(.07*e)); vu = f|C.chute; lev = np.zeros_like(f)
    for q in range(1, max(2, round(.13*e))+1): lev |= glisse(vu[::-1], q)[::-1]
    lev &= ~vu & T & ~C.eau & ~C.mont; low = elargi(C.trace, max(1, round(.2*e))) & ~f & ~C.mont & T
    omb = glisse(f, round(.38*e)) & ~f & T; A[omb] *= .7; A[elargi(f, ep) & ~f & ~(C.route[2]|C.route[3])] = (32, 26, 24)
    base_ = np.array([col('mont'), (122, 98, 72), (188, 158, 108), (168, 162, 152)], float)[C.mat]; clair_ = np.array([col('montc'), (142, 116, 86), (208, 180, 128), (186, 180, 168)], float)[C.mat]; somb = np.array([col('monts'), (92, 72, 52), (156, 126, 82), (128, 122, 114)], float)[C.mat]
    A[f] = (base_+(np.round((C.n3-.5)*3)/3*28)[..., None])[f]; st = f & (C.mat != 3) & (((bruit(C.X*3.2, C.Y*.35, .8, 61)*4).astype(int) % 2) == 0); A[st] = clair_[st]; bas = f & ~np.roll(f, -max(1, round(.28*e)), 0); A[bas] = somb[bas]
    tl = f & (C.mat == 3); r_ = (C.Y/.25).astype(int); A[tl] = np.where((((C.X+.25*(r_ % 2))/.5).astype(int) % 2 == 0)[tl][:, None], base_[tl], clair_[tl]); jo = tl & (((C.Y % .25) < .05)|(((C.X+.25*(r_ % 2)) % .5) < .05)); A[jo] = (104, 98, 92)
    A[lev] = A[lev]*.45+np.array((222, 226, 160))*.55; tr_ = C.trace & ~f; A[low & ~tr_ & ~lev] *= .84; A[tr_] = (36, 34, 28)
    c_ = C.chute; A[c_] = np.where((((bruit(C.X*4, C.Y*.3, .7, 64)*5).astype(int) % 2) == 0)[c_][:, None], np.array((222, 242, 250)), np.array((128, 196, 222))); ec = glisse(c_, max(1, round(.22*e))) & ~c_ & C.eau|glisse(c_, max(1, round(.12*e))) & ~c_ & C.filet; A[ec] = (232, 246, 250)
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
    # les passages : une pente (des bandes de travers, qui foncent en descendant) ou un escalier (des marches nettes)
    for q in PASSAGES:
        L = q['pts']; cum = [0.]; [cum.append(cum[-1]+math.hypot(c-a, d_-b_)) for (a, b_), (c, d_) in zip(L, L[1:])]; lg = cum[-1]; w_ = q['demi']
        P_ici = lambda a: (lambda u, v: (lambda l: (-(v[1]-u[1])/l, (v[0]-u[0])/l))(math.hypot(v[0]-u[0], v[1]-u[1]) or 1))(au(max(0, a-.12)), au(min(lg, a+.12)))
        def au(v): i = max(1, next((k for k, c in enumerate(cum) if c >= v), len(cum)-1)); f = (v-cum[i-1])/((cum[i]-cum[i-1]) or 1); (a, b_), (c, d_) = L[i-1], L[i]; return a+(c-a)*f, b_+(d_-b_)*f
        def bande(a, b_, w): (x_, y_), (n1, m1), (u_, v_), (n2, m2) = au(a), P_ici(a), au(b_), P_ici(b_); return [t(x_-n1*w, y_-m1*w), t(x_+n1*w, y_+m1*w), t(u_+n2*w, v_+m2*w), t(u_-n2*w, v_-m2*w)]
        [d.polygon(bande(lg*k/8, lg*(k+1)/8, w_+.09), fill=hx('201a18')) for k in range(8)]; n_ = max(3, round(lg/(.3 if q['pente'] else .22))); c1, c2 = {3: ('d8d0c0', 'a39a8a'), 2: ('c99c62', '946a3c'), 1: ('dcc79c', '8a6c46')}[q['cl']] if q['cl'] != 1 else ('dcc79c', '8a6c46')
        for k in range(n_):
            a, b_ = lg*k/n_, lg*(k+1)/n_; f = 1-.2*k/n_; g = lambda c: tuple(int(v*f) for v in hx(c)[:3]); d.polygon(bande(a, b_, w_), fill=g(c1)); d.polygon(bande(b_-(b_-a)*(.3 if q['pente'] else .45), b_, w_), fill=g(c2))
    # les ponts, larges, avec leurs parapets
    for x, y, l, w_, s_, nom in PONTS:
        if s_ == 't': poly([(a, b_+k) for (a, b_), k in zip(CULEE, (0, 0, .5, .5))], '6a6660'); poly(CULEE, 'c9c2b4'); poly(tablier(x, y+.12, l+.1, w_+.1), '4a2c18'); poly(tablier(x, y, l, w_), 'b98a4a'); [poly([(x+BIAIS[0]*z+w_/2*.94*j, y+BIAIS[1]*z+w_/4*.94*j) for j in (-1, 1)], '7a4c28', hx('7a4c28')) for z in np.arange(-l/2+.2, l/2, .3)]; continue
        v = {'h': (1, 0), 'v': (0, 1), 'd': (.707, .707), 'a': (.87, -.5), 'p': (1, 0)}[s_]; u = (-v[1], v[0]); P4 = lambda L, W: [(x+v[0]*L*i+u[0]*W*j, y+v[1]*L*i+u[1]*W*j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if s_ == 'p': bloc(x-l/2, y-w_/2, x+l/2, y+w_/2, '7a5a34'); [bloc(x-l/2+k*.3, y-w_/2, x-l/2+.12+k*.3, y+w_/2, '5e4426', hx('5e4426')) for k in range(1, 7)]; continue
        if s_ == 'a': poly(P4(l/2+.1, w_/2+.1), '4a2c18'); poly(P4(l/2, w_/2-.05), 'b98a4a'); [poly(P4(0, 0) and [(x+v[0]*(-l/2+.2+k*.32)+u[0]*j*w_/2*.85, y+v[1]*(-l/2+.2+k*.32)+u[1]*j*w_/2*.85) for j in (-1, 1)], '7a4c28', hx('7a4c28')) for k in range(8)]; [rond(x+v[0]*l/2*i+u[0]*w_/2*j, y+v[1]*l/2*i+u[1]*w_/2*j, .18, '4a2c18') for i in (-1, 1) for j in (-1, 1)]; continue
        poly(P4(l/2+.15, w_/2+.14), '5a4a40'); poly(P4(l/2, w_/2-.06), 'e0d6c0' if s_ != 'd' else 'e0d6c0', hx('8a7c68'))
        for i in (-1, 1):
            for j in (-1, 1): rond(x+v[0]*(l/2+.05)*i+u[0]*(w_/2+.05)*j, y+v[1]*(l/2+.05)*i+u[1]*(w_/2+.05)*j, .2, 'c9bda8')
    if S is None: S = toutes_places_(e)
    # ce qui se récolte, puis les arbres et le bâti, du fond vers l'avant
    file = []
    r = random.Random(3); clair = elargi(C.route[2]|C.route[3]|C.place|C.quai|C.eau|C.mont|C.roc|C.marche|C.haie|C.filet|C.passe, max(1, round(.42*e)))|elargi(C.route[1], max(1, round(.16*e))); pris = [q for v in S.values() for _, p in v for q in p]
    grille = {}
    [grille.setdefault((int(a), int(b_)), []).append((a, b_)) for a, b_ in pris]
    libre = lambda x, y, m_: all((x-a)**2+(y-b_)**2 > m_*m_ for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b_ in grille.get((int(x)+i, int(y)+j), ()))
    m_ = np.zeros((C.h, C.w), bool)
    for _, p, _, _ in MURS: m_ |= C.trait(p, .9, False)
    for _, x, y in OBJETS: m_ |= (C.X-x)**2+(C.Y-y-.3)**2 < .9
    for x, y in [q[1:3] for q in POSTES]+EMBUSCADES+[(q[2], q[3]-g) for q in TOURS if q[0][:2] == 'b_' for g in (0, .9)]: m_ |= (C.X-x)**2+(C.Y-y-.2)**2 < .9
    clair |= m_|elargi(C.paroi|C.chute, max(1, round(.5*e)))|elargi(C.trace, max(1, round(.3*e))); bois = {k: C.doux(p, r=1.7) for k, _, p in FORETS}; champ_ = C.net(*CHAMPS)|C.net(PATURE, CARRIERE)
    file += [(y, 'arbre', (x, y, .42, k)) for x, y, k in PLANTES]
    pas = .74; troue, bosquet = bruit(C.X, C.Y, 2.3, 51), bruit(C.X, C.Y, 1.9, 52)
    for j in range(int(y0/pas), int(y1/pas)+1):
        for i in range(int(x0/pas), int(x1/pas)+1):
            r.seed(i*7919+j*104729); x, y = (i+.5+r.uniform(-.38, .38))*pas, (j+.5+r.uniform(-.38, .38))*pas; h = r.random(); a, b_ = int((y-y0)*e), int((x-x0)*e)
            if 0 <= a < C.h and 0 <= b_ < C.w and C.mont[a, b_] and y > 11 and h < (.34 if y > 24 else .14) and all(0 <= a+q < C.h and C.mont[a+q, b_] for q in (-round(.3*e), round(.3*e))): file.append((y, 'arbre', (x, y, .3+.1*r.random(), 'sapin'))); continue
            if not (0 <= a < C.h and 0 <= b_ < C.w) or clair[a, b_] or champ_[a, b_] or not C.terre[a, b_]: continue
            if any(emprise(q, .45)[0] < x < emprise(q, .45)[2] and emprise(q, .45)[1] < y < emprise(q, .45)[3] for q in B): continue
            k, v = max(((k, m_[a, b_]) for k, m_ in bois.items()), key=lambda q: q[1]); dens = (v*1.7-.25)*(1.0 if k == 'noire' else .8)
            dens *= .12 if troue[a, b_] > (.7 if k == 'noire' else .63) else 1.12; dens = max(dens, .045+.16*(bosquet[a, b_] > .64)+.1*(bosquet[a, b_] > .72))      # quelques arbres partout : une forêt n'a pas de bord
            if h > dens or not libre(x, y, .56 if k == 'noire' else .7): continue
            if v < .12: k = 'pre'
            u = r.random(); k = {'nord': 'sapin' if u < .7 else 'nord', 'bois': 'bois' if u < .78 else 'sapin' if u < .9 else 'chenes', 'noire': 'noire' if u < .86 else 'mort', 'pre': 'sapin' if y < 26 else 'pre' if u < .6 else 'buisson', 'chenes': 'chenes'}[k]
            file.append((y, 'arbre', (x, y, .3+.12*r.random(), k)))
    # les ronces et les haies : des boules serrées ; puis l'herbe, les fleurs, les cailloux, les roseaux
    for m, pas_, sorte in ((C.ronce, .42, 'ronce'), (C.haie, .3, 'haie')):
        for j in range(int(y0/pas_), int(y1/pas_)+1):
            for i in range(int(x0/pas_), int(x1/pas_)+1):
                r.seed(i*911+j*1753); x, y = (i+.5+r.uniform(-.3, .3))*pas_, (j+.5+r.uniform(-.3, .3))*pas_; a, b_ = int((y-y0)*e), int((x-x0)*e)
                if 0 <= a < C.h and 0 <= b_ < C.w and m[a, b_]: file.append((y+.05, 'arbre', (x, y+.1, (.27 if sorte == 'ronce' else .24)+.05*r.random(), sorte)))
    eaux = elargi(C.lac|C.riv|C.filet, max(1, round(.34*e))) & ~C.eau & ~C.filet; pl = C.net(*[p for _, p in PLAGES]); neigeux = C.paroi|C.chute|C.passe|C.mont|C.roc|C.marche|C.toutes|C.place|C.quai|C.eau|C.filet|C.net(CARRIERE, *CHAMPS)
    for j in range(int(y0/.62), int(y1/.62)+1):
        for i in range(int(x0/.62), int(x1/.62)+1):
            r.seed(i*577+j*2377); x, y, u = (i+r.random())*.62, (j+r.random())*.62, r.random(); a, b_ = int((y-y0)*e), int((x-x0)*e)
            if not (0 <= a < C.h and 0 <= b_ < C.w) or neigeux[a, b_] or not T[a, b_]: continue
            X_, Y_ = t(x, y); q = max(1, round(.055*e))
            if eaux[a, b_] and u < .5: [d.line((X_+k*q*1.6, Y_, X_+k*q*1.6, Y_-q*(5+k)), fill=hx('8a9a3c'), width=q) for k in (-1, 0, 1)]
            elif pl[a, b_]: u < .14 and d.ellipse((X_-2*q, Y_-q, X_+2*q, Y_+q), fill=hx('b8a888'), outline=hx('8a7a5c'))
            elif u < .2: [d.line((X_+k*q*1.4, Y_, X_+k*q*2.2, Y_-q*3), fill=hx('2f6426' if u < .1 else '6fae48'), width=q) for k in (-1, 0, 1)]
            elif u < .25: d.ellipse((X_-2*q, Y_-q*1.4, X_+2*q, Y_+q*1.4), fill=hx('a5a29c'), outline=hx('4a4644'))
            elif u < .32 and bosquet[a, b_] > .5: [d.rectangle((X_+k*2*q, Y_-(k % 2)*2*q, X_+k*2*q+q, Y_-(k % 2)*2*q+q), fill=hx(('f0d050', 'f4f0e8', 'e88ab0')[int(u*1000) % 3])) for k in (-1, 0, 1)]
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
    file += [(b_['y']+b_['h']/2, 'bat', b_) for b_ in B]+[(y, 'tour', (s_, n_, x, y)) for s_, n_, x, y in TOURS]+[(y, 'ecueil', (x, y, s_)) for x, y, s_, _ in ECUEILS]+[(y, 'objet', (s_, x, y)) for s_, x, y in OBJETS+[('etal', q_[0]+k[2]/160, q_[1]+k[3]/160) for q_ in COEURS.values() for k in q_[3]]+[('puits', q_[0], q_[1]) for q_ in COEURS.values() if q_[4] and q_[4][0][0] in ('fontaine', 'ourse')]+[('embuscade', *q) for q in EMBUSCADES]+[('barque'+q[2], *q[:2]) for q in BARQUES]+[('garde', *q) for q in GARDES_G]]+[(q[2], 'poste', q) for q in POSTES]
    for nom, p, g, arches in MURS:
        biais = [z for q in g for z in [pan_biais(p, q)] if z]; bouts = [k for z in biais for k in z]
        for (a, b_), (c, d_) in zip(p, p[1:]):
            if ((a, b_), (c, d_)) in biais: continue
            trous = [q for q in g if min(a, c) <= q[0] <= max(a, c) and min(b_, d_) <= q[1] <= max(b_, d_) and (a == c or b_ == d_)]; L_ = math.hypot(c-a, d_-b_); u = ((c-a)/L_, (d_-b_)/L_); k0 = 0.
            for k in sorted((q[0]-a)*u[0]+(q[1]-b_)*u[1] for q in trous)+[L_+.9]:
                k1 = min(L_, k-.9)
                if k1 > k0+.1: q0, q1 = (a+u[0]*k0, b_+u[1]*k0), (a+u[0]*k1, b_+u[1]*k1); file.append((max(q0[1], q1[1]), 'mur', (*q0, *q1)))
                k0 = k+.9
        for q in p[:-1] if p[0] == p[-1] else p:
            if q not in g and q not in bouts and not rentrant(p, q): file.append((q[1]+.05, 'tourelle', q))
        for q in g: z = pan_biais(p, q); file.append((q[1]+.1, 'porte', (q, p)) if not z else (max(z[0][1], z[1][1])+.06, 'biais', z))
        for q in arches: file.append((q[1]+.1, 'arche', q))
    lieu = {q['nom']: q for q in B}; file += [(max(lieu[a]['y'], lieu[c]['y'])-.4, 'corde', (lieu[a], lieu[c])) for a, c in PASSERELLES]
    for _, sorte, q in sorted(file, key=lambda f: f[0]):
        if sorte == 'arbre':
            x, y, r_, k = q
            if k == 'sapin': bloc(x-.05, y-.2, x+.05, y+.06, '4a2c18'); [poly([(x-r_*w_, y-h_), (x, y-h_-r_*1.5), (x+r_*w_, y-h_)], c_) for w_, h_, c_ in ((1.05, .08, '24523a'), (.8, r_*.95, '2f6646'))]; continue
            if k == 'mort': [d.line((*t(x, y), *t(x+dx, y-dy)), fill=noir, width=max(2, round(.13*e))) or d.line((*t(x, y), *t(x+dx, y-dy)), fill=hx('8a7a6a'), width=max(1, round(.06*e))) for dx, dy in ((0, .75), (-.28, .62), (.3, .5))]; continue
            if k in ('ronce', 'haie'): f, cl = ('2a3a1e', '4a5a2a') if k == 'ronce' else ('2f6a24', '4f9236'); rond(x, y-r_*.6, r_, f); a, b_ = t(x+r_*.15, y-r_*.85); z = r_*.4*e; d.ellipse((a-z, b_-z, a+z, b_+z), fill=hx(cl)); k == 'ronce' and d.rectangle((a-z*1.2, b_+z*.6, a-z*.7, b_+z*1.1), fill=hx('c03a4a')); continue
            if k == 'buisson': r_ *= .6; k = 'pre'
            f, cl = {'noire': ('16382a', '24523a'), 'nord': ('2a5c3a', '3c7848'), 'chenes': ('3c7a2c', '58983a'), 'bois': ('387430', '52923e'), 'pre': ('4a8a34', '68a844')}[k]; rond(x, y-r_*.6, r_, f); a, b_ = t(x+r_*.18, y-r_*.85); z = r_*.45*e; d.ellipse((a-z, b_-z, a+z, b_+z), fill=hx(cl))
        elif sorte == 'poste': poste(q, bloc, poly, rond, d, t, e, noir)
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
        elif sorte == 'biais':      # la porte de trois quarts : une tour à chaque bout, l'arc entre les deux
            (a, b_), (c, d_) = sorted(q); m = lambda k, h: (a+(c-a)*k, b_+(d_-b_)*k+.24-h); poly([m(0, .85), m(1, .85), m(1, 1.35), m(0, 1.35)], 'c9c2b4'); poly([m(0, 0), m(.16, 0), m(.16, .4), m(.3, .62), m(.7, .62), m(.84, .4), m(.84, 0), m(1, 0), m(1, .85), m(0, .85)], '7c756a')
            for k in (.26, .38, .5, .62, .74): d.line((*t(*m(k, .62)), *t(*m(k, .36))), fill=hx('3a4456'), width=max(1, round(.07*e)))
            for x, y in sorted(q, key=lambda k: k[1]): bloc(x-.34, y-1.2, x+.34, y+.36, '8a8276'); bloc(x-.4, y-1.6, x+.4, y-1, 'e2b23c')
        elif sorte == 'arche': x, y = q; bloc(x-1.25, y-1, x-.75, y+.35, '8a8276'); bloc(x+.75, y-1, x+1.25, y+.35, '8a8276'); bloc(x-.75, y-.3, x+.75, y+.28, '1d4a66'); [bloc(x-.62+k*.3, y-.3, x-.56+k*.3, y+.28, '3c3a40', hx('3c3a40')) for k in range(5)]
        elif sorte == 'ecueil': x, y, s_ = q; r_ = {'grand': .34, 'dent': .24, 'moyen': .24, 'plat': .22}.get(s_, .14); rond(x, y, r_*1.4, '7cbcd6', hx('7cbcd6')); poly([(x-r_, y+r_*.5), (x-r_*.6, y-r_*.8), (x+r_*.4, y-r_), (x+r_, y+r_*.4)], '6c707c')
        elif sorte == 'bat': batiment(q, d, t, e, bloc, poly, rond)
        elif sorte == 'tour':
            s_, _, x, y = q
            if s_ == 'phare': bloc(x-.3, y-1.7, x+.3, y+.2, 'f0ece4'); bloc(x-.3, y-1.1, x+.3, y-.7, 'c8483a'); rond(x, y-1.9, .3, 'ffd860')
            elif s_ == 'guet': bloc(x-.42, y-1.2, x+.42, y+.3, '9a8f80'); poly([(x-.6, y-1.1), (x, y-1.8), (x+.6, y-1.1)], '6b4a2c')
            elif s_ == 'geant': bloc(x-.42, y-1.5, x+.42, y+.3, '6b4a2c'); [rond(x+a, y-b_, r_, c_) for a, b_, r_, c_ in ((-.95, 1.7, .95, '2f6a28'), (.95, 1.75, .95, '3a7a30'), (0, 2.5, 1.15, '448a36'))]; rond(x+.3, y-2.75, .5, '6aae4c', hx('6aae4c')); bloc(x-.75, y-1.35, x+.75, y-1.1, 'b98a4a')
            elif s_ == 'arbre': bloc(x-.16, y-1, x+.16, y+.2, '6b4a2c'); rond(x, y-1.4, .75, '24502c'); bloc(x-.45, y-1.1, x+.45, y-.85, 'b98a4a')
            elif s_[:2] == 'b_':      # un guet des bandits : le même dessin que partout, en plus grand
                G_ = 1.5; z2 = lambda a, b_: (x+(a-x)*G_, y+(b_-y)*G_); poste(('guet', x, y, s_[2:]), lambda a, b_, c, d_, f, o=noir: bloc(*z2(a, b_), *z2(c, d_), f, o), lambda p, f, o=noir: poly([z2(*k) for k in p], f, o), lambda a, b_, r_, f, o=noir: rond(*z2(a, b_), r_*G_, f, o), d, lambda a, b_: t(*z2(a, b_)), e, noir)
            else: poly([(x-.6, y+.2), (x-.35, y-1), (x+.3, y-1.2), (x+.65, y+.2)], '9a968e')
        else:
            s_, x, y = q
            if s_ == 'puits': rond(x, y, .3, '9a968e'); rond(x, y, .17, '3a93b8')
            elif s_[:6] == 'barque': k = CAP[s_[6:]]; poly([(x+k[0]*a-k[1]*b_, y+k[1]*a+k[0]*b_) for a, b_ in ((-.38, -.09), (.12, -.12), (.4, 0), (.12, .12), (-.38, .09))], '8f5c30')
            elif s_ == 'embuscade': [d.line((*t(x-.3*k, y-.3), *t(x+.3*k, y+.3)), fill=c_, width=w_) for c_, w_ in ((noir, 5*tr), (hx('ff4a3a'), 3*tr)) for k in (-1, 1)]
            elif s_ == 'etal': bloc(x-.4, y-.35, x+.4, y+.2, 'a8743c'); bloc(x-.45, y-.5, x+.45, y-.15, 'd8b24a')
            elif s_ == 'garde': bloc(x-.16, y-.42, x+.16, y+.14, 'b98a3a'); rond(x, y-.55, .19, 'e8c09a'); bloc(x-.2, y-.8, x+.2, y-.58, '9aa2a8'); d.line((*t(x+.3, y+.18), *t(x+.3, y-1.05)), fill=noir, width=max(3, round(.13*e))); d.line((*t(x+.3, y+.15), *t(x+.3, y-1)), fill=hx('c9a060'), width=max(1, round(.06*e))); poly([(x+.2, y-1), (x+.3, y-1.3), (x+.4, y-1)], 'd8dde0')
            elif s_ == 'feu': rond(x, y, .3, '5a5650'); rond(x, y-.05, .17, 'ff9a30')
            elif s_ == 'epave': poly([(x-.7, y), (x-.4, y+.35), (x+.5, y+.35), (x+.8, y-.1)], '6b4a2c')
            elif s_ == 'antre': rond(x, y, .42, '4a4644'); rond(x, y+.05, .26, '0c0608'); a, b_ = t(x, y+.02); z = max(1, .05*e); [d.rectangle((a+k*.11*e-z, b_-z, a+k*.11*e+z, b_+z), fill=hx('ff4030')) for k in (-1, 1)]
            elif s_ == 'jardin': bloc(x-.88, y-.75, x+.88, y+.75, '4c8c3a'); [rond(x+dx, y+dy, .2, c_) for dx, dy, c_ in ((-.6, -.4, 'e86a8a'), (.6, -.4, 'e86a8a'), (-.6, .4, 'f0d050'), (.6, .4, 'f0d050'))]; rond(x, y, .28, '3a93b8')
            elif s_ == 'exercice': bloc(x-.7, y-.6, x+.7, y+.6, 'c8a870'); [d.line((*t(x+dx, y-.3), *t(x+dx, y+.3)), fill=hx('5a3a20'), width=2*tr) for dx in (-.35, 0, .35)]
    if noms: ecrire(im, x0, y0, x1, y1, e, noms)
    return im
def poste(q, bloc, poly, rond, d, t, e, noir):
    s_, x, y, nat = q; roche = lambda x, y, g, c='9a968e': poly([(x-g, y+.12), (x-g*.7, y-g*.7), (x+g*.2, y-g), (x+g, y+.12)], c)
    if s_ == 'guet':
        if nat in ('foret', 'eau', 'pre', 'noire'):
            bloc(x-.09, y-.75, x+.09, y+.1, '6b4a2c')
            if nat == 'foret': [poly([(x-w_, y-h_), (x, y-h_-.62), (x+w_, y-h_)], c_) for w_, h_, c_ in ((.55, .6, '24523a'), (.42, .95, '2f6646'))]
            elif nat == 'noire': [d.line((*t(x, y-.5), *t(x+a, y-1.35)), fill=hx('8a7a6a'), width=max(2, round(.1*e))) for a in (-.35, .05, .4)]
            else: rond(x, y-1, .5, '5a8a3a' if nat == 'pre' else '7a9a4a')
            bloc(x-.42, y-.72, x+.42, y-.52, 'b98a4a')
        else: roche(x, y, .62); roche(x+.25, y-.3, .4, 'b8b4ac')
        z = 1.75 if nat not in ('roche', 'corde', 'greve') else 1.3; d.line((*t(x+.3, y-.6), *t(x+.3, y-z)), fill=noir, width=max(1, round(.07*e))); poly([(x+.3, y-z), (x+.75, y-z+.17), (x+.3, y-z+.34)], 'ff9a30')
    else:
        if nat == 'foret': bloc(x-.5, y-.14, x+.5, y+.12, '7a5230'); [rond(x+a, y-.2, .2, '3c7848') for a in (-.4, .4)]
        elif nat in ('roche', 'corde'): roche(x-.3, y, .3); roche(x+.32, y, .32); bloc(x-.1, y-.25, x+.1, y+.1, '1a1412')
        elif nat == 'eau': [d.line((*t(x+a, y+.12), *t(x+a*1.15, y-.55)), fill=hx('5f7a2c' if k % 2 else '9aaa4c'), width=max(2, round(.09*e))) for k, a in enumerate((-.45, -.3, -.15, 0, .15, .3, .45))]
        elif nat == 'greve': poly([(x-.6, y+.12), (x-.4, y-.32), (x+.4, y-.32), (x+.6, y+.12)], '7a5230'); bloc(x-.13, y-.12, x+.13, y+.12, '1a1412')
        elif nat == 'noire': bloc(x-.3, y-.42, x+.3, y+.12, '5a4632'); rond(x, y-.1, .16, '120c0a'); rond(x, y-.42, .28, '8a7258')
        else: poly([(x-.5, y+.12), (x-.3, y-.42), (x+.3, y-.42), (x+.5, y+.12)], 'd8b24a'); bloc(x-.1, y-.12, x+.1, y+.12, '1a1412')
        poly([(x-.13, y-.95), (x+.13, y-.95), (x, y-.65)], 'ff4a3a')
def batiment(b_, d, t, e, bloc, poly, rond):
    x0, y0, x1, y1 = emprise(b_); s, (to, ac) = b_['sorte'], TOIT[b_['ou']]; w, h = x1-x0, y1-y0; cx = (x0+x1)/2; f = y0+h*.6; px, py = porte(b_)
    if s == 'maison':      # la place réservée, puis la maison à son stade
        n_ = b_['nom'].replace('Maison ', '').split(' (dans')[0]; st = STADES.get(n_, 1); larg = {1: 1.2, 2: 1.45, 3: 1.7}[st]*w/MAXI; d.rectangle((*t(x0, y0+.1), *t(x1, y1+.02)), fill=hx('8a7a4c')); d.rectangle((*t(x0+.05, y0+.15), *t(x1-.05, y1-.03)), fill=hx('9c8a58'))
        [bloc(x-.05, y-.16, x+.05, y+.04, 'c89a5a') for x in (x0+.05, x1-.05) for y in (y0+.16, y1)]; x0, x1 = (x1-larg, x1) if b_['porte'] == 'e' else (x0, x0+larg) if b_['porte'] == 'o' else (cx-larg/2, cx+larg/2); w = larg
    def maison(x0, y0, x1, y1, to=to, mur='d8c8a4', cr=1): f = y0+(y1-y0)*.58; bloc(x0, f, x1, y1, mur); bloc(x0-.08, y0, x1+.08, f, to); d.line((*t(x0-.08, (y0+f)/2), *t(x1+.08, (y0+f)/2)), fill=hx(ac), width=max(1, round(.07*e)))
    if s == 'ruine':
        c_ = 'a39b8c'; bloc(x0, y0+.2, x1, y1, '6a6458'); bloc(x0, y0, x0+.18, y1, c_); bloc(x1-.18, y0+h*.4, x1, y1, c_); poly([(x0, y0+h*.35), (x0, y0-.1), (x0+w*.3, y0+.05), (x0+w*.5, y0+.25), (x0+w*.75, y0+.12), (x1, y0+h*.45), (x1, y0+h*.6), (x0, y0+h*.6)], c_); bloc(cx-.18, y1-h*.35, cx+.18, y1, '1a1412'); rond(x0+w*.8, y1-.05, .16, '4a7a34')
        if w > 1.5: bloc(x0-.1, y0-1, x0+.5, y0+h*.6, 'b8b0a0'); poly([(x0-.1, y0-1), (x0+.1, y0-1.35), (x0+.5, y0-.8), (x0+.5, y0-.7), (x0-.1, y0-.7)], c_)
        return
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
    elif s == 'escorte': maison(x0, y0, x1, y1); bloc(x1-.5, y0-.7, x1+.05, y1, 'e8dcc0'); poly([(x1-.65, y0-.6), (x1-.22, y0-1.25), (x1+.2, y0-.6)], to); poly([(x0+.2, y1-.42), (x0+.55, y1-.42), (x0+.55, y1-.2), (x0+.37, y1-.05), (x0+.2, y1-.2)], '9aa2a8')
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
    if 'vendre' in b_['nom'] or b_['nom'] == 'Maison vide': bloc(x1-.36, y1-.36, x1+.02, y1-.1, 'f4e6b0')
    if s == 'chateau': bloc(cx-.4, y1-1, cx+.4, y1, '3a2010')
GRANDS = [('LE ROYAUME DES MONTAGNES', 47.4, 1.2, 3), ('LE ROYAUME PORTUAIRE', 20.8, 73.4, 3), ('LE ROYAUME DES PLAINES', 101.4, 44, 3), ('LA PLACE FORTE DU ROI', 103.2, 52.4, 2), ('LE ROCHER DE LA GUILDE', 54.2, 66.1, 2), ('LA FORÊT NOIRE', 50, 80.6, 2), ('LA COLLINE DU LAC', 36.8, 31.4, 2), ('LA FORÊT DU NORD', 37.6, 46.4, 2), ('LE BOIS', 53, 43.8, 2), ('LE VILLAGE ABANDONNÉ', 63.6, 47.6, 2), ('LE BOIS DES PLAINES', 70.4, 58.2, 2), ('LE MARAIS', 42.2, 61, 2), ('LE PAYS DE DUN', 58.6, 24.3, 2), ('LE CAMP DU LAC', 38, 42.9, 2), ('LE CAMP DE LA FORÊT', 55.4, 72.9, 2), ('LES ALPAGES', 29.4, 11.4, 2), ('LA CARRIÈRE', 66.4, 5, 2), ("LA PLAGE D'ARRIVÉE", 91.6, 78.6, 2)]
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
    L = [('r3', 'la route : pierre, bois et fer'), ('r2', 'le chemin : bois et pierre'), ('r1', 'le sentier de terre'), ('embuscade', 'une embuscade possible'), ('guet', 'un guet : deux par trajet'), ('cachette', 'une cachette, selon le lieu'), ('roc', 'des rochers'), ('ronce', 'des ronces'), ('haie', 'une haie'), ('marche', 'une marche de terre'), ('paroi', 'une paroi : on ne passe pas'), ('escalier', 'un escalier'), ('pente', 'une pente'), ('vide', 'une maison à vendre'), ('antre', 'un antre'), ('pierre', 'la pierre'), ('mouton', 'les moutons'), ('ail', "l'ail des ours"), ('lin', 'le lin'), ('chene', 'les chênes à couper'), ('ble', 'le blé'), ('fer', 'le fer'), ('poisson', 'la pêche')]
    d = ImageDraw.Draw(im); x, y = im.width-470, 30; d.rectangle((x, y, x+440, y+len(L)*23+20), fill=hx('16303f'), outline=hx('e2b23c'), width=3); noir = hx('140c0a')
    for i, (k, t) in enumerate(L):
        u, v = x+38, y+22+i*23
        if k[0] == 'r' and k[1].isdigit(): d.rectangle((u-22, v-(4 if k == 'r1' else 7), u+22, v+(4 if k == 'r1' else 7)), fill=hx({'r3': 'cfc8ba', 'r2': 'c0935a', 'r1': 'a67c4c'}[k]), outline=None if k == 'r1' else hx({'r3': '3c3a40', 'r2': '6e4a28'}[k]), width=2)
        elif k == 'embuscade': [d.line((u-7*q, v-7, u+7*q, v+7), fill=hx('ff4a3a'), width=4) for q in (-1, 1)]
        elif k == 'guet': d.line((u-5, v+9, u-5, v-9), fill=noir, width=3); d.polygon([(u-4, v-9), (u+9, v-4), (u-4, v+1)], fill=hx('ff9a30'), outline=noir)
        elif k == 'cachette': d.polygon([(u-8, v-6), (u+8, v-6), (u, v+7)], fill=hx('ff4a3a'), outline=noir)
        elif k == 'roc': d.polygon([(u-11, v+7), (u-6, v-5), (u+4, v-8), (u+11, v+7)], fill=hx('a5a29c'), outline=noir)
        elif k in ('ronce', 'haie'): [d.ellipse((u+q-6, v-6, u+q+6, v+6), fill=hx('2a3a1e' if k == 'ronce' else '3f8a2e'), outline=noir) for q in (-9, 0, 9)]; k == 'ronce' and [d.rectangle((u+q, v, u+q+2, v+2), fill=hx('c03a4a')) for q in (-9, 1, 9)]
        elif k == 'marche': d.rectangle((u-20, v-6, u+20, v+7), fill=hx('7a644c'), outline=noir); d.rectangle((u-19, v-5, u+19, v-2), fill=hx('96b25c'))
        elif k == 'paroi': d.rectangle((u-20, v-8, u+20, v+9), fill=hx('8d8a86'), outline=noir); d.rectangle((u-19, v-8, u+19, v-5), fill=hx('cfd69a')); d.rectangle((u-19, v+4, u+19, v+8), fill=hx('6b6864'))
        elif k in ('escalier', 'pente'): c1, c2, m = ('dcc79c', '8a6c46', 4) if k == 'escalier' else ('d8d0c0', 'a39a8a', 6); d.rectangle((u-9, v-10, u+9, v+10), fill=hx(c1), outline=noir); [d.rectangle((u-8, w, u+8, w+1), fill=hx(c2)) for w in range(v-8, v+9, m)]
        elif k == 'vide': d.rectangle((u-10, v-1, u+10, v+9), fill=hx('d8c8a4'), outline=noir); d.rectangle((u-12, v-9, u+12, v), fill=hx('8a6a48'), outline=noir); d.rectangle((u+4, v+2, u+13, v+8), fill=hx('f4e6b0'), outline=noir)
        elif k == 'antre': d.ellipse((u-9, v-9, u+9, v+9), fill=hx('0c0608'), outline=hx('6a6462'), width=3); [d.rectangle((u+q-1, v-1, u+q+1, v+1), fill=hx('ff4030')) for q in (-3, 3)]
        elif k == 'chene': d.ellipse((u-10, v-10, u+10, v+10), fill=hx('4a7a24'), outline=noir); d.ellipse((u-4, v-4, u+4, v+4), fill=hx('d08a3a'))
        elif k == 'mouton': d.ellipse((u-7, v-6, u+6, v+6), fill=hx('ffffff'), outline=noir); d.ellipse((u+3, v-4, u+9, v+3), fill=hx('3a3230'))
        else: d.polygon([(u, v-7), (u+7, v), (u, v+7), (u-7, v)], fill=hx(RES[k][0]), outline=noir)
        c = Image.new('RGBA', (230, 14)); LE.ecrit(c, 1, 2, t, (255, 244, 214, 255), gras=True); c = c.resize((460, 28), Image.NEAREST); im.alpha_composite(c.crop((0, 0, 372, 28)), (x+72, v-13))
NATURES = [(24.2, 27.1, 'Dans la forêt : un tronc couché'), (67.6, 22.6, 'Dans les gorges : une faille'), (19.9, 35, "À l'étang : les roseaux"), (73.6, 31.1, 'Au pont de corde : une faille'), (75.6, 24.6, 'Sur la grève : une coque retournée'), (47.6, 70.4, 'Dans la forêt noire : une souche creuse')]
def titre_(P__, u, v, w, t, c=(255, 236, 170, 255)): c_ = Image.new('RGBA', (w//2, 15)); LE.ecrit(c_, 3, 3, t, c, gras=True); P__.alpha_composite(c_.resize((c_.width*2, 30), Image.NEAREST), (u, v))
def planche_embuscades(S):
    """une image par trajet : les deux chemins, les deux guets, les sentiers de la bande"""
    e, W = 34, 1400; ims = []
    for nom, bande, feu, rue, det, fourches, guets, (x0, y0, x1, y1) in TRAJETS:
        im = dessine(x0, y0, x1, y1, e, 0, res=False, S=S); d = ImageDraw.Draw(im); t = lambda q: ((q[0]-x0)*e, (q[1]-y0)*e); L = [t(q) for q in echantillon(RUE[rue][1], .1)]; M_ = [t(q) for q in echantillon(RUE[det][1], .1)]
        def ligne(q, c, w, plein, vide):
            m = max(1, round(plein+vide))
            for w_, c_ in ((w+4, (20, 12, 10, 255)), (w, c)):
                for k in range(0, len(q)-1, m): d.line(q[k:k+max(2, round(plein))], fill=c_, width=w_, joint='curve')
        ligne(L, (255, 255, 255, 255), 8, 9, 6); ligne(M_, (255, 214, 60, 255), 8, 9, 6)
        for b_, _, p, _ in PISTES:
            if b_ == bande: ligne([t(q) for q in echantillon(p, .1)], (255, 74, 58, 255), 5, 4, 4)
        for (a, b_), (_, n, x, y) in zip(fourches, guets):
            ligne([t(q) for q in echantillon([(x, y-1.2), (a, b_)], .1)], (120, 240, 255, 255), 3, 3, 3); u, v = t((a, b_)); [d.ellipse((u-z, v-z, u+z, v+z), outline=c, width=w) for z, c, w in ((22, (20, 12, 10, 255), 10), (20, (120, 240, 255, 255), 5))]
        for n_, x, y, _ in EMB:
            if n_ in (rue, det): u, v = t((x, y)); [d.line((u-11*k, v-11, u+11*k, v+11), fill=c, width=w) for c, w in (((20, 12, 10, 255), 11), ((255, 74, 58, 255), 6)) for k in (-1, 1)]
        ims.append((nom+' : '+bande, im))
    a, b_, c = (i for _, i in ims); w = a.width+12+b_.width; P__ = Image.new('RGBA', (w, 144+36+max(a.height, b_.height)+42+c.height), hx('16303f')); d = ImageDraw.Draw(P__)
    for k, (co, t_) in enumerate((((255, 255, 255, 255), 'le premier chemin'), ((255, 214, 60, 255), 'le deuxième chemin'), ((255, 74, 58, 255), 'les sentiers de la bande, du feu de camp aux guets et aux cachettes'), ((120, 240, 255, 255), 'ce que voit chaque guet : là où les deux chemins se séparent'))): [d.rectangle((16+q*22, 20+k*32, 30+q*22, 28+k*32), fill=co) for q in range(3)]; titre_(P__, 88, 8+k*32, w-90, t_, (255, 244, 214, 255))
    for (n, im), u, v in zip(ims, (0, a.width+12, 0), (144, 144, 144+36+max(a.height, b_.height)+6)): titre_(P__, u+4, v+4, im.width-8, n); P__.paste(im, (u, v+36))
    return P__
def planche_cachettes(S):
    e, w, h = 44, 12, 9; W, H = round(w*e), round(h*e)+30; P__ = Image.new('RGBA', (W*3+24, (H+12)*2-12), hx('16303f'))
    for k, (x, y, titre) in enumerate(NATURES): im = dessine(x-w/2, y-h/2, x+w/2, y+h/2, e, 0, S=S); u, v = (k % 3)*(W+12), (k//3)*(H+12); P__.paste(im, (u, v+30)); titre_(P__, u, v, W, titre)
    return P__
aimante(); droits(); aimante_portes(); aimante_passages(); droits_etages(); postes(); passages()
def toutes_places_(e=20): C = Champ(10, -5, 111, 87, 20); C.pur = ~elargi((~C.eau)|C.quai, 5); return toutes_places(C)
VUES = {'ile': (10, -5, 111, 87, 20, 1), 'plaines': (72, 40, 111, 80, 40, 2), 'montagnes': (28, -4, 72, 25, 40, 2), 'port': (11, 48, 48, 77, 40, 2), 'comptoir': (44, 48, 65.5, 69.5, 52, 2), 'camps': (26, 22, 66, 48, 36, 2), 'foret': (34, 68, 76, 87, 40, 2), 'bois': (47, 33, 72, 50, 48, 2)}
if __name__ == '__main__' and sys.argv[1:2] != ['controle']:
    S = toutes_places_()
    if sys.argv[1:2] == ['embuscades']: planche_embuscades(S).save(ART+'/plan/embuscades.png'); print('embuscades')
    elif sys.argv[1:2] == ['cachettes']: planche_cachettes(S).save(ART+'/plan/cachettes.png'); print('cachettes')
    elif sys.argv[1:2] == ['vue']: dessine(*map(float, sys.argv[3:7]), int(sys.argv[7]), S=S).save(sys.argv[2])
    else:
        for n, (a, b_, c, d_, e, k) in VUES.items():
            if not sys.argv[1:] or n in sys.argv[1:]: dessine(a, b_, c, d_, e, k, S=S).save(ART+f'/plan/{n}.png'); print(n)
def exporte(S):
    pt = lambda p: [list(q) for q in p]; z = lambda t, n, p: dict(type=t, nom=n, forme=pt(p))
    json.dump(dict(_lisez_moi="Le plan de la nouvelle île (v0.4), écrit par scripts/dessin/plan.py, dans les coordonnées de docs/donnees/cartes/carte.json. Le jeu ne le lit pas.", depart=[88.6, 73.4], contour=pt(COTE), ilot=pt(ILOT), digue=pt(MOLE), lacs=[dict(nom=n, forme=pt(p)) for n, p in LACS.items()], rivieres=[dict(nom=n, largeur=l, points=pt(p)) for n, (l, p) in RIV.items()],
        zones=[z('montagne', 'les Monts Brumeux', MONT)]+[z('foret', n, p) for _, n, p in FORETS]+[z('marais', 'le marais', MARAIS), z('prairie', 'le Pays de Dun', PATURE), z('ville', 'la ville des montagnes', VILLE), z('carriere', 'la carrière', CARRIERE)]+[z('prairie', 'les alpages', p) for p in PRES]+[z('plage', n, p) for n, p in PLAGES]+[z('champs', None, p) for p in CHAMPS],
        chemins=[dict(niveau={3: 'route', 2: 'chemin', 1: 'sentier'}[n], nom=nom, points=pt(p)) for n, nom, p in R], ponts=[dict(zip(('x', 'y', 'longueur', 'largeur', 'sens', 'nom'), q)) for q in PONTS], murailles=[dict(nom=n, points=pt(p), portes=pt(g), arches=pt(a)) for n, p, g, a in MURS], quais=pt(QUAIS), places=[dict(nom=n, x0=a, y0=b_, x1=c, y1=d) for n, a, b_, c, d in PLACES],
        batiments=B, tours=pt(TOURS), objets=pt(OBJETS), barques=pt(BARQUES), embuscades=pt(EMBUSCADES), passerelles=pt(PASSERELLES), postes=pt(POSTES), ruisseaux=pt(RUISSEAUX), mares=pt(MARES), etages=[dict(nom=a, niveau=b_, hauteur=c, matiere=d, forme=pt(f)) for a, b_, c, d, _, f in ETAGES], ecueils=[list(q[:3]) for q in ECUEILS]+[[x, y, s_] for x, y, _, s_ in EBOULIS], passages=[dict(x=q['x'], y=q['y'], sorte='pente' if q['pente'] else 'escalier', chemin=q['nom'], de=q['de'], a=q['a']) for q in PASSAGES], marches=pt(FALAISES), haies=pt(HAIES), vallons=pt(VALLONS), recoltes={k: [list(q) for _, p in v for q in p] for k, v in S.items()}), open(ART+'/plan/ile.json', 'w'), ensure_ascii=False, indent=0)
if __name__ == '__main__' and sys.argv[1:2] == ['controle']:
    S, E = controle(); exporte(S); print({k: [len(p) for _, p in v] for k, v in S.items()}); print(len(PASSAGES), 'passages :', sum(q['pente'] for q in PASSAGES), 'pentes,', sum(not q['pente'] for q in PASSAGES), 'escaliers ;', ', '.join(f"{q[0]} {sum(q[0] in k['sur'] for k in PASSAGES)}" for q in ETAGES)); print(len(E), 'défauts'); [print(' -', e) for e in E]
