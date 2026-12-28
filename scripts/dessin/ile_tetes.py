"""Une tête pour chaque habitant de l'île : toutes différentes, et le plus différentes possible au même endroit.
Lit docs/donnees/contenu/pnj.json, écrit art/gens/tetes-ile.json (une tête déjà donnée est gardée ; --neuf refait tout ; retirer une ligne refait cette personne)."""
from base import art_
import sys; sys.dont_write_bytecode = True
import json, os, random, collections
import accords as A, rotations as R
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.join(ICI, '../..'); FIC = art_('tetes-ile.json')
CODES = {n.split()[0]: (k['coupe'], n.split(' ', 1)[1]) for n, k in R.GENS}
CODES['F3b'] = CODES['F3b'][0], 'chignon et lâchés'
DEUX = {'N1', 'N5', 'N8'}; FEMME = lambda c: c[0] == 'F' or c in ('N6', 'N7a', 'N7b', 'N7c') or c in DEUX
HOMME = lambda c: not (c[0] == 'F' or c in ('N6', 'N7a', 'N7b', 'N7c'))
BARBES = {'courte': 'courte', 'pleine': 'fournie', 'B4a': 'moustache', 'B4b': 'moustache tombante', 'B5a': 'bouc', 'B5c': 'collier', 'B5b': 'bouc pointu', 'B6a': 'pattes', 'B6b': 'favoris', 'B6c': 'grands favoris', 'trois jours': 'trois jours'}
NUES = {'H6a', 'H6b'}
VOLUME = {'H4', 'H7', 'H11', 'N1', 'N5', 'F6', 'N8', 'F5b'}
def poils(peau, code, barbe):
    """les cheveux qu'on voit bien sur cette peau (jamais une tête d'un seul brun)"""
    l = {'claire': 'brun châtain roux blond noir', 'rose': 'brun châtain roux blond noir', 'mate': 'brun roux blond noir', 'foncée': 'noir noir noir roux blond'+' brun brun'*(code in VOLUME and not barbe)}[peau].split(); return l
def distance(a, b):
    d = 3.2*(a['coupe'] != b['coupe'])+2.2*(a['poil'] != b['poil'])+1.4*(a['peau'] != b['peau'])+1.8*(a.get('barbe') != b.get('barbe'))+1.8*(a.get('objet') != b.get('objet'))+.3*(a['yeux'] != b['yeux'])
    return d
LIENS = {'chignon_h', 'queue', 'F9a', 'F9b', 'F3', 'F3b', 'F4a', 'F8', 'N2'}      # ces coiffures ont un lien de tissu
def tire(x, parents, peau, r):
    royaume = x['royaume']; fille = x['genre'] == 'F'; jeune = x['age'] < 16
    permis = {q['poil'] for q in parents if q['peau'] == peau} or None
    code = r.choice([c for c in CODES if (FEMME if fille else HOMME)(c) and c not in A.COUPES_ATTENTE and not (jeune and c in ('H6a', 'H9', 'H10', 'H7'))])
    barbe = None if fille or jeune or r.random() > .55 else r.choice(list(BARBES))
    l = poils(peau, code, barbe); l = [c for c in l if not permis or c in permis] or l
    poil = 'gris' if x['age'] >= 42 and r.random() < .4 else r.choice(l)
    obj = None
    if r.random() < .42:
        non = {'cicatrice', 'cache-œil', 'A9a', 'A9b', 'A9c', 'lunettes'} if jeune else set() ; non |= A.RETIRES | ({'fleur', 'ruban', 'serre-tête'} if not fille else set())
        choix = [o for o in A.ACCESSOIRES if o not in non and not A.refus(o, CODES[code][0]) and not (o == 'rousseur' and peau in ('mate', 'foncée')) and not (o == 'A9b' and royaume == 'port')]      # des griffes froides sous les yeux : des larmes (R, 28/12)
        obj = r.choice(choix) if choix else None
    if barbe and obj in ('fichu', 'A9b', 'cicatrice', 'rousseur'): barbe = None
    t = dict(coupe=code, poil=poil, peau=peau, yeux=r.choice({'claire': 'bleu vert gris marron', 'rose': 'bleu vert marron', 'mate': 'marron vert', 'foncée': 'marron'}[peau].split()))
    if barbe: t['barbe'] = barbe
    if obj: t['objet'] = obj
    l = A.teintes(obj, royaume, peau, poil) if obj else []
    if l: t['teinte'] = r.choice(l)
    if CODES[code][0] in LIENS and t.get('teinte') not in A.TISSUS: t['lien'] = r.choice(A.tissus(royaume, poil))
    return t
