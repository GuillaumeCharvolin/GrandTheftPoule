"""Quelques secondes de la vraie partie, rejouées avec les nouveaux dessins : le jeu dit où est chacun et ce qu'il fait (`ile-film.ts`), la vraie île fait le décor (`ile.py`), et les gestes sont ceux des métiers. Rien n'est mis en scène.
Une seule règle pour passer derrière les choses : le décor garde, pixel par pixel, le pied de ce qui est dessiné là (`profondeur`) ; on ne voit de quelqu'un que ce qui n'est pas caché.
python3 vivre.py <dossier> <film-heure.json> <sortie.gif> x0 y0 x1 y1 [de, à (images)] ; `… vue <png> <image>` : une seule image"""
import sys; sys.dont_write_bytecode = True
import json, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paysages import *
import ile as IL, nuit as NU, vie as V, carrier as CA, cueillette as CU, peche as PE, berger as BE, chute as CH, bucheron as B, passages as PA, outils as O, sols as SO
from vie import Q
B.PORTE = V.equipe
PAS = 4.5      # la marche validée : une pose tous les 4,5 px (56 px par seconde)
def ombre_seule(a, b):
    """les pixels où l'on n'a posé qu'une ombre : la même couleur, assombrie ; on peut passer dessus"""
    k = b.astype(float)/np.maximum(a, 1); m = k.mean(-1); return (abs(k-m[..., None]).max(-1) < .04) & (m > .5) & (m < .9)
def profondeur(L):
    """le décor peint, et le pied de ce qui se voit à chaque pixel (0 : le sol)"""
    im = SO.terrain(np.array(L.carte)).copy(); Z = np.zeros((im.height, im.width), np.int32); a = np.array(im)[..., :3]
    for y, _, f in sorted(L.L, key=lambda q: q[:2]): f(im); b = np.array(im)[..., :3]; d = (a != b).any(-1); d &= ~ombre_seule(a, b); Z[d] = y; a = b
    return im, Z
