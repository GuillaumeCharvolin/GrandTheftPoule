"""L'atelier de l'outilleur, modèle des autres : on y entre par la façade, c'est un autre endroit. La pièce et ses meubles sont en volume (`volumes.py`, `meubles.py`) ; six établis au milieu ; au fond le feu, avec ce qui sert au feu autour ; près de la porte, les matières livrées d'un côté, de l'autre le comptoir et le coffre derrière. Rien n'est là pour remplir. Le décor ne bouge pas (les animations de repos viendront avec « rendre le monde vivant »). Aucun stock montré, pas d'animation pour la vente.
Il fabrique toujours le même objet, l'outil à tout faire (`outils.py`, 'outil' : hache, pic et pointe), en bois, en pierre ou en fer ; c'est dans la main qu'il prend la forme du métier (l'épée du garde).
Le geste : le manche dans l'étau, la tête posée dessus ; des petits coups de marteau qui l'enfoncent à peine, un grand élan, boum : elle descend d'un coup, la pointe du manche en sort, l'outil saute dans sa main, il le montre et le range (comme la cueillette). On voit toujours le manche entre l'étau et la tête.
Rien n'est dessiné pour les gens : des images du corps qui existent, et le marteau de `outils.py`.
`python3 scripts/dessin/atelier.py` → art/batiments/outilleur.gif, -2, -3 (les trois stades) ; `… atelier.py cycle` → outilleur.png et outil.png (l'icône de l'inventaire)"""
import sys; sys.dont_write_bytecode = True
import functools, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
from salle import *
import salle
H_ = 340; PORTE = (196, 236); FEU = (216, 104); VENDEUR = ('outilleur', 'plaines', 'anselme_copeau')
QUI = (('clemence_hautepierre', 2, 0), ('perrin_sansterre', 3, 78), ('ivon_tenaille', 3, 104), ('barnabe_plumet', 1, 130), ('hodierne_vadrouille', 2, 26), ('lison_copeau', 1, 52), ('mathilde_boncru', 1, 91), ('raoul_gerbier', 3, 13), ('jeannot_verseau', 2, 117), ('berthe_gerbier', 3, 65))      # qui, la matière de son établi, son décalage
@functools.lru_cache(None)
def plan(stade):
    """la pièce au stade 1, 2 ou 3 : chaque stade ajoute une travée, donc deux établis ; au 3, un deuxième feu"""
    n = 2+stade; W = 432+139*(stade-1); X = [61+139*k for k in range(n-1)]+[W-61-10*(stade > 1)]; ordre = (0, 1, 6, 7, 2, 3, 4, 8, 9, 5) if n == 5 else (0, 1, 6, 2, 3, 4, 7, 5) if n == 4 else range(6)
    P = [((x, y), 1 if i < n-1 else -1) for y in (172, 234) for i, x in enumerate(X)]; return dict(W=W, postes=[(xy, s, ('outilleur', 'plaines', QUI[k][0]), *QUI[k][1:]) for (xy, s), k in zip(P, ordre)], feux=[FEU]+[(FEU[0]+278, FEU[1])]*(stade == 3),
        fenetres=((68, 364), (68, 364, 503), (68, 364, 642))[stade-1], poteaux=((11, 126, 306, 421), (11, 126, 306, 433, 560), (11, 126, 306, 404, 584, 699))[stade-1], comptoir=(W-132, W-8, 300), coffre=(W-30, 269))
