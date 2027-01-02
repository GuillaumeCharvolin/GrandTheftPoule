"""Le mobilier des ateliers et des maisons, en volume (`volumes.py`) : chaque fonction rend les formes d'un meuble, son pied devant en (x, y). `python3 meubles.py` → art/batiments/meubles.png"""
import sys; sys.dont_write_bytecode = True
import functools, itertools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
from PIL import Image, ImageDraw
import numpy as np
import rochers as R_
from volumes import *
ROCHE = gam('2a282c 45424a 66626a 8a868a b0aaa6'); ACAJOU = gam('260e08 4a1e10 78381c a85c2e d49454'); FORGE = gam('141822 2a3242 48566a 7488a0 b4c6d6'); BRAISE = gam('5a0e08 a81c0c e84a10 ff9a20 ffe880'); LIVRE = gam('3a0c10 6a161c 9c2a2a c44a40 e88a70'); PAPIER = gam('8a7450 b8a078 dcc8a0 f0e2c0 fffaf0'); TERRE = gam('4a2010 7c3a1e ac5c34 cc8052 e8ac80')
_n = itertools.count(100)
def groupe(): return next(_n)
def colle_(im, x, y, o):
    px = im.load(); [px.__setitem__((x+i, y+j), c) for (i, j), c in o.items()]
