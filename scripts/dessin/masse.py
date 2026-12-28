"""De la maçonnerie de n'importe quelle forme, vue d'en haut : chaque couche dit où elle est au sol et entre quelles hauteurs ; ce qu'on voit, les traits, les ombres portées se calculent.
À l'écran : y = Y - Z, la lumière vient d'en haut à droite. Une seule règle, donc un rempart, une tour, un pont ou un ponton tournent dans tous les sens sans être redessinés.
Une matière ne donne jamais des pixels mais des PIÈCES (une pierre, une tuile) : une pièce a un seul ton, son joint est un trait continu tracé à l'écran entre deux pièces, et une pièce trop petite pour se lire se fond dans sa voisine. Sans ça, une surface penchée ou ronde fait des damiers et des rayures (R, 27/12 : « slop »)."""
import sys; sys.dont_write_bytecode = True
import math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import volumes as V
from facades import MOELLON, TAILLE, PIERRE
from arbres import gam
arr = lambda P: np.array(P, np.uint8)[:, :3]; H_ = V.hasard(17); lit = lambda t: np.zeros(0) if t is None else t
def cale(m, dy, dx, vide=0):
    o = np.full_like(m, vide); h, w = m.shape
    if abs(dy) < h and abs(dx) < w: o[max(dy, 0):h+min(dy, 0), max(dx, 0):w+min(dx, 0)] = m[max(-dy, 0):h-max(dy, 0), max(-dx, 0):w-max(dx, 0)]
    return o
def lisse(m, n=1):
    """le bord d'une tache, sans pixel qui traîne"""
    for _ in range(n): m = sum(cale(m.astype(np.int8), a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)) >= 5
    return m
