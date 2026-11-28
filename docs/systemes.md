# Les systèmes du jeu : ce qui se passe, et pourquoi

> Statut : **état actuel du code**, mis à plat pour la discussion (retours du premier testeur). Chaque section : un diagramme, puis ce qui cloche pour le joueur.
> Proposition de principe à discuter : **le joueur manipule des systèmes souples, autour de systèmes implacables**.

---

## 0. Le principe proposé : souple / implacable

| Souple (ce que le joueur manipule) | Implacable (le décor qui ne bouge pas) |
|---|---|
| **Les opinions** : ce que chacun pense de chacun | **Le calendrier** : impôt, marché, réunion, fête, horaires de chacun |
| **Les croyances** : ce que chacun sait ou croit (rumeurs, mensonges) | **La chaîne de commandement** : qui rapporte à qui, qui décide quoi |
| **Les objets et l'or** : où ils sont, qui les a | **La justice** : ce qui mène à quoi (barème fixe, procédure fixe) |
| **La présence** : qui est où, qui voit quoi | **Les seuils du trône** : vote, coup d'État, soulèvement |

- Le souple **réagit tout de suite et visiblement** (cœurs, bulles, « Au voleur ! »).
- L'implacable est **simple, toujours pareil, et affiché**. On triche sur la lisibilité : un panneau d'affichage au village, des crieurs, des PNJ qui récitent la règle… Le joueur doit pouvoir **prévoir** l'implacable pour **jouer** avec le souple.

---

## 1. Une journée : qui est où

```mermaid
gantt
    title Une journée (heures de jeu ; 1 h ≈ 25 s réelles)
    dateFormat HH
    axisFormat %Hh
    section Roi
    Dort                     :00, 6h
    Trône (grande salle)     :07, 11h
    Dîne (grande salle)      :18, 4h
    Dort                     :22, 2h
    section Nobles
    Dorment                  :00, 7h
    Grande salle             :07, 11h
    Dînent                   :18, 4h
    section Capitaine
    Dort                     :00, 7h
    Ronde (pont 1 h sur 3)   :07, 11h
    Veille sur le dîner du roi :18, 2h
    Repos (taverne ou cour)  :20, 2h
    section Gardes de porte (jour)
    Dorment                  :00, 7h
    Porte du château         :07, 12h
    Repos                    :19, 3h
    section Garde de nuit
    Porte du château         :00, 7h
    Repos                    :07, 1h
    Dort                     :08, 7h
    Repos                    :15, 4h
    Porte                    :19, 5h
    section Paysans
    Dorment                  :00, 7h
    Champs, forêt, marais    :07, 11h
    Dîner ou taverne         :18, 4h
```

**Exceptions de la semaine** : jour 1 l'impôt (8 h), jour 2 le messager, jour 3 le marché (fermiers au marché le matin), jour 4 la réunion des gardes (20 h - 22 h, paie), **jour 5 la fête** (tous à la taverne ou sur la place le soir… **sauf le roi, seul dans la grande salle de 20 h à 22 h**).

**Ce qui cloche**
- Les horaires sont **invisibles** : le joueur ne sait pas que le roi est seul le jour 5. Mon pote : « il était toujours entouré ». La faille existe, mais rien ne l'annonce.
- Les journées se **ressemblent** : peu d'activités, peu de déplacements, donc peu d'occasions.
- Les rôles sont **minces** : un paysan travaille, dîne, dort. Il ne va jamais voir personne de lui-même.

---

## 2. Un fait : du témoin à la rumeur

```mermaid
flowchart LR
    A[Quelque chose arrive<br/>vol, coup, meurtre, cadeau…] --> B{Qui l'a vu ?<br/>regard devant soi,<br/>8 cases le jour, 3,5 la nuit}
    B -->|témoin| C[Il le sait : « je l'ai vu »<br/>confiance 1]
    B -->|personne| Z[Personne ne sait…<br/>sauf constat : coffre vide,<br/>corps trouvé, absence]
    Z --> C
    C --> D[Son avis sur l'auteur change]
    C --> E{Deux PNJ posés<br/>côte à côte, au calme ?}
    E -->|toutes les 25 s| F[Chacun raconte ses 2 faits<br/>les plus intéressants]
    F --> G{L'autre le croit ?<br/>il ne se méfie pas du conteur,<br/>il n'aime pas le coupable}
    G -->|oui| H[« Untel me l'a dit »<br/>confiance un peu plus basse]
    H --> E
    G -->|non| X[Rumeur arrêtée]
    H -->|confiance < 0,3| X
```

