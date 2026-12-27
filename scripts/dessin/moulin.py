"""Le moulin à eau, sur le modèle de l'atelier de l'outilleur (`atelier.py`) : la pièce et le rythme sont les mêmes (`salle.py`).
L'eau de la rivière arrive dans un bassin, le long du mur de gauche, derrière sa vanne (la roue est dehors, de ce côté, on ne la voit pas). Elle est immobile pour l'instant ; la version où elle coule, pour « rendre le monde vivant » : commit 5a026b7.
Un seul poste pour tout, en U autour du meunier : la meule d'un côté, le plan de travail de l'autre. Il se tourne vers ce qu'il fait. Un seul outil, sa pelle, et un seul geste : des petits coups, il la lève au-dessus de sa tête, boum, l'objet saute dans sa main : le sac de farine, la miche, le pain au mouton.
python3 moulin.py -> meunier.gif ; `cycle` -> meunier.png ; `vue <png> <t>` ; `geste <png> <1 pain, 2 mouton, 3 farine> <t,...>`"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from meubles import PATE, FARINE, VIANDE, BLE, CUIR
from peche import EAU, eau
import moisson as MO
W_, H_ = 480, 360; PORTE = (262, 302); FOURS = (326, 440); PETRIN = (336, 190); BASSIN = (8, 46, 316); PAIN, MOUTON, FARINE_ = 1, 2, 3      # ce qu'il fait
_o = lambda x, y, id_, p, n, t: ((x, y), ('meunier', 'plaines', id_), p, n, t)      # ses pieds (x, y), qui, ce qu'il fait, le niveau de sa pelle, son décalage
POSTES = (_o(107, 150, 'ysabeau_meule', FARINE_, 3, 0), _o(228, 150, 'odon_farinier', MOUTON, 2, 78), _o(107, 212, 'fulbert_petrin', PAIN, 1, 104), _o(228, 212, 'marguerite_blutoir', FARINE_, 2, 130), _o(107, 274, 'pierrot_petrin', FARINE_, 1, 26), _o(228, 274, 'aude_petrin', PAIN, 3, 52))
VENDEUR = ('meunier', 'plaines', 'jacquemin_meule'); COMPTOIR = (348, 472, 322); COFFRE = (450, 291)
# ─── la pièce ───
@functools.lru_cache(None)
def botte(g=0):
    """une botte de blé couchée, les tiges coupées vers nous, les épis au fond ; comptée depuis le bas de son bout rond"""
    r = random.Random(g); S = {}; T = MO.MUR; R, L = 7, 15; bord = lambda i: round((R*R-i*i)**.5) if abs(i) <= R else 0
    for k in sorted(range(7), key=lambda k: -abs(k-3)): u = (k-3)/3; C = [(u*(R-1)+math.sin(math.radians(u*30))*j, -R-L-2+abs(u)*3-math.cos(math.radians(u*30))*j) for j in range(10)]; MO.epi_(S, C, T, 1.75)
    for i in range(-R, R+1):      # le dessus : des tiges dans la longueur, le lien au milieu
        u = i/R; t = r.random(); n = (3 if u > .15 else 2 if u > -.5 else 1)-(t < .35)+(t > .8 and u > -.2)
        for y in range(-R-bord(i)//2-L, -R+1): S[i, y] = T[max(0, min(4, n-((y*3+i*5) % 11 == 0)))]
        for j, c in ((0, 4), (1, 2), (2, 1)): S[i, -R-9-round(bord(i)*.55)+j+3] = CUIR[max(0, c-(u < -.4))]
    for i in range(-R, R+1):      # le bout rond : les tiges coupées
        for j in range(-R, R+1):
            d = math.hypot(i, j)
            if d < R+.4: S[i, j-R] = T[0] if d > R-.8 and j < 1 else T[1] if d > R-.8 else T[max(1, min(4, (3 if i-j > 2 else 2)+(1 if (q := r.random()) < .3 else -1 if q > .74 else 0)-(i-j < -6)))]
    for q in list(S):
        for v in A.voisins(q): v in S or S.__setitem__(v, N)
    return S
def pose_ombre(im, x, y, o, l):
    """un petit objet posé par terre, avec son ombre"""
    b = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(b).ellipse((x-l//2, y-4, x+l//2+3, y+1), fill=(0, 0, 0, 80)); im.alpha_composite(b); colle(im, x, y, o)
def tas(im, x, y, rangs=(4, 3, 2)):
    """les bottes empilées comme les bûches"""
    for k, n in enumerate(rangs):
        for i in range(n): colle(im, round(x+(i-(n-1)/2)*15), y-k*13-(i*5+k*3) % 2, botte((i+k*2) % 4))
def poudre(px, x, y, rx, ry, g, ici):
    """de la farine répandue : une tache pâle au bord irrégulier, plus blanche au milieu"""
    b = R_.bruit(g+x % 9, 2*rx+9, 2*ry+9, 5)
    for v in range(-ry-3, ry+4):
        for u in range(-rx-3, rx+4):
            e = math.hypot(u/rx, v/ry)+.32*b[v+ry+3, u+rx+3]; q = (x+u, y+v)
            if e < .95 and ici(*q): f = .58 if e < .55 else .3; px[q] = tuple(round(c+(d-c)*f) for c, d in zip(px[q], FARINE[3]))[:3]+(255,)
@functools.lru_cache(None)
def piece():
    S = Salle(W_, H_, PORTE, (107, 228), (168, 288, 383, 469), [(x, 104, 56) for x in FOURS])
    # à gauche, du côté de la roue (dehors) : le bassin et sa vanne, et tous les postes, la meule tournée vers l'eau ; le blé près de la porte
    x0, x1, y1 = BASSIN; S.pose(1, M.vanne(x0+7, x1-7, FOND)); S.peint(lambda im, _: M.crans(im, (x0+x1)//2, FOND)); S.pose(2, M.bassin(x0, x1, FOND, y1)); S.peint(lambda im, _: M.eau_calme(im, eau(x1-x0, y1-FOND, 5), EAU, x0, FOND)); S.peint(lambda im, _: (im.alpha_composite(Image.new('RGBA', (62, 5), (0, 0, 0, 80)), (119, 341)), tas(im, 150, 344)), 344)
    # à droite, le chemin du pain : les fours et leur bois ; le pétrin, son seau d'eau, la table où les pâtons attendent le four ; les sacs de farine et le mouton livrés ; le comptoir et le coffre
    for x in FOURS: S.pose(102, M.four(x, 102)); S.peint(lambda im, _, x=x: M.bouche(im, x, 91))
    S.peint(lambda im, _: pose_ombre(im, 384, 189, M.SEAU, 14), 189); S.pose(190, M.table(400, 462, 190)); S.pose(190, M.bol(452, 178, 13)); [S.peint(lambda im, _, a=a, b=b, g=g: colle(im, a, b, M.pate(12, 7, g))) for g, (a, b) in enumerate(((411, 166), (425, 166), (439, 166), (411, 175), (425, 175), (439, 175)))]
    S.pose(250, M.pendoir(326, 250)); [S.peint(lambda im, _, a=a: colle(im, 326+a, 250-17, M.GIGOT_PENDU), 250) for a in (-13, 0, 13)]; [S.peint(lambda im, _, a=a, b=b, o=o: pose_ombre(im, a, b, o, 20), b) for a, b, o in ((452, 236, M.SAC_NOUE), (434, 239, M.SAC_NOUE), (412, 243, M.SAC))]
    S.pose(PETRIN[1], M.petrin(*PETRIN, 66)); S.peint(lambda im, _: colle(im, PETRIN[0], PETRIN[1]-20, M.pate(52, 12, 4))); S.pose(98, M.buches(sum(FOURS)//2, 98, 3)); [S.pose(0, M.lanterne(a, FOND+3, 30)) for a in (168, 288)]
    # les postes, tous les mêmes : le blé à portée de la meule, la pâte, le gigot et la farine à portée du plan de travail
    for (x, y), *_ in POSTES:
        S.pose(y-1, M.poste_meunier(x, y)); S.pose(y-1, M.bol(x+45, y-23, 13))
        for i, j, o in ((-37, -35, M.EPIS), (-23, -35, M.EPIS), (17, -35, M.pate(10, 7, 1)), (31, -34, M.GIGOT)): S.peint(lambda im, _, a=x+i, b=y+j, o=o: colle(im, a, b, o))
    a, b, c = COMPTOIR; S.pose(c, M.comptoir(a, b, c)); S.pose(COFFRE[1], M.coffre(*COFFRE)); S.tapis()
    def dessus(im, sol):      # la farine sur les plans de travail, la paille autour du tas, la mousse sur la margelle
        r = random.Random(5); px = im.load()
        for (x, y), *_ in POSTES: poudre(px, x+32, y-20, 13, 6, 1, lambda a, b: True)
        for k in range(26): miettes(im, sol, round(150+max(-44, min(44, r.gauss(0, 30)))), r.randint(341, 348), k, BLE[1:4], 3)
        for k, y in enumerate((102, 131, 168, 199, 207, 258, 287)):
            for j, l in enumerate((('.bc..', 'abcb.', 'babcb', '.aba.', '..a..'), ('bc.', 'abc', 'ab.'), ('.bcb.', 'babcb', 'aabab', 'a.a..'))[k % 3]):
                for i, c in enumerate(l): c != '.' and px[BASSIN[1]+1+i, y+j][:3] != (0, 0, 0) and px.__setitem__((BASSIN[1]+1+i, y+j), MO.VERTS['abc'.index(c)])
    S.peint(dessus); return S
def image(t, tous=None): return piece().image([(y, lambda im, a=((x, y), qui, p, n, dec), g=g: etape(im, *a[0], a[1], tous or a[2], a[3], (t+a[4]) % L_, g)) for g, ((x, y), qui, p, n, dec) in enumerate(POSTES)]+[(COMPTOIR[2]-21, lambda im: debout(im, 400, COMPTOIR[2]-21, VENDEUR))])
# ─── ce qu'il fait ───
CROUTE = dict(zip('abcdef', gam('8a4414 b8661c d88c30 f0b454 ffdc90 fff4d0')), **dict(zip('uvwx', VIANDE[1:])), g=PATE[4]); CROUTE['f'] = PATE[2]
PAINS = {1: M.grille(('.....kkkkkk.....', '...kkcdfddddkk..', '..kbcdfddcfddek.', '.kbccfddcfdddeek', '.kbccddcfddcfddk', 'kabbccdfddcfdddk', 'kabbbccccdfddcck', 'kaabbbbccccccbbk', '.kaaabbbbbbbbak.', '..kkaaaaaaaakk..', '....kkkkkkkk....'), CROUTE),
         2: M.grille(('.kk...kkkkkk.....', 'kfgkkkcdeeddkk...', 'kgffkcddddeeddk..', '.kkfgkcddddddcdk.', '..kkkuvvwwvddddk.', '..kbuvwwxxwvcdcck', '.kabbuvwwwwvccdck', '.kabbbuuvvuccccbk', '.kaabbbbcccccbbk.', '..kaaabbbbbbbak..', '...kkkkkkkkkkk...'), CROUTE),
         3: M.grille(('....kk..kk....', '...kdekkedk...', '...kcdeeddk...', '....kqrrsk....', '...kccdddck...', '..kbcdedddck..', '.kbccdeeeddck.', '.kbcdcdeedcdk.', 'kabcbcddedcddk', 'kabcbccdddcdck', 'kaabbbcccccbbk', '.kaaabbbbbbbk.', '..kkkkkkkkkk..'), dict(zip('abcde', M.TOILE), q=CUIR[1], r=CUIR[2], s=CUIR[4]))}
def pain(im, x, y, sorte): colle(im, round(x), round(y)+5, PAINS[sorte])      # x, y : son milieu
# ─── le geste ───
PAS = 30      # de ses pieds au milieu du plan de travail, ou de la meule
# la vue du corps, son pas, son avancée ; la pelle : la main qui la tient (x, hauteur), son angle ; l'autre main (None : au bout du manche)
POSES = {'repos': ('E', None, 0, (9, 11, 22.5), (-1, 11)), 'pose': ('E', 4, 2, (7, 10, 22.5), (17, 14)), 'prêt': ('E', None, 0, (17, 26, 67.5), None), 'lève': ('E', None, -1, (17, 28, 45), None), 'tape': ('E', 4, 2, (17, 25, 90), None), 'rebond': ('E', None, 1, (17, 27, 67.5), None),
         'élan': ('E', 0, -2, (14, 27, 0), None), 'haut': ('SE', 0, -4, (6, 34, -45), None), 'descend': ('E', None, 1, (16, 31, 45), None), 'boum': ('E', 4, 4, (16, 22, 90), None), 'recul': ('E', None, 0, (15, 27, 45), None), 'attrape': ('SE', 0, -1, (-9, 10, -22.5), (16, 19)), 'montre': ('SE', None, -2, (-9, 10, -22.5), (17, 17)), 'range': ('E', None, -1, (9, 11, 22.5), (6, 11))}
PETRI = ((17, 9, 1), (18, 9, 1), (17, 9, 2), (18, 9, 2), (17, 10, 3), (17, 10, 3), (16, 10, 3))      # le pâton, coup après coup : presque pareil
def tourne(q, i, c, t):
    """de combien la meule a tourné : un cran par petit coup, puis elle s'emballe au grand coup ; 280 degrés en tout, sept fois l'écart de ses rayons : le film boucle"""
    if t < ARRIVE: return 0
    if c < 0: return 10*(min(q, COUPS-1)+(q >= COUPS or i >= 4))
    return round((60+220*(1-(1-min(1, c/26))**2))/10)*10
@functools.lru_cache(None)
def tournante(a): return M.pierre_tournante(a)
def etape(im, X, Y, qui, sorte, niveau, t, g=0):
    """un meunier à son poste (X, Y : ses pieds), à l'instant t de son travail (après la fin : il souffle)"""
    nom, q, i, c = moment(t); moud = sorte == FARINE_; s = -1 if moud else 1; vue, pas, d, (sx, sz, an), m2 = POSES[nom]; vue = vue if s > 0 else MIROIR[vue]; x = X+s*d; me, ou, id_ = qui; P = O.dessin_main(O.main_de(me, ou, 0, id_)); V = sorte == MOUTON and t >= 14; loin = nom in ('attrape', 'montre')
    sz -= 3*(nom == 'tape' and not moud)      # la pâte est posée plus bas que la meule
    B_, T = X+s*PAS, Y-(24 if moud else 16)      # le milieu de ce qu'il travaille ; où c'est posé
    a = math.radians(an); m2 = m2 or (sx-7*math.sin(a), sz-7*math.cos(a)); main = lambda m: colle(im, round(x+s*m[0])-1+(s < 0), round(Y-m[1])-1, P); pelle = lambda: colle(im, x+s*sx-1+(s < 0), Y-sz-1, dessin('pelle', niveau, s if an >= 0 else -s, abs(an)))
    im.alpha_composite(tournante(tourne(q, i, c, t) % 40 if moud else 0), (X-PAS-18, Y-40)); im.alpha_composite(A.ombre(), (x-9, Y-2))
    if nom == 'haut' or loin: pelle(); main((sx, sz)); nom == 'haut' and main(m2)
    if nom == 'repos': main(m2)
    im.alpha_composite(B.corps(me, ou, vue, pas, qui=id_), (x-(16 if s > 0 else 15), Y-36)); lance = lambda t0, T0, o: colle(im, *(round(v) for v in arc((x+s*17, Y-15), (B_, T0), (t-t0+1)/5, 9)), o)
    if moud:      # le grain dans l'œil de la meule, que la pelle pousse ; au grand coup, tout part
        if 3 <= t < 8: lance(3, T, M.EPIS)
        elif 8 <= t and c < 0: w = 15-max(q, 0)//2+3*(i in (3, 4) and 0 <= q < COUPS); colle(im, B_, T, M.pate(w, 5 if w > 15 else 6, 2, T=BLE, moulu=max(q, 0)*.05))
        elif 0 <= c < 7: colle(im, B_, T, M.pate(*((22, 3), (20, 4), (17, 5), (14, 5), (11, 4), (9, 3), (6, 2))[c], 2, T=FARINE, moulu=1))
    elif 3 <= t < 8: lance(3, T, M.pate(12, 9, 5))
    elif 8 <= t < PART+1:
        w, h, k = PETRI[min(max(q, 0)+(i >= 3), 6)]
        if 0 <= q < COUPS and i in (3, 4): w, h = w+5-(i == 4), h-3
        if c >= 0: w, h = ((28, 4), (26, 5), (15, 12), (19, 8), (17, 10))[min(c, 4)]
        colle(im, B_, T, M.pate(w, h, k, V)); 10 <= t < 14 and lance(10, T-6, M.GIGOT if sorte == MOUTON else M.pate(8, 6, 7))
    if nom == 'montre': pain(im, x+s*m2[0], Y-m2[1]-6, sorte)
    if not loin and nom != 'haut': pelle(); main((sx, sz))
    if nom not in ('repos', 'haut'): main(m2)
    grains = [*BLE[2:4], FARINE[4]] if moud else FARINE[2:]
    for k in range(COUPS): eclats(im, B_, T-5, Y-12, t-(ARRIVE+len(TOC)*k+3), 4, .6, k+g*9, grains)
    eclats(im, B_, T-4, Y+5, c, 20, 1.2, 40+g, [FARINE[3], FARINE[4], BLE[3]] if moud else FARINE[2:])
    if 0 <= c < 3: eclair(im, B_, T-5, c)
    if PART <= t < ATTRAPE: pain(im, *arc((B_, T-6), (X+s*15, Y-24), (t-PART+1)/VOL, 26), sorte)
    if 0 <= t-ATTRAPE < 4: brille(im, round(x+s*m2[0])+4, Y-m2[1]-10, t-ATTRAPE)
