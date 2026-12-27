# Les personnages, dessinés pixel par pixel : un mélange des deux styles de l'utilisateur.
# De HatHome : le torse long et étroit, les bras détachés qui pendent, le chapeau très large, l'ombre sous la coiffe, pas de bouche.
# De ses petits persos (bandana, béret, casque) : la taille, les gros yeux noirs, le détail net sur le torse, le reflet blanc.
# Un personnage = une tête + un corps + des jambes + un outil : tout se mélange. Une rangée de texte = une rangée de pixels, centrée.
# python3 scripts/dessin/gens.py -> art/archives/planche-3-gens.png (taille réelle, à corriger)
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]      # archivé : lit les scripts du dossier d'au-dessus
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image
from pieces import ICI, hx
W, H, C, YC = 37, 52, 18, 32              # la case, son axe, la rangée où commence le corps
r = lambda t: t.split()

# --- les visages (s, t, u : la peau ; b, c : la barbe) ---
YEUX = ['#t###tt###tu#', '#s###ss###tu#']
VISAGE = ['#uuuuuuuuuuu#']+YEUX+r('#sssssssstuu# #sssssssttuu# #sssssttuu# #########')
BARBE = ['#uuuuuuuuuuu#']+YEUX+r('#bbsssssstcc# #bbbbbbbbccc# #bbbbbbbcc# #bbbbbcc#')
MOUSTACHE = ['#uuuuuuuuuuu#']+YEUX+r('#sbbbbsbbbcu# #bbbbbbbbbcc# #sssssttuu# #########')
BORD = ['###################', '#1111111111222222233#', '###################']      # le large bord de HatHome

# --- les têtes, coiffe comprise (1 2 3 : la coiffe ; 4 5 6 : son bord ; 7 8 9 : le plumet, les gemmes ; h i j : les cheveux) ---
HEAUME = r('##1112223## #11w11122223# #1w11112222233# #1111112222233#')
TETE = {
 'paille': r('######### #111111223# #11111122233# #44444445556#')+BORD+VISAGE,
 'casque': ['#######']+HEAUME+r('#4444444455556# #11#########33# #11s###2###u33# #11s###2###u33# #11ssss2sstt33# #11ssssssstt33# #11sss###stt33# ##1ssssstt3## #########'),
 'crane': r('######### #sssssssst# #sswssssssst# #11111112223#')+BARBE,
 'haut': r('########### #11w11112233# #11w11112233# #11111122233# #11111122233# #44444445556#')+BORD+MOUSTACHE,
 'toque': r('########### #w1111111223# #w111111112233# #1111111112223# #22222222333# #############')+MOUSTACHE,
 'couronne': r('###.###.### #4#.#4#.#5# #44###4###55# #44444445556# #47744x44775# #############')+BARBE,
 'capuche': r('####### ##1112233## #11111122233# #1111112222333# #111#######333# #11ttttttttu33# #11s###s###u33# #11s###s###u33# #1144444455633# #1144444455633# #14444445563# #########'),
 'armet': ['#######']+HEAUME+r('############### #11#xx###xx#33# #11#xx###xx#33# ############### #1111#1#1#2233# #111#1#1#1#233# ##111122233## #########'),
 'lunettes': r('######### #hhhhhhiij# #hhhhhhiiijj# #hhhhhhiiijj# #h####s####j# ##wx###wx#su# ##xx###xx#su# #s####s####u# #ssssssssstu# #ssss###sstu# #ssssssttu# #########'),
 'suroit': r('######### #11w111223# #11111122233# #1111112222333# ################# #111111111222233# #################')+BARBE,
 'lampe': r('##### ##4w5## ##1#455#3## #111##5##223# #11111122233# ###############')+BARBE,
 'reine': r('#4#4#4# #4447445# ##hhhhhhhii## #hhhhhhhhiiiij# #hhttttttttuij# #hhs###s###uij# #hhs###s###uij# #hhsssssssstij# #hhsss777sttij# #hh#ssssstt#ij# #hh#########ij#'),
 'fichu': r('######### #111111223# #11w11122233# #1111112222333# #11hhhhhhiij33# #11s###s###u33# #11s###s###u33# #11ssssssstt33# #11ssssssstt33# #11sss777stt33# #11ssssstt33# #####1#####'),
}
TETE['plumet'] = r('##### #77788# #7777889# #7777889#')+TETE['casque'][1:]

