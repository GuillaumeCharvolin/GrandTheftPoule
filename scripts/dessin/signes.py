"""Comment on voit d'un coup d'œil qu'un arbre se coupe : six idées, posées sur les trois chênes 1A, 1D, 1E, dans le même bout de forêt.
`python3 scripts/dessin/signes.py` → art/patrons/arbres-signes.png"""
import sys; sys.dont_write_bytecode = True
import os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import arbres as A, outils
from arbres import N, CX, SOL, W, H, hx, gam, ECORCE, COUPES
from chute import COEUR
OR = gam('8a5204 d89808 ffd438 fff0a0'); NU = dict(zip(ECORCE, gam('9c6428 cc9450 ecc484 fce4b4')))

def tronc(im, code, h):
    """les pixels du tronc à la hauteur h : du bord gauche au bord droit (l'écorce, entre les deux traits noirs)"""
    c = COUPES[code]['tronc'][0]; (x0, h0, _), (x1, h1, _) = next((p, q) for p, q in zip(c, c[1:]) if p[1] <= h <= q[1]); m = round(CX+x0+(x1-x0)*(h-h0)/(h1-h0)); px = im.load(); y = SOL-h; a = b = m
    while px[a-1, y] in ECORCE: a -= 1
    while px[b+1, y] in ECORCE: b += 1
    return a, b, y
def ecorce_nue(im, code, r):
    """A : le bas du tronc est écorcé, le bois clair se voit de loin"""
    px = im.load()
    for h in range(11, 27):
        a, b, y = tronc(im, code, h)
        for x in range(a, b+1):
            d = (0, 1, 2, 1, 0, 1, 1, 2, 0, 1, 2, 0, 1, 0, 1, 2)[(x-a) % 16]
            if h < 12+d % 2 or h > 25-d: continue
            px[x, y] = ECORCE[0] if h == 25-d else NU.get(px[x, y], px[x, y])
def marque(im, code, r):
    """B : un carré d'écorce enlevé, une croix de peinture dessus (le « martelage » : c'est ainsi qu'on marque un arbre à couper)"""
    px = im.load(); a, b, _ = tronc(im, code, 20); m = (a+b)//2; motif = ['.kkkkkk.', 'kwwwwwwk', 'krrwwrrk', 'kwrrrrwk', 'kwwrrwwk', 'kwwrrwwk', 'kwrrrrwk', 'krrwwrrk', 'kwwwwwwk', '.kkkkkk.']
    for j, l in enumerate(motif):
        for i, c in enumerate(l):
            if c != '.': px[m-3+i, SOL-26+j] = {'k': ECORCE[0], 'w': COEUR[3] if i > 3 else COEUR[2], 'r': hx('e03420') if i > 3 else hx('b01c14')}[c]
def entaille(im, code, r):
    """C : une grosse entaille déjà commencée (le bas à plat, le haut en biais), des copeaux par terre"""
    px = im.load(); a, _, _ = tronc(im, code, 16); y = SOL-15
    for k in range(-1, 7):
        for j in range(-7+max(0, k), 2):
            x = a+k; haut = -7+max(0, k); px[x, y+j] = (0, 0, 0, 0) if k < 0 and haut < j < 1 else N if j == haut or j == 1 or k == 6 else COEUR[1] if j == haut+1 else COEUR[3] if j == 0 else COEUR[2]
    for dx, dy in ((-20, 3), (-13, 6), (-9, 1), (-3, 7), (6, 5)):
        x, y = CX+dx, SOL+dy
        for i in range(-1, 4):
            for j in range(-1, 3):
                if i in (-1, 3) and j in (-1, 2): continue
                px[x+i, y+j] = N if i in (-1, 3) or j in (-1, 2) else COEUR[3] if j == 0 else COEUR[2]
