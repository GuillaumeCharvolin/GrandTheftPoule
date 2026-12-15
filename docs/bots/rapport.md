# Les joueurs automatiques : le rapport

> Chaque route jouée sur plusieurs îles (au plus 12 jours de jeu), avec les mêmes gestes qu'un joueur. Les « ressentis » sont tirés de ce qui leur est arrivé ; les bugs, de ce qui ne devrait pas arriver.

## En bref

| Route | Île | Étapes atteintes | Temps de jeu | Bugs |
|---|---|---|---|---|
| journalier → sa maison | 1 | 2/4 | ~33 min (12 j) | 5 |
| journalier → sa maison | 2 | 3/4 ✅ | ~27 min (9 j) | 3 |
| garde → capitaine | 1 | 2/4 | ~37 min (12 j) | 19 |
| garde → capitaine | 2 | 2/4 | ~19 min (12 j) | 1 |
| journalier → artisan en boutique → sa maison | 1 | 0/3 | ~33 min (12 j) | 5 |
| journalier → artisan en boutique → sa maison | 2 | 1/3 ✅ | ~27 min (9 j) | 3 |
| journalier → marchand (son étal) | 1 | 0/3 | ~33 min (12 j) | 5 |
| journalier → marchand (son étal) | 2 | 0/3 | ~35 min (12 j) | 6 |
| la cour : chevalier, mariage, trône | 1 | 1/6 | ~33 min (12 j) | 5 |
| la cour : chevalier, mariage, trône | 2 | 2/6 | ~35 min (12 j) | 29 |
| voleur de poule | 1 | 2/2 ✅ | ~14 min (2 j) | 18 |
| voleur de poule | 2 | 0/2 ✅ | ~45 min (8 j) | 88 |

## journalier → sa maison (île 1)

**Ressentis**

