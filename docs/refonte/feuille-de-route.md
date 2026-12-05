# La feuille de route : du MVP à la V1, puis à la V2

> Demande de l'utilisateur : **au lieu d'écrémer**, une **feuille de route vers la V1, puis vers la V2** (la V2 remplace la « v10 » : tout ce qui est décidé).
> Elle s'appuie sur la synthèse `systemes.md` (qui fait foi) et reprend l'ordre de construction (§7.2). **Validée par l'utilisateur** (§5).

## 0. Est-ce faisable, ou faut-il beaucoup écrémer ?
***Faisable, sans rien jeter*** *: la conception est grosse, mais **elle est faite de règles simples qui se réutilisent** (Quand · Si · Alors · Sinon, les paliers, l'ardoise, la chaise musicale, la vue des témoins). Ce n'est pas une montagne de cas particuliers.*

*Pour situer : le MVP fait environ **9 000 lignes de code**. La V2 complète en fera sans doute **3 à 5 fois plus**. C'est beaucoup, mais **par étapes de la taille du MVP**, chacune jouable.*

***Ce qui est vraiment difficile*** *n'est pas la quantité de règles, c'est :*
1. ***l'équilibre*** *: 150 PNJ, une économie, des familles. Il faudra beaucoup de simulations sans joueur (des centaines de jours en accéléré) pour que rien ne s'écroule ni ne s'emballe. **C'est pour ça que le mode triche arrive dès la première étape** ;*
2. ***la lisibilité*** *: que tu comprennes ce qui se passe en regardant (les bulles, le carnet, le mode triche) ;*
3. ***les graphismes*** *: beaucoup de bâtiments, de métiers, d'objets. On commence avec des formes simples (comme les cartes), qu'on remplace ensuite ;*
4. ***la guerre*** *(les raids, les alliances) : le système le plus imprévisible. **C'est pour ça qu'il est en V2.***

***Donc : on n'écrème pas, on range.*** *La V1 est **le jeu complet sans la guerre ni la guilde**, et tout ce qui est en V2 s'ajoute sans rien casser.*

## 1. Comment on travaille
- ***Un code neuf***, *dans le même dépôt, avec les mêmes outils (TypeScript, Phaser, Vite, Vitest) ; on reprend du MVP ce qui marche (le moteur d'affichage, le combat, la vue des témoins, les bulles), mais **la simulation repart de zéro** (les règles ont trop changé).*
- ***Une branche `v0.3`***, *en ligne à `…/GrandTheftPoule/v0.3/` (la `v0.2` reste figée, comme le MVP) ; on ajoute une adresse par version.*
- ***Chaque étape*** *: ce que tu peux tester (avec des scénarios précis, comme avant), et **un test de simulation sans joueur** qui doit passer.*
- ***Les chiffres*** *: Claude les fixe et les règle en simulant, dans un seul fichier de réglages (décidé).*

## 2. Vers la V1 : le monde, l'économie, les gens, le pouvoir, la loi, la poule
| Étape | Nom | Ce qu'on construit | Ce que tu pourras faire / voir | Le test sans joueur |
|---|---|---|---|---|
| **v0.3** | **L'île** | la carte de l'île et des villes (depuis `ile.json` et les sous-cartes), le jour et la nuit, les déplacements, la caméra, **les points de vue** ; **le mode triche** (accélérer, suivre, voir) | marcher partout sur l'île, de la plage au palais flottant ; monter sur une tour | on va de n'importe où à n'importe où |
| **v0.4** | **L'île habitée** | les 153 PNJ de `pnj.json`, **leur journée** (dormir chez soi, aller travailler, manger, le soir), **le cerveau** (Quand · Si · Alors · Sinon, réactions > missions > journée) | regarder un village vivre ; suivre quelqu'un dans le mode triche | 10 jours : chacun suit sa journée |
| **v0.5** | **L'économie** | récolter (à la main, puis outils : palier, usure), **l'inventaire à la Minecraft et les sacs**, cuisiner (les recettes), la faim et la forme, **le soin** (dormir, les potions), les prix par royaume, les œufs, acheter et vendre, les coffres | vivre comme un journalier : récolter, vendre, manger, s'acheter une besace | **des centaines de jours** : personne ne meurt de faim sans raison ; on voit où va l'or |
| **v0.6** | **Les familles et les places** | les maisons et leurs stades, les couples, les naissances, la mort, l'héritage ; **le journalier**, la taverne et ses lits ; **l'ardoise** (commandes simples, annonces de places), les migrations, les naufragés | prendre une commande à la louée ; obtenir un champ ; acheter une maison | **plusieurs vies de PNJ** : la population tient |
| **v0.7** | **Les gens** | **les traits**, **les relations** (le graphe), les choix qui mélangent les deux ; **le carnet** (moi, les gens, commandes, la carte, le journal), **les panneaux** et la carte qui se découvre, les dialogues, les bulles | parler à tout le monde, voir ce qu'on pense de toi ; découvrir l'île dans le carnet | les couples se forment, les places vont aux bons candidats |
| **v0.8** | **Le pouvoir et le commerce** | **les responsables** (l'intendant et l'impôt, la paie, le capitaine et ses gardes, le roi qui nomme et construit), **les artisans** (outilleur, armurier, constructeur et ses chantiers), **les marchands** entre royaumes, l'ardoise complète (chaînes, grandes commandes), **les lieux de savoir** et le carnet daté | devenir garde, artisan, marchand ; voir un chantier du roi | l'or ne s'entasse pas ; les trésors vivent |
| **v0.9** | **La loi et l'ombre** | les crimes, **les témoins et les trois portées de vue**, les étoiles, le cachot, le bannissement, le pardon ; **les bandits** (camps, guetteurs, embuscades, péage), la misère qui mène aux bandes et le retour ; le combat | voler, se faire voir, être banni ; rejoindre une bande ; tomber dans une embuscade | la spirale de la misère reste bornée |
| **V1** | **La poule** | **la poule** (pond chaque matin, se porte, se voit, se vole, se vend), **l'usure selon le statut**, le rachat par le roi, la vente à un marchand, le chef de bande ; **le prologue simulé** ; **les hauts faits** (retrouver la poule) et **l'adoubement** ; **trois chemins vers le trône** (le favori, le mariage, la force) | **de naufragé à roi** | le prologue (1 à 2 ans) donne un monde vivant ; la poule change de mains |

***La V1, c'est donc*** *: toute l'île, tous les rôles, l'économie, les familles, les traits et les relations, le pouvoir, la loi, les bandits, la poule, le prologue, et trois chemins vers le trône. **Sans la guerre ni la guilde.***

*Les marchands de la V1 sont tous « d'État » (ils paient l'impôt de leur royaume) ; le comptoir existe comme un marché neutre au carrefour, avec son auberge.*

## 3. Vers la V2 : tout ce qui est décidé
| Bloc | Ce qu'il ajoute |
|---|---|
| **La guerre** | l'état de guerre, **les raids** (entre royaumes **et contre les camps**), **la mort une fois sur dix**, « casser » un lieu, les prisonniers au cachot, **la capture du roi** (le 4ᵉ chemin vers le trône), **les alliances**, le tribut, la paix |
| **La guilde** | l'échelle (droit d'entrée, cotisation, exclusion), sa loi au comptoir (l'interdiction de commerce, le prix du sang), le coffre de la guilde, le roi qui taxe ou interdit la guilde |
| **Les ambitions complètes** | **le défi du chef de bande**, les échelles dans le carnet, la ligne de succession visible à la cour |
| **Les paliers partout** | les vêtements et les armures rembourrées, **les bateaux à paliers**, les lieux de travail améliorés |
| **Les traits complets** | toute la liste, **les maîtres** qui enseignent, les traits d'histoire |
| **Les options du joueur** | sa mort, son âge, ses traits de départ |
| **Les graphismes** | les vrais dessins (les maisons qui changent selon le palier, les toits des royaumes, les métiers) |

## 4. Ce qu'on surveille à chaque étape (le tableau de bord du mode triche)
**Où est l'or** ; **la population** ; **la faim** ; **les prix** par royaume ; **les places libres** et les journaliers ; **les bandits** ; **qui tient la poule**, et depuis quand.

## 5. Questions pour l'utilisateur
1. *La V1 sans la guerre ni la guilde (elles sont en V2) : d'accord ?*
2. *Un code neuf (en reprenant ce qui marche du MVP), sur une branche `v0.3` en ligne à part : d'accord ?*
3. *Les étapes dans cet ordre (l'île, les habitants, l'économie, les familles, les gens, le pouvoir, la loi, la poule) : d'accord ?*

**Réponses de l'utilisateur** : **oui aux trois** (la V1 sans la guerre ni la guilde ; un code neuf sur une branche `v0.3` ; les étapes dans cet ordre).

## 6. Le dernier point : où Claude aura besoin de l'utilisateur
### 6.1 Ce que Claude choisira par défaut (à contester maintenant, sinon on le verra en jouant)
| Sujet | Choix par défaut | Pourquoi |
|---|---|---|
| **Le monde** | **d'un seul tenant** : on marche de la plage au palais flottant sans écran de chargement | les sous-cartes sont dans les mêmes coordonnées que l'île ; la simulation tourne partout en même temps |
| **Les bâtiments** | **vus de dessus comme dans le MVP** : des murs, des portes, l'intérieur visible ; pas de scène à part pour entrer | on voit les PNJ vivre dedans ; les murs coupent la vue des témoins (repris du MVP) |
| **Les touches** | comme le MVP : **ZQSD ou les flèches**, **E** agir, **F** parler, **Espace** frapper, **Tab** le carnet, **I** le sac, **1 à 6** la ceinture, **F2** le mode triche | l'habitude |
| **La sauvegarde** | **automatique à l'aube**, et « recommencer la journée » (repris du MVP) | simple, éprouvé |
| **Le son** | **aucun en V1** | à voir en V2 avec les graphismes |
| **Le dessin** | **des formes simples** (dans l'esprit des cartes) jusqu'à la V2 | le dessin ne doit pas ralentir les systèmes |
| **La langue** | français | |

### 6.2 Ce que Claude ne pourra pas juger seul (ton avis à chaque étape)
*Les tests sans joueur diront si **ça tient** (personne ne meurt de faim, l'or circule, la population reste stable). Ils ne diront pas si **c'est bien** :*
1. ***le rythme*** *: la vitesse de marche, la longueur d'une journée, des trajets, d'une vie ;*
2. ***la lisibilité*** *: est-ce que tu comprends ce qui se passe **sans explication** (le principe n° 1 de l'interface) ;*
3. ***« un monde qui a l'air vrai »*** *: est-ce que les PNJ ont l'air de vivre, ou de suivre un programme ;*
4. ***le ton*** *: l'humour des bulles et des dialogues (Claude les écrit, tu dis si ça sonne juste) ;*
5. ***la difficulté*** *: le combat, les embuscades, la faim, le prix des choses pour le joueur ;*
6. ***le dessin*** *: si on s'y retrouve à l'écran.*
*À chaque étape, Claude donnera des scénarios précis (comme avant) qui visent ces points.*

### 6.3 Deux questions de gameplay qui orientent les réglages
1. ***Le rythme de la partie*** *: en combien de temps de jeu le joueur devrait-il, en jouant bien, **avoir sa maison**, **une place** (garde, artisan), **devenir chevalier**, **devenir roi** ? Un ordre de grandeur suffit (« une heure », « une soirée », « plusieurs soirées »). C'est ce qui règle tous les prix et toutes les durées.*
2. ***Les trajets*** *: aujourd'hui, **une journée dure 10 minutes**, et **un royaume est à 5 ou 6 minutes du suivant : la moitié d'une journée de marche**. Un marchand fait donc un aller-retour par jour au plus. C'est le rythme voulu, ou l'île doit-elle se traverser plus vite ?*

**Réponses de l'utilisateur (décidé)** :
1. **Le rythme, pour un joueur qui découvre tout** : **sa maison en 2 heures**, **chevalier en 6 heures**, **roi en 10 heures**. *(Avec une journée de 10 minutes : la maison vers le 12ᵉ jour, chevalier vers le 36ᵉ, roi vers le 60ᵉ, soit environ 6 années de jeu ; une place de garde ou d'artisan se situe entre la maison et la chevalerie, à régler.)*
2. **Les trajets** : **une demi-journée d'un royaume à l'autre, un aller-retour par jour : validé.**

## 7. Après l'essai de la v0.3 (décidé)
- **La marche ×4** pour le joueur (« au moins ») et **×3,5 pour les PNJ** : 40 et 35 unités à la minute ; **un royaume est à environ 1 min 30 du suivant** (environ 3 heures de jeu, au lieu d'une demi-journée).
- **Les points de vue montrent un quart de moins** (la caméra recule moins ; la grande portée passe de 14 à 10,5 unités).
- **La lisibilité est moins bonne que dans le MVP** : à reprendre plus tard (« pas hyper important pour l'instant »).

## 8. Les étapes livrées
- **v0.3 — l'île** : livrée (le terrain depuis les cartes, la marche, le jour et la nuit, les points de vue, le mode triche ; corrections : la douve, les murailles, la roche des montagnes, les ponts de la salle du trône).
- **v0.4 — les habitants** : livrée. Les 153 PNJ, leur lit, leur travail (les quatre façons : à son lieu, tenir boutique, la tournée, siéger), la journée commune en règles « Quand · Si · Alors · Sinon » (la raison se lit dans le mode triche), la recherche de chemin sur toute l'île ; le test sans joueur : dix jours, chaque nuit tout le monde dort chez soi. *Choix provisoires* : la soirée à la taverne fixée pour chacun (en attendant les traits) ; pas encore de garde de nuit ; les journaliers attendent à la taverne (en attendant l'ardoise).
- **v0.5 — l'économie** : livrée. Les objets et le sac à la Minecraft (piles, poches 6, besace 12…), la récolte (selon le métier, l'outil et sa forme ; l'outil s'use, puis on travaille à la main), les boutiques (moulins, herboristerie, tissage, atelier de l'outilleur, tavernes) et leurs recettes (décidées), le marché de chaque royaume, les prix du jour par royaume (en trichant), la faim et la forme, la paie, l'impôt, la poule qui pond, les marchands itinérants (omniscients), le joueur (récolter à la main en tenant E, acheter et vendre, manger, s'acheter une besace). **Le test sans joueur : 300 jours, personne ne meurt de faim** (100 jours dans les tests de chaque push).
  - **Un œuf d'or ne se coupe pas, et tous les prix sont entiers** (décidé) : on équilibre en jouant sur **le nombre d'œufs du départ (500 000)** et **la ponte de la poule (1 000 par jour)**. Un pain vaut environ 25 œufs, un outil 120, une journée de travail en rapporte environ 120. *(L'échelle ×1000 est le minimum pour que les marchandises les moins chères, le blé et les herbes à 2 œufs, puissent encore baisser de prix : à ×500, le blé ne pouvait pas descendre sous 1 œuf et les moulins faisaient faillite.)* Le test de 300 jours vérifie aussi que toutes les bourses, caisses et trésors restent des nombres entiers.
  - **Le principe de réglage** : même à la main, un royaume produit de quoi se nourrir ; l'outil sert à s'enrichir.
  - **Choix provisoires** (en attendant leurs étapes) :
    - **le marché du royaume** (l'étal du marchand d'État) achète et vend de tout ; le trésor le renfloue chaque matin ;
    - **la paie du trésor** : la garde (décidé) et, en attendant leurs commandes, la cour, l'intendance, les constructeurs, les armuriers, les outilleurs, les taverniers (en attendant les chambres) et les journaliers (en attendant l'ardoise : « les chantiers du roi les emploient ») ; au comptoir, la guilde paie son aubergiste et touche une cotisation de ses marchands ;
    - **l'impôt** (décidé : il s'adapte à la richesse du peuple) est prélevé d'un coup en fin de semaine, en attendant la tournée de l'intendant (v0.8) ;
    - **les chantiers du roi** : chaque jour, le royaume emploie une part du bois, de la pierre et du fer de son marché ; le trésor qui déborde retourne au marché ;
    - le soir, on boit une bière à la taverne (avec les chambres, c'est ce qui la fait vivre) ;
    - **le cuisinier mange ce qu'il cuisine ; la famille partage** (un enfant mange ce qu'ont ses parents) ;
    - **les bandits mangent, mais leur faim ne descend jamais sous un plancher** (décidé : ils ne souffrent pas de la faim) ;
    - **on garde toujours une case libre dans son sac** (pour pouvoir acheter à manger) ;
    - **le marchand ruiné devient journalier** (décidé) et récolte à la main.
  - **Ce que dit le diagnostic de l'or** (le mode triche le montre) : le trésor des montagnes grossit (la poule : « le roi garde tout ») ; le port s'appauvrit lentement ; le coffre de la guilde se vide. À traiter avec les vrais chantiers, l'intendant et la poule (v0.8, V1).
