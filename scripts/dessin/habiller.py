# Proposition d'habillage (de face seulement, pour décider). Trois choses à lire, chacune à un seul endroit, jamais deux :
# le royaume = la couleur de l'habit ; le rôle = ce qu'on a sur la tête ; les traits = le corps et le visage.
# python3 scripts/dessin/habiller.py -> art/archives/patrons/habillage.png
from base import art_
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image, ImageDraw, ImageFont
from pieces import hx
import lambda_ as L, siens
ROYAUME = {'plaines': '009e12 007f0e 005409', 'port': '6a5cc8 463c94 261e58', 'montagnes': 'd42a1c a01410 5c0808', 'hors': '6a5a4c 4a3c32 2a201a'}   # les couleurs de l'utilisateur (26/12)
ACCENT = {'plaines': 'ffdc30 f0a008', 'port': '4af0ff 18b4d8', 'montagnes': '0046b7 002f7c', 'hors': 'd8c090 a88c5c'}
POIL = {'brun': '7a4420 54290f 321607', 'roux': 'e87424 b04c10 6c2806', 'blond': 'f0c858 c49434 80581c', 'noir': '4c4650 322c38 1a161e', 'gris': 'dcdce0 acacb4 74747e'}
PEAU = {'claire': 'ffcaa4 ffcaa4 eca680', 'rose': 'ffb888 ffb888 e89a6c', 'mate': 'c88858 c88858 a06438', 'foncée': '7c4a28 7c4a28 5a3218'}
C = {k: hx(v) for k, v in {'#': '000000', 'P': 'f0d068', 'p': 'c89c38', 'q': '8c6820', 'T': 'f0e8d4', 't': 'cfc2a4', 'u': '9c8e72', 'G': 'ffd800', 'g': 'ffa800', 'M': 'dfe3e8', 'm': 'a4aab2', 'n': '6c727c', 'W': '9a6434', 'w': '6a4020', 'R': 'e02010', 'r': 'b80c04', 'd': '7c0402', 'V': '4c9428', 'v': '2f6a1a', 'e': '1a4410', 'K': '5a4a40', 'k': '3a2e28', 'Y': 'f8d840', 'O': 'c89018', 'N': '3c78c8', 'o': '244c8c', 'X': '8a5a30', 'x': '643e1e'}.items()}
COUCHES = {      # (colonne, rangée du haut, dessin) ; aucune coiffe ne prend la couleur d'un royaume
 'paille': (7, 7, '.....#########..... ....#PPPPPPPPP#.... ....#pPPPPPPPP#.... ....#wwwwwwwww#.... .###ppppPPPPPPP###. #ppppppPPPPPPPPPPP# #qqqqqppppppppPPPp# .#################.'),
 'cire': (8, 8, '....#########.... ...#YYYYYYYYY#... ...#OYYYYYYYY#... ..#OOYYYYYYYYY#.. .#OOOOYYYYYYYYY#. #OOOOOOOYYYYYYYY# .###############.'),
 'lampe': (9, 8, '...#########... .##wWWWWWWW##.. .#wwwWGGWWWWW#. .#wwwWGgWWWWW#. .#wwwwwWWWWWW#. .#############.'),
 'toque': (10, 6, '..#########.. .#TTTTTTTTT#. #tTTTTTTTTTT# #ttTTTTTTTTT# #uttTTTTTTTT# .#utTTTTTTT#. .###########.'),
 'bandeau': (10, 10, '.#TTTTTTTTT#... #ttTTTTTTTTT### #uttttTTTTTT#T# #############t# .............#.'),
 'plume': (9, 7, '...######...... .##vVVVVV##.#T# .#vvVVVVVVV#Tt# .#vvvVVVVVV#t#. #evvvvvVVVVVV#. ##############.'),
 'large': (7, 8, '....###########.... ....#kKKKKKKKK#.... ....#kkKKKKKKK#.... ....#gggGGGGGG#.... .###kkkKKKKKKKK###. #kkkkkkkKKKKKKKKKK# .#################.'),
 'beret': (9, 7, '....########... .##kKKKKKKKK##. #kkkKKKKKGGKKK# #kkkkKKKKGgKKK# .#kkkkkkKKKKK#. ..###########..'),
 'panache': (12, 3, '..####.. .#TTTT#. #tTTTTT# #ttTTT## .#tT##.. .####...'),
 'couronne': (10, 5, '#...#.#...#.. ##.#G#G#.##.. #G##GgGgG##G# #GGGGGGGGGGG# #gGMGGMGGMGG# #############'),
 'or': (9, 21, '.#yy.......yy#.'),
 'insigne': (18, 23, 'Gg gg'),
 'fourrure': (11, 20, '#TTTTTTTTT# #tTtTTTtTT# .#ut###tT#.'),
 'cicatrice': (13, 16, '..r .r. r..'),
}
def habit(poil='brun', peau='rose', royaume='plaines', couches=(), casque=None, capuche=False, cape=None, robe=False, corps=None, jambes=None):
    L.rendu('A'); T = L.TONS; T['habit'] = [hx(c) for c in ROYAUME[royaume].split()]; T['peau'] = [hx(c) for c in PEAU[peau].split()]
    T['main'] = {'rose': T['main']}.get(peau, [T['peau'][0], T['peau'][2], tuple(int(a*.7) for a in T['peau'][2][:3])+(255,)])
    T['poil'] = [hx(c) for c in (ROYAUME['hors'] if capuche else POIL[poil]).split()]
    if jambes: T['braies'] = [hx(c) for c in jambes.split()]
    im = L.perso('2', 'S', corps=corps); p = im.load(); m = {**C, 'S': T['main'][0], 's': T['main'][1], 'z': T['main'][2], 'y': C['G'], **dict(zip('ABC', T['poil']))}
    if casque:                                           # son casque et le visage qu'il a dessinés, deux pixels plus haut : le corps est plus grand
        c = {l: hx(x) for l, x in siens.L.items()}; c.update(zip('ABC', (hx(k) for k in casque.split()))); c.update(zip('Ss', (T['peau'][0], T['peau'][2])))
        for y in range(8, 20):
            for x in range(32): p[x, y] = (0, 0, 0, 0)
        for y in range(10, 22):
            for x, a in enumerate(siens.SES['S'][y]):
                if a != '.': p[x, y-2] = c[a]
    def pose(nom):
        x0, y0, d = COUCHES[nom]
        for y, l in enumerate(d.split()):
            for x, a in enumerate(l):
                if a != '.' and 0 <= x0+x < 32: p[x0+x, y0+y] = m[a]
    if robe:                                             # une jupe à la place du bas de la tunique
        h = T['habit']
        for y in range(28, 34):
            e = 4+(y-27)//2
            for x in range(16-e-1, 16+e+2): p[x, y] = m['#'] if abs(x-16) == e+1 or y == 33 else h[2] if x < 16-e+2 else h[0] if x > 17 else h[1]
        pose('longs')
    for c in couches: pose(c)
    if capuche:
        for x, y in ((15, 8), (16, 8), (17, 8), (14, 9), (18, 9)): p[x, y] = m['#']
        for x in (15, 16, 17): p[x, 9] = T['poil'][0 if x > 15 else 1]
    if cape:
        f = Image.new('RGBA', im.size); q = f.load(); a, b, c = (hx(k) for k in cape.split())
        for y in range(21, 34):                          # elle dépasse des bras sur toute la hauteur, et s'évase en bas
            e = 8+(y > 22)+(y > 28)
            for x in range(16-e, 17+e): q[x, y] = m['#'] if abs(x-16) == e or y == 33 else c if x < 14 else a if x > 20 else b
        f.alpha_composite(im); im = f
    return im
