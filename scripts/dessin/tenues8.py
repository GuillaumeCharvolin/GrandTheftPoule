"""Les tenues choisies dans les 8 directions, debout ou en marche : python3 tenues8.py -> art/patrons/tenues-1-rotations.png
La face est celle de tenues.py, au pixel près. Le reste : une petite grille du torse par vue (8 rangées, X de -3 à 3, mêmes lettres que tenues.py) ;
SE se déduit de la face, NE du dos ; les bras et les jambes suivent une règle par métier. La lumière est celle du corps.
Les vues en reflet (NO, O, SO) sont écrites dans le même sens que NE, E, SE ; une clé à leur nom remplace ce qui n'est que d'un côté du corps."""
import sys; sys.dont_write_bytecode = True
import json, os
from PIL import Image, ImageDraw, ImageFont
import lambda_ as L, rotations as R, ile_tetes as I, tenues as T
from tetes import MAINS
from habiller import ROYAUME, ACCENT
hx = R.hx; N = (0, 0, 0, 255)
CHOIX = {'fermier': 2, 'journalier': 2, 'berger': 0, 'meunier': 0, 'mineur': 1, 'carrier': 1, 'bûcheron': 0, 'pêcheur': 0, 'marchand': 1, 'outilleur': 0, 'armurier': 0, 'tisserand': 0, 'tavernier': 5, 'herboriste': 15,
         'garde': 0, 'roi': 1, 'intendant': 1, 'capitaine': 1, 'chevalier': 2, 'bandit': 2, 'chef de bande': 1}      # ses choix de face
