# Reprise (passation entre deux conversations, 13/12/2026)

> La conversation précédente était devenue trop longue (le contexte se perdait). Ce fichier dit où on en est **et ce qui reste en suspens**. Le reste est dans les documents habituels (`CLAUDE.md`, `docs/jeu/`, `docs/journal.md`, `docs/feuille-de-route.md`, `docs/retours-v2.md`).

## Fait et en ligne (branche `v0.3`, déployé)
- **Les étapes 1 à 5** de la feuille de route : les routes vivantes (marchands libres, escorte payée, quatre lieux d'embuscade par camp), les monstres, voir et éclairer (lumières, guet, quart de nuit), les petits objets (butins, abris, épave = plage d'échouage, puits = marché), la carte qui se découvre (lieux cachés).
- **Les retours de test** de l'utilisateur sur ces étapes (T1 à T19, `retours-v2.md`), tous corrigés ; puis : les monstres attaquent peu importe la distance (l'antre n'est qu'un lieu d'apparition).
- **Arrêt avant la guilde**, comme demandé.

## En suspens : des questions posées à l'utilisateur, sans réponse
1. **Les marchands** (la dernière discussion) : aujourd'hui, les 3 marchands libres (Ysengrin, Ermeline, Pacôme) n'ont **pas** d'étal à eux : ils revendent aux étals des 3 marchands de place (Perrine, Mahiet, Alan) et leur rachètent. L'utilisateur avait répondu « **tous les marchands ont leur étal** » ; Claude l'a mal lu (« les marchands de place gardent le leur »). À trancher :
   - le marchand libre pose-t-il **son propre étal** là où il arrive, et vend-il lui-même aux habitants ?
   - les marchands de place restent-ils chez eux, ou **tous les marchands choisissent-ils** où aller poser leur étal ?
2. **La « cotisation de la guilde »** : un reste provisoire de la v0.8 (10 % de la bourse des marchands libres, pris à distance tous les 5 jours). Claude propose de la retirer en attendant la vraie guilde. Pas encore de réponse.
3. **L'audit du code** (`docs/audit-code.md`) : rien n'est changé. L'ordre proposé attend son accord (d'abord les règles « rien à distance » touchées, puis une seule fonction « suivre quelqu'un », un code pour chaque activité au lieu de lire son texte, puis tirer de la carte ce qui est écrit en dur).

## Ensuite (décidé par l'utilisateur)
1. **L'audit du carnet** (avec l'utilisateur : le carnet est revenu à l'ancien, la carte y est redevenue petite).
2. **L'audit des journées des PNJ** (« la phase schedule » : les horaires des marchands, des gardes, etc.).
3. **Ses tests de jeu.**
4. Puis **la guilde** (un impôt bien plus bas ; elle doit payer ses gardes).

## Pour travailler
- Tests longs : les lancer sur une **copie** du dépôt (`tar` vers le scratchpad, `node_modules` en lien) pour pouvoir continuer à coder pendant ce temps ; `rsync` n'est pas installé.
- Un changement de règle change les tirages au hasard des tests : un test peut « casser » sur un bug qui existait déjà (deux fois cette semaine). Chercher la cause, ne pas assouplir le test.
