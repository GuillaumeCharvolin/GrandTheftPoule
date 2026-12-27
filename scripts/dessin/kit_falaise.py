"""La planche des falaises. La roche ne se voit que de face, par pans droits qui avancent ou reculent d'un cran ; sur les côtés et derrière, on passe de l'herbe à l'herbe : un bord éclairé, une frange, une ombre.
L'herbe qui déborde, les marches et les montants sont les pixels de l'utilisateur (art/patrons/rendus/falaise.png, escalier.png). python3 kit_falaise.py → art/kit/falaise.png"""
import sys; sys.dont_write_bytecode = True
import os, functools, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import falaises as FA, sols as SO
ICI = os.path.dirname(os.path.abspath(__file__)); H = 80
hx = lambda t: np.array([[int(c[i:i+2], 16) for i in (0, 2, 4)] for c in t.split()], np.uint8)
ROC = hx('20222e 2c3040 3c4254 626a7c 8e96a2 b8bec6'); VERT = hx('000000 1c4a14 2f6e24 3c822c 509a38 47692a 14320f')
def raccord(n, k=30):
    """une matière qui se répète sans couture : ses deux bouts se recouvrent sur k pixels, on coupe là où ils se ressemblent le plus, et la coupe devient une fente"""
    L = n.shape[1]; A, B = n[:, L-k:], n[:, :k]; c = np.abs(A-B).sum(-1).astype(float); c[:, :3] += 900; c[:, -3:] += 900; h = len(c)
    for y in range(1, h): p = np.pad(c[y-1], 1, constant_values=1e9); c[y] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    x = int(c[-1].argmin()); o = n[:, :L-k].copy()
    for y in range(h-1, -1, -1):
        o[y, :x] = A[y, :x]; o[y, x] = ROC[0]
        if y: lo = max(0, x-1); x = lo+int(c[y-1, lo:x+2].argmin())
    return o
@functools.lru_cache(None)
def rochers():
    """la roche choisie (27/12, « 2 ») : ses rochers du décor, serrés en paroi ; entre deux blocs, une fente sombre, pas un trait noir"""
    n = np.array(Image.open(os.path.join(ICI, '..', '..', 'art', 'kit', 'matieres', 'rochers.png')).convert('RGB')).astype(int); n[n.sum(-1) < 60] = ROC[0]; return raccord(n)
def _marches(k, w): import escaliers as ES; return ES.fait(k, w)
def bande(m, dx, dy, n):
    """la trace d'une forme que l'on pousse de n crans"""
    r = np.zeros_like(m)
    for k in range(1, n+1): r |= SO_glisse(m, round(dx*k), round(dy*k))
    return r
def SO_glisse(m, dx, dy): r = np.zeros_like(m); h, w = m.shape; r[max(0, dy):h+min(0, dy), max(0, dx):w+min(0, dx)] = m[max(0, -dy):h+min(0, -dy), max(0, -dx):w+min(0, -dx)]; return r
def touffe(I, x, y, r, T=VERT):
    """une touffe : des brins qui partent du même pied et s'écartent, courbés, aucun de la même taille"""
    w, h = I.size; px = I.load(); n = r.randint(4, 8); sens = r.uniform(-.35, .35)
    for i in sorted(range(n), key=lambda i: abs(i-n/2)):
        a = (i-(n-1)/2)*.3+sens+r.uniform(-.12, .12); l = r.uniform(4, 9)*(1-.28*abs(a)); c = T[r.choice((2, 3, 3, 4))]; X = x+(i-(n-1)/2)*.9
        for j in range(int(l)+1):
            u, v = round(X+a*j+a*j*j*.07), y-j
            if 0 <= u < w and 0 <= v < h: px[u, v] = tuple(int(q) for q in (T[1] if j < 2 else c))+(255,)
