---
name: pixel-art
description: Dessiner, corriger ou assembler le pixel art de Grand Theft Poule (bâtiments, objets, décors de la v0.4). À lire avant de toucher à une image du jeu ou de montrer un essai à l'utilisateur.
---

# Le pixel art de Grand Theft Poule

**La référence est le style de l'utilisateur**, celui de son jeu HatHome (dépôt public `GuillaumeCharvolin/HatHome`, `HatHome/Image/`, fait avec Alexis Comsis). Aucun pack extérieur. Les pièces : `scripts/dessin/pieces.py` ; les planches : `art/`.

## Le style
- **Contour noir pur**, fermé, autour de chaque pièce.
- **Coins coupés à 45°**, formes géométriques simples ; peu de courbes.
- **Trois tons par matière** : base, une bande claire fine en haut à gauche, une bande sombre plus large en bas à droite. Des bandes nettes, jamais de dégradé ni de trame.
- **Pas de texture** : un mur est un aplat. Le détail vient des pièces posées dessus (fenêtre, poutre, enseigne).
- Couleurs vives et profondes, prises dans HatHome (table `T` de `pieces.py`).
- Ombre au sol : un aplat noir transparent, simple.
- L'échelle : un personnage fait 96 px de haut, une porte 100.

## La boucle de travail
1. Claude dessine une planche (PNG en taille réelle, fond transparent) ; l'utilisateur la corrige et la renvoie à la même taille.
2. **Le rose vif `#FF00FF` veut dire** : « c'est faux ici, corrige ».
3. Au retour, comparer pixel par pixel avec la planche d'origine, dire ce qui a changé, reporter la correction dans **la pièce** (donc partout où elle sert) et écrire la règle ici. La version corrigée devient la source.
4. Bâtir plus grand avec les pièces corrigées : les lieux uniques naissent de la disposition, pas d'un dessin géant.

## La perspective : elle se calcule
- Chaque pièce a un **pied au sol (Y)** et une **hauteur (Z)** ; à l'écran, `y = Y - Z`. Au même endroit de l'écran, le point le plus haut cache l'autre.
- Donc un mur latéral passe **devant** le bas de la tour du fond, et **derrière** la tour de devant ; une cheminée du pan avant passe devant le faîte.
- Les murs qui se rejoignent ont la même hauteur. L'ombre part du pied, à droite, sur le sol seulement.

## Avant de montrer un essai
Regarder l'image agrandie, zone par zone, à côté d'un personnage de HatHome :
1. À chaque croisement, laquelle des deux pièces est devant, et pourquoi ?
2. Un contour ouvert, un pixel perdu, une fente ?
3. Un objet coupé, collé au voisin ou décentré ?
4. La lumière va-t-elle partout dans le même sens ?
5. Y a-t-il un détail qui ne sert à rien ? L'enlever.

Dire ce qui reste faible. Un nouveau refus = une nouvelle règle ici.
