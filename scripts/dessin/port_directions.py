"""Trois directions pour la forme du port (janvier 2027), à taille réelle : le fond est l'île telle qu'elle est (`monde.py`, sans les anciens pontons ni leurs barques), dessus les quais et les navires de `galion.py`.
python3 port_directions.py fond <png> x0 y0 x1 y1 : un carreau du fond ; python3 port_directions.py A|B|C <dossier des carreaux> <png>
Rien ici n'est sur la carte : une fois la direction choisie, c'est `plan.py` qui dira où sont les quais."""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
X0, Y0, U = 12, 55, 160; TX, TY = 4160, 3200
def fond(f, *c):
    import plan as P; P.QUAIS[:] = [q for k, q in enumerate(P.QUAIS) if k == 0 or k >= 11]; P.BARQUES[:] = []; import monde as MO; MO.lieu(*c).rend().convert('RGB').save(f)
if __name__ == '__main__' and sys.argv[1] == 'fond': fond(sys.argv[2], *map(float, sys.argv[3:7])); sys.exit()
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import galion as G, ponts as PO, place as PC, barques as BA, outils, dehors, reserve as RE
from masse import Masse
def carreaux(d):
    o = Image.new('RGBA', (TX, TY)); [o.paste(Image.open(f'{d}/f{i}{j}.png'), (j*2080, i*800)) for i in range(4) for j in range(2)]; return o
class Port:
    def __init__(s, d): s.im = carreaux(d); s.L = []
    def pontons(s, R):
        """R : (x0, y0, x1, y1) en pixels"""
        a, b, c, e = min(q[0] for q in R)-40, min(q[1] for q in R)-40, max(q[2] for q in R)+40, max(q[3] for q in R)+40; m = Masse(a, b, c, e); PO.ponton(m, R); im, prof, sol = m.rend(); a_ = np.array(s.im); f = np.zeros(a_.shape[:2], bool); f[m.y:m.y+m.h, m.x:m.x+m.w] = sol; a_[f, :3] = (a_[f, :3]*.62).astype(np.uint8); s.im = Image.fromarray(a_); s.im.alpha_composite(im, (m.x, m.y))
    def quai(s, x0, y0, x1, y1, coin=70, h=26, cy=None):
        """un quai de pierre, les coins coupés : le sol en écailles de la place, son mur dans l'eau"""
        P = [(x0+coin, y0), (x1-coin, y0), (x1, y0+coin), (x1, y1-coin), (x1-coin, y1), (x0+coin, y1), (x0, y1-coin), (x0, y0+coin)]; m = Image.new('L', s.im.size); ImageDraw.Draw(m).polygon(P, fill=255); m = np.array(m) > 0; a = np.array(s.im); mur = np.zeros_like(m)
        for k in range(1, h): mur[k:] |= m[:-k]
        mur &= ~m; om = np.zeros_like(m); om[h+12:, :-14] = (m)[:-h-12, 14:]; om &= ~m & ~mur; a[om, :3] = (a[om, :3]*.62).astype(np.uint8)
        b = a[..., :3].copy(); c = (slice(y0-4, y1+4), slice(x0-4, x1+4)); t = b[c].copy(); q = PC.ecailles(t, m[c], -4000, -4000, 'port', (4, 4, x1-x0+4, y1-y0+4)); q = t if q is None else q; b[c] = np.asarray(q)[..., :3]; a[m, :3] = b[m]
        Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; dessus = np.zeros_like(m); haut = np.maximum.accumulate(np.where(m, Y, 0), 0); z = h-(Y-haut); import rempart as RP; pier = RP.claire('port', X.astype(float), z.astype(float), 9, 27); a[mur, :3] = np.clip(pier[mur], 0, 255).astype(np.uint8)
        n = G.autour(m | mur) | (mur & ~np.roll(mur, 1, 0) & np.roll(m, 1, 0)); a[n] = (0, 0, 0, 255); e = np.roll(n, 1, 0) & ~mur & ~m & ~n & (Y > y0+coin); a[e, :3] = (150, 214, 224); s.im = Image.fromarray(a)
    def met(s, q, x, y): im, ox, oy = q; s.L.append((y, im.convert('RGBA'), round(x-ox), round(y-oy)))
    def piece(s, im, x, y, dy=0): s.L.append((y+dy, im.convert('RGBA'), round(x-im.width/2), round(y-im.height)))
    def gens(s, P):
        I = [outils.tient(m, 'port', o, 'S', 3) for m, o in (('pêcheur', 'canne'), ('mineur', 'bêche'), ('herboriste', 'serpe'))]; I = [(i[0] if isinstance(i, tuple) else i) for i in I]; I = [i.crop(i.getbbox()) for i in I]
        for k, (x, y) in enumerate(P): s.piece(I[k % 3], x, y)
    def barques(s, P):
        for k, (x, y, sens) in enumerate(P): q = BA.barque(sens, k % 3, 'port'); s.met(q[:3], x, y)
    def passerelle(s, x, y0, y1, w=44):
        a = np.array(s.im) if 0 else None; t = G.Toile(w+4, y1-y0+4, 2); m = t.rect(-w//2, w//2, 0, y1-y0); z = t.Z % 10; t.met(m, [c[:3] for c in G.PONT], np.where(z == 0, 0, np.where(z == 9, 4, 3))); t.noir(G.autour(m)); s.L.append((y1, t.image(), x-w//2-2, y0-2))
    def fini(s, titre, noms, cadre):
        for y, im, x, yy in sorted(s.L, key=lambda q: q[0]): s.im.alpha_composite(im, (max(0, x), max(0, yy)), (max(0, -x), max(0, -yy)))
        F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30); T = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 62); d = ImageDraw.Draw(s.im)
        def plaque(x, y, t, f, e): l = d.textlength(t, f); h = f.size; d.rounded_rectangle((x-l/2-e, y-e*.6, x+l/2+e, y+h*1.16+e*.6), 12, fill=(250, 240, 214), outline=(0, 0, 0), width=4); d.text((x-l/2, y), t, (40, 26, 16), f)
        [plaque(x, y, t, F, 16) for t, x, y in noms]; plaque(cadre[0]+440, cadre[3]-130, titre, T, 30); return s.im.crop(cadre)