def clous(L, *P, m=OR): L[0].setdefault('clous', []).extend((x, y, z, m) for x, y, z in P); return L
def grille(rangs, T):
    """un petit objet dessiné à la main, en rangées de lettres (k : le contour), compté depuis le milieu de son pied"""
    return {(i-len(rangs[0])//2, j-len(rangs)+1): N if c == 'k' else T[c] for j, l in enumerate(rangs) for i, c in enumerate(l) if c != '.'}
def coffre(x, y, ouvert=0, g=None):
    """le coffre, à la taille des gens (28 px de large) : un couvercle bombé de planches, des coins ferrés et rivetés, une bande de fer à la jointure, une serrure dorée ; ouvert : le couvercle relevé derrière, le fond sombre"""
    g = g or groupe(); c = y-8; f = lambda a, b, d, e, z0, z1, m=FORGE, t='uni', q=g, **k: pave(x+a, x+b, c+d, c+e, z0, z1, m, t, g=q, **k); C = ((-14, -11), (11, 14))
    if ouvert:
        k = groupe(); L = [f(-13, 13, -7, 7, 2, 4, ACAJOU, dt=-3), f(-13, -11, -7, 7, 2, 9, ACAJOU, 'bois'), f(11, 13, -7, 7, 2, 9, ACAJOU, 'bois'), f(-13, 13, -7, -5, 2, 9, ACAJOU, 'bois', dt=-1), f(-13, 13, 5, 7, 2, 9, ACAJOU, 'bois', lame=4)]+[f(a, b, 5, 7.8, 1, 9.4, dt=1) for a, b in C]+[f(-14, 14, 6, 8, 8, 9.6, dt=1), f(-14, 14, -7, 7.8, 0, 2), f(-14, 14, -10, -7, 9, 21, dt=1, q=k), f(-11, 11, -9, -6.4, 11, 19, ACAJOU, 'bois', lame=4, q=k)]
    else:
        L = [f(-13, 13, -7, 7, 2, 9, ACAJOU, 'bois', lame=4), rondin(x-13, x+13, c, 9, 6, ACAJOU, g=g, ry=7, bas=9, lame=4)]
        for a, b in C: L += [f(a, b, -7, 7.8, 1, 9, dt=1), rondin(x+a, x+b, c, 9, 6.8, FORGE, 'uni', g=g, ry=7.8, bas=9)]
        L += [f(-14, 14, 6, 8, 8, 9.4), f(-14, 14, 6, 8.2, 9.4, 10.6, dt=2), f(-14, 14, -7, 7.8, 0, 2)]
    q = groupe(); L += [f(-3, 3, 6, 9, 3.4, 9.4, OR, q=q, dt=1), f(-1, 1, 7, 9.6, 5, 7.4, NOIR, q=q, dt=-2)]+([] if ouvert else [f(-2, 2, 6, 9.4, 9.4, 12, OR, q=q)])
    return clous(L, *((x+a, c+8, z) for a in (-13, 12) for z in (4,)), *([] if ouvert else ((x+a, c+q_, z) for a in (-13, 12) for q_, z in ((6, 13), (0, 15.6)))), m=FER)
def tonneau(x, y, dedans_=None, r=9, h=19, g=None):
    g = g or groupe(); c = y-r*.62; L = [tour(x, c, 0, h, ((0, r*.8), (h*.3, r*.96), (h*.55, r), (h*.8, r*.94), (h, r*.8)), CHENE, g=g)]
    for a, b in ((.14, .27), (.72, .85)): L.append(tour(x, c, h*a, h*b, tuple((h*t, e) for t, e in ((a, r*(.94 if a < .5 else 1.03)), (b, r*(1.01 if a < .5 else .97)))), FORGE, 'uni', g=g, dt=1))
    if dedans_: L.append(tour(x, c, h-.5, h+.3, ((h-.5, r*.62), (h+.3, r*.62)), CENDRE, 'uni', g=g, dt=-3))
    if dedans_ == 'manches':
        r_ = random.Random(3)
        for k, (a, b, haut) in enumerate(((-3.6, -1.6, 13), (3.8, -1.4, 15), (.2, -2.4, 18), (-1.6, 1, 11), (2.2, 1.4, 9))): L.append(taille([(1, 0, 0, x+a+1.1), (-1, 0, 0, -x-a+1.1), (0, 1, 0, c+b+1.1), (0, -1, 0, -c-b+1.1), (0, 0, 1, h+haut), (0, 0, -1, -h)], CHENE, 'bois', groupe(), axe=(0, 0, 1), dt=1))
    return L
def caisse(x, y, quoi=None, l=26, p=16, h=11, g=None):
    """une caisse de planches ; dedans : des pierres, des lingots, des manches"""
    g = g or groupe(); a, b, c, d = x-l/2, x+l/2, y-p, y; L = [pave(a, b, c, d, 0, 2, CHENE, g=g), pave(a, a+2, c, d, 0, h, CHENE, axe='y', g=g), pave(b-2, b, c, d, 0, h, CHENE, axe='y', g=g), pave(a, b, c, c+2, 0, h, CHENE, lame=6, g=g), pave(a, b, d-2, d, 0, h, CHENE, lame=6, g=g), pave(a+2, b-2, c+2, d-2, 2, 4, CHENE, 'bois', lame=4, g=g, dt=-2)]      # son fond de planches, à l'ombre (faute 8 du skill)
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
def comptoir(x0, x1, y, g=None, tissu=VERT, accent=OR):
    """le comptoir : un plateau débordant, une façade à panneaux, un chemin de table aux couleurs du royaume ; dessus, le registre, la balance et la cloche"""
    g = g or groupe(); c, H = y-15, 14; L = [pave(x0, x1, c, y, H-3, H, CHENE, lame=5, g=g), pave(x0+3, x1-3, c+2, y-3, 0, H-3, ACAJOU, axe='z', g=g)]; n = round((x1-x0)/20); p = (x1-x0-6)/n
    for k in range(n): L.append(pave(x0+3+k*p+2, x0+3+(k+1)*p-2, y-4, y-2, 2, H-5, ACAJOU, 'bois', axe='z', g=g, dt=1))
    L += [pave(x0+2, x1-2, c+2, y-1.4, 0, 2, FONCE, g=g, dt=1)]; m = (x0+x1)/2; e = groupe(); L += [taille([(1, 0, 0, m+6), (-1, 0, 0, -m+6), (1, 0, -1, m-1), (-1, 0, -1, -m-1), (0, 1, 0, y-.6), (0, -1, 0, -y+4), (0, 0, 1, H-3.4)], accent, 'uni', e), taille([(1, 0, 0, m+4.6), (-1, 0, 0, -m+4.6), (1, 0, -1, m-2.8), (-1, 0, -1, -m-2.8), (0, 1, 0, y-.3), (0, -1, 0, -y+4), (0, 0, 1, H-4.6)], tissu, 'uni', e, dt=1)]      # l'écu du royaume
    L += [pave(x0+4, x0+17, y-12, y-3, H, H+2, LIVRE, 'uni', g=(q := groupe())), pave(x0+5, x0+10, y-10.4, y-3.6, H+2, H+3, PAPIER, 'uni', g=q), pave(x0+11, x0+16, y-10.4, y-3.6, H+2, H+3, PAPIER, 'uni', g=q)]
    L += [tour(x1-10, y-7, H, H+5, ((H, 4.4), (H+1, 4.2), (H+1.4, 3.2), (H+4, 2.8), (H+5, 1.6)), OR, 'uni', g=(q := groupe())), tour(x1-10, y-7, H+5, H+8, ((H+5, 1), (H+8, 1)), FONCE, 'uni', g=q, dt=1)]
    L += [tour(x0+25, y-5, H, H+4, ((H, 2.6), (H+4, 2)), NOIR, 'uni', g=(q := groupe()), dt=1), penche((x0+27.4, y-5, H+8), (2, 1, 11), ry=24, m=PAPIER, t='uni', g=q)]      # l'encrier et sa plume
    return L
def poutres(x0, x1, y, h, X, g=None, bas=True):
    """les pans de bois d'un mur : une sablière en haut, une en bas (sauf devant la roche), des poteaux, des liens en biais"""
    g = g or groupe(); L = [pave(x0, x1, y, y+3, h-9, h, FONCE, g=g, dt=1)]+([pave(x0, x1, y, y+2.4, 15, 19, FONCE, g=g, dt=1)] if bas else [])
    for k, x in enumerate(X):
        L.append(pave(x-3.5, x+3.5, y, y+2.8, 19, h-9, FONCE, axe='z', g=g, dt=1))
        for s in (-1, 1): L.append(penche((x+s*9, y+1.1, h-15), (22, 2.2, 4.4), ry=-s*48, m=FONCE, t='bois', g=g, dt=1)) if x0+16 < x+s*14 < x1-16 else None
    return L
def ferrure(L, x0, x1, y1, z0, z1, g, n=2):
    """une bande de fer clouée à plat sur un meuble ou une poutre (y1 : devant quoi)"""
    q = pave(x0, x1, y1-1, y1+.7, z0, z1, FER, 'uni', g=g, dt=0); w, h = x1-x0, z1-z0
    return L+clous([q], *([(x0+w*(k+.5)/n-.5, y1, (z0+z1)/2+.5) for k in range(n)] if w >= h else [((x0+x1)/2-.5, y1, z0+h*(k+.5)/n+.5) for k in range(n)]), m=FER)
def renforce(L, stade):
    """le même meuble à un autre stade (une règle pour tous) : au 2, les pieds sont en pierre ; au 3, le plateau a des coins de fer"""
    if stade == 1: return L
    pied = lambda q: q['f'] == 'pave' and q['z0'] == 0 and q['z1'] > 5 and q['x1']-q['x0'] < 8 and q['y1']-q['y0'] < 8 and q['m'] in (CHENE, FONCE)
    R = [dict(q, x0=q['x0']-1, x1=q['x1']+1, y1=q['y1']+.6, m=PIERRE, t='maconne', h=6, l=40, dt=1) if pied(q) else q for q in L]
    if stade == 3:
        for q in [q for q in L if q['f'] == 'pave' and q['z1']-q['z0'] < 5 and q['x1']-q['x0'] > 24 and q['y1']-q['y0'] > 12]:
            for a in (q['x0'], q['x1']-4): R.append(pave(a, a+4, q['y0'], q['y1']+.6, q['z0']-.4, q['z1']+.5, FER, 'uni', g=q['g'], dt=-1)); clous(R[-1:], (a+1.5, q['y1'], q['z1']-1.4), (a+1.5, q['y0']+4, q['z1']), m=FER)
    return R
def poteaux_ferres(X, y, h):
    """au stade 3 : les poteaux et la sablière tenus par du fer"""
    L = []
    for x in X:
        g = groupe()
        for z in (h-26, 24): L = ferrure(L, x-5, x+5, y+4, z, z+4, g)
        L = ferrure(L, x-5, x+5, y+4.4, h-9, h, g, 2)
    return L
def fenetre(x, y, z, w=26, h=24, stade=1):
    """une fenêtre à petits carreaux, son appui de pierre, le ciel derrière"""
    g, q = groupe(), groupe(); L = [pave(x-w/2-3, x+w/2+3, y, y+2, z-3, z+h+3, CHENE, axe='z', g=g, dt=-1), pave(x-w/2, x+w/2, y, y+2.2, z, z+h, CIEL, 'vitre', g=g), pave(x-1, x+1, y, y+3, z, z+h, CHENE, axe='z', g=g, dt=-1), pave(x-w/2, x+w/2, y, y+3, z+h/2-1, z+h/2+1, CHENE, g=g, dt=-1), pave(x-w/2-5, x+w/2+5, y, y+6, z-6, z-3, PIERRE, 'uni', g=q, dt=1)]
    if stade > 1:      # un encadrement de pierres de taille ; au 3, un croisillon de fer
        e = groupe(); L[0] = pave(x-w/2-1.5, x+w/2+1.5, y, y+2, z-3, z+h+1.5, CHENE, axe='z', g=g, dt=-1); L += [pave(a, a+5.5, y, y+3, z-3+k*9, z-3+k*9+9, PIERRE, 'uni', g=e, dt=1+(k+j) % 2) for j, a in enumerate((x-w/2-7, x+w/2+1.5)) for k in range(3)]+[pave(x-w/2-8, x+w/2+8, y, y+3.4, z+h+1.5, z+h+7, PIERRE, 'maconne', g=e, h=9, l=14, dt=1, graine=int(x) % 9)]
    if stade > 2: L = [q for q in L if not (q['m'] is CHENE and q['y1'] == y+3)]+[pave(a-.8, a+.8, y, y+3, z, z+h, FORGE, 'uni', g=g, dt=1) for a in (x-w/6, x+w/6)]+[pave(x-w/2, x+w/2, y, y+3, z+h*k-.8, z+h*k+.8, FORGE, 'uni', g=g, dt=1) for k in (.33, .67)]
    return L
CIEL = gam('4a8cc0 78b8e0 a4d8f4 d0f0ff ffffff')
def souche(x, y, r=8, h=9, g=None): g = g or groupe(); return [tour(x, y-r*.62, 0, h, ((0, r*1.08), (h, r)), FONCE, 'douves', g=g, pas=31, dt=1, fond=1), tour(x, y-r*.62, h-.4, h+.2, ((h-1, r*.82), (h+1, r*.82)), CHENE, 'uni', g=g), tour(x, y-r*.62, h, h+.3, ((h-1, r*.45), (h+1, r*.45)), CHENE, 'uni', g=g, dt=-1)]
def enclume(x, y):
    """l'enclume sur son billot : la table, la corne à droite, le pied pincé"""
    g = groupe(); c, H = y-6, 8; f = lambda x0, x1, y0, y1, z0, z1, dt=1, m=FORGE, g=g: pave(x+x0, x+x1, c+y0, c+y1, H+z0, H+z1, m, 'uni', g=g, dt=dt)
    return souche(x, y, 9, H)+[      # plus de détail (R, 1/1/2027 : « l'enclume manque de détail »)
        f(-6, 6, -4, 4, 0, 2.4, 1), f(-3, 4, -3, 3, 2.4, 6, 0), f(-5, 6, -4, 4, 6, 7.4, -1), f(-10, 7, -4, 4, 7.4, 10, 0), f(-10, 7, -4, 4, 10, 12, 2),      # le pied à deux marches, le col pincé, le corps, et la table d'acier poli
        f(7, 10, -3, 3, 7.6, 11, 1), f(10, 13, -2, 2, 8.6, 11, 1), f(13, 16, -1, 1, 9.6, 11, 2),      # la corne en trois pas
        f(-3, 7, 1, 2.6, 12, 13.4, 1, CHENE, groupe()), f(-5, -1, -1, 4, 12, 15.4, 0, FER, groupe())]      # le marteau, posé dessus
def meule(x, y):
    """la meule à aiguiser : une roue de grès sur son bâti, son bac d'eau, sa manivelle"""
    g, q = groupe(), groupe(); return [pave(x-12, x+12, y-10, y-8, 0, 13, CHENE, axe='z', g=g, lame=0, dt=-1), buche(x, 14, 10, y-8, y-3, PIERRE, q, graine=4), pave(x-13, x-9, y-3, y, 0, 15, CHENE, axe='z', g=g), pave(x+9, x+13, y-3, y, 0, 15, CHENE, axe='z', g=g), pave(x-13, x+13, y-3, y+.2, 3, 7, CHENE, g=g), buche(x, 14, 1.8, y-4, y+1, FER, q), pave(x, x+7, y, y+1.5, 13, 15, FORGE, 'uni', g=q, dt=1), pave(x+5, x+7, y, y+4, 13, 15, CHENE, g=q, dt=1)]
def soufflet(im, x, y):
    """le grand soufflet, dessiné à la main : une planche en poire qui descend vers le bec, le cuir plissé en éventail et clouté sous elle, une planche dessous, deux pieds ; x : le bout du bec, contre la forge ; y : le sol"""
    P = {}; L, B = 46, 32; pose = lambda u, v, c: P.__setitem__((x-L+u, v), c)
    for u in range(B+1):
        t = (B-u)/B; w = math.sqrt(max(0, 64-(8-u-.5)**2)) if u < 8 else 2+6*((B-u)/(B-8))**1.15; c = y-18-8*t; haut, bord = round(c-w), round(c+w); h = round(1+10*t); ombre = 2 if u < 2 else 1 if u < 6 else 0
        for a in (7, 8, 9, 24, 25, 26): u == a and [pose(u, v, FONCE[2 if a in (9, 26) else 1]) for v in range(bord+h, y)]
        for v in range(haut, bord+1): pose(u, v, CHENE[4 if v == haut and u > 6 else 2 if (v-haut, u % 11) in ((3, 2), (3, 3), (3, 4), (3, 5), (7, 6), (7, 7), (7, 8), (11, 1), (11, 2), (11, 3)) else 3])
        pose(u, bord, CHENE[4 if not ombre else 3]); pose(u, bord+1, CHENE[1])
        for k in range(h): f = (k+.5)/h*3 % 1; pose(u, bord+2+k, CUIR[max(0, (0 if f > .68 else 3 if f < .34 else 2)-ombre)])
        pose(u, bord+2+h, CHENE[2-min(1, ombre)]); pose(u, bord+3+h, CHENE[1-min(1, ombre)])
        if u in (5, 10, 15, 20, 25): pose(u, bord+2, FER[4])
    for u in range(-4, 1): [pose(u, y-27+v, FONCE[(4, 3, 2)[v]]) for v in range(3) if (x-L+u, y-27+v) not in P]
    for u in range(B-1, L): r = 3 if u < B+2 else 3-(u-B-2)/9; r = max(1.4, r); a, b = round(y-17-r), round(y-17+r); [pose(u, v, FORGE[1 if u == B+2 else 4 if v == a+1 else 3 if v <= a+(b-a)*.5 else 2]) for v in range(a, b+1)]
    px = im.load(); [px.__setitem__(q, N) for p_ in P for q in R_.A.voisins(p_) if q not in P and q[0] < x]; [px.__setitem__(q, c) for q, c in P.items()]
def ombre_soufflet(x, y): return [pave(x-42, x-18, y-12, y-3, 4, 14, FONCE, fantome=1), pave(x-18, x, y-9, y-6, 6, 10, FONCE, fantome=1)]
def bac(x, y, l=26, p=14, h=11):
    """le bac de trempe : un bac de planches cerclé, l'eau en retrait du bord, dans l'ombre du bord ; quelques reflets courts, les couleurs de la pêche"""
    g = groupe(); a, b, c = x-l/2, x+l/2, y-p; eau = lambda X, Y: np.select([(np.floor(Y-c) == 5) & (np.abs(X-x+4) < 3), (np.floor(Y-c) == 8) & (np.abs(X-x-3) < 4), (np.floor(Y-c) == 8) & (np.abs(X-x-3) < 5)], [2, 1, 1], 0)-2
    return [pave(a, a+2, c, y, 0, h, CHENE, axe='y', g=g), pave(b-2, b, c, y, 0, h, CHENE, axe='y', g=g), pave(a, b, c, c+2, 0, h, CHENE, g=g), pave(a, b, y-2, y, 0, h, CHENE, lame=4, g=g), pave(a+2, b-2, c+2, y-2, 0, h-2, ONDE, 'uni', g=g, dt=eau)]+[pave(q, q+3, y-1, y+.8, 0, h+.4, FORGE, 'uni', g=g, dt=1) for q in (a+3, b-6)]
ONDE = gam('123a5c 1f5682 2a6a98 4a90b8 a8dcec')
def braises(im, x0, x1, y0, y1, g=2):
    """le lit de braises, qui remplit le foyer : des charbons de toutes les tailles ; au milieu ils sont chauffés à blanc, au bord ils sont noirs, le rouge passe entre eux"""
    r = random.Random(g); px = im.load(); G = []; mx, my, rx, ry = (x0+x1)/2, (y0+y1)/2+.5, (x1-x0)/2, (y1-y0)/2
    for _ in range(4000):
        a, b, t = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(1.9, 3.1)
        if all(math.hypot(a-c, (b-d)*1.2) > t+e-.2 for c, d, e, _ in G): G.append((a, b, t, r.uniform(-.13, .13)))
    T = [gam(c) for c in ('1c1820 302a36 544c5c', '5c120c 8c1c10 c03a18', 'b83410 e8681a ffa038', 'e88018 ffc040 fff2b0')]; FENTE = gam('0c0a0e 2c0a0a 7c160c c43c10')
    for y in range(y0, y1+1):
        for x in range(x0, x1+1):
            d = sorted((math.hypot(x-a, (y-b)*1.2)-t, n) for n, (a, b, t, _) in enumerate(G)); a, b, t, e = G[d[0][1]]; c = ((a-mx)/rx)**2*.9+((b-my)/ry)**2*.7+e; k = 3 if c < .12 else 2 if c < .34 else 1 if c < .62 else 0
            c2 = ((x-mx)/rx)**2*.9+((y-my)/ry)**2*.7; k2 = 3 if c2 < .14 else 2 if c2 < .4 else 1 if c2 < .75 else 0
            px[x, y] = FENTE[k2] if d[0][0] > -.35 else T[k][2 if x-a > -.6 and y-b < -.2 else 0 if y-b > .9 else 1]
    for x in range(x0, x1+1): px[x, y0] = NOIR[0]      # l'ombre du bord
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
def tabouret(x, y): g = groupe(); return [tour(x, y-4, 7, 9, ((7, 6), (9, 6)), CHENE, g=g)]+[pave(x+a, x+a+2, y-4+b, y-2+b, 0, 7, CHENE, axe='z', g=g) for a, b in ((-5, 0), (3, 0), (-1, -4))]
def forge(x, y, g=None):
    """la forge ouverte : un foyer de pierre à hauteur de table, un lit de braises, deux piliers, une hotte de brique jusqu'au plafond"""
    g = g or groupe(); c = y-26; L = [pave(x-31, x+31, c, y, 0, 13, PIERRE, 'maconne', g=g, h=7, l=15, graine=5), pave(x-33, x+33, c, y+1.5, 11, 14, PIERRE, 'maconne', g=g, h=20, l=22, graine=9, dt=0), pave(x-20, x+20, c+8, y-4, 13, 14.2, NOIR, 'uni', g=g, dt=-3)]
    L += [pave(x+a, x+a+7, c, c+9, 14, 38, PIERRE, 'maconne', g=g, h=8, l=9, graine=3+a % 5) for a in (-31, 24)]+[pave(x-31, x+31, c, c+1, 14, 38, CENDRE, 'maconne', g=g, h=7, l=13, dt=0)]
    L += [pave(x-34, x+34, c, c+12, 38, 43, FONCE, g=g, dt=1), taille([(1, 0, .75, x+30+43*.75), (-1, 0, .75, -x+30+43*.75), (0, 1, .25, c+9+43*.25), (0, -1, 0, -c), (0, 0, 1, 70), (0, 0, -1, -43)], BRIQUE, 'maconne', g, h=5, l=11, graine=6)]
    return L
# ─── le moulin ───
BLE = gam('8a5010 b87c1c dca02c f6cc50 fff0a8'); FARINE = gam('a89878 cdbf9e e8dcc0 f8f2e0 ffffff'); PATE = gam('a88454 ccac78 e8d0a0 f6e8c8 fffaf0'); VIANDE = gam('4a1010 7c201a b0402c d0705a f0b8a0')
def four(x, y, g=None):
    """un four à pain : un socle de pierre, une tablette, un dôme de briques, sa cheminée jusqu'au plafond ; la bouche se peint par-dessus (`bouche`)"""
    g = g or groupe(); c = y-13; return [pave(x-26, x+26, y-26, y, 0, 9, PIERRE, 'maconne', g=g, h=5, l=13, graine=5+x % 7), pave(x-28, x+28, y-26, y+2, 8, 11, PIERRE, 'maconne', g=g, h=30, l=19, graine=9, dt=0), pave(x-7, x+7, y-26, y-18, 11, 64, BRIQUE, 'maconne', g=groupe(), h=5, l=9, graine=6),
        tour(x, c, 11, 38, ((11, 24), (17, 23.6), (23, 21), (29, 16), (34, 9.5), (37, 4), (38, 1)), BRIQUE, 'briques', g=g, k_=.5, r=24, h=5, l=10, dt=1)]
def bouche(im, x, y):
    """la bouche du four : un arc de briques claires, le noir, les braises au fond des deux côtés ; y : le bas du trou"""
    px = im.load(); dans = lambda i, j, l, h, p: abs(i) <= l and j <= h and (j <= p or (i/(l+.4))**2+((j-p)/(h-p+.4))**2 <= 1)
    for j in range(0, 20):
        for i in range(-13, 14):
            if dans(i, j, 9, 14, 6):
                d = min(math.hypot(i-7.5, (j-1)*1.3), math.hypot(i+7.5, (j-1)*1.3)); px[x+i, y-j] = gam('0e090c 3a0e0a 7c1a0e d8541a ffb838')[4 if d < 1.2 else 3 if d < 2.5 else 2 if d < 4 else 1 if d < 6.5 else 0] if j else PIERRE[1]
            elif dans(i, j, 10, 15, 6): px[x+i, y-j] = BRIQUE[0]
            elif dans(i, j, 13, 18, 6):
                a = j if j <= 6 else 6+math.degrees(math.atan2(j-6, abs(i)))/90*18; k = int(a/3.2); px[x+i, y-j] = BRIQUE[0 if a/3.2 % 1 < .22 else 4 if (k+(i > 0)) % 3 == 0 else 3]
def pierre_tournante(tourne):
    """la pierre du dessus d'une petite meule, tournée de tant de degrés (ses rayons reviennent tous les 40)"""
    g = groupe(); return rends([tour(0, 0, 0, 5, ((0, 13), (4, 13), (5, 12.2)), PIERRE, 'sillons', g=g, k_=.64, dt=1, tourne=tourne, graine=4), tour(0, 0, 4, 5.2, ((0, 3.4), (99, 3.4)), NOIR, 'uni', g=g, k_=.64, dt=-2)], (36, 34, 18, 20))
def poste_meunier(x, y):
    """le poste du meunier, en U autour de lui (x, y : ses pieds) : à gauche une petite meule dans son bac de bois, sa goulotte et sa caisse à farine ; à droite le plan de travail ; derrière lui, une tablette qui relie les deux. La pierre du dessus se dessine à part : elle tourne"""
    g, q, t, c = groupe(), groupe(), groupe(), groupe(); m = x-30; H = 13
    dos = [pave(x-46, x+52, y-32, y-17, H-3, H, CHENE, lame=5, g=g), pave(x+15, x+52, y-17, y+3, H-3, H, CHENE, lame=5, g=g), pave(x+18, x+49, y-1, y+1, H-6, H-3, FONCE, g=g, dt=1)]+[pave(a, a+4, e, e+4, 0, H-3, CHENE, axe='z', g=g) for a, e in ((x+16, y-2), (x+47, y-2), (x-45, y-22), (x-14, y-22), (x+10, y-22))]
    return dos+[tour(m, y-7, 0, 9, ((0, 15.4), (99, 15.4)), CHENE, 'douves', g=q, k_=.64), tour(m, y-7, 9, 13, ((0, 14), (99, 14)), PIERRE, 'uni', g=groupe(), k_=.64, dt=-1), pave(m-4, m+4, y+1, y+6, 7, 9.4, FONCE, axe='y', g=t, dt=1), pave(m-2.6, m+2.6, y+1, y+6.4, 9, 9.8, FARINE, 'uni', g=t)]+[pave(m-8, m+8, y+6, y+13, 0, 6, CHENE, lame=3, g=c), pave(m-6.4, m+6.4, y+7.4, y+11.4, 5.6, 6.6, FARINE, 'uni', g=c)]
def vanne(x0, x1, y):
    """la vanne du moulin, fermée : deux poteaux, une planche ferrée qu'on lève par sa barre crantée (`crans`)"""
    g, p, r = groupe(), groupe(), groupe(); m = (x0+x1)/2; return [pave(a, a+5, y, y+5, 0, 47, FONCE, axe='z', g=g, dt=1) for a in (x0-5, x1)]+[pave(x0-7, x1+7, y, y+7, 44, 49, FONCE, g=g, dt=1), pave(x0, x1, y, y+3, 0, 36, CHENE, lame=6, g=p)]+[pave(a, a+3, y, y+4, 0, 36, FORGE, 'uni', g=p, dt=1) for a in (x0+4, x1-7)]+[pave(m-3, m+3, y, y+8, 22, 58, FORGE, 'uni', g=r, dt=1)]
def crans(im, x, y): [im.putpixel((x+i, y+8-z), FORGE[0]) for z in range(25, 55, 4) for i in (-1, 0)]
def bassin(x0, x1, y0, y1, bord=8, h=6):
    """un bassin de pierre contre le mur : une margelle de blocs taillés, l'eau dedans (`eau_calme` la peint)"""
    r = random.Random(4); g = groupe(); L = [pave(x0, x1, y0, y1, 0, 1, ONDE, 'uni', g=groupe())]
    def bloc(a, b, c, e): L.append(pave(a, b, c, e, 0, h, PIERRE, 'pierre', g=g, dt=r.choice((0, 0, 1)), graine=len(L)))
    def rang(a, b, pose):
        while a < b: l = r.randint(14, 22); l = b-a if b-a-l < 10 else l; pose(a, a+l); a += l
    rang(y0, y1+bord, lambda a, b: bloc(x1, x1+bord, a+.5, b-.5)); rang(x0, x1, lambda a, b: bloc(a+.5, b-.5, y1, y1+bord)); L += [pave(x1+.4, x1+bord-.4, y0, y1+bord-.4, 0, h-1, PIERRE, 'uni', g=g, dt=-3), pave(x0, x1+1, y1+.4, y1+bord-.4, 0, h-1, PIERRE, 'uni', g=g, dt=-3)]; return L
def eau_calme(im, eau, E, x0, y0):
    """l'eau du bassin, immobile : celle de la pêche (`eau`, ses couleurs E), à l'ombre de la margelle à droite et de la vanne au fond, un filet clair le long de la pierre"""
    a = np.array(im)[..., :3]; m = np.zeros(a.shape[:2], bool)
    for c in ONDE: m |= (a == np.array(c[:3])).all(-1)
    m[:, x0+eau.width:] = False; px = im.load(); seul = m & ~np.roll(m, 1, 1) & ~np.roll(m, -1, 1); m &= ~seul; [px.__setitem__((int(x), int(y)), (0, 0, 0, 255)) for y, x in np.argwhere(seul)]; q = eau.load(); T = [c[:3] for c in E]
    for y, x in np.argwhere(m):
        if not (0 <= x-x0 < eau.width and 0 <= y-y0 < eau.height): continue
        k = T.index(q[int(x-x0), int(y-y0)][:3]); d = eau.width-1-(x-x0); ombre = d < 5+(math.sin(y*.21)+math.sin(y*.09) > .5) or y-y0 < 7+(x % 7 > 3); px[int(x), int(y)] = E[max(0, min(k, 2)-1) if ombre else k]
        if not m[y+1, x] and x % 9 < 6: px[int(x), int(y)] = E[3]
def table(x0, x1, y, p=20, H=13):
    """une table de travail solide"""
    g = groupe(); c = y-p; return [pave(x0, x1, c, y, H-3, H, CHENE, lame=5, g=g), pave(x0+3, x1-3, y-4, y-2, H-6, H-3, FONCE, g=g, dt=1)]+[pave(q, q+4, e, e+4, 0, H-3, CHENE, axe='z', g=g) for q in (x0+2, x1-6) for e in (c+1, y-5)]
def petrin(x, y, l=62):
    """le pétrin : une auge de bois qui s'évase, sur deux pieds ; la pâte se peint dedans (`pate`)"""
    g = groupe(); c = y-10; p = .3; return [pave(x+a-2, x+a+2, y-16+e, y-13+e, 0, 7, FONCE, axe='z', g=g, dt=1) for a in (-l/2+8, l/2-8) for e in (0, 11)]+[pave(x-l/2+7, x+l/2-7, y-5, y-3, 2, 4, FONCE, g=g, dt=1)]+[taille([(1, 0, -p, x+l/2-3-6*p), (-1, 0, -p, -x+l/2-3-6*p), (0, 1, -p, c+6-6*p), (0, -1, -p, -c+6-6*p), (0, 0, 1, 15), (0, 0, -1, -6)], CHENE, 'bois', g, lame=5), pave(x-l/2+2, x+l/2-2, c-6.6, c+6.8, 14.4, 15.2, CHENE, 'uni', g=g, dt=-3)]
def bol(x, y, z):
    """un bol de farine"""
    g = groupe(); return [tour(x, y, z, z+5, ((z, 2.6), (z+2, 4.6), (z+5, 5.4)), TERRE, 'uni', g=g, dt=1), tour(x, y, z+5, z+6, ((z+5, 4), (z+6, 2.6)), FARINE, 'uni', g=g)]
def metier(x, y, l=15, h=37):
    """le métier à tisser, debout : deux montants sur leurs pieds, une ensouple en haut d'où descendent les fils, une en bas où la toile commence (les fils et la toile : `tissage.py`)"""
    g = groupe(); e = groupe(); L = []
    for s in (-1, 1): L += [pave(x+s*l-3, x+s*l+3, y-9, y+4, 0, 4, FONCE, axe='y', g=g, dt=1), pave(x+s*l-2, x+s*l+2, y-5, y-1, 4, h+4, CHENE, axe='z', g=g)]
    return L+[rondin(x-l-3, x+l+3, y-3, h, 3, CHENE, g=e, dt=-1), rondin(x-l+2, x+l-2, y-3, 7, 3, CHENE, g=e, dt=-1)]+[rondin(x+s*(l+2.5)-1.5, x+s*(l+2.5)+1.5, y-3, h, 3.8, FONCE, g=e, dt=1) for s in (-1, 1)]
def poste_tisserand(x, y):
    """le poste du tisserand (x, y : ses pieds) : à gauche son métier, à droite l'établi où il coud, derrière lui une tablette qui relie les deux"""
    g = groupe(); H = 13
    return metier(x-33, y)+[pave(x-14, x+52, y-32, y-17, H-3, H, CHENE, lame=5, g=g), pave(x+15, x+52, y-17, y+3, H-3, H, CHENE, lame=5, g=g), pave(x+18, x+49, y-1, y+1, H-6, H-3, FONCE, g=g, dt=1)]+[pave(a, a+4, e, e+4, 0, H-3, CHENE, axe='z', g=g) for a, e in ((x+16, y-2), (x+47, y-2), (x-13, y-22), (x+10, y-22))]
def cheminee(x, y, hotte=PIERRE):
    """une cheminée de montagne : tout en pierre, une poutre pour linteau, la hotte jusqu'au plafond ; les bûches et les braises dedans (`braises`)"""
    g = groupe(); c = y-24; b = groupe(); return [pave(x-34, x+34, c, y+2, 0, 4, PIERRE, 'maconne', g=g, h=30, l=17, graine=5), pave(x-30, x+30, c, c+1, 4, 34, CENDRE, 'maconne', g=g, h=7, l=13)]+[pave(x+a, x+a+13, c, y-4, 4, 34, PIERRE, 'maconne', g=g, h=7, l=12, graine=3+a % 5) for a in (-31, 18)]+[pave(x-35, x+35, c, y-2, 34, 40, FONCE, g=groupe(), dt=1),
        taille([(1, 0, .6, x+31+40*.6), (-1, 0, .6, -x+31+40*.6), (0, 1, .3, y-5+40*.3), (0, -1, 0, -c), (0, 0, 1, 70), (0, 0, -1, -40)], hotte, 'maconne', g, **(dict(h=7, l=14) if hotte is PIERRE else dict(h=5, l=11)), graine=6)]+[rondin(x-13, x+12, y-10, 7, 2.8, FONCE, g=b), rondin(x-10, x+14, y-15, 8, 2.8, FONCE, g=b)]
# ─── la taverne ───
MOUSSE = gam('b8a07c dccaa4 f4ead0 fffaf0 ffffff'); BIERE = gam('6a3808 a86410 d89020 f4bc3c ffe48c')
def foudre(x, y, r=15, p=20, z=5):
    """un gros tonneau couché contre le mur, le bout vers nous : le fond en planches, deux cercles de fer, sa cannelle de bois ; sur son chantier"""
    g, e = groupe(), groupe(); Z = z+r; L = [pave(x-r+2, x+r-2, y-p, y-1, 0, z+3, FONCE, axe='x', g=e, dt=1), pave(x-r+1, x-r+6, y-p, y, 0, z+6, FONCE, axe='z', g=e, dt=1), pave(x+r-6, x+r-1, y-p, y, 0, z+6, FONCE, axe='z', g=e, dt=1)]
    L += [dict(f='buche', x=x, z=Z, r=r-.8*k, y0=a, y1=b, m=m, t='uni' if m is FER else 'bout', g=g, dt=d) for k, a, b, m, d in ((0, y-p, y-3, CHENE, 0), (-.8, y-6, y-3.4, FER, 0), (-.8, y-p+5, y-p+8, FER, 0), (2.4, y-3, y-2.4, CHENE, 1))]
    return L+[pave(x-1.6, x+1.6, y-3, y+3, z+5, z+8, OR, 'uni', g=(q := groupe()), dt=-1), pave(x-.8, x+.8, y+1, y+2.6, z+8, z+11, OR, 'uni', g=q, dt=0)]
def tonneau_couche(x0, x1, y, z, r=9, g=None):
    """un tonneau couché en travers, ventru, quatre cercles de fer"""
    g = g or groupe(); l = x1-x0; L = [rondin(x0+l*a, x0+l*b, y, z, r-e, CHENE, 'bois', g=g, lame=4) for a, b, e in ((0, .12, 1.6), (.12, .3, .7), (.3, .7, 0), (.7, .88, .7), (.88, 1, 1.6))]
    return L+[rondin(x0+l*a-1.2, x0+l*a+1.2, y, z, r-e+.7, FER, 'uni', g=g, dt=-1) for a, e in ((.06, 1.5), (.24, .7), (.76, .7), (.94, 1.5))]
def poste_tavernier(x, y):
    """le poste du tavernier (x, y : ses pieds) : un tonneau couché sur son chantier, à hauteur de main, et devant sa bonde une tablette où attend la chope"""
    g = groupe(); L = [pave(x+14, x+62, y-15, y-1, 7, 10, CHENE, lame=5, g=g), pave(x+18, x+59, y-3, y-1.4, 3, 7, FONCE, g=g, dt=1)]+[pave(a, a+4, e, e+4, 0, 7, CHENE, axe='z', g=g) for a in (x+15, x+57) for e in (y-14, y-5)]
    e = groupe(); L += [pave(a, a+4, y-14, y-2, 10, 14, FONCE, axe='y', g=e, dt=1) for a in (x+34, x+52)]
    return L+tonneau_couche(x+30, x+61, y-8, 21)
def banc(x0, x1, y, p=8, h=6):
    g = groupe(); return [pave(x0, x1, y-p, y, h-2.4, h, CHENE, lame=4, g=g)]+[pave(a, a+3, y-p+1, y-1, 0, h-2.4, FONCE, axe='z', g=g, dt=1) for a in (x0+3, x1-6)]
def lit(x, y, T, w=26, l=46, occupe=0):
    """un lit (x : son milieu, y : son pied, vers nous) : un cadre de bois, un matelas de toile, l'oreiller, une couverture de laine rabattue ; occupe : la bosse de celui qui dort (sa tête : `gestes.dort`)"""
    g, m, c = groupe(), groupe(), groupe(); a, b = x-w/2, x+w/2; e = y-l; L = [pave(a, b, e, e+3, 0, 19, CHENE, axe='z', g=g, lame=5), pave(a-1, b+1, e-.6, e+3.6, 19, 21.4, CHENE, g=g), pave(a, b, y-3, y, 0, 11, CHENE, g=g, lame=5), pave(a, b, e+3, y-3, 1.5, 6, CHENE, g=g)]+[pave(q, q+3.4, y-3.4, y+.6, 0, 13, FONCE, axe='z', g=g, dt=1) for q in (a-.6, b-2.8)]
    return L+[pave(a+1, b-1, e+3, y-3, 6, 9, TOILE, 'uni', g=m, dt=1), taille([(1, 0, .3, x+w/2-4+9*.3), (-1, 0, .3, -x+w/2-4+9*.3), (0, 1, .4, e+13+9*.4), (0, -1, .4, -e-4.4+9*.4), (0, 0, 1, 12), (0, 0, -1, -8)], MOUSSE, 'uni', groupe(), dt=0)]+[pave(a, b, e+19, y-2.6, 6, 10.6, T, 'laine', g=c), pave(a-.4, b+.4, e+16, e+20.5, 6, 11.6, MOUSSE, 'uni', g=c, dt=-1)]+([taille([(1, 0, .7, x+5.5+13*.7), (-1, 0, .7, -x+5.5+13*.7), (0, 1, .7, y-8+13*.7), (0, -1, .7, -e-19+13*.7), (0, 0, 1, 14), (0, 0, -1, -10)], T, 'laine', c)] if occupe else [])
def couverture(w, h, T, A, g=0):
    """une couverture tissée, à plat : deux raies en haut et en bas, une frise de losanges au milieu ; elle tombe un peu sur les côtés, la lumière vient de droite"""
    Y, X = np.mgrid[:h, :w]; c = w//2; v = Y-np.round(1.4*np.abs((X-c)/c)**4).astype(int); mi = h//2; P = max(7, w//3); d = np.abs((X-c+P//2+P*9) % P-P//2)+np.abs(v-mi)
    bord = np.round(w*.7+1.2*np.sin(Y*.7+g)).astype(int); k = np.full((h, w), 2)+(X >= bord)-(X < 3+(np.sin(Y*.9+g) > .3)); fond = np.abs(v-mi) <= 4; k[fond] -= 1; r = random.Random(w*7+h+g)
    for _ in range(w*h//22):      # le fil : de courts tirets, dans le sens de la trame
        x, y, l = r.randrange(w), r.randrange(h), r.randint(2, 4); k[y, x:x+l] += np.where(fond[y, x:x+l], 0, r.choice((-1, -1, 1)))
    for x0, y0, l, q in ((int(w*.8), 1, mi-6, -1), (int(w*.2), mi+6, h-mi-7, 1), (int(w*.62), mi+6, h-mi-7, -1)):      # les plis, courts, hors de la frise
        for i in range(max(0, l)): x = x0+q*(i//2); k[y0+i, x] = 1; k[y0+i, x+1] = 3
    acc = (np.abs(v-mi) == 5) | (v == 1) | (v == h-3) | (fond & (d <= 3) & (d != 1)); t, a = (np.array([q[:3] for q in Z]) for Z in (T, A)); j = np.clip(np.where(X >= bord, 3, np.where(X < 3, 1, 2)), 0, 4); k[h-1] = 1; k = np.clip(k, 0, 4)
    im = np.zeros((h, w, 4), np.uint8); im[..., :3] = np.where(acc[..., None], a[j], t[k]); im[..., 3] = 255; return Image.fromarray(im)
def tisse(im, x, y, T, A, w=26, l=46, g=0):
    """la couverture tissée, peinte sur un lit déjà posé (`lit`, aux mêmes mesures)"""
    im.alpha_composite(couverture(w, l-26, T, A, g), (round(x-w/2), y-l+10)); return im
def ardoise(x, y, z, w=40, h=26):
    """l'ardoise de la taverne, au mur : le cadre, la pierre noire (la craie se peint par-dessus : `craie`)"""
    g = groupe(); return [pave(x-w/2-2.4, x+w/2+2.4, y, y+2.4, z-2.4, z+h+2.4, CHENE, g=g, dt=0), pave(x-w/2, x+w/2, y, y+2.8, z, z+h, ARDOISE, 'uni', g=g, dt=0), pave(x-w/2-1, x+w/2+1, y, y+5, z-4, z-2, CHENE, g=g, dt=1)]
ARDOISE = gam('14181c 262e32 38444a 4c5a60 74868c')
def craie(im, x, y, w=40, h=26):
    """les petites commandes à la craie : un signe, un trait, des bâtonnets ; x, y : le coin en haut à gauche"""
    px = im.load(); r = random.Random(x); C = [gam('e8ece4')[0], gam('a8b0ac')[0], gam('f0c860')[0]]
    for k in range((h-4)//6):
        v = y+4+k*6; u = x+4
        for j, l in enumerate((('.#.', '###', '#.#'), ('#.#', '.#.', '#.#'), ('##.', '#.#', '##.'), ('.##', '##.', '.##'))[k % 4]):
            for i, c in enumerate(l): c == '#' and px.__setitem__((u+i, v+j), C[2])
        u += 6; n = r.randint(9, 14); [px.__setitem__((u+i, v+1+(i % 5 == 3)), C[i % 6 == 5]) for i in range(n) if i % 7 != 6]; [px.__setitem__((x+w-5-i*2, v+j), C[0]) for i in range(r.randint(1, 4)) for j in range(3)]
def poele(x, y, tuyau=60):
    """le poêle d'un navire : un foyer de briques sur sa dalle, une plaque de fer, une porte ouverte sur les braises (`braises(im, x-9, x+8, y-14, y-8)`), un tuyau qui monte au plafond"""
    g = groupe(); f = groupe(); L = [pave(x-26, x+26, y-26, y+4, 0, 2.4, PIERRE, 'maconne', h=8, l=17, g=(d := groupe()), dt=1), pave(x-20, x+20, y-23, y, 2.4, 26, BRIQUE, 'maconne', h=4, l=9, g=g), pave(x-22, x+22, y-25, y+1.6, 26, 29, FER, 'fer', g=f, dt=-1)]
    L += [pave(x-12, x+12, y, y+1, 5, 19, FER, 'fer', g=(q := groupe()), dt=-1), pave(x-9.4, x+9.4, y, y+1.6, 7, 16.6, NOIR, 'uni', g=q, dt=-1), pave(x+12, x+14, y-1, y+11, 5, 19, FER, 'fer', g=groupe(), dt=0)]
    return L+[tour(x, y-15, 29, 29+tuyau, ((0, 5), (99, 5)), FER, 'uni', g=(t := groupe()), k_=.6, dt=-1), *(tour(x, y-15, z, z+2.4, ((0, 6), (9, 6)), FER, 'uni', g=t, k_=.6, dt=0) for z in (29, 48, 67))]
def ancre(x, y):
    """une ancre appuyée debout, deux pattes et un anneau"""
    g = groupe(); L = [pave(x-1.8, x+1.8, y-3, y, 3, 34, FER, 'fer', g=g), pave(x-9, x+9, y-3.4, y+.4, 26, 29.4, FONCE, axe='x', g=groupe(), dt=1)]
    P = lambda c, d, r: penche(np.array(c), d, ry=r, m=FER, t='fer', g=g)
    return L+[P((x+s*a, y-1.5, z), (l, 3.4, 4), s*r) for s in (-1, 1) for a, z, l, r in ((5, 4.2, 11, -22), (12, 9.4, 9, -55))]+[P((x+s*13.6, y-1.5, 14), (6, 3.4, 5), 0) for s in (-1, 1)]+[P((x+4*math.cos(a), y-1.5, 37+4*math.sin(a)), (3.4, 2.4, 1.8), 90-math.degrees(a)) for a in np.arange(0, 6.2, math.pi/4)]
CORDE = gam('5a4420 8a6c38 b89858 d8bc80 f0dcac')
def glene(x, y, r=11, n=3):
    """un gros cordage lové, posé par terre"""
    g = groupe(); return [tour(x, y-r*.62, 3.4*k, 3.4*k+3.4, ((0, r-.8*(k == n-1)), (9, r-.8*(k == n-1))), CORDE, 'uni', g=g, k_=.62, creux=(k == n-1)*.45, dt=lambda X, Y: np.where(np.floor(X*1.1+Y*1.3).astype(int) % 4 == 0, -1, 0)) for k in range(n)]
# ─── l'herboristerie ───
CUIVRE = gam('4a1c0c 7e3818 b45c2c dc8a50 f8c89c'); POTION = gam('0c4a34 148058 24b87c 6ce8a8 d8ffe4'); ARGILE = gam('48200e 743618 9c5028 c07040 e09c6c'); FEUILLE = gam('1c4a1e 357a28 5cac38 94d454 d0f090')
BILLOT = gam('6a4a2a 9a7044 c49a64 e0bc88 f4dcb4')
def poste_herboriste(x, y):
    """le poste de l'herboriste (x, y : ses pieds) : une table, le billot où il hache, la bassine de cuivre sur son trépied"""
    X = x+48; c = y-11; L = table(x+12, x+64, y-1, 19, 12); g = groupe(); L += [pave(x+15, x+34, y-17.6, y-4, 12, 15, BILLOT, 'bois', axe='x', lame=5, g=g)]
    g, e = groupe(), groupe(); L += [pave(X+a-1, X+a+1, c+b-1, c+b+1, 12, 15, FER, 'uni', g=e, dt=-1) for a, b in ((-8, 3), (8, 3), (0, 5))]
    return L+[tour(X, c, 15, 25, ((15, 7.4), (18, 9.6), (25, 10.4)), CUIVRE, 'uni', g=g, dt=lambda A, B: np.where(R_grain(A, B), 1, 0)), tour(X, c, 23.6, 25.4, ((0, 11.2), (99, 11.2)), CUIVRE, 'uni', g=g, dt=1), tour(X, c, 25.4, 25.6, ((0, 9.6), (99, 9.6)), POTION, 'uni', g=groupe(), dt=0)]
def R_grain(A, B): u, v = np.floor(A).astype(int), np.floor(B).astype(int); return ((u*7+v*13) % 11 == 0) & (v % 2 == 0)      # le cuivre martelé
def tole(u, v):
    """des feuilles de cuivre roulées et emboîtées : tous les 9 pixels un joint sombre, son bord au jour, deux rivets ; le métal chauffé, plus foncé par endroits ; (u, v) : le sens du tuyau à l'écran"""
    def f(A, B): p = A*u+B*v; q = A*v-B*u; k = np.mod(p, 9); return np.where(k < 1, -2, np.where(k < 2.2, 1, np.where((k >= 3) & (k < 4) & (np.mod(np.floor(q), 3) == 0), -1, np.where((k > 5) & (np.mod(np.floor(p/9)*7+np.floor(q*.5)*3, 5) < 2), -1, 0))))
    return f
def alambic(x, y):
    """l'alambic : une chaudière de cuivre sur son foyer de briques, le chapeau, le col qui descend dans le serpentin (un tonneau d'eau), la fiole qui reçoit (`braises(im, x-7, x+6, y-9, y-4)`)"""
    c = y-15; g, q, f = groupe(), groupe(), groupe(); L = [pave(x-21, x+21, y-30, y, 0, 15, BRIQUE, 'maconne', h=4, l=9, g=f), pave(x-22, x+22, y-31, y+1, 15, 17, PIERRE, 'maconne', h=9, l=15, g=groupe(), dt=1), pave(x-8, x+8, y, y+.8, 2, 11, NOIR, 'uni', g=groupe(), dt=-1)]
    L += [tour(x, c, 17, 46, ((17, 13), (22, 17), (32, 17.4), (40, 13), (46, 7)), CUIVRE, 'uni', g=g, dt=lambda A, B: np.where(R_grain(A, B), 1, 0)), *(tour(x, c, a, a+2, ((0, r), (99, r)), CUIVRE, 'uni', g=g, dt=1) for a, r in ((26, 18.2), (39, 14.2))), tour(x, c, 46, 60, ((46, 6), (50, 8.4), (55, 8), (60, 3)), CUIVRE, 'uni', g=q), tour(x, c, 45, 47.4, ((0, 8), (99, 8)), LAITON, 'uni', g=q)]
    h = groupe(); L += [rondin(x+4, x+27, c+4, 60, 3, CUIVRE, 'uni', g=h, dt=tole(1, 0)), tour(x+27, c+4, 56.4, 63.6, ((56.4, 1.8), (58.2, 3.4), (61.8, 3.4), (63.6, 1.8)), CUIVRE, 'uni', g=h, k_=1, dt=1), penche(np.array((x+36., c+4, 43.4)), (5.6, 5.6, 38), ry=-28, m=CUIVRE, t='uni', g=h, dt=tole(1, 0))]
    L += [penche(np.array((x+36.+math.sin(math.radians(28))*q, c+4.4, 43.4-math.cos(math.radians(28))*q)), (6.8, 5.8, 2.6), ry=-28, m=LAITON, t='uni', g=groupe(), dt=0) for q in (-9, 7)]      # le col : le tuyau, son coude, la descente jusqu'au serpentin
    L += [rondin(x+8, x+10.6, c+4, 60, 3.3, LAITON, 'uni', g=groupe()), tour(x+45, c+4.6, 27, 29.4, ((27, 4.2), (29.4, 4.2)), LAITON, 'uni', g=groupe(), k_=.7)]
    X = x+46; L += tonneau(X, y-3, None, 12, 27)+[pave(X-1.4, X+1.4, y-4, y+3, 7, 9.6, LAITON, 'uni', g=groupe())]
    return L
LAITON = gam('4a2c08 7e5010 b07c20 d8a840 f8dc8c')
def jardiniere(x0, x1, y):
    """un bac de bois plein de terre ; les plantes se peignent dessus (`plants`)"""
    g = groupe(); return [pave(x0, x1, y-13, y, 0, 11, CHENE, lame=5, g=g), pave(x0+2, x1-2, y-11, y-2, 11, 11.2, ARGILE, 'uni', g=groupe(), dt=lambda A, B: -2+(np.floor(A*.7+B*1.7).astype(int) % 3 == 0))]+[pave(a, a+3, y-13.6, y+.6, 0, 12.4, FONCE, axe='z', g=g, dt=1) for a in (x0-1, x1-2)]
def plants(im, x0, x1, y, g=0):
    """les herbes du bac, les mêmes que dans les bois : l'ail des ours et le lin, en jeunes pousses (`cueillette.py`) ; y : la terre, à l'écran"""
    import cueillette as C, moisson as MO; n = max(2, round((x1-x0-6)/13)); MO.rang(im, [(round(x0+3+(k+.5)*(x1-x0-6)/n), y+k % 2*2-1, C.touffe('pousse', 0, g+k, ('ail', 'lin')[(k+g) % 2])) for k in sorted(range(n), key=lambda k: k % 2)])
def bouquet_sec(im, x, y, g=0):
    """un bouquet pendu la tête en bas, lié d'une ficelle ; (x, y) : son attache"""
    import cueillette as C, moisson as MO; P = {(i, -j): c for (i, j), c in C.bouquet(0, g, ('ail', 'lin')[g % 2]).items()}; P = {(i, j): c for (i, j), c in P.items() if j > -4}; h = min(j for _, j in P); P = {(i, j-h): c for (i, j), c in P.items()}
    MO.rang(im, [(x, y, P)]); px = im.load(); [px.__setitem__((x+i, y+j-h), CORDE[3 if (i+j) % 2 else 1]) for i in range(-2, 3) for j in (-1, 0) if px[x+i, y+j-h] != N]
# ─── la maison ───
def vaisselier(x, y, w=46):
    """un vaisselier : deux portes en bas, deux étagères en haut, des assiettes debout et des bols"""
    g, q = groupe(), groupe(); a, b = x-w/2, x+w/2; L = [pave(a, b, y-13, y, 0, 19, CHENE, axe='z', lame=6, g=g, dt=-1), pave(a-1.4, b+1.4, y-14, y+1.4, 19, 21.4, CHENE, g=groupe(), dt=1), pave(a+1, b-1, y-13, y-10, 21, 52, FONCE, 'bois', g=q, dt=0)]
    L += [pave(c, c+2.6, y-13, y-7, 21, 52, CHENE, axe='z', g=q, dt=1) for c in (a+.4, b-3)]+[pave(a-1, b+1, y-14, y-7, 52, 54.6, CHENE, g=groupe(), dt=1), pave(a+2, b-2, y-13, y-7, 35, 37, CHENE, g=q, dt=1)]
    for c in (a+3, x+1.4): L += clous([pave(c, c+w/2-4.4, y, y+.8, 3, 16.4, CHENE, axe='z', lame=9, g=(e := groupe()), dt=0)], (c+(w/2-7 if c < x else 2), y+1, 10.4))
    for k in range(3): u = a+9.4+k*(w-19)/2; L += [taille([(0, 1, .2, y-8+39*.2), (0, -1, -.2, -y+9.4-39*.2), *[(math.cos(math.radians(t)), 0, math.sin(math.radians(t)), u*math.cos(math.radians(t))+42.4*math.sin(math.radians(t))+5) for t in np.arange(0, 360, 30)]], FAIENCE, 'uni', groupe(), dt=0)]
    return L+[tour(u, y-6, 21.4, 26.4, ((21, 2.6), (26, 4.6)), T, 'uni', g=groupe(), k_=.6, creux=.6) for u, T in ((x-13, ARGILE), (x-2, FAIENCE), (x+11, ARGILE))]
FAIENCE = gam('7c8c98 a8b8c0 d4dee0 eef4f4 ffffff')
def tapis_rond(im, sol, x, y, T=None, r=26):
    """un tapis de laine tressé, en anneaux ; on marche dessus : pas de contour noir"""
    T = T or (CUIR, TOILE, FONCE); px = im.load()
    for j in range(-r, r+1):
        for i in range(-r-1, r+2):
            d = math.hypot(i, j/.66)
            if d > r or not (0 <= x+i < im.width and 0 <= y+j < im.height) or not sol[y+j, x+i]: continue
            n = int(d/4.4); a = math.atan2(j, i)*max(d, 1); P = T[n % len(T)]; px[x+i, y+j] = P[1 if d > r-1.3 or d/4.4-n < .24 else 3 if int(a/2.6+n) % 2 and i-j > -r*.4 else 2]
def toison(im, sol, x, y):
    """une peau de mouton par terre, devant le feu : quatre pattes, des boucles de laine, sans contour noir"""
    px = im.load(); T = LAINE_; C = R_.cellules(31, 60, 40, 5, .5)+R_.cellules(32, 60, 40, 3, .5)*.6; m = np.zeros((40, 60), bool)
    for j in range(40):
        for i in range(60):
            u, v = i-30, (j-20)/.64; m[j, i] = (u/19)**2+(v/15)**2 < 1+.1*math.sin(math.atan2(v, u)*9) or any(math.hypot((u-a), (v-b)) < 5.4 for a, b in ((-17, -13), (17, -13), (-18, 13), (18, 13), (0, -17)))
    for j, i in np.argwhere(m):
        if 0 <= x+i-30 < im.width and 0 <= y+j-20 < im.height and sol[y+j-20, x+i-30]: vu = lambda a, b: 0 <= j+b < 40 and 0 <= i+a < 60 and m[j+b, i+a]; px[int(x+i-30), int(y+j-20)] = T[0 if not vu(0, 1) else 1 if not vu(-1, 0) else max(1, min(4, 3+(C[j, i] > .5)-(C[j, i] < -.35)-(C[j, i] < -.95)))]
def filet(im, x0, x1, y):
    """un filet de pêche pendu au mur : ses mailles, ses flotteurs de liège, un poisson séché ne s'y voit pas"""
    px = im.load(); n = x1-x0; pt = lambda x, y, c: px.__setitem__((round(x), round(y)), c)
    bas = lambda i: 25+7*math.sin(math.pi*(i/n*2 % 1))-3*(i/n)
    for i in range(n+1):
        h = 4*math.sin(math.pi*(i/n*2 % 1))
        for j in range(int(h), int(bas(i))):
            if (i+j) % 6 == 0 or (i-j) % 6 == 0: pt(x0+i, y+j, CORDE[2 if (i+j) % 12 else 3])
        pt(x0+i, y+h, CORDE[4]); pt(x0+i, y+h+1, CORDE[1]); pt(x0+i, y+bas(i), CORDE[1]); pt(x0+i, y+bas(i)-1, CORDE[3])
    for k in range(5):
        u = round(x0+n*(k+.5)/5); v = round(y+bas(n*(k+.5)/5))
        for (i, j), c in grille(('.kkk.', 'kbcdk', 'kbccK', 'kabck', '.kkk.'), dict(a=CUIR[1], b=CUIR[2], c=CUIR[3], d=CUIR[4], K=N)).items(): pt(u+i, v+j+2, c)
def couronne(im, x, y, r=9):
    """une couronne d'épis de blé, liée d'un ruban, au mur"""
    px = im.load(); S = {}
    for a in np.arange(0, 360, 3):
        t = math.radians(a)
        for d in (-2, -1, 0, 1, 2): q = r+d; S[round(x+q*math.cos(t)), round(y+q*math.sin(t))] = BLE[min(4, max(0, 2+(math.cos(t)-math.sin(t) > .2)+(d == 1)-(d == -2)-(int(a/3)+d) % 3))]
    for i, j, c in ((-2, 0, 2), (-1, 1, 3), (0, 1, 1), (1, 1, 3), (2, 0, 2), (-2, 2, 2), (2, 2, 2), (-3, 1, 1), (3, 1, 3), (-2, 3, 1), (2, 3, 2), (0, 0, 3)): S[x+i, y+r+j] = ROUGE_[c]
    for p in S: [px.__setitem__(v, N) for v in ((p[0]+1, p[1]), (p[0]-1, p[1]), (p[0], p[1]+1), (p[0], p[1]-1)) if v not in S]
    [px.__setitem__(p, c) for p, c in S.items()]
ROUGE_ = gam('1c4a1e 2c6e2c 3c8c3a 6cb850')
# ─── la caserne et le cachot ───
def barreaux(x0, x1, y, h=46, porte=None):
    """une grille de fer face à nous (y : son pied) : des barreaux ronds entre trois traverses ; porte : (x0, x1) du portillon, son cadre et sa serrure"""
    g = groupe(); n = round((x1-x0)/7); L = [pave(x0+(x1-x0)*k/n-1, x0+(x1-x0)*k/n+1, y-2, y, 0, h, FER, 'uni', g=g, dt=0) for k in range(n+1)]+[pave(x0-1, x1+1, y-2.6, y+.6, z, z+3, FER, 'uni', g=g, dt=-1) for z in (1, h-4)]
    if porte:
        a, b = porte; q = groupe(); L += [pave(c-2, c+2, y-3, y+1, 0, h+2, FER, 'fer', g=q, dt=-1) for c in (a, b)]+[pave(a-2, b+2, y-3, y+1, h-1, h+3, FER, 'fer', g=q, dt=-1), pave(a, b, y-2.8, y+.8, 20, 23, FER, 'uni', g=q, dt=-1), pave(b-9, b-2, y-2, y+2, 16, 26, OR, 'uni', g=groupe(), dt=-1), pave(b-6.4, b-4.6, y, y+2.4, 19, 23, NOIR, 'uni', g=groupe())]
    return L
def barreaux_cote(x, y0, y1, h=46):
    """la même grille, vue par la tranche"""
    g = groupe(); n = max(1, round((y1-y0)/7)); return [pave(x-1, x+1, y0+(y1-y0-2)*k/n, y0+(y1-y0-2)*k/n+2, 0, h, FER, 'uni', g=g) for k in range(n+1)]+[pave(x-1.6, x+1.6, y0, y1, h-3, h, FER, 'uni', g=g, dt=lambda A, B: np.where(np.floor(B).astype(int) % 7 < 2, 0, -2))]
def armoiries(x, y, z, T, A_, c=1.):
    """l'écu du royaume au mur, deux épées croisées derrière : l'emblème de la garde (T : la couleur, A_ : l'accent)"""
    g, q = groupe(), groupe(); L = []
    for s in (-1, 1): L += [penche(np.array((x, y+1, z)), (2.6, 1.4, 40), ry=s*48, m=ACIER_, t='uni', g=(e := groupe())), penche(np.array((x-s*13.4, y+1.6, z-12)), (9, 2, 2.4), ry=s*48, m=OR, t='uni', g=e), penche(np.array((x-s*17.4, y+1.6, z-15.6)), (2.4, 2, 7), ry=s*48, m=CUIR, t='uni', g=e)]
    E = lambda r, a, b: [(0, 1, 0, y+b), (0, -1, 0, -y-a), (0, 0, 1, z+11+r), (1, 0, 0, x+9+r), (-1, 0, 0, -x+9+r), (.8, 0, -.6, x*.8-z*.6+8.4+r), (-.8, 0, -.6, -x*.8-z*.6+8.4+r)]
    return L+[taille(E(1.6, 2, 3.6), OR, 'uni', g, dt=1), taille(E(0, 2, 4), T, 'uni', q, dt=1), taille(E(0, 2, 4.2)+[(1, 0, 0, x+2.4), (-1, 0, 0, -x+2.4)], A_, 'uni', q, dt=1), taille(E(0, 2, 4.2)+[(0, 0, 1, z+5), (0, 0, -1, -z)], A_, 'uni', q, dt=1)]
# ─── l'étage ───
def escalier(x, y, stade=1, w=34, n=8):
    """l'escalier, contre le mur du fond : il monte vers le fond, jusqu'à un passage dans le mur (y : le pied du mur) ; l'étage s'arrange avec `Salle.descente`"""
    m, t = (CHENE, 'bois') if stade < 3 else (PIERRE, 'maconne'); a, b = x-w/2, x+w/2; L = [pave(a-1, b+1, y-1, y+.8, 34, 63, NOIR, 'uni', g=groupe(), dt=-2, sans_ombre=1)]; g = groupe()
    for k in range(n): u = y+(n-1-k)*4; L += [pave(a+2, b-2, u, u+4, 0, 4.6*(k+1)-1.4, m, 'uni', g=g, dt=-1, pied=0), pave(a+2, b-2, u, u+4.4, 4.6*(k+1)-1.4, 4.6*(k+1), m, 'uni', g=g, dt=2)]      # la contremarche dans l'ombre, la marche à la lumière
    q = groupe()
    for c in (a-2, b-2):      # les limons et la rampe
        L += [taille([(1, 0, 0, c+4), (-1, 0, 0, -c), (0, 1, 0, y+n*4+1), (0, -1, 0, -y+.5), (0, 1.15, 1, (y+n*4)*1.15+7), (0, 0, -1, 0)], FONCE, 'uni', q, axe=(0, 1, 0), dt=1), pave(c, c+4, y+n*4-3, y+n*4+1, 0, 21, FONCE, axe='z', g=groupe(), dt=1), tour(c+2, y+n*4-1, 21, 25, ((21, 1.4), (23, 2.8), (25, 1.2)), OR if stade == 3 else CHENE, 'uni', g=groupe(), k_=.8, dt=1)]
    p = groupe(); return L+[pave(a-4, a, y, y+3, 32, 64, FONCE, axe='z', g=p, dt=1), pave(b, b+4, y, y+3, 32, 64, FONCE, axe='z', g=p, dt=1)]
def cloison(x, y0, y1, h=26):
    """une cloison basse, du fond vers nous, entre deux poteaux"""
    g = groupe(); return [pave(x-2, x+2, y0, y1, 0, h, CHENE, axe='y', g=g), pave(x-3, x+3, y1-5, y1+1, 0, h+4, FONCE, axe='z', g=g, dt=1), pave(x-3, x+3, y0-1, y0+4, 0, h+4, FONCE, axe='z', g=g, dt=1)]
def cloison_face(x0, x1, y, h=26):
    """la même, en travers"""
    g = groupe(); return [pave(x0, x1, y-4, y, 0, h, CHENE, axe='z', lame=7, g=g), pave(x0-1, x1+1, y-5, y+1, h-1, h+2, FONCE, g=g, dt=1)]+[pave(a, a+5, y-5, y+1, 0, h+4, FONCE, axe='z', g=groupe(), dt=1) for a in (x0-2, x1-3)]
def chevet(x, y):
    """une petite table, une bougie dans son bougeoir"""
    g, q = groupe(), groupe(); return [pave(x-7, x+7, y-12, y, 9, 11.6, CHENE, g=g, dt=1), pave(x-6, x+6, y-11, y-1.4, 0, 9, FONCE, axe='z', g=g, dt=1), tour(x, y-6, 11.6, 13, ((0, 3.4), (20, 3.4)), OR, 'uni', g=q, k_=.7), tour(x, y-6, 13, 18, ((0, 1.6), (20, 1.4)), gam('b8a888 d8ccb0 f0e8d4 fffaf0 ffffff'), 'uni', g=q, k_=.7, dt=1), tour(x, y-6, 18.4, 22, ((18.4, 1.2), (19.6, 1.8), (22, .4)), BRAISE, 'uni', g=q, k_=.7, dt=2, sans_ombre=1)]
# ─── les camps ───
def feu(im, x, y, sol=None, t=0):
    """le feu d'un camp ou d'un repaire : la vasque de braises validée (`copies.feu`), la même partout ; jamais de flamme tant que rien ne bouge, jamais de rond de pierres (« les foyers pas ouf », 28/12). y : le bas du pied"""
    import copies as CO
    CO.pose(im, CO.feu(), x, y)
def cible(x, y, z, r=11):
    """une cible de paille au mur (les couteaux lancés se peignent par-dessus : `COUTEAU_PLANTE`)"""
    return [buche(x, z, r, y, y+3, BLE, g=groupe())]
def peinture_cible(im, x, y, r=11):
    px = im.load(); R, B, J = gam('8c1c14 b83020 d85038'), gam('b8a888 e8dcc4 fffaf0'), gam('b87c1c dca02c f6cc50')
    for i in range(-r, r+1):
        for j in range(-r, r+1):
            d = math.hypot(i, j); w = (i-j > 4)+0
            if d < r-1.6: px[x+i, y+j] = (*(R if d < 3 else B if d < 6 else R if d < 8.4 else J)[1+(w and (i+j) % 3 == 0)-(j-i > 6)][:3], 255)
COUTEAU_PLANTE = grille(('..kkk', '.kddk', 'kdek.', 'kck..', '.k...'), dict(zip('bcde', gam('5c6c84 9cb0c8 5a3418 a06c34'))))
def bois_de_cerf(im, x, y):
    """un trophée au mur : la tête d'un cerf, ses bois à trois pointes, sur un écu de bois (x : son milieu, y : le haut de l'écu)"""
    import dehors as DH
    a = DH.vide(50, 56); cx, y0 = 25, 24; Y, X = DH.grille(a); d = np.abs(X-cx); v = Y-y0; F = gam('2e160c 5a3018 844a24 aa6c38 cf9a60'); O = gam('6a5230 9a7e50 c4a878 ecd8ac')
    e = (d <= np.where(v < 14, 10, 10-(v-14)*.95)) & (v >= -3) & (v <= 23); DH.mets(a, e, FONCE, np.where(X > cx+3, 3, np.where(X < cx-6, 1, 2))); b = e & ~(np.roll(e, 1, 0) & np.roll(e, -1, 0) & np.roll(e, 1, 1) & np.roll(e, -1, 1)); a[b, :3] = DH.rgb(CHENE)[np.where(X > cx, 3, 1)][b]
    for s in (-1, 1):      # les bois : la perche, puis ses andouillers
        DH.trace(a, [((cx+s*2, y0+2, 1.9), (cx+s*8, y0-5, 1.7), (cx+s*10.5, y0-13, 1.4), (cx+s*8, y0-20, .9)), ((cx+s*6, y0-3, 1.3), (cx+s*5, y0-8, 1.1), (cx+s*3, y0-12, .8)), ((cx+s*10, y0-9, 1.3), (cx+s*14, y0-12, 1.1), (cx+s*16, y0-17, .8))], O, cx, y0-8)
    for s in (-1, 1): q = ((X-cx-s*8.6)*.92+(v-5)*.38*s)**2/16.+((v-5)*.92-(X-cx-s*8.6)*.38*s)**2/4.4 <= 1; DH.mets(a, q, F, np.where(v > 5, 1, 3 if s > 0 else 2)); a[q & (np.abs(X-cx-s*8.6) < 2) & (np.abs(v-5) < 1), :3] = DH.rgb(F)[4]      # les oreilles
    l = np.interp(v, (1, 3, 7, 11, 14, 17, 19), (3, 5, 5.4, 3.9, 3.4, 3.4, 2.2)); t = (d <= l) & (v >= 1) & (v <= 19); k = np.where(X > cx+1, 3, np.where(X < cx-2, 1, 2)); k = np.where((v > 11) & (d < 3), 4-(X < cx), k); k = np.where((v < 6) & (d < 2), 1+(X > cx), k); DH.mets(a, t, F, k)
    for s in (-1, 1): a[y0+7:y0+9, cx+s*3] = a[y0+7:y0+9, cx+s*2] = (14, 8, 6, 255); a[y0+7, cx+s*2+(s > 0), :3] = (250, 244, 226); a[y0+6, cx+s*2] = a[y0+6, cx+s*3] = (*F[0][:3], 255)
    a[y0+16:y0+19, cx-2:cx+3, :3] = (26, 14, 12); a[y0+16, cx:cx+2, :3] = (120, 92, 84); a[y0+19, cx-1:cx+2, :3] = DH.rgb(F)[1]
    im.alpha_composite(DH.fini(a, 0, 0)[0], (x-cx, y-y0+3))
def PETITE(h):
    """la vraie île en tout petit (`carnet.py <dossier> petites`)"""
    import arbres as A_
    f = art_(f'petite-carte-{h}.png'); return Image.open(f).convert('RGBA') if os.path.exists(f) else Image.new('RGBA', (1, 1))
@functools.lru_cache(None)
def carte_ile(h=36, w=62):
    """la carte des bandits : une peau, la vraie île (`art/plan/ile.json`, un peu étirée, comme sur les vieilles cartes) à l'encre, une teinte par royaume, ses montagnes, ses bois, ses rivières ; un trajet en pointillés rouges jusqu'à une croix, une rose des vents"""
    import json
    I = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'plan', 'ile.json'))); C = I['contour']; xs, ys = [p[0] for p in C], [p[1] for p in C]; K = 8; ky = (h-6)/(max(ys)-min(ys)); kx = ky*1.24; ox, oy = w-round((max(xs)-min(xs))*kx)-4, 3
    q_ = lambda x, y: ((x-min(xs))*kx+ox, (y-min(ys))*ky+oy); pt = lambda x, y: tuple(int(v) for v in q_(x, y)); P = lambda L: [(u*K, v*K) for u, v in (q_(*p) for p in L)]; m = Image.new('L', (w*K, h*K)); D = ImageDraw.Draw(m); D.polygon(P(C), fill=255)
    T = np.array(m.resize((w, h), Image.BOX)) > 128; riv = Image.new('L', m.size); [ImageDraw.Draw(riv).line(P(c['points']), fill=255, width=6) for c in I['rivieres'] if c['largeur'] >= .9]; [ImageDraw.Draw(riv).polygon(P(l['forme']), fill=255) for l in I['lacs']]; eau = (np.array(riv.resize((w, h), Image.BOX)) > 128) & T
    Y, X = np.mgrid[:h, :w]; r_ = random.Random(4); PEAU = np.array([c[:3] for c in gam('6e4e24 a88448 d4b272 e8d094 f6e6ba')]); E = np.array(gam('4a2c14')[0][:3]); a = np.zeros((h, w, 4), int); a[..., :3] = PEAU[3]; a[..., 3] = 255
    for _ in range(12): u, v, l = r_.randrange(w), r_.randrange(h), r_.randint(3, 7); a[v, u:u+l, :3] = PEAU[r_.choice((2, 4))]
    bord = np.minimum(np.minimum(X, w-1-X), np.minimum(Y, h-1-Y)); a[(Y == h-2) | (X == 1), :3] = PEAU[2]; a[(Y == 1) | (X == w-2), :3] = PEAU[4]
    ux, uy = (X+.5-ox)/kx+min(xs), (Y+.5-oy)/ky+min(ys); S_ = ((30, 62, 1), (98, 60, 1), (54, 14, 1), (55, 50, 1.9)); q = np.argmin([np.hypot(ux-x, uy-y)*p for x, y, p in S_], 0); TE = np.array([[c[:3] for c in gam(t)] for t in ('8a7cae a89ac4', '7c9c50 98b468', 'b87858 cc9270', 'c8a250 dcba6c')])
    F = np.pad(T, 1); cote = (F[:-2, 1:-1] | F[2:, 1:-1] | F[1:-1, :-2] | F[1:-1, 2:]) & ~T; a[T, :3] = TE[q, 1][T]; ombre = T & (~np.roll(T, 1, 1) | ~np.roll(T, -1, 0) | ~np.roll(T, 2, 1)); a[ombre, :3] = TE[q, 0][ombre]; a[cote, :3] = E; a[eau, :3] = (84, 120, 152)
    for x, y in ((38, 10), (45, 22), (66, 10), (72, 20), (58, 26), (34, 24)):      # les montagnes : un pic à l'encre, son flanc à l'ombre
        u, v = pt(x, y); [a.__setitem__((v+j, u+i, slice(0, 3)), c) for i, j, c in ((0, -1, E), (-1, 0, E), (1, 0, E), (0, 0, (240, 226, 200)), (-2, 1, E), (2, 1, E), (1, 1, (140, 88, 64)))]
    for x, y in ((76, 32), (82, 36), (88, 32), (70, 74), (78, 78), (60, 76), (90, 76), (24, 44), (28, 38)): u, v = pt(x, y); z = T[v, u] and not eau[v, u]; a[v-1:v+1, u:u+2, :3] = (52, 86, 44) if z else a[v-1:v+1, u:u+2, :3]; a[v+1, u, :3] = E if z else a[v+1, u, :3]      # les bois
    for x, y in ((30, 62), (99, 61), (53, 15)): u, v = pt(x, y); a[v-1:v+2, u-1:u+2, :3] = E; a[v, u, :3] = (252, 240, 204); a[v-2, u-1, :3] = a[v-2, u+1, :3] = E      # les trois sièges
    A_, B_, R = pt(62, 44), pt(82, 54), (190, 26, 18)
    for i in range(0, 9, 2): a[round(A_[1]+(B_[1]-A_[1])*i/9+1.2*math.sin(i*.7)), round(A_[0]+(B_[0]-A_[0])*i/9), :3] = R
    for i in (-1, 0, 1): a[B_[1]+i, B_[0]+i, :3] = a[B_[1]-i, B_[0]+i, :3] = R
    u, v = 9, h-10; a[v-5:v+6, u, :3] = E; a[v, u-4:u+5, :3] = E; a[v-5:v-2, u, :3] = R; a[v-1:v+2, u-1:u+2, :3] = E; a[v, u, :3] = PEAU[4]; [a.__setitem__((v+j, u+i, slice(0, 3)), PEAU[1]) for i in (-2, 2) for j in (-2, 2)]
    for j, L in enumerate(((3, 6), (11, 3), (2, 4), (8, 5))): a[5+(j//2)*3, 2+L[0]:2+L[0]+L[1], :3] = PEAU[1]      # quelques mots
    a[bord == 0] = (0, 0, 0, 255)
    for j in range(5):      # un coin qui rebique
        for i in range(5-j): a[h-1-j, w-1-i] = 0; a[h-1-j, w-5+j] = (0, 0, 0, 255)
    for j in range(1, 5): a[h-1-4:h-1-j+0, w-5+0+j-1+0, :3] = PEAU[4]; a[h-5, w-5+j-1] = (0, 0, 0, 255)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def carte_(): c = carte_ile(); return {(i-c.width//2, j-c.height//2): c.getpixel((i, j)) for i in range(c.width) for j in range(c.height)}
def grande_carte(im, x, y, w=86, h=50):
    """la grande carte de l'île, peinte sur une toile tendue au mur : la vraie île, une couleur par royaume, la guilde au centre (x : son milieu, y : son haut) ; elle se pose sur `ardoise`"""
    px = im.load(); X, Y = np.meshgrid(np.arange(w)-w/2+.5, np.arange(h)); T = gam('c8ae74 dcc48c e8d4a0'); c = PETITE(46)
    for j in range(h):
        for i in range(w): px[x-w//2+i, y+j] = T[0 if j % 7 == 3 and math.sin(X[j, i]*.9+j) > .55 else 1]
    im.alpha_composite(c, (x-c.width//2, y+(h-c.height)//2))
hx_ = lambda s: gam(s)[0]
def romaine(x, y):
    """la grande balance de la halle, à hauteur d'homme : un pied, un fléau, deux plateaux pendus à leurs chaînes"""
    g, q = groupe(), groupe(); L = [pave(x-9, x+9, y-9, y, 0, 3, FONCE, g=g, dt=1), pave(x-1.6, x+1.6, y-6, y-3, 3, 38, OR, 'uni', g=q, dt=0), tour(x, y-4.5, 37, 43, ((37, 1.4), (39, 3), (41, 3), (43, .8)), OR, 'uni', g=q, k_=.8, dt=1), pave(x-20, x+20, y-5.6, y-3.6, 33, 35.6, OR, 'uni', g=groupe(), dt=1)]
    for s in (-1, 1): L += [pave(x+s*18+a-.5, x+s*18+a+.5, y-5, y-4, 14, 33, FER, 'uni', g=(k := groupe()), dt=0) for a in (-5, 5)]+[tour(x+s*18, y-4.5, 10, 14.4, ((10, 3), (12, 7), (14.4, 8.4)), OR, 'uni', g=k, k_=.6, dt=0, creux=.8)]
    return L
PIECES_OR = grille(('....kk......', '...keek.kk..', '..kkddkkeek.', '.keekkkkddk.', 'kkddkeekkkk.', 'keekkddkeek.', 'kddk.kk.ddk.', '.kk.....kk..'), dict(zip('de', gam('c88810 ffdc58'))))
# ─── les sièges du pouvoir ───
def estrade(x0, x1, y0, y1, h=8, bois=False):
    """une estrade, deux marches devant : de pierre, ou de bois (un navire)"""
    f = dict(m=CHENE, t='bois', lame=7) if bois else dict(m=PIERRE, t='maconne', h=14, l=29); return [pave(x0-10+5*k, x1+10-5*k, y0, y1+8-4*k, h*k/3, h*(k+1)/3, graine=5+k, g=groupe(), dt=1, pied=1, **f) for k in range(3)]
def trone(x, y, T, A_, z=8):
    """le trône (y : le pied de ses bras, posé à la hauteur z) : un haut dossier de bois doré tendu d'étoffe, deux boules d'or, des bras pleins"""
    g, q, e = groupe(), groupe(), groupe(); y0 = y-15; L = [pave(x-13, x+13, y0-4, y0, z, z+44, FONCE, axe='z', lame=6, g=g, dt=1), taille([(0, 1, 0, y0), (0, -1, 0, -y0+4), (0, 0, -1, -z-44), (.62, 0, 1, x*.62+z+52), (-.62, 0, 1, -x*.62+z+52)], FONCE, 'bois', g, dt=1)]
    L += [pave(a, a+2.6, y0-1, y0+1.2, z, z+45, OR, 'uni', g=q, dt=0) for a in (x-13.4, x+10.8)]+[taille([(0, 1, 0, y0+1), (0, -1, 0, -y0), (0, 0, -1, -z-13), (1, 0, 0, x+8.6), (-1, 0, 0, -x+8.6), (.62, 0, 1, x*.62+z+44), (-.62, 0, 1, -x*.62+z+44)], T, 'uni', e, dt=lambda A, B: np.where((np.floor(A-x).astype(int) % 6 == 0) & (np.floor(B).astype(int) % 6 == 0), 2, 1))]
    L += [tour(a, y0-2, z+45, z+51, ((z+45, 1.4), (z+46.6, 3), (z+49, 3), (z+51, 1)), OR, 'uni', g=groupe(), k_=.8, dt=1) for a in (x-12, x+12)]+[tour(x, y0-2, z+51, z+58, ((z+51, 1.6), (z+53, 3.6), (z+56, 3.6), (z+58, 1)), OR, 'uni', g=groupe(), k_=.8, dt=1)]
    L += [pave(x-10, x+10, y0, y-2, z, z+11, FONCE, g=groupe(), dt=1), pave(x-9.4, x+9.4, y0+1, y-1, z+11, z+13.4, T, 'uni', g=groupe(), dt=1)]
    for s in (-1, 1): c = x+s*11.6; b = groupe(); L += [pave(c-2.4, c+2.4, y0, y, z, z+17, FONCE, axe='z', g=b, dt=1), pave(c-3, c+3, y0, y+1, z+17, z+20, OR, 'uni', g=b, dt=0)]
    return L
def colonne(x, y, r=8, h=64, stade=3):
    """une colonne de pierre : sa base, son fût à tambours, son chapiteau coupé comme les murs"""
    g, k = groupe(), .62; c = y-r*k; return [pave(x-r-3, x+r+3, c-r*k-3, y+3, 0, 5, PIERRE, 'maconne', h=30, l=60, g=groupe(), dt=1), tour(x, c, 5, 9, ((0, r+2), (4, r+1)), PIERRE, 'uni', g=groupe(), k_=k, dt=1), tour(x, c, 9, h-8, ((9, r), (h, r)), PIERRE, 'uni', g=g, k_=k, dt=lambda A, B: np.where(np.floor(B).astype(int) % 13 == 0, -1, 0)), tour(x, c, h-8, h-4, ((0, r+.4), (4, r+3)), PIERRE, 'uni', g=(q := groupe()), k_=k, dt=1), pave(x-r-4, x+r+4, c-r*k-3, y+3, h-4, h, PIERRE, 'maconne', h=30, l=60, g=q, dt=1)]+([tour(x, c, 32, 36, ((0, r+.9), (4, r+.9)), OR, 'uni', g=groupe(), k_=k, dt=0)] if stade == 3 else [])
def banniere(x, y, z, T, A_, w=20, h=46):
    """une longue bannière du royaume, à sa barre dorée ; la queue en pointe ; z : sa barre"""
    g, q = groupe(), groupe(); P = [(0, 1, 0, y+1.6), (0, -1, 0, -y), (1, 0, 0, x+w/2), (-1, 0, 0, -x+w/2), (0, 0, 1, z), (.75, 0, -1, x*.75-z+h), (-.75, 0, -1, -x*.75-z+h)]; f = lambda c, d: [c(P[0], .4*d), P[1], *(c(p, -d*1.0) for p in P[2:])]; dans = lambda p, d: (*p[:3], p[3]+d)
    L = [taille([dans(p, 0) for p in P], A_, 'uni', g, dt=0), taille([(0, 1, 0, y+1.8), P[1], *(dans(p, -2.4*(1.25 if i > 2 else 1)) for i, p in enumerate(P[2:]))], T, 'uni', q, dt=lambda A, B: 1-(np.floor(A-x+w/2).astype(int) % 7 == 0)*1)]
    c = z-19; L += [taille([(0, 1, 0, y+2), P[1], (1, 0, 1, x+c+6), (-1, 0, 1, -x+c+6), (1, 0, -1, x-c+6), (-1, 0, -1, -x-c+6)], A_, 'uni', q, dt=1), taille([(0, 1, 0, y+2.1), P[1], (1, 0, 1, x+c+3), (-1, 0, 1, -x+c+3), (1, 0, -1, x-c+3), (-1, 0, -1, -x-c+3)], T, 'uni', q, dt=1)]
    return L+[rondin(x-w/2-3, x+w/2+3, y+1.4, z+1, 1.4, OR, 'uni', g=groupe(), dt=1)]
def nid(x, y, T, z=0):
    """le nid de la poule : un socle de pierre, un coussin aux couleurs du royaume, un rond de paille"""
    c = y-8; k = .62; return [pave(x-9, x+9, y-15, y-1, z, z+16, PIERRE, 'maconne', h=8, l=30, g=(g := groupe()), dt=1), pave(x-11, x+11, y-17, y, z+16, z+19, PIERRE, 'maconne', h=30, l=60, g=g, dt=1), taille([(1, 0, .5, x+9+22*.5+z*.5), (-1, 0, .5, -x+9+22*.5+z*.5), (0, 1, .5, y-2+22*.5+z*.5), (0, -1, .5, -y+15+22*.5+z*.5), (0, 0, 1, z+22), (0, 0, -1, -z-19)], T, 'uni', groupe(), dt=1), tour(x, c-1, z+22, z+26, ((0, 7), (2, 8.6), (4, 7.6)), BLE, 'osier', g=groupe(), k_=k, creux=.55)]
POULE_ = gam('7a4a08 b87c10 e8b020 ffd84c fff2a8')
def _poule(rangs): return grille(rangs, dict(zip('defgh', POULE_), r=gam('8c1010')[0], R=gam('e03824')[0], o=gam('e06a10')[0], O=gam('ff9a30')[0], w=gam('ffffff')[0]))
# la poule d'or : debout, elle marche (deux images), elle picore, couchée sur son nid
POULE = {'debout': _poule(('.........kkk...', '........kRRrk..', '........kghhk..', '.kk.....kghkhk.', 'khgk...kkghhhOk', 'kghgkkkkfghhRk.', 'kfghgggffghhk..', '.kfghhhggfghk..', '.kegffhhhggfk..', '..keegfffggk...', '...kkeeeeek....', '....kkokkok....', '.....kO.kO.....', '....kOOkOOk....')),
         'pas': _poule(('.........kkk...', '........kRRrk..', '........kghhk..', '.kk.....kghkhk.', 'khgk...kkghhhOk', 'kghgkkkkfghhRk.', 'kfghgggffghhk..', '.kfghhhggfghk..', '.kegffhhhggfk..', '..keegfffggk...', '...kkeeeeek....', '...kokkkokk....', '..kOk...kOk....', '..kOOk...kOOk..')),
         'picore': _poule(('..kk...........', '.kghk.kkkkk....', '.kfghkgggggk...', '..kfghhhgfggk..', '..kfgffhhhgfgk.', '...keegffghggk.', '....kkeeefghhk.', '.....kokkkghkhk', '.....kO.kORghhk', '....kOOkkRRkhOk', '.........kkkkk.')),
         'nid': _poule(('.........kkk...', '........kRRrk..', '........kghhk..', '.kk.....kghkhk.', 'khgk...kkghhhOk', 'kghgkkkkfghhRk.', 'kfghgggffghhk..', '.kfghhhggfghk..', '.kegffhhhggfk..', '..keegfffggk...'))}
SURSAUT = grille(('.kkk.', 'kwwwk', 'kwwwk', 'kwwwk', '.kwk.', '.kwk.', '.kkk.', '.kwk.', '.kwk.', '.kkk.'), dict(w=(255, 255, 255, 255)))      # « ! » : il a vu quelque chose
OEUF = grille(('.kkk.', 'kghhk', 'kfghk', 'kefgk', '.kkk.'), dict(zip('defgh', POULE_)))
def rouet(x, y):
    """le rouet (x, y : le milieu de sa roue, au sol) : la grande roue et ses rayons, le banc en pente sur trois pieds, la quenouille qui porte la laine (la laine et le fil se peignent par-dessus)"""
    g, b, q = groupe(), groupe(), groupe(); R, Z = 14.5, 25; L = []
    for k in range(16): a = k*22.5; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); L.append(penche((x+R*c, y, Z+R*s), (6.4, 5, 3.2), ry=-(a+90), m=CHENE, t='uni', g=g, dt=int(k % 4 == 1)))
    for k in range(4): L.append(penche((x, y, Z), (2*R-2, 1.6, 1.7), ry=k*45+22.5, m=CHENE, t='uni', g=g, dt=-1))
    L += [taille([(0, 1, 0, y+4), (0, -1, 0, -y+3), *[(math.cos(math.radians(a)), 0, math.sin(math.radians(a)), x*math.cos(math.radians(a))+Z*math.sin(math.radians(a))+3) for a in range(0, 360, 45)]], CHENE, 'uni', groupe(), dt=1)]      # le moyeu
    L += [penche((x-9, y+1, 10), (50, 11, 3.4), ry=7, m=CHENE, t='bois', g=b)]+[pave(x+a, x+a+3.4, y+c, y+c+3.4, 0, z, FONCE, axe='z', g=b, dt=1) for a, c, z in ((-32, 1.5, 12), (-28, -4, 12), (11, -4, 7), (11, 1.5, 7))]
    L += [pave(x+s-1.4, x+s+1.6, y+a, y+a+2.4, 9, Z+2, FONCE, axe='z', g=b, dt=1) for s in (0,) for a in (3.6,)]+[pave(x-31, x-28.4, y-1, y+1.6, 12, 38, FONCE, axe='z', g=q, dt=1), pave(x-25, x-14, y-1.5, y+2, 13, 16.5, FONCE, g=q, dt=1)]
    return L
def rayonnage(x0, y, T, l=15, h=16, p=12):
    """un rayonnage contre le mur, les rouleaux d'étoffe rangés dedans, le bout vers nous ; T : les étoffes, étage par étage en partant du bas (None : une place vide)"""
    g = groupe(); n = len(T[0]); x1 = x0+n*l+4; H = len(T)*h+2; L = [pave(x0, x1, y, y+1.5, 0, H, FONCE, lame=6, g=g, dt=-1)]+[pave(a, a+2.4, y, y+p, 0, H+4, CHENE, axe='z', g=g) for a in (x0, x1-2.4)]+[pave(x0-1, x1+1, y, y+p+(k == len(T)), k*h, k*h+2.4, CHENE, g=g, lame=5) for k in range(len(T)+1)]
    for k, rang in enumerate(T):
        for i, m in enumerate(rang):
            if m is not None: r = 6.6-((i*3+k*2) % 3)*.45; e = groupe(); c = x0+2+l*(i+.5); L += [rouleau(c, k*h+2.4+r, r, y+2, y+p-.6-(i*2+k*3) % 3*.7, m, g=e, graine=i*3+k*5, dt=1)]
    return L
def pilier(x, y, h=32):
    """le pied de pierre d'un poteau, contre le mur"""
    g = groupe(); return [pave(x-6, x+6, y, y+5, 0, h, PIERRE, 'maconne', g=g, h=8, l=13, graine=int(x) % 7+2), pave(x-7.5, x+7.5, y, y+6, h, h+3, PIERRE, 'pierre', g=g, dt=1)]
def liquide(im, x0, x1, y0, y1, T, g=0):
    """donne sa matière à un liquide posé à plat (les pixels aux couleurs T dans ce cadre) : des plaques, l'ombre du bord au fond et à droite, un filet clair devant, quelques reflets. Jamais un aplat (l'utilisateur, 27/12)"""
    a = np.array(im)[y0:y1, x0:x1, :3]; m = np.zeros(a.shape[:2], bool); h, w = m.shape; px = im.load(); r = random.Random(g)
    for c in T: m |= (a == np.array(c[:3])).all(-1)
    P = np.pad(m, 3); vu = lambda i, j: P[3+j:3+j+h, 3+i:3+i+w]; C = R_.cellules(g+3, w, h, 8, .4)+R_.cellules(g+4, w, h, 4, .4)*.5; k = 2+(C > .55).astype(int)-(C < -.6); k -= (~vu(0, -2) | ~vu(2, 0) | ~vu(1, -1)).astype(int); k = np.where(~vu(0, 1) & (np.arange(w) % 7 < 5), 3, k)
    for _ in range(max(2, int(m.sum())//60)):
        u, v = r.randrange(w), r.randrange(h)
        if m[v, u:u+4].sum() == 4 and vu(0, -3)[v, u] and vu(0, 1)[v, u]: k[v, u:u+3] = 3; k[v, u+1] = 4
    for v, u in np.argwhere(m): px[int(x0+u), int(y0+v)] = T[int(np.clip(k[v, u], 0, 4))]
def cuve(x, y, T, r=14, h=14):
    """une cuve de teinture cerclée de fer, le bain T dedans, le bâton qui le remue"""
    g = groupe(); c = y-r*.62; return [tour(x, c, 0, h, ((0, r*.9), (h, r)), CHENE, 'douves', g=g, pas=20), tour(x, c, h, h+.4, ((h, r-2), (h+.4, r-2)), T, 'uni', g=groupe(), dt=-1)]+[tour(x, c, a, a+2.4, ((a, r*(.915+.1*a/h)), (a+2.4, r*(.935+.1*a/h))), FORGE, 'uni', g=g, dt=1) for a in (2, 9)]+[penche((x+5, c-1, h+8), (2.4, 2.4, 20), ry=18, m=FONCE, t='bois', g=groupe(), dt=2)]
def barre_au_mur(x0, x1, y, z):
    """une barre sur deux crochets, où sèchent les étoffes (`drap`)"""
    g = groupe(); return [rondin(x0, x1, y+3, z, 1.6, CHENE, g=g)]+[pave(a-1, a+1, y, y+4, z-1, z+4, FORGE, 'uni', g=g, dt=1) for a in (x0+4, x1-4)]
def panier(x, y, r=11, h=9):
    """un panier d'osier"""
    g = groupe(); c = y-r*.62; return [tour(x, c, 0, h, ((0, r*.78), (h, r*.96)), CUIR, 'osier', g=g, dt=1), tour(x, c, h-1.6, h+.6, ((h-1.6, r), (h+.6, r)), CUIR, 'uni', g=g, dt=1), tour(x, c, h+.6, h+.8, ((h, r-2), (h+1, r-2)), CUIR, 'uni', g=g, dt=-3)]
EPIS = grille(('..kk.kk.kk..', '.kgfkhgkhgk.', '.khgfghfhhk.', 'kgfhgfghfghk', 'kfghfghgfhgk', '.kfgfghfgfk.', '..kkegfefk..', '...kqrrsk...', '..kefgefgk..', '.kdefgefgfk.', '.kkkkkkkkkk.'), dict(zip('defgh', BLE), q=CUIR[1], r=CUIR[2], s=CUIR[4]))      # une petite gerbe, sur la table
SAC = grille(('.....kkkkkkkkkk.....', '...kkgggggggggfkk...', '..kefggggggggggfek..', '.kdeeffgggggffeeedk.', '.kcddeeeffffeeeeddk.', '.kbccdddeeeeeddddck.', '..kkbccccddddddckk..', '...kbkkkkkkkkkkck...', '..kbbccdccddcddcck..', '..kbbcdccddeccddck..', '.kbbccdccdeecddcdck.', '.kbbcddccdeecddecdk.', '.kabccdccddeccdecdk.', 'kabbccdbccdecbcddcdk', 'kabbcccbccddcbcdddck', 'kabbbccbbcddcbccddck', 'kaabbbccbccccbbcccbk', 'kaaabbbbbbccccbbccbk', '.kaaabbbbbbbcccbbbk.', '..kkaaaaabbbbbbbkk..', '....kkkkkkkkkkkk....'), dict(zip('abcde', TOILE), f=FARINE[2], g=FARINE[4]))      # un sac de farine ouvert, le bord retroussé
def drap(T, h, g=0, n=17):
    """une étoffe teinte qui sèche, passée sur une barre : ses plis tombent droit, l'ourlet ondule"""
    S = {}; plis = (1, 2, 3, 3, 2, 1, 2, 3, 4, 3, 2, 1, 2, 3, 4, 4, 3)[-n:]
    for i, k in enumerate(plis):
        for j in range(h+(k > 2)): S[i-n//2, j] = T[min(4, k+1) if j == 1 else max(0, k-1) if j == 0 or j == 6 and k < 4 and i % 5 != g % 5 else k]
    for q in list(S):
        for v in ((1, 0), (-1, 0), (0, 1), (0, -1)): w = (q[0]+v[0], q[1]+v[1]); w in S or S.__setitem__(w, N)
    return S
LAINE_ = gam('77697b a59aad d2cad4 f0ecf0 ffffff'); ACIER_ = gam('5c6474 7c8494 a4acb8 ccd4dc f4f8fa')
def mannequin(T):
    """le mannequin où il essaie les protections : des épaules (cuir ou acier), une ceinture ; à la taille d'une personne"""
    return grille(('.......kkkk.......', '......kvwwxk......', '..kkkkkkvwkkkkkk..', '.kcdddkqqrrkddeek.', 'kbccddkqqrrkcddeek', 'kbbcccdkqrkccdddek', 'kabbccckqrkbcccddk', '.kkbbbkqqrrkbcckk.', '...kkkpqqrrrkkk...', '....kppqqrrrrk....', '....kppqqrrrrk....', '....kfffyygghk....', '....kkkkkkkkkk....', '...kbbccddddddk...', '...kbbccddddddk...', '...kabbkkkkccdk...', '...kkkkkvwkkkkk...', '.......kvwk.......', '.......kvwk.......', '.......kvwk.......', '....kkkkvwkkkk....', '...kuvvvvvwwwxk...', '...kkkkkkkkkkkk...'),
        dict(zip('abcde', T), f=CUIR[2], g=CUIR[1], h=CUIR[0], y=OR[3], p=TOILE[2], q=TOILE[3], r=TOILE[4], u=CHENE[1], v=CHENE[2], w=CHENE[3], x=CHENE[4]))
SAC_A_DOS = grille(('......kkkkk......', '.....kcdddek.....', '.....kckkkek.....', '...kkkkkkkkkkk...', '..kbccddddddeek..', '.kbbcccddddddeek.', '.kbbccccddddddek.', '.kabbccccddddddk.', '.kaabbbkyykccddk.', '.kkaabbkyzkbcckk.', '.kqkkkkkyzkkkktk.', 'kkqrrrrkyzkssstkk', 'kqkrrrrskksssktuk', 'kqkqrrrrssssskttk', 'kpkqqrrrrssssktsk', 'kpkppqqrrrrsskssk', '.kkkkkkkkkkkkkkk.'), dict(zip('abcde', CUIR), p=TOILE[0], q=TOILE[1], r=TOILE[2], s=TOILE[3], t=TOILE[3], u=TOILE[4], y=OR[3], z=OR[2]))      # un sac de toile, son rabat, sa boucle, ses deux poches
ROULEAU = grille(('...kkkkkkk...', '..kqrrrrssk..', '.kqqrrrsssuk.', '.kqqrrrsssuk.', '.kqqrrrsssuk.', '.kqqrrrsssuk.', '.kqqrrrsssuk.', '.kqqrrrsssuk.', '.kqqrrrsssuk.', '.kqqrrrsssuk.', '.kqqkkkkksuk.', '.kkkssuuukkk.', '.ksskkkkksuk.', 'kssksssuukuuk', 'krskskkkukuuk', 'krskskvvkuksk', 'krskskkkkuksk', 'krsksssssuksk', 'kqrskkkkkkssk', '.kqrrrsssssk.', '..kkqrrrskk..', '....kkkkk....'), dict(q=TOILE[1], r=TOILE[2], s=TOILE[3], u=TOILE[4], v=CHENE[2]))      # un rouleau de toile, vu par le bout
FIOLE = grille(('....kkk....', '....kbk....', '...kbbak...', '....kfk....', '...kfegk...', '..kfeeegk..', '.kdooooooqk', '.kpoopppqrk', '.kpopppqqrk', '.kqppqqqrrk', '..kqqqrrrk.', '...kkkkkk..'), dict(a=CUIR[1], b=CUIR[3], d=gam('a8d4dc')[0], e=gam('b8dce4')[0], f=gam('ffffff')[0], g=gam('7ca8b8')[0], o=POTION[4], p=POTION[3], q=POTION[2], r=POTION[1]))      # une fiole ronde, son bouchon
CHOPE = grille(('.kkkkkk...', 'keeeffek..', 'kefeeeekkk', 'kbcccddk.k', 'kxyyyzzk.k', 'kbcccddk.k', 'kbcccddkkk', 'kxyyyzzk..', '.kkkkkk...'), dict(b=CHENE[1], c=CHENE[2], d=CHENE[3], e=MOUSSE[3], f=MOUSSE[2], x=FER[1], y=FER[2], z=FER[3]))      # une chope de bois cerclée, pleine
CHOPE_VIDE = grille(('.kkkkkk...', 'kuuuuuuk..', 'kvuuuuukkk', 'kbcccddk.k', 'kxyyyzzk.k', 'kbcccddk.k', 'kbcccddkkk', 'kxyyyzzk..', '.kkkkkk...'), dict(b=CHENE[1], c=CHENE[2], d=CHENE[3], u=FONCE[0], v=FONCE[2], x=FER[1], y=FER[2], z=FER[3]))
CHOPE_PENCHEE = {(-(b+4), a-1): c for (a, b), c in CHOPE_VIDE.items()}; CHOPE_PENCHEE = {(-a, -b): c for (a, b), c in CHOPE_PENCHEE.items()}      # vidée d'un trait : le bord vers la gauche, l'anse en haut
def bobine(T): return grille(('.kkkkkk.', 'kvwwwwxk', 'kkkkkkkk', '.kbdddk.', '.kccdek.', '.kbdddk.', '.kccdek.', 'kkkkkkkk', 'kuvvvwwk', '.kkkkkk.'), dict(zip('bcde', T[1:]), u=CHENE[1], v=CHENE[2], w=CHENE[3], x=CHENE[4]))      # une bobine de fil
TOILE_PLIEE = grille(('..kkkkkkkkkkkkkk..', '.kddddddeeeeeeeek.', '.kcdddddddeeeeeek.', 'kccdddddddddeeeedk', 'kccccddddddddddddk', 'kbbbbbbbccccccccck', 'kddddddddddeeeeeek', 'kbbbbbbbccccccccck', 'kcdddddddddddeeedk', '.kkkkkkkkkkkkkkkk.'), dict(zip('bcde', TOILE[1:])))      # une pièce de toile pliée en deux
def toile(w=22, h=9, points=0, cuir=1):
    """la toile à coudre, étalée sur l'établi : ses bords ondulent un peu, un pli au milieu ; une bande de cuir en haut, une couture au fil rouge qui avance"""
    S = {}; a, b = -w//2, w//2
    for i in range(a, b):
        haut = -h+(i % 9 > 6); bas = -(i % 8 in (3, 4))
        for j in range(haut, bas+1):
            if i in (a, b-1) and j in (haut, bas): continue
            S[i, j] = CUIR[4 if j == haut else 3 if i > 0 else 2] if cuir and j < -h+3 else TOILE[1] if j == bas else TOILE[2] if i in (a//3, -a//3+1) and j > -h//2-1 else TOILE[4 if i > w*.12 and j < bas-1 else 3]
    if cuir:
        for q in range(points): S[a+2+q*3, -h+4] = S[a+3+q*3, -h+4] = ROUGE[3]
    for q in list(S):
        for v in ((1, 0), (-1, 0), (0, 1), (0, -1)): u = (q[0]+v[0], q[1]+v[1]); u in S or S.__setitem__(u, N)
    return S
def pate(w, h, g=0, T=None, moulu=0):
    """un pâton posé, compté depuis le milieu de son pied : {(x, y): couleur} ; lisse et rond, ou étalé si w grandit ; g : ses bosses ; T : d'une autre matière (un tas de grain, dont une part `moulu` est déjà en farine)"""
    r = random.Random(g); b = [r.uniform(-1, 1) for _ in range(4)]; S = {}; a = w/2
    for i in range(-int(a)-1, int(a)+2):
        u = (i+.5)/a
        if abs(u) >= 1: continue
        H = h*(1-abs(u)**(2.4 if w < 30 else 4))**.5*(1+(w < 30)*(.07*b[0]*math.sin(u*4+b[1]*3)+.05*b[2]*math.sin(u*9+b[3]*3))); bas = -round(.22*h*abs(u)**(4 if w < 30 else 9))
        for j in range(max(1, round(H))):
            v = (j+.5)/max(1, H); l = .55*u+.95*(v-.45); n = 4 if l > .52 else 3 if l > .08 else 2 if l > -.42 else 1; z = (i*37+j*61+i*j*7) % 17/17; S[i, bas-j] = PATE[n] if T is None else FARINE[n] if z < moulu else T[max(0, n-(z > .7))]
    for k in range(-1, 2) if w > 30 else (0,) if w > 13 and T is None else ():      # les plis laissés par les mains
        for i in range(round(min(9, w*.32))): q = round(k*w*.27-w*.16+i), -round(h*(.52+.1*math.sin(k*2+g))+1.6*math.sin(i/3.2)); q in S and S.__setitem__(q, PATE[1 if 0 < i < 7 else 2])
    for i, j in list(S):
        for q in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)): q in S or S.__setitem__(q, N)
    return S
def rends(L, taille_=(80, 80, 40, 60), **k):
    """l'image d'un meuble seul, ses clous compris"""
    im = solide(L, taille_, **k); return cloue(im, L, taille_)
def cloue(im, L, t, I=None):
    """les clous : un point clair, son ombre dessous ; I : quelle forme est à chaque pixel (un clou caché ne se dessine pas)"""
    px = im.load()
    for q in L:
        for x, y, z, m in q.get('clous', ()):
            a, b = round(x+t[2]), round(y-z+t[3])
            if 0 <= a < im.width and 1 <= b < im.height-1 and px[a, b][3] and (I is None or L[I[b, a]]['g'] == q['g']): px[a, b] = m[4]; px[a, b+1] = m[0]
    return im
if __name__ == '__main__':
    from arbres import ecrit
    K = 4; e = lambda s, p: etabli(-26*s, 0, s, p)+sum(etau(-26*s, 0, s), []); C = (('le coffre', coffre(0, 0)), ('ouvert', coffre(0, 0, 1)), ('le comptoir', comptoir(-37, 37, 0)), ("l'établi : le bois", e(1, 1)), ('la pierre', e(1, 2)), ('le fer', e(-1, 3)),
        ('la forge', forge(0, 2)), ("l'enclume", enclume(0, 0)), ('le soufflet', ombre_soufflet(23, 0)+[pave(0, 1, -2, -1, 0, 1, FONCE)]), ('la meule', meule(0, 0)), ('le chevalet', chevalet(0, 0)), ('les outils au mur', panneau(-20, 20, -8, 8, 30)), ('le tonneau', tonneau(0, 0)), ('le bac de trempe', bac(0, 0)), ('les manches', tonneau(0, 0, 'manches')), ('la pierre', caisse(0, 0, 'pierre')), ('le fer', caisse(0, 0, 'fer')),
        ('le bois', buches(0, 0)), ('les planches', planches(-13, 0)), ("l'étagère", etagere(-18, 18, -8, 14)), ('la lanterne', lanterne(0, 0, 8)), ('le tabouret', tabouret(0, 0)), ('la fenêtre', fenetre(0, 0, 8)),
        ('le four à pain', four(0, 0)), ('le pétrin', petrin(0, 0, 66)), ('la vanne', vanne(-15, 15, 0)), ('la table', table(-30, 30, 0)), ('le métier à tisser', metier(0, 0)), ('la cuve de teinture', cuve(0, 0, ROUGE)), ('le panier', panier(0, 0)), ('la cheminée', cheminee(0, 0)))
    def main(im, x, y, o): [im.putpixel((x+i, y+j), c) for (i, j), c in o.items()]
    l, h = 84, 106; W = Image.new('RGBA', (l*6, h*-(-len(C)//6)), gam('8f6743')[0])
    for k, (mot, L) in enumerate(C): im = rends(L, (l, h, l//2, 90)); mot == 'le soufflet' and soufflet(im, l//2+23, 90); mot == 'la forge' and braises(im, l//2-20, l//2+19, 90+2-26+8-14, 90+2-4-15); mot == 'le four à pain' and bouche(im, l//2, 79); mot == 'le bac de trempe' and liquide(im, 0, l, 60, 85, ONDE, 2); mot == 'la cuve de teinture' and liquide(im, 0, l, 60, 90, ROUGE, 3); mot == 'le pétrin' and main(im, l//2, 70, pate(52, 12, 4)); W.alpha_composite(im, (k % 6*l, k//6*h))
    W = W.resize((W.width*K, W.height*K), 0); ecrit(W, [(k % 6*l+l//2, k//6*h+95, mot, 24) for k, (mot, _) in enumerate(C)], K); W.convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else art_('meubles.png'))
