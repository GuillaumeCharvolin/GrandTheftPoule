"""L'échafaudage et son échelle, trois styles à choisir (R, 28/12 : « chaud que tu retravailles, peut être tu me fait 3 version avec des styles graphiques différent et je te dis? »).
A : la charpente (les poutres de ses poteaux, des planches, une échelle droite) ; B : l'escalier (un ouvrage massif où l'on monte à pied) ; C : les perches (du bois brut écorcé, des claies tressées, une bâche). python3 chantiers.py out.png"""
import sys; sys.dont_write_bytecode = True
import functools, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import copies as CO
from dehors import referme, vide, rgb, autour, mets, grille, rect, ell, colle, piece, sol, fini, planche, pose_pierre, trace, ligature, lettres, T_, BOIS, FER, PLANCHE, CORDE, LAINE, FRAIS
from meubles import gam
OSIER = gam('3e2610 684418 8e6428 b48840 d8b468'); PERCHE = gam('5c3c1c 8c6430 b88c4c dcb878 f4dca4')
def poutre(a, x0, x1, y, h=5, T=BOIS, bouts=True):
    """une poutre couchée, équarrie : le dessus au jour, le dessous à l'ombre, ses bouts coupés net"""
    Y, X = grille(a); m = rect(a, x0, y, x1, y+h-1); k = np.where(Y == y, 4, np.where(Y >= y+h-1, 1, np.where((X*3+Y*7+x0) % 23 < 5, 2, 3))); mets(a, m, T, k)
    if bouts: a[m & ((X <= x0+1) | (X >= x1-1)), :3] = rgb(FRAIS)[1]
