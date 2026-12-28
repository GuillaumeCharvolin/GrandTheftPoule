"""Le moulin-pont (R, 27/12 : « mets-les à droite de la rivière, avec une roue qui est dans l'eau, et le moulin est lui-même le pont … un truc un peu plus grandiose »).
Le corps est sur la rive droite ; une aile à colombages, portée au-dessus de l'eau, longe le tablier ; au bout, la roue à aubes. La rivière descend vers nous : la roue tourne donc dans le sens du courant, on la voit par la tranche, comme un tambour de planches.
piece(stade, var) → (image, ox, oy) ; (ox, oy) : la rive droite, au pied de la façade. python3 moulin_pont.py <png> : la planche"""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from facades import *
from facades import ICONES
from volumes import NOIR
import meubles as M, village as V
from PIL import ImageDraw
EAU_ = 200; R_ROUE, L_ROUE = 46, 46; X_ROUE = -EAU_+36; Y_ROUE, Z_ROUE = -66, 24      # la rivière fait 200 pixels de large ; la roue tient entre la rive gauche et l'aile
POULE = ('......kk..', '.....krrk.', '....kokkk.', 'kk..koook.', 'kokkoodk..', 'koooooodk.', '.koooodk..', '..koddk...', '...kkk....', '...kjk....')
def tambour(im, x, y, r=R_ROUE, l=L_ROUE, n=18, t=.3):
    """la roue vue par la tranche, comme celle d'un bateau à aubes : le tambour de planches, trois cercles, et les pales qui débordent de chaque côté ; elle prend la lumière comme un rouleau"""
    px = im.load(); D = r*math.sqrt(2); a, b = round(x-l/2)+4, round(x+l/2)-4; T = gam('1c120a 3a2411 5c3a1c 865628 b07c40 d8a866'); di = (r-9)*math.sqrt(2)
    for v in range(-round(di), round(di)+1):      # le tambour, au fond : sombre, un peu plus clair vers le haut
        q = 2 if -.75 < v/di < -.2 else 1
        for u in range(a+1, b): px[u, y+v] = T[q-(1 if (u-a) % 9 == 0 else 0)]
    for u in (a, b): [px.__setitem__((u, y+v), N) for v in range(-round(di), round(di)+1)]
    def ton_(c): return 5 if c < -.72 else 4 if c < -.3 else 3 if c < .3 else 2      # c : de -1, en haut, à 1, dans l'eau
    for u0 in (a+3, round(x)-2, b-7):      # les cercles
        for v in range(-round(D)+3, round(D)-2):
            for i in range(5): px[u0+i, y+v] = N if i in (0, 4) else T[max(1, ton_(v/D)-(i == 3)-1)]
    for k in range(n):
        phi = 2*math.pi*(k+t)/n
        if not 0 < phi < math.pi: continue
        c = math.cos(phi); y0, y1 = sorted((-(r-10)*math.sqrt(2)*c, -D*c)); e = max(4, y1-y0); m = (y0+y1)/2; y0, y1 = round(m-e/2), round(m+e/2); q = ton_(m/D); L = round(x-l/2), round(x+l/2)
        for v in range(y0-1, y1+1):
            for u in range(L[0], L[1]+1):
                if (v in (y0-1, y1) and u in L): continue
                px[u, y+v] = N if v in (y0-1, y1) or u in L else T[min(5, q+1) if v == y0 else max(1, q-1) if v == y1-1 or (u-L[0]) % 16 == 15 else q]
def poule(im, x, y):
    """la girouette : une poule dorée"""
    d = im.load(); C = dict(k=N, o=OR[3], d=OR[2], r=(200, 44, 30, 255), j=OR[2])
    for j, l in enumerate(POULE):
        for i, q in enumerate(l):
            if q != '.': d[x-5+i, y-len(POULE)+j] = C[q]
