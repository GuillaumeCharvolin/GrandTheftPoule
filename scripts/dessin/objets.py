"""Tout ce qui se met dans le sac, en icônes de 26 px (une case). Des formes rondes (boules, boudins, plaques), une lumière en haut à droite, cinq tons par matière, le contour noir : la même façon que le reste.
La liste est celle décidée le 27/12 : pas d'épée (une arme est un outil), des brochettes aux montagnes, trois armures, trois sacs. python3 objets.py -> art/ecrans/objets.png"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
import numpy as np
from PIL import Image, ImageDraw
import arbres as A, volumes as VO, meubles as M, rochers as R_
from arbres import N, gam
from formes import T_, anneau, boudin, boule, plaque, rends
from volumes import CHENE, FONCE, PIERRE, FER, OR, CUIR, TOILE, NOIR, ROUGE
ECORCE = gam('2c1a10 4e301c 70482a 946238 b8804c'); AUBIER = gam('8a5a2c b98246 dcae6c f2d298 fff0cc'); CHAIR = gam('6a1018 a02430 cc4848 e8786c f8b0a0'); GRAS = gam('b08068 dcb498 f4dcc4 fff2e2 ffffff'); OS = gam('8a7c64 c0b298 e8dcc4 fbf6e8 ffffff')
CUIT = gam('3c1a0c 6c3214 9c5020 c87a34 eaac5c'); CROUTE = gam('5a2a0c 8e4c16 c47c2a e6a848 f8d484'); MIE = gam('b08848 d8b878 f2deaa fcf2d2 ffffff'); LAINE = gam('8c8494 b8b0b8 dcd6d4 f4f0ea ffffff'); ECAILLE = gam('1c3458 34608c 5c90b8 9cc8dc e4f8fc'); VENTRE = gam('8098a8 b4c8d0 dce8e8 f4fafa ffffff')
HERBE = gam('123c18 24702c 48a43c 88d058 ccf094'); EPI = gam('6a3e0c a4681a d8a030 f4cc58 fff0a4'); VERRE = gam('5c8c98 8cc0c8 b8e4e4 e4faf8 ffffff'); POT = M.POTION; BOL = gam('3c2010 64381c 8c5630 b47a48 d8a470'); SAUCE = gam('6a3a10 98601c c08a30 dcae50 f0d080'); LIEN = gam('5a1010 8c1c18 c03428 e06048 f49c84')
ARGENT = gam('26344e 4e6686 829cba b8cede ffffff'); LIN = gam('2440a0 3c68d8 6498f4 a8ccff fff4c8'); PLUME = gam('7a4a08 c08414 f4bc28 ffe060 fffbc8')
# ─── ce qui se récolte ───
def rondelle(x, y, r, k=.62, z=9.): return dict(boule(x, y, r*k, r, AUBIER, z=z, e=.6, g=9), ton=lambda u, v, r=r, k=k: (lambda d: 1 if d > .84 else 2 if .5 < d < .66 else 1 if d < .16 else 3)(math.hypot(u/(r*k), v/r)))
def buche():
    e = lambda u, v: -1 if (int(u//5)*5+int(v//2)*3) % 7 == 0 else 1 if (int(u//4)*3+int(v//2)*5) % 9 == 0 else 0
    return rends([boudin(9, 21, 6.6, 25, 11, 6, ECORCE, dt=e), boudin(17, 12, 2.4, 14, 6, 2.2, ECORCE, z=3, dt=e), dict(boule(14, 5.8, 2.2, 1.6, AUBIER, z=8, e=.5, g=9), ton=lambda u, v: 3 if u*u+v*v < 2 else 2), rondelle(7.4, 22, 6.4)])
def tas(blocs, g=5, **k):
    im = Image.new('RGBA', (T_, T_)); r = R_.rocher([R_.bloc(*q) for q in blocs], g, taille=(64, 64, 32, 44), **k); px = r.load()
    for x in range(64):
        for y in range(64):
            if px[x, y][3] < 255: px[x, y] = (0, 0, 0, 0)
    r = r.crop(r.getbbox()); im.alpha_composite(r, ((T_-r.width)//2, (T_-r.height)//2)); return im
def pierre(): return tas([(-3, 0, 17, 12, 11, 5), (6, 4, 9, 7, 6, 11)])
def minerai():
    """le fer du marais : quelques pépites d'argent, comme celles qui tombent de la motte"""
    return tas([(1, -7, 11, 8, 8, 3), (-7, 0, 9, 8, 7, 21), (6, 2, 10, 8, 8, 14), (-1, 6, 7, 6, 4, 8)], 3, tons=ARGENT, usure=.4, eclats=0)
