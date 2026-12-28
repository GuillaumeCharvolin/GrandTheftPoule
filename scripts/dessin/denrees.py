"""Ce que chaque royaume produit, posé autour de ses étals (R, 28/12 : « un peu plus de pierre / laine / viande dans les montagnes, de bois / foin / farine / lin dans les plaines, de ferraille / lin / ail des ours / poisson au port, sans que ce soit parfaitement exclusif »).
Des pièces déjà acceptées, assemblées : les blocs de la carrière, le bois rangé des cours, les bottes du moulin, la caisse du marché, le poteau de l'île, le poisson de la pêche. Rien n'est à vendre là : c'est ce qu'on décharge.
`piece(nom)` → (image, x du milieu, y du pied). python3 denrees.py sortie.png → la planche"""
import sys; sys.dont_write_bytecode = True
import functools, math, random
import numpy as np
from PIL import Image
import copies as CO, dehors as DH, marche as MC, meubles as M
from dehors import BOIS, CORDE, FER, FRAIS, PLANCHE, autour, colle, ell, fini, gam, grille, lettres, mets, rect, rgb, sol, vide
CHAIR = gam('6a1018 98202c c23c40 dc6a60 f0a090'); GRAS = gam('a87858 d8b090 f0d4bc fff0e0'); OS = gam('8a7c64 c8bca0 ece0c8 fffaf0'); ROUILLE = gam('4a2010 7a3818 a85a28 c88848'); TOISON = MC.TOISON
def bois_(a, o, x, y):
    """pose un objet « point par point » ({(i, j): couleur}), et ferme son trait noir"""
    m = np.zeros(a.shape[:2], bool)
    for (i, j), c in o.items():
        if 0 <= y+j < a.shape[0] and 0 <= x+i < a.shape[1]: m[y+j, x+i] = True
    a[autour(m) & ~m] = (0, 0, 0, 255)
    for (i, j), c in o.items():
        if 0 <= y+j < a.shape[0] and 0 <= x+i < a.shape[1]: a[y+j, x+i] = (*c[:3], 255)
# ─── ce que contient une caisse : dessiné de x0 à x1, le bord de devant (y) passe ensuite devant ───
def laine(a, x0, x1, y):
    """une seule masse de laine qui gonfle au-dessus du bord : de grosses boucles serrées, chacune son jour en haut et son pli dessous"""
    Y, X = grille(a); c, r = (x0+x1)/2, (x1-x0)/2; L = []; R = random.Random(x0)
    for v, n, h in ((-13, 2, .45), (-9, 3, .72), (-4, 4, .88), (1, 4, .9)):
        for i in range(n): L.append((c+(i-(n-1)/2)*2*r*h/max(1, n-1)+R.uniform(-1.3, 1.3), y+v+R.uniform(-1.6, 1.4), R.uniform(4.6, 6.2)))
    m = np.zeros(X.shape, bool); k = np.zeros(X.shape, int)
    for u, v, q in L:
        d = np.hypot(X-u, (Y-v)*1.08); z = d <= q; t = (X-u)*.35-(Y-v); m |= z; k[z] = np.where(d > q-1.1, np.where(t > 1, 2, 1), np.where(t > 1.4, 3, 2))[z]
    k[m & (X < c-r*.62)] = np.maximum(0, k[m & (X < c-r*.62)]-1); m &= (Y <= y+3) & (X >= x0-1) & (X <= x1+1); mets(a, m, TOISON, k)
def poissons(a, x0, x1, y):
    """des poissons debout, serrés, la tête en l'air"""
    import peche as P; w = x1-x0
    for u, v, an, p in ((.14, -3, 100, 6), (.5, -5, 88, -4), (.86, -3, 78, 5), (.32, 0, 95, 4), (.68, 0, 84, -6)): bois_(a, P.poisson(0, 0, an, p, 18), round(x0+u*w), y+v)
