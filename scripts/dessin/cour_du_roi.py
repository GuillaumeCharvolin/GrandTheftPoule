"""La place forte des plaines, autour du château (`chateau.py`) : la caserne et sa tour-prison, l'écurie, le terrain d'exercice, le jardin de buis, le potager, et les trois sols dessinés (la cour d'honneur, la cour du roi et son renard de mosaïque, le sable d'exercice).
R : « Faut faire une vraie cours du Roi », « avec des postes de garde en hauteux et un escalier pour monter ». Chaque pièce rend (image, x du milieu, y du pied) ; `plan.COEURS` dit où elle est. python3 cour_du_roi.py <png> [pièce …]"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import chateau as CH, briques as BR, copies as CO, dehors as DH, place as PC, facades as FC, meubles as M, village as VI, fort as FO, couvertures as CV
from facades import pave, tour, taille, buche, rondin, groupe, murs, usage, toit, pignon, fenetre, rends, FONCE, CHENE, NOIR, FER, OR, PIERRE, PORTES, PAYS
from dehors import vide, rgb, autour, mets, grille, rect, ell, colle, lettres, sol, fini, gam
from chateau import CREME, SOMBRE, TUILE, mur, chaine, bandeau, pose_tampon, verriere, petite, souche, vert, lucarne, ronde, colombage, baie
N = (0, 0, 0, 255); BUIS = gam('0c2c14 154a20 226e2e 3c9640 6cc458'); PAILLE = gam('6a4414 9c6c20 cc9634 ecc458 fce890'); ROUGE = PAYS['montagnes']['tissu']
# ─── la caserne ───
@functools.lru_cache(None)
def barreaux(w=13, h=13):
    """la fenêtre du cachot : un cadre de pierre, le noir, trois barreaux de fer"""
    a = np.zeros((h+8, w+8, 4), int); Y, X = np.mgrid[:h+8, :w+8]; C = rgb(CREME); a[..., 3] = 255; a[..., :3] = C[3]; a[Y == 0, :3] = C[4]; a[X < 3, :3] = C[2]; a[Y > h+5, :3] = C[2]; a[(Y == 0) | (Y == h+7) | (X == 0) | (X == w+7)] = N; a[1, 1:-1, :3] = C[4]
    m = (X >= 4) & (X < w+4) & (Y >= 4) & (Y < h+4); a[autour(m) & ~m] = N; a[m, :3] = (16, 14, 22); a[m & (Y > h), :3] = (34, 28, 34); F_ = rgb(FER)
    for x in (6, 10, 14): b = m & (X >= x-1) & (X <= x+1); a[b, :3] = 0; a[m & (X == x), :3] = F_[3]; a[m & (X == x) & (Y % 5 == 0), :3] = F_[4]
    return a.astype(np.uint8)
@functools.lru_cache(None)
def caserne():
    """la caserne : le corps de garde, son étage où dorment les gardes, et la tour du cachot, basse et large, sans toit, où l'on n'entre que par une petite porte"""
    a, b, D = -72, 168, 56; L = [mur(a, b, -D, 0, 0, 46), pave(a-1.4, b+1.4, -D, 2.4, 0, 9, CREME, 'maconne', h=9, l=21, g=groupe(), dt=0)]+chaine(a, b, 0, 9, 46)
    L += [pave(x-3, x+3, 0, 6, 40, 46, FONCE, 'bois', axe='z', g=groupe(), dt=1) for x in np.linspace(a+8, b-8, 9)]+murs(a-3, b+3, 38, D+6, 'plaines', 3, y=6, z=46, poteaux=(-12, 48, 108))+[pave(a-3, b+3, 6, 9, 46, 50, FONCE, g=groupe(), dt=1)]
    for x in (-42, 18, 78, 138): L += fenetre(x, 60, 6, stade=3, T=PAYS['plaines']['tissu'], torchis=True)
    L += vert(a-3, b+3, D+6, 84, 6, .95)+sum((lucarne(x, 92, -4) for x in (18, 78)), [])+souche(140, -40, 100, 146)
    PORTES.append((30, -36, 66, 2, True)); L += pose_tampon(CH.portail(30, 34, 6), 48, 0, 0, 3)
    for x in (-52, -30, 98, 120): L += pose_tampon(verriere(9, 20, 4), x, 14, 0)
    x, y, r, h = -112, -24, 46, 74; L += [tour(x, y, 0, 11, ((0, r+4), (11, r+3)), CREME, 'briques', h=11, l=19, r=r+3, g=groupe(), dt=0), tour(x, y, 11, h, ((11, r), (h, r)), SOMBRE, 'briques', h=7, l=19, r=r, g=groupe(), dt=1), tour(x, y, h-10, h-4, ((h-10, r+.5), (h-4, r+4)), CREME, 'briques', h=6, l=12, r=r, g=groupe(), dt=1), tour(x, y, h-4, h+6, ((h-4, r+4), (h+6, r+4)), SOMBRE, 'briques', h=7, l=17, r=r+4, g=groupe(), dt=1), tour(x, y, h+6, h+9, ((h+6, r+5), (h+9, r+5)), CREME, 'briques', h=9, l=19, r=r+5, g=(q := groupe()), dt=1), tour(x, y, h+9, h+9.2, ((h+9, r-3), (h+9.2, r-3)), CREME, 'maconne', h=9, l=15, g=1, dt=-1)]
    for k in range(12): t = math.radians(k*30+15); u, v = x+(r+.5)*math.cos(t), y+.62*(r+.5)*math.sin(t); L += [pave(u-6.5, u+6.5, v-3.4, v+3.4, h+9, h+19, CREME, 'uni', g=groupe(), dt=1)]
    def peint(im, ox, oy):
        for g in (-35, 16):
            s = .62*(r*r-g*g)**.5; q = Image.fromarray(barreaux()); im.alpha_composite(q, (round(ox+x+g)-q.width//2, round(oy+y+s-32)-q.height))
        q = FO.petite_porte(BR.muraille('plaines')); g = -13; s = .62*(r*r-g*g)**.5; im.alpha_composite(q, (round(ox+x+g)-q.width//2, round(oy+y+s)-q.height+1))
        FC.CM.accroche(im, ox+48, oy-38, 'epee')
    return rends(L, 420, 260, bas=40, peint=[peint])
# ─── l'écurie ───
@functools.lru_cache(None)
def stalle(w=34, h=38):
    """un box : l'ombre et la paille dedans, la porte basse en planches, sa traverse et ses pentures ; ouvert au-dessus, un licol pendu"""
    W, H = w+8, h+4; a = np.zeros((H, W, 4), int); Y, X = np.mgrid[:H, :W]; F, C, Fe = rgb(FONCE), rgb(CHENE), rgb(FER); a[..., 3] = 255; a[..., :3] = F[2]; a[(X == 1) | (X == W-4), :3] = F[1]; a[(X == 2) | (X == W-2), :3] = F[3]; a[(Y == 1), :3] = F[4]; a[(Y == 2) | (Y == 3), :3] = F[3]; a[(X == 0) | (X == W-1) | (Y == 0)] = N
    m = (X >= 4) & (X < W-4) & (Y >= 4); a[(X == 3) | (X == W-4)] = N; a[(Y == 4) & (X > 3) & (X < W-4)] = N; bas = H-20; a[m, :3] = (24, 18, 20); a[m & (Y > 12), :3] = (38, 28, 26)
    p = rgb(PAILLE); r = random.Random(5); foin = m & (Y > bas-7-(np.sin(X*.5)*1.6)); a[foin, :3] = p[1]
    for _ in range(26):
        x, y, d = r.randint(5, W-8), r.randint(bas-7, bas-1), r.choice((-1, 0, 1))
        for i in range(4):
            if 4 <= x+i < W-4 and foin[y+(d*i)//2, x+i]: a[y+(d*i)//2, x+i, :3] = p[2+(i > 1)]
    d = m & (Y >= bas); a[d, :3] = C[2]; a[d & ((X-4) % 7 == 0), :3] = C[0]; a[d & ((X-4) % 7 == 6), :3] = C[3]; a[d & ((X*7+Y*3) % 29 == 0), :3] = C[1]; a[m & (np.abs(Y-bas) < 1)] = N
    for y in (bas+4, H-5): t = m & (np.abs(Y-y) <= 2); a[t & (np.abs(Y-y) == 2)] = N; a[t & (Y == y-1), :3] = C[4]; a[t & (Y == y), :3] = C[3]; a[t & (Y == y+1), :3] = C[2]
    for y in (bas+4, H-5): t = (np.abs(Y-y) <= 1) & (X >= 4) & (X < 13); a[t, :3] = Fe[2]; a[t & (Y == y-1), :3] = Fe[3]; a[t & (X % 4 == 2) & (Y == y), :3] = Fe[4]; a[(np.abs(Y-y) <= 2) & (X == 13)] = N
    a[bas+8:bas+11, W-11:W-7] = N; a[bas+9, W-10:W-8, :3] = Fe[4]
    return a.astype(np.uint8)
@functools.lru_cache(None)
def ecurie():
    """l'écurie du roi : quatre box, le fenil au-dessus, sa trappe et sa potence, un abreuvoir de pierre"""
    a, b, D = -112, 112, 60; L = [mur(a, b, -D, 0, 0, 46), pave(a-1.4, b+1.4, -D, 2.4, 0, 6, CREME, 'maconne', h=6, l=21, g=groupe(), dt=0)]+chaine(a, b, 0, 6, 46)+[pave(a-1, b+1, 0, 2, 41, 47, FONCE, g=groupe(), dt=1)]
    for x in (-78, -29, 29, 78): L += pose_tampon(stalle(), x, 0, 0, 2.4)
    L += vert(a, b, D, 46, 0, 1.)
    w = 24; L += murs(-w, w, 34, 40, 'plaines', 1, y=3, z=46, socle=0, poteaux=())+usage('roi')(pignon)(-w, w, 44, 80, 'plaines', 3, p=.95, stade=1)+FC.trappe(0, 50, 3)+[pave(-1.6, 1.6, 3, 21, 86, 90, FONCE, g=groupe(), dt=1)]
    def corde(im, ox, oy):
        d = im.load(); x = ox; y = oy+20-87
        for j in range(16): d[x-1, y+j] = d[x+1, y+j] = N; d[x, y+j] = FC.CORDE[2+(j % 3 == 0)]
        for j, l in enumerate(('.kkk.', 'kgfgk', 'k.k.k', '..kfk', 'kfkfk', '.kkk.')):
            for i, q in enumerate(l):
                if q != '.': d[x-2+i, y+16+j] = N if q == 'k' else FER['efg'.index(q)+2 if q != 'g' else 4]
    return rends(L, 320, 220, bas=40, peint=[corde])
@functools.lru_cache(None)
def abreuvoir():
    """l'auge de pierre et son eau"""
    C = CREME; i, ox, oy = rends([pave(-27, 27, -15, 0, 0, 12, C, 'maconne', h=12, l=19, g=groupe(), dt=0), pave(-29, 29, -17, 2, 12, 15, C, 'uni', g=(q := groupe()), dt=1), pave(-24, 24, -12, -3, 15, 15.2, FC.EAU, 'uni', g=groupe(), dt=0)], 100, 60); im = i.copy(); d = im.load(); E = FC.EAU
    for x0, y, l in ((-19, -8, 9), (-2, -10, 12), (6, -5, 11), (-13, -5, 6)):
        for x in range(l): d[ox+x0+x, oy-15+y+2] = E[4 if 1 < x < l-3 else 3]
    return im, ox, oy
# ─── le terrain d'exercice ───
def paille_(a, m, g=1):
    """de la paille serrée : des brins couchés, le jour à droite"""
    Y, X = grille(a); xs = np.nonzero(m.any(0))[0]; c, l = (xs[0]+xs[-1])/2, (xs[-1]-xs[0])/2; k = np.where(X-c > l*.35, 3, np.where(X-c < -l*.4, 1, 2)); v = PC.tire(np.floor((X+Y//3)/2), np.floor(Y/4), g); mets(a, m, PAILLE, k+(v > .82)-(v < .16))
@functools.lru_cache(None)
def mannequin(var=0):
    """l'homme de paille sur qui l'on frappe : un poteau, une traverse, un torse ficelé, un vieux bouclier à un bras, une épée de bois à l'autre"""
    a = vide(90, 90); cx, y0 = 45, 74; Y, X = grille(a); B = DH.BOIS
    mets(a, rect(a, cx-2, y0-20, cx+2, y0), B, np.where(X > cx, 4, np.where(X < cx-1, 1, 3))); mets(a, rect(a, cx-19, y0-37, cx+19, y0-34), B, np.where(Y == y0-37, 4, np.where(Y == y0-34, 1, 3)))
    t = (np.abs(X-cx) <= 9-np.maximum(0, (Y-(y0-34))/5)) & (Y >= y0-42) & (Y <= y0-15) & ~((np.abs(X-cx) > 7) & (Y < y0-40)); paille_(a, t, 2)
    for y in (y0-31, y0-20): z = t & (np.abs(Y-y) <= 1); a[z, :3] = rgb(DH.CORDE)[np.where((X+Y) % 3 == 0, 1, 3)][z]
    h = ell(a, cx, y0-49, 7, 7); mets(a, h, M.TOILE, np.where(X-Y+y0-49-cx > 4, 4, np.where(X-Y+y0-49-cx < -5, 2, 3))); z = h & (np.abs(Y-(y0-44)) < 1); a[z, :3] = rgb(DH.CORDE)[1]
    for x, y in ((-3, -51), (3, -51)): a[y0+y-1:y0+y+2, cx+x-1:cx+x+2, :3] = rgb(M.TOILE)[1]; a[y0+y, cx+x] = N; a[y0+y-1, cx+x-1] = N; a[y0+y+1, cx+x+1] = N; a[y0+y-1, cx+x+1] = N; a[y0+y+1, cx+x-1] = N      # deux croix cousues
    s = 1 if var == 0 else -1; X_ = cx-s*17; e = ell(a, X_, y0-32, 9, 9); mets(a, e, PAYS['plaines']['tissu'], np.where(X > X_+2, 3, np.where(X < X_-4, 1, 2))); r = e & (np.hypot(X-X_, Y-y0+32) > 6.6); a[r, :3] = rgb(FER)[np.where(X > X_, 3, 2)][r]; mets(a, ell(a, X_, y0-32, 2.2, 2.2), FER, np.where(X > X_, 4, 2))
    for u, v in ((-4, -3), (-3, -2), (-2, -1), (3, 3), (4, 4)): a[y0-32+v, X_+u, :3] = rgb(PAYS['plaines']['tissu'])[0]      # une entaille
    ex = cx+s*18; mets(a, rect(a, ex-1, y0-52, ex+1, y0-29), B, np.where(X == ex+1, 4, np.where(X == ex-1, 2, 3))); mets(a, rect(a, ex-4, y0-34, ex+4, y0-32), B, np.where(Y == y0-34, 4, 2))
    sol(a, ell(a, cx-7, y0-1, 17, 5)); return fini(a, cx, y0)
@functools.lru_cache(None)
def cible():
    """une cible de paille sur son chevalet"""
    L = [taille([(1, 0, .16, s*11+3.4), (-1, 0, -.16, -s*11+0), (0, 1, 0, -2), (0, -1, 0, 6), (0, 0, -1, 0), (0, 0, 1, 42)], CHENE, 'uni', groupe(), dt=1) if s > 0 else taille([(1, 0, -.16, s*11), (-1, 0, .16, -s*11+3.4), (0, 1, 0, -2), (0, -1, 0, 6), (0, 0, -1, 0), (0, 0, 1, 42)], CHENE, 'uni', groupe(), dt=1) for s in (-1, 1)]+[buche(0, 27, 16, -2, 5, PAILLE, g=groupe(), dt=0)]
    def peint(im, ox, oy):
        px = im.load(); R, B, J = gam('8c1c14 b83020 d85038'), gam('b8a888 e8dcc4 fffaf0'), gam('9c6c20 cc9634 ecc458'); y = oy+5-27
        for i in range(-16, 17):
            for j in range(-16, 17):
                q = math.hypot(i, j); l = 1+((i-j) > 7)-((i-j) < -9)
                if q < 14.6: px[ox+i, y+j] = N if 12.4 <= q < 13.2 else tuple((J if q >= 13.2 else R if q < 3.6 else B if q < 7 else R if q < 10 else B)[l][:3])+(255,)
    return rends(L, 80, 80, bas=20, peint=[peint])
@functools.lru_cache(None)
def ratelier():
    """le râtelier : trois lances, deux épées et deux hallebardes debout entre deux barres"""
    a = vide(120, 110); cx, y0 = 60, 88; Y, X = grille(a); B, F_ = DH.BOIS, FER
    def hampe(x, h): mets(a, rect(a, x-1, y0-h, x+1, y0-6), B, np.where(X == x+1, 4, np.where(X == x-1, 2, 3)))
    LANCE = ('...k...', '..kFk..', '..kFk..', '.kEFDk.', '.kEFDk.', 'kEEFDDk', 'kEEFDDk', '.kEFDk.', '..kDk..', '..kCk..', '.kkkkk.'); HALL = ('.....k......', '....kFk.....', '....kFk.....', '....kFk.....', 'kkk.kFk.kkkk', 'kEEkkFkkEFFk', 'kDEEEFDEEFDk', '.kDDDEDDEEDk', '..kkkDkkEEDk', '....kDkkkDCk', '....kCk.kkkk', '....kkk.....')
    T = dict(zip('CDEF', F_[1:]))
    for x, n in ((-32, 'l'), (-20, 'h'), (-4, 'l'), (18, 'h'), (32, 'l')): h = 50 if n == 'l' else 46; hampe(cx+x, h); lettres(a, cx+x+(1 if n == 'h' else 0), y0-h, LANCE if n == 'l' else HALL, T)
    import denrees as DE
    for y in (y0-34, y0-14): m = rect(a, cx-42, y, cx+42, y+3); mets(a, m, B, np.where(Y == y, 4, np.where(Y == y+3, 1, 2+(X % 13 == 5))))
    for s in (-1, 1): DH.piece(a, CO.poteau(42, 9), cx+s*42, y0, True)
    sol(a, rect(a, cx-52, y0-4, cx+36, y0+3)); return fini(a, cx, y0)
# ─── les sols ───
class Sol(PC.monts):
    """un sol dessiné aux couleurs des plaines, pièce par pièce (les outils des places : `place.monts`)"""
    def __init__(s, im, m, cx, cy, pays, cadre): super().__init__(im, m, cx, cy, 'plaines', cadre); s.P = PC.hx(PC.PAVES['plaines'])
    def bande(s, q, long_, l=44, g=8e5, T=None, base=4, larg=29):
        """un chemin de dalles claires (q : à combien de son axe ; long_ : le long), entre deux filets de brique ; l : sa demi-largeur"""
        m = s.m & ~getattr(s, 'pris', np.zeros(s.m.shape, bool)); z = m & (np.abs(q) < l); j = np.floor(long_/larg); i = np.floor((q+400+np.mod(j, 2)*22)/44); PC.taille(s.o, z, g+j*90+i, s.C if T is None else T, base, 1, 1)
        for a, b, T_, n in ((l, l+9, s.B, 14), (l+9, l+18, s.C, 27)): z = m & (np.abs(q) >= a) & (np.abs(q) < b); PC.taille(s.o, z, g+1e5+a*1000+(q > 0)*400+np.floor(long_/n), T_, 4 if n == 14 else 5, 1, 1)
        s.pris = getattr(s, 'pris', np.zeros(s.m.shape, bool)) | s.m & (np.abs(q) < l+18)
    def ourlet(s, l=15, filet=9, E=None):
        """le bord : de longues pierres claires, un filet de brique"""
        L = PC.long_(s.m, s.cadre); E = s.E if E is None else E; z = s.m & (E < l); PC.taille(s.o, z, 12e5+np.floor(L/30), s.C, 5, 1, 1); z = s.m & (E >= l) & (E < l+filet); PC.taille(s.o, z, 13e5+np.floor(L/14), s.B, 4, 1, 1)
    def rangs(s, h=15, l0=20):
        """le champ : de petits pavés en rangs, plus clairs par plages, là où l'on passe"""
        x0, y0, _, _ = s.cadre; j = np.floor((s.Y-y0)/h); l = l0+np.floor(PC.tire(j, 3)*4)*2; i = np.floor((s.X-x0+PC.tire(j)*l)/l); idn = j*900+i; x_, y_ = x0+(i+.5)*l-PC.tire(j)*l, y0+(j+.5)*h; g = np.sin(x_/71+np.sin(y_/47)*1.3)+np.sin(y_/53+x_/139)+PC.tire(idn, 6)*.9-.45; PC.taille(s.o, s.m, idn, s.P, np.where(g > .8, 4, np.where(g < -.95, 2, 3)), 1)
    def renard(s, cx, cy, R=150, r=92):
        """la mosaïque : la tête du renard du roi, en éclats de pierre d'or et de lait, dans un disque de brique cerclé de pierre"""
        dx, dy = s.X-cx, (s.Y-cy)/PC.APLATI; q = np.hypot(dx, dy); an = np.arctan2(dy, dx)/(2*math.pi)+.5; m = s.m; d = m & (q < R)
        ib = np.floor(q/9); nb = np.maximum(8, np.round(2*math.pi*(ib+.5)*9/15)); PC.taille(s.o, d, 21e5+ib*1000+np.floor(np.mod(an*nb+np.mod(ib, 2)*.5, nb)), s.B, 3, 1, 1)
        for a, b, l, T, k in ((R-9, R, 13, s.B, 5), (R-28, R-9, 27, s.C, 5), (R-34, R-28, 9, s.B, 1)): z = m & (q >= a) & (q < b); n = round(2*math.pi*(a+b)/2/l); PC.taille(s.o, z, 22e5+a*1000+np.floor(an*n), T, k, 1, 1)
        u, v = np.abs(dx)/r, (dy+4)/r
        def poly(P):
            o = np.zeros(u.shape, bool)
            for (xa, ya), (xb, yb) in zip(P, P[1:]+P[:1]): o ^= ((ya > v) != (yb > v)) & (u < (xb-xa)*(v-ya)/((yb-ya) or 1e-9)+xa)
            return o & d
        tete = poly([(-.1, -.42), (.30, -.50), (.74, -1.06), (.90, -.30), (1.0, .16), (.52, .56), (.20, .94), (-.1, 1.02)]); oreille = poly([(.44, -.50), (.70, -.84), (.77, -.36)]); joue = poly([(1.0, .16), (.62, .20), (.30, .40), (.14, .74), (-.1, .80), (-.1, 1.02), (.20, .94), (.52, .56)]); oeil = poly([(.26, .06), (.36, -.06), (.56, -.10), (.52, .06), (.40, .14)]); nez = (np.hypot(u, (v-.93)*1.1) < .115) & d
        O = PC.hx('6e4416 96601c b87a24 d29a36 e8b850 f6d478'); Li = PC.hx('8c7a58 b8a67c d2c294 e6d8b0 f2e8c8 fbf4de'); t = lambda z, T, base, g, l=11, h=9: PC.taille(s.o, z, g+np.floor((dy+400)/h)*300+np.floor((dx+400+np.mod(np.floor((dy+400)/h), 2)*l/2)/l), T, base, 1, 1)
        b = PL_elargi(tete, 4) & ~tete & d; s.o[b] = s.B[0]; t(tete & (dx < 0), O, 2, 23e5); t(tete & (dx >= 0), O, 3, 23e5); z = tete & (u < .16) & (v < .72); t(z, O, 4, 24e5); t(joue, Li, 4, 25e5); s.o[oreille] = s.B[1]
        for z in (oeil, nez): s.o[z] = (24, 16, 14)
        e = d & (np.hypot(np.where(dx > 0, dx/r-.45, dx/r+.38), v+.035) < .04); s.o[e] = (250, 244, 224); f = tete & ~joue & (np.roll(joue, 1, 0) | np.roll(joue, -1, 0) | np.roll(joue, 1, 1) | np.roll(joue, -1, 1)); s.o[f] = O[0]
def PL_elargi(m, n):
    for _ in range(n): p = np.pad(m, 1); m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m
def sol_roi(im, m, cx, cy, pays, cadre):
    """la cour du roi : l'allée fait le tour du trésor, d'un perron du château à l'autre ; celle du trésor la croise sur le renard et descend au terrain d'exercice"""
    s = Sol(im, m, cx, cy, pays, cadre); s.rangs(); s.ourlet(); m0 = s.m; s.m = m0 & (s.Y > cy-330); s.bande(s.X-cx, s.Y-cadre[1], 40); s.m = m0; u, v = np.minimum(s.X-cx+760, cx+672-s.X), cy-s.Y; s.bande(np.minimum(u, v), np.where(u < v, s.Y-cadre[1], s.X-cadre[0]), 40, 9.5e5); s.renard(cx, cy); return s.fin()
def sol_entree(im, m, cx, cy, pays, cadre):
    """le pavé de la cour vient jusqu'à la porte, derrière la tour : le même, sans bord du côté de la cour"""
    s = Sol(im, m, cx, cy, pays, cadre); s.rangs(); x0, y0, x1, y1 = cadre; s.cadre = x0, y0, x1+900, y1+900; s.ourlet(E=np.minimum(np.minimum(s.X-x0, s.Y-y0), (s.X-x0+s.Y-y0-26)*.707)); return s.fin()
def sol_pas(im, m, cx, cy, pays, cadre):
    """ce qu'on voit de la cour sous l'arche de la porte"""
    s = Sol(im, m, cx, cy, pays, cadre); s.rangs(); return s.fin()
def sol_honneur(im, m, cx, cy, pays, cadre):
    """la cour d'honneur : de larges dalles, l'allée du perron, celle qui passe devant les ailes d'un jardin à l'autre"""
    s = Sol(im, m, cx, cy, pays, cadre); s.dalles(); s.bande(s.X-cx, s.Y-cadre[1], 40); s.bande(s.Y-cy, s.X-cadre[0], 18, 9.5e5)
    if cadre[2]-cadre[0] > 1200: s.ourlet(E=np.minimum(s.X-cadre[0], cadre[2]-s.X))
    return s.fin()
def sol_allee(im, m, cx, cy, pays, cadre, bouts=2):
    """une allée seule : ses dalles claires et ses deux filets, d'un bord à l'autre"""
    s = Sol(im, m, cx, cy, pays, cadre); x0, y0, x1, y1 = cadre; debout = y1-y0 > x1-x0; s.bande(s.X-cx if debout else s.Y-cy, s.Y-y0 if debout else s.X-x0, round((x1-x0 if debout else y1-y0)/2)-18, 8.7e5)
    for e in (x1-9-s.X, s.X-x0-9)[:0 if debout else bouts]:      # ses bouts libres se ferment comme une place
        z = m & (e < 18); f = z & (e >= 9); PC.taille(s.o, z & ~f, 14e5+np.floor((s.Y-y0)/27), s.C, 5, 1, 1); PC.taille(s.o, f, 15e5+np.floor((s.Y-y0)/14), s.B, 4, 1, 1)
    return s.fin()
def sol_terrasse(im, m, cx, cy, pays, cadre):
    """la terrasse de la taverne : ouverte sur l'avenue à l'ouest, fermée à l'est"""
    return sol_allee(im, m, cx, cy, pays, cadre, 1)
def sol_jardin(im, m, cx, cy, pays, cadre):
    """un jardin : la pelouse, des allées de gravier clair bordées de brique, un rond au milieu"""
    import sols as SO
    from pave import ecart
    s = Sol(im, m, cx, cy, pays, cadre); X, Y, o = s.X, s.Y, s.o; h = np.array(SO.matiere('herbe'))[..., :3].astype(float); o[m] = h[Y.astype(int) % 256, X.astype(int) % 256][m]*1.04; q = np.hypot(X-cx, (Y-cy)/PC.APLATI)
    a = m & ((s.E < 34) | (np.abs(X-cx) < 17) | (np.abs(Y-cy) < 15) | (q < 58)); e = ecart(a, 12); G = PC.hx('7a6a4c a08e68 c2b083 d8c89c ece0ba'); v = PC.tire(np.floor((X+np.floor(Y/3)*2)/4), np.floor(Y/3)); n = np.array(SO.cel(43, 26, .5)); n = n[Y.astype(int) % n.shape[0], X.astype(int) % n.shape[1]]
    o[a] = G[np.clip(2+(n > .55)+(v > .93)-(v < .07), 0, 4)][a]; b = a & (e < 7); L = np.where(np.minimum(X % 26, 1) >= 0, np.floor((X+Y)/13), 0); PC.taille(o, b, 31e5+L, s.B, 4, 1, 1); z = a & (e >= 7) & (e < 9); o[z] *= .84; return s.fin()
def sol_sable(im, m, cx, cy, pays, cadre):
    """le terrain d'exercice : du sable ratissé puis piétiné, une bordure de rondins, le cercle où l'on se bat"""
    import sols as SO
    s = Sol(im, m, cx, cy, pays, cadre); X, Y, o, E = s.X, s.Y, s.o, s.E; T = PC.hx('6e4a2a 8e6438 ac8048 c29a5e d4b078'); n = np.array(SO.cel(43, 26, .5)); n = n[Y.astype(int) % n.shape[0], X.astype(int) % n.shape[1]]; v = PC.tire(np.floor((X+np.floor(Y/3)*3)/5), np.floor(Y/3)); w = PC.tire(np.floor(X/2), np.floor(Y/2))
    k = 2+(n > .3)-(n < -.7)+((v > .965) & (w > .4))-(v < .03); q = np.hypot((X-cx), (Y-cy)/PC.APLATI); r = np.abs(q-62)+np.sin(np.arctan2(Y-cy, X-cx)*7)*1.2; k = np.where((r < 3.4) & (v > .12), 1, k); k = np.where((q < 50) & (n > -.2), np.maximum(k, 3), k); o[m] = T[np.clip(k, 0, 4)][m]
    B = PC.hx('2a170c 5a3820 7e5430 a4733f c4935a'); L = PC.long_(m, cadre); z = m & (E < 9); t = np.where(E < 3, 4, np.where(E < 6, 3, 2)); o[z] = B[t][z]; j = z & (np.floor(L) % 46 < 1.5); o[j] = B[0]; z = m & (E >= 8) & (E < 10); o[z] = B[0]; z = m & (E >= 10) & (E < 14); o[z] *= .8; return s.fin()
# ─── le jardin ───
def feuilles(X, Y, g=1):
    """des feuilles par petits paquets : un arc clair et son creux dessous, posés en quinconce, un sur trois manque"""
    j = np.floor(Y/5).astype(int); u = (X+(j % 2)*4).astype(int); i = u//8; x, y = u % 8, (Y % 5).astype(int); v = PC.tire(i, j, g); d = np.where((y == 1) & (x >= 2) & (x <= 5) | (y == 2) & ((x == 1) | (x == 6)), 1, 0); return np.where(v < .3, 0, np.where(d > 0, 1, np.where((y == 4) & (x >= 2) & (x <= 4) & (v > .55), -1, 0)))
def feuillage(a, m, g=1, T=BUIS, plat=None):
    """du buis taillé : le dessus au jour, la face à l'ombre, de petites feuilles serrées"""
    Y, X = grille(a); k = np.where(plat, 3, 1) if plat is not None else np.full(m.shape, 2); mets(a, m, T, k+feuilles(X, Y, g)*np.where(k == 1, .6, 1).round().astype(int))
@functools.lru_cache(None)
def haie(w, h, ouvert=0):
    """un parterre : une petite haie carrée, des fleurs d'or et de lait en rangs, un cône de buis au milieu ; h : sa profondeur au sol"""
    e, z = 9, 9; a = vide(w+40, h+90); cx, y0 = w//2+20, h+70; Y, X = grille(a); x0, x1 = cx-w//2, cx+w//2; t = np.array(__import__('sols').matiere('bois'))[..., :3].astype(int)
    m = rect(a, x0+2, y0-h-z+4, x1-2, y0-4); a[m, :3] = (t[(Y+20) % 256, (X+40) % 256]*.85).astype(int)[m]; a[m, 3] = 255
    f = rect(a, x0, y0-h-z, x1, y0-h+e//2); feuillage(a, f, 1, plat=Y < y0-h-z+e)
    m = (rect(a, x0, y0-h-z+e, x0+e, y0-z) | rect(a, x1-e, y0-h-z+e, x1, y0-z)); feuillage(a, m, 2, plat=np.ones(m.shape, bool)); h_ = rect(a, x0+1, y0-h-z+3, x0+e-1, y0-z) | rect(a, x1-e+1, y0-h-z+3, x1-1, y0-z); a[h_, :3] = rgb(BUIS)[np.clip(3+feuilles(X, Y, 1), 0, 4)][h_]
    r = random.Random(w*3+h); C = [c[:3] for c in gam('f8d858 fcfcf4')]; n = max(1, (h-e*2-4)//12); L = []
    for j in range(n):
        y = y0-h-z+e+15+j*12
        for i in range((w-2*e-6)//10):
            x = x0+e+8+i*10+(j % 2)*5
            if x < x1-e-4 and not (abs(x-cx) < 15 and abs(y-(y0-h/2+2)) < 18) and y < y0-z-1: L.append((y, x, (j//2) % 2))
    for y, x, q in L:
        for u, v_, k in ((-1, 3, 1), (0, 3, 2), (1, 3, 3), (0, 2, 2), (-2, 2, 2), (2, 2, 3), (0, 4, 0), (-1, 4, 0), (1, 4, 0)): a[y+v_, x+u, :3] = rgb(BUIS)[k]
        c = np.array(C[q])      # la fleur : cinq pétales, un cœur, l'ombre dessous
        for u, v_, k in ((-1, -2, 1), (0, -2, 1), (1, -2, 1), (-2, -1, 1), (-1, -1, 1), (1, -1, 1), (2, -1, 1), (-2, 0, .86), (-1, 0, 1), (0, 0, 1), (1, 0, .86), (2, 0, .7), (-1, 1, .7), (0, 1, .7), (1, 1, .6)): a[y+v_, x+u, :3] = (c*k).astype(int)
        a[y-1, x, :3] = (232, 160, 40) if q else (150, 88, 20)
    if w >= 60:      # le cône
        b = y0-round(h/2)+6; H = 34; q = (np.abs(X-cx) <= 1+(Y-(b-H))*.3) & (Y >= b-H) & (Y <= b); mets(a, q, BUIS, np.where(X-cx > 3, 3, np.where(X-cx < -3, 1, 2))+feuilles(X, Y, 7)); o = rect(a, cx-14, b-3, cx-4, b+2) & ~autour(q); a[o, :3] = (a[o, :3]*.7).astype(int)
    f = rect(a, x0, y0-z-e, x1, y0); feuillage(a, f, 4, plat=Y <= y0-z); a[f & (Y == y0-z+1), :3] = rgb(BUIS)[0]
    sol(a, rect(a, x0-7, y0-h, x1-9, y0+3)); return fini(a, cx, y0)
@functools.lru_cache(None)
def renard_buis():
    """le renard du roi, taillé dans un buis, dans son bac de pierre"""
    import fontaines as FT
    a = vide(90, 110); cx, y0 = 45, 92; i, ox, oy = rends([pave(-18, 18, -20, 0, 0, 5, CREME, 'maconne', h=5, l=15, g=groupe(), dt=0), pave(-14, 14, -17, -3, 5, 20, SOMBRE, 'maconne', h=5, l=12, g=groupe(), dt=1), pave(-16, 16, -19, -1, 20, 25, CREME, 'maconne', h=5, l=18, g=groupe(), dt=1)], 90, 100, bas=20); colle(a, i, cx-ox, y0-oy)
    v_, FT.BRONZE = FT.BRONZE, '0c2c14 1c5a26 2f7f36 4ea84a 8ad868'
    try: b = vide(90, 110); FT.bete(b, cx, y0-31, 'plaines', 28)
    finally: FT.BRONZE = v_
    m = b[..., 3] > 0; a[m] = b[m]; sol(a, rect(a, cx-26, y0-15, cx+12, y0+3)); return fini(a, cx, y0)
@functools.lru_cache(None)
def banc():
    """un banc de pierre : une dalle sur deux pieds"""
    return rends([pave(s*15-4, s*15+4, -10, -1, 0, 9, CREME, 'uni', g=groupe(), dt=0) for s in (-1, 1)]+[pave(-24, 24, -12, 1, 9, 13, CREME, 'maconne', h=13, l=24, g=groupe(), dt=1)], 80, 50)
@functools.lru_cache(None)
def carre(g, w=76, h=54):
    """un carré de potager, bordé de planches basses"""
    import bourg as BG
    i = BG.potager(g, w, h); a = vide(i.width+40, i.height+40); cx, y0 = a.shape[1]//2, i.height+26; Y, X = grille(a); x0, x1, y1 = cx-i.width//2, cx+i.width//2, y0-i.height-4; B = DH.BOIS
    m = rect(a, x0-3, y1-3, x1+3, y0); mets(a, m, B, np.where(Y < y1-1, 3, np.where(Y == y1-1, 1, 2))); colle(a, i, x0, y1); k = np.where(Y == y0-5, 4, np.where(Y == y0, 1, 2+((X*3+Y) % 19 == 0))); mets(a, rect(a, x0-3, y0-5, x1+3, y0), B, k)
    for s in (x0-3, x1+3): mets(a, rect(a, s-2, y1-5, s+2, y1+2), B, np.where(X > s, 4, 2)); mets(a, rect(a, s-2, y0-9, s+2, y0+1), B, np.where(Y == y0-9, 4, np.where(X > s, 3, 2)))
    for s in (x0-2, x1-1): z = rect(a, s, y1+3, s+3, y0-10); mets(a, z, B, np.where(X == s, 1, np.where(X == s+3, 4, 3)))
    sol(a, rect(a, x0-10, y1+4, x1-10, y0+3)); return fini(a, cx, y0)
@functools.lru_cache(None)
def fruitier():
    import monde as MO, arbres as A
    return MO.arbre_('6C'), A.CX, A.SOL
def chene_(c):
    import monde as MO, arbres as A
    return MO.arbre_(c), A.CX, A.SOL
def buisson():
    import decor as DC; return DC.buisson(1, 'hors')
def tonneau():
    import reserve as RS; i = RS.prends('le tonneau'); return i, i.width//2, i.height-2
@functools.lru_cache(None)
def epouvantail():
    import moisson as MS; im = Image.new('RGBA', (120, 120)); MS.epouvantail(im, 60, 96); return im, 60, 96      # celui des champs
def fond(): im, ox, oy = CH.chateau('fond'); return im, ox, oy-90      # son pied : le bas du perron, pour que l'on marche devant
def ailes(): return CH.chateau('ailes')
PIECES = dict(caserne=caserne, ecurie=ecurie, abreuvoir=abreuvoir, mannequin=mannequin, mannequin2=lambda: mannequin(1), cible=cible, ratelier=ratelier, haie=lambda: haie(84, 44), haie2=lambda: haie(82, 176), haie3=lambda: haie(82, 118), taverne=lambda: __import__('maisons_du_roi').prete('taverne-chene'), tresor=lambda: __import__('maisons_du_roi').prete('tresor'), cachot=lambda: __import__('maisons_du_roi').prete('cachot'), dortoir=lambda: __import__('maisons_du_roi').prete('dortoir'), renard=renard_buis, banc=banc, chateau=fond, ailes=ailes, fruitier=fruitier, chene=lambda: chene_('1a'), chene2=lambda: chene_('1d'), chene3=lambda: chene_('1e'), buisson=buisson, tonneau=tonneau, puits=lambda: DH.puits(2, 'plaines'), epouvantail=epouvantail, **{f'carre{g}': functools.partial(carre, g) for g in (1, 2, 3, 4)})
if __name__ == '__main__':
    I = [(PIECES[n]()[0], n) for n in (sys.argv[2:] or [n for n in PIECES if n not in ('chateau', 'ailes')])]; I = [i.crop(i.getbbox()) for i, _ in I]; o = Image.new('RGBA', (sum(i.width+14 for i in I)+14, max(i.height for i in I)+24), (70, 130, 52, 255)); x = 14
    for i in I: o.alpha_composite(i, (x, o.height-12-i.height)); x += i.width+14
    o.convert('RGB').save(sys.argv[1]); print(o.size)