def gerbe(T, tetes, lien=LIEN, n=9, haut=13.4, ouvre=10.5, pied=5.5):
    """des tiges serrées par un lien : elles s'ouvrent en haut, et un peu en bas"""
    L = []; r = random.Random(3); K = sorted(range(n), key=lambda k: -abs(k-(n-1)/2))
    for i, k in enumerate(K):
        s = (k-(n-1)/2)/((n-1)/2); x, y = 16+s*ouvre, 18-haut+abs(s)**1.8*5+(k % 2)*1.6; L += [boudin(16+s*2.4, 19, 1., 16+s*pied, 28-abs(s)*1.6, 1.1, T, z=i*.12), boudin(16+s*2.2, 19, .95, x*.92+16*.08, y+4, .85, T, z=i*.12)]+tetes(x, y, s, i, r)
    return L+[boudin(12.6, 19.4, 1.7, 19.4, 19.4, 1.7, lien, z=5, g=8)]
def ble():
    def tete(x, y, s, i, r): return [boule(x-s*1.4*q, y+2.6*q-1, 1.75, 1.6, EPI, z=2+i*.4+q*.05, g=i+20) for q in range(4)]+[boudin(x, y-1, .5, x+s*2.6, y-4.6, .4, EPI, z=1+i*.4, g=i+20)]
    return rends(gerbe(EPI, tete))
def lin():
    def tete(x, y, s, i, r): return [boule(x+a, y+b, 1.7, 1.7, LIN, z=3+i*.4, g=i+20, borne=(1, 3)) for a, b in ((0, -1.7), (1.8, .3), (-1.8, .3), (0, 1.9))]+[boule(x, y+.2, .8, .8, EPI, z=8+i*.4, g=i+20, borne=(3, 4))]
    return rends(gerbe(HERBE, tete, TOILE, 7, 13, 10))
def herbes():
    def feuille(x0, y0, x1, y1, w, z): mx, my = (x0+x1)/2, (y0+y1)/2; a = math.degrees(math.atan2(y1-y0, x1-x0)); l = math.hypot(x1-x0, y1-y0)/2; return dict(boule(mx, my, l, w, HERBE, a, z=z, e=2.2, g=int(z*10)), dt=lambda u, v: 1 if abs(v) < .5 else 0)
    F = [feuille(16, 21, x, y, 3.1, 1+i*.3) for i, (x, y) in enumerate(((3, 15), (29, 15), (6, 7), (26, 7)))]+[feuille(16, 21, 12, 3.4, 2.8, 2.6), feuille(16, 21, 20.6, 3.4, 2.8, 2.9)]; B = gam('8ca890 c4d4c8 eef4f0 ffffff ffffff'); fl = []
    for i, (x, y) in enumerate(((16, 7), (10, 11.6), (22, 11.6))): fl += [boudin(16, 20, .8, x, y, .8, HERBE, z=4)]+[boule(x+a, y+b, 1.6, 1.6, B, z=6+i, g=40+i) for a, b in ((0, -2.3), (2.2, -.7), (1.4, 1.8), (-1.4, 1.8), (-2.2, -.7))]+[boule(x, y, 1, 1, OR, z=9+i, g=40+i, borne=(3, 4))]
    return rends(F+fl+[boudin(16+s*1.6, 20, 1, 16+s*4, 28.6-abs(s), 1.1, HERBE, z=2) for s in (-1, 0, 1)]+[boudin(13.2, 20.6, 1.6, 18.8, 20.6, 1.6, TOILE, z=7, g=60)])
def poisson():
    d = lambda u, v: 1 if (int(u+20)+int(v+20)*2) % 5 == 0 and u < 5 else 0
    L = [plaque([(8, 20), (2, 17), (1.5, 24), (4, 29), (9.5, 24.5)], ECAILLE, z=0, g=1), plaque([(12, 12.5), (17, 7), (21, 9.5), (19, 13)], ECAILLE, z=0, g=2), boule(16.6, 16, 11.6, 5.9, ECAILLE, -32, z=2, e=5, dt=d, g=3), dict(boule(17.6, 18.4, 9.6, 3.5, VENTRE, -32, z=2.8, e=4.6, g=3)), plaque([(14, 18), (12, 23.5), (18, 21)], ECAILLE, z=8, g=5)]
    def r(px):
        for x, y in ((21, 8), (22, 9), (22, 10), (23, 11), (23, 12), (23, 13)): px[x, y] = tuple(ECAILLE[0])
        for x, y, c in ((25, 9, NOIR[0]), (26, 9, NOIR[0]), (25, 10, NOIR[0]), (26, 10, NOIR[0]), (26, 9, VENTRE[4])): px[x, y] = tuple(c)
    return rends(L, r)
