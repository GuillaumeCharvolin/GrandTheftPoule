# La réserve : partir d'une pièce qui plaît déjà

> **Écrit par `python3 scripts/dessin/reserve.py`, ne pas corriger ici** (corriger la liste dans le script). Les planches : `art/reserve/`, numéros sous les pièces. Dans un script : `reserve.prends("la porte de pierre")`.

## Portes, fenêtres, cheminées
`art/reserve/portes.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | la porte de bois | validé | `facades.rends(facades.porte(0, stade=1))` |
| 2 | la porte de bois et de pierre | validé | `facades.rends(facades.porte(0, stade=2))` |
| 3 | la porte de pierre | validé | `facades.rends(facades.porte(0, stade=3))` |
| 4 | la porte double | validé | `facades.rends(facades.porte(0, w=30, stade=3, double=True))` |
| 5 | la petite porte de la muraille | validé | `fort.petite_porte(fort.STYLE)` |
| 6 | la grande porte et sa herse | validé | `fort.porte(fort.STYLE)` |
| 7 | la fenêtre et ses volets, aux plaines | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='plaines', T=facades.PAYS['plaines']['tissu'], forme='large'))` |
| 8 | la fenêtre et ses volets, au port | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='port', T=facades.PAYS['port']['tissu'], forme='large'))` |
| 9 | la fenêtre et ses volets, aux montagnes | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='montagnes', T=facades.PAYS['montagnes']['tissu'], forme='large'))` |
| 10 | la fenêtre étroite, de bois | validé | `facades.rends(facades.fenetre(0, 14, stade=1, pays='plaines', forme='etroite'))` |
| 11 | la fenêtre étroite, au linteau de chêne | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='plaines', forme='etroite'))` |
| 12 | la fenêtre étroite, de pierre | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='montagnes', forme='etroite'))` |
| 13 | la fenêtre simple, de bois | validé | `facades.rends(facades.fenetre(0, 14, stade=1, pays='plaines', forme='simple'))` |
| 14 | la fenêtre simple, au linteau de chêne | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='plaines', forme='simple'))` |
| 15 | la fenêtre simple, de pierre | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='montagnes', forme='simple'))` |
| 16 | la fenêtre large, de bois | validé | `facades.rends(facades.fenetre(0, 14, stade=1, pays='plaines', forme='large'))` |
| 17 | la fenêtre large, au linteau de chêne | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='plaines', forme='large'))` |
| 18 | la fenêtre large, de pierre | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='montagnes', forme='large'))` |
| 19 | la fenêtre ronde, de bois | validé | `facades.rends(facades.fenetre(0, 14, stade=1, pays='plaines', forme='ronde'))` |
| 20 | la fenêtre ronde, au linteau de chêne | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='plaines', forme='ronde'))` |
| 21 | la fenêtre ronde, de pierre | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='montagnes', forme='ronde'))` |
| 22 | la fenêtre en arc, de bois | validé | `facades.rends(facades.fenetre(0, 14, stade=1, pays='plaines', forme='arc'))` |
| 23 | la fenêtre en arc, au linteau de chêne | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='plaines', forme='arc'))` |
| 24 | la fenêtre en arc, de pierre | validé | `facades.rends(facades.fenetre(0, 14, stade=2, pays='montagnes', forme='arc'))` |
| 25 | la porte du bateau | validé | `facades.rends(flotte.porte_(0, 0, 0))` |
| 26 | la cheminée de pierre | validé | `facades.rends(facades.cheminee(0, 0, 0, 30, 'plaines', 3))` |

## La muraille (choisie le 27/12 ; tout est dans `fort.py`, `Fort(coins, portes, montees).pose(c)` assemble)
`art/reserve/muraille.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | le mur, aux plaines (brique de terre, pierre crème) | validé | `fort.pan(fort.style('plaines'), 230, 3, dehors=True)` |
| 2 | le mur, au port (brique violette, pierre de sel) | validé | `fort.pan(fort.style('port'), 230, 3, dehors=True)` |
| 3 | le mur, aux montagnes (ardoise bleue, pierre de neige) | validé | `fort.pan(fort.style('montagnes'), 230, 3, dehors=True)` |
| 4 | le mur, à la guilde (brique brune, pierre de miel) | validé | `fort.pan(fort.style('guilde'), 230, 3, dehors=True)` |
| 5 | le mur, du dedans | validé | `fort.pan(fort.STYLE, 230, 8)` |
| 6 | le mur de côté | validé | `fort.cote(fort.STYLE, 150)` |
| 7 | la tour et sa fenêtre-lampe | validé | `fort.tour(fort.STYLE, 0, 'fenetre')` |
| 8 | la tour où un mur arrive | validé | `fort.tour(fort.STYLE, 0, 'ronde')` |
| 9 | la tour de la porte | validé | `fort.tour(fort.STYLE, 0, 'bannière')` |
| 10 | la porte de trois quarts, au sud-ouest | validé | `porte34.Porte(1).rend()` |
| 11 | la porte de trois quarts, au sud-est | validé | `porte34.Porte(-1).rend()` |
| 12 | la pierre d'angle | validé | `fort.angle(fort.STYLE, 'dehors, fond', 0)` |
| 13 | la pierre d'angle, devant | validé | `fort.angle(fort.STYLE, 'dedans, devant', 1)` |
| 14 | le contrefort | validé | `briques.contrefort(fort.STYLE)` |

