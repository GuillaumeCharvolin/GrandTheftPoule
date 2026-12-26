# Le personnage lambda : plusieurs versions à comparer, 8 directions x 3 poses (debout, un pas, l'autre pas).
# Chaque partie est une forme, posée de l'arrière vers l'avant avec son contour ; la lumière est calculée APRES le retournement :
# elle vient toujours d'en haut à droite, dans les 8 directions. python3 scripts/dessin/lambda_.py -> art/patrons/lambda.png
import sys; sys.dont_write_bytecode = True
import os
from math import sqrt, sin, cos, pi
from PIL import Image
from pieces import hx
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'patrons')
W, H, CX, SOL = 32, 40, 16, 36
NOIR = hx('000000')
TONS = {k: [hx(c) for c in v.split()] for k, v in {'poil': '7a4420 54290f 321607', 'peau': 'ffb888 ffb888 e89a6c', 'main': 'ffb888 e89a6c a86440', 'habit': '4a86d8 2c5cac 1a3878', 'braies': 'b8a888 8e7e62 5e5040', 'botte': '7a4a24 54300f 341c08'}.items()}
# les rendus : le même corps, dessiné autrement. dedans : les traits intérieurs prennent la couleur sombre de la matière ; dehors : le contour aussi
# tenue : col, ceinture, poignets, revers des bottes ; coiffe : mèches, oreille, bouche et joues ; tons : une autre gamme (2, 3 ou 5 tons)
BASE = dict(TONS)
def gamme(**k): return {**BASE, **{a: [hx(c) for c in b.split()] for a, b in k.items()}}
DETAIL = dict(col='f4ead0 d8c8a0 a89468', cuir='a8622c 7a4018 4c240a', or_='ffd84a ffa800 b06a00')
CINQ = dict(poil='a8683c 85492a 64331f 47221c 2c1418', peau='ffd0a4 ffb888 f0a078 d8805f b86050', main='ffd0a4 ffb888 f0a078 d8805f b86050', habit='78b4f0 4f8ee0 3a6cc4 2f4c9c 2a3272', braies='d0c09c b0a084 8e7e6c 6c5c58 4a3c48', botte='9a6434 7a4a24 5c3420 42221c 2a1418',
            col='fff6e0 f4ead0 dccca8 b8a48c 8c7874', cuir='c07838 a05c28 7c4220 58281c 381618', or_='fff0a0 ffd84a ffa800 d07800 904c10')
RENDUS = {
 'A': dict(nom='actuel'),
 'B': dict(nom='traits doux', dedans=1),
 'C': dict(nom='sans noir', dedans=1, dehors=1),
 'D': dict(nom='aplats vifs', dedans=1, tons=gamme(poil='8c4c20 8c4c20 5c2c10', peau='ffc090 ffc090 f09868', main='ffc090 ffc090 e08c5c', habit='2c8cf8 2c8cf8 1454b8', braies='d0b888 d0b888 987c50', botte='804818 804818 4c2408')),
 'E': dict(nom='modelé', dedans=1, tons=gamme(**CINQ)),
 'F': dict(nom='tenue détaillée', dedans=1, tenue=1, tons=gamme(**DETAIL)),
 'G': dict(nom='visage et mèches', dedans=1, coiffe=1),
 'H': dict(nom='tout ensemble', dedans=1, tenue=1, coiffe=1, tons=gamme(**CINQ)),
}
RENDU = RENDUS['A']
def rendu(k):
    global RENDU; RENDU = RENDUS[k]; TONS.clear(); TONS.update(RENDU.get('tons', BASE))
def traits(im, yeux):
    """les traits noirs prennent la couleur sombre de la matière voisine : ceux du dedans, et le contour si dehors"""
    if not RENDU.get('dedans'): return im
    p, q = im.load(), im.copy().load(); de = {}
    for m, l in TONS.items():
        for c in l: de.setdefault(c, l[-1])
    for y in range(1, H-1):
        for x in range(1, W-1):
            if q[x, y] != NOIR or (x, y) in yeux: continue
            v = [q[x+a, y+b] for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1))]
            bord = any(c[3] == 0 for c in v[:4]) or sum(c[3] == 0 for c in v) > 1
            if bord and not RENDU.get('dehors'): continue
            s = [de[c] for c in v if c in de]
            if s: c = min(s, key=lambda c: sum(c[:3])); f = .5 if bord else .8; p[x, y] = tuple(int(a*f) for a in c[:3])+(255,)
    return im
