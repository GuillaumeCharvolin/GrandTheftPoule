# Refonte — la méthode et le plan des séances

> Décision (après le bilan de la v0.2) : on repart de l'idée de base, on simplifie les systèmes, et on **conçoit tout avant de coder**, en résolvant en amont ce qui poserait problème. Ensuite, de grosses séances de code.
> **Décision de l'utilisateur (séance 2)** : pas de nouveau MVP. On conçoit **tout** le jeu en détail (tous les rôles, tous les PNJ, tous les lieux, toutes les interactions entre systèmes), on fait **un plan d'implémentation complet**, puis on construit d'un bloc, et on teste le royaume complet. Le temps de code est du côté de Claude ; le problème de la v0.2 était la conception au fil de l'eau.
> Sources reprises : `GDD.md`, `journal-design.md` (Q1 à Q26 et suivantes), `bilan-v0.2.md`, le brainstorm de `idees-en-vrac.md`, `carte-systemes.md`.

> **Décision de l'utilisateur (V1)** : on conçoit d'abord **la version ultime du jeu (la « v10 »)**, où tout fonctionne parfaitement ensemble ; **ensuite seulement, on écrème** les idées pour la v1 (code v0.3). Une idée de simplification se note « V1 ? » au lieu de remplacer l'idée complète.

## 1. Les règles du jeu (pour nous)

1. **Trois niveaux de conception**, tous écrits et validés **avant** l'implémentation :
   - `01-vision.md` : une page, l'expérience visée ;
   - `systemes.md` : une page, chaque système en une phrase + son canal d'information ;
   - une **fiche** par système (règle, cas limites, **interactions avec les autres systèmes**, chiffres).
