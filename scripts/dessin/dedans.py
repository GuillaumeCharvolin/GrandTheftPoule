"""Les pièces vues de dedans, avec la matière du dehors (commencé le 2/1/2027 ; R : « on va augmenter la qualité »).
`Piece` : une salle droite ; `Ronde` : une salle dans une tour. Les murs sont ceux de la muraille (`rempart.py` : sa brique, sa pierre claire, son cordon entre deux liserés d'or), les portes et les fenêtres aussi ; les meubles viennent du catalogue (`meubles.py`). Rien de neuf en 3D.
Repère : x, y = l'écran ; `fond` = le pied du mur du fond ; un meuble ou quelqu'un se pose avec son pied (`pose`, `quelqu_un`), du fond vers l'avant."""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from tresor import *
from base import hx, cerne
from maisons_du_roi import ovale, fenetre_oeuf, fenetre_bois, ratelier_mural
import facades as FA, fort as FO, briques as BR, tresor as TR, cachot3 as C3, meubles as ME, arbres as AR, bucheron as BU, taverne as TA, copies_mur as CM, poule_d_or as PO
B5 = [np.array(q, float) for q in BR.MURS['plaines'][1]]; D_, M_, C__, L_ = B5      # la pierre claire : joint, corps, clair, éclat
BRIQUE_, CLAIRE_ = BR.cinq('plaines'); EP = 12      # l'épaisseur d'un mur coupé
OR_ = [np.array(q[:3], float) for q in FA.PAYS['plaines']['accent']]; VERT_ = np.array(hx(FO.drap('plaines')), float)
CARTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'kit', 'ile-place-forte.png')
def teinte(a, m, f): a[m, :3] = np.clip(a[m, :3]*f, 0, 255)
# ─── les matières ───
def sol_(X, Y, g=0):
    """les dalles du chemin de ronde ; deux voisines n'ont jamais le même ton"""
    a = RP.dalles(X, Y, M_, C__, L_)*.86; r = np.floor(Y/13).astype(int); i = np.floor((X+np.where(r % 2 == 0, 0, 17))/34).astype(int); t = np.array((1, .93, .97, .89, 1.03))[(i*2+r*3+(i*r) % 3+g) % 5]; return a*t[..., None]
def face(u, v, hm, cordon=True):
    """la face d'un mur, de u (le long) et v (la hauteur) : un pied de pierre claire, la brique, un cordon entre ses deux liserés d'or, l'ombre du haut"""
    a = RP.nappe('plaines')[np.clip(519-v, 0, 519), (u+800) % 1600].astype(float); uf = u.astype(float)
    def bande(z, h):
        m = (v >= z) & (v < z+h); a[m] = RP.claire('plaines', uf+400, (v-z).astype(float), h)[m]; a[(v == z+h) | ((v == z-1) & (z > 0))] = 0
    m = v < 12; a[m] = RP.claire('plaines', uf+400, v.astype(float), 6)[m]; a[v == 12] = 0
    if cordon:
        z = hm-24; bande(z, 7)
        for w in (z-4, z+8): a[v == w] = OR_[1]; a[v == w+1] = OR_[3]; a[v == w+2] = OR_[2]; a[(v == w-1) | (v == w+3)] = 0
    e = hm-v; a[e < 4] *= .55; a[(e >= 4) & (e < 9)] *= .78; return a
def dessus(s, t):
    """le dessus d'un mur coupé : s le long, t en travers (0 à EP)"""
    i = np.floor(s/22).astype(int); k = np.floor(s).astype(int) % 22; a = np.zeros(s.shape+(3,))+C__; a[i % 3 == 1] = (C__*.6+M_*.4); a[k == 0] = D_; a[(t < 2) & (k > 1) & (k < 11)] = L_; a[t > EP-3] = M_; return a
def bord_noir(a, m):
    """un seul trait noir, au bord de la zone m et dedans"""
    p = np.pad(m, 1); b = m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]); a[b, :3] = 0
