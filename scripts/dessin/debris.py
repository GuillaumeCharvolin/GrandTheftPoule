"""Les débris : ce qu'un mur ou un toit laisse en tombant (validés au village abandonné, 2/1/2027 : « excellent, mets-les quelque part pour qu'on puisse réutiliser tes débris ou la manière dont tu les as générés »).
Une image prête : `debris.eboulis('pierre', 'grand', 4)` → (image, ox, oy) ; oy : le pied du mur, l'éboulis coule vers nous. Changer le dernier nombre (la graine) donne un autre tas ; sens=-1 : il roule vers la gauche.
Sur un dessin en cours : `eboule_(im, x, y, matieres, n, large, g, s)` pour un tas, `bloc_(im, x, y, tons, long, large, haut, angle, g)` pour un seul morceau (dedans, sur un plancher), `gravier_` pour les miettes.
La manière : serré et haut contre le mur, puis plus petit et épars ; chaque morceau tourné, un coin cassé, trois faces, un seul trait ; il garde la moitié de son dessus à l'air. Les matières sont celles du mur et du toit d'où il tombe : rien d'autre.
python3 debris.py <png> : toutes les sortes, sur de l'herbe"""
import sys; sys.dont_write_bytecode = True
import math, random
import numpy as np
from PIL import Image
from arbres import N
def hache(a, b=0, g=0): k = (np.asarray(a, np.int64)*7919+np.asarray(b, np.int64)*6151+g*104729+13) % 1000003; return ((k*k+k*31) % 1000003 % 1000)/1000.
def decale(a, dx, dy, v=0): h, w = a.shape[:2]; return np.pad(a, [(abs(dy),)*2, (abs(dx),)*2], constant_values=v)[abs(dy)-dy:abs(dy)-dy+h, abs(dx)-dx:abs(dx)-dx+w]
def pt_(a, x, y, c):
    if 0 <= x < a.width and 0 <= y < a.height: a.putpixel((x, y), (*c[:3], 255))