def hache(k, g=0): k = (np.asarray(k, np.int64)*7919+g*104729+13) % 1000003; return ((k*k+k*31) % 1000003 % 1000)/1000.
class Masse:
    def __init__(s, x0, y0, x1, y1): s.x, s.y = int(x0), int(y0); s.w, s.h = max(0, int(x1)-s.x), max(0, int(y1)-s.y); s.Y, s.X = np.mgrid[s.y:s.y+s.h, s.x:s.x+s.w].astype(float); s.L = []; s.zero = np.zeros((s.h, s.w)); s.apres = []
    def ajoute(s, M, z0, z1, peint, g=0, nx=0., plein=None, pente=False):
        """M : où, au sol ; z0, z1 : de quelle hauteur à quelle hauteur ; peint(q) : les pièces ou les couleurs ; g : le groupe (un trait noir entre deux groupes) ; nx : la face regarde à droite (1) ou à gauche (-1) ; plein(z) : ce qui est percé ; pente : le dessus est penché (un toit)"""
        f = lambda a: np.broadcast_to(np.asarray(a, float), (s.h, s.w)); s.L.append((M, f(z0), f(z1), peint, g, f(nx), plein, pente)); return s
    def rend(s, ombre=.55):
        """l'image, la profondeur de chaque pixel (son Y au sol), et l'ombre qu'elle jette sur le sol"""
        haut = int(max(l[2][l[0]].max() if l[0].any() else 0 for l in s.L)); qui = np.full((s.h, s.w), -1); Z = np.zeros((s.h, s.w)); libre = np.ones((s.h, s.w), bool); sol = np.zeros((s.h, s.w), bool); boites = []
        for M, z0, z1, *_ in s.L:
            ys, xs = np.nonzero(M); boites.append((ys.min(), ys.max()+1, xs.min(), xs.max()+1, z0[M].min(), z1[M].max()) if len(ys) else None)
        GR = np.array([l[4] for l in s.L]+[-9])
        for z in range(haut, -1, -1):
            for i, (M, z0, z1, _, _, _, plein, _) in enumerate(s.L):
                if boites[i] is None or not boites[i][4] <= z <= boites[i][5]: continue
                a, b, c, d, _, _ = boites[i]; m = M[a:b, c:d] & (z0[a:b, c:d] <= z) & (z <= z1[a:b, c:d])
                if plein is not None: m &= plein(z)[a:b, c:d]
                k = max(0, z-a); m = m[k:]; A = np.s_[a+k-z:b-z, c:d]
                if m.size: t = m & libre[A]; qui[A][t] = i; Z[A][t] = z; libre[A][t] = False
                if z % 3 == 0 and z and GR[i] < 90: dy, dx = round(z*.26), round(z*.5); m0 = M[a:b, c:d] & (z0[a:b, c:d] <= z) & (z <= z1[a:b, c:d]); y1, x0 = min(s.h, b+dy), max(0, c-dx); sol[a+dy:y1, x0:d-dx] |= m0[:y1-a-dy, x0+dx-c:] if d-dx > 0 and y1 > a+dy else False
        vu = qui >= 0; im = np.zeros((s.h, s.w, 4), np.uint8); ys, xs = np.nonzero(vu); z = Z[vu].astype(int); G = np.minimum(ys+z, s.h-1); q = qui[vu]; prof = np.full((s.h, s.w), -1.); prof[vu] = G; dessus = np.zeros((s.h, s.w), bool); C = np.zeros((len(ys), 3))
        ID = np.full((s.h, s.w), -1, np.int64); TN = np.zeros((s.h, s.w)); pal, suite, nb = {}, [], 0
        for i, (M, z0, z1, peint, g, nx, _, pente) in enumerate(s.L):
            k = np.nonzero(q == i)[0]
            if not len(k): continue
            a, b = G[k], xs[k]; zk = z[k]; d = zk >= np.floor(z1[a, b]-.001); gy = a.astype(float)
            if pente:      # entre deux rangs du sol : où ce pixel touche vraiment le toit
                a2 = np.minimum(a+1, s.h-1); saut = z1[a, b]-z1[a2, b]; p = M[a2, b] & (saut < 14); gy = np.where(p, a+np.clip((z1[a, b]-zk)/(1+np.maximum(saut, 0)), 0, 1), gy); d |= p
            dessus[ys[k], b] = d; r = peint(dict(g=a, gy=gy, x=b, X=b+s.x, Y=a+s.y, Z=zk, haut=d, face=~d, nx=nx[a, b], z1=z1[a, b]))
            if isinstance(r, dict):
                u, inv = np.unique(np.asarray(r['id'], np.int64)*2+d, return_inverse=True); ID[ys[k], b] = inv+nb; TN[ys[k], b] = r['ton']; pal[i] = (r, u, nb); nb += len(u); suite.append((i, k))
            else: C[k] = r
        if nb: C = s.pieces(C, ID, TN, qui, vu, ys, xs, q, G, pal, suite, nb)
        # l'ombre d'une tour sur le mur d'à côté : on remonte vers la lumière
        noir = np.zeros(len(ys), bool)
        for k in range(5, 95, 4):
            a, b, c = np.clip(G-round(k*.26), 0, s.h-1), np.clip(xs+round(k*.5), 0, s.w-1), z+k
            for M, z0, z1, *_ in s.L: noir |= M[a, b] & (z0[a, b] <= c) & (c <= z1[a, b])
        n2 = np.zeros((s.h, s.w), bool); n2[vu] = noir; noir = lisse(n2, 2)[vu]
        C[noir] *= .74; im[vu] = np.concatenate([np.clip(C, 0, 255), np.full((len(ys), 1), 255)], 1).astype(np.uint8)
        gr = GR[qui]; trait = np.zeros((s.h, s.w), bool); P = np.where(vu, prof, -999)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):      # entre deux groupes, le trait est toujours du même côté : il ne saute pas, il ne double pas
            a, b, v = cale(P, dy, dx), cale(gr, dy, dx), cale(vu, dy, dx); trait |= vu & (~v | (b != gr) & (gr > b) | ((b == gr) & (a < P-9)))
        im[trait] = (0, 0, 0, 255); PE = np.array([l[7] for l in s.L]+[False])[qui]; arete = dessus & ~PE & ~trait & cale(~dessus & vu, -1, 0) & (cale(gr, -1, 0) == gr); im[arete, :3] = np.minimum(255, im[arete, :3]*1.22+8).astype(np.uint8)
        for f in s.apres: f(im, prof, qui)
        return Image.fromarray(im), prof+s.y, sol & ~vu
    def pieces(s, C, ID, TN, qui, vu, ys, xs, q, G, pal, suite, nb):
        ID, ton, J, Fi = assemble(ID, qui, TN, nb)
        for i, k in suite: r = pal[i][0]; y, x = ys[k], xs[k]; t = nuance(ID[y, x], ton, J[y, x], Fi[y, x], r.get('alea', (.14, .9)), r.get('filet', True), r.get('joint', 0)+(TN[y, x] > 2.4)); c = arr(r['P'])[t].astype(float); C[k] = r['plus'](c) if 'plus' in r else c
        return C
