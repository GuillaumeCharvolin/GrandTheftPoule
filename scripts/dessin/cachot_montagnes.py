"""Le cachot des montagnes, TROIS ESQUISSES à choisir (1/1/2027) : a, la paroi aux cellules ; b, l'aiguille ; c, les cages sous le pont. Assemblées avec les pièces du château, du trésor et du cachot des plaines.
python3 cachot_montagnes.py a|b|c <png>"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trone as T
from trone import *
import copies_mur as CM, grue as GR, sols as SO, cachot3 as C3      # cachot3 donne le fond d'une cellule à l'arche
from facades import FER
from multiprocessing import Pool
F = np.array([q[:3] for q in C3.rgb(FER)]).astype(int)
def cellule():
    """la cellule du cachot validé (`cachot3.porte_cellule`), dans la pierre claire des montagnes"""
    ep, ouv, ht = 6, 24, 43; a = RP.arche(ouv, ht, 'cellule', None, 'montagnes', ep=ep).astype(int); b = np.array(C3.porte_cellule())[1:-1, 1:-1] if np.array(C3.porte_cellule()).shape[0] > a.shape[0] else np.array(C3.porte_cellule()); H_, W_ = a.shape[:2]
    e = np.round((1-np.sqrt(np.maximum(0, 1-((np.arange(W_)-W_/2+.5)/(ouv/2))**2)))*ouv/2*.58).astype(float); Y, X = np.mgrid[:H_, :W_]; m = (X >= ep) & (X < ep+ouv) & (Y >= ep+e[None]); b = b[:H_, :W_].astype(int); a[m] = b[m]; return a.astype(np.uint8)
GLACE = np.array([(18, 44, 88), (44, 100, 156), (92, 164, 210), (160, 218, 240), (232, 250, 255)], float)
def roche(k):
    """un rocher de la montagne ; sorte 2 : le même, en glace ; sorte 3 : un seul bloc énorme"""
    if k[0] == 3: l, h, g = k[1:4]; W_, H_ = l+130, h+200; return R_.rocher([R_.bloc(0, -70, l, 140, h, g, .1, .86, irr=.7)], g, neige=k[4], mousse=0, taille=(W_, H_, W_//2, H_-90), calme=True), W_//2, H_-90
    if k[0] >= 4: import monde as M; return (M.pic if k[0] == 4 else M.gros)(*k[1:]) if k[0] < 6 else M.amas(k[1], k[2], k[3], 'roche', k[4])      # 4, 5, 6 : les pics, les blocs et les éboulis de l'île, tels quels
    if k[0] < 2: return roc_(k)
    im, x, y = roc_((0, *k[1:])); a = np.array(im); m = (a[..., 3] == 255) & (a[..., :3].sum(-1) > 0); v = a[m][:, :3].mean(1); q = np.digitize(v, (55, 95, 140, 185)); a[m, :3] = GLACE[q]; return Image.fromarray(a), x, y
class Scene:
    def __init__(s, w, h, ox, oy): s.w, s.h, s.ox, s.oy, s.L = w, h, ox, oy, []
    def met(s, y, im, x, yy): s.L.append((y, len(s.L), im, x, yy))
    def roc(s, x, y, l, h, g, neige=0, sorte=0, z=0): s.L.append((y, len(s.L), (sorte, l, h, g, neige), x, y-z))
    def b(s, t, x, y, prof=None, z=0): i, ox, oy = t; s.met(y if prof is None else prof, ombre_nue(i), x-ox, y-oy-z)
    def perce(s, q, x, z, y): q = T.perce(q); s.met(y, q, x-q.width//2, y-z-q.height+2)
    def rend(s, fond):
        I = fond.convert('RGBA'); K = sorted({q[2] for q in s.L if isinstance(q[2], tuple)})
        with Pool(4) as P: D = dict(zip(K, P.map(roche, K, chunksize=2)))
        for _, _, im, x, y in sorted(s.L, key=lambda q: q[:2]):
            if isinstance(im, tuple): im, cx, cy = D[im]; x, y = x-cx, y-cy
            x, y = round(s.ox+x), round(s.oy+y); B = (max(0, -x), max(0, -y), min(im.width, s.w-x), min(im.height, s.h-y))
            if B[2] > B[0] and B[3] > B[1]: I.alpha_composite(im.crop(B), (max(0, x), max(0, y)))
        return I
def tuile(nom, w, h):
    t = np.array(Image.fromarray(np.asarray(SO.matiere(nom)).astype(np.uint8)).convert("RGBA")); return Image.fromarray(np.tile(t, (h//t.shape[0]+1, w//t.shape[1]+1, 1))[:h, :w])
def leve(L, dz):
    """monte des formes de dz : sous le sol (z < 0), rien ne se dessine"""
    o = []
    for q in L:
        q = dict(q); [q.__setitem__(k, q[k]+dz) for k in ('z0', 'z1', 'z') if k in q and q['f'] != 'taille']
        if q['f'] == 'tour': q['p'] = tuple((a+dz, b) for a, b in q['p'])
        o.append(q)
    return o
def garde(x0, x1, y, z):
    """le garde-corps de fer, droit"""
    return [rondin_(x0, x1, y, z+14, 1.5), rondin_(x0, x1, y, z+7, 1.2)]+[pave(x-1.5, x+1.5, y-1, y+1, z, z+17, FER, 'uni', g=groupe(), dt=1) for x in np.linspace(x0+2, x1-2, max(2, round((x1-x0)/26)+1))]
def rondin_(x0, x1, y, z, r): return V.rondin(x0, x1, y, z, r, FER, 'uni', g=groupe(), dt=1)
def balcon(x0, x1, D=24):
    """une galerie le long de la roche : sa dalle claire, ses consoles, son garde-corps"""
    return [pave(x0, x1, -D, 0, -8, 0, CREME, 'maconne', h=8, l=27, g=groupe(), dt=1)]+[pave(x-5, x+5, -D, -3, -20, -8, SOMBRE, 'maconne', g=groupe(), dt=0) for x in np.arange(x0+18, x1-8, 58)]+garde(x0, x1, -1, 0)
def porte_garde(w=58, h=112, D=40):
    L = [mur(-w, w, -D, 0, 0, h), pave(-w-1.6, w+1.6, -D, 3, 0, 14, CREME, 'maconne', h=14, l=25, g=groupe(), dt=0)]+chaine(-w, w, 0, 14, h)+RP.crenele(-w, w, 0, h, CREME)+[pave(-w, w, -D, -5, h-2, h, CREME, 'uni', g=groupe(), dt=1)]
    return L+pose_tampon(RP.arche(56, 58, 'vantaux', 'haute', 'montagnes'), 0, 0, 0, 4), lambda im, ox, oy: CM.accroche(im, ox, oy-72, 'cle')
def a():
    """la paroi : trois rangs de huit cellules taillées dans la montagne, une tour au milieu qui dessert les galeries"""
    s = Scene(860, 800, 430, 740); ce = cellule(); r = random.Random(3); PAS, HR = 62, 92
    for y in range(-420, -160, 34):      # la montagne derrière
        for x in range(-420, 421, 70): s.roc(x+r.randint(-18, 18), y, r.choice((90, 110, 130)), r.choice((280, 300, 330)), r.randint(0, 5), .5)
    for k, y in enumerate((-150, -124, -98)):
        for x in range(-400, 401, 74): s.roc(x+r.randint(-14, 14)+k*20, y, r.choice((110, 130, 150)), r.choice((330, 360, 390))-k*16+round(40*math.cos(x/250)), r.randint(0, 5), .5, int(k == 0 and r.random() < .6))
    for x in range(-330, 331, 66): s.roc(x, -60, 110, 318+r.choice((-14, 0, 10)), r.randint(0, 5), .5)
    for i in range(3):
        z = i*HR+6
        for sg in (-1, 1):
            for j in range(4): s.perce(ce, sg*(74+j*PAS), z, -40+i*.1)
            if i: s.b(rend(leve(balcon(-134, 134), 24), 300, 120, 30), sg*172, -16, -30+i*.1, z-24)
    for sg in (-1, 1): s.roc(sg*384, 0, 120, 250, 2+sg, .0); s.roc(sg*352, 14, 64, 96, 3+sg)
    s.b(rend(ronde_(40, 372, 92), 220, 620, peint=[etages(40, 372)]), 0, -14, -5); L, f = porte_garde(); s.b(rend(L, 200, 260, peint=[f]), 0, 24, 24)
    return s, 'herbe'
def b():
    """l'aiguille : un piton seul au milieu de l'eau, trois anneaux de huit cellules, la tour de garde au sommet, une seule passerelle"""
    s = Scene(860, 900, 400, 800); ce = cellule(); r = random.Random(5); k = .42; z = 0; y = 0
    for i, (R, h) in enumerate(((168, 128), (136, 118), (104, 112))):
        for j, t in enumerate(np.linspace(-172, -8, 7).tolist()+np.linspace(6, 174, 8).tolist()):      # un anneau de rochers, le fond d'abord
            u, v = (R-26)*math.cos(math.radians(t)), k*(R-26)*math.sin(math.radians(t)); s.L.append((i*10+(v+100)/100, len(s.L), (0, round(R*.5)//10*10+10, h+10, (j*5+i) % 6, 0), u, v-z))
        n = 4
        for j in range(n):
            t = (j-(n-1)/2)*(math.pi/ (4.6 if i < 2 else 6.2)); u = (R-4)*math.sin(t); v = k*(R-4)*math.cos(t); q = T.perce(ce); s.met(i*10+4, q, u-q.width//2, v-z-22-q.height+2+(4 if abs(t) > 1 else 0))
        z += h; Rb = R-4
        D = [tour(0, 0, -9, 0, ((-9, Rb), (0, Rb)), CREME, 'briques', h=9, r=Rb, g=groupe(), dt=1, k_=k)]; D = leve(D, 9)
        s.met(i*10+5, *(lambda t: (ombre_nue(t[0]), -t[1], 9-z-t[2]))(rend(D, 420, 260, 110)))
        P = [(Rb*math.sin(math.radians(t)), k*Rb*math.cos(math.radians(t))) for t in range(-80, 81, 4)]; g = Image.new('RGBA', (2*R+20, 160)); d = ImageDraw.Draw(g); P = [(x+R+10, v+40) for x, v in P]
        for dz in (7, 14): d.line([(x, v-dz) for x, v in P], fill=(0, 0, 0, 255), width=4); d.line([(x, v-dz) for x, v in P], fill=(*map(int, F[3]), 255), width=2)
        for x, v in P[::4]: d.rectangle((x-2, v-18, x+2, v), fill=(0, 0, 0, 255)); d.rectangle((x-1, v-17, x+1, v-1), fill=(*map(int, F[3]), 255))
        s.met(i*10+ (19 if i < 2 else 99), g, -R-10, -z-40)
    s.b(rend(ronde_(40, 168, 92), 220, 420, peint=[etages(40, 168)]), 0, 0, 60, z)
    im = tuile('eau', s.w, s.h); hb = tuile('herbe', s.w, s.h); m = Image.new('L', im.size); ImageDraw.Draw(m).polygon([(660, 900), (640, 700), (668, 560), (720, 430), (740, 0), (860, 0), (860, 900)], fill=255); im.paste(hb, (0, 0), m)
    s.b(rend(leve([pave(-112, 112, -44, 0, -12, 0, CREME, 'maconne', h=10, l=25, g=groupe(), dt=1), *[pave(x-9, x+9, -40, -2, -128, -12, SOMBRE, 'maconne', g=groupe(), dt=0) for x in (20,)], *garde(-112, 112, -42, 0), *garde(-112, 112, -1, 0)], 128), 300, 240, 60), 262, 40, 16, 0)
    L, f = porte_garde(50, 104); s.roc(352, 60, 150, 130, 2, 0); s.roc(420, 70, 120, 120, 4, 0); s.b(rend(L, 200, 260, peint=[f]), 372, 30, 70, 110)
    s.eau = im; return s, 'eau'
def d():
    """l'aqueduc : trois étages d'arches, huit cellules par étage ; l'eau de la montagne passe tout en haut et tombe au bout"""
    s = Scene(860, 800, 430, 740); N_, PAS, HT = 8, 62, 92; w = N_*PAS/2+8; z = 0
    q = RP.arche(40, 62, 'cellule', 'basse', 'montagnes', ep=7, k=.8, rails=(14, 36))
    for i in range(3):
        y = -i*12; L = [mur(-w, w, -60, 0, 0, HT), pave(-w-2, w+2, -60, 3, HT-8, HT, CREME, 'maconne', h=8, l=27, g=groupe(), dt=1)]
        for j in range(N_): L += pose_tampon(q, (j-(N_-1)/2)*PAS, 8, 0, 3)
        for j in range(N_+1): x = (j-N_/2)*PAS; L += [pave(x-7, x+7, 0, 5, 0, HT-8, CREME, 'maconne', h=10, l=18, g=groupe(), dt=1)]
        s.b(rend(L, 620, 200, 50), 0, y, y*0-20+i, i*HT)
        if i: s.b(rend(leve([pave(-w, w, -12, 2, -5, 0, CREME, 'maconne', h=5, l=27, g=groupe(), dt=1)]+garde(-w, w, 0, 0), 10), 620, 80, 30), 0, y+12, -18+i, i*HT-10)
    h = 3*HT; L = leve([pave(-w-6, w, -46, 0, 0, 16, CREME, 'maconne', h=8, l=27, g=groupe(), dt=1)], 4); s.b(rend(L, 620, 120, 30), 0, -26, -8, h-4)
    e = tuile('eau', round(2*w)-6, 26); s.met(-7, e, -w, -26-h-16-38); c = T.chute(40, h+44); s.met(-6, c, -w-62, -26-h-16-36)
    B = [tour(0, 0, 0, 16, ((0, 50), (16, 50)), CREME, 'briques', h=8, r=50, g=groupe(), dt=1, k_=.45)]; s.b(rend(B, 160, 100, 50), -w-42, 2, -7)
    d_ = Image.new('RGBA', (88, 40)); ImageDraw.Draw(d_).ellipse((0, 0, 87, 39), fill=255); ea = tuile('eau', 88, 40); ea.putalpha(Image.fromarray((np.array(d_)[..., 0] > 0).astype(np.uint8)*255)); s.met(-6.5, ea, -w-42-44, 2-16-20); E_ = Image.new('RGBA', (80, 30)); T.ecume(E_, 40, 15, 42); s.met(-5, E_, -w-82, -22)
    s.b(rend(ronde_(42, 430, 96), 220, 680, peint=[etages(42, 430)]), w+34, -14, 10); L, f = porte_garde(52, 108); s.b(rend(L, 200, 260, peint=[f]), w+34, 24, 24)
    return s, 'herbe'