def ouvre(a, S0, x, l, y, sens, n=11):
    """le chemin s'évase jusqu'à la largeur de l'escalier : plus un brin d'herbe entre les deux. y : la première ligne contre les marches"""
    for k in range(-2, n):
        v = y+sens*k
        if not 0 <= v < a.shape[0]: continue
        g, d = max(0, x-l//2-24), min(a.shape[1], x+l//2+24); q = S0[v, g:d].astype(int); terre = np.nonzero(q[:, 0] > q[:, 1]+4)[0]
        if len(terre) < 8: continue
        xa, xb = g+terre[0], g+terre[-1]; e = (1-(max(0, k)/n)**2)**.5; A, B = round(xa+(x-l//2+1-xa)*e) if xa > x-l//2 else xa, round(xb+(x+l//2-1-xb)*e) if xb < x+l//2 else xb
        for u in range(max(A, x-l//2), min(B, x+l//2)+1): s = u if xa <= u <= xb else 2*xa-u+2 if u < xa else 2*xb-u-2; c = S0[v, min(max(s, xa), xb)]; a[v, u, :3] = c if int(c[0]) > int(c[1])+4 else S0[v, min(terre, key=lambda q: abs(q+g-u))+g]
def butte(I, P, pas=(168, 232, 128, 200, 264, 144), g=0, h=H, escaliers=(), tex=None, marche='1'):
    """un plateau : son tracé P (des points, arrondi ici) ; devant, le tracé devient des pans droits ; escaliers : (x, largeur)"""
    p = [np.array(q, float) for q in P]
    for _ in range(3): p = [u for a, b in zip(p, p[1:]+p[:1]) for u in (a*.75+b*.25, a*.25+b*.75)]
    tex = rochers() if tex is None else tex; a = np.array(I); S0 = a[..., :3].copy(); hh, w = a.shape[:2]; M = 60; m = Image.new('L', (w+2*M, hh+2*M)); ImageDraw.Draw(m).polygon([(round(x)+M, round(y)+M) for x, y in p], fill=1); R = np.array(m) > 0; HH, W = R.shape; Yy, Xx = np.mgrid[:HH, :W]
    col = R.any(0); xs = np.nonzero(col)[0]; bas = np.where(col, HH-1-R[::-1].argmax(0), 0); coupes = [xs[0]]; i = g; esc = [(x+M-w_//2-24, x+M+w_//2+24) for x, w_ in escaliers]
    while coupes[-1] < xs[-1]-90:
        c = coupes[-1]+pas[i % len(pas)]; i += 1
        for u, v in esc: c = v+34 if u-34 < c < v+34 else c      # jamais de cran au ras d'un escalier
        coupes.append(min(c, xs[-1]+1) if xs[-1]-c > 80 else xs[-1]+1)
    haut = [int(round(np.median(bas[u:v])/24)*24) for u, v in zip(coupes, coupes[1:])]
    for k in range(1, len(haut)):
        if abs(haut[k]-haut[k-1]) < 24: haut[k] = haut[k-1]
    J = np.array([0, 1, 1, 2, 2, 1, 0, 0, -1, -1, -2, -1, 0, 0, 1, 2, 1, 0, -1, -1]); wob = J[(Yy//5) % 20]; B = np.clip(np.searchsorted(np.array(coupes), Xx-wob, side='right')-1, 0, len(haut)-1); dedans = (Xx-wob >= coupes[0]) & (Xx-wob < coupes[-1]); C_ = np.array(coupes); hh_ = np.array([-999]+haut+[-999]); dg, dd = Xx-wob-C_[B], C_[B+1]-1-(Xx-wob)      # un bout qui dépasse s'arrondit et recule
    bosse = lambda d, n: np.where(d < n, 15*(1-np.sqrt(np.maximum(0, 1-(1-np.clip(d, 0, n)/n)**2))), 0); T = np.array(haut)[B]-np.where(hh_[B] < hh_[B+1], bosse(dg, 26), 0)-np.where(hh_[B+2] < hh_[B+1], bosse(dd, 26), 0); T = np.round(T+1.3*np.sin(Xx/17.+g)+1.1*np.sin(Xx/6.3+g)).astype(int)
    som = np.where(col, R.argmax(0), HH); som_ = np.where(R.any(0), som, HH); R2 = dedans & (Yy >= som_[None, :]) & (Yy < T) ; F = dedans & (Yy >= T) & (Yy < T+h) & ~R2 & (som_[None, :] < T+h)
    # le pied des pans : coins arrondis là où ils dépassent du voisin
    libre = ~(R2 | F); cg = SO_glisse(libre, 5, 0) | SO_glisse(libre, 3, 0); cd = SO_glisse(libre, -5, 0) | SO_glisse(libre, -3, 0); F &= ~((Yy > T+h-3) & (cg | cd))
    U = R2 | F; G = SO_glisse(R2, 0, h) | F; om = (bande(G, -1, .28, 24) | bande(R2, -1, .3, 15) | bande(R2, -1, .3, 17) & (np.array([0, 1, 1, 0, 1, 0, 0, 1])[(Yy//3) % 8] > 0)) & ~U; S = np.zeros((HH, W, 3), np.uint8); S[M:-M, M:-M] = a[..., :3]; S[om] = (S[om]*.62).astype(np.uint8)
    # le dessus : l'herbe du pré, plus claire que le bas ; c'est ce qui dit « plus haut »
    k1, k2 = [np.array([list(c)[:3] for c in SO.T4[n]]).astype(int) for n in ('herbe', 'prairie')]; Sr = S.astype(int)
    for q in range(4): z = R2 & (np.abs(Sr-k1[q]).sum(-1) == 0); S[z] = k2[q]
    # la roche, son ombre sous l'herbe, son jour et son ombre aux coins
    V = tex[np.clip(Yy-T, 0, h-1), (Xx+g*37) % tex.shape[1]].astype(float); fx = np.ones((HH, W)); fx[F & (Yy > T+h-7)] *= .8; Tn = np.where(U, T, 0)
    droite = F & (dd < 5+(Yy//9 % 3)) & (hh_[B+2] < hh_[B+1]); gauche = F & (dg < 9+(Yy//7 % 3)*2) & (hh_[B] < hh_[B+1]); ombre_ = np.zeros_like(F)
    for k in range(1, 15): ombre_ |= F & (SO_glisse(Tn, -k, 0) > T+10)
    fx[ombre_] *= .74; fx[gauche] *= .74; fx[droite] *= 1.24; avance = F & ((SO_glisse(Tn, 1, 0) < T-10) | (SO_glisse(Tn, -1, 0) < T-10)); jour = F & (SO_glisse(Tn, -2, 0) < T-10) & ~avance; fx[jour] *= 1.2; V = np.clip(V*fx[..., None]*np.where(fx < .9, 1, 0)[..., None]*np.array((.97, .97, 1.06))+V*fx[..., None]*np.where(fx < .9, 0, 1)[..., None], 0, 255); V[avance] = ROC[0]; S[F] = V[F].astype(np.uint8)
    trait = F & (SO_glisse(~U, 1, 0) | SO_glisse(~U, -1, 0) | SO_glisse(~U, 0, -1)); S[trait] = ROC[0]*.6
    # l'herbe qui déborde devant : la sienne
    LV = FA.son_herbe(); D = np.clip(Yy-T, 0, LV.shape[0]-1); K = LV[D, (Xx+g*91) % 4096]; z = F & (Yy-T < LV.shape[0]); c = z & (K > 0) & (K <= 6); S[c] = VERT[K[c]]; c = z & (K > 6); S[c] = ROC[0]
    # les côtés et le fond : l'herbe du bas continue jusqu'au bord, à l'ombre du plateau ; le bord prend un filet de jour. Jamais d'aplat : on éclaire ou on assombrit l'herbe qui est là
    n1 = np.array([2, 3, 2, 4, 3, 2, 3, 4, 3, 2, 4, 2, 3, 4, 2, 3]); fr = lambda t: n1[(t//2) % 16]; teinte = lambda z, k: S.__setitem__(z, np.clip(S[z]*k, 0, 255).astype(np.uint8))
    for dx, n_, k_ in ((-1, 7, .8), (1, 4, .74)):
        z = np.zeros_like(R2)
        for k in range(1, n_+1): z |= SO_glisse(R2, dx*k, 0) & ~U & (k <= fr(Yy)+n_-4)
        teinte(z, k_); z = R2 & (SO_glisse(~U, -dx, 0) | SO_glisse(~U, -dx*2, 0)); teinte(z, np.array((1.3, 1.17, 1.3)))
        z = R2 & SO_glisse(F, -dx, 0); teinte(z, np.array((1.3, 1.17, 1.3))); cran = SO_glisse(np.where(U, T, 0), dx*2, 0) > T+10; z = F & cran & SO_glisse(R2, dx, 0); S[z] = VERT[1]; z = F & cran & SO_glisse(R2, dx*2, 0) & ~SO_glisse(R2, dx, 0); S[z] = VERT[6]
    z = np.zeros_like(R2)
    for k in range(1, 5): z |= SO_glisse(R2, 0, -k) & ~U & (k <= fr(Xx))
    teinte(z, .74); z = R2 & (SO_glisse(~U, 0, 1) | SO_glisse(~U, 0, 2)); teinte(z, np.array((1.3, 1.17, 1.3)))
    out = Image.fromarray(S[M:-M, M:-M]).convert('RGBA'); I.paste(out, (0, 0)); pied = []
    for u, v, t in zip(coupes, coupes[1:], haut): pied.append((u-M, v-M, t-M, t-M+h))
    # au pied : l'herbe remonte sur la roche par endroits, des touffes en désordre
    r = random.Random(g+5); px = I.load(); libre_ = lambda x: not any(abs(x-e) < l//2+22 for e, l in escaliers); T0 = T[0:1] if False else T
    for u, v, t, b in pied:
        x = u+r.randint(4, 30)
        while x < v-6:
            L_ = r.randint(9, 34)
            for X in range(x, min(v-4, x+L_)):
                if not (0 <= X < w and libre_(X)): continue
                y = int(T[min(HH-1, t+M), X+M])+h-M; m = min(X-x, x+L_-X)/6; n_ = int(min(1, m)*(1.5+1.6*np.sin(X*1.9)+1.3*np.sin(X*.83)))
                for j in range(max(0, n_)+1):
                    if 0 <= y-j < hh: px[X, y-j] = tuple(int(q) for q in (VERT[1] if j == n_ and n_ > 1 else VERT[2]))+(255,)
            for _ in range(r.choice((1, 1, 2, 3))): X = x+r.randint(2, max(3, L_-2)); X < v-4 and libre_(X) and touffe(I, X, int(T[min(HH-1, t+M), min(W-1, X+M)])+h-M+r.randint(0, 3), r)
            x += L_+r.choice((12, 26, 44, 70))
    for x, l in escaliers:
        t = [q for q in pied if q[0] <= x < q[1]][0][2]; e = _marches(marche, l); A_ = np.array(I); ouvre(A_, S0, x, l, t+2, -1); ouvre(A_, S0, x, l, t+94, 1, 16); I.paste(Image.fromarray(A_), (0, 0))
        o_ = np.array(e)[..., 3] > 0; q = np.zeros((o_.shape[0], o_.shape[1]+6), bool)      # l'escalier fait de l'ombre à sa gauche
        for j in range(1, 6): q[:, 6-j:6-j+o_.shape[1]] |= o_
        voile = np.zeros((*q.shape, 4), np.uint8); voile[q, 3] = 80; voile[:16] = 0; I.alpha_composite(Image.fromarray(voile), (x-e.width//2-6, t-13)); I.alpha_composite(e, (x-e.width//2, t-13))
    return pied
def planche():
    """les pièces à plat, puis une petite butte qui les montre assemblées"""
    o = Image.new('RGBA', (700, 420), (*VERT[2], 255)); o.alpha_composite(_marches('1', 64), (16, 16)); o.alpha_composite(_marches('5', 64), (134, 16)); o.alpha_composite(Image.fromarray(rochers()[:, :256].astype(np.uint8)).convert('RGBA'), (430, 34)); butte(o, [(130, 175), (350, 150), (560, 180), (580, 260), (430, 330), (200, 310), (110, 250)], g=1); return o
if __name__ == '__main__': o = planche(); o.save(os.path.join(ICI, '..', '..', 'art', 'kit', 'falaise.png')); print(o.size)
