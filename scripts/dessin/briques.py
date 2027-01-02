"""La brique sombre et la pierre verte : la matière de la muraille choisie (27/12), ses dalles, ses créneaux, sa tour, ses contreforts. `fort.py` les assemble."""
import sys; sys.dont_write_bytecode = True
import os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import functools
import numpy as np
from PIL import Image, ImageDraw
from base import hx, nuance, cerne, colle, affine
from arbres import gam
# la pierre de chaque royaume, choisie par lui (28/12) : la brique (7 tons, du joint à l'éclat), la pierre claire (4 tons) ; tout ce qui est maçonné chez lui s'y prend (murs, portes, escaliers, culées, bas des maisons)
MURS = {'plaines': (hx('2a1a12 3e281a 583a28 684632 78543c 9c7450 c09870'), hx('5c4c34 8c7a58 b8a67c e0d2a8')),      # brique de terre, pierre crème
        'port': (hx('1c182c 2a2440 3c3458 483f68 564c78 7a6ea0 a094c0'), hx('545e72 828ca0 b0bac8 e0e8ee')),      # brique violette, pierre de sel
        'montagnes': (hx('141a30 1e2844 2c3a5e 36466e 42547e 6478a4 8ea2c8'), hx('525c68 848e9a b4bec8 e6eef4')),      # ardoise bleue, pierre de neige
        'guilde': (hx('1e140e 302116 47321f 563e28 654a32 8a6a48 b08e66'), hx('5e4220 8e6a34 bc9650 e6cc8c'))}      # brique brune, pierre de miel
MURS['hors'] = MURS['guilde']
MURS['ruine'] = (hx('2c2a2c 4a4648 5c5654 6c6664 7c756f 9c9288 b2a898'), hx('4a4648 6c6664 8e867e b2a898'))      # la pierre grise des maisons en ruine (`volumes.PIERRE`)
MURS['cheminée'] = (hx('3c1610 662a1a 7a3822 8c4428 9c5030 b87040 cc8650'), hx('4a4648 6c6664 8e867e b2a898'))      # la brique rouge de leurs cheminées (`volumes.BRIQUE`), sur un pied de pierre
def cinq(pays):
    """les deux mêmes matières en cinq tons, pour les pièces en volume (`volumes.py`)"""
    T, B = [np.array(q, float) for q in MURS[pays]]; f = lambda *L: [(*(int(min(255, v)) for v in q), 255) for q in L]
    return f(T[0]*.88, T[1], T[3], (T[4]+T[5])/2, (T[5]+T[6])/2), f(B[0]*.83, (B[0]+B[1])/2, (B[1]+B[2])/2, B[2]*1.06, B[3])
def brique(w, h, g=1, hauts=(7, 6, 7, 6), longs=(15, 25), part=.45, T=MURS['plaines'][0]):
    """des briques en rangs : trois tons voisins, un filet de jour sur une brique sur deux, jamais jusqu'au bout"""
    r = random.Random(g); a = np.zeros((h, w, 3), int); y = k = 0
    while y < h:
        H = hauts[k % len(hauts)]; x = -r.randint(2, longs[0]); k += 1
        while x < w:
            L = r.randint(*longs); c = r.choices((3, 2, 4), (6, 3, 2))[0]; a[y:y+H, max(0, x):max(0, x+L)] = T[c]
            if r.random() < part: a[y:y+1, max(0, x+1):max(0, x+int(L*r.uniform(.5, .85)))] = T[5]
            a[y+H-1:y+H, max(0, x):max(0, x+L)] = T[1]; a[y:y+H, max(0, x+L-1):max(0, x+L)] = T[1]; x += L
        y += H
    return a
def dalles(t, j, l):
    def f(w, h, g=1):
        a = np.zeros((h, w, 3), int)+t; m = h//2; a[m] = j
        for x in range(10, w, 34): a[:m, x:x+1] = j; a[m:, x+17:x+18] = j; a[1:2, x+2:x+12] = l; a[m+1:m+2, x+19:x+28] = l
        return a
    return f
def rang_clair(a, y0, y1, bord, g=0):
    """un rang de pierres claires dans la matière : il tourne avec elle"""
    d, m, c, l = bord; a[y0:y1] = m; a[y0] = c; a[y1-1] = d
    for i, x in enumerate(range(5+g*7, a.shape[1], 21)):
        a[y0:y1, x] = d; a[y0, x+1:x+8] = l
        if i % 3 == 1: a[y0+1:y1-1, x+1:x+21] = (np.array(m)*.88).astype(int)
