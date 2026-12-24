# Les joueurs automatiques : le rapport

> Chaque route jouée sur plusieurs îles (au plus 12 jours de jeu), avec les mêmes gestes qu'un joueur. Les « ressentis » sont tirés de ce qui leur est arrivé ; les bugs, de ce qui ne devrait pas arriver.

## En bref

| Route | Île | Étapes atteintes | Temps de jeu | Bugs |
|---|---|---|---|---|
| journalier → sa maison | 1 | 4/4 ✅ | ~49 min (8 j) | 9 |
| journalier → sa maison | 2 | 4/4 ✅ | ~49 min (8 j) | 8 |
| garde → capitaine | 1 | 1/4 | ~75 min (12 j) | 20 |
| garde → capitaine | 2 | 2/4 | ~73 min (12 j) | 13 |
| journalier → artisan en boutique → sa maison | 1 | 1/3 ✅ | ~49 min (8 j) | 9 |
| journalier → artisan en boutique → sa maison | 2 | 1/3 ✅ | ~49 min (8 j) | 8 |
| journalier → marchand (son étal) | 1 | 0/3 | ~69 min (12 j) | 11 |
| journalier → marchand (son étal) | 2 | 0/3 | ~72 min (12 j) | 9 |
| la cour : chevalier, mariage, trône | 1 | 2/6 | ~78 min (12 j) | 77 |
| la cour : chevalier, mariage, trône | 2 | 2/6 | ~70 min (12 j) | 42 |
| voleur de poule | 1 | 2/2 ✅ | ~16 min (2 j) | 13 |
| voleur de poule | 2 | 2/2 ✅ | ~66 min (10 j) | 29 |

## journalier → sa maison (île 1)

**Ressentis**

- « une commande livrée » au jour 1, 9 h, après ~2 min de jeu.
- « 20 œufs d’or » au jour 3, 7 h, après ~11 min de jeu.
- « 100 œufs d’or » au jour 4, 11 h, après ~20 min de jeu.
- « une maison » au jour 9, 8 h, après ~49 min de jeu — bien moins que les ~120 min visées.
- Pendant 5 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (12 fois en 8 jours).
- Je suis resté coincé 9 fois en marchant.
- J'ai passé 56 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Atelier de tissage ne m'achète pas mes herbes » (1 fois) ; « Impossible : L'étal de Alan ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.7 de lui depuis une heure) — vers (54.85 ; 12.02) : la carrière
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.19 ; 32.75) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.17 ; 32.75) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter pierre (à 23.2 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 20.6 de lui depuis une heure) — vers (45.24 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.7 de lui depuis une heure) — vers (32.77 ; 70.11) : la mer (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.58 ; 68.37) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.57 ; 68.37) : la rivière (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 2 · 10 h · 😕 2.0 h de marche pour récolter pierre
- jour 2 · 13 h · 😕 3.4 h de marche pour récolter herbes
- jour 2 · 14 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.19 ; 32.75) : la forêt de collines
- jour 2 · 17 h · 😕 Impossible : Atelier de tissage ne m'achète pas mes herbes
- jour 2 · 17 h · je vends 1 herbes à L'étal de Mahiet (4 l'unité environ)
- jour 3 · 0 h · — matin du jour 3 : 1 œufs d'or, faim 48, fatigue 100, sac : 1 pain, 16 herbes
- jour 3 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 4 (4 œufs d'or pièce).
- jour 3 · 7 h · je livre 15 herbes à Atelier de tissage (+60)
- jour 3 · 7 h · ⭐ 20 œufs d’or
- jour 3 · 7 h · je vends 1 herbes à Atelier de tissage (4 l'unité environ)
- jour 3 · 11 h · 😕 2.4 h de marche pour récolter herbes
- jour 3 · 12 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.17 ; 32.75) : la rivière (infranchissable)
- jour 3 · 13 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 23.2 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- jour 3 · 14 h · je vends 9 herbes à Atelier de tissage (4 l'unité environ)
- jour 3 · 17 h · 😕 2.9 h de marche pour récolter herbes
- jour 3 · 18 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 20.6 de lui depuis une heure) — vers (45.24 ; 31.60) : la forêt de collines
- jour 3 · 20 h · 🗺 Tu découvres Le camp du lac : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 4 · 0 h · 😕 5.8 h de marche pour dormir à la taverne
- jour 4 · 8 h · — matin du jour 4 : 89 œufs d'or, faim 36, fatigue 100, sac : 8 herbes
- jour 4 · 8 h · j'achète 3 poisson (L'étal de Perrine)
- jour 4 · 11 h · je vends 17 herbes à L'étal de Perrine (5 l'unité environ)
- jour 4 · 11 h · ⭐ 100 œufs d’or
- jour 4 · 13 h · 😕 des bandits m'arrêtent (péage 59) : Tu paies 59 œufs d'or. Les bandits te laissent passer.
- jour 4 · 15 h · 😕 Impossible : L'étal de Alan ne m'achète pas mes herbes
- jour 4 · 19 h · 🐞 je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.7 de lui depuis une heure) — vers (32.77 ; 70.11) : la mer (infranchissable)
- jour 4 · 19 h · 😕 2.1 h de marche pour vendre herbes (Herboristerie)
- jour 5 · 2 h · — matin du jour 5 : 58 œufs d'or, faim 35, fatigue 100, sac : 20 herbes, 1 poisson, 5 herbes
- jour 5 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 7 (1 œufs d'or pièce).
- jour 5 · 8 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 5 · 9 h · j'achète 3 poisson (L'étal de Alan)
- jour 5 · 10 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 5 · 13 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 5 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 5 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.58 ; 68.37) : la rivière (infranchissable)
- jour 5 · 16 h · 😕 2.0 h de marche pour récolter herbes
- jour 5 · 17 h · je vends 1 herbes à Herboristerie (2 l'unité environ)
- jour 6 · 5 h · — matin du jour 6 : 57 œufs d'or, faim 35, fatigue 100, sac : 9 herbes, 1 poisson
- jour 6 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 7 (1 œufs d'or pièce).
- jour 6 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 6 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 6 · 13 h · j'achète 3 poisson aux herbes (L'étal de Alan)
- jour 6 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 6 · 16 h · je vends 11 herbes à Herboristerie (4 l'unité environ)
- jour 7 · 3 h · — matin du jour 7 : 85 œufs d'or, faim 45, fatigue 100, sac : 2 plat_poisson
- jour 7 · 7 h · Tu prends la commande : 1 herbes à livrer à Herboristerie avant la fin du jour 8 (4 œufs d'or pièce).
- jour 7 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 7 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 7 · 14 h · je livre 1 herbes à Herboristerie (+4)
- jour 7 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.57 ; 68.37) : la rivière (infranchissable)
- jour 7 · 16 h · 😕 2.0 h de marche pour récolter herbes
- jour 7 · 17 h · je vends 8 herbes à Herboristerie (2 l'unité environ)
- jour 8 · 3 h · — matin du jour 8 : 91 œufs d'or, faim 34, fatigue 100, sac : 1 plat_poisson
- jour 8 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 9 (1 œufs d'or pièce).
- jour 8 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 8 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 8 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 8 · 16 h · je vends 10 herbes à Herboristerie (5 l'unité environ)
- jour 9 · 1 h · — matin du jour 9 : 130 œufs d'or, faim 28, fatigue 100, sac : vide
- jour 9 · 7 h · Tu achètes la maison libre (port) pour 120 œufs d'or. C'est chez toi : E devant la porte pour y dormir.
- jour 9 · 8 h · ⭐ une maison

</details>

## journalier → sa maison (île 2)

**Ressentis**

- « une commande livrée » au jour 1, 9 h, après ~2 min de jeu.
- « 20 œufs d’or » au jour 2, 16 h, après ~10 min de jeu.
- « 100 œufs d’or » au jour 7, 14 h, après ~38 min de jeu.
- « une maison » au jour 9, 8 h, après ~49 min de jeu — bien moins que les ~120 min visées.
- Pendant 5 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (13 fois en 8 jours).
- Je suis resté coincé 8 fois en marchant.
- J'ai passé 72 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : L'étal de Perrine ne m'achète pas mes herbes » (1 fois) ; « Impossible : Le marché du comptoir ne m'achète pas mes herbes » (1 fois) ; « Impossible : acheter poisson à Le marché du comptoir » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.7 de lui depuis une heure) — vers (54.85 ; 12.02) : la carrière
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (45.25 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre récolter herbes (à 15.7 de lui depuis une heure) — vers (45.25 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 18.9 de lui depuis une heure) — vers (42.18 ; 32.75) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- je n'arrive pas à atteindre récolter minerai de fer (à 41.5 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- je n'arrive pas à atteindre vendre herbes (L'étal de Alan) (à 21.3 de lui depuis une heure) — vers (60.65 ; 68.87) : la rivière (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 3 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 4 (1 œufs d'or pièce).
- jour 3 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.7 de lui depuis une heure) — vers (45.25 ; 31.60) : la forêt de collines
- jour 3 · 12 h · 😕 Atelier de tissage est fermée : je ne peux pas livrer
- jour 3 · 13 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 3 · 16 h · 😕 2.9 h de marche pour récolter herbes
- jour 3 · 18 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 18.9 de lui depuis une heure) — vers (42.18 ; 32.75) : la rivière (infranchissable)
- jour 3 · 18 h · 🗺 Tu découvres Le camp du lac : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 3 · 23 h · 😕 5.0 h de marche pour dormir à la taverne
- jour 4 · 7 h · — matin du jour 4 : 35 œufs d'or, faim 38, fatigue 100, sac : 11 herbes
- jour 4 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 6 (5 œufs d'or pièce).
- jour 4 · 9 h · j'achète 3 poisson (L'étal de Perrine)
- jour 4 · 11 h · je livre 2 bûche à Atelier de l'outilleur (+10)
- jour 4 · 14 h · je vends 10 herbes à L'étal de Perrine (5 l'unité environ)
- jour 4 · 14 h · je vends 1 bûche à Atelier de l'outilleur (3 l'unité environ)
- jour 4 · 18 h · 😕 2.6 h de marche pour vendre herbes (L'étal de Alan)
- jour 4 · 18 h · je vends 7 herbes à L'étal de Alan (4 l'unité environ)
- jour 4 · 21 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- jour 4 · 21 h · 😕 2.2 h de marche pour dormir à la taverne
- jour 5 · 2 h · — matin du jour 5 : 80 œufs d'or, faim 37, fatigue 60, sac : 11 herbes, 1 poisson
- jour 5 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 6 (20 œufs d'or pièce).
- jour 5 · 7 h · 😕 récolter minerai de fer pour rien
- jour 5 · 9 h · j'achète 3 poisson (L'étal de Alan)
- jour 5 · 11 h · 😕 récolter minerai de fer pour rien
- jour 5 · 23 h · 😕 3.3 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 6 · 0 h · — matin du jour 6 : 67 œufs d'or, faim 45, fatigue 80, sac : 11 herbes, 1 poisson, 1 minerai
- jour 6 · 6 h · 🐞 je n'arrive pas à atteindre récolter minerai de fer (à 41.5 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- jour 6 · 8 h · 😕 2.5 h de marche pour récolter minerai de fer
- jour 6 · 9 h · 😕 récolter minerai de fer pour rien
- jour 6 · 12 h · 😕 récolter minerai de fer pour rien
- jour 6 · 23 h · 😕 2.7 h de marche pour acheter à manger (Le marché du comptoir)
- jour 6 · 23 h · 😕 Le marché du comptoir a fermé quand je suis arrivé
- jour 6 · 23 h · 😕 personne n'achète mes herbes en ce moment
- jour 7 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 6).
- jour 7 · 0 h · — matin du jour 7 : 57 œufs d'or, faim 20, fatigue 83, sac : 11 herbes, 2 minerai
- jour 7 · 2 h · 😕 2.3 h de marche pour dormir à la taverne
- jour 7 · 5 h · 😕 j'ai faim (11) et je ne trouve rien à manger (55 œufs d'or)
- jour 7 · 7 h · Tu prends la commande : 3 minerai de fer à livrer à Atelier de l'outilleur avant la fin du jour 9 (20 œufs d'or pièce).
- jour 7 · 7 h · 😕 j'ai faim (8) et je ne trouve rien à manger (55 œufs d'or)
- jour 7 · 10 h · 😕 3.2 h de marche pour récolter minerai de fer
- jour 7 · 11 h · j'achète 3 poisson (L'étal de Alan)
- jour 7 · 14 h · 😕 2.7 h de marche pour livrer Atelier de l'outilleur
- jour 7 · 14 h · je livre 3 minerai de fer à Atelier de l'outilleur (+60)
- jour 7 · 14 h · ⭐ 100 œufs d’or
- jour 7 · 16 h · 😕 Impossible : L'étal de Perrine ne m'achète pas mes herbes
- jour 7 · 16 h · j'achète 3 poisson (L'étal de Perrine)
- jour 7 · 16 h · je vends 3 herbes à L'étal de Perrine (4 l'unité environ)
- jour 7 · 20 h · 😕 2.8 h de marche pour vendre herbes (Le marché du comptoir)
- jour 7 · 20 h · 😕 Impossible : Le marché du comptoir ne m'achète pas mes herbes
- jour 8 · 0 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 8 · 8 h · — matin du jour 8 : 104 œufs d'or, faim 25, fatigue 100, sac : 16 herbes, 2 poisson
- jour 8 · 11 h · je vends 25 herbes à L'étal de Perrine (3 l'unité environ)
- jour 8 · 14 h · je vends 2 herbes à L'étal de Perrine (2 l'unité environ)
- jour 8 · 16 h · je vends 1 herbes à Le marché du comptoir (5 l'unité environ)
- jour 8 · 17 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Alan) (à 21.3 de lui depuis une heure) — vers (60.65 ; 68.87) : la rivière (infranchissable)
- jour 8 · 20 h · 😕 Impossible : acheter poisson à Le marché du comptoir
- jour 8 · 23 h · 😕 3.2 h de marche pour dormir à la taverne
- jour 9 · 6 h · — matin du jour 9 : 157 œufs d'or, faim 19, fatigue 100, sac : 14 herbes
- jour 9 · 7 h · Tu achètes la maison libre (plaines) pour 120 œufs d'or. C'est chez toi : E devant la porte pour y dormir.
- jour 9 · 8 h · ⚔ Un raid part de plaines contre le camp montagne : 6 soldats (gardes et chevaliers), pour chasser la bande.
- jour 9 · 8 h · ⭐ une maison

