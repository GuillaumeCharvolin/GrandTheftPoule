# Les joueurs automatiques : le rapport

> Chaque route jouée sur plusieurs îles (au plus 12 jours de jeu), avec les mêmes gestes qu'un joueur. Les « ressentis » sont tirés de ce qui leur est arrivé ; les bugs, de ce qui ne devrait pas arriver.

## En bref

| Route | Île | Étapes atteintes | Temps de jeu | Bugs |
|---|---|---|---|---|
| journalier → sa maison | 1 | 4/4 ✅ | ~29 min (5 j) | 7 |
| journalier → sa maison | 2 | 3/4 | ~65 min (12 j) | 13 |
| garde → capitaine | 1 | 2/4 | ~66 min (12 j) | 7 |
| garde → capitaine | 2 | 1/4 | ~65 min (12 j) | 11 |
| journalier → artisan en boutique → sa maison | 1 | 1/3 ✅ | ~29 min (5 j) | 7 |
| journalier → artisan en boutique → sa maison | 2 | 0/3 | ~65 min (12 j) | 13 |
| journalier → marchand (son étal) | 1 | 0/3 | ~71 min (12 j) | 13 |
| journalier → marchand (son étal) | 2 | 0/3 | ~65 min (12 j) | 13 |
| la cour : chevalier, mariage, trône | 1 | 2/6 | ~71 min (12 j) | 7 |
| la cour : chevalier, mariage, trône | 2 | 2/6 | ~67 min (12 j) | 4 |
| bandit → chef de bande | 1 | 3/4 | ~75 min (12 j) | 7 |
| bandit → chef de bande | 2 | 2/4 | ~62 min (12 j) | 5 |
| voleur de poule | 1 | 2/2 ✅ | ~7 min (1 j) | 1 |
| voleur de poule | 2 | 1/2 ✅ | ~60 min (9 j) | 36 |

## journalier → sa maison (île 1)

**Ressentis**

