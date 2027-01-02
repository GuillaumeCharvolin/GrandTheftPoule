---
name: pixel-art
description: Dessiner, corriger ou assembler le pixel art de Grand Theft Poule (bâtiments, objets, décors de la v0.4). À lire avant de toucher à une image du jeu ou de montrer un essai à l'utilisateur.
---

# Le pixel art de Grand Theft Poule

Tout se dessine par du code (`scripts/dessin/`, chaque script a son mode d'emploi en tête), jamais à la main dans une image. L'utilisateur regarde et critique ; Claude dessine. Son but : « mieux vaut un graphisme sur lequel je n'aurai rien à redire que quatre ».

## Les fautes qu'il corrige sans arrêt (1/1/2027) : à relire avant chaque dessin ET avant de montrer
> Son constat sur les cinq graphistes : de la 3D qui rend les objets bizarres, trop de traits noirs, une eau sans texture, et presque rien de repris de ce qui est validé. Les règles existaient, noyées dans `critiques.md`. **Cette liste passe avant tout le reste.**

1. **Reprendre avant de dessiner.** Avant la première ligne de code, écrire la **liste de reprise** : chaque chose de la scène (puits, poutre, enclume, tombe, mur, eau, drapeau…) et la pièce validée d'où elle vient. Regarder les planches `art/reserve/*.png` **avec les yeux**, pas seulement la liste ; puis `grep` dans `scripts/dessin/`, et les lieux déjà validés (place forte, ville des montagnes, marchés). Une chose existe : on la prend (`reserve.prends`), entière ou un morceau. Elle n'existe pas : on part de la plus proche, et on dit ce qu'on y a pris. Une pièce « vu, pas validé » ne compte pas.
   *La preuve : au village abandonné, le puits a été refait à neuf, avec une eau plate, et critiqué, alors que cinq puits validés sont dans la réserve (`dehors.puits`). Validé ne veut pas dire intouchable : s'il critique une pièce reprise (l'enclume, « manque de détail »), on l'améliore dans la réserve, pour tous.*
