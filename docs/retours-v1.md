# Les retours sur la V1 (batterie de tests de l'utilisateur)

> **La méthode (décidée)** : l'utilisateur joue et note **en vrac**, sans trier ; Claude ne corrige rien au fil de l'eau. Ensuite, Claude trie tout d'un coup (bug, réglage, lisibilité, règle à revoir, V2) et regroupe par système ; les règles à revoir passent par une séance de conception (l'utilisateur tranche) ; puis on corrige **par lots, un système à la fois** (tests, simulation de 1 000 jours, scénarios, mise en ligne, nouvel essai), dans l'ordre : bugs bloquants → lisibilité → rythme et réglages → règles revues → V2.
> **Avant** : un gros nettoyage du code (même comportement, vérifié par une empreinte de simulation identique avant et après).

## Trame (une ligne suffit)
- **Où / quand** (l'adresse, le jour, l'heure si possible) :
- **Ce que je faisais** :
- **Ce que j'ai vu** :
- **Ce que j'attendais** :

## Les retours

### Lot 1 (après les premières parties), trié par Claude
| # | Le retour | Type | Cause | Où ça se traite |
|---|---|---|---|---|
| 1 | Le mode triche devrait montrer où est la poule | lisibilité | oubli : la triche la donne en texte, pas sur la carte | `choix-provisoires.md` (petit lot lisibilité) |
| 2 | La poule ne change pas de mains pendant le prologue ; son intérêt est surtout en V2 | règle | voulu mais lent : un roi s'use deux fois moins vite, 15 jours ne suffisent pas (sur 300 jours, elle change de mains 4 fois) | séance poule, plus tard ; la convoitise vraie vient avec la guerre (V2) |
| 3 | Le vol ne marche pas comme dans le MVP (la direction du regard, l'œil au-dessus de ceux qui voient) | **régression** | contexte perdu en réécrivant (la vue du MVP n'était pas décrite dans `systemes.md`) | `refonte/inventaire-mvp.md` |
| 4 | La vue est trop courte (ou alors le zoom n'est pas de la triche, mais il faut plus de vue sur les points de vue) | règle + réglage | rayon de 6 unités (9 s de marche) | `refonte/inventaire-mvp.md` (avec la vue du MVP) |
| 5 | On ne peut pas récolter la plupart des ressources | simplification | sans place, le joueur ne récolte que le bois (forêt) et les herbes (forêt dense) | `refonte/seance-economie.md` (Q5) |
| 6 | Tous ceux d'une boutique se tiennent au comptoir | trou dans les données | `pnj.json` met plusieurs personnes au même atelier (4 outilleurs, 3 meuniers par moulin) | `refonte/seance-economie.md` (Q6) |
| 7 | L'économie n'a pas de sens : les récoltants se gavent de ressources, même avec de mauvais outils | **règle à revoir** | les quantités ont été gonflées pour que le test de 1 000 jours tienne, et des béquilles tiennent l'économie | `refonte/seance-economie.md` |

**Traité (lot 1)** : 1 (la poule sur la carte du mode triche), 3 et 4 (la vue, l'œil, le cercle jaune, le vol de dos, la flèche : `refonte/inventaire-mvp.md` §6), 6 (le comptoir et l'établi), 7 (l'économie refondue : `refonte/seance-economie.md` §5-6). Le 2 (la poule pendant le prologue) : « tant pis, on laisse comme ça ». **Le 5 (Q5)** : fait, on récolte partout où quelqu'un récolte, à la main, lentement.

### Lot 1 bis
- « Les pêcheurs ont le sac plein de poisson en un rien de temps » : les rendements étaient trop hauts (calculés sur un outil de bois, alors qu'on part avec de meilleurs outils). **Refait** : un rendement par métier écrit à la main, réglé en simulant ; pas de règle « triche » (`refonte/seance-economie.md` §8).

La question de fond de l'utilisateur (« beaucoup de fonctions ont été très simplifiées : exprès, manque de temps ou manque de contexte ? ») et la réponse : voir `refonte/choix-provisoires.md`, en tête.

### Lot 2 — plus rien à distance
- « J'ai vendu un poisson à un marchand, mais il ne l'a pas dans son inventaire » : il allait dans le stock du marché du royaume (une caisse du trésor). **Refait** : chaque marchand a son étal, à lui (sa bourse, sa marchandise), visible dans sa fiche (triche).
- « Reste-t-il des triches ? L'intendant passe-t-il chez tout le monde ? Le capitaine paie-t-il sans bouger ? » : Claude a listé tout ce qui se faisait à distance ; l'utilisateur a tranché (`refonte/seance-economie.md` §9). **Fait** : la boutique sans patron (chacun se paie le soir selon ses heures), l'étal du marchand, le cadeau de naissance, demander à manger à quelqu'un qui t'apprécie, la paie portée par le capitaine (le joueur aussi), l'impôt seulement là où passe l'intendant. **Reste** (dans l'ordre) : l'épée, les matières des chantiers, l'achat d'une maison, la vente de l'héritage, la poule usée ; et une séance pour régler les relations (que tout le royaume ne devienne pas ami). 
