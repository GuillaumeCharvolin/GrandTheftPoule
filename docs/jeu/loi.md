# La loi, le combat, les bandes

**Code** : `loi.ts` (crimes, témoins, étoiles, gardes, frapper, voler, se rendre), `cachot.ts` (l'escorte, la cellule), `caserne.ts` (son plan), `vue.ts` (qui voit quoi), `combat.ts` (le combat entre PNJ), `bandes.ts` (misère, retour, embuscades, arrestations).
**Réglages** : `loi` (PV, coups, allonge, assommé, sortie du cachot, amende, oubli, larcin), `vue`, `bandes`.

## Les crimes (un crime n'existe que s'il est vu)
- **La vue des PNJ** (déc. 2026) : **la nuit, on ne voit que ce qui est éclairé** (ou tout contre soi) ; **en hauteur**, on voit loin et par-dessus les murs, mais pas dans les maisons.
- **Trois crimes** : le **vol** (rendre et payer l'amende : on paie ce qu'on a), l'**agression** (le cachot jusqu'au matin), le **meurtre** (banni du royaume).
- **Les témoins** : ceux qui voient la scène (éveillés, qui regardent par là, sans mur entre eux : `vue.ts`). Le témoin le plus proche **crie et court prévenir un garde** (on peut le rattraper ; assommé, il perd le fil) ; un garde qui voit sait tout de suite. Les bandits ne dénoncent pas.
- **Les étoiles**, à la GTA, par royaume : 1 vol, 2 agression, 3 meurtre = **banni** (poursuivi à vue, plus de commerce ni de place dans le royaume, libre ailleurs ; **le roi peut pardonner** s'il apprécie). L'alerte retombe d'une étoile `joursPourOublier` jours après la dernière faute, puis encore une à chaque fois, sauf le bannissement (**la même règle pour les PNJ et le joueur**, déc. 2026). Un crime hors d'un royaume relève du royaume dont un garde l'apprend.
- **Les gardes** somment le recherché de se rendre (se rendre / fuir / se battre) ; le banni, ils le poursuivent. Ils arrêtent les bandits recherchés qu'ils voient, s'ils sont les plus forts.
- **Se rendre** : le garde qui voit un recherché **vient à son contact** (`loi.contactSommation`) et le somme de se rendre (le jeu attend la réponse). **Arrêté (rendu, ou assommé par un garde), on perd tout ce qu'on porte** (`saisir`, **en arrivant au cachot**) : l'or au trésor (porté par le garde), les affaires au **coffre des saisies** de la caserne (les reprendre : un vol), la poule au roi. Agression, meurtre : le cachot jusqu'au matin en plus.
- **Le cachot** (22/12, `cachot.ts`) : **une cellule commune, un rectangle à barreaux dans un coin de chaque caserne** (`caserne.ts` : le plan, avec les couchettes, l'armurerie, les saisies ; dans un camp, près du feu), pour les arrêtés et les prisonniers de guerre. **On y est emmené à pied, porté si l'on est assommé** (inconscient jusqu'au cachot), le joueur comme un PNJ (le joueur garde porte celui qu'il arrête). **L'escorte tombe : libre**, avec ce qu'on porte. Dans la cellule : on bouge sans sortir, **on se parle**, on dort jusqu'au matin (`sortieCachot`). Pas d'évasion pour l'instant. **Le roi est au-dessus des lois** dans son royaume.

## Les maisons fermées, les coffres (comme le MVP ; après les tests de la V2)
- **La maison d'un autre est fermée à clé** quand il n'y a personne dedans, ou la nuit : le joueur n'y entre pas (`maisonFermee`, `interditAuJoueur`).
- **Crocheter la porte** (E tenu, `loi.crochet` ; un mini-jeu viendra) : **ça s'entend** (les voisins tout près, même de dos) ; ensuite la porte reste ouverte un moment pour lui.
- **Le coffre** se voit au milieu de chaque maison ; le fouiller est un vol si on le voit, et **un dormeur à côté se réveille** (`loi.reveil`).
- **Les réserves** (T35 ; `reserves.ts`) : le trésor (au siège), la caisse et la réserve d'une boutique, l'armurerie (à la caserne) sont un coffre au fond du bâtiment ; ces lieux ferment comme une maison (on crochète), sauf la taverne et l'auberge (`loi.onYLoge`) et le lieu où le joueur vit ou travaille.
- **Les contenants et à qui c'est** (`contenants.ts`, `propriete.ts`) : un coffre, une réserve, son étal, les saisies, une tombe s'ouvrent dans un seul panneau (prendre, poser, l'or aussi). C'est à soi : ce qui est à soi, à son conjoint, à personne ; au royaume, à qui en a la charge (roi : tout ; capitaine : armurerie et saisies ; intendant : trésor) ; une boutique, à qui y travaille. Sinon : y prendre est un vol (un par visite).
- **Achever quelqu'un d'assommé est un meurtre**, sauf un ennemi en guerre (décidé) ; **le joueur garde arrête** le recherché qu'il fait tomber (`arreter`).

## Voler (V, comme le MVP)
De dos (ou sur quelqu'un d'endormi, d'assommé) : sa bourse (une part, `larcin`) ou la poule. La victime ne s'en aperçoit pas ; les autres, s'ils regardent. De face : « il te voit venir ». Avant d'agir, le cercle jaune montre la cible, les touches et les témoins ; l'œil jaune au-dessus de ceux qui verraient, rouge au-dessus de ceux qui ont vu.

## Le combat (comme le MVP, décidé)
- **On s'approche, on frappe au contact** (`allonge` ; le joueur `allongeJoueur`, devant lui) : les PV baissent ; **à 0, assommé** (`koHeures`) ; **achever un assommé, c'est le tuer**. Hors des raids, **on ne meurt pas en tombant** ; **dans un raid, une fois sur dix** (la seule exception au « pas de hasard sur les conséquences »).
- Les coups : à mains nues, plus fort avec une épée (qui s'use à chaque coup), bretteur, fort. Les PV : selon fort, frêle, vieux. Dormir soigne.
- **Qui rend les coups** (`combattant`) : le garde, le bandit, le courageux, le fort, **le noble armé** (une épée, reprise à l'armurerie ; en dernier recours) jusqu'au bout ; le peureux fuit tout de suite ; **les autres ripostent tant qu'ils ont plus de la moitié de leurs forces, puis s'enfuient**. Devant une troupe (un raid), seuls les gens d'armes, les courageux et les forts tiennent tête (`homeDArmes`).
- **Celui sur qui on se jette réagit tout de suite** (`reagirALAttaque`, la même règle que l'attaquant soit un PNJ ou le joueur, déc. 2026) : pris par surprise (l'attaquant sort d'un buisson, ou il ne le voyait pas) il reste interdit un instant (`loi.surprise`), une fois ; sinon il se défend tant qu'il en est capable, puis il fuit. **Un témoin pris dans une bagarre** ne court prévenir un garde qu'après.
- **Se cacher** (pour tous) : dans un buisson épais, on n'est vu qu'à moins de `vue.voirDansUnBuisson` (le joueur aussi peut s'y cacher).
- Ce qui se passe quand quelqu'un tombe dépend de qui a lancé le combat (`quandIlTombe`) : voler (embuscade), arrêter (un recherché, au cachot), capturer (un raid : prisonnier).

## Les bandes (trois camps, chacun son chef)
- Les bandits récoltent et vendent (le lac pêche, la forêt cueille des herbes, le massif garde des moutons) ; ils ne souffrent pas de la faim (un plancher).
- **La misère mène aux bandes** : le soir, celui qui a connu trop de jours de faim, sans maison ni place, rejoint la bande la plus proche (l'honnête tient plus, le sans-scrupules moins). **Le retour** : le bandit qui a de quoi s'installer revient dans un royaume qui annonce une place et où il n'est pas recherché.
- **L'embuscade** (au jour de l'agenda, sans garde près du lieu) : **quatre lieux par camp** (deux sur chacun des chemins proches) ; **le chef en tire un au hasard** et y mène ses meilleurs, chacun dans un des quatre buissons épais autour. **La bande surgit quand sa proie passe au milieu** (`bandes.surgir`) : bien plus forte → **attaque** (assommer, voler) ; à égalité → **péage au contact** ; plus faible → elle reste cachée. **Le joueur** : « la bourse ou la vie » au contact d'un bandit (payer, se battre, fuir). La bande se bat ensemble ; qui fuit, elle le poursuit un quart d'heure (`bandes.poursuite`) et **le lâche en territoire d'un royaume**.
- Un roi raide un camp quand ses gens y ont été trop souvent attaqués, ou s'il tient la poule (voir `guerre.md`).
- *Retours V2* : les embuscades étaient rares (les PNJ ne prenaient pas les chemins : les routes vont maintenant plus vite, ×1,2 / ×1,4 / ×1,6) ; les bandits se promènent à découvert : **leurs sentiers à couvert** (à faire).

## Les monstres, en petit (déc. 2026, `monstres.ts`, réglages `monstres`)
- Pour l'instant **« giga nuls »** (décidé ; leur utilité : tester le combat, user les épées). **Ils sortent des antres** (`antre` à l'éditeur ; « Énervé » : plus souvent) au hasard, chaque heure, plus souvent la nuit ; **à l'aube, ils rentrent tous**.
- **L'antre n'est qu'un lieu d'apparition** : le monstre choisit sa proie **où qu'elle soit** (au hasard parmi les trois plus proches de métiers différents) et la poursuit jusqu'à l'assommer ; il réattaque qui se relève ; sans proie, il erre près de l'antre. **Plus lent qu'un PNJ** ; **il assomme** (une heure), ne tue pas, ne vole rien. Un coup d'épée le tue (quatre à mains nues).
- **Celui qui en voit un court prévenir un garde** (une fois par monstre), puis se remet au travail ; **le garde vient le tuer**. Les gens d'armes (gardes, bandits, courageux, forts) et les nobles armés l'attaquent d'eux-mêmes. Le joueur le frappe (Espace) : ce n'est jamais un crime.

## Tests
`tests/vue.test.ts` (voir devant, pas dans son dos ; voler de dos ; les témoins), `tests/combat.test.ts` (un garde bat un bandit recherché et l'emmène ; l'épée et l'armurerie), `tests/audit.test.ts` (combats au contact ; frapper un ennemi en guerre n'est pas un crime). Scénarios : `embuscade`, `monstre`, `marchand-libre`.

## Courir prévenir un garde ; le garde agit sur ce qu'il voit (T31-T32, déc. 2026)
- **Une seule façon de prévenir un garde** (`courirPrevenir`, loi.ts) : le témoin d'un crime, celui qui voit un monstre, l'habitant qui voit un raid suivent le garde le plus proche (pas un garde parti en raid) et le préviennent **en main propre** ; ce que le garde fait ensuite dépend de ce qu'il apprend (le criminel est recherché ; il va tuer le monstre ; il court au raid et crie « aux armes »).
- **Le garde agit sur ce qu'il voit, à la portée de sa vue** (`voitOuSent`, vue.ts : ce qu'on voit, ou ce qu'on sent tout près ; du haut d'une tour, de jour, on voit loin) : **un bandit recherché** (il va l'arrêter, si les gardes qui le voient sont les plus forts), **un monstre** (il va le tuer), **un ennemi en guerre ou un raid** (il l'attaque).
