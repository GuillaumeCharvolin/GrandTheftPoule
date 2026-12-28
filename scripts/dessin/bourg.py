"""Les maisons ordinaires, posées sur l'île : sa parcelle (`plan.B`, la place du plus grand stade), son seuil jusqu'au chemin, et ce qui vit autour (potager, clôture, bûches ; aux montagnes, le rocher auquel elle s'adosse ; au port, un filet qui sèche).
Les maisons sont celles de `village.py`, vues sans objection ; ce fichier ne dessine que ce qui les entoure. Les bâtiments à part (taverne, moulins, palais…) gardent leur place vide : chacun aura son idée."""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import plan as PL
from arbres import gam, N
U = 160; NOMS = ('maison', 'grange', 'bergerie', 'noble', 'ecurie')
def graine(b): return zlib.crc32(b['nom'].encode())
def pays(b): return b['ou'] if b['ou'] in ('plaines', 'port', 'montagnes') else 'hors' if b['ou'] == 'guilde' else 'plaines'
def usage(b): return 'roi' if b['sorte'] in ('noble', 'ecurie') else 'maison' if b['sorte'] == 'maison' else 'recolte'      # ce que dit le toit (`couvertures.USAGES`)
@functools.lru_cache(None)
def maison(stade, p, var, u='maison'):
    import village as VI
    im, ox, oy = VI.usage(u)(VI.maison_nue)(stade, p, var=var); return im, ox, oy, tuple(im.portes[-1]) if im.portes else None
@functools.lru_cache(None)
def grange(p, stade=1, u='recolte'):
    import village as VI
    im, ox, oy = VI.usage(u)(VI.grange.__wrapped__)(stade, p); return im, ox, oy
def choix(b):
    """le stade (la ville est plus riche que le hameau) et la forme : jamais deux voisines pareilles, la porte du côté du chemin"""
    g = graine(b); r = random.Random(g); ville = b['ou'] in ('port', 'guilde') or b['ou'] == 'plaines' and b['y'] > 53 or b['ou'] == 'montagnes' and b['x'] > 44; st = r.choice((2, 2, 2, 3, 1) if ville else (1, 1, 2)); st = 3 if b['sorte'] == 'noble' else st
    rang = sorted((q for q in PL.B if q['sorte'] == 'maison' and math.dist((q['x'], q['y']), (b['x'], b['y'])) < 7), key=lambda q: q['x']); k = rang.index(b) if b in rang else 0
    return st, {'e': (3, 5)[g % 2], 'o': (4, 6)[g % 2]}.get(b['porte'], (0, 2, 1)[k % 3])
def pied(b): return b['x'], b['y']+b['h']/2-.06
def seuil(b):
    """du pas de la porte au chemin le plus proche"""
    x, y = pied(b); st, v = choix(b); w = 34+8*st
    if b['sorte'] in ('maison', 'noble'):
        im, ox, oy, q = maison(st, pays(b), v, usage(b))
        a = (x+(-(w-19) if v == 0 else w-19 if v == 1 else 0)/U, y) if v < 3 else (x+(1 if v in (3, 5) else -1)*(w+(8 if v < 5 else -8)+10)/U, y-.14)
    else: a = (x-(.35 if b['sorte'] != 'ecurie' else 0), y)
    return a, min((q for _, q in chemins()), key=lambda q: math.dist(a, q)+(.6 if q[1] < a[1]-.1 else 0))
@functools.lru_cache(None)
def chemins(): return [(n, q) for n, _, p in PL.R for q in PL.echantillon(PL.lisse(p), .12)]
def seuils(s):
    """la terre battue, de la porte au chemin : elle s'ajoute aux sentiers avant qu'on peigne le sol"""
    C = s.C
    for b in PL.B:
        if b['sorte'] not in NOMS or not (s.cadre[0]-2 < b['x'] < s.cadre[2]+2 and s.cadre[1]-2 < b['y'] < s.cadre[3]+2): continue
        a, c = seuil(b); L_ = [a, c]; X, Y = C.X*U-s.gx, C.Y*U-s.gy; g = PL.bruit(C.X, C.Y, .22, graine(b) % 97); e = np.full(X.shape, 1e9); t = np.zeros(X.shape); u = 0
        if b['sorte'] in ('maison', 'noble') and c[1] < a[1]-.3: x_ = b['x']+math.copysign((34+8*choix(b)[0]+26)/U, c[0]-b['x']); L_ = [a, (a[0]+(x_-a[0])*.35, a[1]+.1), (x_, a[1]-.06), (x_, a[1]-.6), c]      # le chemin est derrière : le sentier fait le tour de la maison
        P_ = [np.array(s.P(*p), float) for p in (PL.lisse(L_) if len(L_) > 2 else L_)]; tot = max(1., sum(math.dist(p, q) for p, q in zip(P_, P_[1:])))
        for p, q in zip(P_, P_[1:]): d = q-p; l = max(1e-3, math.hypot(*d)); k_ = np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1])/l**2, 0, 1); f = np.hypot(X-p[0]-k_*d[0], Y-p[1]-k_*d[1]); z = f < e; e[z] = f[z]; t[z] = ((u+k_*l)/tot)[z]; u += l
        m = e < 12+9*(1-t)**2+t*5+(g-.5)*9; C.route[1] |= m & ~C.riv & ~C.lac
