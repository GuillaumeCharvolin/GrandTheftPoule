"""Des meubles et des pièces en volume, comme les rochers (`rochers.py`) : on décrit des formes (pavés, rondins, tonneaux, blocs taillés), la lumière, les ombres portées, le fil du bois et les traits noirs se calculent.
À l'écran : x = X, y = Y - Z. La lumière vient d'en haut à droite ; l'ombre part à gauche et vers nous. Cinq tons par matière, des aplats, aucun dégradé.
Une forme = un dictionnaire : sa géométrie, sa matière `m` (cinq tons), son grain `t`, son groupe `g` (deux groupes sont séparés par un trait noir, un même groupe par un simple creux)."""
import sys; sys.dont_write_bytecode = True
import functools, itertools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import rochers as R_, couvertures as CV
from arbres import N, gam
CHENE = gam('452811 754620 a46a32 c8904c e6ba76'); FONCE = gam('1e130c 382214 54351f 70492c 8e6440'); SOL = gam('4a3020 654429 7c5636 8f6743 a87c52'); PIERRE = gam('2c2a2c 4a4648 6c6664 8e867e b2a898'); BRIQUE = gam('3c1610 662a1a 8c4428 ae6238 cc8650')
CREPI = gam('7c4c2c ac7448 d2b684 ead6ac f8eed2'); FER = gam('222c3e 40526e 7088a4 b0c4d8 f4fafc'); NOIR = gam('101218 20242e 363c4a 545c6c 808898'); OR = gam('6a3a00 a86200 f0a010 ffd850 fff6c0'); CUIR = gam('2a1408 4a2412 6e381c 985830 bc7e4c'); TOILE = gam('5e4c30 82704a a69268 c6b48a e2d4ae'); VERT = gam('0a2c12 125024 1c7434 3a9a4c 74c474'); CENDRE = gam('141216 221e22 363034 4e464a 6a6064'); EAU = gam('123a5c 1f5682 3a7ca8 78b4d4 d4f0f8')
VIOLET = gam('140e38 261e58 463c94 6a5cc8 a498f0'); CYAN = gam('062c48 0c6c94 18b4d8 4af0ff c0fcff')      # le port
ROUGE = gam('3c0406 6a0a0c a01410 d42a1c f4644a'); BLEU = gam('00143c 002664 0046b7 2c74dc 7cb4f4')      # les montagnes
LUM = np.array((.5, .3, .81)); OMB_HAUT = np.array((.5, -.36, .79)); OMB_FACE = np.array((.3, .55, .78)); SEUILS = (.05, .36, .63, .835)
# ─── les formes ───
def pave(x0, x1, y0, y1, z0, z1, m, t='bois', g=0, **k): return dict(f='pave', x0=x0, x1=x1, y0=y0, y1=y1, z0=z0, z1=z1, m=m, t=t, g=g, **k)
def rondin(x0, x1, y, z, r, m, t='bois', g=0, ry=None, bas=-99, **k): return dict(f='rondin', x0=x0, x1=x1, y=y, z=z, r=r, ry=ry or r, bas=bas, m=m, t=t, g=g, **k)      # couché de gauche à droite
def buche(x, z, r, y0, y1, m, g=0, **k): return dict(f='buche', x=x, z=z, r=r, y0=y0, y1=y1, m=m, t='cernes', g=g, **k)      # couchée vers nous : on voit le bout
def rouleau(x, z, r, y0, y1, m, g=0, **k): return dict(f='buche', x=x, z=z, r=r, y0=y0, y1=y1, m=m, t='rouleau', g=g, **k)      # une étoffe roulée, couchée vers nous
def tour(x, y, z0, z1, profil, m, t='douves', g=0, k_=.62, **k): return dict(f='tour', x=x, y=y, z0=z0, z1=z1, p=profil, k=k_, m=m, t=t, g=g, **k)      # un tonneau, un seau, un pot : le rayon selon la hauteur
def taille(plans, m, t='pierre', g=0, axe=(1, 0, 0), **k): return dict(f='taille', p=plans, m=m, t=t, g=g, axe=np.array(axe, float), **k)      # n'importe quel bloc convexe
def penche(c, dims, rx=0, ry=0, rz=0, **k):
    """un pavé tourné : son centre, ses dimensions, ses angles"""
    a, b, c_ = map(math.radians, (rx, ry, rz)); X = np.array(((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a)))); Y = np.array(((math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b)))); Z = np.array(((math.cos(c_), -math.sin(c_), 0), (math.sin(c_), math.cos(c_), 0), (0, 0, 1))); M = Z @ Y @ X; c = np.array(c, float)
    return taille([(*(s*M[:, i]), float(s*M[:, i] @ c+dims[i]/2)) for i in range(3) for s in (1, -1)], axe=M[:, int(np.argmax(dims))], **k)
