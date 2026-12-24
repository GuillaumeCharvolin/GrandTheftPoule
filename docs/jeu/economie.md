# L'économie : objets, récolter, fabriquer, boutiques, prix, faim, paie, impôt, l'or

**Code** : `objets.ts` (le sac, les piles), `production.ts` (les recettes, qui récolte quoi, ce que l'île consomme), `economie.ts` (boutiques, prix du jour, courses, faim, paie, impôt, ponte), `marchands.ts` (où poser son étal, commercer sur la route), `garder.ts` (ce qu'on garde), `depots.ts` (tombes, coffres).
**Réglages** : `economie` (cases des sacs, journée, **rendements par métier**, **prix de base**, besoins, stocks, marges, paliers d'outil, usure, épée, armurerie, faim, paie, impôt, ponte…), `depots`. *Chaque chiffre y a son calcul en commentaire.*
**Ce qui fait foi sur l'équilibre** : rien n'est encore équilibré (décidé : les fonctionnalités d'abord). Le diagnostic : `LONGS=1 JOURS=300 npx vitest run tests/longs/economie` (où est l'or).

## Les objets et le sac
- Pas de poids : **des cases et des piles** (5 bûches, 20 gerbes…). Les sacs : poches 6, besace 12, sac 18, sac de marchand 30. On garde toujours une case libre (pour pouvoir acheter à manger). Les œufs d'or ne sont pas des objets : ils sont dans la bourse.
- Les repas, du moins au plus nourrissant : poisson + herbes < mouton + herbes < pain < pain + poisson < pain + mouton. La poule prend une case.
- **Les outils à trois paliers** (bois < bois + pierre < bois + pierre + fer) : ils s'usent en travaillant (`dureeOutil`) ; cassé, on travaille à la main (×`palier[0]`). L'outil se « prend en main » (un seul à la fois). *Pas encore d'emplacement visible « équipé » (retours V2).*
- **L'épée** s'use **en frappant** (`dureeArme` coups), jamais toute seule ; cassée, le garde va en prendre une à l'armurerie de sa caserne.

## Récolter, fabriquer
- **Récolte = rendement du métier × palier de l'outil × forme × traits** (décidé ; **sans aucun lien avec ce qui se consomme** : si on récolte trop d'une chose, on baisse son rendement de base). Les rendements sont écrits à la main (`economie.recolte`).
- Les métiers : fermier (blé), pêcheur (poisson), berger (mouton), bûcheron (bûches), carrier (pierre), mineur (minerai), herboriste (herbes, lin : tournée en forêt le matin, puis boutique). Les camps de bandits récoltent (le lac pêche, la forêt cueille, le massif garde des moutons). Le journalier coupe du bois à la main.
- **Fabriquer** (`RECETTES`) : tout le monde peut tout faire soi-même, lentement ; le spécialiste, à son atelier, plus vite (selon le palier du lieu). Le meunier moud et fait le pain ; l'outilleur fait les outils (plaines seulement) ; l'armurier les épées (port seulement) ; le tisserand les besaces.

## Les boutiques
- **Une boutique est à ceux qui y travaillent** (pas de patron, décidé) : chacun y compte ses heures ; le soir, ceux qui sont là se paient dans la caisse au-delà d'une réserve. **Le trésor et le camp d'une bande marchent pareil** (24/12, `eco.coffres`).
- **Ce qu'on garde** (24/12, `garder.ts`, une seule règle pour les gens et les coffres) : ce dont on a besoin ; le reste est en trop, et peut se vendre. Une boutique garde une part de ce qu'elle fabrique pour ses clients.
- **Le marché** d'un royaume : **les étals des marchands** à côté du puits de la place (déc. 2026) (l'étal d'un marchand est à lui : sa caisse est sa bourse) ; au comptoir, l'étal de l'auberge.
- **L'armurerie** de chaque caserne : elle ne vend rien ; le capitaine la tient et la garnit chaque matin (budget pris au trésor).
- Une boutique achète ce dont elle a besoin (ses recettes), le marché tant qu'il a de la place. Le matin, un tenancier va se ravitailler ; l'après-midi, il porte le surplus au marché.
- **Le joueur, collègue dans sa boutique** (décidé, l'audit de déc. 2026) : à son poste, la boutique est ouverte ; E tenu : chaque barre pleine est une heure de travail de tenancier (elle fabrique, elle compte) ; en s'arrêtant, il prend sa part de la caisse (`partDe` : la règle des PNJ). La caisse et le stock sont aussi à lui.
- **On ne commerce qu'avec un stand tenu** (`ouverte` : quelqu'un au comptoir, ou le marchand à son étal), pour les PNJ comme pour le joueur ; arrivé devant un stand vide, on en cherche un autre. **Celui qui tient le comptoir reste jusqu'au soir** (`journee.finBoutique`) : c'est là qu'on fait ses courses. Un étal où l'on n'a rien pu vendre, on n'y retourne pas le même jour.

