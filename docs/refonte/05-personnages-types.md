# Les rôles et tous les PNJ (version ultime, « v10 »)

> Réécrit avec tout ce qui a été décidé : le modèle des PNJ (`04-roles.md`, partie A : rôle + affaires + équipe, la relève, la mission), la vie organique (`06-vie-organique.md` : besoins, moyens, ressources, paliers, artisans), les règles de décision (`07-decisions.md` : Quand · Si · Alors · Sinon, l'ordre des besoins, les relations, les maisons).
> **Rien n'est écrit pour une personne en particulier** : pas de jour fixe, pas d'objet personnel. Un PNJ = **un rôle** (ses règles) + **ses affaires** (sa maison, son outil, sa famille). Tout le reste vient des décisions.
> **Tous les PNJ de l'île** sont dans `contenu/pnj.json` (les données) ; leur récapitulatif lisible et vérifié est `contenu/pnj.md` (généré par `node scripts/pnj-recap.mjs`).
> Légende : en **gras**, les décisions de l'utilisateur ; en *italique*, les propositions de Claude ; « **V1 ?** », une simplification possible pour l'écrémage.

## 0. ⚠️ Décisions de l'utilisateur à intégrer (la suite du fichier et `contenu/pnj.json` seront mis à jour après les questions)
- **Pas de boulanger.** **L'herboriste seulement au port, le tisserand seulement dans les montagnes, le meunier seulement dans les plaines**, « et les trois cuisines ».
- **Cuisiner demande des herbes.** **On oublie que les choses pourrissent** ; **le poisson et le mouton doivent être cuisinés avant d'être mangés.**
- **L'herboriste rapporte du lin et des plantes**, pour les vêtements et pour la cuisine. **C'est l'exception** : il fait **une tournée en forêt** dans la journée, là où les récoltants ne lui vendent rien.
- **Maçon et charpentier, c'est redondant** : un seul rôle de **constructeur**.
- **Pas de bailli** : ses responsabilités vont à quelqu'un d'autre.
- **Pas d'enfants** : **tout le monde naît à 10 ans et travaille tout de suite** ; jeune adulte, puis adulte, sans autre différence (sauf, plus tard, le mariage et les enfants).
- **« Famille royale » n'est pas un rôle** : on garde **« noblesse »**.
- **Les artisans, tranché** : **des outilleurs seulement dans les plaines, des armuriers seulement au port, des constructeurs seulement dans les montagnes.** On peut toujours tout faire soi-même avec quelqu'un du coin, mais moins vite. **Pareil pour la cuisine.**
- **Les rôles qui ont besoin d'un lieu peuvent l'améliorer** (palier 1, 2, 3) : le bateau du pêcheur, l'endroit où l'on cuisine, le moulin…
- **Les bandits, pour l'instant, simples : ils commercent comme tout le monde.** Ceux de la forêt noire vendent des produits d'herboriste, ceux du volcan du poisson, ceux des montagnes des moutons. Le reste viendra avec la séance « hors-la-loi, crimes, justice ».
- **Le roi** : plus tard, **clairement lié aux poules**.
- **Le berger reste à son lieu** (pas de tournée).
- **Le tavernier s'occupe des journaliers.**
- **Le classement des rôles** :
  - récoltants purs : fermier, bûcheron, carrier, mineur, berger (et les bandits, pour l'instant) ;
  - entre récoltant et cuisinier : l'herboriste ;
  - cuisiniers et acheteurs : le meunier ;
  - entre artisan et cuisinier : le tisserand ;
  - purs artisans : armurier, constructeur, outilleur.

## 1. Le patron d'un PNJ (ce qui est propre à une personne)
| Champ | Exemple | Remarque |
|---|---|---|
| Prénom, nom | Gervais Labêche | *un nom de famille parlant, avec de l'humour ; la famille le partage* |
| Genre | homme / femme | |
| Âge | enfant · jeune · adulte · vieux | l'enfant grandit ; *le vieux finit par mourir* |
| Royaume, lieu | plaines, hameau des moulins | |
| Rôle | fermier | ses règles sont celles du rôle (§3) |
| Équipe, grade | la ferme Labêche, patron | **la relève = le suivant dans l'équipe** |
| Maison | la maison Labêche (stade 3) | **à la personne** ; ou un logement de fonction (château, caserne, taverne, camp) |
| Lieu de travail | le champ 3 | **au rôle** : il passe à la relève |
| Famille | conjoint, parents | **le couple vit sous le même toit** |
| Outil au départ | palier 0 (à la main) à 3 | il s'use, se casse, s'améliore |
| Richesse au départ | pauvre · modeste · aisé · riche | *on la traduira en or une fois les prix fixés (l'or total est fixe)* |
| *Relations au départ* | *la famille ; le reste se construit en se côtoyant* | `07-decisions.md` §6 |

## 2. Le patron d'un rôle (ce que partagent tous ceux qui ont ce rôle)
| Champ | Ce qu'on y met |
|---|---|
| Façon de travailler | à son lieu de travail · tenir boutique · faire une tournée · siéger |
| Lieu de travail | le type de lieu (un champ, un moulin, une forge…) |
| Entrée → sortie | ce qu'il consomme → ce qu'il produit |
| Outils | lesquels (trois paliers ; on peut toujours travailler **à la main**, plus lentement) |
| Vend à / achète à | ses clients et ses fournisseurs |
| Équipe et grades | du chef au plus bas |
| Règles propres | ce qui s'ajoute aux décisions communes (`07-decisions.md`), au format **Quand · Si · Alors · Sinon** |
| Si le joueur le joue | comment l'obtenir, ce que ça rapporte |

## 3. Les rôles

### 3.1 Ce que fait chaque rôle
| Rôle | Façon | Lieu de travail | Entrée → sortie | Outils | Vend à | Achète |
|---|---|---|---|---|---|---|
| **Fermier** | à son lieu | un champ | → **blé** (*et lin*) | houe, faux | meunier, tavernier (*tisserand*) | nourriture, outils |
| **Bûcheron** | à son lieu | une coupe (un bois) | → **bois** | hache | charpentier, maçon, forgeron, chantiers | nourriture, outils |
| **Carrier** | à son lieu | la carrière | → **pierre** | pic | maçon, outilleurs, chantiers | nourriture, outils |
| **Mineur** | à son lieu | la mine | → **minerai de fer** | pioche | forgeron | nourriture, outils |
| **Pêcheur** | à son lieu | la mer, la crique, le lac | → **poisson** (se gâte vite) | filet ; **son bateau** | boulanger, tavernier, tout le monde | nourriture, bateau |
| **Berger** | une tournée | une prairie | → **moutons** : **laine**, **viande** | cisailles, houlette | tisserand ; boulanger, tavernier | nourriture, outils |
| *Saunier* | à son lieu | les marais salants (côte) | → **sel** | râteau | pêcheurs, boulangers, marchands | nourriture |
| *Herboriste* | une tournée | les bois et les forêts | → **herbes** → **remèdes** | serpe | les malades | nourriture |
| **Meunier** | à son lieu | un moulin | blé → **farine** | *la meule (le moulin)* | boulanger, tout le monde | blé |
| **Boulanger** | tenir boutique | la boulangerie | farine (+ poisson, + mouton) → **pain, chaussons** | *le four* | tout le monde | farine, poisson, mouton |
| **Tavernier** | tenir boutique | la taverne | blé → **bière** ; **lits à louer** ; repas | *tonneaux* | tout le monde | blé, nourriture |
| *Tisserand* | tenir boutique | son atelier | laine, lin → **vêtements** | métier à tisser | tout le monde | laine, lin |
| **Charpentier** | tenir boutique | son atelier | bois → **outils de palier 1**, **barques**, chantiers de bois | scie | tout le monde, marchands | bois |
| **Maçon** (bâtisseur) | une tournée (de chantier en chantier) | les chantiers | bois + pierre → **outils de palier 2**, **chantiers de pierre** | burin, truelle | tout le monde | bois, pierre |
| **Forgeron** (armurier) | tenir boutique | la forge | bois + pierre + fer (*+ charbon*) → **outils de palier 3**, **armes**, **armures**, *ferrures des maisons* | marteau | tout le monde, gardes, marchands | bois, pierre, minerai |
| **Marchand** | une tournée | les places, les chemins | achète bas → revend haut | sa mule | là où c'est cher | là où c'est bon marché |
| **Garde** | à son lieu ou une tournée | une porte, une ronde, le trésor | — (payé par le trésor) | arme, armure | — | nourriture, équipement |
| **Chevalier** | une tournée | auprès du roi, les escortes | — (payé par le trésor) | arme, armure | — | nourriture, équipement |
| **Intendant** (et clerc) | siéger | l'intendance | l'impôt → la paie de la garde, les achats du royaume | — | les maisons et terrains du royaume | ce qui manque au royaume |
| **Roi** | siéger | le trône | *à écrire (les guerres, la poule)* | arme | — | — |
| **Famille royale** | siéger | la cour | — (vit du trésor) | — | — | — |
| **Bailli** | siéger | son hameau | — | — | les champs et maisons libres du hameau (au nom du royaume) | — |
| **Bandit** | une tournée (la nuit) | un chemin, le camp | **le vol** ; *la bande du lac pêche aussi* | arme | au marchand qui ne pose pas de questions | nourriture, armes |
| **Journalier** | — | là où on l'embauche | son temps → de l'or | à la main | — | nourriture, un lit |
| **Enfant** | — | aide ses parents | — | — | — | — |

### 3.2 Les équipes et les grades (du chef au plus bas ; la relève est le suivant)
| Équipe | Grades |
|---|---|
| La cour | roi → héritier → conjoint → chevaliers |
| L'intendance | intendant → clerc |
| La garde | capitaine → sergents → gardes → recrues |
| Un atelier (boulangerie, forge, taverne, charpenterie, maçonnerie, tissage) | maître → compagnon → apprenti |
| Une exploitation (ferme, moulin, barque, coupe, carrière, mine, bergerie, saline) | patron → ouvrier → apprenti |
| Une caravane | maître marchand → apprenti |
| Une bande | chef → lieutenant → bandits |
| Un hameau | le bailli (*sa relève : le plus ancien du hameau*) |

### 3.3 Les règles propres à chaque rôle (*propositions*, en plus des décisions communes)
Toutes au format **Quand · Si · Alors · Sinon** ; « → » renvoie à la règle suivante.

**Les récoltants** (fermier, bûcheron, carrier, mineur, pêcheur, berger, saunier, herboriste)
- *Le soir · s'il a récolté · alors il vend au transformateur qui paie le mieux* (le blé au moulin, le bois au charpentier…) *· sinon il garde (sauf le poisson, qui se gâte sans sel : il le brade).*
- *Berger : chaque matin · si le troupeau est assez grand · alors il tond (laine) ou il abat un mouton (viande) · sinon il le laisse grandir.*

**Les transformateurs** (meunier, boulanger, tavernier, tisserand)
- *Le matin · s'il a de quoi transformer · alors il transforme (le boulanger fait d'abord les meilleures recettes : chausson au mouton, au poisson, puis pain) · sinon → il va acheter sa matière chez les récoltants.*
- *Toute la journée · si un client se présente · alors il vend au prix du royaume.*
- *Tavernier : le soir · s'il reste des lits · alors il les loue (journaliers, voyageurs, le joueur).*

**Les artisans** (charpentier, maçon, forgeron)
- *Le matin · si une commande attend (un outil, une arme, un chantier) · alors il la fait · sinon il fabrique pour le stock (que le marchand rachète).*
- ***Maçon : si un chantier le paie, même loin, alors il s'y rend** (c'est comme ça que les bâtisseurs voyagent, voir `06-vie-organique.md` §12).*

**Le marchand**
- **Il achète aux artisans et va revendre dans une autre ville.** *Le matin · si un bien est bien moins cher ici qu'ailleurs (ce qu'il a vu lors de ses derniers passages) · alors il l'achète et part vers la ville où il se vend le mieux (**un peu de hasard** entre deux destinations proches) · sinon il vend à son étal.*
- *Avant de partir · si son chemin passe près d'un camp de bandits et qu'il peut payer · alors il cherche une escorte (un garde libre, un journalier, le joueur) · sinon il part seul.*

