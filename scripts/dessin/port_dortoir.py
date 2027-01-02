"""Le dortoir du port, palier 3 (R, 2/1/2027 : « j'aime bien l'idée de la flottille, mais en complément d'un bateau ou d'une structure plus simple par laquelle on peut rentrer »).
Au milieu, la maison des gardes, une grande péniche où l'on entre ; de chaque côté, les péniches-chambrées, reliées à elle par des passerelles. Un palier de plus : deux péniches de plus. Repris : murs, fenêtres, porte, pignon, cheminée (`facades`), lampions, bancs. Neuf : les coques et leurs toits ronds. python3 port_dortoir.py <png>"""
import sys; sys.dont_write_bytecode = True
from port_herbo import *
from navires_port import _G
import copies_mur as CM
CM.E_['lit'] = (dict(a='5a2c10', b='8a4c20', c='b0682c', d='3c2470', e='5c3ca4', f='8460d0', g='fffcec', h='d8ccb0'), '''
..kkk...........
.kcbak..........
.kcbakkkk.......
.kcbkggghkkkkk..
.kcbkgghkffffek.
.kcbkkkkffffeekk
.kcbkffffffeedkb
.kcbkeeeeeeddkcb
.kcbkkkkkkkkkkcb
.kcbcccccccccccb
.kcbbbbbbbbbbbba
.kcbkkkkkkkkkkcb
.kkk..........kk
''')      # l'enseigne du lit
COUL = (t3('241446 3c2470 5c3ca4 8460d0 b498f0'), t3('0c3c4c 145c70 1c8498 48b4c0 a0e4e4'))
def coque_nez(s, r, hz, g=0):
    """l'avant d'une péniche, le nez vers nous : le bordé qui se resserre vers l'étrave"""
    X, Z = s.X+.5, s.Z.astype(float); u = np.abs(X)/r; bas = hz*.9*np.clip(u, 0, 1)**2.6; co = (u < 1) & (Z >= bas) & (Z < hz); v = (Z-bas)/np.maximum(hz-bas, 1)*hz; bordage(s, co, v, 0, BO, 8, 64, g+2, np.where(X > r*.45, 1, np.where(X < -r*.5, -1, 0)))
    b = co & (Z >= hz-12) & (Z < hz-5); s.met(b, VI, np.where(Z > hz-7, 4, 2)); b = co & (Z >= hz-14) & (Z < hz-12); s.met(b, CY, 3); p = (u < 1.02) & (Z >= hz-4) & (Z < hz+3); s.met(p, BO, np.where(Z > hz, 4, 2)); s.noir(autour(co)); s.noir(autour(p)); e = s.rect(-4, 5, -3, hz+8); s.met(e, BO, np.where(X > 1, 3, 2)); s.noir(autour(e))
def peniche4(k=0, w=108, D=104):
    """une chambrée : le toit rond en bardeaux, la façade de planches, une vraie porte et une fenêtre ronde"""
    s = Toile(w+40, D+190, 14); X, Z = s.X+.5, s.Z.astype(float); r = w/2; hz, zp, H = 38, 52, 52; arc = lambda e: np.sqrt(np.clip(1-(X/(r+e))**2, 0, 1)); mur = 20; top = zp+mur+H*arc(5)
    t = (np.abs(X) < r+5) & (Z >= zp+mur-4) & (Z < top+D); bardeaux_(s, t, np.arcsin(np.clip(X/(r+5), -1, 1))*r, Z-top+400, COUL[k % 2], 13, 10, k)
    for c, f in ((t & (X < -r*.62), .74), (t & (X > r*.3) & (X < r*.74), 1.12)): s.a[c, :3] = np.minimum(255, s.a[c, :3]*f).astype(np.uint8)
    fa = (np.abs(X) < 8) & (Z >= top+D-5) & (Z < top+D+2); s.noir(autour(t)); 
    f = (np.abs(X) < r-3) & (Z >= zp) & (Z < zp+mur+(H-6)*arc(-3)); bordage(s, f, X+900., 0, BO, 9, 400, k+6); o = f & (Z > zp+mur+(H-6)*arc(-3)-7); s.a[o, :3] = (s.a[o, :3]*.6).astype(np.uint8); s.noir(autour(f))
    a = (np.abs(X) < r+5) & (Z >= zp+mur-6) & (Z < top) & (Z >= zp+mur+(H-6)*arc(-3)*1.0); s.met(a, BO, np.where(Z > top-3, 4, np.where(X > 0, 3, 2))); s.noir(autour(a) & ~a)
    p = (np.abs(X) < r+1) & (Z >= hz) & (Z < zp); s.met(p, [c[:3] for c in PONT], np.where((Z-hz) % 7 == 0, 1, 3)); s.noir(autour(p)); coque_nez(s, r+3, hz, k); im = s.image()
    pose3(im, rend(porte_f(0, w=17, h=30, stade=1)+fenetre(26, 15, h=15, stade=1, pays='hors', forme='ronde'), 110, 90, 20), s.cx-13, s.sol-zp+1); pose3(im, rend(cheminee(0, 0, 0, 34, 'hors', 3, w=13), 60, 90, 20), s.cx+24, s.sol-zp-mur-H-D+34); TC.lampion(im, s.cx-34, s.sol-zp-mur-12, s.sol-zp-22); return im, s.cx, s.sol
