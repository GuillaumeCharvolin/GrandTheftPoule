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
def pose(im, m, cx, cy, pays='plaines', cadre=None, rayons=8, R=(76, 150)):
    """im : l'image (h, l, 3 ou 4) ; m : la place ; (cx, cy) : son cœur ; cadre : ses quatre bords"""
    from pave import ecart
    o = im[..., :3].astype(float); h, w = m.shape; Y, X = np.mgrid[:h, :w].astype(float); dx, dy = X-cx, (Y-cy)/APLATI; q = np.hypot(dx, dy); an = np.arctan2(dy, dx); E = ecart(m, 40)
    P = hx(PAVES[pays]); br, pi = BR.MURS[pays]; B = np.vstack([np.array(br[0]), np.array(br[1]), np.array(br[2]), np.array(br[3]), np.array(br[4]), np.array(br[5])]).astype(float); C = np.array(pi, float); C = np.vstack([C[0]*.8, C[0], (C[0]+C[1])/2, C[1], (C[1]+C[2])/2, C[2], C[3]])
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
ASSIS = ('.......kCDDDDEk.........', '.......kDEEEDEk.........', '......kCDEEEEDEk........', '......kCDEEEEDEk..kk....', '.....kBCDEEEEDDEkkEEk...', '.....kBCDDEEEDDEkkEEEk..', '....kBCCDDEEDDDDEkDDEEk.', '....kBCCDDDEDDDDEkDDDEk.', '...kBCCCDDDDDDDDDEkDDDEk', '...kBCCkCDDDDDkDDEkDDDEk', '...kBCCkBCDDDCkDDEkCDDDk', '...kBCCkBCDkDCkDDEkCDDDk', '...kBCCkBCDkDCkDDDkCDDk.', '...kBCCkBCDkDCkDDkCDDDk.', '...kABBkBCDkDCkCkCCDDk..', '....kkkBCCDkDDEkkkkkk...', '......kkkkkkkkkk........')      # le corps d'un renard assis, sa queue ramenée à droite ; la tête est celle de sa bannière
BRONZE = '16302c 28524a 40786a 66a48e a6d8c0'
@functools.lru_cache(None)
def fontaine(pays='plaines'):
    """le cœur de la place, à son dernier niveau : le puits est devenu une fontaine. Une marche, un bassin de brique à la margelle claire, une vasque qui déborde, et la bête du royaume en bronze verdi"""
    import dehors as DH, sols as SO
    from dehors import vide, rgb, autour, mets, grille, ell, rect, colle, lettres, sol, fini, tour, groupe, rends, T_, gam
    from volumes import pave
    B, C = BR.cinq(pays); a = vide(170, 190); cx, y0 = 85, 150; Y, X = grille(a); K_ = .7
    L = [tour(0, -38, 0, 7, ((0, 60), (7, 60)), C, 'briques', g=groupe(), h=7, l=21, k_=K_, dt=0, r=60)]; i, ox, oy = rends(L, 170, 190); colle(a, i, cx-ox, y0-oy)
    L = [tour(0, -38, 7, 22, ((7, 46), (22, 46)), B, 'briques', g=(g := groupe()), h=5, l=13, k_=K_, dt=1, r=46), tour(0, -38, 22, 28, ((22, 49), (28, 49)), C, 'briques', g=groupe(), h=6, l=19, k_=K_, dt=1, r=49)]; i, ox, oy = rends(L, 170, 190); colle(a, i, cx-ox, y0-oy)
    e = np.array(SO.matiere('eau'))[..., :3].astype(int); ey = y0-38-28+0
    def nappe(x, y, l, h, fond=5):
        m = ell(a, x, y, l, h); a[autour(m) & ~m] = (0, 0, 0, 255); a[m, :3] = e[(Y+40) % 256, (X+90) % 256][m]; a[m, 3] = 255; haut = m & ~ell(a, x, y+fond, l, h); a[haut, :3] = rgb(C)[1]; a[haut & (X % 15 == 0), :3] = rgb(C)[0]; b = m & ~haut & autour(haut, 2); a[b, :3] = (14, 48, 72); o = m & ~haut & (X < x-l*.45-(Y-y)*.4); a[o, :3] = (a[o, :3]*.78).astype(int); return m & ~haut
    eau = nappe(cx, y0-38-26, 41, 28, 5)
    def onde(x, y, l, h):      # l'eau tombe là : un rond clair, qui s'ouvre
        for k, (c, f) in enumerate((('c0ecf0', 1.), ('58b0c0', 1.7))): d = np.hypot((X-x)/(l*f), (Y-y)/(h*f)); a[eau & (np.abs(d-1) < .16/f) & ((X*3+Y) % 7 > k*2), :3] = rgb(gam(c))[0]
    by = y0-38-22; L = [pave(-10, 10, -48, -30, 20, 58, B, 'maconne', h=6, l=11, g=(g := groupe()), dt=1), pave(-11.5, 11.5, -49, -28.5, 20, 27, C, 'uni', g=g, dt=1)]; i, ox, oy = rends(L, 170, 190); colle(a, i, cx-ox, y0-oy)
    L = [tour(0, -39, 56, 60, ((56, 12), (60, 21)), C, 'uni', g=(g := groupe()), k_=K_, dt=0), tour(0, -39, 60, 66, ((60, 23), (66, 24)), C, 'briques', h=6, l=15, g=g, k_=K_, dt=1, r=24)]; i, ox, oy = rends(L, 170, 190); colle(a, i, cx-ox, y0-oy)
    nappe(cx, y0-39-64, 20, 13, 3); bas = y0-39-64
    L = [pave(-8, 8, -46, -33, 62, 72, C, 'uni', g=groupe(), dt=1)]; i, ox, oy = rends(L, 170, 190); colle(a, i, cx-ox, y0-oy); z_ = rgb(gam(BRONZE)); lettres(a, cx+1, y0-104, ASSIS, T_('ABCDE', gam(BRONZE))); t_ = vide(170, 190); DH.sigle(t_, cx, y0-104-28, pays, tuple(gam(BRONZE)[i] for i in (0, 2, 2, 2, 4))); q_ = t_[..., 3] > 0; a[autour(q_) & ~q_] = (0, 0, 0, 255); a[q_] = t_[q_]; f_ = q_ & (t_[..., :3] == z_[2]).all(-1); a[f_ & (X > cx+3), :3] = z_[3]; a[f_ & ~np.roll(q_, 1, 0), :3] = z_[4]
    for x, h in ((-22, 45), (22, 45), (-13, 52), (13, 52), (0, 55)):      # la vasque déborde en cinq filets
        yh = bas+round(13*math.sqrt(max(0, 1-(x/24)**2)))+2; yb = yh+h-7
        for y in range(yh, yb): t = (y-yh)/(yb-yh); w = 1 if t < .75 else 2; a[y, cx+x-w+1:cx+x+w+1, :3] = rgb(gam('a8dce8 e8fafc 7cc4d8'))[(y//3+x) % 3]; a[y, cx+x-w+1:cx+x+w+1, 3] = 255; a[y, cx+x-w, :3] = rgb(gam('2c6c98'))[0] if eau[y, cx+x-w] else (a[y, cx+x-w, :3]*.7).astype(int)
        onde(cx+x, yb, 5, 2.6); [a.__setitem__((yb-1+q, cx+x+p, slice(0, 3)), (236, 250, 252)) for p, q in ((-3, 0), (3, -1), (-1, 1), (1, 1))]
    sol(a, ell(a, cx-7, y0-36, 60, 41)); return fini(a, cx, y0)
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
    """un chêne de l'île, dans une bordure de pierre taillée ouverte au milieu des pavés"""
    import arbres as A, sols as SO
    from dehors import vide, rgb, autour, grille, colle, sol, fini, groupe, rends, rect
    from volumes import pave
    from arbres import gam
    B, C = BR.cinq(pays); q = np.array(A.chene()).astype(int); h, w = q.shape[:2]; a = vide(w+40, h+40); cx, y0 = 20+A.CX, 20+A.SOL+15; Y, X = grille(a); g = groupe()
    L = [pave(-27, 27, -36, 0, 0, 7, C, 'maconne', h=7, l=18, g=g, dt=1)]; i, ox, oy = rends(L, 90, 80); colle(a, i, cx-ox, y0-oy)
    m = rect(a, cx-21, y0-7-30, cx+20, y0-7-7); a[autour(m) & ~m] = (0, 0, 0, 255); t = np.array(SO.matiere('herbe'))[..., :3].astype(int); a[m, :3] = t[(Y+60) % 256, (X+30) % 256][m]; a[m, 3] = 255; o = m & (Y < y0-7-27); a[o, :3] = (a[o, :3]*.6).astype(int)
    q[..., :3][q[..., 3] < 255] = 0; colle(a, Image.fromarray(q.astype(np.uint8)), cx-A.CX, y0-22-A.SOL)
    for x, y, c in ((-17, 12, 'e8d060'), (-12, 25, 'f0ece0'), (-18, 22, 'e8d060'), (14, 11, 'f0ece0'), (17, 20, 'e8d060'), (12, 26, 'f0ece0')): v = y0-7-32+y; a[v-1:v+1, cx+x:cx+x+2, :3] = rgb(gam(c))[0]; a[v+1, cx+x+(x > 0), :3] = rgb(gam('4c9a3c'))[0]
    sol(a, rect(a, cx-34, y0-33, cx+20, y0+2)); return fini(a, cx, y0)
def garnie(nom, tier=3, qui={}, ferme=(), etat=True):
    """tout ce qui se tient sur la place : les étals et ce qui la meuble"""
    import marche as MC, dehors as DH; _, _, pays, _, D = __import__('plan').COEURS[nom]
    P = dict(fontaine=lambda: fontaine(pays), reverbere=lambda: DH.reverbere(1, pays), mat=lambda: MC.mat(pays), arbre=lambda: arbre(pays), charrette=MC.charrette, caisses=lambda: MC.tas(0), sacs=lambda: MC.tas(1), fanions=lambda: MC.fanions(356, 66, 22))
    return etals(nom, tier, qui, ferme)+[(y, lambda I, X, Y, s=s, x=x, y=y: DH.dans(I, P[s](), X+x, Y+y)) for s, x, y in D]
# ─── un jour de marché, pour le voir : qui tient quelle place, qui passe ───
JOUR = {'la place des plaines': ((89.7, 57.2, 96.3, 64.8), {0: ('perrine_troquet', 'josse_sillon', 'guillemette_sillon'), 1: ('mahiet_bourse', None, 'eudes_grattepapier'), 3: ('ysengrin_bonmarche', 'lou_martel', None), 4: ('arnoul_glaneur', 'ermessinde_motte', 'thomas_javelle'), 5: ('mathurin_lepierre', 'evrard_rabot', None),  6: ('alan_comptoir', 'corentin_plume', 'erell_sansport'), 7: (None, 'pacome_batier', 'griselidis_racine'), 8: ('hersent_martelot', 'hugues_caillou', 'gilles_lepierre'), 9: ('ermeline_colporte', 'briac_enclume', 'gaspard_martel'), 10: ('alix_javelle', None, 'raoul_gerbier'), 11: ('judikael_rouille', 'morwenna_rouille', 'kristen_pioche')}, (2,), [
        ('clemence_hautepierre', -183, -290, 'N'), ('jeannot_verseau', -128, -286, 'N'), ('youenn_galerie', -22, -288, 'N'), ('ysabeau_meule', 62, -290, 'N'), ('odon_farinier', 90, -262, 'NO'), ('perceval_fendoir', -96, -262, 'NO'), ('marguerite_blutoir', 240, -172, 'NE'), ('gisele_toison', 286, -148, 'NE'),
        ('baudri_souche', 240, 20, 'NE'), ('goulven_sardine', 318, 58, 'NE'), ('sybille_cognee', 240, 208, 'NE'), ('aude_petrin', 284, 234, 'NE'), ('perrin_sansterre', 256, 318, 'E'), ('jehanne_labeche', -240, 110, 'NO'), ('gervais_labeche', -284, 132, 'NO'), ('rozenn_goemon', -240, 306, 'NO'),
        ('katell_maree', -286, 330, 'NO'), ('thierry_belant', -128, 268, 'N'), ('barnabe_plumet', 42, 270, 'N'), ('enguerrand_lecorce', 128, 266, 'N'), ('anselme_copeau', -42, 266, 'N'), ('hodierne_vadrouille', -128, 448, 'N'), ('ivon_tenaille', -84, 452, 'N'), ('jacquemin_meule', 42, 450, 'N'), ('yannick_maree', 86, 454, 'N'),
        ('lambert_gravier', 128, 450, 'NO'), ('helene_lafronde', -90, -180, 'E'), ('agnes_rudebrise', -290, -70, 'E'), ('hugo_ferrand', 246, 424, 'N'), ('fulbert_petrin', 104, 44, 'O'), ('fanch_bigorneau', -98, 58, 'E'), ('isembard_crouton', 126, -176, 'SO'), ('mathilde_boncru', -190, 44, 'S'),
        ('tugdual_serpolet', -268, -330, 'S'), ('pernelle_caillou', -246, -206, 'O'), ('bleuenn_gosier', -34, 82, 'N'), ('rolande_houlette', 20, 86, 'N'), ('gautier_roussel', -276, 440, 'N'), ('berthe_gerbier', 176, -26, 'S'), ('berthilde_fuseau', -62, -182, 'O')])}
def scene(nom='la place des plaines', fond=None):
    """la vraie place, un jour de marché ; fond : son sol déjà dessiné (pour aller vite)"""
    import monde as MO, plan as PL, vie as VI, taverne as TV
    coin, qui, ferme, gens = JOUR[nom]; L = garnie(nom, 3, qui, ferme); X, Y = (round((q-c)*160) for q, c in zip(PL.COEURS[nom][:2], coin))
    if fond is None: vide_, globals()['garnie'] = garnie, lambda nom: []; fond = MO.lieu(*coin).rend(); globals()['garnie'] = vide_
    im = fond.convert('RGBA'); L += [(y, lambda I, X, Y, i=i, x=x, y=y, v=v: VI.pose_(I, X+x, Y+y, (*TV.metier(i), i), v)) for i, x, y, v in gens]; [f(im, X, Y) for _, f in sorted(L, key=lambda q: q[0])]; return im.convert('RGB')
if __name__ == '__main__' and sys.argv[1:2] == ['marche']: import place as P_; P_.scene().save(sys.argv[2])
elif __name__ == '__main__':
    import sols as SO
    w, h = 940, 920; g = np.array(SO.matiere('herbe'))[..., :3]; Y, X = np.mgrid[:h, :w]; im = g[Y % 256, X % 256].astype(int); m = forme(w, h, 46, 44, 46+848, 44+832); pose(im, m, 470, 490, sys.argv[2] if len(sys.argv) > 2 else 'plaines', (46, 44, 894, 876)); Image.fromarray(im.astype(np.uint8)).save(sys.argv[1])
