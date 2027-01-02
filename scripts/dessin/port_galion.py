"""Le palais du port (R, 2/1/2027, 02:48 : « cherche ce qui a déjà été fait et approuvé » ; la roue : « faut que ce soit mieux intégré, plus joli »).
Un grand bateau de profil, la proue à gauche, dont le château sort de la coque : les tours, la nef, les murs, les toits et les fenêtres sont ceux de la cathédrale et du château des montagnes, aux couleurs du port (`port_pieces`) ;
les chambres sont celles du dortoir des plaines. Neuf : la coque et la roue, logée dans la poupe entre deux tours. Repère : x = 0 au milieu de la nef, z = 0 à l'eau. python3 port_galion.py <png>"""
import sys; sys.dont_write_bytecode = True
import math, numpy as np
from PIL import Image, ImageDraw
import port_pieces as PP, galion as G, rempart as RP, copies_mur as CM, fort as FO
from navires_port import P_, gens, montre, TOUT, lustre
from flottants import *
from port_cachot import FE
from facades import taille, pave, groupe
T, Q = PP.T, PP.Q; CH = T.CH; D3 = PP.charge('dortoir3', 'plaines'); DO = D3.DO
W, H, OX, OY = 1560, 1000, 800, 880
HB = np.array([(46, 24, 14), (78, 44, 22), (108, 64, 32), (138, 86, 44), (168, 112, 62), (196, 140, 84)])
Xg = np.arange(W)-OX; PT = 136      # la hauteur du pont au milieu
def haut(x): x = np.asarray(x, float); return PT+78*np.clip((-330-x)/260, 0, 1.2)**1.6+52*np.clip((x-380)/300, 0, 1.2)**1.5
def quille(x): x = np.asarray(x, float); return 222*np.clip((-430-x)/168, 0, 1.3)**2.2+150*np.clip((x-600)/104, 0, 1.3)**2.6
def sec(L):
    """sans les descentes de gouttière : elles pendaient dans le vide, sur le pont"""
    return [q for q in CH.dorer(L) if not (q['m'] is T.FER and q['f'] == 'pave')]
