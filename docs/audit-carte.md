# Audit de la carte : éditeur ↔ jeu (déc. 2026)

**Fait** (décisions de l'utilisateur : sentier ×1,1, chemin ×1,2, route ×1,3 ; des régions dessinées à la place des sous-cartes ; un liseré de sable + des zones plage et rochers ; la mise en ligne sans les tests). Tout est dans une seule carte, `docs/donnees/cartes/carte.json` ; les anciens fichiers sont dans `docs/archive/cartes-avant-dec-2026/`. Ce qui suit est l'état d'avant, et ce qui a été fait de chaque chose.

Demandé par l'utilisateur : « tout ce qui n'a pas d'utilité dans le code du jeu ne devrait pas être dans l'éditeur, et vice versa » ; des choses simples (un lac = un trou dans l'île ; sentier +1, chemin +2, route +3).
Pour chaque élément : **ce que le jeu en fait**, puis le verdict proposé.

## 1. Ce que les cartes contiennent et que le jeu ignore (à enlever)
| Élément | Utilité dans le code | Verdict |
|---|---|---|
| Notes, sous-titres, titres, `_lisez_moi`, `version`, `echelle`, `a_placer` (phrases) | aucune (documentation) | enlever |
| Étiquettes des sous-cartes (« hameau de l'ouest »…) et `etiquette` des zones, lieux, routes, bâtiments | aucune dans le jeu (seulement l'ancien script de dessin) | enlever |
| `nature` des routes, `note` partout | aucune | enlever |
| `drapeau` des bâtiments | **aucune** (jamais dessiné) | enlever, ou le dessiner (à décider) |
| `cacher`, `camp`, `lieux` (liste de noms) des sous-cartes | aucune | enlever |
| Lieux `cascade`, `camp`, `fosses`, `moutons`, `chateau`, `navire_trone`, `plage` | **aucune** (le jeu ne les lit pas) | enlever |
| Champs des villes : `couleur`, `maisons`, `rayon`, `murailles`, `de`, `a`, `crique`, `longueur` (pont) | aucune | enlever |
| `sens` des quais, `royaume` d'une coupe | aucune | enlever |
| Les douves (plaines) | peignaient une eau infranchissable d'une mer à l'autre pour couper la presqu'île | **enlever** : la presqu'île se dessine avec la côte, le pont-levis l'enjambe |
| La crique (ellipse + `embouchure`, le chenal) | creusait la crique et son chenal | **enlever** : la crique fait partie de la côte |
| Le cercle irrégulier (`cx`, `cy`, `r`, `presquiles`) | dessinait la côte | **enlever** : la côte, c'est le contour |

## 2. En double (à fusionner)
- **Les moulins** : un lieu de l'île (`moulin_1`…) *et* un repère des plaines au même endroit, avec le même lien → un seul bâtiment `moulin`.
- **La salle du trône** : un lieu de l'île `trone` (le jeu la pose lui-même) *et* un repère « La salle du trône » → un seul bâtiment `trone` (creusé dans la roche).
- **Le pont-levis** : le même code qu'un pont → un pont.
- **Les barques** : des lieux `bateau` (une seule est dessinée : celle dont `y > 80`, une bidouille) *et* des bâtiments `barque` → des bâtiments `barque` partout.
- **Les routes de l'île** (`ile.routes`, larges) et **les chemins des sous-cartes** (chemins, sentiers) → une seule liste : sentier, chemin, route.

## 3. Écrit en dur dans le code alors que c'est la carte (à faire venir de la carte)
| Où | Quoi | Proposition |
|---|---|---|
| `monde.ts` | **le point de départ du joueur** `(81.4, 83)` (aujourd'hui à côté de la nouvelle plage : la moitié des tests casse) | un point « départ » posé à l'éditeur |
| `editeur` | la vérification part du même point en dur | le point « départ » |
| `terrain.ts` | la plage et les rochers donnés par **des angles vus du centre** | des zones « plage » et « rochers » qu'on dessine |
| `terrain.ts` | le centre du port pour les panneaux `(21.5, 53.5)`, les rayons des villes par type | les régions (voir 4) |
| `lieux.ts` | le comptoir reconnu à `(49.8, 45)` à 3,5 près ; les noms bricolés (« bois » → « Le bois », toute autre forêt → « Le bois des plaines ») ; le massif reconnu par son identifiant | les régions et le nom des zones, tels quels |
| `habitants.ts` | **la tournée des herboristes** : 4 points en dur `(20.5, 46.5)`… (l'ancienne forêt du nord) | les coins d'herbes posés sur la carte |
| `habitants.ts` | les bergers trouvent leur bergerie en cherchant « de l'ouest » dans son nom, seulement dans les montagnes | le champ `travail` de l'enclos (comme la coupe des bûcherons) |
| `habitants.ts`, `guerre.ts`, `loi.ts` | le royaume d'un bâtiment = l'identifiant de sa sous-carte | les régions |
| `terrain.ts` | la barque échouée = un lieu `bateau` dont `y > 80` | un bâtiment `barque` |

Les **liens `ref`** vers `pnj.json` (maisons, ateliers, casernes, sièges des rois) sont de vraies données : on les garde, et l'éditeur doit les proposer dans une liste.

## 4. Ce que le jeu lit vraiment (à garder, tout éditable)
- **La côte** (un contour) ; **les lacs** (des trous : un contour, de l'eau douce) ; **les rivières** (des points, une largeur : la largeur règle aussi la longueur des ponts) ; **les ponts** (une place, un angle).
- **Les zones du sol** : montagne (roche infranchissable hors des passages), prairie, forêt, forêt de colline, forêt dense (sombre, lente), marais (lent), champs ; plus **plage** (sable, lent) et **rochers** (infranchissables). Leur **nom** s'affiche dans le bandeau et sur les panneaux d'entrée des forêts.
- **Les chemins** : sentier, chemin, route (le niveau donne la largeur et, à venir, la vitesse ; les PNJ les préféreront). Le **nom** d'une route sert aux panneaux (le carnet note les routes qui passent).
- **Les bâtiments** : sorte, place, taille (ou contour pour un enclos), `ref`, `stade` (le palier de départ d'une maison), `dort` (les lits des bandits), `travail` (ce qu'on y fait), `chef`, `creuse`. Le **nom** s'affiche pour ceux où l'on entre (enseignes, messages) et pour les embuscades (messages) ; ailleurs il ne sert à rien.
- **Les parcelles** : champs, places, quais, fosses, carrières (le nom d'un champ sert à le désigner), **clairières** et **zones libres** (on y passe dans la montagne).
- **Les murailles** : un trait, des portes (les gardes s'y postent), ouverte ou fermée, une épaisseur.
- **Les régions** (aujourd'hui les cadres des sous-cartes) : à qui appartient ce qui est dedans (royaume ou camp), la couleur des toits, le nom dans le bandeau.
- **Les torches** (pas encore utilisées par le jeu : à brancher sur la nuit, ou à cacher de l'éditeur).
- **Les choses à placer** (📌) : seulement pour l'éditeur, par choix (dire à Claude où l'on veut une chose nouvelle).
