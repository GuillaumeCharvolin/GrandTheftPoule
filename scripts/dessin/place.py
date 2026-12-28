"""Le sol d'une place : pas une route, un ouvrage (R, 28/12 : « essaie d'améliorer la place du marché au lieu d'être juste une route tier 3 classique »).
Tout part du centre : un soleil de pierre et de brique, des rangs de pavés qui tournent autour, des rayons vers les entrées, une bordure taillée. Les deux matières sont celles des murs du royaume (`briques.MURS`) : une place dit chez qui on est.
python3 place.py out.png [royaume] : le sol seul ; python3 place.py marche out.png : un jour de marché, sur l'île"""
import sys; sys.dont_write_bytecode = True
import functools, math
from volumes import CHENE as M_BOIS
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
def marge(pays, dx, dy, rr):
    """la forme d'une place (dx, dy : à combien des bords) : ronde aux angles ; dans les montagnes, coupée d'équerre"""
    return np.minimum(np.minimum(dx, dy), (dx+dy-52)*.707) if pays == 'montagnes' else np.minimum(np.minimum(dx, dy), np.where((dx < rr) & (dy < rr), rr-np.hypot(rr-dx, rr-dy), 1e3))
def tons_(pays):
    """la brique du royaume (six tons) et sa pierre claire (sept)"""
    br, pi = BR.MURS[pays]; C = np.array(pi, float); return np.array(br[:6], float), np.vstack([C[0]*.8, C[0], (C[0]+C[1])/2, C[1], (C[1]+C[2])/2, C[2], C[3]])
def pose(im, m, cx, cy, pays='plaines', cadre=None):
    """le sol d'une place : chaque royaume le sien. im : l'image (h, l, 3 ou 4) ; m : la place ; (cx, cy) : son cœur ; cadre : ses quatre bords"""
    return {'plaines': soleil, 'montagnes': tapis, 'port': ecailles}.get(pays, soleil)(im, m, cx, cy, pays, cadre)