def etale(P): return np.array(P, float)[:, :3]
def bruit1(a, b=0): return np.abs(np.sin(a*12.9898+b*78.233)*43758.5453) % 1
def coque():
    """la coque : des virures qui suivent la courbe du pont et se resserrent à l'étrave, chaque planche a son ton ; la ceinture de fer à l'eau, la lisse violette et or"""
    a = np.zeros((H, W, 4), np.uint8); Y, X = np.mgrid[:H, :W]; x = X-OX; z = OY-1-Y; t = haut(x); b = quille(x); m = (z >= b) & (z < t) & (x < 676); n = 13
    v = np.clip((z-b)/np.maximum(t-b, 1), 0, .999)*n; s = v.astype(int); f = (v-s)*(t-b)/n; L = 92; u = x+1000+s*37+(bruit1(s)*60); k = (u//L).astype(int); j = u % L
    r = bruit1(k, s); ton = np.where(r < .22, 1, np.where(r > .74, 3, 2)); g = bruit1((u//13).astype(int), (z*1.0//3)+s*5); ton = np.where((g > .9) & (f > 2), ton-1, ton); ton = np.where(f >= (t-b)/n-1.6, ton+1, ton); ton = np.where(f < 1.3, 0, ton); ton = np.where(j < 1, 0, ton)
    c = HB[np.clip(ton, 0, 5)].astype(float); tourne = np.clip(np.floor((-330-x+bruit1(s, 7)*40)/34)+1, 0, 5)*.075+np.clip(np.floor((x-600+bruit1(s, 9)*16)/22)+1, 0, 4)*.05; c *= (1-tourne)[..., None]      # l'étrave et la poupe tournent vers l'ombre, planche par planche
    ombre = z > t-26; c[ombre] *= .8      # l'ombre du bastingage
    for q in (0, 1): c[(np.abs(j-4) < .6) & (np.abs(f-(3.5+3*q)) < .6) & (ton > 0)] = HB[0]
    # la ceinture de fer, ses tôles et ses rivets
    fe = etale(FE); ef = z-b < 24; pl = ((x+1000)//74).astype(int); w_ = (x+1000) % 74; tf = np.where(bruit1(pl, 3) > .55, 2, 1); cf = fe[tf]*.82; cf[(z-b > 20)] = fe[4]*.9; cf[(z-b) < 4] = fe[0]; cf[w_ < 1] = fe[0]*.5; cf[(w_ == 1)] = fe[3]*.9
    riv = (np.abs((w_ % 18)-9) < 1.1) & (np.abs(z-b-14) < 1.1); cf[riv] = fe[4]; cf[np.roll(np.roll(riv, 1, 0), -1, 1) & ~riv] = fe[0]; c = np.where(ef[..., None], cf*(1-tourne)[..., None], c); noir = ef & (z-b > 22.6)
    # la lisse violette entre deux filets d'or
    o = etale(OR_); vi = etale(VI); zl = t-34
    for z0, z1, P in ((zl, zl+3, o), (zl+4, zl+15, vi), (zl+16, zl+19, o)):
        q = (z >= z0) & (z < z1) & ~ef; c[q] = P[np.where(z >= z1-1, 4, np.where(z < z0+1, 1, 3 if P is o else 2))][q]*(1-tourne*.8)[..., None][q]
    noir |= ((np.abs(z-zl+.5) < .5) | (np.abs(z-zl-19.5) < .5) | (np.abs(z-zl-3.5) < .5) | (np.abs(z-zl-15.5) < .5)) & ~ef
    a[m, :3] = np.clip(c[m], 0, 255); a[m, 3] = 255; a[noir & m, :3] = 0
    bd = autour(m); a[bd] = (0, 0, 0, 255); return Image.fromarray(a), m
def recul(x): x = np.asarray(x, float); return np.where(x < -330, 74*np.sqrt(np.clip(1-((-330-x)/262)**2, 0, 1)), 74.)
def pont():
    """le pont, vu de trois quarts : des planches claires, le bastingage du fond"""
    a = np.zeros((H, W, 4), np.uint8); Y, X = np.mgrid[:H, :W]; x = X-OX; z = OY-1-Y; t = haut(x); d = recul(x); m = (z >= t) & (z < t+d) & (x > -594) & (x < 640); P = etale(PONT); q = ((z-t)//8).astype(int); u = x+900+q*41; k = (u//78).astype(int)
    ton = np.where((z-t) % 8 < 1, 1, np.where(u % 78 < 1, 1, np.where(bruit1(k, q) < .3, 2, 3))); a[m, :3] = P[np.clip(ton, 0, len(P)-1)][m]; a[m, 3] = 255; h = (z >= t+d) & (z < t+d+15) & (x > -594) & (x < -300)
    f = z-t-d; a[h, :3] = HB[np.where(f > 10, 4, np.where(f < 1, 0, np.where(f > 9, 0, 2)))][h]; a[h, 3] = 255; a[autour(h | m)] = (0, 0, 0, 255); return Image.fromarray(a)
def rambarde(x0, x1, h=16):
    """le bastingage de devant : des balustres de bois tournés entre une main courante et une lisse dorée ; on voit le pont au travers"""
    a = np.zeros((H, W, 4), np.uint8); Y, X = np.mgrid[:H, :W]; x = X-OX; z = OY-1-Y-np.round(haut(x)); i = np.abs((x+900) % 10-4); m = (x >= x0) & (x < x1); g = (x+900) % 10-4; o = etale(OR_)
    l = np.where((z > 4) & (z < 9), 2.5, 1.5); ba = m & (z >= 3) & (z < h-4) & (i < l); noir = m & (z >= 3) & (z < h-4) & (i < l+1) & ~ba; mc = m & (z >= h-3) & (z < h+1); pi = m & (z >= -2) & (z < 2); tr = m & ((z == 2) | (z == -3) | (z == h-4) | (z == h+1))
    for q, c in ((noir | tr, np.zeros(3)), (ba, HB[3]), (ba & (g > 0), HB[4]), (ba & (g < -.5), HB[2]), (mc, HB[4]), (mc & (z == h), HB[5]), (mc & (z == h-3), HB[2]), (pi, o[3]), (pi & (z == 1), o[4]), (pi & (z == -2), o[1])): a[q] = (*map(int, c), 255)
    return Image.fromarray(a)
def roue(r=86, n=16):
    """la roue : deux jantes de chêne cerclées de fer, l'une derrière l'autre, les aubes en planches qui les joignent, huit rayons, un moyeu de fer au vison d'or"""
    N = 2*r+60; c = N//2; a = np.zeros((N, N, 4), np.uint8); Y, X = np.mgrid[:N, :N]; fe = etale(FE); o = etale(OR_)
    def met(m, col): a[m, :3] = np.clip(col[m] if col.ndim == 3 else col, 0, 255); a[m, 3] = 255
    def cercle(dx, dy, f):
        u = X-c-dx+.5; v = Y-c-dy+.5; d = np.hypot(u, v); an = np.degrees(np.arctan2(v, u)) % 360; lum = np.where(u-v > r*.5, 1, np.where(u-v < -r*.7, -1, 0))
        for i in range(8):      # les rayons
            w = math.radians(i*45+8); q = np.abs(u*math.sin(w)-v*math.cos(w)); l = u*math.cos(w)+v*math.sin(w); k = u*math.sin(w)-v*math.cos(w); m = (q < 5) & (l > 10) & (l < r-24); met((q < 6) & (l > 10) & (l < r-24), np.zeros(3)); met(m, HB[np.where(k > 2, 1, np.where(k < -1, 4, 3))]*f); met(m & ((l//17).astype(int) % 3 == 0) & (np.abs(k) < 1), HB[2]*f)
        for r0, r1 in ((r*.5-9, r*.5-2), (r-30, r-18)):      # les jantes, en morceaux assemblés
            m = (d >= r0) & (d < r1); met((d >= r0-1) & (d < r1+1), np.zeros(3)); seg = (an//30).astype(int); t = np.where(bruit1(seg, r0) > .5, 3, 2)+lum; t = np.where(d > r1-2, t+1, np.where(d < r0+2, t-1, t)); t = np.where((an % 30)*np.pi/180*d < 1, 0, t); met(m, HB[np.clip(t, 0, 5)]*f)
            if r1 > r*.7 and f == 1: b = m & (np.abs(an % 30-15)*np.pi/180*d < 4); met(b, fe[np.clip(np.where(d > r1-3, 4, 2)+lum*0, 0, 4)]*f); met(m & (np.abs(np.abs(an % 30-15)*np.pi/180*d-4.5) < .6), np.zeros(3))
    dx, dy = 0, -15; cercle(dx, dy, .42)
    for i in sorted(range(n), key=lambda i: math.sin(math.radians(i*360/n))):      # les aubes : une planche large entre les deux jantes
        w = math.radians(i*360/n+4); p = [(c+e*math.cos(w)+q[0], c+e*math.sin(w)+q[1]) for e, q in ((r-26, (dx, dy)), (r, (dx, dy)), (r, (0, 3)), (r-26, (0, 3)))]; im = Image.fromarray(a); d = ImageDraw.Draw(im); lu = .5+.5*abs(math.sin(w+.6)); t = HB[2]*(.55+.5*lu)
        d.polygon(p, fill=(*map(int, t), 255), outline=(0, 0, 0, 255)); q = [((p[0][0]+p[3][0]*0+p[1][0])/2, (p[0][1]+p[1][1])/2), ((p[3][0]+p[2][0])/2, (p[3][1]+p[2][1])/2)]; d.line(q, fill=(*map(int, t*.6), 255)); d.line((p[2], p[3]), fill=(*map(int, HB[5]), 255), width=2); a = np.array(im)
    cercle(0, 0, 1.); u = X-c+.5; v = Y-c+.5; d = np.hypot(u, v); met(d < 21, np.zeros(3)); met(d < 20, fe[np.where(u-v > 12, 4, np.where(u-v < -12, 1, 2))]); met((d < 14.5), np.zeros(3)); met(d < 13.5, etale(VI)[np.where(u-v < -8, 1, 2)])
    for i in range(8): q = math.radians(i*45+22); h = np.hypot(u-17*math.cos(q), v-17*math.sin(q)) < 1.3; met(h, o[4])
    import dehors as DH; b = a.astype(int); DH.sigle(b, c, c-7, 'port'); return np.clip(b, 0, 255).astype(np.uint8), c
ZR = 78      # l'axe de la roue
def chambre_roue(w=106, h=218, D=74):
    """la chambre de la roue : une façade du château (`trone.porte`) dont le grand arc s'ouvre sur la roue ; derrière elle, le mur du fond, dans l'ombre ; l'eau au pied"""
    R_, c = roue()
    def fond(W_, H_, ay, arc, Y, X):
        z = H_-1-Y; f = RP.mur_sombre(W_, H_) if hasattr(RP, 'mur_sombre') else None; S = etale(T.SOMBRE); k = (z//9).astype(int); u = X+k*11; t = np.where((z % 9 < 1) | (u % 22 < 1), 0, np.where(bruit1((u//22).astype(int), k) > .6, 2, 1)); a = S[t]*.5; a = np.where((Y-arc < 22)[..., None], a*.7, a)
        cy = H_-1-ZR-c; cx = W_//2-c; q = np.zeros((H_, W_, 4)); y0, x0 = max(0, cy), max(0, cx); y1, x1 = min(H_, cy+R_.shape[0]), min(W_, cx+R_.shape[1]); q[y0:y1, x0:x1] = R_[y0-cy:y1-cy, x0-cx:x1-cx]; m = q[..., 3] > 0; om = np.roll(np.roll(m, 10, 0), -8, 1) & ~m; a[om] *= .7; a = np.where(m[..., None], q[..., :3], a)
        ow = (Y-arc < 9); a[ow] *= .55; P = np.array([(18, 74, 108), (30, 98, 136), (44, 122, 158), (120, 196, 214)], float); e = z < 17; br = T.R_.bruit(5, W_, H_, 9); t = np.where((br+(z < 9)*.1) > .2, 2, 1); t = np.where(z == 16, 3, t); a[e] = P[t][e]
        dans = (np.abs(X-W_/2+.5) < 88) & (Y >= arc); I = np.dstack([a, np.where(dans, 255, 0)]).clip(0, 255).astype(np.uint8); I = Image.fromarray(I); c_ = W_//2
        for k, (x0, z0, x1, w0) in enumerate(((c_+80, 62, 82, 2), (c_+66, 37, 68, 2))): T.filet(I, [(x0, H_-z0), (c_+x1, H_-13)], w0, w0+2, k, False)      # l'eau que les aubes remontent retombe
        for x, l, k in ((-52, 34, 1), (-14, 44, 2), (30, 40, 3), (68, 30, 4)): T.ecume(I, c_+x, H_-14, l, k)
        return np.array(I)[..., :3].astype(float)
    RP.FONDS['roue_port'] = fond; a, b = -w, w; p = .8; s = h+p*w; g_ = groupe(); arc = RP.arche(176, 176, 'roue_port', None, 'port', ep=12, k=.9)
    L = [T.mur(a, b, -D, 0, 0, h, g=g_), pave(a-1.6, b+1.6, -D, 3, 0, 14, T.CREME, 'maconne', h=14, l=25, g=groupe(), dt=0)]+T.chaine(a, b, 0, 14, h)+[taille([(p, 0, 1, s), (-p, 0, 1, s), (0, 1, 0, 0), (0, -1, 0, 4), (0, 0, -1, -h)], T.SOMBRE, 'maconne', g_, dt=1, h=7, l=19, x0=a)]+sec(T.pignon(a, b, D, h, 'roi_p', 0, p=p, e=8, dx=8, mur=False, stade=3))+CH.boule(0, 4, s+14)
    return L+T.pose_tampon(arc, 0, 0, 0, 4)+T.pose_tampon(CH.sceau(), 0, 226, 0, 5)
def lucarne(x, z, y, w=14, h=23):
    """la lucarne du château, son pignon aux tuiles du port, allumée"""
    return [pave(x-w, x+w, y-26, y, z-8, z+h, T.CHENE, 'uni', g=groupe(), dt=0)]+sec(T.pignon(x-w, x+w, 28, z+h, 'roi_p', y+2, p=1., e=3, dx=4, mur=False, stade=3))+[taille([(1, 0, 1, z+h+w+x), (-1, 0, 1, z+h+w-x), (0, 1, 0, y), (0, -1, 0, -y+2), (0, 0, -1, -z-h)], T.CHENE, 'uni', groupe(), dt=1)]+T.pose_tampon(T.MR.fenetre_bois(15, 19), x, z-3, y, 2)
def ailes(w, n, D=60, hb=54, he=38, pierre=True):
    """un corps de logis : en bas les grandes fenêtres du dortoir des plaines, au-dessus les chambres en pans de bois et leur galerie, un toit d'écailles"""
    L = D3.bloc(-w, w, -D, 0, hb, pied=8, merlons=(), dep=0); k = max(1, round(2*w/66))
    for i in range(k): L += T.pose_tampon(RP.arche(36, 32, 'vitrail', None, 'port', ep=6), -w+(i+.5)*2*w/k, 7, 0, 3)
    c = [(13, '\\'), (26, 'f'), (18, 'x'), (26, 'f'), (18, 'x'), (26, 'f'), (18, 'x'), (26, 'f'), (13, '/')]
    for i in range(n): z = hb+i*he; L += DO.etage(-w, w, 0, D, z, he, c, haut=-6*(i == n-1))+(DO.balcon(-w, w, 2, z+2, 10) if i == 0 else [])
    L += sec(T.toit(-w-2, w+2, D+10, hb+n*he, 'roi_p', 8, p=1., stade=3)); zt = hb+n*he
    for x in (-w*.5, w*.5): L += lucarne(x, zt+10, 6)
    return L
def nef(w=80, h=152, D=150):
    """la salle du trône : la nef de la cathédrale, sa grande rosace aux couleurs du port ; elle se dresse sur le pont, au-dessus de l'entrée"""
    p = 1.1; z = h+p*w; g_ = groupe(); L = [T.mur(-w, w, -D, 0, 0, h, g=g_)]+T.chaine(-w, w, 0, 0, h)+[taille([(p, 0, 1, z), (-p, 0, 1, z), (0, 1, 0, 0), (0, -1, 0, 4), (0, 0, -1, -h)], T.SOMBRE, 'maconne', g_, dt=1, h=7, l=19, x0=-w)]
    return L+sec(T.pignon(-w, w, D, h, 'roi_p', 0, p=p, e=8, dx=4, mur=False, stade=3))+CH.boule(0, 4, z+14)+T.pose_tampon(rosace_port(), 0, 52, 0, 4)+T.pose_tampon(RP.arche(30, 36, 'vantaux', None, 'port', ep=7), 0, 0, 0, 3)+T.pose_tampon(CH.sceau(), 0, 172, 0, 5)
def rosace_port():
    """la rosace de la cathédrale ; son rouge devient le violet du port, son bleu le cyan"""
    a = Q.rosace().copy()
    for c, n in zip(((206, 52, 44), (250, 120, 84), (58, 104, 196), (120, 176, 240)), ((120, 72, 196), (176, 136, 244), (28, 148, 164), (124, 220, 220))): a[(a[..., :3] == c).all(-1), :3] = n
    return a
def salle(w, D=60):
    """la salle du conseil : un mur de pierre, de hautes verrières, son toit d'écailles"""
    h = 112; L = [T.mur(-w, w, -D, 0, 0, h)]+T.chaine(-w, w, 0, 0, h)+[pave(-w, w, 0, 2, h-14, h-8, T.CREME, 'maconne', h=6, l=23, g=groupe(), dt=1)]; n = max(2, round(2*w/40))
    for i in range(n): L += T.pose_tampon(T.verriere(17, 60, 5), -w+12+(i+.5)*(2*w-24)/n, 22, 0)
    return L+sec(T.toit(-w-2, w+2, D+10, h, 'roi_p', 8, p=1., stade=3))
def colle_(im, q, x, z, a=.5): q = q if isinstance(q, Image.Image) else Image.fromarray(np.asarray(q).astype(np.uint8)); im.alpha_composite(q.convert('RGBA'), (round(OX+x-q.width*a), round(OY-z-q.height)))
def ecume(im):
    """l'écume au pied de tout ce qui touche l'eau, et l'ombre du bateau"""
    a = np.array(im); pl = a[..., 3] > 0; bas = H-1-np.argmax(pl[::-1], 0)
    for x in np.nonzero(pl.any(0))[0]:
        y = bas[x]; k = (x*7+x//5) % 13
        if y < OY-60: continue
        for j, c in ((1, (190, 236, 240) if k < 8 else (120, 196, 214)), (2, (120, 196, 214) if k < 6 else None), (3, (190, 236, 240) if k in (3, 4) else None)):
            if c and y+j < H: a[y+j, x] = (*c, 255)
    im.paste(Image.fromarray(a))
def sabord():
    """une fenêtre des cales : le vitrail allumé des chambres, un cadre de chêne, un appui doré"""
    q = np.asarray(T.MR.fenetre_bois(17, 19)); h, w = q.shape[:2]; a = np.zeros((h+10, w+8, 4), np.uint8); a[:-3, 1:-1] = (0, 0, 0, 255); a[1:-4, 2:-2, :3] = HB[3]; a[1, 2:-2, :3] = HB[5]; a[1:-4, -3, :3] = HB[4]; a[1:-4, 2, :3] = HB[2]; a[4:4+h, 4:4+w] = np.where(q[..., 3:] > 0, q, a[4:4+h, 4:4+w])
    o = etale(OR_); a[-5:, :] = (0, 0, 0, 255); a[-4:-1, 1:-1, :3] = o[3]; a[-4, 1:-1, :3] = o[4]; a[-2, 1:-1, :3] = o[1]; return a
def haubans(im, x, z):
    """les haubans, du mât au bastingage, qui suit la courbe du pont"""
    d = ImageDraw.Draw(im); c = (58, 36, 20, 255); E = [(OX+x+k, OY-haut(x+k)-8) for k in (-70, -42, 42, 70)]
    for a, b in E: d.line((OX+x, OY-z, round(a), round(b)), fill=c, width=2)
    for j in range(3, 11): u = j/11; d.line([(round(OX+x+(a-OX-x)*u), round(OY-z+(b-OY+z)*u)) for a, b in E], fill=c)
def palais6():
    im = Image.new('RGBA', (W, H)); cq, mc = coque()
    def pose(r, x, z): q, a, b = r; im.alpha_composite(T.ombre_nue(q), (round(OX+x-a), round(OY-z-b)))
    rd = lambda L, w=420, h=700, peint=(): T.rend(L, w, h, peint=list(peint)); zp = PT+36      # zp : le pied des corps de logis, derrière la coursive
    def mat(x, z0, h, vs, or_=False, vison=True):
        barre(im, OX+x, OY-z0, OX+x, OY-z0-h, 15)
        for j, (w, hv, z) in enumerate(vs):
            y = OY-z; v = G.voile(w-20, hv, plis=max(5, 2*round((w-20)/80)+1)); v = G.voile_vison(v) if j == 0 and vison else v; im.alpha_composite(v, (round(OX+x-v.width/2), round(y+2))); barre(im, OX+x-w/2, y, OX+x+w/2, y, 10)
        G.F.flamme(im, round(OX+x+1), round(OY-z0-h-4), G.OR if or_ else VIOLET, 56)
    # le beaupré et sa figure, puis le pont et les mâts : ils sortent des toits
    bp = (OX-580, OY-226, OX-716, OY-286); corde(im, OX-418, OY-PT-46-400, bp[2]+8, bp[3]+2, 20); corde(im, OX-418, OY-PT-46-250, bp[2]+50, bp[3]+22, 14)
    mat(-200, 320, 430, ((236, 124, 590), (170, 92, 716)), True); mat(192, 320, 330, ((168, 92, 560),), vison=False)
    im.alpha_composite(pont()); colle_(im, P_('les caisses'), -368, PT+44); colle_(im, P_('le tonneau'), -338, PT+34)
    o = np.array(im); Y, X = np.mgrid[:H, :W]; x = X-OX; z = OY-1-Y; b_ = (o[..., 3] > 250) & (x > -330) & (x < -300) & (z < PT+76) & (z > haut(x)); o[b_, :3] = (o[b_, :3]*.68).astype(np.uint8); im = Image.fromarray(o); haubans(im, -418, PT+296); mat(-418, PT+46, 420, ((200, 118, 440), (144, 84, 572)), vison=False); d = ImageDraw.Draw(im); d.rectangle((OX-429, OY-PT-55, OX-407, OY-PT-45), fill=(0, 0, 0, 255)); d.rectangle((OX-428, OY-PT-54, OX-408, OY-PT-46), fill=(*map(int, etale(FE)[2]), 255)); d.line((OX-428, OY-PT-54, OX-408, OY-PT-54), fill=(*map(int, etale(FE)[4]), 255)); d.line((OX-428, OY-PT-46, OX-408, OY-PT-46), fill=(*map(int, etale(FE)[1]), 255))
    y56 = 56; pose(rd(T.donjon(56, 306), 300, 800, [lambda i, a, b: (T.RP.sur_rond(i, a, b, 0, 0, 56, 0, 216, T.verriere(15, 34, 5), .5), [T.sur_flanc(i, a, b, 56, s*34, 216, T.verriere(11, 30, 4)) for s in (-1, 1)], CH.gonfanon(i, a, b-306-16-118-1), CH.sur_rond(i, a, b, 0, 0, 57, 126, FO.etendard('port', 56), .5))]), 352, zp-22)
    pose(rd(ailes(112, 2), 400, 500), -190, zp); pose(rd(salle(112), 400, 500), 188, zp); pose(rd(nef(), 400, 800), 0, zp)
    pose(rd(T.ronde_(36, 236, 84), 220, 600, [T.etages(36, 236)]), 634, zp-4)
    im.alpha_composite(cq); im.alpha_composite(rambarde(400, 676))
    barre(im, *bp, 15); f = G.figure_de_proue(); im.alpha_composite(f, (bp[0]-46, bp[1]-36))
    # dans le flanc : l'entrée, et les fenêtres des cales
    for x in (-322, -262, -202, -142, 142, 202, 262, 322): colle_(im, sabord(), x, 44)
    colle_(im, RP.arche(88, 102, 'vantaux', 'haute', 'port', ep=14, k=1.), 0, 2)
    [colle_(im, FO.etendard('port', 52), x, 42) for x in (-82, 82)]
    pose(rd(chambre_roue(), 400, 700), 500, 0)
    gens(im, [(OX-250, OY-PT-22), (OX-120, OY-PT-18), (OX+44, OY-PT-20), (OX+236, OY-PT-22), (OX-470, OY-PT-52)]); im.alpha_composite(rambarde(-588, 400))
    ecume(im); return im, OX, OY
TOUT['palais'] = palais6
if __name__ == '__main__': montre('palais', sys.argv[1])
