"""Le bas de l'esplanade du trône et ses deux bras (R, 30/12 : « refais vraiment en profondeur la transition, quitte à revoir un peu la place »).
La place est en U : à l'ouest elle descend sur le pont du trésor, à l'est elle avance en belvédère au-dessus du lac. Une étoile là où l'allée tourne ; la même bordure fait tout le tour, coupée d'équerre dans les angles rentrants.
Repère d'`ile_tresor` ; appelé par `ile_tresor.sol`."""
import numpy as np
CX, CY, L, R, HAUT, BAS = 16, -660, -349, 381, -880, -507; BRAS, BIAIS, FOND, PONT_BAS = 174, 40, -438, -226      # le milieu, les bords ; la largeur d'un bras, sa coupe ; le bout du belvédère, celui du pont
G_, D_ = L+BRAS, R-BRAS
BORD = [(L+52, HAUT), (R-52, HAUT), (R, HAUT+52), (R, FOND), (D_, FOND), (D_, BAS+BIAIS), (D_-BIAIS, BAS), (G_+BIAIS, BAS), (G_, BAS+BIAIS), (G_, PONT_BAS), (L, PONT_BAS), (L, HAUT+52)]
BELVEDERE = [(D_-BIAIS, BAS-4), (R, BAS-4), (R, FOND), (D_, FOND), (D_, BAS+BIAIS)]; BOUCHE = [(L, BAS-4), (G_+BIAIS, BAS-4), (G_, BAS+BIAIS), (L, BAS+BIAIS)]
AXES = (L+87, R-87); DEBUT = -718      # au-dessus, la place ne change pas
def dedans(X, Y):
    from PIL import Image, ImageDraw
    x0, y0 = int(X[0, 0]), int(Y[0, 0]); m = Image.new('L', X.shape[::-1]); ImageDraw.Draw(m).polygon([(x-x0, y-y0) for x, y in BORD], fill=255); return np.array(m) > 0
def bord(X, Y):
    """à combien du bord, sur quel côté, et où sur ce côté ; un angle rentrant est coupé net"""
    n = len(BORD); E = np.full(X.shape, 1e4); K = np.zeros(X.shape, int); V = []
    for i in range(n):
        (x0, y0), (x1, y1) = BORD[i], BORD[(i+1) % n]; l = np.hypot(x1-x0, y1-y0); ux, uy = (x1-x0)/l, (y1-y0)/l; V.append(((X-x0)*ux+(Y-y0)*uy, -(X-x0)*uy+(Y-y0)*ux, l, ux, uy))
    for i in range(n):
        if BORD[i][1] == BORD[(i+1) % n][1] == PONT_BAS: continue      # là, le pont continue
        t, d, l = V[i][:3]; z = (t >= 0) & (t <= l) & (d >= -1) & (d < E); E[z] = d[z]; K[z] = i
    for i in range(n):
        j = (i+1) % n; a, b = V[i], V[j]
        if a[3]*b[4]-a[4]*b[3] >= 0: continue      # angle rentrant
        e = np.maximum(a[1], b[1]); z = (a[0] > a[2]) & (b[0] < 0) & (e < E); E[z] = e[z]; K[z] = np.where(a[1] > b[1], i, j)[z]
    return E, K
