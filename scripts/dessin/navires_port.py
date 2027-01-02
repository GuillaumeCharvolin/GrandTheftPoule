"""Les bateaux du port, deuxième essai (R, 2/1/2027, 01:42). taverne : le navire retourné, sur une vraie façade ; herboristerie : la serre et le jardin sur l'eau ; cachot : la vieille coque rapiécée ;
palais1..4 et dortoir1..4 : quatre idées chacun. python3 navires_port.py <nom> <png>. Repère : x = 0 au milieu, y = 0 au bord du quai, z en haut. Les outils communs : `flottants`."""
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
# ------------------------------------------------------------------ la taverne
def taverne():
    """la taverne : un vieux navire retourné sert de toit ; dessous, la façade de la taverne ; sur le radeau, la terrasse"""
    W = 250; im, ox, oy = radeau(2*W, 150, 420); yf = 34; dx = -20; w = 186; H = 52
    L = FA.murs(-w, w, H, 60, 'port', 1, sauf=[(0, 15)])+FA.porte(0, w=24, h=33, stade=2, double=True)+sum((FA.fenetre(x, 15, h=17, stade=1, pays='port', forme='large', volets=False) for x in (-158, -56, 62, 158)), [])+M.lanterne(-20, 2, 30)+M.lanterne(21, 2, 30)
    q = FA.rends(L, 2*w+80, 140, bas=20); q = q[0] if isinstance(q, tuple) else q; q = net(Image.fromarray(np.asarray(q)).convert('RGBA')); colle(im, q, ox+dx, oy-24-yf+20)
    v = P_('la grande fenêtre de taverne'); [colle(im, v, ox+dx+x, oy-24-yf-1) for x in (-108, 112)]; a = np.array(im); Y_, X_ = np.mgrid[:im.height, :im.width]; zo = oy-24-yf-Y_; o = (np.abs(X_-ox-dx) < w) & (zo > H-15-4*((X_//7) % 2 == 0)) & (zo < H+2); a[o, :3] = (a[o, :3]*.6).astype(np.uint8); o = (np.abs(X_-ox-dx+6) < w+6) & (zo < 0) & (zo > -7); a[o, :3] = (a[o, :3]*.72).astype(np.uint8); im.paste(Image.fromarray(a))
    s = toile_de(im, ox+dx, oy); X = s.X.astype(float); Z = s.Z-24-yf-H+4.; Lg, Ld = 232, 214; t = np.where(X < 0, -X/Lg, X/Ld); HH = 138
    bas = -9*t**2; zt = HH*np.clip(1-np.where(X < 0, t**2.5, t**4.2), 0, 1)**.62; m = (Z >= bas) & (Z < zt) & (t < 1); n = 13; u = np.clip((Z-bas)/np.maximum(zt-bas, 1), 0, .999); z = u**.92*n*9
    BOI = t3('3a2012 5e3a20 84562e a87440 cc9c64'); lum = np.where(u > .8, 1, np.where(u < .16, -1, 0))+np.where((X > Ld*.72) & (u < .8), 0, 0); bordage(s, m, z, 0, BOI, 9, 78, 4, lum)
    k = np.floor(z/9); b = m & (k == 1); s.met(b, VI, np.where(z % 9 > 7.5, 4, np.where(z % 9 < 1, 0, 2))); b = m & (k == 2); s.met(b & (z % 9 < 4), CY, np.where(z % 9 > 2.6, 4, 2)); s.noir(autour(m))
    fx = X+150+Z*.12; fi = m & (np.abs(fx) < 50) & (Z > 26+6*np.cos(fx/14)) & (Z < zt-2); l = fi & ((np.abs((fx+Z*.9+600) % 13) < 1) | (np.abs((fx-Z*.9+600) % 13) < 1) | (np.abs(fx) > 48) | (Z < 28+6*np.cos(fx/14))); s.met(l, CREM, 2)
    for k in range(-3, 4): c = np.hypot(fx-k*15, Z-26-6*math.cos(k*15/14)) < 4; s.met(c, (VI, OR_)[k % 2], np.where(fx-k*15+Z > 28, 4, 2)); s.noir(autour(c))
    # la quille, l'étrave et le gouvernail, en l'air
    q = (Z >= zt-2) & (Z < zt+9) & (X > -Lg+34) & (X < Ld-16); s.met(q, BOI, np.where(Z-zt > 6, 4, np.where(Z-zt < 1, 1, 3))); s.met(q & ((X+900) % 64 < 1), BOI, 0); s.noir(autour(q))
    xg = X-Ld+52-(Z-60)*.16; r = (xg > 0) & (xg < 26+np.clip((Z-112)*.25, 0, 7)) & (Z > zt-3) & (Z < 150) & (np.hypot(np.maximum(0, xg-20), np.maximum(0, Z-138)) < 13); s.met(r, BOI, np.where(xg % 13 < 1, 0, np.where(xg > 18, 3, 2)))
    for zz in (112, 134): c = r & (np.abs(Z-zz) < 3); s.met(c, t3('242c38 46526a 6c7c98 98a8c0 d0dce8'), np.where(Z > zz, 3, 1))
    s.noir(autour(r)); ajoute(im, s)
    # des lucarnes rondes, une pièce de bois neuf, une cheminée
    for x, zz in ((-62, 56), (36, 58), (128, 50)): colle(im, G.oeil(15), ox+dx+x, oy-24-yf-H-zz+20)
    ch = net(rends(FA.cheminee(0, -2, 0, 46, 'port', 1, w=15), 60, 120, bas=20)[0]); ys = oy-24-yf-H-HH-2; colle(im, ch, ox+dx+78, ys+30); colle(im, ch, ox+dx-96, ys+34)
    s = toile_de(im, ox+dx, oy); m = s.rect(2, 62, 24+yf+H+86, 24+yf+H+112) & ~m*0; ajoute(im, s)
    CM.accroche(im, round(ox+dx+34), round(oy-24-yf-15), 'chope')
    T = P_('le tonneau'); [colle(im, T, ox+x, oy-24-y) for x, y in ((-232, 34), (-216, 27), (-234, 16))]
    tb = P_('le tabouret'); [colle(im, tb, ox+x, oy-24-y) for x, y in ((-181, 9), (-119, 8), (-101, 5), (59, 7), (121, 6))]
    for x, y in ((-150, 8), (-70, 4), (90, 6)): table(im, ox+x, oy-24-y)
    table(im, ox+206, oy-24-52); table(im, ox+196, oy-24-10); barre(im, ox+238, oy-26, ox+238, oy-26-118, 7); corde_lampes(im, ox+238, oy-26-112, ox+dx+208, oy-24-yf-H-30, 12, 4); gens(im, [(ox+32, oy-28), (ox-206, oy-28), (ox+150, oy-34)]); marches(im, ox, oy, dx, 24, 46)
    return fin(im, ox, oy)
# ------------------------------------------------------------------ l'herboristerie
def serre_(w, h, D, g=0, dome=False, n=None, coupe=None, arbre=None, pied=0):
    """une serre : un muret de bois, des carreaux, les plantes validées derrière le verre, un toit de verre en pente (dome : arrondi) ; h : le mur, D : le toit"""
    s = Toile(w+20, h+D+40, 6); X, Z = s.X+.5, s.Z.astype(float); r = w/2; n = n or max(4, 2*round(w/48)); t = np.clip((Z-h)/D, 0, 1); lar = r*np.sqrt(np.clip(1-t**2.2, 0, 1)) if dome else r-10*t; m = (np.abs(X) < np.where(Z < h, r, lar)) & (Z >= 0) & (Z < (coupe or h+D))
    FV = t3('0c2c2c 12403c 1c584c 2c7460 50a080'); s.met(m, FV, np.where(Z < h*.5, 0, np.where(Z < h, 1, 2))); im = s.image(); R = np.random.RandomState(g); yy = s.sol-12
    if arbre is not None: colle(im, arbre, s.cx, s.sol-pied)
    for k in range(round(w/26)): q = P_(('7B', '1C', '6F', '3F', '1C')[R.randint(0, 5)]) if h+D > 110 and k % 2 == 0 else P_('le buisson'); colle(im, q, s.cx+R.uniform(-r+24, r-24), yy+4-R.randint(0, 8))
    haie(im, s.cx-r+14, s.cx+r-14, yy-2, g, 12, 0); q = P_("des marchandises : l'ail des ours"); q = q.crop((6, 8, q.width-6, q.height-16)); a = np.array(im); a[~m] = 0
    V = np.array((120, 214, 214)); a[m, :3] = (a[m, :3]*.80+V*.20).astype(np.uint8); d = (X*.9+Z+g*17) % 74; b = m & (d < 11) & (Z > 14); a[b, :3] = (a[b, :3]*.55+np.array((214, 250, 246))*.45).astype(np.uint8); b = m & (d > 15) & (d < 18) & (Z > 14); a[b, :3] = (a[b, :3]*.6+np.array((214, 250, 246))*.4).astype(np.uint8); s.a = a
    f = X/np.maximum(np.where(Z < h, r, lar), 1); nv = m & (np.abs(f*n/2-np.round(f*n/2))*np.where(Z < h, r, lar)*2/n < 1.5); s.met(nv, BO, np.where(X % 2 == 0, 3, 4)); MET = t3('3c2412 704820 a87838 d8ac58 f4dc98')
    s.met(nv, MET, 3); s.noir(0*nv > 0)
    for zz, e in ((h*.55, 2), (h+D*.48, 2)): s.met(m & (np.abs(Z-zz) < e/2+.3), MET, 2)
    c = m & (Z >= h-3) & (Z < h+4); s.met(c, VI, np.where(Z > h+1, 4, np.where(Z < h-2, 1, 2))); s.noir(autour(c) & m); b = s.rect(-round(r), round(r), 0, 13); s.met(b, BO, 2); bordage(s, b, s.Z.astype(float)+1, 0, BO, 7, 40, g+2); s.noir(autour(b) & m)
    hh = coupe or h+D; lc = float(lar[np.argmin(np.abs(s.Z[:, 0]-hh)), 0]) if coupe else 0; fa = (Z >= hh) & (Z < hh+6) & (np.abs(X) < (lc+3 if coupe else 9 if dome else r-9)); s.met(fa, MET, np.where(Z > hh+3, 4, 2)); s.noir(autour(m | fa)); s.noir(autour(fa) & m); return s.image()
def herbo():
    """l'herboristerie : un bateau devenu jardin ; une grande serre, un vieux chêne qui sort par le toit ouvert, des fleurs et des lianes jusqu'à l'eau"""
    im, ox, oy = coque(640, 150, 48, etage=(18, 84), avant=(18, 104)); zs = oy-48; yb = zs-26
    colle(im, P_('2D'), ox-232, yb-36); bac(im, ox-232, yb-32, 52, 4); colle(im, P_('5F'), ox+262, yb-30); bac(im, ox+262, yb-26, 56, 6)
    q = serre_(150, 62, 44, 3); colle(im, q, ox-122, yb+6); q = serre_(150, 62, 44, 8); colle(im, q, ox+150, yb+6)
    ch = P_('1B'); pz = 66; cp = 112; q = serre_(178, 78, 62, 5, True, coupe=cp, arbre=ch, pied=pz); colle(im, q, ox+14, yb+10); ys = yb+10-6+1; o = Image.new('RGBA', im.size); colle(o, ch, ox+14, ys-pz); a = np.array(o); a[max(0, round(ys-cp-7)):] = 0; im.alpha_composite(Image.fromarray(a))
    p = P_('la porte double'); colle(im, p, ox+14, yb+6); CM.accroche(im, round(ox+52), round(yb-10), 'feuille')
    fl = P_('le bac de fleurs du roi')
    for x in (-196, -98, 124, 222): bac(im, ox+x, zs-6, 84, x)
    colle(im, P_('3F'), ox-262, yb+2); bac(im, ox-262, yb+6, 44, 9)
    haie(im, ox-238, ox-60, zs+9, 4, 7, 1, (12, 27)); haie(im, ox+92, ox+264, zs+9, 9, 7, 2, (12, 27)); planche_(im, ox+14, zs-10, oy+12, 34); gens(im, [(ox-30, zs-4), (ox+66, zs-3), (ox+14, oy-14)]); return fin(im, ox, oy)
def bac(im, x, y, w, g=0):
    """un bac de bois long, plein de fleurs"""
    s = Toile(w+8, 44, 3); m = s.rect(-w//2, w//2, 0, 12); bordage(s, m, s.Z.astype(float)+1, 0, BO, 6, 30, abs(g)); s.noir(autour(m)); colle(im, s.image(), x, y+3); haie(im, x-w/2+8, x+w/2-8, y-13, abs(g)+3, 7, abs(g) % 3, pas=11)
# ------------------------------------------------------------------ le cachot
def cachot_():
    """le cachot : une coque de guerre à la retraite, rapiécée, verdie, enchaînée au ponton ; les cellules sont derrière des grilles, la roue descend une cage au ras de l'eau"""
    im, ox, oy = coque(600, 130, 104, etage=(40, 150), avant=(30, 120), bois=gam('16100e 2a1e18 463428 604a38 7c644c')); FE = [c[:3] for c in M.FER]; s = toile_de(im, ox, oy); X, Z = s.X, s.Z; co = np.array(im)[..., 3] > 250; fond_ = co.shape[0]-1-np.argmax(co[::-1], 0); zw = np.where(co.any(0), fond_, 0)[None, :]-np.mgrid[:im.height, :im.width][0]; pl = co & (Z < 70)
    for x0, z0, w, h, t in ((-236, 48, 46, 27, 3), (-20, 74, 62, 18, 2), (226, 14, 40, 27, 3)): m = s.rect(x0, x0+w, z0, z0+h) & co & (zw > 2); R = (Z-z0)//9; s.met(m, BO, np.where((Z-z0) % 9 == 0, 0, np.where(R % 2, t, t-1))); s.noir(autour(m)); [s.met(m & (np.abs(X-x0-d) < 1) & ((Z-z0) % 9 == 5), FE, 4) for d in (4, w-5)]
    # la mousse et les coquillages à la ligne d'eau
    b = pl & (zw < 8+4*np.sin(X*.07)+3*np.sin(X*.19+1)) & (np.abs(X) < 262); s.met(b, t3('10241a 1c3c28 30583a 4c7c4c 78a468'), np.where((X*3+Z*5) % 11 < 3, 3, np.where((X+Z*3) % 7 < 2, 1, 2))); R = np.random.RandomState(4)
    for i in range(60): x, z = R.randint(-216, 240), R.randint(3, 15); d = np.hypot(X-x, zw-z); e = (d < 2.7) & pl; s.met(e, CREM, np.where(X-x+zw-z > 0, 3, 1)); s.noir((d < .6) & pl)
    for x in (-196, -138, 62, 104, 146, 188):
        v = s.rect(x-9, x+10, 76, 90); s.met(v, [gam('16100e 2a1e18 463428 604a38 7c644c')[i][:3] for i in range(5)], np.where((X-x+9) % 6 == 0, 1, 3)); s.noir(autour(v)); [s.met(s.rect(x+d, x+d+2, 78, 88), FE, 3) for d in (-7, 6)]
    tr = (np.hypot((X-244)/22, (Z-62)/15)+.16*np.sin(X*.9)+.12*np.sin(Z*1.3) < 1); bordage(s, tr, X+900., 0, t3('0c0806 1a120e 2a1e16 3a2a1e 4c3a2a'), 9, 300, 5); [s.met(tr & (np.abs(X-x) < 3), BO, np.where(X > x, 2, 1)) for x in (232, 250)]; s.noir(autour(tr))
    ajoute(im, s); g_ = cellule()
    for x in (-158, -104, 42, 100, 158): colle(im, g_, ox+x, oy-20)
    h_ = porte_garde(); colle(im, h_, ox-46, oy-8)
    yb = oy-104-20; C_ = Image.fromarray(CA.cage(3)).convert('RGBA'); P = SOMB
    # le mât du milieu est cassé, son bout pend ; l'autre garde une voile en loques ; la grue
    barre(im, ox-40, yb-20, ox-40, yb-180, 15, P); barre(im, ox-38, yb-176, ox+66, yb-96, 11, P); s = toile_de(im, ox, oy)
    for k, (x, z) in enumerate(((-46, 302), (-41, 310), (-36, 304))): e = (np.abs(X-x) < 2.6) & (Z > 296) & (Z < z+8); s.met(e, VIEUX, 2+k % 2); s.noir(autour(e))
    ajoute(im, s); corde(im, ox+66, yb-96, ox+40, yb-36, 4)
    barre(im, ox+170, yb-30, ox+170, yb-300, 14, P); loques(im, ox+170, yb-276, 176, 120); barre(im, ox+78, yb-278, ox+262, yb-270, 9, P); corde(im, ox+170, yb-300, ox+78, yb-280); corde(im, ox+170, yb-300, ox+262, yb-274)
    barre(im, ox-166, yb-6, ox-166, yb-196, 13, P); barre(im, ox-166, yb-70, ox-322, yb-190, 9, P); corde(im, ox-166, yb-192, ox-322, yb-190, 6); corde(im, ox-322, yb-188, ox-322, oy-86); colle(im, C_, ox-322, oy-32); r = Image.fromarray(CA.roue(34, 3)).convert('RGBA'); colle(im, r, ox-116, yb+2); corde(im, ox-166, yb-192, ox-116, yb-50)
    for x in (62, 104): q = net(rends(F.ecoutille(0, 0, 0, 36, 24, True), 60, 60, bas=14)[0]); colle(im, q, ox+x, yb+10)
    T = P_('le tonneau'); [colle(im, T, ox+x, yb+y) for x, y in ((214, -36), (230, -30))]; colle(im, P_('les caisses'), ox-230, yb-12); colle(im, C_, ox+14, yb+2)
    planche_(im, ox-46, oy-10, oy+14, 30); colle(im, G.fanal(50), ox+250, yb-22); gens(im, [(ox-70, yb+2), (ox+192, yb-32)]); chaine(im, ox-238, oy-58, ox-214, oy+4); chaine(im, ox+248, oy-58, ox+226, oy+4)
    an = P_("l'ancre du port"); return fin(im, ox, oy)
def cellule():
    """la grille validée ; derrière les barreaux, le fond de planches, la paille et la banquette"""
    g = P_("la grille d'une cellule"); a = np.array(g); h, w = a.shape[:2]; Y, X = np.mgrid[:h, :w]; n = (a[..., :3].max(-1) < 60) & (a[..., 3] > 0) & (X > 6) & (X < w-7) & (Y > 7) & (Y < h-3); v = np.pad(n, 1); n &= (v[:-2, 1:-1] & v[2:, 1:-1]) | (v[1:-1, :-2] & v[1:-1, 2:]); T = np.array(t3('140c0a 2a1c14 3c2a1c 54402a 8a6c34')); t = np.where(Y > h-11, np.where((X*3+Y*5) % 7 < 3, 4, 3), np.where(Y > h-17, 2, np.where(Y % 7 == 0, 0, np.where((Y//7+X//9) % 3 == 0, 2, 1)))); t = np.where((X < 10) & (Y <= h-17), 0, t); a[n, :3] = T[t][n]; return Image.fromarray(a)
def porte_garde():
    """la porte basse du cachot : la grille validée, dans un cadre de fer"""
    return P_('la porte de bois')
def chaine(im, x0, y0, x1, y1):
    l = math.hypot(x1-x0, y1-y0); n = int(l//6); s = toile_de(im, 0, 0); FE = [c[:3] for c in M.FER]; Y, X = np.mgrid[:im.height, :im.width]
    for k in range(n+1):
        x, y = x0+(x1-x0)*k/n, y0+(y1-y0)*k/n+6*math.sin(math.pi*k/n); d = np.hypot((X-x)/(3.2 if k % 2 else 1.7), (Y-y)/4.6); s.noir((d < 1.3)); s.met((d < 1) & ((d > .45) | (k % 2 == 0)), FE, np.where(X > x, 4, 2))
    ajoute(im, s)
def loques(im, x, y, w, h):
    """une voile en loques, grise, trouée"""
    s = toile_de(im, x, y); X, Z = s.X, -s.Z.astype(float); R = np.random.RandomState(6); n = w//6+2; b = np.interp(X, np.arange(n)*6-w/2, h*(.45+.5*R.rand(n))); m = (np.abs(X) < w/2-4-Z*.05) & (Z > 0) & (Z < b)
    for cx, cz, r in ((-44, 46, 11), (30, 30, 8), (50, 62, 10), (-10, 68, 7)): m &= np.hypot((X-cx)*(1+.2*np.sin(Z)), Z-cz) > r
    T = t3('4c463e 7a7062 a09480 bcb09a d4cab4'); s.met(m, T, np.where((X+200) % 30 < 7, 1, np.where((X+200) % 30 > 20, 3, 2))); p = m & (np.abs(X+58) < 15) & (np.abs(Z-34) < 12); s.met(p, VI, 1+(X+Z > -24)); q = m & autour(p); s.met(q & ((X+Z) % 4 < 2), CREM, 3); s.noir(autour(m)); ajoute(im, s)
# ------------------------------------------------------------------ des morceaux pour les palais et les dortoirs
CHAUD = t3('2a140a 4a2612 6e3c1c 98602e c48c48'); DUR = t3('241208 3e2212 5c381e 7c5230 a07446')
def creux(s, m, x0, x1, z0, z1, g=1, tapis=None, lampes=()):
    """le dedans d'un creux : le mur du fond en planches, les côtés plus sombres, le plancher éclairé ; jamais un aplat"""
    Z = s.Z-z0; sol = 9; bordage(s, m, s.X+900., 0, DUR, 11, 400, g); b = m & (Z > sol); s.met(b & ((s.X+900) % 11 < 1), DUR, 0)
    for lx, lz in lampes: d = np.hypot(s.X-lx, (s.Z-lz)*1.15); q = b & (d < 34); a = s.a[q, :3].astype(float); f = np.where(d[q] < 13, .34, np.where(d[q] < 23, .2, .09))[:, None]; s.a[q, :3] = (a*(1-f)+np.array((248, 184, 84))*f).astype(np.uint8)
    s.met(m & (Z <= sol), CHAUD, np.where(Z == sol, 1, np.where((s.X+(Z//4)*23) % 46 == 0, 1, np.where(Z % 4 == 0, 2, 3))))
    if tapis: s.met(m & (Z <= sol-2) & (Z >= 0) & (np.abs(s.X-tapis[0]) < tapis[1]), VI, np.where(np.abs(s.X-tapis[0]) > tapis[1]-3, 4, 2))
    o = m & ((Z > z1-z0-7) | (s.X > x1-6)); s.a[o, :3] = (s.a[o, :3]*.55).astype(np.uint8); s.noir(autour(m))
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
def foc(im, A_, B_, C__, n=7, g=0, creuse=.16):
    """une voile à trois pointes : A en haut, B et C en bas ; des bandes qui partent du haut, les bords creusés par le vent"""
    (ax, ay), (bx, by), (cx, cy) = A_, B_, C__; Y, X = np.mgrid[:im.height, :im.width].astype(float); t = np.clip((Y-ay)/(max(by, cy)-ay), 0, 1); w = cx-bx
    f = lambda x0, y0, x1, y1, s_: x0+(x1-x0)*np.clip((Y-y0)/(y1-y0), 0, 1)+s_*abs(w)*creuse*4*np.clip((Y-y0)/(y1-y0), 0, 1)*(1-np.clip((Y-y0)/(y1-y0), 0, 1))
    xl, xr = f(ax, ay, bx, by, 1), f(ax, ay, cx, cy, 0); u = (X-xl)/np.maximum(xr-xl, 1); yb = by+(cy-by)*np.clip(u, 0, 1)-26*np.sin(np.pi*np.clip(u, 0, 1)); m = (Y >= ay) & (Y <= yb) & (u >= 0) & (u < 1); s = toile_de(im, 0, 0); k = np.floor(u*n).astype(int); v = u*n-k; j = np.where(v > .7, 3, np.where(v < .22, 1, 2))
    s.met(m & (k % 2 == 0), CREM, np.minimum(j+1, 4)); s.met(m & (k % 2 == 1), VI, j); b = m & (yb-Y < 8); s.met(b, CY, np.where(yb-Y > 5, 4, 3)); s.noir(autour(b) & m); s.noir(autour(m)); ajoute(im, s)
def antenne(im, x0, y0, x1, y1, w=9): barre(im, x0, y0, x1, y1, w)
# ------------------------------------------------------------------ quatre palais
def large(L, l, H, etages, avant, mats, haut=300):
    o, ox, oy = G.profil(L=L, l=l, H=H, etages=etages, avant=avant, mats=mats, voiles=(), canots=(), fenetres=False, vison=True); im = Image.new('RGBA', (o.width, o.height+haut)); im.paste(o, (0, haut)); return im, ox, oy+haut
def frise(s, x0, x1, z, h=14): b = s.rect(x0, x1, z, z+h); G.ecaille(s, b, VI, 14, 7); G.moulure(s, s.rect(x0, x1, z-5, z), z-5); [s.noir(s.rect(x0, x1, q, q+1)) for q in (z-1, z-6, z+h)]
def proue(im, ox, oy, x, z): f = G.figure_de_proue(); im.alpha_composite(f, (round(ox+x)-46, round(oy-z)))
def palais1():
    """1. la cour ouverte : tout le flanc du navire s'ouvre sur la grande salle ; du quai, on voit la cour, les lustres, le trône"""
    H = 192; im, ox, oy = large(1060, 190, H, ((H+44, 250),), (34, 210), ((-250, 300, 150), (30, 470, 260), (270, 330, 190))); s = toile_de(im, ox, oy); x0, x1, z0, z1 = -290, 300, 58, 170; bw = 88; cx = 5
    X, Z = s.X, s.Z; c = ((X-x0) % bw)-bw/2; arc = (Z < z1-34) | (np.hypot(c/(bw/2-4), (Z-z1+34)/34) < 1); m = s.rect(x0, x1, z0, z1); m = m & arc & ((np.abs(c) < bw/2-4) | (Z < z1-34)); m = s.rect(x0, x1, z0, z1)
    creux(s, m, x0, x1, z0, z1, 3, (cx, 40), [(cx+k, 104) for k in (-211, -126, 126, 211)]); im.alpha_composite(s.image()); E = G.fort.etendard('port')
    for k in (-253, -169, 169, 253): colle(im, E, ox+cx+k, oy-z0-46)
    s = toile_de(im, ox, oy)
    for k in range(4): w = 62-k*11; b = s.rect(cx-w, cx+w, z0+4+k*5, z0+9+k*5); s.met(b, CREM, np.where(s.Z-z0-4-k*5 > 2, 4, 2)); s.noir(autour(b)); t = b & (np.abs(s.X-cx) < 16); s.met(t, VI, np.where(s.Z-z0-4-k*5 > 2, 3, 2))
    ajoute(im, s); colle(im, G.coquille_eclairee(34), ox+cx, oy-z0-22); trone = P_('le coffre'); s = toile_de(im, ox, oy); d = s.rect(cx-11, cx+11, z0+24, z0+56); s.met(d, VI, np.where(s.X > cx+4, 3, 2)); o = d & ((np.abs(s.X-cx) > 8) | (s.Z > z0+52)); s.met(o, OR_, 3); s.noir(autour(d)); b = s.rect(cx-14, cx+14, z0+24, z0+36); s.met(b, OR_, np.where(s.Z > z0+32, 4, 2)); s.noir(autour(b)); ajoute(im, s)
    for k in (-211, -126, 126, 211): lustre(im, ox+cx+k, oy-z1+2)
    gens(im, [(ox+cx+dx, oy-z0-dz) for dx, dz in ((-240, 3), (-206, 5), (-150, 2), (-112, 4), (-76, 3), (80, 2), (110, 5), (150, 3), (196, 2), (240, 4))]); colle(im, _G[1], ox+cx, oy-z0-32)
    s = toile_de(im, ox, oy)
    for k in range(8): poteau_(s, round(x0+(x1-x0)*k/7)+(3 if k == 0 else -3 if k == 7 else 0), z0-2, z1+2, 10, CREM) if abs(x0+(x1-x0)*k/7-cx) > 50 else None
    for a, b in ((x0, cx-56), (cx+56, x1)): q = s.rect(a, b, z0-3, z0+13); G.balustres(s, q, z0-3, 16)
    bo = s.rect(x0-8, x1+8, z1-4, z1+5); G.moulure(s, bo, z1-4); s.noir(autour(bo)); pl = s.rect(x0-8, x1+8, z0-12, z0-3); G.moulure(s, pl, z0-12); s.noir(autour(pl))
    for k in range(5): w = 50+k*2; b = s.rect(cx-w, cx+w, z0-4-(k+1)*4, z0-k*4-2); s.met(b, CREM, np.where((s.Z-z0) % 4 == 2, 4, 2)); s.noir(s.rect(cx-w, cx+w, z0-4-(k+1)*4, z0-3-(k+1)*4)); t = b & (np.abs(s.X-cx) < 20); s.met(t, VI, np.where((s.Z-z0) % 4 == 2, 4, 2)); s.noir(s.rect(cx-w-1, cx-w, z0-22, z0-2) | s.rect(cx+w, cx+w+1, z0-22, z0-2))
    ajoute(im, s); [colle(im, G.croisee(21, 34), ox+x, oy-60) for x in (330, 374, 418)]; [colle(im, G.croisee(21, 34), ox+x, oy-108) for x in (330, 374, 418)]; [colle(im, G.croisee(21, 34), ox+x, oy-196) for x in (316, 360, 404, 448)]
    [G.haubans_(im, ox+x, y, [ox+x+k for k in (-58, -34, 34, 58)], oy-H-14) for x, y in ((-270, oy-H-280), (-30, oy-H-330), (250, oy-H-260))]; gens(im, [(ox-130, oy-H-40), (ox+110, oy-H-54)])
    proue(im, ox, oy, -530, H+175); colle(im, G.fanal(54), ox+500, oy-H-84); return fin(im, ox, oy)
def roue_(r, tambour=True):
    """la grande roue à aubes : douze rayons, deux jantes, des pales ; le haut passe sous un arc d'écailles"""
    s = Toile(2*r+90, 2*r+90, r+44); X, Z = s.X+.5, s.Z+.5; d = np.hypot(X, Z); a = (np.degrees(np.arctan2(Z, X))+360) % 360; L = X+Z
    fo = d < r-4; bordage(s, fo, Z+400., 0, t3('140c08 20140c 2e1e12 3c2818 503820'), 10, 60, 2)
    n = 20; f = np.abs((a % (360/n))-180/n)*np.pi/180*d; p = (f < 5) & (d > r-16) & (d < r+13); s.met(p, BO, np.where(d > r+9, 1, np.where(L > 0, 3, 2))); s.noir(autour(p) & (s.a[..., 3] == 0) | (autour(p) & (d > r-16)))
    f = np.abs((a % 36)-18)*np.pi/180*d; y = (f < 5) & (d < r-6); s.met(y, BO, np.where(f < 1.6, 3, 2)); s.noir(autour(y) & (d < r-4))
    for e, w in ((r-10, 9), (r*.56, 6)): j = (np.abs(d-e) < w/2+.5); s.met(j, BO, np.where(a % 18 < 180/np.pi/e*1.4, 0, np.where(L > e*.3, 4, np.where(L < -e*.6, 2, 3)))); s.noir(autour(j)); 
    for q in range(20): cx, cz = (r-10)*math.cos(math.radians(q*18+9)), (r-10)*math.sin(math.radians(q*18+9)); k = np.hypot(X-cx, Z-cz) < 2; s.met(k, [c[:3] for c in M.FER], 4)
    h = d < 20; s.met(h, OR_, np.where(d > 15, 2, np.where(L > 5, 4, 3))); s.noir(autour(h)); k = (d < 14); s.met(k, VI, np.where(L > 4, 3, 2)); s.noir(autour(k) & h); k = d < 5; s.met(k, OR_, 4); s.noir(autour(k))
    if tambour:
        t = (d > r-22) & (d < r+32) & (Z > r*.18); s.met(t, VI, 2); R_ = d-(r-22); ecailles_(s, t, (a+0)*np.pi/180*r, R_, VI, 17, 12, 3)
        for e in (r-22, r+28): b = (d > e-1) & (d < e+6) & (Z > r*.18); s.met(b, OR_, np.where(d-e > 3, 4, 2)); s.noir(autour(b))
        for g in (-1, 1): b = (np.abs(X-g*(r+5)) < 34) & (Z > r*.18-10) & (Z < r*.18+2); s.met(b, OR_, np.where(Z > r*.18-3, 4, 2)); s.noir(autour(b))
    else: pass
    return s.image(), s.cx, s.sol
def palais2():
    """2. les grandes roues : le palais avance tout seul, avec deux roues à aubes ; entre elles, des galeries sur trois étages"""
    H = 112; im, ox, oy = large(1100, 190, H, ((H+36, 170),), (32, 200), (), 480); s = toile_de(im, ox, oy); xg, xd, r = -236, 306, 104; cx = (xg+xd)//2; T = t3('3c2212 5e3a20 845630 a8743e cc9a60')
    z = 30; lar = [(206, 92), (184, 72), (146, 66), (100, 60)]
    for k, (w, h) in enumerate(lar):
        m = s.rect(cx-w, cx+w, z, z+h); bordage(s, m, s.Z.astype(float), 0, T, 8, 80, k); s.noir(autour(m))
        if k: 
            g = s.rect(cx-w+12, cx+w-12, z+12, z+h-10); creux(s, g, cx-w+12, cx+w-12, z+12, z+h-10, k, None, [(cx+q, z+40) for q in range(-w+40, w-20, 66)]); n = round((2*w-24)/34)
            for q in range(n+1): poteau_(s, round(cx-w+15+(2*w-30)*q/n), z+12, z+h-10, 6, CREM)
            b = s.rect(cx-w+6, cx+w-6, z+6, z+22); G.balustres(s, b, z+6, 16); s.noir(autour(b))
        zt = z+h; t = (s.Z >= zt-4) & (s.Z < zt+16) & (np.abs(s.X-cx) < w+12-(s.Z-zt)*.5); ecailles_(s, t, s.X.astype(float), s.Z-zt+4., VI, 15, 10, k); s.noir(autour(t)); b = s.rect(cx-w-13, cx+w+14, zt-8, zt-3); G.moulure(s, b, zt-8); s.noir(autour(b)); z = zt+14
    ajoute(im, s)
    for k in range(1, 3): zz = 30+92+14+(72+14 if k == 2 else 0); w = lar[k][0]; gens(im, [(ox+cx+q, oy-zz-20) for q in ((-90, 40, 120) if k == 1 else (-70, 10))]); s = toile_de(im, ox, oy); b = s.rect(cx-w+6, cx+w-6, zz+6, zz+22); G.balustres(s, b, zz+6, 16); s.noir(autour(b)); ajoute(im, s)
    s = toile_de(im, ox, oy); zz = z; d = (np.abs(s.X-cx) < 84) & (s.Z >= zz-2) & (s.Z < zz+74*np.sqrt(np.clip(1-((s.X-cx)/84)**2, 0, 1))); ecailles_(s, d, (s.X-cx)*(1+.004*(s.Z-zz)), s.Z-zz+2., VI, 15, 10, 9); s.noir(autour(d)); b = s.rect(cx-88, cx+88, zz-6, zz+1); G.moulure(s, b, zz-6); s.noir(autour(b)); ajoute(im, s); colle(im, G.fanal(58), ox+cx, oy-zz-70); colle(im, G.coquille_eclairee(30), ox+cx, oy-zz-4)
    for x in (xg, xd): q, a, b = roue_(r); im.alpha_composite(q, (ox+x-a, oy-118-b))
    colle(im, G.portail(72, 82), ox+cx, oy-22); [colle(im, G.fort.etendard('port'), ox+cx+q*84, oy-44) for q in (-1, 1)]; [colle(im, G.croisee(21, 36), ox+cx+q, oy-54) for q in (-176, -136, 136, 176)]
    s = toile_de(im, ox, oy)
    for k in range(4): w = 44+k*3; b = s.rect(cx-w, cx+w, 20-(k+1)*5, 20-k*5); s.met(b, CREM, np.where((s.Z) % 5 > 2, 4, 2)); s.noir(s.rect(cx-w, cx+w, 20-(k+1)*5, 21-(k+1)*5)); s.noir(s.rect(cx-w-1, cx-w, 0, 20) | s.rect(cx+w, cx+w+1, 0, 20))
    ajoute(im, s); [colle(im, G.oeil(15), ox+x, oy-56) for x in (470,)]; F.flamme(im, ox+cx, oy-zz-128, G.OR, 60); proue(im, ox, oy, -550, H+173); colle(im, G.fanal(54), ox+516, oy-H-70); return fin(im, ox, oy)
def tourmat(r, h, n, g=0, toit=1.5):
    """une tour ronde de planches qui sert de mât : un ruban de fenêtres monte en tournant, un balcon, un grand toit d'écailles"""
    ht = round(r*2*toit); s = Toile(2*r+70, h+ht+50, 16); X, Z = s.X+.5, s.Z.astype(float); q = np.clip(X/r, -1, 1); cb = np.sqrt(1-q*q); zz = Z+cb*r*.22; m = (np.abs(X) < r) & (zz >= 0) & (Z < h); an = np.arcsin(q); T = t3('3c2212 5e3a20 84562e a87440 cc9a60'); u = s.X.copy(); s.X = (an*r).astype(int); bordage(s, m, zz, 0, T, 9, 72, g); s.X = u
    o = m & (q < -.62); s.a[o, :3] = (s.a[o, :3]*.72).astype(np.uint8); o = m & (q > .5) & (q < .84); s.a[o, :3] = np.minimum(255, s.a[o, :3]*1.14).astype(np.uint8); pas = h/n
    zs = (zz-an/np.pi*pas*.9) % pas; b = m & (zs < 13) & (zz > 12) & (zz < h-14); s.met(b, VI, np.where(zs > 10, 3, 2)); s.noir(autour(b) & m); c = m & (zs > 13) & (zs < 17) & (zz > 16) & (zz < h-10); s.met(c, OR_, np.where(zs > 15, 4, 2)); s.noir(autour(m)); im = s.image()
    for k in range(n*3):
        aa = (k % 3-1)*.82; z = (k//3)*pas+aa/np.pi*pas*.9+pas*.34; w = round(21*math.cos(aa)**.8)
        if 30 < z < h-92: v = G.croisee(w, 34, jambe=3 if w > 16 else 2); colle(im, v, s.cx+r*math.sin(aa), s.sol-z+math.cos(aa)*r*.22)
    s.a = np.array(im)
    def anneau(z0, e, rr, ep=9): qq = np.clip(X/rr, -1, 1); z = Z+np.sqrt(1-qq*qq)*rr*.22; b = (np.abs(X) < rr) & (z >= z0) & (z < z0+ep); s.met(b, OR_, np.where(z-z0 > ep-3, 4, np.where(z-z0 < 2, 1, np.where(qq > .3, 3, 2)))); s.noir(autour(b))
    zb = h-44; rb = r+13; qq = np.clip(X/rb, -1, 1); z = Z+np.sqrt(1-qq*qq)*rb*.22; b = (np.abs(X) < rb) & (z >= zb) & (z < zb+18); s.met(b, CREM, np.where((np.arcsin(qq)*rb+900) % 9 < 4, 3, 0)); o = b & ((np.arcsin(qq)*rb+900) % 9 >= 4); s.met(o, FON, 1); s.noir(autour(b)); anneau(zb-9, 0, rb, 9); anneau(zb+17, 0, rb, 5)
    R_ = r+15; t = np.clip((Z-h+10)/ht, 0, 1); rr = R_*(1-t)**1.25; qq = np.clip(X/np.maximum(rr, 1), -1, 1); z = Z-h+10+np.sqrt(1-qq*qq)*rr*.22; m = (np.abs(X) < rr) & (z >= 0) & (Z < h-10+ht); ecailles_(s, m, np.arcsin(qq)*R_*.9*np.maximum(.35, 1-t), z, VI, 15, 10, g); o = m & (qq < -.5); s.a[o, :3] = (s.a[o, :3]*.76).astype(np.uint8); o = m & (qq > .35) & (qq < .8); s.a[o, :3] = np.minimum(255, s.a[o, :3]*1.16).astype(np.uint8); s.noir(autour(m)); anneau(h-16, 0, R_, 8)
    b = np.hypot(X, Z-h+10-ht) < 7; s.met(b, OR_, np.where(X > 0, 4, 2)); s.noir(autour(b)); return s.image(), s.cx, s.sol, h-10+ht+6
def palais3():
    """3. les tours-mâts : trois tours rondes sortent de la coque à la place des mâts ; les voiles sont tendues entre elles"""
    H = 124; im, ox, oy = large(1100, 190, H, ((H+40, 210),), (34, 210), (), 620); yb = oy-H-54; D = [(-230, 46, 260, 3, 2), (40, 62, 430, 4, 5), (330, 50, 320, 3, 8)]; I = {x: tourmat(r, h, n, g) for x, r, h, n, g in D}; top = {x: yb-I[x][3] for x, *_ in D}
    B_ = (ox-690, oy-H-122); foc(im, (ox-230, top[-230]+40), (ox-640, oy-H-100), (ox-250, yb-96), 7, creuse=.0); foc(im, (ox+36, top[40]+50), (ox-176, yb-60), (ox+26, yb-60), 5, creuse=.1); foc(im, (ox+326, top[330]+40), (ox+114, yb-60), (ox+316, yb-60), 5, creuse=.1)
    for x, *_ in D: q, a, b, _t = I[x]; im.alpha_composite(q, (ox+x-a, yb-b)); F.flamme(im, ox+x, top[x]-4, G.OR if x == 40 else VIOLET, 54)
    s = toile_de(im, ox, oy); frise(s, -390, 420, H-22); ajoute(im, s); colle(im, G.portail(74, 84), ox+40, oy-18); colle(im, G.coquille_eclairee(34), ox+40, oy-103); [colle(im, G.fort.etendard('port'), ox+40+q*86, oy-36) for q in (-1, 1)]; [colle(im, G.loggia(190, 54, 5), ox+40+q*226, oy-36) for q in (-1, 1)]; [colle(im, G.croisee(21, 32), ox+x, oy-H-3) for x in (380, 424, 468)]
    gens(im, [(ox-120, yb+34), (ox+190, yb+30), (ox-330, yb+4)]); proue(im, ox, oy, -550, H+175); colle(im, G.fanal(54), ox+520, oy-H-76); return fin(im, ox, oy)
def vitrail_(w, h, g=0):
    """un grand vitrail : chaque éclat de verre a sa couleur ; la mer, le soleil qui se lève, le vison d'or au milieu"""
    Y, X = np.mgrid[:h, :w].astype(float); R = np.random.RandomState(g); p = 13; S = [(i*p+R.uniform(0, p), j*p+R.uniform(0, p)) for i in range(-1, w//p+2) for j in range(-1, h//p+2)]; D = np.full((h, w), 1e9); D2 = D.copy(); K = np.zeros((h, w), int); K2 = K.copy()
    vx, vy = X+0, Y+0
    for k, (sx, sy) in enumerate(S): d = np.hypot(vx-sx, vy-sy); n = d < D; j = ~n & (d < D2); K2 = np.where(n, K, np.where(j, k, K2)); D2 = np.where(n, D, np.minimum(D2, d)); D = np.where(n, d, D); K = np.where(n, k, K)
    def scene(x, y):
        cx, cy = w*.5, h*.46; d = math.hypot(x-cx, (y-cy)); a = math.degrees(math.atan2(cy-y, x-cx))
        for i, c in enumerate(('1c6c84', '24a8b8', '5cd8dc', '14788c')):
            yy = h*(.66+.09*i)-9*math.sin(x/34+i*1.7)
            if y < yy+h*.09+2 and y >= yy: return c
        if y > h*.7: return ('0c4858', '14788c', '1c6c84')[R.randint(0, 3)]
        if d < h*.27: return ('fff2b0', 'f8d468')[R.randint(0, 2)]
        if d < h*.37: return 'f0a838'
        r = int(a//13) % 2; f = d/(w*.5); return (('f8c860', 'e88830') if f < .45 else ('d86c50', 'a84880') if f < .75 else ('8460d0', '5c3ca4'))[r]
    C = np.array([gam(scene(*q))[0][:3] for q in S]); a = np.zeros((h, w, 4), np.uint8); c = C[K].astype(float); c = np.where((D[..., None] < 3.4), np.minimum(255, c*1.1+10), c); a[..., :3] = c; a[..., 3] = 255; Sa = np.array(S); dd = np.hypot(*(Sa[K]-Sa[K2]).transpose(2, 0, 1)); a[(D2**2-D**2)/(2*np.maximum(dd, 1)) < .75, :3] = FON[0]; return Image.fromarray(a)
def palais4():
    """4. le navire-vitrail : son flanc entier est un vitrail, la nuit il éclaire le port ; de grandes voiles pointues"""
    H = 190; im, ox, oy = large(1080, 190, H, ((H+38, 190),), (30, 210), (), 420); yb = oy-H-70
    for x, h, l in ((-200, 400, 300), (110, 520, 380), (380, 340, 210)): barre(im, ox+x, yb, ox+x, yb-h, 15); dx = l*.62; antenne(im, ox+x-dx, yb-h*.3, ox+x+l*.5, yb-h-30, 10); foc(im, (ox+x+l*.5-6, yb-h-20), (ox+x-dx+6, yb-h*.3+4), (ox+x+l*.42, yb-34), 9, creuse=-.0); F.flamme(im, ox+x, yb-h-8, G.OR, 50)
    x0, x1, z0, z1 = -310, 420, 40, H-24; v = np.array(vitrail_(x1-x0, z1-z0, 3)); s = toile_de(im, ox, oy); n = 5; bw = (x1-x0)/n; u = (s.X-x0) % bw-bw/2; m = s.rect(x0, x1, z0, z1); ho = 54; e = m & (np.abs(u) < bw/2-8) & ((s.Z < z1-ho) | (np.hypot(u/(bw/2-8), (s.Z-z1+ho)/(ho-7)) < 1)) & (s.Z >= z0+6)
    s.met(m, OR_, np.where((s.Z > z1-3), 4, 2)); bordage(s, m & ~e, s.Z.astype(float), 0, t3('3c2212 5e3a20 84562e a87440 cc9a60'), 8, 60, 2); g = np.zeros(m.shape, bool); g = autour(e); gg = g.copy(); [gg := gg | autour(gg | e) for _ in range(4)]; s.met(gg & m & ~e, OR_, np.where(s.X % 1 == 0, 3, 3)); s.noir(autour(gg | e) & m)
    yy, xx = np.nonzero(e); s.a[yy, xx] = v[np.clip(z1-1-s.Z[yy, xx], 0, v.shape[0]-1), np.clip(s.X[yy, xx]-x0, 0, v.shape[1]-1)]; s.noir(autour(e)); s.noir(autour(m))
    for k in range(1, n): poteau_(s, round(x0+k*bw), z0, z1, 10, OR_, True)
    frise(s, x0-30, x1+30, H-20); ajoute(im, s); q = Image.fromarray(np.array(G.fort.etendard('port'))); cx = round(x0+2.5*bw); colle(im, G.portail(64, 72), ox+cx, oy-30); [colle(im, G.croisee(21, 32), ox+x, oy-H-4) for x in (400, 440, 480)]
    gens(im, [(ox-60, yb+20), (ox+250, yb+30)]); proue(im, ox, oy, -540, H+171); colle(im, G.fanal(60), ox+512, oy-H-74); return fin(im, ox, oy)
# ------------------------------------------------------------------ quatre dortoirs
def niche(w, h, k=0, g=0):
    """une couchette dans le flanc : le fond de planches, le matelas, l'oreiller, le rideau plus ou moins tiré"""
    s = Toile(w+6, h+6, 3); x0, x1 = -w//2, -w//2+w; m = s.rect(x0, x1, 0, h); bordage(s, m, s.X+900., 0, DUR, 9, 400, g); s.met(m & (s.Z > h-5), DUR, 0); b = s.rect(x0+1, x1-1, 0, 5); s.met(b, BO, np.where(s.Z > 3, 4, 2)); q = s.rect(x0+3, x1-3, 5, 11); s.met(q, CREM, np.where(s.Z > 8, 4, 2)); c = s.rect(x0+15, x1-3, 5, 13); s.met(c, (VI, CY, t3('5c1414 8c2420 b83c30 d86050 f09080'))[k % 3], np.where(s.Z > 10, 3, np.where((s.X+900) % 9 < 1, 1, 2))); s.noir(autour(q | c) & m); o = s.rect(x0+4, x0+14, 10, 15); s.met(o, CREM, 4); s.noir(autour(o) & m)
    if g % 3 == 0: t = np.hypot(s.X-x0-9, s.Z-17) < 5; s.met(t, t3('3c2010 7c4a20 e8b088 f4c8a4 fff0e0'), np.where(s.Z > 18, 1, 3)); s.noir(autour(t) & m)
    l = (w*(.3, .55, .22, 1)[g % 4]); r = m & (s.X >= x1-l); v = np.sin(s.X*.9); s.met(r, (VI, CY, CREM)[(k+1) % 3], np.where(v > .4, 3, np.where(v < -.5, 1, 2))); s.noir(autour(r) & m); tr = s.rect(x0, x1, h-5, h-3); s.met(tr, OR_, 3); s.noir(autour(m)); return s.image()
def dortoir1():
    """1. le mur de couchettes : le flanc entier est fait de lits-placards à rideaux, trois rangs, des échelles devant"""
    H = 182; im, ox, oy = coque(640, 150, H, etage=(20, 92), avant=(20, 110)); s = toile_de(im, ox, oy); n = 8; w = 50; h = 36; x0 = -178
    f = s.rect(x0-8, x0+n*(w+4)+6, 34, 34+3*(h+7)+6); s.met(f, BO, 2); bordage(s, f, s.Z.astype(float), 0, BO, 8, 60, 3); s.noir(autour(f)); ajoute(im, s)
    for j in range(3):
        for i in range(n): colle(im, niche(w, h, i+2*j, i*3+j*5+(i*j) % 2), ox+x0+w/2+i*(w+4), oy-38-j*(h+7)+2)
    for i in (1.96, 5.96):
        x = ox+x0+i*(w+4); s = toile_de(im, x, oy); [poteau_(s, q, 26, 154, 3, BO, False) for q in (-7, 7)]; 
        for z in range(32, 152, 10): b = s.rect(-7, 8, z, z+3); s.met(b, BO, 3); s.noir(autour(b) & (np.abs(s.X) < 9) & (np.abs(s.X) < 6))
        ajoute(im, s)
    yb = oy-H-34
    for x, h_ in ((-120, 170), (150, 190)): barre(im, ox+x, yb, ox+x, yb-h_, 12); F.flamme(im, ox+x, yb-h_-6, VIOLET, 34)
    corde(im, ox-120, yb-120, ox+150, yb-130, 12); corde(im, ox-120, yb-70, ox+150, yb-76, 12)
    for j, yy in enumerate((-120, -70)):
        for k in range(8): drap_(im, ox-96+k*30, yb+yy+round(48*(.1+k/9)*(1-(.1+k/9)))-k-1, k+j*3)
    im.alpha_composite(Image.fromarray(np.zeros((1, 1, 4), np.uint8))); gens(im, [(ox-40, yb+14), (ox+200, yb+8)]); table(im, ox+70, yb+16); T = P_('le tonneau'); colle(im, T, ox-180, yb+12); colle(im, G.fanal(46), ox+286, oy-H-26); return fin(im, ox, oy)
def drap_(im, x, y, k):
    """du linge : une chemise, un drap, une couverture"""
    s = Toile(28, 34, 30); Z = -s.Z; T = (CREM, VI, CREM, CY)[k % 4]; m = (np.abs(s.X) < 9) & (Z >= 0) & (Z < 24) if k % 3 else ((np.abs(s.X) < 7) & (Z >= 0) & (Z < 20)) | ((np.abs(s.X) < 12) & (Z >= 0) & (Z < 7)); s.met(m, T, np.where((s.X+30) % 7 < 2, 1, 3)); s.noir(autour(m)); im.alpha_composite(s.image().transpose(0) if 0 else s.image(), (round(x)-14, round(y)-3))
def peniche(k=0, w=104, D=96):
    """une chambrée : une péniche amarrée le nez au ponton, son toit rond en bardeaux, sa porte et sa lampe"""
    s = Toile(w+50, D+190, 16); X, Z = s.X+.5, s.Z.astype(float); r = w/2; T = (t3('241446 3c2470 5c3ca4 8460d0 b498f0'), t3('0c3c4c 145c70 1c8498 48b4c0 a0e4e4'), t3('4a2c16 6e4422 966234 bc8448 dcaa70'), t3('20283c 34425c 50627e 7488a4 a4b6cc'), t3('4a2018 7a3822 a6552e cc7c46 e8aa70'))[k % 5]
    hz = 34; H = 50; arc = lambda e: np.sqrt(np.clip(1-(X/(r+e))**2, 0, 1)); top = hz+18+H*arc(4); t = (np.abs(X) < r+5) & (Z >= hz+20) & (Z < top+D); u = np.arcsin(np.clip(X/(r+5), -1, 1))*r; s2 = (Z-top)+400; bardeaux_(s, t, u, s2, T, 13, 10, k); o = t & (X < -r*.62); s.a[o, :3] = (s.a[o, :3]*.74).astype(np.uint8); o = t & (X > r*.3) & (X < r*.74); s.a[o, :3] = np.minimum(255, s.a[o, :3]*1.12).astype(np.uint8); s.noir(autour(t))
    co = (np.abs(X) < r+2) & (Z < hz+4) & (Z >= 0) & (Z > hz*(np.abs(X)/(r+2))**2.4*.92); bordage(s, co, Z-np.abs(X)*.16+300, 0, BO, 8, 70, k+2, np.where(X > r*.4, 1, np.where(X < -r*.5, -1, 0))); b = co & (Z > hz-8) & (Z < hz-1); s.met(b, VI, np.where(Z > hz-4, 3, 2)); s.noir(autour(b) & co); s.noir(autour(co)); e = s.rect(-4, 5, -2, hz+12); s.met(e, BO, np.where(X > 1, 3, 2)); s.noir(autour(e))
    f = (np.abs(X) < r-2) & (Z >= hz+4) & (Z < hz+18+(H-5)*arc(0)); bordage(s, f, X+900., 0, BO, 9, 400, k+6); s.noir(autour(f)); a = (np.abs(X) < r+5) & (Z >= hz+14) & (Z < top) & (Z > hz+18+(H-5)*arc(-1)-1) ; s.met(a, FON, np.where(X > 0, 4, 2)); s.noir(autour(a) & ~a); im = s.image(); p = P_('la porte de bois'); colle(im, p, s.cx-16, s.sol-hz-3); colle(im, G.oeil(11), s.cx+24, s.sol-hz-22); ch = net(rends(FA.cheminee(0, -2, 0, 30, 'port', 1, w=11), 50, 90, bas=20)[0]); colle(im, ch, s.cx+22, s.sol-hz-18-H-D+34); return im, s.cx, s.sol
def dortoir2():
    """2. la flottille : une péniche par chambrée, serrées bord à bord, le nez au ponton ; on en ajoute une quand la garde grandit"""
    n = 5; pas = 122; im = Image.new('RGBA', (n*pas+120, 400)); ox, oy = im.width//2, 360
    for k in range(n):
        q, a, b = peniche((2, 0, 1, 3, 4)[k]); x = ox+round((k-(n-1)/2)*pas); im.alpha_composite(q, (x-a, oy-b-(6 if k % 2 else 0)))
    im = fin(im, ox, oy); im, ox, oy = im
    for k in range(n-1): x = ox+round((k-(n-1)/2+.5)*pas); corde(im, x-30, oy-176, x+30, oy-180, 9); [drap_(im, x-14+j*28, oy-172, k+j) for j in (0, 1)]
    return im, ox, oy
def dortoir3():
    """3. l'arche : un gros bateau rond, couvert d'un bout à l'autre par un seul toit de bardeaux percé de lucarnes ; la grande porte s'ouvre en rampe"""
    H = 84; im, ox, oy = coque(660, 160, H, etage=(1, 60), avant=(1, 60)); s = toile_de(im, ox, oy); X, Z = s.X.astype(float), s.Z.astype(float); xl, xr = -300., 322.; c = (xl+xr)/2; L = (xr-xl)/2; t = (X-c)/L; zb = H-2+34*np.abs(t)**3; zt = H+182+26*t*t; lar = np.clip((Z-zb)/(zt-zb), 0, 1); m = (Z >= zb) & (Z < zt) & (np.abs(t) < 1-.13*lar**1.3)
    CH = t3('38200f 5e3c20 86592f ad7a42 cf9c60'); bardeaux_(s, m, X*(1+.1*lar), Z-zb+900, CH, 14, 10, 4); o = m & (lar > .86); s.a[o, :3] = np.minimum(255, s.a[o, :3]*1.12).astype(np.uint8); s.noir(autour(m)); f = (Z >= zt-3) & (Z < zt+7) & (np.abs(t) < .885); s.met(f, BO, np.where(Z-zt > 3, 4, np.where((X+900) % 40 < 1, 0, 2))); s.noir(autour(f)); b = (Z >= zb-6) & (Z < zb+2) & (np.abs(t) < 1); s.met(b, VI, np.where(Z-zb > -1, 4, 2)); s.noir(autour(b)); ajoute(im, s)
    for j, (z, N) in enumerate(((H+28, 6), (H+98, 5))):
        for i in range(N): lucarne(im, ox+c+(i-(N-1)/2)*92, oy-z, (VI, CY)[(i+j) % 2])
    for x in (-190, 30, 236): ch = net(rends(FA.cheminee(0, -2, 0, 44, 'port', 1, w=15), 60, 110, bas=20)[0]); colle(im, ch, ox+x, oy-H-182+24)
    s = toile_de(im, ox, oy); d = (np.abs(X-20) < 34) & (Z >= 10) & (Z < 62); creux(s, d, -14, 54, 10, 62, 4, None, [(20, 44)]); r = (Z < 12) & (Z > -14) & (np.abs(X-20) < 34+(12-Z)*.4); s.met(r, BO, np.where((Z+20) % 6 == 0, 0, np.where((Z+20) % 6 == 5, 4, 3))); s.noir(autour(r)); ajoute(im, s); q = P_('le lit'); [colle(im, q.crop((0, 12, q.width, q.height)).resize((q.width, q.height-12), 0), ox+x, oy-14) for x in ()]
    gens(im, [(ox+10, oy-14), (ox+36, oy-16)]); [colle(im, G.croisee(17, 26), ox+x, oy-24) for x in (-196, -156, -116, -76, 104, 144, 184, 224)]; return fin(im, ox, oy)
def lucarne(im, x, y, T):
    """une lucarne : sa fenêtre allumée, ses volets, son petit toit pointu"""
    s = Toile(64, 74, 6); m = s.rect(-16, 17, 0, 30); bordage(s, m, s.X+900., 0, BO, 7, 300, 2); s.noir(autour(m)); d = s.Z-26; t = (d >= 0) & (d < 30) & (np.abs(s.X) < 27-d*.9) ; bardeaux_(s, t, s.X.astype(float), d.astype(float), T, 9, 7, 3); s.noir(autour(t)); im_ = s.image(); colle(im_, G.croisee(17, 23), s.cx, s.sol-3); colle(im, im_, x, y+6)
def dortoir4():
    """4. la ronde : un bateau tout rond ; trois galeries de portes et de fenêtres l'une sur l'autre, un grand toit d'écailles"""
    im = Image.new('RGBA', (560, 680)); ox, oy = 280, 640; s = toile_de(im, ox, oy); X, Z = s.X+.5, s.Z.astype(float); k_ = .24
    def rond(r): q = np.clip(X/r, -1, 1); return q, np.arcsin(q), Z+np.sqrt(1-q*q)*r*k_-170*k_, np.abs(X) < r
    R0 = 196; q, an, z, e = rond(R0); rr = R0*(.80+.2*np.clip((z+6)/46, 0, 1)**.6); m = (np.abs(X) < rr) & (z >= 0) & (z < 46); bordage(s, m, z, 0, BO, 9, 80, 3, np.where(q > .5, 1, np.where(q < -.55, -1, 0))); b = m & (z > 30) & (z < 38); s.met(b, VI, np.where(z > 35, 3, 2)); s.noir(autour(b) & m); s.noir(autour(m)); 
    zz = 46; im.alpha_composite(s.image()); OB = [(150, 74), (140, 70), (128, 66)]
    for j, (r, h) in enumerate(OB):
        s = toile_de(im, ox, oy); q, an, z, e = rond(r+28); pl = e & (z >= zz-6) & (z < zz+3+0) ; fl = (np.hypot(X/(r+28), (Z-170*k_-zz)/((r+28)*k_)) < 1) & (Z >= 0); s.met(fl, [c[:3] for c in PONT], np.where((X+900) % 9 < 1, 1, 3)); q2, an2, z2, e2 = rond(r); w = e2 & (z2 >= zz) & (z2 < zz+h); s.X = (an2*r).astype(int); bordage(s, w, z2, 0, DUR, 9, 60, j+2); s.X = np.mgrid[:im.height, :im.width][1]-ox; s.noir(autour(w)); ajoute(im, s)
        for i in range(-3, 4):
            aa = i*.42+.0; c = math.cos(aa); x = r*math.sin(aa); y = oy-170*k_+c*r*k_-zz
            g = P_('la porte de bois') if (i+j) % 2 == 0 else G.croisee(21, 30); g = g.resize((max(7, round(g.width*c**.8)), g.height), 0); colle(im, g, ox+x, y-(2 if (i+j) % 2 == 0 else 14))
        gens(im, [(ox+(-62, 30, -20)[j], oy-170*k_+r*k_-zz+8), (ox+(70, -84, 64)[j], oy-170*k_+r*k_*.9-zz+8)]); s = toile_de(im, ox, oy); rg = r+28; q, an, z, e = rond(rg)
        u = (an*rg+900) % 11; b = e & (z >= zz-7) & (z < zz+15); pa = e & (z >= zz) & (z < zz+12) & (u < 4); s.met(pa, BO, np.where(u > 2, 3, 2)); s.noir(autour(pa) & e & (z >= zz) & (z < zz+12)); 
        for z0, ep, T in ((zz-8, 9, VI), (zz+12, 5, BO)): b = e & (z >= z0) & (z < z0+ep); s.met(b, T, np.where(z-z0 > ep-3, 4, np.where(z-z0 < 2, 1, np.where(q > .2, 3, 2)))); s.noir(autour(b))
        for i in range(-2, 3): aa = i*.5; x = round(rg*.985*math.sin(aa)); y = math.cos(aa)*rg*k_-170*k_; p = (np.abs(X-x) < 3) & (Z >= zz-y) & (Z < zz-y+h); s.met(p, BO, np.where(X > x, 3, 2)); s.noir(autour(p))
        ajoute(im, s); zz += h
    s = toile_de(im, ox, oy); R1 = 176; ht = 176; t = np.clip((Z-170*k_-zz)/ht, 0, 1); rr = R1*(1-t)**1.12; q = np.clip(X/np.maximum(rr, 1), -1, 1); z = Z-170*k_-zz+np.sqrt(1-q*q)*rr*k_; m = (np.abs(X) < rr) & (z >= 0) & (t < 1); m &= (Z < 170*k_+zz+ht); ecailles_(s, m, np.arcsin(q)*R1*np.maximum(.3, 1-t), z, VI, 17, 12, 5); o = m & (q < -.5); s.a[o, :3] = (s.a[o, :3]*.76).astype(np.uint8); o = m & (q > .3) & (q < .75); s.a[o, :3] = np.minimum(255, s.a[o, :3]*1.14).astype(np.uint8); s.noir(autour(m)); b = (np.abs(X) < rr) & (z >= -6) & (z < 3); s.met(b, CY, np.where(z > 0, 4, 3)); s.noir(autour(b)); ajoute(im, s); ytop = oy-170*k_-zz-ht
    for x, yy in ((-74, 66), (70, 60)): ch = net(rends(FA.cheminee(0, -2, 0, 44, 'port', 1, w=15), 60, 110, bas=20)[0]); colle(im, ch, ox+x, oy-170*k_-zz-yy+20)
    F.flamme(im, ox, round(ytop)-4, VIOLET, 46); colle(im, G.fanal(40), ox, ytop+28); return fin(im, ox, oy)
TOUT = dict(taverne=taverne, herboristerie=herbo, cachot=cachot_, palais1=palais1, palais2=palais2, palais3=palais3, palais4=palais4, dortoir1=dortoir1, dortoir2=dortoir2, dortoir3=dortoir3, dortoir4=dortoir4)
def port(d, palais='palais3', dortoir='dortoir3'):
    """le port : le marché validé n'est pas touché ; la taverne a son ponton au nord ; le palais est au bout, la proue vers le large"""
    import port_directions as PD, port_idees as PI, barques as BA
    p = PI.Port(d); L = [(1440, 1416, BORD, 1592), (1440, 1560, 1600, 2340), (330, 2284, 1600, 2440), (2560, 690, 3350, 786), (2300, 1570, 2420, 2856), (2400, 2244, 3080, 2340), (2400, 2760, 3080, 2856)]
    for x0, y0, x1, y1 in L:
        if x1-x0 > y1-y0 and x1 != 3350:
            for x in range(x0+70, x1-40, 150): q = BA.barque('s', 0); p.im.alpha_composite(q[0].convert('RGBA'), (x-q[1], y1-30-q[2]))
    p.pontons(L); t = PI.phare(); G.ecume_g(t[0], t[1], t[2], None, 300); p.met(t, 1905, 1408)
    for n, x, y in ((palais, 915, 2292), ('taverne', 2840, 684), (dortoir, 2650, 1410), ('herboristerie', 2830, 2250), ('cachot', 2850, 2766)): p.met(pose(n), x, y)
    for x, y, n, g in ((1400, 760, 'grand', 0), (1320, 800, 'moyen', 2), (1140, 900, 'petit', 4)): p.ecueil(x, y, n, g)
    p.barques([(600, 2520, 's'), (1200, 2520, 's'), (2210, 1900, 's'), (2210, 2420, 's'), (3100, 870, 's')]); [p.piece(PD.VASQUE(), x, 1450) for x in (1735, 2115)]
    p.gens([(2850, 1500), (2450, 1540), (1980, 1500), (1800, 1550), (1540, 1700), (1500, 1980), (1300, 2380), (800, 2400), (520, 2360), (2350, 1760), (2380, 2010), (2600, 2300), (2960, 2310), (2340, 2380), (2620, 2810), (2960, 2820), (2700, 745), (3000, 750), (3220, 735)])
    a, f = np.array(p.im), np.array(PI.Port(d).im); print('marché changé :', int((a[1000:2000, 2996:3900] != f[1000:2000, 2996:3900]).any(-1).sum()), [n for n, (y, i, x, yy) in enumerate(p.L) if x+i.width > 2996 and yy < 2000 and yy+i.height > 1000 and (np.array(i)[max(0, 1000-yy):max(0, 2000-yy), max(0, 2996-x):, 3] > 0).any()])
    return p.fini('Le port', [('le palais', 960, 2510), ('le trésor du royaume', 1925, 1660), ('la taverne', 2840, 850), ('le dortoir', 2660, 1660), ("l'herboristerie", 2760, 2390), ('le cachot', 2860, 2910), ('<  vers le large', 260, 1860)], (0, 200, 3900, 3020))
BORD = 2992
DZ = dict(herboristerie=7, cachot=18, palais1=35, palais2=20, palais3=22, palais4=35, dortoir1=32, dortoir3=14)
def pose(nom): im, ox, oy = TOUT[nom](); return im, ox, oy-DZ.get(nom, 0)
def montre(nom, png):
    r = TOUT[nom](); im = r[0]; b = im.getbbox(); im = im.crop((max(0, b[0]-16), max(0, b[1]-16), b[2]+16, b[3]+16)); import sols; T = Image.fromarray(np.array(sols.matiere('eau'))[..., :3].astype(np.uint8)).convert('RGBA'); f = Image.new('RGBA', im.size); [f.paste(T, (x, y)) for x in range(0, im.width, T.width) for y in range(0, im.height, T.height)]; f.alpha_composite(im); f.save(png)
def planche(noms, titres, png, cols=2):
    """les idées côte à côte, numérotées, pour choisir"""
    import sols; from PIL import ImageDraw, ImageFont
    I = [pose(n)[0] for n in noms]; I = [i.crop(i.getbbox()) for i in I]; rows = [I[k:k+cols] for k in range(0, len(I), cols)]; cw = max(i.width for i in I)+70; hs = [max(i.height for i in r)+110 for r in rows]; f = Image.new('RGBA', (cw*cols, sum(hs))); T = Image.fromarray(np.array(sols.matiere('eau'))[..., :3].astype(np.uint8)).convert('RGBA'); [f.paste(T, (x, y)) for x in range(0, f.width, T.width) for y in range(0, f.height, T.height)]; d = ImageDraw.Draw(f); P = next(q for q in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',) if os.path.exists(q)); F_ = ImageFont.truetype(P, 30); y = 0; k = 0
    for r, h in zip(rows, hs):
        for c, i in enumerate(r):
            f.alpha_composite(i, (c*cw+(cw-i.width)//2, y+h-76-i.height)); t = f'{k+1}. {titres[k]}'; w = d.textlength(t, font=F_); x = c*cw+(cw-w)//2; d.rounded_rectangle((x-14, y+h-62, x+w+14, y+h-16), 8, fill=(252, 240, 214), outline=(0, 0, 0), width=3); d.text((x, y+h-58), t, font=F_, fill=(40, 24, 12)); k += 1
        y += h
    f.convert('RGB').save(png)
if __name__ == '__main__':
    if sys.argv[1] == 'port': port(sys.argv[2]).convert('RGB').save(sys.argv[3])
    elif sys.argv[1] == 'palais': planche(['palais1', 'palais2', 'palais3', 'palais4'], ['la cour ouverte', 'les grandes roues', 'les tours-mâts', 'le navire-vitrail'], sys.argv[2])
    elif sys.argv[1] == 'dortoirs': planche(['dortoir1', 'dortoir2', 'dortoir3', 'dortoir4'], ['le mur de couchettes', 'la flottille', "l'arche", 'la ronde'], sys.argv[2])
    else: montre(sys.argv[1], sys.argv[2])
