"""Le chapeau des poteaux de bois (choisi le 28/12), sur tout ce qui en porte un : la barrière, la borne du chemin, l'étendoir, les ponts, le panneau. python3 chapeaux.py → art/kit/chapeaux.png"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import copies as CO, cours as CR, sols as SO
from base import ART, ecrit
W, H = 264, 84
def scene():
    g, r = (np.array(SO.matiere(n))[..., :3] for n in ('herbe', 'route')); Y, X = np.mgrid[:H, :W]; a = g[Y+40, X % g.shape[1]].copy(); m = Y > 68+np.round(np.sin(X/17.)*1.5); a[m] = r[Y, X % r.shape[1]][m]; z = m & ~np.roll(m, 1, 0); a[z] = (a[z]*.6).astype(a.dtype); I = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    CO.pose(I, CO.cloture(4), 44, 58); CO.borne(I, 98, 64); q = Image.new('RGBA', I.size); CR.lessive(q, 122, 170, 60); I.alpha_composite(q); CO.pose(I, CO.piquet(22, 2.8), 196, 62); CO.pose(I, CO.piquet(38, 4.4), 222, 62); CO.pose(I, CO.piquet(36, 2.6), 246, 62); return I
if __name__ == '__main__':
    Z = 4; I = scene(); o = Image.new('RGBA', (W*Z, H*Z+26+H+6), (24, 26, 34, 255)); o.alpha_composite(I.resize((W*Z, H*Z), 0), (0, 26)); o.alpha_composite(I, (0, H*Z+32))
    for x, n in ((20, 'la barrière'), (84, 'au bord du chemin'), (134, "l'étendoir"), (184, 'les ponts'), (232, 'le panneau')): ecrit(o, x*Z-20, 5, n, 14)
    o.convert('RGB').save(os.path.join(ART, 'kit', 'chapeaux.png')); print(o.size)
