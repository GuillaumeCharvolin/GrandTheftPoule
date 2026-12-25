# Les bâtiments façon Archibald (le deuxième jeu de l'utilisateur) : on les voit d'en haut.
# Un bâtiment = un grand toit en plaques fendues de traits noirs, une façade courte en briques sombres, une bande d'ombre.
# Le dessus d'un mur épais = des blocs vert-de-gris sur un lit sombre. Le sol = des dalles de tailles mêlées, un reflet en L.
# python3 scripts/dessin/archi.py -> art/archives/planche-4-*.png (taille réelle, à corriger)
import sys; sys.dont_write_bytecode = True
import os, random
from PIL import Image, ImageDraw
from pieces import ICI, N, hx, coupe
from batir import T, piece, banniere
h = lambda *c: tuple(hx(x) for x in c)
# ombre, base, lumière
PL = {'rouge': h('8a0000', 'c60000', 'ee2a14'), 'roc': h('4a4a4a', '6c6c6c', '8c8c8c'), 'vert': h('006336', '00894b', '00b866'), 'nuit': h('0b042b', '1f0c93', '3a28c8'), 'bois': h('4a1c00', '7a3200', 'a04a08'), 'neige': h('9dbfe8', 'dcecff', 'ffffff')}
BR = {'gris': h('14131b', '363a40', '595f61'), 'brun': h('170c0a', '4a2a1e', '74483a'), 'bleu': h('0a1018', '26384a', '46627a'), 'clair': h('1c1e22', '4c5258', '7c8488')}
LIT, BLOC, BORD = h('203736', '77917f', '9ba58f')
SOL = {'nuit': h('080c06', '181816', '352f33'), 'jour': h('26241f', '4b4740', '6e675c')}

def plaques(im, x0, y0, x1, y1, tons, motif='plaques', g=1, c=2):
    """le grand dessus : un contour noir, des fentes noires, une bande sombre en bas à droite de chaque plaque"""
    m = Image.new('L', im.size); d = ImageDraw.Draw(m); d.polygon(coupe(x0, y0, x1, y1, c), fill=255, outline=1); r = random.Random(g*97+x1-x0); w, H = x1-x0, y1-y0
    if motif == 'croix':
        n = max(1, round(w/40)); s = w/n
        for k in range(n):
            a, b = x0+round(k*s), x0+round((k+1)*s); q = 4 if k % 2 else -4
            for e in (0, 1): d.line((a, y0+e, b, y1-8+e+q), fill=1); d.line((a, y1-3+e-q, b-7, y0+e), fill=1)
            if k: d.line((a, y0, a, y1), fill=1)
    elif motif == 'lames': [d.line((x, y0, x, y1), fill=1) for x in range(x0+9, x1-4, 9)]
    elif motif == 'planches':
        for x in range(x0+8, x1-3, 8): d.line((x, y0, x, y1), fill=1)
        for k, x in enumerate(range(x0, x1-8, 8)): yy = y0+H*(2+k*3 % 5)//8; d.line((x, yy, x+8, yy), fill=1)
    else:
        n = max(2, round(H/15)); seams = [[y0]*(w+1)]
        for k in range(1, n):
            y = y0+round(k*H/n); l = []; saut = r.randint(12, 20); s = 1
            for x in range(w+1):
                if x == saut: s = -s; saut += r.choice((17, 22, 26, 31))
                l.append(y+s)
            for x in range(w): d.line((x0+x, l[x], x0+x+1, l[x+1]), fill=1)
            seams.append(l)
        seams.append([y1]*(w+1))
        for k in range(n):
            x = r.randint(9, 20)+(k % 2)*7
            while x < w-7:
                d.line((x0+x, seams[k][x], x0+x, seams[k+1][x]), fill=1); x += r.choice((17, 22, 27, 32))
    p, q = m.load(), im.load(); o, b, l = PL[tons]
    for y in range(y0, y1+1):
        for x in range(x0, x1+1):
            if p[x, y] == 1: q[x, y] = N
            elif p[x, y]: q[x, y] = o if min(p[min(x+1, x1), y], p[min(x+2, x1), y], p[x, min(y+1, y1)], p[x, min(y+2, y1)]) == 1 else l if p[x, max(y-1, y0)] == 1 or p[max(x-1, x0), y] == 1 and (y-y0) % 9 < 5 else b

