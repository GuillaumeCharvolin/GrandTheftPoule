# Les personnages, dessinés pixel par pixel dans le style de l'utilisateur (ses persos au bandana, au béret, au casque) :
# une coiffe forte qui dépasse de la tête, un torse avec un ou deux détails nets, un petit reflet blanc.
# Un personnage = une tête + un corps + des jambes + un outil : tout se mélange. Une rangée de texte = une rangée de pixels, centrée.
# python3 scripts/dessin/gens.py -> art/planche-3-gens.png (taille réelle, à corriger)
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image
from pieces import ICI, hx
W, H, C, YC = 35, 46, 17, 28              # la case, son axe, la rangée où commence le corps
r = lambda t: t.split()

# --- les visages (s, t, u : la peau ; b, c : la barbe) ---
YEUX = ['#s###ss###su#']*2
VISAGE = ['#ttttttttttu#']+YEUX+r('#ssssssssstu# #ssssssssstu# #ssss###sstu# #ssssssttu# #########')
BARBE = ['#bttttttttuc#']+YEUX+r('#bsssssssstc# #bbssssssscc# #bbbb###bbcc# #bbbbbbbcc# #bbbbbcc#')
MOUSTACHE = ['#ttttttttttu#']+YEUX+r('#ssssssssstu# #sbbbb#bbbcu# #sbb###bbccu# #ssssssttu# #########')

# --- les têtes, coiffe comprise (1 2 3 : la coiffe ; 4 5 6 : son bord ; 7 8 9 : le plumet, les gemmes ; h i j : les cheveux) ---
HEAUME = r('##1112223## #11w11122223# #1w11112222233# #1111112222233#')
TETE = {
 'paille': r('######### #111111223# #11111122233# #44444445556# ################### #11111111122222233# ###################')+VISAGE,
 'casque': ['#######']+HEAUME+r('#4444444455556# #11#########33# #11s###2###u33# #11s###2###u33# #11ssss2sstt33# #11ssssssstt33# #11sss###stt33# ##1ssssstt3## #########'),
 'crane': r('######### #sssssssst# #sswssssssst# #11111112223#')+BARBE,
 'turban': r('########### ##111111122## #11w111#122223# #1112##4##2233# #222##454##333# ###############')+MOUSTACHE,
 'toque': r('########### #w1111111223# #w111111112233# #1111111112223# #22222222333# #############')+MOUSTACHE,
 'couronne': r('###.###.### #4#.#4#.#5# #44###4###55# #44444445556# #47744x44775# #############')+BARBE,
 'capuche': r('####### ##1112233## #11111122233# #1111112222333# #111#######333# #11ttttttttu33# #11s###s###u33# #11s###s###u33# #1144444455633# #1144444455633# #14444445563# #########'),
 'armet': ['#######']+HEAUME+r('############### #11#xx###xx#33# #11#xx###xx#33# ############### #1111#1#1#2233# #111#1#1#1#233# ##111122233## #########'),
 'lunettes': r('######### #hhhhhhiij# #hhhhhhiiijj# #hhhhhhiiijj# #h####s####j# ##wx###wx#su# ##xx###xx#su# #s####s####u# #ssssssssstu# #ssss###sstu# #ssssssttu# #########'),
 'suroit': r('######### #11w111223# #11111122233# #1111112222333# ################# #111111111222233# #################')+BARBE,
 'lampe': r('##### ##4w5## ##1#455#3## #111##5##223# #11111122233# ###############')+BARBE,
 'reine': r('#4#4#4# #4447445# ##hhhhhhhii## #hhhhhhhhiiiij# #hhttttttttuij# #hhs###s###uij# #hhs###s###uij# #hhsssssssstij# #hhsssssssttij# #hhsss777sttij# #hh#ssssstt#ij# #hh#########ij#'),
 'fichu': r('######### #111111223# #11w11122233# #1111112222333# #11hhhhhhiij33# #11s###s###u33# #11s###s###u33# #11ssssssstt33# #11ssssssstt33# #11sss777stt33# #11ssssstt33# #####1#####'),
}
TETE['plumet'] = r('##### #77788# #7777889# #7777889#')+TETE['casque'][1:]

