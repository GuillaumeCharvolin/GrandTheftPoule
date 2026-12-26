"""La besace et le gros sac du marchand, plusieurs modèles à choisir (26/12) : python3 sacs.py -> art/patrons/sacs-choix.png et sacs-choix-marche.gif
Une besace : une bandoulière et une sacoche qui dépasse de la hanche gauche ; de dos, seulement ce qui dépasse. Un gros sac : devant, les bretelles ;
de profil, derrière lui ; de dos, par-dessus le bas des cheveux (posé après la tête)."""
import sys; sys.dont_write_bytecode = True
import json, os
import lambda_ as L, protections as P, tenues8 as U
from PIL import Image, ImageDraw
hx = P.hx; N = P.N
C = {**P.LETTRES, 's': hx('4a2a12'), 'S': hx('6a3e1c'), 'R': hx('d8483c'), 'Q': hx('9c2820'), 'B': hx('4878d0'), 'b': hx('9c6c3c'), 'c': hx('74481f'), 'e': hx('c08c50'), 'g': hx('8c94a0'), 'h': hx('c4ccd6'), 'o': hx('c8a468'), 'p': hx('98763c'), 'q': hx('64481c'), 'k': hx('b07c38')}
BESACES = {      # (l'image, le coin en haut à gauche depuis le centre et le haut du torse), par vue : S, SO (vers nous), O (de côté)
 'A': ('sacoche ronde', ('.####.', '#tlll#', '#dtll#', '#ddyd#', '#dttl#', '.####.'), 2, 5),
 'B': ('sac à rabat', ('######', '#tlll#', '#tlll#', '#dyyd#', '#dttl#', '######'), 2, 5),
 'C': ('petite musette de toile', ('.####.', '#rwww#', '#urww#', '#ssss#', '#urrw#', '.####.'), 2, 5)}
GROS = {      # de dos, puis de profil (sans le trait), et la rangée du haut
 'D': ('hotte en osier,\ntissus à vendre', ('.#######.', '#RRwwBBw#', '#QRrwBBr#', '#ooooooo#', '#qpopopo#', '#pqpopop#', '#qpopopo#', '#pqpopop#', '.#qpopo#.', '..#####..'), ('RRww', 'oooo', 'qpop', 'pqpo', 'qpop', 'pqpo', '.pop'), -2, -1),
 'E': ('ballot de toile\nficelé', ('...###...', '..#rwr#..', '.#rwwww#.', '#urrwwww#', '#kkkkkkk#', '#urrwwww#', '#uurrwww#', '.#uurrw#.', '..#####..'), ('.rw.', 'rrww', 'kkkk', 'urrw', 'urrw', '.uu.'), -2, -1),
 'F': ('grand sac,\ncouverture en haut', ('.#######.', '#urrrrrw#', '#uurrrrr#', '#########', '#dttttll#', '#dttttll#', '#ddddddd#', '#dttyttl#', '#dttttll#', '.#######.'), ('urrw', 'uurr', 'dttl', 'dttl', 'dddd', 'dttl', 'dttl'), -2, -1),
 'G': ('coffre en bois\nferré', ('#########', '#hbbbeeh#', '#gcbbbbh#', '#########', '#gcbybbh#', '#gcbbbbh#', '#gccbbbh#', '#########'), ('bbee', 'gbbh', '####', 'gbbh', 'gcbh', 'gcbh'), -1, 0)}
