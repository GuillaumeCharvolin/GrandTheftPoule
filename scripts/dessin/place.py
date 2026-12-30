"""Le sol d'une place : pas une route, un ouvrage (R, 28/12 : « essaie d'améliorer la place du marché au lieu d'être juste une route tier 3 classique »).
Tout part du centre : un soleil de pierre et de brique, des rangs de pavés qui tournent autour, des rayons vers les entrées, une bordure taillée. Les deux matières sont celles des murs du royaume (`briques.MURS`) : une place dit chez qui on est.
python3 place.py out.png [royaume] : le sol seul ; python3 place.py marche out.png : un jour de marché, sur l'île"""
import sys; sys.dont_write_bytecode = True
import functools, math
import numpy as np
from PIL import Image
import briques as BR
APLATI = .86      # un rond au sol, vu comme la margelle d'un puits : un peu plus large que haut
PAVES = {'plaines': '40382e 5c5244 746856 8a7d68 a0937c b6a98f', 'port': '34343e 4c4e5a 646874 7c818c 949aa4 b0b6be', 'montagnes': '2c323e 444c5a 5c6674 76808c 909aa4 aeb8c0', 'guilde': '3a3024 564836 70604a 887658 a08c6a b8a482'}
hx = lambda t: np.array([[int(q[i:i+2], 16) for i in (0, 2, 4)] for q in t.split()], float)
def tire(*k):
    """un hasard fixe, pour chaque pierre"""
    n = np.zeros_like(np.asarray(k[0], float)); f = 1.
    for q in k: n = n+np.asarray(q, float)*(12.9898*f); f *= 6.0513
    v = np.sin(n+4.1)*43758.5453; return v-np.floor(v)
