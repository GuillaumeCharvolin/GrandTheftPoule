# Grand Theft Poule — mémoire du projet

Jeu vidéo perso (RPG médiéval systémique, vu de dessus), développé sur le temps libre avec Claude Code. **Langue de travail : français.**

## Où on en est
- **Lire d'abord `docs/feuille-de-route.md`** : le seul document « à faire » (où on en est, l'ordre décidé, les questions posées à l'utilisateur et restées sans réponse). Quand une chose est faite, l'en retirer.
- **La v0.3 est close** (24/12/2026), sur la branche **`v0.3`** (en ligne : https://guillaumecharvolin.github.io/GrandTheftPoule/v0.3/).
- **On travaille sur la v0.4, branche `v0.4`** (commencée le 25/12/2026) : la carte et les graphismes. **Les dessins d'abord, hors du jeu** (`art/`, `scripts/dessin/`, le skill `pixel-art`) ; ne pas toucher au code du jeu avant que l'utilisateur le dise. Où on en est : la feuille de route, ⓪.
- **Décidé** : les fonctionnalités d'abord (« qu'elles soient organiques et marchent bien »). **La v0.3 : le joueur peut devenir n'importe qui** ; **la v0.4 refait la carte et les graphismes** (pixel art, dans le style de l'utilisateur) ; **l'équilibrage de l'économie vient après**.

## Comment on travaille
- **Claude écrit le code** ; l'utilisateur joue et dit ce qui marche ou non (il ne veut pas entrer dans le code). Il juge le rythme, la lisibilité, le ton, la difficulté, le dessin ; **Claude fixe les chiffres** et les règle en simulant.
- **Règles de conception** (`docs/jeu/vision.md`) : organique avant tout ; **pas de règle « triche »** qui force l'équilibre ; **rien à distance** (l'argent et les objets passent de main en main, sur place) ; **une règle logique générale plutôt que des cas particuliers** ; les œufs d'or ne se coupent pas. **En cas de doute sur un choix de design : s'arrêter et demander.**
- **Le jeu et l'île s'appellent Belle-Plume**, sous-titre **« Rien n'est écrit... »** (*Nothing Is Written*) (décidé, 1/1/2027 ; pas encore changé dans le jeu). **Deux langues, français et anglais, à terme** ; pour l'instant, seulement le français (`docs/jeu/vision.md`).
- **Pas de rustine** (décidé, 13/12/2026) : une fonctionnalité se construit sur ce qui existe (le tronc commun : `docs/jeu/noyau.md` §1), même si c'est plus long. **Si une rustine (un cas particulier, un code à part) semble nécessaire : s'arrêter et demander à l'utilisateur.**
- **En proposant une idée, dire d'où elle vient** (décidé, 24/12/2026) : chaque point porte **« nouvelle mécanique »** ou **« j'utilise la mécanique de… »** (vérifiée dans le code, pas supposée). Unifier des mécaniques existantes vaut encore mieux qu'en ajouter une.
- **Le tronc commun est fait** (déc. 2026 ; ses pièces : `docs/jeu/noyau.md` §1). **Une nouveauté se construit dessus** : la fiche (`fiche.ts`), le cerveau (`cerveau.ts` : codes, `reagir`, `confier`), la marche (`marcher.ts` : suivre, `arriveA`), la touche E (`ici.ts`), l'agenda (`REGLAGES.agenda`, `plages`, `portees`), les lieux (`lieux.ts`), les capacités (`capacites.ts`), les mots (`mots.ts`). **Vérifier qu'un ménage ne change rien** : comparer l'île simulée dix jours avant et après.
- **Ne pas faire que simuler** : relire le code et anticiper les bugs, qui viennent surtout des interactions entre systèmes.
- **Toute décision de design** s'écrit dans `docs/journal.md` (question, réponse, ce qui est fait) et, si elle change le jeu, dans la fiche du système (`docs/jeu/`).
- **À chaque lot livré** : des **scénarios de test dans le jeu** (`src/sim/scenarios.ts` : F2 puis L, ou `?scenario=…`, vérifiés par `tests/scenarios.ts`), et leurs **liens complets** dans le compte rendu.
- **Les joueurs automatiques** (`npm run bots`, `docs/bots/LISEZMOI.md`) : ils jouent les routes avec les gestes du joueur et écrivent leurs ressentis et les bugs dans `docs/bots/rapport.md`. Après un lot qui touche au joueur, **seulement les routes concernées, une fois, à la fin** (`BOTS_ROUTES=bande npm run bots`) ; toutes les routes, seulement si l'utilisateur le demande. Du rapport, ne lire que « En bref » et la route concernée.
- **Des tests légers** (décidé, 24/12/2026 : « on parle d'un jeu vidéo, pas d'un service critique ») : pendant le travail, seulement les fichiers de test du système touché (`npx vitest run tests/bandits`) ; **avant de pousser, une seule fois** `npm test` (~1 min 40) et `npm run typecheck`. `npm run test:tout` (les tests lents, `tests/lent.ts`) : seulement si le lot touche à la guerre, aux chantiers, à la poule ou à la sauvegarde. L'île avant/après : seulement si le lot change la vie des PNJ.
- **Économiser les tokens** : ce qui coûte, c'est la longueur de la conversation, relue à chaque action. Grouper les commandes, chercher (`grep`) plutôt que lire des fichiers entiers, n'afficher d'une simulation que son résumé. À la fin d'un gros lot, proposer à l'utilisateur de commencer le suivant dans une nouvelle conversation (tout est dans `docs/`).
- Les longues simulations (`npm run test:longs`, `tests/longs/`) **ne se lancent plus** (décidé, 21/12 : l'économie se vérifie à court terme, avec `npm test` et quelques jours d'île simulée ; le long terme viendra avec le volet économie). Les tests longs rendent la main (`await` dans les boucles ; `tests/respirer.ts`), sinon la CI de GitHub coupe (« Timeout calling onTaskUpdate »).

