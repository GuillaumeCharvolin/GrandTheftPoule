"""Le château des plaines : un donjon carré qui domine tout, la grande salle du roi à ses pieds, deux ailes qui s'avancent autour d'une cour d'honneur, une tour ronde au bout de chacune (R : « une vraie place fort », « une vraie cours du Roi », « plus de place prise », « cassez les structures en plusieurs morceau », « un petit drapeau par la, une enseinge avec une poule par ici »).
Ses matières sont celles de l'enceinte : la brique de terre et la pierre crème, les tuiles vertes de ce qui est au roi ; les étages des ailes, où l'on dort, sont en torchis et pans de bois, comme les maisons.
Repère : x = 0 au milieu, y = 0 au bord avant des ailes ; tout s'étend derrière (y < 0). python3 chateau.py <png>"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facades import *
import village as VI, fort as FO, briques as BR, copies_mur as CM
from arbres import N
SOMBRE, CREME = BR.cinq('plaines'); TUILE = CV.VERNIES['toit']; LUEUR = gam('6a2c10 a84c18 e88424 f8b84c ffeeb0'); T_, A_ = PAYS['plaines']['tissu'], PAYS['plaines']['accent']
P = dict(h=7, l=19)      # la brique de l'enceinte
def mur(x0, x1, y0, y1, z0, z1, g=None, **k): return pave(x0, x1, y0, y1, z0, z1, SOMBRE, 'maconne', g=g or groupe(), **{'dt': 1, 'graine': 4+int(abs(x0)) % 5, **P, **k})
def bandeau(x0, x1, y, z, h=5, s=3, y0=None): return pave(x0-s, x1+s, (y0 if y0 is not None else y-3), y+s, z, z+h, CREME, 'maconne', h=h+1, l=23, g=groupe(), dt=1)
def chaine(x0, x1, y, z0, z1, s=2):
    """les pierres d'angle : une longue, une courte, jamais coupées en haut"""
    n = max(1, round((z1-z0)/9)); h = (z1-z0)/n; return [pave(*((x0-s+.5, x0+(13, 8)[k % 2]) if g else (x1-(13, 8)[k % 2], x1+s-.5)), y-3, y+s, z0+h*k, z0+h*k+h, CREME, 'uni', g=groupe(), dt=1+(k % 2 == 0)) for g in (1, 0) for k in range(n)]
# ─── les ouvertures peintes ───
def arc_(w, h):
    """le contour d'une baie en arc brisé : pour chaque rang, sa demi-largeur"""
    r = w*.82; return [w/2 if y >= r*.86 else max(0, w/2-(r-np.sqrt(max(0, r*r-(r*.86-y)**2)))) for y in range(h)]
