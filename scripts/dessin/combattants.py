"""Tous ceux qui se battent, sans protections puis aux trois niveaux (26/12) : python3 combattants.py -> art/patrons/combattants.png et combattants-marche.gif
Qui : ceux qui portent une épée dans le jeu (capacites.epee : la garde et le capitaine, les chevaliers et le roi, les bandits et leurs chefs)."""
import sys; sys.dont_write_bytecode = True
import os
import lambda_ as L, protections as P, bandes as B, tenues8 as U, ile_tetes as I
from PIL import Image, ImageDraw
hx = P.hx; ROYAUMES = ('plaines', 'port', 'montagnes'); BANDES = tuple(B.NOMS); NIV = ('sans', '1', '2', '3')
def bandit(me, bande, dir, niv, pas=0, marche=None, qui=None, sac=0):
    """les mêmes protections que les autres ; mais ce qui couvre l'épaule reste à la bande : on la reconnaît toujours"""
    i = qui or next(i for b, m, i in B.lignes() if b == bande and m == me); une, deux = B.peint(me, bande), P.pose(niv, sac, 'hors', dir, pas, marche)
    def sur(im, *a):
        une(im, *a); deux(im, *a)
        if niv:
            p = im.load()
            for (x, y), z in L.DERNIER['q'].items():
                if z[0][0] == 'epaule' and p[x, y] != P.N: p[x, y] = B.PIECE[bande](z[1]+5, z[2])[z[4]]
    im = U.habille(me, U.RETENUES[me], 'hors', dir, pas, marche, tete=I.dessin(P.gens[i], P.tt[i]), sur=sur)
    if sac: import sacs; L.rendu('A'); L.perso('2', dir, pas, marche, nu=True); D = L.DERNIER; sacs.pose(im, sac, dict(D['q']), D['v'], D['m'], D['yt'], True)
    return im
LIGNES = [('roi', ROYAUMES), ('capitaine', ROYAUMES), ('chevalier', ROYAUMES), ('garde', ROYAUMES), ('chef de bande', BANDES), ('bandit', BANDES)]
def un(me, ou, dir, niv, pas=0, marche=None): return bandit(me, ou, dir, niv, pas, marche) if ou in B.NOMS else P.porte(me, ou, dir, niv, 0, pas, marche)
def planche():
    CW, CH, GA, TI = 25, 38, 30, 14; im = Image.new('RGBA', (GA+CW*12, TI*2+CH*6), hx('4f7c34')); g = ImageDraw.Draw(im); txt = []; g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f')); y = 0
    for j, (me, ous) in enumerate(LIGNES):
        if j in (0, 4):
            g.rectangle((0, y, im.width, y+TI-1), fill=hx('16240f'))
            for a, ou in enumerate(ous):
                txt.append((GA+CW*(4*a+2), y+4, B.NOMS.get(ou, ou), 18, '#ffffff')); txt += [(GA+CW*(4*a+k+.5), y+10, n, 15, '#ffd84a') for k, n in enumerate(NIV)]
            y += TI
        txt.append((GA/2, y+CH/2, me.replace(' ', '\n', 1), 17, '#ffffff'))
        for a, ou in enumerate(ous):
            for k in range(4): im.alpha_composite(un(me, ou, 'S', k).crop((3, 1, 28, 39)), (GA+CW*(4*a+k), y))
        g.rectangle((GA, y+CH-1, im.width, y+CH-1), fill=hx('5a8a3c')); y += CH
    for a in (1, 2): g.rectangle((GA+CW*4*a-1, 0, GA+CW*4*a, im.height), fill=hx('16240f'))
    im = P.ecrit(im, txt, 6); im.save(os.path.join(L.D, 'combattants.png')); print(im.size)
def anime():
    """en marche, un royaume ou une bande par métier : les quatre niveaux, de côté, de dos et de trois quarts"""
    CW, CH, Z, f = 26, 38, 4, []; qui = [('roi', 'plaines'), ('capitaine', 'port'), ('chevalier', 'montagnes'), ('garde', 'plaines'), ('chef de bande', 'bande_foret'), ('bandit', 'bande_lac')]
    for i in range(8):
        im = Image.new('RGBA', (CW*12, CH*6), hx('4f7c34'))
        for j, (me, ou) in enumerate(qui):
            for a, d in enumerate(('SE', 'O', 'N')):
                for k in range(4): im.alpha_composite(un(me, ou, d, k, i, 'V1').crop((3, 2, 29, 40)), (CW*(4*a+k), CH*j))
        f.append(im.convert('RGB').resize((im.width*Z, im.height*Z), 0))
    pal = f[0].quantize(255, dither=0); g = [x.quantize(palette=pal, dither=0) for x in f]; g[0].save(os.path.join(L.D, 'combattants-marche.gif'), save_all=True, append_images=g[1:], duration=80, loop=0); f[2].save('/tmp/claude-0/s/817795955648/scratchpad/k.png')
if __name__ == '__main__': planche(); anime()