def e():
    """le glacier : une cascade gelée entre deux rochers, les cellules taillées dans la glace bleue, des passerelles de bois"""
    s = Scene(860, 800, 430, 740); ce = cellule(); r = random.Random(12)
    for y in range(-330, -130, 34):
        for x in range(-400, 401, 70): s.roc(x+r.randint(-18, 18), y, r.choice((90, 110, 130)), r.choice((260, 290, 320)), r.randint(0, 5), .5)
    for k, y in enumerate((-128, -96, -64)):
        for x in range(-250+k*16, 251, 40): s.roc(x+r.randint(-8, 8), y, r.choice((50, 62, 74)), 400-k*34+r.randint(-30, 20)-round(abs(x)*.16), r.randint(0, 5), .5 if k == 0 else 0, 2)
    for i in range(3):
        z = i*92+6
        for j in range(8): s.perce(ce, (j-3.5)*58, z, -40+i*.1)
        if i:
            L = [pave(-250, 250, -26, 0, -6, 0, CHENE, 'bois', long=70, g=groupe(), dt=1)]+[pave(x-3, x+3, -4, 1, -86 if i == 1 else -92, 15, FONCE, 'bois', g=groupe(), dt=1) for x in range(-232, 233, 116)]+[V.rondin(-250, 250, 0, 15, 2.4, CHENE, 'bois', g=groupe(), dt=1)]
            s.b(rend(leve(L, 96), 560, 160, 40), 0, -14, -30+i*.1, z-96)
    for sg in (-1, 1): s.roc(sg*340, 0, 150, 330, 2+sg, .5); s.roc(sg*300, 12, 74, 150, 3+sg, .5); s.roc(sg*250, 20, 44, 60, 1, 0, 2)
    s.b(rend(ronde_(34, 330, 84), 200, 560, peint=[etages(34, 330)]), 290, -10, 1); L, f = porte_garde(50, 104); s.b(rend(L, 200, 260, peint=[f]), 290, 30, 30)
    return s, 'herbe'
