"""Les fontaines des places de royaume, à leur dernier niveau : le puits est devenu un monument. La bête du royaume, en bronze verdi, chacune sur son socle et chez elle.
 plaines : une vasque qui déborde, le renard assis sur un tambour de pierre taillée ; montagnes : l'ours sur sa roche, d'où tombe une cascade, comme celles de la ville ; port : le vison et son poisson, devant une grande coquille ; guilde : la grande balance et l'abeille.
Une statue est POSÉE (R, 28/12 : « le cube de marbre semble un peu trop uni et le renard n'est pas posé dessus »), et sculptée (`sculpture.py`), jamais collée à plat : on voit le dessus de son socle tout autour de ses pattes, et son ombre dessus.
python3 fontaines.py out.png : les quatre côte à côte"""
import sys; sys.dont_write_bytecode = True
import functools, math
import numpy as np
from PIL import Image, ImageDraw
import briques as BR
BRONZE = '16302c 28524a 40786a 66a48e a6d8c0'
CORPS = {      # le corps, de face ; la tête est celle de la bannière (`dehors.sigle`)
 'plaines': ('.......kCDDDDEk.........', '.......kDEEEDEk.........', '......kCDEEEEDEk........', '......kCDEEEEDEk..kk....', '.....kBCDEEEEDDEkkEEk...', '.....kBCDDEEEDDEkkEEEk..', '....kBCCDDEEDDDDEkDDEEk.', '....kBCCDDDEDDDDEkDDDEk.', '...kBCCCDDDDDDDDDEkDDDEk', '...kBCCkCDDDDDkDDEkDDDEk', '...kBCCkBCDDDCkDDEkCDDDk', '...kBCCkBCDkDCkDDEkCDDDk', '...kBCCkBCDkDCkDDDkCDDk.', '...kBCCkBCDkDCkDDkCDDDk.', '...kABBkBCDkDCkCkCCDDk..', '....kkkBCCDkDDEkkkkkk...', '......kkkkkkkkkk........')}
