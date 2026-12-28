"""Les bords du relief et de l'eau, sur l'île : la falaise acceptée (`kit_falaise.py`), posée partout par la même règle.
De face, la roche, par pans droits, l'herbe qui déborde (ses pixels) ; de côté et derrière, jamais de roche : l'herbe s'arrête net, un filet de jour, et son ombre en bas. Une berge est la même falaise, basse. Au pied : l'herbe remonte, ou l'eau clapote."""
import sys; sys.dont_write_bytecode = True
import os, functools, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from masse import cale
import kit_falaise as KF, falaises as FA, sols as SO, plan as PL
ROC, VERT = KF.ROC, KF.VERT; BERGE = 24      # la hauteur d'une berge
VERTS = ('herbe', 'prairie', 'bois', 'noire', 'marais', 'alpage', 'mont')
@functools.lru_cache(None)
def roche(h):
    """la roche acceptée, à la hauteur qu'il faut : basse, on garde le pied des rochers ; haute, deux rangs qui se rejoignent dans une fente"""
    t = KF.rochers(); H = t.shape[0]
    if h <= H: return t[H-h:].copy()
    rang = lambda k: np.roll(t, 211*k, 1) if k % 2 == 0 else np.roll(t, 97+211*k, 1)
    o = rang(0); k = 0
    while o.shape[0] < h: k += 1; n = np.concatenate([rang(k), o]).transpose(1, 0, 2); j = 26; L, B = rang(k), o; o = _coud(L, B, j)
    return o[o.shape[0]-h:]
def _coud(A, B, k):
    """A au-dessus de B : ils se recouvrent sur k rangs, la coupe suit là où ils se ressemblent et devient une fente"""
    a, b = A[-k:].astype(float), B[:k].astype(float); c = np.abs(a-b).sum(-1).T; c[:, :4] += 900; c[:, -4:] += 900; n = len(c); c0 = c.copy()
    for x in range(1, n): p = np.pad(c[x-1], 1, constant_values=1e9); c[x] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    y = int(c[-1].argmin()); o = np.concatenate([A[:-k], B]).copy(); d = A.shape[0]-k
    for x in range(n-1, -1, -1):
        o[d:d+y, x] = A[A.shape[0]-k:A.shape[0]-k+y, x]; o[d+y, x] = ROC[0]
        if x: lo = max(0, y-1); y = lo+int(c[x-1, lo:y+2].argmin())
    return o
def teinte(s, f, m, k): s.im[f][m, :3] = np.clip(s.im[f][m, :3]*np.array(k), 0, 255).astype(np.uint8)
def pousse(m, dx, dy, n):
    r = np.zeros_like(m)
    for k in range(1, n+1): r |= cale(m, round(dy*k), round(dx*k))
    return r
def herbe_du_haut(s, f, haut):
    """« plus haut » se lit à l'herbe : celle du plateau est plus claire"""
    k1, k2 = [np.array([list(c)[:3] for c in SO.T4[n]]).astype(int) for n in ('herbe', 'prairie')]; a = s.im[f][..., :3].astype(int)
    for q in range(4): s.im[f][haut & (np.abs(a-k1[q]).sum(-1) == 0), :3] = k2[q]
