# Une seule armure pour tous : comment y voir le royaume ? Trois façons (manches, tabard, foulard), de face, de dos, de côté.
# python3 scripts/dessin/armure.py -> art/patrons/armure.png
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image, ImageDraw, ImageFont
from pieces import hx
import lambda_ as L
from habiller import ROYAUME, POIL, PEAU
FER = [hx(c) for c in ('dfe3e8', 'a4aab2', '6c727c')]
TERNE = {'vert': '7c8450 5c643a 3a4024', 'brun': '9a7450 74543a 4a3422', 'gris': '8c8a86 6a6864 444240'}
N = hx('000000')
def perso(d, tissu, facon=None, poil='brun', peau='rose'):
    L.rendu('A'); T = L.TONS
    # le corps se dessine avec trois tons repères, pour savoir quels pixels sont de l'habit
    T['habit'] = R = [(1, 255, 1, 255), (2, 255, 2, 255), (3, 255, 3, 255)]
    T['peau'] = [hx(c) for c in PEAU[peau].split()]; T['poil'] = [hx(c) for c in POIL[poil].split()]
    if peau != 'rose': T['main'] = [T['peau'][0], T['peau'][2], T['peau'][2]]
    im = L.perso('2', d); p = im.load(); t = [hx(c) for c in tissu.split()]
    hab = {(x, y): R.index(p[x, y]) for y in range(40) for x in range(32) if p[x, y] in R}
    haut = min(y for _, y in hab); bas = max(y for _, y in hab)
    # le torse : les pixels d'habit reliés au milieu du corps (les manches sont séparées par un trait noir)
    g = min((q for q in hab if q[1] >= bas-1), key=lambda q: abs(q[0]-16)); torse, pile = set(), [g]
    while pile:
        q = pile.pop()
        if q in torse or q not in hab: continue
        torse.add(q); pile += [(q[0]+a, q[1]+b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    if len(torse) > .8*len(hab): torse = {q for q in hab if 13 <= q[0] <= 19}
    for q, k in hab.items(): p[q] = (FER if facon and (q in torse or facon != 'manches') else t)[k]
    if facon and facon != 'manches':
        cote = d in 'EO'; xs = [x for x, _ in torse]; a, b = min(xs), max(xs)
        if facon == 'tabard':
            for q in torse:
                if cote or a+1 <= q[0] <= b-1: p[q] = t[hab[q]]
            for y in range(bas+1, bas+5):
                for x in range(a+1, b): p[x, y] = N if y == bas+4 or x in (a+1, b-1) and y > bas+1 else t[2 if x < (a+b)//2-1 else 1 if x < b-2 else 0]
        else:
            for q in hab:
                if q[1] <= haut+2 and (q in torse or a-1 <= q[0] <= b+1): p[q] = t[hab[q]]
            for k in range(3):
                x = b-2; p[x, haut+3+k] = t[0]; p[x-1, haut+3+k] = t[2 if k == 2 else 1]
    return im
ROY = ['plaines', 'port', 'montagnes']; TETES = [dict(poil='roux'), dict(poil='blond', peau='mate'), dict(poil='noir')]
LIGNES = [(f'{l}. {n}', [(f'{r}' if d == 'S' else 'de dos' if d == 'N' else 'de côté', dict(d=d, tissu=ROYAUME[r], facon=f, **q)) for r, q in zip(ROY, TETES) for d in 'SNE']) for l, n, f in
          (('A', "L'armure par-dessus les habits : les manches", 'manches'), ('B', 'Un tabard par-dessus l\'armure', 'tabard'), ('C', 'Un foulard', 'foulard'))]
LIGNES.append(('Les autres : pas de couleur de royaume', [('paysan', dict(d='S', tissu=TERNE['vert'], poil='roux')), ('paysan', dict(d='S', tissu=TERNE['brun'], poil='blond')), ('paysan', dict(d='S', tissu=TERNE['gris'], poil='noir', peau='mate')), ('bandit', dict(d='S', tissu=TERNE['brun'], poil='noir')), ('+ armure', dict(d='S', tissu=TERNE['brun'], facon='manches', poil='noir')), ('intendant', dict(d='S', tissu=ROYAUME['plaines'], poil='gris'))]))
if __name__ == '__main__':
    Z, CW, CH, TI = 4, 34, 42, 9; W, H = CW*9, (CH+TI)*4; im = Image.new('RGBA', (W, H), hx('3a7a2c')); g = ImageDraw.Draw(im)
    for j, (_, l) in enumerate(LIGNES):
        g.rectangle((0, j*(CH+TI), W, j*(CH+TI)+TI-1), fill=hx('16240f'))
        for i, (_, q) in enumerate(l): im.alpha_composite(L.ombre(perso(**q)), (i*CW+1, j*(CH+TI)+TI-3))
    im = im.convert('RGB').resize((W*Z, H*Z), 0); g = ImageDraw.Draw(im); f = lambda k: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', k)
    for j, (t, l) in enumerate(LIGNES):
        y = j*(CH+TI)*Z; g.text((12, y+TI*Z//2), t, font=f(21), fill='#ffd84a', anchor='lm')
        for i, (n, _) in enumerate(l): g.text(((i*CW+17)*Z, y+(TI+CH)*Z-12), n, font=f(16), fill='white', anchor='mm', stroke_width=3, stroke_fill='black')
    im.save(os.path.join(L.D, 'armure.png')); print(im.size)
