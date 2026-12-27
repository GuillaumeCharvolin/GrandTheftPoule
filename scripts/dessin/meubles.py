"""Le mobilier des ateliers et des maisons, en volume (`volumes.py`) : chaque fonction rend les formes d'un meuble, son pied devant en (x, y). `python3 meubles.py` → art/patrons/meubles.png"""
import sys; sys.dont_write_bytecode = True
import itertools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import rochers as R_
from volumes import *
ACAJOU = gam('260e08 4a1e10 78381c a85c2e d49454'); FORGE = gam('141822 2a3242 48566a 7488a0 b4c6d6'); BRAISE = gam('5a0e08 a81c0c e84a10 ff9a20 ffe880'); LIVRE = gam('3a0c10 6a161c 9c2a2a c44a40 e88a70'); PAPIER = gam('8a7450 b8a078 dcc8a0 f0e2c0 fffaf0'); TERRE = gam('4a2010 7c3a1e ac5c34 cc8052 e8ac80')
_n = itertools.count(100)
def groupe(): return next(_n)
def clous(L, *P, m=OR): L[0].setdefault('clous', []).extend((x, y, z, m) for x, y, z in P); return L
def coffre(x, y, ouvert=0, g=None):
    """le coffre : un couvercle bombé de planches sombres, deux cerclages et des coins ferrés, rivetés, une bande de fer à la jointure, une serrure dorée, une poignée de chaque côté ; ouvert : le couvercle relevé derrière, le fond sombre"""
    g = g or groupe(); c = y-10; r = 9; L = [pave(x-18, x+18, c-9, c+9, 2, 13, ACAJOU, lame=5, g=g), rondin(x-18, x+18, c, 13, 8, ACAJOU, g=g, ry=9, bas=13, lame=4)]
    for a, b in ((-19, -15), (-9, -6), (6, 9), (15, 19)): L += [pave(x+a, x+b, c-9, c+9.8, 1, 13, FORGE, 'uni', g=g, dt=1), rondin(x+a, x+b, c, 13, 8.8, FORGE, 'uni', g=g, ry=9.8, bas=13)]
    L += [pave(x-19, x+19, c+8, c+10, 11, 12.6, FORGE, 'uni', g=g), pave(x-19, x+19, c+8, c+10.4, 13.4, 15, FORGE, 'uni', g=g, dt=2), pave(x-19, x+19, c-9, c+9.8, 0, 2, FORGE, 'uni', g=g)]
    if ouvert:      # la caisse creuse, le couvercle debout derrière
        L = [pave(x-18, x+18, c-9, c+9, 2, 5, ACAJOU, g=g, dt=-3), pave(x-18, x-15.6, c-9, c+9, 2, 13, ACAJOU, g=g), pave(x+15.6, x+18, c-9, c+9, 2, 13, ACAJOU, g=g), pave(x-18, x+18, c-9, c-7, 2, 13, ACAJOU, lame=5, g=g, dt=-1), pave(x-18, x+18, c+7, c+9, 2, 13, ACAJOU, lame=5, g=g)]
        L += [pave(x+a, x+b, c+7, c+9.8, 1, 13.4, FORGE, 'uni', g=g, dt=1) for a, b in ((-19, -15), (-9, -6), (6, 9), (15, 19))]+[pave(x-19, x+19, c+8, c+10, 11, 13.6, FORGE, 'uni', g=g), pave(x-19, x+19, c-9, c+9.8, 0, 2, FORGE, 'uni', g=g)]
        k = groupe(); L += [pave(x-19, x+19, c-13, c-9, 13, 30, FORGE, 'uni', g=k, dt=1), pave(x-16, x+16, c-12, c-8.4, 15, 28, ACAJOU, lame=4, g=k)]+[pave(x+a, x+b, c-12, c-8, 13, 30, FORGE, 'uni', g=k) for a, b in ((-9, -6), (6, 9))]
    q = groupe(); L += [pave(x-4, x+4, c+8, c+11, 5, 13, OR, 'uni', g=q, dt=1), pave(x-3, x+3, *((c-9, c-7.4, 25, 31) if ouvert else (c+8, c+11.4, 13, 17)), OR, 'uni', g=q if not ouvert else groupe()), pave(x-1, x+1, c+9, c+11.6, 7, 10.4, NOIR, 'uni', g=q, dt=-2)]
    L += [pave(*sorted((x+k*18, x+k*21)), c-3, c+3, 7, 9, FORGE, 'uni', g=g, dt=1) for k in (-1, 1)]
    return clous(L, *((x+a, c+10, z) for a in (-17, -8, 7, 17) for z in (4, 9)), *((x+a, c+q_, z) for a in (-17, -8, 7, 17) for q_, z in (((-8, 16), (-8, 27)) if ouvert else ((8, 18.4), (0, 22)))), m=FER)