# --- les corps (A B C : l'habit ; D E F : le tablier, la fourrure ; G H I : le métal ; J : l'or) : un torse de 7 de large, dix rangées, puis les jambes ---
def corps(torse, bas, g='AA', d='BC', mg='ss', md='tt'):
    t = r(torse); assert len(t) == 10 and all(len(x) == 7 for x in t), t
    bras = lambda x, a, b: f'#{a}#{x}#{b}#'; bout = lambda x: f'.###{x}###.'
    return [f'#{t[0]}#', bout(t[1])]+[bras(x, g, d) for x in t[2:7]]+[bras(t[7], mg, md), bout(t[8]), f'#{t[9]}#']+bas
JAMBES = r('#LLL#MMM# #LL#.#MM# #LL#.#MM# #KK#.#KK# .##...##.')
ROBE = r('#AAAJBBC# #AAAJBCC# ######### #KK#.#KK# .##...##.')
CORPS = {
 'chemise': corps('AA#s#BC AAA#ABB AAAAABB AAAAABC AAAABBC AAAABBC DDDJDEE AAAABBC AAABBCC AAABBCC', JAMBES),
 'bretelles': corps('AA###BC ADAAAEB ADAAAEB ADAAAEB DDDDDEE DJDDDJE DDDDEEE DDDDEEF DDDEEEF DDDEEFF', JAMBES),
 'tabard': corps('HH###HI AAAAABB AAAJABB AAJJJBC AAAJABC AAAABBC DDDJDEE AAAABBC AAA#BBC AAA#BCC', JAMBES, 'GH', 'HI'),
 'forge': corps('ss###st sAAAABt AAAAABB AAAAABC AAAABBC AAAABBC CCCCCCC AAAABBC AAABBCC AAABBCC', JAMBES, 'ss', 'tt'),
 'panse': corps('AAAJBBC AA###BC A#DDE#C #DwDDE# #DDDDE# #DDDEF# JJJJJJJ AAAJBBC AAAJBBC AAAJBCC', ROBE),
 'tablier': corps('AA###BC ADA#AEC ADDDDEC DDDDDEE DDDDDEE DDDDEEF FFFFFFF DDDDEEF DDDDEEF DDDEEFF', JAMBES),
 'hermine': corps('DDDDDEE DD#D#DE DDDJDEE ADDDDEC AADDEBC AAAJBBC JJJJJJJ AAAJBBC AAAJBBC AAAJBBC', r('#AAAJBCC# #DDDDDEE# ######### #KK#.#KK# .##...##.')),
 'sangle': corps('AA###BC DAAABBC ADAABBC AADABBC AAADBBC AAAADBC EEEJEEF AAABBCC AABBBCC AABBCCC', JAMBES),
 'plates': corps('GG###HI GwGGHHI GGG#HHI GGH#HII ####### AAAJABB AAJJJBC AAAJABC AAAABBC AAABBCC', JAMBES, 'GH', 'HI', 'GH', 'HI'),
 'costume': corps('ADDDDDC AADDDBC AAADBBC AAADBBC AAADBBC AAAABBC AAAABBC AAAABBC AAABBCC AAABBCC', r('#AAABBCC# #AAABBCC# ######### #KK#.#KK# .##...##.')),
 'cire': corps('AA#D#BC AAA#ABB AAJAJBC AAAAABC AAJAJBC AAAABBC CCCCCCC AAJAJBC AAAABBC AAABBCC', JAMBES),
 'gala': corps('sJJxJJt sAJJJBt AAAJABB AAAAABC AAAABBC AAAABBC JJJxJJJ AAAABBC AAAABBC AAAABBC', r('#AAAAABBBC# #AAAAAABBBBC# #AAAAAAABBBBCC# #JJJJJJJJJJJJJ# #############')),
 'jupe': corps('DD#s#EF DDDDDEF DDDDEEF DDDDEEF DDDDEEF DDDEEFF JJJJJJJ AGGGHBC AGGGHBC AGGGHBC', r('#AAGGGHHBC# #AAGGGGHHBCC# #AAGGGGHHBCC# ############# .##...##.'), 'DD', 'EF'),
}
# --- les objets : la main est collée à l'objet (comme les armes de HatHome), et le corps perd le bras de ce côté ---
# (axe de la main, décalage du dessin, rangée depuis le début du corps, dessin) ; p q : le bois, m n o : le métal, g f : l'or
OBJET = {
 'fourche': (-10, -13, -9, r('.#.#.#. #m#m#m# #m#m#m# #m#m#n# #mmnnn# .#####.')+['..#p#..']*16+['...#...']),
 'lance': (-9, -11, -19, ['..#..', '.#m#.', '#mmn#', '#mmn#', '#mnn#', '.#n#.']+['.#p#.']*26+['..#..']),
 'pioche': (-10, -15, -8, r('..######. .#mmmmnn# #mm##p##. #m#.#p#.. .#..#p#..')+['....#p#..']*13+['.....#...']),
 'epee': (-9, -11, -10, r('..#.. .#m#. .#w#. .#m#. .#m#. .#m#. .#m#. .#m#. .#m#. .#n#. .#n#. ##### #gff# ##### .#p#. .#p#. .#p#. .#g#. ..#..')),
 'sceptre': (-9, -11, -5, r('..#.. .#7#. #777# .#7#. #ggf#')+['.#g#.']*13+['..#..']),
 'marteau': (9, 5, -3, r('######### #mmmmnno# #mmmmnno# #mnnnnoo# ####p####')+['...#p#...']*7+['....#....']),
 'dague': (8, 6, -5, r('..#.. .#m#. .#w#. .#m#. .#m#. .#n#. ##### #ggf# ##### .#p#. .#p#. .#p#. .#g#. ..#..')),
 'bourse': (9, 6, 6, r('..#p#.. ..###.. .#ppq#. #ppgqq# #pppqq# .#####.')),
 'poisson': (9, 6, 6, r('.#n#n#. ..#n#.. .#mnn#. .#mmn#. .#mmn#. .#wmn#. ..#m#.. ...#...')),
 'panier': (9, 5, 4, r('...###... ..#...#.. .#.....#. .#.....#. ######### #7g7gg77# ######### #pppppqq# #pqpqpqq# .#######.')),
 'chope': (9, 9, 0, r('.#####. #wwwww# ##www## #ggwgf# #gggff# #gggff# #gggff# .#####.')),
 'livre': (9, 9, 0, r('######### #78#7778# #78#7778# #78#7g78# #78#7778# #78#7788# #wwwwwww# #########')),
}
def main(c, corps):
    """le poing et un bout de manche, sans trait entre les deux, comme sur ses armes ; pas de bras : la main flotte près du corps"""
    a, b = {'plates': ('H', 'I'), 'tabard': ('H', 'I'), 'forge': ('t', 'u'), 'jupe': ('E', 'F')}.get(corps, ('B', 'C'))
    g = ('GGH', 'GHI') if corps == 'plates' else ('sst', 'stu'); f = lambda x: x if c < 0 else x[::-1]
    return c-2 if c < 0 else c-4, ['.#####.', f(f'#{g[0]}{a}{b}#') if c < 0 else f'#{b}{a}{g[0]}#', f(f'#{g[1]}{b}{b}#') if c < 0 else f'#{b}{b}{g[1]}#', '.#####.']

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
 'marchand': ('haut', 'panse', 'bourse', None, 'claire', {'123': 'violet', 'bc': 'blanc', 'ABC': 'violet', 'DEF': 'blanc'}),
 'tavernier': ('toque', 'tablier', 'chope', None, 'brune', {'123': 'blanc', 'bc': 'blanc', 'ABC': 'bleu', 'DEF': 'blanc', 'LM': 'cuir'}),
 'clerc': ('lunettes', 'costume', 'livre', None, 'rose', {'hij': 'cuir', 'ABC': 'nuit', 'DEF': 'blanc', '789': 'rouge'}),
 'garde': ('casque', 'tabard', 'lance', None, 'claire', {'123': 'acier', 'ABC': 'rouge', 'GHI': 'acier', 'DEF': 'cuir', 'LM': 'fer'}),
 'capitaine': ('plumet', 'tabard', 'epee', 'rouge', 'brune', {'123': 'acier', 'ABC': 'rouge', 'GHI': 'acier', 'DEF': 'cuir', 'LM': 'fer'}),
 'chevalier': ('armet', 'plates', 'epee', 'nuit', 'claire', {'123': 'acier', 'ABC': 'nuit', 'GHI': 'acier', 'LM': 'acier'}),
 'bandit': ('capuche', 'sangle', 'dague', None, 'claire', {'123': 'noir', '456': 'rouge', 'ABC': 'noir', 'DEF': 'cuir', 'LM': 'noir'}),
 'roi': ('couronne', 'hermine', 'sceptre', 'rouge', 'rose', {'bc': 'blanc', 'ABC': 'rouge', 'DEF': 'blanc'}),
 'reine': ('reine', 'gala', None, None, 'claire', {'hij': 'or', 'ABC': 'nuit'}),
}

