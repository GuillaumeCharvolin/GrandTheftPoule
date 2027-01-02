"""Le port, vu d'ensemble (R, 2/1/2027 : « faut que les bateaux puissent aller à la mer »).
Le ponton qui descend longe le marché ; chaque bateau a sa proue vers l'ouest et de l'eau libre devant lui. Le marché, validé, n'est pas touché.
python3 port_plan.py <dossier des fonds f{i}{j}.png> <png>"""
import sys; sys.dont_write_bytecode = True
import os, glob, pickle, numpy as np, galion as G
from PIL import Image
from multiprocessing import Pool
from navires_port import TOUT
import port_taverne, port_herbo, port_cachot, port_galion, port_dortoir, port_directions as PD, port_idees as PI, barques as BA
NORD = 400      # combien de mer on ajoute au-dessus des carreaux (fn0.png et fn1.png, y 49 à 55)
BORD = 2992
# où poser chacun : (x, y) du haut de son ponton, et de combien descendre le dessin pour que l'eau de la coque s'arrête au bord des planches
LIEUX = dict(palais=(817, 2262, 17), taverne=(2836, 546, -5), dortoir=(2420, 1412, -9), herboristerie=(2760, 2476, -10), cachot=(1950, 546, 6))
PONTONS = [(880, 1416, BORD, 1592), (1500, 1560, 1660, 2420), (100, 2260, 1660, 2420), (1420, 540, 3290, 650), (2250, 2470, 3330, 2566)]
def fait(n):
    """le bateau, gardé dans /tmp tant que les fichiers du port n'ont pas changé"""
    t = max(os.path.getmtime(f) for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '*port*.py')) if 'plan' not in f); c = f'/tmp/port-{n}-{int(t)}.pkl'
    if not os.path.exists(c): pickle.dump(TOUT[n](), open(c, 'wb'))
    return pickle.load(open(c, 'rb'))
# la passerelle de chacun : elle seule passe devant le ponton (son milieu, sa demi-largeur, avec son ombre)
PASSES = dict(palais=(-20, 27), taverne=(-14, 37), dortoir=(0, 28), herboristerie=(12, 20), cachot=(-16, 31))
def pas(p, im, ox, oy, x, y, c, l):
    if l: q = im.crop((round(ox+c-l), round(oy-60), round(ox+c+l), im.height)); q.paste((0, 0, 0, 0), (0, 0, q.width, 60-11-4)); p.L.append((y+12, q, round(x+c-l), round(y-60)))
def pontons(p, R):
    """comme `Port.pontons`, mais chaque ponton est une image qui se range avec les bateaux : la coque passe derrière lui"""
    import ponts as PO; from masse import Masse
    a, b, c, e = min(q[0] for q in R)-40, min(q[1] for q in R)-40, max(q[2] for q in R)+40, max(q[3] for q in R)+40; m = Masse(a, b, c, e); PO.ponton(m, R); im, _, sol = m.rend(); a_ = np.array(p.im); f = a_[m.y:m.y+m.h, m.x:m.x+m.w]; f[sol, :3] = (f[sol, :3]*.62).astype(np.uint8); p.im = Image.fromarray(a_)
    for x0, y0, x1, y1 in R: k = (max(a, x0-12), y0-34, min(c, x1+12), y1+16); p.L.append((y0+10, im.crop((k[0]-m.x, k[1]-m.y, k[2]-m.x, k[3]-m.y)).convert('RGBA'), k[0], k[1]))
def port(d):
    with Pool(4) as q: D = dict(zip(LIEUX, q.map(fait, LIEUX, 1)))      # chaque bateau à part, en même temps
    p = PI.Port(d); N = NORD; o = Image.new('RGBA', (p.im.width, p.im.height+N)); [o.paste(Image.open(f'{d}/fn{k}.png'), (k*2080, N-960)) for k in (0, 1)]; o.paste(p.im, (0, N)); p.im = o; f = np.array(o); R = [(a, b+N, c, e+N) for a, b, c, e in PONTONS]
    R_ = R+[None]
    def barque(x, y): q = BA.barque('s', 0); p.im.alpha_composite(q[0].convert('RGBA'), (x-q[1], y+N-q[2]))
    for x0, y0, x1, y1 in PONTONS:
        if x1-x0 > y1-y0 and x1 in (BORD, 1660):
            for x in range(x0+70, min(x1, 2800)-40, 150): barque(x, y1-30)
    pontons(p, R_[:-1]); t = PI.phare(); G.ecume_g(t[0], t[1], t[2], None, 300); p.met(t, 1250, 1408+N)
    for n, (x, y, z) in LIEUX.items():
        im, ox, oy = D[n]; b = im.getbbox(); print(n, 'x', x-ox+b[0], x-ox+b[2], 'y', y-oy+z+b[1], y-oy+z+b[3]); q = (im, ox, oy-z); p.met(q, x, y+N); pas(p, im, ox, oy-z, x, y+N, *PASSES.get(n, (0, 0)))
    for x, y, n, g in ((880, 700, 'grand', 0), (800, 745, 'moyen', 2), (640, 860, 'petit', 4)): p.ecueil(x-120, y+N, n, g)
    p.barques([(x, y+N, c) for x, y, c in [(420, 2500, 's'), (1180, 2500, 's'), (1900, 1672, 's'), (2500, 1672, 's'), (3100, 730, 's'), (3060, 2646, 's'), (1740, 730, 's')]]); [p.piece(PD.VASQUE(), x, 1450+N) for x in (1060, 1440)]
    p.gens([(x, y+N) for x, y in [(2780, 1520), (2450, 1540), (1940, 1500), (1770, 1550), (1240, 1520), (1590, 1800), (1570, 2080), (1300, 2370), (1000, 2390), (400, 2350), (2960, 2530), (2400, 2530), (3190, 2520), (2250, 600), (1700, 620), (2480, 610), (2700, 600), (3000, 625), (3200, 600)]])
    c = slice(1000+N, 2000+N), slice(2996, 3900)
    for y, im, x, yy in sorted(p.L, key=lambda q: q[0]): p.im.alpha_composite(im, (max(0, x), max(0, yy)), (max(0, -x), max(0, -yy)))
    p.L = []; a = np.array(p.im); print('marché changé :', int((a[c] != f[c]).any(-1).sum()))
    return p
def rendu(p):
    N = NORD; return p.fini('Le port', [(t, x, y+N) for t, x, y in (('le palais', 700, 2470), ('le trésor du royaume', 660, 1340), ('la taverne', 2800, 690), ('le dortoir', 2220, 1660), ("l'herboristerie", 2600, 2680), ('le cachot', 2100, 690), ('<  vers le large', 260, 1560))], (0, N-160, 3900, N+2900))
if __name__ == '__main__':
    p = port(sys.argv[1]); N = NORD; d = os.path.dirname(sys.argv[2])
    p.im.convert('RGB').crop((60, 1390+N, 1560, 2450+N)).save(f'{d}/quai-palais.png'); p.im.convert('RGB').crop((2390, 80+N, 3270, 700+N)).save(f'{d}/quai-taverne.png'); rendu(p).convert('RGB').save(sys.argv[2])
