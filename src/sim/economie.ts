// L'économie : récolter, vendre, cuisiner, manger, la paie, l'impôt, la poule, les prix du jour.

import { estCapitaine, payeParLeTresor, estRoi, estBandit } from './capacites';
import { aUnRoi, CAMPS_DE_LA_CARTE, caserneDe, COMPTOIR, nomDuCamp, regionDu, ROYAUMES_DE_LA_CARTE, siegeDe, taverneDe } from './lieux';
import { enTropSur } from './garder';
import { AU_TRAVAIL, DEVOIRS, enCours, RECOLTER } from './cerveau';
import { avoirFaim, effetFatigue, nouvelleFiche, souffrirDeLaFaim, type Fiche } from './fiche';
import { COFFRES, LIEUX_DE_TRAVAIL, POULE } from './donnees';
import type { Pt } from './geo';
import type { Habitant } from './habitants';
import { decalageDe } from './presence';

import { coffreDe, nouveauxDepots, prendre, ranger, type Depots } from './depots';
import { ajouter, compter, meilleurRepas, nouveauSac, OBJETS, place, placeEnGardantUneCase, repasDansLeSac, retirer, type IdObjet, type Sac } from './objets';
import { REGLAGES } from './reglages';
import { MODELES, PRIX_BASE, RECOLTE, recolteDe, recolteParHeure, stockNormal, type Recette } from './production';
export { RECETTES, RECOLTE } from './production';
import { a as aLeTrait, facteurTravail, pratiquer } from './traits';
import type { Terrain } from './terrain';
import { cEst, dans, lireHeure, type Horloge } from './temps';
import { fondDe } from './reserves';

const E = REGLAGES.economie;
/** Les royaumes (tirés de la carte : ceux qui ont un siège), et le comptoir de la guilde (« hors »). */
export const ROYAUMES: readonly string[] = [...ROYAUMES_DE_LA_CARTE, COMPTOIR];
export type Royaume = string;

export interface Boutique {
  id: string; nom: string; royaume: Royaume;
  /** Là où l'on vient acheter et vendre. */
  point: Pt;
  stock: Partial<Record<IdObjet, number>>; caisse: number;
  achete: IdObjet[]; vend: IdObjet[]; recettes: Recette[];
  /** Un étal de marché : il achète et vend de tout. */
  marche: boolean;
  tenanciers: Habitant[];
  /** L'étal d'un marchand (décidé après les tests de la V1) : il est à lui, sa caisse est sa bourse, son stock ce qu'il a acheté. */
  proprio?: Habitant;
  /** Une boutique sans patron (décidé : elle est à tous ceux qui y travaillent) : les heures de chacun, pas encore payées. */
  heures?: Record<string, number>;
  /** Le palier du lieu (un raid peut le « casser », il perd un palier ; le roi le répare) et son palier de départ. Il règle la vitesse de fabrication. */
  palier?: number; palierDepart?: number;
  /** Ce qu'elle veut garder de chaque chose, si ce n'est pas ce que demandent ses recettes (l'armurerie : quelques épées). */
  plafonds?: Partial<Record<IdObjet, number>>;
  /** L'armurerie d'une caserne : elle ne vend rien ; le capitaine la tient, les gardes y prennent une épée quand la leur casse. */
  armurerie?: boolean;
  /** L'étal du joueur marchand : sa caisse est sa bourse ; on n'y commerce que quand il est là. */
  etalDuJoueur?: boolean;
  /** L'or mis de côté pour ses commandes de l'ardoise (il ne se dépense qu'à la livraison : `ardoise.ts`). */
  reserve?: number;
  /** Le joueur y est à son poste (décidé, l'audit de déc. 2026 : il est un collègue des PNJ) : elle est ouverte. Ses heures : `geste.ts`. */
  joueurAuTravail?: boolean;
  /** Ce que sa caisse garde avant qu'on se paie (par défaut, `reserveBoutique` : de quoi racheter) ; ce que vaut une heure, au plus (le trésor). */
  garde?: number; parHeure?: number;
  /** Le coffre d'un camp (la bande y dépose ce qu'elle récolte et ce qu'elle prend ; elle ne vend rien sur place). */
  camp?: boolean;
}

const TOUT: IdObjet[] = ['buche', 'pierre', 'minerai', 'ble', 'poisson', 'mouton', 'laine', 'lin', 'herbes', 'farine', 'pain', 'plat_poisson', 'plat_mouton', 'pain_poisson', 'pain_mouton', 'potion', 'outil', 'outil_pierre', 'outil_fer', 'arme', 'besace', 'sac'];

export interface Economie {
  boutiques: Boutique[];
  /** Les coffres communs qui ne sont pas des boutiques (décidé, 24/12 : la paie marche comme dans une boutique — on compte ses heures, puis
   *  on prend sa part au coffre) : le trésor de chaque royaume (la garde, la cour, l'intendance) et le coffre de chaque camp (la bande). */
  coffres: Boutique[];
  tresors: Record<string, number>;
  /** Le prix du jour, par royaume et par objet (en œufs). */
  prix: Record<string, Partial<Record<IdObjet, number>>>;
  /** Le dernier jour et la dernière heure traités (pour les événements du jour). */
  heureVue: number;
  /** Ce qui s'est passé de marquant (les morts de faim, pour le diagnostic). */
  journal: string[];
  /** Les compteurs du diagnostic : ce qui a été récolté, fabriqué, mangé (remis à zéro par qui les lit). */
  stats: Record<string, number>;
  /** Ce qui manque à une boutique et que personne ne vend dans le royaume (ça devient une commande de l'ardoise, v0.6). */
  besoins: { boutique: Boutique; objet: IdObjet; petite?: boolean }[];
  /** Le marchand à une place de marché : il livre les commandes de l'ardoise et en prend (v0.8 ; branché par la société). Rend ce qu'il garde pour elles. */
  surCommerce?: (h: Habitant, marche: Boutique) => Set<IdObjet>;
  /** L'impôt est levé par la tournée de l'intendant : la société s'en charge. */
  tourneeImpot?: boolean;
  /** Les caisses hors des boutiques (les chantiers, v0.8) : leur or compte aussi. */
  annexes: Boutique[];
  /** Les royaumes où le capitaine recrute (une place de garde est annoncée) : les journaliers vont s'acheter une arme. */
  gardeRecrute: Set<string>;
  /** Les œufs pondus pour le joueur (le monde les lui donne). */
  ponteJoueur: number;
  /** Qui tient la poule (son id) : elle pond dans le trésor de son royaume (elle passe en héritage). */
  pouleChez: string;
  /** Ce que l'un pense de l'autre (la société le sait : v0.7) ; et ce qui se passe quand l'un donne à manger à l'autre. */
  avis?: (de: Habitant, sur: Habitant) => number;
  apresDon?: (qui: Habitant, a: Habitant) => void;
  /** Les royaumes en guerre (« a|b ») : on ne va plus commercer chez l'ennemi (décidé : C3). */
  ennemis?: Set<string>;
  /** Les dépôts : les tombes, les coffres des maisons. */
  depots: Depots;
  /** La maison d'un habitant, telle que la société la connaît (son stade, son propriétaire) : pour son coffre. */
  maisonDe?: (ref: string) => { stade: number; proprietaire: string | null } | null;
  /** Le joueur est-il là (à son étal) ? (branché par la société) */
  joueurIci?: (p: Pt) => boolean;
  /** Où sont les places de marché (là où les marchands posent leur étal), par royaume. */
  placesDeMarche: Partial<Record<Royaume, Pt>>;
}