def briques(im, x0, y0, x1, y1, tons, g=1):
    """la face d'un mur : des rangs inégaux, un filet clair en haut de chaque brique, plus sombre sous le toit"""
    d = ImageDraw.Draw(im); lit, b, l = BR[tons]; r = random.Random(g+x1-x0); d.rectangle((x0, y0, x1, y1), fill=lit); y = y1+1; k = 0
    for e in (4, 2, 3, 2, 4, 3, 2)*9:
        y -= e+(2 if k else 1); k += 1
        if y <= y0: break
        x = x0+1-r.randint(0, 6)
        while x < x1:
            w = r.choice((9, 12, 14, 11)) if e > 2 or r.random() < .6 else r.choice((3, 5)); a, z = max(x, x0+1), min(x+w, x1-1)
            if z > a: d.rectangle((a, y, z, y+e-1), fill=b); d.line((a, y, z, y), fill=l)
            x += w+2
    s = Image.new('RGBA', im.size); sd = ImageDraw.Draw(s); sd.rectangle((x0, y0, x1, y0+3), fill=(0, 0, 0, 150)); sd.rectangle((x0, y0+4, x1, y0+6), fill=(0, 0, 0, 70)); im.alpha_composite(s); d = ImageDraw.Draw(im); d.rectangle((x0, y0, x1, y1), outline=N)

def socle(im, x0, y0, x1, y1):
    """le pied des blocs d'Archibald : des pierres noires à peine éclairées"""
    d = ImageDraw.Draw(im); d.rectangle((x0, y0, x1, y1), fill=N); r = random.Random(x1-x0); x = x0+2
    while x < x1-3:
        w = min(r.choice((5, 8, 11, 7)), x1-2-x); d.rectangle((x, y0+1, x+w, y1-1), fill=hx('1c1c1c')); d.line((x, y0+1, x+w-2, y0+1), fill=hx('3d3d3d')); d.line((x, y0+1, x, y0+2), fill=hx('3d3d3d')); x += w+2

def ombre(im, x0, x1, y, e=5): s = Image.new('RGBA', im.size); ImageDraw.Draw(s).rectangle((x0, y, x1, y+e-1), fill=(0, 0, 0, 161)); im.alpha_composite(s)

def dessus(im, x0, y0, x1, y1, g=1):
    """le dessus d'un mur épais, en long ou en large : des blocs bordés de clair sur un lit sombre"""
    d = ImageDraw.Draw(im); d.rectangle((x0, y0, x1, y1), fill=LIT); r = random.Random(g); large = x1-x0 >= y1-y0; a, z = (x0+2, x1-1) if large else (y0+2, y1-1)
    while a < z-3:
        w = r.choice((8, 13, 13, 18)); b = a+w
        if z-b < 7: b = z-1
        q = (a, y0+2, b, y1-2) if large else (x0+2, a, x1-2, b); d.rectangle(q, fill=BLOC, outline=BORD); a = b+3
    d.rectangle((x0, y0, x1, y1), outline=N)

def creneaux(im, x0, x1, y):
    n = (x1-x0+5)//13; e = (x1-x0-(n*13-5))//2
    for k in range(n): a = x0+e+k*13; d = ImageDraw.Draw(im); d.rectangle((a, y-5, a+8, y+2), fill=BLOC, outline=N); d.line((a+1, y-4, a+7, y-4), fill=BORD); d.line((a+1, y-4, a+1, y+1), fill=BORD)

def lumiere(im, cx, y, w=15, e=12):
    """une fenêtre allumée, comme ses lampes : le cœur crème, le bord orange, un cadre noir"""
    x = cx-w//2; d = ImageDraw.Draw(im); d.polygon(coupe(x-1, y-1, x+w, y+e, 2), fill=N); d.polygon(coupe(x, y, x+w-1, y+e-1, 1), outline=hx('4a1c00'))
    for k, c in enumerate(('ff8a3c', 'ffc070', 'f8e8b8')): d.polygon(coupe(x+1+k, y+1+k, x+w-2-k, y+e-2-k, 1 if k < 2 else 0), fill=hx(c))
    d.line((cx, y+1, cx, y+e-2), fill=N)

