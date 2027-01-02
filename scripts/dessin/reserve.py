"""La réserve : les pièces déjà dessinées, rangées par sorte, avec l'appel exact qui les redonne. **On l'ouvre avant de dessiner quoi que ce soit** : une nouvelle porte part d'une porte qui lui plaît déjà.
python3 reserve.py [sorte…] → art/reserve/<sorte>.png (une planche par sorte, un habitant à côté pour l'échelle) et .claude/skills/pixel-art/reserve.md (la table) ; `reserve.prends("la porte de pierre")` rend l'image, prête à poser ou à transformer.
**Les planches ne montrent que du validé** (2/1/2027) ; une pièce neuve ou sans avis (N, P) va sur `en-attente.png`, une refusée dans `REFUSEES`. L'appel écrit dans la table est celui qui est exécuté : elle ne peut pas mentir. Une pièce de plus = une ligne ici. État : V = il l'a dit (« ça va », « validé »), P = il l'a vue sans rien en dire : **ce n'est pas un accord**, ne pas en partir sans lui demander (R, 28/12 : « fait attention car dehors.png je ne l'avais pas valider, ya beaucoup de texture que j'aime pastrop »), ? = il n'en aime pas les textures, à redessiner, + = le dessin lui va mais il en veut plus (plus grand, plus original) : bon pour la matière et les détails, pas comme modèle entier."""
import sys; sys.dont_write_bytecode = True
import os, ast, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from base import ART, ICI, affine, ecrit, ferme
F_ = 'facades.rends(facades.%s)'; M_ = 'meubles.rends(meubles.%s, (170, 130, 85, 105))'; V_ = 'village.BATIMENTS[%r](%d, %r)'
SORTES = {
 'portes': ('Portes, fenêtres, cheminées', [
  ('la porte de bois', 'V', F_ % 'porte(0, stade=1)'), ('la porte de bois et de pierre', 'V', F_ % 'porte(0, stade=2)'), ('la porte de pierre', 'V', F_ % 'porte(0, stade=3)'), ('la porte double', 'V', F_ % 'porte(0, w=30, stade=3, double=True)'),
  ('la petite porte de la muraille', 'V', 'fort.petite_porte(fort.STYLE)'), ('la grande porte et sa herse', 'V', 'fort.porte(fort.STYLE)'),
  *((f'la fenêtre et ses volets, {q}', 'V', F_ % f"fenetre(0, 14, stade=2, pays={p!r}, T=facades.PAYS[{p!r}]['tissu'], forme='large')") for p, q in (('plaines', 'aux plaines'), ('port', 'au port'), ('montagnes', 'aux montagnes'))),
  *((f'la fenêtre {n}, {m}', 'V', F_ % f"fenetre(0, 14, stade={s}, pays={p!r}, forme={f!r})") for n, f in (('étroite', 'etroite'), ('simple', 'simple'), ('large', 'large'), ('ronde', 'ronde'), ('en arc', 'arc')) for m, s, p in (('de bois', 1, 'plaines'), ('au linteau de chêne', 2, 'plaines'), ('de pierre', 2, 'montagnes'))),
  ('la porte du bateau', 'V', 'facades.rends(flotte.porte_(0, 0, 0))'), ('la cheminée de pierre', 'V', F_ % "cheminee(0, 0, 0, 30, 'plaines', 3)")]),
 'muraille': ('La muraille (choisie le 27/12 ; tout est dans `fort.py`, `Fort(coins, portes, montees).pose(c)` assemble)', [
  *((f'le mur, {q}', 'V', f"fort.pan(fort.style({p!r}), 230, 3, dehors=True)") for p, q in (('plaines', 'aux plaines (brique de terre, pierre crème)'), ('port', 'au port (brique violette, pierre de sel)'), ('montagnes', 'aux montagnes (ardoise bleue, pierre de neige)'), ('guilde', 'à la guilde (brique brune, pierre de miel)'))), ('le mur, du dedans', 'V', 'fort.pan(fort.STYLE, 230, 8)'), ('le mur de côté', 'V', 'fort.cote(fort.STYLE, 150)'), ("la tour et sa fenêtre-lampe", 'V', "fort.tour(fort.STYLE, 0, 'fenetre')"), ('la tour où un mur arrive', 'V', "fort.tour(fort.STYLE, 0, 'ronde')"), ('la tour de la porte', 'V', "fort.tour(fort.STYLE, 0, 'bannière')"),
  ('la porte de trois quarts, au sud-ouest', 'V', 'porte34.Porte(1).rend()'), ('la porte de trois quarts, au sud-est', 'V', 'porte34.Porte(-1).rend()'),
  ("la pierre d'angle", 'V', "fort.angle(fort.STYLE, 'dehors, fond', 0)"), ("la pierre d'angle, devant", 'V', "fort.angle(fort.STYLE, 'dedans, devant', 1)"), ('le contrefort', 'V', 'briques.contrefort(fort.STYLE)')]),
 'escaliers': ('Escaliers (une marche fait 7 px)', [
  ('petites marches', 'V', "escaliers.fait('1')"), ('taillé dans la roche', 'V', "escaliers.fait('4')"), ('avec un palier', 'V', "escaliers.fait('6')"), ('petites marches, larges', 'V', "escaliers.fait('1', 122)"), ('avec un palier, large', 'V', "escaliers.fait('6', 122)"), ('du rempart, de face', 'V', 'fort.montee(fort.STYLE)'), ('du rempart, le long du mur', 'V', 'fort.longe(fort.STYLE)'), ('noble, pour le mur noble (royal)', 'V', "escaliers.droit('noble', 122, 80, falaises.TONS_NOBLES)"), ('rustique, pour le mur rustique (ailleurs)', 'V', "escaliers.droit('pente', 122, 60, falaises.TONS_RUSTIQUES)"), ('le mur noble', 'V', 'falaises.mur_taille()[-60:, :220]'), ('le mur rustique', 'V', 'falaises.mur_rustique()[-60:, :220]'), ("l'escalier d'intérieur", 'V', M_ % 'escalier(0, 0, 2)')]),
 'roche': ('Rochers et falaises (la roche ne se voit que de face : `kit_falaise.butte`)', [
  ('la paroi choisie', 'V', "Image.fromarray(kit_falaise.rochers()[:100, :300].astype('uint8'))"), *((f'le rocher {k}', 'V', f"rochers.ROCHERS[{k!r}]()") for k in ('1A', '1C', '1E', '2E', '3A', '4A', '4C'))]),
 'arbres': ("Arbres (50 validés, ne plus y toucher ; `arbres.quel(code)` ; se coupent : 1A, 1D, 1E ; jeune : 1C)", [(k, 'V', f"arbres.quel({k!r})") for k in ('1A 1B 1C 1D 1E 1F 2A 2B 2C 2D 2E 2F 3A 3B 3C 3D 3E 3F 4A 4B 4C 4E 4F 5A 5B 5C 5E 5F 6A 6C 6D 6E 6F 7A 7B 7C 7D 7E 8A 8B 8C 8D 8E 8F').split()]),
 'sols': ('Sols et routes (`sols.matiere` : 256 × 256, sans couture ; les routes : `pave.py`, dans `monde.lieu`)', [
  *((n, 'V', f"Image.fromarray(sols.matiere({n!r})).crop((0, 0, 110, 90))") for n in ('herbe', 'prairie', 'bois', 'noire', 'marais', 'alpage', 'mont', 'champ', 'chemin', 'sable', 'poussiere')), ('la route', 'V', "Image.open(ART+'/pieces/routes.png').crop((20, 36, 270, 246))"), ('le chemin', 'V', "Image.open(ART+'/pieces/routes.png').crop((20, 400, 270, 550))"), ('le sentier', 'V', "Image.open(ART+'/pieces/routes.png').crop((520, 740, 770, 850))"), ('la pierre des routes', 'V', "Image.open(ART+'/kit/matieres/pierre-route.png').crop((0, 0, 220, 110))"), ('la borne cerclée de fer', 'V', 'borne()')]),
 'eau': ('Eau, pontons, barques, ponts', [
  ('la barque, vers le sud', 'V', "barques.barque('s')"), ('la barque, vers le nord', 'V', "barques.barque('n')"), ('la barque du port', 'V', "barques.barque('s', 1, 'port')"), ('le ponton du lac', 'V', "Image.open(ART+'/pieces/lac-pontons.png').crop((500, 90, 690, 420))"), ('le pont suspendu (longueur, pente, creux au choix)', 'V', 'camp_foret2.pont_seul(200, 0, 18)'), ("l'échelle de perches et de cordes", 'V', 'camp_foret2.echelle_seule(100)'), ('le pont du port', 'V', "Image.open(ART+'/pieces/pont-du-port.png').crop((440, 300, 830, 725))"), ("le pont de bois, d'ouest en est", 'V', "Image.open(ART+'/kit/ile-porte-guilde-est.png').crop((780, 595, 975, 862))"),
  *((f'l\'écueil, {n}', 'V', f"ecueils.ecueil({n!r}, {g})[0]") for g, n in enumerate(('grand', 'dent', 'moyen', 'plat', 'petit'))), ('le très gros rocher de mer', 'V', "ecueils.ecueil('geant', 0)[0]"), ('le rocher de mer haut', 'V', "ecueils.ecueil('haut', 1)[0]")]),
 'camps': ('Les camps de bandits (validés le 2/1/2027 ; les camps entiers : `camp_foret2.py`, `camp_lac2.py`, `camp_dun.py`)', [
  ('la tente à faîte', 'V', 'camp_foret2.tente2()[0]'), ('la tente ronde, en peaux', 'V', 'camp_foret2.cone()[0]'), ('la tente ronde, en lin', 'V', 'camp_foret2.cone(42, 92, 6, False, False)[0]'), ("l'entrée d'une grotte à deux lits", 'V', 'camp_dun.gueule(68, 56, 1, lits=2)[0]'), ("l'entrée d'une base, en fondu noir", 'V', 'camp_dun.gueule(84, 80, 2, chef=True, fondu=True)[0]'), ('un rocher à grotte, nu', 'V', "camp_dun.roc(camp_dun.ROCS['est'][2], 6)[0]"), ('le palier accroché à la roche', 'V', 'camp_dun.perron(-62, 62, 118)[0]'), ('le mouton, avec son trait noir', 'V', 'camp_dun.troupeau()[0]')]),
 'dehors': ('Petites pièces du dehors (le bois : `copies.py`, dessinées une fois puis copiées)', [
  *((f'la cour de travail, stade {n}', 'V', f"cours.cour('travail', {n})") for n in (1, 2, 3)), ('la bûche', 'V', 'copies.buche()'), ('la souche', 'V', 'copies.souche()'), ('la branche', 'V', 'copies.branche()'), ('le rondin', 'V', 'copies.rondin(60)'), ('la vasque de braises', 'V', 'copies.feu()'), ('la pierre fendue, sa masse et ses coins', 'V', "chantier_carriere.PIECES['fendue'](0)[0]"), ('les blocs taillés', 'V', "chantier_carriere.PIECES['blocs'](1)[0]"),
  ('le poteau', 'V', 'copies.poteau(48, 13)'), ('la clôture', 'V', 'copies.cloture(3)'), ('le buisson', 'V', V_ % ('buisson', 1, 'hors')), ('le panneau', 'V', V_ % ('panneau', 1, 'plaines')), ("l'épave", 'V', V_ % ('epave', 1, 'port')),
  *((n, 'V', V_ % (k, s, p)) for n, k, s, p in (('le brasero', 'brasero', 2, 'plaines'), ("l'abri (son toit : validé)", 'abri', 1, 'hors'))), *((f'le puits, palier {t}'+n, 'V', f'dehors.puits({t}, {p!r})') for t, p, n in ((1, 'plaines', ''), (2, 'plaines', ', aux plaines'), (2, 'port', ', au port'), (2, 'montagnes', ', aux montagnes'), (2, 'hors', ', à la guilde'))), ('la couchette', 'V', "dehors.couchette()"), *((f'un trésor : {n}'+(', ouvert' if o else ''), e, f'tresors.TOUS[{k!r}]({o})') for k, n, e in (('barrique', 'la barrique échouée', 'V'), ('tronc', 'le tronc creux', 'V'), ('wagonnet', 'le wagonnet oublié', 'V'), ('ruine', 'la brique qui bouge', 'V'), ('barque', 'la barque retournée', 'V'), ('cloche', 'la cloche tombée', 'V'), ('epouvantail', 'le gros épouvantail', 'V')) for o in (0, 1)), *((f'la marque de {n}', 'V', f"marques.sur({b!r})") for b, n in (('foret', 'la bande de la forêt (la hache)'), ('massif', "la bande du massif (le gourdin)"), ('lac', "la bande du lac (l'arête)"))), *((f"l'étal, tier {t}", 'V', f"marche.etal({t})") for t in (1, 2, 3)), *((f"l'étal incliné, {n}", 'V', f"marche.etal34(3, {k!r}, {s}, 'ouvert', (1, 1, 1), 'tout')") for n, k, s in (('plaines', 'plaines', -1), ('port', 'port', 1), ('montagnes', 'montagnes', 1), ('guilde', 'hors', -1))), *((f'la fontaine {n}', 'V', f"fontaines.fontaine({q!r})") for q, n in (('plaines', 'au renard'), ('port', 'au vison'), ('montagnes', "à l'ours"), ('guilde', 'à la balance'))), ('le chêne en bac', 'V', "place.arbre('plaines')"), ('le sapin en bac', 'V', "place.arbre('montagnes')"), ('le pin en bac', 'V', "place.arbre('port')"), ("l'ancre du port", 'V', 'place.ancre()'), ("l'ours de l'esplanade du trône", 'V', 'place.ours_pierre()'), ("l'ardoise du chef de la guilde", 'V', 'place.tableau()'), ("l'ourse et son petit", 'V', 'place.ourse()'), ('la barque chargée', 'V', "barques.barque('n', 3, 'port')"), *((f'des marchandises : {n}', 'V', f'denrees.piece({k!r})') for k, n in (('bois', 'le bois'), ('paille', 'la paille'), ('lin', 'le lin'), ('farine', 'la farine'), ('pierres', 'les pierres taillées'), ('chariot', 'la charrette de pierres'), ('viande', 'la viande'), ('laines', 'la laine'), ('sechoir', 'le poisson qui sèche'), ('poisson', 'le poisson'), ('ail', "l'ail des ours"))), ("l'arbre d'une place au premier niveau", 'V', 'place.arbre_nu()'), ("l'étal sans marchand", 'V', "marche.etal(3, 'port', 'ferme')"), *((f"l'étal de la guilde, tier {t}", 'V', f"marche.comptoir({t})") for t in (1, 2, 3)), ('les caisses', 'V', 'marche.tas(0)'), ('la charrette et ses sacs', 'V', 'marche.charrette()'), ('la tombe : la dalle', 'V', "dehors.tombe(1, 'montagnes')"), ("l'échafaudage de perches (stade 1)", 'V', 'dehors.chantier(1)'), ("la charpente (stade 2)", 'V', 'dehors.chantier(2)'), ("l'échafaudage à escalier (stade 3)", 'V', 'dehors.chantier(3)'), ('le lampadaire', 'V', "dehors.reverbere(1, 'plaines')"), ("le lampadaire, dans l'autre sens", 'V', "dehors.reverbere(1, 'plaines', 0, -1)")]),
 'place-forte': ('La place forte des plaines (`chateau.py`, `cour_du_roi.py` ; ses sols : `cour_du_roi.sol_…`)', [('le trésor, palier 3', 'V', 'tresor.tresor3()[0]'), ('la bassine de la poule', 'V', 'tresor.bassine(1)[0]'), ('la bassine de pierre', 'V', 'tresor.bassine(3)[0]'), ('le dortoir, palier 1', 'V', 'dortoir.dortoir(1)[0]'), ('le dortoir, palier 2', 'V', 'dortoir.dortoir(2)[0]'), ('le cachot, palier 1', 'V', 'cachot.cachot(1)[0]'), ('le cachot, palier 2', 'V', 'cachot.cachot(2)[0]'), ('le trésor, palier 1', 'V', 'tresor.tresor1()[0]'), ('le trésor, palier 2', 'V', 'tresor.tresor2()[0]'), ('le dortoir, palier 3', 'V', 'dortoir3.dortoir3()[0]'), ('la grande fenêtre de taverne', 'V', 'dortoir3.grande_fenetre()'), ('le cachot, palier 3', 'V', 'cachot3.cachot3()[0]'), ('la grille d\'une cellule', 'V', 'Image.fromarray(cachot3.porte_cellule())'), ('le portail : arc, herse, vantaux', 'V', 'Image.fromarray(rempart.arche(84, 90))'), ('la grille des coffres', 'V', "Image.fromarray(rempart.arche(84, 74, 'coffres', 'basse', rails=(77, 37, 7)))"), ('le guichet', 'V', "Image.fromarray(rempart.arche(88, 97, 'paie', None, k=.42))"), ('la petite fenêtre des tours', 'V', 'Image.fromarray(rempart.fente())'), ('le petit drapeau des plaines', 'V', "barques.pavillon('plaines')"), ('le château, palier 3', 'V', 'chateau.chateau()[0]'), *((n, 'V', f'cour_du_roi.PIECES[{k!r}]()[0]') for k, n in (('parterre', 'le bac de fleurs du roi'), ('arbre_roi', "l'arbre en bac du roi"), ('bronze', 'le renard couronné'), ('puits_roi', 'le puits du roi'), ('mat_roi', 'le drapeau du jardin'), ('banc', 'le banc de pierre'))), *((n, 'V', f'terrain.PIECES[{k!r}]()[0]') for k, n in (('tribune', 'la tribune du roi'), ('armes', "l'abri des armes"), ('homme', "l'homme de paille"), ('cible1', 'la cible'), ('butte', 'le mur des cibles')))]),
 'ville-montagnes': ('La ville des montagnes (`trone.py` ; la cathédrale : `cathedrale.py`, `cathedrale_paliers.py`, `ile_tresor.py`, ses sols : `art/kit/ile-tresor-sol*.png`)', [('le château des montagnes', 'V', 'trone.prete()[0]'), *((f'la cathédrale du trésor, palier {k}', 'V', f"Image.open(ART+'/kit/ile-tresor-corps{x}.png')") for k, x in ((1, '-1'), (2, '-2'), (3, '')))]),
 'batiments': ("Bâtiments (`village.BATIMENTS[nom](stade, pays, var)`) : « pas mal, mais pas assez grandiose » → en reprendre les murs, les toits, les fenêtres ; chercher une autre silhouette", [
  *((f'la maison {de}, stade {s}', 'V', V_ % ('maison', s, p)) for p, de in (('port', 'du port'), ('montagnes', 'des montagnes')) for s in (1, 2, 3)), ('le toit de terre cuite, les maisons (le toit seul)', 'V', V_ % ('maison', 2, 'plaines')), ('le toit de bardeaux, les métiers et la guilde', 'V', V_ % ('auberge', 2, 'hors')), ('le toit de planches, les granges et les moulins (le toit seul)', 'V', V_ % ('grange', 2, 'plaines')), ('le toit de tuiles vertes, ce qui est au roi', 'V', V_ % ('caserne', 2, 'plaines')), ('la taverne', 'V', V_ % ('taverne', 2, 'plaines')), ('le phare', 'V', V_ % ('phare', 1, 'port'))]),
 'meubles': ('Meubles et postes (`meubles.py` : chaque fonction rend des formes, `meubles.rends` les dessine ; les ateliers validés : `atelier.py`, `moulin.py`)', [(n, e, M_ % c) for n, e, c in (
  ("l'établi de bois", 'V', 'etabli(-26, 0, 1, 1)'), ("l'établi de pierre", 'V', 'etabli(-26, 0, 1, 2)'), ("l'établi de fer", 'V', 'etabli(26, 0, -1, 3)'), ('la forge', 'V', 'forge(0, 2)'), ('la meule', 'V', 'meule(0, 0)'), ('le bac de trempe', 'V', 'bac(0, 0)'), ('le chevalet', 'V', 'chevalet(0, 0)'), ('le coffre', 'V', 'coffre(0, 0)'), ('le coffre ouvert', 'V', 'coffre(0, 0, 1)'), ('le comptoir', 'V', 'comptoir(-37, 37, 0)'), ('le tonneau', 'V', 'tonneau(0, 0)'), ('la caisse de pierre', 'V', "caisse(0, 0, 'pierre')"), ('les bûches', 'V', 'buches(0, 0)'), ('les planches', 'V', 'planches(-13, 0)'), ('le four à pain', 'V', 'four(0, 0)'), ('le pétrin', 'V', 'petrin(0, 0, 66)'), ('la table', 'V', 'table(-30, 30, 0)'), ('le banc', 'V', 'banc(-20, 20, 0)'), ('le tabouret', 'V', 'tabouret(0, 0)'),
  ('le métier à tisser', 'V', 'metier(0, 0)'), ('le rouet', 'V', 'rouet(0, 0)'), ('la cheminée', 'V', 'cheminee(0, 0)'), ('le foudre', 'V', 'foudre(0, 0)'), ("l'alambic", 'V', 'alambic(0, 0)'), ('le lit', 'V', "lit(0, 0, facades.PAYS['plaines']['tissu'])"))]),
 'emblemes': ('Bannières et emblèmes (la moitié dessinée, le reflet rendu, puis la lumière)', [('la bannière au renard (plaines)', 'V', "fort.etendard('plaines')"), ('la bannière au vison (port)', 'V', "fort.etendard('port')"), ("la bannière à l'ours (montagnes)", 'V', "fort.etendard('montagnes')"), ("la bannière à l'abeille (guilde, en attendant un vote)", 'V', "fort.etendard('guilde')")]),
 'poule': ("La poule d'or : la paonne, 14 px, la moitié de quelqu'un (`poule_anime.image('paonne', vue, animation, t)` : marcher, picorer, affoler, pondre ; huit directions)", [
  *((f'la paonne, {n}', 'V', f"Image.fromarray(poule_anime.image('paonne', {v!r}, 'marcher', 1))") for n, v in (('de face', 'S'), ('de profil', 'E'), ('de dos', 'N'))), ('la paonne, dans le sac', 'V', 'objets.paonne()')]),
 'gens': ('Les gens (`outils.tient(métier, royaume, objet, vue, palier)` ; un habitant de l\'île : `monde.Q(nom)` et `monde.pose_`) et les bêtes', [
  *((m, 'V', f"outils.tient({m!r}, {p!r}, {o!r}, 'S', 3)") for m, p, o in (('fermier', 'plaines', 'faux'), ('bûcheron', 'plaines', 'hache'), ('meunier', 'plaines', 'pelle'), ('outilleur', 'plaines', 'marteau'), ('pêcheur', 'port', 'canne'), ('mineur', 'port', 'bêche'), ('herboriste', 'port', 'serpe'), ('berger', 'montagnes', 'houlette'), ('carrier', 'montagnes', 'pioche'), ('tisserand', 'montagnes', 'aiguille'))),
  ('le garde, armure de fer', 'V', "protections.porte('garde', 'plaines', 'S', 3)"), ('le garde, sac et laine', 'V', "protections.porte('garde', 'port', 'S', 2, 2)"), ('le roi', 'V', "protections.porte('roi', 'montagnes', 'S', 0)"), ('le bandit', 'V', "combattants.bandit('bandit', 'bande_lac', 'S', 1)"), ('le mouton', 'V', 'berger.mouton()')]),
}
REFUSEES = {      # des pièces de la réserve qu'il ne veut plus voir (revue du 2/1/2027) : leur appel reste écrit, `prends` les refuse, `tout=True` seulement s'il le demande
 'la maison des plaines, stade 1': "village.BATIMENTS['maison'](1, 'plaines')",
 'la maison des plaines, stade 2': "village.BATIMENTS['maison'](2, 'plaines')",
 'la maison des plaines, stade 3': "village.BATIMENTS['maison'](3, 'plaines')",
 "l'outilleur": "village.BATIMENTS['outilleur'](2, 'plaines')",
 'le moulin': "village.BATIMENTS['moulin'](2, 'plaines')",
 'la grange': "village.BATIMENTS['grange'](1, 'plaines')",
 'la cabane': "village.BATIMENTS['cabane'](1, 'hors')",
 'des marchandises : la ferraille': "denrees.piece('ferraille')",
 'le mât et sa bannière': 'marche.mat()',
 'le voilier': 'flotte.voilier(2)',
 "l'enclume": 'meubles.rends(meubles.enclume(0, 0), (170, 130, 85, 105))',
 'le vaisselier': 'meubles.rends(meubles.vaisselier(0, 0), (170, 130, 85, 105))',
 'le poêle': 'meubles.rends(meubles.poele(0, 0), (170, 130, 85, 105))',
 "l'étagère": 'meubles.rends(meubles.etagere(-18, 18, -8, 14), (170, 130, 85, 105))',
 'le rocher 2A': "rochers.ROCHERS['2A']()",
 'le rocher 2C': "rochers.ROCHERS['2C']()",
 'le rocher 3C': "rochers.ROCHERS['3C']()",
 'le rocher 4E': "rochers.ROCHERS['4E']()",
}
EXEMPLES = (      # des images entières dont on peut s'inspirer, avec ce qu'il y refuse
 ('les intérieurs (`batiments/` : maison, maison longue, taverne et son étage, auberge, guilde, herboriste, tisserand, meunier, outilleur, caserne, château, donjon, palais ; tous les paliers)', '« Ya beaucoup de bonne chose sur ces dessins […] le reste doit pouvoir servir d\'exemple »', 'le vaisselier, le poêle, l\'enclume, l\'étagère, l\'ancre au sol, les balances, les bannières à losange, les paillassons de la guilde, le tapis rouge ou violet du trône (le vert va)'),
 ('les écrans (`ecrans/`) : les cadres, le carnet, les icônes', '« J\'aime bien l\'interface »', 'tout le décor derrière (toits de paille, moulin, puits, étal)'),
 ('les marchés des plaines et du port, le quai du port, les fontaines, les marchandises (`kit/`)', 'pas touchés : deuxième revue (2/1/2027)', 'la ferraille'),
 ('les bateaux-maisons (`batiments/facades-navires.png`)', '« sont pas horrible comme source d\'inspiration mais bon, sont pas parfait » (2/1/2027)', 's\'en inspirer, ne pas les copier'),
 ('l\'intérieur des repaires du lac et du Pays de Dun, la planche des meubles, les sols (`batiments/repaire-*`, `batiments/meubles.png`, `nature/sols.png`)', 'pas touchés : troisième revue (2/1/2027)', 'l\'enclume, le soufflet, les outils au mur, le panier vide, l\'étagère, le poêle, l\'ancre au sol'),
 ('le bois (`ile/ile-vit-bois.gif`)', '« sauf 47 le bois on peut tout enlever »', 'rien'),
)
REFUSE = (      # une ligne par refus : deux graphistes peuvent en ajouter sans se gêner
 *((n, '« non », revue « on garde ou on jette ? » (2/1/2027)', 'refusée : en partir d\'une autre, validée') for n in REFUSEES),
 ('les scènes animées : les échanges, le voleur, entrer, la barque, monter, l\'embuscade, la veillée, le mariage, l\'adoubement, la poule rendue, le raid, l\'écran de titre', 'touchées une par une, troisième revue (2/1/2027)', 'à refaire ; gardés : le combat (`gestes/combat.gif`), la promenade de la poule'),
 ('les vieux modèles du port et des montagnes : le phare court, le puits, l\'étal à rayures, la tour de guet (`facades-port`, `facades-montagnes`)', '« tout ce qui à été validé en mieux ailleurs, […] l\'ancien modèle dégage » (2/1/2027)', 'les pièces de la réserve, du même nom'),
 ('dans les ateliers : les outils au mur (`meubles.panneau`), le soufflet (`meubles.soufflet`), le panier vide (`meubles.panier`)', '« ça », « ça si c\'est vide », troisième revue (2/1/2027)', 'un panier plein va ; le reste, à refaire'),
 ('le trésor dans la grotte, derrière les cascades', '« tout », troisième revue (2/1/2027)', 'abandonné'),
 ('les grandes balances d\'or posées au sol de la guilde (`meubles.romaine`)', 'touché, pas validé : deuxième revue (2/1/2027)', 'un objet plus petit, sur le comptoir (`meubles.comptoir`)'),
 ('les bannières unies à losange, à barre dorée (`meubles.banniere`)', 'touché, pas validé : deuxième revue (2/1/2027)', 'l\'étendard avec la bête du royaume (`fort.etendard`)'),
 ('les longs paillassons des deux portes de la guilde (`salle.Salle.tapis`, côtés)', 'touché, pas validé : deuxième revue (2/1/2027)', 'à refaire'),
 ('l\'ancre grise posée sur le plancher (`meubles.ancre`)', 'touché, pas validé : deuxième revue (2/1/2027)', 'l\'ancre du port (`place.ancre`)'),
 ('le long tapis à carreaux devant le trône, rouge ou violet (`palais.py`)', 'touché, pas validé : deuxième revue (2/1/2027)', 'le tapis des marches du roi, un filet d\'or (`chateau.tapis`)'),
 ('la taverne dans le chêne (`taverne_chene.py`)', 'touché, pas validé : deuxième revue (2/1/2027)', 'la taverne validée de la réserve'),
 ('les maisons des parcelles à bâtir (`chantier.py`, la planche)', 'touché, pas validé : deuxième revue (2/1/2027)', 'l\'animation du chantier (`batiments/chantier.gif`), gardée'),
 ('la vue de la porte nord de la guilde (`vues.py`), la vue de la forêt noire (`communes.py`)', 'touché, pas validé : deuxième revue (2/1/2027)', 'les pièces validées : la muraille de la guilde, les arbres noirs'),
 ('les paysages d\'avant la nouvelle carte (`paysages.py`, `ile-vit-*`)', 'touché, pas validé : deuxième revue (2/1/2027)', 'seul le bois est gardé (`ile/ile-vit-bois.gif`)'),
 ('le vieux moulin à roue, le vieux puits à toit de paille, le vieil étal, derrière les écrans', 'touché, pas validé : deuxième revue (2/1/2027)', '`dehors.puits`, `marche.etal` ; le moulin, à refaire'),
 ('les tours du cachot des montagnes à six cellules claires ; une porte sur leur flanc', "« les barreaux, les cages sont moches », « une porte ici n'a aucun sens, on ne voit pas la porte » (2/1/2027)", 'la grande grille de face, refusée aussi (« les barreaux, toujours pas fan », 2/1/2027) ; la fenêtre carrée, redessinée (`cachot_tours.fen`), à valider'),
 ('une tour posée sur un rocher ordinaire', '« travailler une roche exprès pour poser les trucs dessus » (2/1/2027)', 'une roche à replat (`cachot_tours.replat`), et quatre autres, validées (`cachot_tours.roche_de`)'),
 ('un bâtiment en forme de bête ou d\'objet (le cachot-renard, l\'œuf de verre géant)', '« c\'est partir trop loin » (29/12)', 'une architecture : une masse énorme, des tours, un pont, une cour sur le toit (`maisons_du_roi.py`)'),
 ('une pièce sortie d\'un ensemble validé (le tas de bois tout seul)', '« elle fonctionnerait pas, je l\'ai valider dans un ensemble » (28/12)', 'l\'ensemble entier : `cours.cour(\'travail\', stade)`'),
 ('un cercle de fer dans une caisse', '« la roue en fer c\'est pas très explicite » (28/12)', 'des outils qu\'on reconnaît : une hache, une pioche (`denrees.outils_`)'),
 ('une peinture bleue sur le visage, des griffes sous les yeux', '« ça fait comme des pleurs » (28/12)', 'du violet, du rouge, une cicatrice, des boucles d\'oreilles (`accords.teintes`)'),
 ('l\'eau figée qui tombe d\'une fontaine', '« ça fera trop bizarre » tant que rien ne bouge (28/12)', 'des bassins pleins ; les jets à part (`fontaines.jets_`)'),
 ('les côtés rabattus de l\'épouvantail ouvert', '« la couture ne s\'ouvre pas de ce côté » (28/12)', 'il s\'ouvre le long de sa couture (`tresors.epouvantail`)'),
 ('un grand ours sculpté, réaliste ; des statues peluches aux gros yeux', '« ça n\'a pas à être menaçant / guerrier », « pas mignon pour être mignon, c\'est élégant et subtil » (28/12)', 'le masque et le corps droit du renard (`sculpture.py`)'),
 ('l\'ours sur un rocher, l\'eau sous ses pattes', '« on ne comprend pas trop d\'où sort l\'eau » (28/12)', 'des gradins, une bouche de bronze, une vasque (`fontaines.montagnes`)'),
 ('deux caisses claires empilées', '« font slop », « de carton » (28/12)', 'des caisses de planches clouées (`marche.caisse_`)'),
 ('l\'œuf fêlé, marque du Pays de Dun', '« je voulais le gourdin » (28/12)', 'le gourdin (`marques.py`)'),
 ('un étal d\'un royaume à la guilde', '« c\'est seulement les marchands de guilde » (28/12)', 'quatre comptoirs de la guilde (`marche.comptoir`)'),
 ('des gens assis, des enfants sur une image de présentation', '« arrête d\'utiliser des enfants », « ya pas d\'animation de s\'asseoir, n\'en fait pas »', 'des adultes debout'),
 ('un étal de plus par niveau', '« partir de 3 étales et faire +1 place sur chaque étale à chaque niveau »', 'les étals en trois tiers (`marche.py`)'),
 ('l\'enclos des moutons ; un poulailler, des poules ordinaires', '« pas ouf, ça servirait à quoi ? », « pas de poule classique dans le royaume (je veux pas que le joueur soit confus) »', 'les moutons sont libres ; une seule poule, la dorée, sur son nid'),
 ('un coffre pour tous les trésors cachés', '« ce serait mieux d\'avoir autre chose », « différents types »', 'des objets faits de main d\'homme (`tresors.py`), à choisir'),
 ('les trésors : la souche, la jarre, la dalle, le sac dans le buisson, le tas de pierres', '« super moches », « la barrique j\'aime bien l\'idée, le reste pas fan »', '`tresors.py`'),
 ('la paillasse de paille', '« les couchettes sont vraiment moches », « les lits sont jolis »', 'un lit bas de rondins, couverture tissée (`dehors.couchette`)'),
 ('les stèles, les croix, la pierre levée, le petit toit, le bouquet sur une tombe', '« la D » (28/12)', 'la dalle (`dehors.tombe`)'),
 ('de la paille, des brins, du fouillis dans un contenant vide', '« ça fait slop un peu l’intérieur »', 'une paroi qui s’enfonce, ses planches, un fond (`tresors.creux`)'),
 ('la patte de poule sur les cachettes, le tapis rouge devant les marchands de la guilde', '« ce serait le symbole des bandits ? », « tu leur fais autre chose »', '`marques.py`, `marche.couture`'),
 ('la tombe avec sa terre, son tertre', '« la terre ça me dérange »', 'la dalle dans l’herbe (`dehors.tombe`)'),
 ('le feu de camp, le rond de pierres', '« évite le feu », « les foyers pas ouf »', 'la vasque de braises, la même partout (`copies.feu`)'),
 ('le petit coffre sur l\'étal', '« pas ouf »', 'la balance et un livre de comptes (`marche.py`)'),
 ('un deuxième potager pareil quand la maison grandit ; des poules dans une cour', '« pas trop fan des champs qui deviennent deux champs », « pas de poule »', 'la cour de travail (`cours.py`)'),
 ('pour la guilde : une balance, un loup, du noir', '« trop complexe », « je préfère pas prendre un prédateur de poule », « trop différent des autres royaumes »', 'une bête qui ne mange pas les poules, une tête d\'or (`emblemes.py`)'),
 ('le mur gris noble avec l\'escalier rustique', '« ça va pas avec le mur »', 'deux murs, deux escaliers (`plan.NOBLES`)'),
 ('un très gros rocher à chaque bout de falaise', '« tu mets trop souvent le rocher »', 'seulement là où une falaise s\'écrase sur un endroit plat (`plan.EBOULIS`)'),
 ('le toit de paille des plaines', '« j\'aime pas vraiment le toit en paille »', 'quatre toits selon l\'usage (`couvertures.USAGES`)'),
 ('les fenêtres calculées, toutes différentes ; le cadre épais de bois clair', '« fais une fenêtre, applique-toi, et ensuite tu la copies », « pas fan du contour des fenêtres »', 'une famille de cinq formes (`copies_mur.fenetre`)'),
 ('les griffes de fer de la grue, les cales sous les blocs, le toit de mousse de la cabane', '« la pince tient bizarrement la pierre », « le pied supporte du vide », « on est à la montagne »', 'deux cordes et un crochet, des blocs au sol, des lauzes'),
 ('les rochers au pied des phares, la poule dorée des moulins', '« on ne peut pas accéder au devant », « seule la poule d\'or sera dorée »', 'le phare seul, les écueils dans la mer (`ecueils.py`), une poule blanche'),
 ('la muraille beige, les cinq autres familles de murs, B2 à B5', 'trop de noir, pas le style des personnages', '`archives/kit_styles.py`'),
 ('les murs, parois et ponts calculés en biais ou en courbe (`remparts.py`, `falaises.py`)', '« slop complet »', 'les murs sont remplacés (`fort.py`) ; les parois encore dans l\'île, à remplacer par `kit_falaise.py`'),
 ('la tour de guet, l\'arbre de guet (`village.guet`)', '« pas fan »', 'à refaire'),
 ('les tentes (`village.tente`, `repaire.tente`)', '« la texture, j\'aime pas », « les murs sont à revoir »', 'les tentes des camps (`camp_foret2.tente2`, `cone`)'),
 ('la couchette de la grotte', '« vraiment laide »', '`dehors.couchette`'),
 ("l'écu (`meubles.armoiries`)", '« moche »', 'la bannière au renard à la place'),
 ('le fond des enseignes (`facades.enseigne`, `affiche`)', '« une couleur unie un peu moche »', 'à refaire'),
 ('le linge (`facades.linge`)', '« à revoir »', 'à refaire'),
 ('les os devant l\'antre (`decor.antre`)', '« pas assez joli »', '`antre.antre` (« ça va », 28/12)'),
 ('le feu de camp (`village.feu`)', '« évite de faire de vraies flammes, mieux vaut laisser des braises »', 'à refaire avec les braises de `copies.feu`'),
 ('les étoiles de l\'assommé (`vie.py`)', '« à revoir »', 'à refaire'),
 ('le loup et le monstre (`betes.py`)', '« robotique », « il marche à l\'envers »', 'à refaire'),
 ("la poule d'or (`objets.poule`)", '« pas assez stylé »', 'à refaire'),
 ('les têtes d\'animaux de 11 px (`remparts.BETES`)', 'le renard de 9 px : « moche », pas symétrique', 'redessiner en grand, comme `fort.TETE`'),
 ('la rampe lisse, l\'éventail, les rondins', 'pas retenus', 'commit f06b1cd'),
 ('le parapet de pierre du ponceau', '« slop » (quatre fois, 28/12)', 'le pont de bois accepté, plus petit (`ponts.py`, `plan.PETITS`)'),
 ('les gros blocs gris unis sur une façade', '« pas fan de cette texture » (28/12)', 'la brique de la muraille, le torchis et le bois (`facades.py`)'),
 ('les nodes de lapis-lazuli de la carrière', '« pas trop trop fan » (28/12)', 'les veines blanches seulement'),
 ('les rochers en rang sur le sol nu de la carrière', '« zone avec des ressources » (28/12)', 'des éperons soudés à la paroi (`carriere.eperon`)'),
 ('la meule de pierre appuyée au mur du moulin', '« super moche » (28/12)', 'des gerbes (`moulin_pont.BLES`)'),
 ('les sacs de farine unis', '« manque toujours de texture » (28/12)', 'le sac du meunier (`meubles.SAC`)'),
 ("une porte penchée sur l'angle d'une tour", '« une porte classique », de face, en haut (28/12)', '`porte34.Porte.de_face`'),
 ("le palier carré en haut d'un escalier, contre un mur vu de côté", '« tu pourrais couper la plateforme » (28/12)', '`fort.longe(…, bout=True)`'),
 ('la chèvre à trois perches de la carrière, les blocs taillés unis', '« trop simple », « pas assez de texture » (28/12)', '`grue.py`, `chantier_carriere.pierre`'),
 ('un chapeau posé sur un poteau de bois, quel qu’il soit', '« la couleur est pas ouf », puis « non pas fan des poteaux » (28/12)', '`copies.poteau` : équarri, la tête taillée dans le même bois, une entaille claire'),
 ('la même pierre verte pour toutes les murailles ; un champ fauché tout nu', '« faudrai une couleurs des murailles » par royaume, « un peu moche » (28/12)', '`briques.MURS`, `champs.jachere`'),
 ('un sentier qui arrive droit sur une route, des pierres coupées à son bord', '« les transitions des chemin en sentier est pas ouf » (28/12)', 'il s\'évase (`monde.routes`)'),
 ('le torchis beige taché ; des fenêtres posées sans regarder les poteaux', '« la texture beige pas ouf », « un peu chelou au niveau des fenêtres » (28/12)', 'la matière `crepi`, `moulin_pont.py`'),
)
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
def prends(nom, tel=False, tout=False):
    """une pièce validée de la réserve, par son nom, nettoyée (tel=True : exactement comme dans les scènes validées, qu'on ne retouche pas). Une pièce refusée ou pas encore validée s'arrête ici, sauf tout=True, seulement si Guillaume le demande"""
    if nom in REFUSEES:
        if not tout: raise ValueError(f'« {nom} » : refusée par Guillaume, ne pas la reprendre (voir « À ne pas reprendre » dans reserve.md)')
        s, c = '', REFUSEES[nom]
    else:
        s, e, c = next((s, e, c) for s, (_, L) in SORTES.items() for n, e, c in L if n == nom)
        if e != 'V' and not tout: raise ValueError(f'« {nom} » : pas encore validée par Guillaume, la lui montrer avant de la reprendre')
    i = image(c); return i if tel or s in TELS else propre(i)
