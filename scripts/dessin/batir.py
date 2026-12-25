# Les bâtiments à l'échelle du jeu (un personnage = 24 px de haut, affiché x2), dans le style de l'utilisateur.
import sys; sys.dont_write_bytecode = True
# Mêmes règles que pieces.py ; en plus, tirées de ses autres dessins : un bloc = dessus clair + face sombre
# + une bande d'ombre dessous ; la pierre = de grandes dalles au reflet en L, joints sombres (pas noirs).
# python3 scripts/dessin/batir.py -> art/archives/planche-2-*.png (taille réelle, à corriger)
import os
from PIL import Image, ImageDraw
from pieces import piece, coupe, T, N, ICI, hx
T.update({k: [hx(c) for c in v] for k, v in {
    'neige': ('8fb4e6', 'dcecff', 'ffffff'), 'ardoise': ('1c2340', '2f3a63', '47568c'), 'turquoise': ('006d78', '00a0a8', '00d8d8'),
    'chaume': ('a06a00', 'd29b00', 'ffce00'), 'roc': ('3d3d3d', '636363', '868686'), 'planche': ('8c5a32', 'bf8750', 'dba86e'),
    'mur': ('6c6c6c', '808080', '989898'), 'cour': ('86684a', '9a7a58', 'ab8a66'),
    'lueur': ('ff9900', 'ffce00', 'fff0a0'), 'sapin': ('00401f', '007f46', '009954'), 'eau': ('052ec1', '0737ef', '08acff')}.items()})
R = {'plaines': dict(mur='creme', toit='rouge', bois='bois', verre='verre', pente=13, haut=44),
     'montagne': dict(mur='roc', toit='ardoise', bois='bois', verre='lueur', pente=24, haut=56),
     'port': dict(mur='planche', toit='turquoise', bois='nuit', verre='verre', pente=8, haut=36)}

def P(im, x0, y0, x1, y1, tons, c=0, l=1, o=1, bas=True): piece(im, coupe(x0, y0, x1, y1, c, bas), tons, l, o)

