"""La nuit : une seule règle pour tout ce qui est dessiné. La couleur baisse et bleuit ; chaque lumière du jeu (lanternes, braseros, feux, phare : `REGLAGES.lumieres`) rend le jour autour d'elle, un peu plus chaud, en trois cercles nets (jamais de dégradé) ;
les flammes et les fenêtres restent allumées : on les reconnaît à leur couleur, donc rien n'est à redessiner.
python3 nuit.py <dossier> <sortie.png> x0 y0 x1 y1"""
import sys; sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facades import *
from meubles import BRAISE
import ile as IL
SOMBRE = np.array((.27, .33, .5)); BLEU_ = np.array((6, 8, 18)); CHAUD = np.array((1.04, .93, .72)); CLAIR = [np.array(tuple(int(c[i:i+2], 16) for i in (0, 2, 4)), float) for c in ('b4641c', 'd88428', 'f0a838', 'fccc68', 'fff0b8')]
def anneaux(d, r):
    """la clarté à la distance d d'une flamme de portée r : trois cercles nets"""
    return np.where(d < r*.5, 1., np.where(d < r*.78, .66, np.where(d < r, .34, 0.)))
def nuit(im, feux, fort=1., lueur=True, sombre=SOMBRE, rayon=26):
    """im : ce qui est peint ; feux : (x, y, portée en pixels) et, s'il faut, la clarté la plus forte (autour du joueur, on voit un peu : `noirceurDePres`) ; fort : 0, le jour ; 1, la nuit noire"""
    a = np.array(im.convert('RGB')).astype(float); H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; I = np.zeros((H, W)); k = a.astype(int); code = k[..., 0]*65536+k[..., 1]*256+k[..., 2]; C = lambda T: [int(c[0])*65536+int(c[1])*256+int(c[2]) for c in T]
    vive = np.isin(code, C(BRAISE)[1:]); vitre = [code == c for c in C(VITRE)]; V = np.any(vitre, axis=0); V &= sum(np.roll(V, q, ax) for ax in (0, 1) for q in (1, -1)) >= 2
    for x, y, r, *m in feux: I = np.maximum(I, np.minimum(anneaux(np.hypot(xx-x, (yy-y-r*.12)*1.25), r), *(m or [1.])))       # le sol est vu de haut : la clarté est un peu aplatie
    if lueur:      # une petite lanterne de façade, une fenêtre : juste une lueur autour
        for m, r in ((vive, rayon), (V, 9)):
            g = m.astype(float); 
            for ax in (0, 1): c = np.cumsum(np.pad(g, [(r+1, r) if q == ax else (0, 0) for q in (0, 1)]), axis=ax); n = g.shape[ax]; g = (np.take(c, range(2*r+1, 2*r+1+n), ax)-np.take(c, range(0, n), ax))
            I = np.maximum(I, np.where(g > (34 if m is vive else 120), .34, 0))
    I = (I*fort)[..., None]; J = 1-fort*(1-sombre); out = (a*J+BLEU_*fort)*(1-I)+np.minimum(255, a*(1+(CHAUD-1)*fort))*I
    if fort > .3:
        out[vive] = a[vive]
        for i, m in enumerate(vitre): out[m & V] = CLAIR[i]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
CIEL_NOIR = [np.array(tuple(int(c[i:i+2], 16) for i in (0, 2, 4)), np.uint8) for c in ('0c1424', '142038', '1c2c4a', '2c4066', '6480a8')]
def dedans(im, feux, mur):
    """une pièce, le soir : la nuit aux vitres, le foyer (ses trois cercles vont jusqu'aux tables), les lanternes des poteaux ; moins sombre que dehors : on doit reconnaître les visages"""
    from meubles import CIEL
    a = np.array(im.convert('RGB')); m = [(a[:mur] == np.array(c[:3], np.uint8)).all(-1) for c in CIEL]
    for i, q in enumerate(m): a[:mur][q] = CIEL_NOIR[i]
    return nuit(Image.fromarray(a), [(x, y, r*4.2) for x, y, r in feux], .9, sombre=np.array((.5, .46, .6)), rayon=40).convert('RGBA')
def coin(dossier, x0, y0, x1, y1, fort=1.):
    L, P, c = IL.Ile(dossier).coin(x0, y0, x1, y1, brut=True); im = L.rend(); return nuit(im, [(x, y, r*IL.U) for x, y, r in L.feux], fort).crop(c)
if __name__ == '__main__': v = sys.argv[1:]; coin(v[0], *map(float, v[2:6])).save(v[1])
