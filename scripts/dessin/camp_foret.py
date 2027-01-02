"""Trois directions pour le camp de la forêt noire (janvier 2027), en esquisse à taille réelle. Rien n'est sur la carte.
a : le village perché (cinq arbres, cinq cabanes, des ponts de corde) ; b : l'arbre-mère (un seul arbre, les cabanes étagées autour) ; c : le géant couché (un arbre énorme tombé, le camp creusé dedans et posé dessus).
d : son mélange (2/1) : les cabanes perchées de a, le chef et son trésor dans un gros tronc tombé comme c, des tentes de bric et de broc au milieu, un fond bien rempli.
Repris : les arbres noirs (`arbres`, 8A à 8F), les rondins du repaire, le toit de planches, portes et fenêtres, l'échafaudage de perches, la vasque, les souches, le lin, les caisses, la marque à la hache.
python3 camp_foret.py a|b|c <png>"""
import sys; sys.dont_write_bytecode = True
import functools, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import arbres as A, copies as K, dehors as DH, denrees as DE, facades as FA, village as VI, sols as SO, meubles as ME, marques as MQ, combattants as CB, guet as GU, marche as MA
from taverne_chene import galerie_bois, poutre_xz, lampion
import decor      # il ajoute ses pièces à `village.BATIMENTS`
from village import rondin, buche, pave, groupe, CHENE, FONCE
N = (0, 0, 0, 255); CORDE = A.gam('4a3820 7a6034 b09054 d8bc80 f0dcac'); BOIS = A.gam('2e180a 5a3416 7e4c22 a26c36 c49458')
LARGE, HAUT = 1120, 800
OR_ = DH.OR_; rgb, mets, grille, rect, autour = DH.rgb, DH.mets, DH.grille, DH.rect, DH.autour
def cadre(w, h, cx, sol):
    """les outils des arbres, sur une toile à la bonne taille"""
    def deco(f):
        @functools.wraps(f)
        def g(*a, **k):
            v = A.W, A.H, A.CX, A.SOL; A.W, A.H, A.CX, A.SOL = w, h, cx, sol
            try: return f(*a, **k)
            finally: A.W, A.H, A.CX, A.SOL = v
        return g
    return deco
