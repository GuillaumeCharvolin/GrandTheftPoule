# Plusieurs versions des têtes refusées, pour choisir ; la version choisie passe ensuite dans tetes.py et rotations.py, et ce fichier s'en va.
# python3 scripts/dessin/essais_tetes.py -> art/patrons/tetes-au-choix/
import sys; sys.dont_write_bytecode = True
import os
import lambda_ as L, tetes as T, rotations as R
G = T.T; C = T.COUPES; HAUT = T.HAUT
def coupe(nom, face, net=None, couches=None, retouche=None):
    for y, r in face.items(): assert len(r) in (17, 19), (nom, y, len(r), r)
    for v in (retouche or {}).values():
        for y, r in v.items(): assert len(r) == 17, (nom, y, len(r), r)
    C[nom] = face; R.COUPE_NET[nom] = net or (lambda c, y: False); R.COUCHES[nom] = couches or {}; R.RETOUCHE[nom] = retouche or {}
def barbe(nom, face, se, e):
    for g in (face, se, e):
        for y, r in g.items(): assert len(r) == 17, (nom, y, len(r), r)
    T.BARBES[nom] = face; R.JOUES[nom] = {'SE': se, 'E': e}
cote = lambda c, y: c > 13 or y > 17; haut = lambda c, y: y < 10
# --- d'un côté
DIAG = {'SE!': G(13, '............ccc..  .............cc..  .............cc..  .............cc..  ............ccc..  ............ccc..  ............ccc..  ............ccc..  .............c...'),
 'SE*': G(16, '..cccc...........  ..cccc...........  ..cccc...........  ..cccc...........  ..cccc...........  ...ccc...........  ....c............'),
 'E*': G(14, '..ccccccc........  ..ccccccc........  ..ccccccc........  ..ccccccc........  ..ccccccc........  ..ccccccc........  ...cccccc........  .....cccc........  .......c.........'),
 'NE!': G(17, '..ccccccccc......  ..ccccccccc......  ..cccccccc.......  ..cccccc.........  ...ccc...........  ...c.............'),
 'NE*': G(11, '...ccccccccccc...  '*7+'....cccccccccc...  ......cccccccc...  ..........cccc...  ...........ccc...  .............c...'),
 'N': G(17, '..cccccccccccc...  ..ccccccccccc....  ..ccccccccc......  ..ccccccc........  ...cccc..........  ...cc............')}
# les cheveux ramenés par-dessus l'épaule, vus de dos (la queue, puis la natte)
NUQUE = {'NE!': G(18, '...cccccc........  ..cccccc.........  .ccccc...........  .aaa.............  .cc..............'), 'N': G(18, '...ccccccc.......  ..cccccc.........  .ccccc...........  .aaa.............  .cc..............')}
NATTE = {'NE!': G(18, '...cccccc........  ..HHMj...........  .jHHMj...........  .HHMj............  .jHM.............'), 'N': G(18, '...ccccccc.......  ..HHMj...........  .jHHMj...........  .HHMj............  .jHM.............')}
coupe('F1b1', G(9, HAUT+'..#DMMHHHHHHHH#..  ..#DMMHHHMMHHH#..  ..#DMMHMMssHHH#..  ..#DDMMsppppHH#..  ..#D........HHH#.  ...D........HHH#.  ...D........HHH#.  ............MHH#.  ............MHH#.  ...........#MHH#.  ............#M#..  .............#...'), cote, None, DIAG)
coupe('F1b2', G(9, HAUT+'..#DMMHHHHHHHH#..  ..#DMMHHHMMsHH#..  ..#DMMHMMssppH#..  ..#DDMMspppppM#..  ...D.........M...  ...D.........M...  ..............#..  .............#H#.  ............#aAA#  ............#MHH#  ............#MHH#  ............#MH#.  .............##..'), cote,
 {'SE!': [('d', 18, 13, 'cc aa cc cc .c')], 'SE*': [('f', 18, 3, '.cc aaa ccc ccc cc. c..')], 'E*': [('f', 18, 6, '.cc aaa ccc ccc cc. c..')], 'NE*': [('d', 18, 13, 'cc aa cc')]}, {'NE!': NUQUE['NE!'], 'N': NUQUE['N']})
coupe('F1b3', G(9, HAUT+'..#DMMMHHHHHHH#..  ..#DMMsMHHHHHH#..  ..#DMsppMHHHHH#..  ..#DDspppMHHHH#..  .#DDs.....MHHHH#.  .#DM......MHHHH#.  .#DM.......MHHH#.  .#DM.......MHHH#.  .#DM#######MHHH#.  ..#D#.....#MHH#..  ...#.......###...'), None,
 {'SE!': [('l', 13, 10, '.ccc. cccc. cccc. cccc. cccc. .ccc.')], 'SE*': [('l', 13, 3, 'cccc... ccccc.. cccccc. cccccc. cccccc. ccccc..')], 'E*': [('l', 12, 8, 'cccc. ccccc ccccc ccccc cccc. cccc. ccc..')]})
