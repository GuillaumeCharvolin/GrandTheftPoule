"""La taverne du port, palier 3 (R, 2/1/2027 : « un poil plus grandiose », « les cheminées pas très bien intégrées », « un peu de place devant avec des tables », « les tables, il faut réutiliser ce qui se fait », « les carreaux un poil bizarres »).
Un grand navire retourné sert de toit à une taverne à colombages, sur son radeau. Repris : murs, fenêtres, porte, pignon, cheminées (`facades`), tables, bancs et chopes de la taverne du chêne, galerie et lampions, tonneaux, lampadaires. Neuf : la coque retournée, le gouvernail.
python3 port_taverne.py <png>"""
import sys; sys.dont_write_bytecode = True
import taverne_chene as TC, facades as FA
from navires_port import *
import cachot3 as C3
from dortoir import ME
def bruit1(a, b=0): return np.abs(np.sin(a*12.9898+b*78.233)*43758.5453) % 1
from facades import murs, fenetre, cheminee, jardiniere, porte as porte_f, pignon
BOI = t3('3a2012 5e3a20 84562e a87440 cc9c64')
def rend(L, W=700, H=420, bas=40): q = TC.rends(L, W, H, bas=bas); return net(q[0]), q[1], q[2]
def pose3(im, r, x, y): im.alpha_composite(r[0], (round(x-r[1]), round(y-r[2])))
def bord(Ld, HH):
    """le contour de la coque à l'arrière : pour chaque hauteur, jusqu'où elle va"""
    t = np.linspace(1, 0, 400); return HH*(1-t**4)**.6, t*Ld
