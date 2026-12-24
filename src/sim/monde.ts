// Le monde : le terrain, le temps, les habitants, l'économie, la société, la loi, la poule ; le joueur qui y marche.
// Un pas de l'île (`unPas`). Ce que le joueur fait (acheter, récolter, l'ardoise, dormir…) est dans joueur.ts.
import { savoirDuRole } from './dialogue';
import { estRoi } from './capacites';
import { ROYAUMES_DE_LA_CARTE } from './lieux';
import { decouvrirCachees, interditAuJoueur, joueurPresent, tenirSaBoutique } from './joueur';
import { construireNavigation, type Navigation } from './chemins';
import { coffreCommunDe, creerEconomie, etalDuJoueur, heureDeService, vieEconomique, type Economie } from './economie';
import type { Pt } from './geo';
import { brancher, creerSociete, perdreSaPlace, vieSociale, type Place, type Societe } from './societe';
import { ajouter as ajouterObjet, nouveauSac, type IdObjet } from './objets';
import { cEst, lireHeure, texteHeure, nouvelleHorloge, type Horloge } from './temps';
import { apprendreLien, noterJournal, nouveauCarnet, voir, type Carnet } from './carnet';
import { creerHabitants, creerPlaceur, faireVivre, type Habitant, type OuEst } from './habitants';
import { avancerLoi, combatsDuJoueur, oublierFautes } from './loi';
import { arrestations, avancerDuel, defis, lacherAuxPortes, misere, retours, type Duel } from './bandes';
import { avancerEmbuscades, deciderEmbuscades, enEmbuscade } from './embuscades';
import { avancerMonstres, monstresDe, sortieDesMonstres } from './monstres';
import { eclaire } from './lumieres';
import { enterrerLesButins } from './depots';
import { combatsEntrePnj } from './combat';
import { escortes } from './cachot';
import { arreterGeste, avancerGeste, type Geste } from './geste';
import { avancerRaids, declarerOuFaireLaPaix, gardesEnGuerre, humeurDesRois, lancerRaids } from './guerre';
import { affairesDeLaPoule, convoitises, nouvellePoule, userPoule, voirLaPoule, type EtatPoule } from './poule';
import { succession } from './cour';
import { marcher, placeLibre, type Corps } from './marcher';
import { REGLAGES } from './reglages';
import { versOu } from './vue';
import { CARTE } from './donnees';
import { avoirFaim, effetFaim, effetFatigue, souffrirDeLaFaim, fatiguer, nouvelleFiche, reposer, type Fiche } from './fiche';
import { construireTerrain, Sol, solA, type PointDeVue, type Terrain } from './terrain';

/** Le naufragé arrive sur la plage d'arrivée, au sud des plaines (décidé). */
/** Le départ du joueur : posé sur la carte (la plage d'arrivée). */
export const DEPART = { x: CARTE.depart[0], y: CARTE.depart[1] };