def tonneau(x, y, dedans_=None, r=9, h=19, g=None):
    g = g or groupe(); c = y-r*.62; L = [tour(x, c, 0, h, ((0, r*.8), (h*.3, r*.96), (h*.55, r), (h*.8, r*.94), (h, r*.8)), CHENE, g=g)]
    for a, b in ((.14, .27), (.72, .85)): L.append(tour(x, c, h*a, h*b, tuple((h*t, e) for t, e in ((a, r*(.94 if a < .5 else 1.03)), (b, r*(1.01 if a < .5 else .97)))), FORGE, 'uni', g=g, dt=1))
    if dedans_: L.append(tour(x, c, h-.5, h+.3, ((h-.5, r*.62), (h+.3, r*.62)), EAU if dedans_ == 'eau' else CENDRE, 'uni', g=g, dt=-1 if dedans_ == 'eau' else -3))
    if dedans_ == 'manches':
        r_ = random.Random(3)
        for k, (a, b, haut) in enumerate(((-3.6, -1.6, 13), (3.8, -1.4, 15), (.2, -2.4, 18), (-1.6, 1, 11), (2.2, 1.4, 9))): L.append(taille([(1, 0, 0, x+a+1.1), (-1, 0, 0, -x-a+1.1), (0, 1, 0, c+b+1.1), (0, -1, 0, -c-b+1.1), (0, 0, 1, h+haut), (0, 0, -1, -h)], CHENE, 'bois', groupe(), axe=(0, 0, 1), dt=1))
    return L
def seau(x, y, eau=1, g=None): g = g or groupe(); c = y-4; return [tour(x, c, 0, 10, ((0, 5), (10, 6.6)), CHENE, g=g, fond=1), tour(x, c, 6.4, 8.2, ((6, 6.4), (8.2, 6.8)), FORGE, 'uni', g=g, dt=1), tour(x, c, 9.8, 10.4, ((9, 5), (11, 5)), EAU if eau else CENDRE, 'uni', g=g, dt=-1)]
def sac(x, y, plein=True, g=None):
    """un sac de charbon, ouvert"""
    g = g or groupe(); c = y-5; L = [tour(x, c, 0, 15, ((0, 7), (3, 8.4), (8, 8), (12, 6.4), (15, 7.4)), TOILE, 'uni', g=g), tour(x, c, 14.6, 15.4, ((14, 5.6), (16, 5.6)), CENDRE, 'uni', g=g, dt=-3)]
    for a, b, z in ((-3, 0, 15), (2, -1, 16), (0, 2, 16), (4, 1, 15)): L.append(roc(x+a, c+b, 5, 4, 3, int(a*7+b*3+40), z, m=CENDRE, t='uni', gr=g))
    return L
