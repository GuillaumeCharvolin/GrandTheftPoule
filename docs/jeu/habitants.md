# Les habitants : les 153 PNJ, leur journée, leur cerveau

**Code** : `habitants.ts` (le placement, la journée, `decider`, `faireVivre`), `presence.ts`.
**Données** : `docs/donnees/contenu/pnj.json` (tous les PNJ, leurs maisons, leurs lieux de travail, les coffres, la poule) ; `node scripts/pnj-recap.mjs` génère `pnj.md` (récapitulatif et vérifications).
**Réglages** : `journee` (maison proche, fin du travail, comptoir, pause de tournée, décalage, chemins par pas), `vitesseMarchePnj`.

## Qui
153 PNJ et 62 maisons au départ. Chacun a un **rôle** (fermier, bûcheron, carrier, mineur, berger, pêcheur, herboriste, meunier, tisserand, outilleur, armurier, tavernier, marchand, garde, capitaine, intendant, chevalier, roi, bandit, chef de bande, journalier), une maison, un lieu de travail. Les constructeurs n'existent plus (V2 : les chantiers embauchent des journaliers).

## Le placement (`creerPlaceur`, `placer`)
- Le lit (selon la maison et son rang parmi ceux qui y dorment), le travail, la soirée. Tout se recalcule quand on change de maison ou de place.
- **Quatre façons de travailler** : à un lieu (un champ, une coupe…), en tournée (l'herboriste en forêt le matin, les rondes, le marchand itinérant de place en place), dans un **lieu partagé** (une boutique : un comptoir près de la porte, des établis au fond ; on monte au comptoir quand il se libère), ou sans place (**le journalier récolte à la main ce que le sol offre, au plus près de chez lui à pied** : la même table que le joueur, `RECOLTE_DU_SOL` ; les montagnes n'ont pas de bois : la pierre). Ceux qui partagent un point de travail s'y répartissent ; et **personne ne se tient exactement sur quelqu'un** (arrivé, une place libre autour : la marche, pour tous).
- **La fatigue, pour tous** : éveillé, on se fatigue (plus au travail) ; endormi dans son lit, on se repose jusqu'au plafond du lit (une maison, la taverne : tout ; un abri : beaucoup ; par terre au camp : à moitié) ; fatigué ou affamé, on marche, récolte et frappe moins bien.
- Chacun a un léger décalage d'heure (tout le monde ne part pas à la même minute).

## La journée commune (`journee`), règle par règle (« Quand · Si · Alors »)
Nuit → dormir chez soi. Matin → se lever, manger. **7 h-8 h, la louée** → le journalier va à la taverne. Midi → manger chez soi si c'est proche, sinon sur place. Heures de travail → travailler selon sa façon, sinon chercher du travail. Soir → la taverne, le feu du camp, ou chez soi (une préférence fixe, provisoire).

## Le cerveau (`decider`)
**réaction > mission > course > chantier > commande > journée** (détail dans `noyau.md` §3 ; les codes, `reagir`, `confier` : `cerveau.ts`). Chaque décision garde sa raison (« Quand · Si · Alors ») : on la lit en triche, dans la fiche du PNJ.

## Provisoire / à revoir (retours V2)
- **Un audit des journées de tout le monde** (décidé) : que chaque rôle ait une journée qui a du sens (les nobles ne bougent pas : leur trouver une vraie utilité ; des PNJ restent bloqués chez le marchand : corrigé, voir `economie.md`).
- Les PNJ ne prennent pas les chemins (à venir avec la vitesse ×1,25).

## Tests
`tests/habitants.test.ts` (un lit pour chacun, chaque chemin trouvé, chacun au travail à 10 h, la nuit chez soi, chaque décision a sa raison, personne dans un mur), `tests/dix-jours.test.ts` (dix nuits : tout le monde rentre dormir).
- **Noble** : un trait (son père l'était, ou le roi l'a anobli) : voir `societe.md`.
