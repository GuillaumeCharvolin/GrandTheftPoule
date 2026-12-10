# Journal de design

Questions / réponses dans l'ordre chronologique.

## Q1 — Le nom et l'idée de départ

**Réponse :**
- Nom : référence à South Park (le « joker mexicain ») + « Royal » parce que le jeu est médiéval.
- Vision : bac à sable avec un maximum de possibilités, sur un monde très simple mais qui permet des choses très intéressantes.
- Style : 2D vue du dessus, graphismes simples (Enter the Gungeon / RPG Maker).
- Monde : une île avec 3 royaumes.
- Intérêt : liberté maximale, le monde réagit aux actions du joueur (référence : Kenshi).
- Concept signature : les **Jokers / rivaux**, PNJ spéciaux qui apparaissent selon le comportement du joueur et qui jouent comme lui, avec les mêmes mécaniques.

**Contexte projet :**
- Plateforme : PC.
- Profil : ingé info junior, peu d'expérience en dev de jeu, petit niveau en pixel art.
- Assets : générés automatiquement de préférence, retouches manuelles si besoin.
- Temps : quelques heures par semaine, loisir.
- Objectif : s'amuser, voir ce que Claude Code donne sur du jeu, tester des outils IA.

**Réflexions de Claude :**
- Risque n°1 : le scope. « Kenshi-like » + quelques heures/semaine → il faut viser un design *systémique* : peu de règles, mais qui interagissent entre elles, plutôt que beaucoup de contenu fait main.
- Les Jokers donnent leur nom au jeu → candidats pour être le cœur du design dès le MVP, pas une feature lointaine. Proche du système Nemesis (Shadow of Mordor), mais en plus symétrique : les Jokers utilisent les mêmes règles que le joueur.
- Avantage technique : si joueur et PNJ partagent les mêmes actions, on code les mécaniques une seule fois.

## Q2 — Histoires de gameplay

**Décision :** les Jokers sont au centre du jeu (validé).

**Méthode proposée par l'utilisateur :** générer beaucoup d'histoires de gameplay et garder les features qui reviennent dans le plus d'histoires.

**Histoires :**
1. **Devenir roi** : épouser la princesse et assassiner le roi. Pour devenir noble, il faut accomplir un acte incroyable. On peut manipuler deux royaumes pour qu'ils s'affrontent, puis mettre fin à la guerre ou se distinguer sur le champ de bataille.
2. **Héros du peuple** : travailler dans une ferme, jour et nuit, tout donner aux villageois, qui finissent par ériger une statue à ton nom.
3. **Marchand le plus puissant** : acheter et revendre entre les royaumes ; assassiner, ou faire assassiner, les opposants politiques pour maintenir la paix et le commerce.

**Analyse : features qui apparaissent**

| Feature | Roi | Héros | Marchand |
|---|---|---|---|
| Opinion / réputation des PNJ envers le joueur | ✅ | ✅ | ✅ |
| Rangs sociaux / titres (paysan → noble → roi) | ✅ | ~ | ~ |
| Relations entre royaumes (paix / guerre) | ✅ | | ✅ |
| Assassinat (soi-même ou commandité) | ✅ | | ✅ |
| PNJ importants nommés (roi, princesse, opposants) | ✅ | | ✅ |
| Économie : prix différents selon les royaumes | | ~ | ✅ |
| Travail / métiers | | ✅ | ✅ |
| Le monde se transforme (statue, nouveau roi) | ✅ | ✅ | ~ |
| Mariage / liens personnels | ✅ | | |
| Combat de masse (bataille) | ✅ | | |

**Réflexions de Claude :**
- Les trois histoires sont des **ambitions** : des voies vers un statut. Ça ressemble à une structure de jeu : le joueur choisit (ou découvre) une ambition, et le monde réagit.
- Socle commun aux trois : **opinion des PNJ + statut social + factions**. C'est probablement le cœur systémique.
- Lien avec les Jokers : un Joker pourrait être un PNJ qui poursuit **la même ambition** que le joueur, ou l'ambition opposée (tu vises le trône → un usurpateur rival apparaît ; tu deviens le héros du peuple → un tyran ou un bandit populaire émerge).
- Attention à l'« acte incroyable » : il faut qu'il soit *systémique* (par exemple, l'opinion d'un seigneur dépasse un seuil), pas une quête scriptée.
- Ces histoires couvrent des heures de jeu. Il manque encore la boucle **minute par minute**.

## Q3 — Boucle minute par minute

**Réponse :** option C. Déplacement et actions en temps réel, social par menus/dialogues. Le combat n'est pas prioritaire (au moins au début). Le fun vient des interactions avec les PNJ et d'actions simples.

**Moments fun cités :**
- Voler les moutons d'un village petit à petit pour l'affamer, puis lui vendre de la viande à un prix record.
- Entendre à la taverne que le roi va envoyer un messager, l'attendre sur un pont le lendemain, le pousser dans la rivière → les deux royaumes se déclarent la guerre.

**Rythme :** jeu rapide. Devenir roi en ~2 h de jeu (au début), pour pouvoir développer et tester beaucoup d'options ; rééquilibrage plus tard.

