"""Le palais du port, palier 3 (R, 2/1/2027, sur les grandes roues : « j'aime bien cette idée, mais à retravailler beaucoup : un bateau classique royal, et derrière une grande roue, un peu de fer et de pierre pour un bateau un peu plus moderne, et laisse quelques mâts quand même »).
Un galion, le palais est dans sa coque et sa poupe ; derrière, une seule grande roue de bois et de fer le pousse. Repris : coque, voiles au vison, portail, coquille éclairée, arcades, étendards, fanaux, tourelle (`galion`), pierre claire du port (`rempart`). Neuf : la roue, la ceinture de fer. python3 port_palais.py <png>"""
import sys; sys.dont_write_bytecode = True
from port_cachot import *
from navires_port import _G
import rempart as RP
from volumes import rondin
def grande_roue(r):
    """la roue à aubes : deux cercles de fer, douze rayons de chêne, des pales cerclées ; on voit l'eau à travers"""
    s = Toile(2*r+70, 2*r+70, r+35); X, Z = s.X+.5, s.Z+.5; d = np.hypot(X, Z); a = (np.degrees(np.arctan2(Z, X))+360) % 360; L_ = X+Z; n = 24
    def secteur(k, off=0): return np.abs(((a+off) % (360/k))-180/k)*np.pi/180*d
    f = secteur(n); p = (f < 7) & (d > r-20) & (d < r+20); s.met(p, BO, np.where(d > r+16, 1, np.where(f < 2, 3, np.where(L_ > 0, 3, 2)))); s.met(p & (np.abs(d-r-10) < 2.5), FE, np.where(L_ > 0, 3, 2)); s.noir(autour(p) & ~p)
    y = (secteur(12) < 5.5) & (d < r-8); s.met(y, BO, np.where(secteur(12) < 1.5, 3, np.where(L_ > 0, 3, 2))); s.noir(autour(y))
    c = (secteur(12, 15) < 2.2) & (d < r*.6) & (d > 24); s.met(c, FE, 2); s.noir(autour(c))
    for e, w, T in ((r*.6, 9, OR_), (r-6, 12, FE)): j = np.abs(d-e) < w/2; lu = L_/np.maximum(d, 1); s.met(j, T, np.where(np.abs(d-e) > w/2-2, np.where(lu > .2, 4, 1), np.where(lu > .8, 3, np.where(lu < -.6, 1, 2)))); s.noir(autour(j)); [s.met(np.hypot(X-e*math.cos(math.radians(q)), Z-e*math.sin(math.radians(q))) < 1.8, FE, 4) for q in range(0, 360, 15)]
    for R_, T, k in ((30, FE, 2), (24, OR_, 3), (16, VI, 2), (6, OR_, 4)): h = d < R_; s.met(h, T, np.where(L_ > R_*.5, min(4, k+1), np.where(L_ < -R_*.7, k-1, k))); s.noir(autour(h) & (d < R_+2))
    return s.image(), s.cx, s.sol
def pierre_(s, m, h=12, l=30): q = RP.claire('port', s.X.astype(float)+900, s.Z.astype(float), h, l); s.a[m, :3] = np.clip(q[m], 0, 255).astype(np.uint8); s.a[m, 3] = 255
def galerie(w, h, n, g=0, monde=()):
    """une galerie ouverte : le fond de planches, le plancher éclairé, des colonnes claires, un garde-corps doré ; des gens y marchent"""
    s = Toile(w+20, h+16, 6); x0, x1 = -w//2, w//2; m = s.rect(x0, x1, 0, h); X = [round(x0+w*k/n) for k in range(n+1)]; mi = [(a+b)/2 for a, b in zip(X, X[1:])]; creux(s, m, x0, x1, 0, h, g, None, [(x, h*.62) for x in mi[::2]]); im = s.image(); E = G.fort.etendard('port')
    for x in mi[1::2]: q = E.crop((0, 0, E.width, min(E.height, h-16))) if h < 66 else E; colle(im, q, s.cx+x, s.sol-h+6+q.height)
    for x in mi[::2]: lustre(im, s.cx+x, s.sol-h)
    gens(im, [(s.cx+x, s.sol-4) for x in monde]); s.a = np.array(im); [poteau_(s, x+(3 if k == 0 else -3 if k == n else 0), 0, h, 8, CREM) for k, x in enumerate(X)]; b = s.rect(x0, x1, -2, 14); G.balustres(s, b, -2, 16); s.noir(autour(b)); t = s.rect(x0-5, x1+5, h-3, h+5); G.moulure(s, t, h-3); s.noir(autour(t)); return s.image(), s.cx, s.sol