- « 20 œufs d’or » au jour 1, 18 h, après ~2 min de jeu.
- « une commande livrée » au jour 3, 16 h, après ~8 min de jeu.
- Je n'ai pas atteint : « 100 œufs d’or », « une maison » (en 12 jours, ~33 min de jeu).
- Pendant 10 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (17 fois en 12 jours).
- Je suis resté coincé 3 fois en marchant.
- J'ai passé 94 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Herboristerie ne prend pas ma livraison (caisse : N) » (10 fois) ; « Impossible : L'étal de Alan ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre livrer La forge du quai (à 32.5 de lui depuis une heure) — vers (58.62 ; 66.55) : le bois
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- une décision qui ne fait rien (le joueur automatique tourne sur place, à 14 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- une décision qui ne fait rien (le joueur automatique tourne sur place, à 15 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.58 ; 68.37) : la rivière (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 15 h · je vends 3 herbes à L'étal de Alan (2 l'unité environ)
- jour 6 · 6 h · 😕 dormi 13.7 h d'affilée (jusqu'à 6 h)
- jour 6 · 6 h · — matin du jour 6 : 38 œufs d'or, faim 17, fatigue 100, sac : 2 poisson
- jour 6 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 7 (1 œufs d'or pièce).
- jour 6 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 6 · 10 h · j'achète 3 poisson (L'étal de Alan)
- jour 6 · 14 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 6 · 17 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 6 · 18 h · Tu t'arrêtes de travailler : +2 🌿 herbes.
- jour 6 · 23 h · 😕 4.6 h de marche pour dormir à la taverne
- jour 7 · 6 h · — matin du jour 7 : 27 œufs d'or, faim 35, fatigue 100, sac : 16 herbes, 1 poisson
- jour 7 · 10 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 7 · 10 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 7 · 13 h · j'achète 3 poisson (L'étal de Alan)
- jour 7 · 14 h · je livre 13 herbes à Herboristerie (+13)
- jour 7 · 14 h · 😕 Impossible : Herboristerie ne prend pas ma livraison (caisse : 0)
- jour 7 · 14 h · 🐞 une décision qui ne fait rien (le joueur automatique tourne sur place, à 14 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- jour 7 · 15 h · 😕 Impossible : Herboristerie ne prend pas ma livraison (caisse : 0)
- jour 7 · 15 h · 🐞 une décision qui ne fait rien (le joueur automatique tourne sur place, à 15 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- jour 7 · 16 h · je livre 2 herbes à Herboristerie (+2)
- jour 7 · 16 h · je vends 1 herbes à Herboristerie (2 l'unité environ)
- jour 8 · 6 h · — matin du jour 8 : 32 œufs d'or, faim 27, fatigue 100, sac : 2 poisson
- jour 8 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 9 (1 œufs d'or pièce).
- jour 8 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 8 · 13 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 16 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 16 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 8 · 19 h · Tu t'arrêtes de travailler : +2 🌿 herbes.
- jour 8 · 23 h · 😕 4.0 h de marche pour dormir à la taverne
- jour 9 · 6 h · — matin du jour 9 : 15 œufs d'or, faim 46, fatigue 100, sac : 16 herbes, 2 plat_poisson
- jour 9 · 9 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 9 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 9 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 9 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 9 · 18 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 9 · 19 h · je vends 6 herbes à Herboristerie (5 l'unité environ)
- jour 10 · 6 h · — matin du jour 10 : 46 œufs d'or, faim 37, fatigue 100, sac : 1 plat_poisson
- jour 10 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 11 (4 œufs d'or pièce).
- jour 10 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 10 · 13 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 10 · 16 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 10 · 18 h · Tu t'arrêtes de travailler : +3 🌿 herbes.
- jour 10 · 23 h · 😕 4.0 h de marche pour dormir à la taverne
- jour 11 · 6 h · — matin du jour 11 : 44 œufs d'or, faim 26, fatigue 100, sac : 17 herbes
- jour 11 · 9 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 11 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 11 · 11 h · j'achète 2 poisson aux herbes (L'étal de Alan)
- jour 11 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 11 · 15 h · je livre 15 herbes à Herboristerie (+60)
- jour 11 · 17 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.58 ; 68.37) : la rivière (infranchissable)
- jour 11 · 17 h · 😕 2.0 h de marche pour récolter herbes
- jour 11 · 17 h · je vends 2 herbes à L'étal de Alan (5 l'unité environ)
- jour 12 · 6 h · — matin du jour 12 : 86 œufs d'or, faim 47, fatigue 100, sac : vide
- jour 12 · 7 h · 😕 rien pour moi à la louée (port) : 1 commandes, 0 annonces
- jour 12 · 11 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 12 · 11 h · je vends 4 herbes à L'étal de Alan (5 l'unité environ)
- jour 12 · 13 h · 😕 des bandits m'arrêtent (péage 49) : Tu paies 49 œufs d'or. Les bandits te laissent passer.
- jour 12 · 19 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 12 · 23 h · 😕 4.1 h de marche pour vendre pierre (Atelier de l'outilleur)
- jour 13 · 7 h · — matin du jour 13 : 47 œufs d'or, faim 4, fatigue 100, sac : 1 pierre

</details>

## journalier → sa maison (île 2)

**Ressentis**

- « 20 œufs d’or » au jour 1, 18 h, après ~2 min de jeu.
- « une commande livrée » au jour 5, 9 h, après ~12 min de jeu.
- « une maison » au jour 10, 7 h, après ~27 min de jeu — bien moins que les ~120 min visées.
- Je n'ai pas atteint : « 100 œufs d’or » (en 9 jours, ~27 min de jeu).
- Pendant 5 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (11 fois en 9 jours).
- Je suis resté coincé 3 fois en marchant.
- J'ai passé 95 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : L'étal de Perrine ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.15) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 2 · 7 h · 😕 rien pour moi à la louée (plaines) : 2 commandes, 2 annonces
- jour 2 · 8 h · j'achète 3 pain (Taverne « Au Chausson joyeux »)
- jour 2 · 12 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 2 · 17 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 2 · 18 h · je vends 10 herbes à L'étal de Perrine (4 l'unité environ)
- jour 3 · 6 h · — matin du jour 3 : 41 œufs d'or, faim 42, fatigue 100, sac : 2 pain
- jour 3 · 7 h · 😕 rien pour moi à la louée (plaines) : 0 commandes, 2 annonces
- jour 3 · 12 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 3 · 17 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 3 · 18 h · je vends 6 herbes à L'étal de Alan (4 l'unité environ)
- jour 3 · 19 h · je vends 4 herbes à Herboristerie (4 l'unité environ)
- jour 4 · 6 h · — matin du jour 4 : 69 œufs d'or, faim 42, fatigue 100, sac : 1 pain
- jour 4 · 7 h · Tu prends la commande : 2 bûche à livrer à La forge du quai avant la fin du jour 5 (5 œufs d'or pièce).
- jour 4 · 9 h · 😕 2.4 h de marche pour récolter bûche
- jour 4 · 14 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 4 · 19 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 4 · 22 h · 😕 3.7 h de marche pour dormir à la taverne
- jour 5 · 6 h · — matin du jour 5 : 67 œufs d'or, faim 42, fatigue 100, sac : 2 buche
- jour 5 · 9 h · 😕 3.5 h de marche pour livrer La forge du quai
- jour 5 · 9 h · je livre 2 bûche à La forge du quai (+10)
- jour 5 · 9 h · ⭐ une commande livrée
- jour 5 · 10 h · j'achète 3 poisson (L'étal de Alan)
- jour 5 · 13 h · Tu t'arrêtes de travailler : +3 🌿 herbes.
- jour 5 · 15 h · 😕 2.5 h de marche pour vendre herbes (Le marché du comptoir)
- jour 5 · 15 h · je vends 3 herbes à Le marché du comptoir (5 l'unité environ)
- jour 5 · 17 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- jour 5 · 17 h · 😕 2.1 h de marche pour récolter herbes
- jour 5 · 22 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- jour 6 · 3 h · 😕 4.6 h de marche pour dormir près de la taverne
- jour 6 · 7 h · Tu as dormi par terre : tu te reposes mal.
- jour 6 · 7 h · — matin du jour 6 : 77 œufs d'or, faim 29, fatigue 60, sac : 1 poisson
- jour 6 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 7 (2 œufs d'or pièce).
- jour 6 · 13 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 6 · 13 h · j'achète 3 pain (Le moulin 3)
- jour 7 · 6 h · 😕 dormi 15.6 h d'affilée (jusqu'à 6 h)
- jour 7 · 6 h · — matin du jour 7 : 63 œufs d'or, faim 47, fatigue 100, sac : 1 buche, 2 pain
- jour 7 · 10 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 10 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 7 · 15 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 7 · 16 h · 😕 Impossible : L'étal de Perrine ne m'achète pas mes herbes
- jour 7 · 18 h · 😕 2.0 h de marche pour vendre herbes (Le marché du comptoir)
- jour 7 · 18 h · je vends 5 herbes à Le marché du comptoir (3 l'unité environ)
- jour 7 · 23 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 8 · 6 h · — matin du jour 8 : 75 œufs d'or, faim 46, fatigue 100, sac : 1 pain
- jour 8 · 7 h · 😕 rien pour moi à la louée (plaines) : 1 commandes, 1 annonces
- jour 8 · 12 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 17 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 18 h · je vends 10 herbes à L'étal de Alan (2 l'unité environ)
- jour 8 · 22 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.15) : la mer (infranchissable)
- jour 8 · 22 h · 😕 2.2 h de marche pour dormir à la taverne
- jour 9 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 9 · 6 h · — matin du jour 9 : 85 œufs d'or, faim 47, fatigue 60, sac : vide
- jour 9 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 10 (1 œufs d'or pièce).
- jour 9 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 14 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 10 · 6 h · 😕 dormi 13.7 h d'affilée (jusqu'à 6 h)
- jour 10 · 6 h · — matin du jour 10 : 68 œufs d'or, faim 37, fatigue 100, sac : 8 herbes, 2 plat_poisson
- jour 10 · 7 h · Tu achètes la maison libre (port) pour 60 œufs d'or. C'est chez toi : E devant la porte pour y dormir.
- jour 10 · 7 h · ⭐ une maison

</details>

## garde → capitaine (île 1)

**Ressentis**

- « garde » au jour 11, 7 h, après ~25 min de jeu.
- « une épée » au jour 11, 7 h, après ~26 min de jeu.
- Je n'ai pas atteint : « sergent », « capitaine » (en 12 jours, ~37 min de jeu).
- Pendant 10 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (15 fois en 12 jours).
- Je suis resté coincé 17 fois en marchant.
- J'ai passé 80 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Herboristerie ne prend pas ma livraison (caisse : N) » (10 fois) ; « Impossible : L'étal de Alan ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre livrer La forge du quai (à 32.5 de lui depuis une heure) — vers (58.62 ; 66.55) : le bois
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- une décision qui ne fait rien (le joueur automatique tourne sur place, à 14 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- une décision qui ne fait rien (le joueur automatique tourne sur place, à 15 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- je n'arrive pas à atteindre acheter à manger (Le moulin 1) (à 25.2 de lui depuis une heure) — vers (99.31 ; 64.39) : l'herbe
- je n'arrive pas à atteindre à mon poste (une porte) (à 4.6 de lui depuis une heure) — vers (99.30 ; 64.39) : l'herbe (3 fois)
- je n'arrive pas à atteindre acheter à manger (Le moulin 3) (à 18.4 de lui depuis une heure) — vers (99.30 ; 64.39) : l'herbe (2 fois)
- je n'arrive pas à atteindre à mon poste (une porte) (à 4.6 de lui depuis une heure) — vers (99.31 ; 64.39) : l'herbe
- je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 6.5 de lui depuis une heure) — vers (99.31 ; 64.39) : l'herbe
- je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 6.5 de lui depuis une heure) — vers (99.30 ; 64.39) : l'herbe
- je n'arrive pas à atteindre acheter à manger (Le moulin 1) (à 25.2 de lui depuis une heure) — vers (99.30 ; 64.39) : l'herbe
- je n'arrive pas à atteindre acheter à manger (Le moulin 3) (à 18.5 de lui depuis une heure) — vers (99.31 ; 64.40) : l'herbe
- bloqué en allant à mon poste (la ronde) : coincé à (x ; y), Royaume des plaines — vers (99.30 ; 64.41) : l'herbe (2 fois)
- bloqué en allant acheter à manger (Le moulin 1) : coincé à (x ; y), Royaume des plaines — vers (99.30 ; 64.41) : l'herbe
- bloqué en allant acheter à manger (Le moulin 1) : coincé à (x ; y), Royaume des plaines — vers (99.31 ; 64.40) : l'herbe

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 8 · 16 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 16 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 8 · 19 h · Tu t'arrêtes de travailler : +2 🌿 herbes.
- jour 8 · 23 h · 😕 4.0 h de marche pour dormir à la taverne
- jour 9 · 6 h · — matin du jour 9 : 15 œufs d'or, faim 46, fatigue 100, sac : 16 herbes, 2 plat_poisson
- jour 9 · 9 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 9 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 9 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 9 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 9 · 18 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 9 · 19 h · je vends 6 herbes à Herboristerie (5 l'unité environ)
- jour 10 · 6 h · — matin du jour 10 : 46 œufs d'or, faim 37, fatigue 100, sac : 1 plat_poisson
- jour 10 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 11 (4 œufs d'or pièce).
- jour 10 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 10 · 13 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 10 · 16 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 10 · 18 h · Tu t'arrêtes de travailler : +3 🌿 herbes.
- jour 10 · 23 h · 😕 4.0 h de marche pour dormir à la taverne
- jour 11 · 6 h · — matin du jour 11 : 44 œufs d'or, faim 26, fatigue 100, sac : 17 herbes
- jour 11 · 7 h · Va prendre ton épée à l’armurerie de la caserne (au fond). Tu prends la garde (recrue) : une porte. Tiens E sur place pour travailler.
- jour 11 · 7 h · ⭐ garde
- jour 11 · 7 h · Tu prends 1 épée (l'armurerie (Caserne et cachot (dans la cour))).
- jour 11 · 7 h · ⭐ une épée
- jour 11 · 9 h · 🐞 je n'arrive pas à atteindre acheter à manger (Le moulin 1) (à 25.2 de lui depuis une heure) — vers (99.31 ; 64.39) : l'herbe
- jour 11 · 9 h · 😕 2.0 h de marche pour acheter à manger (Le moulin 1)
- jour 11 · 10 h · 🐞 je n'arrive pas à atteindre à mon poste (une porte) (à 4.6 de lui depuis une heure) — vers (99.30 ; 64.39) : l'herbe
- jour 11 · 11 h · 🐞 je n'arrive pas à atteindre acheter à manger (Le moulin 3) (à 18.4 de lui depuis une heure) — vers (99.30 ; 64.39) : l'herbe
- jour 11 · 13 h · 🐞 je n'arrive pas à atteindre à mon poste (une porte) (à 4.6 de lui depuis une heure) — vers (99.30 ; 64.39) : l'herbe
- jour 11 · 14 h · 🐞 je n'arrive pas à atteindre acheter à manger (Le moulin 3) (à 18.4 de lui depuis une heure) — vers (99.30 ; 64.39) : l'herbe
- jour 11 · 14 h · 😕 j'ai faim (13) et je ne trouve rien à manger (44 œufs d'or)
- jour 11 · 15 h · 🐞 je n'arrive pas à atteindre à mon poste (une porte) (à 4.6 de lui depuis une heure) — vers (99.31 ; 64.39) : l'herbe
- jour 11 · 16 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 6.5 de lui depuis une heure) — vers (99.31 ; 64.39) : l'herbe
- jour 11 · 16 h · 😕 j'ai faim (10) et je ne trouve rien à manger (44 œufs d'or)
- jour 11 · 17 h · 🐞 je n'arrive pas à atteindre à mon poste (une porte) (à 4.6 de lui depuis une heure) — vers (99.30 ; 64.39) : l'herbe
- jour 11 · 18 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Perrine) (à 6.5 de lui depuis une heure) — vers (99.30 ; 64.39) : l'herbe
- jour 11 · 18 h · 😕 j'ai faim (7) et je ne trouve rien à manger (44 œufs d'or)
- jour 11 · 20 h · 🐞 je n'arrive pas à atteindre acheter à manger (Le moulin 1) (à 25.2 de lui depuis une heure) — vers (99.30 ; 64.39) : l'herbe
- jour 11 · 20 h · 😕 j'ai faim (3) et je ne trouve rien à manger (44 œufs d'or)
- jour 11 · 21 h · 😕 j'ai faim (2) et je ne trouve rien à manger (44 œufs d'or)
- jour 12 · 2 h · Commande ratée : 15 herbes pour Herboristerie (pas livrée avant la fin du jour 11).
- jour 12 · 6 h · Tu montes en grade : garde (garde, plaines) — le seul candidat.
- jour 12 · 6 h · — matin du jour 12 : 44 œufs d'or, faim 0, fatigue 100, sac : 17 herbes, 1 arme
- jour 12 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (44 œufs d'or)
- jour 12 · 6 h · 😕 personne n'achète mes herbes en ce moment
- jour 12 · 7 h · 😕 j'ai faim (0) et je ne trouve rien à manger (44 œufs d'or)
- jour 12 · 7 h · 😕 personne n'achète mes herbes en ce moment
- jour 12 · 10 h · 🐞 je n'arrive pas à atteindre acheter à manger (Le moulin 3) (à 18.5 de lui depuis une heure) — vers (99.31 ; 64.40) : l'herbe
- jour 12 · 10 h · 😕 2.5 h de marche pour acheter à manger (Le moulin 3)
- jour 12 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (44 œufs d'or)
- jour 12 · 13 h · 🐞 bloqué en allant à mon poste (la ronde) : coincé à (99.4 ; 64.5), Royaume des plaines — vers (99.30 ; 64.41) : l'herbe
- jour 12 · 13 h · 😕 3.4 h de marche pour à mon poste (la ronde)
- jour 12 · 16 h · 🐞 bloqué en allant acheter à manger (Le moulin 1) : coincé à (99.4 ; 64.5), Royaume des plaines — vers (99.30 ; 64.41) : l'herbe
- jour 12 · 16 h · 😕 2.9 h de marche pour acheter à manger (Le moulin 1)
- jour 12 · 16 h · 😕 j'ai faim (0) et je ne trouve rien à manger (44 œufs d'or)
- jour 12 · 19 h · 🐞 bloqué en allant à mon poste (la ronde) : coincé à (99.4 ; 64.5), Royaume des plaines — vers (99.30 ; 64.41) : l'herbe
- jour 12 · 19 h · 😕 2.9 h de marche pour à mon poste (la ronde)
- jour 12 · 22 h · 🐞 bloqué en allant acheter à manger (Le moulin 1) : coincé à (99.4 ; 64.5), Royaume des plaines — vers (99.31 ; 64.40) : l'herbe
- jour 12 · 22 h · 😕 2.9 h de marche pour acheter à manger (Le moulin 1)
- jour 12 · 22 h · 😕 j'ai faim (0) et je ne trouve rien à manger (44 œufs d'or)
- jour 13 · 6 h · — matin du jour 13 : 44 œufs d'or, faim 0, fatigue 100, sac : 17 herbes, 1 arme

