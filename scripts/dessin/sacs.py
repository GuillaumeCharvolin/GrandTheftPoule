"""Les trois sacs (dessins choisis le 26/12 : besace à rabat, sac classique, coffre en bois ferré), posés comme des volumes : python3 sacs.py -> art/patrons/sacs-marche.gif
La besace : sur le ventre, à droite (au foie) ; les bras passent devant elle ; le corps la cache de dos. Le sac et le coffre : le fond de dos, le côté de profil,
les DEUX de trois quarts arrière (décalés vers nous) ; le bras proche passe devant, le bras loin derrière ; de trois quarts avant, un bout du coffre dépasse derrière l'épaule."""
import sys; sys.dont_write_bytecode = True
import os
import lambda_ as L, protections as P, tenues8 as U
from PIL import Image, ImageDraw
hx = P.hx; N = P.N; C = {**P.LETTRES, **{k: hx(c) for k, c in dict(b='9c6c3c', c='74481f', e='c08c50', g='8c94a0', h='c4ccd6').items()}, 'S': P.SANGLE[1], 's': P.SANGLE[0]}
# la besace, trois réglages du même dessin : la rangée du haut, la colonne de gauche vue de face, et l'image de face, tournée, de profil (vers la droite)
BESACES = {
 '1': ('au foie', 4, 13, ('tlll', 'tlll', 'dyyd', 'dttl'), ('tll', 'tll', 'dyd', 'dtl'), ('tll', 'tll', 'ddy', 'dtl')),
 '2': ('plus grande,\nsangle longue', 4, 13, ('ttlll', 'ttlll', 'dtyyd', 'dtttl', 'ddttl'), ('ttll', 'ttll', 'dyyd', 'dttl', 'ddtl'), ('ttl', 'ttl', 'ddy', 'dtl', 'ddt')),
 '3': ('petite,\nserrée au corps', 4, 13, ('tll', 'dyd', 'dtl'), ('tll', 'dyd', 'dtl'), ('ll', 'dy', 'tl'))}
BESACE = '1'
DOS = {      # de dos, de trois quarts arrière (tourné vers la droite : le fond, puis le côté), de profil (vers la droite)
 2: (('dtttl', 'dtttl', 'ddddd', 'dtytl', 'dtttl'), ('dttldt', 'dttldt', 'dddddd', 'dytldt', 'dttldt'), ('dtl', 'dtl', 'ddd', 'dtl', 'dtl')),
 3: (('hbbbeeh', 'gcbbbbh', '#######', 'gcbybbh', 'gcbbbbh', 'gccbbbh'), ('hbbehee', 'gcbbhbe', '#######', 'gcybhbb', 'gcbbhbb', 'gccbhcb'), ('hbbeh', 'gcbbh', '#####', 'gcbbh', 'gcbbh', 'gccbh'))}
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
def besace(p, q, v, m, yt):
    """la sangle va de l'épaule gauche au sac, passe sous le bras droit et remonte dans le dos ; elle est du même cuir que lui"""
    _, h, x0, face, biais, cote = BESACES[BESACE]; bras = bras_devant(q, v); y0 = yt+h; n = len(cote[0])
    def sangle(*l):
        for x, y in l:
            if q.get((x, yt+y), (('', 0),))[0][0] == 'torse': p[x, yt+y] = C['t' if x > 16 else 'd']
    diag = lambda x, k, g=-1: [(x+g*i+a, i) for i in range(k) for a in (0, -g)]      # deux cases de large, une marche par rangée
    if v == 'S': sangle(*diag(18, h)); volume(p, face, x0, y0, False, bras)
    elif v == 'SE' and not m: sangle(*diag(19, h)); volume(p, face, x0+2, y0, False, bras)
    elif v == 'SE': sangle(*diag(17, h)); volume(p, biais, 12, y0, False, bras)
    elif v == 'E' and not m: sangle((13, 2), (14, 2), (14, 3), (15, 3), (16, 3), (16, 4), (17, 4), (19, 0), (19, 1), (19, 2), (19, 3)); volume(p, cote, 22-n, y0, False, bras)
    elif v == 'E': sangle((13, 1), (13, 2), (13, 3), (14, 0), (18, 0), (19, 1), (19, 2)); volume(p, [r[-1].replace('y', 'd').replace('l', 't') for r in cote], 11, y0, False, bras, True)
    else: sangle(*diag(16+(v == 'NE')*(1 if m else -1)-3, 6, 1))      # de dos, le corps cache le sac : la sangle, de l'épaule gauche à la hanche droite
