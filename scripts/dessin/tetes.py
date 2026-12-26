# Les têtes, de face, à choisir : le même visage et les mêmes yeux que la tête validée, dessous ; une coupe, une barbe, un accessoire, par-dessus.
# Tout se combine et se recolore. python3 scripts/dessin/tetes.py -> art/patrons/tetes-choix-2.png (la première planche, tetes-choix.png, reste pour ses numéros)
# H M D cheveux (clair, moyen, sombre ; la lumière vient d'en haut à droite) ; p s peau ; A a accent ; G g or ; L l cuir ; W x linge ; F fleur ; r cicatrice ; K noir ; . on garde le dessous
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image, ImageDraw, ImageFont
from pieces import hx
import lambda_ as L
from habiller import POIL, PEAU
def T(y, t): return {y+i: r for i, r in enumerate(t.split())}
VISAGE = T(9, '''.....#######.....  ...##spppppp##...  ..#spppppppppp#..  ..#spppppppppp#..  ..#spppppppppp#..  ..#spppppppppp#..  ..#spppppppppp#..
 ..#sp#Wppp#Wpp#..  ..#spBBpppBBpp#..  ..#spppppppppp#..  ...#spppppppp#...  ...###########...''')
HAUT = '.....#######.....  ...##MHHHHHH##...  ..#DMMHHHHHHHH#..  '
COUPES = {
 'bol': T(9, HAUT+'..#DMMMHHHHHHH#..  ..#DMMMMHHHHHH#..  ..#DDMMMMHHHHH#..  ..#DDDMMMMMMMM#..  ...Ds..sss..sM...  ...D.........D...'),
 'court': T(9, HAUT+'..#DMMMMMMHHHH#..  ..#DDsssssssMH#..  ..#Ds.......sM#..  ...D.........M...  ...D.........M...'),
 'meche': T(8, '......######.....  ....##MHHHHH##...  ...#MMHHHHHHHH#..  ..#DMHHHHHHHHH#..  ..#DMMHHHHHHMH#..  ..#DMMMMHHMMsM#..  ..#DDMMMMssppM#..  ..#DDssppppppM#..  ...D.........M...'),
 'pics': T(6, '.......#...#.....  ....#.#H#.#H#....  ...#M##HH#HH###..  ...#MMHHHHHHHH#..  ..##MMHHHHHHH##..  .#MMMMHHHHHHHHH#.  ..#DMMMHHHHHHH#..  ..#DMMMMHHMHHH#..  ..#DDMDMMHMMHM#..  ..#DsMssMMsMsM#..  ...D.........M...'),
 'milong': T(9, HAUT+'..#DMMMHHHHHHH#..  .#DDMMMDsHHHHHH#.  .#DDMMssppsHHHH#.  .#DDMsppppppHHH#.  .#DDs........HH#.  .#DD.........HH#.  .#DDM.......MHH#.  .#DDM.......MHH#.  .#DDM#######MHH#.  ..#DD#.....#HH#..  ...##.......##...'),
 'chauve': T(15, '.....DD...DD.....'),
 'crete': T(6, '......#####......  .....#MHHHH#.....  .....#MHHHH#.....  ....##MHHHH##....  .....sMHHHH......  .....sMHHHH......  .....sMHHHH......  .....sDMHHM......  ......sDMMs......  .....DD...DD.....'),
 'chignon_h': T(5, '......#####......  .....#MHHHH#.....  .....#DMHHM#.....  ......#DDD#......  ....##DMMMM##....  ...#MMMHHHHHH#...  ..#DMMMHHHHHHH#..  ..#DMMMMHHHHHH#..  ..#DDsssssssHM#..  ..#Ds.......sM#..  ...D.........M...'),
 'long': T(9, HAUT+'.#DDMMMHHHHHHHH#.  .#DDMMMMHHHHHHH#.  .#DDDMMMMHHHHHH#.  .#DDDDMMMMMMMHH#.  .#DDs..sss..sHH#.  .#DD.........HH#.  .#DDM.......MHH#.  .#DDM.......MHH#.  .#DDM#######MHH#.  .#DDM#.....#MHH#.  .#DDM#.....#MHH#.  .#DDM#.....#MHH#.  ..#DD#.....#HH#..  ...##.......##...'),
 'queue': T(8, '............####...  ......#######HHH#..  ....##MHHHHHH##HHH#  ...#DMMHHHHHHHH#HH#  ...#DMMMHHHHHHH#HH#  ...#DMMMMHHHHHH#HH#  ...#DDMMMssHHHH#MH#  ...#DDMsspppsHM#MH#  ....D.........M#MH#  ...............#M#.  ................#..'),
 'chignon': T(4, '......#####......  .....#MMHHH#.....  ....#MMHHHHH#....  ....#DMMHHHH#....  .....#DDMMM#.....  ....###DDD###....  ...#MMHHHHHHH#...  ..#DMMHHHHHHHH#..  ..#DMMMHHHHHHH#..  ..#DMMMsssHHHH#..  ..#DDMspppsHHM#..  ..#DDspppppsHM#..  ...D.........M...'),
 'tresses': T(9, '.....#######.....  ...##MMMDHHH##...  ..#DMMMMDHHHHH#..  ..#DMMMDsDHHHH#..  ..#DMMDspsDHHH#..  ..#DMDspppsDHH#..  ..#DDspppppsHM#..  .##D.........M##.  .#MD.........HH#.  .#DM.........MH#.  .#MD#.......#HH#.  .#DM#########MH#.  .#MD#.......#HH#.  .#DM#.......#MH#.  .#aa#.......#AA#.  .#MD#.......#HH#.  ..##.........##..'),
 'carre': T(9, HAUT+'.#DMMHHHHHHHHHH#.  .#DMMMHHHsMHHHH#.  .#DDMMHsppsMHHH#.  .#DDMMsppppsHHH#.  .#DDs........HH#.  .#DDD.......MHH#.  .#DDM.......MHH#.  .#DDM.......MHM#.  ..##D#######M##..'),
 'boucles': T(7, '.......###..##.....  .....##MHH##HH##...  ....#MMHHHMHHHHH#..  ...#MMDMHHHHMHHHH#.  ..#DMMMMDHHHHHMHH#.  ..#DDMDMMHHDHHHHHH#  .#DMMDMMDHHMHDHHHH#  .#DDMMsDspHssHMHHH#  ..#DDMsppppppsHHMH#  .#DDDM........HHMH#  .#DMDD........HHHH#  ..#DDDM......MHHH#.  ..#DMDD......HMHH#.  ...#DD#######HHH#..  ....##.......###...'),
 'garconne': T(9, HAUT+'..#DMMMHHHHHHH#..  ..#DMMHHHMHHHH#..  ..#DMMMHMsMHHH#..  ..#DMMMsspsMHM#..  ...DM.......HM...  ...D.........M...'),
 'tresse': T(9, HAUT+'..#DMMHHHHHHHH#..  ..#DMMHHHHMsHH#..  ..#DMMHHMsppsH#..  ..#DDMMsppppsM#..  ...D.........MH#.  ...D.........HH#.  ............#MH#.  ............MHH#.  ............#HHM.  ...........#HMM#.  ...........#MHH#.  ...........#HHM#.  ...........#aAA#.  ...........#MH#..  ............##...'),
 'couronne': T(13, '..#M.........H#..  .#MM.........HH#.  .#DM.HH...HH.HH#.  .#DM.........HH#.  .#DM.........HM#.  ..#D.........M#..'),
 'arriere': T(9, HAUT+'..#DMsssssssHH#..  ..#Ms.......sH#..  ..#M.........H#..  ..#D.MM...HH.H#..  ...D.........M...'),
 'chignon_v': T(6, '......#####......  .....#DMMHH#.....  .....#DDMMM#.....  .....#######.....  ...##MMMDHHH##...  ..#DMMMMDHHHHH#..  ..#DMMMDsDHHHH#..  ..#DMMsspssHHH#..  ..#DMspppppsHH#..  ..#DD.......HM#..  ...D.........M...'),
 'frise': T(8, '.....##.##.##....  ....#MM#HH#HH#...  ...#MMHMHHHMHH#..  ..#DMDMMHHMHHH#..  .#DMMMDMHHHHMHH#.  .#DDMsMssHssHHH#.  .#DMDs.....sMHH#.  .#DDs.......sHM#.  ..#D.........M#..  ..#D.........M#..'),
 'couettes': T(9, '......#######......  ....##MHHHHHH##....  .###DMMHHHHHHHH###.  #MMaDMMMHHHHHHHAHH#  #DM#DMMMMHHHHHH#HH#  #DM#DDMMMMHHHHH#HH#  #DD#DDDMMMMMMMM#MH#  .##.Ds..sss..sM.##.  ....D.........D....'),
}
COUPES.update({
 'H5a': T(9, HAUT+'..#DMMMHHMHHHH#..  ..#DMMHHMssHHH#..  ..#DMMHMspppHH#..  ..#DMMsppppsHH#..  ..#DM.......HH#..  ..#DM.......HH#..  .#DMM.......HHM#.  .#DM.........HM#.  ..#D#########M#..  ...#.........#...'),
 'H5b': T(9, HAUT+'..#DMMMMHHHHHH#..  ..#DMMssssMHHH#..  ..#DMspppppsHH#..  ..#DsppppppsHM#..  ..#D.........M#..  ..#D.........M#..  .#DD.........MM#.  .#DM#.......#HM#.  .#DM#########HM#.  .#DM#.......#HM#.  ..##.........##..'),
 'F5a': T(9, HAUT+'..#DMMHHHHHHHH#..  ..#DMMMHHHMsHH#..  ..#DMMHHMsppsH#..  .#DMMHMspppppHH#.  .#DMM........HH#.  .#DM.........HH#.  .#DMM.......MHM#.  ..#DM.......MM#..'),
 'F5b': T(8, '.......####......  .....##HHHH#.....  ...##MMHHHHH##...  ..#DMMHHHHHHHH#..  .#DMMHHHMHHHHH#..  .#DDMMHMssHHHHH#.  ..#DMHMspppsHH#..  .#DMMsppppppsHH#.  .#DDM........HHM#  ..#DM.......HH#..  .#DMM.......MHH#.  .#DD.........HM#.  ..##.........##..'),
 'F1a': T(9, HAUT+'..#DMMMHHHHHHH#..  ..#DMMMMHHHHHH#..  ..#DDMMMMHHHHH#..  ..#DDMMMMMMMHH#..  .#DDs..sss..sHH#.  .#DM.........HH#.  .#DM.........HH#.  .#DM.........HH#.  .#DM#########HH#.  ..#D#.......#H#..  ...#.........#...'),
 'F1b': T(9, HAUT+'..#DMMHHHHHHHH#..  ..#DMMHHHMsHHH#..  ..#DMMHMspppHH#..  ..#DDMspppppHH#..  ...D.........HH#.  ...D.........HH#.  ............MHH#.  ............MHH#.  ............MHH#.  ...........#MHH#.  ...........#MHH#.  ...........#MH#..  ............##...'),
 'F4a': T(9, '.....#######.....  ...##MMMDHHH##...  ..#DMMMMDHHHHH#..  ..#DMMMDsDHHHH#..  ..#DMMDspsDHHH#..  ..#DMDspppsDHH#..  ..#DDspppppsHM#..  ..#D.........M#..  ..#D.........M#..  .#MD.........HH#.  .#DM.........MH#.  .#aa#########AA#.  .#MD#.......#HH#.  ..##.........##..'),
 'F4b': T(8, '....##.###.##....  ...#MH#MHH#HH#...  ..#DMMHDMHHDHH#..  ..#DDDDDDDDDMM#..  ..#DMMMDHHHHHH#..  ..#DMMDsDHHHHH#..  ..#DMDspppsDHH#..  ..#DDspppppsHM#..  ...D.........M...'),
 'H6a': T(10, '...##sqppppp##...  ..#sqpppppPPpp#..  ..#sqqppppPPPp#..  ..#ssqpppppPpp#..  ..#ssqqppppppp#..  ..#ssDDqqqDDpp#..  .#ss.........pp#.  .#ss.........pp#.  ...ssqqqpppppp...  ....sssqqqppp....'),
 'H6b': T(10, '...##iihhhhh##...  ..#iihhhhhhhhh#..  ..#iiihhhhhhhh#..  ..#iiihhhhhhhh#..  ..#iisssssssih#..  ..#isDDpppDDph#..  .#si.........hp#.  .#ss.........pp#.'),
 'N1': T(7, '.....##.##.......  ....#MH#HH##.....  ...#MMHHMHHH#....  ..##DMMHHDHHH#...  ..#DMDMHHMHHHH#..  ..#DMMMDHHHMHH#..  ..#DDMsMsHMsHM#..  ..#Ds.......sM#..  ...D.........M...  ...D.........M...'),
 'N2': T(9, HAUT+'..#DMMMHHHHHHH#..  ..#DsssssssssM#..  ...D.........M...  ...D.........M...  .................  .................  ..............##.  .............#HM#  .............#HM#  .............#AA#  .............#HM#  ..............##.'),
 'N3': T(9, '.....#######.....  ...##MMMDHHH##...  ..#DMMMMDHHHHH#..  ..#DMMMDDDHHHH#..  ..#DMMMsssHHHH#..  ..#DMMspppsHHH#..  ..#DMspppppsHM#..  ...DM.......HM...  ...D.........M...'),
 'N4': T(6, '.......######....  .....##MHHHHH#...  ....#MMHHHHHHH#..  ...#DMMHHHHHHH#..  ..##DMMMHHHHHM#..  ..#DDDMMMMMMMM#..  ..#DsssssssssM#..  ...D.........M...  ...D.........M...  ...D.........M...'),
 'N5': T(8, '.....#######.....  ...##MHMHHMHH#...  ..#DMDHHDHHDHH#..  .#DMDMHDHHDHHDH#.  .#DMDMHDsDHDHDH#.  .#DMDMDspsDMDHH#.  .#DMDDspppsDDHH#.  .#DMDspppppsDHH#.  .#DM.........HH#.  .#DM.........HH#.  .#DM.........HH#.  .#D#.........#H#.  ..#...........#..'),
 'N6': T(6, '...###.......###...  ..#MMH#.....#HHH#..  ..#DMM#.....#HHH#..  ..#DDM#######HHM#..  ...###MHHHHHH###...  ...#DMMHHHHHHHH#...  ...#DMMMHHHHHHH#...  ...#DMMMMHHHHHH#...  ...#DDMMsssMHHH#...  ...#DMspppppsHM#...  ....D.........M....'),
 'N7': T(9, '.....#######.....  ...##MHHHHHH##...  ..#iiMHHHHHHHH#..  ..#iiiMHHHHHHHH#.  ..#iiisMMHHHHHH#.  ..#iisppssMHHHH#.  ..#ispppppsMHHH#.  ...i.........HH#.  ...i.........HH#.  ............MHH#.  ............MHM#.  .............##..'),
 'N8': T(9, '.....#######.....  ...##DMDHDHD##...  ..#DMDMDHDHDHD#..  ..#DMDMDHDHDHD#..  ..#DMDMDHDHDHD#..  ..#DsssssssssM#..  ...D.........M...  .................  .................  ..#D.........M#..  ..#M.........H#..  ..#D#########M#..  ...#.........#...'),
})
COUPES['epi'] = {**COUPES['court'], **T(6, '...........#.....  ..........#H#....  .........#HH#....  .....####HH##....')}
COUPES['carre_frange'] = {**COUPES['carre'], **T(13, '.#DMMMMHHHHHHHH#.  .#DDMMMMHHHHHHH#.  .#DDDMMMMMMMHHH#.  .#DDs..sss..sHH#.')}
FICHU = T(9, '.....#######.....  ...##aAAAAAA##...  ..#aaAAAAAAAAA#..  ..#aaaAAAAAAAA#..  ..#aaaaAAAAAAA#..  ..#aaMMMMHHHAA#..  ..#aMssssssHHA#..  ..#a.........A#..  ..#a.........A#..  ..#a.........A#..  ..#aa.......AA#..  ...#aa#####AA#...  .....#aaaAA#.....  ......#aA#.......  .......##........')
BARBES = {
 'courte': T(17, '...D.........M...  ...DMMMpppHHHM...  ....DMMMMHHHH....'),
 'pleine': T(17, '...DM.......HM...  ...DMMMMMHHHHM...  ...#DMMMMHHHH#...  ...##DMMMHHH##...  .....#######.....'),
 'tressee': T(17, '...DM.......HM...  ...DMMMMMHHHHM...  ...#DMMMMHHHH#...  ...##DMMMHHH##...  .....#DMMHH#.....  .....#DDMHH#.....  ......#aAA#......  ......#DMH#......  .......###.......'),
 'moustache': T(18, '....DMMMsHHHM....'),
 'bouc': T(18, '.......DMH.......  .......DMH.......  ....###DMH###....  .......###.......'),
 'longue': T(17, '...DM.......HM...  ...DMMMMMHHHHM...  ...#DMMMMHHHH#...  ...#DMMMMHHHH#...  ....#DMMHHHH#....  ....#DMMMHHH#....  .....#DMMHH#.....  .....#DDMHH#.....  ......#DMH#......  .......###.......'),
}
OBJETS = {
 'bandeau': T(13, '..#aaaaAAAAAAA##.  ..#aaaaaaaaaaaAA#  ..............#aA#  ...............#.'.replace('..............#aA#', '..............#A#').replace('  ...............#.', '  ...............#.')),
 'cache-œil': T(15, '...KKKKKKKKKKK...  ....KKKK.........  ....KKKK.........  .....KK..........'), 'boucles d\'oreilles': T(17, '..G...........G..  ..g...........g..'),
 'lunettes': T(15, '....gggg.gggg....  ....g..ggg..g....  ....g..g.g..g....  ....gggg.gggg....'), 'cicatrice': T(14, '............r....  ...........r.....  .................  .................  ..........r......  .........r.......'),
 'fleur': T(9, '............F....  ...........FGF...  ............F....'), 'fichu': FICHU,
 'peinture': T(18, '....aaa...AAA....  .....a.....A.....'), 'ruban': T(8, '.........##.##...  ........#AA#AA#..  ........#aAaAA#..  .........##.##...'),
 'rousseur': T(18, '.....r.r..r.r....'),
}
BARBES.update({
 'B4a': T(18, '.......MHH.......  .....DMMDHHH.....'), 'B4b': T(18, '......DMHHM......  ....DMM...HHM....  ....DM#####HM....  ....#D#...#M#....'),
 'B5a': T(19, '......DMMHH......  ......#DMH#......  .......###.......'), 'B5b': T(18, '......DMHHM......  .......DMH.......  ......#DMH#......  .......#M#.......  ........#........'),
 'favoris': T(16, '...DM.......HM...  ...DM.......HM...  ...DMM.....HHM...  ....DM.....HM....'), 'trois jours': T(17, '...i.........h...  ...iiihssshhhh...  ....iiihhhhhh....'),
})
OBJETS.update({
 'A9a': T(16, '...aa..aaA..AA...  ...aa..aaA..AA...'), 'A9b': T(18, '....a.a...A.A....  ....a.a...A.A....'), 'A9c': T(13, '.....aA..........  .....aA..........  .....aA..........  .................  .................  .....aA..........  .....aA..........'),
 'plume': T(3, '.............##..  ............#WA#.  ............#WA#.  ...........#WWA#.  ...........#WA#..  ...........#xa#..  ............#x#..  ............x....'),
 'monocle': T(15, '.........GGGG....  .........G..G....  .........G..G....  .........gGGG....  ............g....  ............g....'), 'foulard': T(9, '.....#######.....  ...##aAAAAAA##...  ..#aaAAAAAAAAA#..  ..#aaaAAAAAAA###.  ..#aaaaaaaaaa#AA#  ..............#A#  ...............#.'), 'serre-tête': T(11, '..#aaAAAAAAAAA#..'),
})
MAINS = {k: [hx(c) for c in v.split()] for k, v in {'claire': 'ffcaa4 eca680 a86440', 'rose': 'ffb888 e89a6c a86440', 'mate': 'c88858 a06438 6c3e20', 'foncée': '7c4a28 5a3218 3a1e0c'}.items()}
YEUX = {'bleu': '2a6cf0', 'marron': 'c07428', 'vert': '2ea043', 'gris': '7c8a9c'}
ROUGE, OR_, CYAN, VERT = 'd42a1c a01410', 'ffdc30 f0a008', '4af0ff 18b4d8', '009e12 007f0e'
def corps(habit, peau):
    L.rendu('A'); L.TONS['main'] = MAINS[peau]; L.TONS['habit'] = [hx(c) for c in habit.split()]; return L.perso('2', 'S', corps=None)