def planche(sorte, large=560):
    import monde as M, arbres as A
    titre, L = SORTES.get(sorte) or ('En attente de son avis : ne pas reprendre', [q for _, M_ in SORTES.values() for q in M_ if q[1] != 'V']); I = [(f'{k+1}', prends(n, tout=True)) for k, (n, e, c) in enumerate(L) if sorte not in SORTES or e == 'V']; I.insert(0, ('', None)); large = max(large, max(i.width for _, i in I if i)+20); R, x = [[]], 8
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
def attente(): return [q for _, L in SORTES.values() for q in L if q[1] != 'V']
def table():
    E = {'V': 'validé', 'P': 'vu, pas validé', '?': 'pas validé, textures à revoir', '+': 'lui va, en veut plus', 'N': 'neuf, pas encore validé'}; o = ['# La réserve : partir d\'une pièce qui plaît déjà', '', '> **Écrit par `python3 scripts/dessin/reserve.py`, ne pas corriger ici** (corriger la liste dans le script). Les planches : `art/reserve/`, numéros sous les pièces. Dans un script : `reserve.prends("la porte de pierre")`.', '']
    for s, (t, L) in SORTES.items():
        o += [f'## {t}', f'`art/reserve/{s}.png`', '']
        if s == 'arbres': o += [', '.join(f'{k+1} = {n}' for k, (n, *_) in enumerate(L)), '']; continue
        o += ['| n° | la pièce | état | l\'appel |', '|---|---|---|---|']+[f"| {k+1} | {n} | {E[e]} | `{c.replace('|', '/')}` |" for k, (n, e, c) in enumerate(L) if e == 'V']+['']
    A = attente()
    if A: o += ['## En attente de son avis : ne pas reprendre', '`art/reserve/en-attente.png`', '', '| n° | la pièce | état |', '|---|---|---|']+[f'| {k+1} | {n} | {E[e]} |' for k, (n, e, c) in enumerate(A)]+['']
    o += ['## Des images entières pour exemple', '| quoi | ce qu\'il en a dit | à ne pas y prendre |', '|---|---|---|']+[f'| {a} | {b} | {c} |' for a, b, c in EXEMPLES]+['']
    o += ["## À ne pas reprendre", '| quoi | ce qu\'il en a dit | où ça en est |', '|---|---|---|']+[f'| {a} | {b} | {c} |' for a, b, c in REFUSE]; return '\n'.join(o)+'\n'
def fais(s): i = planche(s); os.makedirs(os.path.join(ART, 'reserve'), exist_ok=True); i.convert('RGB').resize((i.width*2, i.height*2), 0).save(os.path.join(ART, 'reserve', s+'.png')); return s, i.size
if __name__ == '__main__':
    from multiprocessing import Pool
    v = sys.argv[1:] or list(SORTES)+['en-attente']*bool(attente())
    with Pool(min(4, len(v))) as p: [print(*r) for r in p.imap(fais, v)]
    open(os.path.join(ICI, '..', '..', '.claude', 'skills', 'pixel-art', 'reserve.md'), 'w').write(table())
