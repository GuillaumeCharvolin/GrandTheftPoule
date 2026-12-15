# Les joueurs automatiques : le rapport

> Chaque route jouée sur plusieurs îles (au plus 12 jours de jeu), avec les mêmes gestes qu'un joueur. Les « ressentis » sont tirés de ce qui leur est arrivé ; les bugs, de ce qui ne devrait pas arriver.

## En bref

| Route | Île | Étapes atteintes | Temps de jeu | Bugs |
|---|---|---|---|---|
| journalier → sa maison | 1 | 2/4 | ~25 min (12 j) | 5 |
| journalier → sa maison | 2 | 2/4 | ~30 min (12 j) | 6 |
| garde → capitaine | 1 | 2/4 | ~29 min (12 j) | 15 |
| garde → capitaine | 2 | 1/4 | ~33 min (12 j) | 14 |
| journalier → artisan en boutique → sa maison | 1 | 0/3 | ~25 min (12 j) | 5 |
| journalier → artisan en boutique → sa maison | 2 | 0/3 | ~30 min (12 j) | 6 |
| journalier → marchand (son étal) | 1 | 0/3 | ~25 min (12 j) | 5 |
| journalier → marchand (son étal) | 2 | 0/3 | ~30 min (12 j) | 6 |
| la cour : chevalier, mariage, trône | 1 | 0/6 | ~25 min (12 j) | 5 |
| la cour : chevalier, mariage, trône | 2 | 0/6 | ~30 min (12 j) | 6 |
| voleur de poule | 1 | 2/2 ✅ | ~8 min (2 j) | 6 |
| voleur de poule | 2 | 2/2 ✅ | ~36 min (10 j) | 12 |

## journalier → sa maison (île 1)

**Ressentis**

- « une commande livrée » au jour 2, 7 h, après ~1 min de jeu.
- « 20 œufs d’or » au jour 3, 16 h, après ~4 min de jeu.
- Je n'ai pas atteint : « 100 œufs d’or », « une maison » (en 12 jours, ~25 min de jeu).
- Pendant 10 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (14 fois en 12 jours).
- Je suis resté coincé 5 fois en marchant.
- J'ai passé 90 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : acheter pain à Le moulin N » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter pierre (à 42.5 de lui depuis une heure) — vers (83.86 ; 45.48) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 5 · 15 h · 😕 2.0 h de marche pour vendre herbes (Le marché du comptoir)
- jour 5 · 15 h · je vends 4 herbes à Le marché du comptoir (5 l'unité environ)
- jour 5 · 17 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- jour 5 · 17 h · 😕 2.1 h de marche pour récolter herbes
- jour 5 · 22 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- jour 6 · 2 h · 😕 4.6 h de marche pour dormir près de la taverne
- jour 6 · 7 h · Tu as dormi par terre : tu te reposes mal.
- jour 6 · 7 h · — matin du jour 6 : 12 œufs d'or, faim 28, fatigue 60, sac : vide
- jour 6 · 8 h · j'achète 3 pain (Le moulin 2)
- jour 6 · 12 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 6 · 13 h · je vends 4 herbes à L'étal de Perrine (5 l'unité environ)
- jour 7 · 6 h · 😕 dormi 16.2 h d'affilée (jusqu'à 6 h)
- jour 7 · 6 h · — matin du jour 7 : 10 œufs d'or, faim 30, fatigue 100, sac : 2 pain
- jour 7 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 8 (5 œufs d'or pièce).
- jour 7 · 11 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 16 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 16 h · je livre 2 bûche à Atelier de l'outilleur (+10)
- jour 8 · 6 h · — matin du jour 8 : 18 œufs d'or, faim 30, fatigue 100, sac : 1 pain
- jour 8 · 7 h · Tu prends la commande : 2 pierre à livrer à Atelier de l'outilleur avant la fin du jour 10 (6 œufs d'or pièce).
- jour 8 · 10 h · 😕 3.4 h de marche pour récolter pierre
- jour 8 · 15 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 8 · 18 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 9 · 6 h · — matin du jour 9 : 16 œufs d'or, faim 30, fatigue 100, sac : 2 pierre
- jour 9 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 9 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 9 · 9 h · 😕 Impossible : acheter pain à Le moulin 3
- jour 9 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- jour 9 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 12 h · 😕 Le moulin 2 a fermé quand je suis arrivé
- jour 9 · 14 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 42.5 de lui depuis une heure) — vers (83.86 ; 45.48) : la rivière (infranchissable)
- jour 9 · 14 h · 😕 2.0 h de marche pour récolter pierre
- jour 9 · 14 h · j'achète 3 pain (Le moulin 1)
- jour 9 · 18 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 20 h · 😕 2.6 h de marche pour vendre herbes (L'étal de Alan)
- jour 9 · 20 h · 😕 personne n'achète mes herbes en ce moment
- jour 10 · 6 h · — matin du jour 10 : 8 œufs d'or, faim 30, fatigue 100, sac : 2 pain, 4 herbes
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (24 œufs d'or pièce).
- jour 10 · 7 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 10 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 13 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 16 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 18 h · je vends 4 herbes à L'étal de Alan (5 l'unité environ)
- jour 11 · 0 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- jour 11 · 0 h · 😕 2.2 h de marche pour dormir à la taverne
- jour 11 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 11 · 6 h · — matin du jour 11 : 20 œufs d'or, faim 30, fatigue 60, sac : 1 pain
- jour 11 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 9 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 12 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 6 h · 😕 dormi 15.8 h d'affilée (jusqu'à 6 h)
- jour 12 · 6 h · — matin du jour 12 : 18 œufs d'or, faim 30, fatigue 100, sac : vide
- jour 12 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 7 h · j'achète 3 poisson (L'étal de Alan)
- jour 12 · 8 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 11 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 14 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 17 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 13 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 12).
- jour 13 · 6 h · — matin du jour 13 : 7 œufs d'or, faim 35, fatigue 100, sac : vide

</details>

## journalier → sa maison (île 2)

**Ressentis**

