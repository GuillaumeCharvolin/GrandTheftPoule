# La feuille de route : ce qui reste, et les questions ouvertes

> **Le seul document « à faire »** (ménage du 15/12/2026 : il remplace la reprise, les audits, les retours de test et les feuilles de questions, tous traités ; ils restent dans l'historique git). Ce qui est fait se lit dans `docs/jeu/` ; pourquoi et quand, dans `docs/journal.md`. **Quand une chose est faite, l'enlever d'ici** (et l'écrire dans le journal et la fiche).

## Où on en est
- Branche **`v0.3`**, en ligne : https://guillaumecharvolin.github.io/GrandTheftPoule/v0.3/ (après un push : `gh workflow run pages.yml --repo GuillaumeCharvolin/GrandTheftPoule --ref v0.2`).
- Fait : la V1 entière, la V2 (sauvegarde, guerre, monstres, vue et lumière, carte qui se découvre, loi, temps du joueur…), **le tronc commun** (`docs/jeu/noyau.md` §1), le carnet refait, **les joueurs automatiques** (`docs/bots/`).
- **La fin de la v0.3** (décidé, 24/12) : quand le joueur peut **prendre n'importe quel poste et devenir n'importe qui** (②, ③). **La v0.4** : la grande refonte de **la carte et des graphismes** (« passer d'un jeu bizarre à un vrai jeu pixel art »), **avant l'équilibrage** ; puis l'économie ; alors la **v1**.

## Audit : les groupes qui meurent et la chaise musicale (24/12/2026, proposé, pas encore validé)
Mesuré : 19 groupes tués exprès (8 jours, île 1), 3 îles suivies 20 jours. **Tiennent bien** : gardes (10/10 en 4 jours), capitaine, roi seul, intendant, taverniers, fermiers, meuniers, chef de bande ; une bande morte peut renaître (un affamé).
1. **La cour éteinte** : le roi et ses chevaliers morts sans enfant adulte · le trône, les chevaliers et le capitaine restent vides (12 jours vérifiés ; rien dans le code ne les remplit). Proposé : le village vote, comme pour les taverniers.
2. **Aucun PNJ ne devient chevalier**, sauf l'enfant d'un noble. Proposé : le roi prend parmi ses gardes, comme pour le capitaine (à trancher : et le joueur, qui doit avoir un haut fait ?).
3. **Le garde impayé** démissionne à 8 h et reprend une place à 9 h, toujours sans paie (60 départs, 29 retours dans les 2 jours, dont 17 le jour même). Proposé : pas d'annonce de place payée par un trésor qui ne peut pas payer.
4. **« Ça rapporte plus »** : 106 départs en 20 jours sur 3 îles ; jusqu'à 3 métiers le même matin ; une place que personne n'a promet 20 œufs d'or (27 départs affichaient cette somme). Proposé : l'essai de 5 jours vaut aussi ici ; on ne quitte pas sa place pour un métier dont personne ne sait ce qu'il rapporte.
5. **Un tavernier se choisit lui-même** pour un autre métier (9 fois). Bug : son collègue seul doit décider.
6. **Le joueur seul tavernier** : s'il ne donne pas les places, aucun métier n'est repris dans le royaume. Proposé : la louée les donne à 9 h.
7. **Le comptoir** : un de ses trois marchands perd sa place dès le premier jour, jamais reprise (cause à chercher).
À laisser : un royaume entièrement mort se repeuple lentement (6 habitants après 8 jours) ; les trésors qui se vident (l'économie, plus tard).

## ② En cours
- ✅ **Changer de métier pour mieux** (fait 21/12 ; les places : 144 pour 153 habitants, il ne s'en libérait presque pas de métier). **Conséquence connue, acceptée** (« l'économie plus tard ») : sur 120 jours, la population passe juste sous le seuil du test long (96 au lieu de 96,6).
- ✅ **Les relations, façon RimWorld** (fait 21/12 : `docs/jeu/gens.md`, le détail dans `journal.md`). **À voir en jouant** : les bulles 💬 💢 🍻, le PNJ qui s'arrête pour t'écouter (👂) et ses refus (🚫), « 🛒 acheter ce qu'il porte », le carnet (« tes amis, tes ennemis », le pourquoi sur la fiche). **Pas fait (rien ne les y pousse encore)** : un PNJ qui achète ce qu'un autre porte, qui en provoque un autre ; voler dans un coffre ne laisse pas encore de souvenir (seulement la bourse).
- ✅ **Le gros lot : la paie, ce qu'on garde, le bandit et le chef** (fait 24/12 : `docs/jeu/bandes.md`). **À voir en jouant** : l'appel du chef le matin, le butin, le duel, la part au coffre. **Reste** : **un bandit gagne très peu** (le comptoir n'a pas l'or pour acheter la récolte des camps ; leurs herbes s'entassent : avec l'équilibrage) ; acheter dans le coffre de son groupe ; trois bandits du lac ont un bateau et dorment pourtant près du feu.
- ✅ **Le temps et les gestes** (refait 24/12 : `docs/jeu/joueur.md` ; une barre par objet à la vitesse normale, dormir pour passer le temps, la cellule dans un coin). **À voir en jouant** : le rythme des barres (un seul chiffre, `gestes.joueur`), le panneau du sommeil. **Le crochetage est un mini-jeu** (24/12 : la vitesse du curseur, la largeur du vert, à juger en jouant). **Reste** : peut-être un mini-jeu pour le travail aussi.
- ✅ **L'intendant** (fait 24/12 : `docs/jeu/pouvoir.md`). **À voir en jouant** : le nombre de portes en un soir (24 dans les plaines : l'intendant PNJ en fait 15 à 20 avant minuit), les places tenues sur l'ardoise, la difficulté de se faire préférer.
- ✅ **Plus de grades, seulement des rôles** (fait 24/12 : `docs/jeu/societe.md`). **À voir en jouant** : le vote de la cour, être nommé puis remplacé comme capitaine. **Mesuré** : une place de garde libre se reprend le jour même (avant, elle attendait qu'on monte) : au premier creux des trésors (jours 9 à 11), environ deux fois plus de places changent de mains ; à régler avec l'équilibrage.

## ③ Devenir n'importe qui (avec une route de joueur automatique pour chacun)
- **Les postes vérifiés un par un** (24/12) : le travail de chacun marche pour le joueur. **Garde, intendant, capitaine, mariage à la cour** : 3 à 4 jours pour qui parle, offre 20 œufs d'or et tient compagnie 4 h par jour à celui qui choisit (plaines, 2 îles). Les métiers tenus se prennent aussi : les taverniers choisissent, ensemble. **Reste** : la place d'un tavernier seul (montagnes, comptoir : attendre qu'elle se libère) ; rejouer la route bandit et le trône de bout en bout. **À voir en jouant** : combien de temps pour plaire à un tavernier, et si l'on te prend ta place trop souvent.
- **La guilde** : rien à ajouter pour l'instant (décidé, 24/12) : y payer moins d'impôt suffit (aujourd'hui, au comptoir, on n'en paie aucun).
- **Tous les marchands choisissent où poser leur étal** (décidé, pas fait).
- **Les trous entre PNJ et joueur** : les PNJ n'accomplissent pas de hauts faits ; personne n'écrit sur l'ardoise (les chefs : chasser une bande, recruter) ; le carnet ne dit pas qui tient la poule. (Les PNJ ne volent pas : très bien pour l'instant, décidé 24/12.)

## ④ La v0.4 (la carte, les graphismes), puis l'économie
- **Les graphismes** : un vrai jeu en pixel art (3/4, 32 px, assets gratuits ou générés) ; avec la carte, le gros chantier de la v0.4.
- **La carte, plus organique** (dit par l'utilisateur, 21/12) : beaucoup plus d'**emplacements** où construire de nouvelles places, peut-être **changer la nature d'un bâtiment** (ça va avec le volet économie). À l'éditeur, par l'utilisateur : des abris près de la plage et de la taverne des plaines ; l'embuscade du piémont, trop loin de la route ; les torches posées mais pas encore éclairées ; la ruelle de 0,2 entre la taverne et le château des plaines (on s'y coince) ; la montagne sans route au sud perd des habitants (33 au jour 100 au lieu de 47 ; test assoupli à 70 %).
- **L'économie** (décidé : après les fonctionnalités) : **le joueur produit dix fois plus vite qu'un PNJ** (`gestes.joueur` ; il ne s'arrête que fatigué ou le sac plein : à régler avec la fatigue du travail et le sommeil) ; les caisses des moulins vides dès le 2ᵉ jour ; le budget d'un chantier sous-estime son coût (et un chantier sans argent s'arrête, sans règle) ; **sur trois graines, une seule finit le chantier du roi des plaines en six jours** (les autres manquent de pierre ; mesuré le 21/12, avant et après les relations ; le 24/12, sur six graines, quatre à cinq le finissent ; le test `chantiers` tient une graine qui va au bout) ; les chantiers des montagnes attendent le bois ; la paie dépasse l'impôt ; qui tient la poule entasse l'or ; sur 400 jours l'île se vide (138 → 64) et dérive vers les plaines ; tout le monde finit ami ; une guerre tous les ~80 jours (visé : 20 à 30).
- **Les forces de rappel qui manquent** : une sortie pour l'or ; l'entretien des maisons, les raids qui les abîment (proposés, à décider) ; puis **un test de « santé du monde »** sur 500 à 1 000 jours et plusieurs îles (écart riches-pauvres, trésors, population, prix, bandits, guerres).

## Plus tard (V2, après la v1 ?)
Vêtements et armures ; bateaux à paliers ; les maîtres qui enseignent (« a été ruiné » sans effet) ; les options du joueur (sa mort, son âge, ses traits) ; les zones vides de la carte (lieux de monstres ou de butin).

## Questions ouvertes à l'utilisateur
- **Le vol** : plus dur, sans échec au hasard ? (pour l'instant : seulement les gardes en hauteur, décidé.)
