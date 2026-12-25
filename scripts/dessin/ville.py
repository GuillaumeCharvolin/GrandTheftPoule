# Un bout de ville façon Archibald : un prototype pour juger l'ambiance. Tout est posé du fond vers l'avant, selon son pied au sol.
# python3 scripts/dessin/ville.py -> art/archives/essai-ville.png
import sys; sys.dont_write_bytecode = True
import math, os, random
from PIL import Image, ImageDraw
from pieces import ICI, N, hx, coupe
import archi
from archi import briques, socle, ombre, toit, lumiere, porte, cheminee, plaques, PL, BR, BLOC, BORD, LIT
from humains import humain, C as AXE, PIED
h = archi.h
PL.update({'tuile': h('8a3200', 'c85000', 'f07818'), 'brun': h('4a2410', '7a4420', 'a0602f')})
BR.update({'creme': h('4a2e18', 'c09060', 'e6bd8a'), 'ocre': h('3c1c0c', 'a05a30', 'c87c48')})
PIX = {'T': '777 .7. .7. .7. .7.', 'A': '.7. 7.7 777 7.7 7.7', 'V': '7.7 7.7 7.7 7.7 .7.', 'E': '777 7.. 77. 7.. 777', 'R': '77. 7.7 77. 7.7 7.7', 'N': '77. 7.7 7.7 7.7 7.7', 'F': '777 7.. 77. 7.. 7..', 'O': '777 7.7 7.7 7.7 777', 'G': '777 7.. 7.7 7.7 777'}

def enseigne(im, cx, y, mot):
    """une planche de bois pendue à deux chaînes, les lettres dorées"""
    l = len(mot)*4+7; x = cx-l//2; d = ImageDraw.Draw(im); y += 3
    for a in (x+3, x+l-3): d.line((a, y-5, a, y), fill=hx('8c9298'))
    d.polygon(coupe(x, y, x+l, y+12, 2), fill=PL['brun'][0], outline=N); d.line((x+2, y+1, x+l-2, y+1), fill=PL['brun'][2]); d.line((x+2, y+11, x+l-2, y+11), fill=hx('2c1408'))
    for k, c in enumerate(mot):
        for j, t in enumerate(PIX[c].split()):
            for i, q in enumerate(t):
                if q != '.': d.point((x+4+k*4+i, y+4+j), fill=hx('ffce00' if j < 3 else 'e08c00'))

