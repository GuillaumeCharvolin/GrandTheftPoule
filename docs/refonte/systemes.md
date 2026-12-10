# Le jeu en un document : la synthèse de la V1 (version ultime, « v10 »)

> **Ce document fait foi.** Il rassemble **la dernière décision** de chaque sujet, prise dans les séances (`01` à `17`, `cartes/`, `contenu/`, `maquettes/`). Quand un ancien fichier dit autre chose, **c'est ce document qui a raison** (les anciens fichiers gardent l'historique des réflexions).
> **À quoi il sert** : à **construire le jeu** (le code v0.3) en sachant, à chaque choix, ce qui est décidé, ce qui ne l'est pas, et comment trancher (§7).
> Légende : **gras** = décidé par l'utilisateur ; *italique* = proposition de Claude, pas encore validée ; ⚠️ = contradiction ou question ouverte (§5). Les **chiffres** viendront avec les équations : ici, on ne fixe que des formes.

---

## 1. Le jeu en cinq lignes
1. **Un RPG médiéval vu de dessus, avec de l'humour, sur une île de trois royaumes**, où l'on débarque **sans rien**.
2. **L'intérêt principal est organique et systémique** : ~150 PNJ vivent **selon leurs besoins et leurs moyens**, jamais selon un script.
3. **Le jeu est d'abord fait pour voir le monde tourner** ; le joueur est **un personnage comme les autres**, qui peut prendre **n'importe quel rôle** (journalier, pêcheur, marchand, garde, bandit, roi…).
4. **L'économie est le moteur** : récolter, cuisiner, fabriquer, bâtir, commercer, avec des outils et des maisons qui s'améliorent en trois paliers (bois < pierre < fer).
5. **Au sommet, la poule aux œufs d'or** : la seule source d'argent de l'île, que les rois se disputent.

### Les piliers (dans l'ordre)
0. **Organique avant tout** : des règles, jamais des histoires ; **un peu de hasard dans les choix des PNJ, jamais sur les conséquences d'une action** (*une seule exception, voulue par l'utilisateur : qui tombe dans un raid meurt une fois sur dix, S19*).
1. **Un monde qui a l'air vrai** : les gens vivent sans nous, interagissent entre eux, réagissent à ce qu'on fait.
2. **Ce qu'on ne voit pas n'existe pas** : chaque règle se voit (HUD, bulles, carnet, ardoise, lieux de savoir).
3. **Des outils simples, des plans libres.**
4. **Une progression réelle sans chiffres** : les traits (on a le trait ou non), l'or, la maison, les places.
5. **La liberté, avec un prix** : on peut tout faire, y compris tuer ; ça se paie (le bannissement).

### Ce qu'on ne fait pas
**Pas de rumeurs, pas de mensonges, pas de procès, pas de « dire du mal »** ; **pas de figurants** (tous les PNJ sont complets) ; **pas de Jokers** ; **pas de bataille simulée** ; **pas d'histoire principale** ; **pas d'objet ou de passé écrit pour une personne** ; **pas de jours fixes** (« le jour 4, il fait X »).

---

