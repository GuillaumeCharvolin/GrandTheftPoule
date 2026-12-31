"""L'île du trésor des montagnes (R, 30/12 : « une cathédrale sur la rivière ») : son quai de pierre, son seul pont fait pour s'y battre, la porte entre l'armurerie et la cathédrale.
Repère : x = 0 dans l'axe du château, y = 0 au pied de la cathédrale, en pixels ; son cœur est dans `plan.COEURS`. python3 ile_tresor.py : tout redessiner et ranger (art/kit) ; ensuite `monde.py` relit les deux images."""
import sys; sys.dont_write_bytecode = True
import os, functools; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
QUAI = [(-506, -236), (470, -236), (540, -172), (540, 16), (432, 110), (-468, 110), (-576, 16), (-576, -172)]
YG = -92      # le mur de la porte du pont : il arrive au milieu des murs de ses deux voisins, pas à leur coin du fond (R, 31/12)
XP, LP, YP = -262, 87, -505; PONT = [(XP-LP, YP), (XP+LP, YP), (XP+LP, -226), (XP-LP, -226)]      # le pont : son axe, sa demi-largeur, là où il touche l'esplanade du château
DC, RH, EP, PR = 36, 15, 24, 54; ARM = -472      # la cathédrale est décalée à droite ; la hauteur des rambardes, du quai ; l'armurerie
PLACE = (-349, -880, 381, -507); YL = -611      # l'esplanade du château, vue d'ici : le pont en fait partie (R, 30/12) ; YL : là où son allée de losanges tourne vers le pont
PILES = [YP+75, YP+181]; PALIER = int(os.environ.get('PALIER_TRESOR', '3'))
FICHIERS = {k: os.path.join(ICI, '..', '..', 'art', 'kit', f'ile-tresor-{k}.png') for k in ('sol', 'corps')}
MEUBLES = [('ile_sol', 0, -881), ('ile_corps', 0, -8), *(('brasier', XP+s*(LP+3), y+16) for s in (-1, 1) for y in PILES[:1]), ('marches_ile', DC, 156), *(('brasier', x, y) for x, y in ((DC-68, 26), (DC+68, 26), (-486, 50), (452, 50))), ('ourse', DC-298, 84), ('ourse', DC+298, 84), *(('brasier', x, -480) for x in (246, 340))]
if PALIER < 3: MEUBLES = [q for q in MEUBLES if q[0] != 'ourse' and (PALIER == 2 or q[0] != 'marches_ile')]+[('ourse', XP, 14)]      # avant le palier 3, une seule ourse, au milieu de la cour
def relit(k):
    from PIL import Image
    p = os.environ.get('PALIER_TRESOR', '3'); f = FICHIERS[k] if p == '3' else FICHIERS[k].replace('.png', f'-{p}.png'); im = Image.open(f);      # PALIER_TRESOR=1 ou 2 : la ville avec la cathédrale de ce palier (`cathedrale_paliers.py`)
    im.load(); x, y = map(int, im.text['pied'].split(',')); return im.convert('RGBA'), x, y
def _marches():
    import rempart as RP; im = RP.marches(150, 5, 'montagnes'); im = im[0] if isinstance(im, tuple) else im; from PIL import Image; import numpy as np
    im = im if isinstance(im, Image.Image) else Image.fromarray(np.asarray(im).astype(np.uint8)); return im.convert('RGBA'), im.width//2, im.height
def _barque():
    import barques as BA; q = BA.barque('s', 1); i = q[0].convert('RGBA'); return i, i.width//2, i.height