def pose(im, D, sorte):
    q, v, m, yt = D; p = im.load(); bras = {w for w, z in q.items() if z[0][0] in ('main', 'bras')}
    def met(l, x0, y0, libre=False, sauf=()):
        for j, r in enumerate(l):
            for i, c in enumerate(r):
                w = (x0+i, yt+y0+j)
                if c != '.' and w not in sauf and not (libre and p[w][3]): p[w] = C[c]
    if sorte in BESACES:
        _, l, x, y = BESACES[sorte]; torse = {w: z for w, z in q.items() if z[0][0] == 'torse'}
        if v in ('S', 'SE', 'N', 'NE'):                   # la bandoulière, de l'épaule droite à la hanche gauche
            g = -1 if v in ('N', 'NE') else 1; c = 16+{'S': 0, 'SE': 1, 'N': 0, 'NE': -1}[v]*(-1 if m else 1)
            for j in range(6):
                for w in ((c+g*(j-3), yt+j), (c+g*(j-3)+(1 if j < 5 else 0)*g, yt+j)):
                    if w in torse: p[w] = C['S' if w[0] > 16 else 's']
        if v == 'S': met(l, 16+x, y)
        elif v == 'SE' and m: met(l, 16+x-2, y)
        elif v == 'SE': met([r[2:] for r in l], 16+x+2, y, True)
        elif v == 'E' and m: met(l, 13, y)
        elif v == 'N': met([r[::-1] for r in l], 16-x-5, y, True)
        elif v == 'NE' and m: met([r[::-1] for r in l], 16-x-5, y, True)
        elif v == 'NE': met([r[::-1] for r in l], 16-x-5, y, True)
        return
    _, dos, cote, y0, y1 = GROS[sorte]
    if v in ('N', 'NE'): met(dos, 16-len(dos[0])//2, y0, sauf={w for w, z in q.items() if z[0][0] == 'main'})
    elif v == 'E':
        k = len(cote[0]); x0 = 21 if m else 12-k; l = cote; ici = {(x0+i, yt+y1+j) for j, r in enumerate(l) for i, c in enumerate(r) if c != '.'}-bras
        for x, y in ici:                                  # le trait autour, puis le sac ; il passe derrière la tête et les bras
            for w in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if w not in ici and p[w][3] == 0: p[w] = N
        for x, y in ici:
            if y >= yt or p[x, y][3] == 0 or p[x, y] == N: p[x, y] = C[l[y-yt-y1][x-x0]]
    else: P.dos(p, q, v, m, yt, 2)
def porte(me, royaume, dir, sorte, pas=0, marche=None):
    garde = {}; vrai = P.pose
    def note(*a):
        def sur(im, q, v, m, yt): garde['D'] = (q, v, m, yt)
        return sur
    P.pose = note
    try: im = P.porte(me, royaume, dir, 0, 0, pas, marche)
    finally: P.pose = vrai
    pose(im, garde['D'], sorte); return im
TOUS = [('fermier', 'plaines', 'A'), ('mineur', 'port', 'B'), ('berger', 'montagnes', 'C')]+[('marchand', 'montagnes', k) for k in GROS]
def planche():
    CW, CH, GA, TI = 26, 38, 44, 8; im = Image.new('RGBA', (GA+CW*8, TI+CH*7), hx('4f7c34')); g = ImageDraw.Draw(im); g.rectangle((0, 0, im.width, TI-1), fill=hx('16240f')); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f')); txt = [(GA+CW*(k+.5), TI/2, d, 15, '#ffd84a') for k, d in enumerate(U.NOMS)]
    for j, (me, r, s) in enumerate(TOUS):
        txt.append((GA/2, TI+CH*(j+.5), s+'\n'+(BESACES.get(s) or GROS[s])[0], 17, '#ffffff'))
        for k, d in enumerate(L.DIRS): im.alpha_composite(porte(me, r, d, s).crop((3, 2, 29, 39)), (GA+CW*k, TI+CH*j))
        g.rectangle((GA, TI+CH*(j+1)-1, im.width, TI+CH*(j+1)-1), fill=hx('5a8a3c'))
    im = P.ecrit(im, txt, 6); im.save(os.path.join(L.D, 'sacs-choix.png')); print(im.size)
def anime():
    CW, CH, Z, f = 26, 37, 5, []
    for i in range(8):
        im = Image.new('RGBA', (CW*8, CH*7), hx('4f7c34'))
        for j, (me, r, s) in enumerate(TOUS):
            for d, dd in enumerate(L.DIRS): im.alpha_composite(porte(me, r, dd, s, i, 'V1').crop((3, 3, 29, 39)), (CW*d, CH*j))
        f.append(im.convert('RGB').resize((im.width*Z, im.height*Z), 0))
    pal = f[0].quantize(255, dither=0); g = [x.quantize(palette=pal, dither=0) for x in f]; g[0].save(os.path.join(L.D, 'sacs-choix-marche.gif'), save_all=True, append_images=g[1:], duration=80, loop=0); f[0].save('/tmp/claude-0/s/817795955648/scratchpad/k.png')
if __name__ == '__main__': planche(); anime()
