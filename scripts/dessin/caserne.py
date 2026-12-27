"""La caserne et son cachot, dans les trois royaumes (la capitainerie du port est un navire). Le plan est celui du jeu (`src/sim/caserne.ts`) : la cellule à barreaux au fond à droite, les couchettes au fond à gauche, l'armurerie contre le mur de gauche, le capitaine et le coffre des saisies à droite, un passage libre depuis la porte.
Son geste à elle : dormir (`gestes.dort`) ; les gardes de repos boivent à table. python3 caserne.py -> caserne.gif (plaines), caserne-montagnes.gif, caserne-port.gif, en pierre (stade 2)"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from volumes import ROUGE, BLEU, VIOLET, CYAN, BRIQUE
import gestes as G, navire as V, taverne as TA
H_ = 352
PAYS = {'plaines': dict(tissu=VERT, accent=OR, capitaine='aymeric_hautepierre', lits=('hugo_ferrand', None, 'agnes_rudebrise', None, 'thibaut_lagrille', 'mahaut_tournevent', 'gautier_roussel', None, None, 'martin_courtepaille'), table=('roland_grosbras', 'josselin_piedferme', 'helene_lafronde'), pris=('ida_roide', 'benoit_tanche')),
        'montagnes': dict(tissu=ROUGE, accent=BLEU, capitaine='brunehaut_poingdacier', lits=('odo_tranchemont', 'raimbaut_gardebois', None, 'ida_roide', None, None, 'clotilde_hallebarde', 'foulque_machefer', 'garnier_creneau', None), table=('jordane_herse', 'lothaire_rempart', 'ogier_petitcasque'), pris=('frida_rocaille', 'agnes_rudebrise')),
        'port': dict(tissu=VIOLET, accent=CYAN, capitaine='erwan_tempete', lits=('soazig_rivage', None, None, 'gwenael_ancre', None, None, 'tanguy_recif', None, None, None), table=('maela_hune', 'riwal_cordage', 'malo_mousse'), pris=('gaston_brochet', 'odo_tranchemont'))}
@functools.lru_cache(None)
def plan(stade, pays='plaines'):
    e = 116*(stade-1); mer = pays == 'port'; W = 480+e+124*mer; n = 5+2*(stade == 3); pas = 32 if stade == 1 else 38; lits = [(24+4*mer+pas*k, y) for y in (126+4*mer, 212+4*mer) for k in range(n)]; feu = pas*n+(48 if stade == 1 else 62); b = W-MUR if not mer else W-138; a = feu+(44 if stade == 1 else 62)
    return dict(W=W, porte=(220, 260), lits=lits, feu=(feu, 106), cellule=(a, b, 208), table=(130, 298), tables=((130, 298),)+((404, 298),)*(stade == 3), P=PAYS[pays], mer=mer, bout=W-MUR if not mer else W-112)
@functools.lru_cache(None)
def piece(stade=2, pays='plaines'):
    D = plan(stade, pays); W, P, mer = D['W'], D['P'], D['mer']; R = lambda L: M.renforce(L, stade); x, y = D['feu']; a, b, c = D['cellule']; fen = [] if not mer else [(69+116*k) for k in range(8) if 40 < 69+116*k < x-40 or a+20 < 69+116*k < b]; pot = [11, x-52, a-11, W-11] if not mer else [98]
    S = V.salle_ou_navire([(a-30, 262)]*mer, W=W, H=H_, porte=D['porte'], fenetres=fen, poteaux=pot, feux=[(x, y, 60)], tissu=P['tissu'], accent=P['accent'], stade=stade, roche=4*(pays == 'montagnes'))
    if pays == 'montagnes' and stade < 3: [S.pose(0, M.pilier(q, FOND)) for q in pot]
    # les couchettes, en deux rangées ; qui dort fait une bosse
    for k, (u, v) in enumerate(D['lits']): S.pose(v, M.lit(u, v, (CUIR, FONCE)[k % 2], occupe=k < 10 and bool(P['lits'][k])))
    # le feu, les armoiries
    if mer: S.pose(y, M.poele(x, y)); S.peint(lambda im, _: M.braises(im, x-9, x+8, y-14, y-8))
    else:
        if stade < 3: S.dalles(x-42, x+42, FOND, y+4)
        S.pose(y, M.cheminee(x, y, PIERRE if pays == 'montagnes' else BRIQUE)); S.peint(lambda im, _: M.braises(im, x-17, x+16, y-12, y-6))
    for q in ([round(D['feu'][0]/2-22)] if not mer else [127]): S.pose(0, M.armoiries(q, FOND+(4 if mer else 0), 38, P['tissu'], P['accent']))
    if not mer: S.pose(0, M.fenetre((a+b)//2+34, FOND, 27, 22, 20, stade=3))
    # la cellule commune : dallée, un banc contre le mur, deux paillasses, sa grille et sa porte
    if stade < 3 or mer: S.dalles(a+1, b, FOND+4*mer, c)
    S.pose(90+6*mer, R(M.banc(a+22, a+82, 90+6*mer))); [S.pose(150+4*mer, M.paillasse(u, 150+4*mer)) for u in (b-16-6*mer, b-46-6*mer)]
    S.pose(FOND+6, []); [S.pose(z, M.barreaux_cote(q, y0, z)) for q in ((a,) if not mer else (a, b)) for y0, z in ((FOND+4+4*mer+0*(q == b), 120), (120, 164), (164, c-2))]; S.pose(c, M.barreaux(a, b, c, porte=(a+26, a+54)))
    # la table de ceux qui ne dorment pas ; l'armurerie à gauche ; le capitaine, les saisies
    for u, v in D['tables']: S.pose(v-26, R(M.banc(u-24, u+24, v-26))); S.pose(v, R(M.table(u-27, u+27, v, 20))); S.pose(v+14, R(M.banc(u-24, u+24, v+14)))
    S.pose(262, R(M.coffre(30+4*mer, 262))); S.peint(lambda im, _: pose_ombre(im, 30+4*mer, 306, M.mannequin(M.ACIER_), 18), 306); z = D['bout']; S.pose(326-8*mer, R(M.comptoir(z-134, z, 326-8*mer, tissu=P['tissu'], accent=P['accent']))); S.pose(295-8*mer, R(M.coffre(z-18-10*mer, 295-8*mer)))
    if mer: S.pose(226, M.ancre(W-56, 226)); S.pose(258, M.glene(W-54, 258))
    [S.pose(0, M.lanterne(q, FOND+3+2*(stade == 3 or pays == 'montagnes')+3*mer, 30+6*(pays == 'montagnes')+4*mer)) for q in (pot[1:-1] if not mer else [214])]
    S.tapis(); return S
def image(t, stade=2, pays='plaines'):
    D = plan(stade, pays); P = D['P']; L = []; Q = lambda i: (*TA.metier(i), i); (u, v), (a, b, c), z = D['table'], D['cellule'], D['bout']; mer = D['mer']
    for (x, y), i in zip(D['lits'], P['lits']):
        if i: L.append((y+.1, lambda im, x=x, y=y, i=i: G.dort(im, x, y, Q(i))))
    for k, (dx, dy, vue, s) in enumerate(((-13, -26, 'S', -1), (13, -26, 'S', -1), (13, 14, 'N', 1))):
        i = P['table'][k]; L += [(w, lambda im, i=i, dx=dx, dy=dy, vue=vue, s=s, p=p, k=k: G.boire(im, u+dx, v+dy, Q(i), vue, t+k*47, v-(23 if vue == 'S' else 15), s=s, partie=p)) for w, p in ((v+dy+.5, 'corps'), (v+.6, 'chope'))]
    debout_ = lambda im, x, y, i, vue='S': (im.alpha_composite(A.ombre(), (x-9, y-2)), im.alpha_composite(B.corps(*TA.metier(i), vue, None, qui=i), (x-16, y-36)))
    L += [(90+6*mer+.5, lambda im: G.assis(im, a+38, 90+6*mer, Q(P['pris'][0]))), (157, lambda im: debout_(im, a+100, 157, P['pris'][1], 'SO')), (306-8*mer, lambda im: debout_(im, z-78, 306-8*mer, P['capitaine']))]
    return piece(stade, pays).image(L)
if __name__ == '__main__': lance('caserne', lambda t, e=2, p='plaines': image(t, e, p), lambda: None, None, {'caserne-montagnes': (2, 'montagnes'), 'caserne-port': (2, 'port')}, {'caserne-nuit': (3,)})
