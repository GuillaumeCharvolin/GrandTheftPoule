"""Le tissage, l'atelier du tisserand (montagnes), sur le modèle des autres (`salle.py`). Il fait les sacs et les armures : à l'écran, toujours le même objet courant, un sac de toile ; l'inventaire dit ce que c'est vraiment (l'utilisateur, 27/12).
Un seul poste : à gauche son métier à tisser, d'où vient la toile, à droite l'établi où il coud. Un seul outil, l'aiguille et son fil, un seul geste : des petits points, la couture avance à peine ; il lève l'aiguille au-dessus de sa tête, boum, le sac saute dans sa main.
On est à la montagne : une cheminée, des piliers et des dalles de pierre dans une maison de bois. Le rouge et le bleu du royaume restent discrets (le tapis, l'écu, une rayure de la toile, un bain de teinture).
python3 tissage.py -> tisserand.gif, -2, -3 (les trois stades) ; `cycle` -> tisserand.png (les autres commandes : `salle.lance`)"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from volumes import ROUGE, BLEU, TOILE
import berger as BE
PAS = 33; METIER = -33      # de ses pieds au milieu de l'établi, et à son métier
FEU = (240, 104); CUVE = (182, 98); QUI = ('berthilde_fuseau', 'evrard_rabot', 'gisele_toison', 'eudes_grattepapier', 'isembard_crouton', 'oriane_truelle', 'aubry_toison', 'garin_houlette', 'pernelle_caillou', 'mathurin_lepierre'); VENDEUR = ('tisserand', 'montagnes', 'hersent_martelot')
@functools.lru_cache(None)
def plan(stade):
    """la pièce au stade 1, 2 ou 3 : 6, 8 puis 10 places ; tout le reste se place d'après ses murs"""
    W, H = 480+116*(stade-1), 352; P = [(74+116*i, 172+74*j) for j in range(2) for i in range(2+stade)]
    return dict(W=W, H=H, porte=(220, 260), fenetres=((107, 400), (107, 362, 516), (107, 362, 512, 636))[stade-1], poteaux=((11, 150, 330, 469), (11, 150, 330, 458, 585), (11, 150, 330, 458, 576, 701))[stade-1], postes=[(xy, ('tisserand', 'montagnes', QUI[k]), (3, 2, 1, 1, 3, 2, 2, 3, 3, 3)[k], (0, 78, 104, 130, 26, 52, 91, 13, 117, 65)[k]) for k, xy in enumerate(P)], comptoir=(W-128, W-8, H-38), coffre=(W-30, H-69))
LAINE = [BE.LAINE[0], *BE.LAINE]
# ─── le métier ───
def fils(im, x, y, h=11, haut=20, l=10):
    """les fils tendus, et la toile déjà tissée jusqu'au rang h : écrue, une rayure rouge, une bleue"""
    px = im.load()
    for u in range(-l, l+1):
        for v in range(haut+1):
            c = (TOILE[4] if u > 3 else TOILE[3]) if u % 2 == 0 else TOILE[0]
            if v < h: c = ROUGE[2+(u > 3)] if v == 5 else BLEU[2+(u > 3)] if v == 7 else TOILE[(4 if u > 3 else 3)-(v == h-1)-(v % 3 == 1 and (u+v) % 6 == 0)]
            px[x+u, y-13-v] = N if abs(u) == l else c
# ─── la pièce ───
def laine(im, x, y, B_):
    """de la laine brute : des boules, la lumière en haut à droite"""
    S = {}
    for a, b, r in B_:
        for i in range(-r, r+1):
            for j in range(-r, r+1):
                if i*i+j*j <= r*r+1: l = (.55*i-.8*j)/r; S[a+i, b+j] = LAINE[4 if l > .35 else 3 if l > -.35 else 2 if l > -.8 else 1]
    for q in list(S):
        for v in A.voisins(q): v in S or S.__setitem__(v, N)
    colle(im, x, y, S)
