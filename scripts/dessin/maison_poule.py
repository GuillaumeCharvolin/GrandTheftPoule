"""La maison de la poule, au trésor des plaines, sur le modèle de la grande salle (`grande_salle.py`, validée) : en haut, la pièce de celui qui la garde ; en bas, sa cour, et son nid dans une arche du mur. R (2/1/2027) : « une grande zone en bas, mais le haut pourrait être une pièce normal » ; « un accès humain et un accès poule, comme à l'exterieur » ; « met des petites rembardes avec un accès joueur ». Se dessine par `tresor_dedans.py maison-de-la-poule`."""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grande_salle import *
def abri_(W, H, ay, arc, Y, X):
    """le fond de l'arche du nid : la brique à la lumière d'une lampe, et de la paille au sol"""
    f = RP.nappe('plaines')[:H, 300:300+W].astype(float); R = np.hypot((X-W/2)/(W*.5), (Y-H*.55)/(H*.6)); f *= np.where(R < .5, 1.25, np.where(R < .85, 1., .72))[..., None]*np.array((1, .86, .7)); r = random.Random(3)
    f[H-12:] = (150, 104, 40); f[H-12] = (70, 40, 20)
    for _ in range(W*2): x, y = r.randrange(W-5), r.randrange(H-11, H); f[y, x:x+r.randint(2, 5)] = r.choice(((196, 146, 60), (228, 184, 90), (122, 80, 32)))
    return f
RP.FONDS['abri'] = abri_
def contour(a):
    """un seul trait noir autour de ce qui est dessiné"""
    b = np.zeros((a.shape[0]+2, a.shape[1]+2, 4), np.uint8); b[1:-1, 1:-1] = a; p = b[..., 3] > 0; o = np.zeros_like(p)
    for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): o |= np.roll(p, d, ax)
    b[o & ~p] = (0, 0, 0, 255); return b
