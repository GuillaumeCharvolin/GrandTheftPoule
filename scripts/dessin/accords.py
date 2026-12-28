"""Ce qui va ensemble : la couleur des accessoires et des cicatrices, et les accessoires que chaque coiffure peut porter.
La règle est la même pour tous : on regarde sur quoi l'accessoire se pose (peau, cheveux, vide), dans les vues où il se voit."""
import rotations as R, tetes as T
from PIL import Image
from functools import lru_cache
hx = R.hx
mix = lambda a, b, f: '%02x%02x%02x' % tuple(round(a[i]*(1-f)+b[i]*f) for i in range(3))
PEAUX = {p: hx(c.split()[0]) for p, c in R.PEAU.items()}
POILS = {'brun': 'brun', 'châtain': T.CHATAIN, 'roux': 'roux', 'blond': 'blond', 'noir': 'noir', 'gris': 'gris'}
TON = {n: hx((R.POIL.get(c) or c).split()[0]) for n, c in POILS.items()}
TISSUS = {'vert': '009e12 007f0e', 'or': T.OR_, 'violet': '9611a9 560a5f', 'cyan': T.CYAN, 'rouge': T.ROUGE, 'bleu': '2f62d8 1c3c94', 'écru': 'e8dcc0 b4a284', 'brun': '6a3c1c 4a2810'}
ROYAUME = {'plaines': ('vert', 'or'), 'port': ('violet', 'cyan'), 'montagnes': ('rouge', 'bleu'), 'hors': ('écru', 'brun')}
METAL = {'or': {}, 'argent': {'G': 'eef2f8', 'g': '8c96a8'}}
# la couleur d'une marque sur la peau, quatre façons
MARQUES = {'rouge': lambda p: 'c4583c', 'rosée': lambda p: mix(PEAUX[p], (190, 30, 40), .45), 'sombre': lambda p: mix(PEAUX[p], (70, 10, 10), .38), 'pâle': lambda p: mix(PEAUX[p], (255, 240, 232), .55)}
ACCESSOIRES = {'bandeau': 'Bandeau', 'foulard': 'Foulard', 'fichu': 'Fichu', 'serre-tête': 'Serre-tête', 'ruban': 'Ruban', 'fleur': 'Fleur', "boucles d'oreilles": 'Boucles d\'oreilles', 'lunettes': 'Lunettes', 'cache-œil': 'Cache-œil',
               'cicatrice': 'Cicatrice', 'rousseur': 'Taches de rousseur', 'A9a': 'Peinture, bande', 'A9b': 'Peinture, griffes', 'A9c': 'Peinture, trait'}
TISSU = ('bandeau', 'foulard', 'fichu', 'serre-tête', 'ruban', 'A9a', 'A9b', 'A9c')
def ecart(a, b):
    """la distance entre deux couleurs, comme l'œil la voit à peu près"""
    r = (a[0]+b[0])/2; return ((2+r/256)*(a[0]-b[0])**2+4*(a[1]-b[1])**2+(2+(255-r)/256)*(a[2]-b[2])**2)**.5/3*1.7
# par élimination : tout est permis, sauf ce qui se confond avec le fond. RETIRES : ce qu'on ne met plus à personne (en attente ou refusé)
RETIRES = {'foulard', 'fichu'}; COUPES_ATTENTE = set()
# ce que l'utilisateur a gardé contre l'avis du calcul (26/12) : son œil décide
PERMIS = {"boucles d'oreilles": 'H5a H5b H9 N3 F1a F1b F1c F3b F4a F5a F5b F6 N7c', 'lunettes': 'H1 H5a F1a F1b F3b F7 F8', 'cicatrice': 'H1 H4 F1a F3b F7',
          'A9a': 'H5a H5b H11 N3 F7 F8 N5', 'A9c': 'H3 H4 F2 F9a F9b N6'}
