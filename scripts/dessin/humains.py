# Les humains, sur le modèle du garde humain d'Archibald (casque vert, arme en travers du torse), le préféré de l'utilisateur :
# la coiffe enveloppe le visage, la lumière glisse d'un seul côté, un insigne doré ;
# le corps est celui de son soldat au béret. L'objet, s'il y en a un, se tient en travers du torse, les mains collées dessus. Rangées de pixels centrées sur l'axe.
# python3 scripts/dessin/humains.py -> art/planche-6-humains.png (taille réelle, à corriger)
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image
from pieces import ICI, hx
W, H, C, YC = 43, 44, 18, 23
r = lambda t: t.split()
# L D K : la coiffe, de la lumière à l'ombre ; S s : la peau (bord, milieu) ; y o : l'or ; h i : barbe, cheveux
ENVELOPPE = r('''....###########.... ..###LLLLLLLLL###.. .##DDDDooyooLLLL##. .#DDDDDDoyoDDLLLL#. ##DDDDDDDDDDDDLLL## #DDDD#########DLLL#
 #KDD#SSSSSSSSS#DLL# #KK#S###SSS###S#DL# #KK#S###SSS###S#DD# ##K#SSSsssssSSS#D## .#KK##SsssssS##DD#. .#KKK#SsssssS#KDD#. ..#KK#SsssssS#KK#.. ...###SsssssS###... ....###########....''')
FOULARD = ENVELOPPE[:9]+r('##K#VVVVVVVVVUU#D## .#KK#VVVVVVUUU#DD#. .#KKK#VVVVVUU#KDD#. ..#KK#VVVVUUU#KK#.. ...####VVVUU####... ....###########....')
VISAGE = r('#SSSSSSSSSSS# #S###SSS###S# #S###SSS###S# #SSSsssssSSS# #SSsssssSS# #SsssssS# ###########')
BARBE = r('#SSSSSSSSSSS# #S###SSS###S# #S###SSS###S# #hhSsssssSii# #hhhhhhhhhii# #hhhhhhhii# #hhhhhii# #hhhii# #####')
PAILLE = r('######### #LLLLLLLLD# #LLLLLLLLLDD# #VVVVVVVVUUU# ##################### #LLLLLLLLLLLLLLLLLDDDD# #####################'.replace('#LLLLLLLLD#', '#LLLLLLDDD#'[:10]+'#'))
CHAUVE = r('######### #SSSSSSSSS# #SSwSSSSSSSS# #VVVVVVVVUUU#')
COURONNE = r('###.###.### #y#.#y#.#o# #yy###y###oo# #yyyyyyyyooo# #yVVyyCyyUUo# #############')
# le corps du soldat au béret d'Archibald (bras et torse de la même couleur, sinon le torse ressemble à un bouclier) : les bras (b c) s'enroulent autour d'un torse bombé (d e f) ; h : la ceinture, l : les jambes
CORPS = r('''...##bbb#s#bbb##... ..#bbcccc#ccwwbb#.. ..#bccc#####cwcb#.. ..#bcc#ddddd#ccb#.. ..#bc#deeeeed#cb#.. ..#bc#defffed#cb#.. ...###efffffe###...
 .....##fffff##..... .....#h#hhh#h#..... .....###l#l###..... .....#l##.##l#..... .....#l#...#l#..... .....#l#...#l#..... ......#.....#......''')