def f():
    """le rocher cerclé de fer : un seul bloc énorme, deux cercles rivetés et leurs chaînes, les cellules percées dedans, une tour plantée au sommet"""
    s = Scene(860, 800, 430, 740); ce = cellule(); s.roc(0, 0, 400, 330, 41, .0, 3)
    im, cx, cy = roche((3, 400, 330, 41, .0)); m = np.array(im)[..., 3] == 255; o = np.zeros((*m.shape, 4), np.uint8); B_ = np.array([(*q, 255) for q in F], np.uint8)
    for z in (112, 216):
        X = np.nonzero(m[cy-z])[0]; x0, x1 = X[0], X[-1]; c, R = (x0+x1)/2, (x1-x0)/2
        for x in range(x0-3, x1+4):
            u = min(1, abs(x-c)/R); y = round(cy-z+30*math.sqrt(1-u*u)); tn = 1 if x < c-R*.5 else 3 if x > c+R*.35 else 2
            for v in range(-1, 15): o[y+v, x] = (0, 0, 0, 255) if v in (-1, 14) or x in (x0-3, x1+3) else B_[min(4, tn+1) if v < 2 else max(0, tn-1) if v > 11 else tn]
            if (x-x0) % 24 in (11, 12, 13): o[y+5:y+9, x] = B_[4]; o[y+9, x] = (0, 0, 0, 255)
        for sg in (-1, 1):      # la chaîne : des maillons, du cercle à son ancre
            a, b = (x0 if sg < 0 else x1)-cx, -z+8; g = Image.new('RGBA', (160, 330)); D = ImageDraw.Draw(g); X1, Y1 = sg*272, -18; n = round(math.hypot(X1-a, Y1-b)/9)
            for k in range(n+1): t_ = k/n; x = a+(X1-a)*t_-min(a, X1)+20; y = b+(Y1-b)*t_+18*math.sin(math.pi*t_)+300; D.ellipse((x-5, y-6, x+5, y+6), outline=(0, 0, 0, 255), width=4); D.ellipse((x-4, y-5, x+4, y+5), outline=tuple(map(int, B_[3 if k % 2 else 2])), width=2)
            s.met(5, g, min(a, X1)-20, -300)
    s.met(3, Image.fromarray(o), -cx, -cy)
    for i, (n, z) in enumerate(((4, 24), (5, 128), (4, 232))):
        for j in range(n):
            x = (j-(n-1)/2)*(62 if i else 74); x += (0 if i else (34 if x > 0 else -34)); s.perce(ce, x, z-round(26*math.sqrt(max(0, 1-(x/190)**2)))+8, 2)
    for sg in (-1, 1): s.b(rend([pave(-18, 18, -24, 0, 0, 30, CREME, 'maconne', g=groupe(), dt=1), pave(-20, 20, -26, 2, 30, 36, CREME, 'bord', g=groupe(), dt=1)], 90, 90), sg*272, 8, 6)
    s.b(rend(ronde_(40, 150, 92), 220, 420, peint=[etages(40, 150)]), 10, 0, 1, 300); L, g = porte_garde(50, 92); s.b(rend(L, 200, 260, peint=[g]), 0, 40, 40)
    return s, 'herbe'
