// Les scénarios de test (décidé après la grosse session de test de la V2 : « c'est dur de tester une fonctionnalité précise »).
// Chaque scénario prépare le monde lui-même (l'heure, la place du joueur, l'état de l'île) au lieu de compter sur la chance,
// dit ce qu'il faut observer, et promet un résultat que `tests/scenarios.ts` vérifie : un scénario ne peut pas vieillir
// sans qu'on le sache. On les lance par F2 puis L (la liste), ou par l'adresse `?scenario=…`.
import { CAMPS_DE_LA_CARTE, siegeDe, taverneDe } from './lieux';
import { reserves } from './reserves';
import { lacherLaCommande, petiteCommande, prendreCommandeJoueur } from './ardoise';
import { quiChoisit } from './societe/places';
import { empechement, lireArdoise, livrerJoueur, moi, poserSonEtal, prendreSurArdoise, reperesDuRole, sonEtal } from './joueur';
import { annonces } from './societe';
import { estBandit, estCapitaine, estChef, estGarde, estNoble, estRoi, metierLibre } from './capacites';
import { armurerieDe, idDuTresor } from './economie';
import { idDuRoi, declarer, partir, roiDe } from './guerre';
import type { Habitant } from './habitants';
import { auCran, avancerGeste, pousserGoupille, type Geste } from './geste';
import { interrompre, unPas, type Monde } from './monde';
import { ajouter, compter, nouveauSac, OBJETS, retirer } from './objets';
import { demanderAManger, ecouter, finEcoute } from './dialogue';
import { acte, souvenirsDe } from './relations';
import { subir } from './loi';
import { personne } from './societe';
import { defierLeChef, rejoindreLaBande } from './bandes';
import { campDuJoueur, lieuxDEmbuscade } from './embuscades';
import { crocheter, depotIci, lirePanneau, porteFermee, recolteIci, travailIci, utiliserDepot } from './joueur';
import { enTropSur } from './garder';
import { dePersonne, deReserve, poserDans, prendreDans } from './contenants';
import { devenir, ordresPour } from './ordres';
import { depotDeLaPoule, donner } from './poule';
import { REGLAGES } from './reglages';
import { donnerPlaceAuJoueur, placeDeChevalier, quitterSaPlace, TAVERNES } from './societe';
import { batir, projetsDuRoi } from './societe/pouvoir';
import { commencerTournees, leverIci, portesDuJoueur } from './societe/intendance';
import { lireHeure } from './temps';
import { pointPraticable, trouverChemin } from './chemins';
import { monstresDe, sortirUnMonstre } from './monstres';
import { porteeIci, versOu } from './vue';
import { auMatin, cachotDe, enCellule } from './cachot';
import { ici } from './ici';

export interface Scenario {
  id: string; titre: string;
  /** La fiche du système testé (`docs/jeu/…`). */
  systeme: string;
  /** Ce qu'il faut observer en jouant (affiché à l'écran). */
  observer: string[];
  /** Préparer le monde (il part d'une île neuve) ; rend ce dont la vérification a besoin. */
  preparer: (m: Monde) => unknown;
  /** Ce que le scénario promet, et en combien d'heures de jeu au plus (le test le vérifie chaque heure). */
  promet: { quoi: string; heures: number; vrai: (m: Monde, etat: any) => boolean };
}

const D = REGLAGES.dureeJournee;
/** Faire vivre l'île jusqu'au jour et à l'heure dits. */
export function jusqua(m: Monde, jour: number, heure: number): void {
  const fin = (jour - 1) * D + (heure / 24) * D;
  while (m.horloge.t < fin) unPas(m, 1);
}
const vivant = (m: Monde, f: (h: Habitant) => boolean): Habitant | undefined => m.habitants.find((h) => !h.fiche.mort && f(h));
/** Poser le joueur à côté de quelqu'un (ou d'un point). */
function aCote(m: Monde, p: { x: number; y: number }): void { m.joueur.x = p.x + 0.15; m.joueur.y = p.y + 0.15; m.joueur.enHaut = null; }

/** Le joueur devient l'intendant (l'ancien rend sa place). */
/** Le joueur marchand : une place de plus (celles des autres restent à eux). */
export function devenirMarchand(m: Monde, r: string): void {
  const places = m.societe.places, pl = { ...places.find((p) => p.role === 'marchand' && p.royaume === r)!, id: Math.max(...places.map((p) => p.id)) + 1, titulaire: null };
  places.push(pl); donnerPlaceAuJoueur(m.societe, pl);
}
export function devenirIntendant(m: Monde, r: string): void {
  const pl = m.societe.places.find((p) => p.role === 'intendant' && p.royaume === r)!, h = m.habitants.find((x) => x.p.id === pl.titulaire);
  if (h) quitterSaPlace(m.societe, m.habitants, m.economie, m.horloge, h, 'le scénario');
  donnerPlaceAuJoueur(m.societe, pl);
}

// La bande du lac (le gros lot, 24/12).
const LAC = 'camp_lac';
const coffreDuLac = (m: Monde) => m.economie.coffres.find((b) => b.id === LAC)!;
const chefDuLac = (m: Monde): Habitant => vivant(m, (h) => estChef(h.p) && h.p.maison === LAC)!;
/** Le joueur entre dans la bande du lac (il plaît au chef), et se tient près du coffre. */
function dansLaBande(m: Monde): void {
  if (!m.joueur.fiche.traits.includes('sans scrupules')) m.joueur.fiche.traits.push('sans scrupules');
  rejoindreLaBande(m, chefDuLac(m));
  const [x, y] = coffreDuLac(m).point; aCote(m, { x, y });
  // (Il a dormi, mangé, et il est debout : l'île a vécu sans qu'on s'occupe de lui, un voleur a pu l'assommer.)
  const f = m.joueur.fiche;
  f.fatigue = 100; f.faim = 90; f.pv = f.pvMax; f.koJusqua = null;
}
const armer = (m: Monde): void => { ajouter(m.joueur.fiche.sac, 'arme', 1); m.joueur.fiche.arme = REGLAGES.economie.dureeArme; };

