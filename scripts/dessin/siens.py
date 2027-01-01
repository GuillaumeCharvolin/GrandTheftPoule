# Les personnages déclinés du garde dessiné par l'utilisateur (art/patrons/rendus/1-gens.png, cases 1 à 3) :
# ses trois vues sont lues telles quelles ; Claude ajoute les deux vues de dos, puis change les couleurs, la tête et les accessoires.
# python3 scripts/dessin/siens.py -> art/patrons/declinaisons.png
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image
from pieces import hx
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'patrons')
L = {'#': '000000', 'A': 'dfe3e8', 'B': 'a4aab2', 'C': '6c727c', 'r': 'b80c04', 'd': '7c0402', 'k': '480000', 'S': 'ffb888', 's': 'e89a6c', 'z': 'a86440', 'y': 'ffd800', 'o': 'ffa800', 'b': '004eff', 'w': 'ffffff', 'R': 'e02010'}
W, H, HAUT, COU, PIED = 32, 40, 10, 22, 36      # la case ; le haut du crâne, la dernière rangée de la tête, les pieds
def lis(k):
    im = Image.open(os.path.join(D, 'rendus', '1-gens.png')).convert('RGBA'); x0, y0 = 12+44*k, 12; m = {hx(v): l for l, v in L.items()}
    return [''.join('.' if im.getpixel((x0+x, y0+y))[3] == 0 else m[im.getpixel((x0+x, y0+y))] for x in range(W)) for y in range(H)]
def cadre(t, x):
    """des rangées à partir du haut du crâne, calées à la colonne x"""
    return ['.'*W]*HAUT+[('.'*x+l).ljust(W, '.') for l in t.split()]+['.'*W]*(H-HAUT-len(t.split()))
SES = {'S': lis(0), 'SE': lis(1), 'E': lis(2)}
DOS = {
 'N': cadre('''....###########.... ..###AAAAAAAAA###.. .##BBBBBBBAAAAAA##. .#BBBBBBBBBAAAAAA#. .#BBBBBBBBBBAAAAA#. .#BBBBBBBBBBBAAAA#. .#BBBBBBBBBBBBAAA#. .#CBBBBBBBBBBBBBA#. .#CBBBBBBBBBBBBBB#. .#CCBBBBBBBBBBBBB#. .#CCCBBBBBBBBBBBC#.
 ..#CCCCBBBBBBBCC#.. .#################. #oyydkkkkkkkkdroyy# ##ddd#ddddddd#ddd## .#ddd#ddrrrdd#drr#. ##dd#ddrrrrrdd#dr## #ddr#ddrrrrrdd#drr# #drr#ddrrrrrdd#ddr# .##r#dddrrrddd#d##. #sS#dddddkddddd#sS# #zs##k##ddd##k##zs#
 .##..#CC###CC#..##. ....##C#...#C#.... ....#CB#...#CB#... ....#CC#...#CC#... .....##.....##....''', 7),
 'NE': cadre('''...#########.... .###AAAAAAA##... ##BBBBAAAAAA##.. #BBBBBBAAAAAA##. #BBBBBBBAAAAAA#. #CBBBBBBBAAAAA#. #CCBBBBBBBB#BA#. #CCBBBBBBBB#BB#. #CCBBBBBBBB#BB#. #CCCBBBBBBB#BB#. #CCCCBBBBBB#CB#. .#CCCCBBBB#CB#.. .#############..
 #oykkkkkkkkkyy#. ##dddddddkd#k#.. .#ddrrrrddd##k#. ##drddrrrrd##k#. #drr#ddrrrd#dk#. #ddd#ddrrrdd#k#. .####ddrrrdd#sS# .#sS#dddddd##zs# .#zs##kdd##..##. ..##.#C###C#.... .....#C#.#C#.... ....#BB#.#BB#... ....#CC#.#CC#... .....##...##....''', 9)}
VUES = {**SES, **DOS}
# la tête nue : sa face est lue dans art/patrons/rendus/visage.png (13 x 11) ; les quatre autres vues sont de Claude
def visage():
    im = Image.open(os.path.join(D, 'rendus', 'visage.png')).convert('RGBA'); m = {hx(c): l for c, l in (('000000', '#'), ('7a4420', 'A'), ('54290f', 'B'), ('321607', 'C'), ('ffb888', 'S'), ('e89a6c', 's'))}
    return [''.join('.' if im.getpixel((x, y))[3] == 0 else m[im.getpixel((x, y))] for x in range(im.width)) for y in range(im.height)]
