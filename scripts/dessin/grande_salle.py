"""Trois plans pour la grande salle du trésor, à choisir (2/1/2027) : un point fort que l'œil trouve tout de suite, le reste rangé le long des murs. L'architecture vient du dehors (`tresor.py`, `rempart.py`, `fort.py`).
a : la galerie, la chambre forte sous elle ; b : la nef, la chambre forte en haut des marches ; c : la tour-coffre, au milieu.
python3 grande_salle.py [a b c] -> art/batiments/idee-grande-salle-<x>.png"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tresor_dedans import *
import tresor as TR
def etage(s, y, Z, trous=(), x0=MUR, x1=None):
    """le sol est plus haut au fond : le mur de la marche, sa pierre claire, sa balustrade ; y : le bord du sol du haut à l'écran ; trous : là où un escalier arrive"""
    x1 = x1 or s.W-MUR; f = y+Z; g = ME.groupe(); L = [pave(x0, x1, f-3, f, 0, Z-5, S_, 'maconne', h=7, l=15, g=g, dt=0, pied=0), pave(x0, x1, f-3, f+1.5, 0, 9, C_, 'maconne', h=9, l=23, g=ME.groupe(), dt=1), pave(x0, x1, f-8, f+2, Z-6, Z, C_, 'maconne', h=8, l=29, g=ME.groupe(), dt=1)]
    s.pose(y+1, L); bords = [x0+1]+[v for a, b in sorted(trous) for v in (a, b)]+[x1-1]
    for a, b in zip(bords[::2], bords[1::2]):
        n = max(1, round((b-a)/46)); R = [pave(a, b, f-5, f-1, Z+11, Z+14, C_, 'uni', g=ME.groupe(), dt=1)]
        for k in range(n+1): x = a+3+(b-a-6)*k/n; R += [pave(x-3, x+3, f-6, f, Z, Z+17, C_, 'uni', g=ME.groupe(), dt=1)]
        for k in range(1, round((b-a)/9)): x = a+k*9; R += [pave(x-1.2, x+1.2, f-4, f-2, Z, Z+11, C_, 'uni', g=ME.groupe(), dt=0)]
        s.pose(y+2, R)
def face(s, q, x, bas, y): q = q if isinstance(q, Image.Image) else img(q); s.gens.append((y, lambda im: colle_(im, q, round(x-q.width/2), bas-q.height)))
def perron(s, x, y, w): q = FO.montee(FO.STYLE, w); s.gens.append((y+3, lambda im: colle_(im, q, round(x-q.width/2), y-12))); return y-12+q.height
GRILLE = lambda w=66, h=48: RP.arche(w, h, 'deux coffres', 'basse', rails=(h-6, 8))
OEUF = lambda w=34, h=44: MR.fenetre_oeuf(w, h)
@functools.lru_cache(None)
def oeuf_d_or():
    """un gros œuf de ses tours, sur un pied de pierre ronde"""
    TR.OEUFS_.clear(); L = [ME.tour(0, 0, 0, 12, ((0, 15), (12, 14)), C_, 'briques', h=6, r=15, g=groupe(), dt=1, k_=.6), ME.tour(0, 0, 12, 15, ((12, 16), (15, 16)), C_, 'uni', g=groupe(), dt=1, k_=.6)]+TR.oeuf_(0, 2, 14, 13, 38)
    im, ox, oy = RP.rends(L, 60, 110, bas=24); r = TR.polis_(im, ox, oy); im = r if isinstance(r, Image.Image) else im; TR.OEUFS_.clear(); return im, ox, oy+9
def gardes(s, c, y, d=36): [s.quelqu_un(c+q*d, y, G_[i]) for i, q in enumerate((-1, 1))]
def intendance(s, m, y, l=44): s.pose(y, ME.renforce(ME.comptoir(m-l, m+l, y), 3)); s.quelqu_un(m-4, y-20, CLERC)
def a():
    """la galerie : en haut, d'un mur à l'autre, elle relie le pont (à gauche) et la maison de la poule (à droite) ; deux escaliers de pierre en descendent ; dessous, la chambre forte, sa porte et ses deux grilles"""
    W, H, c = 600, 470, 300; y, Z = 142, 78; s = Piece(W, H, (c-20, c+20), (), [11, 92, 190, W-190, W-92, W-11], [(c-106, 322, 44), (c+106, 322, 44)], [('G', 84, 120), ('D', 84, 120), ('D', 352, 396)])
    s.lanternes((92, 190, W-190, W-92)); s.au_mur(OEUF(), c, 3); [s.au_mur(OEUF(18, 24), c+q*u, 14) for q in (-1, 1) for u in (64, 158)]; s.tapis_long(MUR+20, W-MUR-20, 94, 112)
    xe = 62; etage(s, y, Z, ((xe-24, xe+24), (W-xe-24, W-xe+24))); [perron(s, x, y, 34) for x in (xe, W-xe)]
    b = y+Z+2; face(s, MR.porte_forte(44, 54), c, b, y+4); [face(s, GRILLE(), c+q*78, b, y+4) for q in (-1, 1)]; [face(s, FO.etendard('plaines', 46), c+q*136, b-16, y+4) for q in (-1, 1)]
    s.tapis_long(c-15, c+15, b+8, H+20); gardes(s, c, b+30)
    for q in (-1, 1): s.brasier(c+q*106, 322); [s.objet(colonne(64), c+q*62, v) for v in (336, 440)]
    s.tablee(84, 346, 3, 42); s.tablee(84, 426, 3, 42); intendance(s, W-92, 440); s.quelqu_un(216, 108, G_[2], 'E'); return s.finie(False)
