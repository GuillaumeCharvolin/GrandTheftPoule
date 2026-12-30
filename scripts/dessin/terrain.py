"""La lice du roi (le terrain d'entraînement, palier 3), sur la route entre la cour et le dortoir : la tribune d'où le roi regarde, l'abri des armes, le cercle de duel dans la pierre, les hommes de paille, le pas de tir. Tout vient de pièces déjà validées : la brique, les tuiles et l'or du château, les armes du trésor, l'épouvantail des champs, le gravier des jardins. Chaque pièce rend (image, x du milieu, y du pied). python3 terrain.py <png>"""
import sys; sys.dont_write_bytecode = True
import functools, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import chateau as CH, place as PC, facades as FC, meubles as M, dehors as DH, maisons_du_roi as MR, moisson as MO, barques as BA, rempart as RP
from facades import pave, tour, taille, buche, rondin, groupe, rends, FONCE, CHENE, NOIR, FER, OR
from dehors import vide, rgb, mets, grille, rect, ell, colle, lettres, sol, fini, gam, autour
from chateau import CREME, SOMBRE, TUILE, T_, mur, pose_tampon, vert, dorer, boule, rang_d_or, sceau
N = (0, 0, 0, 255); PAILLE = gam('5c3c14 8c6424 b88c38 d8b45c f0d88c')
def abri(w, D, h, z):
    """ce que la tribune et l'abri des armes ont en commun : un mur de brique au fond, quatre poteaux sur leurs dés, le toit vert du roi, son rang de tuiles dorées, ses boules d'or"""
    L = [mur(-w+3, w-3, -D, -D+5, z, h)]
    for s in (-1, 1): L += [pave(s*(w-5)-5, s*(w-5)+5, -10, 0, z, z+7, CREME, 'maconne', h=7, l=14, g=groupe(), dt=1), pave(s*(w-5)-3, s*(w-5)+3, -8, -2, z+7, h, FONCE, 'bois', axe='z', g=groupe(), dt=1)]
    L += [pave(-w, w, -8, -2, h-5, h, FONCE, 'bois', g=groupe(), dt=1)]; V = dorer(vert(-w, w, D, h, 0, .8)); return L+V+[rang_d_or(V[0])]+[q for s in (-1, 1) for q in boule(s*(w+5), V[0]['yc_'], V[0]['haut_']+4)], V[0]['yc_'], V[0]['haut_']
def drap(l, h):
    """un drap vert bordé d'or, pendu au bord de l'estrade ; ses plis"""
    a = np.zeros((h, l, 4), int); Y, X = np.mgrid[:h, :l]; V, O = rgb(T_), rgb(OR); a[..., 3] = 255; a[..., :3] = V[np.array([2, 2, 3, 3, 2, 1, 1])[X % 7]]; b = (Y >= h-3) | (X < 2) | (X >= l-2); a[b, :3] = O[np.where(Y == h-1, 1, np.where(X % 7 < 4, 3, 2))][b]; return a.astype(np.uint8)
@functools.lru_cache(None)
def tribune(w=56, D=38, h=108, z=14):
    """la tribune : une estrade de pierre, trois marches au milieu, le banc du roi sous l'écu du renard"""
    A, yc, haut = abri(w, D, h, z); L = [pave(-w-2, w+2, -D-2, 0, 0, z, CREME, 'maconne', h=7, l=21, g=groupe(), dt=1)]+A
    L += [pave(-13, 13, 0, 5*(3-k), 0, z*(k+1)/4, CREME, 'maconne', h=99, l=26, g=groupe(), dt=1) for k in range(3)]
    for s in (-1, 1): L += pose_tampon(drap(30, 11), s*32, 2, 0, 2)
    L += [pave(-21, 21, -23, -20, z, z+22, FONCE, 'bois', g=groupe(), dt=1), pave(-19, 19, -20, -9, z, z+8, FONCE, 'bois', g=groupe(), dt=1), pave(-18, 18, -20, -9.5, z+8, z+10.5, T_, 'uni', g=groupe(), dt=1)]+[pave(s*21-2, s*21+2, -23, -8, z, z+14, CHENE, 'bois', axe='z', g=groupe(), dt=1) for s in (-1, 1)]
    for s in (-1, 1): L += boule(s*21, -21, z+25)
    L += pose_tampon(sceau(), 0, z+23, -D+5, 3)
    def peint(im, ox, oy): im.alpha_composite(BA.pavillon('plaines'), (round(ox)-25, round(oy+yc-haut-3)-33))
    return RP.rends(L, 180, 220, bas=30, peint=[peint])
