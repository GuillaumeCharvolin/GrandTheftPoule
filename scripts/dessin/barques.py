"""Les barques de l'île, dessinées à la main dans leurs deux sens (la proue au nord, la proue au sud) : une coque à clins, un pontet à la proue avec son taquet, trois bancs, deux rames.
Une matière = des aplats et des traits entiers ; ni trame, ni pixel tout seul. 0 et 1 : les rames ; 2 : une voile roulée ; 3 : chargée pour le marché. Au port, un pavillon à la tête du vison, à l'arrière.
python3 barques.py <png> : la planche"""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from arbres import gam
from volumes import CHENE, FONCE, FER
from facades import PAYS
from remparts import BETES
L, HW, CX, HAUT = 120, 20, 40, 52      # sa longueur, sa demi-largeur ; où est son milieu dans l'image, et la marge du haut
N_ = (0, 0, 0); CORDE = gam('4a3820 7a6034 b09054 d8bc80 f0dcac'); TOILE = gam('6e6048 a89878 d0c4a4 ece4cc fcf8ec'); FILET = gam('1c2c30 30484c 4c6c6c 70918c a0bcb0'); LIEGE = gam('5a2c10 a4541c d88434 f4b868')
def profil(s):
    """la demi-largeur, à s pixels de la proue"""
    if s < 62: return max(1, round(HW*(1-(1-s/62)**2.3)))
    return HW if s < 84 else round(HW-6*((s-84)/(L-85))**1.5)
def hisse(px, y0, pays):
    """le pavillon d'un royaume : son mât de bois, sa bête, jamais un aplat ; y0 : le pied du mât, px(x, y, couleur) le peint"""
    T, C = PAYS[pays]['tissu'], PAYS[pays]['accent']; [px(x, y, N_ if x in (-1, 2) else CHENE[4] if x == 1 else CHENE[2]) for y in range(y0-32, y0+1) for x in range(-1, 3)]; [px(x, y0-33, N_) for x in range(0, 2)]; B = BETES[pays]; l, h = 21, 16
    for i in range(l+2):
        o = 0 if i < 7 else -1 if i < 15 else 0
        for k in range(h):
            x, y = -2-i, y0-31+k+o; e = min(k, h-1-k); v = N_ if e == 0 or i == l+1 else C[3 if i < 5 else 2 if i < 15 else 1] if e == 1 or i == l else T[3] if i < 5 else T[2] if i < 15 else T[1]; a, b = k-3, 16-i
            if 0 <= a < len(B) and 0 <= b < len(B[0]) and B[a][b] != '.': v = C[4 if i < 8 else 3 if i < 15 else 2] if B[a][b] == 'X' else T[0]
            px(x, y, v)
@functools.lru_cache(None)
def pavillon(pays):
    """le même, seul, pour le planter sur un toit ; le pied de son mât : (25, 33) dans l'image"""
    A = np.zeros((34, 29, 4), np.uint8)
    def px(x, y, c): A[y, 25+x] = (*c[:3], 255)
    hisse(px, 33, pays); return Image.fromarray(A)
