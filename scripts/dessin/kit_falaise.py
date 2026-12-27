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
GRAINS = [(6, 6, 26), (42, 3, 34), (84, 8, 28), (120, 4, 32), (160, 7, 34), (204, 3, 30), (238, 8, 24), (20, 25, 34), (64, 27, 30), (100, 24, 26), (140, 28, 36), (186, 24, 30), (222, 27, 30), (252, 24, 20), (2, 45, 26), (40, 48, 36), (82, 44, 30), (118, 48, 28), (156, 46, 26), (198, 48, 36), (236, 45, 28), (24, 68, 36), (66, 66, 30), (104, 69, 34), (146, 66, 32), (182, 70, 28), (216, 67, 32), (250, 70, 26)]      # le milieu de chaque bloc, posé à la main ; le troisième : sa largeur
@functools.lru_cache(None)
def roche(L=256):
    """un pan de roche, à sa façon : de gros blocs, un coin de jour en haut à droite, le reste sombre ; pas de hachures. Se répète en largeur"""
    Y, X = np.mgrid[:H, :L].astype(float); X = X+1.2*np.sin(Y/7.)+.6*np.sin(Y/3.1); Yg = Y+1.3*np.sin(X/12.8*np.pi/2)+.5*np.sin(X/4.*np.pi/4); d = []
    for x, y, l in GRAINS: a = np.abs((X-x+L/2) % L-L/2); d.append(np.hypot(a*20/l, (Yg-y)*1.0))
    d = np.array(d); o = np.sort(d, 0); q = d.argmin(0); joint = o[1]-o[0]; r = random.Random(4); I = np.zeros((H, L), int)
    for k, (x, y, l) in enumerate(GRAINS):
        m = q == k; dx = (X-x+L/2) % L-L/2; s = dx*.55*24/l-(Yg-y); s = s/max(1, s[m].max()); clair = (k*5) % 7 in (0, 2, 5); moyen = (k*5) % 7 in (1, 4); I[m] = 2; I[m & (s > (.12 if clair else .5 if moyen else .8))] = 3
        if clair: I[m & (s > .62)] = 4
        I[m & (s < -.62)] = 1
    t = (joint > 1.5) & (joint < 3.1) & (np.roll(q, 2, 0) != q); I[t] = np.minimum(I[t]+1, 5 if False else 4); I[joint <= 1.5] = 0; return I
@functools.lru_cache(None)
def escalier(w=64):
    """les marches et les montants de l'utilisateur ; plus large, on remet ses marches bout à bout, décalées d'un rang"""
    n = np.array(Image.open(os.path.join(ICI, '..', '..', 'art', 'patrons', 'rendus', 'escalier.png')).convert('RGBA')); o = np.zeros((117, w+38, 4), np.uint8); noir = lambda y: (n[y, 24:60, :3].sum(-1) < 40).mean() > .8; Y = [y for y in range(12, 112) if noir(y) and not noir(y-1)]
    for k, (y0, y1) in enumerate(zip(Y, Y[1:])):
        x = 18; d = (0, 11, 4, 15, 7, 13, 0)[k % 7]; j = k; tour_ = 0
        while x < 21+w:
            c = min(41-d, 21+w-x); s = n[Y[j]:Y[j+1], 22+d:22+d+c]; s = s[np.minimum(np.arange(y1-y0), len(s)-1)]; o[y0:y1, x:x+c] = s
            if tour_: o[y0:y1, x, :3] = 0
            x += c; tour_ += 1; d = 0; j = [q for q in (0, 1, 2, 4, 5) if q != j][(k*2+tour_) % 4]
    o[Y[-1], 18:21+w] = (0, 0, 0, 255)
    for X in (0, 18+w): o[2:21, X:X+20] = n[2:21, 4:24]; o[21:95, X+2:X+19] = n[21:95, 6:23]; o[95:115, X:X+20] = n[95:115, 4:24]
    return Image.fromarray(o)
def bande(m, dx, dy, n):
    """la trace d'une forme que l'on pousse de n crans"""
    r = np.zeros_like(m)
    for k in range(1, n+1): r |= SO_glisse(m, round(dx*k), round(dy*k))
    return r