**La garde**
- **Le capitaine : s'il a beaucoup de gardes, il escorte les marchands ; s'il en a peu, il protège le trésor.**
- *Chaque matin, le capitaine affecte les gardes aux postes (portes, rondes, trésor) ; une escorte vide un poste (et ça se voit).*
- *Le garde : il est payé chaque matin par l'intendant ; il améliore son arme et son armure comme un paysan son outil.*

**L'intendant**
- **Si le peuple est pauvre, il baisse l'impôt ; s'il est riche, il l'augmente.**
- *Il paie la garde chaque matin ; il revend les maisons des morts sans héritier et les terrains libres (`07-decisions.md` §7).*
- *V10 : si le royaume manque d'une matière (de la farine dans les montagnes), il l'achète aux marchands.*

**Le roi** : **à écrire plus tard, sans doute avec les guerres et la poule aux œufs d'or.**

**Le bailli**
- *Si un champ, une barque ou une maison du hameau est libre · alors il les attribue (au nom du royaume) à qui les demande et peut payer : un nouveau venu, un journalier, un enfant devenu adulte, le joueur.*

**Les bandits**
- *La nuit · si un voyageur passe sur leur chemin et que son escorte est plus faible que la bande · alors ils l'attaquent · sinon ils le laissent passer.*
- *Les bandits des montagnes : ils réclament un péage ; si on refuse, ils attaquent.*
- *Les bandits du lac : ils pêchent, et volent surtout quand le poisson ne suffit pas.*
- **La faim fait des bandits** : *si un affamé arrive au camp · alors la bande l'accepte.*

