"""L'intérieur du trésor des plaines, palier 3 (`tresor.tresor3`, son dehors validé). Ce que R a décidé le 2/1/2027 : les quatre tours à œuf sont de la déco ; le pont couvert rejoint la grande salle par un escalier ; une seule chambre forte ; le bureau de la paie s'ouvre à droite de la grande salle, sans porte ; la maison de la poule est le prolongement de sa cour ; ni observatoire, ni chambre d'intendant.
Le chemin : la grande salle -> l'escalier -> la maison de la poule ; l'armurerie -> la salle de guet -> le pont -> la grande salle ; la grande salle -> le bureau de la paie.
python3 tresor_dedans.py [noms] -> art/batiments/dedans-tresor-plaines-<nom>.png"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dedans import *
import terrain as TE, denrees as DE, cour_du_roi as CR, maisons_du_roi as MR, copies as CO, marche as MC
G_ = ('hugo_ferrand', 'agnes_rudebrise', 'martin_courtepaille', 'mahaut_tournevent', 'gautier_roussel', 'helene_lafronde'); CLERC = 'ermengarde_comptebien'
@functools.lru_cache(None)
def piece(nom):
    """une pièce validée d'ailleurs, et son pied"""
    import reserve as RE
    if nom in TE.PIECES: return TE.PIECES[nom]()
    if nom in CR.PIECES: return CR.PIECES[nom]()
    if nom == 'feu': return CO.feu()
    q = MC.tas(0) if nom == 'tas' else DE.piece(nom) if nom in DE.SORTES else RE.prends(nom); q = q if isinstance(q, tuple) else (q, q.width//2, q.height); return q
def pancarte(s, x, nom, z=22): s.au_mur(CM.pancarte(nom), x, z)
def cloture(s, x, n, y):
    """une longue clôture : n bouts de trois travées ; deux bouts partagent un poteau, sinon on voit la lisse coupée. x : le premier poteau"""
    q, ox, oy = CO.cloture(4); p = ox-28
    for k in range(n): a, b = 0 if k == 0 else p, q.width if k == n-1 else p+57; s.objet((q.crop((a, 0, b, q.height)), p-a, oy), x+57*k, y)
def etendard(s, x): s.au_mur(FO.etendard('plaines', 40), x, 12)
def ecu(s, x, z, r): s.au_mur(MR.armes_(r), x, z)
def guichet_(): i = np.array(RP.arche(88, 97, 'paie', None, k=.42)); return img(i[-36:, 11:-11])      # le comptoir et son drap, pris dans le guichet du dehors
def tiroirs_(): i, ox, oy = MC.comptoir(2, 'plaines', part='fond', grand=True); b = i.getbbox(); return i.crop(b)      # le mur de tiroirs et le coffre de fer, pris au même guichet
def grande_salle():
    """4 et 5 : le tapis mène de la porte à la seule chambre forte, gardée ; à gauche, l'escalier du pont et les tables ; à droite, l'escalier de la poule, l'intendance, et le passage vers la paie"""
    W, H = 680, 400; c = W//2; s = Piece(W, H, (c-20, c+20), (122, W-122), [11, 76, 168, W-168, W-76, W-11], [(x, 176, 44) for x in (c-92, c+92)], [('D', 280, 324)])
    s.tapis_long(c-15, c+15, 112, H+20); s.pose(FOND+33, ME.escalier(42, FOND, 2)); s.pose(FOND+33, ME.escalier(W-42, FOND, 2)); s.lanternes((76, 168, W-168, W-76)); s.chambre_forte(c)
    for x in (c-92, c+92): s.brasier(x, 176)
    for i, x in enumerate((c-36, c+36)): s.quelqu_un(x, 138, G_[i])
    for x in (c-62, c+62):
        for v in (268, 372): s.objet(colonne(58), x, v)
    s.pose(100, ME.banc(98, 146, 100)); s.met(194, 106, 'foudre'); s.met(W-194, 106, 'foudre'); s.met(W-134, 102, 'tonneau'); s.met(W-108, 102, 'tonneau')
    s.tablee(104, 226, 3, 42); s.tablee(104, 338, 3, 42); s.sur(ME.CHOPE, 88, 226, 22); s.sur(ME.CHOPE_VIDE, 126, 226, 19); s.sur(ME.CHOPE, 122, 338, 22); s.quelqu_un(188, 250, G_[2])
    m = W-118; s.pose(214, ME.renforce(ME.comptoir(m-50, m+50, 214), 3)); s.quelqu_un(m-4, 194, CLERC); s.quelqu_un(W-150, 290, G_[3]); s.objet(piece('tas'), W-110, H-24); s.met(W-50, H-24, 'tonneau'); return s.finie(False)
def armurerie():
    """1 : le bas de la grosse tour ; au fond les armes et les écus, à gauche l'entraînement, à droite l'établi, l'enclume, le bac et la meule ; l'escalier monte à la salle de guet"""
    W, H = 420, 330; c = W//2; s = Piece(W, H, (c-20, c+20), (292,), [11, 62, 196, 252, W-76, W-11]); s.tapis_long(c-15, c+15, 130, H+20); s.pose(FOND+33, ME.escalier(W-42, FOND, 2)); s.lanternes((62, 196, 252, W-76))
    s.gens.append((FOND+35, lambda im: ratelier_mural(im, 130, FOND+1, FOND+35, False))); ecu(s, 130, 27, 13); pancarte(s, 224, 'epee', 26)
    s.objet(piece('cible1'), 42, 176); s.objet(piece('homme'), 112, 200); s.objet(piece('homme'), 62, 262); s.quelqu_un(150, 226, G_[2]); s.met(36, H-26, 'tonneau'); s.pose(H-26, ME.banc(88, 140, H-26))
    s.pose(110, ME.renforce(ME.etabli(302, 110, -1, 3), 3)); s.quelqu_un(290, 130, G_[3], 'N'); s.met(W-120, 200, 'enclume'); s.met(W-58, 200, 'bac'); s.peint(lambda im, _: ME.liquide(im, W-72, W-43, 174, 191, ME.ONDE, 2)); s.met(W-46, 284, 'meule'); s.met(W-116, 290, 'caisse', 'fer', 28); s.met(W-146, 290, 'caisse', 'fer', 28); return s.finie(False)
def guet():
    """2 : le haut de la grosse tour ; quatre grandes fenêtres, et de la place devant chacune pour regarder dehors ; la table de la carte ; à droite, le pont"""
    W, H = 420, 310; X = (62, 161, 259, 358); s = Piece(W, H, (W, W), X, [11, 112, 210, 308, W-11], [(W-62, 262, 40)], [('D', 150, 194)], large=True); s.lanternes((112, 210, 308))
    s.tapis_long(136, 292, 158, 226); s.tablee(214, 196, 3, 46); q = ME.carte_ile(26, 50); q = q if isinstance(q, Image.Image) else img(q); s.gens.append((196.2, lambda im: colle_(im, q, round(214-q.width/2), 196-32))); s.quelqu_un(161, 104, G_[4], 'N'); s.quelqu_un(330, 190, G_[1])
    s.met(30, 176, 'tonneau'); s.met(58, 176, 'tonneau'); s.brasier(W-62, 262); s.objet(piece('tas'), 150, H-24); s.pose(H-26, ME.banc(206, 258, H-26)); s.met(W-26, H-26, 'tonneau'); s.descend(58, 226); return s.finie()
def pont_couvert():
    """3 : le couloir de bois et ses cinq fenêtres, celles du dehors ; à gauche la tour, à droite l'escalier qui descend dans la grande salle"""
    W, H = 500, 196; s = Piece(W, H, (W, W), [50+92*k for k in range(5)], [11]+[96+92*k for k in range(4)]+[W-11], cote=[('G', 110, 150)], stade=1); s.lanternes([96+92*k for k in range(4)]); s.tapis_long(MUR+20, W-72, 115, 145)
    for x in (142, 326): s.pose(98, ME.banc(x-24, x+24, 98))
    s.met(188, 98, 'tonneau'); s.met(280, 98, 'tonneau'); s.quelqu_un(234, 136, G_[1]); s.quelqu_un(372, 136, G_[5], 'E'); s.descend(W-36, 124); return s.finie()
def maison_poule():
    """7 : en haut, la pièce de celui qui garde la poule ; en bas, la cour de la poule, qui entre dans la maison. Dans le mur de devant, comme dehors : sa petite porte à elle, à gauche, au bout de la terre battue ; la porte des gens, à droite, et son paillasson ; plus à droite, l'escalier vient de la grande salle"""
    W, H = 560, 440; x1 = 384; yc = 214; s = Piece(W, H, (412, 452), (74, 218, W-64), [11, 130, 262, 402, W-11], [(320, 108, 62)], ouverture=(206, 228))
    s.pose(108, ME.cheminee(320, 108, TA.BRIQUE)); s.peint(lambda im, _: ME.braises(im, 303, 336, 96, 102)); s.lanternes((130, 262, 402)); pancarte(s, 436, 'oeuf', 20)
    s.pose(132, ME.lit(36, 132, VERT, w=28)); s.met(66, 102, 'chevet'); s.pose(102, ME.banc(82, 122, 102)); s.met(164, 102, 'vaisselier'); s.met(206, 102, 'tonneau'); s.met(232, 102, 'tonneau'); s.tablee(180, 172, 3, 40); s.sur(ME.CHOPE, 168, 172, 22); s.met(372, 106, 'buches'); s.met(W-76, 102, 'tonneau'); s.met(W-48, 102, 'tonneau'); s.pose(150, ME.banc(296, 344, 150))
    s.cour(MUR, x1, yc, [(217, 312, 96, 46), (217, 352, 54, 44), (217, 384, 34, 42), (217, 420, 17, 90), (217, 226, 34, 70)])
    cloture(s, 20, 2, yc+4); cloture(s, 260, 2, yc+4)
    s.met(217, 316, 'nid', VERT); s.gens.append((316.2, lambda im: PO.pose(im, PO.CHOIX(), 217, 316-32)))
    s.objet(piece('paille'), 340, 300); s.objet(piece('paille'), 62, 300); s.objet(piece('farine'), 344, 350); q = bassine(3); s.objet(q, 292, 350)
    for x, v in ((50, 412), (338, 414)): s.objet((piece('le buisson')[0], 31, 42), x, v)
    s.objet(piece('le banc'), 130, 384); s.quelqu_un(270, 408, G_[0]); s.quelqu_un(432, 300, G_[1]); s.descend(W-46, 330); return s.finie()
def bureau():
    """9 : le bureau de la paie ; ce qu'on voit du dehors par le guichet, vu de près : le comptoir et son drap, et au fond le mur de tiroirs et le coffre de fer ; à droite le feu, sous la cheminée du toit ; à gauche, le passage de la grande salle"""
    W, H = 400, 286; c = 160; f = W-92; s = Piece(W, H, (c-44, c+44), (62, ), [11, 92, 228, W-11], [(f, 108, 62)], [('G', 140, 184)]); s.lanternes((92, 228))
    q = tiroirs_(); s.objet((q, q.width//2, q.height), c, FOND+12); s.pose(108, ME.cheminee(f, 108, TA.BRIQUE)); s.peint(lambda im, _: ME.braises(im, f-17, f+16, 96, 102)); s.met(f+54, 106, 'buches'); s.met(34, 102, 'tonneau'); s.met(62, 102, 'tonneau')
    s.tapis_long(W-150, W-24, 146, 210); s.pose(178, ME.renforce(ME.table(W-122, W-50, 178), 3)); s.met(W-86, 194, 'tabouret'); s.sur(ME.CHOPE, W-66, 178, 22); s.objet(piece('tas'), W-56, H-20); s.met(40, H-24, 'tonneau')
    g = guichet_(); s.objet((g, g.width//2, g.height), c, H); s.quelqu_un(c, H-32, CLERC); return s.finie(False)
PIECES = {'grande-salle': grande_salle, 'armurerie': armurerie, 'guet': guet, 'pont': pont_couvert, 'maison-de-la-poule': maison_poule, 'bureau-de-la-paie': bureau}
if __name__ == '__main__':
    for n in sys.argv[1:] or PIECES: im = PIECES[n](); im.convert('RGB').save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'batiments', f'dedans-tresor-plaines-{n}.png')); print(n, im.size)