def une_cage(l):
    g = GR.Grue(1); g.corde(0, -l, 0, 0); GR.cage(g, 0, 62, 0, 18, 36); o = np.clip(g.o, 0, 255).astype(np.uint8); return Image.fromarray(o), GR.OX, GR.OY
def c():
    """les cages : un pont fortifié entre deux rochers, au-dessus du vide ; les cages pendent dessous, à trois hauteurs"""
    s = Scene(860, 760, 430, 700); r = random.Random(8)
    for y in range(-420, -180, 36):
        for x in range(-420, 421, 70): s.roc(x+r.randint(-18, 18), y, r.choice((90, 110, 130)), 280+r.choice((0, 20, 40)), r.randint(0, 5), .5)
    for k, y in enumerate((-170, -140)):
        for x in range(-420, 421, 72): s.roc(x+r.randint(-12, 12), y, r.choice((110, 130)), 250+r.choice((0, 20, 40))+k*6, r.randint(0, 5), .5)
    ZP = 330
    for sg in (-1, 1):
        for x, y, l, h in ((380, -60, 150, 330), (318, -36, 120, 316), (400, -10, 150, 260), (330, 6, 110, 200), (296, 12, 70, 110)): s.roc(sg*x, y, l, h, r.randint(0, 5), 0)
    L = [pave(-290, 290, -60, 0, -34, 0, SOMBRE, 'maconne', g=groupe(), dt=1, h=7, l=19), pave(-291, 291, -60, 2, -10, -2, CREME, 'maconne', h=8, l=25, g=groupe(), dt=1)]+RP.crenele(-290, 290, 0, 0, CREME)
    s.b(rend(leve(L, 40), 640, 200, 30), 0, -20, -20, ZP-40)
    for j, long in enumerate((34, 112, 190)):
        for i in range(8):
            x_ = (i-3.5)*60+(j-1)*18; g = GR.Grue(1); g.corde(0, -cy_max, 0, 0); q = Image.fromarray(np.clip(g.o, 0, 255).astype(np.uint8)); long > cy_max and s.met(-15-j-.5, q, x_-GR.OX, -20-ZP+34+cy_max-GR.OY)      # une longue corde : deux bouts
            q, cx, cy = une_cage(min(long, cy_max)); s.met(-15-j, q, (i-3.5)*60+(j-1)*18-cx, -20-ZP+34+long-cy)
    s.b(rend(ronde_(40, 190, 92), 220, 420, peint=[etages(40, 190)]), -330, -34, 20, 296)
    L, f = porte_garde(52, 108); s.b(rend(L, 200, 260, peint=[f]), 330, -20, 20, 300)
    return s, 'eau'
