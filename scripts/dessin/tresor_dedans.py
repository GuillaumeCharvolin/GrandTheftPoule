"""L'intérieur du trésor des plaines, palier 3 (`tresor.tresor3`, son dehors validé). Ce que R a décidé le 2/1/2027 : les quatre tours à œuf sont de la déco ; le pont couvert rejoint la grande salle par un escalier ; dans la maison de la poule, un poste d'observation d'où l'on voit dehors (j'utilise la mécanique des points de vue).
Le chemin : la grande salle -> l'escalier du milieu -> la maison de la poule -> l'observatoire ; l'armurerie -> la salle de guet -> le pont -> la grande salle ; la grande salle -> le bureau de la paie -> la chambre de l'intendant.
python3 tresor_dedans.py [noms] -> art/batiments/dedans-tresor-plaines-<nom>.png"""
import sys; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dedans import *
G_ = ('hugo_ferrand', 'agnes_rudebrise', 'martin_courtepaille', 'mahaut_tournevent', 'gautier_roussel', 'helene_lafronde'); CLERC = 'ermengarde_comptebien'; FENTE = lambda: le_jour(RP.fente())
def pancarte(s, x, z, nom): q = CM.pancarte(nom); s.au_mur(q, x, z)
def etendards(s, X, z, h=58): [s.au_mur(img(FO.etendard('plaines', h)), x, z) for x in X]
def lampes(s, X, z): [s.au_mur(C3.lanterne(), x, z) for x in X]
def grande_salle():
    """4 et 5 : la porte en bas, l'escalier de la poule au fond, les deux chambres fortes de chaque côté ; à gauche on arrive du pont par son escalier, à droite la porte du bureau de la paie"""
    W, H, F, hm = 920, 424, 152, 132; c = W//2; z = 54; s = Piece(W, H, F, hm, porte=(c-26, c+26), cotes=[('G', F+2, F+26, z)])
    escalier(s, c, 62, 9, 58); etendards(s, (c-62, c+62), 42, 62); lampes(s, (c-86, c+86), 50)
    volee(s, EP, 62, 188, z); [s.au_mur(FENTE(), x, 74) for x in (88, 176)]; pancarte(s, 132, 62, 'epee')
    x = W-96; s.au_mur(RP.arche(46, 56, herse=None), x, 0); pancarte(s, x, 70, 'bourse'); [s.au_mur(FENTE(), x+u, 50) for u in (-48, 48)]; s.natte(x-22, F+3, x+22, F+15)
    for a, b in ((212, c-106), (c+106, W-212)):      # les chambres fortes
        m = (a+b)//2; yg = F+126; w = b-a; s.a[(s.X > a) & (s.X < b) & (s.Y >= F) & (s.Y < yg), :3] *= .9; grille_cote(s, a, F+2, yg, 58); grille_cote(s, b, F+2, yg, 58); s.pose(grille(w+5, 58, (w//2-15, w//2+15)), m, yg); pancarte(s, m, 62, 'coffre'); [s.au_mur(FENTE(), m+u, 62) for u in (-38, 38)]
        for u in (-42, 0, 42): s.pose(meuble('coffre', 0, 0), m+u, F+30)
        for u in (-42, 42): s.pose(meuble('coffre', 0, 0), m+u, F+64)
    s.tapis(c, F+30, H-EP-16, 40); s.paillasson()
    [s.pose(colonne(), x, F+226) for x in (c-84, c+84, c-292, c+292)]
    for i, (u, y) in enumerate(((-44, F+74), (44, F+74), (-44, H-34), (44, H-34))): s.quelqu_un(c+u, y, G_[i])
    return s.image()