OUTILLEURS = plan(1)['postes']
COPEAUX = {1: gam('a87840 d8a868 f0cc90'), 2: gam('6c6664 8e867e b2a898'), 3: gam('40526e 8098b4 c4d4e4')}
# ─── la pièce ───
@functools.lru_cache(None)
def piece(stade=1):
    D = plan(stade); W = D['W']; S = Salle(W, H_, PORTE, D['fenetres'], D['poteaux'], [(*f, 62) for f in D['feux']], stade=stade); R = lambda L: M.renforce(L, stade)
    # le feu : le soufflet entre dans la forge à gauche ; à droite, à un pas de qui se tient devant les braises, l'enclume, et le bac de trempe contre le mur ; ses outils au-dessus
    for x, y in D['feux']: S.pose(y, M.forge(x, y)); S.pose(y-2, M.ombre_soufflet(x-33, y-2)); S.pose(y-6, M.bac(x+54, y-6)); S.pose(y+24, M.enclume(x+68, y+25)); S.pose(0, M.panneau(x+37, x+74, FOND, 23, 43))
    [S.pose(0, M.lanterne(a, FOND+3+2*(stade == 3), 30+(stade == 3))) for a in D['poteaux'][1:-1]]; y = FEU[1]; S.pose(y, M.meule(W-36, y-2))      # la meule, sous la fenêtre : on affûte à la lumière
    for (x, y), s, _, p, _ in D['postes']: S.pose(y-2, R(M.etabli(x, y-1, s, p))); dos, devant = M.etau(x, y-1, s); S.pose(y-1, dos); S.pose(y+1, devant)
    # près de la porte : à gauche ce qu'on livre, à droite le comptoir, et le coffre derrière, contre le mur
    S.pose(314, M.buches(34, 314, 4)); S.pose(314, M.caisse(82, 314, 'pierre', 28)); S.pose(314, M.caisse(116, 314, 'fer', 28)); a, b, c = D['comptoir']; S.pose(c, R(M.comptoir(a, b, c))); S.pose(D['coffre'][1], M.coffre(*D['coffre'])); S.tapis()
    def poussiere(im, sol):      # les copeaux et la poussière, sous chaque étau
        r = random.Random(8)
        for (x, y), s, _, p, _ in D['postes']: [miettes(im, sol, round(x+s*3+r.gauss(0, 15)), y+r.randint(0, 13), k, COPEAUX[p], 4 if p == 1 else 2) for k in range((26, 14, 10)[p-1])]
    S.peint(poussiere)
    for x, y in D['feux']: S.peint(lambda im, _, x=x, y=y: M.liquide(im, x+40, x+69, y-32, y-15, M.ONDE, 2)); S.peint(lambda im, _, x=x, y=y: M.soufflet(im, x-33, y-2), y-2); S.peint(lambda im, _, x=x, y=y: M.braises(im, x-20, x+19, y-32, y-19))
    return S
def image(t, stade=1):
    D = plan(stade); return piece(stade).image([(y, lambda im, a=((x, y), s, qui, p, dec), g=g: etape(im, *a[0], a[1], a[2], a[3], (t+a[4]) % L_, g)) for g, ((x, y), s, qui, p, dec) in enumerate(D['postes'])]+[(279, lambda im: debout(im, D['W']-80, 279, VENDEUR))])
# ─── l'outil dans l'étau ───
PIED, HAUTEUR = 14, 23      # de la main au sol, le bas du manche est pris dans l'étau, plus haut que le sol ; le dessus de la tête, une fois enfoncée (la pointe en sort : elle est au bout du manche)
def dans_l_etau(im, x, y, s, palier, e, tremble=0):
    """e : de combien la tête dépasse encore ; None : le manche seul"""
    m = y-1-PIED; x += tremble
    if e == 0: outil(im, x, m, 'outil', palier, s)
    else: outil(im, x, m, 'outil manche', palier, s); e is not None and outil(im, x, m-e, 'outil tête', palier, s)
