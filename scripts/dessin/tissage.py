"""Le tissage, l'atelier du tisserand (montagnes), sur le modèle des autres (`salle.py`). Il fait les sacs et les armures : à l'écran, toujours le même objet courant, un sac de toile ; l'inventaire dit ce que c'est vraiment (l'utilisateur, 27/12).
Un seul poste : à gauche son métier à tisser, d'où vient la toile, à droite l'établi où il coud. Un seul outil, l'aiguille et son fil, un seul geste : des petits points, la couture avance à peine ; il lève l'aiguille au-dessus de sa tête, boum, le sac saute dans sa main.
On est à la montagne : une cheminée, des piliers et des dalles de pierre dans une maison de bois. Le rouge et le bleu du royaume restent discrets (le tapis, l'écu, une rayure de la toile, un bain de teinture).
python3 tissage.py -> tisserand.gif ; `cycle` -> tisserand.png ; `vue <png> <t>` ; `geste <png> <t,...>`"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from volumes import ROUGE, BLEU, TOILE
import berger as BE
W_, H_ = 480, 352; PORTE = (220, 260); PAS = 33; METIER = -33      # de ses pieds au milieu de l'établi, et à son métier
_o = lambda x, y, id_, n, t: ((x, y), ('tisserand', 'montagnes', id_), n, t)      # ses pieds, qui, le niveau de son aiguille, son décalage
TISSERANDS = (_o(74, 172, 'berthilde_fuseau', 3, 0), _o(190, 172, 'evrard_rabot', 2, 78), _o(306, 172, 'gisele_toison', 1, 104), _o(74, 246, 'eudes_grattepapier', 1, 130), _o(190, 246, 'isembard_crouton', 3, 26), _o(306, 246, 'oriane_truelle', 2, 52))
VENDEUR = ('tisserand', 'montagnes', 'hersent_martelot'); COMPTOIR = (352, 472, 314); COFFRE = (450, 283); FEU = (240, 104); CUVE = (182, 98); POTEAUX = (11, 150, 330, 469)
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
def rouet(im, x, y):
    """le rouet : la laine y devient du fil ; la roue, son banc, la quenouille"""
    k = Image.new('RGBA', (64, 56)); d = ImageDraw.Draw(k); X, Y = 40, 26; a = np.array(k)
    for p, q, r in (((14, 40), (56, 46), 4), ((18, 42), (14, 53), 2), ((50, 46), (54, 54), 2), ((36, 44), (36, 54), 2), ((37, 42), (39, 26), 2), ((17, 40), (15, 18), 2)): d.line((*p, *q), fill=FONCE[3], width=r)
    d.line((14, 39, 56, 45), fill=CHENE[3]); a = np.array(k); yy, xx = np.mgrid[0:56, 0:64]; D = np.hypot(xx-X, yy-Y); roue = np.abs(D-13) < 1.6; L = (xx-X)*.5-(yy-Y)*.8
    for i, c in enumerate(CHENE[1:5]): a[roue & (L > (-99, -7, 1, 8)[i])] = c
    k = Image.fromarray(a); px = k.load(); S = {(i, j): px[i, j] for i in range(64) for j in range(56) if px[i, j][3]}
    for i, j in list(S):
        for v in A.voisins((i, j)): v in S or S.__setitem__(v, N)
    for n in range(8):      # les rayons, le moyeu
        for r in range(2, 11): u, v = X+round(r*math.cos(n*math.pi/4+.4)), Y+round(r*math.sin(n*math.pi/4+.4)); S[u, v] = CHENE[3 if n in (6, 7, 5) else 2]
    for i in range(-2, 3):
        for j in range(-2, 3): abs(i)+abs(j) < 4 and S.__setitem__((X+i, Y+j), N if abs(i) == 2 or abs(j) == 2 else CHENE[4] if i+j < 1 and i >= 0 else CHENE[2])
    for i, c in enumerate(range(18, 40)): S[c, 20-round(i*.33)] = ROUGE[3]      # le fil, de la quenouille à la roue
    colle(im, x-32, y-54, S); laine(im, x-32+15, y-54+16, ((0, 0, 5), (1, -5, 4)))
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
def piece():
    S = Salle(W_, H_, PORTE, (80, 400), POTEAUX, [(*FEU, 62)], ROUGE, BLEU); x, y = FEU
    # la pierre : le pied des poteaux, un dallage devant le feu, le seuil
    [S.pose(0, M.pilier(a, FOND)) for a in POTEAUX]; S.L += [pave(x-92, x+92, FOND, y+15, 0, .2, PIERRE, 'maconne', g=1, h=11, l=21, graine=12, pied=0), pave(*PORTE, H_-12, H_+90, 0, .2, PIERRE, 'maconne', g=1, h=11, l=17, graine=4, pied=0)]
    # au fond, la cheminée, son bois d'un côté ; de l'autre le bain de teinture, au chaud, et la toile qui sèche
    S.pose(y, M.cheminee(x, y)); S.peint(lambda im, _: M.braises(im, FEU[0]-17, FEU[0]+16, FEU[1]-12, FEU[1]-6)); S.pose(98, M.buches(300, 98, 3)); S.pose(CUVE[1], M.cuve(*CUVE, ROUGE, 13)); S.peint(lambda im, _: M.liquide(im, CUVE[0]-14, CUVE[0]+15, CUVE[1]-34, CUVE[1]-10, ROUGE, 3))
    S.pose(0, M.barre_au_mur(159, 196, FOND, 47)); [S.peint(lambda im, _, a=a, T=T, h=h: colle(im, a, FOND-46, M.drap(T, h, h, 13))) for a, T, h in ((169, LAINE, 17), (186, ROUGE, 14))]; [S.pose(0, M.lanterne(a, FOND+5, 38)) for a in (150, 330)]
    # contre le mur de droite, le mannequin et le rouet ; en bas à gauche, ce qu'on livre : la laine et le lin ; à droite, le comptoir et le coffre
    [S.peint(lambda im, _, a=a, T=T: pose_ombre(im, a, 104, M.mannequin(T), 18), 104) for a, T in ((410, M.CUIR), (444, M.ACIER_))]; S.peint(lambda im, _: (im.alpha_composite(Image.new('RGBA', (43, 4), (0, 0, 0, 80)), (45, 94)), tas(im, 66, 96, [M.ROULEAU], (3, 2))), 96); S.peint(lambda im, _: rouet(im, 440, 196), 196)
    S.pose(336, M.panier(26, 336)); S.peint(lambda im, _: laine(im, 26, 336-19, ((-5, 0, 4), (5, 0, 4), (0, 1, 5), (-2, -4, 4), (3, -5, 4))), 336)
    S.peint(lambda im, _: (im.alpha_composite(Image.new('RGBA', (47, 5), (0, 0, 0, 80)), (49, 333)), tas(im, 73, 336, [botte(g, 'lin') for g in range(3)], (3, 2))), 336)
    a, b, c = COMPTOIR; S.pose(c, M.comptoir(a, b, c, tissu=ROUGE, accent=BLEU)); S.pose(COFFRE[1], M.coffre(*COFFRE)); S.tapis()
    # les postes, tous les mêmes ; sur la tablette, de la toile pliée et de la laine
    for (x, y), *_ in TISSERANDS:
        S.pose(y-1, M.poste_tisserand(x, y)); S.peint(lambda im, _, x=x, y=y: fils(im, x+METIER, y), y-1)
        for i, j, o in ((18, -35, M.TOILE_PLIEE), (36, -35, M.bobine(ROUGE)), (46, -35, M.bobine(TOILE))): S.peint(lambda im, _, a=x+i, b=y+j, o=o: colle(im, a, b, o))
    return S
def image(t): return piece().image([(y, lambda im, a=((x, y), qui, n, dec), g=g: etape(im, *a[0], a[1], a[2], (t+a[3]) % L_, g)) for g, ((x, y), qui, n, dec) in enumerate(TISSERANDS)]+[(COMPTOIR[2]-21, lambda im: debout(im, 402, COMPTOIR[2]-21, VENDEUR))])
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
def cadre(k): (x, y), _, _, dec = TISSERANDS[k]; return lambda t: image((t-dec) % L_), x-42, y-74      # ce qu'on découpe pour montrer un geste
def cycle(): planche('tisserand.png', [cadre(k) for k in (2, 1, 0)], [('la toile', 6), ('le cuir', 13), ('des petits points', ARRIVE+len(TOC)*3+3), ('il prend son élan', FORT_+7), ('boum', FORT_+CHOC), ('ça saute', PART+6), ('le sac', ATTRAPE+5)])
if __name__ == '__main__' and 'geste' in sys.argv:
    T = [int(q) for q in sys.argv[3].split(',')]; f, a, b = cadre(0); w, h = 100, 92; W = Image.new('RGBA', (w*5, h*((len(T)+4)//5))); [W.alpha_composite(f(t).crop((a, b-4, a+w, b-4+h)), (j % 5*w, j//5*h)) for j, t in enumerate(T)]; W.resize((W.width*3, W.height*3), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__' and 'vue' in sys.argv: image(int(sys.argv[3])).resize((W_*4, H_*4), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__' and 'cycle' in sys.argv: cycle()
elif __name__ == '__main__': O.gif('tisserand.gif', [image(t).resize((W_*2, H_*2), 0) for t in range(L_)], 50, 18)