/** Ce qu'un PNJ retient pour mener sa vie économique (sa fiche — sac, bourse, faim, épée — est dans `fiche.ts`). */
import { butDe, faireCourse, prevoirCourses, type Course } from './courses';
export { intentionDeCourse } from './courses';
export interface EtatEco {
  /** (La forme et la faim sont dans la fiche.) */
  outil: { palier: number; usure: number };
  /** Ceux que le roi paie : combien de fois de suite le trésor n'avait pas la moitié de leur dû. */
  impaye: number;
  /** Ce qu'il a gagné aujourd'hui (ventes, paie, sa part de la boutique) ; et ce qu'il gagne d'habitude, par jour (pour changer de métier). */
  gagne: number; revenu: number;
  /** Une course en cours (une mission : vendre, se ravitailler, acheter à manger, un outil). */
  course: Course | null;
  /** Déjà vendu sa récolte aujourd'hui ? (une fois par jour, ou quand le sac est plein) */
  venduLe: number; achatLe: number;
  /** Les boutiques où il est déjà allé vendre aujourd'hui. */
  venduChez: string[]; ravitailleLe: number; livreLe: number;
  livraisonPour: Boutique | null;
  /** Ce qu'il porte pour sa boutique (son camp), à vendre au marché ; ce qui n'est pas vendu y retourne. */
  livre?: { pour: string; objets: Partial<Record<IdObjet, number>> };
  courseDepuis: number;
  /** Le marchand retient ce qu'il a payé (pour ne revendre qu'avec bénéfice). */
  prixPaye: Partial<Record<IdObjet, number>>;
  /** Ce qui reste d'une récolte commencée (fractions). */
  enCours: number;
  /** La dernière heure où il a cherché quelqu'un à qui demander à manger. */
  demandeLe: number;
  /** L'or qu'il porte pour un coffre (par coffre : le trésor, sa boutique, l'armurerie, son camp) : il l'y dépose en y passant. */
  pour?: Record<string, number>;
}

export const ROYAUME_DE = (h: Habitant): Royaume => h.p.royaume as Royaume;
/** Peut-il aller dans cette boutique ? (pas chez l'ennemi, en guerre) */
export const permis = (eco: Economie, h: Habitant, b: Boutique): boolean => !eco.ennemis?.has(`${h.p.royaume}|${b.royaume}`);

export function creerEconomie(t: Terrain, habitants: Habitant[]): Economie {
  const boutiques: Boutique[] = [];
  const tresors: Record<string, number> = { plaines: 0, port: 0, montagnes: 0, hors: 0 };
  for (const c of COFFRES) if (c.id.startsWith('tresor_')) tresors[c.royaume] += c.oeufs;
  // Au comptoir, c'est la guilde qui paie son aubergiste (son coffre fait office de trésor).
  tresors.hors += COFFRES.find((c) => c.id === 'coffre_guilde')?.oeufs ?? 0;
  // Les boutiques des lieux de travail (moulins, herboristerie, tissage, outillerie, tavernes, auberge).
  for (const b of t.batiments) {
    const modele = b.ref && (MODELES[b.type] ?? (b.ref === 'outillerie_plaines' ? MODELES.atelier : undefined));
    if (!modele || !b.ref) continue;
    const roy = (b.carte === regionDu(COMPTOIR) ? COMPTOIR : b.carte) as Royaume;
    boutiques.push({ id: b.ref, nom: b.nom, royaume: roy, point: b.porte, stock: {}, caisse: 0, ...modele, marche: false, tenanciers: [], heures: {}, palier: PALIERS_LIEUX[b.ref] ?? 1, palierDepart: PALIERS_LIEUX[b.ref] ?? 1 });
  }
  // Les places de marché : chaque marchand y pose son étal (décidé après les tests de la V1) ; au comptoir, l'étal de l'auberge.
  const placesDeMarche: Partial<Record<Royaume, Pt>> = {};
  // Le puits marque la place du marché (décidé, déc. 2026) : les étals se posent juste à côté ; sans puits, au premier étal posé.
  for (const d of [...t.decors.filter((d) => d.type === 'puits'), ...t.decors.filter((d) => d.type === 'etal')]) {
    const roy = (d.carte === regionDu(COMPTOIR) ? COMPTOIR : d.carte) as Royaume;
    if (placesDeMarche[roy]) continue;
    placesDeMarche[roy] = d.type === 'puits' ? [d.x, d.y + 0.45] : [d.x, d.y + 0.35];
    if (roy === COMPTOIR) boutiques.push({ id: 'marche_hors', nom: "Le marché du comptoir", royaume: roy, point: placesDeMarche[roy]!, stock: {}, caisse: 0, achete: TOUT, vend: TOUT, recettes: [], marche: true, tenanciers: [], heures: {} });
  }
  // L'armurerie de chaque caserne : quelques épées au départ ; le capitaine la tient.
  const A = E.armurerie;
  for (const [r, ref] of Object.entries(CASERNES)) {
    const b = t.batiments.find((x) => x.ref === ref);
    if (b) boutiques.push({ id: `armurerie_${r}`, nom: `L'armurerie (${b.nom})`, royaume: r as Royaume, point: [b.x, b.y], stock: { arme: A.stock }, caisse: 0, achete: ['arme'], vend: [], recettes: [], marche: false, tenanciers: [], plafonds: { arme: A.stock }, armurerie: true });
  }
  const eco: Economie = { boutiques, tresors, prix: {}, heureVue: -1, journal: [], stats: {}, ponteJoueur: 0, besoins: [], annexes: [], gardeRecrute: new Set(), pouleChez: POULE.tenue_par, placesDeMarche, coffres: [], depots: nouveauxDepots() };
  // Les coffres communs : le trésor au fond du siège, celui d'une bande près du feu.
  for (const royaume of ROYAUMES_DE_LA_CARTE) {
    const b = t.batiments.find((x) => x.ref === siegeDe(royaume));
    if (b) eco.coffres.push({ id: idDuTresor(royaume), nom: `le trésor (${b.nom.replace(/ \(.*\)$/, '')})`, royaume, point: fondDe(b), stock: {}, caisse: 0, achete: [], vend: [], recettes: [], marche: false, tenanciers: [], heures: {}, garde: 0, parHeure: E.paie / E.heuresDeService });
  }
  for (const camp of CAMPS_DE_LA_CARTE) {
    const f = t.decors.find((d) => d.type === 'coffre' && d.carte === camp) ?? t.decors.find((d) => d.type === 'feu' && d.carte === camp);
    if (f) eco.coffres.push({ id: camp, nom: `le coffre de la bande (${nomDuCamp(camp)})`, royaume: COMPTOIR, point: [f.x, f.y], stock: {}, caisse: 0, achete: [], vend: [], recettes: [], marche: false, tenanciers: [], heures: {}, garde: 0, camp: true });
  }
  brancherLesTresors(eco);
  // Qui tient quoi (et chaque marchand de place, son étal).
  for (const h of habitants) rattacherA(eco, h);
  // L'argent de départ : chaque boutique prend la moitié de la bourse de ses tenanciers (l'étal d'un marchand, lui, est sa bourse).
  for (const b of boutiques) if (!b.proprio && !b.armurerie) for (const h of b.tenanciers) { const k = Math.floor(h.fiche.bourse / 2); h.fiche.bourse -= k; b.caisse += k; }
  // Un peu de stock au départ : de quoi manger les premiers jours, et quelques besaces et outils au marché.
  // (Le monde ne démarre pas à vide : des réserves dans chaque boutique, et la matière à transformer.)
  for (const b of boutiques) {
    for (const r of b.recettes) {
      if (OBJETS[r.sortie].sorte === 'nourriture' && r.sortie !== 'biere') b.stock[r.sortie] = r.plafond;
      for (const [id, k] of Object.entries(r.entrees)) b.stock[id as IdObjet] = Math.max(b.stock[id as IdObjet] ?? 0, Math.ceil((r.plafond * k!) / 2));
    }
    if (b.marche) {
      b.stock.besace = 2; b.stock.outil = 2; b.stock.arme = 1;
      const local: Partial<Record<Royaume, IdObjet>> = { plaines: 'pain', port: 'poisson', montagnes: 'mouton', hors: 'pain' };
      b.stock[local[b.royaume]!] = Math.ceil(stockNormal(b.royaume, local[b.royaume]!));
    }
  }
  calculerPrix(eco);
  return eco;
}