def meule(im, x, y, r=11):
    """une vieille meule posée contre le mur"""
    d = im.load(); T = gam('3c3a3c 625f5e 86827c aaa498 c8c2b4')
    for j in range(-r-1, r+2):
        for i in range(-r-1, r+2):
            h = math.hypot(i, j)
            if h < r+1: d[x+i, y-r+j] = N if h > r-.1 or h < 3 else T[1 if h > r-1.6 and i-j < 0 else 4 if h > r-1.8 and i-j > 6 else 1 if abs((math.atan2(j, i)*8/math.pi) % 1-.5) < .1 and h > 4 else 3 if i-j > 0 else 2]
def sac(im, x, y, k=0):
    """un sac de farine"""
    d = im.load(); T = gam('7a6444 a88c62 d0b888 ecdcb4')
    for j in range(15):
        w = (2, 3, 2, 4, 5, 6, 6, 7, 7, 7, 7, 7, 7, 6, 5)[j]
        for i in range(-w-1, w+2): d[x+i, y-15+j] = N if abs(i) == w+1 or j == 14 else T[1] if j == 2 or i < -w+2 else T[3] if i > w-3 and j > 4 else T[2]
    [d.__setitem__((x+i, y-16), N) for i in range(-2, 3)]
@functools.lru_cache(None)
def piece(stade=2, var=0):
    P = 'plaines'; w = 58+4*stade; x0, x1 = 38, 38+2*w; xc = (x0+x1)/2; h = 74; D = 74; T_ = PAYS[P]['tissu']; xp = xc-14*(var % 2 == 0)+14*(var % 2)
    a, b, z, h2, D2 = -EAU_+68, x0+2, 36, 42, 62; pe = []
    # l'aile, au-dessus de l'eau : sur ses poutres, une rangée de fenêtres, son toit de chaume
    L = murs(a, b, h2, D2, P, stade, z=z)+toit(a, b, D2, z+h2, P, stade=stade)+[pave(q, q+5, -D2, 3.5, z-6, z, FONCE, 'uni', g=groupe(), dt=1) for q in range(a+2, b-6, 21)]+[pave(a-1, b, -2, 2.4, z-1, z+3, FONCE, g=groupe(), dt=1)]+[pave(q, q+5, -3, 2, 0, z-6, FONCE, axe='z', g=groupe(), dt=1) for q in (a+2, a+44, a+86, b-9)]
    for x in (a+26, a+66, a+106): L += fenetre(x, z+13, w=15, h=16, stade=stade, T=T_, volets=False)+jardiniere(x, z+13)
    # le corps : un haut pignon vers la route, le grenier et sa poulie
    L += murs(x0, x1, h, D, P, stade, sauf=[(xp, 14)])+pignon(x0, x1, D, h, P, stade=stade)+porte(xp, w=26, h=34, stade=stade, double=True)+fenetre(xc, h+8, w=17, h=18, stade=stade, volets=False)
    haut = L[-1].get('haut_') or 0; o = xp+(34 if var % 2 == 0 else -34); L += fenetre(o, 15, w=19, h=17, stade=stade, T=T_, volets=False)+jardiniere(o, 15)+fenetre(xc-28, 48, w=13, h=14, stade=stade, T=T_, volets=False)+fenetre(xc+28, 48, w=13, h=14, stade=stade, T=T_, volets=False)
    L += [pave(xc-2.5, xc+2.5, 0, 22, h+34, h+39, FONCE, g=groupe(), dt=1)]+enseigne(xp-30 if var % 2 == 0 else xp+30, 14)
    e = xp-30 if var % 2 == 0 else xp+30
    # la rive gauche : la pile de pierre où tourne l'arbre de la roue
    L += [pave(-EAU_-16, -EAU_+9, Y_ROUE-13, Y_ROUE+13, 0, Z_ROUE+14, PIERRE, 'maconne', h=9, l=15, g=groupe(), dt=1), pave(-EAU_-18, -EAU_+11, Y_ROUE-15, Y_ROUE+15, Z_ROUE+14, Z_ROUE+18, PIERRE, 'uni', g=groupe(), dt=2), rondin(-EAU_+8, a+2, Y_ROUE, Z_ROUE, 4.2, FONCE, 'bois', g=groupe())]
    def f(im, ox, oy):
        d = im.load()
        for j in range(oy-z-6, oy-3):      # sous l'aile, l'eau est à l'ombre
            for i in range(ox+a-10, ox-0):
                if d[i, j][3] == 0: d[i, j] = (0, 0, 0, 92)
        tambour(im, ox+X_ROUE, oy+Y_ROUE-Z_ROUE); d = im.load(); D_ = round(R_ROUE*math.sqrt(2)); Y = oy+Y_ROUE-Z_ROUE+D_
        for i in range(-L_ROUE//2-7, L_ROUE//2+8):      # elle brasse l'eau : une ligne d'écume au pied
            k = (i*37+11) % 7
            for j in range(-3-(k > 3)*2, 2+k % 3): d[ox+X_ROUE+i, Y+j] = (EAU[4] if j < -1 or (i+j) % 3 == 0 else EAU[3])
        for i, j in ((-18, -10), (-6, -13), (9, -11), (20, -8), (-27, -6), (27, -5)): d[ox+X_ROUE+i, Y+j] = d[ox+X_ROUE+i+1, Y+j] = EAU[4]
        cx, cy = round(ox+xc), oy-h-34+22      # la corde de la poulie, et le sac qui monte
        for j in range(0, 30): d[cx, cy+j-2] = (176, 144, 84, 255); d[cx-1, cy+j-2] = N; d[cx+1, cy+j-2] = N
        sac(im, cx, cy+43); affiche(e, 14, 'epi')(im, ox, oy); meule(im, round(ox+(x1-13 if var % 2 == 0 else x0+16)), oy+2)
        for k, q in enumerate(((x0+13, 3), (x0+26, 6)) if var % 2 == 0 else ((x1-12, 3), (x1-26, 6))): sac(im, round(ox+q[0]), oy+q[1])
        for x in (a+26, a+66, a+106): fleurs(im, round(ox+x), oy-z-5+3, 18, g=int(x)+9)
        fleurs(im, round(ox+o), oy-15+8, 18, g=4)
        t = oy-round(haut_()); [d.__setitem__((round(ox+xc)+i, t-j), N if i else OR[2]) for i in (-1, 0, 1) for j in range(-2, 12)]; poule(im, round(ox+xc), t-10)
    def haut_(): return max((q.get('haut_', 0) for q in L), default=0)
    return rends(L, 2*(EAU_+60), 330, bas=40, peint=[f])
CHOIX = {'1': (3, 0), '2': (1, 1), '3': (2, 0)}      # sur la grand-route, en pierre et en fer ; aux champs, en torchis ; chez les bûcherons, en moellons
def poser(s):
    """chaque moulin, contre le bord de son pont : l'aile s'y appuie"""
    for nom, k, X, Y, ux, uy, long, hw in s.lesponts:
        if not nom.startswith('le moulin-pont'): continue
        im, ox, oy = piece(*CHOIX[nom[-1]]); s.image(im, round(X)+EAU_//2, round(Y-hw)-4, ox, oy)
if __name__ == '__main__':
    from PIL import Image
    I = [piece(s, v) for s, v in ((1, 1), (2, 0), (3, 1))]; o = Image.new('RGB', (sum(i[0].width for i in I)//2*2, 330), (60, 110, 50)); x = 0
    for i, ox, oy in I: ImageDraw.Draw(o).rectangle((x+ox-EAU_, 0, x+ox, 330), fill=(36, 112, 148)); o.paste(i, (x, 0), i); x += i.width
    o.save(sys.argv[1]); print(o.size)
