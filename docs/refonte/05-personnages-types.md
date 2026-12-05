# Les rôles et tous les PNJ (version ultime, « v10 »)

> 📌 **La synthèse `systemes.md` fait foi** : ce fichier garde l'historique des réflexions ; quand il diffère de la synthèse, c'est la synthèse qui a raison.

> S'appuie sur : le modèle des PNJ (`04-roles.md`, partie A : rôle + affaires + équipe, la relève, la mission), la vie organique (`06-vie-organique.md`), les règles de décision (`07-decisions.md` : Quand · Si · Alors · Sinon, l'ordre des besoins, les relations, les maisons). **Ce fichier fait foi pour les rôles et la nourriture** quand il diffère de `06`.
> **Rien n'est écrit pour une personne en particulier** : pas de jour fixe, pas d'objet personnel. Un PNJ = **un rôle** (ses règles) + **ses affaires** (sa maison, son outil, sa famille). Tout le reste vient des décisions.
> **Tous les PNJ de l'île** : `contenu/pnj.json` (les données) ; récapitulatif lisible et vérifié : `contenu/pnj.md` (`node scripts/pnj-recap.mjs`).
> Légende : en **gras**, les décisions de l'utilisateur ; en *italique*, les propositions de Claude ; « **V1 ?** », une simplification possible pour l'écrémage.

## 1. Les rôles en un coup d'œil (le classement de l'utilisateur)
| Famille | Rôles | Où |
|---|---|---|
| **Récoltants purs** | **fermier** (blé), **bûcheron** (bois), **carrier** (pierre), **mineur** (fer), **berger** (moutons), **pêcheur** (poisson) ; **les bandits, pour l'instant** | là où est la ressource |
| **Entre récoltant et cuisinier** | **herboriste** : il récolte lui-même (herbes, lin) **pendant une tournée en forêt**, et cuisine | **le port seulement** |
| **Cuisinier et acheteur** | **meunier** (il moud le blé et cuisine ; **le boulanger a disparu, fusionné avec lui**) | **les plaines seulement** |
| **Entre artisan et cuisinier** | **tisserand** (vêtements, et cuisine) | **les montagnes seulement** |
| **Purs artisans** | **outilleur**, **armurier**, **constructeur** (maçon et charpentier réunis) | **outilleurs : plaines seulement ; armuriers : port seulement ; constructeurs : montagnes seulement** |
| **Les autres** | marchand, tavernier, garde, intendant, **noblesse** (roi, conjoint, héritier, chevaliers), journalier | partout |

- **Chaque royaume a donc un cuisinier** : le **meunier** dans les plaines, l'**herboriste** au port, le **tisserand** dans les montagnes.
- **Tout le monde peut tout faire soi-même** (cuisiner, fabriquer un outil, bâtir) **avec ce qu'il trouve sur place, mais moins vite** que le spécialiste.
- **Retirés** : le boulanger, le maçon et le charpentier (devenus constructeur), le bailli, le saunier (plus de sel), l'enfant, la « famille royale » (devenue noblesse).

## 2. La nourriture
- **Rien ne pourrit.** **Le blé doit être moulu en farine ; le poisson et le mouton doivent être cuisinés avant d'être mangés.**
- **Les recettes** :

**Du moins nourrissant au plus nourrissant** (l'ordre de l'utilisateur) :

| Recette | Qui la fait d'habitude |
|---|---|
| 1. **poisson + herbes** | l'herboriste (port) |
| 2. **mouton + herbes** | le tisserand (montagnes) |
| 3. **farine + farine** (le pain) | le meunier (plaines) |
| 4. **farine + poisson** | le meunier, l'herboriste |
| 5. **farine + mouton** | le meunier, le tisserand |

- *Ce que ça donne* : **chaque royaume peut se nourrir** (poisson aux herbes au port, mouton aux herbes dans les montagnes, pain dans les plaines), mais **la farine des plaines nourrit mieux que tout le reste** : les plaines sont vraiment le grenier de l'île. Et les herbes ne viennent que du port : **les montagnes ont besoin du port pour cuisiner leur mouton**.

## 3. Les lieux de travail s'améliorent
- **Les rôles qui ont besoin d'un lieu pour exercer peuvent l'améliorer, en trois paliers** : le **moulin**, l'**herboristerie**, l'**atelier de tissage** (là où les trois cuisiniers cuisinent), le **bateau** du pêcheur, l'atelier de l'outilleur, la forge de l'armurier, la taverne.
- **Qui améliore** : **le travailleur lui-même, ou le constructeur des montagnes, qui le fait plus vite.** **Le constructeur s'occupe aussi des bateaux.**
- *Les champs, les coupes, la carrière et la mine ne s'améliorent pas : c'est l'outil qui fait la différence.*