# --- les corps (A B C : l'habit ; D E F : le tablier, la fourrure ; G H I : le métal ; J : l'or) : 7 rangées puis 6 de jambes ---
JAMBES = r('#LLLLLMM# #LLL#LMM# #L##.##M# #L#...#M# #K#...#K# #.....#')
ROBE = r('#AAAJBBC# #AAAJBBC# #AAAJBBC# #AAAJBBC# ######### ##...##')
FIN = ['###############']
CORPS = {
 'chemise': r('#AAA#s#BBC# #AAAAA#ABBBC# #AAAAAAABBBC# #AA#AAAAB#BC# #ss#AAAABBB#tt# #ss#DDDJDEE#tt#')+FIN+JAMBES,
 'bretelles': r('#AAA###BBC# #ADA#AAA#BEC# #ADDAAAAAEEC# #AA#DDDEE#BC# #ss#DDDDEEE#tt# #ss#DDDDEEE#tt#')+FIN+JAMBES,
 'tabard': r('#HHH###HHI# #GwH#AAA#HHI# #GHH#AAB#HHI# #GH#AAJAB#HI# #GH#AAJJJBC#HI# #ss#AAAJABC#tt#')+FIN+['#AAA#BBC#']+JAMBES[1:],
 'forge': r('#sss###sst# #sws#AAA#stt# #ss#AAAAB#tt# #ss#AAABB#tt# #ss#AAAABBC#tt# #ss#CCCCCCC#tt#')+FIN+r('#AAAABBC# #AAAABBC#')+JAMBES[2:],
 'panse': r('#AAA#J#BBC# #AAAA#J#ABBC# #AAA#####BBC# #AA#DwDDE#BC# #AA#DDDDEEF#BC# #ss#JJJJJJJ#tt#')+FIN+ROBE,
 'tablier': r('#AAA###BBC# #AAA#D#D#BBC# #AA#DDDDE#BC# #AA#DDDDE#BC# #ss#DDDDDEE#tt# #ss#DDDDEEF#tt#')+FIN+r('#DDDDEEF# #DDDDEEF#')+JAMBES[2:],
 'hermine': r('#DDDDDDDEE# #DD#DJD#DEEE# #AADDDDDEEBC# #AA#AAJAB#BC# #AA#AAAJABB#BC# #ss#JJJJJJJ#tt#')+FIN+r('#AAAJBBC# #AAAJBBC# #AAAJBBC# #DDDDDEE# ######### ##...##'),
 'sangle': r('#AAA###BBC# #AAD#AAABBBC# #AAAD#ABBBBC# #AA#AD#AB#BC# #AA#AAAD#BB#BC# #ss#EEEJEEF#tt#')+FIN+JAMBES,
 'plates': r('#GGG###HHI# #GwG#GGH#HHI# #GGH#GwH#HII# #GH#AAAAB#HI# #GH#AAJJJBB#HI# #GG#HHHHHII#HI#')+FIN+JAMBES,
 'robe': r('#AAA#D#BBC# #AAAAA#ABBBC# #AAAAAAABBBC# #AA#AAAAB#BC# #AA#AAAABBB#BC# #ss#JJJJJJJ#tt#')+FIN+ROBE,
 'cire': r('#AAA#D#BBC# #AAAAA#ABBBC# #AAAJA#AJBBC# #AA#AAAAB#BC# #AA#AJA#AJB#BC# #ss#AAA#ABB#tt#')+FIN+['#AAA#BBC#']+JAMBES[1:],
 'gala': r('#ss#J#J#tt# #AAAAAJABBBC# #AAAAAAABBBC# #ss#AAAAB#tt# #ss#AAAABBB#tt# #ss#JJJJJJJ#tt#')+FIN+r('#AAAAABBBC# #AAAAAABBBBC# #AAAAAABBBBC# #AAAAAAAABBBBC# #JJJJJJJJJJJJJ# #############'),
 'jupe': r('#DDD#s#EEF# #DDDDD#DEEEF# #DDDDDDDEEEF# #DD#DDDDE#EF# #ss#DDDDEEE#tt# #ss#JJJJJJJ#tt#')+FIN+r('#AAGGGGHBC# #AAAGGGGHHBC# #AAAGGGGHHBC# #AAAGGGGHHBC# ############# ##...##'),
}
# --- les outils : (décalage depuis l'axe, rangée depuis le début du corps, dessin) ; p q : le manche, m n o : le métal, g f : l'or ---
manche = lambda n: ['#p#']*n
OUTIL = {
 'fourche': (-12, -9, r('.#.#.#. #m#m#m# #m#m#m# #m#m#n# #mmnnn# .#####.')+['..#p#..']*15+['...#...']),
 'lance': (-9, -21, ['..#..', '.#m#.', '#mmn#', '#mmn#', '#mnn#', '.#n#.']+['.#p#.']*25+['..#..']),
 'marteau': (4, -3, r('######### #mmmmnno# #mmmmnno# #mnnnnoo# ###pq####')+['..#pq#...']*5),
 'bourse': (5, 4, r('..#.#.. .#ppq#. ..###.. .#ppq#. #ppgqq# #pppqq# .#####.')),
 'chope': (5, 0, r('.#####... #wwwww#.. ##www#### #ggwgf##f #gggff##f #gggff### .#####...')),
 'sceptre': (-10, -4, r('..#.. .#7#. #777# .#7#. #ggf#')+['.#g#.']*12+['..#..']),
 'dague': (5, 0, r('..#.. .#m#. .#m#. .#m#. .#n#. ##### #ggf# #####')),
 'epee': (-10, -9, r('..#.. .#m#. .#w#. .#m#. .#m#. .#m#. .#m#. .#m#. .#m#. .#n#. .#n#. ##### #gff# ##### .#p#.')),
 'livre': (3, 0, r('######### #78#7778# #78#7g78# #78#7778# #78#7788# #wwwwwww# #########')),
 'poisson': (5, -1, r('...#... ..#m#.. .#wmn#. .#mmn#. .#mmn#. .#mnn#. ..#n#.. .#mnn#. .#n#n#. ..#.#..')),
 'pioche': (-14, -8, r('..#######.. .#mmmmnnn#. #mm##p##nn# #m#.#p#.#n# .#..#p#..#.')+['....#p#....']*13+['.....#.....']),
 'panier': (4, 2, r('...###... ..#...#.. .#.....#. ######### #7g7gg77# ######### #pppppqq# #pqpqpqq# .#######.')),
}
PEAU = {'claire': ('ffa066', 'db8757', 'bf764c'), 'rose': ('ffc175', 'e6ae69', 'cf9c5e'), 'brune': ('a5653a', '844a26', '6d3a1c'), 'noire': ('5a2a0c', '431d06', '351400')}
P3 = {'rouge': ('c60007', '910005', '560003'), 'vert': ('009954', '007f46', '00562f'), 'nuit': ('1f0c93', '150866', '0b042b'), 'bleu': ('0b6cff', '0737ef', '052ec1'),
      'violet': ('9611a9', '710d7e', '4a0852'), 'or': ('ffce00', 'e6a800', 'b87800'), 'acier': ('c4c4c4', '8c8c8c', '606060'), 'fer': ('6a6a6a', '4a4a4a', '333333'),
      'cuir': ('963c00', '6e2800', '3c1400'), 'blanc': ('ffffff', 'd8d8d8', 'a8a8a8'), 'noir': ('404040', '2c2c2c', '191919'), 'orange': ('ff7a00', 'e05200', 'a83a00'),
      'turquoise': ('00d8d8', '00a0a8', '006d78'), 'lin': ('dba86e', 'bf8750', '8c5a32')}
