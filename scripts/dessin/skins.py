# Les sprites de l'utilisateur, à peine rhabillés (art/modeles/) : ses poses ne sont pas redessinées, seules les couleurs et la coiffe changent.
# Comme dans HatHome, le corps n'a pas de mains : elles sont dans l'image de l'arme, une seule image que le jeu tourne.
# python3 scripts/dessin/skins.py -> art/planche-7-skins.png
# L'ordre des poses est celui de HatHome, en tournant : bas vers la droite, droite vers le bas, droite vers le haut, haut vers la droite, puis la gauche.
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image
from pieces import ICI, hx
from capitaines import P, PLUME, r
from humains_casque import CASQUE as TETES
OMBRE = (0, 0, 0, 161)
def charge(n): return Image.open(os.path.join(ICI, 'modeles', n)).convert('RGBA')
def teinte(px, x, y, table):
    k = '%02x%02x%02x' % px[x, y][:3]
    if px[x, y][3] == 255 and k in table: px[x, y] = hx(table[k])

def soldat(casque=False):
    """le soldat au béret d'Archibald : 8 poses de 19 x 32, et deux pas (une jambe levée d'un pixel)"""
    src = charge('archibald-soldat.png'); s = src.load(); poses = []
    habit = {'111111': '4a0402', '1e1e1e': '6c0604', '282828': '8c0804', '353535': 'b80c04', '404040': 'e02414'}
    bonnet = {'111111': '3c0302', '282828': 'a00a04', '353535': 'd01a0c'}; chausses = {'111111': '1c1a20', '1e1e1e': '2a2830', '282828': '3a3842'}
    for k in (7, 6, 5, 4, 3, 2, 1, 0):                # sa planche tourne dans l'autre sens que HatHome
        im = src.crop((19*k, 0, 19*k+19, 32)); px = im.load(); fond = [(x, y) for x in range(19) for y in range(32) if x in (0, 18) or y in (0, 31)]
        while fond:
            x, y = fond.pop()
            if 0 <= x < 19 and 0 <= y < 32 and px[x, y][:3] == (255, 255, 255) and px[x, y][3]:
                px[x, y] = (0, 0, 0, 0); fond += [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
        for y in range(32):
            for x in range(19):
                if px[x, y][:3] == (0x5e,)*3: px[x, y] = OMBRE
                elif y > 21 and px[x, y] == (255,)*4: px[x, y] = (0, 0, 0, 0)      # le fond enfermé entre les jambes
                elif y < 6: px[x, y] = hx('ffce00') if px[x, y] == (255,)*4 else px[x, y]; teinte(px, x, y, bonnet)
                elif y > 13: teinte(px, x, y, chausses if y > 21 and (x < 8 or x > 10) else habit)
        poses.append(im)
    out = []
    for k, im in enumerate(poses):
        cadre = Image.new('RGBA', (29, 42)); cadre.alpha_composite(im, (5, 10))
        if casque:                                   # le casque du garde, tourné comme la pose
            v = ('S', 'SE', 'NE', 'N')[min(k, 7-k)]; t = TETES[v]; px = cadre.load()
            for y in range(10, 24):
                for x in range(29): px[x, y] = (0, 0, 0, 0)
            for d, y0 in ((PLUME if v in 'SN' else [l[::-1] for l in PLUME], 24-19), (t, 24-15)):
                for j, l in enumerate(d):
                    for i, c in enumerate(l):
                        if c != '.': px[5+i if k < 4 else 23-i, y0+j] = hx(P[c])
        for pas in range(3):
            c = cadre.copy(); px = c.load()
            if pas:
                for x in range(9, 14) if pas == 1 else range(15, 20):      # la jambe levée : on enlève une rangée au milieu
                    col = [px[x, y] for y in range(34, 38)]; bas = px[x, 38] if px[x, 38][3] < 255 else OMBRE
                    for q in range(3): px[x, 34+q] = col[q+1] if col[q+1][3] == 255 or col[q][3] < 255 else OMBRE
                    px[x, 37] = OMBRE if 34 <= 37 else bas
            out.append((k, pas, c))
    return out, 29, 42, 1

def heros():
    """le héros de HatHome : 8 orientations x 2 pas, 78 x 96 ; le chapeau devient un chapeau de fer, le costume une tunique rouge"""
    src = charge('hathome-heros.png'); out = []
    fer = {'100647': 'c8ccd2', '0b042b': '949aa2', '03010b': '545a62', 'ededed': 'c01408'}
    rouge = {'1f0c93': 'c81408', '150861': '960a04', '150866': '960a04', '100647': '8a0804', '0e0543': '7c0804', '0b042b': '640604', '09032e': '520402', '07021c': '440302', '050217': '3a0302', '03010b': '300202', '03010f': '300202', 'ededed': 'ffce00'}
    chausses = {'0e0543': '3a3842', '09032e': '24222a'}
    for k in range(8):
        for pas in range(3):
            im = src.crop((78*(2*k+(pas == 2)), 0, 78*(2*k+(pas == 2))+78, 96)); px = im.load()
            for y in range(96):
                for x in range(78):
                    if px[x, y][3] == 0x67: px[x, y] = OMBRE
                    teinte(px, x, y, fer if y < 27 else rouge if y < 79 else chausses)
            xs = [x for x in range(78) if px[x, 8][3]]; a, b = min(xs), max(xs)      # la calotte s'arrondit
            for y in range(18):
                e = (15, 11, 9, 7, 6, 5, 4, 3, 3, 2, 2, 1, 1, 0, 0, 0, 0, 0)[y]
                for x in range(78):
                    if x < a+e or x > b-e: px[x, y] = (0, 0, 0, 0)
                    elif px[x, y][3] == 0: px[x, y] = (0, 0, 0, 255)
            bord = [(x, y) for y in range(18) for x in range(1, 77) if px[x, y][3] and (y == 0 or not px[x, y-1][3] or not px[x-1, y][3] or not px[x+1, y][3])]
            for x, y in bord: px[x, y] = (0, 0, 0, 255)
            out.append((k, pas, im))
    return out, 78, 96, 3

# l'épée et la main qui la tient, une seule image ; le bout de manche dépasse, comme sur le pistolet de HatHome
EPEE = r('''......###............... ......#y#############... #######y#wwwwwwwwwwww##. #oL###Ly#AAAAAAAAAAAAAA# ###sSs#o#BBBBBBBBBBBB##. ..#Ssz#o#############... ..#rRr###............... ..#ddr#................. ...###..................''')
def epee():
    im = Image.new('RGBA', (len(EPEE[0]), len(EPEE))); px = im.load()
    for j, t in enumerate(EPEE):
        for i, l in enumerate(t):
            if l != '.': px[i, j] = hx(P[l])
    return im
def planche(f):
    out, w, h, _ = f; im = Image.new('RGBA', (w*8, h*3))
    for k, p, i in out: im.alpha_composite(i, (w*k, h*p))
    return im
SKINS = [('Bonnet', lambda: soldat()), ('Casque', lambda: soldat(True)), ('Chapeau de fer', heros)]
if __name__ == '__main__':
    assert len({len(t) for t in EPEE}) == 1, [len(t) for t in EPEE]
    a = [planche(f()) for _, f in SKINS]; im = Image.new('RGBA', (max(i.width for i in a), sum(i.height for i in a))); y = 0
    for i in a: im.alpha_composite(i, (0, y)); y += i.height
    im.save(os.path.join(ICI, 'planche-7-skins.png')); print(im.size)
