# Les humains, sur le modèle du garde humain d'Archibald (casque vert, arme en travers du torse), le préféré de l'utilisateur :
# la coiffe enveloppe le visage, la lumière glisse d'un seul côté, un insigne doré ;
# les mains quittent le corps pour se coller à l'objet, une ou les deux. Rangées de pixels centrées sur l'axe.
# python3 scripts/dessin/humains.py -> art/planche-6-humains.png (taille réelle, à corriger)
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image
from pieces import ICI, hx
W, H, C, YC = 47, 50, 21, 30
r = lambda t: t.split()
# L D K : la coiffe, de la lumière à l'ombre ; S s : la peau (bord, milieu) ; y o : l'or ; h i : barbe, cheveux
ENVELOPPE = r('''....###########.... ..###LLLLLLLLL###.. .##DDDDooyooLLLL##. .#DDDDDDoyoDDLLLL#. ##DDDDDDDDDDDDLLL## #DDDD#########DLLL#
 #KDD#SSSSSSSSS#DLL# #KK#S###SSS###S#DL# #KK#S###sss###S#DD# ##K#SSSsssssSSS#D## .#KK##SsssssS##DD#. .#KKK#SsssssS#KDD#. ..#KK#SsssssS#KK#.. ...###SsssssS###... ....###########....''')
FOULARD = ENVELOPPE[:9]+r('##K#VVVVVVVVVUU#D## .#KK#VVVVVVUUU#DD#. .#KKK#VVVVVUU#KDD#. ..#KK#VVVVUUU#KK#.. ...####VVVUU####... ....###########....')
VISAGE = r('#SSSSSSSSSSS# #S###SSS###S# #S###SSS###S# #SSSsssssSSS# #SSsssssSS# #SsssssS# ###########')
BARBE = r('#SSSSSSSSSSS# #S###SSS###S# #S###SSS###S# #hhSsssssSii# #hhhhhhhhhii# #hhhhhhhii# #hhhhhii# #hhhii# #####')
PAILLE = r('######### #LLLLLLLLD# #LLLLLLLLLDD# #VVVVVVVVUUU# ##################### #LLLLLLLLLLLLLLLLLDDDD# #####################'.replace('#LLLLLLLLD#', '#LLLLLLDDD#'[:10]+'#'))
CHAUVE = r('######### #SSSSSSSSS# #SSwSSSSSSSS# #VVVVVVVVUUU#')
COURONNE = r('###.###.### #y#.#y#.#o# #yy###y###oo# #yyyyyyyyooo# #yVVyyCyyUUo# #############')
# le corps du garde, SANS ses mains : a b c les manches (clair, moyen, sombre), d e le torse (moyen, sombre), h i les jambes, g l'éclat
CORPS = r('''..##ccc#eee#ccc##.. .##aggb#ddd#bbaa##. .#cggb#dddgg#bbac#. ###cc#dddgdgd#cc### #ab###eddddde###ba# #cbb#d#e###e#d#bbc# .##c#hh#iii#hh#c##.
 ...#ihh#ihi#hhi#... ....#i#ihhhi#i#.... .....##hh#hh##..... .....#h##.##h#..... .....#i#...#i#..... .....#i#...#i#..... ......#.....#......''')
ROBE = CORPS[:5]+r('#cbb#kkkkkkkkk#bbc# .##c#eddgggdde#c##. ...#eddddddddde#... ...#eddddddddde#... ...#eddddddddde#... ...#eedddddddee#... ...#############...')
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
MAIN = r('.##. #Ss# #SS# .##.')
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

TENUE = {'garde': 1, 'garde du port': 1, 'bandit': 1, 'roi': 1, 'forgeron': 1, 'capitaine': 1}      # les autres prennent leur objet à deux mains

def debout(g):
    """un objet couché (la poignée à gauche) remis debout, la tête en haut"""
    return [''.join(t[x] for t in g) for x in range(len(g[0])-1, -1, -1)]

def humain(nom, objet=False, ombre=True, outil=None):
    """les mains sont des pièces à part. Sans objet : au bout des manches. Avec : retirées du corps et collées à l'objet, une (1) ou les deux (2)"""
    tete, corps, coiffe, bandeau, bras, torse, cein, jambes, peau, sien, plus = GENS[nom]; sk = PEAU[peau].split(); im = Image.new('RGBA', (W, H)); px = im.load(); P = lambda n: T3[n].split()
    k = {**COUL, **dict(zip('LDK', P(coiffe))), **dict(zip('VU', P(bandeau))), 's': sk[0], 'S': sk[1], **{a: v for a, v in plus.items() if a in 'hi'}}
    a = sk if bras == 'peau' else P(bras); to = P(torse); j = P(jambes); co = {'#': '000000', 'a': a[0], 'b': a[1], 'c': a[2], 'd': to[1], 'e': to[2], 'g': plus.get('g', to[0]), 'h': j[1], 'i': j[2], 'k': COUL['o'] if cein == 'or' else P(cein)[1]}
    if 'nu' in plus: k.update({'y': k['D'], 'o': k['D']})
    def pose(g, y, x, c):
        for j, t in enumerate(g):
            a = C-len(t)//2 if x is None else C+x
            for i, l in enumerate(t):
                if l != '.' and 0 <= a+i < W and 0 <= y+j < H: px[a+i, y+j] = hx(c[l])
    if ombre:
        for y, l in enumerate((11, 13, 15, 15, 15, 13, 9)):
            for i in range(l): px[C-l//2+i, YC+len(corps)-4+y] = (0, 0, 0, 161)
    outil = outil or sien; tenu = 0 if not (objet and outil) else TENUE.get(nom, 2) if objet is True else objet
    pose(corps, YC, None, co)
    pose(tete, YC-len(tete)+(3 if tete[-1] == '#####' else 0), None, k)      # une barbe tombe sur le torse
    if tenu == 2:
        g = OBJET[outil][1]; pose(g, YC+5-len(g)//2, -len(g[0])//2+2, k); mains = ((-6, 4), (3, 4))
    elif tenu == 1:
        g = debout(OBJET[outil][1]); bas = {'lance': 14, 'fourche': 14, 'pioche': 12, 'marteau': 12}.get(outil, 11); pose(g, YC+bas-len(g), 8-len(g[0])//2, k); mains = ((-9, 6), (7, 5))
    else: mains = ((-9, 6), (6, 6))
    for x, y in mains: pose(MAIN, YC+y, x, k)
    return im

def planche(n=6):
    im = Image.new('RGBA', (W*n, H*(-(-len(GENS)//n))))
    for k, v in enumerate(GENS): im.alpha_composite(humain(v, True), (W*(k % n), H*(k//n)))
    return im
if __name__ == '__main__':
    for v in GENS.values(): assert all(len(t) % 2 for t in v[0]+v[1]), [t for t in v[0]+v[1] if not len(t) % 2]
    i = planche(); i.save(os.path.join(ICI, 'planche-6-humains.png')); print(i.size)
