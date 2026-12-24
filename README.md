# Grand Theft Poule

Un jeu médiéval vu de dessus, où l'on débarque sans rien dans un monde qui vit sans nous. Un projet personnel, développé sur le temps libre.

## Les versions
| Version | Ce que c'est | Jouer | Branche |
|---|---|---|---|
| **v0.1, le MVP** | un village, vingt habitants, des rumeurs, trois chemins vers le trône | [jouer](https://guillaumecharvolin.github.io/GrandTheftPoule/) | [`main`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/main) (figée) |
| **v0.2, le MVP terminé** | le même village, plus lisible : le carnet, les témoins, les ambitions | [jouer](https://guillaumecharvolin.github.io/GrandTheftPoule/v0.2/) | [`v0.2`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/v0.2) (figée) |
| **v0.3, l'île** | un autre jeu : trois royaumes, 150 habitants, une économie ; on peut devenir n'importe qui | [jouer](https://guillaumecharvolin.github.io/GrandTheftPoule/v0.3/) | [`v0.3`](https://github.com/GuillaumeCharvolin/GrandTheftPoule/tree/v0.3) (terminée) |
| **v0.4** | la même île, en pixel art animé, avec des royaumes qu'on bâtit | à venir | — |

**Pour découvrir le jeu, prends la v0.3.** Cette branche (`main`) garde la toute première version ; le travail se fait ailleurs.

---

# La v0.1 : un village, un trône

Un étranger débarque dans un village et doit en devenir roi : en volant, en mentant, en faisant circuler des rumeurs… ou en se faisant aimer. La question posée : **des rumeurs et des mensonges qui circulent vraiment font-ils un jeu amusant ?** La réponse est dans le [bilan de la v0.2](https://github.com/GuillaumeCharvolin/GrandTheftPoule/blob/v0.2/docs/bilan-v0.2.md).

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
| E | Prendre (objet au sol, coffre, ou la bourse de quelqu'un devant toi) |
| R | Poser l'objet en main (du poison sur un plat l'empoisonne) |
| Espace | Attaquer avec l'objet en main (à mains nues : bousculer) |
| F | Parler : demander, dire (vrai ou faux), proposer |
| C | Changer d'objet en main |
| T | Vitesse du temps (×1, ×10, ×60) |
| Tab | Ce que fait chaque habitant |

Pour tester, dans l'adresse : `?jour=3&heure=10`, `?x=31&y=21`, `?or=30`, `?objet=epee,dague,poison`, `?vitesse=10`, `?debug`.

## Les documents
- `docs/GDD.md` : le jeu tel qu'il était imaginé.
- `docs/bilan-mvp.md` : ce qui marchait, ce qui ne marchait pas.
- `docs/journal-design.md` : les décisions, dans l'ordre.
