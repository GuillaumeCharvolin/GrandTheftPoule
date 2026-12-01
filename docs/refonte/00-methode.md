# Refonte — la méthode et le plan des séances

> Décision (après le bilan de la v0.2) : on repart de l'idée de base, on simplifie les systèmes, et on **conçoit tout avant de coder**, en résolvant en amont ce qui poserait problème. Ensuite, de grosses séances de code.
> Sources reprises : `GDD.md`, `journal-design.md` (Q1 à Q26 et suivantes), `bilan-v0.2.md`, le brainstorm de `idees-en-vrac.md`, `carte-systemes.md`.

## 1. Les règles du jeu (pour nous)

1. **Trois niveaux de conception**, seuls les deux premiers sont figés avant de coder :
   - `01-vision.md` : une page, l'expérience visée ;
   - `02-systemes.md` : une page, chaque système en une phrase + son canal d'information ;
   - une **fiche** par système (une demi-page : règle, cas limites, interactions, chiffres), écrite et validée **avant** de le coder.
2. **Chaque mécanique tient en une phrase**, dit ce que voit le joueur, et passe **la liste des interactions** (`carte-systemes.md`). Sinon, on simplifie.
3. **Des conventions de jeu connues** plutôt que la réalité (étoiles de recherche à la *GTA*, point d'exclamation des témoins, déguisement à la *Hitman*) ; chaque **triche** est écrite noir sur blanc.
4. **Ce qu'on ne voit pas n'existe pas** : toute règle a une manifestation à l'écran.
5. **Claude dit « c'est un choix de ma part »** quand il propose une règle ou un chiffre, et conteste une demande qui complique.
6. **Ordre de construction** : une tranche fine qui touche tous les systèmes (version la plus simple, jouable de bout en bout), **test des 20 minutes** par un joueur neuf sans explication, puis on approfondit un système à la fois.

## 2. Les séances (dans l'ordre : d'abord ce qui traverse tout)

| # | Séance | Ce qu'on tranche | État |
|---|---|---|---|
| 1 | **La vision** | L'expérience, le joueur, le ton, ce qu'on ne fera pas | fait (`01-vision.md`) |
| 2 | **Le monde à l'échelle 1** | Combien de villages / royaumes pour la première version, la carte, le rythme du temps (journées plus courtes, un événement par jour) | en cours (`02-monde.md`) |
| 3 | **L'information** | La table des canaux (yeux, voix, coureur, cloche, crieur…), qui sait quoi, les triches assumées, le garde absent | |
| 4 | **Les PNJ** | Routines, états visibles (voit, dort, mange, ivre, distrait…), réactions immédiates, désirs simples (« X veut l'objet Y »), comment ils le disent ; **leurs interactions entre eux** (ce qui remplace les Jokers) ; les quêtes qu'ils proposent | |
| 5 | **Le personnage** | Savoir-faire appris auprès de maîtres, rang, or, possessions, alliés ; ce qu'on sait faire au départ ; la mort (Q19) | |
| 6 | **Les outils et les objets** | La boîte à outils (bière, pain, poule, pomme, farine, vêtements…), leurs effets, où on les trouve | |
| 7 | **La loi et le crime** | Ce qui est un crime, le témoin qui court, l'alerte, le bannissement, la vigilance ; le meurtre (trois règles) | |
| 8 | **Le social** | Les avis (paliers en mots), parler, demander, alliés ; ce qu'on garde des rumeurs | |
| 9 | **La maison et l'économie** | Travailler, acheter une maison, stocker, cultiver ; prix ; d'où vient l'or | |
| 10 | **Les ambitions** | Monter en rang (règle simple, chemins libres), devenir roi, héros, marchand ; la chaise musicale | |
| 11 | **Les quêtes** | La réserve de quêtes écrites à la main : leur forme, qui les donne, comment on les résout librement, les récompenses (les Jokers sont abandonnés : voir séance 4) | |
| 12 | **L'interface** | Carnet, carte, indications, ce qui s'affiche (sans mur de texte) | |
| 13 | **Synthèse** | `02-systemes.md`, la tranche fine, l'ordre d'implémentation, le test des 20 minutes | |

## 3. Ce qu'on reprend de la v0.2 (proposition, à confirmer séance par séance)

| Garder | Simplifier | Retirer |
|---|---|---|
| La carte, les déplacements, les portes ; la vue en rectangle et les yeux des témoins ; les routines ; les objets, les poches, la bière, le pain, la dague dans le dos, 0 PV = assommé ; la chaise musicale ; le carnet ; la sauvegarde de l'aube ; les tests et le testeur automatique | Les avis (paliers en mots) ; le témoin (il crie et court prévenir) ; la justice (alerte, amende, cachot, bannissement) ; le trésor et la paie | Les rumeurs abstraites, le dossier de preuves, les procès, les démentis ; le vote, le coup d'État et le soulèvement codés ; les panneaux de discussion chargés |
