# Grand Theft Poule — mémoire du projet (ex-MexicanoJokerRoyal)

Jeu vidéo perso, développé sur le temps libre avec Claude Code.

## Phase actuelle : LA V1 EST CONSTRUITE (branche `v0.3`, en ligne à …/GrandTheftPoule/v0.3/) : l'utilisateur la teste en profondeur, puis grande relecture
- **La v0.2 est terminée** : c'était la version du MVP (« Un village »). **La V1 est conçue** (`docs/refonte/`, la synthèse `systemes.md` fait foi).
- **La suite suit `docs/refonte/feuille-de-route.md`** (validée) : un code neuf (en reprenant ce qui marche du MVP) sur une branche **`v0.3`**, mise en ligne à part ; étapes v0.3 l'île → v0.4 les habitants → v0.5 l'économie → v0.6 les familles et les places → v0.7 les gens → v0.8 le pouvoir et le commerce → v0.9 la loi et l'ombre → **V1** la poule et le prologue ; puis **V2** (la guerre, la guilde…).
- **Le rythme cible** (pour régler) : sa maison en 2 h de jeu, chevalier en 6 h, roi en 10 h. **La marche** (après l'essai de la v0.3) : 40 unités à la minute pour le joueur, 35 pour les PNJ (un royaume à ~1 min 30 du suivant).
- **Les œufs d'or ne se coupent pas** : tous les prix et échanges sont entiers. **Ce sont de petits œufs qu'on porte sur soi** (deux cents sur un riche, une dizaine sur un pauvre ; on dit « œufs d'or ») : 12 500 au départ, la poule en pond 60 par jour. **Les rendements (un par métier) et les prix de base sont écrits à la main** dans `reglages.ts`, avec leur calcul en commentaire (décidé : on raisonne une fois sur les besoins de l'île, x habitants mangent x, il y a x récoltants ; en jeu, récolte = rendement × outil × forme, **sans aucun lien avec ce qui se consomme** ; si la simulation montre trop d'une chose, on baisse son rendement de base). **Pas de règle « triche »** (l'utilisateur refuse les règles qui forcent l'équilibre : un récoltant qui s'arrête, une nature qui repousse de ce qu'on mange…) : en cas de doute sur un choix de design, **s'arrêter et demander**.
- **Les retours de la V1** : on les trie par lots (`docs/retours-v1.md`) ; le lot 1 est fait (voir et être vu, le confort, le comptoir, l'économie refondue) ; le lot 2 (« plus rien à distance ») est en cours : boutiques sans patron, étals des marchands, cadeau de naissance, demander à manger, paie portée par le capitaine, impôt là où passe l'intendant sont faits ; reste l'épée, les matières des chantiers, l'achat de maison, l'héritage, la poule usée (`refonte/seance-economie.md` §9). **Pas de transfert à distance** : l'argent et les objets passent de main en main, sur place.
- **On passe à la V2 (décidé)** : on développe les nouveautés (la guerre, la guilde, les ambitions, les paliers, les traits, les options du joueur), **l'équilibrage de l'économie plus tard** ; « que les fonctionnalités soient organiques et marchent bien ». Fait : la sauvegarde, le combat entre PNJ (comme le MVP), la guerre, le joueur roi ou capitaine. Ordre suivi : guilde → ambitions → paliers, traits, options → graphismes.
- **À reprendre plus tard : la lisibilité** (moins bonne que dans le MVP, d'après l'utilisateur).
- **Les chiffres** : Claude les fixe et les règle en simulant (un seul fichier de réglages) ; l'utilisateur juge le rythme, la lisibilité, le ton, la difficulté, le dessin (`feuille-de-route.md` §6).
- Les Jokers sont abandonnés (remplacés par des PNJ plus vivants).

## Historique : le MVP « Un village » (v0.1, v0.2)
- **Les versions en ligne** (`.github/workflows/pages.yml`, reconstruites à chaque push sur `main`, `v0.2` ou `v0.3` ; **le fichier doit être le même sur `v0.2` et `v0.3`**, sinon un push sur l'une efface l'autre du site) :
  - `main` = **v0.1 stable** (ne plus y toucher, sauf correction urgente, à reporter ensuite dans `v0.2`) → https://guillaumecharvolin.github.io/GrandTheftPoule/
  - `v0.2` = **le MVP terminé** (figé) → https://guillaumecharvolin.github.io/GrandTheftPoule/v0.2/
  - `v0.3` = **la V1 en construction** (tout le nouveau travail se fait ici) → https://guillaumecharvolin.github.io/GrandTheftPoule/v0.3/
  - ⚠️ **GitHub n'autorise la mise en ligne que depuis `main` et `v0.2`** (règle de l'environnement `github-pages`) : après un push sur `v0.3`, relancer la mise en ligne depuis `v0.2` (`gh workflow run pages.yml --ref v0.2`), qui construit aussi la v0.3. *(Ou ajouter `v0.3` aux branches autorisées : Settings → Environments → github-pages.)*
  - Spécification : `docs/v0.2.md`.
- Le design est formalisé dans `docs/` (GDD, village du MVP, architecture).
- Claude écrit le code ; l'utilisateur lance le jeu et dit ce qui marche ou non. Il ne veut pas entrer dans les détails du code.
- Avancer par incréments (voir `docs/architecture.md`), avec des tests automatiques de la simulation et des captures d'écran (`node scripts/screenshot.cjs <url> <png>`).
- Toute nouvelle décision de design reste consignée dans `docs/`.
- **À chaque incrément livré, donner des scénarios de test précis** (adresse de départ, actions, ce qu'il faut observer) et les ajouter à `docs/scenarios-test.md`.

## Technique
- TypeScript + Phaser 3, Vite, Vitest.
- `src/sim/` = logique pure (jamais d'import de Phaser), `src/game/` = affichage. **Les données viennent directement de `docs/refonte/`** (cartes, PNJ) : une seule source.
- **Tous les chiffres dans `src/sim/reglages.ts`.**
- Le code de la v0.3 est neuf (le MVP reste sur la branche `v0.2`). L'île : `src/sim/terrain.ts` construit le terrain case par case (1 case = 0,05 unité ≈ 55 cm) depuis les cartes ; `src/game/rendu.ts` le dessine par morceaux. Les habitants (v0.4) : `src/sim/habitants.ts` (le lit, le travail, la journée en règles « Quand · Si · Alors » avec leur raison) ; `src/sim/chemins.ts` (A* sur des cellules de 2 × 2 cases). L'économie (v0.5, refondue après la V1) : `src/sim/objets.ts` (le sac, les piles), `src/sim/production.ts` (les recettes, qui récolte quoi, ce que l'île consomme : la taille des boutiques et le stock « normal » des marchés), `src/sim/economie.ts` (boutiques, prix du jour, courses, faim, paie, impôt, poule) ; le test `tests/economie.test.ts` simule des centaines de jours (`JOURS=300 npx vitest run tests/economie.test.ts`) et affiche où est l'or. Les familles et les places (v0.6) : le dossier `src/sim/societe/` (`index.ts` règle la vie sociale heure par heure ; `commun.ts` les données, la création et les petits outils ; `places.ts` les annonces, la chaise musicale, la louée, les migrations ; `familles.ts` la mort et l'héritage, les maisons à vendre, les couples, les naissances, les lits de la taverne, les naufragés ; `pouvoir.ts` les chantiers, les marchands et l'ardoise, la tournée de l'impôt, la réserve de la garde), `src/sim/ardoise.ts` (les commandes) ; le placement des habitants se recalcule (`creerPlaceur`, `placer` dans `habitants.ts`) ; Les gens (v0.7) : `src/sim/traits.ts`, `src/sim/relations.ts` (le graphe), `src/sim/dialogue.ts`, `src/sim/carnet.ts` (le carnet du joueur), `src/game/carnet.ts` (son panneau, Tab) ; les panneaux sont calculés dans `terrain.ts` ; test `tests/gens.test.ts`. Le pouvoir et le commerce (v0.8) : `src/sim/chantiers.ts` et `societe/pouvoir.ts`. La loi et l'ombre (v0.9) : `src/sim/vue.ts` (qui voit quoi : le regard, le disque de vue, les murs ; la cible devant le joueur), `src/sim/loi.ts` (combat, crimes, témoins, étoiles, gardes, voler de dos), `src/sim/bandes.ts` (misère, retour, embuscades, arrestations) ; un pas de l'île : `unPas` dans `monde.ts` (les tests l'utilisent) ; ce que le joueur fait (récolter, acheter, l'ardoise, dormir, les panneaux, fabriquer) : `src/sim/joueur.ts`. La V1 : `src/sim/poule.ts` (la poule), `src/sim/cour.ts` (hauts faits, adoubement, mariage, succession), `prologue` dans `monde.ts` ; test `tests/poule.test.ts`. La V2 : `src/sim/sauvegarde.ts` (sauver / charger le monde, avec ses liens ; `src/game/stockage.ts` : IndexedDB), `src/sim/combat.ts` (le combat entre PNJ), `src/sim/guerre.ts` (les rois, la déclaration, les raids, les prisonniers, la paix), `src/sim/ordres.ts` (ce que le joueur roi ou capitaine ordonne) ; tests `sauvegarde`, `combat`, `guerre`, `ordres`. le test `tests/vies.test.ts` simule plusieurs vies (`VIES_JOURS=1000 npx vitest run tests/vies.test.ts`, `PAS`/`DES` pour plus de détails).
- Avant de pousser : `npm test`, `npm run typecheck`.

## Fichiers
- `docs/GDD.md` : Game Design Document (décisions validées).
- `docs/journal-design.md` : questions posées / réponses / réflexions, dans l'ordre.
- `docs/idees-en-vrac.md` : idées non tranchées, à rediscuter.
- `docs/mvp-village.md` : carte, habitants, routines et semaine du MVP.
- `docs/architecture.md` : structure du code et incréments.
- `docs/roles.md` : rôles, charges, missions, demandes, opinions, rumeurs, attentes.
- `docs/scenarios-test.md` : scénarios à jouer pour tester chaque incrément.
- `docs/scenarios-victoire.md` : deux parties complètes par chemin vers le trône.
- `docs/panneaux-discussion.md`, `docs/audit-indices.md` : le panneau de discussion, et l'indice de chaque mécanique.
- `docs/bilan-v0.2.md` : le bilan de la v0.2 et du MVP (ce qui marche, ce qui ne marche pas, pistes).
- `docs/carte-systemes.md` : **le jeu en une page** (chaque système : règle, canal d'information, chiffres) et la liste des interactions à vérifier avant d'ajouter une mécanique. À tenir à jour.
- **`docs/refonte/systemes.md` : LA SYNTHÈSE DE LA V1, qui fait foi** (chaque système, la revue de cohérence, les questions ouvertes, le plan d'attaque pour construire). À lire en premier avant de coder.
- **`docs/refonte/feuille-de-route.md` : la feuille de route vers la V1 puis la V2** (les étapes v0.3 à V1, ce qui est en V2).
- **Les tests de la V1** : `docs/retours-v1.md` (les retours de l'utilisateur, triés) ; `docs/retours-v2.md` (la grosse session de test de la V2, triée, avec les propositions) ; `docs/refonte/inventaire-mvp.md` (ce que le MVP savait faire et que la v0.3 a perdu) ; `docs/refonte/choix-provisoires.md` (toutes les simplifications de la V1, à garder, retirer ou repousser) ; `docs/refonte/seance-economie.md` (l'économie à revoir : diagnostic et questions).
- `docs/refonte/contenu/pnj.json` : **tous les PNJ et maisons de l'île** (données) ; `node scripts/pnj-recap.mjs` génère `pnj.md` (récapitulatif + vérifications). `docs/refonte/cartes/ile.json` : la carte (données) ; `node scripts/carte-ile.mjs` la dessine ; les sous-cartes (`plaines.json`, `port.json`, `montagnes.json`, `comptoir.json`, `camp-lac.json`, `camp-montagne.json`, `camp-foret.json`) se dessinent avec le même script (`node scripts/carte-ile.mjs docs/refonte/cartes/plaines.json`).
- `docs/refonte/` : **la conception de la V1** (la refonte) (après le bilan v0.2) : `00-methode.md` (la méthode et le plan des séances de conception), `01-vision.md` (la vision, une page), puis les systèmes et leurs fiches. On conçoit tout avant de coder.

## Contexte utilisateur
- Deux machines : PC Windows (gaming) et PC Ubuntu (code). GitHub = point central.
- Langue de travail : français.
