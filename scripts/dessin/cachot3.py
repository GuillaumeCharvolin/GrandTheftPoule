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
    """une pièce peinte sur la paroi du fond, à t degrés du milieu : elle se resserre et suit la courbe ; z : son bas"""
    q = np.asarray(q); w = q.shape[1]; a = math.radians(t); f = lambda u: R*math.sin(a+u/R); m = max(6, round(f(w/2)-f(-w/2))); m += (m-w) % 2; g = round(ox+(f(w/2)+f(-w/2))/2-m/2)
    for i in range(m):
        x = g+i-ox+.5; y1 = round(oy-K*math.sqrt(max(0, R*R-x*x))-z); c = q[:, i if i < m/2-1 else w-m+i if i >= m/2+1 else w//2-m//2+i]; im.alpha_composite(Image.fromarray(c[:, None].astype(np.uint8)), (g+i, y1-q.shape[0]))
    return g, m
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
    ce = BR.cerne(RP.arche(28, 42, 'cellule', 'basse', ep=6, dec=7, rails=(34, 15))); cn = BR.cerne(RP.arche(28, 42, 'cellule', None, ep=6)); lan = FA_lanterne()
    for i in range(n-1, -1, -1):
        zb = H-(i+1)*HR; fond, im = im, Image.new('RGBA', (w, h+HR), (0, 0, 0, 0))
        for t in (-36, 36): creux(im, ox, oy, t, zb+5, ce)
        for t in (-72, 72):      # vues de côté : deux barreaux y suffisent
            g0, m_ = creux(im, ox, oy, t, zb+5, cn); dr = im.load()
            for x in (g0+m_//2-2, g0+m_//2+1):
                y1 = round(oy-K*math.sqrt(max(0, R*R-(x-ox+.5)**2))-zb-6)
                for y in range(y1-36, y1): dr[x, y] = (92, 106, 130, 255)
        for t in (-18, 18): x = R*math.sin(math.radians(t)); im.alpha_composite(lan, (round(ox+x-lan.width/2), round(oy-K*math.sqrt(R*R-x*x)-zb-24-lan.height)))
        k = np.array(im)[:h]; k[~((Q == 1) & (et == i)) | b] = 0; fond.alpha_composite(Image.fromarray(k)); im = fond      # la galerie d'au-dessus cache le haut des cellules
    return im, ox, oy
def FA_lanterne(): i, _, _ = RP.rends(M.lanterne(0, 0, 20), 60, 60, bas=20); a = np.array(i); a[a[..., 3] < 255] = 0; i = Image.fromarray(a); return i.crop(i.getbbox())
def garde_corps(im, ox, oy):
    """les garde-corps de fer des galeries : une lisse, une traverse, un poteau tous les 9 degrés ; partout la même épaisseur (R, 29/12 : « plein de problème d'épaisseur des barrières »)"""
    a = np.array(im); h, w = a.shape[:2]; F = rgb(FER)
    for i in range(1, n):
        zg = H-i*HR; M_ = np.zeros((h, w), int); y = lambda x: round(oy-K*math.sqrt(max(0, Rg*Rg-(x+.5)**2))-zg)
        def lisse(z, t):
            for s in (-1, 1):
                av = None
                for x in range(43, Rg-2):
                    X_ = x if s > 0 else -x-1; y0 = y(X_)-z; ys = range(min(y0, av if av is not None else y0), max(y0, (av if av is not None else y0))+1)
                    for q in ys: M_[q, ox+X_] = t[1]; 
                    M_[min(ys)-1, ox+X_] = t[0]; av = y0-1 if av is not None and y0-1 >= av else y0
        lisse(6, (3, 2)); lisse(13, (5, 4))
        for s in (-1, 1):
            for t in list(range(18, 66, 8)): X_ = round(s*Rg*math.sin(math.radians(t))); y0 = y(X_); M_[y0-15:y0, ox+X_] = 3; M_[y0-15:y0, ox+X_+1] = 5
        m = M_ > 0; p = np.pad(m, 1); o = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m & (a[..., 3] > 0); a[o, :3] = 0; m &= a[..., 3] > 0; a[m, :3] = F[np.clip(M_-1, 0, 4)][m]
    return Image.fromarray(a)
def escaliers(im, ox, oy):
    """un escalier par anneau, contre la paroi, un coup à droite un coup à gauche, comme celui du rempart le long du mur (`fort.longe`) : la brique dessous, des marches de pierre claire"""
    a = np.array(im); d, m, c, l = BR.MURS['plaines'][1]; N_ = RP.nappe('plaines'); la, prof = 10, 14; h, w = a.shape[:2]; o = np.zeros((h, w, 4), int)
    for i in range(n-1, -1, -1):
        zb = H-(i+1)*HR; y0 = -K*R-1+(10 if i else 0); s = 1 if i % 2 == 0 else -1; bas = round(oy+y0+prof-zb); q = np.zeros((h+90, w, 4), int); f = (1, .82, .68)[i]
        for k in range(8):
            x = ox+(-40+k*la if s > 0 else 30-k*la); y = bas-round((k+1)*HR/8); g = q[:, x:x+la]; g[y-prof:y] = (*c, 255); g[y-prof:y-prof+3, :, :3] = m; g[y-1, :, :3] = l; g[y:y+5] = (*m, 255); g[y+4, :, :3] = d; g[y-prof:y+5, -1 if s < 0 else 0, :3] = d; g[y+5] = (0, 0, 0, 255); t = N_[200-(bas-y-6):200, 400+x:400+x+la]
            if len(t): g[y+6:bas, :, :3] = t; g[y+6:bas, :, 3] = 255; g[y+6:y+9, :, :3] = g[y+6:y+9, :, :3]*.7
        q[..., :3] = q[..., :3]*f; q = BR.cerne(q)[:h+90]; q = np.array(q); H2, W2 = q.shape[:2]; dy, dx = (H2-h-90)//2, (W2-w)//2; q = q[dy:dy+h, dx:dx+w]; z = q[..., 3] > 0; o[z] = q[z]
    z = (o[..., 3] > 0) & (a[..., 3] > 0); a[z] = o[z]; return Image.fromarray(a)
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
    W, HT, bas = 2*Re+320, 560, 200; c = dict(k_=K); xb = Re+116; yb = 40
    L = [tour(0, 0, 0, 20, ((0, Re+4), (20, Re+4)), C_, 'briques', h=10, r=Re+4, g=groupe(), dt=1, **c), tour(0, 0, 20, H, ((20, Re), (H, Re)), S_, 'briques', r=Re, g=groupe(), dt=1, sous=H-8, **c), tour(0, 0, H-8, H, ((H-8, Re+4), (H, Re+4)), C_, 'briques', h=8, r=Re+4, g=groupe(), dt=1, **c)]; nm = 52
    for i in range(nm):
        t = 360*(i+.5)/nm
        if 66 < t < 114 or t < 21 or t > 340 or 168 < t < 192: continue      # le corps de garde, le bastion, la tour
        u, v = Re*math.cos(math.radians(t)), K*Re*math.sin(math.radians(t)); L.append(pave(u-6.5, u+6.5, v-2.6, v+2.6, H, H+10, C_, 'merlon', g=groupe(), dt=1))
    L += bloc(R+14, xb, -46, yb, H, pied=20, merlons=((Re+6, xb),)); T, p1 = geolier(-(Re+30), 8); im, ox, oy = RP.rends(L+T, W, HT, bas=bas, peint=[p1]); im = ombre_propre(im); A = np.array(im); lum = A[..., :3].astype(int).sum(-1); s_ = (lum > 560) & (np.roll(lum, 1, 1) < 470) & (np.roll(lum, -1, 1) < 470); s_[:oy-30] = 0; s_[:, :ox-Re+8] = 0; s_[:, ox+Re-8:] = 0; A[s_] = np.roll(A, 1, 1)[s_]; im = Image.fromarray(A)      # un éclat de pierre tout seul au milieu de la brique
    b = img(FO.etendard('plaines', 40)); [im.alpha_composite(b, (round(ox+s*132-b.width/2), round(oy+K*math.sqrt(Re**2-132**2)-H+15))) for s in (-1, 1)]
    P, px, py = fosse(); im.alpha_composite(P, (ox-px, oy-py)); F0 = escaliers(P, px, py); im.alpha_composite(F0, (ox-px, oy-py))
    G = garde_corps(P.copy(), px, py); a, b_ = np.array(G), np.array(P); a[(a == b_).all(-1)] = 0; im.alpha_composite(Image.fromarray(a), (ox-px, oy-py))
    A = np.array(im); Y, X = np.mgrid[:im.height, :im.width]; x = X-ox+.5; y = (Y-oy+.5+H)/K; r = np.hypot(x, y); t = np.degrees(np.arctan2(y, x)); d, mo, cl, l = [np.array(q) for q in BR.MURS['plaines'][1]]; m = (r >= R) & (r < R+9); A[m, :3] = np.where(((t % 6) < .45)[..., None], d, np.where((np.floor(t/6) % 3 == 0)[..., None], mo*.4+cl*.6, cl))[m]; m = (r >= R) & (r < R+2) & (y > 0) | (r >= R+7) & (r < R+9) & (y < 0); A[m, :3] = l; m = (np.abs(r-R-9.4) < .8) | (np.abs(r-R+.2) < 1); A[m, :3] = 0; im.paste(Image.fromarray(A.astype(np.uint8)))      # la margelle
    g, gx, gy = GR.grue(0, -1, 'cage', 32); im.alpha_composite(g, (ox+Re+36-gx, oy+4-H-gy))
    C, p2 = chatelet(K*Re+10, round(K*Re)+52); g, gx, gy = RP.rends(C, W, HT, bas=bas, peint=[p2]); im.alpha_composite(ombre_propre(g), (ox-gx, oy-gy)); im.paste(im.crop((ox+174, oy+18, ox+175, oy+29)), (ox+175, oy+18)); return im, ox, oy      # un éclat perdu dans la brique, à droite