/** Le palier de chaque lieu de travail (pnj.json). */
const PALIERS_LIEUX: Record<string, number> = Object.fromEntries(LIEUX_DE_TRAVAIL.map((l) => [l.id, l.palier]));
/** La caserne de chaque royaume (son armurerie) : tirée de la carte (`caserneDe`). */
export const CASERNES: Record<string, string> = Object.fromEntries(ROYAUMES_DE_LA_CARTE.map((r) => [r, caserneDe(r) ?? '']));
/** Le coffre commun où quelqu'un prend sa part : le trésor de son royaume (s'il sert le roi), le coffre de sa bande. */
export const idDuTresor = (r: string): string => `tresor_${r}`;
const idDuCoffreDe = (p: { role: string; royaume: string; maison?: string; camp?: string | null }): string | undefined => (estBandit(p) ? p.camp ?? p.maison : payeParLeTresor(p) && aUnRoi(p.royaume) ? idDuTresor(p.royaume) : undefined);
export const coffreCommunDe = (eco: Economie, p: { role: string; royaume: string; maison?: string; camp?: string | null }): Boutique | undefined => { const id = idDuCoffreDe(p); return id ? eco.coffres.find((b) => b.id === id) : undefined; };
/** La caisse d'un trésor EST le trésor du royaume (`eco.tresors`). */
export function brancherLesTresors(eco: Economie): void {
  for (const b of eco.coffres) if (!b.camp) Object.defineProperty(b, 'caisse', { get: () => eco.tresors[b.royaume] ?? 0, set: (v: number) => { eco.tresors[b.royaume] = v; }, enumerable: true, configurable: true });
}
/** Ce que coûte la paie du roi (ceux qui prennent leur part au trésor ; `plus` : combien d'autres) jusqu'au lendemain de la prochaine tournée de l'impôt. */
export function paieJusquALImpot(eco: Economie, r: string, jour: number, plus = 0): number {
  const N = REGLAGES.agenda.impot.tousLes!, jours = (N - (jour % N)) % N + 1;
  return ((eco.coffres.find((b) => b.id === idDuTresor(r))?.tenanciers.filter((h) => !h.fiche.mort).length ?? 0) + plus) * E.paie * jours;
}
export const armurerieDe = (eco: Economie, r: string): Boutique | undefined => eco.boutiques.find((b) => b.armurerie && b.royaume === r);
/** Les places où un marchand pose son étal. */
/** Un marchand de place (pas un marchand libre, qui fait « les chemins ») a son étal sur la place du marché de son royaume. */
const etalDansSonRoyaume = (travail: string | null, royaume: string): Royaume | undefined => (travail && travail !== 'les chemins' ? royaume : undefined);
function rattacherA(eco: Economie, h: Habitant): void {
  for (const b of [...eco.boutiques, ...eco.coffres]) { const i = b.tenanciers.indexOf(h); if (i >= 0) b.tenanciers.splice(i, 1); }
  if (!h.fiche.mort) coffreCommunDe(eco, h.p)?.tenanciers.push(h);
  const w = h.p.travail ?? '';
  // Le marchand d'une place a son étal (il l'emporte s'il change de place) ; s'il n'est plus marchand de place, il le replie.
  const etal = eco.boutiques.find((b) => b.proprio === h), r = h.p.role === 'marchand' && !h.fiche.mort ? etalDansSonRoyaume(w, h.p.royaume) : undefined;
  if (r && eco.placesDeMarche[r]) {
    if (etal) { etal.royaume = r; etal.point = pointDEtal(eco, r, etal); etal.nom = `L'étal de ${h.p.prenom}`; etal.tenanciers = [h]; }
    else ouvrirEtal(eco, h, r);
  } else if (etal) replierEtal(eco, etal);
  // (Un mort ne tient plus rien : on recalcule d'après ce qu'il est, pas au cas par cas.)
  // Le capitaine tient l'armurerie de sa caserne.
  if (!h.fiche.mort && estCapitaine(h.p)) armurerieDe(eco, h.p.royaume)?.tenanciers.push(h);
  if (!h.fiche.mort) for (const id of [w, w === taverneDe(COMPTOIR) ? 'marche_hors' : undefined]) { const b = eco.boutiques.find((x) => x.id === id && !x.proprio); if (b) b.tenanciers.push(h); }
  for (const b of [...eco.boutiques, ...eco.coffres]) if (b.heures && !b.tenanciers.includes(h)) delete b.heures[h.p.id];
}
/** Quelqu'un change de place, ou meurt : il tient la boutique de sa (nouvelle) place, et plus les autres. */
export const rattacher = (eco: Economie, h: Habitant): void => rattacherA(eco, h);