def porte(im, cx, sol, w=17, e=26):
    x, y = cx-w//2, sol-e; d = ImageDraw.Draw(im); d.polygon(coupe(x-4, y-4, x+w+3, sol, 4, False), fill=N)
    for a, b, z, t in ((x-3, y+3, x-1, y+9), (x-3, y+11, x-1, y+15), (x-3, y+17, x-1, sol-1), (x+w, y+3, x+w+2, y+7), (x+w, y+9, x+w+2, y+15), (x+w, y+17, x+w+2, sol-1), (x+1, y-3, x+6, y-1), (x+8, y-3, x+w-2, y-1)): d.rectangle((a, b, z, t), fill=BLOC); d.line((a, b, z, b), fill=BORD)
    d.polygon(coupe(x, y, x+w-1, sol, 2, False), fill=N); o, b, l = PL['bois']
    for k in range(3): a = x+1+k*5; d.rectangle((a, y+(1 if k == 1 else 2), a+3, sol-1), fill=b); d.line((a, y+2, a, sol-1), fill=l); d.line((a+3, y+2, a+3, sol-1), fill=o)
    d.rectangle((x+1, y+7, x+w-2, y+9), fill=hx('2c2c2c')); d.line((x+1, y+7, x+w-2, y+7), fill=hx('6a6a6a')); d.rectangle((x+w-5, y+14, x+w-4, y+15), fill=hx('ffce00'))

def cheminee(im, x, y):
    d = ImageDraw.Draw(im); briques(im, x, y+8, x+13, y+17, 'gris'); d.rectangle((x-1, y, x+14, y+9), fill=BLOC, outline=N); d.rectangle((x, y+1, x+13, y+8), outline=BORD); d.rectangle((x+3, y+3, x+10, y+6), fill=N)

def toit(im, x0, y0, x1, y1, tons, motif, neige=0):
    """deux pans vus d'en haut : celui du fond, court et sombre, le faîte, celui de devant ; dessous, la tranche"""
    f = y0+(y1-y0)*3//10; plaques(im, x0, y0, x1, f+2, tons, motif, 3); s = Image.new('RGBA', im.size); ImageDraw.Draw(s).rectangle((x0+1, y0+1, x1-1, f), fill=(0, 0, 0, 90)); im.alpha_composite(s)
    plaques(im, x0, f, x1, y1, tons, motif, 1); d = ImageDraw.Draw(im); d.rectangle((x0-2, f-2, x1+2, f+3), fill=PL[tons][1], outline=N); d.line((x0-1, f-1, x1+1, f-1), fill=PL[tons][2]); d.line((x0-1, f+2, x1+1, f+2), fill=PL[tons][0])
    d.rectangle((x0, y1, x1, y1+3), fill=PL[tons][0], outline=N)
    if neige:
        r = random.Random(x1); pts = [(x0-2, f-6), (x0, y0-2), (x1, y0-2), (x1+2, f-6)]; x = x1+2
        while x > x0+8: q = f+r.choice((5, 9, 13, 7, 17)); pts += [(x, q), (x-6, q)]; x -= 9
        piece(im, pts+[(x0-2, f+8)], 'neige', 1, 2)

