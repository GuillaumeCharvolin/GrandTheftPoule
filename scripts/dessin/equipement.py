# Le garde et ses trois armures dans les 8 directions, debout et en marche. Le corps dit de quelle pièce est chaque pixel (lambda_.DERNIER) ;
# de face, on y recopie les pixels de référence (le dessin de l'utilisateur) ; dans les autres vues, une matière par pièce, avec la lumière du corps,
# calculée après le retournement : elle vient toujours d'en haut à droite.
# python3 scripts/dessin/equipement.py -> art/patrons/equipement.png et essai-garde.html
import sys; sys.dont_write_bytecode = True
import os
from PIL import Image, ImageDraw, ImageFont
from pieces import hx
import lambda_ as L, armures as A, armures_choix as C
from habiller import ROYAUME, ACCENT, POIL, PEAU
from tetes import MAINS
N = hx('000000'); NIVEAUX = ['sans armure', '1. gilet', '2. doublé, épaules', '3. fer']; ROYAUMES = ['plaines', 'port', 'montagnes']
G = {k: [hx(c) for c in v.split()] for k, v in dict(chemise='f4ecd8 d0c4a4 a09070', cuir='9a5c2c 6c3c18 40220c', gilet='c07c40 9a5c2c 6c3c18', noirci='40220c 40220c 40220c', laine='fff6e4 dccdb0 a4927a', braies='56505c 56505c 3a3440',
     botte='7a4a24 54300f 341c08', acier='d4dae2 98a0ac 5c6270', clou='d4dae2 d4dae2 98a0ac', blanc='ffffff ffffff d4dae2').items()}
def reference(royaume, niveau): return A.sien(royaume) if niveau == 0 else A.sien(royaume, True) if niveau == 3 else C.choix(f'N{niveau}', royaume)
def cle(z):
    qui, X, Y, n, k = z
    if qui[0] == 'jambe': return qui, X, n-1-Y
    if qui[0] == 'bras' and Y == n-1: return qui, X, 'fin'
    return qui, X, Y
CHEVEUX = 'brun'                                         # en attendant les vraies têtes : seule la couleur change
def tete(): L.rendu('A'); L.TONS['poil'] = [hx(c) for c in POIL[CHEVEUX].split()]
def textures(royaume, niveau):
    tete(); L.perso('2', 'S', epaules=niveau > 1); q, yt = L.DERNIER['q'], L.DERNIER['yt']; r = reference(royaume, niveau).load()
    t = {cle(z): r[p] for p, z in q.items() if z[0][0] != 'tete'}
    return t, {(x, y-yt): r[x, y] for y in range(20, 36) for x in range(32) if (x, y) not in q and r[x, y][3] and r[x, y] != N and y >= yt}
TEX = {}
def matiere(z, v, m, niveau, bords, mil):
    """la matière d'un pixel : (gamme, ton imposé ou rien) ; X : sa colonne avant retournement ; e : la même, à l'écran"""
    (nom, cote), X, Y, n, k = z; c = 1 if v == 'SE' else 0; devant = v in ('S', 'SE'); u = X-c; e = -u if m else u; g, d = bords; ex = -X if m else X
    if nom == 'main': return ('acier', max(1, k)) if niveau == 3 else ('main', None)
    if nom == 'bras':
        if niveau == 3: return 'acier', None
        return ('habit', None) if Y == 0 else ('cuir', None) if Y == n-1 else ('chemise', None)
    if nom == 'epaule':
        if niveau == 2: return ('clou', None) if Y == 0 and X == mil[cote] else ('gilet', None) if Y == 0 else ('noirci', 0)
        return ('acier', k) if Y == 0 else ('accent', None)
    if nom == 'jambe':
        b = n-1-Y
        if niveau == 3: return ('accent', None) if b == 3 else ('acier', None) if b < 3 else ('braies', None)
        return ('botte', None) if b < 2 else ('cuir', None) if b < 4 else ('braies', None)
    gauche, droite = ex == g, ex == d                    # le torse
    if niveau == 0:
        if Y == 5: return ('accent', None) if devant and abs(u) <= 1 else ('cuir', None)
        if devant and (e == Y-4 and 2 <= Y <= 4 or e == Y-3 and 3 <= Y <= 4): return 'cuir', 1 if e == Y-4 else 0
        if v in ('N', 'NE') and 1 <= Y <= 4 and 0 <= e+Y-3 <= 1: return 'cuir', 1 if e+Y == 3 else 0
        return 'habit', None
    if niveau < 3:
        if Y in (0, 7): return 'habit', None
        if devant and u == 0:
            if Y == 1: return 'habit', None
            if Y == 6: return 'trait', None
            return 'accent', (Y+1) % 2*2
        if Y == 6: return ('laine' if niveau == 2 else 'gilet'), None
        if Y == 5: return 'noirci', 0
        dos = {'N': 0, 'NE': -1}.get(v); f = {'SE': (-1, 3), 'NE': (-3, 1)}.get(v)
        if niveau == 2 and f and Y == 1 and (X <= f[0] or X >= f[1]): return 'laine', 1 if (X <= f[0]) != m else 0      # la laine : au col et à l'ourlet, le cuir entre les deux
        if f and X in f and v == 'SE' and Y > 1: return 'gilet', 1 if (X == f[0]) != m else 0
        return ('gilet', 2) if X == dos else ('gilet', None)
    if Y == 7 or Y < 2 and (gauche or droite) or Y == 6 and abs(X-(2 if v == 'E' else c)) > 1: return 'habit', None
    if Y == 5 and (gauche or droite): return 'cuir', None
    if devant and (u == 0 and 1 <= Y <= 3 or abs(u) == 1 and Y == 2): return 'accent', 2 if e < 0 or Y == 3 else 0
    if Y == 0 and ex == d-1: return 'blanc', 0
    return 'acier', None