@functools.lru_cache(None)
def piece(stade=1, cote=None):
    D = plan(stade); W, H = D['W'], D['H']; S = Salle(W, H, (W, W) if cote else D['porte'], D['fenetres'], D['poteaux'], [(*FEU, 62)], ROUGE, BLEU, stade, cote and (cote, 206, 250), roche=5); x, y = FEU; R = lambda L: M.renforce(L, stade)
    # la pierre : le pied des poteaux, un dallage devant le feu, le seuil
    if stade < 3: [S.pose(0, M.pilier(a, FOND)) for a in D['poteaux']]; S.dalles(x-84, x+84, FOND, y+4)
    if not cote: S.L.append(pave(*D['porte'], H-12, H+90, 0, .6, PIERRE, 'maconne', g=1, h=11, l=17, graine=4, pied=0))
    # au fond, la cheminée, son bois d'un côté ; de l'autre le bain de teinture, au chaud, et la toile qui sèche ; dans le coin, les étoffes
    S.pose(y, M.cheminee(x, y)); S.peint(lambda im, _: M.braises(im, FEU[0]-17, FEU[0]+16, FEU[1]-12, FEU[1]-6)); S.pose(98, M.buches(300, 98, 3)); S.pose(CUVE[1], M.cuve(*CUVE, ROUGE, 13)); S.peint(lambda im, _: M.liquide(im, CUVE[0]-14, CUVE[0]+15, CUVE[1]-34, CUVE[1]-10, ROUGE, 3))
    S.pose(0, M.barre_au_mur(159, 196, FOND, 47)); [S.peint(lambda im, _, a=a, T=T, h=h: colle(im, a, FOND-46, M.drap(T, h, h, 13))) for a, T, h in ((169, LAINE, 17), (186, ROUGE, 14))]; [S.pose(0, M.lanterne(a, FOND+5, 38)) for a in D['poteaux'][1:-1]]
    S.pose(86, M.rayonnage(26, FOND, ((TOILE, LAINE, TOILE), (LAINE, ROUGE, TOILE)))); stade > 1 and S.pose(86, M.rayonnage(400, FOND, ((LAINE, TOILE, LAINE), (TOILE, BLEU, TOILE))[:2]) if stade == 3 else M.rayonnage(402, FOND, ((LAINE, TOILE), (TOILE, BLEU))))
    # contre le mur de droite, les mannequins et le rouet ; en bas à gauche, ce qu'on livre : la laine et le lin ; à droite, le comptoir et le coffre
    [S.peint(lambda im, _, a=a, T=T: pose_ombre(im, a, 104, M.mannequin(T), 18), 104) for a, T in ((W-70, M.CUIR), (W-36, M.ACIER_))]; u = 16*(cote == 'D'); S.pose(198-u, M.rouet(W-34, 194-u)); S.ombre(W-44, 198-u, 66, 11); S.peint(lambda im, _: (laine(im, W-64, 162-u, ((0, 0, 5), (1, -6, 4), (-1, 4, 4))), [im.putpixel((W-60+k, 160-u-round(k*.05)), ROUGE[3]) for k in range(13)]), 198-u)
    q = H-16; e = 6*(stade > 1); S.pose(q, M.panier(26+e, q)); S.peint(lambda im, _: laine(im, 26+e, q-19, ((-5, 0, 4), (5, 0, 4), (0, 1, 5), (-2, -4, 4), (3, -5, 4))), q)
    S.peint(lambda im, _: (im.alpha_composite(Image.new('RGBA', (47, 5), (0, 0, 0, 80)), (49+e, q-3)), tas(im, 73+e, q, [botte(g, 'lin') for g in range(3)], (3, 2))), q)
    a, b, c = D['comptoir']; S.pose(c, R(M.comptoir(a, b, c, tissu=ROUGE, accent=BLEU))); S.pose(D['coffre'][1], M.coffre(*D['coffre'])); S.tapis()
    # les postes, tous les mêmes ; sur la tablette, de la toile pliée et du fil
    for (x, y), *_ in D['postes']:
        S.pose(y-1, R(M.poste_tisserand(x, y))); S.peint(lambda im, _, x=x, y=y: fils(im, x+METIER, y), y-1)
        for i, j, o in ((18, -35, M.TOILE_PLIEE), (36, -35, M.bobine(ROUGE)), (46, -35, M.bobine(TOILE))): S.peint(lambda im, _, a=x+i, b=y+j, o=o: colle(im, a, b, o))
    return S
