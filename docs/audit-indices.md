# Audit : chaque mécanique a-t-elle un indice ?

> Règle (validée) : **à terme, toute mécanique doit avoir un indice quelque part**, de préférence dans un dialogue (panneau, « Quoi de neuf ? », « Quel est ton rôle ? »), sinon par un bandeau ou un signe visuel.
> Légende : ✅ présenté clairement · 🟡 en partie (vague, ou seulement après coup) · ❌ rien.
>
> **Statut : toutes les propositions sont en place** (les colonnes « Aujourd'hui » décrivent l'état *avant*). Où les trouver :
> - le **panneau** (« Qu'est-ce qui se passe en ce moment ? ») : la phrase « Ce qui me trotte dans la tête » de chacun (`src/data/thoughts.ts`), les certitudes, les raisons (« tu m'as déjà beaucoup donné », « on ne te voit plus beaucoup », « tu es un étranger… ») ;
> - **« Quoi de neuf ? »** : la coutume du jour et du lendemain ;
> - **« Quel est ton rôle ? »** (gardes) : les peines, la dague dans le dos, achever à terre ;
> - les **bandeaux** : « C'est fermé… », « Au matin, ta dette sera payée », l'objet qui coule ;
> - la **surbrillance** : « E fouiller le trésor du roi ».
> Seule option non faite : afficher le cône de vue des PNJ (en debug) ; la vision est expliquée par Thibaut.

---

## 1. Le temps et le calendrier

| Mécanique | Aujourd'hui | Proposition d'indice |
|---|---|---|
| Jour de 10 min, semaine de 5 jours | ✅ en haut de l'écran | — |
| Impôt (jour 1), marché (jour 3), réunion des gardes (jour 4), fête (jour 5) | 🟡 « Quoi de neuf ? » cite l'événement du jour, une fois | « Quoi de neuf ? » annonce aussi **demain** (« Demain, c'est la réunion des gardes ») |
| Dormir (N), accélérer (T) | ✅ touches affichées | — |
| La paie des gardes (jour 4) et les dépenses de la cour (jour 5) vident le trésor | ❌ | Panneau du roi : « Je paie mes gardes au jour 4, la fête coûte cher au jour 5. » |

## 2. Les gestes

| Mécanique | Aujourd'hui | Proposition |
|---|---|---|
| Prendre, poser, attaquer | ✅ touches et surbrillance | — |
| Glisser un objet dans une poche (par derrière) | ✅ « R glisser » apparaît | — |
| Bousculer quelqu'un dans l'eau = noyade | ❌ | Un pêcheur ou un saunier : « La rivière est traîtresse : qui y tombe n'en ressort pas. » |
| Dague dans le dos = mort immédiate | ❌ | Un garde : « Un coup de dague dans le dos, et c'est fini. On ne tourne jamais le dos à un inconnu. » |
| 0 PV = assommé ; achever quelqu'un à terre = meurtre | 🟡 « (assommé) » s'affiche | Garde, rôle : « Assommer, c'est une bagarre. Achever quelqu'un à terre, c'est un meurtre. » |
| Le poison (chez Mahaut) dans le plat du roi, servi à 18 h | 🟡 Mahaut : « d'autres choses, pour qui sait demander » | Mahaut garde son allusion ; un domestique ou un noble : « Le plat du roi est servi à 18 h, il dîne à 19 h. » |
| Ce qui tombe à l'eau est perdu | ✅ bandeau (nouveau) | — |
| Acheter, vendre (Ysengrin rachète tout, au jour 3) | ✅ menu ; Ysengrin, rôle | — |

## 3. Se faire aimer

