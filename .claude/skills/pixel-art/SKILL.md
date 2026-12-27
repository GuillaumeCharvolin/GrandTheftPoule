---
name: pixel-art
description: Dessiner, corriger ou assembler le pixel art de Grand Theft Poule (bâtiments, objets, décors de la v0.4). À lire avant de toucher à une image du jeu ou de montrer un essai à l'utilisateur.
---

# Le pixel art de Grand Theft Poule

Tout se dessine par du code (`scripts/dessin/`, chaque script a son mode d'emploi en tête), jamais à la main dans une image. L'utilisateur regarde et critique ; Claude dessine. Son but : « mieux vaut un graphisme sur lequel je n'aurai rien à redire que quatre ».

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
| un geste de tous les jours | `gestes.py` (assis, boire, manger, dormir), `vie.py` (se battre, tomber, porter, voler, payer), `moments.py`, `passages.py` (portes, passerelles, échelles), `chantier.py` |
| un geste de métier dehors | `bucheron`, `carrier`, `moisson`, `peche`, `cueillette`, `berger`, `marais` |
| la guerre, les monstres | `batailles.py` |
| une icône, une bête, un rond | `formes.py`, `objets.py`, `betes.py` |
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
