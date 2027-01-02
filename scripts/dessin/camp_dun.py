"""Trois directions pour le camp du Pays de Dun (janvier 2027), en esquisse à taille réelle, sur la vraie carte ; rien n'est encore dans le plan. Les grottes et leur corniche sont dans les trois.
a : la falaise habitée (la corniche plus haute, des grottes sur deux étages, des paliers, des échelles) ; b : le fort de pierres empilées devant les grottes ; c : la grande voûte : une seule caverne ouverte, deux cabanes suspendues dedans, le camp devant ; d : la suite de a, choisie : plus de gros bloc, cinq rochers à grottes éparpillés.
Repris : la paroi choisie (`kit_falaise.rochers`) et les rochers de la carte, les paliers, échelles, ponts suspendus, tentes, peaux, viandes, barricades liées des camps validés, les moutons, la laine, la vasque. Neuf : l'entrée de grotte boisée, la grande voûte, le mur de pierres, le mirador.
python3 camp_dun.py a|b|c|pieces <png> ; camp_dun.py d <png> [niveau]"""
import sys; sys.dont_write_bytecode = True
import functools, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from camp_lac2 import *
import camp_foret2 as CF, kit_falaise as KF, rochers as RO, berger as BE
X0_, Y0_, X1_, Y1_ = 55.5, 25.4, 65.3, 34.4
@functools.lru_cache(None)
def gueule(w=46, h=52, g=0, peau_=None, chef=False, lits=0, fondu=False):
    """l'entrée d'une grotte, vue de face : son cadre de rondins noirs liés à la corde, et derrière, la roche de la paroi qui s'enfonce dans l'ombre, un sol de terre, une lueur au fond. Pas de bord d'épaisseur"""
    W, H = w+70, h+70; a = np.zeros((H, W, 4), int); Y, X = grille(a); cx, y0 = W//2, H-22; x = X-cx; z = y0-Y; r = np.random.RandomState(g)
    arc = h-(np.abs(x)/(w/2))**2.4*h*.3+1.2*np.sin(x*.7+g); m = (np.abs(x) < w/2) & (z >= 0) & (z < arc); t = KF.rochers(); tx = t[np.clip(Y-(y0-h-3), 0, t.shape[0]-1), (X+g*57) % t.shape[1]].astype(float)
    d = np.minimum(w/2-np.abs(x), arc-z); k = np.clip(.5-d*.03, .1, .5); k = np.round(k*12)/12; f = tx*k[..., None]*np.array((.95, .92, 1.05)); sol_ = z < 9-np.abs(x)*.06
    terre = np.array((92, 68, 46))*np.clip(1-z*.07, .35, 1)[..., None]; f = np.where(sol_[..., None], terre, f)
    q_ = np.hypot(x/1.5, z-8); f = f*1.25+np.where(q_ < 13, 1., np.where(q_ < 21, .5, 0))[..., None]*(~sol_)[..., None]*np.array((40, 20, 4)); a[m, :3] = f[m]; a[m, 3] = 255; b = m & ~(np.roll(m, 1, 1) & np.roll(m, -1, 1) & np.roll(m, 1, 0)); a[b] = N
    if fondu:      # l'entrée de la base (sa note du 2/1/2027 : « un fondu en noir reste le mieux, pas de lit ») : la terre du seuil, puis la roche, s'éteignent par paliers
        k = np.clip(1-z/24-np.clip(np.abs(x)/(w/2)-.55, 0, 1)*.5, 0, 1); k = np.round(k*6)/6; p = m & ~b; a[p, :3] = np.maximum(terre*k[..., None], (9, 7, 9))[p]
    im = U8(a)
    for u in {0: (), 1: (0,), 2: (-16, 16)}[lits]:      # les paillasses : on voit qui dort là, comme dans les tentes ; la roche leur fait de l'ombre
        q, ox, oy = DH.couchette('rouge'); c_ = Image.new('RGBA', im.size); c_.alpha_composite(q, (cx+u-ox, y0-5-oy)); c_ = np.array(c_); c_[:y0-34] = 0; c_[~(m & ~b)] = 0; l_ = c_[..., 3] == 255; t_ = (np.roll(l_, -1, 0) | np.roll(l_, 1, 1) | np.roll(l_, -1, 1)) & ~l_ & m & (Y < y0-12); c_[t_] = (0, 0, 0, 255); c_[..., :3] = (c_[..., :3]*np.clip(1.02-z*.012, .6, .92)[..., None]).astype(np.uint8); im.alpha_composite(Image.fromarray(c_))
    e = 5.5 if chef else 4.2; B_i = Image.new('RGBA', im.size)
    for s in (-1, 1): perche(B_i, cx+s*(w/2+4), y0+4, cx+s*(w/2-1), y0-h+2, e, NOIR_)
    perche(B_i, cx-w/2-13, y0-h-2, cx+w/2+12, y0-h-5, e+.4, NOIR_); im.alpha_composite(B_i)
    for s in (-1, 1): lie(im, round(cx+s*(w/2-1)), round(y0-h-3-s*1.2), round(e)+3, 8, s)
    if chef:      # sa marque à la craie sur une planche, deux cornes de bélier
        q = Image.new('RGBA', im.size); souder(q, cx, y0-h+12, net(VI.rends([pave(-17, 17, 0, 2, 0, 24, CHENE, 'bois', lame=6, g=groupe(), dt=1)], 70, 60, bas=14))); im.alpha_composite(q); im = Image.fromarray(np.array(MQ.marque(np.array(im).copy(), cx, y0-h-9, 'massif')).astype(np.uint8))
    o = np.array(im).astype(int); return U8(o), cx, y0
