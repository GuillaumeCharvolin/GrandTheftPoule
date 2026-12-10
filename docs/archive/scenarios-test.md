# Scénarios de test

> À chaque incrément, Claude ajoute ici des scénarios précis à jouer, avec l'adresse de départ et ce qu'il faut observer.

## V2 — la sauvegarde, le combat entre PNJ, la guerre, le joueur roi
> **Nouveau** : **la sauvegarde** (automatique à l'aube ; au lancement, on reprend sa partie ; N : « recommencer la journée », « nouvelle partie ») ; **le combat entre PNJ** comme le MVP (on s'approche, on frappe, les PV baissent ; les embuscades et les arrestations sont de vrais combats) ; **la guerre** (les rois qui se fâchent, la déclaration et les alliances, les raids, les prisonniers, « casser », la paix) ; **le joueur roi ou capitaine** décide en allant voir quelqu'un. Triche (F2) : **K** devenir roi ici, **J** devenir capitaine ici ; la ligne « guerre : … ».

### W1. La sauvegarde
- **Adresse** : …/v0.3/ (une vraie partie, sans paramètres)
- **À faire** : joue jusqu'au lendemain 6 h (ou N → demain matin).
- **À observer** : « 💾 L'aube : la partie est sauvée. » Recharge la page : « On reprend ta partie (jour …, à l'aube) » ; tu es là où tu étais à l'aube, avec ta bourse.
- **À faire** : N → « Recommencer la journée » (tout revient à l'aube) ; N → « Nouvelle partie » (le prologue repart).

### W2. Le combat entre PNJ
- **Adresse** : …/v0.3/?x=50&y=30&heure=10 (le petit massif, sur le chemin), en triche (F2) : regarde une embuscade (ligne « embuscades en cours ») ou suis un garde près d'un bandit recherché.
- **À observer** : les bandits courent sur le passant et frappent (⚔) ; il rend les coups (garde, courageux, fort) ou s'enfuit (😱) ; assommé (💫), il se fait prendre sa bourse ; un garde qui voit un bandit recherché se jette sur lui et l'emmène au cachot.

### W3. La guerre (et le joueur roi)
- **Adresse** : …/v0.3/?x=93.4&y=62.3&heure=9 (la place des plaines), F2 puis **K** : tu es roi des plaines.
- **À faire** : va à la caserne (au nord-ouest de la place), parle au capitaine Aymeric (E) : « ⚔ La guerre et la paix » → « Déclarer la guerre à port ». Puis « ⚔ Ordonner un raid » → « Raid contre port : piller le trésor ».
- **À observer** : « ⚔ La guerre : plaines contre port… » ; la troupe part (6 gardes, bulle ⚔) ; en accéléré (+), suis-les jusqu'au port : les gardes du port se jettent sur eux, les habitants fuient (😱) ; « le raid de plaines pille le trésor de port » ; des prisonniers (⛓, « est prisonnier ») au cachot ; parfois un mort (une fois sur dix).
- **À faire** : parle à l'intendante (Ermengarde, au château) : « 📜 L'impôt » (bas, haut…), « 🏗 Bâtir » (un champ de plus, agrandir une maison…).
- **À faire** : au capitaine, « Vouloir la paix avec port (ton usure : … % · la leur : … %) » : si leur roi est usé (ou tient la poule), c'est la paix tout de suite ; sinon « il refuse pour l'instant », et la paix se fera quand il la voudra aussi (« le roi de port veut la paix »).
- **Sans tricher** : la poule enrichit les montagnes ; les deux autres rois les jalousent, s'allient et finissent par déclarer la guerre (ligne « guerre : … » en triche) : raids pour prendre la poule, piller, casser un lieu (il perd un palier : le roi le fait réparer), capturer le roi (il perd sa couronne).
- **Dans un raid, tu peux mourir** (une fois sur dix) : « ☠ Tu es mort », N → recommencer la journée.

## V2 — les chantiers sans constructeur
> **Changé** (décidé) : **plus de constructeur** (les 5 des montagnes sont devenus journaliers). Un chantier **embauche des journaliers à la louée** (au plus 3), **les paie à l'heure, sur place, avec sa caisse** (2 œufs d'or l'heure) ; **un meilleur outil va plus vite** ; un ouvrier **prend l'argent dans la caisse, va acheter les matières** au marché du royaume et les rapporte ; ce que personne ne vend dans le royaume va sur l'ardoise. **Le joueur peut y travailler** (tenir E). Ce qui reste d'une maison agrandie (or, matières) va dans le coffre de la maison.

### W11. Un chantier
- **Adresse** : …/v0.3/?x=93.4&y=62.3&heure=9 (la place des plaines), F2 puis **K** (roi des plaines). Va voir l'intendante (au château) : « 🏗 Bâtir » → un projet.
- **À observer** : un tas de planches et de pierres apparaît là où l'on bâtit. Le lendemain à la louée (7 h, à la taverne), l'ardoise montre « 🔨 le chantier … : 2 œufs d'or l'heure… il manque … » ; en triche, le journal : « X est embauché au chantier ». Suis-le : « va chercher pierre pour le chantier (…) » au marché, puis il revient ; quand tout est là, trois ouvriers « travaillent au chantier » (🔨), de 8 h à 18 h. Fini : « chantier fini » (une place de plus à la taverne, une maison qui grandit).
- **Toi** : sur le tas, « tiens E : travailler au chantier » : « +2 🥚 une heure au chantier ». Sans les matières : « le chantier attend ses matières ». Avec un outil dans ton sac, le travail avance plus vite.

## V2 — l'armurerie, les tombes et les coffres, la poule qui se vend à pied, les rôles du joueur
> **Nouveau** (décidé) : **l'armurerie** (le capitaine garde des épées ; elles ne cassent plus toutes seules, seulement en frappant) ; **la tombe** (ce qu'un mort portait reste là où il est tombé ; l'héritier vient le chercher) et **le coffre de la maison** (on y range, on y reprend) ; **la poule** : usé, on va la vendre à pied ; à bout, on l'abandonne (le premier venu la ramasse) ; le roi dépose les œufs au trésor ; **le joueur qui choisit** (capitaine, roi, tavernier) donne lui-même les places ; **l'étal du joueur marchand** ; **les chevaliers sont des soldats**.

### W7. L'armurerie
- **En triche** (F2), suis un garde pendant un combat (une embuscade, un raid) : son épée s'use à chaque coup ; cassée, « va prendre une épée (L'armurerie…) » ; à la caserne, il en reprend une. Le capitaine (fiche F2) tient l'armurerie : son stock et sa caisse, regarnie le matin avec la paie.

### W8. La tombe et le coffre
- **En triche**, regarde le journal : « X est mort » ; une petite stèle grise là où il est tombé ; son héritier vient la vider (« va chercher ce qui lui revient »). Sans héritier, l'intendant vient chercher l'or pour le trésor.
- **Toi** : E sur une stèle : « prendre » (si c'est à toi) ou « fouiller » (un vol, si on te voit). Avec une maison : E au milieu de la maison : ranger ton sac dans ton coffre, ou le reprendre.

### W9. La poule, à pied
- **En triche**, quand celui qui tient la poule est usé : « part vendre la poule à … » : il marche jusqu'à l'acheteur (le roi au château, ou un marchand). À bout, « abandonne la poule » : un rond jaune par terre ; le premier qui passe la ramasse (toi aussi : E).

### W10. Les rôles du joueur
- **Capitaine** (F2, J) : une place de garde libre n'est plus prise à la louée ; parle à un journalier adulte : « 📋 Lui donner une place » → la garde. **Roi** (K) : pareil pour la noblesse (adouber quelqu'un).
- **Marchand** (une place de marchand sur une place de marché) : « E : ton étal » : pose ta marchandise ; tant que tu es là, on vient t'acheter (et te vendre) au prix du jour.
- **En guerre** : les chevaliers partent en raid avec la garde et défendent le château.

## V2 — la paix par l'usure, la présence
> **Changé** (décidé) : **plus de tribut ni de rançon** ; **la paix, c'est quand les deux rois la veulent** : chaque royaume s'use à la guerre (chaque jour ; plus vite à chaque mort ou prisonnier des siens, trésor pillé, lieu cassé, roi pris) ; un roi usé veut la paix, celui qui tient la poule aussi ; un roi qui tombe ne finit plus la guerre. **Une règle de présence** : on n'attend sa paie, on ne lève l'impôt, on ne part en mission, on ne prévient un garde, on ne donne à manger que si l'on est là (ni prisonnier, ni parti en raid). **Le lit de la taverne** se paie en y arrivant.