def caisse(x, y, quoi=None, l=26, p=16, h=11, g=None):
    """une caisse de planches ; dedans : des pierres, des lingots, des manches"""
    g = g or groupe(); a, b, c, d = x-l/2, x+l/2, y-p, y; L = [pave(a, b, c, d, 0, 2, CHENE, g=g), pave(a, a+2, c, d, 0, h, CHENE, axe='y', g=g), pave(b-2, b, c, d, 0, h, CHENE, axe='y', g=g), pave(a, b, c, c+2, 0, h, CHENE, lame=6, g=g), pave(a, b, d-2, d, 0, h, CHENE, lame=6, g=g), pave(a+2, b-2, c+2, d-2, 2, 4, CENDRE, 'uni', g=g, dt=-3)]
    L += [pave(q, q+3, d-1, d+1, 0, h, CHENE, axe='z', g=g, dt=1) for q in (a, b-3)]
    if quoi == 'pierre':
        for k, (i, j, z, s) in enumerate(((-5, -11, 5, 9), (5, -11, 5, 10), (-6, -7, 5, 7), (0, -7.6, 7, 8), (6, -7, 5, 7))): L.append(roc(x+i, y+j, s, s*.75, s*.7, 31+k*5, z, m=PIERRE, t='pierre', gr=groupe()))
    if quoi == 'fer':
        for i, j, z in ((-6, -12, 4), (6, -12, 4), (-6, -6, 4), (6, -6, 4), (0, -9, 8)): L += lingot(x+i, y+j+3, z)
    return clous(L, *((q, d+1.5, z) for q in (a+1, b-2) for z in (3, 8)), m=FER)
def lingot(x, y, z=0, l=11, p=6, h=4, g=None): f = .25; return [taille([(1, 0, f, x+l/2+z*f), (-1, 0, f, -x+l/2+z*f), (0, 1, f, y+z*f), (0, -1, f, -y+p+z*f), (0, 0, 1, z+h), (0, 0, -1, -z)], FER, 'uni', g or groupe())]
def buches(x, y, n=4, r=4.6, p=22):
    """un tas de bûches, les bouts vers nous"""
    return [q for k in range(n) for i in range(n-k) for q in [buche(x+(i-(n-k-1)/2)*r*2.02, r+k*r*1.76, r-.1, y-p+((i*5+k*3) % 4), y-(i*3+k*5) % 3, CHENE, groupe(), graine=k*7+i)]]
def planches(x, y, n=4, h=44):
    """des planches appuyées contre le mur"""
    r = random.Random(n); L = []
    for k in range(n): H = h-r.randint(0, 11); L.append(penche((x+k*8.4+r.uniform(-1, 1), y-6+H*.02, H/2), (7.4, 2.2, H), rx=-9, ry=r.uniform(-3, 3), m=CHENE if k % 2 else SOL, t='bois', g=groupe(), dt=1))
    return L
def etau(x, y, s, g=None):
    """l'étau, au bout de l'établi, bas : un billot, un mors derrière le manche, un mors devant avec sa vis et son levier. Le manche se voit au-dessus, sur toute sa longueur (rend : ce qui est derrière lui, ce qui est devant)"""
    g = g or groupe(); return [pave(x-8, x+9, y-7, y-1, 0, 3, FONCE, g=g, dt=1), pave(x-6, x+7, y-6, y-4, 3, 5, FORGE, 'uni', g=g, dt=1), pave(*sorted((x-s*6, x-s*15)), y-3, y-1.4, 6, 7.6, FER, 'uni', g=groupe(), dt=-1)], [pave(x-8, x+9, y-1, y+3, 0, 2, FONCE, g=g, dt=1), pave(x-6, x+7, y-1, y+2, 2, 6, FORGE, 'uni', g=g), pave(x-1, x+2, y+1, y+2.6, 2.6, 5.2, FER, 'uni', g=g)]
