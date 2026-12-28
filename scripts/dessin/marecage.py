"""Le marécage du port : une eau sombre, l'arbre violet et la bruyère (le violet de ses bannières), des iris au bord des mares,
et le fer du marais : une motte et sa mare rousse (validées : `marais.paire`). python3 marecage.py <png> : les plantes seules"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import plan as PL, marais as MA
from arbres import gam, N
EAU = np.array([(14, 30, 34), (22, 54, 56), (32, 76, 74), (48, 104, 98), (112, 176, 160)]); FEUILLE = gam('16301c 2a5226 4a7a34 7aa04a'); VIOLET = gam('3c1650 6a2a8a 9a48b8 c884dc'); COEUR = gam('f0c838')[0]
def px(I, x, y, c):
    if 0 <= x < I.width and 0 <= y < I.height: I.putpixel((x, y), c)
def iris(I, x, y, g=0):
    """un iris : trois lames qui s'ouvrent, une ou deux fleurs violettes au cœur jaune"""
    r = random.Random(g*31+5); H = [r.randint(11, 15), r.randint(8, 12), r.randint(7, 11)]
    for k, (h, p) in enumerate(zip(H, (.06, -.34, .38))):
        for j in range(h): dx = round(p*j*j/h+k-1); px(I, x+dx, y-j, FEUILLE[0 if j < 2 else 2 if k else 1]); px(I, x+dx+1, y-j, FEUILLE[1 if j < 3 else 3 if j > h-4 and k else 2]) if j < h-2 else None
    e = r.choice((-6, 6)); F = ((0, -H[0]-3), (e, -H[1]-2))[:1+(g % 3 > 0)]
    for dx, dy in F:      # la tige monte jusqu'à la fleur
        for j in range(-dy): u = j/-dy; px(I, x+round(dx*u**1.6), y-j, FEUILLE[0 if u < .15 else 1 if dx else 2])
    for dx, dy in F:
        for a, b, c in ((-2, 0, 1), (-1, 0, 2), (0, 0, None), (1, 0, 3), (2, 0, 2), (-2, 1, 0), (-1, 1, 1), (0, 1, 2), (1, 1, 2), (2, 1, 1), (-1, -1, 2), (0, -1, 3), (1, -1, 3), (0, -2, 3), (-1, -2, 1), (1, -2, 2), (0, -3, 2), (0, 2, 1), (-3, 1, 0), (3, 1, 1), (-3, 2, 0), (3, 2, 1), (-2, 2, 1), (2, 2, 1)): px(I, x+dx+a, y+dy+b, COEUR if c is None else VIOLET[c])
def bruyere(I, x, y, g=0):
    """un coussin de bruyère : des brins serrés, sombres au pied, violets au bout, le côté droit au jour"""
    r = random.Random(g*17+3); l = r.randint(9, 17); B = []
    for k in range(int(l*5.5)): a = r.uniform(-1, 1); b = r.uniform(-1, 1); a*a+b*b < 1 and B.append((y+b*l*.34, x+a*l, 4+(1-a*a)*5+r.random()*3, a))
    for yy, xx, h, a in sorted(B):
        for j in range(int(h)):
            u = j/h; c = FEUILLE[0] if u < .3 else FEUILLE[1] if u < .52 else VIOLET[min(3, int(u*3.2-.9+(a > .1)*.6))]; px(I, round(xx+a*j*.16), round(yy)-j, c); u > .5 and px(I, round(xx+a*j*.16)+1, round(yy)-j, VIOLET[max(0, min(3, int(u*3.2-1.6+(a > .1)*.7)))])
def eau(s):
    """l'eau du marais est plus sombre et plus verte : elle dort sur la tourbe"""
    m = s.eau & (s.C.doux(PL.MARAIS, r=.3) > .5) & ~s.C.riv
    if not m.any(): return
    l = s.im[..., :3].astype(int) @ np.array([3, 6, 1])/10; k = np.clip(np.interp(l, (40, 74, 96, 122, 176), (0, 1, 2, 3, 4)), 0, 4); s.im[m, :3] = EAU[np.round(k).astype(int)][m]
@functools.lru_cache(None)
def sites():
    """les mottes de fer : (x, y de la charnière, côté) ; à l'écart du chemin, des mares et des bords, au moins vingt-quatre ; les mêmes quelle que soit la vue"""
    e = 32; C = PL.Champ(38, 54, 47, 67, e); h, w = C.terre.shape; loin = lambda m, u: PL.elargi(m, max(1, round(u*e))); Z = C.net(PL.MARAIS) & C.terre & ~loin(C.lac|C.riv|C.eau|C.filet, .07) & ~loin(C.paroi|C.trace|C.passe, .08) & ~loin(C.route[1]|C.route[2]|C.route[3], .03); r = random.Random(8); L = []
    for q in PL.B: Z[max(0, int((q['y']-q['h']/2-.35-C.y0)*e)):max(0, int((q['y']+q['h']/2+.4-C.y0)*e)), max(0, int((q['x']-q['w']/2-.3-C.x0)*e)):max(0, int((q['x']+q['w']/2+.3-C.x0)*e))] = False
    def tient(x, y): return all(0 <= int((y+b-C.y0)*e) < h and 0 <= int((x+a-C.x0)*e) < w and Z[int((y+b-C.y0)*e), int((x+a-C.x0)*e)] for a in (-.38, -.2, 0, .2, .38) for b in (-.14, 0, .1))
    P = [(39+i*.12+r.uniform(-.05, .05), 55+j*.12+r.uniform(-.05, .05)) for i in range(60) for j in range(90)]; r.shuffle(P)
    for x, y in P:
        if len(L) < 28 and tient(x, y) and not any(abs(x-a) < .84 and abs(y-b) < .4 for a, b, _ in L): L.append((x, y, 1 if len(L) % 2 else -1))
    return L
if __name__ == '__main__':
    I = Image.new('RGBA', (300, 60), (54, 80, 44, 255)); [iris(I, 16+k*22, 44, k) for k in range(6)]; [bruyere(I, 160+k*34, 44, k) for k in range(4)]; I.resize((1200, 240), 0).convert('RGB').save(sys.argv[1])
