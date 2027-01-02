"""Les outils des bateaux du port (R, 2/1/2027) : bordés, creux, voiles en loques, chaînes, gens, marches. Les bateaux eux-mêmes : port_taverne, port_herbo, port_cachot, port_galion (le palais), port_dortoir ; l'ensemble : port_plan.
Repère : x = 0 au milieu, y = 0 au bord du quai, z en haut. Plus bas encore : `flottants`."""
import sys; sys.dont_write_bytecode = True
import os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import galion as G, flotte as F, meubles as M, facades as FA, arbres as A, cachot as CA, fort, outils
from flottants import *
P_ = lambda n: (lambda q: q.crop(q.getbbox()))(net(RE.prends(n)))
OMB = gam('1a0e08 2c180c 46281a 64402a 845a3c'); VIEUX = t3('1c1410 352820 544234 715c48 90795f'); SOMB = t3('120c0a 221812 38281c 4e3a2a 665040')
FEU = (t3('5030a0 7c54d0 b490f0'), t3('c89018 f0c840 fff0a0'), t3('c03020 e85c40 ffb080'))
def feuilles(w, h, touffes, tons=A.VERT, g=0, feuille='ronde'):
    """des touffes de feuillage comme celles des arbres validés"""
    v = A.W, A.H; A.W, A.H = w, h; im = Image.new('RGBA', (w, h))
    try: A.feuillage(im, touffes, tons, feuille, g)
    finally: A.W, A.H = v
    return im