# plus : des pixels posés par-dessus, {vue: (X, Y, lettres)} ; Y compte depuis le haut du torse, . laisse passer
PAN = {'SE': [(1, 7, 'h'), (1, 8, 'hh'), (1, 9, 'qh')], 'SO': [(-2, 7, 'hh'), (-2, 8, 'hh'), (-2, 9, 'qh')], 'O': [(1, 7, 'hh#'), (0, 8, 'hh#'), (0, 9, 'qh#')], 'NO': [(2, 7, 'h#'), (1, 8, 'hh#'), (1, 9, 'qh#')]}      # le pan de la ceinture, sur la hanche gauche
VARIANTES = {
 'fermier': [
  ('a', 'bretelles\ncroisées', dict(N='hhlllhh llhlhll lllhlll llhlhll hYhhhYh hhhhhhh hqqhqqh hhhhhhh', E='hlllllh llllllh lllllhY lllllhh hhhhhhh hhhhhhh hhhhhhh hhhhhhh')),
  ('b', 'bretelles\ndroites, pièce', dict(N='hhlllhh hhlllhh hhlllhh hhlllhh hYhhhYh hhhjxhh hhhxjhh hhhhhhh', E='hlllllh hlllllh hllllhY hlllhhh hhhhYhh hhhhhhh hhhhhhh hhhhhhh')),
  ('c', 'dos plein', dict(N='hhlllhh hYhhhYh hhhhhhh hhhhhhh qqqqqqq hhhhhhh hhqqqhh hhhhhhh', E='hlllllh hhhhhhh hhhhhhY hhhhhhh qqqqhhh hhhhhhh hhhhhhh hhhhhhh'))],
 'journalier': [
  ('a', 'chemise\nlongue derrière', dict(N='lllllll luuuuul lllllll lllulll lllulll hhhhHhh qhhhhhq lllulll', E='lllllll ullllll lllllll lllllll lllllll hhhhhhh qhhhhhh lllllll', plus={**PAN, 'N': [(-2, 8, 'lllll'), (-1, 9, 'uuu')], 'NE': [(-1, 8, 'lll'), (0, 9, 'u')], 'NO': PAN['NO']+[(-1, 8, 'll')]})),
  ('b', 'pièce de jute\ndans le dos', dict(N='lllllll lllllll lljjxll lljxjll lllllll hhhhHhh qhhhhhq llululu', E='lllllll lllllll lllllll jllllll lllllll hhhhhhh qhhhhhh lulllll', plus=PAN)),
  ('c', 'nœud dans\nle dos', dict(N='lllllll luuuuul lllllll lllllll llhlhll hhqHqhh qhhqhhq llhlhll', E='lllllll ullllll lllllll lllllll lllllll hhhhhhh qhhhhhh lllllll',
     plus={**PAN, 'N': [(-1, 8, 'h.h'), (-2, 9, 'hq.qh')], 'NE': [(-2, 8, 'h.h'), (-3, 9, 'hq.q')], 'NO': PAN['NO']+[(-2, 8, 'h.'), (-3, 9, 'hq')], 'E': [(-5, 4, '#h'), (-6, 5, '#hh'), (-5, 6, '#h'), (-6, 7, '#hh'), (-6, 8, '#hq#'), (-5, 9, '##'), (-5, 3, '#')],
      'O': PAN['O']+[(-5, 4, '#h'), (-6, 5, '#hh'), (-5, 6, '#h'), (-6, 7, '#hh'), (-6, 8, '#hq#'), (-5, 9, '##'), (-5, 3, '#')]}))],
 'berger': [
  ('a', 'tout en laine', dict(N='wwWwWww wvwwvww wwwWwwv wvwwvww wWwvwWw vwwwwvw wvwWwww vwvwvwv', E='wwwwwww vwwwwww wwwwwwv vwwwwwW wwvwwvw Wwwwwww vwwwvwW wvwvwvw')),
  ('b', 'dos de cuir,\nbords de laine', dict(N='wwWwWww cccwccc cccdccc cccdccc cccdccc cccdccc wWwwwWw vwvwvwv', E='wwwwwww ccccccw ccccccv ccccccw ccccccW ccccccw wWwwWww vwvwvwv')),
  ('c', 'losange\ndu royaume', dict(N='wwWwWww wvwhwvw wwhhhww wwhYhww vwhhhwv wwwhwWw wvwwwvw vwvwvwv', E='wwwwwww vwwwwww hwwwwwv hwwwwwW wwvwwvw Wwwwwww vwwwhvW wvwvhvw'))],
 'meunier': [
  ('a', 'boutons\ndans le dos', dict(N='hhhhhhh fffhfff fffzfff fffhfff fffzfff hhhhHhh fffzfff fffHfff', E='hhhhhhh fffffff fffffff fffffff fffffff hhhhhhh fffffff fffffff')),
  ('b', 'ceinture nouée\ndans le dos', dict(N='hhhhhhh fffffff fffffff fffffff ffhfhff hhqHqhh ffhqhff ffhfhff', E='hhhhhhh fffffff fffffff fffffff fffffff hhhhhhh fffffff fffffff',
     plus={'N': [(-1, 8, 'h.h'), (-2, 9, 'hq.qh')], 'NE': [(-2, 8, 'h.h'), (-3, 9, 'hq.q')], 'E': [(-5, 3, '#'), (-5, 4, '#h'), (-6, 5, '#hh'), (-5, 6, '#h'), (-6, 7, '#hh'), (-6, 8, '#hq#'), (-5, 9, '##')]})),
  ('c', 'grand col', dict(N='hhhhhhh hhhhhhh hhhhhhh qqhhhqq fffqfff hhhhHhh fffffff fffffff', E='hhhhhhh hhhhhhh hhfffff qffffff fffffff hhhhhhh fffffff fffffff'))],
}
# la ceinture du journalier, à retravailler (26/12) : la chemise longue derrière (J3a), quatre ceintures ; 'S' : le torse de face redessiné
HAUT = 'lllllll luuuuul lllllll lllulll '; FLANC = 'lllllll ullllll lllllll lllllll '; FACE = 'llmmmll lllmlll lllumll lllulll '
QUEUE = {'N': [(-2, 8, 'lllll'), (-1, 9, 'uuu')], 'NE': [(-1, 8, 'lll'), (0, 9, 'u')]}
VARIANTES['journalier'] += [
  ('1', 'même face,\npan plus fin', dict(N=HAUT+'lllulll hhhhHhh qqqqqqq lllulll', E=FLANC+'lllllll hhhhhhh qqqqqqq lllllll',
     plus={**QUEUE, 'SE': [(1, 7, 'h#'), (2, 8, 'h'), (2, 9, 'q')], 'SO': [(-2, 7, 'hq'), (-2, 8, 'hq'), (-2, 9, 'h')], 'O': [(1, 7, 'h'), (1, 8, 'h#'), (1, 9, 'q#')], 'NO': QUEUE['NE']+[(2, 7, 'h#'), (2, 8, 'h#'), (2, 9, 'q#')]})),
  ('2', 'nouée devant,\nsans pan', dict(S=FACE+'lllulll hhhHhhh qqhhhqq lluhqll', SE=FACE+'llllull hhhhHhh qqqhhhq llluhql', N=HAUT+'lllulll hhhhhhh qqqqqqq lllulll', E=FLANC+'lllllll hhhhhhh qqqqqhh llllllh', plus=QUEUE)),
  ('3', 'large, rayée de\nla 2e couleur', dict(S=FACE+'hhhhhhh aaaaaaa hhhhhhh lllulll', SE=FACE+'hhhhhhh aaaaaaa hhhhhhh llllull', N=HAUT+'hhhhhhh aaaaaaa hhhhhhh lllulll', E=FLANC+'hhhhhhh aaaaaaa hhhhhhh lllllll', plus=QUEUE)),
  ('4', 'drapée\nsur la hanche', dict(S=FACE+'lllulll hhhhHhh qhhhhhh llqhhhh', SE=FACE+'llllull hhhhhhh qhhhhhh lllqhhh', SO=FACE+'llllull hhhhhhh hhhhhhq hhhhqll', N=HAUT+'lllulll hhhhhhh hhhhhhq hhhqlll', NO=HAUT+'lllulll hhhhhhh qhhhhhh llqhhhh', NE=HAUT+'lllulll hhhhhhh hhhhhhq hqlulll', E=FLANC+'lllllll hhhhhhh qqqqqqq lllllll', O=FLANC+'lllllll hhhhhhh hhhhhhh hhhhhhh',
     plus={'S': [(1, 8, 'qhh'), (2, 9, 'qh'), (3, 10, 'q')], 'SE': [(2, 7, 'h'), (1, 8, 'hh'), (2, 9, 'q')], 'SO': [(-3, 8, 'hhhq'), (-3, 9, 'hhq'), (-2, 10, 'q')], 'O': [(-1, 8, 'hhh'), (-1, 9, 'hhq'), (0, 10, 'q')], 'N': [(-3, 8, 'hhqlll'), (-3, 9, 'hq'), (-3, 10, 'q'), (-1, 9, 'uu')], 'NE': QUEUE['NE'], 'NO': [(-1, 8, 'lqhh'), (1, 9, 'qh'), (2, 10, 'q')]}))]
