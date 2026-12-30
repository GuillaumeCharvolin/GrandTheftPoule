"""Le trésor du roi, palier 3, refait après la revue 20 (R, 29/12) : la même masse (« c'est vraiment pas mal »), mais avec ce qui existe déjà et qu'il a validé. La brique, la pierre, les merlons et les contreforts de la muraille ; son arc et sa herse pour la grande porte ; ses planches pour toutes les portes ; son escalier ; le comptoir du marché pour la paie ; les coffres des maisons derrière des barreaux, au lieu d'un tas d'or ; les pancartes ; l'herbe, le buisson et le banc de l'île dans la cour de la poule ; des œufs ocre.
Repère : x = 0 au milieu, y = 0 au bord avant ; tout s'étend derrière (y < 0). python3 maisons_du_roi.py 3 [png]"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maisons_du_roi import *
import rempart as RP, copies_mur as CM, sols as SO, barques as BA
S_, C_ = SOMBRE, CREME; OCRE = gam('6a4012 9a6622 c48c38 d9ab58 ecca88')
img = lambda a: Image.fromarray(np.asarray(a).astype(np.uint8))
def pose(im, q, x, y): im.alpha_composite(q if isinstance(q, Image.Image) else img(q), (round(x-(q.width if isinstance(q, Image.Image) else q.shape[1])/2), round(y-(q.height if isinstance(q, Image.Image) else q.shape[0]))))      # x : son milieu, y : son bas
def bloc(x0, x1, y0, y1, h, pied=10, av=5, merlons=None, dep=2):
    """un corps de la muraille : son pied de pierre claire, sa brique, son chemin de ronde et ses merlons"""
    L = [pave(x0, x1, y0, y1, 0, h, S_, 'maconne', g=groupe(), dt=1, sous=h-3), pave(x0-dep, x1+dep, y0, y1+2, 0, pied, C_, 'maconne', h=10, g=groupe(), dt=1)]
    for a, b in merlons if merlons is not None else ((x0, x1),): L += RP.crenele(a, b, y1, h, C_, av)
    return L
def tour_(x, y, r, h, k=.62, pied=20, cordons=(), couronne=12, larg=11, dore=True):
    """une tour ronde de la muraille : son pied, son fût de brique, ses cordons de pierre claire entre deux liserés d'or, sa couronne de merlons (0 : aucune, un toit s'y pose)"""
    c = dict(k_=k); L = [tour(x, y, 0, pied, ((0, r+4), (pied, r+4)), C_, 'briques', h=10, r=r+4, g=groupe(), dt=1, **c), tour(x, y, pied, h, ((pied, r), (h, r)), S_, 'briques', r=r, g=groupe(), dt=1, sous=h-16 if couronne else h, **c)]
    L += [tour(x, y, z, z+7, ((z, r+2), (z+7, r+2)), C_, 'briques', h=7, r=r+2, g=groupe(), dt=1, **c) for z in cordons]+[RP.lisere(x, y, u, r+2.4, k) for z in cordons if dore for u in (z-1, z+8)]
    if not couronne: return L
    L += [RP.lisere(x, y, h-17, r+1.6, k)]*dore+[tour(x, y, h-16, h-8, ((h-16, r+1), (h-8, r+6)), C_, 'briques', h=8, r=r+5, g=groupe(), dt=1, **c), tour(x, y, h-8, h, ((h-8, r+6), (h, r+6)), C_, 'briques', h=8, r=r+6, g=groupe(), dt=1, **c)]
    for i in range(couronne): t = math.radians(i*360/couronne+180/couronne); u, v = x+(r+3.4)*math.cos(t), y+k*(r+3.4)*math.sin(t); L += [pave(u-larg/2, u+larg/2, v-2.6, v+2.6, h, h+10, C_, 'merlon', g=groupe(), dt=1)]
    return L
OEUFS_ = []
def oeuf_(x, y, z, r, h): OEUFS_.append((x, y, z, r, h)); return [oeuf(x, y-2, z, r, h, OCRE, k=.5)]      # il se tient au milieu de sa couronne : les merlons de devant se voient en entier (R, 29/12)
def polis_(im, ox, oy):
    """les gros œufs, en terre ocre : de grandes bandes douces, un jour mat en haut à droite, jamais l'éclat de l'or"""
    a = np.array(im); O = rgb(OCRE)
    for x, y, z, r, h in OEUFS_:
        x0, x1, y0, y1 = [int(round(v)) for v in (ox+x-r-2, ox+x+r+3, oy+y-z-h-2, oy+y-z+r*.9)]; p = a[y0:y1, x0:x1, :3]; m = (p[..., None, :] == O).all(-1).any(-1); ys = np.nonzero(m.any(1))[0]; Y, X = np.mgrid[:p.shape[0], :p.shape[1]]; u = (X-(x1-x0-1)/2)/r; v = (Y-ys[0])/h*2-.86; H = np.hypot(u-.2, (v+.25)*.92)
        t = np.where(H < .5, 3, np.where(H < .9, 2, 1)); t = np.where(H > 1.2+np.sin(X*1.7)*.012, 0, t); t = np.where(np.hypot((u-.36)*1.3, v+.44) < .25, 4, t); r_ = np.sin(X*1.7+Y*.9)*np.sin(X*.6-Y*2.3); t = np.where((r_ > .86) & (t < 4) & (t > 0), t-1, t); p[m] = O[t][m]
    im.paste(Image.fromarray(a))
def drapeau(im, ox, oy, x, y, z):
    """le pavillon des barques du port, aux couleurs des plaines (R, 29/12) ; le pied de son mât : (x, y, z)"""
    im.alpha_composite(BA.pavillon('plaines'), (round(ox+x)-25, round(oy+y-z)-33))
@functools.lru_cache(None)
def bassine(palier=3):
    """la petite bassine de la poule (R, 30/12) : un baquet de bois au palier 1, une vasque de pierre ensuite ; son eau est celle du puits validé (`dehors.puits`) : la matière de la rivière, l'ombre du bord, deux reflets"""
    m = (CHENE, 'douves') if palier == 1 else (C_, 'briques'); g = groupe(); L = [tour(0, 0, 0, 6, ((0, 7), (6, 8.4)), m[0], m[1], g=g, h=6, l=7, k_=.66, dt=1, r=8)]
    im, ox, oy = RP.rends(L, 60, 60, bas=24); a = np.array(im).astype(int); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; cy = oy-6; e = np.array(SO.matiere('eau'))[..., :3].astype(int); q = lambda rx, ry, y=cy: ((X-ox+.5)/rx)**2+((Y-y)/ry)**2 < 1
    a[q(7.3, 4.6)] = (0, 0, 0, 255); w = q(6.4, 3.7); a[w, :3] = e[(Y+40) % 256, (X+90) % 256][w]; o = w & ~q(6.6, 3.7, cy+1.2); a[o, :3] = (12, 44, 60); s_ = w & ~o & (X < ox-3-(Y-cy)*.3); a[s_, :3] = (a[s_, :3]*.72).astype(int)
    for x, y, l, c in ((ox-1, cy+2, 4, '58b0c0'), (ox+1, cy, 2, '3488a4'), (ox, cy+2, 2, 'c0ecf0')): a[round(y), round(x):round(x)+l, :3] = rgb(gam(c))[0]
    t = next(i for i in range(len(a)) if (a[i, :, 3] > 0).sum() > 4); a[:t] = 0; a[t][a[t, :, 3] > 0] = (0, 0, 0, 255); im = img(a); b = im.getbbox(); return im.crop(b), round(ox-b[0]), round(oy-b[1])
