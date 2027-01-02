"""Le palais du port (R, 2/1/2027, 03:15 : « je préférais les bateaux comme y avait avant », « les bâtiments sur un bateau ne peuvent pas être trop massifs », « le design de la roue, y a pas grand-chose d'autre à garder »).
Le grand galion de bois de `galion.profil`, son pont ouvert, ses mâts et ses voiles ; deux cabines basses en pans de bois ; la roue, prise dans la coque sous un cintre de chêne. Ni fer ni pierre sur la coque.
python3 port_galion.py <png>"""
import sys; sys.dont_write_bytecode = True
import math, numpy as np
from PIL import Image, ImageDraw
import port_pieces as PP, galion as G, rempart as RP, copies_mur as CM, fort as FO
from navires_port import P_, chaine, gens, montre, TOUT, lustre
from flottants import *
from port_cachot import FE
from facades import taille, pave, groupe, porte as porte_f
T, Q = PP.T, PP.Q; CH = T.CH; D3 = PP.charge('dortoir3', 'plaines'); DO = D3.DO
HB = np.array([(46, 24, 14), (78, 44, 22), (108, 64, 32), (138, 86, 44), (168, 112, 62), (196, 140, 84)])
def quille(x): x = np.asarray(x, float); return 222*np.clip((-430-x)/168, 0, 1.3)**2.2+150*np.clip((x-600)/104, 0, 1.3)**2.6
def sec(L):
    """sans les descentes de gouttière : elles pendaient dans le vide, sur le pont"""
    return [q for q in CH.dorer(L) if not (q['m'] is T.FER and q['f'] == 'pave')]
def etale(P): return np.array(P, float)[:, :3]
def bruit1(a, b=0): return np.abs(np.sin(a*12.9898+b*78.233)*43758.5453) % 1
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
def sabord():
    """une fenêtre des cales : le vitrail allumé des chambres, un cadre de chêne, un appui doré"""
    q = np.asarray(T.MR.fenetre_bois(17, 19)); h, w = q.shape[:2]; a = np.zeros((h+10, w+8, 4), np.uint8); a[:-3, 1:-1] = (0, 0, 0, 255); a[1:-4, 2:-2, :3] = HB[3]; a[1, 2:-2, :3] = HB[5]; a[1:-4, -3, :3] = HB[4]; a[1:-4, 2, :3] = HB[2]; a[4:4+h, 4:4+w] = np.where(q[..., 3:] > 0, q, a[4:4+h, 4:4+w])
    o = etale(OR_); a[-5:, :] = (0, 0, 0, 255); a[-4:-1, 1:-1, :3] = o[3]; a[-4, 1:-1, :3] = o[4]; a[-2, 1:-1, :3] = o[1]; return a
def cabine(w, n=1, D=56, he=44, x0=None, luc=True):
    """une cabine légère, posée sur le pont : les chambres du dortoir des plaines en pans de bois, un toit d'écailles bas, ses lucarnes"""
    k = max(1, round((2*w-20)/50)); c = [(12, '\\')]+[q for i in range(k) for q in ((26, 'f'), (18, 'x') if 2*i+2 != k else (34, '.'))][:-1]+[(12, '/')]; L = [pave(-w-2, w+2, -D, 3, 0, 6, T.FONCE, 'bois', long=60, g=groupe(), dt=1)]
    for i in range(n): L += DO.etage(-w, w, 0, D, 6+i*he, he, c)
    L += porte_f(0, w=20, h=32, stade=1, z=6)
    L += sec(T.toit(-w-4, w+4, D+8, 6+n*he, 'roi_p', 7, p=.8, stade=3))
    for x in (-w*.5, w*.5) if luc else (): L += lucarne(x, 6+n*he+9, 5)
    return L