## Escaliers (une marche fait 7 px)
`art/reserve/escaliers.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | petites marches | validé | `escaliers.fait('1')` |
| 2 | taillé dans la roche | validé | `escaliers.fait('4')` |
| 3 | avec un palier | validé | `escaliers.fait('6')` |
| 4 | petites marches, larges | validé | `escaliers.fait('1', 122)` |
| 5 | avec un palier, large | validé | `escaliers.fait('6', 122)` |
| 6 | du rempart, de face | validé | `fort.montee(fort.STYLE)` |
| 7 | du rempart, le long du mur | validé | `fort.longe(fort.STYLE)` |
| 8 | noble, pour le mur noble (royal) | validé | `escaliers.droit('noble', 122, 80, falaises.TONS_NOBLES)` |
| 9 | rustique, pour le mur rustique (ailleurs) | validé | `escaliers.droit('pente', 122, 60, falaises.TONS_RUSTIQUES)` |
| 10 | le mur noble | validé | `falaises.mur_taille()[-60:, :220]` |
| 11 | le mur rustique | validé | `falaises.mur_rustique()[-60:, :220]` |
| 12 | l'escalier d'intérieur | validé | `meubles.rends(meubles.escalier(0, 0, 2), (170, 130, 85, 105))` |

## Rochers et falaises (la roche ne se voit que de face : `kit_falaise.butte`)
`art/reserve/roche.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | la paroi choisie | validé | `Image.fromarray(kit_falaise.rochers()[:100, :300].astype('uint8'))` |
| 2 | le rocher 1A | validé | `rochers.ROCHERS['1A']()` |
| 3 | le rocher 1C | validé | `rochers.ROCHERS['1C']()` |
| 4 | le rocher 1E | validé | `rochers.ROCHERS['1E']()` |
| 5 | le rocher 2E | validé | `rochers.ROCHERS['2E']()` |
| 6 | le rocher 3A | validé | `rochers.ROCHERS['3A']()` |
| 7 | le rocher 4A | validé | `rochers.ROCHERS['4A']()` |
| 8 | le rocher 4C | validé | `rochers.ROCHERS['4C']()` |

## Arbres (50 validés, ne plus y toucher ; `arbres.quel(code)` ; se coupent : 1A, 1D, 1E ; jeune : 1C)
`art/reserve/arbres.png`

1 = 1A, 2 = 1B, 3 = 1C, 4 = 1D, 5 = 1E, 6 = 1F, 7 = 2A, 8 = 2B, 9 = 2C, 10 = 2D, 11 = 2E, 12 = 2F, 13 = 3A, 14 = 3B, 15 = 3C, 16 = 3D, 17 = 3E, 18 = 3F, 19 = 4A, 20 = 4B, 21 = 4C, 22 = 4E, 23 = 4F, 24 = 5A, 25 = 5B, 26 = 5C, 27 = 5E, 28 = 5F, 29 = 6A, 30 = 6C, 31 = 6D, 32 = 6E, 33 = 6F, 34 = 7A, 35 = 7B, 36 = 7C, 37 = 7D, 38 = 7E, 39 = 8A, 40 = 8B, 41 = 8C, 42 = 8D, 43 = 8E, 44 = 8F

## Sols et routes (`sols.matiere` : 256 × 256, sans couture ; les routes : `pave.py`, dans `monde.lieu`)
`art/reserve/sols.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | herbe | validé | `Image.fromarray(sols.matiere('herbe')).crop((0, 0, 110, 90))` |
| 2 | prairie | validé | `Image.fromarray(sols.matiere('prairie')).crop((0, 0, 110, 90))` |
| 3 | bois | validé | `Image.fromarray(sols.matiere('bois')).crop((0, 0, 110, 90))` |
| 4 | noire | validé | `Image.fromarray(sols.matiere('noire')).crop((0, 0, 110, 90))` |
| 5 | marais | validé | `Image.fromarray(sols.matiere('marais')).crop((0, 0, 110, 90))` |
| 6 | alpage | validé | `Image.fromarray(sols.matiere('alpage')).crop((0, 0, 110, 90))` |
| 7 | mont | validé | `Image.fromarray(sols.matiere('mont')).crop((0, 0, 110, 90))` |
| 8 | champ | validé | `Image.fromarray(sols.matiere('champ')).crop((0, 0, 110, 90))` |
| 9 | chemin | validé | `Image.fromarray(sols.matiere('chemin')).crop((0, 0, 110, 90))` |
| 10 | sable | validé | `Image.fromarray(sols.matiere('sable')).crop((0, 0, 110, 90))` |
| 11 | poussiere | validé | `Image.fromarray(sols.matiere('poussiere')).crop((0, 0, 110, 90))` |
| 12 | la route | validé | `Image.open(ART+'/pieces/routes.png').crop((20, 36, 270, 246))` |
| 13 | le chemin | validé | `Image.open(ART+'/pieces/routes.png').crop((20, 400, 270, 550))` |
| 14 | le sentier | validé | `Image.open(ART+'/pieces/routes.png').crop((520, 740, 770, 850))` |
| 15 | la pierre des routes | validé | `Image.open(ART+'/kit/matieres/pierre-route.png').crop((0, 0, 220, 110))` |
| 16 | la borne cerclée de fer | validé | `borne()` |

## Eau, pontons, barques, ponts
`art/reserve/eau.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | la barque, vers le sud | validé | `barques.barque('s')` |
| 2 | la barque, vers le nord | validé | `barques.barque('n')` |
| 3 | la barque du port | validé | `barques.barque('s', 1, 'port')` |
| 4 | le ponton du lac | validé | `Image.open(ART+'/pieces/lac-pontons.png').crop((500, 90, 690, 420))` |
| 5 | le pont suspendu (longueur, pente, creux au choix) | validé | `camp_foret2.pont_seul(200, 0, 18)` |
| 6 | l'échelle de perches et de cordes | validé | `camp_foret2.echelle_seule(100)` |
| 7 | le pont du port | validé | `Image.open(ART+'/pieces/pont-du-port.png').crop((440, 300, 830, 725))` |
| 8 | le pont de bois, d'ouest en est | validé | `Image.open(ART+'/kit/ile-porte-guilde-est.png').crop((780, 595, 975, 862))` |
| 9 | l'écueil, grand | validé | `ecueils.ecueil('grand', 0)[0]` |
| 10 | l'écueil, dent | validé | `ecueils.ecueil('dent', 1)[0]` |
| 11 | l'écueil, moyen | validé | `ecueils.ecueil('moyen', 2)[0]` |
| 12 | l'écueil, plat | validé | `ecueils.ecueil('plat', 3)[0]` |
| 13 | l'écueil, petit | validé | `ecueils.ecueil('petit', 4)[0]` |
| 14 | le très gros rocher de mer | validé | `ecueils.ecueil('geant', 0)[0]` |
| 15 | le rocher de mer haut | validé | `ecueils.ecueil('haut', 1)[0]` |