def jardin(im, ox, oy, x0, x1, y0, y1, z, poule, banc=62, palier=3):
    """la cour de la poule, sur le toit : l'herbe de l'île (`sols.matiere`), un coin de terre où elle gratte, trois buissons, le banc de celui qui la garde"""
    import ile as IL, reserve as RE
    a = np.array(im); V = rgb(HERBE_); H, W = a.shape[:2]; Y, X = np.mgrid[:H, :W]; vert_ = (a[..., None, :3] == V).all(-1).any(-1) & (X >= ox+x0-1) & (X <= ox+x1+1) & (Y > oy+y0-z-3) & (Y < oy+y1-z+3); T = np.array(SO.matiere('herbe'))[..., :3]; P = np.array(SO.matiere('chemin'))[..., :3]; a[vert_, :3] = T[Y % 256, X % 256][vert_]
    o = vert_ & (Y < oy+y0-z+4); a[o, :3] = (a[o, :3]*.72).astype(int); cx, cy = ox+18, oy+(y0+y1)/2-5-z; an = np.arctan2((Y-cy)*2.2, X-cx); d = np.hypot((X-cx)/62, (Y-cy)/22)+np.sin(an*5+1)*.05+np.sin(an*11)*.035; m = (d < 1) & vert_; a[m, :3] = P[Y % 256, X % 256][m]; b = m & ~np.roll(m, 1, 0); a[b, :3] = (a[b, :3]*.62).astype(int); b = (d >= 1) & (d < 1.06) & vert_ & (Y > cy); a[b, :3] = (a[b, :3]*.7).astype(int); im.paste(Image.fromarray(a))
    r = random.Random(11)
    d = np.array(im); libre = lambda x, y: vert_[y-10:y+3, x-8:x+9].all() and np.hypot((x-cx)/70, (y-cy)/28) > 1      # une touffe pousse dans l'herbe, pas sur une rampe ni sur le parapet
    for u, v in ((-128, 40), (-104, 58), (-34, 22), (92, 26), (108, 66), (-150, 66), (66, 20), (-44, 44), (-20, 62)): libre(ox+u, round(oy+y0+v-z)) and IL.touffe(im, ox+u, round(oy+y0+v-z), r.randint(0, 5), 0)
    B = RE.prends('le buisson'); [pose(im, B, ox+u, oy+y0+v-z) for u, v in ((x0+42, 40), (x1-42, 40))]; pose(im, RE.prends('le banc'), ox+x0+banc, oy+y1-z-9); q, u, v = bassine(palier); im.alpha_composite(q, (round(ox+x1-banc)-u, round(oy+y1-z-(8 if palier == 1 else 16))-v))
    if poule: import poule_d_or as PO; PO.pose(im, PO.CHOIX(), ox+30, round(oy+(y0+y1)/2+1-z-(7 if palier == 1 else 0)))
