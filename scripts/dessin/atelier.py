"""L'atelier de l'outilleur, modèle des autres : un comptoir derrière la porte, un établi par outilleur, ses matières. On y entre par la façade, c'est un autre endroit : la pièce peut être grande. Aucun stock montré.
Il fabrique toujours le même objet, l'outil à tout faire (`outils.py`, 'outil' : hache, pic et pointe), en bois, en pierre ou en fer ; c'est dans la main qu'il prend la forme du métier (l'épée du garde).
Le geste : le manche dans l'étau, la tête posée dessus ; des petits coups de marteau qui l'enfoncent à peine, un grand élan, boum : elle descend d'un coup, la pointe du manche en sort, l'outil saute dans sa main, il le montre et le range (comme la cueillette).
Rien n'est dessiné pour les gens : des images du corps qui existent, et le marteau de `outils.py`.
`python3 scripts/dessin/atelier.py` → art/patrons/outilleur.gif ; `… atelier.py cycle` → outilleur.png et outil.png (l'icône de l'inventaire)"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import arbres as A, bucheron as B, outils as O
from arbres import N, gam
hx = lambda s: gam(s)[0]
# ─── les matières : ombre, base, lumière (la lumière vient d'en haut à droite) ───
BOIS = gam('5c3618 8e5a2a b87a3c d89a54'); FONCE = gam('2c1a10 47291a 63402a 805638'); PLANCHER = gam('54463a 665648 73624f 7f6d58'); CREPI = gam('8c7452 b09468 c4a878 d4ba8c')
PIERRE = gam('443c36 645a50 8c8074 b4a898'); FER = gam('4c6080 8098b4 c4d4e4 ffffff'); OR = gam('b06a00 ffa800 ffe070 fffbe0')
W_, H_ = 400, 277; MUR, HAUT, SOL = 9, 52, 62      # l'intérieur est un autre endroit que la carte (on entre par la façade) : il peut être grand ; l'épaisseur des murs, la hauteur du mur du fond, où commence le plancher
def rect(d, x0, y0, x1, y1, c): d.rectangle((x0, y0, x1, y1), fill=c)
def bloc(d, x0, x1, y, p, h, T, dessus=None):
    """un meuble : (x0, x1) sa largeur, y son pied devant, p sa profondeur, h sa hauteur ; le dessus clair, la face sombre"""
    D_ = dessus or T; rect(d, x0, y-h-p, x1, y, N); rect(d, x0+1, y-h-p+1, x1-1, y-h-1, D_[2]); rect(d, x0+1, y-h-p+1, x1-1, y-h-p+1, D_[3]); rect(d, x1-1, y-h-p+1, x1-1, y-h-1, D_[3]); rect(d, x0+1, y-h-1, x1-2, y-h-1, D_[1]); rect(d, x0+1, y-h+1, x1-1, y-1, T[1]); rect(d, x0+1, y-h+1, x1-1, y-h+1, T[2]); rect(d, x0+1, y-2, x1-1, y-1, T[0])
def ombre(im, x0, x1, y, h=3): o = Image.new('RGBA', im.size); ImageDraw.Draw(o).rectangle((x0, y, x1, y+h), fill=(0, 0, 0, 80)); im.alpha_composite(o)

# ─── la pièce, vide : elle sert à tous les ateliers ───
PORTE = (178, 222)
def plancher(d, x0, y0, x1, y1, g=3):
    r = random.Random(g)
    for y in range(y0, y1+1, 9):
        x = x0-r.randint(0, 40)
        while x < x1:
            l = r.randint(44, 78); c = r.choice((1, 2, 2)); a, b = max(x0, x), min(x1, x+l-1)
            if b >= a: rect(d, a, y, b, min(y1, y+8), PLANCHER[c]); rect(d, a, y, b, y, PLANCHER[c+1]); rect(d, a, min(y1, y+8), b, min(y1, y+8), PLANCHER[0]); rect(d, b, y, b, min(y1, y+8), PLANCHER[0])
            x += l
def fenetre(d, x, y, w=25, h=27):
    V = gam('6aa8c8 a4d4e4 dcf4f8'); rect(d, x, y, x+w, y+h, N); rect(d, x+1, y+1, x+w-1, y+h-1, FONCE[2]); rect(d, x+1, y+1, x+w-1, y+1, FONCE[3]); rect(d, x+3, y+3, x+w-3, y+h-3, N); m, n = x+w//2, y+h//2
    for a, b in ((x+4, m-1), (m+2, x+w-4)):
        for c, e in ((y+4, n-1), (n+2, y+h-4)): rect(d, a, c, b, e, V[1]); d.line((b-3, c, b, c+3), fill=V[2]); rect(d, a, e, b, e, V[0])
    rect(d, x-2, y+h-1, x+w+2, y+h+3, N); rect(d, x-1, y+h, x+w+1, y+h+2, FONCE[2]); rect(d, x-1, y+h, x+w+1, y+h, FONCE[3])
def poutre(d, a, b, c, e): rect(d, a, b, c, e, N); rect(d, a+1, b+1, c-1, e-1, FONCE[2]); rect(d, a+1, b+1, c-1, b+2, FONCE[3]); rect(d, a+1, e-2, c-1, e-1, FONCE[1])
@functools.lru_cache(None)
def salle(fenetres=(32, 104, 271, 343), poteaux=(10, 76, 148, 247, 319, 385)):
    im = Image.new('RGBA', (W_, H_), N); d = ImageDraw.Draw(im); bas = H_-1
    rect(d, 0, 0, W_, bas, N); plancher(d, MUR+1, SOL, W_-MUR-2, bas-MUR)
    o = Image.new('RGBA', im.size); q = ImageDraw.Draw(o)      # le soleil des fenêtres, sur le plancher : il vient d'en haut à droite
    for x in fenetres: [rect(q, max(MUR+1, x+3-k//2), SOL+4+k, x+22-k//2, SOL+4+k, (255, 226, 160, 44)) for k in range(30) if k not in (14, 15)]
    im.alpha_composite(o); d = ImageDraw.Draw(im)
    rect(d, MUR+1, MUR+1, W_-MUR-2, SOL-1, CREPI[2]); rect(d, MUR+1, MUR+1, W_-MUR-2, MUR+5, CREPI[1]); rect(d, MUR+1, SOL-7, W_-MUR-2, SOL-1, N); rect(d, MUR+1, SOL-6, W_-MUR-2, SOL-2, FONCE[2]); rect(d, MUR+1, SOL-6, W_-MUR-2, SOL-6, FONCE[3])
    for x in poteaux: rect(d, x-1, MUR+1, x+5, SOL-1, N); rect(d, x, MUR+1, x+4, SOL-2, FONCE[2]); rect(d, x+4, MUR+1, x+4, SOL-2, FONCE[3]); rect(d, x, MUR+1, x, SOL-2, FONCE[1])
    for x in fenetres: fenetre(d, x, 19)
    ombre(im, MUR+1, W_-MUR-2, SOL, 3); d = ImageDraw.Draw(im)
    for a in ((0, 0, W_-1, MUR), (0, 0, MUR, bas), (W_-MUR-1, 0, W_-1, bas), (0, bas-MUR, PORTE[0], bas), (PORTE[1], bas-MUR, W_-1, bas)): poutre(d, *a)
    rect(d, MUR, MUR, W_-MUR-1, MUR, N); rect(d, PORTE[0]+1, bas-MUR, PORTE[1]-1, bas, PIERRE[1]); rect(d, PORTE[0]+1, bas-MUR, PORTE[1]-1, bas-MUR+1, PIERRE[2]); 
    for x in (PORTE[0]+15, PORTE[0]+30): rect(d, x, bas-MUR, x, bas, PIERRE[0])
    return im
# ─── les meubles ───
def buches(im, x, y):
    """le bois : des bûches empilées, on voit les bouts"""
    d = ImageDraw.Draw(im); ombre(im, x-18, x+19, y+1)
    for i, j in ((-12, 0), (0, 0), (12, 0), (-6, -9), (6, -9), (0, -18)):
        a, b = x+i, y+j-5; d.ellipse((a-6, b-6, a+6, b+6), fill=N); d.ellipse((a-5, b-5, a+5, b+5), fill=FONCE[1]); d.ellipse((a-4, b-4, a+4, b+4), fill=BOIS[2]); d.arc((a-4, b-4, a+4, b+4), 250, 60, fill=BOIS[3]); d.ellipse((a-2, b-2, a+2, b+2), outline=BOIS[1])
def une_pierre(d, a, b): d.polygon([(a-6, b+3), (a-5, b-3), (a-1, b-6), (a+4, b-5), (a+6, b), (a+5, b+4), (a-4, b+5)], fill=PIERRE[1], outline=N); d.polygon([(a-1, b-4), (a+3, b-4), (a+4, b), (a, b+1)], fill=PIERRE[2]); d.line((a+1, b-4, a+3, b-4), fill=PIERRE[3])
def un_lingot(d, a, b): rect(d, a-6, b-4, a+5, b+3, N); rect(d, a-5, b-3, a+4, b-1, FER[2]); rect(d, a-5, b-3, a+4, b-3, FER[3]); rect(d, a-5, b, a+4, b+2, FER[1])
def caisse(im, x, y, quoi):
    """une caisse ouverte : des pierres ou des lingots"""
    d = ImageDraw.Draw(im); ombre(im, x-12, x+13, y+1); rect(d, x-13, y-24, x+13, y, N); rect(d, x-12, y-23, x+12, y-10, FONCE[0])
    for i, j in (((-6, -17), (6, -18), (0, -13)) if quoi == 'pierre' else ((-5, -18), (6, -17), (-4, -13), (6, -12))): (une_pierre if quoi == 'pierre' else un_lingot)(d, x+i, y+j)
    rect(d, x-13, y-10, x+13, y, N)
    for j, c in ((-9, 2), (-5, 1)): rect(d, x-12, y+j, x+12, y+j+3, BOIS[c]); rect(d, x-12, y+j, x+12, y+j, BOIS[c+1]); rect(d, x-12, y+j+3, x+12, y+j+3, BOIS[0])
    for i in (-12, 10): rect(d, x+i, y-9, x+i+2, y-1, BOIS[1])
def coffre(im, x, y, ouvert=0):
    """le coffre de la boutique, derrière le comptoir : ouvert, on ne voit que du noir (on ne compte rien)"""
    d = ImageDraw.Draw(im); ombre(im, x-14, x+16, y+1); rect(d, x-15, y-11, x+15, y, N); rect(d, x-14, y-10, x+14, y-1, BOIS[1]); rect(d, x-14, y-10, x+14, y-10, BOIS[2]); rect(d, x-14, y-2, x+14, y-1, BOIS[0])
    if ouvert: rect(d, x-15, y-20, x+15, y-10, N); rect(d, x-13, y-18, x+13, y-11, FONCE[0]); rect(d, x-15, y-26, x+15, y-19, N); rect(d, x-14, y-25, x+14, y-20, BOIS[1]); rect(d, x-14, y-25, x+14, y-25, BOIS[2])
    else: rect(d, x-15, y-20, x+15, y-10, N); rect(d, x-14, y-19, x+14, y-11, BOIS[2]); rect(d, x-14, y-19, x+14, y-18, BOIS[3]); rect(d, x-14, y-11, x+14, y-11, BOIS[1])
    for i in (-11, 9):
        for a, b in (((-9, -1), (-25, -20)) if ouvert else ((-9, -1), (-19, -11))): rect(d, x+i, y+a, x+i+2, y+b, FER[0]); rect(d, x+i+2, y+a, x+i+2, y+b, FER[1])
    rect(d, x-2, y-11, x+2, y-6, N); rect(d, x-1, y-10, x+1, y-7, OR[1]); d.line((x-1, y-10, x+1, y-10), fill=OR[2])
FLAMMES = (((-9, 0), (-8, -7), (-5, -4), (-3, -13), (1, -7), (4, -16), (7, -6), (9, -9), (10, 0)), ((-9, 0), (-9, -5), (-6, -9), (-3, -5), (0, -15), (3, -8), (6, -12), (8, -5), (10, 0)),
           ((-9, 0), (-8, -10), (-5, -6), (-1, -16), (2, -8), (5, -11), (7, -5), (9, -7), (10, 0)), ((-9, 0), (-9, -6), (-6, -5), (-4, -11), (0, -8), (3, -14), (6, -7), (9, -10), (10, 0)))
def forge(im, x, y, t=0):
    """le foyer, contre le mur : la pierre taillée, l'arche noire, le feu en trois aplats ; quatre flammes, une toutes les trois images"""
    d = ImageDraw.Draw(im); o = Image.new('RGBA', im.size); q = ImageDraw.Draw(o); l = (0, 2, 1, 2)[t//3 % 4]
    for k in range(5): rect(q, x-22-k*2-l, y+1+k*4, x+22+k*2+l, y+4+k*4, (255, 150, 40, 60-k*11))
    im.alpha_composite(o); ombre(im, x-27, x+29, y+1); d = ImageDraw.Draw(im); rect(d, x-19, MUR, x+19, y-44, N); rect(d, x-18, MUR+1, x+18, y-45, PIERRE[1]); rect(d, x+16, MUR+1, x+18, y-45, PIERRE[2])      # la hotte, jusqu'au plafond
    for r_, h in enumerate(range(MUR+1, y-44, 8)): rect(d, x-18, h+7, x+18, h+7, PIERRE[0]); [rect(d, x+a, h, x+a, h+6, PIERRE[0]) for a in ((-6, 9) if r_ % 2 else (-11, 3))]
    rect(d, x-28, y-45, x+28, y, N)
    for r_, h in enumerate(range(y-37, y-1, 9)):
        L = (-27, -14, 2, 15, 28) if r_ % 2 else (-27, -20, -6, 8, 21, 28)
        for a, b in zip(L, L[1:]): rect(d, x+a, h, x+b-2, min(y-1, h+7), PIERRE[1]); rect(d, x+a, h, x+b-2, h, PIERRE[2]); rect(d, x+b-2, h, x+b-2, min(y-2, h+6), PIERRE[2]); rect(d, x+a, min(y-1, h+7), x+b-3, min(y-1, h+7), PIERRE[0])
    rect(d, x-31, y-46, x+31, y-38, N); rect(d, x-30, y-45, x+30, y-39, PIERRE[2]); rect(d, x-30, y-45, x+30, y-45, PIERRE[3]); rect(d, x-30, y-40, x+30, y-39, PIERRE[1])
    d.polygon([(x-15, y), (x-15, y-20), (x-9, y-28), (x+9, y-28), (x+15, y-20), (x+15, y)], fill=N); rect(d, x-13, y-4, x+13, y-1, gam('8e1410')[0]); [rect(d, x+a, y-5+(a % 2), x+a+2, y-2, gam('d42a1c ff7a20')[a % 3 == 0]) for a in range(-12, 11, 4)]
    F = FLAMMES[t//3 % 4]
    for c, k, b in (('d02c20', 1.15, 3), ('ff9010', .85, 3), ('ffe070', .5, 3)): d.polygon([(x+a*k, y-b+e*k) for a, e in F], fill=hx(c))
def comptoir(im, x0, x1, y, p=12, h=12): ombre(im, x0, x1+2, y+1); d = ImageDraw.Draw(im); bloc(d, x0, x1, y, p, h, FONCE, BOIS); [d.line((x, y-h+2, x, y-3), fill=FONCE[0]) for x in range(x0+12, x1-4, 12)]
def etabli(im, x, y, s, palier, l=62, p=17, h=10):
    """x : l'étau ; l'établi part de l'autre côté de l'outilleur ; dessus, la matière du moment"""
    x0, x1 = (x+4, x+4+l) if s > 0 else (x-4-l, x-4); y -= 1; ombre(im, x0-2, x1+2, y+1); d = ImageDraw.Draw(im); bloc(d, x0, x1, y, p, h, FONCE, BOIS); rect(d, x0+8, y-h+5, x1-8, y, N); rect(d, x0+9, y-h+6, x1-9, y, FONCE[0])
    for j in (6, 11): d.line((x0+2, y-h-p+j, x1-3, y-h-p+j), fill=BOIS[1])
    a, b = x+s*44, y-h-9
    if palier == 1: rect(d, a-11, b-4, a+8, b+4, N); rect(d, a-10, b-3, a+8, b+3, FONCE[2]); rect(d, a-10, b-3, a+8, b-2, FONCE[3]); d.ellipse((a+4, b-4, a+12, b+4), fill=N); d.ellipse((a+5, b-3, a+11, b+3), fill=BOIS[3]); d.point((a+8, b), fill=BOIS[1])
    else: (une_pierre if palier == 2 else un_lingot)(d, a, b)
def machoire(im, x, y, s):
    """le mors de l'étau, devant le manche, et sa vis"""
    d = ImageDraw.Draw(im); rect(d, x-6, y-11, x+6, y-3, N); rect(d, x-5, y-10, x+5, y-4, BOIS[1]); rect(d, x-5, y-10, x+5, y-9, BOIS[2]); rect(d, x-5, y-4, x+5, y-4, BOIS[0]); rect(d, x-1, y-8, x+1, y-6, N); d.point((x, y-7), fill=FER[2]); a = x-s*10; rect(d, min(a, x-s*6), y-8, max(a, x-s*6), y-6, N); d.line((a+s, y-7, x-s*6, y-7), fill=FER[1])
def copeau(im, x, y, k):
    px = im.load(); T = gam('a87840 d8a868 f0cc90'); [px.__setitem__((x+i, y+j), T[c]) for i, j, c in (((0, 0, 1), (1, -1, 2), (2, 0, 1), (2, 1, 0)), ((0, 0, 0), (1, 0, 1), (2, -1, 2)), ((0, 0, 2), (0, 1, 1), (1, 1, 0)))[k % 3]]

# ─── l'outil dans l'étau ───
PIED, HAUTEUR = 10, 19      # de la main au bas du manche ; le dessus de la tête, une fois enfoncée (la pointe en sort : elle est au bout du manche)
dessin = functools.lru_cache(None)(O.dessin)
def colle(im, x, y, o):
    px = im.load()
    for (i, j), c in o.items():
        if 0 <= x+i < im.width and 0 <= y+j < im.height: px[x+i, y+j] = c
def outil(im, x, y, nom, palier, s, angle=0): colle(im, round(x)-1, round(y)-1, dessin(nom, palier, s, angle))
def dans_l_etau(im, x, y, s, palier, e, tremble=0):
    """e : de combien la tête dépasse encore ; None : le manche seul"""
    m = y-1-PIED; x += tremble
    if e == 0: outil(im, x, m, 'outil', palier, s)
    else: outil(im, x, m, 'outil manche', palier, s); e is not None and outil(im, x, m-e, 'outil tête', palier, s)
# ─── le geste ───
PAS = 25; e0 = 6      # de l'outilleur à l'étau ; ce que la tête dépasse au début
# (la vue du corps, son pas, son avancée ; le marteau : x, hauteur au-dessus de là où il tape (None : il pend), angle ; l'autre main : x, hauteur)
POSES = {'repos': ('E', None, 0, (8, None, 22.5), (-1, 11)), 'pose': ('E', 4, 2, (6, None, 22.5), (18, 16)), 'prêt': ('E', None, 0, (12, 3, 22.5), (16, 9)), 'lève': ('E', None, 0, (11, 5, 0), (16, 9)), 'tape': ('E', None, 1, (12, 1, 67.5), (15, 9)), 'rebond': ('E', None, 0, (12, 2, 45), (16, 9)),
         'élan': ('E', 0, -2, (8, 6, -22.5), (16, 9)), 'haut': ('SE', 0, -4, (6, 9, -45), (16, 10)), 'descend': ('E', None, 0, (11, 6, 22.5), (16, 9)), 'boum': ('E', 4, 4, (9, 1, 67.5), (12, 9)), 'recul': ('E', None, 0, (9, 9, 0), (14, 7)), 'attrape': ('SE', 0, -2, (-7, 9, -135), (17, 18)), 'montre': ('SE', None, -3, (-9, 9, -135), (18, 16)), 'range': ('E', None, -1, (8, None, 22.5), (6, 11))}
TOC = ['prêt', 'lève', 'lève', 'tape', 'tape', 'rebond', 'prêt', 'prêt', 'prêt']; FORT = ['prêt', 'prêt', 'élan', 'élan']+['haut']*7+['descend']+['boum']*2+['recul']*9; CHOC = 12
ENFONCE = (6, 6, 5, 5, 4, 4)      # ce que la tête dépasse, coup après coup : on dirait qu'elle n'avance pas
ARRIVE, VOL, MONTRE = 18, 11, 24      # il sort le manche puis la tête ; l'outil saute dans sa main ; il le montre
def lui(im, x, y, s, nom, qui, vise, tient=None, entre=None):
    """tient : l'outil fini dans l'autre main ; entre : ce qu'on dessine entre son corps et ses mains (l'étau)"""
    vue, pas, d, (sx, sz, an), (ax, az) = POSES[nom]; vue = vue if s > 0 else MIROIR[vue]; X = x+s*d; me, ou, id_ = qui; im.alpha_composite(A.ombre(), (X-9, y-2)); P = O.dessin_main(O.main_de(me, ou, 0, id_))
    main = lambda u, z: colle(im, X+s*u-1+(s < 0), y-z-1, P); marteau = lambda: colle(im, X+s*sx-1+(s < 0), y-(11 if sz is None else vise+sz)-1, dessin('marteau', 3, s if an >= 0 else -s, abs(an))); z = 11 if sz is None else vise+sz; dos = nom in ('attrape', 'montre')
    if dos: marteau(); main(sx, z)
    if nom == 'repos': main(ax, az)
    im.alpha_composite(B.corps(me, ou, vue, pas, qui=id_), (X-(16 if s > 0 else 15), y-36))
    if entre: entre()
    if tient: outil(im, X+s*ax, y-az, *tient)
    if nom != 'repos': main(ax, az)
    if not dos: marteau(); main(sx, z)
MIROIR = {'E': 'O', 'SE': 'SO', 'NE': 'NO', 'S': 'S', 'N': 'N'}
def arc(p, q, u, h): return p[0]+(q[0]-p[0])*u, p[1]+(q[1]-p[1])*u-4*h*u*(1-u)
ECLATS = {1: gam('b8622c e4bc74 f8dca4'), 2: gam('645a50 8c8074 d0c4b0'), 3: gam('ffa800 ffe070 ffffff')}
def eclats(im, x, y, sol, t, n, force, g, palier):
    """des copeaux, des éclats de pierre ou des étincelles : ils sautent, retombent, disparaissent"""
    r = random.Random(g); px = im.load()
    for k in range(n):
        u, w, vie = r.uniform(-1.5, 1.5)*force, r.uniform(.9, 2.2)*force, r.randint(8, 15); T = ECLATS[palier]; c = T[k % 3]
        if not 0 <= t < vie: continue
        X, Y = round(x+u*t), round(min(sol, y-w*t+.16*t*t))
        for i, j in ((0, 0), (1, 0), (0, 1))[:3 if k % 2 and t < vie-3 else 1]:
            if 0 <= X+i < im.width and 0 <= Y+j < im.height: px[X+i, Y+j] = c
def eclair(im, x, y, t):
    d = ImageDraw.Draw(im)
    for k in range(8):
        a = math.radians(45*k+22.5); u, v = (4, 9) if t == 0 else (9, 13) if t == 1 else (13, 15); d.line((x+u*math.cos(a), y+u*math.sin(a), x+v*math.cos(a), y+v*math.sin(a)), fill=OR[3] if t < 2 else OR[2])
FORT_ = ARRIVE+len(TOC)*len(ENFONCE); PART = FORT_+CHOC+9; ATTRAPE = PART+VOL; FINI = ATTRAPE+MONTRE      # le grand coup ; l'outil quitte l'étau ; il l'attrape ; il l'a rangé
def etape(im, X, Y, s, qui, palier, t, g=0):
    """un outilleur et son étau (X, Y), à l'instant t de son travail (après la fin : il souffle)"""
    hy = X-s*PAS; choc = FORT_+CHOC; e, pose, tr, tient = None, 'repos', 0, None; m = Y-1-PIED
    if t < ARRIVE: pose = 'pose' if 2 <= t < ARRIVE-1 else 'repos'
    elif t < FORT_: q, i = divmod(t-ARRIVE, len(TOC)); pose = TOC[i]; e = (*ENFONCE, ENFONCE[-1])[q+(i >= 3)]; tr = s if i == 3 else 0
    elif t < PART: pose = FORT[t-FORT_]; e = ENFONCE[-1] if t < choc else 0; tr = (0, s, -s, s, 0)[min(4, t-choc)] if t >= choc else 0
    elif t < ATTRAPE: pose = 'recul' if t < PART+2 else 'attrape'
    elif t < FINI-2: pose = 'montre'; tient = ('outil', palier, s, 0)
    elif t < FINI: pose = 'range'
    def etau():
        main = hy+s*20, Y-16      # d'où partent les morceaux : sa main
        if 3 <= t < 8: x, y = arc(main, (X, m), (t-2)/5, 6); outil(im, x, y, 'outil manche', palier, s)
        elif 8 <= t < 15: dans_l_etau(im, X, Y, s, palier, None)
        elif 15 <= t < ARRIVE: dans_l_etau(im, X, Y, s, palier, e0)
        elif e is not None: dans_l_etau(im, X, Y, s, palier, e, tr)
        if 10 <= t < 15: x, y = arc(main, (X, m-e0), (t-9)/5, 8); outil(im, x, y, 'outil tête', palier, s)
        machoire(im, X, Y, s)
    lui(im, hy, Y, s, pose, qui, HAUTEUR+(e or 0), tient, etau)
    for q in range(len(ENFONCE)): eclats(im, X, Y-HAUTEUR-4, Y+4, t-(ARRIVE+len(TOC)*q+3), 3, .7, q+g*9, palier)
    eclats(im, X, Y-HAUTEUR+4, Y+6, t-choc, 16, 1.25, 40+g, palier)
    if 0 <= t-choc < 3: eclair(im, X, Y-HAUTEUR, t-choc)
    if PART <= t < ATTRAPE: u = (t-PART+1)/VOL; x, y = arc((X, m), (hy+s*15, Y-18), u, 24); outil(im, x, y, 'outil', palier, s, round(-360*u/45)*45 % 360)
    if 0 <= t-ATTRAPE < 4: brille(im, hy+s*15, Y-16-13, t-ATTRAPE)
def brille(im, x, y, t):
    """un petit éclat blanc sur l'outil neuf"""
    px = im.load(); l = (1, 3, 2, 1)[t]; [px.__setitem__((x+i, y+j), FER[3]) for k in range(-l, l+1) for i, j in ((k, 0), (0, k))]
def piece_d_or(im, x, y):
    for j, l in enumerate(('.###.', '#baa#', '#cba#', '#ccb#', '.###.')):
        for i, q in enumerate(l): q != '.' and im.putpixel((round(x)+i-2, round(y)+j-2), {'#': N, 'a': OR[2], 'b': OR[1], 'c': OR[0]}[q])

# ─── la vente : le client entre, l'outil sort du coffre, les pièces et l'outil se croisent au-dessus du comptoir ───
CX, CY, VX, VY = 200, 238, 200, 209; COMPTOIR = (162, 238, 224); COFFRE = (140, 212); IMAGE_MARCHE = 2      # le client, le vendeur, le comptoir, le coffre
def tenu(im, x, y, qui, objet, dir, palier=3, pas=None, niv=0):
    me, ou, id_ = qui; y-2 < im.height and im.alpha_composite(A.ombre(), (x-9, y-2)); o = O.tient(me, ou, objet, dir, palier, niv, 0, pas or 0, None if pas is None else 'V1', id_); a, b = x-16-O.DX, y-36-O.DY; b < im.height and im.alpha_composite(o.crop((0, 0, o.width, min(o.height, im.height-b))), (a, b))
def vente(t, vendeur, client, forme, palier, niv=0):
    """ce qui se dessine à l'instant t : [(profondeur, dessin)] ; forme : ce que l'outil devient dans la main du client. Rien ne passe devant un visage : l'outil se pose sur le comptoir, à côté du vendeur"""
    L = []; ENTRE, PREND, TOURNE, SORT = 28, 82, 92, 104; bas = H_+20; dx, dy = CX+9, CY-11; px, py = CX-12, CY-10; gx, gy = VX-24, COMPTOIR[2]-14      # la main qui paie, celle qui prend, la place sur le comptoir
    if t < ENTRE: y = round(bas+(CY-bas)*(t+1)/ENTRE); L.append((y, lambda im: tenu(im, CX, y, client, None, 'N', 3, t//IMAGE_MARCHE % 8, niv)))
    elif t < TOURNE: L.append((CY, lambda im: tenu(im, CX, CY, client, None, 'N', palier, None, niv)))
    elif t < SORT: L.append((CY, lambda im: tenu(im, CX, CY, client, forme, 'O' if t < TOURNE+2 else 'SO' if t < TOURNE+4 else 'S', palier, None, niv)))
    elif t < SORT+30: y = round(CY+(bas+12-CY)*(t-SORT+1)/30); L.append((y, lambda im: tenu(im, CX, y, client, forme, 'S', palier, (t-SORT)//IMAGE_MARCHE % 8, niv)))
    L.append((VY, lambda im: tenu(im, VX, VY, vendeur, None, 'SO' if 36 <= t < 50 else 'S')))
    L.append((COFFRE[1], lambda im: coffre(im, *COFFRE, 36 <= t < 46)))
    if 39 <= t < 49: u = (t-38)/10; L.append((999, lambda im: outil(im, *arc((COFFRE[0], COFFRE[1]-16), (gx, gy), u, 14), 'outil', palier, -1, round(-360*u/45)*45 % 360)))
    elif 49 <= t < PREND-8: L.append((COMPTOIR[2]+1, lambda im: outil(im, gx, gy, 'outil', palier, -1, 0)))
    elif PREND-8 <= t < PREND: k = t-PREND+8; x, y = arc((gx, gy), (px-5, py), (k+1)/8, 5); L.append((999, lambda im, x=x, y=y: outil(im, x, y, 'outil', palier, -1)))
    elif PREND <= t < TOURNE: L.append((999, lambda im: outil(im, px, py, forme, palier, -1, 0)))
    if 0 <= t-PREND < 4: L.append((1000, lambda im: brille(im, px, py-16, t-PREND)))
    for k in range(3):
        if 0 <= t-56-k*4 < 9: u = (t-55-k*4)/9; L.append((998, lambda im, u=u: piece_d_or(im, *arc((dx, dy-2), (VX+9, VY-12), u, 7))))
    return L

# ─── la scène ───
OUTILLEURS = (((88, 132), 1, ('outilleur', 'plaines', 'clemence_hautepierre'), 2, 0), ((312, 132), -1, ('outilleur', 'plaines', 'ivon_tenaille'), 3, 104), ((312, 214), -1, ('outilleur', 'plaines', 'lison_copeau'), 1, 52))
VENDEUR, CLIENT = ('outilleur', 'plaines', 'anselme_copeau'), ('garde', 'plaines', 'hugo_ferrand'); L_ = 156
@functools.lru_cache(None)
def fond():
    im = salle().copy(); r = random.Random(8)
    for (x, y), s, _, p, _ in OUTILLEURS: [copeau(im, round(x+r.gauss(0, 17)), y+r.randint(-4, 18), k) for k in range(9 if p == 1 else 5)]
    return im
def image(t):
    im = fond().copy(); forge(im, 200, 76, t); Q = [(224, lambda im: comptoir(im, *COMPTOIR)), (252, lambda im: buches(im, 36, 252)), (252, lambda im: caisse(im, 76, 252, 'pierre')), (252, lambda im: caisse(im, 108, 252, 'fer'))]
    for g, ((x, y), s, qui, p, dec) in enumerate(OUTILLEURS): Q += [(y-2, lambda im, x=x, y=y, s=s, p=p: etabli(im, x, y, s, p)), (y, lambda im, x=x, y=y, s=s, qui=qui, p=p, dec=dec, g=g: etape(im, x, y, s, qui, p, (t+dec) % L_, g))]
    for _, f in sorted(Q+vente(t, VENDEUR, CLIENT, 'épée', 3), key=lambda q: q[0]): f(im)
    return im
def cycle():
    """le geste, du manche à l'outil neuf, pour les trois matières"""
    K = 3; l, h = 100, 84; q = ARRIVE+len(TOC); C = (('le manche', 7), ('la tête', 13), ('des petits coups', q+3), ("il prend son élan", FORT_+7), ('boum', FORT_+CHOC), ("l'outil saute", PART+6), ("l'outil neuf", ATTRAPE+5)); im = Image.new('RGBA', (l*len(C), h*3), PLANCHER[2]); T = []
    for n, k in enumerate((2, 0, 1)):
        (x, y), s, qui, p, _ = OUTILLEURS[k]
        for j, (mot, t) in enumerate(C):
            o = Image.new('RGBA', (W_, H_+40), PLANCHER[2]); etabli(o, x, y-2, s, p); etape(o, x, y, s, qui, p, t, k); a = x-44 if s > 0 else x-56; im.alpha_composite(o.crop((a, y-68, a+l, y-68+h)), (j*l, n*h)); n or T.append((j*l+l//2, 2, mot, 24))
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(A.D, 'outilleur.png'))
def icones():
    """l'outil dans sa case de l'inventaire, et ce qu'il devient en main"""
    K = 4; FORMES = ('hache', 'pioche', 'bêche', 'faux', 'serpe', 'canne', 'houlette', 'marteau', 'pelle', 'aiguille', 'épée'); l, h = 27, 42; g = 104; im = Image.new('RGBA', (g+l*len(FORMES)+8, h*4+16), PLANCHER[1]); d = ImageDraw.Draw(im); T = [(76, 3, 'dans le sac', 26), (g+l*len(FORMES)//2, 3, 'en main', 26)]
    for n, mot in enumerate(('vieux', 'bois', 'pierre', 'fer')):
        y = 16+n*h; T.append((26, y+14, mot, 30)); rect(d, 58, y, 94, y+36, N); rect(d, 59, y+1, 93, y+35, FONCE[3]); rect(d, 61, y+3, 93, y+35, FONCE[1]); rect(d, 61, y+3, 91, y+33, FONCE[2]); outil(im, 77, y+21, 'outil', n, 1)
        for k, f in enumerate(FORMES): D_ = dessin(f, n, 1, 0); Y = [q[1] for q in D_]; colle(im, g+k*l+11-(f in ('hache', 'faux', 'serpe', 'aiguille'))*2, y+18-(min(Y)+max(Y))//2, D_)
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(os.path.join(A.D, 'outil.png'))
if __name__ == '__main__' and 'geste' in sys.argv:
    T = [int(q) for q in sys.argv[4].split(',')]; k = int(sys.argv[3]); (x, y), s, *_, dec = OUTILLEURS[k]; w, h = 100, 92; W = Image.new('RGBA', (w*5, h*((len(T)+4)//5)))
    for j, t in enumerate(T): a = x-42 if s > 0 else x-58; W.alpha_composite(image((t-dec) % L_).crop((a, y-78, a+w, y-78+h)), (j % 5*w, j//5*h))
    W.resize((W.width*3, W.height*3), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__' and 'vue' in sys.argv: image(int(sys.argv[3])).resize((W_*3, H_*3), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__' and 'cycle' in sys.argv: cycle(); icones()
elif __name__ == '__main__' and 'vente' in sys.argv:
    T = [int(q) for q in sys.argv[3].split(',')]; w, h = 130, 130; W = Image.new('RGBA', (w*5, h*((len(T)+4)//5))); [W.alpha_composite(image(t).crop((120, H_-h, 120+w, H_)), (j % 5*w, j//5*h)) for j, t in enumerate(T)]; W.resize((W.width*2, W.height*2), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__': O.gif('outilleur.gif', [image(t).resize((W_*2, H_*2), 0) for t in range(L_)], 50, 18)
