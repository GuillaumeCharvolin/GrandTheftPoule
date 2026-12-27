"""Le sol de l'île. Une matière = une image qui se répète (256 × 256, sans couture) ; `terrain(carte)` peint n'importe quelle carte de cases (16 px, comme dans le jeu, une lettre par case).
Une seule règle pour tous les bords (rien à dessiner par paire de matières) : chaque pixel prend la matière qui pèse le plus autour de lui, le bord tremble avec un bruit qui se répète aussi ; puis la hauteur fait le reste : l'herbe déborde en brins sur un chemin, un chemin est un peu creusé, une rive a sa berge et son écume, le sable se mouille.
Ce sur quoi on marche n'a jamais de trait noir. python3 sols.py : les planches."""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
from salle import *
import peche
from meubles import grille
TT, CASE = 256, 16
def cel(g, pas, ecrase=.42, joints=False):
    """des plaques qui se répètent : la valeur du germe le plus proche ; joints : et l'écart entre les deux plus proches"""
    r = np.random.RandomState(g); a, b = round(TT/pas), max(1, round(TT/pas/ecrase)); un = np.full((TT, TT), 1e9); deux = un.copy(); v = np.zeros((TT, TT)); k = min(TT//2, int(pas*2.6)+2); o = np.arange(-k, k)
    for j in range(b):
        for i in range(a):      # chaque germe ne joue qu'autour de lui, et passe d'un bord à l'autre
            px, py, q = (i+r.uniform(0, 1))*TT/a, (j+r.uniform(0, 1))*TT/b, r.uniform(-1, 1); X, Y = int(px)+o, int(py)+o; f = np.ix_(Y % TT, X % TT); dx, dy = (X-px)[None, :], (Y-py)[:, None]; d = np.sqrt((dx+dy*.35)**2+(dy/ecrase)**2); m = d < un[f]; deux[f] = np.where(m, un[f], np.minimum(deux[f], d)); w = v[f]; w[m] = q; v[f] = w; un[f] = np.where(m, d, un[f])
    return (v, deux-un) if joints else v
def bru(g, pas):
    """un bruit doux qui se répète"""
    n = round(TT/pas); G = np.random.RandomState(g).uniform(-1, 1, (n, n)); x = np.arange(TT)*n/TT; i = x.astype(int); u = x-i; k = (i+1) % n; A_ = G[:, i]*(1-u)+G[:, k]*u; return A_[i]*(1-u)[:, None]+A_[k]*u[:, None]
# ─── les matières : quatre tons (creux, sombre, moyen, clair), puis ce qui s'y sème ───
TONS = {'herbe': '1c4a14 245718 2e6a22 3c822c', 'prairie': '265c1c 2f6e24 3c822c 509a38', 'bois': '173e14 1e4c1a 285c20 347028', 'noire': '0c1c14 10241a 16301c 1e4024', 'marais': '1e3218 263e20 34502a 446434', 'alpage': '2e4a1c 38561f 47692a 587e34', 'mont': '3a4628 46542f 55643c 66764a',
        'champ': '4a2e1c 5e3e28 71492e 835a38', 'chemin': '6a4a2e 846040 9c7850 b8946a', 'sentier': '4c4a26 5e5a30 746c3e 8c8250', 'route': '6c5236 8a6c48 a4865c c0a47a', 'pave': '484642 625e58 7e7a70 9a958a', 'sable': '8c7040 a88c50 c4a668 dcc488',
        'poussiere': '5a5648 6e6a5c 7e7a6a 928e7c', 'neige': '94b4d0 bcd4e6 dceaf4 f8fcff', 'mer': '123a5c 17456e 1f5682 2a6a98', 'eau': '14485c 1a5a74 236e8c 3488a4', 'gue': '1a5a74 2a7a90 3c94a4 5cb0b8', 'planches': '4a3020 6e4c30 8c6440 a87c50'}
T4 = {k: gam(v) for k, v in TONS.items()}; NOMS = list(TONS); CODE = {k: i for i, k in enumerate(NOMS)}
VERTS_ = {'herbe', 'prairie', 'bois', 'noire', 'marais', 'alpage', 'mont'}; EAUX = {'mer', 'eau', 'gue'}; CREUSES = {'chemin', 'sentier', 'route', 'champ', 'pave', 'poussiere', 'sable'}
EAU5 = gam('17456e 1f5682 2a6a98 4a90b8 a8dcec')
@functools.lru_cache(None)
def matiere(nom):
    """l'image d'une matière, 256 × 256, sans couture"""
    g = 90+CODE[nom]*7; r = random.Random(g); T = np.array(T4[nom], np.uint8); plan = lambda p, e, s: np.select([(C := cel(g, p, e)+cel(g+1, p*.46, e)*.5) > s, C < -s], [3, 1], 2)
    if nom == 'pave':      # des pavés de toutes les tailles, leur reflet en haut à droite, leurs joints creux
        v, e = cel(g, 12, .8, True); K = np.where(v > .55, 3, np.where(v < -.45, 1, 2)); haut = np.roll(e, -2, 0) < 1.7; bas = np.roll(e, 2, 0) < 1.4; K = np.where(e < 1.7, 0, np.where(bas & (K < 3), K+1, np.where(haut & (K > 1), K-1, K)))
    elif nom == 'champ':      # les sillons, en travers ; la terre retournée
        Y, X = np.mgrid[:TT, :TT]; o = np.floor(Y+bru(g, 18)*1.6).astype(int) % 8; K = np.select([o == 0, o < 3, o > 5], [0, 1, 3], 2); m = cel(g+2, 7, .5); K = np.clip(K+(m > .72)-(m < -.72), 0, 3)
    elif nom == 'planches': K = np.full((TT, TT), 2)
    elif nom in EAUX: K = plan(22, .26, .95)
    elif nom == 'neige': K = plan(26, .4, .9)
    else: K = plan({'sable': 21, 'chemin': 15, 'route': 13, 'poussiere': 16, 'noire': 19}.get(nom, 17), .42, .95 if nom != 'chemin' else .9)
    a = T[K]; q = lambda x, y, c: a.__setitem__((y % TT, x % TT), c[:3] if len(a.shape) == 3 and a.shape[2] == 3 else c)
    def seme(n, f): [f(r.randrange(TT), r.randrange(TT)) for _ in range(n)]
    def brin(x, y): c = T[3]; [q(x+i, y+j, c) for i, j in ((0, 0), (0, 1), (2, 1))]
    def caillou(C_): return lambda x, y: [q(x+i, y+j, C_[k]) for i, j, k in ((0, 0, 2), (1, 0, 3), (2, 0, 2), (0, 1, 1), (1, 1, 1), (2, 1, 0), (0, 2, 0), (1, 2, 0))]
    P4 = gam('4c4a42 66645a 827f72 a29e8e'); FEUILLE = gam('6a3e1c 8a5a24 b07830 c89040')
    if nom in VERTS_: seme({'prairie': 260, 'noire': 90}.get(nom, 170), brin)
    if nom == 'prairie': seme(26, lambda x, y: [q(x+i, y+j, c) for c in (r.choice((gam('fff4d8')[0], gam('f0c838')[0], gam('e8a0c0')[0])),) for i, j in ((0, 0), (1, 0), (0, 1), (1, 1))])
    if nom in ('bois', 'noire'): seme(80 if nom == 'bois' else 40, lambda x, y: [q(x+i, y, FEUILLE[k]) for k in (r.randrange(4) if nom == 'bois' else r.randrange(2),) for i in range(r.choice((1, 2)))])
    if nom in ('mont', 'alpage', 'poussiere', 'chemin', 'route', 'sentier'): C_ = P4 if nom in ('mont', 'alpage', 'poussiere') else [T[0], T[1], T[3], gam('e0cca4')[0] if nom != 'sentier' else T[3]]; seme({'route': 70, 'poussiere': 60, 'mont': 34}.get(nom, 24), caillou(C_))
    if nom == 'sable': seme(110, lambda x, y: q(x, y, T[1])); seme(9, lambda x, y: [q(x+i, y+j, c) for i, j, c in ((0, 0, gam('fff0dc')[0]), (1, 0, gam('f4c8a8')[0]), (0, 1, gam('d89878')[0]), (1, 1, gam('d89878')[0]))])
    if nom in EAUX:
        L = gam('4a90b8 a8dcec') if nom == 'mer' else gam('58b0c0 c0ecf0')
        def ride(x, y): l = r.randint(2, 5); [q(x+i, y, L[0]) for i in range(l)]; l > 3 and q(x+l//2, y, L[1])
        seme(70, ride)
    if nom == 'neige': seme(40, lambda x, y: [q(x+i, y, T[1]) for i in range(r.randint(2, 6))])
    if nom == 'planches':
        B5 = gam('4a3020 6e4c30 8c6440 a87c50 c49c6c'); y = 0
        while y < TT:
            h = 7 if TT-y > 13 else TT-y if TT-y < 8 else 6; X = sorted(r.sample(range(0, TT, 8), 5))
            for u, v in zip(X, X[1:]+[X[0]+TT]):
                t = r.choice((2, 2, 2, 3, 1))
                for x in range(u, v):
                    for j in range(h): q(x, y+j, B5[0] if j == h-1 or x == v-1 else B5[min(4, t+1)] if j == 0 else B5[t])
                for _ in range((v-u)//14): s, w = r.randrange(u+2, max(u+3, v-9)), r.randint(2, 4); [q(x, y+w, B5[max(0, t-1)]) for x in range(s, s+r.randint(3, 8))]
                for s in (u+2, v-4): q(s, y+3, B5[0])
            y += h
    return a
def terrain(G, large=None):
    """l'image d'une carte de cases : G, un tableau de codes (`CODE`), ou des lignes de lettres avec `large`, un dict lettre → matière"""
    if large: G = np.array([[CODE[large[c]] for c in l] for l in G])
    G = np.asarray(G).astype(int); H, W = G.shape[0]*CASE, G.shape[1]*CASE; Y, X = np.mgrid[:H, :W]; tuile = lambda a: np.tile(a, (H//TT+2, W//TT+2))[:H, :W]
    def classe(G, force, noms=None):      # la matière qui pèse le plus ; force : combien le bord tremble. Un chemin pèse un peu plus : il ne se coupe pas en biais
        dx, dy = (tuile(bru(3, 51))*7+tuile(bru(4, 21))*4+tuile(bru(7, 7))*2)*force, (tuile(bru(5, 51))*7+tuile(bru(6, 21))*4+tuile(bru(8, 7))*2)*force; gx, gy = np.clip((X+dx+.5)/CASE-.5, 0, G.shape[1]-1.001), np.clip((Y+dy+.5)/CASE-.5, 0, G.shape[0]-1.001); i, j = gx.astype(int), gy.astype(int); u, v = gx-i, gy-j; mieux = np.full((H, W), -1.); S = np.zeros((H, W), int)
        for c in np.unique(G):
            if c < 0: p = np.zeros((H, W))
            m = (G == c).astype(float); p = (m[j, i]*(1-u)+m[j, i+1]*u)*(1-v)+(m[j+1, i]*(1-u)+m[j+1, i+1]*u)*v; p = p*(1.4 if c >= 0 and NOMS[c] in ('sentier', 'chemin') else 1); q = p > mieux+1e-9; S[q] = c; mieux = np.maximum(mieux, p)
        return S
    bati = np.isin(G, [CODE[n] for n in ('planches', 'pave', 'champ')]); Gn = np.where(bati, -1, G)
    while (Gn < 0).any() and (Gn >= 0).any():      # sous ce qui est bâti : le sol d'à côté
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = np.pad(Gn, 1, constant_values=-1)[1+dy:1+dy+Gn.shape[0], 1+dx:1+dx+Gn.shape[1]]; Gn = np.where(Gn < 0, q, Gn)
    S = classe(Gn, 1.)      # la nature tremble ; ce qu'on a bâti, presque pas ; des planches, pas du tout
    for n, f in (('champ', .4), ('pave', .3)):
        if (G == CODE[n]).any(): S = np.where(classe(np.where(G == CODE[n], CODE[n], -1), f) == CODE[n], CODE[n], S)
    P_ = np.kron(G == CODE['planches'], np.ones((CASE, CASE), bool)); S[P_] = CODE['planches']
    return habille(S)
def habille(S, gx=0, gy=0):
    """du sol, pixel par pixel (un code de matière chacun), à l'image : les matières, puis tous leurs bords ; (gx, gy) : où est ce morceau dans l'île, pour que deux morceaux se raccordent"""
    H, W = S.shape; Y, X = np.mgrid[gy:gy+H, gx:gx+W]; tuile = lambda a: a[Y[:, 0] % TT][:, X[0] % TT]
    est = lambda noms: np.isin(S, [CODE[n] for n in noms]); eau, vert, creux, pl, sab = est(EAUX), est(VERTS_), est(CREUSES), est({'planches'}), est({'sable'})
    im = np.zeros((H, W, 4), np.uint8)
    for c in np.unique(S): a = matiere(NOMS[c]); m = S == c; im[m] = a[Y[m] % TT, X[m] % TT]
    def dec(m, dx, dy): p = np.pad(m, ((abs(dy),)*2, (abs(dx),)*2), mode='edge'); return p[abs(dy)-dy:abs(dy)-dy+H, abs(dx)-dx:abs(dx)-dx+W]      # ce qu'il y a dx à gauche, dy au-dessus
    def loin(m, k, sx, sy):      # à combien de pixels, dans une direction ; k+1 : plus loin
        d = np.full((H, W), k+1); [np.putmask(d, (d > k) & dec(m, sx*t, sy*t), t) for t in range(1, k+1)]; return d
    # l'herbe déborde en brins sur ce qui est creusé ; le bord du haut fait de l'ombre
    alea = np.random.RandomState(8).randint(0, 4, W+64) if not gx else np.random.RandomState(8).randint(0, 4, 997)[X[0] % 997]; brins = alea[:W][None, :]*(np.arange(H)[:, None]*0+1); bas = loin(vert, 4, 0, -1); m = creux & (bas <= brins); o = np.argmax([dec(S, 0, -t) == S*0+0 for t in (1,)], 0)
    for t in range(1, 4): c = dec(S, 0, -t); q = m & (bas == t); im[q] = np.array([T4[n][3 if t > 1 else 2] for n in NOMS], np.uint8)[c[q]]
    h1 = loin(vert, 2, 0, 1); q = creux & ~m & (h1 <= 2); ton0, ton1 = np.array([T4[n][0] for n in NOMS], np.uint8), np.array([T4[n][1] for n in NOMS], np.uint8); im[q & (h1 == 1)] = ton0[S[q & (h1 == 1)]]; im[q & (h1 == 2)] = ton1[S[q & (h1 == 2)]]
    q = creux & (loin(vert, 1, -1, 0) == 1) & ~m; im[q] = ton1[S[q]]
    # le bord d'une place : une rangée de pierres plus claires
    pave = est({'pave'}); q = pave & ((loin(creux & ~pave, 2, 0, -1) <= 1) | (loin(creux & ~pave, 2, 0, 1) <= 1) | (loin(creux & ~pave, 2, 1, 0) <= 1) | (loin(creux & ~pave, 2, -1, 0) <= 1)); im[q] = T4['pave'][0]
    # la rive
    terre_ = ~eau & ~pl; H1 = loin(terre_, 9, 0, 1); sable_haut = np.zeros((H, W), bool)
    for t in range(1, 10): sable_haut |= (H1 == t) & dec(sab, 0, t)
    B = gam('7a5a38 5e4028 46301e 2c2018'); trou = tuile(cel(31, 6, .5)) > -.35
    for t, c in ((1, B[0]), (2, B[1]), (3, B[1]), (4, B[2]), (5, B[3])): im[eau & (H1 == t) & ~sable_haut] = c
    E3 = {'mer': EAU5[3:5], 'eau': gam('58b0c0 c0ecf0'), 'gue': gam('8cd0d0 e0f8f4')}
    lat = np.minimum(np.minimum(loin(terre_, 3, 1, 0), loin(terre_, 3, -1, 0)), loin(terre_, 3, 0, -1)); clair = np.array([E3.get(n, (N, N))[1] for n in NOMS], np.uint8); mi = np.array([E3.get(n, (N, N))[0] for n in NOMS], np.uint8); peu = np.array([T4[n][3] for n in NOMS], np.uint8)
    k = eau & ((H1 == 6) & ~sable_haut | (H1 == 1) & sable_haut | (H1 > 9) & (lat == 1)); im[k & trou] = clair[S[k & trou]]; im[k & ~trou] = mi[S[k & ~trou]]
    k = eau & ((H1 > 6) & (H1 <= 9) & ~sable_haut | (H1 > 1) & (H1 <= 4) & sable_haut | (H1 > 9) & (lat > 1) & (lat <= 3)); im[k] = peu[S[k]]; k &= (H1 == 9) | (H1 == 4) & sable_haut | (lat == 3); im[k & ~trou] = mi[S[k & ~trou]]
    mouille = sab & (np.minimum(np.minimum(loin(eau, 5, 0, -1), loin(eau, 5, 0, 1)), np.minimum(loin(eau, 5, 1, 0), loin(eau, 5, -1, 0))) <= 4); im[mouille] = np.array(T4['sable'][1], np.uint8); q = mouille & (np.minimum(np.minimum(loin(eau, 2, 0, -1), loin(eau, 2, 0, 1)), np.minimum(loin(eau, 2, 1, 0), loin(eau, 2, -1, 0))) <= 1); im[q] = T4['sable'][0]
    # un quai : la poutre, l'ombre sur l'eau, les pieux
    p1 = loin(pl, 22, 0, 1); p1 = np.where(loin(terre_, 22, 0, 1) < p1, 23, p1); B5 = gam('4a3020 6e4c30 8c6440 a87c50 c49c6c')
    q = eau & (p1 <= 22); im[q & (p1 > 7)] = np.array(peche.FOND[1], np.uint8); q2 = eau & (p1 <= 7); im[q2] = B5[1]; im[eau & (p1 == 1)] = N; im[eau & (p1 == 2)] = B5[3]; im[eau & (p1 == 7)] = N; im[eau & (p1 == 6)] = B5[0]
    col = X % 34-12; dessus = eau & (p1 <= 21); pieu = np.zeros((H, W), bool)
    for c in range(9): pieu |= dessus & (col == c) & dec(dessus, c, 0) & dec(dessus, c-8, 0)
    im[pieu & (p1 == 21)] = EAU5[4]; pieu &= (p1 > 7) & (p1 <= 20); im[pieu] = np.array(peche.PILE, np.uint8)[np.array([0, 1, 1, 2, 3, 3, 4, 3, 2])[np.clip(col, 0, 8)]][pieu]; im[pieu & ((col == 0) | (col == 8))] = N
    bord = pl & (loin(~pl, 1, 0, 1) == 1) | pl & (loin(~pl, 1, 1, 0) == 1) | pl & (loin(~pl, 1, -1, 0) == 1); im[bord & (loin(eau, 1, 0, 1) == 1) | bord & (loin(eau, 1, 1, 0) == 1) | bord & (loin(eau, 1, -1, 0) == 1)] = N
    im[..., 3] = 255; return Image.fromarray(im)
@functools.lru_cache(None)
def pre_(w, h, nom): return terrain(np.array(peint_carte((w+15)//16, (h+15)//16, nom)[0])).crop((0, 0, w, h)).convert('RGBA')
def pre(w, h, nom='herbe'):
    """un bout de l'île, sans rien dessus : le fond de tous les petits films"""
    return pre_(w, h, nom).copy()
def peint_carte(w, h, fond='herbe'):
    """une carte vide de w × h cases, et de quoi y dessiner : `zone(matière, points)`, `trait(matière, points, largeur)` (en cases)"""
    im = Image.new('L', (w, h), CODE[fond]); d = ImageDraw.Draw(im); return im, lambda m, P: d.polygon([tuple(p) for p in P], fill=CODE[m]), lambda m, P, l: ([d.line([tuple(p) for p in P], fill=CODE[m], width=l)], [d.ellipse((x-l/2+.5, y-l/2+.5, x+l/2-.5, y+l/2-.5), fill=CODE[m]) for x, y in P if l > 2])
def essai():
    c, zone, trait = peint_carte(80, 44); zone('mer', [(0, 34), (18, 32), (30, 36), (48, 34), (80, 38), (80, 44), (0, 44)]); zone('sable', [(0, 31), (18, 29), (30, 33), (34, 34), (30, 36), (18, 32), (0, 34)]); zone('alpage', [(56, 0), (80, 0), (80, 16), (66, 14), (58, 8)]); zone('neige', [(68, 0), (80, 0), (80, 7), (72, 6)]); zone('bois', [(0, 0), (16, 0), (18, 8), (10, 14), (0, 14)]); zone('noire', [(0, 0), (8, 0), (7, 7), (0, 8)]); zone('marais', [(60, 24), (80, 22), (80, 34), (64, 33)]); zone('champ', [(24, 3), (36, 2), (37, 10), (25, 11)]); zone('prairie', [(20, 14), (30, 13), (31, 20), (22, 22)])
    trait('eau', [(50, 0), (48, 10), (54, 20), (50, 35)], 4); trait('chemin', [(0, 20), (14, 18), (24, 24), (40, 22)], 2); trait('route', [(40, 22), (48, 18), (80, 19)], 3); trait('sentier', [(40, 22), (44, 6), (30, 0)], 1); zone('pave', [(36, 16), (46, 16), (47, 26), (36, 27)]); zone('planches', [(47, 16), (56, 16), (56, 19), (47, 19)]); zone('planches', [(36, 30), (46, 30), (46, 34), (42, 34), (42, 41), (39, 41), (39, 34), (36, 34)]); zone('poussiere', [(66, 9), (76, 9), (78, 15), (68, 16)]); return terrain(np.array(c))
if __name__ == '__main__':
    v = sys.argv[1:]; a = essai(); a.convert('RGB').resize((a.width*2, a.height*2), 0).save(v[0] if v else art_('sols.png'))
