"""Les trois bandes de bandits, à reconnaître entre elles (26/12) : quatre idées sur la même tenue (Ba3b, Cb2b), à choisir.
python3 propositions.py -> art/patrons/bandes-2.png"""
import sys; sys.dont_write_bytecode = True
import json, os
import tenues8 as U, ile_tetes as I, rotations as R, lambda_ as L
from PIL import Image, ImageDraw
from protections import ecrit, gam, gens, tt, N
hx = R.hx; NOMS = {'bande_lac': 'lac du volcan', 'bande_foret': 'forêt noire', 'bande_montagne': 'petit massif'}
OMBRE = gam('4a4650 322e38 1e1a22'); OS = gam('fffaf0 e4d8c0 b0a084')
TISSU = {'bande_lac': gam('ff9a3c e0681c 963c0c'), 'bande_foret': OS, 'bande_montagne': gam('f078b0 c84c88 802858')}      # la lave ; l'os ; la bruyère
def fourrure(me, nom, X, Y, v): return nom == 'bras' and Y <= 2 or nom == 'torse' and (Y <= 1 or me == 'chef de bande' and Y <= 3 or me == 'bandit' and Y == 2 and X % 2 == 0)
MATIERE = {      # ce qu'ils portent sur les épaules, pris là où ils vivent
 'bande_lac': lambda X, Y: gam('ff9a3c e0681c 963c0c') if (X*3+Y*5) % 11 == 0 else (gam('6c8088 6c8088 48585f'), gam('34444c 34444c 202c32'))[(X+Y) % 2],      # des écailles, et des braises
 'bande_foret': lambda X, Y: (gam('8a9a3c 687828 424e18'), gam('58682a 42501c 2a3410'), gam('b8703a 8c4c20 5a2c10'))[(X*2+Y*3) % 5 % 3],      # des feuilles
 'bande_montagne': lambda X, Y: (OS, gam('ffffff f4ecdc d0c4a8'))[(X//2+Y) % 2]}      # la longue laine blanche d'une chèvre
DEUX = {'bande_lac': ('46424c 2e2a34 1c1820', 'ff9a3c e0681c 963c0c'), 'bande_foret': ('6a7048 4c5030 30341c', 'fffaf0 e4d8c0 b0a084'), 'bande_montagne': ('8c5070 683650 40202f', 'f0d8a0 d0b070 94784a')}      # la tunique, les bords
MARQUE = {'bande_lac': ('..o..', '.oo..', '.oyo.', '.oyo.'), 'bande_foret': ('w...w', 'w.w.w', '.www.', '..w..'), 'bande_montagne': ('.w...', 'wgw.w', 'gggwg', 'ggggg')}      # une flamme, des bois de cerf, deux sommets enneigés
def peint(sorte, me, bande):
    def sur(im, q, v, m, yt):
        p = im.load(); mil = 0 if v in ('S', 'N') else None
        for (x, y), ((nom, cote), X, Y, n, k) in q.items():
            c = None; r = n-1-Y
            if sorte == 'A' and (nom == 'torse' and Y in (5, 6) or nom == 'bras' and r == 1): c = TISSU[bande]
            if sorte == 'B' and fourrure(me, nom, X, Y, v) and p[x, y] not in (hx('ffe070'), hx('d8a030'), hx('98681c')): c = MATIERE[bande](X+(5 if nom == 'bras' else 0), Y)
            if sorte == 'C':
                a, b = map(gam, DEUX[bande])
                if nom == 'torse' and not fourrure(me, nom, X, Y, v): c = b if Y in (5, 7) else a
                if nom == 'bras' and r < 2: c = b if r == 0 else a
            if sorte == 'D' and mil == 0 and nom == 'torse' and 1 <= Y <= 4 and abs(X) <= 2:
                l = MARQUE[bande][Y-1][X+2]; c = {'.': OMBRE, 'o': TISSU['bande_lac'], 'y': gam('ffe070 ffe070 ffe070'), 'w': gam('fffaf0 fffaf0 e4d8c0'), 'g': gam('8c94a0 7c8492 666e7a')}[l]
            if c: p[x, y] = c[k]
    return sur
def bandit(i, me, bande, sorte, dir='S', pas=0, marche=None): return U.habille(me, 1, 'hors', dir, pas, marche, tete=I.dessin(gens[i], tt[i]), sur=peint(sorte, me, bande))
def bandes():
    CW, CH, GA, TI = 23, 35, 38, 9; W = GA+3*(4*CW+3); im = Image.new('RGBA', (W, TI+CH*4), hx('5a8a3c')); g = ImageDraw.Draw(im); g.rectangle((0, 0, W, TI-1), fill=hx('16240f')); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f')); txt = []
    for j, (s, nom) in enumerate([('A', 'une écharpe à la taille,\nun brassard'), ('B', 'ce qu\'ils portent\nsur les épaules'), ('C', 'deux couleurs,\ncomme un royaume'), ('D', 'une marque peinte\nsur la poitrine')]):
        txt.append((GA/2, TI+CH*(j+.5), s+'\n'+nom, 14, '#ffffff'))
        for a, b in enumerate(NOMS):
            x0 = GA+a*(4*CW+3); g.rectangle((x0, TI+CH*j, x0+4*CW-1, TI+CH*(j+1)-2), fill=hx('4f7c34')); l = [i for i, x in gens.items() if x.get('equipe') == b and x['role'] == 'bandit']
            if j == 0: txt.append((x0+2*CW, TI/2, NOMS[b], 22, '#ffd84a'))
            for n, (me, d) in enumerate([('chef de bande', 'S'), ('bandit', 'S'), ('bandit', 'S'), ('bandit', 'N')]): im.alpha_composite(bandit(l[n], me, b, s, d).crop((5, 4, 27, 38)), (x0+CW*n, TI+CH*j))
    im = ecrit(im, txt, 5); im.save(os.path.join(L.D, 'bandes-2.png')); print(im.size)
if __name__ == '__main__': bandes()
