# Les joueurs automatiques

> Décidé (déc. 2026) : « des joueurs IA qui écrivent des ressentis, car beaucoup de bugs surviennent très vite ».

**Ce que c'est** : un joueur qui joue une route avec **les mêmes gestes que toi** : il marche aux touches (pas de téléportation), il agit par les fonctions des menus (l'ardoise, acheter, vendre, livrer, travailler, dormir…), il mange, il dort, il se rend quand un garde le somme, il paie ou fuit une embuscade. Il ne triche pas. Seule exception, notée : il sait où sont les lieux, et (voleur de poule) qui tient la poule.

**Les routes** (`src/bots/routes.ts`) : `maison` (journalier → sa maison), `garde` (→ capitaine), `artisan` (une place en boutique → sa maison), `marchand` (son étal), `intendant` (la place donnée au départ : la tournée, l'or au trésor), `intendance` (se faire choisir par le roi), `cour` (une épée, un haut fait, l'adoubement, un mariage royal, le trône), `poule` (la voler, la vendre). `bande` (bandit → chef de bande). `BOTS_SORTIE=…` : écrire le rapport ailleurs (pour en lancer plusieurs à la fois).

**Ce qu'il écrit** (`docs/bots/rapport.md`, réécrit à chaque lancement) : pour chaque route et chaque île, les étapes atteintes (le jour, le temps de jeu réel qu'un joueur y aurait mis), ses **ressentis** (ce qui a été long, la faim, les nuits par terre, la marche, ce qui l'a agacé), les **bugs** (coincé en marchant, se retrouver dans un mur, un geste qui ne propose rien, un plantage), et son journal.

**Lancer** : `npm run bots` (toutes les routes, îles 1 et 2, 12 jours). Variables : `BOTS_ROUTES=maison,garde`, `BOTS_GRAINES=1,2,3`, `BOTS_JOURS=15`, `BOTS_MINUTES=6` (le temps de calcul au plus par partie). Compter quelques minutes par partie.

**Lire un rapport** : un « bug » peut venir du jeu **ou** du joueur automatique (il n'est pas aussi malin qu'un joueur). Chaque fois, chercher la cause avant de corriger : on corrige le jeu quand c'est le jeu ; on rend le joueur automatique plus juste sinon.
