# Les personnages sculptés, sur le modèle des deux préférés de l'utilisateur dans Archibald : le garde et le marchand rouge.
# Une grosse tête-masque, des yeux en lentilles, des épaules rondes détachées du torse, la taille fine, de petites jambes pointues.
# On dessine la moitié gauche (la dernière lettre est l'axe) ; la droite est son reflet, un ton plus sombre.
# python3 scripts/dessin/heros.py -> art/archives/planche-5-heros.png (taille réelle, à corriger)
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]      # archivé : lit les scripts du dossier d'au-dessus
import sys; sys.dont_write_bytecode = True
import os, re
from PIL import Image
from pieces import ICI, hx
W, H, C = 45, 54, 22
SOMBRE = str.maketrans('abcxyvVtRLmgs', 'bcdyzVUuVMnfu')
def miroir(m):
    d = m[:-1][::-1]; d = re.sub('[wECKr]{3,}', lambda s: s[0][::-1], d); return m+d.translate(SOMBRE)

COUL = {'#': '000000', 'w': 'ffffff', 'g': 'ffce00', 'f': 'e08a00', 'E': 'ff000c', 'r': 'ff6a70', 'C': '00d8d8', 'K': '0090a0', 'p': 'ffa0b0', 'q': 'c85a70',
        'v': 'ee2a14', 'V': 'c60000', 'U': '7a0000', 'R': 'c60000', 't': 'ffa066', 'u': 'db8757', 'L': '8a3e08', 'M': '5a2400', 'm': 'f0f0f0', 'n': 'b4b4b4',
        'x': '9611a9', 'y': '710d7e', 'z': '4a0852', 'o': 'ff7a00', 'O': 'd85000', 'G': '00b866', 'l': 'f8e8b8', 'k': 'ff9a4c'}
FOURRURE = dict(zip('abcd', ('ffffff', 'dcdcdc', 'a8a8a8', '6e6e6e'))); ACIER = dict(zip('abcd', ('d0d0d0', '9a9a9a', '686868', '404040'))); ROUGE = dict(zip('abcd', ('ee1c10', 'c60000', '910000', '5e0000')))

LAPIN = '''
....###.....
...#aab#....
...#aqpb#...
...#apqb#...
...#apqb#...
...#apqb#...
....#apqb#..
....#apqb#..
....#abqb#..
...#########
..#aaabb##bb
.#aaabbbbbbb
.#aab###bbbb
.#ab#wEE##bb
.#ab#EEEE#bb
.#abb#rEE#bb
.#abbb###bb#
..#abbbbb#pp
..#cabbbbb##
...#cabbb#w#
....#ccbb#w#
.....#######'''.split()
GILET = '''
...####vVV#a
..#vVV#vVV#a
.#vVV#vVVVg#
.#VVU#vVVVV#
.#VU##VVVVg#
#aab#.#VVVV#
#abb#.#UVVg#
.###..#LLLLg
......#bbbbb
......#abb##
.....#aab#..
....#aabb#..
....######..'''.split()
CASQUE = '''
.....#####RR
...##aab#vVV
..#aabbb#vVV
.#aabbbb#vVV
.#abbbbb#vVV
.#ggggggg#gg
.#b#########
.#b##EEE##bb
.#b##rEEE##b
.#bc######bb
.#abcc#b#b#b
..#abcc#b#b#
...#bbccc#c#
....########'''.split()
ARMURE = '''
..####aab#RR
.#abb#bb#RRR
#aabbc##RRRg
#abbbc#c#Rgg
#gggg##c#RRg
.#bc#.#c#RRg
.#bc#.#LLLLg
#abb#.#VRRRR
#bbc#.#VVRRR
.###..#cV#RR
......#b##RR
......#c#.#V
......#c#..#
.......#....'''.split()
CAPUCHE = '''
.....#######
...##aaabbbb
..#aaabbbbbb
.#aab####bbb
.#ab#wCCC##b
.#b##CCCCK#b
.#b##CCCKK#c
.#bcb#KKK#cc
.#ccbb###ccd
..#cc#mmmmm#
..#d#mmmmnn#
...##mnnn###
....########'''.split()
PANSE = '''
...###aab#gg
..#aab#abb#g
.#aabb#aabbb
.#abb#wabbbb
.#bbc#aabbbb
#ttu#aabbbbb
#tuu#abbbbbb
.###.#cbbbbb
.....#LLLLgg
......#cbbbb
......#ccccc
......######
......#L#...
......#L#...
.......#....'''.split()
LANCE = ['..#..', '.#a#.', '#aab#', '#abc#', '#abc#', '#bbc#', '.#c#.', '.#V#.', '#VvV#', '.#V#.']+['.#L#.']*27+['..#..']
CAROTTE = r'''
.#.#.#.
#G#G#G#
.#GGG#.
.#GGG#.
.##G##.
#######
#oooOO#
#ooOOO#
#oooOO#
.#ooO#.
.#oOO#.
..#O#..
...#...'''.split()

