"""La réserve : les pièces déjà dessinées, rangées par sorte, avec l'appel exact qui les redonne. **On l'ouvre avant de dessiner quoi que ce soit** : une nouvelle porte part d'une porte qui lui plaît déjà.
python3 reserve.py [sorte…] → art/reserve/<sorte>.png (une planche par sorte, un habitant à côté pour l'échelle) et .claude/skills/pixel-art/reserve.md (la table) ; `reserve.prends("la porte de pierre")` rend l'image, prête à poser ou à transformer.
L'appel écrit dans la table est celui qui est exécuté : elle ne peut pas mentir. Une pièce de plus = une ligne ici. État : V = il l'a dit (« ça va », « validé »), P = il l'a vue sans rien y redire, + = le dessin lui va mais il en veut plus (plus grand, plus original) : bon pour la matière et les détails, pas comme modèle entier."""
import sys; sys.dont_write_bytecode = True
import os, ast, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from base import ART, ICI, affine, ecrit, ferme
F_ = 'facades.rends(facades.%s)'; M_ = 'meubles.rends(meubles.%s, (170, 130, 85, 105))'; V_ = 'village.BATIMENTS[%r](%d, %r)'
SORTES = {
 'portes': ('Portes, fenêtres, cheminées', [
  ('la porte de bois', 'P', F_ % 'porte(0, stade=1)'), ('la porte de bois et de pierre', 'P', F_ % 'porte(0, stade=2)'), ('la porte de pierre', 'V', F_ % 'porte(0, stade=3)'), ('la porte double', 'P', F_ % 'porte(0, w=30, stade=3, double=True)'),
  ('la petite porte de la muraille', 'V', 'fort.petite_porte(fort.STYLE)'), ('la grande porte et sa herse', 'V', 'fort.porte(fort.STYLE)'),
  ('la fenêtre de bois', 'P', F_ % 'fenetre(0, 14, stade=1)'), ('la fenêtre à croisillons', 'P', F_ % 'fenetre(0, 14, stade=2)'), ('la fenêtre de pierre', 'P', F_ % 'fenetre(0, 14, stade=3)'), ('la fenêtre sans volets', 'P', F_ % 'fenetre(0, 14, stade=3, volets=False)'), ('le hublot', 'P', 'facades.rends(flotte.fen_(0, 0, 14))'),
  ('la porte du bateau', 'P', 'facades.rends(flotte.porte_(0, 0, 0))'), ('la cheminée de pierre', 'P', F_ % "cheminee(0, 0, 0, 30, 'plaines', 3)")]),
 'muraille': ('La muraille (choisie le 27/12 ; tout est dans `fort.py`, `Fort(coins, portes, montees).pose(c)` assemble)', [
  ('le mur, du dehors', 'V', 'fort.pan(fort.STYLE, 230, 3, dehors=True)'), ('le mur, du dedans', 'V', 'fort.pan(fort.STYLE, 230, 8)'), ('le mur de côté', 'V', 'fort.cote(fort.STYLE, 150)'), ("la tour et sa fenêtre-lampe", 'V', "fort.tour(fort.STYLE, 0, 'fenetre')"), ('la tour où un mur arrive', 'V', "fort.tour(fort.STYLE, 0, 'ronde')"), ('la tour de la porte', 'V', "fort.tour(fort.STYLE, 0, 'bannière')"),
  ('la porte de trois quarts, au sud-ouest', 'V', 'porte34.Porte(1).rend()'), ('la porte de trois quarts, au sud-est', 'V', 'porte34.Porte(-1).rend()'),
  ("la pierre d'angle", 'V', "fort.angle(fort.STYLE, 'dehors, fond', 0)"), ("la pierre d'angle, devant", 'V', "fort.angle(fort.STYLE, 'dedans, devant', 1)"), ('le contrefort', 'V', 'briques.contrefort(fort.STYLE)')]),
 'escaliers': ('Escaliers (une marche fait 7 px)', [
  ('petites marches', 'V', "escaliers.fait('1')"), ('taillé dans la roche', 'V', "escaliers.fait('4')"), ('avec un palier', 'V', "escaliers.fait('6')"), ('petites marches, larges', 'V', "escaliers.fait('1', 122)"), ('avec un palier, large', 'V', "escaliers.fait('6', 122)"), ('du rempart, de face', 'V', 'fort.montee(fort.STYLE)'), ('du rempart, le long du mur', 'V', 'fort.longe(fort.STYLE)'), ("l'escalier d'intérieur", 'P', M_ % 'escalier(0, 0, 2)')]),
 'roche': ('Rochers et falaises (la roche ne se voit que de face : `kit_falaise.butte`)', [
  ('la paroi choisie', 'V', "Image.fromarray(kit_falaise.rochers()[:100, :300].astype('uint8'))"), *((f'le rocher {k}', 'P', f"rochers.ROCHERS[{k!r}]()") for k in ('1A', '1C', '1E', '2A', '2C', '2E', '3A', '3C', '4A', '4C', '4E')), ("le rocher et son arbre", 'P', "monde.rocher_arbre('2E', 3)")]),
 'arbres': ("Arbres (50 validés, ne plus y toucher ; `arbres.quel(code)` ; se coupent : 1A, 1D, 1E ; jeune : 1C)", [(k, 'V', f"arbres.quel({k!r})") for k in ('1A 1B 1C 1D 1E 1F 2A 2B 2C 2D 2E 2F 3A 3B 3C 3D 3E 3F 4A 4B 4C 4E 4F 5A 5B 5C 5E 5F 6A 6C 6D 6E 6F 7A 7B 7C 7D 7E 8A 8B 8C 8D 8E 8F').split()]),
 'sols': ('Sols et routes (`sols.matiere` : 256 × 256, sans couture ; les routes : `pave.py`, dans `monde.lieu`)', [
  *((n, 'P', f"Image.fromarray(sols.matiere({n!r})).crop((0, 0, 110, 90))") for n in ('herbe', 'prairie', 'bois', 'noire', 'marais', 'alpage', 'mont', 'champ', 'chemin', 'sable', 'poussiere')), ('la route', 'V', "Image.open(ART+'/pieces/routes.png').crop((20, 36, 270, 246))"), ('le chemin', 'V', "Image.open(ART+'/pieces/routes.png').crop((20, 400, 270, 550))"), ('le sentier', 'V', "Image.open(ART+'/pieces/routes.png').crop((520, 740, 770, 850))"), ('la pierre des routes', 'V', "Image.open(ART+'/kit/matieres/pierre-route.png').crop((0, 0, 220, 110))"), ('la borne cerclée de fer', 'V', 'borne()')]),
 'eau': ('Eau, pontons, barques, ponts', [
  ('la barque, vers le sud', 'V', "barques.barque('s')"), ('la barque, vers le nord', 'V', "barques.barque('n')"), ('la barque du port', 'V', "barques.barque('s', 1, 'port')"), ('le ponton du lac', 'V', "Image.open(ART+'/pieces/lac-pontons.png').crop((500, 90, 690, 420))"), ('le pont du port', 'V', "Image.open(ART+'/pieces/pont-du-port.png').crop((440, 300, 830, 725))"), ("le pont de bois, d'ouest en est", 'V', "Image.open(ART+'/kit/ile-porte-guilde-est.png').crop((780, 595, 975, 862))"), ('le voilier', '+', 'flotte.voilier(2)')]),
 'dehors': ('Petites pièces du dehors (le bois : `copies.py`, dessinées une fois puis copiées)', [
  ('la bûche', 'V', 'copies.buche()'), ('la souche', 'V', 'copies.souche()'), ('la branche', 'V', 'copies.branche()'), ('le piquet', 'V', 'copies.piquet()'), ('la clôture', 'V', 'copies.cloture(3)'), ('le rondin', 'V', 'copies.rondin(60)'), ('la vasque de braises', 'V', 'copies.feu()'),
  *((n, 'P', V_ % (k, s, p)) for n, k, s, p in (('le puits', 'puits', 2, 'plaines'), ('le réverbère', 'reverbere', 2, 'plaines'), ('le brasero', 'brasero', 2, 'plaines'), ("l'étal", 'etal', 1, 'plaines'), ("l'étal du port", 'etal', 1, 'port'), ("l'enclos", 'enclos', 1, 'montagnes'), ("l'épave", 'epave', 1, 'port'), ('le chantier', 'chantier', 2, 'plaines'), ('le buisson', 'buisson', 1, 'hors'), ('la tombe', 'tombe', 1, 'plaines'), ('le butin caché', 'butin', 1, 'hors'), ('le panneau', 'panneau', 1, 'plaines'), ("l'abri", 'abri', 1, 'hors')))]),
 'batiments': ("Bâtiments (`village.BATIMENTS[nom](stade, pays, var)`) : « pas mal, mais pas assez grandiose » → en reprendre les murs, les toits, les fenêtres ; chercher une autre silhouette", [
  *((f'la maison {de}, stade {s}', 'P', V_ % ('maison', s, p)) for p, de in (('plaines', 'des plaines'), ('port', 'du port'), ('montagnes', 'des montagnes')) for s in (1, 2, 3)), ('la taverne', '+', V_ % ('taverne', 2, 'plaines')), ("l'outilleur", '+', V_ % ('outilleur', 2, 'plaines')), ('le moulin', '+', V_ % ('moulin', 2, 'plaines')), ('la grange', 'P', V_ % ('grange', 1, 'plaines')), ('la cabane', 'P', V_ % ('cabane', 1, 'hors')), ('le phare', 'V', V_ % ('phare', 1, 'port'))]),
 'meubles': ('Meubles et postes (`meubles.py` : chaque fonction rend des formes, `meubles.rends` les dessine ; les ateliers validés : `atelier.py`, `moulin.py`)', [(n, e, M_ % c) for n, e, c in (
  ("l'établi de bois", 'V', 'etabli(-26, 0, 1, 1)'), ("l'établi de pierre", 'V', 'etabli(-26, 0, 1, 2)'), ("l'établi de fer", 'V', 'etabli(26, 0, -1, 3)'), ('la forge', 'V', 'forge(0, 2)'), ("l'enclume", 'V', 'enclume(0, 0)'), ('la meule', 'V', 'meule(0, 0)'), ('le bac de trempe', 'V', 'bac(0, 0)'), ('le chevalet', 'V', 'chevalet(0, 0)'), ('le coffre', 'V', 'coffre(0, 0)'), ('le coffre ouvert', 'V', 'coffre(0, 0, 1)'), ('le comptoir', 'V', 'comptoir(-37, 37, 0)'), ('le tonneau', 'V', 'tonneau(0, 0)'), ('la caisse de pierre', 'V', "caisse(0, 0, 'pierre')"), ('les bûches', 'V', 'buches(0, 0)'), ('les planches', 'V', 'planches(-13, 0)'), ('le four à pain', 'V', 'four(0, 0)'), ('le pétrin', 'V', 'petrin(0, 0, 66)'), ('la table', 'P', 'table(-30, 30, 0)'), ('le banc', 'P', 'banc(-20, 20, 0)'), ('le tabouret', 'V', 'tabouret(0, 0)'),
  ('le métier à tisser', 'P', 'metier(0, 0)'), ('le rouet', 'P', 'rouet(0, 0)'), ('la cheminée', 'P', 'cheminee(0, 0)'), ('le foudre', 'P', 'foudre(0, 0)'), ('le vaisselier', 'P', 'vaisselier(0, 0)'), ('le poêle', 'P', 'poele(0, 0)'), ("l'alambic", 'P', 'alambic(0, 0)'), ('le lit', 'P', "lit(0, 0, facades.PAYS['plaines']['tissu'])"), ('la paillasse', 'P', 'paillasse(0, 0)'), ("l'étagère", 'P', 'etagere(-18, 18, -8, 14)'))]),
 'emblemes': ('Bannières et emblèmes (la moitié dessinée, le reflet rendu, puis la lumière)', [('la bannière au renard (plaines)', 'V', "fort.etendard('plaines')")]),
 'gens': ('Les gens (`outils.tient(métier, royaume, objet, vue, palier)` ; un habitant de l\'île : `monde.Q(nom)` et `monde.pose_`) et les bêtes', [
  *((m, 'V', f"outils.tient({m!r}, {p!r}, {o!r}, 'S', 3)") for m, p, o in (('fermier', 'plaines', 'faux'), ('bûcheron', 'plaines', 'hache'), ('meunier', 'plaines', 'pelle'), ('outilleur', 'plaines', 'marteau'), ('pêcheur', 'port', 'canne'), ('mineur', 'port', 'bêche'), ('herboriste', 'port', 'serpe'), ('berger', 'montagnes', 'houlette'), ('carrier', 'montagnes', 'pioche'), ('tisserand', 'montagnes', 'aiguille'))),
  ('le garde, armure de fer', 'V', "protections.porte('garde', 'plaines', 'S', 3)"), ('le garde, sac et laine', 'V', "protections.porte('garde', 'port', 'S', 2, 2)"), ('le roi', 'V', "protections.porte('roi', 'montagnes', 'S', 0)"), ('le bandit', 'V', "combattants.bandit('bandit', 'bande_lac', 'S', 1)"), ('le mouton', 'V', 'berger.mouton()')]),
}
REFUSE = (('la muraille beige, les cinq autres familles de murs, B2 à B5', 'trop de noir, pas le style des personnages', '`archives/kit_styles.py`'), ('les murs, parois et ponts calculés en biais ou en courbe (`remparts.py`, `falaises.py`)', '« slop complet »', 'les murs sont remplacés (`fort.py`) ; les parois encore dans l\'île, à remplacer par `kit_falaise.py`'), ('la tour de guet, l\'arbre de guet (`village.guet`)', '« pas fan »', 'à refaire'), ('les tentes (`village.tente`, `repaire.tente`)', '« la texture, j\'aime pas », « les murs sont à revoir »', 'à refaire'), ('la couchette de la grotte', '« vraiment laide »', 'à refaire'), ("l'écu (`meubles.armoiries`)", '« moche »', 'la bannière au renard à la place'), ('le fond des enseignes (`facades.enseigne`, `affiche`)', '« une couleur unie un peu moche »', 'à refaire'), ('le linge (`facades.linge`)', '« à revoir »', 'à refaire'), ('les os devant l\'antre (`decor.antre`)', '« pas assez joli »', 'à refaire'), ('le feu de camp (`village.feu`)', '« évite de faire de vraies flammes, mieux vaut laisser des braises »', 'à refaire avec les braises de `copies.feu`'), ('les étoiles de l\'assommé (`vie.py`)', '« à revoir »', 'à refaire'), ('le loup et le monstre (`betes.py`)', '« robotique », « il marche à l\'envers »', 'à refaire'), ("la poule d'or (`objets.poule`)", '« pas assez stylé »', 'à refaire'), ('les têtes d\'animaux de 11 px (`remparts.BETES`)', 'le renard de 9 px : « moche », pas symétrique', 'redessiner en grand, comme `fort.TETE`'), ('la rampe lisse, l\'éventail, les rondins', 'pas retenus', 'commit f06b1cd'), ('le parapet de pierre du ponceau', '« slop » (quatre fois, 28/12)', 'le pont de bois accepté, plus petit (`ponts.py`, `plan.PETITS`)'), ('les gros blocs gris unis sur une façade', '« pas fan de cette texture » (28/12)', 'la brique de la muraille, le torchis et le bois (`facades.py`)'), ('les nodes de lapis-lazuli de la carrière', '« pas trop trop fan » (28/12)', 'les veines blanches seulement'), ('les rochers en rang sur le sol nu de la carrière', '« zone avec des ressources » (28/12)', 'des éperons soudés à la paroi (`carriere.eperon`)'), ('la meule de pierre appuyée au mur du moulin', '« super moche » (28/12)', 'des gerbes (`moulin_pont.BLES`)'), ('les sacs de farine unis', '« manque toujours de texture » (28/12)', 'le sac du meunier (`meubles.SAC`)'), ("une porte penchée sur l'angle d'une tour", '« une porte classique », de face, en haut (28/12)', '`porte34.Porte.de_face`'), ("le palier carré en haut d'un escalier, contre un mur vu de côté", '« tu pourrais couper la plateforme » (28/12)', '`fort.longe(…, bout=True)`'), ('la chèvre à trois perches de la carrière, les blocs taillés unis', '« trop simple », « pas assez de texture » (28/12)', '`grue.py`, `chantier_carriere.pierre`'))
def borne(): import pave; I = Image.new('RGBA', (40, 40)); pave.pieu(I, 20, 34, pierre=True, bague=1); return I
def points(q): I = Image.new('RGBA', (80, 80)); [I.putpixel((40+x, 60+y), c) for (x, y), c in q.items()]; return I      # un dessin donné point par point
def image(appel):
    """exécute l'appel écrit dans la table ; les modules se chargent d'après leur nom"""
    E = {'Image': Image, 'ART': ART, 'borne': borne}
    for n in {n.id for n in ast.walk(ast.parse(appel)) if isinstance(n, ast.Name)}-set(E): E[n] = importlib.import_module(n)
    if 'village' in E: importlib.import_module('decor')      # c'est lui qui ajoute ses pièces à `village.BATIMENTS`
    r = eval(appel, E); r = r[0] if isinstance(r, (tuple, list)) else r; r = points(r) if isinstance(r, dict) else r; r = r if isinstance(r, Image.Image) else Image.fromarray(np.clip(np.array(r), 0, 255).astype(np.uint8)); r = r.convert('RGBA'); return r.crop(r.getbbox())