def taille(im, m, ident, T, base, ecart=1, joint=0, eclat=1.):
    """des pierres taillées : chacune son ton (tiré), son bord au jour en haut et à droite, à l'ombre en bas et à gauche, un joint d'un pixel"""
    g = lambda dy, dx: np.roll(ident, (dy, dx), (0, 1)) != ident; mg = lambda dy, dx: ~np.roll(m, (dy, dx), (0, 1))
    j = m & (g(1, 0) | g(0, -1)); hd = m & ~j & (np.roll(j, 1, 0) | np.roll(j, -1, 1)); bg = m & ~j & ~hd & (g(-1, 0) | g(0, 1)); v = tire(ident); t = base+np.where(v > .87, ecart, np.where(v < .24, -ecart, 0)); u = tire(ident, 7)
    Y, X = np.mgrid[:m.shape[0], :m.shape[1]]; k = t+np.where(hd & (u < eclat), 1, 0)-np.where(bg, 1, 0); usure = (tire(ident, X//3, Y//2) > .965) & ~hd & ~bg & ~j; k = np.where(usure, t-1, k); k = np.where(j, joint, k); im[m] = T[np.clip(k, 0, len(T)-1)][m]
PALIER = 3      # à quel niveau on dessine les marchés : 1 de la terre battue, 2 des pavés, 3 l'ouvrage du royaume (« la pierre, le bois, le fer » de tout l'île)
CHEZ = {'trone': 'montagnes', 'seuil': 'montagnes', 'ile_m': 'montagnes', 'roi': 'plaines', 'honneur': 'plaines', 'jardin': 'plaines', 'sable': 'plaines', 'allee': 'plaines', 'terrasse': 'plaines', 'entree': 'plaines', 'pas': 'plaines'}      # le parvis du trône est chez le roi des montagnes
def marge(pays, dx, dy, rr):
    """la forme d'une place (dx, dy : à combien des bords) : ronde aux angles ; dans les montagnes, coupée d'équerre ; à la guilde, en alvéole"""
    d = np.minimum(dx, dy)
    if pays in ('seuil', 'sable', 'honneur', 'jardin', 'allee', 'terrasse', 'entree', 'pas'): return d
    if pays == 'roi': return np.minimum(d, (dx+dy-26)*.707)
    if pays in ('montagnes', 'trone'): return np.minimum(d, (dx+dy-52)*.707)
    if pays == 'guilde': return np.minimum(d, dx*.866+dy*.5-58)
    return np.minimum(d, np.where((dx < rr) & (dy < rr), rr-np.hypot(rr-dx, rr-dy), 1e3))
def tons_(pays):
    """la brique du royaume (six tons) et sa pierre claire (sept)"""
    br, pi = BR.MURS[CHEZ.get(pays, pays)]; C = np.array(pi, float); return np.array(br[:6], float), np.vstack([C[0]*.8, C[0], (C[0]+C[1])/2, C[1], (C[1]+C[2])/2, C[2], C[3]])
def pose(im, m, cx, cy, pays='plaines', cadre=None):
    """le sol d'une place : chaque royaume le sien. im : l'image (h, l, 3 ou 4) ; m : la place ; (cx, cy) : son cœur ; cadre : ses quatre bords"""
    f = {'plaines': soleil, 'montagnes': tapis, 'port': ecailles, 'guilde': change, 'trone': parvis, 'seuil': devant_trone}.get(pays) or getattr(__import__('cour_du_roi'), 'sol_'+pays)
    if PALIER < 3 and pays not in CHEZ: f = terre if PALIER == 1 else galets
    return f(im, m, cx, cy, pays, cadre)
PUITS = {'port': 138}; ROND = {'port': 100}      # aux deux premiers niveaux, le puits est au cœur de la place ; au port, sur la terre, pas sur les planches, dans l'axe de la rue du quai (son rond de pavés y est plus petit)
# au premier niveau, des pas de pierre : du puits à chaque VRAIE entrée de la place, et nulle part ailleurs (R, 28/12 : « enlever ce morceau de chemin qui ne va nulle part ») ; en pixels depuis le cœur, le puits en 0, -6
ALLEES = {'la place de la guilde': ('-46,-34 -92,-74 -150,-85 -400,-85', '46,-34 92,-74 150,-85 400,-85', '0,54 0,280'),
          'la place des plaines': ('-62,-26 -150,-70 -260,-84 -424,-82', '-40,-50 -120,-150 -236,-250 -290,-360 -328,-484', '-44,40 -130,128 -218,220 -232,330 -262,420 -276,484', '46,38 132,120 214,214 222,330 246,420 260,484'),
          'la place du port': ('138,-64 138,-200 140,-480', '190,-44 262,-128 330,-166 440,-174', '146,54 178,150 226,260 268,356 340,396 440,404'),
          "le marché des montagnes, à l'est du pont": ('0,-64 14,-130 60,-176 74,-222', '-26,46 -70,96 -150,114 -363,116', '26,46 70,96 150,116 420,126 677,118', '-206,116 -272,150 -294,231'),
          "le marché des montagnes, à l'ouest du pont": ('0,-64 -14,-130 -60,-176 -74,-222', '26,46 70,96 150,114 363,116', '-26,46 -70,96 -150,116 -420,130 -677,144', '232,116 298,150 320,231', '-360,126 -428,154 -452,231')}
def allees(nom, cx, cy):
    """le tracé de chaque allée, adouci (deux coins coupés à chaque passage)"""
    L = []
    for t in ALLEES.get(nom, ()):
        P = [tuple(map(float, q.split(','))) for q in t.split()]
        for _ in range(3): P = [P[0], *[(a[0]*(1-u)+b[0]*u, a[1]*(1-u)+b[1]*u) for a, b in zip(P, P[1:]) for u in (.25, .75)], P[-1]]
        L.append([(x+cx, y+cy) for x, y in P])
    return L
def suivi(X, Y, P):
    """pour chaque pixel : à combien de l'allée, de quel côté, et à quelle longueur"""
    D = np.full(X.shape, 1e9); S = np.zeros(X.shape); long = 0
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        l = math.hypot(x1-x0, y1-y0) or 1; ux, uy = (x1-x0)/l, (y1-y0)/l; u = np.clip((X-x0)*ux+(Y-y0)*uy, 0, l); d = np.hypot(X-x0-u*ux, Y-y0-u*uy); g = np.sign((X-x0)*uy-(Y-y0)*ux); v = d < np.abs(D); D = np.where(v, d*np.where(g == 0, 1, g), D); S = np.where(v, long+u, S); long += l
    return D, S
def terre(im, m, cx, cy, pays, cadre):
    """niveau 1 : de la terre battue, plus claire là où l'on marche, un rond de pierres plates autour du puits"""
    from pave import ecart
    import sols as SO
    o = im[..., :3].astype(float); h, w = m.shape; Y, X = np.mgrid[:h, :w].astype(int); E = ecart(m, 80); cx = cx+PUITS.get(pays, 0); cy = cy-6; t = np.array(SO.matiere('chemin'))[..., :3].astype(float); n = np.array(SO.bru(35, 60)); n2 = np.array(SO.cel(43, 26, .5)); N = lambda q: q[Y % q.shape[0], X % q.shape[1]]
    o[m] = t[Y % 256, X % 256][m]; q = np.hypot(X-cx, (Y-cy)/APLATI); use = np.zeros(m.shape)
    for _, sens, x, y in __import__('plan').COEURS[NOM_[0]][3] if NOM_[0] else (): use = np.maximum(use, 1-np.hypot((X-(cx-PUITS.get(pays, 0))-x-sens*30)/95, (Y-cy-6-y-(24 if not sens else -8))/34))      # devant chaque étal, la terre est tassée
    use = np.maximum(use, 1-np.abs(q-84)/62); herbe_ = np.array(SO.matiere('herbe'))[..., :3].astype(float); A_ = [suivi(X, Y, p) for p in allees(NOM_[0], cx-PUITS.get(pays, 0), cy+6)]; pas_ = np.min([np.abs(d) for d, _ in A_]+[np.full(m.shape, 999.)], 0); g_ = N(np.array(SO.cel(71, 30, .5)))*.9+N(n2)*.5-use*3-np.clip((90-pas_)/40, 0, 3)-np.clip((E-16)/34, 0, 3)      # près des bords, là où personne ne passe, l'herbe tient encore, par plaques
    z = m & (g_ > .42); o[z] = herbe_[Y % 256, X % 256][z]*.96; b = z & ~np.roll(z, -2, 0); o[b] = o[b]*.72; b = m & ~z & np.roll(z, 2, 0); o[b] *= .84
    u = np.where(z, 0, use+N(n)*.22+N(n2)*.12); z = m & (u > .42); o[z] = np.minimum(255, o[z]*1.09); z = m & (u < -.55) & (E > 8); o[z] *= .94
    P = hx(PAVES[pays]); nb = 13
    for r0, r1, nb, dec in ((34, 47, 13, 0), (48, 60, 17, .4)):      # des pierres plates, pas toutes jointes
        a_ = (np.arctan2(Y-cy, X-cx)/(2*math.pi)+.5)*nb+dec; k = np.floor(a_); f = a_-k; z = m & (q >= r0+tire(k, r0)*2) & (q < r1-tire(k, r0, 2)*2) & (f > .07) & (f < .93) & (tire(k, r0, 5) > (.0 if r0 < 40 else .3)); taille(o, z, 3e4+r0*100+k, P, 3, 1, 1); b = z & ~np.roll(z, -1, 0); o[b] = P[0]
    pris = q < 62      # des pas de pierre, par deux, jamais tout à fait en rang ; là où deux allées se rejoignent, la première garde ses pierres
    for a, (d, l) in enumerate(A_):
        k = np.floor(l/22); no = 7e4+a*1000+k*2; dec = tire(k+a*50, 3)*8-4
        for q_ in (-1, 1):
            z = (((l-(k+.5)*22-q_*3)/9.2)**4+((d-dec-q_*10)/8.6)**4 < 1) & (tire(no+q_, 8) > .16); z &= ~np.isin(k, np.unique(k[z & (pris | ~m | (E <= 6))])); taille(o, z, no+(q_ > 0), P, 3, 1, 1); b = z & ~np.roll(z, -1, 0); o[b] = P[0]      # une pierre est entière, ou n'est pas là
        pris = pris | (np.abs(d) < 27)
    b = m & (E < 2); o[b] *= .72; b = m & (E >= 2) & (E < 5+N(n)*3); o[b] *= .87; im[m, :3] = np.clip(o[m], 0, 255).astype(im.dtype); return im
def galets(im, m, cx, cy, pays, cadre):
    """niveau 2 : des pavés du pays posés en rangs, un rond autour du puits, une bordure de pierres longues ; l'ouvrage du niveau 3 se devine"""
    from pave import ecart
    o = im[..., :3].astype(float); h, w = m.shape; Y, X = np.mgrid[:h, :w].astype(float); E = ecart(m, 40); P = hx(PAVES[pays]); B, C = tons_(pays); x0, y0, x1, y1 = cadre; X0 = cx; cx = cx+PUITS.get(pays, 0); cy = cy-6
    import sols as SO
    J = np.vstack([hx('3a2f22')[0]*.4+P[0]*.6, P[1:]]); n = np.array(SO.cel(43, 26, .5)); n = n[(Y.astype(int)//2) % n.shape[0], (X.astype(int)//2) % n.shape[1]]; j = np.floor((Y-y0)/17); l = 22+np.floor(tire(j, 3)*4)*3; i = np.floor((X-x0+tire(j)*l)/l); ident = j*900+i; x_, y_ = x0+(i+.5)*l-tire(j)*l, y0+(j+.5)*17; g = np.sin(x_/61+np.sin(y_/47)*1.3)+np.sin(y_/53+x_/139)+tire(ident, 6)*.9-.45; taille(o, m, ident, J, np.where(g > .75, 4, np.where(g < -.95, 2, 3)), 0)      # des plages plus claires, là où l'on passe : pierre par pierre
    q = np.hypot(X-cx, (Y-cy)/APLATI); R_ = ROND.get(pays, 112); z = m & (q < R_); ib = np.floor(q/13); nb = np.maximum(8, np.round(2*math.pi*(ib+.5)*13/19)); taille(o, z, 4e6+ib*500+np.floor(np.mod((np.arctan2(Y-cy, X-cx)/(2*math.pi)+.5)*nb+tire(ib)*3, nb)), J, 4, 1); z = m & (q >= R_-12) & (q < R_+2); taille(o, z, 5e6+np.floor((np.arctan2(Y-cy, X-cx)/(2*math.pi)+.5)*28), P, 4, 1, 0)
    L = tourne(m, cadre) if pays in ('plaines', 'port') else long_(m, cadre)
    quai = (X-X0+1 >= 0) & (X-X0+1 < 15) if pays == 'port' else np.zeros(m.shape, bool); z = m & ((E < 15) | quai); taille(o, z, 13e5+np.floor(np.where(quai & (E >= 15), Y+4e3, L)/27), P, 4, 1, 0); im[m, :3] = np.clip(o[m], 0, 255).astype(im.dtype); return im
def long_(m, cadre):
    """le long du bord d'une place aux angles coupés : chaque côté compte ses pierres depuis son milieu"""
    x0, y0, x1, y1 = cadre; Y, X = np.mgrid[:m.shape[0], :m.shape[1]]; ex, ey = np.minimum(X-x0, x1-X), np.minimum(Y-y0, y1-Y); return np.where(ex < ey, Y-(y0+y1)/2+9000, X-(x0+x1)/2+3000)
NOM_ = [None]      # la place qu'on est en train de dessiner (pour savoir où sont ses étals)
def tapis(im, m, cx, cy, pays, cadre):
    """les montagnes, où l'on tisse : un tapis de pierre. Des dalles en rangs, un chemin de losanges d'un bout à l'autre (il passe le pont et repart en face), une frise de sommets tout autour, et huit sommets autour de l'ours"""
    k = monts(im, m, cx, cy, pays, cadre); k.dalles(); k.losanges(cadre[3]-115); k.octogone(cx, cy, (6,)); k.bordure(); return k.fin()      # aucun sommet derrière la tête de l'ours : il lui ferait un chapeau
def parvis(im, m, cx, cy, pays, cadre):
    """le parvis du trône, entre les deux ponts : le tapis des marchés passe d'un pont à l'autre, un second descend du grand escalier ; à leur croisée, huit sommets autour d'une patte d'ours"""
    k = monts(im, m, cx, cy, pays, cadre); k.dalles(); k.losanges(cy, 2); k.allee(cx, 190, cy-58); k.octogone(cx, cy); k.patte(cx, cy); k.bordure(); return k.fin()
def devant_trone(im, m, cx, cy, pays, cadre):
    """devant la grande porte du château des montagnes, en haut de l'escalier : les dalles et l'allée du parvis"""
    k = monts(im, m, cx, cy, pays, cadre); k.dalles(); k.allee(cx, 190, cadre[3]+40); k.bordure(); return k.fin()
def seuil(im, x0, y0, x1, y1, pays):
    """entre la dernière marche d'un escalier et la place : un rang de longues pierres, pas un brin d'herbe"""
    if y1 <= y0 or x1 <= x0: return
    o = im[y0:y1, x0:x1, :3].astype(float); Y, X = np.mgrid[y0:y1, x0:x1].astype(float); taille(o, np.ones(o.shape[:2], bool), 77e4+np.floor((X-x0)/34), hx(PAVES[CHEZ.get(pays, pays)]), 3, 1, 1); im[y0:y1, x0:x1, :3] = np.clip(o, 0, 255).astype(im.dtype)
class monts:
    """le sol des montagnes, pièce par pièce"""
    def __init__(s, im, m, cx, cy, pays, cadre):
        from pave import ecart
        s.im, s.m, s.cx, s.cy, s.cadre = im, m, cx, cy, cadre; s.o = im[..., :3].astype(float); s.Y, s.X = np.mgrid[:m.shape[0], :m.shape[1]].astype(float); s.E = ecart(m, 60); s.P = hx(PAVES['montagnes']); s.B, s.C = tons_(pays)
    def fin(s): s.im[s.m, :3] = np.clip(s.o[s.m], 0, 255).astype(s.im.dtype); return s.im
    def dalles(s): x0, y0, _, _ = s.cadre; j = np.floor((s.Y-y0)/23); l = 40+np.floor(tire(j, 3)*3)*8; i = np.floor((s.X-x0+tire(j)*l)/l); taille(s.o, s.m, j*500+i, s.P, 3)      # le champ : des dalles larges, en rangs réguliers
    def losanges(s, yc, n=0):
        """n : le nombre de losanges de chaque côté, quand un motif tient le milieu (toujours des losanges entiers)"""
        o, m, X, Y, P, B, C = s.o, s.m, s.X, s.Y, s.P, s.B, s.C; x0, _, x1, _ = s.cadre
        v = Y-yc; l_ = x1-x0-72; pas = l_/round(l_/84); no = np.floor((X-x0-36)/pas); u = X-x0-36-(no+.5)*pas
        if n: pas = ((x1-x0)/2-36-124)/n; g_ = X < s.cx; w = np.where(g_, X-x0-36, x1-36-X); no = np.floor(w/pas); u = (w-(no+.5)*pas)*np.where(g_, 1, -1); no += np.where(g_, 0, 40)
        L = np.abs(u)/(pas/2)+np.abs(v)/40; z = m & (np.abs(v) < 40); taille(o, z, 2e5+no*8+(u > 0)*2+(v > 0), P, 4, 0); g = z & (L < .94); taille(o, g, 3e5+no*8+(u > 0)*2+(v > 0), C, 5, 0, 1)
        g = z & (L < .56); taille(o, g, 4e5+no*40+np.floor((v+40)/9)*2+(u+np.mod(np.floor((v+40)/9), 2)*6 > 0), B, 4, 1, 1); g = z & (L < .2); o[g] = np.where((u-v > 0)[..., None], C[6], C[4])[g]
        for a in (40, 49): z = m & (np.abs(v) >= a) & (np.abs(v) < a+9); taille(o, z, 5e5+a*1000+(v > 0)*500+np.floor((X-x0)/(15 if a == 40 else 30)), B if a == 40 else C, 4 if a == 40 else 5, 1, 1)
    def allee(s, x, l, bas):
        """l'allée du grand escalier : de larges dalles claires entre deux filets de brique"""
        u = s.X-x; h = s.m & (s.Y < bas); z = h & (np.abs(u) < l); j = np.floor((s.Y-s.cadre[1])/29); i = np.floor((u+400+np.mod(j, 2)*31)/62); taille(s.o, z, 8e5+j*90+i, s.C, 4, 1, 1)
        for a, b, T, n in ((l, l+9, s.B, 14), (l+9, l+18, s.C, 27)): z = h & (np.abs(u) >= a) & (np.abs(u) < b); taille(s.o, z, 9e5+a*1000+(u > 0)*400+np.floor((s.Y-s.cadre[1])/n), T, 4 if n == 14 else 5, 1, 1)
    def octogone(s, cx, cy, sans=()):
        """huit sommets sur un fond de brique, dans un octogone de pierre claire"""
        o, m, P, B, C = s.o, s.m, s.P, s.B, s.C; dx, dy = s.X-cx, (s.Y-cy)/.8; q = np.maximum(np.maximum(np.abs(dx), np.abs(dy)), (np.abs(dx)+np.abs(dy))*.7071); an = np.mod(np.arctan2(dy, dx)/(2*math.pi)*8+.5, 8); k = np.floor(an); f = an-k-.5; cote = np.tan(f*2*math.pi/8)*q
        z = m & (q < 124); o[z] = B[2][None]; ib = np.floor(q/9); g = z & (q < 108); taille(o, g, 6e5+ib*500+k*60+np.floor((cote+200+np.mod(ib, 2)*7)/15), B, 3, 1, 1)
        p = g & ~np.isin(k, sans) & (q > 60) & (np.abs(cote) < (106-q)*.62); s_ = p & (q > 88-np.abs(np.mod(cote, 8)-4)*1.6); o[p] = np.where((f > 0)[..., None], P[4], P[2])[p]; o[s_] = np.where((f > 0)[..., None], C[6], C[4])[s_]; b = p & ~(np.roll(p, 1, 0) & np.roll(p, -1, 0) & np.roll(p, 1, 1) & np.roll(p, -1, 1)); o[b] = B[1]      # un versant au jour, l'autre à l'ombre, la neige en haut
        g = z & (q >= 108); taille(o, g, 7e5+k*60+np.floor((cote+200)/26), C, 5, 1, 1)
    def patte(s, cx, cy):
        """une patte d'ours, en pierre claire dans un disque de brique"""
        u, v = s.X-cx, (s.Y-cy)/.8; q = np.hypot(u, v); d = s.m & (q < 56); s.o[d] = s.B[3]; b = d & (q >= 47); taille(s.o, b, 65e4+np.floor((np.arctan2(v, u)/(2*math.pi)+.5)*18), s.C, 4, 1, 1); s.o[s.m & (np.abs(q-46.5) < 1)] = s.B[0]
        f = ((u/21)**2+((v-13)/15)**2 < 1) & ~((np.abs(u) < 7-(v-20)*.2) & (v > 25)); 
        for x, y, a, h in ((-26, -6, 7, 9), (-11, -19, 7.5, 10), (11, -19, 7.5, 10), (26, -6, 7, 9)): f |= ((u-x)/a)**2+((v-y)/h)**2 < 1
        f &= s.m; l = f & ~(np.roll(f, 2, 0) & np.roll(f, -1, 1)); s.o[np.roll(f, (1, -1), (0, 1)) & ~f & d] = s.B[0]; s.o[f] = s.C[4]; s.o[f & (tire(np.floor((s.X)/5), np.floor(s.Y/4)) > .82)] = s.C[3]; s.o[l] = s.C[6]
    def bordure(s):
        """de longues pierres, une frise de sommets, un filet de brique"""
        o, m, X, Y, E, P, B, C = s.o, s.m, s.X, s.Y, s.E, s.P, s.B, s.C; x0, y0, x1, y1 = s.cadre
        ex, ey = np.minimum(X-x0, x1-X), np.minimum(Y-y0, y1-Y); coin = (ex+ey-52)*.7071 < np.minimum(ex, ey); cote_ = ex < ey; lg = np.where(cote_, y1-y0, x1-x0); d = np.where(cote_, Y-y0, X-x0)-lg/2; k = np.floor((lg-132)/26); plein = np.where(coin, np.abs(ex-ey)*.7071 < 13, np.abs(d) < k*13); d = np.where(coin, (ex-ey)*.7071+13, d+np.mod(k, 2)*13)
        z = m & (E < 15); taille(o, z, 12e5+np.floor((d+4000)/32)+np.where(coin, 900+(X > s.cx)*40+(Y > s.cy)*80, cote_*400), C, 5, 1, 1); z = m & (E >= 15) & (E < 34); t = np.mod(d, 26)/13-1; pic = z & plein & (E-16 > np.abs(t)*17); o[z] = B[3]; o[z & ~pic & plein & (np.mod(np.floor(d), 26) == 0)] = B[2]      # des sommets entiers, un seul dans chaque angle
        o[pic] = np.where((t > 0)[..., None], P[5], P[3])[pic]; h_ = pic & (E < 23) & (E-16 > np.abs(t)*17+1); o[h_] = np.where((t > 0)[..., None], C[6], C[5])[h_]
        z = m & (E >= 15) & (E < 16.5); o[z] = B[1]; z = m & (E >= 34) & (E < 36); o[z] = B[1]
def change(im, m, cx, cy, pays, cadre):
    """la guilde : la place du Change. Le champ est en tomettes à six pans, comme un rayon de miel ; au milieu, un échiquier de pierre (la table où l'on comptait l'argent, le drap à carreaux des changeurs), d'où partent les allées ; tout autour, une frise d'oves : des œufs de pierre, la monnaie de l'île"""
    from pave import ecart
    o = im[..., :3].astype(float); h, w = m.shape; Y, X = np.mgrid[:h, :w].astype(float); E = ecart(m, 50); P = hx(PAVES[pays]); B, C = tons_(pays); x0, y0, x1, y1 = cadre; u, v = X-cx, Y-cy
    a = 19.; q_, r_ = (math.sqrt(3)/3*u-v/.86/3)/a, (2/3*v/.86)/a; s_ = -q_-r_; Q, R_, S_ = np.round(q_), np.round(r_), np.round(s_); dq, dr, ds = np.abs(Q-q_), np.abs(R_-r_), np.abs(S_-s_); Q = np.where((dq > dr) & (dq > ds), -R_-S_, Q); R_ = np.where(~((dq > dr) & (dq > ds)) & (dr > ds), -Q-S_, R_); ident = Q*700+R_; taille(o, m, ident, P, 3); z = m & (tire(ident, 9) > .84); taille(o, z, ident, B, 5, 1, 1)
    # l'échiquier et ses quatre allées
    ns = np.abs(u) < 89; eo = np.abs(v+85) < 36; R = (np.abs(u) < 191) & (v > -121) & (v < 221) | ns | eo; vy = (v+4)/.76; H = np.maximum(np.abs(vy), np.abs(vy)*.5+np.abs(u)*.866); e = ecart(R, 30)
    e = np.where(R, e, 0); i, j = np.floor((u+1020)/34), np.floor((v-20+870)/30); z = m & R; pair = np.mod(i+j, 2) == 0; cl = 2e6+i*200+j; taille(o, z & pair, cl, C, np.where(tire(cl, 4) > .82, 5, 4), 0, 1); taille(o, z & ~pair, cl, B, np.where(tire(cl, 4) > .8, 3, 4), 0, 1)
    hor = ~np.roll(R, 22, 0) | ~np.roll(R, -22, 0); l_ = np.where(hor, np.floor((u+4000)/30)+3000, np.floor((v+4000)/27)+6000); z = m & R & (e < 14) & (E > 40); taille(o, z, 3e6+l_, C, 5, 1, 1); z = m & R & (e >= 14) & (e < 21) & (E > 40); l_ = np.where(hor, np.floor((u+4000)/14)+3000, np.floor((v+4000)/13)+6000); taille(o, z, 4e6+l_, B, 2, 1, 1)
    # autour de la balance : une alvéole de brique, une étoile à six pointes, un anneau de pierre
    an = np.mod(np.arctan2(vy, u)/(2*math.pi)*6, 6); k = np.floor(an); f = an-k-.5; cote = np.tan(f*2*math.pi/6)*H; z = m & (H < 128); ib = np.floor(H/10); taille(o, z, 5e6+ib*900+k*60+np.floor((cote+200+np.mod(ib, 2)*8)/17), B, 3, 1, 1)
    t_ = np.abs(np.mod(an+.5, 1)-.5); po = np.hypot(u, vy); x_, y_ = po*np.sin(t_*2*math.pi/6), po*np.cos(t_*2*math.pi/6); p = z & (H < 112) & (x_ < (128-y_)*.42) & (H > 60); d = np.mod(an+.5, 1) > .5; jour = np.where(np.isin(np.floor(np.mod(an+.5, 6)), (0, 4, 5)), d, ~d); o[p] = np.where(jour[..., None], C[6], C[4])[p]; b = p & ~(np.roll(p, 1, 0) & np.roll(p, -1, 0) & np.roll(p, 1, 1) & np.roll(p, -1, 1)); o[b] = B[0]; z = m & (H >= 112) & (H < 128); taille(o, z, 6e6+k*60+np.floor((cote+200)/27), C, 5, 1, 1)
    # la bordure : de longues pierres, la frise d'oves, un filet
    ex, ey = np.minimum(X-x0, x1-X), np.minimum(Y-y0, y1-Y); c_ = ex*.866+ey*.5-58; coin = c_ < np.minimum(ex, ey); cv = (ex < ey) & ~coin; g = np.where(coin, ey*.866-ex*.5-33.5, np.where(cv, Y-(y0+y1)/2, X-(x0+x1)/2)); lg = np.where(coin, 134-34, np.where(cv, y1-y0-232-14, x1-x0-134-26)); n = np.floor(lg/21); plein = np.abs(g) < n*10.5; no = np.mod(g+np.mod(n, 2)*10.5, 21)-10.5
    z = m & (E < 16); taille(o, z, 7e6+np.floor((g+4000)/31)+np.where(coin, 900+(X > cx)*40+(Y > cy)*80, cv*400), C, 5, 1, 1); z = m & (E >= 16) & (E < 38); o[z] = B[1]; ov = (no/6.6)**2+((E-27)/8.6)**2; lum = np.where(cv, np.where(X > cx, -1, 1)*(E-27)*.5-no*0, 0)+np.where(coin | ~cv, (E-27)*np.where(Y > cy, 1, -1)*-.6, 0); lum = lum+np.where(cv, -no*.5*1, no*.5)
    oe = z & plein & (ov < 1); o[oe] = hx('a89c84 d2c8b0 f0ead8')[np.where(lum > 2.4, 2, np.where(lum > -2.2, 1, 0))][oe]; b = z & plein & (ov >= 1) & (ov < 1.42); o[b] = B[0]; da = z & plein & (np.abs(np.abs(no)-10.5) < 1.6) & (np.abs(E-27) < 6-np.abs(np.abs(no)-10.5)*2); o[da] = B[4]
    z = m & (E >= 16) & (E < 17.5) | m & (E >= 36.5) & (E < 38); o[z] = B[0]; z = m & (E >= 38) & (E < 45); taille(o, z, 8e6+np.floor((g+4000)/15)+cv*700+coin*1500, C, 3, 1, 1); im[m, :3] = np.clip(o[m], 0, 255).astype(im.dtype); return im
def ecailles(im, m, cx, cy, pays, cadre):
    """le port : des pavés posés en écailles de poisson, chacune en éventail autour de son pied ; au bord, la margelle du quai. La rose des vents est à part (`rose`) : elle avance sur les planches"""
    from pave import ecart
    o = im[..., :3].astype(float); h, w = m.shape; Y, X = np.mgrid[:h, :w].astype(float); E = ecart(m, 40); P = hx(PAVES[pays]); B, C = tons_(pays); W_, H_ = 92, 42; best = np.full(m.shape, -1e9); idn = np.zeros(m.shape); q = np.zeros(m.shape); an = np.zeros(m.shape)
    for dj in range(-1, 4):
        j = np.floor((Y-cy)/H_)+dj; dec = np.mod(j, 2)*W_/2; i = np.floor((X-cx+dec)/W_+.5); ux, uy = X-cx+dec-i*W_, (Y-cy-j*H_)/APLATI; d = np.hypot(ux, uy); ok = (d < W_*.56) & (j > best); best = np.where(ok, j, best); idn = np.where(ok, j*500+i, idn); q = np.where(ok, d, q); an = np.where(ok, np.arctan2(uy, ux), an)
    R_ = W_*.56; r_ = np.floor((R_-q)/11.5); n = np.maximum(3, np.round(math.pi*2*(R_-(r_+.5)*11.5)/19)); ident = (idn+3e4)*40000+r_*400+np.floor((an/(2*math.pi)+.5)*n); u = tire(idn, 2); base = np.where(r_ == 0, 4, np.where(u > .72, 3, np.where(u < .24, 2, 2+(r_ == 1)))); taille(o, m, ident, P, base, 1)
    v = m & (r_ >= 1) & (tire(idn, 5) > .86); taille(o, v, ident, B, 4, 1, 1)      # de loin en loin, une écaille violette
    b = m & (np.roll(idn, 1, 0) != idn) | m & (np.roll(idn, 1, 1) != idn); o[b] = P[0]
    L = tourne(m, cadre); u = X-cx+1; quai = (u >= 0) & (u < 26); z = m & ((E < 26) & (E >= 17) | quai); taille(o, z, 12e5+np.floor(np.where(quai, Y+4e3, L)/14), B, 4, 1, 1); quai = (u >= 0) & (u < 17); z = m & ((E < 17) | quai); taille(o, z, 13e5+np.floor(np.where(quai & (E >= 17), Y+4e3, L)/30), C, 4, 1, 1); im[m, :3] = np.clip(o[m], 0, 255).astype(im.dtype); return im      # au bord des planches aussi, la margelle
@functools.lru_cache(None)
def rose(bord=0):
    """la rose des vents du port : un rond de pierre sous la fontaine, moitié sur le quai, moitié sur les planches (bord : où finissent les planches, à partir de son milieu)"""
    R = 160; h, w = 2*R+4, 2*R+4; Y, X = np.mgrid[:h, :w].astype(float); c = R+2; dx, dy = X-c, (Y-c)/APLATI; q = np.hypot(dx, dy); an = np.arctan2(dx, -dy); P = hx(PAVES['port']); B, C = tons_('port'); a = np.zeros((h, w, 4)); m = q < R; o = a[..., :3]
    ib = np.floor(q/10); nb = np.maximum(8, np.round(2*math.pi*(ib+.5)*10/17)); t = (an/(2*math.pi)+.5); taille(o, m, 1e5+ib*1000+np.floor(np.mod(t*nb+np.mod(ib, 2)*.5, nb)), B, 4, 1, 1)
    for n, dec, portee, l, T in ((4, .5, 112, 30, C), (4, 0, 136, 33, C)):      # les quatre petites pointes, puis les quatre grandes : le nord, le sud, l'est, l'ouest
        s_ = t*n+dec; f = np.abs(np.mod(s_+.5, 1)-.5)*2*math.pi/n; x_, y_ = q*np.sin(f), q*np.cos(f); g = m & (y_ > 0) & (x_ < l*(portee-y_)/(portee-46)) & (y_ > 46) & (y_ < portee) | m & (q <= 52); cote = np.mod(s_+.5, 1) > .5; o[g] = np.where(cote[..., None], T[6], T[4])[g] if portee > 130 else np.where(cote[..., None], P[4], P[2])[g]; b = g & ~(np.roll(g, 1, 0) & np.roll(g, -1, 0) & np.roll(g, 1, 1) & np.roll(g, -1, 1)); o[b] = B[0]; o[g & ~b & (np.mod(np.floor(y_), 26) == 8)] = T[3] if portee > 130 else P[1]
    for r0, r1, l, T, b in ((139, 145, 11, B, 5), (145, R, 27, C, 5)): z = m & (q >= r0) & (q < r1); nb = round(2*math.pi*(r0+r1)/2/l); taille(o, z, 9e5+r0*100+np.floor(t*nb), T, b, 1, 1)
    d = m & (q >= 148) & (q < 157) & (np.abs(np.mod(t*32+.5, 1)-.5) < .11); o[d] = B[3]      # la graduation
    a[m, 3] = 255; bois = X-c < bord; k = bois & (q < R+1.4) & (q >= R); a[k] = (0, 0, 0, 255); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), c, c
def soleil(im, m, cx, cy, pays='plaines', cadre=None, rayons=8, R=(76, 150)):
    """im : l'image (h, l, 3 ou 4) ; m : la place ; (cx, cy) : son cœur ; cadre : ses quatre bords"""
    from pave import ecart
    o = im[..., :3].astype(float); h, w = m.shape; Y, X = np.mgrid[:h, :w].astype(float); dx, dy = X-cx, (Y-cy)/APLATI; q = np.hypot(dx, dy); an = np.arctan2(dy, dx); E = ecart(m, 40)
    P = hx(PAVES[pays]); B, C = tons_(pays)
    # les rangs de pavés, qui tournent autour du cœur
    H = 15; i = np.floor(q/H); n = np.maximum(8, np.round(2*math.pi*(i+.5)*H/21)); t = (an/(2*math.pi)+.5)*n+tire(i)*7; k = np.floor(t); ident = i*1000+np.mod(k, n); champ = m & (q >= R[1]); taille(o, champ, ident, P, 3)
    # un anneau à mi-chemin : un rang de brique, un rang de pierre claire
    def anneau(r0, r1, T, base, l, graine, ec=1): nb = round(2*math.pi*(r0+r1)/2/l); z = m & (q >= r0) & (q < r1); taille(o, z, graine+np.floor((an/(2*math.pi)+.5)*nb), T, base, ec, 1)
    for r0 in (285,): anneau(r0, r0+9, B, 4, 13, 5e5+r0); anneau(r0+9, r0+21, C, 4, 24, 6e5+r0)
    # les rayons : de la pierre claire, posée en long, entre deux filets de brique
    for a in range(rayons):
        w_ = 2*math.pi*a/rayons+(math.pi/rayons if rayons % 4 else 0); ux, uy = math.cos(w_), math.sin(w_); d, l = dx*uy-dy*ux, dx*ux+dy*uy; z = m & (l > R[1]) & (np.abs(d) < 13) & ~((q >= 285) & (q < 306))
        f = z & (np.abs(d) >= 8); taille(o, f, 7e5+a*4000+np.floor(l/13)*2+(d > 0), B, 4, 1, 1); z &= np.abs(d) < 8; taille(o, z, 8e5+a*4000+np.floor(l/22+(d > 0)*.5)*2+(d > 0), C, 4, 1, 1)
    # le soleil, au cœur : des pointes claires sur un fond de brique, deux longueurs qui alternent
    s = m & (q < R[1]); n = 16; f = np.abs(np.mod(an/(2*math.pi)*n+.5, 1)-.5)*2; grand = np.mod(np.floor(an/(2*math.pi)*n+.5), 2) == 1; portee = np.where(grand, 128, 104); pointe = s & (q < portee-(portee-R[0]+6)*f*1.0)
    ib = np.floor(q/9); nb = np.round(2*math.pi*(ib+.5)*9/15); taille(o, s & ~pointe, 9e5+ib*1000+np.floor((an/(2*math.pi)+.5)*nb+np.mod(ib, 2)*.5), B, 4, 1, 1)
    cote = np.mod(an/(2*math.pi)*n+.5, 1) > .5; o[pointe] = C[np.where(cote, 6, 4)][pointe]; j = pointe & (np.mod(np.floor(q), 22) == 5); o[j] = C[3]      # chaque pointe a une face au jour, l'autre à l'ombre : elle est taillée en biseau
    b_ = pointe & ~(np.roll(pointe, 1, 0) & np.roll(pointe, -1, 0) & np.roll(pointe, 1, 1) & np.roll(pointe, -1, 1)); o[b_] = B[1]; anneau(132, 150, C, 5, 26, 95e4)
    # la bordure : un rang de brique, puis de longues pierres taillées
    L = tourne(m, cadre); z = m & (E < 26) & (E >= 17); taille(o, z, 12e5+np.floor(L/14), B, 4, 1, 1); z = m & (E < 17); taille(o, z, 13e5+np.floor(L/30), C, 4, 1, 1)
    im[m, :3] = np.clip(o[m], 0, 255).astype(im.dtype); return im
def tourne(m, cadre):
    """la distance parcourue le long du bord de la place, pour y ranger ses pierres"""
    x0, y0, x1, y1 = cadre; Y, X = np.mgrid[:m.shape[0], :m.shape[1]]; r = RAYON; px, py = np.clip(X, x0+r, x1-r), np.clip(Y, y0+r, y1-r); a = np.arctan2(Y-py, X-px); l, h = x1-x0-2*r, y1-y0-2*r; q = r*math.pi/2; droite, bas, gauche, haut = (X > x1-r) & (Y > y0+r) & (Y < y1-r), (Y > y1-r) & (X > x0+r) & (X < x1-r), (X < x0+r) & (Y > y0+r) & (Y < y1-r), (Y < y0+r) & (X > x0+r) & (X < x1-r)
    L = np.zeros(m.shape); L[droite] = (Y-y0-r)[droite]; c = (X >= x1-r) & (Y >= y1-r); L[c] = h+(a*r)[c]; L[bas] = (h+q+x1-r-X)[bas]; c = (X <= x0+r) & (Y >= y1-r); L[c] = h+q+l+((a-math.pi/2)*r)[c]; L[gauche] = (h+2*q+l+y1-r-Y)[gauche]; c = (X <= x0+r) & (Y <= y0+r); L[c] = 2*h+2*q+l+(np.mod(a-math.pi, 2*math.pi)*r)[c]; L[haut] = (2*h+3*q+l+X-x0-r)[haut]; c = (X >= x1-r) & (Y <= y0+r); L[c] = 2*h+3*q+2*l+((a+math.pi/2)*r)[c]; return L
RAYON = 132
def forme(w, h, x0, y0, x1, y1, r=RAYON):
    Y, X = np.mgrid[:h, :w]; dx, dy = np.minimum(X-x0, x1-X), np.minimum(Y-y0, y1-Y); return (np.minimum(dx, dy) >= 0) & ((dx >= r) | (dy >= r) | (np.hypot(r-dx, r-dy) <= r))
from fontaines import fontaine      # le puits, au dernier niveau de la place
# ─── ce qui se tient dessus ───
def etals(nom, tier=None, qui={}, ferme=()):
    """les douze étals d'une place, dans l'ordre du plan : rend des (profondeur, dessin(image, X, Y)) ; X, Y : le cœur de la place dans l'image. qui : {le numéro de l'étal : (une personne ou None par place)} ; ferme : les étals dont personne ne tient de place. À la guilde, ils sont en dur (`marche.comptoir`)"""
    import marche as MC, dehors as DH, vie as VI
    out = []; met = lambda prof, f: out.append((prof, f)); tier = tier or PALIER; dur = __import__('plan').COEURS[nom][2] == 'guilde'
    for n, (camp, sens, x, y) in enumerate(__import__('plan').COEURS[nom][3]):
        etat = 'ferme' if n in ferme else 'ouvert'; G = qui.get(n, ()); tenus = tuple(int(k < len(G) and G[k] is not None) for k in range(tier))
        if not sens:
            f, ou, dz, prof = (MC.comptoir, MC.DUR[tier][1], 29, 24) if dur else (MC.etal, MC.TIERS[tier][1], 22, 26)
            met(y-prof, lambda I, X, Y, f=f, a=(tier, camp, etat, tenus, 'fond'), x=x, y=y: DH.dans(I, f(*a), X+x, Y+y)); met(y, lambda I, X, Y, f=f, a=(tier, camp, etat, tenus, 'devant'), x=x, y=y: DH.dans(I, f(*a), X+x, Y+y))
            for k, u in enumerate(ou):
                if tenus[k]: met(y-prof+2, lambda I, X, Y, i=G[k], camp=camp, x=x+u, y=y-dz: VI.pose_(I, X+x, Y+y, ('marchand', camp, i), 'S'))
            continue
        L, P = MC.L34[tier]
        for u in range(-66, L+66, 11):      # en biais, un étal n'a pas une seule profondeur : on le pose par tranches, et l'on passe devant l'une et derrière l'autre
            def tranche(I, X, Y, part='devant', a=(tier, camp, sens, etat, tenus), x=x, y=y, u=u, sens=sens):
                q, cx, y0 = MC.etal34(*a, part); g = cx+u if sens > 0 else cx-u-10; g0, g1 = max(0, g), min(q.width, g+11)
                if g1 > g0: DH.dans(I, (q.crop((g0, 0, g1, q.height)), cx-g0, y0), X+x, Y+y)
            met(y-min(max(u, 0), L)/2, tranche); met(y-(min(max(u, -33), L-33)+66)/2, functools.partial(tranche, part='fond'))
        for k, u in enumerate(P):      # derrière son panneau : un peu plus loin le long du comptoir, pour paraître juste au-dessus
            if tenus[k]: met(y-(u+44)/2, lambda I, X, Y, i=G[k], camp=camp, v='SE' if sens > 0 else 'SO', x=x+sens*(u-6), y=y-(u+44)//2: VI.pose_(I, X+x, Y+y, ('marchand', camp, i), v))
    return out
ESPECE = {'montagnes': lambda: __import__('arbres').quel('2A'), 'port': lambda: __import__('arbres').quel('3A')}      # un sapin, un pin de bord de mer ; ailleurs, un chêne
FLEURS = {'plaines': ('f8d858', 'fcfcf4'), 'port': ('9a78e8', '9ce4ec'), 'montagnes': ('e85040', '88a8f0'), 'guilde': ('f0b040', 'fcf4dc')}      # au pied des arbres, les couleurs du pays
def herbes(a, L, fleurs=(), f=None):
    """des touffes d'herbe dans un bac, chacune en éventail, du fond vers nous. L : (x, y, demi-largeur, hauteur) ; fleurs : (x, y, laquelle des deux couleurs f)"""
    from arbres import gam
    V = [c[:3] for c in gam('10281a 1c4a24 2f7a30 56a840 8ed054')]
    for x, y, n, h in sorted(L, key=lambda q: q[1]):
        for i in [q for k in range(n, -1, -1) for q in ((k, -k) if k else (0,))]:      # les brins du bord d'abord, celui du milieu devant
            l = max(3, h-abs(i)*(h-3)//max(1, n)+(i*5+x) % 2); pli = 1 if i > 0 else -1 if i < 0 else 0
            for z in range(l): t = z/max(1, l-1); a[y-z, x+i+pli*(t > .6)] = (*V[0 if z == 0 else min(4, 1+int(t*2.4)+(i > 0 and t > .35))], 255)
    for x, y, q in fleurs:      # une corolle de cinq points, son cœur, sa tige et une feuille
        c = np.array(gam(f[q])[0][:3]); a[y+2:y+6, x] = (*V[1], 255); a[y+4, x+1] = (*V[3], 255); a[y-1, x] = a[y, x-1] = a[y, x+1] = (*c, 255); a[y+1, x] = (*(c*.7).astype(int), 255); a[y, x] = (*gam('b8741c' if f[q] in ('f8d858', 'fcfcf4', 'f0b040', 'fcf4dc') else 'fce878')[0][:3], 255)
def bac(a, cx, y0, pays, l=27, p=36):
    """la bordure de pierre taillée d'un arbre de la place : on voit sa paroi du fond, la terre, et l'herbe qui en déborde"""
    from dehors import rgb, autour, colle, groupe, rends, rect, grille
    from volumes import pave
    from arbres import gam
    C = BR.cinq(pays)[1]; Y, X = grille(a); i, ox, oy = rends([pave(-l, l, -p, 0, 0, 7, C, 'maconne', h=7, l=18, g=groupe(), dt=1)], l*2+40, p+50); colle(a, i, cx-ox, y0-oy)
    import sols as SO
    m = rect(a, cx-l+6, y0-7-p+6, cx+l-7, y0-7-7); a[autour(m) & ~m] = (0, 0, 0, 255); hb = y0-7-p+11; t = np.array(SO.matiere('bois'))[..., :3].astype(int); a[m, :3] = (t[(Y+20) % 256, (X+40) % 256]*.8).astype(int)[m]; a[m, 3] = 255; h = m & (Y < hb); a[h, :3] = rgb(C)[1]; a[h & (X % 13 == 4), :3] = rgb(C)[0]
    for q in (0, 1): a[m & (Y == hb+q), :3] = rgb(gam('0e1c10 163018'))[q]
    return cx-l+7, cx+l-8, hb, y0-7-7
@functools.lru_cache(None)
def arbre(pays='plaines'):
    """un arbre du pays dans son bac, ouvert au milieu des pavés : un chêne, un sapin, un pin de bord de mer"""
    import arbres as A
    from dehors import vide, colle, sol, fini, rect, grille
    q = np.array(ESPECE.get(pays, A.chene)()).astype(int); h, w = q.shape[:2]; a = vide(w+40, h+40); cx, y0 = 20+A.CX, 20+A.SOL+15; x0, x1, h0, h1 = bac(a, cx, y0, pays)
    m, y = cx, y0-7; herbes(a, ((m-15, y-22, 3, 7), (m-9, y-19, 2, 6), (m+10, y-22, 3, 7), (m+16, y-20, 2, 6))); q[q[..., 3] < 255] = 0; colle(a, Image.fromarray(q.astype(np.uint8)), cx-A.CX, y0-20-A.SOL)
    herbes(a, ((m-17, y-13, 2, 6), (m+17, y-14, 2, 6), (m-12, y-6, 4, 8), (m-3, y-7, 3, 7), (m+5, y-6, 3, 6), (m+13, y-6, 4, 8), (m-18, y-7, 2, 5), (m+18, y-7, 2, 5)), ((m-16, y-18, 0), (m-11, y-15, 1), (m-7, y-12, 0), (m+15, y-19, 1), (m+11, y-15, 0)), FLEURS[pays]); sol(a, rect(a, cx-34, y0-33, cx+20, y0+2)); return fini(a, cx, y0)
@functools.lru_cache(None)
def ancre():
    """une ancre de grand navire, dressée sur son socle au bord du quai : du fer forgé (des facettes, des coups de marteau, la rouille aux joints), un jas de chêne cerclé, le câble qui passe dans l'organeau et s'enroule au pied"""
    from dehors import vide, rgb, autour, mets, grille, rect, sol, fini, ell, FER, colle, groupe, rends
    from volumes import pave
    from arbres import gam
    from sculpture import boules, chaine
    C = BR.cinq('port')[1]; a = vide(110, 130); cx, y0 = 54, 114; Y, X = grille(a); CO = gam('4a3820 7a6034 b09054 d8bc80 f0dcac'); F = gam('161c2a 2c3850 4c5e80 7c92b4 c0d0e4'); W = gam('3a200e 5e3818 8a5628 b07a3c d8a45c')
    i, ox, oy = rends([pave(-24, 24, -26, 0, 0, 6, C, 'maconne', h=6, l=16, g=groupe(), dt=0), pave(-17, 17, -21, -5, 6, 14, C, 'maconne', h=8, l=12, g=groupe(), dt=1)], 100, 80); colle(a, i, cx-ox, y0-oy); b = y0-14-13
    def rouille(f, k, n=.5):      # au ras des joints et des creux, jamais partout
        z = f & (tire(X//2, Y//2, 3) < n) & (k > 0) & (k < 4); a[z, :3] = np.array([(74, 40, 26), (120, 64, 34), (150, 88, 48)])[np.clip(k-1, 0, 2)][z]
    # les bras, d'un seul arc ; au bout, une patte en fer de bêche
    f, G, k = boules(a, cx, b, [*chaine(0, ((-24, 23, 2.4, 0), (-21, 13, 3.4, 0), (-13, 4.5, 4.6, 0), (0, 1.5, 5.6, 0), (13, 4.5, 4.6, 0), (21, 13, 3.4, 0), (24, 23, 2.4, 0)), 20)], F, usure=.13); rouille(f & (np.abs(X-cx) < 9), k, .45)
    for s_ in (-1, 1):
        u, v = (X-cx)*s_, b-Y; P = ((13, 19), (28, 30), (30, 12)); m = np.ones(X.shape, bool)      # la patte : une plaque, une arête au milieu
        for q in range(3): (x0, y0_), (x1, y1) = P[q], P[(q+1) % 3]; m &= (x1-x0)*(v-y0_)-(y1-y0_)*(u-x0) <= .5
        ar = (u-28)*(15.5-30)-(v-30)*(21.5-28); jour = ar > 0 if s_ < 0 else ar < 0; mets(a, m, F, np.where(jour, 3, 1)-(tire(X//3, Y//2) < .14)); e = m & (np.abs(ar) < 7); a[e, :3] = rgb(F)[4]; rouille(m, np.where(jour, 3, 1), .12)
    # la verge : à pans coupés, plus fine en haut
    d = np.clip((b-Y)/62, 0, 1); l = 4.4-d*1.5; m = (np.abs(X-cx) <= l) & (Y <= b+2) & (Y >= b-64); t = (X-cx)/l; k = np.where(t > .72, 2, np.where(t > .05, 4, np.where(t > -.45, 3, 1)))-(tire(X//3, Y//4) < .22); mets(a, m, F, k); rouille(m & ((Y > b-9) | (np.abs(Y-b+52) < 5)), k, .5)
    # le jas : deux demi-poutres de chêne, cerclées de fer, plus fines aux bouts
    e = 4.6-np.abs(X-cx)*.075; yj = b-51; m = (np.abs(X-cx) <= 27) & (np.abs(Y-yj) <= e); r_ = (Y-yj)/e; k = np.where(r_ < -.55, 4, np.where(r_ < .1, 3, np.where(r_ < .6, 2, 1)))-((np.sin(X*.35+np.round(r_*2)*2.1)+np.sin(X*.13+r_*3)) > 1.2); mets(a, m, W, k); a[m & (np.abs(Y-yj-.5) < .6) & (X % 11 != 3), :3] = rgb(W)[0]
    for u in (-21, -11, 0, 11, 21): h = 5.6-abs(u)*.075; q = (np.abs(X-cx-u) <= (3 if u == 0 else 1.3)) & (np.abs(Y-yj) <= h); mets(a, q, F, np.where(Y < yj-h*.45, 4, np.where(Y < yj+h*.3, 3, 1)))
    a[yj-1:yj+1, cx-1:cx+1, :3] = rgb(F)[0]
    # l'organeau : un gros anneau, dans l'œil de la verge
    q = np.linspace(0, 2*math.pi, 40); boules(a, cx, b, [(0, 8.4*math.sin(t_), 69+8.4*math.cos(t_), 2.1, 2.1, 0) for t_ in q], F); boules(a, cx, b, [(0, 0, 61.5, 3.6, 3.4, 4)], F)
    # le câble : il pend de l'organeau, passe derrière la verge et s'enroule sur le socle
    def cable(L, n=16):
        f, _, k = boules(a, cx, b, chaine(0, L, n), CO, lignes=2.4); z = f & (np.mod(X+Y*2, 5) < 1.2) & (k > 0); a[z, :3] = rgb(CO)[np.maximum(0, k-2)][z]
    cable(((6, 74, 2, 9), (10, 66, 2.1, 9), (12, 52, 2.1, 9), (10, 38, 2.1, 9), (13, 24, 2.1, 9), (16, 10, 2.1, 9), (17, 0, 2.1, 9), (15, -7, 2.1, 9)))
    for h, r0 in ((0, 9.5), (3, 8.6), (6, 7.4)): cable([(16+r0*math.cos(t_), -13+h+r0*.5*math.sin(t_), 2.1, 4+h-3*math.sin(t_)) for t_ in np.linspace(0, 2*math.pi, 17)], 4)
    a[(np.hypot((X-cx-16)/4.6, (Y-b-7.)/1.9) < 1), :3] = rgb(CO)[0]; sol(a, rect(a, cx-32, y0-22, cx+18, y0+2)); return fini(a, cx, y0)
@functools.lru_cache(None)
def tableau():
    """l'ardoise de la guilde : l'impôt du chef, écrit à la craie, un œuf et des bâtons"""
    from dehors import vide, mets, rect, grille, rgb, sol, fini, BOIS
    from arbres import gam
    a = vide(80, 80); cx, y0 = 40, 66; Y, X = grille(a); A = gam('10181c 1e2c30 2c4044 3c5458 506c70'); W = rgb(gam('8c9c98 c8d4cc f0f4ec'))
    for s in (-1, 1): x = cx+s*17; m = rect(a, x-2, y0-44, x+2, y0); mets(a, m, BOIS, np.where(X > x+1, 4, np.where(X < x-1, 1, np.where((Y*7+X*3) % 23 == 0, 1, 2))))
    m = rect(a, cx-22, y0-41, cx+22, y0-11); mets(a, m, BOIS, np.where((Y <= y0-40) | (X >= cx+21), 4, np.where((Y >= y0-12) | (X <= cx-21), 1, 3))); m = rect(a, cx-19, y0-38, cx+19, y0-14); a[m, :3] = rgb(A)[2]; a[m & ((X-cx)-(Y-y0+26)*1.6 > 12), :3] = rgb(A)[3]; a[m & (Y < y0-36), :3] = rgb(A)[1]; a[m & (X < cx-17), :3] = rgb(A)[1]
    a[m & ((X*5+Y*3) % 37 == 0), :3] = rgb(A)[3]
    for j, n in enumerate((4, 2, 5)):      # un œuf, puis ce qu'il en coûte
        y = y0-35+j*7; a[y+1:y+4, cx-15:cx-12, :3] = W[1]; a[y, cx-14, :3] = W[2]; a[y+4, cx-14, :3] = W[0]; a[y+2, cx-14, :3] = rgb(A)[2]; a[y+2, cx-9:cx-6, :3] = W[0]
        for i in range(n): a[y:y+5, cx-3+i*3, :3] = W[[2, 1, 1, 2, 1]]
        if n == 5: a[[y+4, y+3, y+3, y+2, y+2, y+1, y+1], [cx-4+q*2 for q in range(7)], :3] = W[2]
    mets(a, rect(a, cx-24, y0-45, cx+24, y0-42), BOIS, np.where(Y == y0-45, 4, np.where(Y == y0-42, 1, 3))); sol(a, rect(a, cx-24, y0-5, cx+15, y0+1)); return fini(a, cx, y0)
NIVEAU = dict(reverbere=2, reverbere_g=2, mat=2, fanions=3, ancre=3, ours=1, brasier=1, tableau=2)      # à partir de quel niveau du marché on trouve chaque chose (le reste : dès le premier)
def garnie(nom, tier=None, qui={}, ferme=(), etat=True):
    """tout ce qui se tient sur la place : les étals et ce qui la meuble. Avant le dernier niveau, la fontaine est encore un puits, et les arbres poussent à même la terre"""
    import marche as MC, dehors as DH, copies as CO, denrees as DE; _, _, ou, _, D = __import__('plan').COEURS[nom]; tier = tier or PALIER; pays = CHEZ.get(ou, ou); hors = 'hors' if pays == 'guilde' else pays; grand = tier == 3 or ou in CHEZ
    P = dict(fontaine=lambda: fontaine(pays) if grand else DH.puits(tier, hors), reverbere=lambda: DH.reverbere(1, pays), reverbere_g=lambda: DH.reverbere(1, pays, 0, -1), mat=lambda: MC.mat(pays), arbre=lambda: arbre(pays) if tier > 1 or grand else arbre_nu(pays), charrette=MC.charrette, caisses=lambda: MC.tas(0), sacs=lambda: MC.tas(1), fanions=lambda: MC.fanions(356, 66, 22), ancre=ancre, filet=lambda: (lambda i: (i, i.width//2, i.height-3))(__import__('bourg').filet()), chateau=lambda: __import__('trone').prete(), ours=ours_pierre, brasier=CO.feu, tableau=tableau, ourse=ourse, **{k: functools.partial(DE.piece, k) for k in DE.SORTES}, **(__import__('cour_du_roi').PIECES if ou in CHEZ and CHEZ[ou] != 'montagnes' else {}), **(__import__('ile_tresor').PIECES if ou == 'ile_m' else {}))
    sol_ = [(-879, lambda I, X, Y: DH.dans(I, rose(-2), X, Y))] if ou == 'port' and tier == 3 else []; L = [(s, x+(PUITS.get(ou, 0) if s == 'fontaine' and not grand else 0), DH.PIED_PUITS-6 if s == 'fontaine' and not grand else y) for s, x, y in D if grand or tier >= NIVEAU.get(s, 1)]
    return etals(nom, tier, qui, ferme)+sol_+[(y, lambda I, X, Y, s=s, x=x, y=y: DH.dans(I, P[s](), X+x, Y+y)) for s, x, y in L]
@functools.lru_cache(None)
def arbre_nu(pays='plaines'):
    """au premier niveau, le même arbre, à même la terre : un rond d'herbe à son pied"""
    import arbres as A
    from dehors import vide, colle, sol, fini, ell, grille
    q = np.array(ESPECE.get(pays, A.chene)()).astype(int); h, w = q.shape[:2]; a = vide(w+40, h+40); cx, y0 = 20+A.CX, 20+A.SOL; q[q[..., 3] < 255] = 0; colle(a, Image.fromarray(q.astype(np.uint8)), 20, 20)
    herbes(a, ((cx-15, y0+2, 3, 6), (cx+15, y0+2, 3, 6), (cx-9, y0+6, 4, 7), (cx+1, y0+8, 4, 7), (cx+10, y0+6, 3, 6), (cx-20, y0+5, 2, 5), (cx+20, y0+6, 2, 5)), ((cx-13, y0+1, 0), (cx+13, y0+2, 1), (cx+6, y0+4, 0)), FLEURS[pays]); sol(a, ell(a, cx-6, y0-1, 24, 9)); return fini(a, cx, y0+4)
@functools.lru_cache(None)
def ours_pierre(pays='montagnes'):
    """au pied du grand escalier : l'ours de bronze de la fontaine, sur son socle, un de chaque côté"""
    from dehors import vide, sol, fini, rect, colle, groupe, rends, ell
    from volumes import pave
    import sculpture as SC, fontaines as FN
    B, C = BR.cinq(pays); a = vide(90, 120); cx, y0 = 45, 104; i, ox, oy = rends([pave(-22, 22, -30, 0, 0, 7, C, 'maconne', h=7, l=15, g=groupe(), dt=0), pave(-18, 18, -27, -3, 7, 25, B, 'maconne', h=6, l=12, g=groupe(), dt=1), pave(-20, 20, -29, -1, 25, 31, C, 'maconne', h=6, l=20, g=groupe(), dt=1)], 90, 100); colle(a, i, cx-ox, y0-oy)
    f = a[..., 3] == 255; o = ell(a, cx-3, y0-31-8, 13, 5) & f; a[o, :3] = (a[o, :3]*.7).astype(int); SC.ours(a, cx, y0-31-6, SC.gam_(FN.BRONZE)); sol(a, rect(a, cx-30, y0-24, cx+15, y0+3)); return fini(a, cx, y0)
@functools.lru_cache(None)
def ourse(pays='montagnes'):
    """sur la pointe d'herbe entre les deux rivières (R, 28/12 : « une statue à placer ici ? ») : une ourse de bronze et son petit, assis côte à côte, qui regardent les eaux se rejoindre"""
    from dehors import vide, sol, fini, rect, colle, groupe, rends, ell
    from volumes import pave
    import sculpture as SC, fontaines as FN
    B, C = BR.cinq(pays); a = vide(130, 130); cx, y0 = 65, 112; i, ox, oy = rends([pave(-31, 31, -34, 0, 0, 5, C, 'maconne', h=5, l=17, g=groupe(), dt=0), pave(-26, 26, -29, -5, 5, 10, C, 'maconne', h=5, l=15, g=groupe(), dt=1), pave(-21, 21, -25, -9, 10, 26, B, 'maconne', h=5, l=12, g=groupe(), dt=1), pave(-23, 23, -27, -7, 26, 31, C, 'maconne', h=5, l=18, g=groupe(), dt=1)], 130, 110); colle(a, i, cx-ox, y0-oy)
    f = a[..., 3] == 255
    for u, v, r in ((-8, -45, 13), (11, -42, 8)): o = ell(a, cx+u-3, y0+v+2, r, 4) & f; a[o, :3] = (a[o, :3]*.68).astype(int)
    T = SC.gam_(FN.BRONZE); SC.ours(a, cx-7, y0-44, T); SC.ourson(a, cx+10, y0-41, T); sol(a, rect(a, cx-39, y0-27, cx+23, y0+3)); return fini(a, cx, y0)
# ─── un jour de marché, pour le voir : qui tient quelle place, qui passe ───
def clients(n, *L, nom=0):
    """devant chaque place d'un étal (n : son numéro), un client ou personne"""
    import plan as PL, marche as MC; _, sens, x, y = PL.COEURS[('la place du port', "le marché des montagnes, à l'ouest du pont", "le marché des montagnes, à l'est du pont")[nom]][3][n]
    return [(i, x+MC.TIERS[3][1][k], y+42, 'N') if not sens else (i, x+sens*(MC.L34[3][1][k]+2), y-MC.L34[3][1][k]//2+27, 'NO' if sens > 0 else 'NE') for k, i in enumerate(L) if i]
JOUR = {'le marché de la guilde': ((51.1, 55.9, 57.3, 60.9), {'la place de la guilde': ({0: ('ermeline_colporte', 'lou_martel', 'corentin_plume'), 1: ('mahiet_bourse', None, 'eudes_grattepapier'), 2: ('ysengrin_bonmarche', 'hersent_martelot', 'alan_comptoir'), 3: ('perrine_troquet', 'josse_sillon', None)}, (),
        [('clemence_hautepierre', -308, -72, 'N'), ('youenn_galerie', -222, -70, 'N'), ('gisele_toison', 308, -72, 'N'), ('perceval_fendoir', 222, -68, 'N'), ('rozenn_goemon', -265, 202, 'N'), ('goulven_sardine', -222, 206, 'N'), ('odon_farinier', 222, 204, 'N'), ('berthe_gerbier', 268, 206, 'N'), ('thierry_belant', -96, 84, 'NE'), ('marguerite_blutoir', 104, 66, 'NO'), ('anselme_copeau', -30, -150, 'S'), ('helene_lafronde', 34, 236, 'N'), ('hugo_ferrand', -222, 14, 'O'), ('rolande_houlette', 112, -84, 'E'), ('kristen_pioche', -128, -66, 'O'), ('sybille_cognee', 6, 92, 'N')])}),
 'le marché des plaines': ((89.7, 57.2, 96.3, 64.8), {'la place des plaines': ({0: ('perrine_troquet', 'josse_sillon', 'guillemette_sillon'), 1: ('mahiet_bourse', None, 'eudes_grattepapier'), 3: ('ysengrin_bonmarche', 'lou_martel', None), 4: ('arnoul_glaneur', 'ermessinde_motte', 'thomas_javelle'), 5: ('mathurin_lepierre', 'evrard_rabot', None),  6: ('alan_comptoir', 'corentin_plume', 'erell_sansport'), 7: (None, 'pacome_batier', 'griselidis_racine'), 8: ('hersent_martelot', 'hugues_caillou', 'gilles_lepierre'), 9: ('ermeline_colporte', 'briac_enclume', 'gaspard_martel'), 10: ('alix_javelle', None, 'raoul_gerbier'), 11: ('judikael_rouille', 'morwenna_rouille', 'kristen_pioche')}, (2,), [
        ('clemence_hautepierre', -183, -290, 'N'), ('jeannot_verseau', -128, -286, 'N'), ('youenn_galerie', -22, -288, 'N'), ('ysabeau_meule', 62, -290, 'N'), ('odon_farinier', 90, -262, 'NO'), ('perceval_fendoir', -96, -262, 'NO'), ('marguerite_blutoir', 240, -172, 'NE'), ('gisele_toison', 286, -148, 'NE'),
        ('baudri_souche', 240, 20, 'NE'), ('goulven_sardine', 318, 58, 'NE'), ('sybille_cognee', 240, 208, 'NE'), ('aude_petrin', 284, 234, 'NE'), ('perrin_sansterre', 256, 318, 'E'), ('jehanne_labeche', -240, 110, 'NO'), ('gervais_labeche', -284, 132, 'NO'), ('rozenn_goemon', -240, 306, 'NO'),
        ('katell_maree', -286, 330, 'NO'), ('thierry_belant', -128, 268, 'N'), ('barnabe_plumet', 42, 270, 'N'), ('enguerrand_lecorce', 128, 266, 'N'), ('anselme_copeau', -42, 266, 'N'), ('hodierne_vadrouille', -128, 448, 'N'), ('ivon_tenaille', -84, 452, 'N'), ('jacquemin_meule', 42, 450, 'N'), ('yannick_maree', 86, 454, 'N'),
        ('lambert_gravier', 128, 450, 'NO'), ('helene_lafronde', -90, -180, 'E'), ('agnes_rudebrise', -290, -70, 'E'), ('hugo_ferrand', 246, 424, 'N'), ('fulbert_petrin', 104, 44, 'O'), ('fanch_bigorneau', -98, 58, 'E'), ('isembard_crouton', 126, -176, 'SO'), ('mathilde_boncru', -190, 44, 'S'),
        ('tugdual_serpolet', -268, -330, 'S'), ('pernelle_caillou', -246, -206, 'O'), ('bleuenn_gosier', -34, 82, 'N'), ('rolande_houlette', 20, 86, 'N'), ('gautier_roussel', -276, 440, 'N'), ('berthe_gerbier', 176, -26, 'S'), ('berthilde_fuseau', -62, -182, 'O')])}),
 'le marché du port': ((29.6, 60.4, 37.2, 68.4), {'la place du port': ({0: ('mahiet_bourse', 'eudes_grattepapier', 'hersent_martelot'), 1: ('pacome_batier', None, 'ysengrin_bonmarche'), 2: ('perrine_troquet', 'josse_sillon', None), 3: ('arnoul_glaneur', 'ermessinde_motte', 'thomas_javelle'), 4: ('alan_comptoir', 'lou_martel', 'corentin_plume'), 6: ('hugues_caillou', None, 'gilles_lepierre'), 7: ('erell_sansport', 'griselidis_racine', 'judikael_rouille'), 8: ('briac_enclume', None, 'gaspard_martel'), 9: ('mathurin_lepierre', 'evrard_rabot', None), 10: (None, 'ermeline_colporte', None), 11: ('alix_javelle', 'raoul_gerbier', 'guillemette_sillon')}, (5,),
        [*clients(0, 'goulven_sardine', None, 'katell_maree'), *clients(1, 'yannick_maree'), *clients(2, 'youenn_galerie', 'kristen_pioche'), *clients(3, None, 'rozenn_goemon', 'fanch_bigorneau'), *clients(4, 'morwenna_rouille', None, 'tugdual_serpolet'), *clients(6, 'gisele_toison', None, 'thierry_belant'), *clients(7, None, 'clemence_hautepierre', 'odon_farinier'), *clients(8, 'bleuenn_gosier', None, 'jeannot_verseau'), *clients(9, 'perceval_fendoir', 'ysabeau_meule'), *clients(10, None, 'perrin_sansterre'), *clients(11, 'baudri_souche', None, 'barnabe_plumet'),
         ('helene_lafronde', -300, 22, 'E'), ('lambert_gravier', -214, -52, 'O'), ('sybille_cognee', 150, -186, 'SO'), ('pernelle_caillou', 116, -300, 'S'), ('hugo_ferrand', 288, -190, 'O'), ('isembard_crouton', 296, 402, 'E'), ('jacquemin_meule', 344, 396, 'O'), ('rolande_houlette', -268, 44, 'NE'), ('gautier_roussel', 60, 96, 'NO')])}),
 'le marché des montagnes': ((42.0, 12.0, 58.0, 18.9), {"le marché des montagnes, à l'ouest du pont": ({0: ('perrine_troquet', 'josse_sillon', None), 1: ('pacome_batier', None, 'ysengrin_bonmarche'), 2: ('mahiet_bourse', 'eudes_grattepapier', 'hersent_martelot'), 3: ('alan_comptoir', 'corentin_plume', 'erell_sansport'), 4: ('arnoul_glaneur', None, 'thomas_javelle')}, (5,),
        [*clients(0, 'berthilde_fuseau', None, 'isembard_crouton', nom=1), *clients(1, 'gisele_toison', None, 'thierry_belant', nom=1), *clients(2, None, 'rolande_houlette', nom=1), *clients(3, 'hugues_caillou', 'gilles_lepierre', nom=1), *clients(4, None, 'fanch_bigorneau', 'katell_maree', nom=1), ('hugo_ferrand', 126, 112, 'E'), ('odon_farinier', -120, 150, 'O'), ('youenn_galerie', -420, 128, 'E'), ('kristen_pioche', -380, 136, 'E'), ('ysabeau_meule', -8, 84, 'N'), ('bleuenn_gosier', -270, 190, 'NE')]),
   "le marché des montagnes, à l'est du pont": ({0: ('briac_enclume', 'judikael_rouille', None), 1: ('mathurin_lepierre', None, 'evrard_rabot'), 2: (None, 'ermeline_colporte', None), 3: ('ermessinde_motte', 'alix_javelle', 'raoul_gerbier'), 4: ('griselidis_racine', 'gaspard_martel', None), 5: ('lou_martel', None, None)}, (),
        [*clients(0, None, 'pernelle_caillou', nom=2), *clients(1, 'perceval_fendoir', None, 'baudri_souche', nom=2), *clients(2, None, 'jeannot_verseau', nom=2), *clients(3, 'lambert_gravier', 'clemence_hautepierre', nom=2), *clients(4, 'goulven_sardine', 'tugdual_serpolet', nom=2), ('agnes_rudebrise', -200, 116, 'O'), ('barnabe_plumet', 128, 130, 'E'), ('anselme_copeau', 470, 118, 'O'), ('sybille_cognee', 520, 130, 'O'), ('rozenn_goemon', 6, 86, 'N'), ('yannick_maree', 300, 178, 'NE')]),
   "l'esplanade du trône": ({}, (), [('helene_lafronde', 96, 46, 'O'), ('marguerite_blutoir', -150, 40, 'E'), ('jacquemin_meule', 40, 96, 'N')])})}
def fond(coin, tier=3):
    """le lieu sans ses étals ni ses gens, au niveau qu'on veut"""
    import monde as MO, place as P_
    P_.PALIER = tier; vide_, P_.garnie = P_.garnie, lambda nom: [q for q in vide_(nom) if q[0] < -800]
    try: return MO.lieu(*coin).rend()
    finally: P_.garnie, P_.PALIER = vide_, 3
def repartis(p, qui, gens, tier):
    """qui tient quel étal, à n'importe quel niveau : un marchand prend d'abord un étal libre de son camp (décidé, 28/12 : « que le maximum d'étals soit ouvert en même temps »), puis une place à côté d'un collègue. Les clients ne vont que devant une place tenue ; plus bas niveau, moins de monde"""
    import plan as PL, marche as MC
    E, pays = PL.COEURS[p][3], PL.COEURS[p][2]; ou = lambda n, t: (MC.DUR if pays == 'guilde' else MC.TIERS)[t][1] if not E[n][1] else MC.L34[t][1]; tenus = {n: [] for n in range(len(E))}
    for camp in dict.fromkeys(e[0] for e in E):
        N_ = [n for n in tenus if E[n][0] == camp]; gens_ = [i for n in N_ for i in qui.get(n, ()) if i][:tier*len(N_) if tier == 3 else tier*len(N_)-(tier > 1)*(len(N_) > 1)]
        for k, i in enumerate(gens_): tenus[N_[k % len(N_)]].append(i)
    ordre = {(1, 0): (0,), (2, 0): (0, 1), (2, 1): (1, 0), (3, 0): (0, 2, 1), (3, 1): (1, 2, 0)}; Q = {}
    for n, G in tenus.items(): o = ordre[tier, n % 2 if tier > 1 else 0]; Q[n] = tuple(dict(zip(o, G)).get(k) for k in range(tier))
    def devant(n, k, t=None): _, sens, x, y = E[n]; u = ou(n, t or tier)[k]; r = (n*7+k*5) % 9-4; return (x+u+r//2, y+42+r, 'N') if not sens else (x+sens*(u+2)+r//2, y-u//2+27+abs(r)//2, 'NO' if sens > 0 else 'NE')
    pres = [devant(n, k, 3)[:2] for n in Q for k in range(3)]; client = lambda g: any(abs(g[1]-x)+abs(g[2]-y) < 34 for x, y in pres); foule = [g[0] for g in gens if client(g)]; L = [g for g in gens if not client(g)][::{1: 3, 2: 2, 3: 1}[tier]]
    for n, G in Q.items():
        for k, i in enumerate(G):
            if i and (n*2+k*3+tier) % 5 < 2+min(tier, 2) and foule: x, y, v = devant(n, k); L.append((foule.pop(0), x, y, v))
    return Q, tuple(n for n, G in Q.items() if not any(G)), L
def scene(nom='le marché des plaines', fond_=None, tier=3):
    """la vraie place, un jour de marché ; fond_ : son sol déjà dessiné (pour aller vite)"""
    import plan as PL, vie as VI, taverne as TV
    coin, places = JOUR[nom]; im = (fond_ or fond(coin, tier)).convert('RGBA'); L = []
    for p, (qui, ferme, gens) in places.items():
        qui, ferme, gens = repartis(p, qui, gens, tier)
        X, Y = (round((q-c)*160) for q, c in zip(PL.COEURS[p][:2], coin)); L += [(Y+y, lambda I, f=f, X=X, Y=Y: f(I, X, Y)) for y, f in garnie(p, tier, qui, ferme) if y > -800]; L += [(Y+y, lambda I, i=i, x=X+x, y=Y+y, v=v: VI.pose_(I, x, y, (*TV.metier(i), i), v)) for i, x, y, v in gens]
    [f(im) for _, f in sorted(L, key=lambda q: q[0])]; return im.convert('RGB')
def pieces(out, e=4):
    """ce qu'on pose sur les places, à la même échelle que quelqu'un : les puits, les réverbères, l'ancre, les caisses, l'ardoise, les ours, la barque chargée"""
    import marche as MC, vie as VI, taverne as TV, dehors as DH, barques as BA
    o = Image.new('RGBA', (560, 300), (110, 110, 112, 255)); met = lambda q, x, y: o.alpha_composite(q[0], (x-q[1], y-q[2]))
    for q, x, y in ((DH.puits(1, 'plaines'), 44, 130), *((DH.puits(2, p), 122+i*78, 130) for i, p in enumerate(('plaines', 'port', 'montagnes', 'hors'))), (DH.reverbere(1, 'plaines', 0, -1), 442, 130), (DH.reverbere(1, 'port'), 474, 130),
                    (ourse(), 48, 280), (ours_pierre(), 124, 280), (tableau(), 192, 280), (MC.tas(0), 280, 280), (ancre(), 380, 280)): met(q, x, y)
    for u, v in (('n', 460), ('s', 526)): b = BA.barque(u, 3, 'port'); b = b[0].crop(b[0].getbbox()); w = Image.new('RGBA', (62, 164), (33, 88, 140, 255)); w.alpha_composite(b, ((62-b.width)//2, 160-b.height)); o.paste(w, (v-30, 134))
    for i, x, y, v in (('hersent_martelot', 226, 278, 'S'), ('corentin_plume', 330, 278, 'S'), ('yannick_maree', 526, 122, 'S')): VI.pose_(o, x, y, (*TV.metier(i), i), v)
    o.resize((o.width*e, o.height*e), 0).convert('RGB').save(out)
if __name__ == '__main__' and sys.argv[1:2] == ['pieces']: pieces(sys.argv[2])
elif __name__ == '__main__' and sys.argv[1:2] == ['marche']: import place as P_; P_.scene(*sys.argv[3:4]).save(sys.argv[2])
elif __name__ == '__main__':
    import sols as SO
    w, h = 940, 920; g = np.array(SO.matiere('herbe'))[..., :3]; Y, X = np.mgrid[:h, :w]; im = g[Y % 256, X % 256].astype(int); m = forme(w, h, 46, 44, 46+848, 44+832); pose(im, m, 470, 490, sys.argv[2] if len(sys.argv) > 2 else 'plaines', (46, 44, 894, 876)); Image.fromarray(im.astype(np.uint8)).save(sys.argv[1])