# lot 2 (26/12)
def carreaux(*l): return ' '.join(''.join(c if c != '.' else 'hq'[(x+y) % 2] for x, c in enumerate(r)) for y, r in enumerate(l))
NOEUD = {'N': [(-1, 8, 'h.h'), (-2, 9, 'hq.qh')], 'NE': [(-2, 8, 'h.h'), (-3, 9, 'hq.q')], 'E': [(-5, 3, '#'), (-5, 4, '#h'), (-6, 5, '#hh'), (-5, 6, '#h'), (-6, 7, '#hh'), (-6, 8, '#hq#'), (-5, 9, '##')]}
VARIANTES.update({
 'mineur': [
  ('a', 'coutures', dict(N='hhhhhhh qqqqqqq hhhqhhh hhhqhhh hhhqhhh ccccccc hhhqhhh hhhqhhh', E='hhhhhhl qhhhhhh hhhhhhh hhhhhhh hhhhhhh ccccccc hhhhhhh hhhhhhh')),
  ('b', 'épaules\nde cuir', dict(N='ccccccc ccccccc dcccccd hdcccdh hhdddhh ccccccc hhhhhhh hhhhhhh', E='cccchhl cccchhh dccdhhh hddhhhh hhhhhhh ccccccc hhhhhhh hhhhhhh')),
  ('c', 'bande vive\net poches', dict(N='hhhhhhh hhhhhhh aaaaaaa hhhhhhh hhhhhhh ccccccc hqqhqqh hqqhqqh', E='hhhhhhl hhhhhhh aahhhhh hhhhhhh hhhhhhh ccccccc hqqhhhh hqqhhhh'))],
 'carrier': [
  ('a', 'pli croisé', dict(N='lllllll llllull lllulll llulllu lullllu hhhhhhh aaaaaaa hhhhhhh', E='lllllll lllllll ullllll ullllll lllllll hhhhhhh aaaaaaa hhhhhhh')),
  ('b', 'ceinture nouée\ndans le dos', dict(N='lllllll luuuuul lllllll lllllll llalall hhaoahh aaaaaaa hhahahh', E='lllllll ullllll lllllll lllllll lllllll hhhhhhh aaaaaaa hhhhhhh', plus={v: [(x, y, s.replace('h', 'a').replace('q', 'o')) for x, y, s in l] for v, l in NOEUD.items()})),
  ('c', 'dos de jute\ncousu', dict(N='lllllll ljjjjjl ljjxjjl ljjxjjl ljjxjjl hhhhhhh aaaaaaa hhhhhhh', E='lllllll jllllll jllllll jllllll jllllll hhhhhhh aaaaaaa hhhhhhh'))],
 'bûcheron': [
  ('a', 'bretelles\ncroisées', dict(N=carreaux('.c...c.', '..c.c..', '...c...', '..c.c..', '.c...c.')+' ccccccc bbbbbbb bbbbbbb', E=carreaux('c.....c', '......c', '......c', '......c', 'c.....c')+' ccccccc bbbbbbb bbbbbbb')),
  ('b', 'bretelles en Y', dict(N=carreaux('.c...c.', '..c.c..', '...c...', '...c...', '...c...')+' cccYccc bbbbbbb bbbbbbb', E=carreaux('c.....c', '......c', '......c', '......c', '......c')+' ccccccc bbbbbbb bbbbbbb')),
  ('c', 'bretelles\ndroites', dict(N=carreaux('.c...c.', '.c...c.', '.ccdcc.', '.c...c.', '.c...c.')+' ccccccc bbbbbbb bjjbbbb', E=carreaux('c.....c', 'c.....c', 'c.....c', 'c.....c', 'c.....c')+' ccccccc bbbbbbb bbbbbbb'))],
 'pêcheur': [
  ('a', 'rayures\ntout autour', dict(N='lllllll hhhhhhh lllllll hhhhhhh lllllll hhhhhhh lllllll nnnnnnn', E='lllllll hhhhhhh lllllll hhhhhhh lllllll hhhhhhh lllllll nnnnnnn')),
  ('b', 'grand col', dict(N='hhhhhhh hhhhhhh hhhhhhh aaaaaaa lllllll hhhhhhh lllllll nnnnnnn', E='hhlllll hhhhhhh hhlllll aahhhhh lllllll hhhhhhh lllllll nnnnnnn')),
  ('c', 'pièce de jute', dict(N='lllllll hhhhhhh lllllll hhhjjxh llljxjl hhhjjjh lllllll nnnnnnn', E='lllllll hhhhhhh lllllll hhhhhhh lllllll hhhhhhh lllllll nnnnnnn'))],
})
# lot 3 (26/12). JUPES : jusqu'où descend le vêtement sur les jambes (dernière rangée, comptée du haut du torse) ; de face et de biais : la grille ; 'jupe' : de dos et de profil
JUPES = {'roi': 8, 'tavernier': 9, 'outilleur': 9, 'armurier': 10}
DISSYM = {'tisserand'}                                    # deux moitiés différentes : elles restent du même côté du personnage quand il se tourne
def lien(c): return {v: [(x, y, s.replace('h', c).replace('q', T.FONCE[c])) for x, y, s in l] for v, l in NOEUD.items()}
OUT = 'hhhhhcc hhhhhcc hhhhccc hhhhccc hhhhccc ccccccc hhhcccc hhhcccc'; ARM = 'hhhhhnn hhhhhnn hhhhnnn hhhhnnn hhhhnnn ggggggg hhhnnnn hhhnnnn'
TAV = 'fhhhhhf hhhhhhY hhhhhhh hhhhhhY hhhhhhh hhhhhhY '; TIS = dict(E='hhhhhhh hhhhhhh hhhhhhh ttttttt ttttttt ccccccc aaaaaaa aaaaaaa', O='aaaaaaa aaaaaaa aaaaaaa hhhhhhh hhhhhhh ccccccc hhhhhhh hhhhhhh')
VARIANTES.update({
 'roi': [
  ('a', 'grand col\nde fourrure', dict(N='fffffff fffffff hfffffh hhhhhhh hhhqhhh hhhqhhh hhhqhhh hhhqhhh', E='fffffff hhhhhfy hhhhhfY hhhhhfy hhhhhfy hhhhhfY hhhhhfy hhhhhfy', jupe=dict(N='fffffff', E='hhhhfff'))),
  ('b', 'couronne\nbrodée d\'or', dict(N='fffffff hhhhhhh hyhyhyh hyyyyyh hyyyyyh hhhhhhh hhhqhhh hhhqhhh', E='fffffff hhhhhfy hhhhhfY hhhhhfy hhhhhfy hhhhhfY hhhhhfy hhhhhfy', jupe=dict(N='fffffff', E='hhhhfff'))),
  ('c', 'galons d\'or', dict(N='fffffff hyhhhyh hyhhhyh hyhhhyh hyhhhyh hyhhhyh hyhhhyh hyhhhyh', E='fffffff hhhhhfy hhhhhfY hhhhhfy hhhhhfy hhhhhfY hhhhhfy hhhhhfy', jupe=dict(N='fffffff', E='hhhhfff')))],
 'intendant': [
  ('a', 'couture simple', dict(N='fffffff hhhhhhh hhhqhhh hhhqhhh hhhqhhh hhhqhhh hhhqhhh qhhqhhq', E='hhhhhff hhhhhhf hhhhhhy hhhhhhh hhhhhhY hhhhhhY hhhhhhY qhhhhhq')),
  ('b', 'broderie\nen or', dict(N='fffffff hyhhhyh hhyhyhh hhhyhhh hhhhhhh yyyyyyy hhhhhhh qhhqhhq', E='hhhhhff hhhhhhf hhhhhhy hhhhhhh hhhhhhY hhhhhhY hhhhhhY qhhhhhq')),
  ('c', 'dos de\nsoie foncée', dict(N='fffffff hqqqqqh hqqqqqh hqqqqqh hqqqqqh hhhyhhh hqqqqqh hqqqqqh', E='hhhhhff hhhhhhf hhhhhhy hhhhhhh hhhhhhY hhhhhhY hhhhhhY qhhhhhq'))],
 'garde': [('c', 'jupe de mailles', {'N': 'GgGgGgG ghhhhhg hhhhhhh hhhhhhh hhhhhhh ddddddd GgGgGgG gGgGgGg', 'E': 'GgGgGgG hhhhhhh hhhhhhh hhhhhhh hhhhhhh ddddddY GgGgGgG gGgGgGg'})],
 'capitaine': [
  ('a', 'grand col\nde couleur', dict(N='aaaaaaa hhhhhhh chhhhhc cccdccc cccdccc ddddddd cccdccc cccdccc', E='aaaaaah cccccch cccccch cccccch ccccccY ddddddY cccccch cccccch')),
  ('b', 'large bande\nde couleur', dict(N='aaaaaaa cchhhcc cchhhcc cchhhcc cchhhcc ddddddd cchhhcc cchhhcc', E='aaaaaah cccccch cccccch cccccch ccccccY ddddddY cccccch cccccch')),
  ('c', 'losange', dict(N='aaaaaaa ccccccc ccchccc cchahcc ccchccc ddddddd cccdccc cccdccc', E='aaaaaah cccccch cccccch cccccch ccccccY ddddddY cccccch cccccch'))],
 'chevalier': [
  ('a', 'la croix\naussi', dict(N='fffhfff fffhfff hhhhhhh fffhfff fffhfff ccccccc fffhfff fffhfff', E='fffffff fffffff hhhhhhh fffffff fffffff ccccccY fffffff fffffff')),
  ('b', 'petit blason', dict(N='hhhhhhh fffffff ffhhhff ffhahff fffhfff ccccccc fffffff fffffff', E='fffffff fffffff hhhhhhh fffffff fffffff ccccccY fffffff fffffff')),
  ('c', 'dos blanc,\nbords de couleur', dict(N='hhhhhhh fffffff fffzfff fffzfff fffzfff ccccccc fffffff hhhhhhh', E='fffffff fffffff hhhhhhh fffffff fffffff ccccccY fffffff fffffff'))],
 'bandit': [
  ('a', 'peau entière', dict(N='pPpPpPp PpPppPp pPppPpp pppPppp npppppn ccpppcc nnpppnn nnnpnnn', E='pPpPpPp PpPpppP pppnpnn ppnnnnn ppnnnnn pcccccc pnnnnnn nnnnnnn')),
  ('b', 'col de\nfourrure', dict(N='pPpPpPp PpppPpP npnpnpn nnnnnnn nnnnnnn cccgccc nnnnnnn nnnnnnn', E='pPpPpPp PpPpppP npnpnpn nnnnnnn nnnnnnn ccccccg nnnnnnn nnnnnnn')),
  ('c', 'deux pans', dict(N='pPpPpPp PpppppP ppnnnpp pPnnnPp npnnnpn ccccccc nnnnnnn nnnnnnn', E='pPpPpPp PpPpppP pppnpnn pPnnnnn pnnnnnn ccccccg nnnnnnn nnnnnnn'))],
 'chef de bande': [
  ('a', 'peau entière', dict(N='EeEeEeE eEeeeEe EeeEeeE eeeeeee ieeeeei cceeecc hheeehh iiheiii', E='eEeEeey EeEeEye eeeeYei eeeieie ehhhhhh ecccccY ehhhhhh iieieie')),
  ('b', 'le collier\nfait le tour', dict(N='yyyyyyy eEeEeEe ieieiei eieieie hhhhhhh ccccccc hhhhhhh ieieiei', E='yyyyyyy EeEeEye ieieYei eieieie hhhhhhh ccccccY hhhhhhh ieieiei')),
  ('c', 'raie sombre\nau milieu', dict(N='EeEiEeE eEeieEe EeeieeE eeeieee hhhihhh ccccccc hhhhhhh ieieiei', E='iEeEeey ieEeEye ieeeYei ieeieie ihhhhhh ccccccY hhhhhhh ieieiei'))],
 'herboriste': [
  ('a', 'capuche en\npointe', dict(N='hhhhhhh hhqqqhh fhhqhhf ffhhhff fffhfff jjjjjjj fffffff éfÉféfÉ', E='hhhhhhq hhhhffh hhfffff ffffffh fffffff jjjjjjj fffffff féfÉféf', plus={'E': [(-5, 0, '#h'), (-5, 1, '#h')]})),
  ('b', 'large capuche\nronde', dict(N='hhhhhhh hqqqqqh hhqqqhh hhhhhhh fqqqqqf jjjjjjj fffffff éfÉféfÉ', E='hhhhhhq hhhhffh qhfffff hfffffh qffffff jjjjjjj fffffff féfÉféf', plus={'E': [(-5, 0, '#h'), (-6, 1, '#hh'), (-5, 2, '#q')]})),
  ('c', 'capuche et\npan qui tombe', dict(N='hhhhhhh hhqqqhh fhhqhhf ffhhhff ffhhhff jjhhhjj ffhhhff éfahafé', E='hhhhhhq hhhhffh hhfffff hfffffh hffffff hjjjjjj hffffff aéfÉféf', plus={'E': [(-5, 0, '#h'), (-5, 1, '#h')]}))],
 'tavernier': [
  ('a', 'tablier tout\nautour', dict(N='fffffff hhhhhhh hhhqhhh hhhqhhh hhhqhhh hhyqyhh wwwwwww wwvwvww', E=TAV+'wwwwwww wwwwwww', jupe=dict(N='wwwwwww vvvvvvv', E='wwwwwww vvvvvvv'))),
  ('b', 'tablier noué\ndans le dos', dict(N='fffffff hhhhhhh hhhqhhh hhhqhhh hhwhwhh wwwvwww hhwhwhh hwhhhwh', E=TAV+'hhhwwww hhhwwww', plus=lien('w'), jupe=dict(N='nnn#nnn nnn#nnn', E='nnnwwww nnnvvvv'))),
  ('c', 'pans de veste', dict(N='fffffff hhhhhhh hyhhhyh hhhhhhh hyhhhyh aaaaaaa hhhqhhh hhhqhhh', E=TAV+'hhhwwww hhhwwww', jupe=dict(N='hhh#hhh qqq#qqq', E='hhhwwww qqqvvvv')))],
 'marchand': [
  ('a', 'couture simple', dict(N='fffffff hhhhhhh hhhqhhh hhhqhhh hhhqhhh ccccccc hahahah hahahah', E='ffffffh hhhhhhf hhhhhhY hhhhhhh hhhhhhY ccccccc hahahah hahahah')),
  ('b', 'rayures dans\nle dos', dict(N='fffffff hahahah hahahah hahahah hahahah ccccccc hahahah hahahah', E='ffffffh hhhhhhf ahhhhhY hhhhhhh ahhhhhY ccccccc hahahah hahahah')),
  ('c', 'grand col blanc,\nlaçage doré', dict(N='fffffff zfffffz hhyhyhh hhhyhhh hhyhyhh ccccccc hahahah hahahah', E='ffffffh ffhhhhf hhhhhhY hhhhhhh hhhhhhY ccccccc hahahah hahahah'))],
 'outilleur': [
  ('a', 'sangles\ncroisées', dict(N='hchhhch hhchchh hhhchhh hhchchh hchhhch cccdccc hhhhhhh hhhhhhh', E=OUT, jupe=dict(N='hhhhhhh qqqqqqq', E='hhhcccc qqqcccc'))),
  ('b', 'noué dans\nle dos', dict(N='hccccch hhhhhhh hhhhhhh hhhhhhh hhchchh cccdccc hhchchh hchhhch', E=OUT, plus=lien('c'), jupe=dict(N='hhhhhhh qqqqqqq', E='hhhcccc qqqcccc'))),
  ('c', 'cuir tout\nautour', dict(N='hchhhch hchhhch ccccccc cccdccc cccdccc ddddddd ccccccc cdddccc', E='chhhhcc chhhhcc ccccccc ccccccc ccccccc ddddddd ccccccc ccccccc', jupe=dict(N='cdddccc ccccccc', E='ccccccc ccccccc')))],
 'armurier': [
  ('a', 'sangles noires\ncroisées', dict(N='hnhhhnh hhnhnhh hhhnhhh hhnhnhh hnhhhnh ggggggg hhhhhhh hhhhhhh', E=ARM, jupe=dict(N='hhhhhhh hhhhhhh qqqqqqq', E='hhhnnnn hhhnnnn qqqnnnn'))),
  ('b', 'sangles droites\nà boucles', dict(N='hnhhhnh hnhhhnh hgnnngh hnhhhnh hnhhhnh ggggggg hhhqhhh hhhqhhh', E=ARM, jupe=dict(N='hhhqhhh hhhqhhh qqqqqqq', E='hhhnnnn hhhnnnn qqqnnnn'))),
  ('c', 'tablier noir\ntout autour', dict(N='hnhhhnh hnhhhnh nnnnnnn nnnnnnn nnnnnnn gggYggg nnnnnnn nnnnnnn', E='nhhhhnn nhhhhnn nnnnnnn nnnnnnn nnnnnnn ggggggg nnnnnnn nnnnnnn', jupe=dict(N='nnnnnnn nnnnnnn nnnnnnn', E='nnnnnnn nnnnnnn nnnnnnn')))],
 'tisserand': [
  ('a', 'mêmes morceaux', dict(N='aaahhhh aaahhhh aaahhhh hhhhttt hhhhttt ccccccc hhhhaaa hhhhaaa', **TIS)),
  ('b', 'larges bandes', dict(N='hhhhhhh hhhhhhh ttttttt aaaaaaa aaaaaaa ccccccc hhhhhhh hhhhhhh', E='hhhhhhh hhhhhhh ttthhhh aaatttt aaatttt ccccccc hhhaaaa hhhaaaa', O='hhhhaaa hhhhaaa tttaaaa aaahhhh aaahhhh ccccccc hhhhhhh hhhhhhh')),
  ('c', 'carré tissé', dict(N='hhhhhhh haaaaah haYaYah haaaaah hhhhhhh ccccccc hhhhhhh hhhhhhh', E='hhhhhhh hhhhhhh hhhhhhh hhhtttt hhhtttt ccccccc hhhaaaa hhhaaaa', O='hhhhaaa hhhhaaa hhhhaaa hhhhhhh hhhhhhh ccccccc hhhhhhh hhhhhhh'))],
})
RETENUES = {'fermier': 2, 'berger': 0, 'meunier': 0, 'journalier': 6, 'mineur': 0, 'carrier': 0, 'bûcheron': 2, 'pêcheur': 0,
            'tavernier': 0, 'marchand': 1, 'outilleur': 0, 'armurier': 1, 'tisserand': 0, 'herboriste': 1,
            'garde': 0, 'roi': 2, 'intendant': 1, 'capitaine': 2, 'chevalier': 0, 'bandit': 1, 'chef de bande': 1}       # ses choix de dos (26/12)