export interface Monde {
  terrain: Terrain;
  navigation: Navigation;
  habitants: Habitant[];
  economie: Economie;
  /** Les maisons, les places, les familles. */
  societe: Societe;
  horloge: Horloge;
  joueur: Corps & {
    /** Sa fiche (le tronc commun) : la même que celle de chaque PNJ. */
    fiche: Fiche;
    enHaut: PointDeVue | null;
    /** Là où il regarde (sa dernière direction de marche) : ce qui est devant lui est sa cible. */
    regard: Pt;
    /** Ce qu'il fait de ses mains (récolter, travailler, fabriquer, crocheter) : une barre qui avance (`geste.ts`). */
    geste: Geste | null;
    /** La récolte entamée, par chose (trouvé par les joueurs automatiques, déc. 2026 : à la main, chaque séance repartait de zéro et
     *  la fraction récoltée se perdait — 3 h à 0,25 bûche l'heure ne donnaient rien) : on reprend où l'on s'était arrêté, comme un PNJ. */
    entame?: Partial<Record<IdObjet, number>>;
    /** La fatigue (100 : reposé ; décidé après les tests de la V2), le lit de la nuit, l'ivresse (en bières). */
    ivresse: number;
    /** Les portes de maisons qu'il a crochetées (jusqu'à quand elles restent ouvertes pour lui). */
    crochetees?: Record<string, number>;
    /** Sa place (un champ, une coupe, un bateau…) et l'endroit où l'on y travaille. */
    place: { place: Place; point: Pt; nom: string } | null;
    /** Il dort (le temps file), jusqu'à son réveil (l'heure qu'il a choisie). */
    dort: boolean; reveil: number;
    /** Les heures passées à son poste aujourd'hui (le garde est payé s'il y est allé, décidé : ce qui se fait avec les mains demande sa présence). */
    aSonPoste: number; joursAbsent: number; /** La place dont il a déjà appris ce qu'on y sait (`savoirDuRole`). */ savoirDe?: string;
    /** Sa paie du jour, que le capitaine doit lui apporter (après les tests de la V1 : plus de paie à distance). */
    /** Ce qu'on a pris dans un coffre commun, en valeur (le rendre n'est pas un don). */
    prisAuCoffre?: Record<string, number>;
    /** Son carnet : ce qu'il a vu et appris, avec où et quand. */
    carnet: Carnet;
    /** Son dernier coup ; ceux qui l'ont attaqué (se défendre n'est pas un crime). */
    dernierCoup: number; agresseurs: Set<string>;
    /** La loi : s'il a refusé de se rendre, par royaume. */
    enFuite: Record<string, boolean>;
    /** Ses hauts faits (retrouver la poule, vaincre un chef de bande…) ; son conjoint. */
  };
  /** La poule : son usure, ce que les royaumes savent d'elle, qui la cherche. */
  poule: EtatPoule;
  /** Un garde le somme de se rendre ; des bandits lui barrent la route. */
  sommation: { garde: string; royaume: string } | null;
  embuscade: { n: number; peage: number } | null;
  /** Quelqu'un est venu le trouver et attend sa réponse : son chef, pour une embuscade ; un lieutenant, pour un duel. */
  demande: { sorte: 'embuscade' | 'defi'; qui: string; lieu?: string } | null;
  /** Le duel en cours, pour la place d'un chef de bande. */
  duel: Duel | null;
  /** La dernière heure où la loi et les bandes ont fait leurs choses du jour. */
  heureLoi: number;
  /** Ce qui arrive au joueur et qu'il faut lui dire (le HUD les affiche, puis vide la liste). */
  evenements: string[];
  /** La dernière interaction entre PNJ déjà vue (pour ne pas la compter deux fois). */
  vuJusqua: number;
  /** Le dernier jour où l'on a parlé à chacun (parler rapproche, une fois par jour). */
  parleLe: Map<string, number>;
  /** Le mode triche : la vitesse du temps, et traverser les murs. */
  /** La graine de la partie (absente : l'île des tests, toujours la même). */
  graine?: number;
  /** Le mode triche (F2) : le temps, courir, traverser les murs, voir la vue des PNJ. */
  triche: { actif: boolean; vitesseTemps: number; fantome: boolean; course: number; vues: boolean };
}

/** L'île elle-même (le sol, les murs, la grille des chemins) ne change pas en jouant : une seule fois par programme, pour toutes les parties
 *  (une nouvelle partie va plus vite, et les tests, qui en créent des dizaines, aussi). */
let ile: { terrain: Terrain; navigation: Navigation } | null = null;
function lIle(): { terrain: Terrain; navigation: Navigation } {
  if (!ile) { const terrain = construireTerrain(); ile = { terrain, navigation: construireNavigation(terrain) }; }
  return ile;
}

/** Créer l'île. Avec une graine (décidé après les tests de la V2, à la place du prologue) : le départ change d'une partie à l'autre
 *  (qui tient la poule, la fortune de chacun, le hasard des choix des PNJ) ; sans graine (les tests), toujours la même île. */