TETES = {'S': visage(),
 'SE': '...#######... .##BAAAAAA##. #CBBBBAAAAAA# #CCBBBBAAAAA# #CCCBBBBBBBB# #CCCBBBBBBBB# #CCB###B##BB# #CCs###S##SS# #CCsSSSSSSSS# #CssSSSSSSSS# .##ssSSSSSS#.'.split(),
 'E': '...#######... .##BAAAAAA##. #CBBBBAAAAAA# #CCBBBBAAAAA# #CCCBBBBBBBB# #CCCBBBBBBBB# #CCCCBsS##S#. #CCCCssS##SS# #CCCCsSSSSSS# .#CCssSSSSS#. ..##ssSSSS#..'.split(),
 'NE': '...#######... .##BBAAAAA##. #CBBBBAAAAAA# #CCBBBBBAAAA# #CCBBBBBBBAA# #CCCBBBBBBBB# #CCCBBBBBBsB# #CCCCBBBBBsS# #CCCCBBBBCsS# #CCCCCBBBCss# .##CCCCCC#s#.'.split(),
 'N': '...#######... .##BBAAAAA##. #CBBBBBAAAAA# #CCBBBBBBAAA# #CCBBBBBBBBB# #CCCBBBBBBBB# #CCCBBBBBBBB# #CCCCBBBBBBC# #CCCCCBBBBCC# #sCCCCCCCCCs# .#sCCCCCCCs#.'.split()}
TONS = {'turquoise': '14a8a0 0a7470 044844', 'nuit': '3230b0 1e1a80 100c4c', 'vert': '4c9428 2f6a1a 1a4410', 'ocre': 'c88438 965c20 5e3610', 'violet': '9030a8 641e78 3c0c4a', 'brun': '8a5a30 643e1e 3e240e', 'blanc': 'f0e8d8 c8bca4 8c806a'}
POIL = {'brun': '7a4420 54290f 321607', 'roux': 'f07820 c05010 803004', 'blond': 'f8d060 d0a038 947020', 'noir': '4a4450 322c38 1c1820', 'blanc': 'ffffff d0d0d0 989898'}
PLUME = ['...........####....', '.......####RRrr##..', '......#RRRRrrrrdd#.', '......##RRrr##rrd#.']

def perso(v, habit=None, poil=None, peau=None, yeux=None, jambes=None, dore=True, plume=False, fond=0):
    """v : S SE E NE N ; poil : tête nue, celle de son visage ; dore=False : ni épaulettes ni insigne"""
    c = {l: hx(x) for l, x in L.items()}; g = [list(t) for t in VUES[v]]
    if poil:                                         # le casque s'en va, sa tête nue se pose sur le col
        for y in range(COU): g[y] = ['.']*W
        for y, l in enumerate(TETES[v]):
            assert len(l) == 13, (v, y, l)
            for x, a in enumerate(l): g[COU-11+y][10+x] = a
    if habit: c.update(zip('rdk', map(hx, TONS[habit].split())))
    if peau: c.update(zip('Ssz', map(hx, peau.split())))
    if yeux: c['b'] = hx(yeux)
    t = dict(c); j = dict(c)
    if poil: t.update(zip('ABC', map(hx, POIL[poil].split())))
    if jambes: j.update(zip('ABC', map(hx, TONS[jambes].split())))
    for y in range(H):
        for x in range(W):
            l = g[y][x]
            if y > COU and not dore and l in 'yo': g[y][x] = 'r' if y > 24 else 'd'
    if not dore and v == 'S':                        # le contour de l'insigne
        for x, y in ((19, 24), (20, 24), (18, 25), (18, 26), (19, 27)): g[y][x] = 'r'
    im = Image.new('RGBA', (W, H)); p = im.load()
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.': p[x, y] = (t if y <= COU else j if y > 31 else c)[g[y][x]]
    if plume:
        q = [l[::-1] for l in PLUME] if v in ('SE', 'E', 'NE') else PLUME; x0 = {'E': 8, 'SE': 9, 'NE': 9}.get(v, 7)
        for y, l in enumerate(q):
            for x, a in enumerate(l):
                if a != '.': p[x0+x, HAUT-4+y] = hx({**L, 'r': 'b80c04'}[a])
    return im
NOIRE, ROSE, BRUNE = '6e3e20 54290f 341806', 'ffcaa4 eeac84 b87850', 'b07448 8e5630 5e3418'
GENS = {'garde des plaines': {}, 'garde du port': dict(habit='turquoise', peau=NOIRE, yeux='30d8ff'), 'garde de la montagne': dict(habit='nuit', peau=ROSE), 'capitaine': dict(plume=True, peau=BRUNE), 'garde sans casque': dict(poil='brun'), 'paysan': dict(habit='vert', poil='brun', jambes='brun', dore=False), 'habitant': dict(habit='ocre', poil='roux', jambes='brun', dore=False, peau=ROSE), 'marchand': dict(habit='violet', poil='noir', jambes='brun', peau=BRUNE), 'ancien': dict(habit='brun', poil='blanc', jambes='brun', dore=False)}
ORDRE = [('S', 0), ('SE', 0), ('E', 0), ('NE', 0), ('N', 0), ('NE', 1), ('E', 1), ('SE', 1)]
def sens(k, **q):
    v, m = ORDRE[k]; im = perso(v, **q)
    if m: t = Image.new('RGBA', im.size); t.paste(im.transpose(Image.FLIP_LEFT_RIGHT), (1, 0)); im = t
    return im
def planche():
    im = Image.new('RGBA', (W*8, H*len(GENS)))
    for j, q in enumerate(GENS.values()):
        for k in range(8): im.alpha_composite(sens(k, **q), (W*k, H*j))
    return im
if __name__ == '__main__': i = planche(); i.save(os.path.join(D, 'declinaisons.png')); print(i.size)