def droite(v, m): return 0 if v == 'S' else 1 if v == 'N' or not m else 0      # quelle jambe est la droite du personnage
def gauche(v, m, cote): return {'S': cote == 1, 'N': cote == 0, 'SE': (cote == 1) != m, 'E': m, 'NE': (cote == 0) != m}[v]      # est-ce son bras gauche ?
MEMBRES = {'garde': ('MMMMc', 'MMMMc', 'nnnkkkk')}       # un métier dont les membres se lisent de haut en bas : (bras droit, bras gauche, jambe)
def membre(metier, z, v, m, rang=0):
    """les bras et les jambes, dans les vues autres que la face"""
    (nom, cote), X, Y, n, k = z; b = n-1-Y; vu = v not in ('N', 'NE')
    if nom == 'main': return 'm'
    if metier in MEMBRES:
        r = MEMBRES[metier]; l = r[2] if nom == 'jambe' else r[gauche(v, m, cote)]; c = l[max(0, len(l)-1-b)]; return 'Gg'[(rang+Y) % 2] if c == 'M' else c      # M : des mailles
    if nom == 'bras':
        if metier == 'berger': return ('wvw'[(X+Y) % 3] if Y < 3 else 'h')
        if metier == 'meunier': return 'h' if b == 0 else 'f'
        if metier == 'mineur': return 'c' if b == 0 else 'h'
        if metier in ('roi', 'intendant', 'capitaine', 'chevalier'): return {'roi': 'fh', 'intendant': 'yf', 'capitaine': 'ac', 'chevalier': 'ch'}[metier][b > 0]
        if metier == 'bandit': return 'c' if b == 0 else 'n' if b == 1 else 'pP'[(rang+Y) % 2] if Y < 2 else 'p'
        if metier == 'chef de bande': return 'c' if b == 0 else ('eE' if Y < 2 else 'ei')[(rang+Y) % 2]
        if metier == 'herboriste': return 'j' if b == 0 else 'h' if Y == 0 or Y == 1 and rang else 'f'
        if metier == 'tavernier': return 'a' if b == 0 else 'h'
        if metier == 'marchand': return 'f' if b == 0 else 'h' if b == 1 else 'ah'[(rang+(Y == 0)) % 2]
        if metier == 'armurier': return 'c' if b == 0 else 'm'
        if metier == 'tisserand': return 'l' if b < 2 else 'a' if gauche(v, m, cote) else 'h'
        if metier == 'carrier': return 'u' if b == 0 else 'l' if b == 1 else 'm'
        if metier == 'bûcheron': return 'hq'[(rang+Y) % 2]
        if metier == 'pêcheur': return 'm' if b == 0 else 'lh'[Y % 2]
        return 'm' if b == 0 else 'u' if b == 1 else 'l'
    if metier in ('roi', 'intendant', 'capitaine', 'chevalier', 'chef de bande'): return 'k' if b < 4 else 'b' if metier == 'chef de bande' else 'n'
    if metier == 'bandit': return 'k' if b < 2 else 'px'[(rang+b) % 2] if b < 4 else 'b'
    if metier == 'herboriste': return 'k' if b < 2 else 'c' if b == 2 else 'q'
    if metier in ('marchand', 'tavernier'): return 'k' if b < 2 else 'n'
    if metier == 'outilleur': return 'k' if b < 2 else 'b'
    if metier == 'armurier': return 'g' if b == 0 and rang == 2*cote else 'k' if b < 2 else 'b'
    if metier == 'tisserand': return 'k' if b < 2 else ('a' if cote == droite(v, m) else 't') if Y == 0 else 'b'
    if metier == 'mineur': return 'k' if b < 2 else 'c' if b < 4 else 'h'
    if metier == 'carrier': return 'k' if b == 0 or b == 1 and rang == 1 else 'u' if b == 1 else 'l' if b == 2 else 'j'
    if metier == 'bûcheron': return 'k' if b < 3 else 'b'
    if metier == 'pêcheur': return 'm' if b < 3 else 'g' if b == 3 else 'n'
    if metier == 'fermier': return 'k' if b < 2 else 'q' if b == 2 else 'j' if b == 3 and vu and cote == droite(v, m) and X < (2 if v == 'E' else 0) else 'h'
    if metier == 'journalier': return 'k' if b < 2 else 'm' if b == 2 else 'j' if b == 3 else 'b'
    if metier == 'berger': return 'k' if b < 2 else 'c' if b < 4 else 'b'
    return ('f' if rang == 1+cote else 'k') if b == 1 else 'k' if b == 0 else 'f' if b == 2 and rang == 2*cote else 'b'
