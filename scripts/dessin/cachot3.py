"""Le cachot, ses trois paliers (8, 16, 24 cellules ; `cachot1`, `cachot_`) ; le palier 3, refait après la revue 20 (R, 29/12) : la même fosse et ses trois anneaux de huit cellules, mais avec ce qui existe déjà. La brique, la pierre et les merlons de la muraille (`rempart.py`), son arc, sa herse et ses planches, la tour et la pancarte du trésor, et la grue de la carrière (`grue.py`), une cage au bout de sa corde.
Repère : (0, 0) = le milieu de la fosse, au sol ; à l'écran, y = Y - Z. python3 cachot.py 3 [png]"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tresor import *
import cachot as CA, grue as GR
K, R, e, n, HR, H, GAL = .62, 180, 30, 3, CA.HR, CA.H, 18
Re = R+e; Rg = R-GAL
FERS = rgb(FER)      # la matière des garde-corps
def regle(p):
    """les mesures d'un palier : un anneau de huit cellules de plus à chaque fois, et la fosse s'élargit"""
    global R, e, n, Re, Rg, YW, DX, PAL, FERS
    R, e, n, DX, PAL = {1: (122, 20, 1, 34, 20), 2: (150, 26, 2, 36, 24), 3: (180, 30, 3, 44, 28)}[p]; Re, Rg, YW = R+e, R-GAL, -K*R; FERS = rgb(FER if p == 3 else CHENE)
def cellule(W, H_, ay, arc, Y, X):
    """derrière les barreaux : l'ombre, un peu de brique au fond, une paillasse"""
    f = RP.nappe('plaines')[:H_, 200:200+W].astype(float)*np.where(np.hypot(X-W/2, (Y-H_*.55)*.8) < W*.3, .42, .27)[..., None]; p = Y > H_-9; f[p] = np.where(((X*2+Y*3) % 7 < 2)[..., None], (120, 88, 34), (164, 124, 54))[p]; f[H_-9] = 0; return f
RP.FONDS['cellule'] = cellule
def creux(im, ox, oy, t, z, q):
    """une pièce peinte sur la paroi du fond, à t degrés du milieu : elle suit la courbe ; z : son bas"""
    q = np.asarray(q); w = q.shape[1]; g = round(ox+R*math.sin(math.radians(t))-w/2)
    for i in range(w): x = g+i-ox+.5; y1 = round(oy-K*math.sqrt(max(0, R*R-x*x))-z); im.alpha_composite(Image.fromarray(q[:, i:i+1].astype(np.uint8)), (g+i, y1-q.shape[0]))
def porte_cellule():
    """une cellule : l'arc de la muraille ; trois barreaux ronds et deux traverses rivetées, chacun son trait noir, son corps et son éclat"""
    ep, ouv, ht = 6, 24, 43; a = RP.arche(ouv, ht, 'cellule', None, ep=ep).astype(int); H_, W_ = a.shape[:2]; F = rgb(FER); Y, X = np.mgrid[:H_, :W_]; p = (X >= ep+1) & (X < ep+ouv-1) & (a[..., :3].sum(-1) < 420) & (Y > ep)
    def mets_(m, k): a[m & p, :3] = F[np.broadcast_to(k, m.shape)][m & p]
    for x in (ep+5, ep+12, ep+19): a[(np.abs(X-x) == 2) & p, :3] = 0; mets_(np.abs(X-x) <= 1, np.where(X < x, 1, np.where(X == x, 2, 4)))
    for y in (H_-15, H_-32):
        a[((Y == y-1) | (Y == y+4)) & p, :3] = 0; mets_((Y >= y) & (Y < y+4), np.where(Y == y, 3, np.where(Y == y+1, 2, 1)))
        for x in (ep+5, ep+12, ep+19): a[y+1, x, :3] = F[4]; a[y+2, x, :3] = F[0]
    m = p & (Y < H_*.28); a[m, :3] = a[m, :3]*.72; return BR.cerne(a.astype(np.uint8))
def lanterne():
    """la lanterne du lampadaire (validée) : la flamme claire au cœur ; pendue à un crochet de fer planté dans le pilier"""
    import dehors as DE; L = DE.LANTERNE; q = Image.new('RGBA', (len(L[0]), len(L)+4)); [q.putpixel((i, j+4), (*({'k': (0, 0, 0)} | DE.LUEUR)[c][:3], 255)) for j, l in enumerate(L) for i, c in enumerate(l) if c != '.']
    for i, j, t in ((5, 0, 0), (6, 0, 0), (7, 0, 0), (8, 0, 0), (9, 0, 0), (5, 1, 0), (6, 1, 4), (7, 1, 3), (8, 1, 2), (9, 1, 0), (5, 2, 0), (6, 2, 0), (7, 2, 3), (8, 2, 0), (9, 2, 0), (6, 3, 0), (7, 3, 3), (8, 3, 0)): q.putpixel((i, j), (*rgb(FER)[t][:3], 255) if t else (0, 0, 0, 255))
    return q