def etabli(x, y, s, palier, l=58, g=None):
    """l'établi : un plateau épais aux bouts ferrés, deux tiroirs, des pieds carrés, une étagère pleine dessous ; il part de l'étau, loin de l'outilleur"""
    g = g or groupe(); m = lambda u: x+s*u; a, b = sorted((m(9), m(9+l))); c, d = y-21, y-1; H = 16; P = lambda u, v, *q, **k: pave(*sorted((m(u), m(v))), *q, **k)
    L = [pave(a, b, c, d, H-4, H, CHENE, lame=7, g=g), pave(a+2, b-2, d-5, d-2, H-11, H-4, FONCE, g=g, dt=1), pave(a+2, b-2, c+2, c+4, 0, H-4, FONCE, g=g)]+[pave(q, q+6, e, e+6, 0, H-4, CHENE, axe='z', g=g) for q in (a+1, b-7) for e in (c+1, d-7)]+[pave(a+3, b-3, c+3, d-3, 1.4, 3.4, CHENE, g=g)]
    w = (b-a-18)/2
    for k in range(2): e = a+8+k*(w+2); L += [pave(e, e+w, d-3, d-1, H-10, H-4.6, ACAJOU, g=(q := groupe()), dt=1), pave(e+w/2-1.5, e+w/2+1.5, d-2, d, H-8.4, H-6.6, OR, 'uni', g=q)]
    # dessus : la matière du moment, le petit outillage, une pièce commencée
    if palier == 1: L += [rondin(*sorted((m(34), m(54))), y-15, H+3.6, 3.6, FONCE, g=(q := groupe()), dt=1), rondin(*((b_ := max(m(34), m(54)))-.6, b_+.6), y-15, H+3.6, 3, CHENE, 'uni', g=q, dt=1), P(36, 52, y-8, y-5, H, H+1.6, CHENE, g=groupe(), dt=1), P(41, 57, y-5.4, y-3, H, H+1.6, CHENE, g=groupe(), dt=1)]
    elif palier == 2: L += [roc(m(48), y-12, 14, 10, 9, 57, H, gr=groupe()), roc(m(37), y-8, 8, 7, 5, 23, H, gr=groupe()), roc(m(57), y-5.4, 6, 5, 4, 12, H, gr=groupe())]
    else: L += lingot(m(52), y-11, H)+lingot(m(40), y-11, H)+lingot(m(46), y-11, H+4)+[P(38, 54, y-6, y-4, H, H+1.6, FER, 'uni', g=groupe())]
    q = groupe(); n = m(18)
    if palier == 1: L += [pave(n-6, n+6, y-13, y-8, H, H+3.6, CHENE, g=q, dt=1), pave(n-1, n+1.4, y-12, y-9, H+3.6, H+6, FER, 'uni', g=q), pave(*sorted((n-s*4, n-s*6)), y-12, y-9, H+3.6, H+6.6, CHENE, g=q)]      # le rabot
    elif palier == 2: L += [tour(n, y-13, H, H+6, ((H, 2.8), (H+3, 4), (H+6, 2.8)), TERRE, 'uni', g=q), P(15, 24, y-6.6, y-4.8, H, H+1.4, FER, 'uni', g=(k := groupe())), P(24, 28, y-7, y-4.4, H, H+1.8, CHENE, g=k)]      # le pot à eau, le ciseau
    else: L += [pave(n-5, n+5, y-15, y-9, H, H+4, FORGE, 'uni', g=q, dt=1), P(13, 24, y-6, y-4.4, H, H+1.4, FORGE, 'uni', g=(k := groupe()), dt=1), P(24, 28, y-6.4, y-4, H, H+1.8, CHENE, g=k)]      # le tas, la lime
    return clous(L, *((e, d, z) for e in (a+3, b-4) for z in (H-2,)), m=FER)
def comptoir(x0, x1, y, g=None):
    """le comptoir : un plateau débordant, une façade à panneaux, un chemin de table aux couleurs du royaume ; dessus, le registre, la balance et la cloche"""
    g = g or groupe(); c, H = y-15, 14; L = [pave(x0, x1, c, y, H-3, H, CHENE, lame=5, g=g), pave(x0+3, x1-3, c+2, y-3, 0, H-3, ACAJOU, axe='z', g=g)]; n = 4; p = (x1-x0-6)/n
    for k in range(n): L.append(pave(x0+3+k*p+2, x0+3+(k+1)*p-2, y-4, y-2, 2, H-5, ACAJOU, 'bois', axe='z', g=g, dt=1))
    L += [pave(x0+2, x1-2, c+2, y-1.4, 0, 2, FONCE, g=g, dt=1)]; m = (x0+x1)/2; e = groupe(); L += [taille([(1, 0, 0, m+6), (-1, 0, 0, -m+6), (1, 0, -1, m+3), (-1, 0, -1, -m+3), (0, 1, 0, y-.6), (0, -1, 0, -y+4), (0, 0, 1, H-3.4)], OR, 'uni', e), taille([(1, 0, 0, m+4.6), (-1, 0, 0, -m+4.6), (1, 0, -1, m+1), (-1, 0, -1, -m+1), (0, 1, 0, y-.3), (0, -1, 0, -y+4), (0, 0, 1, H-4.6)], VERT, 'uni', e, dt=1)]      # l'écu du royaume
    L += [pave(x0+4, x0+17, y-12, y-3, H, H+2, LIVRE, 'uni', g=(q := groupe())), pave(x0+5, x0+10, y-10.4, y-3.6, H+2, H+3, PAPIER, 'uni', g=q), pave(x0+11, x0+16, y-10.4, y-3.6, H+2, H+3, PAPIER, 'uni', g=q)]
    L += [tour(x1-8, y-7, H, H+5, ((H, 4), (H+2, 3.6), (H+4, 2), (H+5, .8)), OR, 'uni', g=groupe())]
    L += [tour(x0+25, y-5, H, H+4, ((H, 2.6), (H+4, 2)), NOIR, 'uni', g=(q := groupe()), dt=1), penche((x0+27.4, y-5, H+8), (2, 1, 11), ry=24, m=PAPIER, t='uni', g=q)]      # l'encrier et sa plume
    for i, (a, b, k) in enumerate(((-23, -9, 4), (-17, -7, 2), (-22, -4, 1))): q = groupe(); L += [tour(x1+a, y+b, H+j*2, H+j*2+2, ((0, 3), (99, 3)), OR, 'uni', g=q, dt=-(j % 2)) for j in range(k)]
    return L
