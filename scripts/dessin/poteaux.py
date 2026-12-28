"""D'autres poteaux (R, 28/12 : « non pas fan des poteaux, tu me propose autre chose ? »). Un tronc fin sous une tête large, ça fait un clou : ici la tête n'est jamais plus large que le poteau, et le poteau est plus gros.
Quatre idées, chacune partout où il y a un poteau : la barrière, le bord du chemin, l'étendoir, les ponts, le panneau. Rien n'est changé dans les pièces tant qu'il n'a pas choisi : `mets('A')` les remplace le temps d'un dessin.
python3 poteaux.py → art/kit/poteaux.png ; python3 poteaux.py A sortie.png x0 y0 x1 y1 → ce coin de l'île avec l'idée A"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import arbres as A, copies as CO, cours as CR, pave as PV, sols as SO
from volumes import CHENE
from base import ART, ecrit
N = (0, 0, 0, 255); FER = CO.FER; CORDE = A.gam('4a3820 7a6034 b09054 d8bc80 f0dcac'); COEUR = A.gam('7a4a1e b07c3c d8a864 f0cc8c')
LARGE = lambda h, w: 13 if w > 4 else 11 if w > 3.4 or h > 30 else 9      # la largeur, trait compris : la grosse borne d'un pont, la borne d'un chemin et l'étendoir, la barrière et la rambarde
def toile(): im, x, y = CO.vide(); px = im.load(); return im, x, y, px, lambda a, b, c: px.__setitem__((x+a, y+b), tuple(c[:3])+(255,))
def carre(p, h, l, haut):
    """un poteau équarri : la face, trois tons du sombre (à gauche) au jour (à droite), quelques fils du bois ; `haut` : où elle commence"""
    r = l//2
    for b in range(-h+haut, 1):
        for a in range(-r, r+1): p(a, b, N if abs(a) == r or b == 0 else CHENE[1 if a == -r+1 else 3 if a >= r-1-(l > 10) else 2])
    for a, b, n in ((-r+3, .3, 4), (0, .55, 5), (r-3, .12, 3), (-1, .82, 3)):
        for k in range(n):
            if (j := round(-h+haut+(h-haut)*b)+k) < -2: p(a, j, CHENE[1])
    for a in range(-r+1, r): p(a, -1, CHENE[1 if a > -r+1 else 0])      # le pied, dans l'herbe
@functools.lru_cache(None)
def pointe(h, l):
    """A : la tête taillée dans le poteau, une pointe basse à quatre pans, et une gorge dessous"""
    im, x, y, px, p = toile(); r = l//2; H, d = r+1, r-1; carre(p, h, l, H)
    for b in range(-1, H+1):
        for a in range(-r, r+1):
            if b < abs(a)*(H-d)/r: continue
            bord = b-1 < abs(a)*(H-d)/r or abs(a) == r; p(a, b-h, N if bord else CHENE[4] if a > 0 and b < abs(a)*H/r+.9 else CHENE[1] if a < 0 and b < abs(a)*H/r+.9 else CHENE[3])
    for a in range(-r+1, r): p(a, H+1-h, CHENE[1 if a > -r+1 else 0]); p(a, H+4-h, CHENE[0]); p(a, H+5-h, CHENE[3 if a > -r+1 else 2])
    return CO.ombre(im, -4), x, y
@functools.lru_cache(None)
def rondin(h, l):
    """B : un vrai rondin, son écorce, le bout scié bien visible avec ses cernes (comme la souche), et une corde nouée"""
    im, x, y = CO.vide(); w = l/2-.7; A.bois(im, [[(x, y-1, w+.3), (x, y-h*.5, w), (x, y-h+2, w)]], CO.ECORCE, 0, h); px = im.load(); r = l//2
    for a, b, n in ((-r+3, .35, 5), (1, .5, 6), (r-3, .75, 3), (-1, .85, 3)):
        for k in range(n):
            q = (x+a, round(y-h+h*b)+k)
            if q[1] < y-2 and px[q] in CO.ECORCE: px[q] = CO.ECORCE[max(0, CO.ECORCE.index(px[q])-1)]
    ry = 2 if l < 10 else 3 if l < 13 else 4; cy = y-h+ry-1; bord = [round((r)*max(0, 1-(max(0, abs(j)-.35)/(ry+1))**2)**.5) for j in range(-ry-1, ry+2)]
    for i, b in enumerate(range(-ry-1, ry+2)):      # une ellipse nette : le trait, l'écorce, le bois
        L_ = max(2, bord[i])
        for a in range(-L_, L_+1):
            n = max(2, bord[i-1]) if 0 < i else 0; m = max(2, bord[i+1]) if i < len(bord)-1 else 0; dedans = 0 < i < len(bord)-1 and abs(a) < L_ and abs(a) <= max(n, 0) and abs(a) <= m
            coeur = dedans and abs(a) < L_-1 and 1 < i < len(bord)-2+(0) and abs(a) < min(n, m)
            px[x+a, cy+b] = N if not dedans else COEUR[3 if a > 0 else 2]+() if coeur else CO.ECORCE[3 if a > 0 else 2]
    if l > 9: [px.__setitem__((x+a, cy+b), COEUR[1]) for a, b in ((-1, -1), (0, -1), (1, -1), (-2, 0), (2, 0), (-1, 1), (0, 1), (1, 1))]
    px[x, cy] = COEUR[0]; t = cy+ry+4; L = 4 if l > 9 else 3
    for j in range(-1, L+1):      # la corde, serrée autour
        for a in range(-r, r+1): px[x+a, t+j] = N if j in (-1, L) or abs(a) == r else CORDE[1 if j == L-1 or a == -r+1 else (2 if (a+j) % 3 == 0 else 3) if a < r-2 else 4 if (a+j) % 3 else 3]
    return CO.ombre(im, -4), x, y
@functools.lru_cache(None)
def cercle(h, l):
    """C : équarri, le dessus à plat et clair, cerclé de fer comme la borne de la route"""
    im, x, y, px, p = toile(); r = l//2; H = r-1; carre(p, h, l, H)
    for b in range(-1, H+1):
        for a in range(-r, r+1):
            if abs(a) == r and b == -1: continue
            p(a, b-h, N if b == -1 or abs(a) == r else CHENE[4 if b == 0 or a == r-1 else 3])
    for a in range(-r//2+1, r//2+1): p(a, H//2-h, CHENE[2])
    E = 5 if l > 9 else 4
    for j in range(E+1):      # le cercle de fer : il dépasse d'un pixel de chaque côté
        for a in range(-r-(j < E), r+1+(j < E)):
            c = N if j == E or abs(a) == r+1 else FER[2 if a < -r+2 else 5 if j == 0 and a > 0 else 4 if a > 0 and j < E-1 or j == 0 else 3]; p(a, H+1+j-h, c)
    p(-r-1, H-h, N) if 0 else None; [p(a, H+2-h+(E > 4), FER[0]) for a in (-r//2, r//2+(r % 2 == 0)-1+(r % 2))]
    for a in range(-r+1, r): p(a, H+2+E-h, CHENE[1])
    return CO.ombre(im, -4), x, y
@functools.lru_cache(None)
def biseau(h, l):
    """D, sur les ponts : un poteau équarri, coupé en biais, rien dessus"""
    im, x, y, px, p = toile(); r = l//2; z = lambda a: round((r-a)*.5); carre(p, h, l, r+2)
    for a in range(-r, r+1):
        for b in range(0, r+3):
            if b >= z(a)-2: p(a, b-h, N if abs(a) == r or b == z(a)-2 else CHENE[4] if b < z(a)+(1 if l < 10 else 2) else CHENE[1] if b == z(a)+(1 if l < 10 else 2) else CHENE[1 if a == -r+1 else 3 if a >= r-1 else 2])
    return CO.ombre(im, -4), x, y
@functools.lru_cache(None)
def fourche(h):
    """D, pour ce qui se suspend : une branche fourchue plantée, la corde passe dans la fourche"""
    im, x, y = CO.vide(); c = lambda *q: A.courbe(*[(x+a, y-b, w) for a, b, w in q], n=5); A.bois(im, [c((0, 0, 3.2), (-.6, h*.45, 2.8), (0, h-7, 2.8)), c((0, h-8, 2.4), (-3.4, h-3, 2), (-4.6, h+3, 1.7)), c((0, h-8, 2.4), (3.4, h-4, 2), (4.4, h+2, 1.6))], CO.ECORCE, 1, 3); px = im.load()
    for a, b in ((-1, 6), (-1, 7), (-1, 8), (1, 15), (1, 16), (0, 22), (0, 23)): px[x+a, y-b] = CO.ECORCE[1]
    return CO.ombre(im), x, y
@functools.lru_cache(None)
def plessis(n):
    """D, la barrière : des pieux fins et des branches tressées, comme autour des jardins du Moyen Âge"""
    im, x, y, px, p = toile(); D = 8; K = round(19*(n-1)/D); x0 = -K*D//2; R = 5; T = A.gam('4c2a10 7a4a1e a8703a cc9858'); M = np.zeros((A.H, A.W), bool); C = np.zeros((A.H, A.W, 3), np.uint8)
    def q(a, b, c): M[y+b, x+a] = True; C[y+b, x+a] = c[:3]
    for k in range(K+1):      # les pieux
        a = x0+k*D; t = -17-(k*5 % 3)
        for b in range(t, 0): [q(a+i, b, T[(1, 2, 3)[i+1]] if b > t+1 else T[3]) for i in (-1, 0, 1)]
    for j in range(R):      # les branches, une fois devant, une fois derrière
        b0 = -3-j*3
        for a in range(x0-3, x0+K*D+4):
            k = (a-x0)/D; devant = np.cos(np.pi*(k+j)) ; b = b0-(1 if devant > .5 else 0); pieu = abs(a-x0-round(k)*D) <= 1
            if pieu and devant < 0: continue
            for i in (0, 1, 2): q(a, b+i-1, T[max(0, (3, 2, 0)[i]-(1 if devant < -.2 else 0)-(1 if (a*7+j*13) % 11 == 0 else 0))])
    B = np.zeros_like(M)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): B |= np.roll(np.roll(M, dx, 1), dy, 0)
    B &= ~M; a_ = np.array(im); a_[M, :3] = C[M]; a_[M | B, 3] = 255; a_[B, :3] = 0; return CO.ombre(Image.fromarray(a_), -4, 1, 4), x, y
@functools.lru_cache(None)
def barriere(n, bois_):
    """la même barrière qu'avant : deux perches, et le poteau choisi, copié"""
    im, x, y = CO.vide(); q, a, b = bois_(19, 9); pas = 19; x0 = x-pas*(n-1)//2; s = np.array(q); s[s[..., 3] < 255] = 0; q = Image.fromarray(s); rond = bois_ is rondin
    for z, d in ((4, 1), (13 if rond else 12, -1)):
        if rond: A.bois(im, [[(x0-7, y-z+d*.6, 1.7), (x, y-z, 1.8), (x0+pas*(n-1)+7, y-z-d*.6, 1.6)]], CO.ECORCE, 0, z)
        else:
            g, d_ = x0-8, x0+pas*(n-1)+8; [im.putpixel((i, y-z+j), N if j in (-2, 2) or i in (g, d_) else CHENE[(4, 3, 1)[j+1]]) for i in range(g, d_+1) for j in range(-2, 3)]
    [im.alpha_composite(q.crop((a-10, 0, a+11, A.H)), (x0+k*pas-10, 0)) for k in range(n)]; return CO.ombre(im, -4, 1, 4), x, y
