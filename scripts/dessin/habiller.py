# Proposition d'habillage (de face seulement, pour décider) : le corps validé, puis des couches. Le royaume donne la couleur du haut,
# le métier ce qu'on porte par-dessus, le rang l'or et la cape, la personne sa peau et ses cheveux.
# python3 scripts/dessin/habiller.py -> art/patrons/habillage.png
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image, ImageDraw, ImageFont
from pieces import hx
import lambda_ as L, siens
ROYAUME = {'plaines': 'd42a1c a01410 5c0808', 'port': '20b4a8 107c78 084a4c', 'montagnes': '6a5cc8 463c94 261e58', 'hors': '6a5a4c 4a3c32 2a201a'}
POIL = {'brun': '7a4420 54290f 321607', 'roux': 'e87424 b04c10 6c2806', 'blond': 'f0c858 c49434 80581c', 'noir': '4c4650 322c38 1a161e', 'gris': 'dcdce0 acacb4 74747e'}
PEAU = {'claire': 'ffcaa4 ffcaa4 eca680', 'rose': 'ffb888 ffb888 e89a6c', 'mate': 'c88858 c88858 a06438', 'foncée': '7c4a28 7c4a28 5a3218'}
C = {k: hx(v) for k, v in {'#': '000000', 'P': 'f0d068', 'p': 'c89c38', 'q': '8c6820', 'T': 'f0e8d4', 't': 'cfc2a4', 'u': '9c8e72', 'G': 'ffd800', 'g': 'ffa800', 'M': 'dfe3e8', 'm': 'a4aab2', 'n': '6c727c', 'W': '9a6434', 'w': '6a4020', 'R': 'e02010', 'r': 'b80c04', 'd': '7c0402', 'V': '4c9428', 'v': '2f6a1a', 'e': '1a4410', 'K': '5a4a40', 'k': '3a2e28', 'N': '3c78c8', 'o': '244c8c', 'X': '8a5a30', 'x': '643e1e'}.items()}
COUCHES = {      # (colonne, rangée du haut, dessin)
 'paille': (7, 7, '.....#########..... ....#PPPPPPPPP#.... ....#pPPPPPPPP#.... ....#rrrrrrrrr#.... .###ppppPPPPPPP###. #ppppppPPPPPPPPPPP# #qqqqqppppppppPPPp# .#################.'),
 'bonnet': (9, 7, '....#######.... ..##NNNNNNN##.. .#ooNNNNNNNNN#. .#oooNNNNNNNN#. .#TTTTTTTTTTT#. .#ttttTTTTTTT#. .#############.'),
 'lampe': (9, 8, '...#########... .##wWWWWWWW##.. .#wwwWGGWWWWW#. .#wwwWGgWWWWW#. .#wwwwwWWWWWW#. .#############.'),
 'toque': (10, 6, '..#########.. .#TTTTTTTTT#. #tTTTTTTTTTT# #ttTTTTTTTTT# #uttTTTTTTTT# .#utTTTTTTT#. .###########.'),
 'plume': (9, 7, '...######...... .##vVVVVV##.#R# .#vvVVVVVVV#Rr# .#vvvVVVVVV#r#. #evvvvvVVVVVV#. ##############.'),
 'couronne': (10, 5, '#...#.#...#.. ##.#G#G#.##.. #G##GgGgG##G# #GGGGGGGGGGG# #gGRGGNGGRGG# #############'),
 'cercle': (10, 12, '#ggGGGrGGGGG#'),
 'tablier': (12, 21, '#T.....T# #T.....T# #TTTTTTT# #tTTTTTT# #tTTTTTT# #ttTTTTT# #ttTTTTT# #uttTTTT# #uttttTT# #########'),
 'cuir': (12, 21, '#W.....W# #W.....W# #WWWWWWW# #wWWWWWW# #wWWWWWW# #wwWWWWW# #wwWWWWW# #kwwWWWW# #kwwwwWW# #########'),
 'ceinture': (13, 26, 'wwWGWWW'),
 'or': (9, 21, '.#yy.......yy#.'),
 'insigne': (18, 23, 'Gg gg'),
 'fourche': (22, 11, '#n#n#n# #n#n#n# #nnnnn# .##W##. ..#W#.. ..#W#.. ..#W#.. ..#W#.. ..#W#.. ..#W#.. ..#W#.. ..#W#.. ..#W#.. ..#W#.. ..#W#.. .#SS#.. .#zs#.. ..#W#.. ..#W#.. ..#W#.. ..#W#.. ..#W#.. ...#...'),
 'hache': (22, 14, '..##... .#W###. .#WmMM# .#WnmM# .#WnnM# .#W###. .#W#... .#W#... .#W#... .#W#... .#W#... .#W#... #SS#... #zs#... .#W#... .#W#... ..#....'),
 'pioche': (20, 14, '..#####... .#mMMMM##. #n##W#nMM# .#.#W##nn# ...#W#.##. ...#W#.... ...#W#.... ...#W#.... ...#W#.... ...#W#.... ...#W#.... ...#W#.... ..#SS#.... ..#zs#.... ...#W#.... ...#W#.... ....#.....'),
 'lance': (22, 3, '..#.. .#M#. #mMM# #nmM# .#n#. .#R#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. #SS#. #zs#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. .#W#. ..#..'),
 'chope': (22, 24, '.####.. #TTTT#. #PPPP## #pPPPp# #ppPP## #SSpp#. #zs##..'),
 'longs': (9, 17, '.#A.........A#. .#A.........A#. #BA.........A#. #CB.........B#. .#..........#..'),
}
def habit(poil='brun', peau='rose', royaume='plaines', couches=(), casque=False, capuche=False, cape=None, robe=False, corps=None, jambes=None):
    L.rendu('A'); T = L.TONS; T['habit'] = [hx(c) for c in ROYAUME[royaume].split()]; T['peau'] = [hx(c) for c in PEAU[peau].split()]
    T['main'] = {'rose': T['main']}.get(peau, [T['peau'][0], T['peau'][2], tuple(int(a*.7) for a in T['peau'][2][:3])+(255,)])
    T['poil'] = [hx(c) for c in (ROYAUME['hors'] if capuche else POIL[poil]).split()]
    if jambes: T['braies'] = [hx(c) for c in jambes.split()]
    im = L.perso('2', 'S', corps=corps); p = im.load(); m = {**C, 'S': T['main'][0], 's': T['main'][1], 'z': T['main'][2], 'y': C['G'], **dict(zip('ABC', T['poil']))}
    if casque:                                           # son casque et le visage qu'il a dessinés, deux pixels plus haut : le corps est plus grand
        c = {l: hx(x) for l, x in siens.L.items()}; c.update(zip('Ss', (T['peau'][0], T['peau'][2])))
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
OR, NUIT = 'f0c840 c89020 805810', '4a4ac0 2c2c88 181850'
PLANCHE = [
 ('Le royaume : la couleur du haut', [('plaines', dict(couches=['paille', 'fourche'])), ('port', dict(royaume='port', couches=['paille', 'fourche'])), ('montagnes', dict(royaume='montagnes', couches=['paille', 'fourche'])), ('garde plaines', dict(casque=True, couches=['or', 'insigne', 'lance'])), ('garde port', dict(royaume='port', casque=True, couches=['or', 'insigne', 'lance'])), ('garde mont.', dict(royaume='montagnes', casque=True, couches=['or', 'insigne', 'lance'])), ('bandit', dict(royaume='hors', capuche=True))]),
 ('Le métier : la coiffe, le tablier, l\'outil', [('journalier', dict()), ('fermier', dict(couches=['paille', 'fourche'])), ('meunier', dict(couches=['toque', 'tablier'])), ('tavernier', dict(poil='noir', couches=['tablier', 'chope'])), ('bûcheron', dict(poil='roux', couches=['plume', 'ceinture', 'hache'])), ('mineur', dict(couches=['lampe', 'ceinture', 'pioche'])), ('pêcheur', dict(royaume='port', couches=['bonnet']))]),
 ('Le rang : l\'or et la cape', [('habitant', dict()), ('garde', dict(casque=True, couches=['or', 'insigne', 'lance'])), ('capitaine', dict(casque=True, cape=OR, couches=['or', 'insigne'])), ('chevalier', dict(poil='blond', cape=NUIT, couches=['cercle', 'or', 'ceinture'])), ('intendant', dict(poil='gris', cape='8a5a30 643e1e 3e240e', couches=['or', 'insigne'])), ('roi', dict(cape=OR, couches=['couronne', 'or', 'ceinture'])), ('reine', dict(poil='roux', robe=True, cape=OR, couches=['couronne', 'or']))]),
 ('La personne : peau, cheveux, âge', [('homme', dict()), ('femme', dict(robe=True)), ('rousse', dict(poil='roux', peau='claire', robe=True)), ('brune', dict(poil='noir', peau='mate', robe=True)), ('blond', dict(poil='blond', peau='foncée')), ('ancien', dict(poil='gris')), ('enfant', dict(poil='roux', corps=dict(jh=4, b=6)))]),
]
if __name__ == '__main__':
    Z, CW, CH, TI = 5, 36, 48, 9; W, H = CW*7, (CH+TI)*4; im = Image.new('RGBA', (W, H), hx('2e6a22')); g = ImageDraw.Draw(im)
    for j in range(4): g.rectangle((0, j*(CH+TI), W, j*(CH+TI)+TI-1), fill=hx('16240f'))
    for j, (_, l) in enumerate(PLANCHE):
        for i, (_, q) in enumerate(l): im.alpha_composite(L.ombre(habit(**q)), (i*CW+2, j*(CH+TI)+TI))
    im = im.convert('RGB').resize((W*Z, H*Z), 0); g = ImageDraw.Draw(im); f = lambda k: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', k)
    for j, (t, l) in enumerate(PLANCHE):
        y = j*(CH+TI)*Z; g.text((14, y+TI*Z//2), f'{j+1}. {t}', font=f(26), fill='#ffd84a', anchor='lm')
        for i, (n, _) in enumerate(l): g.text(((i*CW+18)*Z, y+(TI+CH)*Z-17), n, font=f(19), fill='white', anchor='mm', stroke_width=3, stroke_fill='black')
    im.save(os.path.join(L.D, 'habillage.png')); print(im.size)
