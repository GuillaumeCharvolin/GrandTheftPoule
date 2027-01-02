"""Le camp de la forêt, deuxième passe (2/1/2027) : posé sur le vrai bout d'île (`monde.py`), ses sentiers, ses arbres, sa marche de terre. Rien n'est encore sur la carte.
Les pièces : le tronc du chef (fermé, une porte), les cabanes bâties autour de leur arbre, les toiles de lin, le lin (champ, gerbes, séchoirs, charrette).
Repris : `arbres` (8A à 8F), rondins, toit de planches, galerie, pont et échelle de `camp_foret`, portail de bois, cheminée, bottes de lin et touffes, étendoir, vasque, souches, coffre et tonneaux.
python3 camp_foret2.py pieces|camp <png>"""
import camp_foret as F, cueillette as CU, salle as SL, maisons_du_roi as MR, chateau as CH
from camp_foret import *
LIN_ = A.gam('4e3e2c 7c6648 a68c66 c8b088 e4d2ac'); CUIR_ = A.gam('2e1c14 4e3020 6e4830 8e6444 ac8460'); NUIT_ = A.gam('120c0c 1e1512 2e2018 4a3424')
OMBRE_ = A.gam('1e1712 33281e 4a3b2b 62503a 7a664a'); PAILLE_ = A.gam('2c1e14 4a3420 6a4c2c 8c6a3c b08c50')      # l'envers de la toile, à l'ombre ; la terre battue et la paille
def dedans_(a, o, cx, sol_, haut, larg=7):
    """l'intérieur d'une toile (faute 8) : l'envers des lés et leurs coutures, plus sombre en haut et à gauche, puis le sol et sa paille"""
    Y, X = grille(a); b = (X-cx)/larg*(1-.25*(sol_-Y)/max(1, sol_-haut)); v = b-np.floor(b); k = np.where(X > cx, 2, 1)+(Y > haut+(sol_-haut)*.55)-(v < .16)-(Y < haut+(sol_-haut)*.25); g = np.sin(X*1.7+Y*2.9)+np.sin(X*.6-Y*1.3)
    mets(a, o & (Y < sol_), OMBRE_, np.clip(k, 0, 3), False); mets(a, o & (Y >= sol_), PAILLE_, np.where(Y == np.floor(sol_), 0, np.where(g > 1.1, 4, np.where(g > .1, 3, np.where(g < -1.2, 1, 2)))), False)
U8 = lambda a: Image.fromarray(np.asarray(a).astype(np.uint8)).copy()
def net(q): a = np.array(q[0]); a[a[..., 3] < 255] = 0; return (U8(a),)+tuple(q[1:])      # sans son ombre au sol
def assombrir(im, m, k): a = np.array(im); a[m, :3] = (a[m, :3]*k).astype(np.uint8); im.paste(U8(a))
def perche(im, x0, y0, x1, y1, e=2, T=BOIS):
    """une perche droite, à plat : un contour, le jour à droite"""
    a = np.array(im).astype(int); Y, X = grille(a); dx, dy = x1-x0, y1-y0; L = (dx*dx+dy*dy)**.5; u = ((X-x0)*dx+(Y-y0)*dy)/L; v = ((X-x0)*dy-(Y-y0)*dx)/L; v = v if dy > 0 or dy == 0 and dx < 0 else -v
    d = np.abs(v); m = (d <= e+.3) & (u >= 0) & (u <= L); c = (d <= e+1.4) & (u >= -1) & (u <= L+1) & ~m; a[c] = N; mets(a, m, T, np.where(v > e*.35, 4, np.where(v < -e*.5, 1, 3-(np.floor(u/9) % 3 == 0))), False); im.paste(U8(a))
PROF = 24      # la profondeur d'un plancher : on y marche devant la porte
def palier(x0, x1, trous=(), e=PROF):
    """un plancher et son garde-corps (les pièces de `taverne_chene.galerie_bois`), ouvert là où arrive une échelle ; les bouts restent ouverts pour les ponts"""
    k = 8; L = [pave(x0, x1, 5, e, k-4, k, CHENE, 'bois', axe='y', lame=6, g=groupe(), dt=0), pave(x0, x1, e, e+1.8, k-7, k+.6, FONCE, 'bois', g=groupe(), dt=1)]; B = [x0]+[v for a, b in sorted(trous) for v in (a, b)]+[x1]      # k : tout est levé, sinon le rendu coupe ce qui passe sous le sol
    for a, b in zip(B[::2], B[1::2]):
        if b-a < 4: continue
        n = max(1, round((b-a)/22)); d = (b-a)/n
        for i in range(n): u = a+i*d; L += [poutre_xz(u+2, k+3, u+d-2, k+13, 2.2, e-2, e-.6, CHENE), poutre_xz(u+2, k+13, u+d-2, k+3, 2.2, e-2, e-.6, CHENE)]
        L += [pave(a+i*d-1.6, a+i*d+1.6, e-2.6, e+.8, k, k+17, FONCE, 'bois', axe='z', g=groupe(), dt=1) for i in range(n+1)]+[pave(a, b, e-2.6, e+1, k+13, k+16, CHENE, 'bois', g=groupe(), dt=1)]
    i, ox, oy = VI.rends(L, round(max(-x0, x1)*2)+80, 130, bas=50); return i, ox, oy-k
def poteaux(im, x, y, h=17):
    """les deux poteaux où s'attachent les cordes d'un pont : celui du fond, celui de devant"""
    for dy in (1, h): perche(im, x, y+dy-27, x, y+dy, 2.2); [GU.pt(im, x+i, y+dy-21+j, CORDE[(4, 2, 3)[j] if i < 2 else 1]) for i in range(-2, 3) for j in range(3)]
