"""Le dortoir des gardes, ses trois paliers (10, 20, 30 lits : un étage de dix de plus à chaque fois) ; le palier 3, refait après la revue 20 (R, 29/12) : la même masse, avec ce qui existe déjà. En bas la taverne des gardes : de grandes fenêtres éclairées (« remplace tes alcôves »), la porte de la muraille, la pancarte à la chope ; au-dessus trente lits, une fenêtre chacun ; au milieu la tour de guet, sa couronne de merlons, sa chambre de veille, le toit vert et le petit drapeau. Dans la cour, une table de chaque côté et la place d'en faire le tour (« pas assez de place pour que les gardes puissent venir s'installer et passer »).
Repère : (0, 0) = le milieu de l'entrée de la cour. python3 dortoir.py 3 [png]"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tresor import *
import dortoir as DO, meubles as ME, cachot3 as C3
from cachot import poutre_xz
def vitrail(W, H, ay, arc, Y, X):
    """une grande fenêtre allumée : le cœur crème, le bord orange, des petits bois"""
    G = rgb(gam('b8520c e88a1c ffc04c ffe690 fffad8')); c = W/2-.5; F_ = rgb(FONCE); n = max(2, round((W-14)/12)); pas = (W-14)/n; u = X-7; v = H-1-Y-5; i, j = np.floor(u/pas), np.floor(v/12)
    t = 4-np.hypot((i-(n-1)/2)*.95, (j-1)*1.05); t = np.clip(np.round(t), 2, 4).astype(int); x, y = u-i*pas, v-j*12; t = np.where((x < 3) | (y < 3), t-1, t); a = G[np.clip(t, 1, 4)].astype(float); a[(x > pas-4) & (y > 8) & (t < 4)] = G[4]      # chaque carreau a son ton, plus clair au milieu de la fenêtre, un bord orange, un reflet
    k = np.abs(u-np.round(u/pas)*pas); a[((k < 1.1) | (y < 1.6))] = F_[1]; m = np.abs(X-c) < 2.1; a[m] = F_[3]; a[(X-c > 1) & m] = F_[4]; a[(np.abs(X-c) >= 2.1) & (np.abs(X-c) < 3.1)] = 0; a[v < 0] = F_[3]; a[v == -1] = F_[4]; a[v == 0] = 0; return a
RP.FONDS['vitrail'] = vitrail
def grande_fenetre(): return img(RP.arche(48, 46, 'vitrail', None, ep=8))
def cordon(x0, x1, y, z, dore=True):
    """un cordon de pierre claire entre deux liserés d'or, comme sur les tours rondes"""
    return [pave(x0-1.5, x1+1.5, y-1, y+1.6, z, z+7, C_, 'maconne', h=7, g=groupe(), dt=1)]+[pave(x0-1.5, x1+1.5, y-1, y+2.2, u, u+2, OR, 'uni', g=groupe(), dt=1) for u in (z-2, z+7) if dore]
def guet(yb, zc, r=34):
    """la tour de guet : l'escalier est dedans"""
    y0, y1 = yb-50, yb+22; e = 6; L = bloc(-r, r, y0, y1, zc, pied=20, merlons=())+[q for z in (136, 240) for q in cordon(-r, r, y1, z)]
    L += [pave(-r-e, r+e, y0-e, y1+e, zc-9, zc, C_, 'maconne', h=9, g=groupe(), dt=1)]+RP.crenele(-r-e, r+e, y1+e, zc, C_)
    b = 25; yc = y1-7; L += DO.etage(-b, b, yc, 40, zc, 40, [(8, '.'), (17, 'f'), (17, 'f'), (8, '.')]); F_, ar = fleche(-b, b, yc-40, yc, zc+40, 2.5, 8); L += F_[:-1]+pose_tampon(RP.arche(38, 52, herse='haute', ep=8), 0, 2, y1, 5)
    zd = zc+40+2.5*(b+8); ym = yc-20
    def peint(im, ox, oy):
        ar(im, ox, oy); drapeau(im, ox, oy, -1, ym, zd); pose(im, FO.etendard('plaines', 72), ox, oy+y1-151); CM.accroche(im, round(ox), round(oy+y1-74), 'chope'); [pose(im, C3.lanterne(), ox+s*25, oy+y1-80) for s in (-1, 1)]
        for z in (255,): [pose(im, RP.fente(), ox+u, oy+y1-z) for u in (-14, 14)]
    return L, peint