def prisme(P, z0, z1, m, t='uni', g=0, **k):
    """un contour convexe (vu d'en haut, dans l'ordre des aiguilles d'une montre à l'écran), monté de z0 à z1"""
    L = [(0, 0, 1, z1), (0, 0, -1, -z0)]
    for (a, b), (c, d) in zip(P, P[1:]+P[:1]): n = np.array((d-b, a-c), float); n /= np.hypot(*n) or 1; L.append((n[0], n[1], 0, n[0]*a+n[1]*b))
    return taille(L, m, t, g, **k)
def roc(x, y, w, p, h, g, z=0, m=PIERRE, t='pierre', gr=0, **k): return taille([*map(tuple, R_.bloc(x, y, w, p, h, g, z=z)['p']), (0, 0, -1, -z)], m, t, gr, **k)      # un caillou de `rochers.py`, posé à la hauteur z
def boite(q):
    """la boîte qui contient la forme (x0, x1, y0, y1, z0, z1) : on ne calcule que là"""
    if 'bb' in q: return q['bb']
    f = q['f']
    if f == 'pave': b = tuple(q[k] for k in ('x0', 'x1', 'y0', 'y1', 'z0', 'z1'))
    elif f == 'rondin': b = q['x0'], q['x1'], q['y']-q['ry'], q['y']+q['ry'], q['z']-q['r'], q['z']+q['r']
    elif f == 'buche': b = q['x']-q['r'], q['x']+q['r'], q['y0'], q['y1'], q['z']-q['r'], q['z']+q['r']
    elif f == 'tour': r = max(e for _, e in q['p']); b = q['x']-r, q['x']+r, q['y']-r*q['k'], q['y']+r*q['k'], q['z0'], q['z1']
    else:
        P = np.array(q['p'], float); T = np.array(list(itertools.combinations(range(len(P)), 3))); M = P[T][..., :3]; ok = np.abs(np.linalg.det(M)) > 1e-6; V = np.linalg.solve(M[ok], P[T[ok]][..., 3:])[..., 0]; V = V[(V @ P[:, :3].T <= P[:, 3]+1e-6).all(1)]; b = tuple(v for a, c in zip(V.min(0), V.max(0)) for v in (a, c))
    q['bb'] = b; return b
def dedans(q, X, Y, Z):
    f = q['f']
    if f == 'pave': return (X >= q['x0']) & (X < q['x1']) & (Y >= q['y0']) & (Y < q['y1']) & (Z >= q['z0']) & (Z < q['z1'])
    if f == 'rondin': return (X >= q['x0']) & (X < q['x1']) & (((Y-q['y'])/q['ry'])**2+((Z-q['z'])/q['r'])**2 < 1) & (Z > q['bas'])
    if f == 'buche': return (Y >= q['y0']) & (Y < q['y1']) & ((X-q['x'])**2+(Z-q['z'])**2 < q['r']**2)
    if f == 'tour': r = np.interp(Z, *zip(*q['p'])); return (Z >= q['z0']) & (Z < q['z1']) & ((X-q['x'])**2+((Y-q['y'])/q['k'])**2 < r*r)
    return np.all([a*X+b*Y+c*Z <= d for a, b, c, d in q['p']], 0)
