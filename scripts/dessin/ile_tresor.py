"""L'île du trésor des montagnes (R, 30/12 : « une cathédrale sur la rivière ») : son quai de pierre, son seul pont fait pour s'y battre, la porte entre l'armurerie et la cathédrale.
Repère : x = 0 dans l'axe du château, y = 0 au pied de la cathédrale, en pixels ; son cœur est dans `plan.COEURS`. python3 ile_tresor.py : tout redessiner et ranger (art/kit) ; ensuite `monde.py` relit les deux images."""
import sys; sys.dont_write_bytecode = True
import os, functools; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
QUAI = [(-506, -236), (470, -236), (540, -172), (540, 16), (432, 110), (-468, 110), (-576, 16), (-576, -172)]
XP, LP, YP = -262, 86, -505; PONT = [(XP-LP, YP), (XP+LP, YP), (XP+LP, -226), (XP-LP, -226)]      # le pont : son axe, sa demi-largeur, là où il touche l'esplanade du château
DC, RH, EP, PR = 36, 15, 24, 62; ARM = -472      # la cathédrale est décalée à droite ; la hauteur des rambardes, du quai ; l'armurerie
PILES = [YP+75, YP+181]
FICHIERS = {k: os.path.join(ICI, '..', '..', 'art', 'kit', f'ile-tresor-{k}.png') for k in ('sol', 'corps')}
MEUBLES = [('ile_sol', 0, -881), ('ile_corps', 0, -8), *(('brasier', XP+s*(LP+3), y+16) for s in (-1, 1) for y in PILES), ('marches_ile', DC, 156), *(('brasier', x, y) for x, y in ((DC-68, 26), (DC+68, 26), (-486, 50), (452, 50))), ('ourse', DC-298, 84), ('ourse', DC+298, 84)]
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
    import numpy as np; from PIL import Image, ImageDraw; import place as PC, cathedrale as Q; from cathedrale import rend, pave, groupe, CREME
    from pave import ecart
    Y, X = np.mgrid[:H, :W]; X, Y = X-OX, Y-OY; A = np.zeros((H, W, 4), np.uint8)
    def forme(p): m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([(x+OX, y+OY) for x, y in p], fill=255); return np.array(m) > 0
    T = forme(QUAI); P = (np.abs(X-XP) < LP) & (Y >= YP) & (Y < -226); becs = np.zeros_like(P)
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
    t = np.zeros((140, 172, 3), np.uint8); u = PC.monts(t, np.ones(t.shape[:2], bool), 86, 70, 'montagnes', (0, 0, 172, 140)); u.losanges(70); t = u.fin(); lz = t[70-49:70+49, 36:136]
    for y in range(YP+22, -100, 104):      # le chemin passe sous la porte et finit dans la cour
        a, b = OY+y, OX+XP-50; z = T | P; A[a:a+98, b:b+100, :3][z[a:a+98, b:b+100]] = lz[z[a:a+98, b:b+100]]
    # le bord du quai : clair, bleu, une frise de sommets devant et dans les angles coupés
    E = ecart(T, 40); z = T & ~(P | np.roll(P, 30, 0)); d = [(0, 1, (0, 0, 0)), (1, 9, (188, 200, 214)), (9, 10, (20, 24, 44)), (10, 24, (52, 70, 122)), (24, 25, (20, 24, 44)), (25, 29, (188, 200, 214)), (29, 30, (90, 100, 118))]
    for a, b, c in d: A[z & (E > a) & (E <= b), :3] = c
    j = z & (E > 1) & (E <= 9); h_ = np.abs(X)*.999; A[j & (np.mod(np.where(np.abs(X) > 520, Y, X), 27) == 0), :3] = (112, 124, 144); A[j & (E <= 2), :3] = (226, 234, 242)
    yb = bas[None]-OY; e = yb-Y; v = np.abs(np.mod(X-DC+12, 24)-12)/12.; dev = z & (E > 11) & (E <= 23) & (X > -452) & (X < 416) & (Y > 60); pic = dev & (e-11 < 12-v*12); A[pic, :3] = (188, 200, 214); A[pic & (np.mod(X-DC+12, 24) > 12), :3] = (128, 140, 160)
    # le pont : ses deux trottoirs bleus, puis la rambarde
    c = np.abs(X-XP); A[P & (c >= LP-20) & (c < LP-15), :3] = (52, 70, 122); A[P & (c >= LP-21) & (c < LP-20), :3] = (20, 24, 44)
    q = T & (c < LP-15) & (Y >= -150) & (Y < -62); w = q & ((c >= LP-20) | (Y >= -67)); A[w, :3] = (52, 70, 122); w = T & (c < LP-14) & (Y >= -150) & (Y < -61) & ((c >= LP-15) | (Y == -62) | ((c >= LP-21) & (c < LP-20) & (Y < -67)) | ((Y == -68) & (c < LP-20))); A[w, :3] = (20, 24, 44)
    l_ = P & (Y < YP+8); A[l_ & (Y < YP+4) & (c < LP-15), :3] = (188, 200, 214); A[l_ & (Y == YP+7) & (c < LP-15), :3] = (20, 24, 44)
    A[becs & ~P, :3] = (150, 162, 178); n = becs & ~P; bord = n & ~(np.roll(tout, 1, 0) & np.roll(tout, -1, 0) & np.roll(tout, 1, 1) & np.roll(tout, -1, 1)); A[n & ~bord & np.roll(bord, 1, 0), :3] = (206, 216, 228); A[bord, :3] = 0
    cote_ = (P & (c >= LP-1)); A[cote_, :3] = 0
    plein = A[..., 3] == 255; ct = ~plein & (np.roll(plein, 1, 0) | np.roll(plein, 1, 1) | np.roll(plein, -1, 1)) & (Y > YP); A[ct] = (0, 0, 0, 255); ec = ~plein & ~ct & np.roll(ct, 1, 0); A[ec & (np.mod(X//9, 5) != 2)] = (120, 196, 214, 255)      # l'eau s'éclaire au ras de la pierre
    I = Image.fromarray(A); r = np.array(I)
    for s in (-1, 1):
        a = OX+XP+s*LP-(15 if s > 0 else 0); y0, y1 = OY+YP-6, OY-226-RH; q = r[y0:y1, a:a+15]; q[..., 3] = 255; q[..., :3] = (206, 216, 228); q[:, [0, 14], :3] = 0; w = slice(2, 4) if s > 0 else slice(11, 13); q[:, w, :3] = (150, 162, 180); q[:, 1 if s < 0 else 13, :3] = (232, 238, 246); q[::23, 1:14, :3] = (120, 132, 150)
    I = Image.fromarray(r); D = rend([pave(-7, 7, -9, 0, 0, RH+7, CREME, 'uni', g=groupe(), dt=1), pave(-8, 8, -10, 1, RH+7, RH+11, CREME, 'uni', g=groupe(), dt=1)], 60, 80)
    for y in range(YP+14, -232, 46):
        for s in (-1, 1): I.alpha_composite(D[0], (round(OX+XP+s*(LP-7)-D[1]), round(OY+y-D[2])))
    return I, OX, OY
def corps():
    """la cathédrale, l'armurerie, et entre elles le mur bas et la porte du pont"""
    import numpy as np; from PIL import Image; import place as PC, cathedrale as Q; from cathedrale import rend, pave, groupe, ombre_nue, pose_tampon, ronde_, etages, SOMBRE, CREME, RP, CH
    I = Image.new('RGBA', (W, H))
    def B(L, x, y, peint=()): im, ox, oy = rend(L, 460, 520, peint=list(peint)); I.alpha_composite(ombre_nue(im), (round(OX+x-ox), round(OY+y-oy)))
    B([pave(-134, 128, -PR, 0, 0, 84, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1), pave(-134, 128, -PR, 3, 0, 12, CREME, 'maconne', h=12, l=25, g=groupe(), dt=1)]+[pave(-134, 128, -PR, -PR+7, 84, 97, SOMBRE, 'maconne', h=7, l=19, g=groupe(), dt=1), pave(-134, 128, -PR-1, -PR+8, 97, 101, CREME, 'maconne', h=4, l=23, g=groupe(), dt=1), pave(-134, 128, -5, 0, 84, 89, CREME, 'maconne', h=5, l=23, g=groupe(), dt=1)]+RP.crenele(-134, 128, 0, 84, CREME)+pose_tampon(RP.arche(104, 64, 'ombre', 'haute', 'montagnes', ep=10, k=.5), 0, 0, 0, 5)+pose_tampon(CH.sceau(), 0, 66, 0, 3), XP, -140)
    a = np.array(I); m = np.zeros(a.shape[:2], bool); y0, y1 = OY-140-PR+7-84, OY-140-5-90; m[y0:y1, OX+XP-134:OX+XP+128] = 1; t = np.zeros((H, W, 3), np.uint8); k = PC.monts(t, m, OX, OY, 'montagnes', (OX+XP-134, y0-4, OX+XP+128, y1)); k.dalles(); t = k.fin(); a[m, :3] = t[m]; a[y0:y0+4, OX+XP-134:OX+XP+128, :3] = a[y0:y0+4, OX+XP-134:OX+XP+128, :3]*.6; I = Image.fromarray(a)      # le chemin de ronde : on y passe à deux, entre deux rambardes
    c, x, y = Q.dessine(False, ARM-DC, False); I.alpha_composite(c, (OX+DC-x, OY-y))
    for s, x in ((1, ARM+84), (-1, DC-172)): q = Image.fromarray(Q.arc_cote(s, 50, 16)); I.alpha_composite(q, (OX+x-(0 if s > 0 else 16), OY-140-24-84-50))      # du chemin de ronde, une porte de chaque côté
    for s in (-1, 1): B(ronde_(20, 112, 42), XP+s*76, -134, [etages(20, 112, 0)])
    return I, OX, OY
if __name__ == '__main__':
    from PIL import PngImagePlugin as PP
    for k, f in (('sol', sol), ('corps', corps)):
        if sys.argv[1:] and k not in sys.argv[1:]: continue
        im, x, y = f(); b = im.getbbox(); t = PP.PngInfo(); t.add_text('pied', f'{x-b[0]},{y-b[1]}'); im.crop(b).save(FICHIERS[k], pnginfo=t, optimize=True)