va = lambda t, a, b: min(1, max(0, (t-a)/(b-a)))
def boucle(t, n, d): return t % (n+d)
class Film:
    METIER = {'taille la pierre': 'pierre', 'moissonne': 'ble', 'coupe du bois': 'bois', 'cueille des herbes': 'herbes', 'garde ses moutons': 'mouton', 'pêche': 'poisson'}
    def __init__(s, dossier, film, x0, y0, x1, y1):
        F = json.load(open(os.path.join(dossier, film))); s.ile = IL.Ile(dossier); s.F = F; s.I = F['images']; X0, Y0, X1, Y1 = x0-1, y0-1, x1+1, y1+1; s.lieux = [(b['x']-b['w']/2, b['y']-b['h']/2, b['x']+b['w']/2, b['y']+b['h']/2-.02) for b in s.ile.d['batiments']]
        s.gens = [i for i in range(len(F['gens'])) if any(f[i] and X0 < f[i][0] < X1 and Y0 < f[i][1] < Y1 for f in s.I[::5])]; s.poste = {i: s.travaille(i) for i in s.gens}; s.ecarte()
        L, s.P, s.cadre = s.ile.coin(x0, y0, x1, y1, brut=True); s.bats = L.bats; s.ponts = L.ponts; s.feux = [(x, y, r*IL.U) for x, y, r in L.feux]; s.noir = 0.; s.portes = {}; s.traj = {i: s.suit(i) for i in s.gens}; s.fond, s.Z = profondeur(L)
        for x, y, e_o in s.ponts:      # on marche sur un pont : seul son parapet de devant cache
            b = y+(32 if e_o else 62); r = s.Z[max(0, b-140):b-27 if e_o else b, max(0, x-90):x+90]; r[r == b] = 0
    def ecarte(s):
        """à chacun sa place : deux personnes au travail ne se marchent pas dessus (dans le jeu d'aujourd'hui, elles s'entassent ; avec un rocher ou une motte par poste, elles s'écarteront d'elles-mêmes)"""
        T = [i for i, w in s.poste.items() if w and w != 'poisson']; U_ = IL.U; Q_ = {i: [s.I[0][i][0]*U_, s.I[0][i][1]*U_] for i in T}
        for _ in range(200):
            for i in T:
                for j in T:
                    if i < j:
                        a, b = Q_[i], Q_[j]; dx, dy = b[0]-a[0], b[1]-a[1]; l = 150 if s.poste[i] == 'pierre' else 118; mx, my = l-abs(dx), 56-abs(dy)
                        if mx > 0 and my > 0:
                            if mx/l < my/56 or abs(dy) < 6: e = 1.5*(1 if dx >= 0 else -1); a[0] -= e; b[0] += e
                            else: e = 1.5*(1 if dy >= 0 else -1); a[1] -= e; b[1] += e
        for i in T: x, y = Q_[i][0]/U_, Q_[i][1]/U_; s.I = s.F['images']; [f[i].__setitem__(slice(0, 2), [x, y]) for f in s.I if f[i]]
        s.ile.sauf = [s.I[0][i][:2] for i in T]
    def travaille(s, i):
        """son geste, s'il reste à son poste tout le film"""
        f = s.I[0][i]; g = s.I[-1][i]
        return next((w for k, w in s.METIER.items() if f[5].startswith(k)), None) if f and g and f[4] == g[4] == 'travail' and abs(f[0]-g[0])+abs(f[1]-g[1]) < .05 else None
    def dedans(s, p): return next((k for k, (a, b, c, d) in enumerate(s.lieux) if a < p[0] < c and b < p[1] < d), None)
    def porte(s, k, x, y):
        """la porte par où l'on entre dans ce bâtiment : (devant, dedans, la vue, le rectangle), en pixels"""
        a, b, c, d = s.lieux[k]; bx, by = s.P((a+c)/2, d+.02); L = [(abs(bx-X)+abs(by-Y), X, Y, p) for X, Y, p in s.bats if p]
        if not L: return None
        e, X, Y, p = min(L, key=lambda q: q[0])
        if e > 40: return None
        q = min(p, key=lambda q: abs(X+(q[2] if q[0] == 'cote' else (q[-5]+q[-3])/2)-x))
        if q[0] == 'cote': _, c_, m, ym = q; return [(X+m+c_*34, Y+ym+2), (X+m-c_*12, Y+ym+2)], 'O' if c_ > 0 else 'E', ('cote', c_, X+m, Y+ym+2)
        mer = q[0] == 'navire'; q = q[mer:]; r = (X+q[0], Y+q[1], X+q[2], Y+q[3]); cx = (r[0]+r[2])/2; return ([(cx, Y+27)] if mer else [])+[(cx, r[3]+(8 if mer else 6)), (cx, r[3]-14)], 'N', ('face', *r, q[4])      # un navire : la passerelle, le pont, puis la porte de la cabine
    def suit(s, i):
        """son trajet, image par image : [x, y, vue, la pose de la marche ou rien, le seuil qu'il passe ou rien] ; rien : on ne le voit pas"""
        ox, oy = s.P(0, 0); T = [[ox+f[i][0]*IL.U, oy+(f[i][1]+.04)*IL.U, IL.vue(f[i][2:4]), None, None] if f[i] else None for f in s.I]; D = [s.dedans(f[i]) if f[i] else None for f in s.I]; n = len(T); R = [q and list(q) for q in T]
        for t in range(n):
            if D[t] is not None: R[t] = None
        for t in range(1, n):
            entre = D[t] is not None and D[t-1] is None and T[t] and T[t-1]; sort = D[t] is None and D[t-1] is not None and T[t] and T[t-1]
            if not (entre or sort): continue
            p = s.porte(D[t] if entre else D[t-1], *T[t][:2])
            if not p: continue
            C, vue, seuil = p; ax, ay = C[0]; lon = [math.hypot(c[0]-e[0], c[1]-e[1]) for c, e in zip(C, C[1:])]; m = max(8, round(sum(lon)/2.8))
            if math.hypot(T[t][0]-ax, T[t][1]-ay) > 130: continue
            def sur(k):      # où l'on est, le long du chemin qui mène dedans
                l = k*sum(lon)
                for c, e, g in zip(C, C[1:], lon):
                    if l <= g: return c[0]+(e[0]-c[0])*l/g, c[1]+(e[1]-c[1])*l/g
                    l -= g
                return C[-1]
            if entre:
                for u in range(max(0, t-18), t):
                    if R[u] and D[u] is None: k = va(u, t-18, t-1); k = k*k*(3-2*k); R[u][0] += (ax-R[u][0])*k; R[u][1] += (ay-R[u][1])*k
                for u in range(t, min(n, t+m)): R[u] = [*sur((u-t+1)/m), vue, 0, seuil]
                e = t+m; s.portes.setdefault(seuil, []).append((e-18, e-12, e, e+6))
            else:
                for u in range(max(0, t-m), t): R[u] = [*sur((t-u)/m), {'N': 'S', 'O': 'E', 'E': 'O'}[vue], 0, seuil]
                for u in range(t, min(n, t+18)):
                    if R[u] and D[u] is None: k = 1-va(u, t, t+17); k = k*k*(3-2*k); R[u][0] += (ax-R[u][0])*k; R[u][1] += (ay-R[u][1])*k
                e = t-m; s.portes.setdefault(seuil, []).append((e-6, e, e+12, e+18))
        for q in R:      # sur un pont, on marche au milieu
            for x, y, e_o in s.ponts:
                a, b = (abs(q[0]-x), abs(q[1]-y)) if q and e_o else (abs(q[1]-y), abs(q[0]-x)) if q else (999, 999)
                if a < 116 and b < 70: k = 1-va(a, 66, 116); k = k*k*(3-2*k); q[e_o] += ((y if e_o else x)-q[e_o])*k
        d, arret = 0., 99
        for t in range(1, n):      # la pose suit la distance parcourue : le pied ne glisse pas
            if R[t] and R[t-1]: pas = math.hypot(R[t][0]-R[t-1][0], R[t][1]-R[t-1][1]); d += pas; arret = 0 if pas > .5 else arret+1; R[t][3] = int(d/PAS) % 8 if arret < 3 else None
        return R
    def pose(s, im, x, y, f, l=150, h=130, voit=None):
        """f dessine quelqu'un dont le pied est en (x, y) ; ce qui est devant lui le cache ; voit : une autre règle (sur un seuil)"""
        x, y = round(x), round(y); X, Y = x-l//2, y-h+30; c = Image.new('RGBA', (l, h)); f(c, x-X, y-Y); a = np.array(c); H, W = s.Z.shape; yy, xx = np.mgrid[Y:Y+h, X:X+l]; dans = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
        z = np.zeros((h, l), int); z[dans] = s.Z[yy[dans], xx[dans]]; a[((z > y) if voit is None else ~voit(xx, yy)) | ~dans] = 0; c = Image.fromarray(a); im.alpha_composite(c.crop((max(0, -X), max(0, -Y), l, h)), (max(0, X), max(0, Y)))
    @functools.lru_cache(None)
    def eau(s, x, y):
        """à quel point c'est de l'eau, ici (0 à 5) : on lance sa ligne du bon côté"""
        a = np.asarray(s.fond.convert('RGB')).astype(int); return sum(1 for i, j in ((0, 0), (-14, 0), (14, 0), (0, -8), (0, 8)) if 0 <= round(x)+i < a.shape[1] and 0 <= round(y)+j < a.shape[0] and (lambda p: p[2] > p[0]+30 and p[2] >= p[1])(a[round(y)+j, round(x)+i]))
    def geste(s, im, t, i, x, y, w):
        """au travail : le geste de son métier, en boucle, chacun à son rythme ; ce qu'il travaille est à côté de lui"""
        q = Q(s.F['gens'][i]); s_ = 1 if i % 2 else -1; t += i*37
        if w == 'ble': n = 3+i % 2; s.pose(im, x+s_*MO.PAS, y, lambda c, a, b: MO.etape(c, a, b, s_, boucle(t, MO.coupe(n), 30), n, q, i % 3), 260, 190)
        elif w == 'herbes': n = 3; s.pose(im, x+s_*CU.PAS, y, lambda c, a, b: CU.etape(c, a, b, s_, boucle(t, CU.duree(n), 26), n, q, i % 3), 240, 180)
        elif w == 'mouton': n = 3; s.pose(im, x+s_*BE.PAS, y, lambda c, a, b: BE.etape(c, a, b, s_, boucle(t, BE.duree(n), 30), n, q), 260, 190)
        elif w == 'pierre': n = i % 3; s.pose(im, x+(26, -26, 30)[n], y, lambda c, a, b: CA.etape(c, n, a, b, boucle(t, CA.duree(n), 10), q), 300, 220)
        elif w == 'poisson': n = 3; s_ = max((1, -1), key=lambda k: s.eau(x+k*PE.PAS, y+3)*10+(k == s_)); s.pose(im, x, y, lambda c, a, b: (PE.dessous(c, a, b, s_, boucle(t, PE.duree(n), 30), n), PE.geste(c, a, b, s_, boucle(t, PE.duree(n), 30), n, q)), 320, 240)
        elif w == 'bois':
            c_ = ('1A', '1D', '1E')[i % 3]; k = boucle(t, CH.TOTAL, 24); k = min(k, CH.TOTAL-1); ax = x-B.place(c_, s_)
            s.pose(im, ax, y, lambda c, a, b: c.alpha_composite(CH.etape(c_, s_, k), (a-CH.X0, b-CH.SOL)), 400, 260); s.pose(im, x, y+1, lambda c, a, b: (V.ombre(c, a, b), c.alpha_composite(B.pose(CH.lui(k), s_, q[0], q[1], qui=q[2]), (a-B.X0, b-B.SOL))))
    def image(s, t):
        im = s.fond.copy(); G = []; ouv = {}
        for r, L in s.portes.items():
            k = max(va(t, a, b)*(1-va(t, c, d)) for a, b, c, d in L)
            if r[0] == 'face' and k > 0 and r[1] >= 0 and r[2] >= 0 and r[3] <= im.width and r[4] <= im.height: double = r[5]; o = r[1:5]; c = im.crop(o); im.paste(PA.ouvre(c, (0, 0, *c.size), k, double), o)
        for i in s.gens:
            q = s.traj[i][t]
            if q and -40 < q[0] < im.width+40 and 0 < q[1] < im.height+60: G.append((q[1], i, q))
        for y, i, (x, _, vue, pas, seuil) in sorted(G, key=lambda g: g[:2]):
            if s.poste[i]: s.geste(im, t, i, x, y, s.poste[i]); continue
            qui = Q(s.F['gens'][i]); v = None
            if seuil and seuil[0] == 'face': _, x0, y0, x1, y1, _ = seuil; v = lambda a, b, y=y, x0=x0, y0=y0, x1=x1, y1=y1: b == b if y > y1-3 else (a > x0) & (a < x1-1) & (b >= y0) & (b < y1-1)
            elif seuil: _, c_, m, ym = seuil; v = lambda a, b, c_=c_, m=m, ym=ym: ((a-m)*c_ > 6) & (b >= ym-31)
            s.pose(im, x, y, (lambda c, a, b: V.pose_(c, a, b, qui, vue, pas)) if not seuil else lambda c, a, b: c.alpha_composite(V.corps(qui, vue, pas), (a-(15 if vue == 'O' else 16), b-36)), voit=v)
        if s.noir: im = NU.nuit(im, s.feux, s.noir)
        return im.crop(s.cadre)
if __name__ == '__main__':
    v = sys.argv[1:]; F = Film(v[0], v[1], *map(float, v[3:7])); g = lambda a: a.resize((a.width*2, a.height*2), 0)
    h = float(v[1][5:-5]); F.noir = 1. if h >= 22 or h < 5 else (h-20)/2 if h >= 20 else (7-h)/2 if h < 7 else 0.      # `REGLAGES.nuit`
    if v[7:8] == ['vue']: F.image(int(v[9])).convert('RGB').save(v[8])
    else: a, b = map(int, v[7:9]) if len(v) > 8 else (0, len(F.I)); O.gif(v[2], [g(F.image(t)) for t in range(a, b)], 50, 8)
