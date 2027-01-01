# Le tutoriel : le quai du continent

> Conception écrite, commencée le 1/1/2027 (le chemin : `docs/journal.md`, « Chantier : le tutoriel »). **Rien n'est encore dans le jeu.**
> **Décidé** : il se passe sur un quai du continent, avant l'île. **Tout le reste est proposé par Claude, à valider.**

## En bref
Après la légende, le héros est sur un petit quai, fauché. Il travaille, mange, dort, puis achète sa barque. Deux demi-journées de jeu, **de 5 à 10 minutes** (calculé d'après les réglages, à vérifier en jouant). Aucune leçon à part : **c'est le vrai jeu, en tout petit**.

## Pourquoi il part (proposé)
**Faire fortune.** Sur le quai, on paie en **pièces** ; sur Belle-Plume, même le pain se paie en or. L'aubergiste le raconte une fois, et c'est tout. Personne ne parle de voler la poule, ni ne donne de mission : le joueur reste libre de la vouloir ou non.
- **Les pièces ne valent rien sur l'île.** Ce qui reste après l'achat de la barque ne sert plus. Il arrive donc sans un œuf d'or, comme aujourd'hui, et **la poule reste la seule source d'or**.
- Il garde ce qu'il a dans ses poches (six cases), et ce qu'il a appris.

## Le lieu (proposé)
Un quai, une auberge et son étal, un petit bois, une barque à vendre. Quatre personnes : l'aubergiste, qui tient l'auberge ; quelqu'un à l'étal ; un pêcheur, à qui est la barque ; un journalier qui coupe du bois (on apprend aussi en le regardant faire). Sans roi, sans garde, sans impôt : j'utilise la mécanique du comptoir (`aUnRoi`, son auberge, son étal qui achète et vend de tout).

## Ce qu'on apprend, dans l'ordre (proposé)
L'ordre vient du besoin : chaque chose s'apprend quand elle devient utile. Il débarque sur le quai à 14 h, un peu faim, avec deux pains.

| | Ce qu'il veut | Ce qu'il apprend | D'où ça vient |
|---|---|---|---|
| 1 | savoir où il est | marcher, parler (E) | j'utilise la mécanique des discussions |
| 2 | la barque ; il n'a pas de quoi | le prix, donc le but | acheter une barque : **nouvelle mécanique** |
| 3 | des pièces | récolter : tenir E, la barre, « +1 » | j'utilise la mécanique des gestes |
| 4 | vendre son bois | commercer à l'étal | j'utilise la mécanique des boutiques |
| 5 | ne plus avoir faim | manger (R), racheter du pain | j'utilise la mécanique de la faim |
| 6 | passer la nuit | payer un lit, choisir ses heures | j'utilise la mécanique du sommeil |
| 7 | gagner plus | le matin, prendre une commande à l'ardoise et la livrer | j'utilise la mécanique de l'ardoise |
| 8 | partir | payer le pêcheur, monter dans la barque | nouvelle mécanique (la 2) |

**L'ordre n'est pas imposé** : qui coupe assez de bois part sans prendre de commande ; qui vole la bourse du pêcheur (V, la mécanique du vol) peut payer avec. On ne bloque rien.
**Pas sur le quai** : se battre, crocheter, les places, les maisons, les embuscades. Ça s'apprend sur l'île, au moment où ça arrive.

## Comment on l'apprend, sans pavés (proposé)
1. **La ligne du bas** dit déjà ce que fait E ici (j'utilise `ici.ts`).
2. **La touche au bon moment** (nouvelle mécanique) : la première fois qu'un geste est possible, sa touche s'affiche en grand au-dessus du héros ; faite une fois, elle ne revient plus. **Une règle générale** : elle sert aussi sur l'île (voler, frapper, crocheter), sans tutoriel à part.
3. **« Où aller ensuite »**, dans le carnet, rappelle le but : « Gagner de quoi acheter la barque (il te manque 9 pièces) » (j'utilise la mécanique des étapes, avec une étape de plus).
4. **Les gens** disent une phrase courte, jamais une touche.

Textes prévus, sans jeu de mots, faciles à traduire :
- L'aubergiste : « Belle-Plume ? Là-bas, même le pain se paie en or. »
- Le pêcheur : « La barque est à vendre. Quinze pièces, et elle est à toi. » (le prix suivra le réglage)
- L'étal : « Du bois ? J'en achète toujours. »
- En partant : « Garde tes pièces. Là-bas, personne n'en veut. »

## Le passer (proposé)
À « nouvelle partie », après la légende : **« Commencer sur le quai »** ou **« Partir tout de suite »**. Le second mène droit à la barque, avec deux pains : le départ d'aujourd'hui. Sur le quai, la pause (Échap) propose aussi de partir. Les mêmes choix dès la première partie.

## Le prologue
Planches 1 à 14, **le quai**, puis la planche 15 (la barque) et le titre. Qui passe le quai voit le film d'une traite, comme aujourd'hui. Aucune planche ni aucun texte ne change ; il faut seulement pouvoir couper le film après la 14.

## À dessiner (après validation)
- Le quai et son ponton, l'auberge (dehors et dedans), l'étal, le petit bois, la barque à vendre. Partir des pièces déjà acceptées (pontons, barques, étals, arbres). Aucun drapeau de royaume.
- Quatre personnes, avec des têtes et des vêtements déjà validés.
- Les grandes touches au-dessus du héros ; l'icône de la pièce.

## À coder (après validation)
- **Un endroit à part**, hors de la carte de l'île. La feuille de route prévoit déjà « entrer dans un bâtiment = changer d'endroit » : faire la même pièce pour les deux. Aujourd'hui, le code lit une seule carte, à beaucoup d'endroits : c'est le gros du travail.
- L'île se crée à l'arrivée, à 6 h ; le joueur y passe avec sa fiche, sans ses pièces.
- La monnaie a un nom selon l'endroit (pièces, œufs d'or). Les mots « œufs d'or » sont écrits en dur dans une centaine de lignes.
- Acheter la barque au pêcheur, de la main à la main ; la touche au bon moment ; l'étape du carnet ; les deux choix au départ et celui de la pause ; la sauvegarde sur le quai.
- « Le naufragé » disparaît des textes (déjà prévu).
- Avant de coder : les arêtes dans `liens.md`. Le prix de la barque et la durée se règlent en simulant.

## Plus tard
Les maîtres (`docs/idees-en-vrac.md`) : pour les techniques avancées, sur l'île. Pas décidé.