au = lambda L: [(A.CX+q[0], A.SOL-q[1])+tuple(q[2:]) for q in L]
def souder(im, x, y, q): i, ox, oy = q[:3]; x, y = round(x-ox), round(y-oy); im.alpha_composite(i, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
@functools.lru_cache(None)
def cabane(l=78, porte=-14, avance=14, garde=True, toit=1.):
    """une cabane de rondins sur son plancher : (0, 0) = le milieu du devant, au ras du plancher"""
    w, h, D = l//2, 33, 34; L = [pave(-w, w, -D, -3, 0, h, FONCE, g=groupe())]+[rondin(-w-3, w+3, -3, 3.4+6.6*k, 3.7, CHENE, 'bois', g=groupe(), graine=k*3+l, lame=9, dt=-1) for k in range(5)]+[buche(a, 3.4+6.6*k, 3.3, -6, 1.4, CHENE, g=groupe()) for k in range(5) for a in (-w+3, w-3)]
    L += FA.usage('recolte')(FA.toit)(-w, w, D, h, 'plaines', p=toit, dx=6, stade=1)
    haut = lambda P: [dict(k, y0=k['y0']+1.4, y1=k['y1']+1.4) for k in P]
    L += haut(FA.porte(porte, h=28, w=16))+haut(FA.fenetre(porte+(32 if porte < 0 else -32), 11, h=14, volets=False))
    L += galerie_bois(-w-avance, w+avance, -2, 0, 15) if garde else []
    return VI.rends(L, 2*w+90, 190, bas=40)
def planche_(im, x, y, l, h, t):
    """une planche vue du dessus, debout : un trait noir autour, le jour à droite"""
    for i in range(l):
        for j in range(h): GU.pt(im, x+i, y+j, N if i in (0, l-1) or j in (0, h-1) else BOIS[min(4, t+1) if i == l-2 else t])
def pont(im, x0, y0, x1, y1, creux=16, h=17, g=0):
    """un pont de corde : la même planche copiée, chacune à sa hauteur ; quatre cordes qui pendent"""
    r = random.Random(g); n = abs(x1-x0); f = lambda u: y0+(y1-y0)*u+creux*4*u*(1-u); pas = 6
    def corde(dy, c=1.25):
        for x in range(n+1):
            u = x/n; y = round(f(u)+dy+c*5*4*u*(1-u))
            for j, k in ((-1, N), (0, CORDE[3]), (1, CORDE[1] if x % 4 < 2 else CORDE[2]), (2, N)): GU.pt(im, x0+x, y+j, k)
    def pend(dy, bas):
        for x in range(12, n-6, 24):
            u = x/n; a, b = round(f(u)+dy+6.25*4*u*(1-u))+2, round(f(u)+bas)
            for y in range(a, b): [GU.pt(im, x0+x+i, y, k) for i, k in ((-1, N), (0, CORDE[2]), (1, N))]
    corde(-22); pend(-22, 1)
    for k in range(n//pas+1): x = k*pas; planche_(im, x0+x, round(f(min(1, x/n)))+r.choice((0, 0, 1)), pas+1, h, r.choice((2, 2, 3, 3, 1)))
    corde(h-22); pend(h-22, h-1)
def echelle(im, x, y, h):
    """l'échelle de corde : des barreaux de bois, un peu inégaux"""
    for s in (-7, 7):
        for z in range(h): [GU.pt(im, x+s+i+round(np.sin(z*.05)), y-z, c) for i, c in ((-1, N), (0, CORDE[3 if z % 4 else 1]), (1, CORDE[2]), (2, N))]
    for z in range(6, h-2, 9): GU.planche(im, x-10+round(np.sin(z*.05)), x+11+round(np.sin(z*.05)), y-z, 5, 3, z)
def hisse(im, x, y0, y1):
    """le butin qu'on monte : une corde, une poulie de la réserve (l'échafaudage), une caisse"""
    for y in range(y0, y1): [GU.pt(im, x+i, y, c) for i, c in ((-1, N), (0, CORDE[3 if y % 4 else 1]), (1, N))]
    q = coupe(ME.rends(ME.caisse(0, 0, 'pierre'), (170, 130, 85, 105))); im.alpha_composite(q, (x-q.width//2, y1-2))
def coupe(im): return im.crop(im.getbbox())
T_ = A.MORT
@functools.lru_cache(None)
@cadre(430, 470, 215, 440)
def arbre(z=112, l=78, porte=-14, g=1, m=1, garde=True):
    """un grand arbre noir qui porte sa cabane dans sa fourche"""
    c = A.courbe; f = lambda L: [(m*q[0],)+tuple(q[1:]) for q in L]; im = A.neuve(66, 14); w = l/2+14
    F0 = [(-w*.9, z+92, 34, 17), (w*.9, z+94, 34, 17), (-w*.3, z+104, 38, 18), (w*.35, z+108, 38, 18)]; A.garnit(im, A.feuillage(im, au(F0), [A.NUIT[0]]*3+[A.NUIT[1]], 'ronde', 3+g), A.NUIT)
    T = [f(c((0, 0, 27), (-4, 24, 22), (2, 62, 19.5), (-2, z-4, 18), (3, z+50, 13), (-2, z+108, 7))), f(c((-8, z-46, 13), (-36, z-24, 11), (-w-6, z+8, 8.5), (-w-12, z+52, 6), (-w+4, z+100, 3))), f(c((9, z-40, 13), (38, z-20, 11), (w+5, z+10, 8.5), (w+12, z+56, 6), (w-6, z+104, 3)))]
    t = A.bois(im, [au(q) for q in T[1:]+T[:1]], T_, 90, 5+g)
    for q in (A.racine(-66, 34, 14), A.racine(64, 34, 14, -4), A.racine(-36, 18, 8, -11), c((4, 20, 9), (8, 5, 7), (15, -13, 2.4))): t.update(A.bois(im, [au(f(q))], T_, 4, 5, 0, t))
    souder(im, A.CX, A.SOL-z, cabane(l, porte*m, garde=garde))
    F = [(-w-14, z+92, 34, 17), (w+14, z+94, 34, 17), (-w+18, z+112, 40, 19), (w-16, z+114, 40, 19), (0, z+124, 46, 21), (-w-26, z+70, 24, 12), (w+26, z+72, 24, 12), (-30, z+142, 36, 17), (28, z+146, 36, 17)]
    A.feuillage(im, au(F), A.NUIT, 'ronde', 9+g, (3, 2), 1., 3, t); A.allege(im); return im, A.CX, A.SOL
def ombre_(l, h=.3):
    """l'ombre d'un grand arbre, au sol"""
    o = Image.new('RGBA', (2*l+40, int(2*l*h)+20)); a = np.array(o); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; a[((X-l-10)/l)**2+((Y-l*h-10)/(l*h))**2 <= 1+.06*np.sin(X*.25)] = (0, 0, 0, 90); return Image.fromarray(a), l+20, int(l*h)+10
class Scene:
    def __init__(s, carte):
        s.im = carte; s.L = []; s.sol = []
    def met(s, q, x, y, rang=None): s.L.append((y if rang is None else rang, len(s.L), lambda im: souder(im, x, y, q)))
    def fait(s, rang, f): s.L.append((rang, len(s.L), f))
    def nu(s, i, x, y): i = coupe(i); s.met((i, i.width//2, i.height-2), x, y)
    def homme(s, x, y, r='bandit', vue='S', rang=None, **k): s.met((gens(r, vue), 16, 36), x, y, rang)
    def bois(s, trous, g=4, n=420):
        """la forêt autour : serrée au bord, puis de jeunes arbres, puis des souches et des buissons, puis plus rien ; `trous` dit à quel point un endroit est ouvert"""
        r = random.Random(g); P = []
        for _ in range(n*6):
            x, y = r.uniform(-30, LARGE+30), r.uniform(20, HAUT+70); o = trous(x, y)
            if o > 1 or o > .3 and r.random() < (o-.3)*1.15: continue
            e = 50 if o < .6 else 42
            if any((x-a)**2+((y-b)*1.3)**2 < (e+f)**2/4 for a, b, f in P): continue
            P.append((x, y, e))
            if o < .6: q = A.quel(r.choice(('8A', '8A', '8B', '8B', '8F', '8C', '8E', '8D'))); s.met((ombre_(30)), x, y, 0); s.met((q, 56, 116), x, y)
            elif o < .84 and r.random() < .7: q = VI.BATIMENTS['buisson'](1, 'hors', 1); s.met(q, x, y) if r.random() < .75 else s.met(K.souche(r.randrange(3)), x, y)
            elif r.random() < .5: s.met(r.choice((K.souche, K.branche))(r.randrange(3)), x, y)
    def rend(s):
        for _, _, f in sorted(s.L, key=lambda q: q[:2]): f(s.im)
        return s.im
@functools.lru_cache(None)
def gens(role, vue):
    q = CB.bandit(role, 'bande_foret', vue, 0); q = q[0] if isinstance(q, tuple) else q; return q if isinstance(q, Image.Image) else Image.fromarray(q)
def terrain(clair, coeur, sentiers):
    """la terre de la forêt noire, qui s'éclaircit vers le milieu"""
    w, h = LARGE//16+1, HAUT//16+1; c, zone, trait = SO.peint_carte(w, h, 'noire'); ov = lambda x, y, a, b: [(x/16+a/16*np.cos(t)*(1+.09*np.sin(3*t+1)), y/16+b/16*np.sin(t)*(1+.08*np.sin(2*t))) for t in np.linspace(0, 6.28, 50)]
    zone('bois', ov(*clair)); zone('herbe', ov(*coeur)); [trait('sentier', [(a/16, b/16) for a, b in P], 3) for P in sentiers]
    return SO.terrain(np.array(c)).crop((0, 0, LARGE, HAUT)).convert('RGBA')
ouvert = lambda x, y, c: 2/(1+2.718**(3.2*(((x-c[0])/c[2])**2+((y-c[1])/c[3])**2)**.5-3.2))      # 2 au milieu, 1 au bord, 0 loin
def vie(s, x, y, bu=(-190, 6), ch=(232, 6)):
    """le cœur du camp : la vasque, la table de billots, le butin, le lin qui sèche"""
    s.met(K.feu(), x, y); s.met(DE.piece('lin'), x-98, y+8); s.nu(ME.rends(ME.coffre(0, 0, 1), (170, 130, 85, 105)), x+84, y-10); s.nu(ME.rends(ME.coffre(0, 0), (170, 130, 85, 105)), x+118, y-4); s.nu(ME.rends(ME.tonneau(0, 0), (170, 130, 85, 105)), x+148, y-12)
    s.nu(DE.piece('bois')[0] if isinstance(DE.piece('bois'), tuple) else DE.piece('bois'), x+bu[0], y+bu[1]); s.met(MA.charrette() if hasattr(MA, 'charrette') else DE.piece('chariot'), x+ch[0], y+ch[1])
    s.met(K.souche(1), x-44, y+30); s.met(K.souche(0), x+46, y+34)
def a():
    s = Scene(terrain((560, 470, 470, 300), (560, 500, 230, 130), [[(560, 860), (566, 640), (560, 520)], [(560, 520), (300, 480), (-20, 560)], [(560, 520), (820, 500), (1140, 420)]]))
    P = [(560, 385, 112, 92, -16, 1, 1), (205, 455, 104, 74, -13, 2, 1), (915, 455, 104, 74, -13, 3, -1), (330, 735, 100, 74, -13, 4, 1), (790, 735, 100, 74, -13, 5, -1)]
    trous = lambda x, y: max([ouvert(x, y, (560, 520, 300, 190))]+[1.3 for X, Y, *_ in P if abs(x-X) < 122 and -40 < y-Y < 105]+[1.2 for X in (560,) if abs(x-X) < 95 and y > 560])
    s.bois(trous)
    for X, Y, z, l, p, g, m in P: s.met(ombre_(74), X, Y+4, 1); s.met(arbre(z, l, p, g, m), X, Y)
    bord = lambda k, c: (P[k][0]+c*(P[k][3]//2+12), P[k][1]-P[k][2]-1)
    s.fait(385.5, lambda im: im.alpha_composite(MQ.sur('foret')[0], (552, 322)))
    for a_, b_, r, cr in ((1, 0, 456, 18), (0, 2, 456, 18), (3, 4, 736, 34)): x0, y0 = bord(a_, 1); x1, y1 = bord(b_, -1); s.fait(r, lambda im, q=(x0, y0, x1, y1, cr): pont(im, *q))
    s.fait(737, lambda im: echelle(im, 790-36, 738, 104)); s.fait(386, lambda im: echelle(im, 560+44, 388, 116))
    s.fait(456, lambda im: hisse(im, 205+46, 352, 420))
    vie(s, 560, 520, (-205, -62), (196, -78)); s.homme(520, 500, 'chef de bande', 'E'); s.homme(604, 510, 'bandit', 'O'); s.homme(590, 745, 'bandit', 'N'); s.homme(444, 462, 'bandit', 'S')
    return s.rend()
@cadre(820, 760, 410, 700)
def mere():
    """l'arbre-mère : un tronc large comme une maison, trois étages de branches, une cabane sur chacune"""
    c = A.courbe; im = A.neuve(150, 30); C = [(-205, 128, 78, 13), (205, 150, 78, -13), (-128, 262, 74, 13), (136, 284, 74, -13), (0, 392, 92, -16)]
    F0 = [(-210, 330, 44, 21), (210, 345, 44, 21), (-150, 400, 46, 22), (150, 410, 46, 22), (-90, 440, 46, 22), (90, 446, 46, 22), (0, 470, 50, 22), (-250, 270, 36, 18), (252, 290, 36, 18), (-50, 420, 44, 20), (50, 424, 44, 20), (-180, 365, 44, 20), (184, 376, 44, 20), (-120, 372, 40, 18), (120, 380, 40, 18)]; A.garnit(im, A.feuillage(im, au(F0), [A.NUIT[0]]*3+[A.NUIT[1]], 'ronde', 3), A.NUIT)
    T = [c((0, 0, 66), (-5, 40, 56), (2, 110, 49), (-3, 200, 42), (3, 300, 32), (0, 392, 24), (2, 470, 10)), c((-24, 50, 28), (-90, 84, 21), (-170, 112, 17), (-246, 136, 13), (-274, 200, 8), (-262, 262, 4)), c((26, 72, 28), (92, 108, 21), (172, 136, 17), (246, 160, 13), (276, 220, 8), (262, 280, 4)), c((-18, 190, 24), (-66, 226, 18), (-128, 250, 15), (-184, 280, 10), (-204, 350, 5)), c((18, 212, 24), (70, 248, 18), (136, 272, 15), (190, 300, 10), (210, 366, 5)), c((-10, 320, 17), (-52, 370, 12), (-72, 440, 5)), c((12, 330, 17), (56, 378, 12), (74, 446, 5))]
    t = A.bois(im, [au(q) for q in T[1:]+T[:1]], T_, 210, 5)
    for q in (A.racine(-150, 62, 26, 2), A.racine(146, 62, 26, 2), A.racine(-100, 36, 17, -14), A.racine(98, 36, 17, -14)): t.update(A.bois(im, [au(q)], T_, 9, 5, 0, t))
    # le creux : on entre dans le tronc
    q = VI.rends(FA.porte(0, w=24, h=38, stade=1), 90, 90); souder(im, 410, 700-3, q)
    for z, l in ((128, 76), (262, 62)): souder(im, 410, 700-z, VI.rends(galerie_bois(-l, l, -2, 0, 15), 220, 90, bas=40))
    echelle(im, 410+38, 700-128+14, 134); echelle(im, 410-34, 700-262+14, 130); echelle(im, 410-58, 700, 118)
    for x, z, l, p in C: souder(im, 410+x, 700-z, cabane(l, p))
    pont(im, 410-205+51, 700-128, 410-76, 700-128, 5, g=2); pont(im, 410+76, 700-128, 410+205-51, 700-150, 5, g=3)
    F = [(-284, 236, 34, 16), (-262, 262, 40, 18), (-226, 250, 30, 14), (-284, 284, 30, 15), (-228, 320, 34, 16), (286, 254, 34, 16), (262, 282, 40, 18), (226, 270, 30, 14), (284, 306, 30, 15), (232, 338, 34, 16), (-190, 346, 36, 16), (196, 364, 36, 16), (-212, 372, 42, 20), (-168, 398, 44, 21), (212, 388, 42, 20), (170, 414, 44, 21), (-116, 440, 46, 22), (118, 450, 46, 22), (-64, 478, 46, 22), (66, 482, 46, 22), (0, 500, 52, 23), (-32, 520, 42, 18), (34, 522, 42, 18), (-292, 212, 24, 12), (294, 232, 24, 12), (-240, 346, 28, 14), (240, 362, 28, 14)]
    A.feuillage(im, au(F), A.NUIT, 'ronde', 11, (3, 2), 1., 3, t); A.allege(im); q = MQ.sur('foret'); im.alpha_composite(q[0], (410-q[1], 700-76)); return im, 410, 700
def b():
    s = Scene(terrain((560, 560, 470, 290), (560, 640, 270, 120), [[(560, 860), (560, 720), (560, 640)], [(560, 690), (300, 660), (-20, 700)], [(560, 690), (820, 670), (1140, 620)]])); X, Y = 560, 632
    s.bois(lambda x, y: max(ouvert(x, y, (560, 650, 330, 170)), 1.3*(abs(x-X) < 210 and -60 < y-Y < 130), .9*(abs(x-X) < 330 and -130 < y-Y < 60), 1.2*(abs(x-X) < 85 and y > Y)))
    s.met(ombre_(215, .17), X, Y+6, 1); s.met(mere(), X, Y)
    vie(s, 560, 690); s.homme(520, 672, 'chef de bande', 'E'); s.homme(604, 680, 'bandit', 'O'); s.homme(590, 765, 'bandit', 'N'); s.homme(286, 694, 'bandit', 'S')
    return s.rend()
@cadre(960, 620, 480, 560)
def couche():
    """le géant couché : tombé il y a longtemps, sa souche arrachée à gauche, cassé à droite ; deux rejets ont poussé dessus"""
    c = A.courbe; im = A.neuve(1, 1); im.paste((0, 0, 0, 0), (0, 0, 960, 620)); R = 64; t = {}
    B = [[(-236, 104, 15), (-250, 150, 13), (-262, 200, 10), (-236, 262, 7), (-250, 320, 3)], [(-256, 190, 8), (-300, 236, 6), (-306, 290, 3)], [(284, 96, 16), (292, 130, 14), (300, 190, 11), (276, 256, 8), (290, 322, 3)], [(298, 184, 8), (338, 226, 6), (350, 280, 3)], [(20, 96, 13), (18, 130, 12), (14, 186, 9), (26, 250, 6), (16, 300, 3)]]
    t.update(A.bois(im, [au(c(*q)) for q in B], T_, 34, 5))
    G = c((-350, 76, 84), (-318, 72, 74), (-240, 66, 66), (-120, 66, 63), (-10, 61, 60), (90, 65, 63), (200, 60, 57), (300, 62, 58), (372, 60, 55)); tr = A.bois(im, [au(G)], T_, 0, 5); t.update(tr); px = im.load()
    P, J = SO.cel(5, 46, .17, True); P2, J2 = SO.cel(9, 46, .17, True)      # l'écorce : de longues plaques couchées, un ton chacune, le joint sombre entre elles
    for (x, y), (d, _) in tr.items():
        if not (0 <= x < 960 and 0 <= y < 620) or abs(d) > .95: continue
        v, j = P[y % 256, x % 256], J[y % 256, x % 256]; k = 0 if d < -.62 else 1 if d < -.05 else 2 if d < .66 else 3; k = min(3, max(0, k+(v > .5)-(v < -.55))); px[x, y] = T_[max(0, k-1)] if j < 1.5 else T_[k]
    for u, v, l in ((-286, 92, 13), (74, 74, 11), (250, 84, 9), (-104, 88, 8)):      # des nœuds : un anneau d'écorce autour d'un creux
        for y in range(-l, l+1):
            for x in range(-l-3, l+4):
                d = (x/(l+2))**2+(y/l)**2
                if d <= 1: px[480+u+x, 560-v+y] = T_[3 if x+abs(y)*.4 > 2 and y < l*.4 else 2 if x > -4 else 1] if d > .42 else N if d > .3 else T_[0]
    for a_, l, w in ((234, 84, 10), (66, 112, 11), (88, 138, 13), (109, 148, 14), (194, 112, 13), (214, 96, 11), (130, 144, 15), (173, 114, 14), (151, 124, 16)):      # les racines arrachées, en éventail, autour du pied
        r = np.radians(a_); o = np.radians(a_+90); k = lambda u, d, w: (-338+np.cos(r)*u+np.cos(o)*d, max(3, 80+np.sin(r)*u+np.sin(o)*d), w); q = au(c(k(0, 0, w*1.9), k(l*.35, 5, w*1.25), k(l*.68, -8, w*.72), k(l, 6, 1.6), n=5)); t.update(A.bois(im, [q], T_, 7, 5))
    O = {}      # la motte : le pied de l'arbre, d'où partent les racines
    for y in range(-58, 59):
        for x in range(-34, 35):
            d = (x/(31+2*np.sin(y*.3)))**2+(y/(54+2*np.sin(x*.4)))**2
            if d <= 1: O[(480-338+x, 560-80+y)] = (x, y, d)
    px = im.load()
    for (u, v), (x, y, d) in O.items(): k = 1+(x/31-y/54 > .1)+(x/31-y/54 > .8); px[u, v] = N if d > .93 else T_[k] if J2[(u*2) % 256, (v*2) % 256] > 3 else T_[max(0, k-1)]
    ex, ey = 480+372, 560-60      # le bout cassé : le bois clair, puis la nuit
    for y in range(ey-57, ey+58):
        for x in range(ex-26, ex+40):
            d = ((x-ex)/24)**2+((y-ey)/55)**2
            if d <= 1: px[x, y] = N if d > .9 else A.gam('5a3c28 8c6444 bc9468')[2 if x > ex+4 and y < ey+20 else 1] if d > .55 else N if d > .47 else A.gam('0e0a14 1c1424')[1 if y > ey+24 else 0]
    # dedans : des portes et des fenêtres dans le flanc ; dessus : deux cabanes, une galerie, le guet
    for x, k in ((-130, 0), (-26, 1), (176, 0)):
        souder(im, 480+x, 560-4, VI.rends(FA.porte(0, w=20, h=34, stade=1), 90, 90)); souder(im, 480+x+44, 560-4, VI.rends(FA.fenetre(0, 24, h=16, stade=1, forme='ronde', volets=False), 90, 90))
    for x, l, p in ((-130, 92, -16), (168, 78, 13)): souder(im, 480+x, 560-126, cabane(l, p, avance=26))
    pont(im, 480-130+72, 560-126, 480+168-65, 560-126, 4, g=4); echelle(im, 480+66, 560, 130); echelle(im, 480-130-54, 560, 130)
    F = [(-250, 330, 40, 19), (-286, 306, 36, 18), (-214, 300, 36, 17), (-310, 282, 28, 14), (-250, 296, 36, 16), (290, 330, 40, 19), (326, 304, 36, 18), (256, 298, 34, 16), (354, 280, 28, 14), (296, 296, 36, 16), (16, 306, 38, 18), (-16, 284, 30, 14), (46, 282, 32, 15)]
    A.feuillage(im, au([(-58, 122, 20, 6), (-36, 118, 15, 5), (96, 124, 16, 5), (262, 117, 22, 6), (330, 114, 20, 5), (-252, 130, 24, 7)]), A.PIN, 'petite', 5); A.feuillage(im, au(F), A.NUIT, 'ronde', 7, (3, 2), 1., 3, t); q = MQ.sur('foret'); im.alpha_composite(q[0], (480-26-q[1], 560-66)); return im, 480, 560
def c():
    s = Scene(terrain((560, 540, 500, 280), (560, 620, 350, 110), [[(560, 860), (560, 720), (560, 620)], [(560, 660), (260, 660), (-20, 700)], [(560, 660), (860, 640), (1140, 600)]])); X, Y = 560, 560
    s.bois(lambda x, y: max(ouvert(x, y, (560, 600, 420, 190)), 1.3*(-480 < x-X < 440 and -70 < y-Y < 100), 1.2*(abs(x-X) < 85 and y > Y)))
    s.met(ombre_(400, .07), X-14, Y+2, 1); s.met(couche(), X, Y)
    vie(s, 560, 640); s.homme(520, 620, 'chef de bande', 'E'); s.homme(604, 630, 'bandit', 'O'); s.homme(590, 735, 'bandit', 'N'); s.homme(276, 644, 'bandit', 'S')
    return s.rend()
# ─── d : le mélange demandé le 2/1 ───
TENTES = {'plaines': (FA.PAYS['plaines']['tissu'], MA.LAINE), 'montagnes': (FA.PAYS['montagnes']['tissu'], MA.LAINE), 'port': (FA.PAYS['port']['tissu'], MA.LAINE), 'toile': (A.gam('5a4630 86694a ae9068 cdb188 e6d2a8'), A.gam('4a3a28 745a3e 98795a b89a74 d4ba92'))}
def base_ferme(a_): import base as BS; q = DH.referme(a_).astype(np.uint8); r = BS.affine(q); return q if r is None else r
@functools.lru_cache(None)
def tente(pays='plaines', l=47, h=58, p=30, dx=5, g=1, marque=False):
    """une tente de bric et de broc : l'étoffe d'un étal volé (ses bandes, son ombre par bande), jetée sur des perches liées ; l'entrée ouverte vers nous, le faîte part vers le fond, un peu de travers ; des pièces cousues"""
    W_, H_, cx, y0 = 190, 150, 95, 128; a_ = np.zeros((H_, W_, 4), int); Y, X = grille(a_); T, U = TENTES[pays]; ax = cx+dx; top = y0-h; r = random.Random(g)
    demi = np.where(X > ax, l-dx, l+dx); f = np.abs(X-ax)/demi; front = top+f*h+4*np.sin(np.clip(f, 0, 1)*3.14)      # la toile pend un peu entre le faîte et le sol
    def perche(x0, y0_, x1, y1_):
        n = int(max(abs(x1-x0), abs(y1_-y0_))); m = np.zeros(X.shape, bool)
        for k in range(n+1): u, v = x0+(x1-x0)*k/n, y0_+(y1_-y0_)*k/n; m |= (np.abs(X-u) <= 1.6) & (np.abs(Y-v) <= 1.2)
        mets(a_, m, BOIS, np.where(np.roll(m, -1, 1), np.where(np.roll(m, 1, 1), 2, 1), 4))
    perche(ax+dx*.4-9, top-p-13, ax+6, top-p+6); perche(ax+dx*.4+9, top-p-13, ax-4, top-p+6)      # les perches du fond
    t = front-Y; fx = 1+t/p*.05; f2 = np.abs(X-ax)/(demi*fx); dos = (f2 <= 1) & (t > 0) & (t <= p+1.6*np.sin(X*.35+g)); b = np.floor(t/8.5).astype(int); v = t/8.5-b; cote = X > ax
    k = np.where(cote, 3, 2)+np.where(v > .78, np.where(cote, 1, 0), 0)-(v < .2)-((f > .8) & (v < .55))      # chaque bande se gonfle : creux d'un côté, jour de l'autre
    k = np.where(f < .05, 4, k); a_[autour(dos) & ~dos] = (0, 0, 0, 255); mets(a_, dos & (b % 2 == 0), T, k, False); mets(a_, dos & (b % 2 == 1), U, k, False)
    for u, w in ((-l*.5, 13), (l*.5, 15)) if g % 2 else ((-l*.52, 15),):      # une pièce cousue, d'une autre étoffe
        q = (np.abs(X-cx-u) <= w/2) & (np.abs(t-p*.5) <= 7); q &= dos; Q = TENTES['toile' if pays != 'toile' else 'montagnes'][0]; mets(a_, q, Q, np.where(X > cx+u, 3, 2), False); e = q & autour(~q); a_[e & ((X+Y) % 4 < 2), :3] = rgb(U)[4]; a_[e & ((X+Y) % 4 >= 2), :3] = rgb(Q)[0]
    dev = (f <= 1) & (Y >= front) & (Y <= y0); a_[autour(dev) & ~dev] = (0, 0, 0, 255); pli = np.round(np.sin(X*.5+Y*.06)*1.2).astype(int); mets(a_, dev, U if pays != 'toile' else T, np.where(X > ax, 2, 1)+(pli > 0), False); a_[dev & (Y-front < 2.2), :3] = rgb(T)[3]
    o = np.abs(X-ax+1)-(.5+(Y-top-9)*.40) <= 0; o &= (Y > top+9) & (Y <= y0); mets(a_, o, A.gam('120c0c 1e1512 2e2018 4a3424'), np.where(Y > y0-5, 3, np.where(Y > y0-9, 2, np.where(X > ax+6, 1, 0))), False)
    c_ = o & (np.abs(X-ax) <= 9) & (Y > y0-19) & (Y <= y0-3); mets(a_, c_, DH.COUVERTURES['rouge'][0], np.where((Y-y0) % 6 == 0, 4, 2), False) if c_.any() else None
    for s_ in (-1, 1):      # un pan rabattu de chaque côté, noué
        m = (np.abs(X-(ax-1+s_*(.5+(Y-top-9)*.40))) <= 2.6) & (Y > top+14) & (Y <= y0); mets(a_, m, T, np.where(X*s_ > (ax+s_*((Y-top-9)*.40))*s_, 2, 3))
    perche(ax-15, top-17, ax+2, top+3); perche(ax+14, top-18, ax-2, top+3); DH.ligature(a_, ax, top-2, 4, 3)
    for s_ in (-1, 1):      # les tendeurs, les piquets
        x1 = cx+s_*(l+17); x0 = ax+s_*demi[0, int(ax+s_*3)]*.62; z0 = top+h*.62
        for i in range(60):
            u, v_ = round(x0+(x1-x0)*i/59), round(z0+(y0-3-z0)*i/59)
            if a_[v_, u, 3] == 0 or i > 20: a_[v_, u] = (*CORDE[3][:3], 255); a_[v_+1, u] = (0, 0, 0, 255) if a_[v_+1, u, 3] == 0 else a_[v_+1, u]
        mets(a_, rect(a_, x1-1, y0-6, x1+1, y0+1), BOIS, np.where(X > x1, 4, 2))
    if marque: q = Image.fromarray(a_.astype(np.uint8)); w = MQ.marque(np.array(q), int(cx+l*.46), int(y0-h*.62-p*.15), 'foret'); a_ = np.array(w).astype(int)
    b_ = base_ferme(a_); a_ = np.array(b_).astype(int)
    DH.sol(a_, rect(a_, cx-l-7, y0-7, cx+l, y0+3)); return DH.fini(a_, cx, y0)
@functools.lru_cache(None)
@cadre(960, 620, 480, 560)
def tronc_du_chef():
    """la base du chef : un gros morceau de tronc tombé, éventré par-devant ; dedans, le trésor ; dessus, le poste de guet où arrivent deux ponts"""
    c = A.courbe; im = A.neuve(1, 1); im.paste((0, 0, 0, 0), (0, 0, 960, 620)); t = {}
    for q in ([(196, 96, 15), (206, 142, 12), (192, 196, 8), (204, 236, 4)], [(200, 150, 8), (232, 184, 6), (240, 220, 3)], [(-196, 96, 13), (-206, 140, 10), (-190, 186, 7), (-198, 226, 3)]): t.update(A.bois(im, [au(c(*q))], T_, 12, 5))
    G = c((-262, 78, 86), (-232, 74, 76), (-160, 69, 69), (-60, 66, 65), (50, 67, 66), (150, 64, 62), (262, 63, 61)); tr = A.bois(im, [au(G)], T_, 0, 5); t.update(tr); px = im.load()
    P, J = SO.cel(5, 46, .17, True)
    for (x, y), (d, _) in tr.items():
        if not (0 <= x < 960 and 0 <= y < 620) or abs(d) > .95: continue
        v, j = P[y % 256, x % 256], J[y % 256, x % 256]; k = 0 if d < -.62 else 1 if d < -.05 else 2 if d < .66 else 3; k = min(3, max(0, k+(v > .5)-(v < -.55))); px[x, y] = T_[max(0, k-1)] if j < 1.5 else T_[k]
    for a_, l, w in ((234, 84, 10), (66, 112, 11), (88, 138, 13), (109, 148, 14), (194, 112, 13), (214, 96, 11), (130, 144, 15), (173, 114, 14), (151, 124, 16)):
        r = np.radians(a_); o = np.radians(a_+90); k = lambda u, d, w: (-250+np.cos(r)*u+np.cos(o)*d, max(3, 82+np.sin(r)*u+np.sin(o)*d), w); t.update(A.bois(im, [au(c(k(0, 0, w*1.9), k(l*.35, 5, w*1.25), k(l*.68, -8, w*.72), k(l, 6, 1.6), n=5))], T_, 7, 5))
    px = im.load(); J2 = SO.cel(9, 46, .17, True)[1]
    for y in range(-58, 59):
        for x in range(-34, 35):
            d = (x/(31+2*np.sin(y*.3)))**2+(y/(54+2*np.sin(x*.4)))**2; u, v = 480-250+x, 560-82+y
            if d <= 1: k = 1+(x/31-y/54 > .1)+(x/31-y/54 > .8); px[u, v] = N if d > .93 else T_[k] if J2[(u*2) % 256, (v*2) % 256] > 3 else T_[max(0, k-1)]
    bout_casse(px, 480+262, 560-63, 62)
    a_ = np.array(im).astype(int); Y, X = grille(a_); cx, y0 = 480-10, 558; l, h = 104, 92; bord = 4*np.sin(X*.37)+3*np.sin(X*.9+1); e = ((X-cx)/(l+3*np.sin(Y*.5)))**2+((y0-Y)/(h+bord))**2      # la brèche : l'écorce arrachée, le bois clair, puis le creux
    o = (e <= 1) & (Y <= y0); i_ = (((X-cx)/(l-9))**2+((y0-Y)/(h-10+bord))**2 <= 1) & (Y <= y0); CL = A.gam('3a241c 5a3c28 8c6444 bc9468 dcb888'); mets(a_, o, CL, np.where(((X-cx)*.02+(y0-Y)*.03+np.sin(X*.8)*.25) > 1.4, 2, 3))
    DD = A.gam('140e14 1e141a 2c1e22 3e2a2a 543a30'); fond = y0-30; lame = (X-cx) % 17; k = np.where(Y > fond, 3+((Y-fond) % 9 != 0)*1, np.where(lame == 0, 0, np.where(lame < 3, 2, 1))); k = np.where((Y <= fond) & (np.abs(X-cx) < 46) & (lame > 0), k+1, k); k = np.where((Y > fond) & (Y < fond+4), 2, k); mets(a_, i_, DD, k)
    im = Image.fromarray(a_.astype(np.uint8)); M_ = lambda f: ME.rends(f, (170, 130, 85, 105)); pose_ = lambda q, x, y: im.alpha_composite(q, (x-85, y-105))
    pose_(M_(ME.coffre(0, 0, 1)), cx-58, y0-15); pose_(M_(ME.coffre(0, 0, 1)), cx+58, y0-15); pose_(M_(ME.coffre(0, 0)), cx+22, y0-21); pose_(M_(ME.tonneau(0, 0)), cx-24, y0-22)
    for x in (-58, 58): ME.colle_(im, cx+x, y0-27, ME.PIECES_OR)
    a_ = np.array(im).astype(int); DH.oeufs(a_, cx, y0-3, [(round((q-(n-1)/2)*7.4+1.4*np.sin(q*2.3+v)), -v*5+(q*5+v) % 2) for v, n in ((5, 2), (4, 4), (3, 6), (2, 8), (1, 9), (0, 11)) for q in range(n)]); im = Image.fromarray(a_.astype(np.uint8))      # le tas d'or, par terre
    lampion(im, cx, y0-h+6, y0-h+20)
    souder(im, 480+150, 560-8, VI.rends(FA.fenetre(0, 30, h=18, stade=1, forme='ronde', volets=False), 90, 90)); souder(im, 480-160, 560-8, VI.rends(FA.fenetre(0, 34, h=18, stade=1, forme='ronde', volets=False), 90, 90))
    souder(im, 480, 560-129, VI.rends(galerie_bois(-112, 112, -2, 0, 15), 300, 90, bas=40)); echelle(im, 480+128-22, 560, 134)
    im.alpha_composite(MQ.sur('foret')[0], (cx-10, y0-h-27))
    A.feuillage(im, au([(-150, 134, 22, 6), (-128, 130, 15, 5), (150, 125, 20, 6), (236, 121, 20, 5)]), A.PIN, 'petite', 5); A.feuillage(im, au([(196, 246, 38, 18), (226, 226, 34, 16), (166, 224, 34, 16), (250, 206, 26, 12), (196, 212, 32, 14), (-196, 234, 36, 17), (-224, 214, 32, 15), (-168, 212, 32, 15), (-196, 202, 28, 12)]), A.NUIT, 'ronde', 7, (3, 2), 1., 3, t); return im, 480, 560
def bout_casse(px, ex, ey, h):
    """le bout cassé : le bois clair, ses cernes, puis la nuit"""
    for y in range(ey-h, ey+h+1):
        for x in range(ex-26, ex+27):
            d = ((x-ex)/24)**2+((y-ey)/(h-1))**2
            if d <= 1: px[x, y] = N if d > .92 else A.gam('5a3c28 8c6444 bc9468')[2 if x > ex+4 and y < ey+20 else 1] if d > .76 else A.gam('5a3c28')[0] if d > .7 else A.gam('8c6444')[0] if d > .5 else N if d > .43 else A.gam('0e0a14 1c1424')[1 if y > ey+24 else 0]
def drapeau(im, x, y, l=30, h=34):
    """la marque de la bande, à la craie sur une peau pendue au pont"""
    a_ = np.zeros((h+12, l+8, 4), int); Y, X = grille(a_); m = (X >= 4) & (X <= l+3) & (Y >= 3) & (Y <= h+3*np.sin(X*.55)+(X % 9 < 4)*2); mets(a_, m, A.gam('2a1610 4a2a1a 6a3e26 8a5636'), np.where(Y < 6, 1, np.where(X > l-4, 3, 2)-(X < 9))); q = MQ.marque(a_.astype(np.uint8), (l+8)//2, 12, 'foret'); im.alpha_composite(Image.fromarray(np.array(q).astype(np.uint8)), (x-(l+8)//2, y))
def sous_bois(s, libre, g=7):
    """tout ce qui pousse et traîne entre les arbres : fougères, champignons, herbes hautes, pierres, bois mort"""
    import cueillette as CU, monde as M; r = random.Random(g); P = []
    for _ in range(5200):
        x, y = round(r.uniform(30, LARGE-30)), round(r.uniform(50, HAUT-16)); o = libre(x, y)
        if o < r.random() or any((x-a)**2+((y-b)*1.4)**2 < 23**2 for a, b in P): continue
        P.append((x, y)); u = r.random(); k = r.randint(0, 40); S_ = SO.CODE['noire']
        if u < .34: s.fait(y, lambda im, x=x, y=y, k=k: CU.fougere(im, x, y, k))
        elif u < .48: s.fait(y, lambda im, x=x, y=y, k=k: CU.champignon(im, x, y, k % 3))
        elif u < .74: s.fait(y, lambda im, x=x, y=y, k=k: M.herbe(im, x, y, k, S_))
        elif u < .84: s.met(M.amas((24, 30, 38)[k % 3], (9, 11, 14)[k % 3], k % 7, 'roche', .3), x, y)
        elif u < .91: s.met(VI.BATIMENTS['buisson'](1, 'hors', 1), x, y)
        elif u < .97: s.met(K.branche(k % 3), x, y)
        else: s.met(K.buche(k % 3), x, y)
def d():
    import monde as M
    global LARGE, HAUT
    LARGE, HAUT = 1280, 960; X0, Y0 = 640, 420
    s = Scene(terrain((640, 590, 540, 350), (640, 640, 300, 170), [[(640, 990), (646, 860), (628, 760), (640, 640)], [(640, 640), (470, 560), (240, 560), (90, 640), (-20, 630)], [(640, 640), (860, 560), (1060, 550), (1300, 470)], [(640, 640), (632, 520), (632, 430)], [(628, 760), (420, 800), (350, 860)], [(646, 790), (880, 800), (960, 860)]]))
    P = [(195, 560, 118, 84, -14, 2, 1), (1085, 560, 118, 84, -14, 3, -1), (318, 872, 102, 78, -13, 4, 1), (962, 872, 102, 78, -13, 5, -1)]
    def trous(x, y):
        o = 1.05*ouvert(x, y, (640, 620, 350, 230))
        for X, Y, *_ in P: o = max(o, 1.3*(abs(x-X) < 104 and -46 < y-Y < 78))
        return max(o, 1.3*(abs(x-X0) < 320 and -40 < y-Y0 < 120), 1.3*(abs(x-640) < 80 and y > 640))
    s.bois(trous, 11, 520)
    for X, Y, z, l, p, g, m in P: s.met(ombre_(78), X, Y+4, 1); s.met(arbre(z, l, p, g, m), X, Y)
    s.met(ombre_(300, .08), X0-10, Y0+2, 1); s.met(tronc_du_chef(), X0, Y0)
    bord = lambda k, c: (P[k][0]+c*(P[k][3]//2+12), P[k][1]-P[k][2]-1)
    for q, rang, cr, g in (((*bord(0, 1), X0-110, Y0-130), 562, 20, 1), ((X0+110, Y0-130, *bord(1, -1)), 562, 20, 2), ((*bord(2, 1), *bord(3, -1)), 874, 30, 3)): s.fait(rang, lambda im, q=q, cr=cr, g=g: pont(im, *q, cr, g=g))
    y = P[2][1]-P[2][2]
    dessous = lambda q, cr, x: round(q[1]+(q[3]-q[1])*(x-q[0])/(q[2]-q[0])+cr*4*(u := (x-q[0])/(q[2]-q[0]))*(1-u))+15      # le ras du pont : ce qui y pend le touche
    g_, d_, b_ = (*bord(0, 1), X0-110, Y0-130), (X0+110, Y0-130, *bord(1, -1)), (*bord(2, 1), *bord(3, -1))
    s.fait(875, lambda im: [drapeau(im, 640, dessous(b_, 30, 640)-2)]+[lampion(im, x, dessous(b_, 30, x), dessous(b_, 30, x)+16) for x in (500, 780)]); s.fait(563, lambda im: [lampion(im, x, dessous(q, 20, x), dessous(q, 20, x)+16) for q, x in ((g_, 320), (d_, 960))])
    for k, e, h in ((0, -34, 110), (1, 36, 110), (2, -32, 94), (3, 34, 94)): X, Y = P[k][:2]; s.fait(Y+3, lambda im, X=X, Y=Y, e=e, h=h: echelle(im, X+e, Y+4, h+10))
    s.fait(562, lambda im: hisse(im, 195+50, 444, 530))
    R_ = lambda f: ME.rends(f, (170, 130, 85, 105))
    # le milieu : les tentes, la vasque, et de quoi vivre
    for q, x, y_ in ((tente('plaines', 47, 56, 32, 9, 1), 480, 628), (tente('montagnes', 44, 54, 30, -10, 2), 806, 622), (tente('toile', 50, 60, 34, -7, 4, True), 510, 752), (tente('port', 42, 50, 28, 8, 5), 776, 748)): s.met(q, x, y_)
    s.met(K.feu(), 640, 655); s.met(DE.piece('lin'), 352, 590); s.met(DE.piece('viande'), 905, 500); s.met(DE.piece('ail'), 385, 500); s.nu(DE.piece('bois')[0], 925, 600); s.met(MA.charrette(), 775, 505)
    s.nu(R_(ME.table(-32, 32, 0, 24)), 640, 545); s.fait(545.5, lambda im: im.alpha_composite(c_ := ME.carte_ile(26, 48), (640-c_.width//2, 531-c_.height))); s.nu(R_(ME.tonneau(0, 0)), 694, 540); s.nu(R_(ME.caisse(0, 0, 'pierre')), 582, 540); s.nu(R_(ME.coffre(0, 0)), 870, 632); s.nu(R_(ME.tonneau(0, 0)), 560, 640); s.nu(R_(ME.tonneau(0, 0)), 722, 640); s.nu(R_(ME.tonneau(0, 0)), 452, 764)
    for x, y_, g in ((590, 690, 1), (690, 692, 0), (606, 622, 2), (430, 700, 0), (852, 706, 1)): s.met(K.souche(g), x, y_)
    s.homme(600, 448, 'chef de bande', 'S'); s.homme(612, 668, 'bandit', 'E'); s.homme(672, 664, 'bandit', 'O'); s.homme(640, 850, 'bandit', 'N'); s.homme(470, 530, 'bandit', 'S'); s.homme(660, 295, 'bandit', 'S', 421)
    B_ = [(480, 628), (806, 622), (510, 752), (776, 748)]; OBJ = [(352, 590), (905, 500), (385, 500), (925, 600), (775, 505), (640, 545), (694, 540), (582, 540), (870, 632), (560, 640), (722, 640), (452, 764), (640, 655), (640, 716), (470, 530), (245, 560), (590, 690), (690, 692), (606, 622), (430, 700), (852, 706)]
    sous_bois(s, lambda x, y: 0 if any(abs(x-a) < 74 and -62 < y-b < 46 for a, b in B_) or any(abs(x-a) < 46 and -26 < y-b < 34 for a, b in OBJ) or abs(x-640) < 66 and y > 430 or abs(x-X0) < 320 and -130 < y-Y0 < 44 or any(abs(x-a) < 52 and -20 < y-b < 20 for a, b, *_ in P) else .95 if ouvert(x, y, (640, 620, 350, 230)) < 1 else .22)
    return s.rend()
if __name__ == '__main__': globals()[sys.argv[1]]().convert('RGB').save(sys.argv[2])
