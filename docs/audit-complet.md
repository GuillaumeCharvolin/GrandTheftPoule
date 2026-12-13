# Audit complet : pourquoi ça avance de moins en moins vite (13/12/2026)

> Demandé par l'utilisateur après l'audit du code (`audit-code.md`) : « un audit plus complet, ce qui pose problème, car ça avance de moins en moins vite, et apprendre que plein de mécanismes semblables sont codés chacun à leur manière me fait vachement peur ».
> **Rien n'est encore changé.** Ce document dit ce qui ralentit, d'où ça vient, et propose comment s'en sortir. Les décisions attendent l'utilisateur (§ 5).

## 1. Le diagnostic, en une phrase

**Le jeu suit une règle simple, « la même règle pour tout le monde », mais le code ne la suit pas.** Chaque système (le combat, la loi, les bandes, la guerre, les monstres, l'impôt, la paie, les escortes, le commerce…) a été écrit **à côté** des autres. Chacun a sa propre façon de faire bouger les gens, de compter les heures, de reconnaître un garde, de traiter le joueur. Au début, ça allait vite. Aujourd'hui, **chaque nouveauté doit être branchée à la main sur tout ce qui existe déjà**. Le travail grandit donc plus vite que le jeu. Les bugs qu'on voit en jeu (va-et-vient, plantés, escortes qui se perdent) viennent surtout de ces raccords.

Ce n'est pas un échec. C'est le prix normal d'un jeu systémique qui a poussé vite. Mais **on est arrivé au point où il faut construire un tronc commun**, sinon chaque étape coûtera plus cher que la précédente.

## 2. Les causes, de la plus grave à la moins grave

### C1. Le joueur et les PNJ sont deux sortes d'êtres différentes
Le principe du jeu, c'est que le joueur est un habitant comme les autres. Dans le code, ce n'est pas le cas : ils n'ont même pas la même fiche.
- La bourse du joueur, sa faim, ses points de vie, son sac, sa prison et ses étoiles sont rangés à un endroit. Ceux d'un PNJ sont rangés ailleurs, sous d'autres noms.
- Résultat : **chaque règle « pour tous » est écrite deux fois**. Il y a deux combats (`combat.ts` pour les PNJ, `loi.ts` pour le joueur). Acheter, dormir, la prison et la paie sont écrits une fois pour le joueur et une fois pour les PNJ.
- Les deux versions finissent par diverger. Par exemple, **la fatigue n'existe que pour le joueur**. Et quand on corrige une version, on oublie l'autre.

### C2. Le « cerveau » des PNJ est en pièces détachées
Pour dire à un PNJ ce qu'il fait, il existe **six voies différentes** : la réaction, la mission, la course, le chantier, la commande et la journée. S'y ajoutent deux états à part, assommé et prisonnier.
- **Chaque système écrit lui-même dans ces voies**, avec sa propre forme. On compte 16 sortes de réactions, 13 sortes de missions et 10 sortes de courses, construites chacune à la main dans 10 fichiers.
- Plusieurs systèmes **déplacent eux-mêmes le PNJ** : le combat recalcule son chemin, l'escorte le fait suivre, le monstre aussi. **Plusieurs mains tiennent le même volant.** C'est la source directe des va-et-vient (T9), des « restés plantés » (T6) et des missions qui s'oublient.
- La règle de sécurité « planté depuis un moment → on recalcule » est un **pansement** sur ce problème, pas une solution.
- Les priorités sont écrites en dur, avec des exceptions. Par exemple : « la mission passe avant la course, sauf si la faim presse, mais le chantier passe après la course »…

### C3. Les heures sont éparpillées
- Environ **50 heures écrites en dur** dans la logique : vendre de 17 h à 19 h 30, se ravitailler de 8 h à 11 h, livrer de 15 h à 17 h, la paie à 7 h, les raids et les embuscades à 8 h, la louée à 9 h, l'impôt à 19 h…
- **Deux calendriers séparés** déclenchent les événements du jour (`monde.ts` et `societe/index.ts`).
- Ajouter une activité, c'est lui trouver un créneau à la main. Les conflits ne se voient pas : par exemple, un garde peut être appelé à la fois à la paie, à un raid et à une escorte.

### C4. Les rôles sont écrits en dur partout
- On trouve **225 tests du genre « si c'est un garde »** dans la logique : 60 pour les gardes, 54 pour les nobles, 47 pour les bandits…
- Ajouter un rôle, ou qu'une personne en change (un garde devient capitaine, un marchand est ruiné, le joueur devient roi), oblige à toucher des dizaines d'endroits.
- Il vaudrait mieux que les données disent ce que **peut** faire chacun : porter une épée, arrêter, être payé par tel trésor, tenir un étal… Le code lirait ces capacités au lieu du métier.

### C5. Les lieux sont écrits en dur
Déjà relevé dans `audit-code.md` (D1 à D7). Par exemple, la liste des trois royaumes est écrite 12 fois, les tavernes, casernes, sièges et camps plusieurs fois chacun, et les camps ont deux orthographes. **Ajouter un royaume, un camp ou une taverne en dessinant seulement la carte est impossible aujourd'hui.**

### C6. Le texte affiché sert à prendre des décisions
Déjà relevé (F1). « La boutique est ouverte » si l'activité affichée contient le mot « boutique » ; la bière se boit si l'activité commence par « le soir »… **Changer une phrase peut casser le jeu.**

### C7. La touche E est décidée deux fois
Ce que **le texte en bas de l'écran propose** et ce que **E fait vraiment** sont choisis à deux endroits, **dans deux ordres différents**. Si un coffre et l'ardoise de la taverne sont tous deux à portée, le texte annonce le coffre, mais E ouvre l'ardoise.
- Il existe aussi une douzaine de fonctions « qu'y a-t-il ici ? » (boutique, taverne, maison, abri, coffre, panneau, chantier, porte, récolte, point de vue…), **chacune avec sa propre distance**.
- Pour le joueur, c'est l'impression que le jeu est imprévisible, comme T15 (« parfois on entre sans crocheter »).

### C8. Des branchements cachés
La guerre change le combat à distance, en remplaçant des fonctions du combat au démarrage. La société change le commerce des marchands de la même façon. **En lisant un système, on ne peut pas savoir tout ce qu'il fait** : un autre fichier le modifie en douce.

### C9. Le code raconte son histoire au lieu de dire ce qu'il fait
- On trouve **345 commentaires** du genre « décidé », « après les tests de la V2 » ou « provisoire ». L'histoire a déjà sa place dans `journal.md` ; dans le code, elle cache la règle.
- Les lignes font souvent plus de 200 caractères et les gros fichiers pèsent 40 à 60 Ko. **Pour Claude, relire un système coûte beaucoup de mémoire de conversation.** Les conversations saturent donc plus vite : c'est ce qui a forcé la dernière « reprise ».

### C10. Les tests ne donnent pas confiance assez vite
- Ils jouent toujours **la même île, avec la même graine**. Changer une règle déplace tout le hasard, et **de vieux bugs ressortent comme s'ils étaient nouveaux** (deux fois la semaine dernière). On ne sait plus si on a cassé quelque chose.
- **La suite complète prenait 10 minutes. C'est réglé (13/12) : 1 min 30.** Le terrain se construit en 0,5 s au lieu de 5, à l'identique, et 37 tests le reconstruisent. Les chemins sont calculés un tiers plus vite, avec des trajets identiques. L'économie sur 100 jours et la population sur 120 jours sont passées dans `npm run test:longs`. L'audit se joue sur 10 jours de guerre au lieu de 25, les couples sur 10 jours au lieu de 60. Reste : **le calcul des chemins fait encore les trois quarts du temps de simulation**, parce que les PNJ qui suivent quelqu'un le recalculent sans cesse (C2).

### C11. La méthode coûte cher à chaque changement
Un changement touche le code, les réglages, la fiche du système, `liens.md`, le journal, les scénarios, les retours et la feuille de route : **six à huit fichiers**. Hors archive, les documents pèsent environ 220 Ko. C'est précieux pour ne rien perdre, mais **le coût fixe de chaque petite chose monte**.

### C12. Côté jeu : on empile plus qu'on ne consolide
La V2 a ajouté beaucoup de systèmes en peu de temps : la guerre, la loi, les bandes, les monstres, la vue, les lumières, les butins, la découverte… **Chaque nouveau système croise tous les autres** : `liens.md` les recense, et leur nombre grandit à peu près comme le carré du nombre de systèmes. Avec environ 150 PNJ entièrement simulés, chaque nouveauté multiplie les cas à prévoir. Sans tronc commun, **c'est mathématiquement de plus en plus lent**.

## 3. Ce qui va bien (à garder)
- **Les règles de conception** sont claires et bonnes : organique, rien à distance, pas de triche, une règle générale.
- **La logique est séparée de l'affichage.** On peut donc tout refaire « dessous » sans toucher au dessin.
- **Il y a beaucoup de tests**, dont des invariants vérifiés chaque jour (l'or ne disparaît pas, personne n'est planté…), et 25 scénarios jouables. Ce sont exactement les filets qu'il faut pour une refonte.
- **Tous les chiffres sont dans `reglages.ts`**, et les PNJ comme la carte sont dans des données.

## 4. La proposition : un tronc commun, en six étapes, sans changer le jeu

L'idée : **un habitant = une fiche, un cerveau, des actions**. Le joueur est un habitant dont le cerveau est le clavier. Chaque système (la loi, la guerre, l'impôt…) **ne fait plus bouger personne lui-même** : il **propose** quelque chose à faire à quelqu'un, et le cerveau choisit.

