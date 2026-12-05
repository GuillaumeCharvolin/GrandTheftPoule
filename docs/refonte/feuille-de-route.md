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
  - **À reprendre plus tard** (l'utilisateur) : *une poule qui pond 100 œufs à la minute, « c'est un peu trop »* ; et les petites marchandises (le blé, les herbes à 2 œufs) ont des prix qui bougent par grosses marches (1, 2, 3…) : *piste : les vendre par gerbes ou bottes de 5, ou moins d'œufs en tout avec des marchandises plus chères*. Et les herbes à la main rapportent plus que le bois (≈ 35 contre 25 œufs à la minute).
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
- **v0.6 — les familles et les places** : livrée. On vieillit (une année = 10 jours ; on naît à 10 ans, on meurt de vieillesse à 50) ; **la mort et l'héritage** (les œufs, les affaires, l'outil, la maison et la poule vont au conjoint, sinon aux enfants, sinon au roi, qui revend la maison) ; **les places** (chacune a son rôle, son grade, son lieu de travail, son logement de fonction) et **la chaise musicale** (le lendemain à 6 h, le grade en dessous monte ; la place du bas s'annonce) ; **la louée** (7 h-8 h, à la taverne de son royaume) et **l'ardoise** (les commandes, les places, les maisons à vendre ; on la lit toute la journée, on prend à la louée) ; **les couples, les naissances, les enfants** (journaliers dès 10 ans, chez leurs parents ; la maison vide du couple revient à l'enfant devenu adulte) ; **le lit à la taverne** (15 œufs la nuit, sinon par terre) ; **les migrations** ; **les naufragés** ; le joueur : prendre une commande et la livrer, prendre une place de récoltant (un champ, une coupe, un bateau…), acheter une maison et y dormir jusqu'au matin. **Le test sans joueur : plusieurs vies de PNJ (1 000 jours, deux vies et demie), la population tient** (120 jours dans les tests de chaque push).
  - **Ce qu'il a fallu corriger en simulant** (la population s'effondrait) : les naufragés, arrivés sans un œuf, ne pouvaient pas payer une place et mouraient de faim (→ le prix d'une place que personne ne prend baisse) ; les outils s'usaient en dix jours et personne n'en vendait hors des plaines (→ ils durent quatre fois plus, on va en acheter ailleurs, et l'outil passe en héritage) ; un bug envoyait certains journaliers à la louée chez eux plutôt qu'à la taverne (les places de berger ne se reprenaient plus, les montagnes ont eu faim et sont venues vider les plaines) ; la poule restait chez une morte sans héritier.
  - **Choix provisoires** (en attendant leurs étapes) :
    - **les couples** : chaque soir, deux personnes seules (18 ans et plus, au plus 15 ans d'écart, pas frère et sœur) qui passent leurs soirées ou leurs journées au même endroit ont une chance de se mettre en couple (beaucoup moins si elles vivent seulement dans le même royaume), si l'une a une maison (décidé : la famille suit la maison) ; en attendant les relations (v0.7) ;
    - **les naissances** : chaque soir, une chance pour un couple dont la maison le permet, au moins 10 jours entre deux enfants ; « un enfant » (stade 2) ou « plusieurs » (stade 3) compte **les jeunes de moins de 20 ans à la maison** (un grand qui n'a pas encore de maison à lui n'empêche pas d'avoir un autre enfant) ;
    - **le choix entre candidats** à la louée : celui qui attend une place depuis le plus longtemps (les traits et l'appréciation arrivent en v0.7) ; à la chaise musicale, le plus ancien du grade en dessous ;
    - **le prix des places** : 600 œufs pour une place de métier (payés au trésor), divisé par deux tous les deux jours tant que personne ne la prend ; la garde et l'intendance gratuites ; **la garde à partir de 18 ans** (en attendant « avoir une arme », v0.8) ; **la noblesse demande un haut fait** (l'annonce reste affichée) et **en attendant les hauts faits (V1), l'enfant adulte d'un noble reprend une place de chevalier vacante** ; un camp de bandits n'est sur aucune ardoise (les bandes s'éteignent jusqu'à la v0.9, qui ramènera la misère et les recrues) ;
    - **les maisons à vendre** : 2 500, 5 000 ou 10 000 œufs selon le stade ; les PNJ (adultes sans maison à eux, avec de quoi payer et garder une réserve) achètent chaque matin à 9 h, le plus riche d'abord ; le joueur achète à la louée ;
    - **les commandes** : le « Sinon » du ravitaillement d'une boutique (personne ne vend ce qui lui manque dans le royaume) : au plus 20 objets, au prix du jour, deux jours pour livrer, échue elle revient 20 % mieux payée ; les journaliers prennent celles qu'ils savent remplir à la main (le bois, les herbes) ; le joueur, toutes ;
    - **les migrations** : un journalier logé à la taverne, sans place depuis 3 jours, part si son royaume n'annonce aucune place et qu'un autre en annonce ;
    - **les naufragés** : quand l'île a au moins 3 places libres de plus que de journaliers adultes, une barque (une ou deux personnes, sans rien) au plus tous les 5 jours, sur la plage d'arrivée ;
    - **la poule** passe à l'héritier ; sans héritier, au nouveau roi ; sans personne, elle reste au trésor du royaume (et y pond) ;
    - **la faim** : sans rien à manger dans son royaume, on va en acheter là où il y en a ;
    - **le joueur** ne prend que les places de récoltant (fermier, bûcheron, carrier, mineur, berger, pêcheur) ; il y travaille en tenant E (à la main, ou au rythme d'un ouvrier avec un outil dans le sac) ; il dort chez lui à partir de 19 h.
  - **Réglé en simulant** : les récoltes de nourriture un peu augmentées (le blé 14 par heure, le poisson 7, le mouton 11 : même à la main, un royaume doit se nourrir) ; un outil dure 400 heures de travail.
  - **À surveiller** : la population baisse d'abord (la génération du départ, très nombreuse entre 30 et 40 ans, meurt de vieillesse vers le jour 100-200) puis se stabilise ; beaucoup de journaliers dorment par terre (le lit à 15 œufs est cher pour un enfant sans place) ; les bandes s'éteignent (v0.9).
- **v0.7 — les gens** : livrée. **Les traits** (le métier : habile, élevé chez des… ; le caractère, en paires de contraires ; le corps ; l'histoire, au passé), tirés à la naissance (souvent ceux d'un parent), gagnés par la pratique (habile après 300 heures de travail, moins si l'on y a été élevé) et par les événements (a connu la faim, a été ruiné, a perdu son conjoint, vieux à 40 ans) ; ils pèsent sur ce qui existe déjà (la récolte et la cuisine, la faim, la bière du soir, l'achat d'une maison, les migrations, les couples). **Les relations** : un avis de chacun sur chacun, de départ selon les traits (ce qui se ressemble s'assemble) et la famille, qui bouge avec le temps passé ensemble (deux contraires finissent par s'éviter) et les actes, et que l'oubli ramène lentement ; six paliers en mots. **Les choix mélangent traits et appréciation** : les couples (deux personnes seules qui s'apprécient assez), les places à la louée (choisies par le tavernier, le capitaine, l'intendant, le roi ou le chef), la chaise musicale ; **la raison se dit** (« a eu un bateau : il est habile pêcheur et le tavernier l'apprécie »). Le soir, **deux amis trinquent, deux ennemis se disputent** (une bulle ; ce qu'on voit s'apprend). Pour le joueur : **parler** (E près de quelqu'un : son rôle, ses traits, ce qu'il pense de toi et pourquoi, ce qui lui manque, ses proches ; commercer, lire l'ardoise), **le tavernier** dit qui s'entend avec qui contre une bière (le lieu de savoir de la taverne), **les panneaux** à l'entrée des villes, du comptoir et des forêts, **le carnet** (Tab : moi, commandes, les gens, les royaumes, la carte qui se découvre, le journal ; tout est daté). Test : 60 jours, les couples se forment entre gens qui s'apprécient, les places vont aux bons candidats ; la population tient toujours sur 1 000 jours.
  - **Choix provisoires** : le joueur commence sans trait (décidé : « on verra plus tard ») et en gagne en jouant ; les effets des traits du combat, de la misère et du commerce (courageux, fort, honnête, a été ruiné…) sont écrits mais n'agissent qu'avec leurs étapes (v0.8, v0.9) ; le joueur prend une place à l'ardoise sans concourir (premier arrivé) ; un marchand itinérant doit avoir un capital (1 500 œufs) ; le tavernier choisit pour les places de métier (décidé : il les affiche) ; les panneaux sont placés là où un chemin entre dans une ville, un hameau, le comptoir ou une forêt (calculés depuis la carte) ; les onglets « Les royaumes » et « Moi » (les échelles) se rempliront avec les lieux de savoir (v0.8).
  - **Réglé en simulant** (les couples demandant désormais de s'apprécier, la population baissait sur 1 000 jours) : **une maison invendue voit son prix baisser de moitié tous les 10 jours** (jusqu'à 400 œufs) ; **les migrations** se font quand son royaume a plus de journaliers que de places libres et qu'un autre en manque (les grands enfants sans maison partent aussi) ; les chances de couple et de naissance relevées. Résultat : 121 habitants au jour 1 000 (au plus bas 106), 208 naissances, 168 naufragés. *La limite qui reste : une maison en bois ne permet pas d'enfant ; les maisons qu'on agrandit arrivent avec les constructeurs (v0.8).*