# ─── la pièce ───
class Piece:
    """porte : (x0, x1) dans le mur de devant ; cotes : [('G' ou 'D', y0, y1, z)], z : la hauteur où l'on arrive (un palier)"""
    def __init__(s, W, H, fond, hm, porte=None, cotes=(), cordon=True, g=0):
        s.W, s.H, s.fond, s.hm, s.L, s.porte, s.cotes = W, H, fond, hm, [], porte, cotes; s.a = a = np.zeros((H, W, 4)); a[..., 3] = 255; Y, X = np.mgrid[:H, :W]; s.X, s.Y = X, Y; h0 = fond-hm
        m = Y >= fond; a[m, :3] = sol_(X, Y-fond, g)[m]; teinte(a, m & (Y < fond+5), .68); teinte(a, m & (Y >= fond+5) & (Y < fond+8), .86); teinte(a, m & (X >= W-EP-7), .78); a[Y == fond-0, :3] = 0
        m = (Y < fond) & (Y >= h0); a[m, :3] = face(X+g*37, fond-1-Y, hm, cordon)[m]; haut = np.zeros((H, W), bool); haut[h0-EP:h0] = True
        for x, t in ((X < EP, X), (X >= W-EP, W-1-X)): z = x & (Y >= h0-EP); haut |= z; a[z, :3] = dessus(Y.astype(float)+5, t)[z]
        z = (Y >= H-EP) & haut | (Y >= H-EP); haut |= z; a[z, :3] = dessus(X.astype(float)+9, Y-H+EP)[z]; z = (Y >= h0-EP) & (Y < h0); a[z, :3] = dessus(X.astype(float), Y-h0+EP)[z]; s.haut = haut
        if porte: haut[H-EP:, porte[0]:porte[1]] = False; z = (Y >= H-EP) & (X >= porte[0]) & (X < porte[1]); a[z, :3] = (sol_(X, Y-fond, g)*.8)[z]
        for c, y0, y1, zz in cotes: x = (X < EP) if c == 'G' else (X >= W-EP); z = x & (Y >= y0-zz) & (Y < y1-zz); haut[z] = False; a[z, :3] = (sol_(X, Y-fond, g)*.72)[z]
        bord_noir(a, haut)
        if h0-EP > 0: a[:h0-EP] = (0, 0, 0, 255)
    def yw(s, x): return s.fond
    # ce qui est peint sur le sol ou sur le mur
    def sur(s, q, x, y):
        q = np.asarray(q).astype(float); h, w = q.shape[:2]; x0, y0 = round(x-w/2), round(y-h); u0, v0, u1, v1 = max(0, x0), max(0, y0), min(s.W, x0+w), min(s.H, y0+h); p = q[v0-y0:v1-y0, u0-x0:u1-x0]; k = p[..., 3:]/255; c = s.a[v0:v1, u0:u1]; c[..., :3] = c[..., :3]*(1-k)+p[..., :3]*k
    def au_mur(s, q, x, z): s.sur(q, x, s.fond-z)
    def tapis(s, x, y0, y1, l=34):
        m = (abs(s.X-x+.5) < l/2) & (s.Y >= y0) & (s.Y < y1); d = l/2-np.abs(s.X-x+.5); u = (s.Y-y0) % 28; los = np.abs(np.abs(s.X-x+.5)/8+np.abs(u-14)/10-1) < .11; k = np.where(s.X < x-l*.22, 2, 3); k = np.where(los, 1, k); s.a[m, :3] = VERT_[k][m]
        for e, c in ((0, OR_[1]), (1, OR_[3]), (2, OR_[2]), (3, VERT_[0])): s.a[m & (np.floor(d) == e), :3] = c
        teinte(s.a, (s.Y >= y0) & (s.Y < y1) & (s.X-x+.5 < -l/2) & (s.X-x+.5 > -l/2-2), .75)
    def paillasson(s):
        for a, b, y in ([(*s.porte, s.H-EP-16)] if s.porte else []): s.natte(a-4, y, b+4, y+14)
        for c, y0, y1, z in s.cotes:
            if not z: s.natte(*((EP+2, y0-3, EP+15, y1+3) if c == 'G' else (s.W-EP-15, y0-3, s.W-EP-2, y1+3)))
    def natte(s, x0, y0, x1, y1):
        e = np.minimum(np.minimum(s.X-x0, x1-1-s.X), np.minimum(s.Y-y0, y1-1-s.Y)); m = e >= 0; s.a[m, :3] = np.array([VERT_[1], OR_[2], OR_[1], VERT_[2], VERT_[3]])[np.clip(e, 0, 4)][m]
    def tremie(s, x, y, w=46, h=54):
        """l'escalier qui redescend : ses marches s'enfoncent vers nous, dans l'ombre ; une margelle de pierre claire sur trois côtés ; y : le haut"""
        x0 = round(x-w/2); m = (s.X >= x0) & (s.X < x0+w) & (s.Y >= y) & (s.Y < y+h); k = (s.Y-y)//7; r = (s.Y-y) % 7; c = np.where((r < 4)[..., None], C__, np.where((r == 6)[..., None], D_, M_)); f = np.maximum(.2, .96-k*.11); s.a[m, :3] = (c*f[..., None])[m]; z = m & (s.X >= x0+w-7); teinte(s.a, z, .7)
        for p in (((s.X >= x0-7) & (s.X < x0)), ((s.X >= x0+w) & (s.X < x0+w+7)), None): z = p & (s.Y >= y-2) & (s.Y < y+h+8) if p is not None else (s.X >= x0-7) & (s.X < x0+w+7) & (s.Y >= y+h) & (s.Y < y+h+8); s.a[z, :3] = dessus((s.Y if p is not None else s.X).astype(float), np.full(s.X.shape, 5.))[z]
        g = (s.X >= x0-7) & (s.X < x0+w+7) & (s.Y >= y-2) & (s.Y < y+h+8) & ~((s.X >= x0) & (s.X < x0+w) & (s.Y < y+h)); bord_noir(s.a, g)
    # ce qui a un pied
    def pose(s, q, x, y, dy=0):
        """q : une image (son bas au milieu), ou (image, ox, oy) avec son pied ; dy : de combien elle descend sous son pied"""
        if isinstance(q, tuple): i, ox, oy = q; s.L.append((y, lambda im: im.alpha_composite(i, (round(x-ox), round(y-oy)))) if x-ox >= 0 and y-oy >= 0 else (y, lambda im: colle_(im, i, round(x-ox), round(y-oy))))
        else: i = q if isinstance(q, Image.Image) else img(q); s.L.append((y, lambda im: colle_(im, i, round(x-i.width/2), round(y+dy-i.height))))
    def quelqu_un(s, x, y, qui, vue='S'):
        x, y = round(x), round(y)
        def f(im): im.alpha_composite(AR.ombre(), (x-9, y-2)); im.alpha_composite(BU.corps(*TA.metier(qui), vue, None, qui=qui), (x-16, y-36))
        s.L.append((y, f))
    def peint(s, y, f): s.L.append((y, f))
    def image(s):
        im = img(np.clip(s.a, 0, 255)).copy(); [f(im) for _, f in sorted(s.L, key=lambda q: q[0])]; h = 0 if isinstance(s, Ronde) else max(0, s.fond-s.hm-EP); return im.crop((0, h, s.W, s.H))