# ─── le geste ───
PAS = 25; e0 = 6      # de l'outilleur à l'étau ; ce que la tête dépasse au début
# (la vue du corps, son pas, son avancée ; le marteau : x, hauteur au-dessus de là où il tape (None : il pend), angle ; l'autre main : x, hauteur)
POSES = {'repos': ('E', None, 0, (8, None, 22.5), (-1, 11)), 'pose': ('E', 4, 2, (6, None, 22.5), (18, 16)), 'prêt': ('E', None, 0, (12, 3, 22.5), (13, 9)), 'lève': ('E', None, 0, (11, 5, 0), (13, 9)), 'tape': ('E', None, 1, (12, 1, 67.5), (12, 9)), 'rebond': ('E', None, 0, (12, 2, 45), (13, 9)),
         'élan': ('E', 0, -2, (8, 6, -22.5), (15, 9)), 'haut': ('SE', 0, -4, (6, 9, -45), (17, 9)), 'descend': ('E', None, 0, (11, 6, 22.5), (13, 9)), 'boum': ('E', 4, 4, (9, 1, 67.5), (9, 9)), 'recul': ('E', None, 0, (9, 9, 0), (13, 9)), 'attrape': ('SE', 0, -2, (-7, 9, -135), (17, 18)), 'montre': ('SE', None, -3, (-9, 9, -135), (18, 16)), 'range': ('E', None, -1, (8, None, 22.5), (6, 11))}
ENFONCE = (6, 6, 5, 5, 4, 4)      # ce que la tête dépasse, coup après coup : on dirait qu'elle n'avance pas
def lui(im, x, y, s, nom, qui, vise, tient=None, entre=None):
    """tient : l'outil fini dans l'autre main ; entre : ce qu'on dessine entre son corps et ses mains (l'étau)"""
    vue, pas, d, (sx, sz, an), (ax, az) = POSES[nom]; vue = vue if s > 0 else MIROIR[vue]; X = x+s*d; me, ou, id_ = qui; im.alpha_composite(A.ombre(), (X-9, y-2)); P = O.dessin_main(O.main_de(me, ou, 0, id_))
    main = lambda u, z: colle(im, X+s*u-1+(s < 0), y-z-1, P); marteau = lambda: colle(im, X+s*sx-1+(s < 0), y-(11 if sz is None else vise+sz)-1, dessin('marteau', 3, s if an >= 0 else -s, abs(an))); z = 11 if sz is None else vise+sz; dos = nom in ('attrape', 'montre')
    if dos: marteau(); main(sx, z)
    if nom == 'repos': main(ax, az)
    im.alpha_composite(B.corps(me, ou, vue, pas, qui=id_), (X-(16 if s > 0 else 15), y-36))
    if entre: entre()
    if tient: outil(im, X+s*ax, y-az, *tient)
    if nom != 'repos': main(ax, az)
    if not dos: marteau(); main(sx, z)
