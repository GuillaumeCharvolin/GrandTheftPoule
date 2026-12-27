"""Le moulin, sur le modèle de l'atelier de l'outilleur (`atelier.py`) : la pièce et le rythme sont les mêmes (`salle.py`).
Un seul poste pour tout (dans le jeu, le même meunier moud s'il manque de farine, et sinon fait le pain) : une dalle de pierre sur la table, où il écrase le grain et où il pétrit. Un seul geste : à deux mains, des petits coups, il lève le pâton (ou la pierre) au-dessus de sa tête, boum, le pain (ou le sac de farine) saute dans sa main.
Chaque chose est là où elle sert : le blé arrive près de la porte ; au fond, le pétrin et les fours ; le comptoir près de la porte.
La version avec une grosse meule au milieu, que les ailes font tourner : `meubles.meules`.
python3 moulin.py -> meunier.gif ; `cycle` -> meunier.png ; `vue <png> <t>` ; `geste <png> <poste> <t,...>`"""
import sys; sys.dont_write_bytecode = True
import functools, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from meubles import PATE, FARINE, VIANDE, BLE, CUIR
import moisson as MO
W_, H_ = 432, 340; PORTE = (196, 236); FOURS = (188, 298); PETRIN = (108, 104); PAIN, MOUTON, FARINE_ = 1, 2, 3      # ce qu'il fait
_o = lambda x, y, s, id_, p, t: ((x, y), s, ('meunier', 'plaines', id_), p, t)      # la dalle (x, y), son côté, qui, ce qu'il fait, son décalage
POSTES = (_o(61, 172, 1, 'ysabeau_meule', FARINE_, 0), _o(200, 172, 1, 'odon_farinier', MOUTON, 78), _o(371, 172, -1, 'fulbert_petrin', PAIN, 104), _o(61, 234, 1, 'marguerite_blutoir', PAIN, 130), _o(200, 234, 1, 'pierrot_petrin', FARINE_, 26), _o(371, 234, -1, 'aude_petrin', MOUTON, 52))
VENDEUR = ('meunier', 'plaines', 'jacquemin_meule'); COMPTOIR = (300, 424, 300); COFFRE = (402, 269)
# ─── la pièce ───
@functools.lru_cache(None)
def une_gerbe(g=0):
    """une gerbe debout : les tiges passent par le lien et s'ouvrent en éventail, les épis en haut"""
    r = random.Random(g); S = {}; T = MO.MUR
    for rang, n, L in ((-1, 7, 15), (0, 6, 12), (1, 5, 9)):
        for k in sorted(range(n), key=lambda k: -abs(2*k+1-n)):
            s = (2*k+1)/n-1; C = []; x, z = s*3, 9.
            for i in range(L+8): a = math.radians(s*(20+1.6*i)); C.append((x, rang*1.4-z)); x += math.sin(a); z += math.cos(a)
            bas = [(s*3+(9-j)*s*.55, rang*(1.4+(9-j)*.12)-j) for j in np.arange(0, 9.1, .3)]; MO.trait(S, bas, [T[(1, 2, 3)[(k+rang) % 3]]]); MO.trait(S, C[:L], [T[max(0, 1+rang)], T[2]]); MO.epi_(S, C[L-1:], T, 1.75)
    for i in range(-4, 5):
        for j, c in ((0, 4), (1, 2), (2, 1)): S[i, -10+j] = CUIR[c if i < 3 else min(4, c+1)]
    for p in list(S):
        for q in A.voisins(p): q in S or S.__setitem__(q, N)
    return S
def poudre(px, x, y, rx, ry, g, ici):
    """de la farine répandue : une tache pâle au bord irrégulier, plus blanche au milieu"""
    b = R_.bruit(g+x % 9, 2*rx+9, 2*ry+9, 5)
    for v in range(-ry-3, ry+4):
        for u in range(-rx-3, rx+4):
            e = math.hypot(u/rx, v/ry)+.32*b[v+ry+3, u+rx+3]; q = (x+u, y+v)
            if e < .95 and ici(*q): f = .58 if e < .55 else .3; px[q] = tuple(round(c+(d-c)*f) for c, d in zip(px[q], FARINE[3]))[:3]+(255,)