def assemble(ID, qui, TN, nb):
    """des numéros de pièces à l'écran : les trop petites se fondent dans leur plus grande voisine ; le ton moyen de chacune ; les joints (un pixel, continu) ; le filet clair en haut et à droite"""
    for _ in range(5):
        yy, xx = np.nonzero(ID >= 0); v = ID[yy, xx]; n = np.bincount(v, minlength=nb); x0, x1, y0, y1 = np.full(nb, 9999), np.zeros(nb, int), np.full(nb, 9999), np.zeros(nb, int); np.minimum.at(x0, v, xx); np.maximum.at(x1, v, xx); np.minimum.at(y0, v, yy); np.maximum.at(y1, v, yy)
        petit = (n > 0) & ((n < 16) | (x1-x0 < 3) | (y1-y0 < 3)); m = petit[np.maximum(ID, 0)] & (ID >= 0)
        if not m.any(): break
        mieux, taille = ID.copy(), np.zeros(ID.shape, int)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): a = cale(ID, dy, dx, -1); t = np.where((a >= 0) & (cale(qui, dy, dx, -1) == qui) & (a != ID), n[np.maximum(a, 0)], 0); o = m & (t > taille); mieux[o] = a[o]; taille[o] = t[o]
        if (mieux == ID).all(): break
        ID = mieux
    n = np.bincount(ID[ID >= 0], minlength=nb); som = np.bincount(ID[ID >= 0], weights=TN[ID >= 0], minlength=nb); J = np.zeros(ID.shape, bool)
    for dy, dx in ((1, 0), (0, 1)): a = cale(ID, dy, dx, -1); J |= (ID >= 0) & (a >= 0) & (a != ID) & (cale(qui, dy, dx, -1) == qui)
    return ID, np.round(som/np.maximum(n, 1)-1e-6), J, (ID >= 0) & ~J & (cale(J, 1, 0) | cale(J, 0, -1))
def nuance(v, ton, J, Fi, alea, filet=True, joint=0): h = hache(v, 3); t = ton[v]-(h < alea[0])+(h > alea[1]); t = np.where(Fi & filet, t+1, t); return np.clip(np.where(J, joint, t), 0, 4).astype(int)
def dallage(M, ID, TN, alea=(.14, .9), filet=True, joint=0):
    """des pièces posées à plat (une route, un tablier de planches) : le ton de chaque pixel là où M est vrai"""
    I = np.full(M.shape, -1, np.int64); u, inv = np.unique(np.asarray(ID)[M].astype(np.int64), return_inverse=True); I[M] = inv; I, ton, J, Fi = assemble(I, M.astype(int), np.where(M, TN, 0.)*1., len(u)); return np.where(M, nuance(np.maximum(I, 0), ton, J, Fi, alea, filet, joint), 0) if len(u) else np.zeros(M.shape, int)
# ─── les matières ───
def ton(P, t): return arr(P)[np.clip(t, 0, len(P)-1).astype(int)].astype(float)
def sur_(A, q): h_, w_ = A.shape[0]-1, A.shape[1]-1; a = np.clip(np.floor(q['gy']).astype(int), 0, h_); b = np.minimum(a+1, h_); f = q['gy']-np.floor(q['gy']); x = np.clip(q['x'], 0, w_); return A[a, x]*(1-f)+A[b, x]*f
def rangs_(u, v, h, l, g):
    """à quelle pierre on est : des rangs de h, des pierres de l à peu près, une sur trois coupée en deux"""
    k = np.floor(v/h).astype(int); a = u+(k % 2)*l/2+H_[k % 97, (g+1) % 97]*l*.5; i = np.floor(a/l).astype(int); f = a-i*l; coupe = H_[(k*3+g) % 97, i % 97] < .34; return (k+900)*20000+(i+5000)*2+(coupe & (f > l*.5))
def macon(P, U_, W_, h=9, l=19, calme=1, g=5, dessus=None, plus=None, dalle=(13, 21)):
    """des pierres en rangs : U_ : le long du mur, W_ : en travers ; plus(q, u, w, c) : ce qu'on ajoute sur la face"""
    def f(q):
        u, w = sur_(U_, q), sur_(W_, q); c = q['haut']; i = np.where(c, rangs_(w+800, u+3000, dalle[1], dalle[0], g+2) if 0 else rangs_(u+3000, w+800, dalle[0], dalle[1], g+2), rangs_(u+3000, q['Z'], h, l, g)); t = np.where(c, 2.6, 2-(q['nx'] < -.35)*1.+(q['nx'] > .35)-(q['Z'] < 5)); r = dict(id=i, ton=t, P=dessus or P, joint=1 if 0 else 0, alea=(.13, .95)); r['P'] = P
        if plus: r['plus'] = lambda c: plus(q, u, w, c)
        return r
    return f
def planches(P, U_, W_, lame=8, long=70, g=4, debout=False):
    """des planches : posées en travers (le dessus d'un pont) ; debout ou couchées, sur une face"""
    def f(q):
        u, w = U_[q['g'], q['x']], W_[q['g'], q['x']]; d, c = V.bois(w+500, u+3000, g, lame); a = ton(P, np.where(c, 0, 2+d+((np.floor((u+3000)/lame) % 3) == 1)*1-(H_[(np.floor((u+3000)/lame) % 97).astype(int), 7] < .25))); d, c = V.bois(u+500, q['Z'], g+1, 7) if not debout else V.bois(q['Z']+90, u+3000, g+1, 7); b = ton(P, np.where(c, 0, 1+d-(q['nx'] < -.35)+(q['nx'] > .35))); return np.where(q['haut'][:, None], a, b)
    return f
