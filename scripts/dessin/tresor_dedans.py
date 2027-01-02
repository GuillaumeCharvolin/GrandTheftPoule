"""L'intérieur du trésor des plaines, palier 3 (`tresor.tresor3`, son dehors validé). Ce que R a décidé le 2/1/2027 : les quatre tours à œuf sont de la déco ; le pont couvert rejoint la grande salle par un escalier ; une seule chambre forte ; le bureau de la paie s'ouvre à droite de la grande salle, sans porte ; la maison de la poule est le prolongement de sa cour ; ni observatoire, ni chambre d'intendant.
Le chemin : la grande salle -> l'escalier -> la maison de la poule ; l'armurerie -> la salle de guet -> le pont -> la grande salle ; la grande salle -> le bureau de la paie.
python3 tresor_dedans.py [noms] -> art/batiments/dedans-tresor-plaines-<nom>.png"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dedans import *
import terrain as TE, denrees as DE, cour_du_roi as CR, maisons_du_roi as MR, copies as CO, marche as MC
G_ = ('hugo_ferrand', 'agnes_rudebrise', 'martin_courtepaille', 'mahaut_tournevent', 'gautier_roussel', 'helene_lafronde'); CLERC = 'ermengarde_comptebien'; FENTE = lambda: le_jour(RP.fente())
def pancarte(s, x, z, nom): s.au_mur(CM.pancarte(nom), x, z)
def etendards(s, X, z, h=58): [s.au_mur(img(FO.etendard('plaines', h)), x, z) for x in X]
def lampes(s, X, z): [s.au_mur(C3.lanterne(), x, z) for x in X]
@functools.lru_cache(None)
def piece(nom):
    """une pièce validée d'ailleurs, et son pied"""
    import reserve as RE
    if nom in TE.PIECES: return TE.PIECES[nom]()
    if nom in CR.PIECES: return CR.PIECES[nom]()
    if nom == 'feu': return CO.feu()
    q = MC.tas(0) if nom == 'tas' else DE.piece(nom) if nom in DE.SORTES else RE.prends(nom); q = q if isinstance(q, tuple) else (q, q.width//2, q.height); return q
def tonneau_epees(s, x, y):
    """le tonneau d'épées du râtelier du roi"""
    i, ox, oy = FA.rends(ME.tonneau(0, 0, 'vide', r=11, h=21), 60, 80, bas=14); i = i.copy(); d = i.load(); T = dict(k=N[:3], C=FER[1][:3], D=FER[2][:3], E=FER[3][:3], G=FER[4][:3], o=OR[1][:3], O=OR[2][:3], P=OR[4][:3], w=ACAJOU[2][:3])
    for u, v in ((-6, 2), (6, 2), (0, 5)): MR.lettres_(d, ox+u, oy-46+v, [l for l in MR.LAME[::-1]][:15], T, 1)
    s.pose((i, ox, oy), x, y)
def grande_salle():
    """4 et 5 : la porte en bas, le tapis droit vers la seule chambre forte, gardée ; à gauche, l'escalier qui vient du pont et la table des gardes ; à droite, l'escalier de la poule, puis le passage vers la paie"""
    W, H, F, hm = 680, 436, 152, 132; c = W//2; z = 54; s = Piece(W, H, F, hm, porte=(c-26, c+26), cotes=[('G', F+2, F+26, z), ('D', F+130, F+174, 0)])
    a, b, yg = c-136, c+136, F+96; m = (s.X > a) & (s.X < b) & (s.Y >= F) & (s.Y < yg); teinte(s.a, m, .86)
    for u in (-90, 0, 90): s.au_mur(RP.arche(66, 66, 'coffres', None), c+u, 0)
    for u in (-112, -45, 45, 112): s.pose(meuble('coffre', 0, 0), c+u, F+34)
    grille(s, a, b, yg, F+2); pancarte(s, c, 90, 'coffre')
    escalier(s, W-84, 56, 9, 58); volee(s, EP, 56, 176, z); pancarte(s, 126, 62, 'epee'); pancarte(s, W-150, 62, 'oeuf'); s.au_mur(FENTE(), 84, 74); etendards(s, (a-16, b+16), 42, 62); lampes(s, (W-30,), 50)
    s.tapis(c, yg+4, H-EP-16, 40); s.paillasson()
    for x in (c-62, c+62): s.pose(piece('feu'), x, yg+36)
    for i, x in enumerate((c-34, c+34)): s.quelqu_un(x, yg+38, G_[i])
    [s.pose(colonne(), x, y) for x in (c-196, c-84, c+84, c+196) for y in (F+232,)]
    # à gauche : le coin des gardes, sous l'escalier du pont
    s.pose(meuble('foudre', 0, 0), 34, F+62); s.pose(meuble('foudre', 0, 0), 72, F+62); tonneau_epees(s, 110, F+60); table(s, 76, F+150, 84, [(sur_('CHOPE'), -26, 0), (sur_('CHOPE_VIDE'), 14, 4)]); s.pose(piece('tas'), 60, H-34); mannequin(s, 112, H-34)
    # à droite : la table où l'on pèse, près du passage vers la paie
    s.pose(meuble('romaine', 0, 0), W-174, F+112); s.pose(meuble('comptoir', -37, 37, 0), W-100, F+110); s.quelqu_un(W-100, F+88, CLERC); s.pose(piece('tas'), W-80, H-34); s.quelqu_un(W-70, F+152, G_[3], 'E'); s.quelqu_un(188, F+150, G_[2])
    return s.image()
def mannequin(s, x, y):
    x, y = round(x), round(y); q = img(mannequin_()); s.peint(y, lambda im: (im.alpha_composite(AR.ombre(), (x-9, y-3)), colle_(im, q, round(x-q.width/2), y-q.height)))
def mannequin_():
    q = ME.mannequin(ME.ACIER_); xs, ys = [k[0] for k in q], [k[1] for k in q]; a = np.zeros((max(ys)-min(ys)+1, max(xs)-min(xs)+1, 4), np.uint8)
    for (x, y), c in q.items(): a[y-min(ys), x-min(xs)] = c
    return a
def armurerie():
    """1 : le bas de la grosse tour ; au fond les armes, à gauche l'entraînement, à droite l'établi du fer et la meule ; l'escalier monte à la salle de guet"""
    s = Ronde(168, 124, porte=24); cx, cy = s.cx, s.cy
    x = cx+s.R*math.sin(math.radians(34)); s.sur(RP.arche(40, 50, 'monte', None), x, round(s.yw(x))-26); s.pose(RP.marches(46, 6), x, s.yw(x)+29)
    c = round(cx-10); yb = round(s.yw(c))+1; s.peint(yb+35, lambda im: ratelier_mural(im, c, yb+4, yb+44)); [tonneau_epees(s, c+q*36, yb+35.1) for q in (-1, 1)]; s.au_mur(img(MR.armes()), -3, 62)
    for t in (-52, -36, 56): s.au_mur(img(MR.armes_(13)), t, 52)
    lampes(s, (-20, 15), 56)
    for k, (u, v) in enumerate(((-122, -62), (-98, -76), (-74, -88))): mannequin(s, cx+u, cy+v+22)
    for p, u, v in (('cible1', -126, 22), ('homme', -76, 50), ('homme', -100, 92)): s.pose(piece(p), cx+u, cy+v)
    s.pose(FA.rends(ME.etabli(26, 0, -1, 3), 200, 160, bas=40), cx+104, cy-8); s.pose(meuble('enclume', 0, 0), cx+72, cy+34); s.pose(meuble('bac', 0, 0), cx+120, cy+34); s.pose(meuble('meule', 0, 0), cx+96, cy+76)
    s.tapis(cx, round(s.yw(cx))+60, round(cy+s.K*s.R)-16, 34); tonneau_epees(s, cx-58, cy+108); s.pose(piece('ferraille'), cx+62, cy+104)
    s.quelqu_un(cx-42, cy+54, G_[2], 'S'); s.quelqu_un(cx+98, cy+10, G_[3]); return s.image()
def guet():
    """2 : le haut de la grosse tour, son étage de bois ; trois grandes baies sur la place forte, la table de la carte, le feu, les armes prêtes ; à droite, le pont"""
    s = Ronde(150, 104, droite=24, bois=84); cx, cy = s.cx, s.cy
    for t, v in ((-32, (560, 222)), (0, (1000, 220)), (32, (1760, 222))): baie_au_mur(s, t, 20, 50, 52, *v)
    lampes(s, (-50, -16, 16, 50), 40)
    im0 = img(np.clip(s.a, 0, 255)).copy(); sol = s.a[..., 3] > 0; ME.tapis_rond(im0, sol, round(cx)+8, round(cy)+10, (VERT, OR, FONCE), 66); s.a = np.array(im0).astype(float)
    carte(s, cx+8, cy+18, True); s.tremie(cx-88, cy+6, 40, 46); s.pose(piece('feu'), cx+62, cy-50); tonneau_epees(s, cx-112, cy-30); s.pose(meuble('foudre', 0, 0), cx+112, cy-38); s.pose(meuble('coffre', 0, 0), cx+66, cy+88); s.pose(piece('tas'), cx-20, cy+100)
    s.quelqu_un(cx-4, cy-74, G_[4], 'N'); s.quelqu_un(cx+78, cy+38, G_[1], 'E'); return s.image()
def carte(s, x, y, bancs=False):
    q = ME.carte_ile(26, 50); q = q if isinstance(q, Image.Image) else img(q); table(s, x, y, 80, [(lambda im, a, b: colle_(im, q, round(a-q.width/2), round(b-11)), 0, 0)], bancs)
def pont_couvert():
    """3 : le couloir de bois, ses cinq fenêtres, celles du dehors ; à gauche la tour, à droite l'escalier de la grande salle"""
    W, H, F, hm = 444, 190, 112, 90; s = Piece(W, H, F, hm, cotes=[('G', F+14, F+54, 0), ('D', F+14, F+54, 0)]); m = (s.Y < F) & (s.Y >= F-hm) & (s.X >= EP) & (s.X < W-EP); s.a[m, :3] = torchis(s.X-W//2, F-1-s.Y, hm, 96)[m]
    plancher(s); c = W//2
    for k in range(-4, 5): k % 2 == 0 and s.au_mur(le_jour(fenetre_bois(23, 29)), c+k*48, 30) or k % 2 and lampes(s, (c+k*48,), 36)
    tapis_long(s, F+34, EP+16, W-EP-16); s.paillasson()
    for x in (c-96, c+96): s.pose(meuble('banc', -26, 26, 0), x, F+14)
    s.pose(meuble('tonneau', 0, 0), c-44, F+14); tonneau_epees(s, c+44, F+14); s.quelqu_un(c+146, F+40, G_[5], 'E'); s.quelqu_un(c-4, F+42, G_[1]); return s.image()
def plancher(s):
    """le plancher des salles de bois : les planches du catalogue (`salle.Salle`, le même sol)"""
    import salle as SL; q = np.array(SL.Salle(s.W, s.H, (0, 0), [], [], stade=1).fond[0]).astype(float); m = (s.Y >= s.fond) & ~s.haut & (s.Y < s.H-EP) & (s.X >= EP) & (s.X < s.W-EP); y = np.clip(s.Y-s.fond+SL.FOND+14, 0, s.H-14); s.a[m, :3] = q[y, s.X][m][:, :3]; teinte(s.a, m & (s.Y < s.fond+5), .68); s.a[s.fond, EP:s.W-EP, :3] = 0
def tapis_long(s, y, x0, x1, l=30):
    d = l/2-np.abs(s.Y-y+.5); m = (d > 0) & (s.X >= x0) & (s.X < x1); u = (s.X-x0) % 28; los = np.abs(np.abs(s.Y-y+.5)/7+np.abs(u-14)/10-1) < .11; k = np.where(s.Y > y+l*.22, 2, 3); k = np.where(los, 1, k); s.a[m, :3] = VERT_[k][m]
    for e, c in ((0, OR_[1]), (1, OR_[3]), (2, OR_[2]), (3, VERT_[0])): s.a[m & (np.floor(d) == e), :3] = c
def maison_poule():
    """7 : la maison de la poule, le prolongement de sa cour : la même herbe et la même terre battue entrent par la grande porte ; son nid sous la fenêtre en œuf, les pondoirs et leurs rampes, le perchoir, la mangeoire, la paille"""
    W, H, F, hm = 560, 420, 150, 130; c = W//2; s = Piece(W, H, F, hm, porte=(c-46, c+46)); m = (s.Y < F) & (s.Y >= F-hm) & (s.X >= EP) & (s.X < W-EP); s.a[m, :3] = torchis(s.X-c+35, F-1-s.Y, hm, 70)[m]
    t = s.haut.copy(); xt = c-150; t[H-EP:, xt-11:xt+11] = False; z = (s.Y >= F) & ~t; s.a[z, :3] = sol_(s.X, s.Y-F)[z]; jardin_(s, z, [(c, F+104, 122, 62), (c-34, c+34, F+120, H, None), (xt-9, xt+9, F+190, H, None), (xt+10, F+196, 46, 22)]); bord_noir(s.a, t); s.haut = t
    s.au_mur(cerne(np.pad(np.array(fenetre_oeuf(68, 86, cadre=10, poule=True)).astype(int), ((2, 2), (2, 2), (0, 0)))).astype(np.uint8), c, 16); lampes(s, (c-70, c+70), 54)
    for u in (-210, -140, 140, 210): s.pose(forme('nichoir', lambda: MR.nichoir(0, 0, 34)+MR.rampe(0, 0, 34, 46), H=200, bas=70), c+u, F+20)
    nid_(s, c, F+112); perchoir(s, c-176, F+142)
    s.pose(meuble('petrin', 0, 0, 56), c+176, F+120); s.peint(F+120.1, lambda im: grain(im, c+176, F+120)); q, u, w = bassine(3); s.pose((q, u, w), c+112, F+150)
    s.pose(piece('paille'), c-92, F+62); s.pose(piece('paille'), c+238, F+176); s.pose(piece('farine'), c+226, F+112)
    for x, y in ((c-232, H-60), (c-92, H-28), (c+96, H-26)): s.pose(piece('le buisson'), x, y)
    s.tremie(c+196, F+186, 46, 50); s.pose(piece('le banc'), c-200, H-26)
    s.quelqu_un(c-62, H-66, G_[0]); s.quelqu_un(c+62, H-66, G_[1]); return s.image()
def nid_(s, x, y):
    """son nid : la couronne de branches, la paille de la fenêtre en œuf dedans, la poule au milieu"""
    def f(im):
        rx, ry, cy = 38, 19, y-20; MR.nid(im, x, cy, rx, ry, 16, False); a = np.array(im).astype(int); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; N5 = np.array([q[:3] for q in gam('4a2c10 7c5020 b07c34 d8a850 f0cc80')]); r = np.hypot((X-x+.5)/(rx*.86), (Y-cy-2)/(ry*.86)); m = r < 1
        a[m, :3] = N5[np.where((X*3+Y*5) % 11 < 3, 1, np.where((X*5-Y*3) % 13 < 3, 3, 2))][m]; a[m & (r > .84) & (Y < cy), :3] = N5[0]; im.paste(img(a)); PO.pose(im, PO.CHOIX(), x, cy+6); MR.nid(im, x, cy, rx, ry, 16, True)
    o = np.hypot((s.X-x+8)/46, (s.Y-y+6)/20) < 1; s.a[o, :3] *= .66; s.peint(y, f)
def grain(im, x, y):
    """la mangeoire pleine : le creux du pétrin rempli du blé du nid ; la paroi du fond reste visible au-dessus du grain"""
    a = np.array(im).astype(int); z = a[y-36:y, x-30:x+30]; J, I = np.mgrid[:z.shape[0], :z.shape[1]]; n = z[..., :3].sum(-1); m = (n > 60) & (n < 190) & (J < 24) & (np.abs(I-30) < 26); v0 = np.nonzero(m)[0].min(); m &= (J >= v0+4) & (J < v0+18); B = np.array([q[:3] for q in ME.BLE]); k = np.where((I*3+J*5) % 11 < 3, 1, np.where((I*5-J*3) % 13 < 3, 3, 2)); k = np.where(J < v0+5, 1, k); z[m, :3] = B[k][m]; im.paste(img(a))
def perchoir(s, x, y):
    """ses perchoirs : deux rondins de la clôture entre leurs poteaux, le bas devant, le haut derrière"""
    for u, v, l, h in ((0, 0, 84, 34), (22, 30, 60, 18)):
        r = img(CO.rondin(l)); xx, yy = x+u, y+v; m = (np.abs(s.X-xx+2) < l/2-6) & (np.abs(s.Y-yy+1) < 3); s.a[m, :3] *= .66
        s.peint(yy, lambda im, r=r, l=l, h=h, xx=xx, yy=yy: colle_(im, r, round(xx-l/2), round(yy-h-8))); [s.pose(CO.poteau(h+6, 9), xx+q*l/2, yy+.1) for q in (-1, 1)]
def cheminee_():
    """la cheminée du catalogue, dans la brique et la pierre claire de la maison"""
    k = lambda q: {str(ME.PIERRE): C_, str(ME.BRIQUE if hasattr(ME, 'BRIQUE') else 0): S_}.get(str(q['m']), q['m']); return RP.rends([dict(q, m=k(q)) for q in ME.cheminee(0, 0)], 200, 160, bas=40)
def casier():
    """le mur de tiroirs et ses deux coffres de fer, ceux du guichet (`marche.comptoir`), dans un cadre de chêne"""
    q = MC.comptoir(3, 'plaines', part='fond'); q = np.array(q[0] if isinstance(q, tuple) else q).astype(int); ys, xs = np.nonzero(q[..., 3]); q = q[ys.min():ys.max()+1, xs.min():xs.max()+1]; rang = q[22:31, 4:124]; q = np.concatenate([np.roll(rang, -27, 1), np.roll(rang, -49, 1), q[22:59, 4:124]]); q[:2, :, :3] = q[:2, :, :3]*.6; h, w = q.shape[:2]; a = np.zeros((h+9, w+8, 4), int); a[..., 3] = 255; B = rgb(CHENE); a[6:6+h, 4:4+w] = q
    for x0, x1, y0, y1 in ((1, w+7, 1, 5), (1, 3, 7, h+8), (w+5, w+7, 7, h+8), (4, w+4, h+6, h+8)): a[y0:y1, x0:x1, :3] = B[2][:3]; a[y0, x0:x1, :3] = B[4][:3]; a[y0:y1, x1-1, :3] = B[3][:3]
    return a.astype(np.uint8)
def livre(im, x, y):
    a = np.array(im).astype(int); MC.lettres(a, round(x), round(y)+4, MC.LIVRE, MC.OUTILS()[1]); im.paste(img(a))
def bureau():
    """9 : le bureau de la paie ; devant, le comptoir du guichet, ouvert sur la cour ; derrière, les tiroirs et le coffre de fer, la balance, la cheminée ; à gauche, le passage de la grande salle"""
    W, H, F, hm = 420, 292, 140, 120; c = W//2; s = Piece(W, H, F, hm, porte=(c-46, c+46), cotes=[('G', F+52, F+96, 0)]); q = casier(); s.au_mur(q, EP+12+q.shape[1]//2, 0)
    s.pose(cheminee_(), W-84, F+22); s.peint(F+22.1, lambda im: ME.braises(im, W-101, W-68, F+10, F+16)); pancarte(s, c+32, 72, 'bourse')
    [s.pose(meuble('coffre', 0, 0), c+u, F+26) for u in (26, 62)]
    tapis_long(s, F+74, EP+18, W-142); im0 = img(np.clip(s.a, 0, 255)).copy(); ME.tapis_rond(im0, (s.Y > F+2) & ~s.haut, W-84, F+72, (VERT, OR, FONCE), 52); s.a = np.array(im0).astype(float); table(s, W-84, F+76, 56, [(livre, -8, 0)], False); s.pose(meuble('tabouret', 0, 0), W-84, F+92); s.pose(meuble('romaine', 0, 0), c-32, F+50)
    s.pose(meuble('buches', 0, 0), W-32, F+36); s.pose(piece('tas'), 104, H-18); s.pose(meuble('coffre', 0, 0), W-38, H-22)
    s.pose(meuble('comptoir', -45, 45, 0), c, H-2); s.quelqu_un(c, H-28, CLERC); s.natte(EP+2, F+49, EP+15, F+99); return s.image()
PIECES = {'grande-salle': grande_salle, 'armurerie': armurerie, 'guet': guet, 'pont': pont_couvert, 'maison-de-la-poule': maison_poule, 'bureau-de-la-paie': bureau}
if __name__ == '__main__':
    for n in sys.argv[1:] or PIECES: im = PIECES[n](); im.convert('RGB').save(os.path.join(os.path.dirname(CARTE), '..', 'batiments', f'dedans-tresor-plaines-{n}.png')); print(n, im.size)
