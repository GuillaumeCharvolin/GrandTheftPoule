# Architecture du code

> Document court, à garder à jour quand la structure change.

## Principe

**La simulation est séparée de l'affichage.**

- `src/sim/` : toute la logique du jeu, en TypeScript pur. **Aucune dépendance à Phaser.** Elle avance par pas de temps fixes et peut tourner sans écran (tests, simulation accélérée de plusieurs jours).
- `src/game/` : l'affichage et les entrées clavier, avec Phaser. Il lit l'état de la simulation et le dessine ; il envoie les intentions du joueur à la simulation.
- `src/data/` : le contenu (carte du village, habitants, routines). Modifier le village = modifier ces fichiers, pas le code.

```
 clavier ─▶ game/ (Phaser) ──intentions──▶ sim/ (logique pure) ◀── data/ (contenu)
                 ▲                              │
                 └────────── état du monde ─────┘
```

## Modules de la simulation

| Module | Rôle |
|---|---|
| `time.ts` | Horloge : 1 journée = 600 s réelles, semaine de 5 jours, phases (aube, journée, soir, nuit). |
| `map.ts` | Grille de tuiles (marchable ou non), lecture de la carte ASCII, calcul de chemin (A*). |
| `character.ts` | Un personnage (joueur, PNJ ou Joker) : position, orientation, classe, rang, maison, PV, inventaire, tenue… |
| `routines.ts` | Ce que chaque classe doit faire selon le jour et l'heure, y compris les événements de la semaine. |
| `npc.ts` | Le « cerveau » des PNJ ordinaires : suivre la routine, se déplacer. |
| `world.ts` | L'état complet du monde et la boucle `step(dt)`. |
| `rng.ts` | Hasard reproductible (graine), pour rejouer exactement une partie dans les tests. |
| `items.ts` | Les objets : au sol, portés, ou coffres ; propriétaire de chaque objet. |
| `actions.ts` | Les verbes (prendre, poser, attaquer, acheter/vendre) et les événements qu'ils produisent. Le crime (vol, meurtre…) est déduit de l'objet et du contexte. |
| `perception.ts` | Qui voit quoi : champ de vision, nuit, murs, sommeil ; coup dans le dos. |

À venir (incréments suivants) : `memory.ts` (faits, rumeurs), `justice.ts` (statut légal), `joker.ts` (IA par objectif).

## Incréments prévus pour le MVP

1. ✅ **Le village vivant** : carte, horloge, 20 PNJ qui suivent leurs routines et la semaine ; le joueur se promène.
2. ✅ **Les verbes et les témoins** : prendre, poser, attaquer, acheter ; qui voit quoi ; réactions (fuite, combat) ; dîner du roi et succession ; mort du joueur.
3. **Mémoire et rumeurs** : faits mémorisés, échanges à la taverne, statut légal et gardes.
4. **Parler** : menu en arborescence (demander, dire, proposer).
5. **Le Joker** : arrivée par la plage, objectif « devenir le plus riche », traces.

## Commandes

```bash
npm install        # une seule fois
npm run dev        # lance le jeu, puis ouvrir l'adresse affichée dans le navigateur
npm test           # tests automatiques de la simulation
npm run build      # version distribuable dans dist/
```