def fosse():
    """le dedans, vu d'en haut : la paroi du nord, ses cellules, deux galeries et leur garde-corps, le fond ; l'image, et où est son (0, 0)"""
    zf = H-n*HR; ox, oy = R+3, round(K*R)+H+3; h, w = oy+round(K*R)-H+4, 2*R+6; Yp, Xp = np.mgrid[:h, :w]; X = Xp-ox+.5; S = Yp-oy+.5; trou = np.hypot(X, (S+H)/K) < R; Yw = -K*np.sqrt(np.maximum(0, R*R-X*X)); zw = Yw-S; V = -1e6; Z = np.where((zw <= H) & (zw >= zf) & (np.abs(X) < R), zw, V); Q = np.where(Z > V, 1, 0); N_ = np.zeros((h, w), int)
    for i in range(1, n):
        zg = H-i*HR; r = np.hypot(X, (S+zg)/K); m = (r < R) & (r >= Rg) & (zg > Z); Z[m] = zg; Q[m] = 2; N_[m] = i; z = -K*np.sqrt(np.maximum(0, Rg*Rg-X*X))-S; m = (np.abs(X) < Rg) & (z <= zg) & (z > zg-8) & (z > Z); Z[m] = z[m]; Q[m] = 3; N_[m] = i
    m = (np.hypot(X, (S+zf)/K) < R) & (zf > Z); Z[m] = zf; Q[m] = 4; Y = S+Z; d, mo, c, l = [np.array(q, float) for q in BR.MURS['plaines'][1]]
    an = np.arcsin(np.clip(X/R, -1, 1)); u = an*R; et = np.clip(np.floor((H-Z)/HR).astype(int), 0, n-1); v = Z-(H-(et+1)*HR); a = np.zeros((h, w, 3))
    ombre = np.where(X < -R*.62, -2, np.where(X < -R*.2, -1, 0))-(et > 0)*1-(v > HR-15)*1      # l'ombre : à gauche, sous chaque galerie, et plus on descend
    q = RP.nappe('plaines')[np.clip(300-np.floor(Z).astype(int), 0, 519), np.clip(np.floor(u).astype(int)+800, 0, 1599)].astype(float)
    pil = np.min([np.abs(u-math.radians(t)*R) for t in (-54, -18, 18, 54)], 0); p = pil < 7; pc = RP.claire('plaines', u*0+6, v, 10, 60); pc[(pil > 5.4)] = d; q = np.where(p[..., None], pc, q); q[(pil >= 7) & (pil < 8)] = 0; pi = v < 6; q = np.where(pi[..., None], RP.claire('plaines', u+400, v, 6), q); q[(v >= 6) & (v < 7)] = 0; co = v > HR-8; q = np.where(co[..., None], RP.claire('plaines', u+400, v-HR+8, 8), q); q[(v > HR-9) & (v <= HR-8)] = 0
    m = Q == 1; a[m] = (q*RP.CRANS[np.clip(ombre, -3, 1)+3])[m]
    r = np.hypot(X, Y/K); t = np.arctan2(Y/K, X); m = Q == 2; D = RP.dalles(t*R+900, R-r, mo, c, l); a[m] = (D*RP.CRANS[np.clip(np.where(R-r < 5, -2, -1), -3, 1)+3])[m]; m = Q == 3; a[m] = (RP.claire('plaines', np.arcsin(np.clip(X/Rg, -1, 1))*Rg+400, Z-(H-N_*HR-8), 8)*RP.CRANS[np.where(X < -R*.2, 1, 2)])[m]
    m = Q == 4; D = RP.dalles(X+900, Y/K+900, mo, c, l); a[m] = (D*RP.CRANS[np.where(r > R*.93, 0, 1)])[m]
    g = Q*100+N_*10+np.where(Q == 1, et, 0); b = np.zeros((h, w), bool); b[1:] |= g[1:] != g[:-1]; b[:, 1:] |= g[:, 1:] != g[:, :-1]; a[b] = 0; im = Image.fromarray(np.dstack([np.clip(a, 0, 255), 255*trou]).astype(np.uint8))
    ce, lan = porte_cellule(), lanterne()
    for i in range(n-1, -1, -1):
        zb = H-(i+1)*HR; fond, im = im, Image.new('RGBA', (w, h+HR), (0, 0, 0, 0))
        for t in (-TC, TC): creux(im, ox, oy, t, zb+5, ce)
        for t in (-18, 18) if i == 0 else ((18,) if i == 1 else (-18,)): x = R*math.sin(math.radians(t)); im.alpha_composite(lan, (round(ox+x-lan.width/2), round(oy-K*math.sqrt(R*R-x*x)-zb-22-lan.height)))
        k = np.array(im)[:h]; k[~((Q == 1) & (et == i)) | b] = 0; fond.alpha_composite(Image.fromarray(k)); im = fond      # la galerie d'au-dessus cache le haut des cellules
    escaliers(im, ox, oy); k = np.array(im)[:h]; k[~trou] = 0; return Image.fromarray(k), ox, oy