FACES = {}
def face(metier):
    """la grille validée, rangée par pièce du corps ; et ce qui déborde du corps"""
    if metier not in FACES:
        L.rendu('A'); L.perso('2', 'S', nu=True); q = L.DERNIER['q']; g = {(6+i, 20+y): c for y, r in enumerate(T.TENUES[metier][CHOIX[metier]][2].split()) for i, c in enumerate(r)}
        import equipement as Q
        FACES[metier] = {Q.cle(z): g[p] for p, z in q.items()}, {(x, y-L.DERNIER['yt']): c for (x, y), c in g.items() if (x, y) not in q}, Q.cle
    return FACES[metier]
def habille(metier, variante, royaume, dir, pas=0, marche=None, tete=None, sur=None):      # sur : ce qu'on pose sur la tenue avant la tête (protections.py)
    tete = tete or {'coupe': 'H1'}; L.rendu('A'); im = L.perso('2', dir, pas, marche, nu=True); p = im.load(); D = L.DERNIER; q, v, m, yt, place = dict(D['q']), D['v'], D['m'], D['yt'], D['tete']; t, extra, cle = face(metier)
    L.rendu('A'); V = VARIANTES[metier][variante][2]
    G = {k: [hx(c) for c in s.split()] for k, s in {**T.M, 'h': ROYAUME[royaume], 'a': ACCENT[royaume]+' '+ACCENT[royaume].split()[1]}.items()}; G['m'] = MAINS[tete.get('peau', 'claire')]
    def met(x, y, c, ton=1): p[x, y] = N if c == '#' else G[T.SOMBRE[c]][2] if c in T.SOMBRE else G[c.lower()][0] if c.isupper() else G[c][ton]
    def deface(a, X, Y):
        if a[0] == 'torse' and (a, X, Y) not in t: X = min((c[1] for c in t if c[0] == a and c[2] == Y), key=lambda c: abs(c-X), default=X)
        while (a, X, Y) not in t and Y != 'fin' and Y > 0: Y -= 1
        return t.get((a, X, Y))
    def torse(X, Y):
        Y = min(7, max(0, Y)); c = lambda X: max(0, min(6, X+3))
        if dir in V: return V[dir].split()[Y][c(X)]
        if v == 'SE' and v in V: return V[v].split()[Y][c(X)]
        r = -1 if m and metier in DISSYM else 1
        if v == 'SE': return deface(('torse', 0), r*(X-1), Y)
        return V['E' if v == 'E' else 'N'].split()[Y][c(X if v == 'E' else r*(X+(v == 'NE')))]
    bas = 10 if metier == 'meunier' else JUPES.get(metier); plein = 9 if metier == 'meunier' else bas
    grille = T.TENUES[metier][CHOIX[metier]][2].split()
    def jupe(X, y):
        if metier == 'meunier': return 'z' if y == 10 or X in (-2, 1) else 'f'
        c = lambda X: max(-3, min(3, X))
        if y < 8: return deface(('torse', 0), c(X), y) if v == 'S' else torse(X, y)
        if v in ('S', 'SE'): return grille[y+1][10+c(X-(v == 'SE'))]
        return V['jupe']['E' if v == 'E' else 'N'].split()[y-8][3+c(X+(v == 'NE'))]
    for (x, y), z in q.items():
        a, X, Y, n, k = z
        if bas and a[0] == 'jambe' and y-yt <= bas: c = jupe(X, max(8, y-yt))      # la blouse, le tablier descend sur les cuisses
        elif v == 'S' and 'S' in V and a[0] == 'torse': c = torse(X, Y)
        elif v == 'S':
            c = deface(*cle(z)) or membre(metier, z, v, m)
            if 'S' in V and a[0] == 'jambe' and c in 'hq': c = membre(metier, z, v, m)
        elif a[0] == 'torse': c = torse(X, Y)
        else: c = membre(metier, z, v, m, X-min(w[1] for w in q.values() if w[0] == a and w[2] == Y))
        met(x, y, c, k)
    if v == 'S':
        for (x, y), c in extra.items():
            if 'S' in V and y > 7 and c in 'hq': c = 'b'
            if (x, yt+y) not in q and (c not in '#.' or marche is None and not pas and not L.COUPE): p[x, yt+y] = (0, 0, 0, 0)
            if (x, yt+y) not in q and (c not in '#.' or c == '#' and marche is None and not pas and not L.COUPE): met(x, yt+y, c)
    autour = lambda x, y: ((x+1, y), (x-1, y), (x, y+1), (x, y-1)); vide = lambda c: not p[c][3]
    def large(y):
        l = [x for (x, w), z in q.items() if abs(w-y) < 2 and z[0][0] in ('torse', 'jambe')]; return range(min(l), max(l)+1)
    if bas:                                               # la blouse est d'un seul morceau : elle couvre les traits du dedans, jamais le bord ni le trait d'une main
        for x, y in [(x, y) for y in range(yt+7, yt+plein+1) for x in large(y) if (x, y) not in q and p[x, y] == N and not any(vide(c) or c in q and q[c][0][0] in ('main', 'bras') for c in autour(x, y))]:
            met(x, y, jupe(16-x if m else x-16, y-yt))
    if metier == 'berger' and v != 'S':                   # la laine couvre l'épaule : pas de trait entre elle et le gilet
        for y in (yt+1, yt+2):
            for x in range(8, 25):
                a, b = q.get((x-1, y)), q.get((x+1, y))
                if (x, y) not in q and p[x, y] == N and a and b and 'torse' in (a[0][0], b[0][0]) and v != 'E' and torse(0, y-yt) != 'c': met(x, y, 'v')
    if v != 'S' or 'S' in V:
        for X, y, s in V.get('plus', {}).get(dir, V.get('plus', {}).get(v, [])):
            for i, c in enumerate(s):
                x = 16-(X+i) if m else 16+X+i; z = q.get((x, yt+y))
                if c == '.' or z and z[0][0] in ('main', 'bras') or c == '#' and p[x, yt+y][3]: continue
                met(x, yt+y, c, 1 if c != 'l' else 2)
                if c != '#':
                    for w in autour(x, yt+y):
                        if vide(w): p[w] = N             # ce qui pend garde son trait noir
    for x, y in [(x, y) for y in range(yt, yt+10) for x in range(6, 27) if vide((x, y)) and not any(vide(c) for c in autour(x, y))]: p[x, y] = N      # pas de trou d'un pixel entre la main et la hanche
    for x, y in [(x, y) for y in range(yt+7, yt+12) for x in range(6, 27) if p[x, y] == N and all(p[c][3] and p[c] != N for c in autour(x, y))]: p[x, y] = p[x, y-1]      # un point noir seul au milieu du tissu
    if sur: sur(im, q, v, m, yt)
    return R.peindre(im, dir, place=place, **tete)