DIRS = ['S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO']
VERS = {'NO': 'NE', 'O': 'E', 'SO': 'SE'}
#        demi-tête, haut. tête, début du visage, demi-torse, haut. torse, larg. bras, haut. jambes, sorte de jambes, yeux
VERSIONS = {
 'A': dict(h=5, n=10, f=6, t=4, b=8, a=3, jh=5, j='garde', yeux='petit'),    # les jambes de son garde : tibia fin, pied large
 'B': dict(h=5, n=10, f=6, t=4, b=8, a=3, jh=5, j='pleine', yeux='petit'),   # jambes pleines, l'une devant l'autre
 'C': dict(h=5, n=10, f=6, t=3, b=8, a=2, jh=6, j='mince', yeux='petit'),    # mince
 'D': dict(h=5, n=11, f=6, t=4, b=8, a=3, jh=5, j='botte', yeux='grand'),    # grosses bottes
 'E': dict(h=5, n=11, f=6, t=3, b=8, a=3, jh=6, j='serree', yeux='grand'),   # jambes serrées, elles se chevauchent
 'F': dict(h=5, n=11, f=6, t=4, b=10, a=3, jh=3, j='pleine', yeux='grand'),  # longue tunique, on ne voit que le bas des jambes
}
# ses choix (C1 B2 E3 B4 C5 B6 E7 B8), mis à la même taille : même tête, mêmes yeux, même hauteur de corps et de jambes dans toutes les vues
BIAIS, PROFIL = dict(t=4, a=3, j='pleine'), dict(a=3, j='serree')
CHOIX = dict(zip(('S', 'SE', 'E', 'NE', 'N', 'NO', 'O', 'SO'), 'CBEBCBEB'))
FINAL = {
 '1': dict(h=5, n=10, f=6, t=3, b=8, a=2, jh=6, j='mince', yeux='petit', vues={'SE': BIAIS, 'NE': BIAIS, 'E': PROFIL}),    # tels qu'il les a choisis
 '2': dict(h=5, n=10, f=6, t=3, b=8, a=3, jh=6, j='serree', yeux='petit', vues={'SE': BIAIS, 'NE': BIAIS, 'E': PROFIL}),   # de face et de dos aussi, bras et jambes de 3 px
}
# les jambes : par vue, (jambe du fond, jambe de devant), chacune (cuisse, tibia, pied, semelle) en (x0, x1), puis de combien elle est plus haut
# de trois quarts, la jambe proche est plus bas et passe devant ; le pied va dans le sens de la marche ; de dos on voit le talon
JAMBES = {
 'garde': {'S': [((-4, -3), (-3, -3), (-4, -3), (-4, -3), 0), ((3, 4), (3, 3), (3, 4), (3, 4), 0)], 'SE': [((2, 3), (3, 3), (3, 4), (3, 4), 1), ((-2, -1), (-2, -2), (-2, -1), (-2, -1), 0)],
           'E': [((1, 2), (1, 1), (1, 3), (1, 3), 1), ((-1, 0), (-1, -1), (-1, 1), (-1, 1), 0)], 'NE': [((-3, -2), (-3, -3), (-3, -2), (-3, -2), 1), ((1, 2), (2, 2), (2, 3), (2, 3), 0)]},
 'pleine': {'S': [((-4, -2), (-4, -2), (-4, -2), (-4, -2), 0), ((2, 4), (2, 4), (2, 4), (2, 4), 0)], 'SE': [((1, 3), (1, 3), (1, 4), (2, 4), 1), ((-3, -1), (-3, -1), (-3, 0), (-2, 0), 0)],
           'E': [((0, 2), (0, 2), (0, 3), (0, 3), 1), ((-2, 0), (-2, 0), (-2, 1), (-2, 1), 0)], 'NE': [((-3, -1), (-3, -1), (-3, 0), (-3, -1), 1), ((1, 3), (1, 3), (1, 4), (1, 3), 0)]},
 'mince': {'S': [((-3, -2), (-3, -2), (-3, -2), (-3, -2), 0), ((2, 3), (2, 3), (2, 3), (2, 3), 0)], 'SE': [((1, 2), (1, 2), (1, 3), (2, 3), 1), ((-2, -1), (-2, -1), (-2, 0), (-1, 0), 0)],
           'E': [((1, 2), (1, 2), (1, 3), (1, 3), 1), ((-1, 0), (-1, 0), (-1, 1), (-1, 1), 0)], 'NE': [((-2, -1), (-2, -1), (-2, 0), (-2, -1), 1), ((1, 2), (1, 2), (1, 3), (1, 2), 0)]},
 'botte': {'S': [((-3, -2), (-4, -2), (-4, -2), (-4, -2), 0), ((2, 3), (2, 4), (2, 4), (2, 4), 0)], 'SE': [((2, 3), (2, 3), (2, 4), (2, 4), 1), ((-3, -2), (-3, -1), (-3, 0), (-2, 0), 0)],
           'E': [((1, 2), (0, 2), (0, 4), (0, 4), 1), ((-2, -1), (-2, 0), (-2, 2), (-2, 2), 0)], 'NE': [((-3, -2), (-3, -1), (-3, 0), (-3, -1), 1), ((1, 2), (1, 3), (1, 4), (1, 3), 0)]},
 'serree': {'S': [((-3, -1), (-3, -1), (-3, -1), (-3, -1), 0), ((1, 3), (1, 3), (1, 3), (1, 3), 0)], 'SE': [((0, 2), (0, 2), (0, 3), (1, 3), 1), ((-2, 0), (-2, 0), (-2, 1), (-1, 1), 0)],
           'E': [((0, 1), (0, 1), (0, 2), (0, 2), 1), ((-1, 1), (-1, 1), (-1, 2), (-1, 2), 0)], 'NE': [((-2, 0), (-2, 0), (-2, 1), (-2, 0), 1), ((0, 2), (0, 2), (0, 3), (0, 2), 0)]},
}
OEIL = {'large': ['##w', 'bbb'], 'petit': ['#w', 'bb'], 'grand': ['##', 'bw', 'bb'], 'point': ['#', '#'], 'carre': ['##', '##']}   # le même pour les deux yeux, dans toutes les vues