# nom : tête, corps, outil, cape, peau, {lettres : couleur}
GENS = {
 'paysan': ('paille', 'chemise', 'fourche', None, 'claire', {'123': 'or', '456': 'rouge', 'ABC': 'vert', 'DEF': 'cuir', 'LM': 'cuir'}),
 'paysanne': ('fichu', 'jupe', 'panier', None, 'claire', {'123': 'rouge', 'hij': 'cuir', 'ABC': 'cuir', 'DEF': 'bleu', 'GHI': 'blanc', 'LM': 'cuir'}),
 'pecheur': ('suroit', 'cire', 'poisson', None, 'brune', {'123': 'turquoise', 'bc': 'blanc', 'ABC': 'turquoise', 'DEF': 'blanc', 'LM': 'nuit'}),
 'mineur': ('lampe', 'bretelles', 'pioche', None, 'claire', {'123': 'fer', 'bc': 'orange', 'ABC': 'rouge', 'DEF': 'fer', 'LM': 'fer'}),
 'forgeron': ('crane', 'forge', 'marteau', None, 'claire', {'123': 'rouge', 'bc': 'noir', 'ABC': 'cuir', 'LM': 'noir'}),
 'marchand': ('turban', 'panse', 'bourse', None, 'claire', {'123': 'violet', 'bc': 'noir', 'ABC': 'violet', 'DEF': 'blanc'}),
 'tavernier': ('toque', 'tablier', 'chope', None, 'brune', {'123': 'blanc', 'bc': 'blanc', 'ABC': 'bleu', 'DEF': 'blanc', 'LM': 'cuir'}),
 'clerc': ('lunettes', 'robe', 'livre', None, 'rose', {'hij': 'cuir', 'ABC': 'nuit', 'DEF': 'blanc', '789': 'rouge'}),
 'garde': ('casque', 'tabard', 'lance', None, 'claire', {'123': 'acier', 'ABC': 'rouge', 'GHI': 'acier', 'LM': 'fer'}),
 'capitaine': ('plumet', 'tabard', 'epee', 'rouge', 'brune', {'123': 'acier', 'ABC': 'rouge', 'GHI': 'acier', 'LM': 'fer'}),
 'chevalier': ('armet', 'plates', 'epee', 'nuit', 'claire', {'123': 'acier', 'ABC': 'nuit', 'GHI': 'acier', 'LM': 'acier'}),
 'bandit': ('capuche', 'sangle', 'dague', None, 'claire', {'123': 'noir', '456': 'rouge', 'ABC': 'noir', 'DEF': 'cuir', 'LM': 'noir'}),
 'roi': ('couronne', 'hermine', 'sceptre', 'rouge', 'rose', {'bc': 'blanc', 'ABC': 'rouge', 'DEF': 'blanc'}),
 'reine': ('reine', 'gala', None, None, 'claire', {'hij': 'or', 'ABC': 'nuit'}),
}