### W6. L'impôt le soir, la montée en grade
- **Adresse** : …/v0.3/?x=93.4&y=62.3&heure=18&jour=5 (le soir de l'impôt dans les plaines), avec une maison ou une place dans les plaines (triche : K, ou achète une maison).
- **À observer** (F2, suis l'intendante Ermengarde) : à 19 h, « lève l'impôt (…) » de maison en maison, puis la taverne ; si tu es là quand elle passe : « L'intendant passe (…) : tu paies … œufs d'or » ; si tu n'es pas là, tu ne paies pas cette semaine.
- **Montée en grade** : recrue dans la garde (louée), quand une place au-dessus se libère, le lendemain à 6 h : « Tu montes en grade : garde (…) ».

### W5. La paix par l'usure
- **Adresse** : …/v0.3/?x=93.4&y=62.3&heure=9, F2, **K**, au capitaine : déclare la guerre au port.
- **À observer** (en accéléré ; F2 : la ligne « guerre : plaines ⚔ port (usure 12/30) ») : l'usure monte chaque jour, et d'un coup à chaque perte (prisonniers, pillage). Au bout de quelques jours, « le roi de port veut la paix… : si tu la veux aussi, dis-le à ton capitaine » ; « Vouloir la paix » → « la paix entre plaines et port (les deux rois la veulent) » ; les prisonniers rentrent ; une trêve de 10 jours.
- **Sans tricher** : celui qui prend la poule veut aussitôt la paix (« il tient la poule : il n'a plus rien à gagner ») ; l'autre continue jusqu'à être usé.

## V2 — audit de la guerre et du combat
> **Corrigé** : les coups partent **au contact** (avant : à plus de six fois la taille d'un personnage) ; le joueur frappe et vole **devant lui, au contact** (« E parler » s'affiche un peu plus loin) ; **les soldats attaquent à vue** (même en route vers leur but), sentent un ennemi tout près même dans leur dos, et **viennent aider un des leurs** qui se bat ; **le joueur roi capturé perd sa couronne** (et sa poule) ; **frapper un ennemi en guerre n'est pas un crime**.

### W4. La défense et la capture du roi
- **Adresse** : …/v0.3/?x=93.4&y=62.3&heure=9, F2, **K** (roi des plaines). Va à la caserne, parle au capitaine : déclare la guerre aux montagnes.
- **À observer** (en accéléré, +) : les montagnes envoient des raids ; quand la troupe arrive, les gardes des plaines qui la voient (ou l'entendent se battre) se jettent dessus ; les combattants se frappent **au contact** ; des prisonniers (⛓) dans les deux camps ; la troupe bat en retraite si elle perd la moitié des siens.
- **Si un raid vient « capturer le roi »** : la troupe vient à toi ; si tu tombes, « ⛓ Tu es fait prisonnier… » et « le roi (le naufragé) est capturé : il perd sa couronne » ; le lendemain matin, un autre roi. Le temps file au cachot ; à la paix, ou au bout de 3 jours, tu es relâché, avec quelques heures pour rentrer sans être attaqué.
- **Frappe un soldat ennemi** (Espace, au contact) : pas d'étoile (« ★ ») dans ton royaume.

## Après les tests de la V1 — lot 2 : plus rien à distance
> **Nouveau** : les boutiques sont à ceux qui y travaillent (chacun se paie le soir selon ses heures) ; **chaque marchand a son étal** (sa bourse, sa marchandise) ; **le cadeau de naissance** ; **demander à manger** à quelqu'un qui t'apprécie ; **le capitaine porte la paie** ; **l'impôt seulement là où passe l'intendant**. Tout se voit en mode triche (F2, clic sur un habitant pour le suivre).

### M1. L'étal du marchand
- **Adresse** : …/v0.3/?x=93.4&y=62.3&heure=10 (la place des plaines)
- **À faire** : F2, clic sur Perrine (la marchande). Vends-lui un poisson ou une gerbe (E, commercer).
- **À observer** : sa fiche montre « Son étal · sa bourse · stock : … » ; après ta vente, ce que tu as vendu apparaît dans **son** stock, et sa bourse a baissé d'autant.

### M2. La boutique sans patron
- **Adresse** : …/v0.3/?x=92.6&y=63.4&heure=16 (l'outillerie des plaines)
- **À faire** : F2, clic sur un outilleur ; N (attendre) jusqu'au soir.
- **À observer** : « Boutique (à ceux qui y travaillent) : … · caisse … · stock … » ; vers 17 h, chaque outilleur encore là voit sa bourse monter (sa part, selon ses heures) et la caisse redescendre vers 60. Le matin, plus personne ne remet de sa bourse dans la caisse.

### M3. La paie du capitaine
- **Adresse** : …/v0.3/?x=93.4&y=62.3&heure=6 (les plaines, avant 7 h)
- **À faire** : F2, clic sur Aymeric (le capitaine), puis attends 7 h.
- **À observer** : « va prendre la paie au trésor » (il va au château), puis « porte la paie (…) » : il va voir chaque garde, chaque noble, chaque clerc, le plus proche d'abord ; la bourse de chacun monte quand il le rejoint. Un garde que le capitaine ne voit pas de la journée n'est pas payé (trois jours de suite : il quitte la garde).

### M4. Demander à manger
- **En triche**, suis un journalier sans le sou ou un enfant qui vient de naître (« naissance : … » dans le journal F2).
- **À observer** : l'enfant naît avec quelques dizaines d'œufs d'or et un ou deux repas (le cadeau de ses parents) ; quand quelqu'un a faim et n'a plus rien, « 🙏 va demander à manger (…) » : il rejoint celui qui l'apprécie le plus (souvent un parent), qui lui donne un repas s'il en a plus d'un.

### M5. L'impôt là où passe l'intendant
- **À observer** (en triche, le journal, un jour multiple de 5) : la tournée passe par les maisons **et les boutiques** ; « fin de la tournée … (N pas visitées : elles ne paient pas) » si elle n'a pas fini à 20 h.

## Après les tests de la V1 — lot 1 : voir et être vu, le confort, le comptoir, l'économie refondue
> **Nouveau** : la **vue du MVP** (chacun regarde quelque part : la flèche au sol ; un PNJ voit un cercle devant lui, rien dans son dos, coupé par les murs) ; **l'œil** (jaune : te verrait ; rouge : t'a vu) ; **le cercle jaune** sous la cible, avec les touches et les témoins ; **V : voler, de dos** ; **les cœurs**, les **textes qui montent**, **N : attendre** ; mode triche : **B** (la vue des PNJ), **G** (traverser les murs), **M** (la carte, avec 🐔) ; **le comptoir et l'établi** ; **l'économie refondue** (des œufs d'or de poche ; des récoltes à la mesure des besoins).

### L1. Voir et être vu
- **Adresse** : …/v0.3/?x=93.4&y=62.3&heure=11 (la place des plaines)
- **À observer** : une petite flèche blanche au sol devant chaque habitant (là où il regarde) ; les prénoms au-dessus de chacun ; l'écran montre un peu plus loin qu'avant, et la molette ne recule plus au-delà (sauf en triche).
- **À faire** : approche-toi de quelqu'un **de face**, puis passe **dans son dos**.
- **À observer** : un cercle jaune sous lui ; en bas, « E parler · V voler sa bourse (vol) · Espace frapper (agression) · 2 témoins : … » (en rouge s'il y a des témoins) ; un œil jaune au-dessus de ceux qui te verraient. De face : « (de face : pas de vol) ».
- **À faire** : de dos, sans témoin, V.
- **À observer** : « Tu prends … œufs d'or à … Personne ne t'a vu. », et « +… 🥚 » qui monte au-dessus de ta tête. Recommence devant quelqu'un qui regarde : « On t'a vu ! », un œil rouge au-dessus des témoins, et le témoin court prévenir un garde.

### L2. Voler la poule (de dos)
- **Adresse** : …/v0.3/?x=50&y=12&heure=10 (la salle du trône des montagnes) ; F2 puis M : la 🐔 est sur la carte.
- **À faire** : passe dans le dos du roi (attention à la cour : les yeux jaunes), V.
- **À observer** : « V voler la poule (vol) » quand tu es dans son dos ; la poule passe chez toi (🐔 en haut à gauche) ; le lendemain matin, « la poule a pondu : +60 œufs d'or ».

### L3. Le confort
- **N** : « Attendre une heure / midi / le soir / demain matin » ; le monde continue (« ⏳ tu attends… »).
- **Les cœurs** : achète quelque chose, livre une commande, parle à quelqu'un : des ❤ montent au-dessus de lui ; frappe-le : 💔.
- **Les messages** restent une dizaine de secondes.
- **Triche (F2)** : B montre la vue de chaque PNJ (un disque devant lui ; rouge pour les gardes), G traverse les murs, O : +100 œufs d'or.

### L4. Le comptoir et l'établi
- **Adresse** : …/v0.3/?x=92.6&y=63.4&heure=10 (l'atelier de l'outilleur, dans les plaines)
- **À observer** : **un seul** outilleur au comptoir, juste derrière la porte (« ⚒ … tient boutique ») ; les autres au fond, à l'établi (« 🔨 … travaille à l'établi »). À midi, quand celui du comptoir part manger, un autre prend sa place. Pareil aux moulins, à la forge, à l'herboristerie, au tissage, à la taverne.

### L6. Récolter partout (Q5) et les sacs des récoltants
- **Adresse** : …/v0.3/?x=93.4&y=62.3&heure=9 (la place des plaines), puis va dans un champ, sur le quai du port, dans la carrière, près d'un berger.
- **À observer** : « tiens E : récolter … (à la main, lentement) » partout où quelqu'un récolte ; en tenant E, une gerbe ou un poisson de temps en temps (bien plus lentement qu'un fermier ou un pêcheur avec son outil).
- **En triche** (clic sur un pêcheur, un fermier) : leur sac ne déborde plus (quelques poissons, une dizaine de gerbes) ; le soir, s'il leur en reste, ils vont vendre chez l'acheteur suivant.

### L5. L'économie refondue
- **Adresse** : …/v0.3/ (une vraie partie)
- **À observer** : des œufs d'or « de poche » (quelques dizaines sur la plupart des gens, deux ou trois cents sur les riches : parle-leur, ou suis-les en triche) ; un pain vaut environ 5 œufs d'or, une journée de travail en rapporte environ 20 ; un lit à la taverne : 2 ; une maison en bois : 120 (moins si elle reste invendue) ; un fermier ramasse une dizaine de gerbes par jour, pas une centaine ; à la main, une bûche toutes les deux heures environ.
- **À juger** : est-ce que ça a du sens ? Le rythme (une maison en bois en une douzaine de jours de jeu, soit 2 h) ?
- **En triche** : la ligne « trésors » ; un royaume dont le trésor déborde ne lève plus l'impôt (« pas d'impôt cette semaine ») ; un garde qui n'est plus payé quitte la garde ; un artisan que sa place ne nourrit plus redevient journalier.

## V1 — la poule et le prologue
> **Nouveau** : **le prologue** (l'île vit 15 jours sans toi ; on débarque au jour 16 : une dizaine de secondes de chargement ; pas dans les adresses de test avec `x`, `jour` ou `heure`, ni avec `?prologue=0`) ; **la poule** (🐔) ; **les hauts faits** ; **l'adoubement** ; **le mariage** ; **la succession**. Mode triche : « poule : chez X · usure · cherchée par · hauts faits ».

### 1. Une vraie partie
- **Adresse** : …/v0.3/ (sans rien)
- **À faire** : joue ! De naufragé à roi : une maison, une place, un haut fait, l'adoubement, puis la couronne (le favori de la cour, le mariage, ou la force).
- **À juger** : **le rythme** (le but : sa maison en 2 h, chevalier en 6 h, roi en 10 h), la difficulté, la lisibilité, le ton.

### 2. Voler la poule
- **Adresse** : …/v0.3/?x=50&y=12&heure=10 (la salle du trône des montagnes)
- **À faire** : (depuis le lot 1 : de dos, V) vole la poule au roi.
- **À observer** : ★ (si la cour t'a vu) ; 🐔 en haut à gauche ; le lendemain à 6 h, « la poule a pondu : +60 œufs d'or » ; à la taverne des montagnes, l'ardoise dit que le roi cherche sa poule. Puis rends-la (E au roi, « Rendre la poule ») : un haut fait, une récompense, et le roi t'apprécie.

### 3. L'adoubement
- **Après un haut fait** (rendre la poule, ou assommer un chef de bande recherché) et quand le roi t'apprécie (parle-lui souvent, rends-lui service) : E au roi, « Demander à être adoubé ».
- **À observer** : « tu es chevalier » ; Tab → Moi : l'échelle de la cour ; la paie chaque matin.

### 4. La poule qui circule (mode triche)
- **Adresse** : …/v0.3/?jour=60 puis F2
- **À observer** : la ligne « poule » : chez qui, son usure ; dans les événements, « la poule passe à… (vendue, rachetée, prise par le chef) ».

## V1 en construction — v0.9 : la loi et l'ombre
> **Nouveau** : **Espace : frapper** (à 0 point de vie, assommé ; frapper un assommé, c'est le tuer) ; dans le dialogue, **voler sa bourse** ; les étoiles en haut à gauche (★ recherché, ★★★ banni) ; **se rendre ou fuir** devant un garde ; **payer, se battre ou fuir** devant des bandits ; **demander pardon** au roi.

### 1. Un crime vu
- **Adresse** : …/v0.3/?x=93.1&y=61.9&heure=10 (la place des plaines, du monde partout)
- **À faire** : approche-toi de la marchande et **Espace** deux ou trois fois.
- **À observer** : elle se défend (ou s'enfuit, selon son caractère) ; un témoin crie (❗) et court vers un garde ; quand le garde l'apprend : « ★★ recherché ici » ; le garde vient et te somme de te rendre : **se rendre** (le cachot jusqu'au matin) ou **fuir** (il te poursuit).

### 2. Un crime que personne ne voit
- **Adresse** : …/v0.3/?x=91&y=56&heure=23 (la nuit, près du château)
- **À faire** : trouve quelqu'un qui dort seul chez lui, **E**, « Voler sa bourse ».
- **À observer** : « Personne n'a rien vu » : pas d'étoile.

### 3. Une embuscade
- **Adresse** : …/v0.3/?x=66.4&y=31.5&jour=2&heure=9.5 (le col, sur le chemin des plaines aux montagnes ; les embuscades ont lieu les jours pairs, de 9 h à 16 h)
- **À faire** : attends sur le chemin (F2, H pour avancer d'une heure si besoin).
- **À observer** : « Des bandits te barrent la route : ton or ou la vie ! » — payer, se battre (Espace), ou fuir. Assommé par eux, tu te réveilles la bourse plus légère.

### 4. Les bandes (mode triche)
- **Adresse** : …/v0.3/?jour=60 puis F2
- **À observer** : dans le panneau, le nombre de bandits et de crimes ; dans les événements : « X, affamé, rejoint la bande », « X quitte la bande et revient », « les gardes arrêtent X, bandit recherché ».

## V1 en construction — v0.8 : le pouvoir et le commerce
> **Nouveau** : **F : fabriquer** (une liste ; à ton atelier, plus vite) ; outils de bois, de pierre, de fer ; épées ; les chantiers (🔨) et le constructeur ; la tournée de l'impôt (📜, escortée 🛡) ; les lieux de savoir (parle à l'intendant, au capitaine ou à un sergent, à l'aubergiste du comptoir) ; les échelles dans le carnet (Tab → Moi).

### 1. Fabriquer
- **Adresse** : …/v0.3/?x=71&y=60 (le bois des plaines)
- **À faire** : ramasse 3 bûches (tenir E), puis **F** : « outil de bois » ; regarde le temps passer (4 h : ce n'est pas ton métier) ; vends-le au marché, ou garde-le : tu récoltes alors deux fois plus vite.
- **À observer** : ce qui manque est grisé avec la raison (« il faut 2 minerai de fer »).

### 2. La tournée de l'impôt
- **Adresse** : …/v0.3/?x=93&y=62&jour=5&heure=9.5 (jour de l'impôt, dans la ville des plaines) puis F2
- **À observer** : l'intendante (📜 « lève l'impôt (Maison X) ») va de maison en maison, un garde (🛡) la suit ; à la fin, « fin de la tournée de l'impôt : N œufs levés » dans le panneau de triche. Si tu as une maison, elle passe chez toi.

### 3. Les chantiers
- **Adresse** : …/v0.3/?jour=40 puis F2, M (la carte) : suis un constructeur (role constructeur, des montagnes)
- **À observer** : « travaille au chantier (agrandir Maison X) » ; il traverse l'île ; une fois fini, la maison change de murs (pierre, puis fer) ; les familles s'agrandissent. Sur l'ardoise : « le chantier (…) demande 20 pierre ».

### 4. Les lieux de savoir
- **Adresse** : …/v0.3/?x=91&y=56&heure=10 (le château des plaines) ; parle à l'intendante (E), « Le royaume en chiffres » ; puis au capitaine ; puis, au comptoir (…?x=49.7&y=44.3), à l'aubergiste : « Les prix de l'île ».
- **À observer** : Tab → « Les royaumes » : la population, le trésor, l'impôt, les chantiers, la garde, les prix de toute l'île, **avec qui te l'a dit et quand**.

### 5. Devenir garde
- **Adresse** : …/v0.3/?jour=30&x=94.4&y=59.6&heure=7.2 (s'il y a une place de recrue annoncée)
- **À faire** : achète une épée (la forge du port, ou un marché ; F2 puis O pour les œufs) ; à la louée, prends la place de recrue ; va à ton poste chaque jour.
- **À observer** : le matin, « l'intendant te paie » si tu étais à ton poste ; sinon pas de paie, et au bout de trois jours le capitaine donne ta place à un autre. Tab → Moi : l'échelle de la garde.

## V1 en construction — v0.7 : les gens
> **Nouveau** : les traits, les relations, les choix qui mélangent les deux ; **E près de quelqu'un : lui parler** ; **E devant un panneau : le lire** ; **Tab : le carnet** (Tab encore : onglet suivant ; molette : défiler). Le soir, des bulles 🍻 / 💢 : deux amis trinquent, deux ennemis se disputent.
> **Ce qu'on juge ici** : est-ce que les gens ont l'air d'avoir un caractère ? les raisons (« il a eu la place : … ») sont-elles claires ? le carnet est-il utile sans expliquer les règles ?

### 1. Parler aux gens
- **Adresse** : …/v0.3/?x=94.4&y=59.6&jour=2&heure=19.5 (la taverne des plaines, le soir)
- **À faire** : approche-toi de quelqu'un, **E** ; recommence avec deux ou trois personnes ; puis **Tab** → « Les gens ».
- **À observer** : son rôle, son âge, ses traits (« ambitieuse, frêle »), ce qu'il pense de toi et pourquoi, ce qui lui manque (« je cherche une place », « il nous manque des herbes »), ses amis (« Perrin ? Un ami. »). Tout s'inscrit dans le carnet, daté.

### 2. Le tavernier, lieu de savoir
- **Même adresse** ; trouve le tavernier ou la tavernière (derrière le comptoir), **E**, « Qui s'entend avec qui ? (offrir une bière) » (F2 puis O si tu n'as pas les œufs).
- **À observer** : « N liens, dans ton carnet » ; dans « Les gens », en bas : « ce qu'on t'a dit des autres », avec la date. **Est-ce que ça donne envie d'aller à la taverne ?**

### 3. Les bulles du soir
- **Même adresse**, reste dans la taverne de 19 h à 22 h.
- **À observer** : « 🍻 Jeannot trinque avec Mathilde » ; parfois « 💢 … se dispute avec … » ; ce que tu as vu s'inscrit dans le carnet (« vus boire ensemble, jour 2, 20 h »).

### 4. Les panneaux et la carte
- **Adresse** : …/v0.3/ (la plage) ; monte vers la ville par le chemin 6.
- **À faire** : **E** devant le panneau à l'entrée de la ville ; **Tab** jusqu'à « La carte ».
- **À observer** : la carte est blanche sauf ce que tu as vu et ce que les panneaux t'ont appris (la ville, les chemins qui en partent) ; un camp de bandits n'apparaît que si tu tombes dessus.

### 5. Les raisons des choix (mode triche)
- **Adresse** : …/v0.3/?jour=30 puis F2
- **À observer** : dans les trois derniers événements du panneau de triche, « à la louée, X a eu … : il est habile pêcheur et le tavernier l'apprécie », « X monte : sergent : … », « X et Y se mettent en couple (amis) ». En suivant quelqu'un : ses traits.

## V1 en construction — v0.6 : les familles et les places
> **Nouveau** : on vieillit (une année = 10 jours ; on naît à 10 ans, on meurt à 50) ; les couples, les naissances, l'héritage ; les places qui se libèrent et la chaise musicale ; **la louée** (7 h-8 h) et **l'ardoise de la taverne** (les commandes, les places, les maisons à vendre) ; le lit à la taverne pour les journaliers ; les migrations ; les naufragés.
> **Nouvelles touches** : **E à la taverne** : lire l'ardoise (et, de là, commercer avec la taverne) · **E devant sa maison** : dormir jusqu'au matin (à partir de 19 h). **Mode triche** : **O** +1 000 œufs ; le panneau dit la population, les places libres, les naissances et les morts, et les trois derniers événements ; en suivant quelqu'un : son âge, sa famille, sa commande.
> **Dans l'adresse** : `&jour=…` fait vivre l'île des jours entiers avant de commencer (compter environ 1 seconde de chargement pour 5 jours).

### 1. La louée et l'ardoise
- **Adresse** : …/v0.3/?x=94.4&y=59.6&heure=7.2 (dans la taverne des plaines, à la louée)
- **À faire** : **E** pour lire l'ardoise ; regarde les commandes et les annonces ; attends 8 h et relis-la.
- **À observer** : « c'est la louée : on peut prendre » ; les journaliers (📋) sont là ; à 8 h, ce qu'on ne peut plus prendre est grisé, **avec la raison** (« on prend à la louée, de 7 h à 8 h »). Le bouton « Commercer avec la taverne » ouvre l'échange.

### 2. Une commande : récolter, puis livrer
- **Adresse** : …/v0.3/?x=52.6&y=16.1&jour=3&heure=7.2 (la taverne des montagnes, à la louée du jour 3)
- **À faire** : **E**, prends la commande d'herbes du tissage (s'il en reste une : sinon, un journalier a été plus rapide que toi) ; va cueillir des herbes dans la forêt du nord ou la forêt noire (tenir E) ; reviens à l'atelier de tissage (…?x=52.9&y=20) et **E** : « Livrer la commande ».
- **À observer** : la commande s'affiche en haut à gauche (📦) ; on est payé à la livraison, par la boutique ; livrée en partie, il en manque encore ; échue, elle revient sur l'ardoise mieux payée. **Est-ce que ça vaut le trajet ?**

### 3. Acheter une maison, et y dormir
- **Adresse** : …/v0.3/?x=94.4&y=59.6&heure=7.2
- **À faire** : F2, **O** trois fois (3 000 œufs) ; **E** : achète « la maison libre (plaines) » ; va devant sa porte (…?x=89.6&y=62.4) ; attends 19 h (H en mode triche) ; **E** : dormir.
- **À observer** : en haut à gauche, 🏠 et le nom de ta maison ; en dormant, le temps file jusqu'à 6 h. *(Sans triche, il faut environ 2 500 œufs : le rythme cible est d'avoir sa maison en 2 h de jeu.)*

### 4. Prendre un champ
- **Adresse** : …/v0.3/?x=94.4&y=59.6&jour=120&heure=7.2 (il faut une place libre : vers le jour 120, des fermiers sont morts de vieillesse ; chargement d'une vingtaine de secondes)
- **À faire** : **E**, regarde les annonces ; s'il y a « un champ (fermier) », prends-le (F2, O si tu n'as pas les œufs) ; va à ton champ (son nom s'affiche en haut à gauche) et tiens E.
- **À observer** : tu récoltes du blé (à la main : deux fois moins vite qu'avec un outil ; un outil dans le sac et tu vas au rythme d'un fermier). Le prix d'une place que personne ne prend baisse de moitié tous les deux jours. *(Pour l'instant, le joueur ne peut prendre que les places des récoltants : fermier, bûcheron, carrier, mineur, berger, pêcheur.)*

### 5. Une famille au fil des années
- **Adresse** : …/v0.3/?jour=40 puis F2
- **À faire** : regarde le panneau du mode triche (les gens, les naissances, les morts, les trois derniers événements) ; clique sur un enfant (les petits ronds) pour le suivre.
- **À observer** : son âge, ses parents, sa maison ; les enfants vont à la louée à 7 h (ils sont journaliers) ; les couples se forment entre gens qui passent leurs soirées ou leurs journées au même endroit, et vivent dans la maison de l'un des deux. **Est-ce que ça a l'air vrai ?**

### 6. Les naufragés et les migrations
- **Adresse** : …/v0.3/?jour=150&x=81.4&y=83 puis F2
- **À observer** : quand l'île a bien plus de places libres que de journaliers, une barque s'échoue de temps en temps sur la plage (le panneau du mode triche le dit) ; les naufragés montent à la taverne des plaines ; un journalier sans place depuis quelques jours part vers un royaume qui en annonce.

## V1 en construction — v0.3 : l'île
> **En ligne** : https://guillaumecharvolin.github.io/GrandTheftPoule/v0.3/ (ou `npm run dev` sur la branche `v0.3`, puis http://localhost:5173/).
> **Touches** : ZQSD ou flèches pour marcher · **E** monter sur un point de vue (bouger pour redescendre) · **molette** zoom · **F2** le mode triche : **M** la carte de l'île (clic : y aller), **Maj** courir ×8, **N** traverser les murs, **+ / -** accélérer le temps, **H** une heure de plus.
> **Dans l'adresse** : `?x=…&y=…` (une position, en coordonnées de l'île) et `&heure=…` (l'heure du premier jour).
> **Ce qu'on juge ici** (ce que les tests ne peuvent pas dire) : **le rythme** (la vitesse de marche, la taille des villes, la durée des trajets), **la lisibilité** (on reconnaît les lieux ?), **le dessin**.

### 1. Le naufragé sur la plage
- **Adresse** : …/v0.3/ (sans rien)
- **À faire** : regarde autour de toi, puis remonte vers le nord-ouest par le chemin 6 jusqu'à la ville des plaines (environ 30 secondes de marche).
- **À observer** : on commence sur la plage, jour 1, 7 h, « la louée » dans le coin ; le bandeau **« Royaume des plaines »** apparaît en arrivant ; la ville, la place, le puits, la taverne au pied du pont-levis, le château sur sa presqu'île. **Est-ce que la marche te paraît trop lente, trop rapide, juste ?**

### 2. Entrer dans les maisons
- **Adresse** : …/v0.3/?x=92.6&y=62.6
- **À faire** : entre dans les maisons par leur porte (le trou dans le mur), puis dans la taverne.
- **À observer** : on voit l'intérieur (un lit, une table ; les tables et le comptoir de la taverne) ; en bas de l'écran, le nom du lieu ; les murs selon le stade (bois, pierre, pierre et fer) et le liseré du toit du royaume (chaume, bois goudronné, lauze).

### 3. La tour de guet du marais (un point de vue)
- **Adresse** : …/v0.3/?x=27.6&y=53.3
- **À faire** : approche-toi de la tour, **E** pour monter ; puis bouge pour redescendre.
- **À observer** : la caméra recule, on voit tout le marais, les fosses, le hameau du fer, la forge ; « tu vois loin » en bas. Même chose sur la tour du nord (…?x=7.7&y=55.6) et sur les portes des murailles des montagnes.

### 4. Le palais flottant (personne ne sait nager)
- **Adresse** : …/v0.3/?x=18&y=56
- **À faire** : descends la passerelle jusqu'au palais ; essaie d'aller dans l'eau.
- **À observer** : la seule entrée du palais est la passerelle ; l'eau bloque ; les barques à leur place, entre les pontons du grand quai.

### 5. La forêt noire, de jour et de nuit
- **Adresse** : …/v0.3/?x=52&y=79&heure=12
- **À faire** : suis le chemin vers l'est, puis sors de la piste, entre les arbres.
- **À observer** : sous les arbres, il fait sombre comme au crépuscule ; hors de la piste, on avance deux fois moins vite. Puis, en mode triche, **H** jusqu'à 22 h : la nuit tombe, on ne voit presque plus rien autour de soi.

### 6. Les camps de bandits (on les découvre en tombant dessus)
- **Adresse** : …/v0.3/?x=55.6&y=80&heure=10
- **À faire** : quitte le chemin vers le sud en suivant le petit sentier.
- **À observer** : le bandeau **« Le camp de la forêt »** n'apparaît qu'une fois tout près ; les tentes, les cabanes dans les arbres, le feu, le coffre. (Les autres : le lac …?x=19&y=27, les grottes …?x=74.8&y=28.)

### 6 bis. Les fortifications (après correction)
- **Adresse** : …/v0.3/?x=94&y=61 puis …/v0.3/?x=50&y=19
- **À faire** : fais le tour de la ville des plaines par l'extérieur ; puis, aux montagnes, essaie de sortir de la ville ailleurs que par les portes et les chemins.
- **À observer** : la douve va d'une mer à l'autre ; le mur des plaines rejoint la douve, on n'entre que par la porte de l'ouest (ou par le pont-levis, depuis la cour du château) ; aux montagnes, la roche ferme tout : on sort par les portes, et la salle du trône s'atteint par les deux petits ponts, entre les cascades.

### 7. Traverser l'île
- **Adresse** : …/v0.3/ puis F2, M
- **À faire** : avec la carte du mode triche, va au port, aux montagnes (la salle du trône entre les deux cascades), au comptoir de la guilde ; fais au moins un trajet entier à pied (par exemple la plaine → le comptoir par le pont central).
- **À observer** : chaque bâtiment des cartes est là ; les rivières ne se traversent que par les ponts ; un royaume est à environ 1 min 30 de marche du suivant.

## V1 en construction — v0.5 : l'économie
> **Nouvelles touches** : **tenir E en forêt** : récolter à la main (du bois dans un bois, des herbes dans la forêt noire ou la forêt du nord) · **E devant une boutique ouverte** : commercer (clic : 1, Maj + clic : 10) · **I** : le sac · **R** : manger. En haut à gauche : ta bourse et ta faim. **Mode triche** : les trésors, les morts de faim ; en suivant quelqu'un, sa bourse, sa faim, son outil, son sac.
> **Les prix sont entiers** (un œuf ne se coupe pas) : il y a 500 000 œufs sur l'île, la poule en pond 1 000 par jour ; un pain vaut une douzaine à une trentaine d'œufs selon le royaume et le jour, une bûche une dizaine.

### 1. Le naufragé gagne son pain
- **Adresse** : …/v0.3/ (la plage), puis va au bois des plaines (à l'ouest de la ville, …/v0.3/?x=71&y=60 pour aller plus vite).
- **À faire** : tiens E entre les arbres jusqu'à avoir quelques bûches ; va au marché de la place des plaines (…?x=93.1&y=61.9), E, vends le bois ; achète un pain (au marché, ou au moulin) ; mange-le (R).
- **À observer** : la bourse et la faim en haut à gauche ; les bûches s'empilent par 5 dans une case ; le prix change d'un royaume à l'autre et d'un jour à l'autre. **Est-ce que gagner son pain te paraît trop lent, trop rapide ?**

### 2. La chaîne du pain
- **Adresse** : …/v0.3/?x=84&y=52&heure=16
- **À faire** : F2, suis un fermier (clic), accélère (+).
- **À observer** : vers 17 h il va vendre son blé au moulin le plus proche (« va vendre », 💰) ; le meunier fait farine puis pain ; le soir, les gens vont acheter à manger (🛒). Dans sa fiche : sa bourse, sa faim, son outil (il s'use : à 0, il travaille à la main, puis va en racheter un).

### 3. Le port et les montagnes
- **Adresse** : …/v0.3/?x=11&y=54.5&heure=14 (l'herboristerie), puis …/v0.3/?x=52.9&y=19.5&heure=14 (le tissage)
- **À observer** : au port, le poisson et les herbes font le « poisson aux herbes » ; aux montagnes, sans herbes (elles viennent du port, avec les marchands), on mange surtout du mouton cru. C'est voulu : les montagnes ont besoin du port.

### 4. Où est l'or
- **Adresse** : …/v0.3/ puis F2, et accélère beaucoup (+ plusieurs fois)
- **À observer** : dans le panneau de triche, les trésors des trois royaumes changent au fil des jours (la paie le matin, l'impôt en fin de semaine, l'œuf de la poule chaque matin dans le trésor des montagnes) ; les morts de faim restent à 0.

## V1 en construction — v0.4 : les habitants
> Les 153 PNJ de `contenu/pnj.json`, avec leur lit, leur travail et leur journée (se lever, la louée, travailler, manger à midi, le soir, dormir). **Mode triche (F2) : un clic sur un habitant le suit** ; en bas à gauche, qui il est, ce qu'il fait et **pourquoi** (la règle « Quand · Si · Alors »). De près, la bulle du plus proche dit ce qu'il fait.
> **Pas encore** : l'économie (ils « travaillent » sans rien produire), les familles, les traits, la loi. **En attendant les traits (v0.7)**, qui passe la soirée à la taverne est fixé pour chacun.

### 1. Le réveil d'un hameau
- **Adresse** : …/v0.3/?x=89&y=50&heure=6.5
- **À faire** : reste au milieu du hameau des moulins, accélère le temps (F2, puis +).
- **À observer** : à 7 h, les fermiers sortent de chez eux et partent vers leurs champs, de l'autre côté de la rivière, par les ponts des moulins ; les meuniers vont à leur moulin ; chacun part à une minute un peu différente.

### 2. Suivre quelqu'un toute une journée
- **Adresse** : …/v0.3/?x=93.4&y=61.9&heure=6
- **À faire** : F2, clic sur un habitant (par exemple la marchande de la place, ou un garde), puis accélère (+).
- **À observer** : la caméra le suit ; la fiche en bas à gauche change à chaque moment de la journée, avec sa raison (« Quand il est 12 h · Si sa maison est proche · Alors il rentre manger »).

### 3. Le soir à la taverne, la nuit dans les lits
- **Adresse** : …/v0.3/?x=24.6&y=54.4&heure=19
- **À observer** : la taverne du port se remplit (🍺), la tavernière tient boutique ; vers 22 h tout le monde rentre, et à 23 h les maisons sont occupées (💤). Les gardes de la capitainerie dorment à la caserne.

### 4. Les bandits, les marchands, l'herboriste
- **Adresse** : …/v0.3/?x=55.4&y=86&heure=9 (le camp de la forêt), puis F2, M, et regarde la carte : les points rouges sont les habitants.
- **À observer** : les bandits de la forêt cueillent leurs herbes, se retrouvent au feu le soir et dorment dans leurs tentes et leurs cabanes ; les trois marchands itinérants font le tour des places (plaines, comptoir, port, montagnes) ; le matin, les herboristes du port sont dans la forêt du nord.

## Incréments 3a + 3b — rôles, demandes, mémoire, rumeurs

### 1. La collecte de l'impôt
- **Adresse** : http://localhost:5173/?jour=1&heure=7.9&x=50&y=17
- **À faire** : suis Ermengarde (sacoche à la hanche) à 2-3 cases. Accélère avec T (×10) si c'est long.
- **À observer** : elle interpelle des gardes (« Hugo ! »), leur demande une escorte ; Roland refuse (il la déteste). Puis elle va voir chaque chef de foyer là où il est (champs, boutique, taverne) pour l'impôt. Vers midi, elle dépose l'or au trésor (dans la grande salle) et l'escorte reprend son poste.
- **Variante** : ouvre Tab : le compteur « avis » et les charges entre crochets.

### 2. Le collecteur disparu
- **Adresse** : http://localhost:5173/?jour=1&heure=7.9&x=50&y=17
- **À faire** : noie Ermengarde (bouscule-la depuis le pont à mains nues, Espace) ou attire-la loin… le plus simple : attends qu'elle passe près de la rivière pendant sa tournée. Fais-le sans témoin (regarde où regardent les gens : petits triangles blancs).
- **À observer** : personne ne fait la tournée, Hugo n'escorte personne. À 13 h, le roi constate que l'impôt n'est pas arrivé (« Où est passée Ermengarde ? » dans la salle du trône). La nuit, Hugo remarque qu'elle n'est pas rentrée. Le lendemain, le roi nomme un nouveau collecteur : la sacoche change de personne (Tab → ligne des charges).

### 3. La rumeur à la taverne
- **Adresse** : http://localhost:5173/?jour=2&heure=18.5&x=31&y=15
- **À faire** : vole dans le coffre de l'aubergiste (coffre dans le coin en bas à droite de la taverne, touche E) pendant que la salle est pleine. Puis reste dans la taverne ou à la porte.
- **À observer** : bulles « … » de loin, phrases complètes de près (« L'étranger a volé de l'or à Gervais. »). Dans Tab, le compteur « faits » augmente chez des gens qui n'étaient pas là, et « avis » sur toi baisse (moins chez ceux qui l'ont seulement entendu dire).

### 4. Le témoin qui se tait
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=14&y=23
- **À faire** : vole une poule de Josse (E) en étant vu d'un seul fermier, puis observe le soir à la taverne s'il le raconte. Ensuite recommence le même vol devant un garde.
- **À observer** : un paysan peut se taire s'il t'apprécie (difficile pour l'instant : personne ne t'apprécie au départ), mais un garde raconte toujours.

### 5. Le corps retrouvé (ou pas)
- **Adresse** : http://localhost:5173/?jour=3&heure=12&x=31&y=22&or=20 (jour de marché, avec 20 pièces)
- **À faire** : face à Ysengrin (le marchand, sur la place), F → achète une dague. Va dans les champs, approche un fermier **par derrière** et frappe (Espace) : mort en un coup. Éloigne-toi sans être vu. Puis, pour comparer, pousse quelqu'un dans la rivière depuis le pont (à mains nues).
- **À observer** : le premier qui passe près du corps crie « Au secours ! … est mort ! », et la nouvelle circule (Tab → « faits »). Le noyé, lui, n'est jamais retrouvé.

### 6. Le rapport au capitaine
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=18&objet=epee (tu démarres avec une épée)
- **À faire** : frappe un passant à l'épée (Espace) devant les gardes de la porte, puis fuis loin (vers la plage) pour qu'ils abandonnent la poursuite. Reviens ensuite discrètement observer.
- **Attention** : une simple bousculade à mains nues n'est **pas** un fait grave : elle ne déclenche pas de rapport. Il faut une agression avec une arme (ou pire).
- **À observer** : un garde témoin va trouver Hugo (panache rouge), où qu'il soit sur sa ronde : « J'ai quelque chose de grave à signaler. » Puis Hugo va voir le roi dans la grande salle. C'est rapide si Hugo était lui-même témoin. Dans Tab, le nombre de faits du roi augmente.

## Incrément 3c — la justice

### 7. Voler devant les gardes
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=18&or=30
- **À faire** : sous les yeux des gardes de la porte, mets-toi face à un passant et vole sa bourse (E).
- **À observer** : « Halte, l'étranger ! », un garde vient te sommer de te rendre. Une fenêtre te dit ce que tu risques (amende de 10 pièces + saisie des objets volés). **Oui** : tu paies, l'objet est rendu à son propriétaire, tu es quitte. Ton statut (libre / recherché) est visible dans le panneau Tab.

### 8. Refuser de se rendre
- **Même adresse**, refais un vol, puis réponds **Non**.
- **À observer** : la sanction s'aggrave (cachot), les gardes attaquent sans te reposer la question. À 0 PV tu tombes **assommé** (pas mort) ; le garde t'embarque : le temps file et fondu au noir, « Une longue nuit au cachot… », tu te réveilles dans la cellule peu avant 6 h, puis la porte s'ouvre et tu te retrouves dans la cour du château, soigné.

### 9. Le vol qui finit par te rattraper (réunion du jour 4)
- **Adresse** : http://localhost:5173/?jour=4&heure=10&x=14&y=23
- **À faire** : vole une poule de Josse **devant des paysans mais loin des gardes**. Puis va à la taverne en fin d'après-midi, ou observe la caserne à 18 h-20 h (réunion des gardes).
- **À observer** : rien ne se passe tout de suite. Si la rumeur atteint un garde avant le soir, à 19 h le capitaine te déclare recherché (visible dans Tab : « RECHERCHÉ (amende) »). Le lendemain, le premier garde qui te voit te somme de te rendre. **Variante** : si personne n'a vu le vol, ou si les témoins t'apprécient et se taisent, il ne se passe rien.

### 10. Le meurtre et l'exécution
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=18&objet=epee
- **À faire** : frappe un passant à l'épée jusqu'à ce qu'il tombe, puis frappe-le **une fois de plus** (il est assommé : tu l'achèves). Devant les gardes.
- **À observer** : achever quelqu'un à terre = meurtre → recherché, peine de mort (visible dans Tab). Si tu te rends, ou si tu tombes assommé, le garde t'exécute (menu de mort). Si tu t'enfuis loin, ils abandonnent… jusqu'à la prochaine fois qu'ils te voient.

### 11. Le KO sans mort
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=10&y=26&objet=epee
- **À faire** : frappe un fermier à l'épée jusqu'à 0 PV, puis laisse-le.
- **À observer** : il est à terre « (assommé) » ; une heure de jeu plus tard (~25 s) il se relève avec 1 PV et s'enfuit ou reprend sa journée. Sa bourse peut être volée pendant qu'il est à terre (E).

## Correctifs après le 3c

### 12. Tuer le capitaine
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=18&objet=dague
- **À faire** : attends qu'Hugo (panache rouge) passe devant la porte pendant sa ronde, et tue-le (dague dans le dos) **devant les gardes**. Fuis loin, puis reviens observer la grande salle du château (T pour accélérer).
- **À observer** : sans capitaine, un garde va prévenir **directement le roi** (« J'ai quelque chose de grave à signaler »). À l'heure suivante, le roi part trouver un garde et le nomme capitaine : le panache change de tête. Le nouveau capitaine pourvoit ensuite son propre poste vacant (il peut recruter un paysan).
- **Variante sans témoin** : la nouvelle met plus longtemps (rumeurs, corps découvert, ou sa femme Ermengarde qui ne le voit pas rentrer la nuit).

### 13. La lettre du roi
- **Adresse** : http://localhost:5173/?jour=2&heure=6.9&x=50&y=12
- **À faire** : suis Colin (besace) quand il va chercher ses ordres auprès du roi, puis tue-le sur la terre ferme.
- **À observer** : une seule lettre (enveloppe au sceau rouge) tombe au sol, et tu peux la ramasser (E). Si Colin tombe à l'eau, la lettre est emportée par le courant.

## Incrément 4 — Parler et se faire aimer

Dans un menu : flèches (ou Z/S) pour choisir, Entrée (ou E, ou le chiffre) pour valider, Échap pour fermer. Les longues listes défilent.

### 14. Faire connaissance
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=10&y=26
- **À faire** : face à un fermier, F → Demander → « Que penses-tu de… ? » → Toi-même, puis sa femme, puis son rival (Josse : Guillemette, Raoul). Puis « Quoi de neuf ? ».
- **À observer** : des réponses qui reflètent les liens (« Je donnerais ma vie pour lui », « Je m'en méfie »). Au départ, personne ne te connaît.

### 15. Gagner l'estime d'un fermier
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=10&y=26&or=30
- **À faire** : F → Proposer → Ton aide (une heure de travail), deux fois. Puis offre-lui 5 pièces, puis encore 5. Redemande « Que penses-tu de… toi-même ».
- **À observer** : fondu « Tu travailles une heure… », il te paie 1 pièce. Son avis sur toi monte (Tab → « avis »), le deuxième cadeau compte moins que le premier. Une 3ᵉ heure de travail le même jour est refusée. Les fermiers qui voient le cadeau t'apprécient un peu aussi.

### 16. Vanter et médire
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=18&or=30
- **À faire** : gagne d'abord un peu l'estime d'un garde (offre-lui de l'or), puis F → Dire → Du mal de… → Aldric (le roi). Redemande-lui ensuite son avis sur le roi. Essaie aussi de dire du mal d'Ermengarde à Hugo (son mari).
- **À observer** : l'opinion du garde sur le roi baisse (c'est le levier du coup d'État, à venir). Hugo, lui, se vexe : « Ne parle pas comme ça d'Ermengarde ! ». Répéter la même chose le même jour ne marche pas.

### 17. Le mensonge qui fait arrêter un innocent
- **Adresse** : http://localhost:5173/?jour=4&heure=10&x=50&y=18&or=30
- **À faire** : offre de l'or à Gautier (garde à la porte) pour qu'il te fasse un peu confiance. Puis F → Dire → Un fait → Raoul → a volé → Josse. Attends la réunion des gardes (jour 4, 19 h) avec T, et va voir Raoul le lendemain.
- **À observer** : le faux vol circule comme une vraie rumeur ; à 19 h le capitaine déclare Raoul recherché (Tab : « RECHERCHÉ(amende) » à côté de Raoul ; le lendemain, un garde qui le croise le somme de se rendre). Raoul paie une amende qu'il n'a jamais méritée.
- **Variantes** : accuse Raoul en face de lui (« Menteur ! ») ; dis que Raoul a tué quelqu'un de vivant (« Mais il est bien vivant ! ») ; mens à quelqu'un qui te déteste (« Je ne crois pas un mot… »).

### 18. Collecteur (si le roi te nomme)
- Difficile à obtenir pour l'instant (il faut que le roi t'apprécie énormément quand le poste est vacant). Si ça arrive : F → Demander → « L'impôt du roi » à chaque chef de foyer, puis F sur le roi → Proposer → Remettre l'impôt collecté. Ou garde l'or pour toi… et le roi remarquera à 13 h que l'impôt n'est pas arrivé.

## Incrément 5 — le trône

Rappel : les opinions se lisent avec F → Demander → « Que penses-tu de… ? », ou dans le panneau Tab (« avis »). Les seuils sont réglables dans `src/data/tuning.ts`.

### 19. Le vote des nobles (chemin 1)
- **Adresse** : http://localhost:5173/?jour=2&heure=17&x=50&y=6&objet=poison
- **À faire** : empoisonne le plat du roi (R face au plat, à 18 h il est servi sur la table) sans te faire voir. Accélère jusqu'au lendemain 9 h.
- **À observer** : « Aldric est mort. Les nobles voteront… à 9 h. » Le trône est vide (Tab). À 9 h, les nobles (Isaure, Ermengarde, Baudouin) votent : Isaure, la fille du roi, est favorite.
- **Pour gagner** : avant le vote, gagne l'estime des nobles (cadeaux, flatterie, vanter… ou médire d'Isaure). Il faut que 2 nobles sur 3 t'estiment plus qu'Isaure (qui a un bonus de sang royal).

### 20. Le coup d'État (chemin 2)
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=18&or=100
- **À faire** : gagne l'estime des gardes (or, flatterie), dis du mal du roi et des nobles aux gardes, puis F sur Hugo (capitaine) → Demander → « Mène une insurrection pour me mettre sur le trône. »
- **À observer** : tant que les conditions ne sont pas réunies, Hugo dit pourquoi (« Je ne te connais pas assez », « Mes hommes ne te suivraient pas », « La garde est fidèle au roi », « Les nobles nous tiendraient tête »). Quand c'est bon : le roi est jeté au cachot, tu es couronné → écran de victoire.

### 21. Le peuple (chemin 3)
- **Adresse** : http://localhost:5173/?jour=1&heure=6&x=10&y=26&or=60
- **À faire** : gagne l'estime des paysans (travailler avec eux, cadeaux), puis demande à chaque chef de foyer : « Ne paie plus l'impôt au roi ». Le trésor (60 pièces au départ) se vide avec la paie des gardes (jour 4) et les dépenses de la cour (jour 5)… ou plus vite si tu le voles (coffre de la grande salle).
- **À observer** : la collectrice essuie des refus (« Plus un sou pour le roi ! »). Les gardes non payés râlent (« Pas de paie cette semaine ?! ») et en veulent au roi. Quand le trésor est vide et que plus de la moitié des paysans t'aiment : le peuple te couronne.

### 22. La menace de guerre (amplificateur)
- **Adresse** : http://localhost:5173/?jour=2&heure=6.9&x=50&y=12
- **À faire** : empêche Colin de partir avec la lettre de paix (tue-le avant qu'il quitte la carte par l'est). Accélère jusqu'au soir.
- **À observer** : à 20 h, « Un cavalier de l'Est apporte un ultimatum ». La nouvelle se répand, et chaque matin, ceux qui la connaissent aiment un peu moins le roi : ça aide les trois chemins. « Quoi de neuf ? » en parle. La menace retombe si une lettre arrive une semaine suivante.

### 23. Clarté : « Quoi de neuf ? »
- N'importe quel jour, demande « Quoi de neuf ? » à quelqu'un qui n'a pas de rumeur : il te dit ce qui se passe d'habitude ce jour-là (impôt, messager et lettre de paix, marché, paie des gardes, fête).

## Révision du gameplay — procès, mensonges, morts

### 24. Ton scénario de Guillemette, rejoué
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=18&objet=dague&or=40
- **À faire** : tue Hugo sans témoin (dague dans le dos, loin des gardes). Gagne un peu la confiance de Gautier (or), puis dis-lui : Guillemette → a tué → Hugo. Suis ce qui se passe (T pour accélérer), jusqu'au lendemain 8 h.
- **À observer** : Guillemette est arrêtée (« Je suis innocent ! Demandez à Josse ! ») et mise au cachot. Le lendemain à 8 h, procès : son mari témoigne pour elle, elle est **acquittée**. Le mensonge est remonté jusqu'à toi : faux témoignage, la garde te recherche, et tous ceux qui t'ont cru te font moins confiance.
- **Variante** : essaie d'accuser quelqu'un **sans proches** (Raoul, célibataire et brouillé avec Josse) et fais tourner la rumeur avant le procès… il risque d'être condamné. Essaie aussi de dire à Josse que sa femme est une meurtrière : « Jamais Guillemette ne ferait une chose pareille ! »

### 25. Les morts
- **À observer** : après une exécution, les passants savent pourquoi le corps est là (pas de « Au secours ! »). À l'aube suivante, les corps dont quelqu'un connaît la mort ont été enterrés (ils disparaissent).

### 26. L'or volé
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=31&y=15&or=0
- **À faire** : vole le coffre de la taverne devant Gervais, puis offre-lui de l'or. Offre aussi trois cadeaux d'affilée à la même personne.
- **À observer** : « De l'or volé, je suppose ? … » (le cadeau compte beaucoup moins) ; au 3ᵉ cadeau du jour : « C'est trop, garde ton or. »

### 27. Les bulles de plus loin
- **À observer** : on lit les phrases jusqu'à ~8 cases, et les icônes s'affichent dans tout l'écran.

## Retours de test n°2 — corrections

### 28. Lisibilité des interactions
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=18
- **À observer** : les gardes tiennent leur épée (visible) ; quand tu fais face à quelqu'un ou à un objet, un cercle jaune le désigne et les touches possibles s'affichent (« F parler · E voler sa bourse · Espace frapper »). Aucun garde n'est posté sur la porte.

### 29. Se renseigner
- **À faire** : F → Demander : « Qui compte pour toi ? », « Avec qui ne t'entends-tu pas ? », « Quel est ton rôle ? » (au roi, au capitaine, au messager…), « Qui la garde recherche-t-elle ? » (à un garde). « Quoi de neuf ? » puis « Et quoi d'autre ? » jusqu'à « C'est tout ce que je sais. ». Les listes de personnes passent par des catégories (autour de toi, château, garde, village).

### 30. Gagner durablement l'estime des paysans
- **Adresse** : http://localhost:5173/?jour=1&heure=7&x=10&y=26&or=40
- **À faire** : travaille 3 heures d'un coup avec un fermier (F → Proposer → Ton aide → 3 heures), offre-lui un petit cadeau, et reviens le voir deux jours plus tard.
- **À observer** : son avis sur toi reste nettement positif (avant, il retombait vite à 0). En répétant avec plusieurs paysans, le chemin du peuple devient atteignable.

### 31. La nuit
- **À faire** : le soir (après 20 h), loin de tout, appuie sur N.
- **À observer** : « Tu dors à la belle étoile… », réveil à 6 h.

### 32. L'amende, puis plus rien
- **À faire** : vole la bourse d'un garde (E), accepte de payer.
- **À observer** : plus personne ne poursuit, et le village ne répète plus « la garde recherche l'étranger » (il raconte plutôt ton vol).

## Retours de test n°3 — indices et empoisonnement

### 33. L'introduction
- **Adresse** : http://localhost:5173/ (sans paramètres : une vraie partie)
- **À observer** : un écran d'introduction (la situation, l'objectif à demi-mot, les touches). Il n'apparaît pas avec les adresses de test.

### 34. Les indices sur les chemins vers le trône
- **À faire** : demande « Quel est ton rôle ? » à un paysan, à un garde et à un noble.
- **À observer** : le paysan évoque la grève de l'impôt et le peuple qui choisirait son roi ; le garde, que la garde suivrait le capitaine, et le capitaine l'homme que ses gardes respectent ; le noble, le vote et le poids des cadeaux.

### 35. Empoisonner devant témoin
- **Adresse** : http://localhost:5173/?jour=2&heure=18.2&x=50&y=6&objet=poison
- **À faire** : verse le poison dans le plat du roi alors que les nobles dînent autour.
- **À observer** : « Ne touchez pas à ce plat : il est empoisonné ! » : le plat est jeté, le roi survit, et tu deviens suspect. **Variante** : le jour 5 (fête), les nobles sont à la taverne et le roi dîne seul… (http://localhost:5173/?jour=5&heure=18.2&x=50&y=6&objet=poison)

## Portes fermées et preuves

### 36. Les portes
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=16&y=20
- **À faire** : essaie d'entrer dans la ferme de Raoul (porte juste au nord) pendant qu'il est aux champs. Puis reviens le soir quand il dîne chez lui, entre, et attends qu'il parte (ou repars la nuit : la porte est fermée).
- **À observer** : impossible d'entrer dans une maison vide ou la nuit ; on entre quand quelqu'un d'éveillé y est ; on peut toujours sortir.

### 37. Le dormeur
- **Adresse** : http://localhost:5173/?jour=2&heure=23.5&x=16&y=17 (tu démarres dans la ferme de Raoul, la nuit)
- **À faire** : fouille son coffre (E) à côté de lui.
- **À observer** : il se réveille et te voit, à coup sûr.

### 38. Le vol remarqué
- **À faire** : vide un coffre sans témoin, puis observe le propriétaire quand il rentre.
- **À observer** : « On m'a volé mon or ! » ; le fait circule (« Quoi de neuf ? »), sans coupable.

### 39. Faire accuser quelqu'un d'un vol
- **Adresse** : http://localhost:5173/?jour=2&heure=9&x=15&y=23
- **À faire** : vole une poule de Josse sans être vu (E), attends que Josse remarque qu'elle manque (« On m'a volé ma poule ! »). Puis approche Raoul **par derrière** et glisse-lui la poule (R : « R glisser dans sa poche » s'affiche). Fais en sorte que Josse (ou quelqu'un qui connaît le vol) voie Raoul avec la poule avant 22 h. Ou va dire à un garde : Dire → Dénoncer → Raoul.
- **À observer** : « Raoul a une poule… comme celle volée à Josse ! » ; si tu dénonces, un garde va le fouiller : « Raoul avait une poule sur lui… comme celle qu'on a volée à Josse. Mais ça ne prouve rien tant que personne ne l'accuse. » Personne n'est arrêté. Va ensuite dire à ce garde : Dire que → Raoul a volé Josse : la garde le recherche. Si Raoul a vidé ses poches (22 h) avant la fouille : « Rien de suspect », et le garde te fait moins confiance.

### 40. Faire accuser quelqu'un d'un meurtre
- **À faire** : tue quelqu'un à la dague sans témoin, laisse le corps être découvert (« poignardé »), puis glisse la dague dans la poche d'un rival, et fais en sorte qu'un garde le voie.
- **À observer** : un indice contre lui, mais pas d'arrestation tant que personne ne l'accuse. Dis à un garde qui a vu l'indice que ton rival a tué la victime : arrestation → procès le lendemain à 8 h (où ses proches peuvent encore le sauver). L'épée rend beaucoup moins suspect, et jamais un garde.

### 41. Portes ouvertes et fermées (correctif)
- **À observer** : une porte ouverte est une ouverture sombre ; une porte fermée est en bois avec une serrure. La taverne et la boutique sont ouvertes le jour, les maisons vides fermées, tout est fermé la nuit.

### 42. Rejouer : glisser une poule sur Enguerrand et le dénoncer (correctif)
- **À faire** : vole une poule sans témoin, glisse-la dans la poche d'Enguerrand par derrière, dénonce-le à un garde avant 22 h.
- **À observer** : Enguerrand ne s'aperçoit de rien, personne n'en parle ; le garde le fouille et trouve la poule (« Enguerrand avait une poule sur lui ! »), il paie l'amende. Tu n'es pas arrêté plusieurs fois pour un même vol.

---

## Passe « lisibilité et équilibre » (avant le Joker)

> ⚠️ Scénarios 43 à 45 : ces questions ont été remplacées par le **panneau** (scénarios 58 et suivants). Les répliques détaillées restent valables pour « Que penses-tu de… ? ».

### 43. Où en suis-je avec les nobles ?
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=9 (grande salle du château)
- **À faire** : parle à Baudouin ou Ermengarde : Demander → « Voterais-tu pour moi ? ». Offre-leur de l'or (Donner), puis redemande.
- **À observer** : « Si le roi venait à mourir, je voterais pour Isaure : elle a le sang royal. Toi ? Tu as encore du chemin à faire pour me convaincre. » Après deux cadeaux : « … Mais toi aussi, tu as su me plaire. Encore quelques attentions, et ma voix pourrait être à toi. » Enfin : « … je voterais pour toi : tu as été généreux avec moi. » Isaure, elle, vote « Ermengarde, faute de mieux ».

### 44. La garde me suivrait-elle ?
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=17 (devant la porte du château)
- **À faire** : trouve Hugo (le capitaine, il patrouille) : Demander → « La garde me suivrait-elle ? ».
- **À observer** : il dit ce qui bloque, dans l'ordre : « Trahir le roi ? Pour un inconnu ? », « Moi, je te suivrais. Mais mes hommes ne te connaissent pas », « Trahir le roi ? Il est riche et il nous paie bien… pourquoi faire ? » (ou « Le roi ne peut plus nous payer… » si le trésor est vide), « Les gardes respectent trop les nobles » ; quand tout est prêt : « Oui. Dis un mot, et la garde marche avec toi. » (la question ne déclenche rien).

### 45. Le village me suivrait-il ?
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=16&y=20 (près des champs)
- **À faire** : parle à Josse : Demander → « Le village me suivrait-il ? ». Travaille avec lui (Aider → 3 h), redemande.
- **À observer** : il explique le mécanisme : « Tant que le roi a de l'or pour payer ses gardes, ce serait de la folie. Il ne vit que de nos impôts : si on cessait de les payer, son trésor se viderait vite. » Puis sa position (« je ne te connais pas assez » → « je commence à te faire confiance » → « je te suivrai ») et celle des autres (« X sur Y te suivraient ; il en faudrait plus de la moitié »).

### 46. « Que va-t-il arriver à… ? »
- **À faire** : vole une poule devant un garde, refuse de te rendre, fais-toi mettre au cachot. Ou fais accuser Raoul (scénario 39). Puis demande à un garde : Demander → « Que va-t-il arriver à… ? » → toi ou Raoul.
- **À observer** : « La garde te recherche… tu risques une amende », ou « Raoul sera jugé demain à 8 h par Aldric. 2 proches témoigneront en sa faveur. À mon avis, il s'en sortira. » Pour quelqu'un sans histoire : « Rien, à ma connaissance. »

### 47. Les verdicts publics
- **À faire** : suite du 46 ; laisse passer la nuit jusqu'au procès de 8 h.
- **À observer** : où que tu sois, un bandeau annonce « Procès de Raoul : coupable (…) » ou « innocent ».

### 48. Le roi ne dîne plus seul
- **Adresse** : http://localhost:5173/?jour=5&heure=17.8&x=50&y=10
- **À faire** : observe la grande salle entre 18 h et 20 h, le jour de fête.
- **À observer** : Hugo (le capitaine) est dans la salle, « veille sur le dîner du roi ». Empoisonner le plat devant lui = flagrant délit.

### 49. Un roi mort de façon suspecte
- **À faire** : fais mourir le roi (en éloignant le capitaine d'abord, ou en le tuant…), puis demande aux nobles « Voterais-tu pour moi ? » avant le vote de 9 h.
- **À observer** : les nobles répondent « … Le roi est mort dans des circonstances troubles : ce n'est pas le moment de confier la couronne à un étranger. » ; Isaure (sang royal) est très favorite. Le meurtre ne suffit plus : il faut que les nobles t'adorent déjà.

### 50. Le travail paie
- **À faire** : Aider un fermier 3 h.
- **À observer** : 6 pièces d'or, et une forte hausse de son estime. Pas plus de 3 h par jour.

### 51. Les portes (deuxième version)
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=13 (cour du château)
- **À observer** : la grande porte du château est toujours ouverte (ouverture sombre). Dans la caserne, Thibaut (garde de nuit) **dort couché**, avec « z z » au-dessus : sa porte est fermée, on ne peut pas entrer. Le soir, quand un habitant rentre chez lui, sa porte s'ouvre le temps qu'il passe.

### 52. Les dormeurs de nuit
- **Adresse** : http://localhost:5173/?jour=2&heure=23&x=16&y=20
- **À observer** : à travers le village, les habitants sont couchés avec « z z ». Toutes les portes sont fermées ; on ne peut entrer nulle part.

### 53. La rivière
- **À faire** : bouscule Hugo (mains nues, Espace) dans la rivière depuis le pont, ou jette un objet à l'eau (R au bord).
- **À observer** : « L'objet de Hugo (épée) coule au fond de la rivière » ; son corps est à peine visible, bleuté, « Hugo (sous l'eau) » de près. Personne ne le découvre. Même règle pour toi : ce que tu poses dans l'eau est perdu.

### 54. Fouiller n'est pas accuser
- **À faire** : scénario 42 (poule glissée sur Enguerrand, dénonciation).
- **À observer** : « Enguerrand avait une poule sur lui… comme celle qu'on a volée à Josse. Mais ça ne prouve rien tant que personne ne l'accuse. » Il n'est pas arrêté. Puis, au même garde : Dire que → Enguerrand a volé Josse → la garde le recherche.

### 55. Mentir sur une mort
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=16&y=20
- **À faire** : dis à Josse « Raoul a tué Gervais » (Gervais est à la taverne, Josse ne l'a pas vu ce matin). Puis dis à Guillemette « Raoul a tué Josse ».
- **À observer** : Josse te croit ; Guillemette, qui travaille à côté de Josse, répond « Je l'ai vu tout à l'heure, bien vivant ! ». Plus tard, quand Josse revoit Gervais : « Gervais ! Il est bien là ! », et il te fait moins confiance.

### 56. Un roi noyé en secret
- **Adresse** : http://localhost:5173/?jour=2&heure=21&x=50&y=10
- **À faire** : attire ou attends le roi près de l'eau (difficile !) ou, plus simple, observe en mode debug (Tab) ce qui se passe si le roi meurt sans témoin.
- **À observer** : tant que la cour ne sait rien, le trône n'est pas vacant (pas de bandeau). À 9 h, la cour remarque son absence : « Le roi Aldric a disparu. Les nobles voteront… » ; le vote est « suspect » (les nobles se méfient de toi).

### 57. Les ordres de la garde
- **À faire** : fais-toi rechercher par le capitaine Hugo loin de la porte (par exemple un vol qu'il voit sur sa ronde), puis va voir les gardes de la porte avant qu'il ne les croise.
- **À observer** : les gardes de la porte ne savent encore rien (« Que va-t-il arriver à… ? » → « Rien, à ma connaissance ») ; ils l'apprennent en croisant Hugo ou un garde qui le sait.

---

## Le panneau de discussion et les indices

### 58. Le panneau d'un ami
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=16&y=20 (les champs)
- **À faire** : aide Josse 3 h (Proposer → Aider), puis parle-lui : Demander → « Qu'est-ce qui se passe en ce moment ? ».
- **À observer** : trois blocs.
  - **Ce qu'on dit** : la coutume (« Demain, c'est jour de marché… »).
  - **Ce que je pense des gens** : le roi (« c'est notre roi »), toi (« tu as travaillé à mes côtés »), Guillemette (« c'est mon épouse »), Raoul (« c'est mon rival »).
  - **Ce qui me trotte dans la tête** : « L'impôt est lourd. Si on cessait tous de payer, le trésor du roi se viderait… ».

### 59. Le panneau d'un méfiant
- **À faire** : ouvre le panneau d'un garde dès le début (sans l'avoir aidé).
- **À observer** : peu de lignes (la coutume, son avis sur le roi et sur toi : « je ne te connais pas vraiment ») et « Je ne te connais pas assez pour te dire ce qui me trotte dans la tête. Aide-moi, ou fais-moi un cadeau, et je t'en dirai plus. ». Plus il t'apprécie, plus il en dit ; s'il se méfie vraiment de toi, presque rien.

### 60. La recrue de la garde
- **À faire** : ouvre le panneau de Gautier (porte du château) une fois qu'il t'apprécie un peu (offre-lui de l'or).
- **À observer** : « Si l'un de nous tombait, le capitaine prendrait Berthe : c'est le paysan qu'il apprécie le plus. » (le nom change si le capitaine apprécie quelqu'un d'autre). Si un garde meurt, c'est bien ce paysan qui devient garde.

### 61. Une rumeur et sa source
- **À faire** : dis à Aude que Raoul a volé Gervais, attends qu'elle en parle à quelqu'un (le soir, à la taverne), puis ouvre le panneau de cette personne.
- **À observer** : « Raoul a volé de l'or à Gervais. (Aude me l'a dit) » ; plus loin dans la chaîne : « (il paraît) ». Son avis sur Raoul baisse, avec cette raison.

### 62. Le trésor
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=10
- **À faire** : approche le coffre de la grande salle ; le rappel de touche dit « E fouiller le trésor du roi ». Vide-le sous les yeux du roi… ou quand il n'est pas là, puis attends qu'il revienne.
- **À observer** : le roi crie « On a pillé le trésor du roi ! » quand il voit le coffre vide ; la nouvelle circule (« Le trésor du roi a été pillé ! »). Au jour 4, si le trésor est vide : « Les gardes n'ont pas été payés cette semaine ! ».

### 63. Le soutien qui se sait
- **À faire** : aide plusieurs paysans jusqu'à ce qu'ils t'apprécient beaucoup, puis ouvre le panneau d'un autre villageois quelques heures plus tard.
- **À observer** : « Josse dit qu'il te suivrait, le jour venu. (Guillemette me l'a dit) ».

### 64. Les indices du monde (tour du village)
- **À faire** : fais-toi apprécier et ouvre le panneau de chacun.
- **À observer** :
  - Thibaut, la vision : « La nuit, on ne voit pas à trois pas… personne n'a d'yeux dans le dos ».
  - Guillemette, le sommeil léger, et son mari attendu à 23 h.
  - Arnaud, les poches vidées à 22 h.
  - Fulbert, la rivière.
  - Perrin, le dîner du roi à 18 h et 19 h.
  - Mahaut, « d'autres choses » à vendre.
  - Gervais, la taverne et le menteur démasqué.
  - Isaure, l'audience du roi à 9 h et 19 h.
  - Baudouin, le vote.
  - Hugo, le coup d'État.
  - Aldric, la paie des gardes et le trésor.
  - Roland, la méfiance envers l'étranger, et le petit larcin qu'il ne voit pas chez quelqu'un qu'il aime bien.
  - Un garde, au rôle : les peines, la dague dans le dos.

### 65. Une porte fermée
- **À faire** : essaie d'entrer dans une maison vide le jour, puis n'importe où la nuit.
- **À observer** : « C'est fermé. Personne d'éveillé n'est là pour t'ouvrir. » / « C'est fermé : la nuit, tout le monde a verrouillé sa porte. »

### 66. Le soulèvement du peuple (nouvelle version)
- **À faire** : fais-toi apprécier des paysans (travail, cadeaux). Demande à Josse : Demander → « Soulève-toi avec moi contre le roi ! ».
- **À observer** :
  - tant qu'il n'a pas entendu que le roi est ruiné : « Se soulever ? Le roi a de quoi payer ses gardes : ils nous massacreraient… » ;
  - vide le trésor (sans être vu !) ou attends un jour 4 sans paie ; laisse la nouvelle circuler (panneau : « Le trésor du roi a été pillé ! ») ;
  - redemande : « Je suis avec toi ! Nous sommes 1 sur 8 : il en faut plus de la moitié. Va convaincre les autres. » ;
  - quand plus de la moitié a promis : « Nous sommes assez ! … au château ! » et tu es couronné. Rien ne se passe tant que tu ne demandes pas.

### 67. Piller le trésor sous les yeux du roi
- **À faire** : fouille le trésor du roi (grande salle) pendant qu'il est sur son trône.
- **À observer** : c'est un crime grave : le roi juge aussitôt, la garde te recherche pour le cachot (« Que va-t-il arriver à… ? » auprès d'un garde qui le sait). Il faut le faire quand le roi dort ou n'est pas là.

### 68. Les fins du royaume
- **À faire** : tue cinq personnes (n'importe qui), ou bien tous les nobles, ou presque tous les gardes, ou la moitié des paysans, ou Mahaut, Perrin et Gervais.
- **À observer** : un écran de fin avec un petit texte (« Le boucher des Plaines », « Un royaume sans maître », « La porte ouverte », « La famine », « La fièvre », « Un village vide »). On peut continuer pour tester, mais la partie est perdue.

### 69. Reconnaître chacun
- **À faire** : promène-toi dans le village.
- **À observer** : la ceinture de couleur montre qui vit ensemble (Josse et Guillemette en orange, Mahaut, Arnaud et Perrin en violet, Gervais et Aude en bleu, la cour en doré, la caserne en gris acier…). Les femmes ont les cheveux longs ; cheveux, barbes et teintes de peau changent d'une personne à l'autre. Un paysan recruté dans la garde prend la ceinture de la caserne.

## Retour de la partie complète

### 70. Voler de face, voler de dos
- **À faire** : approche un paysan de face, puis par derrière.
- **À observer** : de face, pas de « E voler sa bourse » (et E répond « Il te voit venir : passe dans son dos… ») ; de dos, ça marche.

### 71. Le dormeur et la poule
- **À faire** : la nuit, vole une poule de Josse dehors ; puis vole le coffre de Raoul pendant qu'il dort à côté.
- **À observer** : dehors, personne ne se réveille dans les maisons ; dans la maison, Raoul se réveille, te voit et crie « Au voleur ! ».

### 72. Accuser le roi
- **À faire** : dis à des gardes que le roi a tué quelqu'un (une vraie victime).
- **À observer** : le capitaine ne l'arrête pas : « On n'arrête pas le roi… mais si c'est vrai, il ne mérite plus notre respect. » Leur estime du roi baisse (panneau).

### 73. La bière et le pain
- **À faire** : achète une bière chez Gervais (10 or), offre-la à un garde à la porte ; offre-en une à Guillemette. Offre du pain à quelqu'un et tourne autour de lui.
- **À observer** : le garde boit, s'effondre un moment (« Hic… ») et ne voit plus rien ; Guillemette refuse. Celui qui a reçu le pain te suit des yeux.

### 74. Qui ferait quoi
- **À faire** : ouvre le panneau d'un noble et celui du roi (il faut qu'ils t'apprécient un peu).
- **À observer** : le noble dit pour qui il voterait (« … je voterais pour Isaure : elle a le sang royal. Toi ? … ») ; le roi dit qui il nommerait capitaine, collecteur et messager. La recrue de la garde reste dans le panneau des gardes.

### 75. Le coffre oublié
- **À faire** : écoute Enguerrand, puis cherche derrière le château, tout au nord-est de la carte.
- **À observer** : un vieux coffre avec 10 pièces ; le prendre n'est pas un vol.

### 76. Le cachot coûte cher
- **À faire** : fais-toi mettre au cachot avec de l'or en poche.
- **À observer** : « … et saisissent N pièces d'or » : la moitié de ton or part au trésor.

---

## v0.2 — étape A : le village (adresse : https://guillaumecharvolin.github.io/GrandTheftPoule/v0.2/)

### A1. Ce qui a disparu
- **À observer** : plus de messager ni de lettre, plus de dîner ni de poison, plus d'herboristerie (Mahaut est fermière, Perrin bûcheron). Le pain soigne (U pour le manger). La dague coûte 30 chez Ysengrin, l'épée 18.

### A2. Les équipes
- **À faire** : ouvre le panneau de Josse, de Gervais, de Raoul (fais-toi apprécier d'abord).
- **À observer** : chacun apprécie beaucoup ses deux coéquipiers (Josse : Guillemette et Berthe ; Gervais : Aude et Fulbert ; Raoul : Roland et Enguerrand), et tout le monde apprécie le roi.

### A3. La chaise musicale
- **À faire** : tue Baudouin (le roi doit l'apprendre : fais en sorte qu'on trouve le corps, ou attends l'appel du soir à 21 h).
- **À observer** : le roi **quitte sa grande salle** pour aller faire noble un garde (« Je te fais noble. ») ; puis le capitaine va chercher un paysan pour la garde (« La garde a besoin de toi : tu t'engages. »). Le panneau du roi annonçait qui il choisirait (« Si un noble tombait, je ferais noble … »), celui des gardes la recrue.
- **Variante** : tue Gervais : le capitaine confie la taverne à un autre paysan (le tablier blanc change de personne).

### A4. Le vote
- **À faire** : Proposer → « Être présenté à la cour pour la succession du roi » à un noble (30 pièces).
- **À observer** : « … ton nom sera prononcé devant la cour. Mais sache-le : si le roi est assassiné et qu'aucun coupable n'est pris, le vote restera entre nobles. » Sans ce parrainage, les nobles te disent « Tu n'es même pas candidat ». Si le roi meurt assassiné et que personne n'est condamné, le bandeau l'annonce et tu n'es pas candidat.

### A5. Le recensement
- **À faire** : tue quelqu'un sans témoin et cache-le (rivière), puis attends 21 h.
- **À observer** : à l'appel du soir, le responsable remarque l'absence (« Où est passé… ? ») : le roi pour un noble, le capitaine pour un garde, le tavernier pour un villageois. Un corps trouvé en journée : celui qui le trouve court prévenir le capitaine, qui va voir le roi.

### A6. Le temps, le témoin, le favori
- **Le temps** : maintiens T, le temps accélère de plus en plus (« >> x… » en haut) ; relâche, il redevient normal. Appuie sur B : retour une heure en arrière (« Retour une heure en arrière. ») ; plusieurs appuis remontent plus loin.
- **Le témoin** : pousse un garde dans l'eau sous les yeux d'un villageois : il part prévenir le capitaine (« va prévenir Hugo »).
- **Le favori** : le panneau du roi dit qu'il ferait noble (ou capitaine) Colin, « mon favori ».

---

## v0.2 — étape B : la lisibilité (adresse : https://guillaumecharvolin.github.io/GrandTheftPoule/v0.2/)

### B1. Les cœurs
- **À faire** : offre du pain à Josse (O), puis bouscule-le (F).
- **À observer** : des cœurs rouges montent au-dessus de sa tête au cadeau (1 à 3 selon le gain), un cœur brisé quand tu le bouscules.

### B2. Bulles courtes et dialogues de rue
- **À faire** : promène-toi sur la place le matin, passe près des villageois.
- **À observer** : de temps en temps, quelqu'un te lance une phrase courte (« Belle journée pour travailler. », « Encore toi… » si on te déteste, la nouvelle grave du jour s'il y en a une). Jamais deux à la fois. Les bulles ne dépassent plus une ligne et demie.

### B3. Les objets en poche
- **À faire** : offre une bière à Gervais, ou glisse (R, par derrière) une dague dans la poche de Raoul.
- **À observer** : le PNJ ne la tient pas en main (il ne tient que ses propres armes). Si un garde le fouille, la dague offerte se retourne contre toi : « C'est l'étranger qui me l'a offert ! ». Glissée par derrière (sans qu'il le sache), elle l'accuse lui. Essayer de poser un objet par terre : « Tu ne peux pas poser ça par terre… ».

### B4. Les rumeurs
- **À faire** : dis à Gervais « Raoul a volé Josse » (Dire… → Un fait…), puis va voir Aude : Dire… → **Répéter : « … »**.
- **À observer** : en bas, « Ta rumeur : … (2 y croient) ». C'est un seul et même mensonge, pas deux.

### B5. Le dossier et le procès qui compte
- **À faire (la règle)** : au capitaine ou au roi, Demander → « Comment fonctionne un procès ? ».
- **À observer** : « … il faut deux preuves pour l'arrêter : chaque témoin qui l'a vu faire, l'objet du crime trouvé sur lui, ou 3 personnes qui le racontent. Le procès a lieu le lendemain à 8 h… »
- **À faire (accuser)** : à un garde, au capitaine ou au roi, Dire… → **Accuser quelqu'un…** → Raoul → a volé → Josse.
- **À observer** : il répond avec l'état du dossier : « J'ai 0 preuve sur 2. Il me faut encore quelqu'un qui l'a vu faire, ou l'objet volé sur lui, ou que 3 personnes le racontent (1 pour l'instant). » Répète la rumeur à deux autres villageois puis réaccuse : le compte monte.
- **À faire (le procès)** : jour 5, tue le roi seul dans la grande salle ; glisse la dague dans la poche de Thibaut avant 22 h ; fais raconter « Thibaut a tué Aldric » à trois personnes (Gautier, Gervais, Aude) ; dénonce Thibaut à un garde pour qu'il le fouille.
- **À observer** : « … avec ce qu'on en dit, c'est assez : on va le juger. » Le lendemain matin : « Procès de Thibaut : coupable, 2 preuves contre 0 défenseur (la mort). » Avec Enguerrand comme bouc émissaire, ses deux coéquipiers (Raoul, Roland) le défendent : « innocent, 2 preuves contre 2 défenseurs ».
- **À observer (le roi)** : accuse le roi : « On n'arrête pas le roi… mais il ne mérite plus notre respect. »

### B6. La justice dit sa cause
- **À faire (vu)** : vole une poule à Josse sous les yeux d'un garde.
- **À observer** : bandeau « La garde te recherche pour le vol chez Josse (aujourd'hui) : Thibaut l'a vu. Tu risques une amende… ». En bas, sous ton or : « RECHERCHÉ : le vol chez Josse (aujourd'hui) ». Quand un garde arrive : « Thibaut vient t'arrêter, pour… ». À l'amende : « Tu paies 10 pièces d'amende, pour le vol chez Josse… ».
- **À faire (raconté)** : bouscule Josse sans garde autour, laisse passer la nuit.
- **À observer** : si l'affaire remonte à la garde, le bandeau dit qui l'a racontée (« … (hier) : Josse l'a raconté à Hugo »).
- **À faire (qui est recherché)** : à n'importe qui, Demander → « Qui la garde recherche-t-elle ? ».
- **À observer** : « La garde recherche : toi (le vol chez Josse). »
- **La taverne** : demande son rôle au tavernier : il explique que sa bière assomme les hommes (les femmes n'y touchent pas) et que le pain soigne et fait se tourner vers toi celui qui le reçoit. Près de lui, il lance parfois « Ma bière assomme un homme ! ».
- **Déjà là** : la victime réagit sur-le-champ (« Hé ! » bousculée, « Rends-moi ça ! » volée, « Au voleur ! » pour les témoins).

### Retours du test B (corrections)
- **Colin a son épée** : regarde Colin à la caserne, il porte une épée comme les autres gardes.
- **Recherché = toute la garde le sait** : vole sous les yeux d'un garde, puis va te placer **juste derrière** un autre garde éveillé (à deux pas, même s'il te tourne le dos) : il se retourne et vient t'arrêter (« Colin vient t'arrêter, pour… »). Un garde qui dort ne te voit pas.
- **Le cœur brisé** : bouscule Josse : un cœur rouge sombre fendu en deux **tombe** (les cœurs, eux, montent).
- **Les questions sur la justice** :
  - à n'importe qui, Demander → « Quelle est la justice ici ? » : voler = amende (cachot pour le trésor), frapper = cachot et moitié de l'or saisie, tuer = la mort ; bousculer n'est pas un crime sauf noyade ; achever à terre ou poignarder dans le dos = meurtre ; le roi est au-dessus des lois ;
  - au capitaine et au roi seulement : « Comment fonctionne un procès ? » ;
  - « Quel est ton rôle ? » est redevenu court (le garde : « Je monte la garde et j'arrête ceux que la garde recherche… »).

## v0.2 — étape C : premiers réglages

### C1. Le travail
- **À faire** : jour 1, 9 h, aide Josse aux champs (Proposer → travailler 3 h), puis deux autres paysans.
- **À observer** : « Merci pour ces 3 heures de travail ! Tiens, 6 pièces. » chez chacun, même chez un paysan pauvre (sa bourse ne baisse plus). En une journée complète, environ 24 pièces.

### C2. Les soirées du roi
- **À faire** : un soir ordinaire (jour 2, 20 h), entre dans la grande salle du château.
- **À observer** : le roi n'est pas seul : Isaure et Ermengarde veillent avec lui, tournées vers le trône. Demande à Isaure « Qu'est-ce qui se passe en ce moment ? » : « … le soir nous veillons avec lui… sauf le soir de la fête. »
- **À faire** : jour 5, 20 h 30 (la fête) : retourne dans la grande salle.
- **À observer** : le roi est seul.

### Retours de partie (corrections)
- **Le pain** : offre du pain à Josse aux champs, puis fais le tour : il reste figé, tourné vers l'endroit où tu étais ; glisse-lui un objet dans la poche par derrière (R).
- **L'assassinat sans témoin** : jour 5, 20 h 30, poignarde le roi seul dans la grande salle : pas de « La garde te recherche ».
- **Le tavernier** : aide Gervais 3 h le jour 1, puis redemande : « Reviens demain : 3 heures par jour, pas plus. » Le jour 2, il accepte de nouveau. La nuit : « Je ne travaille pas en ce moment… ».
- **Le parrainage sans l'or** : « Te présenter à la cour ? Ça te coûtera 30 pièces. »

### Retours de partie (2)
- **Les phrases** : offre du pain à Josse, puis Demander → « Qu'est-ce qui se passe ? » : « Tu m'as offert du pain ! ».
- **Rumeur de vol** : Dire… → Un fait… → Raoul → a volé → Josse → **une poule**. En bas : « Ta rumeur : Raoul a volé une poule à Josse… ».
- **Options grisées** : avec 0 or, Proposer… à Josse : « De l'or (5 pièces) (pas assez d'or) » en gris, « Un objet… (tu n'as rien sur toi) » ; la nuit, « Ton aide (il ne travaille pas en ce moment) » ; chez un noble, le parrainage « (il te faut 30 or) ». Le curseur part de la première option possible.
- **Les murs** : la nuit, colle-toi au mur d'une maison où dort quelqu'un, face à lui : F ne lance pas la conversation.
- **Le pain** : 7 or chez Gervais ou Ysengrin.
- **Triche V** : appuie sur V près de la place ou au château : cônes jaunes (rouges pour les gardes) qui s'arrêtent aux murs, cercles blancs (tout près, même de dos), cercles rouges autour des gardes, cercle bleu autour de toi (portée de parole). Rappuie sur V pour cacher.
- **Le trésor** : dans la grande salle, à droite du trône : coffre rouge et or, avec une couronne.

## v0.2 (suite) — étape A et carnet

### A. Les corrections
- **La fouille après une accusation** : jour 5, 20 h 30, poignarde le roi seul ; glisse la dague dans la poche d'Isaure par derrière (ou pendant qu'elle dort) ; dis à un garde qu'Isaure a tué Aldric, puis « Dénoncer » → « Fouillez-la ! ». À observer : « Isaure avait une dague sur elle… ».
- **De dos, on ne te voit pas** : appuie sur V : chacun voit un rectangle de cases devant lui, rien derrière. Glisse un objet dans la poche de quelqu'un, la dague en main, en restant hors de ses cases : personne ne crie.
- **La poche d'un assommé** : offre une bière à un homme, puis glisse-lui un objet, même de face.
- **Le corps dans l'eau** : pousse quelqu'un dans la rivière, puis E sur son corps : « Le corps est emporté par le courant. »
- **Le trésor** : il est maintenant devant le trône, à droite ; le roi le voit.

### A. Le confort
- **N : attendre** : « Attendre une heure / midi / le soir / demain matin / le jour 5, 7 h (fête le soir) ». Le monde continue pendant ce temps.
- **Assommé** : « Assommé… tu reprends tes esprits dans 6 s », le temps file.
- **Les messages** restent une dizaine de secondes, les 4 derniers à la fois.
- **+6 or, −2 PV** montent au-dessus de ta tête.
- **Les prénoms** sont toujours affichés.
- **Le travail** : 3 heures en premier dans la liste.
- **La paie** : jour 2 à 7 h, chaque garde reçoit 1 pièce. Vide le trésor : le lendemain matin, « Pas de paie ce matin ?! » ; deux matins, et le capitaine accepte le coup d'État s'il t'apprécie.
- **Plus de grève de l'impôt** : l'option a disparu chez les paysans.

### Le carnet (Tab)
- **À faire** : au début, appuie sur Tab.
- **À observer** : « Les gens » : tout le monde est grisé (« à rencontrer ») ; « Les secrets du village (0/12) » : tous grisés, avec qui interroger.
- **À faire** : parle à Josse (F), demande « Quel est ton rôle ? ».
- **À observer** : « Carnet (Tab) : nouveau secret — La paie de la garde. » (et « Le peuple »). Dans le carnet, Josse n'est plus grisé : son rôle, son palier (« Connaissance »), où tu l'as vu. Sa fiche (Entrée sur sa ligne) : ce qu'il pense de toi, ce qu'il ferait au palier suivant, et « ce qui lui trotte dans la tête » grisé jusqu'au palier Ami.
- **À faire** : deviens son ami (travaille 3 h), puis « Qu'est-ce qui se passe ? ».
- **À observer** : sa fiche affiche ce qui lui trotte dans la tête et ce qu'il pense des autres ; « Ce qu'on t'a dit » liste les nouvelles.
- **Le titre du dialogue** montre le palier : « Josse (fermier) — Ami ».
- **F2** : l'ancienne page de triche (tout voir).

## v0.2 (suite) — étape B : voir les règles

### B1. Les témoins avant d'agir
- **À faire** : achète une dague, va aux champs, place-toi **devant** Berthe, dague en main.
- **À observer** : un œil jaune au-dessus de Berthe ; l'indication dit « Espace frapper (crime) · 1 témoin : Berthe » (en rouge).
- **À faire** : passe **derrière** Josse quand personne ne regarde vers vous.
- **À observer** : « E voler sa bourse (vol) · Espace poignarder (meurtre) · R glisser dans sa poche · personne ne te voit ».
- **À faire** : vole quelque chose sous les yeux de quelqu'un.
- **À observer** : un œil rouge reste quelques secondes au-dessus de chaque témoin.
- Les objets d'autrui sont marqués : « E prendre : poule (vol) », « E fouiller le trésor du roi (vol grave) ».

### B2. Face, profil, dos
- **À observer** : un personnage qui regarde vers le bas montre son visage (deux yeux) ; de côté, son profil ; de dos, ses cheveux (ou son casque), sans visage. Les femmes portent une robe longue (on ne voit que leurs pieds) et les cheveux longs.

## v0.2 (suite) — étape C : moins de grind

### C1. Les paliers qui changent
- **À faire** : offre 20 pièces à Josse (ou travaille 3 h avec lui).
- **À observer** : au-dessus de lui, « Josse : Connaissance → Ami » en vert (en rouge si ça baisse).

### C2. L'équipe
- **À faire** : travaille 2 h avec Josse.
- **À observer** : ceux qui apprécient beaucoup Josse (au départ, Guillemette et Berthe) t'apprécient aussi un peu plus (cœurs au-dessus d'eux s'ils sont près) ; Raoul, qui ne l'aime pas, non.

### C3. La tournée
- **À faire** : le soir, à la taverne, Proposer… au tavernier → « Payer une tournée à tous ceux qui sont là (15 or) ».
- **À observer** : « Une tournée offerte par l'étranger ! À ta santé ! (N personnes trinquent avec toi) », des cœurs partout. Une seule par jour (l'option se grise : « une par jour »).

### C4. L'information se paie
- **À faire** : à quelqu'un qui ne te connaît pas, « Qu'est-ce qui se passe en ce moment ? ».
- **À observer** : il en dit peu, et une option « Le payer pour qu'il en dise plus… » : 5 pièces d'or, du pain, une bière ou une poule (grisés si tu n'en as pas). Payé, il dit tout, y compris ce qui lui trotte dans la tête (et le carnet le retient).

### C5. Le bilan de l'impôt
- **À faire** : jour 1, attends 14 h (N).
- **À observer** : « L'impôt est rentré au trésor : 30 pièces. 6 foyers ont payé. » (avec les noms de ceux qui n'ont pas pu).

## v0.2 (suite) — étape D : des mensonges crédibles

### D1. On n'accuse que d'un crime connu
- **À faire** : au début, Dire… à quelqu'un.
- **À observer** : « Raconter qui a commis un crime… » est grisé : « tu n'as entendu parler d'aucun crime ».
- **À faire** : jour 5, 20 h 30, tue le roi seul ; puis Dire… → Raconter qui a commis un crime…
- **À observer** : la liste propose « La mort du roi Aldric » ; on choisit ensuite le coupable (n'importe qui, toi compris). Un vol qu'on t'a raconté (« Qu'est-ce qui se passe ? ») apparaît aussi : « Le vol d'une poule chez Josse ».

### D2. La crédibilité
- **À observer** : à quelqu'un qui ne te connaît pas (palier Connaissance) : « Qui es-tu pour dire ça ? Je ne te connais pas assez pour te croire. » Il faut être son **Ami**.
- **À observer** : quelqu'un qui a vu le vrai coupable dément : « Non, c'est Raoul qui l'a fait : je l'ai vu de mes yeux ! » (ou « Menteur ! C'est toi qui l'as fait : je t'ai vu ! »), et il t'apprécie moins.

### D3. Les démentis circulent
- **À faire** : devant Berthe, vole une poule chez Josse (elle t'a vu). Raconte à un ami (Gervais) que c'est Raoul qui a volé la poule.
- **À observer** : la rumeur circule ; quand elle arrive à Berthe, elle la dément (« Berthe dit que tu as menti : le voleur, c'est toi. »), et ce démenti circule à son tour. Ceux qui croient Berthe plus que toi oublient la rumeur (et t'apprécient moins) ; à quelqu'un qui connaît le démenti : « On m'a dit que c'était faux : Berthe l'a démenti. Je la crois plus que toi. »

## v0.2 (suite) — étape E : ambitions et hauts faits (carnet, Tab)

### E1. Les ambitions
- **À faire** : Tab → Ambitions, au début.
- **À observer** : « RICHE : 0 pièces d'or (100 pour être riche) », « AIMÉ : 0 ami sur 20 habitants », et les trois chemins vers le trône **grisés** (« ? Le vote — à débloquer : demande son rôle à un noble »).
- **À faire** : demande son rôle à un noble, puis rouvre l'onglet.
- **À observer** : « Le vote, à la mort du roi : pas encore présenté à la cour… — nobles qui voteraient pour toi : 0 sur 3 ». Le chiffre est exact : fais-toi apprécier des nobles et regarde-le monter. Même chose pour le coup d'État (rôle d'un garde : ce que répondrait le capitaine) et le peuple (rôle d'un paysan : combien te suivraient, combien savent le trésor vide).

### E2. Les hauts faits
- **À observer** : Tab → Hauts faits (0/14) : tous grisés, avec ce qu'il faut faire (« ??? — payer une tournée à la taverne »).
- **À faire** : paie une tournée ; vole quelque chose sans témoin.
- **À observer** : « Haut fait : Tournée générale ! (carnet, Tab) », « Haut fait : Main légère ! » ; ils passent en blanc avec une étoile.

### Les phrases des PNJ (audit)
- **À observer** : les bulles tiennent sur 1 à 3 lignes, sans phrase coupée au milieu (si c'est trop long, la bulle garde la première phrase entière) ; jamais un « ! » ou un « : » seul en début de ligne ; une longue bulle reste plus longtemps.
- **À observer** : « l'assassin d'Aude », « dans la poche d'Isaure », « On a retrouvé Ermengarde morte, poignardée ! », « … dans ma poche ! », « L'étranger a volé de l'or au trésor du roi. », « Isaure avait une dague sur elle… ».

### Retours (yeux, fondu, « que va-t-il arriver », poules)
- **Les yeux** : de face, les deux yeux ont la même taille ; les rayures des champs sont régulières (l'image est agrandie ×2, ou ×3 sur un grand écran, au lieu de ×1,5).
- **Le travail** : après le fondu au noir, on voit les cœurs, « +6 or » et le changement de palier au-dessus des têtes, puis la réponse s'ouvre (1,5 s plus tard).
- **« Que va-t-il arriver à… ? »** (à un garde ou au roi) : la liste ne propose que toi, les gens que tu as accusés par un mensonge, et ceux que la garde recherche ou qui attendent leur procès ; sans personne : « Personne d'autre (tu n'as accusé personne…) ».
- **Les poules** : le jour de marché, Ysengrin vend des poules (12 or).

### Bug corrigé : tuer le roi à l'épée
- **À faire** : achète une épée, frappe le roi sur son trône jusqu'à ce qu'il s'effondre, puis achève-le, devant la cour.
- **À observer** : la garde vient t'arrêter ; « Les gardes te jettent au cachot, pour la mort d'Aldric… Tu seras jugé demain matin. » ; le lendemain à 8 h : « Ton procès : coupable… », « Tu es mort, exécuté par la garde. » (Si un garde a vu le meurtre de ses yeux : exécution sans procès.)
