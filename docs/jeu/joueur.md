# Le joueur : ce qu'il fait, ses rôles, l'interface, la triche, la sauvegarde, les scénarios

**Code** : `joueur.ts` (récolter, acheter, vendre, l'ardoise, dormir, les panneaux, fabriquer, attendre, les dépôts, l'étal, les chantiers), `ordres.ts` (le joueur chef), `monde.ts` (`avancer`, le poste du garde, `joueurPeutAgir`), `sauvegarde.ts`, `scenarios.ts` ; affichage : `src/game/IleScene.ts` (le monde, les touches du monde), `HudScene.ts` (le HUD, les panneaux, la triche), `panneaux.ts` (sac, boutique, ardoise, dialogue, fabriquer, attendre), `carnet.ts` (Tab), `stockage.ts` (IndexedDB).

## Le départ
Le naufragé débarque sur la plage des plaines, à 7 h, **sans rien** (ni trait, ni place). **Chaque nouvelle partie a sa graine** (décidé, à la place du prologue) : elle change le départ (qui tient la poule, la fortune de chacun, le hasard des choix des PNJ) ; `?graine=…` rejoue la même ; N la rappelle.

## Les touches
ZQSD / flèches : marcher · **E** : agir (**une seule liste**, `ici.ts` : le texte en bas de l'écran annonce ce que fait E) (parler, commercer, lire l'ardoise, dormir chez soi, monter sur un point de vue, une tombe, son coffre, son étal) · **E sur un lieu de récolte ou un chantier** : travailler jusqu'à une heure choisie (le temps file) · **V** : voler (de dos) · **Espace** : frapper · **I** : le sac · **F** : fabriquer (le temps passe) · **Tab** : le carnet · **R** : manger · **N** : attendre (une heure, midi, le soir, demain matin), recommencer la journée, nouvelle partie · **P** (ou Échap) : la pause · **M** : la grande carte (ce qu'on a découvert) · **les chiffres** : choisir dans un menu (1 à 9, puis 0) · Échap : fermer · **F2** : la triche.

## Ce qu'il peut faire
- **Gagner sa vie** : récolter et vendre ; les commandes de l'ardoise (à la louée) ; travailler sur un chantier (payé à l'heure) ; prendre une place (à la louée) ; acheter une maison ; fabriquer.
- **Les rôles** : il est un candidat comme les autres (il monte en grade par la chaise musicale, ne tient jamais deux places). **Garde** : à son poste de 8 h à la fin de la journée, payé le lendemain par le capitaine qui vient le trouver ; absent trop longtemps, il perd sa place. **Marchand de place** : son étal (on lui achète quand il est là). **Noblesse** : payée chaque matin. **Capitaine, roi** : ses ordres (ci-dessous).
- **Les ordres** (décidé : « il le fait lui-même, dans le monde » ; « s'il ne fait rien, rien ne le fait à sa place ») : roi, il parle à **son capitaine** (la guerre, la paix, les raids), à **son intendant** (l'impôt, bâtir), à un banni (le pardon) ; capitaine, à ses gardes (les raids). **Quand c'est lui qui choisit pour une place** (capitaine : la garde ; roi : la noblesse), il va trouver quelqu'un : « 📋 Lui donner une place ».
- **La loi, la poule, la cour** : voir `loi.md`, `poule-cour.md`. Le joueur a faim comme tout le monde ; dormir le soigne.

- **Les mêmes règles que les PNJ** (le tronc commun, `noyau.md` §1) : la même fiche ; la faim, la fatigue, l'alerte qui retombe, la réaction de celui qu'on frappe ; **il peut mourir de faim** (six jours le ventre vide) ; **une place de noble ne fait de lui un soldat que s'il est chevalier** (comme les PNJ).

