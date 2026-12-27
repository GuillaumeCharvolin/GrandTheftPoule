# Seize armures intermédiaires à choisir (lettre = matière, chiffre = modèle), posées sur la tenue du garde de l'utilisateur.
# Chaque ligne : la rangée, puis 17 colonnes ('.' laisse voir la tenue). python3 scripts/dessin/armures_choix.py -> art/archives/choix/armures-choix.png
from base import art_
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image, ImageDraw, ImageFont
from pieces import hx
import lambda_ as L, armures as A
from habiller import ACCENT, ROYAUME
M = {**A.M, 'H': hx('c07c40'), 'M': hx('d4dae2'), 'X': hx('b0aca0'), 'x': hx('848074'), 'y': hx('504c44')}
HAUT_EPAULES = '20 .###.........###. '
CHOIX = {
 'A1': ('gilet', '22 .....lLL.LLH..... 23 .....#lLTLH#..... 24 .....#lLSLH#..... 25 ....#llLTLLH#.... 26 .....eeeSeee..... 27 ....#llL#LLH#....'),
 'A2': ('clouté', '22 .#lLHlLLLLLHLLH#. 23 .#eel#LMLMH#eel#. 24 .....#lLSLH#..... 25 ....#lMlSLMH#.... 26 .....eeeTeee..... 27 ....#lLl#LLH#.... 28 ....#lLl#LLH#....'),
 'A3': ('complet', HAUT_EPAULES+'21 #lLH#.......#LLH# 22 #lSl#lLLLLLH#LTL# 23 .#lLL#lLTLH#LLH#. 24 .#ll#lLSTTLH#LL#. 25 .#el#llLTLLH#lL#. 26 ..###eeeMeee###.. 27 ....#lLL#LLH#.... 32 ....#lLH#LLH#.... 33 ....#STT#TTT#.... 34 ....#elL#lLL#....'),
 'A4': ('une épaule', '20 .............###. 21 ............#LLH# 22 .....lLLLLLH#LTH# 23 .....#STLLH#eLL#. 24 ....#llSTLLH#.... 25 .#el#lllSTLH#LL#. 26 .....eeeeMee.....'),
 'B1': ('planches', '22 .....vVwVVwV..... 23 .....#VwVVw#..... 24 ....#SSTTTTT#.... 25 ....#vVwVVwV#.... 26 .....vVwVVwV..... 27 ....#wvw#VwV#....'),
 'B2': ('bouclier', HAUT_EPAULES+'21 #vVV#.......#VVV# 22 #wvv#wvVVVVv#vvV# 23 .....#vTTTV#..... 24 ....#wvTMTVV#.... 25 ....#wvSSSVv#.... 26 .....wwvvvVw.....'),
 'B3': ('lattes', '22 .....vVVVVVV..... 23 .....#wwwww#..... 24 .#vV#vVVTVVV#VV#. 25 .#ww#wwwSwww#ww#. 26 .....vVVVVVV..... 27 ....#www#www#....'),
 'B4': ('complet', HAUT_EPAULES+'21 #vVV#.......#VVV# 22 #SSS#vVwVVwV#TTT# 23 .#ee.#VwVVw#.ee#. 24 .#vV#SSTTTTT#VV#. 25 .#ww#vVwVVwV#ww#. 26 ..###wvwVVwV###.. 32 ....#vwV#VwV#.... 33 ....#SST#TTT#.... 34 ....#vwV#VwV#....'),
 'C1': ('gros pull', '21 ..#uffFFFFFFFF#.. 22 .#uffFFFFFFFFFF#. 23 .#uff#uFFFF#fFF#. 24 .#uff#SSTTT#fFF#. 25 .#uf#uffFFFF#FF#. 26 ..###uffFFFF###.. 27 ....#uffFFFF#.... 28 ....#ufufFfF#....'),
 'C2': ('poncho', '21 ..#uffFFFFFFFF#.. 22 .#uffFFFFFFFFFF#. 23 .#SSSSTTTTTTTTT#. 24 .#uffFFFFFFFFFF#. 25 .#uuffFFFFFFFFF#. 26 ..##uffFFFFFF##.. 27 ....##ufFFF##.... 28 ......##f##......'),
 'C3': ('gilet', '22 .....ufF.FFF..... 23 .....#ufTFF#..... 24 ....#uffSFFF#.... 25 ....#uffTFFF#.... 26 .....lllMLLL..... 27 ....#uff#FFF#.... 28 ....#ufu#fFf#....'),
 'C4': ('complet', HAUT_EPAULES+'21 #ffF#.......#FFF# 22 #uff#ffFFFFF#FFf# 23 .#uff#fFTFF#ffF#. 24 .#uf#ufSTTFF#FF#. 25 .#ll#uffTFFF#LL#. 26 ..###lllMLLL###.. 27 ....#uff#FFF#.... 32 ....#ufF#fFF#.... 33 ....#lll#lLL#.... 34 ....#uff#fFF#....'),
 'D1': ('plaque', '22 .....lxXXXXl..... 23 .....#xXTXX#..... 24 ....#lxSTTXl#.... 25 ....#yxxTXXX#.... 26 .....lyxxXXl.....'),
 'D2': ('dalles', HAUT_EPAULES+'21 #xXX#.......#XXX# 22 #yyy#xXXyXXX#yyy# 23 .....#yyyyy#..... 24 ....#XySTTyX#.... 25 ....#yyyyyyy#.... 26 .....xXXyXXX.....'),
 'D3': ('golem', HAUT_EPAULES+'21 #xXX#.......#XXX# 22 #yxX#yxXXXXX#XXX# 23 .#yyy#xXTXX#yyy#. 24 .#..#yxSTTXX#..#. 25 .#yx#yxxTXXX#XX#. 26 ..###yyxxxXX###.. 27 ....#yxx#XXX#.... 32 ....#yxX#XXX#.... 33 ....#yXX#XXX#.... 34 ....#yyx#xxx#....'),
 'D4': ('col de laine', '21 ..#uffFFFFFFFF#.. 22 .#uffFfFFFfFFFF#. 23 .....#yxXXX#..... 24 ....#yxSTTXX#.... 25 ....#yyxTXXX#.... 26 .....ufFfFFF.....'),
}
def T(*l, y=22): return ' '.join(f'{y+k} {r}' for k, r in enumerate(l) if r)
# Les variantes de ses deux préférées (26/12) : E = le gilet (A1), F = le clouté (A2). I = le tissu du royaume.
CHOIX.update({
 'E1': ('le gilet', CHOIX['A1'][1]),
 'E2': ('doublé laine', T('.....ulL.LHF.....', '.....#uLTHF#.....', '.....#uLSHF#.....', '....#ulLTLHF#....', '.....eeeSeee.....', '....#uff#FFF#....')),
 'E3': ('lacé en croix', T('.....lLL.LLH.....', '.....#lTLTH#.....', '.....#lLTLH#.....', '....#llSLTLH#....', '.....llLSLLH.....', '....#llS#TLH#....')),
 'E4': ('long', T('.....lLL.LLH.....', '.....#lLTLH#.....', '.....#lLSLH#.....', '....#llLTLLH#....', '.....eeeMeee.....', '....#llL#LLH#....', '....#SSS#TTT#....')),
 'E5': ('ouvert', T('.....elSITlL.....', '.....#eSITl#.....', '.....#eSITl#.....', '....#eeSITll#....', '.....eeSITll.....', '....#eeS#Tll#....')),
 'E6': ('à manches', T('.#lLHlLL.LLHLLH#.', '.#eel#lLTLH#eel#.', '.....#lLSLH#.....', '....#llLTLLH#....', '.....eeeSeee.....', '....#llL#LLH#....')),
 'E7': ('croisé', T('.....lLLLLTT.....', '.....#lLLTH#.....', '.....#lLTHH#.....', '....#llSTLHH#....', '.....eeeMeee.....', '....#llS#LLH#....')),
 'E8': ('poches, poignets', T('.....lLL.LLH.....', '.....#lLTLH#.....', '.....#lLSLH#.....', '.#SS#eeLTLee#TT#.', '.....lLLSLLH.....', '....#lle#eLH#....')),
 'F1': ('le clouté', CHOIX['A2'][1]),
 'F2': ('plein de clous', T('.#lLHlMLLLMHLLH#.', '.#eel#LLTLH#eel#.', '.....#MLSLM#.....', '....#lLLTLLH#....', '.....eMeTeMe.....', '....#lLl#LLH#....', '....#MlM#MLM#....')),
 'F3': ('sans manches', T('.....lMLLLMH.....', '.....#LLTLH#.....', '.....#MLSLM#.....', '....#lLLTLLH#....', '.....eeeMeee.....', '....#lMl#LMH#....')),
 'F4': ('bras cloutés', T('.#lLHlLLLLLHLLH#.', '.#eel#LMLMH#eel#.', '.#elM#lLSLH#MLH#.', '.#el#lMlSLMH#LL#.', '.....eeeTeee.....', '....#lLl#LLH#....', '....#lLl#LLH#....')),
 'F5': ('petites épaules', T('.###.........###.', '#LMH#.......#LMH#', '#eee#lLLLLLH#eee#', '.....#LMLMH#.....', '.....#lLSLH#.....', '....#lMlSLMH#....', '.....eeeTeee.....', '....#lLl#LLH#....', y=20)),
 'F6': ('bande au centre', T('.....lMSTTMH.....', '.....#LSTTH#.....', '.....#MSTTM#.....', '....#lLSTTLH#....', '.....eeeMeee.....', '....#lLS#TLH#....')),
 'F7': ('cuir sombre', T('.#ellelllllLllL#.', '.#SST#lMlMl#STT#.', '.....#elSlL#.....', '....#eMlSlML#....', '.....SSSTTTT.....', '....#ell#llL#....', '....#eee#lll#....')),
 'F8': ('plaque de fer', T('.#lLHlLLLLLHLLH#.', '.#eel#nmMMH#eel#.', '.....#nmTMH#.....', '....#lMnmMMH#....', '.....eeeTeee.....', '....#lLl#LLH#....', '....#lLl#LLH#....')),
})
# les deux choisies (26/12) : niveau 1, le gilet (E1) ; niveau 2, le doublé laine (E2) avec les épaules de F5
CHOIX['N1'] = CHOIX['E1']
CHOIX['N2'] = ('niveau 2', T('.###.........###.', '#LMH#.......#LMH#', '#eee#ulL.LHF#eee#', '.....#uLTHF#.....', '.....#uLSHF#.....', '....#ulLTLHF#....', '.....eeeSeee.....', '....#uff#FFF#....', y=20))
M.update({'m': hx('98a0ac'), 'n': hx('5c6270')})
def choix(nom, royaume='port'):
    im = A.sien(royaume); p = im.load(); m = {**M, **dict(zip('TS', (hx(c) for c in ACCENT[royaume].split()))), 'I': hx(ROYAUME[royaume].split()[1])}; d = CHOIX[nom][1].split()
    for y, l in zip(d[::2], d[1::2]):
        assert len(l) == 17, (nom, y, l, len(l))
        for x, a in enumerate(l, 8):
            if a != '.': p[x, int(y)] = m[a]
    return im
