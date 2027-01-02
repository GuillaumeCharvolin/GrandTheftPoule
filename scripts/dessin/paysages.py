# REFUSÉ PAR GUILLAUME, NE PAS REPRENDRE : tous ses paysages sauf le bois (2/1/2027 ; `reserve.md`). Gardé seulement parce que d'autres programmes ou le plan s'en servent encore, ou pour mémoire.
"""Des coins de l'île, assemblés avec tout ce qui est dessiné : le sol (`sols.py`), les bâtiments (`village.py`, `flotte.py`), les arbres, les rochers, les gens. Pour juger l'ensemble, et l'échelle.
Un `Lieu` : une carte de cases (`zone`, `trait`), puis ce qu'on y pose, du fond vers l'avant. python3 paysages.py [nom] [png] ; sans rien : tous, dans art/."""
import sys; sys.dont_write_bytecode = True
import functools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import art_
from vie import *
from facades import *
import sols as SO, village as VI, flotte as FL, moisson as MO, cueillette as CU, berger as BE, rochers as R_, vie as V, meubles as M, decor as DE
FEUX = {'reverbere': (12, 34, 1.3), 'brasero': (0, 28, 1.9), 'feu': (0, 8, 1.6), 'phare': (0, 222, 6)}      # ce qui éclaire la nuit : où est la flamme, et sa portée dans le jeu (`REGLAGES.lumieres`, en unités)
class Lieu:
    def __init__(s, w, h, fond='herbe'): s.w, s.h = w*16, h*16; s.carte, s.zone, s.trait = SO.peint_carte(w, h, fond); s.L = []; s.bats = []; s.ponts = []; s.feux = []
    def mets(s, y, f): s.L.append((y, len(s.L), f)); return s
    def image(s, im, x, y, ox, oy):
        B = (max(0, ox-x), max(0, oy-y), min(im.width, s.w-x+ox), min(im.height, s.h-y+oy))
        if B[2] > B[0] and B[3] > B[1]: s.mets(y, lambda I: I.alpha_composite(im, (max(0, x-ox), max(0, y-oy)), B))
        return s
    def bat(s, nom, x, y, stade=1, pays='plaines', var=0, navire=False): im, ox, oy = FL.NAVIRES[nom](stade, var=var) if navire else VI.BATIMENTS[nom](stade, pays, var=var); s.bats.append((x, y, getattr(im, 'portes', []))); nom in FEUX and s.feux.append((x+FEUX[nom][0], y-FEUX[nom][1], FEUX[nom][2])); return s.image(im, x, y, ox, oy)
    def arbre(s, code, x, y): im = A.quel(code); return s.image(im, x, y, A.CX, A.SOL)
    def arbres(s, *l): [s.arbre(*q) for q in l]; return s
    def qui(s, id_, x, y, vue='S', pas=None): return s.mets(y, lambda I: pose_(I, x, y, Q(id_), vue, pas))
    def fais(s, y, f, *a): return s.mets(y, lambda I: f(I, *a))
    def roc(s, x, y, l, p, h, g, neige=0): return s.mets(y, lambda I: (ombre_roc(I, x, y, l), VI.paroi(I, [(x, y, l, p, h, g)], neige)))
    def ble(s, X, Y, mur=lambda i, j: 'mûr'):
        for j, y in enumerate(Y):
            for i, x in enumerate(X): e = mur(i, j); s.mets(y, lambda I, x=x, y=y, e=e, g=(i*3+j) % len(MO.ALLURES): (MO.ombre(I, x, y+1, 13, 4), MO.dessine(I, x, y, MO.motte(e, g=g))) if e != 'coupé' else MO.chaume(I, x, y))
        return s
    def mouton(s, x, y, sens=1, pose='debout', k=None): return s.mets(y, lambda I: (V.ombre(I, x, y), BE.dessine(I, x, y, BE.mouton(sens, pose, *( (k,) if k else ())))))
    def fleurs(s, x, y, n, g=0, T=('coquelicot', 'bleuet')):
        r = random.Random(g); [s.mets(yy, lambda I, xx=xx, yy=yy, k=k: MO.fleur(I, xx, yy, T[k % len(T)], k)) for k in range(n) for xx, yy in ((x+r.randint(-22, 22), y+r.randint(-12, 12)),)]; return s
    def rend(s):
        im = SO.terrain(np.array(s.carte)).copy(); [f(im) for _, _, f in sorted(s.L, key=lambda q: q[:2])]; return im