def _sol(): im, x, y = relit('sol'); return im, x, y-881      # rangé sous tout le reste (-881), dessiné à sa place
PIECES = dict(ile_sol=_sol, ile_corps=functools.partial(relit, 'corps'), marches_ile=_marches, barque=_barque)
# ------------------------------------------------------------------ le dessin
W, H, OX, OY = 1300, 1500, 650, 1150
def place_(A, T, pont, palier, X, Y):
    """la place aux paliers 1 et 2 (R, 31/12 : « il faut qu'on change la place carrément ») : elle grandit comme les marchés validés (`place.terre`, `place.galets`). 1 : une île d'herbe, de la terre battue, des pas de pierre d'une porte à l'autre ; 2 : le même quai, en pavés"""
    import numpy as np, place as PC, sols as SO; from PIL import Image, ImageFilter; from pave import ecart
    PC.NOM_[0] = "l'île du trésor"; cx, cy = OX+XP, OY+8; PC.ROND['montagnes'] = 96; seuil = pont | (np.abs(X-XP) < 51) & (Y < YG-3)
    if palier == 2:
        m = T & ~seuil; im = PC.galets(A[..., :3].copy(), m, cx, cy, 'montagnes', (OX-576, OY-236, OX+540, OY+110)); A[m, :3] = im[m]
        E = ecart(T, 30); z = T & ~seuil & ~(pont | np.roll(pont, 30, 0)); jt = np.mod(np.where(np.abs(X) > 520, Y, X), 27) == 0      # le même bord clair qu'au palier 3, sans bleu ni frise (R, 31/12 : « les bordures j'aime pas trop »)
        for a, b, c in ((0, 1, (0, 0, 0)), (1, 3, (226, 234, 242)), (3, 13, (188, 200, 214)), (13, 14, (112, 124, 144)), (14, 15, (58, 60, 70))): A[z & (E > a) & (E <= b), :3] = c
        A[z & (E > 1) & (E <= 13) & jt, :3] = (112, 124, 144)
        q = np.hypot(X-XP, (Y-2)/PC.APLATI); an = np.arctan2(Y-2, X-XP)/(2*np.pi)*30; z = T & ~seuil      # le rond de la cour : le même anneau clair que le bord du quai, un trait de chaque côté (R, 31/12 : « la transition avec le sol classique »)
        for a, b, c in ((82, 84, (58, 60, 70)), (84, 96, (188, 200, 214)), (96, 98, (58, 60, 70)), (98, 100.5, (112, 124, 144))): A[z & (q >= a) & (q < b), :3] = c
        A[z & (q >= 94) & (q < 96) & (Y < 2), :3] = (226, 234, 242); A[z & (q >= 84) & (q < 86.5) & (Y > 2), :3] = (226, 234, 242); A[z & (q >= 84) & (q < 96) & (np.abs(an-np.round(an)) < .055), :3] = (112, 124, 144)
    else:
        g = Image.fromarray(((T | np.roll(T, 14, 0))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26)); n = np.array(SO.bru(35, 64))[Y.astype(int) % 256, X.astype(int) % 256]+.6*np.array(SO.bru(12, 21))[Y.astype(int) % 256, X.astype(int) % 256]; ile = (np.asarray(g).astype(float)+n*26 > 128) & ~pont; A[(Y > -238) & ~pont & ~seuil & ((X < XP-LP-24) | (X > XP+LP+24) | (Y > -200))] = 0
        B = np.zeros_like(ile)
        for k in range(1, 5): B |= np.roll(ile, k, 0)
        B &= ~ile & ~pont; clair = np.roll(ile, 13, 0) | np.asarray(Image.fromarray((ile*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))) > 30; w = clair & ~ile & ~B & ~pont & (A[..., 3] == 0); A[w] = (120, 190, 196, 46)
        he = np.array(SO.matiere('herbe'))[..., :3]; q = ile & ~seuil; A[q, :3] = he[Y % 256, X % 256][q]; A[q, 3] = 255; A[B] = (94, 62, 40, 255); A[B & ~np.roll(B, 1, 0)] = (52, 34, 24, 255); E = ecart(ile, 60); b = q & (E < 2.5); A[b, :3] = (A[b, :3]*.74).astype(np.uint8)
        B8 = lambda g_, p: np.array(SO.bru(g_, p))[Y.astype(int) % 256, X.astype(int) % 256]; m = ile & (E > 25+B8(35, 64)*7+B8(41, 17)*6+B8(52, 7)*3) & ~seuil & (Y > -200)      # l'herbe finit par une seule ligne souple, sans éclats posés sur la terre (R, 31/12 : « c'est pas parfait la transition d'herbe »)
        im = PC.terre(A[..., :3].copy(), np.ones_like(m), cx, cy, 'montagnes', (OX-576, OY-236, OX+540, OY+110)); A[m, :3] = im[m]
        P = PC.hx(PC.PAVES['montagnes']); o = A[..., :3].astype(float); K = [(c, l) for c in range(26) for l in (0, 1)]+[(c, -k) for c in (0, 1) for k in range(1, 5)]+[(c, -k) for c in (24, 25) for k in (1, 2)]+[(c, -k) for c in (9.55, 10.55) for k in (7, 8)]      # le chemin : des pas de pierre entiers, tous sur la même grille ; il longe la cour et monte droit à chaque porte (R, 31/12 : « le chemin tourne bizarrement »)
        for n_, (c, l) in enumerate(K):
            t = [float(PC.tire(n_, v)) for v in (2, 5, 9, 12)]; x_, y_ = XP-207+c*20.6+t[0]*2-1, 58+l*18+t[1]*2-1; z = ((X-x_)/(8.1+t[2]))**4+((Y-y_)/(7.2+t[3]*.8))**4 < 1; PC.taille(o, z, np.full(z.shape, 7e4+n_*3), P, 3, 1, 1); b = z & ~np.roll(z, -1, 0); o[b] = P[0]; b = ~z & np.roll(z, 1, 0); o[b] *= .8
        A[..., :3] = np.clip(o, 0, 255).astype(np.uint8); H_ = ile & ~m & ~seuil & (Y > -200)
        for k in (1, 2, 3): b = m & np.roll(H_, k, 0); A[b, :3] = (A[b, :3]*(.72 if k < 3 else .9)).astype(np.uint8)      # l'ombre de l'herbe sur la terre
        b = H_ & np.roll(m, -1, 0); A[b, :3] = (28, 74, 20); b = H_ & np.roll(m, 1, 0); A[b, :3] = (80, 154, 56)
        for i in range(90):      # quelques brins passent la ligne
            r_ = PC.tire(i, 3), PC.tire(i, 8); ys, xs = np.nonzero(H_ & (np.roll(m, 1, 0) | np.roll(m, -1, 0))); k = int(float(r_[0])*len(ys)); y_, x_ = ys[k], xs[k]
            for dx, h_ in ((-2, 3), (0, 5), (2, 4)): A[y_-h_:y_+1, x_+dx, :3] = (60, 130, 44); A[y_-h_, x_+dx, :3] = (96, 170, 66)
        I = Image.fromarray(A); import monde as MO
        for x, y, l, h, k in ((-556, 52, 62, 34, 3), (-520, 84, 34, 18, 6), (404, 114, 66, 36, 5), (456, 98, 36, 18, 4), (548, -40, 52, 32, 7)):      # la rive : des rochers de la montagne, par groupes
            i, a, b = MO.amas(l, h, k); f = Image.new('RGBA', I.size); f.paste(i, (OX+x-a, OY+y-b)); f = np.array(f); v = f[..., 3] > 200; c = (np.roll(v, 2, 0) | np.roll(v, 3, 1) | np.roll(v, -3, 1)) & ~v & ~ile & (np.array(I)[..., 3] < 255) & (Y > y-14); a_ = np.array(I); a_[c] = (120, 196, 214, 150); I = Image.fromarray(a_); f[~v] = 0; I.alpha_composite(Image.fromarray(f))
        A = np.array(I)
    PC.NOM_[0] = None; PC.ROND.pop('montagnes'); return A