def colle(im, q, x, y): u, v = x-q[1], y-q[2]; im.alpha_composite(q[0], (max(0, u), max(0, v)), (max(0, -u), max(0, -v)))
PIERRE_ = (
'...kkkkk...', '..kEEEEDk..', '.kDEEEEEDk.', '.kCDEEEDDk.', 'kBCCDDDDCDk', 'kBBCCCCDCDk', 'kABBCCCCCDk', 'kABBBCjCCDk', 'kABBCCBjCCk', 'kABBBCCBjCk', 'kABBCCCCBCk', 'kAABBCCCCCk', 'kAABBBCCBBk', 'kkAAABBBBkk', '.kkkkkkkkk.')
def pierre(I, x, y):
    """D, au bord du chemin : une petite pierre dressée, taillée à la main, dans la pierre de la route"""
    P = dict(zip('ABCDE', PV.PAVE_)); P['k'] = N; P['j'] = PV.PAVE_[0]; o = Image.new('RGBA', (30, 30)); [o.putpixel((9+i, 9+j), tuple(P[c][:3])+(255,)) for j, l in enumerate(PIERRE_) for i, c in enumerate(l) if c != '.']; CO.pose(I, (CO.ombre(o, -4), 14, 23), x, y)
MODELES = {'A': pointe, 'B': rondin, 'C': cercle}
def mets(m):
    """remplace le poteau partout, le temps d'un dessin"""
    if m in MODELES:
        f = MODELES[m]; CO.piquet = lambda h=18, w=2.4, nu=False: f(max(18, h), LARGE(h, w)); CO.cloture = lambda n=3: barriere(n, f); CO.borne = lambda I, x, y: CO.pose(I, f(22, 11), x, y); CR.poteau = lambda im, x, y, h: colle(im, f(h, 9), x, y)
    elif m == 'D':
        CO.piquet = lambda h=18, w=2.4, nu=False: fourche(h) if h > 30 and w < 3 else biseau(max(18, h), LARGE(h, w)); CO.cloture = plessis; CO.borne = pierre
        CR.poteau = lambda im, x, y, h: colle(im, fourche(h-5), x, y)