def surface(q, sx, sy):
    """là où le regard touche la forme : la hauteur (-1e9 : à côté) et la normale"""
    f = q['f']; n = np.zeros(sx.shape+(3,)); V = -1e9
    if f == 'pave':
        z = np.minimum(q['z1'], q['y1']-sy); ok = (sx >= q['x0']) & (sx < q['x1']) & (z >= np.maximum(q['z0'], q['y0']-sy)); n[..., 2] = q['z1'] <= q['y1']-sy; n[..., 1] = 1-n[..., 2]; return np.where(ok, z, V), n
    if f == 'buche':
        h = np.sqrt(np.maximum(0, q['r']**2-(sx-q['x'])**2)); dans = np.abs(sx-q['x']) < q['r']; z = np.minimum(q['z']+h, q['y1']-sy); bout = q['y1']-sy < q['z']+h; ok = dans & (z >= np.maximum(q['z']-h, q['y0']-sy)); n[..., 0] = np.where(bout, 0, (sx-q['x'])/q['r']); n[..., 2] = np.where(bout, 0, h/q['r']); n[..., 1] = bout; return np.where(ok, z, V), n
    if f == 'taille':
        lo, hi, _, fa, ok = R_.coupe(q['p'], sx, sy); n = np.array(q['p'])[fa][..., :3]; return np.where(ok, hi, V), n
    haut = q['z']+q['r'] if f == 'rondin' else q['z1']; bas = max(q['bas'], q['z']-q['r']) if f == 'rondin' else q['z0']; z = np.full(sx.shape, V)
    for h in np.arange(haut-.01, bas, -.25): m = (z == V) & dedans(q, sx, sy+h, h); z[m] = h
    Y = sy+z
    if f == 'rondin': n[..., 1], n[..., 2] = (Y-q['y'])/q['ry']**2, (z-q['z'])/q['r']**2
    else:
        r = np.interp(z, *zip(*q['p'])); d = (np.interp(z+.6, *zip(*q['p']))-np.interp(z-.6, *zip(*q['p'])))/1.2; n[..., 0], n[..., 1], n[..., 2] = (sx-q['x']), (Y-q['y'])/q['k'], -d*r; dessus = z > q['z1']-.3; n[dessus] = (0, 0, 1)
    l = np.linalg.norm(n, axis=-1, keepdims=True); return z, n/np.where(l == 0, 1, l)
# ─── les grains : combien de tons en plus ou en moins ───
@functools.lru_cache(None)
def fil(g):
    """le fil du bois : des traits courts, plus sombres, quelques-uns plus clairs"""
    r = random.Random(g); a = np.zeros((128, 512), int)
    for v in range(128):
        u = r.randrange(18)
        while u < 512:
            l = r.randint(4, 14)
            if r.random() < .5 and not (v and (a[v-1, u:u+l] != 0).any()): a[v, u:u+l] = -1 if r.random() < .7 else 1
            u += l+r.randint(6, 26)
    return a
