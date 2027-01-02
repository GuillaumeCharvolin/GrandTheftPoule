# REFUSÉ PAR GUILLAUME, NE PAS REPRENDRE : la taverne dans le chêne (2/1/2027 ; `reserve.md`). Gardé seulement parce que d'autres programmes ou le plan s'en servent encore, ou pour mémoire.
"""La taverne du chêne, aux plaines (l'idée est de Claude, 29/12 ; la taverne est hors de la place forte, au-dessus de la place : c'est décidé). Un chêne de plusieurs siècles, deux maisons serrées contre lui.
Le plan, le même dehors et dedans : on entre par le chêne creux ; à gauche la salle, à droite la cuisine et ses tonneaux ; l'escalier tourne dans le tronc et mène aux chambres : au-dessus de la salle, puis (paliers 2 et 3) dans les cabanes, là-haut dans les branches.
Repère : (0, 0) = le pied de la porte. python3 taverne_chene.py <palier> [<png>] : rangé dans `art/batiments/`"""
import sys; sys.dont_write_bytecode = True
from dortoir import *
import village as VI, arbres as A, facades as FA
from facades import murs, toit, fenetre, cheminee, jardiniere, affiche
W_, H_, OX, OY = 640, 560, 320, 480
def dans_l_arbre(f):
    """les outils des arbres dessinent dans leur petit cadre : ici, un cadre à la taille du chêne"""
    @functools.wraps(f)
    def g(*a, **k):
        v = A.W, A.H, A.CX, A.SOL; A.W, A.H, A.CX, A.SOL = W_, H_, OX, OY
        try: return f(*a, **k)
        finally: A.W, A.H, A.CX, A.SOL = v
    return g
b_ = lambda l: [(OX+q[0], OY-q[1])+tuple(q[2:]) for q in l]
@dans_l_arbre
def tronc_():
    """le feuillage du fond, le tronc, les branches maîtresses, les racines"""
    c = A.courbe; im = Image.new('RGBA', (W_, H_)); fond = [(-150, 216, 38, 18), (150, 214, 38, 18), (-108, 206, 38, 18), (108, 204, 38, 18), (-64, 200, 38, 18), (64, 198, 38, 18), (-22, 206, 38, 18), (24, 206, 38, 18), (0, 222, 44, 20)]; A.garnit(im, A.feuillage(im, b_(fond), [A.VERT[0], A.VERT[0], A.VERT[0], A.VERT[1]], 'ronde', 3), A.VERT)
    T = [c((0, 4, 52), (-3, 34, 45), (0, 84, 40), (2, 130, 32), (-2, 190, 20), (0, 266, 9)), c((-22, 104, 23), (-66, 144, 18), (-118, 176, 13), (-172, 238, 7)), c((24, 100, 23), (66, 144, 18), (114, 186, 13), (168, 242, 7)), c((-8, 140, 15), (-40, 184, 11), (-60, 254, 6)), c((10, 136, 15), (46, 180, 11), (66, 254, 6)), c((-92, 160, 9), (-98, 196, 7), (-90, 256, 4)), c((92, 166, 9), (100, 200, 7), (96, 256, 4))]
    t = A.bois(im, [b_(q) for q in T], A.ECORCE, 130, 5)
    for q in (A.racine(-104, 50, 19, 6), A.racine(104, 50, 19, 6), A.racine(-72, 26, 12, -8), A.racine(72, 26, 12, -8)): t.update(A.bois(im, [b_(q)], A.ECORCE, 7, 5, 0, t))
    return im, t
@dans_l_arbre
def couronne_(im, t, G=11, percee=()):
    """la couronne, en étages où passe le ciel ; percee : là où elle s'ouvre, pour les cabanes"""
    F = [(-14, 304, 44, 20), (40, 300, 42, 20), (-66, 298, 42, 20), (92, 288, 40, 19), (-116, 286, 40, 19), (12, 286, 46, 20), (-38, 280, 42, 19), (60, 276, 42, 19), (136, 270, 38, 18), (-158, 268, 38, 18), (-88, 270, 42, 19), (100, 262, 42, 19), (6, 262, 44, 19), (170, 252, 36, 17), (-190, 248, 34, 17), (-134, 252, 40, 18), (134, 246, 38, 18), (52, 252, 40, 18), (-42, 252, 40, 18), (196, 230, 30, 15), (-208, 224, 28, 14), (-92, 238, 38, 17), (92, 234, 38, 17), (-160, 228, 34, 16), (160, 224, 34, 16), (206, 208, 22, 11), (-212, 204, 22, 11), (-122, 218, 34, 15), (124, 214, 34, 15), (0, 238, 38, 17), (44, 228, 32, 14), (-48, 226, 32, 14)]
    F = [q for q in F if not any(abs(q[0]-x) < l and abs(q[1]-z) < h for x, z, l, h in percee)]; A.feuillage(im, b_(F), A.VERT, 'ronde', G, (3, 2), 1., 3, t); A.allege(im); return im
