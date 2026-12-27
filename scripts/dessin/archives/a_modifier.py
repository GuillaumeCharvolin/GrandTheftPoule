# La planche que l'utilisateur retouche : un pixel = un pixel, fond transparent, cases de 32 x 40, sans ombre au sol.
# Ne jamais écraser sa version : elle va dans art/patrons/rendus/. python3 scripts/dessin/a_modifier.py -> art/archives/patrons/garde-a-modifier.png
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]      # archivé : lit les scripts du dossier d'au-dessus
from base import art_
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image
from pieces import hx
import lambda_ as L, armure, garde as G
from habiller import ROYAUME
def seule():
    """Les pièces d'armure seules, sans personne."""
    im = Image.new('RGBA', (32, 40)); p = im.load()
    for n in G.TOUT:
        y0, d = G.PIECES[n]
        for y, l in enumerate(d.split(), y0):
            for x, a in enumerate(l):
                if a != '.': p[x+3, y] = armure.TON[a]
    return im
def nu(d): L.rendu('A'); return L.perso('2', d)
CASES = [[G.garde('b'), G.garde('b', pieces=G.TOUT), G.garde('a'), G.garde('a', pieces=G.TOUT)], [nu('S'), nu('E'), nu('N'), seule()]]
if __name__ == '__main__':
    im = Image.new('RGBA', (32*4, 40*2+8))
    for j, l in enumerate(CASES):
        for i, q in enumerate(l): im.paste(q, (i*32, j*40))
    r = [[hx('000000'), hx('ffffff')]]+[[armure.TON[a] for a in g] for g in ('Mmn', 'Ggh', 'Lle', 'Ttu', 'Kk')]+[[hx(c) for c in ROYAUME[k].split()] for k in ('plaines', 'port', 'montagnes')]+[[hx(c) for c in ('ffb888', 'e89a6c', 'a86440')], [hx(c) for c in ('7a4420', '54290f', '321607')]]
    x = 2
    for g in r:
        for c in g: im.paste(c, (x, 82, x+3, 86)); x += 3
        x += 1
    print(im.size, x); p = art_('garde-a-modifier.png'); im.save(p)
    f = Image.new('RGBA', im.size, hx('3a7a2c')); f.alpha_composite(im); f.convert('RGB').resize((im.width*8, im.height*8), 0).save(sys.argv[1]) if len(sys.argv) > 1 else None