def palais5():
    L, l, H = 1080, 200, 150; et = ((206, 330), (260, 220)); gouv = G.barre; G.barre = lambda *a: []      # la barre, vue par la tranche, ne se lisait pas
    try: im, ox, oy = G.profil(L=L, l=l, H=H, etages=et, avant=(44, 210), mats=(), voiles=(), roi=True, canots=(), fenetres=False, vison=True)
    finally: G.barre = gouv
    o = Image.new('RGBA', (im.width+260, im.height+560)); o.paste(im, (0, 560)); im, oy = o, oy+560; dz = 27
    R_ = 148; cx = L/2+66; cz = dz+R_-26; q, a, b = grande_roue(R_); q = np.array(q); ze = b-np.mgrid[:q.shape[0], :q.shape[1]][0]+cz; q[ze < dz] = 0; im2 = Image.new('RGBA', im.size); im2.alpha_composite(Image.fromarray(q), (round(ox+cx-a), round(oy-cz-b)))
    # l'eau remuée, les remous au pied de la roue
    s = toile_de(im2, ox, oy); s.a = np.array(im2); fe = np.clip(1-np.abs(s.X-cx)/112, 0, 1)**.5; e = (fe > 0) & (s.Z < dz+1+5*fe+1.6*np.sin(s.X*.37)+1.2*np.sin(s.X*.83)) & (s.Z > dz-9*fe+1.8*np.sin(s.X*.29)+np.sin(s.X*.71)); s.met(e, t3('2c86a8 5cb8d0 a0dce8 d8f4f8 ffffff'), np.where((s.X*3+s.Z*7) % 11 < 4, 4, np.where((s.X+s.Z*3) % 7 < 3, 3, 2))); im2 = s.image()
    coque_ = im.copy(); im2.alpha_composite(coque_); im = im2
    # les bras de fer qui portent l'axe
    s = toile_de(im, ox, oy); X, Z = s.X, s.Z; u = X-(L/2-70); pen = (cz+46-Z)/46.; bras = (X > L/2-84) & (X < cx+4) & (np.abs(Z-cz) < 11+np.clip((cx-X)/14, 0, 12)); s.met(bras, FEN, np.where(Z-cz > 8+np.clip((cx-X)/14, 0, 12)-3, 4, np.where(Z-cz < -6-np.clip((cx-X)/14, 0, 12)+3, 1, 2))); s.noir(autour(bras)); [s.met(np.hypot(X-x, Z-cz-w) < 2, FE, 4) for x in range(L//2-76, round(cx)-30, 18) for w in (-9, 9)]
    for R2, T, k in ((27, FE, 2), (20, OR_, 3), (12, VI, 2), (5, OR_, 4)): h = np.hypot(X-cx, Z-cz) < R2; s.met(h, T, np.where(X-cx+Z-cz > R2*.5, min(4, k+1), np.where(X-cx+Z-cz < -R2*.7, k-1, k))); s.noir(autour(h) & (np.hypot(X-cx, Z-cz) < R2+2))
    ajoute(im, s)
    # le flanc : la ceinture de fer, le soubassement de pierre claire autour de la grande porte
    s = toile_de(im, ox, oy); a0 = np.array(coque_); co = a0[..., 3] > 250; Y = np.mgrid[:im.height, :im.width][0]; fond = co.shape[0]-1-np.argmax(co[::-1], 0); zw = np.where(co.any(0), fond, 0)[None, :]-Y; yr = co & (Z < H-20)
    p = Pont((coque_, ox, oy), L, l, H); fl = yr & p.avant & ~bras; c = fl & (zw >= 0) & (zw < 24); k = (X+900)//66; s.met(c, FEN, np.where(zw > 21, 4, np.where(zw < 3, 1, 2+(k % 3 == 0)))); s.noir(c & ((X+900) % 66 == 0)); s.noir(fl & (zw == 24)); o = fl & (zw > 24) & (zw < 30); s.met(o, OR_, np.where(zw > 27, 4, 2)); s.noir(fl & (zw == 30))
    for x in range(-500, 520, 22): e = c & (np.abs(X-x-.5) < 1.1) & (np.abs(zw-16.5) < 1.1); s.met(e, FE, np.where(X > x, 1, 4))
    xp = -40
    for x in (xp-82, xp+82): t = s.rect(x-22, x+23, dz+2, H+6); pierre_(s, t, 11, 24); s.noir(autour(t)); cp = s.rect(x-26, x+27, H+4, H+14); pierre_(s, cp, 10, 60); s.noir(autour(cp)); bo = s.rect(x-26, x+27, H-4, H+4); G.moulure(s, bo, H-4); s.noir(autour(bo))
    arc = s.rect(xp-60, xp+60, dz+2, H-22); pierre_(s, arc, 11, 24); s.noir(autour(arc)); frise(s, xp-60, xp+60, H-20, 14); ajoute(im, s)
    colle(im, G.portail(84, 92), ox+xp, oy-dz-4); [colle(im, G.fort.etendard('port'), ox+x, oy-dz-34) for x in (xp-82, xp+82)]
    # de grandes arcades plutôt que des rangs de fenêtres, et la coquille de la poule à la poupe
    for x, w, n, mo in ((-232, 156, 4, (-50, 22, 60)), (148, 150, 4, (-54, -12, 46))): pose3(im, galerie(w, 72, n, 3, mo), ox+x, oy-dz-38)
    s = toile_de(im, ox, oy); frise(s, 218, 500, et[0][0]-26, 14); ajoute(im, s)
    for x in (300, 346, 392, 438): colle(im, G.croisee(23, 34), ox+x, oy-dz-38)
    pose3(im, galerie(220, 44, 6, 5, (-60, 40)), ox+336, oy-H-8); colle(im, G.coquille_eclairee(34), ox+390, oy-et[0][0]-6)
    t, a, b = G.tourelle(); im.alpha_composite(t, (round(ox+506-a), round(oy-26-b)))
    # le pont et la mâture
    yb = oy-H-l/2; im0 = im.copy()
    V1 = ((-296, 400, ((270, 120, .66), (190, 92, .95))), (6, 520, ((330, 170, .58), (240, 120, .9))), (292, 330, ()))
    for x, h, vs in V1:
        zs = yb if x < 200 else oy-et[0][0]-l/2; barre(im, ox+x, zs, ox+x, zs-h, 17); s = toile_de(im, round(ox+x), round(zs))
        for z in (0, h*.3, h*.6): q = s.rect(-10, 11, round(z), round(z)+8); s.met(q, FEN if z else FON, np.where(s.Z > z+5, 4, 2)); s.noir(autour(q))
        ajoute(im, s); G.haubans_(im, ox+x, round(zs-h*.5), [ox+x+k for k in (-62, -38, 38, 62)], round(oy-H-14) if x < 200 else round(oy-et[0][0]-14))
        for j, (w, hv, u) in enumerate(vs or ((170, 0, .6), (120, 0, .9))):
            y = zs-h*u
            if hv: v = G.voile(w-20, hv, plis=max(5, 2*round((w-20)/90)+1)); v = G.voile_vison(v) if j == 0 else v; im.alpha_composite(v, (round(ox+x-v.width/2), round(y+2)))
            else:
                n = w//20; g = groupe(); f = rend([rondin(-w/2+10+(w-20)/n*i, -w/2+10+(w-20)/n*(i+1), 0, 10, 8 if i % 2 else 9.5, TOILE, 'uni', g=g, dt=0) for i in range(n)], w+20, 44, 14); im.alpha_composite(f[0], (round(ox+x-f[1]), round(y+18-f[2]+4)))
            barre(im, ox+x-w/2, y, ox+x+w/2, y, 11)
        F.flamme(im, round(ox+x+1), round(zs-h-4), G.OR if x == 6 else VIOLET, 62)
    for x in (-190, 130): pose3(im, rend(F.ecoutille(0, 0, 0, 70, 40, pas=8, e=2.8), 120, 90, 20), ox+x, oy-H-44)
    [colle(im, P_('la vasque de braises'), ox+x, oy-H-12) for x in (xp-82, xp+82)]      # devant les haubans
    AR = P_("l'arbre en bac du roi")
    for x, y in ((-104, 62), (64, 62)): colle(im, AR, ox+x, oy-H-y)
    colle(im, AR, ox+388, oy-et[1][0]-60)
    gens(im, [(ox-30, oy-H-34), (ox+30, oy-H-48), (ox-350, oy-H-96), (ox+236, oy-et[0][0]-22), (ox+176, oy-H-34)])
    proue(im, ox, oy, -540, H+185); colle(im, G.fanal(62), ox+446, oy-et[1][0]-26); marches(im, ox, oy, xp, dz+3, 84, 4); return fin(im, ox, oy)
TOUT['palais'] = palais5
if __name__ == '__main__': montre('palais', sys.argv[1])