def ombre_roc(I, x, y, l): MO.ombre(I, x-3, y-3, round(l*.55), 7)
def bete(s, x, y, vue, pas=None, geste=None, robe='gris'):
    import betes as BT
    return s.mets(y, lambda I: BT.pose(I, x, y, BT.loup(vue, pas, geste, robe)))
Lieu.loup = bete
# ─── les coins ───
def plaines():
    s = Lieu(62, 40); s.zone('champ', [(1, 25), (18, 25), (18, 38), (1, 38)]); s.trait('eau', [(57, -1), (56, 8), (58, 18), (57, 30), (58, 41)], 6); s.zone('pave', [(26, 17), (42, 17), (42, 25), (26, 25)]); s.trait('route', [(-1, 21), (27, 21)], 3); s.trait('route', [(41, 22), (63, 22)], 3); s.trait('chemin', [(34, 25), (34, 33), (30, 41)], 2); s.trait('chemin', [(9, 21), (9, 26)], 2)
    s.bat('maison', 70, 300, 1).bat('maison', 196, 290, 2, 'plaines', 2).bat('maison', 332, 262, 3, 'plaines', 1).bat('taverne', 520, 262, 2).bat('outilleur', 740, 306, 1).bat('puits', 474, 356, 2).bat('etal', 566, 330).bat('etal', 638, 360)
    s.bat('grange', 410, 560, 1).bat('maison', 640, 506, 1, 'plaines', 1).bat('reverbere', 676, 396, 1)
    s.ble([38+34*i for i in range(7)], [446+30*j for j in range(5)], lambda i, j: 'coupé' if i > 4 and j > 2 else 'mûr').fais(500, MO.epouvantail, 296, 486)
    s.arbres(('1A', 40, 130), ('4A', 120, 110), ('1D', 214, 120), ('1C', 420, 118), ('4C', 610, 120), ('6C', 690, 150), ('6C', 760, 130), ('1A', 850, 140), ('6A', 326, 470), ('6A', 326, 540), ('6A', 326, 610), ('1E', 800, 560), ('4A', 850, 620), ('1C', 520, 620), ('1D', 806, 452))
    s.bat('pont', 912, 376, 2).bat('panneau', 392, 300, 1, 'plaines')
    for x, y, v in ((610, 612, 1), (690, 618, -1)): s.mouton(x, y, v)
    s.qui('mathilde_boncru', 520, 392, 'E', 2).qui('perrine_troquet', 520, 300, 'S').qui('jeannot_verseau', 566, 358, 'N').qui('josse_sillon', 300, 350, 'E', 5).qui('guillemette_sillon', 330, 352, 'E', 1).qui('gervais_labeche', 170, 420, 'S', 3).qui('hugo_ferrand', 420, 376, 'O', 2).qui('alix_javelle', 638, 390, 'N').qui('thomas_javelle', 548, 440, 'S', 6)
    s.fleurs(250, 200, 9, 1).fleurs(460, 470, 9, 2).fleurs(800, 380, 8, 3).fleurs(150, 360, 6, 4); return s.rend()
