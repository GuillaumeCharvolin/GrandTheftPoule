"""La muraille choisie (27/12) : brique sombre et pierre verte (B1), contreforts, fenêtre allumée. Ses pièces et leur assemblage ; jamais de mur en biais.
python3 fort.py → art/kit/muraille.png"""
import sys; sys.dont_write_bytecode = True
import os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import kit_mur as KM, kit_styles as KS, kit_falaise as KF
from kit_styles import nuance, cerne, colle, hx, NUIT, VERTG, affine, creneaux
STYLE = dict(KS.B_['B1'], nom='La muraille des plaines', fenetre=1); HAUT = 66; EP = 23; R_T = 42      # la hauteur du mur ; la demi-épaisseur d'un côté ; la demi-largeur d'une tour, toit compris
img = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def pan(s, w, g=1, av=None, ar=None, bouts=(0, 0), dehors=False, tours=(0, 0), trou=None):
    """un mur qui nous fait face, d'une tour à l'autre. av, ar : où vont les merlons de devant et de derrière ; bouts : ce bout se voit (à gauche, à droite) ; dehors : la face extérieure, avec ses contreforts ; tours : une tour à ce bout ; trou : pas de parapet ici, un escalier y arrive"""
    av, ar = av or (0, w), ar or (0, w); a = np.zeros((106, w, 4), int); d, m, c, l = s['bord']; M = KS.merlon(s); P = 32; dv, de = (creneaux(av[0], trou[0], P)+creneaux(trou[1], av[1], P) if trou else creneaux(*av, P)), creneaux(*ar, P)
    b = np.zeros((11, w, 4), int); b[6:, :, :3] = m; b[8:, :, :3] = d; b[6:, :, 3] = 255; colle(a, cerne(b), 0, 0)
    for x in de: colle(a, M[:10], x-1, 0)
    a[10:36, :, :3] = s['sol'](w, 26, g); a[10:36, :, 3] = 255; f = a[10:14, :, :3]; nuance(f, np.ones(f.shape[:2], bool), -2)
    a[36] = (0, 0, 0, 255); a[37:39, :, :3] = c; a[39, :, :3] = m; a[37:40, :, 3] = 255; f = s['face'](w, 66, g).copy(); KS.rang_clair(f, 56, 66, s['bord']); X = np.arange(w); Y = np.arange(66)[:, None]*np.ones(w, int)
    nuance(f, Y < 4, -2); nuance(f, (Y >= 4) & (Y < 9+(X//7*5 % 4)), -1); nuance(f, Y > 62, -1); a[40:, :, :3] = f; a[40:, :, 3] = 255; a[40, :, :3] = np.minimum(a[40, :, :3], d//2); a[105] = (0, 0, 0, 255)
    for x in dv: colle(a, M, x-1, 25)
    f = a[..., :3]; YY, XX = np.mgrid[:106, :w]
    if tours[1]: bd = w-KM_R-13; nuance(f, (XX > bd+(YY//9 % 2)) & (YY > 39) & (YY < 105), -2); nuance(f, (XX > bd+5) & (YY > 10) & (YY < 36), -1)      # l'ombre de la tour sur le mur, à gauche d'elle
    a = np.pad(a, ((0, 4), (0, 0), (0, 0)))
    if dehors:
        L = av[1]-av[0]; n = round(L/96); vides = [(p+18+q)//2 for p, q in zip(dv, dv[1:])]
        for x in sorted({min(vides, key=lambda v: abs(v-(av[0]+L*(i+1)/(n+1)))) for i in range(n)}) if vides else []:
            z = a[50:105, max(0, x-13):x-8, :3]; z[:] = (z*.7).astype(int); colle(a, KS.contrefort(s), x-8, 48)
    for k, x in ((0, 0), (1, w-1)):
        if bouts[k]: a[7:106, x] = (0, 0, 0, 255)
    return img(affine(a, d))
KM_R = 37      # la demi-largeur du corps d'une tour
def cote(s, h, g=None, dr=None):
    """un mur vu d'en haut, qui vient vers nous : les dalles au milieu, un parapet et ses merlons de chaque côté. g, dr : d'où à où va le parapet de gauche, de droite (plus court là où un autre mur s'ouvre)"""
    d, m, c, l = s['bord']; w = 2*EP; a = np.zeros((h, w, 4), int); sol = s['sol'](max(h, 60), 26, 2).transpose(1, 0, 2)[:h]; a[:, 10:36, :3] = sol; a[:, 10:36, 3] = 255
    for x, (u, v) in ((0, g or (0, h)), (36, dr or (0, h))):
        if v <= u: continue
        a[u:v, x:x+10, 3] = 255; a[u:v, x+1:x+9, :3] = m; a[u:v, x+7:x+9, :3] = c; a[u:v, [x, x+9], :3] = 0
        if x: a[u:v, 33:36, :3] = (sol[u:v, 23:26]*.72).astype(int)      # l'ombre du parapet de droite, qui tombe à gauche
        else: a[u:v, 10:12, :3] = d; a[u:v, 12, :3] = m
        for y in creneaux(u, v, 32, 20) if v-u > 30 else []:
            a[y:y+21, x:x+10, :3] = 0; a[y+1:y+15, x+1:x+9, :3] = c; a[y+1:y+4, x+4:x+9, :3] = l; a[y+1:y+9, x+7:x+9, :3] = l; a[y+15:y+20, x+1:x+9, :3] = m; a[y+15, x+1:x+9, :3] = d; a[y+16:y+20, x+1:x+3, :3] = d
    return img(affine(a, d))
def pilier(s, w=14, h=21):
    """le pilier d'angle : là où deux murs se rejoignent, les deux rangées de créneaux finissent sur lui"""
    d, m, c, l = s['bord']; a = np.zeros((h, w, 4), int); a[..., 3] = 255; a[1:13, 1:-1, :3] = c; a[1:3, 4:-1, :3] = l; a[1:9, -3:-1, :3] = l; a[13, 1:-1, :3] = d; a[14:-1, 1:-1, :3] = m; a[14:-1, 1:4, :3] = d; a[14:-1, -2, :3] = c; a[[0, 0, -1, -1], [0, -1, 0, -1], 3] = 0; return img(a)
def porte(s, w=228, ouv=180):
    """la porte : un arc bas en pierres claires, la herse relevée dans son ombre, le chemin de ronde plus haut que celui du mur ; dessous, c'est vide, la route passe"""
    d, m, c, l = s['bord']; H = 134; a = np.zeros((H, w, 4), int); t = np.array(pan(s, w, 5, (18, w-18), (18, w-18))).astype(int); a[:40] = t[:40]; f = s['face'](w, H-40, 9).copy(); KS.rang_clair(f, H-50, H-40, s['bord']); Y, X = np.mgrid[:H, :w]; a[40:, :, :3] = f; a[40:, :, 3] = 255; F = a[..., :3]; nuance(F, (Y > 40) & (Y < 45), -2); nuance(F, (Y >= 45) & (Y < 50+(X//7*5 % 4)), -1); a[40, :, :3] = d//2
    cx = w/2-.5; R = ouv/2; ay, e = 90, 28; arc = lambda D: ay-(e+D)*np.sqrt(np.maximum(0, 1-((X-cx)/(R+D))**2)); A = np.abs(X-cx); dans = (A <= R) & (Y >= arc(0)); tour_ = (A <= R+10) & (Y >= arc(10)) & ~dans
    an = np.degrees(np.arctan2((ay-Y)*R/e, X-cx)) % 360; bas = Y >= ay; k = np.where(bas, 40+(Y-ay)//12, (an//12)).astype(int); joint = np.where(bas, (Y-ay) % 12 == 11, np.abs(an % 12-6) > 5.4); T = np.array([m, c, (np.array(m)+c)//2])[k % 3]; F[tour_] = T[tour_]; F[tour_ & joint] = d; q = tour_ & (Y < arc(10)+1.6) & ~bas & ~joint; F[q] = l; q = tour_ & bas & (X > cx) & (A > R+8); F[q] = l; q = tour_ & bas & (X < cx) & (A > R+8); F[q] = d
    a[dans] = 0; p = np.pad(a[..., 3] > 0, 1, mode='edge'); z = (~p[:-2, 1:-1] | ~p[2:, 1:-1] | ~p[1:-1, :-2] | ~p[1:-1, 2:]) & (a[..., 3] > 0) & (Y > 45); a[z] = (0, 0, 0, 255)
    fin = ay+2; h_ = dans & (Y < fin); c_ = (X-int(cx-R)) % 12; g_ = (Y-58) % 10; a[h_] = (*hx('100e16')[0], 255); fer = hx('2c3240 4c566c 8490a8'); b = h_ & np.isin(c_, (4, 5, 6)) & (Y < fin-6); a[b, :3] = fer[1]; a[b & (c_ == 6), :3] = fer[2]; a[b & (c_ == 4), :3] = fer[0]; b = h_ & (g_ < 2) & (Y < fin-8); a[b, :3] = fer[0]; a[b & (g_ == 0), :3] = fer[1]
    pt = h_ & (Y >= fin-6); a[pt] = 0; q = pt & (np.abs(c_-5) <= (fin-Y)//3); a[q] = (*fer[1], 255); a[q & (c_ == 5)] = (*fer[2], 255); a[H-1, a[H-1, :, 3] > 0] = (0, 0, 0, 255)
    im = img(affine(a, d)); KM.drap(im, int(cx), 38); return im
def tour(s, haute=0, ronde=False):
    """ronde : un chemin de ronde arrive devant elle ; à la place de la fenêtre, la porte par où passent les gardes"""
    a, x, y = KS.tour(dict(s, fenetre=0) if ronde else s, corps=104+haute); a = a.astype(int)
    if ronde: p = petite_porte(s); colle(a, p, x-p.shape[1]//2, y-66-p.shape[0]+1)
    return img(a), x, y
def petite_porte(s, w=20, h=27):
    """une porte de bois sous un arc de pierre claire, à la taille d'une personne"""
    d, m, c, l = s['bord']; B = hx('4a2a14 6e4220 8c5a2c a87440'); a = np.zeros((h, w, 4), int); Y, X = np.mgrid[:h, :w]; cx = w/2-.5; arc = lambda r: (np.abs(X-cx) <= r) & (Y >= r-np.sqrt(np.maximum(0, r*r-(X-cx)**2))+(w/2-1-r)+1); g, i = arc(w/2-1), arc(w/2-4)
    a[g] = (*m, 255); q = g & (X > cx) & ~arc(w/2-2); a[q, :3] = c; q = g & (X < cx) & (Y > 9) & ~arc(w/2-2); a[q, :3] = d; k = np.round(X-cx+.5).astype(int)
    a[i, :3] = B[2]; a[i & (k % 4 == 0), :3] = B[0]; a[i & (k % 4 == 3), :3] = B[3]; a[i & (Y < 9), :3] = (a[i & (Y < 9), :3]*.68).astype(int); a[i & np.isin(Y, (12, 20)), :3] = hx('3a4252')[0]; bord = i & ~arc(w/2-5); a[bord, :3] = 0; a[h-1, a[h-1, :, 3] > 0] = (0, 0, 0, 255); return cerne(a)
def montee(s, w=64):
    """l'escalier du rempart : ses marches à lui, dans la pierre claire du mur"""
    n = np.array(KF.escalier(w)).astype(int); g = n[..., :3].mean(-1); d, m, c, l = s['bord']; T = np.array([(0, 0, 0), d*.72, d, m, c, l]).astype(int); k = np.digitize(g, (24, 78, 108, 150, 196)); n[..., :3] = T[k]; n[54:68, 21:28] = n[54:68, 30:37]; return img(affine(n, d))
class Fort:
    """une place forte : le tracé (des coins à angle droit, dans le sens des aiguilles), une porte ou plusieurs. Une tour aux angles qui sortent et de chaque côté d'une porte ; aux angles rentrants, les chemins de ronde se rejoignent"""
    def __init__(f, coins, portes=(), montees=(), s=STYLE): f.c, f.p, f.m, f.s = coins, portes, montees, s
    def pose(f, c):
        s, n = f.s, len(f.c); im = lambda y, I, x, Y: c.mets(y, lambda K: K.alpha_composite(I, (int(x), int(Y)))); O = []; c.mets(-999, lambda K: KM.ombre(K, O)); PO = porte(s); pw = PO.width; T, tx, ty = tour(s); G, gx, gy = tour(s, 14); T_ = tour(s, 0, True)[0]; mo = montee(s); mw = mo.width; PI = pilier(s)
        sort = lambda i: (lambda p, q, z: (q[0]-p[0])*(z[1]-q[1])-(q[1]-p[1])*(z[0]-q[0]) > 0)(f.c[i-1], f.c[i], f.c[(i+1) % n]); S = {f.c[i]: sort(i) for i in range(n)}; bas = {}      # à un angle rentrant : le côté part-il vers nous (1) ou vient-il du fond (-1) ?
        for i in range(n):
            (xa, ya), (xb, yb) = f.c[i], f.c[(i+1) % n]
            if xa == xb: bas[xa, min(ya, yb)], bas[xa, max(ya, yb)] = 1, -1
        for i in range(n):
            (xa, ya), (xb, yb) = f.c[i], f.c[(i+1) % n]
            if ya == yb:
                dehors = xb < xa; (a, A), (b, B) = sorted(((xa, f.c[i]), (xb, f.c[(i+1) % n]))); N = [(x-pw//2, x+pw//2) for x, y in sorted(f.p) if y == ya and a < x < b]; X = [a]+[v for q in N for v in q]+[b]
                for k in range(0, len(X), 2):
                    u, v = X[k], X[k+1]; tg, td = S[A] if k == 0 else 1, S[B] if k == len(X)-2 else 1; pg, pd = k > 0, k < len(X)-2; u0, v0 = u-(0 if tg else EP), v+(0 if td else EP); w = v0-u0; tr = next(((x-mw//2+2-u0, x+mw//2-2-u0) for x, y in f.m if y == ya and u0 < x < v0), None)
                    bord = lambda T_ok, P_ok, C_, sens: (18+R_T if P_ok else R_T+1) if T_ok else 47 if bas[C_] == sens else 13      # où commencent les merlons : après la tour, après l'autre mur, ou après le pilier d'angle
                    G_, D_ = bord(tg, pg, A, 1), bord(td, pd, B, 1); g_, d_ = bord(tg, pg, A, -1), bord(td, pd, B, -1)
                    im(ya, pan(s, w, 3+i*5+k, (G_, w-D_), (g_, w-d_), (not tg, not td), dehors, (tg, td and not pd), tr), u0, ya-106)
                    O.append([(u0, ya-2), (v0, ya-2), (v0-9, ya+9), (u0-9, ya+9)])
                for u, v in N: im(ya+1, PO, u, ya-134); O.append([(u+20, ya-56), (v-20, ya-56), (v-20, ya-10), (u+20, ya+8)])
            else:
                x = xa; a, b = sorted((ya, yb)); O.append([(x-EP, a-20), (x-EP, b), (x-62, b-36), (x-62, a-20)]); h, fin = a-60 if S[x, a] else a-92, b-HAUT if S[x, b] else b-84; g, dr = [0, fin-h], [0, fin-h]
                # un angle rentrant : le parapet du dehors va jusqu'au pilier du coin, celui du dedans s'arrête à l'autre mur ; un pilier à chacun des deux
                for y, haut in ((a, 1), (b, 0)):
                    if S[x, y]: continue
                    droite = [q for q in f.c if q[1] == y and q[0] != x and abs(f.c.index(q)-f.c.index((x, y))) in (1, n-1)][0][0] > x; de, di = (g, dr) if droite else (dr, g); X = (x-EP-1, x+EP-13); X = X if droite else X[::-1]; k = 0 if haut else 1
                    de[k], di[k] = (0, 27) if haut else (b-84-h, b-108-h)
                    for q, dy in zip(X, (-7, 21) if haut else (21, -7)): im(y+.6+(dy > 0)*.1, PI, q, y-106+dy)
                im(a+9 if S[x, a] and S[x, b] else b+.5 if not S[x, b] else a+.5, cote(s, fin-h, g, dr), x-EP, h)
                if S[x, a]: c.mets((a+9 if S[x, b] else b+.5)+.05, lambda K, x=x, h=h: (KM.ombre(K, [(x-EP+1, h), (x+EP-2, h), (x+EP-2, h+3), (x-EP+1, h+3)]), K.paste((0, 0, 0, 255), (x-EP, h-1, x+EP, h))))
        for x, y in f.c:
            if S[x, y]: T0 = T_ if bas[x, y] == 1 else T; O.append([(x+6, y+7), (x-34, y+7), (x-76, y-20), (x-76, y-52), (x-34, y-60)]); im(y+8, T0, x-tx, y+6-ty)
        for x, y in f.m: O.append([(x-mw//2, y), (x+mw//2-8, y), (x+mw//2-8, y+33), (x-mw//2-12, y+33)]); im(y+34, mo, x-mw//2, y-82)      # il part du chemin de ronde et finit au sol, devant le mur
        for x, y in f.p:
            for X in (x-pw//2-18, x+pw//2+18): im(y+12, G, X-gx, y+10-gy)
def planche():
    o = Image.new('RGBA', (760, 420), (46, 106, 34, 255)); T, tx, ty = tour(STYLE); G, gx, gy = tour(STYLE, 14); o.alpha_composite(pan(STYLE, 230, 3, dehors=True), (12, 14)); o.alpha_composite(pan(STYLE, 230, 8), (12, 140)); o.alpha_composite(cote(STYLE, 150), (262, 14)); o.alpha_composite(porte(STYLE), (12, 268)); o.alpha_composite(T, (330, 230-ty)) if ty <= 230 else o.alpha_composite(T.crop((0, ty-230, T.width, T.height)), (330, 0)); o.alpha_composite(G.crop((0, gy-230, G.width, G.height)), (470, 0)); H, hx_, hy = tour(STYLE, 0, True); o.alpha_composite(H.crop((0, hy-230, H.width, H.height)), (600, 0)); o.alpha_composite(montee(STYLE), (270, 268)); return o
def controle(im, sauf=()): return [p for p in KS.doubles(np.array(im)) if not any(a <= p[0] <= c and b <= p[1] <= d for a, b, c, d in sauf)]
if __name__ == '__main__':
    o = planche(); o.convert('RGB').save(os.path.join(KS.ART, 'kit', 'muraille.png')); print(o.size)
    for n, p in (('pan dehors', pan(STYLE, 230, 3, dehors=True)), ('pan dedans', pan(STYLE, 230, 8)), ('côté', cote(STYLE, 150)), ('porte', porte(STYLE)), ('tour', tour(STYLE)[0]), ('tour haute', tour(STYLE, 14)[0]), ('tour, porte', tour(STYLE, 0, True)[0]), ('montée', montee(STYLE)), ('pilier', pilier(STYLE))): print(n, len(controle(p)), controle(p)[:6])
