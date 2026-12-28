"""La matière des grandes faces de pierre (28/12) : plus jamais un aplat et un trait de lumière au bord (« ça s'essouffle, ça fait 3D bizarre »).
Sa méthode : la forme, puis l'ombre et le jour en quatre teintes, par taches franches qui fondent en marches (son escalier, `rendus/escalier.png`), puis un détail qui casse la forme : un coin mangé, une fêlure, une petite pierre de calage, de la mousse dans un joint.
On dessine à plat, dans le repère de la pierre ; la pièce (droite, ou de trois quarts comme `pontlevis.py`) y prend ses tons."""
import numpy as np
def bruit(h, w, g, ey, ex):
    """un bruit doux, de 0 à 1 : une valeur tous les ey × ex pixels, fondue entre elles"""
    r = np.random.default_rng(abs(int(g))); H, W = int(h/ey)+3, int(w/ex)+3; q = r.random((H, W)); y = np.arange(h)/ey+r.random(); x = np.arange(w)/ex+r.random(); i, j = y.astype(int), x.astype(int); f = lambda t: t*t*(3-2*t); a, b = f(y-i)[:, None], f(x-j)[None]
    return (q[i][:, j]*(1-a)+q[i+1][:, j]*a)*(1-b)+(q[i][:, j+1]*(1-a)+q[i+1][:, j+1]*a)*b
def franc(t, n=2):
    """des taches franches : un pixel seul prend le ton de ses voisins"""
    for _ in range(n):
        p = np.pad(t, 1, mode='edge'); v = np.stack([p[1+i:p.shape[0]-1+i, 1+j:p.shape[1]-1+j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); c = np.stack([(v == k).sum(0) for k in range(int(t.max())+1)]); t = np.where(c.max(0) >= 5, c.argmax(0), t)
    return t
def face(h, w, g, jour=(-.5, 1), fort=1.):
    """les tons d'une pierre, de 1 (creux) à 4 (jour) : le jour vient d'un côté (`jour` : x, y), par taches"""
    y, x = np.mgrid[:h, :w]; u, v = x/max(1, w-1), y/max(1, h-1); p = (u*jour[0]+(1-v)*jour[1]); p = (p-p.min())/max(1e-6, np.ptp(p)); b = bruit(h, w, g, max(4, h*.3), max(7, w*.22)); f = bruit(h, w, g+77, 3.2, 8)
    return franc(np.digitize(p*.62*fort+b*.62+f*.22, (.4, .8, 1.08))+1)
def dallage(la, lb, g=0, rang=28, usure=None, larg=(22, 34, 44, 56), mousse=.72):
    """un sol de grandes dalles taillées, la × lb : des rangs de largeurs inégales, une dalle parfois coupée en deux par de plus petites. Rend les tons : 0 le joint, 1 à 4 la pierre, 5 la mousse. `usure` (de, à) : là où tout le monde marche, la pierre est plus claire et plus lisse"""
    r = np.random.default_rng(abs(int(g))); T = np.zeros((lb, la), int); H = []
    y = 0
    while y < lb: k = int(rang+r.integers(-4, 5)); k = lb-y if lb-y-k < rang*.6 else k; H.append((y, k)); y += k
    P = []; av = []
    for y, k in H:
        x, B = 0, []
        while x < la:
            l = int(r.choice(larg)); l = la-x if la-x-l < larg[0]*.8 else l
            if any(abs(x+l-b) < 6 for b in av) and la-x-l > 26: l += 9      # deux joints ne se suivent pas d'un rang à l'autre
            B.append(x+l)
            if l > 30 and r.random() < .22: c = int(k*r.uniform(.4, .6)); P += [(x, y, l, c), (x, y+c, l//2+3, k-c), (x+l//2+3, y+c, l-l//2-3, k-c)]
            else: P.append((x, y, l, k))
            x += l
        av = B
    for n, (x, y, l, k) in enumerate(P):
        h, w = k-1, l-1
        if h < 3 or w < 3: continue
        t = face(h, w, g*131+n, fort=r.uniform(.75, 1.15))
        if r.random() < .3: t = np.clip(t-1, 1, 4)      # une pierre plus sombre que ses voisines
        if usure: m = (np.arange(x, x+w) > usure[0]) & (np.arange(x, x+w) < usure[1]); t[:, m] = np.clip(t[:, m], 2, 4)
        t[-1] = 1; t[:, -1] = np.minimum(t[:, -1], 2); s = int(r.integers(int(w*.2), max(int(w*.2)+1, int(w*.8)))); t[0, 1:s] = 4; t[1, 2:max(3, s-6)] = np.maximum(t[1, 2:max(3, s-6)], 3)      # l'arête : le jour en haut, par un bout seulement
        for cy, cx, dy, dx in ((0, 0, 1, 1), (0, w-1, 1, -1), (h-1, 0, -1, 1), (h-1, w-1, -1, -1)):      # un coin mangé
            z = int(r.choice((1, 1, 2, 2, 4, 6))) if min(h, w) > 14 else int(r.random() < .5)
            for i in range(z):
                for j in range(z-i): t[cy+dy*i, cx+dx*j] = 0
        if w > 26 and r.random() < .34:      # une fêlure : elle part d'un bord, en marches, un filet de jour dessous
            fx, fy = int(r.integers(8, w-8)), 0; L = int(r.integers(int(h*.4), h)); s_ = int(r.choice((-1, 1)))
            while fy < L and 1 < fx < w-2:
                t[fy, fx] = 0
                if t[fy, fx-1]: t[fy, fx-1] = 4
                if r.random() < .55: fx += s_; t[fy, fx] = 0
                fy += 1
        for _ in range(int(r.integers(0, 3))):      # un éclat : un petit creux et son bord au jour
            if h < 12: break
            a, b = int(r.integers(3, max(4, w-6))), int(r.integers(3, max(4, h-4)))
            if b+1 < h and a+4 < w: t[b, a:a+4] = 1; t[b+1, a+1:a+4] = 4
        T[y:y+h, x:x+w] = t
    j = T == 0; m = bruit(lb, la, g+5, 14, 20) > mousse; p = np.pad(j, 2); v = np.zeros_like(j)      # la mousse : dans quelques joints, et un peu sur leurs bords
    for i in range(-1, 2):
        for k in range(-2, 3): v |= p[2+i:2+i+lb, 2+k:2+k+la]
    T[(v & m & (bruit(lb, la, g+9, 2.5, 4) > .42))] = 5
    return T
if __name__ == '__main__':
    from PIL import Image
    P = np.array([(38, 54, 50), (84, 116, 102), (104, 138, 124), (124, 160, 144), (164, 198, 180), (70, 116, 44)]); a = P[dallage(230, 110, 3, usure=(60, 170))].astype(np.uint8); Image.fromarray(a).resize((920, 440), 0).save(__import__('sys').argv[1])
