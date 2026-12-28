"""Les cachettes des embuscades (validées sur le plan, le 27/12), chacune selon son lieu : un tronc couché dans la forêt, une faille dans la roche, des roseaux à l'étang,
une coque retournée sur la grève, une souche creuse dans la forêt noire, un roncier dans le pré. On tient derrière, ou dedans. python3 cachettes.py <png>"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import arbres as A, copies as K, rochers as R_
from arbres import gam, N
MOUSSE = gam('2c5a1e 4a8a2a 78b43a a4d458'); CREUX = (10, 9, 14, 255); COQUE = gam('3a2212 5c381c 84542a ae7436 d49a50')
def bois_(taille, L, ecorce, fentes=0, g=0):
    """le bois des arbres, sur une toile à la bonne taille ; L : des listes de courbes, posées l'une après l'autre"""
    w, h = A.W, A.H; A.W, A.H = taille; im = Image.new('RGBA', taille)
    try: [A.bois(im, c, ecorce, f, g+i) for i, (c, f) in enumerate(L)]
    finally: A.W, A.H = w, h
    return im
def moussu(im, zones, g=0):
    """une nappe de mousse sur le dessus : pleine, un bord qui ondule, l'éclat en haut à droite"""
    a = np.array(im); al = a[..., 3] == 255; H, W = al.shape; haut = np.where(al.any(0), al.argmax(0), H); r = random.Random(g)
    for x0, x1, e in zones:
        for x in range(x0, x1):
            t = (x-x0)/(x1-x0); n = int(e*math.sin(math.pi*t)**.6+1.4*math.sin(x*.9+g)+.8*math.sin(x*2.1)); y = haut[x]
            for j in range(max(0, n)):
                if y+j+1 < H and al[y+j+1, x]: a[y+j+1, x, :3] = MOUSSE[0 if j == n-1 else 3 if j == 0 and math.sin(x*.7+g) > .1 else 2 if j < n*.45 else 1][:3]
            if n > 2 and y > 0: a[y, x] = N
    return Image.fromarray(a)
def tronc(g=0):
    """dans la forêt : un gros tronc couché, ses racines arrachées d'un côté, creux de l'autre"""
    W, H = 176, 84; s = 62; x0, x1 = 38, 138; E = A.ECORCE; rac = [[(x0+6, s-14, 6), (x0-8, s-22, 4), (x0-18, s-34, 2), (x0-20, s-42, 1)], [(x0+6, s-12, 6), (x0-10, s-12, 4), (x0-22, s-15, 2), (x0-30, s-13, 1)], [(x0+6, s-9, 6), (x0-7, s-3, 4), (x0-18, s, 2), (x0-27, s+1, 1)], [(x0+7, s-18, 5), (x0+1, s-31, 3), (x0+3, s-41, 1.4)]]
    im = bois_((W, H), [(rac, 0), ([[(x0-4, s-13, 16.5), (x0+7, s-13.4, 14.6), (x0+26, s-14, 13.4), (x0+62, s-13, 13), (x1, s-12.5, 12.6)]], 0), ([[(x0+56, s-22, 4.4), (x0+50, s-34, 3.4), (x0+49, s-38, 3)]], 0)], E, g=g); px = im.load(); r = random.Random(g+3)
    for k in range(17):      # les fentes de l'écorce suivent le tronc
        a, b, l = x0+6+r.randint(0, 82), s-r.randint(3, 23), r.randint(5, 12)
        for i in range(l):
            if px[a+i, b+(i > l*.6)] in E: px[a+i, b+(i > l*.6)] = E[max(0, E.index(px[a+i, b+(i > l*.6)])-1)]
    K.coupe(im, x1, s-12.5, 6.4, 12.2); d = lambda a, b, u, v: ((a-x1)/u)**2+((b-(s-12.5))/v)**2 <= 1
    for a in range(x1-8, x1+9):
        for b in range(s-28, s+3):
            if d(a, b, 4.2, 8.6): px[a, b] = CREUX if not d(a, b, 4.2, 8.6) or d(a-1, b, 4.2, 8.6) else E[1]
    K.coupe(im, x0+49, s-39, 3, 1.8); im = moussu(im, [(x0+8, x0+46, 8), (x0+62, x0+92, 6)], g); return K.ombre(im, -7, 1, 8), (x0+x1)//2, s
def souche(g=0):
    """dans la forêt noire : une souche large comme un homme, creuse, le haut brisé"""
    W, H = 110, 104; s, c = 88, 55; E = A.VASE if g % 2 else A.MORT; rac = [[(c-18, s-7, 7), (c-32, s-2, 4), (c-44, s+1, 1.6)], [(c-8, s-3, 7), (c-14, s+5, 3.6), (c-23, s+9, 1.4)], [(c+9, s-3, 7), (c+17, s+5, 3.4), (c+22, s+9, 1.4)], [(c+18, s-7, 7), (c+31, s-1, 4), (c+43, s+2, 1.5)]]
    dents = [[(c-15, s-34, 6.5), (c-17, s-46, 4), (c-18, s-58, 1)], [(c-3, s-36, 6), (c-4, s-44, 3.4), (c-3, s-52, 1)], [(c+9, s-35, 6), (c+10, s-43, 4), (c+12, s-49, 1)], [(c+17, s-32, 5), (c+20, s-48, 3), (c+21, s-64, 1)]]
    im = bois_((W, H), [(dents, 0), ([[(c, s-1, 25), (c, s-12, 22.5), (c-1, s-26, 21), (c, s-38, 21.5)]], 22), (rac, 0)], E, g=g+4); a = np.array(im); Y, X = np.mgrid[:H, :W]; al = a[..., 3] > 0
    e = (np.abs(X-c)/11.5)**2.4+(np.maximum(0, (s-14)-Y)/19.)**2.2+.05*np.sin(Y*.8+g); O = (e < 1) & (Y < s-2) & al; bord = (e < 1.6) & ~O & (Y < s-1) & al; a[bord] = E[3]; a[bord & (X < c-6)] = E[2]; a[O] = CREUX; f = O & (X < c-6+np.sin(Y*.45)*1.2) & (Y > s-28); a[f] = E[0]
    im = Image.fromarray(a); return K.ombre(im, -7, 1, 9), c, s