def poutres(x0, x1, y, h, X, g=None):
    """les pans de bois d'un mur : une sablière en haut, une en bas, des poteaux, des liens en biais"""
    g = g or groupe(); L = [pave(x0, x1, y, y+3, h-9, h, FONCE, g=g, dt=1), pave(x0, x1, y, y+2.4, 15, 19, FONCE, g=g, dt=1)]
    for k, x in enumerate(X):
        L.append(pave(x-3.5, x+3.5, y, y+2.8, 19, h-9, FONCE, axe='z', g=g, dt=1))
        for s in (-1, 1): L.append(penche((x+s*9, y+1.1, h-15), (22, 2.2, 4.4), ry=-s*48, m=FONCE, t='bois', g=g, dt=1)) if x0+16 < x+s*14 < x1-16 else None
    return L
def fenetre(x, y, z, w=26, h=24):
    """une fenêtre à petits carreaux, son appui de pierre, le ciel derrière"""
    g, q = groupe(), groupe(); L = [pave(x-w/2-3, x+w/2+3, y, y+2, z-3, z+h+3, CHENE, axe='z', g=g, dt=-1), pave(x-w/2, x+w/2, y, y+2.2, z, z+h, CIEL, 'vitre', g=g), pave(x-1, x+1, y, y+3, z, z+h, CHENE, axe='z', g=g, dt=-1), pave(x-w/2, x+w/2, y, y+3, z+h/2-1, z+h/2+1, CHENE, g=g, dt=-1), pave(x-w/2-5, x+w/2+5, y, y+6, z-6, z-3, PIERRE, 'uni', g=q, dt=1)]
    return L
CIEL = gam('4a8cc0 78b8e0 a4d8f4 d0f0ff ffffff')
def souche(x, y, r=8, h=9, g=None): g = g or groupe(); return [tour(x, y-r*.62, 0, h, ((0, r*1.08), (h, r)), FONCE, 'douves', g=g, pas=31, dt=1, fond=1), tour(x, y-r*.62, h-.4, h+.2, ((h-1, r*.82), (h+1, r*.82)), CHENE, 'uni', g=g), tour(x, y-r*.62, h, h+.3, ((h-1, r*.45), (h+1, r*.45)), CHENE, 'uni', g=g, dt=-1)]
def enclume(x, y):
    """l'enclume sur son billot : la table, la corne à droite, le pied pincé"""
    g = groupe(); c, H = y-6, 8; f = lambda x0, x1, y0, y1, z0, z1, dt=1: pave(x+x0, x+x1, c+y0, c+y1, H+z0, H+z1, FORGE, 'uni', g=g, dt=dt)
    return souche(x, y, 9, H)+[f(-6, 6, -4, 4, 0, 2), f(-3, 4, -3, 3, 2, 6), f(-9, 6, -4, 4, 6, 11), f(6, 10, -3, 3, 7, 11), f(10, 13, -2, 2, 8, 11), f(13, 15, -1, 1, 9, 11), f(-8, 5, -3, 3, 11, 11.4, 2)]