</details>

## garde → capitaine (île 1)

**Ressentis**

- « une épée » au jour 4, 14 h, après ~21 min de jeu.
- Je n'ai pas atteint : « garde », « sergent », « capitaine » (en 12 jours, ~75 min de jeu).
- Pendant 8 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (16 fois en 12 jours).
- Je suis resté coincé 20 fois en marchant.
- J'ai passé 62 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Herboristerie ne m'achète pas mes herbes » (2 fois) ; « Impossible : Atelier de tissage ne m'achète pas mes herbes » (1 fois) ; « Impossible : Le marché du comptoir ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.7 de lui depuis une heure) — vers (54.85 ; 12.02) : la carrière
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.19 ; 32.75) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.17 ; 32.75) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter pierre (à 23.2 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 20.6 de lui depuis une heure) — vers (45.24 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre récolter herbes (à 12.7 de lui depuis une heure) — vers (26.82 ; 63.83) : le quai (2 fois)
- je n'arrive pas à atteindre récolter herbes (à 12.6 de lui depuis une heure) — vers (26.82 ; 63.98) : la mer (infranchissable) (2 fois)
- je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.57 ; 68.37) : la rivière (infranchissable) (3 fois)
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 12.7 de lui depuis une heure) — vers (26.82 ; 63.84) : le quai
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.5 de lui depuis une heure) — vers (33.34 ; 24.33) : la roche (infranchissable)
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (45.24 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.5 de lui depuis une heure) — vers (45.24 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre récolter herbes (à 13.4 de lui depuis une heure) — vers (81.07 ; 60.37) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 6 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 6 · 14 h · j'achète 3 poisson aux herbes (L'étal de Alan)
- jour 6 · 15 h · je livre 15 herbes à Herboristerie (+15)
- jour 6 · 17 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.57 ; 68.37) : la rivière (infranchissable)
- jour 6 · 17 h · 😕 2.0 h de marche pour récolter herbes
- jour 6 · 18 h · 😕 Impossible : Herboristerie ne m'achète pas mes herbes
- jour 6 · 19 h · je vends 3 herbes à L'étal de Alan (3 l'unité environ)
- jour 7 · 3 h · — matin du jour 7 : 38 œufs d'or, faim 44, fatigue 100, sac : 1 arme, 2 plat_poisson
- jour 7 · 7 h · Tu prends la commande : 2 bûche à livrer à La forge du quai avant la fin du jour 8 (5 œufs d'or pièce).
- jour 7 · 12 h · 😕 2.5 h de marche pour livrer La forge du quai
- jour 7 · 12 h · 😕 La forge du quai est fermée : je ne peux pas livrer
- jour 7 · 13 h · je livre 2 bûche à La forge du quai (+10)
- jour 7 · 14 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 12.7 de lui depuis une heure) — vers (26.82 ; 63.84) : le quai
- jour 7 · 14 h · je vends 1 bûche à La forge du quai (5 l'unité environ)
- jour 7 · 15 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 12.7 de lui depuis une heure) — vers (26.82 ; 63.83) : le quai
- jour 7 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 12.6 de lui depuis une heure) — vers (26.82 ; 63.98) : la mer (infranchissable)
- jour 8 · 1 h · — matin du jour 8 : 46 œufs d'or, faim 38, fatigue 100, sac : 1 arme, 1 plat_poisson
- jour 8 · 7 h · 😕 rien pour moi à la louée (port) : 2 commandes, 1 annonces
- jour 8 · 9 h · je vends 8 herbes à L'étal de Alan (4 l'unité environ)
- jour 8 · 11 h · je vends 6 herbes à L'étal de Alan (4 l'unité environ)
- jour 8 · 12 h · 😕 personne n'achète mes herbes en ce moment
- jour 8 · 14 h · 😕 des bandits m'arrêtent (péage 40) : Tu paies 40 œufs d'or. Les bandits te laissent passer.
- jour 8 · 15 h · je vends 11 herbes à Atelier de tissage (4 l'unité environ)
- jour 8 · 18 h · 😕 2.9 h de marche pour récolter herbes
- jour 8 · 19 h · 🐞 je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.5 de lui depuis une heure) — vers (33.34 ; 24.33) : la roche (infranchissable)
- jour 8 · 21 h · 😕 2.2 h de marche pour acheter à manger (Atelier de tissage)
- jour 8 · 21 h · 😕 Atelier de tissage a fermé quand je suis arrivé
- jour 9 · 6 h · — matin du jour 9 : 71 œufs d'or, faim 19, fatigue 100, sac : 1 arme, 6 herbes
- jour 9 · 7 h · 😕 rien pour moi à la louée (montagnes) : 3 commandes, 1 annonces
- jour 9 · 8 h · j'achète 3 viande de mouton (Atelier de tissage)
- jour 9 · 11 h · 😕 2.9 h de marche pour récolter herbes
- jour 9 · 12 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 21.1 de lui depuis une heure) — vers (45.24 ; 31.60) : la forêt de collines
- jour 9 · 15 h · je vends 13 herbes à Atelier de tissage (4 l'unité environ)
- jour 9 · 17 h · 😕 2.9 h de marche pour récolter herbes
- jour 9 · 19 h · 🐞 je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.5 de lui depuis une heure) — vers (45.24 ; 31.60) : la forêt de collines
- jour 10 · 0 h · 😕 5.5 h de marche pour dormir à la taverne
- jour 10 · 8 h · — matin du jour 10 : 99 œufs d'or, faim 35, fatigue 100, sac : 1 arme, 18 herbes
- jour 10 · 9 h · j'achète 3 pain (Le moulin 3)
- jour 10 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 13.4 de lui depuis une heure) — vers (81.07 ; 60.37) : la rivière (infranchissable)
- jour 10 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 10 · 13 h · 😕 Impossible : Le marché du comptoir ne m'achète pas mes herbes
- jour 10 · 15 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- jour 10 · 15 h · 😕 2.1 h de marche pour récolter herbes
- jour 10 · 17 h · je vends 8 herbes à L'étal de Alan (3 l'unité environ)
- jour 10 · 18 h · je vends 10 herbes à Herboristerie (2 l'unité environ)
- jour 11 · 3 h · — matin du jour 11 : 111 œufs d'or, faim 45, fatigue 100, sac : 1 arme, 2 pain
- jour 11 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 12 (2 œufs d'or pièce).
- jour 11 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 11 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 11 · 14 h · je livre 15 herbes à Herboristerie (+30)
- jour 11 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.57 ; 68.37) : la rivière (infranchissable)
- jour 11 · 16 h · 😕 2.0 h de marche pour récolter herbes
- jour 11 · 18 h · 😕 Impossible : Herboristerie ne m'achète pas mes herbes
- jour 12 · 2 h · — matin du jour 12 : 135 œufs d'or, faim 46, fatigue 100, sac : 1 arme, 2 herbes, 1 pain
- jour 12 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 13 (2 œufs d'or pièce).
- jour 12 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 12 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 12 · 14 h · je livre 15 herbes à Herboristerie (+30)
- jour 12 · 17 h · je vends 5 herbes à Herboristerie (3 l'unité environ)
- jour 13 · 1 h · — matin du jour 13 : 167 œufs d'or, faim 47, fatigue 100, sac : 1 arme, 7 herbes

</details>

## garde → capitaine (île 2)

**Ressentis**

- « une épée » au jour 7, 17 h, après ~39 min de jeu.
- « garde » au jour 12, 8 h, après ~68 min de jeu.
- Je n'ai pas atteint : « sergent », « capitaine » (en 12 jours, ~73 min de jeu).
- Pendant 7 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (18 fois en 12 jours).
- Je suis resté coincé 13 fois en marchant.
- J'ai passé 65 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : L'étal de Alan ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière (2 fois)
- je n'arrive pas à atteindre récolter pierre (à 0.7 de lui depuis une heure) — vers (54.85 ; 12.02) : la carrière
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (45.25 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre récolter herbes (à 15.7 de lui depuis une heure) — vers (45.25 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 18.9 de lui depuis une heure) — vers (42.18 ; 32.75) : la rivière (infranchissable) (2 fois)
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- je n'arrive pas à atteindre récolter minerai de fer (à 41.5 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 6.5 de lui depuis une heure) — vers (60.65 ; 68.87) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 15.3 de lui depuis une heure) — vers (59.73 ; 16.61) : une muraille (infranchissable)
- je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (45.37 ; 31.26) : la forêt de collines
- je n'arrive pas à atteindre récolter herbes (à 15.4 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 6 · 8 h · 😕 2.5 h de marche pour récolter minerai de fer
- jour 6 · 9 h · 😕 récolter minerai de fer pour rien
- jour 6 · 12 h · 😕 récolter minerai de fer pour rien
- jour 6 · 23 h · 😕 2.7 h de marche pour acheter à manger (Le marché du comptoir)
- jour 6 · 23 h · 😕 Le marché du comptoir a fermé quand je suis arrivé
- jour 6 · 23 h · 😕 personne n'achète mes herbes en ce moment
- jour 7 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 6).
- jour 7 · 0 h · — matin du jour 7 : 57 œufs d'or, faim 20, fatigue 83, sac : 11 herbes, 2 minerai
- jour 7 · 2 h · 😕 2.3 h de marche pour dormir à la taverne
- jour 7 · 5 h · 😕 j'ai faim (11) et je ne trouve rien à manger (55 œufs d'or)
- jour 7 · 7 h · Tu prends la commande : 3 minerai de fer à livrer à Atelier de l'outilleur avant la fin du jour 9 (20 œufs d'or pièce).
- jour 7 · 7 h · 😕 j'ai faim (8) et je ne trouve rien à manger (55 œufs d'or)
- jour 7 · 10 h · 😕 3.2 h de marche pour récolter minerai de fer
- jour 7 · 11 h · j'achète 3 poisson (L'étal de Alan)
- jour 7 · 14 h · 😕 2.7 h de marche pour livrer Atelier de l'outilleur
- jour 7 · 14 h · je livre 3 minerai de fer à Atelier de l'outilleur (+60)
- jour 7 · 17 h · 😕 3.6 h de marche pour acheter épée (La forge du quai)
- jour 7 · 17 h · j'achète épée (La forge du quai)
- jour 7 · 17 h · ⭐ une épée
- jour 7 · 18 h · 🐞 je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 6.5 de lui depuis une heure) — vers (60.65 ; 68.87) : la rivière (infranchissable)
- jour 7 · 19 h · je vends 11 herbes à Herboristerie (3 l'unité environ)
- jour 8 · 1 h · 😕 4.8 h de marche pour acheter à manger (Le marché du comptoir)
- jour 8 · 1 h · 😕 Le marché du comptoir a fermé quand je suis arrivé
- jour 8 · 4 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 8 · 12 h · — matin du jour 8 : 31 œufs d'or, faim 4, fatigue 100, sac : 1 arme
- jour 8 · 12 h · 😕 j'ai faim (4) et je ne trouve rien à manger (31 œufs d'or)
- jour 8 · 14 h · 😕 des bandits m'arrêtent (péage 10) : Tu paies 10 œufs d'or. Les bandits te laissent passer.
- jour 8 · 14 h · 😕 2.0 h de marche pour récolter pierre
- jour 8 · 16 h · j'achète 3 viande de mouton (L'étal de Mahiet)
- jour 9 · 1 h · — matin du jour 9 : 10 œufs d'or, faim 45, fatigue 100, sac : 1 arme
- jour 9 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 11 (4 œufs d'or pièce).
- jour 9 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.3 de lui depuis une heure) — vers (59.73 ; 16.61) : une muraille (infranchissable)
- jour 9 · 10 h · ⚔ Godefroy de Briseserpolet (plaines) prend le chef de bande Gondebaud Péage.
- jour 9 · 10 h · 😕 2.4 h de marche pour récolter herbes
- jour 9 · 12 h · 🐞 je n'arrive pas à atteindre livrer Atelier de tissage (à 17.9 de lui depuis une heure) — vers (45.37 ; 31.26) : la forêt de collines
- jour 9 · 13 h · je livre 15 herbes à Atelier de tissage (+60)
- jour 9 · 13 h · j'achète 3 viande de mouton (Atelier de tissage)
- jour 9 · 16 h · 😕 2.9 h de marche pour récolter herbes
- jour 9 · 18 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 18.9 de lui depuis une heure) — vers (42.18 ; 32.75) : la rivière (infranchissable)
- jour 9 · 23 h · 😕 5.0 h de marche pour dormir à la taverne
- jour 10 · 7 h · — matin du jour 10 : 48 œufs d'or, faim 35, fatigue 100, sac : 9 herbes, 1 arme, 1 mouton
- jour 10 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 11 (2 œufs d'or pièce).
- jour 10 · 10 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 10 · 16 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- jour 10 · 16 h · 😕 4.0 h de marche pour récolter pierre
- jour 10 · 17 h · je vends 17 herbes à L'étal de Mahiet (3 l'unité environ)
- jour 10 · 17 h · j'achète 3 viande de mouton (L'étal de Mahiet)
- jour 11 · 0 h · — matin du jour 11 : 69 œufs d'or, faim 46, fatigue 100, sac : 2 mouton, 1 arme
- jour 11 · 7 h · 😕 rien pour moi à la louée (montagnes) : 2 commandes, 0 annonces
- jour 11 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.4 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- jour 11 · 13 h · 😕 2.1 h de marche pour vendre herbes (Atelier de tissage)
- jour 11 · 13 h · je vends 9 herbes à Atelier de tissage (5 l'unité environ)
- jour 11 · 15 h · 😕 2.4 h de marche pour récolter herbes
- jour 11 · 17 h · 😕 Impossible : L'étal de Alan ne m'achète pas mes herbes
- jour 11 · 19 h · je vends 8 herbes à Herboristerie (3 l'unité environ)
- jour 12 · 4 h · — matin du jour 12 : 100 œufs d'or, faim 40, fatigue 100, sac : 1 arme
- jour 12 · 7 h · Tu prends la garde (recrue) : le quai. Tiens E sur place pour travailler.
- jour 12 · 8 h · ⭐ garde
- jour 12 · 18 h · j'achète 3 poisson aux herbes (L'étal de Alan)
- jour 13 · 3 h · — matin du jour 13 : 80 œufs d'or, faim 31, fatigue 100, sac : 2 plat_poisson, 1 arme

</details>

## journalier → artisan en boutique → sa maison (île 1)

**Ressentis**

- « une maison » au jour 9, 8 h, après ~49 min de jeu — bien moins que les ~120 min visées.
- Je n'ai pas atteint : « une place en boutique », « une part de la caisse » (en 8 jours, ~49 min de jeu).
- Pendant 8 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (12 fois en 8 jours).
- Je suis resté coincé 9 fois en marchant.
- J'ai passé 56 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Atelier de tissage ne m'achète pas mes herbes » (1 fois) ; « Impossible : L'étal de Alan ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.7 de lui depuis une heure) — vers (54.85 ; 12.02) : la carrière
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.19 ; 32.75) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.17 ; 32.75) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter pierre (à 23.2 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 20.6 de lui depuis une heure) — vers (45.24 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.7 de lui depuis une heure) — vers (32.77 ; 70.11) : la mer (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.58 ; 68.37) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.57 ; 68.37) : la rivière (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 2 · 7 h · 😕 rien pour moi à la louée (montagnes) : 1 commandes, 1 annonces
- jour 2 · 10 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.7 de lui depuis une heure) — vers (54.85 ; 12.02) : la carrière
- jour 2 · 10 h · 😕 2.0 h de marche pour récolter pierre
- jour 2 · 13 h · 😕 3.4 h de marche pour récolter herbes
- jour 2 · 14 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.19 ; 32.75) : la forêt de collines
- jour 2 · 17 h · 😕 Impossible : Atelier de tissage ne m'achète pas mes herbes
- jour 2 · 17 h · je vends 1 herbes à L'étal de Mahiet (4 l'unité environ)
- jour 3 · 0 h · — matin du jour 3 : 1 œufs d'or, faim 48, fatigue 100, sac : 1 pain, 16 herbes
- jour 3 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 4 (4 œufs d'or pièce).
- jour 3 · 7 h · je livre 15 herbes à Atelier de tissage (+60)
- jour 3 · 7 h · je vends 1 herbes à Atelier de tissage (4 l'unité environ)
- jour 3 · 11 h · 😕 2.4 h de marche pour récolter herbes
- jour 3 · 12 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.17 ; 32.75) : la rivière (infranchissable)
- jour 3 · 13 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 23.2 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- jour 3 · 14 h · je vends 9 herbes à Atelier de tissage (4 l'unité environ)
- jour 3 · 17 h · 😕 2.9 h de marche pour récolter herbes
- jour 3 · 18 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 20.6 de lui depuis une heure) — vers (45.24 ; 31.60) : la forêt de collines
- jour 3 · 20 h · 🗺 Tu découvres Le camp du lac : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 4 · 0 h · 😕 5.8 h de marche pour dormir à la taverne
- jour 4 · 8 h · — matin du jour 4 : 89 œufs d'or, faim 36, fatigue 100, sac : 8 herbes
- jour 4 · 8 h · j'achète 3 poisson (L'étal de Perrine)
- jour 4 · 11 h · je vends 17 herbes à L'étal de Perrine (5 l'unité environ)
- jour 4 · 13 h · 😕 des bandits m'arrêtent (péage 59) : Tu paies 59 œufs d'or. Les bandits te laissent passer.
- jour 4 · 15 h · 😕 Impossible : L'étal de Alan ne m'achète pas mes herbes
- jour 4 · 19 h · 🐞 je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.7 de lui depuis une heure) — vers (32.77 ; 70.11) : la mer (infranchissable)
- jour 4 · 19 h · 😕 2.1 h de marche pour vendre herbes (Herboristerie)
- jour 5 · 2 h · — matin du jour 5 : 58 œufs d'or, faim 35, fatigue 100, sac : 20 herbes, 1 poisson, 5 herbes
- jour 5 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 7 (1 œufs d'or pièce).
- jour 5 · 8 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 5 · 9 h · j'achète 3 poisson (L'étal de Alan)
- jour 5 · 10 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 5 · 13 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 5 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 5 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.58 ; 68.37) : la rivière (infranchissable)
- jour 5 · 16 h · 😕 2.0 h de marche pour récolter herbes
- jour 5 · 17 h · je vends 1 herbes à Herboristerie (2 l'unité environ)
- jour 6 · 5 h · — matin du jour 6 : 57 œufs d'or, faim 35, fatigue 100, sac : 9 herbes, 1 poisson
- jour 6 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 7 (1 œufs d'or pièce).
- jour 6 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 6 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 6 · 13 h · j'achète 3 poisson aux herbes (L'étal de Alan)
- jour 6 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 6 · 16 h · je vends 11 herbes à Herboristerie (4 l'unité environ)
- jour 7 · 3 h · — matin du jour 7 : 85 œufs d'or, faim 45, fatigue 100, sac : 2 plat_poisson
- jour 7 · 7 h · Tu prends la commande : 1 herbes à livrer à Herboristerie avant la fin du jour 8 (4 œufs d'or pièce).
- jour 7 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 7 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 7 · 14 h · je livre 1 herbes à Herboristerie (+4)
- jour 7 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.57 ; 68.37) : la rivière (infranchissable)
- jour 7 · 16 h · 😕 2.0 h de marche pour récolter herbes
- jour 7 · 17 h · je vends 8 herbes à Herboristerie (2 l'unité environ)
- jour 8 · 3 h · — matin du jour 8 : 91 œufs d'or, faim 34, fatigue 100, sac : 1 plat_poisson
- jour 8 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 9 (1 œufs d'or pièce).
- jour 8 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 8 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 8 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 8 · 16 h · je vends 10 herbes à Herboristerie (5 l'unité environ)
- jour 9 · 1 h · — matin du jour 9 : 130 œufs d'or, faim 28, fatigue 100, sac : vide
- jour 9 · 7 h · Tu achètes la maison libre (port) pour 120 œufs d'or. C'est chez toi : E devant la porte pour y dormir.
- jour 9 · 8 h · ⭐ une maison

</details>

## journalier → artisan en boutique → sa maison (île 2)

**Ressentis**

- « une maison » au jour 9, 8 h, après ~49 min de jeu — bien moins que les ~120 min visées.
- Je n'ai pas atteint : « une place en boutique », « une part de la caisse » (en 8 jours, ~49 min de jeu).
- Pendant 8 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (13 fois en 8 jours).
- Je suis resté coincé 8 fois en marchant.
- J'ai passé 72 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : L'étal de Perrine ne m'achète pas mes herbes » (1 fois) ; « Impossible : Le marché du comptoir ne m'achète pas mes herbes » (1 fois) ; « Impossible : acheter poisson à Le marché du comptoir » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.7 de lui depuis une heure) — vers (54.85 ; 12.02) : la carrière
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (45.25 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre récolter herbes (à 15.7 de lui depuis une heure) — vers (45.25 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 18.9 de lui depuis une heure) — vers (42.18 ; 32.75) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- je n'arrive pas à atteindre récolter minerai de fer (à 41.5 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- je n'arrive pas à atteindre vendre herbes (L'étal de Alan) (à 21.3 de lui depuis une heure) — vers (60.65 ; 68.87) : la rivière (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 3 · 0 h · — matin du jour 3 : 32 œufs d'or, faim 48, fatigue 100, sac : 1 pain
- jour 3 · 7 h · Tu prends la commande : 15 herbes à livrer à Atelier de tissage avant la fin du jour 4 (1 œufs d'or pièce).
- jour 3 · 8 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.7 de lui depuis une heure) — vers (45.25 ; 31.60) : la forêt de collines
- jour 3 · 12 h · 😕 Atelier de tissage est fermée : je ne peux pas livrer
- jour 3 · 13 h · je livre 15 herbes à Atelier de tissage (+15)
- jour 3 · 16 h · 😕 2.9 h de marche pour récolter herbes
- jour 3 · 18 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 18.9 de lui depuis une heure) — vers (42.18 ; 32.75) : la rivière (infranchissable)
- jour 3 · 18 h · 🗺 Tu découvres Le camp du lac : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 3 · 23 h · 😕 5.0 h de marche pour dormir à la taverne
- jour 4 · 7 h · — matin du jour 4 : 35 œufs d'or, faim 38, fatigue 100, sac : 11 herbes
- jour 4 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 6 (5 œufs d'or pièce).
- jour 4 · 9 h · j'achète 3 poisson (L'étal de Perrine)
- jour 4 · 11 h · je livre 2 bûche à Atelier de l'outilleur (+10)
- jour 4 · 14 h · je vends 10 herbes à L'étal de Perrine (5 l'unité environ)
- jour 4 · 14 h · je vends 1 bûche à Atelier de l'outilleur (3 l'unité environ)
- jour 4 · 18 h · 😕 2.6 h de marche pour vendre herbes (L'étal de Alan)
- jour 4 · 18 h · je vends 7 herbes à L'étal de Alan (4 l'unité environ)
- jour 4 · 21 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- jour 4 · 21 h · 😕 2.2 h de marche pour dormir à la taverne
- jour 5 · 2 h · — matin du jour 5 : 80 œufs d'or, faim 37, fatigue 60, sac : 11 herbes, 1 poisson
- jour 5 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 6 (20 œufs d'or pièce).
- jour 5 · 7 h · 😕 récolter minerai de fer pour rien
- jour 5 · 9 h · j'achète 3 poisson (L'étal de Alan)
- jour 5 · 11 h · 😕 récolter minerai de fer pour rien
- jour 5 · 23 h · 😕 3.3 h de marche pour vendre herbes (L'étal de Mahiet)
- jour 6 · 0 h · — matin du jour 6 : 67 œufs d'or, faim 45, fatigue 80, sac : 11 herbes, 1 poisson, 1 minerai
- jour 6 · 6 h · 🐞 je n'arrive pas à atteindre récolter minerai de fer (à 41.5 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- jour 6 · 8 h · 😕 2.5 h de marche pour récolter minerai de fer
- jour 6 · 9 h · 😕 récolter minerai de fer pour rien
- jour 6 · 12 h · 😕 récolter minerai de fer pour rien
- jour 6 · 23 h · 😕 2.7 h de marche pour acheter à manger (Le marché du comptoir)
- jour 6 · 23 h · 😕 Le marché du comptoir a fermé quand je suis arrivé
- jour 6 · 23 h · 😕 personne n'achète mes herbes en ce moment
- jour 7 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 6).
- jour 7 · 0 h · — matin du jour 7 : 57 œufs d'or, faim 20, fatigue 83, sac : 11 herbes, 2 minerai
- jour 7 · 2 h · 😕 2.3 h de marche pour dormir à la taverne
- jour 7 · 5 h · 😕 j'ai faim (11) et je ne trouve rien à manger (55 œufs d'or)
- jour 7 · 7 h · Tu prends la commande : 3 minerai de fer à livrer à Atelier de l'outilleur avant la fin du jour 9 (20 œufs d'or pièce).
- jour 7 · 7 h · 😕 j'ai faim (8) et je ne trouve rien à manger (55 œufs d'or)
- jour 7 · 10 h · 😕 3.2 h de marche pour récolter minerai de fer
- jour 7 · 11 h · j'achète 3 poisson (L'étal de Alan)
- jour 7 · 14 h · 😕 2.7 h de marche pour livrer Atelier de l'outilleur
- jour 7 · 14 h · je livre 3 minerai de fer à Atelier de l'outilleur (+60)
- jour 7 · 16 h · 😕 Impossible : L'étal de Perrine ne m'achète pas mes herbes
- jour 7 · 16 h · j'achète 3 poisson (L'étal de Perrine)
- jour 7 · 16 h · je vends 3 herbes à L'étal de Perrine (4 l'unité environ)
- jour 7 · 20 h · 😕 2.8 h de marche pour vendre herbes (Le marché du comptoir)
- jour 7 · 20 h · 😕 Impossible : Le marché du comptoir ne m'achète pas mes herbes
- jour 8 · 0 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 8 · 8 h · — matin du jour 8 : 104 œufs d'or, faim 25, fatigue 100, sac : 16 herbes, 2 poisson
- jour 8 · 11 h · je vends 25 herbes à L'étal de Perrine (3 l'unité environ)
- jour 8 · 14 h · je vends 2 herbes à L'étal de Perrine (2 l'unité environ)
- jour 8 · 16 h · je vends 1 herbes à Le marché du comptoir (5 l'unité environ)
- jour 8 · 17 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Alan) (à 21.3 de lui depuis une heure) — vers (60.65 ; 68.87) : la rivière (infranchissable)
- jour 8 · 20 h · 😕 Impossible : acheter poisson à Le marché du comptoir
- jour 8 · 23 h · 😕 3.2 h de marche pour dormir à la taverne
- jour 9 · 6 h · — matin du jour 9 : 157 œufs d'or, faim 19, fatigue 100, sac : 14 herbes
- jour 9 · 7 h · Tu achètes la maison libre (plaines) pour 120 œufs d'or. C'est chez toi : E devant la porte pour y dormir.
- jour 9 · 8 h · ⚔ Un raid part de plaines contre le camp montagne : 6 soldats (gardes et chevaliers), pour chasser la bande.
- jour 9 · 8 h · ⭐ une maison

