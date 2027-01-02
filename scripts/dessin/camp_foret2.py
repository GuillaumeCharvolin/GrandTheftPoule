"""Le camp de la forêt, deuxième passe (2/1/2027) : posé sur le vrai bout d'île (`monde.py`), ses sentiers, ses arbres, sa marche de terre. Rien n'est encore sur la carte.
Les pièces : le tronc du chef (fermé, une porte), les cabanes bâties autour de leur arbre, les toiles de lin, le lin (champ, gerbes, séchoirs, charrette).
Les objets de la bande (viande, peaux, cible, barricade, bannière) partent tous d'une pièce validée : l'étendoir, le poteau, l'étendard.
Repris : `arbres` (8A à 8F), rondins, toit de planches, galerie, pont et échelle de `camp_foret`, portail de bois, cheminée, bottes de lin et touffes, étendoir, vasque, souches, coffre et tonneaux.
python3 camp_foret2.py pieces|camp <png>"""
import camp_foret as F, cueillette as CU, salle as SL, maisons_du_roi as MR, chateau as CH
from camp_foret import *
from base import affine
LIN_ = A.gam('4e3e2c 7c6648 a68c66 c8b088 e4d2ac'); CUIR_ = A.gam('2e1c14 4e3020 6e4830 8e6444 ac8460'); NUIT_ = A.gam('120c0c 1e1512 2e2018 4a3424')
OMBRE_ = A.gam('1e1712 33281e 4a3b2b 62503a 7a664a'); PAILLE_ = A.gam('2c1e14 4a3420 6a4c2c 8c6a3c b08c50')      # l'envers de la toile, à l'ombre ; la terre battue et la paille
def dedans_(a, o, cx, sol_, haut, larg=7):
    """l'intérieur d'une toile (faute 8) : l'envers des lés et leurs coutures, plus sombre en haut et à gauche, puis le sol et sa paille"""
    Y, X = grille(a); b = (X-cx)/larg*(1-.25*(sol_-Y)/max(1, sol_-haut)); v = b-np.floor(b); k = np.where(X > cx, 2, 1)+(Y+7*np.abs(np.sin(b*3.14)) > haut+(sol_-haut)*.62)-(v < .16)-(Y+6*np.abs(np.sin(b*3.14)) < haut+(sol_-haut)*.3); g = np.sin(X*1.7+Y*2.9)+np.sin(X*.6-Y*1.3)
    mets(a, o & (Y < sol_), OMBRE_, np.clip(k, 0, 3), False); mets(a, o & (Y >= sol_), PAILLE_, np.where(Y == np.floor(sol_), 0, np.where(g > 1.1, 4, np.where(g > .1, 3, np.where(g < -1.2, 1, 2)))), False)
U8 = lambda a: Image.fromarray(np.asarray(a).astype(np.uint8)).copy()
def net(q): a = np.array(q[0]); a[a[..., 3] < 255] = 0; return (U8(a),)+tuple(q[1:])      # sans son ombre au sol
def assombrir(im, m, k): a = np.array(im); a[m, :3] = (a[m, :3]*k).astype(np.uint8); im.paste(U8(a))
def perche(im, x0, y0, x1, y1, e=2, T=BOIS):
    """une perche droite, à plat : un contour, le jour à droite"""
    a = np.array(im).astype(int); Y, X = grille(a); dx, dy = x1-x0, y1-y0; L = (dx*dx+dy*dy)**.5; u = ((X-x0)*dx+(Y-y0)*dy)/L; v = ((X-x0)*dy-(Y-y0)*dx)/L; v = v if dy > 0 or dy == 0 and dx < 0 else -v
    d = np.abs(v); m = (d <= e+.3) & (u >= 0) & (u <= L); c = (d <= e+1.4) & (u >= -1) & (u <= L+1) & ~m; a[c] = N; mets(a, m, T, np.where(v > e*.35, 4, np.where(v < -e*.5, 1, 3-(np.floor(u/9) % 3 == 0))), False); im.paste(U8(a))
NOIR_ = A.gam('1a1110 33221e 4e372e 6e5040 927058')      # le bois de la forêt noire : tout ce que la bande a bâti elle-même
def noircir(q):
    """les pièces de bois clair, refaites en bois noir : même dessin, même lumière"""
    a = np.array(q[0]).astype(int); R, G, B = a[..., 0], a[..., 1], a[..., 2]; m = (a[..., 3] == 255) & (R > G) & (G >= B) & (R-B > 18); L = R*.5+G*.4+B*.1; a[m, :3] = rgb(NOIR_)[np.digitize(L[m], (52, 88, 128, 172))]; return (U8(a),)+tuple(q[1:])
