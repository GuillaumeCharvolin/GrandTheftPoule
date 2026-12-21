# La feuille de route : ce qui reste, et les questions ouvertes

> **Le seul document « à faire »** (ménage du 15/12/2026 : il remplace la reprise, les audits, les retours de test et les feuilles de questions, tous traités ; ils restent dans l'historique git). Ce qui est fait se lit dans `docs/jeu/` ; pourquoi et quand, dans `docs/journal.md`. **Quand une chose est faite, l'enlever d'ici** (et l'écrire dans le journal et la fiche).

## Où on en est
- Branche **`v0.3`**, en ligne : https://guillaumecharvolin.github.io/GrandTheftPoule/v0.3/ (après un push : `gh workflow run pages.yml --repo GuillaumeCharvolin/GrandTheftPoule --ref v0.2`).
- Fait : la V1 entière, la V2 (sauvegarde, guerre, monstres, vue et lumière, carte qui se découvre, loi, temps du joueur…), **le tronc commun** (`docs/jeu/noyau.md` §1), le carnet refait, **les joueurs automatiques** (`docs/bots/`).
- **L'ordre décidé** (« go pour l'ordre », 15/12) : ① les petites corrections ✅ ; ② **racheter une place, l'avis du roi** ; ③ **devenir n'importe qui** ; ④ la marche et la carte, puis l'économie ; alors la **v1**.

## ② En cours : les relations (décidées), les temps qui filent (en attente)
- ✅ **Changer de métier pour mieux** (fait 21/12 ; les places : 144 pour 153 habitants, il ne s'en libérait presque pas de métier). **Conséquence connue, acceptée** (« l'économie plus tard ») : sur 120 jours, la population passe juste sous le seuil du test long (96 au lieu de 96,6).
- **Les relations, façon RimWorld** (décidé 21/12, pas encore codé ; le détail : `journal.md`). Le lot : (1) **l'avis = des souvenirs** (raison, valeur, durée, plafond par sorte) à la place de l'oubli de 3 % ; (2) **`aborder(de, sur, sorte)`**, le même pour tous : le tirage horaire « bavarder / se disputer » inclut le joueur (bulles 💬 💢), le panneau de dialogue passe par lui ; (3) **les actes laissent des souvenirs** (frapper, voler, tuer, sauver, servir) à la victime, aux témoins et à son **cercle** (famille et proches ≥ +55 : ses liens roses et vert foncé dans « Les gens ») ; (4) **la réaction « écouter »** : le PNJ s'arrête tant que le panneau est ouvert (refuse s'il a une heure à tenir, suit quelqu'un, t'en veut) ; (5) **acheter ce que quelqu'un porte sur lui** ; (6) **tout panneau se ferme quand on te frappe ou t'arrête** ; (7) le carnet : le détail entre toi et chacun, et « tes amis, tes ennemis ». Avec scénarios, l'île comparée sur quelques jours, les joueurs automatiques.
- **Les temps qui filent** (audit 21/12 : « rien ne va »). Sept façons de faire filer le temps, chacune à sa manière : dormir (lit, taverne, abri, par terre : jusqu'à être reposé, ou jusqu'à 6 h après 19 h), attendre (N : une heure, midi, 19 h, 7 h), travailler (E puis un choix : une heure, midi, le soir), fabriquer (une durée fixe), crocheter (20 min), assommé, prisonnier. **Les trous** : (1) **rien ne s'interrompt** (ni une touche, ni un événement : on ne bouge plus, on attend la fin) ; (2) **la nuit, on dort jusqu'à 6 h** ; (3) le menu N mêle attendre, dormir, recommencer la journée et nouvelle partie ; (4) travailler demande un choix de durée à chaque fois ; (5) **arrêté, on est téléporté au cachot** alors qu'un PNJ arrêté est escorté à pied par un garde (deux règles) ; prisonnier de guerre, téléporté aussi, puis trois jours qui défilent sans rien pouvoir faire. **Proposé** : une seule « occupation » (dormir, attendre, travailler, fabriquer, crocheter) qui fait filer le temps et **s'arrête dès qu'on bouge** (ou qu'on vous parle, vous frappe, qu'un garde vient) ; on dort jusqu'à être reposé, réveillable ; travailler sans choix de durée (jusqu'à ce qu'on bouge, ou la fin de la journée) ; N = attendre ou dormir seulement ; **l'arrestation à pied**, escorté comme un PNJ ; au cachot, attendre ou tenter de s'évader.

