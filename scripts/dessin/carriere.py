"""La carrière, taillée dans la montagne (R, 28/12 : « des rochers qui sont collés à une paroi, et que les nodes et leurs rochers sortent des parois »).
Le relief est au plan (`plan.ETAGES` : trois marches, une grande paroi au fond, un trou). Ici : les éperons qui sortent du pied de chaque paroi, et la bosse à veines blanches qu'on pioche à leur flanc (validée : `rochers.bosse`).
python3 carriere.py <png> : une paroi et ses éperons"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import rochers as R_, plan as PL
PAROIS = ('la paroi du fond', 'le haut gradin', 'le gradin de la carrière', 'le trou de la carrière')
@functools.lru_cache(None)
def eperon(g, l, h, cotes=()):
    """un éperon : un bloc cassé qui sort de la paroi, et ses bosses à piocher ; la veine blanche court de la bosse dans les fentes du rocher. Rend l'image, son axe, la ligne de son pied"""
    b = R_.bloc(0, -min(l, 60)*.35, l, min(l, 60)*.62, h, 900+g*7+l+h, .09, .87, irr=.75); W, H = l+170, h+130; cx, sol = W//2, H-54; im = R_.rocher([b], 900+g*7+l+h, mousse=0, taille=(W, H, cx, sol), calme=True); a = np.array(im); fente = (a[..., 3] > 0) & (a[..., :3] == R_.ROC[0][:3]).all(-1); fente &= ~PL.elargi(~PL.elargi(~fente, 1), 2); Y, X = np.mgrid[:H, :W]; P = []; plein = a[..., 3] > 0
    for s in cotes:
        u, v = R_.miner(b, s); x = round(cx+u-5*s); sous = np.nonzero(plein[:, max(0, x-20):x+21].any(1))[0]; y = max(round(sol+v), int(sous.max())+3); P.append((x, y, s))      # la bosse est devant l'éperon : son pied descend plus bas que lui (R, 28/12 : « problème layer »)
        d = np.hypot((X-x)*1., (Y-(y-24))*1.15)+7*np.sin(X*.35+g)+5*np.sin(Y*.4+g*2); m = fente & (d < 40); a[m, :3] = R_.VEINE[2][:3]; a[m & (d < 30), :3] = R_.VEINE[3][:3]
    im = Image.fromarray(a)
    for x, y, s in P: im.alpha_composite(R_.bosse(R_.forme(g+s), s, 0.), (x-R_.BOSSE[2], y-R_.BOSSE[3]))
    al = np.array(im)[..., 3] > 0; pied = al & (np.arange(H)[:, None] > sol-24); o = np.zeros((H, W), bool)      # une seule ombre, au pied, vers la gauche : le jour vient de droite
    for d in range(1, 10): o |= np.roll(pied, (d//2, -d), (0, 1))
    z = np.zeros((H, W, 4), np.uint8); z[o & ~al] = (12, 12, 20, 96); f = Image.fromarray(z); f.alpha_composite(im); return f, cx, sol
@functools.lru_cache(None)
def sites(graine=28):
    """les éperons : [(x, y du pied, graine, largeur, hauteur, côtés à piocher)], et les bosses : [(x, y) où se tient le mineur]. Le long de chaque paroi, à intervalles inégaux ; jamais devant un escalier ; une bosse seulement si l'on peut venir devant"""
    e = 32; C = PL.Champ(58, 0, 78, 18, e); h, w = C.terre.shape; Z = C.net(PL.CARRIERE) & C.terre & ~C.eau & ~C.filet & ~C.mont; r = random.Random(graine); out, gens = [], []
    ici = lambda m, x, y: (lambda j, i: 0 <= j < h and 0 <= i < w and bool(m[j, i]))(round((y-C.y0)*e), round((x-C.x0)*e)); niv = lambda x, y: C.niv[min(h-1, max(0, round((y-C.y0)*e))), min(w-1, max(0, round((x-C.x0)*e)))]; esc = [(q['x'], q['y'], q['demi']) for q in PL.PASSAGES]
    for nom in PAROIS:
        q = next(p for p in PL.ETAGES if p[0] == nom); K = PL.CARRE[nom]; H = abs(q[2]); L = [a for a in K if a[1] > -2.9]; L = L if q[2] > 0 else [a for a in K if a[1] < 13]; L = sorted(L); by = lambda x: float(np.interp(x, [a for a, _ in L], [b for _, b in L])); pied = lambda x: by(x)+H; n0 = niv((L[0][0]+L[-1][0])/2, pied((L[0][0]+L[-1][0])/2)+.3); x, k = L[0][0]+.1, 0; rang = []
        def essai(x, l):
            """la ligne du pied d'un éperon posé là, ou rien : assez de sol devant lui, et pas d'escalier"""
            d = l/320; y = max(pied(x), pied(x-d), pied(x+d))+.09
            if all(ici(Z, x+a, y+b) and niv(x+a, y+b) == n0 for a in (-d, 0, d) for b in (.12, .3)) and not any(abs(x-a) < d+c+.22 and abs(by(x)-b) < 1.2 for a, b, c in esc): return y
        seul = True      # deux rochers serrés, puis un bout de paroi nue où l'on vient piocher : de chaque côté, une veine
        while x < L[-1][0]-.3:
            g = len(out)+len(rang); l = r.choice((64, 76, 84)) if k % 2 else r.choice((92, 104, 118)); y = essai(x+l/320, l)
            if y is None: x += .08; seul = True; continue
            haut = round((r.uniform(.8, 1.1) if k % 2 else r.uniform(1.2, 1.5))*(H*160 if H < .9 else 118))//10*10; rang.append([x+l/320, y+r.uniform(-.03, .04), g, l, haut]); x += l/160+(r.uniform(-.06, .02) if seul and r.random() < .8 else r.uniform(1.3, 1.6)); seul = not seul; k += 1
        tient = lambda x, y: all(ici(Z, x+a, y+b) and niv(x+a, y+b) == n0 and pied(x+a) < y+b-.15 for a in (-.26, -.13, 0, .13, .26) for b in (0, .14, .3, .42)) and not ici(plein_, x, y)      # la place de piocher : un pas de chaque côté du mineur, deux devant lui (R, 28/12)
        plein_ = PL.elargi(np.logical_or.reduce([C.barre]+[(abs(C.X-a) <= l/320+.16) & (C.Y >= b-.2) & (C.Y <= b+.05) for a, b, _, l, _ in rang]), 5)      # la même place que dans `plan.controle` : un corps, les parois, les rochers et leurs veines
        for i, (x, y, g, l, haut) in enumerate(rang):
            c = []
            for s in (1, -1):
                m = next((q for q in ((x+s*(l/320+a), y+b) for a, b in ((.42, .1), (.42, .16), (.38, .16), (.46, .2))) if tient(*q)), (x+s*(l/320+.42), y+.1)); pris = any(math.dist(m, a) < .24 for a in gens)
                if pris or pied(x+s*l/320) > y+.04 or not tient(*m) or pied(m[0]+s*.45) > m[1]+.02: continue
                c.append(s); gens.append((round(m[0], 2), round(m[1], 2)))
            out.append((round(x, 3), round(y, 3), g, l, haut, tuple(c)))
    return out, gens
if __name__ == '__main__':
    import rives as RI
    W = 1000; o = Image.new('RGBA', (W, 260), (126, 122, 106, 255)); t = RI.roche(80); o.paste(Image.fromarray(t[:, np.arange(W) % t.shape[1]].astype(np.uint8)), (0, 100)); x = 80
    for g, l, h, c in ((1, 90, 100, (1,)), (2, 64, 80, (-1,)), (3, 112, 120, (1, -1)), (4, 76, 90, (1,)), (5, 96, 110, (-1, 1)), (6, 64, 70, ())): i, cx, s = eperon(g, l, h, c); o.alpha_composite(i, (x-cx, 192-s)); x += l//2+120
    o.resize((2*W, 520), 0).convert('RGB').save(sys.argv[1])