**Le journalier**
- *Le matin · si un patron a plus de travail que de bras et de quoi payer · alors il embauche un journalier pour la journée (une mission) · sinon le journalier récolte à la main (bois mort, pêche à la ligne) pour vendre.*
- *Si une place du bas se libère (apprenti, ouvrier, recrue) · alors il la demande.*

**L'enfant**
- *Il aide ses parents ; il devient adulte au bout d'un certain temps* (durée à fixer) ; *alors il prend la maison vide de la famille, ou une place libre.*

### 3.4 Si le joueur joue ce rôle
| Rôle | Comment l'obtenir | Ce que ça rapporte |
|---|---|---|
| Récoltant (fermier, pêcheur…) | **acheter un lieu de travail** au bailli (un champ, une barque), ou être embauché comme ouvrier | ce qu'on récolte, à vendre |
| Transformateur, artisan | **être apprenti d'un maître** (et apprendre), puis compagnon, puis maître ; ou racheter un atelier | de l'or, et un savoir-faire |
| Marchand | acheter une mule et des marchandises | les écarts de prix entre royaumes |
| Garde | être engagé comme recrue par le capitaine (une place libre) | une paie chaque matin, un lit à la caserne, l'équipement |
| Bandit | être accepté par une bande | le butin |
| Journalier | **c'est le début du jeu** | du travail à la journée, et l'accès aux places libres |
| Intendant, chevalier, roi | *séance sur les ambitions* | |

