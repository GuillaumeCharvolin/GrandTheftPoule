# Les habitants, en habits médiévaux, tournés dans 8 directions comme le soldat au béret d'Archibald.
# On dessine la face tournée à peine vers la gauche ; le reste s'en déduit (comme chez lui) : plus tourné, les yeux et les détails glissent
# et l'ombre gagne ; le dos est un ton plus sombre, la coiffe y couvre le visage ; les 4 autres directions sont le reflet des 4 premières.
# Les mains sont des pièces à part : au bout des manches, ou collées à l'objet (une ou les deux).
# python3 scripts/dessin/humains.py -> art/archives/planche-6-humains.png (une ligne par habitant, une colonne par direction)
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image
from pieces import ICI, hx
W, H, C, PIED = 47, 52, 23, 45
r = lambda t: t.split()

# trois lettres par matière (clair, moyen, sombre) : Aaq habit, Xxj manches, Bbd tissu 2, Cce chausses, Llf cuir, Hhk coiffe, Ssz peau, Ggt poils, Rrn accent, yoO or, wvu lin
SUITE = {m[0]: m[1] for m in ('Aa', 'aq', 'Xx', 'xj', 'Bb', 'bd', 'Cc', 'ce', 'Ll', 'lf', 'Hh', 'hk', 'Ss', 'sz', 'Gg', 'gt', 'Rr', 'rn', 'yo', 'oO', 'wv', 'vu')}
TONS = {'rouge': 'd42015 a01008 660400', 'turquoise': '18b8b0 0c8480 04504e', 'nuit': '3a34b8 231c86 120c50', 'vert': '4a9a2c 2f701c 1a4610', 'brun': '9c6a3c 74492a 4a2c16', 'terre': '7a5a40 58402c 38271a', 'cuir': '94501c 6a340e 421c06', 'noir': '4a4a50 323238 1c1c22',
        'acier': 'c4c8cc 8c9298 5a5f66', 'maille': '9a9ea2 74787c 484c50', 'paille': 'f4c84c cc9628 94641a', 'lin': 'fff8e8 d8ccb4 a09478', 'violet': '9a3cb0 6c2280 421050', 'or': 'ffce00 e08c00 a05c00', 'rose': 'e07890 b45070 803050', 'ocre': 'd89048 a86428 703c14'}
PEAU = {'claire': 'ffb888 ee9a6c c07048', 'rose': 'ffcaa0 eeaa80 c08058', 'brune': 'a86a40 8a502c 62361c', 'noire': '6a3a1e 502810 341806'}
POIL = {'brun': '7a4a20 583010 381c08', 'noir': '3c3438 28222a 16121a', 'roux': 'e06818 b04408 742800', 'blond': 'f0c050 c89030 906018', 'blanc': 'ffffff d0d0d0 989898'}

# les têtes : 21 px de large, le menton en dernière rangée
CHAPEL = r('''.......#######....... .....##HHHHhhh##..... ....#HHHHhhhhhhh#.... ....#HHHhhhhhhhk#.... ..#################.. .#HHHHHHhhhhhhhhhkk#. ..#################..
 ....#zzzzzzzzzzz#.... ....#SSSSSSSSSss#.... ....#SSSSSSSSSss#.... ....#mSSSSSSSssm#.... ....#MmSSSSSssmM#.... ....#mMmSSSssmMm#.... .....#mMmMmMmMm#..... ......#########......''')
NASAL = r('''.........###......... .......##HHh##....... .....##HHHHhhh##..... ....#HHHHHhhhhhk#.... ...#HHHHHhhhhhhhk#... ...#yyyyyyyoooooO#... ...###############...
 ....#zzzzzzzzzzz#.... ....#SSSSSSSSSss#.... ....#SSSSSSSSSss#.... ....#mSSSSSSSssm#.... ....#MmSSSSSssmM#.... ....#mMmSSSssmMm#.... .....#mMmMmMmMm#..... ......#########......''')
PLUMET = r('''...........#####..... ........###RRRrr#.... ......##RRRRRrrrrn#.. .......#RRrrr##rrn#.. .......##Hhh##.##n#..''')+[NASAL[2].replace('.....##HHHHhhh##.....', '.....##HHHHhhh##.##..')]+NASAL[3:]
HEAUME = r('''......#########...... .....#HHHHyhhhh#..... ....#HHHHHyhhhhh#.... ....#HHHHHyhhhhk#.... ....#HHHHHyhhhhk#.... ....#yyyyyyooooo#.... ....#H####y####k#.... ....#yyyyyyooooo#....
 ....#HHHHHyhhhhk#.... ....#HHH#HyhhhXk#.... ....#HH#H#yh#h#k#.... ....#HHH#HyhhhXk#.... .....#HHHHyhhhk#..... ......#########......'''.replace('hhhX', 'hh#h'))