## 4. Les vêtements
**Les vêtements protègent, comme une armure légère, et sont nécessaires pour une vraie armure (c'est le rembourrage).** Le tisserand les fait avec la laine (montagnes) et le lin (rapporté par l'herboriste du port). *Donc : une armure de l'armurier du port demande un vêtement du tisserand des montagnes.*

## 5. L'âge
**On naît à 10 ans et on travaille tout de suite.** **10 à 20 ans : jeune ; 20 à 40 : adulte ; 40 à 50 : vieux ; on meurt à 50 ans.** À part le mariage et les enfants (plus tard), **il n'y a aucune différence** entre les âges.
- ***Une année = deux semaines de jeu (10 jours, environ 1 h 40)*** (proposition de Claude, demandée par l'utilisateur, sujette à changement). *Ce que ça donne* :
  - une vie (de 10 à 50 ans) dure **400 jours, environ 67 heures de jeu** ;
  - sur l'île (153 PNJ), environ **une mort de vieillesse tous les 2 à 3 jours** : on voit les générations passer, sans que ce soit frénétique (*avec une année d'une semaine, ce serait une mort par jour ou presque*) ;
  - **le joueur vieillit aussi** : arrivé vers 18 ans, il meurt vers 50, après environ 53 heures de jeu. *Une piste déjà notée : continuer avec son propre enfant.*