- « une commande livrée » au jour 2, 7 h, après ~1 min de jeu.
- « 20 œufs d’or » au jour 3, 16 h, après ~4 min de jeu.
- Je n'ai pas atteint : « 100 œufs d’or », « une maison » (en 12 jours, ~30 min de jeu).
- Pendant 10 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (11 fois en 12 jours).
- Je suis resté coincé 6 fois en marchant.
- J'ai passé 94 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.77) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.07 ; 11.77) : la carrière
- je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 12.6 de lui depuis une heure) — vers (82.77 ; 59.52) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 15.3 de lui depuis une heure) — vers (57.41 ; 11.63) : la carrière
- je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.6 de lui depuis une heure) — vers (32.78 ; 70.08) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 10 h · 😕 3.4 h de marche pour récolter pierre
- jour 5 · 15 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 5 · 15 h · j'achète 3 mouton aux herbes (Taverne « La Chope fendue »)
- jour 5 · 19 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 6 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 6 · 6 h · — matin du jour 6 : 0 œufs d'or, faim 35, fatigue 60, sac : 2 pierre, 2 plat_mouton
- jour 6 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 6 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 6 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 6 · 14 h · je vends 4 herbes à Le marché du comptoir (5 l'unité environ)
- jour 6 · 18 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 7 · 6 h · 😕 dormi 11.9 h d'affilée (jusqu'à 6 h)
- jour 7 · 6 h · — matin du jour 7 : 22 œufs d'or, faim 30, fatigue 100, sac : 1 plat_mouton
- jour 7 · 7 h · Tu prends la commande : 2 pierre à livrer à Atelier de l'outilleur avant la fin du jour 8 (6 œufs d'or pièce).
- jour 7 · 11 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.77) : la carrière
- jour 7 · 11 h · 😕 4.0 h de marche pour récolter pierre
- jour 7 · 12 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.07 ; 11.77) : la carrière
- jour 7 · 17 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 8 · 6 h · — matin du jour 8 : 20 œufs d'or, faim 25, fatigue 100, sac : 2 pierre
- jour 8 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 8 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 8 · 9 h · j'achète 3 pain (Le moulin 3)
- jour 8 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- jour 8 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 8 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 12.6 de lui depuis une heure) — vers (82.77 ; 59.52) : la rivière (infranchissable)
- jour 8 · 16 h · 😕 3.9 h de marche pour récolter pierre
- jour 8 · 16 h · 😕 récolter pierre d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 6 h · — matin du jour 9 : 18 œufs d'or, faim 65, fatigue 100, sac : 1 pain
- jour 9 · 7 h · 😕 rien pour moi à la louée (montagnes) : 2 commandes, 1 annonces
- jour 9 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.3 de lui depuis une heure) — vers (57.41 ; 11.63) : la carrière
- jour 9 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 15 h · 😕 2.2 h de marche pour vendre herbes (Le marché du comptoir)
- jour 9 · 15 h · je vends 1 herbes à Le marché du comptoir (3 l'unité environ)
- jour 9 · 17 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 19 h · Tu t'arrêtes de travailler : +3 🌿 herbes.
- jour 9 · 22 h · 🐞 je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.6 de lui depuis une heure) — vers (32.78 ; 70.08) : la mer (infranchissable)
- jour 9 · 22 h · 😕 3.1 h de marche pour vendre herbes (Herboristerie)
- jour 10 · 6 h · — matin du jour 10 : 18 œufs d'or, faim 65, fatigue 100, sac : 6 herbes
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (20 œufs d'or pièce).
- jour 10 · 7 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 10 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 13 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 16 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 18 h · je vends 6 herbes à L'étal de Alan (5 l'unité environ)
- jour 11 · 0 h · 😕 3.2 h de marche pour acheter à manger (Le marché du comptoir)
- jour 11 · 0 h · 😕 Le marché du comptoir a fermé quand je suis arrivé
- jour 11 · 4 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 11 · 12 h · — matin du jour 11 : 34 œufs d'or, faim 15, fatigue 100, sac : vide
- jour 11 · 12 h · 😕 j'ai faim (15) et je ne trouve rien à manger (34 œufs d'or)
- jour 11 · 15 h · 😕 3.2 h de marche pour récolter minerai de fer
- jour 11 · 15 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 17 h · j'achète 3 poisson aux herbes (L'étal de Alan)
- jour 11 · 17 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 6 h · — matin du jour 12 : 14 œufs d'or, faim 45, fatigue 100, sac : 1 plat_poisson
- jour 12 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 9 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 12 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 15 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 13 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 12).
- jour 13 · 6 h · — matin du jour 13 : 12 œufs d'or, faim 35, fatigue 100, sac : vide

</details>

## garde → capitaine (île 1)

**Ressentis**

- « garde » au jour 12, 7 h, après ~24 min de jeu.
- « une épée » au jour 12, 10 h, après ~25 min de jeu.
- Je n'ai pas atteint : « sergent », « capitaine » (en 12 jours, ~29 min de jeu).
- Pendant 11 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (12 fois en 12 jours).
- Je suis resté coincé 15 fois en marchant.
- J'ai passé 89 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : acheter pain à Le moulin N » (1 fois) ; « Impossible : acheter poisson à L'étal de Alan » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter pierre (à 42.5 de lui depuis une heure) — vers (83.86 ; 45.48) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.71 ; 63.23) : la mer (infranchissable)
- je n'arrive pas à atteindre acheter à manger (L'étal de Mahiet) (à 48.3 de lui depuis une heure) — vers (27.96 ; 59.04) : la mer (infranchissable)
- je n'arrive pas à atteindre à mon poste (le quai) (à 7.5 de lui depuis une heure) — vers (27.98 ; 59.05) : la mer (infranchissable)
- je n'arrive pas à atteindre à mon poste (le quai) (à 7.3 de lui depuis une heure) — vers (27.96 ; 59.05) : la mer (infranchissable) (3 fois)
- je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 11.8 de lui depuis une heure) — vers (27.98 ; 59.05) : la mer (infranchissable)
- je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 11.8 de lui depuis une heure) — vers (27.97 ; 59.05) : la mer (infranchissable)
- je n'arrive pas à atteindre acheter à manger (L'étal de Alan) (à 6.4 de lui depuis une heure) — vers (27.98 ; 59.05) : la mer (infranchissable)
- je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 11.4 de lui depuis une heure) — vers (27.96 ; 59.05) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 7 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 8 (5 œufs d'or pièce).
- jour 7 · 11 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 16 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 16 h · je livre 2 bûche à Atelier de l'outilleur (+10)
- jour 8 · 6 h · — matin du jour 8 : 18 œufs d'or, faim 30, fatigue 100, sac : 1 pain
- jour 8 · 7 h · Tu prends la commande : 2 pierre à livrer à Atelier de l'outilleur avant la fin du jour 10 (6 œufs d'or pièce).
- jour 8 · 10 h · 😕 3.4 h de marche pour récolter pierre
- jour 8 · 15 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 8 · 18 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 9 · 6 h · — matin du jour 9 : 16 œufs d'or, faim 30, fatigue 100, sac : 2 pierre
- jour 9 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 9 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 9 · 9 h · 😕 Impossible : acheter pain à Le moulin 3
- jour 9 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- jour 9 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 12 h · 😕 Le moulin 2 a fermé quand je suis arrivé
- jour 9 · 14 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 42.5 de lui depuis une heure) — vers (83.86 ; 45.48) : la rivière (infranchissable)
- jour 9 · 14 h · 😕 2.0 h de marche pour récolter pierre
- jour 9 · 14 h · j'achète 3 pain (Le moulin 1)
- jour 9 · 18 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 20 h · 😕 2.6 h de marche pour vendre herbes (L'étal de Alan)
- jour 9 · 20 h · 😕 personne n'achète mes herbes en ce moment
- jour 10 · 6 h · — matin du jour 10 : 8 œufs d'or, faim 30, fatigue 100, sac : 2 pain, 4 herbes
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (24 œufs d'or pièce).
- jour 10 · 7 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 10 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 13 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 16 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 18 h · je vends 4 herbes à L'étal de Alan (5 l'unité environ)
- jour 11 · 0 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- jour 11 · 0 h · 😕 2.2 h de marche pour dormir à la taverne
- jour 11 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 11 · 6 h · — matin du jour 11 : 20 œufs d'or, faim 30, fatigue 60, sac : 1 pain
- jour 11 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 9 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 12 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 6 h · 😕 dormi 15.8 h d'affilée (jusqu'à 6 h)
- jour 12 · 6 h · — matin du jour 12 : 18 œufs d'or, faim 30, fatigue 100, sac : vide
- jour 12 · 7 h · Va prendre ton épée à l’armurerie de la caserne (au fond). Tu prends la garde (recrue) : le quai. Tiens E sur place pour travailler.
- jour 12 · 7 h · ⭐ garde
- jour 12 · 8 h · 🐞 je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.71 ; 63.23) : la mer (infranchissable)
- jour 12 · 8 h · 😕 pas d’armurerie où prendre mon épée
- jour 12 · 9 h · 😕 Impossible : acheter poisson à L'étal de Alan
- jour 12 · 10 h · Tu prends 1 épée (l'armurerie (Capitainerie et cachot)).
- jour 12 · 10 h · ⭐ une épée
- jour 12 · 11 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Mahiet) (à 48.3 de lui depuis une heure) — vers (27.96 ; 59.04) : la mer (infranchissable)
- jour 12 · 12 h · 🐞 je n'arrive pas à atteindre à mon poste (le quai) (à 7.5 de lui depuis une heure) — vers (27.98 ; 59.05) : la mer (infranchissable)
- jour 12 · 13 h · 🐞 je n'arrive pas à atteindre à mon poste (le quai) (à 7.3 de lui depuis une heure) — vers (27.96 ; 59.05) : la mer (infranchissable)
- jour 12 · 14 h · 🐞 je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 11.8 de lui depuis une heure) — vers (27.98 ; 59.05) : la mer (infranchissable)
- jour 12 · 15 h · 🐞 je n'arrive pas à atteindre à mon poste (le quai) (à 7.3 de lui depuis une heure) — vers (27.96 ; 59.05) : la mer (infranchissable)
- jour 12 · 16 h · 🐞 je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 11.8 de lui depuis une heure) — vers (27.97 ; 59.05) : la mer (infranchissable)
- jour 12 · 16 h · 😕 j'ai faim (12) et je ne trouve rien à manger (18 œufs d'or)
- jour 12 · 17 h · 🐞 je n'arrive pas à atteindre à mon poste (le quai) (à 7.3 de lui depuis une heure) — vers (27.96 ; 59.05) : la mer (infranchissable)
- jour 12 · 18 h · 🐞 je n'arrive pas à atteindre acheter à manger (L'étal de Alan) (à 6.4 de lui depuis une heure) — vers (27.98 ; 59.05) : la mer (infranchissable)
- jour 12 · 18 h · 😕 j'ai faim (9) et je ne trouve rien à manger (18 œufs d'or)
- jour 12 · 20 h · 🐞 je n'arrive pas à atteindre acheter à manger (Herboristerie) (à 11.4 de lui depuis une heure) — vers (27.96 ; 59.05) : la mer (infranchissable)
- jour 12 · 20 h · 😕 j'ai faim (5) et je ne trouve rien à manger (18 œufs d'or)
- jour 12 · 21 h · 😕 j'ai faim (4) et je ne trouve rien à manger (18 œufs d'or)
- jour 13 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 12).
- jour 13 · 6 h · — matin du jour 13 : 18 œufs d'or, faim 0, fatigue 100, sac : 1 arme