def outils(a):
    import sols as SO, dehors as DH
    from arbres import gam
    from dehors import rgb, autour, ell
    Y, X = DH.grille(a); e = np.array(SO.matiere('eau'))[..., :3].astype(int); W = rgb(gam('a8dce8 e8fafc 7cc4d8 4c94b4'))
    def nappe(m, C, fond=5):
        """l'eau d'un bassin (m : son ouverture) ; on voit la paroi du fond, l'ombre à son pied"""
        a[autour(m) & ~m] = (0, 0, 0, 255); a[m, :3] = e[(Y+40) % 256, (X+90) % 256][m]; a[m, 3] = 255; bas = np.zeros(m.shape, bool); bas[fond:] = m[:-fond]; haut = m & ~bas; a[haut, :3] = rgb(C)[1]; a[haut & (X % 15 == 0), :3] = rgb(C)[0]
        b = m & ~haut & autour(haut, 2); a[b, :3] = (14, 48, 72); xs = np.nonzero(m.any(0))[0]; ys = np.nonzero(m.any(1))[0]; cx, l, y = (xs[0]+xs[-1])/2, (xs[-1]-xs[0])/2, (ys[0]+ys[-1])/2; o = m & ~haut & (X < cx-l*.45-(Y-y)*.4); a[o, :3] = (a[o, :3]*.78).astype(int); return m & ~haut
    def onde(eau, x, y, l, h):      # l'eau tombe là : un rond clair, qui s'ouvre
        for k, (c, f) in enumerate((('c0ecf0', 1.), ('58b0c0', 1.7))): d = np.hypot((X-x)/(l*f), (Y-y)/(h*f)); a[eau & (np.abs(d-1) < .16/f) & ((X*3+Y) % 7 > k*2), :3] = rgb(gam(c))[0]
    def filet(eau, x, y0, y1):
        for y in range(y0, y1): t = (y-y0)/(y1-y0); w = 1 if t < .75 else 2; a[y, x-w+1:x+w+1, :3] = W[(y//3+x) % 3]; a[y, x-w+1:x+w+1, 3] = 255; a[y, x-w, :3] = rgb(gam('2c6c98'))[0] if eau[y, x-w] else (a[y, x-w, :3]*.7).astype(int)
        onde(eau, x, y1, 5, 2.6); [a.__setitem__((y1-1+q, x+p, slice(0, 3)), (236, 250, 252)) for p, q in ((-3, 0), (3, -1), (-1, 1), (1, 1))]
    return nappe, onde, filet
def bete(a, x, y, pays, dy):
    """le renard, en bronze (x : son milieu, y : ses pieds) ; dy : le haut de sa tête au-dessus de ses pieds. Dessous, son ombre sur le socle"""
    import dehors as DH
    from arbres import gam
    from dehors import rgb, autour, lettres, T_, vide
    T = gam(BRONZE); z = rgb(T); Y, X = DH.grille(a); lettres(a, x+1, y, CORPS[pays], T_('ABCDE', T)); t = vide(a.shape[1], a.shape[0]); DH.sigle(t, x, y-dy, pays, tuple(T[i] for i in (0, 2, 2, 2, 4))); q = t[..., 3] > 0; b = autour(q) & ~q; a[b] = (0, 0, 0, 255); a[q] = t[q]
    f = q & (t[..., :3] == z[2]).all(-1); a[f & (X > x+3), :3] = z[3]; a[f & ~np.roll(q, 1, 0), :3] = z[4]
def bloc(a, L, cx, y0):
    from dehors import colle, rends
    i, ox, oy = rends(L, a.shape[1], a.shape[0]); colle(a, i, cx-ox, y0-oy)
def octogone(cx, y, l, p, c): return [(cx-l+c, y-p), (cx+l-c, y-p), (cx+l, y-p+c), (cx+l, y+p-c), (cx+l-c, y+p), (cx-l+c, y+p), (cx-l, y+p-c), (cx-l, y-p+c)]
def plein_(a, P): i = Image.new('1', (a.shape[1], a.shape[0])); ImageDraw.Draw(i).polygon([(round(x), round(y)) for x, y in P], fill=1); return np.array(i)
def plaines(jets=False):
    from dehors import vide, ell, sol, fini, tour, groupe, rgb
    from volumes import pave
    B, C = BR.cinq('plaines'); a = vide(170, 200); cx, y0 = 85, 160; K = .7; nappe, onde, filet = outils(a)
    bloc(a, [tour(0, -38, 0, 7, ((0, 60), (7, 60)), C, 'briques', g=groupe(), h=7, l=21, k_=K, dt=0, r=60)], cx, y0)
    bloc(a, [tour(0, -38, 7, 22, ((7, 46), (22, 46)), B, 'briques', g=(g := groupe()), h=5, l=13, k_=K, dt=1, r=46), tour(0, -38, 22, 28, ((22, 49), (28, 49)), C, 'briques', g=groupe(), h=6, l=19, k_=K, dt=1, r=49)], cx, y0)
    eau = nappe(ell(a, cx, y0-38-26, 41, 28), C)
    bloc(a, [pave(-10, 10, -48, -30, 20, 58, B, 'maconne', h=6, l=11, g=(g := groupe()), dt=1), pave(-11.5, 11.5, -49, -28.5, 20, 27, C, 'uni', g=g, dt=1)], cx, y0)
    bloc(a, [tour(0, -39, 56, 60, ((56, 12), (60, 21)), C, 'uni', g=(g := groupe()), k_=K, dt=0), tour(0, -39, 60, 66, ((60, 23), (66, 24)), C, 'briques', h=6, l=15, g=g, k_=K, dt=1, r=24)], cx, y0)
    bas = y0-39-64; nappe(ell(a, cx, bas, 20, 13), C, 3)
    # le socle : un tambour cannelé sur sa plinthe, une corniche ronde ; le renard est assis dessus
    g = groupe(); bloc(a, [tour(0, -39, 62, 66, ((62, 11), (66, 11)), C, 'uni', g=g, k_=K, dt=0), tour(0, -39, 66, 79, ((66, 8.5), (79, 8.5)), C, 'uni', g=g, k_=K, dt=0), tour(0, -39, 79, 84, ((79, 10), (81, 13.5), (84, 14)), C, 'uni', g=groupe(), k_=K, dt=1)], cx, y0)
    Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; t = rgb(C); yb = y0-39-66
    for u, k in ((-6, 0), (-3, 1), (1, 1), (5, 2)):      # les cannelures : un creux, puis son arête au jour
        q = (X == cx+u) & (Y > yb-8) & (Y < yb+5); a[q, :3] = t[k]; q = (X == cx+u+1) & (Y > yb-8) & (Y < yb+5); a[q, :3] = t[min(4, k+2)]
    ys = y0-39-84; d = ell(a, cx, ys, 11.5, 7) & ~ell(a, cx, ys, 10.4, 6); a[d & (Y > ys-1), :3] = t[2]; o = ell(a, cx-3, ys+1, 10.5, 5); a[o & ell(a, cx, ys, 13, 8.6), :3] = (a[o & ell(a, cx, ys, 13, 8.6), :3]*.72).astype(int)
    bete(a, cx-1, ys+5, 'plaines', 28)
    for x, h in ((-22, 45), (22, 45), (-13, 52), (13, 52), (0, 55)) if jets else (): yh = bas+round(13*math.sqrt(max(0, 1-(x/24)**2)))+2; filet(eau, cx+x, yh, yh+h-7)      # la vasque déborde en cinq filets
    sol(a, ell(a, cx-7, y0-36, 60, 41)); return fini(a, cx, y0)
def montagnes(jets=False):
    """les montagnes : des gradins de pierre taillée, comme la ville en terrasses. Sous l'ours, une bouche de bronze crache l'eau dans une vasque, la vasque déborde devant : on suit l'eau du haut en bas (R, 28/12 : « le rocher derrière fonctionne mal et on ne comprend pas trop d'où sort l'eau »)"""
    from dehors import vide, ell, sol, fini, groupe, rgb, autour, mets
    from volumes import prisme
    from arbres import gam
    import sculpture as SC
    B, C = BR.cinq('montagnes'); a = vide(200, 240); cx, y0 = 100, 200; Y, X = np.mgrid[:240, :200]; nappe, onde, filet = outils(a); oc = lambda l, p, c, y=-44: octogone(0, y, l, p, c); T = gam(BRONZE)
    bloc(a, [prisme(oc(66, 44, 22), 0, 7, C, 'maconne', g=groupe(), h=7, l=20, dt=0)], cx, y0)
    bloc(a, [prisme(oc(54, 35, 18), 7, 22, B, 'maconne', g=groupe(), h=5, l=13, dt=1)], cx, y0); bloc(a, [prisme(oc(57, 38, 19), 22, 28, C, 'maconne', g=groupe(), h=6, l=18, dt=1)], cx, y0)
    eau = nappe(plein_(a, octogone(cx, y0-44-26, 48, 30, 16)), C)
    # la vasque
    bloc(a, [prisme(oc(27, 17, 9, -51), 20, 48, B, 'maconne', g=groupe(), h=5, l=11, dt=1)], cx, y0); s_ = plein_(a, octogone(cx, y0-51-25, 28, 18, 9)); q = eau & autour(s_, 2) & ~s_ & (Y > y0-51-24) & ((X*5+Y*3) % 7 < 5); a[q, :3] = (150, 214, 226); q &= ~autour(s_, 1); a[q & ((X*3+Y) % 5 < 3), :3] = (88, 174, 196)
    bloc(a, [prisme(oc(31, 20, 10, -51), 46, 53, C, 'maconne', g=groupe(), h=7, l=15, dt=1)], cx, y0); haute = nappe(plein_(a, octogone(cx, y0-51-52, 26, 15.5, 8)), C, 3)
    # le socle de l'ours et sa bouche
    bloc(a, [prisme(oc(12, 7, 4, -55), 48, 78, B, 'maconne', g=groupe(), h=5, l=11, dt=1)], cx, y0); bloc(a, [prisme(oc(15, 9.4, 5, -55), 76, 83, C, 'maconne', g=groupe(), h=7, l=30, dt=1)], cx, y0)
    hb = y0-55+7-66; m = ell(a, cx, hb, 4.6, 4.2); mets(a, m, T, np.where((X-cx)-(Y-hb) > 2, 4, np.where((X-cx)-(Y-hb) < -3, 1, 3))); a[ell(a, cx, hb+.6, 2.4, 2) & m, :3] = (8, 20, 24)
    # le bord s'abaisse devant : l'eau passe par là
    if jets:
        yr = y0-51+20-53; bas = y0-44+31-26-8; W = ((47, 127, 156), (88, 174, 196)); r_ = (np.abs(X-cx) <= 9) & (Y >= yr-6) & (Y <= yr+1); a[r_, :3] = W[0]; a[r_ & ((X*3+Y*5) % 11 < 4), :3] = W[1]; a[(np.abs(np.abs(X-cx)-10) < 1) & (Y >= yr-5) & (Y <= yr+1), :3] = (rgb(C)[0]*.6).astype(int); chute(a, eau, cx, yr, bas, 9); filet(haute, cx, hb+2, y0-51+9-54)
    SC.ours(a, cx, y0-55-83+5, T)
    sol(a, ell(a, cx-8, y0-40, 66, 42) & (Y > y0-80)); return fini(a, cx, y0)
def noie(q):
    """trois blocs dans l'eau : chacun y entre en rond, jamais tous coupés à la même ligne"""
    Y, X = np.mgrid[:q.shape[0], :q.shape[1]]; d = np.abs(X-70); q[Y > 100-np.where(d > 11, ((d-22)/11.)**2*4, 4-(d/11.)**2*2)] = 0
def ombre(a, f, x, y, l, h):
    from dehors import ell
    o = ell(a, x, y, l, h) & f; a[o, :3] = (a[o, :3]*.55).astype(int)
def pose_eau(a, f, eau):
    """le pied d'une roche dans l'eau : pas de trait noir, un filet d'écume, et la roche mouillée juste au-dessus"""
    Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; bord = eau & ~f & np.roll(f, 1, 0); bord |= eau & ~f & np.roll(f, 2, 0) & ((X*5) % 7 < 3); a[bord, :3] = np.where((X % 5 < 3)[..., None], (168, 220, 232), (88, 176, 192))[bord]
    m = f & ~np.roll(f, -4, 0) & (a[..., :3].sum(-1) > 60); a[m, :3] = (a[m, :3]*(.62, .7, .8)).astype(int)
def chute(a, eau, x, y0, y1, l):
    """une cascade : une lèvre blanche, des filets de quatre bleus, l'écume au pied (celle des cascades de la ville, en petit)"""
    from arbres import gam
    W = np.array([c[:3] for c in gam('2f7f9c 58aec4 98dbe6 e8fafc')]); r = np.random.RandomState(7); n = 2*l+1; t = r.choice([0, 1, 1, 2, 2, 3], n+8)
    for y in range(y0, y1+1):
        e = 0 if y < y0+3 else 1 if y > y1-9 else 0
        for i in range(-l-e, l+e+1):
            k = t[i+l+4]; k = 3 if y <= y0+1 else k; k = max(0, k-1) if (y*3+i*7) % 23 < 5 else k; a[y, x+i] = (*(W[k] if abs(i) < l+e else (24, 66, 92)), 255)
    for i in range(-l-4, l+5):
        h = 2+int(2.4*abs(math.sin(i*1.1+.6)))
        for j in range(h): a[y1+2-j, x+i] = (*(W[3] if j else W[2]), 255)
    Y, X = np.mgrid[:a.shape[0], :a.shape[1]]
    for f, c in ((1.25, (152, 219, 230)), (1.75, (88, 174, 196))): d = np.hypot((X-x)/((l+4)*f), (Y-y1-1)/(4.6*f)); a[eau & (np.abs(d-1) < .1/f) & (Y > y1+2) & ((X*3+Y) % 7 > 2), :3] = c
def coquille(a, x, y, R, C, n=9):
    """une grande coquille Saint-Jacques, debout, tournée vers nous (x, y : sa charnière) : des côtes rondes, un bord festonné, deux rides de croissance"""
    from dehors import autour, rgb
    Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; dx, dy = X-x, y-Y; q = np.hypot(dx, dy); an = np.arctan2(dx, np.maximum(dy, -4)); A = 1.32; u = (an/A+1)/2*n; f = u-np.floor(u); bord = R*(1-.1*(an/A)**2)+2.6*np.sin(f*math.pi)-1.2; m = (np.abs(an) < A) & (q < bord) & (dy > -1); m |= (np.abs(dx) < 11) & (dy > -5) & (dy < 5)
    a[autour(m) & ~m] = (0, 0, 0, 255); T = rgb(C); s = .5+(an/A)*.28+(q/R)*.55-.42; k = np.where(f < .14, 1, np.where(f < .4, 2, np.where(f < .84, 3, 4)))+np.where(s > .52, 1, 0)-np.where(s < .14, 1, 0); k = np.where((q > R*.6) & (q < R*.6+2) & (f > .3) & (f < .9), k-1, k); k = np.where(q < R*.2, 1+(dx > 3), k); k = np.where(q > bord-1.6, np.maximum(k, 3)+(an > .2), k); a[m, :3] = T[np.clip(k, 0, 4)][m]; a[m, 3] = 255
    b = m & (np.abs(dx) < 11) & (dy < 5) & (dy > -5) & (q > 4); a[b, :3] = T[np.where(dy > 2, 3, np.where(dx > 0, 2, 1))][b]; return m
def port(jets=False):
    from dehors import vide, ell, sol, fini, tour, groupe, rgb, piece, lettres, T_, colle, rends
    from arbres import gam
    import rochers as R_, sculpture as SC
    B, C = BR.cinq('port'); a = vide(200, 210); cx, y0 = 100, 170; Y, X = np.mgrid[:210, :200]; K = .66; nappe, onde, filet = outils(a)
    bloc(a, [tour(0, -42, 0, 7, ((0, 68), (7, 68)), C, 'briques', g=groupe(), h=7, l=21, k_=K, dt=0, r=68)], cx, y0)
    bloc(a, [tour(0, -42, 7, 19, ((7, 56), (19, 56)), B, 'briques', g=groupe(), h=5, l=13, k_=K, dt=1, r=56), tour(0, -42, 19, 25, ((19, 59), (25, 59)), C, 'briques', g=groupe(), h=6, l=19, k_=K, dt=1, r=59)], cx, y0)
    eau = nappe(ell(a, cx, y0-42-23, 51, 33), C); m = coquille(a, cx, y0-62, 58, C); pose_eau(a, m, eau)
    pied = y0-50; b = [R_.bloc(0, -8, 44, 20, 24, 711, .08, .95, irr=.2), R_.bloc(-24, 1, 18, 11, 12, 723, .14, .84, irr=.8), R_.bloc(23, 1, 16, 10, 13, 734, .14, .84, irr=.8)]
    q = np.array(R_.rocher(b, 711, tons=R_.ROC, mousse=0, taille=(140, 150, 70, 100), calme=True)); noie(q); f = np.zeros(a.shape[:2], bool); f[pied-100:pied+50, cx-70:cx+70] = q[..., 3] > 0; piece(a, (Image.fromarray(q), 70, 100), cx, pied, True); pose_eau(a, f & (Y > pied-14), eau)
    p_ = pied-23; T = gam(BRONZE); ombre(a, f, cx-3, p_-1, 15, 5); SC.vison(a, cx, p_, T, gam(SC.VERT2))
    if jets:
        x, y = cx+13, p_-2      # l'eau sort de la gueule du poisson et retombe en arc dans le bassin
        for i in range(0, 13): u = i/12; v = round(y+(u*4.9)**2); [a.__setitem__((v+j, x+i), (*(((232, 250, 252) if (j+i) % 3 else (168, 220, 232)) if j < 3 else (44, 108, 152)), 255)) for j in range(-1, 3+round(u*6))]
        onde(eau, x+12, y+29, 6, 3)
    sol(a, ell(a, cx-8, y0-40, 68, 44) & (Y > y0-80)); return fini(a, cx, y0)
def guilde(jets=False):
    """la guilde : la grande balance. Un bassin à six pans, comme une alvéole ; sur sa colonne, le fléau tient à égalité un sac de marchandise et un tas d'œufs, la monnaie de l'île ; l'abeille est posée au milieu, l'eau tombe de la couronne de la colonne"""
    from dehors import vide, ell, sol, fini, tour, groupe, rgb, autour, grille, mets
    from volumes import prisme
    from arbres import gam
    import sculpture as SC
    B, C = BR.cinq('guilde'); a = vide(220, 250); cx, y0 = 110, 206; Y, X = grille(a); nappe, onde, filet = outils(a); hexa = lambda l, p, x=0, y=-44: [(x-l/2, y-p), (x+l/2, y-p), (x+l, y), (x+l/2, y+p), (x-l/2, y+p), (x-l, y)]; T = gam(BRONZE); t = rgb(T)
    bloc(a, [prisme(hexa(78, 50), 0, 7, C, 'maconne', g=groupe(), h=7, l=20, dt=0)], cx, y0); bloc(a, [prisme(hexa(65, 41), 7, 22, B, 'maconne', g=groupe(), h=5, l=13, dt=1)], cx, y0); bloc(a, [prisme(hexa(69, 44), 22, 28, C, 'maconne', g=groupe(), h=6, l=18, dt=1)], cx, y0)
    eau = nappe(plein_(a, hexa(58, 35, cx, y0-44-26)), C); K = .66
    bloc(a, [tour(0, -44, 20, 44, ((20, 11), (44, 9)), B, 'briques', g=(g := groupe()), h=6, l=11, k_=K, dt=1, r=11), tour(0, -44, 44, 52, ((44, 12), (48, 21), (52, 23)), C, 'uni', g=groupe(), k_=K, dt=1)], cx, y0); bas = y0-44-51; nappe(ell(a, cx, bas, 19, 12), C, 3)
    bloc(a, [tour(0, -44, 48, 54, ((48, 11), (54, 10)), C, 'uni', g=(g := groupe()), k_=K, dt=0), tour(0, -44, 54, 84, ((54, 7.4), (84, 6.4)), C, 'uni', g=g, k_=K, dt=0), tour(0, -44, 84, 91, ((84, 8), (87, 11), (91, 11.5)), C, 'uni', g=groupe(), k_=K, dt=1)], cx, y0); c_ = rgb(C)
    for u, k in ((-5, 0), (-2, 1), (1, 1), (4, 2)): q = (X == cx+u) & (Y > y0-44-82) & (Y < y0-44-52); a[q, :3] = c_[k]; q = (X == cx+u+1) & (Y > y0-44-82) & (Y < y0-44-52); a[q, :3] = c_[min(4, k+2)]      # les cannelures
    h = y0-44-91      # le dessus de la colonne ; tout ce qui suit est de bronze
    SC.boules(a, cx, h, [*SC.chaine(0, ((0, 0, 4.6, 0), (0, 3, 3, 0), (0, 12, 2.6, 0))), (1, 0, 13, 4.6, 4.6, 4)], T)
    yf = h-13; SC.boules(a, cx, yf, [*SC.chaine(0, ((-39, -2, 1.4, 0), (-36, 1.4, 1.8, 0), (-20, 2.4, 2.4, 0), (0, 0, 3.2, 1), (20, 2.4, 2.4, 0), (36, 1.4, 1.8, 0), (39, -2, 1.4, 0)), 20), (1, 0, 0, 4.4, 4.4, 5)], T); a[yf-1:yf+1, cx-1:cx+1, :3] = t[0]      # le fléau, son axe
    for s in (-1, 1):      # un plateau : trois chaînes, une coupelle
        px, py = cx+s*38, yf+33; SC.boules(a, px, py, [(0, 0, -1, 15.6, 4.8, 0, 8), (0, 0, -3, 10, 4.8, 0, 8)], T); m = ell(a, px, py-1, 14, 4); a[autour(m) & ~m & (a[..., 3] == 255), :3] = t[3]; a[m, :3] = t[1]; a[m & (Y > py), :3] = t[2]
        if s < 0: SC.boules(a, px, py-1, [(0, 0, 5.6, 8.2, 6.4, 0, 7), (0, -3, 4, 5.4, 4.4, 3, 5), (0, 3.4, 4, 4.8, 4.4, 3, 5), (1, -2.2, 14, 2.4, 2, 1), (1, 2.2, 14.4, 2.4, 2.2, 1), *SC.chaine(2, ((-2.6, 11.8, 1.2, 7), (0, 11.4, 1.3, 8), (2.6, 11.8, 1.2, 7)))], gam('2a2018 5a4630 8a7048 b89a68 e0c898'))      # le sac
        else: SC.boules(a, px, py-1, [(k, x, y, 3.8, 4.6, z, 4, w) for k, (x, y, z, w) in enumerate(((-7, 4, 2, -20), (7, 4.2, 2, 18), (-3.4, 9, 1, 8), (3.8, 9.2, 1, -12), (0, 3.4, 6, 0)))], C)      # les œufs, de la même pierre ocre que le reste (R, 28/12)
        for u in (-13, 0, 13):      # chaque chaîne est d'un seul trait, son bord noir aussi : aucun trou (R, 28/12 : « des cuts de texture »)
            y1 = py-1 if u else py-5-(3 if s < 0 else 0); vu = np.zeros(X.shape, bool); P = [(round(px+u*(y-yf-1)/(py-yf-2)), y) for y in range(yf+1, y1+1)]
            for (x, y) in P: vu[y, x] = u != 0 or a[y, x, 3] < 255
            b = (autour(vu) & ~vu) & (a[..., 3] < 255); a[b] = (0, 0, 0, 255)
            for (x, y) in P:
                if vu[y, x]: a[y, x] = (*t[3 if (y-yf) % 3 else 1], 255)
    abeille(a, cx, yf-3, T)
    for x, n in ((-18, 34), (18, 34), (-7, 39), (7, 39)) if jets else (): yh = bas+round(12*math.sqrt(max(0, 1-(x/23)**2)))+2; filet(eau, cx+x, yh, yh+n-10)
    sol(a, plein_(a, hexa(78, 50, cx-8, y0-40))); return fini(a, cx, y0)
def abeille(a, x, y, T):
    """l'abeille de la guilde, celle de sa bannière, en bronze (x : son milieu, y : la pointe de son ventre)"""
    import dehors as DH
    from dehors import rgb, autour, vide
    t = vide(a.shape[1], a.shape[0]); DH.sigle(t, x, y-22, 'guilde', tuple(T[i] for i in (0, 2, 3, 3, 4))); q = t[..., 3] > 0; b = autour(q) & ~q; a[b] = (0, 0, 0, 255); a[q] = t[q]
@functools.lru_cache(None)
def fontaine(pays='plaines', jets=False):
    """jets : l'eau qui tombe. Rien ne bouge encore dans le jeu : une eau figée ferait bizarre (R, 28/12). Les bassins sont pleins et calmes ; les jets sont gardés à part (`jets_`)"""
    return {'plaines': plaines, 'montagnes': montagnes, 'port': port, 'guilde': guilde}[pays](jets)
def jets_(pays):
    """l'eau qui tombe, seule, à poser telle quelle sur la fontaine (même image, même pied) : la première image d'une animation à venir"""
    (a, x, y), b = fontaine(pays, True), fontaine(pays)[0]; a, b = np.array(a), np.array(b); a[(a == b).all(-1)] = 0; return Image.fromarray(a), x, y
if __name__ == '__main__':
    im = Image.new('RGBA', (750, 220), (110, 110, 112, 255))
    for i, p in enumerate(('plaines', 'montagnes', 'port', 'guilde')): q, x, y = fontaine(p); im.alpha_composite(q, (92+186*i-x, 208-y))
    im.resize((2250, 660), 0).save(sys.argv[1])
    if len(sys.argv) > 2:      # la texture des jets, à part, en taille réelle : une case de 220 sur 250 par fontaine, le pied en 110, 210
        im = Image.new('RGBA', (880, 250)); [im.alpha_composite(q, (220*i+110-x, 210-y)) for i, (q, x, y) in enumerate(map(jets_, ('plaines', 'montagnes', 'port', 'guilde')))]; im.save(sys.argv[2])
