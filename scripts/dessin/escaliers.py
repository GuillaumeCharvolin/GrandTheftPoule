"""Les escaliers : une marche fait 7 pixels (un personnage en fait 28). Six façons de monter, toutes à la même place (la première marche commence au rang 13, 117 rangs en tout).
python3 escaliers.py → art/kit/escaliers.png"""
import sys; sys.dont_write_bytecode = True
import os, random, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from kit_styles import hx, cerne, colle, affine, VERTG
hx_ = lambda q: np.array(hx(q)).astype(int)
GRIS = hx_('30303a 50505c 74747f 9696a0 bebec8'); VERTE = np.array([VERTG[0]*.66, *VERTG]).astype(int); ROCHE = hx_('20222e 343a4c 505869 6e7688 98a0ac'); BOIS = hx_('2c1608 50290f 7c451c a86a30 cf9550'); TERRE = hx_('6e5236 927048 b08c60 c4a276 d6b88c'); H0, HT = 13, 117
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
def pose_(o, a, x, y): colle(o, cerne(np.pad(a, ((1, 1), (1, 1), (0, 0)))), x-1, y-1)
def plein(a): return np.dstack([a, np.full(a.shape[:2], 255)])
def rampe(o, x, T, y0, y1, w=12, h=13):      # des blocs qui se suivent, et un plus gros à chaque bout
    y = y0
    while y < y1-3: k = min(h, y1-y); pose_(o, bloc(w, k, T, 0), x, y); y += k+1
def blocs(w=64, T=GRIS, g=1):
    """1 : de petites marches, une rampe de blocs de chaque côté"""
    m = 16; o = np.zeros((HT, w+2*m, 4), int); v = volee(w+2, 13, T, g); o[H0:H0+91, m-1:m+w+1] = plein(v); o[H0+91, m-1:m+w+1] = (0, 0, 0, 255); o[H0-1, m-1:m+w+1] = (0, 0, 0, 255)
    for x in (2, m+w+1): rampe(o, x, T, 16, 94)
    for x in (1, m+w): [pose_(o, bloc(14, 15, T), x, y) for y in (1, 94)]
    return o
def muret(w=64, T=GRIS, g=2):
    """2 : une rampe lisse, une longue pierre en pente de chaque côté"""
    m = 11; o = np.zeros((HT, w+2*m, 4), int); v = volee(w+2, 13, T, g); o[H0:H0+91, m-1:m+w+1] = plein(v); o[H0+91, m-1:m+w+1] = (0, 0, 0, 255); o[H0-1, m-1:m+w+1] = (0, 0, 0, 255)
    for x in (1, m+w+1):
        a = np.zeros((104, 9, 4), int); a[..., 3] = 255; a[..., :3] = T[3]; a[:, 6:, :3] = T[4]; a[:, 0, :3] = T[2]; a[:2, :, :3] = T[4]; a[-9:, :, :3] = T[2]; a[-9:, :3, :3] = T[1]; a[-10, :, :3] = T[1]
        for y in (29, 60): a[y, :, :3] = T[1]; a[y+1, 3:, :3] = T[4]
        pose_(o, a, x, 7)
    return o
def eventail(w=64, T=GRIS, g=3):
    """3 : les marches s'élargissent vers le bas, sans rampe"""
    r = random.Random(g); L = [0, 0, 0, 1, 2, 3, 5, 7, 9, 12, 15, 19, 23]; m = L[-1]+3; o = np.zeros((HT, w+2*m, 4), int)
    for k, e in enumerate(L):
        a = plein(marche(w+2*e+2, 7, T, r)); a[-1, (0, 1, -1, -2), 3] = 0; a[-2, (0, -1), 3] = 0; y = H0+7*k; o[y:y+7, m-e-1:m+w+e+1] = np.where(a[..., 3:] > 0, a, o[y:y+7, m-e-1:m+w+e+1])
    q = cerne(np.pad(o, ((0, 1), (0, 0), (0, 0))))[:HT]; return q