ECLATS = {1: gam('b8622c e4bc74 f8dca4'), 2: gam('645a50 8c8074 d0c4b0'), 3: gam('ffa800 ffe070 ffffff')}
def etape(im, X, Y, s, qui, palier, t, g=0):
    """un outilleur et son étau (X, Y), à l'instant t de son travail (après la fin : il souffle)"""
    hy = X-s*PAS; choc = FORT_+CHOC; e, pose, tr, tient = None, 'repos', 0, None; m = Y-1-PIED
    if t < ARRIVE: pose = 'pose' if 2 <= t < ARRIVE-1 else 'repos'
    elif t < FORT_: q, i = divmod(t-ARRIVE, len(TOC)); pose = TOC[i]; e = (*ENFONCE, ENFONCE[-1])[q+(i >= 3)]; tr = s if i == 3 else 0
    elif t < PART: pose = FORT[t-FORT_]; e = ENFONCE[-1] if t < choc else 0; tr = (0, s, -s, s, 0)[min(4, t-choc)] if t >= choc else 0
    elif t < ATTRAPE: pose = 'recul' if t < PART+2 else 'attrape'
    elif t < FINI-2: pose = 'montre'; tient = ('outil', palier, s, 0)
    elif t < FINI: pose = 'range'
    def etau():
        main = hy+s*20, Y-16      # d'où partent les morceaux : sa main
        if 3 <= t < 8: x, y = arc(main, (X, m), (t-2)/5, 6); outil(im, x, y, 'outil manche', palier, s)
        elif 8 <= t < 15: dans_l_etau(im, X, Y, s, palier, None)
        elif 15 <= t < ARRIVE: dans_l_etau(im, X, Y, s, palier, e0)
        elif e is not None: dans_l_etau(im, X, Y, s, palier, e, tr)
        if 10 <= t < 15: x, y = arc(main, (X, m-e0), (t-9)/5, 8); outil(im, x, y, 'outil tête', palier, s)
    lui(im, hy, Y, s, pose, qui, HAUTEUR+(e or 0), tient, etau)
    for q in range(len(ENFONCE)): eclats(im, X, Y-HAUTEUR-4, Y+4, t-(ARRIVE+len(TOC)*q+3), 3, .7, q+g*9, ECLATS[palier])
    eclats(im, X, Y-HAUTEUR+4, Y+6, t-choc, 16, 1.25, 40+g, ECLATS[palier])
    if 0 <= t-choc < 3: eclair(im, X, Y-HAUTEUR, t-choc)
    if PART <= t < ATTRAPE: u = (t-PART+1)/VOL; x, y = arc((X, m), (hy+s*15, Y-18), u, 24); outil(im, x, y, 'outil', palier, s, round(-360*u/45)*45 % 360)
    if 0 <= t-ATTRAPE < 4: brille(im, hy+s*15, Y-16-13, t-ATTRAPE)
def cycle():
    """le geste, du manche à l'outil neuf, pour les trois matières"""
    q = ARRIVE+len(TOC); planche('outilleur.png', [(lambda t, dec=dec: image((t-dec) % L_), x-42 if s > 0 else x-58, y-70) for (x, y), s, _, _, dec in (OUTILLEURS[k] for k in (5, 0, 2))], [('le manche', 7), ('la tête', 13), ('des petits coups', q+3), ("il prend son élan", FORT_+7), ('boum', FORT_+CHOC), ("l'outil saute", PART+6), ("l'outil neuf", ATTRAPE+5)])
def icones():
    """l'outil dans sa case de l'inventaire, et ce qu'il devient en main"""
    K = 4; FORMES = ('hache', 'pioche', 'bêche', 'faux', 'serpe', 'canne', 'houlette', 'marteau', 'pelle', 'aiguille', 'épée'); l, h = 27, 42; g = 104; im = Image.new('RGBA', (g+l*len(FORMES)+8, h*4+16), FONCE[2]); d = ImageDraw.Draw(im); T = [(76, 3, 'dans le sac', 26), (g+l*len(FORMES)//2, 3, 'en main', 26)]
    for n, mot in enumerate(('vieux', 'bois', 'pierre', 'fer')):
        y = 16+n*h; T.append((26, y+14, mot, 30)); rect(d, 58, y, 94, y+36, N); rect(d, 59, y+1, 93, y+35, FONCE[4]); rect(d, 61, y+3, 93, y+35, FONCE[1]); rect(d, 61, y+3, 91, y+33, FONCE[3]); outil(im, 77, y+21, 'outil', n, 1)
        for k, f in enumerate(FORMES): D_ = dessin(f, n, 1, 0); Y = [q[1] for q in D_]; colle(im, g+k*l+11-(f in ('hache', 'faux', 'serpe', 'aiguille'))*2, y+18-(min(Y)+max(Y))//2, D_)
    im = im.resize((im.width*K, im.height*K), 0); A.ecrit(im, T, K); im.convert('RGB').save(art_('outil.png'))
def cadre(k): (x, y), s, *_, dec = OUTILLEURS[k]; return lambda t: image((t-dec) % L_), x-42 if s > 0 else x-58, y-74
if __name__ == '__main__': B.TAILLE = None; lance(      # validé avant que la taille dépende de l'âge : ses films ne changent pas
    'outilleur', image, lambda: (cycle(), icones()), cadre)