def perso(nom, ombre=True):
    tete, corps, outil, cape, peau, coul = GENS[nom]
    pal = {'#': '000000', 'w': 'ffffff', 'x': '08acff', 'J': 'ffce00', 'K': '3c1400', '4': 'ffce00', '5': 'e6a800', '6': 'b87800', '7': 'c60007', '8': '910005', '9': '560003',
           'p': '963c00', 'q': '6e2800', 'm': 'c4c4c4', 'n': '8c8c8c', 'o': '606060', 'g': 'ffce00', 'f': 'e6a800', **dict(zip('stu', PEAU[peau]))}
    for k, v in coul.items(): pal.update(zip(k, P3[v]))
    pal = {k: hx(v) for k, v in pal.items()}; im = Image.new('RGBA', (W, H)); px = im.load()
    def pose(rangs, y, x=None):
        for j, t in enumerate(rangs):
            assert x is not None or len(t) % 2, (nom, t)
            a = C-len(t)//2 if x is None else C+x
            for i, l in enumerate(t):
                if l != '.': px[a+i, y+j] = pal[l]
    if ombre:                                        # l'ombre de ses personnages, au pixel près
        for j, l in enumerate((11, 13, 15, 15, 15, 13, 9)):
            for i in range(l): px[C-l//2+i, YC+10+j] = (0, 0, 0, 161)
    if cape:
        a, b, c = P3[cape]; pal.update({'!': hx(a), '?': hx(b), ';': hx(c)}); l = (13, 15, 17, 19, 19, 19, 19, 19, 19, 19)
        pose(['#'+'!'*(n//2-1)+'?'*(n//2-3)+';;'+'?'*(n-2-(n//2-1)-(n//2-3)-2)+'#' for n in l]+['#################'], YC)
    if outil and OUTIL[outil][1] < -5: x, y, g = OUTIL[outil]; pose(g, YC+y, x)      # un long manche passe derrière la tête
    pose(CORPS[corps], YC); t = TETE[tete]; pose(t, YC-len(t))
    if 'bc' in coul and tete in ('crane', 'couronne'): pose(r('#bbbbbcc# #bbbcc# #####'), YC-1)      # la longue barbe tombe sur le torse
    if tete == 'reine': pose(['#hh#.......#ij#']*3+['###.........###'], YC)
    if outil and OUTIL[outil][1] >= -5: x, y, g = OUTIL[outil]; pose(g, YC+y, x)
    return im

def planche(n=7):
    noms = list(GENS); im = Image.new('RGBA', (W*n, H*(-(-len(noms)//n))))
    for k, v in enumerate(noms): im.alpha_composite(perso(v), (W*(k % n), H*(k//n)))
    return im

if __name__ == '__main__': i = planche(); i.save(os.path.join(ICI, 'planche-3-gens.png')); print(i.size)