def carene(im, ox, oy, zb, Lg, Ld, HH, n=14, trous=()):
    """la coque retournée, vue de flanc ; zb : la hauteur du plat-bord"""
    s = toile_de(im, ox, oy); X = s.X.astype(float); Z = s.Z-float(zb); t = np.where(X < 0, -X/Lg, X/Ld); bas = -13*t**2; zt = HH*np.clip(1-np.where(X < 0, t**2.7, t**4), 0, 1)**.6; m = (Z >= bas) & (Z < zt) & (t < 1); u = np.clip((Z-bas)/np.maximum(zt-bas, 1), 0, .999); z = u**.9*n*10
    bordage(s, m, z, 0, BOI, 10, 84, 4, np.where(u > .78, 1, np.where(u < .2, -1, 0))); R = np.random.RandomState(3)
    k = np.floor(z/10); b = m & (k == 1); s.met(b, VI, np.where(z % 10 > 8, 4, np.where(z % 10 < 1, 0, 2))); b = m & (k == 2) & (z % 10 < 4); s.met(b, CY, np.where(z % 10 > 2.6, 4, 2)); b = m & (k == 0); s.met(b, BOI, np.where(z > 7.5, 4, np.where(z < 1.5, 0, np.where((X+900) % 90 < 1, 0, 3)))); s.noir(autour(m))
    q = (Z >= zt-3) & (Z < zt+10) & (X > -Lg+26) & (X < Ld-10); s.met(q, BOI, np.where(Z-zt > 7, 4, np.where(Z-zt < 1, 1, np.where((X+900) % 76 < 1, 0, 3)))); s.noir(autour(q))
    # l'étrave : la pièce de bois courbe qui ferme l'avant ; le gouvernail, resté à l'arrière
    e = m & (t > .955-.05*u) & (X < 0); s.met(e, BOI, np.where(X < -Lg+5, 1, 3)); s.noir(autour(e) & m)
    # le gouvernail : il pend à l'arrière, tête en bas comme la coque ; un safran de planches, plus large en haut, tenu au bordé par deux pentures de chêne
    bx = np.interp(Z, *bord(Ld, HH)); xb = X-bx; xe = Ld+25-Z*.07-X; r = (xb > -3) & (xe > 0) & (Z > 8+np.maximum(0, 9-xe)*.9) & (Z < 122-np.maximum(0, 10-xe)*.9-(Ld+18-X)*.22) & ~m
    k = (xe//9).astype(int); s.met(r, BOI, np.where(xe % 9 < 1, 0, np.where(xe < 4, 4, np.where((Z+k*37) % 62 < 1, 0, np.where(bruit1(k*5+((Z+k*37)//62).astype(int), 3) > .5, 3, 2)))))
    for a0 in (34, 86): c = (np.abs(Z-a0) < 4.5) & (xb > -24) & (xe > 5); s.met(c, [(32, 18, 10), *BOI[:4]], np.where(Z > a0+2, 4, np.where(Z < a0-2.5, 1, 2))); [s.met(np.hypot(q, Z-a0) < 1.7, BOI, 4) for q in (xb+18, xb+9, xe-11)]; s.noir(autour(c))
    s.noir(autour(r) & ~m); ajoute(im, s); return lambda x: HH*(1-((-x/Lg)**2.7 if x < 0 else (x/Ld)**4))**.6
def cheminee_coque(im, x, y, h=58, w=20):
    """la cheminée qui perce le bordé, dans un cadre de chêne cloué"""
    s = toile_de(im, round(x), round(y)); c = s.rect(-w//2-7, w//2+7, -8, 10); s.met(c, BOI, np.where(s.Z > 7, 3, np.where(s.Z < -5, 0, 1))); s.noir(autour(c)); [s.met(np.hypot(s.X-a, s.Z+2) < 1.4, BOI, 4) for a in (-w//2-3, w//2+3)]; ajoute(im, s); pose3(im, rend(cheminee(0, 0, 0, h, 'hors', 3, w=w), 90, 150, 30), x, y)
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
        q = [pave(-6, 6, -12, 0, 0, 84, FONC, 'bois', axe='z', g=groupe(), dt=1), pave(-10, 10, -14, 3, 0, 9, FONC, 'bois', g=groupe(), dt=1), pave(-11, 11, -13, 2, 74, 82, FONC, 'bois', g=groupe(), dt=1)]; pose3(im, rend(q, 60, 130, 20), X0+u*272, yd+2)
    zb = h1+h2-4; HH = 176; a = np.array(im); zo = yd-Y; o = (np.abs(X-X0) < w+2) & (zo > zb-12) & (zo < zb+4); a[o, :3] = (a[o, :3]*.6).astype(np.uint8); im = Image.fromarray(a); haut = carene(im, X0, yd, zb, 304, 290, HH)
    for x in (-128, 142): yy = yd-zb-haut(x)+34; ombre_(im, X0+x-26, X0+x-10, yy-26, yy+14); cheminee_coque(im, X0+x, yy)
    # les lucarnes dans la coque, et le corps d'entrée
    for x, z, l in ((-196, 46, 46), (-76, 78, 50), (76, 78, 50), (196, 46, 46)):
        ombre_(im, X0+x-l/2-9, X0+x, yd-zb-z-26, yd-zb-z+9); q = murs(-l/2, l/2, 32, 30, P, 1, socle=0)+FA.pignon(-l/2, l/2, 30, 32, 'port', p=.9, e=5, dx=6, stade=3, mur=False)+FA.pignon(-l/2, l/2, 6, 32, P, p=.9, e=-1, dx=5, stade=1)[:1]+fenetre(0, 9, h=16, stade=3, pays=P, torchis=True, volets=False); pose3(im, rend(q, 120, 130, 20), X0+x, yd-zb-z+4)
    q = murs(-34, 34, h1+h2+8, 40, P, 3, sauf=[(0, 18)])+FA.pignon(-34, 34, 40, h1+h2+8, 'port', p=1.05, e=6, dx=8, stade=3, mur=False)+FA.pignon(-34, 34, 6, h1+h2+8, P, p=1.05, e=-1, dx=7, stade=1)[:1]+porte_f(0, w=26, h=36, stade=3, double=True)+fenetre(0, h1+h2+14, h=15, stade=3, pays=P, torchis=True, forme='ronde')
    pose3(im, rend(q, 160, 220, 20), X0, yd+14); FA.CM.accroche(im, round(X0), round(yd+14-50), 'chope'); [colle(im, C3.lanterne(), X0+u*25, yd+14-30) for u in (-1, 1)]
    # la terrasse : les tables de la taverne du chêne
    for x in (-250, -120, 120, 250):
        pose3(im, rend(ME.banc(-30, 30, 0)+ME.table(-32, 32, 20, 15, 12)+ME.banc(-30, 30, 34), 110, 110, 50), X0+x, yd+34); [ME.colle_(im, round(X0+x+u), round(yd+34+20-12-v), ME.CHOPE) for u, v in ((-20, 5), (3, 9), (21, 4))]
    T = P_('le tonneau'); [colle(im, T, ox+x, yd+y) for x, y in ((-318, -6), (-336, 6), (-316, 16), (306, 4), (324, 12))]; la = P_('le lampadaire')
    for x, f in ((-322, 0), (326, 1)): colle(im, la.transpose(0) if f else la, ox+x+(-2 if f else -2), oy-zs-6)
    gens(im, [(X0-70, yd+62), (X0+60, yd+44), (X0+198, yd+80), (X0-188, yd+46)]); marches(im, ox, oy, dx, 24, 64); return fin(im, ox, oy)
FONC = gam('20120a 342010 4c3018 684424 886034')
def taverne6():
    """la même, sans un gramme de métal : les bandeaux, les rives et les gouttières sont de chêne sombre"""
    v, w = FA.FER, FA.FORGE; FA.FER = FA.FORGE = gam('20120a 342010 4c3018 684424 886034')
    try: return taverne4()
    finally: FA.FER, FA.FORGE = v, w
TOUT['taverne'] = taverne6
if __name__ == '__main__': montre('taverne', sys.argv[1])
