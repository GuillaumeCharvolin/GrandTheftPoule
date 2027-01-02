"""Le port, vu d'ensemble (R, 2/1/2027 : « faut que les bateaux puissent aller à la mer »).
Le ponton qui descend longe le marché ; chaque bateau a sa proue vers l'ouest et de l'eau libre devant lui. Le marché, validé, n'est pas touché.
python3 port_plan.py <dossier des fonds f{i}{j}.png> <png>"""
import sys; sys.dont_write_bytecode = True
import os, glob, pickle, numpy as np, galion as G
from multiprocessing import Pool
from navires_port import TOUT
import port_taverne, port_herbo, port_cachot, port_galion, port_dortoir, port_directions as PD, port_idees as PI, barques as BA
BORD = 2992
# où poser chacun : (x, y) du haut de son ponton, et de combien descendre le dessin pour que l'eau de la coque s'arrête au bord des planches (sous la roue, le ponton recule)
LIEUX = dict(palais=(820, 2502, 0), taverne=(2920, 690, -9), dortoir=(2420, 1412, -9), herboristerie=(2500, 2116, -10), cachot=(2600, 2816, 6))
PONTONS = [(1060, 1416, BORD, 1592), (1500, 1560, 1660, 2660), (130, 2500, 1190, 2660), (1150, 2536, 1660, 2660), (2540, 690, 3350, 786), (2060, 2110, 3350, 2206), (2160, 2810, 3180, 2906)]
def fait(n):
    """le bateau, gardé dans /tmp tant que les fichiers du port n'ont pas changé"""
    t = max(os.path.getmtime(f) for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '*port*.py')) if 'plan' not in f); c = f'/tmp/port-{n}-{int(t)}.pkl'
    if not os.path.exists(c): pickle.dump(TOUT[n](), open(c, 'wb'))
    return pickle.load(open(c, 'rb'))
def port(d):
    with Pool(4) as q: D = dict(zip(LIEUX, q.map(fait, LIEUX, 1)))      # chaque bateau à part, en même temps
    p = PI.Port(d); f = np.array(p.im)
    def barque(x, y): q = BA.barque('s', 0); p.im.alpha_composite(q[0].convert('RGBA'), (x-q[1], y-q[2]))
    for x0, y0, x1, y1 in PONTONS:
        if x1-x0 > y1-y0 and x1 not in (3350, 3180):
            for x in range(x0+70, min(x1, 2800)-40, 150): barque(x, y1-30)
    p.pontons(PONTONS); t = PI.phare(); G.ecume_g(t[0], t[1], t[2], None, 300); p.met(t, 1440, 1408)
    for n, (x, y, z) in LIEUX.items():
        im, ox, oy = D[n]; b = im.getbbox(); print(n, 'x', x-ox+b[0], x-ox+b[2], 'y', y-oy+z+b[1], y-oy+z+b[3]); p.met((im, ox, oy-z), x, y)
    for x, y, n, g in ((880, 700, 'grand', 0), (800, 745, 'moyen', 2), (640, 860, 'petit', 4)): p.ecueil(x, y, n, g)
    p.barques([(420, 2740, 's'), (1180, 2740, 's'), (1900, 1672, 's'), (2500, 1672, 's'), (3100, 870, 's'), (3080, 2290, 's')]); [p.piece(PD.VASQUE(), x, 1450) for x in (1250, 1630)]
    p.gens([(2780, 1520), (2450, 1540), (1940, 1500), (1770, 1550), (1240, 1520), (1590, 1800), (1570, 2180), (1300, 2600), (900, 2610), (400, 2580), (2700, 2170), (2200, 2170), (3120, 2160), (2860, 2860), (2300, 2870), (3080, 2855), (2700, 745), (3000, 750), (3260, 735)])
    a = np.array(p.im); print('marché changé :', int((a[1000:2000, 2996:3900] != f[1000:2000, 2996:3900]).any(-1).sum()), [n for n, (y, i, x, yy) in enumerate(p.L) if x+i.width > 2996 and yy < 2000 and yy+i.height > 1000 and (np.array(i)[max(0, 1000-yy):max(0, 2000-yy), max(0, 2996-x):, 3] > 0).any()])
    return p.fini('Le port', [('le palais', 700, 2720), ('le trésor du royaume', 1260, 1660), ('la taverne', 2900, 850), ('le dortoir', 2220, 1660), ("l'herboristerie", 1900, 2170), ('le cachot', 2000, 2860), ('<  vers le large', 260, 1560)], (0, 200, 3900, 3100))
if __name__ == '__main__': port(sys.argv[1]).convert('RGB').save(sys.argv[2])