def bloc_(im, x, y, T, l, p, h, an, g=1):
    """un morceau tombé là : une pierre, une tuile, un éclat de bois, tourné de an, un coin cassé. Vu d'en haut : son dessus clair, ses deux faces, un trait autour. x, y : le milieu de son pied"""
    c, s = math.cos(an), math.sin(an); q = .12+.26*hache(g, 5); C = [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]; k = int(hache(g, 6)*4); a, b, d = C[k-1], C[k], C[(k+1) % 4]
    C[k:k+1] = [(b[0]+(a[0]-b[0])*q, b[1]+(a[1]-b[1])*q), (b[0]+(d[0]-b[0])*q, b[1]+(d[1]-b[1])*q)]; P = [((u*l*c-v*p*s), (u*l*s+v*p*c)*.62) for u, v in C]; n = len(P)
    R = int(max(l, p))+2; Y, X = np.mgrid[-R-h:R+1, -R:R+1]; din = lambda dy: np.all([((P[(i+1) % n][0]-P[i][0])*(Y+dy-P[i][1])-(P[(i+1) % n][1]-P[i][1])*(X-P[i][0])) >= 0 for i in range(n)], 0)
    top = din(h); m = np.any([din(e) for e in range(h+1)], 0)
    for _ in range(3): m &= (decale(m, 1, 0, False).astype(int)+decale(m, -1, 0, False)+decale(m, 0, 1, False)+decale(m, 0, -1, False)) > 1; top &= m      # pas de pointe d'un pixel
    if m.sum() < 6: return
    bas = np.where(m, Y, -999).max(0); pente = np.zeros(bas.size); pente[1:-1] = bas[2:]-bas[:-2]; face = m & ~top; z = np.array([2]*Y.size).reshape(Y.shape); z[face] = np.where(pente[None] > .5, 0, 1).repeat(Y.shape[0], 0)[face]
    z[top] = 3; z[top & ~decale(top, 0, 1, False)] = 4; grain = top & (hache(X//3+40, Y//2+40, g) > .8); z[grain] = 2; d = (0, 0, 1, -1)[g % 4]; tr = decale(m, 1, 0) | decale(m, -1, 0) | decale(m, 0, 1) | decale(m, 0, -1)
    for v, u in zip(*np.nonzero((tr > 0) & ~m)): pt_(im, x+u-R, y+v-R-h, N)
    for v, u in zip(*np.nonzero(m)): pt_(im, x+u-R, y+v-R-h, T[max(0, min(4, z[v, u]+d))])
def gravier_(im, x, y, T, g): [pt_(im, x+i, y+j, c) for i, j, c in ((0, 0, T[3]), (1, 0, T[2]), (0, 1, T[1]), (1, 1, N), (2, 1, N))[:5 if hache(g, 1) > .4 else 3]]
def eboule_(im, x, y, L, n=14, large=30, g=1, s=1, loin=34):
    """un éboulis : le mur a coulé devant lui. Serré et haut contre le mur, puis de plus en plus petit et épars en s'éloignant ; jamais deux morceaux pareils. L : les matières (tons, longueur, largeur, hauteur)"""
    Q = []; al = random.Random(g*97+n); pris = []
    def libre(u, v, d): ok = all(((u-a)/d)**2+((v-b)/(d*.62))**2 > 1 for a, b in pris); ok and pris.append((u, v)); return ok      # chaque morceau garde la moitié de son dessus à l'air
    for k in range(n*12):      # le cœur : des morceaux en vrac, chevauchés
        r, v = (al.random()+al.random())/2-.5, al.random(); u = s*r*large*(.75+v*.6); z = round(8*max(0, 1-abs(r)*2.6)*(1-v)); w_ = round(v*13-4)
        if len(Q) < n and libre(u, w_-z, 9.5): Q.append((w_, 1, x+round(u), z, k))
    n1 = len(Q)
    for k in range(n*12, n*20):      # ceux qui ont roulé, plus petits, jamais collés
        r, v = al.random(), al.random(); u = s*(r-.34)*large*1.9; w_ = round(5+v*15)
        if len(Q) < n1+n//2+1 and libre(u, w_, 11): Q.append((w_, .66, x+round(u), 0, k))
    a = np.array(im); h, w = a.shape[:2]; Yy, Xx = np.mgrid[:h, :w]; e = (((Xx-x+3)/(large*.72))**2+((Yy-y-4)/10)**2+(hache(Xx//4, Yy//3, g)-.5)*.4 < 1) & (a[..., 3] == 0); a[e] = (0, 0, 0, 80); im.paste(Image.fromarray(a))
    for k in range(n): gravier_(im, x+round(s*(hache(k, g, 41)-.38)*large*2.3), y+2+round(hache(k, g, 42)*18), L[k % len(L)][0], k+g)
    for v, f, u, z, k in sorted(Q):
        T, l, p, h_ = L[al.randrange(len(L))]; f *= al.uniform(.75, 1.25); bloc_(im, u, y+v-z, T, max(5, l*f), max(3.5, p*f), max(2, round(h_*f)) if h_ > 2 else 2, al.uniform(-.8, .8), k*3+g)
TAILLES = dict(grand=(17, 46), petit=(12, 36), bas=(9, 32))
def matieres(sorte='pierre', pays='plaines'):
    """de quoi est fait le tas, (tons, longueur, largeur, hauteur) ; 'pierre', 'maison' (pierres, tuiles du royaume, éclats de bois), 'toit' (tuiles et bois), 'bois', 'brique'"""
    import facades as FA; T = FA.couvert(pays)['toit']; p = [(FA.PIERRE, 13, 9, 5), (FA.MOELLON, 10, 8, 5), (FA.PIERRE, 9, 8, 4)]; t = [(T, 12, 8, 2)]; b = [(FA.gam('1c120a 38230f 573819 755026 916a38'), 17, 4, 2)]
    return dict(pierre=p, maison=p+t*2+b, toit=t*3+b, bois=b+[(FA.CHENE, 14, 5, 3)], brique=[(FA.gam('3a1a14 5e2a1e 7c3a28 964c34 b06044'), 9, 6, 4), (FA.gam('3a1a14 6a3022 884030 a4563c c07050'), 7, 6, 4)])[sorte]
def eboulis(sorte='pierre', taille='petit', g=1, pays='plaines', sens=1):
    n, w = TAILLES[taille]; im = Image.new('RGBA', (220, 90)); eboule_(im, 110, 40, matieres(sorte, pays), n, w, g, sens); return im, 110, 40
if __name__ == '__main__':
    o = Image.new('RGBA', (600, 420), (40, 94, 34, 255))
    for k, (s, p) in enumerate((('pierre', 'plaines'), ('maison', 'plaines'), ('maison', 'port'), ('maison', 'montagnes'), ('toit', 'plaines'), ('toit', 'port'), ('bois', 'plaines'), ('brique', 'plaines'))):
        for j, t in enumerate(('grand', 'petit')): o.alpha_composite(eboulis(s, t, 4+k, p)[0], ((k % 4)*145-30, (k//4)*210+j*95))
    o.convert('RGB').save(sys.argv[1])
