"""Les trois sacs, refaits comme des volumes (26/12), trois modèles chacun : python3 sacs.py -> art/patrons/sac-besace.gif, sac-dos.gif, sac-gros.gif
La besace : sur le ventre, à droite (au foie) ; les bras passent devant elle ; le corps la cache de dos. Les sacs à dos : le dos du sac de dos, son côté de profil,
les DEUX de trois quarts arrière (le fond à gauche, le côté à droite, décalés vers nous) ; le bras proche passe devant, le bras loin derrière ; de trois quarts avant, un bout du coffre dépasse derrière l'épaule."""
import sys; sys.dont_write_bytecode = True
import os
import lambda_ as L, protections as P, tenues8 as U
from PIL import Image, ImageDraw
hx = P.hx; N = P.N
C = {**P.LETTRES, 'S': hx('6a3e1c'), 's': hx('4a2a12'), 'R': hx('c8443c'), 'Q': hx('8c2820'), 'k': hx('b07c38'), 'o': hx('8c94a0')}
# la besace : (nom, de face, tournée (2 cases), de profil)
BESACES = {
 'A': ('à rabat,\nboucle dorée', ('ttll', 'ttll', 'dyyd', 'dttl'), ('ttl', 'ttl', 'dyd', 'dtt'), ('ttl', 'ttl', 'ddy', 'dtt')),
 'B': ('gibecière large,\nrabat arrondi', ('tttll', 'dtttl', 'sdtds', 'dtytl', '.dtt.'), ('ttll', 'dttl', 'sdds', 'dytl', '.dt.'), ('tll', 'dtl', 'sds', 'dtl', '.d.')),
 'C': ('sacoche de toile,\nlien de cuir', ('rrww', 'urrw', 'dSdS', 'urrw', 'uurr'), ('rww', 'urw', 'dSd', 'urr'), ('rrw', 'urw', 'dSd', 'urr'))}
# un sac à dos : de dos, de trois quarts arrière (tourné vers la droite : le fond, puis le côté), de profil (tourné vers la droite) ; la rangée du haut
DOS = {
 'D': ('cuir, à rabat', ('dtttl', 'dtttl', 'dtttl', 'sssss', 'dtytl', 'dtttl'), ('dttsll', 'dttsll', 'dttsll', 'ssssss', 'dytstl', 'dttstl'), ('.tl', 'dtl', 'dtl', 'sss', 'dtl', 'dtl'), 0),
 'E': ('toile ronde,\nfermée au cordon', ('..kSk..', '.urrrw.', 'urrrrww', 'urrrrrw', 'uurrrrw', '.uurrr.'), ('..kSk..', '.urrww.', 'urrrrww', 'urrrrrw', 'uurrrrr', '.uurrr.'), ('..kS', '.urr', 'urrw', 'urrr', 'uurr', '.uur'), 0),
 'F': ('cuir, couverture\nroulée en haut', ('urrrrrw', 'uurrrrr', '.dtttl.', '.sssss.', '.dtytl.', '.dtttl.'), ('urrrww', 'uurrrr', 'dttsll', 'ssssss', 'dytstl', 'dttstl'), ('urrw', 'uurr', '.dtl', '.sss', '.dtl', '.dtl'), 0),
 'G': ('coffre ferré', ('hbbbeeh', 'gcbbbbh', '#######', 'gcbybbh', 'gcbbbbh', 'gccbbbh'), ('hbbehee', 'gcbbhbe', '#######', 'gcybhbb', 'gcbbhbb', 'gccbhcb'), ('hbbeh', 'gcbbh', '#####', 'gcbbh', 'gcbbh', 'gccbh'), 0),
 'H': ('coffre ferré,\nballot dessus', ('.RRrrw.', 'QRRurrw', 'hbbbeeh', 'gcbbbbh', '#######', 'gcbybbh', 'gcbbbbh', 'gccbbbh'), ('.RRrrw.', 'QRRurrw', 'hbbehee', 'gcbbhbe', '#######', 'gcybhbb', 'gcbbhbb', 'gccbhcb'), ('.RRw.', 'QRRrw', 'hbbeh', 'gcbbh', '#####', 'gcbbh', 'gcbbh', 'gccbh'), -2),
 'I': ('grand coffre\nà deux tiroirs', ('hhhhhhh', 'gbbbeeh', 'gcbybbh', '#######', 'gbbbeeh', 'gcbybbh', '#######', 'ggghhhh'), ('hhhhhhh', 'gbbehee', 'gcybhbb', '#######', 'gbbehee', 'gcybhbb', '#######', 'ggghhhh'), ('hhhhh', 'gbbeh', 'gcbbh', '#####', 'gbbeh', 'gcbbh', '#####', 'ggghh'), -1)}
def corps(q, v):
    """les bras qui passent devant le sac, avec leur trait : le plus proche de nous (de dos et de face, les deux)"""
    pres = {'NE': (1,), 'E': (0,), 'SE': (0,)}.get(v, (0, 1)); b = {w for w, z in q.items() if z[0][0] in ('main', 'bras') and z[0][1] in pres}
    return b, {(x+i, y+j) for x, y in b for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))}