def planche_a_poule(s, a, b):
    """dans sa petite porte : le haut de la rampe de bois du dehors, ses tasseaux ton sur ton"""
    C = [tuple(int(v) for v in k[:3]) for k in CHENE]
    def f(im, _):
        for y in range(s.H-9, s.H):
            for x in range(a, b): k = y-s.H+9; im.putpixel((x, y), (*C[1 if x == (a+b)//2 else 2 if k in (2, 7) else 4 if k in (1, 6) else 3], 255))
    s.peint(f)
@functools.lru_cache(None)
def nid_():
    """son nid, à même le sol : des torons de paille tressés, le même tressage que le nid de sa grande fenêtre ; le creux à l'ombre et son lit de paille. Rend le nid, et son bord de devant, qui passe devant la poule"""
    B = [tuple(int(v) for v in k[:3])+(255,) for k in ME.BLE]; W, H = 52, 36; cx, cy = 25.5, 14.5; rx, ry, h = 23.6, 11.6, 9; a = np.zeros((H, W, 4), np.uint8); r = random.Random(4); creux = np.zeros((H, W), bool); dv = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            u, v = (x-cx)/rx, (y-cy)/ry; d = math.hypot(u, v)
            if math.hypot((x-cx)/15.4, (y-cy)/6.4) <= 1: creux[y, x] = True; a[y, x] = B[1] if r.random() < .16 and y > cy-2 else B[0]
            elif d <= 1:      # le dessus du bord : deux torons qui tournent
                t = math.atan2(v, u); k = d > .8; c = (t/(2*math.pi)*30+(.5 if k else 0)+d*1.5) % 1; a[y, x] = B[1] if c < .2 else B[4] if c < .5 and math.cos(t+.9) > -.2 else B[3] if c < .75 else B[2]; dv[y, x] = y > cy
            elif abs(u) <= 1:      # la face de devant : des torons couchés, d'un rang à l'autre ils penchent à l'inverse
                b = cy+ry*math.sqrt(1-u*u); z = y-b
                if 0 < z <= h and y > cy: l = int(z//3); g = math.asin(u)*20; c = (g/6+l*.5+(z % 3)/3*(.5 if l % 2 else -.5)) % 1; w = 3 if c < .45 else 2; w -= (z % 3 >= 2)+(l == 2); a[y, x] = B[max(0, 0 if c > .82 else min(4, w+(u > .2 and l == 0)))]; dv[y, x] = True
    a[creux & ~np.roll(creux, 1, 0)] = (*(int(v*.6) for v in B[0][:3]), 255); a[creux & ~np.roll(creux, 2, 0)] = (*(int(v*.6) for v in B[0][:3]), 255)
    q = contour(a); dev = q.copy(); m = np.zeros(q.shape[:2], bool); m[1:-1, 1:-1] = dv; m |= (q[..., :3].sum(-1) == 0) & (q[..., 3] > 0) & (np.arange(q.shape[0])[:, None] > cy+2); dev[~m] = 0; return img(q), img(dev), 27, 17
def nid(s, x, y):
    """x, y : le milieu du creux"""
    q, dev, ox, oy = nid_(); 
    def ombre(im, _):
        for v in range(-9, 10):
            for u in range(-25, 26):
                if (u/25)**2+(v/9)**2 <= 1: k = im.getpixel((x-3+u, y+10+v)); im.putpixel((x-3+u, y+10+v), (*(int(t*.66) for t in k[:3]), 255))
    s.peint(ombre)
    def f(im): colle_(im, q, x-ox, y-oy); PO.pose(im, PO.CHOIX(), x, y+6); colle_(im, dev, x-ox, y-oy)
    s.gens.append((y+18, f))
def salle():
    W, H = 600, 480; y, Z = 178, 64; f = y+Z; c = 300; hp = 236; n = 138; m = W-n; s = Piece(W, H, (c-20, c+20), (66, 180, c), [11, 122, 240, 360, W-88, W-11], [(430, 108, 58)], ouverture=(hp-9, hp+9))
    # en haut : la pièce du gardien ; l'escalier de la grande salle y arrive, à droite
    s.pose(108, ME.cheminee(430, 108, TA.BRIQUE)); s.peint(lambda im, _: ME.braises(im, 413, 446, 96, 102)); s.lanternes((122, 240, 360, W-88)); pancarte(s, W-44, 'coffre', 22)
    s.objet(piece('tas'), 40, 116); s.pose(100, ME.banc(156, 204, 100)); s.met(482, 106, 'buches'); s.tablee(150, 148, 3, 38); s.sur(ME.CHOPE, 136, 148, 22); s.quelqu_un(372, 142, G_[1]); s.descend(W-MUR-62, 92)
    etage(s, y, Z, ((c-27, c+27),)); perron(s, c, y, 40)
    # en bas : sa cour, des deux côtés de l'allée des gens ; son nid à gauche, sa paille et son grain à droite
    a, b = c-38, c+38; p = (f+112, f+152); q = (p[0]+p[1])/2
    s.cour(MUR, a, f+2, [(n, f+40, 62, 34), (n+34, f+92, 62, 54), (hp-14, f+150, 44, 62), (a, q, 50, 19), (hp, H-16, 15, 50)], mur=True); s.cour(b, W-MUR, f+2, [(b, q, 60, 19), (m-20, q-6, 74, 44)], mur=True)
    [rambarde(s, x, f+48, H-10, (p,)) for x in (a, b)]; planche_a_poule(s, hp-9, hp+9)
    for x in (n, m): face(s, RP.arche(78, 52, 'abri', None), x, f+2, y+4); [s.pose(y+5, ME.lanterne(x+k*56, f, 38)) for k in (-1, 1)]
    [face(s, FO.etendard('plaines', 42), c+k*64, f-14, y+4) for k in (-1, 1)]; nid(s, n, f-6)
    s.objet(piece('paille'), m, f+22); s.objet(piece('farine'), m+78, f+52); s.objet(bassine(3), m-22, q-2); s.objet(piece('le banc'), m+82, f+84)
    for x in (50, W-50): s.objet((piece('le buisson')[0], 31, 42), x, H-34)
    s.quelqu_un(n-64, f+92, G_[0]); s.quelqu_un(c, H-62, G_[3]); return s.finie()
