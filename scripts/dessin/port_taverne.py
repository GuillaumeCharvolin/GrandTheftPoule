"""La taverne du port, palier 3 (R, 2/1/2027 : « un poil plus grandiose », « les cheminées pas très bien intégrées », « un peu de place devant avec des tables », « les tables, il faut réutiliser ce qui se fait », « les carreaux un poil bizarres »).
Un grand navire retourné sert de toit à une taverne à colombages, sur son radeau. Repris : murs, fenêtres, porte, pignon, cheminées (`facades`), tables, bancs et chopes de la taverne du chêne, galerie et lampions, tonneaux, lampadaires. Neuf : la coque retournée, le gouvernail.
python3 port_taverne.py <png>"""
import sys; sys.dont_write_bytecode = True
import taverne_chene as TC, facades as FA
from navires_port import *
from dortoir import ME
from facades import murs, fenetre, cheminee, jardiniere, porte as porte_f, pignon
BOI = t3('3a2012 5e3a20 84562e a87440 cc9c64')
def rend(L, W=700, H=420, bas=40): q = TC.rends(L, W, H, bas=bas); return net(q[0]), q[1], q[2]
def pose3(im, r, x, y): im.alpha_composite(r[0], (round(x-r[1]), round(y-r[2])))
def carene(im, ox, oy, zb, Lg, Ld, HH, n=14, trous=()):
    """la coque retournée, vue de flanc ; zb : la hauteur du plat-bord"""
    s = toile_de(im, ox, oy); X = s.X.astype(float); Z = s.Z-float(zb); t = np.where(X < 0, -X/Lg, X/Ld); bas = -13*t**2; zt = HH*np.clip(1-np.where(X < 0, t**2.7, t**4), 0, 1)**.6; m = (Z >= bas) & (Z < zt) & (t < 1); u = np.clip((Z-bas)/np.maximum(zt-bas, 1), 0, .999); z = u**.9*n*10
    bordage(s, m, z, 0, BOI, 10, 84, 4, np.where(u > .78, 1, np.where(u < .2, -1, 0))); R = np.random.RandomState(3)
    k = np.floor(z/10); b = m & (k == 1); s.met(b, VI, np.where(z % 10 > 8, 4, np.where(z % 10 < 1, 0, 2))); b = m & (k == 2) & (z % 10 < 4); s.met(b, CY, np.where(z % 10 > 2.6, 4, 2)); b = m & (k == 0); s.met(b, BOI, np.where(z > 7.5, 4, np.where(z < 1.5, 0, np.where((X+900) % 90 < 1, 0, 3)))); s.noir(autour(m))
    q = (Z >= zt-3) & (Z < zt+10) & (X > -Lg+26) & (X < Ld-10); s.met(q, BOI, np.where(Z-zt > 7, 4, np.where(Z-zt < 1, 1, np.where((X+900) % 76 < 1, 0, 3)))); s.noir(autour(q))
    # l'étrave : la pièce de bois courbe qui ferme l'avant ; le gouvernail, resté à l'arrière
    e = m & (t > .955-.05*u) & (X < 0); s.met(e, BOI, np.where(X < -Lg+5, 1, 3)); s.noir(autour(e) & m)
    xg = X-Ld+44-(Z-60)*.1; r = (xg > 0) & (xg < 30+7*np.sin(np.clip(Z-70, 0, 120)/120*math.pi)) & (Z > 30) & (Z < HH-6-np.maximum(0, 10-xg)*1.3) & ~m; s.met(r, BOI, np.where(xg % 12 < 1, 0, np.where(xg > 22, 3, 2)))
    for zz in (HH-34, HH-78): c = (np.abs(Z-zz) < 3.5) & (xg > -14) & (xg < 31+7) & (r | (m & (xg < 4))); s.met(c, [c_[:3] for c_ in M.FER], np.where(Z > zz+1, 4, np.where(Z < zz-2, 1, 2))); s.noir(autour(c) & (r | m)); [s.met(np.hypot(xg-d, Z-zz) < 1.6, [c_[:3] for c_ in M.FER], 4) for d in (10, 24)]
    s.noir(autour(r) & ~m); ajoute(im, s); return lambda x: HH*(1-((-x/Lg)**2.7 if x < 0 else (x/Ld)**4))**.6