2. **Pas d'objet neuf fabriqué en 3D.** `volumes.py`, `sculpture.py`, `masse.py` servent à **poser les pièces validées** qui en viennent déjà (meubles, puits, pontons…), pas à inventer un objet : le résultat est un bloc lisse, une poutre en tube, une boîte. Un objet neuf se dessine à plat, de face, à la taille du jeu, à partir des morceaux d'une pièce validée. Si la 3D est inévitable (un bâtiment), ses faces reçoivent les matières validées (briques, tuiles, planches), jamais un ton uni.
3. **Un seul trait noir.** Un pixel, fermé, et un seul là où deux choses se touchent. Deux murs collés : pas de fente, le même mur va jusqu'au trait. Pas de trait à l'intérieur d'une matière (les joints sont sombres, pas noirs). Mais une petite chose a aussi son contour (les épées du village n'en avaient pas).
4. **L'eau a toujours sa matière**, même au fond d'un puits : `sols.matiere('eau')` (rivière, mer, puits), `fontaines.nappe` ou `meubles.liquide` (bassins). L'ombre du bord au fond et à gauche, deux ou trois reflets courts. Jamais un aplat bleu, jamais une eau inventée.
5. **Le sol et la hauteur.** Aucun arbre, buisson ou objet sur un changement de hauteur. L'ombre d'un bord tombe sur le sol **d'en dessous**, décalée de la hauteur, pas comme si tout était au même niveau.
6. **Chaque brique se lit.** Deux pierres voisines n'ont pas le même ton, sinon elles fondent en un tas.
7. **Rien qui trompe le joueur.** Une tombe, un trésor, une pièce qui sert dans le jeu ne devient pas du décor. **Pas de coffre dehors** (R, 2/1/2027 : « c'est trop lié à des mécaniques ») : tonneaux, sacs ou caisses à la place. Dedans, un coffre seulement là où l'on pourra vraiment stocker.
8. **Un creux a un dedans** (R, 2/1/2027 : « cette critique revient très souvent, tu oublies de faire les textures à l'intérieur des objets creux »). Porte, fenêtre, lucarne, arche, cheminée, caisse, tonneau, tronc, ruine sans toit : jamais un aplat noir ou gris-bleu, même sombre. On y voit la matière du dedans, trois ou quatre tons plus foncée : la paroi du fond et ses pierres ou ses planches, le sol qui entre, plus clair près du bord. **Une porte ou une fenêtre vue de face reste simple : le cadre, et ce qu'on voit derrière, c'est tout.** Pas de bande sur le côté pour montrer l'épaisseur du mur (R, 2/1/2027 : « ce truc à gauche, je suis pas sûr de comprendre ce que c'est […] plus compliqué que ce que je veux »). Une vitre a ses carreaux et un reflet. Modèles : `tresors.creux` (caisse, tonneau), `dehors.puits` (la paroi), `cachot3.creux` (une arche). **Faire la liste de tous les creux de la scène et les regarder un par un, agrandis.**

### Prendre son temps (R, 2/1/2027)
> « Ils ne prennent pas assez de temps pour faire de jolies choses, surtout quand on passe l'étape du brainstorm […] mieux vaut prendre son temps que d'être refusé plusieurs fois […] il faut être sûr que je vais dire oui […] ne pas attendre ma review, surtout sur des aspects logiques : les perspectives, les layers. »

- **Deux temps, à ne pas confondre.** *L'idée* : des esquisses rapides, plusieurs, pour choisir. *Le vrai dessin*, dès qu'il a choisi : plus aucune hâte. Dire à chaque revue lequel des deux c'est.
- **Le vrai dessin se fait un bâtiment (ou un objet) à la fois**, palier 3 d'abord, pas un lieu entier d'un coup. C'est comme ça que la place forte et la cathédrale ont été validées.
- **Sa revue n'est pas un contrôle.** On ne montre que ce dont on pense : « il va dire oui ». Une faiblesse que l'on connaît se corrige avant, elle ne s'annonce pas dans le message. Seul un vrai choix de goût lui est laissé.
- **Trois passes au moins, sur l'image finale agrandie, pas sur le code.** À chaque passe : toute la vue en carreaux (`loupe.py`), écrire ce qui cloche, corriger, redessiner, **regarder de nouveau toute la vue** (une correction en casse souvent une autre). On s'arrête après une passe entière sans rien trouver, pas au bout de trois.
- **Après un « à revoir »**, pareil : on ne renvoie pas une retouche faite en cinq minutes. On corrige ses points, on cherche la même faute partout, et on refait les passes sur tout le dessin.

- **Une petite chose à la fois** (R, 2/1/2027 : ce qui avance, les ruines et les bandits, « c'est des éléments plus petits, et on bosse petite chose par petite chose »). Une revue = un seul bâtiment ou une seule pièce. S'il est grand, le couper en morceaux, une image agrandie par morceau, puis l'ensemble. Une chose répétée (une tour, une fenêtre) se valide seule d'abord. Rien d'autre ne commence avant son « ça va » ; le premier validé sert de modèle aux suivants.
- **Ce qu'il refuse ne revient pas** (R, 2/1/2027 : « petit à petit plein d'assets que j'ai invalidés reviennent »). On ne reprend que ce qui est « validé » dans la réserve ; une image d'`art/` ou un programme de `scripts/dessin/` ne prouve rien. Un dessin refusé ou remplacé va dans `art/archives/` (`git mv`, jamais supprimé) dans le même envoi que la correction, avec une ligne dans « À ne pas reprendre » (`reserve.py`).
- **Un point sans note** : écrire en une ligne, dans la réponse, ce qu'on en a compris, pour qu'il corrige d'un mot.

**La passe logique, toujours la première** (c'est là que les modèles se trompent le plus). Lister chaque paire de choses qui se touchent ou se croisent, et répondre pour chacune, en regardant l'image :
1. **Qui est devant ?** D'après le pied au sol : le plus bas à l'écran passe devant. Rien de ce qui est derrière ne dépasse, rien n'est coupé sans raison.
2. **Où est son pied ?** Chaque mur, poteau, tour, tonneau touche le sol ou un appui visible, à la bonne hauteur, avec son ombre du bon côté.
3. **La même vue partout ?** On voit le dessus et la face, jamais un côté en fuite. Les hauteurs d'un même étage sont égales ; un mur sans toit montre son épaisseur ; un creux montre son dedans.
4. **Un habitant y passe ?** En poser un : la porte, l'escalier, le passage sont à sa taille, et on comprend par où il entre, monte et sort.
5. **Comment ça tient, comment c'est arrivé là ?** Une poutre repose sur quelque chose ; un débris est tombé de quelque part, en désordre, pas rangé.

**Ensuite la passe du trait et des matières** (les huit fautes), **puis la passe du beau** : à côté d'un lieu validé (place forte, cathédrale), à la même échelle, est-ce aussi riche et aussi soigné ? Sinon, on continue.

**Avant de montrer, même une esquisse** : chaque pièce neuve, seule sur fond transparent, passe `controle.py` avec 0 défaut ; `doubles.py` sur la vue ; puis la poser **à côté de la pièce validée la plus proche, agrandie ×4**, et la refaire si elle est moins belle. La revue donne la liste de reprise en une ligne par dessin : « repris : … ; neuf : … ».
**Une critique faite à un graphiste vaut pour tous** : l'écrire ici si elle revient, sinon dans `critiques.md`, et la pousser tout de suite.

## Ce qu'on lit, quand
| Fiche | Quand |
|---|---|
| **`critiques.md`** | **toujours** : ce qui marche, ce qui rate, ses critiques par cause, ce qu'il dirait des prochaines pièces |
| **`reserve.md`** | **toujours** : les pièces déjà acceptées, avec leur appel (les planches : `art/reserve/`) |
| `gens.md` | un personnage, une tenue, un outil, un geste |
| `nature.md` | un arbre, un rocher, une falaise, de l'herbe, une route |
| `lieux.md` | un bâtiment, une salle, une muraille, un coin de l'île |

## Comment on dessine une chose, dans l'ordre
1. **L'idée en une phrase**, et à quoi ça sert dans le jeu (`docs/jeu/`). Une hésitation de conception : s'arrêter et demander.
2. **La réserve** : `reserve.prends("la porte de pierre")`. On part de la pièce la plus proche ; sa matière et ses détails, pas forcément sa silhouette.
3. **La taille**, comptée à un habitant (28 × 19 px) : `controle.TAILLES`.
4. **Un style nouveau ?** Quatre à huit versions vraiment différentes sur une planche numérotée ; il choisit ; puis des variantes ; puis seulement les angles et le reste.
5. **Une pièce, une fois** : droite, de face, à la taille du jeu. La forme, puis la lumière en 3 à 5 tons, puis le trait (`base.cerne`, `ferme`, `affine`). Ce qui se répète se copie.
6. **La machine** : `python3 scripts/dessin/controle.py piece.png` (0) ; pour une vue, `slop.py` (à comparer avec avant).
7. **La loupe** : `python3 scripts/dessin/loupe.py vue.png s.png` (tout, en carreaux) ou `… 432,380` (un point). Écrire les trois points qu'il toucherait, les corriger, recommencer (`critiques.md` §3).
8. **La page de revue** : `page_revue.py`, `page_revue_test.cjs`. Un lot de dessins finis, une question par dessin, et ce qui reste faible, dit.
9. **Son retour** : corriger la **règle** (elle est partout), revoir aussi ce qui allait bien ; une critique nouvelle va dans `critiques.md`, une pièce acceptée dans `reserve.py`. **Refusé deux fois : on ne retouche plus, on propose autre chose.** Ce qui est validé ne se retravaille pas.

## Le style, en dix lignes
- **Contour noir pur**, d'un pixel, fermé ; un seul là où deux formes se touchent ; pas autour de ce sur quoi on marche.
- **« Simple, avec des nuances »**, comme les personnages : de grandes faces presque unies, 3 à 5 tons par matière, en plages nettes qui suivent la forme. Ni dégradé, ni trame, ni pixel isolé, ni aplat cerné de plus de 6 px.
- **La lumière vient d'en haut à droite** ; coin de jour en haut à droite, coin d'ombre en bas à gauche ; l'ombre au sol part à gauche. Une ombre là où deux choses se touchent. On ne retourne jamais une image toute faite.
- Une matière = des pièces (pierre, planche, tuile) d'un ton chacune, joints sombres mais pas noirs.
- À l'écran, `x = X`, `y = Y − Z` : le plus près de nous passe devant. Un personnage : pieds au rang 36 d'une case de 32 × 40. 50 ms par image.
- **Couleurs des royaumes**, discrètes : plaines vert et or, port violet et cyan, montagnes rouge et bleu.
- Un petit reflet blanc sur ce qui est rond ou en verre ; de dos, on est plus sombre. Un liquide a sa matière (`M.liquide`).
- Les vues se montrent à un **zoom entier**. **Le hasard a une graine** : la changer change un dessin validé.
- L'écran du jeu fait 640 × 360 pixels d'art ; les lettres sont celles de `lettres.py`.

## Où est quoi
| On veut | Le script |
|---|---|
| une pièce vue de dedans (murs, sol, porte, qui passe devant qui) | `salle.py` (`Salle`), ses meubles `meubles.py`, ses volumes `volumes.py` |
| un bâtiment | `atelier`, `moulin`, `tissage`, `herboristerie`, `taverne` (et l'étage, l'auberge), `caserne`, `maison`, `palais` (les trois), `guilde`, `repaire` ; coque `navire.py`, roche `grotte.py` |
| le dehors d'un bâtiment | `facades.py` (la boîte à outils), `village.py` (à terre), `flotte.py` (navires), `decor.py` (le reste) |
| un geste de tous les jours | `gestes.py` (assis, boire, manger, dormir), `vie.py` (se battre, tomber, porter, voler, payer), `chantier.py`. **Refusés, ne pas en repartir** : les scènes de `moments.py`, `passages.py` |
| un geste de métier dehors | `bucheron`, `carrier`, `moisson`, `peche`, `cueillette`, `berger`, `marais` |
| la guerre, les monstres | le combat de `vie.py` ; **refusés** : le raid et les monstres de `batailles.py` |
| une icône, une bête, un rond | `formes.py`, `objets.py` ; **refusés** : le loup et le monstre de `betes.py` |
| le sol, l'île, une vraie minute de jeu | `sols.py`, `ile.py`, `vivre.py`, `nuit.py`, `partie.py` (données : `ile-cases.ts`, `ile-film.ts`) |
| l'écran | `lettres.py` (l'écriture), `ecran.py`, `carnet.py`, `panneaux.py`, `titre.py` |
| les outils de tous | `base.py` (`cerne`, `ferme`, `affine`, `ombre`, `art_`), `reserve.py`, `controle.py`, `loupe.py`, `slop.py`, `page_revue.py` |
| la muraille, la falaise, les escaliers, les routes, les bois | `fort.py` et `briques.py`, `kit_falaise.py`, `escaliers.py`, `pave.py`, `copies.py`, `barques.py`, `ponts.py` |
| ce qui ne sert plus | `scripts/dessin/archives/`, `art/archives/` (essais, refusés : pour ne pas les reproposer) |

**Les images** : `art/README.md` dit quel dossier contient quoi ; `base.art_(nom)` range une image toute seule d'après son nom. **Après avoir touché à un outil commun** : redessiner ce qui s'en sert et comparer pixel par pixel ; seul ce qu'on voulait changer a changé.

## Ses dessins à lui
- `art/patrons/rendus/` : **ne jamais écraser**. `2-gardes.png` est la référence des personnages ; `falaise`, `escalier`, `pilier`, `roseaux` disent sa lumière et ses matières. Regarder ses pixels (palette, contour, ombre), écrire la règle, dessiner à la bonne taille ; ne pas les coller tels quels.
- Quand il corrige une planche : le rose vif `#FF00FF` = « c'est faux ici ». Au retour, comparer pixel par pixel, dire ce qui a changé, reporter dans la pièce.
- Une image agrandie de lui : chercher la taille dont l'agrandissement au plus proche voisin redonne l'image, puis lire le centre de chaque gros pixel ; jamais de réduction lissée.
- Ses jeux HatHome et Archibald sont l'origine du style (aplats vifs, coins coupés à 45°, trait noir) ; aucun pack extérieur.
