# Le monde : l'île, le terrain, les chemins, la vue, la nuit

**Code** : `terrain.ts` (le terrain case par case), `regions.ts` (à qui appartient un point), `chemins.ts` (A*), `marcher.ts` (le joueur), `vue.ts` (qui voit quoi), `lieux.ts` (le nom de l'endroit), `donnees.ts` (lit la carte) ; affichage : `src/game/rendu.ts`.
**Données** : **une seule carte**, `docs/donnees/cartes/carte.json` (décidé, déc. 2026 : `docs/audit-carte.md`), retouchée avec l'éditeur. Coordonnées 0 à 100.
**Réglages** : `tuile`, `vitesseMarche`, `vitesseMarchePnj`, `ralentissement`, `vitesseChemins`, `nuit`, `portee`, `foretNoire`, `zoom`, `margeMontagne`.

## La carte (ce que le jeu lit, et rien d'autre)
- **Le départ** du joueur (un point). **La côte** (un contour : une presqu'île, une crique, c'est la côte). **Les lacs** (des trous dans l'île : un contour). **Les rivières** (des points, une largeur, qui donne aussi la longueur des ponts). **Les ponts** (une place, un angle ; le pont-levis en est un).
- **Les zones du sol** : montagne (roche infranchissable hors des passages), prairie, forêt, forêt de colline, forêt dense (sombre, lente), marais (lent), champs, **plage** (du sable, lent), **rochers** (infranchissables). Un fin liseré de sable borde toute la côte et les lacs. Le **nom** d'une zone s'affiche dans le bandeau (et sur les panneaux des forêts).
- **Les régions** (des contours) : **ce qui est dedans appartient** à leur propriétaire (un royaume, le comptoir, un camp ; la plus petite région qui en a un l'emporte), elles donnent **la couleur des toits** et leur **nom** (le bandeau, les panneaux). Une région sans propriétaire n'est qu'un nom (il n'y a plus de hameaux : supprimés, décidé déc. 2026).
- **Les chemins** : **sentier ×1,2, chemin ×1,4, route ×1,6** la vitesse hors chemin (décidé, mesuré : aucun trajet de marchand ne traverse un camp) ; les PNJ les préfèrent (le coût d'une case de l'A* suit la vitesse). Le nom d'une **route** sert aux panneaux.
- **Les parcelles** (champ, place, quai, fosse, carrière, et **la zone libre** : ni arbre ni roche, le sous-bois s'y ouvre en clairière ; un passage dans la montagne, une clairière en forêt, une cour), **les murailles** (portes, ouverte, épaisseur), **les bâtiments** (sorte, place, taille ou contour, lien `ref` vers pnj.json, palier de départ, qui y dort, travail, chef, creusé dans la roche). **Une embuscade appartient au camp le plus proche.** La tournée des herboristes passe par les coins d'herbes hors des camps.
- **Le poste de guet** et **la tour** sont des points de vue (le joueur y monte, E ; un PNJ qui s'y trouve voit loin ; un garde se poste dans une tour). **Les plages d'échouage** (`echouage` : les naufragés y arrivent). **Les noms** (décidé) : des références à d'autres jeux et livres **seulement quand le lieu ressemble vraiment à l'original** (Route Victoire, Route 1, le Pays de Dun, les Monts Brumeux, Le Poney Fringant), sinon des noms simples. **Les torches** (pas encore éclairées par le jeu) ; **les choses à placer** (📌, pour l'éditeur seulement).

## L'île
- Les plaines à l'est (le château sur sa presqu'île, reliée par le pont-levis ; la plage d'arrivée au sud-est), le port à l'ouest (le trône sur un palais flottant ; les fosses de minerai, une par famille), les montagnes au nord (la roche est infranchissable hors des passages). Le comptoir de la guilde au carrefour du centre. Trois camps de bandits (le lac, le petit massif, la forêt noire), à l'écart des chemins.
- **Les montagnes** (retravaillées avec l'utilisateur, déc. 2026) : la ville n'a que **deux entrées, par ses flancs**. À l'ouest, **trois prés entre les montagnes** reliés par des sentiers : le pré du hameau de l'ouest, la combe (le hameau de la combe) et l'alpage en hauteur (les moutons), surveillés par une tour de guet. À l'est, **les gorges** (la « route victoire ») : la route des plaines monte en lacets, pleine de renfoncements et de cavités où les bandits s'embusquent. Le camp des montagnes est à l'intérieur des terres, relié par un bois au comptoir de la guilde. **La salle du trône est creusée dans la roche** (une règle du terrain : un bâtiment `creuse` laisse la montagne infranchissable autour de lui, sauf devant sa porte), entre les deux cascades. Au nord-est, la montagne descend jusqu'à la mer.
- **Les antres des monstres** (type `antre`, une grotte aux yeux rouges) : **des places réservées**, les monstres viendront plus tard : au-dessus de l'alpage et dans la roche voisine (flanc ouest), dans les grottes sous la porte est (flanc est), au pied du petit massif côté plaines.
- Forêts, bois, petit massif, ponts hors des villes : **à personne**. **Personne ne sait nager** (l'eau arrête tout le monde ; les barques sont du décor).
- Les toits ont la couleur du royaume (chaume, bois goudronné, lauze).

## Le terrain
- **1 case = 0,05 unité ≈ 55 cm.** Le terrain est construit au chargement depuis la carte : la côte, les zones, les lacs, les rivières, les routes, les parcelles, les chemins et sentiers, les murailles et leurs portes, les ponts, les bâtiments (murs, sol, une porte du côté d'un chemin), les arbres et les sommets (jamais sur ce qui est aménagé), les panneaux.
- **La vitesse** dépend du sol (`ralentissement` : forêt dense, marais, fosse, sable ; `vitesseChemins` : sentier, chemin, route).
- Les PNJ trouvent leur chemin par **A* sur des cellules de 2 × 2 cases** (une porte de trois cases passe toujours) ; les chemins trouvés sont gardés en cache.

## La vue et la nuit
- **Trois portées** : réduite (la nuit, la forêt noire), normale, grande (les points de vue). C'est le rayon de la vue du joueur (l'écran en montre autant). **Un PNJ voit un disque devant lui** dont il est le bord, d'un diamètre égal à cette portée : **rien dans son dos**. Murs, murailles et roche coupent la vue. (Voir `loi.md` : les témoins.)
- **Les points de vue** (tours, remparts, sommets) : on y monte (E), on voit loin ; on redescend en bougeant.
- **La nuit** : la noirceur monte le soir et baisse à l'aube ; la forêt noire est un crépuscule permanent.
- *Décidé (retours V2)* : **des torches** à certains endroits éclairent autour d'elles la nuit ; d'un point de vue, on voit les endroits éclairés, pas plus loin autour de soi. La nuit est une seule couche sombre où l'on creuse la vue (et, à venir, la lumière des torches). **D'un point de vue, la nuit, on ne voit pas plus loin** (pour les PNJ aussi).

## Les lieux, les panneaux
- Le bandeau dit où l'on est : **la plus petite région ou zone nommée** qui contient le joueur (les camps ne se révèlent que de près : leur région est petite).
- **Les panneaux** (là où une route nommée entre dans une région nommée ou une forêt nommée) : les lire inscrit le lieu et les chemins qui y passent sur la carte du carnet. *Retours V2 : un panneau est dans la forge (erreur de carte) ; ce qu'il révèle doit s'annoncer en grand.*

## L'éditeur de carte (`editeur.html`, code : `src/editeur/main.ts`)
- En ligne : …/v0.3/editeur.html. **Il montre tout ce que le jeu lit, et seulement ça** (un calque par sorte d'élément) ; la sélection est un formulaire avec les seuls champs utiles (et ce que la chose fait dans le jeu). Outils : sentier/chemin/route, zone/lac/rivière, région, parcelle, muraille (et ses portes), bâtiment, pont, torche, 📌 à placer.
- Le fond est le terrain que le jeu construit (`construireTerrain(carte)`), **recalculé avec le bouton « 🔄 Recalculer l'île »** ; les grandes surfaces (côte, régions, zones) se prennent par leur bord.
- **Pour dessiner la carte** (décidé avec l'utilisateur, déc. 2026) : **l'emplacement du palier 3** de chaque sorte (assez large : les assets en 3/4 devront y rentrer ; au-dessus, la place du dessin en 3/4, 0,6 fois la profondeur, signalée quand elle monte sur un voisin), **le côté de la porte** au choix (`porte` : le jeu le respecte ; en 3/4, plutôt en bas), les emplacements qui se chevauchent en rouge ; **les ponts** à leur vraie longueur (en rouge s'ils n'enjambent pas d'eau) ; **🧭 Trajet** : le chemin qu'un PNJ prendrait entre deux points, sa durée en heures de jeu, les embuscades croisées ; **les embuscades** avec leur rayon et un trait vers leur camp ; **les régions** teintées par propriétaire ; **les panneaux** calculés et **la portée des points de vue** ; **🔍 Contrôler la carte** : les accès à pied, les emplacements, les ponts, les portes en haut, ce qu'il faut à chaque royaume (place, étal, taverne, caserne, siège, un puits) et à chaque camp (feu, butin, lits, deux embuscades), les herbes hors de la forêt noire, les liens vers pnj.json, les 📌 qui attendent. Des objets « à venir » se posent déjà (points de vue, coins de ressource, abris, butin, épave, lumières).
- **📌 À placer** : une chose **nommée qui n'existe pas encore** dans le jeu (point, zone ou ligne) ; **le jeu l'ignore** ; Claude les fait, ou les note, puis les enlève.
- **Vérifier** : les accès à pied depuis le départ (chaque porte, chaque point de vue).
- Le travail reste dans le navigateur ; **télécharger** donne un fichier ; **`node scripts/appliquer-cartes.mjs <fichier>`** écrit `carte.json`. Si la carte du jeu a changé depuis les retouches, l'éditeur conseille de repartir d'elle (sinon le travail de Claude serait écrasé).

## Provisoire / à venir
- **Les cartes à reprendre** (chemins incohérents avec les maisons et les ponts, chemins manquants) : **l'utilisateur les reprend avec l'éditeur de carte** (ci-dessous), Claude met ses cartes dans le jeu.
- **La carte M** pour tous (grande, les zones découvertes ; en triche, toute l'île) ; à terme, un zoom sur un endroit.
- Récolter au contact de la ressource (l'eau, l'arbre, le champ, la roche), ce qu'on peut récolter s'éclaire.
- L'ennui en route : rencontres, voyageurs, bêtes en forêt.

## Tests
`tests/ile.test.ts` (la plage, chaque bâtiment par sa porte, les camps et les points de vue atteignables, les rivières par les ponts, la presqu'île et son pont-levis, la montagne, la vitesse, le bandeau, le temps), `tests/vue.test.ts`.