cy_max = GR.OY-4
def grande_roue(R=112, g=0):
    """une roue de moulin géante : deux jantes de bois, huit rayons, une cage pendue au bout de chacun, toujours droite"""
    GR.W, GR.H, GR.OX, GR.OY = 2*R+110, 2*R+150, R+55, R+45; GR.Y, GR.X = np.mgrid[:GR.H, :GR.W]; GR.X = GR.X-GR.OX; GR.Y = GR.Y-GR.OY; s = GR.Grue(1)
    d = np.hypot(GR.X, GR.Y); a = np.degrees(np.arctan2(GR.Y, GR.X)) % 360
    for k in range(8): c, e_ = math.cos(math.radians(k*45+22.5)), math.sin(math.radians(k*45+22.5)); s.poutre(c*12, e_*12, c*(R-3), e_*(R-3), 8, k+g)
    for r0, l in ((R, 11), (R*.56, 7)):
        m = (d <= r0) & (d >= r0-l); j = (GR.X*.55-GR.Y*.83)/r0; k = np.digitize(j+.16*np.sin(a*.35)+.1*np.sin(a*1.1+d), (-.5, .15, .75))+1; k = np.where(d > r0-1.5, np.minimum(k+1, 4), k); k = np.where(d < r0-l+1.5, np.maximum(k-1, 0), k); k = np.where((a % 22.5)*r0/57.3 < 1.4, 0, k); s.pose(m, GR.B[np.clip(k, 0, 4)])
    for k in range(32):      # les pales, au bord
        u = math.radians(k*11.25+5); c, e_ = math.cos(u), math.sin(u); s.poutre(c*(R+1), e_*(R+1), c*(R+11), e_*(R+11), 4, k+50)
    s.disque(0, 0, 17, GR.B); s.disque(0, 0, 10, GR.F); s.disque(0, 0, 4, GR.F)
    for k in sorted(range(8), key=lambda k: math.sin(math.radians(k*45+22.5))): c, e_ = math.cos(math.radians(k*45+22.5)), math.sin(math.radians(k*45+22.5)); x, y = round(c*(R-5)), round(e_*(R-5)); s.disque(x, y, 5, GR.F); GR.cage(s, x, y+56, y+2, 16, 32)
    return Image.fromarray(np.clip(s.o, 0, 255).astype(np.uint8)), GR.OX, GR.OY
