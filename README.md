# MexicanoJokerRoyal

Bac à sable médiéval en 2D vue du dessus : une île, trois royaumes, et des « Jokers » qui jouent avec les mêmes règles que toi.
Le design est dans `docs/GDD.md`.

## Lancer le jeu

Il faut [Node.js](https://nodejs.org) (version 20 ou plus).

```bash
npm install
npm run dev
```

Puis ouvrir l'adresse affichée (en général http://localhost:5173) dans le navigateur.

## Commandes en jeu

| Touche | Action |
|---|---|
| Flèches, ZQSD ou WASD | Se déplacer |
| T | Vitesse du temps (×1, ×10, ×60) |
| Tab | Panneau de debug (ce que fait chaque PNJ) |

## Options de test dans l'adresse

- `?jour=3&heure=10` : démarrer à un jour et une heure donnés.
- `?x=31&y=21` : démarrer à une position de la carte (ici, la place du village).
- `?debug` : panneau de debug ouvert.

Exemple : http://localhost:5173/?jour=5&heure=20&x=31&y=18 (la fête à la taverne).
