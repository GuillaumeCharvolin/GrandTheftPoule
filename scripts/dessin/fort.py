"""La muraille choisie (27/12) : brique sombre et pierre verte (B1), contreforts, fenêtre allumée. Ses pièces et leur assemblage ; jamais de mur en biais.
python3 fort.py → art/kit/muraille.png"""
import sys; sys.dont_write_bytecode = True
import os, math, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import briques as BR, escaliers as ES
from base import ART, nuance, cerne, ferme, colle, hx, affine, doubles, ombre
from briques import creneaux
STYLE = dict(BR.B1, nom='La muraille des plaines', fenetre=1); HAUT = 66; EP = 23; R_T = 42; H_T, HP_ = 122, 32      # la hauteur du mur ; la demi-épaisseur d'un côté ; la demi-largeur d'une tour, toit compris ; sa hauteur
img = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def pan(s, w, g=1, av=None, ar=None, bouts=(0, 0), dehors=False, tours=(0, 0), trous=(), sans=()):
    """un mur qui nous fait face, d'une tour à l'autre. av, ar : où vont les merlons de devant et de derrière ; bouts : ce bout se voit (à gauche, à droite) ; dehors : la face extérieure, avec ses contreforts ; tours : une tour à ce bout ; trous : pas de parapet ici, un escalier y arrive ; sans : pas de contrefort ici (une arche)"""
    av, ar = av or (0, w), ar or (0, w); a = np.zeros((106, w, 4), int); d, m, c, l = s['bord']; M = BR.merlon(s); P = 32; dv, de = sum((creneaux(p, q, P) for p, q in zip([av[0]]+[v for _, v in sorted(trous)], [u for u, _ in sorted(trous)]+[av[1]])), []), creneaux(*ar, P)
    b = np.zeros((11, w, 4), int); b[6:, :, :3] = m; b[8:, :, :3] = d; b[6:, :, 3] = 255; colle(a, cerne(b), 0, 0)
    for x in de: colle(a, M[:10], x-1, 0)
    a[10:36, :, :3] = s['sol'](w, 26, g); a[10:36, :, 3] = 255; f = a[10:14, :, :3]; nuance(f, np.ones(f.shape[:2], bool), -2)
    a[36] = (0, 0, 0, 255); a[37:39, :, :3] = c; a[39, :, :3] = m; a[37:40, :, 3] = 255; f = s['face'](w, 66, g).copy(); BR.rang_clair(f, 56, 66, s['bord']); X = np.arange(w); Y = np.arange(66)[:, None]*np.ones(w, int)
    nuance(f, Y < 4, -2); nuance(f, (Y >= 4) & (Y < 9+(X//7*5 % 4)), -1); nuance(f, Y > 62, -1); a[40:, :, :3] = f; a[40:, :, 3] = 255; a[40, :, :3] = np.minimum(a[40, :, :3], d//2); a[105] = (0, 0, 0, 255)
    for u, v in trous: a[36:41, u+1:v-1, :3] = c
    for x in dv: colle(a, M, x-1, 25)
    f = a[..., :3]; YY, XX = np.mgrid[:106, :w]
    if tours[1]: bd = w-KM_R-13; nuance(f, (XX > bd+(YY//9 % 2)) & (YY > 39) & (YY < 105), -2); nuance(f, (XX > bd+5) & (YY > 10) & (YY < 36), -1)      # l'ombre de la tour sur le mur, à gauche d'elle
    a = np.pad(a, ((0, 4), (0, 0), (0, 0)))
    if dehors:
        tous = [(p+18+q)//2 for p, q in zip(dv, dv[1:])]; P_ = []; bornes = [av[0], *(v for q in sorted(sans) for v in q), av[1]]
        for u, v in zip(bornes[::2], bornes[1::2]):      # de chaque côté d'une arche, des contreforts à la même distance
            L = v-u; n = round(L/96); vides = [q for q in tous if u <= q <= v]; p_ = sorted({min(vides, key=lambda q: abs(q-(u+L*(k+1)/(n+1)))) for k in range(n)}) if vides else []
            P_ += [min(vides, key=lambda q: abs(q-(u+v)/2))] if len(p_) == 2 and p_[1]-p_[0] < 60 else p_      # un mur court n'en a qu'un, au milieu
        for x in P_:
            z = a[50:105, max(0, x-13):x-8, :3]; z[:] = (z*.7).astype(int); colle(a, BR.contrefort(s), x-8, 48)
    for k, x in ((0, 0), (1, w-1)):
        if bouts[k]: a[7:106, x] = (0, 0, 0, 255)
    I = img(affine(a, d)); I.dv = dv; return I
KM_R = 37      # la demi-largeur du corps d'une tour
@functools.lru_cache(None)
def cadre_(droite, bord=None):
    """une porte dans le côté d'une tour, là où un mur de face arrive : on ne voit pas le battant, seulement son encadrement qui dépasse de la tour (R, 28/12 : « on ne voit pas la porte mais au moins on comprend qu'il y en a une »). C'est celui de `petite_porte`, coupé au ras du montant (deux pixels de plus) : linteau, montant, seuil. Contre la tour : à gauche si droite=1 ; le bas : le seuil"""
    a = np.array(petite_porte(dict(STYLE, bord=bord or STYLE['bord']))).astype(int); a = a if droite else a[:, ::-1]; q = a[:, [22, 23, 24, 25, 26, 27, 27, 28, 28, 29, 30, 31]]; q[12:40, :3] = 0; q = q[:, 3:]; q[12:40, 0] = q[12:40, 1]; q[:, 0][q[:, 0, 3] == 0] = 0
    k = 1. if droite else .8; q[..., :3] = (q[..., :3]*k).astype(int); return img(q if droite else q[:, ::-1])
def cote(s, h, g=None, dr=None, tg=(), td=()):
    """un mur vu d'en haut, qui vient vers nous : les dalles au milieu, un parapet et ses merlons de chaque côté. g, dr : d'où à où va le parapet de gauche, de droite (plus court là où un autre mur s'ouvre) ; tg, td : là où un escalier arrive, pas de parapet"""
    d, m, c, l = s['bord']; w = 2*EP; a = np.zeros((h, w, 4), int); sol = s['sol'](max(h, 60), 26, 2).transpose(1, 0, 2)[:h]; a[:, 10:36, :3] = sol; a[:, 10:36, 3] = 255
    for x, T in ((0, tg), (36, td)):
        for u, v in T: a[u:v, x:x+10, :3] = sol[u:v, 3:13]; a[u:v, x:x+10, 3] = 255; a[[u, v-1], x:x+10, :3] = 0
    coupe = lambda q, T: list(zip([q[0]]+[v for _, v in T], [u for u, _ in T]+[q[1]]))
    for x, (u, v) in [(0, q) for q in coupe(g or (0, h), tg)]+[(36, q) for q in coupe(dr or (0, h), td)]:
        if v <= u: continue
        a[u:v, x:x+10, 3] = 255; a[u:v, x+1:x+9, :3] = m; a[u:v, x+7:x+9, :3] = c; a[u:v, [x, x+9], :3] = 0
        if x: a[u:v, 33:36, :3] = (sol[u:v, 23:26]*.72).astype(int)      # l'ombre du parapet de droite, qui tombe à gauche
        else: a[u:v, 10:12, :3] = d; a[u:v, 12, :3] = m
        for y in creneaux(u, v, 32, 20) if v-u > 30 else []:
            a[y:y+21, x:x+10, :3] = 0; a[y+1:y+15, x+1:x+9, :3] = c; a[y+1:y+4, x+4:x+9, :3] = l; a[y+1:y+9, x+7:x+9, :3] = l; a[y+15:y+20, x+1:x+9, :3] = m; a[y+15, x+1:x+9, :3] = d; a[y+16:y+20, x+1:x+3, :3] = d
    return img(affine(a, d))
def angle(s, sorte, droite):
    """la pierre d'angle : un merlon en L, de la même taille que les autres, qui tourne avec le mur. sorte : le coin de dehors ou de dedans, d'un côté qui vient du fond ou qui part vers nous ; droite : ce coin est à droite. Rend l'image et sa place (x depuis le bord gauche du côté, y depuis le haut du mur)"""
    d, m, c, l = s['bord']; B, f_ = {'dehors, fond': (((1, 13, 9, 31), (1, 26, 19, 31)), (10, 10)), 'dedans, fond': (((37, -11, 45, 6), (37, 1, 55, 6)), (4, 4)), 'dehors, devant': (((1, 1, 19, 6), (1, 1, 9, 16)), (4, 5)), 'dedans, devant': (((37, 26, 55, 31), (37, 26, 45, 40)), (10, 5))}[sorte]
    oy, W, H = -14, 60, 66; T, F = np.zeros((H, W), bool), np.zeros((H, W), bool)      # le dessus, la face
    for (x0, y0, x1, y1), k in zip(B, f_): T[y0-oy:y1-oy, x0:x1] = True; F[y1-oy:y1-oy+k, x0:x1] = True
    if droite: T, F = [np.roll(q[:, ::-1], 46-W, 1) for q in (T, F)]
    ox = 0
    if droite: T, F, ox = np.roll(T, 14, 1), np.roll(F, 14, 1), 14
    F &= ~T; a = np.zeros((H, W, 4), int); a[T, :3] = c; a[F, :3] = m; a[T | F, 3] = 255; g = lambda q, dx, dy: np.roll(np.roll(q, dx, 1), dy, 0); xs = np.nonzero(T.any(0))[0]; X = np.arange(W)[None]
    a[T & ~(g(T, 0, 1) & g(T, 0, 2)) & (X > xs[0]+(xs[-1]-xs[0])*.4), :3] = l; a[T & ~(g(T, -1, 0) & g(T, -2, 0)), :3] = l; a[F & g(T, 0, 1), :3] = d; a[F & ~(g(F, 1, 0) & g(F, 2, 0)) & ~g(T, 1, 0), :3] = d
    return img(cerne(a)), -ox, oy
def porte(s, w=228, ouv=172, baissee=False):
    """la porte : un arc bas en pierres claires ; dessous on voit la route, dans l'ombre du passage ; la herse relevée pend de la voûte, ses pointes en bas"""
    d, m, c, l = s['bord']; H = 134; a = np.zeros((H, w, 4), int); t = np.array(pan(s, w, 5, (18, w-18), (18, w-18))).astype(int); a[:40] = t[:40]; f = s['face'](w, H-40, 9).copy(); BR.rang_clair(f, H-50, H-40, s['bord']); Y, X = np.mgrid[:H, :w]; a[40:, :, :3] = f; a[40:, :, 3] = 255; F = a[..., :3]; nuance(F, (Y > 40) & (Y < 45), -2); nuance(F, (Y >= 45) & (Y < 50+(X//7*5 % 4)), -1); a[40, :, :3] = d//2
    cx = w/2-.5; R = ouv/2; ay, e = 88, 28; arc = lambda D: ay-(e+D)*np.sqrt(np.maximum(0, 1-((X-cx)/(R+D))**2)); A = np.abs(X-cx); dans = (A <= R) & (Y >= arc(0)); tour_ = (A <= R+10) & (Y >= arc(10)) & ~dans
    an = np.degrees(np.arctan2((ay-Y)*R/e, X-cx)) % 360; bas = Y >= ay; k = np.where(bas, 40+(Y-ay)//12, (an//12)).astype(int); joint = np.where(bas, (Y-ay) % 12 == 11, np.abs(an % 12-6) > 5.4); T = np.array([m, c, (np.array(m)+c)//2])[k % 3]; F[tour_] = T[tour_]; F[tour_ & joint] = d; q = tour_ & (Y < arc(10)+1.6) & ~bas & ~joint; F[q] = l; q = tour_ & bas & (X > cx) & (A > R+8); F[q] = l; q = tour_ & bas & (X < cx) & (A > R+8); F[q] = d
    a[dans] = 0; p = np.pad(a[..., 3] > 0, 1, mode='edge'); z = (~p[:-2, 1:-1] | ~p[2:, 1:-1] | ~p[1:-1, :-2] | ~p[1:-1, 2:]) & (a[..., 3] > 0) & (Y > 45); a[z] = (0, 0, 0, 255); a[H-1, a[H-1, :, 3] > 0] = (0, 0, 0, 255); a = affine(a, d)
    voile = np.where(Y < arc(0)+7, 205, np.where(Y < arc(0)+20, 170, np.where(Y < H-16, 135, np.where(Y < H-7, 95, 55)))); a[dans] = 0; a[dans, 3] = voile[dans]; a[dans, :3] = (8, 8, 16)      # l'ombre du passage, posée sur la route : on voit toujours ses pierres
    fer = hx('1c212c 3a4456 5c6a82 94a2b8'); u = (X-int(round(cx))+6) % 14; bout = 86 if not baissee else H; barre = dans & (u >= 4) & (u <= 7) & (Y < bout+7-np.abs(u-5.5).astype(int)*3)      # un barreau tombe juste au milieu
    a[barre] = (*fer[1], 255); a[barre & (u == 6), :3] = fer[2]; a[barre & (u == 7), :3] = fer[0]; a[barre & (u == 4), :3] = fer[0]
    for y in ((68, 80) if not baissee else range(68, H-8, 14)): t_ = dans & (Y >= y) & (Y < y+5); a[t_] = (*fer[1], 255); a[t_ & (Y == y), :3] = fer[0]; a[t_ & (Y == y+1), :3] = fer[2]; a[t_ & (Y == y+4), :3] = fer[0]; r_ = t_ & (Y >= y+1) & (Y < y+3) & (u >= 5) & (u <= 6); a[r_, :3] = fer[3]
    q = dans & (Y < arc(0)+4) & (a[..., :3].sum(-1) > 40); a[q, :3] = (a[q, :3]*.6).astype(int); I = img(a); I.dv = pan(s, w, 5, (18, w-18), (18, w-18)).dv; return I
# ─── les bannières ───
TETE = {'plaines': """
D......
DD.....
DID....
DIID...
DDDDDDD
DDDDDDD
DDEEDDD
WDEEDDD
WWDDDDD
.WWWDDD
..WWWDD
...WWWD
....WWN
.....WN""", 'port': """
....DDDD
.DDDDDDD
DIIDDDDD
DIDDDDDD
DDDDDDDD
.DWWDDDD
.IEEIDDD
.IEEIDDD
.WIIDDDD
..WWDDDD
...WWDDN
....WWWN
.....WWW""", 'montagnes': """
.DDD.....
DDIDD....
DIIIDDDDD
DDIDDDDDD
.DDDDDDDD
.DIIDDDDD
DDDIIDDDD
DDDEEIDDD
DDDDDDDWW
IDDDDWWWN
IDDDDWNNN
.IDDDWWNN
.IDDWWWWN
.IDDWNNNN
..IDWNWNN
..IIDWNNN
....IIWWW""", 'guilde': """
........D..
.........D.
.........DD
........DDD
.......DEDD
..WWW..DEDD
WWWWWW.IDDD
WWWWWWWDDDD
WWWWWWWDDDD
.WWWWWWIDDD
...WWWW.IID
..WWWW.NNNN
.WWWW.DDDDD
WWWWW.DDDDD
WWWW..NNNNN
.WW...DDDDD
......IDDDD
.......NNNN
.......IDDD
........IDD
.........NN
..........D"""}      # la moitié gauche ; l'autre est la même, et la colonne du milieu prolonge
TETE34 = {'plaines': 'D.....|DD....|DID...|DIID..|DDDDDD|DDDDDD|DDEEDD|WDEEDD|WWDDDD|.WWWDD|..WWDD|..WWWN|...WWN|....WW',
    'port': '...DDDD|.DDDDDD|DIIDDDD|DIDDDDD|DDDDDDD|.DWWDDD|.IEEIDD|.IEEIDD|.WIIDDD|..WWDDD|...WWDN|....WWN|....WWW',
    'montagnes': 'DD.....|DIDD...|DIIDDDD|DDDDDDD|.DDDDDD|.DIIDDD|DDDIDDD|DDDEEDD|DDDDDWW|IDDDWWN|IDDDWNN|.IDDWWN|.IDWWWN|.IDWNNN|..IDWNN|..IIWNN|....IWW',
    'guilde': '....D..|.....D.|.....DD|....DDD|....DED|.WW.DED|WWWWIDD|WWWWDDD|WWWWDDD|.WWWIDD|..WW.ID|.WW.NNN|.WW.DDD|WWW.DDD|WW..NNN|.W..DDD|...IDDD|....NNN|....IDD|.....ID|......N|......D'}      # les mêmes bêtes sur un drap vu de trois quarts (`porte34.banniere`) : aussi hautes, plus étroites ; la moitié gauche, l'autre est son reflet
def drap(pays): import porte34 as Q; return Q.PAYS[pays][1]
def style(pays): import porte34 as Q; return dict(BR.muraille(pays), fenetre=1, toit=Q.PAYS[pays][0], pays=pays)      # le même dessin partout ; la pierre, les toits et les draps disent chez qui l'on est
def etendard(pays='plaines', h=58, entier=False):
    """la bannière du royaume : un drap à bord d'or, une queue en pointe, la tête de sa bête, la même des deux côtés ; le jour vient de droite. Aucun noir dedans. entier : un emblème dessiné d'un bord à l'autre, pas une moitié"""
    w = 27; O = np.array(hx('7a4a10 b87a1c e0a838 f8d070')); V = np.array(hx(drap(pays))); a = np.zeros((h+6, w+6, 4), int); Y, X = np.mgrid[:h, :w]; cx = w//2; b = h-1-np.abs(X-cx)*.62; z = Y <= b; pli = np.array([1, 1, 2, 2, 3, 2, 1, 1, 2, 2, 2, 3, 3, 2, 2, 2, 3, 3, 4, 3, 2, 2, 3, 3, 3, 4, 3]); c = V[np.repeat(pli[None], h, 0)]
    or_ = z & ((X < 3) | (X > w-4) | (Y > b-3)); c[or_] = O[np.where(X > cx, 2, 1)[or_]]; c[or_ & ((X == 2) | (X == w-3) | (np.abs(Y-(b-3)) < .6))] = O[0]; c[z & (Y < 4)] = (c[z & (Y < 4)]*.7).astype(int)
    G = TETE.get(pays, '').strip('\n').split('\n'); n = len(G[0])      # sans sa bête tant qu'elle n'est pas dessinée : un drap uni
    if entier or pays == 'guilde':      # sur le drap brun, un trait sombre du drap détache l'emblème
        for j, g in enumerate(G):
            for i in range(-(n//2), n-n//2) if entier else range(1-n, n):
                if (g[i+n//2] if entier else g[n-1-abs(i)]) != '.':
                    for a_, b_ in ((-1, 0), (1, 0), (0, -1), (0, 1)): c[14+j+b_, cx+i+a_] = V[0]
    for j, g in enumerate(G):
        for i in (range(-(n//2), n-n//2) if entier else range(-n, n+1)) if n else ():
            q = g[i+n//2] if entier else g[n-1] if i == 0 else g[n-abs(i)]
            if q != '.': jour = i > 0; c[14+j, cx+i] = {'D': O[2+jour] if j < 9 else O[1+jour], 'I': O[0], 'W': np.array((255, 244, 214) if jour else (232, 210, 160)), 'E': V[0], 'N': V[0], 'K': np.array((26, 24, 38))}[q]
    a[4:4+h, 3:3+w, :3] = c; a[4:4+h, 3:3+w, 3] = z*255; a = cerne(np.pad(a, 1)[..., 1:5] if 0 else a); p = np.zeros((5, w+6, 4), int); p[..., 3] = 255; p[..., :3] = O[2]; p[1, :, :3] = O[3]; p[3:, :, :3] = O[1]; p[0] = p[-1] = (0, 0, 0, 255); p[:, (0, -1)] = (0, 0, 0, 255); a[:5] = p; return img(a)
def tour(s, haute=0, sorte='fenetre'):
    """sorte : une fenêtre ; « porte » : la même, et sa petite porte au pied, par où l'on monte (R, 28/12) ; « ronde » : un chemin de ronde arrive devant elle, donc la porte par où passent les gardes ; « bannière » : de chaque côté de la grande porte"""
    a, x, y = BR.tour(dict(s, fenetre=int(sorte in ('fenetre', 'porte'))), corps=H_T+haute); I = img(a)
    if sorte == 'porte': p = petite_porte(s); I.alpha_composite(p, (x-p.width//2, y-p.height+2))
    if sorte == 'ronde': p = petite_porte(s); I.alpha_composite(p, (x-p.width//2, y-66-p.height+1))
    if 'bannière' in sorte: b = etendard(s.get('pays', 'plaines'), 54); I.alpha_composite(b, (x-b.width//2, y-H_T-haute+13))
    if 'et porte' in sorte: p = petite_porte(s); I.alpha_composite(p, (x-p.width//2, y-p.height+2))
    return I, x, y
@functools.lru_cache(None)
def _porte_maison():
    """la porte des maisons en pierre, déjà faite ; on garde ses planches, ses pentures et sa poignée"""
    import village as VI, facades as FC
    im, ox, oy = VI.rends(FC.porte(0, 0, 18, 31, stade=3)); a = np.array(im.convert('RGBA')).astype(int); y, x = np.nonzero(a[..., 3] == 255); return a[y.min():y.max()+1, x.min():x.max()+1]
def arches_eau(s, I, C, n=2, ouv=113):
    """là où une rivière passe sous le mur : le mur continue tout droit au-dessus, au même niveau, donc on marche d'un bout à l'autre (R, 28/12) ; dessous, des arches de la largeur de l'eau, leurs pieds sur les rives ; la herse descend dans l'eau : le courant fait un remous à chaque barreau, et on les devine dessous. I : le mur ; C : le milieu de chaque passage, depuis son bord gauche"""
    d, m, c, l = s['bord']; a = np.array(I).astype(int); a = np.pad(a, ((0, 132-a.shape[0]), (0, 0), (0, 0))); H, w = a.shape[:2]; Y, X = np.mgrid[:H, :w]; Y0, Y1 = 40, 116; e, ay, R = 27, Y0+46, ouv/2; fer = hx('1c212c 3a4456 5c6a82 94a2b8'); T3 = np.array([m, c, (np.array(m)+c)//2]); clair, vif = (112, 178, 206), (196, 230, 236)
    for x0 in C:
        W = n*ouv+(n-1)*26+20; g = x0-W/2; pile = (X >= g) & (X < g+W) & (Y >= 106) & (Y <= Y1); ouvert = np.zeros((H, w), bool); anneaux = ouvert.copy()
        for k in range(n):
            cx = round(g+10+k*(ouv+26)+ouv//2); A = np.abs(X-cx); arc = lambda D: .7+ay-(e+D)*np.sqrt(np.maximum(0, 1-((X-cx)/(R+D))**2)); dans = (A <= R) & (Y >= arc(0)) & (Y <= Y1); an_ = (A <= R+10) & (Y >= arc(10)) & (Y <= Y1) & ~dans
            an = np.degrees(np.arctan2((ay-Y)*R/e, X-cx)) % 360; bas = Y >= ay; q = np.where(bas, 40+(Y-ay)//12, an//12).astype(int); joint = np.where(bas, (Y-ay) % 12 == 11, np.abs(an % 12-6) > 5.4); a[an_, :3] = T3[q % 3][an_]; a[an_, 3] = 255; a[an_ & joint, :3] = d
            z = an_ & (Y < arc(10)+1.6) & ~bas & ~joint; a[z, :3] = l; z = an_ & bas & (A > R+8); a[z & (X > cx), :3] = l; a[z & (X < cx), :3] = d; ouvert |= dans; anneaux |= an_
            voile = np.where(Y < arc(0)+7, 205, np.where(Y < arc(0)+20, 170, np.where(Y < Y1-16, 135, np.where(Y < Y1-7, 95, 55)))); a[dans, :3] = (8, 8, 16); a[dans, 3] = voile[dans]
            u = (X-cx+6) % 14; barre = dans & (u >= 4) & (u <= 7) & (A < R-6)      # aucun barreau collé au montant (R, 28/12)
            for y in range(Y1-15, Y0+20, -14): t_ = dans & (Y >= y) & (Y < y+5); a[t_] = (*fer[1], 255); a[t_ & ((Y == y) | (Y == y+4)), :3] = fer[0]; a[t_ & (Y == y+1), :3] = fer[2]
            a[barre] = (*fer[1], 255); a[barre & (u == 6), :3] = fer[2]; a[barre & ((u == 7) | (u == 4)), :3] = fer[0]
            for y in range(Y1-15, Y0+20, -14): a[dans & (Y > y) & (Y < y+3) & (u >= 5) & (u <= 6), :3] = fer[3]
            z = dans & (Y < arc(0)+4) & (a[..., :3].sum(-1) > 40); a[z, :3] = (a[z, :3]*.6).astype(int)
            z = an_ & np.logical_or.reduce([np.roll(dans, k_, ax) for k_, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))]); a[z] = (0, 0, 0, 255)
            for x in range(cx-14*int(R//14), cx+15*int(R//14), 14):      # le barreau entre dans l'eau : on le devine dessous, de moins en moins ; le remous s'ouvre dans le courant
                if abs(x-cx) > R-6: continue
                for y in range(Y1+1, Y1+11): a[y, x-1:x+1] = (20, 44, 74, max(0, 170-(y-Y1)*16))
                h = (x//14*7+3) % 3      # le remous : de petits traits séparés, en arc ouvert vers le haut, devant le barreau (R, 28/12 : « l'arc de cercle est vers le bas, alors qu'il devrait être vers le haut »)
                for y, p, q, k_ in ((-1, -5, -4, clair), (-1, 3, 4, clair), (1, -3, 2, vif))+(((4, -5, -3, clair), (5, -1, 2, clair)) if h == 0 else ((4, 1, 4, clair),) if h == 1 else ((5, -3, 0, clair),)): a[Y1+y, max(0, x+p):x+q+1] = (*k_, 255)
        entre = (np.abs(X-x0) < (W-20)/2) & (Y >= 92) & (Y <= Y1); z = (pile | entre) & ~ouvert & ~anneaux; a[z, :3] = np.roll(s['face'](w, H+26, 9), 92 % 26, 0)[:H][z]; a[z, 3] = 255      # entre deux arches, la pile n'est que de brique : le rang de pierres claires du pied s'arrête aux arches (R, 28/12)
        pied = (pile & ~ouvert) | anneaux & (Y >= 106); a[pied & (Y == Y1)] = (0, 0, 0, 255); a[pied & ((X == math.ceil(g)) | (X == math.ceil(g+W)-1))] = (0, 0, 0, 255)
        for k in range(1, n):      # la pile est dans l'eau : son pied mouillé, son reflet, son remous
            x = round(g+10+k*(ouv+26)-13); z = pied & (np.abs(X-x) < 14) & (Y >= Y1-4) & (Y < Y1); a[z, :3] = (a[z, :3]*.72).astype(int)
            for y in range(Y1+1, Y1+8): a[y, x-12:x+13] = (20, 44, 74, 150-(y-Y1)*18)
            for y, p, q in ((Y1+1, -13, -4), (Y1+1, 2, 12), (Y1+3, -16, -11), (Y1+3, 9, 15), (Y1+4, -6, 3), (Y1+6, -18, -13), (Y1+6, 13, 17)): a[y, x+p:x+q+1] = (*(vif if y == Y1+1 else clair), 255)
    o = img(a); o.dv = I.dv; return o
LARGE_EAU = 2*113+26+20      # la place de deux arches dans un mur
def petite_porte(s):
    """la même, son cadre dans la pierre du mur, le bois un peu plus clair pour qu'elle se voie"""
    a = _porte_maison().copy(); f = a[..., :3]; ecart = f.max(-1)-f.min(-1); g = f.mean(-1); battant = np.zeros(g.shape, bool); battant[12:39, 7:24] = True; cadre = (ecart < 26) & (g > 40) & ~battant | (g > 130) & ~battant; T = np.array(s['bord']); f[cadre] = T[np.digitize(g[cadre], (112, 150, 185))]; bois = (f[..., 0] > f[..., 2]*1.5) & (f[..., 0] < 150); f[bois] = np.clip(f[bois]*1.45+(8, 6, 0), 0, 255).astype(int); f[battant & (ecart < 26) & (g > 40)] = (62, 26, 10); f[battant & (f[..., 0] > 160) & (f[..., 0] < 200)] = (115, 49, 24); a[(a[..., 3] > 0) & (a[..., 3] < 255)] = 0; a = affine(ferme(a), T[0]); f = a[..., :3]; f[battant & (f[..., 1] > f[..., 0]) & (f[..., 1] > f[..., 2])] = (62, 26, 10); return img(a)
def montee(s, w=44): return ES.fait('1', w, s['bord'])      # l'escalier du rempart, de face : de petites marches, dans la pierre claire du mur
def longe(s, n=11, sens=1, bout=False):
    """l'escalier du rempart, le long du mur : on le monte de gauche à droite, il finit en palier au chemin de ronde ; il prend peu de place dans la cour. Le pied du mur est au rang 66. sens=-1 : on le monte de droite à gauche. bout : il arrive par le bout contre un mur vu de côté : pas de palier, la dernière marche touche le chemin de ronde (R, 28/12)"""
    d, m, c, l = s['bord']; pas, prof, pal = 7, 24, 7 if bout else 30; W = n*pas+pal+2; a = np.zeros((66+prof+2, W, 4), int); f = s['face'](W, 80, 21)
    for k in range(n+1):
        x0 = 1+k*pas; x1 = x0+(pas if k < n else pal); x0, x1 = (x0, x1) if sens > 0 else (W-x1, W-x0); h = min(66, 6*(k+1)-(k == n)*0); y0 = 66-h; y1 = y0+prof; a[y0:y1, x0:x1, :3] = c; a[y0:y1, x1-2:x1, :3] = l; a[y0:y0+2, x0:x1, :3] = m; a[y0:y1, x0, :3] = d; bas = 66+prof; a[y1:bas, x0:x1, :3] = f[:bas-y1, x0:x1]; a[y1:min(bas, y1+4), x0:x1, :3] = m; a[y1, x0:x1, :3] = l; a[min(bas-1, y1+3), x0:x1, :3] = d; a[y0:bas, x0:x1, 3] = 255
        if k < n: a[y0, x0:x1, :3] = d
    bas = 66+prof; z = a[bas-9:bas, :, :3]; g = a[bas-9:bas, :, 3] > 0; z[g] = m; a[bas-9, :, :3] = np.where(a[bas-9, :, 3:] > 0, c, 0); a[bas-3:bas, :, :3] = np.where(a[bas-3:bas, :, 3:] > 0, d, 0); q = np.pad(a, ((1, 0), (0, 0), (0, 0))); o = cerne(q); L = slice(W-pal, W-1) if sens > 0 else slice(1, pal)
    if not bout: o[:14, L] = q[:14, L]; return img(affine(o, d))
    o = affine(o, d); i = -1 if sens > 0 else 0; o[2:prof+1, i] = o[2:prof+1, i-1 if sens > 0 else 1]; return img(o)      # le palier touche le chemin de ronde : pas de trait entre les deux
def cote_dessous(h, s=STYLE, tg=(), td=()):
    """un mur qui part d'une tour de trois quarts et vient vers nous : il commence sous ses deux faces, en V"""
    a = np.array(cote(s, h, None, None, tg, td)).astype(int); w = 2*EP; X = np.arange(w); v = np.minimum(3, 11-np.abs(X-w//2+.5).astype(int)//2)      # le bas de la tour, vu à la hauteur du mur ; droit devant la porte, qui est posée dessus : on ne voit plus l'angle sous son seuil (R, 28/12)
    for x in range(w): a[:max(0, v[x]), x] = 0; a[v[x], x] = (0, 0, 0, 255); f = a[v[x]+1:v[x]+4, x, :3]; f[:] = (f*.72).astype(int)
    return img(a)
class Fort:
    """une place forte : le tracé (des coins à angle droit, dans le sens des aiguilles ; ouvert=True : il ne se referme pas), une porte ou plusieurs. Une tour aux angles qui sortent, aux bouts et de chaque côté d'une porte ; aux angles rentrants, les chemins de ronde se rejoignent. Un seul pan peut être en biais : celui d'une porte de trois quarts (240 pixels de large, 120 de haut). arches : une rivière passe sous le mur"""
    def __init__(f, coins, portes=(), montees=(), s=STYLE, ouvert=False, arches=(), pays='plaines', gens=()): f.c, f.p, f.m, f.s, f.ouvert, f.a, f.pays, f.gens = coins, portes, montees, s, ouvert, arches, pays, gens
    def pose(f, c):
        s, n = f.s, len(f.c); N_ = n-1 if f.ouvert else n
        def im(y, I, x, Y):
            x, Y = int(x), int(Y); X0, Y0 = max(0, -x), max(0, -Y)
            if X0 < I.width and Y0 < I.height and x < c.w and Y < c.h: c.mets(y, lambda K: K.alpha_composite(I, (max(0, x), max(0, Y)), (X0, Y0)))
        O = []; c.mets(-999, lambda K: ombre(K, O)); PO = porte(s); pw = PO.width; T, tx, ty = tour(s); G, gx, gy = tour(s, HP_, 'bannière'); GP = tour(s, HP_, 'bannière et porte')[0]; T_ = tour(s, 0, 'ronde')[0]; mo = montee(s); mw = mo.width; lo = longe(s); lw = lo.width; ew = LARGE_EAU
        sort = lambda i: f.ouvert and i in (0, n-1) or (lambda p, q, z: (q[0]-p[0])*(z[1]-q[1])-(q[1]-p[1])*(z[0]-q[0]) > 0)(f.c[i-1], f.c[i], f.c[(i+1) % n]); S = {f.c[i]: sort(i) for i in range(n)}; bas = {}      # à un angle rentrant : le côté part-il vers nous (1) ou vient-il du fond (-1) ?
        biais = set()      # les deux tours d'une porte de trois quarts : c'est elle qui les dessine
        for i in range(N_):
            (xa, ya), (xb, yb) = f.c[i], f.c[(i+1) % n]
            if xa == xb: bas[xa, min(ya, yb)], bas[xa, max(ya, yb)] = 1, -1
            elif ya != yb: biais |= {f.c[i], f.c[(i+1) % n]}
        S.update({q: True for q in biais})
        for i in range(N_):
            (xa, ya), (xb, yb) = f.c[i], f.c[(i+1) % n]
            if xa != xb and ya != yb: f.trois_quarts(c, im, O, xa, ya, xb, yb); continue
            if ya == yb:
                dehors = xb < xa; (a, A), (b, B) = sorted(((xa, f.c[i]), (xb, f.c[(i+1) % n]))); N = sorted((x-pw//2, x+pw//2, 0) for x, y in f.p if y == ya and a < x < b); X = [a]+[v for q in N for v in q[:2]]+[b]; eau = [0]+[k for *_, k in N for _ in (0, 1)]+[0]
                for k in range(0, len(X), 2):
                    u, v = X[k], X[k+1]; tg, td = S[A] if k == 0 else 1, S[B] if k == len(X)-2 else 1; pg, pd = k > 0, k < len(X)-2; ag, ad = pg and eau[k], pd and eau[k+1]; u0, v0 = u-(0 if tg else EP), v+(0 if td else EP); w = v0-u0; tr = [(x-mw//2+2-u0, x+mw//2-2-u0) if q == 'face' else (x+lw//2-31-u0, x+lw//2-u0) for x, y, q in f.m if q in ('face', 'longe') and y == ya and u0 < x < v0]
                    bord = lambda T_ok, P_ok, E_ok, C_, sens: 2 if E_ok else (18+R_T if P_ok else R_T+1) if T_ok else 56 if bas[C_] == sens else 20      # où commencent les merlons : après la tour, après l'autre mur, ou après la pierre d'angle
                    G_, D_ = bord(tg, pg, ag, A, 1), bord(td, pd, ad, B, 1); g_, d_ = bord(tg, pg, ag, A, -1), bord(td, pd, ad, B, -1)
                    ea = [x-u0 for x, y in f.a if y == ya and u0 < x < v0]; I = pan(s, w, 3+i*5+k, (G_, w-D_), (g_, w-d_), (not tg, not td), dehors, (tg and not ag, td and not pd), tr, [(x-ew//2-62, x+ew//2+62) for x in ea]); I = arches_eau(s, I, ea) if ea else I; im(ya, I, u0, ya-106)
                    E_ = etendard(s.get('pays', 'plaines'), 48) if ea else None; [im(ya+2, E_, u0+x+q, ya-61) for x in ea for q in (-ew//2-20-E_.width, ew//2+20)]      # la bannière du royaume de chaque côté de l'arche
                    for ok, X_, dr in ((tg and not ag, u0+KM_R+18*pg, 1), (td and not pd, v0-KM_R, 0), (td and pd and not ad, v0-KM_R-18, 0)):      # une tour à ce bout : sa porte de côté
                        if ok and (A if dr else B) not in biais or ok and (pg if dr else pd): f.porte_cote(im, ya, I, u0, ya-106, X_, dr)
                    Q = [u0, *(u0+x+q for x in ea for q in (-ew//2+10, ew//2-10)), v0]; O += [[(p, ya-2), (q, ya-2), (q-9*(q == v0), ya+9), (p-9*(p == u0), ya+9)] for p, q in zip(Q[::2], Q[1::2])]
                for u, v, k in N:
                    im(ya+1, PO, u, ya-134); [f.porte_cote(im, ya+1, PO, u, ya-134, X_, dr) for X_, dr in ((u+KM_R-18, 1), (v-KM_R+18, 0))]; O.append([(u+20, ya-56), (v-20, ya-56), (v-20, ya-10), (u+20, ya+8)])
            else:
                x = xa; a, b = sorted((ya, yb)); esc = lambda q, h: [(y-91-h, y-64-h) for X, y, k in sorted(f.m) if X == x and a < y < b+40 and k == q]; O.append([(x-EP, a-20), (x-EP, b), (x-62, b-36), (x-62, a-20)]); h, fin = a-60 if S[x, a] else a-92, b-HAUT if S[x, b] else b-84; g, dr = [0, fin-h], [0, fin-h]
                if (x, a) in biais: h = a-57; im(b+.5 if not S[x, b] else a+41, cote_dessous(fin-h, s, esc('ouest', h), esc('est', h)), x-EP, h); continue
                # un angle rentrant : à chaque coin, une pierre en L où finissent les deux parapets
                for y, haut in ((a, 1), (b, 0)):
                    if S[x, y]: continue
                    droite = [q for q in f.c if q[1] == y and q[0] != x and abs(f.c.index(q)-f.c.index((x, y))) in (1, n-1)][0][0] > x; de, di = (g, dr) if droite else (dr, g); k = 0 if haut else 1; de[k], di[k] = (8, 32) if haut else (b-94-h, b-118-h)
                    for ou in ('dehors', 'dedans'): P_, px, py = angle(s, f"{ou}, {'devant' if haut else 'fond'}", not droite); im(y+.6+(ou == ('dedans' if haut else 'dehors'))*.1, P_, x-EP+px, y-106+py)
                im(b-60 if (x, b) in biais else a+9 if S[x, a] and S[x, b] else b+.5 if not S[x, b] else a+.5, cote(s, fin-h, g, dr, esc('ouest', h), esc('est', h)), x-EP, h)
                if S[x, a]: c.mets((a+9 if S[x, b] else b+.5)+.05, lambda K, x=x, h=h: (ombre(K, [(x-EP+1, h), (x+EP-2, h), (x+EP-2, h+3), (x-EP+1, h+3)]), K.paste((0, 0, 0, 255), (x-EP, h-1, x+EP, h))))
        for x, y in f.c:
            if S[x, y] and (x, y) not in biais: T0 = T_ if bas.get((x, y)) == 1 else T; O.append([(x+6, y+7), (x-34, y+7), (x-76, y-20), (x-76, y-52), (x-34, y-60)]); im(y+8, T0, x-tx, y+6-ty)
        for x, y, q in f.m:      # il part du chemin de ronde et finit au sol, devant le mur ou le long du mur
            if q == 'face': O.append([(x-mw//2, y), (x+mw//2-8, y), (x+mw//2-8, y+33), (x-mw//2-12, y+33)]); im(y+34, mo, x-mw//2, y-82)
            elif q == 'longe': O.append([(x-lw//2, y), (x+lw//2, y), (x+lw//2, y+28), (x-lw//2-14, y+28)]); im(y+24, lo, x-lw//2, y-67)
            elif q in ('est', 'ouest'): e_ = longe(s, 11, -1 if q == 'est' else 1, True); w_ = e_.width; X = x+EP if q == 'est' else x-EP-w_; O.append([(X+8, y-26), (X+w_, y-26), (X+w_, y+2), (X-10, y+2)]); im(y, e_, X, y-91)      # contre un mur vu de côté : il arrive par le bout
        for x, y in f.p:
            if any(p[0] != q[0] and p[1] != q[1] and min(p[0], q[0]) < x < max(p[0], q[0]) and min(p[1], q[1]) < y < max(p[1], q[1]) for p, q in zip(f.c, f.c[1:]+([] if f.ouvert else f.c[:1]))): continue
            for X in (x-pw//2-18, x+pw//2+18): im(y+12, GP if any(q == 'pied' and Y == y and abs(x-u) < pw for u, Y, q in f.m) else G, X-gx, y+10-gy)      # les deux tours d'une porte sont pareilles (R, 28/12)
    def porte_cote(f, im, y, mur, x0, y0, X, droite):
        """l'encadrement, posé contre la tour (X : son flanc) sur le chemin de ronde du mur (son image, en x0, y0) ; les merlons de devant passent devant lui"""
        q = cadre_(droite, tuple(tuple(int(v) for v in k) for k in f.s['bord'])); im(y+.01, q, X if droite else X-q.width, y0+36-q.height); [im(y+.02, mur.crop((x-1, 25, x+19, 41)), x0+x-1, y0+25) for x in mur.dv if X-34 < x0+x < X+16]
    def trois_quarts(f, c, im, O, xa, ya, xb, yb):
        """la porte de trois quarts, entre ses deux tours ; un garde du rempart passe entre ses deux parapets"""
        import porte34 as Q
        k = 1 if (xb-xa)*(yb-ya) > 0 else -1; p = Q.Porte(k, f.pays); mx, my = p.ou(100, 20); ox, oy = round((xa+xb)/2)-mx, round((ya+yb)/2)-my; pt = lambda a, b, z=0: (lambda q: (q[0]+ox, q[1]+oy))(p.ou(a, b, z)); y = pt(100, 0)[1]
        for X, q in (pt(-20, 20), pt(220, 20)): O.append([(X, q+22), (X-42, q+1), (X-94, q-33), (X-52, q-54), (X, q-20)])
        A, B = sorted((pt(0, 20), pt(200, 20))); O.append([A, B, (B[0]-44, B[1]-40), (A[0]-44, A[1]-40)]); F, Mu, Av = p.couches(); im(min(ya, yb)-30, F, ox, oy); im(y+30, Mu, ox, oy); im(y+31, Av, ox, oy)
        for qui, a, vue in f.gens:
            import monde as M
            X, Y = pt(a, 22, Q.H_P); c.mets(y+30.5, lambda K, X=X, Y=Y, qui=qui, vue=vue: M.pose_(K, X, Y, M.Q(qui), vue))
def planche():
    o = Image.new('RGBA', (780, 440), (46, 106, 34, 255)); s = STYLE
    def pied(I, x, y): o.alpha_composite(I.crop((0, max(0, I.height-y), I.width, I.height)), (x, max(0, y-I.height)))
    pied(pan(s, 230, 3, dehors=True), 12, 124); pied(pan(s, 230, 8), 12, 250); pied(porte(s), 12, 420); o.alpha_composite(cote(s, 150), (262, 14)); [pied(tour(s, h, q)[0], x, 262) for x, h, q in ((310, 0, 'fenetre'), (450, 0, 'ronde'), (600, 16, 'bannière'))]
    o.alpha_composite(montee(s), (262, 300)); o.alpha_composite(longe(s), (360, 316)); e = etendard(); o.alpha_composite(e.resize((e.width*2, e.height*2), 0), (490, 288)); p = petite_porte(s); o.alpha_composite(p, (590, 340)); x = 650
    for q in ('dehors, fond', 'dehors, devant'): P_ = angle(s, q, False)[0]; o.alpha_composite(P_, (x, 340)); x += 50
    return o
def controle(im, sauf=()): return [p for p in doubles(np.array(im)) if not any(a <= p[0] <= c and b <= p[1] <= d for a, b, c, d in sauf)]
if __name__ == '__main__':
    o = planche(); o.convert('RGB').save(os.path.join(ART, 'archives', 'refuses', 'kit', 'muraille.png')); print(o.size)
    for n, p in (('pan dehors', pan(STYLE, 230, 3, dehors=True)), ('pan dedans', pan(STYLE, 230, 8)), ('côté', cote(STYLE, 150)), ('porte', porte(STYLE)), *((q, tour(STYLE, 0, q)[0]) for q in ('fenetre', 'ronde', 'bannière')), ('montée', montee(STYLE)), ('le long', longe(STYLE)), ('bannière', etendard()), *((q, angle(STYLE, q, k)[0]) for q in ('dehors, fond', 'dedans, fond', 'dehors, devant', 'dedans, devant') for k in (0, 1))): print(n, len(controle(p)), controle(p)[:6])
