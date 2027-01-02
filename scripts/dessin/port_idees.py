"""Le port, des idées qui ne ressemblent à rien d'autre (R, 2/1/2027 : « pas une simple place pour le trésor », « tous les navires se suivent juste », « que le port soit vraiment unique »). Esquisses à taille réelle, sur les carreaux du fond de `port_directions.py`.
rond : le port rond, un anneau de pierre autour d'un bassin, le palais au milieu, le trésor-phare au bout du tour ; recif : la ville des écueils, des îlots reliés par des ponts, le trésor dans trois tours sur leurs rochers.
python3 port_idees.py rond|recif <dossier des carreaux> <png> ; python3 port_idees.py phare|tours <png> : le trésor seul"""
import sys; sys.dont_write_bytecode = True
import os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import port_directions as PD, galion as G, rempart as RP, fort, place as PC, ecueils as EC, flotte as F, village as VI
from galion import TR, CHP, CM, C_, S_, tour, pave, groupe, image_, croisee, coquille_eclairee, herbe_, Toile, autour
RE = PD.RE
class Port(PD.Port):
    def quai_m(s, m, h=26):
        """un quai de pierre de n'importe quelle forme (m : où l'on marche) : le sol en écailles et sa bordure, son mur dans l'eau, l'ombre, l'écume ; ceux de `quai`"""
        a = np.array(s.im); mur = np.zeros_like(m)
        for k in range(1, h): mur[k:] |= m[:-k]
        mur &= ~m; om = np.zeros_like(m); om[h+12:, :-14] = m[:-h-12, 14:]; om &= ~m & ~mur; a[om, :3] = (a[om, :3]*.62).astype(np.uint8)
        b = a[..., :3].copy(); q = PC.ecailles(b, m, -4000, -4000, 'port', (0, 0, m.shape[1], m.shape[0])); b = np.asarray(b if q is None else q)[..., :3]; a[m, :3] = b[m]
        from PIL import ImageFilter; d = np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 0; e = m.copy()
        Y, X = np.mgrid[:a.shape[0], :a.shape[1]]
        for k in range(18): e = e & np.roll(e, 1, 0) & np.roll(e, -1, 0) & np.roll(e, 1, 1) & np.roll(e, -1, 1)
        bord = m & ~e; pier = RP.claire('port', X.astype(float), Y.astype(float), 18, 34); a[bord, :3] = np.clip(pier[bord]*1.04, 0, 255).astype(np.uint8); i = autour(e) & m; a[i, :3] = (66, 54, 96)
        haut = np.maximum.accumulate(np.where(m, Y, 0), 0); z = h-(Y-haut); pier = RP.claire('port', X.astype(float), z.astype(float), 9, 27)*.86; a[mur, :3] = np.clip(pier[mur], 0, 255).astype(np.uint8)
        n = autour(m | mur) | (mur & ~np.roll(mur, 1, 0) & np.roll(m, 1, 0)); a[n] = (0, 0, 0, 255); f = np.roll(n & np.roll(mur, 1, 0), 1, 0) & ~mur & ~m & ~n; a[f, :3] = (150, 214, 224); s.im = Image.fromarray(a)
    def ecueil(s, x, y, sorte='grand', g=0): q, cx, cy = EC.ecueil(sorte, g); s.met((q, cx, cy), x, y)
    def nav(s, nom, x, y, st=3): q = getattr(F, nom)(st); s.met((q[0], q[1], q[2]), x, y)
    def corde(s, x0, y0, x1, y1, creux=30):
        w, h = x1-x0+8, abs(y1-y0)+creux+90; t = Image.new('RGBA', (w, h)); b = min(y0, y1); G.pont_corde(t, 4, y0-b+40, w-4, y1-b+40, creux); s.L.append((max(y0, y1)+creux, t, x0-4, b-40))