</details>

## garde → capitaine (île 2)

**Ressentis**

- « garde » au jour 12, 7 h, après ~30 min de jeu.
- Je n'ai pas atteint : « une épée », « sergent », « capitaine » (en 12 jours, ~33 min de jeu).
- Pendant 11 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (11 fois en 12 jours).
- Je suis resté coincé 14 fois en marchant.
- J'ai passé 93 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.77) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.07 ; 11.77) : la carrière
- je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 12.6 de lui depuis une heure) — vers (82.77 ; 59.52) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 15.3 de lui depuis une heure) — vers (57.41 ; 11.63) : la carrière
- je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.6 de lui depuis une heure) — vers (32.78 ; 70.08) : la mer (infranchissable)
- je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.70 ; 63.23) : la mer (infranchissable) (2 fois)
- je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.80 ; 63.23) : la mer (infranchissable) (2 fois)
- je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.70 ; 63.22) : la mer (infranchissable) (2 fois)
- je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.80 ; 63.22) : la mer (infranchissable)
- je n'arrive pas à atteindre dormir chez moi (à 4.3 de lui depuis une heure) — vers (26.78 ; 63.22) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 7 · 11 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.77) : la carrière
- jour 7 · 11 h · 😕 4.0 h de marche pour récolter pierre
- jour 7 · 12 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.07 ; 11.77) : la carrière
- jour 7 · 17 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 8 · 6 h · — matin du jour 8 : 20 œufs d'or, faim 25, fatigue 100, sac : 2 pierre
- jour 8 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 8 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 8 · 9 h · j'achète 3 pain (Le moulin 3)
- jour 8 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- jour 8 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 8 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 12.6 de lui depuis une heure) — vers (82.77 ; 59.52) : la rivière (infranchissable)
- jour 8 · 16 h · 😕 3.9 h de marche pour récolter pierre
- jour 8 · 16 h · 😕 récolter pierre d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 6 h · — matin du jour 9 : 18 œufs d'or, faim 65, fatigue 100, sac : 1 pain
- jour 9 · 7 h · 😕 rien pour moi à la louée (montagnes) : 2 commandes, 1 annonces
- jour 9 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.3 de lui depuis une heure) — vers (57.41 ; 11.63) : la carrière
- jour 9 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 15 h · 😕 2.2 h de marche pour vendre herbes (Le marché du comptoir)
- jour 9 · 15 h · je vends 1 herbes à Le marché du comptoir (3 l'unité environ)
- jour 9 · 17 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 19 h · Tu t'arrêtes de travailler : +3 🌿 herbes.
- jour 9 · 22 h · 🐞 je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.6 de lui depuis une heure) — vers (32.78 ; 70.08) : la mer (infranchissable)
- jour 9 · 22 h · 😕 3.1 h de marche pour vendre herbes (Herboristerie)
- jour 10 · 6 h · — matin du jour 10 : 18 œufs d'or, faim 65, fatigue 100, sac : 6 herbes
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (20 œufs d'or pièce).
- jour 10 · 7 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 10 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 13 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 16 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 18 h · je vends 6 herbes à L'étal de Alan (5 l'unité environ)
- jour 11 · 0 h · 😕 3.2 h de marche pour acheter à manger (Le marché du comptoir)
- jour 11 · 0 h · 😕 Le marché du comptoir a fermé quand je suis arrivé
- jour 11 · 4 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 11 · 12 h · — matin du jour 11 : 34 œufs d'or, faim 15, fatigue 100, sac : vide
- jour 11 · 12 h · 😕 j'ai faim (15) et je ne trouve rien à manger (34 œufs d'or)
- jour 11 · 15 h · 😕 3.2 h de marche pour récolter minerai de fer
- jour 11 · 15 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 17 h · j'achète 3 poisson aux herbes (L'étal de Alan)
- jour 11 · 17 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 6 h · — matin du jour 12 : 14 œufs d'or, faim 45, fatigue 100, sac : 1 plat_poisson
- jour 12 · 7 h · Va prendre ton épée à l’armurerie de la caserne (au fond). Tu prends la garde (recrue) : le quai. Tiens E sur place pour travailler.
- jour 12 · 7 h · ⭐ garde
- jour 12 · 8 h · 🐞 je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.70 ; 63.23) : la mer (infranchissable)
- jour 12 · 8 h · 😕 pas d’armurerie où prendre mon épée
- jour 12 · 10 h · 🐞 je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.80 ; 63.23) : la mer (infranchissable)
- jour 12 · 10 h · 😕 pas d’armurerie où prendre mon épée
- jour 12 · 12 h · 🐞 je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.70 ; 63.23) : la mer (infranchissable)
- jour 12 · 12 h · 😕 pas d’armurerie où prendre mon épée
- jour 12 · 14 h · 🐞 je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.80 ; 63.23) : la mer (infranchissable)
- jour 12 · 14 h · 😕 pas d’armurerie où prendre mon épée
- jour 12 · 16 h · 🐞 je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.70 ; 63.22) : la mer (infranchissable)
- jour 12 · 16 h · 😕 pas d’armurerie où prendre mon épée
- jour 12 · 18 h · 🐞 je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.80 ; 63.22) : la mer (infranchissable)
- jour 12 · 18 h · 😕 pas d’armurerie où prendre mon épée
- jour 12 · 20 h · 🐞 je n'arrive pas à atteindre prendre mon épée à l’armurerie (à 6.0 de lui depuis une heure) — vers (26.70 ; 63.22) : la mer (infranchissable)
- jour 12 · 20 h · 😕 pas d’armurerie où prendre mon épée
- jour 12 · 22 h · 🐞 je n'arrive pas à atteindre dormir chez moi (à 4.3 de lui depuis une heure) — vers (26.78 ; 63.22) : la mer (infranchissable)
- jour 13 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 12).
- jour 13 · 6 h · Tu montes en grade : garde (garde, port) — le seul candidat.
- jour 13 · 6 h · — matin du jour 13 : 12 œufs d'or, faim 35, fatigue 100, sac : vide

