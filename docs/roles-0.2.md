# Les rôles, un par un (version 0.2) — à revoir ensemble

> **Méthode** : pour chaque rôle, ce qu'il fait **aujourd'hui** (fidèle au code), qui le **remplace** s'il disparaît, quelques **questions**, et une case **« Ta vision »** à remplir (ou à me dicter).
> **Idée directrice** (long terme, hors 0.2) : le joueur pourra **endosser les grades** (entrer dans la garde, devenir capitaine, collecteur… roi). Un rôle se décrit donc par des **devoirs** et des **gestes**, pas par un script : ce que fait le PNJ, le joueur devra pouvoir le faire à sa place.
> Pour chaque rôle, on décrit aussi **ce qu'il dit en passant** (les dialogues de rue, voir en bas).

---

## L'organigramme aujourd'hui : qui peut devenir qui

```mermaid
flowchart BT
    P[Paysan<br/>fermier, bûcheron, saunier] -->|le capitaine recrute<br/>son préféré quand<br/>la garde manque d'hommes| G[Garde]
    G -->|le roi nomme<br/>son garde préféré| C[Capitaine]
    N[Noble] -->|le roi nomme| CO[Collecteur]
    P -->|le roi nomme<br/>un jeune ou un paysan| M[Messager]
    J[Jeune] --> M
    N -->|vote des nobles| R[Roi]
    E[Toi, l'étranger] -->|vote, coup d'État,<br/>soulèvement| R
    H[Héritière] -->|vote, sang royal| R
```

**Trous** : personne ne remplace l'herboriste, l'aubergiste ou le marchand ; l'apprenti ne devient jamais maître ; personne ne devient noble ; le capitaine ne peut jamais devenir roi (seul toi peut faire un coup d'État) ; les candidats au vote sont seulement les nobles et toi.

---

## Le roi — Aldric
**Aujourd'hui**
- Dort au château (22 h - 6 h), sur son **trône** (7 h - 18 h), **dîne** dans la grande salle (18 h - 22 h). Ne sort jamais.
- **Juge** les crimes graves dès qu'il les apprend ; **au-dessus des lois** (personne ne l'arrête).
- **Nomme** aux charges vacantes ceux qu'il apprécie le plus.
- **Attend** l'impôt (jour 1, 13 h) et le messager (jour 2) ; s'ils ne viennent pas, il les signale disparus.
- La garde est **payée** sur son trésor au jour 4.

