# REFUSÉ PAR GUILLAUME, NE PAS REPRENDRE : l'animation de l'écran de titre (2/1/2027 ; `reserve.md`). Gardé seulement parce que d'autres programmes ou le plan s'en servent encore, ou pour mémoire.
"""L'écran-titre : le palais flottant, la nuit, et ce que dit le nom du jeu : quelqu'un file sur le quai avec la poule aux œufs d'or, la garde à ses trousses. Les grandes lettres sont celles de `lettres.py`, agrandies sans flou (les escaliers deviennent des biais), en trois tons, avec leur épaisseur.
python3 titre.py <dossier de l'île> -> ecran-titre.png et titre.gif ; python3 titre.py <dossier> vue <png> <t,t,…>"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vivre import *
from ecran import *
import lettres as LE, vie_scenes as VS
def double(m):
    """agrandir deux fois : un coin en escalier devient un biais"""
    p = np.pad(m, 1); P, A_, B_, C, D = p[1:-1, 1:-1], p[:-2, 1:-1], p[1:-1, 2:], p[1:-1, :-2], p[2:, 1:-1]; o = np.zeros((m.shape[0]*2, m.shape[1]*2), bool)
    o[::2, ::2] = np.where((C == A_) & (C != D) & (A_ != B_), A_, P); o[::2, 1::2] = np.where((A_ == B_) & (A_ != C) & (B_ != D), B_, P); o[1::2, ::2] = np.where((D == C) & (D != B_) & (C != A_), C, P); o[1::2, 1::2] = np.where((B_ == D) & (B_ != A_) & (D != C), D, P); return o
def triple(m):
    p = np.pad(m, 1); A_, B_, C, D, E, F, G, H, I = [p[j:j+m.shape[0], i:i+m.shape[1]] for j in range(3) for i in range(3)]; o = np.repeat(np.repeat(m, 3, 0), 3, 1); W = np.where
    o[::3, ::3] = W((D == B_) & (D != H) & (B_ != F), D, E); o[::3, 1::3] = W((D == B_) & (D != H) & (B_ != F) & (E != C) | (B_ == F) & (B_ != D) & (F != H) & (E != A_), B_, E); o[::3, 2::3] = W((B_ == F) & (B_ != D) & (F != H), F, E)
    o[1::3, ::3] = W((H == D) & (H != F) & (D != B_) & (E != A_) | (D == B_) & (D != H) & (B_ != F) & (E != G), D, E); o[1::3, 2::3] = W((B_ == F) & (B_ != D) & (F != H) & (E != I) | (F == H) & (F != B_) & (H != D) & (E != C), F, E)
    o[2::3, ::3] = W((H == D) & (H != F) & (D != B_), D, E); o[2::3, 1::3] = W((F == H) & (F != B_) & (H != D) & (E != G) | (H == D) & (H != F) & (D != B_) & (E != I), H, E); o[2::3, 2::3] = W((F == H) & (F != B_) & (H != D), F, E); return o
def gonfle(m, k):
    for _ in range(k): p = np.pad(m, 1); m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m
def grosses(t, T, k=6, ecart=4, epais=5, trait=2):
    """un mot en grandes lettres : la face (le haut clair, le bas sombre, un filet de lumière en haut à droite), son épaisseur dessous, un trait noir autour"""
    L = []
    for c in t:
        P, w = LE.glyphe(c); m = np.zeros((7, w), bool); [m.__setitem__((y, x), True) for x, y in P if 0 <= y < 7]; m = np.pad(m, 1); m = triple(m) if k == 3 else double(triple(m)) if k == 6 else double(double(triple(m))) if k == 12 else double(m); m = m[k:-k, k:-k].copy()
        if c in 'BDEFLPR': m[:k, :k] = True; m[-k:, :k] = True      # une hampe droite garde ses angles, sinon un D se lit O
        L.append(m)
    W = sum(m.shape[1]+ecart for m in L)-ecart; H = L[0].shape[0]; F = np.zeros((H, W), bool); x = 0; X = []
    for m in L: F[:, x:x+m.shape[1]] |= m; X.append(x); x += m.shape[1]+ecart
    b = trait+2; F = np.pad(F, ((b, b+epais), (b, b))); d = lambda m, dx, dy: np.roll(np.roll(m, dx, 1), dy, 0); E = F.copy()
    for e in range(1, epais+1): E |= d(F, 0, e)
    T = [tuple(c) for c in T]; im = np.zeros(F.shape+(4,), np.uint8); im[gonfle(E, trait)] = N; im[E] = T[0]; q = E & ~d(E, 0, -1); im[q & ~F] = tuple(int(v*.7) for v in T[0][:3])+(255,); y = np.arange(F.shape[0])[:, None]-b; h = F & (y < H*.42); im[F] = T[2]; im[h] = T[3]; im[F & (y >= H*.78)] = T[1]
    im[F & ~d(F, 0, 1)] = T[4]; im[F & ~d(F, -1, 0) & (y < H*.7)] = T[4]; im[F & ~d(F, 1, 0)] = T[1]; return Image.fromarray(im), [x+b for x in X], b
X0, Y0 = 17.85, 60.86; QUAI = 341
@functools.lru_cache(None)
def fond(dossier):
    I = IL.Ile(dossier); I.d['bateaux'] = []; I.d['batiments'] = [b for b in I.d['batiments'] if b['y'] < 64]; L, P, c = I.coin(X0, Y0, X0+6.05, Y0+3.45, brut=True); im = L.rend(); a = P(X0, Y0); return im, a, [(x, y, r*IL.U) for x, y, r in L.feux]
VOL = 150
def scene(dossier, t):
    """il descend la passerelle, il court ; deux gardes sortent derrière lui, l'épée levée"""
    im, (ox, oy), feux = fond(dossier); im = im.copy(); v, g1, g2 = Q('bertrade_houx'), Q('tanguy_recif'), Q('soazig_rivage'); PASSE = PASSERELLE; Y = QUAI+oy; L = []
    def ou(u):      # le long du chemin : la passerelle, puis le quai vers la droite
        y = PASSE[1]+u; return (PASSE[0]+ox, y+oy, 'S') if y < QUAI else (PASSE[0]+ox+(y-QUAI), Y, 'E')
    def court(u, qui, arme=None):
        if u < 0: return
        x, y, w = ou(u); pas = int(u/7) % 8
        if x > ox+LARGE+30: return
        def f():
            pose_(im, x, round(y), qui, w, pas)
            if arme: mx, my = (x+9, y-20) if w == 'E' else (x-9, y-18); colle(im, round(mx), round(my), O.dessin('épée', 3, 1 if w == 'E' else -1, 22.5)); colle(im, round(mx), round(my), main(qui))
            else:
                h = (0, 1, 1, 0)[(t//2) % 4]; p = M.POULE['nid']; mx, my = (x+8, y-9-h) if w == 'E' else (x+7, y-9-h); colle(im, round(mx), round(my), p); colle(im, round(mx)-2, round(my)-1, main(qui))
        L.append((y, f))
    court(t*3.1-8, v); court((t-32)*3.1, g1, 1); court((t-46)*3.1, g2, 1); [f() for _, f in sorted(L, key=lambda q: q[0])]
    for e in range(0, 130, 13):
        u = e*3.1-8
        if u > 0 and t >= e: x, y, _ = ou(u); V.plumes(im, round(x), round(y)-12, t-e, e)
    im = NU.nuit(im, feux, 1.); return im.convert('RGBA').crop((ox, oy, ox+LARGE, oy+HAUT))
PASSERELLE = (419, 262)
def titre(im, choisi=0):
    a, _, _ = grosses('GRAND THEFT', gam('4a5470 8c98b0 c4ccd8 e4e8ec ffffff'), 3, 3, 3); b, X, k = grosses('POULE', gam('7a3c10 d88428 f0a838 fcc850 fff0b0'), 6, 5, 6); x, y = 24, 22
    im.alpha_composite(a, (x, y)); im.alpha_composite(b, (x+(a.width-b.width)//2, y+30)); l = x+(a.width-b.width)//2+X[3]; colle(im, l+18, y+30+k+36, M.POULE['nid'])
    for i, m in enumerate(('Continuer', 'Nouvelle partie', 'Réglages')):
        u, w = y+112+i*21, 122; X_ = x+(a.width-w)//2; cadre(im, X_, u, X_+w, u+17, fond=(BOIS_[2] if i == choisi else BOIS_[1])); ecrit(im, X_+w//2+1, u+5, m, OR_ if i == choisi else (232, 214, 180, 255), contour=N, ou='c')
        if i == choisi: ecrit(im, X_+10, u+5, '→', OR_, contour=N)
    ecrit(im, x+a.width//2, y+184, 'L’île vit sans toi. À toi d’y faire ta place.', (190, 204, 232, 255), contour=(10, 16, 40, 255), ou='c'); return im
OR_ = gam('fcc850')[0]
if __name__ == '__main__':
    v = sys.argv[1:]; g = lambda a, k: a.resize((a.width*k, a.height*k), 0)
    if v[1:2] == ['vue']: I = [titre(scene(v[0], int(t))) for t in v[3].split(',')]; W = Image.new('RGB', (LARGE*2*min(2, len(I)), HAUT*2*((len(I)+1)//2))); [W.paste(g(a, 2).convert('RGB'), (k % 2*LARGE*2, k//2*HAUT*2)) for k, a in enumerate(I)]; W.save(v[2])
    else: g(titre(scene(v[0], 62)), 3).convert('RGB').save(art_('ecran-titre.png')); O.gif('titre.gif', [g(titre(scene(v[0], t)), 2) for t in range(VOL)], 50, 12)