def viande():
    """un gigot cru : le rouge, son gras, l'os"""
    L = [boudin(20.5, 10.5, 2, 26.4, 5.4, 1.7, OS, z=1, g=1), boule(26.6, 3.8, 2.1, 2, OS, z=1.5, g=1), boule(28.4, 6.2, 2, 2.1, OS, z=1.6, g=1), boule(13, 18, 11.2, 9, GRAS, -38, z=1.5, e=6, g=2), boule(12, 18.6, 9.4, 7.2, CHAIR, -38, z=3, e=5.6, g=2, dt=lambda u, v: 1 if (int(u*.5+20)+int(v+20)) % 6 == 0 else 0), dict(boule(9.4, 20.6, 2.7, 2.2, OS, -38, z=9, e=1, g=7), ton=lambda u, v: 1 if u*u+v*v < 1.6 else 3)]
    return rends(L)
def laine():
    r = random.Random(2); L = [boule(16, 18, 11, 8.6, LAINE, z=0, e=6, g=1)]+[boule(16+math.cos(a)*q*8.6, 17.6+math.sin(a)*q*6.4, 4.4, 4, LAINE, z=2+q*-1.2+r.random(), e=4, g=1) for k in range(13) for a, q in ((k*2.4, (.35, .75, .98)[k % 3]),)]
    def ret(px):
        for x, y in ((11, 13), (12, 12), (13, 12), (14, 13), (14, 14), (19, 17), (20, 16), (21, 16), (22, 17), (22, 18), (12, 20), (13, 19), (14, 19), (15, 20)):
            if px[x, y] != N: px[x, y] = tuple(LAINE[1])
    return rends(L, ret)
def farine():
    d = lambda u, v: -1 if abs(u-3.4-v*.1) < .55 or abs(u+4.2+v*.12) < .55 else 0
    L = [boule(16, 20.4, 10, 8.4, TOILE, z=0, e=7, g=1, dt=d), boudin(13.4, 11.6, 3.6, 18.6, 11.6, 3.6, TOILE, z=1, g=1), plaque([(10.4, 4.6), (14, 6.4), (16, 4), (18.4, 6.4), (22, 4.6), (19.4, 11), (12.6, 11)], TOILE, z=2, g=2), boudin(12, 11.2, 1.3, 20, 11.2, 1.3, LIEN, z=7, g=3)]
    L += [boule(16+s*2.3, 25-q*2.6, 1.7, 1.2, EPI, s*-40, z=9, g=5) for q in range(3) for s in (-1, 1)]+[boudin(16, 27, .7, 16, 16.6, .7, EPI, z=9.4, g=5)]
    return rends(L)