TC, DX, PAL, LA = 32, 44, 28, 10      # l'angle des cellules ; la demi-longueur d'une volée ; la longueur d'un palier ; la largeur des marches à l'écran
YW = -K*R
def couloir(i): return YW-1 if i == 0 else YW+3+i*LA      # chaque volée descend devant la précédente, jamais dessous
def bord(i):
    """le bord de la galerie i, de gauche à droite, avec son palier qui avance ; deux morceaux : la volée qui en part les sépare"""
    c = lambda x: -K*math.sqrt(max(0, Rg*Rg-x*x)); s = -1 if i % 2 else 1; av = couloir(i)+LA+1; f = lambda x: max(c(x), av) if DX <= s*x <= DX+PAL else c(x)
    A = [(Rg*math.sin(math.radians(t)), -K*Rg*math.cos(math.radians(t))) for t in range(-105, 106)]; A = [q for q in A if abs(q[0]) > DX+PAL+1 or q[1] > 0 or not DX-1 <= s*q[0]]
    dehors_ = sorted([q for q in A if s*q[0] > DX+PAL+9], key=lambda q: math.atan2(q[0], -q[1]/K)); dedans = [q for q in A if s*q[0] <= DX-8]; p = [(s*x, f(s*x)) for x in range(DX, DX+PAL+1)]
    return (p+(dehors_ if s > 0 else dehors_[::-1])), sorted(dedans, key=lambda q: s*math.atan2(q[0], -q[1]/K), reverse=True), av, s