def g():
    """les grandes roues : une roue de moulin par palier, huit cages sur chacune ; l'eau de la montagne les fait tourner"""
    s = Scene(1040, 800, 470, 740); R, ZA, r = 112, 176, random.Random(4)
    for y in range(-250, -90, 34):
        for x in range(-420, 441, 70): s.roc(x+r.randint(-18, 18), y, r.choice((90, 110, 130)), r.choice((270, 300, 330))-round(abs(x)*.15), r.randint(0, 5), .5)
    H_ = ZA+R+34; L = leve([pave(-430, 440, -50, -18, 0, 18, CREME, 'maconne', h=8, l=27, g=groupe(), dt=1)], H_)+[pave(x-14, x+14, -48, -20, 0, H_, SOMBRE, 'maconne', g=groupe(), dt=1) for x in (-420, -141, 141, 392)]+[pave(x-18, x+18, -50, -18, H_-10, H_, CREME, 'bord', g=groupe(), dt=1) for x in (-420, -141, 141, 392)]; s.b(rend(L, 1000, 460, 50), 0, 0, -50)
    e = tuile('eau', 850, 20); s.met(-49, e, -420, -18-H_-18-26)
    c = tuile('eau', 800, 44); d = ImageDraw.Draw(c); d.rectangle((0, 0, 799, 43), outline=(0, 0, 0, 255)); s.met(-30, c, -415, -34)      # le canal, sous les roues
    im, cx, cy = grande_roue()
    for i, x in enumerate((-280, 0, 280)):
        s.met(-16, T.chute(34, H_-ZA+118), x-R-20-12, -18-H_-4); s.b(rend([pave(-13, 13, -60, -52, 0, ZA, CREME, 'maconne', h=10, l=20, g=groupe(), dt=0)], 60, 260), x, 10, -20); s.met(-10, im, x-cx, -ZA-cy)
        L = [taille([(0, 1, 0, 0), (0, -1, 0, 14), (1, 0, .16, 12+.16*ZA), (-1, 0, .16, 12+.16*ZA), (0, 0, 1, ZA+6), (0, 0, -1, 0)], CREME, 'maconne', groupe(), dt=1, h=10, l=20)]; s.b(rend(L, 160, 260), x, 2, -8)
        o = Image.new('RGBA', (30, 30)); D = ImageDraw.Draw(o); [D.ellipse((15-q, 15-q, 15+q, 15+q), fill=f_) for q, f_ in ((10, (0, 0, 0, 255)), (9, tuple(map(int, (*F[1], 255)))), (6, tuple(map(int, (*F[3], 255)))), (2, tuple(map(int, (*F[0], 255)))))]; s.met(-7, o, x-15, -ZA-15)
    s.b(rend(leve([pave(-400, 400, -16, 0, 0, 7, CHENE, 'bois', long=80, g=groupe(), dt=1)], 0), 860, 60), 0, 14, 5)
    s.b(rend(ronde_(38, 400, 92), 220, 640, peint=[etages(38, 400)]), 462, -4, 8); L, f = porte_garde(50, 104); s.b(rend(L, 200, 260, peint=[f]), 462, 32, 32); return s, 'herbe'
def chaine_(s, prof, x0, y0, x1, y1, pend=14, e=6):
    w, h = abs(x1-x0)+60, abs(y1-y0)+90; g_ = Image.new('RGBA', (round(w), round(h))); D = ImageDraw.Draw(g_); mx, my = min(x0, x1)-30, min(y0, y1)-30; n = round(math.hypot(x1-x0, y1-y0)/(e*1.7))
    for k in range(n+1):
        t_ = k/n; x, y = x0+(x1-x0)*t_-mx, y0+(y1-y0)*t_+pend*math.sin(math.pi*t_)-my; q = e if k % 2 else e-2; D.ellipse((x-e-1, y-q-1, x+e+1, y+q+1), outline=(0, 0, 0, 255), width=5); D.ellipse((x-e, y-q, x+e, y+q), outline=tuple(map(int, (*F[3 if k % 2 else 2], 255))), width=3)
    s.met(prof, g_, mx, my)