</details>

## journalier → marchand (son étal) (île 1)

**Ressentis**

- Je n'ai pas atteint : « une place de marchand », « une vente à l’étal », « 300 œufs d’or » (en 12 jours, ~69 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (20 fois en 12 jours).
- Je suis resté coincé 11 fois en marchant.
- J'ai été assommé 1 fois.
- J'ai passé 57 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Atelier de tissage ne m'achète pas mes herbes » (2 fois) ; « Impossible : L'étal de Alan ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.7 de lui depuis une heure) — vers (54.85 ; 12.02) : la carrière
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.19 ; 32.75) : la forêt de collines (2 fois)
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.17 ; 32.75) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter pierre (à 23.2 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 20.6 de lui depuis une heure) — vers (45.24 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.7 de lui depuis une heure) — vers (32.77 ; 70.11) : la mer (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.58 ; 68.37) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.57 ; 68.37) : la rivière (infranchissable)
- je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.6 de lui depuis une heure) — vers (32.77 ; 70.22) : le quai

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 13 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 5 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 5 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.58 ; 68.37) : la rivière (infranchissable)
- jour 5 · 16 h · 😕 2.0 h de marche pour récolter herbes
- jour 5 · 17 h · je vends 1 herbes à Herboristerie (2 l'unité environ)
- jour 6 · 5 h · — matin du jour 6 : 57 œufs d'or, faim 35, fatigue 100, sac : 9 herbes, 1 poisson
- jour 6 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 7 (1 œufs d'or pièce).
- jour 6 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 6 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 6 · 13 h · j'achète 3 poisson aux herbes (L'étal de Alan)
- jour 6 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 6 · 16 h · je vends 11 herbes à Herboristerie (4 l'unité environ)
- jour 7 · 3 h · — matin du jour 7 : 85 œufs d'or, faim 45, fatigue 100, sac : 2 plat_poisson
- jour 7 · 7 h · Tu prends la commande : 1 herbes à livrer à Herboristerie avant la fin du jour 8 (4 œufs d'or pièce).
- jour 7 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 7 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 7 · 14 h · je livre 1 herbes à Herboristerie (+4)
- jour 7 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.57 ; 68.37) : la rivière (infranchissable)
- jour 7 · 16 h · 😕 2.0 h de marche pour récolter herbes
- jour 7 · 17 h · je vends 8 herbes à Herboristerie (2 l'unité environ)
- jour 8 · 3 h · — matin du jour 8 : 91 œufs d'or, faim 34, fatigue 100, sac : 1 plat_poisson
- jour 8 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 9 (1 œufs d'or pièce).
- jour 8 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 8 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 8 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 8 · 16 h · je vends 10 herbes à Herboristerie (5 l'unité environ)
- jour 9 · 1 h · — matin du jour 9 : 130 œufs d'or, faim 28, fatigue 100, sac : vide
- jour 9 · 7 h · 😕 rien pour moi à la louée (port) : 2 commandes, 1 annonces
- jour 9 · 10 h · 😕 2.9 h de marche pour acheter à manger (Atelier de tissage)
- jour 9 · 10 h · j'achète 3 viande de mouton (Atelier de tissage)
- jour 9 · 13 h · 😕 2.9 h de marche pour récolter herbes
- jour 9 · 15 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.19 ; 32.75) : la forêt de collines
- jour 9 · 17 h · 😕 Impossible : Atelier de tissage ne m'achète pas mes herbes
- jour 9 · 21 h · 😕 3.5 h de marche pour vendre herbes (L'étal de Alan)
- jour 10 · 6 h · — matin du jour 10 : 111 œufs d'or, faim 39, fatigue 100, sac : 17 herbes
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (24 œufs d'or pièce).
- jour 10 · 8 h · 😕 récolter minerai de fer pour rien
- jour 10 · 10 h · 😕 2.8 h de marche pour acheter à manger (Atelier de tissage)
- jour 10 · 10 h · j'achète 3 viande de mouton (Atelier de tissage)
- jour 10 · 13 h · 😕 2.9 h de marche pour récolter minerai de fer
- jour 10 · 14 h · 😕 récolter minerai de fer pour rien
- jour 11 · 0 h · — matin du jour 11 : 97 œufs d'or, faim 30, fatigue 100, sac : 2 mouton, 17 herbes
- jour 11 · 6 h · 😕 récolter minerai de fer pour rien
- jour 11 · 9 h · 😕 récolter minerai de fer pour rien
- jour 11 · 18 h · 😕 récolter minerai de fer pour rien
- jour 11 · 18 h · j'achète 3 poisson (L'étal de Alan)
- jour 11 · 18 h · je vends 4 herbes à L'étal de Alan (4 l'unité environ)
- jour 11 · 19 h · je vends 5 herbes à L'étal de Alan (4 l'unité environ)
- jour 11 · 20 h · 😕 personne n'achète mes herbes en ce moment
- jour 11 · 23 h · Un monstre t'assomme. Tu reviens à toi un peu plus tard.
- jour 11 · 23 h · 😕 assommé
- jour 12 · 0 h · 😕 2.7 h de marche pour dormir à la taverne
- jour 12 · 1 h · — matin du jour 12 : 100 œufs d'or, faim 43, fatigue 62, sac : 2 poisson, 8 herbes, 2 minerai
- jour 12 · 6 h · 😕 récolter minerai de fer pour rien
- jour 12 · 10 h · 😕 récolter minerai de fer pour rien
- jour 12 · 18 h · 😕 récolter minerai de fer pour rien
- jour 12 · 20 h · 🐞 je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.6 de lui depuis une heure) — vers (32.77 ; 70.22) : le quai
- jour 12 · 20 h · 😕 2.1 h de marche pour vendre herbes (Herboristerie)
- jour 13 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 12).
- jour 13 · 1 h · — matin du jour 13 : 94 œufs d'or, faim 32, fatigue 100, sac : 8 herbes, 4 minerai

</details>

## journalier → marchand (son étal) (île 2)

**Ressentis**

- Je n'ai pas atteint : « une place de marchand », « une vente à l’étal », « 300 œufs d’or » (en 12 jours, ~72 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (18 fois en 12 jours).
- Je suis resté coincé 9 fois en marchant.
- J'ai passé 74 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : L'étal de Perrine ne m'achète pas mes herbes » (1 fois) ; « Impossible : Le marché du comptoir ne m'achète pas mes herbes » (1 fois) ; « Impossible : acheter poisson à Le marché du comptoir » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.7 de lui depuis une heure) — vers (54.85 ; 12.02) : la carrière
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (45.25 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre récolter herbes (à 15.7 de lui depuis une heure) — vers (45.25 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 18.9 de lui depuis une heure) — vers (42.18 ; 32.75) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable) (2 fois)
- je n'arrive pas à atteindre récolter minerai de fer (à 41.5 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- je n'arrive pas à atteindre vendre herbes (L'étal de Alan) (à 21.3 de lui depuis une heure) — vers (60.65 ; 68.87) : la rivière (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 6 · 12 h · 😕 récolter minerai de fer pour rien
- jour 6 · 23 h · 😕 2.7 h de marche pour acheter à manger (Le marché du comptoir)
- jour 6 · 23 h · 😕 Le marché du comptoir a fermé quand je suis arrivé
- jour 6 · 23 h · 😕 personne n'achète mes herbes en ce moment
- jour 7 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 6).
- jour 7 · 0 h · — matin du jour 7 : 57 œufs d'or, faim 20, fatigue 83, sac : 11 herbes, 2 minerai
- jour 7 · 2 h · 😕 2.3 h de marche pour dormir à la taverne
- jour 7 · 5 h · 😕 j'ai faim (11) et je ne trouve rien à manger (55 œufs d'or)
- jour 7 · 7 h · Tu prends la commande : 3 minerai de fer à livrer à Atelier de l'outilleur avant la fin du jour 9 (20 œufs d'or pièce).
- jour 7 · 7 h · 😕 j'ai faim (8) et je ne trouve rien à manger (55 œufs d'or)
- jour 7 · 10 h · 😕 3.2 h de marche pour récolter minerai de fer
- jour 7 · 11 h · j'achète 3 poisson (L'étal de Alan)
- jour 7 · 14 h · 😕 2.7 h de marche pour livrer Atelier de l'outilleur
- jour 7 · 14 h · je livre 3 minerai de fer à Atelier de l'outilleur (+60)
- jour 7 · 16 h · 😕 Impossible : L'étal de Perrine ne m'achète pas mes herbes
- jour 7 · 16 h · j'achète 3 poisson (L'étal de Perrine)
- jour 7 · 16 h · je vends 3 herbes à L'étal de Perrine (4 l'unité environ)
- jour 7 · 20 h · 😕 2.8 h de marche pour vendre herbes (Le marché du comptoir)
- jour 7 · 20 h · 😕 Impossible : Le marché du comptoir ne m'achète pas mes herbes
- jour 8 · 0 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 8 · 8 h · — matin du jour 8 : 104 œufs d'or, faim 25, fatigue 100, sac : 16 herbes, 2 poisson
- jour 8 · 11 h · je vends 25 herbes à L'étal de Perrine (3 l'unité environ)
- jour 8 · 14 h · je vends 2 herbes à L'étal de Perrine (2 l'unité environ)
- jour 8 · 16 h · je vends 1 herbes à Le marché du comptoir (5 l'unité environ)
- jour 8 · 17 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Alan) (à 21.3 de lui depuis une heure) — vers (60.65 ; 68.87) : la rivière (infranchissable)
- jour 8 · 20 h · 😕 Impossible : acheter poisson à Le marché du comptoir
- jour 8 · 23 h · 😕 3.2 h de marche pour dormir à la taverne
- jour 9 · 6 h · — matin du jour 9 : 157 œufs d'or, faim 19, fatigue 100, sac : 14 herbes
- jour 9 · 7 h · 😕 rien pour moi à la louée (plaines) : 5 commandes, 1 annonces
- jour 9 · 10 h · je vends 2 herbes à L'étal de Perrine (2 l'unité environ)
- jour 9 · 10 h · j'achète 3 poisson (L'étal de Perrine)
- jour 9 · 12 h · 😕 personne n'achète mes herbes en ce moment
- jour 9 · 15 h · 😕 3.6 h de marche pour récolter pierre
- jour 9 · 16 h · je vends 17 herbes à L'étal de Mahiet (3 l'unité environ)
- jour 9 · 20 h · 😕 3.9 h de marche pour vendre pierre (Le marché du comptoir)
- jour 9 · 20 h · je vends 1 pierre à Le marché du comptoir (6 l'unité environ)
- jour 9 · 23 h · 😕 3.2 h de marche pour dormir à la taverne
- jour 10 · 7 h · — matin du jour 10 : 169 œufs d'or, faim 22, fatigue 100, sac : 12 herbes
- jour 10 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 11 (2 œufs d'or pièce).
- jour 10 · 9 h · j'achète 3 pain (Le moulin 3)
- jour 10 · 11 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 10 · 16 h · 😕 4.1 h de marche pour vendre herbes (Atelier de tissage)
- jour 10 · 16 h · je vends 1 herbes à Atelier de tissage (2 l'unité environ)
- jour 10 · 19 h · 😕 2.8 h de marche pour vendre herbes (L'étal de Alan)
- jour 10 · 19 h · je vends 19 herbes à L'étal de Alan (5 l'unité environ)
- jour 10 · 23 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- jour 10 · 23 h · 😕 2.2 h de marche pour dormir à la taverne
- jour 11 · 3 h · — matin du jour 11 : 213 œufs d'or, faim 30, fatigue 60, sac : 2 pain
- jour 11 · 7 h · 😕 rien pour moi à la louée (port) : 4 commandes, 3 annonces
- jour 11 · 12 h · 😕 3.1 h de marche pour vendre herbes (Atelier de tissage)
- jour 11 · 13 h · je vends 9 herbes à Atelier de tissage (2 l'unité environ)
- jour 11 · 15 h · ⚔ Hugo Ferrand (plaines) prend le chef de bande Frida Rocaille.
- jour 11 · 17 h · 😕 3.3 h de marche pour vendre pierre (Le marché du comptoir)
- jour 11 · 19 h · 😕 2.0 h de marche pour vendre pierre (Atelier de l'outilleur)
- jour 11 · 19 h · je vends 1 pierre à Atelier de l'outilleur (6 l'unité environ)
- jour 12 · 2 h · — matin du jour 12 : 222 œufs d'or, faim 30, fatigue 100, sac : 1 pain
- jour 12 · 7 h · Tu prends la commande : 2 minerai de fer à livrer à Atelier de l'outilleur avant la fin du jour 14 (22 œufs d'or pièce).
- jour 12 · 10 h · 😕 3.2 h de marche pour récolter minerai de fer
- jour 12 · 10 h · 😕 récolter minerai de fer pour rien
- jour 13 · 0 h · — matin du jour 13 : 208 œufs d'or, faim 34, fatigue 100, sac : 1 minerai

</details>

## la cour : chevalier, mariage, trône (île 1)

**Ressentis**

- « une épée » au jour 4, 14 h, après ~21 min de jeu.
- « un haut fait » au jour 4, 19 h, après ~23 min de jeu.
- Je n'ai pas atteint : « le roi m’apprécie », « chevalier », « marié à la famille royale », « roi » (en 12 jours, ~78 min de jeu).
- Pendant 8 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (9 fois en 12 jours).
- J'ai dormi par terre 35 nuits sur 44.
- Je suis resté coincé 81 fois en marchant.
- J'ai passé 65 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Atelier de tissage ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.7 de lui depuis une heure) — vers (54.85 ; 12.02) : la carrière
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.19 ; 32.75) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.17 ; 32.75) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter pierre (à 23.2 de lui depuis une heure) — vers (33.13 ; 24.18) : la montagne
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 20.6 de lui depuis une heure) — vers (45.24 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre affronter Renaud (chef de bande) (à 30.5 de lui depuis une heure) — vers (26.82 ; 63.84) : le quai
- je n'arrive pas à atteindre affronter Renaud (chef de bande) (à 22.6 de lui depuis une heure) — vers (26.83 ; 63.98) : la mer (infranchissable)
- je n'arrive pas à atteindre récolter pierre (à 66.5 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 31.0 de lui depuis une heure) — vers (102.02 ; 61.52) : l'herbe (4 fois)
- je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.52) : l'herbe (7 fois)
- je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.52) : l'herbe (3 fois)
- je n'arrive pas à atteindre récolter herbes (à 31.1 de lui depuis une heure) — vers (102.02 ; 61.52) : l'herbe (2 fois)
- je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.54) : l'herbe (2 fois)
- je n'arrive pas à atteindre récolter herbes (à 31.0 de lui depuis une heure) — vers (102.02 ; 61.51) : l'herbe (2 fois)
- je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe (14 fois)
- je n'arrive pas à atteindre acheter à manger (Le moulin 3) (à 20.4 de lui depuis une heure) — vers (102.02 ; 61.52) : l'herbe
- je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.8 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe (5 fois)
- je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.8 de lui depuis une heure) — vers (102.02 ; 61.52) : l'herbe
- je n'arrive pas à atteindre acheter à manger (Le moulin 2) (à 19.6 de lui depuis une heure) — vers (102.02 ; 61.52) : l'herbe
- je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe (4 fois)
- je n'arrive pas à atteindre récolter pierre (à 66.6 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe (8 fois)
- je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.40) : l'herbe
- je n'arrive pas à atteindre acheter à manger (Le marché du comptoir) (à 48.6 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe (2 fois)
- je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.29) : l'herbe
- je n'arrive pas à atteindre récolter pierre (à 66.4 de lui depuis une heure) — vers (102.02 ; 61.40) : l'herbe
- je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.34) : l'herbe
- je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.35) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe (2 fois)
- je n'arrive pas à atteindre acheter à manger (Le moulin 2) (à 19.7 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.34) : l'herbe (2 fois)
- je n'arrive pas à atteindre acheter à manger (Le moulin 3) (à 20.4 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 10 · 7 h · 🐞 je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 10 · 9 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 10 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 10 · 10 h · je parle à Aldric (son avis sur moi : 10)
- jour 10 · 12 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.8 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe
- jour 10 · 12 h · 😕 2.0 h de marche pour acheter à manger (L'étal de Perrine)
- jour 10 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 10 · 13 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 66.4 de lui depuis une heure) — vers (102.02 ; 61.40) : l'herbe
- jour 10 · 14 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.34) : l'herbe
- jour 10 · 14 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 10 · 15 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.35) : l'herbe
- jour 10 · 20 h · 🐞 je n'arrive pas à atteindre acheter à manger (Le marché du comptoir) (à 48.6 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 10 · 20 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 10 · 21 h · 🍻 Béatrix trinque avec toi.
- jour 10 · 21 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 10 · 22 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 0 h · — matin du jour 11 : 17 œufs d'or, faim 0, fatigue 60, sac : 1 arme
- jour 11 · 0 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 11 · 1 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 2 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 11 · 4 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 5 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 11 · 6 h · 🐞 je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 11 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 10 h · 🐞 je n'arrive pas à atteindre acheter à manger (Le moulin 2) (à 19.7 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 11 · 10 h · je parle à Aldric (son avis sur moi : 10)
- jour 11 · 12 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.8 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe
- jour 11 · 12 h · 😕 2.1 h de marche pour acheter à manger (L'étal de Perrine)
- jour 11 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 11 · 13 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.34) : l'herbe
- jour 11 · 18 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 11 · 20 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 20 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 11 · 22 h · 🍻 Béatrix trinque avec toi.
- jour 11 · 23 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 1 h · — matin du jour 12 : 17 œufs d'or, faim 0, fatigue 60, sac : 1 arme
- jour 12 · 1 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 12 · 2 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 3 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 12 · 4 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 5 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 12 · 6 h · 🐞 je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 12 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 10 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 12 · 10 h · je parle à Aldric (son avis sur moi : 10)
- jour 12 · 12 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.8 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe
- jour 12 · 12 h · 😕 2.1 h de marche pour acheter à manger (L'étal de Perrine)
- jour 12 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 12 · 13 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.34) : l'herbe
- jour 12 · 18 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 12 · 20 h · 🐞 je n'arrive pas à atteindre acheter à manger (Le moulin 3) (à 20.4 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 20 h · 😕 j'ai faim (0) et je ne trouve rien à manger (17 œufs d'or)
- jour 12 · 23 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 13 · 1 h · — matin du jour 13 : 17 œufs d'or, faim 0, fatigue 60, sac : 1 arme

</details>

## la cour : chevalier, mariage, trône (île 2)

**Ressentis**

- « une épée » au jour 7, 17 h, après ~39 min de jeu.
- « un haut fait » au jour 8, 13 h, après ~44 min de jeu.
- Je n'ai pas atteint : « le roi m’apprécie », « chevalier », « marié à la famille royale », « roi » (en 12 jours, ~70 min de jeu).
- Pendant 7 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (10 fois en 12 jours).
- J'ai dormi par terre 33 nuits sur 55.
- Je suis resté coincé 42 fois en marchant.
- J'ai passé 70 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.7 de lui depuis une heure) — vers (54.85 ; 12.02) : la carrière
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.9 de lui depuis une heure) — vers (45.25 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre récolter herbes (à 15.7 de lui depuis une heure) — vers (45.25 ; 31.60) : la forêt de collines
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 18.9 de lui depuis une heure) — vers (42.18 ; 32.75) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- je n'arrive pas à atteindre récolter minerai de fer (à 41.5 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 6.5 de lui depuis une heure) — vers (60.65 ; 68.87) : la rivière (infranchissable)
- je n'arrive pas à atteindre vendre herbes (Le marché du comptoir) (à 48.6 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe
- je n'arrive pas à atteindre vendre herbes (L'étal de Perrine) (à 7.8 de lui depuis une heure) — vers (102.02 ; 61.52) : l'herbe
- je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe (4 fois)
- je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe (4 fois)
- je n'arrive pas à atteindre vendre herbes (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe (13 fois)
- je n'arrive pas à atteindre récolter herbes (à 31.1 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe (4 fois)
- je n'arrive pas à atteindre récolter herbes (à 31.0 de lui depuis une heure) — vers (102.02 ; 61.40) : l'herbe (4 fois)
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 65.5 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe (3 fois)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 10 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 10 · 10 h · je parle à Aldric (son avis sur moi : 8)
- jour 10 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 10 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 31.1 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe
- jour 10 · 12 h · 😕 2.0 h de marche pour récolter herbes
- jour 10 · 12 h · 😕 personne n'achète mes herbes en ce moment
- jour 10 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 10 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 10 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 31.0 de lui depuis une heure) — vers (102.02 ; 61.40) : l'herbe
- jour 10 · 17 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 10 · 17 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 10 · 18 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 10 · 19 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 10 · 20 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 10 · 21 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 11 · 0 h · — matin du jour 11 : 1 œufs d'or, faim 0, fatigue 60, sac : 11 herbes, 1 arme
- jour 11 · 0 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 11 · 3 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 11 · 6 h · 🐞 je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 11 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 10 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 11 · 10 h · je parle à Aldric (son avis sur moi : 10)
- jour 11 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 11 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 31.1 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe
- jour 11 · 12 h · 😕 2.0 h de marche pour récolter herbes
- jour 11 · 12 h · 😕 personne n'achète mes herbes en ce moment
- jour 11 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 11 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 11 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 31.0 de lui depuis une heure) — vers (102.02 ; 61.40) : l'herbe
- jour 11 · 17 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 17 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 11 · 18 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 19 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 11 · 20 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 21 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 0 h · — matin du jour 12 : 1 œufs d'or, faim 0, fatigue 60, sac : 11 herbes, 1 arme
- jour 12 · 0 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 3 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 6 h · 🐞 je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 10 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 65.5 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 10 h · je parle à Aldric (son avis sur moi : 10)
- jour 12 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 31.1 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe
- jour 12 · 12 h · 😕 2.0 h de marche pour récolter herbes
- jour 12 · 12 h · 😕 personne n'achète mes herbes en ce moment
- jour 12 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 31.0 de lui depuis une heure) — vers (102.02 ; 61.40) : l'herbe
- jour 12 · 17 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 17 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 18 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 19 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 12 · 20 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Perrine) (à 7.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 21 h · 😕 j'ai faim (0) et je ne trouve rien à manger (1 œufs d'or)
- jour 13 · 0 h · — matin du jour 13 : 1 œufs d'or, faim 0, fatigue 60, sac : 11 herbes, 1 arme