EPEE = ('...kk...', '..kEDk..', '..kCDk..', '..kabk..', '..kabk..', 'kkkCDkkk', 'kDDDCCDk', 'kkkEDkkk', '..kEDk..', '..kEDk..', '..kERk..', '..kEDk..', '..kDDk..')
def ferraille(a, x0, x1, y):
    """de la vieille ferraille, debout dans la caisse : deux barres, une épée ébréchée"""
    T = dict(zip('ABCDE', FER[1:])); R_ = dict(zip('abR', (*ROUILLE[1:3], ROUILLE[2]))); w = x1-x0
    for u, h, p in ((w-4, 21, 6), (w-9, 15, 5)):      # les barres, un peu penchées, tachées de rouille
        a[y-h-1, x0+u+h//p-1:x0+u+h//p+4] = (0, 0, 0, 255)
        for i in range(h+4): v = y+3-i; q = x0+u+max(0, i-3)//p; a[v, q-1:q+4] = (0, 0, 0, 255); a[v, q:q+3, :3] = rgb(FER)[[2, 3, 5]] if not (h//3 < i-3 < h//3+4) else rgb(ROUILLE)[[1, 2, 3]]
        a[y-h, x0+u+h//p:x0+u+h//p+3, :3] = rgb(FER)[5]
    lettres(a, x0+7, y-5, EPEE, {**T, **R_})
def chaine(a, x, y, n=4):
    """un bout de chaîne qui pend par-dessus le bord"""
    for i in range(n): lettres(a, x, y+i*3+2, ('.kkk.', 'kEDCk', '.kkk.') if i % 2 else ('.kkk.', 'kEkCk', 'kDkCk', '.kkk.'), dict(zip('CDE', FER[3:])))
# ─── ce qui se pose par terre ───
def bois():
    """le bois rangé, entre deux poteaux, sur deux longerons"""
    import cours as CU; a = vide(110, 80); cx, y0 = 55, 64; w, h = 50, 32; q = np.array(CU.stere(w, h, 4, False)).astype(int); v = (q[..., :3] == (30, 16, 8)).all(-1); q[v] = 0; z = q[..., 3] > 0
    b = np.zeros(a.shape, int); b[y0-3-h:y0-3, cx-w//2:cx-w//2+w] = q; m = b[..., 3] > 0; a[autour(m) & ~m] = (0, 0, 0, 255); a[m] = b[m]; a[m, 3] = 255
    mets(a, rect(a, cx-w//2-4, y0-3, cx+w//2+3, y0), BOIS, np.where(grille(a)[0] == y0-3, 3, 2))
    for s in (-1, 1): DH.piece(a, CO.poteau(38, 7), cx+s*(w//2+3), y0+1, True)
    sol(a, rect(a, cx-w//2-14, y0-7, cx+w//2, y0+3)); return fini(a, cx, y0)
def bottes(sorte='blé'):
    """des bottes liées, empilées : la paille des plaines, ou le lin et ses fleurs bleues"""
    import salle as SL; im = Image.new('RGBA', (100, 90)); B = [SL.botte(g, sorte) for g in range(4)]; SL.tas(im, 50, 70, B, (3, 2)); a = np.array(im).astype(int); m = a[..., 3] > 0; sol(a, rect(a, 18, 58, 70, 73)); return fini(a, 50, 70)
def farine(): return MC.tas(1)
def pierre(g=0):
    import chantier_carriere as CC; return CC.PIECES['blocs'](g)
GIGOT = ('.....kkkk.....', '....kOOook....', '.....kOok.....', '.....kOok.....', '....kGOoGk....', '...kGHGGGFk...', '...kHHDCGFk...', '..kGHDDCCGFk..', '..kHDEDDCCFk..', '.kGHDEEDCCBFk.', '.kGDEEDDCCBFk.', 'kGHDEDDDCCBBFk', 'kGDDDDDCCCBBFk', 'kGDDDDCCCCBAFk', 'kGHDDCCCCBBAFk', '.kGCCCCCBBAFk.', '.kGHCCBBBAFFk.', '..kkGGFFFFkk..', '....kkkkkk....')
COTES = ('.kkkkkkkkkkkkkkk.', 'kGHHHHHHGGGGGFFFk', 'kGHDDEDDDDCCCCBFk', 'kGDDEEDDDCCCCBBFk', 'kOOkOOkDOOkCOokBk', 'kOkDOkDDOkCCOkBFk', 'kOkDOkDDOkCCOkBFk', 'kOkDOkDCOkCCOkBFk', 'kOkDOkDCOkCBOkBFk', 'kOkDOkCCOkCBOkAFk', 'kOkDOkCCOkBBOkAFk', 'kOkCOkCCOkBBOkAFk', 'kGOCCOCCCOBBBOAFk', '.kGCCCCCBBBBBAFk.', '..kkGGGGGFFFFkk..', '....kkkkkkkkk....')
SAUCISSE = ('.kkk.', 'kEDCk', 'kDDCk', 'kDCBk', '.kkk.', 'kEDCk', 'kDDCk', 'kDCBk', '.kkk.', 'kEDCk', 'kDCBk', '.kkk.')
def pend(a, x, y, L):
    """pendu à un crochet de fer, sous la barre"""
    T = {**dict(zip('ABCDE', CHAIR)), **dict(zip('FGH', GRAS)), 'O': OS[2], 'o': OS[1]}
    for v in range(4): a[y+v, x-1:x+2] = (0, 0, 0, 255); a[y+v, x, :3] = rgb(FER)[4 if v < 2 else 3]
    lettres(a, x, y+4+len(L)-1, L, T)
def etendoir(l=60, h=38):
    """deux poteaux, une barre ; rend la toile, son milieu, son pied, la hauteur de la barre"""
    a = vide(l+50, h+40); cx, y0 = l//2+25, h+24; Y, X = grille(a); z = y0-h+6
    m = rect(a, cx-l//2-5, z, cx+l//2+5, z+3); mets(a, m, BOIS, np.where(Y == z, 4, np.where(Y == z+3, 1, 2+(X % 11 == 4))))
    for s in (-1, 1): DH.piece(a, CO.poteau(h, 7), cx+s*(l//2), y0, True); mets(a, rect(a, cx+s*(l//2)-4, z+1, cx+s*(l//2)+4, z+2), CORDE, 3)
    return a, cx, y0, z+4
def viande():
    """l'étendoir du boucher : deux gigots, un carré de côtes"""
    a, cx, y0, z = etendoir(62, 38); pend(a, cx-19, z, GIGOT); pend(a, cx+19, z, GIGOT); pend(a, cx, z, COTES); sol(a, rect(a, cx-38, y0-3, cx+26, y0+3)); return fini(a, cx, y0)
def sechoir():
    """le poisson qui sèche : pendu par la queue, la tête en bas, jamais deux à la même hauteur"""
    import peche as P; a, cx, y0, z = etendoir(58, 38)
    for k, u in enumerate((-20, -10, 0, 10, 20)):
        v = (0, 2, 1, 2, 0)[k]; a[z:z+3+v, cx+u-1:cx+u+2] = (0, 0, 0, 255); a[z:z+3+v, cx+u, :3] = rgb(CORDE)[3]; bois_(a, P.poisson(0, 0, 270, (6, -4, 5, -6, 4)[k], 18), cx+u, z+11+v)
    sol(a, rect(a, cx-38, y0-3, cx+26, y0+3)); return fini(a, cx, y0)
def herbier():
    """l'ail des ours cueilli : des bouquets liés d'une ficelle, qui sèchent la tête en bas"""
    import cueillette as C; a, cx, y0, z = etendoir(60, 48)
    for k, u in enumerate((-17, 0, 16)):
        v = (0, 2, 1)[k]; a[z:z+5+v, cx+u-1:cx+u+2] = (0, 0, 0, 255); a[z:z+5+v, cx+u, :3] = rgb(CORDE)[3]; bois_(a, {(i, -j-(5 if j < -14 else 0)): c for (i, j), c in sorted(C.bouquet((4, -5, 6)[k], k, 'ail').items(), key=lambda q: q[0][1] < -14)}, cx+u, z+10+v); mets(a, rect(a, cx+u-2, z+9+v, cx+u+2, z+10+v), CORDE, np.where(grille(a)[0] == z+9+v, 4, 2))
    sol(a, rect(a, cx-38, y0-3, cx+26, y0+3)); return fini(a, cx, y0)
def caisses(gauche, droite, tonneau=False, cercle=False):
    """deux caisses ouvertes, l'une un peu devant l'autre ; ou une caisse et un tonneau, ou un grand cerclage de roue appuyé contre elle"""
    a = vide(110, 90); cx, y0 = 55, 72; Y, X = grille(a)
    if tonneau: i, ox, oy = DH.rends(M.tonneau(17, -7), 100, 80, bas=6); colle(a, i, cx-ox, y0-oy); sol(a, ell(a, cx+12, y0-8, 13, 4))
    MC.caisse_(a, cx-29, y0-4, 30, 14, 13, gauche, graine=4)
    if gauche is ferraille: chaine(a, cx-21, y0-14, 3)
    if cercle:
        d = np.hypot((X-cx-13)/12.5, (Y-y0+12)/13.5); m = np.abs(d-1) <= .13; an = np.arctan2(Y-y0+12, X-cx-13); mets(a, m, FER, np.where(Y-(X-cx-13)*.4 < y0-17, 5, np.where(d < .97, 2, 3))); q = m & ((np.abs(an-1.9) < .3) | (np.abs(an+.5) < .22)); a[q, :3] = rgb(ROUILLE)[np.where(d < .97, 1, 2)][q]; sol(a, rect(a, cx+2, y0-1, cx+18, y0+4))
    if droite: MC.caisse_(a, cx+3, y0+2, 30, 13, 12, droite, graine=2); sol(a, rect(a, cx-4, y0-2, cx+16, y0+5))
    sol(a, rect(a, cx-37, y0-8, cx-2, y0-1)); return fini(a, cx, y0)
def chariot():
    """la charrette des carriers, pleine de pierres"""
    import chantier_carriere as CC; return CC.PIECES['charrette'](0)
SORTES = dict(chariot=chariot, bois=bois, paille=bottes, lin=lambda: bottes('lin'), farine=farine, pierres=pierre, pierres2=lambda: pierre(1), viande=viande, laine=lambda: caisses(laine, None, True), laines=lambda: caisses(laine, laine),
              sechoir=sechoir, poisson=lambda: caisses(poissons, poissons), ferraille=lambda: caisses(ferraille, None, cercle=True), ail=herbier, prises=lambda: caisses(ferraille, poissons), pots=lambda: caisses(True, laine))
@functools.lru_cache(None)
def piece(nom): return SORTES[nom]()
def planche(out, Z=4):
    """trois rangs : les plaines, les montagnes, le port ; quelqu'un pour l'échelle"""
    import vie as VI, taverne as TV
    R = (('bois', 'paille', 'lin', 'farine', 'pots'), ('pierres', 'chariot', 'viande', 'laines', 'laine'), ('sechoir', 'poisson', 'prises', 'ferraille', 'ail')); W, H = 122, 88; I = Image.new('RGBA', (W*5+40, H*3+6), (86, 126, 58, 255))
    for v, L in enumerate(R):
        y = v*H+H-10
        for u, k in enumerate(L): i, a, b = piece(k); x = 40+u*W+W//2; I.alpha_composite(i, (max(0, x-a), max(0, y-b)), (max(0, a-x), max(0, b-y)))
        q = ('mathilde_boncru', 'gilles_lepierre', 'corentin_plume')[v]; VI.pose_(I, 22, y, (*TV.metier(q), q), 'S')
    I.resize((I.width*Z, I.height*Z), 0).convert('RGB').save(out)
if __name__ == '__main__': planche(sys.argv[1])