# --- le chignon
VIS = '...##MMHHHHH##...  ..#DMMHHHHHHHH#..  ..#DMMMHHHHHHH#..  ..#DMMMsssHHHH#..  ..#DDMspppsHHM#..  ..#DDspppppsHM#..  ...D.........M...'
coupe('C1', G(4, '......#####......  .....#MHHHH#.....  .....#MMHHH#.....  .....#DMMHH#.....  ......#aAA#......  .....##DMM##.....  '+VIS), haut, R.COUCHES['chignon_h'])
coupe('C2', G(4, '.....#######.....  ....#MHHHHHH#....  ...#MMHHHHHHH#...  ...#DMMHHHHHH#...  ....#DMMMMHH#....  ....#aaaAAAA#....  '+VIS), haut,
 {'SE': [('f', 5, 3, '.cccccc. cccccccc cccccccc .cccccc. .aaaaaa.')], 'E': [('f', 6, 1, '.cccccc. cccccccc cccccccc .cccccc. ..aaaaa.')], 'NE': [('f', 7, 2, '.cccccc. cccccccc cccccccc .cccccc. .aaaaaa.')], 'N': [('f', 7, 4, '.ccccccc. ccccccccc ccccccccc .ccccccc. .aaaaaaa.')]})
coupe('C4', {**C['F1a'], **G(4, '......#####......  .....#MHHHH#.....  .....#MMHHH#.....  .....#DMMHH#.....  ......#aAA#......  .....##DMM##.....')}, haut, R.COUCHES['chignon_h'])
# --- la tresse
coupe('T1', G(9, '.....#######.....  ...##MMMDHHH##...  ..#DMMMMDHHHHH#..  ..#DMMMDsDHHHH#..  ..#DMMDspsDHHH#..  ..#DMDspppsDHH#..  ..#DDspppppsHM#..  ..#D.........M#..  ..#D.........M#..  .............HH#.  .............DH#.  .............HM#.  .............DH#.  .............HM#.  .............AA#.  .............MH#.  ..............#..'), cote,
 {'SE!': [('d', 18, 13, 'HH jH HM jH HM aa HH')], 'SE*': [('f', 17, 3, 'HH jH HM jH HM jH aa HM')], 'E*': [('f', 16, 5, 'HH HM jH HM jH HM jH aa HM')], 'NE!': [('d', 18, 2, 'HH jH HM jH aa HM')], 'NE*': [('d', 18, 13, 'HH jH HM jH aa HM')], 'N': [('d', 18, 1, 'HH jH HM jH HM aa HH')]})
coupe('T2', G(9, '.....#######.....  ...##MMMDHHH##...  ..#DMMMMDHHHHH#..  ..#DMMMDsDHHHH#..  ..#DMMDspsDHHH#..  ..#DMDspppsDHH#..  ..#DDspppppsHM#..  ...DM.......HM...  ...DM.......HM...  ....D.......M....'), None,
 {'SE': [('d', 17, 1, 'HHH jHM HMj jHM HMj aaa .M.')], 'E': [('d', 17, 1, 'HHHM jHHM HMj. jHM. HMj. jHM. aaa. .M..')], 'NE': [('f', 15, 5, 'HHH jHM HHj jHM HHj jHM HHj aaa HHM .M.')], 'N': [('f', 15, 7, 'HHH jHM HHj jHM HHj jHM HHj aaa HHM .M.')]})
coupe('T3', G(9, HAUT+'..#DMMHHHHHHHH#..  ..#DMMHHHMMsHH#..  ..#DMMHMMssppH#..  ..#DDMMspppppM#..  ...D.........M...  ...D.........M...  .............###.  ............#HHH#  ...........#DHHM#  ...........#HHMD#  ...........#DHHM#  ...........#aAAA#  ............#HM#.  .............##..'), cote,
 {'SE!': [('l', 19, 12, '.HH jHH HMj jHH aaa .M.')], 'SE*': [('f', 18, 3, '.HHH jHHM HHMj jHHM aaaa .HM.')], 'E*': [('f', 18, 5, '.HHH jHHM HHMj jHHM aaaa .HM.')], 'NE*': [('d', 18, 13, 'HH jH Hj')]}, {'NE!': NATTE['NE!'], 'N': NATTE['N']})