def colle_(im, q, x, y): x0, y0 = max(0, -x), max(0, -y); im.alpha_composite(q.crop((x0, y0, q.width, q.height)), (x+x0, y+y0))
class Ronde(Piece):
    """une salle dans une tour ronde, comme la fosse du cachot : le mur du fond suit la courbe ; devant, on ne voit que le dessus du mur. R : son rayon ; porte : sa demi-largeur, en bas ; droite : la demi-hauteur de la porte de droite"""
    K = .74
    def __init__(s, R, hm, porte=0, droite=0, g=0, bois=0):
        K = s.K; s.R, s.hm = R, hm; s.W = W = 2*(R+EP)+2; s.cx = W/2; s.cy = cy = round(K*R)+hm+EP+1; s.H = H = cy+round(K*R)+EP+1; s.fond = round(cy-K*R); s.L = []; s.cotes = []; s.porte = None; Y, X = np.mgrid[:H, :W]; s.X, s.Y = X, Y; s.a = a = np.zeros((H, W, 4)); a[..., 3] = 255
        x = X-s.cx+.5; y = Y-cy+.5; q = np.sqrt(np.maximum(0, R*R-x*x)); yw = np.round(-K*q)-.5; dans = np.abs(x) < R; sol = dans & (y > yw) & (y < K*q); v = np.floor(yw-y).astype(int); mur = dans & (v >= 0) & (v < hm); u = np.floor(np.arcsin(np.clip(x/R, -1, 1))*R).astype(int)
        a[sol, :3] = sol_(X, Y, g)[sol]; teinte(a, sol & (y-yw < 6), .68); teinte(a, sol & (y-yw >= 6) & (y-yw < 9), .86); teinte(a, sol & (x > R*.5) & (K*q-np.abs(y) < 9), .84)
        f = face(u+g*41, np.clip(v, 0, 999), hm, not bois); t = x/R
        if bois: f = torchis(u, np.clip(v, 0, 999), hm, bois)
        f *= np.where(t > .78, .62, np.where(t > .5, .8, np.where(t < -.8, .86, np.where((t > -.62) & (t < -.1), 1.08, 1))))[..., None]; a[mur, :3] = f[mur]      # la lumière vient de la droite : c'est le mur de gauche qui la prend
        ring = np.zeros((H, W), bool); an = np.zeros((H, W)); tr = np.zeros((H, W))
        for dy, half in ((-hm, y+hm <= 0), (0, y >= 0)):
            r = np.hypot(x, (y-dy)/K); m = (r >= R) & (np.hypot(x/(R+EP), (y-dy)/(K*R+EP)) < 1) & half; ring |= m; an[m] = (np.arctan2((y-dy)/K, x)*R)[m]; tr[m] = (R+EP-r)[m]
        m = (np.abs(x) >= R) & (np.abs(x) < R+EP) & (y > -hm) & (y < 0); ring |= m; an[m] = y[m]; tr[m] = 5
        a[ring, :3] = dessus(an+4000, tr)[ring]; tout = ring | sol | mur
        if porte: z = ring & (np.abs(x) < porte) & (y > 0); ring &= ~z; a[z, :3] = (sol_(X, Y, g)*.8)[z]
        if droite: z = ring & (x > 0) & (np.abs(y) < droite); ring &= ~z; a[z, :3] = (sol_(X, Y, g)*.72)[z]; s.natte(W-EP-17, cy-droite-3, W-EP-4, cy+droite+3)
        bord_noir(a, ring); b = np.zeros((H, W), bool); b[1:] = sol[1:] & mur[:-1]; a[b, :3] = 0; a[~tout] = (0, 0, 0, 255)
        if porte: yb = round(cy+K*R)-16; s.natte(round(s.cx)-porte-4, yb, round(s.cx)+porte+4, yb+14)
    def yw(s, x): return s.cy-s.K*math.sqrt(max(0, s.R**2-(x-s.cx)**2))
    def au_mur(s, q, t, z):
        """peint sur la paroi, à t degrés du milieu : chaque colonne suit la courbe"""
        q = np.asarray(q).astype(float); w = q.shape[1]; c = math.cos(math.radians(t)); n = max(5, round(w*c)); n += (n-w) % 2; g = round(s.cx+s.R*math.sin(math.radians(t))-n/2)
        for i in range(n):
            j = i if i < n//2 else w-n+i; x = g+i; y1 = round(s.yw(x+.5)-z); p = q[:, j]; k = p[:, 3:]/255; d = s.a[y1-len(p):y1, x]; d[:, :3] = d[:, :3]*(1-k)+p[:, :3]*k