PAILLE = r('''.......#######....... ......#HHHhhhh#...... .....#HHHhhhhhk#..... .....#RRRRrrrrn#..... .###################. #HHhHHHhHHhhHhhhkhkk# .###################.
 ....#zzzzzzzzzzz#.... ....#GSSSSSSSSsg#.... ....#GSSSSSSSSsg#.... ....#SSSSSSSSSss#.... ....#SSSSSSSSsss#.... .....#SSSSSSsss#..... ......#########......''')
CAPUCHE = r('''........#####........ ......##HHHhh##...... .....#HHHHhhhhk#..... ....#HHHHhhhhhhk#.... ...#HHHhhhhhhhhhk#... ...#Hhh#######hhk#... ...#Hh#zzzzzzz#hk#... ...#Hh#SSSSSss#hk#...
 ...#Hh#SSSSSss#hk#... ...#Hh#SSSSSss#hk#... ...#HHh#SSSSs#hhk#... ....#HHh#####hhk#.... ....##HHhhhhhkk##.... .....###########.....''')
MASQUE = CAPUCHE[:9]+r('...#Hh#RRRRRrr#hk#... ...#HHh#RRRr#hhkk#... ....#HHh##r##hhk#.... ....##HHhhhhhkk##.... .....###########.....'.replace('RRRr#hhkk', 'RRRrr#hhk'))
BEGUIN = r('''.......#######....... .....##wwwwwvv##..... ....#wwwwwwwvvvv#.... ...#wwwwwwwwwvvvv#... ...#wwwwwwwwvvvvu#... ...#www#######vvu#... ...#ww#GGGgggg#vu#... ...#ww#GSSSSsg#vu#... ...#ww#SSSSSss#vu#...
 ...#ww#SSSSSss#vu#... ....#w#SSSSSss#u#.... ....###SSSSSss###.... .......#SSSss#....... ........#####........''')
CHAUVE = r('''......#########...... .....#SSSSSSSSs#..... ....#SSwSSSSSSss#.... ....#SwSSSSSSSss#.... ....#SSSSSSSSSss#.... ....#GSSSSSSSSsg#.... ....#GSSSSSSSSsg#.... ....#GGSSSSSSsgg#.... ....#GGGGSSSgggg#....
 ....#GGGGGGggggt#.... .....#GGGGggggt#..... ......#GGGgggt#...... .......#GGggt#....... ........#####........''')
CHEVEUX = r('''.......#######....... .....##GGGGggg##..... ....#GGGGGgggggg#.... ....#GGGGGgggggt#.... ....#GGgGggGgggt#.... ....#GzGzzzzzgzg#.... ....#GSSSSSSSSsg#.... ....#GSSSSSSSSsg#.... ....#SSSSSSSSSss#....
 ....#SGGGGGGgggs#.... .....#SSSSSSSss#..... ......#########......''')
TONSURE = r('''......#########...... .....#SSSwSSSSs#..... ....#GSSSSSSSSsg#.... ....#GGGGGGggggg#.... ....#GGgGGgGgggt#.... ....#GSSSSSSSSsg#.... ....#GSSSSSSSSsg#.... ....#SSSSSSSSSss#....
 ....#SSSSSSSSsss#.... .....#SSSSSSsss#..... ......#########......''')
COURONNE = r('''....#...##.##...#.... ...#y#.#yo#oy#.#o#... ...#yy#yyo#oyo#oo#... ...#yyyyyyyoooooO#... ...#yRyyyBbooorOO#... ...###############... ...#GGzzzzzzzzzgg#... ...#GGSSSSSSSSsgg#... ...#GGSSSSSSSSsgg#...
 ...#GGGSSSSSSsggg#... ...#GGGGGSSSggggt#... ....#GGGGGGggggt#.... .....#GGGGggggt#..... ......#GGGgggt#...... .......#GGggt#....... ........#####........''')