# --- le côté rasé
plein = '.....ccccccc.....  ...ccccccccccc...  '
coupe('R1', G(9, HAUT+'..#DDDMMHHHHHH#..  ..#hhhsDDMMHHH#..  ..#hhsppppDMHH#..  ..#hhspppppsHH#..  ...h.........H...  ...h.........H...  .............H...'), None, None,
 {'SE!': G(10, plein+'...jjjjcccccccc..  ...rrrrpjjccccc..  ...rrrrpppppccc..  ...rrrppppppppc..  ...rrrppppppppc..  ...rrpppppppp....  ...rppppppppp....  ....ppppppppp....'),
  'E!': G(10, plein+'...jjjjjjjcccc...  ...rrrrrrrjjcc...  ...rrrrrrppppp...  ...rrrrrrppppp...  ...rrrpprppppp...  ...rrrpnpppppp...  ...rrrppppppp....  ....rrppppp......'),
  'NE!': G(10, plein+'...ccccccccjjj...  ...ccccccccrrr...  ...ccccccccrrr...  ...ccccccccrrr...  ...ccccccccrrp...  ...ccccccccrrp...  ...ccccccccrpp...  ....ccccccrpp....'),
  'NE*': G(10, plein+'...ccccccccccc...  '*7+'....ccccccccc....'), 'N': G(10, plein+'...cccccccccjj...  '+'...cccccccccrr...  '*6)})
coupe('R2', G(8, '.....#######.....  ....#MHHHHHH##...  ...#MMHHHHHHHH#..  ..#DMMMHHHHHHH#..  ..#DDDMMMMHHHM#..  ..#hhsssssssDh#..  ..#hspppppppsh#..  ..#h.........h#..  ...h.........h...  ...h.........h...'), None, None,
 {'SE': G(12, '...jjjccccccjc...  ...rrrpppppppr...  ...rrrpppppppp...  ...rrrpppppppp...  ...rrpppppppp....  ...rrpppppppp....  ...rppppppppp....  ....ppppppppp....'),
  'E': G(12, '...jjjjjjccccc...  ...rrrrrrrpppp...  ...rrrrrrppppp...  ...rrrrrrppppp...  ...rrrpprpppp....  ...rrrpnpppp.....  ...rrrpppppp.....  ....rrppppp......'),
  'NE': G(12, '...cjcjcjcjccc...  ...rrrrrrrrrrr...  ...rrrrrrrrrrr...  ...rrrrrrrrrrr...  ...rrrrrrrrrrp...  ...rrrrrrrrrpp...  ...rrrrrrrrrpp...  ....rrrrrrrpp....'),
  'N': G(12, '...cjcjcjcjcjc...  '+'...rrrrrrrrrrr...  '*6)})
D2 = {**DIAG}
coupe('R3', G(9, HAUT+'..#DDMHHHHHHHH#..  ..#hhDMHHMMHHH#..  ..#hhsDMMssHHH#..  ..#hhspppppsHH#..  ..#h........HHH#.  ...h........HHH#.  ...h........HHH#.  ............MHH#.  ............MHH#.  ...........#MHH#.  ............#M#..  .............#...'), cote, None,
 {**DIAG, 'SE!': {**DIAG['SE!'], **G(12, '...jjjjcccccccc..  ...rrrpjjcccccc..  ...rrrpppjj.ccc..  ...rrrpppppp.cc..  ...rrpppp....cc..  ...rrpppp...ccc..  ...rpppppppppcc..')},
  'E!': G(12, '...jjjjjjccccc...  ...rrrrrrjjccc...  ...rrrrrrppjpp...  ...rrrrrrppppp...  ...rrrpprpppp....  ...rrrpnpppp.....  ...rrrpppppp.....  ....rrppppp......'),
  'NE!': {**G(12, '...ccccccccjjj...  '+'...ccccccccrrr...  '*3+'...ccccccccrrp...'), **DIAG['NE!']}, 'N': {**G(12, '...cccccccccjj...  '+'...cccccccccrr...  '*4), **DIAG['N'], 17: '..ccccccccccrr...'}})