# les démarches : poses par tour (deux pas), durée d'une pose (ms), longueur du pas, hauteur du pied levé, rebond du corps, balancement des bras, roulis, penché en avant, vitesse dans la page d'essai (px/s)
AUTRES = {
 'naturelle': dict(nom='naturelle', n=8, ms=80, pas=4, leve=2, bond=1, bras=2, roulis=0, penche=0, v=56),
 'tranquille': dict(nom='tranquille', n=6, ms=120, pas=2, leve=1, bond=0, bras=1, roulis=0, penche=0, v=36),
 'pressee': dict(nom='pressée', n=6, ms=80, pas=5, leve=3, bond=1, bras=4, roulis=0, penche=1, v=80),
 'rebondie': dict(nom='rebondie', n=4, ms=120, pas=3, leve=3, bond=2, bras=2, roulis=0, penche=0, v=56),
 'simple': dict(nom='simple', n=4, ms=120, pas=3, leve=2, bond=0, bras=0, roulis=0, penche=0, v=56),
 'dandinante': dict(nom='dandinante', n=4, ms=160, pas=2, leve=2, bond=1, bras=1, roulis=1, penche=0, v=42),
}
# les variantes de la « naturelle », sa préférée. fin=1 : le pied se pose par le talon et pousse sur la pointe, il avance vraiment vers nous
# (de face, de dos et en diagonale), et le bras qui passe devant l'habit a un contour bleu nuit au lieu de noir ; retard : la tête suit le corps avec un temps de retard
MARCHES = {
 '0': dict(AUTRES['naturelle'], nom='avant'),
 '1': dict(nom='corrigée', n=8, ms=80, pas=4, leve=2, bond=1, bras=2, roulis=0, penche=0, v=56, fin=1),
 '2': dict(nom='petits pas', n=8, ms=60, pas=3, leve=2, bond=1, bras=1, roulis=0, penche=0, v=56, fin=1),
 '3': dict(nom='grands pas', n=8, ms=80, pas=5, leve=3, bond=1, bras=3, roulis=0, penche=0, v=64, fin=1),
 '4': dict(nom='posée', n=8, ms=120, pas=4, leve=1, bond=-1, bras=2, roulis=0, penche=0, v=40, fin=1),
 '5': dict(nom='souple', n=8, ms=80, pas=4, leve=2, bond=1, bras=3, roulis=0, penche=0, v=56, fin=1, retard=1),
 '6': dict(nom='calme', n=8, ms=80, pas=4, leve=2, bond=0, bras=1, roulis=0, penche=0, v=56, fin=1),
}
# les variantes du corps qui marche, sur la « corrigée » : corps = ce qui change dans le dessin (jh jambes, b torse, j sorte de jambes, ecart des jambes,
# court : bras plus courts, dehors : bras écartés du corps, coude : avant-bras vers l'avant, second : de profil, on voit aussi l'autre bras)
CORR = MARCHES['1']
DEMARCHES = {
 'A': dict(CORR, nom='corrigée'),
 'B': dict(CORR, nom='jambes longues', pas=5, corps=dict(jh=8, b=7)),
 'C': dict(CORR, nom='jambes courtes', pas=3, ms=60, corps=dict(jh=5)),
 'D': dict(CORR, nom='jambes fines', corps=dict(jh=7, b=7, j='mince')),
 'E': dict(CORR, nom='jambes écartées', corps=dict(ecart=1)),
 'F': dict(CORR, nom='bras pliés', bras=3, corps=dict(court=1, coude=2, second=1)),
 'G': dict(CORR, nom='bras écartés', bras=2, corps=dict(dehors=1, second=1)),
 'H': dict(CORR, nom='mon mélange', pas=5, bras=3, corps=dict(jh=7, b=7, coude=1, second=1)),
}
# LA marche validée : la « naturelle » d'origine sur le corps 2, avec une seule retouche : de profil, la deuxième jambe est aussi longue et aussi épaisse que la première
VALIDEE = {'1': dict(AUTRES['naturelle'], nom='validée, jambe corrigée', corps=dict(egale=1)), '2': dict(AUTRES['naturelle'], nom='avant la retouche')}
TOUTES = {**AUTRES, **MARCHES, **DEMARCHES, 'V1': VALIDEE['1'], 'V2': VALIDEE['2']}
def pose(m, i):
    """la pose i : chaque pied se pose devant, recule au sol, puis revient levé ; les deux jambes sont décalées d'un demi-tour"""
    q = TOUTES[m]; u = i/q['n']
    def pied(u):
        u %= 1; bout = '' if not q.get('fin') else 'talon' if u < .07 else 'pointe' if .45 < u < .57 else ''
        if u < .5: return q['pas']*(1-4*u), 0, bout
        w = (u-.5)*2; return q['pas']*(2*w-1), q['leve']*sin(pi*w), bout
    def haut(u): return round(q['bond']*sin(2*pi*u)**2) if q['bond'] >= 0 else round(q['bond']*cos(2*pi*u)**2)   # bond < 0 : le corps s'enfonce quand le pied se pose
    pres = pied(u); bal = cos(2*pi*(u-.06*q.get('retard', 0))) if q.get('fin') else pres[0]/q['pas']
    return dict(j=(pied(u+.5), pres), bras=q['bras']*bal, sens=bal, r=haut(u), tete=haut(u-1/q['n']) if q.get('retard') else haut(u), fin=q.get('fin'), roulis=round(q['roulis']*sin(2*pi*u)), penche=q['penche'])