def gens(): return json.load(open(os.path.join(RAC, 'docs/donnees/contenu/pnj.json')))['pnj']
def dessin(x, t):
    """les réglages de rotations.habille pour cette personne"""
    o = t.get('objet'); return dict(coupe=CODES[t['coupe']][0], poil=A.POILS[t['poil']], peau=t['peau'], yeux=t['yeux'], barbe=t.get('barbe'), objets=[o] if o else [], accent=A.TISSUS[t.get('teinte') if t.get('teinte') in A.TISSUS else t.get('lien', 'écru')], couleurs=A.couleurs(o, t['peau'], t.get('teinte')))
def donner(neuf=False):
    G = gens(); T = {} if neuf or not os.path.exists(FIC) else json.load(open(FIC)); T = {k: v for k, v in T.items() if k in {x['id'] for x in G}}; par = {x['id']: x for x in G}
    n = collections.Counter((k, v.get(k)) for v in T.values() for k in ('coupe', 'barbe', 'objet'))
    for x in sorted(G, key=lambda x: -x['age']):
        if x['id'] in T: continue
        r = random.Random('poule '+x['id']+' '+str(len(T) if not neuf else 0)); P = [T[p] for p in x.get('parents') or [] if p in T]; best = None; peau = r.choice(P)['peau'] if P else r.choices(('claire', 'rose', 'mate', 'foncée'), (30, 26, 24, 20))[0]
        for _ in range(500):
            t = tire(x, P, peau, r); s = min((distance(t, u)*(1 if par[i]['lieu'] == x['lieu'] and par[i]['royaume'] == x['royaume'] else 1.7) for i, u in T.items()), default=9)
            s = min(s, 7)-.45*n['coupe', t['coupe']]-.18*(n['barbe', t['barbe']] if 'barbe' in t else 0)-.16*(n['objet', t['objet']] if 'objet' in t else 0)
            if best is None or s > best[0]: best = s, t
        T[x['id']] = t = best[1]
        for k in ('coupe', 'barbe', 'objet'): n[k, t.get(k)] += 1
    T = {x['id']: T[x['id']] for x in G}
    open(FIC, 'w').write('{\n'+',\n'.join(f'{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in T.items())+'\n}\n'); return G, T
def combien():
    """combien de têtes différentes un nouveau venu ou un enfant peut avoir, avec ce qui est permis"""
    n = 0
    for c, (coupe, _) in CODES.items():
        if c in A.COUPES_ATTENTE: continue
        for p in A.PEAUX:
            for h in set(poils(p, c, None)):
                n += sum(max(1, len(A.teintes(o, 'plaines', p, h))) for o in A.ACCESSOIRES if o not in A.RETIRES and not A.refus(o, coupe) and not (HOMME(c) and c not in DEUX and o in ('fleur', 'ruban', 'serre-tête')))+1+(len(BARBES) if HOMME(c) else 0)
    return n
if __name__ == '__main__':
    G, T = donner('--neuf' in sys.argv); par = {x['id']: x for x in G}; C = collections.Counter
    im = {k: b''.join(R.habille(d, **dessin(par[k], t)).tobytes() for d in ('S', 'SE', 'E')) for k, t in T.items()}
    print(combien(), 'têtes possibles par royaume (sans compter les yeux)'); print(len(T), 'habitants,', len(set(im.values())), 'têtes différentes')
    for k in ('coupe', 'poil', 'peau', 'barbe', 'objet'): print(k, C(t.get(k) for t in T.values()).most_common())
    l = list(T); D = sorted((distance(T[a], T[b]), a, b) for i, a in enumerate(l) for b in l[i+1:]); print('les plus proches :', D[:4]); print('au même endroit :', [q for q in D if par[q[1]]['lieu'] == par[q[2]]['lieu']][:4])