# ─── ce qui se mange ───
def entailles(P, T): return lambda px: [px.__setitem__(p, tuple(c)) for q, c in ((P, T[4]), ([(x-1, y+1) for x, y in P], T[1])) for p in q if px[p][3] and px[p] != N]
def pain(): P = [(10+k*5+i, 17-k*2-i) for k in range(3) for i in range(4)]; return rends([boule(16, 17.6, 12.4, 7.6, CROUTE, -22, z=0, e=7, g=1)], entailles(P, CROUTE))
def garni(quoi):
    """un pain fendu dans sa longueur, et ce qu'on y a mis, qui dépasse des deux bouts"""
    k = -20; c, d = math.cos(math.radians(k)), math.sin(math.radians(k)); W = lambda u, v: (16+u*c-v*d, 16.4+u*d+v*c)
    L = [boule(*W(0, 4.4), 11.6, 5.6, CROUTE, k, z=0, e=5, g=1), boule(*W(0, 2), 10.8, 3.4, MIE, k, z=3.6, e=2, g=1), boule(*W(0, -5), 11.4, 5.4, CROUTE, k, z=9, e=5, g=6)]
    if quoi == 'poisson': L += [plaque([W(-9, -1), W(-14.6, -4.4), W(-14.4, 3.6)], ECAILLE, z=6, g=4), boule(*W(1, -.4), 13.4, 2.9, ECAILLE, k, z=6, e=2.6, g=4, dt=lambda u, v: 1 if (int(u+30)+2*int(v+9)) % 5 == 0 else 0)]
    else: L += [boule(*W(-8+i*5, .2+(i % 2)*.8), 3.5, 2.5, CUIT, k, z=6+i*.1, e=3, g=4) for i in range(4)]+[boudin(*W(9, 0), 1.3, *W(13, -1), 1.1, OS, z=6, g=5), boule(*W(13.6, -2.2), 1.5, 1.4, OS, z=7, g=5), boule(*W(14, .2), 1.4, 1.4, OS, z=7, g=5)]
    def r(px):
        entailles([(10+j*5+i, 12-j*2-i) for j in range(3) for i in range(3)], CROUTE)(px)
        if quoi == 'poisson':
            x, y = map(int, W(11.4, -.9)); px[x, y] = tuple(NOIR[0]); px[x, y+1] = tuple(NOIR[0]); px[x+1, y] = tuple(VENTRE[4])
    return rends(L, r)
def assiette(): return [boule(16, 21, 14, 7.4, BOL, z=0, e=5, g=1), dict(boule(16, 19.6, 11.8, 5.2, BOL, z=5.2, e=.6, g=1), ton=lambda u, v: 1 if v < -2.4 else 2)]
def poisson_herbes():
    d = lambda u, v: 1 if (int(u+20)+int(v+20)*2) % 5 == 0 and u < 4 else 0
    L = assiette()+[plaque([(7.6, 17), (3, 13), (3, 21)], ECAILLE, z=8, g=3), boule(16.4, 16.6, 9.6, 4.2, ECAILLE, -6, z=8, e=4, g=3, dt=d), boule(17, 18.4, 7.6, 2.2, VENTRE, -6, z=9.6, e=2.6, g=3)]+[boule(x, y, 3.6, 1.6, HERBE, a, z=13, e=1.4, g=5+i) for i, (x, y, a) in enumerate(((11, 13, -40), (16, 11.6, 20), (13.6, 20, 24), (20, 20.6, -20)))]
    return rends(L, lambda px: [px.__setitem__(p, tuple(c)) for p, c in (((23, 14), NOIR[0]), ((23, 15), NOIR[0]), ((22, 14), NOIR[0]), ((23, 14), VENTRE[4]))])
def brochette(herbes_=False):
    L = [boudin(3.6, 28.4, .9, 28, 4, .9, CHENE, z=0, g=1)]; C = [(8.6, 23.4), (13.4, 18.6), (18.2, 13.8), (23, 9)]
    for i, (x, y) in enumerate(C): L.append(boule(x, y, 4.6, 4, CUIT, -45+(i % 2)*24, z=2, e=4, g=2+i, dt=lambda u, v: -1 if abs(u-v*.3-1) < .6 else 0))
    if herbes_: L += [boule((a+c)/2, (b+d)/2, 4.7, 1.7, HERBE, 45, z=6, e=1.6, g=10+i, dt=lambda u, v: 1 if abs(v) < .5 else 0) for i, ((a, b), (c, d)) in enumerate(zip(C, C[1:]))]
    return rends(L)
def biere():
    d = lambda u, v: -1 if int(u+20.5) % 5 == 0 else 0
    corps = plaque([(6, 9), (21, 9), (21.6, 28), (5.4, 28)], CHENE, z=0, h=4, b=4, g=1, dt=d); L = [corps]+anneau(22, 18, 5.4, 5.6, 1.7, CHENE, -90, 90, 12, g=2, z=-1)
    for y in (13, 24): L.append(boudin(6.4, y, 1.4, 20.8, y, 1.4, FER, z=4.6, g=3))
    M_ = gam('c8a860 e8d8a8 fbf4dc ffffff ffffff'); L += [boule(x, y, r, r*.85, M_, z=6, e=r, g=4) for x, y, r in ((8.6, 8, 3.6), (13.6, 6.4, 4.2), (18.6, 8, 3.6), (7, 11.4, 1.9))]; return rends(L)