</details>

## journalier → artisan en boutique → sa maison (île 1)

**Ressentis**

- Je n'ai pas atteint : « une place en boutique », « une part de la caisse », « une maison » (en 12 jours, ~25 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (14 fois en 12 jours).
- Je suis resté coincé 5 fois en marchant.
- J'ai passé 90 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : acheter pain à Le moulin N » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter pierre (à 42.5 de lui depuis une heure) — vers (83.86 ; 45.48) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 5 · 15 h · 😕 2.0 h de marche pour vendre herbes (Le marché du comptoir)
- jour 5 · 15 h · je vends 4 herbes à Le marché du comptoir (5 l'unité environ)
- jour 5 · 17 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- jour 5 · 17 h · 😕 2.1 h de marche pour récolter herbes
- jour 5 · 22 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- jour 6 · 2 h · 😕 4.6 h de marche pour dormir près de la taverne
- jour 6 · 7 h · Tu as dormi par terre : tu te reposes mal.
- jour 6 · 7 h · — matin du jour 6 : 12 œufs d'or, faim 28, fatigue 60, sac : vide
- jour 6 · 8 h · j'achète 3 pain (Le moulin 2)
- jour 6 · 12 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 6 · 13 h · je vends 4 herbes à L'étal de Perrine (5 l'unité environ)
- jour 7 · 6 h · 😕 dormi 16.2 h d'affilée (jusqu'à 6 h)
- jour 7 · 6 h · — matin du jour 7 : 10 œufs d'or, faim 30, fatigue 100, sac : 2 pain
- jour 7 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 8 (5 œufs d'or pièce).
- jour 7 · 11 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 16 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 16 h · je livre 2 bûche à Atelier de l'outilleur (+10)
- jour 8 · 6 h · — matin du jour 8 : 18 œufs d'or, faim 30, fatigue 100, sac : 1 pain
- jour 8 · 7 h · Tu prends la commande : 2 pierre à livrer à Atelier de l'outilleur avant la fin du jour 10 (6 œufs d'or pièce).
- jour 8 · 10 h · 😕 3.4 h de marche pour récolter pierre
- jour 8 · 15 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 8 · 18 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 9 · 6 h · — matin du jour 9 : 16 œufs d'or, faim 30, fatigue 100, sac : 2 pierre
- jour 9 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 9 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 9 · 9 h · 😕 Impossible : acheter pain à Le moulin 3
- jour 9 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- jour 9 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 12 h · 😕 Le moulin 2 a fermé quand je suis arrivé
- jour 9 · 14 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 42.5 de lui depuis une heure) — vers (83.86 ; 45.48) : la rivière (infranchissable)
- jour 9 · 14 h · 😕 2.0 h de marche pour récolter pierre
- jour 9 · 14 h · j'achète 3 pain (Le moulin 1)
- jour 9 · 18 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 20 h · 😕 2.6 h de marche pour vendre herbes (L'étal de Alan)
- jour 9 · 20 h · 😕 personne n'achète mes herbes en ce moment
- jour 10 · 6 h · — matin du jour 10 : 8 œufs d'or, faim 30, fatigue 100, sac : 2 pain, 4 herbes
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (24 œufs d'or pièce).
- jour 10 · 7 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 10 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 13 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 16 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 18 h · je vends 4 herbes à L'étal de Alan (5 l'unité environ)
- jour 11 · 0 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- jour 11 · 0 h · 😕 2.2 h de marche pour dormir à la taverne
- jour 11 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 11 · 6 h · — matin du jour 11 : 20 œufs d'or, faim 30, fatigue 60, sac : 1 pain
- jour 11 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 9 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 12 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 6 h · 😕 dormi 15.8 h d'affilée (jusqu'à 6 h)
- jour 12 · 6 h · — matin du jour 12 : 18 œufs d'or, faim 30, fatigue 100, sac : vide
- jour 12 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 7 h · j'achète 3 poisson (L'étal de Alan)
- jour 12 · 8 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 11 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 14 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 17 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 13 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 12).
- jour 13 · 6 h · — matin du jour 13 : 7 œufs d'or, faim 35, fatigue 100, sac : vide

</details>

## journalier → artisan en boutique → sa maison (île 2)

**Ressentis**

- Je n'ai pas atteint : « une place en boutique », « une part de la caisse », « une maison » (en 12 jours, ~30 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (11 fois en 12 jours).
- Je suis resté coincé 6 fois en marchant.
- J'ai passé 94 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.77) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.07 ; 11.77) : la carrière
- je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 12.6 de lui depuis une heure) — vers (82.77 ; 59.52) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 15.3 de lui depuis une heure) — vers (57.41 ; 11.63) : la carrière
- je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.6 de lui depuis une heure) — vers (32.78 ; 70.08) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 10 h · 😕 3.4 h de marche pour récolter pierre
- jour 5 · 15 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 5 · 15 h · j'achète 3 mouton aux herbes (Taverne « La Chope fendue »)
- jour 5 · 19 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 6 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 6 · 6 h · — matin du jour 6 : 0 œufs d'or, faim 35, fatigue 60, sac : 2 pierre, 2 plat_mouton
- jour 6 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 6 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 6 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 6 · 14 h · je vends 4 herbes à Le marché du comptoir (5 l'unité environ)
- jour 6 · 18 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 7 · 6 h · 😕 dormi 11.9 h d'affilée (jusqu'à 6 h)
- jour 7 · 6 h · — matin du jour 7 : 22 œufs d'or, faim 30, fatigue 100, sac : 1 plat_mouton
- jour 7 · 7 h · Tu prends la commande : 2 pierre à livrer à Atelier de l'outilleur avant la fin du jour 8 (6 œufs d'or pièce).
- jour 7 · 11 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.77) : la carrière
- jour 7 · 11 h · 😕 4.0 h de marche pour récolter pierre
- jour 7 · 12 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.07 ; 11.77) : la carrière
- jour 7 · 17 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 8 · 6 h · — matin du jour 8 : 20 œufs d'or, faim 25, fatigue 100, sac : 2 pierre
- jour 8 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 8 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 8 · 9 h · j'achète 3 pain (Le moulin 3)
- jour 8 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- jour 8 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 8 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 12.6 de lui depuis une heure) — vers (82.77 ; 59.52) : la rivière (infranchissable)
- jour 8 · 16 h · 😕 3.9 h de marche pour récolter pierre
- jour 8 · 16 h · 😕 récolter pierre d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 6 h · — matin du jour 9 : 18 œufs d'or, faim 65, fatigue 100, sac : 1 pain
- jour 9 · 7 h · 😕 rien pour moi à la louée (montagnes) : 2 commandes, 1 annonces
- jour 9 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.3 de lui depuis une heure) — vers (57.41 ; 11.63) : la carrière
- jour 9 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 15 h · 😕 2.2 h de marche pour vendre herbes (Le marché du comptoir)
- jour 9 · 15 h · je vends 1 herbes à Le marché du comptoir (3 l'unité environ)
- jour 9 · 17 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 19 h · Tu t'arrêtes de travailler : +3 🌿 herbes.
- jour 9 · 22 h · 🐞 je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.6 de lui depuis une heure) — vers (32.78 ; 70.08) : la mer (infranchissable)
- jour 9 · 22 h · 😕 3.1 h de marche pour vendre herbes (Herboristerie)
- jour 10 · 6 h · — matin du jour 10 : 18 œufs d'or, faim 65, fatigue 100, sac : 6 herbes
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (20 œufs d'or pièce).
- jour 10 · 7 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 10 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 13 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 16 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 18 h · je vends 6 herbes à L'étal de Alan (5 l'unité environ)
- jour 11 · 0 h · 😕 3.2 h de marche pour acheter à manger (Le marché du comptoir)
- jour 11 · 0 h · 😕 Le marché du comptoir a fermé quand je suis arrivé
- jour 11 · 4 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 11 · 12 h · — matin du jour 11 : 34 œufs d'or, faim 15, fatigue 100, sac : vide
- jour 11 · 12 h · 😕 j'ai faim (15) et je ne trouve rien à manger (34 œufs d'or)
- jour 11 · 15 h · 😕 3.2 h de marche pour récolter minerai de fer
- jour 11 · 15 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 17 h · j'achète 3 poisson aux herbes (L'étal de Alan)
- jour 11 · 17 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 6 h · — matin du jour 12 : 14 œufs d'or, faim 45, fatigue 100, sac : 1 plat_poisson
- jour 12 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 9 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 12 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 15 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 13 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 12).
- jour 13 · 6 h · — matin du jour 13 : 12 œufs d'or, faim 35, fatigue 100, sac : vide

