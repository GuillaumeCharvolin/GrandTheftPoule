"""Les gestes de tous les jours, les mêmes pour tout le monde (les gestes de métier sont avec leur bâtiment). La règle est celle du coup de hache : jamais un corps redessiné, seulement une image qui existe, déplacée ou coupée ; les mains et l'objet par-dessus ; rien ne passe devant un visage.
`assis` : le corps coupé aux hanches, posé sur son siège. `boire` : trois petites gorgées qui ne vident rien, il lève sa chope au-dessus de sa tête, boum, il la repose d'un coup, la mousse saute."""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
import meubles as M
@functools.lru_cache(None)
def buste(me, ou, id_, vue, hanche=28):
    """le corps jusqu'aux hanches (les jambes sont sous la table, ou devant le siège)"""
    a = np.array(B.corps(me, ou, vue, None, qui=id_)); a[hanche:] = 0; b = a[hanche-1]; b[b[:, 3] > 0] = N; return Image.fromarray(a)
def assis(im, x, y, qui, vue='S', h=6, d=0):
    """assis sur un siège de hauteur h, dont le milieu est en (x, y) ; d : de combien il se penche (en pixels, vers le bas)"""
    me, ou, id_ = qui; im.alpha_composite(buste(me, ou, id_, vue), (x-16, y-h-28+d))
GORGEE = ['prend', 'monte']+['boit']*6+['monte', 'prend']+['pose']*7
CHOPE_ = {'prend': (10, -2), 'monte': (11, 3), 'boit': (10, 6), 'haut': (10, 19), 'cul sec': (12, 11)}      # la base de la chope : à droite du buveur, au-dessus de son siège
def boire(im, x, y, qui, vue, t, sol, h=6, s=1, partie=None):
    """un buveur attablé (x, y : son siège), à l'instant t ; sol : où la chope se repose sur la table (à l'écran) ; s : de quel côté il la tient ; partie : 'corps', ou 'chope' (elle et la main : après la table)"""
    t %= L_; q, i = divmod(t-12, len(GORGEE)); F = 12+3*len(GORGEE); u = t-F; pleine = u < 24
    nom = 'pose' if t < 12 else GORGEE[i] if q < 3 else 'pose' if u < 6 else 'prend' if u < 7 else 'monte' if u < 8 else 'haut' if u < 17 else 'monte' if u < 18 else 'cul sec' if u < 32 else 'prend' if u < 33 else 'tape' if u < 35 else 'pose'
    d = -1 if nom == 'haut' else 1 if nom == 'tape' or nom == 'boit' and i in (3, 6) or nom == 'cul sec' and u % 5 < 2 else 0; me, ou, id_ = qui
    if partie != 'chope': assis(im, x, y, qui, vue, h, d)
    if partie == 'corps': return
    P = O.dessin_main(O.main_de(me, ou, 0, id_)); pose = nom in ('pose', 'tape'); a, z = CHOPE_.get(nom, (10, 0)); X = x+s*a; Y = sol+(nom == 'tape') if pose else round((y-h-z+sol)/2) if nom == 'prend' else y-h-z+d; o = M.CHOPE_PENCHEE if nom == 'cul sec' else M.CHOPE if pleine else M.CHOPE_VIDE
    colle(im, X, Y, {(s*p, q): c for (p, q), c in o.items()}); m, n = (0, -4) if nom == 'cul sec' else (3, -4); colle(im, X+(m if s > 0 else -m-1), Y+n, P)
    if u >= 33: eclats(im, X-s*2, Y-8, sol, u-33, 9, .8, x, [M.MOUSSE[4], M.MOUSSE[3], M.MOUSSE[2]])
