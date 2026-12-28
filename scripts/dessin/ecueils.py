"""Les écueils (R, 28/12 : « quelques rochers dans l'eau, texture dédiée, dès qu'il y a la mer ») : des rochers usés par les vagues, à demi noyés. La roche de la falaise, mais mouillée au pied, une ceinture d'algues, des coquillages ; dessous, la roche devinée dans l'eau ; autour, l'écume. Jamais de trait noir au ras de l'eau.
`ecueil(sorte, g)` : l'image, son milieu et sa ligne d'eau ; `pose(im, x, y, sorte, g)`. python3 ecueils.py <png> : la planche"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import rochers as R_
hx = lambda t: np.array([[int(c[i:i+2], 16) for i in (0, 2, 4)] for c in t.split()])
ALGUE = hx('12241e 1c362a 2c4c32 44663a 627e46'); FOND = hx('0f3452 15405f 1d4e6e 2a627e'); ECUME = hx('3f86ae 7cbcd6 c4e8f2'); COQUE = hx('a8a698 e0dccc')
SORTES = {'grand': [(8, -16, 56, 28, 46, .2), (-26, -8, 34, 20, 26, .16), (36, -5, 24, 15, 18, .16)], 'dent': [(0, -10, 26, 20, 40, .34), (17, -4, 18, 13, 17, .24)], 'moyen': [(-4, -10, 38, 22, 24, .2), (22, -4, 20, 14, 13, .16)], 'plat': [(0, -8, 44, 20, 11, .16), (-26, -3, 18, 12, 8, .14)], 'petit': [(0, -6, 22, 14, 13, .22)],
          'geant': [(-6, -34, 118, 58, 128, .2), (-62, -14, 62, 36, 74, .17), (56, -14, 58, 34, 52, .16), (16, -2, 46, 24, 27, .15), (-30, 2, 28, 16, 14, .16)],
          'haut': [(-6, -34, 118, 58, 146, .18), (-62, -14, 62, 36, 82, .16), (56, -14, 58, 34, 58, .16), (16, -2, 46, 24, 27, .15), (-30, 2, 28, 16, 14, .16)]}      # le même, plus haut : le bord de la falaise reste caché derrière lui, et son pied ne monte pas sur le sable (R, 28/12)
# s'arrête contre une plage (R, 28/12)
def sinue(x, g): return np.sin(x*.31+g)*1.1+np.sin(x*.83+g*2.3)*.8
SEC = {}      # la roche au sec, sans son eau
@functools.lru_cache(None)
def ecueil(sorte, g=0):
    s = -1 if g % 2 else 1; B = [R_.bloc(s*x, y, w, p, h, 700+g*13+i*7, e, .8, irr=1) for i, (x, y, w, p, h, e) in enumerate(SORTES[sorte])]
    W, H, cx, sol = (300, 260, 150, 200) if sorte in ('geant', 'haut') else (150, 130, 75, 96); a = np.array(R_.rocher(B, 700+g, taille=(W, H, cx, sol), mousse=0, calme=True)).astype(int); a[a[..., 3] < 255] = 0; m = a[..., 3] > 0; Y, X = np.mgrid[:H, :W]; o = np.zeros((H, W, 4), int)
    c = np.nonzero(m.any(0))[0]; bas = np.full(W, -99); bas[c] = [np.nonzero(m[:, x])[0].max() for x in c]; eau = bas-(6 if sorte in ('grand', 'dent', 'geant', 'haut') else 4)+np.round(sinue(np.arange(W), g)*.5).astype(int)      # la ligne d'eau, sur chaque colonne
    eau = np.max([np.where(np.roll(eau, k) > 0, np.roll(eau, k)-abs(k)//3, -99) for k in range(-9, 10)], 0); eau[bas < 0] = -99      # sur un flanc presque droit, l'eau reste au pied : elle ne remonte pas le long de la roche, qui garde son trait noir jusqu'en bas (R, 28/12 : « il manque un trait noir ici »)
    sec = m & (Y <= eau[None]); d = eau[None]-Y      # d : la hauteur au-dessus de l'eau
    noye = np.zeros((H, W), bool)      # sous l'eau : la même roche, plus large, qui se perd
    for dx in range(-5, 6):
        for dy in range(0, 9-abs(dx)): q = np.roll(np.roll(m & ~sec | m & (d < 3), dx, 1), dy, 0); noye |= q
    noye &= ~sec & (Y > eau.max()-60); z = Y-np.where(eau[None] > 0, eau[None], 0); t = np.clip(np.where(z < 4, 2, np.where(z < 8, 1, 0))+((X*3+Y*7) % 23 < 3), 0, 3); coupe = noye & (sinue(X+Y*1.7, g) > -1.3); o[coupe, :3] = FOND[t[coupe]]; o[coupe, 3] = 255
    o[sec, :3] = a[sec][:, :3]; o[sec, 3] = 255; clair = a[..., :3].sum(-1)
    mou = sec & (d < 10+sinue(X, g+1)*1.6); o[mou, :3] = (o[mou, :3]*np.array([.62, .68, .74])).astype(int)      # la roche mouillée, plus sombre
    al = sec & (d < 4+sinue(X*.7, g+4)*1.1); k = np.clip(np.where(d < 2, 1, 2)+(clair > 330)+((X*5+Y*3+g) % 11 < 2)-((X*3+Y+g) % 7 < 2), 0, 4); noir = clair < 60; o[al & ~noir, :3] = ALGUE[k][al & ~noir]      # les algues
    r = np.random.default_rng(g+3); P = np.argwhere(sec & (d > 6) & (d < 13) & (clair > 200)); 
    for y, x in P[r.permutation(len(P))[:len(P)//46+2]]: o[y, x, :3] = COQUE[1]; o[min(H-1, y+1), x, :3] = COQUE[0]*.8      # des coquillages
    bord = np.zeros((H, W), bool); q = np.pad(sec, 1); bord = (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~sec & (Y > eau[None]-7*(eau[None] < 0)) & (Y > eau.max()-(60 if sorte in ('geant', 'haut') else 26))      # l'écume : collée à la roche, puis une vague qui s'en va, rompue
    pr = np.zeros(W, bool); pr[c] = True; col = lambda k: (np.abs(Y-(eau[None]+k)) < .6) & pr[None]
    f1 = col(1) & ~sec; o[f1, :3] = ECUME[np.where((X+g) % 9 < 6, 2, 1)][f1]; o[f1, 3] = 255; f2 = col(2) & ~sec & ((X*3+g*5) % 13 < 6); o[f2, :3] = ECUME[1]; o[f2, 3] = 255
    for e, u, seuil in ((5, 1, .1), (9, 0, .9)):
        x0, x1 = c.min()-e, c.max()+e; xc, l = (x0+x1)/2, (x1-x0)/2; ys = eau[c].max()+2; v = np.clip(1-((X-xc)/l)**2, 0, 1)**.5; yy = ys-7+np.round(v*(e+5)); w = (Y == yy) & (X >= x0) & (X <= x1) & (np.sin(X*.37+g+e) > seuil-.6) & ~sec; o[w, :3] = ECUME[u]; o[w, 3] = 255
        for sx, px in ((-1, x0), (1, x1)):
            for i in range(4): yy_ = ys-8-i; xx = int(px-sx*(i//2)); 0 <= xx < W and not sec[yy_, xx] and i % 3 != 2 and o.__setitem__((yy_, xx), (*ECUME[u], 255))
    SEC[sorte, g] = sec; return Image.fromarray(o.astype(np.uint8), 'RGBA'), cx, int(np.median(eau[c]))
def dans(s, x, y, sorte, g=0):
    """le même, dans une vue : son eau et son écume ne se dessinent que sur de l'eau ; jamais sur la paroi ou le sable qui est derrière (R, 28/12)"""
    q, cx, cy = ecueil(sorte, g); a = np.array(q); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; u, v = X+round(x)-cx, Y+round(y)-cy; ici = (u >= 0) & (u < s.w) & (v >= 0) & (v < s.h); mer = np.ones(ici.shape, bool); mer[ici] = (s.eau & ~s.face & ~getattr(s, 'quai_', np.zeros_like(s.eau)))[v[ici], u[ici]]; a[~SEC[sorte, g] & ~mer] = 0; return Image.fromarray(a), cx, cy
def pose(im, x, y, sorte, g=0): q, cx, cy = ecueil(sorte, g); im.alpha_composite(q, (round(x)-cx, round(y)-cy))
if __name__ == '__main__':
    o = Image.new('RGBA', (560, 300), (31, 86, 130, 255)); r = np.random.default_rng(1); d = o.load()
    for _ in range(420): x, y, l = r.integers(0, 540), r.integers(0, 300), r.integers(3, 12); [d.__setitem__((int(min(559, x+i)), int(y)), (23, 69, 110, 255) if _ % 2 else (42, 106, 152, 255)) for i in range(l)]
    for j in range(3): [pose(o, 60+i*110, 70+j*95, s, j) for i, s in enumerate(q for q in SORTES if q not in ('geant', 'haut'))]
    o.convert('RGB').resize((o.width*3, o.height*3), 0).save(sys.argv[1])