def armurerie():
    """1 : le bas de la grosse tour ; les armes contre le mur, les protections, la meule ; l'escalier monte à la salle de guet"""
    s = Ronde(170, 124, porte=24); cx = s.cx
    s.au_mur(RP.arche(40, 50, 'monte', None), 25, 26); x = cx+s.R*math.sin(math.radians(25)); s.pose(RP.marches(46, 6), x, s.yw(x)+29)
    c = round(cx-38); yb = round(s.yw(c))+1; s.peint(yb+44, lambda im: ratelier_mural(im, c, yb+4, yb+44)); pancarte(s, -13, 64, 'epee'); [s.au_mur(FENTE(), t, 56) for t in (-60, -44, 46, 62)]; lampes(s, (-30, 5), 54)
    for k, (u, v) in enumerate(((-128, 20), (-120, 56), (-92, 86))): s.pose(img(mannequin_()), cx+u, s.cy+v)
    s.pose(meuble('meule', 0, 0), cx+96, s.cy+72); s.quelqu_un(cx-38, s.cy-28, G_[2], 'N'); s.quelqu_un(cx+38, s.cy+s.K*s.R-26, G_[3])
    return s.image()
def mannequin_():
    q = ME.mannequin(ME.ACIER_); xs, ys = [k[0] for k in q], [k[1] for k in q]; a = np.zeros((max(ys)-min(ys)+1, max(xs)-min(xs)+1, 4), np.uint8)
    for (x, y), c in q.items(): a[y-min(ys), x-min(xs)] = c
    return a
def guet():
    """2 : le haut de la grosse tour, son étage de bois ; des baies tout autour, la longue-vue, la carte de l'île ; à droite, le pont"""
    s = Ronde(165, 104, droite=24, bois=78); cx, cy = s.cx, s.cy
    for t, v in ((-54, (690, 205)), (-27, (1188, 332)), (0, (1000, 207)), (27, (1700, 390)), (54, (2040, 530))): s.au_mur(baie(42, 50, *v), t, 22)
    s.tremie(cx-76, cy+26, 44, 50); s.pose(longue_vue(), cx+10, cy-46); carte(s, cx+34, cy+44); s.quelqu_un(cx-14, cy-42, G_[4], 'N'); return s.image()
def carte(s, x, y):
    s.pose(meuble('table', -40, 40, 0), x, y); q = img(ME.carte_ile(26, 50)) if not isinstance(ME.carte_ile(26, 50), Image.Image) else ME.carte_ile(26, 50); s.L.append((y+.1, lambda im: colle_(im, q, round(x-q.width/2), round(y-33))))