def marche(nom, lignes, Z=6):
    """les tenues qui marchent, dans les 8 directions (une image animée)"""
    gens, tt = I.gens(), json.load(open(I.FIC)); CW, CH = 26, 37; f = []
    for i in range(8):
        im = Image.new('RGBA', (CW*8, CH*len(lignes)), hx('4f7c34'))
        for j, (me, n) in enumerate(lignes):
            x = next(g for g in gens if g['id'] == QUI[me]); k = I.dessin(x, tt[x['id']])
            for d, dd in enumerate(L.DIRS): im.alpha_composite(habille(me, n, x['royaume'], dd, i, 'V1', tete=k).crop((3, 3, 29, 39)), (CW*d, CH*j))
        f.append(im.convert('RGB').resize((im.width*Z, im.height*Z), 0))
    pal = f[0].quantize(255, dither=0); f = [x.quantize(palette=pal, dither=0) for x in f]; f[0].save(nom, save_all=True, append_images=f[1:], duration=80, loop=0); print(nom, f[0].size)
NOMS = ['face', 'face droite', 'droite', 'dos droite', 'dos', 'dos gauche', 'gauche', 'face gauche']
def planche(nom, metiers, Z=6, marche=None):
    gens, tt = I.gens(), json.load(open(I.FIC)); CW, CH, GA, TI = 25, 38, 40, 8; H = TI+(CH*3+4)*len(metiers); im = Image.new('RGBA', (GA+CW*8, H), hx('5a8a3c')); g = ImageDraw.Draw(im); g.rectangle((0, 0, GA-1, H), fill=hx('16240f')); g.rectangle((0, 0, im.width, TI-1), fill=hx('16240f')); txt = []
    for k, d in enumerate(NOMS): txt.append((GA+CW*(k+.5), TI/2, d, 17, '#ffd84a'))
    for j, me in enumerate(metiers):
        i = CHOIX[me]; x = next(g_ for g_ in gens if g_['id'] == QUI[me]); tete = I.dessin(x, tt[x['id']])
        for n, (lettre, nomv, _) in enumerate(VARIANTES[me][:3]):
            y0 = TI+(CH*3+4)*j+CH*n; g.rectangle((GA, y0, im.width, y0+CH-2), fill=hx('4f7c34')); txt.append((GA/2, y0+CH/2, f'{T.SIGLE.get(me, me[0].upper())}{i+1}{lettre}\n{nomv}', 19, '#ffffff'))
            for k, d in enumerate(L.DIRS): im.alpha_composite(habille(me, n, x['royaume'], d, *((0, None) if marche is None else (marche, 'V1')), tete=tete).crop((4, 1, 28, 38)), (GA+CW*k, y0))
    im = im.convert('RGB').resize((im.width*Z, im.height*Z), 0); g = ImageDraw.Draw(im)
    for x, y, s, c, f in txt: g.multiline_text((x*Z, y*Z), s, font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', c), fill=f, anchor='mm', align='center')
    im.save(nom); print(nom, im.size)
QUI = {}                                                   # qui porte la tenue sur les planches : quelqu'un aux cheveux courts, pour voir le dos
COURTES = ('H1', 'H2', 'H3', 'H4', 'H9', 'H11', 'H5a', 'H7', 'N1')
def choisit():
    gens, tt = I.gens(), json.load(open(I.FIC)); rang = lambda x: COURTES.index(c) if (c := tt[x['id']]['coupe']) in COURTES else 99
    for me in CHOIX: QUI[me] = min((x for x in gens if x['role'] == ('bandit' if me == 'chef de bande' else me)), key=lambda x: (x['royaume'] == 'hors', rang(x), x['id']))['id']
choisit(); QUI['marchand'] = 'mahiet_bourse'       # les autres marchands des royaumes ont une queue de cheval, qui cache le dos
if __name__ == '__main__':                                # python3 tenues8.py [lot] : les propositions du lot, ou la marche s'il est choisi
    lot = int(sys.argv[1]) if len(sys.argv) > 1 else max(n for n, l in T.LOTS.items() if l[0] in CHOIX); metiers = [me for me in T.LOTS[lot] if me in CHOIX]; gens, tt = I.gens(), json.load(open(I.FIC))
    for me in metiers:                                    # la face doit rester la tenue validée
        x = next(x for x in gens if x['id'] == QUI[me]); k = I.dessin(x, tt[x['id']]); a, b = T.tenue(me, CHOIX[me], x['royaume'], k), habille(me, 0, x['royaume'], 'S', tete=k)
        print(me, tt[x['id']]['coupe'], 'pixels différents de face :', sum(c != d for c, d in zip(*(z.get_flattened_data() for z in (a, b)))))
    if all(me in RETENUES for me in metiers): marche(os.path.join(L.D, f'tenues-{lot}-marche.gif'), [(me, RETENUES[me]) for me in metiers])
    else:
        planche(os.path.join(L.D, f'tenues-{lot}-rotations.png'), metiers)
        marche(os.path.join(L.D, f'tenues-{lot}-marche.gif'), [(me, RETENUES.get(me, 1)) for me in metiers])