RO = {'plaines': ('rouge', 'plaques', 'gris'), 'montagne': ('roc', 'croix', 'bleu'), 'port': ('vert', 'plaques', 'brun')}
def maison(nom, etat):
    tons, motif, br = RO[nom]; W, H = 148, 150; im = Image.new('RGBA', (W, H)); cx = W//2; sol = H-20; L = {1: 52, 2: 96, 3: 118}[etat]; x0, x1 = cx-L//2, cx+L//2
    if nom == 'port':
        for x in range(x0-6, x1+4, max(14, (L+8)//5)): ImageDraw.Draw(im).rectangle((x, sol+8, x+5, sol+18), fill=PL['bois'][0], outline=N)
        plaques(im, x0-9, sol-6, x1+9, sol+7, 'bois', 'lames', 1, 0); ImageDraw.Draw(im).rectangle((x0-9, sol+7, x1+9, sol+11), fill=hx('2a0f00'), outline=N)
    ombre(im, x0, x1, sol+1); mh = 36; haut = sol-mh; briques(im, x0, haut, x1, sol, br); nom == 'port' or socle(im, x0, sol-6, x1, sol)
    if etat > 1:
        for x in (cx-30, cx+30): lumiere(im, x, haut+11)
    porte(im, cx, sol); p = {1: 34, 2: 50, 3: 46}[etat]; toit(im, x0-4, haut-p, x1+4, haut+1, tons, 'planches' if etat == 1 else motif, nom == 'montagne'); y = haut-p
    if etat == 3:                                    # un étage plus étroit, posé sur le toit, en retrait
        a, b = cx-34, cx+34; ombre(im, a, b, y+27, 6); briques(im, a, y+2, b, y+26, br, 5); toit(im, a-4, y-30, b+4, y+4, tons, motif, nom == 'montagne')
        for x in (cx-20, cx, cx+20): lumiere(im, x, y+10, 11, 11)
        cheminee(im, x0+4, y-8)
        if nom == 'plaines': banniere(im, cx-48, haut+7, 20, 'nuit'); banniere(im, cx+48, haut+7, 20, 'nuit')
    elif etat == 2: cheminee(im, x0+8, y-6)
    return im

def dalles(im, x0, y0, x1, y1, ton='nuit', g=4, u=16):
    """son sol : un quadrillage de 16 où des dalles se regroupent (2x2, 3x3) ou se coupent en deux et en quatre"""
    d = ImageDraw.Draw(im); lit, b, l = SOL[ton]; m = tuple((p*2+q)//3 for p, q in zip(b, l)); r = random.Random(g); d.rectangle((x0, y0, x1, y1), fill=lit); pris = set(); n, k = (x1-x0)//u+1, (y1-y0)//u+1
    def une(a, c, w, e):
        z, t = min(a+w-2, x1), min(c+e-2, y1)
        if z <= a or t <= c: return
        d.rectangle((a, c, z, t), fill=b); d.line((a, c, max(a, z-2), c), fill=l); d.line((a, c, a, max(c, t-3)), fill=l); d.line((a+1, c+1, z-1, c+1), fill=m)
    for j in range(k):
        for i in range(n):
            if (i, j) in pris: continue
            c = r.random(); s = 3 if c < .025 else 2 if c < .08 else 1
            if s > 1 and all((i+p, j+q) not in pris for p in range(s) for q in range(s)): pris |= {(i+p, j+q) for p in range(s) for q in range(s)}; une(x0+1+i*u, y0+1+j*u, s*u, s*u); continue
            a, y = x0+1+i*u, y0+1+j*u; v = u//2
            for w in ([(0, 0, u, u)] if c < .68 else [(0, 0, u, v), (0, v, u, v)] if c < .8 else [(0, 0, v, u), (v, 0, v, u)] if c < .9 else [(0, 0, v, v), (v, 0, v, v), (0, v, v, v), (v, v, v, v)]): une(a+w[0], y+w[1], w[2], w[3])

def tour(im, cx, sol, w=42, e=66, tons='rouge'):
    x0, x1 = cx-w//2, cx+w//2; ombre(im, x0, x1, sol+1); briques(im, x0, sol-e, x1, sol, 'clair', 7); socle(im, x0, sol-7, x1, sol); lumiere(im, cx, sol-e+18, 9, 14)
    y = sol-e; dessus(im, x0-3, y-w+4, x1+3, y+5, 3); d = ImageDraw.Draw(im); a, b, c, z = x0+4, y-w+11, x1-4, y-4       # la plateforme et son toit à quatre pans
    m = ((a+c)//2, (b+z)//2-5); d.rectangle((x0-3, y-w+4, x1+3, y+5), fill=LIT, outline=N)
    for q in ((x0-2, y-w+5, x1+2, y-w+11), (x0-2, y-2, x1+2, y+4)): dessus(im, *q, 5)
    for q in ((x0-2, y-w+9, x0+4, y), (x1-4, y-w+9, x1+2, y)): dessus(im, *q, 6)
    for t, col in ((((a, b), (c, b), m), 0), (((a, b), m, (a, z)), 2), (((c, b), (c, z), m), 0), (((a, z), m, (c, z)), 1)): d.polygon(t, fill=PL[tons][col], outline=N)
    d.rectangle((m[0]-2, m[1]-2, m[0]+2, m[1]+2), fill=hx('ffce00'), outline=N)

def chateau():
    W, H = 372, 350; im = Image.new('RGBA', (W, H)); g, d_, fond, av = 34, W-34, 112, H-14; e = 40; cx = W//2; w = 14
    dalles(im, g, fond, d_, av-e, 'jour'); briques(im, g+w, fond-e, d_-w, fond, 'clair'); dessus(im, g, fond-e-w, d_, fond-e, 2)       # le mur du fond : son dessus et sa face vers la cour
    for x in (g+42, d_-42): lumiere(im, x, fond-28, 13, 13)
    for x in (g, d_): tour(im, x, fond+4)
    k = fond+92; x0, x1 = cx-66, cx+66; ombre(im, x0, x1, k+1, 6); briques(im, x0, k-52, x1, k, 'clair', 3); socle(im, x0, k-7, x1, k)             # le donjon
    for x in (cx-46, cx+46): banniere(im, x, k-44, 28)
    for x in (cx-25, cx+25): lumiere(im, x, k-38, 13, 16)
    porte(im, cx, k, 17, 30); toit(im, x0-6, k-134, x1+6, k-51, 'rouge', 'plaques'); y = k-134
    ombre(im, cx-30, cx+30, y+37, 6); briques(im, cx-30, y+10, cx+30, y+36, 'clair', 5); lumiere(im, cx, y+17, 17, 14); toit(im, cx-35, y-26, cx+35, y+12, 'nuit', 'plaques')
    for x in (g-w//2, d_-w//2): dessus(im, x, fond-e+20, x+w, av-e, 8)                                       # les murs de côté : on n'en voit que le dessus
    ombre(im, g, d_, av+1, 6); briques(im, g, av-e, d_, av, 'clair', 2); socle(im, g, av-7, d_, av); dessus(im, g, av-e-w, d_, av-e, 4)
    for a, b in ((g+24, cx-34), (cx+34, d_-24)): creneaux(im, a, b, av-e)
    for x in (cx-86, cx+86): banniere(im, x, av-34, 26, 'nuit')
    for x in (g, d_): tour(im, x, av+2)
    p = av+3; briques(im, cx-32, p-56, cx+32, p, 'clair', 9); socle(im, cx-32, p-7, cx+32, p); dessus(im, cx-35, p-76, cx+35, p-56, 5); creneaux(im, cx-35, cx+35, p-56); d = ImageDraw.Draw(im)
    d.polygon(coupe(cx-19, p-42, cx+19, p, 7, False), fill=BLOC, outline=N); d.polygon(coupe(cx-15, p-38, cx+15, p, 5, False), fill=N)
    for x in range(cx-10, cx+11, 5): d.line((x, p-36, x, p-13), fill=hx('8c8c8c')); d.point((x, p-12), fill=hx('ffffff'))
    for y in (p-31, p-24, p-17): d.line((cx-14, y, cx+14, y), fill=hx('595f61'))
    return im

def trone():
    """une salle, comme dans sa capture : les murs montrent leur dessus, la face du fond se voit, le sol est en dalles"""
    W, H = 260, 190; im = Image.new('RGBA', (W, H)); cx = W//2; w = 12; e = 40; dalles(im, w, w+e, W-w-1, H-w-1, 'nuit', 11); d = ImageDraw.Draw(im)
    d.rectangle((cx-19, w+e, cx+19, H-1), fill=PL['rouge'][0], outline=N); d.rectangle((cx-15, w+e, cx+15, H-1), fill=PL['rouge'][1])
    for x in (cx-17, cx+17): d.line((x, w+e, x, H-1), fill=hx('ffce00'))
    briques(im, w, w, W-w-1, w+e, 'gris', 6); dessus(im, 0, 0, W-1, w, 2)
    for x in (0, W-w-1): dessus(im, x, w-1, x+w, H-1, 3)
    dessus(im, 0, H-w-1, cx-20, H-1, 4); dessus(im, cx+20, H-w-1, W-1, H-1, 5)
    for x in (cx-92, cx-60, cx+60, cx+92): banniere(im, x, w+7, 26, 'rouge' if abs(x-cx) > 80 else 'nuit')
    for x in (cx-34, cx+34): lumiere(im, x, w+12, 13, 16)
    y = w+e+14; ombre(im, cx-26, cx+26, y+9); plaques(im, cx-26, y-10, cx+26, y+2, 'roc'); socle(im, cx-26, y+2, cx+26, y+8)          # l'estrade, puis le trône
    piece(im, coupe(cx-12, y-44, cx+12, y-4, 5, False), 'or', 1, 2); piece(im, coupe(cx-8, y-39, cx+8, y-14, 3, False), 'rouge', 1, 2); piece(im, coupe(cx-14, y-16, cx+14, y-5, 1), 'rouge', 1, 2)
    for x in (cx-16, cx+11): piece(im, coupe(x, y-22, x+5, y-1, 1), 'or', 1, 1)
    for x in (cx-52, cx+52):
        for yy in (92, 142): ombre(im, x-7, x+7, yy+1, 4); briques(im, x-7, yy-34, x+7, yy, 'clair', 3); socle(im, x-8, yy-5, x+8, yy); dessus(im, x-9, yy-48, x+9, yy-34, 2)
    return im

def planche():
    im = Image.new('RGBA', (444, 450))
    for j, n in enumerate(RO):
        for i in (1, 2, 3): im.alpha_composite(maison(n, i), (148*(i-1), 150*j))
    return im

if __name__ == '__main__':
    for n, f in (('maisons', planche), ('chateau', chateau), ('trone', trone)): i = f(); i.save(os.path.join(ICI, f'planche-4-{n}.png')); print(n, i.size)