def profil(s, f, v, haut, F, bas, h, trou, doux=False):
    """de profil, on ne voit pas la roche (R, 28/12 : « on ne verrait pas vraiment les rochers ; juste une grosse ombre en contrebas du côté gauche ») : l'herbe déborde à peine, un trait ; à gauche, une grosse ombre, aussi large que la falaise est haute"""
    H_, W_ = haut.shape; Y = np.arange(H_)[:, None]+v.gy; I = s.im[f]; eau = s.eau[f]; J = np.array([0, 1, 2, 1, 0, 0, 1, 1, 3, 2, 0, 1, 0, 2, 1, 0, 0, 1, 2, 0, 1, 1, 0]); j = J[(Y//3) % 23]; l = round(h*.34)+4; e = np.array([0, 2, 5, 3, 6, 4, 1, 3, 0, 4, 2, 5, 3])[(Y//11) % 13]*(1 if h > 40 else .5); libre = bas & ~trou & ~F & ~haut
    U_ = haut | F; omb = np.zeros_like(haut); plein = np.zeros_like(haut)
    for k in range(1, l+7): plein = plein | cale(U_, 0, -k) if k <= l-4 else plein; omb |= cale(U_, round(k*.3), -k) & (k <= l+e)
    omb = (omb | cale(plein, round(l*.2), 0)) & libre; s.omb_ = getattr(s, 'omb_', np.zeros((s.h, s.w), bool)); o_ = omb & ~s.omb_[f]; s.omb_[f] |= omb; teinte(s, f, o_, (.58, .6, .66)); T = np.zeros_like(haut)
    for sens in (-1, 1)[:1 if doux else 2]:      # une marche basse : à droite, pas de frange, seulement son ombre (`bord`)
        g = np.zeros_like(haut)
        for k in range(1, 4): g |= cale(haut, 0, sens*k) & (k <= j)
        g &= libre & ~T; vert = np.zeros_like(g); code = [SO.CODE[q] for q in VERTS]
        for k in (1, 2, 3): vert |= cale(np.isin(s.S[f], code) & haut, 0, sens*k)
        g &= vert; I[g, :3] = VERT[3 if sens > 0 else 1]; t = (cale(g, 0, sens) | cale(haut, 0, sens)) & ~g & ~haut & libre; I[t, :3] = (18, 34, 30); T |= g | t
        z = cale(t, 0, sens*2) & ~T & eau & libre & ((np.sin(Y*.061)+np.sin(Y*.137+2)+.7*np.sin(Y*.29+1)) > -.3) & (sens > 0); I[z, :3] = (112, 178, 206)
        if sens > 0: z = cale(F, 0, 3) & ~F & ~cale(F, 0, 2) & ~cale(F, 0, 1) & eau & libre & ((np.sin(Y*.061)+np.sin(Y*.137+2)+.7*np.sin(Y*.29+1)) > -.3); I[z, :3] = (112, 178, 206); z = np.logical_or.reduce([cale(F, 0, k) for k in range(1, 14)]) & ~cale(F, 0, 3) & eau & libre & (s.tuile(SO.cel(43, 12, .5))[f] > -.35); I[z, :3] = (I[z, :3]*.72+np.array([88, 176, 196])*.28).astype(np.uint8)      # l'eau claire du bord suit la falaise jusqu'à son pied (R, 28/12)
        ys, xs = np.nonzero(t & ~eau); s.flancs = getattr(s, 'flancs', [])+[(x+f[1].start, y+f[0].start, sens, h) for y, x in zip(ys.tolist(), xs.tolist()) if (y+v.gy) % 131 == 0]
    return T, omb
def bordure(s, f, haut, bas, F, trou):
    """là où il n'y a pas d'herbe pour déborder (la carrière) : le bord vu d'en haut est fait d'éclats de roche, posés sur le vide ; tout autour, au-dessus d'une paroi aussi : la ligne ne s'arrête pas (R, 28/12)"""
    nu = haut & ~np.isin(s.S[f], [SO.CODE[q] for q in VERTS+('neige', 'route', 'chemin')]); vide = bas | F; pres = lambda n: np.logical_or.reduce([cale(vide, dy, dx) for dy, dx in ((0, n), (0, -n), (n, 0), (-n, 0), (0, n//2), (0, -n//2), (n//2, 0), (-n//2, 0))])
    v, e = (s.tuile(q)[f] for q in SO.cel(58, 16, .7, True)); touche = np.unique(v[nu & pres(9)]); sauf = trou | haut & np.isin(s.S[f], [SO.CODE['chemin'], SO.CODE['route']]); m = nu & np.isin(v, touche) & pres(18) & ~(np.isin(v, np.unique(v[sauf])) & PL.elargi(sauf, 30))      # pas de pierre coupée par un escalier ou une piste ; seulement là : le motif se répète, la même pierre est aussi ailleurs
    if not m.any(): return
    k = np.where(v > -.1, 3, 2); dedans = m & (e > 1.1); jour = dedans & ~(cale(dedans, 2, 0) & cale(dedans, 0, -2)); nuit = dedans & ~(cale(dedans, -2, 0) & cale(dedans, 0, 2)); k = np.where(nuit, k-1, k); k = np.where(jour, 4, k); k = np.where(~dedans, 0, k); s.im[f][m, :3] = np.array([ROC[i] for i in range(5)])[k][m]; o = nu & ~m & (cale(m, 1, 0) | cale(m, 0, -1)); teinte(s, f, o, .72)
def au_niveau(s):
    """le sol au bord de l'eau, là où l'eau est à sa hauteur : une rive, des roseaux. Ailleurs l'eau est en contrebas"""
    niv = s.C.niv; dur = s.C.net(PL.ILOT, *[q[5] for q in PL.ETAGES if q[4] and q[2] > 0]); lit_ = np.where(s.C.terre, niv, np.where(PL.elargi(dur, 12), -9, 0)); return ~(PL.elargi(PL.elargi(s.eau & (lit_ < 1), 14) & s.eau, 14) & (niv > 0) | PL.elargi(s.eau & (lit_ == -9), 14) | np.logical_or.reduce([PL.elargi(niv >= k, 10) & (niv < k) for k in np.unique(niv) if k > 0] or [niv < -99]))      # le filet de sol au pied d'une falaise n'est pas une rive (R, 28/12 : « il ne peut pas y avoir de roseaux ici, c'est censé être une falaise »)
def bord(s, f, v, haut, bas, h, trou, fond=None):
    """tout le tour d'une hauteur, dans le cadre f ; haut, bas : le sol d'en haut, celui d'en bas ; h : la hauteur, en pixels"""
    hc = h if fond is None else np.round(h*fond).astype(int)[None, :]      # une marche qui meurt : de moins en moins haute, puis plus rien, pas même un trait
    if fond is not None: trou = trou | (hc < 7)
    H_, W_ = haut.shape; Y, X = np.mgrid[:H_, :W_]; D = FA.colonne(haut); F = (D > 0) & (D <= hc) & ~haut; ok = np.where((D > 0) & (D <= hc), ~bas, False); F &= ~(np.maximum.accumulate(np.where(ok, Y, -9999), 0) > Y-D); F &= ~trou      # une face ne traverse pas un autre étage
    F &= FA.etendue(F) > 9; eau = s.eau[f]; dehors = ~haut & ~F
    # l'ombre, à gauche et au pied : le jour vient de droite
    T_, omb = profil(s, f, v, haut, F, bas, h, trou, fond is not None); dehors &= ~T_
    # derrière et à droite : un liseré sombre
    fr = lambda t: np.array([2, 3, 2, 4, 3, 2, 3, 4, 3, 2, 4, 2, 3, 4, 2, 3])[(t//2) % 16]; z = np.zeros_like(haut)
    for k in range(1, 5): z |= cale(haut, 0, k) & (k <= fr(Y+v.gy)) | cale(haut, -k, 0) & (k <= fr(X+v.gx))
    if fond is not None: z = np.logical_or.reduce([cale(haut, 0, k) & (k <= np.round((fr(Y+v.gy)+2)*np.clip(fond*1.6-.5, 0, 1))[...]) for k in range(1, 7)])      # une marche basse et naturelle : à droite, une ombre mince qui meurt avec elle ; derrière, l'herbe se rejoint sans un trait
    teinte(s, f, z & dehors & bas & ~omb & ~trou, .7); cote = haut & bas_autour(bas & ~F & ~trou) & (True if fond is None else hc > h*.45); vert = np.isin(s.S[f], [SO.CODE[q] for q in VERTS]); teinte(s, f, cote & vert, (1.28, 1.16, 1.28)); teinte(s, f, cote & ~vert, (1.22, 1.22, 1.2))
    trait = dehors & bas & ~trou & (cale(haut, 0, 1) | cale(haut, 0, -1) | cale(haut, -1, 0)); trait &= fond is None; s.im[f][trait & eau, :3] = (18, 34, 30)
    bordure(s, f, haut & ~trou, bas & ~trou, F, trou)
    if not F.any(): return F
    # la roche
    t = roche(h); V = t[np.clip(D-1, 0, h-1), (X+v.gx+h*3) % t.shape[1]].astype(float); B_ = np.where(haut, Y, 0); B_ = np.maximum.accumulate(np.where(F | haut, B_, 0), 0); e_ = lambda k: np.where(cale(F, 0, k), cale(B_, 0, k, 0), B_); q_ = e_(-8)-e_(8); biais = np.where(np.abs(q_) > 60, 0, q_); fx = np.where(biais > 3, .84, np.where(biais < -3, 1.13, 1.)); fx[F & (D > h-6)] *= .8      # la diagonale prend le jour comme les portes : à gauche l'ombre, à droite le jour
    o = np.zeros_like(F)
    for k in range(1, 15): o |= F & cale(haut, 0, -k)
    fx[o] *= .74; libre = ~haut & ~F & ~T_; g = np.zeros_like(F)
    for k in range(1, 9): g |= F & cale(libre, 0, k) & (k < 6+(Y//7 % 3)*2)
    fx[g & ~o] *= .74; d = np.zeros_like(F)
    for k in range(1, 7): d |= F & cale(libre, 0, -k) & (k < 4+(Y//9 % 3))
    fx[d] *= 1.24; j = F & (cale(haut, 0, 1) | cale(haut, 0, 2)); fx[j] *= 1.2; V = np.clip(V*fx[..., None]*np.where(fx < .9, 1, 0)[..., None]*np.array((.97, .97, 1.06))+V*fx[..., None]*np.where(fx < .9, 0, 1)[..., None], 0, 255); V[F & (cale(haut, 0, 1) | cale(haut, 0, -1))] = ROC[0]
    s.im[f][F, :3] = V[F].astype(np.uint8); b = F & (cale(libre, 0, 1) | cale(libre, 0, -1) | cale(libre, -1, 0)); s.im[f][b, :3] = ROC[0]*.6
    # l'herbe qui déborde : la sienne, au ton du sol d'en haut
    LV = FA.son_herbe(); code = np.where(haut, s.S[f], -1); code = code[np.maximum(Y-D, 0), X]; K = np.where(F & (D <= LV.shape[0]), LV[np.clip(D-1, 0, LV.shape[0]-1), (X+v.gx) % 4096], 0); K = np.where(D > h-6, 0, K); vert = np.isin(code, [SO.CODE[c] for c in VERTS]); T = np.array([[list(c)[:3] for c in SO.T4[n]] for n in SO.NOMS]).astype(int); c2 = np.where(code == SO.CODE['herbe'], SO.CODE['prairie'], code)
    c = T[np.maximum(c2, 0), np.clip(K-1, 0, 3)]; c = np.where((K >= 5)[..., None], VERT[5], c); c = np.where((K == 6)[..., None], VERT[6], c); m = vert & (K > 0) & (K <= 6); s.im[f][m, :3] = c[m].astype(np.uint8); m = vert & (K > 6); s.im[f][m, :3] = ROC[0]
    # au pied
    pied = F & cale(libre & bas, -1, 0); r = random.Random(int(v.gx)*7+int(v.gy)); ys, xs = np.nonzero(pied); I = s.im[f]; bruit = lambda x: int(1.5+1.6*np.sin(x*1.9)+1.3*np.sin(x*.83)); part = lambda x: np.sin(x*.061)+np.sin(x*.137+2)+.7*np.sin(x*.29+1)
    for y, x in zip(ys.tolist(), xs.tolist()):
        if y+4 >= H_: continue
        w = x+v.gx
        if eau[y+1, x]:      # l'eau : un trait sombre, puis un clapot clair, interrompu
            I[y+1, x, :3] = (22, 48, 84); I[y+2, x, :3] = I[y+2, x, :3]*.8
            if part(w) > -.7: I[y+3, x, :3] = (112, 178, 206)
            if part(w+40) > .9: I[y+5 if y+5 < H_ else y, x, :3] = (74, 138, 176)
        elif part(w) > .1 and s.S[f][y+1, x] in [SO.CODE[c] for c in VERTS]:
            n = max(0, bruit(w))
            for k in range(n+1):
                if y-k >= 0: I[y-k, x, :3] = VERT[1] if k == n and n > 1 else VERT[2]
            if (w*2654435761 >> 7) % 23 == 0: s.touffes = getattr(s, 'touffes', [])+[(x+f[1].start, y+f[0].start+2, w, int(s.S[f][y+1, x]))]
    return F
def bas_autour(b): return cale(b, 0, 1) | cale(b, 0, 2) | cale(b, 0, -1) | cale(b, 0, -2) | cale(b, 1, 0) | cale(b, 2, 0)
def quai(s):
    """la digue : de la pierre jusqu'au bord, un rebord d'éclats de roche tout autour, et de face, un petit mur au-dessus de l'eau ; ni sable, ni terre, ni roseaux (R, 28/12)"""
    m = getattr(s, 'mole_', None)
    if m is None or not m.any(): return
    f = (slice(None), slice(None)); non = np.zeros_like(m); h = 13; D = FA.colonne(m); F = (D > 0) & (D <= h) & ~m & s.eau; bordure(s, f, m, s.eau, non, non); s.quai_ = F; t = roche(80)[-h:]; Y, X = np.mgrid[:s.h, :s.w]
    s.im[F, :3] = (t[np.clip(D-1, 0, h-1), (X+s.gx) % t.shape[1]]*.82).astype(np.uint8)[F]; g = F & (D == 1) | ~m & s.eau & (cale(m, 0, 1) | cale(m, 0, -1) | cale(m, -1, 0)); s.im[g, :3] = ROC[0]*.6; b = F & (D == h); s.im[b, :3] = (22, 48, 84); e = cale(b, 2, 0) & ~F & s.eau & (np.sin((X+s.gx)*.061)+np.sin((X+s.gx)*.137+2) > -.9); s.im[e, :3] = (112, 178, 206)
def berges(s, trou):
    """l'eau au niveau du sol (R, 28/12 : « soit il y a des roseaux qui poussent à côté de l'eau, soit c'est une falaise avec l'eau en contrebas ») : l'herbe, un filet de terre mouillée, l'eau claire du bord ; aucune hauteur, aucune ombre"""
    S, c = s.S, SO.CODE; pres = PL.elargi(s.face, 3) | ~au_niveau(s)
    eau = s.eau & ~s.face; vert = np.isin(S, [c[q] for q in VERTS]) & ~s.face; j = np.array([2, 3, 3, 4, 3, 2, 2, 3, 4, 5, 4, 3, 2, 3, 3, 2]); Y, X = np.mgrid[:s.h, :s.w]; e = j[((X+s.gx)//5+(Y+s.gy)//7) % 16]; loin = np.full(S.shape, 99); d = eau.copy()
    for k in range(1, 7): n = PL.elargi(eau, k); loin[n & ~d] = k; d |= n
    m = vert & ~pres & ~s.tab & ~trou & (loin <= e); s.im[m, :3] = (112, 84, 52); z = m & (loin == e) ; s.im[z, :3] = (70, 58, 36); z = m & (loin == 1); s.im[z, :3] = (78, 60, 44)
    q = vert & ~pres & (loin == e+1) & ~s.tab & ~trou; s.im[q, :3] = (s.im[q, :3]*.72).astype(np.uint8)