TERRE = gam('33200f 50351b 6d4a28 8a6238'); FEUILLE = gam('0c3018 1a5a28 34862f 63b040'); LEGUME = {'chou': gam('17503a 3f8f5c 86c88a'), 'courge': gam('8a4212 d87a1e f8b048'), 'carotte': gam('1a5a28 3f9a34 86cc50')}
@functools.lru_cache(None)
def potager(g, w=78, h=50):
    """un carré de terre retournée, d'un seul tenant : trois buttes au jour, l'ombre des sillons entre elles, un gros légume tous les deux pas"""
    r = random.Random(g*13+1); W, H = w+8, h+10; a = np.zeros((H, W, 4), np.uint8); Y, X = np.mgrid[:H, :W]; q = [r.uniform(0, 6) for _ in range(4)]
    f = lambda x, i: 1.6*math.sin(x*.19+q[i])+1.1*math.sin(x*.47+q[3-i]); bord = np.vectorize(f); m = (X-4 > bord(Y, 0)) & (X < W-4+bord(Y, 1)) & (Y-4 > bord(X, 2)) & (Y < H-5+bord(X, 3))
    e = h/3; v = ((Y-5+bord(X, 1)*.5) % e)/e; k = np.where(v < .2, 0, np.where(v < .46, 3, np.where(v < .78, 2, 1))); motte = np.vectorize(lambda x, y: (x*7+y*13+x*y) % 29)(X//3, Y//2); k = np.where((motte == 3) & (k > 0), k-1, np.where((motte == 11) & (k < 3) & (k > 0), k+1, k))
    a[m] = np.concatenate([np.array([c[:3] for c in TERRE])[k], np.full((H, W, 1), 255)], -1)[m].astype(np.uint8); o = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); a[o, :3] = TERRE[0][:3]; im = Image.fromarray(a)
    L = {'chou': ('..####..', '.#2221#.', '#121221#', '#212112#', '#011221#', '#001110#', '.#0010#.', '..####..'), 'courge': ('....f...', '..##f#..', '.#1221#.', '#112321#', '#112221#', '#011211#', '.#0010#.', '..####..'), 'carotte': ('2..1..2.', '.1.2.1..', '01212120', '.012110.', '..0110..', '..#oo#..', '...##...', '........')}
    for i in range(3):
        n = r.choice(list(L)); C = LEGUME[n]
        for x in range(8+r.randint(0, 3), w-5, 13):
            if r.random() < .08: continue
            for j, l in enumerate(L[n]):
                for u, c in enumerate(l):
                    if c != '.': im.putpixel((x+u, round(5+i*e+e*.42)-5+j), N if c == '#' else FEUILLE[2] if c == 'f' else LEGUME['courge'][1] if c == 'o' else (255, 220, 130, 255) if c == '3' else C[int(c)])
    return im
@functools.lru_cache(None)
def filet():
    """le filet qui sèche entre deux perches : ses mailles, ses flotteurs de liège"""
    import copies as CO
    w, h = 74, 44; im = Image.new('RGBA', (w, h)); C_ = gam('5a4a32 a08a5c d8c898'); L_ = gam('7a3c1c c8743a f0b070'); px = im.putpixel; f = lambda x: 9+round(7*math.sin((x-8)/(w-17)*math.pi)); 
    for x in range(8, w-8):
        y0, y1 = f(x), f(x)+19+round(3*math.sin(x*.4))
        for y in range(y0, y1):
            if (x+y) % 6 == 0 or (x-y) % 6 == 0: px((x, y), C_[1 if (x+y) % 6 else 2])
        px((x, y0), C_[2]); px((x, y0+1), C_[0]); px((x, y1), C_[0])
    for x in range(13, w-10, 10):
        for i, j, c in ((0, 0, 1), (1, 0, 2), (2, 0, 2), (0, 1, 0), (1, 1, 1), (2, 1, 1)): px((x+i, f(x)-1+j), L_[c])
        for i in range(-1, 4): px((x+i, f(x)-2), N) if 0 <= i <= 2 else None; px((x+i, f(x)+1), N) if 0 <= i <= 2 else None
        px((x-1, f(x)-1), N); px((x-1, f(x)), N); px((x+3, f(x)-1), N); px((x+3, f(x)), N)
    p = CO.piquet(36, 2.6); [CO.pose(im, p, x, h-3) for x in (7, w-8)]; return im
