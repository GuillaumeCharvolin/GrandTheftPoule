// Le monde : le terrain, le temps, les habitants, l'économie, la société, la loi, la poule ; le joueur qui y marche.
// Un pas de l'île (`unPas`), le prologue. Ce que le joueur fait (acheter, récolter, l'ardoise, dormir…) est dans joueur.ts.
import { ROYAUMES_DE_LA_CARTE } from './lieux';
import { avancerTravail, decouvrirCachees, finirTravail } from './joueur';
import { interditAuJoueur } from './joueur';
import { construireNavigation, type Navigation } from './chemins';
import { creerEconomie, etalDuJoueur, vieEconomique, type Economie } from './economie';
import type { Pt } from './geo';
import { brancher, creerSociete, vieSociale, type Place, type Societe } from './societe';
import { nouveauSac, type IdObjet } from './objets';
import { cEst, lireHeure, texteHeure, nouvelleHorloge, type Horloge } from './temps';
import { apprendreLien, noterJournal, nouveauCarnet, voir, type Carnet } from './carnet';
import { creerHabitants, creerPlaceur, faireVivre, type Habitant, type OuEst } from './habitants';
import { avancerLoi, combatsDuJoueur, oublierFautes } from './loi';
import { arrestations, avancerEmbuscades, deciderEmbuscades, lacherAuxPortes, misere, retours } from './bandes';
import { avancerMonstres, monstresDe, sortieDesMonstres } from './monstres';
import { eclaire } from './lumieres';
import { enterrerLesButins } from './depots';
import { combatsEntrePnj } from './combat';
import { avancerRaids, escortes, declarerOuFaireLaPaix, gardesEnGuerre, humeurDesRois, lancerRaids } from './guerre';
import { affairesDeLaPoule, convoitises, nouvellePoule, userPoule, voirLaPoule, type EtatPoule } from './poule';
import { succession } from './cour';
import { marcher, placeLibre, type Corps } from './marcher';
import { REGLAGES } from './reglages';
import { versOu } from './vue';
import { CARTE } from './donnees';
import { avoirFaim, effetFaim, effetFatigue, souffrirDeLaFaim, fatiguer, nouvelleFiche, plafondDuLit, reposer, type Fiche } from './fiche';
import { construireTerrain, Sol, solA, type PointDeVue, type Terrain } from './terrain';

/** Le naufragé arrive sur la plage d'arrivée, au sud des plaines (décidé). */
/** Le départ du joueur : posé sur la carte (la plage d'arrivée). */
export const DEPART = { x: CARTE.depart[0], y: CARTE.depart[1] };