@functools.lru_cache(None)
def hasard(g): return np.random.RandomState(g).rand(97, 97)
def bois(u, v, g, lame=0, long=0, joint=None):
    """u : le long du fil ; lame : la largeur d'une planche ; long : leur longueur (0 : d'un seul morceau)"""
    d = fil(g % 9)[np.floor(v).astype(int) % 128, np.floor(u+g*37).astype(int) % 512]; creux = np.zeros(u.shape, bool)
    if lame:
        k = np.floor(v/lame).astype(int); creux |= np.floor(v).astype(int) % lame == 0; q = np.zeros(u.shape, int)
        if long: dec = (hasard(g)[k % 97, 3]*long).astype(int); q = np.floor((u+dec)/long).astype(int); creux |= np.floor(u+dec).astype(int) % long == 0
        if long: h = hasard(g+5)[k % 97, q % 97]; d = np.where(hasard(g+6)[(np.floor(v).astype(int)) % 97, q % 97] < .3, d, 0)+np.where(h < .17, -1, np.where(h > .8, 1, 0)); f = np.floor(u+dec).astype(int) % long; w = np.floor(v).astype(int) % lame; d = np.where((w == 1) & (d < 1) & (h > .17), d+1, d); creux |= ((f == 3) | (f == long-3)) & (w == lame//2)
    return d, creux
def maconnerie(u, v, g, h=9, l=17, calme=0):
    """des pierres inégales, en rangs ; un joint, un filet clair en haut à droite de chacune, des taches"""
    k = np.floor(v/h).astype(int); H = hasard(g); dec = (H[k % 97, 1]*l).astype(int); L = l; a = u+dec+(k % 2)*l//2; q = np.floor(a/L).astype(int); coupe_ = (H[k % 97, q % 97] < .3); fu = np.floor(a).astype(int) % L; fv = np.floor(v).astype(int) % h
    creux = (fu == 0) | (fv == 0) | (coupe_ & (fu == L//2)); t = H[(k+11) % 97, (q*2+(coupe_ & (fu > L//2))) % 97]; d = np.where(t < (.12 if calme else .3), -1, np.where(t > (.93 if calme else .85), 1, 0)).astype(int); d += ((fv == h-1) & (fu > 2)) | (((fu == L-1) | (coupe_ & (fu == L//2-1))) & (fv > 2)); return d, creux
def grain(q, X, Y, Z, n, g):
    if 'ux' in q and q['f'] == 'pave' and (q.get('axe', 'x') == 'x' or q['t'] in ('vitre', 'fer')) and q['t'] != 'maconne': X = X-q['ux']+200 if q['t'] != 'bois' else X-q['ux']+200      # une pièce copiée : le fil part d'elle, pas du mur
    t = q['t']; haut = n[..., 2] > .5; face = ~haut; k = dict(lame=q.get('lame', 0), long=q.get('long', 0)); zero = np.zeros(X.shape, int), np.zeros(X.shape, bool)
    if q['f'] == 'taille' and t == 'bois': a = q['axe']; u = X*a[0]+Y*a[1]+Z*a[2]; w = np.where(abs(a[0]) > .8, np.where(haut, Y, Z), X); return bois(u, w, g, **k)
    if t == 'borde':      # un bordé ou un pont de navire, comme le pont du port : chaque planche est une pièce d'un seul ton, avec une ou deux veines franches, jamais un grain semé (qui moucheté sur les pans de biais)
        long, lame, a = q.get('long', 90), q.get('lame', 8), q.get('axe', (1, 0, 0)); a = (1, 0, 0) if isinstance(a, str) else a; u = X*a[0]+Y*a[1]+Z*a[2]+4000; w = np.where(haut, Y, Z)+4000; k = np.floor(w/lame).astype(int); H = hasard(g+70); u = u+H[k % 97, 3]*long*3; j = np.floor(u/long).astype(int); h = H[(k*7+j) % 97, (j*3+k) % 97]; h2 = H[(k*5+j*11) % 97, (j+40) % 97]
        f, r = u-j*long, w-k*lame; d = np.where(h < .27, -1, np.where(h > .76, 1, 0)); veine = (np.floor(r) == (lame//2+(h2 > .5))) & (f > 8+h2*30) & (f < 22+h2*30+h*26) & (np.abs(n[..., 0]) < .25); c = np.zeros(X.shape, bool); c[1:] = k[1:] != k[:-1]; return np.where(veine, d-1, d), c | (np.floor(f) == 0)
    if t == 'bois':
        axe = q.get('axe', 'x')
        if axe == 'x': return bois(X, np.where(haut, Y-(q.get('y0', 0)), Z-(q.get('z0', 0)))+.01 if q['f'] == 'pave' else np.arctan2(Z-q['z'], Y-q['y'])*q['r'], g, **k)
        return bois(np.where(haut, Y, Z), X-q.get('x0', 0)+.01, g, **k)
    if t == 'douves':
        a = np.degrees(np.arctan2((Y-q['y'])/q['k'], X-q['x'])); s = np.floor((a+360)/q.get('pas', 24)).astype(int); d, _ = bois(Z, a*.5+90, g); creux = np.zeros(X.shape, bool); dr = np.zeros(X.shape, bool); dr[:, 1:] = s[:, 1:] != s[:, :-1]; creux |= dr & face
        if q.get('fond'): R = np.sqrt((X-q['x'])**2+((Y-q['y'])/q['k'])**2); d = np.where(haut, 0, d)
        else: d2, c2 = bois(X, Y-q['y']+50, g, 4); d = np.where(haut, d2, d); creux |= haut & c2
        return d, creux
    if t == 'osier':      # des brins tressés : un dessus, un dessous
        a = np.floor((np.degrees(np.arctan2((Y-q['y'])/q['k'], X-q['x']))+360)/14).astype(int); v = np.floor(Z/2).astype(int); return np.where((a+v) % 2 == 0, 1, -1), zero[1]
    if t == 'bout':      # le fond d'un tonneau : des planches debout, une traverse ; sur le dessus, les douves
        bout = n[..., 1] > .5; d, _ = bois(np.where(bout, Z, Y), (X-q['x'])*1.0+60, g); u = np.floor(X-q['x']+60).astype(int) % 6; return np.where(bout, d*(hasard(g)[np.floor((X-q['x']+60)/6).astype(int) % 97, 5] < .6), d), np.where(bout, u == 0, np.floor(np.degrees(np.arcsin(np.clip((X-q['x'])/q['r'], -1, 1)))/18).astype(int) != np.floor(np.degrees(np.arcsin(np.clip((X-1-q['x'])/q['r'], -1, 1)))/18).astype(int))
    if t in CV.SORTES and q['f'] == 'tour' and 'fuseau' in q:      # chaque rang a son nombre de tuiles : elles gardent leur taille jusqu'à la pointe ; fuseau : le bas du toit, d'où partent les rangs
        v = Z-q['fuseau']+4; k = np.floor(v/8); R = np.maximum(1, np.interp(k*8+q['fuseau'], *zip(*q['galbe']))); n = np.maximum(6, np.round(2*math.pi*R/10)); return CV.grain(t, (np.arctan2((Y-q['y'])/q['k'], X-q['x'])/(2*math.pi)+1)*n*10+(k % 2)*.0, v, g)
    if t in CV.SORTES and q['f'] == 'tour': return CV.grain(t, np.arctan2((Y-q['y'])/q['k'], X-q['x'])*q.get('r', 20)+300, (Z-q['z0'])*q.get('serre', 1.)+4, g)      # le cône d'une tour ronde : les rangs tournent autour, et les tuiles se resserrent vers la pointe
    if t in CV.SORTES: xc = q.get('xc'); return CV.grain(t, *((X+300, Z-Y-q.get('v0', 0)) if xc is None else (Y+300, q.get('v0', 0)-np.abs(X-xc)*1.25)), g)      # les couvertures dessinées pièce par pièce
    if t in ('chaume', 'bardeaux', 'lauze'):      # une couverture : des rangs qui descendent ; vue de face, ou (`xc`) les deux pans d'un pignon
        xc = q.get('xc'); u, v = (X+300, Z-Y+600) if xc is None else (Y+300, 600-np.abs(X-xc)*1.25); H, H2 = hasard(g+60), hasard(g+61); U = np.floor(u).astype(int)
        if t == 'chaume':      # des brins : chaque rang finit en franges, dans l'ombre du suivant
            w = v+np.round(H[(U//3) % 97, 4]*2.4+np.sin(U*.19+g)*1.5); k = np.floor(w/13).astype(int); f = np.floor(w).astype(int) % 13; b = H[(U*3+k*17) % 97, (k*5+(np.floor(w).astype(int)//5)) % 97]; d = np.where(b < .2, -1, np.where(b > .84, 1, 0)); d = np.where((f == 1) | (f == 2), d+1, d); return np.where(f >= 11, d-1, d), (f == 0) & (H2[(U//2) % 97, k % 97] > .12)
        a, b = (9, 6) if t == 'bardeaux' else (13, 7); k = np.floor(v/b).astype(int); f = np.floor(v).astype(int) % b; dec_ = (H[k % 97, 3]*a).astype(int); L = u+dec_; i = np.floor(L/a).astype(int); fu = np.floor(L).astype(int) % a; r = H2[(i*7) % 97, k % 97]; saut = t == 'lauze' and (r > .8)
        d = np.where(r < .24, -1, np.where(r > .74, 1, 0))+((f == 1) & (fu > 1)); coin = (t == 'lauze') & (f == 1) & ((fu == 1) | (fu == a-1)); return np.where(f == b-1, d-1, d), (f == 0) | (fu == 0) | coin
    if t == 'terre':      # la terre battue : de grandes taches douces, des petits cailloux et des brins, rien de droit
        h, w = X.shape; C = R_.cellules(g+3, w, h, 26, .5)+R_.cellules(g+4, w, h, 11, .5)*.6; x, y = np.floor(X).astype(int), np.floor(Y).astype(int); H = hasard(g+7); q_ = (x//9*17+y//7*31) % 97; a, b = x % 9-(H[q_, 2]*6).astype(int), y % 7-(H[q_, 5]*4).astype(int); c = H[q_, 9] < .17
        d = np.where(C > 1.0, 1, np.where(C < -1.0, -1, 0)); d = np.where(c & (b == 0) & (a >= 0) & (a < 2), d+2, d); return np.where(c & (b == 1) & (a >= 0) & (a < 3), d-1, d), np.zeros(X.shape, bool)
    if t == 'roche':      # la paroi d'une grotte : des blocs cassés de toutes les tailles, leur haut à la lumière, des fissures ; à plat, la même roche rabotée
        u, v = (X, np.where(haut, -Y, Z)); a, b = q.get('l', 19), q.get('h', 15); H = hasard(g+50); i0, j0 = np.floor(u/a).astype(int), np.floor(v/b).astype(int); D = []
        for i in (-1, 0, 1):
            for j in (-1, 0, 1): i1, j1 = i0+i, j0+j; w_ = (i1*7+j1*31) % 97; h = H[w_, 3], H[w_, 8], H[w_, 13]; cx, cy = (i1+.5+(h[0]-.5)*.8)*a, (j1+.5+(h[1]-.5)*.8)*b; D.append((np.abs(u-cx)*.9+np.hypot(u-cx, (v-cy)*1.25)*.6, u-cx, v-cy, h[2]))
        E = np.stack([d[0] for d in D]); k = np.argsort(E, 0); un = np.take_along_axis(E, k[:1], 0)[0]; deux = np.take_along_axis(E, k[1:2], 0)[0]; du, dv, hz = (np.take_along_axis(np.stack([d[c] for d in D]), k[:1], 0)[0] for c in (1, 2, 3))
        w = np.where(hz < .3, -1, np.where(hz > .74, 1, 0)); r = du*.5+dv+np.sin(u*.9+v*.6)*1.2; w = np.where(haut, np.where(hz < .3, -1, 0), w+(r > b*.32)-(r < -b*.42)); return w, deux-un < (1.3 if q.get('calme') is None else .9)
    if t == 'laine':      # une couverture : des côtes, deux raies
        v = np.where(haut, Y-q.get('y0', 0), 30-Z); return np.where(np.floor(v).astype(int) % 11 < 2, 1, 0)-np.where((np.floor(X).astype(int)+np.floor(v).astype(int)) % 4 == 0, 1, 0)*(np.floor(v).astype(int) % 11 > 3), zero[1]
    if t == 'cernes':
        R = np.hypot(X-q['x'], Z-q['z']); bout = n[..., 1] > .5; a = np.arctan2(Z-q['z'], X-q['x']); e = R+np.sin(a*3+g)*.35; d, _ = bois(Y, (X-q['x'])*1.3+30, g); r = q['r']; anneau = (np.abs(e-r*.42) < .55) | (np.abs(e-r*.08) < .5)
        return np.where(bout, np.where(R > r-1.4, -1, np.where(anneau, 1, np.where(a > .2, 3, 2))), d), np.zeros(X.shape, bool)
    if t == 'rouleau':      # une étoffe roulée, vue par le bout : la spirale, son bâton ; sur le dessus, des plis dans la longueur
        dx, dz = X-q['x'], Z-q['z']; R = np.hypot(dx, dz); bout = n[..., 1] > .5; a = (np.degrees(np.arctan2(dz, dx))+g*70) % 360/360; sp = np.floor(R-a*2.6+9) % 3 == 0; r = q['r']
        return np.where(bout, np.where(R < 1.3, -3, np.where(R > r-1.1, np.where(dx+dz > 0, 1, -1), np.where(sp, -2, np.where(dx+dz > r*.4, 1, 0)))), np.where(np.floor(dx+40+np.floor((Y+g*3)/9) % 2).astype(int) % 5 == 0, -1, 0)), zero[1]
    if t == 'pierre': C = R_.cellules(g+3, X.shape[1], X.shape[0], 9)+R_.cellules(g+4, X.shape[1], X.shape[0], 5)*.5; return np.where(C > .95, 1, np.where(C < -.95, -1, 0)), zero[1]
    if t == 'maconne': d, c = maconnerie(X-(0 if 'y00' in q else q.get('x0', 0)), np.where(haut, Y-q.get('y00', 0), Z), g, q.get('h', 9), q.get('l', 17), q.get('calme', 0)); C = R_.cellules(g+3, X.shape[1], X.shape[0], 8); e = 1.6 if q.get('calme') else 1.05; return d+np.where(C > e, 1, np.where(C < -e, -1, 0)), c
    if t == 'briques':      # des rangs de briques qui tournent autour d'un four
        a = np.arctan2((Y-q['y'])/q['k'], X-q['x']); a = np.where(haut | (a < 0), a, np.clip(a, .33, math.pi-.33)); return maconnerie(a*q.get('r', 20)+200, Z, g, q.get('h', 4), q.get('l', 8))
    if t == 'sillons':      # le dessus d'une meule : des rayons taillés
        a = np.degrees(np.arctan2((Y-q['y'])/q['k'], X-q['x']))-q.get('tourne', 0)+400; R = np.hypot(X-q['x'], (Y-q['y'])/q['k']); C = R_.cellules(g+3, X.shape[1], X.shape[0], 8); return np.where(haut & (np.abs(a % 40-20)*R < 42) & (R > 5), -1, 0)+np.where(C > 1, 1, np.where(C < -1, -1, 0))*(~haut), zero[1]
    if t == 'crepi':      # un enduit à la chaux (R, 28/12 : « la texture beige pas ouf ») : clair et calme, son haut à l'ombre du toit ; quelques traces de truelle, et là où il est tombé, au pied, les briques qu'il cachait
        H = hasard(g+31); zb = q.get('z0', 0); u, v = np.floor(X+400).astype(int), np.floor(Z-zb).astype(int); a, b = 26, 15; i, j = u//a, v//b; d = np.ones(X.shape, int); creux = np.zeros(X.shape, bool)
        r, r2, r3 = H[(i*5+j*3) % 97, 11], H[(i*7+j*11) % 97, 23], H[(i*3+j*17) % 97, 37]; x, y = u-i*a-3-(r2*10).astype(int), v-j*b-4-(r3*6).astype(int); l = 5+(r2*5).astype(int); y = y-(np.abs(x-l/2) < l/4); d = np.where((r < .3) & (x >= 0) & (x < l) & (y == 0), 2, d); d = np.where((r < .3) & (x >= 1) & (x < l+1) & (y == -1), 0, d)
        s_ = q.get('pente'); sous = (s_[2]-s_[0]*np.abs(X-s_[1])-Z)/1.3-9 if s_ else q['z1']-Z-6 if 'z1' in q else np.full(X.shape, 99.); onde = np.sin(u*.23+g)*1.1+np.sin(u*.61+g*2)*.7; d = np.where(sous < 4.5+onde, 0, d)
        L = 46; k = u//L; p, p2 = H[k % 97, 5], H[k % 97, 19]; pied = 12 if zb < 1 else 6 if s_ is None else 99; cx, rx, ry = k*L+12+p2*(L-24), 7+p2*5, 7+p*9; e = lambda dv: np.hypot((u+.5-cx)/rx, np.maximum(v+dv+.5-pied+3, 0)/ry)+np.sin(u*1.1+k)*.06+np.sin(v*1.7+k*2)*.08
        tombe = (p < .5) & (e(0) < 1) & face; rang = v//4; brique = tombe & (v % 4 != 0) & ((u+rang*4) % 8 != 0) & (e(1) < 1); d = np.where(tombe, -1, d); return d, creux | tombe & ~brique
    if t == 'grain': H = hasard(g % 50)[np.floor(np.where(haut, Y, Z)).astype(int) % 97, np.floor(X).astype(int) % 97]; return np.where(H < .22, -1, np.where(H > .8, 1, 0))-1*(~haut), zero[1]
    if t == 'vitre': C = np.floor(X*.8+Z+g*3).astype(int) % 26; return np.where(C < 5, 2, np.where((C > 7) & (C < 10), 2, 0)), zero[1]      # deux reflets en biais
    if t == 'fer': C = np.floor((X+Y*2+Z+g*7)).astype(int) % 23; return np.where(C == 0, 1, 0)*haut, zero[1]
    return zero
# ─── le dessin ───
MATIERE = None      # une matière peinte au lieu des tons (`rempart.matiere`)
def solide(formes, taille_=(64, 64, 32, 48), ombres=True, plat=(), graine=1, carte=False):
    """l'image des formes (carte : et quelle forme est à chaque pixel) ; plat : les groupes sur lesquels on marche, ou un mur (les autres y posent leur trait noir et leur ombre, eux n'en ont pas) ; seuls, les objets rendent aussi leur contour"""
    w, h, cx, sol = taille_; Xs, Ys = np.meshgrid(np.arange(w), np.arange(h)); sx, sy = Xs-cx+.5, Ys-sol+.5; Z = np.full((h, w), -1e8); I = np.full((h, w), -1); NO = np.zeros((h, w, 3))
    for k, q in enumerate(formes):
        if q.get('fantome'): continue      # ne donne que son ombre (un objet dessiné à la main par-dessus)
        x0, x1, y0, y1, z0, z1 = boite(q); c = (slice(max(0, int(y0-z1+sol)-1), max(0, int(y1-z0+sol)+2)), slice(max(0, int(x0+cx)-1), max(0, int(x1+cx)+2)))
        if not sx[c].size: continue
        z, n = surface(q, sx[c], sy[c]); m = z > Z[c]+1e-3; Z[c][m] = z[m]; I[c][m] = k; NO[c][m] = n[m]
    plein = I >= 0; P = np.stack((sx, sy+Z, Z), -1); G = np.array([q['g'] if isinstance(q['g'], int) else 0 for q in formes]+[-1])[I]; lum = NO @ LUM; T = np.digitize(lum, SEUILS); creux = np.zeros((h, w), bool); dt = np.array([0 if callable(q.get('dt', 0)) else q.get('dt', 0) for q in formes]+[0])[I]; T = T+dt
    dec = lambda a, dx, dy, v: np.pad(a, 1, constant_values=v)[1+dy:1+dy+h, 1+dx:1+dx+w]
    for k, q in enumerate(formes):
        m = I == k
        if not m.any(): continue
        ys, xs = np.nonzero(m); a, b, c, e = ys.min(), ys.max()+1, xs.min(), xs.max()+1; d, cr = grain(q, P[a:b, c:e, 0], P[a:b, c:e, 1], P[a:b, c:e, 2], NO[a:b, c:e], q.get('graine', graine+k)); mm = m[a:b, c:e]; d = d+q['dt'](P[a:b, c:e, 0], P[a:b, c:e, 1]) if callable(q.get('dt')) else d; T[a:b, c:e] += (np.asarray(d)*mm).astype(int); creux[a:b, c:e] |= cr & mm
    T = np.clip(T, 0, 4)
    if ombres:      # l'ombre portée : un ton de moins là où une forme cache la lumière
        noirci = np.zeros((h, w), bool); face = NO[..., 1] > .6; portent = [q for q in formes if not q.get('sans_ombre')]
        for t in (1.2, 2.2, 3.4, 5, 7, 9.5, 12, 15, 19, 24):
            L = np.where(face[..., None], OMB_FACE, OMB_HAUT)*t; Q = P+L
            for q in portent:
                if q['g'] in plat and not q.get('ombre'): continue
                x0, x1, y0, y1, z0, z1 = boite(q)      # le point éclairé est à L*t de là : la fenêtre se décale d'autant, vers le bas pour le sol, vers la gauche
                c = (slice(max(0, int(y0-z1+sol+t*(.79-.55))-2), max(0, int(y1-z0+sol+t*(.79+.36))+3)), slice(max(0, int(x0+cx-.5*t)-2), max(0, int(x1+cx-.3*t)+3)))
                if sx[c].size: noirci[c] |= plein[c] & dedans(q, Q[c][..., 0], Q[c][..., 1], Q[c][..., 2])
        T = np.where(noirci & plein, np.maximum(T-1, 0), T)
    # le filet clair au bord d'un dessus, interrompu ; le trait noir entre deux groupes, le creux entre deux pièces
    id_ = np.where(plein, I*10+(NO[..., 2] > .5), -1); trou = R_.bruit(graine+7, w, h, 5); filet = plein & (NO[..., 2] > .7) & (dec(I, 0, 1, -1) == I) & (dec(NO[..., 2], 0, 1, 1.) < .5) & (trou > -.5); T = np.where(filet, np.minimum(T+1, 4), T)
    noir = np.zeros((h, w), bool); joint = np.zeros((h, w), bool); est_plat = np.isin(G, plat) if len(plat) else np.zeros((h, w), bool)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        g2, z2, i2, p2 = dec(G, dx, dy, -1), dec(Z, dx, dy, -1e8), dec(I, dx, dy, -1), dec(est_plat, dx, dy, False)
        noir |= plein & (i2 >= 0) & (g2 != G) & np.where(est_plat, ~p2, ~p2 & (z2 > Z)); noir |= plein & (i2 >= 0) & (g2 == G) & (i2 != I) & (z2 > Z+2.2) & ~est_plat; joint |= plein & (i2 >= 0) & (i2 != I) & (g2 == G) & (z2 > Z+.4) & ~est_plat
    T = np.where(joint | creux, np.where(est_plat, np.maximum(T-2, 0), np.maximum(T-2, 0)), T); C = np.array([q['m'] for q in formes]+[[N]*5], np.uint8); a = C[I, T]
    if MATIERE:      # la pierre d'une grande maison : la matière de la muraille, au pixel près (`rempart.py`)
        ombre_ = (noirci if ombres else np.zeros((h, w), bool)) & plein
        for k, q in enumerate(formes):
            m = I == k
            if m.any() and (c_ := MATIERE(q, P[m][:, 0], P[m][:, 1], P[m][:, 2], NO[m], ombre_[m])) is not None: a[m, :3] = c_
    a[noir] = N; a[~plein] = 0
    if not len(plat): bord = ~plein & (dec(plein, 1, 0, False) | dec(plein, -1, 0, False) | dec(plein, 0, 1, False) | dec(plein, 0, -1, False)); a[bord] = N
    im = Image.fromarray(a.astype(np.uint8), 'RGBA').copy(); return (im, I) if carte else im