PERMIS = {(o, k['coupe']) for n, k in R.GENS for o, l in PERMIS.items() if n.split()[0] in l.split()}
def marques(o, peau): return [m for m, c in MARQUES.items() if ecart(hx(c(peau)), PEAUX[peau]) >= 58]
def tissus(royaume, poil): return [c for c in ROYAUME[royaume] if (c, poil) != ('brun', 'brun')]
def metaux(poil): return ['or', 'argent']
def teintes(o, royaume, peau, poil):
    """les couleurs possibles de cet accessoire sur cette personne"""
    if o in ('A9a', 'A9b', 'A9c'): return [c for c in tissus(royaume, poil) if c not in ('cyan', 'bleu')]      # jamais de bleu sur un visage : « ça fait comme des pleurs » (R, 28/12)
    return marques(o, peau) if o in ('cicatrice', 'rousseur') else metaux(poil) if o == "boucles d'oreilles" else tissus(royaume, poil) if o in TISSU else []
def couleurs(objet, peau, teinte):
    return {'r': MARQUES[teinte](peau)} if objet in ('cicatrice', 'rousseur') else dict(METAL[teinte]) if teinte in METAL else {}
MAGENTA = 'ff00ff ee00ee dd00dd'
@lru_cache(None)
def _nu(coupe, d): return R.habille(d, coupe=coupe, poil=MAGENTA).load()
def _pose(o, coupe, d):
    """sur quoi tombent les pixels de l'accessoire : (cheveux, total)"""
    a, b = _nu(coupe, d), R.habille(d, coupe=coupe, poil=MAGENTA, objets=[o]).load(); q = [a[x, y] for x in range(32) for y in range(30) if a[x, y] != b[x, y]]
    return sum(1 for k in q if k[1] < 40 and k[0] > 90 and k[2] > 90), sum(1 for k in q if k[3] == 0), len(q)
@lru_cache(None)
def refus(o, coupe):
    """pourquoi cet accessoire ne va pas sur cette coiffure ('' : il va)"""
    if (o, coupe) in PERMIS: return ''
    a = _nu(coupe, 'S'); haut = min(y for y in range(30) if any(a[x, y][3] for x in range(32))); chignon = coupe in ('chignon_h', 'F3', 'F3b', 'N6')
    cote = sum(1 for y in range(10, 20) for x in range(32) if a[x, y][3] and not 10 <= x <= 22)
    if o in ('foulard', 'fichu'):
        if coupe in ('crete', 'pics', 'epi'): return 'les pointes percent le tissu'
        if o == 'fichu' and (chignon or haut < 9): return 'le fichu ne peut pas couvrir ce volume'
        if o == 'fichu' and cote > 4: return 'les cheveux débordent du fichu'
        if o == 'foulard' and haut < 9 and not chignon: return 'trop de volume dessous'
        return ''
    if o in ('ruban', 'fleur', 'serre-tête'):
        if coupe in ('couronne', 'crete') or coupe in ('H6a', 'H6b') and o != 'serre-tête': return 'pas de cheveux pour le tenir'
        return ''
    if o == 'bandeau': return ''
    n = [_pose(o, coupe, d) for d in ('S', 'SE', 'SO', 'E', 'O')]; h, vide, t = (sum(x) for x in zip(*n)); face = n[0]
    if o == "boucles d'oreilles": return 'les cheveux couvrent les oreilles' if face[0] >= 2 or h > .5*t else ''
    if o == 'cache-œil': return 'l\'autre œil est déjà caché' if coupe in ('F1c',) else ''
    if o in R.MARQUES: return 'les cheveux la cachent' if t < .62*sum(_pose(o, 'N7b', d)[2] for d in ('S', 'SE', 'SO', 'E', 'O')) or face[2] < .62*_pose(o, 'N7b', 'S')[2] else ''
    if coupe in ('H6a', 'H6b', 'couronne', 'arriere', 'crete'): return ''                     # rien que des sourcils sous la monture
    return 'une mèche passe derrière' if face[0]/max(1, face[2]) > .3 else ''
