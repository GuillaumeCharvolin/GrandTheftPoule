"""La tombe : la dalle, choisie par lui entre cinq (R, 28/12 : « peut être sans fleur », « j'aime pas trop que le glyphe touche le coté droit », « un ours un peu plus petit » ; puis « la D »).
Couchée dans l'herbe, on marche dessus ; la tête du camp en petit, avec de l'air autour. python3 tombes.py out.png"""
import sys; sys.dont_write_bytecode = True
import random
import numpy as np
from PIL import Image
import rochers as RO
from dehors import vide, rgb, autour, mets, grille, rect, sol, fini
from meubles import gam
P = RO.ROC
# les têtes en petit : la moitié gauche et le milieu, comme `fort.TETE` ; D : la tête, I : un creux, W : le clair, E : l'œil, la truffe
PETITE = dict(montagnes=('.DD....', 'DIDDDDD', 'DDDDDDD', '.DDDDDD', '.DDEDDD', '.DDDDWW', '.DDDWEE', '.DDDWWE', '..DDWWW', '...DDWW', '....DDD'),
    plaines=('D.....', 'DD....', 'DID...', 'DIDDDD', 'DDDDDD', 'DDEDDD', 'WDDDDD', '.WWDDD', '..WWDD', '...WWD', '....WE', '.....E'),
    port=('..DDDDD', 'DIDDDDD', 'DDDDDDD', '.DDDDDD', '.WEEDDD', '.WWDDDD', '..WWDDE', '...WWWE', '....WWW'),
    guilde=('.....D.', '......D', '.....DD', 'WWW.DED', 'WWWWDDD', '.WWWIDD', '..WWEEE', '.WW.DDD', '....EEE', '.....DD', '.....EE', '......D'))
def tete(a, cx, y, pays, T):
    """(cx, y) : son milieu, son haut ; T : les tons de D, I, W, E, et celui de D côté jour"""
    G = PETITE['guilde' if pays == 'hors' else pays]; n = len(G[0])
    for j, g in enumerate(G):
        for i in range(1-n, n):
            c = g[n-1-abs(i)]
            if c != '.': a[y+j, cx+i, :3] = T['J' if c == 'D' and i > 0 and 'J' in T else c][:3]
    return len(G)
CREUX = dict(D=P[1], I=P[0], W=P[4], E=P[0])
def coups(a, m, g, n=5):
    """les traces du ciseau : de petits traits en biais, un ton plus sombre ou plus clair, jamais au bord"""
    r = random.Random(g); d = m & ~(autour(~m, 1)); ys, xs = np.nonzero(d); T = rgb(P)
    if not len(ys): return
    for _ in range(n):
        i = r.randrange(len(ys)); y, x = ys[i], xs[i]; s = r.choice((-1, 1))
        for q in range(r.randint(2, 3)):
            if d[y+q, x+q*0]: k = int(np.argmin(np.abs(T-a[y+q, x, :3]).sum(-1))); a[y+q, x, :3] = T[min(4, max(0, k+s))]
def dalle(pays):
    """couchée dans l'herbe, on marche dessus ; l'herbe déborde sur ses bords"""
    a = vide(64, 70); cx, y0 = 32, 56; Y, X = grille(a); f = (np.abs(X-cx) <= 13) & (Y <= y0-3) & (Y >= y0-41+np.round((np.abs(X-cx)/13.)**3*6)); f &= ~((X-cx > 10) & (Y > y0-6-(X-cx-10))); c = np.roll(f, 4, 0) & ~f & (Y > y0-10); mets(a, f | c, P, np.where(f, 3, np.where(X > cx+6, 2, 1))); a[f & ~np.roll(f, 1, 0), :3] = P[4][:3]; a[f & ~np.roll(f, -1, 1), :3] = P[4][:3]; coups(a, f, 7, 9)
    b = f & (np.abs(X-cx) == 10) & (Y > y0-35) & (Y < y0-8) | f & (Y == y0-8) & (np.abs(X-cx) <= 10); a[b, :3] = P[2][:3]; tete(a, cx, y0-33, pays, CREUX)
    for v, l in ((-17, 7), (-14, 5), (-11, 6)): a[y0+v, cx-l:cx+l+1, :3] = P[1][:3]; a[y0+v+1, cx-l+1:cx+l+1, :3] = P[4][:3]
    z = [(-6, -24), (-5, -23), (-5, -22), (-4, -21), (-5, -20), (-4, -19)]; [a.__setitem__((y0+v+1, cx+u-6, slice(0, 3)), P[0][:3]) for u, v in z]
    V = gam('16351c 285c2a 459038 86c050')
    for u, v, n in ((-13, 0, 3), (12, 1, 3), (-14, -22, 2), (14, -27, 2), (3, 2, 2)):
        for i in range(-n, n+1):
            for j in range(max(2, 7-abs(i)*2+(i*7+u) % 3)): x = cx+u+i+(j//3)*(1 if i > 0 else -1 if i < 0 else 0); a[y0+v-j, x] = (*V[min(3, j//2+(i > 0))][:3], 255)
    sol(a, rect(a, cx-17, y0-30, cx+9, y0+3)); return fini(a, cx, y0)
def essai(out, Z=6, L=62, H=66):
    import sols as SO
    g = np.array(SO.matiere('herbe'))[..., :3]; Y, X = np.mgrid[:H, :L*4]; o = Image.fromarray(g[Y % 256, X % 256].astype(np.uint8)).convert('RGBA')
    for i, p in enumerate(('plaines', 'port', 'montagnes', 'hors')): q, x, y = dalle(p); o.alpha_composite(q, (L*i+L//2-x, H-12-y))
    o.resize((o.width*Z, o.height*Z), 0).convert('RGB').save(out)
if __name__ == '__main__': essai(sys.argv[1])
