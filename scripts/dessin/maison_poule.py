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
def planche_a_poule(s, a, b):
    """dans sa petite porte : le haut de la rampe de bois du dehors (`maisons_du_roi.rampe`)"""
    y = s.H-9; s.L += [pave(a, b, y-8, s.H+20, 0, 1, CHENE, 'uni', g=ME.groupe(), pied=0, dt=0)]+[pave(a, b, y+k, y+k+2, 1, 2, CHENE, 'uni', g=ME.groupe(), pied=0, dt=2) for k in (-5, 1, 7)]
def nid(s, x, y):
    """son nid : un large rond de paille tressée sur une estrade de bois basse, et sa petite rampe devant"""
    g = ME.groupe(); z = 12; s.pose(y, [pave(x-27, x+27, y-26, y, 0, z, CHENE, g=g, dt=0), pave(x-28, x+28, y-27, y+1, z-2, z, CHENE, g=ME.groupe(), lame=7, dt=1)]); c = y-13
    s.pose(y+.1, [ME.tour(x, c, z, z+8, ((z, 13), (z+4, 18), (z+8, 16)), ME.BLE, 'osier', g=ME.groupe(), k_=.58, creux=.66, dt=0)]); s.pose(y+30, MR.rampe(x, y+1, z, 30, 15)); s.gens.append((y+.3, lambda im: PO.pose(im, PO.CHOIX(), x, c-z-2)))
def salle():
    W, H = 600, 480; y, Z = 178, 64; f = y+Z; c = 300; hp = 236; n = 138; m = W-n; s = Piece(W, H, (c-20, c+20), (66, 180, c), [11, 122, 240, 360, W-88, W-11], [(430, 108, 58)], ouverture=(hp-9, hp+9))
    # en haut : la pièce du gardien ; l'escalier de la grande salle y arrive, à droite
    s.pose(108, ME.cheminee(430, 108, TA.BRIQUE)); s.peint(lambda im, _: ME.braises(im, 413, 446, 96, 102)); s.lanternes((122, 240, 360, W-88)); pancarte(s, W-44, 'coffre', 22)
    s.pose(134, ME.lit(34, 134, VERT, w=28)); s.met(64, 102, 'chevet'); s.met(162, 102, 'tonneau'); s.met(190, 102, 'tonneau'); s.met(482, 106, 'buches'); s.tablee(178, 152, 3, 38); s.sur(ME.CHOPE, 164, 152, 22); s.quelqu_un(372, 142, G_[1]); s.descend(W-44, 92)
    etage(s, y, Z, ((c-27, c+27),)); perron(s, c, y, 40)
    # en bas : sa cour, des deux côtés de l'allée des gens ; son nid à gauche, sa paille et son grain à droite
    a, b = c-38, c+38; p = (f+112, f+152); q = (p[0]+p[1])/2
    s.cour(MUR, a, f+2, [(n, f+40, 62, 34), (n+34, f+92, 62, 54), (hp-14, f+150, 44, 62), (a, q, 50, 19), (hp, H-16, 15, 50)], mur=True); s.cour(b, W-MUR, f+2, [(b, q, 60, 19), (m-20, q-6, 74, 44)], mur=True)
    [rambarde(s, x, f+52, H-10, (p,)) for x in (a, b)]; planche_a_poule(s, hp-9, hp+9)
    for x in (n, m): face(s, RP.arche(78, 52, 'abri', None), x, f+2, y+4); [s.pose(y+5, ME.lanterne(x+k*56, f, 38)) for k in (-1, 1)]
    [face(s, FO.etendard('plaines', 42), c+k*64, f-14, y+4) for k in (-1, 1)]; nid(s, n, f+16)
    s.objet(piece('paille'), m, f+22); s.objet(piece('farine'), m+78, f+52); s.objet(bassine(3), m-22, q-2); s.objet(piece('le banc'), m+82, f+84)
    for x in (50, W-50): s.objet((piece('le buisson')[0], 31, 42), x, H-34)
    s.quelqu_un(n-64, f+92, G_[0]); s.quelqu_un(c, H-62, G_[3]); return s.finie()
