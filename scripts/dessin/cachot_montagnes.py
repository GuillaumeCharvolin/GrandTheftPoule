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
class Scene:
    def __init__(s, w, h, ox, oy): s.w, s.h, s.ox, s.oy, s.L = w, h, ox, oy, []
    def met(s, y, im, x, yy): s.L.append((y, len(s.L), im, x, yy))
    def roc(s, x, y, l, h, g, neige=0, sorte=0, z=0): s.L.append((y, len(s.L), (sorte, l, h, g, neige), x, y-z))
    def b(s, t, x, y, prof=None, z=0): i, ox, oy = t; s.met(y if prof is None else prof, ombre_nue(i), x-ox, y-oy-z)
    def perce(s, q, x, z, y): q = T.perce(q); s.met(y, q, x-q.width//2, y-z-q.height+2)
    def rend(s, fond):
        I = fond.convert('RGBA'); K = sorted({q[2] for q in s.L if isinstance(q[2], tuple)})
        with Pool(4) as P: D = dict(zip(K, P.map(roc_, K, chunksize=2)))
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
    im = s.rend(tuile('herbe', s.w, s.h)); return im, s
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
    return s.rend(im), s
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
    im = tuile('eau', s.w, s.h); return s.rend(im), s
cy_max = GR.OY-4
if __name__ == '__main__':
    import monde as M; k = sys.argv[1]; im, s = globals()[k](); G = {'a': ((-70, 30), (110, 24), (60, 46)), 'b': ((300, -90), (250, -96)), 'c': ((-100, -362), (60, -368), (200, -360))}[k]      # des habitants, pour l'échelle
    for (x, y), n in zip(G, ('hugo_ferrand',)*3): M.pose_(im, s.ox+x, s.oy+y, M.Q(n), 'S')
    im = im.crop({'a': (0, 170, 860, 800), 'b': (100, 130, 860, 900), 'c': (0, 50, 860, 740)}[k]); im.convert('RGB').save(sys.argv[2])