def meule(x, y):
    """la meule à aiguiser : une roue de grès sur son bâti, son bac d'eau, sa manivelle"""
    g, q = groupe(), groupe(); return [pave(x-12, x+12, y-10, y-8, 0, 13, CHENE, axe='z', g=g, lame=0, dt=-1), buche(x, 14, 10, y-8, y-3, PIERRE, q, graine=4), pave(x-13, x-9, y-3, y, 0, 15, CHENE, axe='z', g=g), pave(x+9, x+13, y-3, y, 0, 15, CHENE, axe='z', g=g), pave(x-13, x+13, y-3, y+.2, 3, 7, CHENE, g=g), buche(x, 14, 1.8, y-4, y+1, FER, q), pave(x, x+7, y, y+1.5, 13, 15, FORGE, 'uni', g=q, dt=1), pave(x+5, x+7, y, y+4, 13, 15, CHENE, g=q, dt=1)]
def soufflet(x, y, s=1, souffle=0):
    """le soufflet de la forge, sur ses pieds : deux planches en pointe, le cuir plissé entre elles, le bec de fer vers le feu ; souffle (0 à 1) : la planche du haut descend"""
    g = groupe(); h = 13-5*souffle; pointe = lambda z0, z1, m, l=0, **k: taille([(0, 0, 1, z1), (0, 0, -1, -z0), (-s, 0, 0, -s*x+11-l), (s, 0, 0, s*x+12-l), (s*.42, 1, 0, y-1-l+s*.42*x), (s*.42, -1, 0, -y+15-l+s*.42*x)], m, 'bois' if m is CHENE else 'uni', g, **k)
    L = [pave(x+a, x+a+3, y-e-3, y-e, 0, 5, FONCE, g=g, dt=1) for a in (-8, 5) for e in (3, 9)]+[pointe(5, 7, CHENE)]
    for k in range(3): L.append(pointe(7+k*(h-7)/3, 7+(k+1)*(h-7)/3, CUIR, 1+(k % 2)*1.4, dt=k % 2))
    return L+[pointe(h, h+2, CHENE), pave(*sorted((x+s*10, x+s*18)), y-9.5, y-6.5, 6, 9, FORGE, 'uni', g=g, dt=1), pave(*sorted((x-s*11, x-s*17)), y-9, y-7, h, h+2, CHENE, g=g)]
def chevalet(x, y, l=38):
    """le chevalet : un rondin à moitié scié sur deux croix de bois, la scie dedans"""
    g, q = groupe(), groupe(); L = []
    for a in (-11, 11):
        for r_ in (-24, 24): L.append(penche((x+a, y-5, 8), (3, 3, 19), rx=r_, m=CHENE, t='bois', g=g, dt=-1))
    return L+[pave(x-11, x+11, y-6, y-4, 3, 5, CHENE, g=g, dt=-1), rondin(x-l/2, x+l/2, y-5, 16, 5, FONCE, g=q, dt=1), rondin(x+l/2-.6, x+l/2+.6, y-5, 16, 4.2, CHENE, 'uni', g=q, dt=1)]+scie(x+3, y-5, 17, groupe())