**Ce qui cloche**
- Rien ne montre **qui a vu quoi** : le joueur ne sait pas s'il a été vu.
- La propagation est **lente et invisible** : on ne voit pas une rumeur partir.
- Le joueur ne sent pas l'effet d'une rumeur, faute de retour (les **cœurs** manquent).

---

## 3. La chaîne de commandement : qui rapporte à qui

```mermaid
flowchart TB
    V[Villageois<br/>témoin d'un crime] -. "ne va voir personne :<br/>il en parle seulement" .-> R((rumeur))
    G[Garde] -->|crime grave ou disparition :<br/>va le rapporter| C[Capitaine]
    G -->|si le capitaine est mort ou disparu| K[Roi]
    C -->|rapporte| K
    C -->|juge les crimes graves<br/>dès qu'il les apprend| J[Avis de recherche]
    K -->|juge les crimes graves<br/>dès qu'il les apprend| J
    C -->|réunion du jour 4 :<br/>juge les petits délits| J
    J -->|les gardes présents l'entendent,<br/>puis de garde en garde| G
    K -->|charge vacante :<br/>nomme celui qu'il apprécie| N[Capitaine, collecteur,<br/>messager]
    C -->|garde manquant :<br/>déplace ou recrute un paysan| G
```

**Ce qui cloche**
- **Les villageois ne vont voir personne.** Une victime ne porte jamais plainte : elle en parle à son voisin, et ça finit (ou non) chez un garde. D'où des arrestations **qui tombent du ciel** des heures plus tard.
- **Le roi n'agit presque pas** lui-même : il juge, nomme, attend l'impôt… depuis son trône.
- Les **remplacements** existent pour le capitaine (on va voir le roi), mais pas partout : pas de collecteur = pas d'impôt, sans que personne ne réagisse.

**Pistes**
- Une **chaîne de plainte** générale : la victime ou le témoin **va voir** l'autorité la plus proche qu'il connaît (garde → capitaine → roi), et le dit dans une bulle (« Je vais le dire à la garde ! »). Le joueur peut l'intercepter, la soudoyer, la faire taire…
- Une **règle de remplacement** générale : « si celui que je dois voir n'est pas là, je vais voir son supérieur ». Elle s'applique à toutes les charges.

---

## 4. La justice : du crime à la peine

```mermaid
flowchart TB
    A[Crime] --> B{Un garde l'a vu ?}
    B -->|oui : flagrant délit| P[Le garde te somme<br/>« Rends-toi ! »]
    B -->|non| C[Le fait circule<br/>rumeurs, rapports]
    C --> D{Qui l'apprend ?}
    D -->|le capitaine ou le roi,<br/>crime grave| W[Recherché]
    D -->|un garde, petit délit| M[Attend la réunion<br/>du jour 4]
    M --> W
    D -->|un garde avec un indice<br/>ET une accusation| W
    W --> O[L'avis passe de garde en garde]
    O --> P
    P -->|tu te rends| S{Peine}
    P -->|tu refuses| F[Combat] --> S
    S -->|vol| AM[Amende 10 or]
    S -->|vu en flagrant délit| CA[Cachot jusqu'au matin<br/>+ moitié de ton or]
    S -->|sur rumeurs, crime grave| PR[Cachot, procès à 8 h :<br/>témoins contre / proches pour]
    S -->|meurtre vu| EX[Exécution]
    PR -->|coupable| CA
    PR -->|innocent| L[Libre ; le menteur est démasqué]
```

**Ce qui cloche** (mon pote : « on dirait un bug »)
- **Délais sans explication** : bousculer Josse ne fait rien… puis un garde surgit le jour 4 au soir.
- **Pas de réaction de la victime** sur le moment.
- **Le procès et les indices** sont une formule cachée : on ne sait pas ce qui manque pour condamner quelqu'un.

