"""Les pièces des bâtiments du roi, vues de dedans (R, 2/1/2027 : « globalement tes nouveaux assets manquent de qualité »). Il n'y a plus de pièce à moi : c'est `salle.Salle`, la pièce validée de l'outilleur (murs, poutres ferrées, sol de dalles usées, soleil des fenêtres), avec la brique et la pierre claire du dehors ; les meubles viennent de `meubles.py`, les objets de la réserve.
`Piece` ajoute : ce qui n'est pas un meuble (`objet`, `au_mur`), les gens (`quelqu_un`), le tapis du château (`tapis_long`), une cour (`cour`). x, y : le pied au sol ; le pied du mur du fond est à FOND."""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from tresor import *
from maisons_du_roi import ratelier_mural
import salle as SL, facades as FA, fort as FO, cachot3 as C3, meubles as ME, arbres as AR, bucheron as BU, taverne as TA, copies_mur as CM, copies as CO, poule_d_or as PO, dehors as DH, sols as SO, ile as IL
FOND, HAUT, MUR = SL.FOND, SL.HAUT, SL.MUR
@functools.lru_cache(None)
def colonne(h=84, r=12):
    """une colonne ronde de la muraille, coupée comme les murs"""
    return RP.rends(tour_(0, 0, r, h, pied=12, cordons=(h-26,), couronne=0)+[tour(0, 0, h, h+8, ((h, r+4), (h+8, r+4)), C_, 'briques', h=8, r=r+4, g=groupe(), dt=1, k_=.62)], 90, 150, bas=30)
def colle_(im, q, x, y): x0, y0 = max(0, -x), max(0, -y); im.alpha_composite(q.crop((x0, y0, q.width, q.height)), (x+x0, y+y0))
@functools.lru_cache(None)
def marches_():
    """les marches de l'escalier d'intérieur, sans le passage ni la rampe ; le haut de l'image : la première marche"""
    L = [q for q in ME.escalier(0, 0, 2) if 'x0' in q and q['x0'] == -15 and q['x1'] == 15]; i, ox, oy = FA.rends(L, 60, 90, bas=40, ombre=0) if 'ombre' in FA.rends.__code__.co_varnames else FA.rends(L, 60, 90, bas=40); a = np.array(i); t = np.where((a[:, ox] [:, 3] == 255))[0][0]+2; return i.crop((0, t, i.width, i.height)), ox, oy-t