def potion():
    L = [boule(16, 20.4, 9, 8.2, VERRE, z=0, e=7, g=1), plaque([(12.8, 6.6), (19.2, 6.6), (19.2, 14), (12.8, 14)], VERRE, z=0, h=3, b=2.6, g=1), boule(16, 21, 7.6, 6.6, POT, z=2.4, e=6, g=1), boudin(12.6, 7.4, 1.4, 19.4, 7.4, 1.4, VERRE, z=4, g=2), plaque([(13.4, 2.4), (18.6, 2.4), (18.2, 6.4), (13.8, 6.4)], CHENE, z=1, h=2, b=1.6, g=3), boudin(12.8, 12.4, 1, 19.2, 12.4, 1, LIEN, z=5, g=4)]
    def r(px):
        for x in range(9, 24):
            for y in range(15, 18):
                if px[x, y] in [tuple(c) for c in POT]: px[x, y] = tuple(POT[1] if y == 17 else VERRE[2])
        for p in ((12, 20), (12, 21), (13, 19)): px[p] = tuple(POT[4])
        for p in ((19, 22), (17, 24), (20, 20)): px[p] = tuple(POT[4])
        for p in ((21, 17), (22, 18), (22, 19), (18, 9), (18, 10)): px[p] = tuple(VERRE[4])
    return rends(L, r)
# ─── ce qu'on porte ───
def outil(palier):
    import outils as O
    im = Image.new('RGBA', (T_, T_)); px = im.load(); P = O.dessin('outil', palier, 1, 45); xs, ys = [p[0] for p in P], [p[1] for p in P]; dx, dy = 16-(min(xs)+max(xs)+1)//2, 16-(min(ys)+max(ys)+1)//2
    for (x, y), c in P.items():
        if 0 <= x+dx < T_ and 0 <= y+dy < T_: px[x+dx, y+dy] = tuple(c)
    return im
def armure(niv):
    """le lot de protections, résumé par sa pièce la plus parlante, le gant : une manchette, le dos de la main, quatre doigts, le pouce ; la matière dit le niveau"""
    a, b, c = {1: (gam('5c3410 8e5a22 c08440 e0ac68 f8d8a4'), LAINE, CUIR), 2: (CUIR, TOILE, FER), 3: (FER, gam('0c2a5c 1c4c98 2c74dc 7cb4f4 c8e4ff'), OR)}[niv]
    L = [plaque([(8.6, 27.4), (5.6, 18), (21.4, 18), (19.6, 27.4)], a, z=0, h=3, b=3, g=1), boudin(8, 27, 1.9, 20.2, 27, 1.9, b, z=2, g=2), boudin(5.4, 18, 2, 21.6, 18, 2, b, z=4, g=3), boule(15, 13.4, 7, 5.4, a, z=1, e=5, g=4)]+[boudin(9.6+k*3.7, 11, 1.9, 9.4+k*3.9, (6, 4, 4.2, 6)[k], 1.8, a, z=3+k*.1, g=5+k) for k in range(4)]+[boudin(21.4, 15.6, 2.1, 26, 10.8, 1.9, a, z=4, g=10)]
    if niv > 1: L += [boule(9.6+k*3.7, 11.6, 1.2, 1.2, c, z=9, g=12, borne=(2, 4)) for k in range(4)]+[boule(13.4, 22.6, 1.6, 1.6, c, z=7, g=13, borne=(2, 4))]
    return rends(L)
def sac(niv):
    if niv == 1:
        T = gam('4a2c12 744418 a8682f d08a48 eab478'); L = [boudin(7.6, 14, 1.5, 7, 25, 1.4, FONCE, z=-1, g=1), boudin(24.4, 14, 1.5, 25, 25, 1.4, FONCE, z=-1, g=1), boule(16, 19.4, 9.6, 9.4, T, z=0, e=7, g=2), plaque([(7.4, 9.4), (16, 6.8), (24.6, 9.4), (24.8, 16), (16, 19.8), (7.2, 16)], T, z=7, h=3, b=3, g=3), plaque([(14.4, 16), (17.6, 16), (17.6, 22), (14.4, 22)], OR, z=12, g=4)]+anneau(16, 6.4, 3.2, 3, 1.1, FONCE, 180, 360, 10, g=5, z=-1); return rends(L)
    B, F = gam('4a2c12 74481f 9c6c3c c08c50 e4b87c'), gam('3c4450 687080 94a0ac c4ccd6 f0f4f8'); h = 6 if niv == 2 else 2; d = lambda u, v: -1 if int(v+40) % 5 == 0 else 0
    L = [plaque([(5.6, h), (26.4, h), (26.4, 28), (5.6, 28)], B, z=0, h=3, b=2, g=1, dt=d)]+[plaque([(a, h-.6), (a+4, h-.6), (a+4, 28.6), (a, 28.6)], F, z=3, g=2) for a in (4.4, 23.6)]
    if niv == 2: L += [boudin(5, 15.4, 1.5, 27, 15.4, 1.5, F, z=4, g=3), plaque([(13.6, 13), (18.4, 13), (18.4, 19), (13.6, 19)], OR, z=6, g=4)]
    else:
        for y in (4.4, 12.6, 20.8): L += [plaque([(8.8, y), (23.2, y), (23.2, y+6.6), (8.8, y+6.6)], B, z=2.4, h=2.4, b=1.4, g=5+int(y)), boule(16, y+3.4, 1.7, 1.5, OR, z=6, g=6+int(y))]
    return rends(L)
