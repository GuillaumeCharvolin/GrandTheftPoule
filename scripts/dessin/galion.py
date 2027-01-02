"""Le palais du port : un vrai galion, le palais est dans la coque et le château arrière (jamais une maison sur un pont). Esquisses des directions (le port, janvier 2027).
poupe() : vu par l'arrière, la grande façade nous regarde, la proue au large ; profil(...) : vu de côté, la proue à gauche (vers la mer) ; python3 galion.py poupe|palais|ville <png>
Repère : x = 0 au milieu, y = 0 au bord avant, z en haut ; à l'écran y - z."""
import sys; sys.dont_write_bytecode = True
import os, math, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flotte as F
from flotte import *
import rempart as RP, maisons_du_roi as MR, fort
N_ = (0, 0, 0, 255); OR_ = [tuple(c[:3]) for c in gam('6a3c0c a8701c dca438 f8d468 fff2b0')]; BO = [tuple(c[:3]) for c in gam('38200e 5c3619 84532a a66d38 c48c50')]; VI = [tuple(c[:3]) for c in ROI]; CY = [tuple(c[:3]) for c in gam('0c4858 14788c 24a8b8 5cd8dc b8f8f4')]; FON = [tuple(c[:3]) for c in gam('20120a 342010 4c3018 684424 886034')]
VIT = [tuple(c[:3]) for c in gam('8c3c0c e08820 f8b840 ffe088 fff8d8')]
# ------------------------------------------------------------------ peindre de face, pixel à pixel
class Toile:
    """une image où l'on peint de face : x du milieu, z vers le haut"""
    def __init__(s, w, h, bas=20): s.a = np.zeros((h, w, 4), np.uint8); s.cx, s.sol = w//2, h-bas; Y, X = np.mgrid[:h, :w]; s.X, s.Z = X-s.cx, s.sol-Y
    def met(s, m, T, t): s.a[m, :3] = np.array(T, np.uint8)[np.clip(np.broadcast_to(t, m.shape), 0, len(T)-1).astype(int)][m]; s.a[m, 3] = 255
    def noir(s, m): s.a[m] = N_
    def rect(s, x0, x1, z0, z1): return (s.X >= x0) & (s.X < x1) & (s.Z >= z0) & (s.Z < z1)
    def colle(s, q, x, z): im = Image.fromarray(s.a); im.alpha_composite(q.convert('RGBA'), (round(s.cx+x-q.width/2), round(s.sol-z-q.height+1))); s.a = np.array(im)      # x : son milieu, z : son bas
    def image(s): return Image.fromarray(s.a)
def bord_(m): p = np.pad(m, 1); return m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
def autour(m): p = np.pad(m, 1); return ~m & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
def planches_(s, m, hw, T=BO, lame=8, g=3, dt=0):
    """un bordé de face : des planches d'un ton chacune, clouées, le jour à droite"""
    r = np.floor(s.Z/lame).astype(int); R = np.random.RandomState(g); dec = R.randint(0, 90, 400); ton = R.randint(0, 3, (400, 60)); u = s.X+1000+dec[r % 400]; k = u//90; q = s.X/np.maximum(hw, 1)
    t = 2+(ton[r % 400, k % 60] == 0)*-1+(q > .62)*1+(q < -.55)*-1+dt; t = np.where(s.Z % lame == lame-1, t+1, t); t = np.where((s.Z % lame == 0) | (u % 90 == 0), 0, t); s.met(m, T, np.clip(t, 0, 4))
def croisee(w, h, T=OR_, allumee=True, jambe=3):
    """une haute fenêtre de galion, arrondie en haut : un cadre doré, des petits carreaux, un cœur crème et un bord orange"""
    s = Toile(w+2, h+2, 1); r = w/2; x, z = s.X+.5-(0 if w % 2 else .5), s.Z; f = lambda e: (np.abs(x) < r-e) & (z >= e) & ((z < h-r) | (np.hypot(x, z-(h-r)) < r-e)); D, V = f(0), f(jambe); s.met(D, T, np.where(x > 0, 3, 2)); d = np.hypot(x/(r-jambe), (z-h*.42)/(h*.55))
    s.met(V, VIT if allumee else VI, np.where(d < .5, 4, np.where(d < .78, 3, np.where(d < 1.02, 2, 1))) if allumee else np.where((x+z) % 17 < 4, 2, 1)); c = V & ((np.abs(x) < 1) | ((z-jambe) % 10 == 9)); s.met(c, FON, 2); s.noir(autour(V) & D); s.noir(autour(D)); return s.image()
