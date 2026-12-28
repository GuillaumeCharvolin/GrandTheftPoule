"""Le chapeau des poteaux de bois, à choisir (R, 28/12) : trois formes, chacune sur une barrière, une borne au bord du chemin et un étendoir. python3 chapeaux.py → art/kit/chapeaux.png"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import copies as CO, cours as CR, sols as SO
from base import ART, ecrit
NOMS = [("aujourd'hui", "celui d'aujourd'hui"), ('écrasé', 'A. le même, un peu écrasé'), ('presque plat', 'B. presque plat'), ('arrondi', 'C. arrondi')]; W, H = 176, 74
def scene(f):
    g, r = (np.array(SO.matiere(n))[..., :3] for n in ('herbe', 'route')); Y, X = np.mgrid[:H, :W]; a = g[Y+40, X+20].copy(); m = Y > 60+np.round(np.sin(X/17.)*1.5); a[m] = r[Y, X][m]; z = m & ~np.roll(m, 1, 0); a[z] = (a[z]*.6).astype(a.dtype); I = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    x, y = 32, 50; CO.pose(I, CO.cloture(3), x, y); [CO.coiffe(I, x+k*19, y-16, 9, f) for k in (-1, 0, 1)]
    x, y = 82, 58; CO.borne(I, x, y); CO.coiffe(I, x, y-17, 13, f)
    q = Image.new('RGBA', I.size); CR.lessive(q, 112, 160, 54)
    if f != "aujourd'hui": p = q.load(); [p.__setitem__((u, v), (0, 0, 0, 0)) for c in (112, 160) for u in range(c-6, c+7) for v in range(6, 19)]
    I.alpha_composite(q)
    if f != "aujourd'hui": [CO.coiffe(I, c, 54-36, 11, f) for c in (112, 160)]
    return I
def planche():
    Z = 4; o = Image.new('RGBA', (W*Z+12+W*2, (H*Z+26)*len(NOMS)), (24, 26, 34, 255))
    for k, (f, n) in enumerate(NOMS): I = scene(f); y = k*(H*Z+26); o.alpha_composite(I.resize((W*Z, H*Z), 0), (0, y+26)); o.alpha_composite(I.resize((W*2, H*2), 0), (W*Z+12, y+26)); o.alpha_composite(I, (W*Z+12, y+26+H*2+10)); ecrit(o, 8, y+5, n, 16)
    return o
if __name__ == '__main__': o = planche(); o.convert('RGB').save(os.path.join(ART, 'kit', 'chapeaux.png')); print(o.size)
