"""La place « équipement » (décidé, 26/12), à côté de la place « outils / armes » (ce qu'on tient en main) : ou bien des protections, ou bien un sac.
Les protections : pas une armure complète, des pièces par-dessus la tenue (épaules, bras, gants, jambes et pieds), en trois niveaux dits par la matière ;
au niveau 3, la deuxième couleur du royaume. Le torse n'est jamais touché : il dit le rôle. Les sacs : les trois du jeu (besace, sac, sac de marchand).
python3 protections.py -> art/patrons/equipement-2.png et equipement-2-marche.gif ; vérifie le torse et les traits"""
import sys; sys.dont_write_bytecode = True
import json, os
from PIL import Image, ImageDraw, ImageFont
import lambda_ as L, tenues8 as U, equipement as Q, ile_tetes as I, rotations as R
from habiller import ACCENT
hx = R.hx; N = (0, 0, 0, 255); F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
gam = lambda s: [hx(c) for c in s.split()]
CUIR, NOIR, ACIER, CLOU = gam('d08a48 a8682f 744418'), gam('7a4a28 54301a 341c0c'), gam('eef2f6 b4bcc8 687080'), gam('d4dae2 b4bcc8 7c8492')
TOILE = gam('f4ecd8 d0c4a4 a09070'); LETTRES = {'l': CUIR[0], 't': CUIR[1], 'd': CUIR[2], 'y': hx('ffe070'), 'w': TOILE[0], 'r': TOILE[1], 'u': TOILE[2], '#': N}
def met(p, mis, libre=False):
    """pose des pixels {(x, y): lettre} et leur trait noir au dehors ; libre : seulement derrière le personnage"""
    mis = {w: c for w, c in mis.items() if not libre or p[w][3] == 0}
    for w, c in mis.items(): p[w] = LETTRES[c]
    for (x, y), c in mis.items():
        for w in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if c != '#' and p[w][3] == 0: p[w] = N
def besace(p, q, v, m, yt):
    """une sacoche à la hanche gauche : devant à droite de l'image, de dos à gauche ; de profil, on ne la voit que de son côté"""
    if v == 'E' and not m: return
    x0 = {'S': 1, 'SE': 1, 'E': -1}.get(v, -3)
    met(p, {(16+x0+i, yt+6+j): c for j, r in enumerate(('dtl', 'dyl', 'ddt')) for i, c in enumerate(r) if q.get((16+x0+i, yt+6+j), (('', 0),))[0][0] != 'main'})
    for j in range(3):                                    # un trait entre la sacoche et la tenue
        for x in (16+x0-1, 16+x0+3):
            if q.get((x, yt+6+j), (('', 0),))[0][0] not in ('main', 'bras'): p[x, yt+6+j] = N
    for i in range(3): p[16+x0+i, yt+9] = N
DOS = {2: (0, ('#dtttl#', '#dtttl#', '#ddddd#', '#dtytl#', '#dtttl#', '#######')), 3: (0, ('#dttttll#', '#dttttll#', '#ddddddd#', '#dttyttl#', '#dttttll#', '#########', '#urrrrrw#', '#uruururu'[:8]+'#', '#########'))}
COTE = {2: ('dtl', 'dtl', 'ddd', 'dtl', 'dtl'), 3: ('dttl', 'dttl', 'dddd', 'dttl', 'dttl', '####', 'urrw', 'uuur')}
def dos(p, q, v, m, yt, n):
    """un sac à dos : des bretelles au bord du torse devant, le sac entier de dos, derrière lui de profil"""
    y0, l = DOS[n]; T = sorted({x for (x, y), z in q.items() if z[0][0] == 'torse' and z[2] == 3}); a, b = T[0], T[-1]
    if v in ('N', 'NE'):
        c = 16+(0 if v == 'N' else 1 if m else -1); w = len(l[0])//2; met(p, {(c-w+i, yt+y0+j): k for j, r in enumerate(l) for i, k in enumerate(r) if q.get((c-w+i, yt+y0+j), (('', 0),))[0][0] not in ('main',)}); return
    if v == 'E':
        g = COTE[n]; k = len(g[0]); x0 = b+1 if m else a-k; met(p, {(x0+i, yt+y0+j): c for j, r in enumerate(g) for i, c in enumerate(r)})
        for j in range(len(g)):
            w = (b+1 if m else a-1, yt+y0+j)              # le trait entre le dos et le sac
            p[w] = N
        return
    if n == 3 or v == 'SE':                               # ce qui dépasse derrière les bras, collé au corps
        for c in ((-1, 1) if v == 'S' else (1,) if m else (-1,)):
            for k in range(0, 8 if n == 3 else 5):
                y = yt+k; bord = lambda y: next(x for x in (range(4, 28) if c < 0 else range(27, 3, -1)) if p[x, y][3])
                if k == 0: loin = min(bord(yt+w) for w in range(1, 5)) if c < 0 else max(bord(yt+w) for w in range(1, 5))
                if k == 0: col = {}
                for x in (range(loin-1, 16) if c < 0 else range(loin+1, 16, -1)):
                    if p[x, y][3]: break
                    col[x, y] = 'r' if k > 5 else '#' if k == 5 and n == 3 else 'd' if k == 2 else 't' if c < 0 else 'l'
            met(p, col, True)
    met(p, {(x, yt+j): 't' if j < 4 else 'd' for j in range(0, 5) for x in ((14, 18) if v == 'S' else (a+1, b-1))})
