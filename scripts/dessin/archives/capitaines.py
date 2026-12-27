# Essai : le même capitaine de sept façons, en mélangeant les styles des deux jeux de l'utilisateur (Archibald et HatHome).
# Les corps 1 à 4 reprennent ses sprites pixel par pixel ; 5 à 7 mélangent les deux jeux.
# python3 scripts/dessin/capitaines.py -> art/archives/essai-capitaines.png (dans l'ordre, taille réelle)
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]      # archivé : lit les scripts du dossier d'au-dessus
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image
from pieces import ICI, hx
r = lambda t: t.split()
W, H, PIED = 40, 52, 44
# R r d k rouges ; A B C E aciers ; y o O ors ; S s z peau ; w blanc
P = dict(zip('Rrdk', '#e02010 #b80c04 #7c0402 #480000'.replace('#', '').split())); P.update(zip('ABCE', 'dfe3e8 a4aab2 6c727c 3c4048'.split())); P.update(zip('yoO', 'ffd800 ffa800 c86c00'.split())); P.update(zip('Ssz', 'ffb888 e89a6c a86440'.split())); P.update({'#': '000000', 'w': 'ffffff', 'F': '262a30', 'G': '14161a'})
PLUME = r('...........####.... .......####RRrr##.. ......#RRRRrrrrdd#. ......##RRrr##rrd#.')
BARBUTE = r('''....###########.... ..###AAAAAAAAA###.. .##BBBBooyooAAAA##. .#BBBBBBoyoBBAAAA#. ##BBBBBBBBBBBBAAA## #BBBB#########BAAA# #CBB#sssssssss#BAA# #CC#s###sss###s#BA#
 #CC#s###SSS###s#BB# ##C#sssSSSSSsss#B## .#CC##sSSSSSs##BB#. .#CCC#sSSSSSs#CBB#. ..#CC#sSSSSSs#CC#.. ...###sSSSSSs###... ....###########....''')
# 1. le garde humain : son corps exact
GARDE = r('''..##ddd#ddd#ddd##.. .##RwwR#rrr#rrRR##. .#dwwr#rrryy#rrRd#. ###dd#rrryryr#dd### #Rr###drrrrrd###rR# #drr#r#d###d#r#rrd# .##d#rr#ddd#rr#d##. #Ss#drr#drd#rrd#Ss# #SS##d#drrrd#d##SS# .##..##rr#rr##..##.
 .....#r##.##r#..... .....#d#...#d#..... .....#d#...#d#..... ......#.....#......''')
# 2. le marchand rouge : la tête ronde devient un heaume, la pince une main, le badge de l'or
ROND = r('''....###########.... ...##rRRRRRRRR##... ..##rrrrRRddddR##.. ..#yyyyyyyooooooo.. .##R#####y#####d##. .#dR#ww##y##ww#Rw#. .#ddR####y####RwR#. .##dddww#y#rrrwr##. .#d##ddd#y#rr##dd#. .##d###d#y#d##dd##.
 ..#rdddd#y#ddrrr#.. ..##rrd##o##drr##.. ...##rrd#o#drr##... ....###########....'''.replace('ooooooo..', 'oooooo#..'))
CAPE = r('''..##dddd#k#yyoo###. .##dw##dd#k####k##. .#dw#yy#rd#ddrrwk#. ##dw#yy#rd##ddrwk## #dwrr##rrrd#dddrwk# #drr#rrrrrd#dd#dkk# .##r#rrrrrrd#d#k##. #Ss#drrrrrdd#kk#Ss# #sz##ddrrddd#k##sz# .##..##dd#dd##..##.
 .....#E##.##E#..... .....#F#...#F#..... .....#F#...#F#..... ......#.....#......''')
# 3. le robot noir : la grosse boîte devient un heaume carré, ses muscles une cuirasse
BOITE = r('''...#############... ..##BBBBByCCCCC##.. .##BBBBBByCCCCCC##. .#BBBBBBByCCCCCCE#. .#BBBBBBByCCCCCCE#. .#yyyyyyyyooooooO#. .#B######y######E#. .#B##ww##y##ww##E#. .#yyyyyyyyooooooO#.
 .#BBBBBBByCCCCCCE#. .#BB#B#BByCC#C#CE#. .#BBB#BBByCCC#CCE#. ..#BBBBBByCCCCCE#.. ...#############...''')
CUIR = r('''..##RRRRR#rrrrr##.. .##ECCCCC#CCCCCE##. .#ECB#BBB#BBB#BCE#. ##CB#C#######C#BC## #CCB#CCCC#CCCC#BCC# ##CC#CCBB#BBCC#CC## .##E#CB#####BC#E##. ...#CB#CC#CC#BC#... ...###ECBBCBC###... .....##EB#BE##.....
 .....#B##.##B#..... .....#C#...#C#..... .....#E#...#E#..... ......#.....#......''')
