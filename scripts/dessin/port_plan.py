"""Le port, vu d'ensemble (R, 2/1/2027 : « faut que les bateaux puissent aller à la mer »).
Le ponton qui descend longe le marché ; chaque bateau a sa proue vers l'ouest et de l'eau libre devant lui. Le marché, validé, n'est pas touché.
python3 port_plan.py <dossier des fonds f{i}{j}.png> <png>"""
import sys; sys.dont_write_bytecode = True
import os, glob, pickle, numpy as np, galion as G
from multiprocessing import Pool
from navires_port import TOUT
import port_taverne, port_herbo, port_cachot, port_palais, port_dortoir, port_directions as PD, port_idees as PI, barques as BA
BORD = 2992
# où poser chacun : (x, y) du haut de son ponton, et de combien descendre le dessin pour que l'eau de la coque s'arrête au bord des planches (sous la roue, le ponton recule)
LIEUX = dict(palais=(716, 1906, 10), taverne=(2920, 690, -9), dortoir=(2606, 1412, -9), herboristerie=(2440, 2326, -10), cachot=(2400, 3028, 6))
PONTONS = [(1500, 1416, BORD, 1592), (1500, 1560, 1660, 2060), (130, 1900, 1190, 2060), (1150, 1936, 1660, 2060), (2540, 690, 3350, 786), (2850, 1570, 2980, 3118), (2060, 2320, 2880, 2416), (2000, 3022, 2880, 3118)]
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
        if x1-x0 > y1-y0 and x1 != 3350:
            for x in range(x0+70, min(x1, 2800)-40, 150): barque(x, y1-30)
    p.pontons(PONTONS); t = PI.phare(); G.ecume_g(t[0], t[1], t[2], None, 300); p.met(t, 1870, 1408)
    for n, (x, y, z) in LIEUX.items():
        im, ox, oy = D[n]; b = im.getbbox(); print(n, 'x', x-ox+b[0], x-ox+b[2], 'y', y-oy+z+b[1], y-oy+z+b[3]); p.met((im, ox, oy-z), x, y)
    for x, y, n, g in ((1400, 760, 'grand', 0), (1320, 800, 'moyen', 2), (1140, 900, 'petit', 4)): p.ecueil(x, y, n, g)
    p.barques([(420, 2140, 's'), (1180, 2140, 's'), (2780, 1900, 's'), (3100, 870, 's')]); [p.piece(PD.VASQUE(), x, 1450) for x in (1700, 2080)]
    p.gens([(2780, 1520), (2450, 1540), (1940, 1500), (1770, 1550), (1590, 1700), (1570, 1880), (1300, 2000), (900, 2010), (400, 1980), (2910, 1760), (2930, 2080), (2600, 2380), (2200, 2380), (2900, 2640), (2620, 3072), (2200, 3082), (2700, 745), (3000, 750), (3260, 735)])
    a = np.array(p.im); print('marché changé :', int((a[1000:2000, 2996:3900] != f[1000:2000, 2996:3900]).any(-1).sum()), [n for n, (y, i, x, yy) in enumerate(p.L) if x+i.width > 2996 and yy < 2000 and yy+i.height > 1000 and (np.array(i)[max(0, 1000-yy):max(0, 2000-yy), max(0, 2996-x):, 3] > 0).any()])
    return p.fini('Le port', [('le palais', 700, 2120), ('le trésor du royaume', 1870, 1660), ('la taverne', 2900, 850), ('le dortoir', 2606, 1660), ("l'herboristerie", 1780, 2370), ("le cachot", 1810, 3070), ('<  vers le large', 260, 2330)], (0, 200, 3900, 3190))
if __name__ == '__main__': port(sys.argv[1]).convert('RGB').save(sys.argv[2])