TELS = ('arbres', 'gens', 'sols', 'roche', 'eau')      # dessinés d'un autre trait (les arbres, les gens) ou découpés dans une vue : rendus tels quels
def propre(i):
    """la pièce sans trait doublé ni trou dans son contour ; son ombre au sol, transparente, n'est pas touchée"""
    b = Image.new('RGBA', (i.width+4, i.height+4)); b.paste(i, (2, 2)); a = np.array(b); o = a[..., 3] < 200; q = a.copy(); q[o] = 0; q = np.array(ferme(affine(q))); r = np.where((q[..., 3] > 0)[..., None], q, np.where(o[..., None], a, 0)).astype(np.uint8); i = Image.fromarray(r); return i.crop(i.getbbox())
def prends(nom, tel=False):
    """une pièce de la réserve, par son nom, nettoyée (tel=True : exactement comme dans les scènes validées, qu'on ne retouche pas)"""
    s, c = next((s, c) for s, (_, L) in SORTES.items() for n, _, c in L if n == nom); i = image(c); return i if tel or s in TELS else propre(i)
def planche(sorte, large=560):
    import monde as M, arbres as A
    titre, L = SORTES[sorte]; I = [(f'{k+1}', prends(n)) for k, (n, e, c) in enumerate(L)]; I.insert(0, ('', None)); R, x = [[]], 8
    for t, i in I:
        l = max(26, i.width if i else 26)
        if x+l+10 > large and R[-1]: R.append([]); x = 8
        R[-1].append((x, t, i, l)); x += l+10
    H = [max(max(i.height if i else 34 for *_, i, _ in r), 34)+24 for r in R]; o = A.herbe(large, sum(H)+6).convert('RGBA'); y = 4
    for r, h in zip(R, H):
        for x, t, i, l in r:
            if i: o.alpha_composite(i, (x+(l-i.width)//2, y+h-22-i.height)); w = 8*len(t)+8; ecrit(o, x+(l-w)//2, y+h-20, t, 9)
            else: M.pose_(o, x+13, y+h-23, M.Q('hugo_ferrand'), 'S')
        y += h
    return o
def table():
    E = {'V': 'validé', 'P': 'vu, lui va', '+': 'lui va, en veut plus'}; o = ['# La réserve : partir d\'une pièce qui plaît déjà', '', '> **Écrit par `python3 scripts/dessin/reserve.py`, ne pas corriger ici** (corriger la liste dans le script). Les planches : `art/reserve/`, numéros sous les pièces. Dans un script : `reserve.prends("la porte de pierre")`.', '']
    for s, (t, L) in SORTES.items():
        o += [f'## {t}', f'`art/reserve/{s}.png`', '']
        if s == 'arbres': o += [', '.join(f'{k+1} = {n}' for k, (n, *_) in enumerate(L)), '']; continue
        o += ['| n° | la pièce | état | l\'appel |', '|---|---|---|---|']+[f"| {k+1} | {n} | {E[e]} | `{c.replace('|', '/')}` |" for k, (n, e, c) in enumerate(L)]+['']
    o += ["## À ne pas reprendre", '| quoi | ce qu\'il en a dit | où ça en est |', '|---|---|---|']+[f'| {a} | {b} | {c} |' for a, b, c in REFUSE]; return '\n'.join(o)+'\n'
def fais(s): i = planche(s); os.makedirs(os.path.join(ART, 'reserve'), exist_ok=True); i.convert('RGB').resize((i.width*2, i.height*2), 0).save(os.path.join(ART, 'reserve', s+'.png')); return s, i.size
if __name__ == '__main__':
    from multiprocessing import Pool
    v = sys.argv[1:] or list(SORTES)
    with Pool(min(4, len(v))) as p: [print(*r) for r in p.imap(fais, v)]
    open(os.path.join(ICI, '..', '..', '.claude', 'skills', 'pixel-art', 'reserve.md'), 'w').write(table())