# --- les barbes
barbe('P1', G(17, '...D.........M...  ...DMMpppppHHM...  ....DMMMMHHHH....  ....#DMMMHHM#....  .....#######.....'), G(17, '...c.............  ...cccc.....cc...  ....ccccccccc....  .....cccccccc....'), G(16, '.....cc..........  .....cc..........  .....cccc........  .....cccccccc....  ......ccccccc....'))
barbe('P2', G(17, '...D.........M...  ...DMsDMMHHsHM...  ....DMMMMHHHH....  ....#DMMMHHM#....  .....#######.....'), G(17, '...c.............  ...cccncccccnc...  ....ccccccccc....  .....cccccccc....'), G(16, '.....cc..........  .....cc..........  .....cccnncccc...  .....cccccccc....  ......ccccccc....'))
barbe('P3', G(17, '...DM.......HM...  ...DMM.....HHM...  ....DMMMMHHHH....  ....#DMMMHHH#....  .....#DMMMM#.....  ......#####......'), G(16, '...cc............  ...ccc.......c...  ...cccc.....cc...  ....ccccccccc....  .....cccccccc....  .......ccccc.....'), G(16, '.....ccc.........  .....ccc.........  .....ccccc.......  .....cccccccc....  ......ccccccc....  .......ccccc.....'))
barbe('G1', G(19, '.......DMH.......  .......DMH.......  .......###.......'), G(19, '........ccc......  ........ccc......'), G(19, '..........ccc....  ..........ccc....'))
barbe('G2', G(18, '.....DMMMHHH.....  .....DMsssHH.....  ......DMMHH......  ......#####......'), G(18, '.......cccccc....  .......ccnncc....  ........cccc.....'), G(18, '.........ccccc...  .........ccnc....  .........cccc....'))
barbe('G3', G(17, '...D.........M...  ...DM.......HM...  ....DMMMMHHHH....  ......#DMH#......  .......###.......'), G(17, '...c.............  ...cc........c...  ....ccccccccc....  ........ccc......'), G(16, '.....cc..........  .....cc..........  .....ccc.........  ......ccccccc....  .........cccc....'))
barbe('S1', G(16, '...DM.......HM...  ...DM.......HM...  ...DM.......HM...'), G(16, '...cc........c...  ...cc........c...  ...cc........c...'), G(15, '......cc.........  ...ccpcc.........  ...ccpcc.........  ...cppcc.........'))
barbe('S2', G(16, '...DM.......HM...  ...DM.......HM...  ...DMM.....HHM...  ....DM.....HM....'), G(16, '...cc........c...  ...cc........c...  ...cccc.....cc...  ....ccc.....c....'), G(15, '......cc.........  ...ccpcc.........  ...ccpccc........  ...cppcccc.......  ....ppcccc.......'))
barbe('S3', G(16, '...DM.......HM...  ...DM.......HM...  ...DMMMMMHHHHM...  ....DM.....HM....'), G(16, '...cc........c...  ...cc........c...  ...ccccccccccc...  ....ccc.....c....'), G(15, '......cc.........  ...ccpcc.........  ...ccpccc........  ...cppcccccccc...  ....ppccc........'))
t = T
LOTS = [('1-un-cote-et-chignon', [('F1b-1 carré penché', dict(coupe='F1b1', yeux='marron', habit=t.ocre)), ('F1b-2 queue devant', dict(coupe='F1b2', yeux='marron', habit=t.ocre)), ('F1b-3 mèche sur l\'œil', dict(coupe='F1b3', yeux='marron', habit=t.ocre)),
  ('F3-1 petit, ruban', dict(coupe='C1', habit=t.prune)), ('F3-2 gros, ruban', dict(coupe='C2', habit=t.prune)), ('F3-3 cheveux lâchés', dict(coupe='C4', habit=t.prune))]),
 ('2-tresse-et-cote-rase', [('F8-1 fine, de côté', dict(coupe='T1', poil='blond', accent=t.CYAN, habit=t.prune)), ('F8-2 dans le dos', dict(coupe='T2', poil='blond', accent=t.CYAN, habit=t.prune)), ('F8-3 grosse, devant', dict(coupe='T3', poil='blond', accent=t.CYAN, habit=t.prune)),
  ('N7-1 un côté net', dict(coupe='R1', poil='blond', habit=t.prune)), ('N7-2 les 2 côtés', dict(coupe='R2', poil='blond', habit=t.prune)), ('N7-3 rasé, long', dict(coupe='R3', poil='blond', habit=t.prune))]),
 ('3-barbes', [('B2-1 fournie', dict(coupe='court', poil='roux', barbe='P1', habit=t.mousse)), ('B2-2 et moustache', dict(coupe='court', poil='roux', barbe='P2', habit=t.mousse)), ('B2-3 ronde', dict(coupe='court', poil='roux', barbe='P3', habit=t.mousse)),
  ('B5a-1 petit', dict(coupe='court', barbe='G1', habit=t.gris)), ('B5a-2 tour de bouche', dict(coupe='court', barbe='G2', habit=t.gris)), ('B5a-3 collier', dict(coupe='court', barbe='G3', habit=t.gris)),
  ('B6-1 pattes', dict(coupe='arriere', barbe='S1', habit=t.ocre)), ('B6-2 côtelettes', dict(coupe='arriere', barbe='S2', habit=t.ocre)), ('B6-3 avec moustache', dict(coupe='arriere', barbe='S3', habit=t.ocre))])]
if __name__ == '__main__':
    os.makedirs(os.path.join(L.D, 'tetes-au-choix'), exist_ok=True)
    for nom, g in LOTS: R.planche(f'tetes-au-choix/{nom}.png', g, 1, 6)
