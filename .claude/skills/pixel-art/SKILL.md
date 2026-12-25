---
name: pixel-art
description: Fabriquer, réparer ou assembler du pixel art pour Grand Theft Poule (bâtiments, décors, scènes d'essai de la v0.4). À lire avant de toucher à une image du jeu ou de montrer un essai à l'utilisateur.
---

# Le pixel art de Grand Theft Poule

Chaque règle vient d'un refus de l'utilisateur. Code de l'essai : `scripts/essais-v0.4/` (`scene.py`).

## La méthode
1. **Ne pas dessiner un bâtiment de zéro par des formules** : c'est ce qui fait « AI slop ». Partir de vraies pièces (le pack de référence, ou de petites images générées par l'utilisateur) et les réparer, les répéter, les assembler.
2. **Agrandir en répétant** : chercher la période du motif (la plus petite différence entre une ligne et la même décalée), jamais étirer.
3. Ne jamais mettre un pack sous licence dans le dépôt, qui est public.

## Les planches corrigées par l'utilisateur
1. Claude fabrique une planche de pièces (PNG en taille réelle, fond transparent) ; l'utilisateur la corrige et la renvoie à la même taille.
2. **Le rose vif `#FF00FF` veut dire** : « c'est faux ici, corrige » (l'utilisateur ne sait pas ou ne veut pas le faire).
3. Au retour, comparer pixel par pixel avec la planche d'origine, dire ce qui a changé, reporter la correction dans **la pièce** (donc partout où elle sert, dans tous les royaumes) et écrire la règle ici.
4. La version corrigée devient la source ; ne jamais repartir de l'ancienne.

## La perspective : elle se calcule, elle ne se décide pas à l'œil
- Chaque pièce a un **pied au sol (Y)** et une **hauteur (Z)** ; à l'écran, `y = Y - Z`.
- Au même endroit de l'écran, **le point le plus haut cache l'autre**. Façade : `Z = Y du pied - y`. Dessus : `Z = hauteur`.
- Donc un mur latéral **passe devant** le bas de la tour du fond, et **derrière** la tour de devant.
- Les murs qui se rejoignent ont la même hauteur. Un pied de tour est rond : il avance au milieu.
- Une ombre part du pied, sa longueur dépend de la hauteur, elle tombe à droite et seulement sur le sol.

## Le dessin
- Un contour sombre autour de chaque pièce, sans trou, et là où deux pièces se touchent.
- Soleil à gauche : pan gauche clair, pan droit sombre, sur toutes les pièces.
- Tout est centré sur son axe ; rien n'est coupé ni collé au voisin (fenêtre et poteau, créneau et tour).
- Un grand bâtiment montre sa profondeur : toits qui fuient, chemins de ronde, cour.
- Une même matière a les mêmes couleurs partout ; peu de tons ; aucun détail au hasard.
- Une seule taille de pixel : pas d'agrandissement ni de rotation libre d'une pièce.

## Avant de montrer un essai
Rendre l'image en ×3, la regarder zone par zone, et répondre par écrit :
1. À chaque croisement de deux pièces, laquelle est devant, et pourquoi (pied, hauteur) ?
2. Reste-t-il un contour ouvert, un pixel perdu, une fente où l'on voit l'herbe ?
3. Un objet est-il coupé, caché à moitié ou posé sur ce qu'il ne devrait pas toucher ?
4. La lumière et les ombres vont-elles toutes dans le même sens ?
5. À côté d'une pièce du pack, laquelle fait fausse ? La refaire.

Dire à l'utilisateur ce qui reste faible. Un nouveau refus = une nouvelle règle ici.