def maison_de_la_poule(zs, yb, poule):
    """sa maison, au sommet : le grand pignon vert et la fenêtre en œuf, une porte double sous un arc, sa petite porte à elle, deux lanternes"""
    w, D, h, p, Lp = (CORPS[3][k] for k in ('w', 'D', 'h', 'p', 'Lp')); s = zs+h+p*w; b0 = couvert('plaines')['b']+1
    L = [mur(-w, w, yb-D, yb, zs, zs+h)]+chaine(-w, w, yb, zs, zs+h-4)+[taille([(p, 0, 1, s), (-p, 0, 1, s), (0, 1, 0, yb), (0, -1, 0, -yb+4), (0, 0, -1, -zs-h)], S_, 'maconne', groupe(), dt=1)]
    L += usage('roi')(pignon)(-w, w, D, zs+h, 'plaines', yb, p=p, e=9, dx=9, mur=False, stade=3)+[pave(-w-1, w+1, yb, yb+3, zs+h-4, zs+h+3, C_, 'maconne', h=7, g=groupe(), dt=1)]+lanternon(0, yb-D*.52, s+5)+crochets(s+b0, p, w+9, yb+5)
    for q in (-1, 1):
        a, b = sorted((q*w, q*(Lp-4))); k = .62; hp = h*.49; zt = zs+hp+k*(Lp+2-w)
        L += [mur(a, b, yb-D+14, yb-10, zs, zs+hp), taille([(q*k, 0, 1, zt+k*w), (0, 1, 0, yb-10), (0, -1, 0, -yb+14), (0, 0, -1, -zs-hp), (q, 0, 0, Lp-4), (-q, 0, 0, -w)], S_, 'maconne', groupe(), dt=1), pave(a-1, b+1, yb-D+14, yb-7.6, zs, zs+7, C_, 'maconne', h=7, g=groupe(), dt=1), pan(q, w, Lp+4, yb-D+8, yb-4, zt, k)]
        for u in (20, 50): L += pose_tampon(hublot(), q*(w+u), zs+9, yb-10)
        L += M.lanterne(q*37, yb, zs+34)
    L += pose_tampon(RP.arche(44, 52, herse=None), 0, zs, yb, 3)+pose_tampon(fenetre_oeuf(54, 68, cadre=9, poule=poule), 0, zs+h-2, yb, 5)+pose_tampon(RP.arche(18, 22, 'planches', None, ep=5), -64, zs, yb, 3)
    def peint(im, ox, oy): import moulin_pont as MP; MP.poule(im, ox, round(oy+yb-D*.52-s-5-17-3-22))
    return L, peint
def armurerie_(x, y):
    """l'armurerie : une énorme tour ronde, sa porte sous l'arc de la muraille, sa pancarte, l'étendard du roi, un étage de bois et un haut toit vert"""
    R, h, k = 84, 228, .62; L = tour_(x, y, R, h, pied=20, cordons=(150,), couronne=22, larg=13); r2 = 60; L += [tour(x, y, h, h+44, ((h, r2), (h+44, r2)), CREPI, 'uni', g=groupe(), dt=0, k_=k)]+cone(x, y, r2, h+44, 124)[:-1]
    yp = y+k*R+16; w = 78; hp = 138; L += bloc(x-w, x+w, y, yp, hp, pied=10); [L.extend(RP.contrefort(x+q*(w-12), yp, hp-24, S_, C_)) for q in (-1, 1)]; L += pose_tampon(RP.arche(76, 70, herse='haute'), x, 0, yp, 5); L += [q for s in (-1, 1) for q in pose_tampon(RP.fente(), x+s*40, 92, yp, 2)]
    PORTES.append((round(x-38), round(yp-70), round(x+38), round(yp)+2, True))
    def peint(im, ox, oy):
        colombage(im, ox, oy, x, y, r2, h+4, h+44); CM.accroche(im, round(ox+x), round(oy+yp-86), 'epee')
        for t in (-30.5, 0, 30.5): RP.sur_rond(im, ox, oy, x, y, r2, t, h+12, fenetre_bois(13, 17))
        for t in (-36, 36): RP.sur_rond(im, ox, oy, x, y, R, t, 173, RP.fente())
        sur_rond(im, ox, oy, x, y, R+1, 162, img(FO.etendard('plaines', 46))); drapeau(im, ox, oy, x-1, y, h+44+124+4)
    return L, peint