def montant(a, x, y0, y1, l=5, T=BOIS, k=0):
    """une poutre debout, de y0 (en haut) à y1 (au sol)"""
    Y, X = grille(a); m = rect(a, x-l//2, y0, x+l//2, y1); q = np.where(X == x-l//2, 1, np.where(X >= x+l//2, 4, np.where((Y*5+X*11) % 29 < 6, 2, 3)))-k; mets(a, m, T, np.clip(q, 0, 4))
def plancher(a, x0, x1, y, d, g=1, T=PLANCHE):
    """un plancher vu d'en haut, comme le ponton : des planches posées en travers, inégales, un clou à chaque bout ; devant, leurs tranches, puis l'ombre qu'elles portent. y : le bord de devant"""
    r = random.Random(g); Y, X = grille(a); x = x0
    while x <= x1:
        l = min(r.choice((6, 7, 8, 9)), x1-x+1); l = x1-x+1 if x1-x-l < 4 else l; b = r.choice((0, 0, 1)); m = rect(a, x, y-d+b, x+l-1, y); t = r.choice((2, 3, 3)); mets(a, m, T, np.where(X == x, min(4, t+1), np.where(X == x+l-1, t-1, t))); a[y-d+b, x:x+l, :3] = T[4][:3]
        for _ in range(3): u, v, n = r.randrange(x+1, max(x+2, x+l-1)), r.randrange(y-d+3, y-4), r.randint(2, 4); a[v:v+n, u, :3] = T[t-1][:3]
        a[y-2, x+l//2, :3] = a[y-d+3, x+l//2, :3] = T[0][:3]; f = rect(a, x, y+1, x+l-1, y+3); a[f] = (*T[2 if t > 2 else 1][:3], 255); a[y+1, x:x+l, :3] = T[4 if t > 2 else 3][:3]; a[y+1:y+4, x+l-1, :3] = 0; x += l
    a[y+4, x0-1:x1+2] = (0, 0, 0, 255); a[y+1:y+5, x0-1] = a[y+1:y+5, x1+1] = (0, 0, 0, 255)
def ombre_sous(a, x0, x1, y, h=5):
    z = rect(a, x0, y, x1, y+h) & (a[..., 3] == 255); a[z, :3] = (a[z, :3]*.62).astype(int)
def poulie(a, x, y, y1, quoi='pierre'):
    """une roue de fer sous la poutre, sa corde, et ce qu'elle monte"""
    Y, X = grille(a)
    for v in range(y+5, y1): a[v, x-1:x+2] = (0, 0, 0, 255); a[v, x, :3] = rgb(CORDE)[3 if v % 3 else 1]
    r = np.hypot(X-x, Y-y-3); mets(a, r <= 4.3, FER, np.where(X-x > Y-y-3, 4, 2)); a[r <= 1.2, :3] = (0, 0, 0)
    if quoi == 'pierre':      # un bloc taillé, ceinturé de deux tours de corde
        for s in (-1, 1): [a.__setitem__((y1-1+j, slice(x+s*j-1, x+s*j+2)), (0, 0, 0, 255)) for j in range(7)]
        pose_pierre(a, x-9, y1+17, 18, 12, g=7)
        for s in (-1, 1): [a.__setitem__((y1-1+j, x+s*j), (*CORDE[3][:3], 255)) for j in range(7)]; a[y1+6:y1+18, x+s*5, :3] = rgb(CORDE)[3]; a[y1+6:y1+18:3, x+s*5, :3] = rgb(CORDE)[1]; a[y1+6:y1+18, x+s*5-1, :3] = rgb(CORDE)[1]
    else: lettres(a, x, y1+11, ('.....kEk.....', '....kEkEk....', '...kEk.kEk...', '..kEk...kEk..', '.kkkkkkkkkkk.', 'kEDEEDEEDEECk', 'kkkkkkkkkkkkk', '.kEDCEDCEDCk.', '.kCDECDECDBk.', '.kEDCEDCEDBk.', '..kDECDECBk..', '...kkkkkkk...'), T_('BCDE', OSIER, 1))
def echelle(a, x, y, h, l=8, T=PLANCHE):
    """l'échelle du charpentier : deux montants droits, des barreaux réguliers, chacun avec son jour et son ombre"""
    for z in range(5, h-3, 7): b = rect(a, x-l, y-z-1, x+l, y-z+1); mets(a, b, T, np.where(grille(a)[0] == y-z-1, 4, np.where(grille(a)[0] == y-z, 3, 1)))
    for s in (-1, 1):
        u = x+s*l; m = rect(a, u-1, y-h, u+1, y); mets(a, m, T, np.where(grille(a)[1] == u+1, 4, np.where(grille(a)[1] == u-1, 2, 3))); a[y-h:y-h+2, u-1:u+2, :3] = rgb(FRAIS)[2]
        for z in range(5, h-3, 7): a[y-z, u, :3] = rgb(T)[0]
def tas(a, bx, y0):
    for x, y, w, h in ((-22, 0, 18, 12), (-3, 0, 14, 12), (12, 0, 19, 11), (-17, -13, 15, 10), (-1, -13, 20, 11), (-12, -24, 17, 10)): pose_pierre(a, bx+x, y0+2+y, w, h, g=x+40)
    sol(a, rect(a, bx-29, y0-6, bx+28, y0+3))
@functools.lru_cache(None)
def charpente():
    """A. les mêmes poutres sombres que ses poteaux, des planches comme au ponton, des équerres de fer, une échelle droite"""
    a = vide(230, 150); cx, y0 = 92, 130; Y, X = grille(a); XS = (-46, 0, 46)
    for u in XS: montant(a, cx+u+4, y0-104, y0-14, 5, BOIS, 1)
    poutre(a, cx-46, cx+54, y0-103, 4)
    for z, g in ((66, 3), (32, 8)):
        plancher(a, cx-52, cx+52, y0-z, 15, g); q = rect(a, cx-52, y0-z+4, cx+52, y0-z+9); ombre_sous(a, cx-50, cx+50, y0-z+5, 4)
        if z == 66: poutre(a, cx-46, cx+52, y0-z-13-9, 3); [ombre_sous(a, cx+u-2, cx+u+2, y0-z+5, 5) for u in (-46, 46)]
    m = np.zeros(X.shape, bool)      # l'écharpe : un bras en biais, une pente sur deux
    for i in range(41): m |= rect(a, cx+3+i, y0-8-i//2, cx+3+i, y0-4-i//2)
    mets(a, m, BOIS, np.where(np.roll(m, 1, 0), np.where(np.roll(m, -1, 0), 2, 1), 4))
    for u in XS:
        if u: piece(a, CO.poteau(97, 9), cx+u, y0, True)
        else: montant(a, cx, y0-60, y0, 7); ombre_sous(a, cx-3, cx+3, y0-60, 4)      # celui du milieu porte le plancher, il s'arrête dessous
        for z in (66, 32):
            if z == 66 and not u: continue
            mets(a, rect(a, cx+u-5, y0-z, cx+u+5, y0-z+3), FER, np.where(Y == y0-z, 4, np.where(X > cx+u+2, 3, 2))); a[y0-z+1, cx+u-3, :3] = a[y0-z+1, cx+u+3, :3] = rgb(FER)[5]
    echelle(a, cx-24, y0+1, 45, 8); poutre(a, cx+40, cx+74, y0-100, 5); m = np.zeros(X.shape, bool)
    for i in range(16): m |= rect(a, cx+50+i, y0-84-i//1+3, cx+50+i, y0-84-i//1+6)
    mets(a, m, BOIS, 3); poulie(a, cx+68, y0-95, y0-34); sol(a, rect(a, cx-58, y0-8, cx+48, y0+2)); tas(a, cx+92, y0+4); referme(a); return fini(a, cx, y0)
@functools.lru_cache(None)
def escalier():
    """B. un ouvrage massif : de gros montants, des bords pleins, un vrai escalier de bois où l'on monte à pied, de face"""
    a = vide(230, 150); cx, y0 = 92, 130; Y, X = grille(a); T = PLANCHE
    for u in (-46, 46): montant(a, cx+u, y0-104, y0-50, 7, BOIS, 1)
    plancher(a, cx-52, cx+52, y0-44, 26, 5)      # un seul étage, large, où l'on peut travailler
    poutre(a, cx-50, cx+50, y0-88, 5); [montant(a, cx+u, y0-87, y0-70, 3, BOIS) for u in (-24, 0, 24)]      # le garde-corps du fond
    m = rect(a, cx-49, y0-39, cx+49, y0-2); mets(a, m, T, np.where(((X-cx+49) % 9) == 0, 0, np.where(((X-cx+49) % 9) == 1, 2, 1))); a[m & (Y < y0-33), :3] = rgb(T)[0]      # dessous, un bardage à l'ombre
    n = 6; x0, x1 = cx-34, cx-4
    for i in range(n):      # les marches : chacune son dessus au jour, son nez, sa contremarche
        y = y0+6-i*8; e = 0; t = rect(a, x0, y-8, x1, y-4); f = rect(a, x0, y-3, x1, y-1); a[autour(t | f)] = (0, 0, 0, 255); mets(a, t, T, np.where(Y == y-4, 4, np.where((X*5+i*13+Y*3) % 31 < 6, 2, 3)), False); mets(a, f, T, np.where(Y == y-3, 1, np.where((X+i*7) % 15 == 0, 0, 1)), False)
    for s, x in ((-1, x0-3), (1, x1+3)):      # les limons, et une main courante
        montant(a, x, y0-42, y0+5, 5, BOIS); piece(a, CO.poteau(24, 9), x, y0+7, True); piece(a, CO.poteau(24, 9), x, y0-40, True)
    montant(a, cx+22, y0-39, y0, 7); ombre_sous(a, cx+19, cx+25, y0-39, 5)
    for x in (cx-49, cx+49): piece(a, CO.poteau(98, 11), x, y0, True)
    for x in (cx-49, cx+49): [mets(a, rect(a, x-6, y0-z, x+6, y0-z+3), FER, np.where(Y == y0-z, 4, np.where(X > x+2, 3, 2))) for z in (45, 10)]
    poutre(a, cx+44, cx+76, y0-96, 6); m = np.zeros(X.shape, bool)
    for i in range(16): m |= rect(a, cx+54+i, y0-77-i, cx+54+i, y0-74-i)
    mets(a, m, BOIS, 3); poulie(a, cx+70, y0-90, y0-34); sol(a, rect(a, cx-60, y0-8, cx+50, y0+2)); sol(a, rect(a, cx-42, y0, cx, y0+10)); tas(a, cx+92, y0+4); referme(a); return fini(a, cx, y0)
def claie(a, x0, x1, y0, y1, g=1):
    """une claie d'osier : des brins couchés qui passent tour à tour devant et derrière les piquets"""
    Y, X = grille(a); m = rect(a, x0, y0, x1, y1); i = (Y-y0)//3; j = (X-x0)//6; d = (i+j) % 2; p = (X-x0) % 6; q = (Y-y0) % 3; mets(a, m, OSIER, np.where(q == 2, 0, np.where(d == 0, np.where((p == 0) | (p == 5), 1, np.where(q == 0, 3, 2)), np.where((p == 2) | (p == 3), 4, 1))))
@functools.lru_cache(None)
def perches():
    """C. le chantier des villageois : des perches écorcées qui dépassent, liées à la corde, des claies d'osier, une bâche contre le soleil, une échelle de branches"""
    a = vide(240, 160); cx, y0 = 92, 140; Y, X = grille(a); r = random.Random(4); XS = (-46, -16, 16, 46)
    def bois(L, x, y, T=PERCHE): trace(a, [L], T, round(x), round(y))
    for u in XS: bois(((cx+u+5, y0-16, 1.9), (cx+u+4, y0-60, 1.8), (cx+u+5, y0-106, 1.7)), cx+u, y0-20, BOIS)
    for z, g in ((66, 3), (32, 8)):      # des rondins fendus, côte à côte, vus d'en haut
        for j in range(5): e = r.randint(0, 4); bois(((cx-53+e, y0-z-13+j*3.6, 2.2), (cx, y0-z-13+j*3.6+.5, 2.3), (cx+52-r.randint(0, 4), y0-z-13+j*3.6, 2.1)), cx, y0-20)
        ombre_sous(a, cx-46, cx+46, y0-z+4, 4)
    claie(a, cx-44, cx-18, y0-84, y0-70); claie(a, cx+18, cx+44, y0-50, y0-36, 2)
    for u, h in zip(XS, (113, 107, 116, 109)): bois(((cx+u, y0, 2.9), (cx+u-.8, y0-h*.5, 2.6), (cx+u+.6, y0-h, 2.1)), cx+u, y0-20)
    for z in (28, 62, 98): bois(((cx-55, y0-z, 2), (cx, y0-z+.8, 2.1), (cx+54, y0-z-.4, 1.9)), cx, y0-20)
    T = gam('8a7c64 b4a484 d4c8a8 ece2c8 fbf6e4'); f = (X >= cx-43) & (X <= cx+13); b = y0-86+np.round(2.6*np.sin((X-cx)*.23)+1.5*np.sin((X-cx)*.61)).astype(int)      # la bâche : une toile écrue jetée sur la perche, ses plis, son bas inégal
    m = f & (Y >= y0-101) & (Y <= b); p = np.sin((X-cx)*.23+.5); mets(a, m, T, np.where(Y < y0-98, 4, np.where(p > .55, 4, np.where(p > -.3, 3, np.where(p > -.8, 2, 1))))); a[m & (Y == b), :3] = T[1][:3]
    for z in (28, 62, 98):
        for u in XS:
            if not (z == 98 and -46 < u < 16): ligature(a, cx+u, y0-z)
    ex = cx+2; Z_ = (6, 13, 20, 28, 35, 42)      # l'échelle : deux perches, des branches liées
    for k, z in enumerate(Z_): q = (.7, -.6, .3, -.8, .6, -.3)[k]; bois(((ex-11, y0-z+q, 1.5), (ex, y0-z, 1.6), (ex+11, y0-z-q, 1.4)), ex, y0-20)
    for s in (-1, 1): bois(((ex+s*9, y0+3, 2.3), (ex+s*8.6, y0-24, 2.1), (ex+s*7.4, y0-52, 1.9)), ex, y0-20)
    for z in Z_:
        for s in (-1, 1): u = round(ex+s*(9.1-z*.03)); q = rect(a, u-2, y0-z-1, u+2, y0-z+1); a[q, :3] = rgb(CORDE)[np.where((X+Y) % 3 == 0, 0, np.where(X > u, 3, 2))][q]
    bois(((cx+38, y0-104, 2.2), (cx+56, y0-105, 2.1), (cx+75, y0-106, 1.9)), cx+50, y0-60); ligature(a, cx+46, y0-104); poulie(a, cx+69, y0-102, y0-28, 'panier'); sol(a, rect(a, cx-58, y0-8, cx+48, y0+2)); tas(a, cx+92, y0+4); referme(a); return fini(a, cx, y0)
STYLES = dict(A=('la charpente', charpente), B=("l'escalier", escalier), C=('les perches', perches))
def essai(out, Z=4, L=196, H=152):
    import sols as SO, vie as VI
    g = np.array(SO.matiere('herbe'))[..., :3]; Y, X = np.mgrid[:H, :L*3]; o = Image.fromarray(g[Y % 256, X % 256].astype(np.uint8)).convert('RGBA')
    for i, (_, f) in enumerate(STYLES.values()): q, x, y = f(); o.alpha_composite(q, (L*i+66-x, 132-y))
    for i, (p, x) in enumerate((('baudri_souche', 146), ('gilles_lepierre', 146), ('hugues_caillou', 146))): VI.pose_(o, L*i+x+22, 146, (*__import__('taverne').metier(p), p), 'O')
    o = o.resize((o.width*Z, o.height*Z), 0); d = ImageDraw.Draw(o); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    for i, (k, (n, _)) in enumerate(STYLES.items()): t = f'{k}  {n}'; d.rectangle((L*i*Z+8, 8, L*i*Z+24+d.textlength(t, font=f), 46), fill=(18, 16, 20)); d.text((L*i*Z+16, 11), t, font=f, fill=(255, 236, 190))
    o.convert('RGB').save(out)
if __name__ == '__main__': essai(sys.argv[1])
