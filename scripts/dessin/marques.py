"""Les marques des trois bandes : ce que des bandits griffonnent à la craie là où ils cachent leur butin (R, 28/12 : « ce serait le symbole des bandits ? Genre là où ils cachent leur butin […] un truc beaucoup moins majestué et noble que ce qu'ont les royaumes »).
Donc : pas de tête d'animal, pas de symétrie, pas d'or ; un trait épais, de travers, la craie qui a sauté par endroits. Trois propositions par bande, à choisir. python3 marques.py out.png"""
import sys; sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from dehors import autour
MARQUES = dict(
 foret=dict(A=('la hache', ('.....WW......', '..WW.WW......', '.WWWWWWWWW...', 'WWWWWWWWWW...', 'WWWWWWWWW....', 'WWWWWWW......', '.WW..WWW.....', '......WW.....', '......WW.....', '......WWW....', '.......WW....')),
  B=('le compte', ('.......W...W.', 'WW..WW.WW.WWW', 'WW..WW.WW.WW.', 'WW..WW.WWWWW.', '.WW.WW.WWWW..', '.WW.WWWWW.WW.', '.WWWWWWWW.WW.', '.WWWWW.WW.WW.', 'WWWWWW.WW.WW.', 'WW..WW..W..W.', '....W........')),
  C=('la grimace', ('WW.........WW', 'WWWW.....WWWW', '.WWWW...WWWW.', '..WWW...WWW..', '.............', 'W............', 'WW..W..W..WWW', '.WWWWWWWWWWW.', '.W.WW.WW.WW..', '..WWWWWWWW...', '....W..W.....'))),
 massif=dict(A=('la main', ('....WW.......', '.WW.WW.WW....', '.WW.WW.WW.WW.', '.WW.WW.WW.WW.', '.WW.WW.WW.WW.', '.WW.WW.WWWWW.', 'W.WWWWWWWWWW.', 'WW.WWWW.WWWW.', '.WWWWWW.WWW..', '..WWWWWWWWW..', '...WWWWWWW...')),
  B=("l'œuf fêlé", ('.....WWWW....', '....WWWWWW...', '...WWWWWWWW..', '..WWWWWWWWW..', '..WW.WWWW.WW.', '..W...WW...W.', '.W..W....W...', '.WWWWW..WWWW.', '.WWWWWWWWWWW.', '..WWWWWWWWW..', '....WWWWWW...')),
  C=('le gourdin', ('.......W..W..', '.....W.WWWW..', '......WWWWWWW', '....WWWWWWWW.', '.....WWWWWWWW', '...WWWWWWWW..', '....WWWWW.W..', '...WWWWW.....', '..WWW.W......', '.WWW.........', 'WWW..........'))),
 lac=dict(A=("l'arête", ('.................', '.W...W..W..W.....', '.WW..W..W..W.WW..', '..WW..W..W..WWWW.', '...WWWWWWWWWWW.WW', '..WW..W..W..WWWWW', '.WW..W..W..W.WW..', '.W...W..W..W.....')),
  B=("l'hameçon", ('.....WWW.....', '....WW.WW....', '.....WWW.....', '......WW.....', '......WW.....', '.W....WW.....', 'WWW...WW.....', 'W.WW..WW.....', '..WW.WWW.....', '...WWWW......', '....WW.......')),
  C=("l'anguille", ('.....WWWWW...', '....WW...WWW.', '...........WW', '..........WW.', '....WWWWWWW..', '..WWWW.......', '.WW..........', '.WWW.....WWW.', '...WWWWWWW.WW', '.....WWWWWWW.'))))
BANDES = dict(foret='la forêt noire, la bande de Brisebois', massif='le petit massif, la bande de Péage', lac='le lac du volcan, la bande de la Carpe')
def marque(a, x, y, bande='foret', quoi='A', m=None, T=(236, 228, 208)):
    """(x, y) : son milieu, son haut ; m : là où la craie prend. Elle a sauté par endroits, et ce qui l'entoure est un peu sali"""
    L = MARQUES[bande][quoi][1]; n = len(L[0]); q = np.zeros(a.shape[:2], bool); m = np.ones(q.shape, bool) if m is None else m
    for j, l in enumerate(L):
        for i, c in enumerate(l): q[y+j, x-n//2+i] = c == 'W'
    q &= m; b = autour(q) & ~q & m & (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0); a[b, :3] = (a[b, :3]*.74).astype(int); av = a[q, :3].copy(); a[q, :3] = T
    ys, xs = np.nonzero(q); u = (ys*7+xs*13+ys*xs) % 17 == 0; a[ys[u], xs[u], :3] = (av[u]*.5+np.array(T)*.5).astype(int); return a
def sur(b, quoi='A'):
    a = np.zeros((19, 21, 4), np.uint8); a[2:-2, 2:-2] = (116, 72, 36, 255); return Image.fromarray(marque(a, 10, 4, b, quoi)), 10, 18
def essai(out, Z=6, L=78, H=88):
    """chaque marque sur la cachette de sa bande"""
    import sols as SO, tresors as TR
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26); R = (('foret', 'tronc', 'bois'), ('massif', 'wagonnet', 'mont'), ('lac', 'barrique', 'sable')); o = Image.new('RGBA', (L*3, (H+3)*3-3), (0, 0, 0, 255))
    for j, (b, n, s) in enumerate(R):
        g = np.array(SO.matiere(s))[..., :3]; Y, X = np.mgrid[:H, :L*3]; o.paste(Image.fromarray(g[(Y+j*31) % 256, X % 256].astype(np.uint8)), (0, j*(H+3)))
        for i, k in enumerate('ABC'): q, x, y = TR.TOUS[n](0, k); o.alpha_composite(q, (L*i+L//2-x-(4 if n == 'tronc' else 0), j*(H+3)+H-16-y))
    o = o.resize((o.width*Z, o.height*Z), 0); d = ImageDraw.Draw(o)
    def mot(x, y, t): d.rectangle((x, y, x+16+d.textlength(t, font=f), y+38), fill=(18, 16, 20)); d.text((x+8, y+3), t, font=f, fill=(255, 236, 190))
    for j, (b, _, _) in enumerate(R):
        mot(8, j*(H+3)*Z+8, BANDES[b])
        for i, k in enumerate('ABC'): t = f'{k}  {MARQUES[b][k][0]}'; mot(int((i+.5)*L*Z-d.textlength(t, font=f)/2-8), (j*(H+3)+H-9)*Z, t)
    o.convert('RGB').save(out)
if __name__ == '__main__': essai(sys.argv[1])