## 6. Le patron d'un PNJ (ce qui est propre à une personne)
| Champ | Exemple | Remarque |
|---|---|---|
| Prénom, nom | Gervais Labêche | *un nom de famille parlant, avec de l'humour ; la famille le partage* |
| Genre | homme / femme | |
| Âge | 36 ans | de 10 à 49 ans |
| Royaume, lieu | plaines, hameau des moulins | |
| Rôle | fermier | ses règles sont celles du rôle (§8) |
| Grade | (seulement garde, noblesse, intendance, bande) | *une place libre va au meilleur candidat (`12-traits.md`)* |
| Maison | la maison Labêche (stade 3) | **à la personne** ; ou un logement de fonction (château, caserne, taverne, camp) |
| Lieu de travail | le champ 3, le moulin 2, la barque des Marée | **au rôle** ; s'il s'améliore, son palier (§3) |
| Famille | conjoint, parents | **le couple vit sous le même toit** |
| Outil au départ | palier 0 (à la main) à 3 | il s'use, se casse, s'améliore |
| Richesse au départ | pauvre · modeste · aisé · riche | *on la traduira en or une fois les prix fixés (l'or total est fixe)* |
| *Relations au départ* | *la famille ; le reste se construit en se côtoyant* | `07-decisions.md` §6 |

## 7. Ce que fait chaque rôle
| Rôle | Façon de travailler | Lieu de travail | Entrée → sortie | Outils | Vend à | Achète |
|---|---|---|---|---|---|---|
| **Fermier** | à son lieu | un champ | → **blé** | houe, faux | meunier, tavernier | nourriture, outils |
| **Bûcheron** | à son lieu | une coupe | → **bois** | hache | outilleur, constructeur, armurier | nourriture, outils |
| **Carrier** | à son lieu | la carrière | → **pierre** | pic | outilleur, constructeur, armurier | nourriture, outils |
| **Mineur** | à son lieu | **sa fosse** (le marécage) | → **minerai de fer** | **pelle** | armurier, outilleur, constructeur | nourriture, outils |
| **Berger** | **à son lieu** | une prairie | → **moutons** (laine, viande) | cisailles, houlette | tisserand, meunier | nourriture, outils |
| **Pêcheur** | à son lieu | **son bateau** (palier 1 à 3) | → **poisson** | filet | herboriste, meunier | nourriture, outils |
| **Herboriste** | **une tournée en forêt** | l'herboristerie (s'améliore) | → **herbes, lin** ; poisson (+ farine) + herbes → **plats** | serpe | tout le monde ; le lin au tisserand | poisson, farine |
| **Meunier** | à son lieu | le moulin (s'améliore) | blé → **farine** ; farine (+ poisson, + mouton) → **plats** | *la meule* | tout le monde | blé, poisson, mouton |
| **Tisserand** | à son lieu | l'atelier (s'améliore) | laine + lin → **vêtements** ; mouton (+ farine) + herbes → **plats** | métier à tisser | tout le monde ; vêtements à l'armurier | laine, lin, mouton, herbes, farine |
| **Outilleur** | tenir boutique | l'atelier (s'améliore) | bois (+ pierre, + fer) → **outils** des trois paliers | scie, marteau | tout le monde, marchands | bois, pierre, fer |
| **Armurier** | tenir boutique | la forge (s'améliore) | bois + pierre + fer + **vêtement** → **armes, armures** | marteau | gardes, nobles, bandits, marchands | bois, pierre, fer, vêtements |
| **Constructeur** | **de chantier en chantier** | les chantiers | bois (+ pierre, + fer) → **maisons**, **lieux de travail**, **bateaux** | burin, truelle, scie | tout le monde | bois, pierre, fer |
| **Marchand** | une tournée | les places, les chemins | achète bas → revend haut | sa mule | là où c'est cher | là où c'est bon marché |
| **Tavernier** | tenir boutique | la taverne (s'améliore) | blé → **bière** ; **lits à louer** ; **embauche des journaliers** | *tonneaux* | tout le monde | blé, plats |
| **Garde** | à son lieu ou une tournée | une porte, une ronde, le trésor | — (payé par le trésor) | arme, armure | — | nourriture, équipement |
| **Intendant** (et clerc) | siéger | l'intendance | l'impôt → la paie de la garde, les achats du royaume | — | les maisons, terrains, champs et bateaux libres | ce qui manque au royaume |
| **Noblesse** | siéger (le roi), escorter (les chevaliers) | la cour | — (vit du trésor) | arme, armure | — | — |
| **Bandit** | à son lieu | son camp | **pour l'instant, il récolte et vend comme tout le monde** : herbes (forêt noire), poisson (lac du volcan), moutons (petit massif) | arme | *à voir* | nourriture, armes |
| **Journalier** | — | là où on l'embauche | son temps → de l'or | à la main | — | nourriture, un lit à la taverne |

## 8. Les grades (seulement là où il y a une hiérarchie)
> **Correction de l'utilisateur** : l'« équipe » avec un patron pour les métiers n'a jamais été validée (l'idée d'équipe venait à l'origine des groupes d'amitié de la v0.2). **Les métiers n'ont ni équipe, ni patron, ni grade** : chacun travaille à son lieu de travail. Ce qui différencie deux fermiers, ce sont **leurs traits** (`12-traits.md`).

| Groupe | Grades |
|---|---|
| La noblesse | roi → héritier → conjoint → chevaliers |
| L'intendance | intendant → clerc |
| La garde | capitaine → sergents → gardes → recrues |
| Une bande | chef → bandits |
| *La guilde des marchands* | *membres (pas de grade, pour l'instant)* |

## 9. Les règles propres à chaque rôle (*propositions*, en plus des décisions communes)
Toutes au format **Quand · Si · Alors · Sinon** ; « → » renvoie à la règle suivante.

**Les récoltants** (fermier, bûcheron, carrier, mineur, berger, pêcheur)
- *Le soir · s'il a récolté · alors il vend à qui paie le mieux* (le blé au meunier, le poisson à l'herboriste…) *· sinon il garde (rien ne pourrit).*
- *Berger : chaque matin · si le troupeau est assez grand · alors il tond (laine) ou vend un mouton (viande) · sinon il le laisse grandir.*

**L'herboriste** (l'exception)
- **Dans la journée, il fait une tournée en forêt et récolte lui-même herbes et lin** (personne ne lui en vend). *Le soir · alors il cuisine (poisson + herbes, farine + poisson) et vend ses plats, ses herbes et son lin.*

**Les cuisiniers** (meunier, herboriste, tisserand)
- *Le matin · s'il a de quoi cuisiner · alors il fait d'abord les meilleures recettes qu'il peut · sinon → il va acheter ce qui lui manque.*
- *Toute la journée · si un client se présente · alors il vend au prix du royaume.*
- *Tout le monde peut cuisiner chez soi, plus lentement* : *si le plat coûte plus cher que le temps qu'il perdrait, il cuisine lui-même.*

**Les artisans** (outilleur, armurier, constructeur)
- *Le matin · si une commande attend (un outil, une armure, un chantier) · alors il la fait · sinon il fabrique pour le stock (que le marchand rachète).*
- ***Le constructeur : si un chantier le paie, même loin, alors il s'y rend*** (maisons, lieux de travail, bateaux).

**Le marchand**
- **Il achète aux artisans et va revendre dans une autre ville.** *Le matin · si un bien est bien moins cher ici qu'ailleurs (ce qu'il a vu lors de ses derniers passages) · alors il l'achète et part vers la ville où il se vend le mieux (**un peu de hasard** entre deux destinations proches) · sinon il vend à son étal.*
- *Avant de partir · si son chemin passe près d'un camp et qu'il peut payer · alors il cherche une escorte (un garde, un journalier, le joueur) · sinon il part seul.*

**Le tavernier**
- **On vient chez lui embaucher les journaliers, et il les loge.** *Le matin · si un patron cherche des bras · alors le tavernier lui envoie un journalier pour la journée (une mission) · sinon les journaliers récoltent à la main pour vendre.*
- *Le soir · s'il reste des lits · alors il les loue.*

