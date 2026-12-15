# Grand Theft Poule

RPG médiéval systémique, vu de dessus : un naufragé débarque sur une île où trois royaumes, une guilde et des bandes de brigands vivent leur vie ; il peut devenir n'importe qui, jusqu'au roi.

**Jouer** : https://guillaumecharvolin.github.io/GrandTheftPoule/v0.3/ (la version en cours).

## Lancer le jeu
Il faut [Node.js](https://nodejs.org) 20 ou plus.

```bash
npm install
npm run dev
```

Puis ouvrir l'adresse affichée (en général http://localhost:5173). L'éditeur de carte : `/editeur.html`.

## Pour travailler
- `npm test` (la non-régression), `npm run typecheck`, `npm run test:longs` (les longues simulations), `npm run bots` (les joueurs automatiques).
- Les règles du projet : `CLAUDE.md`. Le jeu, système par système : `docs/jeu/`. Ce qui reste : `docs/feuille-de-route.md`.