def perso(nom, ombre=True, partie='tout', bouge=(0, 0)):
    """partie : 'tout', 'corps' (sans le bras qui tient) ou 'objet' (l'objet et sa main) ; bouge : décale l'objet"""
    tete, corps, objet, cape, peau, coul = GENS[nom]
    pal = {'#': '000000', 'w': 'ffffff', 'x': '08acff', 'J': 'ffce00', 'K': '3c1400', '4': 'ffce00', '5': 'e6a800', '6': 'b87800', '7': 'c60007', '8': '910005', '9': '560003',
           'p': '963c00', 'q': '6e2800', 'm': 'c4c4c4', 'n': '8c8c8c', 'o': '606060', 'g': 'ffce00', 'f': 'e6a800', **dict(zip('stu', PEAU[peau]))}
    for k, v in coul.items(): pal.update(zip(k, P3[v]))
    pal = {k: hx(v) for k, v in pal.items()}; im = Image.new('RGBA', (W, H)); px = im.load()
    def pose(rangs, y, x=None):
        for j, t in enumerate(rangs):
            assert x is not None or len(t) % 2, (nom, t)
            a = C-len(t)//2 if x is None else C+x
            for i, l in enumerate(t):
                if l != '.' and 0 <= a+i < W and 0 <= y+j < H: px[a+i, y+j] = pal[l]
    if partie != 'objet':
        if ombre:                                    # l'ombre de ses personnages, au pixel près
            for j, l in enumerate((11, 13, 15, 15, 15, 13, 9)):
                for i in range(l): px[C-l//2+i, YC+12+j] = (0, 0, 0, 161)
        if cape:
            a, b, c = P3[cape]; pal.update({'!': hx(a), '?': hx(b), ';': hx(c)}); l = (13, 15, 17)+(19,)*9
            pose(['#'+'!'*(n//2-1)+'?'*(n//2-3)+';;'+'?'*(n-2-(n//2-1)-(n//2-3)-2)+'#' for n in l]+['#################'], YC)
        b = list(CORPS[corps])
        if objet:
            for k in range(1, 9): b[k] = '...'+b[k][3:] if OBJET[objet][0] < 0 else b[k][:-3]+'...'
        pose(b, YC); t = TETE[tete]; pose(t, YC-len(t))
        if 'bc' in coul and tete in ('crane', 'couronne'): pose(r('#bbbbbcc# #bbbbbcc# #bbbcc# #####'), YC-1)      # la longue barbe tombe sur le torse
        if tete == 'reine': pose(['#hh#.......#ij#']*3+['###.........###'], YC)
    if objet and partie != 'corps':
        c, x, y, g = OBJET[objet]; dx, dy = bouge; pose(g, YC+y+dy, x+dx); mx, m = main(c, corps); pose(m, YC+4+dy, mx+dx)
    return im

def planche(n=7):
    """deux rangées de personnages complets, puis les mêmes en pièces : les corps, et les objets avec leur main"""
    noms = list(GENS); im = Image.new('RGBA', (W*n, H*6))
    for bloc, partie in enumerate(('tout', 'corps', 'objet')):
        for k, v in enumerate(noms): im.alpha_composite(perso(v, partie=partie), (W*(k % n), H*(k//n+2*bloc)))
    return im

if __name__ == '__main__': i = planche(); i.save(os.path.join(ICI, 'planche-3-gens.png')); print(i.size)