def SO_glisse(m, dx, dy): r = np.zeros_like(m); h, w = m.shape; r[max(0, dy):h+min(0, dy), max(0, dx):w+min(0, dx)] = m[max(0, -dy):h+min(0, -dy), max(0, -dx):w+min(0, -dx)]; return r
def butte(I, P, pas=(168, 232, 128, 200, 264, 144), g=0, h=H, escaliers=()):
    """un plateau : son tracé P (des points, arrondi ici) ; devant, le tracé devient des pans droits ; escaliers : (x, largeur)"""
    p = [np.array(q, float) for q in P]
    for _ in range(3): p = [u for a, b in zip(p, p[1:]+p[:1]) for u in (a*.75+b*.25, a*.25+b*.75)]
    a = np.array(I); hh, w = a.shape[:2]; M = 60; m = Image.new('L', (w+2*M, hh+2*M)); ImageDraw.Draw(m).polygon([(round(x)+M, round(y)+M) for x, y in p], fill=1); R = np.array(m) > 0; HH, W = R.shape; Yy, Xx = np.mgrid[:HH, :W]
    col = R.any(0); xs = np.nonzero(col)[0]; bas = np.where(col, HH-1-R[::-1].argmax(0), 0); coupes = [xs[0]]; i = g; esc = [(x+M-w_//2-24, x+M+w_//2+24) for x, w_ in escaliers]
    while coupes[-1] < xs[-1]-90:
        c = coupes[-1]+pas[i % len(pas)]; i += 1
        for u, v in esc: c = v+34 if u-34 < c < v+34 else c      # jamais de cran au ras d'un escalier
        coupes.append(min(c, xs[-1]+1) if xs[-1]-c > 90 else xs[-1]+1)
    haut = [int(round(np.median(bas[u:v])/24)*24) for u, v in zip(coupes, coupes[1:])]
    for k in range(1, len(haut)):
        if abs(haut[k]-haut[k-1]) < 24: haut[k] = haut[k-1]
    J = np.array([0, 1, 1, 2, 2, 1, 0, 0, -1, -1, -2, -1, 0, 0, 1, 2, 1, 0, -1, -1]); wob = J[(Yy//5) % 20]; B = np.clip(np.searchsorted(np.array(coupes), Xx-wob, side='right')-1, 0, len(haut)-1); dedans = (Xx-wob >= coupes[0]) & (Xx-wob < coupes[-1]); C_ = np.array(coupes); hh_ = np.array([-999]+haut+[-999]); dg, dd = Xx-wob-C_[B], C_[B+1]-1-(Xx-wob)      # un bout qui dépasse s'arrondit et recule
    bosse = lambda d, n: np.where(d < n, 15*(1-np.sqrt(np.maximum(0, 1-(1-np.clip(d, 0, n)/n)**2))), 0); T = np.array(haut)[B]-np.where(hh_[B] < hh_[B+1], bosse(dg, 26), 0)-np.where(hh_[B+2] < hh_[B+1], bosse(dd, 26), 0); T = np.round(T).astype(int)
    som = np.where(col, R.argmax(0), HH); som_ = np.where(R.any(0), som, HH); R2 = dedans & (Yy >= som_[None, :]) & (Yy < T) ; F = dedans & (Yy >= T) & (Yy < T+h) & ~R2 & (som_[None, :] < T+h)
    # le pied des pans : coins arrondis là où ils dépassent du voisin
    libre = ~(R2 | F); cg = SO_glisse(libre, 5, 0) | SO_glisse(libre, 3, 0); cd = SO_glisse(libre, -5, 0) | SO_glisse(libre, -3, 0); F &= ~((Yy > T+h-3) & (cg | cd))
    U = R2 | F; G = SO_glisse(R2, 0, h) | F; om = (bande(G, -1, .28, 24) | bande(R2, -1, .3, 15)) & ~U; S = np.zeros((HH, W, 3), np.uint8); S[M:-M, M:-M] = a[..., :3]; S[om] = (S[om]*.62).astype(np.uint8)
    # le dessus : l'herbe du pré, plus claire que le bas ; c'est ce qui dit « plus haut »
    k1, k2 = [np.array([list(c)[:3] for c in SO.T4[n]]).astype(int) for n in ('herbe', 'prairie')]; Sr = S.astype(int)
    for q in range(4): z = R2 & (np.abs(Sr-k1[q]).sum(-1) == 0); S[z] = k2[q]
    # la roche, son ombre sous l'herbe, son jour et son ombre aux coins
    V = roche()[np.clip(Yy-T, 0, h-1), (Xx+g*37) % 256].copy(); V[F & (Yy > T+h-8) & (V > 0)] -= 1; av = R2 | F; plus_bas = lambda dx: SO_glisse(T, dx, 0)
    droite, gauche = np.zeros_like(F), np.zeros_like(F)
    
    droite = F & (dd < 5+(Yy//9 % 3)) & (hh_[B+2] < hh_[B+1]); gauche = F & (dg < 9+(Yy//7 % 3)*2) & (hh_[B] < hh_[B+1])
    for k in range(1, 15): z = F & (SO_glisse(np.where(U, T, 0), -k, 0) > T+6); V[z & ~droite & (V > 1)] -= (k == 14 or 0)*0; ombre__ = z if k == 1 else ombre__ | z
    V[ombre__ & (V > 0)] -= 1; V[droite & (V > 0)] = np.minimum(V[droite & (V > 0)]+1, 5); V[gauche & (V > 1)] -= 1; avance = F & ((SO_glisse(np.where(U, T, 0), 1, 0) < T-6) | (SO_glisse(np.where(U, T, 0), -1, 0) < T-6)); jour = F & (SO_glisse(np.where(U, T, 0), -2, 0) < T-6) & ~avance; V[jour & (V > 0)] = np.minimum(V[jour & (V > 0)]+1, 5); V[avance] = 0; S[F] = ROC[V[F]]
    trait = F & (SO_glisse(~U, 1, 0) | SO_glisse(~U, -1, 0) | SO_glisse(~U, 0, -1)); S[trait] = ROC[0]*.6
    # l'herbe qui déborde devant : la sienne
    LV = FA.son_herbe(); D = np.clip(Yy-T, 0, LV.shape[0]-1); K = LV[D, (Xx+g*91) % 4096]; z = F & (Yy-T < LV.shape[0]); c = z & (K > 0) & (K <= 6); S[c] = VERT[K[c]]; c = z & (K > 6); S[c] = ROC[0]
    # les côtés et le fond : un bord éclairé, puis une frange de brins, puis l'ombre ; jamais de pierre
    n1 = np.array([6, 9, 7, 11, 8, 6, 10, 12, 8, 7, 10, 6, 9, 11, 7, 8]); fr = lambda t: n1[(t//2) % 16]
    for dx in (-1, 1):
        av = R2
        for k in range(1, 13):      # une pente d'herbe : des brins qui tombent, à l'ombre à gauche, au jour à droite
            z = SO_glisse(R2, dx*k, 0) & ~U & ~av; av = av | z; L_ = fr(Yy-k//2)-(2 if dx > 0 else 0); S[z & (k <= L_)] = VERT[2 if dx < 0 else 1]
            if k < 3 and dx > 0: S[z] = VERT[2]
        z = R2 & SO_glisse(~U, -dx, 0); S[z] = VERT[4]; z = R2 & SO_glisse(~U, -dx*2, 0); S[z] = VERT[4]
        z = R2 & SO_glisse(F, -dx, 0); S[z] = VERT[4]; cran = SO_glisse(np.where(U, T, 0), dx*2, 0) > T+10; z = F & cran & SO_glisse(R2, dx, 0); S[z] = VERT[1]; z = F & cran & SO_glisse(R2, dx*2, 0) & ~SO_glisse(R2, dx, 0); S[z] = VERT[6]
    z = R2 & (SO_glisse(~U, 0, 1) | SO_glisse(~U, 0, 2)); S[z] = VERT[4]; av = R2
    for k in range(1, 6): z = SO_glisse(R2, 0, -k) & ~U & ~av; av = av | z; L_ = fr(Xx)//3+1; S[z & (k <= L_)] = VERT[1]
    out = Image.fromarray(S[M:-M, M:-M]).convert('RGBA'); I.paste(out, (0, 0)); pied = []
    for u, v, t in zip(coupes, coupes[1:], haut): pied.append((u-M, v-M, t-M, t-M+h))
    # au pied : des touffes et deux ou trois pierres tombées, contre la roche
    r = random.Random(g+5); d = ImageDraw.Draw(I)
    for u, v, t, b in pied:
        for x in range(u+14, v-10, 38):
            x += r.randint(-8, 8)
            if any(abs(x-e) < l//2+26 for e, l in escaliers): continue
            for i in range(-6, 7, 2): z = r.choice((3, 4, 5, 7)); d.line((x+i, b, x+i, b-z), fill=tuple(VERT[r.choice((2, 3, 4))])); d.point((x+i, b+1), fill=tuple(VERT[1]))
    for x, l in escaliers:
        t = [q for q in pied if q[0] <= x < q[1]][0][2]; e = escalier(l); I.alpha_composite(e, (x-e.width//2, t-13))
    return pied
def planche():
    """les pièces à plat, puis une petite butte qui les montre assemblées"""
    o = Image.new('RGBA', (700, 420), (*VERT[2], 255)); o.alpha_composite(escalier(64), (16, 16)); o.alpha_composite(escalier(122), (134, 16)); o.alpha_composite(Image.fromarray(ROC[roche()]).convert('RGBA'), (430, 34)); butte(o, [(130, 175), (350, 150), (560, 180), (580, 260), (430, 330), (200, 310), (110, 250)], g=1); return o
if __name__ == '__main__': o = planche(); o.save(os.path.join(ICI, '..', '..', 'art', 'kit', 'falaise.png')); print(o.size)