def prends(n):
    import reserve as RS
    if n not in MEMO: i = RS.prends(n); MEMO[n] = i.crop(i.getbbox())
    return MEMO[n]
MEMO = {}
def poser(s, ok, at):
    """toutes les maisons de la vue ; `ok` : là où rien d'autre ne gêne"""
    import copies as CO, monde as M
    (x0, y0, x1, y1) = s.cadre; dur = np.zeros((s.h, s.w), bool); autour = dur.copy(); R = s.C.route[1]|s.C.route[2]|s.C.route[3]|s.eau|s.dalles; CL4 = CO.cloture(4)
    def libre(x, y, l, h): a = R[max(0, int(y-h)):max(0, int(y)), max(0, int(x-l/2)):max(0, int(x+l/2))]; b = dur[max(0, int(y-h)):max(0, int(y)), max(0, int(x-l/2)):max(0, int(x+l/2))]; return a.size and not a.any() and not b.any()
    def prend(x, y, l, h): dur[max(0, int(y-h)):max(0, int(y)), max(0, int(x-l/2)):max(0, int(x+l/2))] = True
    L = [b for b in PL.B if b['sorte'] in NOMS and x0-2 < b['x'] < x1+2 and y0-2 < b['y'] < y1+2]
    for b in L:
        x, y = map(round, s.P(*pied(b))); g = graine(b); r = random.Random(g); p = pays(b); st, v = choix(b); w = 34+8*st; k = -1 if v in (1, 3, 5) else 1
        if b['sorte'] in ('maison', 'noble'):
            im, ox, oy, _ = maison(st, p, v, usage(b)); s.image(im, x, y, ox, oy); prend(x, y, 2*w+6, 60)      # k : le côté sans porte
            if p == 'montagnes':      # la maison s'adosse à la roche (`rochers`, la roche choisie) : un bloc haut derrière, un petit qui descend devant
                i, cx, cy = M.gros(96, 118+g % 30, g % 5, b['y'] < 11); s.image(i, x+k*(w+4), y-34, cx, cy); i, cx, cy = M.amas(52, 34, g % 7); s.image(i, x+k*(w+36), y-12, cx, cy); prend(x+k*(w+30), y, 90, 50)
        else:
            im, ox, oy = grange(p, 2 if p == 'montagnes' else 1, usage(b)); s.image(im, x-56, y, ox, oy); im, ox, oy, _ = maison(1, p, 2 if g % 2 else 1, 'roi' if b['sorte'] == 'ecurie' else 'maison'); s.image(im, x+62, y-26, ox, oy); prend(x, y, 250, 70)
            q_ = CO.cloture(5); s.image(q_[0], x+110, y+4, q_[1], q_[2])
        fait = 0
        import cours as CR; veut = 'filet' if p == 'port' and g % 2 else 'potager' if p == 'montagnes' or (g//3) % 3 == 1 else 'travail'      # UNE cour par maison, qui s'enrichit avec elle (R, 28/12) : la cour de travail, sa préférée ; ici et là un potager ; au port, le filet qui sèche
        for q, bas in ((k, -10), (-k, -10), (k, 14), (-k, 14), (k, 34), (-k, 34)):
            if fait or b['sorte'] not in ('maison', 'noble') or p == 'montagnes' and (q == k or b['sorte'] != 'maison'): continue
            for sorte in dict.fromkeys((veut, 'potager')):
                l = {'filet': 80, 'potager': (92, 104, 108)[st-1], 'travail': (92, 104, 116)[st-1]}[sorte]; t = y+bas; u = next((v for v in (x+q*(w+10+l//2), x+q*(w+62+l//2)) if libre(v, t, l, 58 if st < 3 else 66)), None)      # contre la maison, sinon de l'autre côté de son sentier
                if u is None: continue
                fait = 1; prend(u, t, l, 66); autour[max(0, int(t-66)):max(0, int(t+44)), max(0, int(u-l/2-24)):max(0, int(u+l/2+24))] = True      # rien ne pousse devant une cour
                if sorte == 'filet': i = filet(); s.image(i, u, t-10, i.width//2, i.height-3)
                else: i, cx, cy = CR.cour(sorte, st); s.image(i, u-(5 if sorte == 'travail' and st > 1 else 0), t, cx, cy)
                break
        for q in (-k, k):      # de l'autre côté, un arbre fruitier ou un tonneau
            if b['sorte'] != 'maison' or p == 'montagnes': break
            u, t = x+q*(w+56), y-20
            if g % 2 and libre(u, t, 70, 50): import arbres as A; s.image(M.arbre_('6C'), u, t, A.CX, A.SOL); prend(u, t, 70, 50); break
            if libre(x+q*(w+22), y-2, 34, 26): i = prends('le tonneau'); s.image(i, x+q*(w+16), y-8, i.width//2, i.height-2); prend(x+q*(w+20), y, 40, 30); break
    return dur | autour