@functools.lru_cache(None)
def armes(w=56, D=38, h=108, z=6):
    """l'abri des armes : celles du trésor, contre le mur, et les tonneaux d'épées"""
    A, yc, haut = abri(w, D, h, z); L = [pave(-w-2, w+2, -D-2, 0, 0, z, CREME, 'maconne', h=7, l=21, g=groupe(), dt=1), pave(-w-2, w+2, -D-2, 0, z, z+.2, CREME, 'maconne', h=9, l=19, g=groupe(), dt=-1)]+A
    def peint(im, ox, oy): MR.ratelier_mural(im, ox, oy-D+5-z-1, round(oy-z+4)); im.alpha_composite(BA.pavillon('plaines'), (round(ox)-25, round(oy+yc-haut-3)-33))
    return RP.rends(L, 180, 220, bas=30, peint=[peint])
def ecu_(r=8):
    """l'écu rond des armes du trésor, en petit : le bord de fer, la croix d'or, une petite bosse"""
    n = 2*r+3; Y, X = np.mgrid[:n, :n]; c = r+1; q = np.hypot(X-c, Y-c); L = (X-c)-(Y-c); V, F = rgb(T_), rgb(FER); a = np.zeros((n, n, 4), int); a[q < r+.8] = N; m = q < r-.2; a[m, :3] = F[np.where(L > r*.5, 4, np.where(L < -r*.7, 2, 3))][m]; m = q < r-2; a[m, :3] = V[np.where(L > 4, 3, np.where(L < -4, 1, 2))][m]
    z = m & ((np.abs(X-c) < 1) | (np.abs(Y-c) < 1)); a[z, :3] = rgb(OR)[3]; a[q < 2.9, :3] = 0; m = q < 2; a[m, :3] = F[np.where(L > 0, 4, 3)][m]; return a
@functools.lru_cache(None)
def mannequin(s=1):
    """l'homme de paille : l'épouvantail des champs dans une vieille tunique du roi, un écu à un bras, une épée de bois à l'autre, planté dans une pierre"""
    a = vide(90, 100); cx, y0 = 45, 84; Y, X = grille(a); H = MO.EPOUVANTAIL; V = rgb(T_); P = dict(zip('bcd', gam('5a3416 8a5628 a87038')), **dict(zip('osS', gam('8c6c42 b89460 dcbc88'))), **dict(zip('uvw', V[1:4])), **dict(zip('rR', gam('8a5a20 c08838'))), **dict(zip('qpP', gam('a8681c dca02c f6cc50'))), n=(42, 26, 20), l=(106, 74, 34)); n = len(H); z = np.zeros(X.shape, bool); L = []
    i, u, v = rends([pave(-8, 8, -10, 0, 0, 6, CREME, 'maconne', h=6, l=16, g=groupe(), dt=1)], 90, 100, bas=16); colle(a, i, cx-u, y0-v); y1 = y0-7
    for j in range(n):
        for i, c in enumerate(H[j]):
            if c != '.': z[y1-n+j, cx+i-13] = True; L.append((y1-n+j, cx+i-13, P[c]))
    a[autour(z) & ~z] = N
    for v, u, c in L: a[v, u] = (*[int(k) for k in c[:3]], 255)
    top = y1-n; q = ecu_(); x, y = cx-s*14-9, top+5; m = q[..., 3] > 0; a[y:y+19, x:x+19][m] = q[m]
    ex = cx+s*13; B = DH.BOIS; mets(a, rect(a, ex-1, top-9, ex+1, top+17), B, np.where(X == ex+1, 4, np.where(X == ex-1, 2, 3))); mets(a, rect(a, ex-4, top+11, ex+4, top+13), B, np.where(Y == top+11, 4, 2))
    sol(a, ell(a, cx-5, y0-2, 16, 5)); return fini(a, cx, y0)