# ─── la cabane bâtie autour de son arbre ───
@functools.lru_cache(None)
def murs(l, porte, fen, h=36, D=34):
    w = l//2; L = [pave(-w, w, -D, -3, 0, h, FONCE, g=groupe())]+[rondin(-w-3, w+3, -3, 3.4+6.6*k, 3.7, CHENE, 'bois', g=groupe(), graine=k*3+l, lame=9, dt=-1) for k in range(5)]+[buche(a, 3.4+6.6*k, 3.3, -6, 1.4, CHENE, g=groupe()) for k in range(5) for a in (-w+3, w-3)]
    L += FA.usage('recolte')(FA.toit)(-w, w, D, h, 'plaines', p=1., dx=7, stade=1); haut = lambda P: [dict(k, y0=k['y0']+1.4, y1=k['y1']+1.4) for k in P]
    return VI.rends(L+haut(FA.porte(porte, h=29, w=17))+haut(FA.fenetre(fen, 11, h=15, volets=False)), 2*w+90, 190, bas=40)
@functools.lru_cache(None)
@cadre(460, 520, 230, 490)
def perchee(z=128, l=104, g=1, m=1):
    """le tronc traverse la cabane : elle est bâtie autour, prise entre deux grosses branches qui passent devant son plancher"""
    c = A.courbe; f = lambda L: [(m*q[0],)+tuple(q[1:]) for q in L]; im = A.neuve(70, 15); w = l/2; cx, sol = A.CX, A.SOL
    F0 = [(-w*.9, z+100, 36, 18), (w*.9, z+102, 36, 18), (-w*.3, z+116, 40, 19), (w*.35, z+118, 40, 19)]; A.garnit(im, A.feuillage(im, au(F0), [A.NUIT[0]]*3+[A.NUIT[1]], 'ronde', 3+g), A.NUIT)
    souder(im, cx, sol-z, net(murs(l, 31*m, -33*m)))
    bois_ = A.neuve(1, 1); bois_.paste((0, 0, 0, 0), (0, 0, 460, 520))
    c_ = lambda *q: c(*q, n=14)
    T = [f(c_((0, 0, 30), (-3, 22, 24), (2, 60, 20.5), (-3, z-8, 18), (-2, z+40, 15), (3, z+76, 12), (-1, z+124, 6))),
         f(c_((-6, z-82, 13), (-36, z-58, 11.5), (-w-4, z-26, 9.5), (-w-13, z+30, 7.5), (-w-3, z+84, 5), (-w+14, z+112, 3))), f(c_((8, z-76, 13), (40, z-54, 11.5), (w+5, z-22, 9.5), (w+13, z+36, 7.5), (w+2, z+90, 5), (w-16, z+116, 3))),
         f(c_((0, z+62, 9), (-22, z+88, 6), (-32, z+118, 3))), f(c_((2, z+70, 9), (26, z+94, 6), (34, z+122, 3)))]
    R_ = [A.racine(-74, 25, 15), A.racine(72, 30, 15, -4), A.racine(-46, 12, 10, -7), c((4, 22, 10), (10, 5, 7.5), (18, -13, 2.4))]
    t = A.bois(bois_, [au(q) for q in T[1:]+R_+T[:1]], T_, 110, 5+g); b = np.array(bois_); Y, X = grille(b); fy = sol-z; x0, x1 = (-w-16, w+36) if m > 0 else (-w-36, w+16); ech = 31*m
    o = (b[..., 3] > 0) & (X > cx+x0) & (X < cx+x1) & (Y > fy+PROF) & (Y < fy+PROF+24+3*np.sin(X*.5)); b[o, :3] = (b[o, :3]*.55).astype(np.uint8)      # l'ombre du plancher sur le tronc et les branches
    a = np.array(im); px = (b[..., 3] > 0) & (np.abs(X-cx) < 30) & (Y < fy); n = np.roll(px, 7, 1) & ~px & (a[..., 3] > 0) & (Y > fy-62); a[n, :3] = (a[n, :3]*.62).astype(np.uint8); im.paste(U8(a)); im.alpha_composite(U8(b))
    gal = Image.new('RGBA', im.size); souder(gal, cx, fy, net(palier(x0, x1, [(ech-11, ech+11)]))); G = np.array(gal); pied = (b[..., 3] > 0) & (Y < fy+10-np.minimum(4, ((X-cx)/17.)**2)*(np.abs(X-cx) < 34)); au_sol = np.roll(b[..., 3] > 0, 5, 1) & ~(b[..., 3] > 0) & (Y >= fy) & (Y < fy+10) & (G[..., 3] > 0); G[au_sol, :3] = (G[au_sol, :3]*.6).astype(np.uint8); G[pied] = 0; im.alpha_composite(U8(G))      # le tronc et les branches traversent le plancher ; le garde-corps passe devant
    a = np.array(im).astype(int)
    for s in (-1, 1): DH.ligature(a, cx+s*(round(w)+6), fy-5, 9, 4)
    DH.ligature(a, cx-2*m, fy-35, 17, 4); im = U8(a); echelle(im, cx+ech, sol+4, z-PROF+17)
    fe = A.neuve(1, 1); fe.paste((0, 0, 0, 0), (0, 0, 460, 520))
    H = [(-w-12, z+96, 36, 18), (w+12, z+98, 36, 18), (-w+22, z+118, 42, 20), (w-20, z+120, 42, 20), (0, z+134, 48, 22), (-w-28, z+76, 26, 13), (w+28, z+78, 26, 13), (-30, z+152, 38, 18), (30, z+156, 38, 18), (-w+2, z+82, 26, 11), (w-2, z+84, 24, 11), (2, z+172, 34, 15)]
    A.feuillage(fe, au([(m*q[0],)+q[1:] for q in H]), A.NUIT, 'ronde', 9+g, (3, 2), 1., 3, t if 0 else None); e = np.array(fe)[..., 3] > 0; i = np.array(im)[..., 3] > 0; assombrir(im, np.roll(e, 9, 0) & ~e & i, .6); im.alpha_composite(fe)
    return im, cx, sol