HENNIN = r('''............##....... ...........#HB#...... ...........#HhB#..... ..........#HHhBB#.... .........#yyoo#BB#... .........#HHhh#BBb#.. ........#HHHhhk#Bb#.. .......#yyyoooo##Bb#. ......#HHHHhhhhk#Bb#.
 .....#yyyyyooooo#Bb#. ....#GGGGGgggggg#Bb#. ....#GGzzzzzzzgg#Bb#. ....#GSSSSSSSSsg#Bb#. ....#GSSSSSSSSsg#Bb#. ....#GSSSSSSSSsg#Bb#. ....#GGSSSSSSsgg#b#.. .....#GSSSSSssg##.... ......#########......''')
BERET = r('''...............##..... ....#########.#wv#.... ..##HHHHHHHHh##wwv#... .#HHHHHHHhhhhh#wv#k#.. .#HHHHhhhhhhhh#v#hkk#. .#HHhhhhhhhhhhy#hhkk#. ..##yyyyyyyoooooooO#.. ....###############... '''.replace('....###############...', '...###############...').replace('...............##.....', '...............##....').replace('....#########.#wv#....', '....#########.#wv#...').replace('..##HHHHHHHHh##wwv#...', '..##HHHHHHHHh##wwv#..').replace('.#HHHHHHHhhhhh#wv#k#..', '.#HHHHHHHhhhhh#wv#k#.').replace('.#HHHHhhhhhhhh#v#hkk#.', '.#HHHHhhhhhhhh#v#hk#.').replace('.#HHhhhhhhhhhhy#hhkk#.', '.#HHhhhhhhhhhhy#hkk#.').replace('..##yyyyyyyoooooooO#..', '..##yyyyyyyooooooO#..'))+r('''
 ....#GzzzzzzzzzG#.... ....#GSSSSSSSSsg#.... ....#GSSSSSSSSsg#.... ....#SSSSSSSSSss#.... ....#GGGGGSggggg#.... .....#SSSGGggss#..... ......##GGggg##...... ........#####........''')