## 4. Le peuplement de l'île
**153 PNJ et 62 maisons ou logements** (`contenu/pnj.md` pour le détail) :

| | Plaines | Montagnes | Port | Hors des royaumes |
|---|---|---|---|---|
| Personnes | 52 | 45 | 37 | 19 (3 bandes de 5, le village marchand) |
| Leur particularité | **le grenier** : fermiers, meuniers, bûcherons | **l'armée et la pierre** : 16 gardes, 4 chevaliers, maçons, carriers, bergers | **le fer et la mer** : forgerons, pêcheurs, mineurs ; peu de gardes, très bien équipés (palier 3) | les marchands itinérants y vivent |

*Comment le recensement a été fait* :
- **Les couples vivent en maison de stade 2 au moins, les foyers avec enfants en stade 3** (la règle des maisons). Au départ, **les enfants ne sont donc que chez les plus aisés** (6 enfants sur l'île). *Les autres familles en auront en s'enrichissant.*
- **Chaque royaume a quelques artisans de chaque matière, mais plus de ceux de la sienne** (validé, `06-vie-organique.md` §12).
- **Quatre maisons à vendre au départ** (deux dans les plaines, une dans chaque autre royaume), pour le joueur et les nouveaux venus.
- Les journaliers dorment à la taverne (un lit loué) ; les gardes à la caserne ; les cours au château, dans la salle du trône ou sur le grand navire ; les bandits dans leur camp.

## 5. Ce qui a disparu des anciennes listes
- **Les jours fixes** (« le jour 1, la collecte ») et **les objets personnels** (« l'épée de son grand-père ») : remplacés par des décisions.
- **Les figurants** : tous les PNJ sont des PNJ à part entière.
- *La guilde des voleurs* : **les citoyens sont honnêtes ; le vol est l'affaire des bandits.**
- *L'éleveuse de poules* : **pas de poules ordinaires ; la poule aux œufs d'or viendra plus tard.**
- *Le mendiant* : ce n'est plus un rôle, c'est un état (quelqu'un qui a faim et rien).
- *Le crieur* : mis de côté (voir les questions).

## 6. Questions
1. **Le peuplement** (153 PNJ, la répartition par royaume) : trop, pas assez ?
2. **Les enfants seulement chez les aisés au départ** (conséquence de la règle des maisons) : c'est voulu ?
3. **Le crieur** : on le garde (il annonce les nominations, les maisons à vendre, les prix) ?
4. **Saunier, herboriste, tisserand** : ils correspondent au sel, aux herbes et au lin de la v10 ; à quoi servent exactement les vêtements (le froid, le rang, le déguisement) ?
5. **Le roi** : on l'écrit avec les guerres et la poule, plus tard ?