- « une commande livrée » au jour 1, 9 h, après ~2 min de jeu.
- « 20 œufs d’or » au jour 2, 17 h, après ~10 min de jeu.
- « 100 œufs d’or » au jour 5, 16 h, après ~27 min de jeu.
- « une maison » au jour 6, 8 h, après ~29 min de jeu — bien moins que les ~120 min visées.
- J'ai souvent eu faim (5 fois en 5 jours).
- Je suis resté coincé 7 fois en marchant.
- J'ai passé 81 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 1 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 3 (2 œufs d'or pièce).
- jour 1 · 7 h · — matin du jour 1 : 0 œufs d'or, faim 78, fatigue 95, sac : 2 pain
- jour 1 · 9 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 1 · 9 h · ⭐ une commande livrée
- jour 1 · 15 h · 😕 2.9 h de marche pour récolter pierre
- jour 1 · 16 h · je vends 8 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 1 · 16 h · je vends 1 pierre à L'étal de Mahiet (6 l'unité environ)
- jour 2 · 0 h · — matin du jour 2 : 13 œufs d'or, faim 49, fatigue 100, sac : 2 pain
- jour 2 · 7 h · 😕 rien pour moi à la louée (montagnes) : 1 commandes, 1 annonces
- jour 2 · 9 h · je vends 1 pierre à L'étal de Mahiet (3 l'unité environ)
- jour 2 · 10 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- jour 2 · 13 h · je vends 9 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 2 · 14 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 2 · 17 h · je vends 8 herbes à Atelier de tissage (2 l'unité environ)
- jour 2 · 17 h · ⭐ 20 œufs d’or
- jour 3 · 1 h · — matin du jour 3 : 20 œufs d'or, faim 47, fatigue 100, sac : 1 pain
- jour 3 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 4 (2 œufs d'or pièce).
- jour 3 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 3 · 11 h · je livre 15 herbes à Atelier de tissage (+30)
- jour 3 · 15 h · 🐞 je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 3 · 17 h · je vends 18 herbes à Atelier de tissage (3 l'unité environ)
- jour 4 · 1 h · — matin du jour 4 : 76 œufs d'or, faim 48, fatigue 100, sac : vide
- jour 4 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 5 (1 œufs d'or pièce).
- jour 4 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 4 · 8 h · j'achète 3 mouton aux herbes (Atelier de tissage)
- jour 4 · 12 h · 🐞 je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 4 · 13 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 4 · 17 h · 🐞 je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- jour 4 · 18 h · 🗺 Tu découvres Le camp du lac : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 4 · 22 h · 😕 5.7 h de marche pour dormir à la taverne
- jour 5 · 6 h · — matin du jour 5 : 69 œufs d'or, faim 34, fatigue 100, sac : 2 plat_mouton, 11 herbes
- jour 5 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 6 (2 œufs d'or pièce).
- jour 5 · 9 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 5 · 13 h · je vends 19 herbes à L'étal de Alan (5 l'unité environ)
- jour 5 · 16 h · 😕 2.6 h de marche pour vendre bûche (Atelier de l'outilleur)
- jour 5 · 16 h · je vends 1 bûche à Atelier de l'outilleur (3 l'unité environ)
- jour 5 · 16 h · ⭐ 100 œufs d’or
- jour 6 · 0 h · — matin du jour 6 : 130 œufs d'or, faim 39, fatigue 100, sac : 1 plat_mouton
- jour 6 · 7 h · Tu achètes la maison libre (plaines) pour 120 œufs d'or. C'est chez toi : E devant la porte pour y dormir.
- jour 6 · 8 h · ⭐ une maison

</details>

## journalier → sa maison (île 2)

**Ressentis**

- « une commande livrée » au jour 1, 9 h, après ~2 min de jeu.
- « 20 œufs d’or » au jour 5, 17 h, après ~20 min de jeu.
- « 100 œufs d’or » au jour 5, 17 h, après ~20 min de jeu.
- Je n'ai pas atteint : « une maison » (en 12 jours, ~65 min de jeu).
- Pendant 8 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (11 fois en 12 jours).
- Je suis resté coincé 13 fois en marchant.
- J'ai passé 71 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : acheter poisson à Le marché du comptoir » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 5.8 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre acheter à manger (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.18 ; 24.18) : la montagne
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 6 · 5 h · — matin du jour 6 : 98 œufs d'or, faim 0, fatigue 100, sac : vide
- jour 6 · 5 h · 😕 j'ai faim (0) et je ne trouve rien à manger (98 œufs d'or)
- jour 6 · 7 h · Tu prends la commande : 2 bûche à livrer à La forge du quai avant la fin du jour 7 (4 œufs d'or pièce).
- jour 6 · 7 h · 😕 j'ai faim (0) et je ne trouve rien à manger (98 œufs d'or)
- jour 6 · 9 h · 😕 2.8 h de marche pour récolter bûche
- jour 6 · 11 h · j'achète 3 poisson (Le marché du comptoir)
- jour 6 · 12 h · 😕 récolter bûche pour rien
- jour 6 · 15 h · 😕 2.4 h de marche pour livrer La forge du quai
- jour 6 · 15 h · je livre 2 bûche à La forge du quai (+8)
- jour 6 · 16 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 7 · 0 h · — matin du jour 7 : 62 œufs d'or, faim 53, fatigue 100, sac : 2 plat_poisson
- jour 7 · 7 h · 😕 rien pour moi à la louée (port) : 1 commandes, 1 annonces
- jour 7 · 9 h · je vends 6 herbes à L'étal de Alan (5 l'unité environ)
- jour 7 · 14 h · 😕 3.4 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 7 · 14 h · je vends 10 herbes à L'étal de Mahiet (3 l'unité environ)
- jour 7 · 15 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 7 · 18 h · je vends 8 herbes à Atelier de tissage (2 l'unité environ)
- jour 8 · 2 h · — matin du jour 8 : 96 œufs d'or, faim 40, fatigue 100, sac : 1 plat_poisson
- jour 8 · 7 h · 😕 rien pour moi à la louée (montagnes) : 3 commandes, 1 annonces
- jour 8 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.36) : l'herbe
- jour 8 · 13 h · je vends 9 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 8 · 13 h · je vends 2 pierre à L'étal de Mahiet (3 l'unité environ)
- jour 8 · 14 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 8 · 18 h · 😕 2.4 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 9 · 1 h · — matin du jour 9 : 101 œufs d'or, faim 31, fatigue 100, sac : 8 herbes
- jour 9 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 10 (1 œufs d'or pièce).
- jour 9 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 9 · 9 h · 🗺 Tu découvres Le camp du lac : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 9 · 11 h · 😕 3.3 h de marche pour acheter à manger (Le marché du comptoir)
- jour 9 · 11 h · 😕 Impossible : acheter poisson à Le marché du comptoir
- jour 9 · 11 h · 😕 j'ai faim (15) et je ne trouve rien à manger (93 œufs d'or)
- jour 9 · 13 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 15 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- jour 9 · 15 h · 😕 2.1 h de marche pour acheter à manger (L'étal de Mahiet)
- jour 9 · 15 h · 😕 j'ai faim (7) et je ne trouve rien à manger (93 œufs d'or)
- jour 9 · 16 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 9 · 16 h · j'achète 3 mouton aux herbes (Atelier de tissage)
- jour 9 · 16 h · je vends 2 herbes à Atelier de tissage (2 l'unité environ)
- jour 10 · 2 h · — matin du jour 10 : 93 œufs d'or, faim 59, fatigue 100, sac : 1 plat_mouton
- jour 10 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 11 (1 œufs d'or pièce).
- jour 10 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- jour 10 · 11 h · 😕 Atelier de tissage est fermée : je ne peux pas livrer
- jour 10 · 12 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 10 · 16 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.18 ; 24.18) : la montagne
- jour 10 · 18 h · je vends 3 herbes à Atelier de tissage (2 l'unité environ)
- jour 11 · 2 h · — matin du jour 11 : 103 œufs d'or, faim 54, fatigue 100, sac : 7 herbes
- jour 11 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 12 (1 œufs d'or pièce).
- jour 11 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- jour 11 · 11 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 11 · 14 h · 🐞 je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 11 · 15 h · j'achète 3 mouton aux herbes (Atelier de tissage)
- jour 11 · 19 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- jour 12 · 0 h · 😕 5.5 h de marche pour dormir à la taverne
- jour 12 · 8 h · — matin du jour 12 : 98 œufs d'or, faim 39, fatigue 100, sac : 16 herbes, 2 plat_mouton
- jour 12 · 11 h · je vends 6 herbes à L'étal de Perrine (5 l'unité environ)
- jour 12 · 16 h · 😕 4.0 h de marche pour vendre herbes (Atelier de tissage)
- jour 12 · 16 h · je vends 1 herbes à Atelier de tissage (2 l'unité environ)
- jour 12 · 17 h · je vends 3 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 12 · 18 h · je vends 23 herbes à Atelier de tissage (2 l'unité environ)
- jour 13 · 5 h · — matin du jour 13 : 141 œufs d'or, faim 39, fatigue 100, sac : 1 plat_mouton

</details>

## garde → capitaine (île 1)

**Ressentis**

- « une épée » au jour 6, 9 h, après ~30 min de jeu.
- « garde » au jour 11, 8 h, après ~54 min de jeu.
- Je n'ai pas atteint : « sergent », « capitaine » (en 12 jours, ~66 min de jeu).
- Pendant 5 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (15 fois en 12 jours).
- Je suis resté coincé 7 fois en marchant.
- J'ai passé 66 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Herboristerie ne m'achète pas mes herbes » (1 fois) ; « Impossible : acheter mouton aux herbes à Atelier de tissage » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 4 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 5 (1 œufs d'or pièce).
- jour 4 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 4 · 8 h · j'achète 3 mouton aux herbes (Atelier de tissage)
- jour 4 · 12 h · 🐞 je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 4 · 13 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 4 · 17 h · 🐞 je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- jour 4 · 18 h · 🗺 Tu découvres Le camp du lac : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 4 · 22 h · 😕 5.7 h de marche pour dormir à la taverne
- jour 5 · 6 h · — matin du jour 5 : 69 œufs d'or, faim 34, fatigue 100, sac : 2 plat_mouton, 11 herbes
- jour 5 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 6 (2 œufs d'or pièce).
- jour 5 · 9 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 5 · 13 h · je vends 19 herbes à L'étal de Alan (5 l'unité environ)
- jour 5 · 16 h · 😕 2.6 h de marche pour vendre bûche (Atelier de l'outilleur)
- jour 5 · 16 h · je vends 1 bûche à Atelier de l'outilleur (3 l'unité environ)
- jour 5 · 20 h · 😕 4.3 h de marche pour acheter épée (La forge du quai)
- jour 5 · 20 h · 😕 La forge du quai est fermée
- jour 6 · 6 h · — matin du jour 6 : 130 œufs d'or, faim 30, fatigue 100, sac : 1 plat_mouton
- jour 6 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 7 (1 œufs d'or pièce).
- jour 6 · 9 h · j'achète épée (La forge du quai)
- jour 6 · 9 h · ⭐ une épée
- jour 6 · 11 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 6 · 13 h · je livre 15 herbes à Herboristerie (+15)
- jour 6 · 15 h · je vends 11 herbes à Herboristerie (3 l'unité environ)
- jour 6 · 18 h · 😕 Impossible : Herboristerie ne m'achète pas mes herbes
- jour 7 · 3 h · — matin du jour 7 : 82 œufs d'or, faim 29, fatigue 100, sac : 6 herbes, 1 arme
- jour 7 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 9 (24 œufs d'or pièce).
- jour 7 · 8 h · 😕 récolter minerai de fer pour rien
- jour 7 · 8 h · j'achète 3 poisson (L'étal de Alan)
- jour 7 · 9 h · 😕 récolter minerai de fer pour rien
- jour 8 · 0 h · — matin du jour 8 : 63 œufs d'or, faim 40, fatigue 100, sac : 6 herbes, 1 arme, 1 minerai
- jour 8 · 6 h · 😕 récolter minerai de fer pour rien
- jour 8 · 10 h · 😕 2.8 h de marche pour acheter à manger (Atelier de tissage)
- jour 8 · 10 h · j'achète 3 viande de mouton (Atelier de tissage)
- jour 8 · 13 h · 😕 2.9 h de marche pour récolter minerai de fer
- jour 8 · 13 h · 😕 récolter minerai de fer pour rien
- jour 9 · 0 h · — matin du jour 9 : 36 œufs d'or, faim 38, fatigue 100, sac : 6 herbes, 1 arme, 1 mouton, 2 minerai
- jour 9 · 6 h · 😕 récolter minerai de fer pour rien
- jour 9 · 9 h · 😕 récolter minerai de fer pour rien
- jour 9 · 18 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 9 · 18 h · je vends 6 herbes à Herboristerie (3 l'unité environ)
- jour 10 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 9).
- jour 10 · 0 h · — matin du jour 10 : 16 œufs d'or, faim 49, fatigue 100, sac : 1 arme, 2 plat_poisson, 3 minerai
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (24 œufs d'or pièce).
- jour 10 · 8 h · 😕 récolter minerai de fer pour rien
- jour 10 · 11 h · je livre 5 minerai de fer à La forge du quai (+120)
- jour 10 · 18 h · 😕 5.1 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 11 · 2 h · — matin du jour 11 : 124 œufs d'or, faim 36, fatigue 100, sac : 6 herbes, 1 arme, 1 plat_poisson
- jour 11 · 7 h · Tu prends la garde (recrue) : une porte. Tiens E sur place pour travailler.
- jour 11 · 8 h · ⭐ garde
- jour 11 · 18 h · Ta journée est finie : ta part t'attend (le trésor (La salle du trône), 8 h).
- jour 11 · 18 h · 😕 Impossible : acheter mouton aux herbes à Atelier de tissage
- jour 11 · 18 h · je vends 6 herbes à Atelier de tissage (3 l'unité environ)
- jour 11 · 21 h · 😕 2.6 h de marche pour acheter à manger (Le moulin 1)
- jour 11 · 21 h · 😕 Le moulin 1 a fermé quand je suis arrivé
- jour 12 · 0 h · 😕 2.5 h de marche pour dormir chez moi
- jour 12 · 7 h · Tu montes en grade : garde (garde, montagnes) — le seul candidat.
- jour 12 · 7 h · — matin du jour 12 : 130 œufs d'or, faim 18, fatigue 100, sac : 1 arme
- jour 12 · 8 h · j'achète 3 viande de mouton (L'étal de Mahiet)
- jour 12 · 18 h · Ta journée est finie : ta part t'attend (le trésor (La salle du trône), 17 h).
- jour 13 · 2 h · — matin du jour 13 : 115 œufs d'or, faim 47, fatigue 100, sac : 1 arme

</details>

## garde → capitaine (île 2)

**Ressentis**

- « une épée » au jour 7, 10 h, après ~30 min de jeu.
- Je n'ai pas atteint : « garde », « sergent », « capitaine » (en 12 jours, ~65 min de jeu).
- Pendant 6 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (13 fois en 12 jours).
- Je suis resté coincé 11 fois en marchant.
- J'ai passé 70 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Atelier de tissage ne m'achète pas mes herbes » (1 fois) ; « Impossible : acheter poisson à Le marché du comptoir » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 5.8 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — vers (33.18 ; 24.18) : la montagne
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.36) : l'herbe
- je n'arrive pas à atteindre acheter à manger (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- je n'arrive pas à atteindre récolter herbes (à 16.2 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — vers (33.17 ; 24.19) : la montagne
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.6 de lui depuis une heure) — vers (33.24 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — vers (33.24 ; 24.36) : l'herbe

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 6 · 9 h · 😕 2.8 h de marche pour récolter bûche
- jour 6 · 11 h · j'achète 3 poisson (Le marché du comptoir)
- jour 6 · 12 h · 😕 récolter bûche pour rien
- jour 6 · 15 h · 😕 2.4 h de marche pour livrer La forge du quai
- jour 6 · 15 h · je livre 2 bûche à La forge du quai (+8)
- jour 6 · 16 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 7 · 0 h · — matin du jour 7 : 62 œufs d'or, faim 53, fatigue 100, sac : 2 plat_poisson
- jour 7 · 7 h · 😕 rien pour moi à la louée (port) : 1 commandes, 1 annonces
- jour 7 · 9 h · je vends 6 herbes à L'étal de Alan (5 l'unité environ)
- jour 7 · 10 h · j'achète épée (La forge du quai)
- jour 7 · 10 h · ⭐ une épée
- jour 7 · 12 h · 😕 personne n'achète mes herbes en ce moment
- jour 7 · 15 h · 😕 3.4 h de marche pour récolter pierre
- jour 7 · 16 h · je vends 10 herbes à L'étal de Mahiet (3 l'unité environ)
- jour 7 · 16 h · je vends 2 pierre à L'étal de Mahiet (6 l'unité environ)
- jour 8 · 0 h · — matin du jour 8 : 29 œufs d'or, faim 43, fatigue 100, sac : 1 plat_poisson, 1 arme
- jour 8 · 7 h · 😕 rien pour moi à la louée (montagnes) : 3 commandes, 1 annonces
- jour 8 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 8 · 13 h · je vends 9 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 8 · 13 h · je vends 1 pierre à L'étal de Mahiet (3 l'unité environ)
- jour 8 · 14 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — vers (33.18 ; 24.18) : la montagne
- jour 8 · 18 h · 😕 Impossible : Atelier de tissage ne m'achète pas mes herbes
- jour 9 · 1 h · — matin du jour 9 : 28 œufs d'or, faim 31, fatigue 100, sac : 8 herbes, 1 arme
- jour 9 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 10 (1 œufs d'or pièce).
- jour 9 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.36) : l'herbe
- jour 9 · 9 h · 🗺 Tu découvres Le camp du lac : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 9 · 11 h · 😕 3.3 h de marche pour acheter à manger (Le marché du comptoir)
- jour 9 · 11 h · 😕 Impossible : acheter poisson à Le marché du comptoir
- jour 9 · 13 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 15 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- jour 9 · 15 h · 😕 2.1 h de marche pour acheter à manger (L'étal de Mahiet)
- jour 9 · 15 h · 😕 j'ai faim (7) et je ne trouve rien à manger (20 œufs d'or)
- jour 9 · 16 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 9 · 16 h · j'achète 3 viande de mouton (Atelier de tissage)
- jour 9 · 16 h · je vends 2 herbes à Atelier de tissage (2 l'unité environ)
- jour 10 · 2 h · — matin du jour 10 : 20 œufs d'or, faim 29, fatigue 100, sac : 1 mouton, 1 arme
- jour 10 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 11 (1 œufs d'or pièce).
- jour 10 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.2 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- jour 10 · 11 h · 😕 2.2 h de marche pour acheter à manger (L'étal de Mahiet)
- jour 10 · 11 h · j'achète 2 viande de mouton (L'étal de Mahiet)
- jour 10 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — vers (33.17 ; 24.19) : la montagne
- jour 10 · 15 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 10 · 19 h · 🐞 je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.6 de lui depuis une heure) — vers (33.24 ; 24.36) : l'herbe
- jour 11 · 0 h · 😕 5.5 h de marche pour dormir à la taverne
- jour 11 · 8 h · — matin du jour 11 : 17 œufs d'or, faim 19, fatigue 100, sac : 8 herbes, 1 mouton, 1 arme
- jour 11 · 14 h · 😕 3.7 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 11 · 14 h · je vends 3 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 11 · 14 h · j'achète 3 viande de mouton (L'étal de Mahiet)
- jour 11 · 15 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — vers (33.24 ; 24.36) : l'herbe
- jour 11 · 15 h · je vends 3 herbes à Atelier de tissage (2 l'unité environ)
- jour 11 · 20 h · je vends 8 herbes à L'étal de Alan (3 l'unité environ)
- jour 11 · 20 h · 😕 personne n'achète mes herbes en ce moment
- jour 12 · 3 h · — matin du jour 12 : 22 œufs d'or, faim 48, fatigue 100, sac : 11 herbes, 1 mouton, 1 arme
- jour 12 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 13 (3 œufs d'or pièce).
- jour 12 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 12 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 12 · 14 h · je livre 15 herbes à Herboristerie (+45)
- jour 12 · 16 h · je vends 8 herbes à Herboristerie (5 l'unité environ)
- jour 12 · 20 h · 😕 4.5 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 13 · 4 h · — matin du jour 13 : 85 œufs d'or, faim 26, fatigue 100, sac : 5 herbes, 1 arme

</details>

## journalier → artisan en boutique → sa maison (île 1)

**Ressentis**

- « une maison » au jour 6, 8 h, après ~29 min de jeu — bien moins que les ~120 min visées.
- Je n'ai pas atteint : « une place en boutique », « une part de la caisse » (en 5 jours, ~29 min de jeu).
- Pendant 5 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (5 fois en 5 jours).
- Je suis resté coincé 7 fois en marchant.
- J'ai passé 81 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 1 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 3 (2 œufs d'or pièce).
- jour 1 · 7 h · — matin du jour 1 : 0 œufs d'or, faim 78, fatigue 95, sac : 2 pain
- jour 1 · 9 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 1 · 15 h · 😕 2.9 h de marche pour récolter pierre
- jour 1 · 16 h · je vends 8 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 1 · 16 h · je vends 1 pierre à L'étal de Mahiet (6 l'unité environ)
- jour 2 · 0 h · — matin du jour 2 : 13 œufs d'or, faim 49, fatigue 100, sac : 2 pain
- jour 2 · 7 h · 😕 rien pour moi à la louée (montagnes) : 1 commandes, 1 annonces
- jour 2 · 9 h · je vends 1 pierre à L'étal de Mahiet (3 l'unité environ)
- jour 2 · 10 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- jour 2 · 13 h · je vends 9 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 2 · 14 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 2 · 17 h · je vends 8 herbes à Atelier de tissage (2 l'unité environ)
- jour 3 · 1 h · — matin du jour 3 : 20 œufs d'or, faim 47, fatigue 100, sac : 1 pain
- jour 3 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 4 (2 œufs d'or pièce).
- jour 3 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 3 · 11 h · je livre 15 herbes à Atelier de tissage (+30)
- jour 3 · 15 h · 🐞 je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 3 · 17 h · je vends 18 herbes à Atelier de tissage (3 l'unité environ)
- jour 4 · 1 h · — matin du jour 4 : 76 œufs d'or, faim 48, fatigue 100, sac : vide
- jour 4 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 5 (1 œufs d'or pièce).
- jour 4 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 4 · 8 h · j'achète 3 mouton aux herbes (Atelier de tissage)
- jour 4 · 12 h · 🐞 je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 4 · 13 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 4 · 17 h · 🐞 je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- jour 4 · 18 h · 🗺 Tu découvres Le camp du lac : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 4 · 22 h · 😕 5.7 h de marche pour dormir à la taverne
- jour 5 · 6 h · — matin du jour 5 : 69 œufs d'or, faim 34, fatigue 100, sac : 2 plat_mouton, 11 herbes
- jour 5 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 6 (2 œufs d'or pièce).
- jour 5 · 9 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 5 · 13 h · je vends 19 herbes à L'étal de Alan (5 l'unité environ)
- jour 5 · 16 h · 😕 2.6 h de marche pour vendre bûche (Atelier de l'outilleur)
- jour 5 · 16 h · je vends 1 bûche à Atelier de l'outilleur (3 l'unité environ)
- jour 6 · 0 h · — matin du jour 6 : 130 œufs d'or, faim 39, fatigue 100, sac : 1 plat_mouton
- jour 6 · 7 h · Tu achètes la maison libre (plaines) pour 120 œufs d'or. C'est chez toi : E devant la porte pour y dormir.
- jour 6 · 8 h · ⭐ une maison

</details>

## journalier → artisan en boutique → sa maison (île 2)

**Ressentis**

- Je n'ai pas atteint : « une place en boutique », « une part de la caisse », « une maison » (en 12 jours, ~65 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (11 fois en 12 jours).
- Je suis resté coincé 13 fois en marchant.
- J'ai passé 71 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : acheter poisson à Le marché du comptoir » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 5.8 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre acheter à manger (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.18 ; 24.18) : la montagne
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 6 · 5 h · — matin du jour 6 : 98 œufs d'or, faim 0, fatigue 100, sac : vide
- jour 6 · 5 h · 😕 j'ai faim (0) et je ne trouve rien à manger (98 œufs d'or)
- jour 6 · 7 h · Tu prends la commande : 2 bûche à livrer à La forge du quai avant la fin du jour 7 (4 œufs d'or pièce).
- jour 6 · 7 h · 😕 j'ai faim (0) et je ne trouve rien à manger (98 œufs d'or)
- jour 6 · 9 h · 😕 2.8 h de marche pour récolter bûche
- jour 6 · 11 h · j'achète 3 poisson (Le marché du comptoir)
- jour 6 · 12 h · 😕 récolter bûche pour rien
- jour 6 · 15 h · 😕 2.4 h de marche pour livrer La forge du quai
- jour 6 · 15 h · je livre 2 bûche à La forge du quai (+8)
- jour 6 · 16 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 7 · 0 h · — matin du jour 7 : 62 œufs d'or, faim 53, fatigue 100, sac : 2 plat_poisson
- jour 7 · 7 h · 😕 rien pour moi à la louée (port) : 1 commandes, 1 annonces
- jour 7 · 9 h · je vends 6 herbes à L'étal de Alan (5 l'unité environ)
- jour 7 · 14 h · 😕 3.4 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 7 · 14 h · je vends 10 herbes à L'étal de Mahiet (3 l'unité environ)
- jour 7 · 15 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 7 · 18 h · je vends 8 herbes à Atelier de tissage (2 l'unité environ)
- jour 8 · 2 h · — matin du jour 8 : 96 œufs d'or, faim 40, fatigue 100, sac : 1 plat_poisson
- jour 8 · 7 h · 😕 rien pour moi à la louée (montagnes) : 3 commandes, 1 annonces
- jour 8 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.36) : l'herbe
- jour 8 · 13 h · je vends 9 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 8 · 13 h · je vends 2 pierre à L'étal de Mahiet (3 l'unité environ)
- jour 8 · 14 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 8 · 18 h · 😕 2.4 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 9 · 1 h · — matin du jour 9 : 101 œufs d'or, faim 31, fatigue 100, sac : 8 herbes
- jour 9 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 10 (1 œufs d'or pièce).
- jour 9 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 9 · 9 h · 🗺 Tu découvres Le camp du lac : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 9 · 11 h · 😕 3.3 h de marche pour acheter à manger (Le marché du comptoir)
- jour 9 · 11 h · 😕 Impossible : acheter poisson à Le marché du comptoir
- jour 9 · 11 h · 😕 j'ai faim (15) et je ne trouve rien à manger (93 œufs d'or)
- jour 9 · 13 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 15 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- jour 9 · 15 h · 😕 2.1 h de marche pour acheter à manger (L'étal de Mahiet)
- jour 9 · 15 h · 😕 j'ai faim (7) et je ne trouve rien à manger (93 œufs d'or)
- jour 9 · 16 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 9 · 16 h · j'achète 3 mouton aux herbes (Atelier de tissage)
- jour 9 · 16 h · je vends 2 herbes à Atelier de tissage (2 l'unité environ)
- jour 10 · 2 h · — matin du jour 10 : 93 œufs d'or, faim 59, fatigue 100, sac : 1 plat_mouton
- jour 10 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 11 (1 œufs d'or pièce).
- jour 10 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- jour 10 · 11 h · 😕 Atelier de tissage est fermée : je ne peux pas livrer
- jour 10 · 12 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 10 · 16 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.18 ; 24.18) : la montagne
- jour 10 · 18 h · je vends 3 herbes à Atelier de tissage (2 l'unité environ)
- jour 11 · 2 h · — matin du jour 11 : 103 œufs d'or, faim 54, fatigue 100, sac : 7 herbes
- jour 11 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 12 (1 œufs d'or pièce).
- jour 11 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- jour 11 · 11 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 11 · 14 h · 🐞 je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 11 · 15 h · j'achète 3 mouton aux herbes (Atelier de tissage)
- jour 11 · 19 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- jour 12 · 0 h · 😕 5.5 h de marche pour dormir à la taverne
- jour 12 · 8 h · — matin du jour 12 : 98 œufs d'or, faim 39, fatigue 100, sac : 16 herbes, 2 plat_mouton
- jour 12 · 11 h · je vends 6 herbes à L'étal de Perrine (5 l'unité environ)
- jour 12 · 16 h · 😕 4.0 h de marche pour vendre herbes (Atelier de tissage)
- jour 12 · 16 h · je vends 1 herbes à Atelier de tissage (2 l'unité environ)
- jour 12 · 17 h · je vends 3 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 12 · 18 h · je vends 23 herbes à Atelier de tissage (2 l'unité environ)
- jour 13 · 5 h · — matin du jour 13 : 141 œufs d'or, faim 39, fatigue 100, sac : 1 plat_mouton

</details>

## journalier → marchand (son étal) (île 1)

**Ressentis**

- Je n'ai pas atteint : « une place de marchand », « une vente à l’étal », « 300 œufs d’or » (en 12 jours, ~71 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (13 fois en 12 jours).
- Je suis resté coincé 13 fois en marchant.
- J'ai passé 86 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : L'étal de Mahiet ne m'achète pas mes pierre » (1 fois) ; « Impossible : Le marché du comptoir ne m'achète pas mes pierre » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- je n'arrive pas à atteindre récolter herbes (à 16.2 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.18 ; 24.18) : la montagne
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 21.0 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- je n'arrive pas à atteindre dormir à la taverne (à 75.3 de lui depuis une heure) — vers (33.14 ; 24.18) : la montagne

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 6 h · — matin du jour 5 : 69 œufs d'or, faim 34, fatigue 100, sac : 2 plat_mouton, 11 herbes
- jour 5 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 6 (2 œufs d'or pièce).
- jour 5 · 9 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 5 · 13 h · je vends 19 herbes à L'étal de Alan (5 l'unité environ)
- jour 5 · 16 h · 😕 2.6 h de marche pour vendre bûche (Atelier de l'outilleur)
- jour 5 · 16 h · je vends 1 bûche à Atelier de l'outilleur (3 l'unité environ)
- jour 6 · 0 h · — matin du jour 6 : 130 œufs d'or, faim 39, fatigue 100, sac : 1 plat_mouton
- jour 6 · 7 h · Tu prends la commande : 1 bûche à livrer à Atelier de l'outilleur avant la fin du jour 7 (2 œufs d'or pièce).
- jour 6 · 9 h · je livre 1 bûche à Atelier de l'outilleur (+2)
- jour 6 · 12 h · je vends 9 herbes à L'étal de Perrine (5 l'unité environ)
- jour 6 · 14 h · je vends 8 herbes à L'étal de Perrine (5 l'unité environ)
- jour 6 · 17 h · je vends 8 herbes à L'étal de Perrine (3 l'unité environ)
- jour 7 · 0 h · — matin du jour 7 : 187 œufs d'or, faim 34, fatigue 100, sac : vide
- jour 7 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 8 (2 œufs d'or pièce).
- jour 7 · 10 h · j'achète 1 poisson (Le marché du comptoir)
- jour 7 · 11 h · j'achète 3 pain (Le moulin 3)
- jour 7 · 13 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 7 · 15 h · je vends 1 herbes à L'étal de Perrine (2 l'unité environ)
- jour 8 · 2 h · — matin du jour 8 : 159 œufs d'or, faim 46, fatigue 100, sac : 13 herbes, 2 pain
- jour 8 · 7 h · Tu prends la commande : 2 pierre à livrer à Atelier de l'outilleur avant la fin du jour 9 (6 œufs d'or pièce).
- jour 8 · 9 h · 😕 des bandits m'arrêtent (péage 76) : Tu paies 76 œufs d'or. Les bandits te laissent passer.
- jour 8 · 9 h · 😕 2.0 h de marche pour récolter pierre
- jour 8 · 13 h · 😕 2.8 h de marche pour livrer Atelier de l'outilleur
- jour 8 · 13 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 8 · 16 h · je vends 1 herbes à L'étal de Perrine (2 l'unité environ)
- jour 8 · 19 h · 😕 3.5 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 8 · 19 h · je vends 21 herbes à L'étal de Mahiet (3 l'unité environ)
- jour 9 · 3 h · — matin du jour 9 : 130 œufs d'or, faim 44, fatigue 100, sac : 1 pain
- jour 9 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 10 (3 œufs d'or pièce).
- jour 9 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.2 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- jour 9 · 11 h · 😕 Atelier de tissage est fermée : je ne peux pas livrer
- jour 9 · 12 h · je livre 15 herbes à Atelier de tissage (+45)
- jour 9 · 16 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.18 ; 24.18) : la montagne
- jour 9 · 18 h · je vends 10 herbes à Atelier de tissage (2 l'unité environ)
- jour 10 · 2 h · — matin du jour 10 : 179 œufs d'or, faim 45, fatigue 100, sac : vide
- jour 10 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 11 (1 œufs d'or pièce).
- jour 10 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- jour 10 · 8 h · j'achète 3 viande de mouton (Atelier de tissage)
- jour 10 · 12 h · 🐞 je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- jour 10 · 13 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 10 · 17 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 21.0 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- jour 10 · 18 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 75.3 de lui depuis une heure) — vers (33.14 ; 24.18) : la montagne
- jour 10 · 23 h · 😕 5.6 h de marche pour dormir près de la taverne
- jour 11 · 4 h · — matin du jour 11 : 176 œufs d'or, faim 22, fatigue 60, sac : 2 mouton, 11 herbes
- jour 11 · 11 h · je vends 11 herbes à L'étal de Perrine (2 l'unité environ)
- jour 11 · 12 h · 😕 personne n'achète mes herbes en ce moment
- jour 11 · 16 h · 😕 3.6 h de marche pour récolter pierre
- jour 11 · 17 h · 😕 Impossible : L'étal de Mahiet ne m'achète pas mes pierre
- jour 11 · 17 h · je vends 5 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 11 · 20 h · 😕 3.3 h de marche pour vendre pierre (Le marché du comptoir)
- jour 11 · 20 h · 😕 Impossible : Le marché du comptoir ne m'achète pas mes pierre
- jour 11 · 20 h · 😕 personne n'achète mes herbes en ce moment
- jour 12 · 0 h · 😕 3.2 h de marche pour dormir à la taverne
- jour 12 · 8 h · — matin du jour 12 : 188 œufs d'or, faim 15, fatigue 100, sac : 1 pierre, 12 herbes
- jour 12 · 9 h · j'achète 3 pain (Le moulin 2)
- jour 12 · 13 h · je vends 1 pierre à Atelier de l'outilleur (6 l'unité environ)
- jour 12 · 13 h · je vends 2 herbes à L'étal de Perrine (2 l'unité environ)
- jour 12 · 17 h · 😕 2.2 h de marche pour vendre herbes (Herboristerie)
- jour 12 · 17 h · je vends 27 herbes à Herboristerie (5 l'unité environ)
- jour 13 · 4 h · — matin du jour 13 : 262 œufs d'or, faim 63, fatigue 100, sac : 1 pain

</details>

## journalier → marchand (son étal) (île 2)

**Ressentis**

- Je n'ai pas atteint : « une place de marchand », « une vente à l’étal », « 300 œufs d’or » (en 12 jours, ~65 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (11 fois en 12 jours).
- Je suis resté coincé 13 fois en marchant.
- J'ai passé 71 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : acheter poisson à Le marché du comptoir » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 5.8 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre acheter à manger (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.18 ; 24.18) : la montagne
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 6 · 5 h · — matin du jour 6 : 98 œufs d'or, faim 0, fatigue 100, sac : vide
- jour 6 · 5 h · 😕 j'ai faim (0) et je ne trouve rien à manger (98 œufs d'or)
- jour 6 · 7 h · Tu prends la commande : 2 bûche à livrer à La forge du quai avant la fin du jour 7 (4 œufs d'or pièce).
- jour 6 · 7 h · 😕 j'ai faim (0) et je ne trouve rien à manger (98 œufs d'or)
- jour 6 · 9 h · 😕 2.8 h de marche pour récolter bûche
- jour 6 · 11 h · j'achète 3 poisson (Le marché du comptoir)
- jour 6 · 12 h · 😕 récolter bûche pour rien
- jour 6 · 15 h · 😕 2.4 h de marche pour livrer La forge du quai
- jour 6 · 15 h · je livre 2 bûche à La forge du quai (+8)
- jour 6 · 16 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 7 · 0 h · — matin du jour 7 : 62 œufs d'or, faim 53, fatigue 100, sac : 2 plat_poisson
- jour 7 · 7 h · 😕 rien pour moi à la louée (port) : 1 commandes, 1 annonces
- jour 7 · 9 h · je vends 6 herbes à L'étal de Alan (5 l'unité environ)
- jour 7 · 14 h · 😕 3.4 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 7 · 14 h · je vends 10 herbes à L'étal de Mahiet (3 l'unité environ)
- jour 7 · 15 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 7 · 18 h · je vends 8 herbes à Atelier de tissage (2 l'unité environ)
- jour 8 · 2 h · — matin du jour 8 : 96 œufs d'or, faim 40, fatigue 100, sac : 1 plat_poisson
- jour 8 · 7 h · 😕 rien pour moi à la louée (montagnes) : 3 commandes, 1 annonces
- jour 8 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.36) : l'herbe
- jour 8 · 13 h · je vends 9 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 8 · 13 h · je vends 2 pierre à L'étal de Mahiet (3 l'unité environ)
- jour 8 · 14 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 8 · 18 h · 😕 2.4 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 9 · 1 h · — matin du jour 9 : 101 œufs d'or, faim 31, fatigue 100, sac : 8 herbes
- jour 9 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 10 (1 œufs d'or pièce).
- jour 9 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 9 · 9 h · 🗺 Tu découvres Le camp du lac : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 9 · 11 h · 😕 3.3 h de marche pour acheter à manger (Le marché du comptoir)
- jour 9 · 11 h · 😕 Impossible : acheter poisson à Le marché du comptoir
- jour 9 · 11 h · 😕 j'ai faim (15) et je ne trouve rien à manger (93 œufs d'or)
- jour 9 · 13 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 15 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- jour 9 · 15 h · 😕 2.1 h de marche pour acheter à manger (L'étal de Mahiet)
- jour 9 · 15 h · 😕 j'ai faim (7) et je ne trouve rien à manger (93 œufs d'or)
- jour 9 · 16 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 9 · 16 h · j'achète 3 mouton aux herbes (Atelier de tissage)
- jour 9 · 16 h · je vends 2 herbes à Atelier de tissage (2 l'unité environ)
- jour 10 · 2 h · — matin du jour 10 : 93 œufs d'or, faim 59, fatigue 100, sac : 1 plat_mouton
- jour 10 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 11 (1 œufs d'or pièce).
- jour 10 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.13 ; 24.19) : la montagne
- jour 10 · 11 h · 😕 Atelier de tissage est fermée : je ne peux pas livrer
- jour 10 · 12 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 10 · 16 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (33.18 ; 24.18) : la montagne
- jour 10 · 18 h · je vends 3 herbes à Atelier de tissage (2 l'unité environ)
- jour 11 · 2 h · — matin du jour 11 : 103 œufs d'or, faim 54, fatigue 100, sac : 7 herbes
- jour 11 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 12 (1 œufs d'or pièce).
- jour 11 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- jour 11 · 11 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 11 · 14 h · 🐞 je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- jour 11 · 15 h · j'achète 3 mouton aux herbes (Atelier de tissage)
- jour 11 · 19 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne
- jour 12 · 0 h · 😕 5.5 h de marche pour dormir à la taverne
- jour 12 · 8 h · — matin du jour 12 : 98 œufs d'or, faim 39, fatigue 100, sac : 16 herbes, 2 plat_mouton
- jour 12 · 11 h · je vends 6 herbes à L'étal de Perrine (5 l'unité environ)
- jour 12 · 16 h · 😕 4.0 h de marche pour vendre herbes (Atelier de tissage)
- jour 12 · 16 h · je vends 1 herbes à Atelier de tissage (2 l'unité environ)
- jour 12 · 17 h · je vends 3 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 12 · 18 h · je vends 23 herbes à Atelier de tissage (2 l'unité environ)
- jour 13 · 5 h · — matin du jour 13 : 141 œufs d'or, faim 39, fatigue 100, sac : 1 plat_mouton

</details>

## la cour : chevalier, mariage, trône (île 1)

**Ressentis**

- « une épée » au jour 6, 9 h, après ~30 min de jeu.
- « un haut fait » au jour 6, 13 h, après ~32 min de jeu.
- Je n'ai pas atteint : « le roi m’apprécie », « chevalier », « marié à la famille royale », « roi » (en 12 jours, ~71 min de jeu).
- Pendant 6 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (12 fois en 12 jours).
- Je suis resté coincé 7 fois en marchant.
- J'ai passé 88 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : acheter poisson à Le marché du comptoir » (1 fois) ; « Impossible : acheter mouton aux herbes à Atelier de tissage » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 6 · 11 h · 😕 2.5 h de marche pour affronter Renaud (chef de bande)
- jour 6 · 13 h · ⭐ Un haut fait : tu as vaincu un chef de bande.
- jour 6 · 13 h · j'ai vaincu Renaud
- jour 6 · 13 h · ⭐ un haut fait
- jour 6 · 16 h · 😕 3.6 h de marche pour parler à Aldric
- jour 6 · 16 h · Tu donnes 20 œufs d'or à Aldric.
- jour 6 · 16 h · je parle à Aldric (son avis sur moi : 13)
- jour 6 · 16 h · Tu fais la connaissance de Aldric de Plainval.
- jour 6 · 18 h · 😕 2.0 h de marche pour récolter herbes
- jour 7 · 4 h · — matin du jour 7 : 25 œufs d'or, faim 28, fatigue 100, sac : 16 herbes, 1 arme
- jour 7 · 8 h · 😕 3.1 h de marche pour livrer Herboristerie
- jour 7 · 8 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 7 · 11 h · 😕 2.2 h de marche pour acheter à manger (Le marché du comptoir)
- jour 7 · 11 h · 😕 Impossible : acheter poisson à Le marché du comptoir
- jour 7 · 14 h · 😕 3.0 h de marche pour parler à Aldric
- jour 7 · 14 h · je parle à Aldric (son avis sur moi : 15)
- jour 7 · 15 h · j'achète 2 poisson (L'étal de Perrine)
- jour 7 · 16 h · j'achète 1 pain (Le moulin 2)
- jour 7 · 19 h · 😕 3.2 h de marche pour livrer Herboristerie
- jour 7 · 19 h · je livre 15 herbes à Herboristerie (+15)
- jour 7 · 19 h · je vends 1 herbes à Herboristerie (3 l'unité environ)
- jour 8 · 5 h · — matin du jour 8 : 17 œufs d'or, faim 55, fatigue 100, sac : 1 arme
- jour 8 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 9 (2 œufs d'or pièce).
- jour 8 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 8 · 14 h · 😕 3.8 h de marche pour parler à Aldric
- jour 8 · 14 h · je parle à Aldric (son avis sur moi : 18)
- jour 8 · 18 h · 😕 3.9 h de marche pour livrer Herboristerie
- jour 8 · 18 h · je livre 15 herbes à Herboristerie (+30)
- jour 8 · 18 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 9 · 2 h · — matin du jour 9 : 18 œufs d'or, faim 51, fatigue 100, sac : 2 herbes, 1 arme, 2 plat_poisson
- jour 9 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 10 (2 œufs d'or pièce).
- jour 9 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 9 · 14 h · 😕 3.8 h de marche pour parler à Aldric
- jour 9 · 14 h · je parle à Aldric (son avis sur moi : 19)
- jour 9 · 18 h · 😕 4.0 h de marche pour livrer Herboristerie
- jour 9 · 18 h · je livre 15 herbes à Herboristerie (+30)
- jour 10 · 2 h · — matin du jour 10 : 40 œufs d'or, faim 41, fatigue 100, sac : 4 herbes, 1 arme, 1 plat_poisson
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (24 œufs d'or pièce).
- jour 10 · 7 h · 😕 récolter minerai de fer pour rien
- jour 10 · 13 h · 😕 3.7 h de marche pour parler à Aldric
- jour 10 · 13 h · je parle à Aldric (son avis sur moi : 19)
- jour 10 · 18 h · 😕 4.9 h de marche pour récolter minerai de fer
- jour 10 · 18 h · 😕 récolter minerai de fer pour rien
- jour 11 · 3 h · — matin du jour 11 : 32 œufs d'or, faim 28, fatigue 100, sac : 4 herbes, 1 arme
- jour 11 · 7 h · 😕 récolter minerai de fer pour rien
- jour 11 · 10 h · 😕 2.8 h de marche pour acheter à manger (Atelier de tissage)
- jour 11 · 10 h · 😕 Impossible : acheter mouton aux herbes à Atelier de tissage
- jour 11 · 14 h · 😕 4.1 h de marche pour parler à Aldric
- jour 11 · 14 h · je parle à Aldric (son avis sur moi : 18)
- jour 11 · 15 h · j'achète 3 poisson (L'étal de Perrine)
- jour 11 · 18 h · 😕 3.0 h de marche pour récolter minerai de fer
- jour 11 · 18 h · 😕 récolter minerai de fer pour rien
- jour 12 · 3 h · — matin du jour 12 : 8 œufs d'or, faim 35, fatigue 100, sac : 4 herbes, 1 arme, 1 minerai
- jour 12 · 6 h · 😕 récolter minerai de fer pour rien
- jour 12 · 8 h · j'achète 1 poisson (L'étal de Alan)
- jour 12 · 9 h · 😕 récolter minerai de fer pour rien
- jour 12 · 14 h · 😕 5.3 h de marche pour parler à Aldric
- jour 12 · 14 h · je parle à Aldric (son avis sur moi : 18)
- jour 13 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 12).
- jour 13 · 0 h · — matin du jour 13 : 1 œufs d'or, faim 13, fatigue 60, sac : 4 herbes, 1 arme, 2 minerai

</details>

## la cour : chevalier, mariage, trône (île 2)

**Ressentis**

- « une épée » au jour 7, 10 h, après ~30 min de jeu.
- « un haut fait » au jour 7, 12 h, après ~31 min de jeu.
- Je n'ai pas atteint : « le roi m’apprécie », « chevalier », « marié à la famille royale », « roi » (en 12 jours, ~67 min de jeu).
- Pendant 6 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (9 fois en 12 jours).
- Je suis resté coincé 4 fois en marchant.
- J'ai passé 74 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : acheter poisson à Le marché du comptoir » (1 fois) ; « Impossible : Le marché du comptoir ne m'achète pas mes pierre » (1 fois) ; « Impossible : L'étal de Alan ne m'achète pas mes pierre » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 5.8 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 15.8 de lui depuis une heure) — vers (103.15 ; 65.87) : un bâtiment, dans Le château (la cour, l'intendance, le trésor)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 6 · 15 h · je livre 2 bûche à La forge du quai (+8)
- jour 6 · 16 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 7 · 0 h · — matin du jour 7 : 62 œufs d'or, faim 53, fatigue 100, sac : 2 plat_poisson
- jour 7 · 7 h · 😕 rien pour moi à la louée (port) : 1 commandes, 1 annonces
- jour 7 · 9 h · je vends 6 herbes à L'étal de Alan (5 l'unité environ)
- jour 7 · 10 h · j'achète épée (La forge du quai)
- jour 7 · 10 h · ⭐ une épée
- jour 7 · 12 h · ⭐ Un haut fait : tu as vaincu un chef de bande.
- jour 7 · 12 h · j'ai vaincu Renaud
- jour 7 · 12 h · ⭐ un haut fait
- jour 7 · 16 h · 😕 3.9 h de marche pour parler à Aldric
- jour 7 · 16 h · je parle à Aldric (son avis sur moi : 3)
- jour 7 · 16 h · Tu fais la connaissance de Aldric de Plainval.
- jour 7 · 20 h · 😕 4.0 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 8 · 4 h · — matin du jour 8 : 1 œufs d'or, faim 36, fatigue 100, sac : 1 plat_poisson, 2 herbes, 1 arme
- jour 8 · 7 h · 😕 rien pour moi à la louée (montagnes) : 3 commandes, 1 annonces
- jour 8 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.8 de lui depuis une heure) — vers (103.15 ; 65.87) : un bâtiment, dans Le château (la cour, l'intendance, le trésor)
- jour 8 · 9 h · je vends 2 herbes à Atelier de tissage (2 l'unité environ)
- jour 8 · 13 h · 😕 4.1 h de marche pour parler à Aldric
- jour 8 · 13 h · je parle à Aldric (son avis sur moi : 6)
- jour 8 · 15 h · 😕 2.0 h de marche pour récolter herbes
- jour 8 · 18 h · je vends 8 herbes à L'étal de Alan (3 l'unité environ)
- jour 9 · 2 h · — matin du jour 9 : 17 œufs d'or, faim 30, fatigue 100, sac : 1 arme
- jour 9 · 7 h · Tu prends la commande : 2 bûche à livrer à La forge du quai avant la fin du jour 10 (3 œufs d'or pièce).
- jour 9 · 10 h · 😕 Impossible : acheter poisson à Le marché du comptoir
- jour 9 · 13 h · 😕 3.0 h de marche pour parler à Aldric
- jour 9 · 13 h · je parle à Aldric (son avis sur moi : 8)
- jour 9 · 14 h · j'achète 2 pain (Le moulin 2)
- jour 9 · 19 h · 😕 3.6 h de marche pour livrer La forge du quai
- jour 9 · 19 h · je livre 2 bûche à La forge du quai (+6)
- jour 10 · 3 h · — matin du jour 10 : 7 œufs d'or, faim 29, fatigue 100, sac : 1 pain, 1 arme
- jour 10 · 7 h · 😕 rien pour moi à la louée (port) : 2 commandes, 1 annonces
- jour 10 · 11 h · 😕 3.2 h de marche pour récolter pierre
- jour 10 · 14 h · 😕 3.1 h de marche pour vendre pierre (Le marché du comptoir)
- jour 10 · 14 h · 😕 Impossible : Le marché du comptoir ne m'achète pas mes pierre
- jour 10 · 17 h · 😕 3.0 h de marche pour parler à Aldric
- jour 10 · 17 h · je parle à Aldric (son avis sur moi : 10)
- jour 10 · 19 h · je vends 2 pierre à Atelier de l'outilleur (4 l'unité environ)
- jour 11 · 3 h · — matin du jour 11 : 7 œufs d'or, faim 28, fatigue 100, sac : 1 arme
- jour 11 · 7 h · 😕 rien pour moi à la louée (plaines) : 2 commandes, 0 annonces
- jour 11 · 10 h · 😕 2.9 h de marche pour récolter pierre
- jour 11 · 14 h · 😕 3.1 h de marche pour vendre pierre (L'étal de Alan)
- jour 11 · 14 h · 😕 Impossible : L'étal de Alan ne m'achète pas mes pierre
- jour 11 · 14 h · j'achète 1 poisson (L'étal de Alan)
- jour 11 · 18 h · 😕 3.7 h de marche pour parler à Aldric
- jour 11 · 19 h · 😕 Aldric bouge tout le temps : je n'arrive pas à l'approcher
- jour 11 · 19 h · je vends 1 pierre à Atelier de l'outilleur (4 l'unité environ)
- jour 11 · 20 h · 😕 j'ai faim (14) et je ne trouve rien à manger (3 œufs d'or)
- jour 12 · 4 h · — matin du jour 12 : 1 œufs d'or, faim 2, fatigue 100, sac : 1 arme
- jour 12 · 4 h · 😕 j'ai faim (2) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 5 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 7 h · 😕 rien pour moi à la louée (plaines) : 2 commandes, 2 annonces
- jour 12 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 12 h · 😕 4.1 h de marche pour récolter pierre
- jour 12 · 12 h · 😕 personne n'achète mes pierre en ce moment
- jour 12 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 18 h · 😕 6.1 h de marche pour parler à Aldric
- jour 12 · 18 h · je parle à Aldric (son avis sur moi : 11)
- jour 12 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 13 · 1 h · — matin du jour 13 : 1 œufs d'or, faim 0, fatigue 60, sac : 1 pierre, 1 arme

</details>

## bandit → chef de bande (île 1)

**Ressentis**

- « bandit » au jour 6, 12 h, après ~32 min de jeu.
- « une embuscade » au jour 8, 13 h, après ~46 min de jeu.
- « chef de bande » au jour 8, 21 h, après ~49 min de jeu.
- Je n'ai pas atteint : « sa part au coffre » (en 12 jours, ~75 min de jeu).
- Pendant 6 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (8 fois en 12 jours).
- Je suis resté coincé 7 fois en marchant.
- J'ai passé 65 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.0 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (33.20 ; 24.36) : l'herbe
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.6 de lui depuis une heure) — vers (33.13 ; 24.17) : la montagne

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 20 h · 😕 La forge du quai est fermée
- jour 6 · 6 h · — matin du jour 6 : 130 œufs d'or, faim 30, fatigue 100, sac : 1 plat_mouton
- jour 6 · 6 h · 😕 La forge du quai est fermée
- jour 6 · 8 h · j'achète épée (La forge du quai)
- jour 6 · 12 h · 🗺 Tu découvres Le camp de la forêt : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 6 · 12 h · Renaud : « Tu es des nôtres. » Ce que tu récoltes ou prends, tu le gardes, ou tu le mets au coffre (près du feu) ; le soir, chacun y prend sa part selon ses heures. Les jours d'embuscade, vers 8 h, reste près du camp. Pour dormir : une tente, une cabane ou une grotte du camp (N).
- jour 6 · 12 h · ⭐ bandit
- jour 6 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (Le camp de la forêt), 4 h).
- jour 7 · 2 h · — matin du jour 7 : 47 œufs d'or, faim 31, fatigue 85, sac : 1 arme
- jour 7 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (Le camp de la forêt), 13 h).
- jour 7 · 20 h · 😕 2.1 h de marche pour acheter à manger (Herboristerie)
- jour 7 · 20 h · 😕 Herboristerie a fermé quand je suis arrivé
- jour 7 · 20 h · 😕 j'ai faim (1) et je ne trouve rien à manger (47 œufs d'or)
- jour 7 · 23 h · 😕 3.2 h de marche pour dormir dans ma tente
- jour 8 · 6 h · — matin du jour 8 : 47 œufs d'or, faim 0, fatigue 85, sac : 1 arme
- jour 8 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (47 œufs d'or)
- jour 8 · 8 h · ⭐ on vient me trouver (embuscade) : Tu es de la partie : suis Renaud (Embuscade des ronces).
- jour 8 · 10 h · 🗡 La bande part : suis Renaud, et cache-toi dans ton buisson (Embuscade des ronces, marqué sur ta carte).
- jour 8 · 11 h · 😕 Renaud bouge tout le temps : je n'arrive pas à l'approcher
- jour 8 · 13 h · ⭐ une embuscade
- jour 8 · 15 h · 🗡 Personne n'est venu : la bande rentre au camp.
- jour 8 · 17 h · 😕 2.4 h de marche pour acheter à manger (Le marché du comptoir)
- jour 8 · 17 h · j'achète 3 poisson (Le marché du comptoir)
- jour 8 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (Le camp de la forêt), 16 h).
- jour 8 · 19 h · 😕 2.2 h de marche pour défier Renaud
- jour 8 · 21 h · ⚔ Renaud relève le défi ! (Espace : frapper) Qui tombe a perdu.
- jour 8 · 21 h · ⭐ Un haut fait : tu as vaincu un chef de bande.
- jour 8 · 21 h · j'ai battu Renaud : je suis le chef
- jour 8 · 21 h · ⭐ chef de bande
- jour 8 · 23 h · 😕 Le marché du comptoir a fermé quand je suis arrivé
- jour 9 · 7 h · — matin du jour 9 : 20 œufs d'or, faim 21, fatigue 85, sac : 1 arme
- jour 9 · 9 h · 😕 Le marché du comptoir a fermé quand je suis arrivé
- jour 9 · 12 h · 😕 Le moulin 3 a fermé quand je suis arrivé
- jour 9 · 12 h · 😕 j'ai faim (14) et je ne trouve rien à manger (20 œufs d'or)
- jour 9 · 15 h · 😕 2.8 h de marche pour à mon poste (le camp (Le camp de la forêt))
- jour 9 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (Le camp de la forêt), 19 h).
- jour 9 · 19 h · j'achète 2 poisson aux herbes (Herboristerie)
- jour 9 · 21 h · 😕 2.2 h de marche pour au coffre de la bande
- jour 10 · 4 h · — matin du jour 10 : 2 œufs d'or, faim 46, fatigue 85, sac : 1 arme
- jour 10 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (Le camp de la forêt), 28 h).
- jour 11 · 0 h · — matin du jour 11 : 2 œufs d'or, faim 14, fatigue 85, sac : 1 arme
- jour 11 · 0 h · 😕 j'ai faim (14) et je ne trouve rien à manger (2 œufs d'or)
- jour 11 · 1 h · 😕 j'ai faim (12) et je ne trouve rien à manger (2 œufs d'or)
- jour 11 · 2 h · 😕 j'ai faim (10) et je ne trouve rien à manger (2 œufs d'or)
- jour 11 · 3 h · 😕 j'ai faim (9) et je ne trouve rien à manger (2 œufs d'or)
- jour 11 · 4 h · 😕 j'ai faim (7) et je ne trouve rien à manger (2 œufs d'or)
- jour 11 · 5 h · 😕 j'ai faim (5) et je ne trouve rien à manger (2 œufs d'or)
- jour 11 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (Le camp de la forêt), 37 h).
- jour 11 · 18 h · 🍻 Bertrade trinque avec toi.
- jour 11 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (2 œufs d'or)
- jour 12 · 1 h · — matin du jour 12 : 2 œufs d'or, faim 0, fatigue 85, sac : 1 arme
- jour 12 · 1 h · 😕 j'ai faim (0) et je ne trouve rien à manger (2 œufs d'or)
- jour 12 · 4 h · 😕 j'ai faim (0) et je ne trouve rien à manger (2 œufs d'or)
- jour 12 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (Le camp de la forêt), 46 h).
- jour 12 · 18 h · 🍻 Bertrade trinque avec toi.
- jour 12 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (2 œufs d'or)
- jour 12 · 19 h · 🍻 Bertrade trinque avec toi.
- jour 12 · 20 h · 😕 2.2 h de marche pour au coffre de la bande
- jour 12 · 21 h · 😕 j'ai faim (0) et je ne trouve rien à manger (2 œufs d'or)
- jour 13 · 3 h · — matin du jour 13 : 2 œufs d'or, faim 0, fatigue 85, sac : 1 arme