def h():
    """la prison suspendue : une grosse tour ronde pendue par des chaînes entre deux tours, au-dessus du vide ; un étage de plus par palier, vers le bas"""
    s = Scene(900, 920, 450, 860); ce = cellule(); r = random.Random(9); k = .5
    for y in range(-330, -150, 34):
        for x in range(-430, 431, 70): s.roc(x+r.randint(-18, 18), y, r.choice((90, 110, 130)), r.choice((250, 280, 300)), r.randint(0, 5), .5)
    for sg in (-1, 1):
        for x, y, l, h_ in ((400, -70, 140, 300), (350, -40, 120, 262), (410, -10, 140, 240), (352, 6, 90, 150), (316, 12, 60, 84)): s.roc(sg*x, y, l, h_, r.randint(0, 5), 0)
        s.b(rend(ronde_(44, 330, 96), 240, 600, peint=[etages(44, 330)]), sg*352, -34, 20, 256)
    R, HE, Z0 = 104, 88, 96; L = [tour(0, 0, 8, Z0, ((8, 14), (50, 62), (Z0, R)), CREME, 'briques', h=10, r=R, g=groupe(), dt=0, k_=k)]
    for i in range(3): z = Z0+i*HE; L += [tour(0, 0, z, z+HE-9, ((z, R), (z+HE-9, R)), SOMBRE, 'briques', r=R, g=groupe(), dt=1, k_=k), tour(0, 0, z+HE-9, z+HE, ((z+HE-9, R+5), (z+HE, R+5)), CREME, 'briques', h=9, r=R+5, g=groupe(), dt=1, k_=k), RP.lisere(0, 0, z+HE-10, R+5.4, k, 'montagnes')]
    zt = Z0+3*HE; L += CH.cone_royal(0, 0, R-4, zt, 110, k, mat=False)
    def f(im, ox, oy):
        for i in range(3):
            for a_ in (-57, -19, 19, 57): RP.sur_rond(im, ox, oy, 0, 0, R, a_, Z0+i*HE+14, ce, k)
    s.b(rend(L, 320, 640, 70, peint=[f]), 0, -20, 2, 34)
    for sg in (-1, 1): chaine_(s, 21.5, sg*312, -34-256-262+20, sg*(R-6), -20-34-zt+6, 20, 7); chaine_(s, 1, sg*312, -34-256-262-26, sg*60, -20-34-zt-20, 14, 6); chaine_(s, 21.6, sg*300, -34-256-60, sg*(R+2), -20-34-Z0-HE, 26, 6)
    o = Image.new('RGBA', (300, 110)); ImageDraw.Draw(o).ellipse((20, 10, 250, 100), fill=(8, 24, 50, 110)); s.met(-5, o, -135, -50)
    s.b(rend(leve([pave(-104, 104, -26, 0, -8, 0, CHENE, 'bois', long=60, g=groupe(), dt=1), *garde(-104, 104, -25, 0), *garde(-104, 104, -1, 0)], 20), 260, 90, 30), 202, -18, 1.5, 34+Z0+2*HE-20); return s, 'eau'
