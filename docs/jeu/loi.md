# La loi, le combat, les bandes

**Code** : `loi.ts` (crimes, témoins, étoiles, gardes, frapper, voler, se rendre, cachot), `vue.ts` (qui voit quoi), `combat.ts` (le combat entre PNJ), `bandes.ts` (misère, retour, embuscades, arrestations).
**Réglages** : `loi` (PV, coups, allonge, assommé, amende, oubli, larcin), `vue`, `bandes`.

## Les crimes (un crime n'existe que s'il est vu)
- **La vue des PNJ** (déc. 2026) : **la nuit, on ne voit que ce qui est éclairé** (ou tout contre soi) ; **en hauteur**, on voit loin et par-dessus les murs, mais pas dans les maisons.
- **Trois crimes** : le **vol** (rendre et payer l'amende : on paie ce qu'on a), l'**agression** (le cachot jusqu'au matin), le **meurtre** (banni du royaume).
- **Les témoins** : ceux qui voient la scène (éveillés, qui regardent par là, sans mur entre eux : `vue.ts`). Le témoin le plus proche **crie et court prévenir un garde** (on peut le rattraper ; assommé, il perd le fil) ; un garde qui voit sait tout de suite. Les bandits ne dénoncent pas.
- **Les étoiles**, à la GTA, par royaume : 1 vol, 2 agression, 3 meurtre = **banni** (poursuivi à vue, plus de commerce ni de place dans le royaume, libre ailleurs ; **le roi peut pardonner** s'il apprécie). L'alerte retombe d'une étoile `joursPourOublier` jours après la dernière faute, puis encore une à chaque fois, sauf le bannissement (**la même règle pour les PNJ et le joueur**, déc. 2026). Un crime hors d'un royaume relève du royaume dont un garde l'apprend.
- **Les gardes** somment le recherché de se rendre (se rendre / fuir / se battre) ; le banni, ils le poursuivent. Ils arrêtent les bandits recherchés qu'ils voient, s'ils sont les plus forts.
- **Se rendre** (fait, après les tests de la V2) : le garde qui voit un recherché **vient jusqu'à lui** ; c'est **à son contact** (`loi.contactSommation`) qu'il le somme de se rendre, et le jeu attend la réponse. **Arrêté (se rendre, ou assommé par un garde), on perd tout ce qu'on porte** (`saisir`) : l'or, le garde le porte au trésor ; les affaires vont au **coffre des saisies** de la caserne (on peut les y reprendre : un vol) ; la poule, au roi. L'agression et le meurtre : le cachot jusqu'au matin en plus. **Le roi est au-dessus des lois** dans son royaume. **Le vol** : trop facile, mais on n'y touche pas pour l'instant (pas d'échec au hasard : à concevoir).