</details>

## garde → capitaine (île 2)

**Ressentis**

- « une épée » au jour 5, 18 h, après ~15 min de jeu.
- « garde » au jour 11, 8 h, après ~17 min de jeu.
- Je n'ai pas atteint : « sergent », « capitaine » (en 12 jours, ~19 min de jeu).
- Pendant 6 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (9 fois en 12 jours).
- J'ai dormi par terre 8 nuits sur 15.
- Je suis resté coincé 1 fois en marchant.
- J'ai passé 91 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre dormir chez moi (à 10.7 de lui depuis une heure) — vers (37.03 ; 57.91) : l'herbe

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 9 · 9 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 10 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 11 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 11 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 12 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 13 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 15 h · Tu as dormi par terre : tu te reposes mal.
- jour 9 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 15 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 16 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 16 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 17 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 17 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 21 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 10 · 6 h · — matin du jour 10 : 0 œufs d'or, faim 0, fatigue 60, sac : 1 arme
- jour 10 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 7 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 7 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 8 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 9 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 10 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 11 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 11 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 12 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 13 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 15 h · Tu as dormi par terre : tu te reposes mal.
- jour 10 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 15 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 16 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 16 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 17 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 17 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 21 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 2 h · Commande ratée : 1 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 10).
- jour 11 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 11 · 6 h · — matin du jour 11 : 0 œufs d'or, faim 0, fatigue 60, sac : 1 arme
- jour 11 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 7 h · Tu prends la garde (recrue) : le quai. Tiens E sur place pour travailler.
- jour 11 · 8 h · ⭐ garde
- jour 11 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 6 h · Tu montes en grade : garde (garde, port) — le seul candidat.
- jour 12 · 6 h · 😕 dormi 11.0 h d'affilée (jusqu'à 6 h)
- jour 12 · 6 h · — matin du jour 12 : 0 œufs d'or, faim 0, fatigue 100, sac : 1 arme
- jour 12 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 21 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 22 h · 🐞 je n'arrive pas à atteindre dormir chez moi (à 10.7 de lui depuis une heure) — vers (37.03 ; 57.91) : l'herbe
- jour 13 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 13 · 6 h · — matin du jour 13 : 0 œufs d'or, faim 0, fatigue 60, sac : 1 arme