ROBE = CORPS[:7]+r('.....#efffffe#..... .....#hhhhhhh#..... ....#deefffeed#.... ....#deefffeed#.... ...#ddeeeeeeedd#... ...#############...')
# les objets : dessinés de la gauche (la poignée) vers la droite
OBJET = {
 'epee': (-10, r('''......##............... ..#####o#############... .#pqqp#y#wAAAAAAAAAAA##. .#pqqp#o#BBBBBBBBBBBE##. ..#####o#############... ......##...............''')),
 'fourche': (-11, r('''................#######. ................#AAAAB#. #################A#####. #pppppqppppppqpp#AAAAB#. #################A#####. ................#AAAAB#. ................#######.'''.replace('#pppppqppppppqpp#', '#pppppqppppppqppB'))),
 'marteau': (-11, r('''...............#######. ...............#wAAAB#. ################AABBE#. #pppppqppppppqp#AABBE#. ################ABBBE#. ...............#BBEEE#. ...............#######.''')),
 'pioche': (-11, r('''...............##.... ..............#AA#... ...............#AB#.. .###############AB#.. #pppppqppppppqpppBB#. .###############BE#.. ...............#BE#.. ..............#EE#... ...............##....''')),
 'dague': (-6, r('''....##........ .####o######.. #pqq#y#wAAAA#. #pqq#o#BBBBE#. .####o######.. ....##........''')),
 'lance': (-13, r('''......................####... ########################AAA##. #ppppppqppppppppqpppp#wAAAAA## ########################BBE##. ......................####...''')),
 'sceptre': (-9, r('''..............#####. ##############yVVo#. #yyyoyyyyyoyyyyVwVUo# ##############yUUo#. ..............#####.''')),
}
MAIN = r('.### #st# #tu# .###')
COUL = {'#': '000000', 'w': 'ffffff', 'y': 'ffce00', 'o': 'e89a00', 'p': 'a04a08', 'q': '6e2800', 'A': 'c8c8c8', 'B': '8c8c8c', 'E': '5a5a5a', 'C': '00d8d8', 'm': '6e2800', 'n': '3c1400', 'h': '6a3410', 'i': '43200a'}
T3 = {'acier': 'a8a8a8 7c7c7c 4a4a4a', 'rouge': 'e01c10 a80800 6a0000', 'nuit': '3420c0 1f0c93 0f0550', 'vert': '00901c 006414 003c0a', 'turquoise': '00c8c8 008c94 005058', 'noir': '484848 303030 1c1c1c', 'paille': 'ffce00 dc9c00 a06a00', 'cuir': 'a04a08 6e2800 3c1400', 'violet': '9611a9 710d7e 4a0852', 'blanc': 'ffffff d8d8d8 a0a0a0', 'brun': '9a6a40 744a26 4a2c14', 'creme': 'f0d8a8 d0b080 a08050'}
PEAU = {'claire': 'ffa066 f49761 db8757', 'rose': 'ffc175 eeb068 cf9c5e', 'brune': '9a5a30 8a4e28 6d3a1c', 'noire': '4a2006 3a1704 2a0f00'}
# tête, corps, coiffe, bandeau, bras, torse, ceinture, jambes, peau, objet, {en plus}
GENS = {
 'garde': (ENVELOPPE, CORPS, 'acier', 'rouge', 'rouge', 'rouge', 'or', 'acier', 'claire', 'epee', {'croix': 1}),
 'garde du port': (ENVELOPPE, CORPS, 'turquoise', 'rouge', 'turquoise', 'turquoise', 'or', 'acier', 'noire', 'lance', {'croix': 1}),
 'garde de la montagne': (ENVELOPPE, CORPS, 'nuit', 'rouge', 'nuit', 'nuit', 'or', 'acier', 'rose', 'marteau', {'croix': 1}),
 'capitaine': (['.....#####.....', '...##VVVVU##...', '..#VVVVVVUUU#..']+ENVELOPPE[1:], CORPS, 'paille', 'rouge', 'rouge', 'rouge', 'or', 'noir', 'brune', 'epee', {}),
 'bandit': (FOULARD, CORPS, 'noir', 'rouge', 'noir', 'noir', 'cuir', 'noir', 'claire', 'dague', {'nu': 1}),
 'paysan': (PAILLE+VISAGE, CORPS, 'paille', 'vert', 'vert', 'vert', 'cuir', 'cuir', 'claire', 'fourche', {}),
 'paysanne': (ENVELOPPE, ROBE, 'creme', 'rouge', 'rouge', 'rouge', 'cuir', 'noir', 'claire', None, {'nu': 1}),
 'forgeron': (CHAUVE+BARBE, CORPS, 'cuir', 'rouge', 'peau', 'cuir', 'noir', 'noir', 'claire', 'marteau', {'h': '2c2c2c', 'i': '191919'}),
 'roi': (COURONNE+BARBE, ROBE, 'paille', 'rouge', 'rouge', 'rouge', 'or', 'noir', 'rose', 'sceptre', {'h': 'ffffff', 'i': 'c0c0c0'}),
 'mineur': (ENVELOPPE, CORPS, 'cuir', 'rouge', 'brun', 'brun', 'cuir', 'noir', 'claire', 'pioche', {}),
 'marchand': (ENVELOPPE, ROBE, 'violet', 'rouge', 'violet', 'violet', 'or', 'noir', 'brune', None, {}),
 'tavernier': (CHAUVE+BARBE, CORPS, 'cuir', 'blanc', 'nuit', 'nuit', 'cuir', 'cuir', 'claire', None, {'h': 'e05a00', 'i': 'a83a00'}),
}