</details>

## journalier → marchand (son étal) (île 1)

**Ressentis**

- Je n'ai pas atteint : « une place de marchand », « une vente à l’étal », « 300 œufs d’or » (en 12 jours, ~25 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (14 fois en 12 jours).
- Je suis resté coincé 5 fois en marchant.
- J'ai passé 90 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : acheter pain à Le moulin N » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter pierre (à 42.5 de lui depuis une heure) — vers (83.86 ; 45.48) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 5 · 15 h · 😕 2.0 h de marche pour vendre herbes (Le marché du comptoir)
- jour 5 · 15 h · je vends 4 herbes à Le marché du comptoir (5 l'unité environ)
- jour 5 · 17 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- jour 5 · 17 h · 😕 2.1 h de marche pour récolter herbes
- jour 5 · 22 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- jour 6 · 2 h · 😕 4.6 h de marche pour dormir près de la taverne
- jour 6 · 7 h · Tu as dormi par terre : tu te reposes mal.
- jour 6 · 7 h · — matin du jour 6 : 12 œufs d'or, faim 28, fatigue 60, sac : vide
- jour 6 · 8 h · j'achète 3 pain (Le moulin 2)
- jour 6 · 12 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 6 · 13 h · je vends 4 herbes à L'étal de Perrine (5 l'unité environ)
- jour 7 · 6 h · 😕 dormi 16.2 h d'affilée (jusqu'à 6 h)
- jour 7 · 6 h · — matin du jour 7 : 10 œufs d'or, faim 30, fatigue 100, sac : 2 pain
- jour 7 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 8 (5 œufs d'or pièce).
- jour 7 · 11 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 16 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 16 h · je livre 2 bûche à Atelier de l'outilleur (+10)
- jour 8 · 6 h · — matin du jour 8 : 18 œufs d'or, faim 30, fatigue 100, sac : 1 pain
- jour 8 · 7 h · Tu prends la commande : 2 pierre à livrer à Atelier de l'outilleur avant la fin du jour 10 (6 œufs d'or pièce).
- jour 8 · 10 h · 😕 3.4 h de marche pour récolter pierre
- jour 8 · 15 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 8 · 18 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 9 · 6 h · — matin du jour 9 : 16 œufs d'or, faim 30, fatigue 100, sac : 2 pierre
- jour 9 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 9 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 9 · 9 h · 😕 Impossible : acheter pain à Le moulin 3
- jour 9 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- jour 9 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 12 h · 😕 Le moulin 2 a fermé quand je suis arrivé
- jour 9 · 14 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 42.5 de lui depuis une heure) — vers (83.86 ; 45.48) : la rivière (infranchissable)
- jour 9 · 14 h · 😕 2.0 h de marche pour récolter pierre
- jour 9 · 14 h · j'achète 3 pain (Le moulin 1)
- jour 9 · 18 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 20 h · 😕 2.6 h de marche pour vendre herbes (L'étal de Alan)
- jour 9 · 20 h · 😕 personne n'achète mes herbes en ce moment
- jour 10 · 6 h · — matin du jour 10 : 8 œufs d'or, faim 30, fatigue 100, sac : 2 pain, 4 herbes
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (24 œufs d'or pièce).
- jour 10 · 7 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 10 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 13 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 16 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 18 h · je vends 4 herbes à L'étal de Alan (5 l'unité environ)
- jour 11 · 0 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- jour 11 · 0 h · 😕 2.2 h de marche pour dormir à la taverne
- jour 11 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 11 · 6 h · — matin du jour 11 : 20 œufs d'or, faim 30, fatigue 60, sac : 1 pain
- jour 11 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 9 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 12 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 6 h · 😕 dormi 15.8 h d'affilée (jusqu'à 6 h)
- jour 12 · 6 h · — matin du jour 12 : 18 œufs d'or, faim 30, fatigue 100, sac : vide
- jour 12 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 7 h · j'achète 3 poisson (L'étal de Alan)
- jour 12 · 8 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 11 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 14 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 17 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 13 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 12).
- jour 13 · 6 h · — matin du jour 13 : 7 œufs d'or, faim 35, fatigue 100, sac : vide

</details>

## journalier → marchand (son étal) (île 2)

**Ressentis**

- Je n'ai pas atteint : « une place de marchand », « une vente à l’étal », « 300 œufs d’or » (en 12 jours, ~30 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (11 fois en 12 jours).
- Je suis resté coincé 6 fois en marchant.
- J'ai passé 94 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.77) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.07 ; 11.77) : la carrière
- je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 12.6 de lui depuis une heure) — vers (82.77 ; 59.52) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 15.3 de lui depuis une heure) — vers (57.41 ; 11.63) : la carrière
- je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.6 de lui depuis une heure) — vers (32.78 ; 70.08) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 10 h · 😕 3.4 h de marche pour récolter pierre
- jour 5 · 15 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 5 · 15 h · j'achète 3 mouton aux herbes (Taverne « La Chope fendue »)
- jour 5 · 19 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 6 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 6 · 6 h · — matin du jour 6 : 0 œufs d'or, faim 35, fatigue 60, sac : 2 pierre, 2 plat_mouton
- jour 6 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 6 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 6 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 6 · 14 h · je vends 4 herbes à Le marché du comptoir (5 l'unité environ)
- jour 6 · 18 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 7 · 6 h · 😕 dormi 11.9 h d'affilée (jusqu'à 6 h)
- jour 7 · 6 h · — matin du jour 7 : 22 œufs d'or, faim 30, fatigue 100, sac : 1 plat_mouton
- jour 7 · 7 h · Tu prends la commande : 2 pierre à livrer à Atelier de l'outilleur avant la fin du jour 8 (6 œufs d'or pièce).
- jour 7 · 11 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.77) : la carrière
- jour 7 · 11 h · 😕 4.0 h de marche pour récolter pierre
- jour 7 · 12 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.07 ; 11.77) : la carrière
- jour 7 · 17 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 8 · 6 h · — matin du jour 8 : 20 œufs d'or, faim 25, fatigue 100, sac : 2 pierre
- jour 8 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 8 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 8 · 9 h · j'achète 3 pain (Le moulin 3)
- jour 8 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- jour 8 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 8 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 12.6 de lui depuis une heure) — vers (82.77 ; 59.52) : la rivière (infranchissable)
- jour 8 · 16 h · 😕 3.9 h de marche pour récolter pierre
- jour 8 · 16 h · 😕 récolter pierre d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 6 h · — matin du jour 9 : 18 œufs d'or, faim 65, fatigue 100, sac : 1 pain
- jour 9 · 7 h · 😕 rien pour moi à la louée (montagnes) : 2 commandes, 1 annonces
- jour 9 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.3 de lui depuis une heure) — vers (57.41 ; 11.63) : la carrière
- jour 9 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 15 h · 😕 2.2 h de marche pour vendre herbes (Le marché du comptoir)
- jour 9 · 15 h · je vends 1 herbes à Le marché du comptoir (3 l'unité environ)
- jour 9 · 17 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 19 h · Tu t'arrêtes de travailler : +3 🌿 herbes.
- jour 9 · 22 h · 🐞 je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.6 de lui depuis une heure) — vers (32.78 ; 70.08) : la mer (infranchissable)
- jour 9 · 22 h · 😕 3.1 h de marche pour vendre herbes (Herboristerie)
- jour 10 · 6 h · — matin du jour 10 : 18 œufs d'or, faim 65, fatigue 100, sac : 6 herbes
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (20 œufs d'or pièce).
- jour 10 · 7 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 10 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 13 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 16 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 18 h · je vends 6 herbes à L'étal de Alan (5 l'unité environ)
- jour 11 · 0 h · 😕 3.2 h de marche pour acheter à manger (Le marché du comptoir)
- jour 11 · 0 h · 😕 Le marché du comptoir a fermé quand je suis arrivé
- jour 11 · 4 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 11 · 12 h · — matin du jour 11 : 34 œufs d'or, faim 15, fatigue 100, sac : vide
- jour 11 · 12 h · 😕 j'ai faim (15) et je ne trouve rien à manger (34 œufs d'or)
- jour 11 · 15 h · 😕 3.2 h de marche pour récolter minerai de fer
- jour 11 · 15 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 17 h · j'achète 3 poisson aux herbes (L'étal de Alan)
- jour 11 · 17 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 6 h · — matin du jour 12 : 14 œufs d'or, faim 45, fatigue 100, sac : 1 plat_poisson
- jour 12 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 9 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 12 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 15 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 13 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 12).
- jour 13 · 6 h · — matin du jour 13 : 12 œufs d'or, faim 35, fatigue 100, sac : vide

