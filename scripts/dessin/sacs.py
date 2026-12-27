"""Les trois niveaux de sac (choisis et validés le 26/12), posés comme des volumes : 1 le sac, 2 le coffre ferré, 3 le grand coffre à tiroirs. python3 sacs.py -> art/gens/sacs-marche.gif
Le fond de dos, le côté de profil, les DEUX de trois quarts arrière (décalés vers nous) ; le bras proche passe devant, le bras loin derrière ;
de face, les bretelles ; de trois quarts avant, un bout du coffre dépasse derrière l'épaule. (La besace est abandonnée.)"""
from base import art_
import sys; sys.dont_write_bytecode = True
import os
import lambda_ as L, protections as P, tenues8 as U
from PIL import Image, ImageDraw
hx = P.hx; N = P.N; C = {**P.LETTRES, **{k: hx(c) for k, c in dict(b='9c6c3c', c='74481f', e='c08c50', g='8c94a0', h='c4ccd6').items()}, 'S': P.SANGLE[1], 's': P.SANGLE[0]}
DOS = {      # de dos, de trois quarts arrière (tourné vers la droite : le fond, puis le côté), de profil (vers la droite), la rangée du haut
 1: (('dtttl', 'dtttl', 'ddddd', 'dtytl', 'dtttl'), ('dttldt', 'dttldt', 'dddddd', 'dytldt', 'dttldt'), ('dtl', 'dtl', 'ddd', 'dtl', 'dtl'), 0),
 2: (('hbbbeeh', 'gcbbbbh', '#######', 'gcbybbh', 'gcbbbbh', 'gccbbbh'), ('hbbehee', 'gcbbhbe', '#######', 'gcybhbb', 'gcbbhbb', 'gccbhcb'), ('hbbeh', 'gcbbh', '#####', 'gcbbh', 'gcbbh', 'gccbh'), 0),
 3: (('hhhhhhh', 'gbbbeeh', 'gcbybbh', '#######', 'gbbbeeh', 'gcbybbh', '#######', 'ggghhhh'), ('hhhhhhh', 'gbbehee', 'gcybhbb', '#######', 'gbbehee', 'gcybhbb', '#######', 'ggghhhh'), ('hhhhh', 'gbbeh', 'gcbbh', '#####', 'gbbeh', 'gcbbh', '#####', 'ggghh'), -1)}
def bras_devant(q, v):
    """les bras qui passent devant le sac, avec leur trait : le plus proche de nous (de face, les deux)"""
    pres = {'NE': (1,), 'E': (0,), 'SE': (0,)}.get(v, (0, 1)); b = {w for w, z in q.items() if z[0][0] in ('main', 'bras') and z[0][1] in pres}
    return b, {(x+i, y+j) for x, y in b for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))}
def volume(p, l, x0, y0, m, bras, derriere=False):
    """pose un volume et son trait noir ; m : dans l'image tournée vers la gauche ; derriere : seulement là où il n'y a rien"""
    b, trait = bras; S = {((32-x0-i) if m else x0+i, y0+j): c for j, r in enumerate(l) for i, c in enumerate(r)}
    libre = lambda w: p[w][3] == 0 if derriere else w not in b and not (w in trait and p[w] == N)
    T = {w for x, y in S for w in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)) if w not in S}; pose, bord = [w for w in S if libre(w)], [w for w in T if libre(w)]
    for w in bord: p[w] = N
    for w in pose: p[w] = N if S[w] == '#' else C[S[w]]
def dos(p, q, v, m, yt, n):
    arriere, biais, cote, y0 = DOS[n]; bras = bras_devant(q, v)
    if v == 'N': volume(p, arriere, 16-len(arriere[0])//2, yt+y0, False, (set(), set()))      # de dos, il est plus près de nous que les bras
    elif v == 'NE': volume(p, biais, 16-len(biais[0]), yt+y0, m, bras)
    elif v == 'E': volume(p, cote, 12-len(cote[0]), yt+y0, m, bras)
    else:
        for x in {'S': (14, 18), 'SE': (13, 17) if m else (15, 19)}[v]:      # devant : les bretelles, au bord du torse
            for y in range(yt, yt+5):
                if q.get((x, y), (('', 0),))[0][0] == 'torse': p[x, y] = C['S' if x > 16 else 's']
        if v == 'SE' and n > 1: volume(p, [r[:4] for r in cote], 8, yt, m, bras, True)
def pose(im, sac, q, v, m, yt, tete_posee):
    """ce qui se voit devant passe sous la tête ; un sac vu de dos ou de profil, par-dessus le bas des cheveux"""
    if tete_posee == (v in ('N', 'NE', 'E')): dos(im.load(), q, v, m, yt, sac)
QUI = [('niveau 1\nsac', 'journalier', 'port', 1), ('niveau 2\ncoffre ferré', 'marchand', 'plaines', 2), ('niveau 3\ngrand coffre', 'marchand', 'montagnes', 3)]
def anime():
    CW, CH, Z, GA, TI = 28, 38, 6, 30, 8; f = []; txt = [(GA+CW*(k+.5), TI/2, d, 15, '#ffd84a') for k, d in enumerate(U.NOMS)]+[(GA/2, TI+CH*(j+.5), x[0], 18, '#ffffff') for j, x in enumerate(QUI)]
    for i in range(8):
        im = Image.new('RGBA', (GA+CW*8, TI+CH*len(QUI)), hx('4f7c34')); g = ImageDraw.Draw(im); g.rectangle((0, 0, im.width, TI-1), fill=hx('16240f')); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f'))
        for j, (_, me, r, s) in enumerate(QUI):
            for k, d in enumerate(L.DIRS): im.alpha_composite(P.porte(me, r, d, 0, s, i, 'V1').crop((2, 2, 30, 40)), (GA+CW*k, TI+CH*j))
        f.append(P.ecrit(im, txt, Z).convert('RGB'))
    pal = f[0].quantize(255, dither=0); g = [x.quantize(palette=pal, dither=0) for x in f]; g[0].save(art_('sacs-marche.gif'), save_all=True, append_images=g[1:], duration=100, loop=0)
if __name__ == '__main__': anime()