## Les maisons fermées, les coffres (comme le MVP ; après les tests de la V2)
- **La maison d'un autre est fermée à clé** quand il n'y a personne dedans, ou la nuit : le joueur n'y entre pas (`maisonFermee`, `interditAuJoueur`).
- **Crocheter la porte** (ajout de Claude, pour que le coffre d'une maison vide se vole) : un moment (`loi.crochet`), et **ça s'entend** (les voisins tout près, même de dos) ; ensuite la porte reste ouverte un moment pour lui.
- **Le coffre** se voit au milieu de chaque maison ; le fouiller est un vol si on le voit, et **un dormeur à côté se réveille** (`loi.reveil`).

## Voler (V, comme le MVP)
De dos (ou sur quelqu'un d'endormi, d'assommé) : sa bourse (une part, `larcin`) ou la poule. La victime ne s'en aperçoit pas ; les autres, s'ils regardent. De face : « il te voit venir ». Avant d'agir, le cercle jaune montre la cible, les touches et les témoins ; l'œil jaune au-dessus de ceux qui verraient, rouge au-dessus de ceux qui ont vu.

## Le combat (comme le MVP, décidé)
- **On s'approche, on frappe au contact** (`allonge` ; le joueur `allongeJoueur`, devant lui) : les PV baissent ; **à 0, assommé** (`koHeures`) ; **achever un assommé, c'est le tuer**. Hors des raids, **on ne meurt pas en tombant** ; **dans un raid, une fois sur dix** (la seule exception au « pas de hasard sur les conséquences »).
- Les coups : à mains nues, plus fort avec une épée (qui s'use à chaque coup), bretteur, fort. Les PV : selon fort, frêle, vieux. Dormir soigne.
- **Qui rend les coups** (`combattant`, après les tests de la V2) : le garde, le bandit, le courageux, le fort, **le noble armé** (déc. 2026 : les nobles et le roi ont une épée, la reprennent à l'armurerie, et se battent en dernier recours) jusqu'au bout ; le peureux fuit tout de suite ; **les autres ripostent tant qu'ils ont plus de la moitié de leurs forces, puis s'enfuient**. Devant une troupe (un raid), seuls les gens d'armes, les courageux et les forts tiennent tête (`homeDArmes`).
- **Celui sur qui on se jette réagit tout de suite** (`reagirALAttaque`, la même règle que l'attaquant soit un PNJ ou le joueur, déc. 2026) : pris par surprise (l'attaquant sort d'un buisson, ou il ne le voyait pas) il reste interdit un instant (`loi.surprise`), une fois ; sinon il se défend tant qu'il en est capable, puis il fuit. **Un témoin pris dans une bagarre** ne court prévenir un garde qu'après.
- **Se cacher** (pour tous) : dans un buisson épais, on n'est vu qu'à moins de `vue.voirDansUnBuisson` (le joueur aussi peut s'y cacher).
- Ce qui se passe quand quelqu'un tombe dépend de qui a lancé le combat (`quandIlTombe`) : voler (embuscade), arrêter (un recherché, au cachot), capturer (un raid : prisonnier).

## Les bandes (trois camps, chacun son chef)
- Les bandits récoltent et vendent (le lac pêche, la forêt cueille des herbes, le massif garde des moutons) ; ils ne souffrent pas de la faim (un plancher).
- **La misère mène aux bandes** : le soir, celui qui a connu trop de jours de faim, sans maison ni place, rejoint la bande la plus proche (l'honnête tient plus, le sans-scrupules moins). **Le retour** : le bandit qui a de quoi s'installer revient dans un royaume qui annonce une place et où il n'est pas recherché.
- **L'embuscade** (au jour de l'agenda, s'il n'y a pas de garde près du lieu) : chaque camp a **quatre lieux** (deux sur chacun des chemins qui passent près de lui) ; **le chef en tire un au hasard** et y emmène ses meilleurs ; **quatre buissons épais entourent chaque lieu**, chaque bandit attend dans le sien (un qu'on atteint à pied). **La bande surgit quand sa proie passe au milieu** (`bandes.surgir`) : nettement plus forts → **attaque** (la victime, surprise, reste interdite un instant : un vrai combat, assommer, voler) ; à égalité → elle barre la route et **le péage se paie au contact** ; plus faibles → rester caché. **Le joueur : la fenêtre « la bourse ou la vie » ne vient qu'au contact d'un bandit** ; il répond : payer, se battre, fuir. **La bande se bat ensemble** ; qui fuit, elle lui court après un quart d'heure (`bandes.poursuite`) et **le lâche dès qu'il entre sur le territoire d'un royaume** ; qui repasse, elle retombe dessus.
- Un roi raide un camp quand ses gens y ont été trop souvent attaqués, ou s'il tient la poule (voir `guerre.md`).
- *Retours V2* : les embuscades étaient rares (les PNJ ne prenaient pas les chemins : les routes vont maintenant plus vite, ×1,2 / ×1,4 / ×1,6) ; les bandits se promènent à découvert : **leurs sentiers à couvert** (à faire).

## Les monstres, en petit (déc. 2026, `monstres.ts`, réglages `monstres`)
- Pour l'instant **« giga nuls »** (décidé ; leur utilité : tester le combat, user les épées). **Ils sortent des antres** (`antre` à l'éditeur ; « Énervé » : plus souvent) au hasard, chaque heure, plus souvent la nuit ; **à l'aube, ils rentrent tous**.
- **L'antre n'est qu'un lieu d'apparition** (décidé) : le monstre choisit sa proie **où qu'elle soit** (parmi les trois plus proches de métiers différents, pas toujours un bandit, une au hasard), fonce dessus et la poursuit jusqu'à l'assommer ; il réattaque qui se relève. Sans proie (tout le monde dort), il erre près de son antre. **Plus lents qu'un PNJ** ; **ils assomment** (une heure), ne tuent pas, ne volent rien. Un coup d'épée les tue (quatre à mains nues).
- **Celui qui en voit un court prévenir un garde** (une fois par monstre), puis se remet au travail ; **le garde vient le tuer**. Les gens d'armes (gardes, bandits, courageux, forts) et les nobles armés l'attaquent d'eux-mêmes. Le joueur le frappe (Espace) : ce n'est jamais un crime.

## Tests
`tests/vue.test.ts` (voir devant, pas dans son dos ; voler de dos ; les témoins), `tests/combat.test.ts` (un garde bat un bandit recherché et l'emmène ; l'épée et l'armurerie), `tests/audit.test.ts` (combats au contact ; frapper un ennemi en guerre n'est pas un crime). Scénarios : `embuscade`, `monstre`, `marchand-libre`.