@functools.lru_cache(None)
def verriere(w=15, h=44, cadre=5):
    """une haute fenêtre en arc brisé, éclairée du dedans : le cœur crème, le bord orange, des plombs noirs en croix ; ses claveaux crème, son appui"""
    W, H = w+2*cadre, h+cadre+5; a = np.zeros((H, W, 4), int); Y, X = np.mgrid[:H, :W]; c = (W-1)/2; D = np.abs(X-c); f = lambda e: np.array([0.]*(cadre-e)+arc_(w+2*e, h+e)+[0.]*(H-h-cadre))[:H, None]
    C = np.array([q[:3] for q in CREME]); V = np.array([q[:3] for q in LUEUR]); fuori = (D < f(cadre)) & (f(cadre) > 0); K = (D < f(1)) & (f(1) > 0); v = (D < f(0)) & (f(0) > 0)
    k = np.where(X > c, 3, 2); r = (Y//8 + (X > c)) % 2; k = np.where((Y % 8 == 7), 1, k+(r & (X > c))); a[fuori, :3] = C[np.clip(k, 0, 4)][fuori]; e = fuori & ~(np.roll(fuori, 1, 0)); a[e, :3] = C[4]; a[K, :3] = 0
    d = np.minimum(f(0)-D, h+cadre-Y); ton = np.clip(np.floor(d/1.35).astype(int)+(Y > h*.45), 0, 4); a[v, :3] = V[ton][v]; plomb = v & ((np.abs(X-c) < 1) | ((Y-cadre) % 11 == 10)); a[plomb, :3] = (58, 30, 14); a[fuori, 3] = 255
    b = Y >= h+cadre; a[b, 3] = 255; a[b, :3] = C[3]; a[(Y == h+cadre), :3] = C[4]; a[b & (X < 4), :3] = C[2]; a[(Y == H-1), :3] = C[1]; return a.astype(np.uint8)
@functools.lru_cache(None)
def portail(w=36, h=44, cadre=8):
    """la grande porte du roi : deux vantaux de chêne sous un arc, leurs pentures de fer et leurs clous, deux heurtoirs d'or ; autour, un rang de claveaux crème"""
    W, H = w+2*cadre, h+cadre; a = np.zeros((H, W, 4), int); Y, X = np.mgrid[:H, :W]; c = (W-1)/2; r = w/2
    d = np.where(Y < cadre+r, np.hypot(X-c, Y-(cadre+r)), np.abs(X-c)); C = np.array([q[:3] for q in CREME]); B = np.array([q[:3] for q in ACAJOU]); F_ = np.array([q[:3] for q in FORGE])
    cad = d < r+cadre; an = np.degrees(np.arctan2(cadre+r-Y, X-c)); k = np.where(Y < cadre+r, np.floor(an/20).astype(int), Y//9+40); j = np.where(Y < cadre+r, (an % 20) < 60/np.maximum(d, 1), Y % 9 == 8); cote = X > c
    t = np.where(cote, 3, 2)+(k % 2 == 0)*np.where(cote, 1, 0); t = np.where(d > r+cadre-1.6, np.where(cote | (Y < cadre), 4, 3), t); t = np.where(j, 1, t); a[cad, :3] = C[np.clip(t, 0, 4)][cad]; cle = cad & (np.abs(X-c) < 5) & (Y < cadre+1); a[cle, :3] = C[4]; a[cle & (np.abs(X-c) >= 4), :3] = C[1]
    n = d < r+1.2; a[n, :3] = 0; p = d < r; u = np.abs(X-c); l = np.floor(u/6).astype(int); t = np.where((u % 6) < 1, 0, np.where((u % 6) > 4.6, 3, 2)); t = np.where((X*5+Y//3*7) % 31 == 0, 1, t); a[p, :3] = B[t][p]; a[p & (np.abs(X-c) < 1), :3] = 0; o = p & (np.roll(p, 3, 0) == 0); a[p & (Y < cadre+5) , :3] = (a[p & (Y < cadre+5), :3]*.6).astype(int)
    for y in (cadre+17, cadre+34):
        z = p & (np.abs(Y-y) < 2) & (u > 3); a[z, :3] = F_[np.where(Y == y-1, 3, np.where(Y == y+1, 1, 2))][z]; z = p & (np.abs(Y-y) == 2) & (u > 3); a[z, :3] = 0
        z = p & (Y == y) & (np.floor(u).astype(int) % 5 == 0) & (u > 3); a[z, :3] = F_[4]
    for s in (-1, 1):
        x = round(c+s*4.5-.5); y = cadre+25
        for i, q in enumerate(('.kk.', 'kffk', 'kc.k', 'kcck', '.kk.')):
            for m, g in enumerate(q):
                if g != '.': a[y+i, x-1+m, :3] = {'k': (0, 0, 0), 'f': A_[4][:3], 'c': A_[2][:3]}[g]
    a[cad, 3] = 255; a[(Y >= cadre+r) & (np.abs(X-c) < W/2), 3] = 255; return a.astype(np.uint8)
def sceau(w=27, h=31):
    """la tête du renard, en or, sur un écu de pierre : au-dessus de la grande porte, entre les deux pans du toit, sans les toucher"""
    G = FO.TETE['plaines'].strip('\n').split('\n'); a = np.zeros((h, w, 4), int); Y, X = np.mgrid[:h, :w]; c = w//2; U = np.abs(X-c); m = Y <= h-1-np.maximum(0, U-1)*.62; e = lambda z: np.pad(z, 1)[:-2, 1:-1] & np.pad(z, 1)[2:, 1:-1] & np.pad(z, 1)[1:-1, :-2] & np.pad(z, 1)[1:-1, 2:] & z
    C = np.array([q[:3] for q in CREME]); V = np.array([q[:3] for q in T_]); a[m] = (0, 0, 0, 255); m1 = e(m); m2 = e(m1); m3 = e(m2); m4 = e(m3); a[m1, :3] = np.where((X > c)[..., None], C[4], C[2])[m1]; a[m2, :3] = C[3]; a[m3, :3] = 0; a[m4, :3] = np.where((X > c)[..., None], V[2], V[1])[m4]; n = len(G[0]); O = A_
    for j, g in enumerate(G):
        for i in range(1-n, n):
            q = g[n-1-abs(i)]
            if q != '.': a[6+j, c+i, :3] = {'D': O[3 if i > 0 else 2], 'I': O[1], 'W': (255, 244, 214), 'E': (20, 10, 6), 'N': (20, 10, 6)}[q][:3]
    return a.astype(np.uint8)
def sans_trait(a):
    """un dessin qui a déjà son contour noir le perd : `rends` en trace un, sinon le trait est double"""
    a = np.array(a); p = np.pad(a[..., 3] > 0, 1); bord = p[1:-1, 1:-1] & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]); noir = (a[..., :3].astype(int).sum(2) < 60)
    if (bord & noir).sum() > .85*bord.sum(): a[bord & noir] = 0
    return a[:, a[..., 3].any(0)] if (a[..., 3].any(0).argmax() == a[..., 3].any(0)[::-1].argmax()) else a
def pose_tampon(a, x, z, y, e=1.6):
    a = sans_trait(a); a = a[a[..., 3].any(1)]; return bandes(a, round(x)-a.shape[1]//2, z, y+max(0, e-1.2), y+e)
def cone(x, y, r, z, h, k=.62):
    """le toit pointu d'une tour ronde : il déborde un peu, son bord de tuiles à l'ombre, sa boule d'or et sa hampe"""
    return [tour(x, y, z, z+h, ((z, r+5), (z+h*.3, (r+5)*.66), (z+h, .6)), TUILE, 'ecaille', g=groupe(), k_=k, r=r+5, dt=0), tour(x, y, z-3, z, ((z-3, r+3), (z, r+5)), FONCE, 'uni', g=groupe(), k_=k, dt=0), tour(x, y, z+h-3, z+h+4, ((z+h-3, 1), (z+h-1, 3), (z+h+2, 3), (z+h+4, .8)), OR, 'uni', g=groupe(), k_=.8, dt=1), pave(x-.5, x+.5, y-.5, y+.5, z+h+3, z+h+17, FER, 'uni', g=groupe(), dt=1)]
def cone_royal(x, y, r, z, h, k=.62, mat=True):
    """le toit pointu des tours du roi (R, 30/12 : « des liserés dorés, peut-être quelques tuiles dorées ») : ses tuiles gardent leur taille jusqu'à la pointe, un rang est doré, un filet d'or court sous le bord ; mat=False : le drapeau remplace la hampe"""
    P = ((z, r+5), (z+h*.3, (r+5)*.66), (z+h, .6)); R = lambda a: float(np.interp(a, *zip(*P))); g = groupe(); c = [z]+[u for u in (z+12, z+20)]+[z+h]; L = []
    for i, (a, b) in enumerate(zip(c, c[1:])): m = sorted({a, b, *(u for u, _ in P if a < u < b)}); L.append(tour(x, y, a, b, tuple((u, R(u)) for u in m), OR if i == 1 else TUILE, 'ecaille', g=g, k_=k, r=r+5, dt=0, fuseau=z, galbe=P))
    L += [tour(x, y, z-3, z, ((z-3, r+3), (z, r+5)), OR, 'uni', g=groupe(), k_=k, dt=0), tour(x, y, z+h-3, z+h+4, ((z+h-3, 1), (z+h-1, 3), (z+h+2, 3), (z+h+4, .8)), OR, 'uni', g=groupe(), k_=.8, dt=1)]
    return L+([pave(x-.5, x+.5, y-.5, y+.5, z+h+3, z+h+17, FER, 'uni', g=groupe(), dt=1)] if mat else [])
ETAGE = 30      # la hauteur de l'étage du guetteur
def ronde(x, y, r, h, toit_=54, k=.62, mat=True, cordon=0):
    """une tour ronde, celle du trésor (validée) : son pied, son fût de brique, un cordon de pierre entre deux filets d'or, l'étage du guetteur en bois, son toit"""
    import rempart as RP
    c = dict(k_=k); z = h-ETAGE+6; h = z+ETAGE; an = lambda u, e, n: [tour(x, y, u, u+n, ((u, r+e), (u+n, r+e)), CREME, 'briques', h=n, r=r+e, g=groupe(), dt=1, **c), RP.lisere(x, y, u-1, r+e+.4, k)]
    L = [tour(x, y, 0, 11, ((0, r+4), (11, r+4)), CREME, 'briques', h=11, l=17, r=r+4, g=groupe(), dt=1, **c), tour(x, y, 11, z, ((11, r), (z, r)), SOMBRE, 'briques', r=r, g=groupe(), dt=1, **c), *an(z-7, 2, 7), tour(x, y, z, h, ((z, r+3), (h, r+3)), CREPI, 'uni', g=groupe(), dt=0, **c)]
    if cordon: L += an(cordon, 2, 7)+[RP.lisere(x, y, cordon+8, r+2.4, k)]
    return L+cone_royal(x, y, r+3, h, toit_, k, mat)
def dorer(L):
    """la bordure de fer d'un toit devient un filet d'or : c'est chez le roi"""
    return [dict(q, m=OR, t='uni') if q['m'] is FER and q['f'] in ('taille', 'rondin') else q for q in L]
def boule(x, y, z): return [tour(x, y, z-3, z+7, ((z-3, 2), (z+1, 4), (z+4, 3), (z+7, .8)), OR, 'uni', g=groupe(), k_=.8, dt=1)]
def rang_d_or(q, k=1):
    """un rang de tuiles dorées dans un toit vert à deux pans, le k-ième depuis la gouttière"""
    v = q['v0']+k*8; return dict(q, p=[*((a, b, c, d+(.5 if b > 0 and c > 0 else 0)) for a, b, c, d in q['p']), (0, -1, 1, v+8), (0, 1, -1, -v)], m=OR)
def sur_rond(im, ox, oy, x, y, r, z, q, k=.62):
    """une pièce peinte sur une tour ronde, au milieu de sa face ou un peu à côté ; z : son bas"""
    X = round(ox+x); Y = round(oy+y+k*r-z); im.alpha_composite(q, (X-q.width//2, Y-q.height))
def colombage(im, ox, oy, x, y, r, z0, z1, k=.62, postes=(-76, -46, -15, 15, 46, 76)):
    """les pans de bois de la galerie d'une tour ronde : des poteaux qui se serrent vers les bords, une lisse en haut et en bas"""
    d = im.load(); W = FONCE
    for u in range(-int(r)+1, int(r)):
        s = k*(r*r-u*u)**.5
        for z, t in ((z0+1, 1), (z0+2, 2), (z0+3, 3), (z1-1, 0), (z1-2, 1), (z1-3, 2)): d[round(ox+x+u), round(oy+y+s-z)] = W[t]
        d[round(ox+x+u), round(oy+y+s-z0-4)] = N; d[round(ox+x+u), round(oy+y+s-z1+4)] = N
    for a in postes:
        u = round(r*math.sin(math.radians(a))); s = k*(r*r-u*u)**.5
        for i, t in ((-2, None), (-1, 1), (0, 2), (1, 3), (2, None)):
            if abs(u+i) > r-1: continue      # rien ne dépasse du trait de la tour (R, 30/12)
            for z in range(z0+4, z1-3): d[round(ox+x+u+i), round(oy+y+s-z)] = N if t is None else W[t]
# ─── les corps du château ───
def vert(a, b, D, h, y, p=1., **k): return usage('roi')(toit)(a, b, D, h, 'plaines', y, p=p, stade=3, **k)[:-1]      # le toit du roi, sa gouttière de fer
def RP_(): import rempart; return rempart
def donjon(y=-235, w=72, D=104, h=286):
    """le donjon : quatre murs de brique, les pierres d'angle et deux cordons crème, une galerie qui avance sur ses corbeaux, quatre échauguettes, un haut toit vert"""
    a, b = -w, w; L = [mur(a, b, y-D, y, 0, h-28)]+chaine(a, b, y, 0, 150)+chaine(a, b, y, 155, h-46)+[pave(a-1.5, b+1.5, y-3, y+2.4, u, u+v, CREME, 'maconne', h=v+1, l=23, g=groupe(), dt=1) for u, v in ((150, 5), (h-46, 4))]+[pave(a-1.5, b+1.5, y-3, y+3, u, u+2, OR, 'uni', g=groupe(), dt=1) for u in (148, 155)]
    e = 8; z = h-28; L += [pave(a-e+1.5+i*12.6, a-e+8.5+i*12.6, y-2, y+e-1, z-9, z, CREME, 'uni', g=groupe(), dt=1) for i in range(int((2*w+2*e)/12.6)+1) if a-e+8.5+i*12.6 <= b+e]+[pave(a, b, y, y+.8, z-9, z, NOIR, 'uni', g=groupe(), dt=-1)]
    L += [mur(a-e, b+e, y-D-e, y+e, z, h-6), pave(a-e-1, b+e+1, y-D-e-1, y+e+1, h-6, h, CREME, 'maconne', h=7, l=23, g=groupe(), dt=1), pave(a-e-1, b+e+1, y-D-e-1, y+e+1, h, h+.2, CREME, 'maconne', h=9, l=17, g=1, dt=-1)]
    m = 8; pas = (2*(w+e)-34)/m; L += [pave(a-e+17+pas*i+2.5, a-e+17+pas*i+pas-3.5, yy, yy+5, h, h+11, CREME, 'uni', g=groupe(), dt=1) for i in range(m) for yy in (y-D-e, y+e-4)]
    L += [taille([(0, 1.5, 1, h+4+1.5*(y-14)), (0, -1.5, 1, h+4-1.5*(y-D+14)), (1.9, 0, 1, h+4+1.9*(w-9)), (-1.9, 0, 1, h+4+1.9*(w-9)), (0, 0, -1, -h)], TUILE, 'ecaille', groupe(), dt=lambda X, Y: np.where((X > 0) & (1.9*(w-9-X) < 1.5*(y-14-Y)), 1, 0), graine=6)]
    haut = h+4+1.5*(D/2-14); f = w-9-(haut-h-4)/1.9; q = groupe(); L += [rondin(-f-3, f+3, y-D/2, haut-1, 3.6, OR, 'uni', g=q, dt=0)]+[tour(s*(f+3), y-D/2, haut-3, haut+7, ((haut-3, 2), (haut+1, 4), (haut+4, 3), (haut+7, .8)), OR, 'uni', g=groupe(), k_=.8, dt=1) for s in (-1, 1)]
    for s in (-1, 1):
        L += pose_tampon(verriere(13, 26, 4), s*42, 178, y)+pose_tampon(verriere(9, 20, 4), s*42, 113, y)
        for yy in (y-D-3, y+3): x = s*(w+5); L += [tour(x, yy, h-58, h+16, ((h-58, 3), (h-50, 8), (h-36, 15), (h+16, 15)), SOMBRE, 'briques', h=7, l=13, r=15, g=groupe(), dt=1), tour(x, yy, h-37, h-32, ((h-37, 16), (h-32, 17)), CREME, 'briques', h=6, l=9, r=16, g=groupe(), dt=1)]+[RP_().lisere(x, yy, h-38, 17), RP_().lisere(x, yy, h-31, 17.4)]+cone_royal(x, yy, 14, h+16, 40)
    q = np.array(FO.etendard('plaines', 92)); return L+pose_tampon(q, 0, 142, y, 5)
def haut_donjon(D=104, h=286): return round(h+4+1.5*(D/2-14))+3
def salle_(y=-130, w=118, D=92, h=82):
    """la grande salle : de hautes fenêtres entre des contreforts, un grand toit vert et ses lucarnes"""
    a, b = -w, w; L = [mur(a, b, y-D, y, 0, h), pave(a-1.4, b+1.4, y-D, y+2.4, 0, 12, CREME, 'maconne', h=12, l=21, g=groupe(), dt=0), bandeau(a, b, y, h-6, 6)]
    for x in (-w+2, -78, 78, w-2):      # un contrefort en deux étages, chacun sous sa dalle ; il laisse un peu de brique de chaque côté des fenêtres (R, 30/12)
        for a_, b_, u, v in ((4, 9, 0, 34), (4, 5, 37, h-19)): L += [pave(x-a_, x+a_, y, y+b_, u, v, CREME, 'maconne', h=9, l=99, g=groupe(), dt=0), pave(x-a_-1, x+a_+1, y, y+b_+1, v, v+3, CREME, 'bord', g=groupe(), dt=2)]
    for x in (-96, -60, 60, 96): L += pose_tampon(verriere(), x, 16, y)
    V = dorer(vert(a, b, D, h, y, 1.05)); V[0]['p'] = [(p[0], p[1], p[2], p[3]) for p in V[0]['p']]; return L+V+[rang_d_or(V[0])]+[q for s in (-1, 1) for q in boule(s*(w+5), V[0]['yc_'], V[0]['haut_']+4)]
def lucarne(x, z, y, w=14, h=23):
    """une fenêtre de toit : sa petite façade de bois, son pignon vert"""
    return [pave(x-w, x+w, y-26, y, z-8, z+h, CREPI, 'uni', g=(g := groupe()), dt=0)]+[pave(x+u-1.5, x+u+1.5, y-3, y+.6, z-8, z+h, FONCE, 'bois', axe='z', g=groupe(), dt=1) for u in (1.5-w, w-1.5)]+usage('roi')(pignon)(x-w, x+w, 28, z+h, 'plaines', y+2, p=1., e=3, dx=4, mur=False)+[taille([(1, 0, 1, z+h+w+x), (-1, 0, 1, z+h+w-x), (0, 1, 0, y), (0, -1, 0, -y+2), (0, 0, -1, -z-h)], CREPI, 'uni', groupe(), dt=1), pave(x-w, x+w, y-3, y+.8, z+h-2, z+h+1, FONCE, 'bois', g=groupe(), dt=1)]+fenetre(x, z+3, y, h=16, stade=1, volets=False)
def porche_(y=-96, w=36, h=70, z=18, D=40):
    """l'avant-corps de la grande porte, en haut de son perron : le pignon, l'écu du renard, deux lanternes"""
    a, b = -w, w; L = [mur(a, b, y-D, y, 0, h+z), pave(a-1.4, b+1.4, y-D, y+2.4, 0, z, CREME, 'maconne', h=9, l=21, g=groupe(), dt=0)]+chaine(a, b, y, z, h+z)
    p = 1.05; s = h+z+p*w; L += [taille([(p, 0, 1, s), (-p, 0, 1, s), (0, 1, 0, y), (0, -1, 0, -y+4), (0, 0, -1, -h-z)], SOMBRE, 'maconne', groupe(), dt=1, h=7, l=19, x0=a), ]+usage('roi')(pignon)(a, b, D+30, h+z, 'plaines', y, p=p, e=6, dx=6, mur=False, stade=3)+[pave(a, b, y, y+2.6, h+z-3, h+z+1, CREME, 'uni', g=groupe(), dt=1)]; L = dorer(L)+boule(0, y+4, s+8)
    return L+pose_tampon(portail(), 0, z, y, 3)+pose_tampon(sceau(), 0, h+z-11, y, 5)
def perron(y=-96, w=36, z=18, n=4, pas=6.5):
    """les marches du roi, de face, et leurs deux gros blocs, où veille un renard"""
    L = []; q = groupe()
    for k in range(n): e = z*(n-k)/(n+1); L += [pave(-w+4, w-4, y, y+pas*(k+1)+3, 0, e, CREME, 'maconne', h=99, l=25, g=groupe(), dt=1, graine=3+k)]
    f = y+pas*n+5
    for s in (-1, 1): x = s*(w+7); L += [pave(x-10, x+10, y-6, f, 0, z-2, CREME, 'maconne', h=8, l=30, g=groupe(), dt=1), pave(x-11.5, x+11.5, y-7, f+1.5, z-2, z+2, CREME, 'bord', g=groupe(), dt=1), pave(x-10, x+10, y-5, f, z+2, z+2.2, CREME, 'maconne', h=99, l=15, g=groupe(), dt=-1)]
    return L
def tapis(im, ox, oy, y=-96, z=18, l=15, n=4, pas=6.5):
    """le tapis du roi sur les marches : vert, un filet d'or de chaque côté ; il prend le jour et l'ombre des marches"""
    a = np.array(im); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; U = np.abs(X-ox+.5); m = (U < l) & (Y > oy+y-z) & (Y < oy+y+pas*n+3) & (a[..., :3].sum(-1) > 60); g = a[..., :3].sum(-1)/3; k = np.clip(np.digitize(g, (95, 130, 165, 205)), 0, 4)
    V, O = (np.array([q[:3] for q in T]) for T in (T_, OR)); a[m, :3] = np.where((U > l-4)[..., None], O[k], V[k])[m]; b = m & (U > l-1); a[b, :3] = (a[b, :3]*.45).astype(int); im.paste(Image.fromarray(a))
def galerie(s, x0=118, x1=172, y=-150, D=48, h=60):
    """ce qui relie la grande salle à une aile : bas, un toit, deux fenêtres"""
    a, b = sorted((s*x0, s*x1)); return [mur(a, b, y-D, y, 0, h), pave(a, b, y-D, y+2.4, 0, 12, CREME, 'maconne', h=12, l=21, g=groupe(), dt=0)]+pose_tampon(verriere(11, 26, 4), s*(x0+15), 17, y)+pose_tampon(verriere(11, 26, 4), s*(x0+39), 17, y)+vert(a, b, D, h, y, 1.)
def souche(x, y, z0, z1, w=16):
    """une cheminée du château : la brique et la pierre de ses murs, deux mitres"""
    return [mur(x-w/2, x+w/2, y-11, y, z0, z1), pave(x-w/2-1.6, x+w/2+1.6, y-12.6, y+1.6, z1-3, z1+3, CREME, 'uni', g=groupe(), dt=1)]+[e for u in (-4, 4) for e in (tour(x+u, y-5.5, z1+3, z1+10, ((z1+3, 3.4), (z1+10, 2.6)), BRIQUE, 'uni', g=groupe(), dt=1), tour(x+u, y-5.5, z1+10, z1+10.2, ((z1+10, 1.6), (z1+10.2, 1.6)), NOIR, 'uni', g=1, dt=-2))]
def petite(x, y, z=0):
    """la petite porte de l'enceinte, la même au pied d'une tour ou d'une aile"""
    a = np.array(FO.petite_porte(BR.muraille('plaines'))); a = np.concatenate([a[:1], a[6:]]); PORTES.append((round(x)-9, round(y-z)-31, round(x)+9, round(y-z)+2, False)); return pose_tampon(a, x, z, y, 4.6)      # devant le soubassement : son seuil touche le sol (R, 30/12)
def aile(s, x0=172, x1=268, y=-20, D=140, h=92):
    """une aile : la brique et la pierre au rez-de-chaussée, l'étage des chambres en torchis, qui avance sur ses corbeaux, le pignon vers la cour"""
    a, b = sorted((s*x0, s*x1)); c = (a+b)/2; e = 6; b1 = 48; L = [mur(a, b, y-D, y, 0, b1), pave(a-1.4, b+1.4, y-D, y+2.4, 0, 9, CREME, 'maconne', h=9, l=21, g=groupe(), dt=0)]+chaine(a, b, y, 9, b1)
    n = 5; L += [pave(a+8+(b-a-16)/(n-1)*i-3, a+8+(b-a-16)/(n-1)*i+3, y, y+e, b1-6, b1, FONCE, 'bois', axe='z', g=groupe(), dt=1) for i in range(n)]
    f = y+e; L += murs(a-3, b+3, h-b1, D+e, 'plaines', 3, y=f, z=b1, poteaux=(c,))+dorer(usage('roi')(pignon)(a-3, b+3, D+e, h, 'plaines', f, p=.95, stade=3, mur=False)[:])+[q for q in pignon(a-3, b+3, D+e, h, 'plaines', f, p=.95, stade=1)[:3]]+[pave(a-3, b+3, f, f+3, b1, b1+4, FONCE, g=groupe(), dt=1)]
    for x in (c-23, c+23): L += fenetre(x, b1+16, f, stade=3, T=T_, torchis=True)+jardiniere(x, b1+16, f)
    faite = h-9*.95+(((b-a)/2+3)+6)*.95+4; k = s*28; L += souche(c+k, y-62, faite-34, faite+22)+(souche(c+k-4, y-104, faite-34, faite+16) if s > 0 else [])
    if s < 0: L += [pave(c-9, c+9, y-58, y-40, faite-12, faite+16, FONCE, axe='z', lame=6, g=groupe(), dt=1)]+[pave(c-5, c+5, y-40, y-39, faite, faite+12, NOIR, 'uni', g=groupe(), dt=-1)]+VI.fleche(c, y-49, 13, faite+16, 24, TUILE, 'ecaille')[:2]
    L += sum((pose_tampon(verriere(11, 21, 4), c+u, 8, y) for u in ((-23, 23) if s < 0 else (-23,))), [])+(petite(c+23, y) if s > 0 else [])      # d'aplomb sous celles de l'étage
    return L+fenetre(c, h+8, f, h=11, stade=3, forme='ronde', torchis=True)
def logis(s, x0=306, x1=458, y=-72, D=92, h=88):
    """un corps de logis, en retrait derrière la tour de l'aile : la brique et les verrières en bas, les chambres au-dessus, le faîte en travers, deux lucarnes. À gauche les nobles et les chevaliers, à droite l'intendant, ses comptes et la grande cheminée des cuisines, à côté du potager"""
    a, b = sorted((s*x0, s*x1)); e, b1 = 6, 48; f = y+e; c = s*383; L = [mur(a, b, y-D, y, 0, b1), pave(a-1.4, b+1.4, y-D, y+2.4, 0, 9, CREME, 'maconne', h=9, l=21, g=groupe(), dt=0)]+chaine(a, b, y, 9, b1)
    n = 7; L += [pave(a+8+(b-a-16)/(n-1)*i-3, a+8+(b-a-16)/(n-1)*i+3, y, y+e, b1-6, b1, FONCE, 'bois', axe='z', g=groupe(), dt=1) for i in range(n)]+murs(a-3, b+3, h-b1, D+e, 'plaines', 3, y=f, z=b1, poteaux=(c-21, c+21))+[pave(a-3, b+3, f, f+3, b1, b1+4, FONCE, g=groupe(), dt=1)]+vert(a-3, b+3, D+e, h, f, 1.)
    for x in (c-42, c, c+42): L += fenetre(x, b1+16, f, stade=3, T=T_, torchis=True)+jardiniere(x, b1+16, f)
    for u in (-42, 42) if s < 0 else (-42, 0, 42): L += pose_tampon(verriere(13, 21, 4), c+u, 8, y)
    if s < 0: L += petite(c, y)
    L += sum((lucarne(c+u, h+17, f-14) for u in (-26, 26)), [])
    return L+(souche(s*(x0+30), y-60, h+34, h+74)+souche(c+4, y-64, h+30, h+84, w=26) if s > 0 else souche(c+2, y-62, h+34, h+72))
TOURS = ((-290, -30, 25, 158), (290, -30, 25, 126)); BOUTS = ((-472, -64, 23, 112), (472, -64, 23, 112))
def baie(im, x, y):
    """la fenêtre du guetteur, au milieu de la galerie d'une tour : une planche rabattue, la lueur dedans ; (x, y) : son milieu, son bas"""
    d = im.load(); V = LUEUR
    for j in range(-15, 1):
        for i in range(-5, 6): d[x+i, y+j] = N if abs(i) == 5 or j in (-15, 0) else FONCE[3] if j == -1 else N if j == -2 else V[4 if abs(i) < 2 and j < -5 else 3 if abs(i) < 3 else 2]
    for j in range(-14, -2): d[x, y+j] = FONCE[1]
def gonfanon(im, x, y, H=58, l=46, h=27):
    """le grand drapeau du roi, sur son mât, au plus haut du donjon : vert à bord d'or, la tête du renard ; il ondule, sa queue en deux pointes ; (x, y) : le pied du mât"""
    a = np.zeros((h+12, l+4, 4), np.uint8); V = np.array([q[:3] for q in T_]); O = np.array([q[:3] for q in A_])
    for i in range(l):
        o = round(2.6*math.sin(i*.2+.4)*min(1, i/9)); pente = math.cos(i*.2+.4)
        for j in range(h):
            if i > l-11 and abs(j-h/2+.5) < (i-(l-11))*1.1: continue
            bord = j < 3 or j > h-4 or i > l-13 and abs(j-h/2+.5) < (i-(l-11))*1.1+4; a[6+j+o, 2+i, :3] = (O[1 if pente < -.3 else 3 if pente > .5 else 2] if bord else V[1 if pente < -.45 else 3 if pente > .6 else 2]); a[6+j+o, 2+i, 3] = 255
    G = FO.TETE['plaines'].strip('\n').split('\n'); n = len(G[0]); c = 18; o = round(2.6*math.sin(c*.2+.4))
    for j, g in enumerate(G):
        for i in range(1-n, n):
            q = g[n-1-abs(i)]
            if q != '.': a[12+j+o, 2+c+i, :3] = {'D': O[3 if i > 0 else 2], 'I': O[1], 'W': (255, 244, 214), 'E': (20, 10, 6), 'N': (20, 10, 6)}[q]
    m = a[..., 3] > 0; b = np.zeros_like(m)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): b |= np.roll(m, (dy, dx), (0, 1))
    a[b & ~m] = (0, 0, 0, 255); d = im.load()
    for j in range(H):
        for i, q in ((-2, N), (-1, FONCE[2]), (0, FONCE[3]), (1, FONCE[4]), (2, N)): d[x+i, y-j] = q
    im.alpha_composite(Image.fromarray(a), (x+1, y-H-3))
    for j, l_ in enumerate(('..kkk..', '.kgfgk.', 'kfffggk', 'kefffgk', '.keefk.', '..kkk..')):
        for i, q in enumerate(l_):
            if q != '.': d[x-3+i, y-H-5+j] = N if q == 'k' else A_['bcdefg'.index(q)-1 if q != 'b' else 0]
def renard(s=1):
    """le renard de la fontaine, assis, en bronze : il garde le perron ; s=-1 : retourné, la queue de l'autre côté (la lumière, elle, ne se retourne pas)"""
    import fontaines as FT, dehors as DH
    a = DH.vide(50, 60); FT.bete(a, 24, 54, 'plaines', 28)
    if s < 0: m = lambda q: (q[..., 3] > 0) & (q[..., :3].sum(-1) > 0); b = np.zeros_like(a); xs = np.nonzero(a[53, :, 3])[0]; b[:, :49] = a[:, 48::-1]; k = m(a) & m(b); b[k] = a[k]; a = b
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 24, 54
@functools.lru_cache(None)
def chateau(part=None):
    """le château : l'image, et le milieu du bord avant de ses ailes. part : « fond » (le donjon, la salle, le perron) ou « ailes » (les ailes et leurs tours), pour marcher entre les deux, dans la cour d'honneur"""
    F_, A = part != 'ailes', part != 'fond'
    import moulin_pont as MP
    L = (donjon()+salle_()+souche(-101, -196, 100, 150)+souche(101, -196, 100, 150)+sum((lucarne(x, 99, -138) for x in (-86, 86)), [])+porche_()+perron()+galerie(-1)+galerie(1)+logis(-1)+logis(1)+sum((ronde(*t) for t in BOUTS), []) if F_ else [])+(aile(-1)+aile(1)+sum((ronde(*t, mat=False, cordon=51 if t is TOURS[0] else 0) for t in TOURS), []) if A else [])
    if F_: PORTES.append((-18, -96-18-44, 18, -96-16, True))
    def peint(im, ox, oy):
        for x, y, r, h in (TOURS if A else ())+(BOUTS if F_ else ()):
            import maisons_du_roi as MR; z = h-ETAGE+6; colombage(im, ox, oy, x, y, r+3, z, z+ETAGE, postes=(-72, -24, 24, 72)); RP_().sur_rond(im, ox, oy, x, y, r+3, 0, z+5, MR.fenetre_bois(13, 17)); b = 61 if x == TOURS[0][0] else 11      # la place entre le pied (ou le cordon) et l'étage
            q = Image.fromarray(np.array(FO.etendard('plaines', 46))); sur_rond(im, ox, oy, x, y, r+1, round((b+z-7)/2-q.height/2), q)
        if A: x, y, r, h = TOURS[0]; a = FO.petite_porte(BR.muraille('plaines')); sur_rond(im, ox, oy, x, y, r+4, -1, a); MP.poule(im, ox-220, oy-69-171)
        for s in (-1, 1) if F_ else (): i, u, v = renard(s); im.alpha_composite(i, (ox+s*43-u, oy-96+15-18-v))
        d = im.load(); w, D, h = 72, 104, 286; H_ = haut_donjon()-3; f = w-9-(H_-h-4)/1.9; ya, yb = -235-D/2-H_+2, -235-14-h-4      # les arêtes du grand toit, jusque sous les échauguettes
        for s in (-1, 1) if F_ else ():
            for j in range(round(ya)+2, round(yb)+31):
                u = f+(w-9-f)*(j-ya)/(yb-ya)
                if u > 48 and d[ox+round(s*u), oy+j][:3] == N[:3]: break      # la tuile d'une échauguette : l'arête passe derrière
                for i, q in ((-3, TUILE[0]), (-2, TUILE[2]), (-1, TUILE[3]), (0, TUILE[4]), (1, TUILE[3]), (2, TUILE[0])): d[ox+round(s*u)+i, oy+j] = q if (j % 7) or i in (-3, 2) else TUILE[1]
        if F_: tapis(im, ox, oy)
        if F_: gonfanon(im, ox, oy-235-52-haut_donjon())
        for x, y, T in () if not A else ((TOURS[0][0], TOURS[0][1]-TOURS[0][3]-54-23, A_), (TOURS[1][0], TOURS[1][1]-TOURS[1][3]-54-23, A_)): im.alpha_composite(__import__('barques').pavillon('plaines'), (round(ox+x)-25, round(oy+y)-21))
    import rempart as RP; im, ox, oy = RP.rends(L, 1080, 830, bas=50, peint=[peint]); a = np.array(im); o = a[..., 3] == 88      # l'ombre au sol d'un seul tenant : les rangs sautés se comblent
    for d in (1, 2, 3, 4): h = np.roll(o, d, 0) & (a[..., 3] == 0) & np.any([np.roll(o, -e, 0) for e in range(1, 5-d+1)], 0); a[h] = (0, 0, 0, 88)
    q = Image.fromarray(a); q.portes = im.portes; return q, ox, oy
if __name__ == '__main__': im, _, _ = chateau(); I = Image.new('RGBA', im.size, (70, 130, 52, 255)); I.alpha_composite(im); I.convert('RGB').save(sys.argv[1])
