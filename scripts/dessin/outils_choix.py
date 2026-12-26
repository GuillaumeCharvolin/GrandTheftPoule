"""Remue-méninges (26/12) : trois façons de tenir, la pierre et le fer, l'outil du tisserand. python3 outils_choix.py -> art/patrons/outils-choix-*.png"""
import sys; sys.dont_write_bytecode = True
import os
from math import cos, sin
import lambda_ as L, protections as P, outils as O
from PIL import Image, ImageDraw
hx, gam = P.hx, P.gam; PE, DI = O.PENTE, O.DIAG
def vues(l): return {d: (b, e, c, a, dec, dev, s) for d, (b, e, dec, a, c, dev, s) in l.items()}
#            bras, élan du bras, décalage de l'objet, penché, côté, devant, biais
A = vues({'S': (0, (0, 0), (0, 0), PE, -1, True, 1), 'SE': (0, (0, 0), (0, 0), PE, -1, True, .8), 'E': (0, (4, 1), (0, 0), DI, 1, True, 1), 'NE': (1, (1, 0), (0, 0), PE, 1, True, .8),
          'N': (1, (0, 0), (0, 0), PE, 1, False, 1), 'NO': (0, (0, 0), (0, 0), PE, 1, False, .8), 'O': (1, (4, 1), (0, 0), DI, -1, False, 1), 'SO': (1, (1, 0), (0, 0), PE, -1, False, .8)})
B = vues({'S': (0, (-4, 2), (0, 0), 0, -1, True, 1), 'SE': (0, (-4, 2), (0, 0), 0, -1, True, .8), 'E': (0, (7, 2), (0, 0), DI, 1, True, 1), 'NE': (1, (4, 2), (0, 0), PE, 1, True, .8),
          'N': (1, (4, 2), (0, 0), 0, 1, False, 1), 'NO': (0, (-4, 2), (0, 0), 0, 1, False, .8), 'O': (1, (5, 2), (0, 0), DI, -1, False, 1), 'SO': (1, (4, 2), (0, 0), PE, -1, False, .8)})
C = vues({'S': (0, (-1, 1), (-3, 0), 0, -1, True, 1), 'SE': (0, (-1, 1), (-3, 0), 0, -1, True, .8), 'E': (0, (4, 1), (3, 0), DI, 1, True, 1), 'NE': (1, (1, 1), (3, 0), PE, 1, True, .8),
          'N': (1, (1, 1), (3, 0), 0, 1, False, 1), 'NO': (0, (-1, 1), (3, 0), 0, 1, False, .8), 'O': (1, (4, 1), (-3, 0), DI, -1, False, 1), 'SO': (1, (1, 1), (-3, 0), PE, -1, False, .8)})
def tient(me, ou, objet, dir, V, palier=3, pas=0, marche=None, peint=O.peint):
    bras, elan, cote, angle, (ax, ay), devant, serre = V[dir]; c = O.gant(me, ou, 0, None); O.U.face(me); L.TIENT.clear(); L.TIENT[bras] = elan
    try: i = O.corps(me, ou, dir, 0, 0, pas, marche, None); L.rendu('A'); L.perso('2', dir, pas, marche, nu=True); x, y = L.DERNIER['prises'][bras]
    finally: L.TIENT.clear()
    x += O.DX; y += O.DY; im = Image.new('RGBA', (O.W, O.H)); f = O.forme(objet, cote, angle, serre)
    obj = lambda: (peint(im, f, x+ax, y+ay, palier, cote, angle), O.main(im, x, y, c))
    if not devant: obj()
    im.alpha_composite(i, (O.DX, O.DY))
    if devant: obj()
    return im
# la matière : quatre tons et du relief ; la pierre est brune, mouchetée, ébréchée, liée par une corde ; le fer est bleuté, poli, avec un reflet
MAT = {1: gam('f0c880 cc9654 a06c34 6c4420'), 2: gam('b4a898 8c8074 645a50 443c36'), 3: gam('ffffff c4d4e4 8098b4 4c6080')}
O.OBJETS.update({
 'hache2': [('b', O.barre(-6, 13)), ('m', [(8, -3), (11, -3), (12, 1), (14, 4), (13, 6), (11, 6), (10, 7), (7, 7), (5, 5), (7, 1)]), ('n', O.barre(7, 8, -2, 2)), ('n', O.barre(10, 11, -2, 2))],
 'pioche2': [('b', O.barre(-6, 13)), ('m', [(14, -3), (15, 1), (13, 5), (9, 8), (9, 6), (10, 3), (10, -3), (11, -5), (13, -5)]), ('n', O.barre(10, 11, -2, 2)), ('n', O.barre(12, 13, -2, 2))],
 'marteau2': [('b', O.barre(-5, 10)), ('m', [(8, -3), (13, -4), (14, 0), (13, 5), (9, 6), (7, 3), (7, -2)]), ('n', O.barre(8, 9, -2, 2)), ('n', O.barre(11, 12, -2, 2))],
 'ciseaux': [('m', [(2, -1), (15, -3.4), (15, -2), (4, 2)]), ('m', [(2, 1), (15, 3.4), (15, 2), (4, -2)]), ('r', [(3, -1), (1, -4), (-3, -5), (-5, -3), (-4, -1), (1, 0)]), ('r', [(3, 1), (1, 4), (-3, 5), (-5, 3), (-4, 1), (1, 0)])],
 'aiguille': [('f', O.barre(-5, 13)), ('f', [(-8, 0), (-5, -1), (-5, 1)]), ('f', [(12, -2), (15, -2), (17, 0), (15, 2), (12, 2)]), ('r', O.barre(13, 15, -.5, .5)), ('r', [(13, 0), (15, 0), (14, 5), (8, 7), (2, 5), (2, 4), (8, 5.6), (13, 4)])],
 'bobine': [('b', O.barre(-4, 4)), ('b', O.barre(3, 5, -4, 4)), ('r', O.barre(5, 12, -3, 3)), ('b', O.barre(12, 14, -4, 4))],
})
def relief(im, l, x0, y0, palier, cote, angle):
    O.peint(im, l, x0, y0, palier, cote, angle); p = im.load(); m = [w for w, c in l.items() if c.lower() == 'm']
    if not m: return
    xs, ys = [w[0] for w in m], [w[1] for w in m]; cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2; rx, ry = max(1, (max(xs)-min(xs))/2), max(1, (max(ys)-min(ys))/2); T = MAT[palier]
    for x, y in m:
        d = .5*(x-cx)/rx-.6*(y-cy)/ry; k = 0 if d > .55 else 1 if d > .05 else 2 if d > -.5 else 3
        if palier == 3:
            k = min(k, 2) if l[x, y] == 'm' else 0
            if (x+y-round(cx+cy)) in (0,) and k: k = 0                           # le reflet, en biais
        if palier == 2 and (x*7+y*13+x*y) % 5 == 0: k = min(3, k+1)              # le grain
        if palier == 1 and (x-y) % 3 == 0: k = min(3, k+1)                       # les veines
        p[x0+x, y0+y] = T[k]