def cabane(x, z, stade, l=58, h=36, pied=()):
    """une chambre dans les branches : son plancher, ses étais, sa fenêtre, son petit toit"""
    y = -6; a, b = x-l/2, x+l/2; L = [pave(a-7, b+7, -46, y+8, z-5, z, CHENE, 'bois', axe='y', lame=7, g=groupe(), dt=1), pave(a-7, b+7, y+8, y+9.6, z-7, z+.6, FONCE, 'bois', g=groupe(), dt=1)]+murs(a, b, h, 40, 'plaines', 1, y=y, z=z, socle=0)+FA.usage('metier')(FA.pignon)(a, b, 40, z+h, 'plaines', y=y, p=.95, e=5, dx=7, stade=3 if stade == 3 else 1)+fenetre(x, z+11, y=y, h=15, stade=stade, pays='plaines', torchis=True, volets=True)
    L += [poutre_xz(u, bas_, u+s*4, z-2, 6, yy-3, yy, FONCE) for u, s, bas_, yy in pied]      # ses étais : posés sur le toit de la cuisine, ou dans la fourche
    return L+jardiniere(x, z+11, y)
def galerie_bois(x0, x1, y, z, e=15):
    """la passerelle qui tourne autour du tronc : un plancher, des poteaux, deux lisses et une croix entre chaque"""
    n = round((x1-x0)/22); d = (x1-x0)/n; g = groupe(); f = y+e; L = [pave(x0, x1, y, f, z-4, z, CHENE, 'bois', axe='y', lame=6, g=groupe(), dt=1), pave(x0, x1, f, f+1.8, z-7, z+.6, FONCE, 'bois', g=groupe(), dt=1)]
    for i in range(n): u = x0+i*d; L += [poutre_xz(u+2, z+3, u+d-2, z+13, 2.2, f-2, f-.6, CHENE), poutre_xz(u+2, z+13, u+d-2, z+3, 2.2, f-2, f-.6, CHENE)]
    return L+[pave(x0+i*d-1.6, x0+i*d+1.6, f-2.6, f+.8, z, z+17, FONCE, 'bois', axe='z', g=groupe(), dt=1) for i in range(n+1)]+[pave(x0, x1, f-2.6, f+1, z+13, z+16, CHENE, 'bois', g=g, dt=1)]
def lampion(im, x, y0, y1):
    """une lanterne pendue à sa corde"""
    d = ImageDraw.Draw(im); d.line((x-1, y0, x-1, y1), fill=N); d.line((x+1, y0, x+1, y1), fill=N); d.line((x, y0, x, y1), fill=tuple(CORDE_[3])); T = ME.rends(ME.lanterne(0, 0, 0), (24, 24, 12, 18)); im.alpha_composite(T, (x-12, y1-7))
def ferme(im, maxi=260):
    """un petit trou de ciel entre deux feuillages se ferme ; un grand reste"""
    a = np.array(im); vide = a[..., 3] < 255; vu = np.zeros_like(vide)
    for y, x in zip(*np.nonzero(vide)):
        if vu[y, x]: continue
        pile, L = [(y, x)], []; vu[y, x] = True
        while pile:
            p = pile.pop(); L.append(p)
            for q in ((p[0]+1, p[1]), (p[0]-1, p[1]), (p[0], p[1]+1), (p[0], p[1]-1)):
                if 0 <= q[0] < H_ and 0 <= q[1] < W_ and vide[q] and not vu[q]: vu[q] = True; pile.append(q)
        if len(L) < maxi and min(p[0] for p in L) < OY-150: a[tuple(np.array(L).T)] = (*A.VERT[0][:3], 255)
    im.paste(Image.fromarray(a))
