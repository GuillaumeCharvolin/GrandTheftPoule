"""Les petites pièces communes aux murailles : la toile, le toit en cône, la bannière, l'ombre au sol. (Le mur beige d'origine a été refusé le 27/12 : la muraille est dans `fort.py`.)"""
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]      # archivé : lit les scripts du dossier d'au-dessus
import sys; sys.dont_write_bytecode = True
import os, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from arbres import gam
N = (0, 0, 0, 255)
P = gam('2c2430 4b404c 6e6166 948679 bcae92 e4d8b6')      # la pierre des plaines : l'ombre tire vers le violet, le jour vers le crème
OR = gam('5a3408 9c5c10 d09024 f0c048 fff0a0'); VERT = gam('0c2c18 14542c 1f7a3c 3aa454'); FER = gam('14161e 2c3240 4c566c 8490a8 c4ccd8'); TROU = gam('0c0a10')[0]
class Toile:
    def __init__(s, w, h): s.im = Image.new('RGBA', (w, h)); s.px = s.im.load(); s.w, s.h = w, h
    def p(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.px[x, y] = c
    def r(s, x0, y0, x1, y1, c):      # bornes comprises
        for y in range(y0, y1+1):
            for x in range(x0, x1+1): s.p(x, y, c)
HAUT_FACE = 58      # la face, des merlons au sol
def toit(t, cx, y, r, h, tons=OR):
    """un toit pointu : quatre pans de lumière qui tournent, des rangs de tuiles marqués par un feston d'ombre ; rien d'autre"""
    larg_ = lambda u: r*(u**.86*.94+.06*u)
    for x in range(cx-r-2, cx+r+3):
        for yy in range(y, y+h+6):
            j = float(yy-y)
            for _ in range(4): u = min(1, max(0, j/(h-1))); l = max(1, larg_(u)); d = (x-cx)/l; j = yy-y-5*u*math.sqrt(max(0, 1-min(1, abs(d))**2))
            if j < 0 or j > h-1 or abs(d) > 1: continue
            k = int(j+4); rang = k//13; bas = k % 13; larg = max(5, 6+rang*1.7); feston = abs(((x-cx)/larg+rang*.5) % 1-.5)*4; v = 1 if d < -.52 else 2 if d < .02 else 3 if d < .62 else 2
            if bas >= 12-feston*1.2 and j < h-3: v -= 1
            elif bas < 2 and v == 3 and d < .45: v = 4
            t.p(x, yy, tons[max(0, v)])
    for x in range(t.w):      # le trait autour, une seule fois
        col = [q for q in range(y-2, y+h+8) if t.px[x, q][3] and t.px[x, q] in tons]
        if col: t.p(x, min(col)-1, N) if t.px[x, min(col)-1][3] == 0 else 0; t.p(x, max(col)+1, N)
    for q in range(y-2, y+h+6):
        row = [x for x in range(t.w) if t.px[x, q] in tons]
        if row: t.px[min(row)-1, q][3] == 0 and t.p(min(row)-1, q, N); t.px[max(row)+1, q][3] == 0 and t.p(max(row)+1, q, N)
    t.r(cx-2, y-7, cx+2, y+1, N); t.r(cx-1, y-6, cx+1, y, OR[3]); t.r(cx+1, y-6, cx+1, y-4, OR[4]); t.r(cx-1, y-2, cx-1, y, OR[1])
def banniere(t, x, y, w=15, h=44):
    """le drap du royaume, sa bande d'or, la tête du renard ; le pli prend la lumière"""
    t.r(x-3, y-3, x+w+2, y+1, N); t.r(x-2, y-2, x+w+1, y, OR[3]); t.r(x-2, y, x+w+1, y, OR[1])
    for j in range(h):
        for i in range(-1, w+1):
            pointe = j > h-8 and abs(i-(w-1)/2) < (j-h+8)*.9; hors = i in (-1, w)
            if pointe and not (j <= h-8): continue
            t.p(x+i, y+2+j, N if hors else OR[2 if i < 2 else 3] if i in (1, w-2) else VERT[1 if i < 4 else 2 if i < 9 else 3 if i < 12 else 2])
    for i in range(w):
        q = max([j for j in range(h+4) if 0 <= y+j < t.h and t.px[x+i, y+j] in VERT+OR] or [0]); t.p(x+i, y+q+1, N)
    F = ('o.......o', 'oo.....oo', 'ooo...ooo', 'ooooooooo', 'ocoooooco', 'okcoooocko'[:9], '.occkcco.', '..ockco..', '...ooo...')
    for j, l in enumerate(F):
        for i, c in enumerate(l): c != '.' and t.p(x+(w-9)//2+i, y+12+j, {'o': OR[3] if i > 3 else OR[2], 'c': OR[4], 'k': N}[c])
def ombre(I, pts, f=.62):      # pts : une forme, ou plusieurs (une seule ombre, même là où elles se recouvrent)
    """l'ombre au sol : un seul ton, un bord net"""
    from PIL import ImageDraw
    m = Image.new('L', I.size); [ImageDraw.Draw(m).polygon([tuple(map(round, p)) for p in q], fill=255) for q in (pts if isinstance(pts[0], list) else [pts])]; I.paste(Image.eval(I.convert('RGB'), lambda v: int(v*f)).convert('RGBA'), (0, 0), m)
def drap(I, x, y): t = Toile(24, 56); banniere(t, 4, 4, h=42); I.alpha_composite(t.im, (x-11, y))