</details>

## la cour : chevalier, mariage, trône (île 1)

**Ressentis**

- Je n'ai pas atteint : « une épée », « un haut fait », « le roi m’apprécie », « chevalier », « marié à la famille royale », « roi » (en 12 jours, ~25 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (14 fois en 12 jours).
- Je suis resté coincé 5 fois en marchant.
- J'ai passé 90 % de mon temps à marcher.
- Ce qui m'a le plus agacé : « Impossible : acheter pain à Le moulin N » (1 fois).

**Bugs**

- je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter pierre (à 42.5 de lui depuis une heure) — vers (83.86 ; 45.48) : la rivière (infranchissable)
- je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 5 · 15 h · 😕 2.0 h de marche pour vendre herbes (Le marché du comptoir)
- jour 5 · 15 h · je vends 4 herbes à Le marché du comptoir (5 l'unité environ)
- jour 5 · 17 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 6.2 de lui depuis une heure) — vers (42.42 ; 42.22) : la rivière (infranchissable)
- jour 5 · 17 h · 😕 2.1 h de marche pour récolter herbes
- jour 5 · 22 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 58.8 de lui depuis une heure) — vers (44.47 ; 38.85) : un pont
- jour 6 · 2 h · 😕 4.6 h de marche pour dormir près de la taverne
- jour 6 · 7 h · Tu as dormi par terre : tu te reposes mal.
- jour 6 · 7 h · — matin du jour 6 : 12 œufs d'or, faim 28, fatigue 60, sac : vide
- jour 6 · 8 h · j'achète 3 pain (Le moulin 2)
- jour 6 · 12 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 6 · 13 h · je vends 4 herbes à L'étal de Perrine (5 l'unité environ)
- jour 7 · 6 h · 😕 dormi 16.2 h d'affilée (jusqu'à 6 h)
- jour 7 · 6 h · — matin du jour 7 : 10 œufs d'or, faim 30, fatigue 100, sac : 2 pain
- jour 7 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 8 (5 œufs d'or pièce).
- jour 7 · 11 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 16 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 7 · 16 h · je livre 2 bûche à Atelier de l'outilleur (+10)
- jour 8 · 6 h · — matin du jour 8 : 18 œufs d'or, faim 30, fatigue 100, sac : 1 pain
- jour 8 · 7 h · Tu prends la commande : 2 pierre à livrer à Atelier de l'outilleur avant la fin du jour 10 (6 œufs d'or pièce).
- jour 8 · 10 h · 😕 3.4 h de marche pour récolter pierre
- jour 8 · 15 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 8 · 18 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 9 · 6 h · — matin du jour 9 : 16 œufs d'or, faim 30, fatigue 100, sac : 2 pierre
- jour 9 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 9 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 9 · 9 h · 😕 Impossible : acheter pain à Le moulin 3
- jour 9 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- jour 9 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 12 h · 😕 Le moulin 2 a fermé quand je suis arrivé
- jour 9 · 14 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 42.5 de lui depuis une heure) — vers (83.86 ; 45.48) : la rivière (infranchissable)
- jour 9 · 14 h · 😕 2.0 h de marche pour récolter pierre
- jour 9 · 14 h · j'achète 3 pain (Le moulin 1)
- jour 9 · 18 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 20 h · 😕 2.6 h de marche pour vendre herbes (L'étal de Alan)
- jour 9 · 20 h · 😕 personne n'achète mes herbes en ce moment
- jour 10 · 6 h · — matin du jour 10 : 8 œufs d'or, faim 30, fatigue 100, sac : 2 pain, 4 herbes
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (24 œufs d'or pièce).
- jour 10 · 7 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 10 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 13 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 16 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 18 h · je vends 4 herbes à L'étal de Alan (5 l'unité environ)
- jour 11 · 0 h · 🐞 je n'arrive pas à atteindre dormir à la taverne (à 3.2 de lui depuis une heure) — vers (31.74 ; 62.14) : la mer (infranchissable)
- jour 11 · 0 h · 😕 2.2 h de marche pour dormir à la taverne
- jour 11 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 11 · 6 h · — matin du jour 11 : 20 œufs d'or, faim 30, fatigue 60, sac : 1 pain
- jour 11 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 9 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 12 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 6 h · 😕 dormi 15.8 h d'affilée (jusqu'à 6 h)
- jour 12 · 6 h · — matin du jour 12 : 18 œufs d'or, faim 30, fatigue 100, sac : vide
- jour 12 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 7 h · j'achète 3 poisson (L'étal de Alan)
- jour 12 · 8 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 11 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 14 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 17 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 13 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 12).
- jour 13 · 6 h · — matin du jour 13 : 7 œufs d'or, faim 35, fatigue 100, sac : vide

</details>

## la cour : chevalier, mariage, trône (île 2)

**Ressentis**