@functools.lru_cache(None)
def barque(sens='s', var=0, pays=None):
    """l'image, où est son milieu dedans, et où s'attache l'amarre (par rapport à ce milieu)"""
    nord = sens == 'n'; S = [j if nord else L-1-j for j in range(L)]; w = [profil(s) for s in S]; z = [round(13+6*max(0, 1-s/44)**2) for s in S]; wi = [q-4 for q in w]; H = L+HAUT+8; A = np.zeros((H, CX*2, 4), np.uint8)
    def px(x, y, c):
        if 0 <= CX+x < CX*2 and 0 <= HAUT+y < H: A[HAUT+y, CX+x] = (*c[:3], 255)
    def bout(l, x): r = [j for j in range(L) if l[j] >= abs(x)]; return (r[0], r[-1]) if r else None
    def rect(x0, y0, x1, y1, c): [px(x, y, c) for y in range(y0, y1+1) for x in range(x0, x1+1)]
    # la coque, vue du dehors : des clins qui suivent le bord ; à gauche elle est à l'ombre
    for x in range(-HW, HW+1):
        b = bout(w, x)
        if not b: continue
        j = b[1]; pente = 0 if nord else (-1 if x < 0 else 1)
        for h in range(0, z[j]+1): px(x, j-h, CHENE[1+(pente > 0)-(pente < 0)] if h > 2 else FONCE[2])
    for h in (4, 9, 14):      # les joints des clins : des traits continus, d'un bout à l'autre
        p = [(x, bout(w, x)) for x in range(-HW, HW+1)]; p = [(x, b[1]-h) for x, b in p if b and h < z[b[1]]-1]
        for (a, b), (c, d) in zip(p, p[1:]):
            for y in range(min(b, d), max(b, d)+1): px(a if b > d else c, y, FONCE[1] if (a+c)/2 < 0 and not nord else CHENE[0]) if b != d else px(c, d, FONCE[1] if c < 0 and not nord else CHENE[0])
    # le dedans : la paroi du fond, puis le plancher
    for x in range(-HW, HW+1):
        b = bout(wi, x)
        if not b: continue
        a, f = b
        for y in range(a-z[a], a-2): px(x, y, FONCE[1])
        for y in range(a-2, f-z[f]+1): j = min(L-1, y+3); d = wi[min(L-1, max(0, j))]-x; px(x, y, FONCE[0] if (x+40) % 8 == 0 or y == a-2 else FONCE[1] if d < 5 else FONCE[3] if (x+40)//8 % 2 else FONCE[2])
    jj = lambda s: s if nord else L-1-s
    for s in (22, 46, 104):      # les membrures : une courbe de bois, d'un bord à l'autre
        j = jj(s); [px(x, j-4+k, c) for x in range(-wi[j], wi[j]+1) for k, c in ((0, FONCE[4]), (1, FONCE[3]), (2, FONCE[0]))]
    def banc(s):
        j = jj(s); l = wi[j]; y = j-9; rect(-l, y-4, l, y+3, CHENE[2]); rect(-l, y-4, l, y-4, CHENE[4]); rect(-l, y+1, l, y+1, CHENE[1]); rect(-l, y-5, l, y-5, N_); rect(-l, y+4, l, y+5, CHENE[0]); rect(-l, y+6, l, y+6, N_); rect(-l, y+7, l, y+9, FONCE[0])
    # ce qu'on y a posé
    for s in (34, 78, 100) if nord else (100, 78, 34): (var < 3 or s != 78) and banc(s)
    if var == 2:      # la voile roulée sur les bancs, serrée par quatre liens
        a, b = sorted((jj(30), jj(106)))
        for j in range(a, b+1):
            e = 6-(j-a < 2)*2-(b-j < 2)*2; lien = (j-a) % 22 in (10, 11)
            for x in range(-e, e+1): px(x-1, j-13, N_ if abs(x) == e or j in (a, b) else CORDE[1] if lien else TOILE[1] if x < -3 else TOILE[4] if 1 < x < 4 else TOILE[3] if x > -1 else TOILE[2])
    else:      # les deux rames, couchées ensemble
        for x0, d in ((-7, 0), (7, 5)) if var < 3 else ((-12, 0), (12, 5)):
            a, b = sorted((jj(28+d), jj(108+d-6))); pelle = (lambda j: j-a) if nord else (lambda j: b-j)
            for j in range(a, b+1):
                k = pelle(j); e = 3 if k < 18 else 1; e -= k in (0,)
                for x in range(-e-1, e+2):
                    v = N_ if abs(x) == e+1 or j in (a, b) else (CHENE[1] if x == 0 and 2 < k < 16 else CHENE[4] if x > 0 else CHENE[3]) if e > 1 else CHENE[4] if x == 0 else CHENE[2]
                    px(x0+x, j-13, v)
    # le bord, vu d'en haut ; le pontet de la proue et son taquet
    for j in range(L) if nord else range(L):
        for x in range(-w[j], w[j]+1):
            s = S[j]; pont = s < 19; interne = abs(x) <= wi[j] and 4 <= j < L-4
            if interne and not pont: continue
            c = (CHENE[2] if (x+40) % 6 else CHENE[1]) if interne and pont else CHENE[4] if x > 0 else CHENE[3]; c = N_ if pont and interne and s == 18 else c; px(x, j-z[j], c); nord and j+1 < L and z[j] != z[j+1] and px(x, j-z[j]+1, c)
    # les traits : tout autour, et de chaque côté du bord
    M = A[..., 3] > 0; bord = np.zeros_like(M)
    for j in range(L):
        y = HAUT+j-z[j]; x = wi[j]+1
        if S[j] >= 19 and x > 1 and 4 <= j < L-4:
            for g in (-1, 1): A[y, CX+g*x] = (*N_, 255); (nord and j+1 < L and z[j] != z[j+1]) and A.__setitem__((y+1, CX+g*x), (*N_, 255))
    for x in range(-HW, HW+1):      # le bord avant, au-dessus de la coque ; le bord arrière, au-dessus de la paroi
        b, c = bout(w, x), bout(wi, x)
        if b: px(x, b[1]-z[b[1]]+1, N_)
    for g in ([(L-5, 1)] if nord else [(4, 0)]): j = g[0]; [px(x, j-z[j]+(0 if g[1] else 0), N_) for x in range(-wi[j], wi[j]+1)]
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): bord |= M & ~np.roll(M, (dy, dx), (0, 1))
    A[bord] = (*N_, 255); j = jj(10); y = j-z[j]; rect(-3, y-4, 3, y+2, N_); rect(-2, y-3, 2, y+1, FER[2]); rect(-2, y-3, 2, y-3, FER[4]); attache = (0, y-1)
    if var > 2:      # chargée pour le marché (R, 28/12 : « barque avec des marchandises ? ce serait cool ») : une caisse de poisson, deux sacs, une caisse de laine, entre les deux bancs ; les rames le long du bord
        import dehors as DH, denrees as DE, marche as MC, meubles as ME; a = DH.vide(CX*2, H); d = HAUT+(0 if nord else -15)
        def charge(f): b = DH.vide(CX*2, H); f(b); m = b[..., 3] > 0; o = np.roll(m, (2, -2), (0, 1)) & ~m & (A[..., 3] > 0); o[:, :CX-wi[60]] = False; A[o, :3] = (A[o, :3]*.6).astype(np.uint8); A[m] = b[m].astype(np.uint8)
        def sacs(b):
            for x, y in ((-7, 0), (8, 2)):
                for (i, j), c in ME.SAC.items(): b[d+63+y+j, CX+x+i] = (*c[:3], 255)
        charge(lambda b: MC.caisse_(b, CX-12, d+45, 23, 11, 11, DE.poissons, graine=3)); charge(sacs); charge(lambda b: MC.caisse_(b, CX-10, d+86, 23, 11, 11, DE.laine, graine=5))
    if pays: j = jj(L-4); hisse(px, j-z[j], pays)      # le pavillon, à l'arrière
    return Image.fromarray(A), CX, HAUT+L//2, (attache[0], attache[1]-L//2)
if __name__ == '__main__':
    Q = [(s, v, p) for p in (None, 'port') for s in 'ns' for v in range(4)]; k = 4; I = Image.new('RGBA', (len(Q)*66, 190), (35, 110, 140, 255)); [I.alpha_composite(barque(*q)[0], (i*66-6, 4)) for i, q in enumerate(Q)]; I.resize((I.width*k//2, I.height*k//2), 0).convert('RGB').save(sys.argv[1])
