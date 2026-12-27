"""L'herboristerie du port : un navire. Au fond, les bouquets qui sèchent, les bacs d'herbes sous les hublots, l'alambic de cuivre.
Un seul poste, un seul outil (sa serpe, celle de la cueillette), un seul geste : il hache un bouquet, des petits coups qui avancent à peine, un grand, boum, tout saute dans la bassine, qui s'éclaire, et la fiole lui saute dans la main. À l'écran toujours une fiole ; l'inventaire dit ce qu'il a vraiment préparé.
python3 herboristerie.py -> herboriste.gif, -2, -3 (les trois stades) ; `cycle` -> herboriste.png"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from volumes import VIOLET, CYAN
import cueillette as C, moisson as MO, navire as V
H_ = 352; EQUIPE = ('griselidis_racine', 'tugdual_serpolet', 'gwenola_serpolet', 'rozenn_goemon', 'corentin_plume', 'katell_maree', 'judikael_rouille', 'annick_filon', 'youenn_galerie', 'anaig_filet')
@functools.lru_cache(None)
def plan(stade):
    n = 4+2*stade; k = n//2; W = 500+116*(stade-1); fous = [200]+([432] if stade == 3 else [])
    return dict(W=W, porte=(220, 260), postes=[((34+116*(i % k), 172+66*(i//k)), ('herboriste', 'port', EQUIPE[i]), i*61 % 156, i % 2) for i in range(n)], alambics=fous, bacs=[(24, 97)]+[(275+116*i, 349+116*i) for i in range(stade) if stade < 3 or i != 1][:3], hublots=[127, *(359+116*i for i in range(stade) if stade < 3 or i != 1)], mats=[(354+116*i, 270) for i in range(min(2, stade))])
@functools.lru_cache(None)
def piece(stade=1):
    D = plan(stade); W = D['W']; R = lambda L: M.renforce(L, stade); S = V.Navire(W, H_, D['porte'], D['hublots'], D['mats'], [(x, 106, 60) for x in D['alambics']], VIOLET, CYAN, stade)
    # le long de la coque : les bacs, les bouquets qui sèchent au-dessus, l'alambic
    for k, (a, b) in enumerate(D['bacs']):
        S.pose(97, R(M.jardiniere(a, b, 97))); S.peint(lambda im, _, a=a, b=b, k=k: M.plants(im, a, b, 97-6-11, k*3), 97.1); u = a+20 if k == 0 else a+1; S.pose(0, M.barre_au_mur(u, u+50, FOND+5, 51)); S.peint(lambda im, _, u=u, k=k: [M.bouquet_sec(im, round(u+8+j*11.4), FOND+8-50, j+k) for j in range(4)], 1)
    for x in D['alambics']: S.pose(107, M.alambic(x, 107)); S.peint(lambda im, _, x=x: M.braises(im, x-7, x+6, 96, 103), 107.1)
    # les postes ; les autres outils de la maison restent au mur
    for (x, y), *_ in D['postes']: S.pose(y-1, R(M.poste_herboriste(x, y))); S.peint(lambda im, _, x=x, y=y: M.liquide(im, x+36, x+61, y-48, y-24, M.POTION, x), y-.9)
    # près de la passerelle : le comptoir, le coffre ; à la proue, l'ancre et la glène
    S.pose(322, R(M.comptoir(MUR+4, 150, 322, tissu=VIOLET, accent=CYAN))); S.pose(291, R(M.coffre(132, 291))); S.pose(226, M.ancre(W-56, 226)); S.pose(258, M.glene(W-54, 258)); [S.pose(0, M.lanterne(q, FOND+6, 34+(stade == 3))) for q in ([98, 330] if stade == 1 else [98, 330, 446] if stade == 2 else [98, 330, 562])]
    # la cueillette du matin : des paniers pleins
    for k, x in enumerate((296, 322, 348)): S.pose(328-k % 2*5, M.panier(x, 328-k % 2*5)); S.peint(lambda im, _, x=x, k=k: MO.rang(im, [(x, 328-k % 2*5-14, C.touffe('pousse' if k == 1 else 'fleur', 0, 7+k, ('ail', 'lin', 'ail')[k]))]), 328-k % 2*5+.1)
    S.tapis(); return S
def image(t, stade=1):
    return piece(stade).image([(y, lambda im, a=(x, y, qui, dec), g=g: etape(im, a[0], a[1], a[2], 3-g % 3, (t+a[3]) % L_, g)) for g, ((x, y), qui, dec, _) in enumerate(plan(stade)['postes'])]+[(302, lambda im: tient(im))])
def tient(im): im.alpha_composite(A.ombre(), (74-9, 300)); im.alpha_composite(B.corps('herboriste', 'port', 'S', None, qui='jopic_ecaille'), (74-16, 302-36))
# ─── le geste ───
POSES = {'repos': ('E', None, 0, (8, 11, 22.5), (0, 11)), 'pose': ('E', 4, 2, (8, 11, 22.5), (17, 24)), 'prêt': ('E', None, 0, (13, 29, 45), (17, 30)), 'lève': ('E', None, -1, (12, 32, 22.5), (18, 30)), 'tape': ('E', 4, 2, (12, 25, 90), (15, 30)), 'rebond': ('E', None, 1, (12, 28, 67.5), (16, 30)),
         'élan': ('E', 0, -2, (9, 31, 0), (19, 30)), 'haut': ('SE', 0, -4, (6, 33, -22.5), (20, 30)), 'descend': ('E', None, 1, (12, 31, 45), (16, 30)), 'boum': ('E', 4, 4, (11, 24, 90), (13, 30)), 'recul': ('SE', None, -1, (-9, 10, -22.5), (12, 14)), 'attrape': ('SE', 0, -1, (-9, 10, -22.5), (15, 17)), 'montre': ('SE', None, -2, (-9, 10, -22.5), (16, 14)), 'range': ('E', None, -1, (8, 11, 22.5), (5, 11))}
@functools.lru_cache(None)
@functools.lru_cache(None)
def herbes(e, n):
    """le bouquet couché sur le billot (0, 0 : le milieu du billot) ; n : combien de coups il a pris, le bout est haché menu"""
    P = {(-j-3, i): c for (i, j), c in C.bouquet(0, 0, e).items()}; r = random.Random(5); F = M.FEUILLE; b = 9-n; S = {q: c for q, c in P.items() if q[0] <= b}
    if n: S.update({(i, j): (F[r.choice((1, 2, 2, 3, 3, 4))] if r.random() < .82 else MOUSSE_ if e == 'ail' else C.PLANTES['lin']['fleur'][2]) for i in range(b+1, 12) for j in range(-5, 6) if ((i-10+n/2)/(3+n*.6))**2+(j/4.6)**2 < 1+r.uniform(-.25, .2)})
    return S
MOUSSE_ = M.MOUSSE[4]
def etape(im, X, Y, qui, niveau, t, g=0):
    """un herboriste à son poste (X, Y : ses pieds), à l'instant t de son travail"""
    nom, q, i, c = moment(t); vue, pas, d, (sx, sz, an), (ax, az) = POSES[nom]; x = X+d; me, ou, id_ = qui; P = O.dessin_main(O.main_de(me, ou, 0, id_)); loin = nom in ('recul', 'attrape', 'montre'); bx, by = X+24, Y-26; cx, cy = X+48, Y-36; e = ('ail', 'lin')[g % 2]      # le milieu du billot ; le bain de la bassine
    main = lambda m: colle(im, round(x+m[0])-1, round(Y-m[1])-1, P); serpe = lambda: colle(im, x+sx-1, Y-sz-1, dessin('serpe', niveau, 1 if an >= 0 else -1, abs(an))); va = lambda p, q_, u, h: tuple(round(v) for v in arc(p, q_, u, h))
    im.alpha_composite(A.ombre(), (x-9, Y-2))
    if nom == 'haut' or loin: serpe(); main((sx, sz))
    if nom == 'repos': main((ax, az))
    im.alpha_composite(B.corps(me, ou, vue, pas, qui=id_), (x-16, Y-36)); n = 0 if t < ARRIVE else min(6, max(0, q)+(i >= 3))
    if 3 <= t < 9: MO.rang(im, [(*va((X+8, Y-18), (bx, by), (t-2)/6, 14), herbes(e, 0))])
    elif 9 <= t and c < 0 and t < PART: MO.rang(im, [(bx, by, herbes(e, n))])
    if 0 <= c < 12:      # tout saute dans la bassine
        r = random.Random(g); px = im.load()
        for k in range(26):
            a, u = r.uniform(-9, 9), (c+1)/(6+r.random()*3)
            if u < 1:
                p, w = va((bx+a, by+r.uniform(-4, 4)), (cx+a*.6, cy), u, 13+r.uniform(-4, 6)); z = MOUSSE_ if k % 5 == 0 else M.FEUILLE[k % 3+1]
                for v, l in ((0, 0), (1, 0), (0, 1), (1, 1))[:3+k % 2]: px[p+v, w+l] = z
    if 5 <= c and t < PART+6:      # le bain s'éclaire
        px = im.load(); T = [tuple(v) for v in M.POTION]
        for u in range(cx-11, cx+12):
            for v in range(cy-7, cy+8):
                if px[u, v] in T: px[u, v] = T[min(4, T.index(px[u, v])+(2 if c < 9 else 1))]
        eclats(im, cx, cy-2, Y-24, c-5, 10, .9, 30+g, [M.POTION[4], M.POTION[3], M.POTION[2]])
    if nom in ('prêt', 'lève', 'tape', 'rebond', 'élan', 'haut', 'descend', 'boum', 'pose'): main((ax, az))
    if not loin and nom != 'haut': serpe(); main((sx, sz))
    if nom in ('range', 'recul'): main((ax, az))
    for k in range(COUPS): eclats(im, bx+7, by-2, Y-18, t-(ARRIVE+len(TOC)*k+3), 3, .7, k+g*9, [M.FEUILLE[4], M.FEUILLE[3], M.FEUILLE[2]])
    if 0 <= c < 3: eclair(im, bx+4, by, c)
    if PART <= t < ATTRAPE: colle(im, *va((cx, cy), (X+14, Y-12), (t-PART+1)/VOL, 26), M.FIOLE)
    if loin and t >= ATTRAPE: colle(im, x+ax-2, Y-az+3, M.FIOLE); main((ax+2, az-1))
    if 0 <= t-ATTRAPE < 4: brille(im, x+ax-2, Y-az-9, t-ATTRAPE)
def cadre(k=0): (x, y), _, dec, _ = plan(1)['postes'][k]; return lambda t: image((t-dec) % L_), x-26, y-74
def cycle(): planche('herboriste.png', [cadre(k) for k in (0, 4)], [('le bouquet', 6), ('il attend', 15), ('des petits coups', ARRIVE+len(TOC)*3+3), ('il prend son élan', FORT_+7), ('boum', FORT_+CHOC), ('dans la bassine', FORT_+CHOC+4), ('ça prend', FORT_+CHOC+7), ('la fiole', ATTRAPE+5)])
if __name__ == '__main__': lance('herboriste', image, cycle, cadre)