def pont(x0, x1, y, D, z): return [dict(q, t='lisse') if q['f'] == 'pave' and q['x1']-q['x0'] < 2 else q for q in pont_(x0, x1, y, D, z)]      # les claveaux sont faits de tranches fines : elles gardent leur ton
def tresor3(poule=True):
    """le trésor : la chambre forte et ses coffres derrière leurs barreaux, la porte de la muraille en haut de l'escalier, l'armurerie au bout d'un pont couvert, le guichet où les gardes touchent leur paie ; sur le toit, la maison de la poule et sa cour"""
    OEUFS_.clear(); Lb, z, D, r = 226, 168, 232, 34; m, hp, av, zp = 73, 190, 22, 26
    L = bloc(-Lb, Lb, -D, 0, z, pied=20, merlons=((-Lb+r+2, -m), (m, Lb-r-2)))+bloc(-m, m, 0, av, hp, pied=20, dep=0)      # la chambre forte ; le portail dépasse, comme une porte de la muraille
    for q in (-1, 1): L += RP.contrefort(q*(m-7.5), av, hp-26, S_, C_, l=15, e=7)+pose_tampon(RP.fente(), q*37, 148, av, 2)
    L += pose_tampon(RP.arche(84, 90), 0, zp, av, 5); PORTES.append((-42, round(av-zp-90), 42, round(av-zp)+2, True))
    ps = av+45; L += [pave(-52, 52, av, ps-9, 0, zp, C_, 'maconne', h=99, g=groupe(), dt=1)]      # la masse de l'escalier, pour son ombre : les marches se posent dessus
    xa = 133
    for q in (-1, 1):
        L += pose_tampon(RP.arche(84, 74, 'coffres', 'basse', rails=(77, 37, 7)), q*xa, 30, 1, 4)+[t for u in (-30, 0, 30) for t in pose_tampon(RP.fente(), q*xa+u, 126, 0, 2)]
        L += tour_(q*Lb, -r*.4, r, 224, cordons=(58, 152), couronne=10, larg=13)+oeuf_(q*Lb, -r*.4, 225, r-1, 82)+tour_(q*(Lb-6), -D+12, r-6, 272, cordons=(190,), couronne=10)+oeuf_(q*(Lb-6), -D+12, 273, r-7, 68)
    A_, peint3 = armurerie_(-500, -96); L += A_+pont(-428, -Lb-r+6, -74, 44, 92)+galerie_(-420, -Lb+2, -80, 32, 92, vu=(-412, -Lb-r))
    Lw, zw, ya, Da = 440, 152, 44, 158; xm = (Lb+r+Lw-34)/2; L += bloc(Lb-10, Lw, -Da, -ya, zw, pied=10, merlons=((Lb+r+8, Lw-34),)); L += pose_tampon(RP.arche(88, 97, 'paie', None, k=.42), xm, 0, -ya, 5)
    a, b = Lb+30, Lw-26; L += [mur(a, b, -ya-Da+60, -ya-22, zw, zw+22)]+vert(a, b, Da-60, zw+22, -ya-22, 1.08)+cheminee(b-34, -ya-52, zw+22, zw+104, 'plaines', 3)
    r3 = 32; xr, yr = Lw, -ya-6; L += tour_(xr, yr, r3, 186, cordons=(96,), couronne=0)+[RP.lisere(xr, yr, 185, r3+1.6), tour(xr, yr, 186, 192, ((186, r3), (192, r3+4)), C_, 'briques', h=6, r=r3+3, g=groupe(), dt=1), tour(xr, yr, 192, 226, ((192, r3+3), (226, r3+3)), CREPI, 'uni', g=groupe(), dt=0)]+cone(xr, yr, r3+3, 226, 88)[:-1]
    yb = -112; zs = z+14; Lp, Dh = CORPS[3]['Lp'], CORPS[3]['D']; L += [pave(-Lp-3, Lp+3, yb-Dh-4, yb+9, z, zs, C_, 'maconne', h=7, g=groupe(), dt=1)]+[pave(-26, 26, yb+9, yb+9+6*(k+1), z, zs-4.6*(k+1), C_, 'maconne', h=99, g=groupe(), dt=1) for k in range(2)]
    M_, peint2 = maison_de_la_poule(zs, yb, poule); L += M_+rampe(-64, yb+9, zs, 34, 15, sol=z)
    x0, x1, y0, y1 = -Lb+r+16, Lb-r-16, yb+14, -14; herbe = [pave(x0-4, x1+4, y0-4, y1+4, z, z+2.5, C_, 'bord', g=groupe(), dt=1), pave(x0, x1, y0, y1, z+2.5, z+2.8, HERBE_, 'uni', g=groupe(), dt=-1)]
    def peint(im, ox, oy):
        polis_(im, ox, oy); jardin(im, ox, oy, x0, x1, y0, y1, z+3, poule); pose(im, RP.marches(85, 9), ox, oy+ps+6); CM.accroche(im, round(ox), round(oy+av-142), 'coffre'); CM.accroche(im, round(ox+xm), round(oy-ya-110), 'bourse'); q = FO.etendard('plaines', 72)
        for u in (-1, 1): sur_rond(im, ox, oy, u*Lb, -r*.4, r+1, 72, q)
        colombage(im, ox, oy, xr, yr, r3+3, 193, 226, postes=(-72, -23, 23, 72)); RP.sur_rond(im, ox, oy, xr, yr, r3+3, 0, 199, fenetre_bois(13, 17)); [RP.sur_rond(im, ox, oy, xr, yr, r3, 0, v, RP.fente()) for v in (47, 134)]; drapeau(im, ox, oy, xr-1, yr, 226+88+4)
        c = BR.creneaux(-m, m, 32); [drapeau(im, ox, oy, u+9, av-2, hp+10) for u in (c[0], c[-1])]
    im, ox, oy = RP.rends(L+herbe, 1240, 760, bas=90, peint=[peint, peint2, peint3]); return ombre_propre(im), ox, oy