/** L'étal d'un marchand : sa caisse EST sa bourse (il paie et encaisse avec ses œufs d'or). */
function ouvrirEtal(eco: Economie, h: Habitant, r: Royaume): Boutique {
  const b: Boutique = { id: `etal_${h.p.id}`, nom: `L'étal de ${h.p.prenom}`, royaume: r, point: [0, 0], stock: {}, caisse: 0, achete: TOUT, vend: TOUT, recettes: [], marche: true, tenanciers: [h], proprio: h };
  Object.defineProperty(b, 'caisse', { get: () => h.fiche.bourse, set: (v: number) => { h.fiche.bourse = v; }, enumerable: true });
  b.point = pointDEtal(eco, r, b);
  eco.boutiques.push(b);
  return b;
}
/** Plusieurs marchands sur une place : leurs étals côte à côte. */
function pointDEtal(eco: Economie, r: Royaume, b: Boutique): Pt {
  const p = eco.placesDeMarche[r]!, voisins = eco.boutiques.filter((x) => x.proprio && x !== b && x.royaume === r).length;
  return [p[0] + voisins * 0.9 * (voisins % 2 ? 1 : -1), p[1]];
}
/** Le marchand replie son étal (il quitte la place, ou meurt) : sa marchandise va dans son sac (ce qui n'y tient pas est perdu). */
export function replierEtal(eco: Economie, b: Boutique): void {
  const i = eco.boutiques.indexOf(b);
  if (i >= 0) eco.boutiques.splice(i, 1);
  for (const [id, n] of Object.entries(b.stock) as [IdObjet, number][]) if (n > 0) { const k = ajouter(b.proprio!.fiche.sac, id, Math.min(n, place(b.proprio!.fiche.sac, id))); compte(eco, 'perdu en repliant un étal', n - k); }
  b.stock = {};
}
/** L'étal d'un marchand, s'il en a un. */
export const etalDe = (eco: Economie, h: Habitant): Boutique | undefined => eco.boutiques.find((b) => b.proprio === h);

/** L'état économique de départ d'un habitant (son sac, ses œufs, son outil). */
export function etatDeDepart(role: string, oeufs: number, outil: number, sansRien = false, traits: string[] = []): { eco: EtatEco; fiche: Fiche } {
  const sac = nouveauSac(role === 'marchand' ? 'sac_marchand' : RECOLTE[role] || role === 'bandit' || role === 'herboriste' ? 'besace' : 'poches');
  // Chacun commence avec quelques repas en poche (le temps que l'économie se mette en route).
  if (!sansRien) ajouter(sac, 'pain', E.depart.repasEnPoche);
  return { fiche: nouvelleFiche(sac, oeufs, E.dureeArme, traits), eco: {
    outil: { palier: outil, usure: E.dureeOutil[outil] ?? 0 }, impaye: 0, gagne: 0, revenu: E.journee,
    course: null, venduLe: -1, venduChez: [], achatLe: -1, ravitailleLe: -1, livreLe: -1, livraisonPour: null, courseDepuis: 0, prixPaye: {}, enCours: 0, demandeLe: -1,
  } };
}

// ─── Les prix du jour (le jeu connaît les quantités et fixe les prix) ───
function calculerPrix(eco: Economie): void {
  for (const r of ROYAUMES) {
    const p: Partial<Record<IdObjet, number>> = {};
    for (const id of TOUT) {
      let stock = 0;
      for (const b of eco.boutiques) if (b.royaume === r && !b.armurerie) stock += b.stock[id] ?? 0;
      const normal = stockNormal(r, id);
      const f = Math.min(E.prixMax, Math.max(E.prixMin, (normal + 5) / (stock + 5)));
      p[id] = (PRIX_BASE[id] ?? 0) * f;
    }
    eco.prix[r] = p;
  }
}
/** La valeur du jour (pas encore arrondie) ; les prix, eux, sont toujours des œufs entiers (décidé : un œuf ne se coupe pas). */
const prixDe = (eco: Economie, r: Royaume, id: IdObjet): number => eco.prix[r]?.[id] ?? PRIX_BASE[id] ?? 0;
/** Ce que paie une boutique du royaume (au moins un œuf). */
const achatDans = (eco: Economie, r: Royaume, id: IdObjet): number => Math.max(1, Math.round(prixDe(eco, r, id) * E.margeAchat));
/** Ce que demande une boutique du royaume (toujours plus que ce qu'elle paie). */
export const venteDans = (eco: Economie, r: Royaume, id: IdObjet): number => Math.max(achatDans(eco, r, id) + 1, Math.round(prixDe(eco, r, id) * E.margeVente));
export const prixAchat = (eco: Economie, b: Boutique, id: IdObjet): number => achatDans(eco, b.royaume, id);
export const prixVente = (eco: Economie, b: Boutique, id: IdObjet): number => venteDans(eco, b.royaume, id);

/** Vendre à une boutique (elle paie avec sa caisse, tant qu'elle peut). Rend combien ont été vendus. */
/** Combien une boutique peut encore en acheter : selon son argent, et selon ce dont elle a besoin (la même règle pour le joueur et les PNJ ;
 *  l'écran s'en sert pour dire pourquoi elle n'achète pas). */
export function capaciteDAchat(eco: Economie, b: Boutique, id: IdObjet): { prix: number; argent: number; besoin: number } {
  const prix = prixAchat(eco, b, id);
  // Une boutique n'achète que ce dont elle a besoin (de quoi remplir ses recettes) ; le marché, tant qu'il a de la place.
  const plafond = b.marche ? E.stockMaxMarche : besoinDe(b, id);
  // Le marchand achète avec sa bourse, en gardant de quoi manger aujourd'hui.
  const dispo = b.proprio || b.etalDuJoueur ? Math.max(0, b.caisse - E.journee) : b.caisse;
  return { prix, argent: prix > 0 ? Math.floor(dispo / prix + 1e-9) : 0, besoin: Math.max(0, plafond - (b.stock[id] ?? 0)) };
}

export function vendreA(eco: Economie, b: Boutique, sac: Sac, bourse: { bourse: number }, id: IdObjet, n: number, gains?: { gagne: number }): number {
  if (b.etalDuJoueur && !eco.joueurIci?.(b.point)) return 0;
  const { prix, argent, besoin } = capaciteDAchat(eco, b, id);
  const k = Math.min(n, compter(sac, id), argent, besoin);
  if (k <= 0) return 0;
  retirer(sac, id, k); b.stock[id] = (b.stock[id] ?? 0) + k;
  b.caisse -= k * prix; bourse.bourse += k * prix;
  if (gains) gains.gagne += k * prix;
  return k;
}
/** Ce dont une boutique a besoin d'une chose : de quoi faire ses recettes jusqu'à leur plafond ; ce qu'elle revend, un peu. */
export function besoinDe(b: Boutique, id: IdObjet): number {
  if (b.plafonds?.[id] !== undefined) return b.plafonds[id]!;
  const n = b.recettes.reduce((s, r) => s + (r.entrees[id] ?? 0) * r.plafond, 0);
  return n > 0 ? n : E.besoinBoutique;
}
/** Acheter à une boutique. Rend combien ont été achetés. */
export function acheterA(eco: Economie, b: Boutique, sac: Sac, bourse: { bourse: number }, id: IdObjet, n: number): number {
  if (b.etalDuJoueur && !eco.joueurIci?.(b.point)) return 0;
  const prix = prixVente(eco, b, id);
  const k = Math.min(n, b.stock[id] ?? 0, place(sac, id), prix > 0 ? Math.floor(bourse.bourse / prix + 1e-9) : n);
  if (k <= 0) return 0;
  b.stock[id]! -= k; ajouter(sac, id, k);
  bourse.bourse -= k * prix; b.caisse += k * prix;
  return k;
}