def scie(x, y, z, g): return [taille([(0, 1, 0, y+.8), (0, -1, 0, -y+.8), (1, 0, .25, x+3.6+z*.25), (-1, 0, .1, -x+3+z*.1), (0, 0, 1, z+13), (0, 0, -1, -z)], FER, 'uni', g), pave(x-4, x+4, y-1.6, y+1.6, z+12, z+17, CHENE, g=g)]
def etagere(x0, x1, y, z, quoi='pots'):
    """une étagère au mur, sur deux équerres ; y : le mur"""
    g = groupe(); L = [pave(x0, x1, y, y+8, z, z+2.4, CHENE, g=g)]+[pave(a, a+2, y, y+5, z-5, z, CHENE, axe='z', g=g, dt=-1) for a in (x0+3, x1-5)]; r = random.Random(int(x0+z)); x = x0+5; k = int(x0) % 4
    while x < x1-4:
        h = z+2.4; q = groupe(); k += 1; w = (4, 3, 4.4, 3)[k % 4]
        if k % 4 == 0: L += [tour(x, y+4.4, h, h+7, ((h, 2.6), (h+3, 4), (h+6, 2.6), (h+7, 3)), TERRE, 'uni', g=q)]
        elif k % 4 == 1: L += [pave(x-3, x-.4, y+1, y+7, h, h+8, LIVRE, 'uni', g=q), pave(x-.4, x+2, y+1, y+7, h, h+7, VERT, 'uni', g=groupe()), pave(x+2, x+4.4, y+1, y+7, h, h+8.4, CUIR, 'uni', g=groupe(), dt=1)]; w = 5
        elif k % 4 == 2: L += [pave(x-4.4, x+4.4, y+1, y+7, h, h+6, CUIR, 'uni', g=q), pave(x-4.8, x+4.8, y+.8, y+7.2, h+4, h+6.4, CUIR, 'uni', g=q, dt=1), pave(x-1, x+1, y+7, y+8, h+2.6, h+5, OR, 'uni', g=q)]; w = 5
        else: L += [tour(x, y+4.4, h, h+8, ((h, 2.8), (h+4, 3), (h+5.4, 1.5), (h+8, 1.5)), EAU, 'uni', g=q, dt=1)]
        x += w*2+r.choice((0, 1))
    return L
def panneau(x0, x1, y, z0, z1):
    """le panneau des outils de l'atelier, au mur : la scie, les tenailles, le maillet, l'équerre"""
    g = groupe(); L = [pave(x0, x1, y, y+1.5, z0, z1, FONCE, lame=6, g=g, dt=1)]; y += 1.5; z = z1-3; f = lambda a, b, c, d, m, q, **k: pave(a, b, y, y+k.pop('e', 1.5), c, d, m, 'uni', g=q, **k); q = groupe(); x = x0+5
    L += [f(x-1, x+1, z-15, z, CHENE, q), f(x-3.6, x+3.6, z-5, z, FORGE, q, e=3, dt=1)]; x += 10; q = groupe(); L += [f(x-3, x-1, z-14, z-4, FORGE, q, dt=1), f(x+1, x+3, z-14, z-4, FORGE, q, dt=1), f(x-2, x+2, z-6, z-3, FORGE, q, dt=1), f(x-3, x+3, z-4, z, FORGE, q, dt=1)]; x += 9
    q = groupe(); L += [taille([(0, 1, 0, y+1.4), (0, -1, 0, -y), (1, 0, .3, x+4+(z-14)*.3), (-1, 0, 0, -x+2), (0, 0, 1, z-5), (0, 0, -1, -z+16)], FER, 'uni', q), f(x-3, x+3.4, z-5, z, CHENE, q, e=2)]; x += 10; q = groupe()
    if x+5 < x1: L += [f(x-3, x-1, z-14, z, CHENE, q), f(x-3, x+5, z-14, z-12, CHENE, q)]
    return L