## L'interface
Le HUD dans les coins : l'heure, le bandeau du lieu, **ce qu'on peut faire ici** (une ligne), la bourse, les messages (qui restent un moment), les textes qui montent (+12 🥚, −2 ❤), les prénoms, les cœurs quand l'avis sur toi change, la flèche du regard, le cercle jaune, l'œil. La nuit et la portée de vue.
**Fait (retours V2)** : **la pause** (P, Échap) ; **les barres** de vie et de faim, toujours visibles (affamé : elle clignote) ; **« Équipé »** dans le sac (le meilleur outil du sac sert tout seul ; l'épée et ses coups) ; **la personne devant soi passe d'abord** quand on appuie sur E ; **les menus au clavier** (les petits menus, la discussion, l'ardoise sont numérotés) ; **M : la grande carte** ; **les enseignes** au-dessus des portes (🍞 ⚒ 🗡 🌿 🧵 🍺 🛡 👑, 🛒 les étals) et, devant une boutique, ses heures ou « personne au comptoir » ; l'ardoise dit clairement quand on prend (la louée, 7 h-8 h) et pourquoi une ligne est grisée.
**Le temps du joueur (fait, décidé)** : **travailler** — E sur un lieu de récolte ou un chantier : « une heure / jusqu'à midi / jusqu'au soir / jusqu'à la nuit » ; chaque durée dit ce qu'on y gagnera (≈ n bûches ; seules celles qui rapportent quelque chose sont proposées) ; le temps file (récolte = la formule commune, `recolteParHeure` ; le chantier paie l'heure) ; *à terme, un mini-jeu*. **La fatigue** (barre 💤, `fatigue`) : elle baisse éveillé (plus en travaillant) ; fatigué, on récolte, frappe et marche moins bien ; **on dort à toute heure, jusqu'à être reposé** (la nuit, jusqu'au matin ; déc. 2026) : **un lit repose tout** (chez soi ; **à la taverne, payé** : l'ardoise) ; **un abri** (grange, abri, paillasse : E dessus, gratuit) presque tout ; **par terre** (N), à moitié. **🐢** dit pourquoi on avance moins vite (affamé, fatigué, ivre, le sol). **La bière** (I, clic) : moins fatigué, un peu nourri ; trois de suite, ivre (la vue et la marche baissent).
**Les repères du rôle** (« comme des quêtes », début) : roi, garde, chevalier, capitaine voient dans le coin où sont leur capitaine, leur roi, leur intendant (« 🧭 ton capitaine Thibaut : au nord-est (12 pas) »). **Sur la carte (M, T34)** : ces gens (un rond bleu, là où ils sont) et les lieux de son service (un carré : son poste ; la caserne pour qui sert le royaume, l'armurerie pour le capitaine ; le trésor pour le roi).
*À faire* : le carnet refait (à revoir avec l'utilisateur) .

## La triche (F2)
M : la carte de l'île (clic : y aller ; la poule) · G : traverser les murs · B : la vue des PNJ · H : +1 heure · O : +100 œufs d'or · **K** : devenir roi, **J** : devenir capitaine (du royaume où l’on est) · **L** : les scénarios de test · + / − : le temps plus ou moins vite · Maj : courir · clic sur un PNJ : le suivre (sa fiche : ce qu'il fait et pourquoi) · le tableau de bord (population, or, guerre…).

## La sauvegarde
Automatique **à l'aube** (6 h, dans le navigateur : IndexedDB) ; au lancement, on reprend sa partie ; N : « recommencer la journée » (retour à l'aube), « nouvelle partie ». Une adresse de test (`?x=…`, `?scenario=…`) ne charge ni ne sauve rien. Une sauvegarde d'une ancienne version du jeu qui ne vit plus est écartée avec un message (« nouvelle partie »), au lieu de bloquer ; lire la sauvegarde ne bloque jamais plus de quelques secondes.

## Les scénarios de test (F2 puis L, ou `?scenario=…`)
Chaque scénario est une fiche dans `src/sim/scenarios.ts` : un titre, le système testé, **ce qu'il prépare** (où l'on est, l'heure, son rôle, l'état du monde) et **ce qu'il faut observer**. Un test (`tests/scenarios.test.ts`) lance chacun et vérifie qu'il arrive bien ce qu'il promet. **À chaque lot, on ajoute ou met à jour les scénarios des systèmes touchés** (plus de long document à tenir à jour).

## Tests
`tests/joueur.test.ts` (le naufragé, la besace, une maison, une commande, un champ), `tests/ordres.test.ts`, `tests/audit.test.ts` (garde payé, monter en grade), `tests/sauvegarde.test.ts`, `tests/scenarios.test.ts`.
