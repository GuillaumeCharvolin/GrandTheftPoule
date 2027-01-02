"""Les pièces des bâtiments du roi, vues de dedans (R, 2/1/2027 : « globalement tes nouveaux assets manquent de qualité »). Il n'y a plus de pièce à moi : c'est `salle.Salle`, la pièce validée de l'outilleur (murs, poutres ferrées, sol de dalles usées, soleil des fenêtres), avec la brique et la pierre claire du dehors ; les meubles viennent de `meubles.py`, les objets de la réserve.
`Piece` ajoute : ce qui n'est pas un meuble (`objet`, `au_mur`), les gens (`quelqu_un`), le tapis du château (`tapis_long`), une cour (`cour`). x, y : le pied au sol ; le pied du mur du fond est à FOND."""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageOps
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
def tremie_(n=7, l=8, h=40):
    """le trou de l'escalier : n marches de pierre, chacune plus basse et plus sombre ; au-dessus d'elles, le mur du trou ; autour, une bordure de pierre claire, ouverte du côté où l'on entre. Un seul trait noir, dehors"""
    C = [np.array(k[:3], float) for k in C_]; W, H = n*l+6, h+7; a = np.zeros((H, W, 4)); a[..., 3] = 255; a[..., :3] = C[3]; a[0], a[-1] = 0, 0; a[:, -1] = 0; a[1, :-1, :3] = C[4]; a[3, :-1, :3] = C[2]; a[H-4, :-1, :3] = C[4]; a[H-2, :-1, :3] = C[1]; a[1:-1, -2, :3] = C[2]
    for u in range(18, W-4, 23): a[1:4, u, :3] = C[1]; a[H-4:H-1, u, :3] = C[1]
    mur = RP.nappe('plaines')[20:20+h, 40:40+W].astype(float)
    for k in range(n):
        x = k*l; f = max(.16, 1-k*.14); d = round(k*4.6); y0 = 4
        a[y0:y0+d, x:x+l, :3] = mur[:d, x:x+l]*.62*f; t = a[y0+d:H-4, x:x+l, :3]; t[:] = C[3]*f; t[:, 0] = C[1]*f*.8; t[:, 1] = C[4]*f; t[:, -1] = C[2]*f
        if d: a[y0+d, x:x+l, :3] = C[1]*f*.7
        for v in range((k*13) % 17+5, h-d, 17): t[v:v+1, 2:-1] = C[2]*f
    a[:4, 0] = a[H-4:, 0] = (0, 0, 0, 255)
    a[4:H-4, n*l:n*l+3, :3] = 0; a[4, :n*l, :3] *= .7; a[..., 3] = 255; return img(np.clip(a, 0, 255).astype(np.uint8))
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
    def descend(s, x, y, sens=1, n=7):
        """l'escalier qui descend de côté (R, 2/1/2027 : « descend l'escalier horizontalement ») ; x, y : le coin du haut, à gauche ; sens=1 : on y entre par la gauche, -1 : par la droite"""
        q = tremie_(n); q = q if sens > 0 else ImageOps.mirror(q); s.peint(lambda im, _: im.alpha_composite(q, (x, y)))
    def brasier(s, x, y): DH.pose_en(s, DH.brasero(), x, y)
    def cour(s, x0, x1, y0, terre, mur=False):
        """un coin de la cour de la poule (`tresor.jardin`) dans la pièce : l'herbe de l'île, la terre battue, et une bordure de pierre claire du côté de la pièce ; mur : la cour touche déjà un mur au fond, et `grande_salle.rambarde` la borde"""
        y1 = s.H+20; g = ME.groupe(); s.L += [pave(x0-6, x1+6, y0-6, y0, 0, 3, C_, 'maconne', h=9, l=23, g=g, pied=1, dt=1)]*(not mur)+[pave(x1, x1+6, y0, s.H-9, 0, 3, C_, 'maconne', h=23, l=60, g=g, pied=1, dt=1)]*(not mur)
        def f(im, sol):
            a = np.array(im); Y, X = np.mgrid[:s.H, :s.W]; z = (X >= x0) & (X < x1) & (Y >= y0) & sol & (a[..., :3].sum(-1) > 0); T, P = (np.array(SO.matiere(k))[..., :3] for k in ('herbe', 'chemin')); a[z, :3] = T[Y % 256, X % 256][z]; t = np.zeros(z.shape, bool)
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
