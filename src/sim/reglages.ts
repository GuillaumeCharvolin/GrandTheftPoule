// Tous les chiffres du jeu, au même endroit (décision : jamais de chiffre dans le code).
// Unités : l'unité de l'île (0 à 100). Après le premier essai (v0.3), la marche a été accélérée : 40 unités à la minute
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
  /** Une journée de jeu, en secondes réelles (10 minutes). */
  dureeJournee: 600,
  /** L'heure du réveil du naufragé, au premier jour. */
  heureDepart: 7,
  /** La nuit : du soir au matin (heures), et sa noirceur. */
  nuit: { debutSoir: 20, nuitNoire: 22, finNuit: 5, aube: 7, noirceur: 0.82 },
  /** Les portées de vue (rayon autour de soi, en unités) : réduite, normale, grande (décidé). */
  portee: { reduite: 1.3, normale: 6, grande: 10.5 },
  /** Le crépuscule permanent de la forêt noire. */
  foretNoire: { noirceur: 0.55 },
  /** Une part de la noirceur couvre tout l'écran (même tout près de soi, la nuit est sombre). */
  noirceurDePres: 0.5,
  /** La caméra : zoom habituel, et sur un point de vue (on voit plus loin). */
  zoom: { normal: 1.25, pointDeVue: 0.4, min: 0.3, max: 3 },
  /** En montagne, la largeur des passages autour des chemins, des villes et des vallées (en cellules de 5 cases ≈ 0,25 unité). */
  margeMontagne: 2,
  /** La journée commune des PNJ (S1). */
  journee: {
    /** À midi, on rentre manger si sa maison est à moins de… (unités). */
    maisonProche: 3,
    /** La fin de la journée de travail (heure). */
    finTravail: 18,
    /** Le temps d'arrêt à chaque point d'une tournée (secondes de jeu). */
    pauseTournee: 12,
    /** Chacun a son heure, à quelques minutes près (en heures : ±0,2 h). */
    decalage: 0.4,
    /** Combien de chemins on calcule au plus à chaque pas de simulation (pour ne pas saccader). */
    cheminsParPas: 12,
  },
  /** L'économie (v0.5). Les prix sont en œufs d'or (décimaux : un pain vaut quelques centièmes d'œuf). */
  economie: {
    /** Le nombre de cases de chaque sac (décidé). */
    cases: { poches: 6, besace: 12, sac: 18, sac_marchand: 30 },
    /** Les prix de base (en œufs) ; le prix du jour suit ce qu'il y a et ce qu'il en faut, royaume par royaume (décidé : en trichant). */
    // L'échelle : une journée de travail rapporte environ 0,15 œuf ; une journée de nourriture en coûte environ 0,07.
    prixBase: {
      buche: 0.012, pierre: 0.012, minerai: 0.02, ble: 0.002, poisson: 0.008, mouton: 0.01, laine: 0.008, lin: 0.006, herbes: 0.002,
      farine: 0.009, pain: 0.025, plat_poisson: 0.025, plat_mouton: 0.03, pain_poisson: 0.04, pain_mouton: 0.045, biere: 0.01,
      potion: 0.06, outil: 0.12, besace: 0.4, sac: 0.8, sac_marchand: 2,
    },
    /** Le stock que chaque marché trouve « normal » : au-dessous, le prix monte ; au-dessus, il baisse. */
    stockNormal: 60, stockNormalNourriture: 40,
    /** Une boutique (pas le marché) n'achète plus ce dont elle a déjà assez. */
    besoinBoutique: 50,
    /** Le marché d'un royaume n'achète plus au-delà de… (par objet). */
    stockMaxMarche: 250,
    /** Ce qu'une boutique garde en caisse avant de payer ses tenanciers. */
    reserveBoutique: 1.5,
    /** En voyage, on achète à manger dans la boutique la plus proche, même d'un autre royaume (à moins de… unités). */
    procheAilleurs: 8,
    /** Les bornes du prix du jour (en multiple du prix de base). */
    prixMin: 0.4, prixMax: 2.5,
    /** Une boutique achète un peu moins cher qu'elle ne vend (c'est ce qui la fait vivre). */
    margeAchat: 0.85, margeVente: 1.15,
    /** Le marchand itinérant n'achète que ce qui rapporte au moins… (en part du prix). */
    margeMarchand: 0.15,
    /** La récolte par heure de travail, avec un outil de palier 1 et en pleine forme.
     *  Principe de réglage : même à la main (palier 0), un royaume produit de quoi se nourrir ; l'outil sert à s'enrichir. */
    recolte: { ble: 10, buche: 2, pierre: 2, minerai: 1.5, poisson: 5, mouton: 8, laine: 1, herbes: 15, lin: 2 } as Record<string, number>,
    /** L'effet du palier de l'outil (0 = à la main, décidé : toujours possible, plus lent). */
    palier: [0.5, 1, 1.5, 2],
    /** L'usure d'un outil : combien d'heures de travail il tient, selon son palier. */
    dureeOutil: [0, 100, 160, 250],
    /** Ce qu'une personne transforme par heure, dans sa boutique (une étape de recette). */
    transformation: 15,
    /** La faim : 100 = rassasié ; on perd 100 en une journée. On mange quand on descend sous… */
    faimParJour: 100, mangerSous: 55,
    /** Sans rien dans le ventre : malade après 3 jours, mort après 6 (décidé : faim → malade → mort). */
    joursAvantMalade: 3, joursAvantMort: 6,
    /** Le soir, on rachète à manger si on a moins de… repas dans le sac (et on en prend jusqu'à…). */
    reserveRepas: 2, achatRepas: 4,
    /** Sous cette faim, sans rien à manger, on va acheter tout de suite (pas seulement le soir). */
    urgence: 40,
    /** Les courses s'arrêtent le soir (heure), et on abandonne une course qui dure plus de… heures. */
    finDesCourses: 21, dureeMaxCourse: 3,
    /** La paie du matin (décidé pour la garde ; provisoire pour la cour, l'intendance, les constructeurs et les armuriers, en attendant les chantiers et les commandes). */
    paie: 0.12,
    /** Ce que gagne un journalier aux chantiers du roi (provisoire, en attendant l'ardoise, v0.6). */
    paieJournalier: 0.06,
    /** L'impôt, en fin de semaine (provisoire : prélevé d'un coup, en attendant la tournée de l'intendant, v0.8) ; décidé : on donne ce qu'on a. */
    impot: 0.1,
    /** La bourse moyenne « normale » : au-dessus, l'impôt monte ; au-dessous, il baisse (décidé). */
    bourseNormale: 1.5,
    /** La cotisation de la guilde, chaque semaine (provisoire). */
    cotisation: 0.1,
    /** Au-delà de ce trésor, le roi lance des chantiers (l'or retourne au marché). */
    tresorQuiDeborde: 50,
    /** Les bandits ne souffrent pas de la faim (décidé) : leur faim ne descend pas sous… */
    plancherBandits: 30,
    /** Ce que le royaume avance à son marché (l'étal du marchand d'État) au départ, pris sur le trésor. */
    fondsDuMarche: 8,
    /** Les chantiers du roi (provisoire) : la part des matières du marché employée chaque jour. */
    chantiersDuRoi: 0.3,
    /** Les réserves du départ (le monde ne démarre pas à vide). */
    depart: { repasEnPoche: 4, platsEnBoutique: 60, matiereEnBoutique: 40, nourritureAuMarche: 80 },
    /** Le joueur affamé avance moins vite (en attendant les options du joueur : sa mort, décidé, est une option). */
    lenteurAffame: 0.7,
  },
  /** La bulle d'un habitant : on lit ce qu'il fait quand on est à moins de… (unités). */
  bulle: { distance: 1.2 },
  /** Distance pour agir sur quelque chose (monter sur une tour…), en unités. */
  porteeAction: 0.35,
} as const;
