"""L'île du trésor des montagnes (R, 30/12 : « une cathédrale sur la rivière ») : son quai de pierre, son seul pont fait pour s'y battre, la porte entre l'armurerie et la cathédrale.
Repère : x = 0 dans l'axe du château, y = 0 au pied de la cathédrale, en pixels ; son cœur est dans `plan.COEURS`. python3 ile_tresor.py : tout redessiner et ranger (art/kit) ; ensuite `monde.py` relit les deux images."""
import sys; sys.dont_write_bytecode = True
import os, functools; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
QUAI = [(-506, -236), (470, -236), (540, -172), (540, 16), (432, 110), (-468, 110), (-576, 16), (-576, -172)]
XP, LP, YP = -262, 87, -505; PONT = [(XP-LP, YP), (XP+LP, YP), (XP+LP, -226), (XP-LP, -226)]      # le pont : son axe, sa demi-largeur, là où il touche l'esplanade du château
DC, RH, EP, PR = 36, 15, 24, 54; ARM = -472      # la cathédrale est décalée à droite ; la hauteur des rambardes, du quai ; l'armurerie
PLACE = (-349, -880, 381, -507); YL = -611      # l'esplanade du château, vue d'ici : le pont en fait partie (R, 30/12) ; YL : là où son allée de losanges tourne vers le pont
PILES = [YP+75, YP+181]
FICHIERS = {k: os.path.join(ICI, '..', '..', 'art', 'kit', f'ile-tresor-{k}.png') for k in ('sol', 'corps')}
MEUBLES = [('ile_sol', 0, -881), ('ile_corps', 0, -8), *(('brasier', XP+s*(LP+3), y+16) for s in (-1, 1) for y in PILES[:1]), ('marches_ile', DC, 156), *(('brasier', x, y) for x, y in ((DC-68, 26), (DC+68, 26), (-486, 50), (452, 50))), ('ourse', DC-298, 84), ('ourse', DC+298, 84)]
def relit(k):
    from PIL import Image
    im = Image.open(FICHIERS[k]); im.load(); x, y = map(int, im.text['pied'].split(',')); return im.convert('RGBA'), x, y
def _marches():
    import rempart as RP; im = RP.marches(150, 5, 'montagnes'); im = im[0] if isinstance(im, tuple) else im; from PIL import Image; import numpy as np
    im = im if isinstance(im, Image.Image) else Image.fromarray(np.asarray(im).astype(np.uint8)); return im.convert('RGBA'), im.width//2, im.height
def _barque():
    import barques as BA; q = BA.barque('s', 1); i = q[0].convert('RGBA'); return i, i.width//2, i.height
