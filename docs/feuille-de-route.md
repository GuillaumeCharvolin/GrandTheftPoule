# La feuille de route : ce qui reste, et les questions ouvertes

> **Le seul document « à faire »** (ménage du 15/12/2026 : il remplace la reprise, les audits, les retours de test et les feuilles de questions, tous traités ; ils restent dans l'historique git). Ce qui est fait se lit dans `docs/jeu/` ; pourquoi et quand, dans `docs/journal.md`. **Quand une chose est faite, l'enlever d'ici** (et l'écrire dans le journal et la fiche).

## Où on en est
- Branche **`v0.3`**, en ligne : https://guillaumecharvolin.github.io/GrandTheftPoule/v0.3/ (après un push : `gh workflow run pages.yml --repo GuillaumeCharvolin/GrandTheftPoule --ref v0.2`).
- Fait : la V1 entière, la V2 (sauvegarde, guerre, monstres, vue et lumière, carte qui se découvre, loi, temps du joueur…), **le tronc commun** (`docs/jeu/noyau.md` §1), le carnet refait, **les joueurs automatiques** (`docs/bots/`).
- **L'ordre décidé** (« go pour l'ordre », 15/12) : ① les petites corrections ✅ ; ② **racheter une place, l'avis du roi** ; ③ **devenir n'importe qui** ; ④ la marche et la carte, puis l'économie ; alors la **v1**.

## ② En cours : en attente des réponses de l'utilisateur
- **Les places** (audit du 21/12, deux îles simulées 30 jours) : 144 places pour 153 habitants, toutes prises au départ ; il n'en naît que par un chantier du roi. Une place ne se libère que par la mort, la faim (« elle ne nourrit plus ») ou la montée en grade ; changer de métier pour mieux est coupé (`vie.changerDeMetier`, le port se vidait). Résultat : la garde tourne beaucoup (~110 libérations, la guerre), les métiers presque jamais (~15 sur 82 places), et jamais outilleur, meunier, pêcheur, berger, herboriste ni marchand. Une place de métier libre l'est 0 à 5 jours, et l'ardoise ne se lit que sur place, à 7-8 h (les PNJ la prennent à 9 h : deux heures différentes pour la même louée). La place de marchand du comptoir reste libre (aucun journalier au comptoir).
- **Racheter une place** : personne ne quitte une place tenue, donc les boutiques et les étals sont fermés au joueur (les joueurs automatiques n'en ont jamais eu). Proposé : (a) racheter la place à son titulaire (il accepte une belle offre et redevient journalier ; la même règle pour un PNJ qui a de l'épargne) ; (b) s'embaucher en plus dans une boutique qui manque de bras ; (c) rien.
- **L'avis du roi** : il ne monte que par le contact (parler +3 par jour, la bière, un cadeau, commercer, rendre la poule). Proposé : ce qu'on fait pour le royaume lui est rapporté par ses gens, sur place (le capitaine : un criminel arrêté ; l'intendant : l'impôt payé ; un haut fait, de bouche à oreille).
- **Se réveiller** : endormi après 19 h, on dort jusqu'à 6 h sans pouvoir se réveiller (voler la nuit oblige à la sieste l'après-midi). On garde ?

## ③ Devenir n'importe qui (avec une route de joueur automatique pour chacun)
- **Bandit** : rejoindre une bande, la vie de camp, les embuscades. **Chef de bande** : le défi, décider l'embuscade et le butin.
- **Intendant, clerc** : la tournée de l'impôt, vendre les maisons.
- **La guilde** (Ysengrin Bonmarché) : l'échelle (droit d'entrée, exclusion ; la cotisation est retirée, décidé), un impôt bien plus bas (peu de gardes à payer), sa loi au comptoir, son coffre, le roi qui la taxe ou l'interdit.
- **Tous les marchands choisissent où poser leur étal** (décidé, pas fait).
- **L'utilité des nobles** (question ouverte, plus bas).
- **Les trous entre PNJ et joueur** : le joueur ne peut pas agrandir sa maison ; les PNJ ne volent pas, ne fouillent pas les coffres, n'accomplissent pas de hauts faits ; personne n'écrit sur l'ardoise (les chefs : chasser une bande, recruter) ; le carnet ne dit pas qui tient la poule.

## ④ La marche, la carte, puis l'économie
- **La marche** : les joueurs automatiques passent 85 à 95 % du temps à marcher (≈ 20 œufs par jour, presque tout mangé ; aucune maison en 12 jours).
- **La carte** (à l'éditeur, par l'utilisateur) : des abris près de la plage et de la taverne des plaines ; l'embuscade du piémont, trop loin de la route ; les torches posées mais pas encore éclairées ; la ruelle de 0,2 entre la taverne et le château des plaines (on s'y coince) ; la montagne sans route au sud perd des habitants (33 au jour 100 au lieu de 47 ; test assoupli à 70 %).
- **L'économie** (décidé : après les fonctionnalités) : les caisses des moulins vides dès le 2ᵉ jour ; le budget d'un chantier sous-estime son coût (et un chantier sans argent s'arrête, sans règle) ; les chantiers des montagnes attendent le bois ; la paie dépasse l'impôt ; qui tient la poule entasse l'or ; sur 400 jours l'île se vide (138 → 64) et dérive vers les plaines ; tout le monde finit ami ; une guerre tous les ~80 jours (visé : 20 à 30).
- **Les forces de rappel qui manquent** : une sortie pour l'or ; l'entretien des maisons, les raids qui les abîment (proposés, à décider) ; puis **un test de « santé du monde »** sur 500 à 1 000 jours et plusieurs îles (écart riches-pauvres, trésors, population, prix, bandits, guerres).

## Plus tard (V2, après la v1 ?)
Vêtements et armures ; bateaux à paliers ; les maîtres qui enseignent (« a été ruiné » sans effet) ; les options du joueur (sa mort, son âge, ses traits) ; **les graphismes** (pixel art 3/4, 32 px, assets gratuits ou générés, en dernier) ; les zones vides de la carte (lieux de monstres ou de butin).

## Questions ouvertes à l'utilisateur
- **Les nobles** : quelle vraie utilité ? (pistes : juger, gouverner un lieu, conseiller le roi, recevoir les visiteurs ; Claude proposait « gouverner un lieu ».)
- **Le vol** : plus dur, sans échec au hasard ? (pour l'instant : seulement les gardes en hauteur, décidé.)
- **La guilde** : que gagne un marchand à y entrer, à part l'impôt ? (proposé : les commandes entre royaumes, la protection.)
- **Racheter une place**, **l'avis du roi**, **se réveiller** (§ ②).