def heros(tete, corps, pal, fourrure=None, objet=None, sac=False):
    im = Image.new('RGBA', (W, H)); px = im.load(); c = {k: hx(v) for k, v in {**COUL, **pal}.items()}; tc = {k: hx(v) for k, v in {**COUL, **(fourrure or pal)}.items()}
    def pose(g, x, y, c=c):
        for j, t in enumerate(g):
            for i, l in enumerate(t):
                if l != '.' and 0 <= x+i < W and 0 <= y+j < H: px[x+i, y+j] = c[l]
    yc = H-5-len(corps); pied = yc+len(corps)-1
    for j, l in enumerate((11, 15, 17, 19, 19, 17, 13)):
        for i in range(l): px[C-l//2+i, pied-3+j] = (0, 0, 0, 161)
    if sac:                                          # le grand sac du marchand : un tapis roulé, le cuir, une lanterne et une gourde qui pendent
        y = yc-12
        r = lambda l, m, d: '#'+l+(m*5+'g'+m*6+'g'+m*6+'f'+d*5)+'#'
        pose(['.'+'#'*25+'.', r('x', 'x', 'y'), r('x', 'y', 'z'), r('y', 'y', 'z'), '.'+'#'*25+'.'], C-13, y-5)
        pose(['#L'+'L'*8+'M'*15+'#']+['#L'+'M'*23+'#']*17+['.'+'#'*24+'.'], C-12, y)
        pose(['...#...', '..#g#..', '.#####.', '#gkkkf#', '#gklkf#', '#gllkf#', '#gklkf#', '.#####.'], C+11, y+5)
        pose(['..#..', '.#L#.', '..#..', '.#C#.', '#CCK#', '#CCK#', '#CKK#', '.###.'], C-16, y+5)
    if objet == 'lance': pose(LANCE, C-13, pied-len(LANCE)+2)
    pose([miroir(t) for t in corps], C-11, yc)
    if objet == 'lance': pose(LANCE[-26:], C-13, pied-24); k = next(i for i, t in enumerate(corps) if t.startswith(('#abb#', '#aab#'))) if corps is not ARMURE else 7; pose(['.####', '#aabb', '#bbcc', '.####'], C-13, yc+k-1)
    if objet == 'carotte': pose(CAROTTE, C+7, yc+1); pose(['.####.', '#abbb#', '#bbcc#', '.####.'], C+7, yc+4, tc)
    t = [miroir(t) for t in tete]; pose(t, C-11, yc-len(t)+1, tc)
    return im

GALERIE = {'lapin': (LAPIN, GILET, FOURRURE, None, 'carotte'), 'garde': (CASQUE, ARMURE, ACIER, None, 'lance'), 'marchand': (CAPUCHE, PANSE, ROUGE, None, None, True), 'lapin garde': (LAPIN, ARMURE, ACIER, FOURRURE, 'lance')}
def planche():
    im = Image.new('RGBA', (W*len(GALERIE), H))
    for k, v in enumerate(GALERIE.values()): im.alpha_composite(heros(*v), (W*k, 0))
    return im
if __name__ == '__main__':
    for g in (LAPIN, GILET, CASQUE, ARMURE, CAPUCHE, PANSE): assert all(len(t) == 12 for t in g), [t for t in g if len(t) != 12]
    i = planche(); i.save(os.path.join(ICI, 'planche-5-heros.png')); print(i.size)
