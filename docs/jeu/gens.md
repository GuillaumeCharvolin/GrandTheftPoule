# Les gens : les traits, les relations, parler, le carnet

**Code** : `traits.ts`, `relations.ts` (le graphe), `dialogue.ts` (parler, les lieux de savoir), `carnet.ts` (la mémoire du joueur) ; affichage : `src/game/carnet.ts` (Tab), `src/game/panneaux.ts` (le dialogue).
**Réglages** : `traits` (multiplicateurs, pratique), `relations` (affinités, heure ensemble, oubli, paliers, actes, donner), `bulle`.

## Les traits (« un mot qui change une règle déjà écrite » ; on l'a ou non ; il ne se perd pas)
- **Le métier** : « habile pêcheur » (récolte et transforme plus vite ; on le devient par la pratique, plus vite si l'on y a été élevé) ; « élevé chez des bergers ».
- **Le caractère** (des paires de contraires) : travailleur / paresseux, économe / dépensier, courageux / peureux, honnête / sans scrupules, sociable / solitaire, ambitieux / casanier, gourmand / sobre ; **le corps** : fort / frêle, vieux (à 40 ans) ; **l'histoire** : « a connu la faim », « a été ruiné ».
- Ils agissent sur le travail (`facteurTravail`), la faim, l'épargne, le combat (riposter ou fuir), les choix de place, l'avis des autres, la misère, la migration, la paix (l'endurance d'un roi). On naît avec un ou deux traits, souvent ceux d'un parent. Le joueur commence sans trait.

## Les relations (« à la RimWorld »)
- **Un avis de chacun sur chacun** (on ne connaît que ceux qu'on côtoie). L'avis de départ vient des traits (ce qui se ressemble s'assemble, les contraires se repoussent ; le sociable apprécie un peu tout le monde) ; il bouge **lentement** avec le temps passé ensemble, **d'un coup** avec les actes (donner à manger, frapper, commercer…) ; les souvenirs s'effacent chaque jour.
- **En mots** : ennemi, hostile, méfiant, connaissance, ami, proche.
- Le soir, ça se voit : deux amis boivent ensemble, deux ennemis se disputent.
- *Connu (à reprendre avec l'économie)* : sur des centaines de jours, tout le monde finit ami.

## Parler (E sur quelqu'un)
On voit son nom, son rôle, sa place, **ses traits**, ce qu'il pense de toi, ce qu'il fait, ce qui lui manque ; il parle de ses proches (le carnet se remplit) ; les actions qui ont un sens ici (grisées avec leur raison sinon) : commercer, ordres (si l'on est son chef), la cour, la poule, demander pardon. Une fois par jour, parler rapproche un peu.
- **Les lieux de savoir** : la taverne (contre une bière, le tavernier dit qui s'entend avec qui), l'intendance, la caserne, le comptoir.

## Le carnet (Tab) : une mémoire, pas un manuel
Il ne contient que ce qu'on a vu ou appris, avec où et quand (une information peut être vieille) : les gens, les liens entre eux, les lieux, **la carte qui se découvre** (ce qu'on voit, les panneaux qu'on lit), le journal, les commandes, les ambitions et les hauts faits. *Retours V2 : bien sur le principe, mais dur à utiliser (à refaire : onglets, clavier).*

## Tests
`tests/gens.test.ts` (les affinités, la pratique, les places aux bons candidats, les couples, le carnet qui se remplit).
