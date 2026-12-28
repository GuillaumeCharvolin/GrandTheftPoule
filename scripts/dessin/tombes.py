"""Les tombes, cinq versions à choisir (R, 28/12 : « propose moi d'autre version car en vrai chui pas ultra fan », « peut être sans fleur », « j'aime pas trop que le glyphe touche le coté droit », « un ours un peu plus petit »).
Pas de fleurs, pas de terre ; la tête du camp en petit, avec de l'air autour. python3 tombes.py out.png"""
import sys; sys.dont_write_bytecode = True
import functools, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import copies as CO, rochers as RO, monde as MD
from dehors import vide, rgb, autour, mets, grille, rect, ell, colle, piece, sol, fini, planche, pose_pierre, BOIS, FER, PLANCHE, PAYS, OR_
from meubles import gam
P = RO.ROC
# les têtes en petit : la moitié gauche et le milieu, comme `fort.TETE` ; D : la tête, I : un creux, W : le clair, E : l'œil, la truffe
PETITE = dict(montagnes=('.DD....', 'DIDDDDD', 'DDDDDDD', '.DDDDDD', '.DDEDDD', '.DDDDWW', '.DDDWEE', '.DDDWWE', '..DDWWW', '...DDWW', '....DDD'),
    plaines=('D.....', 'DD....', 'DID...', 'DIDDDD', 'DDDDDD', 'DDEDDD', 'WDDDDD', '.WWDDD', '..WWDD', '...WWD', '....WE', '.....E'),
    port=('..DDDDD', 'DIDDDDD', 'DDDDDDD', '.DDDDDD', '.WEEDDD', '.WWDDDD', '..WWDDE', '...WWWE', '....WWW'),
    guilde=('.....D.', '......D', '.....DD', 'WWW.DED', 'WWWWDDD', '.WWWIDD', '..WWEEE', '.WW.DDD', '....EEE', '.....DD', '.....EE', '......D'))
def tete(a, cx, y, pays, T):
    """(cx, y) : son milieu, son haut ; T : les tons de D, I, W, E, et celui de D côté jour"""
    G = PETITE['guilde' if pays == 'hors' else pays]; n = len(G[0])
    for j, g in enumerate(G):
        for i in range(1-n, n):
            c = g[n-1-abs(i)]
            if c != '.': a[y+j, cx+i, :3] = T['J' if c == 'D' and i > 0 and 'J' in T else c][:3]
    return len(G)
CREUX = dict(D=P[1], I=P[0], W=P[4], E=P[0]); RELIEF = dict(D=P[3], J=P[4], I=P[1], W=(236, 238, 242), E=P[0]); DORE = {k: OR_[i] for k, i in (('D', 2), ('J', 3), ('I', 1), ('W', 4), ('E', 0))}
def coups(a, m, g, n=5):
    """les traces du ciseau : de petits traits en biais, un ton plus sombre ou plus clair, jamais au bord"""
    r = random.Random(g); d = m & ~(autour(~m, 1)); ys, xs = np.nonzero(d); T = rgb(P)
    if not len(ys): return
    for _ in range(n):
        i = r.randrange(len(ys)); y, x = ys[i], xs[i]; s = r.choice((-1, 1))
        for q in range(r.randint(2, 3)):
            if d[y+q, x+q*0]: k = int(np.argmin(np.abs(T-a[y+q, x, :3]).sum(-1))); a[y+q, x, :3] = T[min(4, max(0, k+s))]
def marche_(a, cx, y1, l, h, haut=3, g=1):
    """une marche de pierre : son dessus au jour, sa face, un coin ébréché"""
    Y, X = grille(a); m = rect(a, cx-l, y1-h+1, cx+l, y1); mets(a, m, P, np.where(Y < y1-h+1+haut, np.where(X > cx+l*.3, 4, 3), np.where(X > cx+l*.55, 2, 1))); coups(a, rect(a, cx-l, y1-h+1+haut, cx+l, y1), g, 3); a[y1-h+haut, cx+l-3:cx+l, :3] = P[2][:3]