def gerbe(im, x, y, g): colle(im, x, y, une_gerbe(g))
@functools.lru_cache(None)
def piece():
    S = Salle(W_, H_, PORTE, (48, 376), (11, 148, 340, 421), [(x, 104, 48) for x in FOURS])
    # au fond : le pétrin, puis les fours, leur bois entre les deux et les pelles au-dessus
    for x in FOURS: S.pose(102, M.four(x, 102)); S.peint(lambda im, _, x=x: M.bouche(im, x, 91))
    x, y = PETRIN; S.pose(y, M.petrin(x, y, 66)); S.peint(lambda im, _: colle(im, PETRIN[0], PETRIN[1]-20, M.pate(52, 12, 4))); S.pose(98, M.buches((FOURS[0]+FOURS[1])//2, 98, 3)); S.pose(0, M.pelles(FOURS[0]+49, FOND, 2)); [S.pose(0, M.lanterne(a, FOND+3, 30)) for a in (148, 340)]
    for k, (a, b) in enumerate(((39, 296), (67, 293), (95, 296), (25, 314), (53, 316), (81, 314), (109, 316))): S.peint(lambda im, _, a=a, b=b: im.alpha_composite(A.ombre(), (a-9, b-3))); S.peint(lambda im, _, a=a, b=b, k=k: gerbe(im, a, b, k % 4), b)
    for (x, y), s, _, p, _ in POSTES:
        S.pose(y-1, M.table(x-13 if s > 0 else x-43, x+43 if s > 0 else x+13, y+3)); S.pose(y-1, M.dalle(x-(12 if s > 0 else 16), x+(16 if s > 0 else 12), y-15, y+1, 13)); S.pose(y-1, M.bol(x+s*37, y-9, 13))
        for i, j in (((22, -20), (23, -11)) if p == FARINE_ else ((23, -23), (24, -14))): S.peint(lambda im, _, a=x+s*i, b=y+j, o={PAIN: M.pate(9, 7, i), MOUTON: M.GIGOT, FARINE_: M.EPIS}[p]: colle(im, a, b, o))      # ce qui attend
    a, b, c = COMPTOIR; S.pose(c, M.comptoir(a, b, c)); S.pose(COFFRE[1], M.coffre(*COFFRE)); S.tapis()
    def farine(im, sol):      # la farine sur les tables, et un peu par terre ; la paille autour des gerbes
        r = random.Random(5); px = im.load()
        for (x_, y_), s, *_ in POSTES:
            poudre(px, x_+s*2, y_-21, 11, 5, 1, lambda a, b: True)
        for k in range(40): miettes(im, sol, round(68+max(-50, min(56, r.gauss(0, 34)))), r.randint(300, 324), k, BLE[1:4], 3)
    S.peint(farine); return S
def image(t): return piece().image([(y, lambda im, a=((x, y), s, qui, p, dec), g=g: etape(im, *a[0], a[1], a[2], a[3], (t+a[4]) % L_, g)) for g, ((x, y), s, qui, p, dec) in enumerate(POSTES)]+[(COMPTOIR[2]-21, lambda im: debout(im, 352, COMPTOIR[2]-21, VENDEUR))])
# ─── ce qu'il fait ───
CROUTE = dict(zip('abcdef', gam('8a4414 b8661c d88c30 f0b454 ffdc90 fff4d0')), **dict(zip('uvwx', VIANDE[1:])), g=PATE[4]); CROUTE['f'] = PATE[2]
PAINS = {1: M.grille(('.....kkkkkk.....', '...kkcdfddddkk..', '..kbcdfddcfddek.', '.kbccfddcfdddeek', '.kbccddcfddcfddk', 'kabbccdfddcfdddk', 'kabbbccccdfddcck', 'kaabbbbccccccbbk', '.kaaabbbbbbbbak.', '..kkaaaaaaaakk..', '....kkkkkkkk....'), CROUTE),
         2: M.grille(('.kk...kkkkkk.....', 'kfgkkkcdeeddkk...', 'kgffkcddddeeddk..', '.kkfgkcddddddcdk.', '..kkkuvvwwvddddk.', '..kbuvwwxxwvcdcck', '.kabbuvwwwwvccdck', '.kabbbuuvvuccccbk', '.kaabbbbcccccbbk.', '..kaaabbbbbbbak..', '...kkkkkkkkkkk...'), CROUTE),
         3: M.grille(('....kk..kk....', '...kdekkedk...', '...kcdeeddk...', '....kqrrsk....', '...kccdddck...', '..kbcdedddck..', '.kbccdeeeddck.', '.kbcdcdeedcdk.', 'kabcbcddedcddk', 'kabcbccdddcdck', 'kaabbbcccccbbk', '.kaaabbbbbbbk.', '..kkkkkkkkkk..'), dict(zip('abcde', M.TOILE), q=CUIR[1], r=CUIR[2], s=CUIR[4]))}
def pain(im, x, y, sorte): colle(im, round(x), round(y)+5, PAINS[sorte])      # x, y : son milieu
# ─── le geste ───
PAS = 24; PLATEAU = 20      # du meunier au pâton ; du sol au dessus de la table, à l'écran
# la vue du corps, son pas, son avancée ; ses deux mains (devant, derrière) : x, hauteur, depuis ses pieds ; elles sont sur la pâte tant qu'il pétrit
POSES = {'repos': ('E', None, 0, (6, 11), (-1, 11)), 'pose': ('E', 4, 2, (15, 17), (9, 14)), 'prêt': ('E', None, 0, (26, 24), (19, 23)), 'lève': ('E', None, -1, (25, 29), (18, 28)), 'tape': ('E', 4, 3, (25, 21), (18, 20)), 'rebond': ('E', None, 1, (25, 23), (18, 22)),
         'élan': ('E', 0, -2, (12, 32), (5, 32)), 'haut': ('SE', 0, -4, (7, 38), (-6, 38)), 'descend': ('E', None, 1, (17, 32), (11, 32)), 'boum': ('E', 4, 5, (22, 20), (15, 20)), 'recul': ('E', None, 0, (14, 25), (9, 23)), 'attrape': ('SE', 0, -2, (16, 19), (-6, 11)), 'montre': ('SE', None, -3, (17, 17), (-7, 11)), 'range': ('E', None, -1, (6, 11), (-1, 11))}
PETRI = ((17, 9, 1), (18, 9, 1), (17, 9, 2), (18, 9, 2), (17, 10, 3), (17, 10, 3), (16, 10, 3))      # le pâton, coup après coup : presque pareil
def etape(im, X, Y, s, qui, sorte, t, g=0):
    """un meunier et son pâton (X, Y), à l'instant t de son travail (après la fin : il souffle)"""
    nom, q, i, c = moment(t); moud = sorte == FARINE_; vue, pas, d, m1, m2 = POSES[nom]; vue = vue if s > 0 else MIROIR[vue]; x = X-s*PAS+s*d; me, ou, id_ = qui; P = O.dessin_main(O.main_de(me, ou, 0, id_)); T = Y-PLATEAU+4
    main = lambda m: colle(im, x+s*m[0]-1+(s < 0), Y-m[1]-1, P); V = sorte == MOUTON and t >= 14; tenu = nom in ('élan', 'haut', 'descend') and c < 0; loin = nom in ('attrape', 'montre')
    repos = X+s*35, Y-9      # où la pierre à moudre attend, au bout de la table
    pierre = lambda x, y: colle(im, round(x), round(y), M.MOLETTE)
    def grain():
        moulu = min(1, max(q, 0)*.09)
        if 3 <= t < 8: a, b = arc((x+s*15, Y-17), (X, T-1), (t-2)/5, 8); colle(im, round(a), round(b), M.EPIS)
        elif 8 <= t < PART+1 and c < 0: colle(im, X+s, T, M.pate(20+max(q, 0)//2, 7, 2, T=BLE, moulu=moulu))
        elif 0 <= c < PART+1-FORT_-CHOC: colle(im, X+s, T, M.pate(*((26, 5), (24, 6), (18, 9))[min(c, 2)], 2, T=FARINE, moulu=1))
        if 10 <= t < 14: pierre(*arc(repos, (X, T-3), (t-9)/5, 8))
        elif t < 10 or t >= PART: pierre(*repos)
        elif tenu: pierre(x+s*(m1[0]+m2[0])/2, Y-(m1[1]+m2[1])/2+3)
        elif c >= 2: pierre(*arc((X, T-3), repos, min(1, (c-1)/6), 7))
        else: pierre(X+s*{'lève': -5, 'tape': 5, 'rebond': 2}.get(nom, -2), T-(1 if c >= 0 else 3))
    def paton():
        w, h, k = PETRI[min(q+(i >= 3), 6)] if q >= 0 else PETRI[0]
        if q >= 0 and q < COUPS and i in (3, 4): w, h = w+5-(i == 4), h-3
        elif q >= 0 and q < COUPS and i == 2: w, h = w-2, h+2
        if tenu: a, b = (m1[0]+m2[0])/2, (m1[1]+m2[1])/2; colle(im, round(x+s*a), round(Y-b+1), M.pate(17, 10, 3, V))
        elif c >= 0 and t < PART+1: colle(im, X, T, M.pate(*((26, 4), (24, 5), (15, 12), (19, 8), (17, 10))[min(c, 4)], 3, V))
        elif t < 3 or t >= PART: return
        elif t < 8: a, b = arc((x+s*15, Y-17), (X, T), (t-2)/5, 8); colle(im, round(a), round(b), M.pate(12, 9, 5))
        else: colle(im, X, T, M.pate(w, h, k, V))
    paton = grain if moud else paton; moud or pierre(*repos); im.alpha_composite(A.ombre(), (x-9, Y-2))
    if nom == 'haut': paton(); main(m2)
    if nom == 'repos' or loin: main(m2)
    im.alpha_composite(B.corps(me, ou, vue, pas, qui=id_), (x-(16 if s > 0 else 15), Y-36))
    if nom != 'haut': paton()
    if nom not in ('repos', 'haut') and not loin: main(m2)
    if 10 <= t < 14 and not moud: a, b = arc((x+s*15, Y-17), (X, T-6), (t-9)/5, 8); colle(im, round(a), round(b), M.GIGOT if sorte == MOUTON else M.pate(8, 6, 7))
    if nom == 'montre': pain(im, x+s*m1[0], Y-m1[1]-6, sorte)
    main(m1)
    for k in range(COUPS): eclats(im, X, T-4, Y-12, t-(ARRIVE+len(TOC)*k+3), 4, .6, k+g*9, FARINE[2:])
    eclats(im, X, T-4, Y+5, c, 20, 1.2, 40+g, FARINE[2:])
    if 0 <= c < 3: eclair(im, X, T-5, c)
    if PART <= t < ATTRAPE: a, b = arc((X, T-6), (X-s*PAS+s*14, Y-24), (t-PART+1)/VOL, 26); pain(im, a, b, sorte)
    if 0 <= t-ATTRAPE < 4: brille(im, x+s*m1[0]+4, Y-m1[1]-10, t-ATTRAPE)
def cycle():
    q = ARRIVE+len(TOC); mots = lambda a, b, c='la pâte', d='il pétrit': [(c, 6), (a, 12), (d, q+3), ('il prend son élan', FORT_+7), ('boum', FORT_+CHOC), ('ça saute', PART+6), (b, ATTRAPE+5)]
    planche('meunier.png', [(lambda t, dec=dec: image((t-dec) % L_), x-42 if s > 0 else x-58, y-70) for (x, y), s, _, _, dec in (POSTES[k] for k in (0, 2, 1))], [mots('la pierre', 'la farine', 'le blé', 'il écrase'), mots('la farine', 'le pain'), mots('le mouton', 'le pain au mouton')])
if __name__ == '__main__' and 'geste' in sys.argv:
    T = [int(q) for q in sys.argv[4].split(',')]; k = int(sys.argv[3]); (x, y), s, *_, dec = POSTES[k]; w, h = 100, 92; W = Image.new('RGBA', (w*5, h*((len(T)+4)//5)))
    for j, t in enumerate(T): a = x-42 if s > 0 else x-58; W.alpha_composite(image((t-dec) % L_).crop((a, y-78, a+w, y-78+h)), (j % 5*w, j//5*h))
    W.resize((W.width*3, W.height*3), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__' and 'vue' in sys.argv: image(int(sys.argv[3])).resize((W_*4, H_*4), 0).convert('RGB').save(sys.argv[2])
elif __name__ == '__main__' and 'cycle' in sys.argv: cycle()
elif __name__ == '__main__': O.gif('meunier.gif', [image(t).resize((W_*2, H_*2), 0) for t in range(L_)], 50, 18)
