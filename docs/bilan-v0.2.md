# Bilan de la v0.2 (et du MVP « Un village »)

> Écrit après la partie d'un nouveau testeur et le constat de l'utilisateur : « l'idée est cool, mais dans les faits il faut tellement tenir le joueur par la main pour qu'il exploite les mécaniques qu'elles finissent par devenir fades ».

## 1. La question de départ

Le projet voulait répondre à une question : **des mécaniques poussées de rumeurs, de mensonges et de diffusion de l'information peuvent-elles faire un jeu intéressant ?** Le village, le roi et le trône n'étaient qu'un terrain pour la poser.

## 2. Ce qui a été construit

Une simulation solide et cohérente (plus de 200 tests, des parties au hasard sans incohérence) :
- chacun ne sait que ce qu'il a vu ou entendu, avec la source et le moment ;
- les rumeurs, les mensonges et les démentis circulent, et chacun tranche selon ses avis ;
- la justice compte les preuves (témoins, objet, rumeur), juge, se trompe ;
- les places se libèrent et se remplissent en chaîne ;
- le trésor, l'impôt et la paie tiennent le roi.

Puis, pour que le joueur s'y retrouve : le carnet, les secrets grisés, les hauts faits, les ambitions, les yeux des témoins, les paliers, les options grisées, les indications près des objets…

## 3. Ce que la v0.2 nous apprend

### 3.1 L'information est simulée, mais le joueur ne la vit pas
La propagation d'une rumeur se passe dans des listes de souvenirs, hors de l'écran. Le joueur dit quelque chose, et le résultat arrive des heures (de jeu) plus tard, ailleurs, sous forme d'un message (« Procès de Raoul : coupable »). Il ne voit pas l'histoire se faire. La mécanique la plus originale du jeu est **invisible**, alors que c'est elle qui devait être le spectacle.

### 3.2 Les rumeurs ne servent qu'à faire bouger des nombres
Un mensonge ne change presque rien au comportement des gens : Josse, qui apprend que Raoul l'a volé, ne va pas le confronter, ne lui refuse rien, ne se bat pas. La rumeur fait seulement baisser un avis, ou alimente le dossier de la garde. Le joueur comprend vite qu'il s'agit de faire monter ou descendre des jauges cachées. C'est du grind, plus du mensonge.

### 3.3 Trois voies vers le trône, codées en dur, et des seuils partout
Vote (plus de la moitié des nobles), coup d'État (avis des gardes, paie), soulèvement (plus de la moitié des paysans, trésor vide) ; 2 preuves pour arrêter, 3 bouches pour une rumeur, avis ≥ 15 pour être cru… Ces règles sont arbitraires : on ne peut pas les deviner en observant le monde, il faut les apprendre. D'où les explications partout, qui transforment le jeu en liste de conditions à remplir. Chaque retour de test a ajouté une couche d'explication au lieu de remettre la règle en question (et j'y ai ma part : j'ai répondu à chaque confusion par plus de lisibilité, sans proposer de simplifier la règle elle-même).

### 3.4 Trop de systèmes pour un MVP
Justice, procès, succession, vote, coup d'État, soulèvement, impôt, paie, équipes, carnet… La question de départ (« la rumeur est-elle amusante ? ») est noyée sous tout ce qui l'entoure. On a construit un royaume pour tester une idée qui tient dans une taverne.

### 3.5 La boucle est trop longue
Une journée dure 10 minutes, une semaine 5 jours ; un mensonge se paie au procès du lendemain matin, le trône au vote du lendemain. Pour une mécanique qui repose sur « je fais quelque chose, je vois l'effet », le délai tue le plaisir.

## 4. Ce qui marche

- **Les yeux des témoins** et **la vue en rectangle** : une règle du monde montrée directement, sans texte. C'est la piste à suivre.
- **Le carnet** : rassembler ce qu'on sait, plutôt que l'expliquer.
- **Le bouc émissaire** (glisser la dague, faire raconter, voir la garde arrêter un innocent) : quand ça marche, c'est exactement le plaisir visé. Le problème, c'est qu'il faut trois jours de jeu et une notice pour y arriver.
- **La simulation elle-même** : robuste, testée, réutilisable.

## 5. Réponse à la question de départ

