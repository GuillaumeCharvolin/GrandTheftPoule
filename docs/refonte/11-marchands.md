# Brainstorm B4 — Les marchands et le village marchand

> **Proposition de Claude**, demandée par l'utilisateur : compléter et affiner les marchands par rapport aux mécaniques déjà décidées. Le moins de règles nouvelles possible ; chaque règle est marquée **[déjà décidé]** ou **[nouveau]**.
> Légende : en **gras**, les décisions de l'utilisateur ; en *italique*, les propositions de Claude.

## 0. Ce qui est déjà décidé autour du marchand
- **Il a sa propre routine : il achète aux artisans et va revendre dans une autre ville** (`06`).
- **Les prix sont calculés par royaume** (sinon il n'aurait aucune raison de voyager) (`06`).
- **Il prend sur l'ardoise les commandes qu'il peut remplir ailleurs, et relie ainsi les ardoises des royaumes** (`08`).
- **Il cherche une escorte s'il passe près d'un camp** (une commande d'escorte sur l'ardoise) (`05`, `08`).
- **Un peu de hasard dans le choix de sa destination** (`07`).
- **Les embuscades tombent sur qui passe**, marchand compris ; **ceux qui attaquent ne sont recherchés que pour leurs crimes vus** (`10`).
- **L'or est fixe** ; **les rôles qui ont un lieu de travail l'améliorent en trois paliers** ; **sans place, on est journalier** (`06`, `05`, `09`).
- **Le village marchand** : un micro-village au carrefour du centre, **son utilité viendra plus tard** (`cartes/ile.md`) ; il y vit **un aubergiste et des marchands itinérants** (`contenu/pnj.json`).

## 1. L'idée
***Le marchand est le seul qui fait voyager les biens d'un royaume à l'autre.*** *Il gagne sur deux choses : **les commandes qu'il remplit** et **l'écart de prix** entre royaumes. Il risque une chose : **la route**.*

## 2. Son voyage, pas à pas
| # | Règle | |
|---|---|---|
| M1 | ***Dans une ville, le matin*** *: il **livre** les commandes qu'il apporte, il **vend** ce qui se vend cher ici, et il **prend sur l'ardoise** les commandes qu'il peut remplir ailleurs.* | déjà décidé (précisé) |
| M2 | ***Il charge*** *: il achète ce qui est **bon marché ici et cher ailleurs** (d'après **les prix qu'il a vus** lors de ses derniers passages), **dans la limite de ce qu'il peut porter** (M5).* | déjà décidé + *nouveau : la limite* |
| M3 | ***Il choisit sa destination*** *: là où ses commandes l'attendent et où il vendra le mieux, **avec un peu de hasard** entre deux bonnes destinations.* | déjà décidé |
| M4 | ***Il choisit son chemin*** *: le plus court, **sauf s'il s'est fait attaquer récemment sur celui-là** (il s'en souvient) ; et **il cherche une escorte** si sa marchandise vaut plus que le prix d'une escorte.* | déjà décidé + *nouveau : le souvenir du chemin* |

## 3. Ce qui s'améliore chez lui : ce qu'il porte
*Comme le pêcheur a son bateau, **le marchand a de quoi porter**, en trois paliers (fabriqué par l'outilleur ou le constructeur, avec bois, pierre, fer)* :

| Palier | De quoi porter | Ce que ça change |
|---|---|---|
| 1 | *une hotte, sur son dos* | peu de marchandises |
| 2 | *une mule bâtée* | beaucoup plus |
| 3 | *une charrette* | énormément, mais **seulement sur les chemins** (pas en forêt) |

*Un marchand qui s'enrichit **améliore d'abord ce qu'il porte**, puis sa maison (la règle commune : améliorer sa condition).*

## 4. S'il se fait voler tout ce qu'il a
| # | Règle | |
|---|---|---|
| V1 | ***Il ne voyage pas avec tout son or*** *: **il garde ses économies dans le coffre de sa maison** (au village marchand) et ne part qu'avec sa marchandise et de quoi payer la route. **Une embuscade lui coûte son chargement, pas sa vie entière.*** | *nouveau* |
| V2 | *Assommé, il se relève (0 PV = assommé), **rentre chez lui**, reprend de l'or dans son coffre et **repart** : il a perdu du temps et de l'argent, pas son métier.* | *nouveau (découle de V1)* |
| V3 | *S'il n'a plus rien, même chez lui (ni marchandise, ni or, ni de quoi porter), **il redevient journalier** : il pourra racheter une hotte plus tard… ou, s'il souffre trop, rejoindre une bande.* | déjà décidé (le statut neutre, `09`) |
| V4 | ***Il est témoin de son propre vol*** *: il raconte l'attaque au premier garde qu'il croise ; **les bandits qu'il a vus deviennent recherchés** (et ne peuvent plus vendre au marché).* | déjà décidé (un crime vu, `10`) |
| V5 | *La fois suivante, **il évite ce chemin ou prend une escorte** (M4).* | *découle de M4* |

*Ce que ça donne* : **les marchands réagissent aux bandits sans qu'on l'écrive** ; un chemin dangereux se vide, les escortes montent, le prix des biens qui passent par là monte dans le royaume d'arrivée.

## 5. Le village marchand : à quoi il sert
*Trois utilités, qui découlent de ce qui existe déjà* :

| Utilité | Ce que c'est | |
|---|---|---|
| **La maison des marchands** | les itinérants y vivent et **y gardent leur or** (V1) ; c'est là qu'ils reviennent entre deux voyages | *nouveau (V1)* |
| **Un marché neutre** | **il n'appartient à aucun royaume** : on peut y vendre même **banni**. **C'est là que vendent les bandits recherchés** (`10`, H2) | déjà décidé |
| **L'auberge et son ardoise** | des lits, des commandes, **des escortes à prendre** au milieu de l'île | déjà décidé (l'ardoise, `08`) |

| # | Règle | |
|---|---|---|
| T1 | ***La trêve du carrefour*** *: **les bandits n'attaquent pas au village marchand**, parce que c'est là qu'ils vendent ; s'ils y attaquaient, personne n'y achèterait plus leur butin.* | *nouveau* |
| T2 | ***Pas de garde au carrefour*** *: aucun royaume n'y fait la loi (on n'y a pas d'étoiles). **La seule protection, c'est la trêve** : un lieu sûr… tant que tout le monde y a intérêt.* | *nouveau* |
| T3 | ***Le village grandit avec le commerce*** *: les marchands enrichis améliorent leurs maisons ; quand une place de marchand se libère, **l'aubergiste l'affiche**, comme le tavernier dans un royaume.* | déjà décidé (les annonces, `09`) |

## 6. Devenir marchand (joueur ou PNJ)
- *Avec **une hotte** (palier 1) **et un peu d'or**, n'importe quel journalier peut commencer* : il achète ici, il revend là-bas.
- *Ou **apprenti** dans une caravane (une annonce de place), et il reprend la caravane un jour (la relève).*
- *Pour le joueur*, c'est **une autre façon de jouer** : lire les ardoises des trois royaumes, choisir ses chemins, payer ses escortes, risquer la forêt noire.

## 7. Ce qui est nouveau (à valider)
1. **La limite de ce qu'on peut porter**, et **ce qu'on porte s'améliore** (hotte, mule, charrette).
2. **Le souvenir du chemin** où l'on s'est fait attaquer.
3. **L'or gardé au coffre**, pas sur la route.
4. **La trêve du carrefour**, et **pas de garde** au village marchand.

## 8. Questions
1. **Hotte, mule, charrette** comme paliers du marchand : d'accord ? (La mule n'est pas une de nos ressources : on la fabrique comme un objet, ou on la remplace par une brouette ?)
2. **Le marchand garde son or au coffre** et ne perd que son chargement : d'accord ?
3. **La trêve du carrefour** (les bandits n'attaquent pas là où ils vendent) : d'accord ?
4. **Les marchands locaux** (Perrine, Mahiet, Alan, qui tiennent un étal dans un royaume) : ils suivent les mêmes règles et voyagent eux aussi, ou ils restent à leur étal et achètent aux itinérants ?
