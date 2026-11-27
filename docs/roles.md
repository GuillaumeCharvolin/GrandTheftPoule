# Rôles, charges, demandes et opinions

> Proposition de Claude après la question 34, à valider. Remplace les routines « par personne » de l'incrément 1.

## 0. Vocabulaire (Q40-Q41)

| Terme | Définition | Exemples |
|---|---|---|
| **Rôle** | Le **métier**, le comportement de base (schedule, savoir-faire, apparence). Dans le code : `cls`. | courtisan, garde, herboriste, aubergiste, fermier, bûcheron, saunier, marchand, sans métier |
| **Charge** | Un **changement de comportement** à l'intérieur du rôle : des **devoirs** (ce que la charge fait d'elle-même) et des **actions dédiées**, plus un **insigne visible**. **Une seule charge par personne.** Donnée par une autorité, ou héritée pour le roi. Peut être vacante. | roi 👑 (manteau rouge), capitaine (panache), collecteur (sacoche), messager (besace) |
| **Mission** | Une tâche **temporaire**, généralement **confiée par quelqu'un qui a une charge**. | escorter le collecteur ; prendre un poste de garde |
| **Rang** | **Calculé**, jamais stocké : le plus haut entre celui du rôle et celui de la charge. Dans les demandes compte le **rang perçu** (ce que l'autre sait de toi + ce que tu portes). | hors-la-loi < étranger < paysan < artisan < garde < noble < roi |
| **Attributs** | Ce à quoi le schedule fait référence. | sa maison, son lieu de travail, son poste de garde, ses liens |

- Il n'y a **pas de charge « héritier »** : à la mort du roi, la couronne passe à un de ses **enfants** encore en vie (lien de famille). Sans enfant, le trône est vide.
- Devoirs actuels des charges : le roi nomme aux charges vacantes ; le capitaine pourvoit les postes ; le collecteur fait la collecte (et confie des missions d'escorte) ; le messager porte la lettre du roi.
- Actions dédiées du joueur quand il a une charge : à faire avec le menu « Parler » (incrément 4).

## 1. Principes

- **Le rôle définit tout.** Un PNJ n'a pas de comportement écrit à la main : il applique le **schedule de son rôle**.
- Le schedule d'un rôle **ne change pas**, mais il a des **bifurcations** : tirées au hasard (« 50 % de chances d'aller à la taverne ») ou conditionnelles (« si deux gardes ont accepté de m'escorter… »).
- Le schedule ne parle jamais d'un lieu précis, il parle des **attributs** de la personne : *sa maison*, *son champ*, *son poste*, *son supérieur*. Les attributs sont fixés au départ (fichier des habitants) et peuvent changer en jeu (nomination, mariage, déménagement).
- Les **charges** (collecteur, capitaine, messager, garde de la porte…) sont des rôles confiés par une autorité. Elles peuvent être **vacantes**.
- Chaque sous-action qui implique quelqu'un d'autre est **la responsabilité d'un rôle**, qui doit **la demander** en allant parler à la personne. La demande peut être **refusée**.

## 2. Attributs d'un personnage

| Attribut | Exemple |
|---|---|
| `maison` | la ferme de Josse |
| `lieuDeTravail` | sa parcelle de champ, son poste de garde, la boutique |
| `superieur` | le capitaine pour un garde, le roi pour le collecteur |
| `charges` | collecteur d'impôt, garde de la porte (jour)… |
| `foyer` | les personnes qui vivent sous son toit (pour l'impôt) |
| `liens` | époux, parent, ami, rival… (écrits à la main) |
| `opinions` | ce qu'il pense de chaque personne qu'il connaît |

## 3. Les demandes

Une demande, c'est le verbe **Demander** : le même pour le joueur, les PNJ et les Jokers.

1. Le demandeur **va physiquement voir** la personne (ça prend du temps, ça se voit).
2. La personne répond **oui ou non** selon :

> **opinion** qu'elle a du demandeur + **devoir** (le demandeur est son supérieur ?) + **écart de rang** − **coût** de la demande − **occupation** (elle dort, elle travaille, elle est en combat)

3. Un refus fait un peu baisser l'opinion du demandeur envers celui qui refuse.

Types de demandes du MVP : *m'escorter*, *payer l'impôt*, *prendre un poste*, *accepter une charge*, *porter un message*, et plus tard toutes les demandes du joueur (menu Parler).

## 4. Opinions (version simple)

- Un nombre de **−100 à +100** par paire de personnes, lu en paliers : **hostile** (< −50), **méfiant** (< −10), **neutre**, **amical** (> 10), **loyal** (> 50). On n'affiche jamais le chiffre.
- **Point de départ** : les liens (époux +60, parent/enfant +50, ami +40, frère/sœur +40, oncle/neveu +30, rival −40) et des biais de classe (même classe +10, tout le monde respecte le roi +20, les gardes se méfient des étrangers −10).
- **Ce qui la fait bouger** :

| Cause | Effet sur l'opinion envers l'auteur |
|---|---|
| L'avoir **vu** voler | −20 (−35 si c'est moi ou un proche la victime) |
| L'avoir vu agresser | −40 |
| L'avoir vu tuer ou empoisonner | −80 |
| L'avoir **entendu dire** (rumeur) | la moitié |
| Un service rendu, un cadeau | +5 à +20 |
| Un refus | −5 |

## 5. Les rôles du village

Notation : 🎲 = bifurcation au hasard, ❓ = bifurcation conditionnelle, 🗣️ = demande faite à quelqu'un.

### Fermier · Bûcheron · Saunier
- Attributs : `maison`, `lieuDeTravail` (sa parcelle, sa coupe, son bassin de sel).
- 6 h → se lever. 7 h–18 h → travailler à son lieu de travail.
  - Fermier, jour 3 (marché) : le matin, vendre son blé sur la place.
- 18 h → 🎲 50 % taverne, sinon dîner chez lui. Jour 5 : 🎲 90 % fête.
- 22 h → dormir chez lui.

### Herboriste (maître / apprenti) · Aubergiste
- Attributs : `maison`, `lieuDeTravail` (la boutique, la taverne).
- Journée : tenir la boutique (le maître vend ; l'apprenti prépare). Aubergiste : sert jusqu'à minuit.
- Soir : maître 🎲 20 % taverne ; apprenti 🎲 60 % taverne.

### Garde (charge, nommé par le capitaine)
- Attributs : `maison` (la caserne), `poste` (porte-jour, porte-nuit ou patrouille), `superieur` (le capitaine).
- Schedule selon son poste ; repos le reste du temps (🎲 50 % taverne le soir).
- ❓ S'il a accepté une demande d'**escorte**, il suit la personne escortée jusqu'à la fin de la mission, puis reprend son poste.
- Jour 4 au soir : réunion à la caserne.

### Capitaine (charge, nommé par le roi)
- Comme un garde, en patrouille.
- 🗣️ Responsabilité : si un **poste est vide** (garde mort, absent ou parti), il demande à un autre garde de le prendre. S'il n'y a plus de gardes, il demande à un paysan qu'il estime de **devenir garde**.
- 🗣️ Jour 4 : il préside la réunion (il recueille ce que savent les gardes ; l'usage complet arrive avec la justice).

### Collecteur d'impôt (charge, nommé par le roi)
- Attributs : `maison`, liste des foyers à visiter.
- Jour 1, 8 h : 🗣️ il va à la caserne et **demande à deux gardes de l'escorter**. Il attend au plus une demi-heure. ❓ Pas assez de volontaires → il part avec ceux qu'il a, ou seul.
- 8 h 30–12 h : tournée des foyers. 🗣️ À chaque foyer, il **demande l'impôt** au chef de famille (qui peut refuser s'il n'aime pas le collecteur, ou s'il n'a pas l'or).
- 12 h : il dépose l'or au trésor. Le reste de la semaine : tient les comptes au château.

### Messager (charge, nommé par le capitaine)
- Jour 2, 7 h : 🗣️ le roi lui **confie un message** (une lettre, objet réel). Il part vers l'est par le pont, revient le soir et remet la réponse au roi.
- Autres jours : attend les ordres dans la cour.

### Roi
- Journée au trône, dîner à 19 h dans la grande salle.
- 🗣️ Responsabilités :
  - Jour 2, 7 h : confier le message au messager.
  - **Charge vacante** (collecteur, capitaine, messager) : dès qu'il **apprend** que le titulaire est mort ou parti, il demande au candidat éligible qu'il estime le plus d'accepter la charge.

### Héritière, Nobles, Marchand
- Inchangés pour l'instant : promenade, comptes, étal le jour du marché.

## 6. Ce que ça permet au joueur

- **Isoler** le collecteur : le brouiller avec les gardes → aucun ne l'escorte → il traverse le pont seul.
- **Éloigner** quelqu'un : vanter ses mérites au capitaine → il est nommé garde de nuit → sa maison est vide la nuit.
- **Créer une vacance** puis **prendre la place** : éliminer le collecteur, se faire apprécier du roi, accepter la charge.
- **Faire échouer l'impôt** : monter les paysans contre le collecteur, qui essuie des refus.

## 7. Limites du système (analyse, Q35)

| # | Limite | Risque | Parade proposée |
|---|---|---|---|
| 1 | **L'absence n'est pas un événement** | Si personne n'a vu le collecteur mourir, le roi ne l'apprend jamais → charge vacante pour toujours | Les rôles ont des **attentes** (« l'impôt arrive au trésor le jour 1 à midi »). Une attente non remplie crée un fait (« le collecteur n'est pas revenu ») et déclenche une demande d'enquête. |
| 2 | **Conflits d'obligations** | Un garde est à la fois à son poste, sollicité pour une escorte et appelé par le capitaine | Une **pile de priorités** unique : survie > combat > mission acceptée > charge > schedule > habitudes. Un PNJ occupé refuse. |
| 3 | **Boucles et spam** | Le collecteur redemande sans fin à des gardes qui refusent | Chaque demande a un **délai avant de la reposer** à la même personne, et chaque responsabilité un **plan B** (partir seul, abandonner). |
| 4 | **Cascades** | Plus de gardes → le capitaine recrute des fermiers → champs vides → famine | C'est voulu (l'organique), mais il faut des **planchers** (on ne recrute pas le dernier fermier) et des tests longs pour repérer les spirales. |
| 5 | **Chaîne d'autorité cassée** | Roi et héritière morts → plus personne ne nomme | Une **chaîne de succession des autorités** : roi → héritier → noble le plus haut placé → capitaine. Sans autorité : vacance. |
| 6 | **Opinions qui dérivent** | Au bout d'une semaine, tout le monde se déteste, ou au contraire tout se fige | Les opinions **reviennent lentement vers leur point de départ** (oubli) ; une même rumeur ne compte **qu'une fois** par personne (identifiant d'événement). |
| 7 | **L'argent achète tout** | Les cadeaux font monter l'opinion → on soudoie tout le monde | **Rendements décroissants** sur les cadeaux répétés ; un cadeau trop gros d'un inconnu rend méfiant. |
| 8 | **Illisibilité pour le joueur** | Sans carnet ni chiffres, le joueur ne comprend pas pourquoi un garde refuse → la richesse devient du bruit | Les **refus donnent une raison** en une phrase (« Pas pour ce vautour. »), et on peut **demander à un PNJ ce qu'il pense de quelqu'un** (menu Parler). |
| 9 | **Le monde ressemble à une administration** | Des PNJ qui passent leur temps à se demander des choses | Garder **peu de responsabilités** dans le MVP (escorte, impôt, poste, nomination, message) ; chaque nouvelle demande doit créer une opportunité pour le joueur, sinon on ne l'ajoute pas. |
| 10 | **Coût de réglage** | Des dizaines de chiffres (seuils, deltas, probabilités) qui interagissent | Tous les chiffres dans **un seul fichier de réglages** + des **tests de simulation longue** (10 jours accélérés) qui vérifient que le village reste vivable. |
| 11 | **IA des Jokers plus difficile** | Planifier avec des demandes qui peuvent échouer | Le Joker évalue ses chances avec la même formule que les PNJ, et replanifie en cas d'échec. Rester sur des objectifs simples au début. |
| 12 | **Le temps** | Une demande physique prend du temps ; une journée dure 10 min | Des demandes courtes ; des durées d'attente plafonnées ; on vérifie dans les tests que les tâches de la semaine aboutissent quand personne ne perturbe. |

## 8. Décisions après l'analyse des limites (Q36)

- **Limite 3 (autorité cassée) → réglée par la limite 1 (attentes) et par la redondance des rôles.** On construit des rôles de plus en plus complets qui **gravitent les uns autour des autres**, avec des recouvrements. Exemple : le jour 3, les nobles vont à la cour ; s'il n'y a pas de roi, ils complotent pour que l'un d'eux prenne sa place. Chaque fonction importante est surveillée par plusieurs rôles. On enrichit le jeu rôle après rôle.
- **Limite 4 (dérive des opinions) → effet de saturation.** Un changement d'opinion pèse moins quand on est déjà proche de l'extrême : à −90, un −10 de plus ne change presque rien. (Plus l'oubli lent vers le point de départ.)
- **Limite 5 (lisibilité) → comme RimWorld : on voit les personnages interagir** à l'écran. Reste à régler le chevauchement des bulles (voir proposition dans la conversation, Q36).

## 9. Attentes (validé, Q37)

- Une attente = **qui attend · quoi · où · quand · tolérance**. Exemples : le roi attend l'impôt au trésor le jour 1 vers midi ; le roi attend le retour du messager le jour 2 au soir ; le capitaine attend chaque garde à son poste ; les nobles attendent le roi à la cour le jour 3 ; un époux attend son conjoint à la maison la nuit.
- Attente non remplie → fait « X n'est pas là où il devrait être », qui circule comme une rumeur ; la personne agit selon son rôle (chercher, prévenir un garde, demander une enquête, comploter).
- Chercher = aller au dernier endroit où quelqu'un a vu la personne.
- Trouver un corps crée un fait de découverte.
- Effet pour le joueur : une fenêtre de temps entre le crime et sa découverte.

## 10. Bulles d'interaction (validé, Q37)

- On n'entend que ce qui est proche.
- Tout près (≤ 3 cases) : phrase complète. Moyenne distance (≤ 8 cases) : icône seule (💰 impôt, 🛡️ escorte, ✔️/✖️ réponse, ❤️ cadeau, ❗ alerte…). Loin : rien.
- Une bulle par personnage ; les bulles qui se chevauchent se décalent vers le haut.

## 11. Rumeurs (validé, Q38)

- **Où** : quand deux PNJ passent du temps au même endroit (taverne, marché, postes voisins, maison). Pas en se croisant.
- **Quoi** : chaque fait a un **intérêt** (meurtre > agression > vol > disparition > ragot). Chacun raconte les 1 ou 2 faits les plus intéressants que l'autre ne connaît pas.
- **Silence** : on ne raconte pas un fait qui nuit à quelqu'un qu'on apprécie. Décision = opinion envers l'auteur du fait + **bonus selon le rôle** (un garde a le devoir de rapporter, donc se tait beaucoup moins).
- **Croyance** : on croit un fait si on fait assez confiance au conteur et s'il ne contredit pas ce qu'on a vu soi-même.
- **Source** : on retient si on l'a vu ou entendu (et de qui). **Pas de déformation** dans le MVP.
- **Autorités** : un garde qui apprend un crime grave le rapporte au capitaine dès qu'il le croise ; les petits délits attendent la réunion du jour 4.
- **Joueur** : il entend les conversations proches grâce aux bulles (espionnage à la taverne).

## 12. La règle de l'information (qui sait quoi)

**Principe** : un PNJ ne sait que ce qu'il a **vu**, ce qu'on lui a **dit** (rumeur, rapport, ordre porté par quelqu'un), ce qu'il **constate chez lui** (ses biens, son conjoint absent, le roi absent de son trône) et les **annonces publiques**. Jamais l'état réel du monde.

**Comment c'est tenu dans le code**
- Chacun retient **quand il a vu chacun vivant** pour la dernière fois (`lastSeen`). On ne croit pas à la mort de quelqu'un qu'on a vu il y a moins d'une demi-journée.
- Une fausse mort ou une fausse disparition est **démentie** dès qu'on revoit la personne vivante ; celui qui avait menti y perd en crédit.
- **La mort du roi** n'ouvre la succession que lorsqu'un noble ou le capitaine l'apprend (témoin, corps trouvé, ou absence remarquée à 9 h et 19 h). Un roi noyé en secret règne encore… jusqu'au matin. Une fausse nouvelle n'ouvre pas la succession : la cour vérifie.
- **Les avis de recherche** passent de garde en garde quand ils se voient (porte, relève, ronde, réunion). Seuls les gardes présents entendent l'ordre sur le moment.
- **Un indice** (« il avait une poule comme celle volée à Josse ») n'est qu'un soupçon : il ne fait arrêter personne seul. Il **corrobore** une accusation (même coupable, même victime) : indice + témoignage = arrestation.

**Les tricheries assumées** (elles font sens et servent la lisibilité)
| Tricherie | Pourquoi c'est acceptable |
|---|---|
| Les annonces publiques (couronnement, verdict d'un procès, ouverture du vote) touchent tout le village, et le joueur les lit dans un bandeau. | Il y a un crieur, des cloches : c'est public. |
| Le joueur est averti quand la garde le recherche (bandeau). | Lisibilité : sinon il ne comprend pas pourquoi on l'arrête. |
| L'humeur générale (« X sur Y d'entre nous te suivraient », « mes hommes ne te suivraient pas »). | On en parle à la taverne et à la caserne ; c'est flou dans la vraie vie, chiffré ici pour être lisible. |
| Les liens de famille et la procédure du procès (« deux proches témoigneront »). | Tout le monde connaît tout le monde au village. |
| Le propriétaire sait ce qu'il possède (« je crois que je m'en serais rendu compte »). | Ce sont ses affaires. |
| Ce qui tombe à l'eau est perdu, et un corps dans la rivière n'est jamais découvert. | Le courant l'emporte. Règle valable pour tous. |

**Ajouts (confiance et observation)**
- **Le dernier état observé** (`observed`) : chacun retient, pour chaque personne qu'il a vue, quand, où, et ce qu'elle tenait. C'est la seule source de « où est X ? » et « X est-il vivant ? » pour un PNJ.
- **La confiance par croyance** : vu = 1. Entendu = la confiance du conteur × l'estime qu'on lui porte (0,5 à 1). Une rumeur s'affaiblit à chaque bouche ; sous 0,3, on ne la répète plus. Au procès, une rumeur lointaine pèse moins qu'un récit de première main.
