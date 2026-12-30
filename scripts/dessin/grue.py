"""La grue de la carrière (R, 28/12 : « la machine […] trop simple, je suis sûr que tu peux faire mieux ») : une grande roue où l'on marche, comme sur les chantiers du Moyen Âge.
Elle se lit de gauche à droite : on marche dans la roue, la corde s'enroule sur son moyeu, passe en haut du mât, file au bout de la flèche et sort un bloc de la fosse, tenu par deux cordes et un crochet. Dessinée à la main, pièce par pièce, du fond vers nous ; x vers la droite, y vers le bas, (0, 0) : le sol au pied du mât. python3 grue.py <png>"""
import sys; sys.dont_write_bytecode = True
import math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from facades import CHENE, FONCE, FER
import matiere as MT
W, H, OX, OY = 300, 250, 150, 155
B, S_, F, C = [np.array([c[:3] for c in q]) for q in (CHENE, FONCE, FER, ((74, 52, 24), (124, 92, 44), (176, 140, 76), (220, 192, 128), (240, 220, 168)))]
Y, X = np.mgrid[:H, :W]; X, Y = X-OX, Y-OY
class Grue:
    def __init__(s, sens=1): s.o = np.zeros((H, W, 4), int); s.k = sens      # sens -1 : la flèche vers la gauche ; on retourne les points, la lumière se recalcule
    def pose(s, m, t, noir=True):
        """une pièce : son masque, ses tons, un trait noir autour"""
        if noir: p = np.pad(m, 1); n = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m; s.o[n] = (0, 0, 0, 255)
        s.o[m, :3] = t[m]; s.o[m, 3] = 255
    def poutre(s, x0, y0, x1, y1, e, g=1, T=B, ombre=0, noir=True):
        """une pièce de bois, d'un point à l'autre, épaisse de e : son arête au jour (en haut, à droite), ses veines, un nœud, ses bouts plus clairs"""
        x0, x1 = s.k*x0, s.k*x1; L = math.hypot(x1-x0, y1-y0); a, b = (x1-x0)/L, (y1-y0)/L; u, v = (X-x0)*a+(Y-y0)*b, (X-x0)*-b+(Y-y0)*a; jour = -1 if (-b)*1-(a)*1.2 < 0 else 1      # le côté qui regarde en haut à droite
        w = v*-jour*-1 if jour == 1 else -v; m = (u >= 0) & (u <= L) & (np.abs(v) <= e/2); k = np.where(w > e/2-1.4, 4, np.where(w > -e*.12, 3, np.where(w > -e/2+1.3, 2, 1)))
        r = np.random.default_rng(g); N = MT.bruit(24, int(L)+3, g*3+1, 1, 9); i, j = np.clip((v+12).astype(int), 0, 23), np.clip(u.astype(int), 0, int(L)+2); veine = (N[i, j] > .7) & (k < 4); k = np.where(veine, k-1, k); k = np.where((N[i, j] < .16) & (k < 4) & (k > 1), k+1, k)
        if L > 34 and e > 5: c = r.uniform(.3, .7)*L; q = np.hypot((u-c)/1.7, v); k = np.where(q < 1.1, 0, np.where(q < 2, 1, k))
        k = np.where((u < 1.4) | (u > L-1.4), np.minimum(k+1, 4), k); s.pose(m, T[np.clip(k-ombre, 0, 4)], noir)
    def bande(s, x, y, a, l, e):
        """une bande de fer autour d'une pièce ; a : la pente de la pièce, en degrés ; l : ce qu'elle entoure ; ses deux clous"""
        x, a = s.k*x, s.k*a; c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); u, v = (X-x)*c+(Y-y)*d, -(X-x)*d+(Y-y)*c; m = (np.abs(u) <= e/2) & (np.abs(v) <= l/2); k = np.where(u > e/2-1.2, 3, np.where(u < -e/2+1.2, 1, 2)); s.pose(m, F[k])
        for q in (-1, 1): i, j = round(x-d*l*.26*q), round(y+c*l*.26*q); s.o[j+OY, i+OX, :3] = F[4]; s.o[j+OY+1, i+OX, :3] = F[0]
    def corde(s, x0, y0, x1, y1):
        """une corde tendue : deux fils clairs et leur torsade, un trait noir de chaque côté"""
        x0, x1 = s.k*x0, s.k*x1; L = math.hypot(x1-x0, y1-y0); a, b = (x1-x0)/L, (y1-y0)/L; u, v = (X-x0)*a+(Y-y0)*b, -(X-x0)*b+(Y-y0)*a; m = (u >= 0) & (u <= L) & (np.abs(v) <= 1); s.pose(m, C[np.where((u+v*1.5) % 5 < 1.6, 1, np.where(v < 0, 3, 2))])
    def disque(s, x, y, r, T, noir=True, dans=0):
        x = s.k*x; r += .45      # sans cela, une pointe d'un pixel sort en haut, en bas et sur les côtés
        d = np.hypot(X-x, Y-y); j = ((X-x)*.55-(Y-y)*.83)/max(1, r); m = (d <= r) & (d >= dans); s.pose(m, T[np.clip(np.digitize(j+.12*np.sin(X*1.3+Y*.9), (-.6, -.05, .55))+1, 0, 4)], noir)
    def poulie(s, x, y, r=6):
        s.disque(x, y, r, F); s.disque(x, y, r-2.4, C, False); s.disque(x, y, 1.2, F)
