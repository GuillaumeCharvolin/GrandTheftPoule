# Le garde en uniforme (tenues a et b d'armure.py), puis des détails d'armure posés par-dessus : la tenue reste visible dessous, l'uniforme
# dit donc toujours qui est garde. Les mêmes pièces vont sur n'importe quelle tenue. python3 scripts/dessin/garde.py -> art/archives/patrons/garde.png
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]      # archivé : lit les scripts du dossier d'au-dessus
from base import art_
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image, ImageDraw, ImageFont
from pieces import hx
import lambda_ as L, armure
from habiller import ROYAUME, PEAU, POIL
PIECES = {
 'epaules': (20, '''
......##...........##......
.....#mMM#.......#MMW#.....
.....#ggG#.......#GGG#.....'''),
 'brassards': (24, '''
......#nmM.......mMM#......
......#nm.........MM#......'''),
 'plastron': (21, '''
...........nmMMM...........
...........nmGMW...........
...........nGGGM...........
...........nmGMM...........
..........nnmmMMM..........'''),
 'cuir': (21, '''
...........elLLL...........
...........eMlLM...........
...........elLLL...........
...........eMlLM...........
..........eelllLL..........'''),
 'jambes': (32, '''
.........#hgG#GGG#.........
.........#nmM#mMW#.........
.........#nmM#mMM#.........'''),
}
def garde(tenue, royaume='plaines', pieces=(), tissu=None, poil='brun', peau='rose'):
    if tenue == 'paysan':
        L.rendu('A'); T = L.TONS; T['habit'] = [hx(c) for c in tissu.split()]; T['poil'] = [hx(c) for c in POIL[poil].split()]; T['peau'] = [hx(c) for c in PEAU[peau].split()]
        im = L.perso('2', 'S')
    else: im = armure.perso('garde, sans : '+tenue, royaume, poil, peau)
    p = im.load()
    for n in pieces:
        y0, d = PIECES[n]
        for y, l in enumerate(d.split(), y0):
            assert len(l) == 27, (n, l, len(l))
            if n in ('plastron', 'cuir') and tenue == 'b' and y == 21: continue      # le foulard passe par-dessus
            for x, a in enumerate(l):
                if a != '.': p[x+3, y] = armure.TON[a]
    return im
E, B, P, C, J = 'epaules', 'brassards', 'plastron', 'cuir', 'jambes'; TOUT = (P, E, B, J)
COL = [('sans armure', ()), ('+ épaules', (E,)), ('+ plastron', (P,)), ('+ cuir', (C, E)), ('+ tout', TOUT)]
VERT, BRUN, GRIS = '7c8450 5c643a 3a4024', '9a7450 74543a 4a3422', '8c8a86 6a6864 444240'
if __name__ == '__main__':
    lignes = [('garde a', [garde('a', pieces=q) for _, q in COL]+[garde('a', 'port', TOUT, poil='blond', peau='mate'), garde('a', 'montagnes', TOUT, poil='roux', peau='claire')]),
              ('garde b', [garde('b', pieces=q) for _, q in COL]+[garde('b', 'port', TOUT, poil='blond', peau='mate'), garde('b', 'montagnes', TOUT, poil='roux', peau='claire')]),
              ('paysan', [garde('paysan', tissu=VERT, pieces=q, poil='noir') for _, q in COL]+[garde('paysan', tissu=BRUN, pieces=TOUT, poil='blond'), garde('paysan', tissu=GRIS, pieces=TOUT, poil='roux')])]
    Z, CW, CH, TI, G = 6, 34, 38, 8, 20; W, H = G+CW*7, CH*3+TI; im = Image.new('RGBA', (W, H), hx('3a7a2c')); g = ImageDraw.Draw(im)
    g.rectangle((0, 0, W, TI-1), fill=hx('16240f')); g.rectangle((0, 0, G-1, H), fill=hx('16240f'))
    for j, (_, l) in enumerate(lignes):
        for i, q in enumerate(l): im.alpha_composite(L.ombre(q), (G+i*CW+1, TI+j*CH-2))
    im = im.convert('RGB').resize((W*Z, H*Z), 0); g = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    for i, n in enumerate([c for c, _ in COL]+['tout, port', 'tout, mont.']): g.text(((G+i*CW+17)*Z, TI*Z//2), n, font=f, fill='#ffd84a', anchor='mm')
    for j, (n, _) in enumerate(lignes): g.text((G*Z//2, (TI+j*CH+20)*Z), n, font=f, fill='#ffd84a', anchor='mm')
    im.save(art_('garde.png')); print(im.size)
