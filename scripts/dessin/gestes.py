"""Les gestes de tous les jours, les mêmes pour tout le monde (les gestes de métier sont avec leur bâtiment). La règle est celle du coup de hache : jamais un corps redessiné, seulement une image qui existe, déplacée ou coupée ; les mains et l'objet par-dessus ; rien ne passe devant un visage.
`assis` : le corps coupé aux hanches, posé sur son siège. `boire` : trois petites gorgées qui ne vident rien, il lève sa chope au-dessus de sa tête, boum, il la repose d'un coup, la mousse saute."""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
import meubles as M
@functools.lru_cache(None)
def ages():
    import json; d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../docs/donnees/contenu/pnj.json')))
    return {p['id']: p['age'] for v in d.values() if isinstance(v, list) for p in v if isinstance(p, dict) and 'age' in p}
def manque(id_):
    """avant 18 ans, on grandit encore : (les pixels qui manquent aux jambes, ceux qui manquent au torse)"""
    n = min(6, max(0, 19-ages().get(id_, 30))); return (n+1)//2, n//2
def grandit(im, id_, jambes=True):
    """le corps validé, raccourci : des rangées en moins aux cuisses et sous les bras ; la tête garde sa taille, c'est elle qui fait l'enfant"""
    j, t = manque(id_); L = set((30, 31, 32)[:j] if jambes else ())|set((24, 23, 27)[:t])
    if not L: return im
    a = np.array(im); o = np.zeros_like(a); g = [y for y in range(a.shape[0]) if y not in L]; o[len(L):] = a[g]; return Image.fromarray(o)
grandit.manque = manque
B.TAILLE = grandit
def jambes(id_): return manque(id_)[0] if B.TAILLE and id_ else 0
def torse(id_): return manque(id_)[1] if B.TAILLE and id_ else 0
@functools.lru_cache(None)
def buste(me, ou, id_, vue, hanche=28):
    """le corps jusqu'aux hanches (les jambes sont sous la table, ou devant le siège)"""
    a = np.array(B.corps(me, ou, vue, None, qui=id_)); a = np.roll(a, -jambes(id_), 0); a[hanche:] = 0; b = a[hanche-1]; b[b[:, 3] > 0] = N; return Image.fromarray(a)
def assis(im, x, y, qui, vue='S', h=6, d=0):
    """assis sur un siège de hauteur h, dont le milieu est en (x, y) ; d : de combien il se penche (en pixels, vers le bas)"""
    me, ou, id_ = qui; im.alpha_composite(buste(me, ou, id_, vue), (x-16, y-h-28+d))
def yeux_fermes(im):
    """les paupières baissées : là où il y a un œil (un trait noir et son éclat, l'iris dessous), la peau, puis un trait"""
    a = np.array(im); h, w = a.shape[:2]; blanc = (a[..., :3] > 250).all(-1) & (a[..., 3] > 0); noir = (a[..., :3] == 0).all(-1) & (a[..., 3] > 0)
    for y, x in np.argwhere(blanc[8:28])+(8, 0):
        for d in (-1, 1):
            if 0 < x+d < w and noir[y, x+d] and (a[y+1, x] == a[y+1, x+d]).all() and not noir[y+1, x]: p = a[y+2, min(x, x+d)].copy(); a[y, x] = a[y, x+d] = a[y-1, x] if not noir[y-1, x] and abs(int(a[y-1, x][:3].sum())-int(p[:3].sum())) < 150 else p; a[y+1, x] = a[y+1, x+d] = N; break
    return Image.fromarray(a)
def dort(im, x, y, qui, h=0):
    """endormi dans un lit (`meubles.lit(x, y, …, occupe=1)`) : la tête sur l'oreiller, les yeux fermés, les épaules sous la couverture ; h : ce que le lit a de moins haut (une paillasse)"""
    me, ou, id_ = qui; k = jambes(id_)+torse(id_); c = yeux_fermes(B.corps(me, ou, 'S', None, qui=id_)).crop((0, k, 32, k+25)); im.alpha_composite(c, (round(x)-16, round(y)-66+h))