| # | Étape | Ce que ça règle | Ce que l'utilisateur verra |
|---|---|---|---|
| 1 | **Une seule fiche** pour le joueur et les PNJ : bourse, sac, faim, fatigue, points de vie, étoiles, prison, place. | C1 | rien (ou des PNJ qui se fatiguent, si on le décide) |
| 2 | **Un seul cerveau** : chaque système dépose des **demandes** (« va là, fais ça, pour telle raison, avec telle urgence, jusqu'à telle heure »). Un seul arbitre choisit la demande à suivre. Un seul module fait marcher, et **une seule façon de suivre quelqu'un**. | C2, C6, C8 | plus de va-et-vient ni de plantés ; la raison de chaque choix, lisible en triche |
| 3 | **Des actions communes** : acheter, vendre, manger, dormir, frapper, voler, récolter, donner, crocheter. Une seule version de chacune, pour tout le monde. **La touche E = la liste des actions possibles à portée**, la même pour le texte et pour l'action. | C1, C7 | E fait toujours ce que le texte annonce |
| 4 | **Un agenda** : les rendez-vous de la journée et de la semaine, à un seul endroit, avec des heures nommées dans `reglages.ts`. | C3 | rien |
| 5 | **Les lieux et les capacités tirés des données** : « la taverne de ma région », « la caserne de ma région » ; « peut arrêter », « porte une épée »… lus dans `pnj.json` plutôt que dans 225 tests de métier. | C4, C5 | ajouter un royaume, un camp ou une taverne à l'éditeur |
| 6 | **Le ménage** : l'histoire part des commentaires vers le journal, les fichiers sont coupés en morceaux courts, et les tests se jouent sur **plusieurs graines** (pour distinguer « j'ai cassé » de « c'était déjà cassé »). | C9, C10 | rien |

- **Comment on avance** : une étape à la fois. Entre deux étapes, tous les tests et les 25 scénarios doivent encore passer. **Tu rejoues après les étapes 2 et 3**, celles qui changent ce qu'on voit.
- **Ce que ça coûte** : plusieurs sessions de travail, **sans nouveauté visible** pendant ce temps (sauf des bugs en moins). **Ce que ça rapporte** : les nouveautés suivantes se branchent sur le tronc, et non plus sur chacun des autres systèmes. Par exemple, la guilde, les marchands qui posent leur étal où ils veulent, l'escorte du roi, les PNJ fatigués…
- **Le risque** : une refonte d'un coup casse tout. C'est pourquoi on la fait **par étapes, sans changer les règles**. Chaque étape remplace un morceau et vérifie que l'île vit comme avant.

**Pour la méthode** (C11), une proposition à valider : pendant la refonte, on ne tient que le journal (une ligne par étape) et la fiche du noyau. Les fiches des systèmes sont mises à jour **à la fin**, une fois, plutôt qu'à chaque petit pas.

## 5. Questions à l'utilisateur
1. **On met en pause les nouveautés** (les marchands qui posent leur étal, la guilde) **le temps du tronc commun** ? (Proposé : oui. Les marchands viendront juste après l'étape 3, ce sera beaucoup plus simple.)
2. **L'ordre des six étapes** te va ?
3. **La méthode allégée** pendant la refonte (§ 4) ?
4. Y a-t-il **dans le jeu** (pas dans le code) des choses qui te gênent et qu'on n'a pas notées ? Le brainstorming « ce qui pose problème » vaut aussi pour le ressenti en jouant.