def A(p):
    p.pontons([(700, 1416, 3000, 1592), (3296, 740, 3424, 1030), (3296, 1998, 3424, 2400), (2050, 740, 3330, 868), (1560, 2300, 3330, 2428)]); p.quai(2030, 1120, 2690, 1660)
    p.met(G.maison_fort(), 2360, 1490); p.met(G.palais_profil(), 1270, 1424)
    for k, x, y in ((0, 3000, 750), (1, 2400, 750), (0, 2960, 2310), (1, 2380, 2310), (2, 1890, 2310)): p.met(G.propre(G.ville(k)), x, y)
    p.barques([(1700, 2480, 's'), (2200, 2480, 's'), (2700, 2480, 's'), (900, 1650, 's')]); p.gens([(2480, 1560), (2250, 1590), (1900, 1530), (1330, 1500), (1600, 1540), (2850, 1500), (2700, 860), (2600, 2400), (2050, 2390)])
    return p.fini('A. La grande jetée', [('le palais', 1270, 1640), ('la maison de la poule', 2360, 1700), ('la taverne', 3000, 890), ('le dortoir', 2170, 890), ('le cachot', 2960, 2450), ("l'herboristerie", 2380, 2450), ('les pêcheurs', 1890, 2450)], (0, 200, 3900, 2760))