# ─── le tronc du chef ───
@functools.lru_cache(None)
@cadre(900, 560, 450, 500)
def chef():
    """un gros tronc tombé dont on a fait une maison : fermé, une porte d'arche sous son auvent, des fenêtres rondes, une cheminée, le bout cassé rebouché de planches ; deux paliers où arrivent les ponts"""
    c = A.courbe; im = A.neuve(1, 1); im.paste((0, 0, 0, 0), (0, 0, 900, 560)); cx, sol = 450, 500
    haut_ = [[(176, 96, 15), (186, 146, 12), (170, 200, 8), (182, 250, 4)], [(180, 150, 8), (214, 186, 6), (222, 226, 3)], [(-146, 96, 14), (-156, 146, 11), (-138, 196, 7), (-148, 240, 3)]]
    G = c((-206, 70, 72), (-176, 66, 69), (-130, 63, 65), (-60, 62, 62), (50, 63, 63), (150, 60, 60), (220, 60, 59))
    R_ = [c((-120, 81, 34), (-180, 96, 34), (-209, 138, 21), (-203, 186, 13), (-225, 232, 7), (-220, 262, 1.5), n=16),
          c((-120, 79, 36), (-187, 92, 36), (-241, 138, 21), (-257, 184, 13), (-288, 214, 7), (-284, 244, 1.5), n=16),
          c((-120, 75, 38), (-193, 84, 38), (-261, 104, 22), (-302, 142, 14), (-337, 148, 7), (-356, 172, 1.5), n=16),
          c((-120, 67, 38), (-193, 68, 38), (-265, 66, 22), (-308, 78, 13), (-340, 79, 7), (-366, 92, 1.5), n=16),
          c((-120, 60, 38), (-190, 52, 36), (-250, 34, 21), (-292, 23, 13), (-322, 16, 7), (-348, 13, 1.5), n=16),
          c((-120, 48, 32), (-180, 34, 32), (-226, 14, 18), (-262, 2, 10), (-290, -4, 2), n=16),
          c((-209, 196, 8), (-184, 222, 5), (-180, 246, 1.4), n=16)]      # les racines partent du cœur de la souche et s'ouvrent vers l'arrière ; celles du bas touchent terre
    t = A.bois(im, [au(c(*q, n=14)) for q in haut_]+[au(G)]+[au(q) for q in R_], T_, 0, 5); px = im.load(); P, J = SO.cel(5, 46, .17, True)
    for (x, y), (d, e) in t.items():      # la même écorce partout où le bois est gros : des plaques, un ton chacune, un joint sombre
        if not (0 <= x < 900 and 0 <= y < 560) or abs(d) > .95 or x < 450-236+56*P[y % 256, x % 256] or sol-y > 130 or px[x, y] == N: continue
        q = min(1, max(0, (x-450+222)/62)) if x < 460 and sol-y < 129 else 0; d = d*(1-q)+min(.95, (sol-y-63)/66)*q      # la rondeur des racines se fond dans celle du tronc
        v, j = P[y % 256, x % 256], J[y % 256, x % 256]; k = 0 if d < -.62 else 1 if d < -.05 else 2 if d < .66 else 3; k = min(3, max(0, k+(v > .5)-(v < -.55))); px[x, y] = T_[max(0, k-1)] if j < 1.5 else T_[k]
    a = np.array(im).astype(int); Y, X = grille(a); ex, ey = cx+220, sol-60      # le bout scié net, ses cernes : fermé
    d = np.hypot((X-ex)/24, (Y-ey)/58); CL = A.gam('4a3020 7a5636 a87c4e c89c66 e0bc84'); m = d <= 1; a[m] = N; i = d <= .94; an = np.arctan2((Y-ey)/58, (X-ex)/24); mets(a, i, CL, np.where(d > .84, 0, np.where((d*9+.25*np.sin(an*3)) % 1.5 < .32, 1, np.where((X-ex)*.03-(Y-ey)*.012 > .1, 3, 2))), False); mets(a, i & (np.abs(an-.9) < .05/np.maximum(d, .15)) & (d > .12) & (d < .8), CL, 0, False)
    im = U8(a); o = lambda q, x, z: souder(im, cx+x, sol-z, q)
    # la façade : un mur de rondins posé dans l'écorce, sa porte, son auvent
    w = 46; h = 70; L = [pave(-w, w, -8, -3, 0, h, FONCE, g=groupe())]+[rondin(-w-2, w+2, -3, 3.4+6.6*k, 3.7, CHENE, 'bois', g=groupe(), graine=k*5+2, lame=9, dt=-1) for k in range(10)]+[buche(u, 3.4+6.6*k, 3.3, -6, 1.4, CHENE, g=groupe()) for k in range(10) for u in (-w+2, w-2)]; o(VI.rends(L, 200, 190, bas=40), -10, 2)
    p = U8(MR.bois_portail(MR.grand_portail(42, 52, 7, 1))); im.alpha_composite(p, (cx-10-p.width//2, sol-4-p.height))
    L = FA.usage('recolte')(FA.toit)(-w-5, w+5, 20, 0, 'plaines', p=.55, dx=6, stade=1); q = VI.rends(L, 200, 120, bas=40); o(q, -10, 66)
    L = [pave(-26, 26, -2, 8, 0, 3, FA.PIERRE if hasattr(FA, 'PIERRE') else CHENE, 'pierre', g=groupe())]; o(VI.rends(L, 120, 80, bas=30), -10, 2)
    for s in (-1, 1): perche(im, cx-10+s*(w+3), sol-66, cx-10+s*(w+3), sol, 2.6)
    for x in (-74, 60, 92): o(VI.rends(FA.fenetre(0, 30, h=20, stade=1, forme='ronde', volets=False), 90, 90), x, 8)
    o(VI.rends(FA.cheminee(0, 0, 0, 40, 'plaines'), 80, 110, bas=30), 76, 112)
    a = np.array(im); h_ = (a[..., 0] == 0x20) & (a[..., 1] == 0x24) & (a[..., 2] == 0x2e) & (np.abs(np.arange(900)[None]-cx-76) < 12); y_, x_ = np.where(h_); Q = A.gam('1c1210 3a2018 5a3022 74402c')      # le dedans du conduit : ses briques, le noir de suie au fond
    for y, x in zip(y_, x_): d = y-y_.min(); a[y, x] = Q[0] if d > 3 else Q[1] if d == 2 or (x+d//3*3) % 5 == 0 else Q[3 if x-x_.min() > 6 else 2]
    im = U8(a)
    for x, k in ((-130, 1), (140, -1)): o(palier(-32, 32, [(10, 32) if k > 0 else (-32, -10)]), x, 120); echelle(im, cx+x+k*21, sol+2, 120-PROF+17)
    for x in (-41, 41): lampion(im, cx-10+x, sol-60, sol-44)
    im.alpha_composite(MQ.sur('foret')[0], (cx-20, sol-92))
    A.feuillage(im, au([(-64, 124, 24, 6), (-40, 121, 15, 5), (24, 124, 20, 6), (196, 118, 18, 5), (-172, 133, 18, 5)]), A.PIN, 'petite', 5); A.feuillage(im, au([(170, 256, 38, 18), (202, 238, 34, 16), (140, 236, 34, 16), (230, 216, 26, 12), (172, 222, 32, 14), (-142, 248, 36, 17), (-172, 228, 32, 15), (-114, 226, 32, 15), (-142, 216, 28, 12)]), A.NUIT, 'ronde', 7, (3, 2), 1., 3, t); return im, cx, sol
# ─── les toiles de lin ───
def fini_(a, cx, y0, l): a = np.array(base_ferme(a)).astype(int); DH.sol(a, rect(a, cx-l-8, y0-7, cx+l, y0+3)); return DH.fini(a, cx, y0)
def cousue(a, m, u, v, x, y, l, h, T=CUIR_):
    """une pièce de cuir cousue sur la toile, ses points clairs"""
    q = m & (np.abs(u-x) <= l) & (np.abs(v-y) <= h); b = q & autour(~q); mets(a, q, T, 2, False); Y, X = grille(a); a[b, :3] = np.where((((X+Y) % 4) < 2)[..., None], rgb(LIN_)[4], rgb(T)[1])[b]
@functools.lru_cache(None)
def tente2(l=58, h=72, p=46, g=1, dedans='rouge', marque=False):
    """la tente à faîte : de grands lés de lin cousus, qui pendent ; l'entrée grande ouverte, ses pans noués, une paillasse et une lampe dedans"""
    a = np.zeros((200, 230, 4), int); Y, X = grille(a); cx, y0 = 115, 176; top = y0-h; s = np.sign(X-cx+.5); f = np.abs(X-cx+.5)/l; im = U8(a)
    for k in (-1, 1): perche(im, cx+k*9, top-p-15, cx-k*5, top-p+8, 1.8)
    a = np.array(im).astype(int); fc = np.clip(f, 0, 1); bas = top+h*(fc+.10*np.sin(fc*np.pi)); dz = p*(1-.10*fc); creux = 3.5*np.sin(np.clip((bas-Y)/p, 0, 1)*np.pi)*(1-fc)      # la toile se creuse entre le mur et le faîte, et entre les deux perches
    t = (bas-Y)/(dz-creux); toit = (f <= 1.) & (t > 0) & (t <= 1); a[autour(toit) & ~toit] = N; n = 3; b = t*n+.10*np.sin(f*7+g); v = b-np.floor(b); k = np.where(s > 0, 3, 2)
    k = k-(v < .10)+((v > .10) & (v < .30) & (s > 0) | (v > .78) & (s < 0)); pli = np.sin(t*13+f*2.5+g)*fc**1.5; k = k-(pli > .62)+((pli < -.7) & (s > 0)); k = np.where(f > .95, 1, k); k = np.where(np.abs(X-cx) < 2, 4, k); mets(a, toit, LIN_, np.clip(k, 0, 4), False)
    cousue(a, toit, f*s, t, -.55 if g % 2 else .5, .55, .13, .16)
    if g % 3 == 0: cousue(a, toit, f*s, t, .3, .3, .09, .11)
    dev = (f <= 1) & (Y >= bas) & (Y <= y0+1.5*np.sin(X*.6)); a[autour(dev) & ~dev & ~toit] = N; w = np.sin((X-cx)*(.34+.05*(g % 2))+(Y-top)*.05*s); mets(a, dev, LIN_, np.where(s > 0, 2, 1)+(w > .55)-(w < -.75), False); mets(a, dev & (Y-bas < 3), LIN_, np.where(s > 0, 4, 3), False); mets(a, dev & (Y-bas >= 3) & (Y-bas < 4.4), LIN_, 0, False)
    d = Y-top-10; o = (np.abs(X-cx) < d*.52-3*np.sin(np.clip(d/(h-10), 0, 1)*np.pi)) & (d > 0) & (Y <= y0); dedans_(a, o, cx, y0-13, top+10); e = autour(o) & dev & ~o; a[e] = N
    libre = o.copy()
    for k in (-1, 1):      # les pans : plus larges en haut et en bas, serrés au milieu par un lien
        z = np.clip(d/(h-10), 0, 1); larg = np.where(z < .62, 4+9*np.sin(z/.62*np.pi)*.8, 3+13*(z-.62)); x = (X-cx)*k-(d*.52-3*np.sin(z*np.pi)); q = (x > -larg*.55) & (x < 3) & (d > 8) & (Y <= y0); libre &= ~(q | autour(q)); a[autour(q) & o & ~q] = N; mets(a, q, LIN_, np.where(np.sin(x*1.5+z*3) > .1, 4 if k > 0 else 3, 2 if k > 0 else 1), False); y = round(top+10+(h-10)*.62); mets(a, q & (np.abs(Y-y) <= 1), CORDE, 3, False)
    im = U8(a); q, ox, oy = DH.couchette(dedans); c_ = Image.new('RGBA', im.size); c_.alpha_composite(q, (cx-ox, y0-4-oy)); c_ = np.array(c_); c_[:y0-34] = 0; c_[~libre] = 0; im.alpha_composite(U8(c_))
    perche(im, cx-10, top-14, cx+1, top+5, 1.8); perche(im, cx+10, top-14, cx-1, top+5, 1.8); a = np.array(im).astype(int); DH.ligature(a, cx, top+1, 4, 3); return corde_(a, cx, y0, l, top+h*.58, marque, h, p)
def corde_(a, cx, y0, l, z0, marque, h=60, p=40):
    for s in (-1, 1):
        x1 = cx+s*(l+19); x0 = cx+s*l*.66
        for i in range(70):
            u, v = round(x0+(x1-x0)*i/69), round(z0+(y0-4-z0)*i/69)
            if a[v, u, 3] == 0: a[v, u] = (*CORDE[3][:3], 255); a[v+1, u] = N
        Y, X = grille(a); a[rect(a, x1-2, y0-7, x1+2, y0+2)] = N; mets(a, rect(a, x1-1, y0-6, x1+1, y0+1), BOIS, np.where(X > x1, 4, 2))
    if marque: a = np.array(MQ.marque(a.astype(np.uint8), round(cx+l*.5), round(y0-h*.62-p*.2), 'foret')).astype(int)
    return fini_(a, cx, y0, l)
@functools.lru_cache(None)
def cone(l=46, h=104, g=1, marque=False):
    """la tente ronde : des lés de lin en éventail autour d'un faisceau de perches"""
    a = np.zeros((190, 200, 4), int); cx, y0 = 100, 166; im = U8(a)
    for k in (-14, -5, 6, 15): perche(im, cx+k, y0-h-20+abs(k)//3, cx-k*.25, y0-h+10, 1.6)
    a = np.array(im).astype(int); Y, X = grille(a); bas = y0-7+9*np.sqrt(np.clip(1-((X-cx)/l)**2, 0, 1)); z = (Y-(y0-h))/h; demi = 5+(l-5)*(z*.9+.1*z**2); u = (X-cx+.5)/np.maximum(demi, 1); m = (np.abs(u) <= 1) & (z >= 0) & (Y <= bas); a[autour(m) & ~m] = N
    an = np.arcsin(np.clip(u, -1, 1))/np.pi+.5; b = an*8; v = b-np.floor(b); k = np.where(u < -.62, 1, np.where(u < .0, 2, np.where(u < .8, 3, 2))); k = k-(v < .09*1.6)+((v > .2) & (v < .5) & (u > -.3)); r_ = np.sin(z*26+an*9+g)*np.abs(np.sin(b*np.pi)); k = k-((r_ > .8) & (z > .3)); k = np.where(bas-Y < 4, k-1, k); mets(a, m, LIN_, np.clip(k, 0, 4), False); mets(a, m & (z < .07), CUIR_, np.where(X > cx, 3, 2), False)
    cousue(a, m, u, z, -.5, .62, .2, .08)
    d = Y-(y0-h*.62); hh = h*.62+2; o = (np.abs(X-cx-2) < 2+d*.27) & (d > 0) & (Y <= bas); dedans_(a, o, cx+2, y0-12, y0-h*.62, 6); a[autour(o) & m & ~o] = N; lit = Image.new('RGBA', (a.shape[1], a.shape[0])); i_, ox, oy = DH.couchette('rouge'); lit.alpha_composite(i_, (cx+2-ox, y0-5-oy)); lit = np.array(lit).astype(int); lm = o & (lit[..., 3] == 255) & (Y > y0-27); a[lm] = lit[lm]
    for k, e in ((-1, 9), (1, 15)):      # deux pans roulés sur les côtés
        x = (X-cx-2)*k-(2+d*.27); q = (x > -2) & (x < 2+e*np.clip(d/hh, 0, 1)) & (d > -3) & (Y <= bas); a[autour(q) & m & ~q] = N; mets(a, q, LIN_, np.where(x > 1+e*.45*np.clip(d/hh, 0, 1), 4 if k > 0 else 2, 3 if k > 0 else 1), False)
    for i in range(5): y = round(y0-h*.66-i*6); mets(a, rect(a, cx-1, y, cx+5, y+1), BOIS, 4, False)      # les épingles de bois
    DH.ligature(a, cx, y0-h+2, 7, 3)
    if marque: a = np.array(MQ.marque(a.astype(np.uint8), cx+20, y0-36, 'foret')).astype(int)
    return fini_(a, cx, y0, l)
# ─── le lin ───
def sec(S, k):
    """un bouquet pendu la tête en bas ; k : vert, blond ou doré, selon depuis combien de temps il sèche"""
    o = {}; V = CU.PLANTES['lin']['feuille']; B = A.gam('6a5426 94793a bc9f54 dcc47c f2e2ac')
    for (i, j), c in S.items():
        if k and tuple(c)[:3] in {tuple(q)[:3] for q in V}: c = B[[tuple(q)[:3] for q in V].index(tuple(c)[:3])]
        elif k > 1: c = B[3]
        o[i, -j-(5 if j < -14 else 0)] = c
    return dict(sorted(o.items(), key=lambda q: q[0][1] > 14))
@functools.lru_cache(None)
def sechoir(l=92, secs=(0, 1, 1, 2, 2)):
    """le séchoir à lin : des bouquets serrés sous la barre, du plus vert au plus doré"""
    a, cx, y0, z = DE.etendoir(l, 48); n = len(secs)
    for k, e in enumerate(secs):
        u = round((k-(n-1)/2)*(l-16)/n); v = (0, 2, 1, 3, 0, 2, 1)[k]; a[z:z+5+v, cx+u-1:cx+u+2] = N; a[z:z+5+v, cx+u, :3] = rgb(CORDE)[3]; DE.bois_(a, sec(CU.bouquet((4, -5, 6, -3, 2, 5, -4)[k], k, 'lin'), e), cx+u, z+10+v); mets(a, rect(a, cx+u-2, z+9+v, cx+u+2, z+10+v), CORDE, np.where(grille(a)[0] == z+9+v, 4, 2))
    DH.sol(a, rect(a, cx-l//2-7, y0-3, cx+l//2-4, y0+3)); return DH.fini(a, cx, y0)
@functools.lru_cache(None)
def CU_lin(g): im = Image.new('RGBA', (60, 60)); CU.dessine(im, 30, 50, CU.touffe('fleur', 0, g, 'lin')); return im, 30, 50
@functools.lru_cache(None)
def gerbier(rangs):
    """des bottes de lin empilées"""
    im = Image.new('RGBA', (150, 120)); SL.tas(im, 75, 100, [SL.botte(g, 'lin') for g in range(4)], rangs); a = np.array(im).astype(int); n = rangs[0]*8; DH.sol(a, rect(a, 75-n-9, 88, 75+n-4, 103)); return DH.fini(a, 75, 100)
@functools.lru_cache(None)
def charrette_lin():
    """la charrette des carriers, chargée de lin : les bottes sont derrière la ridelle"""
    import chantier_carriere as CC; i, ox, oy = CC.charrette(2); q = np.array(i).astype(int); q[q[..., 3] < 255] = 0; a = np.zeros((q.shape[0]+40, q.shape[1], 4), int); a[40:] = q; oy += 40; DH.sol(a, DH.ell(a, ox-4, oy-1, 33, 6) if hasattr(DH, 'ell') else rect(a, ox-34, oy-5, ox+26, oy+4))
    c = Image.new('RGBA', (a.shape[1], a.shape[0])); SL.tas(c, ox-1, oy-25, [SL.botte(g, 'lin') for g in range(4)], (3, 2)); c = np.array(c).astype(int); Y = grille(a)[0]; z = (c[..., 3] > 0) & (Y < oy-30); a[z] = c[z]; return U8(a), ox, oy
@functools.lru_cache(None)
def auvent(l=70, h=54, p=34):
    """l'abri du lin : une grande toile sur quatre perches, qui se creuse ; dessous, les bottes au sec et des bouquets pendus"""
    im = Image.new('RGBA', (230, 190)); cx, y0 = 115, 160; top = y0-h
    for s in (-1, 1): perche(im, cx+s*(l-10), top-p+4, cx+s*(l-10), y0-22, 1.8)
    a = np.array(im).astype(int); Y, X = grille(a); m = rect(a, cx-l+12, top+2, cx+l-12, y0-20); dedans_(a, m, cx, y0-26, top-6, 13); im = U8(a)
    SL.tas(im, cx-24, y0-8, [SL.botte(g, 'lin') for g in range(4)], (4, 3));
    for k, x in enumerate((20, 36, 52)): CU.dessine(im, cx+x, top+15+k % 2*2, sec(CU.bouquet((4, -4, 3)[k], k, 'lin'), (1, 2, 2)[k]))
    for s in (-1, 1): perche(im, cx+s*l, top-2, cx+s*l, y0, 2.2)
    a = np.array(im).astype(int); u = (X-cx+.5)/(l+5); y_h = top-p+5*np.cos(u*np.pi/2)-2+3*(1-np.abs(u)); y_b = top+6*np.cos(u*np.pi/2)*1.1+1; w = l+5-5*np.clip((y_b-Y)/p, 0, 1); f = np.abs(X-cx)/w; t = (Y-y_h)/(y_b-y_h); m = (f <= 1) & (t >= 0) & (t <= 1); a[autour(m) & ~m] = N
    b = (X-cx)/w*3+3; v = b-np.floor(b); k = np.where(t < .38, 3, 2)+(u > .1)*((v > .12) & (v < .45)); k = k-(v < .06); r_ = np.sin(t*9+np.abs(u)*16)*np.abs(u); k = k-(r_ > .55); k = np.where(t > .9, 1, k); mets(a, m, LIN_, np.clip(k, 0, 4), False); cousue(a, m, u, t, .5, .45, .1, .22)
    o = (Y > y_b) & (Y <= y_b+7+2.5*np.abs(np.sin((X-cx)*.17))) & (np.abs(X-cx) <= l+4); a[autour(o) & ~o & ~m] = N; mets(a, o, LIN_, np.where(np.sin((X-cx)*.34) > .2, 3, 2), False); mets(a, o & (Y-y_b < 1.5), LIN_, 0, False); return corde_(a, cx, y0, l+4, top+6, False)
def pieces():
    im = Image.new('RGBA', (1000, 1010), (30, 52, 34, 255)); s = lambda q, x, y: souder(im, x, y, q)
    s(chef(), 440, 400); s(perchee(128, 104, 1), 890, 340); s(perchee(118, 92, 2, -1), 820, 700)
    for q, x, y in ((tente2(), 90, 560), (tente2(50, 64, 40, 3, 'bleu' if 'bleu' in DH.COUVERTURES else 'rouge', True), 250, 560), (cone(), 390, 560), (auvent(), 540, 560), (sechoir(), 80, 680), (sechoir(64, (2, 2, 1)), 200, 680), (gerbier((4, 3, 2)), 310, 680), (charrette_lin(), 430, 680), (gerbier((1,)), 530, 680)): s(q, x, y)
    return im
# ─── la scène, sur le vrai bout d'île ───
def camp(x0=50.6, y0=71.9, x1=59.6, y1=78.9):
    """les places sont celles du plan (`plan.py`), à quelques pas près ; les sentiers sont les siens, plus un court : du feu à la porte du chef"""
    import monde as M, plan as PL
    U = 160; W_, H_ = round((x1-x0)*U), round((y1-y0)*U); F.LARGE, F.HAUT = W_, H_; u = lambda *p: [(x0+x/U, y0+y/U) for x, y in p]
    PL.R.append((1, 'camp', u((690, 668), (646, 590), (632, 500), (634, 440)))); PL.R.append((1, 'camp', u((668, 720), (664, 800), (648, 880), (628, 960))))
    for k, q in enumerate(PL.R):
        if q[1] == 'noire est': PL.R[k] = (q[0], q[1], u((790, 692))+list(q[2])[1:])      # il part du feu, sans le moignon qui dépassait
        if q[1].startswith('piste de la bande de la forêt'): PL.R[k] = (q[0], q[1], [(a, min(b, 76.3)) if abs(a-55.8) < .9 and b < 77.3 else (a, b) for a, b in q[2]])
    X0, Y0 = 648, 424; P = [(176, 540, 142, 100, 1, 1), (1146, 548, 142, 100, 2, -1), (372, 930, 116, 92, 3, 1), (1056, 944, 116, 92, 4, -1)]      # Odilon, Mordrec, Fulk, Bertrade
    TE = [(tente2(58, 72, 46, 1), 436, 630), (cone(), 902, 802), (tente2(50, 64, 40, 3, 'rouge', True), 496, 796), (auvent(), 1010, 640), (cone(42, 92, 3, True), 798, 790)]
    OB = [(sechoir(), 1150, 652), (sechoir(64, (2, 2, 1)), 880, 640), (charrette_lin(), 990, 506), (gerbier((4, 3, 2)), 340, 610)]
    champ = lambda x, y: ((x-1296)/150)**2+((y-560)/104)**2
    clair = lambda x, y: 1-(((x-690)/520)**2+((y-700)/330)**2)**1.5*.8
    def prend(s):
        gx, gy = s.P(x0, y0); Y, X = np.mgrid[:s.h, :s.w]; X = X-gx; Y = Y-gy; m = ((X-X0+70)/400)**2+((Y-Y0+20)/78)**2 < 1; m |= ((X-690)/400)**2+((Y-690)/200)**2 < 1
        for x, y, *_ in P: m |= (abs(X-x) < 92) & (Y > y-44) & (Y < y+56)
        for _, x, y in TE+OB: m |= (abs(X-x) < 92) & (Y > y-60) & (Y < y+110)
        return m | (champ(X, Y) < 1.15)
    libre, sol = M.Coin.libre, M.Coin.sol
    def libre_(s): ok, dur = libre(s); return ok & ~prend(s), dur
    def sol_(s):
        d = s.C.doux; gx, gy = s.P(x0, y0)
        def doux(*p, **k):
            o = d(*p, **k)
            if len(p) == 1 and p[0] is PL.FORETS[3][2]: Y, X = np.mgrid[:o.shape[0], :o.shape[1]]; f = o.shape[1]/s.w; o = o-np.clip(np.maximum(clair(X/f-gx, Y/f-gy), 1.1-champ(X/f-gx, Y/f-gy)), 0, 1)*1.1
            return o
        s.C.doux = doux
        try: return sol(s)
        finally: del s.C.doux
    M.Coin.libre, M.Coin.sol = libre_, sol_
    try: c = M.lieu(x0, y0, x1, y1)
    finally: M.Coin.libre, M.Coin.sol = libre, sol
    gx, gy = map(round, c.P(x0, y0)); at = lambda rang, f: c.mets(gy+rang, lambda im: f(im))
    met = lambda q, x, y, rang=None: at(y if rang is None else rang, lambda im: souder(im, gx+x, gy+y, q)); nu = lambda i, x, y: met((coupe(i), coupe(i).width//2, coupe(i).height-2), x, y); R_ = lambda f: ME.rends(f, (170, 130, 85, 105)); homme = lambda x, y, r='bandit', vue='S', rang=None: met((gens(r, vue), 16, 36), x, y, rang)
    # la forêt se resserre autour du camp : les mêmes arbres que sur la carte
    r = random.Random(3); Q = [(a-gx, b-gy) for a, b in c.arbres_]; pris = ~c.libre()[0] | prend(c)
    for _ in range(9000):
        x, y = r.uniform(-20, W_+20), r.uniform(-10, H_+110); i, j = min(c.h-1, int(y+gy)), min(c.w-1, int(x+gx)); k = ((x-690)/560)**2+((y-690)/350)**2
        if pris[i, j] or k < 1 or any((x-a)**2+((y-b)*1.25)**2 < (46 if k < 2.2 else 56)**2 for a, b in Q): continue
        Q.append((x, y)); q = A.quel(r.choice(('8A', '8A', '8B', '8B', '8F', '8C', '8E', '8D'))); met(ombre_(28), x, y, 0); met((q, 56, 116), x, y)
    for X, Y, z, l, g, m in P: met(ombre_(84), X, Y+4, 1); met(perchee(z, l, g, m), X, Y)
    met(ombre_(262, .08), X0-20, Y0+2, 1); met(chef(), X0, Y0)
    bord = lambda k, e: (P[k][0]+e*(P[k][3]//2+36), P[k][1]-P[k][2]+4); G_, D_, B_ = (*bord(0, 1), X0-162, Y0-116), (X0+172, Y0-116, *bord(1, -1)), (*bord(2, 1), *bord(3, -1))
    pont_ = lambda rang, q, cr, g: at(rang, lambda im: pont(im, gx+q[0], gy+q[1], gx+q[2], gy+q[3], cr, g=g)) and at(rang+.2, lambda im: [poteaux(im, gx+q[a], gy+q[a+1]) for a in (0, 2)]); pont_(541, G_, 14, 1); pont_(549, D_, 22, 2); pont_(945, B_, 34, 3)
    def ombre_pont(q, cr, h):      # l'ombre d'un pont, par terre, à l'aplomb : plus bas de toute sa hauteur
        def f(im):
            a = np.zeros((im.height, im.width, 4), np.uint8)
            for x in range(q[0]+4, q[2]-4): e = (x-q[0])/(q[2]-q[0]); y = gy+round(q[1]+(q[3]-q[1])*e+cr*4*e*(1-e)+h[0]+(h[1]-h[0])*e+1.5*np.sin(x*.3)); a[y:y+13, gx+x] = (0, 0, 0, 74)
            im.alpha_composite(Image.fromarray(a))
        at(.5, f)
    ombre_pont(G_, 14, (128, 112)); ombre_pont(D_, 22, (112, 128)); ombre_pont(B_, 34, (104, 104))
    def bas(q, cr, x): e = (x-q[0])/(q[2]-q[0]); return round(q[1]+(q[3]-q[1])*e+cr*4*e*(1-e))+15
    at(946, lambda im: [drapeau(im, gx+640, gy+bas(B_, 34, 640)-2)]+[lampion(im, gx+x, gy+bas(B_, 34, x), gy+bas(B_, 34, x)+16) for x in (520, 760, 900)]); at(550, lambda im: [lampion(im, gx+x, gy+bas(D_, 22, x), gy+bas(D_, 22, x)+14) for x in (945,)])
    for q, x, y in TE+OB: met(q, x, y)
    # le champ de lin : des rangs en fleur, un bout déjà coupé, ses bottes
    Z = []
    for j in range(10):
        for i in range(13):
            x, y = 1296+(i-6)*24+(j % 2)*12+r.uniform(-2, 2), 472+j*20+r.uniform(-1, 1)
            if champ(x, y) < 1: Z.append((round(x), round(y)))
    for k, (x, y) in enumerate(Z):
        if (x-1215)/80+(y-620)/70 < .15 and y > 540 or x < 1200: at(-1, lambda im, x=x, y=y: CU.coupee(im, gx+x, gy+y, 'lin'))
        else: at(y, lambda im, x=x, y=y, k=k: CU.dessine(im, gx+x, gy+y, CU.touffe('fleur', 0, k % 6, 'lin')))
    met(gerbier((1,)), 1166, 606); met(gerbier((2, 1)), 1222, 600); met(gerbier((1,)), 1196, 620)
    homme(1262, 566, 'bandit', 'E'); homme(1180, 690, 'bandit', 'N')
    # le milieu : la vasque, la table du coup à préparer
    met(K.feu(), 716, 690); nu(R_(ME.table(-32, 32, 0, 24)), 745, 500); at(500.5, lambda im: im.alpha_composite(q := ME.carte_ile(26, 48), (gx+745-q.width//2, gy+486-q.height)))
    for x, y in ((520, 462), (546, 470), (800, 476), (534, 618)): nu(R_(ME.tonneau(0, 0)), x, y)
    nu(R_(ME.coffre(0, 0)), 562, 634); nu(R_(ME.caisse(0, 0, 'pierre')), 848, 470); nu(DE.piece('bois')[0], 592, 766)
    for x, y, g in ((664, 722, 1), (770, 722, 0), (668, 664, 2), (560, 900, 0)): met(K.souche(g), x, y)
    # ce qui pousse dans la clairière
    V = [(a, b_) for _, a, b_ in TE+OB]+[(485, 510), (716, 690), (745, 500), (592, 766), (530, 466), (820, 472), (540, 630)]; HE = []
    for _ in range(4000):
        x, y = round(r.uniform(150, 1180)), round(r.uniform(440, 980)); k = r.randint(0, 40)
        if not (c.C.route[1][gy+y, gx+x] == 0 and not c.C.route[1][gy+y-30:gy+y+14:6, gx+x-28:gx+x+29:7].any()) or any(abs(x-a) < 84 and -70 < y-b_ < 26 for a, b_ in V) or any(abs(x-a) < 80 and -24 < y-b_ < 24 for a, b_, *_ in P) or any((x-a)**2+((y-b_)*1.3)**2 < 40**2 for a, b_ in HE) or y < Y0+16: continue
        HE.append((x, y)); q = r.random()
        if q < .3: at(y, lambda im, x=x, y=y, k=k: CU.fougere(im, gx+x, gy+y, k))
        elif q < .42: at(y, lambda im, x=x, y=y, k=k: CU.champignon(im, gx+x, gy+y, k % 3))
        elif q < .52: met(CU_lin(k % 6), x, y)
        elif q < .58: met(K.branche(k % 3), x, y)
        else: at(y, lambda im, x=x, y=y, k=k: M.herbe(im, gx+x, gy+y, k, SO.CODE['noire']))
    homme(590, 452, 'bandit', 'S'); homme(680, 452, 'bandit', 'S'); homme(745, 466, 'chef de bande', 'S'); homme(684, 700, 'bandit', 'E'); homme(752, 706, 'bandit', 'O'); homme(1000, 140, 'bandit', 'N'); homme(640, 1010, 'bandit', 'S'); homme(round((B_[0]+B_[2])/2)+70, bas(B_, 34, 784)-6, 'bandit', 'S', 945.5)
    return c.rend()
if __name__ == '__main__': globals()[sys.argv[1]](*map(float, sys.argv[3:])).convert('RGB').save(sys.argv[2])
