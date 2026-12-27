# Le capitaine dans les 8 directions du clavier, à la façon de HatHome : 8 orientations, 2 pas,
# et l'arme en pièce à part qui contient déjà la main ; elle tourne avec la direction et se retourne vers la gauche.
# On dessine 5 vues (bas, bas-droite, droite, haut-droite, haut) ; les 3 de gauche sont leur reflet.
# python3 scripts/dessin/heros8.py -> art/archives/planche-7-capitaine.png : une colonne par direction (S SE E NE N NO O SO),
# trois lignes (arrêt, pas 1, pas 2) pour chacun : cheveux, cheveux et épée, casque, casque et épée
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]      # archivé : lit les scripts du dossier d'au-dessus
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image
from pieces import ICI, hx
from capitaines import P, CAPE, COURT, BARBUTE, PLUME, EPEE, MAIN, r
W, H, C, PIED = 60, 68, 30, 50
VUES = ('S', 'SE', 'E', 'NE', 'N')
CORPS = {
 'S': [t if j not in (7, 8, 9) else {7: '...#drrrrrdd#kk#...', 8: '....#ddrrddd#k#....', 9: '.....##dd#dd##.....'}[j] for j, t in enumerate(CAPE[:10])],
 'SE': r('''..###dddd#k#yo##... .##dwrr#dd#k###k#.. .#dwrrr#yy#rd#dwk#. ##dwrrr#yy#rd#drk#. #dwrrrr##rrrd#drkk# #ddrrr#rrrrrd#dkk#. .#ddr#drrrrrdd#k#.. ..###ddrrrrddd##... ....##ddrrddk##.... .....##dd#dk##.....'''),
 'E': r('''.....###dddd###.... ....##ddwwrrd#y#... ...##ddwrrrrrd#o#.. ...#kddwrrrrrd#rd#. ...#kddrrrrrdd#rd#. ...#kkddrrrrd#rrd#. ....#k#ddrrd#rrd#.. ....##k#####rrd#... .....##kddrrdd#.... ......##dd##d#.....'''),
 'NE': r('''..###dddddddd###... .##ddddrrddddd#k#.. .#dwdd#drrrddd#dk#. ##drdd#ddrrrdd#dk#. #ddrdk#ddrrddd#dkk# #dddk##kddddddd#kk# .##k#kkddddddkk#k#. ...##kkddddddkk#... ....##kkdddkkk#.... .....##kk#kk##.....'''),
 'N': r('''..###ddddddddd###.. .##ddd#drrrd#dddk#. .#dwd#ddrrrdd#ddk#. ##dwd#ddrrrdd#dwk## #ddrd#dddrddd#drkk# #dddk#kdddddk#ddkk# .##k#kkdddddkk#k##. ...#kkdddddddkk#... ...##kkdddddkk##... .....##kk#kk##.....'''),
}
h = COURT[:4]
CHEVEUX = {
 'S': COURT,
 'SE': h+r('..#HHhhhHhhhhg#.. ..#HHhHzhhzhzz#.. ..#HHh###SS##S#.. ..#HHh###SS##S#.. ..#HhSSSSSSSSS#.. ..#gsSSSSSSSSS#.. ...#sSSSSSSSS#... ....#########....'),
 'E': h+r('..#HhhhhhHhhhh#.. ..#hhhhhHhzzhz#.. ..#hhhhgSSS##S#.. ..#hhhhgSSS##S#.. ..#hhgsSSSSSSSS#. ..#ggssSSSSSSS#.. ...#gssSSSSSS#... ....#########....'),
 'NE': h+r('..#HHhhhHhhhgg#.. ..#HHhhhhhhhgg#.. ..#HhhHhhhhggS#.. ..#HhhhhhhhggS#.. ..#hhhhhhhggsS#.. ..#hhhghhhgggs#.. ...#ghhghhggs#... ....#########....'),
 'N': h+r('..#HHhhHhhhhgg#.. ..#HHhhhhhhhgg#.. ..#HhhHhhhhhgg#.. ..#HhhhhhHhhgg#.. ..#Hhhhhhhhhgg#.. ..#ghhghhhghgg#.. ...#sghghghgs#... ....#########....'),
}
b = BARBUTE; f = [b[-1]]
CASQUE = {
 'S': b,
 'SE': b[:2]+r('''.##BBBBBBooyoAAA##. .#BBBBBBBBoyoBAAA#. ##BBBBBBBBBBBBAAA## #BBBBBB#########AA# #CBBBB#ssssssss#BA# #CCBB#ss###SS##s#A# #CCBB#ss###SS##s#A# ##CBB#ssSSSSSSss#A# .#CCB##sSSSSSs##B#. .#CCCB#sSSSSSs#CB#. ..#CCC#sSSSSSs#C#.. ...####sSSSSSs##...''')+f,
 'E': b[:2]+r('''.##BBBBBBBBBBooy##. .#BBBBBBBBBBBoyoA#. ##BBBBBBBBBBBBBAA## #BBBBBBBBB######### #CBBBBBBB#ssssssss# #CCBBBBB#ssSSS##SS# #CCCBBBB#ssSSS##SS# ##CCBBBB##sSSSSSSS# .#CCCBBBB#sSSSSSS#. .#CCCCBBB##sSSSS#.. ..#CCCCCB##sSSSS#.. ...###CCC##sSSS#...''')+f,
 'NE': b[:2]+r('''.##BBBBBBBBBAAAA##. .#BBBBBBBBBBBAAAA#. ##BBBBBBBBBBBBAAA## #BBBBBBBBBBBBBBAAA# #CBBBBBBBBBBBBB#BA# #CCBBBBBBBBBBBB#BA# #CCBBBBBBBBBBBB#BA# ##CCBBBBBBBBBBB#B## .#CCCBBBBBBBBBB#B#. .#CCCCBBBBBBBBC#C#. ..#yyyyyyyooooo##.. ...##CCCCCCCCC##...''')+f,
 'N': b[:2]+r('''.##BBBBBBBBBAAAA##. .#BBBBBBBBBBBAAAA#. ##BBBBBBBBBBBBAAA## #BBBBBBBBBBBBBBAAA# #CBBBBBBBBBBBBBBAA# #CCBBBBBBBBBBBBBBA# #CCBBBBBBBBBBBBBBB# ##CCBBBBBBBBBBBBC## .#CCCBBBBBBBBBBCC#. .#CCCCBBBBBBBBCCC#. ..#yyyyyyyoooooo#.. ...##CCCCCCCCC##...''')+f,
}
# les jambes : (colonne depuis l'axe, longueur) ; arrêt, pas 1, pas 2
JAMBES = {'S': (((-3, 3), (3, 3)), ((-3, 4), (3, 2)), ((-3, 2), (3, 4))), 'E': (((-2, 3), (2, 3)), ((-4, 3), (3, 3)), ((-1, 2), (1, 4)))}
JAMBES['N'] = JAMBES['S']; JAMBES['SE'] = (((-3, 3), (2, 3)), ((-4, 3), (3, 3)), ((-2, 2), (1, 4))); JAMBES['NE'] = JAMBES['SE']
# les mains nues : (x, y) depuis l'axe et le haut du corps ; la première est celle qui prend l'arme
MAINS = {'S': ((-9, 6), (6, 6)), 'SE': ((-8, 6), (5, 5)), 'E': ((-2, 6),), 'NE': ((5, 5), (-9, 5)), 'N': ((6, 6), (-9, 6))}
# l'arme : où est la main qui la tient, et si elle passe devant le corps
TENUE = {'S': ((-7, 5), True), 'SE': ((-2, 5), True), 'E': ((1, 5), True), 'NE': ((7, 2), False), 'N': ((8, 4), False)}