def garde_corps(im, ox, oy, i, bouts=(0, 1)):
    """le garde-corps de la galerie i : une main courante et une lisse rondes, des poteaux à pommeau ; la même épaisseur partout, mesurée en travers de la courbe"""
    a = np.array(im).astype(int); h, w = a.shape[:2]; F = FERS; zg = H-i*HR; p1, p2, av, s = bord(i); Yp, Xp = np.mgrid[:h, :w]
    def ligne(P, z, T):
        P = [(ox+x, oy+y-zg-z) for x, y in P]; best = np.full((h, w), 9.); lum = np.zeros((h, w))
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            L = math.hypot(x1-x0, y1-y0)
            if L < .01: continue
            u0, v0, u1, v1 = int(min(x0, x1))-5, int(min(y0, y1))-5, int(max(x0, x1))+6, int(max(y0, y1))+6; u0, v0 = max(0, u0), max(0, v0); X, Y = Xp[v0:v1, u0:u1]+.5, Yp[v0:v1, u0:u1]+.5
            if X.size == 0: continue
            t = np.clip(((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/L/L, 0, 1); dx, dy = X-x0-t*(x1-x0), Y-y0-t*(y1-y0); d = np.hypot(dx, dy); m = d < best[v0:v1, u0:u1]; best[v0:v1, u0:u1][m] = d[m]; lum[v0:v1, u0:u1][m] = (dx*.45-dy*.9)[m]
        ok = a[..., 3] > 0; a[(best < 2.5) & ok, :3] = 0; m = (best < 1.55) & ok; a[m, :3] = F[np.where(lum > .6, T[0], np.where(lum > -.6, T[1], T[2]))][m]
    def poteau(x, y):
        x, y = round(ox+x), round(oy+y-zg)
        for u in range(-2, 3):
            for v in range(-17, 1):
                if not (0 <= y+v < h and 0 <= x+u < w and a[y+v, x+u, 3]): continue
                a[y+v, x+u, :3] = 0 if abs(u) == 2 else F[(1, 2, 3)[u+1]]
        for v, r_ in ((-21, 1), (-20, 2), (-19, 2), (-18, 2), (-17, 2)):      # le pommeau
            for u in range(-r_-1, r_+2):
                if 0 <= y+v < h and 0 <= x+u < w and a[y+v, x+u, 3]: a[y+v, x+u, :3] = 0 if abs(u) == r_+1 else F[4 if u > 0 and v < -18 else 3 if u >= 0 else 2]
        if 0 <= y-22 < h: a[y-22, x-1:x+2, :3] = np.where(a[y-22, x-1:x+2, 3:] > 0, 0, a[y-22, x-1:x+2, :3])
    for P in [(p2, p1)[q] for q in bouts]:
        ligne(P, 7, (2, 1, 0)); ligne(P, 14, (4, 2, 1)); reste = 0; q0 = P[0]; poteau(*q0)
        for q in P[1:]:
            reste += math.hypot((q[0]-q0[0]), (q[1]-q0[1])); q0 = q
            if reste >= 25: poteau(*q); reste = 0
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def palier(a, ox, oy, i):
    """le palier de repos : la dalle de la galerie avance"""
    d, m, c, l = BR.MURS['plaines'][1]; _, _, av, s = bord(i); zg = H-i*HR; f = (1, .86, .74)[i]; x0, x1 = sorted((s*DX, s*(DX+PAL)))
    for x in range(round(x0), round(x1)+1):
        cb = -K*math.sqrt(Rg*Rg-x*x); y0, y1 = round(oy+cb-zg)-3, round(oy+av-zg)
        if y1 <= y0+3: continue
        X = ox+x; bout = x in (round(x0), round(x1)); a[y0:y1, X, :3] = np.array(d if bout else c)*f*.9; a[y1-1, X, :3] = np.array(l)*f; a[y1:y1+7, X, :3] = np.array(d if bout else m)*f; a[y1+7, X, :3] = 0
def volee(a, ox, oy, i, T=None, dessous=None):
    """une volée : huit marches de pierre claire, la pierre taillée dessous, coupée en biais ; elle part de la galerie (ou du bord) i, elle arrive sur la galerie d'après"""
    d, m, c, l = [np.array(q, float) for q in (BR.MURS['plaines'][1] if T is None else T)]; J, I = np.mgrid[:40, :400]; N_ = RP.claire('plaines', I+i*13., J+.0, 40, 24) if dessous is None else dessous; s = 1 if i % 2 == 0 else -1; f = (1, .9, .8)[i]; zb = H-(i+1)*HR; nb, lm = 8, 2*DX//8; y0 = oy+couloir(i); h, w = a.shape[:2]
    for k in range(nb):
        z = zb+(k+1)*HR/nb
        for u in range(lm):
            x = ox+(-DX+k*lm+u if s > 0 else DX-1-k*lm-u); yt = round(y0-z); pente = (k*lm+u)/(nb*lm)*HR; bas = round(y0+LA-max(zb, zb+pente-14)); jo = u == 0; fin = (k == nb-1 and u == lm-1)
            def t(y, col):
                if 0 <= y < h: a[y, x, :3] = np.clip(col, 0, 255)
            t(yt-1, d*0)
            for y in range(yt, yt+LA): t(y, (d if jo else m if y < yt+2 else c)*f)
            t(yt+LA-1, (d if jo else l)*f)
            for y in range(yt+LA, max(bas, yt+LA+3)): t(y, m*f*.95 if y < yt+LA+5 else N_[int(z+y-y0) % 40, x-ox+200]*f*(.62 if y < yt+LA+7 else .74))
            t(max(bas, yt+LA+3), d*0)
            if fin or (k == 0 and jo):
                for y in range(yt-1, max(bas, yt+LA+3)+1): t(y, d*0)
def escaliers(im, ox, oy):
    """l'escalier du fond : un aller-retour, une volée par anneau ; chacune part du palier où la précédente arrive, et descend devant elle"""
    for i in range(n):
        a = np.array(im)
        if i+1 < n: palier(a, ox, oy, i+1)
        if i and i+1 < n: a = np.array(garde_corps(Image.fromarray(a), ox, oy, i+1, (0,)))      # celle-ci descend devant la galerie : le garde-corps passe derrière elle
        volee(a, ox, oy, i); q = Image.fromarray(a)
        if i+1 < n: q = garde_corps(q, ox, oy, i+1, (1,) if i else (0, 1))
        im.paste(q)
def geolier(x, y, p=3):
    """la tour du geôlier : la tour de la muraille, ses deux liserés d'or, un étage de bois et son toit vert"""
    if p == 2:      # palier 2 : un fût de brique, l'étage de bois plus large que lui ; ni couronne, ni or
        r, h, r2 = 36, 136, 40; L = tour_(x, y, r, h, cordons=(70,), couronne=0, dore=False)+[tour(x, y, h-4, h+3, ((h-4, r2+2), (h+3, r2+2)), FONCE, 'uni', g=groupe(), dt=1, k_=K), tour(x, y, h+3, h+42, ((h+3, r2), (h+42, r2)), CREPI, 'uni', g=groupe(), dt=0, k_=K)]+[dict(q, m=FER) if q['m'] is OR else q for q in cone(x, y, r2, h+42, 80)]
        def peint(im, ox, oy):
            colombage(im, ox, oy, x, y, r2, h+5, h+42, postes=(-76, -52, -17, 17, 52, 76)); [RP.sur_rond(im, ox, oy, x, y, r2, t, h+12, fenetre_bois(13, 17)) for t in (-34, 0, 34)]
            for z in (34, 96): RP.sur_rond(im, ox, oy, x, y, r, 0, z, RP.fente())
        return L, peint
    r, h, r2 = 42, 188, 33; L = tour_(x, y, r, h, cordons=(92,), couronne=14, larg=11)+[tour(x, y, h, h+40, ((h, r2), (h+40, r2)), CREPI, 'uni', g=groupe(), dt=0, k_=K)]+cone(x, y, r2, h+40, 88)[:-1]
    def peint(im, ox, oy):
        colombage(im, ox, oy, x, y, r2, h+3, h+40, postes=(-72, -23, 23, 72)); RP.sur_rond(im, ox, oy, x, y, r2, 0, h+10, fenetre_bois(13, 17)); drapeau(im, ox, oy, x-1, y, h+40+88+4)
        for z in (42, 126): RP.sur_rond(im, ox, oy, x, y, r, 0, z, RP.fente())
    return L, peint
def chatelet(y0, y1, w=72, hp=120, p=3):
    """le corps de garde : la porte de la muraille et sa herse, une clé sur la pancarte"""
    L = bloc(-w, w, y0, y1, hp, pied=20, dep=0)
    for q in (-1, 1): L += RP.contrefort(q*(w-7.5), y1, hp-28, S_, C_, l=15, e=6)+pose_tampon(RP.fente(), q*(w/2), hp-41, y1, 2)
    L += pose_tampon(RP.arche(64 if p == 3 else 56, 58 if p == 3 else 52, herse='haute' if p == 3 else None), 0, 0, y1, 5)
    return L, lambda im, ox, oy: CM.accroche(im, ox, round(oy+y1-(72 if p == 3 else 65)), 'cle')
def devant_(im, L, W, HT, bas, ox, oy, large):
    """les créneaux ou les pointes de devant, remis par-dessus la margelle : rien ne les coupe (R, 30/12)"""
    g, gx, gy = RP.rends(L, W, HT, bas=bas); q = np.array(g); Y, X = np.mgrid[:g.height, :g.width]; q[(q[..., 3] < 255) | (np.hypot(X-gx+.5, (Y-gy+.5+H)/K) > large)] = 0; im.alpha_composite(Image.fromarray(q), (ox-gx, oy-gy))
def etendards(im, ox, oy, r, z, h=40):
    """les deux étendards, qui suivent la courbe du mur (R, 30/12) ; z : leur bas"""
    q = np.asarray(FO.etendard('plaines', h)); c = q.shape[1]//2
    for s in (-1, 1):      # il garde sa largeur, sa pente est celle du mur à cet endroit (un pixel pour deux) ; les marches partent du milieu : chaque œil reste entier
        x, y = round(ox+s*r*math.sin(math.radians(38))), round(oy+K*r*math.cos(math.radians(38))-z)
        p = np.zeros((q.shape[0]+20, q.shape[1]+2, 4), np.uint8)
        for i in range(q.shape[1]): d = i-c; j = 10-s*(1 if d > 0 else -1)*(abs(d)//2); p[j:j+q.shape[0], i+1] = q[:, i]
        m = (p[..., 3] == 255) & (p[..., :3].sum(-1) > 0); v = np.pad(m, 1); p[(v[:-2, 1:-1] | v[2:, 1:-1] | v[1:-1, :-2] | v[1:-1, 2:]) & (p[..., 3] < 255)] = (0, 0, 0, 255); im.alpha_composite(img(p), (x-c-1, y-q.shape[0]-10))      # le trait noir, refermé partout
def cachot3(): return cachot_(3)
def cachot_(p):
    """les paliers 2 et 3 : la même fosse de brique ; p : le palier"""
    regle(p); W, HT, bas = 2*Re+320, 560, 200; c = dict(k_=K); xb = Re+126; yb = 50
    L = [tour(0, 0, 0, 20, ((0, Re+4), (20, Re+4)), C_, 'briques', h=10, r=Re+4, g=groupe(), dt=1, **c), tour(0, 0, 20, H, ((20, Re), (H, Re)), S_, 'briques', r=Re, g=groupe(), dt=1, sous=H-8, **c), tour(0, 0, H-8, H, ((H-8, Re+4), (H, Re+4)), C_, 'briques', h=8, r=Re+4, g=groupe(), dt=1, **c)]; avant = []; nm = 52 if p == 3 else 44
    for i in range(nm):
        t = 360*(i+.5)/nm
        if 66 < t < 114 or t < 21 or t > 340 or 168 < t < 192: continue      # le corps de garde, le bastion, la tour
        u, v = Re*math.cos(math.radians(t)), K*Re*math.sin(math.radians(t)); q = pave(u-6.5, u+6.5, v-2.6, v+2.6, H, H+10, C_, 'merlon', g=groupe(), dt=1); L.append(q); v > 0 and avant.append(q)
    L += bloc(R+14, xb, -68, yb, H, pied=20, merlons=((Re-9, xb-1),), dep=0)+[pave(a, a+18, -68, -62, H, H+10, C_, 'merlon', g=groupe(), dt=1) for a in (Re+4, Re+34, Re+64)]+[pave(xb-13, xb-1, v, v+12, H, H+10, C_, 'merlon', g=groupe(), dt=1) for v in (-68, -40, -12, 16)]; T, p1 = geolier(-(Re+30 if p == 3 else Re+26), 8, p); im, ox, oy = RP.rends(L+T, W, HT, bas=bas, peint=[p1]); im = ombre_propre(im); A = np.array(im); lum = A[..., :3].astype(int).sum(-1); s_ = (lum > 560) & (np.roll(lum, 1, 1) < 470) & (np.roll(lum, -1, 1) < 470); s_[:oy-30] = 0; s_[:, :ox-Re+8] = 0; s_[:, ox+Re-8:] = 0; A[s_] = np.roll(A, 1, 1)[s_]; im = Image.fromarray(A)      # un éclat de pierre tout seul au milieu de la brique
    etendards(im, ox, oy, Re, H-55)
    P, px, py = fosse(); im.alpha_composite(P, (ox-px, oy-py))
    A = np.array(im); Y, X = np.mgrid[:im.height, :im.width]; x = X-ox+.5; y = (Y-oy+.5+H)/K; r = np.hypot(x, y); t = np.degrees(np.arctan2(y, x)); d, mo, cl, l = [np.array(q) for q in BR.MURS['plaines'][1]]; m = (r >= R) & (r < R+9); A[m, :3] = np.where(((t % 6) < .45)[..., None], d, np.where((np.floor(t/6) % 3 == 0)[..., None], mo*.4+cl*.6, cl))[m]; m = (r >= R) & (r < R+2) & (y > 0) | (r >= R+7) & (r < R+9) & (y < 0); A[m, :3] = l; m = (np.abs(r-R-9.4) < .8) | (np.abs(r-R+.2) < 1); A[m, :3] = 0; im.paste(Image.fromarray(A.astype(np.uint8))); devant_(im, avant, W, HT, bas, ox, oy, R+14)      # la margelle
    g, gx, gy = GR.grue(0, -1, 'cage', 28, 106, .8, None if p == 3 else rgb(CHENE)); im.alpha_composite(g, (ox+Re+36-gx, oy+18-H-gy))
    C, p2 = chatelet(K*Re+16, round(K*Re)+(52 if p == 3 else 48), *((72, 120) if p == 3 else (62, 106)), p); g, gx, gy = RP.rends(C, W, HT, bas=bas, peint=[p2]); im.alpha_composite(ombre_propre(g), (ox-gx, oy-gy))
    if p == 3: im.paste(im.crop((ox+174, oy+18, ox+175, oy+29)), (ox+175, oy+18))
    return im, ox, oy      # un éclat perdu dans la brique, à droite
def cellule_bois():
    """une cellule du palier de bois : le cadre de `baie`, l'ombre et la paillasse, des barreaux de bois ronds"""
    c, w, h = 5, 24, 40; a = baie(w, h, 'porte', c).astype(int); Y, X = np.mgrid[:h, :w]; f, _ = VO.bois(Y*1., X*1., 6, 8); q = rgb(FONCE)[np.clip(1+f, 0, 2)]*np.where(np.hypot(X-w/2, (Y-h*.55)*.8) < 9, .75, .5)[..., None]; p = Y > h-9; q[p] = np.where(((X*2+Y*3) % 7 < 2)[..., None], (120, 88, 34), (164, 124, 54))[p]; q[h-9] = 0; q[:4] *= .5; C, F_ = rgb(CHENE), rgb(FONCE)
    for x in (4, 12, 20): q[:, max(0, x-2):x+3] = 0; q[:, x-1] = C[2]; q[:, x] = C[3]; q[:, x+1] = C[4]
    for y in (9, 27): q[y-3:y+4] = 0; q[y-2:y+3] = F_[2]; q[y-2] = F_[4]; q[y+2] = F_[1]
    a[c:c+h, c:c+w, :3] = q; return np.clip(a, 0, 255).astype(np.uint8)
def fosse_bois():
    """le dedans du palier de bois : une paroi de planches, ses poteaux, deux cellules visibles sur huit (R, 29/12 : jamais une cellule de profil), la terre de l'île au fond, un escalier de planches"""
    zf = H-HR; ox, oy = R+3, round(K*R)+H+3; h, w = oy+round(K*R)-H+4, 2*R+6; Yp, Xp = np.mgrid[:h, :w]; X = Xp-ox+.5; S = Yp-oy+.5; trou = np.hypot(X, (S+H)/K) < R; zw = -K*np.sqrt(np.maximum(0, R*R-X*X))-S; mur_ = (zw <= H) & (zw >= zf) & (np.abs(X) < R); v = zw-zf; u = np.arcsin(np.clip(X/R, -1, 1))*R; C, F_ = rgb(CHENE), rgb(FONCE)
    f, j = VO.bois(v+60., u+500, 3, 9); t = 1+np.minimum(f, 0)+np.where(X > -R*.45, 1, 0)-(v > HR-14); q = np.where(j[..., None], 0, C[np.clip(t, 0, 4)])
    d = np.min([np.abs(u-math.radians(t_)*R) for t_ in (-54, -18, 18, 54)], 0); f2, _ = VO.bois(v+9., u+40, 5); q = np.where((d < 5)[..., None], F_[np.clip(2+np.minimum(f2, 0)+(X > -R*.45), 0, 4)], q); q[(d >= 5) & (d < 6)] = 0
    f3, _ = VO.bois(u+500., v+0, 7)
    for a_, b_ in ((-1, 5), (HR-8, HR+1)): m = (v >= a_) & (v < b_); q[m] = F_[np.clip(2+np.minimum(f3, 0)+(X > -R*.45), 0, 4)][m]; q[(v >= b_) & (v < b_+1) | (v >= a_-1) & (v < a_)] = 0
    T = np.array(SO.matiere('chemin'))[..., :3].astype(int); g = T[(Yp+30) % T.shape[0], (Xp+70) % T.shape[1]]; g = np.where((np.hypot(X-8, (S+zf+7)/K) > R*.93)[..., None], g*.72, g); a = np.where(mur_[..., None], q, g); b = np.zeros((h, w), bool); b[1:] = mur_[1:] != mur_[:-1]; a[b] = 0
    im = Image.fromarray(np.dstack([np.clip(a, 0, 255), 255*trou]).astype(np.uint8)); ce, lan = cellule_bois(), lanterne(); [creux(im, ox, oy, t, zf+5, ce) for t in (-36, 36)]
    for t in (-18, 18): x = R*math.sin(math.radians(t)); im.alpha_composite(lan, (round(ox+x-lan.width/2), round(oy-K*math.sqrt(R*R-x*x)-zf-24-lan.height)))
    J, I = np.mgrid[:40, :400]; f, j = VO.bois(J+60., I+.0, 9, 7); a = np.array(im).astype(int); volee(a, ox, oy, 0, C[[0, 2, 3, 4]], np.where(j[..., None], 0, C[np.clip(2+f, 0, 4)])); a[~trou] = 0; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), ox, oy
def cachot1():
    """palier 1, le bois : une enceinte ronde de gros troncs et ses huit cellules, sous un chemin de planches ; le poste de guet et la porte barrée du trésor de bois. Pas de grue : tout est au ras du sol, on entre par la porte"""
    regle(1); W, HT, bas = 2*Re+280, 500, 170; rd = random.Random(2); avant = []; T_ = [22.4]+[29.1+k*150.9/26 for k in range(27)]      # de chaque côté de la porte, pareil : le premier tronc entier commence où finit la poutre (R, 30/12)
    L = [tour(0, 0, 0, H, ((0, Re-3), (H, Re-3)), FONCE, 'uni', g=groupe(), k_=K)]
    for t in [90-o for o in T_]+[90+o for o in T_[:-1]]:
        q = tronc(Re*math.cos(math.radians(t)), K*Re*math.sin(math.radians(t)), 0, H+13+rd.choice((-3, 0, 0, 2)), 7.6, dt=rd.choice((0, 1, 1))); L.append(q); math.sin(math.radians(t)) > .14 and avant.append(q)
    L += [tour(0, 0, z, z+5, ((z, Re+8.6), (z+5, Re+8.6)), CORDE_, 'osier', g=groupe(), k_=K*1.05, dt=1) for z in (18, 48)]
    xg, y, Da, za = -(Re+40), 6, 66, 100; x0, x1 = xg-46, xg+46; L += pans(x0, x1, y-Da, y, 0, za)+pose_tampon(baie(26, 40), xg, 0, y+2, 3)+[pave(x0-8, x1+8, y-Da-6, y+11, za, za+6, CHENE, 'bois', long=60, g=groupe(), dt=1)]
    L += palis(x0-7, x1+7, y+7, za+6, za+27, 5, liens=(.5,))+palis(x0-7, x1+7, y-Da-4, za+6, za+27, 5, liens=())+[tronc(q, y+7-k*9.5, za+6, za+27+(k % 2)*2, 5, dt=k % 2) for q in (x0-6, x1+6) for k in range(1, 8)]
    a, b, y2 = x0+8, x1-8, y-9; L += pans(a, b, y2-Da+16, y2, za+6, za+62); F_, aretes = fleche(a, b, y2-Da+16, y2, za+62, 2., 9); L += F_+[t for q in (-20, 20) for t in pose_tampon(fenetre_bois(), xg+q, za+33, y2, 2.4)]
    im, ox, oy = RP.rends(L, W, HT, bas=bas, peint=[aretes]); im = ombre_propre(im)
    A = np.array(im); Y, X = np.mgrid[:im.height, :im.width]; xx = X-ox+.5; r = np.hypot(xx, (Y-oy+.5+H)/K); an = np.degrees(np.arctan2((Y-oy+.5+H)/K, xx)); m = (r >= R-1) & (r < R+13); C = rgb(CHENE); f, _ = VO.bois(r*1.4, an*2.2+400, 4); A[m, :3] = C[np.clip(np.where((an % 4) < .45, 0, 3+np.minimum(f, 0)-(np.floor(an/4) % 4 == 0)), 0, 4)][m]; A[(np.abs(r-R-13.4) < .8) & (Y-oy+H < K*R*.9), :3] = 0      # le chemin de planches
    im.paste(Image.fromarray(A)); P, px, py = fosse_bois(); im.alpha_composite(P, (ox-px, oy-py)); A = np.array(im); m = (r >= R-1) & (r < R+2.4); A[m, :3] = rgb(FONCE)[np.where(r > R, 4, 3)][m]; A[(np.abs(r-R-2.8) < .7) | (np.abs(r-R+1.4) < .8), :3] = 0; im.paste(Image.fromarray(A))
    devant_(im, avant, W, HT, bas, ox, oy, R+16); etendards(im, ox, oy, Re+9, H-54, 44)
    m, hg, y0, y1 = 44, 98, K*Re-4, round(K*Re)+30; Q_ = pans(-m, m, y0, y1, 0, hg)+[tronc(s*m, y1-1, 0, hg+6, 8, FONCE, 0) for s in (-1, 1)]+[rondin(-m-17, m+17, y1+1, hg+4, 7, CHENE, 'bois', g=groupe(), dt=1), pave(-m+12, m-12, y1, y1+8, 0, 5, CHENE, 'bois', long=44, g=groupe(), dt=1)]+pose_tampon(baie(50, 50), 0, 5, y1+2, 4)
    g, gx, gy = RP.rends(Q_, W, HT, bas=bas, peint=[lambda i, a, b: CM.accroche(i, round(a), round(b+y1-59), 'cle')]); im.alpha_composite(ombre_propre(g), (ox-gx, oy-gy)); return im, ox, oy
