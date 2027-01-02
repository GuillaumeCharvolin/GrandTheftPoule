# Idées en vrac

Les idées de l'utilisateur (et quelques pistes de Claude) **pas encore décidées**. Ce qui est décidé va dans `docs/feuille-de-route.md` ; ce qui est fait, dans `docs/jeu/`. (Ménage du 15/12/2026 : retirées les idées du MVP devenues sans objet ou faites : le marché honnête, la lettre du roi, bousculer le roi, l'alerte et le bannissement après un meurtre, les nominations.)

## ⚠️ Importants
- **Donner des raisons de faire le bien** : le jeu tourne trop autour de la mort et du vol ; il faut de vraies menaces pour les habitants, et un gameplay « bien » qui soit cool aussi. Déjà là : les monstres, les raids, les embuscades. Pistes restantes : la maladie (les remèdes de l'herboriste), la mauvaise récolte, l'incendie, les querelles à apaiser, un garde corrompu à démasquer.
- **La clarté pour un nouveau joueur** (à faire d'un bloc avant de faire jouer des amis) : le monde annonce ce qui se trame de façon organique (un garde qui commente, des PNJ qui parlent des événements) ; savoir qu'on est recherché sans bandeau (des regards de travers, une affiche, un garde qui te dévisage).

## Le monde
- **Des lois différentes par royaume** (« Foi, Or, Épée ») : montagnes sévères, plaines aux amendes et au travail forcé, port aux gardes corruptibles.
- **Le lore** : le naufragé est peut-être l'un de « ceux qui viennent de la mer », qui bousculent l'ordre établi.

## Les PNJ
- Des personnalités et des secrets au-delà du métier ; les rumeurs qui se déforment de bouche à oreille.
- **Ils parlent d'eux à la première personne** (« J'ai vendu… » plutôt que « Ysengrin a vendu… »).
- **Ce qu'un PNJ veut** (le brainstorm « un vrai RPG », après la v0.2) : la soirée rêvée de l'utilisateur — trouver une corne, apprendre que le capitaine la cherche, payer des tournées aux gardes qui la confisqueraient, le capitaine qui vient voir à la taverne, une belle récompense, une petite maison avec un jardin. Les ingrédients : des objets qui comptent pour certains (X veut l'objet Y) et des PNJ qui le disent ; des accès gardés selon le rang et des objets interdits ; des routines qui réagissent à une absence ; des outils sociaux simples ; une récompense qu'on dépense.

## Le joueur
- **Les savoir-faire s'apprennent auprès d'un maître** (cultiver chez un fermier, crocheter à la guilde des voleurs…) : le tutoriel se fait là ; les maîtres comptent (ils demandent quelque chose). À trancher : séparer les **gestes** (à tous : prendre, frapper, ouvrir) des **techniques** (qui s'apprennent : vol à la tire, crocheter, tuer sans bruit) ou **tout apprendre** (la piste de l'utilisateur) ; des actions acquises, pas des chiffres.
- **La mort** : un mode difficile où elle est définitive (sinon, on recommence la journée) ; **jouer son enfant** après sa mort.
- **Déplacer ou cacher un corps** (le porter, le jeter à l'eau, l'enterrer).

## Écarté de la V1 (le brainstorm de la taverne), pour plus tard
Le nombre de places d'un lieu de travail selon son palier et le patron qui embauche si une journée rapporte plus qu'elle ne coûte ; cinq modèles de journée (récolter, porter, bâtir, escorter, servir) ; la part du tavernier ; les paliers de la taverne (lits, chambres, salle des fêtes) ; le premier lit à crédit ; le journalier souvent repris qui devient ouvrier.

## Trois niveaux pour les camps de bandits (décidé le 2/1/2027, à coder après les dessins)
**R** : « 3 tiers de camp de bandits, pas de chacun de leurs bâtiments, mais au moins avoir un niveau global qui limite le nombre de bandits et qui donne un gros intérêt aux raids, car ça permet de casser leur tier, à voir ».

**Ce qui existe** : dix couchages par camp (`bandes.couchages`) ; un raid prend le chef et pille le coffre ; « casser un lieu » retire déjà un palier, chez les royaumes ; les chantiers ; un roi raide un camp après quatre embuscades contre ses gens.
**Mesuré** (v0.4, graines 1 à 3, 20 à 25 jours) : 5 bandits par camp au départ, 6 à 10 au bout de 20 à 25 jours ; le coffre est vide chaque soir (chacun prend sa part) ; un seul raid contre un camp, sur les trois parties.

**Proposé (Claude)** :
- Un niveau par camp : 6, 10 puis 14 couchages (à régler) ; le chef emmène 1, 2 puis 3 hommes en embuscade (aujourd'hui 2).
- **Monter** : le chef garde une part du butin avant le partage (nouvelle mécanique) ; quand il y en a assez, un chantier (celui des royaumes) agrandit le camp.
- **Descendre** : un raid réussi prend le chef, pille le coffre et casse un niveau. Ceux qui n'ont plus de lit partent et redeviennent journaliers (le retour qui existe déjà). Jamais sous le niveau 1 : un camp ne disparaît pas.
- **Les raids** : plus le camp est grand, moins il faut d'embuscades pour que le roi se fâche (par exemple 4, 3, 2).
- **Dessin** : **R (2/1)** : « oui je valide pour les camps, par contre pas sûr que le stade actuel soit le stade 3, c'est à voir pour chacun, faut que je regarde le nombre de places et en rajouter ou en enlever, mais les nombres me vont dans l'idée ». Chaque niveau ajoute des morceaux au même camp.
**Risques** : raids trop rares, et tous les camps finissent au niveau 3 ; raids trop fréquents, et les affamés n'ont plus de bande où aller. À mesurer sur 100 jours et plus.
