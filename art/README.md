# Les dessins de la v0.4

Rien de tout cela n'est encore dans le jeu. Tout est dessiné par `scripts/dessin/` ; une nouvelle image se range seule dans son dossier, d'après son nom (`base.art_`).

| Dossier | Dedans | État |
|---|---|---|
| **`reserve/`** | **les pièces acceptées, par sorte et numérotées** : portes, muraille, escaliers, roche, arbres, sols, eau, dehors, bâtiments, meubles, emblèmes, gens | on part d'elles pour toute nouveauté |
| `kit/` | les planches de pièces en cours : la muraille, la falaise, les escaliers, la porte de trois quarts ; **`ile-*.png` : des coins de l'île à taille réelle** (28/12) : moulins, champs, marécage, carrière, antre, cascade, chêne géant, falaise de la guilde, portes, place forte (vide dedans) | planches acceptées le 27/12 ; `ile-*` : à valider |
| `plan/` | le plan de la nouvelle île et ses détails | validé |
| `pieces/` | des coins de l'île à taille réelle : routes, ponts, pontons, parois | routes, barques, pont du port, montagne : validés ; murs et parois : à refaire avec le kit |
| `batiments/` | les ateliers, tavernes, maisons, palais (dedans) et les façades (dehors) | ateliers validés ; façades : pas assez grandioses, à reprendre une par une |
| `gestes/` | les métiers, les gestes de tous les jours, la guerre (animés) | les métiers et le combat validés ; les scènes (mariage, raid…) refusées, aux archives |
| `gens/` | les têtes, les tenues, les bandes, les sacs, les protections | validés |
| `nature/` | les arbres, les rochers, ce qui se récolte | validés |
| `ile/` | l'ancienne carte habillée, de jour, de nuit, animée | remplacée par le nouveau plan ; pour les ambiances |
| `ecrans/` | l'écran du jeu, les panneaux, le carnet, le titre, les icônes | vus |
| `poule-d-or/` | la poule d'or animée (la paonne), son image dans le sac ; l'oiseau de feu et son gif avec le titre (`bande_annonce.py`) | la paonne est choisie ; le reste, pour le plaisir |
| `patrons/` | **les dessins de l'utilisateur** (`rendus/`) et les zones envoyées pour qu'il les redessine (`exemples/`) | ne jamais écraser |
| `archives/` | les essais, les choix passés ; **`archives/refuses/`** : ce qu'il a refusé ou ce qui a été remplacé, dans le même sous-dossier qu'avant (2/1/2027) | pour ne pas les reproposer |

**Les vues montrées** (`kit/ile-*.png`) : `python3 scripts/dessin/vues.py [noms]`, toujours avec le même cadre.

**Les marchés** (`kit/marche-*.png`, les trois paliers) : `place.py` ; les puits, l'ourse, la barque chargée : `python3 place.py pieces kit/places-pieces.png` ; les marchandises de chaque royaume : `denrees.py` ; les jets d'eau, gardés pour les animations : `kit/fontaines-jets.png`.

**La place forte des plaines** (`kit/ile-place-forte.png`, ses pièces : `reserve/place-forte.png`) : `chateau.py` (le château, en deux couches), `cour_du_roi.py` (les jardins, le terrain d'exercice, les sols), `rempart.py` (la matière et les morceaux de la muraille pour toutes ces maisons), `tresor.py` (le trésor, palier 3), `cachot3.py` (le cachot, palier 3), `dortoir3.py` (le dortoir, palier 3), `maisons_du_roi.py` (ses paliers 1 et 2, à refaire), `cachot.py`, `dortoir.py` ; leurs plans d'intérieur : `interieurs.py` (`plan/interieurs-plaines.png`) ; **la taverne du chêne** (`archives/refuses/kit/ile-taverne-chene.png`, refusée le 2/1) : `taverne_chene.py`. Les bâtiments finis, par palier : `batiments/*-plaines-{1,2,3}.png` ; où sont les choses : `plan.py` (`PLACES`, `COEURS`).

**Un coin de l'île, c'est** `scripts/dessin/monde.py`, qui lit `plan.py` (où sont les choses) et pose : `falaises.py` et `rives.py` (relief, eau), `lac.py`, `ponceaux.py`, `ponts.py`, `moulin_pont.py`, `bourg.py` (maisons ordinaires), `champs.py`, `carriere.py`, `marecage.py`, `antre.py`, `arbre_roche.py`, `seve.py`, `cachettes.py`, `guet.py`.