def tapis(im, m, cx, cy, pays, cadre):
    """les montagnes, où l'on tisse : un tapis de pierre. Des dalles en rangs, un chemin de losanges d'un bout à l'autre (il passe le pont et repart en face), une frise de sommets tout autour, et huit sommets autour de l'ours"""
    from pave import ecart
    o = im[..., :3].astype(float); h, w = m.shape; Y, X = np.mgrid[:h, :w].astype(float); E = ecart(m, 60); P = hx(PAVES[pays]); B, C = tons_(pays); x0, y0, x1, y1 = cadre
    j = np.floor((Y-y0)/23); l = 40+np.floor(tire(j, 3)*3)*8; i = np.floor((X-x0+tire(j)*l)/l); taille(o, m, j*500+i, P, 3)      # le champ : des dalles larges, en rangs réguliers
    # le chemin de losanges
    yc = y1-115; v = Y-yc; l_ = x1-x0-72; pas = l_/round(l_/84); no = np.floor((X-x0-36)/pas); u = X-x0-36-(no+.5)*pas; L = np.abs(u)/(pas/2)+np.abs(v)/40; z = m & (np.abs(v) < 40); taille(o, z, 2e5+no*8+(u > 0)*2+(v > 0), P, 4, 0); g = z & (L < .94); taille(o, g, 3e5+no*8+(u > 0)*2+(v > 0), C, 5, 0, 1)
    g = z & (L < .56); taille(o, g, 4e5+no*40+np.floor((v+40)/9)*2+(u+np.mod(np.floor((v+40)/9), 2)*6 > 0), B, 4, 1, 1); g = z & (L < .2); o[g] = np.where((u-v > 0)[..., None], C[6], C[4])[g]
    for a in (40, 49): z = m & (np.abs(v) >= a) & (np.abs(v) < a+9); taille(o, z, 5e5+a*1000+(v > 0)*500+np.floor((X-x0)/(15 if a == 40 else 30)), B if a == 40 else C, 4 if a == 40 else 5, 1, 1)
    # autour de l'ours : huit sommets sur un fond de brique, dans un octogone de pierre claire
    dx, dy = X-cx, (Y-cy)/.8; q = np.maximum(np.maximum(np.abs(dx), np.abs(dy)), (np.abs(dx)+np.abs(dy))*.7071); an = np.mod(np.arctan2(dy, dx)/(2*math.pi)*8+.5, 8); k = np.floor(an); f = an-k-.5; cote = np.tan(f*2*math.pi/8)*q
    z = m & (q < 124); o[z] = B[2][None]; ib = np.floor(q/9); g = z & (q < 108); taille(o, g, 6e5+ib*500+k*60+np.floor((cote+200+np.mod(ib, 2)*7)/15), B, 3, 1, 1)
    p = g & (k != 6) & (q > 60) & (np.abs(cote) < (106-q)*.62); s_ = p & (q > 88-np.abs(np.mod(cote, 8)-4)*1.6); o[p] = np.where((f > 0)[..., None], P[4], P[2])[p]; o[s_] = np.where((f > 0)[..., None], C[6], C[4])[s_]; b = p & ~(np.roll(p, 1, 0) & np.roll(p, -1, 0) & np.roll(p, 1, 1) & np.roll(p, -1, 1)); o[b] = B[1]      # un versant au jour, l'autre à l'ombre, la neige en haut ; aucun derrière la tête de l'ours, il lui ferait un chapeau
    g = z & (q >= 108); taille(o, g, 7e5+k*60+np.floor((cote+200)/26), C, 5, 1, 1)
    # la bordure : de longues pierres, une frise de sommets, un filet de brique
    ex, ey = np.minimum(X-x0, x1-X), np.minimum(Y-y0, y1-Y); coin = (ex+ey-52)*.7071 < np.minimum(ex, ey); cote_ = ex < ey; lg = np.where(cote_, y1-y0, x1-x0); d = np.where(cote_, Y-y0, X-x0)-lg/2; k = np.floor((lg-132)/26); plein = np.where(coin, np.abs(ex-ey)*.7071 < 13, np.abs(d) < k*13); d = np.where(coin, (ex-ey)*.7071+13, d+np.mod(k, 2)*13)
    z = m & (E < 15); taille(o, z, 12e5+np.floor((d+4000)/32)+np.where(coin, 900+(X > cx)*40+(Y > cy)*80, cote_*400), C, 5, 1, 1); z = m & (E >= 15) & (E < 34); t = np.mod(d, 26)/13-1; pic = z & plein & (E-16 > np.abs(t)*17); o[z] = B[3]; o[z & ~pic & plein & (np.mod(np.floor(d), 26) == 0)] = B[2];      # des sommets entiers, un seul dans chaque angle
    o[pic] = np.where((t > 0)[..., None], P[5], P[3])[pic]; h_ = pic & (E < 23) & (E-16 > np.abs(t)*17+1); o[h_] = np.where((t > 0)[..., None], C[6], C[5])[h_]
    z = m & (E >= 15) & (E < 16.5); o[z] = B[1]; z = m & (E >= 34) & (E < 36); o[z] = B[1]; im[m, :3] = np.clip(o[m], 0, 255).astype(im.dtype); return im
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
def etals(nom, tier=3, qui={}, ferme=()):
    """les douze étals d'une place, dans l'ordre du plan : rend des (profondeur, dessin(image, X, Y)) ; X, Y : le cœur de la place dans l'image. qui : {le numéro de l'étal : (une personne ou None par place)} ; ferme : les étals dont personne ne tient de place"""
    import marche as MC, dehors as DH, vie as VI
    out = []; met = lambda prof, f: out.append((prof, f))
    for n, (camp, sens, x, y) in enumerate(__import__('plan').COEURS[nom][3]):
        etat = 'ferme' if n in ferme else 'ouvert'; G = qui.get(n, ()); tenus = tuple(int(k < len(G) and G[k] is not None) for k in range(tier))
        if not sens:
            met(y-26, lambda I, X, Y, a=(tier, camp, etat, tenus, 'fond'), x=x, y=y: DH.dans(I, MC.etal(*a), X+x, Y+y)); met(y, lambda I, X, Y, a=(tier, camp, etat, tenus, 'devant'), x=x, y=y: DH.dans(I, MC.etal(*a), X+x, Y+y))
            for k, u in enumerate(MC.TIERS[tier][1]):
                if tenus[k]: met(y-22, lambda I, X, Y, i=G[k], camp=camp, x=x+u, y=y-22: VI.pose_(I, X+x, Y+y, ('marchand', camp, i), 'S'))
            continue
        L, P = MC.L34[tier]; met(y-L//2-30, lambda I, X, Y, a=(tier, camp, sens, etat, tenus, 'fond'), x=x, y=y: DH.dans(I, MC.etal34(*a), X+x, Y+y))
        for u in range(-66, L+66, 11):      # en biais, un étal n'a pas une seule profondeur : on le pose par tranches, et l'on passe devant l'une et derrière l'autre
            def tranche(I, X, Y, a=(tier, camp, sens, etat, tenus, 'devant'), x=x, y=y, u=u, sens=sens):
                q, cx, y0 = MC.etal34(*a); g = cx+u if sens > 0 else cx-u-10; g0, g1 = max(0, g), min(q.width, g+11)
                if g1 > g0: DH.dans(I, (q.crop((g0, 0, g1, q.height)), cx-g0, y0), X+x, Y+y)
            met(y-min(max(u, 0), L)/2, tranche)
        for k, u in enumerate(P):      # derrière son panneau : un peu plus loin le long du comptoir, pour paraître juste au-dessus
            if tenus[k]: met(y-(u+44)/2, lambda I, X, Y, i=G[k], camp=camp, v='SE' if sens > 0 else 'SO', x=x+sens*(u-6), y=y-(u+44)//2: VI.pose_(I, X+x, Y+y, ('marchand', camp, i), v))
    return out
@functools.lru_cache(None)
def arbre(pays='plaines'):
    """un arbre du pays, dans une bordure de pierre taillée ouverte au milieu des pavés : un chêne, un sapin, un pin de bord de mer"""
    import arbres as A, sols as SO
    from dehors import vide, rgb, autour, grille, colle, sol, fini, groupe, rends, rect
    from volumes import pave
    from arbres import gam
    B, C = BR.cinq(pays); q = np.array({'montagnes': lambda: A.quel('2A'), 'port': lambda: A.quel('3A')}.get(pays, A.chene)()).astype(int); h, w = q.shape[:2]; a = vide(w+40, h+40); cx, y0 = 20+A.CX, 20+A.SOL+15; Y, X = grille(a); g = groupe()
    L = [pave(-27, 27, -36, 0, 0, 7, C, 'maconne', h=7, l=18, g=g, dt=1)]; i, ox, oy = rends(L, 90, 80); colle(a, i, cx-ox, y0-oy)
    m = rect(a, cx-21, y0-7-30, cx+20, y0-7-7); a[autour(m) & ~m] = (0, 0, 0, 255); t = np.array(SO.matiere('herbe'))[..., :3].astype(int); a[m, :3] = t[(Y+60) % 256, (X+30) % 256][m]; a[m, 3] = 255; o = m & (Y < y0-7-27); a[o, :3] = (a[o, :3]*.6).astype(int)
    q[..., :3][q[..., 3] < 255] = 0; colle(a, Image.fromarray(q.astype(np.uint8)), cx-A.CX, y0-22-A.SOL)
    for x, y, c in ((-17, 12, 'e8d060'), (-12, 25, 'f0ece0'), (-18, 22, 'e8d060'), (14, 11, 'f0ece0'), (17, 20, 'e8d060'), (12, 26, 'f0ece0')): v = y0-7-32+y; a[v-1:v+1, cx+x:cx+x+2, :3] = rgb(gam(c))[0]; a[v+1, cx+x+(x > 0), :3] = rgb(gam('4c9a3c'))[0]
    sol(a, rect(a, cx-34, y0-33, cx+20, y0+2)); return fini(a, cx, y0)
@functools.lru_cache(None)
def ancre():
    """une vieille ancre de fer, dressée dans son bloc de pierre au bord du quai, un tour de cordage à l'anneau"""
    from dehors import vide, rgb, autour, mets, grille, ell, rect, sol, fini, FER, CORDE, colle, groupe, rends
    from volumes import pave
    C = BR.cinq('port')[1]; a = vide(80, 90); cx, y0 = 40, 74; Y, X = grille(a); i, ox, oy = rends([pave(-15, 15, -15, 0, 0, 9, C, 'maconne', h=9, l=15, g=groupe(), dt=1)], 70, 60); colle(a, i, cx-ox, y0-oy); b = y0-9-6; T = FER
    def fer(m): mets(a, m, T, np.where((X-cx)-(Y-b)*.12 > 4, 4, np.where((X-cx)*.8-(Y-b+20)*.1 < -3, 1, 2)))
    d = np.hypot((X-cx)/21, (Y-b+17)/17.); arc = (d < 1) & (np.hypot((X-cx)/20.5, (Y-b+23)/18.) > 1) & (Y > b-19); pattes = np.zeros(arc.shape, bool)
    for s_ in (-1, 1):
        for k in range(9): pattes |= (Y == b-22+k) & (np.abs(X-cx-s_*(19-k*.2)) <= k*.62)
    an = (np.hypot(X-cx, Y-b+53) < 6.4) & (np.hypot(X-cx, Y-b+53) > 3); q = arc | pattes | rect(a, cx-2, b-47, cx+2, b); fer(q | an); j = rect(a, cx-14, b-42, cx+14, b-39) | ell(a, cx-14, b-40, 3, 3) | ell(a, cx+14, b-40, 3, 3); mets(a, j, M_BOIS, np.where(Y < b-41, 3, np.where(X > cx+8, 3, 2)))
    a[(X == cx+1) & (Y > b-36) & (Y < b-4), :3] = rgb(T)[4]
    for k in range(4): z = (np.abs(Y-(b-30+k*4)-(X-cx)*.35) < 1.6) & (np.abs(X-cx) < 5); mets(a, z, CORDE, np.where(X > cx+1, 3, 2))      # le cordage, enroulé sur la verge
    z = (np.abs(np.hypot((X-cx-9)/7, (Y-b+20)/9)-1) < .2) & (X > cx+3); mets(a, z, CORDE, np.where(Y < b-22, 3, 2)); sol(a, rect(a, cx-22, y0-12, cx+13, y0+2)); return fini(a, cx, y0)
def garnie(nom, tier=3, qui={}, ferme=(), etat=True):
    """tout ce qui se tient sur la place : les étals et ce qui la meuble"""
    import marche as MC, dehors as DH; _, _, pays, _, D = __import__('plan').COEURS[nom]
    P = dict(fontaine=lambda: fontaine(pays), reverbere=lambda: DH.reverbere(1, pays), mat=lambda: MC.mat(pays), arbre=lambda: arbre(pays), charrette=MC.charrette, caisses=lambda: MC.tas(0), sacs=lambda: MC.tas(1), fanions=lambda: MC.fanions(356, 66, 22), ancre=ancre, filet=lambda: (lambda i: (i, i.width//2, i.height-3))(__import__('bourg').filet()))
    sol_ = [(-879-0, lambda I, X, Y: DH.dans(I, rose(-2), X, Y))] if pays == 'port' else []
    return etals(nom, tier, qui, ferme)+sol_+[(y, lambda I, X, Y, s=s, x=x, y=y: DH.dans(I, P[s](), X+x, Y+y)) for s, x, y in D]
# ─── un jour de marché, pour le voir : qui tient quelle place, qui passe ───
def clients(n, *L, nom=0):
    """devant chaque place d'un étal (n : son numéro), un client ou personne"""
    import plan as PL, marche as MC; _, sens, x, y = PL.COEURS[('la place du port', "le marché des montagnes, à l'ouest du pont", "le marché des montagnes, à l'est du pont")[nom]][3][n]
    return [(i, x+MC.TIERS[3][1][k], y+42, 'N') if not sens else (i, x+sens*(MC.L34[3][1][k]+2), y-MC.L34[3][1][k]//2+27, 'NO' if sens > 0 else 'NE') for k, i in enumerate(L) if i]
JOUR = {'le marché des plaines': ((89.7, 57.2, 96.3, 64.8), {'la place des plaines': ({0: ('perrine_troquet', 'josse_sillon', 'guillemette_sillon'), 1: ('mahiet_bourse', None, 'eudes_grattepapier'), 3: ('ysengrin_bonmarche', 'lou_martel', None), 4: ('arnoul_glaneur', 'ermessinde_motte', 'thomas_javelle'), 5: ('mathurin_lepierre', 'evrard_rabot', None),  6: ('alan_comptoir', 'corentin_plume', 'erell_sansport'), 7: (None, 'pacome_batier', 'griselidis_racine'), 8: ('hersent_martelot', 'hugues_caillou', 'gilles_lepierre'), 9: ('ermeline_colporte', 'briac_enclume', 'gaspard_martel'), 10: ('alix_javelle', None, 'raoul_gerbier'), 11: ('judikael_rouille', 'morwenna_rouille', 'kristen_pioche')}, (2,), [
        ('clemence_hautepierre', -183, -290, 'N'), ('jeannot_verseau', -128, -286, 'N'), ('youenn_galerie', -22, -288, 'N'), ('ysabeau_meule', 62, -290, 'N'), ('odon_farinier', 90, -262, 'NO'), ('perceval_fendoir', -96, -262, 'NO'), ('marguerite_blutoir', 240, -172, 'NE'), ('gisele_toison', 286, -148, 'NE'),
        ('baudri_souche', 240, 20, 'NE'), ('goulven_sardine', 318, 58, 'NE'), ('sybille_cognee', 240, 208, 'NE'), ('aude_petrin', 284, 234, 'NE'), ('perrin_sansterre', 256, 318, 'E'), ('jehanne_labeche', -240, 110, 'NO'), ('gervais_labeche', -284, 132, 'NO'), ('rozenn_goemon', -240, 306, 'NO'),
        ('katell_maree', -286, 330, 'NO'), ('thierry_belant', -128, 268, 'N'), ('barnabe_plumet', 42, 270, 'N'), ('enguerrand_lecorce', 128, 266, 'N'), ('anselme_copeau', -42, 266, 'N'), ('hodierne_vadrouille', -128, 448, 'N'), ('ivon_tenaille', -84, 452, 'N'), ('jacquemin_meule', 42, 450, 'N'), ('yannick_maree', 86, 454, 'N'),
        ('lambert_gravier', 128, 450, 'NO'), ('helene_lafronde', -90, -180, 'E'), ('agnes_rudebrise', -290, -70, 'E'), ('hugo_ferrand', 246, 424, 'N'), ('fulbert_petrin', 104, 44, 'O'), ('fanch_bigorneau', -98, 58, 'E'), ('isembard_crouton', 126, -176, 'SO'), ('mathilde_boncru', -190, 44, 'S'),
        ('tugdual_serpolet', -268, -330, 'S'), ('pernelle_caillou', -246, -206, 'O'), ('bleuenn_gosier', -34, 82, 'N'), ('rolande_houlette', 20, 86, 'N'), ('gautier_roussel', -276, 440, 'N'), ('berthe_gerbier', 176, -26, 'S'), ('berthilde_fuseau', -62, -182, 'O')])}),
 'le marché du port': ((29.6, 60.4, 37.2, 68.4), {'la place du port': ({0: ('mahiet_bourse', 'eudes_grattepapier', 'hersent_martelot'), 1: ('pacome_batier', None, 'ysengrin_bonmarche'), 2: ('perrine_troquet', 'josse_sillon', None), 3: ('arnoul_glaneur', 'ermessinde_motte', 'thomas_javelle'), 4: ('alan_comptoir', 'lou_martel', 'corentin_plume'), 6: ('hugues_caillou', None, 'gilles_lepierre'), 7: ('erell_sansport', 'griselidis_racine', 'judikael_rouille'), 8: ('briac_enclume', None, 'gaspard_martel'), 9: ('mathurin_lepierre', 'evrard_rabot', None), 10: (None, 'ermeline_colporte', None), 11: ('alix_javelle', 'raoul_gerbier', 'guillemette_sillon')}, (5,),
        [*clients(0, 'goulven_sardine', None, 'katell_maree'), *clients(1, 'yannick_maree'), *clients(2, 'youenn_galerie', 'kristen_pioche'), *clients(3, None, 'rozenn_goemon', 'fanch_bigorneau'), *clients(4, 'morwenna_rouille', None, 'tugdual_serpolet'), *clients(6, 'gisele_toison', None, 'thierry_belant'), *clients(7, None, 'clemence_hautepierre', 'odon_farinier'), *clients(8, 'bleuenn_gosier', None, 'jeannot_verseau'), *clients(9, 'perceval_fendoir', 'ysabeau_meule'), *clients(10, None, 'perrin_sansterre'), *clients(11, 'baudri_souche', None, 'barnabe_plumet'),
         ('helene_lafronde', -300, 22, 'E'), ('lambert_gravier', -214, -52, 'O'), ('sybille_cognee', 150, -186, 'SO'), ('pernelle_caillou', 116, -300, 'S'), ('hugo_ferrand', 288, -190, 'O'), ('isembard_crouton', 296, 402, 'E'), ('jacquemin_meule', 344, 396, 'O'), ('rolande_houlette', -200, 96, 'NE'), ('gautier_roussel', 60, 96, 'NO')])}),
 'le marché des montagnes': ((42.0, 12.0, 58.0, 18.9), {"le marché des montagnes, à l'ouest du pont": ({0: ('perrine_troquet', 'josse_sillon', None), 1: ('pacome_batier', None, 'ysengrin_bonmarche'), 2: ('mahiet_bourse', 'eudes_grattepapier', 'hersent_martelot'), 3: ('alan_comptoir', 'corentin_plume', 'erell_sansport'), 4: ('arnoul_glaneur', None, 'thomas_javelle')}, (5,),
        [*clients(0, 'berthilde_fuseau', None, 'isembard_crouton', nom=1), *clients(1, 'gisele_toison', None, 'thierry_belant', nom=1), *clients(2, None, 'rolande_houlette', nom=1), *clients(3, 'hugues_caillou', 'gilles_lepierre', nom=1), *clients(4, None, 'fanch_bigorneau', 'katell_maree', nom=1), ('hugo_ferrand', 126, 112, 'E'), ('odon_farinier', -120, 150, 'O'), ('youenn_galerie', -420, 128, 'E'), ('kristen_pioche', -380, 136, 'E'), ('ysabeau_meule', -8, 84, 'N'), ('bleuenn_gosier', -270, 190, 'NE')]),
   "le marché des montagnes, à l'est du pont": ({0: ('briac_enclume', 'judikael_rouille', None), 1: ('mathurin_lepierre', None, 'evrard_rabot'), 2: (None, 'ermeline_colporte', None), 3: ('ermessinde_motte', 'alix_javelle', 'raoul_gerbier'), 4: ('griselidis_racine', 'gaspard_martel', None), 5: ('lou_martel', None, None)}, (),
        [*clients(0, None, 'pernelle_caillou', nom=2), *clients(1, 'perceval_fendoir', None, 'baudri_souche', nom=2), *clients(2, None, 'jeannot_verseau', nom=2), *clients(3, 'lambert_gravier', 'clemence_hautepierre', nom=2), *clients(4, 'goulven_sardine', 'tugdual_serpolet', nom=2), ('agnes_rudebrise', -200, 116, 'O'), ('barnabe_plumet', 128, 130, 'E'), ('anselme_copeau', 470, 118, 'O'), ('sybille_cognee', 520, 130, 'O'), ('rozenn_goemon', 6, 86, 'N'), ('yannick_maree', 300, 178, 'NE')])})}
def fond(coin):
    """le lieu sans ses étals ni ses gens"""
    import monde as MO, place as P_
    vide_, P_.garnie = P_.garnie, lambda nom: [q for q in vide_(nom) if q[0] < -800]
    try: return MO.lieu(*coin).rend()
    finally: P_.garnie = vide_
def scene(nom='le marché des plaines', fond_=None):
    """la vraie place, un jour de marché ; fond_ : son sol déjà dessiné (pour aller vite)"""
    import plan as PL, vie as VI, taverne as TV
    coin, places = JOUR[nom]; im = (fond_ or fond(coin)).convert('RGBA'); L = []
    for p, (qui, ferme, gens) in places.items():
        X, Y = (round((q-c)*160) for q, c in zip(PL.COEURS[p][:2], coin)); L += [(Y+y, lambda I, f=f, X=X, Y=Y: f(I, X, Y)) for y, f in garnie(p, 3, qui, ferme) if y > -800]; L += [(Y+y, lambda I, i=i, x=X+x, y=Y+y, v=v: VI.pose_(I, x, y, (*TV.metier(i), i), v)) for i, x, y, v in gens]
    [f(im) for _, f in sorted(L, key=lambda q: q[0])]; return im.convert('RGB')
if __name__ == '__main__' and sys.argv[1:2] == ['marche']: import place as P_; P_.scene(*sys.argv[3:4]).save(sys.argv[2])
elif __name__ == '__main__':
    import sols as SO
    w, h = 940, 920; g = np.array(SO.matiere('herbe'))[..., :3]; Y, X = np.mgrid[:h, :w]; im = g[Y % 256, X % 256].astype(int); m = forme(w, h, 46, 44, 46+848, 44+832); pose(im, m, 470, 490, sys.argv[2] if len(sys.argv) > 2 else 'plaines', (46, 44, 894, 876)); Image.fromarray(im.astype(np.uint8)).save(sys.argv[1])
