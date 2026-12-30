"""Le château des montagnes (R, 27/12 : « l'entrée du château manque de grandiose, ça devrait être encore plus large et plus grand et encore mieux intégré à la roche »).
La montagne est le château : une très grande porte au pied de la falaise, un donjon et des tours qui sortent des rochers, chacun à sa hauteur, et les deux rivières qui naissent sous le trône.
Ses matières sont celles de l'enceinte (ardoise bleue, pierre de neige, tuiles rouges à pointe d'or) ; ses pièces, celles du château validé (`chateau.py`), à ses couleurs ; ses rochers, ceux de la montagne (`monde.gros`).
Repère : x = 0 au milieu, y = 0 au pied de la grande porte. python3 trone.py <png>"""
import sys; sys.dont_write_bytecode = True
import functools, importlib.util, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facades import *
import volumes as V, fort as FO, briques as BR, porte34 as Q34, rempart as RP, rochers as R_, falaises as FL, arbre_roche as ARR
from arbres import N
def module(nom, pays, **de):
    """les pièces d'un château, aux couleurs d'un autre royaume : le même dessin, une autre palette"""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), nom+'.py'); m = type(sys)(nom+'_'+pays); m.__file__ = f; exec(compile(open(f, encoding='utf8').read().replace("'plaines'", f"'{pays}'"), f, 'exec'), m.__dict__)
    m.SOMBRE, m.CREME = BR.cinq(pays); m.TUILE = Q34.PAYS[pays][0]; m.T_, m.A_ = PAYS[pays]['tissu'], OR; m.CREPI = CHENE; m.__dict__.update(de); return m