def cadre(p, k=0): (x, y), _, _, _, dec = POSTES[k]; return lambda t: image((t-dec) % L_, p), x-(58 if p == FARINE_ else 42), y-74      # ce qu'on découpe pour montrer un geste
def cycle():
    q = ARRIVE+len(TOC); mots = lambda a, b, c, d: [(a, 6), (b, 12), (c, q+3), ('il prend son élan', FORT_+7), ('boum', FORT_+CHOC), ('ça saute', PART+6), (d, ATTRAPE+5)]
    planche('meunier.png', [cadre(p) for p in (FARINE_, PAIN, MOUTON)], [mots('le blé', 'dans la meule', 'il pousse le grain', 'la farine'), mots('la pâte', 'la farine', 'il aplatit', 'le pain'), mots('la pâte', 'le mouton', 'il aplatit', 'le pain au mouton')])
if __name__ == '__main__' and 'geste' in sys.argv:
    T = [int(q) for q in sys.argv[4].split(',')]; f, a, b = cadre(int(sys.argv[3])); w, h = 100, 92; W = Image.new('RGBA', (w*5, h*((len(T)+4)//5))); [W.alpha_composite(f(t).crop((a, b-4, a+w, b-4+h)), (j % 5*w, j//5*h)) for j, t in enumerate(T)]; W.resize((W.width*3, W.height*3), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__' and 'vue' in sys.argv: image(int(sys.argv[3])).resize((W_*4, H_*4), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__' and 'cycle' in sys.argv: cycle()
elif __name__ == '__main__': O.gif('meunier.gif', [image(t).resize((W_*2, H_*2), 0) for t in range(L_)], 50, 18)
