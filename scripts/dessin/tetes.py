# Les têtes, de face, à choisir : le même visage et les mêmes yeux que la tête validée, dessous ; une coupe, une barbe, un accessoire, par-dessus.
# Tout se combine et se recolore. python3 scripts/dessin/tetes.py -> art/patrons/tetes-choix.png
# H M D cheveux (clair, moyen, sombre ; la lumière vient d'en haut à droite) ; p s peau ; A a accent ; G g or ; L l cuir ; W x linge ; F fleur ; r cicatrice ; K noir ; . on garde le dessous
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image, ImageDraw, ImageFont
from pieces import hx
import lambda_ as L
from habiller import POIL, PEAU
def T(y, t): return {y+i: r for i, r in enumerate(t.split())}
VISAGE = T(9, '''.....#######.....  ...##spppppp##...  ..#sppppppppPp#..  ..#spppppppppp#..  ..#spppppppppp#..  ..#spppppppppp#..  ..#spppppppppp#..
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
 'couronne': T(13, '..#M.........H#..  .#MM.........HH#.  .#DM.HH...HH.HH#.  .#DM.........HH#.  .#DM.........HM#.  ..#D.ss...ss.M#..'),
 'arriere': T(9, HAUT+'..#DMsssssssHH#..  ..#Ms.......sH#..  ..#M.........H#..  ..#D.MM...HH.H#..  ...D.........M...  .................  .....ss...ss.....'),
 'chignon_v': T(6, '......#####......  .....#DMMHH#.....  .....#DDMMM#.....  .....#######.....  ...##MMMDHHH##...  ..#DMMMMDHHHHH#..  ..#DMMMDsDHHHH#..  ..#DMMsspssHHH#..  ..#DMspppppsHH#..  ..#DD.......HM#..  ...D.........M...  .................  .....ss...ss.....'),
 'frise': T(8, '.....##.##.##....  ....#MM#HH#HH#...  ...#MMHMHHHMHH#..  ..#DMDMMHHMHHH#..  .#DMMMDMHHHHMHH#.  .#DDMsMssHssHHH#.  .#DMDs.....sMHH#.  .#DDs.......sHM#.  ..#D.........M#..  ..#D.........M#..'),
 'couettes': T(9, '......#######......  ....##MHHHHHH##....  .###DMMHHHHHHHH###.  #MMaDMMMHHHHHHHAHH#  #DM#DMMMMHHHHHH#HH#  #DM#DDMMMMHHHHH#HH#  #DD#DDDMMMMMMMM#MH#  .##.Ds..sss..sM.##.  ....D.........D....'),
}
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
 'fleur': T(9, '............F....  ...........FGF...  ............F....'), 'fichu': FICHU, 'diadème': T(11, '.........G.......  .......gGAGG.....  ...ggggggGGGGG...'),
 'peinture': T(18, '....aaa...AAA....  .....a.....A.....'), 'bandage': T(12, '..#xxWWWWWWWWW#..  ..#xxxWWrrWWWW#..  ..#xxxxxxxWWWW#..'), 'ruban': T(8, '.........##.##...  ........#AA#AA#..  ........#aAaAA#..  .........##.##...'),
 'rousseur': T(18, '.....r.r..r.r....'),
}
MAINS = {k: [hx(c) for c in v.split()] for k, v in {'claire': 'ffcaa4 eca680 a86440', 'rose': 'ffb888 e89a6c a86440', 'mate': 'c88858 a06438 6c3e20', 'foncée': '7c4a28 5a3218 3a1e0c'}.items()}
ROUGE, OR_, CYAN, VERT = 'd42a1c a01410', 'ffdc30 f0a008', '4af0ff 18b4d8', '009e12 007f0e'
def corps(habit, petit, peau):
    L.rendu('A'); L.TONS['main'] = MAINS[peau]; L.TONS['habit'] = [hx(c) for c in habit.split()]; return L.perso('2', 'S', corps=dict(jh=5, b=6) if petit else None)
def tete(coupe, poil='brun', peau='claire', barbe=None, objets=(), accent=ROUGE, habit='6a5a4c 4a3c32 2a201a', petit=False):
    """le personnage de face avec sa tête ; la tête se pose sur le corps, plus bas pour un enfant"""
    im = corps(habit, petit, peau); dy = 3 if petit else 0; p = im.load(); a = [hx(c) for c in PEAU[peau].split()]; h = [hx(c) for c in POIL[poil].split()] if ' ' not in poil else [hx(c) for c in poil.split()]
    m = {'#': (0, 0, 0, 255), 'K': hx('1a161e'), 'H': h[0], 'M': h[1], 'D': h[2], 'p': a[0], 's': a[2], 'W': hx('ffffff'), 'x': hx('c8c4bc'), 'B': hx('2a6cf0'), 'A': hx(accent.split()[0]), 'a': hx(accent.split()[1]),
         'G': hx('ffdc30'), 'g': hx('c88410'), 'F': hx('ff7aa8'), 'r': hx('c4583c')}; m['P'] = tuple(min(255, c+(255-c)*6//10) for c in a[0][:3])+(255,) if coupe in ('chauve', 'couronne') else a[0]
    for y in range(21+dy):
        for x in range(32):
            if y < 21+dy and (y < 20+dy or 10 <= x <= 22): p[x, y] = (0, 0, 0, 0)
    for c in (VISAGE, COUPES[coupe], BARBES.get(barbe, {}), *(OBJETS[o] for o in objets)):
        for y, r in c.items():
            for i, k in enumerate(r):
                if k != '.': p[16-len(r)//2+i, y+dy] = m[k]
    return im
BLANC = 'f4f2ee c8c4c4 8c8890'; CHATAIN = 'a8683a 7c4824 4a2810'
bleu, brun, ocre, prune, mousse, gris = '5a6a86 3e4a64 242c40', '7a5a40 5a3e2a 32200f', 'a8844a 80602e 4c3614', '7a4a5e 583244 301824', '6a7448 4a5430 28301a', '74706c 54504e 302e2e'
PLANCHE = [('Hommes', 'H', [('bol', dict(), 'le bol'), ('court', dict(poil='noir', peau='mate', habit=bleu), 'court'), ('meche', dict(poil='blond', habit=mousse), 'mèche'), ('pics', dict(poil='roux', habit=brun), 'en pics'),
    ('milong', dict(poil='noir', habit=prune), 'mi-long'), ('chauve', dict(peau='foncée', poil='noir', habit=ocre), 'chauve'), ('crete', dict(poil='roux', peau='rose', habit=gris), 'crête'), ('chignon_h', dict(poil=CHATAIN, peau='mate', habit=bleu), 'chignon')]),
 ('Femmes', 'F', [('long', dict(poil='roux', habit=mousse), 'long, frange'), ('queue', dict(poil='blond', habit=bleu), 'queue'), ('chignon', dict(poil='brun', habit=prune), 'chignon'), ('tresses', dict(poil='noir', peau='mate', habit=ocre), 'deux tresses'),
    ('carre', dict(poil='noir', habit=gris), 'carré'), ('boucles', dict(poil='brun', peau='foncée', habit=ocre), 'boucles'), ('garconne', dict(poil=CHATAIN, peau='rose', habit=brun), 'garçonne'), ('tresse', dict(poil='blond', habit=prune, accent=CYAN), 'tresse')]),
 ('Vieux', 'V', [('couronne', dict(poil='gris', habit=brun), 'dégarni'), ('milong', dict(poil=BLANC, barbe='longue', habit=bleu), 'grande barbe'), ('chauve', dict(poil='gris', peau='rose', barbe='moustache', habit=mousse), 'moustache'), ('arriere', dict(poil='gris', peau='mate', barbe='courte', habit=gris), 'en arrière'),
    ('chignon_v', dict(poil='gris', habit=prune), 'chignon'), ('chauve', dict(poil=BLANC, objets=['fichu'], accent='7a8ac0 56649a', habit=brun), 'fichu'), ('carre', dict(poil=BLANC, peau='rose', habit=mousse), 'carré'), ('frise', dict(poil=BLANC, peau='foncée', habit=ocre), 'frisé')]),
 ('Jeunes', 'J', [('pics', dict(poil='brun', habit=ocre), 'ébouriffé'), ('epi', dict(poil='roux', objets=['rousseur'], habit=mousse), 'épi, taches'), ('bol', dict(poil='blond', habit=bleu), 'bol'), ('frise', dict(poil='noir', peau='foncée', habit=brun), 'frisé'),
    ('couettes', dict(poil='roux', objets=['rousseur'], accent=VERT, habit=gris), 'couettes'), ('tresses', dict(poil='blond', habit=prune), 'tresses'), ('queue', dict(poil='noir', peau='mate', habit=ocre), 'queue'), ('carre_frange', dict(poil='brun', objets=['ruban'], habit=bleu), 'ruban')]),
 ('Barbes', 'B', [('court', dict(poil='brun', barbe='courte'), 'courte'), ('bol', dict(poil='roux', barbe='pleine', habit=mousse), 'pleine'), ('arriere', dict(poil='roux', barbe='tressee', accent=OR_, habit=brun), 'tressée'), ('meche', dict(poil='noir', peau='mate', barbe='moustache', habit=prune), 'moustache'), ('court', dict(poil='noir', barbe='bouc', habit=gris), 'bouc')]),
 ('Accessoires', 'A', [(c, dict(poil=p, peau=q, objets=[o], habit=h, accent=a), n) for c, p, q, o, h, a, n in (('bol', 'noir', 'mate', 'bandeau', brun, ROUGE, 'bandeau'), ('milong', 'brun', 'claire', 'cache-œil', gris, ROUGE, 'cache-œil'), ('garconne', 'noir', 'foncée', 'boucles d\'oreilles', prune, ROUGE, 'boucles or'),
    ('meche', 'gris', 'claire', 'lunettes', bleu, ROUGE, 'lunettes'), ('court', 'blond', 'rose', 'cicatrice', brun, ROUGE, 'cicatrice'), ('long', 'brun', 'claire', 'fleur', mousse, ROUGE, 'fleur'), ('bol', 'brun', 'rose', 'fichu', ocre, ROUGE, 'fichu'), ('long', 'noir', 'claire', 'diadème', prune, '4a8cff 0046b7', 'diadème'),
    ('crete', 'noir', 'claire', 'peinture', gris, ROUGE, 'peinture'), ('pics', 'brun', 'claire', 'bandage', mousse, ROUGE, 'bandage'), ('queue', 'roux', 'claire', 'ruban', bleu, CYAN, 'ruban'))])]
def planche():
    l = [(n, [(f'{c}{i+1}', *x) for i, x in enumerate(v)], 'J' == c) for n, c, v in PLANCHE]; b, a = l[4], l[5]
    lignes = [*l[:4], ('Barbes', b[1]+a[1][:3], False), ('Accessoires', a[1][3:], False)]
    Z, CW, CH, G, TX = 7, 27, 37, 0, 24; W, H = CW*8*Z, 6*(CH*Z+TX*2); o = Image.new('RGB', (W, H), '#16240f'); g = ImageDraw.Draw(o); f = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n)
    for j, (nom, cases, petit) in enumerate(lignes):
        y0 = j*(CH*Z+TX*2); im = Image.new('RGBA', (CW*8, CH), hx('5a8a3c'))
        for i, (_, coupe, k, _) in enumerate(cases): im.alpha_composite(L.ombre(tete(coupe, petit=petit, **k)).crop((3, 2, 3+CW-1, 39)), (CW*i, 0))
        g.text((10, y0+TX//2), {'Jeunes': 'Jeunes (un corps plus petit)', 'Barbes': 'Barbes et accessoires', 'Accessoires': 'Accessoires, la suite'}.get(nom, nom), font=f(17), fill='#ffffff', anchor='lm')
        o.paste(im.convert('RGB').resize((im.width*Z, im.height*Z), 0), (0, y0+TX))
        for i, (c, _, _, n) in enumerate(cases): g.text(((CW*i+CW//2)*Z, y0+TX+CH*Z+TX//2), f'{c}  {n}', font=f(15), fill='#ffd84a', anchor='mm')
    o.save(os.path.join(L.D, 'tetes-choix.png')); print(o.size)
if __name__ == '__main__':
    for d in (COUPES, BARBES, OBJETS):
        for n, c in d.items():
            for y, r in c.items(): assert len(r) in (17, 19), (n, y, len(r), r)
    planche()