/** Une heure de travail à une boutique (`presents` : la somme de ce que vaut chacun ; la même règle pour les PNJ et le joueur). */
export function transformer(eco: Economie, b: Boutique, presents: number): void {
  for (let k = 0; k < Math.round(presents * REGLAGES.economie.transformation * (b.palier ?? 1) / (b.palierDepart ?? 1)); k++) {
    const r = b.recettes.find((r) => (b.stock[r.sortie] ?? 0) < r.plafond && Object.entries(r.entrees).every(([id, n]) => (b.stock[id as IdObjet] ?? 0) >= n!));
    if (!r) break;
    for (const [id, n] of Object.entries(r.entrees)) b.stock[id as IdObjet]! -= n!;
    b.stock[r.sortie] = (b.stock[r.sortie] ?? 0) + 1;
    compte(eco, `fabriqué ${r.sortie} ${b.royaume}`, 1);
  }
}
/** Les heures de tous ceux qui travaillent à une boutique sans patron (le joueur compris), pas encore payées. */
export const partsDe = (b: Boutique): number => b.tenanciers.reduce((s, x) => s + (b.heures?.[x.p.id] ?? 0), 0) + (b.heures?.joueur ?? 0);
/** La part de la caisse qui revient à quelqu'un pour ses heures (la boutique garde de quoi racheter). */
export function partDe(b: Boutique, qui: string): number {
  const total = partsDe(b), mes = b.heures?.[qui] ?? 0;
  if (!mes) return 0; // (sans plafond à l'heure, « infini × 0 » rendait NaN : trouvé le 24/12)
  const part = total > 0 ? (Math.max(0, b.caisse - (b.garde ?? E.reserveBoutique)) * mes) / total : 0;
  return Math.floor(Math.min(part, (b.parHeure ?? Infinity) * mes) + 1e-6);
}
/** Prendre sa part (une seule façon : un tenancier, un garde, un noble, un bandit, le joueur) : ses heures sont payées. Rend ce qu'on touche. */
export function prendreSaPart(b: Boutique, qui: string, f: { bourse: number }): number {
  const k = partDe(b, qui);
  if (b.heures) delete b.heures[qui];
  b.caisse -= k; f.bourse += k;
  return k;
}
/** Ses heures comptent-elles pour son coffre commun, là, maintenant ? À son poste, en tournée, à la cour, ou en mission (décidé, 24/12 :
 *  une embuscade compte comme la cueillette de l'herboriste), pendant la journée de travail, hors du repas de midi. */
export const heureDeService = (heure: number): boolean => dans(REGLAGES.plages.service, heure) && !dans(REGLAGES.plages.midi, heure);
const enService = (h: Habitant): boolean => {
  const s = h.fiche.mort ? undefined : enCours(h);
  return !!s && (DEVOIRS.has(s) || s === 'tournee' || ((AU_TRAVAIL.has(s) || s === 'siege') && !h.chemin.length));
};
/** L'or qu'on porte pour un coffre : on le note ; on l'y dépose en y passant (`deposerLOr`). */
export function porterPour(h: Habitant, coffre: string, n: number): void { if (n > 0) (h.eco.pour ??= {})[coffre] = (h.eco.pour[coffre] ?? 0) + n; }
/** Ce qui est à soi dans sa bourse, sans l'or qu'on porte pour un coffre (l'intendant ne paie pas l'impôt sur l'impôt). */
export const aSoi = (h: Habitant): number => Math.max(0, h.fiche.bourse - Object.values(h.eco.pour ?? {}).reduce((a, n) => a + n, 0));
/** Déposer au coffre commun ce qu'on a en trop (la bande : sa récolte, son butin ; décidé, 24/12). */
export function deposerEnTrop(b: Boutique, h: Habitant): void {
  if (b.camp) for (const [id, n] of enTropSur(h)) b.stock[id] = (b.stock[id] ?? 0) + retirer(h.fiche.sac, id, n);
}
export const ouverte = (b: Boutique): boolean => !!b.joueurAuTravail || b.tenanciers.some((h) => !h.fiche.mort && AU_TRAVAIL.has(enCours(h)!) && !h.chemin.length);
export const dist = (h: Habitant, p: Pt) => Math.hypot(h.x - p[0], h.y - p[1]);
/** Le marchand itinérant, à chaque place : il vend tout, et achète ce qui vaut plus cher ailleurs (omniscient, décidé). */
export function commercer(eco: Economie, h: Habitant): void {
  const e = h.eco, r = (h.travail?.points ?? []).length ? quelMarche(eco, h) : null;
  if (!r) return;
  // Les commandes de l'ardoise d'abord (décidé : les marchands remplissent les commandes et relient les ardoises).
  const garde = eco.surCommerce?.(h, r) ?? new Set<IdObjet>();
  for (const c of [...h.fiche.sac.cases]) {
    if (!c || c.id === 'pain' || garde.has(c.id)) continue;
    const paye = e.prixPaye[c.id] ?? 0;
    // Il ne revend qu'avec un bénéfice… sauf s'il n'a plus de quoi manger (alors il vend à perte).
    const besoin = h.fiche.bourse < E.journee && repasDansLeSac(h.fiche.sac) < E.reserveRepas + (aLeTrait(h.fiche.traits, 'a connu la faim') ? REGLAGES.traits.reserveFaim : 0);
    if (besoin || prixAchat(eco, r, c.id) >= paye * (1 + E.margeMarchand / 2)) vendreA(eco, r, h.fiche.sac, h.fiche, c.id, c.n, e);
  }
  const budget = { bourse: Math.floor(Math.max(0, h.fiche.bourse - E.journee * 3) * 0.5) };
  h.fiche.bourse -= budget.bourse;
  const gains = TOUT.filter((id) => (r.stock[id] ?? 0) > 0).map((id) => {
    const ailleurs = Math.max(...ROYAUMES.filter((x) => x !== r.royaume).map((x) => achatDans(eco, x, id)));
    return { id, gain: ailleurs - prixVente(eco, r, id) };
  }).filter((g) => g.gain > E.margeMarchand * prixVente(eco, r, g.id)).sort((a, b) => b.gain / prixVente(eco, r, b.id) - a.gain / prixVente(eco, r, a.id));
  for (const g of gains.slice(0, 3)) if (acheterA(eco, r, h.fiche.sac, budget, g.id, Math.min(60, placeEnGardantUneCase(h.fiche.sac, g.id)))) e.prixPaye[g.id] = prixVente(eco, r, g.id);
  h.fiche.bourse += budget.bourse;
  // Et de quoi manger pour la route.
  for (const id of ['pain', 'plat_poisson', 'plat_mouton', 'mouton', 'poisson'] as IdObjet[]) if (repasDansLeSac(h.fiche.sac) < E.achatRepas) acheterA(eco, r, h.fiche.sac, h.fiche, id, E.achatRepas);
}
/** Le marchand libre (décidé, déc. 2026 : pas de tournée écrite) choisit son prochain marché par les prix : là où ce qu'il porte se vend le mieux,
 *  ou là où il trouvera de quoi revendre plus cher ailleurs, rapporté au temps de trajet ; il doit pouvoir rentrer chez lui le soir
 *  (`duree` : en heures de jeu ; `heure` : l'heure qu'il est). Rien de mieux : son marché à lui (ou rester). */