# les corps : 19 px de large. Tunique à mi-cuisse, ceinture, chausses et bottines ; ou robe longue
HAUT = r('''...##XXAA#AAxx##... ..#XXXAAAaaaaxxx#.. .#XXx#AAaaaaa#xxj#. .#Xx#AAAaaaaaq#xj#. #XXx#AAAaaaaaq#xxj# #Xx##AAaaaaaaq##xj#''')
TUNIQUE = HAUT+r('''.####LLLllllll####. ...#AAAaaaaaaaq#... ...#AAqaaaqaaaq#... ..#AAAqaaaqaaaqq#.. ..###############.. .....#Cc#.#cc#..... ....#LLl#.#Lll#.... ....####...####....'''.replace('....####...####....', '....####...####....'))
ROBE = HAUT+r('''.####LLLllllll####. ....#AAAaaaaaq#.... ...#AAAqaaaaaaq#... ...#AAAqaaaqaaq#... ..#AAAAqaaaqaaaq#.. ..#AAAqaaaaqaaaq#.. ..#BBBBbbbbbbbbd#.. ..###############..''')
# ce qu'on ajoute devant (il glisse quand on tourne) : rang, colonne depuis l'axe, dessin
DEVANT = {
 'col': (0, -1, r('S#s .s.')), 'boucle': (6, -1, r('yoo')), 'fente': (7, 0, r('# # #')), 'croix': (2, -2, r('..y.. .yyo. ..o..')), 'ecu': (2, -2, r('yyooo yBbbo .yBo. ..o..')),
 'lacet': (1, -1, r('#w# w#w #w#')), 'tablier': (3, -3, r('wwwwvvv wwwwvvv wwwvvvv lllllll wwwwvvv wwwwvvv wwvwvvu #######')), 'cuir': (2, -3, r('LlllllL LLlllll LLllllf LLllllf yoffffy LLllllf LLlllff LlLlllf #######')),
 'jupon': (6, -3, r('wwwwvvv wwwvvvv wwwvvvv wwwwvvv wwvvvvu wwwvvvu wwwwvvu')), 'corde': (6, 1, r('wv w. .v w. .v')), 'bourse': (6, 2, r('### LlO Lll ###')), 'galon': (1, 0, r('y y y y o o y y y y o')), 'hermine': (0, -7, r('..#www#v#vvv#.. .#wwwwwwvvvvvv#. .#w#wwwwvv#vvu#. ..###ww#vvvv##.. .....#####.....')),
 'camail': (0, -7, r('..#HHHHHhhhhk#. .#HHHHHhhhhhhk#. .#HHHhhhhhhhkk#. ..##h##h##h##...')), 'plastron': (1, -3, r('.HHHhh. HHHHhhk HHwHhhk HHHhhhk #Hhhhk#')), 'fourrure': (0, -7, r('..#GGgGggggt#.. .#GgGGgGgggtgt#. .#gGg#gGg#gtg#t. ..##.###.###.#..')), 'collier': (1, -2, r('y...o .y.o. ..R..')),
}
DOS = {'cape': (1, -7, r('..BBBBBbbbbbb.. .BBBBBbbbbbbbb. .BBBBbbbbbbbbd. .BBBBbbbbbbbbd. BBBBBbbbbbbbbbd BBBBdbbbdbbbdbd BBBBdbbbdbbbdbd BBBdbbbbdbbbbdd BBBdbbbbdbbbbdd ###############')), 'tresse': (0, -2, r('#GGg# #GGg# .#Gg# #GG#. .#Gg# #GG#. .#Rr# ..#G#')), 'hermine': (0, -7, r('..#www#v#vvv#.. .#wwwwwwvvvvvv#. .#w#wwwwvv#vvu#. ..###########..')), 'noeud': (3, 0, r('w v')), 'camail': DEVANT['camail'], 'fourrure': DEVANT['fourrure']}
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
FIXE = {'#': '000000', 'p': 'a04a08', 'm': 'a4a8ac', 'M': '54585c', 'E': '5a5a5a'}
# tête, ce que montre l'arrière de la tête, corps, devant, derrière, couleurs, objet (et combien de mains)
GENS = {
 'garde': (CHAPEL, 'm', TUNIQUE, ['camailgris', 'croix', 'boucle'], [], dict(H='acier', A='rouge', X='maille', C='terre'), 'lance', 1),
 'garde du port': (CHAPEL, 'm', TUNIQUE, ['ecu', 'boucle'], [], dict(H='acier', A='turquoise', X='maille', C='nuit', B='or', peau='noire'), 'lance', 1),
 'garde de la montagne': (NASAL, 'm', TUNIQUE, ['fourrure', 'boucle'], ['fourrure'], dict(H='acier', A='nuit', X='maille', C='terre', G='brun', peau='rose'), 'marteau', 2),
 'capitaine': (PLUMET, 'm', TUNIQUE, ['plastron', 'boucle'], ['cape'], dict(H='acier', A='rouge', X='maille', C='noir', B='rouge', peau='brune'), 'epee', 1),
 'chevalier': (HEAUME, 'h', TUNIQUE, ['croix', 'boucle'], [], dict(H='acier', A='lin', X='acier', C='acier', L='acier'), 'epee', 1),
 'paysan': (PAILLE, 'g', TUNIQUE, ['lacet', 'fente'], [], dict(H='paille', A='vert', X='vert', C='terre', G='brun'), 'fourche', 2),
 'paysanne': (BEGUIN, 'v', ROBE, ['jupon', 'lacet'], ['tresse'], dict(A='ocre', X='ocre', B='ocre', G='roux'), None, 0),
 'forgeron': (CHAUVE, 's', TUNIQUE, ['cuir'], ['noeud'], dict(A='terre', X='peau', C='noir', G='noir'), 'marteau', 1),
 'tavernier': (CHEVEUX, 'g', TUNIQUE, ['tablier'], ['noeud'], dict(A='nuit', X='nuit', C='terre', G='roux', peau='rose'), None, 0),
 'marchand': (BERET, 'g', ROBE, ['galon', 'boucle', 'bourse'], [], dict(H='violet', A='violet', X='violet', B='or', G='noir', peau='brune'), None, 0),
 'clerc': (TONSURE, 'g', ROBE, ['corde'], [], dict(A='brun', X='brun', B='brun', G='brun', L='lin'), None, 0),
 'mineur': (CAPUCHE, 'h', TUNIQUE, ['camail', 'boucle'], ['camail'], dict(H='ocre', A='terre', X='terre', C='noir'), 'pioche', 2),
 'bandit': (MASQUE, 'h', TUNIQUE, ['camail', 'boucle'], ['camail'], dict(H='noir', A='cuir', X='noir', C='noir', R='rouge'), 'dague', 1),
 'roi': (COURONNE, 'g', ROBE, ['hermine', 'boucle'], ['cape', 'hermine'], dict(A='nuit', X='rouge', B='rouge', G='blanc', peau='rose'), 'sceptre', 1),
 'reine': (HENNIN, 'g', ROBE, ['collier', 'boucle'], [], dict(H='rose', A='rose', X='rose', B='lin', G='blond', peau='rose', L='or'), None, 0),
}
DEVANT['camailgris'] = (0, -5, r('.mMmM#MmMm. mMmMmMmMmMm ##mMmMmMm##'))
ETROIT = {id(t) for t in (CAPUCHE, MASQUE, BEGUIN)}