def ecaille(s, m, T, l=14, h=8):
    """une frise d'écailles, comme le sol de la place du port"""
    r = np.floor(s.Z/h).astype(int); x = (s.X+1000+(r % 2)*l//2) % l-l/2+.5; z = s.Z % h; d = np.hypot(x/(l/2), (h-1-z)/h); t = np.where(d > .96, 0, np.where(d > .7, 3, np.where(x > 0, 2, 1))); s.met(m, T, t)
def moulure(s, m, z0, T=OR_): z = s.Z-z0; s.met(m, T, np.where(z <= 0, 1, np.where(z < 3, 2, np.where(z < 5, 3, 4)))); return m
def balustres(s, m, z0, h=20):
    """la rambarde d'un balcon : des balustres dorés entre deux lisses, l'ombre derrière"""
    z = s.Z-z0; x = (s.X+1000) % 9; l = np.where((z > 5) & (z < h-7), 3, 2); s.met(m, FON, 1); b = m & (np.abs(x-4) < l); s.met(b, OR_, np.where(x > 4, 3, np.where(x < 3, 1, 2))); e = m & ~b & (np.abs(x-4) < l+1); s.noir(e); q = m & ((z < 4) | (z >= h-5)); s.met(q, OR_, np.where((z == 3) | (z == h-1), 4, np.where((z == 0) | (z == h-5), 1, 2))); s.noir(m & ((z == 4) | (z == h-6)))
def coquille(r=46):
    """la grande coquille d'or qui couronne la poupe, comme celle de la fontaine"""
    s = Toile(2*r+10, r+18, 5); a = np.arctan2(s.Z, s.X+.01); d = np.hypot(s.X, s.Z); n = 11; u = a/np.pi*n; R = r-3*np.abs(np.sin(u*np.pi))**-0.0+2.5*np.sin((u % 1)*np.pi); m = (s.Z >= 0) & (d < R); f = u % 1; t = np.where(f < .3, 3, np.where(f < .72, 2, 1)); t = np.where(d > R-5, t+1, t); t = np.where(d < r*.34, 1, t); s.met(m, OR_, t); s.noir(m & ((f < .09) & (d > r*.3))); s.noir(autour(m)); return s.image()
def fanal(h=54):
    """le grand fanal de poupe : sa cage dorée, son feu"""
    s = Toile(36, h+8, 4); x, z = np.abs(s.X), s.Z
    p = (x < 2) & (z >= 0) & (z < h*.35); s.met(p, OR_, np.where(s.X > 0, 3, 1)); v = (z >= h*.35) & (z < h*.72) & (x < 8+(z-h*.35)*.18); s.met(v, VIT, np.where(x < 4, 4, np.where(x < 7, 3, 2))); c = v & ((x == 4) | (z == int(h*.54))); s.met(c, FON, 2); k = ((z >= h*.35-3) & (z < h*.35) & (x < 10)) | ((z >= h*.72) & (x < 13-(z-h*.72)*.95) & (z < h*.72+13)) | ((x < 2) & (z >= h*.72+11) & (z < h)); s.met(k, OR_, np.where(s.X > 3, 4, np.where(s.X > -4, 2, 1))); m = p | v | k; s.noir(autour(m)); return s.image()
# ------------------------------------------------------------------ vu par l'arrière
PROFIL_ = [(0, 138), (34, 176), (80, 205), (130, 213), (190, 205), (260, 190), (330, 176), (460, 172)]
def demi(z): return np.interp(z, *zip(*PROFIL_))
SOLEIL = 372      # le haut du miroir de poupe, avant sa couronne
def facade():
    s = Toile(560, 560, 30); X, Z = s.X, s.Z; hw = demi(Z); haut = SOLEIL+34*np.sqrt(np.clip(1-(X/182)**2, 0, 1)); M_ = (Z >= 0) & (np.abs(X) < hw) & (Z < haut); planches_(s, M_, hw)
    bande = lambda z0, z1, d=0: (Z >= z0) & (Z < z1) & (np.abs(X) < demi((z0+z1)/2)+d)
    b = bande(0, 30); planches_(s, b & M_, hw, FON, 8, 5); b = M_ & (Z >= 30) & (Z < 34); s.met(b, CY, np.where(X > 60, 3, 2))
    # le rez-de-chaussée : le grand portail et, de chaque côté, les fenêtres basses à grille
    for z0, z1, T in ((118, 140, VI), (226, 240, VI), (318, 332, VI)): b = bande(z0, z1, 4); ecaille(s, b, T, 14, 7); moulure(s, bande(z0-5, z0, 7), z0-5); moulure(s, bande(z1, z1+6, 7), z1); [s.noir(autour(q)) for q in (bande(z0-5, z1+6, 7),)]; s.noir(bande(z0-1, z0, 7)); s.noir(bande(z1, z1+1, 4))
    for x in (-160, -122, -84, 84, 122, 160): s.colle(croisee(25, 46), x, 50)
    for x in np.linspace(-162, 162, 9): s.colle(croisee(27, 58), round(x), 164)
    for x in (-141, -101, -61, 61, 101, 141): s.colle(croisee(25, 50), x, 258)
    s.colle(croisee(61, 62, jambe=5), 0, 252)
    for z0 in (146, 246): b = bande(z0, z0+22, 12); balustres(s, b, z0, 22); s.noir(autour(b)); o = bande(z0-6, z0, 8) & (s.a[..., 3] > 0); s.a[o, :3] = (s.a[o, :3]*.55).astype(np.uint8)
    # les montants dorés entre les fenêtres
    for x in (-183, 183): 
        for z0, z1 in ((36, 112), (170, 220), (270, 312)):
            q = (np.abs(X-round(x*demi((z0+z1)/2)/213)) < 5) & (Z >= z0) & (Z < z1); s.met(q, OR_, np.where(X % 9 > 5, 3, 2)); s.noir(autour(q))
    # la couronne : le fronton peint, la coquille, deux bannières au vison
    c = M_ & (Z >= 338); ecaille(s, c & (Z < haut-9), VI, 20, 11); q = c & (Z >= haut-9); s.met(q, OR_, np.where(Z > haut-3, 4, np.where(Z > haut-6, 3, 2))); s.noir(c & (Z >= haut-10) & (Z < haut-9)); s.noir(autour(M_ | (s.a[..., 3] > 0)) & (Z >= 0))
    s.colle(coquille(44), 0, 344); E_ = fort.etendard('port'); s.colle(E_, -112, 322-20); s.colle(E_, 112, 322-20)
    s.colle(RP.arche(76, 78, 'vantaux', 'haute', 'port'), 0, 30) if False else s.colle(portail(), 0, 32)
    return s
def portail(w=72, h=82):
    """la grande porte du palais : un arc doré sculpté, deux vantaux de chêne cloutés"""
    s = Toile(w+34, h+30, 2); r = w/2; x, z = s.X+.5, s.Z; f = lambda e: (np.abs(x) < r+e) & (z >= 0) & ((z < h-r) | (np.hypot(x, z-(h-r)) < r+e)); A, B_, C = f(13), f(4), f(0); an = np.arctan2(z-(h-r), x); k = np.where(z < h-r, z//11, (np.abs(an)*(r+8)/11).astype(int)+20); s.met(A, [tuple(c) for c in VI], np.where(k % 2 == 0, 3, 2)+(x > r*.6)); s.noir(A & ~B_ & np.where(z < h-r, z % 11 == 0, False)); s.met(B_ & ~C, OR_, np.where(x > 0, 3, 2)); s.noir(autour(B_) & A); s.noir(autour(C)); s.noir(autour(A))
    T = [tuple(c[:3]) for c in gam('30120a 541e10 782e18 984024 b85c38')]; u = (x+100) % 9; t = np.where(u < 1, 0, np.where(u > 7, 3, 2)); t = np.where(z > h-r*.5, t-1, t); s.met(C, T, np.clip(t, 0, 4)); s.noir(C & (np.abs(x) < 1))
    for z0 in (16, 44): q = C & (z >= z0) & (z < z0+5) & (np.abs(x) > 2); s.met(q, OR_, np.where(z == z0+4, 4, 2)); s.noir(C & ((z == z0-1) | (z == z0+5)) & (np.abs(x) > 2))
    for a in (-6, 6): q = np.hypot(x-a, z-34) < 3; s.met(q, OR_, 4); s.noir(autour(q))
    return s.image()
def nord_(P): return [(y+48, -(x+500)) for x, y in P]
def coque_nord(L=980, B_=400, H=118):
    """la coque derrière la façade : elle s'éloigne de nous, la proue au fond"""
    Q = [(-B_/2, 0), (B_/2, 0), (B_/2, -L*.62), (B_*.44, -L*.76), (B_*.3, -L*.89), (B_*.12, -L*.975), (0, -L), (-B_*.12, -L*.975), (-B_*.3, -L*.89), (-B_*.44, -L*.76), (-B_/2, -L*.62)]; return Q
def aretes_nord(P):
    R = []; n = len(P); m = np.mean(P, 0)
    for i in range(n):
        p, q = np.array(P[i], float), np.array(P[(i+1) % n], float); v = np.array((q[1]-p[1], p[0]-q[0])); v /= np.linalg.norm(v); v = v if v @ (p-m) > 0 else -v; R.append((v[0], v[1], v @ p, 0.))
    return R
def voile(w, h, T=TOILE, plis=9, embleme=True):
    """une voile tendue, vue de face : de grands lés gonflés, l'ourlet en bas creusé par le vent, le vison au milieu"""
    s = Toile(w+6, h+12, 6); x, z = s.X, s.Z; bas = 16*np.clip(1-(x/(w/2))**2, 0, 1); m = (np.abs(x) < w/2-4*np.sin(np.clip(z/h, 0, 1)*np.pi)) & (z >= bas) & (z < h); l = w/plis; f = ((x+w/2)/l) % 1; k = ((x+w/2)//l).astype(int); t = np.where(f < .12, 1, np.where(f < .45, 3, np.where(f < .8, 3, 2))); t = np.where(z > h-12, t-1, t) ; s.met(m, [tuple(c[:3]) for c in T], t); V_ = m & (k % 2 == 1); s.met(V_, VI, t); o = m & (z < bas+6); s.met(o, CY, np.where(f < .5, 2, 3)); s.noir(m & (z >= bas+6) & (z < bas+7)); s.noir(autour(m)); return s.image()
@functools.lru_cache(None)
def poupe():
    """le palais vu par l'arrière : (image, ox, oy), le pied au bas de la façade"""
    L, B_, H = 860, 396, 118; P = coque_nord(L, B_, H); garde, F.aretes = F.aretes, aretes_nord
    try:
        K = [tranche(P, H, 0, H, BORDE, graine=5, lame=8), tranche(P, H, H-10, H-2, VIOLET, 1, 'uni', dt=1), tranche(P, H, H-1, H, PONT, -2, lame=8, dt=0, graine=2)]
        def etage(z0, z1, ya, yb):      # un étage du château arrière ou avant, entre deux profondeurs
            q = tranche(P, H, z0, z1, BORDE, graine=8, lame=8); q['p'] = q['p']+[(0, 1, 0, ya), (0, -1, 0, -yb)]; d = tranche(P, H, z1-1, z1, PONT, -2, lame=8, dt=0, graine=4); d['p'] = d['p']+[(0, 1, 0, ya), (0, -1, 0, -yb)]; l = tranche(P, H, z1-12, z1-3, VIOLET, 1, 'uni', dt=1); l['p'] = l['p']+[(0, 1, 0, ya), (0, -1, 0, -yb)]; return [q, l, d]
        K += etage(H, 232, 0, -330)+etage(232, 322, 0, -180)+etage(H, H+52, -640, -L-10)
        def rail(z, ya, yb): return [pave(q*(B_/2-5)-5, q*(B_/2-5)+5, yb, ya, z, z+16, FONCE, 'bois', axe='y', g=groupe(), dt=1) for q in (-1, 1)]
        K += rail(322, 0, -180)+rail(232, -180, -330)+rail(H, -330, -L*.62)+[pave(-B_/2+4, B_/2-4, -184, -178, 322, 336, CHENE, 'bois', g=groupe(), dt=1), pave(-B_/2+4, B_/2-4, -334, -328, 232, 246, CHENE, 'bois', g=groupe(), dt=1)]
        K += bastingue(P, H, H+52, 14, e=6) if False else []
        for y, z, h, w in ((-420, H, 590, 430),): K += [tour(0, y, z, z+h, ((z, 11), (z+h, 5)), CHENE, 'uni', g=groupe(), k_=.8, dt=1), tour(0, y, z, z+9, ((z, 17), (z+9, 14)), FONCE, 'uni', g=groupe(), k_=.8, dt=1)]
        K += mat(0, -690, H+52, 430, TOILE, 300, 2)
        for x in (-110, 110): K += [pave(x-22, x+22, -330+14*(k+1)-14*9, -330+14*9-14*k-14*9+14, H, 232-14*k-7, CHENE, 'bois', g=groupe(), dt=1) for k in range(0)]
        for k in range(8): K += [pave(x-24, x+24, -334-9*(k+1), -334-9*k, H, 232-14*(k+1), CHENE, 'bois', g=groupe(), dt=1) for x in (-120, 120)]
        K += cabestan(0, -750, H+52)+[q for x in (-118, 118) for q in chaloupe(x, -500, H, 92, 38)]+barre(0, -222, 232)
        for x0, x1, ya, yb, z in ((-66, 66, -500, -580, H), (-60, 60, -60, -130, 322)): g = groupe(); K += [pave(x0-5, x1+5, yb-5, ya+5, z, z+9, FONCE, 'bois', g=groupe(), dt=1), pave(x0, x1, yb, ya, z+9, z+12, gam('8c3c0c e08820 f8b840 ffe088 fff8d8'), 'uni', g=g, dt=0)]+[pave(x, x+3, yb, ya, z+12, z+13, CHENE, 'uni', g=groupe(), dt=0) for x in np.linspace(x0, x1-3, 7)]+[pave(x0, x1, y, y+3, z+12, z+13, CHENE, 'uni', g=groupe(), dt=0) for y in np.linspace(yb, ya-3, 4)]
        im, ox, oy = rends(K, 640, 1500, bas=40)
    finally: F.aretes = garde
    o = Image.new('RGBA', (760, 1700)); OX, OY = 380, 1640; o.alpha_composite(im, (OX-ox, OY-oy)); d = ImageDraw.Draw(o)
    def greement(y, z, h, vergues):
        Yb = OY+y-z
        for k, (u, w, hv) in enumerate(vergues):
            v = voile(w-24, hv, plis=max(5, 2*round((w-24)/96)+1)); q = Yb-round(h*u); o.alpha_composite(v, (OX-v.width//2, q)); r = rends([rondin(-w/2, w/2, 0, 9, 6, FONCE, 'uni', g=groupe(), dt=1)], w+20, 40, bas=14)[0]; r = np.array(r); r[r[..., 3] < 200] = 0; r = Image.fromarray(r); o.alpha_composite(r, (OX-r.width//2, q-22))
            if k == 0: pass
        flamme(o, OX+1, Yb-h-4, VIOLET, 60); [flamme(o, OX+1, Yb-h-4+j, VIOLET, 60) for j in (3,)]
    flamme(o, OX+1, OY-690-H-52-434, VIOLET, 60); greement(-420, H, 590, ((.98, 300, 120), (.72, 430, 140)))
    f = facade(); a = np.array(o); G = f.a[..., 3] > 0; y0, x0 = OY-f.sol, OX-f.cx; Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; hors = (Y > OY-90) & (np.abs(X-OX) >= demi(np.clip(OY-Y, 0, 400))-1); a[hors] = 0; z = (Y > OY-4) & (Y < OY+9) & (X > OX-150) & (X < OX+128); a[z & (a[..., 3] == 0)] = (0, 0, 0, 88); o = Image.fromarray(a)
    o.alpha_composite(f.image(), (OX-f.cx, OY-f.sol))
    # les deux tourelles de la poupe : elles suivent la coque, balcon, fenêtres, toit en écailles
    for q in (-1, 1):
        T = [tour(0, 0, 96, 150, ((96, 8), (150, 40)), FONCE, 'douves', g=groupe(), k_=.5, dt=1), tour(0, 0, 150, 226, ((150, 36), (226, 36)), BORDE, 'douves', g=groupe(), k_=.5, dt=1), tour(0, 0, 226, 236, ((226, 42), (236, 42)), OR, 'uni', g=groupe(), k_=.5, dt=1), tour(0, 0, 236, 306, ((236, 33), (306, 33)), BORDE, 'douves', g=groupe(), k_=.5, dt=1), tour(0, 0, 306, 314, ((306, 40), (314, 40)), OR, 'uni', g=groupe(), k_=.5, dt=1), tour(0, 0, 314, 392, ((314, 42), (330, 38), (352, 27), (372, 12), (392, 3)), ROI, 'ecaille', g=groupe(), k_=.5, dt=1), tour(0, 0, 392, 406, ((392, 4), (399, 6), (406, 1)), OR, 'uni', g=groupe(), k_=.5, dt=1), tour(0, 0, 150, 156, ((150, 42), (156, 42)), OR, 'uni', g=groupe(), k_=.5, dt=1)]
        t, a, b = rends(T, 110, 450, bas=30); t = np.array(t); t[t[..., 3] < 200] = 0; t = Image.fromarray(t); S_ = [(0, 172+4, 25, 42), (0, 252, 23, 42)]
        for x, z, w, h in S_: v = croisee(w, h); t.alpha_composite(v, (a-v.width//2, b-z-h+16))
        o.alpha_composite(t, (OX+q*212-a, OY-b))
    for x, z in ((-92, SOLEIL+26), (0, SOLEIL+32), (92, SOLEIL+26)): v = fanal(66 if x == 0 else 54); o.alpha_composite(v, (OX+x-v.width//2, OY-z-v.height+6)) if x else None
    m = np.array(RP.marches(104, 5, 'port')) if False else None
    return o, OX, OY
# ------------------------------------------------------------------ vu de côté, la proue à gauche
def miroir(L):
    """les mêmes volumes, la proue à gauche ; la lumière, elle, ne bouge pas"""
    R = []
    for q in L:
        q = dict(q)
        if 'x0' in q: q['x0'], q['x1'] = -q['x1'], -q['x0']
        if 'x' in q: q['x'] = -q['x']
        if 'p' in q and q['f'] == 'taille': q['p'] = [(-p[0], *p[1:]) for p in q['p']]; q['axe'] = np.array([-q['axe'][0], *q['axe'][1:]])
        R.append(q)
    return R
def vitrage(x, z, w=21, h=34, y=1): return (x, y, z, w, h)
@functools.lru_cache(None)
def profil(L=1060, l=180, H=136, etages=((190, 360), (246, 270), (300, 180)), avant=(40, 210), mats=((-250, 400, 170), (30, 560, 300), (270, 440, 210)), rangs=2, voiles=(1,), porte_=None, roi=True, sans=(), canots=(.2, 0), vison=False, fenetres=True):
    """un galion de côté. etages : (la hauteur, la longueur) de chaque étage de la poupe ; mats : (x, hauteur, vergue), x compté de la poupe vers la proue"""
    a = -L/2; P = contour(L, l, 1.0, .3); lm = 8 if L > 600 else 6; E = 5 if L > 600 else 3; acc = OR if roi else CYAN
    b_ = 1 if roi else 0
    def tranche(*A_, **k_): return F.tranche(*A_, **({**k_, 't': 'borde', 'long': 104 if L > 600 else 62} if 'lame' in k_ else k_))
    K = [tranche(P, H, 0, H, BORDE, graine=5, lame=lm), tranche(P, H, H-3*E-b_, H-E+b_*2, VIOLET, 1.6, 'uni', dt=1), tranche(P, H, H-4*E-b_, H-3*E-b_, acc, 2, 'uni', dt=0), tranche(P, H, H*.5, H*.5+E, FONCE, 2, graine=3), tranche(P, H, 0, 9, M.CUIVRE, 1, 'uni', dt=0), tranche(P, H, H-1, H, PONT, -2, lame=lm, dt=0, graine=2)]
    bas = H; V = []
    for i, (z1, lo) in enumerate(etages):
        x1 = a+lo; K += [tranche(P, H, bas, z1, BORDE, x0=a-40, x1=x1, graine=8+i, lame=lm), tranche(P, H, z1-2*E-1-5*b_, z1-E+3*b_, VIOLET, 1.6, 'uni', x0=a-40, x1=x1, dt=1), tranche(P, H, z1-3*E-6*b_, z1-2*E-1-5*b_, acc, 2, 'uni', x0=a-40, x1=x1, dt=0), tranche(P, H, z1-1, z1, PONT, -2, x0=a-40, x1=x1, lame=lm, dt=0, graine=4)]
        nx = a+etages[i+1][1] if i+1 < len(etages) else None; K += [q for q in bastingue(P, H, z1, 10, BORDE, a-40, x1, e=4)]+([pave(x1, x1+3, -l+8, -8, z1-3*E, z1+10, FONCE, 'bois', axe='y', g=groupe(), dt=1)]); n = max(2, int((lo-70)//38)); V += [(x, .8, bas+5, 21, 30) for x in np.linspace(a+62, x1-26, n)] if L > 600 else [(x, .8, bas+5, 15, 20) for x in np.linspace(a+34, x1-16, max(1, int((lo-30)//26)))]; bas = z1
    fx = L/2-avant[1]; K += [tranche(P, H, H, H+avant[0], BORDE, x0=fx, x1=L/2+60, graine=9, lame=lm), tranche(P, H, H+avant[0]-2*E, H+avant[0]-E, VIOLET, 1.6, 'uni', x0=fx, x1=L/2+60, dt=1), tranche(P, H, H+avant[0]-1, H+avant[0], PONT, -2, x0=fx, x1=L/2+60, lame=lm, dt=0)]+bastingue(P, H, H+avant[0], 10, BORDE, fx, L/2+60, e=4)+bastingue(P, H, H, 12, BORDE, a+etages[0][1], fx, trou=porte_, e=4)
    droite = L/2-l*1.0-14
    if L > 600:
        for k in range(rangs): V += [(x, .8, (38+k*42) if rangs > 1 else 40, 21, 32) for x in np.arange(a+78, droite, 42) if abs(x-(-60)) > 100]
    else: V += [(x, .8, H*.5+8 if H > 50 else 12, 13, 17) for x in np.arange(a+34, droite, 30) if abs(x) > 16] if H > 40 else []
    for x, h, w in mats:
        z = H+(avant[0] if x > fx else 0)
        for z1, lo in etages: z = z1 if x < a+lo else z
        k = L/1040; R_m = max(3.4, 11*k); K += [tour(x, -l/2, z, z+h, ((z, R_m), (z+h, R_m*.5)), CHENE, 'uni', g=groupe(), k_=.8, dt=1), tour(x, -l/2, z, z+6, ((z, R_m*1.5), (z+6, R_m*1.3)), FONCE, 'uni', g=groupe(), k_=.8, dt=1)]
    g_ = L/1060; K += (ecoutille(L*.1, -l*.3, H, 86*g_ if roi else 34, 56*g_ if roi else 20, **(dict(pas=8, e=2.8) if roi else {})) if fenetres else [])+[q for x in [u*L for u in canots] for q in ()]+(cabestan(L/2-130, -l/2+3, H+avant[0])+barre(a+etages[0][1]-40, -l*.4, etages[0][0]) if roi else [])
    Lb = L*.17; K += [penche((L/2+Lb/2-18, -l/2, H+avant[0]+Lb*.2), (Lb, 9 if L > 600 else 4, 9 if L > 600 else 4), ry=-22, m=CHENE, t='uni', g=groupe(), dt=1)]
    K = [dict(q, t='borde', lame=5, long=70) if q['f'] == 'taille' and q['t'] == 'bois' else q for q in K]
    top = max([h for _, h, _ in mats]+[120])+H+l+120; W_ = int(L*1.3)+120
    im, ox, oy = rends(miroir(K), W_, int(top), bas=40, peint=[lambda im, ox, oy: ecume_g(im, ox, oy, P, H)]); d = ImageDraw.Draw(im)
    V = V if fenetres else []
    V = [q for q in V if not any(abs(q[0]-a_) < r_ and z0 <= q[2] < z1 for a_, r_, z0, z1 in sans)]
    for x, y, z, w, h in V: v = croisee(w, h, jambe=3 if L > 600 else 2); im.alpha_composite(v, (round(ox-x-v.width/2), round(oy+y-z-h)))
    for i, (x, h, w) in enumerate(mats):
        z = H+(avant[0] if x > fx else 0)
        for z1, lo in etages: z = z1 if x < a+lo else z
        Yt = round(oy-l/2-z-h); X_ = round(ox-x)
        for u, e_, hv in ((.96, .68, .2), (.68, 1, .25)):
            ww = round(w*e_); yv = round(oy-l/2-z-h*u); hv = round(h*hv)
            if i in voiles: v = voile(ww-20, hv, plis=max(5, 2*round((ww-20)/90)+1)); v = voile_vison(v) if vison and u < .9 else v; im.alpha_composite(v, (X_-v.width//2, yv+2))
            else:
                g = groupe(); n = max(4, round(ww/22)); f_, a_, b_ = rends([rondin(-ww/2+10+(ww-20)/n*j, -ww/2+10+(ww-20)/n*(j+1), 0, 10, 8 if j % 2 else 9.5, TOILE, 'uni', g=g, dt=0) for j in range(n)] if L > 600 else [rondin(-ww/2+6+(ww-12)/n*j, -ww/2+6+(ww-12)/n*(j+1), 0, 6, 3.4 if j % 2 else 4, TOILE, 'uni', g=g, dt=0) for j in range(n)], ww+20, 44, bas=14); f_ = np.array(f_); f_[f_[..., 3] < 200] = 0; f_ = Image.fromarray(f_); im.alpha_composite(f_, (X_-a_, yv+(18 if L > 600 else 9)-b_+4))
                for j_ in range(1, n): gx = round(X_-ww/2+(10 if L > 600 else 6)+(ww-(20 if L > 600 else 12))/n*j_); e_h = 24 if L > 600 else 12; d.rectangle((gx-2, yv+3, gx+2, yv+3+e_h), fill=(0, 0, 0, 255)); d.rectangle((gx-1, yv+3, gx+1, yv+2+e_h), fill=CORDE[2][:3]+(255,)); d.line((gx+1, yv+3, gx+1, yv+2+e_h), fill=CORDE[4][:3]+(255,))
            r_ = 6 if L > 600 else 3; t, a_, b_ = rends([rondin(-ww/2, ww/2, 0, r_, r_, FONCE, 'uni', g=groupe(), dt=1)], ww+20, 40, bas=14); t = np.array(t); t[t[..., 3] < 200] = 0; t = Image.fromarray(t); im.alpha_composite(t, (X_-a_, yv-b_+4))
        flamme(im, X_+1, Yt-3, VIOLET if i != 1 or not roi else OR, 60 if L > 600 else 28)
    return im, ox, oy
def ecume_g(im, ox, oy, P, H):
    """l'écume à la flottaison (celle de `flotte.ecume`), posée sous le dernier pixel de la coque"""
    a = np.array(im); plein = a[..., 3] > 250; bas = a.shape[0]-1-np.argmax(plein[::-1], 0)
    for x in np.nonzero(plein.any(0))[0]:
        y = bas[x]; s = (x*7+x//5) % 13
        if y < oy-H*.72: continue
        for j, c in ((1, EAU[4] if s < 8 else EAU[3]), (2, EAU[3] if s < 6 else None), (3, EAU[4] if s in (3, 4) else None)):
            if c and y+j < a.shape[0]: a[y+j, x] = c
    im.paste(Image.fromarray(a))
def propre(r):
    """avant de montrer : un seul trait noir là où deux formes se touchent (`base.affine`)"""
    import base; im, ox, oy = r; a = np.array(im); m = a[..., 3] < 250; o = a[m].copy(); a[m] = 0; base.affine(a); a[m] = o; return Image.fromarray(a), ox, oy
def palais_profil(): 
    """le palais de côté : deux rangs de fenêtres dans la coque, trois étages à la poupe, la grande porte dans le flanc"""
    im, ox, oy = profil(); im = im.copy(); s = Toile(im.width, im.height, im.height-oy); s.cx = ox; s.X = np.mgrid[:im.height, :im.width][1]-ox; a = -530
    for z0, x0, x1 in ((120, -(530-194), 530-54), (174, 530-360, 530-54), (230, 530-270, 530-54), (284, 530-180, 530-54)): b = s.rect(x0, x1, z0, z0+14); ecaille(s, b, VI, 14, 7); moulure(s, s.rect(x0, x1, z0-5, z0), z0-5); s.noir(s.rect(x0, x1, z0-1, z0)); s.noir(s.rect(x0, x1, z0-6, z0-5)); s.noir(s.rect(x0, x1, z0+14, z0+15))
    im.alpha_composite(s.image()); p = portail(68, 78); im.alpha_composite(p, (ox+60-p.width//2, oy-p.height-18)); e = fort.etendard('port'); [im.alpha_composite(e, (ox+60+q*74-e.width//2, oy-112)) for q in (-1, 1)]; return im, ox, oy
def ville(k=0):
    """les bateaux de la ville, à leur place du plan : trois allures"""
    return profil(**[dict(L=520, l=130, H=58, etages=((90, 170), (122, 100)), avant=(22, 110), mats=((-110, 190, 100), (70, 260, 160)), voiles=(), roi=False), dict(L=440, l=120, H=52, etages=((84, 150),), avant=(20, 96), mats=((20, 250, 150),), voiles=(0,), roi=False), dict(L=330, l=90, H=40, etages=((64, 100),), avant=(14, 70), mats=((20, 190, 110),), voiles=(), roi=False)][k])
# ------------------------------------------------------------------ la maison de la poule
import trone as TRO, sols as SO, copies_mur as CM
CHP = TRO.module('chateau', 'port'); class_ = type('RPp', (), {'__getattr__': lambda s, n: getattr(RP, n), 'arche': staticmethod(lambda w, h, f='vantaux', herse='haute', pays='port', **k: RP.arche(w, h, f, herse, 'port', **k)), 'lisere': staticmethod(lambda x, y, z, r, k=.62, pays='port': RP.lisere(x, y, z, r, k, 'port'))})
MRP = TRO.module('maisons_du_roi', 'port'); TR = TRO.module('tresor', 'port', RP=class_(), S_=CHP.SOMBRE, C_=CHP.CREME); TR.TUILE = CHP.TUILE; S_, C_ = CHP.SOMBRE, CHP.CREME
def coquille_eclairee(r=34, allumee=True):
    """la fenêtre de la poule : une coquille de verre, éclairée quand elle est là"""
    s = Toile(2*r+22, r+26, 7); a = np.arctan2(s.Z, s.X+.01); d = np.hypot(s.X, s.Z*1.0); n = 9; u = a/np.pi*n; f = u % 1; m = (s.Z >= 0) & (d < r); c = (s.Z >= -5) & (d < r+7) & ~m; s.met(c, [tuple(q[:3]) for q in C_], np.where(s.X+s.Z > r*.6, 4, np.where(s.X > -r*.3, 3, 2))); s.met(m, VIT if allumee else VI, np.where(d < r*.45, 4, np.where(d < r*.7, 3, np.where(d < r*.88, 2, 1))) if allumee else np.where(f < .4, 2, 1)); s.noir(m & (np.abs(f-.0) < .13) & (d > r*.25)); q = (s.Z >= 0) & (d < r*.25); s.met(q, OR_, np.where(s.X > 0, 4, 2)); s.noir(autour(q) & m); s.noir(autour(m) & c); s.noir(autour(m | c)); return s.image()
def herbe_(im, ox, oy, cx, cy, rx, ry, z):
    """la cour de la poule dans un rond : l'herbe de l'île, sa terre à gratter, trois buissons, la poule"""
    import reserve as RE, poule_d_or as PO
    a = np.array(im); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; u, v = (X-ox-cx)/rx, (Y-(oy+cy-z))/ry; m = u*u+v*v < 1; T = np.array(SO.matiere('herbe'))[..., :3]; P_ = np.array(SO.matiere('chemin'))[..., :3]; a[m, :3] = T[Y % 256, X % 256][m]; a[m, 3] = 255; o = m & (u*u+(v-9/ry)**2 > 1) & (v < 0); a[o, :3] = (a[o, :3]*.66).astype(np.uint8); an = np.arctan2(v, u); d = np.hypot(u+.05, (v-.1)*1.2)+np.sin(an*5+1)*.03; t = m & (d < .42); a[t, :3] = P_[Y % 256, X % 256][t]; b = m & (d >= .42) & (d < .46) & (v > 0); a[b, :3] = (a[b, :3]*.7).astype(np.uint8)
    im.paste(Image.fromarray(a)); B = RE.prends('le buisson'); [im.alpha_composite(B, (round(ox+cx+x*rx-B.width/2), round(oy+cy-z+y*ry-B.height))) for x, y in ((-.66, .1), (.68, .16))]; PO.pose(im, PO.CHOIX(), ox+cx, round(oy+cy-z+ry*.16))
def maison_fort():
    """A. le fort rond de la jetée : un gros bastion de brique violette, la cour de la poule sur son toit, sa tour au fond, la fenêtre en coquille"""
    k = .62; R, HT = 190, 116; L = [q for q in TR.tour_(0, -124, R, HT, k, pied=22, cordons=(), couronne=0, larg=17)]; y = -124
    L += [tour(0, y, HT-14, HT, ((HT-14, R+1), (HT-4, R+9), (HT, R+9)), C_, 'briques', h=8, r=R+6, g=groupe(), k_=k, dt=1)]
    for i in range(40):
        t = math.radians(i*9+4.5); u, v = (R+2)*math.cos(t), y+k*(R+2)*math.sin(t)
        if v < y-60 and abs(u) < 84: continue
        L.append(pave(u-9, u+9, v-4, v+4, HT, HT+14, C_, 'merlon', g=groupe(), dt=1))
    yt = y-62; L += TR.tour_(0, yt, 74, HT+150, k, pied=10, cordons=(HT+56,), couronne=0)+CHP.cone_royal(0, yt, 80, HT+150, 128, k)
    for q in (-1, 1): L += TR.tour_(q*(R+4), y+30, 34, HT+66, k, pied=24, cordons=(HT-6,), couronne=0)+CHP.cone_royal(q*(R+4), y+30, 36, HT+66, 72, k)
    im, ox, oy = RP.rends(L, 620, 660, bas=40); f = lambda q, x, yy, z: im.alpha_composite(q.convert('RGBA'), (round(ox+x-q.width/2), round(oy+yy-z-q.height)))
    herbe_(im, ox, oy, 0, y+42, 150, 52, HT); ft = yt+74*k
    f(coquille_eclairee(36), 0, ft, HT+84); f(image_(RP.arche(34, 40, 'vantaux', 'haute', 'port')), 0, ft, HT+2)
    fr = y+R*k; f(image_(RP.arche(84, 78, 'vantaux', 'basse', 'port')), 0, fr+4, 0); [f(image_(RP.fente('port')), x, fr-6, 52) for x in (-100, 100)]; [f(fort.etendard('port'), x, fr+1, 40) for x in (-70, 70)]
    for q in (-1, 1): f(croisee(23, 34), q*(R+4), y+30+34*k, HT+16)
    return im, ox, oy
def image_(q): q = q[0] if isinstance(q, tuple) else q; return (q if isinstance(q, Image.Image) else Image.fromarray(np.asarray(q).astype(np.uint8))).convert('RGBA')
def maison_aile(w=300, arm=False):
    """B. une des deux ailes du parvis : à gauche le trésor et la cour de la poule sur son toit, à droite l'armurerie"""
    HT = 104; D = 150; L = TR.bloc(-w/2, w/2, -D, 0, HT, pied=18, merlons=((-w/2+36, w/2-36),))
    for q in (-1, 1): L += TR.tour_(q*w/2, -6, 32, HT+(40 if q == (1 if arm else -1) else 8), .62, pied=22, cordons=(HT-22,), couronne=12 if arm or q > 0 else 12)
    yt = -D+30
    if not arm: L += TR.tour_(0, yt, 52, HT+118, .62, pied=8, cordons=(HT+44,), couronne=0)+CHP.cone_royal(0, yt, 56, HT+118, 110, .62)+RP.crenele(-w/2+20, -60, -D+8, HT, C_)+RP.crenele(60, w/2-20, -D+8, HT, C_)
    else: L += TR.tour_(0, -D/2, 62, HT+92, .62, pied=8, cordons=(HT+40,), couronne=14)+CHP.cone_royal(0, -D/2, 44, HT+98, 112, .62)
    im, ox, oy = RP.rends(L, w+140, 520, bas=40); f = lambda q, x, yy, z: im.alpha_composite(q.convert('RGBA'), (round(ox+x-q.width/2), round(oy+yy-z-q.height)))
    if not arm: herbe_(im, ox, oy, 0, -40, w/2-44, 32, HT); ft = yt+52*.62; f(coquille_eclairee(28), 0, ft, HT+66); f(image_(RP.arche(28, 34, 'vantaux', 'haute', 'port')), 0, ft, HT+2); [f(image_(RP.arche(70, 62, 'coffres', 'basse', 'port', rails=(66, 32, 6))), x, 1, 16) for x in (-72, 72)]; f(image_(RP.fente('port')), 0, 0, 44)
    else: f(image_(RP.arche(86, 72, 'vantaux', 'basse', 'port')), 0, 2, 0); [f(image_(RP.fente('port')), x, 0, 46) for x in (-92, 92)]; [f(croisee(21, 32), x, -D/2+62*.62-abs(x)*.12, HT+46) for x in (-26, 0, 26)]
    [f(fort.etendard('port'), q*w/2, -6+32*.62+1, 30) for q in (-1, 1)]
    return im, ox, oy
def arche_():
    """C. l'arche : le navire de la poule, sans voile ; son pont est un jardin, sa poupe porte la fenêtre en coquille"""
    im, ox, oy = profil(L=640, l=170, H=92, etages=((150, 230), (204, 180)), avant=(34, 130), mats=(), rangs=1, voiles=(), sans=((-205, 62, 90, 400), (40, 50, 0, 90))); im = im.copy(); a = np.array(im); T = np.array(SO.matiere('herbe'))[..., :3]; Y, X = np.mgrid[:a.shape[0], :a.shape[1]]
    import reserve as RE, poule_d_or as PO
    x0, x1, y0, y1 = ox-176, ox+78, oy-170-92+18, oy-92-20; m = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1); a[m, :3] = T[Y % 256, X % 256][m]; o = m & ((Y < y0+8) | (X >= x1-9)); a[o, :3] = (a[o, :3]*.66).astype(np.uint8); P_ = np.array(SO.matiere('chemin'))[..., :3]; d = np.hypot((X-(x0+x1)/2)/80, (Y-(y0+y1)/2-10)/30); t = m & (d+np.sin(np.arctan2(Y-y0-60, X-x0-120)*5)*.05 < 1); a[t, :3] = P_[Y % 256, X % 256][t]; a[autour(m)] = N_
    im = Image.fromarray(a); B = RE.prends('le buisson'); [im.alpha_composite(B, (x-B.width//2, y-B.height)) for x, y in ((x0+40, y0+52), (x1-46, y0+50), (x0+44, y1-4))]; PO.pose(im, PO.CHOIX(), (x0+x1)//2, (y0+y1)//2+18); q = coquille_eclairee(40); im.alpha_composite(q, (ox+205-q.width//2, oy-98-q.height)); p = portail(50, 58); im.alpha_composite(p, (ox-40-p.width//2, oy-p.height-12)); return im, ox, oy
# ------------------------------------------------------------------ la direction choisie (R, 1/1/2027) : « de côté, un grand bateau assez cool » ; le trésor du royaume, armurerie comprise, juste avant le palais
def tourelle():
    """la tourelle du coin de la poupe : balcon doré, deux étages de fenêtres, toit en écailles"""
    c = dict(g=0, k_=.5, dt=1); t_ = lambda z0, z1, P_, m, t: tour(0, 0, z0, z1, P_, m, t, **{**c, 'g': groupe()})
    T = [t_(96, 150, ((96, 8), (150, 40)), FONCE, 'douves'), t_(150, 226, ((150, 36), (226, 36)), BORDE, 'douves'), t_(226, 236, ((226, 42), (236, 42)), OR, 'uni'), t_(236, 306, ((236, 33), (306, 33)), BORDE, 'douves'), t_(306, 314, ((306, 40), (314, 40)), OR, 'uni'), t_(314, 392, ((314, 42), (330, 38), (352, 27), (372, 12), (392, 3)), ROI, 'ecaille'), t_(392, 406, ((392, 4), (399, 6), (406, 1)), OR, 'uni'), t_(150, 156, ((150, 42), (156, 42)), OR, 'uni')]
    t, a, b = rends(T, 110, 450, bas=30); t = np.array(t); t[t[..., 3] < 200] = 0; t = Image.fromarray(t)
    for z, w, h in ((176, 25, 42), (252, 23, 42)): v = croisee(w, h); t.alpha_composite(v, (a-v.width//2, b-z-h+16))
    return t, a, b
def medaillon(r=36):
    """le vison dans son rond, au milieu d'une voile"""
    import dehors as DH
    s = Toile(2*r+6, 2*r+6, r+3); d = np.hypot(s.X, s.Z); s.met(d < r, OR_, np.where(s.X+s.Z > r*.5, 4, np.where(s.X+s.Z < -r*.7, 1, 2))); m = d < r-6; s.met(m, VI, 2); s.noir(autour(m) & (d < r)); s.noir(autour(d < r)); e = np.array(fort.etendard('port')); return s, e
def voile_vison(v):
    """la même voile, le vison d'or cousu au milieu"""
    v = v.copy(); s, _ = medaillon(24); q = s.image(); import dehors as DH; a = np.array(q).astype(int); H_ = len(fort.TETE['port'].strip().split('\n')); DH.sigle(a, s.cx, s.sol-H_//2, 'port'); q = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); v.alpha_composite(q, ((v.width-q.width)//2, (v.height-q.height)//2-4)); return v
def haubans_(im, x, y, xs, yb, n=11):
    """les haubans : du haut du mât au plat-bord, deux pixels de corde sombre, et leurs échelons"""
    d = ImageDraw.Draw(im); c = (58, 36, 20, 255)
    for a in xs: d.line((x, y, a, yb), fill=c, width=2)
    for j in range(3, n): u = j/n; d.line((round(x+(xs[0]-x)*u), round(y+(yb-y)*u), round(x+(xs[-1]-x)*u), round(y+(yb-y)*u)), fill=c)
def figure_de_proue():
    """la figure de proue : une volute dorée qui suit l'étrave"""
    s = Toile(70, 96, 8); X, Z = s.X, s.Z; t = np.clip(Z/74, 0, 1); cx = 16-30*t**1.4; w = 5+6*t; m = (Z >= 0) & (Z < 66) & (np.abs(X-cx) < w); s.met(m, OR_, np.where(X-cx > w*.3, 3, np.where(X-cx < -w*.4, 1, 2))); s.noir(m & (np.abs(X-cx) < 1) & (Z > 8) & (Z < 52)); d = np.hypot(X+16, Z-66); h = d < 15; s.met(h, OR_, np.where(X+Z > 60, 4, np.where(X+Z > 46, 3, 2))); an = np.arctan2(Z-66, X+16); s.noir(h & (np.abs(d-(5+(an+np.pi)/(2*np.pi)*7)) < .8)); s.noir(autour(m | h)); return s.image()
def grand_galion():
    """le palais : le plus grand bateau du port ; quatre étages à la poupe, sa tourelle, ses voiles au vison, un dais royal, des verrières"""
    L, l, H = 1180, 200, 146; E_ = ((206, 430), (266, 330), (326, 235), (384, 150)); mats = ((-330, 380, 190), (20, 640, 360), (320, 500, 250)); a = -L/2; fx = L/2-240
    im, ox, oy = profil(L=L, l=l, H=H, etages=E_, avant=(56, 240), mats=mats, voiles=(1, 2), canots=(), vison=True); im = im.copy(); s = Toile(im.width, im.height, im.height-oy); s.cx = ox; s.X = np.mgrid[:im.height, :im.width][1]-ox
    for z0, lo in ((130, None), *((z-16, lo) for z, lo in E_)):
        x0, x1 = (-(L/2-l) if lo is None else L/2-lo), L/2-60; b = s.rect(x0, x1, z0, z0+14); ecaille(s, b, VI, 14, 7); moulure(s, s.rect(x0, x1, z0-5, z0), z0-5); [s.noir(s.rect(x0, x1, z, z+1)) for z in (z0-1, z0-6, z0+14)]
    im.alpha_composite(s.image()); colle_ = lambda q, x, z: im.alpha_composite(q, (round(ox+x-q.width/2), round(oy-z-q.height)))
    # les verrières du pont et le dais royal, sur le pont
    def sur(L_, w, h, x, y, z): q, u, v = rends(L_, w, h, bas=24); q = np.array(q); q[q[..., 3] < 200] = 0; im.alpha_composite(Image.fromarray(q), (round(ox+x)-u, round(oy+y-z)-v))
    g = groupe(); lu = gam('8c3c0c e08820 f8b840 ffe088 fff8d8'); sur([pave(-62, 62, -76, 0, 0, 9, FONCE, 'bois', g=groupe(), dt=1), pave(-56, 56, -70, -6, 9, 12, lu, 'vitre', g=g, dt=0)]+[pave(x, x+3, -70, -6, 12, 13, CHENE, 'uni', g=groupe(), dt=0) for x in np.linspace(-56, 53, 7)]+[pave(-56, 56, y, y+3, 12, 13, CHENE, 'uni', g=groupe(), dt=0) for y in np.linspace(-70, -9, 4)], 160, 130, 74, -46, H)
    n = 7; w = 112/n; sur([pave(x, x+4, y-4, y, 0, 54, CHENE, 'uni', axe='z', g=groupe(), dt=1) for x in (-52, 48) for y in (-62, 0)]+[taille([(0, .45, 1, 58+.45*3+22), (0, -.45, 1, 58+.45*70+22-14), (1, 0, 0, -56+w*(j+1)), (-1, 0, 0, 56-w*j), (0, 0, -1, -52), (0, 1, 0, 5), (0, -1, 0, 70)], ROI if j % 2 else TOILE, 'uni', 7777, dt=-1) for j in range(n)]+[pave(-56+w*j, -56+w*(j+1), 5, 6, 54, 76, ROI if j % 2 else TOILE, 'uni', g=7777, dt=1) for j in range(n)]+[pave(-57, 57, 4, 7, 48, 54, OR, 'uni', g=groupe(), dt=1)], 160, 190, 502, -46, 384)
    for x, zm, h, z1, e in ((20, H, 640, H+12, 150), (320, H, 500, H+12, 130)): y_ = round(oy-l/2-zm-h*.395); haubans_(im, ox-x, y_, [round(ox-x+e*(u-.5)) for u in np.linspace(0, 1, 5)], round(oy-z1))
    b_ = F.BARRE; F.colle(im, round(ox-(a+430-40)), round(oy-l*.4-206-11), b_)
    import barques as BA; q, u, v = BA.barque('n', 0)[:3]; x, y = round(ox-L*.5+353), round(oy-l/2-H+20); o = Image.new('RGBA', q.size); o.paste((30, 14, 4, 90), (0, 0), q.getchannel('A').point(lambda c: 255*(c > 0))); im.alpha_composite(o, (x-u-7, y-v+5)); im.alpha_composite(q, (x-u, y-v))
    p = portail(74, 86); colle_(p, 60, 16); [colle_(fort.etendard('port'), 60+q*80, 36) for q in (-1, 1)]
    t, u, v = tourelle(); im.alpha_composite(t, (round(ox+L/2-56)-u, oy-v+14-36)); f = figure_de_proue(); im.alpha_composite(f, (round(ox-L/2)-46, round(oy-l/2-H-56-46)))
    for yy in (l*.3, l*.72): g = fanal(60); im.alpha_composite(g, (round(ox+L/2-4-g.width/2), round(oy-yy-384-10-g.height+6)))
    return im, ox, oy
def tresor_port():
    """le trésor du royaume, palier 3 : l'armurerie dans la tour carrée à gauche, le fort rond de la poule au milieu, les coffres derrière leurs grilles à droite ; la poule en haut, la grande porte en bas"""
    k = .62; R, HT = 176, 122; y = -118; xa, xc = -246, 268; L = TR.tour_(0, y, R, HT, k, pied=24, cordons=(), couronne=0)
    L += [tour(0, y, HT-14, HT, ((HT-14, R+1), (HT-4, R+9), (HT, R+9)), C_, 'briques', h=8, r=R+6, g=groupe(), k_=k, dt=1)]
    for i in range(40):
        t = math.radians(i*9+4.5); u, v = (R+2)*math.cos(t), y+k*(R+2)*math.sin(t)
        if v < y-50 and abs(u) < 90: continue
        L.append(pave(u-9, u+9, v-4, v+4, HT, HT+14, C_, 'merlon', g=groupe(), dt=1))
    yt = y-56; L += TR.tour_(0, yt, 72, HT+150, k, pied=10, cordons=(HT+56,), couronne=0)+CHP.cone_royal(0, yt, 78, HT+150, 130, k)
    # l'armurerie : un corps carré, sa tour ronde crénelée, son haut toit
    L += TR.bloc(xa-88, xa+88, -176, -20, 120, pied=22)+TR.tour_(xa, -100, 66, 232, k, pied=8, cordons=(150,), couronne=16)+TR.tour_(xa, -100, 46, 262, k, pied=8, cordons=(), couronne=0)+CHP.cone_royal(xa, -100, 50, 262, 112, k)
    # la salle des coffres, une terrasse crénelée et sa tour d'angle
    L += TR.bloc(xc-110, xc+96, -160, -28, 96, pied=20)+RP.crenele(xc-60, xc+70, -152, 96, C_)+TR.tour_(xc+96, -60, 36, 170, k, pied=24, cordons=(92,), couronne=0)+CHP.cone_royal(xc+96, -60, 38, 170, 78, k)
    im, ox, oy = RP.rends(L, 900, 700, bas=50); f = lambda q, x, yy, z: im.alpha_composite(q.convert('RGBA'), (round(ox+x-q.width/2), round(oy+yy-z-q.height)))
    herbe_(im, ox, oy, 0, y+40, 140, 48, HT); ft = yt+72*k; f(coquille_eclairee(36), 0, ft, HT+84); f(image_(RP.arche(34, 40, 'vantaux', 'haute', 'port')), 0, ft, HT+2)
    fr = y+R*k; f(image_(RP.arche(84, 78, 'vantaux', 'haute', 'port')), 0, fr+4, 0); [f(image_(RP.fente('port')), x, fr-7, 54) for x in (-104, 104)]; [f(fort.etendard('port'), x, fr+1, 42) for x in (-72, 72)]
    f(image_(RP.arche(80, 72, 'vantaux', 'basse', 'port')), xa, -18, 0); [f(image_(RP.fente('port')), xa+q*66, -20, 52) for q in (-1, 1)]; CM.accroche(im, round(ox+xa), round(oy-20-88), 'epee'); [f(croisee(19, 30), xa+q*24, -100+66*k-abs(q)*3, 166) for q in (-1, 0, 1)]
    for x in (xc-54, xc+22): f(image_(RP.arche(58, 56, 'coffres', 'basse', 'port', rails=(54, 26, 6))), x, -27, 16)
    CM.accroche(im, round(ox), round(oy+fr-96), 'coffre'); f(croisee(21, 32), xc+96, -60+36*k, 116)
    return im, ox, oy
def vague_sculptee(x0, x1, h0, h1, pas=92, g=0):
    """la mer sculptée au flanc du palais : trois rangs de vagues qui montent vers la proue, chaque crête s'enroule ; l'or au bord, l'écume claire dessus"""
    W = x1-x0; s = Toile(W+80, h1+70, 4); s.cx = 20; s.X = np.mgrid[:s.a.shape[0], :s.a.shape[1]][1]-20; X, Z = s.X, s.Z
    for r, (d, T, k) in enumerate(((34, VI, 0), (17, CY, .5), (0, [tuple(c[:3]) for c in gam('0c3c5c 145878 1c7c98 48b8c8 b8f0f0')], .22))):
        u = X/pas+k; i = np.floor(u); f = u-i; p = 1-np.clip(X/W, 0, 1); h = h0+(h1-h0)*p**1.5; am = (16+26*p); corps = (Z < h*.55+d+am*(1-f)**2.2-4) & (Z >= 0) & (X >= 0) & (X < W)
        cx = (i-k)*pas+10; cz = h*.55+d+am*.72-4; R = am*.5; D = np.hypot(X-cx-R*.9, Z-cz); boucle = (D < R) & (X >= 0) & (X < W); m = corps | boucle; prof = h*.55+d+am*(1-f)**2.2-4-Z
        s.met(m, T, np.where(prof < 4, 4, np.where(prof < 9, 3, np.where((prof+f*14) % 22 < 3, 3, 2)))); s.met(boucle & (D > R-4), T, 4); an = (np.arctan2(Z-cz, X-cx-R*.9)+np.pi)/(2*np.pi); sp = boucle & (np.abs((D/R*1.6-an) % 1-.5) < .16) & (D < R-4); s.met(boucle & (D <= R-4), T, 2); s.met(sp, T, 0); s.noir(autour(m) & (X >= 0) & (X < W))
    return s.image()
def nid(r=30, h=46):
    """le nid-de-pie du palais : une corbeille de bois, quatre poteaux, un petit toit en écailles"""
    c = dict(k_=.5, dt=1); t = [tour(0, 0, 0, 26, ((0, r*.5), (26, r)), BORDE, 'douves', g=groupe(), **c), tour(0, 0, 26, 31, ((26, r+3), (31, r+3)), OR, 'uni', g=groupe(), **c), tour(0, 0, 31, 31.3, ((31, r-3), (31.3, r-3)), CHENE, 'uni', g=groupe(), **c)]+[pave(x-2, x+2, y-2, y+2, 30, 30+h, CHENE, 'uni', axe='z', g=groupe(), dt=1) for x, y in ((-r+6, 0), (r-6, 0), (-r*.45, r*.38), (r*.45, r*.38))]+[tour(0, 0, 30+h, 34+h, ((30+h, r+5), (34+h, r+5)), OR, 'uni', g=groupe(), **c), tour(0, 0, 34+h, 34+h+52, ((34+h, r+6), (34+h+20, r*.72), (34+h+52, 2)), ROI, 'ecaille', g=groupe(), **c), tour(0, 0, 84+h, 96+h, ((84+h, 3), (90+h, 5), (96+h, 1)), OR, 'uni', g=groupe(), **c)]
    q, a, b = rends(t, 110, 200, bas=30); q = np.array(q); q[q[..., 3] < 200] = 0; return Image.fromarray(q), a, b
def pont_corde(im, x0, y0, x1, y1, creux=46):
    """une passerelle de corde entre deux mâts : des lattes d'un ton chacune, deux cordes"""
    a = np.array(im); R = np.random.RandomState(4); n = x1-x0
    for x in range(x0, x1):
        t = (x-x0)/n; y = round(y0+(y1-y0)*t+creux*4*t*(1-t)); k = (x-x0)//7; c = BO[2+R.randint(0, 2) if 0 else 2+(k*7 % 5 > 2)]
        a[y-1:y+10, x] = N_; a[y:y+9, x] = (*(BO[0] if (x-x0) % 7 == 0 else c), 255); a[y+7:y+9, x, :3] = BO[1]
        for dy, e in ((-20, 3), (4, 0)):
            if not e: continue
            z = y+dy; a[z-1:z+3, x] = N_; a[z:z+2, x] = (*CORDE[3][:3], 255)
        if (x-x0) % 28 in (13, 14, 15): v = a[y-17:y-1, x]; v[:] = (*CORDE[2][:3], 255) if (x-x0) % 28 == 14 else N_
    im.paste(Image.fromarray(a))
def loggia(w, h, n):
    """une galerie ouverte : des arcades dorées, la lumière chaude du dedans, une balustrade"""
    s = Toile(w+4, h+4, 2); m = s.rect(-w//2, w//2, 0, h); s.met(m, OR_, np.where(s.Z > h-5, 3, 2)); p = w/n; u = (s.X+w/2) % p-p/2; r = p/2-4; d = (np.abs(u) < r) & (s.Z >= 3) & ((s.Z < h-7-r) | (np.hypot(u, s.Z-(h-7-r)) < r)) & m; q = np.hypot(u, s.Z-h*.3)/r; s.met(d, VIT, np.where(q < .7, 3, np.where(q < 1.1, 2, np.where(q < 1.5, 1, 0)))); s.noir(autour(d) & m); b = s.rect(-w//2, w//2, 0, 17); balustres(s, b, 0, 17); s.noir(autour(m)); return s.image()
def oeil(r=17):
    """un grand hublot rond, cerclé d'or"""
    s = Toile(2*r+6, 2*r+6, r+3); d = np.hypot(s.X, s.Z); s.met(d < r, OR_, np.where(s.X+s.Z > 6, 4, np.where(s.X+s.Z < -8, 1, 2))); v = d < r-5; s.met(v, VIT, np.where(d < r*.3, 4, np.where(d < r*.5, 3, 2))); s.met(v & ((s.X == 0) | (s.Z == 0)), FON, 1); s.noir(autour(v) & (d < r)); s.noir(autour(d < r)); return s.image()
def royal():
    """le palais, deuxième idée (R, 2/1/2027 : « le bateau royal fait trop simple, genre plein de fenêtres ») : la mer sculptée au flanc, une salle du trône vitrée, des galeries ouvertes, une fontaine sur le pont dont l'eau retombe à la mer, des nids-de-pie en tourelles reliés par des ponts de corde"""
    import fontaines as FT, trone as TN
    L, l, H = 1180, 200, 146; E_ = ((206, 430), (266, 330), (326, 235), (384, 150)); mats = ((-330, 430, 190), (20, 640, 360), (320, 560, 230)); a = -L/2
    im, ox, oy = profil(L=L, l=l, H=H, etages=E_, avant=(56, 240), mats=mats, voiles=(1, 2), canots=(), vison=True, fenetres=False); im = im.copy(); haut = 60; n = Image.new('RGBA', (im.width, im.height+haut)); n.paste(im, (0, haut)); im = n; oy += haut
    s = Toile(im.width, im.height, im.height-oy); s.cx = ox; s.X = np.mgrid[:im.height, :im.width][1]-ox
    for z0, lo in ((130, None), *((z-16, lo) for z, lo in E_)):
        x0, x1 = (-(L/2-l) if lo is None else L/2-lo), L/2-60; b = s.rect(x0, x1, z0, z0+14); ecaille(s, b, VI, 14, 7); moulure(s, s.rect(x0, x1, z0-5, z0), z0-5); [s.noir(s.rect(x0, x1, z, z+1)) for z in (z0-1, z0-6, z0+14)]
    im.alpha_composite(s.image()); f = lambda q, x, z: im.alpha_composite(q, (round(ox+x-q.width/2), round(oy-z-q.height)))
    # la mer sculptée, coupée par la coque
    v = vague_sculptee(0, 1090, 62, 98); pl = Image.new('RGBA', im.size); pl.alpha_composite(v, (round(ox-L/2+90)-20, oy-7-(v.height-4))); m = np.array(im); q = np.array(pl); ys = oy-np.mgrid[:im.height, :im.width][0]; ok = (q[..., 3] > 0) & (m[..., 3] > 250) & (ys > 8) & (ys < 124); m[ok] = q[ok]; im.paste(Image.fromarray(m))
    # la fontaine du pont, sa rigole, sa chute
    F_ = FT.fontaine('port'); q = F_[0].convert('RGBA'); fx, fy = -128, -l*.42; E = [tuple(c[:3]) for c in gam('124a6c 246e92 3488a4 58b0c0 a4e0ea')]; d = ImageDraw.Draw(im); x0 = round(ox+fx); y0 = round(oy+fy-H)+10; y1 = round(oy-H+6)
    d.rectangle((x0-12, y0, x0+12, y1), fill=N_); d.rectangle((x0-11, y0, x0+11, y1), fill=tuple(C_[2][:3])+(255,)); d.rectangle((x0-7, y0, x0+7, y1), fill=N_); d.rectangle((x0-6, y0, x0+6, y1), fill=E[2]+(255,)); TN.filet(im, ((x0, y0), (x0, y1)), 11, 11, 3, False); im.alpha_composite(q, (x0-F_[1], round(oy+fy-H)+14-F_[2])); TN.filet(im, ((x0, y1), (x0, oy-2)), 15, 20, 5, False); TN.ecume(im, x0, oy-25, 26, 2)
    c_ = s.rect(0, 0, 0, 0); d.rectangle((x0-15, y1-3, x0+15, y1+4), fill=N_); d.rectangle((x0-14, y1-2, x0+14, y1+3), fill=OR_[3]+(255,)); d.rectangle((x0-9, y1-2, x0+9, y1+4), fill=E[3]+(255,))
    F.colle(im, round(ox-(a+390)), round(oy-l*.4-206-11), F.BARRE)
    # la salle du trône et les galeries
    p = portail(74, 86); f(p, 60, 16-16+16); [f(fort.etendard('port'), 60+k*78, 62) for k in (-1, 1)]
    for i, h in enumerate((40, 50, 58, 50, 40)): f(croisee(28, h+20, jambe=3), 215+i*34, 48)
    for x in (400, 448): f(oeil(17), x, 76)
    f(loggia(238, 42, 7), 305, H+3); [f(oeil(13), x, 218) for x in (290, 340, 390, 440)]; f(croisee(54, 38), 400, 279); [f(croisee(20, 30), x, 281) for x in (462,)]; f(oeil(12), 476, 340)
    def sur(L_, w, h, x, y, z): q, u, v = rends(L_, w, h, bas=24); q = np.array(q); q[q[..., 3] < 200] = 0; im.alpha_composite(Image.fromarray(q), (round(ox+x)-u, round(oy+y-z)-v))
    n = 7; w = 112/n; sur([pave(x, x+4, y-4, y, 0, 54, CHENE, 'uni', axe='z', g=groupe(), dt=1) for x in (-52, 48) for y in (-62, 0)]+[taille([(0, .45, 1, 58+.45*3+22), (0, -.45, 1, 58+.45*70+22-14), (1, 0, 0, -56+w*(j+1)), (-1, 0, 0, 56-w*j), (0, 0, -1, -52), (0, 1, 0, 5), (0, -1, 0, 70)], ROI if j % 2 else TOILE, 'uni', 7777, dt=-1) for j in range(n)]+[pave(-56+w*j, -56+w*(j+1), 5, 6, 54, 76, ROI if j % 2 else TOILE, 'uni', g=7777, dt=1) for j in range(n)]+[pave(-57, 57, 4, 7, 48, 54, OR, 'uni', g=groupe(), dt=1)], 160, 190, 502, -46, 384)
    for x, zm, h, z1, e in ((20, H, 640, H+12, 150), (320, H, 560, H+12, 130)): haubans_(im, ox-x, round(oy-l/2-zm-h*.395), [round(ox-x+e*(u-.5)) for u in np.linspace(0, 1, 5)], round(oy-z1))
    # les nids-de-pie et leurs ponts de corde : tous à la même hauteur, entre les deux voiles
    Y = {}; N, u, v = nid()
    for x, h, zb in ((-330, 430, 326), (20, 640, H), (320, 560, H+56)): Y[x] = (round(ox-x), round(oy-l/2-zb-h)+56)
    for p0, p1 in ((320, 20), (20, -330)): pont_corde(im, Y[p0][0]+26, Y[p0][1]-32, Y[p1][0]-26, Y[p1][1]-32, 40)
    for x, y in Y.values(): im.alpha_composite(N, (x-u, y-v))
    t, u, v = tourelle(); im.alpha_composite(t, (round(ox+L/2-56)-u, oy-v+14-36)); g = figure_de_proue(); im.alpha_composite(g, (round(ox-L/2)-46, round(oy-l/2-H-56-46)))
    for yy in (l*.3, l*.72): g = fanal(60); im.alpha_composite(g, (round(ox+L/2-4-g.width/2), round(oy-yy-384-10-g.height+6)))
    return im, ox, oy
TOUT = dict(royal=lambda: propre(royal()), grand=lambda: propre(grand_galion()), tresor=lambda: propre(tresor_port()), poupe=poupe, palais=palais_profil, ville=lambda: ville(0), ville1=lambda: ville(1), ville2=lambda: ville(2), fort=maison_fort, aile=maison_aile, arm=lambda: maison_aile(arm=True), arche=arche_)
if __name__ == '__main__':
    im, ox, oy = TOUT[sys.argv[1]](); e = Image.new('RGBA', im.size, (32, 88, 132, 255)); e.alpha_composite(im); e.convert('RGB').save(sys.argv[2]); print(im.size)