def contrefort(s, h=58, w=15):
    """un contrefort : la brique du mur, un chapeau de pierre en pente, un pied clair"""
    d, m, c, l = s['bord']; a = np.zeros((h+2, w+2, 4), int); f = s['face'](w, h, 11); f[:, :4] = (f[:, :4]*.8).astype(int); f[:, -2:] = np.minimum(255, f[:, -2:]*1.18).astype(int); f[:9] = c; f[:2] = l; f[7:9] = m; f[9:11] = s['brique'][0]; f[-8:] = m; f[-8] = c; f[-2:] = d; a[1:-1, 1:-1, :3] = f; a[1:-1, 1:-1, 3] = 255; a[1:4, 1:3, 3] = 0; a[1:4, -3:-1, 3] = 0; a[1:2, 3:4, 3] = 0; return cerne(a)
VT = gam('0a2c16 12481f 1c6a30 2f8c44 58b060')
def merlon(s, w=18, h=15):
    """un merlon : son dessus au jour, sa face d'un ton plus sombre ; ouvert en bas"""
    d, m, c, l = s['bord']; Y, X = np.mgrid[:h, :w]; ep = 5; a = np.zeros((h, w, 4), int); a[..., 3] = 255
    a[..., :3] = m; a[Y < ep, :3] = c; a[(Y < 2) & (X > w*.45), :3] = l; a[(Y < ep) & (X >= w-3), :3] = l; a[(Y >= ep) & (X < 3), :3] = d; a[Y == ep, :3] = d; a[(Y > ep) & (X >= w-2), :3] = c
    q = np.zeros((h+1, w+2, 4), int); q[1:, 1:-1] = a; return cerne(q)
def creneaux(x0, x1, P, l=18):
    """des merlons répartis entre deux bouts : aucun n'est coupé, le même vide partout"""
    n = max(1, round((x1-x0-8)/(P-4))); v = (x1-x0-n*l)/(n+1); return [round(x0+v*(i+1)+l*i) for i in range(n)]