| Mécanique | Aujourd'hui | Proposition |
|---|---|---|
| Offrir de l'or ou un objet | ✅ menu et remerciements | — |
| Deux cadeaux par jour au plus, chaque cadeau compte de moins en moins | 🟡 « C'est trop, garde ton or » quand on dépasse | Panneau : la raison « tu m'as déjà beaucoup donné » |
| De l'or volé fait moins plaisir | ✅ « De l'or volé, je suppose ? » | — |
| Travailler (3 h par jour, 2 pièces de l'heure) | ✅ dialogue | — |
| Une bonne action **vue** fait monter l'estime des témoins | ❌ | Panneau des témoins : raison « je t'ai vu aider Josse » |
| L'estime retombe lentement si on ne l'entretient pas | ❌ | Panneau : « On ne te voit plus beaucoup… » quand l'estime baisse |
| Dire du bien ou du mal de quelqu'un | ✅ réactions | — |

## 4. Mentir et la rumeur

| Mécanique | Aujourd'hui | Proposition |
|---|---|---|
| « Dire que » : faire croire un fait | ✅ menu | — |
| On ne te croit pas si on se méfie de toi, si on aime le coupable, ou si on a vu la victime vivante | ✅ refus expliqués | — |
| Une fausse mort est démentie quand on revoit la personne | ✅ « Il est bien là ! » | — |
| Les rumeurs circulent entre gens posés côte à côte (taverne, travail) | ❌ | Gervais et Aude : « À la taverne, on entend tout. » Bulles « … » visibles quand deux PNJ bavardent (déjà en partie) |
| Une rumeur s'affaiblit à chaque bouche | ❌ | Panneau : la certitude affichée (« je l'ai vu » / « Aude me l'a dit » / « il paraît ») |
| Un mensonge démasqué au procès remonte jusqu'à toi (faux témoignage) | ❌ | Capitaine, rôle : « Un faux témoin, je le retrouve toujours : je demande à chacun de qui il tient la rumeur. » |

## 5. Être vu

| Mécanique | Aujourd'hui | Proposition |
|---|---|---|
| Champ de vision (devant soi), murs, vue plus courte la nuit | ❌ **(important)** | Un voleur… ou Raoul : « La nuit, on ne voit pas à trois pas. Et personne n'a d'yeux dans le dos. » Option visuelle : un léger cône de vue en mode debug |
| Le propriétaire remarque un vol (coffre vidé, poule disparue) | ✅ bulle « On m'a volé… » | — |
| Voler à côté d'un dormeur le réveille | ❌ | Un paysan : « J'ai le sommeil léger : le moindre bruit me réveille. » |
| Les portes : on n'entre que si quelqu'un d'éveillé est à l'intérieur ; fermé la nuit | 🟡 visuel (porte ouverte/fermée, dormeurs) | Message en touchant une porte fermée : « C'est fermé. Personne n'est là pour t'ouvrir. » |
| Chacun vide ses poches à 22 h | ❌ | Panneau ou rôle d'un paysan : « Le soir, je range tout dans mon coffre. » |
| Un objet suspect sur quelqu'un = indice (pas une preuve) | ✅ « Ça ne prouve rien tant que personne ne l'accuse » (nouveau) | — |
| Dénoncer quelqu'un à un garde → fouille | ✅ menu | — |
| Le corps dans la rivière n'est jamais découvert | ✅ visuel (nouveau) | — |
| Conjoint attendu à 23 h, roi attendu à 9 h et 19 h, impôt attendu à 13 h | ❌ | Panneaux : « Si Josse n'est pas rentré à 23 h, je m'inquiète. » ; un noble : « Le roi n'a jamais manqué une audience. » |
| Les corps sont découverts et enterrés à l'aube | 🟡 bulles « Au secours ! » | — |

## 6. La justice

| Mécanique | Aujourd'hui | Proposition |
|---|---|---|
| Flagrant délit vu par un garde → « Rends-toi » | ✅ prompt | — |
| Les peines : amende (vol), cachot (agression), mort (meurtre) | 🟡 annoncées seulement quand on est recherché | Garde, rôle : la liste des peines |
| Les petits vols ne sont jugés qu'à la réunion du jour 4 | 🟡 rôle du capitaine | « Quoi de neuf ? » la veille |
| Les gardes qui t'aiment ferment les yeux sur un petit vol | ❌ | Un garde qui t'apprécie : « Un petit larcin ? Je n'ai rien vu… cette fois. » |
| Procès à 8 h, les proches de l'accusé le défendent | ✅ rôle du roi ; « Que va-t-il arriver à… ? » ; verdict annoncé | — |
| Une fois puni, on repart de zéro | ❌ | Bandeau après la peine : « Ta dette est payée. » |
| Les avis de recherche passent de garde en garde | ❌ | « Que va-t-il arriver à… ? » répond « Rien, à ma connaissance » (déjà) ; garde : « Le capitaine fait passer les ordres à la relève. » |

## 7. Le trône

| Mécanique | Aujourd'hui | Proposition |
|---|---|---|
| **Le coffre de la grande salle est le trésor du royaume** | ❌ **(important : tu ne le savais pas)** | Panneau du roi et du capitaine : « Le trésor, dans la grande salle, paie la garde. » ; le coffre s'appelle « le trésor du roi » en surbrillance |
| Le vote des nobles à la mort du roi ; le sang royal ; la méfiance après une mort suspecte | ✅ « Voterais-tu pour moi ? » | Panneau des nobles (proposition) |
| La succession ne s'ouvre que quand la cour apprend la mort | 🟡 bandeau quand elle l'apprend | — |
| Le coup d'État (capitaine + gardes + nobles) | ✅ « La garde me suivrait-elle ? » | — |
| L'a priori négatif des gardes envers l'étranger | ❌ | Panneau des gardes : « un étranger : je m'en méfie » |
| Quand un garde tombe, le capitaine recrute le paysan qu'il préfère | ❌ | Panneau de Gautier (proposition) |
| Le peuple : grève de l'impôt, trésor vide, majorité des paysans | ✅ « Le village me suivrait-il ? » | Panneau des paysans |
| Gardes non payés → ils en veulent au roi | ❌ | Fait « les gardes n'ont pas été payés » (§ états) |
| Le roi nomme aux charges vacantes ceux qu'il apprécie (tu peux devenir collecteur) | ❌ | Roi, rôle : « Je confie mes charges à ceux en qui j'ai confiance. » |
| Le capitaine veille sur le dîner du roi | 🟡 visible | — |

## 8. Mourir

| Mécanique | Aujourd'hui | Proposition |
|---|---|---|
| Revenir en nouvel étranger | 🟡 écran de mort | — |
| Sauvegarde du matin (recommencer la journée) | 🟡 | Décision en attente (5.5 du bilan) |

---

## En résumé : les trous les plus importants
1. **Le trésor** (le coffre de la grande salle) : personne ne dit que c'est lui.
2. **Être vu** : champ de vision, nuit, dormeurs, poches à 22 h. C'est le cœur de l'infiltration, et rien n'en parle.
3. **La paie des gardes** et ses conséquences.
4. **L'a priori des gardes** et le **recrutement** d'un paysan.
5. **Les rumeurs** : où elles circulent, comment elles s'affaiblissent.

Presque tout peut passer par le panneau (« Ce qui me trotte dans la tête », et les raisons) ou par « Quel est ton rôle ? ».
