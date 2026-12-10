# La loi, le combat, les bandes

**Code** : `loi.ts` (crimes, témoins, étoiles, gardes, frapper, voler, se rendre, cachot), `vue.ts` (qui voit quoi), `combat.ts` (le combat entre PNJ), `bandes.ts` (misère, retour, embuscades, arrestations).
**Réglages** : `loi` (PV, coups, allonge, assommé, amende, oubli, larcin), `vue`, `bandes`.

## Les crimes (un crime n'existe que s'il est vu)
- **Trois crimes** : le **vol** (rendre et payer l'amende : on paie ce qu'on a), l'**agression** (le cachot jusqu'au matin), le **meurtre** (banni du royaume).
- **Les témoins** : ceux qui voient la scène (éveillés, qui regardent par là, sans mur entre eux : `vue.ts`). Le témoin le plus proche **crie et court prévenir un garde** (on peut le rattraper ; assommé, il perd le fil) ; un garde qui voit sait tout de suite. Les bandits ne dénoncent pas.
- **Les étoiles**, à la GTA, par royaume : 1 vol, 2 agression, 3 meurtre = **banni** (poursuivi à vue, plus de commerce ni de place dans le royaume, libre ailleurs ; **le roi peut pardonner** s'il apprécie). L'alerte retombe d'une étoile tous les `joursPourOublier` jours sans faute, sauf le bannissement. Un crime hors d'un royaume relève du royaume dont un garde l'apprend.
- **Les gardes** somment le recherché de se rendre (se rendre / fuir / se battre) ; le banni, ils le poursuivent. Ils arrêtent les bandits recherchés qu'ils voient, s'ils sont les plus forts.
- *Décidé (retours V2)* : **arrêté, on perd tout ce qu'on porte** ; « se rendre » seulement **au contact d'un garde**, le jeu attend la réponse ; **le roi est au-dessus des lois** (régression : il se fait encore arrêter). **Le vol** : trop facile, mais **on n'y touche pas pour l'instant** (pas de vol qui échoue au hasard : à concevoir).

## Voler (V, comme le MVP)
De dos (ou sur quelqu'un d'endormi, d'assommé) : sa bourse (une part, `larcin`) ou la poule. La victime ne s'en aperçoit pas ; les autres, s'ils regardent. De face : « il te voit venir ». Avant d'agir, le cercle jaune montre la cible, les touches et les témoins ; l'œil jaune au-dessus de ceux qui verraient, rouge au-dessus de ceux qui ont vu.

## Le combat (comme le MVP, décidé)
- **On s'approche, on frappe au contact** (`allonge` ; le joueur `allongeJoueur`, devant lui) : les PV baissent ; **à 0, assommé** (`koHeures`) ; **achever un assommé, c'est le tuer**. Hors des raids, **on ne meurt pas en tombant** ; **dans un raid, une fois sur dix** (la seule exception au « pas de hasard sur les conséquences »).
- Les coups : à mains nues, plus fort avec une épée (qui s'use à chaque coup), bretteur, fort. Les PV : selon fort, frêle, vieux. Dormir soigne.
- **Qui rend les coups** : le garde, le bandit, le courageux, le fort ; **les autres fuient**. *Retours V2 : quand on les bouscule, tous fuient : selon les traits, certains devraient riposter.*
- Ce qui se passe quand quelqu'un tombe dépend de qui a lancé le combat (`quandIlTombe`) : voler (embuscade), arrêter (un recherché, au cachot), capturer (un raid : prisonnier).

## Les bandes (trois camps, chacun son chef)
- Les bandits récoltent et vendent (le lac pêche, la forêt cueille des herbes, le massif garde des moutons) ; ils ne souffrent pas de la faim (un plancher).
- **La misère mène aux bandes** : le soir, celui qui a connu trop de jours de faim, sans maison ni place, rejoint la bande la plus proche (l'honnête tient plus, le sans-scrupules moins). **Le retour** : le bandit qui a de quoi s'installer revient dans un royaume qui annonce une place et où il n'est pas recherché.
- **L'embuscade** (décision du chef, tous les quelques jours, s'il n'y a pas de garde près du lieu) : il emmène ses meilleurs sur un chemin ; ça tombe sur qui passe : nettement plus forts → **attaque** (un vrai combat : assommer, voler) ; à égalité → **péage** ; plus faibles → rester caché. Le joueur répond : payer, se battre, fuir.
- Un roi raide un camp quand ses gens y ont été trop souvent attaqués, ou s'il tient la poule (voir `guerre.md`).
- *Retours V2* : les embuscades sont rares (les PNJ ne prennent pas les chemins) ; les bandits se promènent à découvert, près de la guilde, au milieu des fosses : **leurs sentiers à couvert** (à faire avec les chemins).

## Tests
`tests/vue.test.ts` (voir devant, pas dans son dos ; voler de dos ; les témoins), `tests/combat.test.ts` (un garde bat un bandit recherché et l'emmène ; l'épée et l'armurerie), `tests/audit.test.ts` (combats au contact ; frapper un ennemi en guerre n'est pas un crime).