def tour(s, w=74, corps=None):
    """la tour, carrée ou ronde, son toit pointu, ses angles de pierre claire, sa fenêtre allumée. Rend l'image et son pied. (Terrasse, cône, étage de bois : `archives/kit_styles.py`)"""
    corps = corps or s.get('corps', 104); W, H = 150, 250; cx, b = W//2, H-10; y0 = b-corps; r = w//2; a = np.zeros((H, W, 4), int); Y, X = np.mgrid[:H, :W]; d, m, c, l = s['bord']; D = (X-cx+.5)/r; dans = np.abs(D) < 1; rond = s['tour'] == 'ronde'; sag = np.round(7*np.sqrt(np.maximum(0, 1-D**2))).astype(int) if rond else 0*X
    tx = s['face'](260, corps+20, 4); s.get('bandes') and [rang_clair(tx, corps+6-y, corps+13-y, s['bord'], y) for y in (30, 51, 72)]; V = np.clip(Y-y0-sag+7, 0, corps+19); U = (130+np.arcsin(np.clip(D, -1, 1))*r*1.0).astype(int) if rond else np.clip(130+X-cx, 0, 259); corps_ = dans & (Y >= y0-4) & (Y < b+sag-(0 if rond else 0)); a[corps_, :3] = tx[V[corps_], U[corps_]]; a[corps_, 3] = 255; k = ((V//7) % 2)*.07; f = a[..., :3]
    if rond: nuance(f, corps_ & (D < -.74+k), -2); nuance(f, corps_ & (D >= -.74+k) & (D < -.25+k), -1); nuance(f, corps_ & (D > .38+k) & (D < .82), 1)
    else: nuance(f, corps_ & (X < cx-r+5), -1); nuance(f, corps_ & (X >= cx+r-4), 1)
    nuance(f, corps_ & (Y-sag < y0+16), -2); nuance(f, corps_ & (Y-sag >= y0+16) & (Y-sag < y0+22), -1); nuance(f, corps_ & (Y-sag > b-7), -1); cerne(a)
    if s.get('socle'):      # le pied : un rang de pierres qui dépasse de trois pixels
        e = r+3; De = (X-cx+.5)/e; se = np.round(7*np.sqrt(np.maximum(0, 1-De**2))).astype(int) if rond else 0*X; q = np.zeros_like(a); ty = np.zeros((12, 2*W, 3), int); rang_clair(ty, 0, 12, s['bord'], 1); vy = Y-(b-11)-se; z = (np.abs(De) < 1) & (vy >= 0) & (vy < 12); q[z, :3] = ty[vy[z], X[z]]; q[z, 3] = 255; f = q[..., :3]
        if rond: nuance(f, z & (De < -.6), -2); nuance(f, z & (De >= -.6) & (De < -.15), -1)
        else: nuance(f, z & (X < cx-e+6), -1)
        colle(a, cerne(q), 0, 0)
    if s['haut'] in ('pyramide', 'hourd'):
        e = r+(6 if s['haut'] == 'pyramide' else 9); F = y0+2; pr = 34; hp = s.get('hp', 46)
        ap = (cx, F-pr//2-hp); q = np.zeros_like(a); T_ = np.array([list(v)[:3] for v in s['toit']]); im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im); dr.polygon([(cx-e, F-pr), ap, (cx-e, F)], fill=1); dr.polygon([(cx+e-1, F-pr), ap, (cx+e-1, F)], fill=3); dr.polygon([(cx-e, F), ap, (cx+e-1, F)], fill=2); P_ = np.array(im); v = (F-Y)/(pr/2+hp); rg = ((F-Y+200)//9); br = (F-Y+200) % 9
        z = P_ > 0; tn = np.where(P_ == 1, 1, np.where(P_ == 3, 3, 2)); jt = z & (br == 0); tu = z & (((X-cx+rg*6) % 13) == 0) & (br < 5) & (P_ == 2); ha = z & (br == 8) & (P_ >= 2) & (((X+rg*17) % 29) < 15); tn = np.where(jt | tu, tn-1, np.where(ha, np.minimum(4, tn+1), tn)); ar = z & (np.roll(P_, 1, 1) != P_) & (np.roll(P_, 1, 1) > 0); tn = np.where(ar, 4 if s['haut'] == 'pyramide' else 3, tn); q[z, :3] = T_[tn[z]]; s.get('arete') and q.__setitem__((ar, slice(0, 3)), hx('f0c048')[0]); s.get('arete') and q.__setitem__((z & (F-Y < 3) & (P_ == 2), slice(0, 3)), hx('d09024')[0]); q[z, 3] = 255; colle(a, cerne(q), 0, 0)
        o = np.zeros((9, 7, 4), int); o[1:8, 1:6] = (*hx('f0c048')[0], 255); o[1:4, 3:5, :3] = hx('fff0a0')[0]; o[1:8, 1, :3] = hx('9c5c10')[0]; o[(0, 0, -1, -1), (0, -1, 0, -1)] = 0; colle(a, cerne(o), ap[0]-3, ap[1]-5)
    if s.get('chaine'):      # les angles en pierres claires, une longue, une courte
        for i, y in enumerate(range(y0+22, b-(16 if s.get('socle') else 3), 9)):
            l_ = 13 if i % 2 else 8
            for x in (cx-r, cx+r-l_): a[y:y+8, x:x+l_, :3] = m; a[y, x:x+l_, :3] = c; a[y+7, x:x+l_, :3] = d; a[y:y+8, x+l_-1 if x < cx else x, :3] = d; f = a[..., :3]
        nuance(f, corps_ & (X < cx-r+13) & (Y > y0+21) & np.any([(f == q).all(-1) for q in (d, m, c)], 0), -1)
    if s.get('fenetre'):      # une fenêtre allumée : le cœur crème, le bord orange, le cadre noir
        x, y = cx-6, y0+34; q = np.zeros((22, 14, 4), int); q[1:-1, 1:-1] = (*c, 255); q[1, 1:-1, :3] = l; q[1:-1, -2, :3] = l; q[-2, 1:-1, :3] = d; q[4:18, 4:10, :3] = 0; q[5:17, 5:9, :3] = hx('f08c28')[0]; q[6:15, 6:8, :3] = hx('fff0b0')[0]; q[1, (1, -2), 3] = 0; colle(a, cerne(q), x, y)
    return affine(a, d).astype(np.uint8), cx, b+4
# la muraille choisie : B1, avec la fenêtre-lampe de B6 (les contreforts : `fort.pan(dehors=True)`)
def muraille(pays):
    """le même dessin partout ; la pierre dit chez qui l'on est (R, 28/12)"""
    T, B = MURS[pays]; d, m, c, l = B; return dict(nom='La muraille : '+pays, brique=T, bord=B, face=functools.partial(brique, T=T), sol=dalles(c, (np.array(m)*.8+np.array(c)*.2).astype(int), l), tour='carree', haut='pyramide', chaine=1, socle=1, merlon='carre', toit=VT)
B1 = muraille('plaines')