**Remplacé par** : le vote des nobles (le lendemain à 9 h).
**Questions** : doit-il agir lui-même (convoquer quelqu'un, sortir, réclamer son trésor, punir un garde déloyal) ? Doit-il avoir une **garde rapprochée** ?
**Ta vision** :

## L'héritière — Isaure
**Aujourd'hui** : reste au château toute la journée ; dîne avec le roi ; **candidate** au trône (sang royal) ; vote si le roi meurt.
**Remplacée par** : personne.
**Questions** : a-t-elle une ambition ? Peut-elle comploter contre son père ?
**Ta vision** :

## Les nobles — Ermengarde (collectrice), Baudouin
**Aujourd'hui** : dans la grande salle (7 h - 18 h) ; dînent ; **votent** pour le prochain roi ; remarquent un **trésor pillé**. Ermengarde **collecte l'impôt** le jour 1 (avec une escorte si elle en trouve).
**Remplacés par** : personne (on ne devient pas noble).
**Questions** : candidats au trône eux-mêmes ? Qui peut être candidat (voir `systemes.md`) ? Peut-on devenir noble (anoblissement par le roi) ?
**Ta vision** :

## Le capitaine — Hugo
**Aujourd'hui**
- **Ronde** (7 h - 18 h, par le pont une heure sur trois), **veille sur le dîner du roi** (18 h - 20 h), **réunion des gardes** le jour 4 (20 h - 22 h).
- **Reçoit les rapports** des gardes ; **juge** les crimes graves tout de suite, les petits délits à la réunion ; **paie** la garde.
- **Pourvoit les postes** : déplace un garde, sinon recrute son paysan préféré.
- Accepte de mener un **coup d'État** pour toi (si la garde te suit).

**Remplacé par** : le roi nomme son garde préféré ; en attendant, les gardes vont voir le roi directement.
**Questions** : peut-il vouloir le trône pour lui-même ? Enquêter (aller voir les témoins) ?
**Ta vision** :

## Les gardes — Gautier, Roland (porte, jour), Thibaut (porte, nuit), Colin
**Aujourd'hui**
- **Poste** à la porte du château, ou de nuit.
- **Flagrant délit** : « Rends-toi ! » ; ferment les yeux sur un petit vol si ils t'apprécient beaucoup.
- **Rapportent** les faits graves au capitaine ; se **passent les avis de recherche** en se croisant.
- **Fouillent** quelqu'un qu'on leur dénonce ; **escortent** la collectrice.
- Se **méfient de l'étranger** au départ.

**Remplacés par** : un garde déplacé, sinon un paysan recruté.
**Questions** : patrouiller dans le village ? Aller voir une victime qui porte plainte ? Boire à la taverne (et jaser) ?
**Ta vision** :

## Le messager — Colin
**Aujourd'hui** : attend les ordres dans la cour ; **jour 2**, prend la lettre de paix au roi et la porte à l'Est ; sans elle, menace de guerre (le roi perd sa légitimité).
**Remplacé par** : le roi nomme un jeune ou un paysan.
**Ta vision** :

## Les paysans — Josse, Guillemette, Raoul, Berthe (fermiers) ; Arnaud, Enguerrand (bûcherons) ; Aude, Fulbert (sauniers)
**Aujourd'hui**
- **Travaillent** (7 h - 18 h) ; les fermiers vendent au **marché** le jour 3 au matin ; **dînent** chez eux ou à la **taverne**.
- Paient l'**impôt** (jour 1) ; peuvent faire **grève** ; peuvent se **soulever** avec toi.
- Peuvent être **recrutés dans la garde**. Acceptent ton **aide** (3 h par jour).
- Attendent leur **conjoint** à 23 h.

**Remplacés par** : personne.
**Questions** : porter plainte quand on les vole ? S'entraider, se jalouser ? Josse et Raoul (rivaux) : se battre, se dénoncer ?
**Ta vision** :

## Les artisans — Mahaut (herboriste), Perrin (apprenti), Gervais (aubergiste)
**Aujourd'hui** : tiennent **boutique** (potions, poison ; pain, bière) ; paient l'impôt. La **taverne** est le lieu des rumeurs.
**Remplacés par** : personne (l'apprenti ne devient pas maître).
**Questions** : l'apprenti succède à la maîtresse ? Gervais refuse de servir quelqu'un qu'il déteste ? Mahaut dénonce un acheteur de poison si un roi meurt empoisonné ?
**Ta vision** :

## Le marchand — Ysengrin
**Aujourd'hui** : vient de l'Est le **jour 3** ; vend dagues, épées, pain ; **rachète tout** sans poser de questions (receleur).
**Ta vision** :

## Toi — l'étranger
**Aujourd'hui** : arrive sur la plage, sans rien ; peut devenir collecteur si le roi te nomme ; devient roi par l'un des trois chemins ; revient en nouvel étranger s'il meurt.
**Plus tard** : endosser les grades (garde → capitaine…), avec leurs devoirs.
**Ta vision** :

---

## Les dialogues de rue (proposition)

Aujourd'hui, les PNJ ne parlent au joueur que si on va leur parler, et entre eux pour les rumeurs. Proposition : quand on **croise** quelqu'un, il peut lancer **une courte phrase** (une bulle de quelques mots), choisie selon ce qu'il pense de toi et ce qu'il sait :

| Situation | Exemple |
|---|---|
| Il te déteste | « Encore toi… » · « Je t'ai à l'œil, voleur. » |
| Il t'apprécie | « Salut l'ami ! » · « Merci encore pour hier ! » |
| Il vient d'apprendre un fait grave | « Tu sais qu'on a retrouvé Raoul mort ? » |
| Tu es recherché et il le sait | « La garde te cherche, tu sais… » (un ami) · « À la garde ! » (un ennemi) |
| Son rôle (de temps en temps) | Un garde : « Pas d'histoires ici. » · Un paysan, la veille de l'impôt : « Demain, la collectrice passe… » |

Règles : **une phrase courte**, rarement (pas à chaque passage), jamais deux fois la même d'affilée ; c'est un **canal d'information de plus**, qui passe par les mêmes sources que le panneau (avis, faits, rôle).