def lames(P, U_, W_, lame=12, long=90, g=4):
    """un tablier de planches, droit ou de biais : chaque planche est une pièce d'un seul ton, avec deux ou trois veines franches"""
    def f(q):
        u, w = sur_(U_, q)+3000, sur_(W_, q)+3000; k = np.floor(u/lame).astype(int); w = w+H_[k % 97, g]*long*3; j = np.floor(w/long).astype(int); v = np.floor(w/21).astype(int); a = H_[(k*7+v) % 97, (v+g) % 97]
        veine = q['haut'] & (a < .5) & (np.abs(u-k*lame-lame*(.3+a*.8)) < .62) & (w-v*21 < 7+a*22)
        return dict(id=np.where(q['haut'], k*400+j, 9*10**6+k), ton=np.where(q['haut'], 2, 1), P=P, joint=0, alea=(.24, .8), plus=lambda c: np.where((veine | q['haut'] & (np.floor(u-k*lame) == 1))[:, None], np.where(veine, .8, 1.13)[:, None]*c, c))      # un fil clair sur un bord : une planche n'est jamais un aplat
    return f
def modele(m, L, hx, hy, z0, z1, P, t=2, g=0, ou=True):
    """de petits blocs tous pareils (corbeaux, créneaux, balustres), posés un par un et modelés : le côté du jour, le côté de l'ombre, le dessous ; jamais un aplat dans un cadre noir (R, 27/12)"""
    DX = np.full((m.h, m.w), 99.); N_ = np.zeros((m.h, m.w), int)
    for i, (x, y) in enumerate(L):
        x, y = round(x)-m.x, round(y)-m.y; a, b, c, d = max(0, y-hy), y+hy+1, max(0, x-hx), x+hx+1
        if b > 0 and d > 0 and a < m.h and c < m.w: DX[a:b, c:d] = np.arange(c, min(d, m.w))[None, :]-x; N_[a:b, c:d] = i*7+x
    Z0, Z1 = np.broadcast_to(np.asarray(z0, float), DX.shape), np.broadcast_to(np.asarray(z1, float), DX.shape)
    def f(q):
        i = q['g'], q['x']; dx, z, n = DX[i], q['Z'], N_[i]; h = Z1[i]-Z0[i]; v = np.where(q['haut'], t+1+(dx >= hx-1)-(dx <= -hx+1), t+(dx >= hx-1)-(dx <= -hx+1)-(z < Z0[i]+2)); v = np.where(~q['haut'] & (h > 8) & (hx > 3) & (np.floor(z-Z0[i]) == 6) & (np.abs(dx) < hx-1), t-1, v); v = np.where(~q['haut'] & (h > 8) & (hx > 3) & (np.floor(z-Z0[i]) == 5) & (np.abs(dx) < hx-1), t+1, v); return ton(P, v)
    m.ajoute((DX < 90) & ou, z0, z1, f, g)
def sphere(m, dx, dy, zc, r, P, g=0):
    """une boule, ronde à l'écran : quatre tons en croissant, la lumière en haut à droite"""
    e = np.sqrt(np.clip(1-(dx/r)**2-(dy/(r*.7))**2, 0, 1))*r*.7
    def f(q): i = q['g'], q['x']; v = dx[i]/r*.62-(dy[i]-(q['Z']-zc))/r*.72; return ton(P, 2+(v > .3)+(v > .68)-(v < -.22)-(v < -.6))
    m.ajoute(e > 0, zc-e, zc+e, f, g, pente=True)
def uni(P, t=2, haut=3): return lambda q: ton(P, np.where(q['haut'], haut, t-(q['nx'] < -.35)+(q['nx'] > .35)))
def rangs(P, A_, R_, pas=6, n=22, R=50):
    """un toit pointu : des rangs de tuiles qui tournent autour de la pointe ; A_ : l'angle, R_ : la distance au centre ; n : combien de tuiles au bord"""
    def f(q):
        u, v = A_[q['g'], q['x']], sur_(R_, q); k = np.floor((R-v)/pas).astype(int); m = np.where(k*pas > R*.62, n//2, n); i = np.floor(((u+math.pi)/(2*math.pi)+(k % 2)*.5/m)*m).astype(int) % m; s_ = np.sin(u); return dict(id=(k+9)*100+i, ton=2+1.3*s_+.35*(np.cos(u) < 0), P=P, alea=(.16, .88), joint=0)
    return f
