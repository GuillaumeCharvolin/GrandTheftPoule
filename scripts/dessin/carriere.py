"""La grande carrière : des murs de gros rochers qui font des alcôves, une bosse à veines blanches là où l'on pioche (validée : `rochers.poser_bosse`),
la pierre tombée devant, et le lapis-lazuli des bannières des montagnes. python3 carriere.py <png> : les rochers seuls"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import rochers as R_, plan as PL
LAPIS = [(14, 20, 58), (28, 48, 128), (46, 84, 190), (92, 142, 232), (178, 212, 255)]
@functools.lru_cache(None)
def gisement(g, cotes=(), lapis=False, haut=0):
    """un rocher de la carrière et ses bosses à piocher ; rend l'image, son axe, la ligne de son pied"""
    r = random.Random(g); l, p, q = r.randint(58, 78), r.randint(30, 38), haut or r.randint(46, 74); b = R_.bloc(0, -p*.62, l, p, q, g, .09, .87, irr=.75); W, H = l+130, q+p+56; cx, sol = W//2, H-22
    im = R_.rocher([b], g, taille=(W, H, cx, sol), calme=True, mousse=0)
    for s in cotes:
        a, v = R_.miner(b, s); q_ = R_.bosse(R_.forme(g+s), s, 0.); im.alpha_composite(bleue(q_) if lapis else q_, (round(cx+a)-R_.BOSSE[2], round(sol+v)-R_.BOSSE[3]))
    al = np.array(im)[..., 3] > 0; pied = al & (np.arange(H)[:, None] > sol-26); o = np.zeros((H, W), bool)      # une seule ombre, au pied, vers la gauche : le jour vient de droite
    for d in range(1, 10): o |= np.roll(pied, (d//2, -d), (0, 1))
    b = np.zeros((H, W, 4), np.uint8); b[o & ~al] = (12, 12, 20, 96); f = Image.fromarray(b); f.alpha_composite(im); return f, cx, sol
def bleue(b):
    """la bosse à veines, où la veine est de lapis : la même pierre, la pâte bleue dans les joints, un peu plus large, un éclat ici et là"""
    a = np.array(b); V = np.array([c[:3] for c in R_.VEINE]); v = np.zeros(a.shape[:2], bool)
    for k in (2, 3, 4): v |= (a[..., :3] == V[k]).all(-1) & (a[..., 3] == 255)
    roc = (a[..., 3] == 255) & (a[..., :3].astype(int).sum(-1) > 60); large = (v | np.roll(v, 1, 1) | np.roll(v, 1, 0)) & (roc | v); a[large, :3] = LAPIS[1]; a[v, :3] = LAPIS[2]; Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; c = v & ((X*3+Y*5) % 17 < 6); a[c, :3] = LAPIS[3]; c = v & ((X*3+Y*5) % 41 < 3); a[c, :3] = LAPIS[4]; return Image.fromarray(a)
@functools.lru_cache(None)
def sites():
    """les rochers de la carrière : (x, y, graine, côtés à piocher, lapis, hauteur). Des murs du nord au sud, qui laissent des couloirs, à moins d'un pas des chemins ; toujours les mêmes, quelle que soit la vue"""
    e = 32; C = PL.Champ(57, 2, 73, 19, e); h, w = C.terre.shape; Z = C.net(PL.CARRIERE) & C.terre & ~C.eau; route = C.route[1]|C.route[2]|C.route[3]; loin = lambda m, u: PL.elargi(m, max(1, round(u*e))); r = random.Random(12)
    ici = lambda m, x, y: (lambda j, i: 0 <= j < h and 0 <= i < w and bool(m[j, i]))(round((y-C.y0)*e), round((x-C.x0)*e)); libre = Z & ~loin(route, .1) & ~loin(C.paroi|C.trace|C.passe, .1) & ~C.mont; niv = lambda x, y: C.niv[round((y-C.y0)*e), round((x-C.x0)*e)]
    tient = lambda x, y, a, b: all(ici(libre, x+a*u, y-b*v) and niv(x+a*u, y-b*v) == niv(x, y) for u in (-1, -.5, 0, .5, 1) for v in (0, .5, 1)); L, S = [], 0
    for a in np.arange(58.2, 71.4, 1.24):      # un mur tous les 1,24 : la place d'un couloir entre deux
        b, x, reste = 4.2+r.random()*.5, a, 0
        while b < 17.2:
            x = a+r.uniform(-.1, .1)
            if reste <= 0: reste = r.randint(2, 5) if r.random() < .8 else -1      # un mur de deux à cinq rochers, puis un passage
            if reste < 0: b += .7; reste = 0; continue
            if tient(x, b, .24, .2): L.append((x, b)); b += .27; reste -= 1; b += .62*(reste == 0)
            else: b += .1
    L = [(x, y) for x, y in L if not (60.9 < x < 62.2 and 9 < y < 13.6)]; L += [(x, y) for x, y, *_ in A_LA_MAIN]; force = {(x, y): c for x, y, c in A_LA_MAIN}; out = []
    for k, (x, y) in enumerate(L):
        seul = lambda s: tient(x+s*.52, y+.02, .2, .1) and not any(0 < s*(X-x) < 1 and abs(Y-y) < .36 for X, Y in L if (X, Y) != (x, y)); c = tuple(s for s in (1, -1) if seul(s)); c = c if len(c) < 2 else (r.choice(c),) if r.random() < .3 else c; c = c if not any(abs(X-x) < .5 and 0 < y-Y < .5 and set(q) & set(c) for X, Y, _, q, *_ in out) else ()
        c = force.get((x, y), c); S += len(c); out.append((x, y, 400+k, c, bool(c) and k % 5 == 2, 0))
    return out, S
# ce que la règle laisse vide : le fond de la fosse, le pied des parois, la bande de l'ouest (x, y, côtés à piocher)
A_LA_MAIN = [(61.55, 9.75, ()), (61.62, 10.02, (1,)), (61.55, 10.3, (-1,)), (61.6, 12.15, (1,)), (61.66, 12.42, ()), (61.74, 12.7, (-1, 1)), (66.95, 9.45, (-1, 1)), (64.35, 11.72, (1,)), (64.3, 12.74, (1,)), (66.72, 11.78, (-1,)), (66.76, 12.84, (-1,)), (62.55, 12.3, ()), (62.5, 12.58, ()), (68.92, 13.0, ()), (68.9, 13.28, (-1,)), (63.46, 11.5, ())]
if __name__ == '__main__':
    o = Image.new('RGBA', (1500, 170), (126, 122, 106, 255)); x = 90
    for g, c, la in ((420, (1,), False), (431, (-1,), False), (440, (), True), (452, (1, -1), True), (473, (), False), (476, (1,), True)): i, cx, s = gisement(g, c, la); o.alpha_composite(i, (x-cx, 150-s)); x += 180
    o.crop((0, 0, 1080, 170)).resize((2160, 340), 0).convert('RGB').save(sys.argv[1])