def ell(X, Y, cx, cy, rx, ry): return ((X-cx)/rx)**2+((Y-cy)/ry)**2
# ------------------------------------------------------------------ les trésors
def phare(W=940, HT=1080):
    """le trésor-phare : un phare géant dont la lampe ne brûle que si la poule est là ; sa cour est sur la grande couronne, à mi-hauteur ; au pied, l'armurerie à gauche, les coffres à droite"""
    k = .62; y = -130; V = F.VIOLET; PI_ = C_; c = lambda: dict(k_=k, g=groupe(), dt=1)
    fut = lambda z: 104-30*(z-20)/620; yh = y-58
    T_ = lambda yy, z0, z1, r0, r1, m, t='briques', h=9: tour(0, yy, z0, z1, ((z0, r0), (z1, r1)), m, t, h=h, l=17, r=r0, **c())
    L = [T_(y, 0, 24, 178, 178, PI_), T_(y, 24, 196, 168, 160, S_), T_(y, 196, 214, 160, 186, PI_), T_(y, 214, 228, 186, 186, PI_), RP.lisere(0, y, 70, 168, k), RP.lisere(0, y, 196, 161, k)]
    for i in range(44):
        t = math.radians(i*360/44+4); u, v = 180*math.cos(t), y+k*180*math.sin(t)
        if v < yh-20 and abs(u) < 84: continue
        L.append(pave(u-9, u+9, v-4, v+4, 228, 242, C_, 'merlon', g=groupe(), dt=1))
    z = 228; R = lambda q: 84-24*(q-228)/330
    for i, q in enumerate(range(228, 558, 55)): L.append(T_(yh, q, q+55, R(q), R(q+55), PI_ if i % 2 == 0 else S_)); L.append(RP.lisere(0, yh, q+55, R(q+55)+1, k))
    L += [T_(yh, 558, 576, 60, 82, PI_), T_(yh, 576, 586, 82, 82, PI_)]
    for i in range(22): t = math.radians(i*360/22+8); u, v = 78*math.cos(t), yh+k*78*math.sin(t); L.append(pave(u-7, u+7, v-3, v+3, 586, 598, C_, 'merlon', g=groupe(), dt=1, sans_ombre=True))
    lu = G.gam('8c3c0c e08820 f8b840 ffe088 fff8d8')
    L += [tour(0, yh, 586, 600, ((586, 50), (600, 50)), PI_, 'briques', h=7, r=50, **c()), tour(0, yh, 600, 668, ((600, 44), (668, 44)), lu, 'uni', k_=k, g=groupe(), dt=1, sans_ombre=True)]+[pave(44*math.cos(a)-2.5, 44*math.cos(a)+2.5, yh+k*44*math.sin(a), yh+k*44*math.sin(a)+4, 600, 668, F.FER if hasattr(F, 'FER') else S_, 'uni', axe='z', g=groupe(), dt=1) for a in np.radians((12, 42, 72, 108, 138, 168))]+CHP.cone_royal(0, yh, 54, 668, 104, k)
    for q, hh in ((-1, 300), (1, 250)): x = q*236; L += TR.bloc(x-78 if q < 0 else x-90, x+78 if q < 0 else x+90, -150, -26, 104, pied=20)+TR.tour_(x+q*58, -96, 38, hh-60, k, pied=24, cordons=(140,), couronne=0)+CHP.cone_royal(x+q*58, -96, 41, hh-60, 86, k)
    im, ox, oy = RP.rends(L, W, HT, bas=46); f = lambda q, x, yy, z: im.alpha_composite(q.convert('RGBA'), (round(ox+x-q.width/2), round(oy+yy-z-q.height)))
    herbe_(im, ox, oy, 0, y+38, 138, 46, 228); fh = yh+k*84
    f(image_(RP.arche(34, 40, 'vantaux', 'haute', 'port')), 0, fh, 230); f(coquille_eclairee(34), 0, yh+k*R(330), 330); [f(croisee(19, 30), x, yh+k*R(z_)-1, z_) for x, z_ in ((16, 410), (-16, 466), (10, 520))]
    fr = y+k*168; f(image_(RP.arche(84, 78, 'vantaux', 'haute', 'port')), 0, fr+4, 0); CM.accroche(im, round(ox), round(oy+fr-98), 'coffre'); [f(fort.etendard('port'), x, fr-3, 88) for x in (-76, 76)]; [f(image_(RP.fente('port')), x, fr-9, 120) for x in (-112, 112)]
    f(image_(RP.arche(72, 66, 'vantaux', 'basse', 'port')), -236, -24, 0); CM.accroche(im, round(ox-236), round(oy-26-82), 'epee')
    for x in (204, 268): f(image_(RP.arche(50, 52, 'coffres', 'basse', 'port', rails=(50, 24, 6))), x, -25, 16)
    return G.propre((im, ox, oy))