# de dos, une barbe ne se voit pas : la nuque est droite
NUQUE = {id(CHAUVE): CHAUVE[:9]+['....#SSSSSSSSSSS#....']*2+['.....#SSSSSSSSS#.....', '......#########......', '.'*21], id(COURONNE): COURONNE[:9]+['...#SSSSSSSSSSSSS#...']*4+['....#SSSSSSSSSSS#....', '.....###########.....', '.'*21][:len(COURONNE)-13]}

def debout(g):
    """un objet couché (la poignée à gauche) remis debout, la tête en haut"""
    return [''.join(t[x] for t in g) for x in range(len(g[0])-1, -1, -1)]

def palette(c):
    k = {a: b for a, b in FIXE.items()}
    for m, lettres in (('A', 'Aaq'), ('X', 'Xxj'), ('B', 'Bbd'), ('C', 'Cce'), ('L', 'Llf'), ('H', 'Hhk'), ('R', 'Rrn')): k.update(zip(lettres, (PEAU[c.get('peau', 'claire')] if c.get(m) == 'peau' else TONS[c.get(m, {'L': 'cuir', 'R': 'rouge'}.get(m, 'nuit'))]).split()))
    k.update(zip('Ssz', PEAU[c.get('peau', 'claire')].split())); k.update(zip('Ggt', POIL[c.get('G', 'brun')].split())); k.update(zip('yoO', TONS['or'].split())); k.update(zip('wvu', TONS['lin'].split())); return k

