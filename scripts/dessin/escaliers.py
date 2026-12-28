"""Les escaliers : une marche fait 7 pixels (un personnage en fait 28). Trois façons de monter, choisies le 27/12, toutes à la même place (la première marche commence au rang 13, 117 rangs en tout).
python3 escaliers.py → art/kit/escaliers.png"""
import sys; sys.dont_write_bytecode = True
import os, random, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from base import ART, hx, cerne, ferme, colle, affine, ecrit
import matiere as MT
hx_ = lambda q: np.array(hx(q)).astype(int)
GRIS = hx_('30303a 50505c 74747f 9696a0 bebec8'); ROCHE = hx_('20222e 343a4c 505869 6e7688 98a0ac'); H0, HT = 13, 117
def marche(w, p, T, r, lame=(16, 34)):
    """une marche : l'ombre au fond, qui remonte vers un nez clair, puis la contremarche ; deux ou trois dalles, jamais deux pareilles"""
    a = np.zeros((p, w, 3), int); prof = [1]+[2]*max(0, p-6)+[3, 3, 4, 1, 0]; prof = prof[-p:] if len(prof) >= p else [2]*(p-len(prof))+prof
    for y, k in enumerate(prof): a[y] = T[k]
    x = r.randint(8, lame[1]-4); joints = []
    while x < w-7: joints.append(x); x += r.randint(*lame)
    for u, v in zip([0]+joints, joints+[w]):
        s = r.choice((0, 0, -1)); nez = prof.index(4); a[nez, u:u+max(2, (v-u)*2//5)] = T[3]      # le jour vient de droite : le nez s'éteint à gauche de chaque dalle
        if s: a[1:nez, u:v] = np.where((a[1:nez, u:v] == T[3]).all(-1, keepdims=True), T[2], a[1:nez, u:v])
        if u: a[:, u] = T[0]
    return a
def volee(w, n, T, g=1, p=7, lame=(16, 34)): r = random.Random(g); return np.concatenate([marche(w, p, T, r, lame) for _ in range(n)])
def bloc(w, h, T, dt=0):
    """un bloc à sa façon : un coin de jour en haut à droite, un coin d'ombre en bas à gauche, une face sombre dessous"""
    Y, X = np.mgrid[:h, :w]; a = np.zeros((h, w, 4), int); a[..., 3] = 255; f = max(4, h//3); k = np.full((h, w), 3+dt); k[(X-(w-1))*1.2+(h-f-Y)*1.0 > -w*.35] = min(4, 4+dt); k[X*1.1+(h-f-Y) < w*.42] = 2+dt; k[Y >= h-f] = 2+dt; k[(Y >= h-f) & (X < w*.4)] = 1; k[Y == h-f] = 1; a[..., :3] = T[k]; return a
def tache(a, T, g):
    """la même taille sur un bloc de rampe : des coups de ciseau sur son dessus, une arête ébréchée"""
    r = np.random.default_rng(g); h, w = a.shape[:2]; f = max(4, h//3); d = h-f; S = sept(T); K = np.abs(a[..., None, :3]-S[None, None]).sum(-1).argmin(-1)
    for _ in range(max(2, w*d//34)):
        if d > 4: y, x, n = int(r.integers(1, d-2)), int(r.integers(1, w-4)), int(r.integers(2, 4)); K[y, x:x+n] -= 1; K[y+1, x+1:x+n+1] = np.minimum(7, K[y+1, x+1:x+n+1]+1)
    if d > 3: K[d-1] = np.minimum(7, K[d-1]+1); x = int(r.integers(2, max(3, w-4))); K[d-1, x:x+3] = 3; K[d, x:x+3] = 2
    x = int(r.integers(1, w-4)); K[h-2, x:x+3] = 1; a = a.copy(); a[..., :3] = S[np.clip(K, 0, 7)]; return a
def pose_(o, a, x, y): colle(o, cerne(np.pad(a, ((1, 1), (1, 1), (0, 0)))), x-1, y-1)
def plein(a): return np.dstack([a, np.full(a.shape[:2], 255)])
def rampe(o, x, T, y0, y1, w=12, h=13, g=None):      # des blocs qui se suivent, et un plus gros à chaque bout
    y = y0
    while y < y1-3: k = min(h, y1-y); b = bloc(w, k, T, 0); pose_(o, b if g is None else tache(b, T, g+y*3+x), x, y); y += k+1
def blocs(w=64, T=GRIS, g=1):
    """1 : de petites marches, une rampe de blocs de chaque côté"""
    m = 16; o = np.zeros((HT, w+2*m, 4), int); v = volee(w+2, 13, T, g); o[H0:H0+91, m-1:m+w+1] = plein(v); o[H0+91, m-1:m+w+1] = (0, 0, 0, 255); o[H0-1, m-1:m+w+1] = (0, 0, 0, 255)
    for x in (2, m+w+1): rampe(o, x, T, 16, 94)
    for x in (1, m+w): [pose_(o, bloc(14, 15, T), x, y) for y in (1, 94)]
    return o
def roc(w=64, T=ROCHE, g=5):
    """4 : taillé dans la roche même, usé : des nez qui ondulent, des bords irréguliers"""
    r = random.Random(g); m = 5; W = w+2*m; o = np.zeros((HT, W, 4), int); y = H0; X = np.arange(W)
    while y < H0+90:
        p = min(r.choice((7, 8, 9)), H0+94-y); a, b = r.randint(1, 4), W-r.randint(1, 4); on = np.round(1.2*np.sin(X/r.uniform(9, 14)+r.random()*6)).astype(int); s = plein(marche(W, p, T, r, (26, 48)))
        for x in range(a, b):
            for j in range(-2, p):
                q = min(p-1, max(0, j-on[x]*(j > p//3))); 0 <= y+j < HT and (j >= 0 or o[y+j, x, 3] == 0) and j >= 0 and o.__setitem__((y+j, x), s[q, x])
        y += p
    return cerne(np.pad(o, ((0, 1), (0, 0), (0, 0))))[:HT]
def palier(w=64, T=GRIS, g=7):
    """6 : deux volées et un palier au milieu, six bornes : pour une grande route"""
    m = 16; o = np.zeros((HT, w+2*m, 4), int); r = random.Random(g); h1 = volee(w+2, 5, T, g); h2 = volee(w+2, 5, T, g+1); d = np.zeros((21, w+2, 3), int)+T[3]; d[0] = T[1]; d[1] = T[2]; d[10] = T[2]; d[18] = T[4]; d[19] = T[1]; d[20] = T[0]
    for a, b, k in ((1, 10, 0), (11, 18, 1)):
        for x in range(12+k*11, w-4, 23): d[a:b, x] = T[2]; d[a+1:a+2, x+1:x+9] = T[4]
    v = np.concatenate([h1, d, h2]); o[H0:H0+91, m-1:m+w+1] = plein(v); o[H0+91, m-1:m+w+1] = (0, 0, 0, 255); o[H0-1, m-1:m+w+1] = (0, 0, 0, 255)
    for x in (2, m+w+1): rampe(o, x, T, 17, 46, 12, 14); rampe(o, x, T, 64, 94, 12, 14)
    for x in (1, m+w): [pose_(o, bloc(14, 16, T), x, y) for y in (1, 47, 94)]
    return o
# ─── les mêmes, à toute largeur et à toute hauteur : pour l'île (28/12) ───
def use(a, T, r):
    """une marche usée au milieu, là où passent les pieds : un ton plus clair, au bord brisé"""
    p, w = a.shape[:2]; c, l = w/2+r.uniform(-5, 5), w*r.uniform(.2, .29); N_ = T.sum(-1)
    for y in range(1, p-1):
        u, v = int(c-l+r.randint(-3, 3)), int(c+l+r.randint(-3, 3)); i = np.searchsorted(N_, a[y, u:v].sum(-1)); a[y, u:v] = T[np.where((i > 0) & (i < 4), i+1, i)]
    return a
MOUSSE = hx_('2c4c2a 4a7436 74a04a')
def sept(T): return np.array([T[0], T[1], (T[1]+T[2])//2, T[2], (T[2]+T[3])//2, T[3], T[4], T[4]+(255-T[4])//3]).astype(int)      # les tons d'une dalle : 0 le joint ... 5 le dessus, 6 le jour, 7 l'arête
def dalle(l, d, f, g, S):
    """une dalle taillée, comme les blocs de la carrière (R, 28/12 : « la forme est pas mal, la texture est pas suffisante ») : un dessus en facettes, des piqûres au ciseau, usé au milieu ; une arête vive, ébréchée ; `f` rangs de face, taillée en traits penchés. g dit aussi son ton : jamais deux voisines pareilles"""
    r = np.random.default_rng(g*31+7); dt = (0, -1, 0, 1, -1)[g % 5]; p = d+f; K = np.zeros((p, l), int); D = np.array([3, 4, 5, 5, 6])[MT.face(d, l, g*7+1, (.4, .8), 1.4)]+(dt if dt < 0 else 0)
    if dt > 0: D = np.maximum(D, 5)
    for _ in range(max(2, l*d//46)): y, x, n = int(r.integers(1, max(2, d-3))), int(r.integers(2, l-5)), int(r.integers(2, 5)); D[y, x:x+n] -= 1; D[min(d-1, y+1), x+1:x+n+1] = np.minimum(6, D[min(d-1, y+1), x+1:x+n+1]+1)      # des coups de ciseau : un creux, son bord au jour
    if l > 24 and g % 7 == 3:      # une fêlure, du fond jusqu'au nez
        x, s = int(l*r.uniform(.3, .7)), 1 if g % 2 else -1
        for y in range(d): D[y, x] = 1; D[y, x+1] = min(6, D[y, x+1]+1); x = min(l-4, max(3, x+s*int(r.random() < .55)))
    D[:, -1] = np.maximum(2, D[:, -1]-1); D[:, 0] = np.minimum(6, D[:, 0]+1); K[:d] = D
    if f:
        F = np.array([1, 2, 2, 3, 3])[MT.face(f, l, g*7+2, (-.35, .9), 1.)]; F[0] = 1
        for x in range(2+g % 3, l-3, 5):
            if r.random() < .4: F[1:3, x+1] = 1; F[2:4, x] = 1; F[1:3, x+2] = 4      # la face, au ciseau
        F[-1] = 0; F[-2] = np.minimum(F[-2], 1); K[d:] = F
    K[d-1] = 7; K[d-1, np.arange(l)[MT.bruit(1, l, g+4, 1, 5)[0] < .38]] = 6; K[d-1, :l//5] = 5
    for _ in range(1+l//24):      # l'arête, ébréchée
        x, n = int(r.integers(2, l-5)), int(r.integers(2, 5)); K[d-1, x:x+n] = 3; K[d-2, x:x+n] = 6
        if f: K[d, x:x+n] = 2
    return S[np.clip(K, 0, 7)]
def coupes(w, r, a=22, b=42, pris=()):
    """où tombent les joints : jamais à l'aplomb de ceux d'au-dessus"""
    for _ in range(30):
        J = [0]
        while w-J[-1] > b: J.append(J[-1]+r.randint(a, min(b, w-J[-1]-a) if w-J[-1]-a > a else a))
        if all(abs(x-y) > 5 for x in J[1:] for y in pris): break
    return J+[w]
def basse(w, p, T, r, pris=()):
    """une marche basse et longue, pour les charrettes (R, 28/12 : « ça manque d'épaisseur, pas assez de distinction entre les marches ») : le dessus de ses dalles, un nez de jour, puis une face sombre, haute de cinq rangs. Rend aussi ses joints"""
    a = np.zeros((p, w, 3), int); S = sept(T); J = coupes(w, r, pris=pris); g0 = r.randrange(1000)*5
    for i, (x, e) in enumerate(zip(J, J[1:])): a[:, x:e] = dalle(e-x, p-5, 5, g0+i, S)
    for x in J[1:-1]: a[:p-5, x] = T[1]; a[p-6:, x] = T[0]
    c, v = w/2+r.uniform(-w*.08, w*.08), max(8, w*r.uniform(.16, .24))      # usée au milieu, là où passent les pieds : un ton plus clair, au bord brisé
    for y in range(2, p-6): u0, u1 = max(1, int(c-v+r.randint(-4, 4))), min(w-1, int(c+v+r.randint(-4, 4))); k = np.abs(a[y, u0:u1, None]-S[None]).sum(-1).argmin(1); a[y, u0:u1] = S[np.where((k > 1) & (k < 5), k+1, k)]
    for s in (1, -1):      # un peu de mousse aux deux bouts, où personne ne marche
        if r.random() < .3: x0, n = r.randint(1, 5), r.randint(3, 7); xs = [(x0+k if s > 0 else w-1-x0-k) for k in range(n)]; [a.__setitem__((p-7-int(k % 3 == 1), x), MOUSSE[1+(k % 2)]) for k, x in enumerate(xs)]; [a.__setitem__((p-6, x), MOUSSE[0]) for x in xs[1:-1]]
    a[0] = (a[0]+3*T[1])//4; a[1] = (a[1]+T[2])//2; return a, J[1:-1]      # l'ombre de la marche d'au-dessus
def seuil(w, T, r, p=12):
    """l'arrivée en haut (R, 28/12) : un rang de grandes dalles entre les deux bornes, de la pierre de l'escalier ; il coupe la bordure du mur et mord sur le chemin, chaque dalle un peu plus ou un peu moins"""
    a = np.zeros((p, w, 4), int); S = sept(T); J = coupes(w, r, 22, 36); g0 = r.randrange(1000)*5
    for i, (x, e) in enumerate(zip(J, J[1:])):
        h = r.randint(0, 3); z = a[h:, x:e]; z[..., 3] = 255; z[..., :3] = dalle(e-x, p-h, 0, g0+i, S); z[0, :, :3] = T[0]; z[1, 1:-1, :3] = np.where(np.arange(e-x-2)[:, None] % 13 < 9, T[4], T[3]); z[:, 0, :3] = T[0]
        for q in (0, -1): z[0, q, 3] = 0; z[1, q, :3] = T[0]
    return a
def noble(w, p, T, r, pris=(), f=5):
    """la marche d'un roi (R, 28/12) : les blocs du mur noble (`falaises.dalle_`), longs et réguliers, un nez poli d'un seul trait, une face franche ; ni mousse, ni fêlure, à peine usée au milieu"""
    import falaises as FA
    P = [tuple(int(v) for v in c) for c in T]; I = np.zeros((p+1, w+1, 3), int); J = coupes(w, r, 34, 58, pris); d = p-f; S = sept(T)
    for i, (x, e) in enumerate(zip(J, J[1:])):
        FA.dalle_(I, x, -1, e+1, d+1, P, 3 if r.random() < .72 else 2, 0); y, u = r.randint(3, max(3, d-3)), r.randint(x+4, max(x+4, e-9)); n = r.randint(2, 4)
        if d > 6: I[y, u:u+n] = S[2]; I[y+1, u+1:u+n+1] = S[6]
        I[d:, x:e] = S[2]; I[d, x:e] = T[1]; I[p-1, x:e] = T[0]; I[d+1:p-1, max(x, e-(e-x)//3):e] = S[3]; I[d+1:p-1, x:x+(e-x)//4] = T[1]; I[d-1, x:e] = S[7]; I[d-1, x:x+(e-x)//4] = T[4]
    for x in J[1:-1]: I[:d, x] = T[1]; I[d:, x] = T[0]
    I[0] = (I[0]+3*T[1])//4; I[1] = (I[1]+T[2])//2; return I[:p, :w], J[1:-1]
def pilier(o, x, y, T, l=18, h=19):
    """le bout d'une rampe noble : un pilier carré, son chapeau de pierre à quatre pans, sa face"""
    S = sept(T); a = np.zeros((h, l, 4), int); a[..., 3] = 255; c = l-5; Y, X = np.mgrid[:c, :l]; u, v = np.minimum(X, l-1-X), np.minimum(Y, c-1-Y); k = np.where(v*l < u*c, np.where(Y < c/2, 6, 3), np.where(X > l/2, 7, 4)); k = np.where((np.abs(X-(l-1)/2) < 2.6) & (np.abs(Y-(c-1)/2) < 1.6), 6, k); a[:c, :, :3] = S[k]
    a[c, :, :3] = S[1]; a[c+1:, :, :3] = S[2]; a[c+1:, l*2//3:, :3] = S[3]; a[c+1:, :l//4, :3] = S[1]; a[h-1, :, :3] = S[1]; pose_(o, a, x, y)
def droit(k, w, L, T=GRIS, g=1):
    """de face : `L` rangs de marches entre deux rampes de blocs ('1'), avec un palier au milieu ('6'), taillées dans la roche ('4'), ou les longues dalles basses d'une pente pour les charrettes ('pente'). Rend l'image et le rang de sa première marche"""
    r = random.Random(g); m = 10 if k == '4' else 16; H0 = 17; n = max(2, round(L/7)); L = n*7; o = np.zeros((H0+L+13, w+2*m, 4), int)
    if k == '4':
        W = w+2*m; X = np.arange(W); y = H0
        while y < H0+L-3:
            p = min(r.choice((7, 8, 9)), H0+L-y); a, b = r.randint(1, 9), W-r.randint(1, 9); on = np.round(1.7*np.sin(X/r.uniform(8, 13)+r.random()*6)).astype(int); s = plein(use(marche(W, p, T, r, (26, 48)), T, r)); J = np.arange(p)[:, None]; q = np.clip(J-on[None]*(J > p//3), 0, p-1); o[y:y+p, a:b] = s[q, X[None]][:, a:b]; y += p
        return cerne(o), H0
    if k == 'pente':
        c = max(2, round(L/15)); v, pris = [], ()
        for i in range(c): q, pris = basse(w+2, round(L*(i+1)/c)-round(L*i/c), T, r, pris); v.append(q)
        v = np.concatenate(v)
    elif k == 'noble':      # une grande volée a son palier au milieu
        pal = L > 90; d = 26 if pal else 0; c = max(2, round((L-d)/(15 if L < 80 else 12))); v, pris = [], (); mi = c//2 if pal else -1
        for i in range(c):
            q, pris = noble(w+2, round((L-d)*(i+1)/c)-round((L-d)*i/c)+(d if i == mi else 0), T, r, pris); v.append(q)
        v = np.concatenate(v)
    elif k == '6' and n >= 9:
        d = 21; h1 = (L-d)//2//7; h2 = (L-d)//7-h1; reste = L-d-(h1+h2)*7; P = np.array([T[0], T[2], T[2], T[3], T[4], T[3]])[np.minimum(MT.dallage(w+2, d+reste, g, 12, larg=(20, 28, 38), mousse=2), 4)]; P[0] = T[1]; P[-3] = T[4]; P[-2] = T[1]; P[-1] = T[0]; v = np.concatenate([volee(w+2, h1, T, g), P, volee(w+2, h2, T, g+1)])
    else: v = volee(w+2, n, T, g)
    o[H0:H0+L, m-1:m+w+1] = plein(v); o[H0+L, m-1:m+w+1] = (0, 0, 0, 255); s_ = seuil(w+2, T, r, 16) if k != "noble" else plein(noble(w+2, 16, T, r, (), 0)[0]); o[H0-len(s_):H0, m-1:m+w+1] = s_; bornes = [H0-12]+([H0+h1*7-1] if k == '6' and n >= 9 else [])+[H0+L-10]
    if k == 'noble':      # la rampe : les dalles du couronnement, un pilier à chaque bout
        import falaises as FA
        for x in (2, m+w+1):
            I = np.zeros((o.shape[0], 14, 3), int); FA.dalle_(I, 0, 6, 14, H0+L//2+2, [tuple(int(v) for v in c) for c in T], 3, 0); FA.dalle_(I, 0, H0+L//2+1, 14, H0+L-2, [tuple(int(v) for v in c) for c in T], 3, 0); o[6:H0+L-2, x-1:x+13, :3] = I[6:H0+L-2]; o[6:H0+L-2, x-1:x+13, 3] = 255; o[6:H0+L-2, [x-1, x+12], :3] = 0
        for x in (1, m+w-1): [pilier(o, x, y, T, 16) for y in (2, H0+L-9)]
        return o, H0
    for x in (2, m+w+1): [rampe(o, x, T, a+15, b, 12, 13, g) for a, b in zip(bornes, bornes[1:])]
    for x in (1, m+w): [pose_(o, tache(bloc(14, 15, T), T, g*5+x+y), x, y) for y in bornes]
    return o, H0
def cote(w, L, H, T, roc, est=True, pente=False, g=1):
    """de côté : on descend vers l'est (ou vers l'ouest) ; on voit le dessus de chaque marche, et sous elle ce qui la porte, en gradins, dans la matière `roc` (H rangs). Rend l'image ; la première marche est au bord, le rang 0 est le bout du fond"""
    r = random.Random(g); n = max(3, round(L/(20 if pente else 9))); o = np.zeros((w+H+4, L+2, 4), int); D = MT.dallage(w, L+2, g, L/n, larg=(18, 26, 34), mousse=.85).T if pente else None
    for i in range(n):
        a, b = round(L*i/n), round(L*(i+1)/n); z = round(H*(1-(i+.6)/n)); c = np.zeros((w, b-a, 3), int)+T[3]
        if pente: c = np.array([T[1], T[1], T[2], T[3], (T[3]+T[4])//2, (62, 112, 44)]).astype(int)[D[:w, a:b]]
        else:
            y = r.randint(8, 22)
            while y < w-6: c[y] = T[0]; c[y+1, 2:-2] = T[4] if r.random() < .6 else T[3]; y += r.randint(16, 30)
            if r.random() < .3: u = r.randint(2, w-12); c[u:u+r.randint(5, 10)] = np.where((c[u:u+1] == T[3]).all(-1, keepdims=True), T[2], c[u:u+1])
        c[:, 0] = T[1]; c[:, 1] = (T[1]+T[2])//2; c[:, -2] = T[4]; c[:, -1] = T[1]
        o[1:1+w, 1+a:1+b, :3] = c; o[1:1+w, 1+a:1+b, 3] = 255; f = roc[:z, (np.arange(a, b)+g*7) % roc.shape[1]].astype(int)
        if z > 0: f = (f*np.linspace(1, .8, z)[:, None, None]).astype(int); f[0] = T[1]; f[1:2] = T[0]; o[1+w:1+w+z, 1+a:1+b, :3] = f; o[1+w:1+w+z, 1+a:1+b, 3] = 255
    if not est: o = o[:, ::-1]; j = (o[..., :3] == T[4]).all(-1)      # le jour vient de droite : vers l'ouest, c'est l'ombre de la marche d'au-dessus qui se voit
    return cerne(o)
TOUS = {'1': ('Petites marches', blocs), '4': ('Taillé dans la roche', roc), '6': ('Avec un palier', palier)}      # choisis le 27/12 ; la rampe lisse, l'éventail et les rondins : pas retenus
def fait(k, w=64, bord=None):      # bord : la pierre claire d'une muraille
    f = TOUS[k][1]; T = GRIS if bord is None else np.array([np.array(bord[0])*.66, *bord]).astype(int); a = f(w) if bord is None else f(w, T); return Image.fromarray(np.clip(affine(ferme(a), T[0]), 0, 255).astype(np.uint8))
def planche():
    import monde as M, kit_falaise as KF
    from paysages import Lieu
    CW, CH = 310, 262; o = Lieu((CW*3)//16+2, CH//16+2).rend().convert('RGBA').crop((0, 0, CW*3, CH)); G = ('hugo_ferrand', 'guillemette_sillon', 'alan_comptoir')
    for i, (k, (nom, f)) in enumerate(TOUS.items()):
        X, Y = i*CW, 0; c = o.crop((X, Y, X+CW, Y+CH)); KF.butte(c, [(40, 30), (160, 16), (280, 34), (296, 80), (272, 104), (180, 128), (90, 126), (24, 102), (20, 60)], pas=(300,), g=1, escaliers=[(155, 64)], marche=k); M.pose_(c, 140, 158, M.Q(G[i % 3]), 'N'); M.pose_(c, 172, 206, M.Q(G[(i+1) % 3]), 'N'); o.paste(c, (X, Y)); ecrit(o, X+8, Y+8, f'{k}. {nom}')
    return o
if __name__ == '__main__': o = planche(); o.convert('RGB').save(os.path.join(ART, 'kit', 'escaliers.png')); print(o.size)