export function creerMonde(graine?: number): Monde {
  const { terrain, navigation } = lIle();
  const p = placeLibre(terrain, DEPART.x, DEPART.y);
  const placeur = creerPlaceur(terrain, navigation);
  const habitants = creerHabitants(terrain, navigation, placeur);
  if (graine !== undefined) varierLeDepart(habitants, graine);
  const economie = creerEconomie(terrain, habitants), societe = creerSociete(habitants, placeur, [DEPART.x, DEPART.y], graine ?? 7);
  if (graine !== undefined) {
    // La poule commence chez l'un des trois rois.
    const r = ROYAUMES_DE_LA_CARTE[Math.abs(graine) % ROYAUMES_DE_LA_CARTE.length];
    const roi = habitants.find((h) => estRoi(h.p) && h.p.royaume === r);
    if (roi) economie.pouleChez = roi.p.id;
  }
  brancher(societe, economie);
  enterrerLesButins(economie.depots, terrain.decors.filter((d) => d.type === 'butin').map((d): Pt => [d.x, d.y]), graine ?? 7);
  const m: Monde = {
    graine,
    terrain, navigation, habitants, economie, societe, horloge: nouvelleHorloge(),
    // Le naufragé : rien dans les poches, pas un œuf (décidé : on débarque sans rien).
    joueur: { ...p, fiche: ficheDuNaufrage(), regard: [0, -1] as Pt, enHaut: null, ivresse: 0, geste: null, place: null, dort: false, reveil: 0, aSonPoste: 0, joursAbsent: 0, carnet: nouveauCarnet(), dernierCoup: 0, agresseurs: new Set(), enFuite: {} },
    poule: nouvellePoule(),
    sommation: null, embuscade: null, demande: null, duel: null, heureLoi: -1,
    triche: { actif: false, vitesseTemps: 1, fantome: false, course: 1, vues: false },
    evenements: [], vuJusqua: 0, parleLe: new Map(),
  };
  // La société voit le joueur (sa bourse, pour l'impôt de sa maison).
  societe.joueur = m.joueur;
  return m;
}

/** La fiche du naufragé : rien dans les poches, pas un œuf (décidé : on débarque sans rien) ; un peu faim ; son épée (s'il en trouve une)
 *  et ses traits (au départ, aucun : « on verra plus tard », décidé). */
function ficheDuNaufrage(): Fiche {
  const f = nouvelleFiche(nouveauSac('poches'), 0, REGLAGES.economie.dureeArme);
  f.faim = 80; f.pv = f.pvMax = REGLAGES.loi.pv;
  // Ce qu'il a sauvé de l'épave (la règle des naufragés PNJ).
  ajouterObjet(f.sac, 'pain', REGLAGES.vie.naufrages.vivres);
  return f;
}

/** Ce que la graine change au départ : la fortune de chacun (de −30 % à +30 %). */
function varierLeDepart(habitants: Habitant[], graine: number): void {
  for (const h of habitants) {
    let k = graine | 0; for (let i = 0; i < h.p.id.length; i++) k = (Math.imul(k, 31) + h.p.id.charCodeAt(i)) | 0;
    const f = 0.7 + ((k >>> 0) % 1000) / 1000 * 0.6;
    h.fiche.bourse = Math.round(h.fiche.bourse * f);
  }
}

/** Le joueur peut-il agir ? (la même règle que pour les PNJ : vivant, conscient, libre ; ni endormi, ni occupé). */
export const joueurPeutAgir = (m: Monde): boolean => { const j = m.joueur; return !j.fiche.mort && j.fiche.koJusqua === null && !j.dort && !j.geste && !j.fiche.prisonnier; };

/** La vitesse du temps (décidé, 24/12) : éveillé, toujours normale ; inconscient (endormi, assommé), il file. */
export const vitesseDuTemps = (m: Monde): number => (m.joueur.dort || m.joueur.fiche.koJusqua !== null ? REGLAGES.vie.vitesseSommeil : m.triche.vitesseTemps);

/** S'arrêter (Échap, ou bouger pendant un geste) : se lever, ou cesser ce qu'on fait. */
export function interrompre(m: Monde): string {
  if (m.joueur.fiche.koJusqua !== null) return '';
  if (m.joueur.dort) { seReveiller(m); return 'Tu te lèves.'; }
  return arreterGeste(m);
}