def pont_couvert():
    """3 : le couloir de bois, ses cinq fenêtres, celles du dehors ; à gauche la tour, à droite l'escalier de la grande salle"""
    W, H, F, hm = 504, 196, 112, 90; s = Piece(W, H, F, hm, cotes=[('G', F+18, F+58, 0), ('D', F+18, F+58, 0)]); m = (s.Y < F) & (s.Y >= F-hm) & (s.X >= EP) & (s.X < W-EP); s.a[m, :3] = torchis(s.X-W//2, F-1-s.Y, hm)[m]
    plancher(s)
    for k in range(-4, 5): k % 2 == 0 and s.au_mur(le_jour(fenetre_bois(23, 29)), W//2+k*52, 28) or k % 2 and lampes(s, (W//2+k*52,), 36)
    tapis_long(s, F+38, EP+16, W-EP-16); s.paillasson(); s.quelqu_un(W//2+70, F+44, G_[5], 'E'); return s.image()
def plancher(s):
    """le plancher des salles de bois : les planches du catalogue (`salle.Salle`, le même sol)"""
    import salle as SL; q = np.array(SL.Salle(s.W, s.H, (0, 0), [], [], stade=1).fond[0]).astype(float); m = (s.Y >= s.fond) & ~s.haut & (s.Y < s.H-EP) & (s.X >= EP) & (s.X < s.W-EP); y = np.clip(s.Y-s.fond+SL.FOND+14, 0, s.H-14); s.a[m, :3] = q[y, s.X][m][:, :3]; teinte(s.a, m & (s.Y < s.fond+5), .68); s.a[s.fond, EP:s.W-EP, :3] = 0
def tapis_long(s, y, x0, x1, l=30):
    d = l/2-np.abs(s.Y-y+.5); m = (d > 0) & (s.X >= x0) & (s.X < x1); u = (s.X-x0) % 28; los = np.abs(np.abs(s.Y-y+.5)/7+np.abs(u-14)/10-1) < .11; k = np.where(s.Y > y+l*.22, 2, 3); k = np.where(los, 1, k); s.a[m, :3] = VERT_[k][m]
    for e, c in ((0, OR_[1]), (1, OR_[3]), (2, OR_[2]), (3, VERT_[0])): s.a[m & (np.floor(d) == e), :3] = c
def maison_poule():
    """7 : la maison de la poule ; son nid au milieu, dans la lumière de la fenêtre en œuf ; sa petite porte et la grande s'ouvrent sur la cour ; deux escaliers, l'un d'en bas, l'autre vers l'observatoire"""
    W, H, F, hm = 480, 380, 146, 126; c = W//2; s = Piece(W, H, F, hm, porte=(c-24, c+24)); escalier(s, c+150, 50, 8, 54); pancarte(s, c, 76, 'oeuf'); etendards(s, (c-52, c+52), 38, 62); lampes(s, (c-90, c+90), 50)
    [s.au_mur(le_jour(hublot()), x, 44) for x in (c-176, c-126)]
    Y, X = s.Y, s.X; v = (Y-(F+104))/64; o = ((X-c)/(50*(1+.17*v)))**2+v**2; sol = (Y >= F+8); s.a[(o < 1) & sol, :3] = np.clip(s.a[(o < 1) & sol, :3]*(1.24, 1.2, 1.02), 0, 255); 
    for xx in (c-16, c+15): s.a[(o < 1) & ((X == xx) | (X == xx+1)), :3] *= .84
    s.a[(o < 1) & ((Y == F+92) | (Y == F+93)), :3] *= .84
    s.pose(nid_(), c, F+118); s.peint(F+119, lambda im: PO.pose(im, PO.CHOIX(), c, F+96))
    s.tremie(c-150, F+34, 50, 54); q, u, w = bassine(3); s.pose((q, u, w), c+78, F+124)
    x0 = c-110; z = (Y >= H-EP) & (X >= x0-10) & (X < x0+10); t = s.haut.copy(); t[z] = False; s.a[z, :3] = (sol_(X, Y-F)*.8)[z]; bord_noir(s.a, t); s.natte(x0-12, H-EP-12, x0+12, H-EP-2)
    s.pose(meuble('banc', -24, 24, 0), c+164, F+176); s.paillasson(); s.quelqu_un(c-62, F+190, G_[0]); s.quelqu_un(c+62, F+190, G_[1]); return s.image()
def nid_():
    """le nid : une marche ronde de la muraille, le rond d'osier du catalogue, trois œufs d'or au chaud"""
    from meubles import BLE
    L = [tour(0, 0, 0, 8, ((0, 46), (8, 46)), C_, 'briques', h=8, r=46, g=groupe(), dt=1, k_=.62), tour(0, 0, 8, 17, ((8, 36), (17, 36)), C_, 'briques', h=9, r=36, g=groupe(), dt=1, k_=.62), RP.lisere(0, 0, 13, 36.6), tour(0, 0, 17, 27, ((17, 22), (21, 26), (27, 25)), BLE, 'osier', g=groupe(), k_=.62)]
    im, ox, oy = RP.rends(L, 130, 110, bas=44); a = np.array(im).astype(int); Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; yc = oy-27; r = np.hypot((X-ox+.5)/25, (Y-yc+.5)/15.5); N5 = np.array([q[:3] for q in gam('4a2c10 7c5020 b07c34 d8a850 f0cc80')])      # la paille de la fenêtre en œuf (`fenetre_oeuf`)
    m = r < 1; a[m, :3] = N5[3][:3]; a[m & (X < ox-2) & (r > .86), :3] = N5[4]; m = r < .8; a[m, :3] = N5[np.where((X*3+Y*5) % 11 < 3, 1, np.where((X*5-Y*3) % 13 < 3, 3, 2))][m]; a[m & (np.hypot((X-ox+.5)/25, (Y-yc-1.5)/15.5) > .8), :3] = N5[0]
    return img(a), ox, oy
def observatoire():
    """7, au-dessus : sous le toit, derrière la grande fenêtre en œuf ; on y voit toute la place forte"""
    W, H, F, hm = 440, 330, 158, 140; c = W//2; s = Piece(W, H, F, hm, cordon=False); s.au_mur(oeuf_ouvert(92, 112, 2200, 158, 11), c, 12); [s.au_mur(oeuf_ouvert(46, 58, *v, 8), c+u, 26) for u, v in ((-104, (1990, 520)), (104, (1700, 390)))]
    lampes(s, (c-66, c+66), 62); x, y = c, F+34; r = np.hypot((s.X-x+.5)/62, (s.Y-y)/27); sol = s.Y >= F
    s.a[(r < 1) & sol, :3] = C__*.97; s.a[(r < 1) & (r > .965), :3] = D_; s.a[(r < 1) & (r < .965) & (r > .93) & (s.X > x), :3] = L_
    for k, v in ((.86, OR_[1]), (.83, OR_[3]), (.79, VERT_[0]), (.765, VERT_[2]), (.62, VERT_[1]), (.585, VERT_[3]), (.2, VERT_[2])): s.a[r < k, :3] = v
    s.a[(r < .765) & (r >= .62) & (s.X < x-14), :3] = VERT_[1]*1.08
    s.pose(longue_vue(), c+16, F+34); s.quelqu_un(c-10, F+40, G_[2], 'N'); s.tremie(c+140, F+54, 50, 54); carte(s, c-124, F+104); s.pose(meuble('banc', -24, 24, 0), c-124, F+128); return s.image()
def cheminee_():
    """la cheminée du catalogue, dans la brique et la pierre claire de la maison"""
    k = lambda q: {str(ME.PIERRE): C_, str(ME.BRIQUE if hasattr(ME, 'BRIQUE') else 0): S_}.get(str(q['m']), q['m']); return RP.rends([dict(q, m=k(q)) for q in ME.cheminee(0, 0)], 200, 160, bas=40)
def bureau():
    """9 : le bureau de la paie ; devant, le comptoir du guichet, ouvert sur la cour ; la cheminée, le coffre de la paie ; à gauche la grande salle, à droite l'escalier de la petite tour"""
    W, H, F, hm = 420, 300, 140, 120; c = W//2; s = Piece(W, H, F, hm, porte=(c-46, c+46), cotes=[('G', F+44, F+88, 0)]); escalier(s, W-66, 46, 8, 52); s.pose(cheminee_(), c-20, F+22); s.peint(F+22.1, lambda im: ME.braises(im, c-37, c-4, F+10, F+16)); pancarte(s, 84, 66, 'bourse'); [s.au_mur(FENTE(), x, 56) for x in (46, c+56)]
    for x in (62, 106): s.pose(meuble('coffre', 0, 0), x, F+28)
    s.pose(meuble('comptoir', -45, 45, 0), c, H-2); s.quelqu_un(c, H-28, CLERC); s.natte(EP+2, F+41, EP+15, F+91); return s.image()
def chambre():
    """10 : la chambre de l'intendant, en haut de la petite tour"""
    s = Ronde(100, 92, bois=80); cx, cy = s.cx, s.cy; [s.au_mur(le_jour(fenetre_bois(19, 25)), t, 30) for t in (-46, 0, 46)]
    s.pose(FA.rends(ME.lit(0, 0, VERT), 120, 120, bas=30), cx-44, cy+10); s.pose(meuble('chevet', 0, 0), cx-16, cy-36); s.pose(meuble('coffre', 0, 0), cx+18, cy-42); s.tremie(cx+40, cy-4, 40, 44); return s.image()
PIECES = {'grande-salle': grande_salle, 'armurerie': armurerie, 'guet': guet, 'pont': pont_couvert, 'maison-de-la-poule': maison_poule, 'observatoire': observatoire, 'bureau-de-la-paie': bureau, 'chambre-de-l-intendant': chambre}
if __name__ == '__main__':
    for n in sys.argv[1:] or PIECES: im = PIECES[n](); im.convert('RGB').save(os.path.join(os.path.dirname(CARTE), '..', 'batiments', f'dedans-tresor-plaines-{n}.png')); print(n, im.size)