</details>

## voleur de poule (île 1)

**Ressentis**

- « la poule volée » au jour 2, 6 h, après ~8 min de jeu.
- « la poule vendue » au jour 3, 9 h, après ~16 min de jeu.
- J'ai souvent eu faim (2 fois en 2 jours).
- J'ai dormi par terre 3 nuits sur 4.
- Je suis resté coincé 15 fois en marchant.
- J'ai passé 78 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- je n'arrive pas à atteindre voler la poule à Morgane (à 0.5 de lui depuis une heure) — vers (19.75 ; 63.37) : un bâtiment (porte fermée pour moi), dans Le palais flottant (la reine, la cour, l'intendance, le trésor)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.58 ; 63.26) : la mer (infranchissable)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.58 ; 63.53) : la mer (infranchissable)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable) (3 fois)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 3.7 de lui depuis une heure) — vers (25.58 ; 63.54) : la mer (infranchissable)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 63.3 de lui depuis une heure) — vers (25.58 ; 63.53) : la mer (infranchissable)
- bloqué en allant dormir à la taverne : coincé à (x ; y), Royaume portuaire — vers (25.58 ; 63.53) : la mer (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 3.7 de lui depuis une heure) — vers (25.58 ; 63.53) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 1 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 3 (2 œufs d'or pièce).
- jour 1 · 7 h · — matin du jour 1 : 0 œufs d'or, faim 78, fatigue 95, sac : 2 pain
- jour 1 · 9 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 1 · 16 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- jour 1 · 16 h · 😕 4.0 h de marche pour récolter pierre
- jour 1 · 17 h · je vends 8 herbes à L'étal de Mahiet (2 l'unité environ)
- jour 2 · 5 h · 🐞 je n'arrive pas à atteindre voler la poule à Morgane (à 0.5 de lui depuis une heure) — vers (19.75 ; 63.37) : un bâtiment (porte fermée pour moi), dans Le palais flottant (la reine, la cour, l'intendance, le trésor)
- jour 2 · 5 h · 😕 6.1 h de marche pour voler la poule à Morgane
- jour 2 · 5 h · — matin du jour 2 : 10 œufs d'or, faim 41, fatigue 72, sac : 2 pain
- jour 2 · 6 h · Tu prends la poule ! Elle pondra pour toi chaque matin… mais on va la chercher. Personne ne t'a vu.
- jour 2 · 6 h · ⭐ la poule volée
- jour 2 · 8 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.58 ; 63.26) : la mer (infranchissable)
- jour 2 · 8 h · 😕 2.0 h de marche pour vendre la poule au roi Aldric
- jour 2 · 9 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.58 ; 63.53) : la mer (infranchissable)
- jour 2 · 10 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable)
- jour 2 · 11 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)
- jour 2 · 13 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable)
- jour 2 · 14 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable)
- jour 2 · 16 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.7 de lui depuis une heure) — vers (25.58 ; 63.54) : la mer (infranchissable)
- jour 2 · 21 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 63.3 de lui depuis une heure) — vers (25.58 ; 63.53) : la mer (infranchissable)
- jour 2 · 21 h · 😕 2.4 h de marche pour vendre la poule au roi Aldric
- jour 3 · 1 h · 🐞 bloqué en allant dormir à la taverne : coincé à (25.4 ; 63.5), Royaume portuaire — vers (25.58 ; 63.53) : la mer (infranchissable)
- jour 3 · 1 h · 😕 3.4 h de marche pour dormir à la taverne
- jour 3 · 4 h · — matin du jour 3 : 10 œufs d'or, faim 43, fatigue 60, sac : 1 pain, 1 poule
- jour 3 · 6 h · 🐔 La poule a pondu : +60 œufs d'or.
- jour 3 · 6 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.7 de lui depuis une heure) — vers (25.58 ; 63.53) : la mer (infranchissable)
- jour 3 · 6 h · 😕 2.5 h de marche pour dormir à la taverne
- jour 3 · 8 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable)
- jour 3 · 9 h · Tu vends la poule au roi Morgane : 273 œufs d'or.
- jour 3 · 9 h · ⭐ la poule vendue