def b():
    """la nef : une allée de colonnes, un large perron, et en haut la chambre forte entre deux œufs d'or ; les gens vivent sur les bas-côtés"""
    W, H, c = 460, 560, 230; y, Z = 190, 34; s = Piece(W, H, (c-24, c+24), (44, W-44), [11, 80, W-80, W-11], [(c+q*58, v, 40) for q in (-1, 1) for v in (344, 470)], [('G', 128, 168), ('D', 128, 168), ('D', 420, 464)])
    s.chambre_forte(c); s.lanternes((80, W-80)); etage(s, y, Z, ((c-52, c+52),)); bas = perron(s, c, y, 84)
    [s.objet(oeuf_d_or(), c+q*150, 150) for q in (-1, 1)]; s.tapis_long(c-15, c+15, 112, y-14); s.tapis_long(c-15, c+15, bas+4, H+20); gardes(s, c, 138)
    for v in (326, 448): [s.objet(colonne(74), c+q*104, v) for q in (-1, 1)]
    for v in (344, 470): [s.brasier(c+q*58, v) for q in (-1, 1)]
    for v in (330, 420, 510): s.tablee(58, v, 3, 34)
    intendance(s, W-56, 340, 38); s.quelqu_un(W-70, 440, G_[2]); s.objet(piece('tas'), W-60, H-26); return s.finie(False)
def c_():
    """la tour-coffre : la chambre forte est une tour ronde du trésor, son œuf d'or en haut, au milieu de la salle ; on en fait le tour"""
    W, H, c = 560, 450, 280; s = Piece(W, H, (c-20, c+20), (116, W-116), [11, 72, 160, W-160, W-72, W-11], [(c+q*120, 286, 46) for q in (-1, 1)], [('D', 330, 374)]); s.lanternes((72, 160, W-160, W-72)); [s.pose(FOND+33, ME.escalier(x, FOND, 2)) for x in (40, W-40)]
    TR.OEUFS_.clear(); r = 62; L = TR.tour_(0, 0, r, 92, pied=12, cordons=(70,), couronne=9, larg=12)+TR.oeuf_(0, 0, 92, 27, 74); im, ox, oy = RP.rends(L, 200, 320, bas=70); q = TR.polis_(im, ox, oy); im = q if isinstance(q, Image.Image) else im; TR.OEUFS_.clear()
    q = MR.porte_forte(38, 44, 8); q = q if isinstance(q, Image.Image) else img(q); k = round(oy+.62*r); im.alpha_composite(q, (ox-q.width//2, k-q.height+2)); [RP.sur_rond(im, ox, oy, 0, 0, r, t, 16, RP.arche(20, 34, 'coffres', 'basse', ep=5, rails=(28, 6))) for t in (-46, 46)]
    yt = 250; s.objet((im, ox, oy), c, yt); s.gens[-1] = (yt+36, s.gens[-1][1]); s.tapis_long(c-15, c+15, yt+46, H+20); gardes(s, c, yt+66)
    for q in (-1, 1): s.brasier(c+q*120, 286); [s.objet(colonne(70), c+q*120, v) for v in (196, 412)]
    s.tablee(76, 250, 3, 42); s.tablee(76, 350, 3, 42); intendance(s, W-78, 250); s.quelqu_un(W-96, 330, G_[2]); [s.pose(100, ME.banc(x-24, x+24, 100)) for x in (116, W-116)]; return s.finie(False)
if __name__ == '__main__':
    for n in sys.argv[1:] or 'abc': im = {'a': a, 'b': b, 'c': c_}[n](); im.convert('RGB').save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'batiments', f'idee-grande-salle-{n}.png')); print(n, im.size)