def roue(s, x, y, R=35.45, prof=11):
    """la grande roue : sa jante du fond, les barreaux où l'on pose les pieds, sa jante de devant et ses rayons"""
    x_ = s.k*x; dx, dy = X-x_, Y-y; d, a = np.hypot(dx, dy), np.degrees(np.arctan2(dy, dx)) % 360; d2 = np.hypot(dx, dy+prof); a2 = np.degrees(np.arctan2(dy+prof, dx)) % 360
    m = (d2 <= R) & (d2 >= R-5); s.pose(m, S_[np.clip(np.where(d2 > R-1.6, 3, 2)-((a2 % 45) < 2.5), 0, 4)])
    for t in range(0, 360, 45): c, e = math.cos(math.radians(t+10)), math.sin(math.radians(t+10)); s.poutre(x+c*5, y-prof+e*5, x+c*(R-4), y-prof+e*(R-4), 3.2, t+2, S_)
    for k in range(24):      # les barreaux, d'une jante à l'autre
        t = math.radians(k*15+4); px, py = round(x_+math.cos(t)*(R-2.6)), round(y+math.sin(t)*(R-2.6)); m = (np.abs(X-px) <= 1) & (Y <= py) & (Y >= py-prof); s.pose(m, B[np.where(X-px == 1, 3, np.where(Y < py-prof+4, 1, 2))])
    for t in range(0, 360, 45): c, e = math.cos(math.radians(t+22)), math.sin(math.radians(t+22)); s.poutre(x+c*5, y+e*5, x+c*(R-4), y+e*(R-4), 4.4, t+5)
    m = (d <= R) & (d >= R-6); jour = (dx*.55-dy*.83)/R; k = np.digitize(jour+.16*np.sin(a*.35)+.1*np.sin(a*1.1+d), (-.5, .15, .75))+1; k = np.where(d > R-1.3, np.minimum(k+1, 4), k); k = np.where(d < R-4.7, np.maximum(k-1, 0), k)
    k = np.where(((a+(d-R)*1.2) % 45) < 1.9, 0, k); s.pose(m, B[np.clip(k, 0, 4)])      # huit pièces de bois courbe, leurs joints
    for t in range(0, 360, 45):
        for q in (-6, 8): i, j = round(x_+math.cos(math.radians(t+q))*(R-3)), round(y+math.sin(math.radians(t+q))*(R-3)); s.o[j+OY, i+OX, :3] = F[4]; s.o[j+OY+1, i+OX, :3] = F[0]; s.o[j+OY, i+OX+1, :3] = F[2]
def elingue(s, x, y, l, p, h, haut):
    """le bloc pend comme un paquet (R, 28/12 : « la pince tient bizarrement la pierre ») : deux cordes passent dessous, remontent devant et derrière, et se rejoignent au crochet ; elles tournent sous l'arête du bas. x : son milieu, y : le bas de sa face, haut : où est le crochet"""
    e = l/2-5
    for q in (-1, 1): s.corde(x+q*e, y-h-p+1, x+q*1.5, haut+4)      # les brins de derrière, puis ceux de devant
    for q in (-1, 1): s.corde(x+q*e, y-h, x+q*2.5, haut+5); s.corde(x+q*e, y+1, x+q*e, y-h)
    m = (np.abs(X-x) <= 1) & (Y >= haut-5) & (Y <= haut); s.pose(m, F[np.where(X > x, 4, 2)]); a = np.hypot(X-x, Y-haut-3); m = (a <= 5) & (a >= 2.6) & ~((X < x-1) & (Y < haut+3)); s.pose(m, F[np.where(X-x-(Y-haut) > -1, 3, np.where(X < x-1, 1, 2))])