</details>

## journalier → artisan en boutique → sa maison (île 1)

**Ressentis**

- Je n'ai pas atteint : « une place en boutique », « une part de la caisse », « une maison » (en 12 jours, ~33 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (17 fois en 12 jours).
- Je suis resté coincé 3 fois en marchant.
- J'ai passé 94 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Herboristerie ne prend pas ma livraison (caisse : N) » (10 fois) ; « Impossible : L'étal de Alan ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre livrer La forge du quai (à 32.5 de lui depuis une heure) — vers (58.62 ; 66.55) : le bois
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- une décision qui ne fait rien (le joueur automatique tourne sur place, à 14 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- une décision qui ne fait rien (le joueur automatique tourne sur place, à 15 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.58 ; 68.37) : la rivière (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 15 h · je vends 3 herbes à L'étal de Alan (2 l'unité environ)
- jour 6 · 6 h · 😕 dormi 13.7 h d'affilée (jusqu'à 6 h)
- jour 6 · 6 h · — matin du jour 6 : 38 œufs d'or, faim 17, fatigue 100, sac : 2 poisson
- jour 6 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 7 (1 œufs d'or pièce).
- jour 6 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 6 · 10 h · j'achète 3 poisson (L'étal de Alan)
- jour 6 · 14 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 6 · 17 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 6 · 18 h · Tu t'arrêtes de travailler : +2 🌿 herbes.
- jour 6 · 23 h · 😕 4.6 h de marche pour dormir à la taverne
- jour 7 · 6 h · — matin du jour 7 : 27 œufs d'or, faim 35, fatigue 100, sac : 16 herbes, 1 poisson
- jour 7 · 10 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 7 · 10 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 7 · 13 h · j'achète 3 poisson (L'étal de Alan)
- jour 7 · 14 h · je livre 13 herbes à Herboristerie (+13)
- jour 7 · 14 h · 😕 Impossible : Herboristerie ne prend pas ma livraison (caisse : 0)
- jour 7 · 14 h · 🐞 une décision qui ne fait rien (le joueur automatique tourne sur place, à 14 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- jour 7 · 15 h · 😕 Impossible : Herboristerie ne prend pas ma livraison (caisse : 0)
- jour 7 · 15 h · 🐞 une décision qui ne fait rien (le joueur automatique tourne sur place, à 15 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- jour 7 · 16 h · je livre 2 herbes à Herboristerie (+2)
- jour 7 · 16 h · je vends 1 herbes à Herboristerie (2 l'unité environ)
- jour 8 · 6 h · — matin du jour 8 : 32 œufs d'or, faim 27, fatigue 100, sac : 2 poisson
- jour 8 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 9 (1 œufs d'or pièce).
- jour 8 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 8 · 13 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 16 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 16 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 8 · 19 h · Tu t'arrêtes de travailler : +2 🌿 herbes.
- jour 8 · 23 h · 😕 4.0 h de marche pour dormir à la taverne
- jour 9 · 6 h · — matin du jour 9 : 15 œufs d'or, faim 46, fatigue 100, sac : 16 herbes, 2 plat_poisson
- jour 9 · 9 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 9 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 9 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 9 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 9 · 18 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 9 · 19 h · je vends 6 herbes à Herboristerie (5 l'unité environ)
- jour 10 · 6 h · — matin du jour 10 : 46 œufs d'or, faim 37, fatigue 100, sac : 1 plat_poisson
- jour 10 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 11 (4 œufs d'or pièce).
- jour 10 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 10 · 13 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 10 · 16 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 10 · 18 h · Tu t'arrêtes de travailler : +3 🌿 herbes.
- jour 10 · 23 h · 😕 4.0 h de marche pour dormir à la taverne
- jour 11 · 6 h · — matin du jour 11 : 44 œufs d'or, faim 26, fatigue 100, sac : 17 herbes
- jour 11 · 9 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 11 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 11 · 11 h · j'achète 2 poisson aux herbes (L'étal de Alan)
- jour 11 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 11 · 15 h · je livre 15 herbes à Herboristerie (+60)
- jour 11 · 17 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.58 ; 68.37) : la rivière (infranchissable)
- jour 11 · 17 h · 😕 2.0 h de marche pour récolter herbes
- jour 11 · 17 h · je vends 2 herbes à L'étal de Alan (5 l'unité environ)
- jour 12 · 6 h · — matin du jour 12 : 86 œufs d'or, faim 47, fatigue 100, sac : vide
- jour 12 · 7 h · 😕 rien pour moi à la louée (port) : 1 commandes, 0 annonces
- jour 12 · 11 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 12 · 11 h · je vends 4 herbes à L'étal de Alan (5 l'unité environ)
- jour 12 · 13 h · 😕 des bandits m'arrêtent (péage 49) : Tu paies 49 œufs d'or. Les bandits te laissent passer.
- jour 12 · 19 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 12 · 23 h · 😕 4.1 h de marche pour vendre pierre (Atelier de l'outilleur)
- jour 13 · 7 h · — matin du jour 13 : 47 œufs d'or, faim 4, fatigue 100, sac : 1 pierre

</details>

## journalier → artisan en boutique → sa maison (île 2)

**Ressentis**

- « une maison » au jour 10, 7 h, après ~27 min de jeu — bien moins que les ~120 min visées.
- Je n'ai pas atteint : « une place en boutique », « une part de la caisse » (en 9 jours, ~27 min de jeu).
- Pendant 9 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (11 fois en 9 jours).
- Je suis resté coincé 3 fois en marchant.
- J'ai passé 95 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : L'étal de Perrine ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.15) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 2 · 6 h · — matin du jour 2 : 25 œufs d'or, faim 42, fatigue 100, sac : vide
- jour 2 · 7 h · 😕 rien pour moi à la louée (plaines) : 2 commandes, 2 annonces
- jour 2 · 8 h · j'achète 3 pain (Taverne « Au Chausson joyeux »)
- jour 2 · 12 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 2 · 17 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 2 · 18 h · je vends 10 herbes à L'étal de Perrine (4 l'unité environ)
- jour 3 · 6 h · — matin du jour 3 : 41 œufs d'or, faim 42, fatigue 100, sac : 2 pain
- jour 3 · 7 h · 😕 rien pour moi à la louée (plaines) : 0 commandes, 2 annonces
- jour 3 · 12 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 3 · 17 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 3 · 18 h · je vends 6 herbes à L'étal de Alan (4 l'unité environ)
- jour 3 · 19 h · je vends 4 herbes à Herboristerie (4 l'unité environ)
- jour 4 · 6 h · — matin du jour 4 : 69 œufs d'or, faim 42, fatigue 100, sac : 1 pain
- jour 4 · 7 h · Tu prends la commande : 2 bûche à livrer à La forge du quai avant la fin du jour 5 (5 œufs d'or pièce).
- jour 4 · 9 h · 😕 2.4 h de marche pour récolter bûche
- jour 4 · 14 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 4 · 19 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 4 · 22 h · 😕 3.7 h de marche pour dormir à la taverne
- jour 5 · 6 h · — matin du jour 5 : 67 œufs d'or, faim 42, fatigue 100, sac : 2 buche
- jour 5 · 9 h · 😕 3.5 h de marche pour livrer La forge du quai
- jour 5 · 9 h · je livre 2 bûche à La forge du quai (+10)
- jour 5 · 10 h · j'achète 3 poisson (L'étal de Alan)
- jour 5 · 13 h · Tu t'arrêtes de travailler : +3 🌿 herbes.
- jour 5 · 15 h · 😕 2.5 h de marche pour vendre herbes (Le marché du comptoir)
- jour 5 · 15 h · je vends 3 herbes à Le marché du comptoir (5 l'unité environ)
- jour 5 · 17 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- jour 5 · 17 h · 😕 2.1 h de marche pour récolter herbes
- jour 5 · 22 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- jour 6 · 3 h · 😕 4.6 h de marche pour dormir près de la taverne
- jour 6 · 7 h · Tu as dormi par terre : tu te reposes mal.
- jour 6 · 7 h · — matin du jour 6 : 77 œufs d'or, faim 29, fatigue 60, sac : 1 poisson
- jour 6 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 7 (2 œufs d'or pièce).
- jour 6 · 13 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 6 · 13 h · j'achète 3 pain (Le moulin 3)
- jour 7 · 6 h · 😕 dormi 15.6 h d'affilée (jusqu'à 6 h)
- jour 7 · 6 h · — matin du jour 7 : 63 œufs d'or, faim 47, fatigue 100, sac : 1 buche, 2 pain
- jour 7 · 10 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 10 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 7 · 15 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 7 · 16 h · 😕 Impossible : L'étal de Perrine ne m'achète pas mes herbes
- jour 7 · 18 h · 😕 2.0 h de marche pour vendre herbes (Le marché du comptoir)
- jour 7 · 18 h · je vends 5 herbes à Le marché du comptoir (3 l'unité environ)
- jour 7 · 23 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 8 · 6 h · — matin du jour 8 : 75 œufs d'or, faim 46, fatigue 100, sac : 1 pain
- jour 8 · 7 h · 😕 rien pour moi à la louée (plaines) : 1 commandes, 1 annonces
- jour 8 · 12 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 17 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 18 h · je vends 10 herbes à L'étal de Alan (2 l'unité environ)
- jour 8 · 22 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.15) : la mer (infranchissable)
- jour 8 · 22 h · 😕 2.2 h de marche pour dormir à la taverne
- jour 9 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 9 · 6 h · — matin du jour 9 : 85 œufs d'or, faim 47, fatigue 60, sac : vide
- jour 9 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 10 (1 œufs d'or pièce).
- jour 9 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 14 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 10 · 6 h · 😕 dormi 13.7 h d'affilée (jusqu'à 6 h)
- jour 10 · 6 h · — matin du jour 10 : 68 œufs d'or, faim 37, fatigue 100, sac : 8 herbes, 2 plat_poisson
- jour 10 · 7 h · Tu achètes la maison libre (port) pour 60 œufs d'or. C'est chez toi : E devant la porte pour y dormir.
- jour 10 · 7 h · ⭐ une maison

</details>

## journalier → marchand (son étal) (île 1)

**Ressentis**

- Je n'ai pas atteint : « une place de marchand », « une vente à l’étal », « 300 œufs d’or » (en 12 jours, ~33 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (17 fois en 12 jours).
- Je suis resté coincé 3 fois en marchant.
- J'ai passé 94 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Herboristerie ne prend pas ma livraison (caisse : N) » (10 fois) ; « Impossible : L'étal de Alan ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre livrer La forge du quai (à 32.5 de lui depuis une heure) — vers (58.62 ; 66.55) : le bois
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- une décision qui ne fait rien (le joueur automatique tourne sur place, à 14 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- une décision qui ne fait rien (le joueur automatique tourne sur place, à 15 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.58 ; 68.37) : la rivière (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 15 h · je vends 3 herbes à L'étal de Alan (2 l'unité environ)
- jour 6 · 6 h · 😕 dormi 13.7 h d'affilée (jusqu'à 6 h)
- jour 6 · 6 h · — matin du jour 6 : 38 œufs d'or, faim 17, fatigue 100, sac : 2 poisson
- jour 6 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 7 (1 œufs d'or pièce).
- jour 6 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 6 · 10 h · j'achète 3 poisson (L'étal de Alan)
- jour 6 · 14 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 6 · 17 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 6 · 18 h · Tu t'arrêtes de travailler : +2 🌿 herbes.
- jour 6 · 23 h · 😕 4.6 h de marche pour dormir à la taverne
- jour 7 · 6 h · — matin du jour 7 : 27 œufs d'or, faim 35, fatigue 100, sac : 16 herbes, 1 poisson
- jour 7 · 10 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 7 · 10 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 7 · 13 h · j'achète 3 poisson (L'étal de Alan)
- jour 7 · 14 h · je livre 13 herbes à Herboristerie (+13)
- jour 7 · 14 h · 😕 Impossible : Herboristerie ne prend pas ma livraison (caisse : 0)
- jour 7 · 14 h · 🐞 une décision qui ne fait rien (le joueur automatique tourne sur place, à 14 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- jour 7 · 15 h · 😕 Impossible : Herboristerie ne prend pas ma livraison (caisse : 0)
- jour 7 · 15 h · 🐞 une décision qui ne fait rien (le joueur automatique tourne sur place, à 15 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- jour 7 · 16 h · je livre 2 herbes à Herboristerie (+2)
- jour 7 · 16 h · je vends 1 herbes à Herboristerie (2 l'unité environ)
- jour 8 · 6 h · — matin du jour 8 : 32 œufs d'or, faim 27, fatigue 100, sac : 2 poisson
- jour 8 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 9 (1 œufs d'or pièce).
- jour 8 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 8 · 13 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 16 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 16 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 8 · 19 h · Tu t'arrêtes de travailler : +2 🌿 herbes.
- jour 8 · 23 h · 😕 4.0 h de marche pour dormir à la taverne
- jour 9 · 6 h · — matin du jour 9 : 15 œufs d'or, faim 46, fatigue 100, sac : 16 herbes, 2 plat_poisson
- jour 9 · 9 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 9 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 9 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 9 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 9 · 18 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 9 · 19 h · je vends 6 herbes à Herboristerie (5 l'unité environ)
- jour 10 · 6 h · — matin du jour 10 : 46 œufs d'or, faim 37, fatigue 100, sac : 1 plat_poisson
- jour 10 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 11 (4 œufs d'or pièce).
- jour 10 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 10 · 13 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 10 · 16 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 10 · 18 h · Tu t'arrêtes de travailler : +3 🌿 herbes.
- jour 10 · 23 h · 😕 4.0 h de marche pour dormir à la taverne
- jour 11 · 6 h · — matin du jour 11 : 44 œufs d'or, faim 26, fatigue 100, sac : 17 herbes
- jour 11 · 9 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 11 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 11 · 11 h · j'achète 2 poisson aux herbes (L'étal de Alan)
- jour 11 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 11 · 15 h · je livre 15 herbes à Herboristerie (+60)
- jour 11 · 17 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.58 ; 68.37) : la rivière (infranchissable)
- jour 11 · 17 h · 😕 2.0 h de marche pour récolter herbes
- jour 11 · 17 h · je vends 2 herbes à L'étal de Alan (5 l'unité environ)
- jour 12 · 6 h · — matin du jour 12 : 86 œufs d'or, faim 47, fatigue 100, sac : vide
- jour 12 · 7 h · 😕 rien pour moi à la louée (port) : 1 commandes, 0 annonces
- jour 12 · 11 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 12 · 11 h · je vends 4 herbes à L'étal de Alan (5 l'unité environ)
- jour 12 · 13 h · 😕 des bandits m'arrêtent (péage 49) : Tu paies 49 œufs d'or. Les bandits te laissent passer.
- jour 12 · 19 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 12 · 23 h · 😕 4.1 h de marche pour vendre pierre (Atelier de l'outilleur)
- jour 13 · 7 h · — matin du jour 13 : 47 œufs d'or, faim 4, fatigue 100, sac : 1 pierre

</details>

## journalier → marchand (son étal) (île 2)

**Ressentis**

- Je n'ai pas atteint : « une place de marchand », « une vente à l’étal », « 300 œufs d’or » (en 12 jours, ~35 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (14 fois en 12 jours).
- Je suis resté coincé 4 fois en marchant.
- J'ai passé 94 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Herboristerie ne prend pas ma livraison (caisse : N) » (9 fois) ; « Impossible : L'étal de Perrine ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.15) : la mer (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.57 ; 68.37) : la rivière (infranchissable)
- une décision qui ne fait rien (le joueur automatique tourne sur place, à 14 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- une décision qui ne fait rien (le joueur automatique tourne sur place, à 15 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 17 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- jour 5 · 17 h · 😕 2.1 h de marche pour récolter herbes
- jour 5 · 22 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- jour 6 · 3 h · 😕 4.6 h de marche pour dormir près de la taverne
- jour 6 · 7 h · Tu as dormi par terre : tu te reposes mal.
- jour 6 · 7 h · — matin du jour 6 : 77 œufs d'or, faim 29, fatigue 60, sac : 1 poisson
- jour 6 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 7 (2 œufs d'or pièce).
- jour 6 · 13 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 6 · 13 h · j'achète 3 pain (Le moulin 3)
- jour 7 · 6 h · 😕 dormi 15.6 h d'affilée (jusqu'à 6 h)
- jour 7 · 6 h · — matin du jour 7 : 63 œufs d'or, faim 47, fatigue 100, sac : 1 buche, 2 pain
- jour 7 · 10 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 10 h · je livre 2 bûche à Atelier de l'outilleur (+4)
- jour 7 · 15 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 7 · 16 h · 😕 Impossible : L'étal de Perrine ne m'achète pas mes herbes
- jour 7 · 18 h · 😕 2.0 h de marche pour vendre herbes (Le marché du comptoir)
- jour 7 · 18 h · je vends 5 herbes à Le marché du comptoir (3 l'unité environ)
- jour 7 · 23 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 8 · 6 h · — matin du jour 8 : 75 œufs d'or, faim 46, fatigue 100, sac : 1 pain
- jour 8 · 7 h · 😕 rien pour moi à la louée (plaines) : 1 commandes, 1 annonces
- jour 8 · 12 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 17 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 18 h · je vends 10 herbes à L'étal de Alan (2 l'unité environ)
- jour 8 · 22 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.15) : la mer (infranchissable)
- jour 8 · 22 h · 😕 2.2 h de marche pour dormir à la taverne
- jour 9 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 9 · 6 h · — matin du jour 9 : 85 œufs d'or, faim 47, fatigue 60, sac : vide
- jour 9 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 10 (1 œufs d'or pièce).
- jour 9 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 14 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 10 · 6 h · 😕 dormi 13.7 h d'affilée (jusqu'à 6 h)
- jour 10 · 6 h · — matin du jour 10 : 68 œufs d'or, faim 37, fatigue 100, sac : 8 herbes, 2 plat_poisson
- jour 10 · 9 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 10 · 12 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 10 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 10 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 10 · 17 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 4.4 de lui depuis une heure) — vers (36.57 ; 68.37) : la rivière (infranchissable)
- jour 10 · 17 h · 😕 2.0 h de marche pour récolter herbes
- jour 10 · 18 h · je vends 2 herbes à Herboristerie (2 l'unité environ)
- jour 11 · 6 h · — matin du jour 11 : 83 œufs d'or, faim 27, fatigue 100, sac : 1 plat_poisson
- jour 11 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 12 (2 œufs d'or pièce).
- jour 11 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 11 · 13 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 11 · 16 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 11 · 16 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 11 · 19 h · Tu t'arrêtes de travailler : +2 🌿 herbes.
- jour 11 · 23 h · 😕 4.0 h de marche pour dormir à la taverne
- jour 12 · 6 h · — matin du jour 12 : 66 œufs d'or, faim 46, fatigue 100, sac : 16 herbes, 2 plat_poisson
- jour 12 · 9 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 12 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 12 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 12 · 14 h · je livre 12 herbes à Herboristerie (+24)
- jour 12 · 14 h · 😕 Impossible : Herboristerie ne prend pas ma livraison (caisse : 0)
- jour 12 · 14 h · 🐞 une décision qui ne fait rien (le joueur automatique tourne sur place, à 14 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- jour 12 · 15 h · 😕 Impossible : Herboristerie ne prend pas ma livraison (caisse : 0)
- jour 12 · 15 h · 🐞 une décision qui ne fait rien (le joueur automatique tourne sur place, à 15 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- jour 12 · 16 h · je livre 3 herbes à Herboristerie (+6)
- jour 12 · 16 h · je vends 1 herbes à Herboristerie (2 l'unité environ)
- jour 13 · 6 h · — matin du jour 13 : 95 œufs d'or, faim 37, fatigue 100, sac : 1 plat_poisson

</details>

## la cour : chevalier, mariage, trône (île 1)

**Ressentis**

- « une épée » au jour 11, 16 h, après ~28 min de jeu.
- Je n'ai pas atteint : « un haut fait », « le roi m’apprécie », « chevalier », « marié à la famille royale », « roi » (en 12 jours, ~33 min de jeu).
- Pendant 11 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (18 fois en 12 jours).
- Je suis resté coincé 3 fois en marchant.
- J'ai passé 95 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : Herboristerie ne prend pas ma livraison (caisse : N) » (10 fois) ; « Impossible : L'étal de Alan ne m'achète pas mes herbes » (1 fois).

**Bugs**

- je n'arrive pas à atteindre livrer La forge du quai (à 32.5 de lui depuis une heure) — vers (58.62 ; 66.55) : le bois
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- une décision qui ne fait rien (le joueur automatique tourne sur place, à 14 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- une décision qui ne fait rien (le joueur automatique tourne sur place, à 15 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- je n'arrive pas à atteindre acheter épée (La forge du quai) (à 4.2 de lui depuis une heure) — vers (32.74 ; 70.07) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 6 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 7 (1 œufs d'or pièce).
- jour 6 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 6 · 10 h · j'achète 3 poisson (L'étal de Alan)
- jour 6 · 14 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 6 · 17 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 6 · 18 h · Tu t'arrêtes de travailler : +2 🌿 herbes.
- jour 6 · 23 h · 😕 4.6 h de marche pour dormir à la taverne
- jour 7 · 6 h · — matin du jour 7 : 27 œufs d'or, faim 35, fatigue 100, sac : 16 herbes, 1 poisson
- jour 7 · 10 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 7 · 10 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 7 · 13 h · j'achète 3 poisson (L'étal de Alan)
- jour 7 · 14 h · je livre 13 herbes à Herboristerie (+13)
- jour 7 · 14 h · 😕 Impossible : Herboristerie ne prend pas ma livraison (caisse : 0)
- jour 7 · 14 h · 🐞 une décision qui ne fait rien (le joueur automatique tourne sur place, à 14 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- jour 7 · 15 h · 😕 Impossible : Herboristerie ne prend pas ma livraison (caisse : 0)
- jour 7 · 15 h · 🐞 une décision qui ne fait rien (le joueur automatique tourne sur place, à 15 h ; avant : Impossible : Herboristerie ne prend pas ma livraison (caisse : 0))
- jour 7 · 16 h · je livre 2 herbes à Herboristerie (+2)
- jour 7 · 16 h · je vends 1 herbes à Herboristerie (2 l'unité environ)
- jour 8 · 6 h · — matin du jour 8 : 32 œufs d'or, faim 27, fatigue 100, sac : 2 poisson
- jour 8 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 9 (1 œufs d'or pièce).
- jour 8 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 8 · 13 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 16 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 8 · 16 h · j'achète 3 poisson aux herbes (Herboristerie)
- jour 8 · 19 h · Tu t'arrêtes de travailler : +2 🌿 herbes.
- jour 8 · 23 h · 😕 4.0 h de marche pour dormir à la taverne
- jour 9 · 6 h · — matin du jour 9 : 15 œufs d'or, faim 46, fatigue 100, sac : 16 herbes, 2 plat_poisson
- jour 9 · 9 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 9 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 9 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 9 · 14 h · je livre 15 herbes à Herboristerie (+15)
- jour 9 · 18 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 9 · 19 h · je vends 6 herbes à Herboristerie (5 l'unité environ)
- jour 10 · 6 h · — matin du jour 10 : 46 œufs d'or, faim 37, fatigue 100, sac : 1 plat_poisson
- jour 10 · 7 h · Tu prends la commande : 15 herbes à livrer à Herboristerie avant la fin du jour 11 (4 œufs d'or pièce).
- jour 10 · 10 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 10 · 13 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 10 · 16 h · Tu t'arrêtes de travailler : +5 🌿 herbes.
- jour 10 · 18 h · Tu t'arrêtes de travailler : +3 🌿 herbes.
- jour 10 · 23 h · 😕 4.0 h de marche pour dormir à la taverne
- jour 11 · 6 h · — matin du jour 11 : 44 œufs d'or, faim 26, fatigue 100, sac : 17 herbes
- jour 11 · 9 h · 😕 3.3 h de marche pour livrer Herboristerie
- jour 11 · 9 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 11 · 11 h · j'achète 2 poisson aux herbes (L'étal de Alan)
- jour 11 · 12 h · 😕 Herboristerie est fermée : je ne peux pas livrer
- jour 11 · 15 h · je livre 15 herbes à Herboristerie (+60)
- jour 11 · 16 h · 🐞 je n'arrive pas à atteindre acheter épée (La forge du quai) (à 4.2 de lui depuis une heure) — vers (32.74 ; 70.07) : la mer (infranchissable)
- jour 11 · 16 h · j'achète épée (La forge du quai)
- jour 11 · 16 h · ⭐ une épée
- jour 11 · 18 h · 😕 2.0 h de marche pour affronter Renaud (chef de bande)
- jour 11 · 20 h · 😕 Renaud bouge tout le temps : je n'arrive pas à l'approcher
- jour 12 · 1 h · 😕 2.6 h de marche pour dormir à la taverne
- jour 12 · 8 h · — matin du jour 12 : 6 œufs d'or, faim 42, fatigue 100, sac : 2 herbes, 1 arme
- jour 12 · 10 h · 🗺 Tu découvres le Pays de Dun : un lieu qu'aucun panneau n'indique (sur ta carte).
- jour 12 · 11 h · 😕 2.6 h de marche pour affronter Gondebaud (chef de bande)
- jour 12 · 11 h · 😕 des bandits m'arrêtent (péage 10) : Tu prends la fuite… les bandits te courent après !
- jour 12 · 12 h · 😕 L'étal de Mahiet a fermé quand je suis arrivé
- jour 12 · 14 h · j'achète 1 viande de mouton (L'étal de Mahiet)
- jour 13 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 13 · 6 h · — matin du jour 13 : 1 œufs d'or, faim 27, fatigue 60, sac : 2 herbes, 1 arme

</details>

## la cour : chevalier, mariage, trône (île 2)

**Ressentis**

- « une épée » au jour 5, 18 h, après ~15 min de jeu.
- « un haut fait » au jour 7, 10 h, après ~18 min de jeu.
- Je n'ai pas atteint : « le roi m’apprécie », « chevalier », « marié à la famille royale », « roi » (en 12 jours, ~35 min de jeu).
- Pendant 6 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (9 fois en 12 jours).
- J'ai dormi par terre 11 nuits sur 17.
- Je suis resté coincé 29 fois en marchant.
- J'ai passé 91 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre affronter Gondebaud (chef de bande) (à 4.3 de lui depuis une heure) — vers (63.38 ; 26.65) : la roche (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 31.1 de lui depuis une heure) — vers (63.86 ; 28.75) : la roche (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.54) : l'herbe
- je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.52) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 31.0 de lui depuis une heure) — vers (102.02 ; 61.52) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.52) : l'herbe
- je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe (10 fois)
- je n'arrive pas à atteindre récolter pierre (à 66.5 de lui depuis une heure) — vers (102.02 ; 61.35) : l'herbe
- je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe (4 fois)
- je n'arrive pas à atteindre récolter herbes (à 31.1 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe (4 fois)
- je n'arrive pas à atteindre récolter herbes (à 31.0 de lui depuis une heure) — vers (102.02 ; 61.40) : l'herbe (4 fois)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 9 · 19 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 10 · 6 h · — matin du jour 10 : 0 œufs d'or, faim 0, fatigue 60, sac : 1 arme
- jour 10 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 7 h · 🐞 je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 10 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 10 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 9 h · je parle à Aldric (son avis sur moi : 11)
- jour 10 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 31.1 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe
- jour 10 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 10 · 11 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 31.0 de lui depuis une heure) — vers (102.02 ; 61.40) : l'herbe
- jour 10 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 15 h · Tu as dormi par terre : tu te reposes mal.
- jour 10 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 10 · 16 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 19 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 11 · 6 h · — matin du jour 11 : 0 œufs d'or, faim 0, fatigue 60, sac : 1 arme
- jour 11 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 7 h · 🐞 je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 9 h · je parle à Aldric (son avis sur moi : 14)
- jour 11 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 31.1 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe
- jour 11 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 11 · 11 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 31.0 de lui depuis une heure) — vers (102.02 ; 61.40) : l'herbe
- jour 11 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 15 h · Tu as dormi par terre : tu te reposes mal.
- jour 11 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 11 · 16 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 19 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 12 · 6 h · — matin du jour 12 : 0 œufs d'or, faim 0, fatigue 60, sac : 1 arme
- jour 12 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 7 h · 🐞 je n'arrive pas à atteindre à la louée (plaines) (à 3.0 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 9 h · je parle à Aldric (son avis sur moi : 17)
- jour 12 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 31.1 de lui depuis une heure) — vers (102.02 ; 60.95) : l'herbe
- jour 12 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 12 · 11 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 31.0 de lui depuis une heure) — vers (102.02 ; 61.40) : l'herbe
- jour 12 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 15 h · Tu as dormi par terre : tu te reposes mal.
- jour 12 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 16 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 30.9 de lui depuis une heure) — vers (102.02 ; 61.39) : l'herbe
- jour 12 · 16 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 12 · 19 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 13 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 13 · 6 h · — matin du jour 13 : 0 œufs d'or, faim 0, fatigue 60, sac : 1 arme

</details>

## voleur de poule (île 1)

**Ressentis**

- « la poule volée » au jour 1, 10 h, après ~2 min de jeu.
- « la poule vendue » au jour 3, 10 h, après ~14 min de jeu.
- J'ai dormi par terre 3 nuits sur 3.
- Je suis resté coincé 22 fois en marchant.
- Un garde m'a arrêté 1 fois.
- J'ai passé 80 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.57 ; 63.26) : la mer (infranchissable)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable) (3 fois)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable) (3 fois)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable) (2 fois)
- je n'arrive pas à atteindre acheter à manger (Le marché du comptoir) (à 28.9 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable) (2 fois)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.58 ; 63.26) : la mer (infranchissable)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.58 ; 63.53) : la mer (infranchissable) (3 fois)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.58 ; 63.53) : la mer (infranchissable)
- je n'arrive pas à atteindre acheter à manger (Taverne « Le Gosier salé ») (à 3.7 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 1 · 10 h · 😕 3.5 h de marche pour voler la poule à Morgane
- jour 1 · 10 h · Tu prends la poule ! Elle pondra pour toi chaque matin… mais on va la chercher. On t'a vu !
- jour 1 · 10 h · ⭐ la poule volée
- jour 1 · 10 h · — matin du jour 1 : 0 œufs d'or, faim 74, fatigue 84, sac : 1 poule
- jour 1 · 11 h · ★ Le garde Gwenaël sait ce que tu as fait (un vol) : tu es recherché dans le royaume (port).
- jour 1 · 12 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.57 ; 63.26) : la mer (infranchissable)
- jour 1 · 12 h · 😕 2.0 h de marche pour vendre la poule au roi Aldric
- jour 1 · 13 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)
- jour 1 · 14 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable)
- jour 1 · 17 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)
- jour 1 · 18 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)
- jour 1 · 20 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable)
- jour 2 · 6 h · 🐔 La poule a pondu : +60 œufs d'or.
- jour 2 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 2 · 6 h · — matin du jour 2 : 60 œufs d'or, faim 42, fatigue 60, sac : 1 poule
- jour 2 · 7 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable)
- jour 2 · 8 h · 🐞 je n'arrive pas à atteindre acheter à manger (Le marché du comptoir) (à 28.9 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)
- jour 2 · 8 h · 😕 un garde me somme de me rendre : Tu te rends. On te prend tout ce que tu portais : 60 œufs d'or. Tu n'es plus recherché ici.
- jour 2 · 8 h · Tu prends la poule ! Elle pondra pour toi chaque matin… mais on va la chercher. On t'a vu !
- jour 2 · 9 h · ★ Le garde Erwan sait ce que tu as fait (un vol) : tu es recherché dans le royaume (port).
- jour 2 · 10 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.58 ; 63.26) : la mer (infranchissable)
- jour 2 · 10 h · 😕 2.0 h de marche pour vendre la poule au roi Aldric
- jour 2 · 11 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.58 ; 63.53) : la mer (infranchissable)
- jour 2 · 12 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable)
- jour 2 · 13 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)
- jour 2 · 16 h · Tu as dormi par terre : tu te reposes mal.
- jour 2 · 17 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable)
- jour 2 · 21 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.58 ; 63.53) : la mer (infranchissable)
- jour 2 · 21 h · 😕 3.7 h de marche pour vendre la poule au roi Aldric
- jour 3 · 6 h · 🐔 La poule a pondu : +60 œufs d'or.
- jour 3 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 3 · 6 h · — matin du jour 3 : 60 œufs d'or, faim 2, fatigue 60, sac : 1 poule
- jour 3 · 6 h · 😕 j'ai faim (2) et je ne trouve rien à manger (60 œufs d'or)
- jour 3 · 7 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.58 ; 63.53) : la mer (infranchissable)
- jour 3 · 8 h · 🐞 je n'arrive pas à atteindre acheter à manger (Le marché du comptoir) (à 28.9 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)
- jour 3 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (60 œufs d'or)
- jour 3 · 9 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.58 ; 63.53) : la mer (infranchissable)
- jour 3 · 10 h · 🐞 je n'arrive pas à atteindre acheter à manger (Taverne « Le Gosier salé ») (à 3.7 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)
- jour 3 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (60 œufs d'or)
- jour 3 · 10 h · Tu vends la poule au roi Morgane : 257 œufs d'or.
- jour 3 · 10 h · ⭐ la poule vendue

</details>

## voleur de poule (île 2)

**Ressentis**

- Je n'ai pas atteint : « la poule volée », « la poule vendue » (en 8 jours, ~45 min de jeu).
- Pendant 8 jours d'affilée, rien n'a avancé.
- J'ai dormi par terre 15 nuits sur 15.
- Je suis resté coincé 101 fois en marchant.
- J'ai passé 84 % de mon temps à marcher.
- Je suis mort.

**Bugs**

- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.25 ; 10.23) : un bâtiment, dans La salle du trône
- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône (75 fois)
- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment (porte fermée pour moi), dans La salle du trône (3 fois)
- je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône (9 fois)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 7 · 9 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 7 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 10 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 7 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 11 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 7 · 11 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 12 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 7 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 13 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 7 · 13 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 15 h · Tu as dormi par terre : tu te reposes mal.
- jour 7 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 16 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 7 · 16 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 17 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 7 · 17 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 18 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 7 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 19 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 7 · 19 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 20 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 7 · 20 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 7 · 21 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 7 · 21 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 8 · 6 h · — matin du jour 8 : 0 œufs d'or, faim 0, fatigue 60, sac : vide
- jour 8 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 7 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 7 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 8 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 9 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 10 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 11 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 11 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 12 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 13 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 13 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 15 h · Tu as dormi par terre : tu te reposes mal.
- jour 8 · 15 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 16 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 16 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 17 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 17 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 18 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment (porte fermée pour moi), dans La salle du trône
- jour 8 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 19 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 19 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 20 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 20 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 21 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.15 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 21 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 9 · 6 h · — matin du jour 9 : 0 œufs d'or, faim 0, fatigue 60, sac : vide
- jour 9 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 7 h · ☠ Tu meurs de faim : voilà des jours que tu n'as rien mangé.
- jour 9 · 7 h · 😕 je suis mort

</details>