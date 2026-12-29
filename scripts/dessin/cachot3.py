"""Le cachot, palier 3, refait après la revue 20 (R, 29/12) : la même fosse et ses trois anneaux de huit cellules, mais avec ce qui existe déjà. La brique, la pierre et les merlons de la muraille (`rempart.py`), son arc, sa herse et ses planches, la tour et la pancarte du trésor, et la grue de la carrière (`grue.py`), une cage au bout de sa corde.
Repère : (0, 0) = le milieu de la fosse, au sol ; à l'écran, y = Y - Z. python3 cachot.py 3 [png]"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tresor import *
import cachot as CA, grue as GR
K, R, e, n, HR, H, GAL = .62, 180, 30, 3, CA.HR, CA.H, 18
Re = R+e; Rg = R-GAL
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
    a = np.array(im).astype(int); h, w = a.shape[:2]; F = rgb(FER); zg = H-i*HR; p1, p2, av, s = bord(i); Yp, Xp = np.mgrid[:h, :w]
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
def volee(a, ox, oy, i):
    """une volée : huit marches de pierre claire, la pierre taillée dessous, coupée en biais ; elle part de la galerie (ou du bord) i, elle arrive sur la galerie d'après"""
    d, m, c, l = [np.array(q, float) for q in BR.MURS['plaines'][1]]; J, I = np.mgrid[:40, :400]; N_ = RP.claire('plaines', I+i*13., J+.0, 40, 24); s = 1 if i % 2 == 0 else -1; f = (1, .9, .8)[i]; zb = H-(i+1)*HR; nb, lm = 8, 2*DX//8; y0 = oy+couloir(i); h, w = a.shape[:2]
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
def geolier(x, y):
    """la tour du geôlier : la tour de la muraille, ses deux liserés d'or, un étage de bois et son toit vert"""
    r, h, r2 = 42, 188, 33; L = tour_(x, y, r, h, cordons=(92,), couronne=14, larg=11)+[tour(x, y, h, h+40, ((h, r2), (h+40, r2)), CREPI, 'uni', g=groupe(), dt=0, k_=K)]+cone(x, y, r2, h+40, 88)[:-1]
    def peint(im, ox, oy):
        colombage(im, ox, oy, x, y, r2, h+3, h+40, postes=(-72, -23, 23, 72)); RP.sur_rond(im, ox, oy, x, y, r2, 0, h+10, fenetre_bois(13, 17)); drapeau(im, ox, oy, x-1, y, h+40+88+4)
        for z in (42, 126): RP.sur_rond(im, ox, oy, x, y, r, 0, z, RP.fente())
    return L, peint
def chatelet(y0, y1, w=72, hp=120):
    """le corps de garde : la porte de la muraille et sa herse, une clé sur la pancarte"""
    L = bloc(-w, w, y0, y1, hp, pied=20, dep=0)
    for q in (-1, 1): L += RP.contrefort(q*(w-7.5), y1, hp-28, S_, C_, l=15, e=6)+pose_tampon(RP.fente(), q*36, 79, y1, 2)
    L += pose_tampon(RP.arche(64, 58, herse='haute'), 0, 0, y1, 5)
    return L, lambda im, ox, oy: CM.accroche(im, ox, round(oy+y1-72), 'cle')
def cachot3():
    W, HT, bas = 2*Re+320, 560, 200; c = dict(k_=K); xb = Re+126; yb = 50
    L = [tour(0, 0, 0, 20, ((0, Re+4), (20, Re+4)), C_, 'briques', h=10, r=Re+4, g=groupe(), dt=1, **c), tour(0, 0, 20, H, ((20, Re), (H, Re)), S_, 'briques', r=Re, g=groupe(), dt=1, sous=H-8, **c), tour(0, 0, H-8, H, ((H-8, Re+4), (H, Re+4)), C_, 'briques', h=8, r=Re+4, g=groupe(), dt=1, **c)]; nm = 52
    for i in range(nm):
        t = 360*(i+.5)/nm
        if 66 < t < 114 or t < 21 or t > 340 or 168 < t < 192: continue      # le corps de garde, le bastion, la tour
        u, v = Re*math.cos(math.radians(t)), K*Re*math.sin(math.radians(t)); L.append(pave(u-6.5, u+6.5, v-2.6, v+2.6, H, H+10, C_, 'merlon', g=groupe(), dt=1))
    L += bloc(R+14, xb, -68, yb, H, pied=20, merlons=((Re-9, xb-1),), dep=0)+[pave(a, a+18, -68, -62, H, H+10, C_, 'merlon', g=groupe(), dt=1) for a in (Re+4, Re+34, Re+64)]+[pave(xb-13, xb-1, v, v+12, H, H+10, C_, 'merlon', g=groupe(), dt=1) for v in (-68, -40, -12, 16)]; T, p1 = geolier(-(Re+30), 8); im, ox, oy = RP.rends(L+T, W, HT, bas=bas, peint=[p1]); im = ombre_propre(im); A = np.array(im); lum = A[..., :3].astype(int).sum(-1); s_ = (lum > 560) & (np.roll(lum, 1, 1) < 470) & (np.roll(lum, -1, 1) < 470); s_[:oy-30] = 0; s_[:, :ox-Re+8] = 0; s_[:, ox+Re-8:] = 0; A[s_] = np.roll(A, 1, 1)[s_]; im = Image.fromarray(A)      # un éclat de pierre tout seul au milieu de la brique
    b = img(FO.etendard('plaines', 40)); [im.alpha_composite(b, (round(ox+s*132-b.width/2), round(oy+K*math.sqrt(Re**2-132**2)-H+15))) for s in (-1, 1)]
    P, px, py = fosse(); im.alpha_composite(P, (ox-px, oy-py))
    A = np.array(im); Y, X = np.mgrid[:im.height, :im.width]; x = X-ox+.5; y = (Y-oy+.5+H)/K; r = np.hypot(x, y); t = np.degrees(np.arctan2(y, x)); d, mo, cl, l = [np.array(q) for q in BR.MURS['plaines'][1]]; m = (r >= R) & (r < R+9); A[m, :3] = np.where(((t % 6) < .45)[..., None], d, np.where((np.floor(t/6) % 3 == 0)[..., None], mo*.4+cl*.6, cl))[m]; m = (r >= R) & (r < R+2) & (y > 0) | (r >= R+7) & (r < R+9) & (y < 0); A[m, :3] = l; m = (np.abs(r-R-9.4) < .8) | (np.abs(r-R+.2) < 1); A[m, :3] = 0; im.paste(Image.fromarray(A.astype(np.uint8)))      # la margelle
    g, gx, gy = GR.grue(0, -1, 'cage', 28, 106, .8); im.alpha_composite(g, (ox+Re+36-gx, oy+18-H-gy))
    C, p2 = chatelet(K*Re+16, round(K*Re)+52); g, gx, gy = RP.rends(C, W, HT, bas=bas, peint=[p2]); im.alpha_composite(ombre_propre(g), (ox-gx, oy-gy)); im.paste(im.crop((ox+174, oy+18, ox+175, oy+29)), (ox+175, oy+18)); return im, ox, oy      # un éclat perdu dans la brique, à droite
