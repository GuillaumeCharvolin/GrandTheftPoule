# Reprise (passation entre deux conversations, 13/12/2026)

> La conversation précédente était devenue trop longue (le contexte se perdait). Ce fichier dit où on en est **et ce qui reste en suspens**. Le reste est dans les documents habituels (`CLAUDE.md`, `docs/jeu/`, `docs/journal.md`, `docs/feuille-de-route.md`, `docs/retours-v2.md`).

## Fait et en ligne (branche `v0.3`, déployé)
- **Les étapes 1 à 5** de la feuille de route : les routes vivantes (marchands libres, escorte payée, quatre lieux d'embuscade par camp), les monstres, voir et éclairer (lumières, guet, quart de nuit), les petits objets (butins, abris, épave = plage d'échouage, puits = marché), la carte qui se découvre (lieux cachés).
- **Les retours de test** de l'utilisateur sur ces étapes (T1 à T19, `retours-v2.md`), tous corrigés ; puis : les monstres attaquent peu importe la distance (l'antre n'est qu'un lieu d'apparition).
- **Arrêt avant la guilde**, comme demandé.

## Réponses du 13/12 (deuxième conversation)
1. **Les marchands** : **tous les marchands choisissent où aller poser leur étal** (ceux de place compris). Pas encore fait.
2. **La cotisation de la guilde** : **retirée** (fait).
3. **L'audit du code** : l'utilisateur veut **un audit plus complet** (« ça avance de moins en moins vite ») : **`docs/audit-complet.md`** (le diagnostic en 12 causes, et un tronc commun en six étapes, sans changer le jeu). **Ses quatre questions (§ 5) attendent la réponse de l'utilisateur** ; rien n'est commencé.

## Le tronc commun (décidé le 13/12 : les nouveautés en pause)
- **Étape 1 (une seule fiche) : faite. Étape 2 (un seul cerveau, une seule façon de suivre) : faite** (le détail : `docs/journal.md`). L'utilisateur rejoue après les étapes 2 et 3.
- **Étape 3 (des actions communes) : faite** (la touche E = une seule liste d'actions à portée, `src/sim/ici.ts` ; la faim et la réaction aux coups communes ; l'embuscade et les retours T20-T28). **Étape 4 (l'agenda) : faite** (`REGLAGES.agenda`). **Question à l'utilisateur, sans réponse** : les suites de la famine (un PNJ affamé perd sa forme et meurt de faim ; le joueur, seulement plus lent). **Étape 5 (lieux et capacités tirés des données) : faite** (`lieux.ts` : royaumes, sièges, casernes, tavernes, camps ; `capacites.ts` ; la famine pour tous, décidé). **Suite : étape 6** (le ménage : distances et plages horaires dans `reglages.ts`, commentaires d'histoire vers le journal, fichiers plus courts, tests sur plusieurs graines), puis la mise à jour des fiches de `docs/jeu/` (décidé : à la fin), puis reprendre les nouveautés (les marchands qui posent leur étal, la guilde).

## Ensuite (décidé par l'utilisateur, avant l'audit complet : l'ordre sera peut-être revu)
1. **L'audit du carnet** (avec l'utilisateur : le carnet est revenu à l'ancien, la carte y est redevenue petite).
2. **L'audit des journées des PNJ** (« la phase schedule » : les horaires des marchands, des gardes, etc.).
3. **Ses tests de jeu.**
4. Puis **la guilde** (un impôt bien plus bas ; elle doit payer ses gardes).

## Pour travailler
- `npm test` dure ~1 min 30 (réduit le 13/12 : le terrain se construit 9 fois plus vite, les chemins un tiers plus vite, et les simulations de l'économie sont dans `npm run test:longs`). Tests longs : les lancer sur une **copie** du dépôt (`tar` vers le scratchpad, `node_modules` en lien) pour pouvoir continuer à coder pendant ce temps ; `rsync` n'est pas installé.
- Un changement de règle change les tirages au hasard des tests : un test peut « casser » sur un bug qui existait déjà (deux fois cette semaine). Chercher la cause, ne pas assouplir le test.
