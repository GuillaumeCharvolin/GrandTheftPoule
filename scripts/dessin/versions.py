"""Trois versions de chaque dessin refusé (F4b, F9, lunettes), au choix de l'utilisateur ; ce qu'il prend passera dans tetes.py et rotations.py."""
import sys; sys.dont_write_bytecode = True
import rotations as R, tetes as T
MIR = lambda s: ' '.join(r[::-1] for r in s.split())
SOMBRE = str.maketrans('HM', 'MD')
def natte(c, y, k='j'):
    """une natte couchée, trois rangs de haut : des brins en biais, séparés d'un trait sombre ; plus sombre à gauche"""
    t = ('HMj', 'HHj', 'jHM')[y % 3][(c+y//3) % 3]
    if c < 6: t = {'H': 'M', 'M': 'j'}.get(t, t)
    return k if t == 'j' else t
def rang(y, a=3, b=13, k='j'): return ''.join(natte(c, y, k) if a <= c <= b else '.' for c in range(17))
def face(base, *couches):
    """la vue de face : la tête, et des pièces derrière elle (d) ou devant (f), cernées de noir"""
    g = {(i+8-len(r)//2, y): k for y, r in base.items() for i, k in enumerate(r) if k != '.'}
    for s, y0, x0, r in couches:
        P = {(x0+i, y0+j): k for j, l in enumerate(r.split()) for i, k in enumerate(l) if k != '.'}
        if s == 'd': P = {q: k for q, k in P.items() if q not in g}
        for (c, y) in list(P):
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (c+i, y+j)
                if q not in P and (s == 'f' or q not in g): g[q] = '#'
        g.update(P)
    ys = [y for _, y in g]; return {y: ''.join(g.get((c, y), '.') for c in range(-4, 21)) for y in range(min(ys), max(ys)+1)}
def coupe(nom, base, avant=(), couches=None, retouche=None, net=None, doux=False):
    T.COUPES[nom] = face(base, *avant); R.COUCHES[nom] = couches or {}; R.RETOUCHE[nom] = retouche or {}
    if net: R.COUPE_NET[nom] = net
    if doux: R.DOUX.add(nom)
G = lambda y, s: {y+i: r for i, r in enumerate(s.split())}
hors = lambda c, y: not 3 <= c <= 13 or y < 10
# --- F4b : la forme d'avant, avec des nuances calmes à la place de la bande sombre
import copy
base = copy.deepcopy(T.COUPES['F4b'])
T.COUPES['F4b-1'] = base; R.DOUX.add('F4b-1')      # prise : c'est F4b maintenant
# --- un bonus : des nattes roulées sur les oreilles
B3 = G(9, '.....#######..... ...##MHHDHHH##... ..#DMMHHDHHHHH#.. ..#DMMHDsDHHHH#.. ..#DMMDsppDHHH#.. ..#DMDsppppsHH#.. ..#DDsppppppsM#.. ...D.........M...')
ROND = '.HHH. HMjjH HjHMj HMjjM .MMM.'; RONDg = '.MMM. MjjjM MjMjj jMjjj .jjj.'
D_ = lambda s: s.replace('j', 'D')
coupe('F4b-2', B3, [('d', 13, -1, D_(RONDg)), ('d', 13, 13, D_(ROND))], {'SE': [('f', 13, 1, RONDg), ('d', 13, 13, '.HH. HjjH HjHM MjjM .MM.')], 'E': [('f', 13, 4, ROND)], 'NE': [('f', 13, 11, ROND), ('d', 13, 0, '.MM. MjjM MjMj jjMj .jj.')], 'N': [('d', 13, -1, RONDg), ('d', 13, 13, ROND)]}, net=hors)
# --- F9 : les couettes. De dos : une raie, chaque moitié tirée vers son élastique, la nuque dégagée
F = G(9, '.....#######..... ...##MMHDHHH##... ..#DMMHHDHHHHH#.. ..#DMHHMDHHHHH#.. ..#DMMMDsHHHHM#.. ..#DMMDsppHHMM#.. ..#DMsppppppMM#.. ...D.........M...')
def eclaire(rangs, raie):
    """la même vue en reflet : la lumière reste à droite de l'écran, les deux moitiés échangent leurs tons"""
    a, b = str.maketrans('MjH', 'HMH'), str.maketrans('HM', 'Mj'); return {y: r[:raie].translate(a)+r[raie]+r[raie+1:].translate(b) for y, r in rangs.items()}
HN = G(10, '.....MMMjHHH..... ...MMMMMjHHHHH... ...jMMMMjHHHHM... ...MjMMMjHHHMH... ...MMjMMjHHMHH... ...jMMjMjHMHHM... ...MjMMjjMHHMM... ...njMMnpnHMMn... ...nnnpppppppn... ....npppppppp....')
HNE = G(10, '.....MjHHHHH..... ...MMMjHHHHHHH... ...jMMjHHHHHHM... ...MjMjHHHHHMH... ...MMjjHHHHMHH... ...jMMjHHHMHHM... ...MjMjHHMHHMp... ...njMnnMHHMnp... ...nnnppppppp.... ....nppppppp.....')
HE = G(11, '.......jcc....... ......j..jc...... ...j.jc...jc..... ....jc.j...jc.... ...jc...j........ ....jccc......... ...nnjcc......... ...nnnn..........')
HAUT = {'N': HN, 'NE!': HNE, 'NE*': eclaire(HNE, 6), 'E': HE}
def queue(l, sens=1):
    """une couette qui jaillit de l'élastique, s'arrondit et tombe en pointe ; ses mèches suivent la courbe"""
    r = {'d': '.HHM aHHHM aHMHH .HMHM ..HMM ..MHM ..HM. ..Mj. ...j.', 'g': '.MMj aMMMj ajMMM .jMMj ..jMj ..jMj ..jj. ..jj. ...j.'}[l]; r = ' '.join(x.ljust(5, '.') for x in r.split()); return r if sens > 0 else MIR(r)
DV = lambda s: s.replace('j', 'D')
coupe('F9-1', F, [('d', 9, -2, DV(queue('g', -1))), ('d', 9, 14, DV(queue('d')))], {
 'SE': [('d', 9, -1, MIR('.ccc. acccc acccc .cccc ..ccc ..ccc ..cc. ...c.')), ('d', 10, 14, 'acc .cc .cc .c.')],
 'E': [('f', 9, 1, '...cc.. .cccca. ccccca. cccc... cccc... .ccc... .ccc... ..cc... ..c....')],
 'NE': [('d', 10, 0, '.cca ccca ccc. .cc. .c..'), ('f', 10, 11, 'aa.... cccc. acccc .cccc ..ccc ..ccc ..cc. ...c.')],
 'N': [('d', 9, -2, queue('g', -1)), ('d', 9, 14, queue('d'))]}, HAUT, net=hors)
BN = G(10, '.....MMMjHHH..... ...MMMMMjHHHHH... ...MMMMjjHHHHH... ...MMMjMjHMHHH... ...MMjMMjHHMHH... ...jMjMMjHHMHM... ...jjMMjnMHHMM... ...jjMjnpnHHMM... ...njjnpppnMMn... ....nnppppppn....')
BNE = G(10, '.....MjHHHHH..... ...MMMjHHHHHHH... ...MMjjHHHHHHH... ...MjMjHMHHHHH... ...jMMjHHMHHHH... ...jMMjHHHMHHM... ...jMjjMHHHMHp... ...jjnnnMHHMMp... ...njnppnMMMn.... ....nppppnnn.....')
coupe('F9-2', F, [('f', 17, 0, '.aa. .MM. MMMD DMMD DMD. .DD. ..D.'), ('f', 17, 13, '.AA. .HH. MHHH MHHM .HHM .HM. .M..')], {
 'SE': [('f', 17, 2, '.aa. .cc. cccc cccc ccc. .cc. ..c.'), ('d', 17, 13, 'aa. .cc ccc .cc .c.')],
 'E': [('f', 17, 4, '.aa. .cc. cccc cccc cccc .cc. .c..')],
 'NE': [('f', 17, 10, '.aa. .cc. cccc cccc .ccc .cc. .c..'), ('d', 17, 1, '.aa .cc ccc cc. .c.')],
 'N': [('f', 17, 1, '.aa. .cc. cccc cccc ccc. .cc. ..c.'), ('f', 17, 12, '.aa. .cc. cccc cccc .ccc .cc. .c..')]},
 {'N': BN, 'NE!': BNE, 'NE*': eclaire(BNE, 6)}, net=lambda c, y: not 3 <= c <= 13 or y > 19)
# --- les lunettes : autour de chaque œil (deux pixels de large, en 16 et 17), posées après la tête
hx = R.hx
LUN = {'corne': dict(c={'o': '3c2414', 'O': '6a4424'}, r={15: '.oO.', 16: 'o..O', 17: 'o..O', 18: '.oo.'}, pont=16, bras='o'),
       'fil': dict(c={'o': 'c88410', 'O': 'ffdc30'}, r={17: 'o..O', 18: '.oO.'}, pont=17, bras='o'),
       'verre': dict(c={'o': '7a8494', 'O': 'e8f8ff', 'v': 'a8dcf4', 'b': '5c9cc8'}, r={15: '.oo.', 16: 'oOvo', 17: 'ovbo', 18: '.oo.'}, pont=16, bras='o')}
def lunettes(im, dir, sorte, place):
    L = LUN[sorte]; m = dir in R.L.VERS; v = R.L.VERS.get(dir, dir); X = {'S': (5, 10), **R.YEUX}.get(v)
    if not X: return im
    p = im.load(); met = lambda c, y, k: p.__setitem__((8+(16-c if m else c)+place[0], y+place[1]), hx(L['c'][k]))
    for x in X:
        for y, r in L['r'].items():
            for i, k in enumerate(r):
                if k != '.': met(x-1+(3-i if m else i), y, k)
    if len(X) > 1: [met(c, L['pont'], 'o') for c in range(X[0]+3, X[1]-1)]
    for c in ({'SE': (4, 5), 'E': (6, 7, 8)}.get(v, ())): met(c, L['pont'], L['bras'])
    return im
def habille(dir, lun=None, **k):
    im = R.habille(dir, **k); return lunettes(im, dir, lun, R.L.DERNIER['tete']) if lun else im