def volume(p, l, x0, y0, m, bras, derriere=False):
    """pose un volume et son trait noir ; m : dans l'image tournée vers la gauche ; derriere : seulement là où il n'y a rien"""
    b, trait = bras; S = {((32-x0-i) if m else x0+i, y0+j): c for j, r in enumerate(l) for i, c in enumerate(r) if c != '.'}; avant = {w: p[w] for w in S if 0 <= w[0] < 32}
    libre = lambda w: p[w][3] == 0 if derriere else w not in b and not (w in trait and p[w] == N)
    T = {w for x, y in S for w in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)) if w not in S}
    pose, bord = [w for w in S if libre(w)], [w for w in T if libre(w)]
    for w in bord: p[w] = N
    for w in pose: p[w] = N if S[w] == '#' else C[S[w]]
def besace(p, q, v, m, yt, k):
    _, face, biais, cote = BESACES[k]; bras = corps(q, v); torse = {w for w, z in q.items() if z[0][0] == 'torse'}; h = len(face)
    def sangle(*l):
        for x, y in l:
            if (x, yt+y) in torse: p[x, yt+y] = C['S' if x > 16 else 's']
    if v == 'S': sangle((18, 0), (17, 0), (17, 1), (16, 1), (16, 2), (15, 2)); volume(p, face, 13, yt+3, False, bras)
    elif v == 'SE' and not m: sangle((19, 0), (18, 0), (18, 1), (17, 1), (17, 2), (16, 2)); volume(p, face, 15, yt+3, False, bras)
    elif v == 'SE': sangle((17, 0), (16, 0), (16, 1), (15, 1), (15, 2), (14, 2)); volume(p, biais, 11, yt+3, False, bras)
    elif v == 'E' and not m: sangle((13, 3), (14, 3), (15, 3), (16, 3), (17, 3)); volume(p, cote, 19, yt+3, False, bras)
    elif v == 'E': volume(p, [r[-2:] for r in cote], 10, yt+3, False, bras, True)
    else:
        c = 16+{'N': 0, 'NE': -1}[v]*(-1 if m else 1); sangle(*[w for j in range(6) for w in ((c-3+j, j), (c-2+j, j))])      # de dos : seulement la bandoulière, de l'épaule gauche à la hanche droite
def dos(p, q, v, m, yt, k):
    _, arriere, biais, cote, y0 = DOS[k]; bras = corps(q, v)
    if v == 'N': volume(p, arriere, 16-len(arriere[0])//2, yt+y0, False, (set(), set()))      # de dos, il est plus près de nous que les bras
    elif v == 'NE': volume(p, biais, 16-len(biais[0]), yt+y0, m, bras)
    elif v == 'E': volume(p, cote, 12-len(cote[0]), yt+y0, m, bras)
    else:
        P.dos(p, q, v, m, yt, 2)
        if v == 'SE' and len(cote[0]) == 5: volume(p, [r[:4] for r in cote], 8, yt+max(0, y0), m, bras, True)
def porte(me, royaume, dir, sorte, pas=0, marche=None, niv=0):
    im = P.porte(me, royaume, dir, niv, 0, pas, marche); L.rendu('A'); L.perso('2', dir, pas, marche, nu=True); D = L.DERNIER; tete = D['tete']
    (besace if sorte in BESACES else dos)(im.load(), dict(D['q']), D['v'], D['m'], D['yt'], sorte); return im
LOTS = {'sac-besace': [('fermier', 'plaines', 'A'), ('mineur', 'port', 'B'), ('chevalier', 'montagnes', 'C')], 'sac-dos': [('journalier', 'port', 'D'), ('fermier', 'plaines', 'E'), ('marchand', 'montagnes', 'F')], 'sac-gros': [('marchand', 'plaines', 'G'), ('marchand', 'montagnes', 'H'), ('marchand', 'port', 'I')]}
def anime(nom, l):
    CW, CH, Z, GA, TI = 28, 38, 6, 34, 8; f = []; txt = [(GA+CW*(k+.5), TI/2, d, 15, '#ffd84a') for k, d in enumerate(U.NOMS)]+[(GA/2, TI+CH*(j+.5), s+'\n'+(BESACES.get(s) or DOS[s])[0], 18, '#ffffff') for j, (_, _, s) in enumerate(l)]
    for i in range(8):
        im = Image.new('RGBA', (GA+CW*8, TI+CH*len(l)), hx('4f7c34')); g = ImageDraw.Draw(im); g.rectangle((0, 0, im.width, TI-1), fill=hx('16240f')); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f'))
        for j, (me, r, s) in enumerate(l):
            for k, d in enumerate(L.DIRS): im.alpha_composite(porte(me, r, d, s, i, 'V1').crop((2, 2, 30, 40)), (GA+CW*k, TI+CH*j))
        f.append(P.ecrit(im, txt, Z).convert('RGB'))
    pal = f[0].quantize(255, dither=0); g = [x.quantize(palette=pal, dither=0) for x in f]; g[0].save(os.path.join(L.D, nom+'.gif'), save_all=True, append_images=g[1:], duration=100, loop=0)
    v = Image.new('RGB', (f[0].width, f[0].height*2)); v.paste(f[0], (0, 0)); v.paste(f[3], (0, f[0].height)); v.save('/tmp/claude-0/s/817795955648/scratchpad/'+nom+'.png')
if __name__ == '__main__':
    for nom, l in LOTS.items(): anime(nom, l)