@functools.lru_cache(None)
def taverne(palier=3):
    n = palier; P = 'plaines'; pots = []; im = Image.new('RGBA', (W_, H_)); arbre_, t = tronc_(); im.alpha_composite(arbre_)
    # la porte, dans le chêne creux
    L = pose_tampon(bois_portail(grand_portail(36, 46, 7, 1)), 0, 5, 0, 5)+[pave(-24, 24, -4, 6, 0, 5, PIERRE, 'maconne', h=99, l=16, g=groupe(), dt=1), pave(-20, 20, 6, 12, 0, 2.6, PIERRE, 'maconne', h=99, l=14, g=groupe(), dt=1)]
    # la salle, à gauche : les chambres au-dessus, le pignon vers nous
    a, b, D = -190, -62, 84; xs = (a+b)/2; h1, h2 = 44, 38; to = n == 3; M_ = murs(a, b, h1, D, P, n, sauf=())+murs(a-2, b+2, h2, D+4, P, 1 if n < 3 else 3, y=4, z=h1+2, coin=n > 1)+[pave(x, x+3.4, 0, 6.4, h1-3, h1+2, FONCE, 'uni', g=groupe(), dt=1) for x in np.arange(a+6, b-4, 13)] if n > 1 else murs(a, b, h1, D, P, 1)
    Hs = h1+h2+2 if n > 1 else h1; M_ += FA.usage('metier')(FA.pignon)(a-2, b+2, D+4, Hs, P, y=4 if n > 1 else 0, p=1.02, stade=3 if n == 3 else 1)
    M_ += [q for x in (xs-32, xs+32) for q in fenetre(x, 14, h=17, stade=n, pays=P, torchis=to, forme='large')]
    if n > 1: M_ += [q for x in (xs-40, xs, xs+40) for q in fenetre(x, h1+11, y=4, h=16, stade=n, T=FA.PAYS[P]['tissu'], pays=P, torchis=True, volets=False)]
    for x in (xs-32, xs+32): M_ += jardiniere(x, 14, w=31); pots.append((x, 14, 0, 31))
    if n > 1: M_ += [q for s in (-1, 1) for q in (poutre_xz(xs+s*8, Hs+7, xs+s*34, Hs+31, 5, 3, 5.6, FONCE),)]+[pave(xs-34, xs+34, 4, 5.8, Hs+33, Hs+38, FONCE, 'bois', g=groupe(), dt=1)]
    M_ += fenetre(xs, Hs+(14 if n > 1 else 10), y=4 if n > 1 else 0, h=14, stade=n, pays=P, torchis=True, forme='ronde')
    # la cuisine, à droite : basse et longue, sa grosse cheminée, ses tonneaux
    a2, b2, D2, h3 = 62, 190, 72, 46; xc = (a2+b2)/2; M_ += murs(a2, b2, h3, D2, P, n)+FA.usage('metier')(toit)(a2, b2, D2, h3, P, stade=n, p=.95)+[q for x in (xc-34, xc+12) for q in fenetre(x, 14, h=17, stade=n, pays=P, torchis=to, forme='large')]+cheminee(b2-11, -30, h3, h3+66, P, n, w=20)
    for x in (xc-34, xc+12): M_ += jardiniere(x, 14, w=31); pots.append((x, 14, 0, 31))
    M_ += ME.tonneau(b2+15, 0)+ME.tonneau(b2+32, 6)
    maisons, ox, oy = rends(M_, 560, 420, bas=40); im.alpha_composite(maisons, (round(OX-ox), round(OY-oy)))
    # là-haut : la galerie autour du tronc, les cabanes
    C = []
    if n > 1: xg = -58 if n == 3 else -44; C += galerie_bois(xg, 92, -2, 112, 15)+[poutre_xz(x, 84, x+s*20, 106, 5, 4, 9, FONCE) for x, s in ((-34, -1), (34, 1))]
    if n > 1: C += cabane(126, 116, n, pied=[(126-22, -1, 62, -12), (126+22, 1, 62, -12)]); pots.append((126, 127, -6, 21))
    if n == 3: C += cabane(-14, 158, n, 54, 34, [(-28, -1, 128, 2), (0, 1, 128, 2)]); pots.append((-14, 169, -6, 21))
    if C: q, ox, oy = rends(C, 560, 440, bas=20); im.alpha_composite(q, (round(OX-ox), round(OY-oy)))
    porte_, ox, oy = rends(L, 200, 200, bas=40); im.alpha_composite(porte_, (round(OX-ox), round(OY-oy)))
    couronne_(im, t, percee={1: (), 2: ((126, 246, 30, 14),), 3: ((126, 246, 30, 14), (6, 254, 20, 8))}[n])
    ferme(im)
    for x, z, y, w in pots: FA.fleurs(im, round(OX+x), round(OY+y-z+13), w)
    FA.CM.accroche(im, OX, OY-68, 'chope')
    for s in (-1, 1): lampion(im, OX+s*33, OY-(100 if n > 1 else 92), OY-74)
    # dehors : deux tables sous les branches
    T, ox, oy = rends([q for s in (-1, 1) for q in ME.banc(s*122-30, s*122+30, 26)+ME.table(s*122-32, s*122+32, 46, 15, 12)+ME.banc(s*122-30, s*122+30, 60)], 560, 200, bas=84); im.alpha_composite(T, (round(OX-ox), round(OY-oy)))
    for s in (-1, 1):
        for x, v in ((-20, 5), (3, 9), (21, 4)): ME.colle_(im, round(OX+s*122+x), round(OY+46-12-v), ME.CHOPE)
    return im, OX, OY
if __name__ == '__main__': import maisons_du_roi as MR; MR.garde('taverne-chene', int(sys.argv[1]), taverne(int(sys.argv[1])), *sys.argv[2:3])