def image(t, stade=1, cote=None):
    D = plan(stade); a, b, c = D['comptoir']; return piece(stade, cote).image([(y, lambda im, a=((x, y), qui, n, dec), g=g: etape(im, *a[0], a[1], a[2], (t+a[3]) % L_, g)) for g, ((x, y), qui, n, dec) in enumerate(D['postes'])]+[(c-21, lambda im: debout(im, (a+b)//2-10, c-21, VENDEUR))])
# ─── le geste ───
# la vue du corps, son pas, son avancée ; l'aiguille : la main qui la tient (x, hauteur), son angle ; l'autre main (au travail, elle tient la toile)
POSES = {'repos': ('E', None, 0, (9, 11, 22.5), (-1, 11)), 'pose': ('E', 4, 2, (7, 10, 22.5), (17, 14)), 'prêt': ('E', None, 0, (18, 25, 90), (21, 18)), 'lève': ('E', None, -1, (18, 28, 67.5), (22, 18)), 'tape': ('E', 4, 2, (18, 22, 112.5), (19, 18)), 'rebond': ('E', None, 1, (18, 24, 90), (20, 18)),
         'élan': ('E', 0, -2, (14, 28, 0), (23, 18)), 'haut': ('SE', 0, -4, (7, 32, -45), (20, 18)), 'descend': ('E', None, 1, (16, 30, 45), (20, 18)), 'boum': ('E', 4, 4, (17, 21, 112.5), (17, 18)), 'recul': ('E', None, 0, (15, 26, 45), (18, 13)), 'attrape': ('SE', 0, -1, (-9, 10, -22.5), (16, 19)), 'montre': ('SE', None, -2, (-9, 10, -22.5), (17, 17)), 'range': ('E', None, -1, (9, 11, 22.5), (6, 11))}
def etape(im, X, Y, qui, niveau, t, g=0):
    """un tisserand à son poste (X, Y : ses pieds), à l'instant t de son travail (après la fin : il souffle)"""
    nom, q, i, c = moment(t); vue, pas, d, (sx, sz, an), (ax, az) = POSES[nom]; x = X+d; me, ou, id_ = qui; P = O.dessin_main(O.main_de(me, ou, 0, id_)); loin = nom in ('attrape', 'montre'); B_, T = X+PAS, Y-15
    travaille = nom in ('prêt', 'lève', 'tape', 'rebond', 'élan', 'haut', 'descend', 'boum', 'recul'); va = lambda p, q_, u, h: tuple(round(v) for v in arc(p, q_, u, h))
    main = lambda m: colle(im, round(x+m[0])-1, round(Y-m[1])-1, P); aiguille = lambda: colle(im, x+sx-1, Y-sz-1, dessin('aiguille au métier' if travaille else 'aiguille', niveau, 1 if an >= 0 else -1, abs(an)))
    im.alpha_composite(A.ombre(), (x-9, Y-2))
    if nom == 'haut' or loin: aiguille(); main((sx, sz))
    if nom == 'repos': main((ax, az))
    im.alpha_composite(B.corps(me, ou, vue, pas, qui=id_), (x-16, Y-36))
    # l'ouvrage : la toile vient du métier, une bande de cuir s'y ajoute ; il la coud ; au grand coup elle devient le sac
    if 3 <= t < 9: colle(im, *va((X+METIER, Y-26), (B_, T), (t-2)/6, 26), M.toile(20, 8, 0, 0))
    elif 9 <= t < PART and c < 2: tape = nom in ('tape', 'boum'); colle(im, B_, T, M.toile(24 if tape else 22, 7 if tape else 9, 0 if t < ARRIVE else min(6, q+(i >= 3)), t >= 14))
    elif 2 <= c < 9: colle(im, B_, T+1-(0, 3, 4, 3, 1, 0, 0)[c-2], M.SAC_A_DOS)
    if 10 <= t < 14: colle(im, *va((X+22, Y-34), (B_, T-6), (t-9)/5, 6), {k: v for k, v in M.toile(22, 9).items() if k[1] < -6})
    if nom == 'montre': colle(im, x+ax+4, Y-az-1, M.SAC_A_DOS)
    if travaille: main((ax, az))
    if not loin and nom != 'haut': aiguille(); main((sx, sz))
    if not (nom == 'repos' or travaille): main((ax, az))
    E = [TOILE[4], M.OR[3], TOILE[3]]
    eclats(im, B_, T-6, Y+6, c, 12, 1.1, 40+g, E)
    if 0 <= c < 3: eclair(im, B_, T-6, c)
    if PART <= t < ATTRAPE: colle(im, *va((B_, T), (X+19, Y-18), (t-PART+1)/VOL, 26), M.SAC_A_DOS)
    if 0 <= t-ATTRAPE < 4: brille(im, x+ax+8, Y-az-12, t-ATTRAPE)
def cadre(k): (x, y), _, _, dec = plan(1)['postes'][k]; return lambda t: image((t-dec) % L_), x-42, y-74      # ce qu'on découpe pour montrer un geste
def cycle(): planche('tisserand.png', [cadre(k) for k in (2, 1, 0)], [('la toile', 6), ('le cuir', 13), ('des petits points', ARRIVE+len(TOC)*3+3), ('il prend son élan', FORT_+7), ('boum', FORT_+CHOC), ('ça saute', PART+6), ('le sac', ATTRAPE+5)])
if __name__ == '__main__': lance('tisserand', image, cycle, cadre, {'tisserand-de-cote': (1, 'D')})