def _sol(): im, x, y = relit('sol'); return im, x, y-881      # rangé sous tout le reste (-881), dessiné à sa place
PIECES = dict(ile_sol=_sol, ile_corps=functools.partial(relit, 'corps'), marches_ile=_marches, barque=_barque)
# ------------------------------------------------------------------ le dessin
W, H, OX, OY = 1300, 1500, 650, 1150
def sol():
    """le quai et le pont, à plat : les dalles des montagnes, un chemin de losanges qui descend du pont et passe la porte, la frise de sommets, la face dans l'eau"""
    import numpy as np; from PIL import Image, ImageDraw; import place as PC, cathedrale as Q; from cathedrale import rend, pave, groupe, SOMBRE, CREME
    from pave import ecart
    Y, X = np.mgrid[:H, :W]; X, Y = X-OX, Y-OY; A = np.zeros((H, W, 4), np.uint8)
    def forme(p): m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([(x+OX, y+OY) for x, y in p], fill=255); return np.array(m) > 0
    T = forme(QUAI); P = (X >= XP-LP) & (X < XP+LP) & (Y >= YL) & (Y < -226); becs = np.zeros_like(P)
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
    # le pont est un bras de l'esplanade : ses dalles, son allée de losanges qui tourne, sa bordure qui s'ouvre et longe le pont des deux côtés
    G = np.array(PLACE)+(OX, OY, OX, OY); k = PC.monts(np.zeros((H, W, 3), np.uint8), P & ((X < XP+LP-4) | (Y >= PLACE[3])), OX+16, OY-659, 'montagnes', tuple(G)); k.dalles(); o, B_, C_, P_ = k.o, k.B, k.C, k.P; g_ = X-(XP-LP); d_ = XP+LP-1-X; h_ = PLACE[3]-1-Y; dv = np.minimum(g_, np.where(h_ >= 0, np.maximum(d_, h_), d_)); vert = (g_ < d_) | (h_ < 0) | (d_ >= h_); s_ = np.where(vert, Y-(PLACE[1]+PLACE[3])/2, X-16); d2 = s_+13; ang = (g_ > d_) & (h_ >= 0) & (np.minimum(d_, h_) < 36) & (np.maximum(d_, h_) < 36)
    z = k.m & (dv < 15); PC.taille(o, z, 12e5+np.floor((s_+4000)/32)+vert*400+ang*77, C_, 5, 1, 1); z = k.m & (dv >= 15) & (dv < 34); t = np.mod(d2, 26)/13-1; t0 = np.floor(d2/26)*26-13+(PLACE[1]+PLACE[3])/2; pic = z & vert & ((g_ < d_) | (t0 > PLACE[3]-18)) & (dv-16 > np.abs(t)*17); o[z] = B_[3]; o[pic] = np.where((t > 0)[..., None], P_[5], P_[3])[pic]; n = pic & (dv < 23) & (dv-16 > np.abs(t)*17+1); o[n] = np.where((t > 0)[..., None], C_[6], C_[5])[n]
    for a, b in ((15, 16.5), (34, 36)): o[k.m & (dv >= a) & (dv < b)] = B_[1]
    r_ = X-XP      # l'allée tourne : ses deux filets, la brique puis la pierre claire, font le coin avec elle
    for a, b, T_, l in ((51, 60, B_, 15), (60, 69, C_, 30)): z = k.m & (r_ >= a) & ((r_ < b) | (T_ is C_) & (Y < YL+9)) & (Y < PLACE[3]-36); PC.taille(o, z, 9e5+a*1000+np.floor((Y+2000)/l), T_, 4 if T_ is B_ else 5, 1, 1)
    q = k.fin(); A[k.m, :3] = q[k.m]; A[k.m, 3] = 255
    t = np.zeros((140, 174, 3), np.uint8); u = PC.monts(t, np.ones(t.shape[:2], bool), 87, 70, 'montagnes', (0, 0, 174, 140)); u.losanges(70); t = u.fin(); lz = t[70-40:70+49, 36:138]
    for n in range(6): a, b, e = OY+YL+n*89, OX+XP-51, 89; A[a:a+e, b:b+102, :3] = lz[:e]; A[a:a+e, b:b+102, 3] = 255      # l'allée passe le pont, puis la porte, et finit dans la cour
    # le bord du quai : clair, bleu, une frise de sommets devant et dans les angles coupés
    E = ecart(T, 40); z = T & ~(P | np.roll(P, 30, 0)); d = [(0, 1, (0, 0, 0)), (1, 9, (188, 200, 214)), (9, 10, (20, 24, 44)), (10, 24, (52, 70, 122)), (24, 25, (20, 24, 44)), (25, 29, (188, 200, 214)), (29, 30, (90, 100, 118))]
    for a, b, c in d: A[z & (E > a) & (E <= b), :3] = c
    j = z & (E > 1) & (E <= 9); h_ = np.abs(X)*.999; A[j & (np.mod(np.where(np.abs(X) > 520, Y, X), 27) == 0), :3] = (112, 124, 144); A[j & (E <= 2), :3] = (226, 234, 242)
    yb = bas[None]-OY; e = yb-Y; v = np.abs(np.mod(X-DC+12, 24)-12)/12.; dev = z & (E > 11) & (E <= 23) & (X > -452) & (X < 416) & (Y > 60); pic = dev & (e-11 < 12-v*12); A[pic, :3] = (188, 200, 214); A[pic & (np.mod(X-DC+12, 24) > 12), :3] = (128, 140, 160)
    # le pont : ses deux trottoirs bleus, puis la rambarde
    c = np.abs(X-XP+.5)
    q = T & (c < LP-15) & (Y >= -150) & (Y < -72); w = q & ((c >= LP-36) & (c < LP-31) | (c < LP-31) & (Y >= -77) & (Y < -72)); A[w, :3] = (52, 70, 122); w = T & (c < LP-30) & (Y >= -150) & (Y < -71) & ((c >= LP-31) | (Y == -72)); A[w, :3] = (20, 24, 44)
    A[becs & ~P, :3] = (150, 162, 178); n = becs & ~P; bord = n & ~(np.roll(tout, 1, 0) & np.roll(tout, -1, 0) & np.roll(tout, 1, 1) & np.roll(tout, -1, 1)); A[n & ~bord & np.roll(bord, 1, 0), :3] = (206, 216, 228); A[bord, :3] = 0
    A[P & (c >= LP-1) & (Y >= PLACE[3]), :3] = 0
    plein = A[..., 3] == 255; ct = ~plein & (np.roll(plein, 1, 0) | np.roll(plein, 1, 1) | np.roll(plein, -1, 1)) & ((Y > YP) | (X < XP) & (Y > -562)); A[ct] = (0, 0, 0, 255); ec = ~plein & ~ct & np.roll(ct, 1, 0); A[ec & (np.mod(X//9, 5) != 2)] = (120, 196, 214, 255)      # l'eau s'éclaire au ras de la pierre
    A[(X >= XP+LP-4) & (Y < PLACE[3])] = 0; I = Image.fromarray(A); r = np.array(I)      # à droite, c'est déjà l'esplanade
    for s in (-1, 1):
        a = OX+XP+s*LP-(15 if s > 0 else 0); y0, y1 = OY+YP-34, OY-226-RH; q = r[y0:y1, a:a+15]; q[..., 3] = 255; q[..., :3] = (206, 216, 228); q[:, [0, 14], :3] = 0; w = slice(2, 4) if s > 0 else slice(11, 13); q[:, w, :3] = (150, 162, 180); q[:, 1 if s < 0 else 13, :3] = (232, 238, 246); q[::23, 1:14, :3] = (120, 132, 150)
    I = Image.fromarray(r); D = rend([pave(-7, 7, -9, 0, 0, RH+7, CREME, 'uni', g=groupe(), dt=1), pave(-8, 8, -10, 1, RH+7, RH+11, CREME, 'uni', g=groupe(), dt=1)], 60, 80)
    for y in range(YP+20, -232, 46):
        for s in (-1, 1): I.alpha_composite(D[0], (round(OX+XP+s*(LP-7)-D[1]), round(OY+y-D[2])))
    p = rend([pave(-13, 13, -26, 0, 0, 11, CREME, 'maconne', h=11, l=13, g=groupe(), dt=1), pave(-10, 10, -23, -3, 11, 29, SOMBRE, 'maconne', h=9, l=13, g=groupe(), dt=1), pave(-13, 13, -26, 0, 29, 34, CREME, 'uni', g=groupe(), dt=1)], 80, 100); v, u = np.mgrid[-10:11, -10:11]; r = np.hypot(u, v); e = np.zeros((21, 21, 4), np.uint8); e[r < 10.4] = (0, 0, 0, 255); j = np.hypot(u+3, v+4)
    for d_, c_ in ((99, (84, 96, 116)), (11.5, (118, 130, 150)), (8, (156, 168, 184)), (4, (206, 216, 228))): e[(r < 9.4) & (j < d_), :3] = c_
    x, y = OX+XP+LP-3, OY-537; I.alpha_composite(p[0], (round(x-p[1]), round(y-p[2]))); I.alpha_composite(Image.fromarray(e), (x-10, y-34-10-17))      # à droite, une borne à boule, la sœur de celle du pont d'à côté : elles encadrent l'entrée
    return I, OX, OY
def corps():
    """la cathédrale, l'armurerie, et entre elles le mur bas et la porte du pont"""
    import numpy as np; from PIL import Image; import place as PC, cathedrale as Q, fort as FO, briques as BR; from cathedrale import rend, pave, groupe, ombre_nue, pose_tampon, ronde_, etages, SOMBRE, CREME, RP, CH
    I = Image.new('RGBA', (W, H))
    def B(L, x, y, peint=()): im, ox, oy = rend(L, 460, 520, peint=list(peint)); I.alpha_composite(ombre_nue(im), (round(OX+x-ox), round(OY+y-oy)))
    B([pave(-134, 128, -PR, 0, 0, 84, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1), pave(-134, 128, -PR, 3, 0, 12, CREME, 'maconne', h=12, l=25, g=groupe(), dt=1), pave(-134, 128, -5, 0, 84, 89, CREME, 'maconne', h=5, l=23, g=groupe(), dt=1)]+RP.crenele(-134, 128, -PR+9, 84, CREME)+pose_tampon(RP.arche(100, 64, 'ombre', 'haute', 'montagnes', ep=10, k=.5), 0, 0, 0, 5), XP, -140)
    a = np.array(I); m = np.zeros(a.shape[:2], bool); y0, y1 = OY-140-PR+9-84, OY-140-84; m[y0:y1, OX+XP-134:OX+XP+128] = 1; t = np.zeros((H, W, 3), np.uint8); k = PC.monts(t, m, OX, OY, 'montagnes', (OX+XP-134, y0-4, OX+XP+128, y1)); k.dalles(); t = k.fin(); a[m, :3] = t[m]; a[y0:y0+4, OX+XP-134:OX+XP+128, :3] = a[y0:y0+4, OX+XP-134:OX+XP+128, :3]*.6      # le chemin de ronde : on y passe à deux, entre deux rangs de créneaux
    Y, X = np.mgrid[:H, :W]; v = (Y-(OY-204))/64.; o = (np.abs(X-OX-XP) < 51) & (v >= 0) & (v < 1.1) & (a[..., :3].max(-1) < 26) & (np.abs(a[..., :3].astype(int)-(14, 12, 20)).sum(-1) < 12); a[o] = 0; a[o, 3] = (190-120*np.minimum(v[o], 1)).astype(np.uint8); I = Image.fromarray(a)      # sous la voûte, on voit le sol qui continue, dans l'ombre (R, 30/12 : « trop sombre »)
    s_ = FO.style('montagnes')
    for s in (-1, 1):      # les deux tours de la porte sont celles de la muraille, plus étroites ; chacune touche son bâtiment
        i, x, y = BR.tour(dict(s_, fenetre=0), 58, corps=142); i = FO.img(i); b = FO.etendard('montagnes', 54); i.alpha_composite(b, (x-b.width//2, y-142+15)); I.alpha_composite(i, (OX+XP+s*90-x, OY-134-y)); q = Image.fromarray(Q.arc_cote(-s)); I.alpha_composite(q, (OX+XP+s*61-(q.width if s > 0 else 0), OY-140-84-5-q.height))
    B(RP.crenele(-58, 58, 0, 84, CREME), XP, -140); B(pose_tampon(CH.sceau(), 0, 66, 0, 3), XP, -140)
    c, x, y = Q.dessine(False, ARM-DC, False); I.alpha_composite(c, (OX+DC-x, OY-y))
    return I, OX, OY
if __name__ == '__main__':
    from PIL import PngImagePlugin as PP
    for k, f in (('sol', sol), ('corps', corps)):
        if sys.argv[1:] and k not in sys.argv[1:]: continue
        im, x, y = f(); b = im.getbbox(); t = PP.PngInfo(); t.add_text('pied', f'{x-b[0]},{y-b[1]}'); im.crop(b).save(FICHIERS[k], pnginfo=t, optimize=True)