def sol(X, Y):
    """rend l'image (l'opaque seulement où la place est refaite) et son masque"""
    import place as PC
    H, W = X.shape; ox, oy = -int(X[0, 0]), -int(Y[0, 0]); M = dedans(X, Y); k = PC.monts(np.zeros((H, W, 3), np.uint8), M, ox+CX, oy+CY, 'montagnes', (ox+L, oy+HAUT, ox+R, oy+BAS)); T = PC.taille
    k.dalles(); k.losanges(oy+CY, 2); k.octogone(ox+CX, oy+CY); k.patte(ox+CX, oy+CY); o, B, C, P = k.o, k.B, k.C, k.P
    t = np.zeros((140, 174, 3), np.uint8); u = PC.monts(t, np.ones(t.shape[:2], bool), 87, 70, 'montagnes', (0, 0, 174, 140)); u.losanges(70); lz = u.fin()[70-39:70+50, 36:138]; y0 = CY+49
    for ax, n in ((AXES[0], 6), (AXES[1], 1)):      # l'allée descend chaque bras ; du côté de la place, ses deux filets la suivent
        s = 1 if ax < CX else -1; r = s*(X-ax); fin = y0+n*89
        for a, b, T_, l in ((51, 60, B, 15), (60, 69, C, 30)): z = M & (r >= a) & (r < b) & (Y >= y0) & (Y < fin); T(o, z, 9e5+a*1000+s*300+np.floor((Y+2000)/l), T_, 4 if T_ is B else 5, 1, 1)
        for i in range(n): a = oy+y0+i*89; o[a:a+89, ox+ax-51:ox+ax+51] = lz
        z = M & (r >= 69) & (r < 70) & (Y >= y0) & (Y < y0+9); o[z] = C[1]
        if n == 1: z = M & (r >= -51) & (r < 69) & (Y >= fin) & (Y < fin+9); T(o, z, 95e4+np.floor((X+2000)/30), C, 5, 1, 1)
        # l'étoile, là où l'on tourne : la petite sœur de celle du milieu
        dx, dy = X-ax, (Y-CY)/.8; q = np.maximum(np.maximum(np.abs(dx), np.abs(dy)), (np.abs(dx)+np.abs(dy))*.7071); an = np.mod(np.arctan2(dy, dx)/(2*np.pi)*8+.5, 8); f = an-np.floor(an)-.5; c = np.tan(f*2*np.pi/8)*q; z = q < 50; T(o, z & (q >= 42), 7e5+np.floor(an)*60+np.floor((c+200)/21), C, 5, 1, 1); g = z & (q < 42); T(o, g, 6e5+np.floor(q/8)*500+np.floor(an)*60+np.floor((c+200)/13), B, 3, 1, 1); o[z & (np.abs(q-41.6) < .8)] = B[0]
        p = g & (np.abs(c) < (41-q)*.6) & (q > 16); o[p] = np.where((f > 0)[..., None], P[4], P[2])[p]; w = p & (q > 31); o[w] = np.where((f > 0)[..., None], C[6], C[4])[w]; e = p & ~(np.roll(p, 1, 0) & np.roll(p, -1, 0) & np.roll(p, 1, 1) & np.roll(p, -1, 1)); o[e] = B[1]; h = np.hypot(dx, dy); o[h < 17] = B[0]; o[h < 15.5] = C[4]; o[(h < 15.5) & (dx-dy > 9)] = C[6]; o[np.abs(dx)+np.abs(dy) < 9] = B[3]
    E, K = bord(X, Y); n = len(BORD)
    for i in range(n):      # la bordure : de longues pierres, la frise de sommets, toujours entiers
        (x0, yy), (x1, y1) = BORD[i], BORD[(i+1) % n]; v = x0 == x1; droit = v or yy == y1; g = M & (K == i); sg = 1 if v and y1 > yy or x1 > x0 else -1; lg = np.hypot(x1-x0, y1-yy); mil = (yy+y1)/2 if v else (x0+x1)/2; d = sg*(((X-x0)*(x1-x0)+(Y-yy)*(y1-yy))/lg-lg/2); rent = lambda j: (lambda a, b, c: (b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]) < 0)(BORD[j-1], BORD[j], BORD[(j+1) % n])
        carre = lambda j: 0 if rent(j) else 34 if BORD[j][1] == FOND else 0 if BORD[j][1] == PONT_BAS else 14
        ma, mb = carre(i), carre((i+1) % n); lo, hi = -lg/2+ma, lg/2-mb
        if (yy > y1) if v else (x0 > x1): lo, hi = -lg/2+mb, lg/2-ma
        if v and abs(x0-CX) == R-CX: ph = (HAUT+BAS)/2+13-mil; a_ = np.ceil((lo-ph)/26)*26+ph; b_ = np.floor((hi-ph)/26)*26+ph      # les longs côtés gardent leurs sommets d'avant
        else: m_ = np.floor((hi-lo+4)/26); a_ = (lo+hi)/2-m_*13; b_ = a_+m_*26
        z = g & (E < 15); T(o, z, 12e5+i*900+np.floor((d+4000)/32), C, 5, 1, 1); z = g & (E >= 15) & (E < 34); o[z] = B[3]; t = np.mod(d-a_, 26)/13-1; p = z & (d >= a_) & (d < b_) & (E-16 > np.abs(t)*17); o[z & ~p & (np.mod(np.floor(d-a_), 26) == 0) & (d >= a_) & (d < b_)] = B[2]
        o[p] = np.where((t > 0)[..., None], P[5], P[3])[p]; h = p & (E < 23) & (E-16 > np.abs(t)*17+1); o[h] = np.where((t > 0)[..., None], C[6], C[5])[h]
    j = M & (E < 15) & ((K != np.roll(K, 1, 1)) | (K != np.roll(K, 1, 0))); o[j] = C[1]      # un joint net dans chaque angle
    for a, b in ((15, 16.5), (34, 36)): o[M & (E >= a) & (E < b)] = B[1]
    im = k.fin()
    for i in range(6): a = oy+y0+i*89; im[a:a+89, ox+AXES[0]-51:ox+AXES[0]+51] = np.where(M[a:a+89, ox+AXES[0]-51:ox+AXES[0]+51, None], im[a:a+89, ox+AXES[0]-51:ox+AXES[0]+51], lz)      # sous la porte, et jusque dans la cour
    return im, M & (Y >= DEBUT) & (np.hypot(X-CX, (Y-CY)/.8) > 60)
