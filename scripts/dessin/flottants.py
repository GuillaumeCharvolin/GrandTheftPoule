"""Ce qui flotte au port (R, 2/1/2027 : « oublie les murs dans l'eau », « c'est au niveau des navires, ou de ce qui flotte sur l'eau que j'aimerais trouver des idées »). Esquisses : chaque lieu a son bateau, qui ne ressemble à aucun autre.
taverne : une coque retournée sur un radeau de tonneaux ; dortoir : des tentes de voile, des hamacs dessous ; cachot : un ponton noir, ses cages pendues au-dessus de l'eau ; herboristerie : un jardin sous verre qui déborde ; pecheurs : des radeaux à grands filets ; palais : des voiles en coquille.
python3 flottants.py <nom> <png> ; python3 flottants.py port <dossier des carreaux> <png>. Repère : x = 0 au milieu, y = 0 au bord du quai, z en haut."""
import sys; sys.dont_write_bytecode = True
import os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import galion as G, flotte as F, meubles as M, denrees as DE, cachot as CA
from galion import Toile, autour, rends, pave, tour, groupe, gam, N_, BO, OR_, VI, CY, VIT, FON, CORDE, PONT, BORDE, VIOLET, TOILE, CM
import reserve as RE
t3 = lambda q: [tuple(c[:3]) for c in gam(q)]; CREM = t3('8a7c6c b4a690 d8ccb4 f0e8d4 fffaf0'); VERT = t3('0c3018 1c5428 2f7c34 54a848 8cd06c'); VERRE = t3('1c4c5c 347c8c 64b0b8 a0dcdc e4fcfc')
def net(q):
    a = np.array(q.convert('RGBA')); a[a[..., 3] < 200] = 0; return Image.fromarray(a)
