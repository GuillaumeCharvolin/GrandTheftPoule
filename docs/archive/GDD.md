# Game Design Document — Grand Theft Poule (ex-MexicanoJokerRoyal)

> **Mise à jour** : le jeu s'appelle désormais **Grand Theft Poule**. Son originalité vient de ses mécaniques (rumeurs, mensonges, justice, opinions), pas des Jokers : les **Jokers restent un objectif à très long terme**, et le MVP est « Un village » (sans Joker).

> Document vivant. Ne contient que les décisions validées.

## 1. Pitch
_Brouillon :_ un bac à sable médiéval en 2D vue du dessus, sur une île partagée entre 3 royaumes, où le monde réagit à ce que fait le joueur et où des « Jokers », des rivaux qui jouent avec les mêmes règles que lui, apparaissent selon son comportement.

## 2. Piliers du design
_Brouillon, à valider :_
1. **Le monde est une machine.** Les PNJ, les villages et les royaumes suivent des règles simples et visibles. Chaque action a des conséquences qui se propagent.
2. **Tu gagnes par la ruse, pas par les réflexes.** Le fun vient de comprendre le monde et de le détourner : rumeurs, vols, manipulation, « accidents ».
3. **Les Jokers jouent selon tes règles.** Les rivaux utilisent exactement les mêmes actions que le joueur, et peuvent lui faire ce qu'il fait aux autres.
4. **Des parties courtes et denses.** On peut devenir roi en ~2 h.
5. **Tout est organique.** Rien n'est simulé hors écran : chaque événement (bataille, livraison, message) se produit physiquement dans le monde.

## 3. Public, plateforme, contraintes
- Plateforme : PC.
- Dev solo, quelques heures par semaine, projet loisir.
- Assets : générés par IA de préférence, retouchés à la main si besoin.
- Objectif : s'amuser et explorer le dev de jeu avec Claude Code et les outils IA.

## 4. Boucle de gameplay
- Déplacement et actions simples en temps réel (vue du dessus).
- Interactions sociales (dialogue, commerce, manipulation) par menus.
- Combat secondaire, au moins au début.
- Les ambitions (roi, héros du peuple, marchand…) structurent la partie, sans quête principale scriptée.

### Structure d'une partie
- Open world sans fin imposée : devenir roi n'arrête pas la partie.
- Île **fixe, faite à la main**, petite mais dense.
- Rejouabilité par l'expérimentation : « il se passerait quoi si… ? ». Le joueur apprend le monde d'une partie à l'autre.
- Le comportement du joueur est suivi (profil) ; il alimente les réactions du monde et l'apparition des Jokers.

## 5. Mécaniques