**Oui, mais pas sous cette forme.** Les mécaniques d'information sont amusantes quand :
1. **on voit l'information circuler** (qui parle à qui, ce qui se dit, en direct) ;
2. **elle change ce que font les gens, tout de suite et sous nos yeux** (une dispute, une bagarre, une porte qui se ferme, une foule qui se retourne) ;
3. **les enjeux sont concrets et proches** (cette personne, ce soir), pas des jauges vers un trône lointain.

La v0.2 a fait l'inverse sur les trois points : information invisible, effets abstraits (avis, preuves), enjeu lointain (le trône).

## 6. Pistes pour la suite (à discuter)

1. **Rendre l'information visible et en direct.** Une rumeur est un objet qu'on voit passer de bouche en bouche (une bulle qui saute d'une personne à l'autre, un fil, une couleur). Le carnet devient l'écran principal : la carte de qui sait quoi, mise à jour en temps réel.
2. **Faire agir les gens sur ce qu'ils croient.** Croire que Raoul est un voleur : le surveiller, l'accuser en public, refuser de lui vendre, se battre. Les conséquences naissent des PNJ, pas des seuils de la garde.
3. **Retirer les voies codées en dur.** Plus de conditions de victoire chiffrées : un objectif concret et court (faire chasser quelqu'un, prendre une place, se venger), atteint par les réactions des gens.
4. **Raccourcir la boucle.** Une soirée à la taverne, une fête, un marché : une situation de 10 à 15 minutes où l'on voit le résultat de ce qu'on raconte.
5. **Valider petit avant de regrandir.** Un prototype dans le moteur existant : une seule scène (la taverne, un soir, 8 personnes), une seule mécanique (raconter, voir la rumeur circuler, voir les gens réagir). Si c'est amusant sans notice, on regrandit ; sinon, on aura appris pour pas cher.

Recommandation de Claude : garder la v0.2 telle quelle (stable, en ligne), et faire de la suite un **prototype « la taverne, un soir »** centré sur les pistes 1, 2 et 4, en réutilisant la simulation.

---

## 7. Redesign à froid : ce qu'on aurait pu faire autrement

> Décision de l'utilisateur : pas de reprise du code pour l'instant ; on redessine mentalement pour tirer les leçons. Rappel de la vision : un monde organique où les PNJ « font vrai », beaucoup d'options pour atteindre ses fins (héros, mariage, trône, guerre), le plaisir de découvrir les lieux, les gens, leurs routines, d'exploiter les systèmes, et d'être bousculé par des Jokers qui font de même.

**Le paradoxe** : plus une mécanique est réaliste dans le modèle, plus elle paraît bizarre au joueur, parce qu'il ne voit pas le modèle. Ce qui compte, c'est le réalisme **perçu** : des réactions crédibles qu'on voit, pas une mémoire exacte qu'on devine.

| Ce qu'on a fait | Ce qu'on aurait pu faire |
|---|---|
| Des systèmes d'abord (mémoire, rumeurs, justice), testés pour leur exactitude | Des **moments de jeu** d'abord (« je pousse le messager du pont »), et pour chacun, ce qu'on voit à l'écran ; tester le plaisir sur un prototype grossier avant de construire |
| L'information voyage dans les têtes, invisible | L'information voyage **avec des corps** : le témoin qui court prévenir, la garde qui vient voir, le crieur, l'affiche ; on te reconnaît par ta **description** (tes habits), pas ton nom |
| Le joueur s'informe par des menus (« Qu'est-ce qui se passe ? ») | Le joueur s'informe en **écoutant** : se poster près de deux PNJ qui parlent, à la taverne, au marché ; découvrir les routines en les observant |
| Les relations sont des nombres, montrés par des paliers et un carnet | Les relations se voient **dans le comportement** : ils marchent ensemble, s'assoient côte à côte, se disputent, s'évitent |
| Des règles arbitraires à apprendre (2 preuves, 3 bouches, plus de la moitié des nobles) | Peu de règles, **devinables par bon sens** (« la garde obéit à qui la paie », « on suit qui on aime ou qui on craint ») ; pas de notice nécessaire |
| Trois voies vers le trône, codées | Une situation et une règle simple (le trône va à qui la cour acclame), le chemin est libre |
| Seul le joueur commet des crimes, ment, complote : le monde est statique | Le monde a **ses propres intrigues** : un voleur, un menteur, un ambitieux (les **Jokers**, dès le MVP). En les voyant faire, le joueur **apprend les mécaniques par l'exemple**, et le monde « fait vrai » |
| Un cycle d'une semaine, des effets le lendemain | Des situations denses et courtes (la fête, le marché, le passage du collecteur), des effets dans la minute |