def cage(s, x, y, haut, r=20, h=42, F_=None):
    """la cage du cachot, au bout de la corde : un plancher de bois, des barreaux ronds et bien écartés, trois cercles rivetés, un dôme dont les côtes se rejoignent sous l'anneau ; l'ombre du dedans la détache de ce qui est derrière ; x : son milieu, y : le bas, haut : l'anneau"""
    x = s.k*x; k = .4; ry = r*k; yb, yt = y-ry, y-ry-h; U = X-x; zero = np.zeros(X.shape, int); arc = lambda q: ry*np.sqrt(np.maximum(0, 1-(q/r)**2)); y0 = haut+8
    t = np.clip((Y-y0)/(yt-y0), 0, 1); demi = r*np.sqrt(1-(1-t)**2)      # la demi-largeur du dôme
    m = ((np.abs(U) <= r) & (Y >= yt) & (Y <= yb+arc(U))) | ((np.abs(U) <= demi) & (Y >= y0) & (Y <= yt)); o = s.o[m]; s.o[m] = np.column_stack([np.zeros((len(o), 3), int)+(14, 12, 18), np.full(len(o), 150)])
    m = np.hypot(U, (Y-yb)/k) <= r; s.pose(m, B[np.where(np.floor(U).astype(int) % 7 == 0, 1, np.where(U > 4, 3, 2))])
    for q in (-12, 0, 12): e = arc(q); s.pose((np.abs(U-q) < 1) & (Y > yt-e) & (Y < yb-e), F[zero+1], False)      # les barreaux du fond, dans l'ombre
    ton = lambda b: np.where(U > r*.72, 2, np.where(U > r*.1, 4, np.where(U > -r*.55, 3, 2)))-b
    def cercle(cy, devant, e=5):
        v = Y-cy-arc(U) if devant else Y-cy+arc(U); m = (np.abs(U) <= r+.5) & (v >= 0) & (v < (e if devant else 2)); s.pose(m, F[np.clip(ton(np.where(v < 1, -1, np.where(v >= e-2, 1, 0))), 0, 4)] if devant else F[zero+1])
        if devant:
            for q in (-15, -5, 5, 15): j, i = round(float(cy+ry*math.sqrt(1-(q/r)**2)))+2+OY, round(x+q)+OX; s.o[j, i, :3] = F[4]; s.o[j+1, i, :3] = F[0]
    cercle(yt-1, False)
    def barre(m, w): s.pose(m, (F if F_ is None else F_)[np.where(w < -.5, 1, np.where(w < .5, 3, 4))])      # un barreau rond : l'ombre, le corps, l'éclat à droite
    for q in (-1, 1, -.5, .5, 0): w = np.round(U-q*demi*.97); barre((np.abs(w) <= 1) & (Y >= y0) & (Y <= yt+arc(q*r)), w)
    for q in (-19, -10, 0, 10, 19): e = arc(q); w = U-q; barre((np.abs(w) <= 1) & (Y > yt+e) & (Y < yb+e), w)
    cercle(yt-1, True); cercle(yt+h*.5, True, 4); cercle(yb-2, True, 6)
    s.disque(s.k*x, y0-1, 4, F); a = np.hypot(U, Y-haut); s.pose((a <= 5) & (a >= 2.4), F[np.where(U-(Y-haut) > 2, 4, np.where(U-(Y-haut) > -3, 3, 1))])
