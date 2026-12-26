"""Deux planches à choisir (26/12) : des armures plus légères, posées sur les tenues ; les trois bandes de bandits, à reconnaître entre elles.
python3 propositions.py -> art/patrons/armures-legeres.png et bandes.png"""
import sys; sys.dont_write_bytecode = True
import json, os
from PIL import Image, ImageDraw, ImageFont
import lambda_ as L, tenues as T, tenues8 as U, equipement as Q, ile_tetes as I, rotations as R
from habiller import ROYAUME, ACCENT
hx = R.hx; N = (0, 0, 0, 255); F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
gens, tt = I.gens(), json.load(open(I.FIC)); gens = {x['id']: x for x in gens}
tete = lambda i: I.dessin(gens[i], tt[i])
# --- les armures : des pièces, jamais le torse entier ; la matière dit le niveau
MAT = {1: ('c07c40 9a5c2c 6c3c18', '9a5c2c 6c3c18 40220c'), 2: ('9a5c2c 6c3c18 40220c', 'd4dae2 98a0ac 5c6270'), 3: ('e4e8ee a8b0bc 5c6270', None)}      # la pièce, le détail (3 : la deuxième couleur du royaume)
def armure(im, sorte, niv, royaume):
    im = im.copy(); L.rendu('A'); L.perso('2', 'S', epaules=True, nu=True); D = L.DERNIER; q, yt = D['q'], D['yt']; b = Image.new('RGBA', im.size); p = im.load(); A, B = [[hx(c) for c in s.split()] if s else None for s in MAT[niv]]; B = B or [hx(c) for c in (ACCENT[royaume]+' '+ACCENT[royaume].split()[1]).split()]
    ep = {xy: z for xy, z in q.items() if z[0][0] == 'epaule' and (sorte != 'C' or xy[0] > 16)}
    if sorte in 'AC' or sorte == 'B' and niv == 3:        # les épaulières, avec leur trait noir au dehors
        for (x, y), z in ep.items():
            for w in ((x+1, y), (x-1, y), (x, y-1), (x, y+1)):
                if w not in ep and (p[w][3] == 0): p[w] = N
        for (x, y), z in ep.items(): p[x, y] = (A if z[2] == 0 else B)[z[4]]
    L.perso('2', 'S', nu=True); q = L.DERNIER['q']
    for (x, y), ((nom, cote), X, Y, n, k) in q.items():
        b = n-1-Y; cc = x > 16
        if nom == 'bras' and b < 2 and (sorte != 'C' or cc): p[x, y] = (B if b == 1 and niv > 1 else A)[k]
        if nom == 'jambe' and niv == 3 and sorte == 'A' and b in (1, 2, 3): p[x, y] = (B if b == 3 else A)[k]
        if nom == 'torse' and sorte == 'B' and 1 <= Y <= 3 and abs(X) <= (2 if Y < 3 else 1): p[x, y] = (B if niv > 1 and (X, Y) in ((0, 2), (-2, 1), (2, 1)) else A)[0 if X > 0 and Y == 1 else k]
        if nom == 'torse' and sorte == 'C' and 0 <= Y <= 4 and X in (3-Y, 2-Y): p[x, y] = (B if niv > 1 and Y % 2 else A)[k]
    return im
def ecrit(im, txt, Z):
    im = im.convert('RGB').resize((im.width*Z, im.height*Z), 0); g = ImageDraw.Draw(im)
    for x, y, s, c, f in txt: g.multiline_text((x*Z, y*Z), s, font=ImageFont.truetype(F, c), fill=f, anchor='mm', align='center')
    return im
