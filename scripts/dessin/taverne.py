"""La taverne, dans les trois royaumes (celle du port est un navire). Au fond à gauche, le bar : les foudres contre le mur, les postes des taverniers, le long comptoir ; à droite la cheminée et l'ardoise des petites commandes ; des tables ; près de la porte, les lits qu'on loue.
Un seul poste, un seul outil (son maillet : l'outil à tout faire, forme marteau), un seul geste : il met un tonneau en perce, des petits coups qui enfoncent à peine la cannelle, un grand élan, boum, elle entre d'un coup, la bière jaillit dans la chope, qui saute dans sa main. À l'écran toujours une chope ; l'inventaire dit ce qu'il a vraiment préparé.
python3 taverne.py -> tavernier.gif, -2, -3 (les trois stades, aux plaines), tavernier-montagnes, tavernier-port (à leur stade d'aujourd'hui, le 2) ; `cycle` -> tavernier.png"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from volumes import ROUGE, BLEU, BRIQUE, NOIR, VIOLET, CYAN
import gestes as G, navire as V
H_ = 352
PAYS = {'plaines': dict(tissu=VERT, accent=OR, taverniers=('perrine_troquet', 'barnabe_plumet', 'hodierne_vadrouille', 'colin_labeche'), clients=('mathilde_boncru', 'jeannot_verseau', 'baudri_souche', 'perrin_sansterre', 'raoul_gerbier', 'berthe_gerbier', 'gervais_labeche', 'jehanne_labeche', 'josse_sillon', 'guillemette_sillon', 'thomas_javelle', 'alix_javelle')),
        'montagnes': dict(tissu=ROUGE, accent=BLEU, taverniers=('guiraud_lachope', 'pernelle_caillou', 'jacquot_sanslier', 'agathe_bergerette'), clients=('mathurin_lepierre', 'gilles_lepierre', 'hugues_caillou', 'lambert_gravier', 'mahiet_bourse', 'aubry_toison', 'gisele_toison', 'thierry_belant', 'garin_houlette', 'rolande_houlette', 'bertin_houlette', 'evrard_rabot'))}
PAYS['port'] = dict(tissu=VIOLET, accent=CYAN, taverniers=('bleuenn_gosier', 'mikael_godet', 'kristen_pioche', 'annick_filon'), clients=('corentin_plume', 'yannick_maree', 'katell_maree', 'jopic_ecaille', 'anaig_filet', 'herve_filet', 'goulven_sardine', 'fanch_bigorneau', 'judikael_rouille', 'morwenna_rouille', 'pol_grisou', 'youenn_galerie'))
PAYS['hors'] = dict(tissu=gam('2a1c10 5a4024 8a6a3c b8945c e0c48c'), accent=gam('4a1010 7c1c18 b03428 d85844 f09080'), taverniers=('bonaventure_relais', 'bleuenn_gosier', 'barnabe_plumet', 'mikael_godet'), clients=('ysengrin_bonmarche', 'pacome_batier', 'ermeline_colporte', 'mathilde_boncru', 'jopic_ecaille', 'aubry_toison', 'josse_sillon', 'katell_maree', 'garin_houlette', 'odon_farinier', 'rozenn_goemon', 'evrard_rabot'))      # l'auberge du carrefour, à personne
METIER_DE = {}
@functools.lru_cache(None)
def metier(id_):
    """le métier de quelqu'un (pour ses vêtements), et son royaume"""
    import json
    if not METIER_DE: METIER_DE.update({p['id']: (p['role'], p['royaume']) for p in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../docs/donnees/contenu/pnj.json')))['pnj']})
    return METIER_DE[id_]
@functools.lru_cache(None)
def plan(stade, pays='plaines'):
    """au stade 1, 2 ou 3 : une travée de plus, donc un tavernier, deux tables et un lit de plus"""
    e = 116*(stade-1); mer = pays == 'port'; W = 480+e+72*mer; n = 1+stade; bar = 14+86*n; P = PAYS[pays]; feu = (bar+(104 if not mer else 88), 104)
    tables = [(bar+58+100*k, 200) for k in range(1+stade-(stade == 3))]; tables += [(76+96*k, 298) for k in range(2)]+[((330 if mer else 318)+98*k, 298) for k in range(stade+1-mer)]; places = [(x+a, y+b, v, s, y) for x, y in tables for a, b, v, s in ((-13, -26, 'S', -1), (13, -26, 'S', -1), (-13, 14, 'N', 1), (13, 14, 'N', 1))]
    return dict(W=W, porte=(220, 260), feu=feu, bar=bar, taverniers=[((26+86*k, 146), ('tavernier', pays, P['taverniers'][k]), (0, 78, 40, 117)[k]) for k in range(n)], tables=tables, escalier=W-146 if mer else W-42, places=places, P=P, mats=[(bar+108+100*k, 246) for k in range(min(2, stade))] if mer else (),
        fenetres=[a for a in range(69, W-150, 116) if a > bar+130] if mer else [bar+34]+[q for q in [bar+174+116*k for k in range(stade-1)][1:] if q < W-90], ardoise=(bar+190 if not mer else [a for a in range(127, W, 116) if a > bar+130][0]), poteaux=[40+58*k for k in range(20) if 40+58*k > bar+4 and k % 3 == 0 and k*58+40 < W-60] if mer else [11, bar-2, bar+146]+[bar+262+116*k for k in range(stade-1)]+[W-11])
@functools.lru_cache(None)
def piece(stade=1, pays='plaines', cote=None):
    D = plan(stade, pays); W = D['W']; P = D['P']; x, y = D['feu']; mer = pays == 'port'; R = lambda L: M.renforce(L, stade); bar = D['bar']; S = V.salle_ou_navire(D['mats'], W=W, H=H_, porte=D['porte'] if not cote else (W, W), fenetres=D['fenetres'], poteaux=D['poteaux'], feux=[(x, y, 66)], tissu=P['tissu'], accent=P['accent'], stade=stade, cote=cote and (cote, 214, 260), roche=6*(pays == 'montagnes'))
    if pays == 'montagnes' and stade < 3: [S.pose(0, M.pilier(a, FOND)) for a in D['poteaux']]
    # le feu, son bois ; l'ardoise à côté, à la lumière
    if mer: S.pose(y, M.poele(x, y)); S.peint(lambda im, _: M.braises(im, x-9, x+8, y-14, y-8))
    else:
        if stade < 3: S.dalles(x-46, x+46, FOND, y+4)
        S.pose(y, M.cheminee(x, y, PIERRE if pays == 'montagnes' else BRIQUE)); S.peint(lambda im, _: M.braises(im, x-17, x+16, y-12, y-6))
    a = D['ardoise']; S.pose(0, M.ardoise(a, FOND+4*mer, 22+4*mer)); S.peint(lambda im, _: M.craie(im, a-20, FOND-48+3))
    # le bar : les foudres contre le mur, un tonneau par tavernier, le long comptoir, le coffre de la maison
    for k in range((bar-20)//38): S.pose(97+3*mer, M.foudre(32+38*k+4*mer, 97+3*mer))
    for (u, v), *_ in D['taverniers']: S.pose(v-1, R(M.poste_tavernier(u, v)))
    S.pose(192, R(M.comptoir(MUR, bar, 192, tissu=P['tissu'], accent=P['accent']))); [S.pose(212, M.tabouret(30+30*k, 212)) for k in range((bar-20)//30)]; [S.pose(0, M.lanterne(q, FOND+3+2*(pays == 'montagnes' or stade == 3)+(mer and 3), 30+6*(pays == 'montagnes')+(stade == 3)+(mer and 4))) for q in (D['poteaux'] if mer else D['poteaux'][1:-1])]
    S.pose(98, R(M.coffre(bar+34-8*mer, 98)))
    # les tables et leurs bancs ; l'escalier des chambres, au bout du mur du fond
    for u, v in D['tables']: S.pose(v-26, R(M.banc(u-24, u+24, v-26))); S.pose(v, R(M.table(u-27, u+27, v, 20))); S.pose(v+14, R(M.banc(u-24, u+24, v+14)))
    S.pose(FOND+33+4*mer, M.escalier(D['escalier'], FOND+(4 if mer else 2 if pays == 'montagnes' and stade < 3 else 0), stade))
    if mer: S.pose(228, M.ancre(W-68, 228)); S.pose(262, M.glene(W-62, 262)); S.pose(206, M.tonneau(W-92, 206))
    S.tapis(); return S
# ─── l'étage : les chambres ───
def plan_haut(stade, pays):
    D = plan(stade, pays); mer = pays == 'port'; W = D['W']; n = (4, 5, 6)[stade-1]; a, b = (MUR+6*mer, W-(148 if mer else MUR)); l = (b-a)/n; return dict(W=W, H=248, porte=(D['escalier']-17, D['escalier']+17), chambres=[(round(a+l*k), round(a+l*(k+1))) for k in range(n)], P=D['P'], mer=mer)
@functools.lru_cache(None)
def haut(stade=1, pays='plaines'):
    D = plan_haut(stade, pays); W, P, mer = D['W'], D['P'], D['mer']; C = D['chambres']; R = lambda L: M.renforce(L, stade); f = [a for a in range(69, W-150, 58) if any(p+30 < a < q-14 for p, q in C)] if mer else [round((a+b)/2)+16 for a, b in C]
    S = V.salle_ou_navire([(1, 1)] if mer else (), W=W, H=D['H'], porte=D['porte'], fenetres=f, poteaux=[11]+[a for a, _ in C[1:]]+[W-11], feux=[], tissu=P['tissu'], accent=P['accent'], stade=stade)
    for k, (a, b) in enumerate(C):
        S.pose(132, M.lit(a+24, 132, (P['tissu'], FONCE, CUIR)[k % 3], w=28, occupe=k in DORT)); S.pose(FOND+15+3*mer, M.chevet(a+49, FOND+15+3*mer)); S.pose(FOND+20+3*mer, R(M.coffre(b-(26 if b-a > 90 else 24), FOND+20+3*mer))) if b-a > 86 else None
        if k: S.pose(162, M.cloison(a, FOND+2+4*mer, 162))
        S.pose(162, M.cloison_face(a+(2 if k else 0), a+l_(a, b), 162)); S.pose(162, M.cloison(b, FOND+6, 162)) if k == len(C)-1 and mer else None
        S.peint(lambda im, sol, x=(a+l_(a, b)+b)/2: M.tapis_rond(im, sol, round(x), 134, r=15))
    x0 = D['porte'][0]; [S.pose(226, L) for L in (M.banc(44, 92, 226), M.banc(150, 198, 226)) if x0 > 210]; S.descente(); return S
l_ = lambda a, b: round((b-a)*.56); DORT = (1, 4)
def etage(t, stade=1, pays='plaines'):
    D = plan_haut(stade, pays); L = []
    for k in DORT:
        if k < len(D['chambres']): a, _ = D['chambres'][k]; i = D['P']['clients'][3+k]; L.append((132.1, lambda im, a=a, i=i: G.dort(im, a+24, 132, (*metier(i), i))))
    return haut(stade, pays).image(L)
CLIENTS = (0, 2, 5, 9, 11, 12, 15, 18, 21, 23, 26, 28)      # les places prises ; les autres restent libres
def image(t, stade=1, pays='plaines', cote=None):
    D = plan(stade, pays); L = [(y, lambda im, a=(x, y, qui, dec), g=g: etape(im, a[0], a[1], a[2], 3-g % 3, (t+a[3]) % L_, g)) for g, ((x, y), qui, dec) in enumerate(D['taverniers'])]
    for k, j in enumerate(CLIENTS):
        if j < len(D['places']): x, y, v, s, w = D['places'][j]; id_ = D['P']['clients'][k]; L += [(z, lambda im, a=(x, y, (*metier(id_), id_), v), d=k*37, p=p, s=s, sol=w-(23 if v == 'S' else 15): G.boire(im, *a, t+d, sol, s=s, partie=p)) for z, p in ((y+.5, 'corps'), (w+.6, 'chope'))]
    return piece(stade, pays, cote).image(L)
# ─── le geste ───
# la vue du corps, son pas, son avancée ; le maillet : la main qui le tient (x, hauteur), son angle ; l'autre main
POSES = {'repos': ('E', None, 0, (9, 11, 22.5), (-1, 11)), 'pose': ('E', 4, 2, (7, 10, 22.5), (20, 24)), 'prêt': ('E', None, 0, (11, 26, 22.5), (22, 25)), 'lève': ('E', None, -1, (10, 28, 0), (22, 25)), 'tape': ('E', 4, 2, (12, 23, 67.5), (22, 25)), 'rebond': ('E', None, 1, (11, 25, 45), (22, 25)),
         'élan': ('E', 0, -2, (9, 28, -22.5), (22, 25)), 'haut': ('SE', 0, -4, (6, 32, -45), (22, 25)), 'descend': ('E', None, 1, (12, 29, 22.5), (22, 25)), 'boum': ('E', 4, 4, (11, 22, 67.5), (15, 13)), 'recul': ('SE', None, -1, (-9, 10, -22.5), (16, 13)), 'attrape': ('SE', 0, -1, (-9, 10, -22.5), (16, 14)), 'montre': ('SE', None, -2, (-9, 10, -22.5), (16, 15)), 'range': ('E', None, -1, (9, 11, 22.5), (6, 11))}
SORT = (7, 7, 6, 6, 5, 5, 5)      # ce que la cannelle dépasse, coup après coup
def cannelle(im, x, y, n):
    """la cannelle de bois, plantée dans le bout du tonneau (x : le bout, elle en dépasse de n)"""
    d = ImageDraw.Draw(im); d.rectangle((x-n-1, y-2, x, y+2), fill=N); d.line((x-n, y-1, x, y-1), fill=CHENE[4]); d.line((x-n, y, x, y), fill=CHENE[3]); d.line((x-n, y+1, x, y+1), fill=CHENE[1]); n < 4 and (d.rectangle((x-3, y-5, x-1, y-2), fill=N), d.point((x-2, y-4), fill=OR[3]), d.point((x-2, y-3), fill=OR[2]))
def etape(im, X, Y, qui, niveau, t, g=0):
    """un tavernier à son poste (X, Y : ses pieds), à l'instant t de son travail"""
    nom, q, i, c = moment(t); vue, pas, d, (sx, sz, an), (ax, az) = POSES[nom]; x = X+d; me, ou, id_ = qui; P = O.dessin_main(O.main_de(me, ou, 0, id_)); loin = nom in ('recul', 'attrape', 'montre'); bx, by = X+30, Y-27; cx, cy = X+22, Y-14      # le bout du tonneau ; la chope sur la tablette
    main = lambda m: colle(im, round(x+m[0])-1, round(Y-m[1])-1, P); maillet = lambda: colle(im, x+sx-1, Y-sz-1, dessin('marteau', niveau, 1 if an >= 0 else -1, abs(an))); va = lambda p, q_, u, h: tuple(round(v) for v in arc(p, q_, u, h))
    im.alpha_composite(A.ombre(), (x-9, Y-2))
    if nom == 'haut' or loin: maillet(); main((sx, sz))
    if nom == 'repos': main((ax, az))
    im.alpha_composite(B.corps(me, ou, vue, pas, qui=id_), (x-16, Y-36))
    if 3 <= t < 9: colle(im, *va((X+10, Y-20), (cx, cy), (t-2)/6, 10), M.CHOPE_VIDE)
    elif 9 <= t < PART: colle(im, cx, cy, M.CHOPE if c >= 6 else M.CHOPE_VIDE)
    if 10 <= t < 14: u, v = va((X+16, Y-20), (bx, by), (t-9)/5, 6); cannelle(im, u, v, 7)
    elif 14 <= t < FINI: cannelle(im, bx, by, 2 if c >= 0 else SORT[min(6, max(0, q)+(i >= 3))] if t >= ARRIVE else 7)
    else: ImageDraw.Draw(im).rectangle((bx-1, by-1, bx, by+1), fill=FONCE[0])
    if 0 <= c < PART-FORT_-CHOC-1:      # la bière coule de la cannelle dans la chope ; elle déborde de mousse
        px = im.load(); [px.__setitem__((bx-6-i, by+3+j), M.BIERE[2 if i else 3 if (j+c) % 3 else 4]) for i in (0, 1) for j in range(cy-8-by-3)]
        eclats(im, cx-2, cy-8, Y-10, c-4, 8, .7, 40+g, [M.MOUSSE[4], M.MOUSSE[3], M.BIERE[3]])
    if nom in ('prêt', 'lève', 'tape', 'rebond', 'élan', 'haut', 'descend', 'boum', 'recul', 'pose'): main((ax, az))
    if not loin and nom != 'haut': maillet(); main((sx, sz))
    if nom == 'range': main((ax, az))
    for k in range(COUPS): eclats(im, bx-6, by, Y-10, t-(ARRIVE+len(TOC)*k+3), 2, .6, k+g*9, [CHENE[4], CHENE[3], CHENE[2]])
    if 0 <= c < 3: eclair(im, bx-3, by, c)
    if PART <= t < ATTRAPE: colle(im, *va((cx, cy), (X+12, Y-26), (t-PART+1)/VOL, 26), M.CHOPE)
    if loin and t >= ATTRAPE: colle(im, x+ax-3, Y-az+4, M.CHOPE); main((ax, az))
    if 0 <= t-ATTRAPE < 4: brille(im, x+ax-3, Y-az-7, t-ATTRAPE)
def cadre(k=0): (x, y), _, dec = plan(1)['taverniers'][k]; return lambda t: image((t-dec) % L_), x-26, y-74
def cycle(): planche('tavernier.png', [cadre(k) for k in (0, 1)], [('la chope vide', 6), ('la cannelle', 15), ('des petits coups', ARRIVE+len(TOC)*3+3), ('il prend son élan', FORT_+7), ('boum', FORT_+CHOC), ('ça coule', FORT_+CHOC+7), ('la chope', ATTRAPE+5)])
if __name__ == '__main__':
    if 'etage' in sys.argv: a = [etage(0, *q) for q in ((1, 'plaines'), (2, 'port'), (3, 'montagnes'))]; im = Image.new('RGBA', (max(q.width for q in a), sum(q.height+8 for q in a)-8)); [im.paste(q, (0, k*256)) for k, q in enumerate(a)]; im.resize((im.width*2, im.height*2), 0).save('art/patrons/taverne-etage.png')      # l'étage, dans les trois royaumes
    else: lance('tavernier', image, cycle, cadre, {'tavernier-montagnes': (2, 'montagnes'), 'tavernier-port': (2, 'port'), 'auberge': (2, 'hors'), 'tavernier-de-cote': (1, 'plaines', 'G')}, {'tavernier-nuit': (2, 'plaines'), 'tavernier-nuit-port': (2, 'port'), 'tavernier-nuit-montagnes': (2, 'montagnes')})