- Je n'ai pas atteint : « une épée », « un haut fait », « le roi m’apprécie », « chevalier », « marié à la famille royale », « roi » (en 12 jours, ~30 min de jeu).
- Pendant 12 jours d'affilée, rien n'a avancé.
- J'ai souvent eu faim (11 fois en 12 jours).
- Je suis resté coincé 6 fois en marchant.
- J'ai passé 94 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.77) : la carrière
- je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.07 ; 11.77) : la carrière
- je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 12.6 de lui depuis une heure) — vers (82.77 ; 59.52) : la rivière (infranchissable)
- je n'arrive pas à atteindre récolter herbes (à 15.3 de lui depuis une heure) — vers (57.41 ; 11.63) : la carrière
- je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.6 de lui depuis une heure) — vers (32.78 ; 70.08) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 5 · 10 h · 😕 3.4 h de marche pour récolter pierre
- jour 5 · 15 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 5 · 15 h · j'achète 3 mouton aux herbes (Taverne « La Chope fendue »)
- jour 5 · 19 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 6 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 6 · 6 h · — matin du jour 6 : 0 œufs d'or, faim 35, fatigue 60, sac : 2 pierre, 2 plat_mouton
- jour 6 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 6 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 6 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 6 · 14 h · je vends 4 herbes à Le marché du comptoir (5 l'unité environ)
- jour 6 · 18 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 7 · 6 h · 😕 dormi 11.9 h d'affilée (jusqu'à 6 h)
- jour 7 · 6 h · — matin du jour 7 : 22 œufs d'or, faim 30, fatigue 100, sac : 1 plat_mouton
- jour 7 · 7 h · Tu prends la commande : 2 pierre à livrer à Atelier de l'outilleur avant la fin du jour 8 (6 œufs d'or pièce).
- jour 7 · 11 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.05 ; 11.77) : la carrière
- jour 7 · 11 h · 😕 4.0 h de marche pour récolter pierre
- jour 7 · 12 h · 🐞 je n'arrive pas à atteindre récolter pierre (à 0.1 de lui depuis une heure) — vers (58.07 ; 11.77) : la carrière
- jour 7 · 17 h · Tu t'arrêtes de travailler : +1 🪨 pierre.
- jour 8 · 6 h · — matin du jour 8 : 20 œufs d'or, faim 25, fatigue 100, sac : 2 pierre
- jour 8 · 9 h · 😕 3.0 h de marche pour livrer Atelier de l'outilleur
- jour 8 · 9 h · je livre 2 pierre à Atelier de l'outilleur (+12)
- jour 8 · 9 h · j'achète 3 pain (Le moulin 3)
- jour 8 · 11 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 13.2 de lui depuis une heure) — vers (80.77 ; 60.41) : la rivière (infranchissable)
- jour 8 · 11 h · 😕 2.0 h de marche pour récolter herbes
- jour 8 · 12 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 12.6 de lui depuis une heure) — vers (82.77 ; 59.52) : la rivière (infranchissable)
- jour 8 · 16 h · 😕 3.9 h de marche pour récolter pierre
- jour 8 · 16 h · 😕 récolter pierre d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 6 h · — matin du jour 9 : 18 œufs d'or, faim 65, fatigue 100, sac : 1 pain
- jour 9 · 7 h · 😕 rien pour moi à la louée (montagnes) : 2 commandes, 1 annonces
- jour 9 · 9 h · 🐞 je n'arrive pas à atteindre récolter herbes (à 15.3 de lui depuis une heure) — vers (57.41 ; 11.63) : la carrière
- jour 9 · 13 h · Tu t'arrêtes de travailler : +4 🌿 herbes.
- jour 9 · 15 h · 😕 2.2 h de marche pour vendre herbes (Le marché du comptoir)
- jour 9 · 15 h · je vends 1 herbes à Le marché du comptoir (3 l'unité environ)
- jour 9 · 17 h · 😕 2.0 h de marche pour récolter herbes
- jour 9 · 19 h · Tu t'arrêtes de travailler : +3 🌿 herbes.
- jour 9 · 22 h · 🐞 je n'arrive pas à atteindre vendre herbes (Herboristerie) (à 2.6 de lui depuis une heure) — vers (32.78 ; 70.08) : la mer (infranchissable)
- jour 9 · 22 h · 😕 3.1 h de marche pour vendre herbes (Herboristerie)
- jour 10 · 6 h · — matin du jour 10 : 18 œufs d'or, faim 65, fatigue 100, sac : 6 herbes
- jour 10 · 7 h · Tu prends la commande : 5 minerai de fer à livrer à La forge du quai avant la fin du jour 12 (20 œufs d'or pièce).
- jour 10 · 7 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 10 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 13 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 16 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 10 · 18 h · je vends 6 herbes à L'étal de Alan (5 l'unité environ)
- jour 11 · 0 h · 😕 3.2 h de marche pour acheter à manger (Le marché du comptoir)
- jour 11 · 0 h · 😕 Le marché du comptoir a fermé quand je suis arrivé
- jour 11 · 4 h · 😕 3.3 h de marche pour dormir à la taverne
- jour 11 · 12 h · — matin du jour 11 : 34 œufs d'or, faim 15, fatigue 100, sac : vide
- jour 11 · 12 h · 😕 j'ai faim (15) et je ne trouve rien à manger (34 œufs d'or)
- jour 11 · 15 h · 😕 3.2 h de marche pour récolter minerai de fer
- jour 11 · 15 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 11 · 17 h · j'achète 3 poisson aux herbes (L'étal de Alan)
- jour 11 · 17 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 6 h · — matin du jour 12 : 14 œufs d'or, faim 45, fatigue 100, sac : 1 plat_poisson
- jour 12 · 6 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 9 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 12 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 12 · 15 h · 😕 récolter minerai de fer d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 13 · 0 h · Commande ratée : 5 minerai de fer pour La forge du quai (pas livrée avant la fin du jour 12).
- jour 13 · 6 h · — matin du jour 13 : 12 œufs d'or, faim 35, fatigue 100, sac : vide

</details>

## voleur de poule (île 1)

**Ressentis**

- « la poule volée » au jour 2, 22 h, après ~7 min de jeu.
- « la poule vendue » au jour 3, 9 h, après ~8 min de jeu.
- J'ai souvent eu faim (2 fois en 2 jours).
- J'ai dormi par terre 3 nuits sur 3.
- Je suis resté coincé 9 fois en marchant.
- J'ai passé 85 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre voler la poule à Morgane (à 0.5 de lui depuis une heure) — vers (19.75 ; 63.37) : un bâtiment (porte fermée pour moi), dans Le palais flottant (la reine, la cour, l'intendance, le trésor)
- je n'arrive pas à atteindre livrer Atelier de l'outilleur (à 66.6 de lui depuis une heure) — vers (25.58 ; 63.31) : la mer (infranchissable)
- je n'arrive pas à atteindre livrer Atelier de l'outilleur (à 66.6 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable) (2 fois)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.57 ; 63.26) : la mer (infranchissable)
- je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 1 · 7 h · Tu prends la commande : 2 bûche à livrer à Atelier de l'outilleur avant la fin du jour 3 (2 œufs d'or pièce).
- jour 1 · 7 h · — matin du jour 1 : 0 œufs d'or, faim 78, fatigue 95, sac : 2 pain
- jour 1 · 13 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 1 · 18 h · Tu t'arrêtes de travailler : +1 🪵 bûche.
- jour 2 · 4 h · 🐞 je n'arrive pas à atteindre voler la poule à Morgane (à 0.5 de lui depuis une heure) — vers (19.75 ; 63.37) : un bâtiment (porte fermée pour moi), dans Le palais flottant (la reine, la cour, l'intendance, le trésor)
- jour 2 · 4 h · 😕 6.1 h de marche pour voler la poule à Morgane
- jour 2 · 4 h · — matin du jour 2 : 0 œufs d'or, faim 43, fatigue 0, sac : 2 pain, 2 buche
- jour 2 · 9 h · Tu as dormi par terre : tu te reposes mal.
- jour 2 · 11 h · 🐞 je n'arrive pas à atteindre livrer Atelier de l'outilleur (à 66.6 de lui depuis une heure) — vers (25.58 ; 63.31) : la mer (infranchissable)
- jour 2 · 11 h · 😕 2.1 h de marche pour livrer Atelier de l'outilleur
- jour 2 · 12 h · 🐞 je n'arrive pas à atteindre livrer Atelier de l'outilleur (à 66.6 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable)
- jour 2 · 16 h · Tu as dormi par terre : tu te reposes mal.
- jour 2 · 17 h · 🐞 je n'arrive pas à atteindre livrer Atelier de l'outilleur (à 66.6 de lui depuis une heure) — vers (25.56 ; 63.53) : la mer (infranchissable)
- jour 2 · 22 h · Tu prends la poule ! Elle pondra pour toi chaque matin… mais on va la chercher. Personne ne t'a vu.
- jour 2 · 22 h · ⭐ la poule volée
- jour 3 · 6 h · 🐔 La poule a pondu : +60 œufs d'or.
- jour 3 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 3 · 6 h · — matin du jour 3 : 60 œufs d'or, faim 40, fatigue 60, sac : 1 pain, 2 buche, 1 poule
- jour 3 · 8 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 77.6 de lui depuis une heure) — vers (25.57 ; 63.26) : la mer (infranchissable)
- jour 3 · 8 h · 😕 2.0 h de marche pour vendre la poule au roi Aldric
- jour 3 · 9 h · 🐞 je n'arrive pas à atteindre vendre la poule au roi Aldric (à 78.2 de lui depuis une heure) — vers (25.57 ; 63.53) : la mer (infranchissable)
- jour 3 · 9 h · Tu vends la poule au roi Morgane : 273 œufs d'or.
- jour 3 · 9 h · ⭐ la poule vendue