def armures():
    qui = [('garde', 'plaines', None), ('capitaine', 'port', None), ('chevalier', 'montagnes', None)]; CW, CH, GA, TI = 23, 35, 32, 9; W = GA+3*(4*CW+3); im = Image.new('RGBA', (W, TI*2+CH*4), hx('5a8a3c')); g = ImageDraw.Draw(im); g.rectangle((0, 0, W, TI*2-1), fill=hx('16240f')); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f')); txt = []
    for j, s in enumerate(["aujourd'hui", 'A\népaules, bras,\njambes', 'B\npetit plastron\net bras', 'C\nun seul côté,\nune sangle']): txt.append((GA/2, TI*2+CH*(j+.5), s, 18, '#ffffff'))
    for a, (me, r, _) in enumerate(qui):
        x0 = GA+a*(4*CW+3); txt.append((x0+2*CW, TI/2, me, 24, '#ffd84a')); i = next(i for i, x in sorted(gens.items(), key=lambda c: U.COURTES.index(tt[c[0]]['coupe']) if tt[c[0]]['coupe'] in U.COURTES else 99) if x['role'] == me and x['royaume'] == r); t = tete(i)
        for n in range(4):
            txt.append((x0+CW*(n+.5), TI*1.5, ['sans', 'niveau 1', 'niveau 2', 'niveau 3'][n], 15, '#ffffff'))
            for j in range(4):
                if n == 0: g.rectangle((x0, TI*2+CH*j, x0+4*CW-1, TI*2+CH*(j+1)-2), fill=hx('4f7c34'))
                if j == 0 or me == 'garde' and n == 0: L.rendu('A'); k = Q.garde(r, n, 'S', peau=t.get('peau', 'claire')); place = L.DERNIER['tete']; k = R.peindre(k, 'S', place=place, **t) if me == 'garde' or n else U.habille(me, 0, r, 'S', tete=t)
                else:
                    if me == 'garde': L.rendu('A'); k = Q.garde(r, 0, 'S', peau=t.get('peau', 'claire')); place = L.DERNIER['tete']; k = R.peindre(k, 'S', place=place, **t)
                    else: k = U.habille(me, 0, r, 'S', tete=t)
                    if n: k = armure(k, 'ABC'[j-1], n, r)
                im.alpha_composite(k.crop((5, 4, 27, 38)), (x0+CW*n, TI*2+CH*j))
    im = ecrit(im, txt, 5); im.save(os.path.join(L.D, 'armures-legeres.png')); print(im.size)
# --- les bandes : leur couleur (la tunique) et leur fourrure, chacune tirée de l'endroit où elles vivent
BANDES = {'bande_lac': ('lac du volcan', 'd8701c a04c10 602a08', '6a6470 48444e 2c2830', '58505c 3c3640 241f28'),      # la lave ; la cendre
          'bande_foret': ('forêt noire', '3c3c4a 282834 181820', 'd0ccc4 a4a098 74706c', '94623a 6c4424 422814'),       # le noir des arbres ; le loup
          'bande_montagne': ('petit massif', '3aa898 1f7468 0e443e', 'ffffff e6e6ea b4b4c0', 'e4d8c0 b8a888 7c6c50')}      # le cuivre vert des rochers ; la chèvre blanche
def bandit(i, me, bande, couleur, fourrure, dir='S'):
    _, c, p, e = BANDES[bande]; sauf = dict(T.M), ROYAUME['hors']
    if couleur: T.M['n'] = c; ROYAUME['hors'] = c
    if fourrure: T.M['p'] = p; T.M['e'] = e
    im = U.habille(me, 0, 'hors', dir, tete=tete(i)); T.M.clear(); T.M.update(sauf[0]); ROYAUME['hors'] = sauf[1]; return im
def bandes():
    CW, CH, GA, TI = 23, 35, 30, 9; W = GA+3*(4*CW+3); im = Image.new('RGBA', (W, TI+CH*3), hx('5a8a3c')); g = ImageDraw.Draw(im); g.rectangle((0, 0, W, TI-1), fill=hx('16240f')); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f')); txt = []
    for a, s in enumerate(['A  la couleur de la tunique', 'B  la fourrure', 'C  les deux']): txt.append((GA+a*(4*CW+3)+2*CW, TI/2, s, 22, '#ffd84a'))
    for j, b in enumerate(BANDES):
        l = [i for i, x in gens.items() if x.get('equipe') == b and x['role'] == 'bandit']; txt.append((GA/2, TI+CH*(j+.5), BANDES[b][0].replace(' ', '\n', 1), 22, '#ffffff')); assert len(l) == 4, l
        for a, (c, f) in enumerate([(1, 0), (0, 1), (1, 1)]):
            x0 = GA+a*(4*CW+3); g.rectangle((x0, TI+CH*j, x0+4*CW-1, TI+CH*(j+1)-2), fill=hx('4f7c34'))
            for n, (me, d) in enumerate([('chef de bande', 'S'), ('bandit', 'S'), ('bandit', 'S'), ('bandit', 'N')]): im.alpha_composite(bandit(l[n], me, b, c, f, d).crop((5, 4, 27, 38)), (x0+CW*n, TI+CH*j))
    im = ecrit(im, txt, 5); im.save(os.path.join(L.D, 'bandes.png')); print(im.size)
if __name__ == '__main__': armures(); bandes()