def pavillon(w, h=46, D=50, p=1.):
    """la chambre du roi, à la poupe : un pignon de bois vers nous, une verrière, l'écu au vison"""
    s = h+p*w; L = DO.etage(-w, w, 0, D, 0, h, [(11, '\\'), (24, 'f'), (26, '.'), (24, 'f'), (11, '/')])+[taille([(p, 0, 1, s), (-p, 0, 1, s), (0, 1, 0, 0), (0, -1, 0, 4), (0, 0, -1, -h)], T.CHENE, 'bois', groupe(), dt=1, axe=(0, 0, 1), lame=7)]+porte_f(0, w=18, h=32, stade=1)
    return L+sec(T.pignon(-w, w, D, h, 'roi_p', 2, p=p, e=6, dx=6, mur=False, stade=3))+CH.boule(0, 3, s+12)+T.pose_tampon(CH.sceau(), 0, h+6, 1, 3)
F_ = [tuple(c[:3]) for c in __import__('meubles').FER]
def cadre(a, x, z, R, sol):
    """deux membrures de chêne cintrées autour d'une ouverture, un filet d'or de chaque côté"""
    d = np.hypot(x, z); lim = lambda r: ((z >= 0) & (d < r)) | ((z < 0) & (np.abs(x) < r))
    def met(m, c): a[m, :3] = np.clip(c[m] if getattr(c, 'ndim', 1) == 3 else c, 0, 255); a[m, 3] = 255
    an = np.degrees(np.arctan2(np.maximum(z, 0), x)); l = np.where(z >= 0, an*np.pi/180*(R+7), np.where(x > 0, z, 400-z)); dd = np.where(z >= 0, d, np.abs(x)); o = etale(OR_); lu = np.where(x+z*1. > R*.4, 1, np.where(x < -R*.5, -1, 0)); fr = lim(R+15) & ~lim(R) & sol; met(fr, np.zeros(3))
    bo = fr & (dd >= R+4) & (dd < R+11); seg = (l//26).astype(int); t = np.where(bruit1(seg, 4) > .5, 4, 3)+np.minimum(lu, 0); t = np.where(l % 26 < 1, 0, np.where(dd > R+9.5, t+1, np.where(dd < R+5.5, t-1, t))); met(bo, HB[np.clip(t, 0, 5)])
    for r0 in (R+1, R+12): g = fr & (dd >= r0) & (dd < r0+2); met(g, o[np.clip(3+lu, 1, 4)])
    for a0 in (22, 62, 118, 158):      # quatre colliers de métal serrent le cintre, un clou de chaque côté
        u = (an-a0)*np.pi/180*(R+7); c = fr & (z > 0) & (np.abs(u) < 6); met(c, np.zeros(3)); c = c & (np.abs(u) < 5); met(c, np.array(F_)[np.clip(np.where(dd > R+10, 4, np.where(dd < R+4, 2, 3))+np.where(u > 2, -1, 0), 0, 4)]); met(c & (np.abs(u) < 1.4) & (np.abs(dd-R-7) < 1.4), np.array(F_[0]))
def loge(im, ox, oy, xc, zc, R, dz):
    """la roue est prise dans la coque : le bordé s'ouvre en arc sur elle ; on voit le fond de la cale derrière, en planches ; la lisse violette et or passe par-dessus l'arc"""
    a = np.array(im); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; x = X-ox-xc+.5; z = oy-1-Y-zc; d = np.hypot(x, z); lim = lambda r: ((z >= 0) & (d < r)) | ((z < 0) & (np.abs(x) < r)); sol = (oy-1-Y) >= dz-1
    def met(m, c): a[m, :3] = np.clip(c[m] if getattr(c, 'ndim', 1) == 3 else c, 0, 255); a[m, 3] = 255
    ou = lim(R) & sol; u = (X+900); k = (u//13).astype(int); f = HB[np.where(u % 13 < 1, 0, np.where(bruit1(k, 2) > .6, 2, 1))]*.62; f = np.where((lim(R) & ~(((z+9 >= 0) & (np.hypot(x+5, z+9) < R)) | ((z+9 < 0) & (np.abs(x+5) < R))))[..., None], f*.5, f); met(ou, f)
    r, c = roue(84); q = Image.new('RGBA', im.size); q.alpha_composite(Image.fromarray(r), (round(ox+xc-c), round(oy-zc-c))); q = np.array(q); m = (q[..., 3] > 0) & ou; om = np.roll(np.roll(m, 9, 0), -7, 1) & ou & ~m; a[om, :3] = (a[om, :3]*.6).astype(np.uint8); a[m] = q[m]
    # l'eau, au pied de la roue
    import sols; E = np.array(sols.matiere('eau'))[..., :3]; e = ou & ((oy-1-Y) < dz+13); a[e, :3] = E[Y % E.shape[0], X % E.shape[1]][e]; im2 = Image.fromarray(a)
    for x1, l, g in ((-62, 30, 1), (-26, 44, 2), (18, 44, 3), (58, 34, 4)): T.ecume(im2, ox+xc+x1, oy-dz-12, l, g)
    b = np.array(im2); h = ~ou & sol & lim(R+18); b[h] = a[h]; a = b      # l'écume ne déborde pas
    # l'encadrement : deux membrures de chêne cintrées, un filet d'or de chaque côté
    cadre(a, x, z, R, sol)
    return Image.fromarray(a)
def grande_porte(im, ox, oy, xc, dz, R=40, h=52):
    """la porte du palais, au ras du ponton : deux vantaux de chêne dans le même cintre que la roue, leurs pentures d'or"""
    a = np.array(im); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; x = X-ox-xc+.5; z = oy-1-Y-dz-h; sol = (oy-1-Y) >= dz-1; d = np.hypot(x, z); m = (((z >= 0) & (d < R+1)) | ((z < 0) & (np.abs(x) < R+1))) & sol
    u = np.abs(x); k = (u//9).astype(int)+20*(x > 0); t = np.where(bruit1(k, 9) > .5, 3, 2)+np.where((bruit1(k*31+(z+200)//17, 5) > .8), -1, 0); t = np.where(u % 9 < 1, 1, t); c = HB[np.clip(t, 0, 5)]*np.array([.86, .74, .7])
    o = etale(OR_); zz = z+h
    for z0 in (10, h-4): f = (np.abs(zz-z0) < 4) & (u > 7); c = np.where(f[..., None], np.array(F_)[np.where(np.abs(zz-z0) > 3, 0, np.where(u % 9 < 2, 4, np.where(zz > z0+1, 3, 2)))], c)
    an_ = np.abs(np.hypot(u-7, zz-30)-3) < 1.2; c = np.where(an_[..., None], o[4], c); c = np.where((u < 1)[..., None], np.array([20, 10, 6.]), c); omb = (((z >= 0) & (np.hypot(x+4, z+7) > R)) | (x > R-5)) & m; c = np.where(omb[..., None], c*.6, c); a[m, :3] = np.clip(c[m], 0, 255); a[m, 3] = 255
    cadre(a, x, z, R, sol); return Image.fromarray(a)
def gonflee(w, h, lés=9, vison=False, B=None):
    """une voile pleine de vent : la toile vient vers nous, les lés se cintrent, le jour tombe d'en haut à droite sur son ventre, l'ombre se prend sous la vergue et au bas"""
    B = B or round(h*.24); Wd, Hd = w+8, h+B+14; cx = Wd/2; Y, X = np.mgrid[:Hd, :Wd]; x = X-cx+.5; sy = Y-2.
    V = np.linspace(0, 1, 260); prof = np.sin(np.pi*(.03+.74*V))/1.; prof = (prof-prof[0])/(prof-prof[0]).max()
    creux = lambda v: 7*np.sin(np.pi*np.clip(v, 0, 1))      # les côtés rentrent un peu
    c = np.clip(1-(np.abs(x)/(w/2))**2.4, 0, 1); v = np.zeros(X.shape)
    for j in range(Wd): v[:, j] = np.interp(sy[:, j], V*h+B*c[0, j]*prof, V, left=-1, right=2)
    dem = w/2-creux(v); m = (v >= 0) & (v <= 1) & (np.abs(x) < dem); q = np.clip(x/dem, -1, 1)
    b = B*np.clip(1-np.abs(q)**2.4, 0, 1)*np.interp(np.clip(v, 0, 1), V, prof); bx = -B*2.4*np.abs(q)**1.4*np.sign(q)/(w/2)*np.interp(np.clip(v, 0, 1), V, prof); dv = np.interp(np.clip(v, 0, 1), V, np.gradient(prof, V))*B*np.clip(1-np.abs(q)**2.4, 0, 1)/h
    nx, ny, nz = -bx*1.5, 1., dv*1.5; n = np.sqrt(nx*nx+1+nz*nz); lum = (.5*nx+.62*ny+.6*nz)/n
    u = (q+1)/2*lés; f = u % 1; k = np.clip(u.astype(int), 0, lés-1)
    lum = lum+np.where(f > .86, -.1, np.where(f < .1, .07, 0))      # chaque lé est un peu rond
    an = np.sin(u*np.pi*2+1.2*np.sin(k*2.1)); pli = (an > .93) & (v < .16+.1*bruit1(k, 3)); lum = np.where(pli, lum-.2, lum)      # les fronces sous la vergue
    t = np.digitize(lum, [.34, .52, .7, .84]); t = np.where((np.abs(v-.36) < 1.1/h) | (np.abs(v-.7) < 1.1/h), np.maximum(t-1, 0), t)
    a = np.zeros((Hd, Wd, 4), np.uint8); T = [etale([tuple(c_[:3]) for c_ in g]) for g in (G.TOILE, G.VI, G.CY)]
    pair = k % 2 == 1; col = np.where(pair[..., None], T[1][t], T[0][t]); our = v > 1-7/h; col = np.where(our[..., None], T[2][t], col); col = np.where(((v > 1-9/h) & ~our)[..., None], col*.62, col)
    g = (np.abs(v-.36) < 2.6/h) & (np.abs(f-.5) < 1.2/(w/lés)) ; col = np.where(g[..., None], T[0][0], col)      # les garcettes de ris
    a[m, :3] = np.clip(col[m], 0, 255); a[m, 3] = 255; e = G.autour(np.pad(m, 1))[1:-1, 1:-1] if False else None
    bo = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); a[bo, :3] = 0; im = Image.fromarray(a)
    if vison: q_ = Image.fromarray(a); y0 = round(h*.5+B*.8); md = G.medaillon(24)[0].image(); import dehors as DH, fort; d = np.array(md).astype(int); s_ = G.medaillon(24)[0]; DH.sigle(d, s_.cx, s_.sol-len(fort.TETE['port'].strip().split('\n'))//2, 'port'); md = Image.fromarray(np.clip(d, 0, 255).astype(np.uint8)); im.alpha_composite(md, (round(cx-md.width/2), round(y0-md.height/2)))
    return im
def taquet(im, x, y):
    """le bout de bois, cloué au pont, où la corde est nouée"""
    d = ImageDraw.Draw(im); d.rectangle((x-7, y-3, x+7, y+4), fill=(0, 0, 0)); d.rectangle((x-6, y-2, x+6, y+3), fill=tuple(HB.astype(int)[2])); d.line((x-6, y-2, x+6, y-2), fill=tuple(HB.astype(int)[4])); d.rectangle((x-2, y-3, x+2, y+3), fill=(206, 176, 120)); d.line((x-2, y, x+2, y), fill=(120, 92, 52))
def metal(im, x0, x1, y, e=3, pas=46):
    """la bande de métal clair de la maison du port, au palier 3 : sa lumière en haut, ses éclats penchés"""
    a = np.array(im); x0, x1, y = round(x0), round(x1), round(y); a[y-1:y+e+1, x0-1:x1+1] = (0, 0, 0, 255)
    for j in range(e):
        for x in range(x0, x1): a[y+j, x, :3] = F_[4 if (x+j) % pas in (0, 1, 2, 5) else 3 if j < e-1 else 2]
    im.paste(Image.fromarray(a))
def ferrure(im, x, y0, y1, w=5):
    """une bande debout, clouée sur la coque"""
    a = np.array(im); x, y0, y1 = round(x), round(y0), round(y1); a[y0-1:y1+1, x-1:x+w+1] = (0, 0, 0, 255)
    for j in range(w): a[y0:y1, x+j, :3] = F_[3 if j > w-3 else 2 if j else 1]
    for y in range(y0+4, y1-3, 14): a[y:y+2, x+1:x+3, :3] = F_[4]; a[y+2, x+1:x+3, :3] = F_[0]
    im.paste(Image.fromarray(a))
def ancre_(im, x, y):
    """l'ancre, pendue à son écubier par sa chaîne : l'anneau, le jas de bois, la verge et les deux pattes"""
    s = G.Toile(60, 90, 4); X, Z = s.X, s.Z; X = X+0.; ve = (np.abs(X) < 3) & (Z > 6) & (Z < 62); d = np.hypot(X, (Z-26)); br = (d < 24) & (d > 18) & (Z < 20); pa = (np.abs(np.abs(X)-18) < 6) & (Z > 14) & (Z < 26) & (Z-14 < 12-np.abs(np.abs(X)-18)*1.6); an = (np.abs(np.hypot(X, Z-67)-5) < 1.8); m = ve | br | pa | an; s.met(m, F_, np.where(X > 1, 3, np.where(X < -1, 1, 2))); s.noir(G.autour(m))
    j = (np.abs(X) < 15) & (np.abs(Z-54) < 3.5); s.met(j, [tuple(c) for c in HB.astype(int)], np.where(Z > 55, 4, 2)); s.noir(G.autour(j)); q = s.image(); im.alpha_composite(q, (round(x-q.width/2), round(y)))
def ecubier(im, x, y):
    s = G.Toile(24, 24, 12); d = np.hypot(s.X, s.Z); m = d < 9; s.met(m, F_, np.where(s.X+s.Z > 3, 3, np.where(s.X+s.Z < -5, 1, 2))); s.noir(G.autour(m)); s.met(d < 5, [(18, 10, 6)], 0); s.noir((d >= 5) & (d < 6)); q = s.image(); im.alpha_composite(q, (round(x-12), round(y-12)))
def embarquement(im, x, y0, y1, w=50):
    """la passerelle, du seuil de la porte au quai : des planches en travers, deux limons, des tasseaux"""
    a = np.array(im); h = y1-y0; Y, X = np.mgrid[:im.height, :im.width]; dx = X-x; m = (Y >= y0) & (Y < y1) & (np.abs(dx) < w/2); k = (Y-y0)//9; f = (Y-y0) % 9; t = np.where(f == 8, 0, np.where(f == 0, 5, np.where(bruit1(k, 4) > .5, 4, 3))); c = HB[t]*1.08; l = np.abs(dx) > w/2-5; c = np.where(l[..., None], HB[np.where(dx > 0, 3, 2)], c); a[m, :3] = np.clip(c[m], 0, 255); a[m, 3] = 255
    b = (Y >= y0-1) & (Y < y1+3) & (np.abs(dx) < w/2+1) & ~m; a[b] = (0, 0, 0, 255); a[m & (np.abs(np.abs(dx)-w/2+5.5) < .6), :3] = 0; o = (Y >= y0+8) & (Y < y1+3) & (dx < -w/2-1) & (dx > -w/2-9) & (a[..., 3] > 0); a[o, :3] = (a[o, :3]*.6).astype(np.uint8); im.paste(Image.fromarray(a))
def palais7():
    L, l, H_ = 1100, 150, 150; et = ((212, 350), (266, 226)); gouv = G.barre; G.barre = lambda *a: []
    try: im, ox, oy = G.profil(L=L, l=l, H=H_, etages=et, avant=(44, 210), mats=(), voiles=(), roi=True, canots=(), fenetres=False, vison=True)
    finally: G.barre = gouv
    o = Image.new('RGBA', (im.width, im.height+560)); o.paste(im, (0, 560)); im, oy = o, oy+560; dz = oy-1-max(np.nonzero(np.array(im)[:, ox, 3] > 250)[0]); print('dz', dz)
    def pose(L_, x, z, w=420, h=500, peint=()): q, a, b = T.rend(L_, w, h, peint=list(peint)); im.alpha_composite(q, (round(ox+x-a), round(oy-z-b)))
    def mat(x, z0, h, vs, or_=False, vison=False, am=()):
        barre(im, ox+x, oy-z0, ox+x, oy-z0-h, 15)
        for z in (z0+10, z0+h*.5, z0+h-26): metal(im, ox+x-8, ox+x+9, oy-z, 4, 99)
        coins = []
        for j, (w, hv, z) in reversed(list(enumerate(vs))):
            y = oy-z; v = gonflee(w-20, hv, max(5, 2*round((w-20)/60)+1), vison and j == 0); yb = y+2+hv; pr = [(ox+x-w/2+10, yb), (ox+x+w/2-10, yb)]
            cible = [(ox+x-vs[0][0]/2+6, oy-vs[0][2]), (ox+x+vs[0][0]/2-6, oy-vs[0][2])] if j else [(ox+x+a_, oy-b_) for a_, b_ in am]
            for (xa, ya), (xb, yb_) in zip(pr, cible): corde(im, xa, ya-3, xb, yb_, 2); j or taquet(im, xb, yb_)
            im.alpha_composite(v, (round(ox+x-v.width/2), round(y+2))); barre(im, ox+x-w/2, y, ox+x+w/2, y, 10); [metal(im, ox+x+a_-3, ox+x+a_+4, y-4, 8, 99) for a_ in (-w/2+8, w/2-8)]
        G.F.flamme(im, round(ox+x+1), round(oy-z0-h-4), G.OR if or_ else VIOLET, 56)
    zm = H_+l/2
    mat(-300, zm, 440, ((216, 120, 410), (156, 88, 560)), am=((-96, H_+104), (96, H_+100)))
    mat(-20, zm+60, 500, ((270, 132, 510), (190, 96, 670)), True, True, am=((-150, H_+112), (150, H_+112))); mat(256, 212+l/2, 330, ((170, 92, 470),), am=((-56, 212+150), (56, 212+150)))
    pose(cabine(150), -20, H_+42); pose(pavillon(56), 420, 266+34)
    metal(im, ox-378, ox+330, oy-H_+16, 4)
    im2 = loge(im, ox, oy, 392, dz+62, 92, dz); im.paste(im2)
    colle = lambda q, x, z: im.alpha_composite((q if isinstance(q, Image.Image) else Image.fromarray(np.asarray(q).astype(np.uint8))).convert('RGBA'), (round(ox+x-np.asarray(q).shape[1]/2), round(oy-z-np.asarray(q).shape[0])))
    im.paste(grande_porte(im, ox, oy, -20, dz+34, R=36, h=42)); [colle(FO.etendard('port', 52), x, dz+36) for x in (-108, 68)]
    # le métal clair de la maison du port : la bande sous la lisse, les ferrures du flanc, l'écubier et l'ancre
    for x in (-316, -140, 100, 252): ferrure(im, ox+x, oy-H_+21, oy-dz-10)
    chaine(im, ox-410, oy-132, ox-410, oy-106); ecubier(im, ox-410, oy-136); ancre_(im, ox-410, oy-116)
    fa = G.fanal(); im.alpha_composite(fa, (round(ox+544-fa.width/2), round(oy-378-fa.height)))
    for x in (-296, -236, -176, 136, 196): colle(sabord(), x, dz+44)
    for x in (236, 284): colle(sabord(), x, 168)
    im.alpha_composite(P_('les caisses'), (ox-262, oy-H_-82)); colle(P_('le tonneau'), -268, H_+12)
    gens(im, [(ox-110, oy-H_-16), (ox+40, oy-H_-20), (ox-370, oy-H_-70), (ox+300, oy-212-20), (ox+170, oy-H_-22)])
    f = G.figure_de_proue(); im.alpha_composite(f, (round(ox-L/2)-46, round(oy-l/2-H_-44-46)))
    im, ox, oy = fin(im, ox, oy)[:3]; embarquement(im, ox-20, oy-dz-34, oy-dz+54); return im, ox, oy
TOUT['palais'] = palais7
if __name__ == '__main__': montre('palais', sys.argv[1])