def montagnes():
    s = Lieu(62, 42, 'alpage'); s.zone('neige', [(-1, -1), (63, -1), (63, 5), (50, 8), (38, 5), (24, 7), (12, 4), (-1, 7)]); s.zone('mont', [(-1, 7), (12, 4), (24, 7), (38, 5), (50, 8), (63, 5), (63, 13), (48, 15), (30, 12), (14, 14), (-1, 13)]); s.trait('chemin', [(-1, 27), (14, 26), (30, 28), (46, 26), (63, 28)], 3); s.trait('chemin', [(31, 28), (31, 20)], 3); s.trait('sentier', [(46, 26), (52, 34), (50, 43)], 2); s.zone('poussiere', [(2, 34), (18, 33), (20, 43), (0, 43)]); s.trait('chemin', [(10, 27), (10, 34)], 2)
    r = random.Random(3)
    for k in range(17): x = k*62+r.randint(-14, 14); s.roc(x, 96+(k % 3)*12, r.randint(74, 96), 40, r.randint(96, 150), 600+k, neige=.5)
    for k, x in enumerate((20, 90, 160, 244, 716, 800, 880, 960)): s.roc(x, 164+(k % 2)*14, r.randint(60, 82), 34, r.randint(58, 92), 640+k, neige=.2)
    s.bat('donjon', 496, 318, 3, 'montagnes').bat('tissage', 190, 386, 1, 'montagnes').bat('maison', 700, 380, 1, 'montagnes').bat('maison', 836, 376, 2, 'montagnes', 2).bat('taverne', 700, 584, 1, 'montagnes').bat('guet', 930, 610, 2, 'montagnes').bat('puits', 404, 420, 2, 'montagnes')
    for k, (x, y, l, h) in enumerate(((30, 560, 70, 66), (96, 548, 56, 48), (300, 576, 60, 56), (258, 640, 62, 44), (40, 660, 66, 50))): s.roc(x, y, l, 30, h, 700+k)
    s.bat('chantier', 836, 384, 3, 'montagnes').bat('panneau', 612, 590, 1, 'montagnes').bat('tombe', 60, 420, 1, 'montagnes', 1).bat('tombe', 94, 426, 1, 'montagnes')
    s.arbres(('2F', 60, 250), ('2D', 330, 250), ('2D', 640, 260), ('2C', 930, 270), ('2F', 420, 560), ('2D', 470, 600), ('2C', 540, 640), ('2D', 960, 440), ('2F', 370, 640), ('3F', 590, 470))
    for x, y, v, p in ((452, 500, 1, 'debout'), (500, 520, -1, 'debout'), (530, 482, -1, 'debout')): s.mouton(x, y, v)
    s.qui('garin_houlette', 550, 520, 'O').qui('ida_roide', 444, 356, 'S').qui('evrard_rabot', 590, 440, 'O', 3).qui('mathurin_lepierre', 150, 560, 'N', 2).qui('gilles_lepierre', 190, 610, 'E').qui('pernelle_caillou', 700, 616, 'S').qui('aubry_toison', 300, 440, 'E', 6).qui('gisele_toison', 836, 440, 'S', 2); return s.rend()