def ruban(im, code, r):
    """D : un ruban de tissu, d'une couleur qu'aucun arbre n'a"""
    px = im.load(); m = sum(tronc(im, code, 20)[:2])//2
    for h in range(17, 24):
        a, b, y = tronc(im, code, h)
        for x in range(a-1, b+2):
            k = h-(18 if abs(x-m) < 3 else 19); t = (x-a)/(b-a)
            if 0 <= k <= 3: px[x, y] = N if x in (a-1, b+1) else OR[0] if k == 0 else OR[1] if t < .35 else OR[3] if .6 < t < .85 and k == 2 else OR[2]
            elif k in (-1, 4) and a <= x <= b: px[x, y] = N if k < 0 else ECORCE[0]
    a, b, _ = tronc(im, code, 20); x = b-2      # le bout qui pend
    for j in range(8):
        for i in range(4): px[x+i, SOL-17+j] = N if i in (0, 3) or j == 7 else OR[1] if i == 1 else OR[2]
def hache(im, code, r):
    """E : une hache plantée dans le tronc, le manche vers la droite"""
    a, b, _ = tronc(im, code, 20); o = outils.dessin('hache', 3, -1, 62); px = im.load(); fer = [q for q, c in o.items() if c in outils.MATIERE[3]]; gx, gy = min(q[0] for q in fer), sum(q[1] for q in fer)//len(fer)
    for (x, y), c in o.items():
        X, Y = b-4+x-gx, SOL-20+y-gy
        if 0 <= X < W and x-gx >= 3: px[X, Y] = c      # le tranchant est dans le bois
    for j in range(-4, 5): px[b-2, SOL-19+j] = N if abs(j) < 4 else ECORCE[0]
def glands(im, code, r):
    """F : des glands plein le feuillage, et quelques-uns par terre"""
    px = im.load(); vert = set(A.VERT); L = []
    motif = ['.kk.', 'kbbk', 'kjjk', 'kojk', '.kk.']; C = {'k': N, 'b': hx('8a5220'), 'j': hx('f0b030'), 'o': hx('c07c18')}
    lieux = [(x, y) for x in range(4, W-6) for y in range(6, SOL-34) if all(px[x+i, y+j] in vert for i in (0, 3) for j in (0, 4))]; r.shuffle(lieux)
    for q in lieux:
        if len(L) < 13 and all(abs(q[0]-p[0])+abs(q[1]-p[1]) > 13 for p in L): L.append(q)
    for x, y in L+[(CX-22, SOL-2), (CX+17, SOL+1), (CX+25, SOL-4)]:
        for j, l in enumerate(motif):
            for i, c in enumerate(l):
                if c != '.': px[x+i, y+j] = C[c]
IDEES = [('A. le tronc écorcé', ecorce_nue), ('B. la marque du bûcheron', marque), ('C. déjà entaillé', entaille), ('D. le ruban', ruban), ('E. la hache plantée', hache), ('F. les glands', glands)]
def signe(f, code): im = A.pose(**COUPES[code]); f(im, code, random.Random(4)); return im
def planche():
    K = 3; l, h = 236, 176; im = Image.new('RGBA', (l*3+8, h*2+4), N); textes = []; lui = outils.tient('bûcheron', 'plaines', 'hache', 'SE')
    for i, (nom, f) in enumerate(IDEES):
        p = A.herbe(l, h, A.SOLS['herbe'].split(), 7)
        for c, x, y in (('4A', 74, 112), ('2B', 150, 110), ('1C', 214, 116), ('1A', 36, 126), ('1D', 112, 136), ('4E', 156, 160), ('1E', 192, 156)): A.coller(p, signe(f, c) if c in COUPES else A.quel(c), x, y)
        p.alpha_composite(A.ombre(), (63, 158)); p.alpha_composite(lui, (30, 108)); X, Y = i % 3*(l+4), i//3*(h+4); im.alpha_composite(p, (X, Y)); textes.append((X+l//2, Y+3, nom, 26))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, textes, K); im.convert('RGB').save(os.path.join(A.D, 'arbres-signes.png'))
if __name__ == '__main__': planche()