/** Fait avancer le monde de dt secondes réelles, avec la direction voulue par le joueur. */
export function avancer(m: Monde, dt: number, dx: number, dy: number): void {
  const j = m.joueur;
  // Bouger arrête ce qu'on fait de ses mains.
  if ((dx || dy) && j.geste) { const t = arreterGeste(m); if (t) annoncer(m, t); }
  const vitesse = vitesseDuTemps(m), alerte0 = !!m.sommation || !!m.embuscade;
  for (let reste = dt * vitesse; reste > 0; reste -= 1) {
    const pas = Math.min(1, reste), pv0 = j.fiche.pv;
    unPas(m, pas);
    // Assommé : le temps file jusqu'à ce qu'il revienne à lui.
    if (j.fiche.koJusqua !== null && m.horloge.t >= j.fiche.koJusqua) { j.fiche.koJusqua = null; j.fiche.pv = Math.ceil(j.fiche.pvMax / 2); break; }
    // La sortie du cachot (le matin ; la paix ou quelques jours, pour un prisonnier de guerre).
    const pr = j.fiche.prisonnier;
    if (pr && !pr.escorte && m.horloge.t >= pr.jusqua) {
      j.fiche.prisonnier = null; j.fiche.saufConduit = m.horloge.t + REGLAGES.dureeJournee / 4;
      if (j.dort) seReveiller(m);
      m.evenements.push('⛓ On te relâche : tu as quelques heures pour rentrer chez toi.');
      break;
    }
    if (j.dort) {
      // Réveillé en sursaut : on te frappe, un garde vient, des bandits te barrent la route ; sinon, à l'heure dite, soigné.
      if (j.fiche.pv < pv0 || (!alerte0 && (m.sommation || m.embuscade))) { seReveiller(m); annoncer(m, 'Tu te réveilles en sursaut !'); break; }
      if (m.horloge.t >= j.reveil) { j.fiche.pv = j.fiche.pvMax; seReveiller(m); break; }
    } else if (j.fiche.koJusqua !== null && vitesse !== REGLAGES.vie.vitesseSommeil) break; // il vient de tomber
    avancerGeste(m, pas);
    sonService(m, pas);
    savoirDuRole(m, sertLesSiens(m), Math.floor(lireHeure(m.horloge).heure) !== Math.floor(lireHeure({ t: m.horloge.t - pas }).heure));
  }
  // Ce qu'on voit s'inscrit sur la carte du carnet ; ce qu'on voit entre les gens aussi.
  voir(m.joueur.carnet, [m.joueur.x, m.joueur.y], portee(m, 0).rayon);
  decouvrirCachees(m);
  for (const x of m.societe.interactions) {
    if (x.n <= m.vuJusqua || x.sorte === 'bavardent' || x.a === 'joueur' || x.b === 'joueur' || Math.hypot(x.ou[0] - m.joueur.x, x.ou[1] - m.joueur.y) > REGLAGES.relations.voirDeLoin) continue;
    m.vuJusqua = x.n;
    apprendreLien(m.joueur.carnet, x.a, x.b, x.sorte === 'boivent' ? 'amis' : 'ennemis', `vus ${x.sorte === 'boivent' ? 'boire ensemble' : 'se disputer'}, ${quand(m)}`);
  }
  for (const t of m.societe.evenementsJoueur.splice(0)) annoncer(m, t);
  for (const r of m.societe.ardoise.ratesDuJoueur.splice(0)) { m.joueur.carnet.commandes.push({ quand: quand(m), texte: r }); annoncer(m, `Commande ${r}.`); }
  if (m.joueur.dort || m.joueur.fiche.koJusqua !== null || m.joueur.fiche.mort || m.joueur.fiche.prisonnier?.escorte) return;
  if (dx || dy) {
    m.joueur.regard = versOu(m.joueur.regard, dx, dy);
    if (m.joueur.enHaut) m.joueur.enHaut = null; // on redescend en bougeant
    // Affamé, on avance moins vite.
    const F = REGLAGES.fatigue;
    const faible = effetFaim(m.joueur.fiche) * effetFatigue(m.joueur.fiche) * (m.joueur.ivresse >= F.ivre ? F.effetIvre : 1);
    marcher(m.terrain, m.joueur, dx, dy, dt, (m.triche.actif ? m.triche.course : 1) * faible, m.triche.actif && m.triche.fantome, interditAuJoueur(m));
  }
}