class Dessin:
    def __init__(s, miroir): s.p, s.m, s.q, s.qui = {}, miroir, {}, None      # q : de quelle pièce est chaque pixel (pour l'habiller, equipement.py)
    def x(s, x): return -x if s.m else x
    def forme(s, rangs, y0, nuance=0, zones=None, base='habit', trait=NOIR):
        """rangs : [(x0, x1)...] de haut en bas ; zones(x, y relatifs) -> matière ; nuance > 0 : à l'ombre d'une autre partie"""
        f = {(x, y0+y) for y, r in enumerate(rangs) if r for x in range(r[0], r[1]+1)}
        mat = {q: (zones(q[0], q[1]-y0) if zones else None) or base for q in f}
        f2 = {(s.x(x), y): mat[x, y] for x, y in f}
        for x, y in f2:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x+a, y+b) not in f2: s.p[x+a, y+b] = trait; s.q.pop((x+a, y+b), None)
        for m in set(f2.values()):
            z = [q for q in f2 if f2[q] == m]; xs, ys = [q[0] for q in z], [q[1] for q in z]
            cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2; rx, ry = (max(xs)-min(xs))/2+.8, (max(ys)-min(ys))/2+.8
            for x, y in z:
                u, v = (x-cx)/rx, (y-cy)/ry; d = .55*u-.62*v+.55*sqrt(max(0, 1-u*u-v*v))
                k = 0 if d > .56 else 1 if d > -.02 else 2
                if m == 'peau': k = 2 if u < -.72 or (u < -.3 and v > .75) else 0
                if m == 'main': k = 0 if u > 0 > v else 2 if u < 0 < v else 1
                if len(TONS[m]) == 5:                    # cinq tons : la même lumière, en plus fin
                    k = 0 if d > .86 else 1 if d > .56 else 2 if d > .22 else 3 if d > -.12 else 4
                    if m == 'peau': k = 3 if u < -.72 or (u < -.3 and v > .75) else 0 if d > .7 else 1
                    if m == 'main': k = 0 if u > 0 > v else 3 if u < 0 < v else 2
                s.p[x, y] = TONS[m][min(len(TONS[m])-1, k+nuance)]; s.q[x, y] = (s.qui, s.x(x), y-y0, len(rangs), min(2, k+nuance))

