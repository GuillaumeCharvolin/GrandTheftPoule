# Les gens : les traits, les relations, parler, le carnet

**Code** : `traits.ts`, `relations.ts` (le graphe), `dialogue.ts` (parler, les lieux de savoir), `carnet.ts` (la mémoire du joueur), `graphe.ts` (le graphe des gens), `etapes.ts` (où aller ensuite) ; affichage : `src/game/carnet.ts` (Tab), `src/game/panneaux.ts` (le dialogue).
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

## Le carnet : tout au même endroit (refait, déc. 2026)
**Sept pages, chacune avec sa touche** (entre crochets sur l'onglet ; la touche ouvre le carnet à sa page, la même le referme) : **Moi [Tab]** (ton état ; qui tu es ; **où aller ensuite** : deux ou trois étapes concrètes tirées de ta situation, ce qui presse d'abord — `etapes.ts`) · **Sac [I]** · **Fabriquer [F]** · **Carte [M]** (ce que tu as vu ; une loupe dit ce qu'il y a là) · **Commandes [C]** · **Les gens [G]** · **Le savoir [K]** (les lieux, les royaumes, les lieux de savoir). Le journal n'est plus montré (décidé : pas utile au joueur). En triche, M reste la carte de toute l'île.
**Les deux mains** (décidé : ZQSD d'une main, les flèches de l'autre) : Q / D (ou Tab) changent de page ; les flèches choisissent (une case, une recette, un endroit, une personne) ou font défiler ; Z / S zooment ; E agit (manger, boire, fabriquer). Les touches de triche G et K sont devenues X (les murs) et Y (devenir roi).
**Les gens : un graphe, comme un pokédex** (décidé : il donne **la vérité**, pour donner envie de parler à tout le monde — `graphe.ts`) : ceux que tu as rencontrés, par royaume et par camp, toi au milieu ; **les importants que tu n'as pas encore rencontrés en gris** (rois, capitaines, intendants, chefs de bande) ; entre les rencontrés, **les vrais liens** (en couple, proches, amis, hostile, ennemis) ; la personne choisie : sa fiche (rôle, traits, ce qu'elle pense de toi, ce qu'elle fait, ses liens).

## Tests
`tests/gens.test.ts` (les affinités, la pratique, les places aux bons candidats, les couples, le carnet qui se remplit).
