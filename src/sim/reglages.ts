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
  /** Les portées de vue (décidé) : réduite (la nuit, la forêt noire), normale, grande (les points de vue). C'est le rayon de la vue
   *  du joueur (l'écran en montre autant, un peu agrandi après les tests de la V1) ; un PNJ voit un cercle devant lui dont c'est le diamètre. */
  portee: { reduite: 1.1, normale: 2.2, grande: 5.5 },
  /** La vue : le pas pour savoir si un mur coupe la vue (unités) ; combien de temps l'œil rouge reste au-dessus d'un témoin (secondes réelles). */
  vue: { pas: 0.1, oeilRouge: 4 },
  /** Le crépuscule permanent de la forêt noire. */
  foretNoire: { noirceur: 0.55 },
  /** Une part de la noirceur couvre tout l'écran (même tout près de soi, la nuit est sombre). */
  noirceurDePres: 0.5,
  /** La caméra : on voit la portée de vue (l'écran fait 2 × la portée de large) ; la molette rapproche, mais n'éloigne pas plus
   *  que la vue (décidé : le zoom n'est pas une triche), sauf en mode triche (jusqu'à min). */
  zoom: { min: 0.3, max: 3 },
  /** En montagne, la largeur des passages autour des chemins, des villes et des vallées (en cellules de 5 cases ≈ 0,25 unité). */
  margeMontagne: 2,
  /** La journée commune des PNJ (S1). */
  journee: {
    /** À midi, on rentre manger si sa maison est à moins de… (unités). */
    maisonProche: 3,
    /** La fin de la journée de travail (heure). */
    finTravail: 18,
    /** Le comptoir d'une boutique : à… unités derrière la porte (les autres travaillent à l'établi, au fond). */
    comptoir: 0.3,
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
    /** Les prix de base (en œufs) ; le prix du jour suit ce qu'il y a et ce qu'il en faut, royaume par royaume (décidé : en trichant).
     *  Décidé : un œuf d'or ne se coupe pas, tous les prix sont entiers ; on équilibre avec le nombre d'œufs et la ponte. */
    // L'échelle : une journée de travail rapporte environ 120 œufs ; une journée de nourriture en coûte environ 70.
    prixBase: {
      buche: 12, pierre: 12, minerai: 20, ble: 2, poisson: 8, mouton: 10, laine: 8, lin: 6, herbes: 2,
      farine: 9, pain: 25, plat_poisson: 25, plat_mouton: 30, pain_poisson: 40, pain_mouton: 45, biere: 10,
      potion: 60, outil: 120, outil_pierre: 250, outil_fer: 500, arme: 300, besace: 400, sac: 800, sac_marchand: 2000,
    },
    /** Le stock que chaque marché trouve « normal » : au-dessous, le prix monte ; au-dessus, il baisse. */
    stockNormal: 60, stockNormalNourriture: 40,
    /** Une boutique (pas le marché) n'achète plus ce dont elle a déjà assez. */
    besoinBoutique: 50,
    /** Le marché d'un royaume n'achète plus au-delà de… (par objet). */
    stockMaxMarche: 250,
    /** Ce qu'une boutique garde en caisse avant de payer ses tenanciers. */
    reserveBoutique: 1500,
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
    recolte: { ble: 18, buche: 3, pierre: 4, minerai: 3, poisson: 9, mouton: 14, laine: 1, herbes: 15, lin: 2 } as Record<string, number>,
    /** L'effet du palier de l'outil (0 = à la main, décidé : toujours possible, plus lent). */
    palier: [0.5, 1, 1.5, 2],
    /** L'usure d'un outil : combien d'heures de travail il tient, selon son palier. */
    dureeOutil: [0, 400, 600, 900],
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
    finDesCourses: 21, dureeMaxCourse: 5, dureeMaxCourseFaim: 12,
    /** La paie du matin (décidé pour la garde ; provisoire pour l'intendance et les artisans, tant que leurs métiers ne suffisent pas). */
    paie: 120,
    /** Un royaume dont le trésor dépasse… paie mieux (×2 au double, au plus ×…) : c'est ce qui remet en circulation l'or de la poule (v0.8, provisoire). */
    tresorRiche: 100000, paieMax: 4,
    /** Ce que gagne un journalier adulte aux chantiers du roi (provisoire). */
    paieJournalier: 60,
    /** L'impôt, en fin de semaine, levé par la tournée de l'intendant (v0.8) ; décidé : on donne ce qu'on a. */
    impot: 0.1,
    /** La bourse moyenne « normale » : au-dessus, l'impôt monte ; au-dessous, il baisse (décidé). */
    bourseNormale: 1500,
    /** La cotisation de la guilde, chaque semaine (provisoire). */
    cotisation: 0.1,
    /** Au-delà de ce trésor, le roi lance des chantiers (l'or retourne au marché). */
    tresorQuiDeborde: 50000,
    /** Les bandits ne souffrent pas de la faim (décidé) : leur faim ne descend pas sous… */
    plancherBandits: 30,
    /** La poule pond chaque matin… œufs (qui vont au trésor de celui qui la tient). Avec le nombre d'œufs du départ, c'est ce qui règle l'économie (décidé). */
    ponte: 1000,
    /** Les œufs de l'île au départ (répartis à la main dans pnj.json). */
    oeufsAuDepart: 500000,
    /** Un marchand itinérant est ruiné sous… œufs (sans rien à vendre). */
    marchandRuine: 50,
    /** Ce que le royaume avance à son marché (l'étal du marchand d'État) au départ, pris sur le trésor. */
    fondsDuMarche: 8000,
    /** Le marchand d'État fait venir de quoi manger quand son marché en a moins de… (v0.8). */
    importSous: 60,
    /** Les chantiers du roi (provisoire) : la part des matières du marché employée chaque jour. */
    chantiersDuRoi: 0.2,
    /** Les réserves du départ (le monde ne démarre pas à vide). */
    depart: { repasEnPoche: 4, platsEnBoutique: 60, matiereEnBoutique: 40, nourritureAuMarche: 80 },
    /** Le joueur affamé avance moins vite (en attendant les options du joueur : sa mort, décidé, est une option). */
    lenteurAffame: 0.7,
  },
  /** La vie (v0.6) : les âges, les couples, les naissances, les places, les maisons (S12, S13, S9). */
  vie: {
    /** Une année = 10 jours (décidé : proposition, ~1 h 40). */
    anneeEnJours: 10,
    /** On naît à 10 ans (et on travaille tout de suite) ; adulte à 20 ; mort de vieillesse à 50 (décidé). */
    ageNaissance: 10, ageAdulte: 20, ageVieux: 40, ageMort: 50,
    /** On peut se mettre en couple à partir de… ans (provisoire). */
    ageCouple: 18,
    /** On peut partir chercher une place dans un autre royaume à partir de… ans (v0.8). */
    ageMigration: 16,
    /** On entre dans la garde à partir de… ans, avec une arme (provisoire). */
    ageGarde: 18,
    /** Chaque soir, la chance qu'un couple se forme entre deux personnes seules qui s'apprécient assez (v0.7 : selon le graphe des relations). */
    coupleParJour: 0.2,
    /** Chaque jour, la chance d'une naissance pour un couple qui le peut ; et le temps minimum entre deux enfants (jours). */
    naissanceParJour: 0.1, entreDeuxEnfants: 15,
    /** Combien d'enfants à la maison selon son stade (décidé : 1 bois, couple ; 2 + pierre, un enfant ; 3 + fer, plusieurs). */
    enfantsSelonStade: [0, 0, 1, 2],
    /** Le prix d'une maison selon son stade, payé au trésor (à l'intendant) ; et celui d'une place de métier (provisoire). */
    prixMaison: [0, 2500, 5000, 10000], prixPlace: 600,
    /** Une place que personne ne prend voit son prix baisser de moitié tous les… jours (provisoire). */
    baissePlace: 1,
    /** Une maison que personne n'achète voit son prix baisser de moitié tous les… jours, jusqu'à… œufs (provisoire). */
    baisseMaison: 10, prixMaisonMin: 400,
    /** Pour se faire marchand, il faut en plus un capital (de quoi acheter sa première marchandise ; provisoire). */
    capitalMarchand: 1500,
    /** Un lit à la taverne, la nuit (décidé : la taverne gagne sur les chambres). */
    prixLit: 15,
    /** Le journalier sans place part vers un royaume qui en annonce, après… jours (décidé : « plusieurs jours »). */
    joursAvantMigration: 3,
    /** Les naufragés (décidé : rares) : quand les places libres dépassent les journaliers d'au moins…, une barque tous les… jours au plus. */
    naufrages: { ecart: 3, joursEntre: 5 },
    /** Le joueur : on travaille à sa place à moins de… unités du lieu ; on peut se coucher à partir de… h ; en dormant, le temps va… fois plus vite. */
    porteePlace: 2.5, heureCoucher: 19, vitesseSommeil: 120,
    /** Fabriquer (v0.8) : … heures à son atelier (le spécialiste), … heures soi-même (lentement) ; absent… jours, le garde perd sa place. */
    heuresSpecialiste: 1, heuresSoiMeme: 4, joursAbsentMax: 3,
  },
  /** Les traits (v0.7) : ce qu'ils changent (multiplicateurs), et comment on les gagne. */
  traits: {
    /** Au travail (récolte, transformation) : habile, travailleur, paresseux, vieux. */
    habile: 1.25, travailleur: 1.15, paresseux: 0.85, vieux: 0.9,
    /** La faim : le gourmand mange plus, le sobre moins. */
    gourmand: 1.2, sobre: 0.85,
    /** À la naissance : la chance de prendre un trait de caractère d'un parent ; d'avoir un trait de corps ;
     *  au départ, la chance qu'un adulte de plus de 25 ans soit habile à son métier. */
    heritage: 0.5, corps: 0.3, habilesAuDepart: 0.6,
    /** On devient habile après… heures de travail dans un métier (moins si l'on y a été élevé : ×…). */
    habileApres: 300, eleveRaccourcit: 0.6,
    /** Celui qui a connu la faim garde… repas de plus en réserve ; celui qui a perdu son conjoint se remet en couple… fois moins souvent. */
    reserveFaim: 2, veuf: 0.4,
  },
  /** La loi et le combat (v0.9) : les points de vie, les coups, l'assommé, les peines, l'oubli. */
  loi: {
    /** Les points de vie : de base, et selon les traits (fort, frêle, vieux). */
    pv: 10, fort: 3, frele: 2, vieux: 2,
    /** Les coups : à mains nues, avec une épée (en plus) ; un coup toutes les… secondes. */
    mains: 1, arme: 3, cadence: 0.7,
    /** Assommé pendant… heures (décidé : hors des raids, on ne meurt pas en tombant). */
    koHeures: 3,
    /** L'amende (décidé : on paie ce qu'on a) : une part de la bourse ; l'alerte retombe d'une étoile tous les… jours sans faute. */
    amende: 0.5, joursPourOublier: 3,
    /** Voler une bourse : on en prend… (une part). */
    larcin: 0.3,
  },
  /** Les bandes (v0.9) : la misère (jours de faim avant de partir ; honnête : plus ; sans scrupules : moins), le retour, les embuscades. */
  bandes: {
    joursDeFaim: 2, honnete: 1.5, sansScrupules: 0.5,
    /** On ne part chez les bandits que sans le sou (moins de… œufs) ; un camp a… couchages (décidé : un couchage par bandit). */
    sansLeSou: 100, couchages: 10,
    /** Un bandit revient s'il a au moins… œufs (de quoi s'installer) et qu'un royaume annonce une place. */
    retour: 400, retourApres: 15, retourRiche: 4000,
    /** L'embuscade : tous les… jours, de… h à… h ; on attaque si l'on est… fois plus fort, péage si l'on se vaut (au moins…), sinon on reste caché. */
    tousLes: 2, debut: 9, fin: 16, attaque: 1.4, peage: 0.8, partPeage: 0.1, butin: 0.5,
    /** Une victime passe à moins de… unités de l'embuscade ; un garde à moins de… unités, et le chef renonce. */
    distance: 2.5, gardeProche: 8,
  },
  /** La poule (V1) : sa valeur (en jours de ponte), ce qu'un roi en offre (une part de son trésor), quand on accepte, la récompense de qui la rend ;
   *  on la voit à moins de… unités ; l'usure par jour selon qui la tient (décidé : les rois la gardent le plus longtemps). */
  poule: {
    valeurEnJours: 40, partDuTresor: 0.5, offreAcceptee: 0.8, usurePourVendre: 40, recompense: 0.3, voir: 3,
    usure: { roi: 0.5, noble: 1.5, bandit: 2.5, marchand: 6, garde: 6, autre: 8 },
  },
  /** Le prologue (V1, décidé : le monde tourne sans le joueur avant qu'il n'arrive ; « une à deux années ») : … jours. */
  prologue: { jours: 15 },
  /** La cour (V1) : se marier demande que chacun aime beaucoup l'autre (au moins…). */
  cour: { pourMariage: 55 },
  /** La garde (v0.8) : la réserve, recrutée quand le trésor dépasse…, renvoyée quand il passe sous… ; au plus… gardes de réserve par royaume. */
  garde: { tresorPourRecruter: 80000, tresorPourRenvoyer: 25000, reserveMax: 3 },
  /** Les chantiers (v0.8) : ce qu'ils demandent, ce que gagne le constructeur, la marge du budget. */
  chantiers: {
    /** Agrandir une maison : du bois au stade 2 (+ pierre), du stade 2 au stade 3 (+ fer) (décidé : bois < + pierre < + fer). */
    agrandir2: { matieres: { pierre: 20, buche: 10 }, heures: 40 },
    agrandir3: { matieres: { minerai: 15, pierre: 10 }, heures: 60 },
    /** Une nouvelle place (un champ de plus, une barque…) : décidé, construire crée des places. */
    place: { matieres: { buche: 15, pierre: 5 }, heures: 30 },
    /** Un ouvrage (une muraille, un pont, une route : décidé, « le roi décide de ce qu'on construit » ; il remet l'or en circulation). */
    ouvrage: { matieres: { pierre: 30, buche: 20 }, heures: 50 },
    paieHeure: 25, marge: 1.3,
    /** Le roi construit quand le trésor dépasse… (décidé : quand il déborde) ; au plus… chantiers du roi à la fois. */
    tresorPourConstruire: 60000, chantiersDuRoiMax: 3,
    /** …et un chantier de plus à la fois par… œufs du trésor au-delà. */
    chantierDePlusPar: 60000,
  },
  /** Les relations (v0.7) : l'avis de départ (les affinités des traits), le temps passé ensemble, l'oubli, les paliers, les actes. */
  relations: {
    /** L'avis de départ : un trait de caractère en commun, des contraires, le même savoir-faire, sociable, un ancien bandit, la famille. */
    semblables: 8, contraires: 12, memeMetier: 10, sociable: 5, ancienBandit: 15, famille: 40,
    /** Ceux qui vivent, travaillent ou passent leurs soirées ensemble se connaissent au départ (avis de départ + …). */
    collegues: 10,
    /** Une heure ensemble (à moins de… unités) : l'avis bouge de… (×1,6 pour un sociable, ×0,5 pour un solitaire ; deux contraires s'éloignent ×0,6). */
    distance: 1.2, parHeure: 0.6, vitesseSociable: 1.6, vitesseSolitaire: 0.5, contrairesSEloignent: 0.6,
    /** Chaque jour, l'avis revient vers l'avis de départ de… (les souvenirs s'effacent). */
    oubli: 0.03,
    /** Les paliers en mots. */
    paliers: { ennemi: -50, hostile: -20, mefiant: -5, ami: 25, proche: 55 },
    /** Les actes : livrer une commande, acheter ou vendre, parler (une fois par jour), se mettre en couple, être choisi. */
    livrer: 15, commercer: 2, parler: 3,
    /** Le soir, deux amis (ou deux ennemis) ensemble ont, chaque heure, cette chance de boire ensemble (de se disputer : l'avis baisse de…). */
    chanceDeSeVoir: 0.25, dispute: 3,
    /** On voit deux personnes boire ensemble ou se disputer à moins de… unités (et on l'apprend). */
    voirDeLoin: 5,
    /** Pour se mettre en couple, il faut que chacun pense de l'autre au moins… (décidé : « deux PNJ seuls qui s'apprécient assez »). */
    pourCouple: 25,
  },
  /** L'ardoise (v0.6) : une commande dure… jours ; échue, elle revient mieux payée (de…) ; elle demande au plus… objets. */
  ardoise: { duree: 2, mieuxPayee: 0.2, quantite: 20 },
  /** La bulle d'un habitant : on lit ce qu'il fait quand on est à moins de… (unités). */
  bulle: { distance: 1.2 },
  /** Distance pour agir sur quelque chose (monter sur une tour…), en unités. */
  porteeAction: 0.35,
} as const;