def voute(im, cx, y0, w=470, h=250, g=4):
    """la grande voûte, peinte dans la paroi : la même roche au fond, dans l'ombre ; un plafond en dents ; un sol de terre qui s'éclaircit vers l'entrée"""
    a = np.array(im).astype(int); Y, X = grille(a); x = X-cx; z = y0-Y; arc = h*(1-np.clip(np.abs(x)/(w/2), 0, 1)**3.6)**.6+5*np.sin(x*.045+g)+3*np.sin(x*.13)-9*np.maximum(0, np.sin(x*.21+g))**3-6*np.maximum(0, np.sin(x*.37))**4
    m = (np.abs(x) < w/2) & (z >= 0) & (z < arc); tx = a[..., :3].astype(float); d = np.minimum((w/2-np.abs(x))*.8, arc-z)
    k = np.where(d < 6, .26, np.where(d < 15+3*np.sin(x*.2), .36, .5)); f = tx*k[..., None]*np.array((.94, .93, 1.08)); fond = 74+4*np.sin(x*.05)+3*np.sin(x*.17); s_ = z < fond
    T = SO.matiere('terre')[Y % 64, X % 64][..., :3].astype(float) if 0 else np.array((150, 112, 74))*(1+.1*np.sign(np.sin(X*.31+np.sin(Y*.5)*2)+np.sin(Y*.9+X*.05)-1.1))[..., None]; kf = np.clip(1-z/fond*.62, .3, 1); kf = np.floor(kf*9)/9; f = np.where(s_[..., None], T*kf[..., None], f); p = m & (np.abs(z-fond) < 2.5); a[m, :3] = f[m]; a[p, :3] = (a[p, :3]*.55).astype(int)
    b = m & ~(np.roll(m, 1, 1) & np.roll(m, -1, 1) & np.roll(m, 1, 0)) & (z > 1); a[b] = N; return im.paste(U8(a))