## ③ Devenir n'importe qui (avec une route de joueur automatique pour chacun)
- **Bandit** : rejoindre une bande, la vie de camp, les embuscades. **Chef de bande** : le défi, décider l'embuscade et le butin.
- **Intendant, clerc** : la tournée de l'impôt, vendre les maisons.
- **La guilde** (Ysengrin Bonmarché) : l'échelle (droit d'entrée, exclusion ; la cotisation est retirée, décidé), un impôt bien plus bas (peu de gardes à payer), sa loi au comptoir, son coffre, le roi qui la taxe ou l'interdit.
- **Tous les marchands choisissent où poser leur étal** (décidé, pas fait).
- **L'utilité des nobles** (question ouverte, plus bas).
- **Les échelons** (à auditer : jamais voulus par l'utilisateur, 21/12) : recrue, garde, sergent, capitaine ; clerc ; lieutenant. Les échelons du milieu ne font rien (même paie ; clerc et lieutenant inutilisés). Pistes : un chef et ses membres, ou un sens à chaque grade.
- **Les trous entre PNJ et joueur** : le joueur ne peut pas agrandir sa maison ; les PNJ ne volent pas, ne fouillent pas les coffres, n'accomplissent pas de hauts faits ; personne n'écrit sur l'ardoise (les chefs : chasser une bande, recruter) ; le carnet ne dit pas qui tient la poule ; **l'ivresse n'existe que pour le joueur**.

## ④ La marche, la carte, puis l'économie
- **La marche** : les joueurs automatiques passent 85 à 95 % du temps à marcher (≈ 20 œufs par jour, presque tout mangé ; aucune maison en 12 jours).
- **La carte, plus organique** (dit par l'utilisateur, 21/12) : beaucoup plus d'**emplacements** où construire de nouvelles places, peut-être **changer la nature d'un bâtiment** (ça va avec le volet économie). À l'éditeur, par l'utilisateur : des abris près de la plage et de la taverne des plaines ; l'embuscade du piémont, trop loin de la route ; les torches posées mais pas encore éclairées ; la ruelle de 0,2 entre la taverne et le château des plaines (on s'y coince) ; la montagne sans route au sud perd des habitants (33 au jour 100 au lieu de 47 ; test assoupli à 70 %).
- **L'économie** (décidé : après les fonctionnalités) : les caisses des moulins vides dès le 2ᵉ jour ; le budget d'un chantier sous-estime son coût (et un chantier sans argent s'arrête, sans règle) ; les chantiers des montagnes attendent le bois ; la paie dépasse l'impôt ; qui tient la poule entasse l'or ; sur 400 jours l'île se vide (138 → 64) et dérive vers les plaines ; tout le monde finit ami ; une guerre tous les ~80 jours (visé : 20 à 30).
- **Les forces de rappel qui manquent** : une sortie pour l'or ; l'entretien des maisons, les raids qui les abîment (proposés, à décider) ; puis **un test de « santé du monde »** sur 500 à 1 000 jours et plusieurs îles (écart riches-pauvres, trésors, population, prix, bandits, guerres).

## Plus tard (V2, après la v1 ?)
Vêtements et armures ; bateaux à paliers ; les maîtres qui enseignent (« a été ruiné » sans effet) ; les options du joueur (sa mort, son âge, ses traits) ; **les graphismes** (pixel art 3/4, 32 px, assets gratuits ou générés, en dernier) ; les zones vides de la carte (lieux de monstres ou de butin).

## Questions ouvertes à l'utilisateur
- **Les nobles** : quelle vraie utilité ? (pistes : juger, gouverner un lieu, conseiller le roi, recevoir les visiteurs ; Claude proposait « gouverner un lieu ».)
- **Le vol** : plus dur, sans échec au hasard ? (pour l'instant : seulement les gardes en hauteur, décidé.)
- **La guilde** : que gagne un marchand à y entrer, à part l'impôt ? (proposé : les commandes entre royaumes, la protection.)
- **Temps qui filent** : les pistes du § ②.