</details>

## bandit → chef de bande (île 2)

**Ressentis**

- « bandit » au jour 6, 16 h, après ~26 min de jeu.
- « sa part au coffre » au jour 6, 19 h, après ~28 min de jeu.
- Je n'ai pas atteint : « une embuscade », « chef de bande » (en 12 jours, ~62 min de jeu).
- Pendant 6 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (16 fois en 12 jours).
- J'ai dormi par terre 20 nuits sur 37.
- Je suis resté coincé 5 fois en marchant.

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 15.6 de lui depuis une heure) — sans raison visible
- je n'arrive pas à atteindre récolter herbes (à 15.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 5.8 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 6.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- je n'arrive pas à atteindre demander à Gondebaud à rejoindre sa bande (à 4.2 de lui depuis une heure) — vers (63.38 ; 26.63) : la roche (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 5 h · 😕 récolter minerai de fer pour rien
- jour 5 · 5 h · 😕 j'ai faim (1) et je ne trouve rien à manger (0 œufs d'or)
- jour 5 · 6 h · 😕 récolter minerai de fer pour rien
- jour 5 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 5 · 6 h · 😕 récolter minerai de fer pour rien
- jour 5 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 5 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 5 · 10 h · 😕 récolter minerai de fer pour rien
- jour 5 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 5 · 11 h · 😕 récolter minerai de fer pour rien
- jour 5 · 11 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 5 · 11 h · 😕 récolter minerai de fer pour rien
- jour 5 · 11 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 5 · 12 h · 😕 récolter minerai de fer pour rien
- jour 5 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 5 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 5 · 15 h · 😕 récolter minerai de fer pour rien
- jour 5 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 5 · 17 h · je livre 5 minerai de fer à La forge du quai (+100)
- jour 5 · 18 h · 🐞 je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 5.8 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 5 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (100 œufs d'or)
- jour 5 · 19 h · j'achète épée (La forge du quai)
- jour 5 · 20 h · 🐞 je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 6.5 de lui depuis une heure) — vers (33.24 ; 24.37) : l'herbe
- jour 5 · 20 h · 😕 j'ai faim (0) et je ne trouve rien à manger (26 œufs d'or)
- jour 6 · 3 h · — matin du jour 6 : 24 œufs d'or, faim 0, fatigue 100, sac : 1 arme
- jour 6 · 3 h · 😕 j'ai faim (0) et je ne trouve rien à manger (24 œufs d'or)
- jour 6 · 4 h · 😕 j'ai faim (0) et je ne trouve rien à manger (22 œufs d'or)
- jour 6 · 5 h · 😕 j'ai faim (0) et je ne trouve rien à manger (20 œufs d'or)
- jour 6 · 7 h · 🗺 Tu découvres Le camp du lac : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 6 · 8 h · 😕 2.5 h de marche pour demander à Ursule à rejoindre sa bande
- jour 6 · 11 h · 😕 des bandits m'arrêtent (péage 10) : Tu paies 10 œufs d'or. Les bandits te laissent passer.
- jour 6 · 13 h · j'achète 3 viande de mouton (Atelier de tissage)
- jour 6 · 14 h · 🗺 Tu découvres le Pays de Dun : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 6 · 16 h · 🐞 je n'arrive pas à atteindre demander à Gondebaud à rejoindre sa bande (à 4.2 de lui depuis une heure) — vers (63.38 ; 26.63) : la roche (infranchissable)
- jour 6 · 16 h · 😕 3.0 h de marche pour demander à Gondebaud à rejoindre sa bande
- jour 6 · 16 h · Gondebaud : « Tu es des nôtres. » Ce que tu récoltes ou prends, tu le gardes, ou tu le mets au coffre (près du feu) ; le soir, chacun y prend sa part selon ses heures. Les jours d'embuscade, vers 8 h, reste près du camp. Pour dormir : une tente, une cabane ou une grotte du camp (N).
- jour 6 · 16 h · ⭐ bandit
- jour 6 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (le Pays de Dun), 1 h).
- jour 6 · 19 h · Tu prends 2 viandes de mouton (le coffre de la bande (le Pays de Dun)).
- jour 6 · 19 h · Tu prends ta part : 2 œufs d'or, pour 1 heure (le coffre de la bande (le Pays de Dun)).
- jour 6 · 19 h · ⭐ sa part au coffre
- jour 7 · 2 h · — matin du jour 7 : 3 œufs d'or, faim 38, fatigue 85, sac : 1 arme, 2 mouton
- jour 7 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (le Pays de Dun), 9 h).
- jour 7 · 23 h · Tu prends 2 viandes de mouton (le coffre de la bande (le Pays de Dun)).
- jour 8 · 0 h · — matin du jour 8 : 3 œufs d'or, faim 41, fatigue 85, sac : 1 arme, 2 mouton
- jour 8 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (le Pays de Dun), 18 h).
- jour 8 · 23 h · Tu prends 2 viandes de mouton (le coffre de la bande (le Pays de Dun)).
- jour 9 · 0 h · — matin du jour 9 : 3 œufs d'or, faim 41, fatigue 85, sac : 1 arme, 2 mouton
- jour 9 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (le Pays de Dun), 27 h).
- jour 9 · 23 h · Tu prends 2 viandes de mouton (le coffre de la bande (le Pays de Dun)).
- jour 10 · 0 h · — matin du jour 10 : 3 œufs d'or, faim 41, fatigue 85, sac : 1 arme, 2 mouton
- jour 10 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (le Pays de Dun), 36 h).
- jour 10 · 23 h · Tu prends 2 viandes de mouton (le coffre de la bande (le Pays de Dun)).
- jour 11 · 0 h · — matin du jour 11 : 3 œufs d'or, faim 41, fatigue 85, sac : 1 arme, 2 mouton
- jour 11 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (le Pays de Dun), 45 h).
- jour 11 · 23 h · Tu prends 2 viandes de mouton (le coffre de la bande (le Pays de Dun)).
- jour 12 · 0 h · — matin du jour 12 : 3 œufs d'or, faim 41, fatigue 85, sac : 1 arme, 2 mouton
- jour 12 · 18 h · Ta journée est finie : ta part t'attend (le coffre de la bande (le Pays de Dun), 54 h).
- jour 12 · 23 h · Tu prends 2 viandes de mouton (le coffre de la bande (le Pays de Dun)).
- jour 13 · 0 h · — matin du jour 13 : 3 œufs d'or, faim 41, fatigue 85, sac : 1 arme, 2 mouton

