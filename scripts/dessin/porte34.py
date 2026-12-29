"""La porte de trois quarts (28/12) : tout le châtelet est tourné, tours comprises. Rien n'est penché : chaque pierre est posée sur la pente nette du pixel art, deux pixels de côté pour un vers le bas.
a : le long de la porte (vers la droite et vers nous) ; b : en profondeur (vers la droite et vers le fond) ; z : la hauteur. sens = 1 : elle regarde le sud-ouest ; -1 : le sud-est (la même, retournée, le jour refait : il vient toujours de droite).
python3 porte34.py sortie.png"""
import sys; sys.dont_write_bytecode = True
import os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import fort as FO
from base import hx, cerne, affine, colle, doubles
from briques import MURS, VT
from arbres import gam
FER = np.array(hx('1c212c 3a4456 5c6a82 94a2b8'))
PAYS = dict(plaines=(VT, '0c3a1c 145428 1d7038 2c8c48 46a862'), montagnes=(gam('3a0a10 5e1218 8a1c20 b03028 d65a48'), '3c0c12 5c1218 80181e a42a2a c84a40'),
            port=(gam('1c1040 30206a 4a3094 6a48bc 9474dc'), '1e1244 2e1c62 44308a 5e44ac 8468cc'), guilde=(gam('4a2c0a 7a4a10 b07418 d89a2c f4c860'), '3a2410 543618 704a22 8c6230 ac8248'))      # les tuiles, le drap ; la guilde : des toits dorés, un drap brun
