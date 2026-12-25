# Les humains, sur le modèle du garde humain d'Archibald (casque vert, arme en travers du torse), le préféré de l'utilisateur :
# la coiffe enveloppe le visage, la lumière glisse d'un seul côté, un insigne doré ;
# l'objet est gros, tenu en travers du torse, les deux mains collées dessus. Rangées de pixels centrées sur l'axe.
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
CORPS = r('''..##aab#####bbc##.. .#aaw#VVVyVVU#bbc#. #aab##VVyyyVU##bbc# #ab#.#VVVyVVU#.#bc# #oo#.#VVVVVUU#.#oo# .##..#mmmymmn#..##. .....#VVVVVUU#.....
 .....#VV###UU#..... ......#b#.#c#...... ......#b#.#c#...... .......#...#.......''')
ROBE = CORPS[:6]+r('.....#VVVyVVU#..... ....#VVVVyVVUU#.... ....#VVVVyVVUU#.... ....#yyyyyyyyo#.... ....###########....')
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
T3 = {'acier': 'a8a8a8 7c7c7c 4a4a4a', 'rouge': 'e01c10 a80800 6a0000', 'nuit': '3420c0 1f0c93 0f0550', 'vert': '007a0a 00540a 003006', 'turquoise': '00c8c8 008c94 005058', 'noir': '3e3e3e 282828 171717', 'paille': 'ffce00 dc9c00 a06a00', 'cuir': '963c00 6e2800 3c1400', 'violet': '9611a9 710d7e 4a0852', 'blanc': 'ffffff d8d8d8 a0a0a0', 'brun': '8a5a34 68401f 402410'}
PEAU = {'claire': 'ffa066 f49761 db8757', 'rose': 'ffc175 eeb068 cf9c5e', 'brune': '9a5a30 8a4e28 6d3a1c', 'noire': '4a2006 3a1704 2a0f00'}
# tête, corps, objet, coiffe, habit, bras, peau, en plus
GENS = {
 'garde': (ENVELOPPE, CORPS, 'epee', 'acier', 'rouge', 'acier', 'claire', {}),
 'garde du port': (ENVELOPPE, CORPS, 'lance', 'turquoise', 'turquoise', 'acier', 'noire', {}),
 'garde de la montagne': (ENVELOPPE, CORPS, 'marteau', 'nuit', 'nuit', 'acier', 'rose', {}),
 'capitaine': (['.....#####.....', '...##VVVVU##...', '..#VVVVVVUUU#..']+ENVELOPPE[1:], CORPS, 'epee', 'paille', 'rouge', 'paille', 'brune', {}),
 'bandit': (FOULARD, CORPS, 'dague', 'noir', 'rouge', 'noir', 'claire', {'corps': 'noir', 'sans_or': True}),
 'paysan': (PAILLE+VISAGE, CORPS, 'fourche', 'paille', 'vert', 'vert', 'claire', {'sans_or': True, 'jambes': 'cuir'}),
 'paysanne': (ENVELOPPE, ROBE, None, 'rouge', 'nuit', 'nuit', 'claire', {'sans_or': True, 'insigne': False}),
 'forgeron': (CHAUVE+BARBE, CORPS, 'marteau', 'cuir', 'cuir', 'peau', 'claire', {'sans_or': True, 'jambes': 'noir', 'coul': {'h': '2c2c2c', 'i': '191919'}, 'bandeau': 'rouge'}),
 'roi': (COURONNE+BARBE, ROBE, 'sceptre', 'paille', 'rouge', 'rouge', 'rose', {'coul': {'h': 'ffffff', 'i': 'c0c0c0'}}),
 'mineur': (ENVELOPPE, CORPS, 'pioche', 'cuir', 'brun', 'brun', 'claire', {'sans_or': True, 'jambes': 'noir'}),
}

def humain(nom, bouge=(0, 0), ombre=True):
    tete, corps, objet, coiffe, habit, bras, peau, plus = GENS[nom]; sk = PEAU[peau].split(); im = Image.new('RGBA', (W, H)); px = im.load()
    base = {**COUL, **dict(zip('LDK', T3[coiffe].split())), **dict(zip('VU', T3[plus.get('bandeau', habit)].split())), **plus.get('coul', {})}
    base.update({'s': sk[0], 'S': sk[1], 't': sk[1], 'u': sk[2]}); hc = {**base, **dict(zip('VU', T3[plus.get('corps', habit)].split()))}; hc.update(zip('abc', sk if bras == 'peau' else T3[bras].split()))
    if plus.get('sans_or'): hc.update({'y': hc['V'], 'o': hc['a']}); hc['o'] = hc['b']
    if plus.get('insigne') is False or nom == 'bandit': base.update({'y': base['D'], 'o': base['D']})
    def pose(g, y, x, c):
        for j, t in enumerate(g):
            a = C-len(t)//2 if x is None else C+x
            for i, l in enumerate(t):
                if l != '.' and 0 <= a+i < W and 0 <= y+j < H: px[a+i, y+j] = hx(c[l])
    if ombre:
        for j, l in enumerate((11, 15, 17, 17, 17, 15, 11)):
            for i in range(l): px[C-l//2+i, YC+7+j] = (0, 0, 0, 161)
    pose(corps[:8], YC, None, hc); pose(corps[8:], YC+8, None, {**hc, **dict(zip('abc', T3[plus['jambes']].split()))} if 'jambes' in plus else hc)
    if corps is CORPS and plus.get('sans_or'): px[C, YC+5] = hx(COUL['y'])
    n = len(tete); bas = 3 if tete[-1] == '#####' else 1      # une barbe tombe sur le torse
    pose(tete, YC-n+bas, None, base)
    if objet:
        x, g = OBJET[objet]; dx, dy = bouge; y = YC+6-len(g)//2+dy-1; pose(g, y, x+dx, base); m = {'epee': (-9, 3), 'dague': (-6, None)}.get(objet, (-9, 3))
        for k in m:
            if k is not None: pose(MAIN, YC+4+dy, k+dx, base)
    else:
        for x in (-9, 6): pose(MAIN, YC+4, x, base)
    return im

def planche(n=5):
    im = Image.new('RGBA', (W*n, H*(-(-len(GENS)//n))))
    for k, v in enumerate(GENS): im.alpha_composite(humain(v), (W*(k % n), H*(k//n)))
    return im
if __name__ == '__main__':
    for v in GENS.values(): assert all(len(t) % 2 for t in v[0]+v[1]), [t for t in v[0]+v[1] if not len(t) % 2]
    i = planche(); i.save(os.path.join(ICI, 'planche-6-humains.png')); print(i.size)
