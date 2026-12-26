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
SANGLE = [hx('4a2a12'), hx('6a3e1c')]
def besace(p, q, v, m, yt):
    """une seule sacoche, devant, sur la hanche gauche : de dos et du côté droit, on ne la voit pas"""
    x0, l = {('S', False): (1, ('dtl', 'dtl', 'dyl', 'ddt')), ('SE', False): (2, ('tl', 'tl', 'yl', 'dt')), ('SE', True): (-1, ('dtl', 'dtl', 'dyl', 'ddt')), ('E', True): (-3, ('dtl', 'dtl', 'dyl', 'ddt'))}.get((v, m), (0, ()))
    devant = lambda x, y: q.get((x, y), (('', 0),))[0][0] in ('main', 'bras')
    for j, r in enumerate(l):
        for i, c in enumerate('#'+r+'#'):
            x, y = 16+x0+i-1, yt+5+j
            if not devant(x, y) and (c != '#' or p[x, y][3]): p[x, y] = LETTRES[c]
    for i in range(len(l[0]) if l else 0):
        if not devant(16+x0+i, yt+9): p[16+x0+i, yt+9] = N
    for j in range(len(l)):                               # le trait au dehors, s'il dépasse du corps
        for x in (16+x0-1, 16+x0+len(l[0])):
            if p[x, yt+5+j][3] == 0: p[x, yt+5+j] = N
DOS = {2: (0, ('#dtttl#', '#dtttl#', '#ddddd#', '#dtytl#', '#dtttl#', '#######')), 3: (0, ('#dttttll#', '#dttttll#', '#ddddddd#', '#dttyttl#', '#dttttll#', '#########', '#urrrrrw#', '#uruururu'[:8]+'#', '#########'))}
COTE = {2: ('tl', 'tl', 'dd', 'tl', 'tl'), 3: ('dtl', 'dtl', 'ddd', 'dtl', 'dtl', 'dtl', 'rrw', 'uur')}
def dos(p, q, v, m, yt, n):
    """un sac à dos : devant, on ne voit que les bretelles, au bord du torse ; de profil, un bloc derrière le trait du dos ; de dos, le sac entier"""
    y0, l = DOS[n]; a, b = {'S': (14, 18), 'SE': (13, 17) if m else (15, 19)}.get(v, (13, 19)); bras = {w for w, z in q.items() if z[0][0] in ('main', 'bras')}      # les bords du torse, fixes : en marche, un bras peut les cacher
    if v in ('N', 'NE'):
        c = 16+(0 if v == 'N' or n == 3 else 1 if m else -1); w = len(l[0])//2
        met(p, {(c-w+i, yt+y0+j): k for j, r in enumerate(l) for i, k in enumerate(r) if q.get((c-w+i, yt+y0+j), (('', 0),))[0][0] != 'main'})
    elif v == 'E':
        g = COTE[n]; k = len(g[0]); x0 = b+2 if m else a-1-k
        for j in range(len(g)):
            if (b+1 if m else a-1, yt+j) not in bras: p[b+1 if m else a-1, yt+j] = N
        met(p, {(x0+i, yt+y0+j): c for j, r in enumerate(g) for i, c in enumerate(r) if (x0+i, yt+y0+j) not in bras})
    else:
        for x in (a, b):
            for j in range(5):
                if q.get((x, yt+j), (('', 0),))[0][0] == 'torse': p[x, yt+j] = SANGLE[x > 16]
def pose(niv, sac, royaume, dir, pas, marche):
    """ce qu'il faut faire à l'image habillée, avant de poser la tête (tenues8.habille, sur=)"""
    acc = gam(ACCENT[royaume]+' '+ACCENT[royaume].split()[1]); a, b = {1: (CUIR, NOIR), 2: (NOIR, CLOU), 3: (ACIER, acc)}.get(niv, (None, None))
    def sur(im, q, v, m, yt):
        p = im.load()
        for (x, y), ((nom, cote), X, Y, n, k) in q.items():
            r = n-1-Y; c = None
            if niv:
                if nom == 'main': c = a
                if nom == 'bras': c = {1: {0: NOIR, 1: a, 2: a}, 2: {0: a, 1: b, 2: b}, 3: {0: b, 1: a, 2: a}}[niv].get(r)
                if nom == 'jambe': c = {1: (NOIR, a, a, NOIR, a), 2: (a, a, b, b, a), 3: (a, a, a, a, b)}[niv][r] if r < 5 else None
            if c and p[x, y] != N: p[x, y] = c[k]
        if niv:                                           # le revers des bottes dépasse d'un pixel
            for nom, r in (('jambe', 4),):
                for cote in (0, 1):
                    l = sorted((x, y) for (x, y), z in q.items() if z[0] == (nom, cote) and z[3]-1-z[2] == r)
                    for (x, y), d in ((l[0], -1), (l[-1], 1)) if l else ():
                        w, u = (x+d, y), (x+2*d, y)
                        if p[w] == N and p[u][3] == 0 and w not in q:
                            p[w] = p[x, y]; p[u] = N
                            for h in (-1, 1):
                                if p[x+d, y+h][3] == 0: p[x+d, y+h] = N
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
    bouge = 0                                             # un sac reste à sa place sur le corps, à tous les pas
    for n in (1, 2, 3):
        for d in L.DIRS:
            lieux = set()
            for i in range(8):
                a, b = porte('mineur', 'port', d, 0, 0, i, 'V1').load(), porte('mineur', 'port', d, 0, n, i, 'V1').load(); L.rendu('A'); L.perso('2', d, i, 'V1', nu=True); yt = L.DERNIER['yt']
                l = [(x, y-yt) for x in range(32) for y in range(40) if a[x, y] != b[x, y] and b[x, y] != N]; lieux.add((min(x for x, _ in l), max(x for x, _ in l), min(y for _, y in l), max(y for _, y in l)) if l else 0)
            x = [w for w in lieux if w]; bouge += bool(x) and (max(w[0] for w in x)-min(w[0] for w in x) > 1 or max(w[1] for w in x)-min(w[1] for w in x) > 1); lieux and len(lieux) > 1 and print('  sac', n, d, sorted(lieux, key=str))
    print('sacs qui bougent :', bouge); print('torse changé :', torse, '; traits manquants en plus :', trait)
if __name__ == '__main__': planche(); anime(); verifie()