def liane(l, g=0, large=9, fleur=None, tons=A.VERT):
    """une touffe qui déborde et pend : de plus en plus fine"""
    R = np.random.RandomState(g); w = 50; n = max(2, l//9); T = [(25+R.uniform(-2.5, 2.5)*(i > 0), 10+i*9, large*(1-.55*i/n)+1.5, 6.5) for i in range(n)][::-1]; im = feuilles(w, l+26, T, tons, g); a = np.array(im)
    if fleur is not None:
        Y, X = np.nonzero((a[..., 3] > 0) & (a[..., :3].sum(-1) > 100)); k = R.permutation(len(X))[:max(2, l//9)]
        for x, y in zip(X[k], Y[k]):
            for dx, dy, c in ((0, 0, 2), (1, 0, 1), (0, 1, 1), (-1, 0, 1), (0, -1, 2)):
                if 0 <= y+dy < a.shape[0] and a[y+dy, x+dx, 3] and a[y+dy, x+dx, :3].sum() > 0: a[y+dy, x+dx, :3] = FEU[fleur][c]
    return Image.fromarray(a)
def haie(im, x0, x1, y, g=0, h=9, fleur=None, pend=(0, 0), pas=15):
    """une bordure de verdure le long d'un bord, des lianes qui pendent"""
    R = np.random.RandomState(g); w = round(x1-x0)+40; o = feuilles(w, 60, [(20+k*(x1-x0)/max(1, n_-1)+R.uniform(-2, 2), 34+R.uniform(-3, 3), 10+R.uniform(0, 4), h+R.uniform(-1, 2)) for n_ in [max(2, round((x1-x0)/pas))] for k in range(n_)], A.VERT, g)
    if pend[1]:
        for k in range(max(1, round((x1-x0)/34))): l = R.randint(*pend); q = liane(l, g+k*7, 7+R.randint(0, 4), k % 3 if R.rand() < .7 else None); im.alpha_composite(q, (round(x0+R.uniform(6, x1-x0-6))-25, round(y)-6))
    im.alpha_composite(o, (round(x0)-20, round(y)-38))
    if fleur is not None:
        a = np.array(im)
        for k in range(round((x1-x0)/8)):
            x, yy = round(R.uniform(x0, x1)), round(y-R.uniform(-2, h+4))
            if a[yy, x, 1] > a[yy, x, 0]+30 and a[yy, x, 1] > a[yy, x, 2]: T = FEU[(k+fleur) % 3]; a[yy, x, :3] = T[2]; a[yy, x+1, :3] = a[yy+1, x, :3] = a[yy, x-1, :3] = T[1]
        im.paste(Image.fromarray(a))
_G = []
def gens(im, L):
    if not _G: _G.extend(q.crop(q.getbbox()) for q in [(i[0] if isinstance(i, tuple) else i).convert('RGBA') for i in [outils.tient(m, 'port', o, 'S', 3) for m, o in (('pêcheur', 'canne'), ('mineur', 'bêche'), ('herboriste', 'serpe'))]])
    for k, (x, y) in enumerate(L): colle(im, _G[k % 3], x, y)
def bordage(s, m, z, haut, T, lame=9, long=70, g=1, jour=0):
    """des planches qui se recouvrent, chacune son ton : z, la hauteur sur la planche (une image), haut : combien de tons en plus vers le haut"""
    R = np.random.RandomState(g); k = np.floor(z/lame).astype(int); f = z-k*lame; dec = R.randint(0, long, 200)[k % 200]; u = s.X+2000+dec; j = (u//long).astype(int); t = R.choice((1, 2, 2, 2, 3), (200, 120))[k % 200, j % 120]+jour
    fil = (R.rand(200, 400)[k % 200, (s.X//7+(k*31)) % 400] < .16) & (np.abs(f-lame*.5) < 1); t = np.where(fil, t-1, t); t = np.where(f >= lame-1.2, t+1, t); t = np.where((f < 1) | (u % long == 0), 0, t); s.met(m, T, np.clip(t, 0, 4)); c = m & ((u % long == 3) | (u % long == long-3)) & (np.abs(f-lame*.5) < .8); s.met(c, T, 0)
def marches(im, ox, oy, x, h, w=40, n=4):
    """un petit escalier de bois, du ponton au bateau"""
    s = toile_de(im, ox, oy); e = h/n
    for k in range(n): z0, z1 = h-(k+1)*e-6, h-k*e-6; b = s.rect(round(x-w/2), round(x+w/2), round(z0), round(z1)); s.met(b, [c[:3] for c in PONT], np.where(s.Z >= round(z1)-1, 4, np.where(s.Z > z0+e*.45, 3, 1))); s.noir(s.rect(round(x-w/2), round(x+w/2), round(z0), round(z0)+1))
    for u in (x-w/2-3, x+w/2): b = s.rect(round(u), round(u)+3, -6, h-4); s.met(b, BO, 3 if u > x else 2); s.noir(autour(b))
    ajoute(im, s)
def planche_(im, x, y0, y1, w=30):
    """la passerelle : une planche à tasseaux, du pont au ponton ; y0 : en haut, y1 : en bas"""
    h = round(y1-y0); s = Toile(w+10, h+8, 4); m = s.rect(-w//2, w//2, 0, h); u = s.X+w//2; s.met(m, [c[:3] for c in PONT], np.where(u % 10 == 0, 1, np.where((u//10) % 2, 3, 2))); t = m & (s.Z % 13 < 3); s.met(t, BO, np.where(s.Z % 13 == 2, 4, 2)); s.noir(autour(m)); a = np.array(im); im.alpha_composite(s.image(), (round(x-w/2-5), round(y1-h-4)))
def corde_lampes(im, x0, y0, x1, y1, pend, n=5):
    corde(im, x0, y0, x1, y1, pend)
    for i in range(1, n): f = i/n; x, y = x0+(x1-x0)*f, y0+(y1-y0)*f+pend*4*f*(1-f); s = Toile(13, 15, 2); m = s.rect(-4, 4, 1, 10); s.met(m, VIT, np.where(np.abs(s.X+.5)+np.abs(s.Z-5) < 4, 4, 2)); c = s.rect(-4, 4, 9, 11); s.met(c, OR_, 2); s.noir(autour(m | c)); colle(im, s.image(), x, y+13)
def cellule():
    """la grille validée ; derrière les barreaux, le fond de planches, la paille et la banquette"""
    g = P_("la grille d'une cellule"); a = np.array(g); h, w = a.shape[:2]; Y, X = np.mgrid[:h, :w]; n = (a[..., :3].max(-1) < 60) & (a[..., 3] > 0) & (X > 6) & (X < w-7) & (Y > 7) & (Y < h-3); v = np.pad(n, 1); n &= (v[:-2, 1:-1] & v[2:, 1:-1]) | (v[1:-1, :-2] & v[1:-1, 2:]); T = np.array(t3('140c0a 2a1c14 3c2a1c 54402a 8a6c34')); t = np.where(Y > h-11, np.where((X*3+Y*5) % 7 < 3, 4, 3), np.where(Y > h-17, 2, np.where(Y % 7 == 0, 0, np.where((Y//7+X//9) % 3 == 0, 2, 1)))); t = np.where((X < 10) & (Y <= h-17), 0, t); a[n, :3] = T[t][n]; return Image.fromarray(a)
def chaine(im, x0, y0, x1, y1):
    l = math.hypot(x1-x0, y1-y0); n = int(l//6); s = toile_de(im, 0, 0); FE = [c[:3] for c in M.FER]; Y, X = np.mgrid[:im.height, :im.width]
    for k in range(n+1):
        x, y = x0+(x1-x0)*k/n, y0+(y1-y0)*k/n+6*math.sin(math.pi*k/n); d = np.hypot((X-x)/(3.2 if k % 2 else 1.7), (Y-y)/4.6); s.noir((d < 1.3)); s.met((d < 1) & ((d > .45) | (k % 2 == 0)), FE, np.where(X > x, 4, 2))
    ajoute(im, s)
def loques(im, x, y, w, h, g=6, piece_=True):
    """une voile en loques, grise, trouée"""
    s = toile_de(im, x, y); X, Z = s.X, -s.Z.astype(float); R = np.random.RandomState(g); n = w//6+2; b = np.interp(X, np.arange(n)*6-w/2, h*(.45+.5*R.rand(n))); m = (np.abs(X) < w/2-4-Z*.05) & (Z > 0) & (Z < b)
    for cx, cz, r in ((-44, 46, 11), (30, 30, 8), (50, 62, 10), (-10, 68, 7)): m &= np.hypot((X-cx)*(1+.2*np.sin(Z)), Z-cz) > r
    k = m & (Z < 4)
    while True:      # les lambeaux détachés de la voile tombent
        k2 = m & (autour(k) | k)
        if (k2 == k).all(): break
        k = k2
    m = k; T = t3('4c463e 7a7062 a09480 bcb09a d4cab4'); s.met(m, T, np.where((X+200) % 30 < 7, 1, np.where((X+200) % 30 > 20, 3, 2))); p = m & piece_ & (np.abs(X+58) < 15) & (np.abs(Z-34) < 12); s.met(p, VI, 1+(X+Z > -24)); q = m & autour(p); s.met(q & ((X+Z) % 4 < 2), CREM, 3); s.noir(autour(m)); ajoute(im, s)
CHAUD = t3('2a140a 4a2612 6e3c1c 98602e c48c48'); DUR = t3('241208 3e2212 5c381e 7c5230 a07446')
def creux(s, m, x0, x1, z0, z1, g=1, tapis=None, lampes=()):
    """le dedans d'un creux : le mur du fond en planches, les côtés plus sombres, le plancher éclairé ; jamais un aplat"""
    Z = s.Z-z0; sol = 9; bordage(s, m, s.X+900., 0, DUR, 11, 400, g); b = m & (Z > sol); s.met(b & ((s.X+900) % 11 < 1), DUR, 0)
    for lx, lz in lampes: d = np.hypot(s.X-lx, (s.Z-lz)*1.15); q = b & (d < 34); a = s.a[q, :3].astype(float); f = np.where(d[q] < 13, .34, np.where(d[q] < 23, .2, .09))[:, None]; s.a[q, :3] = (a*(1-f)+np.array((248, 184, 84))*f).astype(np.uint8)
    s.met(m & (Z <= sol), CHAUD, np.where(Z == sol, 1, np.where((s.X+(Z//4)*23) % 46 == 0, 1, np.where(Z % 4 == 0, 2, 3))))
    if tapis: s.met(m & (Z <= sol-2) & (Z >= 0) & (np.abs(s.X-tapis[0]) < tapis[1]), VI, np.where(np.abs(s.X-tapis[0]) > tapis[1]-3, 4, 2))
    o = m & (Z > z1-z0-7); s.a[o, :3] = (s.a[o, :3]*.55).astype(np.uint8); s.noir(autour(m))
def poteau_(s, x, z0, z1, w=6, T=BO, or_=True):
    p = s.rect(x-w//2, x-w//2+w, z0, z1); u = s.X-x+w//2; s.met(p, T, np.where(u > w*.6, 3, np.where(u < w*.25, 1, 2))); s.noir(autour(p))
    if or_:
        for z in (z0, z1-7): c = s.rect(x-w//2-2, x-w//2+w+2, z, z+7); s.met(c, OR_, np.where(s.Z-z > 4, 4, np.where(s.Z-z < 2, 1, 2))); s.noir(autour(c))
def lustre(im, x, y):
    s = Toile(40, 40, 3); c = (np.abs(s.X) < 1) & (s.Z > 12); s.met(c, FON, 3); b = (np.hypot(s.X/15, (s.Z-10)/4) < 1); s.met(b, OR_, np.where(s.Z > 10, 3, 1)); s.noir(autour(b))
    for k in (-12, -4, 4, 12): f = (np.hypot(s.X-k, (s.Z-17)*.8) < 2.6); s.met(f, VIT, np.where(np.abs(s.X-k) < 1, 4, 2)); s.noir(autour(f) & (s.a[..., 3] == 0))
    im.alpha_composite(s.image(), (round(x)-20, round(y)))
def ecailles_(s, m, x, z, T, l=14, h=10, g=0):
    """des écailles, chacune son ton ; x, z : où l'on est sur le toit"""
    r = np.floor(z/h).astype(int); u = x+4000+(r % 2)*l/2; k = np.floor(u/l).astype(int); xx = u % l-l/2; f = z-r*h; d = np.hypot(xx/(l/2), (h-1-f)/h); R = np.random.RandomState(g); t = R.choice((1, 2, 2, 3), (300, 900))[r % 300, k % 900]; s.met(m, T, np.where(d > .96, 0, np.where(f < 2, np.maximum(t-1, 0)+1, t)))
def bardeaux_(s, m, x, z, T, l=13, h=9, g=0):
    R = np.random.RandomState(g); r = np.floor(z/h).astype(int); u = x+4000+R.randint(0, l, 300)[r % 300]; k = np.floor(u/l).astype(int); t = R.choice((1, 2, 2, 3, 3), (300, 900))[r % 300, k % 900]; f = z-r*h; s.met(m, T, np.where((f < 1) | (u % l < 1), 0, np.where(f > h-2, np.maximum(t-1, 1), t)))
def frise(s, x0, x1, z, h=14): b = s.rect(x0, x1, z, z+h); G.ecaille(s, b, VI, 14, 7); G.moulure(s, s.rect(x0, x1, z-5, z), z-5); [s.noir(s.rect(x0, x1, q, q+1)) for q in (z-1, z-6, z+h)]
def proue(im, ox, oy, x, z): f = G.figure_de_proue(); im.alpha_composite(f, (round(ox+x)-46, round(oy-z)))
def montre(nom, png):
    r = TOUT[nom](); im = r[0]; b = im.getbbox(); im = im.crop((max(0, b[0]-16), max(0, b[1]-16), b[2]+16, b[3]+16)); import sols; T = Image.fromarray(np.array(sols.matiere('eau'))[..., :3].astype(np.uint8)).convert('RGBA'); f = Image.new('RGBA', im.size); [f.paste(T, (x, y)) for x in range(0, im.width, T.width) for y in range(0, im.height, T.height)]; f.alpha_composite(im); f.save(png)
TOUT = {}      # rempli par port_taverne, port_herbo, port_cachot, port_galion, port_dortoir
