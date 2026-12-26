"""Les trois bandes de bandits (choisi, 26/12 : B, ce qu'elles portent sur les épaules, pris là où elles vivent) ; la même couleur au pantalon.
python3 bandes.py -> art/patrons/bandes.png et bandes-marche.gif"""
import sys; sys.dont_write_bytecode = True
import os
import tenues as T, tenues8 as U, ile_tetes as I, rotations as R, lambda_ as L
from PIL import Image, ImageDraw
from protections import ecrit, gam, gens, tt, N
hx = R.hx; NOMS = {'bande_lac': 'lac du volcan', 'bande_foret': 'forêt noire', 'bande_montagne': 'petit massif'}; LOUP, TOILE = gam(T.M['p']), gam(T.M['b']); COLLIER = [hx(c) for c in ('ffe070', 'd8a030', '98681c')]
BRAISE, OS, LAINE = gam('ff9a3c e0681c 963c0c'), gam('fffaf0 e4d8c0 b0a084'), gam('ffffff f4ecdc d0c4a8')
PIECE = {      # ce qui couvre les épaules
 'bande_lac': lambda X, Y: BRAISE if (X*3+Y*5) % 11 == 0 else (gam('6c8088 6c8088 48585f'), gam('34444c 34444c 202c32'))[(X+Y) % 2],      # des écailles, et des braises
 'bande_foret': lambda X, Y: (gam('8a9a3c 687828 424e18'), gam('58682a 42501c 2a3410'), gam('b8703a 8c4c20 5a2c10'))[(X*2+Y*3) % 5 % 3],      # des feuilles
 'bande_montagne': lambda X, Y: (OS, LAINE)[(X//2+Y) % 2]}      # la longue laine blanche d'une chèvre
UNI = {'bande_lac': gam('4c5c64 38464e 242e34'), 'bande_foret': gam('5c6c2c 445020 2a3414'), 'bande_montagne': gam('ece0c8 ccbc9c 988868')}      # le pantalon
def peint(me, bande):                                      # la poitrine du chef, et son collier, ne changent pas
    chef = me == 'chef de bande'
    def sur(im, q, v, m, yt):
        p = im.load()
        for (x, y), ((nom, cote), X, Y, n, k) in q.items():
            c = None; r = n-1-Y
            if p[x, y] == N or p[x, y] in COLLIER: continue
            if nom == 'bras' and Y <= 2: c = PIECE[bande](X+5, Y)
            if nom == 'torse' and not chef and p[x, y] in LOUP: c = PIECE[bande](X, Y)
            if nom == 'jambe' and r >= 4: c = UNI[bande]
            if nom == 'jambe' and not chef and r in (2, 3): c = PIECE[bande](X+Y, Y)
            if c: p[x, y] = c[k]
        for y in range(yt+7, yt+10):                      # le haut du pantalon, là où le corps n'a pas de pièce
            for x in range(8, 25):
                if (x, y) not in q and p[x, y] in TOILE: p[x, y] = UNI[bande][TOILE.index(p[x, y])]
    return sur
def bandit(i, me, bande, dir='S', pas=0, marche=None): return U.habille(me, U.RETENUES[me], 'hors', dir, pas, marche, tete=I.dessin(gens[i], tt[i]), sur=peint(me, bande))
def lignes():
    for b in NOMS:
        l = [i for i, x in gens.items() if x.get('equipe') == b and x['role'] == 'bandit']; yield b, 'chef de bande', l[0]; yield b, 'bandit', l[2 if b == 'bande_montagne' else 1]
def planche():
    CW, CH, GA, TI = 24, 37, 30, 8; im = Image.new('RGBA', (GA+CW*8, TI+CH*6), hx('4f7c34')); g = ImageDraw.Draw(im); g.rectangle((0, 0, im.width, TI-1), fill=hx('16240f')); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f')); txt = [(GA+CW*(k+.5), TI/2, d, 15, '#ffd84a') for k, d in enumerate(U.NOMS)]
    for j, (b, me, i) in enumerate(lignes()):
        txt.append((GA/2, TI+CH*(j+.5), NOMS[b].replace(' ', '\n', 1)+'\n'+('chef' if me != 'bandit' else 'bandit'), 18, '#ffffff'))
        for k, d in enumerate(L.DIRS): im.alpha_composite(bandit(i, me, b, d).crop((4, 2, 28, 38)), (GA+CW*k, TI+CH*j))
        if j % 2: g.rectangle((GA, TI+CH*(j+1)-1, im.width, TI+CH*(j+1)-1), fill=hx('5a8a3c'))
    im = ecrit(im, txt, 6); im.save(os.path.join(L.D, 'bandes.png')); print(im.size)
def anime():
    CW, CH, Z, f = 26, 37, 6, []
    for i in range(8):
        im = Image.new('RGBA', (CW*8, CH*6), hx('4f7c34'))
        for j, (b, me, h) in enumerate(lignes()):
            for d, dd in enumerate(L.DIRS): im.alpha_composite(bandit(h, me, b, dd, i, 'V1').crop((3, 3, 29, 39)), (CW*d, CH*j))
        f.append(im.convert('RGB').resize((im.width*Z, im.height*Z), 0))
    pal = f[0].quantize(255, dither=0); f = [x.quantize(palette=pal, dither=0) for x in f]; f[0].save(os.path.join(L.D, 'bandes-marche.gif'), save_all=True, append_images=f[1:], duration=80, loop=0)
if __name__ == '__main__': planche(); anime()
