"""Des arbres nés dans la roche (R, 27 et 28/12 : « il faut pas juste mettre un arbre sur un rocher, il faudrait faire un rocher + arbre » ; « des assets, arbres insérés dans des rochers »).
Une seule pièce : un rocher d'un bloc, une fente qui part de son sommet, et le tronc qui en sort. Le tronc s'enfonce dans le noir de la fente, la lèvre de pierre passe devant lui. Pas de racines dessinées.
python3 arbre_roche.py <png> : la planche des modèles"""
import sys; sys.dont_write_bytecode = True
import functools, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, rochers as R_
W, H, CX, SOL = 300, 340, 150, 300
B = R_.bloc
def arbre(code):
    """l'arbre sans son ombre ni ses racines, et l'axe de son tronc"""
    im = np.array(A.chene() if code == '1A' else A.quel(code)); im[(im[..., 3] > 0) & (im[..., 3] < 255)] = 0; l = np.nonzero(im[A.SOL-13, :, 3] > 0)[0]; l = l[np.abs(l-A.CX) < 16]; return im, int(round(l.mean()))
def cale(m, dy, dx): return np.roll(m, (dy, dx), (0, 1))
def ne(blocs, code, fx, fy, w, prof, g, penche=0, enfonce=1.02, mousse=.1, neige=0, fuite=(0, -14), bas_w=8):
    """fx, fy : le haut de la fente (depuis le pied du rocher) ; w : sa demi-largeur ; prof : sa profondeur ; penche : où elle finit ; fuite : par où elle continue sur le dessus du rocher"""
    r = random.Random(g); im = R_.rocher(blocs, g, neige=neige, mousse=mousse, taille=(W, H, CX, SOL), calme=True); a = np.array(im); roc = a[..., 3] == 255; ROC = np.array([list(c)[:3] for c in R_.ROC]).astype(int); x0, y0 = CX+fx, SOL-fy
    n = 6; G = [(x0-w*(1-k/n)**.8+penche*k/n-bas_w*.5+(r.uniform(-1.8, 1.8) if 0 < k < n else 0), y0+prof*k/n) for k in range(n+1)]; D = [(x0+w*(1-k/n)**.8+penche*k/n+bas_w*.5+(r.uniform(-1.8, 1.8) if 0 < k < n else 0), y0+1+prof*k/n) for k in range(n+1)]
    m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); d.polygon(G+D[::-1], fill=255); (e, f) = fuite; d.polygon([(x0-w*.8, y0+2), (x0-w*.35+e*.5-1, y0+f*.5), (x0+e, y0+f), (x0+w*.35+e*.5, y0+f*.5+1), (x0+w*.8, y0+2)], fill=255); F = (np.array(m) > 0) & roc; Y, X = np.mgrid[:H, :W]
    # le dedans de la fente : la paroi de gauche prend un peu de jour, le fond est noir
    a[F, :3] = ROC[0]*.55; g_ = F & ~(cale(F, 0, 5) & cale(F, 0, 2)); a[g_, :3] = ROC[1]*.9; bord = F & ~(cale(F, 0, 1) & cale(F, 0, -1) & cale(F, 1, 0) & cale(F, -1, 0)); a[bord, :3] = (8, 8, 18)
    levre = roc & ~F & cale(F, 0, -1); a[levre & (Y > y0-2), :3] = np.clip(a[levre & (Y > y0-2), :3]*1.0, 0, 255); jour = roc & ~F & (cale(F, 0, 1) | cale(F, 0, 2)) & (Y > y0); a[jour, :3] = np.clip(a[jour, :3]*1.28+8, 0, 255).astype(np.uint8)
    # l'arbre : son pied est au fond
    t, axe = arbre(code); px, py = round(x0+penche*enfonce*.7), round(y0+prof*enfonce); T = np.zeros_like(a); h0, w0 = t.shape[:2]; oy, ox = py-A.SOL, px-axe; ys, ye, xs, xe = max(0, oy), min(H, oy+h0), max(0, ox), min(W, ox+w0); T[ys:ye, xs:xe] = t[ys-oy:ye-oy, xs-ox:xe-ox]
    vert = T[..., 1].astype(int) > T[..., 0].astype(int)+6; plein = T[..., 3] > 0; pied = (np.abs(X-px) < 34) & (Y >= y0-1) & ~vert; vu = plein & (~pied | F) & ~((Y > SOL-10) & ~F)
    for k, (u, v) in enumerate(((.2, .84), (.42, .64), (.66, .4), (.86, .26))): q = F & pied & (Y > y0+prof*u); T[q, :3] = (T[q, :3]*(v if k == 0 else v/((.84, .64, .4)[k-1]))).astype(np.uint8)
    tr = vu & ~vert & (Y > y0-30) & (Y < y0+2); s_ = roc & ~F & ~vu & (cale(tr, 2, -4) | cale(tr, 3, -7) | cale(tr, 2, -2)) & (Y > y0-14); a[s_, :3] = (a[s_, :3]*.66).astype(np.uint8)      # l'ombre du tronc sur la pierre, à gauche
    a[vu] = T[vu]; cote = vu & F & ~(cale(F, 0, 1) & cale(F, 0, -1)); a[cote, :3] = (8, 8, 18)
    return Image.fromarray(a), CX, SOL
MODELES = {
 'chene': lambda g: ne([B(-26, -14, 74, 30, 60, 41+g, .1, .86, irr=.8), B(30, -13, 62, 28, 52, 52+g, .1, .86, irr=.8)], '1A', 4, 62, 12, 34, 41+g, penche=3),
 'pin': lambda g: ne([B(-8, -16, 78, 34, 104, 61+g, .14, .86, irr=.8), B(34, -10, 46, 26, 62, 66+g, .12, .86, irr=.8)], '3C', 0, 106, 9, 28, 61+g, penche=-3),
 'pin blanc': lambda g: ne([B(-8, -16, 78, 34, 104, 61+g, .14, .86, irr=.8), B(34, -10, 46, 26, 62, 66+g, .12, .86, irr=.8)], '3C', 0, 106, 9, 28, 61+g, penche=-3, neige=.8, mousse=0),      # là-haut : un pin vivant, pas un arbre mort (le trou noir, la neige et les branches faisaient un crâne de cerf)
 'noueux': lambda g: ne([B(-20, -12, 92, 28, 36, 71+g, .1, .88, irr=.8), B(40, -10, 48, 24, 26, 78+g, .1, .88, irr=.8)], '3F', -14, 42, 9, 18, 71+g),
 'mort': lambda g: ne([B(-24, -14, 66, 30, 72, 81+g, .12, .86, irr=.8), B(26, -13, 60, 28, 50, 88+g, .12, .86, irr=.8)], '5B', -18, 74, 10, 28, 81+g, neige=.8, mousse=0),
}
@functools.lru_cache(None)
def piece(nom, g=0): return MODELES[nom](g*17)
if __name__ == '__main__':
    n = list(MODELES); o = Image.new('RGB', (W*len(n), H*2), (44, 104, 34)); [o.paste(piece(k, g)[0], (W*i, H*g), piece(k, g)[0]) for i, k in enumerate(n) for g in (0, 1)]; o.save(sys.argv[1])
