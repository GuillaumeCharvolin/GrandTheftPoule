# Grand Theft Poule, v0.4 : l'île en pixel art (en chantier)

Un RPG médiéval vu de dessus. Un naufragé débarque sans rien sur une île où trois royaumes, une guilde et des bandes de brigands vivent leur vie. Il peut devenir n'importe qui : pêcheur, marchand, garde, chef de bande… jusqu'au roi.

**[Jouer à la v0.3](https://guillaumecharvolin.github.io/GrandTheftPoule/v0.3/)**

## Les versions
| Version | Ce que c'est | Jouer | Branche |
|---|---|---|---|
| **v0.1, le MVP** | un village, vingt habitants, des rumeurs, trois chemins vers le trône | [jouer](https://guillaumecharvolin.github.io/GrandTheftPoule/v0.1/) | [`MVP`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/MVP) (figée) |
| **v0.2, le MVP terminé** | le même village, plus lisible : le carnet, les témoins, les ambitions | [jouer](https://guillaumecharvolin.github.io/GrandTheftPoule/v0.2/) | [`MVP`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/MVP) (figée) |
| **v0.3, l'île** | un autre jeu : trois royaumes, 150 habitants, une économie ; on peut devenir n'importe qui | [jouer](https://guillaumecharvolin.github.io/GrandTheftPoule/) | [`main`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/main), et [`v0.3`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/v0.3) (figée) |
| **v0.4** | la même île, en pixel art animé, avec des royaumes qu'on bâtit | à venir | [`v0.4`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/v0.4) (en chantier) |

## Ce qu'on y fait
- **La boucle** : récolter, vendre, dormir ; prendre une commande à la taverne, voyager, revendre plus cher ailleurs.
- **Monter** : une maison, un métier, une place à la cour, une bande, un trône.
- **Un monde qui tourne sans toi** : environ 150 habitants mangent, travaillent, se marient, votent, volent la poule aux œufs d'or et se font la guerre pour elle.

## Les commandes

| Touche | Action |
|---|---|
| ZQSD | Marcher |
| E | Agir : parler, récolter, entrer, acheter |
| Flèches | Choisir dans un menu |
| Tab | Le carnet (I, F, M, C, G, K : ses pages) |
| R / N | Manger / dormir |
| V / Espace | Voler / frapper |
| P | Pause (et copier la graine de sa partie) |
| F2 | Triche ; puis L : les scénarios de test |

## Lancer cette version chez soi
Il faut [Node.js](https://nodejs.org) 20 ou plus.

```bash
npm install
npm run dev
```

Puis ouvrir l'adresse affichée (en général http://localhost:5173).

L'éditeur de carte est à l'adresse `/editeur.html`.

## Où trouver quoi

| Question | Fichier |
|---|---|
| Qu'est-ce qu'on veut, et qu'est-ce qu'on ne fait pas ? | `docs/jeu/vision.md` |
| Que reste-t-il à faire, et à décider ? | `docs/feuille-de-route.md` |
| Pourquoi c'est comme ça ? | `docs/journal.md` |
| Comment marche tel système ? | `docs/jeu/` (commencer par `LISEZMOI.md`) |
| Qu'est-ce qui dépend de quoi ? | `docs/jeu/liens.md` |
| Les idées pas encore décidées | `docs/idees-en-vrac.md` |
| Les règles de travail avec Claude | `CLAUDE.md` |

## Le code
TypeScript, [Phaser 3](https://phaser.io), Vite, Vitest.

| Dossier | Contenu |
|---|---|
| `src/sim/` | le monde et ses règles, sans aucun affichage ; tous les chiffres dans `reglages.ts` |
| `src/game/` | l'affichage : l'île, les menus, le carnet |
| `src/editeur/` | l'éditeur de carte |
| `src/bots/` | les joueurs automatiques, qui jouent à notre place et disent ce qui coince |
| `docs/donnees/` | la carte et les habitants, que le code lit |

```bash
npm test
```

```bash
npm run typecheck
```
