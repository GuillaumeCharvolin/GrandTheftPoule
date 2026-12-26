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
 'chignon_h': T(4, '......#####......  .....#MHHHH#.....  .....#MMHHH#.....  .....#DMMHH#.....  ......#aAA#......  ....##DMMMM##....  ...#MMMHHHHHH#...  ..#DMMMHHHHHHH#..  ..#DMMMMHHHHHH#..  ..#DDsssssssHM#..  ..#Ds.......sM#..  ...D.........M...'),
 'long': T(9, HAUT+'.#DDMMMHHHHHHHH#.  .#DDMMMMHHHHHHH#.  .#DDDMMMMHHHHHH#.  .#DDDDMMMMMMMHH#.  .#DDs..sss..sHH#.  .#DD.........HH#.  .#DDM.......MHH#.  .#DDM.......MHH#.  .#DDM#######MHH#.  .#DDM#.....#MHH#.  .#DDM#.....#MHH#.  .#DDM#.....#MHH#.  ..#DD#.....#HH#..  ...##.......##...'),
 'queue': T(8, '............####...  ......#######HHH##.  ....##MHHHHHH##HHH#  ...#DMMHHHHHHHH#HH#  ...#DMMMHHHHHHH#HH#  ...#DMMMMHHHHHH#HH#  ...#DDMMMssHHHH#MH#  ...#DDMsspppsHM#MH#  ....D.........M#MH#  ...............#M#.  ................#..'),
 'tresses': T(9, '.....#######.....  ...##MMMDHHH##...  ..#DMMMMDHHHHH#..  ..#DMMMDsDHHHH#..  ..#DMMDspsDHHH#..  ..#DMDspppsDHH#..  ..#DDspppppsHM#..  .##D.........M##.  .#MD.........HH#.  .#DM.........MH#.  .#MD#.......#HH#.  .#DM#########MH#.  .#MD#.......#HH#.  .#DM#.......#MH#.  .#aa#.......#AA#.  .#MD#.......#HH#.  ..##.........##..'),
 'carre': T(9, HAUT+'.#DMMHHHHHHHHHH#.  .#DMMMHHHsMHHHH#.  .#DDMMHsppsMHHH#.  .#DDMMsppppsHHH#.  .#DDs........HH#.  .#DDD.......MHH#.  .#DDM.......MHH#.  .#DDM.......MHM#.  ..##D#######M##..'),
 'boucles': T(7, '.......###..##.....  .....##MHH##HH##...  ....#MMHHHMHHHHH#..  ...#MMDMHHHHMHHHH#.  ..#DMMMMDHHHHHMHH#.  ..#DDMDMMHHDHHHHHH#  .#DMMDMMDHHMHDHHHH#  .#DDMMsDspHssHMHHH#  ..#DDMsppppppsHHMH#  .#DDDM........HHMH#  .#DMDD........HHHH#  ..#DDDM......MHHH#.  ..#DMDD......HMHH#.  ...#DD#######HHH#..  ....##.......###...'),
 'garconne': T(9, HAUT+'..#DMMMHHHHHHH#..  ..#DMMHHHMHHHH#..  ..#DMMMHMsMHHH#..  ..#DMMMsspsMHM#..  ...DM.......HM...  ...D.........M...'),
 'couronne': T(13, '..#M.........H#..  .#MM.........HH#.  .#DM.HH...HH.HH#.  .#DM.........HH#.  .#DM.........HM#.  ..#D.........M#..'),
 'arriere': T(9, HAUT+'..#DMsssssssHH#..  ..#Ms.......sH#..  ..#M.........H#..  ..#D.MM...HH.H#..  ...D.........M...'),
 'frise': T(8, '.....##.##.##....  ....#MM#HH#HH#...  ...#MMHMHHHMHH#..  ..#DMDMMHHMHHH#..  .#DMMMDMHHHHMHH#.  .#DDMsMssHssHHH#.  .#DMDs.....sMHH#.  .#DDs.......sHM#.  ..#D.........M#..  ..#D.........M#..'),
 'couettes': T(9, '......#######......  ....##MHHHHHH##....  .###DMMHHHHHHHH###.  #MMaDMMMHHHHHHHAHH#  #DM#DMMMMHHHHHH#HH#  #DM#DDMMMMHHHHH#HH#  #DD#DDDMMMMMMMM#MH#  .##.Ds..sss..sM.##.  ....D.........D....'),
}
COUPES.update({
 'F1b': T(9, '.....#######.....  ...##MHHHHHH##...  ..#DMMHHHHHHHH#..  ..#DMMHHHHHHHH#..  ..#DMMHHHMMHHH#..  ..#DMMHMMssHHH#..  ..#DDMMsppppHH#..  ..#D........HHH#.  ...D........HHH#.  ...D........HHH#.  ............MHH#.  ............MHH#.  ...........#MHH#.  ............#M#..  .............#...'),
 'F1c': T(9, '.....#######.....  ...##MHHHHHH##...  ..#DMMHHHHHHHH#..  ..#DMMMHHHHHHH#..  ..#DMMsMHHHHHH#..  ..#DMsppMHHHHH#..  ..#DDspppMHHHH#..  .#DDs.....MHHHH#.  .#DM......MHHHH#.  .#DM.......MHHH#.  .#DM.......MHHH#.  .#DM#######MHHH#.  ..#D#.....#MHH#..  ...#.......###...'),
 'F3': T(4, '......#####......  .....#MHHHH#.....  .....#MMHHH#.....  .....#DMMHH#.....  ......#aAA#......  .....##DMM##.....  ...##MMHHHHH##...  ..#DMMHHHHHHHH#..  ..#DMMMHHHHHHH#..  ..#DMMMsssHHHH#..  ..#DDMspppsHHM#..  ..#DDspppppsHM#..  ...D.........M...'),
 'F3b': T(4, '......#####......  .....#MHHHH#.....  .....#MMHHH#.....  .....#DMMHH#.....  ......#aAA#......  .....##DMM##.....  ...##MHHHHHH##...  ..#DMMHHHHHHHH#..  ..#DMMMHHHHHHH#..  ..#DMMMMHHHHHH#..  ..#DDMMMMHHHHH#..  ..#DDMMMMMMMHH#..  .#DDs..sss..sHH#.  .#DM.........HH#.  .#DM.........HH#.  .#DM.........HH#.  .#DM#########HH#.  ..#D#.......#H#..  ...#.........#...'),
 'F8': T(9, '.....#######.....  ...##MMMDHHH##...  ..#DMMMMDHHHHH#..  ..#DMMMDsDHHHH#..  ..#DMMDspsDHHH#..  ..#DMDspppsDHH#..  ..#DDspppppsHM#..  ...DM.......HM...  ...DM.......HM...  ....D.......M....'),
 'N7': T(9, '.....#######.....  ...##MHHHHHH##...  ..#DMMHHHHHHHH#..  ..#DDDMMHHHHHH#..  ..#hhhsDDMMHHH#..  ..#hhsppppDMHH#..  ..#hhspppppsHH#..  ...h.........H...  ...h.........H...  .............H...'),
 'N7b': T(8, '.....#######.....  ....#MHHHHHH##...  ...#MMHHHHHHHH#..  ..#DMMMHHHHHHH#..  ..#DDDMMMMHHHM#..  ..#hhsssssssDh#..  ..#hspppppppsh#..  ..#h.........h#..  ...h.........h...  ...h.........h...'),
 'N7c': T(9, '.....#######.....  ...##MHHHHHH##...  ..#DMMHHHHHHHH#..  ..#DDMHHHHHHHH#..  ..#hhDMHHMMHHH#..  ..#hhsDMMssHHH#..  ..#hhspppppsHH#..  ..#h........HHH#.  ...h........HHH#.  ...h........HHH#.  ............MHH#.  ............MHH#.  ...........#MHH#.  ............#M#..  .............#...'),
 'H5a': T(9, HAUT+'..#DMMMHHMHHHH#..  ..#DMMHHMssHHH#..  ..#DMMHMspppHH#..  ..#DMMsppppsHH#..  ..#DM.......HH#..  ..#DM.......HH#..  .#DMM.......HHM#.  .#DM.........HM#.  ..#D#########M#..  ...#.........#...'),
 'H5b': T(9, HAUT+'..#DMMMMHHHHHH#..  ..#DMMssssMHHH#..  ..#DMspppppsHH#..  ..#DsppppppsHM#..  ..#D.........M#..  ..#D.........M#..  .#DD.........MM#.  .#DM#.......#HM#.  .#DM#########HM#.  .#DM#.......#HM#.  ..##.........##..'),
 'F5a': T(9, HAUT+'..#DMMHHHHHHHH#..  ..#DMMMHHHMsHH#..  ..#DMMHHMsppsH#..  .#DMMHMspppppHH#.  .#DMM........HH#.  .#DM.........HH#.  .#DMM.......MHM#.  ..#DM.......MM#..'),
 'F5b': T(8, '.......####......  .....##HHHH#.....  ...##MMHHHHH##...  ..#DMMHHHHHHHH#..  .#DMMHHHMHHHHH#..  .#DDMMHMssHHHHH#.  ..#DMHMspppsHH#..  .#DMMsppppppsHH#.  .#DDM........HHM#  ..#DM.......HH##.  .#DMM.......MHH#.  .#DD.........HM#.  ..##.........##..'),
 'F1a': T(9, HAUT+'..#DMMMHHHHHHH#..  ..#DMMMMHHHHHH#..  ..#DDMMMMHHHHH#..  ..#DDMMMMMMMHH#..  .#DDs..sss..sHH#.  .#DM.........HH#.  .#DM.........HH#.  .#DM.........HH#.  .#DM#########HH#.  ..#D#.......#H#..  ...#.........#...'),
 'F4a': T(9, '.....#######.....  ...##MMMDHHH##...  ..#DMMMMDHHHHH#..  ..#DMMMDsDHHHH#..  ..#DMMDspsDHHH#..  ..#DMDspppsDHH#..  ..#DDspppppsHM#..  ..#D.........M#..  ..#D.........M#..  .#MD.........HH#.  .#DM.........MH#.  .#aa#########AA#.  .#MD#.......#HH#.  ..##.........##..'),
 'F4b': T(8, '....##.###.##....  ...#MH#MHH#HH#...  ..#DMMHDMHHDHH#..  ..#DDDDDDDDDMM#..  ..#DMMMDHHHHHH#..  ..#DMMDsDHHHHH#..  ..#DMDspppsDHH#..  ..#DDspppppsHM#..  ...D.........M...'),
 'H6a': T(10, '...##sqppppp##...  ..#sqpppppPPpp#..  ..#sqqppppPPPp#..  ..#ssqpppppPpp#..  ..#ssqqppppppp#..  ..#ssDDqqqDDpp#..  .#ss.........pp#.  .#ss.........pp#.  ...ssqqqpppppp...  ....sssqqqppp....'),
 'H6b': T(10, '...##iihhhhh##...  ..#iihhhhhhhhh#..  ..#iiihhhhhhhh#..  ..#iiihhhhhhhh#..  ..#iisssssssih#..  ..#isDDpppDDph#..  .#si.........hp#.  .#ss.........pp#.'),
 'N1': T(7, '.....##.##.......  ....#MH#HH##.....  ...#MMHHMHHH#....  ..##DMMHHDHHH#...  ..#DMDMHHMHHHH#..  ..#DMMMDHHHMHH#..  ..#DDMsMsHMsHM#..  ..#Ds.......sM#..  ...D.........M...  ...D.........M...'),
 'N2': T(9, HAUT+'..#DMMMHHHHHHH#..  ..#DsssssssssM#..  ...D.........M...  ...D.........M...  .................  .................  ..............##.  .............#HM#  .............#HM#  .............#AA#  .............#HM#  ..............##.'),
 'N3': T(9, '.....#######.....  ...##MMMDHHH##...  ..#DMMMMDHHHHH#..  ..#DMMMDDDHHHH#..  ..#DMMMsssHHHH#..  ..#DMMspppsHHH#..  ..#DMspppppsHM#..  ...DM.......HM...  ...D.........M...'),
 'N4': T(6, '.......######....  .....##MHHHHH#...  ....#MMHHHHHHH#..  ...#DMMHHHHHHH#..  ..##DMMMHHHHHM#..  ..#DDDMMMMMMMM#..  ..#DsssssssssM#..  ...D.........M...  ...D.........M...  ...D.........M...'),
 'N5': T(8, '.....########....  ...##MHMHHMHH#...  ..#DMDHHDHHDHH#..  .#DMDMHDHHDHHDH#.  .#DMDMHDsDHDHDH#.  .#DMDMDspsDMDHH#.  .#DMDDspppsDDHH#.  .#DMDspppppsDHH#.  .#DM.........HH#.  .#DM.........HH#.  .#DM.........HH#.  .#D#.........#H#.  ..#...........#..'),
 'N6': T(6, '...###.......###...  ..#MMH#.....#HHH#..  ..#DMM#.....#HHH#..  ..#DDM#######HHM#..  ...###MHHHHHH###...  ...#DMMHHHHHHHH#...  ...#DMMMHHHHHHH#...  ...#DMMMMHHHHHH#...  ...#DDMMsssMHHH#...  ...#DMspppppsHM#...  ....D.........M....'),
 'N8': T(9, '.....#######.....  ...##DMDHDHD##...  ..#DMDMDHDHDHD#..  ..#DMDMDHDHDHD#..  ..#DMDMDHDHDHD#..  ..#DsssssssssM#..  ...D.........M...  .................  .................  ..#D.........M#..  ..#M.........H#..  ..#D#########M#..  ...#.........#...'),
})
COUPES['epi'] = {**COUPES['court'], **T(6, '...........#.....  ..........#H#....  .........#HH#....  .....####HH##....')}
COUPES['carre_frange'] = {**COUPES['carre'], **T(13, '.#DMMMMHHHHHHHH#.  .#DDMMMMHHHHHHH#.  .#DDDMMMMMMMHHH#.  .#DDs..sss..sHH#.')}
FICHU = T(9, '.....#######.....  ...##aAAAAAA##...  ..#aaAAAAAAAAA#..  ..#baaAAAAAAAA#..  ..#baaaAAAAAaA#..  ..#baMMMMHHHaA#..  ..#aMssssssHHA#..  ..#b.........A#..  ..#b.........A#..  ..#a.........A#..  ..#ba.......aA#..  ...#ba#####aA#...  .....#abbaA#.....  ......#aA#.......  .......##........')
BARBES = {
 'courte': T(17, '...D.........M...  ...DMMMpppHHHM...  ....DMMMMHHHH....'),
 'moustache': T(18, '....DMMMsHHHM....'),
 'bouc': T(18, '.......DMH.......  .......DMH.......  ....###DMH###....  .......###.......'),
}
OBJETS = {
 'bandeau': T(13, '..#aaaaAAAAAAA##.  ..#aaaaaaaaaaaAA#  ..............#aA#  ...............#.'.replace('..............#aA#', '..............#A#').replace('  ...............#.', '  ...............#.')),
 'cache-œil': T(15, '...KKKKKKKKKKK...  ....KKKK.........  ....KKKK.........  .....KK..........'), 'boucles d\'oreilles': T(17, '..G...........G..  ..g...........g..'),
 'lunettes': T(15, '.....gL...gL.....  ....g..gLg..L....  ....e..g.e..g....  .....eg...eg.....'), 'cicatrice': T(14, '............r....  ...........r.....  .................  .................  ..........r......  .........r.......'),
 'fleur': T(9, '............F....  ...........FGF...  ............F....'), 'fichu': FICHU,
 'peinture': T(18, '....aaa...AAA....  .....a.....A.....'), 'ruban': T(8, '.........##.##...  ........#AA#AA#..  ........#aAaAA#..  .........##.##...'),
 'rousseur': T(18, '.....r.r..r.r....'),
}
BARBES.update({
 'pleine': T(17, '...D.........M...  ...DMMpppppHHM...  ....DMMMMHHHH....  ....#DMMMHHM#....  .....#######.....'),
 'B5a': T(18, '.....DMMMHHH.....  .....DMsssHH.....  ......DMMHH......  ......#####......'),
 'B5c': T(17, '...D.........M...  ...DM.......HM...  ....DMMMMHHHH....  ......#DMH#......  .......###.......'),
 'B6a': T(16, '...DM.......HM...  ...DM.......HM...  ...DM.......HM...'),
 'B6b': T(16, '...DM.......HM...  ...DM.......HM...  ...DMM.....HHM...  ....DM.....HM....'),
 'B6c': T(16, '...DM.......HM...  ...DM.......HM...  ...DMMMMMHHHHM...  ....DM.....HM....'),
 'B4a': T(18, '.......MHH.......  .....DMMDHHH.....'), 'B4b': T(18, '......DMHHM......  ....DMM...HHM....  ....DM#####HM....  ....#D#...#M#....'),
 'B5b': T(18, '......DMHHM......  .......DMH.......  ......#DMH#......  .......#M#.......  ........#........'),
 'trois jours': T(17, '...z.........y...  ...zzy.yyy.yyy...  ....zyypspyyy....'),
})
OBJETS.update({
 'A9a': T(16, '...aa..aaA..AA...  ...aa..aaA..AA...'), 'A9b': T(18, '....a.a...A.A....  ....a.a...A.A....'), 'A9c': T(13, '.....aA..........  .....aA..........  .....aA..........  .................  .................  .....aA..........  .....aA..........'),
 'foulard': T(9, '.....#######.....  ...##aAAAAAA##...  ..#aaAAAAAAAAA#..  ..#aaaAAAAAAA###.  ..#aaaaaaaaaa#AA#  ..............#A#  ...............#.'), 'serre-tête': T(11, '..#aaAAAAAAAAA#..'),
})
MAINS = {k: [hx(c) for c in v.split()] for k, v in {'claire': 'ffcaa4 eca680 a86440', 'rose': 'ffb888 e89a6c a86440', 'mate': 'c88858 a06438 6c3e20', 'foncée': '7c4a28 5a3218 3a1e0c'}.items()}
YEUX = {'bleu': '2a6cf0', 'marron': 'c07428', 'vert': '2ea043', 'gris': '7c8a9c'}
ROUGE, OR_, CYAN, VERT = 'd42a1c a01410', 'ffdc30 f0a008', '4af0ff 18b4d8', '009e12 007f0e'
BLANC = 'f4f2ee c8c4c4 8c8890'; CHATAIN = 'a8683a 7c4824 4a2810'
bleu, brun, ocre, prune, mousse, gris = '5a6a86 3e4a64 242c40', '7a5a40 5a3e2a 32200f', 'a8844a 80602e 4c3614', '7a4a5e 583244 301824', '6a7448 4a5430 28301a', '74706c 54504e 302e2e'
if __name__ == '__main__':
    for d in (COUPES, BARBES, OBJETS):
        for n, c in d.items():
            for y, r in c.items(): assert len(r) in (17, 19), (n, y, len(r), r)