def lanterne(x, y, z): g = groupe(); return [pave(x-3, x+3, y, y+6, z, z+1.6, NOIR, 'uni', g=g), pave(x-2.4, x+2.4, y+.6, y+5.4, z+1.6, z+7, BRAISE, 'uni', g=g, dt=2, sans_ombre=1), pave(x-3, x+3, y, y+6, z+7, z+8.6, NOIR, 'uni', g=g, dt=1), pave(x-1, x+1, y, y+3, z+8.6, z+11, NOIR, 'uni', g=g)]
def balai(x, y): g = groupe(); return [penche((x, y-3, 19), (2, 2, 30), rx=-8, ry=9, m=CHENE, t='uni', g=g), taille([(0, 1, 0, y), (0, -1, 0, -y+4), (1, 0, .4, x+2), (-1, 0, .4, -x+6), (0, 0, 1, 9), (0, 0, -1, 0)], TOILE, 'uni', g)]
def tabouret(x, y): g = groupe(); return [tour(x, y-4, 7, 9, ((7, 6), (9, 6)), CHENE, g=g)]+[pave(x+a, x+a+2, y-4+b, y-2+b, 0, 7, CHENE, axe='z', g=g) for a, b in ((-5, 0), (3, 0), (-1, -4))]
def forge(x, y, g=None):
    """la forge ouverte : un foyer de pierre à hauteur de table, un lit de braises, deux piliers, une hotte de brique jusqu'au plafond"""
    g = g or groupe(); c = y-26; L = [pave(x-31, x+31, c, y, 0, 13, PIERRE, 'maconne', g=g, h=7, l=15, graine=5), pave(x-33, x+33, c, y+1.5, 11, 14, PIERRE, 'maconne', g=g, h=20, l=22, graine=9, dt=0), pave(x-19, x+19, c+7, y-5, 13, 14.2, BRAISE, 'uni', g=g, dt=-3)]
    L += [pave(x+a, x+a+7, c, c+9, 14, 38, PIERRE, 'maconne', g=g, h=8, l=9, graine=3+a % 5) for a in (-31, 24)]+[pave(x-31, x+31, c, c+1, 14, 38, CENDRE, 'maconne', g=g, h=7, l=13, dt=0)]
    L += [pave(x-34, x+34, c, c+12, 38, 43, FONCE, g=g, dt=1), taille([(1, 0, .75, x+30+43*.75), (-1, 0, .75, -x+30+43*.75), (0, 1, .25, c+9+43*.25), (0, -1, 0, -c), (0, 0, 1, 70), (0, 0, -1, -43)], BRIQUE, 'maconne', g, h=5, l=11, graine=6)]
    for k in range(16): r = random.Random(k); a, b = r.uniform(-15, 13), r.uniform(9, 19); L.append(roc(x+a, c+b, 5, 4, 3, 60+k, 14, m=BRAISE if k % 3 else CENDRE, t='uni', gr=g, dt=0 if k % 3 else -1, sans_ombre=1))
    return L
def rends(L, taille_=(80, 80, 40, 60), **k):
    """l'image d'un meuble seul, ses clous compris"""
    im = solide(L, taille_, **k); return cloue(im, L, taille_)
def cloue(im, L, t):
    px = im.load()
    for q in L:
        for x, y, z, m in q.get('clous', ()):
            a, b = round(x+t[2]), round(y-z+t[3])
            if 0 <= a < im.width and 1 <= b < im.height-1 and px[a, b][3]: px[a, b] = m[4]; px[a, b+1] = m[0]
    return im
if __name__ == '__main__':
    from arbres import ecrit
    K = 4; e = lambda s, p: etabli(-26*s, 0, s, p)+sum(etau(-26*s, 0, s), []); C = (('le coffre', coffre(0, 0)), ('ouvert', coffre(0, 0, 1)), ('le comptoir', comptoir(-37, 37, 0)), ("l'établi : le bois", e(1, 1)), ('la pierre', e(1, 2)), ('le fer', e(-1, 3)),
        ('la forge', forge(0, 2)), ("l'enclume", enclume(0, 0)), ('le soufflet', soufflet(0, 0)), ('la meule', meule(0, 0)), ('le chevalet', chevalet(0, 0)), ('les outils au mur', panneau(-20, 20, -8, 8, 30)), ('le tonneau', tonneau(0, 0)), ("l'eau", tonneau(0, 0, 'eau')), ('les manches', tonneau(0, 0, 'manches')), ('le charbon', sac(0, 0)), ('la pierre', caisse(0, 0, 'pierre')), ('le fer', caisse(0, 0, 'fer')),
        ('le bois', buches(0, 0)), ('les planches', planches(-13, 0)), ("l'étagère", etagere(-18, 18, -8, 14)), ('la lanterne', lanterne(0, 0, 8)), ('le tabouret', tabouret(0, 0)), ('la fenêtre', fenetre(0, 0, 8)))
    l, h = 84, 106; W = Image.new('RGBA', (l*6, h*4), gam('8f6743')[0])
    for k, (mot, L) in enumerate(C): W.alpha_composite(rends(L, (l, h, l//2, 90)), (k % 6*l, k//6*h))
    W = W.resize((W.width*K, W.height*K), 0); ecrit(W, [(k % 6*l+l//2, k//6*h+95, mot, 24) for k, (mot, _) in enumerate(C)], K); W.convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(R_.A.D, 'meubles.png'))