def collier(im, bois_, x, y, h=10, noeud=1):
    """une corde qui fait vraiment le tour d'une branche : sa largeur est celle du bois à cet endroit, elle descend devant, ses tours sont serrés, son trait est fermé"""
    a = np.array(im).astype(int); B = np.array(bois_)[..., 3] > 0; S = np.zeros(B.shape, int)-1; x = round(x); V = {}
    for j in range(-4, h+5):
        g = d = x
        while B[y+j, g-1]: g -= 1
        while B[y+j, d+1]: d += 1
        V[j] = (g, d)
    for j in range(-4, h+5):
        g, d = V[j]
        for u in range(g, d+1):
            e = (u-(g+d)/2)/((d-g)/2); z = j-2*np.sqrt(max(0, 1-e*e))+1
            if 0 <= z < h: t = int(z) % 4; S[y+j, u] = (1 if t == 3 else 2 if (u+t+int(z)//4*2) % 4 == 0 else 4 if t == 0 else 3)-(e < -.5)*(t != 3)-(e > .9)*(t != 3)
    m = S >= 0; mets(a, m, CORDE, np.clip(S, 0, 4))
    if noeud:      # le bout qui pend
        kx, ky = x+3, y+h-4
        for s_, l in ((1, 8),):
            q = np.zeros(B.shape, bool)
            for i in range(l): q[ky+3+i, kx+s_*(1+i//3):kx+s_*(1+i//3)+1] = True
            mets(a, q, CORDE, np.where(grille(a)[0] % 3 == 0, 2, 3))
    im.paste(U8(a))
def echelle2(im, x, y, h):
    """une vraie échelle : deux perches de bois noir posées par terre, qui dépassent en haut pour se tenir ; des barreaux ronds, liés à la corde"""
    a = np.array(im).astype(int); Y, X = grille(a); z = y-Y; w = lambda z: 9-1.5*z/h
    for s_ in (-1, 1): d = X-x-s_*w(z); m = (np.abs(d) <= 1.6) & (z >= 0) & (z <= h); mets(a, m, NOIR_, np.where(d > .6, 4, np.where(d < -.7, 1, 3))-(np.sin(Y*.7+s_) > .93))
    for k, v in enumerate(range(7, h-13, 9)):
        W = w(v)+3; b = np.abs(X-x) <= W; t = z-v+(k % 3 == 1)*((X > x)*1); m = b & (t >= 0) & (t < 3); mets(a, m, BOIS, np.where(t >= 2, 4, np.where(t >= 1, 3, 2))-((X+k*5) % 13 == 0))
        for s_ in (-1, 1): q = (np.abs(X-x-s_*w(v)) <= 1.5) & (t >= -1) & (t < 4); mets(a, q, CORDE, np.where((X+Y) % 2 == 0, 4, 2), False)
    im.paste(U8(a))
def pont2(im, x0, y0, x1, y1, creux=16, h=17, g=0):
    """un pont suspendu : des planches inégales vues du dessus, leur tranche, posées sur deux grosses cordes ; des mains courantes torsadées, des suspentes"""
    a = np.array(im).astype(int); H, W = a.shape[:2]; r = random.Random(g); n = x1-x0; f = lambda x: y0+(y1-y0)*(x-x0)/n+creux*4*((x-x0)/n)*(1-(x-x0)/n); px = lambda x, y, c: 0 <= x < W and 0 <= y < H and a.__setitem__((y, x), c)
    K = rgb(CORDE); rang = lambda P: [[px(x+i, y+j, N) for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1))] for x, y, _ in P] and [px(x, y, (*K[c], 255)) for x, y, c in P]
    def torsade(haut, ep=3): rang([(x, round(f(x)+haut(x))+j, max(0, (3 if (x+j) % 4 < 2 else 2)+(j == 0)-(j == ep-1))) for x in range(x0, x1+1) for j in range(ep)])
    main = lambda b: lambda x: b+5*4*((x-x0)/n)*(1-(x-x0)/n)
    fil = lambda xa, ya, xb, yb: [(round(xa+(xb-xa)*i/40), round(ya+(yb-ya)*i/40), 3 if i % 6 < 4 else 2) for i in range(41)]
    for x in range(x0+14, x1-4, 20): rang(fil(x, f(x)+main(-21)(x), x, f(x)))
    torsade(main(-22))
    x = x0
    while x < x1-3:
        l = r.choice((6, 7, 7, 8)); l = x1-x if x1-x-l < 5 else l; y = round(f(x+l/2))+r.choice((0, 0, 0, 1)); t = r.choice((2, 2, 3, 3, 3, 1)); hh = h+r.choice((0, 0, 1, -1)); v = r.randint(1, max(1, l-3)); m = np.zeros((H, W), bool); Y0, Y1 = max(0, y), min(H, y+hh+3); m[Y0:Y1, max(0, x+1):max(0, x+l)] = True
        Y, X = grille(a); mets(a, m, BOIS, np.where(Y >= y+hh, 0, np.where(X == x+l-1, t+1, np.where((X == x+1+v) & ((Y+x) % 7 < 5), t-1, t)))); [px(x+l//2, y+j, (*rgb(NOIR_)[0], 255)) for j in (2, hh-3)]; x += l
    for x in range(x0+24, x1-4, 20): rang(fil(x, f(x)+main(h-21)(x), x, f(x)+h+5))
    torsade(main(h-22)); torsade(lambda x: h+4)
    for x in range(x0+24, x1-4, 20):      # une ligature à chaque croisement : la main courante et la corde d'en bas sont tenues l'une à l'autre
        for y in (f(x)+main(h-22)(x), f(x)+h+4): rang([(x+i, round(y)+j, (4, 2, 3)[i+1]) for i in (-1, 0, 1) for j in (0, 1, 2)]); im.paste(U8(a))
PROF = 24      # la profondeur d'un plancher : on y marche devant la porte
def palier(x0, x1, trous=(), e=PROF):
    """un plancher et son garde-corps (les pièces de `taverne_chene.galerie_bois`), ouvert là où arrive une échelle ; les bouts restent ouverts pour les ponts"""
    k = 8; L = [pave(x0, x1, -1, e, k-4, k, CHENE, 'bois', axe='y', lame=6, g=groupe(), dt=0), pave(x0, x1, e, e+1.8, k-7, k+.6, FONCE, 'bois', g=groupe(), dt=1)]; B = [x0]+[v for a, b in sorted(trous) for v in (a, b)]+[x1]      # k : tout est levé, sinon le rendu coupe ce qui passe sous le sol
    for a, b in zip(B[::2], B[1::2]):
        if b-a < 4: continue
        n = max(1, round((b-a)/22)); d = (b-a)/n
        for i in range(n): u = a+i*d; L += [poutre_xz(u+2, k+3, u+d-2, k+13, 2.2, e-2, e-.6, CHENE), poutre_xz(u+2, k+13, u+d-2, k+3, 2.2, e-2, e-.6, CHENE)]
        L += [pave(a+i*d-1.6, a+i*d+1.6, e-2.6, e+.8, k, k+17, FONCE, 'bois', axe='z', g=groupe(), dt=1) for i in range(n+1)]+[pave(a, b, e-2.6, e+1, k+13, k+16, CHENE, 'bois', g=groupe(), dt=1)]
    i, ox, oy = VI.rends(L, round(max(-x0, x1)*2)+80, 130, bas=50); return noircir((i, ox, oy-k))
def poteaux(im, x, y, h=17):
    """le poteau où s'attachent les cordes d'un pont : un seul fût, trois ligatures sans trait noir entre elles et le bois"""
    perche(im, x, y-28, x, y+h+8, 2.6, NOIR_); a = np.array(im).astype(int); Y, X = grille(a)
    for v0 in (y-23, y-7, y+h+3):
        v = Y-v0; m = (np.abs(X-x) <= 4) & (v >= 0) & (v < 6); c = (np.abs(X-x) == 5) & (v >= 0) & (v < 6); a[c] = N; mets(a, m, CORDE, np.where(v % 3 == 2, 1, np.where(X > x+1, 4, 3)), False)
    im.paste(U8(a))
def propre_(im, x, y, l, h):
    """enlève les traits noirs doublés autour d'un point, là où deux pièces se touchent"""
    B_ = (max(0, x-l), max(0, y-h), min(im.width, x+l), min(im.height, y+h)); im.paste(U8(affine(np.array(im.crop(B_)))), B_[:2])
def pont(im, x0, y0, x1, y1, creux=16, h=17, g=0):
    """le pont entier, ses deux poteaux compris, sans un seul trait noir doublé : c'est lui qu'on réutilise"""
    q = Image.new('RGBA', im.size); pont2(q, x0, y0, x1, y1, creux, h, g); poteaux(q, x0, y0, h); poteaux(q, x1, y1, h); im.alpha_composite(U8(affine(np.array(q))))
def pont_seul(l=200, pente=0, creux=18, g=1):
    """un pont suspendu de la longueur qu'on veut, tout seul (pour la réserve et les autres lieux)"""
    im = Image.new('RGBA', (l+40, 110+abs(pente)+creux)); y = 36+max(0, -pente); pont(im, 20, y, 20+l, y+pente, creux, 17, g); return im
def echelle_seule(h=100):
    """l'échelle de corde et de perches, toute seule (pour la réserve et les autres lieux)"""
    im = Image.new('RGBA', (60, h+40)); echelle2(im, 30, h+25, h); return U8(affine(np.array(im)))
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
    R_ = [A.racine(-74, 25, 15), A.racine(72, 30, 15, -4), A.racine(-46, 12, 10, -7), A.racine(42, 14, 12, -7), c((4, 22, 10), (10, 5, 7.5), (18, -13, 2.4))]
    t = A.bois(bois_, [au(q) for q in T[1:]+R_+T[:1]], T_, 110, 5+g); b = np.array(bois_); Y, X = grille(b); fy = sol-z; x0, x1 = (-w-16, w+36) if m > 0 else (-w-36, w+16); ech = 31*m
    o = (b[..., 3] > 0) & (X > cx+x0) & (X < cx+x1) & (Y > fy+PROF) & (Y < fy+PROF+24+3*np.sin(X*.5)); b[o, :3] = (b[o, :3]*.55).astype(np.uint8)      # l'ombre du plancher sur le tronc et les branches
    a = np.array(im); px = (b[..., 3] > 0) & (np.abs(X-cx) < 30) & (Y < fy); n = np.roll(px, 7, 1) & ~px & (a[..., 3] > 0) & (Y > fy-62); a[n, :3] = (a[n, :3]*.62).astype(np.uint8); im.paste(U8(a)); im.alpha_composite(U8(b))
    gal = Image.new('RGBA', im.size); souder(gal, cx, fy, net(palier(x0, x1, [(ech-11, ech+11)]))); G = np.array(gal); pied = (b[..., 3] > 0) & (Y < fy+10-np.minimum(4, ((X-cx)/17.)**2)*(np.abs(X-cx) < 34)); au_sol = np.roll(b[..., 3] > 0, 5, 1) & ~(b[..., 3] > 0) & (Y >= fy) & (Y < fy+10) & (G[..., 3] > 0); G[au_sol, :3] = (G[au_sol, :3]*.6).astype(np.uint8); G[pied] = 0; im.alpha_composite(U8(G))      # le tronc et les branches traversent le plancher ; le garde-corps passe devant
    a = np.array(im).astype(int)
    bord_ = (np.array(gal)[..., 3] > 0) & pied; bord_ &= np.roll((G[..., 3] > 0) & ~pied, -1, 0); a[bord_] = N; im = U8(a)      # le trait là où le bois passe devant le plancher, où le garde-corps passe devant le bois
    for s in (-1, 1): collier(im, bois_, cx+s*(w+9), fy-9, 10, 1)
    collier(im, bois_, cx-m, fy-42, 12, 0); echelle2(im, cx+ech, sol+5, z-PROF+22)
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
    haut_ = [[(184, 128, 8), (196, 158, 8), (216, 190, 6), (222, 226, 3)], [(176, 96, 15), (186, 146, 12), (170, 200, 8), (182, 250, 4)], [(-146, 96, 14), (-156, 146, 11), (-138, 196, 7), (-148, 240, 3)]]
    G = c((-206, 70, 72), (-176, 66, 69), (-130, 63, 65), (-60, 62, 62), (50, 63, 63), (150, 60, 60), (220, 60, 59), n=20)
    R_ = [c((-206, 168, 8), (-207, 190, 8), (-186, 220, 5), (-180, 246, 1.4), n=16),
          c((-120, 81, 34), (-180, 96, 34), (-209, 138, 21), (-203, 186, 13), (-225, 232, 7), (-220, 262, 1.5), n=16),
          c((-120, 79, 36), (-187, 92, 36), (-241, 138, 21), (-257, 184, 13), (-288, 214, 7), (-284, 244, 1.5), n=16),
          c((-120, 75, 38), (-193, 84, 38), (-261, 104, 22), (-302, 142, 14), (-337, 148, 7), (-356, 172, 1.5), n=16),
          c((-120, 67, 38), (-193, 68, 38), (-265, 66, 22), (-308, 78, 13), (-340, 79, 7), (-366, 92, 1.5), n=16),
          c((-120, 60, 38), (-190, 52, 36), (-250, 34, 21), (-292, 23, 13), (-322, 16, 7), (-348, 13, 1.5), n=16),
          c((-120, 48, 32), (-180, 34, 32), (-226, 14, 18), (-262, 2, 10), (-290, -4, 2), n=16)]      # les racines partent du cœur de la souche et s'ouvrent vers l'arrière ; celles du bas touchent terre
    t = A.bois(im, [au(c(*q, n=14)) for q in haut_]+[au(G)]+[au(q) for q in R_], T_, 0, 5); px = im.load(); P, J = SO.cel(5, 46, .17, True)
    for (x, y), (d, e) in t.items():      # la même écorce partout où le bois est gros : des plaques, un ton chacune, un joint sombre
        if not (0 <= x < 900 and 0 <= y < 560) or abs(d) > .95 or x < 450-240 or sol-y > 130 or px[x, y] == N: continue
        q = min(1, max(0, (x-450+222)/62)) if x < 460 and sol-y < 129 else 0; d = d*(1-q)+min(.95, (sol-y-63)/66)*q      # la rondeur des racines se fond dans celle du tronc
        v, j = P[y % 256, x % 256], J[y % 256, x % 256]; k = 0 if d < -.62 else 1 if d < -.05 else 2 if d < .66 else 3; e = min(1, max(0, (x-450+240)/130)); k = min(3, max(0, k+(v > .5+(1-e)*.9)-(v < -.55-(1-e)*.9))); px[x, y] = T_[max(0, k-1)] if j < 1.5*e else T_[k]      # les plaques d'écorce naissent peu à peu
    a = np.array(im).astype(int); Y, X = grille(a); ex, ey = cx+220, sol-61      # le bout scié net, ses cernes : fermé
    d = np.hypot((X-ex)/24, (Y-ey)/61); CL = A.gam('4a3020 7a5636 a87c4e c89c66 e0bc84'); m = d <= 1; a[m] = N; i = d <= .94; an = np.arctan2((Y-ey)/61, (X-ex)/24); mets(a, i, CL, np.where(d > .84, 0, np.where((d*9+.25*np.sin(an*3)) % 1.5 < .32, 1, np.where((X-ex)*.03-(Y-ey)*.012 > .1, 3, 2))), False); mets(a, i & (np.abs(an-.9) < .05/np.maximum(d, .15)) & (d > .12) & (d < .8), CL, 0, False)
    im = U8(a); o = lambda q, x, z: souder(im, cx+x, sol-z, q)
    # la façade : un mur de rondins posé dans l'écorce, sa porte, son auvent
    w = 46; h = 70; L = [pave(-w, w, -8, -3, 0, h, FONCE, g=groupe())]+[rondin(-w-2, w+2, -3, 3.4+6.6*k, 3.7, CHENE, 'bois', g=groupe(), graine=k*5+2, lame=9, dt=-1) for k in range(10)]; o(VI.rends(L, 200, 190, bas=40), -10, 2)
    p = U8(MR.bois_portail(MR.grand_portail(42, 52, 7, 1))); im.alpha_composite(p, (cx-10-p.width//2, sol-4-p.height))
    toit_ = Image.new('RGBA', im.size); souder(toit_, cx-10, sol-66, net(VI.rends(FA.usage('recolte')(FA.toit)(-w-9, w+9, 20, 0, 'plaines', p=.55, dx=6, stade=1), 200, 120, bas=40))); eg = toit_.getbbox()[3]      # l'égout du toit
    for s in (-1, 1):      # deux poteaux sur leur pierre, une poutre qu'ils portent, deux bras ; le toit repose dessus
        u = cx-10+s*(w+4); q = np.array(im).astype(int); mets(q, rect(q, u-6, sol+1, u+6, sol+6), FA.PIERRE if hasattr(FA, 'PIERRE') else A.gam('3a3638 5c5658 7c7678 9c9698 bcb6b4'), np.where(Y < sol+3, 4, 2)); im = U8(q); perche(im, u, eg-2, u, sol+1, 3.4, NOIR_)
    perche(im, cx-10-w-13, eg+2, cx-10+w+13, eg+2, 2.6, NOIR_)
    L = [pave(-26, 26, -2, 8, 0, 3, FA.PIERRE if hasattr(FA, 'PIERRE') else CHENE, 'pierre', g=groupe())]; o(VI.rends(L, 120, 80, bas=30), -10, 2)
    im.alpha_composite(toit_)
    for x in (-74, 60, 92): o(VI.rends(FA.fenetre(0, 30, h=20, stade=1, forme='ronde', volets=False), 90, 90), x, 8)
    o(VI.rends(FA.cheminee(0, 0, 0, 40, 'plaines'), 80, 110, bas=30), 76, 112)
    a = np.array(im); h_ = (a[..., 0] == 0x20) & (a[..., 1] == 0x24) & (a[..., 2] == 0x2e) & (np.abs(np.arange(900)[None]-cx-76) < 12); y_, x_ = np.where(h_); Q = A.gam('1c1210 3a2018 5a3022 74402c')      # le dedans du conduit : ses briques, le noir de suie au fond
    for y, x in zip(y_, x_): d = y-y_.min(); a[y, x] = Q[0] if d > 3 else Q[1] if d == 2 or (x+d//3*3) % 5 == 0 else Q[3 if x-x_.min() > 6 else 2]
    im = U8(a)
    for x, k in ((-130, 1), (140, -1)): o(palier(-32, 32, [(10, 32) if k > 0 else (-32, -10)]), x, 120); echelle2(im, cx+x+k*21, sol+5, 120-PROF+22)
    propre_(im, cx, sol-50, 130, 72)
    im.alpha_composite(MQ.sur('foret')[0], (cx-20, sol-92))
    A.feuillage(im, au([(-64, 124, 24, 6), (-40, 121, 15, 5), (24, 124, 20, 6), (196, 118, 18, 5), (-172, 133, 18, 5)]), A.PIN, 'petite', 5); A.feuillage(im, au([(170, 256, 38, 18), (202, 238, 34, 16), (140, 236, 34, 16), (230, 216, 26, 12), (172, 222, 32, 14), (-142, 248, 36, 17), (-172, 228, 32, 15), (-114, 226, 32, 15), (-142, 216, 28, 12)]), A.NUIT, 'ronde', 7, (3, 2), 1., 3, t); return im, cx, sol
# ─── les toiles de lin ───
def fini_(a, cx, y0, l, trait=None): a = np.array(base_ferme(a)).astype(int); a[trait if trait is not None else np.zeros(a.shape[:2], bool)] = N; DH.sol(a, rect(a, cx-l-8, y0-7, cx+l, y0+3)); return DH.fini(a, cx, y0)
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
    im = U8(a); q, ox, oy = DH.couchette(dedans); c_ = Image.new('RGBA', im.size); c_.alpha_composite(q, (cx-ox, y0-4-oy)); c_ = np.array(c_); c_[:y0-31] = 0; c_[~libre] = 0; lm = c_[..., 3] == 255; c_[~lm] = 0; trait = libre & (autour(~libre) | autour(lm) & ~lm) & (Y < y0); im.alpha_composite(U8(c_))
    perche(im, cx-10, top-14, cx+1, top+5, 1.8); perche(im, cx+10, top-14, cx-1, top+5, 1.8); a = np.array(im).astype(int); DH.ligature(a, cx, top+1, 4, 3); return corde_(a, cx, y0, l, top+h*.58, marque, h, p, trait)
def corde_(a, cx, y0, l, z0, marque, h=60, p=40, trait=None):
    for s in (-1, 1):
        x1 = cx+s*(l+19); x0 = cx+s*l*.66
        f_ = np.zeros(a.shape[:2], bool); vide_ = a[..., 3] == 0
        for i in range(70): f_[round(z0+(y0-4-z0)*i/69), round(x0+(x1-x0)*i/69)] = True
        f_ &= vide_; a[autour(f_) & vide_] = N; a[f_] = (*CORDE[3][:3], 255)
        Y, X = grille(a); a[rect(a, x1-2, y0-7, x1+2, y0+2)] = N; mets(a, rect(a, x1-1, y0-6, x1+1, y0+1), BOIS, np.where(X > x1, 4, 2))
    if marque: a = np.array(MQ.marque(a.astype(np.uint8), round(cx+l*.5), round(y0-h*.62-p*.2), 'foret')).astype(int)
    return fini_(a, cx, y0, l, trait)
@functools.lru_cache(None)
def cone(l=46, h=104, g=1, marque=False, peau=True):
    """la tente ronde : des lés de lin en éventail autour d'un faisceau de perches ; peau : des peaux de bêtes cousues, plutôt que du lin"""
    LIN_ = A.gam('2e1a12 54341f 7c5232 a3744a c79a6c') if peau else globals()['LIN_']
    a = np.zeros((190, 200, 4), int); cx, y0 = 100, 166; im = U8(a)
    for k in (-14, -5, 6, 15): perche(im, cx+k, y0-h-20+abs(k)//3, cx-k*.25, y0-h+10, 1.6, NOIR_)
    a = np.array(im).astype(int); Y, X = grille(a); bas = y0-7+9*np.sqrt(np.clip(1-((X-cx)/l)**2, 0, 1)); z = (Y-(y0-h))/h; demi = 5+(l-5)*(z*.9+.1*z**2); u = (X-cx+.5)/np.maximum(demi, 1); m = (np.abs(u) <= 1) & (z >= 0) & (Y <= bas); a[autour(m) & ~m] = N
    an = np.arcsin(np.clip(u, -1, 1))/np.pi+.5; b = an*8; v = b-np.floor(b); k = np.where(u < -.62, 1, np.where(u < .0, 2, np.where(u < .8, 3, 2))); k = k-(v < .09*1.6)+((v > .2) & (v < .5) & (u > -.3)); r_ = np.sin(z*26+an*9+g)*np.abs(np.sin(b*np.pi)); k = k-((r_ > .8) & (z > .3)); k = np.where(bas-Y < 4, k-1, k); mets(a, m, LIN_, np.clip(k, 0, 4), False); mets(a, m & (z < .07), CUIR_, np.where(X > cx, 3, 2), False)
    cousue(a, m, u, z, -.5, .62, .2, .08, globals()['LIN_'] if peau else CUIR_)
    d = Y-(y0-h*.62); hh = h*.62+2; o = (np.abs(X-cx-2) < 2+d*.27) & (d > 0) & (Y <= bas); dedans_(a, o, cx+2, y0-12, y0-h*.62, 6); a[autour(o) & m & ~o] = N; lit = Image.new('RGBA', (a.shape[1], a.shape[0])); i_, ox, oy = DH.couchette('rouge'); lit.alpha_composite(i_, (cx+2-ox, y0-5-oy)); lit = np.array(lit).astype(int); lm = o & (lit[..., 3] == 255) & (Y > y0-27); a[lm] = lit[lm]; vu = o.copy()
    for k, e in ((-1, 9), (1, 15)):      # deux pans roulés sur les côtés
        x = (X-cx-2)*k-(2+d*.27); q = (x > -2) & (x < 2+e*np.clip(d/hh, 0, 1)) & (d > -3) & (Y <= bas); vu &= ~q; a[autour(q) & m & ~q] = N; mets(a, q, LIN_, np.where(x > 1+e*.45*np.clip(d/hh, 0, 1), 4 if k > 0 else 2, 3 if k > 0 else 1), False)
    for i in range(5): y = round(y0-h*.66-i*6); mets(a, rect(a, cx-1, y, cx+5, y+1), BOIS, 4, False)      # les épingles de bois
    DH.ligature(a, cx, y0-h+2, 7, 3)
    if marque: a = np.array(MQ.marque(a.astype(np.uint8), cx+20, y0-36, 'foret')).astype(int)
    return fini_(a, cx, y0, l, vu & (autour(~vu) | autour(lm) & ~lm) & (Y < bas-1))
# ─── le lin ───
def tete_en_bas(S): return dict(sorted(((i, -j-(5 if j < -14 else 0)), c) for (i, j), c in S.items()))
@functools.lru_cache(None)
def sechoir(l=76, n=4):
    """le séchoir à lin : des bouquets serrés sous la barre, comme l'étendoir à ail (`denrees.herbier`)"""
    a, cx, y0, z = DE.etendoir(l, 48); 
    for k in range(n):
        u = round((k-(n-1)/2)*(l-16)/n); v = (0, 2, 1, 3, 0, 2, 1)[k]; a[z:z+5+v, cx+u-1:cx+u+2] = N; a[z:z+5+v, cx+u, :3] = rgb(CORDE)[3]; DE.bois_(a, tete_en_bas(CU.bouquet((4, -5, 6, -3, 2, 5, -4)[k], k, 'lin')), cx+u, z+10+v); mets(a, rect(a, cx+u-2, z+9+v, cx+u+2, z+10+v), CORDE, np.where(grille(a)[0] == z+9+v, 4, 2))
    DH.sol(a, rect(a, cx-l//2-7, y0-3, cx+l//2-4, y0+3)); return DH.fini(a, cx, y0)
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
    """l'abri du lin : une grande toile sur quatre perches, qui se creuse ; dessous, les bottes au sec, d'un poteau à l'autre"""
    im = Image.new('RGBA', (230, 190)); cx, y0 = 115, 160; top = y0-h
    a = np.array(im).astype(int); Y, X = grille(a); m = rect(a, cx-l, top+2, cx+l, y0-10) & (a[..., 3] == 0); a[m] = (0, 0, 0, 110); im = U8(a)
    SL.tas(im, cx, y0-8, [SL.botte(g, 'lin') for g in range(4)], (9, 8));
    for s in (-1, 1): perche(im, cx+s*l, top-2, cx+s*l, y0, 2.2)
    a = np.array(im).astype(int); u = (X-cx+.5)/(l+5); y_h = top-p+5*np.cos(u*np.pi/2)-2+3*(1-np.abs(u)); y_b = top+6*np.cos(u*np.pi/2)*1.1+1; w = l+5-5*np.clip((y_b-Y)/p, 0, 1); f = np.abs(X-cx)/w; t = (Y-y_h)/(y_b-y_h); m = (f <= 1) & (t >= 0) & (t <= 1); a[autour(m) & ~m] = N
    b = (X-cx)/w*3+3; v = b-np.floor(b); k = np.where(t < .38, 3, 2)+(u > .1)*((v > .12) & (v < .45)); k = k-(v < .06); r_ = np.sin(t*9+np.abs(u)*16)*np.abs(u); k = k-(r_ > .55); k = np.where(t > .9, 1, k); mets(a, m, LIN_, np.clip(k, 0, 4), False); cousue(a, m, u, t, .5, .45, .1, .22)
    o = (Y > y_b) & (Y <= y_b+7+2.5*np.abs(np.sin((X-cx)*.17))) & (np.abs(X-cx) <= l+4); a[autour(o) & ~o & ~m] = N; mets(a, o, LIN_, np.where(np.sin((X-cx)*.34) > .2, 3, 2), False); mets(a, o & (Y-y_b < 1.5), LIN_, 0, False); return corde_(a, cx, y0, l+4, top+6, False)
# ─── ce qui fait bandit : rien que des pièces validées, remontées autrement ───
def viandes(): return DE.piece('viande')
DOS = (4, 4, 5, 5, 5, 6, 8, 12, 17, 19, 20, 20, 19, 17, 15, 14, 13, 13, 12, 12, 12, 12, 12, 12, 13, 13, 14, 15, 17, 19, 21, 21, 20, 18, 15, 11, 7, 4, 3, 3, 2, 2, 2, 1)      # la demi-largeur d'une peau, du cou à la queue
@functools.lru_cache(None)
def peau(g=0):
    """une peau qui sèche, pendue à l'étendoir validé : son cou, ses quatre pattes, sa queue ; la raie du dos, le poil couché vers le bas"""
    a, cx, y0, z = DE.etendoir(60, 62); Y, X = grille(a); T = A.gam('3a2014 6a4026 96623a bc8a58 e2c094') if g % 2 == 0 else A.gam('2a2a30 4c4a50 74707a 9c98a0 ccc8cc'); S = np.zeros(X.shape, bool); haut = z+7
    for j, w in enumerate(DOS): S |= (Y == haut+j) & (np.abs(X-cx-.0) <= w)
    for u in (-3, 3, -17, 17):      # quatre liens, du cou et des épaules à la barre
        f_ = (np.abs(X-cx-u) <= .5) & (Y >= z) & (Y <= haut+(2 if abs(u) < 9 else 9)) & ~S; mets(a, f_, CORDE, np.where(Y % 3 == 0, 2, 4))
    bord = S & autour(~S); v = (Y-haut); d = X-cx; dos = np.abs(d) <= 3.4+1.6*np.sin(v*.45)*(v > 8); poil = ((Y+(X*5) % 7) % 7 < 3) & (X % 3 == (Y//7) % 3)
    k = np.where(d > 6, 3, 2)-dos*1-poil*1+(poil & (d > 6) & ((X+Y) % 2 == 0))*0; k = np.where(bord, np.where(d > 0, 4, 3), k); mets(a, S, T, np.clip(k, 0, 4))
    DH.sol(a, rect(a, cx-38, y0-3, cx+26, y0+3)); return DH.fini(a, cx, y0)
@functools.lru_cache(None)
def cible():
    """la cible : une tranche d'arbre sur un trépied, peinte à la main, pleine d'entailles"""
    im = Image.new('RGBA', (80, 90)); cx, y0 = 40, 78; yc = y0-33; ROU = A.gam('4a1414 741c18 a02c22 c84434')
    perche(im, cx, y0-46, cx, y0-6, 2, NOIR_)
    for s in (-1, 1): perche(im, cx+s*3, y0-52, cx+s*16, y0, 2.4, NOIR_)
    a = np.array(im).astype(int); Y, X = grille(a); d = np.hypot(X-cx, Y-yc); C = A.gam('4a3020 7a5636 a87c4e c89c66 e0bc84'); m = d <= 19.6; an = np.arctan2(Y-yc, X-cx); e = d+.7*np.sin(an*3+1)+.4*np.sin(an*7)
    mets(a, m, C, np.where(d > 17.5, 0, np.where(d % 4.5 < 1, 1, np.where(X-cx > Y-yc, 3, 2)))); use = np.sin(an*3+2) < .93; mets(a, (e <= 12) & (e > 8.6) & use, ROU, np.where(X > cx, 3, 2), False); mets(a, d <= 4.2, ROU, 3, False)
    for u, v, l in ((-9, -8, 5), (5, -4, 5), (-4, 7, 5), (9, 5, 4), (1, -13, 4)):      # les entailles des lames : une fente sombre, son bord clair
        for k in range(l): x, y = cx+u+k, yc+v+k//2; a[y, x, :3] = rgb(C)[0]; a[y+1, x, :3] = rgb(C)[4]
    DH.sol(a, rect(a, cx-20, y0-3, cx+14, y0+3)); return DH.fini(a, cx, y0)
@functools.lru_cache(None)
def pieux(n=6, g=0, tours=False):
    """une barricade de bandits : des troncs ramassés, taillés à la hache, jamais droits ni de la même taille, tenus par une branche de travers et de la corde"""
    r = random.Random(g); im = Image.new('RGBA', (n*13+50, 96)); y0 = 80; P = []; x = 25
    for k in range(n): P.append((x, x+r.choice((-7, -4, -2, 2, 3, 6)), r.randint(30, 52), r.choice((3, 3.8, 4.6)), y0-r.choice((0, 2, 4)), r.random() < .3)); x += r.choice((10, 12, 14))
    l = x-13; br = (16, y0-r.randint(14, 18), l+9, y0-r.randint(24, 30))
    for a_, b, h, e, p, casse in sorted(P, key=lambda q: q[4]):
        a = np.array(im).astype(int); Y, X = grille(a); z = p-Y; v = X-a_-(b-a_)*z/h; bout = 3*np.sin(X*1.9)+h-3 if casse else h-np.abs(v-1)*1.9+e; m = (np.abs(v) <= e) & (z >= 0) & (z <= bout); k = np.where(v > e*.45, 4, np.where(v > -e*.1, 3, np.where(v > -e*.6, 2, 1)))-((np.floor(z/5)+a_) % 4 == np.floor(v/2) % 4); mets(a, m, NOIR_, np.clip(k, 0, 4)); mets(a, m & (z > h-(3 if casse else 6)+v*.5), BOIS, np.where(v > 0, 4, 3), False); im = U8(a)
    perche(im, *br, 1.8, BOIS); a = np.array(im).astype(int); Y, X = grille(a)
    for a_, b, h, e, p, _ in P:      # une ligature là où la branche croise un pieu
        yb = br[1]+(br[3]-br[1])*(a_-br[0])/(br[2]-br[0]); xb = a_+(b-a_)*(p-yb)/h; yb = br[1]+(br[3]-br[1])*(xb-br[0])/(br[2]-br[0]); u, v = X-round(xb), Y-round(yb)
        if r.random() < .8: mets(a, (np.abs(u) <= 2) & (np.abs(v) <= 4), CORDE, np.where(v % 3 == 1, 1, np.where(u > 0, 4, 3)) if tours else np.where((v+u) % 3 == 0, 2, np.where(u > 0, 4, 3)))      # tours : la corde en tours nets, comme au poteau des ponts
    a = affine(np.array(U8(a))).astype(int); DH.sol(a, rect(a, 16, y0-5, l, y0+3)); return DH.fini(a, a.shape[1]//2, y0)
@functools.lru_cache(None)
def ratelier():
    """le râtelier : l'étendoir validé, bas ; les outils volés (`denrees`) debout par terre, le manche appuyé à la barre"""
    a, cx, y0, z = DE.etendoir(58, 25); T = {**dict(zip('ABCDEF', DE.FER)), 'O': BOIS[4], 'o': BOIS[2]}; O_, o_ = '......kOOok.', '......kOook.'; P1, P2 = '.....kOOok.....', '.....kOook.....'; E = {**dict(zip('ABCDE', DE.FER[1:])), **dict(zip('abR', (*DE.ROUILLE[1:3], DE.ROUILLE[2])))}
    DE.lettres(a, cx-17, y0-1, DE.HACHE+(O_, o_)*8+('......kkkkk.',), T); DE.lettres(a, cx+2, y0+1, DE.PIC+(P1, P2)*10+('.....kkkkk.....',), T); DE.lettres(a, cx+19, y0-1, DE.EPEE[:-1]+('..kCDk..', '..kEDk..')*3+('..kCDk..', '...kk...'), E)
    DH.sol(a, rect(a, cx-36, y0-3, cx+26, y0+3)); return DH.fini(a, cx, y0)
def drapeau2(im, x, bord):
    """la peau marquée à la craie, cousue sur une branche ; deux cordes la pendent à la corde basse du pont (`bord(x)` = sa hauteur)"""
    import camp_foret as CF
    L = [(x+s*12, bord(x+s*12)) for s in (-1, 1)]; y = max(v for _, v in L)+9; CF.drapeau(im, x, y-2)
    perche(im, x-19, y, x+19, y-1, 1.6, NOIR_); a = np.array(im).astype(int); Y, X = grille(a)
    for u, v in L:
        m = (X >= u) & (X <= u+1) & (Y >= v-3) & (Y <= y); mets(a, m, CORDE, np.where(Y % 3 == 0, 2, 4)); mets(a, rect(a, u-2, y-2, u+3, y+1), CORDE, np.where((X+Y) % 3 == 0, 2, 4)); mets(a, rect(a, u-2, v-4, u+3, v-1), CORDE, np.where((X+Y) % 3 == 0, 2, 4))
    for k in range(-11, 12, 4):
        if abs(abs(k)-12) > 3: mets(a, rect(a, x+k, y-1, x+k, y+4), CORDE, 3, False)
    im.paste(U8(a))
def pieces():
    im = Image.new('RGBA', (1000, 1010), (30, 52, 34, 255)); s = lambda q, x, y: souder(im, x, y, q)
    s(chef(), 440, 400); s(perchee(128, 104, 1), 890, 340); s(perchee(118, 92, 2, -1), 820, 700)
    for q, x, y in ((tente2(), 90, 560), (tente2(50, 64, 40, 3, 'bleu' if 'bleu' in DH.COUVERTURES else 'rouge', True), 250, 560), (cone(), 390, 560), (auvent(), 540, 560), (sechoir(), 80, 680), (sechoir(), 200, 680), (gerbier((4, 3, 2)), 310, 680), (charrette_lin(), 430, 680), (viandes(), 90, 800), (pieux(), 210, 800), (peau(), 300, 800), (peau(1), 380, 800), (ratelier(), 660, 800), (cible(), 460, 800), (cone(46, 104, 1, False, False), 580, 820)): s(q, x, y)
    pont(im, 60, 880, 420, 900, 22, g=3)
    return im
# ─── la scène, sur le vrai bout d'île ───
def camp(x0=50.6, y0=71.9, x1=59.6, y1=78.9, niveau=0):
    """niveau 1 : le tronc du chef et deux cabanes (6 places) ; 2 : les quatre tentes, le lin (10) ; 3 : deux cabanes et deux tentes de plus (14) ; 0 : le camp validé (12). Chaque niveau garde tout du précédent, et la clairière s'ouvre avec lui.
    les places sont celles du plan (`plan.py`), à quelques pas près ; les sentiers sont les siens, plus un court : du feu à la porte du chef"""
    import monde as M, plan as PL
    U = 160; W_, H_ = round((x1-x0)*U), round((y1-y0)*U); F.LARGE, F.HAUT = W_, H_; u = lambda *p: [(x0+x/U, y0+y/U) for x, y in p]
    PL.R.append((1, 'camp', u((690, 668), (646, 590), (632, 500), (634, 440)))); PL.R.append((1, 'camp', u((668, 720), (664, 800), (648, 880), (628, 960))))
    for k, q in enumerate(PL.R):
        if q[1] == 'noire est': PL.R[k] = (q[0], q[1], u((790, 692))+list(q[2])[1:])      # il part du feu, sans le moignon qui dépassait
        if q[1].startswith('piste de la bande de la forêt'): PL.R[k] = (q[0], q[1], [(a, min(b, 76.3)) if abs(a-55.8) < .9 and b < 77.3 else (a, b) for a, b in q[2]])
    X0, Y0 = 648, 424; P = [(176, 540, 142, 100, 1, 1), (1146, 548, 142, 100, 2, -1), (372, 930, 116, 92, 3, 1), (1056, 944, 116, 92, 4, -1)]      # Odilon, Mordrec, Fulk, Bertrade
    niveau = int(niveau); bas_ = niveau in (0, 3); moyen = niveau != 1; P_ = P if bas_ else P[:2]; E_ = .74 if niveau == 1 else .9 if niveau == 2 else 1.      # E_ : l'ouverture de la clairière
    TE = [(tente2(58, 72, 46, 1), 436, 630), (cone(), 902, 802), (tente2(50, 64, 40, 3, 'rouge', True), 496, 796), (auvent(), 1010, 640), (cone(42, 92, 3, True), 798, 790)]
    OB = [(sechoir(), 1168, 654), (charrette_lin(), 990, 506), (viandes(), 540, 556), (DE.piece('laine'), 338, 600), (peau(0), 1266, 556), (peau(1), 1342, 574), (cible(), 556, 926)]
    PX = [(pieux(5, 4), 548, 992), (pieux(5, 9), 738, 1000)]
    TE0, OB0, PX0 = TE, OB, PX      # tout ce que le plus grand camp occupe : la forêt autour est plantée une fois pour toutes, la même à chaque niveau
    TE0 = TE0+[(None, 866, 622), (None, 322, 612)]; OB0 = OB0+[(None, 578, 640)]
    if niveau == 3: TE += [(cone(44, 98, 5, False, False), 866, 622), (cone(42, 94, 7), 322, 612)]; OB = [(q, 578, 640) if x == 338 else (q, x, y) for q, x, y in OB]
    if not moyen: TE, PX = [], PX[:1]; OB = [q for q in OB if q[1] in (540,)]
    if niveau == 2: OB = [q for q in OB if q[1] not in (1266, 1342, 556)]
    champ = (lambda x, y: 9.) if not bas_ else lambda x, y: ((x-1300)/112)**2+((y-560)/72)**2
    clair = lambda x, y: 1-(((x-690)/520/E_)**2+((y-700+(1-E_)*300)/330/E_)**2)**1.5*.8
    def prend(s, P_=P, TE=TE0, OB=OB0, PX=PX0, E_=1.):
        gx, gy = s.P(x0, y0); Y, X = np.mgrid[:s.h, :s.w]; X = X-gx; Y = Y-gy; m = ((X-X0+70)/400)**2+((Y-Y0+20)/78)**2 < 1; m |= ((X-690)/400/E_)**2+((Y-690+(1-E_)*250)/200/E_)**2 < 1
        for x, y, *_ in P_: m |= (abs(X-x) < 92) & (Y > y-44) & (Y < y+56)
        for _, x, y in TE+OB: m |= (abs(X-x) < 92) & (Y > y-60) & (Y < y+110)
        m |= (X > 290) & (X < 500) & (Y > 440) & (Y < 640) | (abs(X-950) < 64) & (Y > 400) & (Y < 540)      # rien entre la grande tente et le tronc, ni sous le pont
        for _, x, y in PX: m |= (abs(X-x) < 74) & (Y > y-40) & (Y < y+104)
        return m | (((X-1300)/112)**2+((Y-560)/72)**2 < 1.25 if E_ == 1 else False)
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
    if niveau in (1, 2):      # là où la clairière n'est pas encore ouverte, d'autres arbres, et eux seuls
        r2 = random.Random(8); pris2 = ~c.libre()[0] | prend(c, P_, TE, OB, PX, E_); large = prend(c)
        for _ in range(5000):
            x, y = r2.uniform(120, 1260), r2.uniform(430, 1040); i, j = int(y+gy), int(x+gx)
            if pris2[i, j] or ((x-690)/560)**2+((y-690+(1-E_)*330)/350/E_**1.6)**2 < 1 or ((x-690)/600)**2+((y-690)/390)**2 > 1 and not large[i, j] or any((x-a)**2+((y-b)*1.25)**2 < 46**2 for a, b in Q): continue
            Q.append((x, y)); q = A.quel(r2.choice(('8A', '8A', '8B', '8B', '8F', '8C', '8E', '8D'))); met(ombre_(28), x, y, 0); met((q, 56, 116), x, y)
    for X, Y, z, l, g, m in P_: met(ombre_(84), X, Y+4, 1); met(perchee(z, l, g, m), X, Y)
    def pied_(im):      # l'ombre du tronc, juste sous lui, du même bout à l'autre
        a = np.zeros((im.height, im.width, 4), np.uint8); Y, X = grille(a); u = X-gx-X0; v = Y-gy-Y0; a[(u > -270) & (u < 236) & (v > -12) & (v < 9+1.5*np.sin(X*.21)-np.maximum(0, np.abs(u+17)-240)*.5)] = (0, 0, 0, 90); im.alpha_composite(Image.fromarray(a))
    at(1, pied_); met(chef(), X0, Y0)
    bord = lambda k, e: (P[k][0]+e*(P[k][3]//2+36), P[k][1]-P[k][2]+4); G_, D_, B_ = (*bord(0, 1), X0-162, Y0-116), (X0+172, Y0-116, *bord(1, -1)), (*bord(2, 1), *bord(3, -1))
    pont_ = lambda rang, q, cr, g: at(rang, lambda im: [pont(im, gx+q[0], gy+q[1], gx+q[2], gy+q[3], cr, g=g)]+[propre_(im, gx+q[a], gy+q[a+1]-4, 26, 40) for a in (0, 2)]); pont_(541, G_, 14, 1); pont_(549, D_, 22, 2); bas_ and pont_(945, B_, 34, 3)
    def ombre_pont(q, cr, h):      # l'ombre d'un pont, par terre, à l'aplomb : plus bas de toute sa hauteur
        def f(im):
            a = np.zeros((im.height, im.width, 4), np.uint8)
            for x in range(q[0]+4, q[2]-4): e = (x-q[0])/(q[2]-q[0]); y = gy+round(q[1]+(q[3]-q[1])*e+cr*4*e*(1-e)+h[0]+(h[1]-h[0])*e+1.5*np.sin(x*.3)); a[y:y+13, gx+x] = (0, 0, 0, 74)
            im.alpha_composite(Image.fromarray(a))
        at(.5, f)
    ombre_pont(G_, 14, (128, 112)); ombre_pont(D_, 22, (112, 128)); bas_ and ombre_pont(B_, 34, (104, 104))
    def bas(q, cr, x): e = (x-q[0])/(q[2]-q[0]); return round(q[1]+(q[3]-q[1])*e+cr*4*e*(1-e))+22
    if bas_: at(946, lambda im: [drapeau2(im, gx+640, lambda x: gy+bas(B_, 34, x-gx))]+[lampion(im, gx+x, gy+bas(B_, 34, x), gy+bas(B_, 34, x)+16) for x in (760, 900)])
    at(550, lambda im: [lampion(im, gx+x, gy+bas(D_, 22, x), gy+bas(D_, 22, x)+14) for x in (945,)])
    for q, x, y in TE+OB+PX: met(q, x, y)
    bas_ and (homme(1300, 612, 'bandit', 'N'), homme(472, 932, 'bandit', 'E')); moyen and homme(1204, 694, 'bandit', 'N')
    # le milieu : la vasque, la table du coup à préparer
    met(K.feu(), 716, 690); nu(R_(ME.table(-32, 32, 0, 24)), 745, 500); at(500.5, lambda im: im.alpha_composite(q := ME.carte_ile(26, 48), (gx+745-q.width//2, gy+486-q.height)))
    for x, y in ((498, 462), (524, 470), (795, 476), (534, 618))[:None if moyen else 3]: nu(R_(ME.tonneau(0, 0)), x, y)
    bas_ and met(ratelier(), 848, 474); moyen and nu(DE.piece('bois')[0], 592, 766)
    for x, y, g in ((664, 722, 1), (770, 722, 0), (668, 664, 2)): met(K.souche(g), x, y)
    # ce qui pousse dans la clairière
    M0 = [(485, 510), (716, 690), (745, 500), (592, 766), (530, 466), (850, 472), (540, 630)]; HE = []; parti = [(a, b_) for _, a, b_ in TE0+OB0+PX0 if (a, b_) not in [q[1:] for q in TE+OB+PX]] if niveau in (1, 2) else []
    for r, V, n_, ou in ((r, [q[1:] for q in TE0+[o for o in OB0 if o[1] != 338 or niveau != 3]+PX0]+M0, 4000, None), (random.Random(6), [q[1:] for q in TE+OB+PX]+M0, 1500, parti)):      # la même herbe à chaque niveau ; un peu plus là où rien n'est encore bâti
        for _ in range(n_ if ou is None or ou else 0):
            x, y = round(r.uniform(150, 1180)), round(r.uniform(440, 980)); k = r.randint(0, 40)
            if not (c.C.route[1][gy+y, gx+x] == 0 and not c.C.route[1][gy+y-30:gy+y+14:6, gx+x-28:gx+x+29:7].any()) or any(abs(x-a) < 84 and -70 < y-b_ < 26 for a, b_ in V) or any(abs(x-a) < 80 and -24 < y-b_ < 24 for a, b_, *_ in P) or any((x-a)**2+((y-b_)*1.3)**2 < 40**2 for a, b_ in HE) or y < Y0+16 or ou and not any(abs(x-a) < 90 and abs(y-b_) < 80 for a, b_ in ou): continue
            HE.append((x, y)); q = r.random()
            if q < .3: at(y, lambda im, x=x, y=y, k=k: CU.fougere(im, gx+x, gy+y, k))
            elif q < .42: at(y, lambda im, x=x, y=y, k=k: CU.champignon(im, gx+x, gy+y, k % 3))
            elif q < .47: met(K.branche(k % 3), x, y)
            else: at(y, lambda im, x=x, y=y, k=k: M.herbe(im, gx+x, gy+y, k, SO.CODE['noire']))
    homme(566, 452, 'bandit', 'S'); homme(710, 452, 'bandit', 'S'); homme(745, 466, 'chef de bande', 'S'); homme(684, 700, 'bandit', 'E'); homme(930, 230, 'bandit', 'N'); moyen and (homme(752, 706, 'bandit', 'O'), homme(640, 1010, 'bandit', 'S')); bas_ and homme(round((B_[0]+B_[2])/2)+70, bas(B_, 34, 784)-13, 'bandit', 'S', 945.5)
    return c.rend()
if __name__ == '__main__': globals()[sys.argv[1]](*(map(float, sys.argv[3:]) if len(sys.argv) != 4 else ()), **({'niveau': int(sys.argv[3])} if len(sys.argv) == 4 else {})).convert('RGB').save(sys.argv[2])