export function prochainMarche(eco: Economie, h: Habitant, duree: (a: Pt, b: Pt) => number, heure: number): Boutique | null {
  const marches = eco.boutiques.filter((b) => b.marche), ici = quelMarche(eco, h);
  const chezLui = marches.find((b) => b.royaume === h.p.royaume) ?? null;
  if (!ici || !chezLui) return chezLui;
  const enGuerre = (r: string) => !!eco.ennemis?.has(`${h.p.royaume}|${r}`) || !!eco.ennemis?.has(`${r}|${h.p.royaume}`);
  let best: Boutique | null = null, bs = 0;
  for (const M of marches) {
    // (Plusieurs étals sur une place : c'est le même marché ; on va dans un autre royaume.)
    if (M.royaume === ici.royaume || enGuerre(M.royaume)) continue;
    const t1 = duree(ici.point, M.point), t2 = duree(M.point, chezLui.point);
    if (heure + t1 + 1 + t2 > REGLAGES.economie.marchandRentre) continue;
    let vente = 0;
    for (const c of h.fiche.sac.cases) if (c && OBJETS[c.id].sorte !== 'nourriture') vente += prixAchat(eco, M, c.id) * c.n;
    let achat = 0;
    for (const id of TOUT) {
      const stock = M.stock[id] ?? 0; if (!stock) continue;
      const ailleurs = Math.max(...marches.filter((x) => x.royaume !== M.royaume).map((x) => prixAchat(eco, x, id)));
      achat = Math.max(achat, (ailleurs - prixVente(eco, M, id)) * Math.min(stock, 20));
    }
    const score = (vente + achat) / (t1 + 0.5);
    if (score > bs) { bs = score; best = M; }
  }
  return best ?? (ici.royaume !== chezLui.royaume ? chezLui : null);
}
function quelMarche(eco: Economie, h: Habitant): Boutique | null {
  let best: Boutique | null = null, d = 1.2;
  for (const b of eco.boutiques) if (b.marche) { const dd = dist(h, b.point); if (dd < d) { d = dd; best = b; } }
  return best;
}