def grue(g=0, sens=1, charge='bloc', bas=60, fl=88, bois=1, barreaux=None):
    """sens : 1, la flèche à droite, -1, à gauche ; charge : le bloc de la carrière, ou la cage du cachot, son fond `bas` pixels au-dessous du sol de la grue"""
    import chantier_carriere as CC; hf = -119-(fl-88)*.3; sur = lambda y: 30+(fl-30)*(y+56)/(hf+56)      # fl : jusqu'où va la flèche
    s = Grue(sens); om = np.zeros((H, W), bool); om |= ((X+sens*30)/44.)**2+((Y-3)/8.)**2 < 1; om |= (np.abs(X-sens*6) < 44) & (Y > -4) & (Y < 9) & (X+Y*1.5 > (-30 if sens > 0 else -46)); om |= (charge == 'bloc') & (((X-85)/15.)**2+((Y-29)/6.)**2 < 1); s.o[om] = (0, 0, 0, 88)      # l'ombre ; celle du bloc est au fond du trou
    rx, ry = -27, -45
    s.poutre(-58, -15, 42, -15, 6, 3, S_)      # la semelle du fond, ses deux jambes
    s.poutre(rx-21, -16, rx-2, ry-13, 5, 4, S_); s.poutre(rx+21, -16, rx+2, ry-13, 5, 6, S_)
    s.corde(rx+7, ry-14, 27, -109)      # la corde monte du moyeu au mât
    roue(s, rx, ry)
    for x in (-52, 0, 38): s.poutre(x, -16, x, 1, 6, x+70, S_, 0)      # les traverses, d'une semelle à l'autre
    s.poutre(28, 0, 28, -112, 9, 11)      # le mât
    s.poutre(4, -2, 26, -40, 5.4, 12); s.poutre(50, -2, 30, -40, 5.4, 13)      # ses deux jambes de force
    s.poutre(30, -56, fl, hf, 7.4, 14)      # la flèche, et le bras qui la tient
    s.poutre(31, -92, 60 if fl == 88 else sur(-92)-3, -92, 5, 15); s.bande(61 if fl == 88 else sur(-91), -91, 0, 9, 4)
    s.poutre(-62, 1, 54, 1, 7, 16)      # la semelle de devant
    s.poutre(rx-22, -1, rx-1, ry, 5.6, 17); s.poutre(rx+22, -1, rx+1, ry, 5.6, 18); s.poutre(rx-13, -17, rx+13, -17, 4, 19)      # le chevalet, devant la roue
    for x, y, a, l, e in ((28, -9, 90, 11, 5), (28, -58, 90, 13, 6), (28, -90, 90, 11, 5), (28, -105, 90, 11, 5), (fl-8, -110 if fl == 88 else hf+7.5, -47 if fl == 88 else math.degrees(math.atan2(hf+56, fl-30)), 9, 4), (rx-21, 1, 0, 9, 4), (rx+22, 1, 0, 9, 4), (46, 1, 0, 9, 4)): s.bande(x, y, a, l, e)
    s.disque(rx, ry, 9, C); d, a = np.hypot(X-sens*rx, Y-ry), np.arctan2(Y-ry, X-sens*rx); m = (d <= 9) & (d > 4) & ((d+a/2/math.pi*2.6) % 2.6 < .9); s.o[m, :3] = C[1]; s.disque(rx, ry, 4, F); s.disque(rx, ry, 1.3, F, False)      # la corde enroulée sur le moyeu
    s.corde(30, -117, fl, hf-6); s.corde(fl+5, hf+3, fl+5, -76 if charge == 'bloc' else bas-84)      # du mât à la flèche, puis le bloc
    s.poulie(28, -112, 6); s.poulie(fl, hf, 6)
    if bois != 1:      # un bois plus ou moins foncé ; le fer et la corde ne changent pas
        for t in np.concatenate([B, S_]): z = (s.o[..., :3] == t).all(-1) & (s.o[..., 3] == 255); s.o[z, 3] = 254; s.o[z, :3] = t*(bois, bois*.97, bois*.95)
        s.o[s.o[..., 3] == 254, 3] = 255
    if charge == 'cage': cage(s, fl+5, bas, bas-81, F_=barreaux); return Image.fromarray(s.o.astype(np.uint8), 'RGBA'), OX, OY
    im = Image.fromarray(s.o.astype(np.uint8), 'RGBA').copy(); l, h, p = 25, 14, 13; CC.pose_pierre(im.load(), OX+93-13, OY-22, CC.pierre(l, p, h, 9, (0, 0, 0, 4), 0)); s.o = np.array(im).astype(int); elingue(s, 93, -23, l, p, h, -72)
    return Image.fromarray(s.o.astype(np.uint8), 'RGBA'), OX, OY
if __name__ == '__main__': i = grue()[0]; o = Image.new('RGBA', i.size, (124, 120, 100, 255)); o.alpha_composite(i); o.convert('RGB').resize((i.width*5, i.height*5), 0).save(sys.argv[1])