def torchis(u, v, hm, pas=52):
    """l'étage de bois de la grosse tour, vu de dedans : l'enduit clair, ses poteaux et ses deux lisses (`chateau.colombage`, les mêmes tons)"""
    P = np.array([q[:3] for q in CREPI], float); F = np.array([q[:3] for q in FONCE], float); a = np.zeros(u.shape+(3,))+P[3]; a[v > hm-10] = P[2]; a[v > hm-5] = P[1]; w = (u+pas*40) % pas; d = np.abs(w-pas//2)
    for m, t in ((d < 4, w-pas//2+4),): a[m] = F[np.clip(np.where(t < 2, 2, np.where(t < 6, 3, 4)), 0, 4)][m]; a[(d == 4)] = 0
    for z, h in ((12, 7), (hm-14, 7)): m = (v >= z) & (v < z+h); a[m] = F[np.where(v-z >= h-2, 4, np.where(v-z < 2, 2, 3))][m]; a[(v == z-1) | (v == z+h)] = 0
    a[v >= hm-6] = P[1]; m = v < 12; a[m] = RP.claire('plaines', u.astype(float)+400, v.astype(float), 6)[m]; return a
# ─── les morceaux ───
CIEL = [np.array(q[:3]) for q in gam('4a86b8 78b4dc a8d4f0 d8f0fc ffffff')]
def le_jour(q):
    """une fenêtre du dehors, vue de dedans en plein jour : ses oranges deviennent le ciel"""
    q = np.array(q).astype(int); r, g, b = q[..., 0], q[..., 1], q[..., 2]; m = (r > 150) & (r-b > 70) | (r > 240) & (g > 225) & (b < 240) & (r-b > 25); l = (r*.3+g*.6+b*.1); q[m, :3] = np.array(CIEL)[np.where(l[m] > 225, 3, np.where(l[m] > 185, 2, 1))]; return q.astype(np.uint8)
def vue(x, y):
    """ce qu'on voit dehors, d'en haut : un coin de la vraie île, à sa taille"""
    def f(W, H, *_): return np.array(Image.open(CARTE).convert('RGB').crop((x, y, x+W, y+H))).astype(float)
    return f
def baie(ouv, haut, x, y):
    """une grande baie ouverte sur la cour, l'arc de la muraille, un appui de pierre claire"""
    RP.FONDS['vue'] = vue(x, y); RP.arche.cache_clear(); a = np.array(RP.arche(ouv, haut, 'vue', None)); RP.arche.cache_clear(); h, w = a.shape[:2]; J, I = np.mgrid[:9, :w]; a[h-9:, :, :3] = dessus(I.astype(float), J.astype(float)); a[h-9:, :, 3] = 255; a[h-9] = (0, 0, 0, 255); a[h-1] = (0, 0, 0, 255); a[h-9:, (0, w-1)] = (0, 0, 0, 255); return BR.cerne(np.pad(a, ((1, 0), (1, 1), (0, 0))))
def oeuf_ouvert(w, h, x, y, cadre=9):
    """la fenêtre en œuf de la façade, vue de dedans : ses claveaux, et dehors la place forte"""
    a, b = np.array(fenetre_oeuf(w, h, cadre=cadre, poule=True)), np.array(fenetre_oeuf(w, h, cadre=cadre, poule=False)); H, W = a.shape[:2]; J, I = np.mgrid[:H, :W]; c = (W-1)/2; G = np.full((H, 1), -1.); G[cadre:cadre+h, 0] = ovale(w, h); m = np.abs(I-c) < G; q = a.copy(); v = vue(x, y)(W, H); q[m, :3] = v[m]; d = m & ~np.roll(m, 1, 0) | m & (J < cadre+5) ; return q
def monte(W, H, ay, arc, Y, X):
    """derrière l'arc : l'escalier continue, dans l'ombre"""
    k = (H-1-Y)//6; r = (H-1-Y) % 6; c = np.where((r > 2)[..., None], C__, np.where((r == 0)[..., None], D_, M_)); return c*np.maximum(.14, .5-k*.06)[..., None]
RP.FONDS['monte'] = monte
def escalier(s, x, l=52, n=9, h=50, fond='monte'):
    """l'escalier du rempart contre le mur du fond, et son arc en haut"""
    y = s.fond; z = 7*n-16; s.au_mur(RP.arche(l-8, h, fond, None), x, z) if not isinstance(s, Ronde) else s.au_mur(RP.arche(l-8, h, fond, None), 0, z); q = RP.marches(l, n); s.pose(q, x, y+29)
    s.a[(s.X > x-l/2-22) & (s.X < x-l/2-15) & (s.Y > y) & (s.Y < y+28), :3] *= .72
def volee(s, x0, x1, xb, z, la=26):
    """l'escalier de profil le long du mur du fond, celui du cachot : un palier de x0 à x1 à la hauteur z, ses marches jusqu'à xb ; la pierre claire dessous, et le garde-corps de fer du cachot devant"""
    nb = z//6; y0 = s.fond; pas = (xb-x1)/nb; F = rgb(FER)
    def f(im):
        a = np.array(im).astype(float); J, I = np.mgrid[:200, :400]; P = RP.claire('plaines', I.astype(float), J.astype(float), 8); rg = lambda x: -1 if x < x1 else int((x-x1)/pas)
        for x in range(x0, xb):
            k = rg(x); h = z-6*(k+1)
            if h <= 0: continue
            t = y0-h; bout = rg(x+1) != k; c = C__*(1 if k % 2 else .97); a[t:t+la, x, :3] = c; a[t+1:t+3, x, :3] = L_; a[t-1, x, :3] = 0; a[t+la-3:t+la-1, x, :3] = L_; a[t+la-1, x, :3] = D_
            if k < 0 and (x-x0) % 26 == 25: a[t+1:t+la, x, :3] = M_*.86
            if k >= 0 and rg(x-1) != k: a[t+1:t+la, x, :3] = M_*.8
            v = np.arange(h-1); a[t+la:y0+la-1, x, :3] = P[(h-2-v) % 200, x % 400]*np.where(v < 4, .55, .82)[:, None]; a[y0+la-1, x, :3] = 0
            if bout: a[t-1:y0+la, x, :3] = 0 if h <= 6 else a[t-1:y0+la, x, :3]; a[t-1:t+6, x, :3] = 0; a[t+6:t+la+6, x, :3] = D_*.8
        # le garde-corps : il suit le palier, puis la pente
        y_ = lambda x: y0+la-3-(z if x < x1 else max(0, z-(x-x1)/pas*6)); n = round((xb-4-x0-3)/25); X_ = [x0+3+round((xb-9-x0)*i/n) for i in range(n+1)]
        for dz, T in ((9, (3, 2, 1)), (17, (4, 2, 1))):
            for x in range(X_[0], X_[-1]+1): y = round(y_(x)-dz); a[y-1, x, :3] = 0; a[y+3, x, :3] = 0; [a.__setitem__((y+i, x, slice(0, 3)), F[T[i]][:3]) for i in range(3)]
        for x in X_:
            y = round(y_(x)); a[y-19:y+2, x-2:x+3, :3] = 0
            for i, t in ((-1, 1), (0, 2), (1, 4)): a[y-19:y+1, x+i, :3] = F[t][:3]
            a[y-24:y-18, x-3:x+4, :3] = 0; a[y-25, x-1:x+2, :3] = 0
            for v, r in ((-24, 1), (-23, 2), (-22, 2), (-21, 2), (-20, 1)):
                for i in range(-r, r+1): a[y+v, x+i, :3] = F[4 if i > 0 and v < -22 else 3 if i >= 0 else 2][:3]
        im.paste(img(a))
    s.peint(y0+la-1, f); m = (s.Y >= y0+la) & (s.Y < y0+la+5) & (s.X >= x0) & (s.X < xb-8); teinte(s.a, m, .74)
def grille(w, h, porte=None, cote=None):
    """la grille du cachot, en long : des barreaux ronds entre deux traverses rivetées ; porte : (x0, x1), son cadre et sa serrure d'or"""
    F = rgb(FER); a = np.zeros((h+8, w, 4), int); Y, X = np.mgrid[:h+8, :w]
    def barre(x, y0, y1, r=1, T=(1, 2, 4)):
        a[y0:y1, x-r-1:x+r+2] = (0, 0, 0, 255)
        for i in range(-r, r+1): a[y0+1:y1-1, x+i, :3] = F[T[0] if i < 0 else T[1] if i == 0 else T[2]]
    def traverse(y, x0, x1, e=4): a[y-1:y+e+1, x0:x1] = (0, 0, 0, 255); [a.__setitem__((slice(y+j, y+j+1), slice(x0+1, x1-1), slice(0, 3)), F[(3, 2, 1, 1)[j]]) for j in range(e)]
    n = round((w-9)/10); X_ = [4+round((w-9)*k/n) for k in range(n+1)]
    for x in X_:
        barre(x, 6, h+8); a[6, (x-2, x+2), 3] = 0; a[3:7, x-1:x+2] = (0, 0, 0, 255); a[4:7, x, :3] = F[4]; a[2, x] = (0, 0, 0, 255)
    for y in (14, h-4):
        traverse(y, 0, w); 
        for x in X_: a[y+1, x, :3] = F[4]; a[y+2, x, :3] = F[0]
    if porte:
        p, q = porte; traverse(8, p-3, q+4, 4); traverse(h//2+2, p, q+1); traverse(h+3, p, q+1); [barre(x, 6, h+8, 2, (1, 2, 3)) for x in (p, q)]; y = h//2; a[y-2:y+12, q-12:q-3] = (0, 0, 0, 255); O = [v[:3] for v in rgb(OR)]; a[y-1:y+11, q-11:q-4, :3] = O[2]; a[y-1, q-11:q-4, :3] = O[4]; a[y-1:y+11, q-5, :3] = O[3]; a[y+10, q-11:q-4, :3] = O[1]; a[y+3:y+7, q-8, :3] = 0
    return a.astype(np.uint8)
def grille_cote(s, x, y0, y1, h):
    """la même, par la tranche : la traverse du haut, un barreau après l'autre"""
    F = rgb(FER); n = (y1-y0)//10
    for k in range(n+1):
        y = y0+round((y1-y0)*k/n)
        def f(im, y=y, fin=k == n):
            a = np.zeros((h, 5, 4), int); a[:] = (0, 0, 0, 255); [a.__setitem__((slice(1, h-1), i, slice(0, 3)), F[t]) for i, t in ((1, 1), (2, 2), (3, 4))]; a[3, 1:4, :3] = F[3]; a[6, 1:4, :3] = F[1]; colle_(im, img(a), x-2, y-h)
        s.peint(y, f)
@functools.lru_cache(None)
def meuble(nom, *a, **k): return FA.rends(ME.renforce(getattr(ME, nom)(*a, **k), 3) if nom in ('comptoir', 'table', 'banc', 'etabli') else getattr(ME, nom)(*a, **k), 200, 160, bas=40)
@functools.lru_cache(None)
def colonne(h=84, r=12):
    """une colonne ronde de la muraille, coupée comme les murs"""
    return RP.rends(tour_(0, 0, r, h, pied=12, cordons=(h-26,), couronne=0)+[tour(0, 0, h, h+8, ((h, r+4), (h+8, r+4)), C_, 'briques', h=8, r=r+4, g=groupe(), dt=1, k_=.62)], 90, 150, bas=30)
@functools.lru_cache(None)
def longue_vue():
    """la longue-vue du guetteur sur son trépied de chêne : elle pointe vers la fenêtre"""
    a = np.zeros((40, 40, 4), int); O = rgb(gam('5a3208 8e5814 c68a2c eebc58 fff0b4')); B = rgb(CHENE)
    for x0, y0, x1, y1, t in ((17, 19, 8, 37, 2), (18, 19, 27, 37, 3), (17, 19, 17, 35, 1)):
        for i in range(y0, y1+1): x = round(x0+(x1-x0)*(i-y0)/(y1-y0)); a[i, x:x+2, :3] = (B[t], B[min(4, t+1)]); a[i, x:x+2, 3] = 255
    for i in range(30):
        x = 4+i; y = 24-i//2; r = 1 if i < 6 else 2 if i < 17 else 3; anneau = i in (0, 6, 7, 16, 17, 28, 29)
        for j in range(-r, r+1): k = 4 if j == -r+1 and r > 1 else 3 if j < 0 else 2 if j < r else 1; a[y+j, x] = (*O[max(0, k-1) if anneau else k][:3], 255)
    return cerne(a).astype(np.uint8)
