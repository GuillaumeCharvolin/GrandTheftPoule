# Le jeu tel qu'il est aujourd'hui (ce dossier fait foi)

> Ce dossier décrit **ce que fait le code**, système par système. Les chiffres ne sont pas recopiés ici : ils vivent dans
> `src/sim/reglages.ts` (chacun avec son calcul en commentaire) ; une fiche dit seulement **quel réglage** compte.
> L'histoire des décisions (pourquoi, quand, qui) est dans `docs/journal.md` (avant la V2 : l'historique git).

## Comment s'en servir (Claude)
Le jeu est un graphe : un système en touche d'autres. Pour travailler sur un système :
1. **`noyau.md`** : toujours (les règles communes à tous : la présence, les missions, les courses, les places, rien à distance, le temps). La plupart des bugs viennent de là.
2. **La fiche du système.**
3. **Ses arêtes dans `liens.md`**, puis, dans les fiches voisines, seulement les règles que ces arêtes désignent.
4. **Avant d'ajouter une mécanique** : écrire ses arêtes dans `liens.md` (ce qu'elle touche, la règle, le test qui la vérifie), puis coder.
5. **Après** : mettre la fiche à jour (règles, fichiers, provisoire). Une fiche reste courte (moins de 10 Ko).

## Les fiches
| Fiche | Le système | Le code |
|---|---|---|
| `vision.md` | le jeu en une page : ce qu'on veut, ce qu'on ne fait pas | — |
| `narration.md` | l'histoire de l'île et le prologue (pas encore dans le jeu) | — |
| `tutoriel.md` | le tutoriel, sur un quai du continent (pas encore dans le jeu) | — |
| `noyau.md` | **le tronc commun** (la fiche, le cerveau, la marche, la touche E, l'agenda, les lieux, les capacités), les règles communes | `fiche.ts`, `cerveau.ts`, `marcher.ts`, `ici.ts`, `lieux.ts`, `capacites.ts`, `mots.ts`, `presence.ts`, `monde.ts` (`unPas`), `temps.ts`, `reglages.ts` (`agenda`, `plages`, `portees`) |
| `liens.md` | **le graphe** : chaque arête entre deux systèmes, sa règle, son test | — |
| `monde.md` | l'île, le terrain, les chemins, la vue, la nuit, les panneaux | `terrain.ts`, `chemins.ts`, `marcher.ts`, `vue.ts`, `lumieres.ts`, `lieux.ts`, `regions.ts`, `geo.ts`, `donnees.ts` ; l'éditeur : `src/editeur/` |
| `habitants.md` | les 153 PNJ, leur journée, le cerveau (réaction > mission > course > journée), le placeur | `habitants.ts`, `placeur.ts` |
| `economie.md` | les objets, récolter, fabriquer, les boutiques, les prix, la faim, la paie, l'impôt, l'or | `objets.ts`, `production.ts`, `economie.ts`, `marchands.ts`, `courses.ts`, `garder.ts`, `depots.ts` |
| `commandes-chantiers.md` | l'ardoise des commandes, la louée, les chantiers | `ardoise.ts`, `chantiers.ts` |
| `societe.md` | les âges, la mort et l'héritage, les maisons, les couples, les naissances, les places | `societe/` |
| `gens.md` | les traits, les relations, parler, le carnet | `traits.ts`, `relations.ts`, `dialogue.ts`, `carnet.ts`, `graphe.ts`, `etapes.ts` |
| `pouvoir.md` | le roi, l'intendant (l'impôt), la paie, le capitaine (l'armurerie, les escortes), les marchands | `societe/pouvoir.ts`, `societe/intendance.ts`, `societe/escortes.ts` |
| `loi.md` | les crimes, les témoins, les étoiles, les gardes, le vol, le combat, les monstres, à qui c'est, les contenants | `loi.ts`, `combat.ts`, `monstres.ts`, `propriete.ts`, `contenants.ts`, `reserves.ts` |
| `bandes.md` | les bandits : le camp et son coffre, entrer, l'embuscade, le butin, le chef et le duel | `bandes.ts`, `embuscades.ts`, `garder.ts` |
| `poule-cour.md` | la poule aux œufs d'or, l'usure, la cour (adoubement, mariage, vote) | `poule.ts`, `cour.ts` |
| `guerre.md` | les rois, la guerre, les raids, les prisonniers, la paix | `guerre.ts` |
| `joueur.md` | ce que fait le joueur, ses rôles et ses ordres, l'interface, la triche, la sauvegarde, les scénarios | `joueur.ts`, `ordres.ts`, `sauvegarde.ts`, `scenarios.ts`, `src/game/` |
| (`docs/bots/LISEZMOI.md`) | les joueurs automatiques : ils jouent les routes avec les gestes du joueur et écrivent leurs ressentis | `src/bots/` |