- **Dessiner** (décidé, 27/12/2026) : lire le skill `pixel-art`, d'abord **les fautes qui reviennent, en tête de `SKILL.md`**, puis **`critiques.md`** (ses critiques par cause, les façons de faire qui marchent ou ratent) ; **partir d'une pièce déjà acceptée** (`art/reserve/`, `scripts/dessin/reserve.py`) ; avant de montrer, `controle.py`, `loupe.py`, et corriger soi-même les trois points qu'il toucherait. Une critique nouvelle va dans `critiques.md`, une pièce acceptée dans `reserve.py`.

## Les documents (lire seulement ce qu'il faut)
- **`docs/jeu/` fait foi** : le jeu tel qu'il est, système par système (`LISEZMOI.md` dit comment s'en servir). **Toujours `noyau.md`** (les règles communes : présence, missions, courses, places, rien à distance, l'or, l'horloge de la journée), puis la fiche du système, puis **ses arêtes dans `liens.md`** (le graphe des systèmes : chaque lien, sa règle, son test). **Avant d'ajouter une mécanique : écrire ses arêtes dans `liens.md`.** Une fiche reste sous 10 Ko.
- `docs/feuille-de-route.md` (ce qui reste, les questions ouvertes), `docs/journal.md` (les décisions depuis la V1, dans l'ordre), `docs/idees-en-vrac.md` (les idées de l'utilisateur, pas encore décidées).
- **`docs/donnees/`** : les données que le code lit (une seule source) : `contenu/pnj.json` (tous les PNJ et maisons ; `node scripts/pnj-recap.mjs` → `pnj.md`), `cartes/carte.json` (une seule carte, retouchée par l'utilisateur avec l'éditeur ; `node scripts/appliquer-cartes.mjs <fichier>` met la sienne dans le jeu).
- **Pas de nouveau document à part** (audit, reprise, retours, questions) : un audit ou des retours se rangent dans la feuille de route (ce qui reste) et le journal (ce qui est décidé et fait). L'ancien (le MVP, la conception de la V1, les audits) est dans l'historique git.

## Technique
- TypeScript + Phaser 3, Vite, Vitest. `src/sim/` = logique pure (jamais d'import de Phaser), `src/game/` = affichage. **Tous les chiffres dans `src/sim/reglages.ts`** (avec leur calcul en commentaire). La carte des fichiers par système : `docs/jeu/LISEZMOI.md`.
- Captures d'écran : `node scripts/screenshot.cjs <url> <png>`. Diagnostic de l'économie : `LONGS=1 JOURS=300 npx vitest run tests/longs/economie` ; plusieurs vies : `LONGS=1 VIES_JOURS=1000 npx vitest run tests/longs/vies` ; l'audit : `AUDIT_JOURS=150 npx vitest run tests/audit.test.ts`.

## Les versions en ligne
- **`main` = la dernière version terminée** (décidé par l'utilisateur, 1/1/2027) : aujourd'hui la v0.3. **Quand la v0.4 sera terminée, elle deviendra `main`**, et sa branche restera, figée. Ne rien développer sur `main` : le travail en cours se fait sur `v0.4`.
- **Chaque version reste jouable dans le navigateur** : `main` → https://guillaumecharvolin.github.io/GrandTheftPoule/ ; la v0.1 → …/v0.1/ ; la v0.2 → …/v0.2/ ; la v0.3 → …/v0.3/. **La branche `MVP` garde les deux premières** : ses fichiers sont la v0.2, et la v0.1 est dans son historique (le commit `c4c0623`, que `pages.yml` construit).
- `.github/workflows/pages.yml` reconstruit tout le site à chaque push sur `main` (ou à la main : `gh workflow run pages.yml --repo GuillaumeCharvolin/GrandTheftPoule --ref main`) ; 5 minutes environ. C'est le fichier de `main` qui compte ; garder le même sur les autres branches. **La mise en ligne ne lance pas les tests** (décidé) : les lancer ici avant de pousser.
- **Pour passer une version sur `main`** : mettre `main` au contenu exact de la branche terminée par un commit de fusion (jamais de push forcé), ajouter la version à `pages.yml`, et changer le tableau des versions dans le README de chaque branche.

## Contexte utilisateur
Deux machines : PC Windows (jeu) et PC Ubuntu (code). GitHub est le point central.