def colle(im, q, x, y): q = q.convert('RGBA'); im.alpha_composite(q, (round(x-q.width/2), round(y-q.height)))      # x : son milieu, y : son bas
def piece(im, r, x, y): im.alpha_composite(r[0].convert('RGBA'), (round(x-r[1]), round(y-r[2])))
def barre(im, x0, y0, x1, y1, w=7, T=None):
    """une perche ou une poutre, droite ou penchée : son trait, trois tons"""
    T = T or BO; l = math.hypot(x1-x0, y1-y0); nx, ny = -(y1-y0)/l, (x1-x0)/l
    if nx < 0: nx, ny = -nx, -ny
    a = np.array(im); Y, X = np.mgrid[:im.height, :im.width]; u = ((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/l; v = (X-x0)*nx+(Y-y0)*ny; m = (u >= 0) & (u <= l) & (np.abs(v) <= w/2); n = autour(m); a[n] = N_; a[m, :3] = np.array(T, np.uint8)[np.where(v > w/6, 3, np.where(v < -w/6, 1, 2))][m]; a[m, 3] = 255; im.paste(Image.fromarray(a))
def corde(im, x0, y0, x1, y1, pend=0):
    a = np.array(im); n = int(max(abs(x1-x0), abs(y1-y0)))+1; P = [(round(x0+(x1-x0)*i/n), round(y0+(y1-y0)*i/n+pend*4*(i/n)*(1-i/n))) for i in range(n+1)]
    for c, r in ((N_, 1), ((*CORDE[3][:3], 255), 0)):
        for x, y in P: a[max(0, y-r):y+r+1, max(0, x-r):x+r+1] = c
    im.paste(Image.fromarray(a))
def toile_de(im, ox, oy): s = Toile(im.width, im.height, im.height-oy); s.cx = ox; s.X = np.mgrid[:im.height, :im.width][1]-ox; return s
def ajoute(im, s): im.alpha_composite(s.image())
def fin(im, ox, oy): G.ecume_g(im, ox, oy, None, 200); return G.propre((im, ox, oy))
def coque(L, l, H, etage=(20, 110), avant=(20, 100), bois=None):
    """une coque sans mât, de côté, la proue à gauche"""
    v = G.BORDE; G.BORDE = bois or v
    try: im, ox, oy = G.profil(L=L, l=l, H=H, etages=((H+etage[0], etage[1]),), avant=avant, mats=(), voiles=(), roi=False, canots=(), fenetres=False)
    finally: G.BORDE = v
    o = Image.new('RGBA', (im.width, im.height+420)); o.paste(im, (0, 420)); return o, ox, oy+420
def radeau(w, d, haut=300):
    """un plancher porté par des tonneaux couchés : leurs fonds se voient devant"""
    im, ox, oy = rends([pave(-w/2, w/2, -d, 0, 14, 24, PONT, 'borde', lame=9, long=64, g=groupe(), dt=1, graine=w % 7)], w+60, haut, bas=30); s = toile_de(im, ox, oy); n = max(3, w//34); R = 11
    for i in range(n):
        x = -w/2+(i+.5)*w/n; D = np.hypot(s.X-x+.5, s.Z-7); m = (D < R) & (s.Z < 14); s.met(m, BO, np.where(D > R-3, 1, np.where((s.X-round(x)) % 6 == 0, 1, np.where(s.X > x, 3, 2)))); s.noir((np.abs(D-R+3) < .5) & m); s.noir(autour(m) & (s.Z < 14))
    b = np.array(s.image()); a = np.array(im); k = (b[..., 3] > 0) & (s.Z < 14); a[k] = b[k]; return Image.fromarray(a), ox, oy
# ------------------------------------------------------------------ les bateaux de la ville
def taverne():
    """la taverne : un grand navire retourné, la quille en l'air ; on entre par son flanc ouvert"""
    im, ox, oy = radeau(500, 120, 430); s = toile_de(im, ox, oy); X, Z = s.X.astype(float), s.Z-24-62.; L = 224; H = 172
    h = H*np.sqrt(np.clip(1-np.abs(X/L)**2.7, 0, 1)); m = (Z >= 0) & (Z < h); u = np.clip(Z/np.maximum(h, 1), 0, .999); n = 11; k = (u*n).astype(int); R = np.random.RandomState(3); j = ((X+600+R.randint(0, 90, 20)[k])//86).astype(int); t = R.randint(0, 5, (20, 20))[k, j]; ton = 1+(u > .25)*1+(u > .72)*1+(t == 0)*-1+(t == 4)*1
    jt = (k != np.roll(k, 1, 0)) | (j != np.roll(j, 1, 1)); s.met(m, BO, np.where(jt, 0, np.clip(ton, 1, 4)))
    for z0 in (.3,): b = m & (np.abs(u-z0) < .035); s.met(b, VI, np.where(u > z0, 3, 2)); s.noir(autour(b) & m)
    q = (Z >= h-3) & (Z < h+11) & (np.abs(X) < L*.9); s.met(q, BO, np.where(Z-h > 7, 4, np.where(Z-h < 1, 1, 2))); s.noir(autour(m | q)); s.noir(autour(q) & m)
    # le flanc ouvert : la lumière du dedans, les membrures, un comptoir
    z = s.Z-24.; o = (np.abs(X) < L-16) & (z >= 0) & (z < 62); d = np.minimum.reduce([np.hypot((X-c)/46, (z-34)/34) for c in (-150, -20, 140)]); s.met(o, VIT, np.where(d < .35, 3, np.where(d < .75, 2, np.where(d < 1.2, 1, 0)))); s.met(o & (z > 52), FON, 1); s.noir(autour(o))
    c = o & (np.abs(X-52) < 66) & (z < 24); s.met(c, BO, np.where(z > 19, 4, np.where(X % 12 == 0, 0, 2))); s.noir(autour(c) & o)
    for x in range(-208, 209, 52): p = (np.abs(X-x) < 6) & (z >= 0) & (z < 66); s.met(p, BO, np.where(X-x > 2, 3, np.where(X-x < -3, 1, 2))); s.noir(autour(p) & (z < 66) & (z >= 0))
    ajoute(im, s); import facades as FA
    ch = net(rends(FA.cheminee(0, -2, 0, 52, 'port', 3, w=13), 60, 120, bas=20)[0]); colle(im, ch, ox+96, oy-24-62-148+20)
    for x, r in ((-110, 20), (-10, 22), (100, 17)): colle(im, G.oeil(r), ox+x, oy-24-62-74)
    CM.accroche(im, round(ox-52), round(oy-24-62-4), 'chope') if 'chope' in PANC else None
    T = RE.prends('le tonneau'); [colle(im, T, ox+x, oy-24-y) for x, y in ((-222, 6), (-204, -2), (214, 4), (196, -3))]
    table(im, ox-96, oy-24+2-8); table(im, ox+150, oy-24-6)
    return fin(im, ox, oy)
PANC = ('chope', 'feuille', 'epee', 'coffre', 'lit', 'poisson')
def table(im, x, y):
    s = Toile(54, 34, 3); m = s.rect(-20, 20, 14, 22); s.met(m, BO, np.where(s.Z > 18, 4, 2)); p = (np.abs(np.abs(s.X)-14) < 2) & (s.Z >= 0) & (s.Z < 14); s.met(p, BO, 1); c = (np.abs(np.abs(s.X+2)-8) < 3) & (s.Z >= 22) & (s.Z < 28); s.met(c, OR_, np.where(s.Z > 25, 4, 2)); s.noir(autour(m | p | c)); s.noir(autour(c) & m); colle(im, s.image(), x, y)
def tente(w, h, ho, cols=(VI, CREM), g=0):
    """une tente faite d'une voile : deux pentes creuses, des bandes qui montent au mât, un bord en vagues ; dessous, des hamacs et ceux qui dorment"""
    s = Toile(w+30, h+ho+40, 6); X, Z = s.X+.5, s.Z.astype(float); z = Z-ho; t = np.clip(z/h, 0, 1); L = (w/2)*(1-t)**1.7+3*(1-t)+3; m = (z >= 0) & (z < h) & (np.abs(X) < L); n = 9; u = np.clip((X/L+1)/2, 0, .999); k = (u*n).astype(int)
    d = (np.abs(X) < w/2-10) & (Z >= 0) & (Z < ho+2); s.met(d, FON, np.where(Z > ho*.62, 0, 1)); s.noir(autour(d))
    for i, x0 in enumerate(np.linspace(-w/2+8, w/2-8, max(2, round(w/74))+1)[:-1]):
        l = (w-16)/max(2, round(w/74)); f = (X-x0)/l; e = (f > .06) & (f < .94); y = ho*.52-11*np.sin(np.pi*np.clip(f, 0, 1))+ho*.1; b = e & (Z < y+5) & (Z > y-5); s.met(b, CREM if i % 2 else CY, np.where(Z > y+1, 4, np.where(Z < y-3, 1, 3))); tt = np.hypot(X-x0-l*.28, Z-y-8) < 5; s.met(tt, t3('3c2010 7c4a20 e8b088 f4c8a4 fff0e0'), np.where(X < x0+l*.28-1, 1, 3)); c = e & (f > .36) & (f < .84) & (Z >= y+4) & (Z < y+9); s.met(c, VI, 3); s.noir(autour(b | tt | c) & d)
    for x in (-w/2+6, w/2-6): p = (np.abs(X-x) < 3) & (Z >= 0) & (Z < ho+4); s.met(p, BO, np.where(X > x, 3, 2)); s.noir(autour(p))
    T = np.where(k % 2 == 0, 0, 1); lum = np.where(u > .62, 3, np.where(u < .3, 1, 2))
    for i in (0, 1): s.met(m & (T == i), cols[i], lum+(i == 1))
    v = (np.abs(X) < w/2+5) & (z < 2) & (z >= -9-3*np.abs(np.sin((X+w/2)*np.pi/16))); s.met(v, CY, np.where(z > -3, 4, 3)); s.noir(autour(m | v)); s.noir(autour(v) & m)
    b = np.hypot(X, z-h-3) < 5; s.met(b, OR_, np.where(X > 0, 4, 2)); s.noir(autour(b)); return s.image()
def dortoir():
    """le dortoir : un long bateau sans cabine ; ses voiles sont devenues des tentes, on y dort dans des hamacs"""
    im, ox, oy = coque(620, 120, 54, etage=(26, 96), avant=(22, 120)); zs = oy-54-22
    for x, w, h, ho in ((-118, 190, 128, 58), (192, 160, 112, 54), (42, 210, 190, 64)): colle(im, tente(w, h, ho), ox+x, zs+6)
    for x0, y0, x1, y1 in ((-118, 54+22+186+4, -285, 84), (42, 54+22+254, -118, 54+22+190), (42, 54+22+254, 192, 54+22+170), (192, 54+22+170, 290, 100)): corde(im, ox+x0, oy-y0, ox+x1, oy-y1, 8)
    F.flamme(im, ox+42, oy-54-22-266, VIOLET, 40); return fin(im, ox, oy)
NOIRC = gam('0e0a0a 1e1614 342824 4c3c34 685448')
def prison():
    """le cachot : un vieux navire noirci, sans voile ; ses mâts sont devenus des grues, et les cages pendent au-dessus de l'eau"""
    im, ox, oy = coque(460, 110, 70, etage=(34, 110), avant=(26, 90), bois=NOIRC); D = [(104, 104, 86)]; C_ = Image.fromarray(CA.cage(3)); CB = [(58, 40, 30), (30, 20, 14), (78, 56, 40), (110, 80, 56), (150, 112, 78)]; P = [CB[1], CB[0], CB[2], CB[3], CB[4]]
    def sabord():
        q = Toile(40, 40, 3); m = q.rect(-15, 15, 0, 30); q.met(m, P, np.where(q.X+q.Z > 18, 4, 2)); t = q.rect(-11, 11, 4, 26); q.met(t, t3('040406 0a0a10 14141c 1c1c26 242430'), 1); b = t & (((q.X+11) % 7 > 3) & ((q.X+11) % 7 < 6)); q.met(b, [c[:3] for c in M.FER], np.where((q.X+11) % 7 == 5, 4, 2)); q.noir(autour(b) & t); h = t & (np.abs(q.Z-15) < 1.6); q.met(h, [c[:3] for c in M.FER], 3); q.noir(autour(t) & m); q.noir(autour(m)); return q.image()
    [colle(im, sabord(), ox+x, oy-12) for x in np.linspace(-118, 150, 7)]
    yb = oy-70-34
    for x, top, bras in ((-70, 330, ((-262, 250), (62, 282))), (110, 290, ((-10, 216), (286, 246)))):
        for bx, bz in bras: barre(im, ox+x, oy-70-44-top*.45, ox+bx, oy-70-bz, 7, P)
        barre(im, ox+x, yb, ox+x, oy-70-top, 13, P)
        for bx, bz in bras: corde(im, ox+x, oy-70-top+6, ox+bx, oy-70-bz)
        L = tour(0, 0, 0, 8, ((0, 11), (8, 9)), NOIRC, 'douves', g=groupe(), k_=.5, dt=1); colle(im, net(rends([L], 40, 40, bas=14)[0]), ox+x, yb+14)
    for bx, bz, l in ((-262, 250, 96), (-214, 238, 74), (62, 282, 54), (-10, 216, 40), (238, 230, 70), (286, 246, 120)): corde(im, ox+bx, oy-70-bz, ox+bx, oy-70-bz+l); colle(im, C_, ox+bx, oy-70-bz+l+54)
    colle(im, G.fanal(50), ox+196, oy-70-34+4); return fin(im, ox, oy)
def serre(w, h, g=0):
    """une verrière ronde : des vitres, des nervures, et le jardin qu'on devine derrière"""
    s = Toile(w+16, h+30, 4); X, Z = s.X+.5, s.Z.astype(float); r = w/2; H = (h-22)*np.sqrt(np.clip(1-(X/r)**2, 0, 1))+22; m = (np.abs(X) < r) & (Z >= 0) & (Z < H); s.met(m, VERRE, np.where((X*.8+Z) % 58 < 12, 3, 2)); R = np.random.RandomState(g)
    for i in range(int(w/9)): x, z, q = R.uniform(-r, r), R.uniform(6, h*.58), R.uniform(9, 19); e = m & (np.hypot(X-x, (Z-z)*1.15) < q+1.6*np.sin(np.arctan2(Z-z, X-x)*6+i)); s.met(e, VERT, np.where((X-x)+(Z-z) > q*.5, 3, np.where((X-x)+(Z-z) < -q*.5, 1, 2)))
    for i in range(int(w/10)): x, z = R.uniform(-r+10, r-10), R.uniform(16, h*.55); e = m & (np.hypot(X-x, Z-z) < 2.6); s.met(e, (VI, OR_, CREM)[i % 3], 3)
    s.met(m & ((X*.8+Z) % 58 < 3), VERRE, 4); n = max(4, round(w/34)); q = np.arcsin(np.clip(X/r, -1, 1))/np.pi+.5; nv = m & ((np.abs(q*n-np.round(q*n))*r*np.pi/n*np.sqrt(np.clip(1-(X/r)**2, .05, 1)) < 1.6) | (np.abs(Z-22) < 2) | (np.abs(Z/np.maximum(H, 1)-.62) < .012)); s.met(nv, OR_, np.where(X > 0, 3, 2)); b = m & (Z < 12); s.met(b, VI, np.where(Z > 8, 3, 2)); s.noir(autour(b) & m)
    c = (Z >= H) & (Z < H+4) & (np.abs(X) < r); s.met(c, OR_, np.where(X > 0, 4, 2)); s.noir(autour(m | c)); b = np.hypot(X, Z-h-9) < 6; s.met(b, OR_, np.where(X > 0, 4, 2)); s.noir(autour(b)); return s.image()
def herbo():
    """l'herboristerie : un jardin flottant ; trois verrières, des arbres en bac, des lianes qui débordent jusqu'à l'eau"""
    im, ox, oy = coque(600, 130, 50, etage=(16, 90), avant=(18, 110)); zs = oy-50-18
    AR = [RE.prends(n) for n in ('le chêne en bac', 'le pin en bac')]; AR = [a.crop(a.getbbox()) for a in AR]; colle(im, AR[0], ox-196, zs-8); colle(im, AR[1], ox+214, zs-10)
    colle(im, serre(150, 108, 2), ox-112, zs); colle(im, serre(150, 108, 5), ox+134, zs); colle(im, serre(186, 176, 9), ox+10, zs+4); B = RE.prends('le buisson')
    a = np.array(im); R = np.random.RandomState(5); s = toile_de(im, ox, oy); plein = a[..., 3] > 250
    for i in range(30):
        x = R.uniform(-226, 236); l = R.uniform(14, 44); y0 = 62; w = R.uniform(4, 9); e = (np.abs(s.X-x-2*np.sin(s.Z*.3+i)) < w*(1-np.clip((y0-s.Z)/l, 0, 1)*.5)) & (s.Z < y0) & (s.Z > y0-l); v = s.Z+s.X; s.met(e, VERT, np.where((v+i) % 7 < 2, 3, np.where(s.X < x-w*.3, 1, 2))); s.noir(autour(e) & ~(s.a[..., 3] > 0))
        if i % 3 == 0: f = np.hypot(s.X-x, s.Z-(y0-l*.5)) < 3.4; s.met(f, (VI, OR_)[i % 2], 3); s.noir(autour(f))
    ajoute(im, s); [colle(im, B, ox+x, oy-46+y) for x, y in ((-228, 2), (248, 0))]; CM.accroche(im, round(ox+10), round(zs-2), 'feuille'); return fin(im, ox, oy)
def parterre(g=0):
    """un petit jardin sur son radeau, attaché aux autres"""
    im, ox, oy = radeau(140, 62, 190); A = RE.prends('le bac de fleurs du roi'); A = A.crop(A.getbbox()); B = RE.prends(('le pin en bac', 'le chêne en bac', 'le sapin en bac')[g % 3]); B = B.crop(B.getbbox()); colle(im, B, ox-(26 if g % 2 else -26), oy-24-26); colle(im, A, ox, oy-24-4)
    return fin(im, ox, oy)
def carrelet(g=0):
    """les pêcheurs : un radeau, son abri de toile, et un filet carré grand comme une maison, tenu par quatre perches au-dessus de l'eau"""
    im, ox, oy = radeau(210, 96, 420); o = Image.new('RGBA', (im.width+340, im.height)); dx = 300; o.paste(im, (dx, 0)); im = o; ox += dx; s = toile_de(im, ox, oy); cx, cz, a, b = -212, 96, 132, 62
    X, Z = s.X-cx, s.Z-cz; u, v = X/a+Z/b, X/a-Z/b; m = (np.abs(u) < 1) & (np.abs(v) < 1); cr = 16*(1-u*u)*(1-v*v); u2, v2 = X/a+(Z+cr)/b, X/a-(Z+cr)/b; l = m & ((np.abs(u2*9-np.round(u2*9)) < .1) | (np.abs(v2*9-np.round(v2*9)) < .1)); s.met(l, CREM, 2); e = m & ((np.abs(u) > .965) | (np.abs(v) > .965)); s.met(e, CREM, 4); s.noir(autour(m)); G.ecume_g(im, ox, oy, None, 200); ajoute(im, s)
    top = (ox+cx, oy-cz-150); barre(im, ox-40, oy-24-20, *top, 9)
    for x, z in ((-a, 0), (a, 0), (0, b), (0, -b)): corde(im, *top, ox+cx+x, oy-cz-z)
    corde(im, *top, ox+78, oy-50, 18); P = DE.piece('sechoir'); piece(im, P, ox+36, oy-24-52); T = RE.prends('le tonneau'); colle(im, T, ox-82, oy-26-46); colle(im, T, ox+88, oy-28)
    import marche; q = DE.piece('poisson'); piece(im, q, ox+10, oy-30); return G.propre((im, ox, oy))
# ------------------------------------------------------------------ le palais
def voilure(w, h, sens=1, n=9, g=0):
    """une grande voile gonflée en coquille : des côtes qui partent toutes de la pointe, un liseré d'or ; sens = 1 : elle s'ouvre vers la proue (à gauche)"""
    s = Toile(2*w+40, h+30, 6); X, Z = (s.X+.5)*sens+w*.5, s.Z.astype(float); t = np.clip(Z/h, 0, 1); xf = w*.34*np.sin(np.pi*t)*(1-t*.3); xb = w*np.sqrt(np.clip(1-t**2.1, 0, 1)); m = (Z >= 0) & (Z < h) & (X > xf) & (X < np.maximum(xb, xf+1)); u = np.clip((X-xf)/np.maximum(xb-xf, 1), 0, .999); k = (u*n).astype(int); f = u*n-k; jour = (f if sens == 1 else 1-f)
    for i, T in enumerate((CREM, VI)): s.met(m & (k % 2 == i), T, np.clip(np.where(jour > .7, 3, np.where(jour < .24, 1, 2))+(i == 0), 0, 4))
    s.met(m & (f < .07) & (k > 0) & ((xb-xf) > 34), VI, 0); e = m & (X-xf < 9); s.met(e, OR_, np.where(X-xf > 5, 4, 2)); s.noir(autour(e) & m); b = m & (xb-X < 6) & (t > .02); s.met(b, CY, 3); s.noir(autour(b) & m); s.noir(autour(m)); return s.image()
def palais():
    """le palais des voiles : une longue coque basse, et pour toits de grandes voiles en coquille qui s'emboîtent"""
    H = 104; o, ox, oy = coque(1120, 190, H, etage=(40, 170), avant=(40, 220)); im = Image.new('RGBA', (o.width, o.height+260)); im.paste(o, (0, 260)); oy += 260; s = toile_de(im, ox, oy)
    for z0, x0, x1 in ((H-18, -370, 500),): b = s.rect(x0, x1, z0, z0+14); G.ecaille(s, b, VI, 14, 7); G.moulure(s, s.rect(x0, x1, z0-5, z0), z0-5); [s.noir(s.rect(x0, x1, z, z+1)) for z in (z0-1, z0-6, z0+14)]
    ajoute(im, s); zs = oy-H-60
    for x, w, h, sg in ((330, 190, 300, -1), (-250, 190, 290, 1), (210, 240, 450, -1), (-130, 240, 440, 1), (30, 290, 640, 1)):
        colle(im, voilure(w, h, sg), ox+x+(w*.0), zs)
    colle(im, G.loggia(306, 58, 6), ox-175, zs+52); colle(im, G.loggia(306, 58, 6), ox+215, zs+52); q = G.coquille_eclairee(48); colle(im, q, ox+20, zs+56)
    F.flamme(im, ox+30-145+2, zs-640-6, G.OR, 60)
    p = G.portail(74, 86); colle(im, p, ox+20, oy-10); [colle(im, G.fort.etendard('port'), ox+20+q*84, oy-26) for q in (-1, 1)]
    for x in (-330, -260, -190, -120, 160, 230, 300, 370, 440): colle(im, G.oeil(15), ox+x, oy-26)
    f = G.figure_de_proue(); im.alpha_composite(f, (round(ox-560)-46, round(oy-95-H-40-46))); [colle(im, G.fanal(60), ox+y, oy-H-40-60) for y in (520,)]
    return fin(im, ox, oy)
# ------------------------------------------------------------------ le port
def port(d):
    """tout en bois : des pontons portés par des barques, qui partent de la place du marché ; chaque lieu a son bout de ponton ; le trésor-phare sort de l'eau devant le palais"""
    import port_directions as PD, port_idees as PI, barques as BA, ecueils as EC
    p = PI.Port(d); L = [(1500, 1416, 3040, 1592), (390, 1416, 1520, 1560), (2540, 860, 2660, 1440), (2160, 860, 2560, 960), (2640, 1130, 2860, 1230), (2300, 1570, 2420, 2640), (2400, 1930, 2640, 2030), (1660, 1968, 2320, 2064), (1980, 2548, 2320, 2640), (2400, 2340, 2560, 2430)]
    for x0, y0, x1, y1 in L:      # un ponton posé sur des barques : leurs proues dépassent des deux côtés
        if x1-x0 > y1-y0:
            for k, x in enumerate(range(x0+70, x1-40, 150)):
                if y0 == 1416 and (1560 < x < 2270 or x < 1530): q = BA.barque('s', 0); p.im.alpha_composite(q[0], (x-q[1], y1-96-q[2]+70)); continue
                for sens, y in (('n', y0+70), ('s', y1-30)): q = BA.barque(sens, 0); p.im.alpha_composite(q[0].convert('RGBA'), (x-q[1], y-q[2]))
    p.pontons(L)
    t = PI.phare(); G.ecume_g(t[0], t[1], t[2], None, 300); p.met(t, 1915, 1408); p.met(palais(), 975, 1408)
    p.met(taverne(), 2875, 1124); p.met(dortoir(), 2400, 852); p.met(herbo(), 1900, 1960); p.met(prison(), 1790, 2540); p.met(carrelet(), 2850, 1990); p.met(carrelet(), 2780, 2390)
    for k, (x, y) in enumerate(((1440, 1880), (1330, 2010), (1490, 2070))): p.met(parterre(k), x, y)
    for x, y, n, g in ((1560, 760, 'grand', 0), (1480, 800, 'moyen', 2), (1180, 2340, 'grand', 0), (1260, 2400, 'petit', 4), (2330, 1250, 'moyen', 2), (700, 2200, 'grand', 0), (620, 2250, 'plat', 3)): p.ecueil(x, y, n, g)
    p.barques([(1560, 2180, 's'), (640, 1680, 's'), (1100, 1680, 's'), (2500, 2540, 's')]); [p.piece(PD.VASQUE(), x, 1450) for x in (1725, 2105)]
    p.gens([(2850, 1500), (2450, 1540), (1950, 1500), (1800, 1540), (1300, 1500), (880, 1480), (500, 1510), (2600, 1150), (2400, 930), (2720, 1200), (2350, 1900), (2100, 2610), (2560, 2000), (2360, 2250), (1900, 2030), (1720, 2040), (2610, 980), (2500, 2390)])
    return p.fini('Le port flottant', [('le palais', 930, 1660), ('le trésor du royaume', 2110, 1660), ('la taverne', 2900, 1290), ('le dortoir', 2340, 1010), ("l'herboristerie", 2170, 2130), ('le cachot', 1790, 2610), ('les pêcheurs', 2900, 2110)], (0, 200, 3900, 2760))
TOUT = dict(taverne=taverne, dortoir=dortoir, cachot=prison, herboristerie=herbo, pecheurs=carrelet, parterre=parterre, palais=palais)
if __name__ == '__main__' and sys.argv[1] in TOUT:
    im = TOUT[sys.argv[1]]()[0]; b = im.getbbox(); im = im.crop((max(0, b[0]-16), max(0, b[1]-16), b[2]+16, b[3]+16)); import sols; T = Image.fromarray(np.array(sols.matiere('eau'))[..., :3].astype(np.uint8)).convert('RGBA'); f = Image.new('RGBA', im.size); [f.paste(T, (x, y)) for x in range(0, im.width, T.width) for y in range(0, im.height, T.height)]; f.alpha_composite(im); f.save(sys.argv[2])
elif __name__ == '__main__' and sys.argv[1] == 'port': port(sys.argv[2]).convert('RGB').save(sys.argv[3])
