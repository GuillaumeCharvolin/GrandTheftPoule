"""La muraille, pour les grandes maisons de la place forte (R, 29/12 : « ces briques que tu as utilisé presque partout sont mal texturé, inspire toi de ce que tu as fait pour les muraille », « ne pas réutiliser des choses qui existe déjà »).
Sa brique, sa pierre claire et ses merlons (`briques.py`) sur n'importe quel volume : `rends(L, …)` ; son arc et sa herse (`fort.porte`), ses planches (`fort.petite_porte`) à toutes les tailles : `arche` ; ses marches : `marches` ; son étendard, ses pancartes, ses lanternes."""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import briques as BR, fort as FO, escaliers as ES, volumes as VO, facades as FA
from base import hx, cerne, affine, nuance, colle
from volumes import pave, tour
from facades import groupe
# ─── la matière ───
CRANS = np.array([(.42, .4, .5), (.6, .57, .68), (.8, .78, .85), (1, 1, 1), (1.13, 1.12, 1.06)])      # les crans d'ombre et de jour de `base.nuance`, de -3 à 1
CINQ = {tuple(map(tuple, BR.cinq(p)[k])): (p, k) for p in BR.MURS for k in (0, 1)}
@functools.lru_cache(None)
def nappe(p): return BR.brique(1600, 520, 5, T=BR.MURS[p][0])
def claire(p, u, v, h, larg=21):
    """la pierre claire en rangs de h pixels, comme au pied de la muraille : le haut au jour, le bas à l'ombre, un éclat au coin de chaque pierre"""
    d, m, c, l = [np.array(q, float) for q in BR.MURS[p][1]]; k = np.floor(v/h).astype(int); y = h-1-(np.floor(v).astype(int)-k*h); w = u+k*(larg//2+3); i = np.floor(w/larg).astype(int); x = np.floor(w).astype(int)-i*larg; a = np.zeros(u.shape+(3,))+m
    a[(i*5+k*3) % 7 < 2] = m*.9; a[y == 0] = c; a[(y == 0) & (x >= 1) & (x < 9)] = l; a[(y == 1) & (x >= 1) & (x < 5)] = c; a[y == h-1] = d; a[(x == 0) & (y > 0)] = d; return a
def dalles(X, Y, m, c, l):
    """les dalles du chemin de ronde : deux rangs qui se décalent, un éclat au coin de chacune"""
    s = np.zeros(X.shape+(3,))+(m*.2+c*.8); r = np.floor(Y).astype(int) % 26; o = (np.floor(X).astype(int)+np.where(r < 13, 0, 17)) % 34; s[(r == 0) | (r == 13) | (o == 0)] = m*.86; s[((r == 1) | (r == 14)) & (o > 2) & (o < 13)] = l; return s
def matiere(q, X, Y, Z, NO, ombre):
    """les couleurs d'un volume de brique ou de pierre claire ; None : ce n'en est pas un"""
    cle = CINQ.get(tuple(map(tuple, q['m'])))
    if cle is None or q['t'] not in ('maconne', 'briques', 'merlon', 'bord', 'uni') or q['t'] == 'uni' and (q['f'] != 'pave' or not cle[1]): return None
    p, clair = cle; haut = NO[..., 2] > .7; d, m, c, l = [np.array(v, float) for v in BR.MURS[p][1]]; k = np.zeros(X.shape, int); fx, fz = np.floor(X).astype(int), np.floor(Z).astype(int)
    if q['f'] == 'tour':
        D = NO[..., 0]/np.maximum(1e-6, np.hypot(NO[..., 0], NO[..., 1])); u = np.arcsin(np.clip(D, -1, 1))*q.get('r', 20); j = ((fz//7) % 2)*.07; k = np.where(D < -.74+j, -2, np.where(D < -.25+j, -1, np.where((D > .38+j) & (D < .82), 1, 0))); k = np.where(haut, 0, k)
    else: u = X
    if q['t'] == 'merlon':
        x0, x1 = q['x0'], q['x1']; a = np.zeros(X.shape+(3,))+m; a[Z < q['z1']-9] = m*.94; a[X < x0+3] = d; a[X > x1-2] = c; a[Z > q['z1']-1] = d; a[haut] = c; a[haut & (X > x1-3)] = l; a[haut & (Y < q['y0']+2) & (X > x0+(x1-x0)*.45)] = l
    elif q['t'] == 'uni': a = np.zeros(X.shape+(3,))+m; a[Z >= q['z1']-1] = c; a[Z < q['z0']+1] = d; a[X < q['x0']+1] = d; a[haut] = c      # une pierre taillée, seule
    elif q['t'] == 'bord' and q['f'] == 'taille': e = q['z1']-Z; a = np.zeros(X.shape+(3,))+c; a[e < 2.5] = l; a[e > 7] = m; a[X < X.min()+2] = m      # le chapeau d'un contrefort
    elif q['t'] == 'bord': a = np.zeros(X.shape+(3,))+c; a[Z < q['z0']+1] = m; a[haut] = c
    elif clair:
        h = q.get('h', 9); H = q['z1']-q['z0'] if q['f'] != 'taille' else 99; n = max(1, round(H/h)) if H < 99 else 0; h = H/n if n else h; h = max(4, round(h)); a = claire(p, u-(q.get('x0', 0) if q['f'] == 'pave' else 0)+4, Z-(q['z0'] if q['f'] != 'taille' else 0)+(0 if n != 1 else 0), h, q.get('l', 21) if q.get('l', 21) > 14 else 21)
        a = np.where(haut[..., None], dalles(X, Y, m, c, l), a)
    else:
        a = nappe(p)[np.clip(519-fz, 0, 519), np.clip(np.floor(u).astype(int)+800, 0, 1599)].astype(float); a = np.where(haut[..., None], dalles(X, Y, m, c, l), a)
        if 'sous' in q: e = q['sous']-Z; k = np.where((e < 4) & (e > -1), k-2, np.where((e >= 4) & (e < 9+(fx//7*5 % 4)), k-1, k))      # l'ombre franche sous le chemin de ronde
    k = np.clip(k-ombre.astype(int), -3, 1); return np.clip(a*CRANS[k+3], 0, 255)
def rends(L, *a, **k):
    """`facades.rends`, mais tout ce qui est fait de la pierre d'un royaume prend la matière de sa muraille"""
    VO.MATIERE = matiere
    try: return FA.rends(L, *a, **k)
    finally: VO.MATIERE = None
# ─── les morceaux ───
def lisere(x, y, z, r, k=.62, pays='plaines'):
    """le liseré du phare (`village.phare`), à la couleur du royaume : un filet autour d'une tour ronde, au bord d'un cordon"""
    return tour(x, y, z-1.3, z+1.3, ((z-1.3, r), (z+1.3, r)), FA.PAYS[pays]['accent'], 'uni', g=groupe(), k_=k, dt=1)
def sur_rond(im, ox, oy, x, y, r, t, z, q, k=.62):
    """une fenêtre dans une tour ronde, à t degrés de sa face : elle se resserre avec la courbe et suit les rangs de brique, au lieu d'être posée à plat (R, 29/12 : « des petits problèmes de placement des fenêtres, surtout quand ça tourne ») ; z : son bas"""
    q = np.asarray(q); w = q.shape[1]; a = math.radians(t); s = lambda u: r*math.sin(a+u/r); n = max(6, round(s(w/2)-s(-w/2))); n += (n-w) % 2; g = round(ox+x+(s(w/2)+s(-w/2))/2-n/2)
    for i in range(n):
        u = g+i-ox-x; y1 = round(oy+y+k*math.sqrt(max(0, r*r-u*u))-z); c = q[:, i if i < n/2-1 else w-n+i if i >= n/2+1 else w//2-n//2+i]; b = Image.fromarray(c[:, None].astype(np.uint8)); im.alpha_composite(b, (g+i, y1-q.shape[0]))
def crenele(x0, x1, y, z, m, av=5):
    """le bord d'un toit-terrasse, celui de la muraille : son filet clair et ses merlons, aucun n'est coupé ; y : le nu du mur"""
    return [pave(x0-1, x1+1, y-av-1, y+1, z-3, z, m, 'bord', g=groupe(), dt=1)]+[pave(x-.0, x+18, y-av, y+1, z, z+10, m, 'merlon', g=groupe(), dt=1) for x in BR.creneaux(round(x0), round(x1), 32)]
def contrefort(x, y, z, S_, C, l=17, e=6, h=0):
    """le contrefort de la muraille : la brique du mur, un chapeau de pierre en pente, un pied clair"""
    from volumes import taille
    g = groupe(); a, b = x-l/2, x+l/2; return [pave(a, b, y-4, y+e, h, z-9, S_, 'maconne', g=g, dt=1), taille([(0, 1, 1, y+e+z-9), (0, -1, 0, -y+4), (0, 1, 0, y+e+1.4), (1, 0, 0, b+1.4), (-1, 0, 0, -a+1.4), (0, 0, 1, z), (0, 0, -1, -z+9)], C, 'bord', g=groupe(), z0=z-9, z1=z, dt=1), pave(a-1.4, b+1.4, y-4, y+e+1.4, h, h+10, C, 'maconne', h=10, l=30, g=groupe(), dt=1)]
FER = hx('1c212c 3a4456 5c6a82 94a2b8')
def planches(w, h, lame=8, g=3):
    """les planches de la petite porte de la muraille : son acajou, un joint tous les huit pixels, quelques fils"""
    B, J = np.array((115, 49, 23)), np.array((63, 26, 11)); r = random.Random(g); a = np.zeros((h, w, 3))+B
    for i, x in enumerate(range(0, w, lame)):
        t = r.choice((1, 1, .93, 1.08)); a[:, x:x+lame] = B*t; a[:, x+lame-1:x+lame] = J
        for _ in range(h//22): y, n, u = r.randint(0, h-8), r.randint(4, 13), r.randint(1, lame-3); a[y:y+n, x+u:x+u+1] = B*r.choice((.74, .74, 1.3))
    return a
def salle_des_coffres(W, H, ay, arc, Y, X, mur=None):
    """derrière la grille du trésor : ses coffres (`meubles.coffre`), un rang au sol, un sur une planche, dans la lumière d'une lampe"""
    import meubles as ME
    f = (nappe('plaines')[:H, 300:300+W].astype(float) if mur is None else mur)*(.62, .5, .42); R = np.hypot((X-W/2)/(W*.5), (Y-H*.5)/(H*.6)); f *= np.where(R < .45, 1.5, np.where(R < .75, 1.2, .9))[..., None]; f[H-9:] = np.array((122, 100, 66))*np.where(X[H-9:] % 21 == 0, .7, 1)[..., None]; f[H-9] = (60, 44, 26)
    i, ox, oy = FA.rends(ME.coffre(0, 0), 60, 60, bas=20); c = np.array(i); c[c[..., 3] < 255] = 0; c[..., :3] = (c[..., :3]*(.86, .82, .82)).astype(np.uint8); c = c[c[..., 3].any(1)][:, c[..., 3].any(0)]; h, w = c.shape[:2]; o = Image.fromarray(np.dstack([np.clip(f, 0, 255), np.full((H, W), 255)]).astype(np.uint8)); y1 = H-3
    def rang(y, xs): [o.alpha_composite(Image.fromarray(c), (round(W/2+x-w/2), y-h)) for x in xs if y-h >= 0 or True]
    p = y1-h-3; a = np.array(o); a[p:p+5] = (0, 0, 0, 255); a[p+1:p+4, :, :3] = (124, 82, 44); a[p+1, :, :3] = (166, 118, 68); a[p+5:p+9, :, :3] = (a[p+5:p+9, :, :3]*.6).astype(np.uint8); o = Image.fromarray(a); rang(p+1, (-21, 21)); rang(y1, (-21, 21)); return np.array(o)[..., :3].astype(float)
def guichet(W, H, ay, arc, Y, X):
    """le guichet de la paie : le comptoir de la guilde (`marche.comptoir`), ses tiroirs, son coffre de fer, une seule grande place sous le drap du royaume (R, 29/12)"""
    import marche as MA
    i, x, y = MA.comptoir(2, 'plaines', grand=True); q = np.array(i)[..., :3].astype(float); f = np.zeros((H, W, 3)); b = q[y-78:y, x-W//2:x-W//2+W]; f[H-78:] = b; pl = planches(W, H-78, g=9)*(.62, .6, .6); f[:H-78] = pl; f[H-80:H-78] = 0; 
    for y0, y1, n in ((H-36, H-28, 16), (H-28, H, 5)): f[y0:y1, W-10-n:W-10] = f[y0:y1, 10:10+n][:, ::-1]      # le bout droit du plateau, pareil au gauche
    return f
FONDS = dict(coffres=salle_des_coffres, paie=guichet, ombre=lambda W, H, ay, arc, Y, X: np.zeros((H, W, 3))+(14, 12, 20), planches=lambda W, H, ay, arc, Y, X: planches(W, H, 5))
@functools.lru_cache(None)
def fente(pays='plaines'):
    """la petite fenêtre allumée des tours de la muraille (`briques.tour`)"""
    d, m, c, l = [np.array(q) for q in BR.MURS[pays][1]]; q = np.zeros((22, 14, 4), int); q[1:-1, 1:-1] = (*c, 255); q[1, 1:-1, :3] = l; q[1:-1, -2, :3] = l; q[-2, 1:-1, :3] = d; q[4:18, 4:10, :3] = 0; q[5:17, 5:9, :3] = hx('f08c28')[0]; q[6:15, 6:8, :3] = hx('fff0b0')[0]; q[1, (1, -2), 3] = 0; return cerne(q).astype(np.uint8)
@functools.lru_cache(None)
def arche(ouv=92, haut=88, fond='vantaux', herse='haute', pays='plaines', ep=10, k=.58, dec=0, rails=None):
    """la porte de la muraille à la taille qu'on veut : son arc bas en pierres claires et ses joints ; dedans, deux vantaux (`vantaux`), une image, ou l'ombre ; la herse relevée (`haute`), baissée (`basse`), ou aucune ; dec : de combien ses barreaux se décalent ; rails : la hauteur de ses traverses, depuis le bas"""
    d, m, c, l = [np.array(q, float) for q in BR.MURS[pays][1]]; R = ouv/2; e = round(R*k); W, H = ouv+2*ep, haut+ep; Y, X = np.mgrid[:H, :W]; cx = W/2-.5; ay = ep+e; A = np.abs(X-cx); arc = lambda D: ay-(e+D)*np.sqrt(np.maximum(0, 1-((X-cx)/(R+D))**2)); dans = (A <= R) & (Y >= arc(0)); an_ = (A <= R+ep) & (Y >= arc(ep)) & ~dans; a = np.zeros((H, W, 4))
    an = np.degrees(np.arctan2((ay-Y)*R/e, X-cx)) % 360; bas = Y >= ay; pas = 12 if ouv > 100 else 180/13 if ouv > 60 else 20 if ouv > 30 else 36; q = np.where(bas, 40+(H-1-Y)//12, an//pas).astype(int); joint = np.where(bas, (H-1-Y) % 12 == 11, np.abs(an % pas-pas/2) > pas/2-.6*86/R/2.2); a[an_, :3] = np.array([m, c, (m+c)/2])[q % 3][an_]; a[an_ & joint, :3] = d; z = an_ & (Y < arc(ep)+1.6) & ~bas & ~joint; a[z, :3] = l; z = an_ & bas & (X > cx) & (A > R+ep-2); a[z, :3] = l; z = an_ & bas & (X < cx) & (A > R+ep-2); a[z, :3] = d; a[an_, 3] = 255
    if isinstance(fond, str) and fond == 'vantaux':
        f = np.zeros((H, W, 3)); pl = planches(W//2, H); f[:, W//2:] = pl; f[:, :W//2] = planches(W//2, H, g=4)[:, ::-1]; hv = H-1-ay
        for y in (ay+round(hv*.12)+(4 if herse else 0), H-1-round(hv*.2)) if haut < 80 else (ay+round(hv*.06), ay+round(hv*.5), H-1-round(hv*.16)):      # les pentures, leurs clous
            f[y-3:y+3] = (0, 0, 0); f[y-2] = (112, 128, 152); f[y-1:y+2] = (72, 86, 106); f[y+3] = f[y+3]*.6
            for u in range(7, int(R), 9):
                for s in (-1, 1): x = int(round(cx+s*(u+.5))); f[y-1:y+1, x:x+1] = (170, 184, 204); f[y+1, x:x+1] = (28, 33, 44)
        f[:, W//2-1:W//2+1] = (0, 0, 0)
        for s in (-1, 1):      # deux anneaux d'or, comme la poignée des petites portes
            x0 = W//2+(4 if s > 0 else -8); y0 = H-1-round(hv*.42); f[y0-1:y0+5, x0-1:x0+5] = 0; f[y0:y0+4, x0:x0+4] = (240, 160, 16); f[y0, x0:x0+4] = (255, 216, 80); f[y0:y0+2, x0+2:x0+4] = (255, 246, 192)
        v = Y-arc(0); f = np.where((v < 6)[..., None], f*(.42, .4, .5), np.where((v < 17)[..., None], f*(.62, .6, .7), np.where((v < 24)[..., None], f*(.8, .78, .85), f))); f = np.where((X-cx+R < 4)[..., None], f*(.7, .68, .78), f); a[dans, :3] = f[dans]
    else: a[dans, :3] = FONDS[fond](W, H, ay, arc(0), Y, X)[dans]
    if herse:
        u = (X-int(round(cx))+6+dec) % 14; y0 = int(round(ay-e)); bout = y0+26 if herse == 'haute' else H; barre = dans & (u >= 4) & (u <= 7) & (Y < bout+7-np.abs(u-5.5).astype(int)*3); F = np.array(FER, float)
        o = np.roll(np.roll(barre, 2, 0), -2, 1) & dans & ~barre; a[o, :3] *= .55; a[barre, :3] = F[1]; a[barre & (u == 6), :3] = F[2]; a[barre & ((u == 7) | (u == 4)), :3] = F[0]
        for y in ((y0+8, y0+20) if herse == 'haute' else [H-r_ for r_ in rails] if rails else range(y0+8, H-6, 14)): t = dans & (Y >= y) & (Y < y+5); a[t, :3] = F[1]; a[t & ((Y == y) | (Y == y+4)), :3] = F[0]; a[t & (Y == y+1), :3] = F[2]; r_ = t & (Y >= y+1) & (Y < y+3) & (u >= 5) & (u <= 6); a[r_, :3] = F[3]
        z = dans & (Y < arc(0)+4); a[z, :3] *= .6
    a[dans, 3] = 255; p = np.pad(~dans, 1)[:, :]; b = dans & (p[:-2, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]); a[b, :3] = 0; return np.clip(a, 0, 255).astype(np.uint8)
def marches(w=96, n=9, pays='plaines'):
    """l'escalier du rempart, de face (`escaliers.blocs`) : les mêmes petites marches et leurs blocs, le nombre qu'il faut"""
    b = BR.MURS[pays][1]; T = np.array([np.array(b[0])*.66, *b]).astype(int); m = 16; hv = 7*n; H = hv+26; o = np.zeros((H, w+2*m, 4), int); y0 = 13; o[y0:y0+hv, m-1:m+w+1] = ES.plein(ES.volee(w+2, n, T, 2)); o[y0+hv, m-1:m+w+1] = (0, 0, 0, 255); o[y0-1, m-1:m+w+1] = (0, 0, 0, 255)
    for x in (2, m+w+1): ES.rampe(o, x, T, 16, y0+hv-1)
    for x in (1, m+w): [ES.pose_(o, ES.bloc(14, 15, T), x, y) for y in (1, H-17)]
    return Image.fromarray(np.clip(affine(cerne(o), T[0]), 0, 255).astype(np.uint8))