def port():
    s = Lieu(84, 52, 'mer'); s.zone('sable', [(-1, 34), (10, 33), (16, 35), (85, 35), (85, 53), (-1, 53)]); s.zone('herbe', [(-1, 42), (18, 41), (40, 43), (85, 41), (85, 53), (-1, 53)]); s.trait('chemin', [(46, 34), (46, 53)], 3); s.trait('chemin', [(-1, 47), (46, 46), (85, 47)], 2); s.zone('planches', [(14, 30), (78, 30), (78, 34), (14, 34)])
    s.zone('planches', [(28, 11), (31, 11), (31, 30), (28, 30)]); s.zone('planches', [(4, 11), (28, 11), (28, 15), (4, 15)])
    s.bat('herboristerie', 250, 150, 1, navire=True).bat('taverne', 320, 456, 1, navire=True).bat('palais', 750, 448, 3, navire=True).bat('capitainerie', 1130, 452, 1, navire=True).bat('barque', 1000, 180, 1, navire=True).bat('barque', 1230, 250, 1, var=1, navire=True).bat('barque', 90, 330, 1, var=2, navire=True)
    s.bat('maison', 330, 690, 1, 'port').bat('maison', 480, 694, 2, 'port', 2).bat('maison', 860, 690, 3, 'port', 1).bat('maison', 1010, 700, 1, 'port', 2).bat('puits', 640, 690, 2, 'port').bat('etal', 560, 540, 1, 'port').bat('etal', 1010, 540, 1, 'port').bat('phare', 90, 660, 2).bat('reverbere', 660, 540, 1).bat('reverbere', 880, 540, 1)
    s.bat('epave', 1180, 640, 1).bat('panneau', 440, 512, 1, 'port')
    s.arbres(('3B', 180, 650), ('3C', 1290, 660), ('3E', 1080, 830), ('3C', 240, 800), ('4C', 600, 810), ('1C', 900, 810), ('1A', 1190, 800), ('3B', 40, 780))
    s.qui('yannick_maree', 420, 530, 'E', 2).qui('katell_maree', 560, 556, 'N').qui('jopic_ecaille', 1010, 556, 'N').qui('bleuenn_gosier', 346, 520, 'S').qui('goulven_sardine', 420, 220, 'S', 3).qui('anaig_filet', 740, 700, 'O', 1).qui('fanch_bigorneau', 750, 520, 'N', 4).qui('pol_grisou', 720, 800, 'N', 2).qui('rozenn_goemon', 330, 730, 'S').qui('herve_filet', 860, 520, 'O', 6); return s.rend()
def foret():
    s = Lieu(62, 40, 'noire'); s.zone('bois', [(18, 14), (44, 12), (48, 26), (34, 32), (16, 28)]); s.trait('sentier', [(-1, 34), (16, 30), (30, 24), (46, 26), (63, 22)], 2); s.trait('eau', [(50, -1), (54, 10), (63, 14)], 4)
    s.bat('cabane', 420, 300, 1, 'hors').bat('tente', 560, 330, 1, 'hors').bat('tente', 646, 368, 1, 'hors').bat('poste', 330, 440, 1, 'hors').bat('grotte', 860, 480, 1, 'hors').bat('antre', 170, 330, 1, 'hors').bat('buisson', 250, 546, 1, 'hors', 1).bat('buisson', 610, 560, 1, 'hors', 1).bat('abri', 700, 600, 1, 'hors').bat('feu', 520, 420, 1, 'hors')
    r = random.Random(5)
    for k in range(54):
        x, y = r.randint(10, 980), r.randint(90, 640)
        if ((x-510)/250)**2+((y-350)/130)**2 < 1 or ((x-860)/110)**2+((y-460)/100)**2 < 1 or ((x-180)/150)**2+((y-350)/80)**2 < 1 or ((x-690)/90)**2+((y-610)/60)**2 < 1 or abs(y-500+x*.12) < 34 or (x > 780 and y < 230): continue
        s.arbre(('2A', '2B', '8A', '8B', '2C', '8F', '2A', '2E')[k % 8], x, y)
    s.loup(236, 372, 'SE', 2, robe='noir').loup(120, 392, 'E', 5, robe='noir').loup(186, 356, 'S', robe='noir')
    s.qui('ysengrin_bonmarche', 470, 440, 'E').qui('mordrec_sombrelame', 566, 440, 'O').qui('sigebert_eboulis', 860, 520, 'S').qui('frida_rocaille', 330, 398, 'S').qui('perrin_sansterre', 210, 484, 'E', 3); return s.rend()
LIEUX = dict(plaines=plaines, montagnes=montagnes, port=port, foret=foret)
if __name__ == '__main__':
    v = sys.argv[1:]
    for n in ([v[0]] if v else LIEUX): a = LIEUX[n](); a.convert('RGB').resize((a.width*2, a.height*2), 0).save(v[1] if len(v) > 1 else art_(f'paysage-{n}.png')); print(n, flush=True)