def fenetre_planches(w, h):
    """la grande fenêtre de la taverne, au palier de bois : le même vitrail dans le cadre de poutres de `baie`"""
    c = 6; a = baie(w, h, 'porte', c).astype(int); Y, X = np.mgrid[:h, :w]; q = vitrail(w+8, h, 0, None, Y, X+4); a[c:c+h, c:c+w, :3] = q; return np.clip(a, 0, 255).astype(np.uint8)
def etage_planches(x0, x1, y, D, z, h, cases, haut=0):
    """un étage du palier de bois : des planches debout, un poteau à chaque bout, une fenêtre par lit"""
    k = (x1-x0)/sum(w for w, _ in cases); L = pans(x0, x1, y-D, y, z, z+h); x = x0
    for w, q in cases:
        if q == 'f': L += pose_tampon(fenetre_bois(), x+w*k/2, z+(h-23)/2+haut, y+1, 2)
        x += w*k
    return L
def guet2(yb, zc, r):
    """la tour de guet du palier 2 : la même brique, sans or ni herse ; en haut une chambre de bois plus large que la tour"""
    y0, y1 = yb-50, yb+22; b = r+5; yc = y1+4; L = bloc(-r, r, y0, y1, zc, pied=20, merlons=())+cordon(-r, r, y1, 136, False)+[pave(-b-1, b+1, y0-3, yc+2, zc, zc+5, FONCE, 'bois', g=groupe(), dt=1)]+DO.etage(-b, b, yc, 58, zc+5, 46, [(11, '\\'), (19, 'f'), (18, 'x'), (19, 'f'), (11, '/')], haut=-5)
    F_, ar = fleche(-b, b, yc-58, yc, zc+51, 2., 7); L += F_+pose_tampon(RP.arche(38, 52, herse=None, ep=8), 0, 2, y1, 5)
    def peint(im, ox, oy): ar(im, ox, oy); pose(im, FO.etendard('plaines', 60), ox, oy+y1-151); CM.accroche(im, round(ox), round(oy+y1-74), 'chope'); [pose(im, C3.lanterne(), ox+s*25, oy+y1-80) for s in (-1, 1)]
    return L, peint
def guet1(yb, zc, r):
    """la tour de guet du palier de bois : celle du trésor et du cachot, ses pieux, son toit"""
    y0, y1 = yb-44, yb+22; L = pans(-r, r, y0, y1, 0, zc)+pose_tampon(baie(38, 50), 0, 2, y1+2, 4)+[pave(-r-8, r+8, y0-6, y1+11, zc, zc+6, CHENE, 'bois', long=60, g=groupe(), dt=1)]+palis(-r-7, r+7, y1+7, zc+6, zc+27, 5, liens=(.5,))+palis(-r-7, r+7, y0-4, zc+6, zc+27, 5, liens=())+[tronc(q, y1+7-k*9.5, zc+6, zc+27+(k % 2)*2, 5, dt=k % 2) for q in (-r-6, r+6) for k in range(1, 8)]
    b, y2 = r-6, y1-9; L += pans(-b, b, y2-50, y2, zc+6, zc+62); F_, ar = fleche(-b, b, y2-50, y2, zc+62, 2.2, 9); L += F_+[t for q in (-13, 13) for t in pose_tampon(fenetre_bois(), q, zc+33, y2, 2.4)]
    def peint(im, ox, oy): ar(im, ox, oy); pose(im, FO.etendard('plaines', 52), ox, oy+y1-113); CM.accroche(im, round(ox), round(oy+y1-68), 'chope'); [pose(im, C3.lanterne(), ox+s*25, oy+y1-74) for s in (-1, 1)]
    return L, peint