def tours(W=1060, HT=900):
    """les trois tours : chacune sur son rocher, dans l'eau ; l'armurerie à gauche, les coffres à droite, la poule dans sa cour en haut de la plus grosse ; deux ponts de pierre très hauts les relient, les barques passent dessous"""
    k = .62; yb = -120; HC = 250; X_ = 350; L = TR.tour_(0, yb, 158, HC, k, pied=30, cordons=(150,), couronne=0)+[tour(0, yb, HC-14, HC, ((HC-14, 159), (HC-4, 168), (HC, 168)), C_, 'briques', h=8, r=165, g=groupe(), k_=k, dt=1)]
    for i in range(38):
        t = math.radians(i*360/38+4); u, v = 161*math.cos(t), yb+k*161*math.sin(t)
        if v < yb-46 and abs(u) < 74: continue
        L.append(pave(u-9, u+9, v-4, v+4, HC, HC+14, C_, 'merlon', g=groupe(), dt=1))
    yt = yb-52; L += TR.tour_(0, yt, 62, HC+190, k, pied=10, cordons=(HC+76, HC+150), couronne=0)+CHP.cone_royal(0, yt, 68, HC+190, 150, k)
    for q, h in ((-1, 400), (1, 330)):
        x = q*X_; L += TR.tour_(x, -80, 78, h-110, k, pied=30, cordons=(150,), couronne=16)+TR.tour_(x, -80, 54, h, k, pied=8, cordons=(), couronne=0)+CHP.cone_royal(x, -80, 59, h, 128, k)
        a, b = sorted((q*120, q*(X_-50))); L += [pave(a, b, -128, -72, 128, 158, S_, 'maconne', g=groupe(), dt=1), pave(a, b, -130, -70, 158, 164, C_, 'maconne', h=8, g=groupe(), dt=1)]+RP.crenele(a+26, b-20, -70, 164, C_)
    im, ox, oy = RP.rends(L, W, HT, bas=70); f = lambda q, x, yy, z: im.alpha_composite(q.convert('RGBA'), (round(ox+x-q.width/2), round(oy+yy-z-q.height)))
    # les ponts sont des arches : on creuse la leur, le dessous reste de l'eau
    herbe_(im, ox, oy, 0, yb+36, 118, 40, HC); ft = yt+62*k; f(coquille_eclairee(34), 0, ft, HC+92); f(image_(RP.arche(34, 40, 'vantaux', 'haute', 'port')), 0, ft, HC+2)
    fr = yb+158*k; f(image_(RP.arche(78, 76, 'vantaux', 'haute', 'port')), 0, fr+4, 0); CM.accroche(im, round(ox), round(oy+fr-96), 'coffre'); [f(fort.etendard('port'), x, fr-3, 168) for x in (-52, 52)]; [f(image_(RP.fente('port')), x, fr-12, 84) for x in (-104, 104)]
    fa = -80+78*k; f(image_(RP.arche(62, 62, 'vantaux', 'basse', 'port')), -X_, fa+3, 0); CM.accroche(im, round(ox-X_), round(oy+fa-84), 'epee'); [f(croisee(21, 34), -X_+x, fa-abs(x)*.12, 186) for x in (-36, 0, 36)]
    f(image_(RP.arche(62, 60, 'coffres', 'basse', 'port', rails=(56, 28, 6))), X_, fa+1, 14); [f(croisee(21, 34), X_+x, fa-abs(x)*.12, 166) for x in (-34, 34)]
    return G.propre((im, ox, oy))
# ------------------------------------------------------------------ les ports
def rond(d):
    """le port rond : on fait la moitié du tour pour arriver au trésor, et le palais est au milieu, qu'on voit depuis le début"""
    p = Port(d); Y, X = np.mgrid[:PD.TY, :PD.TX]; cx, cy = 2010, 1600; A, B = 960, 780; e = ell(X, Y, cx, cy, A, B); i = ell(X, Y, cx, cy, A-155, B-130); haut = lambda x: cy-B*math.sqrt(1-((x-cx)/A)**2); bas = lambda x: 2*cy-haut(x)
    m = (e < 1) & (i > 1); m &= ~((np.abs(X-1930) < 92) & (Y > cy+300)); m |= ell(X, Y, 950, 1660, 370, 215) < 1      # la passe des bateaux, au sud ; le socle du trésor, à l'ouest
    p.pontons([(2940, 1416, 3040, 1592), (1818, 2222, 2042, 2366), (1290, 1700, 1480, 1830), (1440, 1832, 2640, 1960)]); p.quai_m(m)
    p.met(phare(), 940, 1760); p.met(G.propre(G.royal()), 2060, 1852)
    p.nav('herboristerie', 1330, round(haut(1330))-8); p.met(G.propre(G.ville(1)), 1780, round(haut(1780))-6); p.nav('taverne', 2330, round(haut(2330))-8); p.nav('capitainerie', 2720, round(haut(2720))-8)
    for x in (1420, 2500): q = F.voilier(2, 2); p.met(q[:3], x, round(bas(x))+120)
    for x, y in ((2890, 1400), (2890, 1700), (1180, 1800), (730, 1800)): p.piece(PD.VASQUE(), x, y)
    p.barques([(2180, 2480, 's'), (2290, 2460, 's'), (1680, 2470, 's'), (1700, 2010, 's'), (2450, 2010, 's')]); [p.ecueil(x, y, n, g) for x, y, n, g in ((820, 2320, 'grand', 0), (930, 2390, 'petit', 4), (3020, 2480, 'moyen', 2), (700, 900, 'grand', 0), (620, 950, 'moyen', 2))]
    p.gens([(2890, 1520), (2750, 2040), (2300, 2300), (1550, 2230), (1020, 1820), (860, 1830), (2400, 960), (1700, 930), (1900, 1920), (2250, 1940), (1180, 1230), (2130, 890)])
    return p.fini('1. Le port rond', [('le palais', 2060, 2030), ('le trésor du royaume', 940, 1940), ('la taverne', 2330, 640), ('le dortoir', 1960, 560), ("l'herboristerie", 1330, 1160), ('le cachot', 2720, 1200), ('les pêcheurs', 1420, 2540)], (0, 200, 3900, 2760))
