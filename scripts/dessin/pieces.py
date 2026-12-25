# Les pièces de la v0.4, dans le style de HatHome (le jeu de l'utilisateur) :
# contour noir, coins coupés à 45°, aplats vifs, bandes nettes le long des bords, pas de texture.
# python3 scripts/dessin/pieces.py  ->  art/archives/planche-1.png (taille réelle, à corriger)
import os
from PIL import Image, ImageDraw
ICI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'archives')
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (0, 2, 4)) + (255,)
N = (0, 0, 0, 255)
# du plus sombre au plus clair : ombre, base, lumière
T = {'rouge': ('560003', '910005', 'c60007'), 'creme': ('cf9c5e', 'ffc175', 'ffd9a0'), 'bois': ('3c1400', '6e2800', '963c00'),
     'pierre': ('606060', '808080', 'b2b2b2'), 'verre': ('0737ef', '08acff', 'b5d7ff'), 'or': ('ff9900', 'ffce00', 'ffff00'),
     'nuit': ('0b042b', '100647', '1f0c93'), 'vert': ('2d8c00', '3cd200', '5aff1e'), 'blanc': ('bcbcbc', 'd8d8d8', 'ffffff'), 'violet': ('560a5f', '710d7e', '9611a9')}
T = {k: [hx(c) for c in v] for k, v in T.items()}

def coupe(x0, y0, x1, y1, c=0, bas=True):
    """rectangle aux coins coupés à 45° (c pixels)"""
    b = c if bas else 0
    return [(x0+c, y0), (x1-c, y0), (x1, y0+c), (x1, y1-b), (x1-b, y1), (x0+b, y1), (x0, y1-b), (x0, y0+c)]

def piece(im, forme, tons, l=2, o=3, trait=1, dans=None):
    """un aplat, son contour noir, une bande claire en haut à gauche (l), une bande sombre en bas à droite (o)"""
    W, H = im.size; m = Image.new('1', (W, H)); ImageDraw.Draw(m).polygon(forme, fill=1); p = m.load()
    if dans: q = dans.load()
    d = lambda x, y: 0 <= x < W and 0 <= y < H and p[x, y] and (not dans or q[x, y])
    xs = [int(a) for a, _ in forme]; ys = [int(b) for _, b in forme]; px = im.load(); T_ = T[tons]
    for y in range(max(0, min(ys)), min(H, max(ys)+1)):
        for x in range(max(0, min(xs)), min(W, max(xs)+1)):
            if not d(x, y): continue
            e = trait
            if any(not d(x+a, y+b) for a in range(-e, e+1) for b in range(-e, e+1) if abs(a)+abs(b) <= e): px[x, y] = N
            elif not d(x+e+o, y) or not d(x, y+e+o): px[x, y] = T_[0]
            elif not d(x-e-l, y) or not d(x, y-e-l): px[x, y] = T_[2]
            else: px[x, y] = T_[1]

def fenetre(im, x, y, w=44, h=44):
    piece(im, coupe(x, y, x+w-1, y+h-1, 6), 'bois', 2, 2)
    piece(im, coupe(x+5, y+5, x+w-6, y+h-6, 4), 'verre', 0, 5)
    px = im.load()                                   # un reflet en biais, comme la verrière du vaisseau
    for j in range(h-18):
        for i in range(6):
            a, b = x+w//2+2-j//1+i, y+9+j
            if x+8 < a < x+w-9 and px[a, b] == T['verre'][1]: px[a, b] = T['verre'][2]
    d = ImageDraw.Draw(im); c = x+w//2-1
    d.rectangle((c-2, y+4, c+3, y+h-5), fill=N); d.rectangle((c-1, y+4, c+2, y+h-5), fill=T['bois'][1])
    r = y+h//2-1; d.rectangle((x+4, r-2, x+w-5, r+3), fill=N); d.rectangle((x+4, r-1, x+w-5, r+2), fill=T['bois'][1])
    piece(im, coupe(x-4, y+h-3, x+w+3, y+h+6, 2), 'bois', 2, 2)