/** La vie économique de chacun, à chaque pas (manger, récolter, faire ses courses) ; et chaque heure, la vie des boutiques. */
export function vieEconomique(eco: Economie, habitants: Habitant[], horloge: Horloge, dt: number): void {
  const { jour, heure } = lireHeure(horloge);
  const jourDt = dt / REGLAGES.dureeJournee;
  for (const h of habitants) {
    const e = h.eco;
    if (h.fiche.mort) continue;
    // La faim. Les bandits ne souffrent pas de la faim (décidé) : ils mangent, mais ne descendent jamais sous un plancher.
    {
      avoirFaim(h.fiche, jourDt, estBandit(h.p) ? E.plancherBandits : 0);
      if (h.fiche.faim < E.mangerSous) { const id = manger(h.fiche); if (id) compte(eco, `mangé ${id} ${h.p.royaume}`, 1); else mangerALaBoutique(eco, h); }
      if (souffrirDeLaFaim(h.fiche, jourDt)) { e.course = null; eco.journal.push(`jour ${jour} : ${h.p.prenom} ${h.p.nom} est mort de faim (${h.p.role}, ${h.p.royaume})`); continue; }
    }
    // Récolter, au travail (son travail dehors, la cueillette, ramasser pour une commande ; pas au chantier ni à l'établi).
    const so = h.intention?.sorte;
    const auTravail = !h.chemin.length && !e.course && !!so && RECOLTER.has(so);
    const recolte = h.vie.commande && so === 'ramasse' ? [h.vie.commande.objet] : recolteDe(h);
    if (auTravail && recolte) {
      const pal = h.p.role === 'journalier' || so === 'ramasse' ? 0 : e.outil.palier;
      const heures = dt / (REGLAGES.dureeJournee / 24);
      for (const id of recolte) {
        // La même règle que pour le joueur : le geste du métier × l'outil × les traits × la forme.
        e.enCours += recolteParHeure(estBandit(h.p) ? h.p.maison : so === 'cueille' ? 'herboriste' : h.p.role, id, pal, h.fiche.traits, h.p.role, h.fiche.forme * effetFatigue(h.fiche)) * heures;
        const n = Math.floor(e.enCours);
        if (n > 0) { e.enCours -= n; compte(eco, `récolté ${id}`, ajouter(h.fiche.sac, id, Math.min(n, placeEnGardantUneCase(h.fiche.sac, id)))); }
      }
      if (pal > 0 && h.p.role !== 'journalier') { e.outil.usure -= heures; if (e.outil.usure <= 0) e.outil = { palier: 0, usure: 0 }; }
      // La pratique : à force de travailler, on devient habile.
      if (!estBandit(h.p) && so !== 'ramasse') pratiquer(h.fiche.traits, h.fiche.pratique, h.p.role, heures);
    }
    // L'herboriste revient de sa tournée : il dépose sa cueillette dans sa boutique.
    if (h.p.role === 'herboriste' && (so === 'comptoir' || so === 'etabli')) {
      const b = eco.boutiques.find((x) => x.id === h.p.travail);
      if (b) for (const id of ['herbes', 'lin'] as IdObjet[]) { const n = retirer(h.fiche.sac, id, Math.min(compter(h.fiche.sac, id), Math.max(0, besoinDe(b, id) - (b.stock[id] ?? 0)))); if (n) b.stock[id] = (b.stock[id] ?? 0) + n; }
    }
    // Une course ne dure pas la nuit, ni plus de quelques heures : sinon on l'abandonne (et on rentre).
    const hp = (heure + decalageDe(h) + 24) % 24;
    // (Pour manger, quand on a faim, on va jusqu'au bout : la boutique peut être dans un autre royaume.)
    const maxCourse = e.course?.but === 'acheter' && h.fiche.faim < E.urgence ? E.dureeMaxCourseFaim : E.dureeMaxCourse;
    if (e.course && (hp >= E.finDesCourses || hp < 6 || horloge.t - e.courseDepuis > maxCourse * REGLAGES.dureeJournee / 24)) e.course = null;
    const avant = e.course;
    prevoirCourses(eco, h, hp, jour, habitants, horloge.t);
    if (e.course && e.course !== avant) e.courseDepuis = horloge.t;
    // Celui à qui l'on va demander à manger : sa marche le suit ; s'il meurt, on renonce.
    if (e.course?.qui?.fiche.mort) e.course = null;
    if (e.course && (e.course.qui ? dist(h, [e.course.qui.x, e.course.qui.y]) < REGLAGES.portees.mainPropre : !h.chemin.length && !h.aCalculer && dist(h, butDe(e.course)) < 0.6) && h.intention?.sorte === 'course') faireCourse(eco, h, jour);
  }
  // Chaque heure : les boutiques transforment, paient leurs tenanciers ; et les événements du jour.
  const heureAbs = Math.floor(horloge.t / (REGLAGES.dureeJournee / 24));
  if (heureAbs === eco.heureVue) return;
  eco.heureVue = heureAbs;
  // Les rendez-vous du jour (l'agenda : REGLAGES.agenda).
  const h24 = heureAbs % 24, jourAbs = Math.floor(heureAbs / 24) + 1, A = REGLAGES.agenda, ici = (r: { heure: number }) => cEst(r, h24, jourAbs);
  for (const b of eco.boutiques) {
    const la = b.tenanciers.filter((h) => !h.fiche.mort && dist(h, b.point) < REGLAGES.portees.surPlace && AU_TRAVAIL.has(enCours(h)!));
    // Une boutique sans patron (décidé) : on compte les heures de chacun (à la boutique, ou à cueillir pour elle).
    if (b.heures) for (const h of b.tenanciers) if (la.includes(h) || (!h.fiche.mort && h.intention?.sorte === 'cueille' && !h.chemin.length)) b.heures[h.p.id] = (b.heures[h.p.id] ?? 0) + 1;
    // Chacun transforme selon ses traits (habile, travailleur…), et y gagne de la pratique.
    const presents = la.reduce((s, h) => s + facteurTravail(h.fiche.traits, h.p.role), 0);
    for (const h of la) pratiquer(h.fiche.traits, h.fiche.pratique, h.p.role, 1);
    transformer(eco, b, presents);
    // En fin de journée, chacun de ceux qui sont là se paie dans la caisse, selon ses heures (décidé : la boutique garde de quoi racheter ;
    // celui qui n'est pas là sera payé quand il y repassera : ses heures l'attendent).
    if (b.heures) for (const h of la) {
      const fin = (h.p.role === 'tavernier' ? 23 : REGLAGES.journee.finTravail) - 1;
      if ((h24 + decalageDe(h) + 24) % 24 < fin || !b.heures[h.p.id]) continue;
      h.eco.gagne += prendreSaPart(b, h.p.id, h.fiche);
    }
  }
  // Les coffres communs (le trésor, les camps) : les heures de chacun (sa part, on va la prendre soi-même : `courses.ts`).
  for (const b of eco.coffres) for (const h of b.tenanciers) if (enService(h) && heureDeService((h24 + decalageDe(h) + 24) % 24)) b.heures![h.p.id] = (b.heures![h.p.id] ?? 0) + 1;
  // Chez soi : on range dans le coffre de la maison ce qui ne sert pas ; à court d'argent, on y reprend de quoi vendre (décidé).
  for (const h of habitants) {
    if (h.fiche.mort || !h.p.maison.startsWith('maison_') || dist(h, h.couchage) > 1.2 || h.fiche.prisonnier) continue;
    const m = eco.maisonDe?.(h.p.maison);
    if (!m) continue;
    const coffre = coffreDe(eco.depots, h.p.maison, m.stade, h.couchage, m.proprietaire);
    const recolte = recolteDe(h);
    const trop = new Set(enTropSur(h).map(([id]) => id));
    const inutile = (id: IdObjet) => trop.has(id) && id !== 'arme' && OBJETS[id].sorte !== 'nourriture' && !recolte.includes(id) && h.p.role !== 'marchand';
    if (h.fiche.bourse < E.journee) prendre(eco.depots, coffre, h.fiche.sac, h.fiche, true, (id) => OBJETS[id].sorte !== 'nourriture');
    else ranger(coffre, h.fiche.sac, inutile);
  }
  if (h24 % 3 === 0) calculerPrix(eco);
  // À minuit : ce qu'on gagne d'habitude (une moyenne qui suit les derniers jours).
  if (ici(A.revenus)) for (const h of habitants) { h.eco.revenu = Math.round(h.eco.revenu * 0.8 + h.eco.gagne * 0.2); h.eco.gagne = 0; }
  // Le soir, à la taverne, on boit une bière (c'est ce qui fait vivre la taverne, avec les chambres, v0.6).
  if (ici(A.biere)) for (const h of habitants) {
    // L'économe ne boit pas sa paie.
    if (h.fiche.mort || h.intention?.sorte !== 'soir' || aLeTrait(h.fiche.traits, 'économe')) continue;
    const t = eco.boutiques.find((b) => !b.marche && b.vend.includes('biere') && dist(h, b.point) < REGLAGES.portees.surPlace && !b.tenanciers.includes(h));
    if (t && acheterA(eco, t, h.fiche.sac, h.fiche, 'biere', 1)) { retirer(h.fiche.sac, 'biere', 1); h.fiche.faim = Math.min(100, h.fiche.faim + OBJETS.biere.nourrit!); }
  }
  // La poule pond chaque matin, dans le trésor du royaume qui la tient (décidé ; combien : un réglage, avec les œufs du départ c'est ce qui équilibre l'économie).
  if (ici(A.ponte)) {
    // Personne ne la tient (« royaume:… ») : elle pond au trésor de ce royaume.
    // V1 : elle pond chez qui la tient (décidé) : un roi, au trésor ; le joueur, dans sa bourse ; les autres, dans leur bourse.
    // (Après les tests de la V2, décidé : elle pond chez qui la tient ; le roi met les œufs de côté pour le trésor et les y dépose dès qu'il peut.)
    if (eco.pouleChez.startsWith('royaume:')) eco.tresors[eco.pouleChez.slice(8)] += E.ponte;
    else if (eco.pouleChez === 'joueur') eco.ponteJoueur += E.ponte;
    else if (eco.pouleChez.startsWith('depot:')) { const d = eco.depots.liste.find((x) => `depot:${x.n}` === eco.pouleChez); if (d) d.bourse += E.ponte; }
    else {
      const qui = habitants.find((h) => h.p.id === eco.pouleChez);
      if (qui) { qui.fiche.bourse += E.ponte; if (estRoi(qui.p) && aUnRoi(qui.p.royaume)) porterPour(qui, idDuTresor(qui.p.royaume), E.ponte); }
    }
  }
  // L'impôt, en fin de semaine (décidé : on donne ce qu'on a). Chez les gens, c'est la tournée de l'intendant (dans la société) ;
  // sans la société (le test de l'économie seule), il est prélevé ici d'un coup.
  if (ici(A.impotSansIntendant)) {
    const taux: Record<string, number> = {};
    for (const r of ROYAUMES) taux[r] = eco.tresors[r] >= E.tresorSansImpot ? 0 : tauxImpot(habitants, r);
    for (const h of habitants) {
      if (h.fiche.mort) continue;
      if (eco.tourneeImpot && aUnRoi(h.p.royaume)) continue;
      // Au comptoir, pas d'impôt (la cotisation de la guilde viendra avec la guilde).
      if (!aUnRoi(h.p.royaume)) continue;
      const k = impotSur(h.fiche.bourse, taux[h.p.royaume]); h.fiche.bourse -= k; eco.tresors[h.p.royaume] += k;
    }
    for (const b of eco.boutiques) if (!b.marche && aUnRoi(b.royaume)) { const k = Math.floor(Math.max(0, b.caisse - E.reserveBoutique) * taux[b.royaume]); b.caisse -= k; eco.tresors[b.royaume] += k; }
  }
}

