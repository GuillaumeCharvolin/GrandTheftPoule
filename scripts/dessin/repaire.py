"""Les repaires des trois bandes : là où dort le chef, avec le butin. Rien d'un royaume : de la terre battue, des paillasses, un feu par terre.
Chaque bande a sa forme : la forêt noire, une longue cabane de rondins où l'on entre par la droite ; le petit massif, une caverne où l'on entre par la gauche ; le lac du volcan, un vieux bateau. Et la tente, la même pour tous.
Ce qu'elles ont toutes : la cible où l'on lance le couteau, la table et sa carte de l'île (les coups se préparent là), les coffres du butin.
python3 repaire.py -> repaire-foret.gif, repaire-massif.gif, repaire-lac.gif, tente.png"""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
from salle import *
import dehors as DH, gestes as G, navire as V, grotte as GR, taverne as TA
BRUN = gam('2a1c10 5a4024 8a6a3c b8945c e0c48c')
BANDES = {'foret': dict(W=470, H=208, chef='renaud_brisebois', gens=('mordrec_sombrelame', 'bertrade_houx', 'fulk_ronce', 'odilon_fourre')),
          'massif': dict(W=400, H=256, chef='gondebaud_peage', gens=('frida_rocaille', 'hagen_corniche', 'sigebert_eboulis', 'wala_crevasse')),
          'lac': dict(W=470, H=232, chef='ursule_carpe', gens=('benoit_tanche', 'gaston_brochet', 'leon_perche', 'rosalie_ablette'))}
def plan(b):
    D = dict(BANDES[b]); W, H = D['W'], D['H']
    D.update(dict(foret=dict(lit=(34, 130), coffres=[(76, 98), (112, 98)], feu=(246, 146), table=(150, 172), cible=(330, 34), paillasses=[(349, 122), (386, 122), (423, 122)], assis=[(212, 132, 'E'), (282, 146, 'O')]),
        massif=dict(lit=(338, 152), coffres=[(262, 102), (298, 100)], feu=(170, 178), table=(290, 216), cible=(166, 38), paillasses=[(54, 128), (92, 124), (130, 126)], assis=[(134, 166, 'E'), (208, 180, 'O')]),
        lac=dict(lit=(40, 136), coffres=[(84, 104), (120, 104)], feu=(232, 104), table=(232, 188), cible=(296, 34), paillasses=[(78, 206), (115, 206), (152, 206)], assis=[]))[b]); return D
@functools.lru_cache(None)
def piece(b):
    D = plan(b); W, H = D['W'], D['H']; x, y = D['feu']; k_ = dict(feux=[(x, y, 62)], tissu=BRUN, accent=CUIR)
    if b == 'foret': S = Salle(W, H, (W, W), [], [11, 196, 300, W-11], stade=0, cote=('D', 142, 184), **k_)
    elif b == 'massif': S = GR.Grotte(W, H, (0, 0), ondule=13, cote=('G', 156, 200), graine=8, **k_)
    else: S = V.Navire(W, H, (330, 366), [69, 185], [(296, 176)], k_['feux'], BRUN, CUIR, 1)
    u, v = D['lit']; S.pose(v, M.lit(u, v, BRUN, w=30)); S.peint(lambda im, _, u=u, v=v: M.tisse(im, u, v, *DH.COUVERTURES['rouge'], 30), v+.1)
    for k, (u, v) in enumerate(D['coffres']): S.pose(v, M.coffre(u, v, ouvert=k)); S.peint(lambda im, _, u=u, v=v: M.colle_(im, u, v-13, M.PIECES_OR), v+.1) if k else None
    for u, v in D['paillasses']: DH.pose_en(S, DH.couchette(('rouge', 'verte', 'grise')[(u//7+v) % 3], 36), u, v)
    if b == 'lac': S.pose(y, M.poele(x, y)); S.peint(lambda im, _: M.braises(im, x-9, x+8, y-14, y-8)); S.pose(150, M.ancre(W-66, 150)); S.pose(180, M.glene(W-66, 180)); S.peint(lambda im, _: M.filet(im, 100, 160, 22), 1)
    else: S.peint(lambda im, sol: M.feu(im, x, y, sol), y)
    # la cible au mur, trois couteaux dedans
    u, v = D['cible']; S.pose(0, M.cible(u, FOND+3+5*(b == 'massif')+4*(b == 'lac'), FOND+3+5*(b == 'massif')+4*(b == 'lac')-v)); S.peint(lambda im, _, u=u, v=v: (M.peinture_cible(im, u, v+1), [M.colle_(im, u+i, v+j, M.COUTEAU_PLANTE) for i, j in ((2, 2), (8, 7), (-3, -3))]), 1)
    if b == 'foret': S.peint(lambda im, _: M.bois_de_cerf(im, 34, 22), 1)
    # la table et la carte de l'île
    u, v = D['table']; S.pose(v, M.table(u-37, u+37, v, 42)); S.peint(lambda im, _: (im.alpha_composite(c := M.carte_ile(), (u-c.width//2, v-13-c.height-3)), M.colle_(im, u+13, v-13-20, M.COUTEAU_PLANTE)), v+.1); [S.pose(w, M.tabouret(q, w)) for q, w in (((u-40, v-2), (u+40, v-2)) if b != 'lac' else ((u-40, v-2),))]
    for q, w, _ in D['assis']: S.pose(w, M.tabouret(q, w))
    S.tapis(); return S
@functools.lru_cache(None)
def tente(): 
    S = GR.Tente(168, 168, (66, 102), [(84, 118, 40)], BRUN, CUIR); [DH.pose_en(S, DH.couchette(c, 36), a, 132) for a, c in ((42, 'rouge'), (126, 'verte'))]; S.pose(98, M.coffre(84, 98)); S.pose(80, [tour(84, 78, 0, 60, ((0, 2.6), (60, 2.2)), FONCE, 'uni', g=M.groupe(), dt=1)]); S.pose(88, M.lanterne(84, 80, 44)); S.tapis(); return S
def image(t, b='foret'):
    D = plan(b); Q = lambda i: (*TA.metier(i), i); L = []; g = list(D['gens']); u, v = D['table']; f = lambda im, x, y, i, vue: (im.alpha_composite(A.ombre(), (x-9, y-2)), im.alpha_composite(B.corps(*TA.metier(i), vue, None, qui=i), (x-16, y-36)))
    L.append((v-46, lambda im: f(im, u+2, v-46, D['chef'], 'S')))
    for (a, c, vue) in D['assis']: i = g.pop(0); L.append((c+.1, lambda im, a=a, c=c, i=i, vue=vue: G.siege(im, a, c, Q(i), vue, b=3)))
    a, c = D['paillasses'][1]; i = g.pop(0); L.append((c+.1, lambda im, i=i: G.dort(im, a, c, Q(i), h=5)))
    return piece(b).image(L)
if __name__ == '__main__':
    v = sys.argv[1:]; grand = lambda a, k: a.resize((a.width*k, a.height*k), 0)
    if 'vue' in v: grand(tente().image([]) if v[2] == 'tente' else image(40, v[2]), 3 if v[2] == 'tente' else 2).convert('RGB').save(v[1])
    else: [grand(image(40, b), 2).save(art_(f'repaire-{b}.png')) for b in BANDES]; grand(tente().image([]), 3).save(art_('tente.png'))