def roc(w=64, T=ROCHE, g=5):
    """4 : taillé dans la roche même, usé : des nez qui ondulent, des bords irréguliers"""
    r = random.Random(g); m = 5; W = w+2*m; o = np.zeros((HT, W, 4), int); y = H0; X = np.arange(W)
    while y < H0+90:
        p = min(r.choice((7, 8, 9)), H0+94-y); a, b = r.randint(0, 4), W-r.randint(0, 4); on = np.round(1.2*np.sin(X/r.uniform(9, 14)+r.random()*6)).astype(int); s = plein(marche(W, p, T, r, (26, 48)))
        for x in range(a, b):
            for j in range(-2, p):
                q = min(p-1, max(0, j-on[x]*(j > p//3))); 0 <= y+j < HT and (j >= 0 or o[y+j, x, 3] == 0) and j >= 0 and o.__setitem__((y+j, x), s[q, x])
        y += p
    return cerne(np.pad(o, ((0, 1), (0, 0), (0, 0))))[:HT]
def rondins(w=64, T=TERRE, g=6):
    """5 : des rondins qui retiennent la terre, pour un sentier"""
    r = random.Random(g); m = 5; W = w+2*m; o = np.zeros((HT, W, 4), int); p = 10
    for k in range(9):
        y = H0+k*p; a = np.zeros((p, w, 3), int)+T[2]; a[0] = T[0]; a[1] = T[1]
        for _ in range(w//9): x = r.randint(1, w-7); a[r.randint(2, 4), x:x+r.randint(2, 6)] = T[r.choice((1, 3))]
        o[y:y+p, m:m+w] = plein(a); e, f = r.randint(0, 4), r.randint(0, 4); l = w+2*m-2-e-f; b = np.zeros((3, l, 4), int); b[..., 3] = 255; b[..., :3] = BOIS[[2, 2, 1]][:, None]; b[0, l//3:, :3] = BOIS[3]
        for _ in range(3): x = r.randint(5, l-12); b[1, x:x+r.randint(3, 7), :3] = BOIS[1]
        b[:, :3, :3] = BOIS[4]; b[1, 1, :3] = BOIS[2]; pose_(o, b, 1+e, y+p-4)
    return o
def palier(w=64, T=GRIS, g=7):
    """6 : deux volées et un palier au milieu, six bornes : pour une grande route"""
    m = 16; o = np.zeros((HT, w+2*m, 4), int); r = random.Random(g); h1 = volee(w+2, 5, T, g); h2 = volee(w+2, 5, T, g+1); d = np.zeros((21, w+2, 3), int)+T[3]; d[0] = T[1]; d[1] = T[2]; d[10] = T[2]; d[18] = T[4]; d[19] = T[1]; d[20] = T[0]
    for a, b, k in ((1, 10, 0), (11, 18, 1)):
        for x in range(12+k*11, w-4, 23): d[a:b, x] = T[2]; d[a+1:a+2, x+1:x+9] = T[4]
    v = np.concatenate([h1, d, h2]); o[H0:H0+91, m-1:m+w+1] = plein(v); o[H0+91, m-1:m+w+1] = (0, 0, 0, 255); o[H0-1, m-1:m+w+1] = (0, 0, 0, 255)
    for x in (2, m+w+1): rampe(o, x, T, 17, 46, 12, 14); rampe(o, x, T, 64, 94, 12, 14)
    for x in (1, m+w): [pose_(o, bloc(14, 16, T), x, y) for y in (1, 47, 94)]
    return o
TOUS = {'1': ('Petites marches', blocs), '2': ('Rampe lisse', muret), '3': ('En éventail', eventail), '4': ('Taillé dans la roche', roc), '5': ('Rondins et terre', rondins), '6': ('Avec un palier', palier)}
@functools.lru_cache(None)
def fait(k, w=64, vert=False): f = TOUS[k][1]; a = f(w, VERTE) if vert else f(w); return Image.fromarray(np.clip(affine(a, (VERTE if vert else GRIS if k != '5' else BOIS)[0]), 0, 255).astype(np.uint8))
def planche():
    import monde as M, kit_falaise as KF
    from paysages import Lieu
    from kit_styles import ecrit
    CW, CH = 310, 262; o = Lieu((CW*2)//16+2, (CH*3)//16+2).rend().convert('RGBA').crop((0, 0, CW*2, CH*3)); G = ('hugo_ferrand', 'guillemette_sillon', 'alan_comptoir')
    for i, (k, (nom, f)) in enumerate(TOUS.items()):
        X, Y = i % 2*CW, i//2*CH; c = o.crop((X, Y, X+CW, Y+CH)); KF.butte(c, [(40, 30), (160, 16), (280, 34), (296, 80), (272, 104), (180, 128), (90, 126), (24, 102), (20, 60)], pas=(300,), g=1, escaliers=[(155, 64)], marche=k); M.pose_(c, 140, 158, M.Q(G[i % 3]), 'N'); M.pose_(c, 172, 206, M.Q(G[(i+1) % 3]), 'N'); o.paste(c, (X, Y)); ecrit(o, X+8, Y+8, f'{k}. {nom}')
    return o
if __name__ == '__main__': o = planche(); o.convert('RGB').save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'kit', 'escaliers.png')); print(o.size)
