# Les trois armures (bois et cuir, pierre et laine, fer) sur le garde DESSINÉ PAR L'UTILISATEUR (art/patrons/rendus/2-gardes.png : la référence).
# Le fer et la tenue sont ses pixels, tels quels ; le bois et la pierre se posent au même endroit. S T = l'accent du royaume (sombre, clair).
# python3 scripts/dessin/armures.py -> art/gens/armures.png
from base import RENDUS, art_
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image, ImageDraw, ImageFont
from pieces import hx
import lambda_ as L
from habiller import ACCENT, POIL
SIEN = Image.open(os.path.join(RENDUS, '2-gardes.png')).convert('RGBA')
RANG = {'montagnes': 0, 'port': 1, 'plaines': 2}; HAUT = ((0, 31, 61), (2, 33, 63))   # le haut de chaque tête sur sa planche
def sien(royaume, fer=False):
    """Son garde dans une case de 32 x 40, centré en x=16, la tête en haut à y=9."""
    y, x = HAUT[fer][RANG[royaume]], 32 if fer else 0
    im = Image.new('RGBA', (32, 40)); im.paste(SIEN.crop((x, y, x+17, y+28)), (8, 9))
    return recolore(im, '2eea83 25bc69', ACCENT['port']) if royaume == 'port' else im      # son vert menthe devient un vrai cyan (choisi le 26/12)
M = {k: hx(v) for k, v in {'#': '000000', 'V': 'dcae68', 'v': 'b0803c', 'w': '744c1c', 'L': '9a5c2c', 'l': '6c3c18', 'e': '40220c',
     'X': 'aca698', 'x': '7e786c', 'y': '4c483e', 'F': 'fff6e4', 'f': 'dccdb0', 'u': 'a4927a'}.items()}
ARMURES = {'bois': '''
#vVV#.......#VVV#
#wSv#wvvTVVV#vTV#
.#lLL#vSSTV#LLL#.
.#el#wwvSvVV#LL#.
.#..#eellLLL#..#.
..###wvvvVVV###..
.................
.................
.................
.................
.................
....#wvV#vVV#....
....#STT#TTT#....
....#wwv#wvV#....''', 'pierre': '''
#xXX#.......#XXX#
#ySX#yxxTXXX#xTX#
.#ufF#xSSTX#fFF#.
.#yx#yyxSxXX#XX#.
.#uf#yyxxXyX#FF#.
..###ufFfFFF###..
.................
.................
.................
.................
.................
....#ufF#fFF#....
....#ySX#xTX#....
....#yxx#xXX#....'''}
def pose(im, nom, accent):
    """accent : les deux couleurs du royaume, ou rien (un simple habitant : la matière nue)."""
    p = im.load(); m = {**M, **dict(zip('TS', (hx(c) for c in accent.split())))} if accent else {**M, 'T': M['V' if nom == 'bois' else 'X'], 'S': M['v' if nom == 'bois' else 'x']}
    for y, l in enumerate(('.##...........##. '+ARMURES[nom]).split(), 20):
        assert len(l) == 17, (nom, y, l, len(l))
        for x, a in enumerate(l, 8):
            if a != '.': p[x, y] = m[a]
    return im
def fer_nu(im):
    a, b = sien('plaines'), sien('plaines', True); p = im.load(); acier = {hx('ffdc30'): hx('d4dae2'), hx('f0a008'): hx('98a0ac')}
    for y in range(20, 40):
        for x in range(32):
            c = b.getpixel((x, y))
            if c != a.getpixel((x, y)) and c[3]: p[x, y] = acier.get(c, c)
    return im
def paysan(): L.rendu('A'); L.TONS['habit'] = [hx(c) for c in ('9a7450', '74543a', '4a3422')]; L.TONS['poil'] = [hx(c) for c in POIL['brun'].split()]; return L.perso('2', 'S')
def recolore(im, de, vers):
    t = {hx(a): hx(b) for a, b in zip(de.split(), vers.split())}; q = im.load()
    for y in range(im.height):
        for x in range(im.width): q[x, y] = t.get(q[x, y], q[x, y])
    return im
if __name__ == '__main__':
    N = {'plaines': 'Plaines', 'port': 'Port', 'montagnes': 'Montagnes'}
    lignes = [(N[r], [sien(r), pose(sien(r), 'bois', ACCENT[r]), pose(sien(r), 'pierre', ACCENT[r]), sien(r, True)]) for r in N]
    lignes.append(('Habitant', [paysan(), pose(paysan(), 'bois', None), pose(paysan(), 'pierre', None), fer_nu(paysan())]))
    Z, CW, CH, TI, G = 7, 34, 34, 8, 26; W, H = G+CW*4, CH*4+TI; im = Image.new('RGBA', (W, H), hx('5a8a3c')); g = ImageDraw.Draw(im)
    g.rectangle((0, 0, W, TI-1), fill=hx('16240f')); g.rectangle((0, 0, G-1, H), fill=hx('16240f'))
    for j, (_, l) in enumerate(lignes):
        for i, q in enumerate(l): im.alpha_composite(L.ombre(q), (G+i*CW+1, TI+j*CH-5))
    im = im.convert('RGB').resize((W*Z, H*Z), 0); g = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 23)
    for i, n in enumerate(['sans (toi)', 'bois, cuir', 'pierre, laine', 'fer (toi)']): g.text(((G+i*CW+17)*Z, TI*Z//2), n, font=f, fill='#ffd84a', anchor='mm')
    for j, (n, _) in enumerate(lignes): g.text((G*Z//2, (TI+j*CH+18)*Z), n, font=f, fill='#ffd84a', anchor='mm')
    im.save(art_('armures.png')); print(im.size)