# 4. le garde vert aux yeux rouges, rouge et or, les épaulières en acier
VERT = '''......################......
.....##fffeeeeeeeefff##.....
....##ddejjkkllkkjjedd##....
....#acddejjkmmkkjeddca#....
...###ccddddkmmkddddcc###...
...#ee#accddddddddcca#ee#...
...##ce#####cccc#####ec##...
...#f#c#ggg######ggg#c#f#...
...#ce##ghhhh##hhhhg##ec#...
...#cdf##ghhh##hhhg##fdc#...
...##ce#d####ee####d#ec##...
....###f#deeeeeeeed#f###....
.....##e#cdeeeeeedc#e##.....
..####cde##d####d##edc####..
.##bba#cdde######eddc#abb##.
.#bbaaa###a######a###aaabb#.
.#baa##################aab#.
.##a##l#ffjkkllkkjff#l##a##.
..###mfe#feikmmkief#efm###..
...#kmed#feeeeeeeef#demk#...
...#kedc#e########e#cdek#...
...#kdci##feeeeeef##icdk#...
...#iji#de##eeee##ed#iji#...
....###ccdde####eddcc###....
....#da#acc#eeee#cca#ad#....
....#aa##a#deeeed#a##aa#....
.....##..###d##d###..##.....
.........#c##..##c#.........
.........#a#....#a#.........
.........#a#....#a#.........
..........#......#..........'''.translate(str.maketrans('abcdefghijklm', 'CBkdrRSwOoyyy')).split('\n')
# 5. HatHome : grand bord, ombre sous le chapeau, long torse étroit, bras détachés, jambes en blocs
CHAPEAU = r('''.........#######......... .......##AAABBBB##....... ......#AAAABBBBBBC#...... .....#AAABBBBBBBBCC#..... .....#rRRRRRRRrrrrd#..... .#######################. #AAAAAAAAAAAAAABBBBBBBC# .#######################.
 ......#zzzzzzzzzzz#...... ......#s###SSS###s#...... ......#s###SSS###s#...... ......#SSSSSSSSSSs#...... ......#sSSSSSSSSss#...... .......#sSSSSSSss#....... ........#########........'''.replace('#AAAAAAAAAAAAAABBBBBBBC#', '#AAAAAAAAAAAAAAABBBBBBBC#'))
LONG = r('''....####rrrwwwrrd####.... ....#dd#rrrrwrrrd#dk#.... ....#dd#rrrrwrrdd#dk#.... ....#dd#rrrrwrrdd#dk#.... ....#dd#rrrrrrrdd#dk#.... ....#dd#yyyyoyyoo#dk#.... ....#Ss#rrrrrrddd#Ss#.... ....####rrrrrrddd####.... .......#rrrrrdddd#.......
 .......###########....... .......#EFF#.#EFF#....... .......#EFF#.#EFF#....... .......#EFF#.#####....... .......#####.............''')
# 7. la pose du marchand de HatHome (les deux mains sur sa canne) : ici sur le pommeau de l'épée plantée
APPUI = r('''....##RRR#AAABB#rrd##.... ...#RRRRR#AAABB#rrrdd#... ...#RRr##AAAABBB##rrd#... ...#Rr#AAA#####BBB#dd#... ...#Rr##AAA#y#BBB##dd#... ...#Rr#B##SSSss##C#dd#... ...#Rr#BB#yyooo#CC#dd#... ...#Rr#BBB#AwB#CCC#dd#... ...#rr#rrr#AwB#ddd#dd#...
 ...#rr#####AwB#####dk#... ...#rr#EE##AwB##EE#dk#... ...#dd#EF##AwB##EF#kk#... ...####EF##AwB##EF####... ......####.#w#.####...... ............#............''')