CH = module('chateau', 'montagnes'); SOMBRE, CREME, TUILE = CH.SOMBRE, CH.CREME, CH.TUILE; mur, chaine, bandeau, verriere, portail, pose_tampon = CH.mur, CH.chaine, CH.bandeau, CH.verriere, CH.portail, CH.pose_tampon
MR = module('maisons_du_roi', 'montagnes', vert=lambda a, b, D, h, y, p=1., **k: CH.dorer(toit(a, b, D, h, 'roi_m', y, p=p, stade=3)))
PAYS['roi_m'] = dict(PAYS['montagnes'], toit=TUILE, t='ecaille', faite='tuile', b=3, clair=0)      # ce qui est au roi des montagnes : les tuiles rouges de ses portes
W, H, OX, OY = 1560, 1040, 780, 980
def gros(l, h, g, neige=0):
    W_, H_ = l+130, h+180; return R_.rocher([R_.bloc(0, -min(l, 60)*.35, l, min(l, 60)*.62, h, 900+g*7+l+h, .09, .87, irr=.75)], 900+g*7+l+h, neige=neige, mousse=0 if neige else .1, taille=(W_, H_, W_//2, H_-90), calme=True), W_//2, H_-90
def pic(l, h, g, neige=0):
    W_, H_ = l+190, h+230; d = 56; k = 1 if g % 2 else -1; b = [R_.bloc(k*l*.06, -d*.5, l*.62, d*.7, h, 700+g, .2, .8, irr=.8), R_.bloc(-k*l*.3, -d*.3, l*.46, d*.6, h*.62, 710+g, .16, .84, irr=.8), R_.bloc(k*l*.32, -d*.22, l*.42, d*.55, h*.4, 720+g, .14, .84, irr=.8)]
    return R_.rocher(b, 700+g, neige=neige, mousse=0 if neige else .08, taille=(W_, H_, W_//2, H_-90), calme=True), W_//2, H_-90
def roc_(k): return (gros, pic)[k[0]](*k[1:])
def arbre_(k, g): return ARR.piece(k, g)
def chute(w, h):
    """une cascade de la largeur de la rivière, celle de l'île (`falaises.cascades`), plus haute"""
    class F: pass
    s = F(); s.w, s.h, s.gx, s.gy = w+40, h+60, 0, 0; s.im = np.zeros((s.h, s.w, 4), np.uint8); m = np.zeros((s.h, s.w), bool); m[4:h, 20:20+w] = 1; s.chutes_ = m; s.eau = np.zeros_like(m)
    def met(m, P, t): s.im[m] = np.array([(*p[:3], 255) for p in P], np.uint8)[np.clip(t, 0, len(P)-1).astype(int)][m]
    s.met = met; FL.cascades(s); return Image.fromarray(s.im)
HD = 326
def donjon(r=60, h=HD):
    """le donjon : une grosse tour ronde qui sort du sommet, une galerie sur ses corbeaux, ses merlons, et un haut toit de tuiles rouges"""
    k = .5; c = dict(k_=k); L = [tour(0, 0, 0, h-30, ((0, r), (h-30, r)), SOMBRE, 'briques', r=r, g=groupe(), dt=1, **c)]
    for z in (h-104,): L += [tour(0, 0, z, z+8, ((z, r+2), (z+8, r+2)), CREME, 'briques', h=8, r=r+2, g=groupe(), dt=1, **c), RP.lisere(0, 0, z-1, r+2.4, k), RP.lisere(0, 0, z+9, r+2.4, k)]
    L += [RP.lisere(0, 0, h-33, r+1.6, k), tour(0, 0, h-32, h-22, ((h-32, r+1), (h-22, r+9)), CREME, 'briques', h=9, r=r+8, g=groupe(), dt=1, **c), tour(0, 0, h-22, h, ((h-22, r+9), (h, r+9)), SOMBRE, 'briques', r=r+9, g=groupe(), dt=1, **c), tour(0, 0, h-4, h, ((h-4, r+10.5), (h, r+10.5)), CREME, 'briques', h=5, r=r+10, g=groupe(), dt=1, **c)]
    for i in range(18): t = math.radians(i*20+10); u, v = (r+6)*math.cos(t), k*(r+6)*math.sin(t); L += [pave(u-7, u+7, v-3, v+3, h, h+11, CREME, 'merlon', g=groupe(), dt=1)]
    return L+[tour(0, 0, h, h+16, ((h, r-8), (h+16, r-8)), SOMBRE, 'briques', r=r-8, g=groupe(), dt=1, **c)]+CH.cone_royal(0, 0, r-9, h+16, 118, k, mat=False)
def peint_donjon(im, ox, oy, r=60, h=HD):
    RP.sur_rond(im, ox, oy, 0, 0, r, 0, h-90, verriere(15, 34, 5), .5)
    for s_ in (-1, 1): sur_flanc(im, ox, oy, r, s_*37, h-90, verriere(11, 30, 4))
    CH.gonfanon(im, ox, oy-round(h+16+118)-1)
def sur_flanc(im, ox, oy, r, x, z, q, k=.5):
    """une fenêtre sur le flanc d'une tour ronde : dessinée étroite, puis inclinée comme les rangs de brique. Ni colonne ôtée ni pointe cassée (R, 30/12)"""
    q = np.asarray(q); w = q.shape[1]; g = round(x-w/2)
    for i in range(w): u = g+i; im.alpha_composite(Image.fromarray(q[:, i][:, None].astype(np.uint8)), (ox+u, round(oy+k*math.sqrt(max(0, r*r-u*u))-z)-q.shape[0]))
def eaux(w=104, h=142):
    """la porte des eaux : la rivière sort de dessous le trône par un grand arc, puis tombe"""
    L = [mur(-w, w, -14, 0, 0, h)]+chaine(-w, w, 0, 0, h)+RP.crenele(-w, w, 0, h, CREME)
    return L+pose_tampon(np.array(voute()), 0, 0, 0, 4)
def voute():
    a = np.array(RP.arche(144, 92, 'ombre', 'basse', 'montagnes', ep=12, k=.62, rails=(38, 62))); H_, W_ = a.shape[:2]; Y, X = np.mgrid[:H_, :W_]; d = (np.abs(X-W_/2+.5) < 71) & (Y >= H_-15); r = np.random.RandomState(4); P = np.array([(18, 74, 108), (30, 98, 136), (44, 122, 158), (120, 196, 214)])
    t = np.where(Y == H_-15, 3, np.where((R_.bruit(5, W_, H_, 9)+(Y-H_+8)*.12) > .25, 2, 1)); t = np.where(Y < H_-11, np.minimum(t, 1), t); t = np.where(Y == H_-15, 3, t); a[d, :3] = P[t][d]; a[d, 3] = 255; return a
def porte(w=112, h=206, D=70):
    """la grande porte : une façade à pignon, l'arc de la muraille à l'échelle du roi (six personnes de haut), sa herse relevée, trois verrières et l'écu de l'ours au-dessus"""
    a, b = -w, w; p = .85; s = h+p*w; g_ = groupe(); L = [mur(a, b, -D, 0, 0, h, g=g_), pave(a-1.6, b+1.6, -D, 3, 0, 14, CREME, 'maconne', h=14, l=25, g=groupe(), dt=0)]+chaine(a, b, 0, 14, h)
    L += [taille([(p, 0, 1, s), (-p, 0, 1, s), (0, 1, 0, 0), (0, -1, 0, 4), (0, 0, -1, -h)], SOMBRE, 'maconne', g_, dt=1, h=7, l=19, x0=a)]+CH.dorer(pignon(a, b, D, h, 'roi_m', 0, p=p, e=8, dx=8, mur=False, stade=3))+CH.boule(0, 4, s+14)
    L += pose_tampon(RP.arche(120, 146, 'vantaux', 'haute', 'montagnes', ep=12, k=.8), 0, 0, 0, 4)
    for x, z, q in ((-42, 182, verriere(17, 40, 5)), (0, 182, verriere(21, 54, 5)), (42, 182, verriere(17, 40, 5))): L += pose_tampon(q, x, z, 0)
    return L+pose_tampon(CH.sceau(), 0, 252, 0, 5)
def tours_porte(r=30, h=262): return [q for s in (-1, 1) for q in CH.ronde(s*146, -14, r, h, 62, mat=False)]
BALUSTRE = '#hhmd#', '.#md#.', '#hmmd#', '#hmmd#', '#hmmd#', '#hmmd#', '.#md#.', '.#md#.', '#hhmd#', '#mmdd#', '######'
def balcon_(l=160, h=44):
    """le balcon du roi, dessiné à la main (R, 30/12 : « pas joli en terme de texture ») : une main courante de pierre taillée, des balustres tournés sur l'ombre du mur, deux dés d'angle, une dalle en blocs, un seul filet doré, quatre consoles"""
    a = np.zeros((h, l, 4), np.uint8); P = np.array(CREME if not isinstance(CREME, str) else hx(CREME), float)[:, :3]; T = P[np.argsort(P.sum(1))]; O, M, H, B = T[0], T[len(T)//2], T[-2], T[-1]; D_ = (T[0]+T[len(T)//2])/2; N = (0, 0, 0)
    def f(x0, y0, x1, y1, c): a[max(0, y0):y1, max(0, x0):x1] = (*map(int, c), 255)
    def blocs(x0, y0, x1, y1, L, g):
        """un rang de pierres : le contour, puis chaque bloc avec son éclat en haut à gauche et son ombre en bas à droite"""
        f(x0, y0, x1, y1, N); n = max(1, round((x1-x0-2)/L)); X = np.linspace(x0+1, x1-1, n+1).round().astype(int); q = random.Random(g)
        for u, v in zip(X[:-1], X[1:]):
            c = [M, (M*2+H)/3, (M+H)/2][q.randrange(3)]; f(u, y0+1, v, y1-1, c); f(u, y0+1, v, y0+2, H); f(u, y0+1, u+1, y1-2, (c+H)/2); f(u, y1-2, v, y1-1, D_); f(v-1, y0+2, v, y1-1, D_)
            if v < x1-1: f(v-1, y0+1, v, y1-1, O)
            if y1-y0 > 7: k = q.randrange(u+3, max(u+4, v-6)); f(k, y0+4, k+3, y0+5, D_)
    S_ = np.array(SOMBRE if not isinstance(SOMBRE, str) else hx(SOMBRE), float)[:, :3]; S_ = S_[np.argsort(S_.sum(1))]; a[6:23, 8:l-8] = (8, 12, 34, 120)
    n = 12; X = np.linspace(20, l-20, n).round().astype(int)
    for x in X:
        for y, R in enumerate(BALUSTRE):
            for k, c in enumerate(R):
                if c != '.': f(x-3+k, 9+y+(y > 9), x-2+k, 10+y+(y > 9), {'#': N, 'h': B, 'm': H, 'd': M}[c])
    blocs(6, 2, l-6, 9, 23, 1); blocs(2, 21, l-2, 32, 24, 2)
    for x in (2, l-14): blocs(x, 3, x+12, 23, 12, 3); blocs(x-1, 0, x+13, 5, 14, 4)
    G = np.array(OR if not isinstance(OR, str) else hx(OR), float)[:, :3]; G = G[np.argsort(G.sum(1))]; f(3, 30, l-3, 31, G[-2]); f(3, 31, l-3, 32, G[len(G)//2-1]); f(2, 32, l-2, 33, N)
    for x in (12, 24, l-34, l-22):
        for y, w in enumerate((10, 10, 10, 9, 8, 6, 4)): f(x, 33+y, x+w, 34+y, N); f(x+1, 33+y, x+w-1, 34+y, M if y < 3 else D_) if y < 6 else None; f(x+1, 33+y, x+2, 34+y, H) if y < 5 else None
    return a
def logis_eau(w=58, h=236, D=50):
    """un logis : les chambres de chaque côté, et la cascade au milieu, qui passe sur le toit et descend le mur"""
    L = [mur(-w, w, -D, 0, 0, h), pave(-w-1.6, w+1.6, -D, 3, 0, 14, CREME, 'maconne', h=14, l=25, g=groupe(), dt=0)]+chaine(-w, w, 0, 14, h)
    for z in (h-84, h-44): L += [pave(-w, w, 0, 2, z-8, z-4, CREME, 'maconne', h=5, l=23, g=groupe(), dt=1)]+[q for s_ in (-1, 1) for q in pose_tampon(verriere(13, 24, 4), s_*32, z, 0)]
    return L+[q for s_ in (-1, 1) for q in pose_tampon(verriere(15, 34, 5), s_*32, 60, 0)]+CH.dorer(toit(-w, w, D, h, 'roi_m', 0, p=1., stade=3))
def eau_logis(im, ox, oy, l=30, g=0):
    c = np.array(im); T = (c[:, ox, 0] > 1.7*c[:, ox, 2]) & (c[:, ox, 3] == 255) & (np.arange(len(c)) < oy-150); R = np.nonzero(T)[0]; a, b = int(R[0]), int(R[-1]); X = np.nonzero(c[a+4, :, 3] == 255)[0]
    faite_neige(im, int(X[0]), int(X[-1]), a, g); filet(im, [(ox, a+14), (ox, b+3)], l-2, l, g); filet(im, [(ox, b+3), (ox, oy-1)], l, l-2, g, False); ecume(im, ox, oy, l, g+5); ecume(im, ox, b+2, l, g+1)
def bouche(w=46, h=44):
    a = np.array(RP.arche(w, h, 'ombre', None, 'montagnes', ep=8, k=.8)); H_, W_ = a.shape[:2]; Y, X = np.mgrid[:H_, :W_]; d = (np.abs(X-W_/2+.5) < w/2) & (Y >= H_-10); a[d] = (44, 122, 158, 255); a[d & (Y == H_-10)] = (120, 196, 214, 255); a[d & (Y < H_-7) & (Y > H_-10)] = (30, 98, 136, 255); return a
def perce(q):
    """une ouverture taillée dans la roche : son trait noir, et le jour qui accroche le bord de la pierre à droite"""
    a = np.pad(np.array(q).astype(np.uint8), ((2, 2), (2, 2), (0, 0))); m = a[..., 3] > 0; v = lambda z: z | np.roll(z, 1, 0) | np.roll(z, -1, 0) | np.roll(z, 1, 1) | np.roll(z, -1, 1); b = v(m) & ~m; a[b] = (0, 0, 0, 255); return Image.fromarray(a)
def ronde_(r, h, t): return CH.ronde(0, 0, r, h, t, mat=False, cordon=h//2-20 if r != 25 else 0)
def logis(w, h, D=50, n=3, rangs=2, z0=60, toit_=True):
    """des chambres dans la roche : un pan de mur, ses rangs de fenêtres, son toit rouge"""
    L = [mur(-w, w, -D, 0, 0, h)]+chaine(-w, w, 0, 0, h)
    for j in range(rangs):
        z = z0+j*40; L += [pave(-w, w, 0, 2, z-8, z-4, CREME, 'maconne', h=5, l=23, g=groupe(), dt=1)]
        for i in range(n): L += pose_tampon(verriere(11, 22, 4), (i-(n-1)/2)*(2*w-14)/n, z, 0)
    return L+(CH.dorer(toit(-w, w, D, h, 'roi_m', 0, p=1., stade=3)) if toit_ else [])
def rend(L, w=400, h=560, bas=40, peint=()): return RP.rends(L, w, h, bas=bas, peint=list(peint))
def etages(r, h, drap=46):
    """le colombage, la fenêtre et l'étendard d'une tour ronde du château"""
    def f(im, ox, oy, x=0, y=0):
        z = h-CH.ETAGE+6; CH.colombage(im, ox, oy, x, y, r+3, z, z+CH.ETAGE, postes=(-72, -24, 24, 72)); RP.sur_rond(im, ox, oy, x, y, r+3, 0, z+5, MR.fenetre_bois(13, 17))
        if h > 320 and drap: [RP.sur_rond(im, ox, oy, x, y, r, 0, u, RP.fente('montagnes')) for u in (70, h//2+14)]
        if drap: CH.sur_rond(im, ox, oy, x, y, r+1, z-24-drap, FO.etendard('montagnes', drap))
    return f
def ombre_nue(im):      # sur la roche, l'ombre au sol des pièces ne se voit pas : leur pied est derrière un rocher
    a = np.array(im); a[a[..., 3] < 200] = 0; return Image.fromarray(a)
# ─── l'eau qui ruisselle (R, 30/12 : « de l'eau qui ruisselle sur les toits et tout ») : elle sort de la montagne, tombe sur un toit, suit ses tuiles, déborde de la gouttière, descend le mur et rejoint le canal ───
EAU = np.array([(18, 74, 108), (36, 110, 146), (52, 136, 164), (88, 176, 192), (164, 224, 234), (244, 253, 255)], float)
def filet(im, P, w0, w1=None, g=0, toit_=True):
    """un filet d'eau le long d'un chemin ((x, y) à l'écran, de haut en bas), de w0 à w1 de large : des lames claires et sombres, le bord à l'ombre ; sur un toit, les tuiles se devinent dessous"""
    a = np.array(im).astype(float); w1 = w1 or w0; ys = [y for _, y in P]; H = V.hasard(12)
    for y in range(max(0, round(ys[0])), min(a.shape[0], round(ys[-1])+1)):
        t = (y-ys[0])/max(1, ys[-1]-ys[0]); c = np.interp(y, ys, [x for x, _ in P]); w = w0+(w1-w0)*t+(1.2*math.sin(y*.21+g*1.7)+.8*math.sin(y*.47+g) if w0 > 7 else .5*math.sin(y*.3+g)); x0, x1 = round(c-w/2), round(c+w/2)
        for x in range(max(0, x0), min(a.shape[1], x1+1)):
            if a[y, x, 3] < 255: continue
            u = x-round(c)+40; l = u//3+g*7; h = H[l % 97, 4]; q = 3 if h < .35 else 4 if h > .72 else 2; q = 5 if (y-int(H[l % 97, 9]*60)) % (23+int(h*14)) < 8 and u % 3 == 1 else q; q = min(q, 1) if x in (x0, x1) and w > 4 else q
            f = 1.
            if toit_: b = a[y, x, :3].sum(); f = np.clip(.62+b/520, .66, 1.12)      # le relief des tuiles, dans l'eau
            a[y, x, :3] = np.clip(EAU[q]*f, 0, 255)
    im.paste(Image.fromarray(a.astype(np.uint8)))
def ecume(im, x, y, l, g=0):
    """l'eau qui rebondit : un petit coussin blanc"""
    d = ImageDraw.Draw(im); q = random.Random(g); L = [(x-l/2+i*5+q.uniform(-1, 1), y+q.uniform(-1.5, 1.5), q.choice((3, 4, 4.6))) for i in range(int(l//5)+1)]
    for c, dy, dr in ((3, 2, 1), (4, 0, 0), (5, -1.5, -1.6)): [d.ellipse((a-r_-dr, b+dy-(r_+dr)*.7, a+r_+dr, b+dy+(r_+dr)*.7), fill=(*map(int, EAU[c]), 255)) for a, b, r_ in L if r_+dr > .5]
def faite_neige(im, x0, x1, y, g=0):
    """la neige sur un faîte droit"""
    c = np.array(im)
    for X in range(x0, x1+1):
        b = 13+round(2.5*math.sin(X*.23+g)+1.5*math.sin(X*.61))
        for j in range(b):
            if c[y+j, X, 3] == 255 and not (j == 0 and c[y+j, X, :3].sum() == 0): c[y+j, X, :3] = (148, 184, 212) if j == b-1 else (255, 255, 255) if j < 8 else (212, 232, 248)
    im.paste(Image.fromarray(c))
PLACES = ((0, 72, -250, -330), (188, 34, -262, -500), (118, 50, -292, -350), (-238, 30, -201, -244), (238, 30, -201, -272), (480, 72, -240, -8), (-480, 72, -240, -8), (-334, 44, -300, -330), (336, 50, -300, -300), (-236, 62, -300, -250), (236, 62, -300, -270), (-480, 90, -240, -262), (480, 90, -240, -262))      # ce qui doit se voir : son milieu, sa demi-largeur, sa profondeur, et jusqu'où un rocher peut monter devant
def devant_(x):      # le bord avant de la montagne : devant, la falaise est posée roche par roche
    x = abs(x); return -90 if x < 392 else -262 if x < 560 else -30
ROCS = [      # (x, y, large, haut, graine) : quelques blocs au pied, là où deux murs se rejoignent ; jamais devant une fenêtre, une porte ou l'eau (R, 30/12 : « moins de roche »)
    (-386, 0, 62, 130, 1), (386, 0, 62, 116, 4), (-366, 8, 40, 44, 3), (302, 6, 34, 30, 2), (-292, 4, 38, 40, 5), (364, 8, 36, 36, 0), (-582, -4, 64, 150, 2), (582, -4, 64, 140, 3), (182, 4, 26, 26, 1),
    (-76, -240, 60, 90, 0), (230, -254, 50, 100, 1)]
def chateau(nu=False):
    I = Image.new('RGBA', (W, H)); C = []; met = lambda y, im, x, yy: C.append((y, len(C), im, x, yy)); q_ = random.Random(11); arbres = []
    def b(t, x, y, prof=None): i, ox, oy = t; met(y if prof is None else prof, ombre_nue(i), OX+x-ox, OY+y-oy)
    def r(x, y, l, h, g, n=0, sorte=0): C.append((y, len(C), (sorte, l, h, g, n), x, y))
    for x, y, l, h, g in ((-196, -372, 150, 250, 3), (-372, -330, 130, 190, 2), (96, -400, 160, 290, 1), (338, -340, 140, 220, 4), (548, -300, 120, 160, 5), (-556, -300, 120, 150, 0)): r(x, y, l, h, g, .5, 1)      # les sommets
    def libre(x, y, l, h, m=0):
        """la hauteur qu'un rocher peut prendre ici sans rien cacher"""
        for X, w, p, c in PLACES:
            if y > p and abs(x-X) < w+l*.46+m: h = min(h, y-c)
        for a, b_, m_ in arbres:
            if y > b_ and abs(x-a) < l*.5+26: h = min(h, y-b_-14)
        return h
    for y in range(-540, 10, 26):      # la montagne : des rangs de rochers, comme partout sur l'île ; de plus en plus hauts vers le bas de la falaise
        for x in range(-640+(y//26 % 2)*34, 660, 62):
            x_, y_ = x+q_.randint(-18, 18), y+q_.randint(-9, 9)
            if y_ > devant_(x_) or y_ < -540+abs(x_)*.3: continue
            haute = y_ < -215; l = q_.choice((58, 76, 92, 108, 124)); h = q_.choice((70, 96, 124, 150)) if haute else q_.choice((60, 90, 120, 160)); h = min(h, 34+l*1.5); s = int(l > 88 and h > 90 and q_.random() < .4)
            bord = min(abs(x_-X)-w for X, w, p, c in PLACES if y_ > p and c > y_-60) if any(y_ > p and c > y_-60 for _, _, p, c in PLACES) else 99
            if bord < l*.46: l = max(40, round(l*.6))
            h = round(libre(x_, y_, l, h)); 
            if h < 26: continue
            if q_.random() < .13 and haute and libre(x_, y_, 60, 110) > 100 and not any(p > y_ and abs(x_-X) < w+64 for X, w, p, c in PLACES) and not any(abs(x_-a) < 90 and abs(y_-b_) < 60 for a, b_, _ in arbres): arbres.append((x_, y_, 0)); i, cx, cy = arbre_('pin blanc' if y_ < -330 else q_.choice(('pin', 'noueux')), q_.randint(0, 2)); met(y_, i, OX+x_-cx, OY+y_-cy); continue
            r(x_, y_, l//10*10, h//10*10, q_.randint(0, 5), .5 if haute and h > 50 else 0, s if h > 90 else 0)
    b(rend(donjon(), 300, 620, peint=[peint_donjon]), 0, -250)
    b(rend(ronde_(25, 350, 62), 170, 530, peint=[etages(25, 350, 0)]), 188, -262)
    b(rend(MR.pont_(52, 168, 0, 26, 186, n=2)+MR.galerie_(52, 168, 0, 26, 186, vu=(64, 163)), 480, 300), 0, -258)
    b(rend(ronde_(28, 372, 66), 180, 590, peint=[etages(28, 372)]), -327, -26)
    b(rend(ronde_(34, 330, 72), 200, 560, peint=[etages(34, 330)]), 333, -26)
    for s in (-1, 1): b(rend(eaux(), 320, 260), s*480, -240); q = chute(144, 236); met(-200, q, OX+s*480-20-72, OY-240-4)
    for x, y, l, h, g in ROCS: r(x, y, l, h, g)
    b(rend([pave(-184, 184, -10, 34, 0, 1, CREME, 'maconne', g=groupe(), dt=0), pave(-140, 140, -10, 0, 0, 170, SOMBRE, 'maconne', g=groupe(), dt=1, h=7, l=19)], 420, 460), 0, -30); b(rend(porte(), 420, 460, peint=[lambda im, ox, oy: im.alpha_composite(Image.fromarray(balcon_()), (ox-80, oy-190))]), 0, 0); b(rend(tours_porte(), 420, 460, peint=[lambda im, ox, oy: [etages(30, 262)(im, ox, oy, x, -14) for x in (-146, 146)]]), 0, 0)
    for s_, h_ in ((-1, 214), (1, 240)): b(rend(logis_eau(h=h_), 240, 400, peint=[lambda im, ox, oy, g=s_+2: eau_logis(im, ox, oy, g=g)]), s_*238, -2)
    p = lambda q, x, z, y: met(y, (q := perce(q)), OX+x-q.width//2, OY-z-q.height+2)
    p(bouche(32, 32), -238, 338, -201); p(bouche(32, 32), 238, 364, -201)
    for x, y, z, w_, h_ in ((-238, -1.9, 344, 32, 86), (238, -1.9, 370, 32, 86)): q = chute(w_, h_); met(y, q, OX+x-20-w_//2, OY-z-4)
    from multiprocessing import Pool
    K = sorted({q[2] for q in C if isinstance(q[2], tuple)})
    with Pool(4) as P_: T = dict(zip(K, P_.map(roc_, K, chunksize=4)))
    for _, _, im, x, y in sorted(C, key=lambda q: q[:2]):
        if isinstance(im, tuple):
            im, cx, cy = T[im]; x, y = OX+x-cx, OY+y-cy
        x, y = round(x), round(y); B = (max(0, -x), max(0, -y), min(im.width, W-x), min(im.height, H-y))
        if B[2] > B[0] and B[3] > B[1]: I.alpha_composite(im.crop(B), (max(0, x), max(0, y)))
    return I, OX, OY
FICHIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'batiments', 'chateau-montagnes.png')
def prete():
    """le château déjà dessiné : le relire est bien plus vite que le refaire"""
    im = Image.open(FICHIER); im.load(); x, y = map(int, im.text['pied'].split(',')); return im.convert('RGBA'), x, y
if __name__ == '__main__':      # python3 trone.py : le château, rangé ; avec un nom : une vue sur fond d'herbe
    from PIL import PngImagePlugin as PP
    im, x, y = chateau(); B = im.getbbox(); im = im.crop(B); t = PP.PngInfo(); t.add_text('pied', f'{x-B[0]},{y-B[1]}'); im.save(FICHIER, pnginfo=t, optimize=True)
    if sys.argv[1:]: I = Image.new('RGBA', im.size, (70, 104, 52, 255)); I.alpha_composite(im); I.convert('RGB').save(sys.argv[1])
