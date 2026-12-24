// Tous les chiffres du jeu, au même endroit (décision : jamais de chiffre dans le code).
// Unités : l'unité de l'île (0 à 100). Après le premier essai, la marche a été accélérée : 40 unités à la minute
// pour le joueur (×4), 35 pour les PNJ (×3,5) ; un royaume est à environ 1 min 30 du suivant.

export const REGLAGES = {
  /** Taille d'une case du terrain, en unités de l'île (≈ 55 cm : la largeur d'une personne). */
  tuile: 0.05,
  /** Vitesse de marche du joueur, en unités par seconde (décidé après l'essai de la v0.3 : ×4, soit 40 unités à la minute). */
  vitesseMarche: 4 / 6,
  /** Vitesse de marche des PNJ (décidé : ×3,5 ; un peu moins vite que le joueur). */
  vitesseMarchePnj: 3.5 / 6,
  /** Ralentissements selon le sol (décidé : hors de la piste, la forêt noire est lente). */
  ralentissement: { foretDense: 0.5, marais: 0.7, fosse: 0.8, sable: 0.9 } as const,
  /** Sentier +1, chemin +2, route +3 (décidé avec l'utilisateur, déc. 2026) : la vitesse de marche sur eux, par rapport à hors chemin. Les PNJ les préfèrent (A* : le coût d'une case suit la vitesse).
   *  ×1,2 / ×1,4 / ×1,6 (mesuré sur sa carte : aucun trajet de marchand ne traverse un camp ; avec ×1,1 / ×1,2 / ×1,3, on coupait à travers champs et montagnes → guilde passait dans le camp des montagnes). */
  vitesseChemins: { sentier: 1.2, chemin: 1.4, route: 1.6 } as const,
  /** Une journée de jeu, en secondes réelles (10 minutes). */
  dureeJournee: 600,
  /** L'heure du réveil du naufragé, au premier jour (à l'aube : trouvé par les joueurs automatiques, déc. 2026 — à 7 h, la louée du
   *  premier jour, de 7 h à 8 h, était hors d'atteinte : la taverne est à une heure de marche de la plage). */
  heureDepart: 6,
  /** La nuit : du soir au matin (heures), et sa noirceur. */
  nuit: { debutSoir: 20, nuitNoire: 22, finNuit: 5, aube: 7, noirceur: 0.82 },
  /** Les portées de vue (décidé) : réduite (la nuit, la forêt noire), normale, grande (les points de vue). C'est le rayon de la vue
   *  du joueur (l'écran en montre autant, un peu agrandi après les tests de la V1) ; un PNJ voit un cercle devant lui dont c'est le diamètre.
   *  La grande portée a gagné un tiers (5,5 → 7,3, déc. 2026) ; la nuit, un PNJ ne voit ce qui n'est pas éclairé que tout contre lui (contact). */
  portee: { reduite: 1.1, normale: 2.2, grande: 7.3, contact: 0.5 },
  /** La vue : le pas pour savoir si un mur coupe la vue (unités) ; combien de temps l'œil rouge reste au-dessus d'un témoin (secondes réelles). */
  /** La vue : le pas du regard (unités) ; l'œil rouge ; dans un buisson épais, on n'est vu (on ne voit ce qu'il y a dedans) qu'à moins de…,
   *  le buisson couvrant… autour de son centre (une règle pour tous, déc. 2026 : les bandits embusqués, le joueur qui s'y cache). */
  vue: { pas: 0.1, oeilRouge: 4, voirDansUnBuisson: 0.45, buisson: 0.25 },
  /** Le crépuscule permanent de la forêt noire. */
  foretNoire: { noirceur: 0.55 },
  /** Les lumières (déc. 2026) : la portée de leur clarté la nuit (unités) — une lanterne ou une torche, un brasero, un feu de camp, le phare. */
  lumieres: { lanterne: 1.3, brasero: 1.9, feu: 1.6, phare: 6 },
  /** Une part de la noirceur couvre tout l'écran (même tout près de soi, la nuit est sombre). */
  noirceurDePres: 0.5,
  /** La caméra : on voit la portée de vue (l'écran fait 2 × la portée de large) ; la molette rapproche, mais n'éloigne pas plus
   *  que la vue (décidé : le zoom n'est pas une triche), sauf en mode triche (jusqu'à min). */
  zoom: { min: 0.3, max: 3 },
  /** En montagne, la largeur des passages autour des chemins, des villes et des vallées (en cellules de 5 cases ≈ 0,25 unité). */
  margeMontagne: 2,
  /** La journée commune des PNJ. */
  /** Les capacités (le tronc commun, étape 5 : `capacites.ts`) : qui porte une épée (décidé : la garde et la noblesse, au départ ; le bandit, s'il y en a une au coffre de sa bande) ; qui le trésor paie (la garde, la noblesse, l'intendant). */
  capacites: { epee: ['garde', 'chevalier', 'bandit'] as string[], epeeAuDepart: ['garde', 'chevalier'] as string[], payes: ['garde', 'chevalier', 'intendant'] as string[],
    /** Les métiers qu'on quitte pour une place qui rapporte plus (pas la garde ni la cour). */
    metiersLibres: ['fermier', 'bûcheron', 'carrier', 'mineur', 'berger', 'pêcheur', 'meunier', 'herboriste', 'tisserand', 'tavernier', 'outilleur', 'armurier', 'marchand'] as string[] },
  /** L'agenda (le tronc commun, étape 4) : tous les rendez-vous de la journée, à un seul endroit. Chacun a son heure ; certains ne
   *  reviennent que tous les… jours (le jour où « jour % tousLes === jour »). Les systèmes demandent « est-ce l'heure ? » (`cEst`, temps.ts). */
  agenda: {
    // Minuit
    oublierFautes: { heure: 0 }, oublierRelations: { heure: 0 }, echeances: { heure: 0 }, revenus: { heure: 0 },
    // L'aube
    /** La cour et la bande votent, le roi nomme son capitaine. */ nominations: { heure: 5 }, soins: { heure: 6 }, monstresRentrent: { heure: 6 }, ponte: { heure: 6 }, naufrages: { heure: 6 }, leRoiDecideDuNombre: { heure: 8 },
    // La louée se prépare : l'intendant va tenir la caisse à la taverne s'il y a de quoi vendre, ceux qui veulent une maison y vont aussi.
    preparerLouee: { heure: 6 },
    // Le matin
    userPoule: { heure: 7 },
    // (Le chef de bande décide d'une embuscade tous les deux jours.)
    embuscades: { heure: 8, tousLes: 2, jour: 0 }, /** Le bandit ambitieux défie son chef. */ defis: { heure: 17, tousLes: 5, jour: 4 }, raids: { heure: 8 }, quittentFauteDePaie: { heure: 8 }, quittentUnePlaceQuiNeNourritPas: { heure: 8 },
    retours: { heure: 9 }, louee: { heure: 9 }, maisonsAVendre: { heure: 9 }, enfantsQuiPartent: { heure: 9 }, migrations: { heure: 9 },
    convoitises: { heure: 10 }, agrandir: { heure: 10 }, leRoiConstruit: { heure: 10, tousLes: 5, jour: 2 },
    humeurDesRois: { heure: 11 }, guerreOuPaix: { heure: 12 },
    // Le soir
    // L'impôt : tous les… jours (la tournée de l'intendant ; sans elle, le test de l'économie seule le prélève d'un coup).
    impot: { heure: 19, tousLes: 5, jour: 0 }, biere: { heure: 20 }, impotSansIntendant: { heure: 20, tousLes: 5, jour: 0 },
    misere: { heure: 21 }, couples: { heure: 21 }, naissances: { heure: 21 },
  } as Record<string, { heure: number; tousLes?: number; jour?: number }>,
  /** Les distances qui reviennent partout (unités) : se passer quelque chose ou prévenir quelqu'un « en main propre » (rien à distance) ;
   *  être « sur place » (à une boutique, un chantier, l'armurerie) ; être sur un point de vue (une tour, un guet) ; sentir quelqu'un
   *  tout près, même dans son dos ; entendre crier « aux armes » (T31 : la défense se rassemble de proche en proche). */
  portees: { mainPropre: 1.5, marche: 3, surPlace: 1.5, pointDeVue: 0.6, sentir: 1, cri: 8 },
  /** Les plages d'une journée ordinaire (de… h à… h) : quand on fait ses courses et ses petites affaires (le tronc commun, étape 6 ;
   *  avant : écrites dans chaque règle). `dans(plage, heure)` (temps.ts) dit si l'on y est. */
  plages: {
    /** Vendre sa récolte (en fin de journée de travail). */ vendre: [17, 19.5],
    /** Le tenancier va chercher ce qui manque à sa boutique. */ seRavitailler: [8, 11],
    /** Le tenancier porte au marché ce que sa boutique a trop fabriqué. */ livrerAuMarche: [15, 17],
    /** Aller chercher ce qui vous revient (une tombe : un héritage) ; le journalier, toute la journée. */ recupererLeSoir: [17, 21], recupererJournalier: [8, 21],
    /** Acheter un outil, une épée (le journalier qui veut entrer dans la garde). */ acheterUnOutil: [8, 17],
    /** Le garde sans épée va en reprendre une à l'armurerie. */ armurerie: [6, 21],
    /** Vendre ce qui encombre son sac. */ vendreLEncombrant: [8, 19],
    /** Acheter à manger quand la faim presse ; ou, le soir, s'il n'en reste presque plus. */ acheterAManger: [7, 20], provisionsDuSoir: [18, 21],
    /** Prendre une commande sur l'ardoise (la taverne est ouverte). */ ardoise: [7, 23],
    /** Le repas de midi. */ midi: [12, 13],
    /** Les heures qui comptent pour sa part du coffre commun (le trésor, le camp), hors du repas de midi. */ service: [8, 18],
    /** Prendre sa part au coffre commun (et y déposer sa récolte, son butin). */ prendreSaPart: [18, 21],
  } as Record<string, [number, number]>,
  /** Suivre quelqu'un (le tronc commun : une seule façon, pour le combat, l'escorte, la paie, prévenir un garde…). */
  suivre: {
    /** Tout près (et sans mur entre eux), on marche droit sur lui (unités). */
    proche: 1.2,
    /** On s'arrête à… de lui (par défaut ; le combat : à portée de coup ; l'escorte : sur ses talons). */
    pres: 0.8,
    /** On repart quand il s'éloigne au-delà de « pres » × … (pour ne pas trépigner). */
    marge: 4 / 3,
    /** Plus loin, on recalcule le chemin quand il s'est éloigné du point visé de plus de… × la distance (au moins…). */
    recalcul: 0.2, recalculMin: 0.3,
  },
  journee: {
    /** À midi, on rentre manger si sa maison est à moins de… (unités). */
    maisonProche: 3,
    /** La fin de la journée de travail (heure). */
    finTravail: 18,
    /** Celui qui tient le comptoir d'une boutique (ou son étal) reste jusqu'à… : le soir, on vient faire ses courses. */
    finBoutique: 20,
    /** Le comptoir d'une boutique : à… unités derrière la porte (les autres travaillent à l'établi, au fond). */
    comptoir: 0.3,
    /** Le temps d'arrêt à chaque point d'une tournée (secondes de jeu). */
    pauseTournee: 12,
    /** Chacun a son heure, à quelques minutes près (en heures : ±0,2 h). */
    decalage: 0.4,
    /** Planté sans chemin à plus de… unités de son but, on recalcule son chemin au bout de… secondes de jeu (déc. 2026). */
    loinDuBut: 2.5, relance: 6,
    /** Personne ne se tient exactement sur quelqu'un : à moins de… d'un autre, on prend une place libre autour, à… du point (unités). */
    ecartPersonnes: 0.14, placesAutour: [0.2, 0.32],
    /** Combien de chemins on calcule au plus à chaque pas de simulation (pour ne pas saccader). */
    cheminsParPas: 12,
  },
  /** L'économie (refondue après les tests de la V1). Les œufs d'or sont de petits œufs qu'on porte sur soi (décidé : une dizaine sur
   *  un pauvre, deux cents sur un riche) ; un œuf d'or ne se coupe pas (décidé : tous les prix et échanges sont entiers). */
  economie: {
    /** Le nombre de cases de chaque sac (décidé). */
    cases: { poches: 6, besace: 12, sac: 18, sac_marchand: 30 },
    /** Ce que vaut une journée de travail (en œufs d'or) : c'est l'étalon des prix ci-dessous et des paies. */
    journee: 20,
    /** CE QUE RÉCOLTE CHAQUE MÉTIER, par heure, avec un outil de bois et en pleine forme (décidé : un chiffre par métier, posé à la main
     *  en raisonnant sur les besoins de l'île au départ ; en jeu, récolte = rendement × outil × forme, sans aucun lien avec ce qui se
     *  consomme ; si la simulation montre qu'on en récolte trop, on baisse ici le rendement de base). Le calcul : ce que l'île mange
     *  (pnj.json : 51 aux plaines, 38 au port, 45 aux montagnes, 4 au comptoir, 15 bandits ; un pain par jour, ou son équivalent),
     *  divisé par les récoltants, leurs 9 heures de travail et leur outil moyen au départ (×1,2 à ×1,6 : beaucoup travaillent à la main).
     *   · fermier : 60 pains (plaines, comptoir, bandits de la forêt) = 120 gerbes, + 30 bières = 150 gerbes ; 13 fermiers × 9 h × 1,23 → 1,05
     *   · pêcheur : le port mange 51 poissons aux herbes ; 9 pêcheurs × 9 h × 1,32 → 0,48
     *   · berger : les montagnes mangent 100 moutons (crus, tant que les herbes n'arrivent pas) ; 7 bergers × 9 h × 1,21 → 1,3
     *   · bûcheron (et le journalier, à la main) : 6 outils de bois par jour, une épée, les chantiers : 33 bûches ; 4 × 9 h × 1,25 → 0,72
     *   · carrier : les chantiers, ~20 pierres ; 3 × 9 h × 1,33 → 0,55 · mineur : ~7 minerais (épées, outils de fer, maisons) ; 6 × 9 h × 1,58 → 0,08
     *   · herboriste (le matin : 4 h) : les herbes des 51 plats du port ; 3 × 4 h × 1,38 → 3,2 ; le lin des besaces → 0,1
     *   · les bandits (décidé : ils vivent de leur récolte) : le lac pêche de quoi manger (13 poissons) → 0,22 ; la forêt cueille des herbes
     *     à vendre → 1 ; le petit massif garde des moutons (10 par jour) → 0,3.
     *  Réglé ensuite en simulant (30 jours : ce qu'on récolte et ce qui reste invendu dans les sacs) : trop de mouton (les montagnes cuisinent
     *  dès que les herbes arrivent), trop d'herbes (la forêt) et de bûches (les journaliers en coupent aussi) → berger 1,3 → 1,1 ; massif
     *  0,3 → 0,25 ; forêt 1 → 0,6 ; bûcheron 0,72 → 0,5. Mais réglés au plus juste, un royaume manque de tout dès qu'un outil casse ou que
     *  la faim ralentit les bras (en 400 jours, le port se vidait) : la nourriture garde donc une marge d'environ 30 % (fermier 1,35 ; pêcheur 0,65 ;
     *  berger 1,4 ; herboriste 3,4 ; le lac 0,3). Le surplus se garde ou se brade (décidé). */
    recolte: {
      fermier: { ble: 1.35 }, 'pêcheur': { poisson: 0.65 }, berger: { mouton: 1.4 }, 'bûcheron': { buche: 0.5 }, journalier: { buche: 0.5 },
      carrier: { pierre: 0.55 }, mineur: { minerai: 0.08 }, herboriste: { herbes: 3.4, lin: 0.1 },
      camp_lac: { poisson: 0.3 }, camp_foret: { herbes: 0.6 }, camp_montagne: { mouton: 0.25 },
    },
    /** LES PRIX DE BASE (en œufs d'or ; le prix du jour s'en écarte selon les stocks), écrits à la main. Le calcul : une journée de récolte
     *  vendue rapporte une journée de travail (20) ; une chose fabriquée vaut ses matières, plus le travail de l'artisan (sa journée,
     *  partagée entre ce qu'il fait dans le jour). Exemples : une gerbe ~1,7 (un fermier en vend ~9 par jour) ; un pain = 2 sacs de farine
     *  + le meunier ≈ 5,8 ; un outil de bois = 3 bûches + une demi-journée d'outilleur ≈ 21 ; une épée = 1 bûche + 2 minerais + l'armurier ≈ 64. */
    prixBase: {
      buche: 2.5, pierre: 3.1, minerai: 17.7, ble: 1.7, poisson: 4.4, mouton: 2.4, laine: 1.2, lin: 7.4, herbes: 2.2,
      farine: 2.5, pain: 5.8, plat_poisson: 7.1, plat_mouton: 5.3, pain_poisson: 7.7, pain_mouton: 5.7, biere: 3.7,
      potion: 9.2, outil: 20.7, outil_pierre: 37.7, outil_fer: 81, arme: 64.4, besace: 45, sac: 90, sac_marchand: 226,
    } as Record<string, number>,
    /** Ce que l'île consomme (pour la taille des boutiques et le stock « normal » des marchés) : les heures de travail, la bière du soir,
     *  les potions, les besaces, les chantiers par jour, les grands sacs. */
    besoins: {
      heuresDeTravail: 9, heuresDeCueillette: 4,
      bieresParPersonne: 0.2, potionsParJour: 0.5, besacesParJour: 0.3, chantiersParJour: 1.2,
      sacs: { sac: 2, sac_marchand: 5 },
      /** Les stocks : une boutique garde au plus… jours de ce qu'on lui demande ; un royaume trouve « normal »… jours de ce qu'il consomme (au moins…) :
       *  une boutique pleine vend sous le prix de base, une boutique vide au-dessus. */
      joursDeStock: 2, joursNormaux: 1, stockMin: 4,
    },
    /** Une boutique (pas le marché) n'achète plus ce dont elle a déjà assez (ce qu'elle revend sans le fabriquer : au plus…). */
    besoinBoutique: 20,
    /** Le marché d'un royaume n'achète plus au-delà de… (par objet). */
    stockMaxMarche: 40,
    /** Ce qu'une boutique garde en caisse avant de payer ses tenanciers. */
    reserveBoutique: 60,
    /** En voyage, on achète à manger dans la boutique la plus proche, même d'un autre royaume (à moins de… unités). */
    procheAilleurs: 8,
    /** Les bornes du prix du jour (en multiple du prix de base). */
    prixMin: 0.6, prixMax: 1.8,
    /** Une boutique achète un peu moins cher qu'elle ne vend (c'est ce qui la fait vivre). */
    margeAchat: 0.85, margeVente: 1.15,
    /** Le marchand itinérant n'achète que ce qui rapporte au moins… (en part du prix). */
    margeMarchand: 0.15,
    /** Le danger de la route, tel que les marchands le comptent : partir coûte cette part de ce qu'on porte (sa bourse et sa marchandise ; une
     *  bande prend presque tout, une fois sur dix environ). Un marchand bien installé y regarde à deux fois ; qui n'a rien n'a rien à perdre. */
    risqueDeLaRoute: 0.1,
    /** Ce qu'une place de marché rapporte par heure : combien d'heures d'étal on garde en mémoire (12 = une journée d'étal, de 8 h à 20 h). */
    memoireDesPlaces: 12,
    /** L'effet du palier de l'outil (0 = à la main, décidé : toujours possible, plus lent). */
    palier: [0.5, 1, 1.5, 2],
    /** L'usure d'un outil : combien d'heures de travail il tient, selon son palier ; une épée de la garde : … jours de service. */
    dureeOutil: [0, 90, 150, 240],
    /** L'épée (après les tests de la V2, décidé : elle ne casse pas toute seule) : elle tient… coups ; l'île en use environ une par garde tous les… jours. */
    dureeArme: 60, joursParEpee: 40,
    /** L'armurerie de la caserne (décidé : le capitaine stocke les épées et les donne quand elles cassent) : elle en garde… ; le capitaine
     *  y met, chaque matin, de quoi en racheter (au plus… œufs d'or). */
    armurerie: { stock: 4, budget: 150 },
    /** Sans place, on récolte à la main là où travaille un récoltant (à moins de… unités de lui). */
    recolteAutour: 1.5,
    /** Ce qu'une personne transforme par heure, dans sa boutique (une étape de recette). */
    transformation: 15,
    /** La faim : 100 = rassasié ; on en perd… par jour (un pain par jour, refonte de la V1). On mange quand on descend sous… */
    faimParJour: 40, mangerSous: 55,
    /** Sans rien dans le ventre : malade après 3 jours, mort après 6 (décidé : faim → malade → mort). */
    joursAvantMalade: 3, joursAvantMort: 6,
    /** Le soir, on rachète à manger si on a moins de… repas dans le sac (et on en prend jusqu'à…). */
    reserveRepas: 2, achatRepas: 4,
    /** Sous cette faim, sans rien à manger, on va acheter tout de suite (pas seulement le soir). */
    urgence: 40,
    /** Les courses s'arrêtent le soir (heure), et on abandonne une course qui dure plus de… heures. */
    finDesCourses: 21, dureeMaxCourse: 5, dureeMaxCourseFaim: 12,
    /** La paie (décidé : le roi paie ceux qui le servent, la garde, la cour, l'intendance ; ils sont logés : un peu moins qu'une journée).
     *  Depuis le 24/12, chacun va prendre sa part au trésor, selon ses heures : au plus… par jour, pour une journée de… heures ; il y va
     *  quand il lui en est dû au moins… */
    paie: 14, heuresDeService: 9, heuresAvantLaPart: 4,
    /** Ce qu'une boutique garde pour ses clients de ce qu'elle fabrique (en part de ce qu'elle peut en garder) ; le reste est en trop. */
    gardeDeCeQuElleFait: 0.4,
    /** L'impôt, en fin de semaine, levé par la tournée de l'intendant ; décidé : on donne ce qu'on a. Il ne touche que ce qu'on a
     *  au-delà de… œufs d'or (le pauvre ne paie rien) ; le taux suit la richesse du royaume (au plus…). */
    impot: 0.25, franchise: 30, impotMax: 0.5,
    /** (Une semaine : l'impôt est levé tous les… jours : `agenda.impot`.) */
    /** Quand le trésor dépasse… œufs d'or, le roi ne lève pas l'impôt (l'or reste chez les gens). */
    tresorSansImpot: 2500,
    /** La bourse moyenne « normale » : au-dessus, l'impôt monte ; au-dessous, il baisse (décidé). */
    bourseNormale: 60,
    /** Les bandits ne souffrent pas de la faim (décidé) : leur faim ne descend pas sous… */
    plancherBandits: 30,
    /** La poule pond chaque matin… œufs d'or (chez qui la tient). Avec les œufs du départ (pnj.json), c'est ce qui règle l'économie (décidé). */
    ponte: 60,
    /** Un marchand itinérant est ruiné sous… œufs d'or (sans rien à vendre). */
    marchandRuine: 5,
    /** Le marchand libre doit être rentré chez lui avant… h (il peut rentrer tard ; décidé, déc. 2026). */
    marchandRentre: 22,
    /** Ce que le trésor avance à son marché (l'étal du marchand d'État) chaque matin, s'il garde… jours de paie pour les siens ;
     *  au-delà du double, le marché lui rend ce qu'il a gagné. */
    fondsDuMarche: 400, joursDePaieGardes: 3,
    /** Les réserves du départ (le monde ne démarre pas à vide). */
    depart: { repasEnPoche: 2 },
    /** Le joueur affamé avance moins vite (en attendant les options du joueur : sa mort, décidé, est une option). */
    lenteurAffame: 0.7,
  },
  /** La vie : les âges, les couples, les naissances, les places, les maisons. */
  vie: {
    /** Une année = 10 jours (décidé : proposition, ~1 h 40). */
    anneeEnJours: 10,
    /** On naît à 10 ans (et on travaille tout de suite) ; adulte à 20 ; mort de vieillesse à 50 (décidé). */
    ageNaissance: 10, ageAdulte: 20, ageVieux: 40, ageMort: 50,
    /** On peut se mettre en couple à partir de… ans (provisoire). */
    ageCouple: 18,
    /** On peut partir chercher une place dans un autre royaume à partir de… ans. */
    ageMigration: 16,
    /** On entre dans la garde à partir de… ans, avec une arme (provisoire). */
    ageGarde: 18,
    /** Chaque soir, la chance qu'un couple se forme entre deux personnes seules qui s'apprécient assez (selon le graphe des relations). */
    coupleParJour: 0.2,
    /** Chaque jour, la chance d'une naissance pour un couple qui le peut ; et le temps minimum entre deux enfants (jours). */
    naissanceParJour: 0.1, entreDeuxEnfants: 15,
    /** Pour avoir un enfant de plus, le couple doit avoir… œufs d'or par enfant (de quoi le nourrir). */
    reservePourEnfant: 80,
    /** Combien d'enfants à la maison selon son stade (décidé après les tests de la V1 : bois, un enfant ; pierre, deux ; fer, trois). */
    enfantsSelonStade: [0, 1, 2, 3],
    /** Le prix d'une maison selon son stade, payé au trésor (à l'intendant) ; et celui d'une place de métier (provisoire). */
    prixMaison: [0, 120, 240, 480], prixPlace: 40,
    /** Une place que personne ne prend voit son prix baisser de moitié tous les… jours (provisoire). */
    baissePlace: 1,
    /** Une maison que personne n'achète voit son prix baisser de moitié tous les… jours, jusqu'à… œufs (provisoire). */
    baisseMaison: 10, prixMaisonMin: 30,
    /** Être « à la taverne » (dedans ou devant) : à moins de… unités de son milieu (la louée). */
    aLaTaverne: 4,
    /** Pour se faire marchand, il faut en plus un capital (de quoi acheter sa première marchandise ; provisoire). */
    capitalMarchand: 100,
    /** Être remplacé (décidé, 24/12) : celui qui choisit pour ces rôles remplace quelqu'un par un candidat qu'il préfère d'au moins… (un trait
     *  qui compte vaut 1, être apprécié d'un ami 1 : `valeurPourPlace`), et pas avant… jours à sa place. S'y ajoutent tous les métiers
     *  (`capacites.metiersLibres` ; `seRemplace`, 24/12) : le tavernier choisit. */
    remplacer: { roles: ['garde', 'intendant', 'capitaine'] as string[], ecart: 2, essai: 5 },
    /** Un vote (décidé, 24/12 : le roi, le chef de bande) : la famille de celui qui avait la place a un avantage, « un atout, pas un droit ». Il vaut
     *  un petit trait (un trait qui compte vaut 1, être apprécié de tous 1). Mesuré : la cour pense 31 d'Isaure (1,2) et elle est courageuse (0,5) ;
     *  un noble ordinaire a 1. À 2 (avant), un joueur adoré de tous (55 : 2,2) ne pouvait jamais gagner ; à 0,5, c'est serré, et l'enfant bat les autres. */
    vote: { enfant: 0.5, conjoint: 0.25 },
    /** Un lit à la taverne, la nuit (décidé : la taverne gagne sur les chambres). */
    prixLit: 2,
    /** Le journalier sans place part vers un royaume qui en annonce, après… jours (décidé : « plusieurs jours »). */
    joursAvantMigration: 3,
    /** Un récoltant ou un artisan qui a faim depuis… jours, sans le sou, quitte sa place (elle ne le nourrit plus) ; pas avant d'y avoir passé… jours. */
    joursAvantDeQuitter: 1.5, joursPourEssayer: 5,
    /** On prend une place qui rapporte au moins… fois ce qu'on gagne (décidé : « nettement plus que sa place »). */
    mieuxPaye: 2,
    /** Changer de métier pour mieux (décidé, 21/12 : « tant pis si ça pose problème à moyen terme », l'économie plus tard) : qui gagne
     *  moins de… œufs d'or par jour (une journée de journalier) va le matin lire l'ardoise de la louée, comme un journalier. */
    chercherMieuxSous: 20,
    /** Les naufragés (décidé : rares) : quand les places libres dépassent les journaliers d'au moins…, une barque tous les… jours au plus. */
    /** … ; ce qu'un naufragé sauve de l'épave (le joueur aussi, décidé, déc. 2026) : … pains. */
    naufrages: { ecart: 3, joursEntre: 5, vivres: 2 },
    /** Le joueur : on travaille à sa place à moins de… unités du lieu ; on peut se coucher à partir de… h ; en dormant, le temps va… fois plus vite. */
    porteePlace: 2.5, heureCoucher: 19, vitesseSommeil: 120,
    /** Fabriquer : … heures à son atelier (le spécialiste), … heures soi-même (lentement) ; absent… jours, le garde perd sa place. */
    heuresSpecialiste: 1, heuresSoiMeme: 4, joursAbsentMax: 3,
  },
  /** Les traits : ce qu'ils changent (multiplicateurs), et comment on les gagne. */
  traits: {
    /** Au travail (récolte, transformation) : habile, travailleur, paresseux, vieux. */
    habile: 1.25, travailleur: 1.15, paresseux: 0.85, vieux: 0.9,
    /** La faim : le gourmand mange plus, le sobre moins. */
    gourmand: 1.2, sobre: 0.85,
    /** À la naissance : la chance de prendre un trait de caractère d'un parent ; d'avoir un trait de corps ;
     *  au départ, la chance qu'un adulte de plus de 25 ans soit habile à son métier. */
    /** On est connu comme voleur au bout de… vols (24/12). */ voleurApres: 4,
    heritage: 0.5, corps: 0.3, habilesAuDepart: 0.6,
    /** On devient habile après… heures de travail dans un métier (moins si l'on y a été élevé : ×…). */
    habileApres: 300, eleveRaccourcit: 0.6,
    /** Celui qui a connu la faim garde… repas de plus en réserve ; celui qui a perdu son conjoint se remet en couple… fois moins souvent. */
    reserveFaim: 2, veuf: 0.4,
  },
  /** La loi et le combat : les points de vie, les coups, l'assommé, les peines, l'oubli. */
  loi: {
    /** Les points de vie : de base, et selon les traits (fort, frêle, vieux). */
    pv: 10, fort: 3, frele: 2, vieux: 2,
    /** Les coups : à mains nues, avec une épée (en plus) ; un coup toutes les… secondes. */
    mains: 1, arme: 3, cadence: 0.7,
    /** L'allonge (après les tests de la V2 : « les hitbox n'ont pas de sens ») : on se frappe au contact (un personnage fait ~0,04 de rayon) ;
     *  le joueur frappe, vole, voit le cercle jaune sur qui est devant lui, à moins de… */
    allonge: 0.16, allongeJoueur: 0.24,
    /** Assommé pendant… heures (décidé : hors des raids, on ne meurt pas en tombant). */
    koHeures: 3,
    /** Le cachot (décidé, 22/12) : une cellule commune (dans un coin de la caserne : `caserne.ts` ; dans un camp, un enclos de… de demi-côté) ;
     *  arrêté, on y reste jusqu'au matin (… h). */
    enclos: 0.5, sortieCachot: 7,
    /** L'amende (décidé : on paie ce qu'on a) : une part de la bourse ; l'alerte retombe d'une étoile tous les… jours sans faute. */
    amende: 0.5, joursPourOublier: 3,
    /** Voler une bourse : on en prend… (une part). */
    larcin: 0.3,
    /** Le garde somme le joueur de se rendre à son contact (à moins de… unités ; après les tests de la V2). */
    contactSommation: 0.5,
    /** Surpris (attaqué par quelqu'un qu'on ne voyait pas : un bandit qui surgit de son buisson), on reste interdit… heure. */
    surprise: 0.1,
    /** Les maisons fermées (après les tests de la V2) : crocheter une porte est un mini-jeu (`serrure`) ; une goupille ratée claque,
     *  et s'entend à… unités ; la porte reste ouverte… heures ;
     *  fouiller un coffre réveille un dormeur à moins de… unités. */
    crochet: { bruit: 2.5, heures: 1 }, reveil: 1.2,
    /** La serrure (le mini-jeu, 24/12) : une goupille par nombre ; le nombre est le temps (secondes) que met le curseur pour aller d'un bout à
     *  l'autre. `cran` : la largeur du bon endroit (part de la barre). On a donc 1,5 × 0,2 = 0,3 s, puis 0,26 s, puis 0,22 s pour appuyer. */
    serrure: { goupilles: [1.5, 1.3, 1.1], cran: 0.2 },
    /** Les lieux où l'on loge ne ferment pas (T35 : les autres lieux qui gardent une réserve ferment comme une maison). */
    onYLoge: ['taverne', 'auberge'] as string[],
  },
  /** Les dépôts : une tombe tient… cases ; le coffre d'une maison… cases selon son stade (décidé : il grandit avec la maison). */
  depots: { tombe: 40, coffre: [4, 8, 16, 24] },
  /** La guerre : dans un raid, qui tombe meurt une fois sur… (décidé : une fois sur dix). */
  guerre: {
    mortDansUnRaid: 0.1,
    /** Ce qui fâche les rois (l'avis, de -100 à 100, qui revient chaque jour de 3 % vers l'avis de départ) : la poule passée chez l'autre ;
     *  la jalousie, chaque jour, envers le royaume… fois plus riche que la moyenne des autres (et au moins…) ; la poule compte pour… œufs d'or ;
     *  ceux qui jalousent le même se rapprochent de… par jour. */
    pouleVolee: 40, jalousie: 1.5, jalousieSeuil: 1.5, richeAuMoins: 1500, valeurDeLaPoule: 2000, entente: 0.8,
    /** On déclare la guerre à qui l'on déteste à ce point (avis) ; on s'allie à qui l'on apprécie au moins… ; la paix rapproche de… */
    haine: -35, alliance: 10, apaisement: 40,
    /** Après la paix, une trêve de… jours (pas de nouvelle guerre entre eux). */
    treve: 10,
    /** Un raid tous les… jours de guerre ; la troupe : une part de la garde (au moins…) ; elle bat en retraite sous… de son effectif, ou au bout de… heures. */
    raidTousLes: 2, partDeLaGarde: 0.5, troupeMin: 3, retraite: 0.5, dureeRaid: 14,
    /** La troupe marche groupée (T31) : le chef attend ceux qui sont à plus de… unités de lui. */
    groupe: 2,
    /** Le but : capturer le roi (une chance sur…), casser un lieu, sinon piller le trésor (au plus… œufs d'or). */
    chanceRoi: 0.2, chanceCasser: 0.35, pillage: 400,
    /** Un prisonnier reste au cachot… jours au plus (la paix le libère). */
    joursPrison: 3,
    /** L'usure de guerre (décidé : « la paix, c'est quand le roi le veut », comme l'usure de la poule) : chaque jour ; chaque mort ou prisonnier
     *  de son camp ; son roi pris ; son trésor pillé ; un de ses lieux cassé. Un roi veut la paix quand l'usure atteint son endurance
     *  (× 1,5 courageux, × 0,6 peureux, × 1,3 ambitieux) ; ou quand il tient la poule. Visé : une guerre de 10 à 20 jours. */
    usureParJour: 5, usurePerte: 4, usureRoi: 30, usurePillage: 12, usureCasse: 10, endurance: 100,
    /** Un roi raide un camp de bandits quand ses gens y ont été attaqués… fois. */
    embuscadesAvantRaid: 4,
  },
  /** Les bandes : la misère (jours de faim avant de partir ; honnête : plus ; sans scrupules : moins), le retour, les embuscades. */
  /** L'escorte payée (déc. 2026) : un marchand libre qui part pour au moins… unités avec au moins… œufs d'or (bourse + marchandise
   *  au prix de base ; le butin des bandits en prendrait la moitié) paie… œufs d'or (un peu moins que la paie d'une journée de garde, 14,
   *  pour quelques heures de marche) à un garde à moins de… unités ; une part… de la garde peut escorter à la fois (si le capitaine
   *  ne décide pas) ; le garde a… heure pour le rejoindre ; l'escorte s'arrête au marché, ou à… h. Il l'engage en quittant la place
   *  (à moins de… unités d'un étal). */
  escorte: {
    /** Le garde marche sur les talons du marchand : à… de lui. */
    talons: 0.35, auMarche: 2.5, trajetMin: 8, chargeMin: 150, prix: 10, portee: 8, partDeLaGarde: 0.25, heuresPourRejoindre: 1, finDuJour: 23 },
  /** Les butins enterrés (déc. 2026) : chacun… à… œufs d'or (dix-neuf sur la carte : environ 600 œufs, dix jours de ponte de la poule). */
  butin: { min: 15, max: 50 },
  /** Les monstres, en petit (déc. 2026, décidé : « giga nuls » pour l'instant, pour tester le combat et user les épées). Chaque heure, un antre
   *  sans monstre en laisse sortir un avec une chance de… (le jour) ou… (la nuit, de… h à l'aube), ×… pour un antre énervé : sur dix antres,
   *  à peu près un monstre le jour et cinq la nuit ; tous rentrent à l'aube (… h). L'antre n'est qu'un lieu d'apparition (décidé) : le monstre
   *  choisit sa proie où qu'elle soit (parmi les trois plus proches de métiers différents) et la poursuit jusqu'à l'assommer. Plus lent
   *  qu'un PNJ (×…), … points de vie (un coup d'épée, quatre à mains nues), … de dégâts par coup ; il n'assomme que pour… heure ; sans proie (tout le monde dort), il erre à… de son antre. Celui
   *  qui en voit un, à moins de… unités, court prévenir un garde. */
  monstres: { parHeureJour: 0.01, parHeureNuit: 0.05, nuitDe: 20, enerve: 3, vitesse: 0.6, pv: 4, degats: 1, koHeures: 1, errance: 3 },
  bandes: {
    joursDeFaim: 2, honnete: 1.5, sansScrupules: 0.5,
    /** On ne part chez les bandits que sans le sou (moins de… œufs) ; un camp a… couchages (décidé : un couchage par bandit). */
    sansLeSou: 15, couchages: 10,
    /** Un bandit revient s'il a au moins… œufs (de quoi s'installer) et qu'un royaume annonce une place. */
    retour: 60, retourApres: 15, retourRiche: 600,
    /** L'embuscade (le jour : `agenda.embuscades`) : de… h à… h ; on attaque si l'on est… fois plus fort, péage si l'on se vaut (au moins…), sinon on reste caché. */
    debut: 9, fin: 15, attaque: 1.4, peage: 0.8, partPeage: 0.1, butin: 0.5,
    /** (Mesuré le 24/12 : sur les lieux d'embuscade, on passe surtout de 9 h à 12 h et de 13 h à 15 h, deux à cinq fois moins après.)
     *  L'appel (24/12) : le chef va chercher ceux qui sont à moins de… unités du coffre du camp, … au plus avec lui, jusqu'à… h ; refuser le
     *  déçoit (avis −…) ; venir puis disparaître (ou fuir un duel) le fâche (−…). */
    appel: 17, compagnons: 2, finAppel: 10.5, refus: 3, disparaitre: 12,
    /** Le duel pour la place du chef : au plus… heures ; le perdant en veut au vainqueur (−…). */
    dureeDuel: 2, rancuneDuDuel: 20,
    /** Un garde à moins de… unités du lieu, et le chef renonce. */
    gardeProche: 8,
    /** Celui qui fuit, la bande lui court après pendant… heure (moins longtemps après les tests, déc. 2026) ; elle lâche dès qu'il entre
     *  sur le territoire d'un royaume. */
    poursuite: 0.25,
    /** Les buissons autour du lieu d'embuscade : combien, à quelles distances du lieu (la préférée au milieu), à au moins… les uns des
     *  autres, et à au moins… du bord du chemin. La bande surgit quand sa proie passe à moins de… du lieu (au milieu des buissons). */
    buissons: 4, buissonsA: [0.45, 0.6, 0.8], ecartBuissons: 0.5, bordDuChemin: 0.15, surgir: 0.9,
  },
  /** La poule : sa valeur (en jours de ponte), ce qu'un roi en offre (une part de son trésor), quand on accepte, la récompense de qui la rend ;
   *  on la voit à moins de… unités ; l'usure par jour selon qui la tient (décidé : les rois la gardent le plus longtemps). */
  poule: {
    valeurEnJours: 40, partDuTresor: 0.5, offreAcceptee: 0.8, usurePourVendre: 40, recompense: 0.3, voir: 3,
    /** Usé au-delà de… (sans avoir trouvé d'acheteur), il l'abandonne là où il est (décidé : « ou même l'abandonner au bout d'un moment »). */
    usureAbandon: 250,
    usure: { roi: 0.5, noble: 1.5, bandit: 2.5, marchand: 6, garde: 6, autre: 8 },
  },
  /** La fatigue du joueur (décidé après les tests de la V2 : on fatigue, on paie un lit à la taverne pour dormir, sinon on est moins bon) :
   *  on en perd… par heure éveillé (×… en travaillant) ; sous…, on est fatigué : la récolte, les coups et la marche baissent (×…) ;
   *  en dormant (à toute heure, déc. 2026), on regagne… par heure, jusqu'au plafond du lit : un lit (chez soi, à la taverne) tout, par terre…,
   *  un abri (grange, abri, paillasse)… ; une bière rend… (décidé : on boit pour être moins fatigué,
   *  et elle nourrit un peu ; l'ivresse est retirée, 24/12). */
  fatigue: { parHeure: 4.5, enTravaillant: 1.3, seuil: 30, effet: 0.7, repos: 12.5, parTerre: 60, abri: 85, biere: 25 },
  /** Les gestes du joueur (décidé, 24/12 : « le joueur a une vitesse de récolte exagérée par rapport aux PNJ », mais corrélée à la leur) :
   *  il fait… fois plus vite ce qu'un PNJ fait (une bûche de bûcheron : 2 h de jeu = 50 s, donc 5 s). Le seul chiffre à régler. */
  gestes: { joueur: 10 },
  /** Dormir (décidé, 24/12 : on choisit ses heures) : au plus… heures d'affilée. */
  sommeil: { heuresMax: 24 },
  /** La cour : se marier demande que chacun aime beaucoup l'autre (au moins…). */
  cour: { pourMariage: 55 },
  /** La garde et les chevaliers : le roi en décide le nombre (24/12). Quelqu'un d'impayé depuis… jours : il ferme une place par jour (et toutes les
   *  vides, s'il n'a pas un jour de paie) ; de quoi payer tout le monde… jours, un de plus compris : il en ouvre une. (Le trésor tourne d'habitude
   *  autour de 300, 1 à 2 jours de paie : le stock seul ne dit pas qu'on manque.) Un garde impayé depuis… jours s'en va. */
  garde: { joursPourFermer: 2, joursPourOuvrir: 3, joursSansPaie: 3 },
  /** Les chantiers (v0.8 ; V2 : plus de constructeur) : ce qu'ils demandent, la marge du budget, la paie de l'heure, combien d'ouvriers au plus. */
  chantiers: {
    /** Agrandir une maison : du bois au stade 2 (+ pierre), du stade 2 au stade 3 (+ fer) (décidé : bois < + pierre < + fer). */
    agrandir2: { matieres: { pierre: 20, buche: 10 }, heures: 40 },
    agrandir3: { matieres: { minerai: 15, pierre: 10 }, heures: 60 },
    /** Une nouvelle place (un champ de plus, une barque…) : décidé, construire crée des places. */
    place: { matieres: { buche: 15, pierre: 5 }, heures: 30 },
    /** Un ouvrage (une muraille, un pont, une route : décidé, « le roi décide de ce qu'on construit » ; il remet l'or en circulation). */
    ouvrage: { matieres: { pierre: 30, buche: 20 }, heures: 50 },
    marge: 1.3,
    /** L'heure de travail, payée sur place par la caisse du chantier (une journée de 10 h ≈ ce qu'il faut pour vivre) ; au plus… ouvriers. */
    paieHeure: 2, ouvriers: 3,
    /** Le roi construit quand le trésor dépasse… (décidé : quand il déborde) ; au plus… chantiers du roi à la fois. */
    tresorPourConstruire: 300, chantiersDuRoiMax: 3,
    /** …et un chantier de plus à la fois par… œufs du trésor au-delà. */
    chantierDePlusPar: 3000,
  },
  /** Les relations : l'avis de départ (les affinités des traits), le temps passé ensemble, l'oubli, les paliers, les actes. */
  relations: {
    /** L'avis de départ : un trait de caractère en commun, des contraires, le même savoir-faire, sociable, un ancien bandit, la famille. */
    semblables: 8, contraires: 12, memeMetier: 10, sociable: 5, ancienBandit: 15, famille: 40,
    /** Ceux qui vivent, travaillent ou passent leurs soirées ensemble se connaissent au départ (avis de départ + …). */
    collegues: 10,
    /** Une heure ensemble (à moins de… unités) : l'avis bouge de… (×1,6 pour un sociable, ×0,5 pour un solitaire ; deux contraires s'éloignent ×0,6). */
    distance: 1.2, parHeure: 0.6, vitesseSociable: 1.6, vitesseSolitaire: 0.5, contrairesSEloignent: 0.6,
    /** Les souvenirs (décidé, 21/12 : à la RimWorld, l'avis = l'avis de départ + des souvenirs qui s'effacent ; avant : un seul chiffre
     *  qui revenait de 3 % par jour vers l'avis de départ). Pour chaque sorte : au plus… (en valeur, quel que soit le nombre de fois),
     *  et elle s'efface en… jours (en ligne droite, depuis la dernière fois). Côtoyer : 0,6 de l'heure, un collègue (9 h par jour) y est
     *  en ~6 jours, et la famille (+40 au départ) passe « proche » (55) ; bavarder : 3 la fois, une fois par jour. */
    souvenirs: {
      cotoyer: { plafond: 30, jours: 30 }, parler: { plafond: 10, jours: 10 }, commercer: { plafond: 10, jours: 20 },
      livrer: { plafond: 30, jours: 30 }, donner: { plafond: 30, jours: 30 }, service: { plafond: 20, jours: 30 },
      dispute: { plafond: 15, jours: 10 }, frappe: { plafond: 40, jours: 20 }, vol: { plafond: 40, jours: 30 },
      meurtre: { plafond: 80, jours: 200 }, defendu: { plafond: 40, jours: 60 }, couple: { plafond: 40, jours: 2000 },
      /** Le reste (la poule, l'adoubement, la guerre, la paix…). */
      acte: { plafond: 100, jours: 60 },
    },
    /** Ce qu'un acte laisse (décidé, 21/12) : à la victime, à son cercle (son conjoint et ses proches : ses liens roses et vert foncé du
     *  carnet), à un témoin. Une victime qui ne l'a pas vu (un vol, de dos ; un mort) l'apprend avec son cercle. */
    actes: {
      frappe: { victime: -20, cercle: -10, temoin: -4 }, vol: { victime: -15, cercle: -8, temoin: -3 },
      meurtre: { victime: 0, cercle: -60, temoin: -15 }, defendu: { victime: 25, cercle: 10, temoin: 3 },
    },
    /** On dit une nouvelle à qui est à moins de… unités ; celle qu'on n'a pas pu dire s'oublie en… jours. */
    dire: 1.5, nouvelleJours: 7,
    /** Servir (décidé, 21/12) : celui qui porte la paie, l'intendant qui lève l'impôt s'en souviennent (… chaque fois). */
    service: 2,
    /** Les paliers en mots. */
    paliers: { ennemi: -50, hostile: -20, mefiant: -5, ami: 25, proche: 55 },
    /** Les actes : livrer une commande, acheter ou vendre, parler (une fois par jour), se mettre en couple, être choisi. */
    livrer: 15, commercer: 2, parler: 3,
    /** Recevoir à manger de quelqu'un, quand on a faim (après les tests de la V1). */
    donner: 10,
    /** Le soir, deux amis (ou deux ennemis) ensemble ont, chaque heure, cette chance de boire ensemble (de se disputer : l'avis baisse de…). */
    chanceDeSeVoir: 0.25, dispute: 3,
    /** On voit deux personnes boire ensemble ou se disputer à moins de… unités (et on l'apprend). */
    voirDeLoin: 5,
    /** Pour se mettre en couple, il faut que chacun pense de l'autre au moins… (décidé : « deux PNJ seuls qui s'apprécient assez »). */
    pourCouple: 25,
  },
  /** L'ardoise : une commande dure… jours ; échue, elle revient mieux payée (de…) ; elle demande au plus… objets. */
  ardoise: { duree: 2, mieuxPayee: 0.2, quantite: 20, /** Une petite commande (ce qu'on récolte à la main, quand une boutique en manque) : ce qu'on en récolte à la main en… jours de travail
   *  (bûche, pierre : 0,5 × 0,5 × 9 h → 2 ; herbes : 3,4 × 0,5 × 9 h → 15). Avant : 5 de tout, soit plus de deux jours pour 5 bûches. */ petite: 1 },
  /** La bulle d'un habitant : on lit ce qu'il fait quand on est à moins de… (unités). */
  bulle: { distance: 1.2 },
  /** Distance pour agir sur quelque chose (monter sur une tour…), en unités. */
  porteeAction: 0.35,
  /** Écouter (décidé, 21/12) : celui à qui l'on parle s'arrête, tant que dure la conversation ; elle cesse si l'on s'éloigne à plus de…
   *  unités au-delà de la portée ; la réaction est reprise toutes les… minutes de jeu (elle ne dure pas si le panneau se ferme). */
  ecoute: { marge: 0.4, minutes: 10 },
  /** Acheter ce que quelqu'un porte sur lui (décidé, 21/12 : le marchand sur la route, le fermier avec son blé ; au prix d'une boutique de
   *  son royaume) : il garde… repas pour lui, ses outils, son épée (et la poule). */
  deLaMain: { repasGardes: 2 },
} as const;