def B(p):
    p.pontons([(2700, 1416, 3000, 1592), (2700, 1592, 2876, 2530), (2600, 2380, 2700, 2530), (3296, 740, 3424, 1030), (2250, 740, 3330, 868), (1950, 2940, 3215, 3068)]); p.quai(1240, 1900, 2660, 2580, 110)
    p.met(G.poupe(), 1950, 1912); p.passerelle(1950, 1878, 1972, 84); p.met(G.maison_aile(), 1510, 2330); p.met(G.maison_aile(arm=True), 2390, 2330)
    p.piece(RE.prends("l'ancre du port"), 1950, 2330)
    for k, x, y in ((0, 2980, 750), (1, 2460, 750), (1, 2960, 2950), (0, 2380, 2950)): p.met(G.propre(G.ville(k)), x, y)
    p.barques([(1320, 2760, 's'), (2920, 1750, 's'), (2920, 2100, 's')]); p.gens([(1950, 2200), (1860, 2420), (2080, 2460), (2250, 2480), (1500, 2430), (2390, 2410), (2790, 1900), (2780, 2300), (2850, 1500), (2700, 860), (2600, 3040)])
    return p.fini('B. Le parvis royal', [('le palais', 1950, 1990), ('la maison de la poule', 1510, 2460), ("l'armurerie", 2390, 2460), ('la taverne', 2980, 890), ('le dortoir', 2460, 890), ("l'herboristerie", 2960, 3085), ('le cachot', 2380, 3085)], (300, 200, 3900, 3200))
def C(p):
    p.pontons([(800, 1416, 3000, 1592), (2520, 1592, 2696, 2660), (1000, 2532, 2520, 2660), (1480, 2110, 2520, 2210), (3296, 740, 3424, 1030), (2700, 740, 3330, 868)])
    p.met(G.palais_profil(), 1330, 1240); p.met(G.palais_profil(), 1640, 1424); p.met(G.arche_(), 1840, 2118)
    for k, x, y in ((0, 3000, 750), (0, 2180, 2542), (1, 1560, 2542), (2, 2640, 1412)): p.met(G.propre(G.ville(k)), x, y)
    p.barques([(2760, 1900, 's'), (2760, 2250, 's'), (900, 1660, 's')]); p.gens([(2600, 1700), (2600, 2000), (2300, 2190), (2000, 2190), (1500, 1520), (1750, 1540), (2850, 1500), (1700, 2630), (2300, 2640), (2900, 860)])
    return p.fini('C. La ville flottante', [('le palais : deux galions', 1640, 1620), ('la maison de la poule', 1840, 2225), ('la taverne', 3000, 890), ("l'herboristerie", 2640, 1610), ('le cachot', 2180, 2680), ('le dortoir', 1560, 2680)], (0, 100, 3900, 2960))
def D(p):
    """la jetée, réorganisée (R, 1/1/2027) : le marché, un pont où l'on se bat, le trésor du royaume (coffres, poule, armurerie), puis le palais"""
    p.pontons([(420, 1416, 3000, 1592), (3296, 740, 3424, 1030), (3296, 1998, 3424, 2400), (2150, 740, 3330, 868), (1500, 2300, 3330, 2428)]); p.quai(1800, 1090, 2730, 1700, 80)
    p.met(G.propre(G.tresor_port()), 2245, 1480); p.met(G.propre(G.grand_galion()), 1100, 1424)
    for k, x, y in ((0, 2990, 728), (1, 2405, 728), (0, 2960, 2288), (1, 2380, 2288), (2, 1870, 2288)): p.met(G.propre(G.ville(k)), x, y)
    for x, y in ((1850, 1660), (2680, 1660)): p.piece(VASQUE(), x, y)
    p.barques([(1700, 2480, 's'), (2200, 2480, 's'), (2700, 2480, 's'), (700, 1650, 's'), (1500, 1650, 's')]); p.gens([(2250, 1560), (2150, 1640), (2350, 1640), (1900, 1530), (1160, 1500), (1400, 1540), (800, 1530), (2850, 1500), (2860, 1560), (2700, 860), (2600, 2400), (2050, 2390)])
    return p.fini('Le port, réorganisé', [('le palais', 1160, 1620), ('le trésor du royaume', 2265, 1760), ("l'armurerie", 1990, 1570), ('les coffres', 2510, 1570), ('la taverne', 2990, 890), ('le dortoir', 2405, 890), ('le cachot', 2960, 2450), ("l'herboristerie", 2380, 2450), ('les pêcheurs', 1870, 2450)], (0, 200, 3900, 2760))
def VASQUE(): q = RE.prends('la vasque de braises'); return q.crop(q.getbbox())
if __name__ == '__main__': im = dict(A=A, B=B, C=C, D=D)[sys.argv[1]](Port(sys.argv[2])); im.convert('RGB').save(sys.argv[3]); print(im.size)