def ilot(m, X, Y, x, y, rx, ry, g):
    t = np.arctan2((Y-y)/ry, (X-x)/rx); m |= np.hypot((X-x)/rx, (Y-y)/ry) < 1+.05*np.sin(3*t+g)+.04*np.sin(5*t+g*2)
def recif(d):
    """la ville des écueils : chaque bâtiment a son rocher, des ponts les relient, et le trésor est fait de trois tours reliées par de hauts ponts"""
    p = Port(d); Y, X = np.mgrid[:PD.TY, :PD.TX]; m = np.zeros(X.shape, bool)
    I = dict(t0=(1960, 1560, 235, 130, 1), t1=(1612, 1600, 165, 100, 3), t2=(2330, 1590, 150, 95, 5), nord=(2640, 1000, 230, 105, 2), haut=(1480, 800, 240, 100, 3), sud=(2620, 2190, 250, 110, 4), bas=(1800, 2280, 250, 105, 5)); [ilot(m, X, Y, *v) for v in I.values()]
    p.pontons([(2420, 1416, 3040, 1592), (1690, 1560, 1780, 1650), (2140, 1560, 2240, 1650), (2560, 1070, 2670, 1440), (1690, 760, 2440, 850), (2340, 760, 2440, 1040), (2560, 1570, 2670, 2110), (2020, 2230, 2400, 2320), (240, 1610, 1480, 1740)]); p.quai_m(m)
    p.met(tours(), 1960, 1600); p.met(G.propre(G.royal()), 800, 1630)
    p.nav('taverne', 2660, 888); p.nav('herboristerie', 1480, 692); p.nav('capitainerie', 1800, 2168); q = F.voilier(2, 2); p.met(q[:3], 2640, 2400); p.met(G.propre(G.ville(1)), 2230, 752)
    for x, y, n, g in ((1760, 1480, 'grand', 0), (2150, 1480, 'moyen', 2), (2470, 1360, 'grand', 0), (2490, 1740, 'moyen', 2), (1450, 1560, 'grand', 0), (1580, 1760, 'petit', 4), (1960, 1760, 'plat', 3), (2240, 1740, 'moyen', 2), (2880, 1060, 'grand', 0), (1230, 840, 'grand', 0), (2160, 2420, 'grand', 0), (2250, 2470, 'moyen', 2), (1450, 2250, 'grand', 0), (1380, 2300, 'petit', 4), (2900, 1850, 'moyen', 2), (1330, 900, 'grand', 0), (1260, 940, 'moyen', 2), (3000, 1180, 'petit', 4)): p.ecueil(x, y, n, g)
    for x, y in ((1810, 1610), (2110, 1610)): p.piece(PD.VASQUE(), x, y)
    p.barques([(2860, 1650, 's'), (2760, 1650, 's'), (700, 1790, 's'), (2450, 2400, 's'), (1850, 960, 's'), (1000, 1790, 's')]); p.gens([(2700, 1500), (2450, 1480), (1900, 1650), (2030, 1660), (2600, 1040), (1500, 850), (2650, 2210), (1900, 2320), (1230, 1690), (800, 1700), (2610, 1800), (1600, 1650), (2000, 830)])
    return p.fini('2. La ville des écueils', [('le palais', 860, 1830), ('le trésor du royaume', 1960, 1850), ('la taverne', 2660, 1130), ("l'herboristerie", 1480, 940), ('le cachot', 1800, 2420), ('le dortoir', 2230, 890), ('les pêcheurs', 2640, 2470)], (0, 200, 3900, 2760))
if __name__ == '__main__':
    n = sys.argv[1]
    if n in ('phare', 'tours'): im = globals()[n]()[0]; f = Image.new('RGBA', im.size, (32, 88, 130, 255)); f.alpha_composite(im); f.save(sys.argv[2])
    else: globals()[n](sys.argv[2]).convert('RGB').save(sys.argv[3])