export const SCENARIOS: Scenario[] = [
  {
    id: 'chantier', titre: 'Un chantier : la louée, les matières, le travail', systeme: 'commandes-chantiers.md',
    observer: [
      "Le roi a ouvert un chantier hier soir. Tu es à la taverne des plaines, juste avant la louée (7 h).",
      "E sur la taverne : l'ardoise montre « 🔨 le chantier… : 2 œufs d'or l'heure… il manque… ».",
      "À 9 h, un journalier est embauché (F2 : le journal). Suis-le (clic, en triche) : il va chercher les matières au marché, puis il revient.",
      "Quand tout est là, trois ouvriers « travaillent au chantier » (🔨) ; un tas de planches et de pierres marque l'endroit.",
      "Toi : sur le tas, E pour travailler (une heure, jusqu'à midi… : le temps file, payé à l'heure).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 18);
      const p = projetsDuRoi(m.societe, m.habitants, m.economie, m.horloge, 'plaines')[0];
      m.economie.tresors.plaines += p.budget;
      batir(m.societe, m.economie, m.horloge, 'plaines', p, 'le roi (scénario)');
      const c = m.societe.chantiers.liste.at(-1)!;
      jusqua(m, 2, 6.75);
      const tav = m.societe.placeur.taverne('plaines')!;
      aCote(m, { x: tav.porte[0], y: tav.porte[1] });
      return c.id;
    },
    promet: { quoi: 'un journalier est embauché au chantier', heures: 12, vrai: (m, id) => m.habitants.some((h) => h.vie.chantier?.id === id) || !m.societe.chantiers.liste.some((c) => c.id === id) },
  },
  {
    id: 'guerre', titre: 'La guerre : un raid des plaines contre le port', systeme: 'guerre.md',
    observer: [
      "Les plaines viennent de déclarer la guerre au port ; une troupe part piller le trésor du port. Tu es à côté du capitaine.",
      "Suis la troupe (bulle ⚔) ; en accéléré (+ en triche). Elle marche groupée : le premier mène, les autres le suivent, il attend ceux qui traînent.",
      "Au port, les habitants qui la voient courent prévenir un garde (❗) puis se mettent à l'abri (😱) ; le garde prévenu y court et crie « aux armes ! » : les gardes et les nobles armés qui l'entendent accourent à leur tour.",
      "La ligne « guerre » du mode triche donne l'usure de chaque camp ; le journal dit ce que fait le raid (pille, prisonniers, retour).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 7.5);
      declarer(m, 'plaines', 'port', 'le scénario');
      const cap = vivant(m, (h) => estCapitaine(h.p) && h.p.royaume === 'plaines')!;
      aCote(m, cap);
      partir(m, 'plaines', 'port', 'tresor');
      return null;
    },
    promet: { quoi: 'le raid arrive et agit (pille, prend, capture, ou rentre)', heures: 16, vrai: (m) => m.societe.guerre.journal.some((l) => /pille|casse|prend la poule|capturé|prisonnier|fin du raid|rentre/.test(l)) },
  },
  {
    id: 'raid-bandits', titre: 'Un raid contre les bandits de la forêt noire', systeme: 'guerre.md',
    observer: [
      "Le capitaine des plaines envoie une troupe chasser la bande de la forêt noire. Tu es à côté de lui.",
      "Suis la troupe (⚔) jusqu'au camp (au sud, dans la forêt noire) : les bandits se défendent ; qui tombe est fait prisonnier (une fois sur dix, il meurt).",
      "Puis la troupe rentre au château, et chacun reprend sa journée (fin du raid dans le journal de la guerre, en triche).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 8);
      const cap = vivant(m, (h) => estCapitaine(h.p) && h.p.royaume === 'plaines')!;
      aCote(m, cap);
      partir(m, 'plaines', 'camp_foret', 'camp');
      return null;
    },
    promet: { quoi: 'le raid finit (la troupe est rentrée)', heures: 16, vrai: (m) => m.societe.guerre.journal.some((l) => l.includes('fin du raid de plaines contre camp_foret')) },
  },
  {
    id: 'roi', titre: 'Le joueur roi : ses ordres', systeme: 'joueur.md',
    observer: [
      "Tu es roi des plaines, à côté de ton capitaine.",
      "E sur le capitaine : « ⚔ La guerre et la paix », « ⚔ Ordonner un raid » (ce qui l'empêche est grisé, avec la raison).",
      "Va voir l'intendante au château : « 📜 L'impôt », « 🏗 Bâtir ».",
    ],
    preparer: (m) => {
      jusqua(m, 1, 9);
      // On se met près du roi, puis on prend sa place (la triche K fait pareil).
      aCote(m, roiDe(m, 'plaines')!);
      devenir(m, 'roi', 'plaines');
      aCote(m, vivant(m, (h) => estCapitaine(h.p) && h.p.royaume === 'plaines')!);
      return null;
    },
    promet: { quoi: 'le joueur est roi des plaines', heures: 1, vrai: (m) => idDuRoi(m, 'plaines') === 'joueur' },
  },
  {
    id: 'poule-vente', titre: 'La poule : un détenteur usé la vend à pied', systeme: 'poule-cour.md',
    observer: [
      "Un fermier des plaines tient la poule, et il est usé. Tu es à côté de lui.",
      "À 7 h (l'usure), il part vendre la poule (en triche, sa fiche : « part vendre la poule à… ») : suis-le jusqu'à l'acheteur.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 6.5);
      const h = vivant(m, (x) => x.p.role === 'fermier' && x.p.royaume === 'plaines')!;
      donner(m, h.p.id, 'le scénario'); m.poule.usure = 99; m.poule.affaire = null;
      aCote(m, h);
      return null;
    },
    promet: { quoi: 'il part vendre la poule', heures: 10, vrai: (m) => m.poule.journal.some((l) => l.includes('part vendre la poule') || l.includes('vendue')) },
  },
  {
    id: 'poule-abandon', titre: "La poule : à bout, on l'abandonne", systeme: 'poule-cour.md',
    observer: [
      "Un pêcheur du port tient la poule, et il n'en peut plus. Tu es à côté de lui.",
      "À 7 h, il l'abandonne : un rond jaune par terre. Le premier qui passe la ramasse (toi aussi : E).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 6.5);
      const h = vivant(m, (x) => x.p.role === 'pêcheur' && x.p.royaume === 'port')!;
      donner(m, h.p.id, 'le scénario'); m.poule.usure = REGLAGES.poule.usureAbandon - 1; m.poule.affaire = null;
      aCote(m, h);
      return null;
    },
    promet: { quoi: 'la poule est abandonnée', heures: 10, vrai: (m) => !!depotDeLaPoule(m) || m.poule.journal.some((l) => l.includes('abandonne la poule')) },
  },
  {
    id: 'tombe', titre: "La tombe : l'héritier vient chercher ce qui lui revient", systeme: 'societe.md',
    observer: [
      "Un fermier marié vient de mourir à côté de toi : une stèle grise, là où il est tombé.",
      "E sur la stèle : « fouiller » (c'est un vol, si on te voit).",
      "Le soir (17 h-21 h), son conjoint vient la vider (« va chercher ce qui lui revient ») et range ce qui ne sert pas dans son coffre.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10);
      const h = vivant(m, (x) => x.p.royaume === 'plaines' && x.p.role === 'fermier' && !!x.fiche.conjoint && m.habitants.some((y) => y.p.id === x.fiche.conjoint && !y.fiche.mort))!;
      h.fiche.mort = true; h.eco.course = null; h.vie.cause = 'violence';
      aCote(m, h);
      return h.fiche.conjoint;
    },
    promet: { quoi: 'une tombe est au conjoint', heures: 2, vrai: (m, conjoint) => m.economie.depots.liste.some((d) => d.sorte === 'tombe' && d.proprietaire === conjoint) },
  },
  {
    id: 'armurerie', titre: "L'armurerie : un garde sans épée va en reprendre une", systeme: 'pouvoir.md',
    observer: [
      "L'épée de ce garde vient de casser. Tu es à côté de lui.",
      "Il va à la caserne (« va prendre une épée (L'armurerie…) ») et en ressort armé ; la fiche du capitaine (en triche) dit le stock de l'armurerie.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 9);
      const g = vivant(m, (h) => h.p.role === 'garde' && h.p.royaume === 'plaines' && compter(h.fiche.sac, 'arme') > 0)!;
      retirer(g.fiche.sac, 'arme', compter(g.fiche.sac, 'arme')); g.fiche.arme = 0;
      aCote(m, g);
      return g.p.id;
    },
    promet: { quoi: 'il a de nouveau une épée', heures: 8, vrai: (m, id) => compter(m.habitants.find((h) => h.p.id === id)!.fiche.sac, 'arme') > 0 && !!armurerieDe(m.economie, 'plaines') },
  },
  {
    id: 'impot', titre: "L'impôt : la tournée de l'intendant, le soir", systeme: 'pouvoir.md',
    observer: [
      "C'est le soir de l'impôt dans les plaines : l'intendant part en tournée (escorté), de maison en maison, puis les boutiques et la taverne.",
      "Il fait payer ceux qu'il trouve là ; qui n'est pas là ne paie pas cette semaine. Toi aussi, s'il te trouve.",
      "L'or ne va plus tout seul au trésor : il le porte sur lui, et va l'y déposer après sa tournée (💰, souvent le lendemain matin). On peut donc le lui voler en chemin.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 19);
      commencerTournees(m.societe, m.habitants, m.economie, m.horloge);
      const t = m.societe.tournees.find((x) => x.royaume === 'plaines');
      const col = t && vivant(m, (h) => h.p.id === t.collecteur);
      if (col) aCote(m, col);
      return null;
    },
    promet: { quoi: "l'intendant porte l'impôt sur lui", heures: 5, vrai: (m) => vivant(m, (h) => h.p.role === 'intendant' && h.p.royaume === 'plaines' && (h.eco.pour?.[idDuTresor('plaines')] ?? 0) > 0 && h.fiche.bourse >= h.eco.pour![idDuTresor('plaines')]) !== undefined },
  },
  {
    id: 'intendant', titre: "Tu es l'intendant : ta tournée de l'impôt", systeme: 'pouvoir.md',
    observer: [
      "Tu es l'intendant des plaines, devant la taverne, et c'est le soir de l'impôt : les portes où passer sont marquées sur ta carte (Tab), la plus proche est écrite à gauche (🧭). Un garde t'escorte.",
      "Devant une porte où il y a quelqu'un, E : ceux qui sont là te paient. S'il n'y a personne, E raye la maison de ta tournée. Tu as jusqu'à minuit ; où tu ne passes pas, on ne paie pas.",
      "L'or est dans ta bourse : va le déposer au trésor (E devant le coffre, « poser »). Ceux qui te voient le remplir t'apprécient. Personne ne tient de comptes si tu le gardes… mais un trésor vide fait partir les gardes.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 18.9);
      const e = devenirIntendant(m, 'plaines');
      commencerTournees(m.societe, m.habitants, m.economie, m.horloge);
      const p = portesDuJoueur(m.societe).find((x) => x.maison === taverneDe('plaines'));
      if (p) aCote(m, { x: p.point[0], y: p.point[1] });
      return e;
    },
    // (Le joueur passe de porte en porte, comme le ferait celui qui joue, jusqu'à ce qu'on l'ait payé.)
    promet: { quoi: 'une porte marquée, ceux qui sont là te paient', heures: 4, vrai: (m) => {
      const avant = m.joueur.fiche.bourse, vues = reperesDuRole(m).filter((x) => x.qui.startsWith("l'impôt")).length;
      for (const p of portesDuJoueur(m.societe).slice(0, 6)) { aCote(m, { x: p.point[0], y: p.point[1] }); if (ici(m).e?.sorte === 'impot') leverIci(m.societe, m.habitants, m.economie, m.horloge.t); }
      return vues > 0 && m.joueur.fiche.bourse > avant;
    } },
  },
  {
    id: 'acheter-maison', titre: "Acheter une maison à la louée : l'intendant encaisse", systeme: 'societe.md',
    observer: [
      "Une maison est à vendre dans les plaines, et tu as de quoi la payer. Il est 7 h, tu es à la taverne : l'intendant y est (📜 « tient la caisse de la louée »).",
      "E : lire l'ardoise, prends la maison : l'or passe dans la bourse de l'intendant, qui le portera au trésor après la louée.",
      "S'il n'est pas là (assommé, en prison…), pas de vente ce jour-là, pour personne.",
    ],
    preparer: (m) => {
      const x = m.societe.maisons.find((k) => k.royaume === 'plaines' && !k.fonction && !k.proprietaire)!;
      jusqua(m, 2, 7.1);
      const tav = m.societe.placeur.taverne('plaines')!;
      aCote(m, { x: tav.porte[0], y: tav.porte[1] });
      m.joueur.fiche.bourse = 500;
      return x;
    },
    promet: { quoi: "l'intendant est là, tu achètes, il porte l'or", heures: 1, vrai: (m) => {
      const a = annonces(m.societe, 'plaines', lireHeure(m.horloge).jour).find((y) => y.sorte === 'maison');
      if (!a || !prendreSurArdoise(m, a).startsWith('Tu achètes')) return false;
      return !!vivant(m, (h) => h.p.role === 'intendant' && h.p.royaume === 'plaines' && (h.eco.pour?.[idDuTresor('plaines')] ?? 0) >= a.prix);
    } },
  },
  {
    id: 'remplacer', titre: "Devenir intendant : le roi te préfère, parmi les nobles", systeme: 'societe.md',
    observer: [
      "Tu es chevalier des plaines (donc noble), en pleine nuit, et le roi t'apprécie bien plus que son intendante.",
      "Attends 5 h (N) : le roi choisit son intendant parmi les nobles, et peut le remplacer par un autre qu'il préfère nettement. L'ancienne redevient journalière, et lui en veut (le carnet, « Les gens »).",
      "Elle reste noble : le roi peut la reprendre comme chevalière, dans la place que tu laisses.",
    ],
    preparer: (m) => {
      jusqua(m, 6, 23);
      const roi = roiDe(m, 'plaines')!, tav = m.societe.placeur.taverne('plaines')!;
      donnerPlaceAuJoueur(m.societe, placeDeChevalier(m.societe, 'plaines'), 'la cour (plaines), chevalier');
      for (const sorte of ['livrer', 'donner', 'service'] as const) acte(m.societe.relations, personne(roi), moi(m), 60, 'tu lui as rendu de grands services', sorte);
      const int = vivant(m, (h) => h.p.role === 'intendant' && h.p.royaume === 'plaines')!;
      acte(m.societe.relations, personne(roi), personne(int), -60, 'le scénario');
      aCote(m, { x: tav.porte[0], y: tav.porte[1] });
      return int.p.id;
    },
    promet: { quoi: "à 5 h, tu deviens l'intendant, l'ancienne perd sa place", heures: 8, vrai: (m, id) => m.joueur.place?.place.role === 'intendant' && m.habitants.find((h) => h.p.id === id)!.p.role !== 'intendant' },
  },
  {
    id: 'cour-eteinte', titre: "Plus un noble : le village élit le roi", systeme: 'poule-cour.md',
    observer: [
      "En pleine nuit, dans les plaines : le roi, les chevaliers, l'intendante et le capitaine sont morts. Tu es fermier, et les gens de métier t'apprécient.",
      "Attends 5 h (N) : sans cour, c'est le village qui vote (les gens de métier). L'élu est anobli, puis il se choisit un intendant et un capitaine.",
      "Tu as de bonnes chances d'être élu. Si c'est toi : va trouver quelqu'un pour l'intendance, et un garde pour être capitaine.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 23);
      const ici = m.habitants.filter((h) => !h.fiche.mort && h.p.royaume === 'plaines'), pl = m.societe.places.find((p) => p.role === 'roi' && p.royaume === 'plaines')!;
      for (const h of ici) if (estNoble(h.fiche) || estCapitaine(h.p)) { h.fiche.mort = true; h.vie.cause = 'violence'; }
      const champ = m.societe.places.find((p) => p.role === 'fermier' && p.royaume === 'plaines' && p.titulaire)!;
      quitterSaPlace(m.societe, m.habitants, m.economie, m.horloge, m.habitants.find((h) => h.p.id === champ.titulaire)!, 'le scénario');
      donnerPlaceAuJoueur(m.societe, champ);
      for (const h of ici) if (!h.fiche.mort) for (let k = 0; k < 3; k++) acte(m.societe.relations, personne(h), moi(m), 60, 'le scénario');
      const tav = m.societe.placeur.taverne('plaines')!;
      aCote(m, { x: tav.porte[0], y: tav.porte[1] });
      return pl;
    },
    promet: { quoi: 'à 5 h, le village a élu un roi', heures: 8, vrai: (_m, pl) => pl.titulaire !== null },
  },
  {
    id: 'roi-nombre', titre: 'Roi : combien de gardes et de chevaliers ?', systeme: 'pouvoir.md',
    observer: [
      "Tu es roi des plaines, à côté de ton intendante. E : parle-lui, « 👥 Les gardes et les chevaliers ».",
      "Tu vois pour combien de jours de paie ton trésor a de quoi. Ouvre une place de garde (ton capitaine la donnera à la louée), ou de chevalier (va trouver un noble) ; ou fermes-en une : une vide, sinon celle du moins bien vu.",
      "Les autres rois le font chaque matin, à 8 h, selon leur trésor : si leurs gens ne sont plus payés, ils ferment ; avec 3 jours de paie d'avance, ils ouvrent.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 11);
      devenir(m, 'roi', 'plaines');
      const int = vivant(m, (h) => h.p.role === 'intendant' && h.p.royaume === 'plaines')!;
      aCote(m, int);
    },
    promet: { quoi: "l'intendante propose d'ouvrir et de fermer des places", heures: 1, vrai: (m) => { const int = vivant(m, (h) => h.p.role === 'intendant' && h.p.royaume === 'plaines')!; return ordresPour(m, int).some((o) => o.texte.includes('Les gardes et les chevaliers')); } },
  },
  {
    id: 'remplacer-metier', titre: 'Prendre un métier déjà pris : les taverniers te préfèrent', systeme: 'societe.md',
    observer: [
      "Les deux taverniers des plaines (ils choisissent ensemble) t'apprécient beaucoup. C'est la louée, tu es à la taverne. E : l'ardoise propose des places tenues (« un champ (fermier), tenue par … »).",
      "Prends-en une : l'ancien la perd, redevient journalier, et en veut aux taverniers (le carnet, « Les gens »). Les places où l'on préfère encore l'autre sont en bas, avec qui choisit.",
      "Les PNJ font pareil à 9 h, et toi aussi tu peux être remplacé, au bout de cinq jours, s'ils préfèrent nettement quelqu'un d'autre.",
    ],
    preparer: (m) => {
      jusqua(m, 2, 7.1);
      const eux = quiChoisit(m.societe, m.habitants, m.societe.places.find((p) => p.role === 'fermier' && p.royaume === 'plaines')!), tav = m.societe.placeur.taverne('plaines')!;
      for (const t of eux) for (const sorte of ['livrer', 'donner', 'cotoyer'] as const) acte(m.societe.relations, personne(t), moi(m), 60, 'tu lui as rendu de grands services', sorte);
      aCote(m, { x: tav.porte[0], y: tav.porte[1] });
      return null;
    },
    promet: { quoi: "tu prends un métier tenu, l'ancien redevient journalier", heures: 1, vrai: (m) => {
      const a = lireArdoise(m, 'plaines').annonces.find((y) => y.tenue && metierLibre(y.place!) && !empechement(m, y)), avant = a?.place!.titulaire;
      if (!a) return false;
      prendreSurArdoise(m, a);
      return m.joueur.place?.place === a.place && m.habitants.find((h) => h.p.id === avant)!.p.role === 'journalier';
    } },
  },
  {
    id: 'capitaine', titre: 'Le joueur capitaine donne lui-même les places de sa garde', systeme: 'joueur.md',
    observer: [
      "Tu es capitaine des plaines, et une place de garde vient de se libérer. Tu es à la taverne, avant la louée.",
      "La louée (9 h) ne la donne plus à ta place : va trouver un journalier adulte, E, « 📋 Lui donner une place ».",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10);
      const cap = vivant(m, (h) => estCapitaine(h.p) && h.p.royaume === 'plaines')!;
      aCote(m, cap);
      devenir(m, 'capitaine', 'plaines');
      const pl = m.societe.places.find((p) => p.royaume === 'plaines' && p.role === 'garde' && p.titulaire && p.titulaire !== 'joueur')
        ?? m.societe.places.find((p) => p.royaume === 'plaines' && p.role === 'garde' && p.titulaire && p.titulaire !== 'joueur')!;
      const ancien = m.habitants.find((h) => h.p.id === pl.titulaire)!;
      quitterSaPlace(m.societe, m.habitants, m.economie, m.horloge, ancien, 'le scénario');
      jusqua(m, 2, 6.75);
      const tav = m.societe.placeur.taverne('plaines')!;
      aCote(m, { x: tav.porte[0], y: tav.porte[1] });
      return pl;
    },
    promet: { quoi: 'après la louée, la place de garde est toujours libre', heures: 4, vrai: (m, pl) => lireHeure(m.horloge).heure >= 9.5 && pl.titulaire === null },
  },
  {
    id: 'capitaine-nomme', titre: 'Garde : le roi choisit son capitaine parmi ses gardes', systeme: 'societe.md',
    observer: [
      "Tu es garde des plaines, en pleine nuit : le capitaine est mort, et le roi t'apprécie beaucoup.",
      "Attends 5 h (N) : le roi nomme un de ses gardes. Tu as de bonnes chances d'être choisi (ses traits préférés, son avis, un peu de hasard).",
      "Ensuite, méfie-toi : s'il en vient à préférer nettement un autre garde, il te remplacera de la même façon.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 23);
      const roi = vivant(m, (h) => estRoi(h.p) && h.p.royaume === 'plaines')!, cap = vivant(m, (h) => estCapitaine(h.p) && h.p.royaume === 'plaines')!;
      const pl = m.societe.places.find((p) => p.titulaire === cap.p.id)!, mienne = m.societe.places.find((p) => p.role === 'garde' && p.royaume === 'plaines' && p.titulaire)!;
      quitterSaPlace(m.societe, m.habitants, m.economie, m.horloge, m.habitants.find((h) => h.p.id === mienne.titulaire)!, 'le scénario');
      donnerPlaceAuJoueur(m.societe, mienne); armer(m);
      for (let k = 0; k < 3; k++) acte(m.societe.relations, personne(roi), moi(m), 60, 'le scénario');
      cap.fiche.mort = true; cap.vie.cause = 'violence';
      const tav = m.societe.placeur.taverne('plaines')!;
      aCote(m, { x: tav.porte[0], y: tav.porte[1] });
      return pl;
    },
    promet: { quoi: 'à 5 h, le roi a nommé un capitaine parmi ses gardes', heures: 8, vrai: (_m, pl) => pl.titulaire !== null },
  },
  {
    id: 'vote-roi', titre: 'À la mort du roi, la cour vote', systeme: 'poule-cour.md',
    observer: [
      "Tu es chevalier des plaines, en pleine nuit : le roi vient de mourir, et la cour t'apprécie beaucoup.",
      "Attends 5 h (N) : la cour vote. Votent les nobles, les chevaliers et l'intendant. Chacun compte par ses traits, ce qu'ils pensent de lui, et un peu de hasard ; seuls les nobles peuvent être élus ; la fille du roi, Isaure, et sa femme, Béatrix (nobles aussi), ont un avantage, pas un droit.",
      "Le lendemain, parle à l'intendant : dans ton carnet (K), « Le savoir » dit qui règne.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 23);
      const roi = vivant(m, (h) => estRoi(h.p) && h.p.royaume === 'plaines')!, pl = m.societe.places.find((p) => p.titulaire === roi.p.id)!;
      donnerPlaceAuJoueur(m.societe, placeDeChevalier(m.societe, 'plaines'), 'la cour (plaines), chevalier');
      for (const h of m.habitants) if (h.p.role === 'chevalier' && h.p.royaume === 'plaines') for (let k = 0; k < 3; k++) acte(m.societe.relations, personne(h), moi(m), 60, 'le scénario');
      roi.fiche.mort = true; roi.vie.cause = 'violence';
      const tav = m.societe.placeur.taverne('plaines')!;
      aCote(m, { x: tav.porte[0], y: tav.porte[1] });
      return pl;
    },
    promet: { quoi: 'à 5 h, la cour a choisi un roi', heures: 8, vrai: (_m, pl) => pl.titulaire !== null },
  },
  {
    id: 'agrandir-maison', titre: 'Agrandir ta maison : un chantier, comme un PNJ', systeme: 'joueur.md',
    observer: [
      "Tu es chez toi, dans les plaines, devant ton coffre, avec de quoi payer. E : ouvre-le, puis « 🔨 Agrandir la maison ».",
      "Le chantier s'ouvre à ta porte, ton or est dans sa caisse. Le lendemain à la louée (7 h), il embauche des journaliers ; ils achètent les matières, puis travaillent. Tu peux y travailler aussi (E devant la porte), ou lui apporter ce qui manque avec une commande de l'ardoise.",
      "Fini : la maison change, ton coffre a plus de cases, et l'or qui reste est dedans.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 12);
      const ma = m.societe.maisons.find((k) => k.royaume === 'plaines' && !k.fonction && !k.proprietaire && k.stade < 3)!, b = m.terrain.batiments.find((x) => x.ref === ma.id)!;
      ma.proprietaire = 'joueur'; m.joueur.fiche.bourse = 1500; m.joueur.x = b.x; m.joueur.y = b.y; m.joueur.enHaut = null;
      return ma.id;
    },
    promet: { quoi: 'ton coffre propose de faire agrandir la maison', heures: 1, vrai: (m, id) => { const e = ici(m).e; return e?.sorte === 'ouvrir' && e.c.agrandir?.()?.raison === null && m.societe.maisons.some((x) => x.id === id); } },
  },
  {
    id: 'roi-loi', titre: 'Le roi est au-dessus des lois', systeme: 'loi.md',
    observer: [
      "Tu es roi des plaines, sur la place, devant des témoins.",
      "Frappe quelqu'un (Espace) ou vole une bourse (V, de dos) : les témoins le voient et préviennent un garde… qui se tait (« tu es le roi »).",
      "Dans un autre royaume, en revanche, tu es recherché comme tout le monde.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10);
      aCote(m, roiDe(m, 'plaines')!);
      devenir(m, 'roi', 'plaines');
      const b = m.economie.boutiques.find((x) => x.marche && x.royaume === 'plaines') ?? m.economie.boutiques.find((x) => x.royaume === 'plaines')!;
      aCote(m, { x: b.point[0], y: b.point[1] + 0.4 });
      return null;
    },
    promet: { quoi: 'le joueur est roi (le reste se joue à la main)', heures: 1, vrai: (m) => idDuRoi(m, 'plaines') === 'joueur' },
  },
  {
    id: 'arrestation', titre: 'Recherché : le garde vient, se rendre coûte ce qu\'on porte', systeme: 'loi.md',
    observer: [
      "Tu es recherché dans les plaines (un vol), avec 40 œufs d'or et quelques bûches. Un garde te voit.",
      "Il vient jusqu'à toi : c'est à son contact qu'il te somme de te rendre, et le jeu attend ta réponse.",
      "Se rendre : on te prend ton or (pour le trésor) et tes affaires (au coffre des saisies de la caserne), sauf l'essentiel : à manger, ton outil, une épée, ce qu'on t'a commandé. Fuir : il te poursuit.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10);
      const g = vivant(m, (h) => h.p.royaume === 'plaines' && h.p.role === 'garde')!;
      m.joueur.fiche.etoiles.plaines = 1; m.joueur.fiche.fauteLe.plaines = 1; m.joueur.fiche.bourse = 40; ajouter(m.joueur.fiche.sac, 'buche', 4);
      m.joueur.x = g.x + 1.2; m.joueur.y = g.y; g.regard = [1, 0]; g.chemin = [];
      return null;
    },
    promet: { quoi: 'le garde vient au contact et somme de se rendre', heures: 2, vrai: (m) => !!m.sommation },
  },
  {
    id: 'maison', titre: 'Une maison fermée, et son coffre', systeme: 'loi.md',
    observer: [
      "Tu es devant une maison des plaines ; ses habitants sont au travail : elle est fermée (🔒).",
      "E : crocheter la serrure (trois goupilles ; ratée, elle claque, et les voisins tout près l'entendent). Dedans, au milieu : le coffre — E : le fouiller (un vol, si on te voit).",
      "La nuit, toutes les maisons des autres sont fermées.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10.5);
      const b = m.terrain.batiments.find((x) => x.type === 'maison' && x.carte === 'plaines' && porteFermee(m, x))!;
      m.joueur.x = b.porte[0] + (b.cote === 'e' ? 0.3 : b.cote === 'o' ? -0.3 : 0); m.joueur.y = b.porte[1] + (b.cote === 's' ? 0.3 : b.cote === 'n' ? -0.3 : 0);
      return b.ref;
    },
    promet: { quoi: 'la maison est fermée', heures: 1, vrai: (m, ref) => porteFermee(m, m.terrain.batiments.find((x) => x.ref === ref)!) },
  },
  {
    id: 'travail', titre: 'Travailler, se fatiguer, boire, dormir', systeme: 'joueur.md',
    observer: [
      "Tu es dans un bois, au matin, avec deux bières et quelques œufs d'or. Regarde la barre 💤 (la fatigue).",
      "Tiens E : une barre se remplit au-dessus de toi ; pleine, « +1 🪵 », et elle repart. Le temps reste normal : tu vois qui passe. Lâche E, ou bouge, pour t'arrêter ; la bûche entamée le reste.",
      "La durée d'une barre est celle d'un PNJ, dix fois plus courte (un seul chiffre) : à ta place, avec un outil, elle est plus courte qu'à la main.",
      "I, clic sur une bière : moins fatigué. Le soir : un lit à la taverne (E sur la taverne), ou N : dormir par terre (on se repose mal).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 8.5);
      const a = m.terrain.arbres.find((x) => x.sorte === 0 && Math.hypot(x.x - 85, x.y - 66) < 14 && (() => { m.joueur.x = x.x + x.r + 0.12; m.joueur.y = x.y; return recolteIci(m) === 'buche'; })());
      if (!a) m.terrain.arbres.find((x) => x.sorte === 0 && (() => { m.joueur.x = x.x + x.r + 0.12; m.joueur.y = x.y; return recolteIci(m) === 'buche'; })());
      ajouter(m.joueur.fiche.sac, 'biere', 2); m.joueur.fiche.bourse = 12;
      return null;
    },
    promet: { quoi: 'on peut récolter ici', heures: 1, vrai: (m) => recolteIci(m) === 'buche' },
  },
  {
    id: 'vol', titre: 'Voler de dos, au marché des plaines', systeme: 'loi.md',
    observer: [
      "Tu es au marché des plaines, en pleine matinée.",
      "Approche quelqu'un par derrière : le cercle jaune, « V voler sa bourse », et l'œil jaune au-dessus de ceux qui te verraient.",
      "De face : « il te voit venir ». Vu, un témoin crie et court prévenir un garde (une étoile).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10);
      const b = m.economie.boutiques.find((x) => x.marche && x.royaume === 'plaines') ?? m.economie.boutiques.find((x) => x.royaume === 'plaines')!;
      aCote(m, { x: b.point[0], y: b.point[1] + 0.4 });
      return null;
    },
    promet: { quoi: 'rien ne casse (à jouer à la main)', heures: 1, vrai: () => true },
  },
  {
    id: 'montagne-gorges', titre: 'La montagne : les gorges de la route des plaines', systeme: 'monde.md',
    observer: [
      "Tu es en bas des gorges (la « route victoire »), en venant des plaines. Monte vers la ville des montagnes.",
      "La route grimpe en lacets ; partout, des renfoncements et des cavités. Les bandits s'embusquent à l'entrée des renfoncements (le bas des gorges, le col) ; leur poste de guet est sur un éperon, au-dessus.",
      "Près de la porte est, des grottes s'ouvrent : les antres des monstres (des places réservées, les monstres viendront plus tard).",
    ],
    preparer: (m) => { jusqua(m, 1, 9); m.joueur.x = 73.4; m.joueur.y = 36.7; m.joueur.enHaut = null; return null; },
    promet: { quoi: 'on monte à pied des plaines à la porte est', heures: 1, vrai: (m) => !!trouverChemin(m.navigation, [73.4, 36.7], [60.3, 16.1]) },
  },
  {
    id: 'montagne-ouest', titre: "La montagne : les hameaux, leurs prés et l'alpage", systeme: 'monde.md',
    observer: [
      "Tu es dans la combe, au matin : le hameau de la combe et sa bergerie. Le chemin du port arrive par là.",
      "Trois prés entre les montagnes, reliés par des sentiers : la combe, le pré du hameau de l'ouest (puis la porte ouest de la ville), l'alpage en hauteur (les moutons).",
      "La tour de guet, sur son éperon, voit l'alpage et la combe ; au-dessus de l'alpage et dans la roche, deux antres (les monstres descendront de là, plus tard).",
    ],
    preparer: (m) => { jusqua(m, 1, 9); m.joueur.x = 35.4; m.joueur.y = 22.9; m.joueur.enHaut = null; return null; },
    promet: {
      quoi: 'les bergers de la combe gardent leur bergerie', heures: 4,
      vrai: (m) => m.habitants.some((h) => !h.fiche.mort && h.p.travail === 'prairie de la combe' && Math.hypot(h.x - 34.5, h.y - 21.4) < 1.6),
    },
  },
  {
    id: 'montagne-trone', titre: 'La salle du trône, creusée dans la montagne', systeme: 'monde.md',
    observer: [
      "Tu es devant la salle du trône des montagnes : elle est creusée dans la roche, on n'y entre que par devant.",
      "Les deux cascades sortent de la montagne, à gauche et à droite de l'entrée.",
    ],
    preparer: (m) => { jusqua(m, 1, 10); m.joueur.x = 50; m.joueur.y = 11.2; m.joueur.enHaut = null; return null; },
    promet: { quoi: "on va à pied de la ville jusqu'à l'entrée", heures: 1, vrai: (m) => !!trouverChemin(m.navigation, [52, 17.6], [50, 10.6]) },
  },
  {
    id: 'ardoise-midi', titre: "L'ardoise toute la journée, et les maisons", systeme: 'commandes-chantiers.md',
    observer: [
      "Il est 14 h, tu es à la taverne des plaines. E : l'ardoise. Une commande se prend maintenant (avant : seulement de 7 h à 8 h) ; une place, une maison, attendent la louée.",
      "Dedans, tu marches aussi vite que sur la place. Derrière le mur, l'ardoise et les gens ne répondent plus : il faut entrer.",
      "Autour, un cadenas 🔒 dit quelles portes sont fermées à clé. Au-dessus des gens : « coupe du bois », « moud le blé »…",
    ],
    preparer: (m) => {
      jusqua(m, 1, 14);
      const b = m.terrain.batiments.find((x) => x.ref === TAVERNES.plaines)!;
      m.joueur.x = b.x; m.joueur.y = b.y; m.joueur.enHaut = null;
      const libres = m.societe.ardoise.commandes.filter((c) => c.royaume === 'plaines');
      // (S'il n'en reste pas une de libre, celui qui l'avait prise la rend.)
      if (libres.length && libres.every((c) => c.preneur)) { const h = m.habitants.find((x) => x.p.id === libres[0].preneur); if (h) lacherLaCommande(m.societe.ardoise, h); }
      return null;
    },
    promet: { quoi: "une commande se prend l'après-midi", heures: 2, vrai: (m) => {
      const c = lireArdoise(m, 'plaines').commandes.find((x) => !x.preneur);
      if (c) prendreSurArdoise(m, c);
      return m.societe.ardoise.commandes.some((x) => x.preneur === 'joueur');
    } },
  },
  {
    id: 'garde-ronde', titre: 'Parler à un garde en ronde : il reprend sa ronde où il en était', systeme: 'gens.md',
    observer: [
      "Un garde fait sa ronde, à côté de toi. Parle-lui (E) : sa bulle devient dorée, et dit ce que ça change (« il t'apprécie un peu plus »).",
      "Ferme la discussion : il repart vers la suite de sa ronde (avant : il la recommençait depuis le début).",
      "Reste jusqu'à la nuit : il « va se coucher » 🌙 (éveillé : il voit, on lui parle), et ne dort 💤 qu'une fois dans son lit.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 9);
      const enRonde = () => vivant(m, (x) => estGarde(x.p) && x.intention?.sorte === 'tournee' && x.etape >= 2 && x.chemin.length > 0);
      while (!enRonde() && m.horloge.t < D * 0.7) unPas(m, 1);
      const h = enRonde()!;
      // Un peu plus loin sur son chemin : il vient vers toi.
      const la = h.chemin.find((p) => Math.hypot(p[0] - h.x, p[1] - h.y) > 1) ?? h.chemin.at(-1)!;
      aCote(m, { x: la[0], y: la[1] }); m.joueur.regard = versOu(m.joueur.regard, h.x - m.joueur.x, h.y - m.joueur.y);
      return { h, etape: h.etape };
    },
    promet: { quoi: 'après la discussion, il reprend sa ronde au même point', heures: 1, vrai: (m, { h, etape }) => {
      const point = h.etape; aCote(m, h);
      if (point < etape || ecouter(m, h)) return false;
      unPas(m, 1); finEcoute(h); unPas(m, 1);
      return h.intention?.sorte === 'tournee' && h.etape === point;
    } },
  },
  {
    id: 'etal-joueur', titre: "Ton étal : le poser où tu veux, des clients viennent, le replier", systeme: 'economie.md',
    observer: [
      "Tu es marchand, sur la place du marché des plaines, avec du pain, des plats de mouton et de la bière dans ton sac. E : « poser ton étal ici ».",
      "E encore, à ton étal : pose ce que tu vends. Reste là : les gens viennent t'acheter, et te vendre leur récolte (c'est ta bourse qui paie) ; un message dit chaque vente. Si tu t'éloignes, plus personne ne vient.",
      "Dans le panneau de l'étal : « 🛒 Replier l'étal » met tout dans ton sac ; tu peux le poser sur n'importe quelle autre place de marché (les plaines, les montagnes, le port, le comptoir : sur ta carte).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 16.5);
      devenirMarchand(m, 'plaines');
      m.joueur.fiche.bourse = 200; m.joueur.fiche.sac = nouveauSac('sac');
      for (const [id, n] of [['pain', 10], ['plat_mouton', 5], ['biere', 5]] as const) ajouter(m.joueur.fiche.sac, id, n);
      const p = m.economie.placesDeMarche.plaines!;
      m.joueur.x = p[0] + 0.45; m.joueur.y = p[1] + 1.2; m.joueur.enHaut = null;
      return null;
    },
    promet: { quoi: "l'étal posé, quelqu'un vient t'y acheter ou t'y vendre quelque chose avant le soir", heures: 6, vrai: (m) => {
      if (!sonEtal(m)) {
        poserSonEtal(m);
        const b = sonEtal(m)!, s = m.joueur.fiche.sac;
        for (const id of ['pain', 'plat_mouton', 'biere'] as const) b.stock[id] = retirer(s, id, compter(s, id));
      }
      return m.joueur.fiche.bourse !== 200;
    } },
  },
  {
    id: 'marchand-choisit', titre: "Les marchands choisissent où poser leur étal", systeme: 'economie.md',
    observer: [
      "C'est le matin du deuxième jour, sur la place des plaines. Perrine arrive à son étal vers 8 h et se demande si elle gagnerait plus ailleurs : ce que la place rapporte d'ordinaire (partagé entre ses étals), ou ce qu'on lui paierait dans une autre ville, trajet compris.",
      "Suis les marchands (F2, puis clic : leur raison). Celui qui part replie son étal (🛒 disparaît), prend toute sa marchandise et la route, avec une escorte s'il est chargé. Arrivé, il pose son étal, ou repart.",
      "Quelques jours plus tard : plusieurs étals côte à côte là où l'on gagne bien, et des places vides certains jours.",
    ],
    preparer: (m) => { jusqua(m, 2, 7.8); const p = m.economie.placesDeMarche.plaines!; m.joueur.x = p[0] + 0.6; m.joueur.y = p[1] + 0.6; m.joueur.enHaut = null; return null; },
    promet: { quoi: "un marchand tient son étal ailleurs que chez lui", heures: 48, vrai: (m) => m.economie.boutiques.some((b) => b.proprio && b.proprio.p.royaume !== b.royaume && b.proprio.intention?.sorte === 'comptoir' && !b.proprio.chemin.length) },
  },
  {
    id: 'marchand-libre', titre: "Le marchand sur la route : il choisit son marché, et paie une escorte", systeme: 'economie.md',
    observer: [
      "Tu es à côté d'Ysengrin Bonmarché, au comptoir, au matin. Il n'a plus de tournée écrite : il va là où ce qu'il porte se vend le mieux, ou là où il trouvera de quoi revendre ailleurs, en comptant le trajet ; il doit pouvoir rentrer le soir (avant 22 h).",
      "Suis-le (clic, en triche : sa raison). Là où il ne gagnerait pas plus ailleurs, il pose son étal (🛒) et y reste. Quand il quitte une place chargé (bourse et marchandise : au moins 150 œufs d'or), il engage un garde du royaume (10 œufs d'or), l'attend (⏳), le paie en main propre, puis part, le garde sur ses talons (🛡).",
      "Le garde le quitte au marché suivant, ou le soir. Une bande ne s'embusque pas là où un garde rôde ; si elle attaque quand même, le garde se bat.",
      "Capitaine (F2 : devenir capitaine), parle à un de tes gardes : « 🛡 Les escortes des marchands » : combien de gardes peuvent escorter à la fois (aucun : la garde reste en ville).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 7.5);
      const y = vivant(m, (h) => h.p.id === 'ysengrin_bonmarche')!;
      aCote(m, y);
      return y.p.id;
    },
    promet: { quoi: 'Ysengrin va dans un autre royaume et un garde l\'escorte', heures: 16, vrai: (m, id) => (m.societe.escortes ?? []).some((x) => x.marchand === id && x.paye) || m.societe.journal.some((l) => /a escorté Ysengrin/.test(l)) },
  },
  {
    id: 'embuscade', titre: 'Les bandes : le chef choisit où il s\'embusque', systeme: 'loi.md',
    observer: [
      "C'est le matin d'un jour d'embuscade (tous les deux jours, de 9 h à 15 h, quand on passe). Chaque camp a quatre lieux d'embuscade, deux sur chacun des chemins qui passent près de lui ; le chef en tire un au hasard (la moitié du temps, il guette le chemin que personne ne prend).",
      "La bande attend cachée dans des buissons épais tout autour du chemin (chacun le sien) : on ne la voit que tout près. Quand quelqu'un passe au milieu, elle surgit ; c'est à son contact qu'elle te barre la route (la bourse ou la vie). Si tu fuis, elle te court après ; si l'un des siens se bat, les autres s'y mettent.",
      "F2 : le journal de la loi dit où chaque chef emmène sa bande. Tu es près du camp de la forêt noire : va voir où ils sont (en triche, on les voit même cachés).",
      "Recommence le scénario un autre jour : le lieu change. Les marchands passent toujours au plus court : ce sont eux qui risquent, ou paient une escorte.",
    ],
    preparer: (m) => {
      jusqua(m, 2, 8.2);
      const feu = m.terrain.decors.find((d) => d.type === 'feu' && d.carte === 'camp_foret');
      if (feu) { m.joueur.x = feu.x + 3; m.joueur.y = feu.y; m.joueur.enHaut = null; }
      return new Set<string>();
    },
    promet: {
      quoi: 'chaque bande arrive sur le lieu choisi par son chef', heures: 4,
      vrai: (m, arrivees: Set<string>) => {
        for (const e of m.societe.embuscades) { if (e.membres.some((id) => { const h = m.habitants.find((x) => x.p.id === id); return !!h && e.cachettes.some((c) => Math.hypot(h.x - c[0], h.y - c[1]) < 0.6); })) arrivees.add(e.camp); }
        // (Une proie passe avant que chacun soit dans son buisson : la bande l'attaque à son lieu, puis rentre.)
        for (const camp of CAMPS_DE_LA_CARTE) if (lieuxDEmbuscade(m, camp).some((l) => m.societe.loi.journal.some((x) => x.includes(`embuscade (${l.nom}) : la bande attaque`)))) arrivees.add(camp);
        return arrivees.size >= 3;
      },
    },
  },
  {
    id: 'coffre-de-bande', titre: 'Le camp des bandits : un coffre commun, où chacun prend sa part', systeme: 'bandes.md',
    observer: [
      "Tu es de la bande du lac, en fin de journée, près du coffre du camp (à côté du feu). Tu as récolté : ouvre-le (E).",
      "Mets-y ce que tu as : ceux qui te voient t'apprécient (clic sur eux, ou le carnet). Reprendre ce que tu viens de poser l'annule.",
      "La ligne « 💰 ta part » : tes heures d'embuscade et de récolte, à côté de celles des autres. La prendre est ton droit ; prendre l'or au-delà, c'est voler les tiens : ceux qui te voient t'en veulent.",
      "Vers 18 h, les autres posent leur récolte (ils gardent deux repas, leur outil, leur épée) et prennent leur part. Le jour, l'un d'eux porte au marché ce qui est en trop, et rapporte l'or.",
      "C'est la même chose au trésor pour les gardes, les nobles et les intendants : plus de tournée de la paie.",
    ],
    preparer: (m) => { jusqua(m, 1, 17); dansLaBande(m); ajouter(m.joueur.fiche.sac, 'poisson', 4); const b = coffreDuLac(m); b.caisse = 40; b.heures = { ...b.heures, joueur: 6 }; return null; },
    promet: { quoi: 'le soir, la récolte de la bande est au coffre', heures: 5, vrai: (m) => (coffreDuLac(m).stock.poisson ?? 0) >= 8 },
  },
  {
    id: 'rejoindre-bande', titre: 'Demander au chef à entrer dans la bande', systeme: 'bandes.md',
    observer: [
      "Tu es à côté du chef de la bande du lac. Parle-lui (E) : « 🗡 Demander à rejoindre la bande ».",
      "Il regarde tes traits (sans scrupules, courageux, fort : pour ; honnête, peureux, frêle : contre), ta force (une épée compte) et ce qu'il pense de toi. S'il refuse, la ligne dit pourquoi.",
      "Voleur (au bout de quatre vols) ou ancien bandit : il t'apprécie d'avance. Ancien garde : il se méfie. Les affamés de l'île passent par la même porte.",
      "Une fois entré, ton camp, son coffre et ton chef sont marqués sur ta carte (touche M).",
    ],
    preparer: (m) => { jusqua(m, 1, 9); aCote(m, chefDuLac(m)); return null; },
    promet: { quoi: 'demander au chef : on entre dans la bande', heures: 1, vrai: (m) => { if (!campDuJoueur(m)) rejoindreLaBande(m, chefDuLac(m)); return campDuJoueur(m) === LAC; } },
  },
  {
    id: 'appel-du-chef', titre: 'Le chef vient te chercher pour une embuscade', systeme: 'bandes.md',
    observer: [
      "Tu es de la bande du lac, un matin d'embuscade, près du camp. À 8 h, le chef choisit un lieu et va trouver ceux qu'il veut, un par un : reste là, il vient à toi.",
      "« On va s'embusquer. Tu viens ? » Dis oui et suis-le : ton buisson est marqué sur ta carte. Refuser le déçoit un peu ; dire oui et disparaître, bien plus.",
      "Quelqu'un passe : la bande surgit. S'il tombe sous tes coups (Espace), tu lui prends la moitié de sa bourse et ce qui tient dans ton sac, sauf ses outils. C'est à toi : garde-le, ou mets-le au coffre et la bande t'appréciera.",
      "Attention : tous ceux qu'on voit attaquer sont recherchés, toi compris si tu frappes. Le coup fait (ou à 15 h), la bande rentre.",
    ],
    preparer: (m) => {
      jusqua(m, 2, 7.8); dansLaBande(m);
      // (Le chef l'apprécie : il vient le voir parmi les premiers.)
      acte(m.societe.relations, personne(chefDuLac(m)), moi(m), 90, 'le scénario'); return null;
    },
    promet: { quoi: 'le chef vient te demander de venir', heures: 3, vrai: (m) => m.demande?.sorte === 'embuscade' },
  },
  {
    id: 'duel', titre: 'Défier le chef de la bande en duel', systeme: 'bandes.md',
    observer: [
      "Tu es de la bande du lac, une épée au côté, devant le chef. Parle-lui : « ⚔ Défier … en duel », puis bats-toi (Espace).",
      "Qui tombe a perdu, et meurt une fois sur dix (la règle des raids) : toi aussi. Ce n'est pas un crime, mais le perdant t'en veut, et sa famille aussi s'il en meurt.",
      "Vainqueur, tu es le chef et il prend ta place de simple bandit. Vaincu, tu restes dans la bande. Fuir le duel le fâche.",
      "Un bandit ambitieux qui n'aime pas son chef et se croit plus fort peut faire pareil, contre un PNJ ou contre toi.",
    ],
    preparer: (m) => { jusqua(m, 1, 9); dansLaBande(m); armer(m); aCote(m, chefDuLac(m)); return null; },
    promet: { quoi: 'le chef relève le défi, et le duel a un vainqueur ou s’arrête', heures: 3, vrai: (m, _e) => { if (!m.duel && !(m.joueur.place?.place && estChef(m.joueur.place.place)) && !m.societe.loi.journal.some((l) => l.includes('duel ('))) defierLeChef(m, chefDuLac(m)); return m.societe.loi.journal.some((l) => l.includes('duel (')); } },
  },
  {
    id: 'chef-de-bande', titre: 'Chef de bande : emmener tes hommes en embuscade', systeme: 'bandes.md',
    observer: [
      "Tu es le chef de la bande du lac, le matin. Personne ne décide à ta place : parle à un de tes hommes, « 🗡 L'emmener en embuscade », et choisis le lieu.",
      "Parle à d'autres pour les emmener aussi. Ton buisson est marqué sur ta carte : ta force compte si tu y es.",
      "Pour recruter, va parler à un journalier : « 🗡 Le prendre dans la bande ». Il refuse s'il est honnête (sauf affamé) ou s'il a de quoi vivre (sauf sans scrupules).",
      "Pas de part de chef : comme les autres, tu prends au coffre selon tes heures.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 8.5);
      const chef = chefDuLac(m), haut = m.societe.places.find((p) => p.titulaire === chef.p.id)!, bas = m.societe.places.find((p) => p.camp === LAC && p.role === 'bandit')!;
      const autre = m.habitants.find((h) => h.p.id === bas.titulaire);
      // (Un de ses hommes s'en va, l'ancien chef prend sa place.)
      if (autre) quitterSaPlace(m.societe, m.habitants, m.economie, m.horloge, autre, `${autre.p.prenom} quitte la bande (le scénario)`);
      bas.titulaire = chef.p.id; chef.p.role = 'bandit'; haut.titulaire = null;
      donnerPlaceAuJoueur(m.societe, haut, 'le camp (Le camp du lac)'); armer(m);
      const h = vivant(m, (x) => estBandit(x.p) && x.p.maison === LAC)!; aCote(m, h);
      return h.p.id;
    },
    promet: { quoi: 'l’homme à qui tu le dis part au lieu choisi', heures: 3, vrai: (m, id) => {
      const h = m.habitants.find((x) => x.p.id === id)!, e = m.societe.embuscades.find((x) => x.camp === LAC);
      if (!e) { ordresPour(m, h).find((o) => o.texte.includes('embuscade'))?.choix.find((c) => !c.raison)?.faire(); return false; }
      return Math.hypot(h.x - e.buissons[id][0], h.y - e.buissons[id][1]) < 0.6;
    } },
  },
  {
    id: 'monstre', titre: 'Un monstre sort de son antre, près des bûcherons', systeme: 'loi.md',
    observer: [
      "Un monstre vient de sortir de l'antre au-dessus de la route des plaines, près de ceux qui coupent du bois. Les monstres sont faibles pour l'instant : plus lents qu'un PNJ, ils assomment, ne tuent pas, et rentrent tous à l'aube.",
      "Celui qui le voit court prévenir un garde (❗), puis se remet au travail ; le garde vient le tuer (une épée : un coup). Les gardes, les bandits, les courageux, les forts et les nobles armés l'attaquent d'eux-mêmes.",
      "Toi : Espace pour le frapper (quatre coups à mains nues, un à l'épée) ; il peut t'assommer, pas plus. Ils sortent plus souvent la nuit, et de l'antre énervé, à l'est du port.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10);
      const a = m.terrain.decors.filter((d) => d.type === 'antre').sort((p, q) => Math.hypot(p.x - 66, p.y - 36.3) - Math.hypot(q.x - 66, q.y - 36.3))[0];
      const x = sortirUnMonstre(m, a)!;
      // Il s'approche de celui qui travaille le plus près (et le joueur regarde de plus loin).
      const w = m.habitants.filter((h) => !h.fiche.mort && !estGarde(h.p) && h.intention?.sorte === 'travail').sort((p, q) => Math.hypot(p.x - a.x, p.y - a.y) - Math.hypot(q.x - a.x, q.y - a.y))[0];
      if (w && Math.hypot(w.x - a.x, w.y - a.y) < 7) {
        const d = Math.hypot(w.x - a.x, w.y - a.y), k = Math.max(0, (d - 2) / d);
        const p = pointPraticable(m.navigation, a.x + (w.x - a.x) * k, a.y + (w.y - a.y) * k, 1);
        if (p) { x.x = p[0]; x.y = p[1]; x.vers = p; }
      }
      const j = pointPraticable(m.navigation, x.x + 2.2, x.y + 0.5, 1) ?? [x.x, x.y];
      m.joueur.x = j[0]; m.joueur.y = j[1]; m.joueur.enHaut = null;
      return null;
    },
    promet: { quoi: 'quelqu\'un tue le monstre', heures: 6, vrai: (m) => m.societe.loi.journal.some((l) => /tue un monstre/.test(l)) },
  },
  {
    id: 'guet', titre: 'Un garde en haut de la tour de guet', systeme: 'monde.md',
    observer: [
      "Tu es au pied de la tour de guet du nord (le port), le matin. Chaque tour a son guetteur de jour et son guetteur de nuit (🔭 au-dessus de lui) : de là-haut, il voit loin, par-dessus les murs (pas dans les maisons) ; la nuit, seulement ce qui est éclairé.",
      "Quand il te voit, l'œil s'affiche en haut de l'écran : « 👁 Un garde te voit, de là-haut ». Essaie de voler ou de frapper sous son nez…",
      "Toi aussi, tu peux monter (E sur la tour, un grand arbre, le phare) : de là-haut, tu vois les alentours.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 9);
      const t = m.terrain.batiments.find((b) => b.nom === 'Tour de guet du nord') ?? m.terrain.batiments.find((b) => b.type === 'tour')!;
      m.joueur.x = t.porte[0] + 0.6; m.joueur.y = t.porte[1] + 0.4; m.joueur.enHaut = null;
      return [t.x, t.y];
    },
    promet: { quoi: 'un garde veille en haut de la tour', heures: 4, vrai: (m, p: [number, number]) => m.habitants.some((h) => !h.fiche.mort && estGarde(h.p) && Math.hypot(h.x - p[0], h.y - p[1]) < 0.6) },
  },
  {
    id: 'nuit', titre: 'La nuit : les lanternes et le brasero de la place', systeme: 'monde.md',
    observer: [
      "C'est la nuit sur la place des plaines. Les lumières se sont allumées seules : le brasero de la place, les lanternes aux portes de la taverne, de la caserne, du château, des murailles ; le phare éclaire loin.",
      "Dans la lumière, on voit (et l'on est vu) comme de jour ; dans le noir, la vue est courte. Pour voler, reste dans l'ombre.",
      "On voit de loin les endroits éclairés : promène-toi, monte sur une porte des murailles.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 22.5);
      const b = m.terrain.decors.filter((d) => d.type === 'brasero').sort((p, q) => q.x - p.x)[0];
      if (b) { m.joueur.x = b.x + 1.5; m.joueur.y = b.y + 0.5; m.joueur.enHaut = null; }
      return b ? [b.x, b.y] : null;
    },
    promet: { quoi: 'la nuit, on voit comme de jour près du brasero, et peu ailleurs', heures: 1, vrai: (m, p: [number, number] | null) => !!p && porteeIci(m, p[0], p[1] + 0.5) === REGLAGES.portee.normale && porteeIci(m, p[0] - 5, p[1] + 4) === REGLAGES.portee.reduite },
  },
  {
    id: 'butin', titre: 'Un butin enterré, et un abri pour la nuit', systeme: 'monde.md',
    observer: [
      "Tu es à côté d'un butin enterré : de la terre remuée, discrète. Dix-neuf sont cachés sur l'île ; leur or compte dans l'or de départ, et il est à qui le trouve.",
      "E : creuser. Puis, le soir venu, cherche une grange (la grange de la plage, celle des moulins) : N, « Dormir ici, à l'abri » : gratuit, et l'on se repose mieux que par terre.",
      "Les naufragés (et toi) arrivent près d'une épave, sur une plage d'échouage.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 9);
      const b = m.economie.depots.liste.filter((d) => d.sorte === 'butin').sort((p, q) => Math.hypot(p.point[0] - m.joueur.x, p.point[1] - m.joueur.y) - Math.hypot(q.point[0] - m.joueur.x, q.point[1] - m.joueur.y))[0];
      if (b) { m.joueur.x = b.point[0] + 0.2; m.joueur.y = b.point[1]; m.joueur.enHaut = null; }
      return b ?? null;
    },
    promet: { quoi: 'creuser rapporte l\'or du butin', heures: 1, vrai: (m, b) => { if (!b) return false; const d = depotIci(m); if (!d || d !== b) return false; const avant = m.joueur.fiche.bourse; utiliserDepot(m, d); return m.joueur.fiche.bourse > avant; } },
  },
  {
    id: 'louee', titre: "La louée : l'ardoise expliquée, de petites commandes dès le premier jour", systeme: 'commandes-chantiers.md',
    observer: [
      "C'est le premier matin, à la taverne des plaines, pendant la louée (7 h-8 h). E : lire l'ardoise.",
      "Chaque ligne dit ce que c'est, ce qu'on y gagne, ce qu'il faut (où récolter à la main), et en orange pourquoi ce n'est pas possible maintenant.",
      "Il y a de petites commandes faisables sans rien (quelques bûches, de la pierre) : prends-en une, récolte (E en forêt ou à la carrière), puis livre-la à la boutique (E : commercer → livrer).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 7.1);
      const tav = m.terrain.batiments.find((b) => b.ref === taverneDe('plaines'));
      if (tav) { m.joueur.x = tav.porte[0]; m.joueur.y = tav.porte[1] - 0.3; m.joueur.enHaut = null; }
      return null;
    },
    promet: { quoi: "l'ardoise des plaines a une petite commande faisable à la main", heures: 1, vrai: (m) => m.societe.ardoise.commandes.some((c) => c.royaume === 'plaines' && c.n <= petiteCommande(c.objet)) },
  },
  {
    id: 'tresor', titre: 'Le trésor du château, la nuit', systeme: 'loi.md',
    observer: [
      "Il est 23 h ; tu es devant la porte du château des plaines. La nuit, il est fermé (🔒), comme les boutiques et la caserne.",
      "E : crocheter la serrure (ratée, ça s'entend). Dedans, au fond : le coffre du trésor — E : le fouiller (tout l'or du royaume ; un vol, si on te voit).",
      "Le jour, la caisse d'une boutique (au fond, derrière le comptoir) et l'armurerie de la caserne se fouillent pareil : sous les yeux du tenancier, on te voit.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 23);
      const b = m.terrain.batiments.find((x) => x.ref === siegeDe('plaines'))!;
      m.joueur.x = b.porte[0] + (b.cote === 'e' ? 0.3 : b.cote === 'o' ? -0.3 : 0); m.joueur.y = b.porte[1] + (b.cote === 's' ? 0.3 : b.cote === 'n' ? -0.3 : 0);
      m.joueur.enHaut = null;
      return b.ref;
    },
    promet: { quoi: 'le château est fermé, et son trésor a un coffre', heures: 1, vrai: (m, ref) => { const b = m.terrain.batiments.find((x) => x.ref === ref)!; return porteFermee(m, b) && reserves(m).some((r) => r.batiment === b && r.royaume === 'plaines'); } },
  },
  {
    id: 'guet-monstre', titre: 'Le garde du guet voit un monstre et descend le combattre', systeme: 'loi.md',
    observer: [
      "Tu es au pied d'une tour de guet ; un garde y veille. Un monstre vient d'apparaître à quelques pas, dans son champ de vision.",
      "Du haut de sa tour, il voit loin : il descend et va le combattre (⚔) — avant, il ne réagissait qu'à ce qui était tout près de lui.",
      "C'est la même règle pour un bandit recherché qu'il voit (il va l'arrêter) et pour un raid ennemi (il y court et crie « aux armes ! »).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10);
      const g = vivant(m, (h) => estGarde(h.p) && !!h.travail?.nom.startsWith('le guet') && m.terrain.pointsDeVue.some((p) => Math.hypot(p.x - h.x, p.y - h.y) < REGLAGES.portees.pointDeVue))!;
      // Un monstre à 4-5 pas, devant lui (là où son regard porte).
      let p: ReturnType<typeof pointPraticable> = null;
      for (const k of [4.5, 4, 5, 3.5]) { p = pointPraticable(m.navigation, g.x + g.regard[0] * k, g.y + g.regard[1] * k, 0.8); if (p && Math.hypot(p[0] - g.x, p[1] - g.y) > 3) break; }
      const x = sortirUnMonstre(m, { x: p![0], y: p![1], nom: 'au pied de la tour' })!;
      x.cible = null; x.attente = 99;
      aCote(m, { x: g.x + 1, y: g.y + 1 });
      return `${g.p.id}|${x.id}`;
    },
    promet: { quoi: 'le garde du guet va combattre le monstre (ou l\'a déjà tué)', heures: 1, vrai: (m, ids) => { const [id, n] = String(ids).split('|'); return m.habitants.some((h) => h.p.id === id && h.vie.reaction?.monstre !== undefined && !h.vie.reaction.prevenir) || !monstresDe(m).some((q) => q.id === Number(n)); } },
  },
  {
    id: 'roi-tresor', titre: 'Roi : ton trésor, ton château, les saisies', systeme: 'loi.md',
    observer: [
      "Tu es roi des plaines, au fond du château, devant le coffre du trésor. E : l'ouvrir — c'est à toi : tu prends et tu poses ce que tu veux (clic : 10 œufs, Maj + clic : tout), ce n'est pas un vol.",
      "Même panneau pour ton coffre (chez toi, ou chez ton conjoint), ton étal, l'armurerie (au capitaine), le coffre des saisies de la caserne : on choisit ce qu'on prend et ce qu'on pose.",
      "Le château est ton logement : la nuit, sa porte t'est ouverte, et tu peux y dormir (E près de la porte).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10);
      devenir(m, 'roi', 'plaines');
      const t = reserves(m).find((x) => x.royaume === 'plaines')!;
      m.joueur.x = t.point[0]; m.joueur.y = t.point[1] + 0.1; m.joueur.enHaut = null;
      return null;
    },
    promet: { quoi: 'le trésor est à toi (y prendre n\'est pas un vol)', heures: 1, vrai: (m) => deReserve(m, reserves(m).find((x) => x.royaume === 'plaines')!).aMoi },
  },
  {
    id: 'collegue', titre: 'Outilleur : tu travailles avec tes collègues', systeme: 'economie.md',
    observer: [
      "Tu as la place d'outilleur des plaines ; tu es à ton poste, dans l'atelier. Tiens E : chaque barre pleine vaut une heure de travail d'un collègue (on fabrique une fournée).",
      "Tant que tu es à ton poste, la boutique est ouverte (on t'achète) ; en lâchant E, tu prends ta part de la caisse, selon tes heures.",
      "La caisse et le stock de l'atelier sont aussi à toi : au fond de l'atelier, E les ouvre sans que ce soit un vol.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 8.5);
      donnerPlaceAuJoueur(m.societe, m.societe.places.find((p) => p.role === 'outilleur' && p.royaume === 'plaines')!);
      m.joueur.x = m.joueur.place!.point[0]; m.joueur.y = m.joueur.place!.point[1]; m.joueur.enHaut = null;
      return null;
    },
    promet: { quoi: 'on peut travailler à sa boutique', heures: 1, vrai: (m) => travailIci(m)?.sorte === 'boutique' },
  },
  {
    id: 'donner', titre: 'Donner de la main à la main', systeme: 'joueur.md',
    observer: [
      "Tu as trois pains et 50 œufs d'or ; quelqu'un est devant toi. E : lui parler, puis « 🎁 Donner quelque chose ».",
      "Clic sur un pain (ou l'or, par 10) : il passe dans son sac ; il s'en souvient (son avis sur toi monte, selon ce que ça vaut). Un affamé mangera ton pain.",
      "On ne prend rien ainsi : voler, c'est V, de dos.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 12);
      const h = vivant(m, (x) => x.p.role === 'journalier' && x.intention?.sorte !== 'dort')!;
      m.joueur.x = h.x - h.regard[0] * 0.3; m.joueur.y = h.y - h.regard[1] * 0.3; m.joueur.regard = [h.regard[0], h.regard[1]]; m.joueur.enHaut = null;
      ajouter(m.joueur.fiche.sac, 'pain', 3); m.joueur.fiche.bourse += 50;
      return h.p.id;
    },
    promet: { quoi: 'on peut lui donner quelque chose', heures: 1, vrai: (m, id) => { const h = m.habitants.find((x) => x.p.id === id); return !!h && poserDans(m, dePersonne(m, h), 'pain', 1).startsWith('Tu donnes'); } },
  },
  {
    id: 'carnet', titre: 'Le carnet : tout au même endroit', systeme: 'joueur.md',
    observer: [
      "Tu as déjà rencontré une trentaine de personnes. Le carnet regroupe tout ; chaque onglet a sa touche : Moi [Tab] · Sac [I] · Fabriquer [F] · Carte [M] · Commandes [C] · Les gens [G] · Le savoir [K].",
      "Dans le carnet : A / Tab : page de gauche, de droite ; les flèches choisissent (une case, une recette, un lieu de la carte, une personne) ; Z / S zooment ; E agit (manger, fabriquer) ; Échap ferme. Les mêmes touches dans tous les menus : les flèches choisissent, E valide.",
      "Les gens [G] : ceux que tu as rencontrés, par royaume, et en gris les personnages importants que tu ne connais pas encore ; les liens sont vrais (amis, proches, couple, ennemis).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10);
      const c = m.joueur.carnet, par: Record<string, number> = {};
      for (const h of m.habitants) {
        const g = estBandit(h.p) ? h.p.maison : h.p.royaume;
        if (h.fiche.mort || (par[g] ?? 0) >= (estBandit(h.p) ? 2 : 9)) continue;
        par[g] = (par[g] ?? 0) + 1;
        c.gens.set(h.p.id, { id: h.p.id, rencontre: 'jour 1 (scénario)', traits: [...h.fiche.traits], vueLe: 'jour 1' });
      }
      ajouter(m.joueur.fiche.sac, 'pain', 3); ajouter(m.joueur.fiche.sac, 'buche', 5); ajouter(m.joueur.fiche.sac, 'outil', 1);
      // Les panneaux de l'île lus : la carte montre les lieux (et leurs maisons), à parcourir aux flèches.
      for (const p of m.terrain.panneaux) lirePanneau(m, p);
      return null;
    },
    promet: { quoi: 'le carnet connaît des gens', heures: 1, vrai: (m) => m.joueur.carnet.gens.size >= 20 },
  },
  {
    id: 'faim', titre: 'Sans le sou et affamé : demander à manger', systeme: 'economie.md',
    observer: [
      "Tu n'as plus rien à manger ni un œuf d'or ; quelqu'un qui t'apprécie est devant toi. E : lui parler, puis « 🙏 Demander à manger ».",
      "La règle des PNJ : on demande à quelqu'un qui t'apprécie (au moins « ami »), et qui a un repas en plus du sien. Sinon, la raison est écrite (grisé).",
      "Trouvé par les joueurs automatiques : sans cela, un joueur ruiné mourait de faim (la forme baisse, on ne récolte plus rien, on ne gagne plus rien).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 12);
      const h = vivant(m, (x) => !estBandit(x.p) && x.intention?.sorte !== 'dort' && x.fiche.sac.cases.filter((c) => c && OBJETS[c.id].nourrit).length > 0)!;
      ajouter(h.fiche.sac, 'pain', 3);
      acte(m.societe.relations, personne(h), moi(m), 60, 'il te connaît (scénario)');
      m.joueur.fiche.bourse = 0; m.joueur.fiche.faim = 15; m.joueur.fiche.sac.cases.fill(null);
      m.joueur.x = h.x - h.regard[0] * 0.3; m.joueur.y = h.y - h.regard[1] * 0.3; m.joueur.regard = [h.regard[0], h.regard[1]]; m.joueur.enHaut = null;
      return h.p.id;
    },
    promet: { quoi: 'il te donne à manger', heures: 1, vrai: (m, id) => { const h = m.habitants.find((x) => x.p.id === id); return !!h && demanderAManger(m, h).includes('te donne'); } },
  },
  {
    id: 'commande-payee', titre: "Une commande prise est toujours payée : l'or mis de côté", systeme: 'commandes-chantiers.md',
    observer: [
      "Tu as pris une commande et tu as ce qu'il faut dans ton sac ; tu es devant la boutique. Sa caisse est vide (elle a tout dépensé).",
      "E : commercer → livrer. Tu es payé quand même : en écrivant la commande, la boutique a mis son or de côté (décidé : « l'or mis de côté »).",
      "Trouvé par les joueurs automatiques : avant, une boutique pouvait écrire une commande puis ne plus pouvoir la payer à la livraison.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 8);
      const c = m.societe.ardoise.commandes.find((x) => !x.preneur && x.reserve > 0);
      if (!c) return null;
      prendreCommandeJoueur(m.societe.ardoise, c);
      ajouter(m.joueur.fiche.sac, c.objet, c.n);
      c.boutique.caisse = 0;
      m.joueur.x = c.boutique.point[0]; m.joueur.y = c.boutique.point[1]; m.joueur.enHaut = null;
      return c.boutique.id;
    },
    promet: { quoi: 'la livraison est payée, la caisse vide', heures: 1, vrai: (m, id) => {
      const c = m.societe.ardoise.commandes.find((x) => x.preneur === 'joueur' && x.boutique.id === id);
      if (!c) return false;
      const avant = m.joueur.fiche.bourse, n = livrerJoueur(m, c);
      return n > 0 && m.joueur.fiche.bourse > avant;
    } },
  },
  {
    id: 'changer-de-metier', titre: 'Changer de métier pour mieux : quitter sa place pour une annonce', systeme: 'societe.md',
    observer: [
      "Tu es fermier dans les plaines, et la louée commence (7 h-8 h). Une place de meunier vient de se libérer. E : lire l'ardoise, puis prends-la.",
      "Ta place de fermier s'annonce à son tour. Les PNJ font pareil : celui dont la place rapporte peu (moins d'une journée de journalier) passe le matin lire l'ardoise, et prend une annonce qui rapporte nettement plus.",
      "Décidé (21/12) : « changer de métier pour mieux », tant pis si l'économie en souffre pour l'instant (elle viendra plus tard).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 7.1);
      donnerPlaceAuJoueur(m.societe, m.societe.places.find((p) => p.role === 'fermier' && p.royaume === 'plaines' && p.titulaire !== 'joueur')!);
      const meunier = m.habitants.find((h) => !h.fiche.mort && h.p.role === 'meunier' && h.p.royaume === 'plaines')!;
      quitterSaPlace(m.societe, m.habitants, m.economie, m.horloge, meunier, 'le scénario');
      m.joueur.fiche.bourse = Math.max(m.joueur.fiche.bourse, 60);
      const tav = m.terrain.batiments.find((b) => b.ref === taverneDe('plaines'));
      if (tav) { m.joueur.x = tav.porte[0]; m.joueur.y = tav.porte[1] - 0.3; m.joueur.enHaut = null; }
      return null;
    },
    promet: { quoi: 'tu prends la place de meunier ; celle de fermier se libère', heures: 0.5, vrai: (m) => {
      const a = annonces(m.societe, 'plaines', lireHeure(m.horloge).jour).find((x) => x.sorte === 'place' && x.place?.role === 'meunier');
      const avant = m.joueur.place?.place;
      if (!a || !avant) return false;
      prendreSurArdoise(m, a);
      return m.joueur.place?.place.role === 'meunier' && avant.titulaire === null;
    } },
  },
  {
    id: 'cercle', titre: 'Les relations : tu frappes quelqu\'un, son conjoint l\'apprend', systeme: 'gens.md',
    observer: [
      "Tu viens de frapper quelqu'un de marié (le scénario l'a fait pour toi) : il t'en veut (un cœur brisé).",
      "Son conjoint n'a rien vu : il l'apprendra de sa bouche, quand ils se retrouveront (le soir, à la maison). Alors tout son cercle (son conjoint, ses proches : ses liens roses et vert foncé du carnet) t'en voudra, un peu moins que lui.",
      "Assommé, il ne dit rien… Carnet, « Les gens » (G) : choisis-le, puis son conjoint : ce qu'ils pensent de toi, et pourquoi. Sans personne de choisi : tes amis, tes ennemis.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 12);
      const h = vivant(m, (x) => !!x.fiche.conjoint && !estGarde(x.p) && !estBandit(x.p) && x.intention?.sorte !== 'dort'
        && Math.hypot(x.x - (m.habitants.find((c) => c.p.id === x.fiche.conjoint)?.x ?? x.x), x.y - (m.habitants.find((c) => c.p.id === x.fiche.conjoint)?.y ?? x.y)) > 3)!;
      aCote(m, h);
      subir(m, 'frappe', 'joueur', h, true);
      return { h: h.p.id, c: h.fiche.conjoint };
    },
    promet: { quoi: 'la victime t\'en veut ; son conjoint l\'apprend de sa bouche', heures: 16, vrai: (m, e) =>
      souvenirsDe(m.societe.relations, e.h, 'joueur').some((s) => s.valeur < 0) && souvenirsDe(m.societe.relations, e.c, 'joueur').some((s) => s.valeur < 0 && s.texte.includes('tu as frappé')) },
  },
  {
    id: 'ecouter', titre: "Parler à quelqu'un qui passe : il s'arrête et t'écoute", systeme: 'gens.md',
    observer: [
      "Quelqu'un passe devant toi. E : lui parler. Il s'arrête (👂) et se tourne vers toi tant que dure la conversation ; le jeu ne s'arrête pas.",
      "La conversation cesse s'il a plus pressé (une alerte, une attaque), si tu t'éloignes, ou si l'heure de faire autre chose arrive (« Il faut que j'y aille »).",
      "Il refuse s'il a un devoir (un garde qui porte la paie, une escorte) ou s'il t'en veut. Au-dessus de vous deux : « 💬 … bavarde avec toi ».",
    ],
    preparer: (m) => {
      jusqua(m, 1, 9);
      const h = vivant(m, (x) => x.chemin.length > 3 && !x.vie.mission && !x.vie.reaction && !estBandit(x.p) && !estGarde(x.p))!;
      aCote(m, h);
      return h.p.id;
    },
    promet: { quoi: "il accepte et s'arrête (une réaction « écouter »)", heures: 1, vrai: (m, id) => {
      const h = m.habitants.find((x) => x.p.id === id)!;
      return ecouter(m, h) === null && h.vie.reaction?.sorte === 'ecoute';
    } },
  },
  {
    id: 'acheter-porte', titre: 'Acheter ce que quelqu\'un porte sur lui (le marchand sur la route)', systeme: 'gens.md',
    observer: [
      "Un marchand passe, chargé. E : lui parler, puis « 🛒 Acheter ce qu'il porte » : à gauche ton sac (donner), à droite ce qu'il veut bien vendre, au prix d'une boutique de son royaume.",
      "Il garde ses outils, son épée et deux repas pour lui. La même règle pour tout le monde : un fermier qui rentre avec son blé te le vend aussi.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10);
      const h = vivant(m, (x) => x.p.role === 'marchand' && x.intention?.sorte !== 'dort') ?? vivant(m, (x) => x.p.role === 'fermier')!;
      ajouter(h.fiche.sac, 'laine', 6); ajouter(h.fiche.sac, 'pain', 4);
      aCote(m, h); m.joueur.fiche.bourse += 80;
      return h.p.id;
    },
    promet: { quoi: 'on lui achète de la laine ; il garde deux repas', heures: 1, vrai: (m, id) => {
      const h = m.habitants.find((x) => x.p.id === id)!;
      const pains = compter(h.fiche.sac, 'pain'), vend = enTropSur(h).find(([x]) => x === 'pain')?.[1] ?? 0;
      return prendreDans(m, dePersonne(m, h), 'laine', 1).startsWith('Tu achètes') && vend === Math.max(0, pains - REGLAGES.deLaMain.repasGardes);
    } },
  },
  {
    id: 'dispute', titre: 'Le soir, à la taverne : ceux qui t\'en veulent te le disent', systeme: 'gens.md',
    observer: [
      "C'est le soir, à la taverne des plaines ; ceux qui sont là t'en veulent (le scénario s'en est chargé).",
      "La même règle qu'entre eux : deux amis trinquent, deux ennemis se disputent (une bulle au-dessus d'eux ; pour toi, une ligne en bas de l'écran, et pourquoi).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 19.2);
      const tav = m.terrain.batiments.find((b) => b.ref === taverneDe('plaines'))!;
      aCote(m, { x: tav.x, y: tav.y });
      const la = m.habitants.filter((h) => !h.fiche.mort && Math.hypot(h.x - m.joueur.x, h.y - m.joueur.y) < 3);
      for (const h of la) acte(m.societe.relations, personne(h), moi(m), -60, 'tu as renversé sa bière');
      return null;
    },
    promet: { quoi: "quelqu'un se dispute avec toi", heures: 4, vrai: (m) => m.societe.interactions.some((x) => x.sorte === 'disputent' && (x.a === 'joueur' || x.b === 'joueur')) },
  },
  {
    id: 'assomme-garde', titre: 'Assommé par un garde : porté au cachot, réveillé dans la cellule', systeme: 'loi.md',
    observer: [
      "Tu es banni des plaines (3 étoiles) et presque à bout de forces ; un garde te voit et vient se battre. Laisse-le faire.",
      "Tu tombes : l'écran devient noir (« Tu es assommé… on te porte »). Le garde te porte à pied jusqu'à la caserne ; tu ne reviens pas à toi en route.",
      "Tu te réveilles dans la cellule (⛓ cachot, dans un coin de la caserne) : une ligne dit ce qu'on t'a pris en arrivant. Tu y bouges, tu n'en sors pas avant le matin (N : dormir jusqu'à ta sortie).",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10);
      const g = vivant(m, (h) => h.p.royaume === 'plaines' && h.p.role === 'garde')!;
      m.joueur.fiche.etoiles.plaines = 3; m.joueur.fiche.fauteLe.plaines = 1; m.joueur.fiche.bourse = 40; m.joueur.fiche.pv = 1;
      m.joueur.x = g.x + 0.6; m.joueur.y = g.y; g.regard = [1, 0]; g.chemin = [];
      return null;
    },
    promet: { quoi: 'le garde le porte au cachot ; il se réveille dans la cellule', heures: 8, vrai: (m) => enCellule(m) && (m.joueur.fiche.koJusqua === null || m.horloge.t >= m.joueur.fiche.koJusqua) },
  },
  {
    id: 'cellule', titre: 'Au cachot : la cellule commune, parler aux prisonniers', systeme: 'loi.md',
    observer: [
      "Tu es au cachot des plaines jusqu'au matin, avec un voleur que les gardes viennent d'y mettre.",
      "Tu bouges dans la cellule, sans en sortir. E : parler au prisonnier (ce qu'il pense de toi, ce qui lui manque…).",
      "Regarde la caserne : la cellule à barreaux au fond, dans un coin ; les lits, le râtelier de l'armurerie, le coffre des saisies.",
      "N : dormir (le panneau propose de quoi atteindre ta sortie). Le matin (7 h), on te relâche.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 20);
      const v = vivant(m, (h) => h.p.role === 'journalier' && h.p.royaume === 'plaines')!;
      const c = cachotDe(m, 'plaines');
      v.fiche.prisonnier = { chez: 'plaines', jusqua: auMatin(m.horloge.t), ou: c, escorte: null };
      v.x = c[0] + 0.15; v.y = c[1]; v.chemin = [];
      m.joueur.fiche.prisonnier = { chez: 'plaines', jusqua: auMatin(m.horloge.t), ou: c, escorte: null };
      m.joueur.x = c[0] - 0.15; m.joueur.y = c[1]; m.joueur.enHaut = null;
      return v.p.id;
    },
    promet: { quoi: 'on peut parler au prisonnier, dans la cellule', heures: 1, vrai: (m, id) => {
      const v = m.habitants.find((h) => h.p.id === id)!;
      m.joueur.x = v.x - 0.15; m.joueur.y = v.y; m.joueur.regard = [1, 0];
      return enCellule(m) && ici(m).e?.sorte === 'parler';
    } },
  },
  {
    id: 'sommeil', titre: 'Dormir : on choisit ses heures (et ce qu\'on y gagne)', systeme: 'joueur.md',
    observer: [
      "Tu es chez toi, épuisé, à 22 h. E : le panneau du sommeil. ← → : une heure de moins, de plus ; il dit quand tu te réveilleras, et ton repos (avant → après). E : dormir.",
      "Sors et appuie sur N : par terre, la barre s'arrête à 60 % (le trait jaune) ; au-delà, dormir ne fait que passer le temps — autant d'heures que tu veux.",
      "Échap : te lever avant l'heure. On te frappe, un garde vient, des bandits : tu te réveilles en sursaut.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 22);
      const ma = m.societe.maisons.find((x) => !x.proprietaire && !x.fonction && x.royaume === 'plaines')!;
      ma.proprietaire = 'joueur';
      const b = m.terrain.batiments.find((x) => x.ref === ma.id)!;
      m.joueur.x = b.porte[0]; m.joueur.y = b.porte[1]; m.joueur.enHaut = null;
      m.joueur.fiche.fatigue = 10;
      return null;
    },
    promet: { quoi: 'il peut dormir chez lui (épuisé)', heures: 1, vrai: (m) => ici(m).e?.sorte === 'dormir' || m.joueur.dort },
  },
  {
    id: 'crocheter', titre: 'Crocheter une serrure : trois goupilles, et un œil sur la rue', systeme: 'loi.md',
    observer: [
      "Tu es devant une maison fermée des plaines. E : une serrure apparaît au-dessus de toi. Appuie sur E quand le curseur est dans le vert : trois goupilles, et la porte s'ouvre. Le curseur accélère à chaque goupille.",
      "À côté du vert, ça claque : la dernière goupille retombe, et les gens tout près l'entendent, même endormis.",
      "Le monde continue autour de toi : si quelqu'un te voit faire, il court prévenir un garde (👁). Bouge (ou Échap) pour t'arrêter ; la porte reste fermée.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 10.5);
      const b = m.terrain.batiments.find((x) => x.type === 'maison' && x.carte === 'plaines' && porteFermee(m, x))!;
      m.joueur.x = b.porte[0] + (b.cote === 'e' ? 0.3 : b.cote === 'o' ? -0.3 : 0); m.joueur.y = b.porte[1] + (b.cote === 's' ? 0.3 : b.cote === 'n' ? -0.3 : 0);
      return b.ref;
    },
    promet: { quoi: 'crocheter, puis s\'arrêter : la porte reste fermée ; trois goupilles poussées, elle s\'ouvre', heures: 1, vrai: (m, ref) => {
      const b = m.terrain.batiments.find((x) => x.ref === ref)!;
      if (!porteFermee(m, b)) return false;
      crocheter(m, b);
      const occupe = !!m.joueur.geste;
      interrompre(m);
      if (!occupe || m.joueur.geste || !porteFermee(m, b)) return false;
      crocheter(m, b);
      const serrure = () => (m.joueur as { geste: Geste | null }).geste?.serrure;
      for (let k = 0; k < 400; k++) { const s = serrure(); if (!s) break; if (auCran(s)) pousserGoupille(m); else avancerGeste(m, 0.05); }
      return !porteFermee(m, b);
    } },
  },
  {
    id: 'decouverte', titre: 'La carte qui se découvre : un panneau, un camp caché', systeme: 'monde.md',
    observer: [
      "Tu es devant un panneau. E pour le lire : sa grande zone s'inscrit sur ta carte (Tab, ou M), avec les routes qui y passent.",
      "Mais les lieux cachés qu'elle contient (les camps des bandits) restent dans le blanc : aucun panneau ne les indique. Tu les découvres en y entrant (« 🗺 Tu découvres… »).",
      "Monter en hauteur (une tour, un grand arbre) montre les alentours, de jour. À l'éditeur, la case « Cachée » d'une région ou d'une zone fait un lieu caché.",
    ],
    preparer: (m) => {
      jusqua(m, 1, 9);
      const t = m.terrain;
      const p = t.panneaux.find((p) => t.cachees.some((k) => k.cible !== p.cible && p.dedans((k.boite.x0 + k.boite.x1) / 2, (k.boite.y0 + k.boite.y1) / 2))) ?? t.panneaux[0];
      m.joueur.x = p.x + 0.15; m.joueur.y = p.y + 0.15; m.joueur.enHaut = null;
      return p;
    },
    promet: { quoi: 'lire le panneau inscrit sa zone, sans les lieux cachés', heures: 1, vrai: (m, p) => { lirePanneau(m, p); return m.joueur.carnet.lieux.has(p.cible) && !m.terrain.cachees.some((k) => m.joueur.carnet.lieux.has(k.cible)); } },
  },
];

export const scenario = (id: string | null): Scenario | undefined => SCENARIOS.find((s) => s.id === id);