**La leçon principale** : ce qui donne la sensation d'un monde vivant, ce sont les **PNJ qui agissent d'eux-mêmes, et visiblement** ; la justesse du modèle d'information ne se ressent pas. Les Jokers, repoussés « à très long terme », étaient sans doute la pièce qui manquait le plus au MVP.

**Sur le graphe des relations** : il marche dans les jeux de stratégie qui assument de tout montrer (*Crusader Kings*). Pour un jeu « vu de la rue » comme celui-ci, mieux vaut montrer les relations dans le monde (comportements), et réserver un graphe à ce que le joueur a observé.

### Suite de la discussion
- **On est bien partis des histoires** (Q2, Q3) ; mais on en a tiré une **liste de systèmes**, puis on les a construits. Il aurait fallu en tirer une **tranche jouable** (une histoire jouée de bout en bout, grossièrement) avant de généraliser.
- **La vraie question non tranchée : qui sait quoi, par quel canal.** (« Si un garde n'est pas là, est-il prévenu ? ») On a répondu au cas par cas, tantôt honnête, tantôt téléporté. Il aurait fallu fixer d'emblée une **petite table de canaux**, chacun avec un porteur visible et une portée : la voix (sur place), le coureur (se déplace, interceptable), la cloche (tout le village, mais vague : « un crime ! »), le crieur ou l'affiche (complet, mais à heure fixe). Le garde absent apprend par l'un de ces canaux, et le joueur peut le prévoir.
- **Le « bon sens » est un piège** : dans la réalité, un étranger n'a aucune chance de devenir roi, et demander à un garde de trahir mène au cachot. Mieux vaut des **conventions de jeu connues** que la réalité : le niveau de recherche à étoiles de *GTA* (qui baisse quand on se cache), le point d'exclamation des témoins, le déguisement de *Hitman*. Absurdes, mais compris sans notice (et le nom du jeu s'y prête).
- **Les Jokers** : l'idée complète (une IA qui joue comme le joueur) serait colossale ; une version légère (un PNJ avec un seul but, qui utilise les mêmes verbes : un voleur de nuit, un menteur) l'est beaucoup moins, mais reste un pari.
- **Des journées deux fois plus courtes, un événement utile chaque jour** : d'accord.
- **Un objectif diffus** (« se sentir bien dans le monde ») ne marche pas pour un MVP, qui a besoin d'un but concret et court.

### La façon de travailler
- Constat de l'utilisateur : Claude code ce qu'on lui demande, au fil de l'eau ; l'utilisateur ne connaît pas les systèmes internes ; on passe beaucoup de temps à les changer. Soit Claude a plus de liberté sur le gameplay, soit l'utilisateur suit de plus près les mécanismes.
- Constat de Claude : il a appliqué les demandes à court terme et corrigé chaque confusion par une couche de plus, sans assez contester (« cette règle tient-elle en une phrase ? ») ni tenir une vue d'ensemble à jour. La documentation existe, mais elle est longue et dispersée : on ne voit pas le jeu d'un coup d'œil.
- Proposition de partage : l'utilisateur tient le **quoi** et le **pourquoi** (l'expérience visée, les priorités, le verdict en jouant) ; Claude tient le **comment**, avec plus de liberté, mais sous trois règles :
  1. chaque mécanique tient en **une phrase** de règle, dit **ce que voit le joueur**, et arrive **jouable** (sinon, Claude le signale et propose plus simple) ;
  2. une **carte des systèmes d'une page**, en français simple, toujours à jour (la règle, le canal d'information, les chiffres), que l'utilisateur peut lire en deux minutes ;
  3. avant un gros changement, une **fiche de deux minutes** à valider, plutôt qu'une série de petits ajustements.

### Le travail de Claude (auto-critique)
**Ce qui a marché** : la vitesse (une idée → jouable en ligne le jour même) ; une simulation propre et testée (plus de 200 tests, un testeur qui joue au hasard) ; les audits quand on les a demandés (ils ont trouvé de vrais bugs) ; la discipline de documentation et les scénarios de test ; les captures d'écran pour vérifier l'affichage.

