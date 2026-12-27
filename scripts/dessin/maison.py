"""Les maisons, dans les trois royaumes et aux trois stades : une travée de plus à chaque stade, donc un lit et une table de plus. Des lits le long du mur du fond, le feu, le vaisselier, le coffre de la maison, la table où l'on mange.
Ce qui dit le royaume : plaines, une couronne d'épis et une cheminée de briques ; montagnes, la cheminée de pierre, les poteaux sur leur pierre, une peau de mouton devant le feu ; port, le poêle et un filet au mur (ces maisons-là sont à terre).
Les gestes : manger (`gestes.manger`), dormir. python3 maison.py -> maison.gif, -2, -3 (plaines), maison-montagnes.gif (stade 2), maison-port.gif (stade 2)"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from volumes import ROUGE, BLEU, VIOLET, CYAN, BRIQUE
import salle, gestes as G, moulin as MO_, taverne as TA
H_, HL = 288, 238
PAYS = {'plaines': dict(tissu=VERT, accent=OR, gens={1: ('odon_farinier',), 2: ('raoul_gerbier', 'berthe_gerbier'), 3: ('gervais_labeche', 'jehanne_labeche', 'colin_labeche', 'margot_labeche')}),
        'montagnes': dict(tissu=ROUGE, accent=BLEU, gens={1: ('evrard_rabot',), 2: ('hugues_caillou', 'pernelle_caillou'), 3: ('garin_houlette', 'rolande_houlette', 'bertin_houlette')}),
        'port': dict(tissu=VIOLET, accent=CYAN, gens={1: ('rozenn_goemon',), 2: ('tugdual_serpolet', 'gwenola_serpolet'), 3: ('yannick_maree', 'katell_maree', 'loiza_maree')})}
@functools.lru_cache(None)
def plan(stade, pays='plaines'):
    n = 1+stade; W = 248+84*(stade-1)+16*(stade > 1); f = 44*n-2+48; return dict(W=W, lits=[(26+42*k, 128) for k in range(n)], feu=(f, 104), vaisselier=f+66 if stade > 1 else W-34, coffre=(W-26, 100) if stade > 1 else (24, 178), porte=(W-88, W-48), tables=[(66, 232)]+[(174, 232)]*(stade == 3), P=PAYS[pays])
@functools.lru_cache(None)
def piece(stade=1, pays='plaines'):
    D = plan(stade, pays); W, P = D['W'], D['P']; x, y = D['feu']; R = lambda L: M.renforce(L, stade); n = len(D['lits']); mont = pays == 'montagnes'; pot = [11, x-46]+([D['vaisselier']+30, W-11] if stade > 1 else [W-11]); fen = ([47] if stade == 1 else [47, 47+84] if stade == 3 else [47])+([W-45] if stade > 1 else []); S = Salle(W, H_, D['porte'], fen, pot, [(x, y, 54)], P['tissu'], P['accent'], stade, roche=3*mont)
    if mont and stade < 3: [S.pose(0, M.pilier(q, FOND)) for q in pot]
    for k, (u, v) in enumerate(D['lits']): S.pose(v, M.lit(u, v, (CUIR, FONCE)[k % 2], occupe=k in dormeurs(stade, pays)))
    if stade < 3: S.dalles(x-40, x+40, FOND, y+4)
    if pays == 'port': S.pose(y, M.poele(x, y)); S.peint(lambda im, _: M.braises(im, x-9, x+8, y-14, y-8))
    else: S.pose(y, M.cheminee(x, y, PIERRE if mont else BRIQUE)); S.peint(lambda im, _: M.braises(im, x-17, x+16, y-12, y-6))
    S.pose(FOND+15, R(M.vaisselier(D['vaisselier'], FOND+15, 46 if stade > 1 else 42))); u, v = D['coffre']; S.pose(v, R(M.coffre(u, v)))
    if stade > 1 or pays != 'port': S.pose(0, M.lanterne(pot[-2] if stade > 1 else x-46, FOND+3+2*(mont or stade == 3), 30+6*mont+(stade == 3)))
    # ce qui dit le royaume
    if pays == 'plaines': S.peint(lambda im, _: M.couronne(im, 89 if stade > 1 else 182, FOND-(38 if stade > 1 else 30)), 1)
    if pays == 'port': S.peint(lambda im, _: M.filet(im, 66, 112, FOND-54), 1)
    if mont: S.peint(lambda im, sol: M.toison(im, sol, x, y+26))
    else: S.peint(lambda im, sol: M.tapis_rond(im, sol, x, y+30, r=28))
    for q in ((x+46,) if stade == 1 else (x-44, x+46)): S.pose(146, M.tabouret(q, 146))
    for u, v in D['tables']: S.pose(v-26, R(M.banc(u-24, u+24, v-26))); S.pose(v, R(M.table(u-27, u+27, v, 20))); S.pose(v+14, R(M.banc(u-24, u+24, v+14)))
    S.pose(168, M.tonneau(W-20, 168)); S.peint(lambda im, _: pose_ombre(im, W-22, 190, M.SAC, 20), 190); S.tapis(); return S
@functools.lru_cache(None)
def plan_long(stade, pays='plaines', cote='D'):
    """tout en long : on entre par le bout ; de la porte vers le fond, on mange, on se chauffe, on dort. cote : le bout où est la porte"""
    n = 1+stade; f = 44*n+46; W = f+64+52+42; X = (lambda x: x) if cote == 'D' else (lambda x: W-x); return dict(W=W, X=X, lits=[(X(26+42*k), 128) for k in range(n)], feu=(X(f), 104), vaisselier=X(f+66), coffre=(X(f+116), 100), porte=(cote, 142, 188), tables=[(X(60), 200)]+[(X(166), 200)]*(stade == 3), P=PAYS[pays])
@functools.lru_cache(None)
def piece_longue(stade=1, pays='plaines', cote='D'):
    D = plan_long(stade, pays, cote); W, P, X = D['W'], D['P'], D['X']; x, y = D['feu']; R = lambda L: M.renforce(L, stade); n = len(D['lits']); mont = pays == 'montagnes'; pot = sorted([11, W-11, X(44*n-1), X(44*n+142)]); fen = [X(47)]+[X(47+84)]*(stade == 3)+[D['coffre'][0]]; S = Salle(W, HL, (W, W), fen, pot, [(x, y, 54)], P['tissu'], P['accent'], stade, cote=D['porte'], roche=9*mont)
    if mont and stade < 3: [S.pose(0, M.pilier(q, FOND)) for q in pot]
    for k, (u, v) in enumerate(D['lits']): S.pose(v, M.lit(u, v, (CUIR, FONCE)[k % 2], occupe=k in dormeurs(stade, pays)))
    if stade < 3: S.dalles(x-40, x+40, FOND, y+4)
    if pays == 'port': S.pose(y, M.poele(x, y)); S.peint(lambda im, _: M.braises(im, x-9, x+8, y-14, y-8))
    else: S.pose(y, M.cheminee(x, y, PIERRE if mont else BRIQUE)); S.peint(lambda im, _: M.braises(im, x-17, x+16, y-12, y-6))
    S.pose(FOND+15, R(M.vaisselier(D['vaisselier'], FOND+15, 46))); u, v = D['coffre']; S.pose(v, R(M.coffre(u, v))); S.pose(0, M.lanterne(X(44*n+142), FOND+3+2*(mont or stade == 3), 30+6*mont+(stade == 3)))
    if pays == 'plaines': S.peint(lambda im, _: M.couronne(im, X(89), FOND-38), 1)
    if pays == 'port': S.peint(lambda im, _: M.filet(im, min(X(66), X(112)), max(X(66), X(112)), FOND-54), 1)
    if mont: S.peint(lambda im, sol: M.toison(im, sol, x, y+26))
    else: S.peint(lambda im, sol: M.tapis_rond(im, sol, x, y+30, r=28))
    for q in (x-44, x+46): S.pose(146, M.tabouret(q, 146))
    for u, v in D['tables']: S.pose(v-26, R(M.banc(u-24, u+24, v-26))); S.pose(v, R(M.table(u-27, u+27, v, 20))); S.pose(v+14, R(M.banc(u-24, u+24, v+14)))
    S.pose(231, M.tonneau(D['vaisselier'], 231)); S.peint(lambda im, _: pose_ombre(im, D['vaisselier']+24, 232, M.SAC, 20), 232); S.tapis(); return S
def dormeurs(stade, pays='plaines'): return tuple(range(len(PAYS[pays]['gens'][stade]))) if salle.NUIT else (1,) if stade > 1 else ()      # la nuit, toute la maisonnée dort
def image(t, stade=1, pays='plaines', cote=None):
    D = plan_long(stade, pays, cote) if cote else plan(stade, pays); L = []; g = list(D['P']['gens'][stade]); Q = lambda i: (*TA.metier(i), i)
    for k in dormeurs(stade, pays): x, y = D['lits'][k]; L.append((y+.1, lambda im, x=x, y=y, i=g.pop(0): G.dort(im, x, y, Q(i))))
    P = [(u+a, v+b, vue, s, v) for u, v in D['tables'] for a, b, vue, s in ((-13, -26, 'S', -1), (13, 14, 'N', 1), (13, -26, 'S', -1))]
    for k, i in enumerate(g): x, y, vue, s, v = P[(0, 1, 3)[k]]; L += [(w, lambda im, i=i, x=x, y=y, vue=vue, s=s, v=v, p=p, k=k: (G.manger, G.manger, G.boire)[k](im, x, y, Q(i), vue, t+k*52, v-(23 if vue == 'S' else 15), s=s, partie=p)) for w, p in ((y+.5, 'corps'), (v+.6, 'chope'))]
    return (piece_longue(stade, pays, cote) if cote else piece(stade, pays)).image(L)
if __name__ == '__main__': lance('maison', image, lambda: None, None, {'maison-montagnes': (2, 'montagnes'), 'maison-port': (2, 'port'), 'maison-longue': (1, 'plaines', 'D'), 'maison-longue-2': (2, 'montagnes', 'G'), 'maison-longue-3': (3, 'port', 'D')}, {'maison-nuit': (3,), 'maison-nuit-port': (3, 'port')})