def garde(royaume, niveau, dir, pas=0, marche=None, peau=None):
    """peau : sans la tête (rotations.peindre pose la sienne), les mains de cette couleur"""
    tete(); im = L.perso('2', dir, pas, marche, epaules=niveau > 1, nu=bool(peau)); q, v, m, yt = dict(L.DERNIER['q']), L.DERNIER['v'], L.DERNIER['m'], L.DERNIER['yt']; p = im.load()
    g = {**G, 'habit': [hx(c) for c in ROYAUME[royaume].split()], 'accent': [hx(ACCENT[royaume].split()[i]) for i in (0, 0, 1)], 'main': L.TONS['main'], 'trait': [N]*3}
    if v == 'S':
        if (royaume, niveau) not in TEX: TEX[royaume, niveau] = textures(royaume, niveau); return garde(royaume, niveau, dir, pas, marche, peau)
        t, extra = TEX[royaume, niveau]
        for xy, z in q.items():
            if z[0][0] == 'tete': continue
            a, X, Y = cle(z)
            if a[0] == 'torse' and (a, X, Y) not in t:    # un bras qui s'écarte découvre le torse : la couleur du plus proche, sur la même rangée
                X = min((c[1] for c in t if c[0] == a and c[2] == Y), key=lambda c: abs(c-X), default=X)
            while (a, X, Y) not in t and Y != 'fin' and Y > 0: Y -= 1
            if (a, X, Y) in t: p[xy] = t[a, X, Y]
        for (x, y), c in extra.items():
            if (x, yt+y) not in q: p[x, yt+y] = c
        if peau:
            for xy, z in q.items():
                if z[0][0] == 'main' and p[xy] in L.TONS['main']: p[xy] = MAINS[peau][L.TONS['main'].index(p[xy])]
        return im
    T = [-z[1] if m else z[1] for z in q.values() if z[0][0] == 'torse']; bords = (min(T), max(T))
    mil = {c: sorted(l)[len(l)//2] for c in (0, 1) if (l := [z[1] for z in q.values() if z[0] == ('epaule', c)])}      # le milieu de chaque épaulière
    if peau: g['main'] = MAINS[peau]
    def ton(z):
        a, k = matiere(z, v, m, niveau, bords, mil); return g[a][z[4] if k is None else k]
    for xy, z in q.items():
        if z[0][0] != 'tete': p[xy] = ton(z)
    for y in (yt, yt+1):                                  # le foulard et le haut de l'armure passent sur les traits entre le torse et les bras
        for x in range(4, 28):
            if (x, y) in q or p[x, y] != N: continue
            a, b = q.get((x-1, y)), q.get((x+1, y)); t = a if a and a[0][0] == 'torse' else b if b and b[0][0] == 'torse' else None
            if t and y == yt and niveau < 2 and a and b or t and v != 'E' and p[x-1, y][3] and p[x+1, y][3]: p[x, y] = ton(t) if y > yt and niveau < 3 else g['habit'][t[4]]
    if niveau == 3:
        for (x, y), z in q.items():
            if z[0][0] == 'epaule' and z[2] == 0 and x == max(a for (a, b), w in q.items() if b == y and w[0] == z[0]) and x > 15: p[x, y] = hx('ffffff')
    return im
def planche(royaume):
    """une armure par ligne de 9 rangées : debout, puis les 8 poses de la marche ; une colonne par direction"""
    im = Image.new('RGBA', (L.W*8, L.H*9*4))
    for n in range(4):
        for i in range(9):
            for k, d in enumerate(L.DIRS): im.alpha_composite(L.ombre(garde(royaume, n, d, *((0, None) if i == 0 else (i-1, 'V1')))), (L.W*k, L.H*(n*9+i)))
    return im
def recap():
    Z, CW, CH, g0, TI = 5, 32, 38, 24, 8; W, H = g0+CW*8, TI+CH*6; im = Image.new('RGBA', (W, H), hx('5a8a3c')); g = ImageDraw.Draw(im); g.rectangle((0, 0, g0-1, H), fill=hx('16240f')); g.rectangle((0, 0, W, TI-1), fill=hx('16240f'))
    for j in range(6):
        for k, d in enumerate(L.DIRS): im.alpha_composite(L.ombre(garde('plaines', j, d) if j < 4 else garde(ROYAUMES[j-3], 3 if j == 4 else 2, d, 2, 'V1')), (g0+CW*k, TI+CH*j-3))
    im = im.convert('RGB').resize((W*Z, H*Z), 0); g = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17)
    for k, t in enumerate(['face', 'face droite', 'droite', 'dos droite', 'dos', 'dos gauche', 'gauche', 'face gauche']): g.text(((g0+CW*k+16)*Z, TI*Z//2), t, font=f, fill='#ffd84a', anchor='mm')
    for j, t in enumerate(['sans\narmure', 'niveau 1', 'niveau 2', 'niveau 3', 'port,\nmarche', 'montagnes,\nmarche']): g.multiline_text((g0*Z//2, (TI+CH*j+20)*Z), t, font=f, fill='#ffd84a', anchor='mm', align='center')
    im.save(os.path.join(L.D, 'equipement.png')); print(im.size)
def page():
    """la page d'essai : la même scène, avec les trois armures et les trois royaumes au choix (planche : royaume, armure, puis 9 rangées)"""
    import json, essai_marche as E
    pl = Image.new('RGBA', (L.W*8, L.H*108))
    for j, r in enumerate(ROYAUMES): pl.paste(planche(r), (0, L.H*36*j))
    q = L.TOUTES['V1']; d = {'v': 8, 'g': [3, 1, 4, 7, 6, 8, 11, 9], 'm': {str(n+1): (n*9+1, q['n'], q['ms'], q['v'], t) for n, t in enumerate(['sans armure', 'le gilet', 'doublé, épaules', 'le fer'])},
        'sol': E.uri(E.sol), 'pl': E.uri(pl), 'o': E.O, 'w': E.sol.width, 'h': E.sol.height}; t = E.PAGE
    def R(a, b):
        nonlocal t
        assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
    R('Essai de marche', 'Le garde et ses armures')
    R("if(boite.children.length<2)", "const roy=document.createElement('button');roy.id='roy';h.r=0;const nomme=()=>roy.textContent='R  royaume : '+['plaines','port','montagnes'][h.r];nomme();const suivant=()=>{h.r=(h.r+1)%3;nomme()};roy.onclick=()=>{suivant();roy.blur()};boite.append(roy);addEventListener('keydown',e=>{if(e.code=='KeyR'&&!e.repeat)suivant()});if(boite.children.length<2)")
    R('p.j*9+pose(p,p.va)', "D.g[p.j-1]*9+1+(p.va?Math.floor(p.t*1000/q[2])%q[1]:-1)"); R('[h,pas]]', '[h,h.r*36+pas]]')
    for a, b in (('__AIDE__', '<br><kbd>1</kbd> à <kbd>4</kbd> : changer d\'armure &nbsp; <kbd>R</kbd> : changer de royaume'), ('__D__', json.dumps(d)), ('__W__', str(L.W)), ('__H__', str(L.H)), ('__C__', str(L.CX)), ('__P__', str(L.SOL))): t = t.replace(a, b)
    f = os.path.join(L.D, 'essai-garde.html'); open(f, 'w').write(t); print('essai-garde', len(t)//1024, 'Ko')
if __name__ == '__main__':
    n = 0                                                # de face et debout, ce doit être exactement les références
    for r in ROYAUMES:
        for k in range(4):
            a, b = garde(r, k, 'S').load(), reference(r, k).load(); n += sum(a[x, y] != b[x, y] for y in range(20, 40) for x in range(32))
    print('pixels différents des références, de face :', n); recap(); page()