def pose(niv, sac, royaume, dir, pas, marche):
    """ce qu'il faut faire à l'image habillée, avant de poser la tête (tenues8.habille, sur=)"""
    acc = gam(ACCENT[royaume]+' '+ACCENT[royaume].split()[1]); a, b = {1: (CUIR, NOIR), 2: (NOIR, CLOU), 3: (ACIER, acc)}.get(niv, (None, None))
    def sur(im, q, v, m, yt):
        p = im.load()
        for (x, y), ((nom, cote), X, Y, n, k) in q.items():
            r = n-1-Y; c = None
            if niv:
                if nom == 'bras' and r in (0, 1): c = b if r == 1 and niv != 1 else a
                if nom == 'jambe' and r < 4: c = (b if r == 3 else a) if niv == 3 else (b if r == 2 else a if r else NOIR) if niv == 2 else (NOIR if r == 0 else a if r < 3 else b)
            if niv and nom == 'main': c = a
            if niv and nom == 'bras' and r == 0: c = b
            if c and p[x, y] != N: p[x, y] = c[k]
        if niv:
            L.rendu('A'); L.perso('2', dir, pas, marche, epaules=True, nu=True); e = {xy: z for xy, z in L.DERNIER['q'].items() if z[0][0] == 'epaule'}
            for x, y in e:
                for w in ((x+1, y), (x-1, y), (x, y-1), (x, y+1)):
                    if w not in e and p[w][3] == 0: p[w] = N
            mil = {c: sorted(w[0] for w, z in e.items() if z[0][1] == c and z[2] == 0) for c in (0, 1)}
            for xy, z in e.items():
                l = mil[z[0][1]]; clou = niv == 2 and z[2] == 0 and l and xy[0] == l[len(l)//2]; p[xy] = (b if clou or z[2] and niv != 2 else a)[z[4]]
        if sac: besace(p, q, v, m, yt) if sac == 1 else dos(p, q, v, m, yt, sac)
    return sur
gens, tt = {x['id']: x for x in I.gens()}, json.load(open(I.FIC))
def porte(me, royaume, dir, niv, sac=0, pas=0, marche=None, qui=None):
    qui = qui or next(i for i, x in sorted(gens.items(), key=lambda c: U.COURTES.index(tt[c[0]]['coupe']) if tt[c[0]]['coupe'] in U.COURTES else 99) if x['role'] == me and x['royaume'] == royaume)
    t = I.dessin(gens[qui], tt[qui]); sur = pose(niv, sac, royaume, dir, pas, marche)
    if me != 'garde': return U.habille(me, U.RETENUES.get(me, 0), royaume, dir, pas, marche, tete=t, sur=sur)
    im = Q.garde(royaume, 0, dir, pas, marche, peau=t.get('peau', 'claire')); D = L.DERNIER; place = D['tete']; sur(im, dict(D['q']), D['v'], D['m'], D['yt']); return R.peindre(im, dir, place=place, **t)
def ecrit(im, txt, Z):
    im = im.convert('RGB').resize((im.width*Z, im.height*Z), 0); g = ImageDraw.Draw(im)
    for x, y, s, c, f in txt: g.multiline_text((x*Z, y*Z), s, font=ImageFont.truetype(F, c), fill=f, anchor='mm', align='center')
    return im
def planche():
    CW, CH, GA, TI = 23, 36, 32, 9; col = [('rien', 0, 0), ('protections 1', 1, 0), ('protections 2', 2, 0), ('protections 3', 3, 0), ('besace', 0, 1), ('sac', 0, 2), ('sac de marchand', 0, 3)]; qui = [('garde', 'plaines'), ('capitaine', 'port'), ('chevalier', 'montagnes'), ('fermier', 'plaines'), ('marchand', 'montagnes')]
    im = Image.new('RGBA', (GA+CW*7, TI+CH*5), hx('4f7c34')); g = ImageDraw.Draw(im); g.rectangle((0, 0, im.width, TI-1), fill=hx('16240f')); g.rectangle((0, 0, GA-1, im.height), fill=hx('16240f')); txt = [(GA+CW*(k+.5), TI/2, c[0], 14, '#ffd84a') for k, c in enumerate(col)]
    for j, (me, r) in enumerate(qui):
        txt.append((GA/2, TI+CH*(j+.5), me, 22, '#ffffff'))
        for k, (_, n, h) in enumerate(col): im.alpha_composite(porte(me, r, 'S', n, h).crop((5, 3, 27, 38)), (GA+CW*k, TI+CH*j))
        g.rectangle((GA, TI+CH*(j+1)-1, im.width, TI+CH*(j+1)-1), fill=hx('5a8a3c'))
    im = ecrit(im, txt, 7); im.save(os.path.join(L.D, 'equipement-2.png')); print(im.size)
def anime():
    l = [('garde', 'plaines', 1, 0), ('capitaine', 'port', 2, 0), ('chevalier', 'montagnes', 3, 0), ('fermier', 'plaines', 0, 1), ('journalier', 'port', 0, 2), ('marchand', 'montagnes', 0, 3)]; CW, CH, Z, f = 26, 37, 6, []
    for i in range(8):
        im = Image.new('RGBA', (CW*8, CH*len(l)), hx('4f7c34'))
        for j, (me, r, n, k) in enumerate(l):
            for d, dd in enumerate(L.DIRS): im.alpha_composite(porte(me, r, dd, n, k, i, 'V1').crop((3, 3, 29, 39)), (CW*d, CH*j))
        f.append(im.convert('RGB').resize((im.width*Z, im.height*Z), 0))
    pal = f[0].quantize(255, dither=0); f = [x.quantize(palette=pal, dither=0) for x in f]; f[0].save(os.path.join(L.D, 'equipement-2-marche.gif'), save_all=True, append_images=f[1:], duration=80, loop=0)
def verifie():
    """le torse ne change pas d'un pixel ; tout pixel coloré au bord garde son trait noir"""
    torse = trait = 0
    for me, r in (('garde', 'plaines'), ('chevalier', 'montagnes'), ('journalier', 'port'), ('armurier', 'port'), ('roi', 'port')):
        for d in L.DIRS:
            for pas, ma in [(0, None)]+[(i, 'V1') for i in range(8)]:
                a, b = porte(me, r, d, 0, 0, pas, ma).load(), porte(me, r, d, 3, 0, pas, ma).load(); L.rendu('A'); L.perso('2', d, pas, ma, epaules=True, nu=True); e = {w for w, z in L.DERNIER['q'].items() if z[0][0] == 'epaule'}; L.perso('2', d, pas, ma, nu=True)
                torse += sum(a[w] != b[w] for w, z in L.DERNIER['q'].items() if z[0][0] == 'torse' and w not in e)
                bord = lambda p: {(x, y) for x in range(1, 31) for y in range(20, 39) if p[x, y][3] and p[x, y] != N and any(p[w][3] == 0 for w in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)))}
                trait += len(bord(b)-bord(a))
                if bord(b)-bord(a): print(me, d, pas, bord(b)-bord(a))
    print('torse changé :', torse, '; traits manquants en plus :', trait)
if __name__ == '__main__': planche(); anime(); verifie()