</details>

## voleur de poule (île 1)

**Ressentis**

- « la poule volée » au jour 2, 6 h, après ~7 min de jeu.
- « la poule vendue » au jour 2, 6 h, après ~7 min de jeu.
- J'ai souvent eu faim (1 fois en 1 jours).
- Je suis resté coincé 1 fois en marchant.
- J'ai passé 100 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre voler la poule à Morgane (à 0.6 de lui depuis une heure) — vers (19.75 ; 63.38) : un bâtiment (porte fermée pour moi), dans Le palais flottant (la reine, la cour, l'intendance, le trésor)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 1 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 3 (2 œufs d'or pièce).
- jour 1 · 7 h · — matin du jour 1 : 0 œufs d'or, faim 78, fatigue 95, sac : 2 pain
- jour 1 · 9 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 1 · 15 h · 😕 2.9 h de marche pour récolter pierre
- jour 1 · 16 h · je vends 8 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 1 · 16 h · je vends 1 pierre à L'étal de Mahiet (6 l'unité environ)
- jour 2 · 4 h · 🐞 je n'arrive pas à atteindre voler la poule à Morgane (à 0.6 de lui depuis une heure) — vers (19.75 ; 63.38) : un bâtiment (porte fermée pour moi), dans Le palais flottant (la reine, la cour, l'intendance, le trésor)
- jour 2 · 4 h · 😕 5.1 h de marche pour voler la poule à Morgane
- jour 2 · 5 h · — matin du jour 2 : 15 œufs d'or, faim 42, fatigue 77, sac : 2 pain
- jour 2 · 6 h · Tu prends la poule ! Elle pondra pour toi chaque matin… mais on va la chercher. Personne ne t'a vu.
- jour 2 · 6 h · ⭐ la poule volée
- jour 2 · 6 h · Tu vends la poule au roi Morgane : 478 œufs d'or.
- jour 2 · 6 h · ⭐ la poule vendue