**Réflexions de Claude, ce que ces moments exigent :**
- **Ressources simulées localement** : un village a un stock de nourriture ; le stock fait les prix. Voler des moutons → pénurie → prix qui montent.
- **Information comme ressource** : les rumeurs (taverne) révèlent des intentions et des plans des PNJ.
- **PNJ physiquement présents, avec trajets et horaires** : le messager existe vraiment, part à une heure donnée, prend un chemin donné. On peut l'intercepter.
- **Actions physiques simples, détournables** : voler, porter, pousser, donner… (le « pousser dans la rivière » est plus fun qu'un système de combat).
- **Chaînes de conséquences** : message non délivré / messager mort → qui est accusé ? → incident diplomatique → guerre.
- **Témoins et attribution** : qui a vu quoi ? Si personne ne t'a vu, on accuse quelqu'un d'autre (un royaume rival).
- Le fun = **être un intrigant malin**, pas avoir des réflexes. Le joueur doit *comprendre* les systèmes pour les exploiter → les causes et conséquences doivent être lisibles.

## Q4 — Structure d'une partie

**Réponse :**
- Devenir roi n'est pas une fin : c'est un open world, on continue.
- Le fun vient de **relancer une partie et d'essayer autre chose**.
- **Île persistante faite à la main**, pour qu'elle soit très intéressante.
- Objectif ressenti : que le joueur se demande **« il se passerait quoi si… ? »** (si je me marie dès le début ? si j'essaie d'être un tueur en série ? si je ne mens jamais ? si je récupère tous les objets légendaires ?).

**Réflexions de Claude :**
- Modèle proche de *Hitman* (WoA) ou des *immersive sims* : un lieu fixe, connu, maîtrisé au fil des parties, et la rejouabilité vient des approches différentes du joueur.
- Île fixe + mêmes PNJ au départ → le joueur **apprend** le monde d'une partie à l'autre (horaires, secrets, personnages). Le savoir du joueur devient sa vraie progression.
- La variété vient alors des **Jokers**, qui dépendent du comportement du joueur → monde connu, rivaux imprévisibles. Bonne complémentarité.
- « Ne jamais mentir », « tueur en série » → le jeu doit **suivre le comportement du joueur** (profil : violence, honnêteté, générosité, cupidité…). Ce même profil peut servir à faire apparaître les Jokers. Un seul système, deux usages.
- Risque de scope : une île faite main demande du contenu. → viser une île **petite mais dense** (peu de lieux, beaucoup d'interactions par lieu), comme une carte de *Hitman*.

## Q5 — Naissance d'un Joker

**Réponse :**
- **Arrivée par la plage** (comme le joueur) au bout d'un moment, **si le joueur ne fait rien de marquant**.
- Sinon, **un PNJ existant devient Joker** à cause des actions du joueur ou des événements du monde :
  - **Vengeance** : le joueur a eu un impact catastrophique sur lui.
  - **Chaos** : il a perdu la foi (par ex. famine) et devient fou.
  - **Admiration** : il admire le joueur, veut lui ressembler, le concurrencer, aller plus loin que lui.
- Le joueur **ne sait pas** qui est un Joker.
- Fonctionnement : un Joker a un **objectif X** et enchaîne des actions pour l'atteindre.

**Réflexions de Claude :**
- Deux modes de naissance aux rôles différents :
  - *Arrivée par la plage* = **pression anti-passivité**. Si tu ne fais rien, quelqu'un d'autre va jouer à ta place.
  - *Transformation* = **conséquence**. Tes actes créent tes propres ennemis (ou fans).
- Idée de lore : le joueur arrive aussi par la plage. Du point de vue de l'île, **le joueur est peut-être lui-même un Joker**. Les Jokers = « ceux qui viennent de la mer » et qui bousculent l'ordre établi.
- Techniquement : « objectif → actions » = IA par planification (type GOAP). Le Joker choisit parmi **les mêmes actions que le joueur**. Les PNJ normaux, eux, suivent des routines.
- Danger du Joker caché : s'il est *invisible*, le joueur ne le remarque jamais et le système ne sert à rien. Il doit **laisser des traces** : rumeurs, événements anormaux, PNJ qui parlent d'un étranger, ses actions dans le monde. Le joueur doit pouvoir **enquêter** et le démasquer.
- Le Joker « chaos » par famine se relie directement à l'histoire des moutons (Q3) : le joueur peut créer son propre Joker sans le vouloir.

## Q6 — Début de partie et progression du joueur

**Réponse :**
- Le joueur n'est **absolument personne** à son arrivée.
- **Pas de système RPG** (pas de stats, pas de compétences qui montent).
- L'influence sociale (le « charisme ») dépend de : **si la personne te connaît**, **ton grade/titre**, **ton apparence** (« si ton chapeau est trop cool »).
- But : ne pas perdre de temps sur un système RPG et aller directement au vif du sujet.

**Réflexions de Claude :**
- Toute la progression est **dans le monde, pas dans le personnage** : ce que tu possèdes, qui te connaît et ce qu'il pense de toi, tes titres, ce que *toi* tu sais (horaires, secrets).
- L'apparence compte → **les vêtements deviennent un outil** : le déguisement (enfiler l'uniforme d'un garde pour entrer au château, comme dans *Hitman*), l'habit de noble pour impressionner, les haillons pour passer inaperçu. Une mécanique riche pour presque rien.
- Les Jokers n'ont pas de stats non plus → même modèle, IA plus simple.
- Formule d'influence possible (à affiner) : *réussite d'une demande = opinion que la cible a de toi + écart de rang + prestige de ta tenue + contexte (la demande lui coûte-t-elle ?)*.

## Q7 — Propagation de l'information

**Réponse :** principe **B pur**. Le nombre de PNJ dans le monde sera assez restreint et le jeu très épuré : chaque PNJ a sa mémoire, seuls les témoins savent, l'info circule par le bouche-à-oreille.

(La sous-question « un innocent accusé à ta place » n'a pas été tranchée explicitement ; elle découle naturellement du principe B. À confirmer.)

**Réflexions de Claude :**
- Petit casting = **chaque PNJ compte** : il a un nom, un rôle, une mémoire, des relations. Plus proche d'une troupe de personnages que d'une foule.
- Modèle simple pour la mémoire : un PNJ stocke des **faits** du type « *qui* a fait *quoi* à *qui*, *où*, *quand* » + la source (vu de ses yeux / entendu dire).
- Le bouche-à-oreille = des PNJ qui se croisent et **s'échangent des faits** (taverne, marché, trajets). Possibilité de déformation (à décider).
- Conséquence gratuite : **mentir = injecter un faux fait** dans la tête d'un PNJ. Le mensonge, la calomnie, le faux témoignage deviennent des actions naturelles du système. Ça donne du sens au défi « ne jamais mentir » (Q4).
- Faire taire un témoin (soudoyer, menacer, éliminer) avant qu'il parle devient une mécanique en soi.
- L'opinion d'un « groupe » n'existe pas en tant que telle : elle **émerge** de ce que savent ses membres.

## Q8 — Taille du casting

**Réponse :**
- Au début, un PNJ = **sa classe** : un fermier se comporte comme un fermier, il a juste un nom.
- Casting : **~20 PNJ par royaume** (×3 = 60) + **5 marchands** itinérants + **2 groupes de 5 bandits** → **~75 PNJ**.

**Réflexions de Claude :**
- Une **classe** = un modèle qui définit : la routine (horaires, lieux), les besoins, les actions habituelles, les biais d'opinion (un garde n'aime pas les voleurs, un paysan n'aime pas les nobles…). Une liste de classes bien faite = la majorité du contenu PNJ.
- Très bon pour le MVP ; personnalité et secrets individuels pourront venir plus tard.
- Lien fort avec les Jokers : si tout le monde se comporte selon sa classe, **un Joker est un PNJ qui sort de son rôle**. Un fermier qui traîne près du château la nuit, c'est suspect. → c'est exactement la « trace » qui permet au joueur de démasquer un Joker (Q5). Le système de classes rend les Jokers détectables.
- Proposition de répartition pour un royaume (à discuter) : 1 roi, 1 héritier·e (princesse/prince), 2 nobles/conseillers, 4 gardes, 1 messager, 1 aubergiste, 1 forgeron, 1 prêtre, 6 paysans/fermiers, 2 artisans/villageois.

## Q9 — Les trois royaumes

**Réponse :**
- Pas d'idée précise pour l'instant ; les axes proposés (ressources, caractère politique, géographie, relations) plaisent.
- **Principe clé : l'équilibre.** Si un royaume devient trop puissant, les deux autres s'allient contre lui.
- **Au départ, les 3 royaumes sont en paix.**

**Réflexions de Claude :**
- L'équilibre est un **système auto-correcteur** : le monde tend à revenir à la stabilité. Pour le joueur, c'est un levier de manipulation : rendre un royaume artificiellement « menaçant » (fausses rumeurs de réarmement !) pour provoquer une alliance des deux autres.
- Il faut définir la **puissance** d'un royaume, simplement : par exemple soldats + or + stock de nourriture.
- Paix au départ = un état stable que le joueur (ou un Joker) vient perturber. Bon point de départ narratif.
- 3 configurations proposées à l'utilisateur (voir ci-dessous), en attente de choix.

### Propositions de configuration
1. **Le cycle des besoins** (ressources) : chaque royaume vend à l'un et achète à l'autre (A→B→C→A). Couper une route commerciale déclenche une réaction en chaîne.
2. **Foi, Or, Épée** (politique) : chaque royaume a ses propres lois et valeurs. La même action n'a pas les mêmes conséquences selon l'endroit.
3. **Le fleuve** (géographie) : un fleuve descend de la montagne, traverse les plaines et rejoint la mer. Qui contrôle l'amont tient les autres.

## Q10 — Choix de la configuration des royaumes

**Décision :** configuration 1 (cycle des besoins) + un élément de la configuration 3 (un fleuve). La configuration 2 (lois différentes par royaume) est mise de côté pour plus tard.

## Q10 — Choix de configuration des royaumes

**Réponse :**
- **Configuration 1** (cycle des besoins) retenue, **avec un fleuve** (élément de la config 3).
- Blé et poisson sont redondants. Nouveau système en 3 axes :
  - **Matériaux** : bois, fer, pierre.
  - **Nourriture** : poisson, blé, baies.
  - **Savoir-faire (craft)** : cuisine, outils, bâtiments.
- Chaque royaume a des avantages et des inconvénients, mais **tous peuvent subvenir à leurs besoins**. Les différences sont qualitatives (exemple : un royaume qui n'a que des baies est mal nourri en temps de guerre).

**Réflexions de Claude :**
- Ça forme une **matrice 3×3** : chaque royaume a une spécialité par axe, toutes différentes.
- Le savoir-faire comme ressource est très bonne idée : c'est une ressource **portée par des personnes** (artisans). On peut l'enseigner, la voler, débaucher ou enlever un artisan → transfert de savoir-faire entre royaumes. Très systémique.
- Proposition de répartition (cycle des matériaux : Montagne → fer → Plaines → bois → Côte → pierre → Montagne) :

| | Matériau | Nourriture | Savoir-faire | Force | Faiblesse |
|---|---|---|---|---|---|
| ⛏️ Montagne (amont) | Fer | Baies | Bâtiments | Armes et forteresses | Mal nourrie en guerre ; a besoin de pierre |
| 🌾 Plaines (pont, milieu) | Bois | Blé | Outils | Grenier de l'île, production efficace | Peu de défenses ; forge dépendante du fer |
| ⚓ Côte (embouchure) | Pierre | Poisson | Cuisine | Nourriture riche et conservée (salaison) | Pas de bois pour ses bateaux |

- Qualités proposées :
  - Matériaux : fer = armes/outils solides ; pierre = bâtiments et fortifications ; bois = construction rapide, barques, chauffage.
  - Nourriture : blé = se stocke longtemps ; poisson = très nourrissant mais périssable (sauf si cuisiné/salé) ; baies = peu nourrissantes.

## Q11 — Retour sur la répartition

**Réponse :**
- Le principe de la **matrice 3×3** plaît.
- Mais **pas convaincu par les ressources et aliments choisis**, ni par leur utilité.
- **Artisans = ressources** : validé avec enthousiasme.
- (Q11b, « le joueur peut-il crafter/construire lui-même ? », reste en suspens.)

**Réflexions de Claude :**
- Le problème de fond : on a choisi les ressources par leur *nature* (ce qui « fait médiéval ») au lieu de leur *fonction*. Blé et poisson étaient redondants parce qu'ils servaient à la même chose.
- Nouvelle règle proposée : **chaque ressource doit alimenter une mécanique du jeu déjà décidée** (famine, vêtements/apparence, taverne/rumeurs, assassinat, guerre, fleuve, monuments…). Si une ressource ne sert à aucune mécanique, on la retire.

## Q12 — Liste des ressources et répartition

**Réponse :** la liste fonctionnelle plaît. Demande : comment les répartir sur les royaumes ?

**Proposition de Claude (en attente de validation) :**
Principes de répartition :
1. Cohérence géographique (le fleuve : Montagne en amont → Plaines → Côte à l'embouchure).
2. Chaque savoir-faire dépend d'un matériau qu'**un autre** royaume possède → interdépendance.
3. Chaque royaume a une **faiblesse en temps de guerre** → l'équilibre tient.

| | Nourriture | Matériau | Savoir-faire | Rôle | Faiblesse |
|---|---|---|---|---|---|
| ⛏️ Montagne | Moutons | Fer | Bâtisse | Puissance militaire, forteresses | Moutons lents à se renouveler → famine en guerre longue ; ne sait pas forger son fer ; a besoin de pierre |
| 🌾 Plaines | Blé | Bois | Cuisine & herboristerie | Grenier, taverne centrale près du pont = carrefour des rumeurs | Ni fer ni pierre → peu d'armes, peu de défenses : cible naturelle |
| ⚓ Côte | Poisson | Pierre | Forge | Marchand d'armes de l'île, riche | Poisson périssable sans salaison (savoir des Plaines) ; dépend du fer de la Montagne |

Exemple d'histoire qui en découle : le joueur débauche le forgeron de la Côte pour la Montagne → la Montagne forge elle-même ses armes avec son fer → elle devient trop puissante → Plaines et Côte s'allient contre elle.

## Q13 — Corrections sur la répartition

**Réponse, trois problèmes :**
1. La disposition en ligne (Montagne → Plaines → Côte) ne va pas : les **3 royaumes doivent être aux 3 extrémités de l'île**.
2. Une Montagne sans pierre, c'est bizarre.
3. Les meilleurs forgerons sur la Côte, c'est bizarre.

**Nouvelle proposition de Claude :**
- Île en **triangle** : un royaume à chaque pointe, une zone sauvage au centre (forêt, collines, bandits). Le fleuve descend de la Montagne, traverse le centre et rejoint la mer entre les deux autres royaumes → ponts = points stratégiques.
- La Côte devient la **Côte des Marais** : le fer y vient du **fer des marais** (minerai réel, extrait des tourbières au Moyen Âge).
- Les armes demandent **les trois royaumes** : fer (Marais) + charbon de bois (Plaines) + forge (Montagne).

| | Nourriture | Matériau | Savoir-faire | Faiblesse |
|---|---|---|---|---|
| ⛰️ Montagne (nord) | Moutons | Pierre | Forge | Pas de fer ni de bois → sa forge dépend des deux autres ; moutons lents |
| 🌾 Plaines boisées (sud-ouest) | Blé | Bois | Cuisine & herboristerie | Ni pierre ni fer → pas de murs, pas d'armes |
| 🐟 Côte des Marais (sud-est) | Poisson | Fer | Bâtisse (charpente, ports, ponts) | Poisson périssable sans salaison ; bâtisseurs sans pierre |

## Q14 — Validation de l'île + question du craft

**Réponse :**
- Île en triangle et répartition **validées**. Les tourbières = identité visuelle cool et originale.
- Ajouts de l'utilisateur, les **zones de chaque royaume** :
  - ⛰️ **Montagne** : zone verdoyante (pâturages à moutons) + carrière de pierre.
  - 🌾 **Plaines** : champs de blé + forêt + **marais salants** près de la mer (sel pour la salaison).
  - 🐟 **Marais** : port + zone de pêche en mer + tourbières (minerai de fer).
- Sur le craft par le joueur (14b) : hésitation. Peur de trahir le principe « pas d'apprentissage / pas de stats », mais ça ajouterait une grande variété de gameplay.

**Réflexions de Claude :**
- Le sel dans les Plaines renforce la dépendance des Marais (sel + savoir de salaison tous deux aux Plaines).
- Sur le craft : distinguer **stat** et **savoir**.
  - Une *stat* est un nombre qui monte par la répétition (forge niveau 37). C'est ce qu'on a refusé.
  - Un *savoir* est **binaire** (tu sais forger ou non) et s'obtient **socialement** (un artisan accepte de t'enseigner). C'est une possession, comme un objet, un titre ou un uniforme.
- Apprendre un savoir est donc cohérent avec « artisans = ressources » : **le joueur peut devenir lui-même une ressource**. Il peut apporter la forge aux Plaines, ou l'enseigner à quelqu'un d'autre. Les Jokers aussi.
- Pour limiter le coût de dev : craft très simple (matériaux + atelier + savoir → produit), pas de mini-jeu, peu de recettes.
- Recommandation : **A + C**. Les actions de base (ramasser, porter, récolter) sont toujours possibles ; les 3 savoir-faire s'apprennent auprès d'un artisan, de façon binaire.

## Q15 — Apprentissage des savoir-faire

**Réponse :** recommandation A + C validée. On pourra faire presque tout pour apprendre un savoir-faire (amitié, travail, paiement, menace…) ; on verra à l'usage ce qui marche.

## Q16 — Les verbes (explication)

L'utilisateur demande ce qu'est l'approche par « verbes ».

**Définition retenue :** un *verbe* = une action générique que le joueur (ou un PNJ, ou un Joker) peut faire sur le monde. Chaque verbe se définit par :
- des **conditions** (quand peut-on le faire ?) ;
- des **effets** (qu'est-ce qui change dans le monde ?) ;
- des **témoins** (qui l'a vu → faits mémorisés).

Les histoires ne sont pas scriptées : elles **émergent** de verbes combinés à des contextes. Moins de verbes, mais très combinables = plus de liberté pour moins de code. Exemple : « soudoyer » = *donner* + *demander* ; pas besoin d'un verbe dédié.

## Q16 (suite) — Les verbes essentiels

**Réponse :** les 5 verbes principaux sont **Prendre, Poser, Attaquer, Parler, Acheter**. Toutes les autres règles en découlent :
- prendre un objet qui n'est pas à toi = **vol** ;
- poser du poison dans un plat = **empoisonnement** ;
- attaquer avec une dague = **assassinat** ; avec une épée = attaque classique ; avec un fouet = **menace** ;
- parler = un peu de tout.
- « Pousser » n'est pas nécessaire.

**Réflexions de Claude :**
- C'est exactement l'approche, et même mieux formulée : **le sens d'une action vient de l'objet et du contexte, pas du verbe**. *Verbe + objet + contexte → interprétation.*
- Le crime n'est pas une action, c'est une **interprétation par les témoins** : « X a pris le mouton de Y » → un garde le retient comme vol. Énorme économie de dev : pas de verbe « voler », « empoisonner », « assassiner ».
- Pour garder l'histoire du messager sans « pousser » : **attaquer à mains nues = bousculer**. La cible recule ; s'il y a de l'eau derrière, elle tombe.
- Pistes de compléments (à valider) :
  - **Donner** (cadeau, pot-de-vin, livrer) ; *acheter* = donner de l'or + prendre, avec accord.
  - **Utiliser** (manger, crocheter avec un outil, fabriquer à un atelier, s'habiller ?).
  - Se déplacer est implicite.
- « Parler » est le verbe le plus vaste → à détailler.

## Q17 — Conversations

**Réponse :** **option A à 100 %**. On s'approche d'un PNJ, un menu s'ouvre avec des options. Organisation en **arborescence** pour ne pas encombrer l'écran (ou une autre solution d'UI à trouver).

**Réflexions de Claude :**
- Le menu de « Raconter » peut réutiliser **la même grammaire que la mémoire des PNJ** : *[qui] [a fait quoi] [à qui / à quel objet]*. Dire un fait vrai = choisir un fait de sa mémoire ; mentir = composer un fait avec ces trois menus.
- La croyance du PNJ dépend de : son opinion du locuteur, le rang, la tenue, et la **vraisemblance** (contredit-il ce qu'il sait déjà ?).
- Brouillon d'arborescence :
  - **Demander** → une rumeur / ce qu'il sait sur [personne] / un service / qu'il t'apprenne son métier
  - **Raconter** → un fait que je connais / inventer un fait : [qui] [verbe] [cible]
  - **Proposer** → un échange / du travail / une alliance / le mariage
  - **Menacer** (version verbale de l'intimidation)

## Q17 — Conversations

**Réponse :** option **A, à 100 %**. On s'approche d'un PNJ, un menu s'ouvre avec des options, organisé en **arborescence** pour ne pas encombrer l'écran (ou autre solution). Le PNJ répond de façon **scriptée** : une demande → oui ou non.

**Proposition de Claude pour l'arborescence (à valider) :**
- **Demander…** → une rumeur / un service / à apprendre son métier / sa main (mariage) / …
- **Dire…** → composer un fait : *[qui]* → *[a fait quoi]* → *[à qui / quel objet]*. Ex. : « Le forgeron » → « a pris » → « du pain du boulanger ».
  - Si le fait est faux, c'est un **mensonge**. Aucun bouton « mentir » : tu affirmes simplement quelque chose.
  - Le PNJ y croit ou non selon : son opinion de toi, ton rang, ta tenue, et si le fait **contredit sa propre mémoire**.
- **Proposer…** → un échange / un achat / une vente / un travail.
- Réponses courtes et scriptées par type de demande + classe (« Oui. » / « Non. » / « Pas pour toi, étranger. »).

## Q18 — Le temps

**Réponse :**
- Structure de l'arborescence « Parler » **validée**.
- **Cycle jour/nuit indispensable**, avec routines des PNJ : le fermier se lève, travaille, va à la taverne, rentre, recommence.
- **Semaine** (ou équivalent) pour différencier les jours : ex. le jeudi, le fermier va vendre son blé.
- Le temps doit passer **vite**, mais laisser aux PNJ le temps de se déplacer.
- (18c, accélérer le temps / dormir : non tranché.)

**Proposition de Claude (à valider) :**
- **1 journée = ~10 min réelles** (jour ~7 min, nuit ~3 min) → 2 h ≈ 12 jours.
- **Semaine courte de 5 jours** → environ 2 semaines et demie en 2 h ; les événements hebdomadaires (marché, paie des gardes, messager royal…) se répètent plusieurs fois par partie, assez pour que le joueur les apprenne et les exploite.
- La nuit change le gameplay : moins de témoins, gardes réduits, taverne pleine, vision réduite.
- Taille de l'île à calibrer sur ce rythme : traverser l'île d'une pointe à l'autre ≈ 2-3 min réelles (≈ un quart de journée).
- **Dormir** = avancer jusqu'au matin (le monde continue de se simuler en accéléré).

## Q19 — La mort et l'arrestation

**Réponse :**
- Mort : **les 3 options**.
  - **Mode hardcore** : mort = fin de la partie.
  - Sinon, à la mort, le joueur choisit : **recharger la sauvegarde du début de la journée**, ou **revenir comme nouvel arrivant sur la plage, dans le même monde**.
- Arrestation : **ça dépend**. Chaque royaume a son propre système de réputation, et on doit pouvoir être **exécuté directement**.

**Réflexions de Claude :**
- Sauvegarde automatique au début de chaque journée → cohérent avec le cycle de 10 min (on perd au maximum une journée).
- Le « nouvel arrivant » est le mode le plus original : l'ancien personnage reste dans la mémoire des PNJ, ses œuvres restent (statue, roi assassiné…). Un PNJ qui admirait l'ancien personnage peut devenir un Joker « admiration ».
- **Tension à résoudre** : en Q7 on a dit « pas de réputation globale, uniquement la mémoire des PNJ ». Proposition de réconciliation : la réputation d'un royaume n'est pas un compteur mais un **statut légal** décidé par ses autorités (roi, gardes) **à partir de ce qu'elles savent** : libre → recherché → banni → condamné à mort.
- Chaque royaume peut avoir **son style de justice** (proposition) : Montagne sévère (exécution rapide), Plaines (amendes, travail forcé), Marais (gardes corruptibles).

## Q20 — Statut légal et justice

**Réponse :**
- Statut légal par royaume, décidé par les autorités à partir de ce qu'elles savent (**Libre → Recherché → Banni → Condamné à mort**) : **validé**.
- Justices différentes selon les royaumes : **non pour l'instant**, on garde l'idée de côté. On fait simple.

## Q20 — Statut légal et justice

**Réponse :**
- Statut légal **Libre → Recherché → Banni → Condamné à mort**, décidé par les autorités à partir de ce qu'elles savent : **validé**.
- **Pas de justice différente par royaume** pour l'instant (idée mise de côté).
- Les **gardes fonctionnent comme les autres classes** : certains vont à la taverne, partagent ou non les infos, se rassemblent à la nuit tombée, ont des réunions hebdomadaires.
- **Réunions entre royaumes** (mensuelles ?) pour les crimes graves : un assassinat finit par te faire rechercher dans tous les royaumes, via les messagers.

**Réflexions de Claude :**
- Attention au rythme : avec des semaines de 5 jours, un « mois » de 4 semaines ≈ 20 jours ≈ 3 h 20 de jeu, soit plus qu'une partie type. Proposition : pour les crimes graves, le roi **envoie immédiatement un messager** aux autres royaumes (événement déclenché, pas calendaire).
- Bonus systémique : ce messager est **physique et interceptable**. Tuer le messager qui porte ton avis de recherche = tu restes libre dans les autres royaumes. Ça reboucle sur l'histoire du pont (Q3).

## Q21 — Objectifs des Jokers

**Réponse :** tableau proposé validé tel quel. Un Joker peut **changer d'objectif** en cours de route (ex. admiration → vengeance s'il est trahi).

## Q22 — Le combat

**Réponse :** ultra basique pour l'instant, pour ne pas s'éparpiller.
- **Dague dans le dos = mort immédiate.**
- Conséquence de design : les **gardes seuls sont toujours adossés à un mur**, sinon ils se déplacent **en groupe**.
- Symétrie : il ne faut pas tourner le dos à un PNJ dont tu as tué la femme.
- **Épée** : chaque personnage a des **PV**. Dégâts = dégâts de l'arme − armure de la cible. Une attaque toutes les ~2 secondes, des deux côtés.
- **Batailles : visibles, rien hors écran.** Le jeu doit être « complètement organique ». Elles seront à designer, ce sera compliqué, tant pis.

**Réflexions de Claude :**
- « Rien hors écran » = nouveau pilier. Implication technique : **tout le monde est simulé en permanence**, même loin du joueur. Avec ~75 PNJ, c'est tout à fait faisable.
- Le petit casting rend les batailles réalistes à organiser : avec ~4 gardes par royaume, une bataille est une **escarmouche d'une dizaine de combattants**, pas une armée de 500. Un royaume peut armer des paysans (si il a des armes → chaîne fer/bois/forge).
- La dague dans le dos donne un vrai rôle à **l'orientation** des personnages (qui regarde où) : important pour les témoins aussi.

## Q23 — Titres et pouvoir

**Réponse :**
- La question se pose pour **tous les personnages**, pas seulement le roi.
- Un titre ne donne **pas de nouvelle possibilité** : c'est un **degré** d'une possibilité existante. Ex. : tout le monde peut essayer de convaincre un noble de collecter l'impôt pour lui ; en pratique c'est quasi impossible, sauf si tu es roi (gros bonus).
- Pistes : titres = bonus sous conditions ? représentés par des **objets** ? ou gérés comme les savoir-faire, une **liste d'attributs** que les gens possèdent ?

**Réflexions de Claude :**
- Principe validé : **les titres modifient les chances, ils n'ajoutent pas de verbes**. C'est le terme « écart de rang » de la formule d'influence (Q6).
- Proposition de synthèse, sans nouveau système :
  - Un titre est un **fait** du monde (« X est roi des Plaines »), connu ou non de chaque PNJ, qui circule par bouche-à-oreille comme n'importe quel fait.
  - Les **insignes** (couronne, sceau, uniforme, blason) sont des **objets** qui comptent dans l'apparence.
  - Bonus effectif = ce que le PNJ **sait** de ton titre + ce que tu **portes**.
- Conséquences émergentes : un village reculé ignore que le roi a changé tant que la nouvelle n'est pas arrivée ; un imposteur avec une couronne volée peut tromper ceux qui ne connaissent pas le vrai roi ; un nouveau roi doit faire **connaître** son règne.
- Distinction à poser : **classe** (métier, routine : fermier, garde…) ≠ **titre** (rang social : paysan, chevalier, noble, roi…).

## Q24 — Rangs sociaux

**Réponse :**
- Modèle « titre = fait + insigne » : **validé**.
- Rangs, du plus bas au plus haut : **Hors-la-loi** (et ses variantes) → **Étranger / sans titre** (titre inconnu) → **Paysan** → **Artisan** → **Garde** → **Noble** → **Roi**.
- Les **marchands n'ont pas de titre**.
- Les **bandits** sont une catégorie de hors-la-loi.

**Réflexions de Claude :**
- Hors-la-loi se relie au **statut légal** (Q20) : être « recherché », « banni » ou « condamné » dans un royaume = être hors-la-loi aux yeux de ceux qui le savent. Un seul système.
- Les marchands sans titre = hors de la hiérarchie des royaumes, ce qui explique qu'ils circulent librement partout.
- Pas de rang « chevalier » : un garde qui s'illustre au combat peut être anobli directement.
- Proposition de casting type par royaume (20 PNJ) :
  - Couronne (4) : roi, héritier·e (rang noble), 2 nobles.
  - Garde (5) : 4 gardes, 1 messager (rang garde).
  - Artisans (3) : 2 artisans de la spécialité (maître + apprenti), 1 aubergiste.
  - Paysans (8) : 4 sur la nourriture, 4 sur le matériau.
  - Montagne : bergers + carriers + forgerons. Plaines : fermiers + bûcherons/sauniers + cuisinier·e-herboriste. Marais : pêcheurs + tourbiers + charpentiers.
- Personnage abandonné : le prêtre (pas de religion dans le design pour l'instant).

## Q25 — Liens entre les PNJ

**Réponse :**
- Liens **écrits à la main** au départ. On s'autorise à **mélanger** les classes (ex. couple noble/paysan) : ça va plus vite et ça permet au village d'obtenir des infos « de la haute ».
- Un couple vit dans la maison qui correspond au membre **le plus gradé**.
- **Pas d'enfants** : à la place, des **« jeunes »**, directement utiles. Les apprentis et les héritiers sont des jeunes.
- Un couple adulte peut avoir des jeunes. Une femme tombe enceinte et un jeune apparaît directement.
- Le jeune prend le **rôle du père ou de la mère**, selon ce qui est nécessaire ; son rang = celui de son métier.
- Un jeune peut **remplacer** un paysan mort → apprentis et héritiers apparaissent de façon organique.
- Les marchands ont aussi des familles ; détails au cas par cas lors du plan global de la carte.

**Réflexions de Claude :**
- C'est un **système de renouvellement de la population** : le monde ne se vide pas quand on tue des gens. Indispensable pour un open world sans fin.
- Il crée les **successions** organiquement : l'héritière du roi est simplement sa « jeune ».
- Les couples mixtes = **canaux d'information entre classes** : la femme du garde raconte ce qu'elle sait à la taverne.
- Points à cadrer :
  - **Limiter les naissances** selon la nourriture et les maisons → la famine fait baisser les naissances (relie la démographie aux ressources).
  - **Grossesse visible** pendant un délai : la rumeur « la reine est enceinte » devient un enjeu politique (un futur héritier menace un usurpateur).
  - Les jeunes deviennent-ils adultes ? Les adultes vieillissent-ils et meurent-ils ?
- Idée annexe : à la mort du joueur, **continuer en jouant son propre jeune** (s'il en a un), en plus des options de Q19.

## Q26 — Cycle de vie

**Réponse :**
- Limite des naissances (nourriture + maison libre) : validée (« c'est le sens de ce que je voulais dire »).
- **Grossesse visible** : validée.
- **Les jeunes deviennent adultes.**
- **Les adultes meurent de vieillesse** au bout d'un moment.
- Tout cela sera à **équilibrer et tester en boucle**.

## Q27 — Ton et style visuel

**Réponse :**
- Ton **ni sérieux, ni comique, ni absurde** : style RPG Maker, quelque chose de **joli et simple**.
- **Pixel art assez fin et détaillé**, généré par IA.
- Question sur la lisibilité : où verrait-on la couleur ? Ou bien juste **un chapeau** ?

**Réflexions de Claude :**
- Taille proposée : tuiles de 32×32 px, personnages d'environ 32×48 px (comparable à RPG Maker MZ) → assez fin pour voir un chapeau, une couronne, une dague.
- Comme les vêtements se changent (apparence, déguisement), les sprites doivent être **en couches** (« paperdoll ») : corps + tenue + couvre-chef. L'identité de classe vit donc **dans les vêtements eux-mêmes** : se déguiser = littéralement porter la couche d'une autre classe. Cohérence parfaite avec la mécanique.
- Proposition : **le couvre-chef comme marqueur principal** (très visible en vue du dessus), la couleur de la tenue comme marqueur secondaire.
- Vigilance IA : la génération d'images peine sur la **cohérence** (même style, même palette, animations dans 4 directions alignées sur la grille). Il faudra des outils spécialisés pixel art et un gabarit de base commun.

## Q28 — Information, HUD et son

**Réponse :**
- **Aucun carnet** : le joueur retient ce qu'il a vu. Les grosses infos sont assez explicites (une rumeur à la taverne → le lendemain il se passe un truc en conséquence).
- **HUD minimaliste** : il faut parler aux PNJ pour se renseigner. La vie ne s'affiche que si on est attaqué ou qu'elle n'est pas pleine.
- **Son** : 5 thèmes musicaux ; à voir plus tard.
- Question : la génération de sprites par IA est-elle faisable simplement ?

**Réflexions de Claude :**
- Pas de carnet → les rumeurs doivent être **claires et proches dans le temps** de leurs conséquences (annonce → événement le lendemain). Bon garde-fou de design.
- Sprites IA : faisable, avec des niveaux de difficulté différents (voir réponse dans la conversation) :
  - facile : tuiles, décors, objets, portraits ;
  - moyen : personnages animés en 4 directions (outils spécialisés pixel art : PixelLab, Retro Diffusion…) ;
  - difficile : personnages **en couches** cohérentes (corps/tenue/chapeau).
  - Alternative pour le prototype : formes simples ou packs libres (par ex. le générateur LPC, déjà en couches, licence à respecter).
- Stratégie : **placeholders d'abord**, assets définitifs une fois les mécaniques validées.

## Q29 — MVP

**Réponse :** MVP « Un village, un Joker » **validé** (« on aura déjà pas mal de matière »).
Graphismes : peu importe pour l'instant ; Claude peut générer des placeholders rapides, même moches ou peu cohérents.

## Q30 — Choix technique

**Réponse :**
- **Godot** : non, si Claude ne peut pas agir dessus directement.
- **TypeScript** : peu connu mais pourquoi pas. Question : est-ce que ça tiendra en performance ?
- **Python + Pygame** : connu, mais trop galère pour rien.
- **Rôle souhaité** : lancer le jeu, dire ce qui marche ou pas, éventuellement imaginer la structure du code, **sans entrer dans les détails**. Claude doit faire la plus grande partie du travail. Pas d'objectif d'apprendre la programmation de jeu.
- Rust évoqué comme alternative.

**Réflexions de Claude :**
- Performance web : largement suffisante. ~75 PNJ, une carte en tuiles, quelques Jokers qui planifient, c'est très peu pour un navigateur moderne (qui affiche des milliers de sprites à 60 i/s). Les seuls points à soigner : le calcul de chemins (A*, cache) et la mémoire des PNJ (limiter le nombre de faits).
- Rust : possible (et peut même tourner dans le navigateur via WebAssembly), mais compilation plus lente, code plus verbeux, itérations de Claude plus lentes. Aucun gain utile pour ce jeu.
- Recommandation : **TypeScript + Phaser** (ou PixiJS), outillage Vite + Vitest. Simulation en TypeScript pur, testée sans affichage ; Phaser ne fait que le rendu et les entrées.
- Avantage clé : Claude peut lancer le jeu dans le navigateur headless du conteneur, prendre des captures et vérifier lui-même.

## Q31 — Moteur et plan du village

**Réponse :**
- **TypeScript + Phaser : validé.**
- Plan du village du MVP : Claude fait une proposition complète → `docs/mvp-village.md`.

## Q33 — Retour de test : rôles et postes vacants

**Retour de l'utilisateur après l'incrément 2 :**
- Très prometteur ; pousser le collecteur d'impôts dans la rivière est satisfaisant.
- Problème 1 : les comportements ne peuvent pas dépendre **que des classes**, sinon tous les PNJ d'une classe font exactement la même chose.
- Problème 2 : quand le collecteur d'impôt disparaît, le garde fait quand même la tournée d'escorte. On n'a pas réfléchi à ce qui se passe quand quelqu'un qui tient un rôle disparaît.

**Proposition de Claude (en attente de validation) :**
- Séparer trois niveaux :
  - **Classe** = métier et savoir-faire (fermier, garde…) → ce qu'il *sait* faire, sa routine de base.
  - **Charge** = fonction confiée par une autorité (collecteur d'impôt, messager royal, capitaine, garde de la porte…) → ce qu'il *doit* faire. Une charge peut être **vacante**.
  - **Habitudes** = petites variations individuelles (heure de lever, taverne tous les soirs ou jamais, coin préféré, parcelle de champ).
- Les tâches de la semaine sont attachées aux **charges**, pas aux personnes. L'escorte devient « suivre le collecteur » : sans collecteur, pas d'escorte.
- **Remplacement organique** : quand le titulaire meurt, l'autorité (le roi pour le collecteur, le capitaine pour les gardes) nomme un remplaçant éligible **seulement quand elle apprend la nouvelle**. Entre-temps la charge est vacante (l'impôt n'est pas collecté…).
- Le joueur peut **obtenir une charge** → nouvelle voie vers le pouvoir (ex. se faire nommer collecteur après avoir éliminé l'ancien).

## Q33 (suite) — Les charges deviennent actives

**Réponse de l'utilisateur :**
- Idée plus organique : les rôles ne sont pas que des horaires, ils sont **actifs**. Ex. : le collecteur a la charge de **demander à deux gardes** de l'accompagner avant sa tournée ; s'il n'en trouve pas assez, il part seul.
- Pas de « Hervé va à la taverne » écrit à la main : plutôt « les fermiers ont x % de chances d'aller à la taverne ». **Le rôle définit tout.**
- Chaque sous-action souhaitable est **la responsabilité du rôle de quelqu'un, qui doit la demander**.
- Intérêt : un garde qui n'aime pas le collecteur refusera → on peut **isoler** le collecteur. Ou, pour éloigner quelqu'un de chez lui, on peut **vanter ses mérites** à une autorité qui le nommera responsable ailleurs.

**Synthèse de Claude :**
- C'est la symétrie joueur/PNJ appliquée au social : les PNJ utilisent **le même verbe « Demander »** que le joueur. Une demande est physique (il faut aller voir la personne et lui parler) et peut être **refusée**.
- La réponse dépend de : l'opinion que la personne a du demandeur, l'écart de rang, ce que la demande lui coûte, ce qu'elle est en train de faire.
- Conséquence : il faut un **système d'opinion entre PNJ** (pas seulement envers le joueur). Il devient central.
- Les nominations sont aussi des demandes : le roi demande à quelqu'un de devenir collecteur ; il choisit le candidat qu'il estime le plus.
- Charge vacante sans candidat (33c) : la charge reste vacante, les demandes échouent.

## Q34 — Schedules de rôle et opinions

**Réponse :**
- Les schedules se déplacent dans les **rôles** et pointent vers des **attributs** : un fermier ne rentre pas dans « la maison X », il rentre dans **sa** maison (attribut), comme beaucoup d'autres choses qu'on avait prévu de passer en attributs. Ça donne de la cohérence.
- **Chaque rôle a un schedule fixe, avec des bifurcations possibles.**
- Le système d'opinion proposé (point de départ = liens + biais de classe ; évolue selon ce qu'on a vu, entendu, subi) : **validé, en version simple**.

**Suite :** Claude détaille tous les rôles du MVP dans `docs/roles.md` (à valider).

## Q35 — Limites du système de rôles

L'utilisateur demande une réflexion sur les limites du système. Analyse ajoutée à `docs/roles.md` (section 7) : 12 limites et leurs parades. Les plus importantes : l'absence n'est pas un événement (→ attentes des rôles), les conflits d'obligations (→ pile de priorités), la chaîne d'autorité cassée (→ succession des autorités), la dérive des opinions (→ oubli + dédoublonnage), l'illisibilité pour le joueur (→ refus motivés).

## Q36 — Parades aux limites

**Réponse :**
- Limite 3 : se répare par la solution de la limite 1. Des rôles très complets qui gravitent les uns autour des autres, avec des redondances (ex. le jour 3 les nobles vont à la cour ; sans roi, ils complotent pour que l'un d'eux prenne la place). On enrichit petit à petit et tout devient organique.
- Limite 4 : pas juste +10 à chaque fois ; si l'opinion est déjà à −90, un −10 de plus a peu d'impact (saturation), en plus de l'oubli.
- Limite 5 : comme RimWorld, on voit visuellement les personnages interagir. Question ouverte : comment rendre ça lisible quand les dialogues se chevauchent.
- L'utilisateur veut **continuer à réfléchir à ces systèmes** avant de coder : c'est très important.

## Q37 — Attentes, corps, bulles

**Réponse :**
- **Attentes** (qui attend quoi, où, quand ; famille qui remarque une disparition ; recherche au dernier endroit où la personne a été vue ; découverte du corps) : **validé**.
- Note importante pour plus tard : le jeu tourne trop autour de la mort et de l'assassinat. Il faudra des **raisons de faire le bien**, avec de vraies difficultés qui attaquent les villageois, et un gameplay « bien » qui soit cool aussi. (→ idées en vrac)
- Déplacer / cacher un corps : pas pour l'instant.
- **Bulles** (on n'entend que ce qui est proche ; phrase complète tout près, icône à moyenne distance, rien au loin ; une bulle par personnage, décalage en cas de chevauchement) : **validé, très apprécié**.

## Q38 — Circulation des rumeurs

**Réponse :**
- Règles proposées (lieux de conversation, intérêt des faits, ce qu'on croit, rapport des gardes au capitaine, espionnage par les bulles) : validées.
- **Pas de déformation** des rumeurs pour l'instant : c'est déjà assez riche.
- Règle « on ne dénonce pas ses proches » adorée. Mais au-delà de la notion de « proche », on utilise **la note d'affection (opinion) avec un bonus selon le rôle** (ex. un garde a le devoir de rapporter).

## Q39 — Arrestation et sanctions

**Réponse :**
- Proposition validée : le garde **somme de se rendre** (demande) ; si on accepte, sanction selon le crime (vol → amende/confiscation ; agression → cachot jusqu'au matin ; meurtre/empoisonnement → exécution, ou bannissement avec un appui) ; refuser ou fuir → combat et statut aggravé ; un garde qui t'apprécie peut fermer les yeux.
- **Exécution : immédiate** pour l'instant (pas d'événement public).
- **Nouveau : 0 PV ≠ mort.** À 0 PV, on est **assommé** (à terre). Si un garde est sur nous, il nous **embarque ou nous tue** selon le délit / crime.

**Réflexions de Claude :**
- Par symétrie, la règle vaut pour tout le monde : un PNJ à 0 PV est assommé ; le tuer demande un coup de grâce (= meurtre). Les morts immédiates restent : dague dans le dos, noyade, poison.
- Un assommé se relève au bout d'un moment (≈ 1 h de jeu) avec 1 PV.
- Il faut un **cachot** dans la caserne.

## Q40 — Clarification : classes, charges, rangs

- L'utilisateur était confus sur les « rôles » (qui est le capitaine ? quels types de rôles ? à quoi servent les rangs ?).
- Décisions : **classe = métier uniquement** ; roi, héritier, capitaine, collecteur, messager sont des **charges**, avec un **insigne visible** ; le **rang n'est plus stocké** mais calculé, et les demandes utilisent le **rang perçu** (prépare les déguisements et imposteurs).

## Q41 — Rôle, charge, mission

**Réponse :**
- La charge « héritier » est superflue : on ne l'implémente pas.
- **Une seule charge par personnage**, et des **actions dédiées** quand on a une charge.
- Récapitulatif de l'utilisateur : **rôle** = métier / comportement de base ; **charge** = un changement de comportement à l'intérieur ; **mission** = un truc temporaire, généralement donné par quelqu'un qui a une charge.

**Réalisé :** suppression de l'héritier (succession par lien de famille parent → enfant), une charge maximum par personne, vocabulaire mis à jour dans `docs/roles.md`.

## Q42 — Les chemins vers le trône (MVP « Deviens roi »)

**Contexte :** l'utilisateur veut designer le MVP complet, puis le donner à des amis avec un objectif : **devenir roi**, pour voir si le jeu marche.

**Réponse :**
- Note pour plus tard : le monde manque de **clarté pour un nouveau joueur**. Il faut des moyens explicites et organiques de savoir ce qui se trame (ex. un garde qui dit « les nobles se rassemblent, comme tous les lundis ! »).
- **Chemin 1 — Assassinat + vote des nobles** : on tue le roi, et on gagne l'approbation des nobles pour le vote.
- **Chemin 2 — Coup d'État** : on demande au capitaine de mener une insurrection ; ça ne marche que si les gardes nous aiment énormément et n'apprécient pas les nobles et le roi.
- **Chemin 3 — Par le peuple** : si tous les paysans nous aiment assez, on peut leur demander de ne plus payer l'impôt ; si le trésor tombe à 0, le peuple vote (pour l'instant : on devient roi automatiquement).
- **Amplificateur** : assassiner le messager fait planer une menace de guerre sur le royaume, ce qui renforce tous les scénarios. Il faut que ce soit explicite que le messager sert à conserver la paix entre les royaumes.

**Questions ouvertes (Claude) :** vote des nobles vs succession par l'enfant ; dépenses du trésor (sinon il ne baisse jamais) ; effet concret de la menace de guerre ; actions pour gagner l'estime.

## Q43 — Précisions sur les chemins vers le trône

**Réponse :**
1. **À la mort du roi, les nobles votent toujours** (option A, plus simple). Isaure n'est que la candidate favorite.
2. **Le capitaine paie les gardes le jour 4** avec l'or du trésor : sans impôt, le trésor se vide. Validé (« très bonne idée »).
3. **Menace de guerre** : le messager porte des lettres de paix au royaume de l'Est (connu de tous) ; lettre non arrivée → menace de guerre → l'opinion envers le roi baisse un peu chaque jour ; elle retombe quand une lettre arrive. Validé.
4. **Se faire aimer** : offrir (or, nourriture, objets, rendements décroissants), rendre service (travailler, aider, escorter), vanter / médire. Validé ; tant pis si au début on vole des fermiers pour donner l'argent à d'autres : c'est un MVP.

## Q44-Q45 — Revue des problèmes de gameplay (après un test)

**Retour de test :** l'utilisateur a tué Hugo puis a accusé Guillemette, qui a été exécutée sur la foi d'une rumeur. C'est « trop simple » : l'accusé doit pouvoir se défendre, et sa défense doit dépendre de ses relations. Les bulles se voient de trop près. Les gens « découvrent » avec surprise le corps d'une exécutée.

**Décisions (tout validé) :**
1. **Procès** : flagrant délit (un garde ou le juge a vu) → comme avant. Sur la foi de rumeurs (crimes graves) → arrestation, cachot, procès le lendemain matin : accusation (témoins oculaires, rumeurs, confiance du juge) contre défense (opinion du juge sur l'accusé + proches qui témoignent pour lui).
2. **Mensonges remontés** : un innocent acquitté → la chaîne « de qui tu le tiens » est remontée ; si elle mène au joueur, il perd la confiance de ceux qui l'ont cru et peut être poursuivi pour faux témoignage.
3. **Les morts** : exécution = fait public ; un corps dont on connaît la cause ne fait plus crier ; les corps sont enterrés à l'aube suivant leur découverte.
4. **Pas d'enquête** pour l'instant : soit on sait quand on juge, soit on ne sait pas. (Système plus complexe plus tard.)
5. **Bulles** visibles de plus loin (phrases ~8 cases, icônes dans tout l'écran), plus longtemps.
6. **L'or** : un cadeau d'un voleur connu compte beaucoup moins ; plafond de cadeaux par jour et par personne.

## Retours de test n°2 (après la révision du gameplay)

**Retours :** capitaine sans épée visible ; rien à faire la nuit ; besoin d'une surbrillance pour les interactions possibles ; garde posté sur la porte ; (positif) un passant a empêché le meurtre du messager ; listes de noms trop longues ; « Quoi de neuf » apprécié mais une seule info (« et quoi d'autre ? ») ; pouvoir demander « qui sont tes amis / ta famille » ; les PNJ ne parlent pas d'eux à la 1ʳᵉ personne (détail, plus tard) ; après une amende payée, tout le village répétait « la garde te recherche » ; aucune explication sur le fonctionnement des procès (interroger le capitaine, le roi…) ; distance des bulles parfaite ; (positif) un ami a accepté de l'or volé ; un garde suivait encore après l'amende ; choisir le nombre d'heures de travail (max 3/jour) ; l'avis des paysans retombe trop vite à 0.

**Réalisé :** objet en main visible (épées des gardes) ; surbrillance de la cible + touches possibles ; « N » pour dormir jusqu'au matin ; poste de garde jamais sur une porte ; choix des personnes par catégories ; « Et quoi d'autre ? » ; « Qui compte pour toi ? », « Avec qui ne t'entends-tu pas ? », « Quel est ton rôle ? » (explique procès, vote, impôt, lettre de paix…), « Qui la garde recherche-t-elle ? » (gardes, roi) ; rumeurs « recherché » périmées supprimées et moins prioritaires que le crime ; gardes qui lâchent la poursuite une fois la sanction appliquée ; travail de 1 à 3 heures ; relations durables (le point de départ glisse vers l'opinion actuelle, oubli plus lent).

**Reste ouvert :** le contenu de la nuit (au-delà de dormir) ; la 1ʳᵉ personne dans les dialogues.

## Q46 — Brainstorming : vol, rumeurs utiles, fausse accusation préparée

**Constat de l'utilisateur :** sa stratégie gagnante (voler tout le monde la nuit, couvrir les nobles d'or, empoisonner le roi) était trop forte, même si pas évidente à trouver. Les rumeurs ne sont pas assez utiles : la seule info exploitable est un mensonge, et on se fait prendre. Il faut une fausse accusation lisible mais qui demande de la préparation.

**Décisions :**
1. **Pas de hasard** dans les mécaniques (pas de « jet de dé » sur un vol : on finit par ne jamais le tenter).
   - **Portes fermées** : on ne peut entrer dans une maison que si quelqu'un d'éveillé est à l'intérieur ; on peut toujours sortir. La nuit, les portes sont fermées.
   - **Les dormeurs se réveillent si on vole à côté d'eux** (règle fixe, pas de hasard).
   - Le seul moyen de voler un coffre : entrer quand quelqu'un est là, attendre qu'il sorte, fouiller.
2. **Les preuves déposées** : validé. Poser un objet sur quelqu'un **par derrière** le glisse dans sa poche (dans sa main). Ensuite on peut le **dénoncer**. Les PNJ ne connaissent pas le propriétaire des objets : c'est la **nature** de l'objet qui rend suspect (quelqu'un avec une dague a plus de chances d'être traité d'assassin). **Chaque jour, chacun vide ses poches dans son coffre** (l'objet disparaît) : il faut un bon timing. **À développer.**
3. **Pas de secrets écrits à la main** : trop scripté, contraire au monde organique.

## Q47 — Les preuves (design détaillé)

**Réponse :** les signatures des crimes, oui. Une épée rend moins suspect (les gardes en portent tous), mais tuer à l'épée est plus dur (la victime fuit) : ça s'équilibre. Pour les vols : si quelqu'un dit qu'on lui a volé ses poules et que je glisse une poule dans la poche de ma cible, ça augmente les chances qu'elle soit accusée à tort.

**Design retenu :**
- **Signature** : chaque crime retient l'objet en cause (arme du meurtre, objet volé).
- **Les vols se remarquent** : le propriétaire constate ce qui manque (coffre vidé, objet disparu) → fait « On m'a volé… », sans coupable.
- **Glisser** : poser un objet sur quelqu'un par derrière le met dans sa poche (visible dans sa main). Chaque soir, chacun vide ses poches dans son coffre (l'objet disparaît).
- **Indice** : voir quelqu'un avec un objet qui correspond à un crime non résolu crée un indice contre lui (poids d'un témoin oculaire × 0,7 ; épée × 0,3, et jamais pour un garde). Il mène à un procès, pas à une exécution sur-le-champ.
- **Dénoncer** à un garde, au capitaine ou au roi : un garde va fouiller la personne. S'il trouve l'objet, c'est un indice qu'il a vu lui-même ; sinon, le dénonciateur perd sa confiance.


## Retour de test — portes et répliques d'indication

**Retour :** les portes ont des incohérences visuelles et de gameplay. La réplique des paysans sur l'insurrection est bizarre (« le trésor du roi est encore bien rempli » : un nouveau joueur ne comprend pas). Celle du capitaine est explicite. Celle des nobles ne l'est pas : « je vote pour Isaure » ne dit pas qu'on peut les convaincre. Les phrases d'indication devraient être du style « Isaure, car c'est ma courtisane préférée » ou « Trahir le roi ? Il est riche et puissant, pourquoi faire ? ». Que peut-on vendre au marché ?

**Décisions :**
- **Règle générale des répliques d'indication** : un PNJ ne donne jamais un état brut ; il donne **sa raison**, avec ses mots, et cette raison désigne le levier du joueur. Module `src/sim/reasons.ts` (réutilisable) : « c'est ma fille », « elle a le sang royal », « tu as travaillé à mes côtés », « tu as été généreux avec moi », « c'est celle que j'estime le plus à la cour ». Les personnages ont un genre (`fem` dans `villagers.ts`) pour accorder.
- **Nobles** : « Si le roi venait à mourir, je voterais pour Isaure : elle a le sang royal. » + où en est le joueur, en mots (« tu as su me plaire, encore quelques attentions… » / « tu as encore du chemin à faire » / « je te connais à peine »).
- **Paysans** : la réplique explique la mécanique : l'or du roi paie ses gardes ; il ne vit que de nos impôts ; si on cessait de les payer, son trésor se viderait. Puis : moi, te suivrais-je ? Et les autres ?
- **Capitaine** : même style (« Trahir le roi ? Il est riche et il nous paie bien. Mes hommes l'aiment : pourquoi faire ? »).
- **Portes** : la porte du château (qui ne ferme aucune maison) est toujours ouverte, et dessinée ouverte. Une porte s'ouvre à l'image quand quelqu'un la franchit (les habitants ont la clé, même la nuit). Les dormeurs sont dessinés **couchés** avec « z z » : on comprend pourquoi leur porte est fermée.
- **Le marché** : aujourd'hui, Ysengrin (jour 3, 6 h–18 h) rachète n'importe quel objet à moitié prix, sans poser de questions : c'est un receleur. Il n'y a pas encore de produit honnête à vendre (voir `idees-en-vrac.md`).

## Retour de test — rivière, fouille, information

**Retour :** on ne récupère pas l'épée de Hugo noyé (ok si c'est voulu, mais pour tout le monde). Un corps « caché » dans la rivière devrait être moins visible. La fouille ne devrait pas envoyer directement en prison : le garde dit « il avait une poule comme celle volée à Josse », et c'est au joueur de s'en servir avec « Dire que ». Vrai problème de design sur l'information : certaines infos se téléportent (qui est mort ou vivant quand on ment, qui a volé qui), d'autres se transmettent ; il faut être cohérent et ne tricher que quand c'est nécessaire et que ça fait sens.

**Décisions :**
- **La rivière** : tout ce qui tombe à l'eau est perdu, pour tout le monde (c'était déjà la règle). Désormais un bandeau le dit (« L'objet de Hugo (épée) coule au fond de la rivière »), et un corps dans l'eau est dessiné pâle et bleuté, « sous l'eau ».
- **Indice ≠ accusation** : une fouille (ou un objet aperçu) crée un indice, sans arrestation. Le garde le dit : « … mais ça ne prouve rien tant que personne ne l'accuse. » Indice + accusation sur le même crime = arrestation et procès.
- **La règle de l'information** : voir `roles.md` §12 (ce qui est tenu, et la liste des tricheries assumées).

## L'opinion : un score unique (décision)

**Question :** faut-il découper l'opinion en plusieurs dimensions (affection, confiance, peur, respect) ?
**Réponse :** non, on garde un score unique tout simple pour l'instant.

## Q48–Q51 — Où tricher sur l'information ?

**Proposition :** ne pas tricher sur ce que le joueur peut cacher, fausser ou devancer ; tricher ailleurs. Zones grises : le trésor, le soutien du village, les propriétaires d'objets.

**Réponses :**
- Q48 : cacher et fausser, oui. « Devancer », pas convaincu : mentir sur le trésor n'a pas vraiment de sens (ça contredit le fait que les gardes sont payés), on ne voit pas le levier. Limite du jeu : ça devient vite ingérable si tout le monde a une opinion sur chaque fait, mais c'est ce qui permet de mentir.
- Q49 (trésor), Q50 (soutien) : pas tranché, « hyper compliqué ».
- Q51 : les PNJ ne reconnaissent pas les objets. Le système « mettre un objet sur quelqu'un » sera à retravailler (MVP ou pas ?).
- Idée : un **panneau d'opinion visible** quand on parle à un PNJ (« Qu'est-ce que tu penses de ce qui se passe en ce moment ? ») : ses faits importants et son avis sur chacun. Retravailler croyances / opinions pour un système lisible et applicable partout.
- Doute : faire un MVP, ou une base pour le vrai jeu ?

## Panneaux, audit des indices, faits « états » (décisions)
- Audit des indices (`audit-indices.md`) relu : **toutes les propositions sont validées**.
- La lettre du roi : **en pause**. « Quoi de neuf ? » reste tel quel. Panneau **par paliers**, 2 informations au minimum.
- Faits « états » : **option A pour le MVP**. Ils informent (panneaux, dialogues) ; les décisions ne dépendent que de l'opinion. Un fait ne change une décision qu'en changeant l'avis sur quelqu'un (ex. gardes non payés → ils estiment moins le roi).

## Retour de test — victoire par le peuple, boutique, doublons
**Retour :** « Quoi de neuf ? » est redondant avec le haut du panneau → retiré. L'achat caché dans « Proposer » n'est pas clair → les marchands ont une **Boutique** (menu dédié, « · boutique » au-dessus de leur tête quand ils vendent). Des infos en double dans le panneau (« Guillemette te suivrait » deux fois) → une seule déclaration de soutien par personne, et une même phrase n'apparaît qu'une fois.
Victoire par le peuple obtenue : le jeu est agréable, on se balade facilement, les interactions sont fluides. Mais la victoire sort de nulle part : vol du trésor sous les yeux du roi seul, et couronné d'un coup.
**Décisions :** le problème venait de ce que tout le monde « savait » d'un coup que le roi était ruiné, et que le joueur n'avait rien demandé. Désormais : le peuple ne se soulève que si le joueur va demander à chaque paysan « Soulève-toi avec moi contre le roi ! », que le paysan l'apprécie et qu'il **sait** le roi ruiné (fait « trésor pillé » ou « gardes impayés »). Le contenu réel du coffre ne compte plus. **Voler le trésor est un crime grave** (cachot ; le roi ou le capitaine juge dès qu'il l'apprend).

## Critique des scénarios de victoire (décisions)
**Retour :** P2 trop long pour un MVP. « Dire du mal » doit être limité (c'est le cas : une fois par jour et par auditeur). N2 trop complexe pour un résultat proche de N1. C1 et C2 réussis. Le gros problème : les mécaniques les plus complexes (rumeurs, mensonges, indices, procès) ne servent presque pas à gagner. Il faut que le joueur sache tout ça.
**Décisions :**
- **Un meurtre résolu calme la cour** : si quelqu'un est condamné pour la mort du roi avant le vote, la cour vote sans méfiance. Annoncé par un bandeau à la mort du roi (« tant que le coupable n'est pas condamné, la cour se méfiera des étrangers »), et à la condamnation (« La cour est rassurée… »), par Baudouin, Berthe et le rôle des nobles. Faire accuser un bouc émissaire devient le chemin malin vers le vote.
- **Le mensonge comme arme d'opinion** mis en avant : Gervais (« une rumeur bien placée fait plus de mal que mille médisances »), Hugo (« un roi dont on raconte des crimes… »).
- **Économie équilibrée** : les travailleurs gagnent 1 pièce par jour ; impôt 5 par foyer, paie 4 par garde, trésor de départ 40. Sans grève le royaume tient (30 / 30 par semaine) ; une grève générale prive les gardes de paie au jour 14, avec un pillage au jour 9.
- **La cour attend la justice** : si un suspect du meurtre du roi est recherché ou attend son procès au moment du vote, le vote est reporté d'un jour (deux fois au plus), avec un bandeau. Sans ça, le vote de 9 h passait avant que les gardes aient le temps d'arrêter le bouc émissaire.

## Fins du royaume et apparence (décisions)
- **Game over** pour les situations limites, sans alerte ni indice (c'est un garde-fou de test pour le MVP, comme la mort) : boucher (5 morts), plus de noblesse, moins de 2 gardes, moins de 4 paysans, plus d'artisans, moins de 12 habitants. Message RP, puis on peut continuer pour tester.
- **Apparence** : ceinture = foyer, teinte de peau, cheveux (longs pour les femmes), barbe pour certains hommes. Pas d'accessoires ni de tailles (risque de faire croire à des mécaniques).

## Ce qui reste pour le MVP (décisions)
- **Recommencer la journée** (sauvegarde du matin) : on garde tel quel.
- **Le Joker** sort de la feuille de route : c'était une idée « si le projet manquait d'ambition » ; il est déjà très ambitieux, et l'originalité vient des mécaniques. **Le jeu sera renommé** (nom à choisir).
- **La lettre du roi** reprend : un simple facilitateur pour prendre la couronne. Colin : « si elle n'arrivait pas, l'Est menacerait de nous faire la guerre… et le roi perdrait beaucoup de légitimité » ; Ysengrin et la coutume du jour 2 en parlent aussi. Une raison de plus de tuer quelqu'un.
- **Mise en ligne** : publication automatique sur GitHub Pages à chaque push (`.github/workflows/pages.yml`), après les tests.
- **Écran d'introduction** revu : le but, les chemins à découvrir, le panneau, toutes les touches.

## Le nom (décision)
Le jeu s'appelle **Grand Theft Poule** (dépôt renommé, rendu public). Les Jokers restent un objectif **à très long terme**.

## Retour de la partie complète (les trois routes)
**Ressenti** : route paysanne simple mais bien ; route noble sympa mais surtout basée sur l'attente ; **route rébellion la meilleure**. Gros point fort émergent : jeter le capitaine dans le canal → le roi quitte le royaume pour chercher un nouveau capitaine → fenêtre pour voler le trésor ; et dénoncer quelqu'un force un garde choisi à aller sur le pont.
**Corrections et décisions :**
- Voler réveille seulement les dormeurs **de la même pièce** (pas ceux d'une maison pour un vol dehors), et seulement un vrai vol ; celui qui se réveille et voit le voleur crie « Au voleur ! ».
- **On ne fait les poches que dans le dos** (ou d'un dormeur, assommé ou mort) : plus de vol de face par erreur.
- **Le roi est au-dessus des lois** : personne ne l'arrête ni ne le juge ; une accusation contre lui fait seulement baisser l'estime de ceux qui y croient (le capitaine le dit, Hugo l'annonce dans son panneau).
- **Le trésor pillé** : les nobles de la grande salle le remarquent aussi, et celui qui le voit le crie à ceux qui sont là.
- **Le soutien (« Untel te suivrait »)** retiré : il ne servait à rien. **Le refus de l'impôt** ne circule plus comme rumeur (on ne peut pas mentir là-dessus non plus).
- **La ronde** ne passe par le pont qu'une heure sur trois environ (sinon côté village).
- **Le cachot** coûte la moitié de son or (versée au trésor).
- **Chaque foyer** a assez d'or au départ pour payer l'impôt du jour 1.
- **La poule** vaut 12 (revendue 6 chez Ysengrin) ; **la bière** coûte 10.
- **Un mort** se distingue d'un dormeur : flaque de sang, gris marqué, « (mort) » lisible de loin.
- **La bière** : offerte à un homme, il la boit et s'effondre un moment (il ne voit plus rien) ; les femmes la refusent. Indice : Gervais.
- **Le pain** : offert, la personne se tourne vers toi et te suit des yeux un moment. Indice : Guillemette (« on salue toujours celui qui nous offre du pain »).
- **Un vieux coffre caché** (10 pièces, à personne) dans la forêt au nord-ouest. Indice : Enguerrand.
- **Infos manquantes ajoutées au panneau** : un noble dit pour qui il voterait ; le roi dit qui il nommerait capitaine, collecteur, messager.

## Retour : rendre les paliers explicites (décisions)
- Le panneau dit clairement qu'on en apprend plus en gagnant la confiance : « Aide-moi, ou fais-moi un cadeau, et je t'en dirai plus » (palier neutre), « Si tu deviens un véritable ami, je te dirai tout » (palier « plutôt bien »), « Prouve-moi d'abord que tu es quelqu'un de bien » (méfiant). L'introduction l'annonce aussi.
- L'introduction ne parle plus des chemins vers le trône (« Comment ? À toi de le découvrir »).
- Le coffre oublié est caché tout au nord-est, derrière le château.

## Retours du premier testeur extérieur (discussion)
- « Je ne pouvais pas tuer le roi, il était toujours entouré » : les failles existent (jour 5 au soir, capitaine au canal, bière…) mais ne s'annoncent pas. Problème de **découverte**, pas de faisabilité.
- Il a foncé sur la séduction de la princesse. **Décision : pas de chemin du mariage** (ce serait « la gaver de cadeaux et tuer le père ») ; le vote rend tout plus organique.
- Aider quelqu'un est austère : il faudrait **un retour visible** (cœurs selon l'ampleur).
- La justice semble **aléatoire** (pas de réaction, puis un garde surgit 10 minutes plus tard) ; le poison n'a pas marché (sans doute pas versé dans le plat) ; l'objet glissé et le procès sont **obscurs**.
- **Trop de texte** dans certaines bulles.
- **Le vote ne porte que sur les nobles et le joueur** : bizarre.
- **Direction** : il faudra tricher pour rendre les systèmes lisibles ; le joueur s'amuse avec ce qu'il manipule, d'autres systèmes restent implacables. Revoir horaires et actions, enrichir les rôles et comportements (chaînes de remplacement : pas de capitaine → on va voir le roi ; le roi agit directement…), et **se mettre au clair avec des diagrammes** : `docs/systemes.md`.

## 0.2 : souple / implacable, dialogues de rue, rôles (discussion)
- Les dialogues des PNJ sont sous-exploités : quand on **croise** quelqu'un, il pourrait lancer une courte phrase (pique s'il ne nous aime pas, info importante…). Proposition dans `roles-0.2.md`.
- **Revoir les rôles un par un** (l'utilisateur dit ce que chacun devrait faire) : support `roles-0.2.md`, avec l'organigramme de qui peut devenir qui. **Résilience des rôles** : tout un organigramme de remplacement (comme le recrutement des paysans en garde).
- **Long terme (hors 0.2)** : le joueur pourra **endosser des grades** (garde, capitaine… roi) et en assurer les fonctions. À garder en tête : décrire les rôles par des devoirs et des gestes, pas par des scripts.
- **Annoncer les occasions** (« le roi dîne seul les soirs de fête ») : **non** ; c'est au joueur d'observer et de préparer un plan.

## v0.2 : décisions (spécification dans `v0.2.md`)
- Ambition plus haute : qualité de vie du joueur **et** du village. Trois étapes : A. le village (rôles, chaise musicale, nominations, recensement, retraits), B. la lisibilité, C. les réglages.
- **Chaise musicale** : on remplace par le rôle juste en dessous (nobles > gardes > paysans). **Formule unique de nomination** : avis de celui qui nomme, +20 enfant de l'ancien titulaire, +10 conjoint (règle aussi la succession royale).
- **Le roi** reste dans la salle du trône, garde le trésor, sort en urgence pour nommer, nomme nobles, capitaine, collecteur ; au-dessus des lois.
- **Le capitaine** pourvoit les postes, recrute, nomme le **tavernier** (grade d'un paysan, qui rentre chez lui la nuit).
- **Recensement** : un corps trouvé → on court prévenir le capitaine, qui prévient le roi ; **appel du soir** implacable (roi : nobles, capitaine : gardes, tavernier : villageois).
- **Vote** : la cour nomme le roi ; le joueur est candidat s'il a payé **30 pièces** à un noble (Proposer → « Me présenter à la cour… »), qui confirme ; si le roi est assassiné et qu'aucun coupable n'est condamné avant le vote, le vote reste entre nobles.
- **Retirés** : le messager, le dîner et le poison, les herboristes (Mahaut fermière, Perrin bûcheron), la potion (le pain soigne). On garde le collecteur.
- **Ysengrin** : dague 30, épée 18. (Le tavernier ne rachète pas.)
- Fenêtres pour atteindre le roi : surtout un problème d'**explication** (bière, pain, fête) ; un PNJ annonce « demain c'est la fête, seul le roi n'y participe pas ».
- **Accusation et procès à refondre** (impossible à comprendre pour le testeur) : proposition d'un **dossier visible avec des preuves qui se comptent** (section 6 de `v0.2.md`), à valider.
- Bug corrigé : le pain figeait un PNJ en marche ; désormais il te suit des yeux seulement à l'arrêt.

## v0.2 : suite (discussion)
- Il faut **expliquer simplement** la justice : ce sont les gardes qui récitent la règle (rôle, réponses à « Accuser… », verdict avec les comptes).
- Les villageois doivent **plus s'apprécier de base** : **équipes de trois** qui s'aiment, avec des **passerelles** entre elles. Proposition dans `v0.2.md` §7.
- **Les objets** : un objet offert ou glissé ne doit pas se retrouver dans la main. Proposition (§8) : main = armes et outils (visibles), poche = le reste (invisible, découvert par la fouille).
- **Deux versions en ligne** : `main` = v0.1 stable (racine du site), branche `v0.2` = version en développement (`/v0.2/`).

## v0.2 : suite (décisions)
- Équipes de trois et passerelles : **validées**. **Tout le monde apprécie le roi au départ** (+30).
- **Preuve « objet »** : trouvée lors d'une fouille et correspondant au crime ; **glissée** = preuve contre le porteur, **offerte** = se retourne contre le donneur (« c'est l'étranger qui me l'a offerte »), **achetée** = contre le porteur ; une épée sur un garde n'est jamais une preuve.
- **Rumeurs** : une rumeur = un seul fait (même si on la raconte plusieurs fois) ; le bandeau affiche la dernière rumeur racontée ; « Répéter : … » en un clic dans « Dire… ».
- Les **poules** ne sont pas claires, alors que c'est le nom du jeu : à discuter.

## Les poules (décision)
Les quatre idées sont gardées : poules vivantes, une poule caquette même dans une poche (elle trahit son porteur, voleur ou victime d'un coup monté), la ponte (un œuf par matin), la Poule d'Or du roi. Pour que ce soit honnête aussi : **acheter un œuf** à un propriétaire, qui éclot en **ta** poule et pond pour toi. La v0.2 passe à quatre étapes : A. village, B. lisibilité, C. poules, D. réglages.

## Poules reportées, procès validé
- **Les poules passent en v0.3** (un vrai système). Précisions : le tavernier rachète au quart de la valeur, poules et œufs valent plus, Josse et un autre paysan ont deux poules de couleurs différentes (deux ventes par jour au plus) ; logique générale : un paysan qui a des animaux vend leur produit (un par jour et par animal).
- **Le procès** (dossier, 2 preuves pour arrêter, 3 personnes pour qu'une rumeur compte, un défenseur par proche, la fouille pour l'objet) : **validé**.

## Retours sur l'étape A (décisions)
- Aude a vu un meurtre (une noyade) sans aller le signaler : désormais, **un témoin d'un meurtre va prévenir le capitaine** (comme celui qui trouve un corps).
- **Le temps** : maintenir T accélère de plus en plus (jusqu'à ×60), relâcher revient à la vitesse normale. **B revient une heure en arrière** (chaque appui remonte d'une heure, jusqu'à 24 h) : on ne loupe plus ce qu'on voulait voir.
- **Le roi a un favori** : Colin (+10). Sans intervention du joueur, c'est toujours lui que le roi ferait noble ou capitaine.

## Procès : le joueur aussi (décisions)
- Les règles du procès s'appliquent au joueur. Pour qu'avoir des amis n'immunise pas : **chaque témoin compte pour 1**, **l'arme sur soi +1**, **deux défenseurs au plus**, et **on ne défend que si on ne croit pas l'accusation**. Le flagrant délit (vu par un garde) se passe toujours de procès.
- **On ne pose plus rien par terre** (pour l'instant) : pour se débarrasser d'une arme, on la glisse sur quelqu'un (moins de chances d'être exécuté… et l'autre est accusé), on la revend ou on l'offre.

### v0.2 B5 — le dossier livré
- « Accuser quelqu'un… » remplace « Un fait… » devant un garde, le capitaine ou le roi : c'est le même mensonge (ou la même vérité), mais il répond avec l'état du dossier (preuves réunies, ce qui manque).
- Les gardes récitent la règle des deux preuves quand on leur demande leur rôle (l'indice de la mécanique).
- Correction : au procès, les faits étaient classés « jugés » avant d'être comptés (0 preuve à chaque fois). Ils sont maintenant comptés d'abord.

### v0.2 B6 — la justice dit sa cause
- Chaque avis de recherche garde sa raison : le crime, le jour (« aujourd'hui », « hier »…), et d'où le sait la garde (« Thibaut l'a vu », « Josse l'a raconté à Hugo », « et l'arme a été trouvée »).
- Elle est dite au joueur partout : le bandeau quand il devient recherché, la ligne d'état (« RECHERCHÉ : … »), le garde qui vient l'arrêter, l'amende ou le cachot. « Qui la garde recherche-t-elle ? » donne le crime, pas la source.
- La réaction immédiate de la victime existait déjà (« Hé ! », « Rends-moi ça ! », « Au voleur ! »).
- Le tavernier explique la bière (assomme les hommes, refusée par les femmes) et le pain (soigne, fait se retourner).

### Retours après l'étape B
- **Colin n'avait pas d'arme** : oubli à son passage en garde (v0.2 A2). Corrigé.
- **« Recherché » mais aucun garde ne venait** : seul le garde qui décidait connaissait l'avis (les autres l'apprenaient en se croisant), et un garde ne reconnaissait pas quelqu'un dans son dos, même tout près. Décision : **un avis de recherche passe aussitôt à toute la garde** (raccourci assumé, comme les annonces publiques), et un garde éveillé reconnaît une personne recherchée à 2,5 cases ou moins, même de dos. Conséquence : le bouc émissaire est arrêté plus vite, souvent jugé avant le vote.
- **Le cœur brisé était moche** (cœur gris barré) : remplacé par un cœur rouge sombre fendu en zigzag, qui tombe.
- **Le rôle était trop long** : la justice sort du « Quel est ton rôle ? » et devient deux questions : « Quelle est la justice ici ? » (à tous : crimes et peines) et « Comment fonctionne un procès ? » (au capitaine et au roi, ceux qui jugent).

### v0.2 étape C — premiers réglages (sans nouvelle partie de test)
- Semaine simulée sans joueur : stable. Cycle du trésor équilibré (impôt 30, paie 20, fête 10).
- Le travail ne vide plus la bourse du paysan : la paie (2 pièces de l'heure) est produite par le travail. Raison : sinon le joueur honnête ruinait 4 foyers (qui ne payaient plus l'impôt) et gagnait trop peu pour le parrainage et la dague.
- Les nobles du château veillent avec le roi, tournés vers le trône, sauf le soir de la fête. Raison : le roi était seul tous les soirs, porte ouverte, ce qui rendait la fête inutile et contredisait les indices. Conséquence : un roi tué dans la grande salle en journée l'est sous les yeux de la cour.
- Tests de non-régression : `tests/semaine.test.ts`.

### Retours de partie (étape C)
- **« Me présenter à la cour ? »** → « Te présenter à la cour ? » (c'est le noble qui parle).
- **Le pain** : il ne suit plus des yeux. Il s'arrête pour le manger, **figé**, tourné vers l'endroit d'où on le lui a offert : on peut passer dans son dos (glisser un objet, poignarder). C'est l'intention d'origine.
- **« Recherché pour la mort d'Aldric : Aldric l'a vu »** : le coup de dague était enregistré avant la mort, et le roi, qui juge, « voyait » son propre assassinat. Désormais la victime d'un coup dans le dos ou achevée à terre ne voit rien, et personne ne juge son propre meurtre.
- **Le tavernier refusait de l'aide le jour 2** : l'option « Ton aide » disparaissait dès que le PNJ bougeait. Elle est maintenant toujours proposée aux travailleurs ; s'il ne peut pas, il dit pourquoi (« Je ne travaille pas en ce moment… », « Reviens demain : 3 heures par jour, pas plus »).
- Les poules (bugs) : en v0.3, avec leur refonte.

### Retours de partie (2) : confort et lisibilité
- **Les phrases des faits** : « Tu m'as offert du pain ! » (et non « Tu m'a offert un cadeau ») ; même correction pour volé, bousculé, attaqué, aidé. Le cadeau est nommé.
- **Rumeur de vol : on choisit l'objet** (de l'or, une poule, du pain, une chope de bière, une dague, une épée). Le même vol du même objet reste une seule rumeur.
- **Options grisées avec la raison** plutôt qu'un refus après coup : décision générale pour tous les menus, quand la raison est connue d'avance (boutique fermée, pas assez d'or, déjà deux cadeaux aujourd'hui, rien à offrir, travail impossible maintenant ou déjà fait, déjà dit du bien/du mal de cette personne aujourd'hui, rumeur déjà connue). Les refus qui sont des réactions (il ne te croit pas, il ne veut pas se soulever…) restent des réponses : c'est de l'information.
- **On ne parle plus (ni ne frappe) à travers un mur.**
- **Le pain coûte 7** (au lieu de 2) : il fige, soigne et fait plaisir, c'était trop bon marché.
- **Triche V : les portées.** Affiche, pour les PNJ proches, ce qu'ils voient (cône coupé par les murs ; rouge pour les gardes), le cercle où ils sentent quelqu'un même de dos (1,4 case), la portée où un garde reconnaît un recherché (2,5) et ta portée pour parler (2,5). Pour juger si c'est cohérent ; la vue de jour (8 cases) est peut-être trop large, à rediscuter après essai.
- **Le trésor a son aspect** : coffre rouge royal cerclé d'or, couronne sur le couvercle, un peu plus grand.

### Test d'un nouveau joueur → la v0.3 change d'objectif
- Retour : intéressant mais trop complexe ; il a fallu le guider tout le temps. Les joueurs prennent « devenir roi » pour l'objectif imposé, galèrent, et jouent comme dans un RPG (faire monter les relations une à une) sans découvrir les mécaniques.
- Décision de l'utilisateur : **la v0.3 portera sur ces problèmes** (les poules passent en v0.4).
- Proposition de Claude, à valider : `docs/v0.3.md` (des envies plutôt qu'un objectif, des règles visibles, moins de grind, des mensonges crédibles, trésor et paie liés, attendre jusqu'à…, corrections).
- Deux bugs confirmés en cherchant les causes : la fouille ignore l'objet dès que le garde croit l'accusation ; le rayon « tout près, même de dos » laisse voir l'objet qu'on tient (donc glisser une arme se voit).
- Réponses sur la v0.3 : mensonges = attribuer un crime existant (validé) ; information payée en or, pain, bière ou poule, Ysengrin vend des poules (validé) ; vue en rectangle devant soi, rien dans le dos (validé dans le principe). À confirmer : demandes = désirs issus de la simulation (pas un tuto) ; vol du trésor → impôt exceptionnel, pour que la grève et le vol se complètent au lieu de se remplacer.
- Demandes des villageois : reportées (trop compliqué). Impôt exceptionnel : refusé. Proposition simple : retirer la grève de l'impôt, paie des gardes chaque matin (à confirmer).

### Étape A et carnet (sur la branche v0.2)
- La v0.3 « prise en main » se fait sur la branche **v0.2** (décision de l'utilisateur).
- Page de triche dans le jeu : non (elle montre tout). À la place, **le carnet** (Tab) : seulement ce que le joueur sait, le reste grisé « à débloquer » (idée de l'utilisateur : griser aussi les infos importantes → les 12 secrets du village). La triche passe sur F2.
- Vue en rectangle : 5 cases de large, 6 de long le jour, 3 la nuit, rien dans le dos. Conséquences : le trésor est déplacé devant le trône (le roi le voit) ; un garde ne reconnaît plus un recherché dans son dos ; voir quelqu'un mourir, même sans coupable, fait prévenir le capitaine.
- Paie des gardes chaque matin (1 pièce chacun) ; un matin sans paie coûte 20 d'estime pour le roi : deux matins, et la garde le lâche. La grève de l'impôt est retirée.
- Assommé : le temps file ×4 avec un compte à rebours (la durée de jeu reste la même).

### Étape C (moins de grind)
- Changement de palier affiché au-dessus du PNJ (« Josse : Connaissance → Ami ») : un cadeau ou un service a un effet visible.
- Écho d'équipe : 30 % de l'effet d'un travail ou d'un cadeau va aux deux coéquipiers.
- Tournée à la taverne : 15 or, +8 d'estime pour chaque présent, une fois par jour.
- L'information se paie (5 or, ou un pain, une bière, une poule) : le panneau dit alors tout (palier le plus haut, pour cette fois), sans faire monter l'estime.
- Bilan de l'impôt annoncé au dépôt (annonce publique).

### Étape D (mensonges crédibles)
- On n'invente plus de crime : « Raconter qui a commis un crime… » (et « Accuser… » aux autorités) liste les crimes que le joueur a commis ou qu'on lui a racontés dans un panneau ; on choisit ensuite le coupable.
- On ne croit le joueur qu'au palier Ami (avis ≥ 15).
- Démenti : un PNJ qui a vu le vrai coupable refuse le mensonge, et le dit.
- (Pas encore : la propagation des démentis dans le village.)

### Démentis et écho (retours de l'utilisateur)
- **L'écho n'est plus « l'équipe »** (jugé trop figé) : ce qu'on fait pour quelqu'un plaît à ceux qui l'apprécient beaucoup (palier Proche, avis ≥ 40), proportionnellement à leur avis. Au départ, ce sont surtout ses coéquipiers ; ensuite, ça suit les relations réelles.
- **Les démentis se propagent** : un témoin du vrai coupable dément le mensonge (quand le joueur le lui raconte, ou quand la rumeur lui parvient). Le démenti est un fait qui circule (« Berthe dit que l'étranger a menti : ce n'est pas Arnaud qui a volé Josse, c'est Raoul »). Qui connaît le mensonge et le démenti tranche : s'il croit plus celui qui dément que le joueur, il oublie le mensonge et apprécie moins le joueur ; sinon il garde le mensonge.

### Étape E (ambitions et hauts faits)
- Ambitions dans le carnet : riche (or), aimé (amis et proches), roi (trois chemins). Décision de l'utilisateur : chaque chemin se débloque en discutant (son secret), puis l'avancée est **exacte** (combien de nobles voteraient pour toi, ce que répondrait le capitaine, combien de paysans te suivraient et savent le trésor vide).
- 14 hauts faits, grisés avec ce qu'il faut faire : une liste d'idées d'essais (ami, proches, riche, tournée, vol sans témoin, glisser un objet, bière à un garde, trésor, meurtre sans témoin, cachot, bouc émissaire, candidat, tous les secrets, roi).

### Audit des phrases des PNJ
- Relevé de toutes les bulles et messages d'une partie simulée animée. Corrigé : élisions (« d'Aude », « qu'Isaure », « au trésor »), accords au féminin (morte, poignardée, exécutée, sur elle), « dans ma/ta poche », « Toi » pour un ancien joueur (→ « l'étranger »), « à la couronne » (→ « au trésor du roi »).
- Les bulles ne sont plus coupées à 42 caractères : 3 lignes de 30 caractères, en gardant des phrases entières ; la ponctuation reste collée au mot ; une longue bulle reste affichée plus longtemps.
- Le démenti est raccourci : « Berthe dit que l'étranger a menti : le voleur, c'est Raoul. »

### Retours : yeux, fondu, « que va-t-il arriver », poules
- L'image est agrandie d'un facteur entier (×2, ×3 selon la hauteur de la fenêtre) au lieu de ×1,5 : chaque pixel du dessin a la même taille (les yeux étaient inégaux, les rayures des champs aussi).
- Pendant un fondu au noir, les effets (cœurs, or, PV, paliers) attendent la fin ; après le travail, ils restent visibles 1,5 s avant la réponse.
- « Que va-t-il arriver à… ? » ne propose que les gens mis en cause (accusés par le joueur, recherchés, en attente de procès) et le joueur.
- Ysengrin vend des poules (12 or).

### « Le roi ressuscite » (retour de partie)
- Ce n'était pas un bug : frappé à l'épée devant tout le monde, le roi tombe **assommé** (0 PV), pas mort ; le joueur est arrêté pour agression (cachot), et le roi se relève. Pour tuer, il faut l'achever à terre.
- Plus clair maintenant : « Aldric s'effondre, assommé. Il n'est pas mort : il se relèvera. Frappe encore pour l'achever. » ; le nom d'un assommé s'affiche en jaune, celui d'un mort en rouge.
- Corrigé au passage : « Hugo vient t'arrêter… » se répétait en boucle ; une seule fois par avis de recherche.

### Bug : tuer le roi à l'épée → enfermé pour « coups »
- Cause : le premier coup lance un avis de recherche pour coups (cachot) ; le meurtre, vu par un seul noble (1 preuve sur 2), ne relance pas d'avis ; à l'arrestation, la garde classait TOUS les faits connus (meurtre compris) sous la peine déjà décidée.
- Correction : à l'arrestation, la peine retenue est celle du crime le plus grave que la garde connaît (vu par un garde : sans procès ; sinon, procès le lendemain), avec la raison mise à jour. Un fait qui arrive pendant qu'on attend son procès rejoint le procès (au lieu d'un nouvel avis de recherche). Message de mort au joueur : « Tu es mort, exécuté par la garde. »

### Audit logique du code (relecture + scénarios simulés)
Corrigé :
- **Procès** : on jugeait la PREMIÈRE affaire de la liste, pas la plus grave (un accusé de meurtre sans preuve pouvait être condamné à mort sur des coups vus par deux témoins). Le procès juge maintenant l'affaire qui fixe la peine.
- **Besoin d'un procès** : il se mélangeait entre crimes (un vol vu par un garde dispensait de procès un meurtre connu par rumeurs, et inversement). Il suit maintenant le crime le plus grave ; à l'arrestation, la peine retenue est celle du crime le plus grave connu.
- **Cachot** : arrêté avant 6 h, on restait enfermé jusqu'au lendemain 6 h (28 h). Libéré au prochain 6 h.
- **Défenseurs** : un ancien ami brouillé avec l'accusé le défendait encore (avis de départ). Seul l'avis actuel compte.
- **La mort du roi** : un vol ou des coups contre le roi comptaient comme « la mort du roi » (« La cour est rassurée… », report du vote). Seul le meurtre compte.
- **Le roi en mission** (nommer quelqu'un) était déclaré « disparu » à 9 h ou 19 h.
- **Le peuple** n'apprenait le trésor vide que par les gardes impayés : un vol du trésor raconté compte aussi.
- **Oublier un mensonge** (démenti, victime revue vivante) rend l'estime retirée à l'innocent ; « Elle est bien là ! » au féminin.
- **Le nouvel étranger** (après la mort) héritait de l'ancien : avis de recherche, procès, parrainage, rumeur, carnet, et les rumeurs de l'ancien menaient à lui. Tout reste attaché à l'ancien ; les secrets et hauts faits du joueur restent.
- **Promotions** : un recherché pouvait être fait noble ou capitaine.
- **Textes** : « tu as refusé de te rendre » dit pourquoi l'amende devient le cachot ; « il paiera l'amende » (et non « on va le juger ») pour un vol ; « on lui a volé un pain ».
- **Testeur automatique** : vérifie aussi la cohérence des charges (le capitaine est un garde…, une seule charge par personne, trône vide seulement si un vote est prévu, pas de recherché mort). 30 parties au hasard passent.

## Refonte — séance 1 : la vision
- Pas d'histoire principale ni de quêtes à la *Skyrim* ; mais des PNJ qui proposent des quêtes, tirées d'une réserve écrite à la main, résolues librement.
- Les Jokers ne font plus partie de la vision : ils sont remplacés par des PNJ plus vivants, qui interagissent entre eux.

## Refonte — séance 2 : le monde (en cours)
- L'île entière dès la conception (les trois royaumes) ; une journée = 10 minutes ; un événement chaque jour. Remarque de Claude : on conçoit l'île entière, on construit d'abord un royaume.
- **Pas de nouveau MVP** (décision de l'utilisateur) : on conçoit tout le jeu en détail, on fait un plan d'implémentation complet, puis on construit d'un bloc. Le contenu sera écrit en données (YAML) réutilisables par le code.
- Les trois royaumes du GDD sont gardés ; ~5 minutes (une demi-journée) d'un royaume à l'autre ; un événement chaque jour dans chaque village ; les mêmes règles partout.
- La carte : Excalidraw n'est pas pratique ; l'utilisateur **décrit**, Claude **dessine** à partir de données (`refonte/cartes/ile.json` → `ile.png`), réutilisables pour le jeu. Plus tard, des sous-cartes (royaumes, forêts, hameaux).
- Carte version 3 : les plaines sont le premier royaume (plage d'arrivée au sud) ; le port autour d'une crique, trône sur le grand navire ; trois bandes de bandits de caractère différent ; six chemins ; rochers le long des forêts (pas de contournement par la mer). Détail : `refonte/cartes/ile.md`.
- Carte version 4 : forêts, bois et ponts à personne (sauf un pont dans ou à côté d'une ville) ; deux bois au centre pour les plaines ; un micro-village marchand au carrefour du centre. Le cycle des ressources est remis à plus tard (question de systèmes, pas de carte).

## Refonte — séance 4 : rôles, rangs, missions (en cours)
- Demande de l'utilisateur : lister tous les rôles, grades et missions utiles ; simplifier les systèmes, peut-être avec plus de PNJ.
- **Décisions de l'utilisateur** : **pas de figurants** (tous les PNJ sont à part entière) ; **on oublie les rumeurs, les mensonges** et le reste : retour à des choses beaucoup plus simples. Pour l'instant, **juste une liste** de rôles, de grades et de missions (`refonte/04-roles.md`), que l'utilisateur complète ; pas de réputation ni d'opinion à ce stade.
- **Le modèle des PNJ à redéfinir** (remarque de l'utilisateur) : avec rôles / grades / missions, un garde ne fait plus rien si le capitaine meurt, les métiers du peuple n'ont rien en commun, et il faut arbitrer entre rôle, mission et grade. Limites de la v0.2 relevées par Claude : tout dépendait des chefs (et de ce qu'ils savaient), pile de priorités à 7 étages, catégories qui n'en étaient pas (fermier = bûcheron = saunier), cas particuliers dans le code, habitudes au hasard, une machine par mission. Proposition (`refonte/04-roles.md`, partie A) : **catégorie** (peuple, garde, cour, hors-la-loi : journée, réactions, échelle de grades) × **poste** (lieu + horaires + activité ; le métier n'est que le nom du poste) × **grade** (titre : insigne, accès, droits ; jamais un comportement) ; **le monde tourne sans chefs** ; place vide reprise automatiquement à 6 h, annoncée par le crieur ; **une mission remplace le poste** (une à la fois, avec échéance, le poste vide se voit) ; priorités sur quatre lignes : réaction > mission > événement du jour > journée.
- **Modèle des PNJ, version 2** : la version 1 est jugée confuse et « designée de nulle part ». L'utilisateur donne six critères : code réutilisable (une structure de comportement qui épouse les affaires du PNJ), remplacement facile, souplesse (escorte, voyage), occasions pour le joueur (et incarner les rôles), place aux nouveaux (enfants, nouveaux venus, joueur), clarté. Proposition de Claude (`refonte/04-roles.md`, partie A) : **rôle** (une journée écrite une fois, quatre façons de travailler) + **affaires** (maison et habitudes à la personne ; lieu de travail, logement de fonction et outils au rôle) + **équipe** (chef, grades = place dans l'équipe, relève connue) ; **la relève prend la place le lendemain à 6 h**, la place du bas va à un jeune, au joueur, à un journalier ou à un nouveau venu ; **la mission est une parenthèse** (à la fin, on reprend la journée à l'heure qu'il est) ; priorités : réaction > mission > journée ; le joueur commence journalier.
- **Modèle des PNJ v2 validé.** La v0.2 est terminée (la version du MVP) ; on conçoit la **V1** ; le code viendra plus tard sous le nom **v0.3**.
- **Le patron de personnage** et onze personnages types (`refonte/05-personnages-types.md`) : identité, rôle, groupe, équipe, grade, chef, relève, affaires à lui / au rôle, savoir-faire, journée type, journée avec missions, le rôle joué par le joueur, les occasions. Propositions de Claude : semaine de 5 jours avec un calendrier des plaines (impôt, livraisons, marché, audience, fête), marchés qui tournent d'un royaume à l'autre (le marchand itinérant fait le tour de l'île), deux jours d'absence = la place perdue.

## V1 — la vie organique (décision majeure)
- L'utilisateur : « on a des visions trop différentes » ; l'intérêt principal du jeu est **organique / systémique** : les PNJ agissent selon leurs besoins et leurs moyens (« s'il a assez de pain, il fait X »), pas de jour fixe scripté, pas d'objets personnels façon RPG classique. Très ambitieux, assumé.
- Idées de l'utilisateur : le paysan cherche chaque matin à améliorer sa condition (acheter un meilleur outil au marchand s'il en a les moyens) ; outils bois < pierre < fer, qui s'usent et cassent et fixent la quantité récoltée ; le soir il vend sa récolte (au boulanger) et achète du pain (une ration par jour) ; en fin de semaine, il épargne pour améliorer sa maison : stade 1 (bois) bien se reposer, stade 2 (pierre) avoir une femme, stade 3 (fer) avoir un enfant ; le pêcheur améliore son bateau ; tous les métiers sur le même moule, en harmonie.
- Rangé par Claude dans `refonte/06-vie-organique.md` : la règle de base (des règles, jamais des histoires), la boucle d'une journée, les trois paliers, la table des métiers, la maison et la famille, ce que ça donne au joueur, ce qu'il reste à trouver (l'or, les prix, le marché sans jour fixe, la faim, les chefs, les risques). Remarque de Claude : les trois paliers correspondent aux trois royaumes (bois des plaines, pierre des montagnes, fer du port), donc monter d'un palier oblige à commercer. `05-personnages-types.md` est à réécrire dans cet esprit.
- Décisions de l'utilisateur sur la vie organique : **or en quantité fixe** ; **prix qui évoluent**, fixés en trichant à partir des quantités totales connues du jeu ; **le marchand** achète aux artisans et va revendre dans une autre ville ; **des équations** (la récolte dépend de la faim ; on peut mourir de faim) ; **six ressources de base** (poisson, moutons, blé ; bois, pierre, fer) qui suffisent pour nourriture, vêtements, outils et améliorations ; les simulations, c'est pour bien plus tard. Ajouts de Claude : le parcours des biens, la forme des équations ; remarque : il faut des prix par ville ou par royaume, sinon le marchand n'a aucune raison de voyager.
- **Prix par royaume** : accepté. Question de l'utilisateur : les outilleurs et constructeurs se déplacent-ils, chaque royaume en a-t-il, qui fait les outils des bergers ? Proposition de Claude (`06-vie-organique.md` §11) : un outil = un palier + une usure, dessiné selon le métier ; chaque royaume maîtrise sa matière et lui seul (charpentier/bois, maçon/pierre, forgeron/fer) ; les objets voyagent avec le marchand, les bâtisseurs se déplacent pour bâtir chez les autres.
- **Méthode : on conçoit la « v10 »** (la version ultime, tout fonctionne ensemble), puis on écrème pour la v1 ; une simplification se note « V1 ? » (ex. : l'outil unique de Claude, gardé pour l'écrémage ; le charbon dans la v10, sans doute pas dans la v1).
- Refusé : « un seul royaume maîtrise sa matière ». À la place, **la rareté** : bois très commun, pierre moins, fer rare ; **palier 1 = bois, palier 2 = bois + pierre, palier 3 = bois + pierre + fer** (alliage). **Des outils pour tout** et plein de ressources.
- **Les nourritures se combinent** : farine + farine (pain) < farine + poisson < farine + mouton (des chaussons) ; les plaines, grands producteurs, sont le grenier de l'île. `06-vie-organique.md` réécrit en entier dans cet esprit.
- Réponses de l'utilisateur : poisson et mouton se mangent seuls (nourrissent moins) ; **l'or est réparti au départ puis circule** (pas de création ; où il s'entasse sert de diagnostic) ; artisans pas tranchés (v1 : chacun fait lui-même ; v10 : de tout partout, certains meilleurs) ; règles des chefs de la forme « état observé → décision » (impôt selon la richesse du peuple, escorte ou trésor selon le nombre de gardes) ; pas de cultures à la Stardew avant l'après-v10 ; v10 : sel, herbes, lin (chacun avec un usage) ; **pas de poules ordinaires, mais une poule aux œufs d'or**, enjeu entre royaumes (comme l'anneau unique), peut-être seule source d'or. Proposition de Claude pour les artisans : tout le monde peut tout faire soi-même lentement, l'artisan le fait plus vite contre paiement ; les artisans de la matière locale sont les plus rapides ; une maison est un chantier, le riche fait venir le bâtisseur (le voyage découle du choix).
- **Règle des artisans validée** ; elle découle de : **on peut toujours récolter ou fabriquer à la main, c'est juste plus long** (règle le cas du PNJ sans outil ; évolution logique). Il faut des **règles de décision** au cas par cas. Le roi : plus tard (guerres, vol de la poule). La poule : à définir en détail.
- Séance suivante (`refonte/07-decisions.md`) : le format unique d'une règle (**Quand · Si · Alors · Sinon**), l'ordre des besoins (survivre, manger, dormir, travailler, améliorer, famille), et douze décisions de base (manger, outil, travailler, vendre, acheter à manger, dormir, chantier, la faim qui pousse à mendier puis voler, la famille).
- Validé : l'ordre des besoins ; le format (le « Sinon » peut renvoyer à une autre règle : des chaînes de règles). **Les citoyens ne volent pas** ; la faim peut pousser à **devenir bandit**, et ça s'arrête là.
- Question de l'utilisateur : un graphe de relations entre tous les PNJ, est-ce gourmand ? comment fait RimWorld ? Réponse de Claude (`07-decisions.md` §6) : pas gourmand pour l'ordinateur ; le coût est la conception et la lisibilité. RimWorld : avis de −100 à +100 = somme de souvenirs qui s'effacent + éléments fixes (parenté, traits), interactions quand on est proches, couple par approches, tout visible dans l'onglet Social, mais beaucoup de hasard. Proposition : on ne connaît que ceux qu'on côtoie ; peu de causes visibles (temps passé ensemble, actes) ; couple sans hasard (assez d'estime + maison de stade 2) ; l'avis change des décisions ; le joueur dans le même graphe.
- **Relations validées** (graphe construit en se côtoyant, peu de causes visibles). **Le hasard n'est pas interdit** (correction de l'utilisateur) : un peu, par-ci par-là, comme dans RimWorld ; Claude propose de le garder pour la variété, pas pour ce que le joueur doit prévoir.
- Maisons (question de l'utilisateur) : en couple, la maison vide revient à l'enfant devenu adulte ; à la mort sans héritier, elle revient au roi qui la revend. Proposition de Claude (`07-decisions.md` §7) : le couple vit dans la meilleure maison ; héritage conjoint → enfants → roi ; le royaume revend aux nouveaux venus, journaliers, enfants devenus adultes, au joueur ; terrains libres vendus par le roi.
- Tableau des maisons validé. **Le hasard, précisé** : permis dans les choix des PNJ (un marchand qui choisit sa destination), **interdit sur les conséquences d'une action** (pas de « 70 % de chances que le vol passe »).
- **Les rôles refaits et tous les PNJ formalisés** (demande de l'utilisateur) : `refonte/05-personnages-types.md` réécrit (patron d'un PNJ, patron d'un rôle, ce que fait chaque rôle, équipes et grades, règles propres à chaque rôle au format Quand · Si · Alors · Sinon, le rôle joué par le joueur, le peuplement) ; **153 PNJ et 62 maisons** en données (`refonte/contenu/pnj.json`), récapitulatif généré et vérifié (`contenu/pnj.md`, `node scripts/pnj-recap.mjs` : couples sous le même toit en stade 2+, enfants en stade 3, un seul chef par équipe…). Retirés : jours fixes, objets personnels, figurants, guilde des voleurs, éleveuse de poules, mendiant (un état), crieur (en question).
- **Retours de l'utilisateur sur les rôles** (intégrés en tête de `05-personnages-types.md`, à appliquer après questions) : pas de boulanger ; herboriste seulement au port, tisserand seulement aux montagnes, meunier seulement aux plaines ; cuisiner demande des herbes ; pas de pourriture, poisson et mouton à cuisiner avant de manger ; l'herboriste fait une tournée en forêt (lin, plantes) ; maçon + charpentier = constructeur ; pas de bailli ; pas d'enfants (on naît à 10 ans et on travaille) ; « noblesse » au lieu de « famille royale » ; outilleurs seulement aux plaines, armuriers seulement au port, constructeurs seulement aux montagnes (faire soi-même reste possible, plus lentement, comme la cuisine) ; les lieux de travail s'améliorent en trois paliers ; les bandits commercent comme tout le monde (forêt noire : herboristerie ; volcan : poisson ; montagnes : moutons) ; le roi sera lié aux poules ; le berger reste à son lieu ; le tavernier s'occupe des journaliers.
- Réponses de l'utilisateur, intégrées (`05-personnages-types.md` réécrit, `contenu/pnj.json` refait) : un cuisinier par royaume (meunier fusionné avec le boulanger aux plaines, herboriste au port, tisserand aux montagnes), dont le lieu de travail s'améliore ; tout le monde peut cuisiner, plus lentement ; recettes : poisson + herbes, mouton + herbes, farine + farine, farine + poisson, farine + mouton ; le blé doit être moulu ; pêcheur = récoltant pur ; plus de saunier ni de sel ; l'intendant reprend les tâches du bailli (ou tavernier, capitaine, roi) ; le constructeur améliore plus vite que le travailleur, et fait les bateaux ; les vêtements protègent et servent de rembourrage aux armures ; la taverne est le bureau d'embauche et le logement des journaliers (le rôle du joueur au début) ; âges : 10-20 jeune, 20-40 adulte, 40-50 vieux, mort à 50 ; les chevaliers sont des nobles ; bandits : où ils vendent, à voir. L'utilisateur autorise à changer les noms : quelques-uns adaptés aux nouvelles fonctions.
- Recettes, du moins au plus nourrissant : poisson + herbes < mouton + herbes < farine + farine < farine + poisson < farine + mouton. Une année : proposition de Claude, 10 jours de jeu (une vie ≈ 67 h ; une mort de vieillesse tous les 2-3 jours sur l'île ; le joueur vieillit aussi). Trois brainstorms à faire : bandits / lois / justice ; missions journalières / taverne ; organicité du royaume.
- Brainstorm B2 (missions journalières et taverne), proposition de Claude (`refonte/08-taverne-journaliers.md`) : « la louée » chaque matin à la taverne (les patrons qui ont plus de travail que de bras et de quoi payer viennent proposer une journée ; le tavernier l'écrit sur son ardoise ; le joueur choisit, les PNJ prennent la mieux payée) ; cinq modèles (récolter, porter, bâtir, escorter, servir) ; le patron paie à 18 h ; sans offre, on récolte à la main ; trois chemins pour monter (se faire connaître d'un patron, épargner pour acheter un lieu, apprendre chez un maître) ; la taverne : lits, bière, plats, relations, ardoise des prix, trois paliers ; la première journée du joueur écrite.
- Remarque de l'utilisateur : quand un patron propose-t-il exactement ? « Rien comme une charge de travail dans nos mécanismes : il bosse et il produit. » Proposition de Claude (`08` §2 révisé) : **les places d'un lieu de travail** (selon le palier) ; chaque matin, **le patron embauche s'il a une place vide, si une journée de plus rapporte plus qu'elle ne coûte (production × prix du royaume > prix d'une journée) et s'il peut payer** ; le prix d'une journée suit l'offre et la demande ; l'économie se règle seule ; les chantiers, le portage, l'escorte et le service ont une quantité de travail propre ; un journalier souvent repris devient ouvrier.
- Remarque de l'utilisateur : la proposition « places + question du patron » ajoute un chef de production et plein de nouvelles mécaniques. **Version 2 de `08`, sans aucune règle nouvelle** : le journalier est la troisième possibilité de « faire soi-même ou payer quelqu'un » (moins cher que le constructeur, plus rapide que seul) ; les offres viennent des chantiers et des marchands qui cherchent une escorte ; deux missions (bâtir, escorter) ; la louée et l'ardoise comme seul affichage ; monter = prendre une place libre ou acheter un lieu. Les idées écartées sont dans `idees-en-vrac.md`.
- L'utilisateur préfère la v2 ; la taverne n'a pas besoin d'une part (elle a les chambres). Il propose d'aller plus loin : **les habitants viennent à la taverne payer un service ; le joueur prend ces quêtes (de 7 h à 8 h, plusieurs) ; les PNJ peuvent les prendre aussi ; peut-être que c'est ainsi que la demande se fabrique** (le paysan écrit qu'il veut une houe en pierre → l'outilleur la produit → le marchand l'apporte). Brainstorm v3 de Claude (`08`) : **l'ardoise des commandes** ; une commande = le « Sinon » d'une décision existante quand rien n'est disponible sur place ; n'importe qui la prend ; chaînes de commandes ; le marchand relie les ardoises des royaumes ; une mécanique qui en remplace quatre (achat-revente du marchand, commandes des artisans, embauche des journaliers, escorte) et donne une bonne part des quêtes.
- **L'ardoise des commandes validée** (« pas ce que j'imaginais, mais bien mieux ») ; les risques sont réels, il faut l'amener progressivement. Proposition d'étapes : commandes simples → commandes des artisans → chaînes → marchands qui relient les ardoises → chefs qui écrivent aussi.
- Brainstorm B3, l'organicité du royaume (`refonte/09-organicite-royaume.md`), proposition de Claude, le moins de mécaniques nouvelles possible : l'intendant regarde le trésor (impôt de fin de semaine, vend ce qui est libre via l'ardoise, commande des travaux quand le trésor déborde pour remettre l'or en circulation), le capitaine regarde la garde (recrute ou renvoie selon le trésor), le roi nomme quand une place de chef n'a pas de relève (le reste avec les poules) ; naissances (une par an au plus, maison de stade 3) ; nouveaux venus quand l'île a plus de places libres que de journaliers ; un journalier sans travail part vers un autre royaume ; la faim mène aux bandits, et un bandit qui a de quoi s'installer revient. Sept petites règles nouvelles, listées.
- Réponses de l'utilisateur sur B3 : l'intendant va récolter l'impôt chez les gens, pas de dette ; le roi décide de ce qu'on construit, nomme, et aura un rôle avec les poules et les conflits ; une garde « constante » plus une réserve renvoyable ; un paysan doit pouvoir devenir garde ; peu de nouveaux venus, pas « le truc classique », le renouvellement par les naissances ; migrations validées ; bandit ↔ citoyen d'accord dans l'idée (« de quoi s'installer » à définir ; quand on souffre trop on devient bandit ; les bandits mangent peu ou pas). Piste de l'utilisateur : journalier = statut neutre, on devient quelque chose selon les annonces (capitaine → gardes, tavernier → paysans, roi → nobles), avec des choses à accomplir. Version 2 de Claude (`09`) : les annonces de places sur l'ardoise, avec une condition chacune ; tout le monde peut prendre une annonce qui rapporte nettement plus (le paysan devient garde) ; garde permanente + réserve ; chantiers du roi quand le trésor déborde (créer des places) ; le jeune naît journalier ; les naufragés, rares ; le bandit se range s'il peut payer un lit et prendre une annonce ; les bandits vivent de leur récolte.
- **B3 validé** : annonces de places avec conditions ; on garde la chaise musicale ; le nombre d'annonces du peuple dépend des maisons et terrains de production disponibles, géré globalement par le roi, le tavernier ne fait qu'afficher ; naufragés validés ; l'impôt impayable : on donne ce qu'on a ; les bandits auront des règles spéciales (brainstorm B1).

## V1 — brainstorm B1 : bandits, lois, justice
- Proposition de Claude (`refonte/10-hors-la-loi-justice.md`), à partir de ce qui était déjà discuté (les quatre règles du meurtre, pas de rumeurs ni de procès, les étoiles à la GTA, les yeux des témoins, le bannissement, pas de hasard sur les conséquences) : trois crimes et trois peines (vol : rendre + amende ; agression : cachot jusqu'au matin ; meurtre : banni du royaume) ; un crime n'existe que s'il est vu ; le témoin crie et court au garde ; les étoiles et l'alerte qui retombe (sauf le meurtre) ; tout le royaume reconnaît un banni (sauf déguisé, v10), le roi peut pardonner ; règles des bandits : vivent de leur récolte, recherchés seulement pour leurs crimes vus (vendent là où ils ne sont pas bannis, sinon au village marchand), attaquent une escorte plus faible (assommer et voler), tempérament par bande (lac paisible, forêt qui attaque, montagnes au péage), recrutent miséreux et bannis, chassés via l'ardoise (haut fait du chevalier) ; la boucle famine → bandes → muraille et chasse → retour en ville.
- Réponses de l'utilisateur sur B1 : tout validé ; vision des témoins bien plus grande que dans le MVP ; trois crimes suffisent ; pas de témoin payé ; étoiles visibles à la GTA en entrant dans la zone d'un royaume (trois étoiles = banni) ; bandit recherché seulement pour ses crimes vus ; le roi peut pardonner. Le tempérament fixe des bandes n'est « pas ouf » : chaque bande a un chef, les autres récoltent, le chef emmène certains en embuscade, et c'est l'environnement qui doit pousser la bande à agir. Version 2 de Claude : le besoin (ce que rapporte la récolte), les cibles (les chemins, l'ardoise), le rapport de force (embuscade si nettement plus fort, péage si à égalité, rien sinon ; tranquilles si des gardes rôdent). À faire : un brainstorm B4 sur les marchands et leur village.
- Précision de l'utilisateur : l'embuscade n'est pas une cible choisie ni une probabilité ; **le chef décide de tendre une embuscade (selon le besoin de la bande), et elle tombe, par chance ou non, sur qui passe** (un marchand, le joueur…) : des déplacements organiques qui se croisent. H9-H10 réécrits (plus de lecture de l'ardoise pour viser une cible).

## V1 — brainstorm B4 : les marchands et le village marchand
- Proposition de Claude (`refonte/11-marchands.md`), à partir de ce qui existe (routine, prix par royaume, ardoise, escorte, embuscades, or fixe, paliers, journalier) : le voyage en quatre règles (livrer, vendre, prendre des commandes ; charger dans la limite de ce qu'on porte ; destination avec un peu de hasard ; chemin le plus court sauf s'il s'y est fait attaquer, escorte si la marchandise le vaut) ; ce qu'il porte s'améliore (hotte, mule, charrette) ; s'il est volé : il garde son or au coffre et ne perd que son chargement, rentre et repart, ou redevient journalier s'il n'a plus rien ; il témoigne, les bandits vus deviennent recherchés ; le village marchand : la maison des marchands, un marché neutre (les bannis et les bandits y vendent), l'auberge et son ardoise ; la trêve du carrefour (les bandits n'attaquent pas là où ils vendent), pas de garde.
- Réponses de l'utilisateur sur B4 : marchand omniscient sur les prix ; un gros sac (plus que les paysans), paliers à voir ; l'or au coffre du village marchand en ferait la meilleure cible ; les bandits qui vendent au village marchand : « chaud » ; qui fait la loi au village ? ; marchands des royaumes et du carrefour pareils (seuls la maison et l'impôt changent) ; idée : **les marchands, une faction à part entière**, lourdement armée, peu nombreuse mais très puissante, presque impossible à attaquer, avec sa propre loi. Version 2 de Claude (`11`) : **la guilde des marchands**, le village marchand devient son **comptoir** ; leur puissance vient de leur richesse (le meilleur équipement), donc les bandes les laissent passer (règle H10) ; la loi de la guilde : mêmes trois crimes contre un marchand ou au comptoir, sus par des yeux, peine = **interdiction de commerce** (pour toujours pour un meurtre), **prix du sang** pour se racheter, marque de la guilde visible comme les étoiles ; les bandits n'attaquent jamais les marchands (ils leur vendent).
- Remarque de l'utilisateur sur la guilde : « bizarre : qui attaque les marchands maintenant ? » ; la sanction de la guilde lui plaît ; question : marchands d'État vs marchands libres ? Version 3 de Claude (`11` §7) : les marchands d'État (maison et impôt dans un royaume, loi du royaume, escortés par la garde, n'achètent qu'aux gens en règle) sont **la cible des bandits**, qui revendent le butin aux **marchands libres** du comptoir (impôt à la guilde, loi de la guilde, protégés par leur propre force, achètent à tout le monde) ; seuls ceux qui n'ont plus rien à perdre attaquent un marchand libre ; la guilde est une zone grise qui profite des bandits. Pour plus tard : un roi peut taxer ou interdire les marchands libres.
- Version 4 des marchands (remarque de l'utilisateur : tous les marchands doivent pouvoir être attaqués ; la guilde ne protège que dans le village ; sur la route, chacun pour soi ; la loi de la guilde, c'est quand on agresse un marchand au village ; l'argent n'a pas d'odeur) : même fonctionnement pour tous (maison et impôt diffèrent) ; ils commercent avec tout le monde ; sur la route, protégés par leur équipement et une escorte de l'ardoise s'ils le veulent ; la loi de la guilde (interdiction de commerce, prix du sang) seulement au comptoir ; une attaque sur la route relève de la loi d'un royaume (si vue et racontée à un garde). Le comptoir est la seule zone vraiment sûre.
- Idée de l'utilisateur : les marchands d'État essaient d'entrer dans la guilde en s'enrichissant, ceux de la guilde redescendent en s'appauvrissant ; une tension, liée aux bandits. Proposition de Claude (`11`) : une échelle journalier → marchand d'État (annonce, relève) → marchand de la guilde (droit d'entrée quand une maison du comptoir se libère ; exclu s'il ne paie plus la cotisation) ; seuil d'entrée plus haut que le seuil de sortie ; les royaumes perdent l'impôt de leurs marchands qui réussissent (un roi peut s'en fâcher) ; les embuscades font descendre les marchands ; un bandit riche peut acheter sa place dans la guilde (l'argent n'a pas d'odeur) ; un marchand ruiné peut finir bandit ; remplacement par la relève (État) ou par l'annonce du comptoir (guilde).
- Validé : l'échelle des marchands ; **le droit d'entrée de la guilde est cher, mais l'impôt est plus bas au comptoir** (la raison de devenir indépendant).
- L'utilisateur n'est pas fan de maître / apprenti ni de parent / enfant comme passage automatique ; être enfant de marchand doit aider, sans être automatique ; il propose **des traits**, comme des attributs, qui avantagent ou pénalisent selon les situations. Proposition de Claude (`refonte/12-traits.md`) : un trait = un mot qui change une règle déjà écrite (2 à 4 par personnage, visibles, qui changent au fil de la vie) ; origines : naissance (caractère au hasard, « élevé chez des [métier] »), pratique (« habile [métier] »), événements (« ruiné », « ancien bandit », « vieux ») ; une première liste courte ; la place libre va au meilleur candidat (trait du métier, puis relations) ; fin des grades maître / compagnon / apprenti (la garde et la noblesse gardent leurs rangs) ; les savoir-faire du joueur pourraient être des traits.
- **Correction de l'utilisateur** : l'« équipe » avec un patron pour les métiers était une invention de Claude, jamais validée (l'idée d'équipe venait des groupes d'amitié de la v0.2). Retirée de `04`, `05`, `12` et des données (`pnj.json` : plus d'équipe ni de grade pour les métiers). Les grades restent pour la garde, la noblesse, l'intendance et les bandes. Traits : plus de quatre possibles, visibles pour le joueur et pour les PNJ quand on leur parle, à gagner en jouant ou à apprendre ; un brainstorm dédié est à faire (B5).

## V1 — brainstorm B5 : les traits
- Demande de l'utilisateur : leur influence, comment le joueur et les PNJ les obtiennent, leur lien avec le graphe des relations (certains traits n'apprécient pas d'autres traits) ; le choix d'un candidat doit mélanger traits et appréciation (plus organique). Proposition de Claude (`refonte/12-traits.md`) : un trait = un mot qui change une règle existante (famille, effet, origine, affinités) ; une liste (habile [métier], élevé chez des…, bretteur ; caractère avec contraires ; corps ; histoire) ; une table de ce que chaque règle existante subit ; affinités : « ce qui se ressemble s'assemble, les contraires se repoussent » ; on gagne un trait par la naissance (hasard, souvent ceux d'un parent), la pratique, un maître (quelqu'un qui a le trait et accepte d'enseigner) ou un événement ; les choix pèsent traits + appréciation, avec un peu de hasard quand deux se valent, et la raison se voit.
- Traits : liste « globalement bien » (à regarder en détail plus tard) ; affinités « ce qui se ressemble s'assemble » validées (comme RimWorld) ; le maître = quelqu'un qui a le trait et accepte d'enseigner, validé ; traits du joueur au départ : plus tard ; **les traits ne se perdent pas**, ils viennent d'événements marquants (« a été ruiné », et ça change des interactions : il négocie mieux). On y reviendra en écrivant les équations.

## V1 — brainstorm B6 : le roi, la poule, les conflits
- Proposition de Claude (`refonte/13-roi-poule-conflits.md`) : la poule pond un œuf d'or chaque matin (le seul or qui entre), mange du blé, appartient à qui la tient (on peut la voler, la cacher, la vendre), tout le monde sait où elle est ; les règles du roi rassemblées (nommer, construire, pardonner, taxer la guilde, garder ou convoiter la poule : l'acheter, la faire voler, la guerre ; ses traits colorent tout) ; les conflits sans bataille simulée (les rois s'apprécient ou non ; guerre si détestation et garde plus nombreuse ; recherchés, commerce coupé, commandes de guerre, troupes vers le trésor ennemi ; paix quand la poule change de mains, un roi meurt ou un tribut est payé ; le trop riche voit les deux autres s'allier) ; piste pour devenir roi.
- Réponses de l'utilisateur sur B6 : l'argent du jeu est-il directement les œufs d'or (1 000 œufs = 1 000 jours de la poule) ? pas besoin de blé ; elle est à qui la tient ; « tout le monde sait où elle est » est trop fort, il faut un compromis ; il faut une raison de la déplacer (se recharger grâce à un autre élément, par exemple les clés des souverains) ; le roi a déjà assez de responsabilités ; la guerre est ultra importante, mais comment se passe l'affrontement ? (attaque désorganisée, habitants qui fuient, gardes qui se battent, vol et casse) ; deux royaumes doivent pouvoir s'allier ; pas de bataille simulée. Version 2 de Claude : la monnaie = l'œuf d'or ; on sait qui la tient, pas où, on l'entend caqueter de près ; trois nids (un par royaume) qui s'épuisent et se rechargent, en option fermés par la clé de chaque souverain : la poule doit circuler ; la voler, la faire pondre, la vendre (à un roi ou à la guilde), la cacher ; la guerre = le raid, joué par les règles de chacun (mission avec un but, gardes qui combattent, habitants qui fuient, assommés emmenés au cachot, rançon), seuls ajouts : l'état de guerre et le geste « casser » (un lieu perd un palier) ; alliances : deux rois qui détestent le même troisième.
- Réponses sur la poule v2 : monnaie = l'œuf d'or, validé ; on sait qui la tient si c'est un royaume, il faut chercher si ce sont des bandits, validé ; les trois nids : pas convaincu, à réfléchir (pistes de Claude : les nids, la convoitise, les fugues, une poule qui ne pond que bien traitée ; b + c suggérées) ; le raid : validé ; la guilde refuse toujours la poule (elle attire la convoitise).
- **La poule circule par la convoitise**, sans fugue (« pas fan ») et sans nids : **le roi a un compteur d'usure** et, au bout d'un moment, préfère vendre la poule. Forme proposée : l'usure monte avec le temps et les ennuis (vols tentés, raids, rois voisins fâchés), le seuil dépend des traits, il la vend au plus offrant parmi les rois (jamais à la guilde), ça se voit ; puis l'usure du nouveau roi commence.

## V1 — le joueur et l'information
- L'utilisateur : le joueur peut faire tout ce que font les rôles et acquérir tous les rôles ; action spéciale : plusieurs commandes à la taverne ; même avec une responsabilité, il fait un peu de tout (même roi, il se balade) ; **les rumeurs disparaissent** (« dire du mal de » : pas convaincu) ; **moins de place pour le joueur, ce n'est pas grave : le jeu est fait d'abord pour lui, pour concevoir les systèmes et voir le jeu tourner** (noté dans la vision) ; l'information hors du lore : HUD, dialogues, bulles entre PNJ, accès au graphe des relations (partout dans un carnet, ou seulement à certains endroits, par exemple les transactions au comptoir de la guilde).
- Proposition de Claude (`refonte/14-joueur-information.md`) : le joueur suit les règles des PNJ avec deux libertés (plusieurs commandes, pas de journée imposée) ; dans un rôle, ce qui se fait avec les mains demande sa présence, ce qui se décide se décide de partout, et ce qu'il ne fait pas, son rôle le fait par défaut ; retirer aussi « dire du mal » pour l'instant ; un **mode spectateur** (suivre un PNJ, voir ses raisons, accélérer, voir l'or) ; les canaux d'information ; le graphe dans des lieux de savoir (comptoir, intendance, caserne, taverne) pour le joueur, tout en clair dans le mode spectateur.
- Réponses : **le joueur fait lui-même ce que fait son rôle, rien ne le fait à sa place** (roi : s'il ne fait rien, le royaume se casse la figure ; les décisions se prennent dans le monde, en allant dire à quelqu'un « tu deviens capitaine » ; meunier : les PNJ viennent chez nous, on achète, on cuisine, on revend) ; « dire du mal de » retiré ; mode spectateur = un vrai mode triche ; lieux de savoir validés (comptoir, intendance, caserne, taverne).

## V1 — la synthèse (`refonte/systemes.md`)
- Demande de l'utilisateur : un plan d'attaque très complet pour faire des choix en construisant ; peser ce qui est décidé, vérifier que les systèmes fonctionnent ensemble. Claude a relu tous les fichiers et écrit `systemes.md` : le jeu en cinq lignes, le monde, 22 systèmes (règle, ce qu'on voit, liens), 7 boucles, la revue de cohérence (contradictions tranchées par la dernière décision ; 10 questions encore ouvertes ; risques d'équilibre, dont la population qui dépend du fer ; trous), une table d'interactions, le plan d'attaque (comment trancher quand la conception est muette, ordre de construction en 11 étapes, tableau de bord du mode triche) et une proposition d'écrémage V1. Les anciens fichiers portent une bannière : la synthèse fait foi.
- Réponses aux questions de la synthèse : quêtes écrites à la main abandonnées ; soirée type (corne magique) abandonnée ; « poule lâchée » retirée ; mort du joueur, âge, traits de départ : options laissées au joueur, à part, jamais centrales ; les couples ne vendent pas leur maison ; environ 500 œufs au départ, à régler en simulant ; semaine 5 jours, année 10 jours, à ajuster ; rangs sociaux : en faire des traits ? pas tranché (proposition : statut = places, grades, traits d'histoire) ; écrémage V1 : plus tard. `systemes.md` et `01-vision.md` mis à jour.
- Combat : comme le MVP, les armures réduisent les dégâts, des traits ajoutent des points de vie. Nuit : comme le MVP, moins de visibilité, on va dormir. **Nouvelle règle de la famille** : journalier = pas de maison = pas de conjoint ; stade 1 = couple ; stade 2 = un enfant ; stade 3 = plusieurs (« des doublés ») ; les durées se règlent en simulant. Le risque « la population dépend du fer » est en grande partie réglé.

## V1 — brainstorm B7 : les ambitions
- Proposition de Claude (`refonte/15-ambitions.md`) : une ambition n'est pas une quête mais une place en haut d'une échelle ; les échelles existent déjà (richesse, commerce, garde, intendance, noblesse, ombre) et le carnet les montre ; trois chemins vers le trône, tous dans la chaise musicale de la noblesse (le favori de la cour s'il n'y a ni héritier ni conjoint, le mariage, la force : tuer le roi ne fait pas roi, il faut être le suivant) ; le haut fait = une grande commande du roi réussie (traits « a accompli un haut fait », « a été adoubé ») ; les rangs sociaux disparaissent ; le chef de bande : chaise musicale ou défi (un combat) ; les ambitions des PNJ par le trait « ambitieux » ; des complots rares (ambitieux + sans scrupules + suivant dans la ligne + haine + pas de témoin).
- Ambitions validées : les trois chemins, plus **la capture** (un roi capturé pendant un raid perd sa couronne, qui passe au suivant ; les prisonniers restent au cachot un certain temps puis rentrent : une voie sans crime vers le trône) ; le haut fait (le roi anoblit) ; le défi du chef de bande ; **pas de complots** ; **les rangs sociaux disparaissent**. Synthèse mise à jour (S19b).

## V1 — les sous-cartes
- L'utilisateur laisse une grande liberté (« je te laisse générer, je ferai des commentaires »). Claude ajoute au script de la carte un mode sous-carte (un zoom de l'île dans les mêmes coordonnées, avec bâtiments, champs, places, murailles, chemins locaux, et un panneau « qui habite et travaille où » tiré de `pnj.json`, avec vérifications) et génère quatre sous-cartes : plaines, port, montagnes, comptoir (`refonte/cartes/*.json`, détail dans `cartes/ile.md`).

- Retours de l'utilisateur sur les sous-cartes n° 1 : plaines (bûcherons dans le bois des plaines, château et ville remontés vers le hameau, vraie presqu'île avec la caserne et une ou deux maisons dans la cour, taverne près du pont-levis, petit mur en amont ; le village manque d'identité visuelle) ; port (grand quai de bois au nord de la crique, chaque bateau à sa place, là où on les améliore ; le navire-trône devient un bâtiment flottant relié au port ; deux tours de guet ; le marécage = extraction médiévale de minerai à la pelle, pas une mine ni une zone commune ; la crique semblait bouchée) ; montagnes (peu de murailles, la roche fait le reste : devant la ville, de part et d'autre de la rivière et du village) ; comptoir (contre la rivière, muraille tout autour, la place du marché la plus accessible). « Sinon le reste me va. »
- Claude a refait les quatre sous-cartes (n° 2) et le script (quais, douves, fosses, tours, palais flottant, murailles ouvertes, toits par royaume) ; dans `pnj.json`, les mineurs travaillent chacun à leur fosse (fosse 1 à 4). Proposition pour l'identité : les toits à la couleur du royaume, les murs selon le stade.
- Retours sur les sous-cartes n° 2 : la tour de guet coupée de la ville (n° 12, au sud du chenal) : les PNJ ne peuvent pas y aller → **déplacée près du marais**, au bord du chemin. Le reste va. Les toits donnent l'identité, et **l'extérieur des maisons changera aussi selon le palier** (avec le graphisme).
- **Les camps de bandits** (demande) : montagnes = **des grottes** ; lac = **on dort sur les bateaux et sous des tentes, avec un petit port** ; forêt = **des tentes et des cabanes dans les arbres** ; préciser **la nature du chemin qui traverse les forêts**. Claude dessine trois sous-cartes (`camp-lac`, `camp-montagne`, `camp-foret`) : un feu, un couchage par bandit (le panneau dit qui dort où), le butin chez le chef, un poste de guet, deux lieux d'embuscade, un sentier ; les trois petits camps du lac n'en font plus qu'un, sur la rive nord. Proposition pour les chemins : dans la forêt noire, une piste étroite où l'on voit comme au crépuscule (la vue réduite de la nuit), coupée de deux clairières, et lente hors de la piste ; dans la forêt du nord, un chemin de collines (on voit loin sur les crêtes, mal dans les creux).

## V1 — l'interface
- Retours sur les camps : tout va ; **personne ne sait nager** ; **la nuit, les bateaux sont à quai** (textes des cartes du lac et du port corrigés, sans changer le dessin). **La vue réduite en forêt : validée.** Idée de l'utilisateur : **des points de vue** (tours de guet, certains points des murailles) **d'où l'on voit plus loin**, la caméra montrant plus, puisque tout est simulé en permanence.
- Demande : une proposition pour le carnet, l'ardoise et le HUD. Proposition de Claude (`refonte/16-interface.md`, maquette `refonte/maquettes/interface.png`) : cinq principes tirés du bilan v0.2 (le monde d'abord, des mots pas des chiffres, une raison en une phrase, le carnet mémoire et pas manuel, l'ardoise objet du monde) ; le HUD dans les coins sans mini-carte (heure et louée, bourse, faim, PV seulement blessé ; bandeau du royaume et étoiles ; commandes et flèche ; sac ; messages) ; les points de vue comme règle pour tous (trois portées de vue) ; l'ardoise en trois colonnes avec « il manque », lue toute la journée, prise à la louée, où le joueur peut écrire ; le carnet en six onglets, chaque information datée (où et quand on l'a apprise), les lieux de savoir la mettent à jour ; le dialogue (traits, avis, ce qui lui manque, actions grisées avec leur raison).
- Réponses sur l'interface : les cinq principes validés ; **pas de mini-carte, la carte du carnet se découvre en lisant les panneaux à l'entrée des villes**, et **un camp de bandits n'est sur aucun panneau** (on ne sait qu'il existe qu'en tombant dessus) ; **les points de vue pour tous** validés (« une super idée ») ; l'ardoise validée ; **le carnet daté** validé (un vrai intérêt à aller à la taverne) : **le graphe des relations y est, pas forcément à jour**, et il se remplit à la taverne, en voyant deux personnes interagir, et en discutant.

## V1 — les objets et l'inventaire
- L'utilisateur : **un inventaire à la Minecraft, avec des piles cohérentes** (5 bûches, 5 pierres, mais 20 blé), **tous les objets déjà évoqués**, et **le sac des marchands pour avoir plus de place** ; la poule au départ : pas d'idée ; **l'écrémage en dernier**.
- Proposition de Claude (`refonte/17-objets.md`, écran 5 de la maquette) : une case = un type, une pile selon l'encombrement, pas de poids ; la liste des objets et de leurs piles (matières, nourriture, outils, armes, armures, vêtements, sacs) ; les objets fabriqués ne s'empilent pas (palier + usure) ; les PNJ ont le même sac ; le mineur à la pelle ; les œufs dans la bourse (ou dans des cases, à choisir) ; la poule prend une case et caquette ; poches 6, besace 12, sac 18, sac de marchand 30 ; la ceinture, le vêtement et l'armure à part ; fabriquer par une liste ; le coffre de la maison selon le stade. Pour la poule au départ : **un prologue simulé** (elle commence chez le roi des montagnes, le monde tourne une à deux années sans le joueur) ; autres idées : chez les bandits du lac, chez le roi des montagnes.
- Réponses sur les objets : piles et sacs validés ; **les œufs d'or ne sont pas des objets classiques** (autant qu'on veut dans sa bourse, une case spéciale sans limite dans les coffres) ; fabrication par une liste validée ; **le mineur à la pelle** validé. **Prologue simulé validé, après avoir réparti nous-mêmes les 500 œufs de manière cohérente** : fait dans `pnj.json` (bourses selon la richesse, trésors, guilde, butins).
- **La poule** : la guilde refuse de l'acheter ; **qui l'obtient la possède, et le roi du royaume essaie de la racheter, jusqu'à négocier lui-même** ; **l'usure touche tout le monde, bien plus vite selon qui l'on est (les rois la gardent le plus longtemps)** ; **le chef de bande prend directement la poule des siens** ; **les bandits ne la perdent que par un raid** (un royaume peut raider un camp).
- **La guerre** : **qui tombe est assommé neuf fois sur dix et meurt une fois sur dix** (pour que la guerre coûte vraiment) ; Claude note que c'est la seule exception à « pas de hasard sur les conséquences ».

## V1 — la relecture 2 de la synthèse
- L'utilisateur : la mort une fois sur dix vaut **tout le temps** (aussi quand un royaume raide un camp). **Les équations : inutile de les concevoir ensemble**, Claude les fixera et les testera ; **le but des séances est que Claude ait une idée claire de ce que veut l'utilisateur** pour ne pas se perdre en construisant ; **ne trancher que les gros éléments de gameplay**, ce qui se change facilement plus tard peut rester imparfait.
- Relecture de `systemes.md` (§5.5) : corrigé sans question (les herbes aussi chez les bandits de la forêt, l'ardoise lue toute la journée et où le joueur écrit, le graphe dans le carnet, la mort dans tous les raids, les sacs, les trous à jour) ; un risque noté pour l'écrémage (sans raids, les bandits ne doivent pas pouvoir garder la poule) ; trois questions : les outils à la personne plutôt qu'au rôle ; comment un roi apprend où est la poule (par les yeux, les témoins, l'ardoise, puis rachat ou raid) ; la mort une fois sur dix seulement dans les raids, pas dans les combats ordinaires.
- Réponses : **les outils sont à la personne** (sans outil, on a ses mains) ; **pas de caquètement** : le chef de bande se promène avec la poule quand il va commercer, donc ça finit par se savoir, **et il peut la vendre à un marchand par usure** ; **la mort une fois sur dix seulement dans les raids** ; **dormir soigne**, **l'herboriste vend des potions de soin**.
- **Pas d'écrémage : une feuille de route vers la V1, puis la V2** (au lieu de la v10) ; l'utilisateur pense que ce n'est pas impossible. Proposition de Claude (`refonte/feuille-de-route.md`) : faisable sans rien jeter (le MVP fait ~9 000 lignes, la V2 3 à 5 fois plus, par étapes de la taille du MVP) ; le difficile est l'équilibre, la lisibilité, les graphismes et la guerre ; V1 = le jeu complet sans la guerre ni la guilde, en sept étapes (v0.3 l'île, v0.4 les habitants, v0.5 l'économie, v0.6 les familles et les places, v0.7 les gens, v0.8 le pouvoir et le commerce, v0.9 la loi et l'ombre, V1 la poule et le prologue) ; V2 = la guerre, la guilde, les ambitions complètes, les paliers partout, les traits complets, les options du joueur, les graphismes ; un code neuf sur une branche `v0.3`.
- **Feuille de route validée** (oui aux trois : V1 sans la guerre ni la guilde, code neuf sur une branche `v0.3`, l'ordre des étapes). Demande : un dernier point sur ce où Claude aura besoin de l'utilisateur. Claude (`feuille-de-route.md` §6) : des choix par défaut (un monde d'un seul tenant, les bâtiments vus de dessus comme le MVP, les touches du MVP, la sauvegarde à l'aube, pas de son en V1, des formes simples jusqu'en V2) ; ce que Claude ne peut pas juger (le rythme, la lisibilité, l'air vrai du monde, le ton, la difficulté, le dessin) ; deux questions de rythme (le temps pour avoir sa maison, une place, devenir chevalier, roi ; la durée des trajets).
- **Le rythme** : sa maison en 2 h, chevalier en 6 h, roi en 10 h (en découvrant tout) ; **les trajets** (une demi-journée d'un royaume à l'autre, un aller-retour par jour) : validés.

## V1 — v0.3, l'île : premier essai
- L'utilisateur : **la marche doit aller au moins 4 fois plus vite** (les PNJ 3,5 fois) ; le reste va ; **on voit un peu trop loin depuis la tour de guet (un quart de moins)** ; **la lisibilité est moins bonne que dans le MVP**, mais ça peut attendre. Appliqué : `reglages.ts` (vitesse du joueur, vitesse des PNJ, portée et zoom des points de vue) ; synthèse et feuille de route à jour.
- Retour de l'utilisateur : des choses « bizarres » (la douve de la presqu'île ne rejoint pas la mer ; la muraille s'arrête ; la salle du trône ne s'atteint que par derrière). Causes et corrections : **la douve** s'arrêtait au bout de son dessin → elle est prolongée d'une mer à l'autre ; **le petit mur des plaines** s'arrêtait dans l'herbe → il ferme la ville jusqu'à la douve (une seule porte, à l'ouest) ; **les montagnes** : sur les cartes « la roche fait le reste », mais dans le jeu on passait entre les sommets → **la montagne est infranchissable hors des chemins, des villes et des vallées** ; **la salle du trône** était entre les deux bras de la rivière, sans pont → **deux petits ponts** (un sur chaque bras) depuis la ville. Plus : les chemins des hameaux et du sud passent par les portes de la ville des montagnes ; un chemin mène au faubourg (porte sud-est).

## V1 — v0.4, les habitants
- « Go continue » : la v0.4 est construite. Les 153 PNJ vivent leur journée (le lit, le travail selon sa façon, midi, le soir, la nuit), trouvent leur chemin sur toute l'île, et chaque décision garde sa raison (« Quand · Si · Alors »), lisible dans le mode triche en suivant quelqu'un. Choix provisoires notés dans la feuille de route (§8).

## V1 — v0.5, l'économie
- « On continue, je ferai plein de retours plus tard. » La v0.5 est construite : objets et sac à la Minecraft, récolte, boutiques et recettes, prix du jour par royaume, faim, paie, impôt, poule, marchands itinérants, et le joueur (récolter à la main, acheter, vendre, manger). Réglée en simulant : de nombreuses morts de faim au début (meuniers partis acheter à l'autre bout de l'île, blé bradé au marché, sacs pleins, marchands à perte, outils trop durables ou pas assez…), corrigées une par une ; **300 jours sans un mort de faim**. Les choix provisoires et ce que montre le diagnostic de l'or sont dans la feuille de route (§8). Question ouverte : une petite unité pour les prix (un pain ≈ un centième d'œuf).
- L'utilisateur : **les œufs d'or sont une unité qui ne se coupe pas** ; pour équilibrer, on joue sur **le nombre total d'œufs** et **la ponte quotidienne de la poule** ; **les prix doivent être entiers**. Fait : **500 000 œufs au départ** (la même répartition qu'avant, ×1000), **la poule pond 1 000 œufs par jour**, tous les prix et tous les échanges (paie, impôt, parts) en œufs entiers ; un pain ≈ 25 œufs. Claude avait d'abord essayé ×500, mais le blé (1 œuf) ne pouvait plus baisser et les moulins faisaient faillite : ×1000 est le minimum. Au passage : un cuisinier dont la boutique est vide va acheter à manger comme tout le monde. 300 jours sans mort de faim.
- Questions de l'utilisateur : combien d'œufs à la minute réelle ? (une journée = 10 min : la poule 100/min, une paie 12/min, le naufragé à la main 25 à 35/min, manger ≈ 6/min) ; le blé à 1 œuf ? (oui quand il y en a trop : 1 à l'achat, 2 à la vente ; 2/3 normalement ; 4/6 en manque). L'utilisateur : **une poule qui pond 100 fois à la minute, c'est un peu trop**, mais c'est pour plus tard ; on continue.

## V1 — v0.6, les familles et les places
- « Je te laisse continuer » : la v0.6 est construite (l'âge, la mort et l'héritage, les places et la chaise musicale, la louée et l'ardoise, les couples et les naissances, le lit de la taverne, les migrations, les naufragés ; le joueur prend une commande, une place de récoltant, achète une maison et y dort). Le test « plusieurs vies » a d'abord montré des effondrements (famines en chaîne) : naufragés sans le sou face à des places trop chères, outils qui s'usaient sans être remplacés, journaliers qui allaient à la louée chez eux, poule perdue chez une morte. Corrigé ; les choix provisoires sont listés dans la feuille de route (§8, v0.6). Deux interprétations à signaler à l'utilisateur : « un enfant / plusieurs » compte les enfants de moins de 20 ans à la maison ; en attendant les hauts faits, un enfant de noble reprend une place de chevalier vacante.
- L'utilisateur : les choix de la v0.6 lui vont dans l'ensemble ; **on va au bout jusqu'à la V1** ; une fois tout implémenté, il fera **une batterie de tests personnels** et demandera **une relecture de presque tout** (un gros chantier) ; **en attendant, Claude implémente la suite** sans attendre de retours.

## V1 — v0.7, les gens
- La v0.7 est construite (les traits, le graphe des relations, les choix qui mélangent les deux, le dialogue, les bulles entre PNJ, la taverne lieu de savoir, les panneaux, le carnet daté avec sa carte qui se découvre). Choix provisoires dans la feuille de route (§8, v0.7) ; notamment : le joueur commence sans trait ; c'est le tavernier qui choisit pour les places de métier ; les panneaux sont calculés là où les chemins entrent dans les villes et les forêts.

## V1 — v0.8, le pouvoir et le commerce
- La v0.8 est construite (outils à paliers et épées, chantiers et constructeur, le roi qui construit, la tournée de l'impôt, la réserve de la garde, les marchands et l'ardoise, les lieux de savoir, les échelles, fabriquer, le joueur artisan et garde). La mise au point a demandé beaucoup de simulations (l'île s'effondrait de plusieurs façons) ; ce qu'elle a appris et les choix provisoires sont dans la feuille de route (§8, v0.8). Pour chercher ce qui déstabilise, les nouveautés se coupent une à une dans les tests (`SANS=chantiers,outils… npx vitest run tests/vies.test.ts`).
- L'utilisateur : « je te laisse avancer jusqu'à la V1, et après je ferai des tests approfondis ».

## V1 — v0.9, la loi et l'ombre
- La v0.9 est construite (le combat, les crimes vus, les témoins, les étoiles, la sommation, le cachot, le bannissement, le pardon ; la misère qui mène aux bandes, le retour, les embuscades, les arrestations). Mise au point et choix provisoires : feuille de route (§8, v0.9).

## V1 — la poule et le prologue
- La V1 est construite (la poule objet, l'usure, la convoitise, le rachat par le roi, le chef de bande, la poule qu'on voit ; le joueur la vole, la vend, la rend ; le prologue ; les hauts faits, l'adoubement, le mariage, la succession : de naufragé à roi). Choix provisoires : feuille de route (§8, V1). À l'utilisateur maintenant : sa batterie de tests et la grande relecture.


## Après les tests de la V1 — lot 1
- **Q (Claude)** : la vue (le cercle de la v0.3 contre le rectangle du MVP), l'œil, le cercle jaune, voler de dos, et le reste de l'inventaire du MVP. **R (utilisateur)** : la vue est **un cercle dont le personnage est le bord**, de diamètre **la moitié de la vue du joueur**, qu'on **agrandit un peu** ; oui à l'œil, au cercle jaune, au vol de dos, à **la flèche au sol** (comme le MVP), aux cœurs, aux textes qui montent, à attendre, à la vue des PNJ dans le F2 ; non à la bière et au pain ; les coffres plus tard.
- **Q (Claude)** : l'économie (`refonte/seance-economie.md`). **R** : les valeurs se fixent **par le raisonnement sur les besoins** (« x habitants, x nourriture, x fermiers : ils produisent de quoi être tranquilles ») ; **les œufs d'or : de petits œufs qu'on porte sur soi** (200 sur un riche, une dizaine sur un pauvre), et l'on dit **« œufs d'or »** ; pas de feu de bois ; **retirer les béquilles** ; le comptoir et l'établi **avec un système réutilisable** ; une maison en ~12 jours : oui. **La poule pendant le prologue** : « tant pis, on laisse comme ça, juste la faire apparaître sur la carte ».
- **Ce que Claude a choisi en le faisant** (à valider en jouant) : `seance-economie.md` §6 (l'épée qui s'use, l'impôt au-delà de 30 œufs d'or, pas d'impôt quand le trésor déborde, le marché du royaume avancé par le trésor, le garde impayé qui part, l'artisan que sa place ne nourrit plus qui la quitte).
- **Demande de l'utilisateur (pendant le lot 1)** : « si les familles posent problème, une maison en bois = un enfant, pierre = deux, fer = trois, et revoir l'héritage ». **Fait** (`seance-economie.md` §7), avec une condition de Claude : un enfant de plus seulement si le couple peut le nourrir.
- **Lot 1 bis — l'économie, « pas de règle triche »** : l'utilisateur refuse *le récoltant qui s'arrête quand ça ne se vend pas* et *la nature qui repousse de ce que l'île consomme* (« pas organique », « pas de lien réaliste »). **Décidé** : un rendement par métier écrit à la main (calcul en commentaire), en jeu rendement × outil × forme ; trop d'une chose en simulation → on baisse son rendement ; ce qui ne se vend pas : vendre ailleurs, garder ou brader, et plus tard changer de métier (S9, « plus tard ») ; une marge de ~30 % sur la nourriture ; pas de cueillette pour l'affamé ; Q5 : récolter partout, à la main, lentement. Et : **si Claude ne comprend pas, ou bute sur un choix de design, il s'arrête et demande.**
- **Lot 2 — plus rien à distance.** **Q (utilisateur)** : reste-t-il des triches (l'intendant passe-t-il chez tout le monde ? le capitaine paie-t-il sans bouger ?) ; « j'ai vendu un poisson au marchand, il ne l'a pas dans son inventaire ». **R (utilisateur, après la liste de Claude)** : la boutique **n'a pas de patron**, elle est à tous ceux qui y travaillent (un inventaire, de l'or et des objets ; chacun se paie le soir selon son travail ; on achète avec l'argent de la boutique) ; **chaque marchand a son étal** (sa bourse, ce qu'il a acheté ; sur la place pour l'instant) ; **le cadeau de naissance** (les parents donnent à l'enfant le surplus qu'il fallait pour le vouloir) ; **demander à manger** à quelqu'un qui vous apprécie, au lieu de la règle « l'enfant mange chez ses parents » (et veiller plus tard à ce que tout le royaume ne devienne pas ami : une séance sur les relations) ; **le capitaine porte la paie**, c'est son travail ; les constructeurs, « compliqué, plus tard » : le roi les paie comme des gardes ; l'ordre proposé par Claude lui va. Fait : `refonte/seance-economie.md` §9.
- **Les gardes partaient faute de paie.** Claude s'était trompé (« aucun garde impayé ») ; ~70 départs en 200 jours, le trésor se vidant chaque semaine. **Q (Claude)** : appliquer vraiment « le roi garde de quoi payer sa garde » ? **R** : « oui, fais-le » ; « on peut régler beaucoup de choses ; pose une question si quelque chose semble impossible ». Fait : le roi garde la paie jusqu'à l'impôt suivant avant de bâtir. Essayé puis retiré : l'impôt selon les besoins (jusqu'à 50 %), qui fait s'effondrer l'île en 400 jours (misère, bandes). **Questions posées** : quel levier pour la paie du roi (payer moins, moins de monde, les constructeurs payés par le chantier, ou laisser la garde fondre) ; la glissade vers les plaines (`refonte/seance-economie.md` §10).

## V2 — on passe aux nouveautés
- **R (utilisateur)** : « on perd trop de tokens à équilibrer alors que plein de choses vont changer : on développe les nouveautés (les guerres, etc.), l'économie et les équations plus tard ». Claude liste ce qui reste (les trous de la V1 et la V2) et ses doutes ; **R** : « tout me va » ; **le combat : le système simple du MVP** (« tu approches de quelqu'un, tu tapes, il perd des points de vie, et les gardes se jettent sur leurs adversaires ») ; **focus sur les fonctionnalités, qu'elles soient organiques et marchent bien**, moins sur l'équilibrage.
- **Décidé (proposé par Claude, validé)** : le joueur roi décide en allant voir son capitaine (la guerre, la paix, les raids), son intendant (l'impôt, bâtir), un banni (le pardon) ; le joueur est du royaume de sa place, sinon de sa maison (le naufragé n'est de nulle part) ; sa mort dans un raid arrête la partie (« recommencer la journée ») ; **une guerre tous les 20 à 30 jours** visée ; le palier d'un lieu règle sa vitesse de fabrication (« casser » en retire un, le roi répare) ; les prisonniers restent au cachot jusqu'à la paix (au plus 3 jours) ; la guilde aura pour maître Ysengrin Bonmarché ; le bateau du pêcheur est son outil ; les vêtements et armures retirent des dégâts ; la sauvegarde : une seule, à l'aube.
- **Fait** : la sauvegarde ; le combat entre PNJ ; la guerre (S19 : C1 à C5, le raid, les alliances) ; le joueur roi ou capitaine. **Pas encore** : les commandes de guerre sur l'ardoise (« rapporter la poule », « piller le moulin ennemi ») ; la troupe ne compte que des gardes (pas les chevaliers ni les journaliers payés).
- **Retour (utilisateur)** : la défense ne marche pas bien : « les unités doivent attaquer à vue, même avec un objectif, quelque chose d'organique » ; vérifier les liens entre les mécaniques (« si le joueur roi se fait capturer, il ne perd pas sa couronne ») ; « les hitbox (la distance à laquelle on se frappe) n'ont pas de sens » ; tout vérifier, demander pour les choix profonds. **Fait** : l'allonge au contact ; l'attaque à vue (voir, sentir tout près, entendre un des siens se battre) ; le joueur pris par l'ennemi (prisonnier, couronne perdue, poule prise) ; frapper un ennemi en guerre n'est pas un crime ; sauf-conduit des prisonniers relâchés ; la poule d'un pillard capturé ; la paie qui ne cherche plus les absents ; un test d'audit (`tests/audit.test.ts`).
- **R (utilisateur)** : « pas de rançon ni de tribut pour l'instant ; la paix, c'est quand le roi le veut : une usure de guerre (comme l'usure de la poule), ou liée à la poule, mais pas forcément quand le roi tombe ». Et : « traque ce genre de bug [le capitaine qui courait après les absents], probablement nombreux ; privilégie des règles logiques plutôt que plein de petites règles spéciales ; garde la codebase logique ». **Fait** : l'usure de guerre (les jours, les pertes, les pillages, les lieux cassés, le roi pris ; l'endurance du roi selon ses traits ; la poule satisfait celui qui la tient) ; la paix quand les deux rois la veulent ; le tribut retiré ; **une règle de présence** (`presence.ts` : peut agir, est là, libre pour une mission) utilisée par la paie, l'impôt, l'escorte, les chantiers, les raids, les embuscades, les témoins, la faim ; **une mission à la fois** ; un mort ne tient plus de boutique (ses heures faussaient le partage du soir) ; le lit de la taverne payé en y arrivant. L'audit (`tests/audit.test.ts`, `AUDIT_JOURS=150`) vérifie les places, les boutiques, les maisons, les couples, l'or, les prisonniers, la poule, les trônes, les heures des boutiques.
- **R (utilisateur)** : l'impôt : **(a)**, la tournée le soir ; « ne fais pas que de la simulation : relis le code et anticipe les bugs ; la plupart viendront des interactions entre les systèmes ». **Fait** : l'intendant passe le soir (19 h à minuit) par les maisons, les boutiques et la taverne, et fait payer **ceux qu'il trouve là** (une fois par semaine chacun ; le joueur aussi s'il est là). En relisant : `donnerPlaceAuJoueur` (le joueur ne garde plus son ancienne place quand il en prend une ; une seule façon de lui donner une place) ; **le joueur monte en grade** par la chaise musicale ; `quitterSaPlace` (une seule façon de quitter une place : le logement de fonction n'était pas rendu quand le trésor ne payait plus) ; **un candidat doit pouvoir agir** (un roi capturé pouvait être recouronné dans son cachot ; un héritier prisonnier bloquait le trône) ; `quiPeuventAgir` pour les décisions de vie (couples, déménager, migrer, rejoindre une bande, revenir ; les gardes n'arrêtent plus un bandit déjà au cachot) ; **le devoir passe avant ses courses** (sauf la faim) ; `joueurPeutAgir` (mort, endormi, au cachot : il ne frappe ni ne vole) ; les gardes ennemis et les bandits ignorent le joueur mort ou prisonnier.
- **R (utilisateur, les points de friction)** : 1. **une armurerie** : le capitaine stocke les épées et les donne quand elles cassent ; les épées ne cassent pas toutes seules (plus tard : des bêtes en forêt, que les gardes repoussent). 2. **Les constructeurs** : « je n'arrive pas à les faire marcher dans ma tête » : Claude propose des solutions (en attente). 3. **L'héritage** : les objets passent à l'héritier, mais comme **une tombe** où il vient les chercher ; « quelqu'un possède des objets et les organise lui-même, il les met dans le coffre de sa maison quand il a le temps ». 4. **L'usure** est un concept de jeu (une stat qui monte tant que ça dure) : usure de guerre, usure de la poule (du détenteur) ; elle mène à la paix, à vendre la poule, ou à l'abandonner. 5. **La poule pond au roi s'il la tient ; il la met au trésor dès qu'il peut.** 6. **Le joueur qui a un rôle va lui-même chercher les gens** (plus tard : des indications sur la carte selon le rôle, comme des quêtes). 7. Oui à l'étal du joueur marchand. 8. **La noblesse s'occupe aussi de la guerre** (les chevaliers ont la défense du royaume pour charge ; ils ne sont pas intouchables). L'économie : plus tard ; « tant que ça tient quelques jours pour tester les mécanismes ». **Fait** : tout (sauf 2).
- **Les constructeurs (2)** : Claude propose trois solutions (1 : plus de constructeur, des journaliers payés par le chantier ; 2 : le constructeur artisan qu'on paie au chantier ; 3 : le propriétaire bâtit lui-même). **R (utilisateur)** : « on fait 1 : plus de constructeur (remplacé par les journaliers), mais on peut aller plus ou moins vite avec l'outil adapté, à terme ». **Q** : les spécificités des royaumes ? (le bâtisseur n'était qu'aux montagnes) ; **R (Claude)** : plaines = le grain et les outils (seuls outilleurs) ; port = le poisson, le minerai, la forge (seuls armuriers), les herbes ; montagnes = l'armée, la pierre, la laine ; oui, les 5 constructeurs étaient aux montagnes. **Fait** : ils deviennent journaliers (la cour des constructeurs est retirée de la carte) ; **le chantier embauche à la louée** (au plus 3 ouvriers quand les matières sont là, un seul pour aller les chercher), **paie l'heure sur place** (2 œufs d'or), **la vitesse dépend de l'outil** (comme récolter : à la main ×0,5 … fer ×2 ; l'outil s'use) ; **les matières ne se téléportent plus** : l'ouvrier prend l'argent dans la caisse, va acheter, rapporte ; sinon l'ardoise ; **le joueur peut y travailler** (tenir E) ; le reste d'une maison agrandie va dans son coffre. **Règle générale ajoutée** : *on ne vend ni ne range ce qu'on porte pour un autre* (une commande, les matières d'un chantier : un journalier vendait le soir les bûches de sa commande). **Bug trouvé** : une course lancée hors de l'économie était abandonnée au pas suivant (son heure de départ n'était pas posée). Et (ancien, révélé par l'or que le chantier laisse dans le coffre) : à court d'argent, on reprenait son coffre dans une bourse jetable : l'or du coffre disparaissait ; on le reprend maintenant dans sa bourse. *Provisoire* : le reste d'un chantier du roi retourne au trésor à distance ; un chantier dont la caisse ne suffit plus s'arrête (pas encore de règle) ; le joueur ne peut pas encore ouvrir un chantier sur sa maison.