export interface Monde {
  terrain: Terrain;
  navigation: Navigation;
  habitants: Habitant[];
  economie: Economie;
  /** Les maisons, les places, les familles (v0.6). */
  societe: Societe;
  horloge: Horloge;
  joueur: Corps & {
    /** Sa fiche (le tronc commun) : la même que celle de chaque PNJ. */
    fiche: Fiche;
    enHaut: PointDeVue | null;
    /** Là où il regarde (sa dernière direction de marche) : ce qui est devant lui est sa cible. */
    regard: Pt;
    /** Une récolte à la main en cours (on tient E) : sa progression, de 0 à 1. */
    recolte: { id: IdObjet; progres: number } | null;
    /** La fatigue (100 : reposé ; décidé après les tests de la V2), le lit de la nuit, l'ivresse (en bières). */
    ivresse: number;
    /** Un travail en cours (le temps file : récolter, ou travailler au chantier, jusqu'à une heure choisie). */
    travail?: { sorte: 'recolte' | 'chantier'; id?: IdObjet; chantier?: number; progres: number; gain: number; arret?: string } | null;
    /** Les portes de maisons qu'il a crochetées (jusqu'à quand elles restent ouvertes pour lui) ; ce qu'il est en train de faire (l'écran le dit). */
    crochetees?: Record<string, number>; occupation?: string | null;
    /** Le chantier où il travaille, tant qu'il tient E (V2) : l'heure en cours. */
    auChantier?: { id: number; progres: number } | null;
    /** Sa place (v0.6 : un champ, une coupe, un bateau…) et l'endroit où l'on y travaille. */
    place: { place: Place; point: Pt; nom: string } | null;
    /** Il dort (dans sa maison) : le temps file jusqu'au matin. */
    dort: boolean;
    /** Il fabrique quelque chose : le temps file jusqu'à… (v0.8). */
    occupeJusqua: number | null;
    /** Il attend (N, comme le MVP) plutôt que de fabriquer. */
    attend: boolean;
    /** Les heures passées à son poste aujourd'hui (le garde est payé s'il y est allé, décidé : ce qui se fait avec les mains demande sa présence). */
    aSonPoste: number; joursAbsent: number;
    /** Sa paie du jour, que le capitaine doit lui apporter (après les tests de la V1 : plus de paie à distance). */
    paieDue?: { royaume: string; k: number } | null;
    /** Son carnet (v0.7) : ce qu'il a vu et appris, avec où et quand. */
    carnet: Carnet;
    /** Son dernier coup ; ceux qui l'ont attaqué (se défendre n'est pas un crime). */
    dernierCoup: number; agresseurs: Set<string>;
    /** La loi : s'il a refusé de se rendre, par royaume. */
    enFuite: Record<string, boolean>;
    /** Ses hauts faits (V1 : retrouver la poule, vaincre un chef de bande…) ; son conjoint. */
  };
  /** La poule (V1) : son usure, ce que les royaumes savent d'elle, qui la cherche. */
  poule: EtatPoule;
  /** Un garde le somme de se rendre (v0.9) ; des bandits lui barrent la route (v0.9). */
  sommation: { garde: string; royaume: string } | null;
  embuscade: { n: number; peage: number } | null;
  /** La dernière heure où la loi et les bandes ont fait leurs choses du jour. */
  heureLoi: number;
  /** Le prologue est en cours (V1) : l'île vit sans le joueur. */
  enPrologue: boolean;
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

/** Créer l'île. Avec une graine (décidé après les tests de la V2, à la place du prologue) : le départ change d'une partie à l'autre
 *  (qui tient la poule, la fortune de chacun, le hasard des choix des PNJ) ; sans graine (les tests), toujours la même île. */
export function creerMonde(graine?: number): Monde {
  const terrain = construireTerrain();
  const p = placeLibre(terrain, DEPART.x, DEPART.y);
  const navigation = construireNavigation(terrain);
  const placeur = creerPlaceur(terrain, navigation);
  const habitants = creerHabitants(terrain, navigation, placeur);
  if (graine !== undefined) varierLeDepart(habitants, graine);
  const economie = creerEconomie(terrain, habitants), societe = creerSociete(habitants, placeur, [DEPART.x, DEPART.y], graine ?? 7);
  if (graine !== undefined) {
    // La poule commence chez l'un des trois rois.
    const r = ROYAUMES_DE_LA_CARTE[Math.abs(graine) % ROYAUMES_DE_LA_CARTE.length];
    const roi = habitants.find((h) => h.p.role === 'noblesse' && h.p.grade === 'roi' && h.p.royaume === r);
    if (roi) economie.pouleChez = roi.p.id;
  }
  brancher(societe, economie);
  enterrerLesButins(economie.depots, terrain.decors.filter((d) => d.type === 'butin').map((d): Pt => [d.x, d.y]), graine ?? 7);
  const m: Monde = {
    graine,
    terrain, navigation, habitants, economie, societe, horloge: nouvelleHorloge(),
    // Le naufragé : rien dans les poches, pas un œuf (décidé : on débarque sans rien).
    joueur: { ...p, fiche: ficheDuNaufrage(), regard: [0, -1] as Pt, enHaut: null, ivresse: 0, recolte: null, place: null, dort: false, occupeJusqua: null, attend: false, aSonPoste: 0, joursAbsent: 0, carnet: nouveauCarnet(), dernierCoup: 0, agresseurs: new Set(), enFuite: {} },
    poule: nouvellePoule(),
    sommation: null, embuscade: null, heureLoi: -1, enPrologue: false,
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
export const joueurPeutAgir = (m: Monde): boolean => { const j = m.joueur; return !j.fiche.mort && j.fiche.koJusqua === null && !j.dort && j.occupeJusqua === null && !j.fiche.prisonnier; };

/** Fait avancer le monde de dt secondes réelles, avec la direction voulue par le joueur. */
export function avancer(m: Monde, dt: number, dx: number, dy: number): void {
  // Le temps passe, et les habitants vivent par petits pas (même quand le temps est accéléré).
  // Dormir chez soi : le temps file jusqu'au matin (6 h), puis on se réveille.
  const vitesse = m.joueur.dort || m.joueur.occupeJusqua !== null || m.joueur.fiche.koJusqua !== null ? REGLAGES.vie.vitesseSommeil : m.triche.vitesseTemps;
  for (let reste = dt * vitesse; reste > 0; reste -= 1) {
    const pas = Math.min(1, reste);
    unPas(m, pas);
    // Assommé : le temps file jusqu'à ce qu'il revienne à lui (v0.9).
    if (m.joueur.fiche.koJusqua !== null && m.horloge.t >= m.joueur.fiche.koJusqua) { m.joueur.fiche.koJusqua = null; m.joueur.fiche.pv = Math.ceil(m.joueur.fiche.pvMax / 2); break; }
    // Le réveil (après les tests, déc. 2026) : reposé autant que le lit le permet ; la nuit, on dort jusqu'au matin.
    if (m.joueur.dort) { const h = lireHeure(m.horloge).heure, nuit = h >= REGLAGES.vie.heureCoucher || h < 6; if (!nuit && m.joueur.fiche.fatigue >= plafondDuLit(m.joueur.fiche.lit) - 0.5) { m.joueur.dort = false; seReveiller(m); break; } }
    if (m.joueur.travail && m.joueur.occupeJusqua !== null) avancerTravail(m, pas);
    if (m.joueur.occupeJusqua !== null && m.horloge.t >= m.joueur.occupeJusqua) { m.joueur.occupeJusqua = null; m.joueur.attend = false; m.joueur.occupation = null; if (m.joueur.travail) annoncer(m, finirTravail(m)); if (m.joueur.fiche.prisonnier) { m.joueur.fiche.prisonnier = null; m.joueur.fiche.saufConduit = m.horloge.t + REGLAGES.dureeJournee / 4; m.evenements.push('⛓ On te relâche : tu as quelques heures pour rentrer chez toi.'); } break; }
    sonPoste(m, pas);
  }
  // Ce qu'on voit s'inscrit sur la carte du carnet ; ce qu'on voit entre les gens aussi (v0.7).
  voir(m.joueur.carnet, [m.joueur.x, m.joueur.y], portee(m, 0).rayon);
  decouvrirCachees(m);
  for (const x of m.societe.interactions) {
    if (x.n <= m.vuJusqua || Math.hypot(x.ou[0] - m.joueur.x, x.ou[1] - m.joueur.y) > REGLAGES.relations.voirDeLoin) continue;
    m.vuJusqua = x.n;
    apprendreLien(m.joueur.carnet, x.a, x.b, x.sorte === 'boivent' ? 'amis' : 'ennemis', `vus ${x.sorte === 'boivent' ? 'boire ensemble' : 'se disputer'}, ${quand(m)}`);
  }
  for (const t of m.societe.evenementsJoueur.splice(0)) annoncer(m, t);
  for (const r of m.societe.ardoise.ratesDuJoueur.splice(0)) { m.joueur.carnet.commandes.push({ quand: quand(m), texte: r }); annoncer(m, `Commande ${r}.`); }
  if (m.joueur.dort || m.joueur.occupeJusqua !== null || m.joueur.fiche.koJusqua !== null || m.joueur.fiche.mort) return;
  if (dx || dy) {
    m.joueur.regard = versOu(m.joueur.regard, dx, dy);
    if (m.joueur.enHaut) m.joueur.enHaut = null; // on redescend en bougeant
    m.joueur.recolte = null; m.joueur.auChantier = null; // on s'arrête de récolter (ou de travailler) en bougeant
    // Affamé, on avance moins vite.
    const F = REGLAGES.fatigue;
    const faible = effetFaim(m.joueur.fiche) * effetFatigue(m.joueur.fiche) * (m.joueur.ivresse >= F.ivre ? F.effetIvre : 1);
    marcher(m.terrain, m.joueur, dx, dy, dt, (m.triche.actif ? m.triche.course : 1) * faible, m.triche.actif && m.triche.fantome, interditAuJoueur(m));
  }
}

/** Un pas de vie de l'île (une seconde de jeu au plus) : les habitants, l'économie, la société, la loi et les bandes (v0.9). */
export function unPas(m: Monde, pas: number): void {
  m.horloge.t += pas;
  faireVivre(m.habitants, m.navigation, m.horloge, pas, m.economie, ouEst(m));
  vieEconomique(m.economie, m.habitants, m.horloge, pas);
  vieSociale(m.societe, m.habitants, m.economie, m.horloge, m.enPrologue ? undefined : { id: 'joueur', traits: m.joueur.fiche.traits, x: m.joueur.x, y: m.joueur.y });
  // La loi et l'ombre (v0.9).
  avancerLoi(m); avancerEmbuscades(m); lacherAuxPortes(m); arrestations(m); combatsEntrePnj(m);
  avancerMonstres(m, pas);
  // La guerre (V2).
  avancerRaids(m); escortes(m); gardesEnGuerre(m);
  affairesDeLaPoule(m);
  if (!m.enPrologue) { combatsDuJoueur(m); voirLaPoule(m); }
  if (m.economie.ponteJoueur) { m.joueur.fiche.bourse += m.economie.ponteJoueur; m.evenements.push(`🐔 La poule a pondu : +${m.economie.ponteJoueur} œufs d'or.`); m.economie.ponteJoueur = 0; }
  const heureAbs = Math.floor(m.horloge.t / (REGLAGES.dureeJournee / 24));
  if (heureAbs !== m.heureLoi) {
    m.heureLoi = heureAbs;
    // Les rendez-vous du jour (l'agenda : REGLAGES.agenda).
    const h24 = heureAbs % 24, jour = Math.floor(heureAbs / 24) + 1, A = REGLAGES.agenda, ici = (r: { heure: number }) => cEst(r, h24, jour);
    if (ici(A.oublierFautes)) oublierFautes(m);
    etalDuJoueur(m.economie, m.joueur);
    if (ici(A.soins)) { for (const h of m.habitants) if (!h.fiche.mort && h.fiche.koJusqua === null) h.fiche.pv = h.fiche.pvMax; } // dormir soigne (décidé)
    if (ici(A.succession)) for (const pl of m.societe.places) if (pl.role === 'noblesse' && pl.grade === 'roi' && !pl.titulaire) succession(m, pl, pl.ancien ?? null);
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
  }
  if (m.enPrologue) return;
  // Le joueur a faim, comme tout le monde ; dormir le soigne. Il fatigue éveillé (plus en travaillant) ; l'ivresse se dissipe.
  avoirFaim(m.joueur.fiche, pas / REGLAGES.dureeJournee);
  if (souffrirDeLaFaim(m.joueur.fiche, pas / REGLAGES.dureeJournee)) m.evenements.push('☠ Tu meurs de faim : voilà des jours que tu n\'as rien mangé.');
  const F = REGLAGES.fatigue, heures = pas / (REGLAGES.dureeJournee / 24);
  if (!m.joueur.dort) fatiguer(m.joueur.fiche, heures, !!m.joueur.travail);
  else reposer(m.joueur.fiche, heures); // en dormant, jusqu'au plafond du lit
  if (m.joueur.ivresse > 0) m.joueur.ivresse = Math.max(0, m.joueur.ivresse - heures / F.degrise);
  if (m.joueur.dort) m.joueur.fiche.pv = m.joueur.fiche.pvMax;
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

/** Au réveil : un lit (chez soi, à la taverne) repose tout ; par terre, à moitié (décidé après les tests de la V2). */
function seReveiller(m: Monde): void {
  const j = m.joueur, F = REGLAGES.fatigue;
  // (Le repos se prend en dormant, jusqu'au plafond du lit : un lit, un abri — grange, abri, paillasse, gratuit —, par terre ; déc. 2026.)
  void F;
  if (j.fiche.lit === 'terre') annoncer(m, 'Tu as dormi par terre : tu te reposes mal.');
  j.fiche.lit = null;
}

/** Le prologue (V1, décidé) : l'île vit sans le joueur pendant… jours (« une à deux années ») ; quand le naufragé arrive, à 7 h,
 *  tout est là où la simulation l'a laissé. `chaqueJour` permet d'afficher l'avancée. */
export function prologue(m: Monde, jours: number = REGLAGES.prologue.jours, chaqueJour?: (j: number) => void): void {
  m.enPrologue = true;
  const D = REGLAGES.dureeJournee, fin = (Math.floor(m.horloge.t / D) + jours) * D + (REGLAGES.heureDepart / 24) * D;
  while (m.horloge.t < fin) { unPas(m, 1); if (chaqueJour && Math.floor(m.horloge.t) % D === 0) chaqueJour(Math.floor(m.horloge.t / D)); }
  m.enPrologue = false;
}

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

/** Le garde est payé chaque matin s'il est allé à son poste la veille ; absent plusieurs jours, le capitaine donne sa place à un autre (décidé). */
function sonPoste(m: Monde, pas: number): void {
  const j = m.joueur, pl = j.place;
  // La noblesse (V1) : payée chaque matin (elle siège à la cour quand elle le veut).
  if (pl && pl.place.role === 'noblesse') { const { heure } = lireHeure(m.horloge), avant = lireHeure({ t: m.horloge.t - pas }).heure; if (avant < 7 && heure >= 7) j.paieDue = { royaume: pl.place.royaume, k: REGLAGES.economie.paie * (pl.place.grade === 'roi' ? 3 : 1) }; return; }
  if (!pl || pl.place.role !== 'garde') return;
  // Prisonnier de guerre : il n'est pas « absent » (V2).
  if (j.fiche.prisonnier) { j.aSonPoste = Math.max(j.aSonPoste, 1); return; }
  const { heure } = lireHeure(m.horloge), avant = lireHeure({ t: m.horloge.t - pas }).heure;
  if (heure >= 8 && heure < REGLAGES.journee.finTravail && Math.hypot(pl.point[0] - j.x, pl.point[1] - j.y) < REGLAGES.vie.porteePlace) j.aSonPoste += pas / (REGLAGES.dureeJournee / 24);
  if (avant < 7 && heure >= 7) {
    const r = pl.place.royaume;
    if (j.aSonPoste >= 1) {
      j.paieDue = { royaume: r, k: REGLAGES.economie.paie }; j.joursAbsent = 0;
      annoncer(m, `Tu étais à ton poste hier : le capitaine t'apportera ta paie aujourd'hui.`);
    } else if (++j.joursAbsent >= REGLAGES.vie.joursAbsentMax) {
      pl.place.titulaire = null; pl.place.libreDepuis = lireHeure(m.horloge).jour; j.place = null; j.joursAbsent = 0;
      annoncer(m, `Le capitaine a donné ta place à un autre : tu n'étais pas à ton poste.`);
    } else annoncer(m, `Pas de paie : tu n'étais pas à ton poste hier.`);
    j.aSonPoste = 0;
  }
}
