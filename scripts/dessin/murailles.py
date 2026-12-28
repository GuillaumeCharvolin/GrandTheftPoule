"""La couleur des murailles, royaume par royaume (R, 28/12 : « faudrait une couleur des murailles adaptée aux différents royaumes, tu me proposes une sélection pour chaque royaume et je te dis »).
Le dessin est celui de la muraille choisie (`fort.py`) : on n'échange que deux palettes, la brique (7 tons) et la pierre claire (4 tons). python3 murailles.py [plaines port montagnes guilde] → art/kit/murailles-*.png"""
import sys; sys.dont_write_bytecode = True
import os, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import briques as BR, fort as FO, sols as SO
from base import hx, ART, ecrit
NUIT, VERT = '20242f 2b3140 363e4f 404a5d 4c586d 6f7f94 93a3b4', '2f4a44 4c6e60 739684 a4c6b2'
CHOIX = {      # royaume : (nom, la brique, la pierre claire)
 'plaines': [('pierre blonde, grès vert', '3c3020 5c4a30 7c6642 8e774e 9e875c c0a87a dcc89c', '2c4a34 4a7050 749870 a8c894'),
             ('brique de terre, pierre crème', '2a1a12 3e281a 583a28 684632 78543c 9c7450 c09870', '5c4c34 8c7a58 b8a67c e0d2a8'),
             ("comme aujourd'hui : brique nuit, pierre verte", NUIT, VERT)],
 'port': [('granit gris bleu, pierre écaille', '2c3440 424c5a 5a6676 687486 768496 98a6b6 bccad4', '1c4854 2e6e7e 549aa8 98d0d4'),
          ('brique violette, pierre de sel', '1c182c 2a2440 3c3458 483f68 564c78 7a6ea0 a094c0', '545e72 828ca0 b0bac8 e0e8ee'),
          ('pierre blanchie par le sel, pierre mauve', '4c5060 6c7284 8a92a2 9aa2b0 a8b0bc c6ced6 e2e8ec', '3c385c 625e88 928eb4 c6c2de')],
 'montagnes': [('granit sombre, pierre de neige', '1e1e24 2e2e36 40404a 4c4c58 585866 7c7c8a a0a0ae', '525c68 848e9a b4bec8 e6eef4'),
               ('roche rouge, granit clair', '241214 381c1e 502a2a 603432 70403c 98645c bc8c80', '42424c 686874 9494a0 c6c6d0'),
               ('ardoise bleue, pierre de neige', '141a30 1e2844 2c3a5e 36466e 42547e 6478a4 8ea2c8', '525c68 848e9a b4bec8 e6eef4')],
 'guilde': [('grès doré, pierre brune', '46341c 66502c 88703e 9a804a aa9058 c8b07a e2d0a0', '3c2614 623f20 8e6234 c2945a'),
            ('brique brune, pierre de miel', '1e140e 302116 47321f 563e28 654a32 8a6a48 b08e66', '5e4220 8e6a34 bc9650 e6cc8c'),
            ('brique nuit, pierre de miel', NUIT, '5e4220 8e6a34 bc9650 e6cc8c')]}
def style(pays, k):
    """la muraille de ce royaume, avec ces couleurs"""
    _, b, p = CHOIX[pays][k]; T, B = hx(b), hx(p); d, m, c, l = B
    return dict(FO.style(pays), pays=pays, brique=T, bord=B, face=functools.partial(BR.brique, T=T), sol=BR.dalles(c, (np.array(m)*.8+np.array(c)*.2).astype(int), l))
class Toile:
    """un bout de terrain : l'herbe, un chemin qui passe la porte"""
    def __init__(s, w, h, sol, x):
        s.w, s.h, s.L = w, h, []; g, r = (np.array(SO.matiere(n))[..., :3] for n in (sol, 'chemin')); Y, X = np.mgrid[:h, :w]; a = g[Y % g.shape[0], X % g.shape[1]]; bord = 58+np.round(np.sin(Y/9.)*2+np.sin(Y/23.)*3); m = np.abs(X-x) < bord; a[m] = r[Y % r.shape[0], X % r.shape[1]][m]
        z = (np.abs(X-x) >= bord) & (np.abs(X-x) < bord+2); a[z] = (a[z]*.7).astype(a.dtype); s.im = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    def mets(s, y, f): s.L.append((y, len(s.L), f))
    def fini(s): [f(s.im) for _, _, f in sorted(s.L, key=lambda q: q[:2])]; return s.im
def scene(pays, k, w=560, h=258, qui=None):
    import monde as M
    t = Toile(w, h, 'alpage' if pays == 'montagnes' else 'herbe', w//2); y = h-34; FO.Fort([(w+60, y), (-60, y)], [(w//2, y)], s=style(pays, k), ouvert=True, pays=pays).pose(t)
    if qui: t.mets(y+22, lambda I: M.pose_(I, w//2, y+22, M.Q(qui), 'S'))
    return t.fini()
QUI = dict(plaines='agnes_rudebrise', port='mathilde_boncru', montagnes='baudri_souche', guilde='hugo_ferrand')
def planche(pays):
    L = [scene(pays, k, qui=QUI[pays]) for k in range(len(CHOIX[pays]))]; w, h = L[0].size; o = Image.new('RGBA', (w, (h+22)*len(L)), (24, 26, 34, 255))
    for k, i in enumerate(L): o.alpha_composite(i, (0, k*(h+22)+22)); ecrit(o, 8, k*(h+22)+3, f'{"ABC"[k]}. {CHOIX[pays][k][0]}', 14)
    return o
if __name__ == '__main__':
    for p in sys.argv[1:] or CHOIX: o = planche(p); o.convert('RGB').save(os.path.join(ART, 'kit', f'murailles-{p}.png')); print(p, o.size)