/** L'impôt d'une bourse (décidé : on donne ce qu'on a ; le pauvre ne paie rien, le riche paie une part de ce qu'il a en plus). */
export const impotSur = (bourse: number, taux: number): number => Math.floor(Math.max(0, bourse - E.franchise) * taux);
/** Le taux de l'impôt d'un royaume (décidé : il baisse si le peuple est pauvre, monte s'il est riche). */
export function tauxImpot(habitants: Habitant[], r: string): number {
  const gens = habitants.filter((h) => !h.fiche.mort && h.p.royaume === r);
  const moyenne = gens.reduce((a, h) => a + h.fiche.bourse, 0) / Math.max(1, gens.length);
  return Math.min(E.impotMax, E.impot * Math.max(0.5, moyenne / E.bourseNormale));
}

export const compte = (eco: Economie, k: string, n: number) => { eco.stats[k] = (eco.stats[k] ?? 0) + n; };

/** Sans rien dans son sac : le cuisinier (le tavernier, le bandit) mange ce qu'il y a dans sa boutique (au camp), s'il y est (elle est à ceux qui y travaillent). */
export function mangerALaBoutique(eco: Economie, h: Habitant): void {
  for (const b of [...eco.boutiques, ...eco.coffres]) {
    if (!b.tenanciers.includes(h) || b.proprio || dist(h, b.point) > 1.5) continue;
    const id = (b.camp ? (Object.keys(b.stock) as IdObjet[]) : b.vend).filter((x) => OBJETS[x].nourrit && x !== 'biere' && (b.stock[x] ?? 0) > 0).sort((x, y) => OBJETS[y].nourrit! - OBJETS[x].nourrit!)[0];
    if (id) { b.stock[id]! -= 1; h.fiche.faim = Math.min(100, h.fiche.faim + OBJETS[id].nourrit!); return; }
  }
}

/** Manger le meilleur repas du sac. */
export function manger(f: { sac: Sac; faim: number }): IdObjet | null {
  const id = meilleurRepas(f.sac);
  if (!id) return null;
  retirer(f.sac, id, 1);
  f.faim = Math.min(100, f.faim + OBJETS[id].nourrit!);
  return id;
}


/** Où est l'or (le diagnostic, décidé) : trésors, boutiques, bourses par royaume. */
export function ouEstLOr(eco: Economie, habitants: Habitant[]): Record<string, number> {
  const r: Record<string, number> = {};
  for (const k of ROYAUMES) {
    r[`trésor ${k}`] = eco.tresors[k];
    r[`boutiques ${k}`] = eco.boutiques.filter((b) => b.royaume === k && !b.proprio).reduce((a, b) => a + b.caisse + (b.reserve ?? 0), 0);
    r[`bourses ${k}`] = habitants.filter((h) => h.p.royaume === k && !estBandit(h.p)).reduce((a, h) => a + h.fiche.bourse, 0);
  }
  r['bandits'] = habitants.filter((h) => estBandit(h.p)).reduce((a, h) => a + h.fiche.bourse, 0) + eco.coffres.filter((b) => b.camp).reduce((a, b) => a + b.caisse, 0);
  r['chantiers'] = eco.annexes.reduce((a, b) => a + b.caisse + (b.reserve ?? 0), 0) + habitants.reduce((a, h) => a + (h.vie.chantier?.porte ?? 0), 0);
  r['dépôts'] = eco.depots.liste.reduce((a, d) => a + d.bourse, 0);
  return r;
}

/** Un coup porté avec une épée l'use ; cassée, elle disparaît (s'il en a une autre, il la prend). Rend vrai si elle vient de casser. */
export function userEpee(e: { sac: Sac; arme: number }): boolean {
  if (compter(e.sac, 'arme') === 0) return false;
  if (--e.arme > 0) return false;
  retirer(e.sac, 'arme', 1); e.arme = E.dureeArme;
  return true;
}

/** L'étal du joueur marchand (décidé : comme les marchands, il a son étal) : il s'ouvre quand il a une place de marchand sur une place
 *  de marché, se replie sinon (sa marchandise revient dans son sac ; ce qui n'y tient pas reste… perdu, comme pour les PNJ). On le recalcule
 *  d'après son état (une règle, pas des cas). */
export function etalDuJoueur(eco: Economie, j: { fiche: { bourse: number; sac: Sac }; place: { place: { role: string; travail: string | null; royaume: string } } | null }): void {
  const r = j.place?.place.role === 'marchand' ? etalDansSonRoyaume(j.place.place.travail, j.place.place.royaume) : undefined;
  const b = eco.boutiques.find((x) => x.etalDuJoueur);
  if (r && eco.placesDeMarche[r]) {
    if (b) { b.royaume = r; return; }
    const e: Boutique = { id: 'etal_joueur', nom: 'Ton étal', royaume: r, point: [0, 0], stock: {}, caisse: 0, achete: TOUT, vend: TOUT, recettes: [], marche: true, tenanciers: [], etalDuJoueur: true };
    brancherEtalDuJoueur(e, j);
    e.point = pointDEtal(eco, r, e);
    eco.boutiques.push(e);
  } else if (b) {
    eco.boutiques.splice(eco.boutiques.indexOf(b), 1);
    for (const [id, n] of Object.entries(b.stock) as [IdObjet, number][]) if (n > 0) ajouter(j.fiche.sac, id, Math.min(n, place(j.fiche.sac, id)));
  }
}
/** Sa caisse est la bourse du joueur. */
export function brancherEtalDuJoueur(b: Boutique, j: { fiche: { bourse: number } }): void {
  Object.defineProperty(b, 'caisse', { get: () => j.fiche.bourse, set: (v: number) => { j.fiche.bourse = v; }, enumerable: true, configurable: true });
}