### 5.0 Les verbes (actions de base)
- Verbes fondamentaux, partagés par le joueur, les PNJ et les Jokers : **Prendre, Poser, Attaquer, Parler, Acheter** (+ compléments à valider : Donner, Utiliser).
- **Principe central : verbe + objet + contexte → sens de l'action.**
  - Prendre ce qui n'est pas à toi = vol.
  - Poser du poison dans un plat = empoisonnement.
  - Attaquer avec une dague = assassinat ; avec une épée = combat ; avec un fouet = menace ; à mains nues = bousculer (peut faire tomber à l'eau).
- Le crime n'est pas une action mais une **interprétation des témoins**.

### 5.0b Parler
- Conversation par **menu d'intentions en arborescence** (pas de dialogue écrit, pas de LLM).
- Raconter un fait utilise la même grammaire que la mémoire : *[qui] [verbe] [cible]*. Mentir = composer un faux fait.
- Brouillon : Demander (rumeur, info sur quelqu'un, service, apprentissage) / Raconter (fait connu, fait inventé) / Proposer (échange, travail, alliance, mariage) / Menacer.

### 5.0 bis Charges actives (rôles)
- **Classe** = métier et savoir-faire. **Charge** = fonction confiée par une autorité (collecteur, capitaine, messager, garde de la porte…), qui peut être vacante.
- Le comportement vient du **rôle**, avec des probabilités par classe (ex. un fermier a x % de chances d'aller à la taverne le soir), pas de scripts par personne.
- Les charges sont **actives** : chaque sous-action est la responsabilité d'un rôle, qui doit la **demander** à quelqu'un. Ex. : le collecteur va demander à deux gardes de l'escorter ; s'il n'en trouve pas assez, il part seul.
- Les PNJ utilisent le **même verbe « Demander »** que le joueur ; une demande peut être refusée selon l'opinion, le rang, le coût et l'occupation du moment.
- Les nominations sont des demandes : une autorité nomme le candidat qu'elle estime le plus. Sans candidat, la charge reste vacante.
- Leviers pour le joueur : brouiller deux PNJ pour qu'ils se refusent des services ; vanter les mérites de quelqu'un pour qu'on le nomme ailleurs ; obtenir soi-même une charge.

### 5.0 bis Conversations
- On s'approche d'un PNJ → un **menu d'intentions en arborescence** s'ouvre.
- Le PNJ répond de façon **scriptée et courte** (oui / non + une phrase type selon sa classe).
- Pas de dialogue écrit à la main, pas de LLM.

### 5.0 ter Le temps
- **Cycle jour/nuit** qui change le gameplay (moins de témoins la nuit, taverne pleine le soir…).
- **Routines de PNJ** par classe (lever, travail, taverne, retour).
- **Semaine** : certains jours ont des événements (marché, etc.).
- Rythme rapide mais laissant aux PNJ le temps de se déplacer. Proposition : 1 jour ≈ 10 min, semaine de 5 jours (à valider).

### 5.1 Les Jokers (cœur du jeu)
- PNJ spéciaux qui jouent selon les mêmes règles et avec les mêmes actions que le joueur.
- Chaque Joker a un **objectif** et planifie des actions pour l'atteindre.
- **Cachés** : le joueur ne sait pas qui est un Joker, mais ils laissent des traces (rumeurs, événements anormaux) qui permettent d'enquêter.
- **Naissance :**
  - *Arrivée par la plage* si le joueur ne fait rien de marquant pendant un moment.
  - *Transformation d'un PNJ existant* selon les événements : **vengeance** (victime du joueur), **chaos** (a tout perdu, devient fou), **admiration** (veut imiter et dépasser le joueur).
- **Objectifs selon la naissance :**

| Naissance | Objectif |
|---|---|
| Arrivé par la plage | Une ambition tirée au hasard (roi, marchand, héros du peuple…), comme un joueur |
| Vengeance | Ruiner ou tuer le joueur, directement ou par manipulation |
| Chaos | Détruire l'ordre : guerres, empoisonnements, récoltes brûlées ; pas de cible précise |
| Admiration | Atteindre la même ambition que le joueur avant lui, ou aller plus loin |

- Un Joker peut **changer d'objectif** selon les événements (ex. admiration → vengeance s'il est trahi).

### 5.2 Mémoire et rumeurs
- Petit nombre de PNJ, tous importants.
- Chaque PNJ a sa **propre mémoire** : des faits (qui a fait quoi à qui, où, quand) et leur source (vu / entendu).
- Seuls les **témoins** savent au départ. L'information circule ensuite par **bouche-à-oreille**, quand les PNJ se rencontrent.
- **Mentir** = transmettre un faux fait. Calomnie, faux témoignage et fausses rumeurs sont des actions du jeu.
- Il n'y a pas de réputation globale : l'opinion d'un village ou d'un royaume émerge de ce que savent ses habitants.

### 5.3 Craft et savoir-faire
- Actions de base (ramasser, porter, récolter) : accessibles à tous.
- Les 3 savoir-faire (forge, bâtisse, cuisine & herboristerie) sont **binaires** (on sait ou non) et s'**apprennent auprès d'un artisan**.
- Presque tous les moyens sont possibles pour se faire enseigner (amitié, travail, paiement, menace…), à équilibrer à l'usage.
- Craft minimaliste : matériaux + atelier + savoir → produit.
- Le joueur et les Jokers peuvent eux-mêmes devenir porteurs d'un savoir-faire, et l'enseigner.

### 5.4 Mort, sauvegarde et justice
- **Mode hardcore** : mort = fin de partie.
- **Mode normal** : à la mort, choix entre recharger la **sauvegarde du début de journée** ou **revenir comme nouvel arrivant sur la plage, dans le même monde** (l'ancien personnage reste dans la mémoire des PNJ).
- **Statut légal** du joueur dans chaque royaume : **Libre → Recherché → Banni → Condamné à mort**.
  - Ce n'est pas un compteur : les autorités (roi, gardes) le décident **à partir de ce qu'elles savent** (témoins qui ont fait leur rapport).
  - L'exécution immédiate est possible (flagrant délit).
- **Procès** : un crime grave connu seulement par des rumeurs (aucun garde ne l'a vu) mène à l'arrestation, au cachot, puis à un **procès le lendemain matin**. Le juge (le roi pour un crime puni de mort, sinon le capitaine) pèse l'**accusation** (témoins oculaires, nombre de gens qui l'ont entendu dire) contre la **défense** (ce que le juge pensait de l'accusé, plus ses proches qui témoignent pour lui). Il faut deux fois plus de certitude pour condamner à mort.
- On ne croit pas du mal de ses proches : une accusation contre quelqu'un qu'on aime est rejetée.
- **Mensonges démasqués** : un innocent acquitté → ceux qui tenaient la rumeur du joueur perdent confiance en lui ; si le juge remonte la chaîne jusqu'à lui, c'est un **faux témoignage** (cachot).
- **Portes** : on n'entre dans un bâtiment que si quelqu'un d'éveillé y est ; la nuit, tout est fermé ; on peut toujours sortir. **Voler à côté d'un dormeur le réveille** (règle fixe, pas de hasard).
- **Preuves** : chaque crime a une signature (arme, objet volé) ; les propriétaires remarquent ce qui leur manque ; on peut glisser un objet dans la poche de quelqu'un par derrière ; chacun vide ses poches à 22 h ; voir quelqu'un avec l'objet d'un crime non résolu crée un **indice** contre lui (procès) ; on peut **dénoncer** quelqu'un à la garde, qui va le fouiller.
- Une exécution est **publique** ; les morts connus sont **enterrés** à l'aube.
- Les décisions du roi et du capitaine sont des ordres transmis à tous les gardes ; « la garde recherche X » circule aussi comme rumeur.
- Même système de justice dans les 3 royaumes (pour l'instant).

### 5.5 Combat (version basique)
- **Dague dans le dos** d'une cible qui ne te voit pas = mort immédiate. Valable pour les PNJ aussi (ne pas tourner le dos à quelqu'un qui veut se venger).
- Les gardes seuls restent **adossés à un mur** ; sinon ils patrouillent **en groupe**.
- **Combat de face** : PV ; dégâts = arme − armure ; une attaque toutes les ~2 s de chaque côté.
- **0 PV = assommé, pas mort** (pour tout le monde). Achever un assommé = meurtre. Un assommé se relève au bout d'un moment avec 1 PV. Morts immédiates : dague dans le dos, noyade, poison.
- **Arrestation** : un garde somme le suspect de se rendre (demande). Accepter → sanction selon le crime : vol = amende ou confiscation ; agression = cachot jusqu'au matin ; meurtre ou empoisonnement = exécution immédiate (ou bannissement avec un appui). Refuser ou fuir = combat, statut aggravé. Un garde qui t'apprécie peut fermer les yeux. Si le suspect est assommé, le garde l'embarque ou l'exécute selon le crime.
- **Batailles visibles** à l'écran, jamais simulées hors champ (à designer ; petites escarmouches vu la taille du casting).

### 5.6 Rangs et titres
- Un titre **n'ajoute aucun verbe** : il augmente les chances de réussite des demandes.
- Titre = un **fait** (« X est roi des Plaines ») connu ou non de chaque PNJ + un **insigne** (couronne, sceau, uniforme…) qui compte dans l'apparence.
- Rangs : **Hors-la-loi** (bandits, recherchés, bannis, condamnés) → **Étranger / sans titre** → **Paysan** → **Artisan** → **Garde** → **Noble** → **Roi**.
- Les **marchands** n'ont pas de titre et circulent librement.
- **Classe** (métier, routine) ≠ **charge** (fonction : roi, héritier, capitaine, collecteur, messager) ≠ **rang** (titre social).
- Le rang est **calculé** à partir de la classe et des charges ; dans les demandes compte le **rang perçu** (ce que l'autre sait de toi + ce que tu portes). Voir `docs/roles.md`.

## 6. Progression
- Le joueur commence **sans rien ni personne** : il arrive par la plage.
- **Aucune stat RPG.** La progression est entièrement dans le monde :
  - ce que tu **possèdes** (argent, objets, vêtements, terres) ;
  - **qui te connaît** et ce qu'il pense de toi ;
  - tes **titres / grades** ;
  - ce que **le joueur sait** (savoir conservé entre les parties).
- L'influence sociale dépend de la relation, du rang et de l'**apparence** (les vêtements servent aussi de déguisement).

## 7. Univers et narration
- Médiéval.
- Une île, 3 royaumes.

### Les trois royaumes
Au départ, les trois sont **en paix**.

| Royaume | Géographie | Produit | A besoin de | Pouvoir |
|---|---|---|---|---|
| 🌾 Les Plaines | plaines, traversées par le fleuve | blé | fer (outils) | vieux roi faible, nobles ambitieux |
| ⛏️ La Montagne | montagne, source du fleuve | fer | poisson et sel | royaume militaire, roi dur |
| ⚓ La Côte | embouchure du fleuve, port | poisson et sel | blé | royaume marchand riche, petite armée, reine rusée |

- **Cycle des besoins** : Plaines → blé → Côte → poisson et sel → Montagne → fer → Plaines. Couper une route provoque une réaction en chaîne.
- **Le fleuve** relie les trois royaumes, de la montagne à la mer. Il sert de route commerciale, et ses ponts sont des points stratégiques.
- **Équilibre des puissances** : si un royaume devient trop puissant, les deux autres s'allient contre lui. Puissance = soldats + or + nourriture (à affiner).

### Géographie
- Île **en triangle** : un royaume à chaque pointe, zone sauvage au centre (forêt, collines, bandits, marchands).
- Un **fleuve** descend de la Montagne, traverse le centre et rejoint la mer entre les deux autres royaumes. Les ponts sont des points stratégiques.
- Les 3 royaumes sont **en paix au départ**.
- **Équilibre des puissances** : si un royaume devient trop puissant, les deux autres s'allient contre lui.

### Les trois royaumes

| | Nourriture | Matériau | Savoir-faire | Zones |
|---|---|---|---|---|
| ⛰️ Montagne (nord) | Moutons | Pierre | Forge | Pâturages verdoyants, carrière |
| 🌾 Plaines (sud-ouest) | Blé | Bois | Cuisine & herboristerie | Champs, forêt, marais salants |
| 🐟 Marais (sud-est) | Poisson | Fer (des tourbières) | Bâtisse (charpente, ports, ponts) | Port, pêche en mer, tourbières |

- Une arme demande les trois royaumes : fer (Marais) + charbon de bois (Plaines) + forge (Montagne).
- **Les artisans sont des ressources** : déplacer, débaucher ou enlever un artisan transfère un savoir-faire d'un royaume à l'autre.

### Ressources et usages
- **Blé** : pain (se stocke) ; bière (fait tourner la taverne → rumeurs).
- **Moutons** : viande nourrissante ; laine (vêtements → apparence). Lents à se renouveler.
- **Poisson** : abondant mais périssable ; salé, il se conserve (ravitaillement de guerre).
- **Sel** (Plaines) : nécessaire à la salaison.
- **Bois** : barques (fleuve), constructions, arcs, charbon de bois pour la forge.
- **Fer** : armes, armures, outils, serrures et clés.
- **Pierre** : fortifications, ponts, monuments.
- **Forge** : fer → armes, outils, clés.
- **Bâtisse** : bois + pierre → maisons, forts, ponts, ports, statues.
- **Cuisine & herboristerie** : nourriture → repas, conserves, remèdes, **poisons**.

### Casting (~75 PNJ)
- ~20 PNJ par royaume (60 au total).
- 5 marchands itinérants.
- 2 bandes de 5 bandits.
- Au départ, chaque PNJ = **une classe + un nom**. La classe définit sa routine, ses besoins, ses actions et ses biais d'opinion.
- Un Joker se repère parce qu'il **sort du comportement de sa classe**.

### Liens et familles
- Liens (couples, familles, hiérarchie) **écrits à la main** au départ ; les couples peuvent mélanger les classes (canaux d'information entre classes).
- Un couple vit dans la maison du membre le plus gradé.
- **Pas d'enfants** : des **« jeunes »** directement utiles (apprentis, héritiers).
- Naissance : une femme tombe enceinte → un jeune apparaît. Il prend le rôle du père ou de la mère selon les besoins ; son rang = celui de son métier.
- Les jeunes peuvent remplacer les morts → la population se renouvelle.
- Familles des marchands : détaillées lors du plan de la carte.
- **Cycle de vie** : naissance possible seulement si le royaume a assez de nourriture et une maison libre ; **grossesse visible** (délai, connue par rumeur) ; les jeunes deviennent adultes ; les adultes meurent de vieillesse. Durées à équilibrer.

## 8. Direction artistique et son
- 2D vue du dessus, pixel art **joli et simple**, assez fin (réf. RPG Maker, Enter the Gungeon).
- Ton : ni sérieux, ni comique, ni absurde. Neutre et agréable.
- Taille proposée : tuiles 32×32, personnages ~32×48 (à valider).
- Sprites **en couches** (corps + tenue + couvre-chef) pour gérer vêtements et déguisements.
- Marqueur de classe : le **couvre-chef** en priorité (proposition), la couleur de tenue en second.
- Assets générés par IA, retouchés à la main ; prévoir un gabarit et une palette communs pour la cohérence.
- Prototype avec des placeholders ; assets définitifs une fois les mécaniques validées.

### Interface
- **Pas de carnet** : le joueur retient ce qu'il voit et entend. Les infos importantes sont explicites et leurs conséquences arrivent vite.
- **HUD minimaliste** : on se renseigne en parlant aux PNJ. La vie n'apparaît que si on est blessé ou attaqué.

### Son
- ~5 thèmes musicaux + bruitages. À détailler plus tard.

## 9. Scope : MVP et versions suivantes

### MVP : « Un village » (le Joker a été retiré du MVP, voir la mise à jour en tête)
- **1 royaume** (les Plaines), ~20 PNJ avec routines, cycle jour/nuit, semaine.
- Les **5 verbes** : prendre, poser, attaquer, parler, acheter.
- **Mémoire, témoins, rumeurs**, taverne.
- **Gardes et statut légal** (libre, recherché, condamné).
- **1 Joker** arrivé par la plage, avec un objectif simple.
- Graphismes : placeholders générés rapidement (moches acceptés).

**Hors MVP** : les 2 autres royaumes, commerce entre royaumes, guerre et batailles, craft et apprentissage, naissances et cycle de vie, Jokers vengeance/chaos/admiration, musique.

Détail du village (carte, 20 PNJ, routines, semaine, Joker) : voir `docs/mvp-village.md`.

### Objectif des testeurs : « Deviens roi des Plaines »
Le MVP sera donné à des amis avec un seul objectif : **devenir roi**. Trois chemins, plus un amplificateur :
1. **Le vote des nobles** : à la mort du roi (quelle qu'en soit la cause), les nobles votent pour le nouveau roi. Isaure, la fille du roi, est la favorite. Il faut l'approbation des nobles.
2. **Le coup d'État** : on demande au capitaine de mener une insurrection. Ça ne marche que si les gardes nous aiment énormément et n'apprécient ni les nobles ni le roi.
3. **Le peuple** : si les paysans nous aiment assez, on peut leur demander de ne plus payer l'impôt. Le capitaine paie les gardes chaque jour 4 avec le trésor : quand le trésor tombe à 0, le peuple vote (MVP : on devient roi).
- **Amplificateur, la menace de guerre** : le messager porte des lettres de paix au royaume de l'Est. Si une lettre n'arrive pas, une menace de guerre s'installe et l'opinion envers le roi baisse chaque jour, jusqu'à ce qu'une lettre arrive.
- **Se faire aimer** : offrir, rendre service, vanter ou médire (menu Parler).

**Test du MVP** : voler, mentir à un garde et repérer un Joker est-il déjà amusant dans un seul village ?

## 10. Choix techniques
- **TypeScript + Phaser**, jeu web (navigateur), sur Windows comme sur Ubuntu.
- **Simulation séparée de l'affichage** : la logique (PNJ, mémoire, rumeurs, Jokers) est du TypeScript pur, testé automatiquement sans écran ; Phaser ne fait que le rendu et les entrées.
- Rôle de l'utilisateur : lancer le jeu, dire ce qui marche ou non, réfléchir à la structure. Claude écrit le code et vérifie lui-même dans un navigateur headless.

## Opinions, faits, information (validé)
- **On garde des opinions sur des personnes** (un score unique). **Les faits leur servent de raisons** (« je me méfie de Raoul : on dit qu'il a volé Gervais »). Pas d'opinion par fait.
- **Les faits circulent, pas les états** : personne ne connaît le contenu du trésor ou le soutien du village ; on les devine par les faits qui en découlent (paie manquée, trésor volé, refus de l'impôt, « Untel dit qu'il te suivrait »).
- On ne triche pas sur ce que le joueur peut **cacher** ou **fausser**. Ailleurs, on peut tricher (annonces publiques, liens de famille, charges, calendrier).
- Le jeu peut être **verbeux** : un **panneau de discussion** par PNJ rend lisibles ses croyances et ses avis (proposition : `panneaux-discussion.md`).

## Périmètre du MVP (validé)
Le contenu est figé : **les 3 chemins vers le trône + le messager du roi**. Seule la lisibilité peut encore y entrer. Le code, lui, sert de base au vrai jeu.
- **Appauvrir le roi et gagner la faveur des paysans** : grève de l'impôt ou pillage du trésor (un crime grave). Le peuple ne se soulève que **si le joueur le lui demande** (« Soulève-toi avec moi contre le roi ! »), si le paysan l'apprécie, et s'il **sait** que le roi est ruiné (il a vu ou entendu « le trésor a été pillé » ou « les gardes n'ont pas été payés »). Quand plus de la moitié des paysans a promis, le village se soulève.
- **Tuer le roi et gagner la faveur des nobles** (vote).
- **Gagner la faveur des soldats** (coup d'État) : plus dur, car les gardes ont un a priori négatif sur l'étranger. Chemins détournés possibles : aider un villageois, puis tuer un garde pour que le capitaine recrute ton ami.
- **Le messager et la lettre de paix** : un facilitateur. Chaque jour 2, le messager porte la lettre du roi à l'Est ; si elle n'arrive pas, l'Est menace de faire la guerre et le roi perd sa légitimité (l'estime de tous ceux qui le savent baisse chaque matin). Indices : Colin, Ysengrin, la coutume du jour 2. Une raison de plus de tuer quelqu'un.
- **Règle** : à terme, **toute mécanique a un indice quelque part** (de préférence un dialogue). Voir `audit-indices.md`.

## Les fins du royaume (MVP, validé)
Pour arrêter les testeurs qui font n'importe quoi : si le royaume est détruit, écran de fin (comme à la mort) avec un message RP ; on peut continuer pour tester, mais la partie est perdue. Pas d'alerte avant. Seuils et textes dans `src/data/endings.ts` :
- **Le boucher** : 5 morts de la main du joueur (toutes vies confondues).
- **Un royaume sans maître** : plus aucun noble en vie (sauf si le joueur est roi).
- **La porte ouverte** : moins de 2 gardes.
- **La famine** : moins de 4 paysans (fermiers, bûcherons, sauniers).
- **La fièvre** : plus d'herboriste ni d'aubergiste.
- **Un village vide** : moins de 12 habitants.

## Différencier les personnages (validé)
- La **silhouette** (couvre-chef, tunique) dit le métier ; les **insignes**, la charge.
- La **ceinture** a la couleur du **foyer** : ceux qui vivent sous le même toit portent la même.
- Chacun a sa **teinte de peau**, ses **cheveux** (couleur ; longs pour les femmes, avec des mèches visibles sous le couvre-chef) et, pour certains hommes, une **barbe** (`look` dans `villagers.ts`). Pas d'accessoires ni de tailles différentes (ils pourraient faire croire à des mécaniques).
