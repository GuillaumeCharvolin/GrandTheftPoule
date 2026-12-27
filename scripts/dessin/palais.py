"""Les trois sièges du pouvoir (stade 3) : le château des plaines, la salle du trône des montagnes, creusée dans la roche, et le palais flottant du port, un grand navire.
Le même plan partout : le tapis du royaume mène de la porte au trône, sur son estrade, entre deux rangées de colonnes ; le nid de la poule d'or à côté ; à gauche le logis de la cour (des lits) ; à droite l'intendance (le comptoir) et, derrière sa grille, le trésor ; en bas les tables de la cour.
python3 palais.py -> chateau.gif (plaines), donjon.gif (montagnes), palais.gif (port)"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from salle import *
from volumes import ROUGE, BLEU, VIOLET, CYAN, BRIQUE
import gestes as G, navire as V, grotte as GR, taverne as TA
H_ = 420
PAYS = {'plaines': dict(tissu=VERT, accent=OR, roi='aldric_plainval', dort=(None, 'isaure_plainval', None, None, None, None), table=('beatrix_plainval', 'godefroy_briseserpolet', 'yolande_fierlance'), intendant='ermengarde_comptebien', gardes=('hugo_ferrand', 'agnes_rudebrise')),
        'montagnes': dict(tissu=ROUGE, accent=BLEU, roi='bohemond_rochefiere', dort=('tancrede_rochefiere', None, None, None, 'amaury_fortpaulx', None), table=('adelaide_rochefiere', 'hildegarde_roquebrune', 'bertrand_durecu', 'galeran_cretenoire'), intendant='gontran_sacdor', gardes=('odo_tranchemont', 'ida_roide')),
        'port': dict(tissu=VIOLET, accent=CYAN, roi='morgane_brisevague', dort=(None, None, None, 'nolwenn_brisevague', None, None), table=('loic_brisevague', 'armel_lamebleue'), intendant='salomon_ecu', gardes=('soazig_rivage', 'tanguy_recif'))}
@functools.lru_cache(None)
def plan(pays):
    mer = pays == 'port'; W = 656+140*mer; c = 312; return dict(W=W, c=c, mer=mer, roche=pays == 'montagnes', porte=(c-20, c+20), P=PAYS[pays], lits=[(30+8*mer+40*k+4*(pays == 'montagnes'), y) for y in (138, 226) for k in range(4)][:7], tresor=(c+126, W-MUR-4*(pays == 'montagnes') if not mer else W-150, 156), tables=[(70, 376), (170, 376), (c+142, 376), (c+242, 376)], colonnes=[(x, y) for y in (206, 300) for x in (c-58, c+58)])
@functools.lru_cache(None)
def piece(pays='plaines'):
    D = plan(pays); W, c, P, mer, roche = D['W'], D['c'], D['P'], D['mer'], D['roche']; T, A_ = P['tissu'], P['accent']; R = lambda L: M.renforce(L, 3); k_ = dict(tissu=T, accent=A_, stade=3); feux = [(x, y+6, 44) for x, y in ((c-58, 128), (c+58, 128))]
    S = GR.Grotte(W, H_, D['porte'], feux, ondule=6, sol_='dalles', **k_) if roche else V.Navire(W, H_, D['porte'], [69, 127, 185]+[c+150+58*k for k in range(0, 3, 2)], [], feux, T, A_, 3) if mer else Salle(W, H_, D['porte'], [50, 130, c+176, W-60], [11, c-108, c-58, c+58, c+118, W-11], feux, **k_)
    # le tapis, de la porte à l'estrade : la même étoffe que le paillasson, au ras du sol
    a, b = c-15, c+15; y1 = H_-11
    for q, (m, d, dt) in enumerate(((T, 0, -1), (A_, 2, 0), (T, 4, 0), )): S.L.append(pave(a+d, b-d, 140, y1, 0, .5+q*.2, m, 'uni' if q < 2 else 'laine', g=1, pied=0, dt=dt if q != 2 else (lambda X, Y: np.where((np.abs(X-c) < 1.2) & (np.floor(Y).astype(int) % 14 < 5), 2, 0))))
    # l'estrade, le trône, les bannières, le nid de la poule
    S.pose(138, M.estrade(c-44, c+44, FOND, 126, bois=mer)); S.pose(112, M.trone(c, 112, T, A_)); S.pose(119, M.nid(c+32, 119, T, z=8)); S.peint(lambda im, _: M.colle_(im, c+32, 119-8-34, M.POULE['nid']), 119.1)
    for x in (c-34, c+34): S.pose(0, M.banniere(x, FOND+(9 if mer else 5 if roche else 3), 57 if mer or roche else 51, T, A_, h=46 if mer or roche else 40))
    for x in (c-58, c+58): S.pose(134, M.brasero(x-(6 if x < c else -6), 134)); S.peint(lambda im, _, x=x-(6 if x < c else -6): M.braises(im, x-7, x+6, 134-31, 134-25), 134.1)
    for x, y in D['colonnes']: S.pose(y, V.mat(x, y, 3) if mer else M.colonne(x, y))
    # le logis de la cour, derrière sa cloison
    for k, (u, v) in enumerate(D['lits']): S.pose(v, M.lit(u, v, T if k % 2 else FONCE, w=28, occupe=k < 6 and bool(P['dort'][k])))
    x = c-112; g = M.groupe()
    for y0, y in ((FOND+4+6*(mer or roche), 150), (196, 240)): S.pose(y, [pave(x-3, x+1, y0, y, 0, 26, CHENE, axe='y', g=g), pave(x-4, x+2, y-5, y+1, 0, 30, FONCE, axe='z', g=g, dt=1), pave(x-4, x+2, y0-1, y0+4, 0, 30, FONCE, axe='z', g=g, dt=1)])
    # le trésor derrière sa grille ; l'intendance devant
    a, b, y = D['tresor']; z0 = FOND+6+4*(mer or roche)
    for q in ((a,) if not mer else (a, b)): [S.pose(e, M.barreaux_cote(q, y0, e)) for y0, e in ((z0, 116), (116, y-2))]
    S.pose(y, M.barreaux(a, b, y, porte=(a+20, a+48))); m = (a+b)//2+10; [S.pose(104+4*(mer or roche), M.coffre(m+k*36, 104+4*(mer or roche))) for k in (0, 1)]; S.pose(240, R(M.comptoir(m-54, m+54, 240, tissu=T, accent=A_)))
    # les tables de la cour
    for u, v in D['tables']: S.pose(v-26, R(M.banc(u-34, u+34, v-26))); S.pose(v, R(M.table(u-38, u+38, v, 20))); S.pose(v+14, R(M.banc(u-34, u+34, v+14)))
    if mer: S.pose(262, M.ancre(W-60, 262)); S.pose(296, M.glene(W-60, 296))
    S.tapis(); return S
def image(t, pays='plaines'):
    D = plan(pays); P, c = D['P'], D['c']; Q = lambda i: (*TA.metier(i), i); a, b, y = D['tresor']; m = (a+b)//2+10; L = [(113, lambda im: G.siege(im, c, 112-8+1, Q(P['roi'])))]
    def garde(im, x, y, i): im.alpha_composite(A.ombre(), (x-9, y-2)); im.alpha_composite(B.corps(*TA.metier(i), 'S', None, qui=i), (x-16, y-36))
    L += [(170, lambda im, x=x, i=i: garde(im, x, 170, i)) for x, i in zip((c-34, c+34), P['gardes'])]+[(220, lambda im: garde(im, m-6, 220, P['intendant']))]
    for (x, v), i in zip(D['lits'], P['dort']):
        if i: L.append((v+.1, lambda im, x=x, v=v, i=i: G.dort(im, x, v, Q(i))))
    pl = [(u+q, v+e, vue, s, v) for u, v in D['tables'] for q, e, vue, s in ((-17, -26, 'S', -1), (17, 14, 'N', 1), (17, -26, 'S', -1))]
    for k, i in enumerate(P['table']): x, w, vue, s, v = pl[(0, 1, 3, 6)[k]]; L += [(z, lambda im, i=i, x=x, w=w, vue=vue, s=s, v=v, p=p, k=k: (G.boire, G.manger)[k % 2](im, x, w, Q(i), vue, t+k*41, v-(23 if vue == 'S' else 15), s=s, partie=p)) for z, p in ((w+.5, 'corps'), (v+.6, 'chope'))]
    return piece(pays).image(L)
if __name__ == '__main__':
    v = sys.argv[1:]; grand = lambda a, k: a.resize((a.width*k, a.height*k), 0)
    if 'vue' in v: grand(image(int(v[2]), v[3]), 2).convert('RGB').save(v[1])
    else: [O.gif(n+'.gif', [grand(image(t, p), 2) for t in range(L_)], 50, 18) for n, p in (('chateau', 'plaines'), ('donjon', 'montagnes'), ('palais', 'port'))]