def porte(im, x, y, w=60, h=100):
    piece(im, coupe(x-7, y-7, x+w+6, y+h-1, 16, False), 'pierre', 2, 3)
    piece(im, coupe(x, y, x+w-1, y+h-1, 12, False), 'bois', 2, 4)
    d = ImageDraw.Draw(im)
    for i in (1, 2): d.line((x+i*w//3, y+1, x+i*w//3, y+h-2), fill=N)
    for r in (y+20, y+h-26):
        piece(im, coupe(x+1, r, x+w-2, r+9, 0), 'nuit', 1, 2)
    piece(im, coupe(x+w-16, y+h//2+2, x+w-8, y+h//2+10, 2), 'or', 1, 2)

def cheminee(im, x, y, h=52):
    piece(im, coupe(x, y+8, x+31, y+h, 0), 'pierre', 2, 6)
    piece(im, coupe(x-4, y, x+35, y+13, 3), 'pierre', 2, 3)
    ImageDraw.Draw(im).rectangle((x+6, y+4, x+25, y+7), fill=N)

def toit(im, x0, y0, x1, y1, pente=26, tw=33, th=22, tons='rouge'):
    forme = [(x0+pente, y0), (x1-pente, y0), (x1, y1-6), (x1, y1), (x0, y1), (x0, y1-6)]
    m = Image.new('1', im.size); ImageDraw.Draw(m).polygon(forme, fill=1)
    ImageDraw.Draw(im).polygon(forme, fill=N); n = (y1-y0)//th; cx = (x0+x1+1)//2
    for r in range(n+1, -1, -1):                     # du bas vers le haut : chaque rang recouvre le suivant
        y = y1-(n-r)*th-th; dec = 0 if r % 2 else tw//2
        for k in range(-8, 9):
            x = cx-tw//2+k*tw+dec
            piece(im, [(x, y-8), (x+tw, y-8), (x+tw, y+th-8), (x+tw-8, y+th), (x+8, y+th), (x, y+th-8)], tons, 3, 4, 1, m)
    ImageDraw.Draw(im).line((forme[0], forme[1], forme[2], forme[3], forme[4], forme[5], forme[0]), fill=N, width=2)
    piece(im, coupe(x0+pente-7, y0-9, x1-pente+7, y0+5, 5), 'bois', 2, 4)

def maison(w=250):
    """maison des plaines : soubassement de pierre, colombages, toit de tuiles"""
    W, H = w+40, 288; im = Image.new('RGBA', (W, H)); x0, x1 = 20, 20+w-1; sol = H-6; haut = sol-128; cx = (x0+x1+1)//2
    piece(im, coupe(x0, haut, x1, sol, 0), 'creme', 0, 5)
    ombre = ImageDraw.Draw(im); ombre.rectangle((x0+1, haut, x1-1, haut+15), fill=T['creme'][0])   # l'ombre du toit
    piece(im, coupe(x0-3, sol-20, x1+3, sol, 4), 'pierre', 2, 4)
    for x in (x0-2, x1-11): piece(im, coupe(x, haut, x+13, sol-19, 0), 'bois', 2, 4)
    piece(im, coupe(x0+10, sol-72, x1-10, sol-61, 0), 'bois', 2, 3)
    for x in (x0+32, x1-32-47): fenetre(im, x+2, haut+27)
    porte(im, cx-30, sol-100)
    toit(im, x0-16, haut-96, x1+16, haut+12)
    cheminee(im, x0+34, haut-132, 74)                 # posée sur le pan avant : elle passe devant le faîte
    return im

def tonneau(im, x, y):
    piece(im, coupe(x, y, x+35, y+45, 7), 'bois', 3, 6)
    d = ImageDraw.Draw(im)
    for i in (12, 23): d.line((x+i, y+1, x+i, y+44), fill=N)
    for r in (y+9, y+30): piece(im, coupe(x, r, x+35, r+7, 0), 'pierre', 1, 2)

def enseigne(im, x, y):
    d = ImageDraw.Draw(im); piece(im, coupe(x, y, x+47, y+7, 2), 'bois', 1, 2)
    for i in (9, 36): d.rectangle((x+i, y+7, x+i+2, y+13), fill=N)
    piece(im, coupe(x+3, y+13, x+44, y+46, 6), 'bois', 2, 4); piece(im, coupe(x+13, y+21, x+29, y+39, 2), 'or', 2, 3)
    piece(im, coupe(x+28, y+25, x+35, y+35, 2), 'or', 0, 2); piece(im, coupe(x+11, y+18, x+31, y+25, 3), 'blanc', 2, 2)

def planche():
    m = maison(); im = Image.new('RGBA', (512, 304)); im.alpha_composite(m, (0, 8))
    fenetre(im, 306, 20); porte(im, 382, 20); cheminee(im, 466, 14); tonneau(im, 304, 92); enseigne(im, 304, 160)
    toit(im, 366, 154, 498, 220, 14); piece(im, coupe(304, 236, 400, 249, 0), 'bois', 2, 4); piece(im, coupe(412, 236, 498, 262, 4), 'pierre', 2, 4)
    return im

if __name__ == '__main__':
    os.makedirs(ICI, exist_ok=True); planche().save(os.path.join(ICI, 'planche-1.png'))