COTE, EP, H_T, LG, H_P = 40, 36, 158, 200, 108      # le côté d'une tour ; l'épaisseur du mur ; la hauteur d'une tour ; la longueur entre les tours ; la hauteur du mur de la porte
OUV, PIED, FLECHE = 176, 32, 54      # l'ouverture : sa largeur, la hauteur des pieds de l'arc, celle de l'arc au-dessus
W, H = LG+3*COTE+28, 384; OX, OY = COTE+14, 242
Y, X = np.mgrid[:H, :W]; P = X-OX
ton = lambda c, k: np.clip(np.array(c)*k, 0, 255).astype(int)
class Porte:
    def __init__(s, sens=1, pays='montagnes'): s.sens, s.pays, s.nom = sens, PAYS[pays], pays; s.T = np.array(MURS[pays][0]); s.D, s.M, s.C, s.L = [np.array(q) for q in MURS[pays][1]]; s.SOL = np.array([s.C, (s.M*.8+s.C*.2).astype(int), s.L]); s.o = np.zeros((H, W, 4), int); s.kso, s.kse = (.88, 1.1) if sens > 0 else (1.1, .8)      # la face de devant, la face de côté : celle qui regarde vers la droite prend le jour
    # ─── les trois faces d'un bloc ───
    def so(s, a, b, w, z0, z1): u = P-a-b; v = OY+(a-b)//2+u//2-Y; return (u >= 0) & (u < w) & (v >= z0) & (v < z1), u, v
    def se(s, a, b, w, z0, z1): u = P-a-b; v = OY+(a-b)//2-1-u//2-Y; return (u >= 0) & (u < w) & (v >= z0) & (v < z1), u, v
    def dessus(s, a0, a1, b0, b1, z): Z = Y+z-OY; A, B = P//2+Z, P//2-Z; return (A >= a0) & (A < a1) & (B >= b0) & (B < b1), A, B
    def pose(s, q, trait=True): colle(s.o, cerne(q) if trait else q, 0, 0)
    def neuf(s): return np.zeros((H, W, 4), int)
    def briques(s, q, face, g, haut):
        """la brique de la muraille, vue de biais : les mêmes rangs, des briques un peu plus courtes, tout sur des pas de deux pixels"""
        m, u, v = face; r = random.Random(g); w, h = int(u[m].max())+1, haut; t = np.zeros((h, w, 3), int); y = k = 0
        while y < h:
            e = (7, 6)[k % 2]; x = -2*r.randint(1, 5); k += 1
            while x < w:
                l = 2*r.randint(6, 10); c = r.choices((3, 2, 4), (6, 3, 2))[0]; t[y:y+e, max(0, x):max(0, x+l)] = s.T[c]
                if r.random() < .4: t[y:y+1, max(0, x+2):max(0, x+2*int(l*r.uniform(.25, .4)))] = s.T[5]
                t[y+e-1:y+e, max(0, x):max(0, x+l)] = s.T[1]; x += l; t[y:y+e, max(0, x-1):max(0, x)] = s.T[1]
            y += e
        q[m, :3] = t[np.clip(haut-1-v[m], 0, h-1), u[m]]; q[m, 3] = 255
    def bloc(s, a0, a1, b0, b1, z0, z1, trait=True):
        """un bloc de pierre claire : le dessus au jour, une face de chaque côté"""
        q = s.neuf(); t, A, B = s.dessus(a0, a1, b0, b1, z1); f, u, v = s.so(a0, b0, a1-a0, z0, z1); g, u2, v2 = s.se(a1, b0, b1-b0, z0, z1); q[t, :3] = s.C; q[f, :3] = ton(s.M, s.kso+.1); q[g, :3] = ton(s.M, s.kse+.1)
        q[t & ((B >= b1-2) if s.sens > 0 else (A < a0+2)), :3] = s.L; q[f & (v == z1-1), :3] = s.D; q[g & (v2 == z1-1), :3] = s.D if s.sens < 0 else s.C
        if s.sens > 0: q[g & (u2 >= b1-b0-2) & (v2 < z1-1), :3] = s.C; q[f & (u < 2), :3] = s.D
        else: q[g & (u2 >= b1-b0-2), :3] = s.D
        q[t | f | g, 3] = 255; s.pose(q, trait)
    # ─── la tour ───
    def tour(s, a, b, g):
        c = COTE; q = s.neuf(); F, G = s.so(a, b, c, 0, H_T), s.se(a+c, b, c, 0, H_T); s.briques(q, F, g, H_T); s.briques(q, G, g+1, H_T)
        for (m, u, v), bouts in ((F, (0, 1)), (G, (1, 0))):      # les pierres d'angle : une longue, une courte, qui tournent l'angle
            for i, z in enumerate(range(12, H_T-24, 9)):
                for k in (0, 1):
                    l = 12 if (i+k+bouts[0]) % 2 else 8; w = (u < l) if k == 0 else (u >= c-l); n = m & w & (v >= z) & (v < z+8); q[n, :3] = s.M; q[n & (v == z+7), :3] = s.C; q[n & (v == z), :3] = s.D; q[n & ((u == l-1) if k == 0 else (u == c-l)), :3] = s.D
        for (m, u, v), k in ((F, s.kso), (G, s.kse)): q[m, :3] = ton(q[m, :3], k); q[m & (v > H_T-20), :3] = ton(q[m & (v > H_T-20), :3], .62); n = m & (v > H_T-27) & (v <= H_T-20); q[n, :3] = ton(q[n, :3], .82)
        n = G[0] & (G[1] == 0) if s.sens > 0 else F[0] & (F[1] == c-1); q[n, :3] = ton(q[n, :3], 1.18); s.pose(q)
        s.bandeau(a-2, b-2, c+4, 12, g)
    def bandeau(s, a, b, c, h, g):
        """le pied de la tour : un rang de pierres qui dépasse"""
        q = s.neuf(); t, A, B = s.dessus(a, a+c, b, b+c, h); q[t & ((B < b+2) | (A >= a+c-2)), :] = (*s.C, 255)
        for (m, u, v), k, d in ((s.so(a, b, c, 0, h), s.kso+.08, 8), (s.se(a+c, b, c, 0, h), s.kse+.08, 14)):
            q[m, :3] = s.M; q[m & (v == h-1), :3] = s.C; q[m & (v == 0), :3] = s.D; q[m & ((u+d) % 18 == 0), :3] = s.D; q[m & ((u+d) % 18 > 0) & ((u+d) % 18 < 7) & (v == h-1), :3] = s.L; q[m, :3] = ton(q[m, :3], k); q[m, 3] = 255
        s.pose(q)
    def toit(s, a, b, g):
        """le toit : quatre pans, on en voit deux ; ses rangs de tuiles suivent la gouttière, l'arête est droite"""
        c = COTE+8; a, b = a-4, b-4; q = s.neuf(); xl = a+b; u = P-xl; yl = OY+(a-b)//2-H_T+3; g_ = (u >= 0) & (u < c); d_ = (u >= c) & (u < 2*c); i = np.where(g_, u, 2*c-1-u); bas = yl+i//2; v = bas-Y; m = (g_ | d_) & (v >= 0) & (v < i+i//2+1)
        so, se = (2, 3) if s.sens > 0 else (3, 1); t = np.where(g_, so, se); rg, br = v//9, v % 9; clair = np.where(g_, s.sens < 0, s.sens > 0); w = u+rg*8
        t = np.where((br == 8) & ((w+rg*10) % 26 < 14) & clair, np.minimum(4, t+1), t); t = np.where(((br == 0) & (v > 0)) | ((w % 14 == 0) & (br < 5) & (br > 0)), t-1, t); t = np.where((u == c) if s.sens > 0 else (u == c-1), 4, t); q[m, :3] = np.array([list(k)[:3] for k in s.pays[0]])[t[m]]; q[m, 3] = 255
        q[m & (v < 2), :3] = ton(q[m & (v < 2), :3], .72); s.pose(q); x, y = OX+xl+c, yl-c
        o = np.zeros((11, 8, 4), int); o[1:10, 1:7] = (*hx('f0c048')[0], 255); o[1:5, 3:6, :3] = hx('fff0a0')[0]; o[1:10, 1, :3] = o[1:10, 6 if s.sens < 0 else 1, :3] = hx('9c5c10')[0]; o[(1, 1), (1, 6), 3] = 0; colle(s.o, cerne(o), x-4, y-6)
    # ─── le mur de la porte ───
    def mur(s, b0, part):
        q = s.neuf(); F = m, u, v = s.so(0, b0, LG, 0, H_P); s.briques(q, F, 9, H_P); cx, R = LG/2-.5, OUV/2
        n = m & (v > H_P-6); q[n, :3] = ton(q[n, :3], .6); n = m & (v <= H_P-6) & (v > H_P-12-(u//14*5 % 3)); q[n, :3] = ton(q[n, :3], .8); q[m, :3] = ton(q[m, :3], s.kso)
        arc = lambda e, x: PIED+(FLECHE+e)*np.sqrt(np.maximum(0, 1-((x//2*2+.5-cx)/(R+e))**2)); dans = lambda e, x, y: (np.abs(x-cx) <= R+e) & (y < arc(e, x)) & (y >= 0)
        trou = m & dans(0, u, v); an = np.degrees(np.arctan2((v-PIED)*R/FLECHE, u-cx)); k = np.where(v < PIED, np.where(u < cx, 20+v//11, 40+v//11), (an+7.5)//15).astype(int)      # la pierre de chaque point : les pieds, puis les claveaux
        an_ = m & dans(11, u, v) & ~trou; T = np.array([ton(s.M, 1), ton(s.C, .92), ton((s.M+s.C)//2, .95)]); q[an_, :3] = T[k[an_] % 3]; bord = an_ & (k != np.roll(k, -1, 1)) & np.roll(an_, -1, 1) | an_ & (v < PIED) & (v % 11 == 0); q[bord, :3] = s.D
        haut = an_ & ~np.roll(an_, 1, 0) & (v >= PIED); q[haut & ~bord, :3] = ton(s.C, 1.1);  q[an_, :3] = ton(q[an_, :3], s.kso+.1); q[trou] = 0
        # sous la voûte : la pierre du passage, vue par la tranche ; puis la herse ; puis la route, dans l'ombre
        prof, kf = np.full(m.shape, -1), np.zeros(m.shape, int); large = lambda x, y: (np.abs(x-cx) <= R) & (y < arc(0, x))
        for t in range(0, EP, 2):      # on remonte de deux pixels en deux pixels, le long du passage, jusqu'à la pierre de l'arc
            z = trou & (prof < 0) & ~large(u-t-2, OY-b0//2+(u-t-2)//2-(t+2)//2-Y); prof[z] = t+2; yy, xx = np.nonzero(z); kf[z] = k[np.clip(yy+(t+2)//2, 0, H-1), np.clip(xx-t-2, 0, W-1)]
        vj = OY+(12-b0)//2-1-(u-12)//2-Y; jamb = (prof >= 0) & (vj >= 0)      # le pied du flanc remonte vers le fond, avec la route
        prof[~jamb] = -1; bas_ = jamb & (vj < PIED); kf[bas_] = 20+vj[bas_]//11; kd = np.where(kf % 2 == 0, 14, 24); col = T[kf % 3]; j_ = jamb & (((kf != np.roll(kf, -1, 0)) & np.roll(jamb, -1, 0)) | (u-12 == kd) & (vj < PIED+20)); col = np.where(j_[..., None], s.D, col)
        t = u-12; col = (col*np.where(t < 8, .8, np.where(t < 20, .66, .52))[..., None]*(1 if s.sens > 0 else .85)).astype(int); q[jamb, :3] = col[jamb]; q[jamb, 3] = 255
        # le passage est à l'ombre, puis l'ombre du mur, puis la route au jour
        vu = trou & ~jamb; B = P//2-(Y-OY)-b0; ar = arc(0, u)-v; voile = np.where(B > EP+18, 70, np.where(B > EP, 115, np.where(B > 9, 175, np.where(B > 3, 145, 95)))); voile = np.where(ar < 6, np.maximum(voile, 150), voile); q[vu, :3] = (8, 8, 16); q[vu, 3] = voile[vu]
        G = 14; ug, vg = u-G, OY+(0-b0)//2+(u-G)//2-G//2-Y; ok = trou & ((prof < 0) | (prof > G)) & dans(0, ug, vg); w = (ug-4) % 14; bout = 40; pt = np.where((w == 5) | (w == 8), 3, 0); ba = ok & (w >= 5) & (w <= 8) & (vg >= bout+pt) & (arc(0, (ug-4)//14*14+10) > 58) & (arc(0, (ug-4)//14*14+10+G) > 62)      # pas de bout de barreau tout seul au pied de l'arc
        for j, c_ in ((5, 0), (6, 1), (7, 2), (8, 0)): q[ba & (w == j)] = (*FER[c_], 255)
        for z in (48, 62, 76): t_ = ok & (vg >= z) & (vg < z+5) & (arc(0, ug) > z+8); q[t_] = (*FER[1], 255); q[t_ & ((vg == z) | (vg == z+4)), :3] = FER[0]; q[t_ & (vg == z+3), :3] = FER[2]; q[t_ & (vg > z) & (vg < z+4) & ((w == 6) | (w == 7)) & (vg > z+1), :3] = FER[3]
        n = ok & (arc(0, ug)-vg < 5) & (q[..., :3].sum(-1) > 60); q[n, :3] = ton(q[n, :3], .6)
        if part == 'passage':
            q[~jamb] = 0; pied = np.roll(jamb, 1, 0) & ~jamb & (vj < 0) | np.roll(jamb, 1, 1) & ~jamb & (vj >= -1) & trou; q[pied] = (0, 0, 0, 255); s.pied = pied; colle(s.o, q, 0, 0); return
        q[jamb & ~(ba | (q[..., 3] == 0)) & ~np.isin(q[..., 0]*65536+q[..., 1]*256+q[..., 2], [int(f[0])*65536+int(f[1])*256+int(f[2]) for f in FER])] = 0      # la herse passe devant le flanc
        # le trait : le tour du mur, et le bord de l'ouverture
        plein = m & ~trou; vide = np.roll(trou, 1, 1) | np.roll(trou, -1, 1) | np.roll(trou, -1, 0) | np.roll(trou, 1, 0); q[plein & vide] = (0, 0, 0, 255); p = q.copy(); p[trou] = (1, 1, 1, 255); c_ = cerne(p.copy()); ext = (c_[..., 3] > 0) & (p[..., 3] == 0); sous = ext & np.roll(trou, 1, 0); q[ext & ~sous] = (0, 0, 0, 255); colle(s.o, q, 0, 0)
    def ronde(s, b0, devant):
        """le chemin de ronde : ses dalles, un parapet et ses merlons de chaque côté"""
        b1 = b0+EP
        if not devant: s.dalles(b0, b1)
        for b, n in ([(b0, 7)] if devant else [(b1-8, 6)]):      # aucun merlon n'est coupé par la tour de devant
            s.bloc(0, LG, b, b+8, H_P, H_P+3)
            for k in range(n): s.bloc(8+26*k, 24+26*k, b, b+8, H_P+3, H_P+14)
    def dalles(s, b0, b1):
        q = s.neuf(); t, A, B = s.dessus(0, LG, b0, b1, H_P); q[t, :3] = s.SOL[0]; mi = (b0+b1)//2; q[t & (B == mi), :3] = s.SOL[1]; r = np.where(B > mi, 0, 17); j = (A+r) % 34; q[t & (j == 0) & (B != mi), :3] = s.SOL[1]; q[t & (j > 2) & (j < 13) & ((B == mi-1) | (B == b1-9)), :3] = s.SOL[2]; q[t, 3] = 255; n = t & (B >= b1-12); q[n, :3] = ton(q[n, :3], .7); s.pose(q)
    def biaise(s, a, b, z):
        """la porte d'un mur en diagonale, au bout du chemin de ronde de la porte : un encadrement de pierre qui ressort du mur, et tout suit la pente : seuil, montants, linteau, planches, pentures (R, 28/12 : « les autres c'était déjà bon »). a : le plan du mur, b : son premier bord (26 de large), z : le seuil"""
        J, P_, H_ = 4, 18, 32; e = 2; T_ = np.array(hx('3a2010 6a3c1e 8a5228 aa7038')); k = min(1.06, max(.86, s.kse)); q = s.neuf(); m, u, v = s.se(a, b+J, P_, z, z+H_); q[m, :3] = T_[2]; w = u
        q[m & (w % 5 == 4), :3] = T_[0]; q[m & (w % 5 == 0), :3] = T_[3]; q[m & (w % 5 == 3), :3] = T_[1]
        for h in (6, 23): n = m & (v >= z+h) & (v < z+h+4) & ((w < P_-5) if s.sens > 0 else (w > 4)); q[n, :3] = FER[2]; q[n & (v == z+h+3), :3] = FER[3]; q[n & (v == z+h), :3] = FER[0]; q[n & (v == z+h+1+(w % 2)) & (w % 5 == 2), :3] = FER[-1]
        n = m & (v >= z+14) & (v < z+18) & ((w >= P_-5) & (w < P_-2) if s.sens > 0 else (w >= 2) & (w < 5)); q[n, :3] = hx('e0a838')[0]; q[n & (v == z+14), :3] = hx('9c5c10')[0]; q[m & (v >= z+H_-4), :3] = ton(q[m & (v >= z+H_-4), :3], .55); n = m & ((w < 2) if s.sens > 0 else (w >= P_-2)); q[n, :3] = ton(q[n, :3], .62); q[m, :3] = ton(q[m, :3], k); q[m, 3] = 255; s.pose(q)
        def pierres(b0, b1, z0, z1, d):      # un bloc de pierre et ses joints : ils suivent la pente aussi
            s.bloc(a, a+d, b0, b1, z0, z1); g, u2, v2 = s.se(a+d, b0, b1-b0, z0, z1); return g, u2, v2
        for b0 in (b+J+P_, b):
            g, u2, v2 = pierres(b0, b0+J, z, z+H_, e); s.o[g & ((v2-z) % 11 == 10) & (v2 < z+H_-1), :3] = s.D; s.o[g & ((v2-z) % 11 == 9) & (v2 < z+H_-1), :3] = ton(np.array([s.C]), s.kse+.1)[0]
        pierres(b-1, b+2*J+P_+1, z-3, z, e+1); g, u2, v2 = pierres(b-1, b+2*J+P_+1, z+H_, z+H_+8, e+1); n = g & ((u2 == 9) | (u2 == 18)) & (v2 < z+H_+7); s.o[n, :3] = s.D
    def de_face(s, a, b, z):
        """là où un mur vu de côté arrive sur l'angle de la tour : la petite porte de la muraille (`fort.petite_porte`), bien de face, au bout du chemin de ronde ; un petit bloc de pierre posé devant l'angle, dont le dessus rejoint les deux faces (R, 28/12 : « une porte classique », « en haut », le contour en pierre de muraille). (a, b) : le milieu du seuil ; z : le chemin de ronde"""
        D_ = np.array(FO.petite_porte(FO.style(s.nom))).astype(int); D_ = D_ if s.sens > 0 else D_[:, ::-1]; h, w = D_.shape[:2]; x, y = OX+a+b, OY+(a-b)//2-z; x0, y0 = x-w//2, y-h+1; q = s.neuf(); n = np.zeros((H, W), bool); coin = LG+COTE
        for X_ in range(x0+1, x0+w-1): n[max(0, OY+coin//2-(z+h-2)-abs(X_-OX-coin)//2):y0+1, X_] = True      # le dessus du bloc : du haut de la porte jusqu'à la tour, à cette hauteur-là
        G_ = ('LLLL.LLLLLDLLLL..LLLLDLLL.LLLL', 'CCCCCCMMCCDCCCCCCCCCCDCCCCCCMC', 'CMMCCCCCCCDCCCCCCCCCCDCMMCCCCC', 'CCCCCCCCCCDCCCCCCCCCCDCCCCCCCC', 'DDDDDDDDDDDDDDDDDDDDDDDDDDDDDD', 'LLLCCDLLLCCCCCCCCCCCCCCLLDLLLL', 'CCCMCDCCCCCCCCCCCCCCCCCCCDCMCC', 'CMCCCDCCCCCCCCCCCCCCCCCCCDCCCM', 'DDDDDDDDDDDDDDDDDDDDDDDDDDDDDD', 'LLLCCDLLLCCCCCCCCCCCCCCLLDLLLL')      # le dessus du bloc, du bord vers la tour : deux rangs de dalles, leurs joints, des éclats (R, 28/12 : « un chouillas de texture »)
        for j in range(1, 16):
            for i in range(1, w-1):
                if n[y0-j, x0+i]: q[y0-j, x0+i, :3] = {'M': ton(s.C, .84), 'C': ton(s.C, .95), 'D': ton(s.M, .78), 'L': s.L, '.': s.C}[G_[(j-1) % 10][i-1]]
        o_ = n & ~np.roll(n, 2, 0); q[o_, :3] = ton(q[o_, :3], .74); q[n, 3] = 255; s.pose(q); colle(s.o, D_, x0, y0)
    def banniere(s, a, b, z, w=22, h=60):
        """la bannière, pendue à la face de devant : le même drap, les mêmes ors, la même bête (`fort.TETE34`), vus de biais"""
        q = s.neuf(); m, u, v = s.so(a, b, w, z-h, z); y = z-1-v; cx = w/2-.5; O = np.array(hx('7a4a10 b87a1c e0a838 f8d070')); V = np.array(hx(s.pays[1])); fin = h-1-np.abs(u-cx).astype(int); n = m & (y < fin); pli = np.array([1, 1, 2, 2, 2, 2, 1, 1, 2, 2, 3, 3, 2, 2, 2, 2, 3, 3, 3, 3, 2, 2, 3, 3]); pli = pli[:w] if s.sens > 0 else pli[:w][::-1]; q[n, :3] = V[pli[u[n]]]
        d_ = n & ((u < 2) | (u >= w-2) | (y > fin-5)); jour = (u > cx) == (s.sens > 0); q[d_, :3] = O[np.where(jour, 2, 1)[d_]]; q[n & ((y == fin-4) | (u == 2) | (u == w-3)) & (u > 1) & (u < w-2), :3] = O[0]; q[n & (y < 5), :3] = ton(q[n & (y < 5), :3], .7); q[n, 3] = 255
        G = FO.TETE34[s.nom].split('|'); G = np.array([list(g+g[::-1]) for g in G]); L = G.shape[1]; x_, y_ = u-(w-L)//2, y-(13 if len(G) > 20 else 16); d = n & (x_ >= 0) & (x_ < L) & (y_ >= 0) & (y_ < len(G)); g = np.full(n.shape, '.'); g[d] = G[y_[d], x_[d]]
        T = dict(D=O[np.where(y_ < 9, 2, 1)+jour], I=O[0], W=np.where(jour[..., None], (255, 244, 214), (232, 210, 160)), E=V[0], N=V[0])
        for k, c in T.items(): z_ = g == k; q[z_, :3] = np.broadcast_to(c, q[..., :3].shape)[z_]
        s.pose(q); q = s.neuf(); m, u, v = s.so(a-1, b, w+2, z-2, z+2); q[m, :3] = O[2]; q[m & (v == z+1), :3] = O[3]; q[m & (v == z-2), :3] = O[1]; q[m, 3] = 255; s.pose(q)
    def couches(s, b0=4):
        """du fond vers nous : la tour du fond et le flanc du passage ; le mur, sa herse et son ombre (quelqu'un dans le passage se pose avant) ; le parapet de devant et la tour de devant (un garde du rempart se pose avant)"""
        c, O = COTE, []
        def fin(): O.append(affine(s.o, s.D)); s.o = s.neuf()
        s.tour(-c, 0, 4); s.biaise(0, 9, H_P); s.toit(-c, 0, 4); s.banniere(9-c, 0, H_T-24); s.mur(b0, 'passage'); fin()
        s.mur(b0, 'mur'); s.ronde(b0, 0); fin(); s.ronde(b0, 1); s.tour(LG, 0, 6); s.de_face(LG+COTE+2, -2, H_P-39); s.toit(LG, 0, 6); s.banniere(LG+3, 0, H_T-24); fin(); t = s.neuf(); [colle(t, q, 0, 0) for q in O]
        for x, y in doubles(t): q = next(q for q in O[::-1] if q[y+1, x+1, 3] == 255); q[y+1, x+1, :3] = s.D      # un trait double, d'une couche à l'autre
        return [FO.img(q if s.sens > 0 else q[:, ::-1]) for q in O]
    def rend(s):
        o = Image.new('RGBA', (W, H)); [o.alpha_composite(q) for q in s.couches()]; return o
    def ou(s, a, b, z=0): x = OX+a+b; return (x if s.sens > 0 else W-1-x), OY+(a-b)//2-z      # un point du châtelet, dans son image
if __name__ == '__main__':
    o = Image.new('RGBA', (2*W+20, H), (46, 106, 34, 255))
    for i, k in enumerate((1, -1)): o.alpha_composite(Porte(k).rend(), (i*(W+20), 0))
    o.convert('RGB').save(sys.argv[1]); print(o.size)