## Les camps de bandits (validés le 2/1/2027 ; les camps entiers : `camp_foret2.py`, `camp_lac2.py`, `camp_dun.py`)
`art/reserve/camps.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | la tente à faîte | validé | `camp_foret2.tente2()[0]` |
| 2 | la tente ronde, en peaux | validé | `camp_foret2.cone()[0]` |
| 3 | la tente ronde, en lin | validé | `camp_foret2.cone(42, 92, 6, False, False)[0]` |
| 4 | l'entrée d'une grotte à deux lits | validé | `camp_dun.gueule(68, 56, 1, lits=2)[0]` |
| 5 | l'entrée d'une base, en fondu noir | validé | `camp_dun.gueule(84, 80, 2, chef=True, fondu=True)[0]` |
| 6 | un rocher à grotte, nu | validé | `camp_dun.roc(camp_dun.ROCS['est'][2], 6)[0]` |
| 7 | le palier accroché à la roche | validé | `camp_dun.perron(-62, 62, 118)[0]` |
| 8 | le mouton, avec son trait noir | validé | `camp_dun.troupeau()[0]` |

## Petites pièces du dehors (le bois : `copies.py`, dessinées une fois puis copiées)
`art/reserve/dehors.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | la cour de travail, stade 1 | validé | `cours.cour('travail', 1)` |
| 2 | la cour de travail, stade 2 | validé | `cours.cour('travail', 2)` |
| 3 | la cour de travail, stade 3 | validé | `cours.cour('travail', 3)` |
| 4 | la bûche | validé | `copies.buche()` |
| 5 | la souche | validé | `copies.souche()` |
| 6 | la branche | validé | `copies.branche()` |
| 7 | le rondin | validé | `copies.rondin(60)` |
| 8 | la vasque de braises | validé | `copies.feu()` |
| 9 | la pierre fendue, sa masse et ses coins | validé | `chantier_carriere.PIECES['fendue'](0)[0]` |
| 10 | les blocs taillés | validé | `chantier_carriere.PIECES['blocs'](1)[0]` |
| 11 | le poteau | validé | `copies.poteau(48, 13)` |
| 12 | la clôture | validé | `copies.cloture(3)` |
| 13 | le buisson | validé | `village.BATIMENTS['buisson'](1, 'hors')` |
| 14 | le panneau | validé | `village.BATIMENTS['panneau'](1, 'plaines')` |
| 15 | l'épave | validé | `village.BATIMENTS['epave'](1, 'port')` |
| 16 | le brasero | validé | `village.BATIMENTS['brasero'](2, 'plaines')` |
| 17 | l'abri (son toit : validé) | validé | `village.BATIMENTS['abri'](1, 'hors')` |
| 18 | le puits, palier 1 | validé | `dehors.puits(1, 'plaines')` |
| 19 | le puits, palier 2, aux plaines | validé | `dehors.puits(2, 'plaines')` |
| 20 | le puits, palier 2, au port | validé | `dehors.puits(2, 'port')` |
| 21 | le puits, palier 2, aux montagnes | validé | `dehors.puits(2, 'montagnes')` |
| 22 | le puits, palier 2, à la guilde | validé | `dehors.puits(2, 'hors')` |
| 23 | la couchette | validé | `dehors.couchette()` |
| 24 | un trésor : la barrique échouée | validé | `tresors.TOUS['barrique'](0)` |
| 25 | un trésor : la barrique échouée, ouvert | validé | `tresors.TOUS['barrique'](1)` |
| 26 | un trésor : le tronc creux | validé | `tresors.TOUS['tronc'](0)` |
| 27 | un trésor : le tronc creux, ouvert | validé | `tresors.TOUS['tronc'](1)` |
| 28 | un trésor : le wagonnet oublié | validé | `tresors.TOUS['wagonnet'](0)` |
| 29 | un trésor : le wagonnet oublié, ouvert | validé | `tresors.TOUS['wagonnet'](1)` |
| 30 | un trésor : la brique qui bouge | validé | `tresors.TOUS['ruine'](0)` |
| 31 | un trésor : la brique qui bouge, ouvert | validé | `tresors.TOUS['ruine'](1)` |
| 32 | un trésor : la barque retournée | validé | `tresors.TOUS['barque'](0)` |
| 33 | un trésor : la barque retournée, ouvert | validé | `tresors.TOUS['barque'](1)` |
| 34 | un trésor : la cloche tombée | validé | `tresors.TOUS['cloche'](0)` |
| 35 | un trésor : la cloche tombée, ouvert | validé | `tresors.TOUS['cloche'](1)` |
| 36 | un trésor : le gros épouvantail | validé | `tresors.TOUS['epouvantail'](0)` |
| 37 | un trésor : le gros épouvantail, ouvert | validé | `tresors.TOUS['epouvantail'](1)` |
| 38 | la marque de la bande de la forêt (la hache) | validé | `marques.sur('foret')` |
| 39 | la marque de la bande du massif (le gourdin) | validé | `marques.sur('massif')` |
| 40 | la marque de la bande du lac (l'arête) | validé | `marques.sur('lac')` |
| 41 | l'étal, tier 1 | validé | `marche.etal(1)` |
| 42 | l'étal, tier 2 | validé | `marche.etal(2)` |
| 43 | l'étal, tier 3 | validé | `marche.etal(3)` |
| 44 | l'étal incliné, plaines | validé | `marche.etal34(3, 'plaines', -1, 'ouvert', (1, 1, 1), 'tout')` |
| 45 | l'étal incliné, port | validé | `marche.etal34(3, 'port', 1, 'ouvert', (1, 1, 1), 'tout')` |
| 46 | l'étal incliné, montagnes | validé | `marche.etal34(3, 'montagnes', 1, 'ouvert', (1, 1, 1), 'tout')` |
| 47 | l'étal incliné, guilde | validé | `marche.etal34(3, 'hors', -1, 'ouvert', (1, 1, 1), 'tout')` |
| 48 | la fontaine au renard | validé | `fontaines.fontaine('plaines')` |
| 49 | la fontaine au vison | validé | `fontaines.fontaine('port')` |
| 50 | la fontaine à l'ours | validé | `fontaines.fontaine('montagnes')` |
| 51 | la fontaine à la balance | validé | `fontaines.fontaine('guilde')` |
| 52 | le chêne en bac | validé | `place.arbre('plaines')` |
| 53 | le sapin en bac | validé | `place.arbre('montagnes')` |
| 54 | le pin en bac | validé | `place.arbre('port')` |
| 55 | l'ancre du port | validé | `place.ancre()` |
| 56 | l'ours de l'esplanade du trône | validé | `place.ours_pierre()` |
| 57 | l'ardoise du chef de la guilde | validé | `place.tableau()` |
| 58 | l'ourse et son petit | validé | `place.ourse()` |
| 59 | la barque chargée | validé | `barques.barque('n', 3, 'port')` |
| 60 | des marchandises : le bois | validé | `denrees.piece('bois')` |
| 61 | des marchandises : la paille | validé | `denrees.piece('paille')` |
| 62 | des marchandises : le lin | validé | `denrees.piece('lin')` |
| 63 | des marchandises : la farine | validé | `denrees.piece('farine')` |
| 64 | des marchandises : les pierres taillées | validé | `denrees.piece('pierres')` |
| 65 | des marchandises : la charrette de pierres | validé | `denrees.piece('chariot')` |
| 66 | des marchandises : la viande | validé | `denrees.piece('viande')` |
| 67 | des marchandises : la laine | validé | `denrees.piece('laines')` |
| 68 | des marchandises : le poisson qui sèche | validé | `denrees.piece('sechoir')` |
| 69 | des marchandises : le poisson | validé | `denrees.piece('poisson')` |
| 70 | des marchandises : l'ail des ours | validé | `denrees.piece('ail')` |
| 71 | l'arbre d'une place au premier niveau | validé | `place.arbre_nu()` |
| 72 | l'étal sans marchand | validé | `marche.etal(3, 'port', 'ferme')` |
| 73 | l'étal de la guilde, tier 1 | validé | `marche.comptoir(1)` |
| 74 | l'étal de la guilde, tier 2 | validé | `marche.comptoir(2)` |
| 75 | l'étal de la guilde, tier 3 | validé | `marche.comptoir(3)` |
| 76 | les caisses | validé | `marche.tas(0)` |
| 77 | la charrette et ses sacs | validé | `marche.charrette()` |
| 78 | la tombe : la dalle | validé | `dehors.tombe(1, 'montagnes')` |
| 79 | l'échafaudage de perches (stade 1) | validé | `dehors.chantier(1)` |
| 80 | la charpente (stade 2) | validé | `dehors.chantier(2)` |
| 81 | l'échafaudage à escalier (stade 3) | validé | `dehors.chantier(3)` |
| 82 | le lampadaire | validé | `dehors.reverbere(1, 'plaines')` |
| 83 | le lampadaire, dans l'autre sens | validé | `dehors.reverbere(1, 'plaines', 0, -1)` |

## La place forte des plaines (`chateau.py`, `cour_du_roi.py` ; ses sols : `cour_du_roi.sol_…`)
`art/reserve/place-forte.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | le trésor, palier 3 | validé | `tresor.tresor3()[0]` |
| 2 | la bassine de la poule | validé | `tresor.bassine(1)[0]` |
| 3 | la bassine de pierre | validé | `tresor.bassine(3)[0]` |
| 4 | le dortoir, palier 1 | validé | `dortoir.dortoir(1)[0]` |
| 5 | le dortoir, palier 2 | validé | `dortoir.dortoir(2)[0]` |
| 6 | le cachot, palier 1 | validé | `cachot.cachot(1)[0]` |
| 7 | le cachot, palier 2 | validé | `cachot.cachot(2)[0]` |
| 8 | le trésor, palier 1 | validé | `tresor.tresor1()[0]` |
| 9 | le trésor, palier 2 | validé | `tresor.tresor2()[0]` |
| 10 | le dortoir, palier 3 | validé | `dortoir3.dortoir3()[0]` |
| 11 | la grande fenêtre de taverne | validé | `dortoir3.grande_fenetre()` |
| 12 | le cachot, palier 3 | validé | `cachot3.cachot3()[0]` |
| 13 | la grille d'une cellule | validé | `Image.fromarray(cachot3.porte_cellule())` |
| 14 | le portail : arc, herse, vantaux | validé | `Image.fromarray(rempart.arche(84, 90))` |
| 15 | la grille des coffres | validé | `Image.fromarray(rempart.arche(84, 74, 'coffres', 'basse', rails=(77, 37, 7)))` |
| 16 | le guichet | validé | `Image.fromarray(rempart.arche(88, 97, 'paie', None, k=.42))` |
| 17 | la petite fenêtre des tours | validé | `Image.fromarray(rempart.fente())` |
| 18 | le petit drapeau des plaines | validé | `barques.pavillon('plaines')` |
| 19 | le château, palier 3 | validé | `chateau.chateau()[0]` |
| 20 | le bac de fleurs du roi | validé | `cour_du_roi.PIECES['parterre']()[0]` |
| 21 | l'arbre en bac du roi | validé | `cour_du_roi.PIECES['arbre_roi']()[0]` |
| 22 | le renard couronné | validé | `cour_du_roi.PIECES['bronze']()[0]` |
| 23 | le puits du roi | validé | `cour_du_roi.PIECES['puits_roi']()[0]` |
| 24 | le drapeau du jardin | validé | `cour_du_roi.PIECES['mat_roi']()[0]` |
| 25 | le banc de pierre | validé | `cour_du_roi.PIECES['banc']()[0]` |
| 26 | la tribune du roi | validé | `terrain.PIECES['tribune']()[0]` |
| 27 | l'abri des armes | validé | `terrain.PIECES['armes']()[0]` |
| 28 | l'homme de paille | validé | `terrain.PIECES['homme']()[0]` |
| 29 | la cible | validé | `terrain.PIECES['cible1']()[0]` |
| 30 | le mur des cibles | validé | `terrain.PIECES['butte']()[0]` |

## La ville des montagnes (`trone.py` ; la cathédrale : `cathedrale.py`, `cathedrale_paliers.py`, `ile_tresor.py`, ses sols : `art/kit/ile-tresor-sol*.png`)
`art/reserve/ville-montagnes.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | le château des montagnes | validé | `trone.prete()[0]` |
| 2 | la cathédrale du trésor, palier 1 | validé | `Image.open(ART+'/kit/ile-tresor-corps-1.png')` |
| 3 | la cathédrale du trésor, palier 2 | validé | `Image.open(ART+'/kit/ile-tresor-corps-2.png')` |
| 4 | la cathédrale du trésor, palier 3 | validé | `Image.open(ART+'/kit/ile-tresor-corps.png')` |

## Bâtiments (`village.BATIMENTS[nom](stade, pays, var)`) : « pas mal, mais pas assez grandiose » → en reprendre les murs, les toits, les fenêtres ; chercher une autre silhouette
`art/reserve/batiments.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | la maison du port, stade 1 | validé | `village.BATIMENTS['maison'](1, 'port')` |
| 2 | la maison du port, stade 2 | validé | `village.BATIMENTS['maison'](2, 'port')` |
| 3 | la maison du port, stade 3 | validé | `village.BATIMENTS['maison'](3, 'port')` |
| 4 | la maison des montagnes, stade 1 | validé | `village.BATIMENTS['maison'](1, 'montagnes')` |
| 5 | la maison des montagnes, stade 2 | validé | `village.BATIMENTS['maison'](2, 'montagnes')` |
| 6 | la maison des montagnes, stade 3 | validé | `village.BATIMENTS['maison'](3, 'montagnes')` |
| 7 | le toit de terre cuite, les maisons (le toit seul) | validé | `village.BATIMENTS['maison'](2, 'plaines')` |
| 8 | le toit de bardeaux, les métiers et la guilde | validé | `village.BATIMENTS['auberge'](2, 'hors')` |
| 9 | le toit de planches, les granges et les moulins (le toit seul) | validé | `village.BATIMENTS['grange'](2, 'plaines')` |
| 10 | le toit de tuiles vertes, ce qui est au roi | validé | `village.BATIMENTS['caserne'](2, 'plaines')` |
| 11 | la taverne | validé | `village.BATIMENTS['taverne'](2, 'plaines')` |
| 12 | le phare | validé | `village.BATIMENTS['phare'](1, 'port')` |

## Meubles et postes (`meubles.py` : chaque fonction rend des formes, `meubles.rends` les dessine ; les ateliers validés : `atelier.py`, `moulin.py`)
`art/reserve/meubles.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | l'établi de bois | validé | `meubles.rends(meubles.etabli(-26, 0, 1, 1), (170, 130, 85, 105))` |
| 2 | l'établi de pierre | validé | `meubles.rends(meubles.etabli(-26, 0, 1, 2), (170, 130, 85, 105))` |
| 3 | l'établi de fer | validé | `meubles.rends(meubles.etabli(26, 0, -1, 3), (170, 130, 85, 105))` |
| 4 | la forge | validé | `meubles.rends(meubles.forge(0, 2), (170, 130, 85, 105))` |
| 5 | la meule | validé | `meubles.rends(meubles.meule(0, 0), (170, 130, 85, 105))` |
| 6 | le bac de trempe | validé | `meubles.rends(meubles.bac(0, 0), (170, 130, 85, 105))` |
| 7 | le chevalet | validé | `meubles.rends(meubles.chevalet(0, 0), (170, 130, 85, 105))` |
| 8 | le coffre | validé | `meubles.rends(meubles.coffre(0, 0), (170, 130, 85, 105))` |
| 9 | le coffre ouvert | validé | `meubles.rends(meubles.coffre(0, 0, 1), (170, 130, 85, 105))` |
| 10 | le comptoir | validé | `meubles.rends(meubles.comptoir(-37, 37, 0), (170, 130, 85, 105))` |
| 11 | le tonneau | validé | `meubles.rends(meubles.tonneau(0, 0), (170, 130, 85, 105))` |
| 12 | la caisse de pierre | validé | `meubles.rends(meubles.caisse(0, 0, 'pierre'), (170, 130, 85, 105))` |
| 13 | les bûches | validé | `meubles.rends(meubles.buches(0, 0), (170, 130, 85, 105))` |
| 14 | les planches | validé | `meubles.rends(meubles.planches(-13, 0), (170, 130, 85, 105))` |
| 15 | le four à pain | validé | `meubles.rends(meubles.four(0, 0), (170, 130, 85, 105))` |
| 16 | le pétrin | validé | `meubles.rends(meubles.petrin(0, 0, 66), (170, 130, 85, 105))` |
| 17 | la table | validé | `meubles.rends(meubles.table(-30, 30, 0), (170, 130, 85, 105))` |
| 18 | le banc | validé | `meubles.rends(meubles.banc(-20, 20, 0), (170, 130, 85, 105))` |
| 19 | le tabouret | validé | `meubles.rends(meubles.tabouret(0, 0), (170, 130, 85, 105))` |
| 20 | le métier à tisser | validé | `meubles.rends(meubles.metier(0, 0), (170, 130, 85, 105))` |
| 21 | le rouet | validé | `meubles.rends(meubles.rouet(0, 0), (170, 130, 85, 105))` |
| 22 | la cheminée | validé | `meubles.rends(meubles.cheminee(0, 0), (170, 130, 85, 105))` |
| 23 | le foudre | validé | `meubles.rends(meubles.foudre(0, 0), (170, 130, 85, 105))` |
| 24 | l'alambic | validé | `meubles.rends(meubles.alambic(0, 0), (170, 130, 85, 105))` |
| 25 | le lit | validé | `meubles.rends(meubles.lit(0, 0, facades.PAYS['plaines']['tissu']), (170, 130, 85, 105))` |

## Bannières et emblèmes (la moitié dessinée, le reflet rendu, puis la lumière)
`art/reserve/emblemes.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | la bannière au renard (plaines) | validé | `fort.etendard('plaines')` |
| 2 | la bannière au vison (port) | validé | `fort.etendard('port')` |
| 3 | la bannière à l'ours (montagnes) | validé | `fort.etendard('montagnes')` |
| 4 | la bannière à l'abeille (guilde, en attendant un vote) | validé | `fort.etendard('guilde')` |

## La poule d'or : la paonne, 14 px, la moitié de quelqu'un (`poule_anime.image('paonne', vue, animation, t)` : marcher, picorer, affoler, pondre ; huit directions)
`art/reserve/poule.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | la paonne, de face | validé | `Image.fromarray(poule_anime.image('paonne', 'S', 'marcher', 1))` |
| 2 | la paonne, de profil | validé | `Image.fromarray(poule_anime.image('paonne', 'E', 'marcher', 1))` |
| 3 | la paonne, de dos | validé | `Image.fromarray(poule_anime.image('paonne', 'N', 'marcher', 1))` |
| 4 | la paonne, dans le sac | validé | `objets.paonne()` |

## Les gens (`outils.tient(métier, royaume, objet, vue, palier)` ; un habitant de l'île : `monde.Q(nom)` et `monde.pose_`) et les bêtes
`art/reserve/gens.png`

| n° | la pièce | état | l'appel |
|---|---|---|---|
| 1 | fermier | validé | `outils.tient('fermier', 'plaines', 'faux', 'S', 3)` |
| 2 | bûcheron | validé | `outils.tient('bûcheron', 'plaines', 'hache', 'S', 3)` |
| 3 | meunier | validé | `outils.tient('meunier', 'plaines', 'pelle', 'S', 3)` |
| 4 | outilleur | validé | `outils.tient('outilleur', 'plaines', 'marteau', 'S', 3)` |
| 5 | pêcheur | validé | `outils.tient('pêcheur', 'port', 'canne', 'S', 3)` |
| 6 | mineur | validé | `outils.tient('mineur', 'port', 'bêche', 'S', 3)` |
| 7 | herboriste | validé | `outils.tient('herboriste', 'port', 'serpe', 'S', 3)` |
| 8 | berger | validé | `outils.tient('berger', 'montagnes', 'houlette', 'S', 3)` |
| 9 | carrier | validé | `outils.tient('carrier', 'montagnes', 'pioche', 'S', 3)` |
| 10 | tisserand | validé | `outils.tient('tisserand', 'montagnes', 'aiguille', 'S', 3)` |
| 11 | le garde, armure de fer | validé | `protections.porte('garde', 'plaines', 'S', 3)` |
| 12 | le garde, sac et laine | validé | `protections.porte('garde', 'port', 'S', 2, 2)` |
| 13 | le roi | validé | `protections.porte('roi', 'montagnes', 'S', 0)` |
| 14 | le bandit | validé | `combattants.bandit('bandit', 'bande_lac', 'S', 1)` |
| 15 | le mouton | validé | `berger.mouton()` |

## Des images entières pour exemple
| quoi | ce qu'il en a dit | à ne pas y prendre |
|---|---|---|
| les intérieurs (`batiments/` : maison, maison longue, taverne et son étage, auberge, guilde, herboriste, tisserand, meunier, outilleur, caserne, château, donjon, palais ; tous les paliers) | « Ya beaucoup de bonne chose sur ces dessins […] le reste doit pouvoir servir d'exemple » | le vaisselier, le poêle, l'enclume, l'étagère, l'ancre au sol, les balances, les bannières à losange, les paillassons de la guilde, le tapis rouge ou violet du trône (le vert va) |
| les écrans (`ecrans/`) : les cadres, le carnet, les icônes | « J'aime bien l'interface » | tout le décor derrière (toits de paille, moulin, puits, étal) |
| les marchés des plaines et du port, le quai du port, les fontaines, les marchandises (`kit/`) | pas touchés : deuxième revue (2/1/2027) | la ferraille |
| les bateaux-maisons (`batiments/facades-navires.png`) | « sont pas horrible comme source d'inspiration mais bon, sont pas parfait » (2/1/2027) | s'en inspirer, ne pas les copier |
| l'intérieur des repaires du lac et du Pays de Dun, la planche des meubles, les sols (`batiments/repaire-*`, `batiments/meubles.png`, `nature/sols.png`) | pas touchés : troisième revue (2/1/2027) | l'enclume, le soufflet, les outils au mur, le panier vide, l'étagère, le poêle, l'ancre au sol |
| le bois (`ile/ile-vit-bois.gif`) | « sauf 47 le bois on peut tout enlever » | rien |

## À ne pas reprendre
| quoi | ce qu'il en a dit | où ça en est |
|---|---|---|
| la maison des plaines, stade 1 | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| la maison des plaines, stade 2 | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| la maison des plaines, stade 3 | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| l'outilleur | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| le moulin | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| la grange | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| la cabane | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| des marchandises : la ferraille | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| le mât et sa bannière | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| le voilier | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| l'enclume | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| le vaisselier | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| le poêle | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| l'étagère | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| le rocher 2A | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| le rocher 2C | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| le rocher 3C | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| le rocher 4E | « non », revue « on garde ou on jette ? » (2/1/2027) | refusée : en partir d'une autre, validée |
| les scènes animées : les échanges, le voleur, entrer, la barque, monter, l'embuscade, la veillée, le mariage, l'adoubement, la poule rendue, le raid, l'écran de titre | touchées une par une, troisième revue (2/1/2027) | à refaire ; gardés : le combat (`gestes/combat.gif`), la promenade de la poule |
| les vieux modèles du port et des montagnes : le phare court, le puits, l'étal à rayures, la tour de guet (`facades-port`, `facades-montagnes`) | « tout ce qui à été validé en mieux ailleurs, […] l'ancien modèle dégage » (2/1/2027) | les pièces de la réserve, du même nom |
| dans les ateliers : les outils au mur (`meubles.panneau`), le soufflet (`meubles.soufflet`), le panier vide (`meubles.panier`) | « ça », « ça si c'est vide », troisième revue (2/1/2027) | un panier plein va ; le reste, à refaire |
| le trésor dans la grotte, derrière les cascades | « tout », troisième revue (2/1/2027) | abandonné |
| les grandes balances d'or posées au sol de la guilde (`meubles.romaine`) | touché, pas validé : deuxième revue (2/1/2027) | un objet plus petit, sur le comptoir (`meubles.comptoir`) |
| les bannières unies à losange, à barre dorée (`meubles.banniere`) | touché, pas validé : deuxième revue (2/1/2027) | l'étendard avec la bête du royaume (`fort.etendard`) |
| les longs paillassons des deux portes de la guilde (`salle.Salle.tapis`, côtés) | touché, pas validé : deuxième revue (2/1/2027) | à refaire |
| l'ancre grise posée sur le plancher (`meubles.ancre`) | touché, pas validé : deuxième revue (2/1/2027) | l'ancre du port (`place.ancre`) |
| le long tapis à carreaux devant le trône, rouge ou violet (`palais.py`) | touché, pas validé : deuxième revue (2/1/2027) | le tapis des marches du roi, un filet d'or (`chateau.tapis`) |
| la taverne dans le chêne (`taverne_chene.py`) | touché, pas validé : deuxième revue (2/1/2027) | la taverne validée de la réserve |
| les maisons des parcelles à bâtir (`chantier.py`, la planche) | touché, pas validé : deuxième revue (2/1/2027) | l'animation du chantier (`batiments/chantier.gif`), gardée |
| la vue de la porte nord de la guilde (`vues.py`), la vue de la forêt noire (`communes.py`) | touché, pas validé : deuxième revue (2/1/2027) | les pièces validées : la muraille de la guilde, les arbres noirs |
| les paysages d'avant la nouvelle carte (`paysages.py`, `ile-vit-*`) | touché, pas validé : deuxième revue (2/1/2027) | seul le bois est gardé (`ile/ile-vit-bois.gif`) |
| le vieux moulin à roue, le vieux puits à toit de paille, le vieil étal, derrière les écrans | touché, pas validé : deuxième revue (2/1/2027) | `dehors.puits`, `marche.etal` ; le moulin, à refaire |
| les tours du cachot des montagnes à six cellules claires ; une porte sur leur flanc | « les barreaux, les cages sont moches », « une porte ici n'a aucun sens, on ne voit pas la porte » (2/1/2027) | la grande grille de face, refusée aussi (« les barreaux, toujours pas fan », 2/1/2027) ; la fenêtre carrée, redessinée (`cachot_tours.fen`), à valider |
| une tour posée sur un rocher ordinaire | « travailler une roche exprès pour poser les trucs dessus » (2/1/2027) | une roche à replat (`cachot_tours.replat`), et quatre autres, validées (`cachot_tours.roche_de`) |
| un bâtiment en forme de bête ou d'objet (le cachot-renard, l'œuf de verre géant) | « c'est partir trop loin » (29/12) | une architecture : une masse énorme, des tours, un pont, une cour sur le toit (`maisons_du_roi.py`) |
| une pièce sortie d'un ensemble validé (le tas de bois tout seul) | « elle fonctionnerait pas, je l'ai valider dans un ensemble » (28/12) | l'ensemble entier : `cours.cour('travail', stade)` |
| un cercle de fer dans une caisse | « la roue en fer c'est pas très explicite » (28/12) | des outils qu'on reconnaît : une hache, une pioche (`denrees.outils_`) |
| une peinture bleue sur le visage, des griffes sous les yeux | « ça fait comme des pleurs » (28/12) | du violet, du rouge, une cicatrice, des boucles d'oreilles (`accords.teintes`) |
| l'eau figée qui tombe d'une fontaine | « ça fera trop bizarre » tant que rien ne bouge (28/12) | des bassins pleins ; les jets à part (`fontaines.jets_`) |
| les côtés rabattus de l'épouvantail ouvert | « la couture ne s'ouvre pas de ce côté » (28/12) | il s'ouvre le long de sa couture (`tresors.epouvantail`) |
| un grand ours sculpté, réaliste ; des statues peluches aux gros yeux | « ça n'a pas à être menaçant / guerrier », « pas mignon pour être mignon, c'est élégant et subtil » (28/12) | le masque et le corps droit du renard (`sculpture.py`) |
| l'ours sur un rocher, l'eau sous ses pattes | « on ne comprend pas trop d'où sort l'eau » (28/12) | des gradins, une bouche de bronze, une vasque (`fontaines.montagnes`) |
| deux caisses claires empilées | « font slop », « de carton » (28/12) | des caisses de planches clouées (`marche.caisse_`) |
| l'œuf fêlé, marque du Pays de Dun | « je voulais le gourdin » (28/12) | le gourdin (`marques.py`) |
| un étal d'un royaume à la guilde | « c'est seulement les marchands de guilde » (28/12) | quatre comptoirs de la guilde (`marche.comptoir`) |
| des gens assis, des enfants sur une image de présentation | « arrête d'utiliser des enfants », « ya pas d'animation de s'asseoir, n'en fait pas » | des adultes debout |
| un étal de plus par niveau | « partir de 3 étales et faire +1 place sur chaque étale à chaque niveau » | les étals en trois tiers (`marche.py`) |
| l'enclos des moutons ; un poulailler, des poules ordinaires | « pas ouf, ça servirait à quoi ? », « pas de poule classique dans le royaume (je veux pas que le joueur soit confus) » | les moutons sont libres ; une seule poule, la dorée, sur son nid |
| un coffre pour tous les trésors cachés | « ce serait mieux d'avoir autre chose », « différents types » | des objets faits de main d'homme (`tresors.py`), à choisir |
| les trésors : la souche, la jarre, la dalle, le sac dans le buisson, le tas de pierres | « super moches », « la barrique j'aime bien l'idée, le reste pas fan » | `tresors.py` |
| la paillasse de paille | « les couchettes sont vraiment moches », « les lits sont jolis » | un lit bas de rondins, couverture tissée (`dehors.couchette`) |
| les stèles, les croix, la pierre levée, le petit toit, le bouquet sur une tombe | « la D » (28/12) | la dalle (`dehors.tombe`) |
| de la paille, des brins, du fouillis dans un contenant vide | « ça fait slop un peu l’intérieur » | une paroi qui s’enfonce, ses planches, un fond (`tresors.creux`) |
| la patte de poule sur les cachettes, le tapis rouge devant les marchands de la guilde | « ce serait le symbole des bandits ? », « tu leur fais autre chose » | `marques.py`, `marche.couture` |
| la tombe avec sa terre, son tertre | « la terre ça me dérange » | la dalle dans l’herbe (`dehors.tombe`) |
| le feu de camp, le rond de pierres | « évite le feu », « les foyers pas ouf » | la vasque de braises, la même partout (`copies.feu`) |
| le petit coffre sur l'étal | « pas ouf » | la balance et un livre de comptes (`marche.py`) |
| un deuxième potager pareil quand la maison grandit ; des poules dans une cour | « pas trop fan des champs qui deviennent deux champs », « pas de poule » | la cour de travail (`cours.py`) |
| pour la guilde : une balance, un loup, du noir | « trop complexe », « je préfère pas prendre un prédateur de poule », « trop différent des autres royaumes » | une bête qui ne mange pas les poules, une tête d'or (`emblemes.py`) |
| le mur gris noble avec l'escalier rustique | « ça va pas avec le mur » | deux murs, deux escaliers (`plan.NOBLES`) |
| un très gros rocher à chaque bout de falaise | « tu mets trop souvent le rocher » | seulement là où une falaise s'écrase sur un endroit plat (`plan.EBOULIS`) |
| le toit de paille des plaines | « j'aime pas vraiment le toit en paille » | quatre toits selon l'usage (`couvertures.USAGES`) |
| les fenêtres calculées, toutes différentes ; le cadre épais de bois clair | « fais une fenêtre, applique-toi, et ensuite tu la copies », « pas fan du contour des fenêtres » | une famille de cinq formes (`copies_mur.fenetre`) |
| les griffes de fer de la grue, les cales sous les blocs, le toit de mousse de la cabane | « la pince tient bizarrement la pierre », « le pied supporte du vide », « on est à la montagne » | deux cordes et un crochet, des blocs au sol, des lauzes |
| les rochers au pied des phares, la poule dorée des moulins | « on ne peut pas accéder au devant », « seule la poule d'or sera dorée » | le phare seul, les écueils dans la mer (`ecueils.py`), une poule blanche |
| la muraille beige, les cinq autres familles de murs, B2 à B5 | trop de noir, pas le style des personnages | `archives/kit_styles.py` |
| les murs, parois et ponts calculés en biais ou en courbe (`remparts.py`, `falaises.py`) | « slop complet » | les murs sont remplacés (`fort.py`) ; les parois encore dans l'île, à remplacer par `kit_falaise.py` |
| la tour de guet, l'arbre de guet (`village.guet`) | « pas fan » | à refaire |
| les tentes (`village.tente`, `repaire.tente`) | « la texture, j'aime pas », « les murs sont à revoir » | les tentes des camps (`camp_foret2.tente2`, `cone`) |
| la couchette de la grotte | « vraiment laide » | `dehors.couchette` |
| l'écu (`meubles.armoiries`) | « moche » | la bannière au renard à la place |
| le fond des enseignes (`facades.enseigne`, `affiche`) | « une couleur unie un peu moche » | à refaire |
| le linge (`facades.linge`) | « à revoir » | à refaire |
| les os devant l'antre (`decor.antre`) | « pas assez joli » | `antre.antre` (« ça va », 28/12) |
| le feu de camp (`village.feu`) | « évite de faire de vraies flammes, mieux vaut laisser des braises » | à refaire avec les braises de `copies.feu` |
| les étoiles de l'assommé (`vie.py`) | « à revoir » | à refaire |
| le loup et le monstre (`betes.py`) | « robotique », « il marche à l'envers » | à refaire |
| la poule d'or (`objets.poule`) | « pas assez stylé » | à refaire |
| les têtes d'animaux de 11 px (`remparts.BETES`) | le renard de 9 px : « moche », pas symétrique | redessiner en grand, comme `fort.TETE` |
| la rampe lisse, l'éventail, les rondins | pas retenus | commit f06b1cd |
| le parapet de pierre du ponceau | « slop » (quatre fois, 28/12) | le pont de bois accepté, plus petit (`ponts.py`, `plan.PETITS`) |
| les gros blocs gris unis sur une façade | « pas fan de cette texture » (28/12) | la brique de la muraille, le torchis et le bois (`facades.py`) |
| les nodes de lapis-lazuli de la carrière | « pas trop trop fan » (28/12) | les veines blanches seulement |
| les rochers en rang sur le sol nu de la carrière | « zone avec des ressources » (28/12) | des éperons soudés à la paroi (`carriere.eperon`) |
| la meule de pierre appuyée au mur du moulin | « super moche » (28/12) | des gerbes (`moulin_pont.BLES`) |
| les sacs de farine unis | « manque toujours de texture » (28/12) | le sac du meunier (`meubles.SAC`) |
| une porte penchée sur l'angle d'une tour | « une porte classique », de face, en haut (28/12) | `porte34.Porte.de_face` |
| le palier carré en haut d'un escalier, contre un mur vu de côté | « tu pourrais couper la plateforme » (28/12) | `fort.longe(…, bout=True)` |
| la chèvre à trois perches de la carrière, les blocs taillés unis | « trop simple », « pas assez de texture » (28/12) | `grue.py`, `chantier_carriere.pierre` |
| un chapeau posé sur un poteau de bois, quel qu’il soit | « la couleur est pas ouf », puis « non pas fan des poteaux » (28/12) | `copies.poteau` : équarri, la tête taillée dans le même bois, une entaille claire |
| la même pierre verte pour toutes les murailles ; un champ fauché tout nu | « faudrai une couleurs des murailles » par royaume, « un peu moche » (28/12) | `briques.MURS`, `champs.jachere` |
| un sentier qui arrive droit sur une route, des pierres coupées à son bord | « les transitions des chemin en sentier est pas ouf » (28/12) | il s'évase (`monde.routes`) |
| le torchis beige taché ; des fenêtres posées sans regarder les poteaux | « la texture beige pas ouf », « un peu chelou au niveau des fenêtres » (28/12) | la matière `crepi`, `moulin_pont.py` |