def humain(nom, objet=False, sens=0, ombre=True, outil=None):
    """sens : 0 à 7, dans l'ordre de ses planches (0 de face, à peine à gauche ; 1 à gauche ; 2 et 3 de dos ; puis le reflet)"""
    tete, nuque, corps, devant, derriere, coul, sien, mains = GENS[nom]; tdos = sens in (2, 3, 4, 5) and NUQUE.get(id(tete)); pal = palette(coul); k = min(sens, 7-sens); reflet = sens > 3; dos = k >= 2; fort = k in (1, 2); im = Image.new('RGBA', (W, H)); g = {}
    def pose(d, x, y, ton=0):
        for j, t in enumerate(d):
            for i, l in enumerate(t):
                if l != '.': g[x+i, y+j] = (SUITE.get(l, l) if ton else l)
    yc = PIED-len(corps)+1; yt = yc-len(tete)+1; gl = -1 if fort else 0
    pose(corps, C-9, yc)
    if dos:                                          # le dos : pas de fente ni de boucle, la cape ou la tresse par-dessus
        for n in derriere: q, x, d = DOS[n]; pose(d, C+x, yc+q)
    else:
        for n in [None]+devant:
            if n is None and any(v in devant for v in ('camail', 'hermine', 'fourrure', 'camailgris', 'plastron')): continue
            q, x, d = DEVANT[n or 'col']; pose(d, C+x+(0 if len(d[0]) > 10 else gl), yc+q)
    if tdos: tete = tdos
    pose(tete, C-10, yt)
    if dos:
        for j, t in enumerate(tete):
            if '#' not in t or not any(l in 'Szm' for l in t) and not (nuque in 'hv' and j > (0 if tete is HEAUME else 4) and j < len(tete)-1): continue
            a, b = t.index('#'), 20-t[::-1].index('#')
            if tete is HENNIN: b = 16
            for i in range(a+1, b):
                l = nuque if nuque != 'm' else 'mM'[(i+j) % 2]
                if nuque == 's': l = 'S' if j < 5 else 'G' if j < 11 else 's'
                if tete is TONSURE and j < 3: l = 'S' if 5 < i < 15 else 'G'
                if l in 'sgvhGS' and l != 'S': l = {'s': 'Ssz', 'g': 'Ggt', 'G': 'Ggt', 'v': 'wvu', 'h': 'Hhk'}[l][0 if i < 9 else 1 if i < 14 else 2]
                g[C-10+i, yt+j] = l
        if tete is TONSURE: pass
    elif tete is not HEAUME:                         # les yeux : le plus loin rétrécit quand la tête tourne
        y = next(j for j, t in enumerate(tete) if 'SSSSS' in t and j > 4 or tete is BEGUIN and j == 8 or tete is CAPUCHE and j == 7); y = {id(CHAUVE): 5, id(TONSURE): 5, id(CHEVEUX): 6, id(HENNIN): 12, id(COURONNE): 7}.get(id(tete), y)
        cols = ((7, 8, 11, 12) if not fort else (7, 10, 11)) if id(tete) in ETROIT else ((6, 7, 8, 11, 12, 13) if not fort else (5, 6, 10, 11, 12))
        for x in cols:
            for q in (0, 1): g[C-10+x, yt+y+q] = '#'
        if tete in (NASAL, PLUMET):
            x = C-10+(9 if fort else 10)
            for q in range(-1, 3): g[x, yt+y+q] = 'H' if q < 2 else '#'; g[x+1, yt+y+q] = 'k' if q < 2 else '#'
    for (x, y), l in list(g.items()):                # l'ombre du côté opposé au regard, le dos plus sombre
        if dos and l not in 'yow': l = SUITE.get(l, l)
        if fort and x > C+3: l = SUITE.get(l, l)
        g[x, y] = l
    px = im.load()
    if ombre:
        for y, l in enumerate((11, 13, 15, 15, 15, 13, 9)):
            for i in range(l): px[C-l//2+i, PIED-3+y] = (0, 0, 0, 161)
    cj = Image.new('RGBA', im.size); q = cj.load()
    for (x, y), l in g.items():
        if 0 <= x < W and 0 <= y < H: q[2*C-x if reflet else x, y] = hx(pal[l])
    # les objets et les mains
    ob = Image.new('RGBA', im.size); o = ob.load(); po = {**pal, **{'#': '000000', 'w': 'ffffff', 'p': 'a86a30', 'q': '6e3c14', 'A': 'd0d4d8', 'B': '94989c', 'E': '5a5e62', 'V': 'd42015', 'U': '7a0000'}}
    def colle(d, x, y, c, f=None):
        for j, t in enumerate(d):
            for i, l in enumerate(t):
                if l != '.' and 0 <= x+i < W and 0 <= y+j < H: (f or o)[x+i, y+j] = hx(c[l])
    outil = outil or sien; tenu = 0 if not (objet and outil) else mains if objet is True else objet; ma = {**pal, 'S': pal['s'], 's': pal['S']} if dos else pal
    droite = dos                                     # il est droitier : à gauche de l'image de face, à droite de dos
    if tenu == 1:
        d = debout(OBJET[outil][1]); bas = {'lance': 13, 'fourche': 13, 'marteau': 11}.get(outil, 10); x = C+(9 if droite else -9); colle(d, x-len(d[0])//2, yc+bas-len(d), po); colle(MAIN, x-(1 if droite else 2), yc+5, ma); colle(MAIN, C-9 if droite else C+6, yc+6, ma, q)
        im.alpha_composite(cj); im.alpha_composite(ob)
    elif tenu == 2:
        d = OBJET[outil][1]; x = C-len(d[0])//2+2; colle(d, x, yc+5-len(d)//2, po)
        if not dos: colle(MAIN, C-6, yc+4, ma); colle(MAIN, C+3, yc+4, ma)
        if not reflet: ob = ob.transpose(Image.FLIP_LEFT_RIGHT)
        for v in ((ob, cj) if dos else (cj, ob)): im.alpha_composite(v)
    else:
        colle(MAIN, C-9, yc+6, ma, q); colle(MAIN, C+6, yc+6, ma, q); im.alpha_composite(cj)
    return im

def planche(objet=True, noms=None):
    noms = noms or list(GENS); im = Image.new('RGBA', (W*8, H*len(noms)))
    for j, n in enumerate(noms):
        for s in range(8): im.alpha_composite(humain(n, objet, s), (W*s, H*j))
    return im
if __name__ == '__main__':
    for n, v in GENS.items():
        assert all(len(t) == 21 for t in v[0]), (n, [(t, len(t)) for t in v[0] if len(t) != 21]); assert all(len(t) == 19 for t in v[2]), (n, [(t, len(t)) for t in v[2] if len(t) != 19])
    i = planche(); i.save(os.path.join(ICI, 'planche-6-humains.png')); print(i.size)