2. **Chaque mécanique tient en une phrase**, dit ce que voit le joueur, et passe **la liste des interactions** (`carte-systemes.md`). Sinon, on simplifie.
3. **Des conventions de jeu connues** plutôt que la réalité (étoiles de recherche à la *GTA*, point d'exclamation des témoins, déguisement à la *Hitman*) ; chaque **triche** est écrite noir sur blanc.
4. **Ce qu'on ne voit pas n'existe pas** : toute règle a une manifestation à l'écran.
5. **Claude dit « c'est un choix de ma part »** quand il propose une règle ou un chiffre, et conteste une demande qui complique.
6. **Ordre** : conception complète → **parties écrites** (on joue le jeu sur le papier : plusieurs scénarios du début à la fin, pour trouver les trous avant de coder) → plan d'implémentation → construction d'un bloc → test par un joueur neuf sans explication.

## 2. Les séances (dans l'ordre : d'abord ce qui traverse tout)

| # | Séance | Ce qu'on tranche | État |
|---|---|---|---|
| 1 | **La vision** | L'expérience, le joueur, le ton, ce qu'on ne fera pas | fait (`01-vision.md`) |
| 2 | **Le monde à l'échelle 1** | Combien de villages / royaumes pour la première version, la carte, le rythme du temps (journées plus courtes, un événement par jour) | fait : la carte v4 (`cartes/`) ; la semaine à jours fixes est remplacée par la vie organique |
| 3 | **L'information** | La table des canaux (yeux, voix, coureur, cloche, crieur…), qui sait quoi, les triches assumées, le garde absent | en partie : les yeux et le témoin (`10`), l'ardoise (`08`), la poule qui caquette (`13`) ; **reste à rassembler** |
| 4 | **Les PNJ** | Routines, états visibles (voit, dort, mange, ivre, distrait…), réactions immédiates, désirs simples (« X veut l'objet Y »), comment ils le disent ; **leurs interactions entre eux** (ce qui remplace les Jokers) ; les quêtes qu'ils proposent. **Commencée par les rôles, les rangs, les charges et les missions** (demande de l'utilisateur) | fait pour l'essentiel : `04`, `05`, `07`, `09`, `12`, et `contenu/pnj.json` |
| 5 | **Le personnage** | Savoir-faire appris auprès de maîtres, rang, or, possessions, alliés ; ce qu'on sait faire au départ ; la mort (Q19) | en partie : le joueur commence journalier (`08`, `09`), il progresse par les traits (`12`) ; **restent : ses gestes, la mort, le départ** |
| 6 | **Les outils et les objets** | La boîte à outils (bière, pain, poule, pomme, farine, vêtements…), leurs effets, où on les trouve | en partie : ressources, recettes, outils, vêtements (`05`, `06`) ; **restent : les objets du joueur (bière, cadeaux…)** |
| 7 | **La loi et le crime** | Ce qui est un crime, le témoin qui court, l'alerte, le bannissement, la vigilance ; le meurtre (trois règles) | fait (`10`) |
| 8 | **Le social** | Les avis (paliers en mots), parler, demander, alliés ; ce qu'on garde des rumeurs | en partie : relations et traits (`07`, `12`) ; **reste : parler, ce qu'on peut demander** |
| 9 | **La maison et l'économie** | Travailler, acheter une maison, stocker, cultiver ; prix ; d'où vient l'or | en partie (`06`, `07`, `11`, `13` : l'œuf) ; **restent : les équations et les chiffres** |
| 10 | **Les ambitions** | Monter en rang (règle simple, chemins libres), devenir roi, héros, marchand ; la chaise musicale | en partie : places, chevalier, piste pour devenir roi (`09`, `13`) |
| 11 | **Les quêtes** | La réserve de quêtes écrites à la main : leur forme, qui les donne, comment on les résout librement, les récompenses (les Jokers sont abandonnés : voir séance 4) | en partie : l'ardoise des commandes (`08`) |
| 12 | **L'interface** | Carnet, carte, indications, ce qui s'affiche (sans mur de texte) | à faire |
| — | **La vie organique** (ajoutée, V1) | Besoins, moyens, ressources, paliers, nourritures, artisans, or, prix : `06-vie-organique.md` ; les règles de décision : `07-decisions.md` | en cours |
| B1 | **Brainstorm : bandits, lois, justice** (demandé par l'utilisateur) | Où et comment les bandits vendent, volent, recrutent ; les crimes ; la justice | fait (`10-hors-la-loi-justice.md`) |
| B4 | **Brainstorm : les marchands et le village marchand** (demandé par l'utilisateur) | Leur routine, leur village, ce qu'ils font quand on les vole | fait : **la guilde, son comptoir, l'échelle des marchands** (`11-marchands.md`) |
| B2 | **Brainstorm : missions journalières et taverne** | Le travail à la journée, ce que voit le joueur, comment on monte | fait : **l'ardoise des commandes** (`08-taverne-journaliers.md`) |
| B3 | **Brainstorm : l'organicité du royaume** | Qui attribue ce qui est libre, qui décide quoi (intendant, capitaine, roi), le renouvellement de la population, citoyen ↔ bandit | fait (`09-organicite-royaume.md`) |
| B5 | **Brainstorm : les traits** (demandé par l'utilisateur) | La liste, d'où ils viennent, comment on les gagne ou les apprend, ce qu'ils changent ; plus de quatre par personnage, visibles | fait, à détailler avec les équations (`12-traits.md`) |
| B6 | **Brainstorm : le roi, la poule aux œufs d'or, les conflits** | La poule, ce que décide un roi, la guerre et la paix | en cours (`13-roi-poule-conflits.md`) |
| — | **Le joueur et l'information** | Ce que fait le joueur, ses rôles, sa liberté ; le HUD, les bulles, le carnet, le graphe des relations | fait (`14-joueur-information.md`) |
| B7 | **Brainstorm : les ambitions** | Les échelles, devenir roi, les hauts faits, le chef de bande, les ambitions des PNJ | en cours (`15-ambitions.md`) |
| 13 | **Synthèse** | `systemes.md`, les parties écrites, le plan d'implémentation complet | **en cours : `systemes.md` (la synthèse, la revue de cohérence, le plan d'attaque)** |

## 3. Ce qu'on reprend de la v0.2 (proposition, à confirmer séance par séance)

| Garder | Simplifier | Retirer |
|---|---|---|
| La carte, les déplacements, les portes ; la vue en rectangle et les yeux des témoins ; les routines ; les objets, les poches, la bière, le pain, la dague dans le dos, 0 PV = assommé ; la chaise musicale ; le carnet ; la sauvegarde de l'aube ; les tests et le testeur automatique | Les avis (paliers en mots) ; le témoin (il crie et court prévenir) ; la justice (alerte, amende, cachot, bannissement) ; le trésor et la paie | Les rumeurs abstraites, le dossier de preuves, les procès, les démentis ; le vote, le coup d'État et le soulèvement codés ; les panneaux de discussion chargés |

## 4. Où ranger les informations (pour les retrouver et les réutiliser)

- **Un fichier par séance** (`01-vision.md`, `02-monde.md`, `03-information.md`…) : les décisions, en tête ; les questions ouvertes, en bas. Le tableau ci-dessus sert de sommaire.
- **Le contenu en données** (`docs/refonte/contenu/`) : les royaumes, les lieux, les rôles, les PNJ, les événements, les quêtes, les objets, écrits dans un format structuré et lisible (YAML), **un fichier par type**. Le code les lira directement à l'implémentation : on n'écrit le contenu qu'une fois.
- **Les cartes** : dessinées par l'utilisateur (voir les outils proposés en séance 2), rangées dans `docs/refonte/cartes/`.
- `journal-design.md` continue de tracer les décisions dans l'ordre ; `idees-en-vrac.md` garde ce qui n'est pas tranché.