def dalles(im, x0, y0, x1, y1, tons, h=9, w=17):
    """un mur de pierre : dalles de largeurs variées, reflet en L, joints sombres ; contour noir dehors seulement"""
    d = ImageDraw.Draw(im); o, b, c = T[tons]; j = tuple(v*6//10 for v in o[:3])+(255,)
    d.rectangle((x0, y0, x1, y1), fill=j); motif = (1.0, .6, 1.3, .8, 1.1, .7)
    for r, y in enumerate(range(y1-h, y0-h, -h)):
        x = x0+1; k = r*2
        if y+h-1 <= y0+1: continue
        while x < x1:
            q = min(x+round(w*motif[k % 6]), x1); q = x1 if x1-q < 5 else q; t = max(y+1, y0+1); k += 1
            d.rectangle((x, t, q-1 if q < x1 else x1-1, y+h-1), fill=b); d.line((x, t, q-3, t), fill=c); d.line((x, t, x, y+h-3), fill=c); x = q+1
    d.rectangle((x0, y0, x1, y1), outline=N)

def lames(im, x0, y0, x1, y1, tons, pas=7, debout=False):
    """des planches : un joint sombre et un reflet par lame"""
    P(im, x0, y0, x1, y1, tons, 0, 0, 0); d = ImageDraw.Draw(im); o, b, c = T[tons]
    if debout:
        for x in range(x0+1, x1, pas): d.line((x, y0+1, x, y1-1), fill=c); d.line((x+pas-1, y0+1, x+pas-1, y1-1), fill=o) if x+pas-1 < x1 else 0
    else:
        for y in range(y0+1, y1, pas): d.line((x0+1, y, x1-1, y), fill=c); d.line((x0+1, y+pas-1, x1-1, y+pas-1), fill=o) if y+pas-1 < y1 else 0

def fenetre(im, cx, y, r, w=17, h=17):
    x = cx-w//2; P(im, x, y, x+w-1, y+h-1, r['bois'], 2); P(im, x+2, y+2, x+w-3, y+h-3, r['verre'], 1, 0, 2)
    d = ImageDraw.Draw(im); d.line((x+4, y+5, x+5, y+4), fill=T[r['verre']][2]); d.line((cx+3, y+5, cx+4, y+4), fill=T[r['verre']][2])
    d.line((cx, y+3, cx, y+h-4), fill=N); d.line((x+3, y+h//2, x+w-4, y+h//2), fill=N)
    P(im, x-2, y+h-2, x+w+1, y+h+2, r['bois'], 1, 1, 0)

def porte(im, cx, y, r, w=21, h=33):
    x = cx-w//2; P(im, x-3, y-3, x+w+2, y+h-1, 'pierre', 6, 1, 1, False); P(im, x, y, x+w-1, y+h-1, 'bois', 4, 1, 1, False)
    d = ImageDraw.Draw(im)
    for i in (7, 13): d.line((x+i, y+1, x+i, y+h-2), fill=N)
    for q in (y+7, y+h-9): P(im, x, q, x+w-1, q+4, 'nuit', 0, 1, 0)
    P(im, x+w-7, y+h//2, x+w-3, y+h//2+4, 'or', 1, 1, 0)

def tuiles(im, x0, y0, x1, y1, pente, tons, faite='bois', tw=15, th=10):
    f = [(x0+pente, y0), (x1-pente, y0), (x1, y1-3), (x1, y1), (x0, y1), (x0, y1-3)]
    m = Image.new('1', im.size); ImageDraw.Draw(m).polygon(f, fill=1); ImageDraw.Draw(im).polygon(f, fill=N)
    n = (y1-y0)//th; cx = (x0+x1)//2
    for r in range(n+1, -1, -1):
        y = y1-(n-r)*th-th; dec = 0 if (n-r) % 2 else tw//2
        for k in range(-(x1-x0)//tw//2-2, (x1-x0)//tw//2+3):
            x = cx-tw//2+k*(tw-1)+dec; piece(im, [(x, y-4), (x+tw-1, y-4), (x+tw-1, y+th-4), (x+tw-5, y+th), (x+4, y+th), (x, y+th-4)], tons, 1, 2, 1, m)
    ImageDraw.Draw(im).polygon(f, outline=N)
    if faite: P(im, x0+pente-4, y0-4, x1-pente+4, y0+3, faite, 2, 1, 2)

def planches_toit(im, x0, y0, x1, y1, pente, tons, faite):
    """le premier toit : des bottes de chaume ou des planches, en trois rangs"""
    n = 3; h = (y1-y0)//n
    for r in range(n-1, -1, -1):
        a, b = y0+r*h, (y0+(r+1)*h+2 if r < n-1 else y1); g = lambda y: round(pente*(1-(y-y0)/(y1-y0)))
        piece(im, [(x0+g(a), a), (x1-g(a), a), (x1-g(b), b), (x0+g(b), b)], tons, 1, 2)
        d = ImageDraw.Draw(im); cx = (x0+x1)//2
        for k in range(-9, 10):
            x = cx+k*9+(r % 2)*4
            if x0+g(a)+3 < x < x1-g(a)-3: d.line((x, b-5, x, b-1), fill=N)
    P(im, x0+pente-4, y0-4, x1-pente+4, y0+3, faite, 2, 1, 2)

def neige(im, x0, x1, y, pente, h, bas):
    """la neige tenue sur le haut du toit ; son bord descend en marches"""
    f = [(x0+pente-5, y-1), (x0+pente-2, y-6), (x1-pente+2, y-6), (x1-pente+5, y-1)]
    g = lambda q: round(pente*(1-(q-y)/h)); cx = (x0+x1)//2; pts = []; x = x1-g(y+bas)-1; k = 0; marches = (0, 6, 2, 9, 3, 7, 1)
    f.append((x1-g(y+bas)+2, y+bas)); 
    while x > x0+g(y+bas)+9:
        q = y+bas+marches[k % 7]; pts += [(x, q), (x-6, q)]; x -= 9; k += 1
    f += pts+[(x0+g(y+bas)-2, y+bas)]; piece(im, f, 'neige', 1, 2)

def cheminee(im, x, y, h, r):
    P(im, x, y+4, x+11, y+h, 'pierre', 0, 1, 3); P(im, x-2, y, x+13, y+6, 'pierre', 1, 1, 1); ImageDraw.Draw(im).line((x+2, y+2, x+9, y+2), fill=N)
    if r is R['montagne']: P(im, x-2, y-3, x+13, y+1, 'neige', 1, 1, 1)

def mur(im, r, x0, y0, x1, y1):
    if r['mur'] == 'roc': dalles(im, x0, y0, x1, y1, 'roc')
    elif r['mur'] == 'planche': lames(im, x0, y0, x1, y1, 'planche', 6)
    else: P(im, x0, y0, x1, y1, r['mur'], 0, 0, 2)
    d = ImageDraw.Draw(im); o = Image.new('RGBA', im.size); ImageDraw.Draw(o).rectangle((x0+1, y0+1, x1-1, y0+5), fill=(0, 0, 0, 80)); im.alpha_composite(o)

def ponton(im, x0, x1, y, h=11):
    """le port se bâtit sur l'eau : un plancher (dessus clair, tranche sombre) et ses pieux"""
    for x in range(x0+4, x1-6, max(12, (x1-x0-12)//4)): P(im, x, y+h, x+6, y+h+13, 'bois', 0, 1, 2)
    lames(im, x0, y, x1, y+h, 'planche', 8, True); P(im, x0, y+h, x1, y+h+4, 'bois', 0, 0, 1)

def maison(nom, etat):
    """etat 1 cabane, 2 maison, 3 grande maison : la porte ne bouge pas, tout pousse autour d'elle"""
    r = R[nom]; W, H = 148, 176; im = Image.new('RGBA', (W, H)); cx = W//2; sol = H-24
    L = {1: 52, 2: 100, 3: 116}[etat]; x0, x1 = cx-L//2, cx+L//2; mh = 45; etage = 34 if etat == 3 else 0; b = r['bois']
    if nom == 'port': ponton(im, x0-10, x1+10, sol-4)
    else: o = Image.new('RGBA', im.size); ImageDraw.Draw(o).rectangle((x0-1, sol+1, x1+1, sol+5), fill=(0, 0, 0, 161)); im.alpha_composite(o)
    haut = sol-mh; mur(im, r, x0, haut, x1, sol)
    if nom == 'plaines':
        if etat > 1: P(im, x0-1, sol-8, x1+1, sol, 'pierre', 1, 1, 2); P(im, x0+3, sol-25, x1-3, sol-21, b, 0, 1, 1)
        else: P(im, x0+3, sol-17, x1-3, sol-13, b, 0, 1, 1)
    coins = 'pierre' if nom == 'montagne' else b
    for x in (x0-1, x1-5): P(im, x, haut, x+6, sol-(7 if nom == 'plaines' and etat > 1 else 0), coins, 0, 1, 2)
    if etat > 1:
        for x in (cx-31, cx+31): fenetre(im, x, haut+11, r)
    if etage:
        a0, a1, ah = x0-4, x1+4, haut-etage; mur(im, r, a0, ah, a1, haut+3)      # l'étage avance un peu sur la rue
        for x in (a0-1, a1-5): P(im, x, ah, x+6, haut+3, coins, 0, 1, 2)
        for x in (cx-36, cx, cx+36)[::1 if nom == 'plaines' else 2]: fenetre(im, x, ah+9, r)
        P(im, a0-2, haut, a1+2, haut+5, coins, 1, 1, 2); x0, x1, haut = a0, a1, ah
    porte(im, cx, sol-32, r)
    th = r['haut']-(14 if etat == 1 else 0); t0, t1, ty = x0-7, x1+7, haut+5; p = r['pente'] if etat > 1 else r['pente']*2//3
    if etat == 1: planches_toit(im, t0, ty-th, t1, ty, p, {'plaines': 'chaume', 'montagne': 'bois', 'port': 'planche'}[nom], 'bois')
    else: tuiles(im, t0, ty-th, t1, ty, p, r['toit'], {'plaines': 'bois', 'montagne': 'pierre', 'port': 'nuit'}[nom])
    if nom == 'montagne': neige(im, t0, t1, ty-th, p, th, 9 if etat == 1 else 16)
    if etat > 1: cheminee(im, cx-L//2+10, ty-th-14, 30, r)
    if etat == 3: signe(im, nom, cx, ty, th, r, sol, x0, x1)
    return im

def lucarne(im, cx, y, r, w=30, h=22):
    """un pignon : un petit mur, deux gros chevrons de bois ; y = son pied"""
    a, b, s = cx-w//2, cx+w//2, y-h; piece(im, [(a, y), (a, s), (cx, s-w//2+2), (b, s), (b, y)], 'creme', 0, 1)
    piece(im, [(a-5, s+3), (cx, s-w//2-3), (b+5, s+3), (b+5, s+8), (b+2, s+8), (cx, s-w//2+5), (a-2, s+8), (a-5, s+8)], r['bois'], 1, 1); P(im, a-2, y-2, b+2, y+2, r['bois'], 1, 1, 0)

def signe(im, nom, cx, ty, th, r, sol, x0, x1):
    """ce qui dit le royaume : une lucarne aux plaines, un blason en montagne, un fanion et une bouée au port"""
    d = ImageDraw.Draw(im)
    if nom == 'plaines':
        lucarne(im, cx, ty-9, r); fenetre(im, cx, ty-29, r, 15, 15)
        for x in (cx-31, cx+31):
            P(im, x-10, sol-21, x+10, sol-15, 'sapin', 2, 1, 1)
            for i in (-7, -2, 3): d.rectangle((x+i, sol-20, x+i+2, sol-18), fill=T['rouge'][2]); d.point((x+i+1, sol-19), fill=T['or'][2])
    elif nom == 'montagne':
        piece(im, [(cx-10, ty+4), (cx+10, ty+4), (cx+10, ty+17), (cx, ty+26), (cx-10, ty+17)], 'or', 1, 2)
        piece(im, [(cx-6, ty+18), (cx, ty+8), (cx+6, ty+18)], 'nuit', 0, 1)
    else:
        P(im, cx+34, ty-th-30, cx+37, ty-th-2, 'bois', 0, 1, 0); piece(im, [(cx+37, ty-th-30), (cx+53, ty-th-24), (cx+37, ty-th-18)], 'rouge', 1, 1)
        P(im, cx-9, ty+5, cx+9, ty+23, 'rouge', 5, 1, 1); P(im, cx-4, ty+10, cx+4, ty+18, 'planche', 2, 0, 1)
        for x, y in ((cx-1, ty+6), (cx-1, ty+19), (cx-8, ty+13), (cx+5, ty+13)): d.rectangle((x, y, x+(3 if x != cx-1 else 2), y+(3 if x == cx-1 else 2)), fill=T['blanc'][2])

# --- le château : chaque pièce est posée du fond vers l'avant, selon son pied au sol ---
def creneaux(im, x0, x1, y, tons='pierre', w=8, trou=6):
    n = (x1-x0+trou)//(w+trou); reste = x1-x0-(n*(w+trou)-trou)
    for k in range(n): a = x0+reste//2+k*(w+trou); P(im, a, y-7, a+w, y+2, tons, 1, 1, 2)

def tour(im, cx, pied, h, w=40, toit='rouge', porte_h=0):
    """porte_h : la hauteur du chemin de ronde qui arrive sur elle (une porte y donne)"""
    x0, x1 = cx-w//2, cx+w//2; dalles(im, x0, pied-h, x1, pied, 'mur'); P(im, x0-2, pied-7, x1+2, pied, 'roc', 1, 1, 2); y = pied-h-9
    if toit: piece(im, [(cx-1, y-46), (cx+1, y-46), (x1+2, y-2), (x1+2, y), (x0-2, y), (x0-2, y-2)], toit, 2, 5)
    if toit:
        d = ImageDraw.Draw(im)
        for q in (y-13, y-27):
            g = round((w//2+2)*(q-(y-46))/44); d.line([(cx-g+1, q-3), (cx-g//2, q), (cx+g//2, q), (cx+g-1, q-3)], fill=N)
        P(im, cx-1, y-62, cx+1, y-44, 'bois', 0, 0, 0); piece(im, [(cx+1, y-62), (cx+16, y-57), (cx+1, y-52)], 'or', 1, 1)
    P(im, x0-4, pied-h-10, x1+4, pied-h+3, 'pierre', 1, 1, 3); creneaux(im, x0-4, x1+4, pied-h-9)
    if porte_h: P(im, cx-8, pied-porte_h-22, cx+8, pied-porte_h, 'pierre', 4, 1, 1, False); P(im, cx-5, pied-porte_h-19, cx+5, pied-porte_h, 'nuit', 3, 0, 2, False)
    else: P(im, cx-4, pied-h+15, cx+4, pied-h+33, 'nuit', 2, 0, 2)

def courtine(im, x0, x1, pied, h, vus):
    """vus : les bouts de mur entre deux pièces ; les créneaux se centrent sur chacun, aucun n'est coupé"""
    dalles(im, x0, pied-h, x1, pied, 'mur'); P(im, x0, pied-7, x1, pied, 'roc', 0, 1, 2)
    lames(im, x0, pied-h-13, x1, pied-h, 'roc', 13, True)
    for a, b in vus: creneaux(im, a, b, pied-h)

def lateral(im, x, y0, y1, h, w=22):
    """un mur qui s'éloigne : on n'en voit que le dessus, le chemin de ronde et ses deux rangs de créneaux"""
    lames(im, x, y0-h, x+w, y1-h, 'roc', 13)
    for y in range(y0-h+9, y1-h-4, 13):
        for a in (x-3, x+w-4): P(im, a, y-7, a+7, y+2, 'pierre', 1, 1, 2)

def banniere(im, cx, y, h=30, tons='rouge'):
    piece(im, [(cx-7, y), (cx+7, y), (cx+7, y+h), (cx, y+h-6), (cx-7, y+h)], tons, 1, 2); P(im, cx-9, y-2, cx+9, y+1, 'or', 1, 0, 0); P(im, cx-3, y+8, cx+3, y+15, 'or', 2, 1, 1)

def chateau():
    W, H = 372, 366; im = Image.new('RGBA', (W, H)); cx = W//2; fond, avant = 196, H-10; g, d_ = 40, W-40
    s = Image.new('RGBA', im.size); q = ImageDraw.Draw(s); q.rectangle((g-20, avant-2, d_+20, avant+6), fill=(0, 0, 0, 161)); im.alpha_composite(s)
    c = ImageDraw.Draw(im); dalles(im, g, fond-1, d_, avant-40, 'cour', 16, 24)        # la cour
    courtine(im, g, d_, fond, 44, [(g+25, cx-67), (cx+67, d_-25)])
    for x in (g, d_): tour(im, x, fond+4, 74, porte_h=44)
    k = fond+38; s = Image.new('RGBA', im.size); ImageDraw.Draw(s).rectangle((cx-66, k, cx+66, k+6), fill=(0, 0, 0, 161)); im.alpha_composite(s)
    dalles(im, cx-62, k-108, cx+62, k, 'mur'); P(im, cx-64, k-7, cx+64, k, 'roc', 1, 1, 2)          # le donjon
    r = R['plaines']
    for x in (cx-40, cx, cx+40): fenetre(im, x, k-96, r, 17, 21)
    P(im, cx-65, k-68, cx+65, k-62, 'pierre', 1, 1, 2)
    for x in (cx-40, cx+40): banniere(im, x, k-58)
    tuiles(im, cx-72, k-156, cx+72, k-104, 22, 'rouge', 'or')
    lucarne(im, cx, k-112, r); P(im, cx-8, k-131, cx+8, k-115, 'or', 4, 1, 2); c.line((cx, k-128, cx, k-123), fill=N); c.line((cx, k-123, cx+4, k-123), fill=N)
    porte(im, cx, k-37, r, 25, 38)
    for x in (g-11, d_-11): lateral(im, x, fond+4, avant, 44)
    courtine(im, g, d_, avant, 44, [(g+25, cx-38), (cx+38, d_-25)])
    for x in (cx-92, cx+92): banniere(im, x, avant-39, 28, 'nuit')
    for x in (g, d_): tour(im, x, avant+2, 74)
    p = avant+3; dalles(im, cx-33, p-62, cx+33, p, 'mur'); P(im, cx-37, p-74, cx+37, p-60, 'pierre', 1, 1, 3); creneaux(im, cx-37, cx+37, p-73)     # le châtelet
    P(im, cx-21, p-49, cx+21, p, 'roc', 9, 1, 2, False); P(im, cx-16, p-44, cx+16, p, 'nuit', 7, 0, 0, False); c = ImageDraw.Draw(im)
    for x in range(cx-10, cx+13, 5): c.line((x, p-41, x, p-16), fill=T['pierre'][1]); c.point((x, p-15), fill=T['pierre'][2])
    for y in range(p-36, p-15, 7): c.line((cx-14, y, cx+14, y), fill=T['pierre'][0])
    return im

# --- les objets : la recette du bloc (dessus clair, face sombre, ombre dessous) ---
def ombre(im, x0, x1, y, h=4): s = Image.new('RGBA', im.size); ImageDraw.Draw(s).rectangle((x0, y, x1, y+h), fill=(0, 0, 0, 161)); im.alpha_composite(s)

def objets():
    im = Image.new('RGBA', (300, 60)); d = ImageDraw.Draw(im); y = 52
    ombre(im, 4, 27, y); lames(im, 4, y-27, 27, y-12, 'planche', 5); P(im, 4, y-12, 27, y, 'bois', 0, 1, 2); P(im, 13, y-15, 18, y-7, 'or', 1, 1, 1)                 # la caisse
    ombre(im, 36, 53, y); P(im, 36, y-24, 53, y, 'bois', 4, 1, 3); [d.line((x, y-23, x, y-1), fill=N) for x in (42, 47)]; [P(im, 36, q, 53, q+4, 'pierre', 0, 1, 1) for q in (y-20, y-8)]     # le tonneau
    ombre(im, 62, 97, y); P(im, 62, y-22, 97, y-9, 'pierre', 4, 1, 1); P(im, 67, y-19, 92, y-12, 'eau', 3, 1, 1); dalles(im, 62, y-12, 97, y, 'roc', 6, 9)             # le puits
    for x in (63, 92): P(im, x, y-41, x+4, y-15, 'bois', 0, 1, 1)
    tuiles(im, 58, y-50, 101, y-36, 9, 'rouge', 'bois', 11, 7)
    ombre(im, 110, 165, y); lames(im, 110, y-24, 165, y-11, 'planche', 7, True); P(im, 110, y-11, 165, y, 'bois', 0, 1, 2)                                   # l'étal
    for x, t in ((116, 'rouge'), (124, 'rouge'), (120, 'rouge'), (136, 'chaume'), (144, 'chaume'), (152, 'vert')): P(im, x, y-23, x+7, y-16, t, 2, 1, 1)
    for x in (110, 161): P(im, x, y-41, x+4, y-9, 'bois', 0, 1, 1)
    for k in range(8): piece(im, [(107+k*8, y-50), (115+k*8, y-50), (115+k*8, y-38), (112+k*8, y-34), (110+k*8, y-34), (107+k*8, y-38)], 'blanc' if k % 2 else 'rouge', 1, 1)
    ombre(im, 176, 211, y); P(im, 176, y-46, 211, y-31, 'roc', 5, 1, 1); P(im, 187, y-44, 200, y-37, 'nuit', 2, 0, 1); dalles(im, 176, y-34, 211, y, 'roc', 8, 13); P(im, 183, y-24, 204, y, 'nuit', 5, 0, 0, False)  # la forge
    piece(im, [(186, y-1), (186, y-8), (190, y-15), (193, y-11), (196, y-18), (201, y-8), (201, y-1)], 'or', 0, 2); piece(im, [(190, y-1), (191, y-6), (194, y-9), (197, y-5), (197, y-1)], 'rouge', 1, 0)
    ombre(im, 219, 242, y); piece(im, [(215, y-19), (244, y-19), (244, y-13), (236, y-11), (236, y-6), (242, y-3), (242, y), (220, y), (220, y-3), (226, y-6), (226, y-11)], 'pierre', 1, 2)  # l'enclume
    ombre(im, 254, 281, y); P(im, 266, y-20, 270, y, 'bois', 0, 1, 1); P(im, 254, y-38, 282, y-18, 'planche', 3, 1, 2); d.line((259, y-31, 276, y-31), fill=T['bois'][0]); d.line((259, y-26, 272, y-26), fill=T['bois'][0])   # le panneau
    return im

def evolution():
    im = Image.new('RGBA', (148*3, 176*3))
    for j, n in enumerate(R):
        for i in (1, 2, 3): im.alpha_composite(maison(n, i), (148*(i-1), 176*j))
    return im

if __name__ == '__main__':
    for n, f in (('maisons', evolution), ('chateau', chateau), ('objets', objets)): i = f(); i.save(os.path.join(ICI, f'planche-2-{n}.png')); print(n, i.size)