@functools.lru_cache(None)
def perron(x0, x1, z, trous=(), larg=0):
    """un plancher accroché à la paroi : le palier des cabanes, et dessous ses jambes de force"""
    im = Image.new('RGBA', (x1-x0+120, z+90)); cx = -x0+60; fy = 62
    for u in range(x0+14, x1, max(46, (x1-x0-28)//max(1, round((x1-x0-28)/70)))): perche(im, cx+u, fy+PROF+30, cx+u+(7 if u < (x0+x1)/2 else -7), fy+PROF-2, 3, NOIR_)
    souder(im, cx, fy, net(palier(x0, x1, trous))); return im, cx, fy
@functools.lru_cache(None)
def mirador(z=96):
    """une plate-forme de guet sur quatre perches, son échelle, sa toile"""
    im = Image.new('RGBA', (170, 240)); cx, sol = 85, 215
    for s in (-1, 1): perche(im, cx+s*30, sol-12, cx+s*25, sol-z-54, 2.6, NOIR_)
    for s in (-1, 1): perche(im, cx+s*38, sol, cx+s*33, sol-z, 3.4, NOIR_); perche(im, cx-s*35, sol-14, cx+s*32, sol-z+30, 2, NOIR_)
    a = np.array(im).astype(int); Y, X = grille(a); x = X-cx; y = Y-(sol-z-62); m = (np.abs(x) < 37) & (y > 3*(1-(x/37)**2)) & (y < 15+2*np.abs(np.sin(x*.22))*2); mets(a, m, ECRU, np.where(y < 6, 3, np.where((X//9) % 2 == 0, 2, 1))); im = U8(a)
    souder(im, cx, sol-z, net(palier(-44, 44, [(12, 34)]))); echelle2(im, cx+23, sol+3, z-PROF+22); return im, cx, sol
@functools.lru_cache(None)
def troupeau(s=1, pose='debout', k=None):
    P = BE.mouton(s, pose, k or BE.GRAND); im = Image.new('RGBA', (70, 60)); px = im.load()
    for (x, y), c in P.items():
        if 0 <= x+35 < 70 and 0 <= y+48 < 60: px[x+35, y+48] = tuple(c[:3])+(255,)
    a = np.array(im); m = a[..., 3] > 0; a[(np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)) & ~m] = (0, 0, 0, 255)      # le trait noir, comme à tout le reste (sa note du 2/1/2027)
    return Image.fromarray(a), 35, 48
@functools.lru_cache(None)
def muret(l=150, h=34, g=0):
    """un mur de pierres empilées sans mortier, la paroi choisie en petit, son dessus éclairé ; des pieux dépassent"""
    a = np.zeros((h+70, l+40, 4), int); Y, X = grille(a); y0 = h+50; x = X-20; z = y0-Y; hh = h+2.5*np.sin(x*.11+g)+2*np.sin(x*.29+g*2); hh = np.floor(hh/2)*2; r = random.Random(g); im = U8(a)
    for u in range(14, l-8, 27): v = u+r.randint(-4, 4); perche(im, 20+v, y0-8, 20+v+r.randint(-4, 4), y0-h-r.randint(10, 20), 3, NOIR_)
    a = np.array(im).astype(int); m = (x >= 0) & (x < l) & (z >= 0) & (z < hh); t = KF.rochers(); f = t[np.clip(Y-(y0-h-7), 0, t.shape[0]-1), (X+g*91) % t.shape[1]].astype(float); f *= np.where(z > hh-7, 1.28, np.where(z < 6, .7, np.where(x < 6, .76, 1)))[..., None]; a[m, :3] = f[m].clip(0, 255); a[m, 3] = 255; b = m & ~(np.roll(m, 1, 1) & np.roll(m, -1, 1) & np.roll(m, 1, 0) & np.roll(m, -1, 0)); a[b] = N; b = m & (np.abs(z-hh+7) < .6); a[b, :3] = (a[b, :3]*.5).astype(int)
    DH.sol(a, rect(a, 20, y0-3, 20+l, y0+4)); return U8(a), 20+l//2, y0
def scene(haut, porte, routes_sud=32.0):
    """le vrai bout d'île, la corniche plus haute et droite devant, le chemin du tour passé plus au sud"""
    import plan as PL; PL.ILOTS_ROCHE = []; PL.ETAGES.append(('la corniche des grottes', 2, 1.2, 'roche', 0, []))
    CL.X0_, CL.Y0_, CL.X1_, CL.Y1_ = X0_, Y0_, X1_, Y1_; k = [i for i, e in enumerate(PL.ETAGES) if e[0] == 'la corniche des grottes'][0]; e = PL.ETAGES[k]
    PL.ETAGES[k] = (*e[:2], haut, *e[3:5], PL.P_('58.6,26.7 61.4,26.7 62.3,27 62.7,27.6 62.85,28.2 62.85,28.75 57,28.75 57,28.3 57.1,27.7 57.5,27.1')); PL.PASSAGES[:] = [q for q in PL.PASSAGES if 'corniche des grottes' not in str(q)]
    s = routes_sud; N_ = {'dun est': '68.5,28.9 66.6,29.15 65.6,28.95 65.45,28.4 65.45,27.2 65.1,26.6 64.3,26.9 63.75,28.4 63.6,30.4 63,31.5 61.6,%.2f 60,%.2f' % (s, s), 'dun nord': '60,%.2f 58,%.2f 56.7,31 56.3,28.4 57.2,26.1 61.2,25.4 62.9,25.9 63.5,27.2 63.75,28.6' % (s, s), 'dun sud': '61.6,%.2f 60.9,33.6 60.77,34.6 60.75,35.8 59.8,37.2' % s, 'la caverne': '62.2,%.2f 63.6,32.97 65.1,32.87' % (s-.1)}
    PL.R[:] = [q for q in PL.R if not ('Dun' in q[1] and 'piste' in q[1])]+[(1, 'chez le chef', PL.P_('%.2f,%.2f %.2f,%.2f %.2f,%.2f' % (X0_+porte[0]/160, s, X0_+porte[0]/160+.06, (s+Y0_+porte[1]/160)/2, X0_+porte[0]/160, Y0_+porte[1]/160)))]; PL.R[:] = [(q[0], q[1], PL.P_(N_[q[1]])) if q[1] in N_ else q for q in PL.R if q[1] != 'la corniche']
    return CL.base_([], [], [(200, 180, 1260, 1230)])
def commun(v, tentes, autres, feu=(640, 960), table=None):
    for q, x, y in list(tentes)+list(autres): v.met(q, x, y)
    fx, fy = feu; v.met(K.feu(), fx, fy); table_(v, *(table or (fx-96, fy+40)))
    for x, y, g in ((-48, 18, 1), (46, 20, 0), (4, 48, 2)): v.met(K.souche(g), fx+x, fy+y)
    v.homme(fx-34, fy-8, 'bandit', 'E'); v.homme(fx+38, fy-10, 'bandit', 'O')
def moutons(v, L):
    for k, (x, y) in enumerate(L): v.met(troupeau((1, -1)[k % 2], ('broute', 'debout', 'broute2')[k % 3]), x, y)
def dun(q, x, y): i, ox, oy = q[:3]; return Image.fromarray(np.array(MQ.marque(np.array(i).copy(), ox+x, oy+y, 'massif')).astype(np.uint8)), ox, oy
HAUTS = [(300, 300), (360, 360), (760, 280), (840, 340), (700, 420), (950, 430), (1040, 330)]
def a():
    """la falaise habitée"""
    v = scene(2.0, (600, 870)); B_ = 852
    G = ((gueule(84, 80, 2, chef=True), 600, B_), (gueule(46, 54, 1), 380, B_), (gueule(46, 54, 3), 850, B_)); H_ = B_-150
    for q, x, y in G: v.met(q, x, y)
    for x, g in ((330, 5), (450, 6), (760, 7), (900, 8)): v.met(gueule(42, 50, g), x, H_, B_-20)
    v.met(perron(-110, 120, 150, ((92, 114),)), 390, H_, B_-10); v.met(perron(-120, 120, 150, ((-114, -92),)), 830, H_, B_-10)
    v.pont(B_-5, 510, H_+6, 710, H_+6, 14, 2)
    v.at(B_+2, lambda im: [echelle2(im, v.gx+493, v.gy+B_+5, 150-PROF+22), echelle2(im, v.gx+727, v.gy+B_+5, 150-PROF+22)]); v.at(B_-8, lambda im: echelle2(im, v.gx+832, v.gy+H_+4, 168))
    v.homme(412, H_+12, 'bandit', 'S', B_-6.0+.5); v.homme(600, B_+26, 'chef de bande', 'S')
    commun(v, ((dun(tente2(54, 70, 44, 2), 32, -32), 420, 1000), (cone(44, 98, 3), 880, 990)), ((peau(0), 306, 930), (peau(1), 996, 1004), (DE.piece('laine'), 784, 884), (DE.piece('laine'), 456, 884), (viandes(), 1000, 920), (barricade(5, 4), 800, 1180), (barricade(5, 9), 1010, 1180), (cible(), 1110, 930), (ratelier(), 532, 1000)), (765, 965))
    moutons(v, HAUTS+[(540, 1180), (610, 1215), (1050, 1000), (1190, 910), (1290, 900)]); return v.c.rend()
def rempart_(v, cx, y0, rx, ry, h=36, e=17, porte=46):
    """le mur de pierres empilées, d'un seul tenant : une courbe qui part de la paroi et y revient, son dessus clair, ses deux faces à l'ombre, des pieux plantés dedans ; ouvert à la porte"""
    W, H = 2*rx+80, ry+140; Y, X = np.mgrid[:H, :W]; x = X-W//2; y = Y-60; t = KF.rochers(); jeu = 2.5*np.sin(x*.05)+2*np.sin(y*.09+1); r = lambda m: (np.abs(x/(rx-m))**2.6+np.abs(np.maximum(y, 0)/(ry-m))**2.6)
    sol = (r(jeu) <= 1) & (r(e+jeu) > 1) & (y > -8) & ~((np.abs(x) < porte) & (y > ry*.6)); haut = 2.5*np.sin(x*.11)+2*np.sin(x*.31+y*.2); R_ = random.Random(3); pas = 22
    pieux_ = []
    for th in np.linspace(.04, np.pi-.04, 240):
        c_, s_ = np.cos(th), np.sin(th); q = ((abs(c_)/(rx-e/2-3))**2.6+(s_/(ry-e/2-3))**2.6)**(-1/2.6); u, w = round(W//2+q*c_), round(60+q*s_)
        if sol[min(H-1, w), min(W-1, max(0, u))] and all((u-a)**2+(w-b)**2 > 30**2 for a, b in pieux_): pieux_.append((u, w))
    for k in range(-1, H//pas):
        z = sol & (Y >= 52+k*pas) & (Y < 52+(k+1)*pas)
        if not z.any(): continue
        a = np.zeros((H, W, 4), int); T = np.roll(z, -h, 0); F = np.zeros_like(z); D = np.zeros(z.shape, int)
        for q in range(h): m_ = np.roll(z, -q, 0); F |= m_; D = np.where(m_, q, D)
        f = t[np.clip(h-D+6, 0, t.shape[0]-1), (X+int(40*k)) % t.shape[1]].astype(float); f *= np.where(D < 6, .7, 1)[..., None]; a[F, :3] = f[F]; a[F, 3] = 255; g = t[(Y*2) % t.shape[0], (X*1+k*0) % t.shape[1]].astype(float)*1.3+8; a[T, :3] = g[T].clip(0, 255); a[T, 3] = 255
        im = U8(a)
        for u, w in pieux_:
            if 52+k*pas <= w < 52+(k+1)*pas: perche(im, u, w-h+4, u+R_.randint(-4, 4), w-h-R_.randint(13, 22), 3, NOIR_)
        v.at(y0-8+(k+1)*pas, lambda im_, im=im: im_.alpha_composite(im, (v.gx+cx-W//2, v.gy+y0-60)))
    def trait_(im_):      # le trait : un seul, autour de tout le mur ; le fil sombre sous l'arête
        T = np.roll(sol, -h, 0); F = np.zeros_like(sol)
        for q in range(h+1): F |= np.roll(sol, -q, 0)
        b = F & ~(np.roll(F, 1, 1) & np.roll(F, -1, 1) & np.roll(F, 1, 0) & np.roll(F, -1, 0)); ar = (np.roll(T, 1, 0) & ~T & F); a = np.zeros((H, W, 4), np.uint8); a[b] = (0, 0, 0, 255); a[ar & ~b] = (26, 28, 40, 255); im_.alpha_composite(Image.fromarray(a), (v.gx+cx-W//2, v.gy+y0-60))
    v.at(y0+2, lambda im_: None); v.trait_mur = trait_; v.at(y0+ry+2, trait_)
def b():
    """le fort de pierres"""
    v = scene(1.5, (600, 1010), 32.75); B_ = 772
    for q, x in ((gueule(84, 80, 2, chef=True), 600), (gueule(46, 54, 1), 420), (gueule(46, 54, 3), 800)): v.met(q, x, B_)
    rempart_(v, 600, 790, 352, 306)
    v.met(gueule_porte(), 600, 1100); v.met(mirador(), 342, 940); v.met(mirador(), 858, 940)
    v.homme(600, B_+28, 'chef de bande', 'S'); v.homme(330, 940-88, 'bandit', 'S', 940.5); v.homme(846, 940-88, 'bandit', 'S', 940.5)
    commun(v, ((dun(tente2(54, 70, 44, 2), 32, -32), 464, 926), (cone(44, 98, 3), 750, 916)), ((DE.piece('laine'), 690, 800), (DE.piece('laine'), 510, 800), (viandes(), 692, 1010), (ratelier(), 424, 972), (cible(), 764, 1000)), (626, 940))
    v.met(peau(0), 1040, 850); v.met(peau(1), 1110, 890); moutons(v, HAUTS+[(1040, 1060), (1100, 1000), (1160, 860), (1060, 940)]); return v.c.rend()
@functools.lru_cache(None)
def gueule_porte(w=64, h=70):
    """la porte du fort : deux troncs, une traverse liée, la marque de la bande ; on voit le camp au travers"""
    im = Image.new('RGBA', (170, 130)); cx, y0 = 85, 115
    for s in (-1, 1): perche(im, cx+s*(w/2+5), y0+2, cx+s*(w/2+2), y0-h-14, 5, NOIR_)
    perche(im, cx-w/2-16, y0-h, cx+w/2+15, y0-h-4, 4.4, NOIR_)
    for s in (-1, 1): lie(im, round(cx+s*(w/2+2)), round(y0-h-2-s*1.6), 8, 8, s)
    q = Image.new('RGBA', im.size); souder(q, cx, y0-h+16, net(VI.rends([pave(-17, 17, 0, 2, 0, 24, CHENE, 'bois', lame=6, g=groupe(), dt=1)], 70, 60, bas=14))); im.alpha_composite(q); return Image.fromarray(np.array(MQ.marque(np.array(im).copy(), cx, y0-h-5, 'massif')).astype(np.uint8)), cx, y0
def c():
    """la grande voûte"""
    v = scene(2.3, (700, 890), 32.35); B_ = 914; cx = 700; v.at(B_-80, lambda im: voute(im, v.gx+cx, v.gy+B_, 760, 322)); H_ = B_-170
    v.met(gueule(66, 58, 2, chef=True), cx, B_-66, B_-62)
    for s in (-1, 1):
        x = cx+s*208; v.met(perron(-84, 84, 170, ((50, 72),) if s < 0 else ((-72, -50),)), x, H_, B_-60); v.met(murs(104, -16*s, 16*s), x, H_, B_-59.5); v.at(B_-50, lambda im, x=x, s=s: echelle2(im, v.gx+x-s*61, v.gy+B_-24, 170-24-PROF+22))
    v.pont(B_-57, cx-124, H_+6, cx+124, H_+6, 8, 4)
    v.homme(cx, B_-36, 'chef de bande', 'S'); v.homme(cx+236, H_+14, 'bandit', 'S', B_-56.5)
    commun(v, ((dun(tente2(54, 70, 44, 2), 32, -32), 420, 1044), (cone(44, 98, 3), 930, 1046), (cone(42, 92, 6, False, False), 1026, 1036)), ((DE.piece('laine'), 450, 900), (DE.piece('laine'), 776, 902), (peau(0), 320, 980), (peau(1), 820, 1020), (viandes(), 960, 912), (ratelier(), 632, 904), (barricade(5, 4), 806, 1188), (barricade(5, 9), 1040, 1188), (cible(), 1130, 990)), (600, 1030))
    moutons(v, HAUTS+[(540, 1190), (600, 1225), (1180, 940), (1290, 900), (700, 1180)]); return v.c.rend()
# ------------------------------------------------------------------ d : l'idée A en camp dispersé (sa note du 2/1/2027 : « un peu dispersés », « le gros bloc de roche au milieu c'est too much »)
# Plus de corniche : cinq rochers, les mêmes que ceux de la carte (`rochers.rocher`, comme `monde.gros`), chacun sa taille et sa forme, et une grotte creusée au pied ou à l'étage.
import rochers as R_
@functools.lru_cache(None)
def roc(bl, g, mousse=.07):
    """un grand rocher du paysage, en deux ou trois blocs : (x, y, large, profond, haut)"""
    l = max(abs(b[0])+b[2]/2 for b in bl); W_ = int(2*l+140); H_ = int(max(b[4]+b[3] for b in bl)+190); return R_.rocher([R_.bloc(*b, g*31+k*7, effile=.1, coupe=.87, irr=.75) for k, b in enumerate(bl)], g, mousse=mousse, taille=(W_, H_, W_//2, H_-90), calme=True), W_//2, H_-90
def pied(q, x): a = np.array(q[0])[..., 3]; return int(np.nonzero(a[:, q[1]+x])[0].max())-q[2]
def massue(L=104):
    """le gourdin de la bande (`marques.MARQUES['massif']`), peint en grand sur la roche : un manche, une grosse tête, des pointes ; la brosse tremble"""
    from PIL import ImageDraw
    k = L/12*4; im = Image.new('L', (round(14*k), round(13*k)), 0); d = ImageDraw.Draw(im); r = random.Random(5)
    def coup(p, q, e0, e1):
        f = r.uniform(0, 6)
        for i in range(81): t = i/80; e = (e0+(e1-e0)*t**1.3+.12*np.sin(i*.3+f)+.08*np.sin(i*.8+f*2))*k/2; x, y = (p[0]+(q[0]-p[0])*t+.1*np.sin(i*.13+f))*k, (p[1]+(q[1]-p[1])*t+.1*np.sin(i*.17))*k; d.ellipse((x-e, y-e*.94, x+e, y+e), fill=255)
    coup((1, 12), (6.4, 6.6), 1.5, 2.); coup((5.8, 7.2), (10.4, 2.9), 2.4, 4.3)
    for p, q in (((7.2, 4.4), (5.2, 2.6)), ((8.8, 2.6), (7.9, .3)), ((11.6, 3.6), (13.8, 4.6)), ((10, 5.2), (11.4, 7.3))): coup(p, q, 1.5, .45)
    for x, y, l in ((8.9, 5.4, 2.9), (10.2, 5, 1.7), (4.2, 8.6, 1.6)): d.line((x*k, y*k, x*k, (y+l)*k), fill=255, width=round(k*.28))      # la peinture a coulé
    return np.array(im.resize((im.width//4, im.height//4), Image.LANCZOS)) > 128
def peindre(im, x, y, L=104, c=(226, 214, 186)):
    """la marque prend sur la pierre : elle saute dans les fentes, le relief se voit dessous"""
    a = np.array(im).astype(float); z = massue(L); h, w = z.shape; f = a[y:y+h, x:x+w]; l = f[..., :3].mean(-1); Y, X = np.mgrid[:h, :w]; p = z & (l > 30) & (((X-Y)//7*5+(X+Y)//2*3+(X-Y)//23) % 31 > 1); k = np.clip(.72+l/400, .78, 1.04); k = np.round(k*12)/12; f[p, :3] = (np.array(c)*k[..., None])[p]; im.paste(U8(a.astype(int)))
def sol_use(v, bouts):
    """la terre battue par les pas : autour du feu, et de là vers chaque porte. (points, demi-largeur)"""
    import sols as SO; c = v.c; Y, X = np.mgrid[:c.h, :c.w]; x = X-v.gx; y = Y-v.gy; D_ = np.full(x.shape, -99.); br = c.tuile(SO.bru(35, 60))*16+c.tuile(SO.bru(9, 60))*6
    for P, e in bouts:
        for (a, b), (p, q) in zip(P, P[1:] or P):
            dx, dy = p-a, (q-b)*1.25; t = np.clip(((x-a)*dx+(y-b)*1.25*dy)/max(1, dx*dx+dy*dy), 0, 1); D_ = np.maximum(D_, e-np.hypot(x-a-t*dx, (y-b)*1.25-t*dy))
    m = (D_+br > 0) & np.isin(c.S, [SO.CODE[q] for q in ('herbe', 'prairie', 'bois', 'mont', 'alpage') if q in SO.CODE]); m = lisse_(m); t = np.array(SO.matiere('chemin'))[..., :3][(Y+c.gy) % 256, (X+c.gx) % 256]; c.im[m, :3] = t[m]; import plan as PL; c.fonce(m & PL.elargi(~m & c.vert, 1), .8); c.S[m] = SO.CODE['chemin']; c.vert = c.vert & ~m
def lisse_(m):
    n = sum(np.roll(np.roll(m, i, 0), j, 1).astype(int) for i in (-1, 0, 1) for j in (-1, 0, 1)); return n > 4
ROCS = dict(      # x, y du pied, les blocs, la graine
    chef=(900, 430, ((70, -52, 200, 100, 206), (-62, -46, 180, 92, 158), (-150, -24, 90, 60, 84), (168, -30, 96, 70, 104)), 3), ouest=(332, 600, ((0, -40, 220, 90, 205), (-105, -20, 90, 60, 90)), 8),
    aiguille=(626, 650, ((0, -40, 150, 84, 178), (74, -16, 84, 50, 70)), 5), est=(1090, 770, ((0, -40, 200, 86, 130), (-90, -18, 90, 56, 74)), 6), petit=(352, 930, ((0, -34, 160, 70, 104), (80, -14, 70, 46, 52)), 12))
def scene_d(place=()):
    import plan as PL; PL.ILOTS_ROCHE = []      # les rochers du camp sont dessinés ici, un par un
    CL.X0_, CL.Y0_, CL.X1_, CL.Y1_ = X0_, Y0_, X1_, Y1_; PL.ETAGES[:] = [e for e in PL.ETAGES if e[0] != 'la corniche des grottes']
    PL.PASSAGES[:] = [q for q in PL.PASSAGES if 'corniche des grottes' not in str(q)]; s = 32.35; px = lambda *L: [(X0_+a/160, Y0_+b/160) for a, b in L]
    N_ = {'dun est': PL.P_('68.5,28.9 66.6,29.15 65.6,28.95 65.45,28.4 65.45,27.2 65.1,26.6 64.3,26.9 63.75,28.4 63.6,30.4 63,31.5 61.6,%.2f 60,%.2f' % (s, s)), 'dun nord': PL.P_('60,%.2f 58,%.2f 56.7,31 56.3,28.4 57.2,26.1 61.2,25.4 62.9,25.9 63.5,27.2 63.75,28.6' % (s, s)), 'dun sud': PL.P_('61.6,%.2f 60.9,33.6 60.77,34.6 60.75,35.8 59.8,37.2' % s), 'la caverne': PL.P_('62.2,%.2f 63.6,32.97 65.1,32.87' % (s-.1))}
    PL.R[:] = [(q[0], q[1], N_[q[1]]) if q[1] in N_ else q for q in PL.R if q[1] not in ('la corniche', 'le camp de Dun') and not ('Dun' in q[1] and 'piste' in q[1])]+[(1, 'le camp de Dun', px((800, 1112), (770, 1000), (800, 860), (860, 700), (900, 500)))]
    return CL.base_([], [], [(200, 480, 1200, 1060), (200, 300, 440, 480), (640, 120, 1210, 520), (200, 760, 470, 960)]+list(place))
def d(niveau=0):
    """l'idée A, dispersée : cinq rochers à grottes autour de la mare et du feu. 1 : la grotte du chef, une autre, trois tentes (6 places) ; 2 : l'étage de l'ouest, le rocher de l'est, une tente (10) ; 3 : le pont et l'aiguille, l'étage du chef, le petit rocher (14) ; 0 : comme 3. Les rochers et la prairie ne changent pas."""
    import monde as M_; n = int(niveau) or 3; v = scene_d(); F = {}; Q = {n_: roc(bl, g) for n_, (x, y, bl, g) in ROCS.items()}
    for n_, (x, y, bl, g) in ROCS.items(): F[n_] = lambda u, q=Q[n_], x=x, y=y: y+pied(q, u-x)
    X1, X2, X3, X4 = 352, 626, 1000, 344; Z = 118; fo, fa, fc = F['ouest'](X1), F['aiguille'](X2), F['chef'](X3)
    sol_use(v, [([(600, 838), (690, 862)], 62), ([(640, 850), (790, 870)], 24), ([(600, 830), (556, 760), (430, 716), (372, 682), (X1, fo-2)], 15), ([(900, 520), (900, F['chef'](900)-6)], 30)]+([([(820, 830), (900, 812), (1010, 846), (1084, 826), (1096, F['est'](1096)-2)], 15)] if n > 1 else [])+([([(590, 880), (500, 890), (478, 962), (400, 982), (X4, F['petit'](X4)+12), (X4, F['petit'](X4)-2)], 14)] if n > 2 else []))
    for n_, (x, y, bl, g) in ROCS.items(): v.c.rocher_(Q[n_], v.gx+x, v.gy+y, int(Q[n_][0].width-140))
    for x, y, l, h, g in ((1112, 478, 50, 28, 3), (206, 640, 50, 26, 4), (728, 678, 44, 22, 7), (1196, 806, 50, 28, 2)): v.c.rocher_(M_.amas(l, h, g), v.gx+x, v.gy+y, l)
    for x, y, e in ((728, 236, '2B'), (1186, 424, '2C'), (232, 352, '2E'), (1236, 716, '2A')): v.c.image(M_.arbre_(e), v.gx+x, v.gy+y, M_.A.CX, M_.A.SOL)
    grotte = lambda n_, x, g, z=0, t=(46, 54), **k: v.met(gueule(*t, g, **k), x, F[n_](x)-z+2, F[n_](x)+(.5 if z else 1))
    def palier_(n_, x, x0, x1, z, y, trous=()):      # le plancher, et l'ombre qu'il fait sur la roche dessous
        rx, ry = ROCS[n_][:2]; q = Q[n_]; al = np.array(q[0])[..., 3] > 0
        def ombre(im):
            b = np.zeros((im.height, im.width, 4), np.uint8); u0, v0 = v.gx+rx-q[1], v.gy+ry-q[2]; h_, w_ = al.shape; z_ = np.zeros((h_, w_), bool); a_, b_ = x+x0-rx+q[1]-5, x+x1-rx+q[1]-4; t_ = F[n_](x)-z-ry+q[2]; z_[t_+PROF+8:t_+PROF+24, a_:b_] = True; z_ &= al; im.alpha_composite(Image.fromarray(np.dstack([z_*0, z_*0, z_*12, z_*96]).astype(np.uint8)), (u0, v0))
        v.at(y+1.2, ombre); v.met(perron(x0, x1, z, trous), x, y-z, y+1.5)
    grotte('chef', 900, 2, t=(84, 80), chef=True, fondu=True); grotte('ouest', X1, 1, t=(68, 56), lits=2)
    v.at(F['chef'](790)+1, lambda im: peindre(im, v.gx+762, v.gy+280, 90))
    if n > 1:
        grotte('est', 1096, 3, t=(68, 56), lits=2); grotte('ouest', 322, 6, Z, (42, 46), lits=1); palier_('ouest', 312, -60, 130 if n > 2 else 100, Z, fo, ((-56, -34),)); v.at(fo+3, lambda im: echelle2(im, v.gx+267, v.gy+fo+6, Z-PROF+22)); v.homme(392, fo-Z+12, 'bandit', 'S', fo+1.7)
    if n > 2:
        grotte('petit', X4, 4, t=(66, 52), lits=2); grotte('aiguille', X2, 7, fa-(fo-Z)+2, (42, 46), lits=1); palier_('aiguille', X2, -62, 62, fa-(fo-Z), fa); v.pont(fa+2, 442, fo-Z+6, 564, fo-Z+6, 9, 2)
        grotte('chef', X3, 8, 120, (42, 46), lits=1); palier_('chef', X3, -50, 74, 120, fc, ((48, 70),)); v.at(fc+3, lambda im: echelle2(im, v.gx+X3+59, v.gy+fc+6, 120-PROF+22)); v.homme(1026, fc-120+12, 'bandit', 'S', fc+1.7)
    v.homme(900, F['chef'](900)+34, 'chef de bande', 'S')
    T_ = [(dun(tente2(54, 70, 44, 2), 32, -32), 520, 1040), (cone(44, 98, 5), 490, 800), (cone(44, 98, 3), 930, 950)]; O_ = [(DE.piece('laine'), 440, 664), (viandes(), 676, 984), (ratelier(), 762, 720)]
    if n > 1: T_ += [(cone(42, 92, 6, False, False), 1030, 1000)]; O_ += [(peau(0), 800, 636), (DE.piece('laine'), 1010, 832), (barricade(5, 4), 690, 1074), (barricade(5, 9), 890, 1074)]
    if n > 2: O_ += [(peau(1), 1176, 536), (cible(), 1160, 900)]
    commun(v, T_, O_, (640, 840), (796, 526)); moutons(v, [(420, 440), (506, 474), (400, 240), (300, 300), (540, 200), (1232, 360), (1196, 250), (1130, 660), (210, 800), (540, 1180), (610, 1215)][1:]); return v.c.rend()
def pieces():
    im = Image.new('RGBA', (1000, 1020), (84, 110, 52, 255)); souder(im, 90, 130, gueule()); souder(im, 220, 130, gueule(70, 66, 2, chef=True)); souder(im, 380, 130, gueule(40, 44, 5)); souder(im, 540, 130, troupeau()); souder(im, 590, 130, troupeau(-1, 'broute' if 'broute' in BE.POSES_M else 'debout')); souder(im, 760, 130, muret()); souder(im, 760, 210, muret(200, 46, 3)); souder(im, 200, 400, perron(-110, 120, 150, ((92, 114),))); souder(im, 500, 420, mirador()); souder(im, 700, 420, gueule_porte()); voute(im, 500, 900, 560, 290); return im
if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[3:4]).convert('RGB').save(sys.argv[2])