def oeuf(): return rends([boule(16, 17.6, 7.6, 9.8, OR, z=0, e=7, g=1)], lambda px: [px.__setitem__(p, tuple(OR[4])) for p in ((19, 11), (20, 12), (20, 13), (19, 12))])
def corps_de_poule():
    """la poule d'or du sac, sans sa queue : la même que sur l'île (`poule_anime.py`), en plus grand"""
    B = gam('8a4208 c06a10 f09428 ffc060 ffe8a8')
    L = [boule(18, 20, 7.8, 5.6, PLUME, -8, z=20, e=6, g=52), boudin(22, 18, 3.6, 23.8, 12, 3, PLUME, z=21, g=52), boule(24, 10.8, 3.5, 3.3, PLUME, z=22, g=52), boule(15.8, 19.8, 5, 3.2, PLUME, 14, z=27, e=2.6, g=54)]
    L += [plaque([(26.4, 9.8), (30.2, 11.4), (26.4, 13)], B, z=24, g=56), boule(26, 14.8, 1.3, 1.9, ROUGE, z=26, g=57)]
    return L+[boudin(x, 25, .9, x, 28, .9, B, z=18, g=58+i) for i, x in enumerate((15.4, 20.4))]+[boudin(x-.6, 28.4, .6, x+1.8, 28.4, .6, B, z=18, g=58+i) for i, x in enumerate((15.4, 20.4))]
def oeil(px):
    for p, c in (((23, 10), N), ((24, 10), (255, 255, 255, 255)), ((23, 11), N), ((24, 11), N)): px[p] = c
def paonne():
    """la roue ouverte, une émeraude au bout de chaque plume"""
    L = []; E_ = gam('0a4a30 0f7a4c 1fae6c 4fdc98 c8ffe0')
    for i, a in enumerate((218, 180, 142, 107, 74)):
        c, s = math.cos(math.radians(a)), -math.sin(math.radians(a)); r = (8.4, 9.8, 12, 13.6, 13.6)[i]; x, y = 14.4+c*r, 19+s*r
        L += [boudin(14.4+c*3, 19+s*3, 1.3, x, y, 2.3, PLUME, z=i*.8, g=1+i), boule(x, y, 2.6, 2.6, PLUME, z=i*.8+.3, g=1+i), boule(x, y, 1.5, 1.5, E_, z=i*.8+5, g=1+i, borne=(1, 3))]
    return rends(L+corps_de_poule()+[boule(x, y, 1.5, 1.6, ROUGE, z=23, g=55) for x, y in ((21.8, 7.4), (24, 6.4), (26, 7.6))], oeil)
def oiseau_de_feu():
    """de longues plumes en arc, la huppe au vent"""
    L = []
    for i, (h, l, b, e) in enumerate(((1.6, 2.6, 15, 1.4), (7, 3.4, 21, 1.4), (12.6, 6, 25, 1.3))):      # le haut de l'arc, son bout à gauche, où il retombe
        P = [(16, 18), (15.4-i, h+1), (l+7, h), (l+1.2, h+2.4), (l+.6, b)]; Q = []
        for k in range(17):
            u = k/16; q = P
            while len(q) > 1: q = [((1-u)*m[0]+u*n[0], (1-u)*m[1]+u*n[1]) for m, n in zip(q, q[1:])]
            Q.append(q[0])
        L += [boudin(*m, e+.3-abs(k-6)*.03, *n, e+.3-abs(k-5)*.06, PLUME, z=i*6, g=1+i) for k, (m, n) in enumerate(zip(Q, Q[1:]))]
    H = [boudin(23.2, 8, 1.2, x, y, .8, ROUGE, z=23+i*.1, g=60+i) for i, (x, y) in enumerate(((19, 5.4), (21.8, 3.4), (25, 3.4)))]
    return rends(L+corps_de_poule()+H, oeil)