def sol(palier=3):
    """le quai et le pont, à plat : les dalles des montagnes, un chemin de losanges qui descend du pont et passe la porte, la frise de sommets, la face dans l'eau"""
    import numpy as np; from PIL import Image, ImageDraw; import place as PC, esplanade as ES_, cathedrale as Q; from cathedrale import rend, pave, groupe, SOMBRE, CREME
    from pave import ecart
    Y, X = np.mgrid[:H, :W]; X, Y = X-OX, Y-OY; A = np.zeros((H, W, 4), np.uint8)
    def forme(p): m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([(x+OX, y+OY) for x, y in p], fill=255); return np.array(m) > 0
    T = forme(QUAI); P = (X >= XP-LP) & (X < XP+LP) & (Y >= YP) & (Y < -226); becs = np.zeros_like(P)
    for p in PILES:
        for s in (-1, 1): becs |= np.abs(Y-p)+np.abs(X-XP-s*LP)*1.2 < 30
    tout = T | P | becs; face = np.zeros_like(T)
    for k in range(1, EP+1): face |= np.roll(T, k, 0)
    face &= ~T; bec_f = np.zeros_like(T)
    for k in range(1, 15): bec_f |= np.roll(becs, k, 0)
    bec_f &= ~tout; om = (np.roll(T | face, (22, 6), (0, 1)) | np.roll(P | becs, (14, 18), (0, 1))) & ~tout & ~face & (Y > YP+45); A[om] = (0, 0, 0, 92)
    f = rend([pave(-300, 300, -4, 0, 0, EP, CREME, 'maconne', h=8, l=27, g=groupe(), dt=1)], 700, 200); F = np.array(f[0])[f[2]-EP:f[2], f[1]-290:f[1]+290, :3]
    bas = np.where(T.any(0), H-1-np.argmax(T[::-1], 0), 0); k = np.arange(H)[:, None]-bas[None]-1; A[face] = np.dstack([F[np.clip(k, 0, EP-1), np.mod(X, 580)], np.full((H, W), 255, np.uint8)])[face]; A[face & (k >= EP-4), :3] = (A[face & (k >= EP-4), :3]*.62).astype(np.uint8)
    A[bec_f] = (112, 124, 144, 255); A[bec_f & (np.mod(Y, 7) == 0)] = (76, 88, 108, 255)
    # les dalles et les losanges
    im = np.zeros((H, W, 3), np.uint8); m = PC.monts(im, tout, OX, OY, 'montagnes', (OX+XP-LP, OY+YP, OX+540, OY+110)); m.dalles(); im = m.fin(); A[tout, :3] = im[tout]; A[tout, 3] = 255
    # le bas de l'esplanade, ses deux bras, et l'allée qui passe la porte et finit dans la cour (`esplanade.py`)
    q, Me = ES_.sol(X, Y); A[Me, :3] = q[Me]; A[Me, 3] = 255; a, b = OY+ES_.CY+49, OX+XP-51; suite = slice(a, a+6*89), slice(b, b+102); z = (Y[suite] >= -226) & (Y[suite] < YG-10);      # il s'arrête sous la porte : dans la cour, les dalles du quai (R, 31/12)
    A[suite][z, :3] = q[suite][z]
    # le bord du quai : clair, bleu, une frise de sommets devant et dans les angles coupés
    if palier == 2: A = place_(A, T, P | becs, palier, X, Y)
    if palier == 3:
        E = ecart(T, 40); z = T & ~(P | np.roll(P, 30, 0)); d = [(0, 1, (0, 0, 0)), (1, 9, (188, 200, 214)), (9, 10, (20, 24, 44)), (10, 24, (52, 70, 122)), (24, 25, (20, 24, 44)), (25, 29, (188, 200, 214)), (29, 30, (90, 100, 118))]
        for a, b, c in d: A[z & (E > a) & (E <= b), :3] = c
        j = z & (E > 1) & (E <= 9); h_ = np.abs(X)*.999; A[j & (np.mod(np.where(np.abs(X) > 520, Y, X), 27) == 0), :3] = (112, 124, 144); A[j & (E <= 2), :3] = (226, 234, 242)
        yb = bas[None]-OY; e = yb-Y; v = np.abs(np.mod(X+449, 24)-12)/12.; dev = z & (E > 11) & (E <= 23) & (X >= -449) & (X < 415) & (Y > 60); pic = dev & (e-11 < 12-v*12); A[pic, :3] = (188, 200, 214); A[pic & (np.mod(X+449, 24) > 12), :3] = (128, 140, 160)
        k_ = slice(OY-150, OY); A[k_, OX-142:OX-139, :3] = A[k_, OX-143:OX-142, :3]      # pas de joint de dalle collé au mur de la cathédrale
    # le pont : ses deux trottoirs bleus, puis la rambarde
    c = np.abs(X-XP+.5)
    w = T & (c < LP-30) & (Y >= YG-10) & (Y < YG-3); A[w, :3] = (188, 200, 214); A[w & (np.mod(X, 27) == 0), :3] = (112, 124, 144); w = T & (c < LP-30) & (Y == YG-11); A[w, :3] = (74, 84, 102)      # le seuil, entre les pieds de l'arche : dehors, les dalles la touchent (la carte pose les murs 8 px plus haut que le sol)
    A[becs & ~P, :3] = (150, 162, 178); n = becs & ~P; bord = n & ~(np.roll(tout, 1, 0) & np.roll(tout, -1, 0) & np.roll(tout, 1, 1) & np.roll(tout, -1, 1)); A[n & ~bord & np.roll(bord, 1, 0), :3] = (206, 216, 228); A[bord, :3] = 0
    A[P & (c >= LP-1) & (Y >= -467), :3] = 0
    # sous le bras de l'est, sa face dans l'eau ; ailleurs, l'épaisseur des pierres du bord
    bel = Me & (X > ES_.D_-ES_.BIAIS) & (Y > ES_.BAS); f2 = np.zeros_like(T)
    for k_ in range(1, 20): f2 |= np.roll(bel, k_, 0)
    f2 &= ~Me & (X >= ES_.D_); om = np.roll(bel | f2, (12, 14), (0, 1)) & ~Me & ~f2 & (A[..., 3] == 0) & (Y > -470); A[om] = (0, 0, 0, 92); yk = Y-ES_.FOND; A[f2] = np.dstack([F[np.clip(yk, 0, EP-1), np.mod(X, 580)], np.full((H, W), 255, np.uint8)])[f2]; bas_ = f2 & (yk > 14); A[bas_, :3] = (A[bas_, :3]*.62).astype(np.uint8)
    lip = np.zeros_like(T)
    for k_ in range(1, 6): lip |= np.roll(Me, k_, 0)
    lip &= ~Me & (Y > ES_.BAS-1) & (Y < ES_.BAS+ES_.BIAIS+6) & (A[..., 3] < 255) & (X > ES_.G_) & (X < ES_.D_); A[lip] = (74, 72, 84, 255); A[lip & (np.mod(X+3, 21) < 1)] = (40, 38, 50, 255)
    plein = A[..., 3] == 255; ct = ~plein & (np.roll(plein, 1, 0) | np.roll(plein, 1, 1) | np.roll(plein, -1, 1)) & (Y > -545); A[ct] = (0, 0, 0, 255); ec = ~plein & ~ct & np.roll(ct, 1, 0) & ((Y > -467) | (X < ES_.G_) | (X > ES_.D_)); A[ec & (np.mod(X//9, 5) != 2)] = (120, 196, 214, 255)      # l'eau s'éclaire au ras de la pierre
    if palier == 1: A = place_(A, T, P | becs | bec_f, palier, X, Y)
    I = Image.fromarray(A)      # à droite, c'est déjà l'esplanade
    return I, OX, OY
def joints(I):
    """là où deux bâtiments se touchent : un seul trait noir, et le mur du voisin va jusqu'à lui (R, 31/12 : « mets des briques bleues, évite les doubles traits noirs ») ; chaque joint : le trait gardé, puis les colonnes à remplir et celle qu'on prolonge, de y0 à y1"""
    import numpy as np; from PIL import Image
    a = np.array(I); noir = lambda x: (a[:, OX+x, 3] == 255) & (a[:, OX+x, :3].max(-1) < 8); y = np.arange(H)-OY
    for garde, pris, voisin, y0, y1 in ((-43, (-42, -41), -40, -277, 0), (209, (210, 211), 212, -196, 0), (113, (112,), 111, -277, 0), (-139, (-140,), None, YG+35, 0)):
        for x in sorted(pris, key=lambda v: -abs(v-garde)):
            m = noir(garde) & noir(x) & (y >= y0) & (y < y1)
            for u in range(min(x, garde)+1, max(x, garde)): a[m, OX+u] = a[m, OX+voisin]
            a[m, OX+x] = a[m, OX+voisin] if voisin is not None else 0
    return Image.fromarray(a)
def chemin(I, x0, x1, y0, y1):
    """le chemin de ronde : on y passe à deux, entre deux rangs de créneaux"""
    import numpy as np, place as PC; from PIL import Image
    a = np.array(I); m = np.zeros(a.shape[:2], bool); m[y0:y1, x0:x1] = 1; t = np.zeros((H, W, 3), np.uint8); k = PC.monts(t, m, OX, OY, 'montagnes', (x0, y0-4, x1, y1)); k.dalles(); t = k.fin(); a[m, :3] = t[m]; a[y0:y0+4, x0:x1, :3] = a[y0:y0+4, x0:x1, :3]*.6; return Image.fromarray(a)
def voute(I, l=100):
    import numpy as np; from PIL import Image; a = np.array(I)
    Y, X = np.mgrid[:H, :W]; v = (Y-(OY+YG-64))/64.; o = (np.abs(X-OX-XP) < l/2+1) & (v >= 0) & (v < 1.1) & (a[..., :3].max(-1) < 26) & (np.abs(a[..., :3].astype(int)-(14, 12, 20)).sum(-1) < 12); a[o] = 0; a[o, 3] = (190-120*np.minimum(v[o], 1)).astype(np.uint8); I = Image.fromarray(a)      # sous la voûte, on voit le sol qui continue, dans l'ombre (R, 30/12 : « trop sombre »)
    return I
def corps():
    """la cathédrale, l'armurerie, et entre elles le mur bas et la porte du pont"""
    import numpy as np; from PIL import Image; import place as PC, cathedrale as Q, fort as FO, briques as BR; from cathedrale import rend, pave, groupe, ombre_nue, pose_tampon, ronde_, etages, SOMBRE, CREME, RP, CH
    I = Image.new('RGBA', (W, H))
    def B(L, x, y, peint=()): im, ox, oy = rend(L, 460, 520, peint=list(peint)); I.alpha_composite(ombre_nue(im), (round(OX+x-ox), round(OY+y-oy)))
    B([pave(-134, 128, -PR, 0, 0, 84, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1), pave(-134, 128, -PR, 3, 0, 12, CREME, 'maconne', h=12, l=25, g=groupe(), dt=1), pave(-134, 128, -5, 0, 84, 89, CREME, 'maconne', h=5, l=23, g=groupe(), dt=1)]+RP.crenele(-134, 128, -PR+9, 84, CREME)+pose_tampon(RP.arche(100, 64, 'ombre', 'haute', 'montagnes', ep=10, k=.5), 0, 0, 0, 5), XP, YG)
    I = chemin(I, OX+XP-134, OX+XP+128, OY+YG-PR+9-84, OY+YG-84)
    I = voute(I)
    s_ = FO.style('montagnes'); arc = I.copy()
    for x0, x1 in ((-134, -112), (112, 128)): B([pave(x0, x1, -24, -8, 0, 140, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1), pave(x0, x1, -24, -7, 140, 146, CREME, 'maconne', h=6, l=23, g=groupe(), dt=1)], XP, YG)      # entre chaque tour et son bâtiment, du mur plein (R, 30/12)
    for s in (-1, 1):      # les deux tours de la porte sont celles de la muraille, plus étroites ; chacune touche son bâtiment
        i, x, y = BR.tour(dict(s_, fenetre=0), 58, corps=142); i = FO.img(i); b = FO.etendard('montagnes', 54); i.alpha_composite(b, (x-b.width//2, y-142+15)); I.alpha_composite(i, (OX+XP+s*90-x, OY+YG+6-y)); q = Image.fromarray(Q.arc_cote(-s)); I.alpha_composite(q, (OX+XP+s*61-(q.width if s > 0 else 0), OY+YG-84-5-q.height))
    for u in (-61, 50): z = (OX+XP+u, OY+YG-32, OX+XP+u+11, OY+YG+4); I.paste(arc.crop(z), z[:2])      # les pieds de l'arche passent devant le socle des tours (R, 31/12)
    B(RP.crenele(-58, 58, 0, 84, CREME), XP, YG); B(pose_tampon(CH.sceau(), 0, 66, 0, 3), XP, YG)
    c, x, y = Q.dessine(False, ARM-DC, False); I.alpha_composite(c, (OX+DC-x, OY-y))
    return joints(I), OX, OY
if __name__ == '__main__':
    from PIL import PngImagePlugin as PP
    for k, f in (('sol', sol), ('corps', corps), ('sol-1', functools.partial(sol, 1)), ('sol-2', functools.partial(sol, 2))):
        if sys.argv[1:] and k not in sys.argv[1:]: continue
        im, x, y = f(); b = im.getbbox(); t = PP.PngInfo(); t.add_text('pied', f'{x-b[0]},{y-b[1]}'); im.crop(b).save(FICHIERS['corps'].replace('corps', k), pnginfo=t, optimize=True)