/** Un pas de vie de l'île (une seconde de jeu au plus) : les habitants, l'économie, la société, la loi et les bandes. */
export function unPas(m: Monde, pas: number): void {
  m.horloge.t += pas;
  faireVivre(m.habitants, m.navigation, m.horloge, pas, m.economie, ouEst(m));
  vieEconomique(m.economie, m.habitants, m.horloge, pas);
  vieSociale(m.societe, m.habitants, m.economie, m.horloge, joueurPresent(m));
  // La loi et l'ombre.
  avancerLoi(m); avancerEmbuscades(m); avancerDuel(m); lacherAuxPortes(m); arrestations(m); combatsEntrePnj(m);
  avancerMonstres(m, pas);
  // La guerre.
  avancerRaids(m); escortes(m); gardesEnGuerre(m);
  affairesDeLaPoule(m);
  combatsDuJoueur(m); voirLaPoule(m);
  if (m.economie.ponteJoueur) { m.joueur.fiche.bourse += m.economie.ponteJoueur; m.evenements.push(`🐔 La poule a pondu : +${m.economie.ponteJoueur} œufs d'or.`); m.economie.ponteJoueur = 0; }
  const heureAbs = Math.floor(m.horloge.t / (REGLAGES.dureeJournee / 24));
  if (heureAbs !== m.heureLoi) {
    m.heureLoi = heureAbs;
    // Les rendez-vous du jour (l'agenda : REGLAGES.agenda).
    const h24 = heureAbs % 24, jour = Math.floor(heureAbs / 24) + 1, A = REGLAGES.agenda, ici = (r: { heure: number }) => cEst(r, h24, jour);
    if (ici(A.oublierFautes)) oublierFautes(m);
    etalDuJoueur(m.economie, m.joueur);
    if (ici(A.soins)) { for (const h of m.habitants) if (!h.fiche.mort && h.fiche.koJusqua === null) h.fiche.pv = h.fiche.pvMax; } // dormir soigne (décidé)
    if (ici(A.succession)) for (const pl of m.societe.places) if (estRoi(pl) && !pl.titulaire) succession(m, pl, pl.ancien ?? null);
    if (ici(A.userPoule)) userPoule(m);
    if (ici(A.convoitises)) convoitises(m);
    if (ici(A.embuscades)) deciderEmbuscades(m);
    sortieDesMonstres(m, h24);
    if (ici(A.raids)) lancerRaids(m);
    if (ici(A.humeurDesRois)) humeurDesRois(m);
    if (ici(A.guerreOuPaix)) declarerOuFaireLaPaix(m);
    m.economie.ennemis = new Set(m.societe.guerre.guerres.flatMap((w) => [`${w.a}|${w.b}`, `${w.b}|${w.a}`]));
    if (ici(A.retours)) retours(m);
    if (ici(A.misere)) misere(m);
    if (ici(A.defis)) defis(m);
  }
  // Le joueur a faim, comme tout le monde ; dormir le soigne. Il fatigue éveillé (plus en travaillant) ; l'ivresse se dissipe.
  avoirFaim(m.joueur.fiche, pas / REGLAGES.dureeJournee);
  if (souffrirDeLaFaim(m.joueur.fiche, pas / REGLAGES.dureeJournee)) m.evenements.push('☠ Tu meurs de faim : voilà des jours que tu n\'as rien mangé.');
  const F = REGLAGES.fatigue, heures = pas / (REGLAGES.dureeJournee / 24);
  if (!m.joueur.dort) fatiguer(m.joueur.fiche, heures, false); // (l'effort du travail : `geste.ts`)
  else reposer(m.joueur.fiche, heures); // en dormant, jusqu'au plafond du lit
  if (m.joueur.ivresse > 0) m.joueur.ivresse = Math.max(0, m.joueur.ivresse - heures / F.degrise);
  tenirSaBoutique(m);
}

/** Où est quelqu'un qu'on suit : le joueur, un habitant (vivant), un monstre. */
function ouEst(m: Monde): OuEst {
  let parId: Map<string, Habitant> | null = null;
  return (s) => {
    if (s.monstre !== undefined) return monstresDe(m).find((x) => x.id === s.monstre) ?? null;
    if (s.qui === 'joueur') return m.joueur;
    parId ??= new Map(m.habitants.map((h) => [h.p.id, h]));
    const h = s.qui ? parId.get(s.qui) : undefined;
    return h && !h.fiche.mort ? h : null;
  };
}

/** Se réveiller (le repos s'est pris en dormant, jusqu'au plafond du lit). */
function seReveiller(m: Monde): void { m.joueur.dort = false; m.joueur.fiche.lit = null; }