def fond(w, h, ga, ti):
    im = Image.new('RGBA', (w, h), hx('4f7c34')); g = ImageDraw.Draw(im); g.rectangle((0, 0, w, ti-1), fill=hx('16240f')); g.rectangle((0, 0, ga-1, h), fill=hx('16240f')); return im
def tenir():
    l = [(n, V, me, ou, o) for n, V in (('A\nmain au bout\ndu bras', A), ('B\nbras tendu', B), ('C\nmain à côté\ndu manche', C)) for me, ou, o in (('bûcheron', 'plaines', 'hache'), ('garde', 'port', 'épée'))]
    CW, CH, GA, TI = 50, 40, 34, 8; dims = (GA+CW*8, TI+CH*6, GA, TI)
    txt = [(GA+CW*(k+.5), TI/2, d, 16, '#ffd84a') for k, d in enumerate(O.U.NOMS)]+[(GA/2, TI+CH*(2*j+1), l[2*j][0], 18, '#ffffff') for j in range(3)]
    def une(pas=0, ma=None):
        im = fond(*dims)
        for j, (_, V, me, ou, o) in enumerate(l):
            for k, d in enumerate(L.DIRS): im.alpha_composite(tient(me, ou, o, d, V, 3, pas, ma, relief if o != 'épée' else O.peint).crop((15, 12, 65, 52)), (GA+CW*k, TI+CH*j))
        for j in (1, 2): ImageDraw.Draw(im).rectangle((0, TI+CH*2*j-1, im.width, TI+CH*2*j), fill=hx('16240f'))
        return P.ecrit(im, txt, 4)
    une().save(os.path.join(L.D, 'outils-choix-tenir.png')); f = [une(i, 'V1').convert('RGB') for i in range(8)]; pal = f[0].quantize(255, dither=0); g = [x.quantize(palette=pal, dither=0) for x in f]
    g[0].save(os.path.join(L.D, 'outils-choix-tenir.gif'), save_all=True, append_images=g[1:], duration=80, loop=0)
def objets():
    CW, CH, GA, TI = 38, 40, 24, 8; im = fond(GA+CW*6, TI*2+CH*3+CH, GA, TI); txt = []; g = ImageDraw.Draw(im)
    for k, (o, me, ou) in enumerate((('hache', 'bûcheron', 'plaines'), ('pioche', 'mineur', 'port'), ('marteau', 'outilleur', 'plaines'))):
        txt.append((GA+CW*(2*k+1), TI/2, o, 20, '#ffd84a'))
        for j, n in enumerate((1, 2, 3)):
            for i, d in enumerate(('S', 'E')): im.alpha_composite(tient(me, ou, o+('2' if n == 2 else ''), d, B, n, peint=relief).crop((21, 12, 59, 52) if d == 'S' else (25, 12, 63, 52)), (GA+CW*(2*k+i), TI+CH*j))
    txt += [(GA/2, TI+CH*(j+.5), n, 20, '#ffffff') for j, n in enumerate(('bois', 'pierre', 'fer'))]; y = TI+CH*3; g.rectangle((0, y, im.width, y+TI-1), fill=hx('16240f')); txt.append((GA/2, y+TI+CH/2, 'tisserand', 14, '#ffffff'))
    for k, o in enumerate(('ciseaux', 'aiguille', 'bobine')):
        txt.append((GA+CW*(2*k+1), y+TI/2, f'{k+1}  '+{'aiguille': 'aiguille et fil', 'bobine': 'bobine de fil'}.get(o, o), 20, '#ffd84a'))
        for i, d in enumerate(('S', 'E')): im.alpha_composite(tient('tisserand', 'montagnes', o, d, B, 3, peint=relief).crop((21, 12, 59, 52) if d == 'S' else (25, 12, 63, 52)), (GA+CW*(2*k+i), y+TI))
    P.ecrit(im, txt, 6).save(os.path.join(L.D, 'outils-choix-matieres.png'))
if __name__ == '__main__': tenir(); objets()