# ─── les paliers 1 et 2 : le même trésor en plus petit ; l'or, les herses et les tours du fond ne viennent qu'au palier 3 ───
@functools.lru_cache(None)
def baie(w, h, quoi='porte', c=6):
    """une baie du palier de bois : ses deux poteaux, sa poutre ; dedans, la porte de planches et sa barre, les coffres derrière des barreaux de bois, ou le guichet"""
    W, H = w+2*c, h+c; Y, X = np.mgrid[:H, :W]; F_ = rgb(FONCE); f1, _ = VO.bois(Y*1., X*1.+.01, 3); f2, _ = VO.bois(X*1., Y*1.+.01, 5); a = np.zeros((H, W, 4), int); a[..., 3] = 255; D = (X >= c) & (X < W-c) & (Y >= c); X_, Y_ = np.mgrid[:h, :w][::-1]
    a[..., :3] = np.where((Y < c)[..., None], F_[np.clip(2+f2+(Y == 1)-(Y == c-1), 0, 4)], F_[np.clip(2+f1+((X == W-2) | (X == c-2))-((X == 1) | (X == W-c+1)), 0, 4)])
    if quoi == 'coffres': q = RP.salle_des_coffres(w, h, 0, None, Y_, X_, RP.planches(w, h, 7))
    elif quoi == 'paie': q = RP.guichet(w, h, 0, None, Y_, X_)
    else:
        q = RP.planches(w, h, 8, 4); q[:, w//2-1:w//2+1] = 0 if h > 30 else q[:, w//2-1:w//2+1]
        for y in (round(h*.2), round(h*.8)) if h > 30 else (): q[y-4:y+4] = 0; q[y-3:y+3] = F_[2]; q[y-3] = F_[4]; q[y+2] = F_[1]
        y = round(h*.5); u = slice(w//2-round(w*.36), w//2+round(w*.36))
        if w > 40: q[y-5:y+5, u] = 0; q[y-4:y+4, u.start+1:u.stop-1] = rgb(CHENE)[2]; q[y-4:y-2, u.start+1:u.stop-1] = rgb(CHENE)[4]; q[y+2:y+4, u.start+1:u.stop-1] = rgb(CHENE)[1]      # la barre, dans ses deux crochets
        for x in (u.start+5, u.stop-11) if w > 40 else (): q[y-7:y+7, x:x+6] = 0; q[y-6:y+6, x+1:x+5] = F_[2]; q[y-6:y+6, x+4] = F_[3]
    q[:3] *= .5; q[3:7] *= .75; q[:, :2] *= .7
    if quoi == 'coffres':
        B_ = rgb(CHENE)      # chaque serrure se voit entre deux barreaux
        for i in (-2, -1, 0, 1, 2): x = w//2+i*14; q[:, x-2:x+3] = 0; q[:, x-1] = B_[2]; q[:, x] = B_[3]; q[:, x+1] = B_[4]
        for y in (6, h-29): q[y-3:y+4] = 0; q[y-2:y+3] = F_[2]; q[y-2] = F_[4]; q[y+2] = F_[1]
    a[D, :3] = q.reshape(-1, 3); a[c-1, c-1:W-c+1, :3] = 0; a[c-1:, (c-1, W-c), :3] = 0; return np.clip(a, 0, 255).astype(np.uint8)
def maison_basse(palier, zs, yb, poule):
    """la maison de la poule aux paliers 1 (de planches) et 2 (de brique, le pignon de bois) : la même que tout en haut, sans pointes de pierre"""
    w, D, h, p, Lp = (CORPS[palier][k] for k in ('w', 'D', 'h', 'p', 'Lp')); s = zs+h+p*w; b0 = couvert('plaines')['b']+1; bois_ = palier == 1; c_ = boise if bois_ else (lambda a: a); k = .62; hp = h*.49; zt = zs+hp+k*(Lp+2-w)
    L = pans(-w, w, yb-D, yb, zs, zs+h) if bois_ else [mur(-w, w, yb-D, yb, zs, zs+h)]+chaine(-w, w, yb, zs, zs+h-4)+[pave(-w-1, w+1, yb, yb+3, zs+h-4, zs+h+3, C_, 'maconne', h=7, g=groupe(), dt=1)]
    L += [taille([(p, 0, 1, s), (-p, 0, 1, s), (0, 1, 0, yb), (0, -1, 0, -yb+4), (0, 0, -1, -zs-h)], CHENE, 'bois', groupe(), dt=1, axe=(0, 0, 1), lame=7)]+usage('roi')(pignon)(-w, w, D, zs+h, 'plaines', yb, p=p, e=9, dx=9, mur=False, stade=palier)+lanternon(0, yb-D*.52, s+5)
    L += [taille([(p, 0, 1, s+b0+1), (-p, 0, 1, s+b0+1), (-q*p, 0, -1, -s+b0+1), (0, 1, 0, yb+10), (0, -1, 0, -yb-6), (q, 0, 0, w+10), (-q, 0, 0, 0)], FONCE, 'uni', groupe(), dt=1) for q in (-1, 1)]
    for q in (-1, 1):
        a, b = sorted((q*w, q*(Lp-4))); P_ = [(q*k, 0, 1, zt+k*w), (0, 1, 0, yb-10), (0, -1, 0, -yb+14), (0, 0, -1, -zs-hp), (q, 0, 0, Lp-4), (-q, 0, 0, -w)]
        L += [pave(a, b, yb-D+14, yb-10, zs, zs+hp, CHENE, 'bois', axe='z', lame=7, g=groupe(), dt=1), taille(P_, CHENE, 'bois', groupe(), axe=(0, 0, 1), lame=7, dt=1)] if bois_ else [mur(a, b, yb-D+14, yb-10, zs, zs+hp), taille(P_, S_, 'maconne', groupe(), dt=1), pave(a-1, b+1, yb-D+14, yb-7.6, zs, zs+7, C_, 'maconne', h=7, g=groupe(), dt=1)]
        L += [pan(q, w, Lp+4, yb-D+8, yb-4, zt, k)]+pose_tampon(c_(hublot()), q*(w+23), zs+(6 if bois_ else 8), yb-10)+M.lanterne(q*(31 if bois_ else 36), yb, zs+22)
    L += (pose_tampon(baie(34, 38), 0, zs, yb+1, 3)+pose_tampon(baie(16, 20), -53, zs, yb+1, 3) if bois_ else pose_tampon(RP.arche(38, 42, herse=None), 0, zs, yb, 3)+pose_tampon(RP.arche(16, 20, 'planches', None, ep=5), -55, zs, yb, 3))+pose_tampon(fenetre_oeuf(*((44, 54) if bois_ else (48, 60)), cadre=7, poule=poule, bois=bois_), 0, zs+h-1, yb, 5)
    def peint(im, ox, oy): import moulin_pont as MP; MP.poule(im, ox, round(oy+yb-D*.52-s-5-17-3-22))
    return L, peint
def cour_haute(x0, x1, y0, y1, z, m): return [pave(x0-4, x1+4, y0-4, y1+4, z, z+2.5, m, 'bord' if m is C_ else 'uni', g=groupe(), dt=1), pave(x0, x1, y0, y1, z+2.5, z+2.8, HERBE_, 'uni', g=groupe(), dt=-1)]
def tresor2(poule=True):
    """palier 2, la pierre et le bois : la chambre forte de brique et ses deux tours, l'armurerie au bout d'une galerie sur pieux, le guichet sous un étage de bois"""
    OEUFS_.clear(); Lb, z, D, r = 188, 122, 200, 28; m, hp, av, zp = 62, 158, 20, 16
    L = bloc(-Lb, Lb, -D, 0, z, pied=16, merlons=((-Lb+r+2, -m), (m, Lb-r-2)))+bloc(-m, m, 0, av, hp, pied=16, dep=0)+pose_tampon(RP.arche(70, 74, herse=None), 0, zp, av, 5); PORTES.append((-35, round(av-zp-74), 35, round(av-zp)+2, True))
    ps = av+34; L += [pave(-44, 44, av, ps-9, 0, zp, C_, 'maconne', h=99, g=groupe(), dt=1)]; xa = (m+Lb-r)/2
    for q in (-1, 1): L += RP.contrefort(q*(m-7.5), av, hp-26, S_, C_, l=15, e=7)+pose_tampon(RP.arche(66, 62, 'coffres', 'basse', rails=(63, 33, 6)), q*xa, 24, 1, 4)+tour_(q*Lb, -r*.4, r, 172, cordons=(40, 118), couronne=9, larg=13, dore=False)+oeuf_(q*Lb, -r*.4, 173, r-1, 68)
    # à droite, le guichet, et l'étage de bois au-dessus
    a, b, ya, Da, za = Lb+r+8, 382, 40, 112, 114; xm = (a+b)/2-1; L += bloc(Lb-10, b, -ya-Da, -ya, za, pied=10, merlons=())+pose_tampon(RP.arche(88, 97, 'paie', None, k=.42), xm, 0, -ya, 5)+etage_bois(a-4, b, -ya, Da-8, za, 46, 30, fen=(0, 1, 3, 4), croix=False, libre=(a+4, b-6))+vert(a-10, b+6, Da+2, za+46, -ya+4, 1.05)
    # à gauche, l'armurerie : une tour carrée, son étage de bois, son toit en flèche
    x0, x1, y, Dg, zb = -474, -338, -46, 78, 128; xg = (x0+x1)/2; L += bloc(x0, x1, y-Dg, y, zb, pied=10, merlons=())+pose_tampon(RP.arche(62, 66, herse=None), xg, 0, y, 5)+etage_bois(x0-3, x1+3, y+1, Dg+2, zb, 56, 28, fen=(0, 2, 4), libre=(x0+4, x1-4)); [L.extend(RP.contrefort(xg+q*59.5, y, zb-22, S_, C_)) for q in (-1, 1)]; PORTES.append((round(xg-31), round(y-66), round(xg+31), round(y)+2, True))
    F_, aretes = fleche(x0-3, x1+3, y-Dg-1, y+6, zb+58, 2.); L += F_
    zg, yg = 74, -78; g1 = -Lb-r+8; L += [pave(x1-2, g1, yg-34, yg+3, zg-7, zg, FONCE, 'bois', long=60, g=groupe(), dt=1)]+galerie_(x1-2, g1, yg, 32, zg, 32, vu=(x1+4, -Lb-r-7))
    for x in (x1+26, -Lb-r-28): L += [pave(x-6, x+6, yg-30, yg, 0, zg-7, C_, 'maconne', h=9, l=24, g=groupe(), dt=1), pave(x-9, x+9, yg-32, yg+2, 0, 10, C_, 'maconne', h=10, l=25, g=groupe(), dt=1)]
    yb = -98; zs = z+12; Lp, Dh = CORPS[2]['Lp'], CORPS[2]['D']; L += [pave(-Lp-3, Lp+3, yb-Dh-4, yb+9, z, zs, C_, 'maconne', h=6, g=groupe(), dt=1)]+[pave(-24, 24, yb+9, yb+9+6*(k+1), z, zs-4*(k+1), C_, 'maconne', h=99, g=groupe(), dt=1) for k in range(2)]
    M_, peint2 = maison_basse(2, zs, yb, poule); x2, x3, y2, y3 = -Lb+r+12, Lb-r-12, yb+14, -14; L += M_+rampe(-55, yb+9, zs, 30, 15, sol=z)+cour_haute(x2, x3, y2, y3, z, C_)
    def peint(im, ox, oy):
        polis_(im, ox, oy); jardin(im, ox, oy, x2, x3, y2, y3, z+3, poule, 46, 2); pose(im, RP.marches(71, 6), ox, oy+ps+4); CM.accroche(im, round(ox), round(oy+av-112), 'coffre'); CM.accroche(im, round(ox+xm), round(oy-ya+5-za-5), 'bourse'); CM.accroche(im, round(ox+xg), round(oy+y-81), 'epee'); aretes(im, ox, oy); q = FO.etendard('plaines', 60)
        for u in (-1, 1): sur_rond(im, ox, oy, u*Lb, -r*.4, r+1, 50, q)
    im, ox, oy = RP.rends(L, 1060, 660, bas=80, peint=[peint, peint2]); return ombre_propre(im), ox, oy
def tresor1(poule=True):
    """palier 1, le bois : un fort de troncs dressés, ses deux tours de rondins ; à gauche les armes sous leur poste de guet, à droite le guichet"""
    Lb, z, D, r = 162, 80, 178, 23; m = 50; xa = (m+Lb-r)/2-1; av = 14; hp = 123
    L = [pave(-Lb, Lb, -D, -6, 0, z, FONCE, 'uni', g=groupe(), dt=0), pave(-Lb+3, Lb-3, -D+4, -5, z, z+.4, SOL, 'bois', lame=8, long=52, g=groupe(), dt=0)]+palis(-Lb+r, Lb-r, 0, 0, z+12, trous=[(-m-2, m+2)], liens=(.1, .87))+palis(-Lb-2, Lb+2, -D, z-4, z+20, liens=())+[tronc(q*(Lb-3), -D+9+k*9.5, z-16, z+20+(k % 3 == 1)*2, 6, dt=k % 2) for q in (-1, 1) for k in range(16)]      # les pieux serrés du poste de guet font tout le tour de la cour (R, 30/12) ; le pont arrive dessous
    L += pans(-m, m, -4, av, 0, hp)+[tronc(q*m, av-1, 0, hp+6, 8, FONCE, 0) for q in (-1, 1)]+[rondin(-m-13, m+13, av+1, hp+4, 7, CHENE, 'bois', g=groupe(), dt=1)]
    L += [pave(-m+14, m-14, av, av+8*(k+1), 0, 10-5*k, CHENE, 'bois', long=44, g=groupe(), dt=1) for k in range(2)]+pose_tampon(baie(54, 56), 0, 10, av+2, 4); PORTES.append((-27, av-66, 27, av-8, True))
    for q in (-1, 1): L += pose_tampon(baie(62, 54, 'coffres'), q*xa, 14, 8, 5)+tour_rondins(q*Lb, -r*.4, r, 118)
    a, b, y, Da, za = Lb+r-4, Lb+r+136, -34, 84, 152; yp = y; xm = (a+b)/2+4; L += pans(a, b, y-Da, y, 0, za)+pose_tampon(baie(98, 92, 'paie', 7), xm, 0, y+2, 4)+vert(a-7, b+7, Da+4, za, y+8, .95)+[q for s in (-1, 1) for q in nichoir(xm+s*32, y-20, za+28*.95, 12, 24)]
    x0, x1, y, Da, za = -372, -250, -40, 74, 110; xg = (x0+x1)/2; L += pans(x0, x1, y-Da, y, 0, za)+pose_tampon(baie(50, 56), xg, 0, y+2, 4)+[pave(x0-9, x1+9, y-Da-6, y+11, za, za+6, CHENE, 'bois', long=60, g=groupe(), dt=1)]; PORTES.append((round(xg-25), round(y-56), round(xg+25), round(y)+2, True))
    L += palis(x0-8, x1+8, y+7, za+6, za+28, 5, liens=(.5,))+palis(x0-8, x1+8, y-Da-4, za+6, za+28, 5, liens=())+[tronc(x, y+7-k*9.5, za+6, za+28+(k % 2)*2, 5, dt=k % 2) for x in (x0-7, x1+7) for k in range(1, 9)]
    a2, b2, y2, D2, z2 = x0+10, x1-10, y-10, Da-18, za+66; L += pans(a2, b2, y2-D2, y2, za+6, z2); F_, aretes = fleche(a2, b2, y2-D2, y2, z2, 1.9, 9); L += F_+[t for q in (-33, 0, 33) for t in pose_tampon(fenetre_bois(), xg+q, za+35, y2, 2.4)]
    zg = 60; yg = -72; X0, X1 = x1+2, -Lb+4; L += [pave(X0, X1, yg-26, yg, zg-5, zg, CHENE, 'bois', axe='z', lame=8, g=groupe(), dt=1), rondin(X0, X1, yg+1, zg-8, 4, FONCE, 'bois', g=groupe(), dt=1), rondin(X0, X1, yg, zg+17, 2.4, CHENE, 'bois', g=groupe(), dt=1), rondin(X0, X1, yg-26, zg+17, 2.4, CHENE, 'bois', g=groupe(), dt=1)]+[tronc(x, v, 0, zg+20, 4.6, FONCE, 0) for v in (yg-26, yg) for x in (X0+16, -Lb-r-14)]
    yb = -92; zs = z+8; Lp, Dh = CORPS[1]['Lp'], CORPS[1]['D']; L += [pave(-Lp-3, Lp+3, yb-Dh+6, yb+8, z, zs, CHENE, 'bois', long=70, g=groupe(), dt=1), pave(-22, 22, yb+8, yb+15, z, zs-4, CHENE, 'bois', long=30, g=groupe(), dt=1)]
    M_, peint2 = maison_basse(1, zs, yb, poule); x2, x3, y3, y4 = -Lb+r+12, Lb-r-12, yb+14, -14; L += M_+rampe(-50, yb+9, zs, 26, 15, sol=z)+cour_haute(x2, x3, y3, y4, z, BLOND)
    def peint(im, ox, oy):
        jardin(im, ox, oy, x2, x3, y3, y4, z+3, poule, 30, 1); CM.accroche(im, round(ox), round(oy+av-78), 'coffre'); CM.accroche(im, round(ox+xg), round(oy+y-66), 'epee'); CM.accroche(im, round(ox+xm), round(oy+yp-101), 'bourse'); aretes(im, ox, oy); q = FO.etendard('plaines', 52)
        for u in (-1, 1): sur_rond(im, ox, oy, u*Lb, -r*.4, r+5, 34, q)
    im, ox, oy = RP.rends(L, 860, 580, bas=70, peint=[peint, peint2]); return ombre_propre(im), ox, oy