## 2. Le monde
- **L'île** (`cartes/ile.json`, dessinée par `node scripts/carte-ile.mjs`) : ronde ; **les plaines** à l'est et au sud-est (le premier royaume du joueur, la plage d'arrivée au sud), **le port** autour d'une crique à l'ouest, **les montagnes** au nord ; la forêt du nord (et son lac de volcan), la forêt noire au sud, le marécage, le petit massif, deux bois au centre ; deux rivières et leurs ponts ; **six chemins** ; **le comptoir de la guilde** au carrefour du centre.
- **Les forêts, les bois, le petit massif et les ponts hors des villes n'appartiennent à personne.**
- **Personne ne sait nager** : l'eau arrête tout le monde, sauf en barque. **La nuit, les bateaux sont à quai.**
- **Les sous-cartes** (`cartes/plaines.json`, `port.json`, `montagnes.json`, `comptoir.json`, n° 2 après les retours de l'utilisateur) : chaque maison et lieu de travail de `pnj.json` y est placé.
  - **Plaines** : le château et sa cour (caserne, une maison noble) sur une vraie presqu'île, derrière ses douves et son pont-levis ; la taverne au pied du pont-levis ; un petit mur en amont protège une partie de la ville ; le hameau des moulins juste au nord ; les bûcherons dans le bois des plaines.
  - **Port** : un grand quai de bois au nord de la crique, chaque bateau à sa place (on y améliore les bateaux) ; **le trône est dans un palais flottant**, relié au quai par une passerelle ; deux tours de guet au bord des chemins (l'entrée de la crique, le marais) ; **pas de mine : des fosses de minerai** dans le marécage, creusées à la pelle, **une par famille**.
  - **Montagnes** : peu de murailles, la roche fait le reste (un mur devant la ville, de part et d'autre de la rivière, et sur les flancs).
  - **Comptoir** : adossé à la grande rivière, ceint d'une muraille épaisse, une seule porte ; **le marché est devant la porte** (la partie la plus accessible), la halle et son coffre au fond, contre la rivière.
  - **Identité visuelle** : **les toits ont la couleur du royaume** (chaume dans les plaines, bois goudronné au port, lauze dans les montagnes) ; **l'extérieur de la maison change selon son palier** (à faire avec le graphisme).
  - **Les camps de bandits** (`camp-lac.json`, `camp-montagne.json`, `camp-foret.json`) : **le lac dort sur ses bateaux et sous des tentes, avec un petit port** ; **les montagnes dorment dans des grottes** ; **la forêt dort sous des tentes et dans des cabanes dans les arbres**. *Chaque camp : un feu, un couchage par bandit, le butin chez le chef, un poste de guet qui voit le chemin proche, deux lieux d'embuscade ; à environ 1 min du chemin, par un sentier.*
- **Les chemins dans les forêts** (**validé**) : *dans la forêt noire, le chemin 1 est une piste étroite sous un couvert épais, **où l'on voit comme au crépuscule** (la vue réduite de la nuit, déjà dans le MVP), coupée de deux clairières ; hors de la piste, on passe lentement. Dans la forêt du nord, le chemin 3 est un chemin de collines : on voit loin sur les crêtes, mal dans les creux.*
- **Le rythme cible** : **sa maison en 2 h de jeu, chevalier en 6 h, roi en 10 h** (pour un joueur qui découvre) ; ~~une demi-journée de marche d'un royaume à l'autre~~ → **après l'essai de la v0.3 : la marche ×4 pour le joueur, ×3,5 pour les PNJ ; un royaume est à environ 1 min 30 du suivant** (*environ 3 heures de jeu*).
- **Le temps** : **une journée = 10 minutes** ; *une semaine = 5 jours (repris de la v0.2)* ; ***une année = 10 jours*** (*proposition, ~1 h 40*).
- **L'âge** : **on naît à 10 ans et on travaille tout de suite** ; jeune (10-20), adulte (20-40), vieux (40-50) ; **mort de vieillesse à 50 ans**.
- **Les mêmes lois partout.**
- **Les habitants** : **153 PNJ et 62 maisons au départ** (`contenu/pnj.json`, récapitulatif vérifié `contenu/pnj.md`).

---

## 3. Les systèmes
*Pour chacun : **la règle**, **ce que voit le joueur**, **ses liens** avec les autres systèmes (S1 à S22).*

### S1. Le cerveau des PNJ
- **Une journée commune** (dormir, se lever, travailler, manger, le soir) ; le rôle dit ce que veut dire « travailler ». ***Quatre façons de travailler*** : à son lieu de travail, tenir boutique, faire une tournée, siéger.
- **Les affaires** : la maison, les habitudes **et ce qu'on a dans son sac (outils compris)** sont **à la personne** ; le lieu de travail et le logement de fonction sont **au rôle**. **Les outils sont à la personne** (relecture 2, décidé) ; **qui commence un métier sans outil a toujours ses mains**. *Le code dit « le fermier va à son champ », les données disent lequel.*
- **Les décisions** s'écrivent **Quand · Si · Alors · Sinon** ; **le « Sinon » peut renvoyer à une autre règle** (des chaînes) ; **il y a toujours un repli** (faire à la main, attendre).
- **L'ordre des besoins** : **survivre, manger, dormir, travailler, améliorer sa condition, fonder une famille.**
- **Ce qui passe avant quoi** : **une réaction** (fuir, se défendre, crier, arrêter) **> une mission > la journée**. **Une mission est une parenthèse** : à la fin, le PNJ reprend ce que dit sa journée **à l'heure qu'il est** (on ne retient pas « où il en était »).
- *Voit* : ce qu'il fait (son geste, son lieu), ses bulles. *Liens* : tout.

### S2. Les rôles
| Famille | Rôles | Où |
|---|---|---|
| **Récoltants** | fermier (blé), bûcheron (bois), carrier (pierre), mineur (minerai de fer, **extrait à la pelle** dans les fosses du marécage), berger (moutons), pêcheur (poisson) | là où est la ressource |
| **Récoltant et cuisinier** | **herboriste** (herbes, lin ; il récolte lui-même en tournée en forêt) | **le port seulement** |
| **Cuisinier et acheteur** | **meunier** (farine ; il cuisine ; le boulanger a disparu) | **les plaines seulement** |
| **Artisan et cuisinier** | **tisserand** (vêtements ; il cuisine) | **les montagnes seulement** |
| **Artisans** | **outilleur**, **armurier**, **constructeur** | **outilleur : plaines ; armurier : port ; constructeur : montagnes** (chacun dans un seul royaume) |
| **Les autres** | marchand, tavernier, garde, intendant (et clerc), noblesse (roi, conjoint, héritier, chevaliers), bandit, journalier | partout |
- **Les métiers n'ont ni équipe, ni patron, ni grade.** **Les grades n'existent que** dans la garde (capitaine, sergents, gardes, recrues), la noblesse (roi, héritier, conjoint, chevaliers), l'intendance (intendant, clerc) et les bandes (chef, bandits).
- *Voit* : l'habit, l'outil, le lieu. *Liens* : S3-S5, S9.

### S3. Les ressources et la nourriture
- **Ressources** : blé, poisson, moutons (laine, viande), bois, pierre, fer ; **herbes et lin** (récoltés par l'herboriste) ; *v10, à garder léger*.
- **Rien ne pourrit.** **Le blé doit être moulu ; le poisson et le mouton doivent être cuisinés.** *Cru, ils nourrissent moins.*
- **Les recettes, du moins au plus nourrissant** : **poisson + herbes < mouton + herbes < farine + farine (le pain) < farine + poisson < farine + mouton.**
- **Chaque royaume a son cuisinier** (meunier, herboriste, tisserand), qui cuisine dans son lieu de travail. **Tout le monde peut cuisiner chez soi, plus lentement.**
- *Ce que ça donne* : **chaque royaume peut se nourrir**, mais **la farine des plaines nourrit le mieux** ; **les herbes viennent surtout du port** (*et un peu des bandits de la forêt, qui les vendent au comptoir*), donc **les montagnes ont besoin du port, ou des bandits**, pour cuisiner leur mouton.
- *Voit* : le panier, ce qu'on mange, le PNJ qui a faim. *Liens* : S6, S7, S8.

### S4. Les paliers (bois < bois + pierre < bois + pierre + fer)
- **Le bois est très commun, la pierre moins, le fer est rare** ; **un objet de palier supérieur demande aussi les matières des paliers inférieurs.**
- **S'améliorent en trois paliers** : **les outils** (des outils pour chaque métier), **les lieux de travail** (moulin, herboristerie, atelier de tissage, atelier de l'outilleur, forge, taverne, **le bateau du pêcheur**), **les maisons**, **les armes et armures**. *Les champs, coupes, carrière et fosses ne s'améliorent pas : c'est l'outil qui fait la différence.* **Les sacs** ont leurs trois tailles (S4, inventaire).
- **On peut toujours tout faire à la main, en plus lent** : c'est le palier 0.
- **Les vêtements** (laine + lin, chez le tisserand) **protègent comme une armure légère et servent de rembourrage aux armures** : une armure du port demande un vêtement des montagnes.
- *Voit* : le palier dans la main (bois, pierre, fer), la maison, le bateau. *Liens* : S5, S6, S12.
- **L'inventaire, à la *Minecraft*** (décidé) : **des cases, et des piles cohérentes** (*5 bûches, 5 pierres, mais 20 gerbes de blé*) ; **le sac des marchands donne plus de place**. **Validé (`17-objets.md`)** : pas de poids ; les objets fabriqués ne s'empilent pas (palier + usure) ; les PNJ ont le même inventaire ; **poches 6, besace 12, sac 18, sac de marchand 30** (faits par le tisserand) ; la ceinture (1 à 6), le vêtement et l'armure à part ; **fabriquer en choisissant dans une liste** ; le coffre de la maison grandit avec le stade (9, 18, 27) ; la poule prend une case. **Les œufs d'or ne sont pas des objets comme les autres** : **autant qu'on veut dans sa bourse**, et **une case spéciale, sans limite, dans les coffres**.

### S5. Fabriquer et bâtir
- **Tout le monde peut tout faire soi-même, lentement ; le spécialiste le fait plus vite, contre paiement.** Chacun choisit selon ses moyens (de l'or → il paie ; sinon il le fait le soir).
- **Les spécialistes sont dans un seul royaume** (S2) : **leurs produits voyagent avec les marchands** ; **le constructeur des montagnes se déplace** (V2 : retiré, les chantiers embauchent des journaliers) pour les chantiers (maisons, lieux de travail, **bateaux**).
- **Un chantier** = une quantité de travail et de matières ; on y travaille soi-même, on paie un journalier (S8), ou on fait venir le constructeur. **V2 (décidé) : plus de constructeur ; le chantier embauche des journaliers à la louée et les paie à l'heure sur place ; l'outil fait aller plus vite** (`journal-design.md`).
- *Voit* : les chantiers ouverts, le constructeur sur la route. *Liens* : S7, S8, S12.

### S6. La faim et la forme
- **Récolte du jour = rendement du métier × palier de l'outil × forme** (*et les traits, S10*).
- **La forme** baisse avec la faim et les mauvaises nuits (dormir par terre), remonte en mangeant et en dormant dans une maison.
- **La faim** : sans manger, la forme baisse, puis **on tombe malade**, puis **on meurt de faim**. **Un repas rassasie d'autant plus que la recette est bonne.**
- **L'outil s'use, puis casse** ; un outil de palier 3 dure plus longtemps.
- *Voit* : la faim au HUD (joueur), un PNJ affamé qui le montre. *Liens* : S3, S16 (la faim fait des bandits).

### S7. L'argent : l'œuf d'or
- **La monnaie, ce sont les œufs d'or de la poule** : pas de pièces. **Tout l'or de l'île, c'est ce qu'elle a pondu** ; **le monde commence avec les œufs déjà pondus, répartis de manière logique**. **Le seul or qui entre est l'œuf du jour** (S18). **500 000 œufs au départ, répartis à la main de manière cohérente** (*décidé : **un œuf d'or ne se coupe pas, tous les prix sont entiers** ; on équilibre avec le nombre d'œufs du départ et la ponte de la poule ; un pain vaut environ 25 œufs, une journée de travail environ 120*) (*`pnj.json` : la bourse de chaque PNJ selon sa richesse, les trésors, le coffre de la guilde, les butins des bandes ; récapitulatif dans `pnj.md`*), **puis le prologue les fait circuler** (S18). *⚠️ Voir §5.1 : ce n'est plus tout à fait « l'or fixe ».*
- ***Après les tests de la V1 (décidé)*** : **les œufs d'or sont de petits œufs qu'on porte sur soi** (deux cents sur un riche, une dizaine sur un pauvre) : *12 500 au départ, 60 pondus par jour* ; **les rendements et les prix se déduisent des besoins** (tant d'habitants mangent tant, tant de récoltants : de quoi être « tranquilles ») ; **le roi ne paie que ceux qui le servent** ; *détail : `seance-economie.md`, `src/sim/production.ts`*.
- **Les prix évoluent et sont calculés par royaume**, **en trichant** : le jeu connaît les quantités et fixe les prix pour équilibrer (*forme : prix de base × ce qu'il en faut ÷ ce qu'il y en a*).
- **Où l'or s'entasse dit si l'économie marche** (le roi garde tout, les bandits ont tout…) : **c'est notre diagnostic**.
- **Les flux** : l'impôt (S14), la paie des gardes, la cotisation de la guilde (S17), les chantiers du roi (qui remettent l'or en circulation), les ventes, les commandes.
- *Voit* : sa bourse, les prix, l'ardoise. *Liens* : presque tout.

### S8. L'ardoise des commandes (le moteur de la demande, et les « quêtes »)
- **Toute demande qu'on ne peut pas satisfaire sur place s'écrit sur l'ardoise de la taverne** ; **n'importe qui peut la prendre** (un artisan, un marchand, un journalier, **le joueur**). **Une commande, c'est le « Sinon » d'une décision qui existe déjà** (améliorer son outil, ouvrir un chantier, manquer d'herbes, partir sur une route dangereuse…).
- **Une commande** : qui, quoi (un bien ou un service), où livrer, combien (au plus le prix du royaume), jusqu'à quand. *Une seule par besoin et par personne.*
- **On lit l'ardoise toute la journée ; on prend de 7 h à 8 h, à la taverne (« la louée »)** ; **le joueur peut aussi y écrire ses commandes** ; **le joueur peut en prendre plusieurs**, *un PNJ une seule* ; premier arrivé, premier servi. **Réussie ou ratée pour une raison visible** ; *échéance passée : elle revient, souvent mieux payée*.
- **La vie de tous les jours ne passe pas par l'ardoise** (on achète sa nourriture chez le cuisinier).
- **Le journalier** = celui qu'on paie pour faire ce qu'on ferait soi-même, plus lentement (bâtir, escorter…). **La taverne gagne sur les chambres, pas sur les commandes.**
- **Les marchands relient les ardoises des royaumes.** **Les chefs y écrivent aussi** (escortes, chasse aux bandits, recrues, chantiers du roi, commandes de guerre).
- **À construire par étapes** : commandes simples → artisans → chaînes → marchands entre royaumes → chefs.
- *Voit* : l'ardoise (et ce qui manque dans le royaume), ses commandes dans le carnet. *Liens* : S5, S9, S14, S16, S17, S19.
- ***Étape 1 construite en v0.6*** *: les commandes simples, « Sinon » du ravitaillement d'une boutique.*

### S9. Les places, les annonces et le journalier
- **Celui qui n'a pas de place est journalier** (statut neutre) : **le joueur au départ**, le jeune qui naît, la recrue renvoyée, le bandit qui revient. Il dort à la taverne (lit loué) et vit des commandes, ou **récolte à la main**.
- **On devient quelque chose en prenant une annonce de place** (sur l'ardoise) :
  - **le capitaine** annonce les places de garde (*condition : avoir une arme*) ;
  - **le tavernier affiche** les places du peuple : **les lieux de travail libres** (champ, bateau, atelier) et **les maisons** ; **leur nombre dépend des maisons et des terrains disponibles, géré par le roi** ; *on les paie à l'intendant* ;
  - **le roi** annonce la noblesse et les chefs (*condition : un haut fait et son appréciation*).
- **Le choix entre candidats mélange les traits et l'appréciation** (S10, S11), *avec un peu de hasard quand deux se valent* ; **la raison se voit**.
- **Tout le monde peut prendre une annonce qui rapporte nettement plus que sa place** (*un paysan devient garde*) ; sa place à lui se libère.
- **La chaise musicale** : dans la garde, la noblesse, l'intendance et les bandes, **une place vide est prise par celui du grade en dessous** (*le lendemain à 6 h*), et c'est la place du bas qui s'annonce. **Dans les métiers, un lieu de travail libre va au meilleur candidat.**
- **Les migrations** : **un journalier sans travail depuis plusieurs jours part vers un autre royaume.**
- *Voit* : les annonces, leurs conditions, qui a été choisi et pourquoi. *Liens* : S10-S14.
- ***Construit en v0.6*** *(la louée, les annonces, la chaise musicale, les migrations ; le choix entre candidats attend les traits, v0.7 ; en attendant les hauts faits, l'enfant adulte d'un noble reprend une place de chevalier vacante)*.

### S10. Les traits
- **Un trait = un mot qui change une règle déjà écrite** ; **plus de quatre possibles** ; **visibles** (les siens, et ceux d'un PNJ quand on lui parle) ; **ils ne se perdent pas** (ils viennent d'événements marquants, écrits au passé : « a été ruiné »).
- **Familles** : métier (**habile [métier]**, élevé chez des [métier], bretteur), caractère (paires de contraires : travailleur/paresseux, économe/dépensier, courageux/peureux, honnête/sans scrupules, sociable/solitaire, ambitieux/casanier, gourmand/sobre), corps (fort/frêle, vieux), histoire (a connu la faim, a été ruiné, a été bandit, a perdu son conjoint).
- **On les gagne** à la naissance (*au hasard, souvent ceux d'un parent*), **par la pratique**, **auprès d'un maître** (**quelqu'un qui a le trait et accepte d'enseigner**), par les événements.
- *Liste à détailler avec les équations.* *Liens* : S6, S9, S11, S14, S16.
- ***Construit en v0.7*** *(les chiffres dans `reglages.ts`, les choix provisoires dans `feuille-de-route.md` §8).*

### S11. Les relations
- **Un avis de chacun sur chacun, à la *RimWorld*** : **on ne connaît que ceux qu'on côtoie** ; l'avis vient **du temps passé ensemble** (lentement) et **des actes** (d'un coup) ; les souvenirs s'effacent. ***Paliers en mots*** : ennemi, hostile, méfiant, connaissance, ami, proche.
- **Les traits donnent l'avis de départ : ce qui se ressemble s'assemble, les contraires se repoussent.**
- **L'avis change des décisions** : à qui vendre, qui aider, quelle bande rejoindre, qui choisir pour une place, avec qui se mettre en couple.
- **Le joueur est dans le même graphe.**
- ***Construit en v0.7*** *: l'avis de départ (affinités des traits, famille), le temps passé ensemble, les actes (commercer, livrer, parler, se disputer), l'oubli ; les couples et les places se choisissent avec.*
- *Voit* : dans le carnet (l'avis en mots, et pourquoi) ; dans le monde (ils boivent ensemble, s'évitent) ; **le graphe dans le carnet, pas forcément à jour** : il se remplit à la taverne, en voyant deux personnes interagir, en discutant (S21). *Liens* : S9, S12, S16, S19.

### S12. Les maisons, les couples, les naissances, les morts
- **La famille suit la maison** (décision de l'utilisateur, remplace l'ancienne règle) :
  - **journalier = pas de maison = pas de conjoint** ;
  - **maison stade 1 (bois)** : on peut vivre **en couple** ;
  - **maison stade 2 (+ pierre)** : on peut avoir **un enfant** ;
  - **maison stade 3 (+ fer)** : on peut avoir **plusieurs enfants** (*« des doublés »*).
  - ***Remplacé après les tests de la V1 (décidé)*** : **bois, un enfant ; pierre, deux ; fer, trois** ; *et un enfant de plus seulement si le couple a de quoi le nourrir (80 œufs d'or par enfant)*. **L'héritage revu** : la maison va au conjoint ; *sinon, chaque maison va à un enfant qui n'en a pas (celui qui y vit d'abord, puis l'aîné), le reste à l'aîné*.
  - **Les durées (combien de temps entre deux naissances) se régleront en simulant.**
- *Une maison permet aussi de bien dormir (sinon, par terre : la forme baisse).*
- **Le couple** : deux PNJ seuls qui s'apprécient assez, dont l'un a une maison (*une part de hasard*) ; ils vivent dans la meilleure des deux ; l'autre reste vide.
- **Les naissances sont le renouvellement principal** ; **l'enfant naît à 10 ans, journalier** (il loge chez ses parents).
- **L'héritage** : la maison passe au conjoint, sinon aux enfants, **sinon au roi, qui la revend**. **Une maison vide du couple est gardée pour un enfant devenu adulte** ; **les couples ne vendent pas**.
- **La mort** : vieillesse (50 ans), faim, violence.
- *Voit* : la maison et son stade, les maisons vides, les naissances. *Liens* : S4, S5, S7, S9, S13.
- ***Construit en v0.6*** *(les choix provisoires : `feuille-de-route.md` §8) ; « un enfant » / « plusieurs » compte les jeunes de moins de 20 ans à la maison.*

### S13. La population
- **Naissances** (S12), **morts**, **migrations** (S9), **passages aux bandits et retours** (S16).
- **Les nouveaux venus, rares : les naufragés** (une barque échouée sur la plage, une ou deux personnes, sans rien), *seulement quand l'île a beaucoup plus de places libres que de journaliers*.
- *Voit* : les naufragés, les gens sur les chemins. *Liens* : S9, S12, S16.

### S14. Les responsables
- **L'intendant** (récolter et payer) : **il va récolter l'impôt chez les gens** (*en fin de semaine, avec une escorte*) ; **pas de dette : on donne ce qu'on a** ; **impôt baissé si le peuple est pauvre, augmenté s'il est riche** ; **il paie la garde chaque matin** ; *il vend les maisons et lieux libres*.
- **Le capitaine** (la garde) : **beaucoup de gardes → il escorte les marchands ; peu → il protège le trésor** ; *une garde permanente (ses postes), plus une réserve recrutée quand le trésor le permet et renvoyée d'abord* ; il arrête ; *il double les rondes après un crime sans coupable*.
- **Le roi** (nommer, construire, les conflits) : **il nomme** (*en mélangeant traits et appréciation*) ; **il décide de ce qu'on construit** (*quand le trésor déborde, selon ce qui manque : une muraille, un champ, un moulin, une barque… construire crée des places*) ; **il peut pardonner un banni** ; *il peut taxer ou interdire les marchands de la guilde* ; **la poule** : la garder, la vendre quand il est usé, ou la convoiter (l'acheter, la faire voler, la guerre) ; *ses traits colorent ses choix*.
- **Le joueur dans un rôle de chef le fait lui-même, dans le monde** (« tu deviens capitaine ») ; **s'il ne fait rien, rien ne le fait à sa place**, et le royaume s'en ressent.
- *Voit* : la tournée de l'impôt, les annonces, les chantiers, ce que dit le roi. *Liens* : S7, S8, S9, S15, S18, S19.

### S15. La loi
- **Trois crimes** : **le vol** (*rendre + amende, on paie ce qu'on a*), **l'agression** (*le cachot jusqu'au matin*), **le meurtre** (**banni du royaume**).
- **Un crime n'existe que s'il est vu** ; **les témoins voient bien plus loin que dans le MVP** ; **le témoin crie et court prévenir un garde** ; on peut le rattraper (**pas le payer**).
- **Les étoiles, à la *GTA*, visibles en entrant dans la zone d'un royaume** (une : vol, deux : agression, **trois : banni**) ; *l'alerte retombe, sauf le meurtre* ; *le garde somme de se rendre*.
- **Le banni** : poursuivi à vue, plus de commerce dans le royaume, plus de place ; *tout le royaume le reconnaît (sauf déguisé, v10)* ; **libre dans les deux autres** ; **le roi peut pardonner**.
- **Un crime commis hors d'un royaume** (sur un chemin) **relève du royaume dont un garde l'apprend**.
- *Voit* : le point d'exclamation, les étoiles, les gardes. *Liens* : S16, S17, S19.

### S16. Les bandits
- **Trois bandes** (le lac du volcan, la forêt noire, le petit massif), **chacune avec un chef** ; **les autres récoltent** (poisson, herbes, moutons) et **vendent comme tout le monde** ; **ils ne souffrent pas de la faim**.
- **Recherchés seulement pour leurs crimes vus.**
- **L'embuscade est une décision du chef** (*quand la bande en a besoin et qu'aucun garde ne rôde*) : il emmène ses meilleurs s'embusquer sur un chemin, et **ça tombe sur qui passe** (un marchand, l'intendant, **le joueur**). *Au moment de la rencontre : nettement plus forts → attaque (assommer et voler) ; à égalité → péage ; plus faibles → rester caché.*
- **Le tempérament d'une bande sort de son environnement** (ce que rapporte sa récolte, les chemins proches, les gardes).
- **La souffrance mène aux bandes** (*on rejoint la plus proche, ou celle d'un ami*) ; **un bandit qui a de quoi s'installer revient** (*un lit et une place qu'il peut prendre, dans un royaume où il n'est pas banni*).
- *La chasse : « chasser la bande » sur l'ardoise, ou des gardes envoyés ; pour le roi, c'est le haut fait du chevalier.*
- *Les camps* (sous-cartes) : *le butin de la bande est chez le chef* (à bord de son bateau, au fond de sa grotte, dans sa cabane) ; *un poste de guet voit le chemin proche : c'est de là que le chef décide une embuscade* ; *deux lieux d'embuscade par camp, là où l'on voit mal* (un creux, un col, une clairière au bout d'une piste sombre).
- *Voit* : les embuscades, les camps. *Liens* : S6, S7, S15, S17.

### S17. Les marchands et la guilde
- **Tous les marchands fonctionnent pareil** : **omniscients sur les prix**, ils achètent bas et revendent haut, remplissent les commandes de l'ardoise ; **un gros sac** ; **ils commercent avec tout le monde (l'argent n'a pas d'odeur)**.
- **Sur la route, ils sont à leur charge** : **tous peuvent être attaqués** (*leur équipement, et une escorte de l'ardoise s'ils veulent*).
- **La guilde** : son **comptoir** au carrefour, **adossé à la rivière et ceint d'une muraille, le marché devant la porte** ; **elle ne protège qu'au comptoir** ; **sa loi : un crime au comptoir → l'interdiction de commerce avec tous les marchands, et le prix du sang pour se racheter**. **Les bandits y vendent leur butin.** **La guilde refuse toujours la poule.**
- **L'échelle** : journalier → **marchand d'État** (impôt au royaume) → **marchand de la guilde** (**droit d'entrée cher, mais impôt plus bas au comptoir** ; exclu s'il ne paie plus la cotisation). *Seuil d'entrée plus haut que le seuil de sortie.* **Les embuscades font redescendre** ; *un bandit riche peut acheter sa place*.
- *Voit* : les marchands sur les chemins, la marque de la guilde, le comptoir (lieu de savoir : toutes les transactions). *Liens* : S7, S8, S14, S16.

### S18. La poule aux œufs d'or
- **Unique ; elle pond chaque matin** (*1 000 œufs, un réglage : avec le nombre d'œufs du départ, c'est ce qui équilibre l'économie*) ; **pas besoin de blé** ; **elle appartient à qui la tient** (on peut la porter, la cacher, la voler, la vendre).
- **On sait quel royaume la tient ; si ce sont des bandits ou un particulier, il faut chercher.** **On l'apprend par les yeux** : *celui qui la tient l'emmène avec lui* (**le chef de bande la porte quand il va commercer**), **donc tôt ou tard, quelqu'un la voit et ça se sait** ; *un garde qui l'apprend le dit à son roi ; un roi qui ne sait pas écrit « retrouver la poule » sur l'ardoise (un haut fait)*.
- **Elle circule par la convoitise et l'usure** : *l'usure monte avec le temps et les ennuis (vols tentés, raids, rois fâchés) ; au-delà de ce que ses traits supportent, il la vend au plus offrant*. **Pas de fugue, pas de nids.**
- **Qui l'obtient la possède** (n'importe qui). **Le roi du royaume essaie de la lui racheter**, *jusqu'à aller négocier lui-même*.
- **L'usure touche tout le monde, et bien plus vite selon qui l'on est** : **les rois sont ceux qui la gardent le plus longtemps** (*un paysan, un marchand, un garde la revendent vite*).
- **Les marchands de la guilde refusent de l'acheter** (décidé : elle attire la convoitise).
- **Chez les bandits** : **le chef ne négocie pas avec les siens, il la prend directement** ; **les bandits la perdent par un raid** (*un royaume peut raider un camp*) **ou parce que le chef, usé, la vend à un marchand** (*pas à la guilde, qui refuse*).
- **Au départ** : **un prologue simulé** (validé) : *la poule chez le roi des montagnes et les 500 000 œufs répartis à la main, puis le monde tourne sans le joueur pendant une à deux années ; quand le naufragé arrive, tout est là où la simulation l'a laissé.*
- *Voit* : qui la tient (carnet), le roi usé qui le dit. *Liens* : S7, S14, S19.

### S19. La guerre et les alliances
- **Les rois s'apprécient ou non** (S11) ; *ce qui les fâche : la poule, leurs marchands attaqués, la jalousie envers le plus riche*.
- *La guerre : un roi qui en déteste un autre et a plus de gardes la déclare* ; **l'état de guerre** : *les gens de l'ennemi sont attaqués à vue, les marchands d'État ne passent plus, des commandes de guerre sur l'ardoise*.
- **L'affrontement, c'est le raid** : *une troupe en mission vers un but (la poule, le trésor, un lieu à casser, **le roi**)* ; **les gardes combattent, les habitants fuient, les assommés sont capturés : au cachot un certain temps, puis ils rentrent chez eux** ; **un roi capturé perd sa couronne** (S19b) ; **dans un raid, qui tombe est assommé neuf fois sur dix et meurt une fois sur dix** (*décision de l'utilisateur, pour que la guerre coûte vraiment ; dans tous les raids, entre royaumes comme contre un camp, **et seulement dans les raids** ; la seule exception à « pas de hasard sur les conséquences »*) ; **un royaume peut aussi raider un camp de bandits** ; ***un geste nouveau : « casser » (un lieu de travail perd un palier)*** ; **pas de bataille simulée**.
- **Deux royaumes peuvent s'allier contre un troisième** (*ils détestent le même et s'apprécient entre eux ; équilibre : le trop riche voit les deux autres s'allier*).
- *La paix : la poule change de mains, un roi meurt, ou un tribut est payé.*
- *Liens* : S11, S14, S15, S18.

### S19b. Les ambitions (`15-ambitions.md`)
- **Une ambition n'est pas une quête : c'est une place en haut d'une échelle** (richesse, commerce, garde, intendance, noblesse, ombre) ; **le carnet montre les échelles** ; les PNJ y montent avec les mêmes règles (le trait *ambitieux*).
- **Quatre chemins vers le trône**, tous dans la ligne de la noblesse (roi → héritier → conjoint → chevaliers) :
  1. **le favori** : sans héritier ni conjoint, la couronne va au chevalier que la cour apprécie le plus ;
  2. **le mariage** (être chevalier, épouser un membre de la famille royale) ;
  3. **la force** (écarter ceux qui sont devant soi : tuer le roi ne fait pas roi ; un meurtre vu, c'est le bannissement) ;
  4. **la capture** : **un roi capturé pendant un raid perd sa couronne**, qui passe au suivant ; **les prisonniers restent au cachot un certain temps, puis rentrent chez eux** : **une voie sans crime**.
- **Les hauts faits** (une grande commande du roi réussie) **ouvrent la noblesse** : **le roi anoblit** (traits « a accompli un haut fait », « a été adoubé »).
- **Le chef de bande** : la chaise musicale, ou **le défi** (un combat ; hors des royaumes, ce n'est pas un crime).
- **Les rangs sociaux disparaissent** ; **pas de complots**.

### S20. Le joueur
- **Un personnage comme les autres** (il mange, dort, vieillit, a des traits, prend des places), **avec deux libertés** : **plusieurs commandes à la fois** et **pas de journée imposée**.
- **Il peut tout faire et prendre n'importe quel rôle** ; **dans un rôle, il le fait lui-même**, et **ses décisions se prennent dans le monde** (aller voir quelqu'un) ; **s'il ne le fait pas, rien ne le fait à sa place**.
- **Il commence naufragé et journalier**, sur la plage au sud des plaines.
- **Sa mort, son âge, ses traits de départ** : **des options laissées au joueur, traitées à part, jamais centrales** (à ajouter plus tard).
- **Sa progression** : ses traits, son or, sa maison, ses places, ses relations.

### S20b. Le combat et la nuit
- **Le combat : comme le MVP** (points de vie, coups, **0 PV = assommé**, achever = tuer, la dague dans le dos) ; **les armures réduisent les dégâts** ; **des traits ajoutent des points de vie** (*fort*…). **Hors des raids, on ne meurt pas en tombant** (la mort une fois sur dix est réservée aux raids).
- **Se soigner** : **dormir soigne tout le monde** ; **l'herboriste vend des potions de soin** (*herbes ; pile de 5*).
- **La nuit : comme le MVP** ; **on voit moins loin** ; **globalement, on va dormir** (chez soi, ou à la taverne).
- ***La vue (décidé après les tests de la V1)*** : **le joueur voit autour de lui** (l'écran, un peu agrandi : la molette ne recule pas plus, sauf en triche) ; **un PNJ voit un disque devant lui, dont il est le bord, de diamètre la moitié de la vue du joueur** : rien dans son dos ; les murs coupent la vue ; **une flèche au sol montre où chacun regarde** ; **l'œil** (jaune : te verrait ; rouge : t'a vu) ; **voler se fait de dos**.
- **Les points de vue** (idée de l'utilisateur) : **on peut monter sur les tours de guet et certains points des murailles pour voir plus loin** (la caméra montre plus) ; *tout est simulé en permanence, donc on voit vraiment ce qui se passe au loin*. **Validé : la même règle pour les PNJ**, *avec trois portées de vue* : **réduite** (la nuit, la forêt noire, les creux), **normale**, **grande** (les points de vue) ; un garde sur une tour est témoin de plus loin (S15), le guetteur d'une bande voit le chemin (S16).

### S21. L'information
- **Hors du lore** : **le HUD** (or, faim, étoiles, marque de la guilde, commandes), **les dialogues** (ce que dit un PNJ, ses traits), **les bulles des PNJ entre eux**, **l'ardoise**, *le carnet* (les gens rencontrés, leurs traits, ce qu'ils pensent de nous, ses propres traits, qui tient la poule).
- **Les lieux de savoir** : **le comptoir** (toutes les transactions, les prix de l'île), **l'intendance** (population, trésor, impôt), **la caserne** (recherchés, bannis), **la taverne** (qui s'entend avec qui).
- **L'interface (validée, `16-interface.md`, maquette `maquettes/interface.png`)** : cinq principes (le monde d'abord ; des mots, pas des chiffres ; une raison en une phrase ; le carnet est une mémoire, pas un manuel ; l'ardoise est un objet du monde) ; **le HUD** dans les coins, sans mini-carte ; **l'ardoise** en trois colonnes (commandes, places, grandes commandes) avec « il manque » en haut, lisible toute la journée, prise à la louée, et le joueur peut y écrire ; **le carnet** en six onglets (moi et les échelles, commandes, les gens, les royaumes, la carte, le journal), **où chaque information dit où et quand on l'a apprise**.
  - **Pas de mini-carte : la carte du carnet se découvre en lisant les panneaux à l'entrée des villes** (et des chemins des forêts, *proposition*) ; **les camps de bandits ne sont sur aucun panneau** : on les découvre en tombant dessus.
  - **Le graphe des relations est dans le carnet, pas forcément à jour** : il se remplit **à la taverne** (d'un coup, daté), **en voyant deux personnes interagir**, et **en discutant**.

### S22. Le mode triche (spectateur)
- **Un vrai mode à part** : suivre n'importe quel PNJ, **voir pourquoi il fait ce qu'il fait** (la règle qui s'applique, ses besoins, ses traits), accélérer le temps, **voir où est l'or**, la population, les bandits, la poule, tout le graphe.
- *C'est aussi l'outil de réglage de l'économie.*

---

## 4. Les boucles qui font vivre l'île (ce qu'on doit voir tourner)
1. **La boucle du travail** : récolter → vendre → manger → épargner → **améliorer outil, puis maison** → récolter plus. *Elle casse si la nourriture manque (faim → forme → récolte) ou si les outils ne se trouvent pas (l'ardoise, les marchands).*
2. **La boucle de la famille** : une maison → couple → stade 2 → **un enfant** (stade 3 : plusieurs) → journalier → place → maison. *C'est le renouvellement principal : elle dépend de **la pierre** (stade 2), et le fer donne des familles nombreuses.*
3. **La boucle de la demande** : un besoin non satisfait → **l'ardoise** → un artisan, un marchand, un journalier → la production → l'or circule.
4. **La boucle de la misère** : faim → **bandits** → embuscades → marchands appauvris, prix qui montent → plus de misère… **jusqu'à la chasse** (capitaine, roi) et **au retour** des bandits qui ont de quoi s'installer.
5. **La boucle du trésor** : impôt → paie de la garde → trésor qui déborde → **chantiers du roi** → places nouvelles → or redistribué.
6. **La boucle de la poule** : un royaume la tient → il s'enrichit → jalousie, vols, raids → **usure** → vente → elle voyage (bandits) → un autre royaume.
7. **La boucle des marchands** : épargne → la guilde → embuscades → redescente.

---

## 5. La revue de cohérence (ce que j'ai trouvé en relisant tout)

### 5.1 Contradictions entre fichiers, tranchées ici (la dernière décision l'emporte)
| Sujet | Ancien | Retenu (fait foi) |
|---|---|---|
| L'or | « or fixe, jamais créé » (`06`) | **la monnaie = les œufs ; un seul or entre : l'œuf du jour** (`13`). *Le diagnostic « où l'or s'entasse » reste valable.* |
| Les artisans | « des artisans dans chaque royaume, les locaux plus rapides » (`06` §12) | **un seul royaume par artisan** (outilleur / armurier / constructeur) ; **tout le monde peut faire soi-même, plus lentement** (`05`) |
| Les rôles | boulanger, forgeron, charpentier, maçon, bailli, saunier, crieur, mendiant (`04`, `06`) | **retirés** (S2) |
| Les équipes | maître → compagnon → apprenti, patron → ouvrier, la relève dans les métiers (`04`, `09`, `11`) | **pas d'équipe dans les métiers** ; **un lieu libre va au meilleur candidat** ; la relève seulement pour les grades (S9) |
| Le marchand | les prix « qu'il a vus », la mule (`05`, `11` v1) | **omniscient, un gros sac** (S17) |
| La pourriture | « le poisson se gâte sans sel » (`07`, règle 5) | **rien ne pourrit** |
| Les jours fixes, le crieur | « le lundi, l'intendant collecte », « le crieur l'annonce » (`04`) | **des décisions** (impôt en fin de semaine, par l'intendant) ; **les annonces sur l'ardoise** |
| Le village marchand | « terrain neutre, trêve » (`10`, `11` v1) | **le comptoir de la guilde, qui ne protège que chez lui** (S17) |
| Les relations | « la même équipe » | **ceux qui travaillent au même endroit, la même taverne, les voisins, les clients** |
| « Un événement chaque jour dans chaque village » (`02`) | | **remplacé par la vie organique** : ce qui se passe vient des décisions (arrivée d'un marchand, chantier, raid, embuscade, naufrage…) |

### 5.2 Les questions de la première relecture : réponses de l'utilisateur
| # | Question | Décision |
|---|---|---|
| 1 | Les quêtes écrites à la main | **abandonnées** (on verra plus tard) ; **l'ardoise fabrique les quêtes** |
| 2 | La soirée type de la vision (la corne magique) | **dépassée : abandonnée** |
| 3 | « Une poule lâchée » comme outil | **retirée** : la seule poule, c'est **la poule aux œufs d'or** |
| 4 | Le joueur à 50 ans (la fin, ou son enfant ?) | **une option laissée au joueur**, comme ses traits de départ : **des choix traités à part, jamais centraux, à ajouter plus tard** |
| 5 | Le couple qui vend sa maison au roi | **les couples n'ont pas de raison de vendre** : *la maison vide attend un enfant devenu adulte ; sinon, elle revient au roi à la mort de ses propriétaires* |
| 6 | La poule au départ, les œufs déjà pondus | **500 000 œufs répartis à la main** (`pnj.json`), puis **le prologue simulé** (S18) |
| 7 | La semaine de 5 jours, l'année de 10 jours | **oui, à ajuster si ça marche mal** |
| 8 | Les rangs sociaux (habitant, notable…) | **disparaissent** : le statut, ce sont **les places, les grades et les traits d'histoire** (`15`) |
| 9 | L'écrémage de la V1 (§8) | **plus tard** |
| 10 | Les objets du joueur | **l'inventaire à la Minecraft** (S4, `17-objets.md`) |

### 5.3 ⚠️ Les risques d'équilibre (à surveiller dès la construction)
| Risque | Pourquoi | Parade proposée |
|---|---|---|
| **La population s'effondre** | ~~les naissances demandent du fer~~ → **réglé en grande partie** par la nouvelle règle (un enfant dès le stade 2, donc la pierre) ; reste : une mort de vieillesse tous les 2-3 jours | **les durées se règlent en simulant** (décidé) |
| **L'or s'entasse** | trésors (impôt), guilde (cotisations), coffres des riches | **les chantiers du roi** (déjà décidé) ; *la guilde doit aussi dépenser (améliorer le comptoir ?)* |
| **L'or gonfle** | la ponte du jour, sans jamais disparaître | *les prix calculés absorbent ; régler la ponte et les œufs du départ (décidé : c'est par là qu'on équilibre, un œuf ne se coupe pas)* |
| **La spirale de la misère** | faim → bandits → embuscades → prix → faim | la chasse aux bandits, le retour des bandits, *l'impôt qui baisse quand le peuple est pauvre* |
| **Le trésor vide** | plus de paie → plus de garde → plus de protection | *renvoyer la réserve d'abord (décidé) ; vendre ce qui est libre* |
| **Les plaines, grenier unique** | toute la bonne nourriture passe par la farine | *c'est voulu (une cible stratégique) ; vérifier que le port et les montagnes survivent sans elle (recettes aux herbes)* |
| **Trop peu de places** | les naissances et les naufragés créent des journaliers sans place | **les chantiers du roi créent des places** ; **les migrations** répartissent |
| **L'ardoise déborde, ou des chaînes sans fin** | une commande en appelle une autre | une commande par besoin, des échéances, **construction par étapes** |
| **La poule ne bouge jamais** | un roi très fort la garde ; **ou une bande la garde** (elle ne la perd que par un raid) | **l'usure** (décidée) ; *régler pour qu'elle change de mains quelques fois par vie de PNJ* ; **le chef de bande, usé, la vend à un marchand** (décidé) ; *les raids contre les camps viennent en V2* |
| **La lisibilité** | 150 PNJ, des dizaines de règles | **chaque décision montre sa raison** (bulles, carnet), **le mode triche** |

### 5.4 Les trous (pas encore conçus)
- **Les équations et les chiffres** : **Claude les fixe en construisant et les vérifie en simulant** (décision de l'utilisateur : inutile de les concevoir ensemble) ; tous dans un seul fichier de réglages (§7.1).
- *Les détails qui se feront en construisant* : les dialogues, le mode triche, **les panneaux à placer sur les cartes** (à l'entrée des villes et des chemins des forêts), les sous-cartes des forêts en entier.
- *Faits* : l'interface (`16`), les objets (`17`), les cartes des villes, du comptoir et des camps.

### 5.5 La relecture 2 (après les cartes, l'interface, les objets et la poule)
> *Consigne de l'utilisateur : ne trancher ensemble que **les gros éléments de gameplay** ; ce qui se change facilement plus tard (les chiffres, les détails) se règle en construisant.*

**Corrigé sans question** (des formulations dépassées par une décision plus récente) :
- **Les herbes** ne viennent pas « que du port » : **les bandits de la forêt en cueillent aussi** (`pnj.json`) et les vendent au comptoir ; les montagnes peuvent donc s'en passer du port, en payant les bandits (S3).
- **L'ardoise** : on la lit toute la journée et le joueur peut y écrire (S8, décidé avec l'interface).
- **Le graphe des relations** est dans le carnet, pas forcément à jour (S11, décidé avec l'interface).
- **La mort une fois sur dix** vaut **dans tous les raids** (guerre et camps : « oui, tout le temps ») (S19).
- **Les sacs** existent maintenant (S4) ; les questions 6 et 10 de la première relecture sont réglées ; les trous (§5.4) remis à jour.

**Trois questions de gameplay** (*réponses de l'utilisateur en dessous*) :
| # | Ce qui ne colle pas | *Proposition de Claude* |
|---|---|---|
| 1 | **Les outils sont « au rôle »** (S1, décidé tôt), mais depuis, **on les achète avec ses œufs, on les porte dans son sac, ils s'usent et on les revend** (S4, S6, `17`). Un fermier qui devient garde : garde-t-il sa houe ? | ***Les outils sont à la personne*** *(comme tout ce qui est dans le sac) ; seuls le lieu de travail et le logement de fonction restent au rôle. Le fermier devenu garde garde sa houe, et peut la vendre.* |
| 2 | **« Qui l'obtient la possède, et le roi du royaume essaie de la racheter »**, mais aussi **« si c'est un particulier ou des bandits, il faut chercher »** : comment un roi apprend-il qu'un de ses sujets l'a, ou quelle bande l'a ? | ***Par les yeux, comme les crimes*** *: celui qui **voit ou entend** la poule (elle caquette) le sait ; un garde qui l'apprend le dit à son roi. Le roi qui ne sait pas **écrit une grande commande « retrouver la poule »** sur l'ardoise (un haut fait) ; quand il sait, **il va racheter** (un sujet) **ou il raide** (une bande). Aucune règle nouvelle : la vue, les témoins, l'ardoise, le raid.* |
| 3 | **La mort une fois sur dix « dans un raid »** : et dans **un combat ordinaire** (une embuscade, une agression en ville, le défi du chef de bande) ? | ***Seulement dans les raids*** *: ailleurs, on reste sur le MVP (0 PV = assommé ; tuer demande d'achever). Sinon, chaque bagarre de taverne deviendrait parfois un meurtre, avec le bannissement.* |

**Réponses** : 1. **les outils sont à la personne** ; sans outil, on a toujours ses mains. 2. **Pas de caquètement** (« pourquoi quelqu'un l'entendrait ? ») : **le chef de bande se promène avec la poule quand il va commercer, donc tôt ou tard ça se sait** ; **et il peut la vendre à un marchand, par usure**. 3. **La mort une fois sur dix seulement dans les raids** (« sinon c'est pénible ») ; **dormir soigne tout le monde** ; **l'herboriste vend des potions de soin**.

---

## 6. Les interactions entre systèmes (à vérifier en construisant)
| Quand ceci change… | …ceci réagit | État |
|---|---|---|
| Le moulin est cassé (raid) | farine ↓ → recettes moins bonnes → forme ↓ → récoltes ↓ → prix ↑ ; journaliers sans travail → misère → bandits | **voulu**, à doser |
| Le chemin du fer est tenu par des bandits | armuriers sans fer → armures ↑ ; maisons stade 3 impossibles → **moins de familles nombreuses** | voulu |
| Un roi s'enrichit (la poule) | chantiers → places → journaliers employés ; jalousie des autres rois → alliances, raids ; usure | voulu |
| Le peuple s'appauvrit | l'impôt baisse → trésor ↓ → réserve renvoyée → moins d'escortes → plus d'embuscades | **spirale à surveiller** |
| Un marchand est volé | il redescend (guilde → État) ; prix ↑ là où il allait ; escortes demandées sur l'ardoise | voulu |
| Le joueur ne fait pas son rôle de roi | pas de nominations, pas de chantiers ; trésor qui s'entasse | voulu (décidé) |
| Beaucoup de naissances | journaliers sans place → migrations, misère → bandits, ou chantiers du roi | voulu |
| Un capitaine meurt | chaise musicale le lendemain ; les gardes continuent leur journée | voulu |
| Un crime sur un chemin | recherché dans le royaume dont un garde l'apprend | voulu |
| Le comptoir est attaqué | interdiction de commerce pour l'attaquant ; les marchands présents défendent | voulu |

---

## 7. Le plan d'attaque pour construire

### 7.1 Comment trancher quand la conception est muette
1. **Réutiliser une règle qui existe** plutôt qu'en créer une (la leçon des brainstorms : chaque nouvelle mécanique a été retirée ou fusionnée).
2. **La règle la plus simple qui respecte les piliers**, au format **Quand · Si · Alors · Sinon**, avec **un repli**.
3. **Pas de hasard sur les conséquences** ; un peu de hasard dans les choix seulement (*exception : la mort dans un raid, S19*).
4. **Que ça se voie** : toute décision importante d'un PNJ montre sa raison (bulle, carnet, mode triche).
5. **Rien d'écrit pour une personne** : uniquement des rôles, des traits, des données.
6. **Les chiffres dans un seul fichier de réglages**, jamais dans le code.
7. **Quand un choix change une décision de l'utilisateur, le noter et le lui demander** (ne jamais réinventer en silence : la leçon des « équipes »).

### 7.2 L'ordre de construction (chaque étape se vérifie avant la suivante)
| Étape | Ce qu'on construit | Ce qu'on vérifie (mode triche, tests de simulation sans joueur) |
|---|---|---|
| 1 | **Le monde** (la carte depuis `ile.json`, le temps, les déplacements, les maisons et lieux de `pnj.json`) **et le mode triche** (suivre, accélérer, voir) | les 153 PNJ existent, se déplacent, dorment chez eux |
| 2 | **Le cerveau des PNJ** (S1) : journée, règles, priorités, réactions, missions | chacun suit sa journée ; une mission interrompue ne casse rien |
| 3 | **L'économie de base** (S3, S4, S6, S7) : récolte, outils, cuisine, faim, prix par royaume, l'œuf | **des centaines de jours sans joueur** : personne ne meurt de faim sans raison ; où va l'or |
| 4 | **Maisons, couples, naissances, morts, héritage** (S12, S13) | la population reste stable sur plusieurs vies |
| 5 | **L'ardoise, par étapes** (S8), **les places et les annonces** (S9), **le journalier** | la demande crée la production ; les places se remplissent |
| 6 | **Traits et relations** (S10, S11) | les choix mélangent traits et appréciation ; les couples se forment |
| 7 | **Les responsables** (S14) | impôt, paie, chantiers ; l'or ne s'entasse pas |
| 8 | **La loi** (S15) puis **les bandits** (S16) | crimes vus, étoiles, bannissement ; embuscades, retour des bandits ; la spirale de la misère reste bornée |
| 9 | **Les marchands et la guilde** (S17) | commerce entre royaumes, échelle de la guilde |
| 10 | **La poule, les rois** (S18), *puis en V2 la guerre (S19)* | la poule circule ; *V2 : les raids, les alliances* |
| 11 | **Le joueur dans tous les rôles** (S20) et **l'information** (S21) | un joueur neuf comprend sans explication |

### 7.3 Ce qu'on mesure en permanence (le tableau de bord du mode triche)
**Où est l'or** (trésors, guilde, bandits, particuliers) ; **la population** par royaume (naissances, morts, migrations) ; **les bandits** ; **la faim** ; **les prix** par royaume ; **les places libres** et les journaliers ; **qui tient la poule** et depuis quand.

---

## 8. La feuille de route (au lieu de l'écrémage)
**Décision de l'utilisateur : pas d'écrémage, mais une feuille de route vers la V1, puis la V2** (la V2 remplace la « v10 »). **Validée** (`feuille-de-route.md`) : * la V1 est le jeu complet sans la guerre ni la guilde (l'île, les habitants, l'économie, les familles, les gens, le pouvoir, la loi, la poule et le prologue, trois chemins vers le trône) ; la V2 ajoute la guerre (raids, capture, alliances), la guilde, les ambitions complètes, les paliers partout, les traits complets, les options du joueur, les graphismes.*

## 9. Les questions encore ouvertes
- *Aucune.* **Le rythme cible** (décidé, `feuille-de-route.md` §6.3) : **sa maison en 2 h de jeu, chevalier en 6 h, roi en 10 h** (pour un joueur qui découvre) ; **une demi-journée de marche d'un royaume à l'autre**.