**Pistes**
- Barème **affiché** (un crieur, un panneau à la porte du château, ou le rôle des gardes) : vol = amende, coup = cachot, meurtre = mort.
- Toute arrestation **dit sa cause** : « Josse a raconté que tu l'as bousculé avant-hier. »
- Un bandeau au moment où l'on devient recherché, avec la raison.
- « **Accuser X de…** » auprès d'un garde, qui répond **ce qui manque** au dossier.

---

## 5. L'or du royaume

```mermaid
flowchart LR
    T[Travailleurs<br/>+1 or par jour] -->|jour 1 : impôt 5 par foyer| TR[(Trésor<br/>40 au départ)]
    TR -->|jour 4 : paie 4 par garde| GA[Gardes]
    TR -->|jour 5 : fête 10| X[Dépensé]
    J[Toi] -->|vol| TR
    J -->|grève : « ne paie plus »| T
    AM[Amendes, saisies au cachot] --> TR
    GA -->|paie manquée| K[Les gardes en veulent au roi<br/>+ fait « gardes impayés »]
    TR -->|pillé, vu par la cour| F[Fait « trésor pillé »]
```

**Ce qui cloche** : le trésor est **invisible**. On ne sait combien il contient que par des faits qui circulent lentement.

---

## 6. Les trois chemins vers le trône

```mermaid
flowchart TB
    subgraph Nobles[Le vote]
      N1[La cour apprend la mort du roi] --> N2[Vote le lendemain à 9 h<br/>2 voix sur 3]
      N3[Mort suspecte : le sang royal compte double,<br/>l'étranger est suspect] --> N2
      N4[Un coupable condamné avant le vote :<br/>la cour est rassurée] --> N2
    end
    subgraph Garde[Le coup d'État]
      G1[Le capitaine t'apprécie beaucoup]
      G2[Les gardes t'apprécient en moyenne]
      G3[Les gardes n'aiment plus le roi]
      G4[Ils ne respectent pas trop les nobles]
      G1 & G2 & G3 & G4 --> G5[« Mène une insurrection »]
    end
    subgraph Peuple[Le soulèvement]
      P1[Le paysan t'apprécie] --> P3[« Soulève-toi avec moi »]
      P2[Il sait le roi ruiné :<br/>trésor pillé ou gardes impayés] --> P3
      P3 -->|plus de la moitié des paysans| P4[Couronné]
    end
```

**Ce qui cloche** : on ne **voit pas sa progression**. Le premier testeur avait lu l'option du coup d'État sans s'y lancer : rien ne montrait que « ça avance ».

**Le vote ne porte que sur les nobles… et toi** (remarque du testeur). C'est doublement bizarre : pourquoi la cour envisagerait-elle d'office un vagabond, et pourquoi jamais le capitaine ou un villageois très aimé ?
Pistes :
- **Les candidats sont ceux que la cour estime** : chaque noble propose la personne qu'il apprécie le plus, qui qu'elle soit (un noble, le capitaine, un artisan… ou toi). Le joueur n'est candidat que si au moins un noble le porte.
- Ou il faut **être présenté à la cour** : obtenir une charge (collecteur, capitaine…) ou le parrainage d'un noble pour entrer dans la course.
- Dans les deux cas, d'autres que toi peuvent gagner, et le vote devient une vraie course.

---

## 7. Les bulles

**Ce qui cloche** : trop de texte dans certaines bulles, on n'a pas le temps de lire.
**Piste** : une bulle = **une phrase courte** (une quarantaine de caractères au plus) ou une icône ; le détail va dans le panneau ou dans la réponse du dialogue.

---

## 8. Questions pour la suite
1. **Souple / implacable** : d'accord sur le principe et sur le classement ?
2. **Rendre l'implacable visible** : par des PNJ qui le récitent (comme aujourd'hui), par un **panneau d'affichage** au village (barème, calendrier), par des crieurs… ?
3. **La chaîne de plainte** (la victime va voir l'autorité) et **la règle de remplacement** générale : on en fait la base des rôles ?
4. **Enrichir les rôles** : quels comportements te manquent le plus ? (aller voir quelqu'un, se rassembler, réagir à une absence, le roi qui agit…)
5. **Les horaires** : plus de déplacements et d'occasions dans la journée, et des occasions annoncées (« le roi dîne seul les soirs de fête ») ?
6. **Le vote** : qui peut être candidat ? Ceux que la cour estime, ou ceux qui ont été présentés à la cour ?