ACIER, DORE = 'dfe3e8 a4aab2 6c727c', 'ffe070 e0a830 946010'
GARDE = dict(casque=ACIER, couches=['or', 'insigne'])                       # tel qu'il l'a dessiné
FORT, FRELE, ROND = dict(t=4, jh=7), dict(t=2, a=2, j='mince', jh=7, b=7), dict(t=4, b=9, jh=4)
PLANCHE = [
 ("Le royaume : la couleur de l'habit, rien d'autre", [('plaines', {}), ('port', dict(royaume='port')), ('montagnes', dict(royaume='montagnes')), ('sans royaume', dict(royaume='hors'))]),
 ("Le rôle : ce qu'on a sur la tête, rien d'autre", [('journalier', {}), ('fermier', dict(couches=['paille'])), ('meunier', dict(couches=['toque'])), ('tavernier', dict(couches=['bandeau'])), ('bûcheron', dict(couches=['plume'])), ('mineur', dict(couches=['lampe'])), ('pêcheur', dict(couches=['cire']))]),
 ('', [('marchand', dict(couches=['large'])), ('intendant', dict(couches=['beret'])), ('garde', GARDE), ('capitaine', dict(GARDE, couches=['or', 'insigne', 'panache'])), ('chevalier', dict(GARDE, casque=DORE)), ('roi', dict(couches=['couronne'])), ('bandit', dict(capuche=True))]),
 ("Les traits : le corps et le visage, rien d'autre", [('ordinaire', {}), ('fort', dict(corps=FORT)), ('frêle', dict(corps=FRELE)), ('gourmand', dict(corps=ROND)), ('vieux', dict(poil='gris')), ('noble', dict(couches=['fourrure'])), ('a été bandit', dict(couches=['cicatrice']))]),
 ('Les trois ensemble', [('fermier fort', dict(corps=FORT, couches=['paille'])), ('le même, au port', dict(royaume='port', corps=FORT, couches=['paille'])), ('devenu garde', dict(GARDE, royaume='port', corps=FORT)), ('vieux meunier', dict(poil='gris', couches=['toque'])), ('mineur frêle', dict(royaume='montagnes', corps=FRELE, couches=['lampe'])), ('roi noble', dict(royaume='montagnes', couches=['fourrure', 'couronne'])), ('bandit rangé', dict(royaume='port', couches=['cicatrice', 'cire']))]),
]
if __name__ == '__main__':
    Z, CW, CH, TI = 5, 36, 48, 9; W, H = CW*7, (CH+TI)*len(PLANCHE); im = Image.new('RGBA', (W, H), hx('2e6a22')); g = ImageDraw.Draw(im)
    for j in range(len(PLANCHE)): g.rectangle((0, j*(CH+TI), W, j*(CH+TI)+TI-1), fill=hx('16240f'))
    for j, (_, l) in enumerate(PLANCHE):
        for i, (_, q) in enumerate(l): im.alpha_composite(L.ombre(habit(**q)), (i*CW+2, j*(CH+TI)+TI))
    im = im.convert('RGB').resize((W*Z, H*Z), 0); g = ImageDraw.Draw(im); f = lambda k: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', k)
    for j, (t, l) in enumerate(PLANCHE):
        y = j*(CH+TI)*Z; g.text((14, y+TI*Z//2), t, font=f(26), fill='#ffd84a', anchor='lm')
        for i, (n, _) in enumerate(l): g.text(((i*CW+18)*Z, y+(TI+CH)*Z-17), n, font=f(17), fill='white', anchor='mm', stroke_width=3, stroke_fill='black')
    im.save(art_('habillage.png')); print(im.size)