W, H = 268, 88
def scene():
    g, r = (np.array(SO.matiere(n))[..., :3] for n in ('herbe', 'route')); Y, X = np.mgrid[:H, :W]; a = g[Y+40, X % g.shape[1]].copy(); m = Y > 72+np.round(np.sin(X/17.)*1.5); a[m] = r[Y, X % r.shape[1]][m]; z = m & ~np.roll(m, 1, 0); a[z] = (a[z]*.6).astype(a.dtype); I = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    CO.pose(I, CO.cloture(4), 44, 62); CO.borne(I, 98, 68); q = Image.new('RGBA', I.size); CR.lessive(q, 122, 174, 64); I.alpha_composite(q); CO.pose(I, CO.piquet(22, 2.8), 200, 66); CO.pose(I, CO.piquet(38, 4.4), 226, 66); CO.pose(I, CO.piquet(36, 2.6), 252, 66); return I
if __name__ == '__main__':
    if len(sys.argv) > 3:
        v = sys.argv[1:]; sys.argv = sys.argv[:1]; import monde; mets(v[0]); monde.lieu(*map(float, v[2:6]), [q.split(':') for q in v[6:]]).rend().convert('RGB').save(v[1]); sys.exit()
    Z = 4; o = Image.new('RGBA', (W*Z, (H*Z+26)*4), (24, 26, 34, 255))
    for k, m in enumerate('ABCD'):
        mets(m); I = scene(); y = k*(H*Z+26); o.alpha_composite(I.resize((W*Z, H*Z), 0), (0, y+26)); ecrit(o, 8, y+5, m, 16)
        for x, n in ((30, 'la barrière'), (84, 'au bord du chemin'), (134, "l'étendoir"), (188, 'les ponts'), (236, 'le filet')): ecrit(o, x*Z-20, y+5, n, 14)
    o.convert('RGB').save(os.path.join(ART, 'kit', 'poteaux.png')); print(o.size)