def dos(p, q, v, m, yt, n):
    arriere, biais, cote = DOS[n]; bras = bras_devant(q, v)
    if v == 'N': volume(p, arriere, 16-len(arriere[0])//2, yt, False, (set(), set()))      # de dos, il est plus près de nous que les bras
    elif v == 'NE': volume(p, biais, 16-len(biais[0]), yt, m, bras)
    elif v == 'E': volume(p, cote, 12-len(cote[0]), yt, m, bras)
    else:
        for x in {'S': (14, 18), 'SE': (13, 17) if m else (15, 19)}[v]:      # devant : les bretelles, au bord du torse
            for y in range(yt, yt+5):
                if q.get((x, y), (('', 0),))[0][0] == 'torse': p[x, y] = C['S' if x > 16 else 's']
        if v == 'SE' and n == 3: volume(p, [r[:4] for r in cote], 8, yt, m, bras, True)
def pose(im, sac, q, v, m, yt, tete_posee):
    """le sac et ce qui se voit devant passent sous la tête ; un sac vu de dos ou de profil, par-dessus le bas des cheveux"""
    if tete_posee == (sac > 1 and v in ('N', 'NE', 'E')): besace(im.load(), q, v, m, yt) if sac == 1 else dos(im.load(), q, v, m, yt, sac)
LIGNES = [(k, *x) for k in BESACES for x in (('mineur', 'port', 1), ('fermier', 'plaines', 1))]
QUI = [('besace', 'mineur', 'port', 1), ('sac', 'journalier', 'port', 2), ('coffre\nde marchand', 'marchand', 'plaines', 3)]
def besaces():
    global BESACE
    CW, CH, Z, GA, TI = 28, 38, 6, 30, 8; f = []; txt = [(GA+CW*(k+.5), TI/2, d, 15, '#ffd84a') for k, d in enumerate(U.NOMS)]+[(GA/2, TI+CH*(2*j+1), k+'\n'+BESACES[k][0], 18, '#ffffff') for j, k in enumerate(BESACES)]
    for i in range(8):
        im = Image.new('RGBA', (GA+CW*8, TI+CH*len(LIGNES)), hx('4f7c34')); g = ImageDraw.Draw(im); g.rectangle((0, 0, im.width, TI-1), fill=hx('16240f')); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f'))
        for j, (BESACE, me, r, s) in enumerate(LIGNES):
            for k, d in enumerate(L.DIRS): im.alpha_composite(sys.modules['protections'].porte(me, r, d, 0, s, i, 'V1').crop((2, 2, 30, 40)), (GA+CW*k, TI+CH*j))
        f.append(P.ecrit(im, txt, Z).convert('RGB'))
    BESACE = '1'; pal = f[0].quantize(255, dither=0); g = [x.quantize(palette=pal, dither=0) for x in f]; g[0].save(os.path.join(L.D, 'besace-choix.gif'), save_all=True, append_images=g[1:], duration=100, loop=0); f[0].save('/tmp/claude-0/s/817795955648/scratchpad/b0.png'); f[4].save('/tmp/claude-0/s/817795955648/scratchpad/b4.png')
def anime():
    CW, CH, Z, GA, TI = 28, 38, 6, 30, 8; f = []; txt = [(GA+CW*(k+.5), TI/2, d, 15, '#ffd84a') for k, d in enumerate(U.NOMS)]+[(GA/2, TI+CH*(j+.5), x[0], 18, '#ffffff') for j, x in enumerate(QUI)]
    for i in range(8):
        im = Image.new('RGBA', (GA+CW*8, TI+CH*len(QUI)), hx('4f7c34')); g = ImageDraw.Draw(im); g.rectangle((0, 0, im.width, TI-1), fill=hx('16240f')); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f'))
        for j, (_, me, r, s) in enumerate(QUI):
            for k, d in enumerate(L.DIRS): im.alpha_composite(P.porte(me, r, d, 0, s, i, 'V1').crop((2, 2, 30, 40)), (GA+CW*k, TI+CH*j))
        f.append(P.ecrit(im, txt, Z).convert('RGB'))
    pal = f[0].quantize(255, dither=0); g = [x.quantize(palette=pal, dither=0) for x in f]; g[0].save(os.path.join(L.D, 'sacs-marche.gif'), save_all=True, append_images=g[1:], duration=100, loop=0)
if __name__ == '__main__': import sacs; sacs.besaces(); sacs.anime()      # le module importé, celui dont protections.py se sert