def tete(coupe, poil='brun', peau='claire', barbe=None, objets=(), accent=ROUGE, habit='6a5a4c 4a3c32 2a201a', yeux='bleu'):
    """le personnage de face avec sa tête """
    im = corps(habit, peau); p = im.load(); a = [hx(c) for c in PEAU[peau].split()]; h = [hx(c) for c in POIL[poil].split()] if ' ' not in poil else [hx(c) for c in poil.split()]
    m = {'#': (0, 0, 0, 255), 'K': hx('1a161e'), 'H': h[0], 'M': h[1], 'D': h[2], 'p': a[0], 's': a[2], 'W': hx('ffffff'), 'x': hx('c8c4bc'), 'B': hx(YEUX[yeux]), 'A': hx(accent.split()[0]), 'a': hx(accent.split()[1]),
         'G': hx('ffdc30'), 'g': hx('c88410'), 'F': hx('ff7aa8'), 'r': hx('c4583c')}
    mix = lambda a, b, f: tuple(round(a[i]*(1-f)+b[i]*f) for i in range(3))+(255,)
    m['P'], m['q'], m['h'], m['i'] = mix(a[0], hx('ffe0b8'), .22 if peau in ('foncée', 'mate') else .5), mix(a[0], a[2], .5), mix(a[0], h[2], .4), mix(a[0], h[2], .6)      # P reflet, q demi-ombre, h i cheveux rasés
    for y in range(21):
        for x in range(32):
            if y < 20 or 10 <= x <= 22: p[x, y] = (0, 0, 0, 0)
    for c in (VISAGE, COUPES[coupe], BARBES.get(barbe, {}), *(OBJETS[o] for o in objets)):
        for y, r in c.items():
            for i, k in enumerate(r):
                if k != '.': p[16-len(r)//2+i, y] = m[k]
    return im
BLANC = 'f4f2ee c8c4c4 8c8890'; CHATAIN = 'a8683a 7c4824 4a2810'
bleu, brun, ocre, prune, mousse, gris = '5a6a86 3e4a64 242c40', '7a5a40 5a3e2a 32200f', 'a8844a 80602e 4c3614', '7a4a5e 583244 301824', '6a7448 4a5430 28301a', '74706c 54504e 302e2e'
CASES = [
 ('Refaites : H5 et F5 (moins casque), F1 et F4 (on voit le corps)', [('H5a', 'H5a', dict(poil='noir', habit=prune), 'dans le cou'), ('H5b', 'H5b', dict(poil=CHATAIN, habit=bleu), 'derrière'), ('F5a', 'F5a', dict(poil='noir', habit=gris), 'plongeant'), ('F5b', 'F5b', dict(poil='roux', habit=mousse, yeux='vert'), 'ondulé'),
   ('F1a', 'F1a', dict(poil='roux', habit=mousse), 'aux épaules'), ('F1b', 'F1b', dict(poil='brun', habit=ocre, yeux='marron'), 'd\'un côté'), ('F4a', 'F4a', dict(poil='noir', peau='mate', habit=ocre, yeux='marron'), 'courtes'), ('F4b', 'F4b', dict(poil='blond', habit=prune), 'en couronne')]),
 ('Refaits : chauve, moustache, bouc, peintures', [('H6a', 'H6a', dict(peau='foncée', poil='noir', habit=ocre, yeux='marron'), 'chauve'), ('H6b', 'H6b', dict(peau='claire', poil='noir', habit=gris), 'rasé'), ('B4a', 'meche', dict(poil=CHATAIN, barbe='B4a', habit=prune, yeux='vert'), 'moustache'), ('B4b', 'court', dict(poil='roux', barbe='B4b', habit=mousse, yeux='vert'), 'tombante'),
   ('B5a', 'court', dict(poil='brun', barbe='B5a', habit=gris), 'bouc'), ('B5b', 'N3', dict(poil='brun', barbe='B5b', habit=bleu), 'pointu'), ('A9a', 'crete', dict(poil='noir', objets=['A9a'], habit=gris), 'bandeau'), ('A9b', 'pics', dict(poil='brun', peau='claire', objets=['A9b'], habit=brun, yeux='gris'), 'griffes')]),
 ('Nouvelles coiffures', [('N1', 'N1', dict(poil='brun', peau='mate', habit=mousse, yeux='marron'), 'bouclé'), ('N2', 'N2', dict(poil='noir', habit=bleu, yeux='gris'), 'catogan'), ('N3', 'N3', dict(poil='blond', habit=brun), 'raie milieu'), ('N4', 'N4', dict(poil='noir', peau='rose', habit=ocre), 'banane'),
   ('N5', 'N5', dict(poil='brun', peau='foncée', habit=gris, yeux='marron'), 'dreads'), ('N6', 'N6', dict(poil='roux', habit=bleu, yeux='vert'), 'macarons'), ('N7', 'N7', dict(poil='blond', habit=prune), 'côté rasé'), ('N8', 'N8', dict(poil='noir', peau='foncée', habit=mousse, yeux='marron'), 'nattes')]),
 ('Nouvelles barbes, nouveaux accessoires', [('B6', 'arriere', dict(poil='brun', barbe='favoris', habit=ocre), 'favoris'), ('B7', 'pics', dict(poil='noir', barbe='trois jours', habit=brun, yeux='gris'), 'trois jours'), ('A9c', 'H6a', dict(poil='noir', peau='rose', objets=['A9c'], habit=gris), 'trait'), ('A10', 'garconne', dict(poil='roux', objets=['rousseur'], habit=mousse, yeux='vert'), 'rousseur'),
   ('A12', 'bol', dict(poil='brun', objets=['plume'], habit=prune), 'plume'), ('A13', 'court', dict(poil='gris', objets=['monocle'], habit=bleu), 'monocle'), ('A14', 'F1b', dict(poil='noir', peau='mate', objets=['foulard'], habit=ocre), 'foulard'), ('A15', 'F1a', dict(poil='blond', objets=['serre-tête'], habit=gris), 'serre-tête')]),
 ('Sauvées des vieux et des jeunes, et la couleur des yeux', [('H9', 'couronne', dict(poil='brun', habit=mousse), 'dégarni'), ('H10', 'arriere', dict(poil='noir', habit=prune), 'en arrière'), ('H11', 'frise', dict(poil='noir', peau='foncée', habit=ocre, yeux='marron'), 'frisé'), ('H12', 'epi', dict(poil='roux', habit=bleu), 'épi'),
   ('F9', 'couettes', dict(poil='brun', accent=ROUGE, habit=gris), 'couettes'), ('F10', 'chignon_v', dict(poil='blond', habit=brun), 'chignon tiré'), ('Y1', 'bol', dict(poil='brun', yeux='marron'), 'marron'), ('Y2', 'bol', dict(poil='brun', yeux='vert'), 'vert')])]
def planche():
    Z, CW, CH, TX = 7, 27, 37, 24; W, H = CW*8*Z, len(CASES)*(CH*Z+TX*2); o = Image.new('RGB', (W, H), '#16240f'); g = ImageDraw.Draw(o); f = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n)
    for j, (nom, cases) in enumerate(CASES):
        y0 = j*(CH*Z+TX*2); im = Image.new('RGBA', (CW*8, CH), hx('5a8a3c'))
        for i, (_, coupe, k, _) in enumerate(cases): im.alpha_composite(L.ombre(tete(coupe, **k)).crop((3, 2, 3+CW-1, 39)), (CW*i, 0))
        g.text((10, y0+TX//2), nom, font=f(17), fill='#ffffff', anchor='lm'); o.paste(im.convert('RGB').resize((im.width*Z, im.height*Z), 0), (0, y0+TX))
        for i, (c, _, _, n) in enumerate(cases): g.text(((CW*i+CW//2)*Z, y0+TX+CH*Z+TX//2), f'{c}  {n}', font=f(15), fill='#ffd84a', anchor='mm')
    o.save(os.path.join(L.D, 'tetes-choix-2.png')); print(o.size)
if __name__ == '__main__':
    for d in (COUPES, BARBES, OBJETS):
        for n, c in d.items():
            for y, r in c.items(): assert len(r) in (17, 19), (n, y, len(r), r)
    planche()