def dresse(*morceaux):
    """empile les morceaux centrés, chacun recouvrant le précédent d'autant de rangées"""
    im = Image.new('RGBA', (W, H)); px = im.load(); lignes = {}; y = 0
    for d, mord in morceaux:
        y -= mord
        for t in d:
            for i, l in enumerate(t):
                if l != '.': lignes[W//2-len(t)//2+i, y] = l
            y += 1
    for j, l in enumerate((11, 15, 15, 17, 17, 15, 15, 11)):
        for i in range(l): px[W//2-l//2+i, PIED-3+j] = (0, 0, 0, 161)
    for (x, j), l in lignes.items():
        if 0 <= x < W and 0 <= PIED-y+1+j < H: px[x, PIED-y+1+j] = hx(P[l])
    return im
BLANC = [t.translate(str.maketrans('Rrd', 'wAB')) for t in PLUME]
ESSAIS = [dresse((PLUME, 0), (BARBUTE, 0), (GARDE, 0)), dresse((BLANC, 0), (ROND, 0), (CAPE, 0)), dresse((PLUME, 0), (BOITE, 0), (CUIR, 0)), dresse((BLANC, 0), (VERT, 0)),
          dresse((CHAPEAU, 0), (LONG, 0)), dresse((CHAPEAU, 0), (GARDE, 0)), dresse((PLUME, 0), (BARBUTE, 0), (APPUI, 0))]

# ---- le choix de l'utilisateur : le corps du 2, le visage du 6 avec des cheveux ou le casque du 1, l'épée avec UNE main collée dessus
P.update(zip('HhgLl', '7a4420 54290f 321607 a85a20 6e3410'.split()))
COURT = r('''.....#######..... ...##HHHhhhh##... ..#HHHHhhhhhhh#.. ..#HHHhhhhhhgg#.. ..#HHhhHhhhhgg#.. ..#HhzHhzhhzhg#.. ..#H###SSS###g#.. ..#H###SSS###g#.. ..#SSSSSSSSSSs#.. ..#sSSSSSSSSss#.. ...#sSSSSSSss#... ....#########....''')
LONGS = r('''......#######...... ....##HHHhhhh##.... ..##HHHHhhhhhhg##.. ..#HHHHhhhhhhhgg#.. .#HHHhhHhhhhhhhgg#. .#HHhzzhzzzhzzhgg#. .#HHh###SSS###hgg#. .#HHh###SSS###hgg#. .#HHhSSSSSSSsshgg#. .#Hh#sSSSSSSSs#hg#. .#Hh##sSSSSSs##hg#. ..##.#########.##..''')
BARBU = COURT[:8]+r('''..#HSSSSSSSSsg#.. ..#HhhhhhhhhGg#.. ..#HhhhSSShhgg#.. ...#hhhhhhhgg#... ....#hhhhhgg#.... .....#######.....'''.replace('G', 'g'))
EPEE = r('''......###............... ......#y#############... #######y#wwwwwwwwwwww##. #oLlLl#y#AAAAAAAAAAAAAA# #######o#BBBBBBBBBBBB##. ......#o#############... ......###...............''')
MAIN = r('.##. #Ss# #sz# .##.')
def sans(d, gauche=True, droite=True):
    """le corps sans une main ou les deux : la manche reste fermée"""
    d = [list(t) for t in d]
    for j, xs in ((7, (0, 1, 2)), (8, (0, 1, 2, 3)), (9, (1, 2))):
        for x in xs:
            if gauche: d[j][x] = '.'
            if droite: d[j][18-x] = '.'
    return [''.join(t) for t in d]
def debout(g): return [''.join(t[x] for t in g) for x in range(len(g[0])-1, -1, -1)]

def capitaine(tete, arme=None):
    """tete : une liste de morceaux ; arme : None, 'travers' (devant le torse, comme l'arme du garde) ou 'haut' (dressée)"""
    im = dresse(*tete, (sans(CAPE, droite=False) if arme else CAPE, 0)); px = im.load(); yc = PIED-len(CAPE)+1; C = W//2
    def pose(d, x, y):
        for j, t in enumerate(d):
            for i, l in enumerate(t):
                if l != '.' and 0 <= C+x+i < W and 0 <= y+j < H: px[C+x+i, y+j] = hx(P[l])
    if arme == 'travers': pose(EPEE, -9, yc+1); pose(MAIN, -7, yc+3)
    if arme == 'haut': d = debout(EPEE); pose(d, -14, yc+11-len(d)); pose(MAIN, -12, yc+5)
    return im
CASQUE, NU, MI, BA = [(PLUME, 0), (BARBUTE, 0)], [(COURT, 0)], [(LONGS, 0)], [(BARBU, 0)]
CHOIX = [capitaine(NU), capitaine(NU, 'travers'), capitaine(NU, 'haut'), capitaine(CASQUE), capitaine(CASQUE, 'travers'), capitaine(CASQUE, 'haut'), capitaine(MI, 'travers'), capitaine(BA, 'travers')]

if __name__ == '__main__':
    for n, d in (('garde', GARDE), ('barbute', BARBUTE), ('plume', PLUME), ('rond', ROND), ('cape', CAPE), ('boite', BOITE), ('cuir', CUIR), ('vert', VERT), ('chapeau', CHAPEAU), ('long', LONG), ('appui', APPUI), ('court', COURT), ('longs', LONGS), ('barbu', BARBU), ('epee', EPEE)):
        l = len(d[0]); assert all(len(t) == l for t in d), (n, [(i, len(t)) for i, t in enumerate(d) if len(t) != l])
    im = Image.new('RGBA', (W*len(ESSAIS), H))
    for k, e in enumerate(ESSAIS): im.alpha_composite(e, (W*k, 0))
    im.save(os.path.join(ICI, 'essai-capitaines.png')); print(im.size)
    im = Image.new('RGBA', (W*len(CHOIX), H))
    for k, e in enumerate(CHOIX): im.alpha_composite(e, (W*k, 0))
    im.save(os.path.join(ICI, 'essai-capitaine-choix.png'))
