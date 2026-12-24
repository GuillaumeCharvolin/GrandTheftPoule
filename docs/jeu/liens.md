# Le graphe des systèmes : chaque arête, sa règle, son test

> **Avant d'ajouter une mécanique** : écrire ici ses arêtes (ce qu'elle touche, la règle qui les lie, le test qui le vérifie).
> Une arête sans test est marquée **⚠️ sans test** : c'est là qu'un bug peut se cacher.
> Les règles communes (présence, une mission à la fois, rien à distance, l'or conservé) sont dans `noyau.md` : elles valent pour toutes les arêtes.

## Le dessin
```mermaid
graph LR
  Monde[Monde : terrain, chemins, vue]
  Hab[Habitants : journée, cerveau]
  Eco[Économie : objets, boutiques, faim, paie, impôt]
  Cmd[Commandes et chantiers]
  Soc[Société : âges, morts, maisons, couples, places]
  Gens[Gens : traits, relations, carnet]
  Pouv[Pouvoir : roi, intendant, capitaine, marchands]
  Loi[Loi : crimes, combat, bandes]
  Poule[Poule et cour]
  Guerre[Guerre : raids, prisonniers, paix]
  Joueur[Joueur : actions, rôles, ordres]
  Hab --> Monde
  Eco <--> Hab
  Eco --> Cmd
  Cmd --> Soc
  Pouv --> Cmd
  Pouv <--> Eco
  Soc --> Eco
  Soc <--> Gens
  Gens --> Eco
  Loi --> Monde
  Loi <--> Gens
  Loi --> Soc
  Poule --> Eco
  Poule --> Guerre
  Guerre --> Poule
  Guerre --> Soc
  Guerre --> Eco
  Guerre <--> Loi
  Guerre --> Pouv
  Poule --> Soc
  Joueur --> Soc
  Joueur --> Pouv
  Joueur --> Guerre
  Joueur --> Loi
```

## Les arêtes
| De → vers | La règle | Le test |
|---|---|---|
| Habitants → Monde | on suit ses chemins (A* sur cellules de 2×2 cases) ; on ne marche ni dans un mur ni dans l'eau ; on ne traverse une rivière que par un pont | `habitants`, `ile` |
| Économie ↔ Habitants | une course devient l'intention ; la faim fait chercher à manger ; on récolte au travail (rendement × outil × forme × traits) | `economie`, `joueur` |
| Économie → Commandes | ce qui manque à une boutique et que **personne ne vend dans le royaume** devient une commande de l'ardoise | `joueur` (commande livrée) |
| Commandes → Économie | la boutique met de côté l'or d'une commande en l'écrivant ; la livraison est payée avec ; échue, elle revient mieux payée (plafonnée) si la caisse peut ajouter la différence | `vies` (prix plafonnés), `tronc` (l'or mis de côté) |
| Commandes → Société | **la louée** (7 h-8 h) : les journaliers venus à la taverne prennent d'abord les places, puis les chantiers, puis les commandes | `chantiers` |
| Chantiers → Économie | l'ouvrier prend l'argent dans la caisse, achète au marché du royaume, rapporte ; ce qu'il porte n'est ni vendu ni rangé | `chantiers` |
| Chantiers → Société | un chantier fini : la maison grandit, une place s'ouvre, un lieu cassé retrouve son palier ; le reste d'une maison va dans son coffre | `chantiers`, `ordres` |
| Pouvoir → Chantiers | le roi bâtit avec ce qui déborde du trésor (il garde la paie jusqu'à l'impôt suivant) ; le propriétaire agrandit avec son épargne | `ordres` ⚠️ (le roi PNJ sans test direct) |
| Pouvoir → Économie (l'impôt) | l'intendant passe le soir et fait payer **ceux qu'il trouve là** (maisons, boutiques, taverne), une fois par semaine chacun ; il porte l'or sur lui, puis le dépose au trésor | `intendant`, scénario `impot` |
| Société → Pouvoir (la louée) | une maison, une place se paient à l'intendant présent à la taverne ; sans lui, pas de vente ; il porte l'or au trésor | `intendant`, scénario `acheter-maison` |
| Pouvoir → Loi | l'intendant porte l'impôt dans sa bourse : on peut le lui voler, il dépose ce qui reste | ⚠️ sans test direct (la bourse : `combat`) |
| Gens → Société (être remplacé) | celui qui choisit remplace un garde, l'intendant, ou quelqu'un d'un métier (les taverniers choisissent ensemble ; sans eux, le village vote pour les places libres), par un candidat qu'il préfère nettement ; le remplacé lui en veut | `intendant`, `lot-v03`, scénarios `remplacer`, `remplacer-metier` |
| Société → Carnet (le savoir du rôle) | devenir intendant, capitaine, tavernier, marchand du comptoir note dans le carnet ce que ce rôle sait ; à jour à son poste | `intendant` |
| Joueur → Pouvoir (l'intendant) | E devant une porte, le soir de l'impôt ; tenir la caisse à la louée ; remplir le trésor se remarque | scénario `intendant` |
| Pouvoir → Économie (la paie) | le trésor est un coffre commun : gardes, nobles, intendants y comptent leurs heures et y prennent leur part le soir (plafonnée) ; l'absent garde ses heures | `audit` (le joueur garde et sa part) |
| Pouvoir → Places | des gens impayés → le roi ferme des places de garde ou de chevalier ; de quoi payer d'avance → il en ouvre ; une place fermée ne s'annonce pas | `roles`, scénario `roi-nombre` |
| Famille → Cour | noble par son père ; seuls les nobles deviennent chevalier, intendant, roi (plus un noble : le village vote) | `roles`, scénario `cour-eteinte` |
| Société → Économie | un mort : tombe (ses affaires, là où il est tombé) ; ses boutiques et son étal se détachent ; son argent de chantier tombe avec lui | `audit` (tombe) |
| Société → Économie (naissance, lits) | le cadeau de naissance passe des parents à l'enfant ; le lit de la taverne se paie en y arrivant | ⚠️ sans test direct |
| Société ↔ Gens | les couples se font entre gens qui s'apprécient ; celui qui choisit pour une place juge les traits et son avis | `gens` |
| Gens → Économie | sans rien à manger ni argent, on va demander à quelqu'un qui nous apprécie ; le don rapproche | ⚠️ sans test direct |
| Loi → Monde (la vue) | un crime n'existe que s'il est vu : les témoins voient devant eux, pas à travers les murs ; on vole de dos | `vue` |
| Monde (butins) → Économie | l'or des butins enterrés compte dans l'or de départ ; il passe à qui le déterre (sur place) | scénario `butin`, `audit` (l'or) |
| Monde (abris) → Joueur | dormir dans une grange, un abri, une paillasse, la tente ou la cabane d'un camp : gratuit, mieux que par terre | scénario `butin` |
| Monde (carte) → Carnet | un panneau inscrit sa grande zone, sauf les lieux cachés (les camps) ; on découvre un lieu caché en y entrant ; d'en haut, on voit les alentours | `decouverte`, scénario `decouverte` |
| Monde (lumières) → Loi | la nuit, dans la lumière on voit et l'on est vu comme de jour : un vol sous une lanterne se voit de loin | scénario `nuit` |
| Monde (hauteurs) → Loi | un garde de ronde sur quatre veille en haut d'une tour de son royaume (il voit loin, de jour) ; l'œil prévient le joueur | scénario `guet` |
| Loi ↔ Gens | le courageux, le fort, le garde, le bandit rendent les coups ; les autres fuient ; les bandits ne dénoncent pas | `combat` |
| Loi → Gens (les actes) | frapper, voler, tuer, défendre : un souvenir à la victime (si elle le sait), aux témoins, et à son cercle (conjoint, proches), qui l'apprend de leur bouche ; un témoin assommé ne dit rien ; rendre un coup n'est pas frapper | `relations`, scénario `cercle` |
| Pouvoir → Gens (servir) | l'impôt payé, le service : un souvenir (« il paie l'impôt », « il sert le royaume ») | ⚠️ sans test direct |
| Gens → Joueur (aborder) | le soir, le joueur est tiré comme les autres : on trinque, on bavarde, on se dispute avec lui (une ligne en bas, et pourquoi) ; parler, une fois par jour, c'est bavarder | scénario `dispute` |
| Gens → Habitants (écouter) | parler à quelqu'un l'arrête (réaction « écouter ») ; une urgence, son plan qui change, ou le joueur qui s'éloigne y mettent fin ; un devoir ou une rancune le fait refuser ; écouter n'interrompt pas son travail (`enCours` : il garde son comptoir, sa boutique reste ouverte) | `relations`, `lot-v03`, scénario `ecouter` |
| Gens → Économie (de la main à la main) | on achète ce que quelqu'un porte (sauf ses outils, son épée, la poule, deux repas), au prix d'une boutique de son royaume ; ce n'est pas un vol | `relations`, scénario `acheter-porte` |
| Loi → Société | banni (3 étoiles) : poursuivi à vue, plus de commerce ni de place dans le royaume ; le roi peut pardonner | ⚠️ sans test direct |
| Bandes → Société | la misère (des jours de faim, sans maison ni place) mène à la bande la plus proche dont le chef veut ; le bandit qui a de quoi s'installer revient | `vies`, scénario `rejoindre-bande` |
| Bandes → Économie | le camp est une boutique : récolte et butin au coffre, part selon les heures, le surplus porté au marché ; un raid le pille | `bandits`, scénario `coffre-de-bande` |
| Bandes → Places | le chef choisit (traits, force, avis) ; le duel échange la place du chef et celle du vainqueur | `bandits`, scénarios `duel`, `chef-de-bande` |
| Bandes → Gens | remplir le coffre, refuser le chef, disparaître, voler les siens, battre en duel : des souvenirs ; « voleur », « a été garde », « a été bandit » changent l'avis de départ | `bandits`, `relations` |
| Bandes → Loi | tous ceux qu'on voit attaquer sont recherchés ; un duel n'est pas un crime ; voler le coffre d'une bande ne regarde qu'elle | `bandits` |
| Bandes → Joueur | le chef vient le chercher en personne ; il garde son butin ou le partage ; victime, il perd aussi des objets | `bandits`, scénario `appel-du-chef` |
| Bandes → Monde | les embuscades se tiennent sur les chemins (quatre lieux par camp, le chef tire au hasard) ; ça tombe sur qui passe | scénario `embuscade` |
| Monstres → Loi | un monstre assomme (ne tue pas) qui passe près de son antre ; qui le voit court prévenir un garde, une fois, puis se remet au travail ; le garde vient le tuer ; les gens d'armes et les nobles armés l'attaquent eux-mêmes ; à l'aube, ils rentrent | scénario `monstre` |
| Monstres → Économie | frapper un monstre use l'épée ; l'armurerie en redonne (aux gardes et aux nobles) | scénario `monstre` |
| Économie → Monde (les marchands) | tout marchand choisit sa place de marché : ce qu'elle rapporte, les prix, le temps de marche, le danger de la route ; il emporte toute sa marchandise ; il rentre le soir ; jamais chez l'ennemi | `lot-v03`, scénarios `marchand-choisit`, `marchand-libre` |
| Monde → Joueur (les murs) | rien ne se touche à travers un mur : gens (parler, frapper, voler), boutiques, coffres, réserves, ardoise (`vue.aPortee`) | `retours` |
| Joueur → Économie (son étal) | posé où il veut, ouvert quand il s'y tient ; les clients vont au marchand le plus riche de la place | `lot-v03`, scénario `etal-joueur`, route `etal` |
| Économie → Chantiers (l'étal qui part) | un marchand qui part emporte les matières que la ville attendait : c'est le danger de la route qui retient un marchand bien fourni | `chantiers` |
| Économie → Pouvoir (escorte) | le marchand chargé paie un garde en main propre ; le garde le suit jusqu'au marché ; le capitaine fixe combien de gardes escortent ; un garde près de l'embuscade fait renoncer le chef, sinon il se bat | scénario `marchand-libre`, `ordres` |
| Poule → Économie | la poule pond chaque matin **chez qui la tient** (le roi la porte au trésor) : la seule source d'or | `poule`, `audit` (l'or) |
| Poule → Dépôts | abandonnée (usure au bout), elle est un tas que le premier qui passe ramasse (pas celui qui l'a laissée) | `audit` (poule) |
| Poule → Guerre | la poule prise fâche le roi qui l'a perdue ; le royaume trop riche rend les autres jaloux ; un raid peut viser la poule ; le roi qui la tient veut la paix | `guerre` |
| Poule → Cour | rendre la poule à son roi est un haut fait | `poule` |
| Guerre → Cour (vote) | un roi capturé perd sa couronne et redevient chevalier ; seul peut être choisi qui peut agir (pas un prisonnier) | `audit` (joueur roi capturé) |
| Guerre → Présence | un prisonnier ne peut pas agir ; un soldat en raid n'est pas présent (`mission.loin`) | `audit` (invariants) |
| Guerre ↔ Loi | frapper un ennemi en guerre n'est pas un crime ; qui tombe dans un raid meurt une fois sur dix, les autres sont faits prisonniers | `audit`, `guerre` |
| Guerre → Économie | on ne commerce plus chez l'ennemi ; un raid pille le trésor, casse un lieu (il perd un palier) ; l'épée s'use en frappant, l'armurerie en redonne | `guerre`, `combat` |
| Guerre → Chantiers | le roi répare d'abord ce qu'un raid a cassé | ⚠️ sans test direct |
| Cour → Places | l'adoubement et le vote passent par les mêmes fonctions de place (`donnerPlaceAuJoueur`, `prendrePlace`) | `poule` (la cour), `audit` |
| Relations, famille → Places (vote) | la cour (nobles, chevaliers, intendant) et la bande votent : l'avis moyen des leurs, et un avantage à l'enfant et au conjoint de celui qui avait la place | `roles` |
| Places → Guerre | sans capitaine, pas de raid ; le roi en nomme un parmi ses gardes à 5 h, et le remplace s'il en préfère nettement un autre | `roles` |
| Joueur → Places | le joueur est un candidat comme les autres (choisi, voté, remplacé ; une seule place) ; quand il choisit pour une place, personne ne la donne à sa place | `audit`, `ordres` |
| Loi → Habitants (le cachot) | arrêté ou pris dans un raid, on est emmené à pied (porté si l'on est assommé) par qui nous a pris ; l'escorte tombe : libre ; la saisie se fait en arrivant ; la cellule est commune (on s'y parle) ; la même règle pour le joueur et les PNJ | `cachot`, scénarios `assomme-garde`, `cellule` |
| Joueur → Monde (le temps) | éveillé, le temps est toujours normal ; il ne file qu'endormi ou assommé ; on choisit ses heures de sommeil ; réveillé en sursaut si on le frappe, si un garde ou des bandits viennent | `cachot`, `joueur`, scénarios `sommeil`, `crocheter` |
| Joueur ↔ Production (les gestes) | la durée d'une barre = ce que mettrait un PNJ (métier, outil, traits, fatigue) ÷ `gestes.joueur` : un seul chiffre ; l'effort suit le travail fait | `joueur`, `tronc` (travailler), scénario `travail` |
| Loi → Économie (l'arrestation) | arrêté, le joueur comme un PNJ perd son or et ses affaires, pas l'essentiel (`garder.ts`), en arrivant au cachot : l'or au trésor (porté par le garde ; sans garde PNJ, au coffre des saisies, où l'intendant vient le chercher), les affaires au coffre des saisies de la caserne, la poule au roi | `lot-v03` (la saisie), `audit` |
| Joueur → Chantiers | chez lui, au coffre, il fait agrandir sa maison : le même chantier que celui d'un PNJ | `lot-v03`, scénario `agrandir-maison` |
| Joueur → Économie (les contenants) | un coffre, une réserve, son étal, les saisies, une tombe : un seul panneau ; à qui c'est (soi, son conjoint, le royaume selon sa charge, sa boutique) ; sinon, y prendre est un vol | `tronc` (à qui c'est), scénarios `roi-tresor`, `tresor` |
| Joueur → Économie (le collègue) | à son poste dans une boutique, le joueur tient la boutique ouverte ; chaque barre pleine est une heure de collègue (elle fabrique, elle compte) ; il prend sa part de la caisse en s'arrêtant | `tronc` (le collègue), scénario `collegue` |
| Guerre → Habitants → Loi (l'alerte) | un habitant qui voit un raid court prévenir un garde (la règle commune) ; prévenu, le garde court au raid et crie « aux armes » ; ceux qui défendent le royaume et l'entendent accourent | scénario `guerre`, `tests/guerre` |
| Vue → Loi, Monstres, Guerre (le garde voit) | un garde agit sur ce qu'il voit, à la portée de sa vue (loin, du haut d'une tour) : un recherché, un monstre, un ennemi | scénario `guet-monstre` |
| Commandes → Chantiers (la louée) | embauché au chantier (payé à l'heure), un journalier lâche sa commande : elle revient libre sur l'ardoise | scénario `chantier` |
| Loi → Monde (les maisons) | la maison d'un autre est fermée quand elle est vide ou la nuit : le joueur n'y entre pas ; crocheter (le mini-jeu) : une goupille ratée s'entend, et qui voit faire dénonce | `audit` (maison fermée la nuit), `cachot` (la serrure), scénarios `maison`, `crocheter` |
| Guerre → Présence (l'escorte) | le prisonnier suit celui qui l'a pris jusqu'au cachot ; si l'escorte ne peut plus agir, il est libre | ⚠️ sans test direct (scénario `raid-bandits`) |
| Joueur → Économie (la fatigue) | dormir dans un lit repose tout ; le lit de la taverne se paie sur place à la taverne ; fatigué, on récolte moins | `audit` (travailler en accéléré) |
| Joueur → Pouvoir | le joueur roi décide en allant voir son capitaine (guerre, paix, raids) ou son intendant (impôt, bâtir) | `ordres` |
| Joueur → Loi | le roi (joueur ou PNJ) est au-dessus des lois dans son royaume : ses gardes ne le font pas rechercher ; ailleurs, si | `audit` (le roi au-dessus des lois) |
| Sauvegarde → tout | tout l'état est dans `Monde`, en données ; les branchements se refont au chargement | `sauvegarde`, `audit` (en pleine guerre) |