DERNIER = {}
TIENT = {}      # {bras: élan ou None} : les mains retirées du corps, elles sont sur l'objet tenu (outils.py) ; ce bras ne balance plus
def perso(nom, dir, pas=0, marche=None, corps=None, epaules=False, nu=False):
    """marche : une démarche de MARCHES, dont pas est alors le numéro de la pose ; nu : sans la tête (rotations.py pose la sienne)"""
    po = pose(marche, pas) if marche else None; pas = 0 if marche else pas
    v = VERS.get(dir, dir); q = {**VERSIONS, **FINAL}[nom]; q = {**q, **q.get('vues', {}).get(v, {})}; q = {**q, **(TOUTES[marche].get('corps', {}) if marche else corps or {})}; d = Dessin(dir in VERS)
    h, n, f, t, b, a = (q[k] for k in 'hnftba'); jh = q['jh']
    ybas = SOL-1; yj = ybas-jh+1; yt = yj-1-b; ytete = yt-1-n; r = po['r'] if po else 1 if pas else 0      # au pas, le corps monte d'un pixel
    g = 1 if pas == 1 else -1 if pas == 2 else 0
    prof = v == 'E'; dos = v in ('N', 'NE'); biais = v in ('SE', 'NE')
    jambes = JAMBES[q['j']]['S' if v == 'N' else v]
    if prof and q.get('egale'): jambes = [jambes[1], jambes[1]]
    for i, (cuisse, tibia, pied, semelle, recul) in enumerate(jambes):
        fond = recul or (prof and i == 0)                # la jambe du fond reste à l'ombre
        if q.get('ecart') and not prof: cuisse, tibia, pied, semelle = ((x0+(1 if i == (v != 'SE') else -1)*q['ecart'], x1+(1 if i == (v != 'SE') else -1)*q['ecart']) for x0, x1 in (cuisse, tibia, pied, semelle))
        s = g if i else -g                               # s > 0 : cette jambe avance, s < 0 : elle reste derrière, talon levé
        dx = s*(3 if prof else 1 if biais else 0); leve = (s < 0)*(1 if prof else 2)
        if biais and v == 'NE': leve = (s < 0)
        genou = 0
        if po:                                           # le pied part de la hanche : la jambe s'incline, elle ne glisse pas d'un bloc
            av, lv, bout = po['j'][i]; ax, ay = (.25, .45) if po['fin'] else (.6, .3); vers = -1 if v in ('N', 'NE') else 1
            dx = round(av*(1 if prof else ax if biais else 0)); leve = round(lv)-vers*round(av*(0 if prof else ay)); genou = 1 if lv > 1.5 and v not in 'NS' else 0
        haut = yj-1-r; bas = ybas-recul-leve; k = bas-haut+1
        rg = [cuisse]*max(1, (k-1)//2) if k > 3 else [cuisse]*(k-2)
        rg = rg+[tibia]*(k-2-len(rg))+[pied, semelle]; o = [round(dx*y/(k-1)+genou*sin(pi*y/(k-1))) if po else dx for y in range(k)]; o[-1] = o[-2]; rg = [(x0+o[y], x1+o[y]) for y, (x0, x1) in enumerate(rg)]
        if po and bout and v not in 'NS': x0, x1 = rg[-1]; rg[-1] = (x0, x1-1) if bout == 'talon' else (x0+1, x1)
        cote = 1 if (d.x(cuisse[0]+cuisse[1]) < 0 and not prof) else 0
        nb = 3 if q['j'] == 'botte' else 2; d.qui = ('jambe', i)
        d.forme(rg, haut, 1 if fond else cote, lambda X, Y, k=k: 'botte' if Y >= k-nb else 'cuir' if RENDU.get('tenue') and Y == k-nb-1 else 'braies')
    yt -= r; ytete -= po['tete'] if po else r; bas_ = d; d = Dessin(d.m)            # le haut du corps, à part : il peut rouler ou se pencher
    s = round(po['bras']) if po else 0; av = po['sens'] if po else 0; levee = 2 if po and TOUTES[marche]['bras'] > 3 else 1
    if po and po['fin'] and v == 'S': av = -av           # le bras qui part en arrière est plus haut ; de dos, c'est celui qui part en avant
    prises = {}
    def bras(x, balance=0, ombre=0, monte=0, cote=0):
        if (1 if x > 0 else 0) in TIENT: balance, monte = TIENT[1 if x > 0 else 0]
        # la main : 2 x 2, donc 4 x 4 avec son contour, comme sur son garde ; du côté extérieur du bras
        L = max(2, b-3-monte-q.get('court', 0)); o = [round(balance*y/(L+2))+(round(q.get('coude', 0)*max(0, y-L//2)/(L+2-L//2)) if v not in 'NS' else 0) for y in range(L+3)]
        if q.get('coude') and biais: o = [max(-2, min(1, e)) for e in o]                # de biais, un bras plié ne s'étire pas
        x += q.get('dehors', 0)*(-1 if x < -1 else 1 if x > 0 else 0)
        qui = 1 if x > 0 else 0; d.qui = ('main', qui); xm = x+o[-1]+(a-2 if cote > 0 else 0); prises[qui] = (CX+min(d.x(xm), d.x(xm+1)), yt+L+1)
        if qui not in TIENT: d.forme([(xm, xm+1)]*2, yt+L+1, 0, base='main')
        d.qui = ('bras', qui); fin = lambda y: a > 2 and y == L-1                                # la manche se resserre au poignet
        d.forme([(x+o[y]+((y == 0 and cote < 0) or (fin(y) and cote > 0)), x+o[y]+a-1-((y == 0 and cote > 0) or (fin(y) and cote <= 0))) for y in range(L)], yt, ombre, (lambda X, Y: 'col' if Y == L-1 else 'habit') if tenue else None, trait=TONS['habit'][-1] if v == 'E' and po and po['fin'] else NOIR)
        if epaules:                                       # une épaulière de 3 x 2 par-dessus la manche, un pixel vers le dehors
            e = {'S': (-1, 1), 'N': (-1, 1), 'SE': (-1, 0), 'NE': (0, 1), 'E': (0, 0)}[v][qui]; d.qui = ('epaule', qui); manche = [(c, d.p[c], z) for c, z in d.q.items() if z[0] == ('bras', qui) and c[1] >= yt+2]; d.forme([(x+e, x+e+2)]*2, yt)
            for c, u, z in manche: d.p[c], d.q[c] = u, z      # pas de trait entre l'épaulière et la manche
        d.qui = ('torse', 0)
    T = {'S': t, 'N': t, 'SE': t-1, 'NE': t-1, 'E': 3}[v]
    torse = [(-T, T)]*(b-1)+[(-T+1, T-1) if not biais else (-T, T-2) if v == 'SE' else (-T+2, T)]      # de biais, l'ourlet descend du côté proche
    tenue = RENDU.get('tenue')
    def ztorse(x, y): return 'habit' if not tenue else 'or_' if y == b-3 and v in ('S', 'SE') and x == (0 if v == 'S' else 1) else 'cuir' if y == b-3 else 'col' if y < 2 and not dos and abs(x-(v == 'SE')) <= 1-y and not prof else 'habit'
    def omb(x): return 1 if d.x(x) < 0 else 0
    d.qui = ('torse', 0)
    if v in ('S', 'N'):
        d.forme(torse, yt, 0, ztorse)
        for x, z in ((-T-a-1+(a > 2), 1), (T+2-(a > 2), -1)): bras(x, 0, omb(x), (levee if av*z > .4 else -1 if av*z < -.9 and po['fin'] and abs(s) > 1 else 0) if po else 1 if g*z > 0 else 0, -z)
    elif v == 'SE': bras(T+2-(a > 2), round(s/2) if po else g, omb(1), 1, 1); d.forme(torse, yt, 0, ztorse); bras(-T-a+1, -s if po else -g*2, omb(-1), 0, -1)
    elif v == 'NE': bras(-T-a-1+(a > 2), round(s/2) if po else -g, omb(-1), 1, -1); d.forme(torse, yt, 0, ztorse); bras(T, -s if po else g*2, omb(1), 0, 1)
    else:
        if q.get('second'): bras(0, round(s*1.5) if po else 0, 1, 1)                  # l'autre bras, derrière le corps
        if 1 in TIENT: bras(1, 0, 1)                                                  # de profil, le bras loin qui tient un objet dépasse devant
        d.forme(torse, yt, 0, ztorse); bras(-1, -round(s*1.5) if po else -g*3, 0, 0)
    # l'ombre du menton sur l'habit
    for x in range(-h+1, h):
        if d.p.get((x, yt)) in TONS['habit']: d.p[x, yt] = TONS['habit'][-1]
    # la tête
    tr = [(-h+2, h-2)]+([(-h+1, h-1)] if h > 5 else [])+[(-h, h)]*(n-2-(h > 5))+[(-h+1, h-1)]
    if prof: tr[f+1] = tr[f+2] = (-h, h+1)
    meche = RENDU.get('coiffe')
    if meche: tr[0] = (-h+2, h-3); tr[1] = (-h+1, h) if len(tr) > 1 else tr[1]             # une coupe moins carrée
    def zone(x, y):
        if meche and v in ('S', 'SE', 'E') and y == f and x in {'S': (-1, 0), 'SE': (1,), 'E': (0,)}[v]: return 'poil'                     # une mèche entre les yeux
        if meche and y in (f+1, f+2) and x == {'S': 99, 'SE': -h+1, 'E': -2, 'NE': h-3, 'N': 99}[v]: return 'peau'            # l'oreille
        if v == 'S': vis = y >= f and (abs(x) < h or y > f+1)
        elif v == 'SE': vis = y >= f and x >= -h+2+(y < f+2)
        elif prof: vis = y >= f and x >= (0 if y < f+2 else -1)
        elif v == 'NE': vis = y >= f and x >= h-1+(y == f)
        else: vis = y == n-1 and abs(x) <= h-3
        return 'peau' if vis else 'poil'
    d.qui = ('tete', 0)
    if not nu: d.forme(tr, ytete, 0, zone)
    if meche:                                            # les mèches : des traits sombres dans les cheveux, du côté de l'ombre
        for x, y in {'S': ((-2, 2), (-2, 3), (-3, 4), (2, 3), (3, 4)), 'SE': ((-1, 2), (-1, 3), (-2, 4), (3, 3), (4, 4)), 'E': ((0, 2), (0, 3), (-1, 4), (-3, 4), (-3, 5)), 'NE': ((-1, 3), (-1, 4), (-2, 5), (2, 3), (2, 4)), 'N': ((-2, 3), (-2, 4), (-3, 5), (2, 3), (2, 4), (1, 6), (1, 7))}[v]:
            c = d.p.get((d.x(x), ytete+y)); l = TONS['poil']
            if c in l: d.p[d.x(x), ytete+y] = l[min(len(l)-1, l.index(c)+1)]
    if v == 'N' and not nu:
        for x in range(-h+3, h-2): d.p[x, ytete+n-1] = TONS['main'][1]
    yeux = set()
    if not dos and not nu:
        o = OEIL[q['yeux']]; l = len(o[0])
        pos = {'S': {1: (-2, 2), 2: (2-h, h-3), 3: (1-h, h-3)}, 'SE': {1: (h-5, h-2), 2: (h-6, h-2), 3: (h-8, h-3)}, 'E': {1: (h-2,), 2: (h-3,), 3: (h-4,)}}[v][l]
        for x in pos:
            x0 = -x-l+1 if d.m else x                    # l'éclat blanc reste du côté de la lumière
            for y, z in enumerate(o):
                for k, c in enumerate(z): yeux.add((x0+k, ytete+f+y)); d.p[x0+k, ytete+f+y] = {'#': NOIR, 'w': hx('ffffff'), 'b': hx('2a6cf0')}[c]
        # l'ombre de la frange entre les yeux
        for x in range(-h, h+1):
            if d.p.get((x, ytete+f)) in TONS['peau'][:2]: d.p[x, ytete+f] = TONS['peau'][-1 if len(TONS['peau']) == 3 else 3]
        if meche:                                        # une petite bouche
            for x in {'S': (0, 1), 'SE': (2, 3), 'E': (4,)}[v]: d.p[d.x(x), ytete+n-1] = hx('c4683c')
    if po: k = (0 if v in 'NS' else d.x(po['penche']))+(d.x(po['roulis'])*(-1 if v == 'SE' else 1) if v != 'E' else 0)
    else: k = 0
    haut_ = {(x+k, y): c for (x, y), c in d.p.items()}; d.p = {**bas_.p, **haut_}
    DERNIER.clear(); DERNIER.update(prises=prises, v=v, m=d.m, yt=yt, tete=(k, ytete-10), q={**{(x+CX, y): z for (x, y), z in bas_.q.items() if (x, y) not in haut_}, **{(x+k+CX, y): z for (x, y), z in d.q.items()}})
    im = Image.new('RGBA', (W, H))
    for (x, y), c in d.p.items(): im.putpixel((CX+x, y), c)
    return traits(im, {(CX+x+k, y) for x, y in yeux})
OMBRE = [(35, -6, 5), (36, -7, 5), (37, -7, 5), (38, -5, 3)]                          # au sol, un peu à gauche : la lumière vient de droite
def ombre(im):
    f = Image.new('RGBA', im.size)
    for y, a, b in OMBRE:
        for x in range(a, b+1): f.putpixel((CX+x, y), (0, 0, 0, 110))
    f.alpha_composite(im); return f
def planche(nom, sol=False):
    im = Image.new('RGBA', (W*8, H*3))
    for k, v in enumerate(DIRS):
        for p in range(3): im.alpha_composite((ombre if sol else lambda i: i)(perso(nom, v, p)), (W*k, H*p))
    return im
def planche_marches(choix=None):
    """toutes les démarches, l'une sous l'autre (ligne 0 : debout) ; pour chacune : (première ligne, poses, ms par pose, vitesse, nom)"""
    l, ou = [(0, None)], {}
    for m, q in (choix or MARCHES).items(): ou[m] = (len(l), q['n'], q['ms'], q['v'], q['nom']); l += [(i, m) for i in range(q['n'])]
    im = Image.new('RGBA', (W*8, H*len(l)))
    for y, (i, m) in enumerate(l):
        for k, v in enumerate(DIRS): im.alpha_composite(ombre(perso('2', v, i, m)), (W*k, H*y))
    return im, ou
HABITS = ['4a86d8 2c5cac 1a3878', 'd84a3c a82c24 681814', '5cb048 3c8030 1e4c1c', 'e0a840 b07c24 6c4a10', '9c60c8 703c9c 44206a']      # le joueur, puis les habitants
def planche_validee():
    """la marche validée, une fois par couleur d'habit (9 lignes chacune : debout, puis les 8 poses)"""
    l = []
    for c in HABITS: TONS['habit'] = [hx(x) for x in c.split()]; l.append(planche_demarches({'1': VALIDEE['1']}, 'V'))
    rendu('A'); im = Image.new('RGBA', (W*8, H*9*len(l)))
    for j, (p, _) in enumerate(l): im.paste(p, (0, H*9*j))
    return im, l[0][1]
def planche_demarches(choix=DEMARCHES, prefixe=''):
    """les variantes du corps : pour chacune, debout puis les poses ; comme planche_rendus"""
    im = Image.new('RGBA', (W*8, H*9*len(choix))); ou = {}
    for j, (k, q) in enumerate(choix.items()):
        ou[k] = (j*9+1, q['n'], q['ms'], q['v'], q['nom'])
        for a, d in enumerate(DIRS):
            for i in range(9): im.alpha_composite(ombre(perso('2', d, i-1, prefixe+k) if i else perso('2', d, corps=q.get('corps'))), (W*a, H*(j*9+i)))
    return im, ou
def planche_rendus(m='1'):
    """les rendus avec une démarche : pour chacun, debout puis les poses ; clef -> (première pose, poses, ms, vitesse, nom)"""
    q = MARCHES[m]; n = q['n']+1; im = Image.new('RGBA', (W*8, H*n*len(RENDUS))); ou = {}
    for j, k in enumerate(RENDUS):
        rendu(k); ou[k] = (j*n+1, q['n'], q['ms'], q['v'], RENDUS[k]['nom'])
        for a, d in enumerate(DIRS):
            for i in range(n): im.alpha_composite(ombre(perso('2', d, i-1, m) if i else perso('2', d)), (W*a, H*(j*n+i)))
    rendu('A'); return im, ou
if __name__ == '__main__':
    im = Image.new('RGBA', (W*8, H*3*len(VERSIONS)))
    for j, v in enumerate(VERSIONS): im.alpha_composite(planche(v), (0, H*3*j))
    im.save(os.path.join(D, 'lambda.png')); print(im.size)
    im = Image.new('RGBA', (W*8, H*3*len(FINAL)))
    for j, v in enumerate(FINAL): im.alpha_composite(planche(v), (0, H*3*j))
    im.save(os.path.join(D, 'lambda-final.png')); print(im.size)