def colombage(im, x0, y0, x1, y1, br):
    """des pans de bois sur du torchis, pour les maisons claires"""
    if br == 'gris': return
    d = ImageDraw.Draw(im); m, c = h('d8b888', 'f0d8a8') if br == 'creme' else h('c08850', 'd8a468'); d.rectangle((x0, y0, x1, y1), fill=m, outline=N); d.line((x0+1, y0+2, x1-1, y0+2), fill=hx('8a6238')); r = random.Random(x1)
    for _ in range((x1-x0)//5): x, y = r.randint(x0+3, x1-6), r.randint(y0+4, y1-3); d.line((x, y, x+3, y), fill=c)
    def poutre(a, b, u, v): d.line((a, b, u, v), fill=N, width=5); d.line((a, b, u, v), fill=PL['brun'][1], width=3); d.line((a+1, b, u+1, v), fill=PL['brun'][2])
    n = max(2, round((x1-x0)/24)); pas = (x1-x0)/n
    for k in range(n):
        a, b = int(x0+k*pas), int(x0+(k+1)*pas)
        if k in (0, n-1): poutre(a if k else b, y0+3, b if k else a, y1-2)
    for k in range(n+1): x = int(x0+k*pas); poutre(x, y0+1, x, y1-1)
    for y in (y0+1, y1-1): d.rectangle((x0, y-1, x1, y+2), fill=PL['brun'][1], outline=N)

def maison(L, br, tons, p=48, motif='plaques', etage=False, mot=None, fleurs=False):
    W, H = L+30, 150+(30 if etage else 0); im = Image.new('RGBA', (W, H)); cx = W//2; sol = H-8; x0, x1 = cx-L//2, cx+L//2; haut = sol-36
    ombre(im, x0, x1, sol+1); briques(im, x0, haut, x1, sol, br); socle(im, x0, sol-6, x1, sol); colombage(im, x0, haut, x1, sol-6, br); d = ImageDraw.Draw(im)
    for x in (x0, x1-5): d.rectangle((x, haut, x+5, sol-6), fill=PL['brun'][1], outline=N); d.line((x+1, haut+1, x+1, sol-7), fill=PL['brun'][2])
    fen = [cx-30, cx+30] if L > 80 else []
    for x in fen:
        lumiere(im, x, haut+11)
        if fleurs:
            d = ImageDraw.Draw(im); d.rectangle((x-9, haut+23, x+9, haut+28), fill=hx('006414'), outline=N)
            for q in range(-7, 8, 3): d.point((x+q, haut+24+(q % 2)), fill=hx('ff5a3c' if q % 2 else 'ffce00'))
    porte(im, cx, sol); toit(im, x0-4, haut-p, x1+4, haut+1, tons, motif); y = haut-p
    if etage:
        a, b = cx-L//2+20, cx+L//2-20; ombre(im, a, b, y+29, 5); briques(im, a, y+4, b, y+28, br, 5); colombage(im, a, y+4, b, y+28, br); toit(im, a-4, y-28, b+4, y+6, tons, motif)
        for x in (cx-20, cx, cx+20): lumiere(im, x, y+12, 11, 11)
    cheminee(im, x0+5, y-7)
    if mot: enseigne(im, cx, haut-9, mot)
    return im, cx, sol

def boule(im, cx, cy, rx, ry, tons, g=0):
    """un feuillage comme un casque : sombre en bas à gauche, une lumière qui glisse en haut à droite, quelques entailles noires"""
    K, D, L = tons; px = im.load(); r = random.Random(g); bosses = [(cx, cy, rx, ry)]+[(cx+int(rx*.62*a), cy+int(ry*.45*b), rx*.6, ry*.6) for a, b in ((-1, .7), (1, .8), (-.8, -.7), (.8, -.8), (0, 1))]
    d = lambda x, y: any(((x-a)/p)**2+((y-b)/q)**2 <= 1 for a, b, p, q in bosses)
    for y in range(int(cy-ry*1.6), int(cy+ry*1.7)):
        for x in range(int(cx-rx*1.6), int(cx+rx*1.7)):
            if not d(x, y): continue
            if any(not d(x+i, y+j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): px[x, y] = N; continue
            v = (x-cx)/rx*.55-(y-cy)/ry+.16*math.sin(x*.9)*math.cos(y*.7+x*.2); px[x, y] = L if v > .62 else K if v < -.55 else D
    q = ImageDraw.Draw(im)
    for _ in range(int(rx*ry/28)):
        x, y = cx+r.randint(int(-rx*.8), int(rx*.8)), cy+r.randint(int(-ry*.7), int(ry*.9))
        q.line((x, y, x+2, y+1), fill=N); q.line((x+2, y+1, x+4, y), fill=N); q.line((x+1, y-1, x+3, y-1), fill=L)
FEUILLE = h('003c0a', '006a1a', '00962a'); FEUILLE2 = h('5a1c00', 'a83c00', 'e06a10')

def arbre(r=17, tons=FEUILLE, g=0):
    im = Image.new('RGBA', (70, 86)); cx, sol = 35, 76; d = ImageDraw.Draw(im); o = Image.new('RGBA', im.size); ImageDraw.Draw(o).polygon(coupe(cx-15, sol-5, cx+15, sol+5, 4), fill=(0, 0, 0, 161)); im.alpha_composite(o); d = ImageDraw.Draw(im)
    d.polygon([(cx-4, sol-26), (cx+4, sol-26), (cx+4, sol-4), (cx+7, sol), (cx-7, sol), (cx-4, sol-4)], fill=PL['brun'][1], outline=N); d.line((cx+2, sol-24, cx+2, sol-3), fill=PL['brun'][2]); d.line((cx-2, sol-24, cx-2, sol-3), fill=PL['brun'][0]); boule(im, cx, sol-38, r, r*.85, tons, g); return im, cx, sol
def buisson(g=0): im = Image.new('RGBA', (36, 28)); ombre(im, 8, 28, 20, 4); boule(im, 18, 14, 8, 6, FEUILLE, g); return im, 18, 21

def fontaine():
    im = Image.new('RGBA', (76, 72)); cx, sol = 38, 64; d = ImageDraw.Draw(im); ombre(im, cx-30, cx+30, sol+1, 5); d = ImageDraw.Draw(im)
    briques(im, cx-30, sol-14, cx+30, sol, 'clair', 4); socle(im, cx-30, sol-5, cx+30, sol); d = ImageDraw.Draw(im); d.polygon(coupe(cx-33, sol-46, cx+33, sol-13, 9), fill=BLOC, outline=N); d.polygon(coupe(cx-31, sol-44, cx+31, sol-15, 8), outline=BORD)
    for x in (cx-12, cx+13): d.line((x, sol-45, x, sol-40), fill=LIT); d.line((x+4, sol-19, x+4, sol-14), fill=LIT)
    for y in (sol-34, sol-25): d.line((cx-32, y, cx-27, y), fill=LIT); d.line((cx+27, y+3, cx+32, y+3), fill=LIT)
    d.polygon(coupe(cx-26, sol-40, cx+26, sol-19, 7), fill=hx('0737ef'), outline=N); d.polygon(coupe(cx-24, sol-38, cx+24, sol-31, 5), fill=hx('0528a8'))
    for x, y in ((-18, -27), (10, -24), (16, -31), (-8, -23)): d.line((cx+x, sol+y, cx+x+5, sol+y), fill=hx('08acff'))
    d.rectangle((cx-5, sol-44, cx+5, sol-27), fill=BLOC, outline=N); d.line((cx-4, sol-43, cx-4, sol-28), fill=BORD); d.polygon(coupe(cx-10, sol-52, cx+10, sol-43, 3), fill=BLOC, outline=N); d.rectangle((cx-6, sol-50, cx+6, sol-47), fill=hx('08acff'))
    for x in (-9, 8): d.line((cx+x, sol-43, cx+x, sol-29), fill=hx('00d8d8')); d.line((cx+x+1, sol-43, cx+x+1, sol-31), fill=hx('ffffff'))
    d.rectangle((cx-1, sol-58, cx+1, sol-50), fill=hx('ffffff')); d.line((cx+2, sol-57, cx+2, sol-50), fill=hx('00d8d8')); return im, cx, sol

def etal(tons, biens):
    im = Image.new('RGBA', (66, 60)); d = ImageDraw.Draw(im); sol = 52; ombre(im, 6, 59, sol+1, 4); plaques(im, 6, sol-20, 59, sol-9, 'brun', 'lames', 1, 0); socle(im, 6, sol-9, 59, sol); d = ImageDraw.Draw(im)
    for k, c in enumerate(biens*4):
        x = 9+k*8
        if x < 54: d.polygon(coupe(x, sol-19, x+6, sol-13, 2), fill=hx(c), outline=N); d.point((x+4, sol-17), fill=hx('ffffff'))
    for x in (6, 56): d.rectangle((x, sol-36, x+3, sol-9), fill=PL['brun'][1], outline=N)
    for k in range(7):
        x = 2+k*9; a, b, c = PL[tons] if k % 2 == 0 else h('a8a8a8', 'dcdcdc', 'ffffff'); d.polygon([(x, sol-50), (x+8, sol-50), (x+8, sol-32), (x+4, sol-29), (x, sol-32)], fill=b, outline=N); d.line((x+7, sol-49, x+7, sol-33), fill=c); d.rectangle((x+1, sol-49, x+7, sol-45), fill=a)
    return im, 33, sol

def lampe():
    im = Image.new('RGBA', (44, 60)); d = ImageDraw.Draw(im); cx, sol = 22, 52; o = Image.new('RGBA', im.size); ImageDraw.Draw(o).polygon(coupe(cx-18, sol-8, cx+18, sol+7, 6), fill=(255, 190, 90, 60)); ImageDraw.Draw(o).polygon(coupe(cx-11, sol-5, cx+11, sol+4, 4), fill=(255, 220, 140, 80)); im.alpha_composite(o); d = ImageDraw.Draw(im)
    d.rectangle((cx-7, sol-44, cx-4, sol), fill=PL['brun'][1], outline=N); d.line((cx-5, sol-43, cx-5, sol-1), fill=PL['brun'][2]); d.rectangle((cx-9, sol-43, cx+5, sol-40), fill=PL['brun'][1], outline=N); d.line((cx+2, sol-39, cx+2, sol-36), fill=N)
    d.polygon([(cx-3, sol-33), (cx+2, sol-37), (cx+7, sol-33)], fill=hx('323238'), outline=N); d.rectangle((cx-2, sol-33, cx+6, sol-24), fill=hx('ff8a3c'), outline=N); d.rectangle((cx, sol-31, cx+4, sol-26), fill=hx('ffc070')); d.rectangle((cx+1, sol-30, cx+3, sol-26), fill=hx('f8e8b8')); d.line((cx+2, sol-33, cx+2, sol-24), fill=hx('323238')); return im, cx, sol

def caisse(t='brun'): im = Image.new('RGBA', (24, 28)); ombre(im, 3, 19, 24, 3); plaques(im, 3, 5, 19, 15, t, 'lames', 1, 0); socle(im, 3, 15, 19, 23); return im, 11, 23
def barriere(n):
    im = Image.new('RGBA', (n*12+6, 24)); d = ImageDraw.Draw(im); ombre(im, 0, n*12+3, 19, 2); d = ImageDraw.Draw(im)
    for y in (7, 13): d.rectangle((1, y, n*12+2, y+3), fill=PL['brun'][1], outline=N); d.line((2, y+1, n*12+1, y+1), fill=PL['brun'][2])
    for k in range(n+1): d.rectangle((k*12, 3, k*12+4, 18), fill=PL['brun'][1], outline=N); d.line((k*12+3, 4, k*12+3, 17), fill=PL['brun'][2])
    return im, 0, 18
POULE = '...##.... ..#RR#... .#aaa#... YaKaa###. .#aaaaab# .#abbaab# ..#aabb#. ...####.. ...Y.Y...'.split()
def poule(c=('ffffff', 'c8c8c8')):
    im = Image.new('RGBA', (13, 13)); ombre(im, 2, 9, 8, 3); px = im.load(); m = {'#': N, 'R': hx('e01c10'), 'a': hx(c[0]), 'b': hx(c[1]), 'Y': hx('ff9900'), 'K': N}
    for j, t in enumerate(POULE):
        for i, l in enumerate(t):
            if l != '.': px[i+1, j+1] = m[l]
    return im, 5, 10

def sol_ville(W, H, chemin, champ):
    """l'herbe sombre, ses touffes, et le pavé : des dalles qui s'effritent vers le bord"""
    r = random.Random(5); im = Image.new('RGBA', (W, H), hx('2e6a22')); d = ImageDraw.Draw(im)
    for _ in range(W*H//330):
        x, y = r.randrange(W), r.randrange(H); c = r.choice(('3c822c', '3c822c', '245718')); d.line((x, y, x, y+2), fill=hx(c)); d.line((x+2, y+1, x+2, y+2), fill=hx(c))
    for _ in range(46):
        x, y = r.randrange(W), r.randrange(H); c = r.choice(('ffce00', 'ffffff', 'ff5a3c')); d.point([(x, y-1), (x-1, y), (x+1, y), (x, y+1)], fill=hx(c)); d.point((x, y), fill=hx('e89a00'))
    pav = Image.new('RGBA', (W, H)); archi.dalles(pav, 0, 0, W-1, H-1, 'jour', 8); m = Image.new('1', (W, H)); q = ImageDraw.Draw(m)
    for x, y in chemin:
        bord = [(a, b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x+a, y+b) not in chemin]
        X, Y = x*16, y*16
        if bord and r.random() < .3: q.rectangle((X, Y, X+15, Y+7) if r.random() < .5 else (X, Y+8, X+15, Y+15), fill=1); q.rectangle((X+(0 if (x-1, y) in chemin else 8), Y, X+(15 if (x+1, y) in chemin else 7), Y+15), fill=1)
        else: q.rectangle((X, Y, X+15, Y+15), fill=1)
    p, s, t = m.load(), im.load(), pav.load()
    for y in range(H):
        for x in range(W):
            if p[x, y]: s[x, y] = N if any(0 <= x+a < W and 0 <= y+b < H and not p[x+a, y+b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) else t[x, y]
            elif y and p[x, y-1]: s[x, y] = hx('1a4010')
    x0, y0, x1, y1 = champ; d = ImageDraw.Draw(im); d.rectangle(champ, fill=hx('3c2010'), outline=N)
    for y in range(y0+4, y1-3, 9):
        d.line((x0+2, y+4, x1-2, y+4), fill=hx('241008'))
        for x in range(x0+4, x1-3, 5): d.line((x, y-2, x, y+4), fill=hx('dc9c00')); d.line((x+1, y-3, x+1, y+1), fill=hx('ffce00')); d.point((x-1, y), fill=hx('a06a00'))
    return im

# où chacun regarde (0 et 7 de face, 3 et 4 de dos)
REGARD = {('mineur', 160): 4, ('marchand', 182): 7, ('paysanne', 260): 1, ('capitaine', 214): 6, ('garde', 420): 1, ('garde', 26): 6, ('garde du port', 216): 6, ('bandit', 200): 4, ('paysan', 350): 3, ('garde de la montagne', 236): 6}
def scene(gens=True):
    """le sol, puis les objets : (pied, image, position), à poser du fond vers l'avant"""
    W, H = 448, 344; chemin = {(x, y) for x in range(28) for y in (8, 9)} | {(x, y) for x in range(9, 20) for y in range(10, 15)} | {(x, y) for x in (13, 14, 15) for y in range(15, 22)} | {(x, y) for x in range(28) for y in (19, 20)}
    im = sol_ville(W, H, chemin, (318, 208, 400, 262)); objets = []
    def met(piece, x, y): i, ax, sol = piece; objets.append((y, i, (x-ax, y-sol)))
    met(maison(120, 'creme', 'rouge', 46, etage=True, mot='TAVERNE', fleurs=True), 92, 126); met(maison(96, 'ocre', 'tuile'), 228, 126); met(maison(104, 'gris', 'brun', mot='FORGE'), 356, 126)
    met(maison(100, 'creme', 'tuile', fleurs=True), 76, 302); met(maison(56, 'ocre', 'brun', 36, 'planches'), 284, 302)
    met(fontaine(), 232, 200); met(etal('rouge', ['c60000', 'ff9900', '3cd200']), 176, 222); met(etal('nuit', ['ffce00', '00a0a8', 'dca070']), 288, 222)
    for x, y in ((150, 160), (310, 160), (146, 262), (12, 160), (436, 160)): met(lampe(), x, y)
    for k, (x, y, t) in enumerate(((160, 118, 0), (292, 112, 0), (434, 116, 1), (14, 112, 0), (12, 236, 0), (150, 286, 1), (428, 300, 0), (420, 208, 0), (436, 256, 0))): met(arbre(15+k % 3*2, FEUILLE2 if t else FEUILLE, k), x, y)
    for k, (x, y) in enumerate(((36, 198), (130, 200), (336, 296), (386, 300), (54, 186))): met(buisson(k), x, y)
    for x, y in ((418, 132), (402, 136), (412, 142), (150, 130), (24, 130)): met(caisse(), x, y)
    met(barriere(7), 316, 206); met(barriere(7), 316, 272)
    g = lambda n, x, y: gens and met((humain(n, n in ('garde', 'garde du port', 'garde de la montagne', 'forgeron', 'roi', 'mineur') or (n == 'paysan' and y < 200), REGARD.get((n, x), 0)), AXE, PIED), x, y)
    for a in (('garde', 26, 160), ('garde', 420, 158), ('tavernier', 112, 144), ('forgeron', 372, 146), ('capitaine', 214, 152), ('marchand', 182, 238), ('paysanne', 260, 150), ('mineur', 160, 238), ('roi', 234, 232), ('garde du port', 216, 250), ('paysan', 326, 158), ('bandit', 200, 274), ('paysanne', 96, 322), ('garde de la montagne', 236, 322), ('paysan', 350, 324)): g(*a)
    for x, y, c in ((272, 246, 0), (284, 238, 0), (126, 318, 0), (274, 326, 0), (242, 262, 1)): met(poule(('ffce00', 'e89a00') if c else ('ffffff', 'c8c8c8')), x, y)
    return im, sorted(objets, key=lambda o: o[0])
def ville():
    im, objets = scene()
    for y, i, p in objets: c = Image.new('RGBA', im.size); c.paste(i, p); im.alpha_composite(c)
    return im
if __name__ == '__main__': i = ville(); i.save(os.path.join(ICI, 'essai-ville.png')); print(i.size)