def i():
    """le labyrinthe : des murs en anneaux, un de plus par palier, les cellules dans les murs, la tour du geôlier au cœur ; un seul chemin"""
    s = Scene(640, 1000, 320, 940); ce = cellule(); HM = 58; A = ((250, -640, 0), (168, -532, -104), (88, -424, -208)); t = tuile('pave', 500, 640) if 0 else Image.fromarray(np.asarray(RP.dalles(*np.meshgrid(np.arange(500.)+900, np.arange(640.)+900), *[np.array(q, float) for q in BR.MURS['montagnes'][1]][1:])).clip(0, 255).astype(np.uint8)).convert('RGBA'); a = np.array(t); a[..., :3] = a[..., :3]*.62; s.met(-9999, Image.fromarray(a), -250, -640)
    def mur_x(x0, x1, y, cells=()):
        w = (x1-x0)/2; L = [pave(-w, w, -16, 0, 0, HM-6, SOMBRE, 'maconne', g=groupe(), dt=1, h=7, l=19), pave(-w, w, -18, 2, HM-6, HM, CREME, 'maconne', h=6, l=27, g=groupe(), dt=1)]
        for c in cells: L += pose_tampon(ce[:-1], c-(x0+x1)/2, 0, 0, 1)
        s.b(rend(L, 2*round(w)+40, 110), (x0+x1)/2, y, y)
    def mur_y(x, y0, y1): D = y1-y0; s.b(rend([pave(-8, 8, -D, 0, 0, HM-6, SOMBRE, 'maconne', g=groupe(), dt=1, h=7, l=19), pave(-10, 10, -D, 2, HM-6, HM, CREME, 'maconne', h=6, l=27, g=groupe(), dt=1)], 60, D+120), x, y1, y1-.5)
    for n, (w, y0, y1) in enumerate(A):
        nord = [x for x in np.arange(-w+32, w-20, 62 if n == 0 else 56)]
        if n == 1: mur_x(-w, 20, y0+16, nord[:3]); mur_x(96, w, y0+16, ())
        else: mur_x(-w, w, y0+16, nord if n == 0 else (-30, 30))
        if n == 0: mur_x(-w, w, y1)
        elif n == 1: mur_x(-w, w, y1, [x for x in np.arange(-140, 141, 56)])
        else: mur_x(-w, -24, y1, (-56,)); mur_x(40, w, y1)
        for sg in (-1, 1): mur_y(sg*(w-8), y0+16, y1)
    mur_y(-60, -624, -532); mur_y(40, -104+0, -16)
    for sg in (-1, 1):
        for y in (-632, -2): s.b(rend(ronde_(26, 132, 56), 130, 300, peint=[etages(26, 132, 34)]), sg*244, y, y+3)
    s.b(rend(ronde_(40, 236, 96), 220, 460, peint=[etages(40, 236)]), 0, -300, -290); L, f = porte_garde(50, 104); s.b(rend(L, 200, 260, peint=[f]), -60, 14, 14); return s, 'herbe'
def j():
    """les trois aiguilles : trois pitons de hauteurs différentes, une tour-prison au sommet de chacun, des passerelles ; une aiguille de plus par palier"""
    s = Scene(860, 960, 430, 900); ce = cellule(); k = .5; R, HE = 56, 74
    P = ((-235, 0, 170, 190, 51), (10, -60, 180, 330, 62), (255, 10, 170, 250, 73))
    for n, (x, y, l, h_, g_) in enumerate(P):
        s.roc(x, y, l, h_+14, g_, .0, 3); s.roc(x-62, y+26, 74, round(h_*.42)//10*10, n+1); s.roc(x+70, y+20, 64, round(h_*.3)//10*10, n+3)
        L = []
        for i in range(2): z = i*HE; L += [tour(0, 0, z, z+HE-8, ((z, R), (z+HE-8, R)), SOMBRE, 'briques', r=R, g=groupe(), dt=1, k_=k), tour(0, 0, z+HE-8, z+HE, ((z+HE-8, R+5), (z+HE, R+5)), CREME, 'briques', h=8, r=R+5, g=groupe(), dt=1, k_=k)]
        L = [tour(0, 0, 0, 9, ((0, R+5), (9, R+5)), CREME, 'briques', h=9, r=R+5, g=groupe(), dt=1, k_=k)]+L+[tour(0, 0, 2*HE, 2*HE+30, ((2*HE, R-8), (2*HE+30, R-8)), CHENE, 'uni', g=groupe(), dt=0, k_=k)]+CH.cone_royal(0, 0, R-6, 2*HE+30, 100, k, mat=False)
        def f(im, ox, oy):
            CH.colombage(im, ox, oy, 0, 0, R-8, 2*HE+2, 2*HE+30, postes=(-60, -20, 20, 60)); RP.sur_rond(im, ox, oy, 0, 0, R-8, 0, 2*HE+7, MR.fenetre_bois(13, 17), k)
            for i in range(2):
                for a_ in (-40, 0, 40): RP.sur_rond(im, ox, oy, 0, 0, R, a_, i*HE+13, ce, k)
        s.b(rend(L, 220, 420, 60, peint=[f]), x, y-16, y+30, h_-18)
    def passe(x0, x1, y, z, prof): w = (x1-x0)/2; s.b(rend(leve([pave(-w, w, -24, 0, -7, 0, CHENE, 'bois', long=50, g=groupe(), dt=1), *garde(-w, w, -23, 0), *garde(-w, w, -1, 0)], 20), 2*round(w)+40, 90, 30), (x0+x1)/2, y, prof, z-20)
    passe(-176, -50, -24, 236, -5); passe(70, 196, -30, 300, -5)
    L, f = porte_garde(50, 104); s.b(rend(L, 200, 260, peint=[f]), -235, 50, 60); return s, 'herbe'
if __name__ == '__main__':      # <lettre> <png> : la pièce seule, sans sol, son pied dans le texte `pied`
    from PIL import PngImagePlugin as PP
    k = sys.argv[1]; s, sol = globals()[k](); im = s.rend(Image.new('RGBA', (s.w, s.h))); B = im.getbbox(); t = PP.PngInfo(); t.add_text('pied', f'{s.ox-B[0]},{s.oy-B[1]}'); im.crop(B).save(sys.argv[2], pnginfo=t)
