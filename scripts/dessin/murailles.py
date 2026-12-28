"""La muraille des quatre royaumes, côte à côte : le même dessin (`fort.py`), la pierre de chacun (`briques.MURS`, choisie par lui le 28/12). python3 murailles.py → art/kit/murailles.png"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import fort as FO, sols as SO
from base import ART, ecrit
class Toile:
    """un bout de terrain : l'herbe, un chemin qui passe la porte"""
    def __init__(s, w, h, sol, x):
        s.w, s.h, s.L = w, h, []; g, r = (np.array(SO.matiere(n))[..., :3] for n in (sol, 'chemin')); Y, X = np.mgrid[:h, :w]; a = g[Y % g.shape[0], X % g.shape[1]]; bord = 58+np.round(np.sin(Y/9.)*2+np.sin(Y/23.)*3); m = np.abs(X-x) < bord; a[m] = r[Y % r.shape[0], X % r.shape[1]][m]
        z = (np.abs(X-x) >= bord) & (np.abs(X-x) < bord+2); a[z] = (a[z]*.7).astype(a.dtype); s.im = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    def mets(s, y, f): s.L.append((y, len(s.L), f))
    def fini(s): [f(s.im) for _, _, f in sorted(s.L, key=lambda q: q[:2])]; return s.im
QUI = {'plaines': ('agnes_rudebrise', 'les plaines : brique de terre, pierre crème'), 'port': ('mathilde_boncru', 'le port : brique violette, pierre de sel'), 'montagnes': ('baudri_souche', 'les montagnes : ardoise bleue, pierre de neige'), 'guilde': ('hugo_ferrand', 'la guilde : brique brune, pierre de miel')}
def scene(pays, w=480, h=258):
    import monde as M
    t = Toile(w, h, 'alpage' if pays == 'montagnes' else 'herbe', w//2); y = h-34; FO.Fort([(w+60, y), (-60, y)], [(w//2, y)], s=FO.style(pays), ouvert=True, pays=pays).pose(t)
    t.mets(y+22, lambda I: M.pose_(I, w//2, y+22, M.Q(QUI[pays][0]), 'S')); return t.fini()
if __name__ == '__main__':
    L = [scene(p) for p in QUI]; w, h = L[0].size; o = Image.new('RGBA', (w*2+8, (h+22)*2+6), (24, 26, 34, 255))
    for k, (i, p) in enumerate(zip(L, QUI)): x, y = k % 2*(w+8), k//2*(h+28); o.alpha_composite(i, (x, y+22)); ecrit(o, x+8, y+3, QUI[p][1], 13)
    o.convert('RGB').save(os.path.join(ART, 'kit', 'murailles.png')); print(o.size)
