"""Le contrôle d'une pièce avant de la montrer : ce que l'utilisateur voit au premier coup d'œil, cherché par la machine. Chaque ligne vient d'une de ses critiques (`.claude/skills/pixel-art/critiques.md`).
python3 controle.py piece.png… (une pièce au fond transparent) ; `vue.png…` (un morceau d'île, sans fond transparent : `slop.py` compte le reste). Dans un script : `controle.piece(image)` rend la liste de ce qui ne va pas, vide si tout va bien."""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from base import doubles
HOMME, LARGE = 28, 19      # quelqu'un : sa hauteur, sa largeur
TAILLES = dict(marche=(6, 8), porte=(40, 56), sentier=(60, 70), chemin=(115, 130), route=(170, 185))      # en pixels : ce qui est juste pour lui
pts = lambda m: [(int(x), int(y)) for y, x in zip(*np.nonzero(m))]
def sans_trait(a, entiere=True):
    """« il manque un trait noir ici », « la herse est coupée en deux » : une couleur qui touche le vide ou le bord de son image. entiere=False : le bord de l'image ne compte pas (un mur, une route : des pièces qui se suivent)"""
    op = a[..., 3] > 127; col = op & (a[..., :3].sum(-1) > 0); vide = np.pad(~op, 1, constant_values=entiere); h, w = op.shape
    return pts(col & (vide[:h, 1:-1] | vide[2:, 1:-1] | vide[1:-1, :w] | vide[1:-1, 2:]))
def paquets(a, n=3):
    """« il te faudrait une règle qui interdit les packs de pixels noirs » : un carré de n × n tout noir"""
    m = (a[..., 3] > 127) & (a[..., :3].sum(-1) == 0); q = m[:m.shape[0]-n+1, :m.shape[1]-n+1].copy()
    for i in range(n):
        for j in range(n): q &= m[i:m.shape[0]-n+1+i, j:m.shape[1]-n+1+j]
    return pts(q)
def isoles(a):
    """« slop pixel » : un pixel seul, loin de ses huit voisins (pas un reflet d'un ton voisin)"""
    c = a[..., :3].astype(int); op = a[..., 3] > 127; l = c@np.array([3, 6, 1])/10; h, w = l.shape; L = np.pad(l, 1, mode='edge'); O = np.pad(op, 1); m = op.copy()
    for i, j in ((0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1), (2, 2)): m &= (np.abs(L[i:i+h, j:j+w]-l) > 26) & O[i:i+h, j:j+w]
    return pts(m)
def aplats(a, mini=7):
    """« entouré de noir, une seule couleur dedans, plus de six pixels : ça mérite une nuance »"""
    from slop import aplats as f
    q = a[..., :3].astype(int).copy(); q[a[..., 3] < 128] = (1, 2, 3); return [(t, x, y) for t, x, y in f(q[..., 0]*65536+q[..., 1]*256+q[..., 2], mini) if a[y, x, 3] > 127]
def de_travers(a):
    """« il est même pas symétrique, le blason » : les pixels dont le reflet n'est pas là (la forme seulement, la lumière a le droit de changer)"""
    op = a[..., 3] > 127; x = np.nonzero(op.any(0))[0]; q = op[:, x[0]:x[-1]+1]; return pts(q & ~q[:, ::-1])
TOLERE = {'pixel seul': 18}      # pour mille pixels : ce que montrent neuf sur dix de ses pièces validées (un clou, un éclat, un œil) ; en dessous, rien à dire. Les quatre autres défauts : zéro sur les pièces neuves
SORTES = (('trait doublé', lambda a: doubles(a)), ('paquet noir', paquets), ('pixel seul', isoles), ('aplat cerné', aplats))
def piece(im, emblème=False, entiere=True, sauf=()):
    """tout ce qui cloche sur une pièce : [(quoi, combien, où)]. entiere=False : une pièce qui se répète (un mur, une route) a le droit de toucher les bords"""
    a = np.array(im.convert('RGBA') if isinstance(im, Image.Image) else np.clip(im, 0, 255).astype(np.uint8)); L = [(n, len(q), q[:4]) for n, f in (('sans trait noir', lambda a: sans_trait(a, entiere)), *SORTES) if n not in sauf for q in [f(a)] if 1000*len(q) > TOLERE.get(n, 0)*(a[..., 3] > 127).sum()]
    if emblème and de_travers(a): L.append(('pas symétrique', len(de_travers(a)), de_travers(a)[:4]))
    return L
if __name__ == '__main__':
    for f in sys.argv[1:]: r = piece(Image.open(f)); print(os.path.basename(f), ':', 'rien' if not r else ''); [print('   ', *q) for q in r]