def poule():
    L = [plaque([(9, 18), (2.6, 9), (6.4, 8.6), (4.4, 5), (11.6, 9), (14, 15)], PLUME, z=0, g=1), boule(15, 19, 9.4, 6.8, PLUME, -8, z=1, e=6, g=2), boudin(21, 16, 4, 23.4, 9, 3.2, PLUME, z=2, g=2), boule(23.6, 8.6, 3.8, 3.5, PLUME, z=3, g=2), boule(13, 18.4, 5.8, 3.7, PLUME, 14, z=7, e=2.6, g=4)]
    L += [boule(x, y, 1.5, 1.6, ROUGE, z=4, g=5) for x, y in ((21, 4.6), (23.4, 3.6), (25.6, 4.8))]+[plaque([(26.4, 7.6), (30.4, 9.4), (26.4, 11)], gam('8a4208 c06a10 f09428 ffc060 ffe8a8'), z=4, g=6), boule(26, 12.6, 1.3, 1.9, ROUGE, z=6, g=7)]+[boudin(x, 24, .9, x, 28, .9, OR, z=0, g=8+i) for i, x in enumerate((13, 18))]+[boudin(x-.6, 28.6, .8, x+2.4, 28.6, .8, OR, z=0, g=8+i) for i, x in enumerate((13, 18))]
    return rends(L, lambda px: [px.__setitem__(p, c) for p, c in (((24, 8), N), ((24, 9), N), ((25, 8), (255, 255, 255, 255)), ((25, 9), N))])
OBJETS = [("ce qui se récolte", [('bûche', buche), ('pierre', pierre), ('minerai de fer', minerai), ('blé', ble), ('poisson', poisson), ('viande de mouton', viande), ('laine', laine), ('lin', lin), ('ail des ours', herbes)]),
 ("ce qui se mange", [('farine', farine), ('pain', pain), ('pain au poisson', lambda: garni('poisson')), ('pain au mouton', lambda: garni('mouton')), ('poisson aux herbes', poisson_herbes), ('brochette', brochette), ('brochette aux herbes', lambda: brochette(True)), ('bière', biere), ('potion', potion)]),
 ("ce qu'on fabrique et ce qu'on porte", [(n, functools.partial(outil, k)) for k, n in enumerate(('vieil outil', 'outil de bois', 'outil de pierre', 'outil de fer'))]+[(f'armure {k}', functools.partial(armure, k)) for k in (1, 2, 3)]),
 ("les sacs, l'or", [(n, functools.partial(sac, k)) for k, n in ((1, 'sac'), (2, 'coffre ferré'), (3, 'grand coffre'))]+[("œuf d'or", oeuf), ("la poule d'or : la paonne", paonne), ("la poule d'or : l'oiseau de feu", oiseau_de_feu)])]
def case(n=36):
    """une case du sac : du cuir, un creux"""
    im = Image.new('RGBA', (n, n), tuple(FONCE[1])); d = ImageDraw.Draw(im); d.rectangle((0, 0, n-1, n-1), outline=N); d.rectangle((1, 1, n-2, n-2), outline=tuple(CUIR[3])); d.rectangle((2, 2, n-3, n-3), outline=N); d.rectangle((3, 3, n-4, n-4), fill=tuple(gam('3a2616')[0])); d.line((3, n-4, n-4, n-4), fill=tuple(FONCE[2])); d.line((3, 3, 3, n-4), fill=tuple(FONCE[2])); return im
def planche():
    n = max(len(l) for _, l in OBJETS); im = Image.new('RGBA', (n*40+12, len(OBJETS)*42+12), tuple(gam('241810')[0]))
    for j, (_, l) in enumerate(OBJETS):
        for i, (nom, f) in enumerate(l): im.alpha_composite(case(), (8+i*40, 8+j*42)); im.alpha_composite(f(), (10+i*40, 10+j*42))
    return im
if __name__ == '__main__': a = planche(); a.resize((a.width*4, a.height*4), 0).convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else art_('objets.png'))