</details>

## voleur de poule (île 2)

**Ressentis**

- « la poule volée » au jour 5, 2 h, après ~29 min de jeu.
- Je n'ai pas atteint : « la poule vendue » (en 9 jours, ~60 min de jeu).
- Pendant 5 jours d'affilée, rien n'a avancé.
- J'ai dormi par terre 12 nuits sur 14.
- Je suis resté coincé 36 fois en marchant.
- Un garde m'a arrêté 9 fois.
- J'ai été assommé 1 fois.
- J'ai passé 111 % de mon temps à marcher.
- Je suis mort.

**Bugs**

- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.23) : un bâtiment (porte fermée pour moi), dans La salle du trône
- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.23) : un bâtiment, dans La salle du trône (3 fois)
- je n'arrive pas à atteindre récolter herbes (à 15.9 de lui depuis une heure) — vers (50.15 ; 10.23) : un bâtiment, dans La salle du trône
- je n'arrive pas à atteindre voler la poule à Bohémond (à 0.7 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment (porte fermée pour moi), dans La salle du trône
- je n'arrive pas à atteindre voler la poule à Bohémond (à 0.7 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.15 ; 10.23) : un bâtiment, dans La salle du trône
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (50.15 ; 10.23) : un bâtiment, dans La salle du trône
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.6 de lui depuis une heure) — vers (48.77 ; 14.17) : un pont
- je n'arrive pas à atteindre voler la poule à Bohémond (à 22.6 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- je n'arrive pas à atteindre récolter herbes (à 15.8 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.25 ; 10.23) : un bâtiment, dans La salle du trône
- je n'arrive pas à atteindre récolter herbes (à 16.3 de lui depuis une heure) — vers (50.25 ; 10.23) : un bâtiment, dans La salle du trône
- je n'arrive pas à atteindre voler la poule à Bohémond (à 7.7 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue » (4 fois)
- je n'arrive pas à atteindre la porte de La salle du trône (à 6.8 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue » (6 fois)
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue » (9 fois)
- je n'arrive pas à atteindre voler la poule à Bohémond (à 7.5 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue » (3 fois)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 7 · 7 h · 😕 Bohémond bouge tout le temps : je n'arrive pas à l'approcher
- jour 7 · 7 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 8 h · 😕 rien pour moi à la louée (montagnes) : 3 commandes, 1 annonces
- jour 7 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.3 de lui depuis une heure) — vers (50.25 ; 10.23) : un bâtiment, dans La salle du trône
- jour 7 · 9 h · je vends 1 herbes à Atelier de tissage (3 l'unité environ)
- jour 7 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (2 œufs d'or)
- jour 7 · 17 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 20 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 23 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 7.7 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 8 · 0 h · 🐞 je n'arrive pas à atteindre la porte de La salle du trône (à 6.8 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 8 · 0 h · — matin du jour 8 : 0 œufs d'or, faim 0, fatigue 71, sac : vide
- jour 8 · 0 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 1 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 7.7 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 8 · 2 h · 🐞 je n'arrive pas à atteindre la porte de La salle du trône (à 6.8 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 8 · 2 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 3 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 7.7 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 8 · 3 h · Un monstre t'assomme. Tu reviens à toi un peu plus tard.
- jour 8 · 3 h · 😕 assommé
- jour 8 · 4 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 5 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 7.7 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 8 · 6 h · 🐞 je n'arrive pas à atteindre la porte de La salle du trône (à 6.8 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 8 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 7 h · 😕 rien pour moi à la louée (montagnes) : 3 commandes, 1 annonces
- jour 8 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 8 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 10 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 8 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 13 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 14 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 8 · 14 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 15 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 8 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 21 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 23 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 7.5 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 9 · 0 h · 🐞 je n'arrive pas à atteindre la porte de La salle du trône (à 6.8 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 9 · 0 h · — matin du jour 9 : 0 œufs d'or, faim 0, fatigue 24, sac : vide
- jour 9 · 0 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 1 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 7.5 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 9 · 2 h · 🐞 je n'arrive pas à atteindre la porte de La salle du trône (à 6.8 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 9 · 2 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 3 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 7.5 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 9 · 4 h · 🐞 je n'arrive pas à atteindre la porte de La salle du trône (à 6.8 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 9 · 4 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 10 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 9 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 9 · 11 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 9 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 13 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 9 · 13 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 14 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (52.15 ; 16.62) : un bâtiment, dans Taverne « La Chope fendue »
- jour 9 · 14 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 17 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 17 h · ☠ Tu meurs de faim : voilà des jours que tu n'as rien mangé.
- jour 9 · 17 h · 😕 je suis mort

</details>