@functools.lru_cache(None)
def cible(var=0, r=15.6):
    """la cible : un gros rond de paille cousue sur son chevalet, ses cercles peints, les flèches du dernier tir"""
    a = vide(80, 90); cx, y0 = 40, 74; Y, X = grille(a); B = DH.BOIS; cy = y0-27
    for s in (-1, 1): c = cx+s*(9+(Y-cy)*.26); m = (np.abs(X-c) <= 2) & (Y > cy) & (Y <= y0); mets(a, m, B, np.where(X-c > .8, 4, np.where(X-c < -.8, 1, 3)))
    m = rect(a, cx-15, y0-8, cx+15, y0-6); mets(a, m, B, np.where(Y == y0-8, 4, 2))
    mets(a, ell(a, cx, cy-2, r, r), PAILLE, np.where((X+Y) % 5 == 0, 1, 2)); e = ell(a, cx, cy, r, r); q = np.hypot(X-cx, Y-cy); an = np.arctan2(Y-cy, X-cx); lum = (X-cx)-(Y-cy); mets(a, e, PAILLE, np.where(lum > 12, 4, np.where(lum < -14, 2, 3))); co = e & (np.floor(an*16/math.pi) % 4 == 0) & (q > r-4); a[co, :3] = rgb(PAILLE)[1]
    R, W = rgb(gam('8c1c14 b83020 d85038')), rgb(gam('b8a888 e8dcc4 fffaf0')); k = 1+(lum > 9)*1-(lum < -10)*1; d = e & (q < 12.6); a[d, :3] = 0; d = e & (q < 11.6)
    a[d, :3] = np.where(((q < 3.7) | ((q >= 6.7) & (q < 9.5)))[..., None], R[k], W[k])[d]
    F = ('.....kk.', '...kkVvk', '...kVvk.', '...kcvVk', '..kck.k.', '.kck....', 'kck.....', '.k......')
    for u, v in (((1, 0), (-6, 5)), ((-2, -2), (7, 3), (3, 8)), ((0, 2),))[var]: lettres(a, cx+u+3, cy+v-6, F, dict(V=T_[3], v=T_[2], c=B[3]))
    sol(a, ell(a, cx-7, y0-1, 17, 5)); return fini(a, cx, y0)
@functools.lru_cache(None)
def butte(w=34):
    """le mur qui arrête les flèches, derrière les cibles : la brique du royaume, son couronnement, deux piliers à boule d'or"""
    L = [mur(-w, w, -8, 0, 0, 34), pave(-w-1, w+1, -9, 2, 0, 6, CREME, 'maconne', h=6, l=21, g=groupe(), dt=1), pave(-w-1, w+1, -10, 2, 34, 39, CREME, 'maconne', h=5, l=23, g=groupe(), dt=1)]
    for s in (-1, 1): L += [pave(s*w-6, s*w+6, -9, 3, 0, 42, CREME, 'maconne', h=8, l=14, g=groupe(), dt=1), pave(s*w-7.5, s*w+7.5, -10.5, 4.5, 42, 45, CREME, 'bord', g=groupe(), dt=1)]+boule(s*w, -3, 48)
    return RP.rends(L, 160, 110, bas=20)
def sol_lice(im, m, cx, cy, pays, cadre):
    """le sol : le gravier clair des jardins, ratissé, une bordure de pierre et de brique, le cercle de duel de dalles claires"""
    import sols as SO, cour_du_roi as CR
    s = CR.Sol(im, m, cx, cy, pays, cadre); X, Y, o, E = s.X, s.Y, s.o, s.E; q = np.hypot(X-cx, (Y-cy)/PC.APLATI); G = PC.hx('7a6a4c a08e68 c2b083 d8c89c ece0ba'); v = PC.tire(np.floor((X+np.floor(Y/3)*2)/4), np.floor(Y/3)); n = np.array(SO.cel(43, 26, .5)); n = n[Y.astype(int) % n.shape[0], X.astype(int) % n.shape[1]]
    o[m] = G[np.clip(2+(n > .55)+(v > .93)-(v < .07), 0, 4)][m]; an = np.arctan2((Y-cy)/PC.APLATI, X-cx); s.ourlet(12, 7); z = m & (E >= 19) & (E < 22); o[z] *= .82
    for a, b, T, k in ((62, 74, s.C, 20), (74, 80, s.B, 40), (57, 62, s.B, 32)): z = m & (q >= a) & (q < b); PC.taille(o, z, 51e5+a*1000+np.floor((an+math.pi)/(2*math.pi)*k), T, 5 if T is s.C else 4, 1, 1)
    z = m & ((q >= 80) & (q < 82) & (Y > cy) | (q >= 54.5) & (q < 57) & (Y < cy)); o[z] *= .82; return s.fin()
PIECES = dict(tribune=tribune, armes=armes, homme=mannequin, homme2=lambda: mannequin(-1), cible1=cible, cible2=lambda: cible(1), cible3=lambda: cible(2), butte=butte)
if __name__ == '__main__':
    I = [f()[0] for f in PIECES.values()]; I = [i.crop(i.getbbox()) for i in I]; o = Image.new('RGBA', (sum(i.width+10 for i in I)+10, max(i.height for i in I)+20), (194, 176, 131, 255)); x = 10
    for i in I: o.alpha_composite(i, (x, o.height-10-i.height)); x += i.width+10
    o.save(sys.argv[1])