def planche(fichier, lignes, droite):
    Z, CW, CH, G = 7, 34, 42, 20; W, H = G+CW*5, CH*4; im = Image.new('RGBA', (W, H), hx('5a8a3c')); g = ImageDraw.Draw(im); g.rectangle((0, 0, G-1, H), fill=hx('16240f'))
    f = lambda k: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', k); T = []
    for j, (titre, noms) in enumerate(lignes):
        T.append((G/2, j*CH+20, titre, 24, '#ffd84a'))
        for i, n in enumerate(noms): im.alpha_composite(L.ombre(choix(n)), (G+i*CW+1, j*CH-5)); T.append((G+i*CW+17, j*CH+37, f'{n} {CHOIX[n][0]}', 21, 'white'))
    for j, (q, n) in enumerate(droite): im.alpha_composite(L.ombre(q), (G+4*CW+1, j*CH-5)); T.append((G+4*CW+17, j*CH+37, n, 21, '#ffd84a'))
    im = im.convert('RGB').resize((W*Z, H*Z), 0); g = ImageDraw.Draw(im)
    for x, y, t, k, c in T: g.text((x*Z, y*Z), t, font=f(k), fill=c, anchor='mm', stroke_width=3, stroke_fill='black')
    im.save(art_(fichier)); print(im.size)
if __name__ == '__main__':
    N = lambda l, a=1: [f'{l}{k}' for k in range(a, a+4)]
    planche('armures-choix.png', [(m, N(l)) for l, m in zip('ABCD', ('Cuir', 'Bois', 'Laine', 'Pierre'))], [(A.sien('port'), 'sans'), (A.sien('port', True), 'fer (toi)')])
    planche('armures-variantes.png', [('Gilet', N('E')), ('Gilet', N('E', 5)), ('Clouté', N('F')), ('Clouté', N('F', 5))],
            [(choix('E1', 'plaines'), 'E1 plaines'), (choix('E1', 'montagnes'), 'E1 montagnes'), (choix('F1', 'plaines'), 'F1 plaines'), (choix('F1', 'montagnes'), 'F1 montagnes')])