/** La portée de vue du joueur : réduite (nuit, forêt noire), normale, grande (point de vue). */
export function portee(m: Monde, nuit: number): { rayon: number; noirceur: number; sorte: 'reduite' | 'normale' | 'grande' } {
  const P = REGLAGES.portee;
  // D'un point de vue, on voit loin… de jour. La nuit, on ne voit pas plus loin autour de soi (après les tests de la V2) ; mais les
  // endroits éclairés se voient de loin (le HUD creuse la nuit autour de chaque lumière).
  if (m.joueur.enHaut && nuit <= 0.3) return { rayon: P.grande, noirceur: nuit * 0.8, sorte: 'grande' };
  // Ivre, on voit moins loin (décidé après les tests de la V2 : trop boire).
  if (m.joueur.ivresse >= REGLAGES.fatigue.ivre) { const p = portee({ ...m, joueur: { ...m.joueur, ivresse: 0 } }, nuit); return { ...p, rayon: p.rayon * REGLAGES.fatigue.effetIvre }; }
  const foret = solA(m.terrain, m.joueur.x, m.joueur.y) === Sol.ForetDense;
  const noirceur = Math.max(nuit, foret ? REGLAGES.foretNoire.noirceur : 0);
  // Dans la lumière (déc. 2026), on voit comme de jour.
  const sombre = noirceur > 0.3 && !eclaire(m.terrain, m.joueur.x, m.joueur.y);
  return { rayon: sombre ? P.reduite : P.normale, noirceur, sorte: sombre ? 'reduite' : 'normale' };
}

/** « jour 4, 7 h » : quand on a appris quelque chose. */
export const quand = (m: Monde): string => texteHeure(m.horloge).replace('Jour', 'jour').replace(/ h \d+$/, ' h');

/** Quelque chose arrive au joueur : on le lui dit, et ça s'écrit dans le journal du carnet. */
export function annoncer(m: Monde, texte: string): void {
  m.evenements.push(texte);
  noterJournal(m.joueur.carnet, quand(m), texte);
}

/** Le joueur sert-il son coffre commun en ce moment (la règle des PNJ : `economie.ts`) ? À son poste, ou en embuscade avec sa bande. */
function sertLesSiens(m: Monde): boolean {
  const j = m.joueur, pl = j.place;
  if (!pl || j.dort || j.fiche.koJusqua !== null || j.fiche.prisonnier || !heureDeService(lireHeure(m.horloge).heure)) return false;
  return Math.hypot(pl.point[0] - j.x, pl.point[1] - j.y) < REGLAGES.vie.porteePlace || enEmbuscade(m);
}

/** Ses heures de service (décidé, 24/12 : elles comptent pour sa part du coffre commun, le trésor ou celui de sa bande, qu'il va prendre
 *  lui-même) ; le garde absent plusieurs jours, le capitaine donne sa place à un autre (décidé). */
function sonService(m: Monde, pas: number): void {
  const j = m.joueur, pl = j.place, commun = pl ? coffreCommunDe(m.economie, pl.place) : undefined;
  for (const b of m.economie.coffres) if (b !== commun && b.heures) delete b.heures.joueur;
  if (!pl || !commun) return;
  const { heure } = lireHeure(m.horloge), avant = lireHeure({ t: m.horloge.t - pas }).heure;
  if (sertLesSiens(m)) { const h = pas / (REGLAGES.dureeJournee / 24); j.aSonPoste += h; commun.heures!.joueur = (commun.heures!.joueur ?? 0) + h; }
  const finie = REGLAGES.plages.service[1];
  if (avant < finie && heure >= finie && j.aSonPoste >= 1) annoncer(m, `Ta journée est finie : ta part t'attend (${commun.nom}, ${Math.round(commun.heures!.joueur ?? 0)} h).`);
  if (avant < 7 && heure >= 7) {
    // (Prisonnier de guerre : il n'est pas « absent ».)
    if (j.aSonPoste >= 1 || j.fiche.prisonnier || pl.place.role !== 'garde') j.joursAbsent = 0;
    else if (++j.joursAbsent >= REGLAGES.vie.joursAbsentMax) {
      j.joursAbsent = 0;
      perdreSaPlace(m.societe, m.habitants, m.economie, m.horloge, pl.place, `Le capitaine a donné ta place à un autre : tu n'étais pas à ton poste.`);
    } else annoncer(m, `Tu n'étais pas à ton poste hier : le capitaine finira par donner ta place à un autre.`);
    j.aSonPoste = 0;
  }
}
