"""Les outils des bateaux du port (coque, radeau, perche, corde, écume), et le filet des pêcheurs, gardé pour plus tard. Les bateaux : `navires_port.py`. Les premiers essais (tentes, voiles en coquille) sont refusés : historique git.
Repère : x = 0 au milieu, y = 0 au bord du quai, z en haut."""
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
PANC = ('chope', 'feuille', 'epee', 'coffre', 'lit', 'poisson')
def table(im, x, y):
    s = Toile(54, 34, 3); m = s.rect(-20, 20, 14, 22); s.met(m, BO, np.where(s.Z > 18, 4, 2)); p = (np.abs(np.abs(s.X)-14) < 2) & (s.Z >= 0) & (s.Z < 14); s.met(p, BO, 1); c = (np.abs(np.abs(s.X+2)-8) < 3) & (s.Z >= 22) & (s.Z < 28); s.met(c, OR_, np.where(s.Z > 25, 4, 2)); s.noir(autour(m | p | c)); s.noir(autour(c) & m); colle(im, s.image(), x, y)
def carrelet(g=0):
    """les pêcheurs : un radeau, son abri de toile, et un filet carré grand comme une maison, tenu par quatre perches au-dessus de l'eau"""
    im, ox, oy = radeau(210, 96, 420); o = Image.new('RGBA', (im.width+340, im.height)); dx = 300; o.paste(im, (dx, 0)); im = o; ox += dx; s = toile_de(im, ox, oy); cx, cz, a, b = -212, 96, 132, 62
    X, Z = s.X-cx, s.Z-cz; u, v = X/a+Z/b, X/a-Z/b; m = (np.abs(u) < 1) & (np.abs(v) < 1); cr = 16*(1-u*u)*(1-v*v); u2, v2 = X/a+(Z+cr)/b, X/a-(Z+cr)/b; l = m & ((np.abs(u2*9-np.round(u2*9)) < .1) | (np.abs(v2*9-np.round(v2*9)) < .1)); s.met(l, CREM, 2); e = m & ((np.abs(u) > .965) | (np.abs(v) > .965)); s.met(e, CREM, 4); s.noir(autour(m)); G.ecume_g(im, ox, oy, None, 200); ajoute(im, s)
    top = (ox+cx, oy-cz-150); barre(im, ox-40, oy-24-20, *top, 9)
    for x, z in ((-a, 0), (a, 0), (0, b), (0, -b)): corde(im, *top, ox+cx+x, oy-cz-z)
    corde(im, *top, ox+78, oy-50, 18); P = DE.piece('sechoir'); piece(im, P, ox+36, oy-24-52); T = RE.prends('le tonneau'); colle(im, T, ox-82, oy-26-46); colle(im, T, ox+88, oy-28)
    import marche; q = DE.piece('poisson'); piece(im, q, ox+10, oy-30); return G.propre((im, ox, oy))
