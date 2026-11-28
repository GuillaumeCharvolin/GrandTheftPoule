# Grand Theft Poule

Bac à sable médiéval en 2D vue du dessus : un étranger débarque dans un village qui vit sa vie, et doit devenir roi en volant, mentant, faisant circuler des rumeurs… ou en se faisant aimer.

**Jouer** : https://guillaumecharvolin.github.io/GrandTheftPoule/ (mis en ligne automatiquement à chaque push sur `main`).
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
| E | Prendre (objet au sol, coffre, ou la bourse de quelqu'un devant toi) |
| R | Poser l'objet en main (poison sur un plat = l'empoisonner) |
| Espace | Attaquer avec l'objet en main (à mains nues : bousculer) |
| F | Parler : demander, dire (du bien, du mal, un fait vrai ou faux), proposer (or, objet, ton aide, acheter, vendre) |
| C | Changer d'objet en main |
| T | Vitesse du temps (×1, ×10, ×60) |
| Tab | Panneau de debug (ce que fait chaque PNJ) |

## Options de test dans l'adresse

- `?jour=3&heure=10` : démarrer à un jour et une heure donnés.
- `?x=31&y=21` : démarrer à une position de la carte (ici, la place du village).
- `?debug` : panneau de debug ouvert.
- `?or=30` : démarrer avec de l'or.
- `?objet=epee,dague,poison` : démarrer avec des objets.
- `?vitesse=10` : démarrer avec le temps accéléré (1, 10 ou 60).

Exemple : http://localhost:5173/?jour=5&heure=20&x=31&y=18 (la fête à la taverne).
