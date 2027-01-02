"""La grande salle du trésor des plaines : la galerie, et la chambre forte dessous ; choisie par R parmi trois plans (les deux autres : commit 45c587d). L'architecture vient du dehors (`rempart.py`, `fort.py`, `maisons_du_roi.py`). Se dessine par `tresor_dedans.py grande-salle`."""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tresor_dedans import *
def etage(s, y, Z, trous=(), x0=MUR+1, x1=None):
    """le sol est plus haut au fond : le mur de la marche, sa pierre claire, sa balustrade ; y : le bord du sol du haut à l'écran ; trous : là où un escalier arrive"""
    x1 = x1 or s.W-MUR-1; f = y+Z; g = ME.groupe(); L = [pave(x0, x1, f-3, f, 0, Z-5, S_, 'maconne', h=7, l=15, g=g, dt=1, pied=0), pave(x0, x1, f-3, f+1.5, 0, 9, C_, 'maconne', h=9, l=23, g=ME.groupe(), dt=1), pave(x0, x1, f-8, f+2, Z-6, Z, C_, 'maconne', h=8, l=29, g=ME.groupe(), dt=1)]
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
def gardes(s, c, y, d=36): [s.quelqu_un(c+q*d, y, G_[i]) for i, q in enumerate((-1, 1))]
def intendance(s, m, y, l=44): s.pose(y, ME.renforce(ME.comptoir(m-l, m+l, y), 3)); s.quelqu_un(m-4, y-20, CLERC)
def salle():
    """la galerie (choisie par R, 2/1/2027 : « un accès au sol à droite, un accès escalier à gauche, et un accès escalier vers l'étage supérieur »). À gauche, l'escalier de pierre monte à la galerie, et sa porte donne sur le pont ; à droite, l'autre escalier de pierre, puis celui du mur du fond, montent à l'étage, la maison de la poule ; au sol, à droite, le passage vers la paie ; sous la galerie, la chambre forte"""
    W, H, c = 600, 480, 300; y, Z = 156, 78; f = y+Z; xe = 62; s = Piece(W, H, (c-20, c+20), (), [11, 104, 196, W-196, W-104, W-11], [(c+q*112, 336, 44) for q in (-1, 1)]+[(c+q*188, f+4, 34) for q in (-1, 1)], [('G', 90, 128), ('D', 352, 396)])
    s.lanternes((104, 196, W-196, W-104)); s.au_mur(OEUF(30, 39), c, 6); [s.au_mur(OEUF(18, 24), c+q*58, 14) for q in (-1, 1)]; pancarte(s, 62, 'epee'); pancarte(s, W-150, 'oeuf')
    s.pose(FOND+33, ME.escalier(W-xe, FOND, 3)); s.tapis_long(MUR+20, W-xe-34, 110, 128)
    etage(s, y, Z, ((xe-24, xe+24), (W-xe-24, W-xe+24))); [perron(s, x, y, 34) for x in (xe, W-xe)]
    b = f+2; face(s, MR.porte_forte(44, 54), c, b, y+4); [face(s, GRILLE(), c+q*78, b, y+4) for q in (-1, 1)]; [face(s, FO.etendard('plaines', 46), c+q*142, b-16, y+4) for q in (-1, 1)]; [s.pose(y+5, ME.lanterne(c+q*188, f, 42)) for q in (-1, 1)]
    s.tapis_long(c-15, c+15, b+8, H+20); gardes(s, c, b+30)
    for q in (-1, 1): s.brasier(c+q*112, 336); [s.objet(colonne(64), c+q*62, v) for v in (346, 452)]
    for v in (352, 436): s.tablee(84, v, 3, 42)
    s.sur(ME.CHOPE, 66, 352, 22); s.sur(ME.CHOPE_VIDE, 106, 352, 19); s.sur(ME.CHOPE, 100, 436, 22); intendance(s, W-88, 446); s.quelqu_un(222, 124, G_[2], 'E'); s.quelqu_un(W-110, 356, G_[3]); return s.finie(False)