def diagonale(monte):
    """l'épée à 45 degrés, redessinée point par point (une rotation d'image baverait) ; (0, 0) est la main"""
    g = {}; s = -1 if monte else 1
    for d in range(4, 15): g[d, s*d] = 'A'; g[d+1, s*d] = 'w' if monte else 'w'; g[d, s*(d+1)] = 'B'
    g[15, s*15] = 'A'
    for e in range(-3, 4): g[3+e, s*(3-e)] = 'y' if e*s < 1 else 'o'
    for e in range(-3, 3): g[4+e, s*(3-e)] = 'o'
    for d in range(-1, 2): g[d, s*d] = 'L'; g[d+1, s*d] = 'l'
    g[-2, -2*s] = 'o'; g[-1, -2*s] = 'o'; g[-2, -1*s] = 'o'
    for x, y in list(g):
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)): g.setdefault((x+i, y+j), '#')
    return g
def grille(d, x0, y0): return {(i-x0, j-y0): l for j, t in enumerate(d) for i, l in enumerate(t) if l != '.'}
def tourne(g, v): return {{'E': (x, y), 'N': (y, -x), 'S': (-y, x)}[v]: l for (x, y), l in g.items()}

def vue(v, casque=False, arme=False, pas=0):
    im = Image.new('RGBA', (W, H)); px = im.load(); yc = PIED-13
    def pose(d, x, y):
        for (i, j), l in (d.items() if isinstance(d, dict) else grille(d, 0, 0).items()):
            if 0 <= C+x+i < W and 0 <= y+j < H: px[C+x+i, y+j] = hx(P[l])
    for j, l in enumerate((11, 15, 15, 17, 17, 15, 15, 11)):
        for i in range(l): px[C-l//2+i, PIED-3+j] = (0, 0, 0, 161)
    def epee():
        (x, y), _ = TENUE[v]; g = diagonale(v == 'NE') if v in ('SE', 'NE') else tourne(grille(EPEE, 3, 3), v)
        pose(g, x+1, yc+y+2); pose(MAIN, x, yc+y)
    for x, n in JAMBES[v][pas]:
        for j in range(n): pose(['#E#' if j == 0 else '#F#'], x-1, yc+9+j)
        pose(['.#.'], x-1, yc+9+n)
    devant = TENUE[v][1]
    if arme and not devant: epee()
    pose(CORPS[v], -9, yc)
    for k, (x, y) in enumerate(MAINS[v]):
        if not (arme and k == 0): pose(MAIN, x, yc+y-(1 if pas == k+1 else 0))
    if arme and not devant: pose(MAIN, TENUE[v][0][0], yc+TENUE[v][0][1])
    t = CASQUE[v] if casque else CHEVEUX[v]
    if casque: pose([l[::-1] for l in PLUME] if v in ('SE', 'E', 'NE') else PLUME, -9, yc-len(t)-4)
    pose(t, -(len(t[0])//2), yc-len(t))
    if arme and devant: epee()
    return im
SENS = [('S', 0), ('SE', 0), ('E', 0), ('NE', 0), ('N', 0), ('NE', 1), ('E', 1), ('SE', 1)]
def image(sens, casque=False, arme=False, pas=0):
    """sens : 0 bas, 1 bas-droite, 2 droite, 3 haut-droite, 4 haut, puis le reflet à gauche"""
    v, m = SENS[sens]; im = vue(v, casque, arme, pas)
    if m: t = Image.new('RGBA', im.size); t.paste(im.transpose(Image.FLIP_LEFT_RIGHT), (1, 0)); im = t      # l'axe reste au même endroit
    return im
def planche():
    im = Image.new('RGBA', (W*8, H*12))
    for k, (c, a) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
        for p in range(3):
            for s in range(8): im.alpha_composite(image(s, c, a, p), (W*s, H*(3*k+p)))
    return im
if __name__ == '__main__':
    for n, t, l in (('corps', CORPS, 19), ('cheveux', CHEVEUX, 17), ('casque', CASQUE, 19)):
        for v in VUES: assert all(len(x) == l for x in t[v]), (n, v, [(i, len(x)) for i, x in enumerate(t[v]) if len(x) != l])
    i = planche(); i.save(os.path.join(ICI, 'planche-7-capitaine.png')); print(i.size)
