# Le monde : l'île, le terrain, les chemins, la vue, la nuit

**Code** : `terrain.ts` (le terrain case par case), `chemins.ts` (A*), `marcher.ts` (le joueur), `vue.ts` (qui voit quoi), `lieux.ts` (le nom de l'endroit), `donnees.ts` (lit les cartes) ; affichage : `src/game/rendu.ts`.
**Données** : `docs/donnees/cartes/` (`ile.json` et les sous-cartes `plaines`, `port`, `montagnes`, `comptoir`, `camp-lac`, `camp-montagne`, `camp-foret`) ; `node scripts/carte-ile.mjs [sous-carte]` les dessine. Tout est en coordonnées 0 à 100.
**Réglages** : `tuile`, `vitesseMarche`, `vitesseMarchePnj`, `ralentissement`, `nuit`, `portee`, `foretNoire`, `zoom`, `margeMontagne`.

## L'île
- **Ronde** : les plaines à l'est et au sud-est (château sur une presqu'île derrière ses douves, la plage d'arrivée au sud), le port autour d'une crique à l'ouest (le trône sur un palais flottant, relié par une passerelle ; les fosses de minerai dans le marécage, une par famille), les montagnes au nord (la roche est infranchissable hors des passages). Le comptoir de la guilde au carrefour du centre. Trois camps de bandits (le lac, le petit massif, la forêt noire), à l'écart des chemins.
- **Les montagnes** (retravaillées avec l'utilisateur, déc. 2026) : la ville n'a que **deux entrées, par ses flancs**. À l'ouest, **trois prés entre les montagnes** reliés par des sentiers : le pré du hameau de l'ouest, la combe (le hameau de la combe) et l'alpage en hauteur (les moutons), surveillés par une tour de guet. À l'est, **les gorges** (la « route victoire ») : la route des plaines monte en lacets, pleine de renfoncements et de cavités où les bandits s'embusquent. Le camp des montagnes est à l'intérieur des terres, relié par un bois au comptoir de la guilde. **La salle du trône est creusée dans la roche** (une règle du terrain : un bâtiment `creuse` laisse la montagne infranchissable autour de lui, sauf devant sa porte), entre les deux cascades. Au nord-est, la montagne descend jusqu'à la mer.
- **Les antres des monstres** (type `antre`, une grotte aux yeux rouges) : **des places réservées**, les monstres viendront plus tard : au-dessus de l'alpage et dans la roche voisine (flanc ouest), dans les grottes sous la porte est (flanc est), au pied du petit massif côté plaines.
- Forêts, bois, petit massif, ponts hors des villes : **à personne**. **Personne ne sait nager** (l'eau arrête tout le monde ; les barques sont du décor).
- Les toits ont la couleur du royaume (chaume, bois goudronné, lauze).

## Le terrain
- **1 case = 0,05 unité ≈ 55 cm.** Le terrain est construit au chargement depuis les cartes : la côte, les zones, les eaux, les rivières et leurs ponts, les chemins, les sous-cartes (champs, places, carrières, fosses, quais, murailles et leurs portes), les bâtiments (murs, sol, une porte du côté d'un chemin), les arbres et les sommets (jamais sur ce qui est aménagé), les panneaux.
- **La vitesse** dépend du sol (`ralentissement` : forêt dense, marais, fosse, sable). *Décidé (retours V2) : les chemins iront ×1,25 plus vite ; les PNJ les prendront.*
- Les PNJ trouvent leur chemin par **A* sur des cellules de 2 × 2 cases** (une porte de trois cases passe toujours) ; les chemins trouvés sont gardés en cache.

## La vue et la nuit
- **Trois portées** : réduite (la nuit, la forêt noire), normale, grande (les points de vue). C'est le rayon de la vue du joueur (l'écran en montre autant). **Un PNJ voit un disque devant lui** dont il est le bord, d'un diamètre égal à cette portée : **rien dans son dos**. Murs, murailles et roche coupent la vue. (Voir `loi.md` : les témoins.)
- **Les points de vue** (tours, remparts, sommets) : on y monte (E), on voit loin ; on redescend en bougeant.
- **La nuit** : la noirceur monte le soir et baisse à l'aube ; la forêt noire est un crépuscule permanent.
- *Décidé (retours V2)* : **des torches** à certains endroits éclairent autour d'elles la nuit ; d'un point de vue, on voit les endroits éclairés, pas plus loin autour de soi. La nuit est une seule couche sombre où l'on creuse la vue (et, à venir, la lumière des torches). **D'un point de vue, la nuit, on ne voit pas plus loin** (pour les PNJ aussi).

## Les lieux, les panneaux
- Le bandeau dit où l'on est (les camps ne se révèlent que de près).
- **Les panneaux** (là où un chemin entre dans une ville, un hameau, une forêt) : les lire inscrit le lieu et les chemins qui y passent sur la carte du carnet. *Retours V2 : un panneau est dans la forge (erreur de carte) ; ce qu'il révèle doit s'annoncer en grand.*

## L'éditeur de carte (`editeur.html`, code : `src/editeur/main.ts`)
- En ligne : …/v0.3/editeur.html. Il retouche **les vraies cartes** : l'île (routes, rivières, ponts et lieux, zones, lac et crique) et les sous-cartes (bâtiments, chemins et sentiers, murailles et portes, parcelles, étiquettes), plus **les torches** (`torches` dans une sous-carte ou l'île : pas encore utilisées par le jeu). Le fond est le terrain que le jeu construit à partir de ces cartes (`construireTerrain(île, sous-cartes)`), **recalculé seulement avec le bouton « 🔄 Recalculer l'île »** (c'est long ; en attendant, les traits de couleur sont à jour et le bouton dit que le fond ne l'est plus ; « Vérifier » recalcule d'abord) ; de près, le vrai dessin du jeu.
- **La côte, le lac, la crique** se redessinent point par point : au premier geste, le cercle irrégulier de l'île devient `ile.contour` (144 points) et l'ellipse d'une eau devient son `forme` (28 points) ; le jeu prend ce contour s'il existe (lissé ; la plage et les rochers restent donnés par leur direction vue du centre). L'outil **🌲 Forêt, lac, rivière…** trace une nouvelle zone (forêt, montagne, marais, prairie, champs), un lac ou une rivière.
- **📌 À placer** : une chose **nommée qui n'existe pas encore** dans le jeu (un point, une zone ou une ligne), pour dire à Claude où l'utilisateur la veut. Rangée dans `choses_a_placer` de la carte où elle tombe (`{ nom, forme: 'point' | 'zone' | 'ligne', points }`) ; **le jeu l'ignore**. Quand Claude met des cartes dans le jeu, il lit ces choses, les fait (ou les note dans la feuille de route), puis les enlève.
- **Vérifier** : les accès à pied depuis la plage (chaque porte, chaque point de vue), comme les PNJ marchent.
- Le travail reste dans le navigateur ; **télécharger** donne un fichier ; **`node scripts/appliquer-cartes.mjs <fichier>`** le met dans `docs/donnees/cartes/` (puis `npm test` : le test de l'île vérifie les accès). Si les cartes du jeu ont changé depuis les retouches, l'éditeur le dit.

## Provisoire / à venir
- **Les cartes à reprendre** (chemins incohérents avec les maisons et les ponts, chemins manquants) : **l'utilisateur les reprend avec l'éditeur de carte** (ci-dessous), Claude met ses cartes dans le jeu.
- **La carte M** pour tous (grande, les zones découvertes ; en triche, toute l'île) ; à terme, un zoom sur un endroit.
- Récolter au contact de la ressource (l'eau, l'arbre, le champ, la roche), ce qu'on peut récolter s'éclaire.
- L'ennui en route : rencontres, voyageurs, bêtes en forêt.

## Tests
`tests/ile.test.ts` (la plage, chaque bâtiment par sa porte, les camps et les points de vue atteignables, les rivières par les ponts, la passerelle, la douve, la montagne, la vitesse, le bandeau, le temps), `tests/vue.test.ts`.