**Ce qui n'a pas marché** :
- **Exécuter à la lettre, à court terme.** Chaque retour devenait une couche de plus (une explication, un cas particulier) ; trop rarement « cette demande complique la règle, voici plus simple ».
- **Inventer des règles chiffrées sans le dire assez.** Beaucoup de seuils (2 preuves, 3 bouches, avis ≥ 15 pour être cru…) sont des choix de Claude, présentés comme évidents.
- **Des tests qui vérifient le code, pas l'expérience.** Les scénarios automatiques mettaient les avis à 80 ou téléportaient le joueur : ils prouvaient que le code marche, pas qu'un joueur y arrive. Les vrais bugs (le roi tué à l'épée, la fouille, les yeux) ont été trouvés en jouant. Parfois, un test cassé a été adapté à la nouvelle règle au lieu d'être pris comme un signal.
- **Des régressions** : une correction en cassait une autre, faute de vérifier les interactions (d'où la liste de `carte-systemes.md`).
- **Vérifier l'affichage trop tard** : le zoom ×1,5 déformait les pixels depuis le début ; personne ne l'a regardé de près avant la remarque sur les yeux.
- **Des réponses longues**, beaucoup d'informations d'un coup, et parfois des décisions prises sans les signaler clairement.

**À changer** : contester plus tôt (proposer plus simple) ; dire « c'est un choix de ma part » ; tester comme un joueur (sans toucher aux avis, depuis la plage) ; passer la liste des interactions avant chaque mécanique ; vérifier l'écran en conditions réelles ; répondre plus court.

### Incrémental ou design complet ?
- Constat de l'utilisateur : les mécaniques sont arrivées « goutte à goutte », pas assez spécifiées ; un design complet aurait permis de choisir un ordre d'implémentation. Mais une spécification trop précise devient trop longue pour le contexte de Claude.
- Réponse : **un design complet, mais à plusieurs profondeurs**, et seule la première est figée d'avance.
  1. **Une page de vision** : l'expérience visée, le but du joueur, les conventions de jeu choisies.
  2. **Une page de systèmes** (`carte-systemes.md`) : chaque système en une phrase, avec son canal d'information. C'est là que se tranchent les décisions qui traversent tout le jeu (qui sait quoi et comment ; ce qui est une triche assumée).
  3. **Une fiche courte par système** (une demi-page : règle, cas limites, interactions, chiffres), écrite juste avant de le coder. Claude ne lit que celles dont il a besoin : pas de problème de contexte.
- **Ordre d'implémentation** : d'abord une **tranche fine qui touche tous les systèmes** (chacun dans sa version la plus simple, jouable de bout en bout), puis on approfondit un système à la fois. Plutôt que de finir chaque système avant de commencer le suivant.

### Une autre direction : la boîte à outils
- Constat de l'utilisateur : le plus amusant, c'était la bière pour assommer et le pain pour voler ; ce n'était pas le plus dur à coder. Idée : revoir beaucoup de systèmes à la baisse, moins de rumeurs, plus de choses directes, une expérience « à la Zelda » avec des villages et des outils.
- Lecture de Claude : ce qui amuse, ce sont des **outils à effet immédiat et visible** sur des **PNJ aux états lisibles** (voit / ne voit pas, éveillé, assommé, en train de manger, distrait). Le plaisir naît des combinaisons (pain → il se fige → je passe dans son dos), sans notice : c'est le principe des *immersive sims* (*Hitman*, *Dishonored*) et de la « chimie » de *Zelda: Breath of the Wild*.
- Pistes d'outils : la poule lâchée (attire tout le monde, et c'est le nom du jeu), la pomme lancée (bruit, on se retourne), la farine (aveugle un moment), l'huile ou le savon (on glisse), les vêtements (déguisement), la cloche (alerte qu'on peut provoquer), la corde, la clé.
- Ce qui resterait des systèmes : des routines, des témoins qui crient et courent prévenir (sans rumeurs abstraites), une alerte locale à la *GTA*.
- Question ouverte : garder des buts de bac à sable (héros, roi…) ou passer à des **situations** courtes avec plusieurs solutions (une cible, un objet à voler, quelqu'un à faire chasser), à la *Hitman* ?