def cheminee_coque(im, x, y, h=58, w=20):
    """la cheminée qui perce le bordé : un cadre de bois autour du trou, le plomb en bas, l'ombre à gauche"""
    s = toile_de(im, round(x), round(y)); c = s.rect(-w//2-7, w//2+7, -8, 12); s.met(c, [c_[:3] for c_ in M.FER], np.where(s.Z > 8, 3, np.where(s.Z < -5, 1, 2))); s.noir(autour(c)); [s.met(np.hypot(s.X-a, s.Z-b) < 1.3, [c_[:3] for c_ in M.FER], 4) for a in (-w//2-4, w//2+4) for b in (-4, 7)]; ajoute(im, s); pose3(im, rend(cheminee(0, 0, 0, h, 'hors', 3, w=w), 90, 150, 30), x, y)
def radeau_(w, d, h):
    import flottants as FL; v = FL.PONT; FL.PONT = gam('4a2e14 6e4722 8e6232 a87a44 c0945a')
    try: return FL.radeau(w, d, h)
    finally: FL.PONT = v
def ombre_(im, x0, x1, y0, y1):
    """une ombre portée, à gauche, seulement sur ce qui est déjà là"""
    a = np.array(im); q = a[round(y0):round(y1), round(x0):round(x1)]; m = q[..., 3] > 250; q[m, :3] = (q[m, :3]*.62).astype(np.uint8); im.paste(Image.fromarray(a))
def taverne4():
    W = 352; im, ox, oy = radeau_(2*W, 236, 560); yf = 92; zs = 24; s = toile_de(im, ox, oy); yd = oy-zs-yf; w = 246; dx = -14; X0 = ox+dx
    # l'ombre du bâtiment sur le radeau
    a = np.array(im); Y, X = np.mgrid[:im.height, :im.width]; o = (X > X0-w-46) & (X < X0+w) & (Y > yd-70) & (Y < yd+9) & (a[..., 3] > 250); a[o, :3] = (a[o, :3]*.68).astype(np.uint8); im = Image.fromarray(a)
    h1, h2 = 46, 38; P = 'hors'; L = murs(-w, w, h1, 60, P, 3, sauf=[(0, 34)])+murs(-w-2, w+2, h2, 64, P, 3, y=4, z=h1+2)+[pave(x, x+3.4, 0, 6.4, h1-3, h1+2, FONC, 'uni', g=groupe(), dt=1) for x in np.arange(-w+6, w-4, 13)]; pots = []
    for x in (-206, -140, -74, 74, 140, 206): L += fenetre(x, 15, h=17, stade=3, T=VIOLET, pays=P, torchis=True, forme='large')+jardiniere(x, 15, w=31); pots.append((x, 15, 0))
    for x in (-218, -168, -118, -68, 68, 118, 168, 218): L += fenetre(x, h1+11, y=4, h=16, stade=3, T=VIOLET, pays=P, torchis=True)
    pose3(im, rend(L), X0, yd)
    for x, z, y in pots: FA.fleurs(im, round(X0+x), round(yd+y-z+13), 31, g=x)
    for u in (-1, 1):      # les deux grosses béquilles qui portent la coque
        q = [pave(-6, 6, -12, 0, 0, 84, FONC, 'bois', axe='z', g=groupe(), dt=1), pave(-10, 10, -14, 3, 0, 7, gam('2a2c34 444854 666c7a 8c94a4 b8c0cc'), 'maconne', h=7, l=10, g=groupe(), dt=1), pave(-11, 11, -13, 2, 74, 82, FONC, 'bois', g=groupe(), dt=1)]; pose3(im, rend(q, 60, 130, 20), X0+u*272, yd+2)
    zb = h1+h2-4; HH = 176; a = np.array(im); zo = yd-Y; o = (np.abs(X-X0) < w+2) & (zo > zb-12) & (zo < zb+4); a[o, :3] = (a[o, :3]*.6).astype(np.uint8); im = Image.fromarray(a); haut = carene(im, X0, yd, zb, 304, 290, HH)
    for x in (-128, 142): yy = yd-zb-haut(x)+34; ombre_(im, X0+x-26, X0+x-10, yy-26, yy+14); cheminee_coque(im, X0+x, yy)
    # les lucarnes dans la coque, et le corps d'entrée
    for x, z, l in ((-196, 46, 46), (-76, 78, 50), (76, 78, 50), (196, 46, 46)):
        ombre_(im, X0+x-l/2-9, X0+x, yd-zb-z-26, yd-zb-z+9); q = murs(-l/2, l/2, 32, 30, P, 1, socle=0)+FA.pignon(-l/2, l/2, 30, 32, 'port', p=.9, e=5, dx=6, stade=3, mur=False)+FA.pignon(-l/2, l/2, 6, 32, P, p=.9, e=-1, dx=5, stade=1)[:1]+fenetre(0, 9, h=16, stade=3, pays=P, torchis=True, volets=False); pose3(im, rend(q, 120, 130, 20), X0+x, yd-zb-z+4)
    q = murs(-34, 34, h1+h2+8, 40, P, 3, sauf=[(0, 18)])+FA.pignon(-34, 34, 40, h1+h2+8, 'port', p=1.05, e=6, dx=8, stade=3, mur=False)+FA.pignon(-34, 34, 6, h1+h2+8, P, p=1.05, e=-1, dx=7, stade=1)[:1]+porte_f(0, w=26, h=36, stade=3, double=True)+fenetre(0, h1+h2+14, h=15, stade=3, pays=P, torchis=True, forme='ronde')
    pose3(im, rend(q, 160, 220, 20), X0, yd+14); FA.CM.accroche(im, round(X0), round(yd+14-50), 'chope'); [TC.lampion(im, round(X0+u*25), round(yd+14-62), round(yd+14-38)) for u in (-1, 1)]
    # la terrasse : les tables de la taverne du chêne
    for x in (-250, -120, 120, 250):
        pose3(im, rend(ME.banc(-30, 30, 0)+ME.table(-32, 32, 20, 15, 12)+ME.banc(-30, 30, 34), 110, 110, 50), X0+x, yd+34); [ME.colle_(im, round(X0+x+u), round(yd+34+20-12-v), ME.CHOPE) for u, v in ((-20, 5), (3, 9), (21, 4))]
    T = P_('le tonneau'); [colle(im, T, ox+x, yd+y) for x, y in ((-318, -6), (-336, 6), (-316, 16), (306, 4), (324, 12))]; la = P_('le lampadaire')
    for x, f in ((-322, 0), (326, 1)): colle(im, la.transpose(0) if f else la, ox+x+(-2 if f else -2), oy-zs-6)
    gens(im, [(X0-70, yd+62), (X0+60, yd+44), (X0+198, yd+80), (X0-188, yd+46)]); marches(im, ox, oy, dx, 24, 64); return fin(im, ox, oy)
FONC = gam('20120a 342010 4c3018 684424 886034')
TOUT['taverne'] = taverne4
if __name__ == '__main__': montre('taverne', sys.argv[1])