## Les prix du jour
Le jeu connaît les quantités : le prix part du **prix de base** et s'écarte selon le stock du royaume par rapport au stock « normal » (`stockNormal`), entre `prixMin` et `prixMax`. Une boutique paie un peu moins qu'elle ne vend (`margeAchat`, `margeVente`). Toujours des œufs entiers.

## Les courses (ce qu'un PNJ va faire en ville)
Vendre sa récolte (le soir, ou sac plein), se ravitailler, livrer le surplus, acheter à manger (après le travail ; en voyage, là où l'on est), un outil (cassé ou meilleur), une épée (un nouveau garde, à l'armurerie), aller chercher un héritage (une tombe), vendre ce qui encombre, **demander à manger** à quelqu'un qui nous apprécie (sans rien ni argent), les matières d'un chantier. **On ne vend ni ne range ce qu'on porte pour un autre.** Le marchand itinérant achète ce qui vaut plus cher ailleurs (omniscient, décidé) et remplit les commandes.
- **Les marchands** (`marchands.ts` ; 24/12 : une seule règle pour tous, ceux de place compris) : arrivé sur une place, et chaque matin à son étal, un marchand compare **rester** (ce que la place rapporte par heure d'ordinaire, partagé entre ses étals et ceux qui arrivent) et **partir** (ce qu'on lui paierait ailleurs, de quoi y racheter, y tenir son étal ; le trajet compris ; rentré avant 22 h ; jamais chez l'ennemi), moins **le danger de la route** (`risqueDeLaRoute` : un dixième de ce qu'il porte). Il replie son étal si tout tient dans son sac, ou pose le sien. Un riche reste, un pauvre bouge ; une place sans étal garde sa réputation. Chargé, il **paie une escorte** (`pouvoir.md`).
- **À qui vendre** : le plus proche ; entre les étals d'une même place, le marchand qui a le plus d'or.

## La faim et la forme
**La même règle pour tous, le joueur compris** (`fiche.ts`, décidé en déc. 2026) : la faim baisse chaque jour (`faimParJour`, × traits gourmand/sobre) ; un PNJ mange le meilleur repas du sac sous un seuil (le joueur, quand il veut : R) ; **le ventre vide, on marche moins vite et l'on perd sa forme** (la récolte avec) ; au bout d'un jour, on garde le souvenir de la faim ; **au bout de `joursAvantMort` jours, on en meurt** (le joueur aussi). Les bandits ne descendent jamais sous un plancher (décidé). **Récolter** : une seule formule pour tous (`recolteParHeure` : le geste du métier, ou à la main × l'outil × les traits × la forme et la fatigue).

## L'or : la poule, la paie, l'impôt
- **La poule pond chaque matin chez qui la tient** (seule source d'or, `ponte`). Voir `poule-cour.md`.
- **La paie** : le trésor ne paie que ceux qui le servent (garde, noblesse, intendance) ; **chacun y prend sa part le soir, selon ses heures** (voir `pouvoir.md`).
- **L'impôt** : on donne ce qu'on a au-delà d'une franchise, à un taux qui suit la richesse du royaume ; **levé par la tournée de l'intendant**, là où il passe (voir `pouvoir.md`). Au comptoir, rien (la cotisation de la guilde viendra avec la guilde).
- **Le coffre de la maison** : chez soi, on y range ce qui ne sert pas ; à court d'argent, on y reprend (or compris) de quoi vivre. **La tombe** : voir `societe.md`.

## Tests
`tests/longs/economie.test.ts` (`npm run test:longs` ; 100 jours sans joueur : personne ne meurt de faim, l'or circule), `tests/joueur.test.ts` (vendre, acheter, la besace), `tests/combat.test.ts` (l'épée et l'armurerie), `tests/audit.test.ts` (l'or conservé).