GORGEE = ['prend', 'monte']+['boit']*6+['monte', 'prend']+['pose']*7
CHOPE_ = {'prend': (10, -2), 'monte': (11, 3), 'boit': (10, 6), 'haut': (10, 19), 'cul sec': (12, 11)}      # la base de la chope : à droite du buveur, au-dessus de son siège
MICHETTE = M.grille(('....kkkk....', '..kkcdfdkk..', '.kbcfdcfddk.', 'kbccdfcddfek', 'kabccccdddck', 'kaabbbbccbbk', '.kkkkkkkkkk.'), dict(a=M.CUIR[0], b=M.CUIR[1], c=M.CUIR[3], d=M.BLE[2], e=M.BLE[3], f=M.BLE[4]))      # un petit pain ; il en mange la moitié d'un coup
ENTAME = M.grille(('.......kkk..', '......kfdkk.', '....kkgfcddk', '...kghgfcdek', '...kgggfddck', '..kggghfcbbk', '..kkkkkkkkk.'), dict(b=M.CUIR[1], c=M.CUIR[3], d=M.BLE[2], e=M.BLE[3], f=M.BLE[4], g=M.PATE[3], h=M.PATE[4]))
def manger(im, x, y, qui, vue, t, sol, h=6, s=1, partie=None): boire(im, x, y, qui, vue, t, sol, h, s, partie, (MICHETTE, ENTAME, ENTAME, [M.BLE[4], M.BLE[2], M.CUIR[3]]))
def boire(im, x, y, qui, vue, t, sol, h=6, s=1, partie=None, objet=None):
    """un buveur attablé (x, y : son siège), à l'instant t (le même geste mange un pain : `manger`) ; sol : où la chope se repose sur la table (à l'écran) ; s : de quel côté il la tient ; partie : 'corps', ou 'chope' (elle et la main : après la table)"""
    t %= L_; q, i = divmod(t-12, len(GORGEE)); F = 12+3*len(GORGEE); u = t-F; pleine = u < 24
    nom = 'pose' if t < 12 else GORGEE[i] if q < 3 else 'pose' if u < 6 else 'prend' if u < 7 else 'monte' if u < 8 else 'haut' if u < 17 else 'monte' if u < 18 else 'cul sec' if u < 32 else 'prend' if u < 33 else 'tape' if u < 35 else 'pose'
    d = -1 if nom == 'haut' else 1 if nom == 'tape' or nom == 'boit' and i in (3, 6) or nom == 'cul sec' and u % 5 < 2 else 0; me, ou, id_ = qui
    if partie != 'chope': assis(im, x, y, qui, vue, h, d)
    if partie == 'corps': return
    P = O.dessin_main(O.main_de(me, ou, 0, id_)); pose = nom in ('pose', 'tape'); a, z = CHOPE_.get(nom, (10, 0)); z -= torse(id_); X = x+s*a; Y = sol+(nom == 'tape') if pose else round((y-h-z+sol)/2) if nom == 'prend' else y-h-z+d; plein, vide, penche_, miettes_ = objet or (M.CHOPE, M.CHOPE_VIDE, M.CHOPE_PENCHEE, [M.MOUSSE[4], M.MOUSSE[3], M.MOUSSE[2]]); o = penche_ if nom == 'cul sec' else plein if pleine else vide
    colle(im, X, Y, {(s*p, q): c for (p, q), c in o.items()}); m, n = (0, -4) if nom == 'cul sec' and not objet else (4, -3) if objet else (3, -4); colle(im, X+(m if s > 0 else -m-1), Y+n, P)
    if u >= 33: eclats(im, X-s*2, Y-8, sol, u-33, 9, .8, x, miettes_)
    if objet and nom == 'cul sec' and u < 24: eclats(im, X-s*5, Y-4, y+6, u-18, 9, .7, x+3, miettes_)
def siege(im, x, y, qui, vue='S', b=4):
    """assis bien en face, les pieds au sol (un trône, un tabouret) : le buste descend de b pixels, les jambes se raccourcissent ; (x, y) : ses pieds"""
    me, ou, id_ = qui; b = max(1, b-jambes(id_)); c = B.corps(me, ou, vue, None, qui=id_); im.alpha_composite(c.crop((0, 28, 32, 40)), (x-16, y-36+28)); im.alpha_composite(c.crop((0, 0, 32, 29)), (x-16, y-36+b))
