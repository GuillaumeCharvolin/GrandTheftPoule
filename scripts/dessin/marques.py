"""Les marques des trois bandes : ce que des bandits griffonnent à la craie là où ils cachent leur butin (R, 28/12 : « ce serait le symbole des bandits ? Genre là où ils cachent leur butin […] un truc beaucoup moins majestué et noble que ce qu'ont les royaumes »).
Donc : pas de tête d'animal, pas de symétrie, pas d'or ; un trait épais, de travers, la craie qui a sauté par endroits. Une par bande. python3 marques.py out.png"""
import sys; sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from dehors import autour
# choisies par l'utilisateur (28/12, « A, B, A », puis : « je voulais le gourdin pour le pays des duns ») ; écartées : le compte, la grimace, la main, l'œuf fêlé, l'hameçon, l'anguille
MARQUES = dict(
 foret=('la hache', ('.....WW......', '..WW.WW......', '.WWWWWWWWW...', 'WWWWWWWWWW...', 'WWWWWWWWW....', 'WWWWWWW......', '.WW..WWW.....', '......WW.....', '......WW.....', '......WWW....', '.......WW....')),
 massif=('le gourdin', ('.......W..W..', '.....W.WWWW..', '......WWWWWWW', '....WWWWWWWW.', '.....WWWWWWWW', '...WWWWWWWW..', '....WWWWW.W..', '...WWWWW.....', '..WWW.W......', '.WWW.........', 'WWW..........')),
 lac=("l'arête", ('.................', '.W...W..W..W.....', '.WW..W..W..W.WW..', '..WW..W..W..WWWW.', '...WWWWWWWWWWW.WW', '..WW..W..W..WWWWW', '.WW..W..W..W.WW..', '.W...W..W..W.....')))
BANDES = dict(foret='la forêt noire, la bande de Brisebois', massif='le Pays de Dun, la bande de Péage', lac='le lac du volcan, la bande de la Carpe')
def marque(a, x, y, bande='foret', m=None, T=(236, 228, 208)):
    """(x, y) : son milieu, son haut ; m : là où la craie prend. Elle a sauté par endroits, et ce qui l'entoure est un peu sali"""
    L = MARQUES[bande][1]; n = len(L[0]); q = np.zeros(a.shape[:2], bool); m = np.ones(q.shape, bool) if m is None else m
    for j, l in enumerate(L):
        for i, c in enumerate(l): q[y+j, x-n//2+i] = c == 'W'
    q &= m; b = autour(q) & ~q & m & (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0); a[b, :3] = (a[b, :3]*.74).astype(int); av = a[q, :3].copy(); a[q, :3] = T
    ys, xs = np.nonzero(q); u = (ys*7+xs*13+ys*xs) % 17 == 0; a[ys[u], xs[u], :3] = (av[u]*.5+np.array(T)*.5).astype(int); return a
def sur(b):
    a = np.zeros((19, 21, 4), np.uint8); a[2:-2, 2:-2] = (116, 72, 36, 255); return Image.fromarray(marque(a, 10, 4, b)), 10, 18
def essai(out, Z=6, L=100, H=92):
    """chaque marque, sur une cachette de sa bande"""
    import sols as SO, tresors as TR
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22); R = (('foret', 'tronc', 'bois'), ('massif', 'wagonnet', 'mont'), ('lac', 'barrique', 'sable')); o = Image.new('RGBA', (L*3, H), (0, 0, 0, 255))
    for j, (b, n, s) in enumerate(R): g = np.array(SO.matiere(s))[..., :3]; Y, X = np.mgrid[:H, :L]; o.paste(Image.fromarray(g[(Y+j*31) % 256, X % 256].astype(np.uint8)), (j*L, 0)); q, x, y = TR.TOUS[n](0); o.alpha_composite(q, (L*j+L//2-x, H-18-y))
    o = o.resize((o.width*Z, o.height*Z), 0); d = ImageDraw.Draw(o)
    for j, (b, _, _) in enumerate(R):
        for y, t in ((8, BANDES[b]), (H*Z-46, MARQUES[b][0])): d.rectangle((j*L*Z+8, y, j*L*Z+24+d.textlength(t, font=f), y+34), fill=(18, 16, 20)); d.text((j*L*Z+16, y+4), t, font=f, fill=(255, 236, 190))
    o.convert('RGB').save(out)
if __name__ == '__main__': essai(sys.argv[1])
