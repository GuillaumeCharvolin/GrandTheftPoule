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
def mannequin_():
    q = ME.mannequin(ME.ACIER_); xs, ys = [k[0] for k in q], [k[1] for k in q]; a = np.zeros((max(ys)-min(ys)+1, max(xs)-min(xs)+1, 4), np.uint8)
    for (x, y), c in q.items(): a[y-min(ys), x-min(xs)] = c
    return a
def mannequin(s, x, y): q = img(mannequin_()); s.objet((AR.ombre(), 9, 2), x, y); s.objet((q, q.width//2, q.height), x, y+.1)
@functools.lru_cache(None)
def epees():
    """le tonneau d'épées du râtelier du roi, ouvert"""
    i, ox, oy = FA.rends(ME.tonneau(0, 0, 'vide', r=11, h=21), 60, 80, bas=14); i = i.copy(); d = i.load(); T = dict(k=N[:3], C=FER[1][:3], D=FER[2][:3], E=FER[3][:3], G=FER[4][:3], o=OR[1][:3], O=OR[2][:3], P=OR[4][:3], w=ACAJOU[2][:3])
    for u, v in ((-6, 2), (6, 2), (0, 5)): MR.lettres_(d, ox+u, oy-46+v, [l for l in MR.LAME[::-1]][:15], T, 1)
    return i, ox, oy
def pancarte(s, x, nom, z=22): s.au_mur(CM.pancarte(nom), x, z)
def cloture(s, x, n, y):
    """une longue clôture : n bouts de trois travées ; deux bouts partagent un poteau, sinon on voit la lisse coupée. x : le premier poteau"""
    q, ox, oy = CO.cloture(4); p = ox-28
    for k in range(n): a, b = 0 if k == 0 else p, q.width if k == n-1 else p+57; s.objet((q.crop((a, 0, b, q.height)), p-a, oy), x+57*k, y)
def etendard(s, x): s.au_mur(FO.etendard('plaines', 40), x, 12)
def grande_salle():
    """4 et 5 : le plan des trois palais ; le tapis mène de la porte à la seule chambre forte, gardée ; à gauche, l'escalier du pont et les tables ; à droite, l'escalier de la poule, l'intendance, et le passage vers la paie"""
    W, H = 640, 420; c = W//2; a, b, y = c-116, c+116, 176
    s = Piece(W, H, (c-20, c+20), (122, W-122), [11, 76, 168, a+34, b-34, W-168, W-76, W-11], [(x, 214, 44) for x in (c-98, c+98)], [('D', 300, 344)])
    s.tapis_long(c-15, c+15, y+6, H-11); s.pose(FOND+33, ME.escalier(42, FOND, 2)); s.pose(FOND+33, ME.escalier(W-42, FOND, 2)); s.lanternes((76, 168, W-168, W-76))
    for x in range(-88, 89, 44): s.met(c+x, 108, 'coffre')
    for x in (-88, -48, 48, 88): s.met(c+x, 146, 'coffre')
    s.grille(a, b, y, (c-14, c+14)); pancarte(s, c, 'coffre', 24); [etendard(s, c+u) for u in (-50, 50)]
    for x in (c-98, c+98): s.brasier(x, 214)
    for i, x in enumerate((c-36, c+36)): s.quelqu_un(x, 212, G_[i])
    for x in (c-62, c+62):
        for v in (290, 392): s.objet(colonne(58), x, v)
    s.met(184, 106, 'foudre'); s.pose(100, ME.banc(98, 146, 100)); s.tablee(104, 236, 3, 42); s.tablee(104, 350, 3, 42); s.sur(ME.CHOPE, 88, 236, 22); s.sur(ME.CHOPE_VIDE, 126, 236, 19); s.sur(ME.CHOPE, 122, 350, 22); s.quelqu_un(188, 262, G_[2])
    s.met(W-184, 106, 'foudre'); s.met(W-136, 102, 'coffre'); s.met(W-106, 102, 'coffre'); m = W-106; s.pose(244, ME.renforce(ME.comptoir(m-50, m+50, 244), 3)); s.quelqu_un(m-4, 224, CLERC); s.met(W-196, 262, 'romaine'); s.quelqu_un(W-60, 290, G_[3]); s.objet(piece('tas'), W-120, H-24); s.met(W-60, H-24, 'tonneau'); return s.finie()
def armurerie():
    """1 : le bas de la grosse tour ; au fond les armes et les protections, à gauche l'entraînement, à droite l'établi et la meule ; l'escalier monte à la salle de guet"""
    W, H = 420, 330; c = W//2; s = Piece(W, H, (c-20, c+20), (292,), [11, 76, 184, 246, W-76, W-11]); s.tapis_long(c-15, c+15, 126, H-11); s.pose(FOND+33, ME.escalier(W-42, FOND, 2)); s.lanternes((76, 184, 246, W-76))
    s.gens.append((FOND+35, lambda im: ratelier_mural(im, 130, FOND+1, FOND+35, False))); s.pose(0, ME.armoiries(130, FOND+2, 42, VERT, OR)); s.objet(epees(), 36, 104); pancarte(s, c+5, 'epee')
    for x in (226, 258, 290): mannequin(s, x, 110)
    s.objet(piece('cible1'), 42, 176); s.objet(piece('homme'), 104, 196); s.objet(piece('homme'), 62, 262); s.quelqu_un(146, 214, G_[2]); s.objet(epees(), 132, 300)
    s.pose(178, ME.renforce(ME.etabli(W-58, 178, -1, 3), 3)); s.quelqu_un(W-96, 196, G_[3], 'N'); s.met(W-120, 232, 'enclume'); s.met(W-66, 238, 'bac'); s.peint(lambda im, _: ME.liquide(im, W-80, W-51, 212, 229, ME.ONDE, 2)); s.met(W-36, 290, 'meule'); s.objet(piece('ferraille'), W-112, 300); return s.finie()
def guet():
    """2 : le haut de la grosse tour ; quatre grandes fenêtres, et de la place devant chacune pour regarder dehors ; la table de la carte ; à droite, le pont"""
    W, H = 420, 310; X = (62, 161, 259, 358); s = Piece(W, H, (36, 70), X, [11, 112, 210, 308, W-11], [(W-62, 262, 40)], [('D', 150, 194)], large=True); s.lanternes((112, 210, 308))
    s.tapis_long(136, 292, 158, 226); s.tablee(214, 196, 3, 46); q = ME.carte_ile(26, 50); q = q if isinstance(q, Image.Image) else img(q); s.gens.append((196.2, lambda im: colle_(im, q, round(214-q.width/2), 196-32))); s.quelqu_un(161, 104, G_[4], 'N'); s.quelqu_un(330, 190, G_[1])
    s.objet(epees(), 30, 186); s.met(64, 180, 'coffre'); s.brasier(W-62, 262); s.objet(piece('tas'), 150, H-24); s.pose(H-26, ME.banc(206, 258, H-26)); s.met(W-26, H-26, 'tonneau'); s.met(W-26, 236, 'tonneau'); s.descente(); return s.finie()
def pont_couvert():
    """3 : le couloir de bois et ses cinq fenêtres, celles du dehors ; à gauche la tour, à droite l'escalier qui descend dans la grande salle"""
    W, H = 500, 196; s = Piece(W, H, (W-60, W-26), [50+92*k for k in range(5)], [11]+[96+92*k for k in range(4)]+[W-11], cote=[('G', 110, 150)], stade=1); s.lanternes([96+92*k for k in range(4)]); s.tapis_long(MUR+20, W-72, 115, 145)
    for x in (142, 326): s.pose(98, ME.banc(x-24, x+24, 98))
    s.met(188, 98, 'tonneau'); s.objet(epees(), 280, 98); s.met(W-36, 98, 'coffre'); s.quelqu_un(234, 136, G_[1]); s.quelqu_un(372, 136, G_[5], 'E'); s.descente(); return s.finie()
def maison_poule():
    """7 : en haut, la pièce de celui qui garde la poule ; en bas, la cour de la poule qui entre dans la maison par la grande ouverture, avec son nid, sa paille et son eau ; l'escalier à droite vient de la grande salle"""
    W, H = 560, 440; x1 = W-104; yc = 214; s = Piece(W, H, (W-70, W-36), (74, 218, W-64), [11, 130, 262, 402, W-11], [(320, 108, 62)], ouverture=(186, 266))
    s.pose(108, ME.cheminee(320, 108, TA.BRIQUE)); s.peint(lambda im, _: ME.braises(im, 303, 336, 96, 102)); s.lanternes((130, 262, 402)); pancarte(s, 436, 'oeuf', 20)
    s.pose(132, ME.lit(36, 132, VERT, w=28)); s.met(66, 102, 'chevet'); s.met(100, 104, 'coffre'); s.met(164, 102, 'vaisselier'); s.met(206, 102, 'tonneau'); s.met(232, 102, 'tonneau'); s.tablee(196, 172, 3, 40); s.sur(ME.CHOPE, 184, 172, 22); s.met(372, 106, 'buches'); s.met(W-96, 102, 'tonneau'); s.met(W-62, 104, 'coffre'); s.pose(150, ME.banc(296, 344, 150))
    s.cour(MUR, x1, yc, [(226, 308, 100, 50), (226, 356, 62, 44), (226, 420, 44, 90), (226, 226, 40, 70)])
    cloture(s, 20, 2, yc+4); cloture(s, 326, 2, yc+4)
    s.met(226, 312, 'nid', VERT); s.gens.append((312.2, lambda im: PO.pose(im, PO.CHOIX(), 226, 312-32)))
    s.objet(piece('paille'), 400, 300); s.objet(piece('paille'), 58, 290); s.objet(piece('farine'), 400, 346); q = bassine(3); s.objet(q, 312, 344)
    for x, v in ((50, 410), (404, 412)): s.objet((piece('le buisson')[0], 31, 42), x, v)
    s.objet(piece('le banc'), 128, 372); s.quelqu_un(150, 420, G_[0]); s.quelqu_un(302, 420, G_[1]); s.descente(); return s.finie()
def bureau():
    """9 : le bureau de la paie ; devant, le comptoir du guichet, ouvert sur la cour ; derrière, les coffres, la balance, le feu ; à gauche, le passage de la grande salle"""
    W, H = 400, 300; c = W//2; s = Piece(W, H, (c-50, c+50), (66, W-86), [11, 128, 282, W-11], [(c, 108, 62)], [('G', 150, 194)]); s.lanternes((128, 282)); s.tapis_long(W-148, W-22, 158, 222); s.pose(108, ME.cheminee(c, 108, TA.BRIQUE)); s.peint(lambda im, _: ME.braises(im, c-17, c+16, 96, 102))
    for x in (34, 72, 110): s.met(x, 104, 'coffre')
    s.met(254, 106, 'buches'); s.met(W-34, 102, 'vaisselier'); s.met(W-86, 102, 'tonneau'); s.met(92, 232, 'romaine'); s.pose(190, ME.renforce(ME.table(W-118, W-46, 190), 3)); s.met(W-82, 206, 'tabouret'); s.sur(ME.CHOPE, W-64, 190, 22)
    s.met(36, H-26, 'coffre'); s.objet(piece('tas'), W-52, H-24); s.pose(H-4, ME.renforce(ME.comptoir(c-50, c+50, H-4), 3)); s.quelqu_un(c, H-28, CLERC); s.porte = (W, W); return s.finie()
PIECES = {'grande-salle': grande_salle, 'armurerie': armurerie, 'guet': guet, 'pont': pont_couvert, 'maison-de-la-poule': maison_poule, 'bureau-de-la-paie': bureau}
if __name__ == '__main__':
    for n in sys.argv[1:] or PIECES: im = PIECES[n](); im.convert('RGB').save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'batiments', f'dedans-tresor-plaines-{n}.png')); print(n, im.size)