</details>

## voleur de poule (île 2)

**Ressentis**

- « la poule volée » au jour 10, 9 h, après ~66 min de jeu.
- « la poule vendue » au jour 10, 12 h, après ~66 min de jeu.
- Pendant 9 jours d'affilée, rien n'a avancé.
- J'ai dormi par terre 14 nuits sur 15.
- Je suis resté coincé 29 fois en marchant.
- Un garde m'a arrêté 12 fois.
- J'ai été assommé 1 fois.
- J'ai passé 75 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.75) : la carrière
- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.23) : un bâtiment (porte fermée pour moi), dans La salle du trône (2 fois)
- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.23) : un bâtiment, dans La salle du trône (8 fois)
- je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.10 ; 10.09) : un bâtiment (porte fermée pour moi), dans La salle du trône
- je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône (2 fois)
- je n'arrive pas à atteindre récolter herbes (à 16.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 18.9 de lui depuis une heure) — vers (42.18 ; 32.75) : la rivière (infranchissable)
- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.18 ; 10.23) : un bâtiment (porte fermée pour moi), dans La salle du trône
- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.18 ; 10.23) : un bâtiment, dans La salle du trône (4 fois)
- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.18 ; 10.22) : un bâtiment, dans La salle du trône
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 18.9 de lui depuis une heure) — vers (42.19 ; 32.75) : la rivière (infranchissable)
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 18.9 de lui depuis une heure) — vers (42.17 ; 32.75) : la forêt de collines
- je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.25 ; 10.22) : un bâtiment (porte fermée pour moi), dans La salle du trône
- je n'arrive pas à atteindre voler la poule à Bohémond (à 0.7 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône (2 fois)
- je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.19 ; 32.75) : la forêt de collines
- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 7 · 6 h · ★ Le garde Foulque sait ce que tu as fait (un vol) : tu es recherché dans le royaume (montagnes).
- jour 7 · 7 h · 🔓 La porte cède : elle est ouverte pour un moment.
- jour 7 · 7 h · 😕 un garde me somme de me rendre : Tu te rends. On te prend tout ce que tu portais : tes affaires (au coffre des saisies de la caserne). Tu n'es plus recherché ici.
- jour 7 · 8 h · Tu crochètes la porte (Maison Fuseau)… Quelqu'un t'a entendu !
- jour 7 · 8 h · ★ Le garde Clotilde sait ce que tu as fait (un vol) : tu es recherché dans le royaume (montagnes).
- jour 7 · 8 h · 🔓 La porte cède : elle est ouverte pour un moment.
- jour 7 · 8 h · 😕 un garde me somme de me rendre : Tu te rends. On te prend tout ce que tu portais. Tu n'es plus recherché ici.
- jour 7 · 8 h · Tu crochètes la porte (Maison Martelot)… Quelqu'un t'a entendu !
- jour 7 · 8 h · ★ Le garde Manfred sait ce que tu as fait (un vol) : tu es recherché dans le royaume (montagnes).
- jour 7 · 9 h · 🔓 La porte cède : elle est ouverte pour un moment.
- jour 7 · 9 h · 😕 un garde me somme de me rendre : Tu te rends. On te prend tout ce que tu portais. Tu n'es plus recherché ici.
- jour 7 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 13 h · ⚔ Hugo Ferrand (plaines) prend le chef de bande Renaud Brisebois.
- jour 7 · 13 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 16 h · 😕 3.4 h de marche pour récolter herbes
- jour 7 · 17 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 18.9 de lui depuis une heure) — vers (42.17 ; 32.75) : la forêt de collines
- jour 7 · 17 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 0 h · 😕 7.0 h de marche pour dormir près de la taverne
- jour 8 · 5 h · — matin du jour 8 : 0 œufs d'or, faim 0, fatigue 60, sac : 2 herbes
- jour 8 · 5 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 7 h · 😕 rien pour moi à la louée (plaines) : 5 commandes, 1 annonces
- jour 8 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 12 h · je vends 4 herbes à L'étal de Perrine (5 l'unité environ)
- jour 8 · 13 h · j'achète 3 pain (Le moulin 3)
- jour 9 · 3 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.25 ; 10.22) : un bâtiment (porte fermée pour moi), dans La salle du trône
- jour 9 · 3 h · 😕 5.1 h de marche pour voler la poule à Bohémond
- jour 9 · 3 h · Tu crochètes la porte (La salle du trône)… Quelqu'un t'a entendu !
- jour 9 · 3 h · 🔓 La porte cède : elle est ouverte pour un moment.
- jour 9 · 3 h · ★ Le garde Pétronille sait ce que tu as fait (un vol) : tu es recherché dans le royaume (montagnes).
- jour 9 · 4 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 0.7 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 9 · 4 h · Tu crochètes la porte (La salle du trône)… Quelqu'un t'a entendu !
- jour 9 · 4 h · ★ Le garde Ida sait ce que tu as fait (un vol) : tu es recherché dans le royaume (montagnes).
- jour 9 · 4 h · 🔓 La porte cède : elle est ouverte pour un moment.
- jour 9 · 5 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 0.7 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 9 · 5 h · Tu crochètes la porte (La salle du trône)… Quelqu'un t'a entendu !
- jour 9 · 6 h · 🔓 La porte cède : elle est ouverte pour un moment.
- jour 9 · 6 h · — matin du jour 9 : 0 œufs d'or, faim 51, fatigue 1, sac : 1 pain
- jour 9 · 7 h · ★ Le garde Jordane sait ce que tu as fait (un vol) : tu es recherché dans le royaume (montagnes).
- jour 9 · 7 h · Tu te réveilles en sursaut !
- jour 9 · 7 h · 😕 un garde me somme de me rendre : Tu te rends. On te prend tout ce que tu portais : tes affaires (au coffre des saisies de la caserne). Tu n'es plus recherché ici.
- jour 9 · 15 h · 😕 3.1 h de marche pour récolter herbes
- jour 9 · 16 h · 🐞 je n'arrive pas à atteindre vendre herbes (L'étal de Mahiet) (à 19.2 de lui depuis une heure) — vers (42.19 ; 32.75) : la forêt de collines
- jour 9 · 21 h · 😕 5.1 h de marche pour dormir près de la taverne
- jour 10 · 2 h · — matin du jour 10 : 0 œufs d'or, faim 18, fatigue 60, sac : 6 herbes
- jour 10 · 7 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 10 · 7 h · 😕 5.0 h de marche pour voler la poule à Bohémond
- jour 10 · 8 h · Tu crochètes la porte (Maison Martelot)… Quelqu'un t'a entendu !
- jour 10 · 8 h · ★ Le garde Clotilde sait ce que tu as fait (un vol) : tu es recherché dans le royaume (montagnes).
- jour 10 · 8 h · 🔓 La porte cède : elle est ouverte pour un moment.
- jour 10 · 8 h · 😕 un garde me somme de me rendre : Tu te rends. On te prend tout ce que tu portais : tes affaires (au coffre des saisies de la caserne). Tu n'es plus recherché ici.
- jour 10 · 8 h · Tu crochètes la porte (Maison Fuseau)… Quelqu'un t'a entendu !
- jour 10 · 8 h · ★ Le garde Clotilde sait ce que tu as fait (un vol) : tu es recherché dans le royaume (montagnes).
- jour 10 · 8 h · 🔓 La porte cède : elle est ouverte pour un moment.
- jour 10 · 9 h · Tu prends la poule ! Elle pondra pour toi chaque matin… mais on va la chercher. On t'a vu !
- jour 10 · 9 h · ⭐ la poule volée
- jour 10 · 9 h · 😕 j'ai faim (6) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 12 h · ★ Le garde Jordane sait ce que tu as fait (un vol) : tu es recherché dans le royaume (montagnes).
- jour 10 · 12 h · 😕 j'ai faim (1) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 12 h · Tu vends la poule au roi Bohémond : 60 œufs d'or.
- jour 10 · 12 h · ⭐ la poule vendue

</details>