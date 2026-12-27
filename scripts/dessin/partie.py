"""Une minute de jeu telle qu'on la verra : la vraie partie (`vivre.py`), la caméra qui suit le joueur, ce qui s'affiche à l'écran (`ecran.py`), la porte, puis la salle (le film de la taverne, où l'on entre par le côté).
python3 partie.py <dossier de l'île> -> jeu.gif ; python3 partie.py <dossier> vue <png> <t,t,…>"""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
import numpy as np
from PIL import Image
from ecran import *
import vie as V, outils as O, arbres as AR
QUI = 'jehanne_labeche'; DEBUT, SORT = 18, 146; NOIR_ = 9; DANS = 150
def cadre_(p, taille, voir): return round(max(0, min(taille-voir, p-voir/2)))
def iris(im, x, y, k):
    """le noir se referme en rond sur le joueur (k : 0, ouvert ; 1, fermé), par blocs de 4 pixels"""
    if k <= 0: return im
    r = (1-k)**1.4*380; yy, xx = np.mgrid[0:im.height, 0:im.width]//4*4+2; a = np.array(im); a[np.hypot(xx-x, yy-y) > r] = (10, 7, 12, 255); return Image.fromarray(a)
class Partie:
    def __init__(s, dossier):
        import vivre as VI
        s.F = VI.Film(dossier, 'film-19.json', 93, 57, 103, 64); s.i = s.F.F['gens'].index(QUI); s.T = s.F.traj[s.i]; s.c = s.F.cadre; s.W, s.H = s.c[2]-s.c[0], s.c[3]-s.c[1]; g = Image.open(art_('tavernier-de-cote.gif')); s.salle = []
        for t in range(g.n_frames): g.seek(t); q = g.convert('RGBA'); s.salle.append(q.resize((q.width//2, q.height//2), 0))
        s.cote = [(t, j, math.hypot(q[0]-p[0], q[1]-p[1])) for t, p in enumerate(s.T) if p for j in s.F.gens if j != s.i and s.F.traj[j][t] for q in [s.F.traj[j][t]]]
        o = [q for t, q in enumerate(s.T) if q]; s.dernier = o[-1]
    def dehors(s, t):
        p = s.T[t] or s.dernier; x, y = p[0]-s.c[0], p[1]-s.c[1]; a, b = cadre_(x, s.W, LARGE), cadre_(y-14, s.H, HAUT); im = s.F.image(t).crop((a, b, a+LARGE, b+HAUT)).convert('RGBA'); return im, x-a, y-b
    def dedans(s, t):
        """le joueur entre par le tapis, va au comptoir ; la salle vit"""
        im = Image.new('RGBA', (LARGE, HAUT), (10, 7, 12, 255)); a = s.salle[t % len(s.salle)].copy(); P = [(0, 4, 234), (30, 88, 234), (44, 88, 216), (999, 88, 216)]
        for (t0, x0, y0), (t1, x1, y1) in zip(P, P[1:]):
            if t0 <= t < t1: u = (t-t0)/(t1-t0); x, y, v = x0+(x1-x0)*u, y0+(y1-y0)*u, 'E' if x1 > x0 else 'N'; pas = (int((t-t0)*2.8/7) % 8) if (x0, y0) != (x1, y1) else None; break
        V.pose_(a, round(x), round(y), V.Q(QUI), v, pas); X, Y = (LARGE-a.width)//2+50, (HAUT-a.height)//2; im.alpha_composite(a, (X, Y)); return im, x+X, y+Y
    def image(s, t):
        n = SORT-DEBUT; h = 19+t/200*.33; bourse = 124 if t < n+NOIR_+DANS-62 else 122; repos = .5 if bourse == 124 else .62
        if t < n+NOIR_:
            u = min(len(s.T)-1, t+DEBUT); im, x, y = s.dehors(u); p = s.T[u] or s.dernier; p0, q0 = p[0]-s.c[0]-x, p[1]-s.c[1]-y; k = max(0, (t-n)/(NOIR_-1)); im = iris(im, x, y-14, k)
            if t < 64: bandeau(im, 'Royaume des plaines', y=round(8-28*max(0, (t-56)/8)))
            g = s.F.traj[s.F.F['gens'].index('gautier_roussel')][u]
            if 14 < t < 70 and g: bulle(im, round(g[0]-s.c[0]-p0), round(g[1]-s.c[1]-q0-36), 'Gautier va boire un verre', M_CHOPE())      # le plus proche dit ce qu'il fait
            if n-30 < t < n-2: invite(im, 'Entrer dans la taverne')
        else:
            q = t-n-NOIR_; im, x, y = s.dedans(q); im = iris(im, x, y-14, 1-min(1, (q+1)/NOIR_))
            if 6 < q < 74: bandeau(im, 'La taverne « Au Chausson joyeux »', y=round(8-28*max(0, (q-66)/8)))
            if 46 < q < 62: invite(im, 'Parler au tavernier')
            if 62 <= q < 92: bulle(im, 130+107, 118, "Bonsoir ! Une bière ? Ça fera deux œufs d'or.", dore=True)
            if 74 < q < 90: invite(im, 'Boire une bière')
            if q >= 90: messages(im, ["Tu bois une bière (2 œufs d'or)."])
        etat(im, h, 12, .85, .55, repos, bourse); ceinture(im, OB.outil(2), None, (4, 12)); return im
    def duree(s): return SORT-DEBUT+NOIR_+DANS-20
if __name__ == '__main__':
    v = sys.argv[1:]; P = Partie(v[0])
    if v[1:2] == ['vue']:
        L = [P.image(int(t)).convert('RGB') for t in v[3].split(',')]; W = Image.new('RGB', (LARGE*3+8, (HAUT+4)*math.ceil(len(L)/3))); [W.paste(a, ((i % 3)*(LARGE+4), (i//3)*(HAUT+4))) for i, a in enumerate(L)]; W.save(v[2]); print(sorted(P.cote, key=lambda q: q[2])[:6])
    else: O.gif('jeu.gif', [P.image(t).resize((LARGE*2, HAUT*2), 0).convert('RGBA') for t in range(P.duree())], 50, 12)