</details>

## voleur de poule (île 2)

**Ressentis**

- « la poule volée » au jour 11, 2 h, après ~36 min de jeu.
- « la poule vendue » au jour 11, 6 h, après ~36 min de jeu.
- Pendant 10 jours d'affilée, rien n'a avancé.
- J'ai dormi par terre 14 nuits sur 14.
- Je suis resté coincé 12 fois en marchant.
- Un garde m'a arrêté 8 fois.
- J'ai été assommé 2 fois.
- J'ai passé 93 % de mon temps à marcher.

**Bugs**

- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.23) : un bâtiment (porte fermée pour moi), dans La salle du trône
- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.15 ; 10.23) : un bâtiment, dans La salle du trône (2 fois)
- je n'arrive pas à atteindre récolter bûche (à 7.4 de lui depuis une heure) — vers (58.63 ; 33.54) : la roche (infranchissable)
- je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.15 ; 10.23) : un bâtiment (porte fermée pour moi), dans La salle du trône
- je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.16 ; 10.23) : un bâtiment, dans La salle du trône (2 fois)
- je n'arrive pas à atteindre récolter bûche (à 17.1 de lui depuis une heure) — vers (50.16 ; 10.23) : un bâtiment, dans La salle du trône
- je n'arrive pas à atteindre voler la poule à Bohémond (à 1.1 de lui depuis une heure) — vers (50.18 ; 10.22) : un bâtiment, dans La salle du trône
- je n'arrive pas à atteindre récolter bûche (à 17.1 de lui depuis une heure) — vers (50.18 ; 10.22) : un bâtiment, dans La salle du trône
- je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.5 de lui depuis une heure) — vers (33.33 ; 24.33) : la roche (infranchissable)
- je n'arrive pas à atteindre voler la poule à Bohémond (à 22.7 de lui depuis une heure) — vers (33.15 ; 24.23) : la montagne

<details><summary>Le journal (les 60 dernières lignes)</summary>

- jour 8 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 13 h · 🐞 je n'arrive pas à atteindre récolter bûche (à 17.1 de lui depuis une heure) — vers (50.18 ; 10.22) : un bâtiment, dans La salle du trône
- jour 8 · 13 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 15 h · 😕 2.9 h de marche pour récolter bûche
- jour 8 · 15 h · 😕 récolter bûche d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 8 · 16 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 8 · 21 h · 😕 5.0 h de marche pour dormir près de la taverne
- jour 9 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 9 · 6 h · — matin du jour 9 : 0 œufs d'or, faim 0, fatigue 60, sac : vide
- jour 9 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 7 h · 😕 récolter bûche d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 8 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 8 h · 😕 récolter bûche d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 9 h · 😕 récolter bûche d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 10 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 10 h · 😕 récolter bûche d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 11 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 11 h · 😕 récolter bûche d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 12 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 12 h · 😕 récolter bûche d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 13 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 16 h · Tu as dormi par terre : tu te reposes mal.
- jour 9 · 16 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 16 h · 😕 récolter bûche d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 17 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 17 h · 😕 récolter bûche d'ici le soir ne rapporterait rien (le panneau dit ≈ 0)
- jour 9 · 18 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 9 · 21 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 0 h · Commande ratée : 2 bûche pour Atelier de l'outilleur (pas livrée avant la fin du jour 9).
- jour 10 · 6 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 0.8 de lui depuis une heure) — vers (50.16 ; 10.23) : un bâtiment, dans La salle du trône
- jour 10 · 6 h · 😕 8.2 h de marche pour voler la poule à Bohémond
- jour 10 · 6 h · Tu crochètes la porte (Atelier de tissage)… Quelqu'un t'a entendu !
- jour 10 · 7 h · ★ Le garde Brunehaut sait ce que tu as fait (un vol) : tu es recherché dans le royaume (montagnes).
- jour 10 · 7 h · 😕 un garde me somme de me rendre : Tu te rends. On te prend tout ce que tu portais. Tu n'es plus recherché ici.
- jour 10 · 9 h · Tu crochètes la porte (Maison Martelot)… Quelqu'un t'a entendu !
- jour 10 · 9 h · ★ Le garde Clotilde sait ce que tu as fait (un vol) : tu es recherché dans le royaume (montagnes).
- jour 10 · 9 h · 😕 un garde me somme de me rendre : Tu te rends. On te prend tout ce que tu portais. Tu n'es plus recherché ici.
- jour 10 · 9 h · — matin du jour 10 : 0 œufs d'or, faim 0, fatigue 0, sac : vide
- jour 10 · 9 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 14 h · Tu as dormi par terre : tu te reposes mal.
- jour 10 · 14 h · 😕 un garde me somme de me rendre : Tu te rends. On te prend tout ce que tu portais. Tu n'es plus recherché ici.
- jour 10 · 14 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 17 h · 😕 3.4 h de marche pour récolter herbes
- jour 10 · 19 h · Tu t'arrêtes de travailler : +1 🌿 herbes.
- jour 10 · 20 h · 🐞 je n'arrive pas à atteindre vendre herbes (Atelier de tissage) (à 17.5 de lui depuis une heure) — vers (33.33 ; 24.33) : la roche (infranchissable)
- jour 10 · 20 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 10 · 23 h · 🐞 je n'arrive pas à atteindre voler la poule à Bohémond (à 22.7 de lui depuis une heure) — vers (33.15 ; 24.23) : la montagne
- jour 11 · 1 h · 😕 2.7 h de marche pour la porte de La salle du trône
- jour 11 · 1 h · Tu crochètes la porte (La salle du trône)… Quelqu'un t'a entendu !
- jour 11 · 2 h · Tu prends la poule ! Elle pondra pour toi chaque matin… mais on va la chercher. Personne ne t'a vu.
- jour 11 · 2 h · ⭐ la poule volée
- jour 11 · 2 h · — matin du jour 11 : 0 œufs d'or, faim 0, fatigue 3, sac : 1 herbes, 1 poule
- jour 11 · 2 h · 😕 j'ai faim (0) et je ne trouve rien à manger (0 œufs d'or)
- jour 11 · 4 h · ★ Le garde Odo sait ce que tu as fait (un vol) : tu es recherché dans le royaume (montagnes).
- jour 11 · 6 h · 🐔 La poule a pondu : +60 œufs d'or.
- jour 11 · 6 h · Tu as dormi par terre : tu te reposes mal.
- jour 11 · 6 h · 😕 j'ai faim (0) et je ne trouve rien à manger (60 œufs d'or)
- jour 11 · 6 h · Tu vends la poule au roi Bohémond : 375 œufs d'or.
- jour 11 · 6 h · ⭐ la poule vendue

</details>