def humain(nom, bouge=(0, 0), ombre=True, objet=False):
    """sans objet par défaut ; objet=True lui met son outil en travers du torse"""
    tete, corps, coiffe, bandeau, bras, torse, cein, jambes, peau, outil, plus = GENS[nom]; sk = PEAU[peau].split(); im = Image.new('RGBA', (W, H)); px = im.load(); P = lambda n: T3[n].split()
    k = {**COUL, **dict(zip('LDK', P(coiffe))), **dict(zip('VU', P(bandeau))), 's': sk[0], 'S': sk[1], 't': sk[1], 'u': sk[2], **{a: v for a, v in plus.items() if a in 'hi'}}
    a = sk if bras == 'peau' else P(bras); f, e, d = P(torse); co = {**k, 'c': a[0], 'b': a[1], 'd': d, 'e': e, 'f': f, 'h': COUL['o'] if cein == 'or' else P(cein)[1], 'l': P(jambes)[1]}
    if 'nu' in plus: k.update({'y': k['D'], 'o': k['D']})
    def pose(g, y, x, c):
        for j, t in enumerate(g):
            a = C-len(t)//2 if x is None else C+x
            for i, l in enumerate(t):
                if l != '.' and 0 <= a+i < W and 0 <= y+j < H: px[a+i, y+j] = hx(c[l])
    if ombre:
        for j, l in enumerate((11, 13, 15, 15, 15, 13, 9)):
            for i in range(l): px[C-l//2+i, YC+len(corps)-4+j] = (0, 0, 0, 161)
    pose(corps, YC, None, co)
    if 'croix' in plus: pose(['.y.', 'yyy', '.y.'], YC+4, None, co)
    pose(tete, YC-len(tete)+(3 if tete[-1] == '#####' else 1), None, k)      # une barbe tombe sur le torse
    if objet and outil:
        x, g = OBJET[outil]; dx, dy = bouge; pose(g, YC+7-len(g)//2+dy, x+dx, k)
        for m in ((-6,) if outil == 'dague' else (-9, 3)): pose(MAIN, YC+6+dy, m+dx, k)
    return im

def planche(n=6):
    im = Image.new('RGBA', (W*n, H*(-(-len(GENS)//n))))
    for k, v in enumerate(GENS): im.alpha_composite(humain(v), (W*(k % n), H*(k//n)))
    return im
if __name__ == '__main__':
    for v in GENS.values(): assert all(len(t) % 2 for t in v[0]+v[1]), [t for t in v[0]+v[1] if not len(t) % 2]
    i = planche(); i.save(os.path.join(ICI, 'planche-6-humains.png')); print(i.size)