def dortoir3(): return dortoir_(3)
def dortoir_(pal):
    """pal : le palier, et le nombre d'étages de lits"""
    bois_ = pal == 1; corps = (lambda a, b, y0, y1, h: pans(a, b, y0, y1, 0, h)) if bois_ else (lambda a, b, y0, y1, h: bloc(a, b, y0, y1, h, pied=10, merlons=(), dep=0)); etage_ = (lambda x0, x1, y, D, z, h, cases, haut=0: etage_planches(x0, x1, y, D, z, h, cases, haut)) if bois_ else DO.etage; vue = (lambda w, h, ep: fenetre_planches(w, h-4)) if bois_ else (lambda w, h, ep: RP.arche(w, h, 'vitrail', None, ep=ep))
    n, hb, he, X1, X2, yb, D = pal, 82, 42, 112, 206, -100, 66; xw = (X1+X2)/2; zt = hb+n*he; r = 34
    L = [pave(-X1, X1, yb, 6, 0, 2, CHENE, 'bois', lame=9, long=58, g=groupe(), dt=0) if bois_ else pave(-X1, X1, yb, 6, 0, 2, C_, 'maconne', h=99, g=groupe(), dt=0)]+corps(-X1, X1, yb-D, yb, hb)
    for s in (-1, 1):      # le corps du fond : une grande fenêtre en bas, trois étages de trois lits derrière leur galerie
        a, b = sorted((s*(r+1), s*X1)); L += pose_tampon(vue(44, 42, 7), (a+b)/2, 16, yb, 3)
        for i in range(n): z = hb+i*he; L += etage_(a, b, yb, D, z, he, [(5, '.'), (20, 'f'), (20, 'f'), (20, 'f'), (8, '.')][::s], haut=-4)+DO.balcon(a, b, yb+2, z+2, 11)+[pave(u-2.4, u+2.4, yb+9, yb+13, z+2, z+he, FONCE, 'bois', axe='z', g=groupe(), dt=1) for u in (s*61.4, s*82.6)]
    L += vert(-X1-2, X1+2, D+16, zt, yb+11, .95)
    for s in (-1, 1):      # les deux ailes, leur pignon vers nous
        a, b = sorted((s*X1, s*X2)); De = -(yb-D); L += corps(a, b, yb-D, 0, hb)+[q for u in (a+6.5, b-6.5) if not bois_ for q in RP.contrefort(u, 0, hb-8, S_, C_, l=13, e=5)]+pose_tampon(vue(48, 46, 8), s*xw, 14, 0, 3); z = hb
        for i in range(n): e = 4*(i+1); L += DO.saillie(a+4, b-4, e-4, 4, z)+[pave(a-2, b+2, yb-D, e+1, z, z+4, FONCE, 'bois', long=60, g=groupe(), dt=1)]+etage_(a-1, b+1, e, De, z+4, he-4, [(13, '\\'), (26, 'f'), (18, 'x'), (26, 'f'), (13, '/')]); z += he
        e = 4*n; w = (X2-X1)/2+2; p = 1.45; g = groupe(); L += [taille([(p, 0, 1, z+p*(s*xw+w)), (-p, 0, 1, z+p*(w-s*xw)), (0, 1, 0, e), (0, -1, 0, -e+4), (0, 0, -1, -z)], *((CHENE, 'bois', groupe()) if bois_ else (CREPI, 'uni', groupe())), dt=1, **(dict(axe=(0, 0, 1), lame=7) if bois_ else {})), pave(a-3, b+3, e, e+3, z-3, z+3, FONCE, 'bois', g=g, dt=1), pave(s*xw-21, s*xw+21, e, e+2.4, z+34, z+39, FONCE, 'bois', g=g, dt=1)]+[poutre_xz(s*xw+q*3, z+4, s*xw+q*26, z+27, 5, e-1, e+2, FONCE) for q in (-1, 1)]+[pave(s*xw-2.6, s*xw+2.6, e, e+2.6, z+3, z+p*w-8, FONCE, 'bois', axe='z', g=g, dt=1)]
        L += usage('roi')(pignon)(a-3, b+3, De+e, z, 'plaines', e, p=p, e=8, dx=8, mur=False, stade=pal)
    zr = zt+1.45*49; [L.extend(cheminee(s*xw, yb-10, zt+20, zr+34, 'plaines', max(2, pal), w=18)) for s in (-1, 1)]
    T, p1 = guet(yb, zt+92, r) if pal == 3 else guet2(yb, zt+76, r) if pal == 2 else guet1(yb, zt+62, r); L += T
    for s in (-1, 1): x = s*68; L += ME.banc(x-22, x+22, -72)+ME.table(x-24, x+24, -42, 15, 12)+ME.banc(x-22, x+22, -22)
    def peint(im, ox, oy): [ME.colle_(im, round(ox+s*68+x), round(oy-42-12-v), ME.CHOPE) for s in (-1, 1) for x, v in ((-14, 5), (1, 9), (14, 4))]
    im, ox, oy = RP.rends(L, 2*(X2+60), 780, bas=60, peint=[p1, peint]); return ombre_propre(im), ox, oy
