"""La maison de la poule, au trésor des plaines, sur le modèle de la grande salle (`grande_salle.py`, validée) : en haut, la pièce de celui qui la garde ; en bas, sa cour, et son nid dans une arche du mur. R (2/1/2027) : « une grande zone en bas, mais le haut pourrait être une pièce normal » ; « un accès humain et un accès poule, comme à l'exterieur ». Se dessine par `tresor_dedans.py maison-de-la-poule`."""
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
def salle():
    W, H = 560, 474; y, Z = 178, 64; f = y+Z; c = 200; x1 = 392; xe = W-116; s = Piece(W, H, (xe-20, xe+20), (), [11, 128, 232, 372, W-96, W-11], [(284, 108, 58), (c-64, f+4, 34), (c+64, f+4, 34)], ouverture=(c-11, c+11))
    # en haut : la pièce du gardien ; l'escalier de la grande salle y arrive
    s.pose(108, ME.cheminee(284, 108, TA.BRIQUE)); s.peint(lambda im, _: ME.braises(im, 267, 300, 96, 102)); [s.au_mur(OEUF(20, 27), x, 12) for x in (70, 418)]; s.lanternes((128, 232, 372, W-96)); pancarte(s, W-44, 'coffre', 22)
    s.pose(134, ME.lit(34, 134, VERT, w=28)); s.met(64, 102, 'chevet'); s.au_mur(OEUF(), 180, 3); s.met(146, 102, 'tonneau'); s.met(214, 102, 'tonneau'); s.met(336, 106, 'buches'); s.tablee(178, 152, 3, 38); s.sur(ME.CHOPE, 164, 152, 22); s.quelqu_un(396, 140, G_[1]); s.descend(W-44, 92)
    etage(s, y, Z, ((xe-24, xe+24),)); perron(s, xe, y, 34)
    # en bas : sa cour, son nid sous l'arche ; la terre battue va du nid à sa petite porte
    s.cour(MUR, x1, f+2, [(c, f+34, 84, 44), (c, f+84, 66, 52), (c, f+140, 42, 60), (c, H-34, 29, 44), (c, H, 18, 90)], mur=True)
    face(s, RP.arche(74, 52, 'abri', None), c, f+2, y+4); [face(s, FO.etendard('plaines', 42), c+q*100, f-14, y+4) for q in (-1, 1)]; [s.pose(y+5, ME.lanterne(c+q*64, f, 38)) for q in (-1, 1)]
    s.met(c, f+20, 'nid', VERT); s.gens.append((f+20.2, lambda im: PO.pose(im, PO.CHOIX(), c, f+20-32)))
    for q in (-1, 1): s.objet(piece('paille'), c+q*142, f+52); s.objet((piece('le buisson')[0], 31, 42), c+q*146, H-34)
    s.objet(bassine(3), c+66, f+98); s.objet(piece('farine'), c+146, f+104); s.objet(piece('le banc'), c-130, f+110); s.quelqu_un(c-62, H-40, G_[0]); s.quelqu_un(xe+50, 360, G_[3]); return s.finie()