def stele(pays):
    """A. la stèle : une niche en ogive, la tête du camp en relief dedans, deux marches"""
    a = vide(64, 76); cx, y0 = 32, 64; Y, X = grille(a); arc = lambda l, h0, h1, b: (np.abs(X-cx-b) <= l) & (Y <= y0-h1) & (Y >= y0-h0+np.round((np.abs(X-cx-b)/l)**2.6*l*.62)); f = arc(12, 46, 9, 1); c = np.roll(f, -3, 1) & ~f; mets(a, f | c, P, np.where(f, np.where((X-cx)-(Y-y0+30)*.5 > 9, 4, 3), 1)); a[c & np.roll(f, -1, 1), :3] = P[0][:3]
    b = f & ~(np.roll(f, 1, 1) & np.roll(f, 1, 0)); a[f & ~np.roll(f, 1, 0), :3] = P[4][:3]; coups(a, f, 4, 7)
    n = arc(8, 41, 17, 1); a[n, :3] = P[1][:3]; a[n & ~np.roll(n, 1, 0) | n & ~np.roll(n, 1, 1), :3] = P[0][:3]; e = autour(n) & ~n & ((X > cx+7) | (Y > y0-18)); a[e, :3] = P[4][:3]; h = len(PETITE['guilde' if pays == 'hors' else pays]); tete(a, cx+1, y0-28-h//2, pays, RELIEF)
    for v, l in ((-14, 5), (-12, 3)): a[y0+v, cx+1-l:cx+2+l, :3] = P[1][:3]
    marche_(a, cx, y0-4, 15, 6, 3, 2); marche_(a, cx, y0+1, 18, 6, 3, 3); sol(a, rect(a, cx-23, y0-6, cx+12, y0+3)); return fini(a, cx, y0)
def levee(pays):
    """B. la pierre levée : un bloc brut dressé, une seule face polie où la tête est gravée"""
    a = vide(64, 76); cx, y0 = 32, 64; Y, X = grille(a)
    def poly(L): i = Image.new('L', (64, 76)); ImageDraw.Draw(i).polygon([(cx+u, y0+v) for u, v in L], fill=1); return np.array(i) > 0
    m = poly([(-13, 0), (-14, -15), (-11, -31), (-6, -42), (2, -46), (9, -40), (13, -24), (14, -8), (13, 0)]); g = poly([(-13, 0), (-14, -15), (-11, -31), (-6, -42), (-5, -33), (-8, -18), (-8, 0)]); d = poly([(9, -40), (13, -24), (14, -8), (13, 0), (10, 0), (10, -22), (7, -33)]); h = poly([(-6, -42), (2, -46), (9, -40), (7, -33), (0, -36), (-5, -33)])
    mets(a, m, P, 3); [a.__setitem__((q & m, slice(0, 3)), P[k][:3]) for q, k in ((g, 1), (d, 4), (h, 4))]; q = poly([(-5, -33), (0, -36), (7, -33), (7, -31), (0, -34), (-5, -31)]); a[q & m, :3] = P[2][:3]; q = poly([(-13, 0), (-13, -7), (-9, -4), (-8, 0)]) | poly([(10, 0), (10, -6), (13, -9), (13, 0)]); a[q & m, :3] = np.where((X < cx)[..., None], P[0][:3], P[2][:3])[q & m]; coups(a, m, 9, 9)
    tete(a, cx+1, y0-25-len(PETITE['guilde' if pays == 'hors' else pays])//2, pays, CREUX)
    for u in (-3, 2): a[y0-8:y0-6, cx+u-1:cx+u+3, :3] = P[2][:3]
    for x, l, h_, k in ((-14, 13, 8, 6), (13, 11, 7, 4), (4, 9, 5, 2)): piece(a, MD.amas(l, h_, k), cx+x, y0+2, True)
    sol(a, ell(a, cx-8, y0-2, 19, 6)); return fini(a, cx, y0)
def croix(pays):
    """C. la croix de pierre à anneau, sur un socle où la tête est gravée"""
    a = vide(64, 86); cx, y0 = 32, 72; Y, X = grille(a); yc = y0-37; f = (np.abs(X-cx) <= 3+(np.abs(Y-yc) > 11)) & (Y >= yc-14) & (Y <= y0-18) | (np.abs(Y-yc) <= 3) & (np.abs(X-cx) <= 13) | (np.abs(X-cx) <= 13) & (np.abs(X-cx) >= 11) & (np.abs(Y-yc) <= 4) | (np.abs(X-cx) <= 4) & (Y >= yc-14) & (Y <= yc-12)
    r = np.hypot(X-cx, Y-yc); an = (r <= 10.2) & (r >= 7.2) & ~f; mets(a, an, P, np.where((X-cx)-(Y-yc) > 4, 3, np.where((X-cx)-(Y-yc) < -8, 1, 2))); k = np.where((X-cx)-(Y-yc)*.4 > 5, 4, 3); k = np.where((X == cx-3) & (np.abs(Y-yc) > 3) | (Y == yc+3) & (np.abs(X-cx) > 3), 2, k); mets(a, f, P, k); a[r <= 2.2, :3] = P[1][:3]; a[(r <= 2.2) & (X-cx > Y-yc), :3] = P[4][:3]; coups(a, f, 5, 5)
    m = rect(a, cx-11, y0-19, cx+11, y0-5); mets(a, m, P, np.where(Y < y0-16, 4, np.where(X > cx+8, 3, np.where(X < cx-8, 1, 2)))); q = rect(a, cx-8, y0-17, cx+8, y0-5) & m; a[q, :3] = P[3][:3]; h = len(PETITE['guilde' if pays == 'hors' else pays]); tete(a, cx, y0-5-h-(h < 12), pays, CREUX); marche_(a, cx, y0+1, 16, 7, 3, 3); sol(a, rect(a, cx-21, y0-6, cx+11, y0+3)); return fini(a, cx, y0)
def dalle(pays):
    """D. la dalle : couchée dans l'herbe, on marche dessus ; l'herbe déborde sur ses bords"""
    a = vide(64, 70); cx, y0 = 32, 56; Y, X = grille(a); f = (np.abs(X-cx) <= 13) & (Y <= y0-3) & (Y >= y0-41+np.round((np.abs(X-cx)/13.)**3*6)); f &= ~((X-cx > 10) & (Y > y0-6-(X-cx-10))); c = np.roll(f, 4, 0) & ~f & (Y > y0-10); mets(a, f | c, P, np.where(f, 3, np.where(X > cx+6, 2, 1))); a[f & ~np.roll(f, 1, 0), :3] = P[4][:3]; a[f & ~np.roll(f, -1, 1), :3] = P[4][:3]; coups(a, f, 7, 9)
    b = f & (np.abs(X-cx) == 10) & (Y > y0-35) & (Y < y0-8) | f & (Y == y0-8) & (np.abs(X-cx) <= 10); a[b, :3] = P[2][:3]; tete(a, cx, y0-33, pays, CREUX)
    for v, l in ((-17, 7), (-14, 5), (-11, 6)): a[y0+v, cx-l:cx+l+1, :3] = P[1][:3]; a[y0+v+1, cx-l+1:cx+l+1, :3] = P[4][:3]
    z = [(-6, -24), (-5, -23), (-5, -22), (-4, -21), (-5, -20), (-4, -19)]; [a.__setitem__((y0+v+1, cx+u-6, slice(0, 3)), P[0][:3]) for u, v in z]
    V = gam('16351c 285c2a 459038 86c050')
    for u, v, n in ((-13, 0, 3), (12, 1, 3), (-14, -22, 2), (14, -27, 2), (3, 2, 2)):
        for i in range(-n, n+1):
            for j in range(max(2, 7-abs(i)*2+(i*7+u) % 3)): x = cx+u+i+(j//3)*(1 if i > 0 else -1 if i < 0 else 0); a[y0+v-j, x] = (*V[min(3, j//2+(i > 0))][:3], 255)
    sol(a, rect(a, cx-17, y0-30, cx+9, y0+3)); return fini(a, cx, y0)
def toit_(pays):
    """E. le petit toit : un poteau de l'île, un écusson aux couleurs du camp à l'abri de deux planches, une lanterne au pied"""
    a = vide(64, 86); cx, y0 = 32, 72; Y, X = grille(a); T, A_ = PAYS[pays]['tissu'], PAYS[pays]['accent']; piece(a, CO.poteau(52, 8), cx, y0, True); e = (np.abs(X-cx) <= 10) & (Y >= y0-43) & (Y <= y0-19) & (np.abs(X-cx) <= 10-np.clip(Y-y0+29, 0, 20)*.95); i = e & ~autour(~e, 1); mets(a, e, A_, np.where(X > cx, 3, 2)); mets(a, i, T, np.where((X-cx)-(Y-y0+31) > 6, 3, np.where((X-cx)-(Y-y0+31) < -8, 1, 2)), False); h = len(PETITE['guilde' if pays == 'hors' else pays]); tete(a, cx, y0-41+(12-h)//2, pays, DORE)
    for s in (-1, 1):      # deux planches en pente, une pour deux
        q = Y-(y0-55+(np.abs(X-cx)//2)); u = s*(X-cx); m = (u >= (0 if s > 0 else 1)) & (u <= 17) & (q >= 0) & (q <= 5); mets(a, m, PLANCHE, np.where(q <= 1, 4 if s > 0 else 3, np.where(q == 5, 0, np.where(q == 4, 1, 3 if s > 0 else 2)))); a[m & (q == 2) & ((X-cx) % 6 < 2), :3] = PLANCHE[1][:3]
    a[(np.abs(X-cx) == 0) & (Y >= y0-55) & (Y <= y0-50), :3] = PLANCHE[0][:3]
    l_, x, y = CO.lanterne(); colle(a, l_, cx+11-x, y0+1-y); [piece(a, MD.amas(l, h_, k), cx+u, y0+2, True) for u, l, h_, k in ((-8, 13, 7, 6), (1, 11, 6, 4))]; sol(a, ell(a, cx-6, y0, 15, 4)); return fini(a, cx, y0)
VERSIONS = dict(A=('la stèle', stele), B=('la pierre levée', levee), C=('la croix', croix), D=('la dalle', dalle), E=('le petit toit', toit_))
def essai(out, Z=5, L=62, H=84):
    import sols as SO, vie as VI
    g = np.array(SO.matiere('herbe'))[..., :3]; Y, X = np.mgrid[:H*2, :L*5]; o = Image.fromarray(g[Y % 256, X % 256].astype(np.uint8)).convert('RGBA')
    for i, (_, f) in enumerate(VERSIONS.values()):
        for j, p in enumerate(('montagnes', 'hors')): q, x, y = f(p); o.alpha_composite(q, (L*i+L//2-x, H*(j+1)-12-y))
    o = o.resize((o.width*Z, o.height*Z), 0); d = ImageDraw.Draw(o); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    for i, (k, (n, _)) in enumerate(VERSIONS.items()): t = f'{k}  {n}'; d.rectangle((L*i*Z+8, 8, L*i*Z+24+d.textlength(t, font=f), 46), fill=(18, 16, 20)); d.text((L*i*Z+16, 11), t, font=f, fill=(255, 236, 190))
    o.convert('RGB').save(out)
if __name__ == '__main__': essai(sys.argv[1])