def coque(g=0):
    """sur la grève : une barque retournée, ses planches dessus, un trou par où l'on regarde"""
    W, H = 150, 70; cx, s, L, T = 76, 54, 63, 32; a = np.zeros((H, W, 4), np.uint8); C = np.array([c[:3] for c in COQUE]); r = random.Random(g)
    for x in range(-L, L+1):
        u = x/L; h = T*(1-abs(u)**2.6)**.75*(1.+.1*u)+3; bas = s-round(4*u*u*(1 if u > 0 else .55))
        for j in range(int(h)+1):
            v = j/h; n = v*5.2; i = int(n); f = n-i; k = 2 if u < -.35 else 3; k -= i == 0; k += (i >= 4) and u > -.5; k = 0 if f < .16 else k-1 if f < .34 else k; k = min(4, k+1) if f > .8 and u > -.2 else k      # cinq bordages, chacun son ombre dessous et son arête claire
            joint = (x+i*37+g*11) % 46 == 0 and f > .16; a[bas-j, cx+x] = (*C[0 if joint else max(0, k)], 255)
        q = s-round(4*u*u*(1 if u > 0 else .55))-int(h); a[q-2:q+1, cx+x] = (*C[1], 255); a[q-2, cx+x] = (*C[4 if u > -.3 else 3], 255)      # la quille
    for x, d in ((-L, -1), (L, 1)):      # l'étrave et l'étambot : deux pièces debout, qui dépassent
        for j in range(15):
            for i in range(4): a[s-1-j, cx+x+d*(i-1-(j > 9)*2)] = (*C[(1, 3, 4, 2)[i] if d > 0 else (1, 2, 3, 1)[i]], 255)
    al = a[..., 3] > 0; Y, X = np.mgrid[:H, :W]; e = ((X-cx-14)/11.)**2+((Y-(s-13))/8.)**2+.22*np.sin(X*1.3+g)+.16*np.sin(Y*1.7); O = (e < 1) & al; b = (e < 1.42) & ~O & al; a[b & (X > cx+13)] = (*C[4], 255); a[b & (X <= cx+13)] = (*C[1], 255); a[O] = CREUX
    c = np.zeros_like(al)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): c |= np.roll(al, (dy, dx), (0, 1))
    a[c & ~al] = N; a[O & ~(np.roll(O, 1, 0) & np.roll(O, 1, 1))] = N; return K.ombre(Image.fromarray(a), -7, 1, 9), cx, s
def faille(g=0):
    """dans la roche : deux blocs qui se serrent, et la nuit entre les deux"""
    W, H, cx, s = 190, 130, 95, 104; r = random.Random(g*5+2); q = 1 if g % 2 else -1; L = [R_.bloc(-32, -16, 48, 30, 58+q*8, 500+g, .1, .87, irr=.8), R_.bloc(33, -14, 46, 30, 58-q*10, 510+g, .1, .87, irr=.8), R_.bloc(2, -34, 58, 22, 50, 520+g, .1, .87, irr=.8)]
    im = R_.rocher(L, 530+g, mousse=.1, taille=(W, H, cx, s), calme=True); a = np.array(im); al = a[..., 3] > 0; Y, X = np.mgrid[:H, :W]; m = (np.abs(X-cx-1-2*np.sin(Y*.17+g)) < 8+(Y-s)*.06) & (Y > s-46-3*np.sin(X*.6)) & (Y <= s-2) & al; bord = (np.roll(m, 1, 1) | np.roll(m, -1, 1) | np.roll(m, -1, 0) | np.roll(m, 1, 0)) & ~m & al
    a[bord] = N; a[m] = CREUX; ROC = np.array([list(c)[:3] for c in R_.ROC]); f = m & (X < cx-3+2*np.sin(Y*.3)); a[f, :3] = ROC[0]*.8; return K.ombre(Image.fromarray(a), -7, 1, 9), cx, s
@functools.lru_cache(None)
def piece(nature, g=0):
    f = {'foret': tronc, 'noire': souche, 'greve': coque, 'roche': faille, 'corde': faille}.get(nature); return f(g) if f else None
if __name__ == '__main__':
    o = Image.new('RGBA', (760, 240), (50, 104, 40, 255)); [K.pose(o, piece(n, g), x, y) for n, g, x, y in (('foret', 0, 110, 90), ('noire', 0, 270, 100), ('noire', 1, 390, 100), ('greve', 0, 520, 90), ('greve', 1, 670, 90), ('roche', 0, 120, 220), ('roche', 1, 330, 220))]; o.resize((1520, 480), 0).convert('RGB').save(sys.argv[1])