def deux_coffres(W, H, ay, arc, Y, X):
    """derrière une petite grille : `rempart.salle_des_coffres` sans son étagère, deux coffres entiers au sol"""
    f = RP.nappe('plaines')[:H, 300:300+W].astype(float)*(.62, .5, .42); f[H-13:] = np.array((122, 100, 66))*np.where(X[H-13:] % 21 == 0, .7, 1)[..., None]; f[H-13] = (60, 44, 26)
    o = Image.fromarray(np.dstack([f, np.full((H, W), 255)]).astype(np.uint8)); i, ox, oy = FA.rends(ME.coffre(0, 0), 60, 60, bas=20); c = np.array(i); c[c[..., 3] < 255] = 0; c = img(c[c[..., 3].any(1)][:, c[..., 3].any(0)])
    for q in (-1, 1): o.alpha_composite(c, (W//2+q*21-c.width//2, H-5-c.height))
    return np.array(o)[..., :3].astype(float)
RP.FONDS['deux coffres'] = deux_coffres
class Piece(SL.Salle):
    def __init__(s, W, H, porte, fenetres=(), poteaux=None, feux=(), cote=None, stade=3, ouverture=None, large=False):
        """ouverture : (x0, x1), un passage de plus dans le mur de devant ; large : de grandes fenêtres, où l'on se met pour regarder dehors"""
        super().__init__(W, H, porte, () if large else fenetres, poteaux or [11, W-11], feux, VERT, OR, stade, cote); s.gens = []; s.stade = stade
        if large: s.fenetres = fenetres; [s.pose(0, ME.fenetre(x, FOND, 21, w=44, h=29, stade=stade)) for x in fenetres]
        for q in s.L:      # la matière du dehors : la brique de terre, la pierre claire
            if q.get('m') is SL.MOELLON: q.update(m=S_, h=7, l=15)
            elif q.get('m') is SL.PIERRE: q['m'] = C_
        if ouverture:
            a, b = ouverture; k = next(i for i, q in enumerate(s.L) if q.get('g') == 5 and q.get('pied') == 999 and q.get('y0') == H+HAUT-9 and q['x0'] <= a and q['x1'] >= b); q = s.L.pop(k); s.L += [dict(q, x1=a), dict(q, x0=b)]; s.L = [q for q in s.L if not (q.get('y0', 0) >= H and a-12 < (q.get('x0', 0)+q.get('x1', 0))/2 < b+12 and q.get('x1', 0)-q.get('x0', 0) < 30)]
    def met(s, x, y, nom, *a, fer=False, **k): L = getattr(ME, nom)(x, y, *a, **k); s.pose(y, ME.renforce(L, 3) if fer else L)
    def au_mur(s, q, x, z):
        """à plat sur le mur du fond ; z : la hauteur de son bas"""
        q = q if isinstance(q, Image.Image) else img(q); s.peint(lambda im, _: colle_(im, q, round(x-q.width/2), FOND-z-q.height))
    def objet(s, q, x, y):
        """une image et son pied (image, ox, oy)"""
        i, ox, oy = q; s.gens.append((y, lambda im: colle_(im, i, round(x-ox), round(y-oy))))
    def sur(s, q, x, y, z): s.gens.append((y+.2, lambda im: ME.colle_(im, round(x), round(y-z), q)))
    def quelqu_un(s, x, y, qui, vue='S'):
        def f(im): im.alpha_composite(AR.ombre(), (x-9, y-2)); im.alpha_composite(BU.corps(*TA.metier(qui), vue, None, qui=qui), (x-16, y-36))
        s.gens.append((y, f))
    def lanternes(s, X): [s.pose(0, ME.lanterne(x, FOND+5, 31)) for x in X]
    def tapis_long(s, x0, x1, y0, y1):
        """le tapis du château (`palais.piece`), debout ou couché"""
        v = y1-y0 > x1-x0; c = (x0+x1)/2 if v else (y0+y1)/2; f = lambda X, Y: np.where((np.abs((X if v else Y)-c) < 1.2) & (np.floor(Y if v else X).astype(int) % 14 < 5), 2, 0)
        for q, (m, d, dt) in enumerate(((VERT, 0, -1), (OR, 2, 0), (VERT, 4, f))): s.L.append(pave(x0+d, x1-d, y0+d, y1-d, 0, .5+q*.2, m, 'uni' if q < 2 else 'laine', g=1, pied=0, dt=dt))
    def descend(s, x, y, n=5):
        """l'escalier qui descend : un trou dans le sol, sa rampe sur trois côtés, et les marches de `meubles.escalier` qui s'enfoncent dans le noir ; on y entre par le haut. x : le milieu ; y : le bord du haut"""
        w, h = 34, 9*n; i, ox, oy = marches_(); q = np.array(i.crop((ox-15, 0, ox+15, h))).astype(float); f = np.linspace(1, .22, h)[:, None, None]; q[..., :3] *= f; q[:, :2, :3] *= .45; q[-2:, :, :3] = 0
        q = Image.fromarray(q.astype(np.uint8)); trou = Image.new('RGBA', (w, h+2), (0, 0, 0, 255)); trou.alpha_composite(q, (2, 0)); s.peint(lambda im, _: im.alpha_composite(trou, (x-w//2, y)))
        a, b, g = x-w/2-4, x+w/2, ME.groupe(); F, C = ME.FONCE, ME.CHENE
        for u in (a, b): s.pose(y+h, [pave(u, u+4, y+2, y+h+2, 13, 16, C, 'uni', g=g, dt=1), pave(u+.5, u+3.5, y+2, y+h+2, 0, 3, F, 'uni', g=ME.groupe(), dt=0)]+[q for v in (y, y+h) for q in (pave(u, u+4, v, v+4, 0, 17, F, axe='z', g=ME.groupe(), dt=1), ME.tour(u+2, v+2, 17, 21, ((17, 1.4), (19, 2.8), (21, 1.2)), C, 'uni', g=ME.groupe(), k_=.8, dt=1))])
        s.pose(y+h, [pave(a+4, b, y+h+.5, y+h+3.5, 13, 16, C, 'uni', g=ME.groupe(), dt=1), pave(a+4, b, y+h, y+h+4, 0, 3, F, 'uni', g=ME.groupe(), dt=0)])
    def chambre_forte(s, c, l=123, e=26):
        """la chambre forte avance dans la pièce : le mur du dehors, et les pièces de la façade du trésor, sa porte ferrée entre deux grilles de coffres"""
        y = FOND+e; g = ME.groupe(); s.pose(y, [pave(c-l, c+l, FOND, y, 0, 66, S_, 'maconne', h=7, l=15, g=g, dt=1), pave(c-l-1, c+l+1, FOND, y+1.4, 0, 9, C_, 'maconne', h=9, l=23, g=ME.groupe(), dt=1), pave(c-l-2, c+l+2, FOND-8, y+3, 64, 78, ME.FONCE, g=ME.groupe(), dt=0)]+[pave(c+u-5, c+u+5, y+3, y+4, 66, 76, FER, 'uni', g=ME.groupe(), dt=1) for u in (-l+4, -40, 40, l-4)])
        s.gens.append((y+5, lambda im: [im.putpixel((c+u+v, y+4-z), (*k, 255)) for u in (-l+4, -40, 40, l-4) for v, z, k in [(-4, 73, tuple(map(int, FER[0][:3]))), (2, 73, tuple(map(int, FER[0][:3]))), (-4, 67, tuple(map(int, FER[0][:3]))), (2, 67, tuple(map(int, FER[0][:3])))]]))
        for q, u in ((RP.arche(44, 46, herse=None), 0), (RP.arche(66, 48, 'deux coffres', 'basse', rails=(42, 8)), -78), (RP.arche(66, 48, 'deux coffres', 'basse', rails=(42, 8)), 78)): q = img(q); s.objet((q, q.width//2, q.height), c+u, y+2)
    def brasier(s, x, y): DH.pose_en(s, DH.brasero(), x, y)
    def cour(s, x0, x1, y0, terre):
        """un coin de la cour de la poule (`tresor.jardin`) dans la pièce : l'herbe de l'île, la terre battue, et une bordure de pierre claire du côté de la pièce"""
        y1 = s.H+20; g = ME.groupe(); s.L += [pave(x0-6, x1+6, y0-6, y0, 0, 3, C_, 'maconne', h=9, l=23, g=g, pied=1, dt=1), pave(x1, x1+6, y0, s.H-9, 0, 3, C_, 'maconne', h=23, l=60, g=g, pied=1, dt=1)]
        def f(im, sol):
            a = np.array(im); Y, X = np.mgrid[:s.H, :s.W]; z = (X >= x0) & (X < x1) & (Y >= y0) & sol; T, P = (np.array(SO.matiere(k))[..., :3] for k in ('herbe', 'chemin')); a[z, :3] = T[Y % 256, X % 256][z]; t = np.zeros(z.shape, bool)
            for cx, cy, rx, ry in terre: an = np.arctan2((Y-cy)*rx/ry, X-cx); t |= np.hypot((X-cx)/rx, (Y-cy)/ry)+np.sin(an*5+1)*.05+np.sin(an*11)*.035 < 1
            t &= z; a[t, :3] = P[Y % 256, X % 256][t]
            for m, k in ((t & z & ~np.roll(t, 1, 0) & np.roll(z, 1, 0), .62), (z & ~t & np.roll(t, 1, 0), .7), (z & (Y < y0+3), .66), (z & (X >= x1-3), .74)): a[m, :3] = (a[m, :3]*k).astype(np.uint8)
            o = Image.fromarray(a).copy(); r = np.random.default_rng(4)
            for _ in range(40):
                x, y = int(r.integers(x0+12, x1-12)), int(r.integers(y0+14, s.H-14))
                if z[y-8:y+3, x-8:x+9].all() and not t[y-8:y+3, x-8:x+9].any(): IL.touffe(o, x, y, int(r.integers(0, 6)), 0)
            im.paste(o)
        s.mains.insert(0, (f, None))
    def finie(s, paillasson=True):
        """paillasson=False : pas devant la porte du bas (un long tapis ou un comptoir y est déjà), seulement aux passages de côté"""
        p = s.porte; s.porte = p if paillasson else (s.W, s.W); s.tapis(); s.porte = p; return s.image(s.gens)
