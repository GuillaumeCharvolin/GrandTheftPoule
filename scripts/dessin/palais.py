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
def piece(pays='plaines', vide=False):
    D = plan(pays); W, c, P, mer, roche = D['W'], D['c'], D['P'], D['mer'], D['roche']; T, A_ = P['tissu'], P['accent']; R = lambda L: M.renforce(L, 3); k_ = dict(tissu=T, accent=A_, stade=3); feux = [(x, y+6, 44) for x, y in ((c-58, 128), (c+58, 128))]
    S = GR.Grotte(W, H_, D['porte'], feux, ondule=6, sol_='dalles', **k_) if roche else V.Navire(W, H_, D['porte'], [69, 127, 185]+[c+150+58*k for k in range(0, 3, 2)], [], feux, T, A_, 3) if mer else Salle(W, H_, D['porte'], [50, 130, c+176, W-60], [11, c-108, c-58, c+58, c+118, W-11], feux, **k_)
    # le tapis, de la porte à l'estrade : la même étoffe que le paillasson, au ras du sol
    a, b = c-15, c+15; y1 = H_-11
    for q, (m, d, dt) in enumerate(((T, 0, -1), (A_, 2, 0), (T, 4, 0), )): S.L.append(pave(a+d, b-d, 140, y1, 0, .5+q*.2, m, 'uni' if q < 2 else 'laine', g=1, pied=0, dt=dt if q != 2 else (lambda X, Y: np.where((np.abs(X-c) < 1.2) & (np.floor(Y).astype(int) % 14 < 5), 2, 0))))
    # l'estrade, le trône, les bannières, le nid de la poule
    S.pose(138, M.estrade(c-44, c+44, FOND, 126, bois=mer)); S.pose(112, M.trone(c, 112, T, A_)); S.pose(119, M.nid(c+32, 119, T, z=8)); vide or S.peint(lambda im, _: M.colle_(im, c+32, 119-8-34, M.POULE['nid']), 119.1)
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
# ─── l'adoubement ───
ADOUBE = 196
def adoubement(t, pays='plaines', qui='mahaut_tournevent'):
    """le roi descend de son trône ; l'épée touche une épaule, l'autre, la première encore, tout doux ; il la lève, boum ; l'autre se relève chevalier, et les gardes lèvent la leur"""
    import vie as VI
    D = plan(pays); P, c = D['P'], D['c']; va = lambda a, b: min(1, max(0, (t-a)/(b-a))); roi, lui = VI.Q(P['roi']), VI.Q(qui); L = []; Y, YR = 186, 162; BOUM = 134; k = t-BOUM; epee = lambda im, x, y, s, a, q: (M.colle_(im, x, y, O.dessin('épée', 3, s, a)), M.colle_(im, x, y, VI.main(q)))
    # le roi : assis, puis il descend les marches
    if t < 34: L.append((113, lambda im: G.siege(im, c, 105, roi)))
    else:
        u = va(38, 58); y = 113+(YR-113)*u; z = 8*(1-min(1, max(0, (y-122)/16))); L.append((y+.1, lambda im, y=y, z=z, u=u: (VI.ombre(im, c, round(y-z)), im.alpha_composite(VI.corps(roi, 'S', ((t//2) % 8) if 0 < u < 1 else None), (c-16, round(y-z)-36)))))
    # celui qu'on adoube : il monte le tapis, met genou en terre
    a = va(0, 34); y = 262-(262-Y)*a; b = 0 if t < 38 else min(7, (t-38)*2) if k < 8 else max(0, 7-(k-8)*2); vue = 'N' if k < 16 else 'O' if k < 19 else 'S'
    L.append((Y if a == 1 else y, lambda im: VI.pose_(im, c, round(y), lui, vue, (t//2) % 8 if 0 < a < 1 else None, b)))
    # l'épée du roi : (la main : de côté, hauteur ; le côté de la lame ; son angle)
    C = [(62, (-9, 13, -1, 22)), (68, (-9, 16, -1, 90)), (72, (-10, 14, -1, 157.5)), (75, (-10, 8, -1, 180)), (84, (-10, 13, -1, 157.5)), (87, (-7, 11, 1, 90)), (91, (9, 14, 1, 157.5)), (94, (9, 8, 1, 180)), (103, (9, 13, 1, 157.5)), (106, (-7, 11, 1, 90)), (110, (-10, 14, -1, 157.5)), (113, (-10, 8, -1, 180)), (123, (-10, 13, -1, 157.5)), (126, (-11, 16, -1, 90)), (129, (-11, 22, -1, 22.5)), (BOUM, (-10, 29, -1, 0)), (148, (-10, 20, -1, 0)), (150, (-9, 13, -1, 22.5))]
    n = [q for v, q in C if t >= v]
    if n and t < 154: d, h, s, g = n[-1]; L.append((Y+.5, lambda im, d=d, h=h, s=s, g=g: epee(im, c+d, YR-h, s, g, roi)))
    for v, x in ((76, -8), (95, 8), (114, -8)): 0 <= t-v < 3 and L.append((Y+1, lambda im, x=x, v=v: brille(im, c+x, Y-19, t-v)))
    0 <= k < 4 and L.append((Y+1, lambda im: eclair(im, c-10, YR-48, k)))
    if k >= 24:      # chevalier : il lève son épée, face à nous, et les gardes avec lui
        h, g = ((16, 22.5), (22, 0), (29, 0))[min(2, (k-24)//2)] if k < 50 else (13, 22.5); L.append((Y+2, lambda im, h=h, g=g: epee(im, c-10, Y-h, -1, g, lui))); 28 <= k < 32 and L.append((Y+3, lambda im: eclair(im, c-10, Y-48, k-28)))
    for x, i in zip((c-34, c+34), P['gardes']):
        q = VI.Q(i); L.append((170, lambda im, x=x, q=q: VI.pose_(im, x, 170, q, 'S'))); m = k-28-(x > c)*2
        if m >= 0: h, g = ((16, 22.5), (22, 0), (29, 0))[min(2, m//2)] if k < 50 else (13, 22.5); L.append((170.5, lambda im, x=x, q=q, h=h, g=g: epee(im, x-10, 170-h, -1, g, q)))
    return piece(pays).image(L).crop((c-112, 6, c+112, 252))
# ─── rendre la poule ───
RETOUR = 214
def retour(t, pays='plaines', qui='jehanne_labeche'):
    """le nid du trône est vide ; quelqu'un remonte le tapis, la poule d'or sous le bras ; il la lève, elle se débat, trois fois, et boum, elle s'envole jusqu'à son nid ; le roi lui donne sa récompense, il la brandit, les gardes lèvent leur épée"""
    import vie as VI
    D = plan(pays); P, c = D['P'], D['c']; va = lambda a, b: min(1, max(0, (t-a)/(b-a))); roi, lui = VI.Q(P['roi']), VI.Q(qui); L = []; Y, YR = 194, 160; BOUM = 92; k = t-BOUM; NID = (c+32, 119-8-34); pied = lambda y: 8*(1-min(1, max(0, (y-122)/16)))
    main_, poule_ = VI.main(lui), M.POULE['nid']; ret = lambda o: {(-i, j): q for (i, j), q in o.items()}
    # le roi : assis ; il la voit, se lève d'un bond ; plus tard il descend, la bourse à la main
    if t < 30: L.append((113, lambda im: G.siege(im, c, 105, roi)))
    else:
        u = va(116, 134); y = 113+(YR-113)*u; z = pied(y)+(4, 6, 6, 4, 2)[t-30]*(t < 35) if t < 35 else pied(y)+(4, 6, 4)[(k-14)//2]*(14 <= k < 20) if 14 <= k < 20 else pied(y)
        L.append((y+.1, lambda im, y=y, z=z, u=u: (VI.ombre(im, c, round(y-pied(y))), im.alpha_composite(VI.corps(roi, 'S', ((t//2) % 8) if 0 < u < 1 else None), (c-16, round(y-z)-36)))))
        don = 140 <= t < 160; m = va(136, 142)-va(162, 168)
        if t >= 134 and m > 0: L.append((YR+.5, lambda im, m=m: (don and M.colle_(im, c-9, YR-5+round(5*m), VI.BOURSE), M.colle_(im, c-9, YR-11+round(5*m), VI.main(roi)))))
    if 26 <= t < 40: L.append((400, lambda im: M.colle_(im, c, 113-8-42-(2 if t < 29 else 0), M.SURSAUT)))
    # celui qui la rapporte
    a = va(0, 50); y = 300-(300-Y)*a; saut = (0, 3, 5, 5, 3, 0)[(t-176) % 12] if 176 <= t < 200 and (t-176) % 12 < 6 else 0; vue = 'N' if t < 170 else 'S'; pas = (t//2) % 8 if 0 < a < 1 else 0 if saut else None
    L.append((y, lambda im: (VI.ombre(im, c, round(y)), im.alpha_composite(VI.corps(lui, vue, pas), (c-16, round(y)-36-saut)))))
    # la poule : sous le bras, puis levée à bout de bras ; de petites secousses ; elle s'envole
    if k < 0:
        h = round(9+17*va(54, 60)); e = max((q for q in (62, 72, 82) if t >= q), default=99); d = (0, 2, -1, 1, 0)[t-e] if 0 <= t-e < 5 else 0; b = ((t//3) % 2) if a < 1 else 0; X = c+12 if h < 20 else c+8
        L.append((y-.5 if h < 20 else y-.4, lambda im: (M.colle_(im, X+d, round(y)-h+b, poule_), M.colle_(im, X-3+d, round(y)-h+1+b, main_)))); [L.append((400, lambda im, q=q: VI.plumes(im, c+10, Y-h-6, t-q, q))) for q in (62, 72, 82)]
    elif k < 16:
        u = k/16; X, V = c+8+(NID[0]-c-8)*u, (Y-26)+(NID[1]-Y+26)*u-26*4*u*(1-u)*.55; L.append((400, lambda im: M.colle_(im, round(X), round(V), M.POULE['pas' if (k//2) % 2 else 'debout'])))
    else: L.append((119.2, lambda im: M.colle_(im, NID[0], NID[1]-(0, 3, 4, 2, 0, 1, 0)[min(6, k-16)], poule_)))
    0 <= k < 30 and L.append((401, lambda im: VI.plumes(im, c+10, Y-34, k, 7))); 16 <= k < 46 and L.append((401, lambda im: VI.plumes(im, NID[0], NID[1]-4, k-16, 9))); 0 <= k < 4 and L.append((402, lambda im: eclair(im, c+8, Y-40, k))); 20 <= k < 24 and L.append((402, lambda im: brille(im, NID[0]+5, NID[1]-8, k-20)))
    # la récompense : prise, brandie
    if t >= 156:
        n = va(156, 162)-va(168, 172); h = 28 if 176 <= t < 200 else 12; X_ = c-10; L.append((Y-.5 if t < 170 else Y+.5, lambda im: ((t >= 160) and M.colle_(im, X_, Y-h-round(8*n)+(6 if h == 12 else 1)-saut, VI.BOURSE), M.colle_(im, X_, Y-h-round(8*n)-saut, main_)))); 176 <= t < 180 and L.append((402, lambda im: eclair(im, X_, Y-42, t-176)))
    for x, i in zip((c-34, c+34), P['gardes']):
        q = VI.Q(i); L.append((170, lambda im, x=x, q=q: VI.pose_(im, x, 170, q, 'S'))); m = t-178-(x > c)*2
        if m >= 0: h, g = ((16, 22.5), (22, 0), (29, 0))[min(2, m//2)] if t < 202 else (13, 22.5); L.append((170.5, lambda im, x=x, q=q, h=h, g=g: (M.colle_(im, x-10, 170-h, O.dessin('épée', 3, -1, g)), M.colle_(im, x-10, 170-h, VI.main(q)))))
    return piece(pays, True).image(L).crop((c-112, 6, c+112, 252))
if __name__ == '__main__':
    v = sys.argv[1:]; grand = lambda a, k: a.resize((a.width*k, a.height*k), 0)
    if 'adoube' in v or 'poule' in v:
        f, n, d = (adoubement, 'adoubement', ADOUBE) if 'adoube' in v else (retour, 'poule-rendue', RETOUR)
        if len(v) > 1: I = [f(int(t)) for t in v[2].split(',')]; W = Image.new('RGB', (I[0].width*2*4, I[0].height*2*((len(I)+3)//4))); [W.paste(grand(a, 2).convert('RGB'), (k % 4*a.width*2, k//4*a.height*2)) for k, a in enumerate(I)]; W.save(v[1])
        else: O.gif(n+'.gif', [grand(f(t), 3) for t in range(d)], 50)
    elif 'vue' in v: grand(image(int(v[2]), v[3]), 2).convert('RGB').save(v[1])
    else: [O.gif(n+'.gif', [grand(image(t, p), 2) for t in range(L_)], 50, 18) for n, p in (('chateau', 'plaines'), ('donjon', 'montagnes'), ('palais', 'port'))]
