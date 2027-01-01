# Grand Theft Poule, v0.2 : le MVP terminé

Un étranger débarque dans un village qui vit sa vie, et doit s'y faire une place : riche, aimé, craint… ou roi. **Cette version est figée** ; la suite est la v0.3.

## Les versions
| Version | Ce que c'est | Jouer | Branche |
|---|---|---|---|
| **v0.1, le MVP** | un village, vingt habitants, des rumeurs, trois chemins vers le trône | [jouer](https://guillaumecharvolin.github.io/GrandTheftPoule/v0.1/) | [`MVP`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/MVP) (figée) |
| **v0.2, le MVP terminé** | le même village, plus lisible : le carnet, les témoins, les ambitions | [jouer](https://guillaumecharvolin.github.io/GrandTheftPoule/v0.2/) | [`MVP`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/MVP) (figée) |
| **v0.3, l'île** | un autre jeu : trois royaumes, 150 habitants, une économie ; on peut devenir n'importe qui | [jouer](https://guillaumecharvolin.github.io/GrandTheftPoule/) | [`main`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/main), et [`v0.3`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/v0.3) (figée) |
| **v0.4** | la même île, en pixel art animé, avec des royaumes qu'on bâtit | à venir | [`v0.4`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/v0.4) (en chantier) |

## Ce qu'elle ajoute à la v0.1
Le même village, rendu lisible : le carnet (ce que tu sais, et de qui), les yeux des témoins, les cœurs quand on t'apprécie, les ambitions, les choix grisés avec leur raison.

## Ce qu'elle nous a appris
Les rumeurs étaient simulées, mais **le joueur ne les voyait pas** : elles ne changeaient que des nombres. D'où la règle de la v0.3 : « ce qu'on ne voit pas n'existe pas ». Tout est dans `docs/bilan-v0.2.md`.

## Lancer cette version chez soi
Il faut [Node.js](https://nodejs.org) 20 ou plus.

```bash
npm install
npm run dev
```

Puis ouvrir l'adresse affichée (en général http://localhost:5173).

## Les commandes

| Touche | Action |
|---|---|
| Flèches, ZQSD ou WASD | Se déplacer |
| E | Prendre, fouiller, voler |
| R | Poser l'objet en main |
| Espace | Attaquer (à mains nues : bousculer) |
| F | Parler |
| C / U | Changer d'objet / manger ou utiliser l'objet en main |
| Tab | Le carnet |
| N | Attendre |
| T (maintenir) | Accélérer le temps |
| B | Revenir en arrière |
| V | Voir ce que chacun voit |
| F2 | Triche : tout voir |

Pour tester, dans l'adresse : `?jour=3&heure=10`, `?x=31&y=21`, `?or=30`, `?objet=epee,dague`, `?debug`.

## Les documents
- `docs/bilan-v0.2.md` : le bilan, à lire en premier.
- `docs/v0.2.md` : ce qui était prévu. `docs/journal-design.md` : les décisions, dans l'ordre.
- `docs/refonte/` : la conception de l'île, devenue la v0.3. Dépassée : ce qui fait foi est dans `docs/jeu/`, sur la branche `v0.3`.