def maison_gardes():
    """la péniche des gardes, celle où l'on entre : la même coque et le même toit rond, en grand, deux étages, la grande porte sous son porche"""
    w, D = 232, 112; s = Toile(w+60, 470, 14); r = w/2; X, Z = s.X+.5, s.Z.astype(float); hz, zp, H, mur = 42, 70, 92, 56; arc = lambda e: np.sqrt(np.clip(1-(X/(r+e))**2, 0, 1)); top = zp+mur+H*arc(5); P = 'hors'
    t = (np.abs(X) < r+5) & (Z >= zp+mur-5) & (Z < top+D); bardeaux_(s, t, np.arcsin(np.clip(X/(r+5), -1, 1))*r, Z-top+400, COUL[0], 14, 11, 3)
    for c, f in ((t & (X < -r*.62), .74), (t & (X > r*.3) & (X < r*.74), 1.12)): s.a[c, :3] = np.minimum(255, s.a[c, :3]*f).astype(np.uint8)
    s.noir(autour(t))
    for d in (D*.36, D*.7): c = t & (Z-top > d-5) & (Z-top < d+5); s.met(c, CY, np.where(Z-top > d+2, 4, np.where(X > r*.3, 3, 2))); s.noir(autour(c) & t)
    hf = zp+mur+(H-8)*arc(-4); f = (np.abs(X) < r-4) & (Z >= zp) & (Z < hf); bordage(s, f, X+900., 0, BO, 10, 400, 9); o = f & (Z > hf-9); s.a[o, :3] = (s.a[o, :3]*.6).astype(np.uint8); s.noir(autour(f))
    for z in (zp+52, zp+98): c = f & (Z >= z) & (Z < z+8); s.met(c, [q_[:3] for q_ in FONC], np.where(Z > z+5, 4, np.where(Z < z+2, 1, 2))); s.noir(autour(c) & f)
    for x in (-88, -30, 30, 88): c = f & (np.abs(X-x) < 4) & (Z < zp+52); s.met(c, [q_[:3] for q_ in FONC], np.where(X > x+1, 4, 2)); s.noir(autour(c) & f)
    a = (np.abs(X) < r+5) & (Z >= zp+mur-7) & (Z < top) & (Z >= hf); s.met(a, BO, np.where(Z > top-3, 4, np.where(Z < hf+3, 1, np.where(X > 0, 3, 2)))); s.noir(autour(a))
    p = (np.abs(X) < r+1) & (Z >= hz) & (Z < zp); s.met(p, [c[:3] for c in PONT], np.where((Z-hz) % 7 == 0, 1, np.where((X+900+(Z//7)*29) % 70 < 1, 1, 3))); s.noir(autour(p)); coque_nez(s, r+3, hz, 3); im = s.image()
    L = porte_f(0, w=28, h=34, stade=3, double=True)
    for x in (-60, 60): L += fenetre(x, 16, h=18, stade=3, pays=P, volets=False)
    for x in (-78, -39, 39, 78): L += fenetre(x, 64, h=18, stade=3, T=VIOLET, pays=P, volets=False)
    for x in (-38, 38): L += fenetre(x, 111, h=14, stade=3, pays=P, forme='ronde')
    pose3(im, rend(L, 320, 330, 20), s.cx, s.sol-zp+2); E = G.fort.etendard('port'); colle(im, E, s.cx, s.sol-zp-106-2)
    for u in (-1, 1): TC.lampion(im, s.cx+u*23, s.sol-zp-38, s.sol-zp-20)
    CM.accroche(im, s.cx, s.sol-zp-37, 'lit')
    for x, yy in ((-62, 210), (64, 210)): pose3(im, rend(cheminee(0, 0, 0, 50, P, 3, w=17), 80, 130, 20), s.cx+x, s.sol-zp-yy)
    pose3(im, rend(ME.banc(-76, -44, 0)+ME.banc(44, 76, 0), 220, 60, 20), s.cx, s.sol-zp+12); gens(im, [(s.cx-96, s.sol-zp+18), (s.cx+98, s.sol-zp+16)]); marches(im, s.cx, s.sol, 0, hz+6, 46, 6); return im, s.cx, s.sol
def dortoir5():
    W = 800; im = Image.new('RGBA', (W, 520)); ox, oy = W//2, 480; X = ((-294, 0, 0), (-182, 1, 1), (182, 0, 2), (294, 1, 3))
    for x, k, n in X: q, a, b = peniche4(k+2*(n//2)); im.alpha_composite(q, (ox+x-a, oy-b-(8 if n in (1, 2) else 0)))
    pose3(im, maison_gardes(), ox, oy)
    im, ox, oy = fin(im, ox, oy)
    for x0, x1, z in ((-240, -236, 46), (236, 240, 46), (-132, -116, 53), (116, 132, 53)):      # les passerelles, d'un pont à l'autre
        s = toile_de(im, ox, oy); xm = (x0+x1)/2; h = (x1-x0)/2+12; b = (np.abs(s.X-xm) < h) & (s.Z >= z-7) & (s.Z < z+6); s.met(b, [c[:3] for c in PONT], np.where(s.Z < z-4, 1, np.where((s.X+900) % 7 == 0, 1, 3))); s.noir(autour(b)); ajoute(im, s)
    return im, ox, oy
TOUT['dortoir'] = dortoir5
if __name__ == '__main__': montre('dortoir', sys.argv[1])