**La garde**
- **Le capitaine : s'il a beaucoup de gardes, il escorte les marchands ; s'il en a peu, il protège le trésor.**
- *Chaque matin, le capitaine affecte les gardes aux postes (portes, rondes, trésor) ; une escorte vide un poste (et ça se voit).*

**L'intendant** (il reprend les tâches de l'ancien bailli)
- **Si le peuple est pauvre, il baisse l'impôt ; s'il est riche, il l'augmente.**
- *Il paie la garde chaque matin.*
- ***Il attribue ce qui est libre** (les champs, les bateaux, les maisons des morts sans héritier, les terrains) à qui les demande et peut payer : un nouveau venu, un journalier, un jeune, le joueur.* (**On pourrait aussi confier ça au tavernier, au capitaine ou au roi.**)

**La noblesse** : **le roi s'écrira plus tard, et clairement en lien avec les poules.** *Les chevaliers escortent le roi et partent en mission.*

**Les bandits** : **pour l'instant, ils récoltent et vendent comme tout le monde** (forêt noire : herbes ; lac du volcan : poisson ; petit massif : moutons). **Le reste viendra avec la séance « hors-la-loi, crimes, justice ».** *La faim peut toujours pousser quelqu'un à rejoindre une bande.*

**Le journalier** : *il dort à la taverne et prend la mission du jour que le tavernier lui trouve ; si une place du bas se libère (apprenti, ouvrier, recrue), il la demande.*

## 10. Si le joueur joue ce rôle
| Rôle | Comment l'obtenir | Ce que ça rapporte |
|---|---|---|
| **Journalier** | **c'est le début du jeu : aider au travail, dormir à la taverne** | du travail à la journée, et l'accès aux places libres |
| Récoltant | acheter un lieu de travail à l'intendant (un champ, un bateau), ou être embauché comme ouvrier | ce qu'on récolte, à vendre |
| Cuisinier, artisan | être apprenti d'un maître (et apprendre), puis compagnon, puis maître ; ou racheter un atelier | de l'or, un savoir-faire |
| Marchand | acheter une mule et des marchandises | les écarts de prix entre royaumes |
| Garde | être engagé comme recrue par le capitaine (une place libre) | une paie, un lit à la caserne, l'équipement |
| Bandit, intendant, noblesse | *séances sur les hors-la-loi et sur les ambitions* | |
- *Comment marchent les missions du journalier : à discuter.*

## 11. Le peuplement de l'île (détail : `contenu/pnj.md`)
**153 PNJ, 62 maisons ou logements, 17 lieux de travail améliorables.**

| | Plaines (51) | Montagnes (45) | Port (38) | Hors des royaumes (19) |
|---|---|---|---|---|
| Ce qui les caractérise | **le grenier et les outils** : 13 fermiers, 7 meuniers-cuisiniers, 4 bûcherons, 4 outilleurs | **l'armée et la pierre** : 16 gardes, 4 chevaliers, 5 constructeurs, 3 carriers, 7 bergers, 2 tisserands-cuisiniers | **le fer et la mer** : 9 pêcheurs, 6 mineurs, 3 armuriers, 3 herboristes-cuisiniers ; 7 gardes très bien équipés | 3 bandes de 5 ; le village marchand (aubergiste, marchands itinérants) |

*Comment le recensement a été fait* :
- **Les couples vivent en maison de stade 2 au moins, et les jeunes qui vivent chez leurs parents en stade 3** (la règle des maisons) ; un parent a au moins 10 ans de plus que son enfant.
- Les anciens enfants ont **entre 11 et 13 ans** et travaillent comme apprentis.
- **Quatre maisons à vendre au départ** (deux dans les plaines, une dans chaque autre royaume).
- Les journaliers dorment à la taverne ; les gardes à la caserne ; les cours au château, dans la salle du trône ou sur le grand navire ; les bandits dans leur camp.
- **Les noms ont été adaptés aux nouvelles fonctions** (*la bûcheronne Souche, les herboristes Serpolet, le mineur Grisou, les pêcheurs Bigorneau et Goémon…*).

## 12. Les brainstorms à faire (décision de l'utilisateur)
1. **Les bandits, les lois et la justice** : où et comment les bandits vendent, volent, recrutent ; ce qui est un crime ; ce qui se passe ensuite.
2. **Les missions journalières et la taverne** : comment le tavernier distribue le travail, ce que le joueur voit, comment le journalier monte.
3. **L'organicité du royaume** : qui attribue ce qui est libre (champs, bateaux, maisons), qui décide quoi dans un royaume (intendant, capitaine, roi), le lien avec les poules.
