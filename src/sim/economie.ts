// L'économie (v0.5) : récolter, vendre, cuisiner, manger, la paie, l'impôt, la poule, les prix du jour.
// S3 (ressources, recettes), S4 (paliers, sacs), S6 (faim, forme), S7 (l'œuf d'or, les prix par royaume, en trichant).
import { nouvelleFiche, type Fiche } from './fiche';
import { COFFRES, LIEUX_DE_TRAVAIL, POULE } from './donnees';
import type { Pt } from './geo';
import type { Habitant } from './habitants';
import { decalageDe } from './presence';
import { present } from './presence';
import { coffreDe, nouveauxDepots, prendre, ranger, type Depot, type Depots } from './depots';
import { ajouter, compter, meilleurRepas, OUTILS, PALIER_OUTIL, nouveauSac, OBJETS, place, placeEnGardantUneCase, repasDansLeSac, retirer, type IdObjet, type Sac } from './objets';
import { REGLAGES } from './reglages';
import { CUEILLETTE, MODELES, PRIX_BASE, RECOLTE, RECOLTE_BANDITS, rendementALaMain, rendementDe, stockNormal, type Recette } from './production';
export { RECETTES, RECOLTE } from './production';
import { a as aLeTrait, ajouterTrait, facteurFaim, facteurTravail, pratiquer } from './traits';
import type { Terrain } from './terrain';
import { lireHeure, type Horloge } from './temps';

const E = REGLAGES.economie;
export const ROYAUMES = ['plaines', 'port', 'montagnes', 'hors'] as const;
export type Royaume = (typeof ROYAUMES)[number];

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
  /** Le palier du lieu (V2 : un raid peut le « casser », il perd un palier ; le roi le répare) et son palier de départ. Il règle la vitesse de fabrication. */
  palier?: number; palierDepart?: number;
  /** Ce qu'elle veut garder de chaque chose, si ce n'est pas ce que demandent ses recettes (l'armurerie : quelques épées). */
  plafonds?: Partial<Record<IdObjet, number>>;
  /** L'armurerie d'une caserne (V2) : elle ne vend rien ; le capitaine la tient, les gardes y prennent une épée quand la leur casse. */
  armurerie?: boolean;
  /** L'étal du joueur marchand (V2) : sa caisse est sa bourse ; on n'y commerce que quand il est là. */
  etalDuJoueur?: boolean;
}

const TOUT: IdObjet[] = ['buche', 'pierre', 'minerai', 'ble', 'poisson', 'mouton', 'laine', 'lin', 'herbes', 'farine', 'pain', 'plat_poisson', 'plat_mouton', 'pain_poisson', 'pain_mouton', 'potion', 'outil', 'outil_pierre', 'outil_fer', 'arme', 'besace', 'sac'];

/** Ceux que le trésor paie chaque jour (décidé : le roi ne paie que ceux qui le servent ; les autres vivent de leur travail ;
 *  les ouvriers des chantiers, eux, sont payés à l'heure par la caisse du chantier, V2). */
const PAYES = new Set(['garde', 'noblesse', 'intendant']);
export const estPaye = (h: Habitant): boolean => PAYES.has(h.p.role);

export interface Economie {
  boutiques: Boutique[];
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
  besoins: { boutique: Boutique; objet: IdObjet }[];
  /** Le marchand à une place de marché : il livre les commandes de l'ardoise et en prend (v0.8 ; branché par la société). Rend ce qu'il garde pour elles. */
  surCommerce?: (h: Habitant, marche: Boutique) => Set<IdObjet>;
  /** L'impôt est levé par la tournée de l'intendant (v0.8) : la société s'en charge. */
  tourneeImpot?: boolean;
  /** Les caisses hors des boutiques (les chantiers, v0.8) : leur or compte aussi. */
  annexes: Boutique[];
  /** Les royaumes où le capitaine recrute (une place de garde est annoncée) : les journaliers vont s'acheter une arme (v0.8). */
  gardeRecrute: Set<string>;
  /** Les œufs pondus pour le joueur (V1 : le monde les lui donne). */
  ponteJoueur: number;
  /** Qui tient la poule (son id) : elle pond dans le trésor de son royaume (v0.6 : elle passe en héritage). */
  pouleChez: string;
  /** Ce que l'un pense de l'autre (la société le sait : v0.7) ; et ce qui se passe quand l'un donne à manger à l'autre. */
  avis?: (de: Habitant, sur: Habitant) => number;
  apresDon?: (qui: Habitant, a: Habitant) => void;
  /** Les royaumes en guerre (« a|b ») : on ne va plus commercer chez l'ennemi (V2, décidé : C3). */
  ennemis?: Set<string>;
  /** Les dépôts (V2) : les tombes, les coffres des maisons. */
  depots: Depots;
  /** La maison d'un habitant, telle que la société la connaît (son stade, son propriétaire) : pour son coffre. */
  maisonDe?: (ref: string) => { stade: number; proprietaire: string | null } | null;
  /** Le joueur est-il là (à son étal) ? (branché par la société) */
  joueurIci?: (p: Pt) => boolean;
  /** Où sont les places de marché (là où les marchands posent leur étal), par royaume. */
  placesDeMarche: Partial<Record<Royaume, Pt>>;
  /** La paie du roi est portée par le capitaine (la société s'en charge) ; sans la société, le trésor paie d'un coup.
   *  Ce que le payeur porte encore, par royaume (il le rend au trésor le lendemain). */
  paieParCapitaine?: boolean; paieEnPoche: Record<string, number>;
}

/** Ce qu'un PNJ retient pour mener sa vie économique (sa fiche — sac, bourse, faim, épée — est dans `fiche.ts`). */
export interface EtatEco {
  forme: number; joursAffame: number;
  outil: { palier: number; usure: number };
  /** Ceux que le roi paie : depuis combien de matins le trésor n'a pas pu les payer. */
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
  courseDepuis: number;
  /** Le marchand retient ce qu'il a payé (pour ne revendre qu'avec bénéfice). */
  prixPaye: Partial<Record<IdObjet, number>>;
  /** Ce qui reste d'une récolte commencée (fractions). */
  enCours: number;
  /** La dernière heure où il a cherché quelqu'un à qui demander à manger. */
  demandeLe: number;
  /** Ce qu'il porte pour le trésor de son royaume (V2 : l'or d'une tombe sans héritier, les œufs de la poule du roi) : il le dépose en y passant. */
  pourTresor?: number;
}
interface Course {
  but: 'vendre' | 'acheter' | 'ravitailler' | 'outil' | 'livrer' | 'demander' | 'armurerie' | 'recuperer' | 'materiaux'; boutique: Boutique; quoi: IdObjet[]; raison: string; activite: string;
  /** Combien en acheter (les matières d'un chantier). */
  combien?: number;
  /** Demander à manger : à qui, et où on l'a vu ; aller chercher son héritage : le dépôt. */
  qui?: Habitant; vers?: Pt; depot?: Depot;
}
/** Où va une course (une boutique, ou quelqu'un). */
const butDe = (c: Course): Pt => c.vers ?? c.boutique.point;

const ROYAUME_DE = (h: Habitant): Royaume => h.p.royaume as Royaume;
/** Peut-il aller dans cette boutique ? (pas chez l'ennemi, en guerre) */
const permis = (eco: Economie, h: Habitant, b: Boutique): boolean => !eco.ennemis?.has(`${h.p.royaume}|${b.royaume}`);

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
    const roy = (b.carte === 'comptoir' ? 'hors' : b.carte) as Royaume;
    boutiques.push({ id: b.ref, nom: b.nom, royaume: roy, point: b.porte, stock: {}, caisse: 0, ...modele, marche: false, tenanciers: [], heures: {}, palier: PALIERS_LIEUX[b.ref] ?? 1, palierDepart: PALIERS_LIEUX[b.ref] ?? 1 });
  }
  // Les places de marché : chaque marchand y pose son étal (décidé après les tests de la V1) ; au comptoir, l'étal de l'auberge.
  const placesDeMarche: Partial<Record<Royaume, Pt>> = {};
  // Le puits marque la place du marché (décidé, déc. 2026) : les étals se posent juste à côté ; sans puits, au premier étal posé.
  for (const d of [...t.decors.filter((d) => d.type === 'puits'), ...t.decors.filter((d) => d.type === 'etal')]) {
    const roy = (d.carte === 'comptoir' ? 'hors' : d.carte) as Royaume;
    if (placesDeMarche[roy]) continue;
    placesDeMarche[roy] = d.type === 'puits' ? [d.x, d.y + 0.45] : [d.x, d.y + 0.35];
    if (roy === 'hors') boutiques.push({ id: 'marche_hors', nom: "Le marché du comptoir", royaume: roy, point: placesDeMarche[roy]!, stock: {}, caisse: 0, achete: TOUT, vend: TOUT, recettes: [], marche: true, tenanciers: [], heures: {} });
  }
  // L'armurerie de chaque caserne (V2) : quelques épées au départ ; le capitaine la tient.
  const A = E.armurerie;
  for (const [r, ref] of Object.entries(CASERNES)) {
    const b = t.batiments.find((x) => x.ref === ref);
    if (b) boutiques.push({ id: `armurerie_${r}`, nom: `L'armurerie (${b.nom})`, royaume: r as Royaume, point: [b.x, b.y], stock: { arme: A.stock }, caisse: 0, achete: ['arme'], vend: [], recettes: [], marche: false, tenanciers: [], plafonds: { arme: A.stock }, armurerie: true });
  }
  const eco: Economie = { boutiques, tresors, prix: {}, heureVue: -1, journal: [], stats: {}, ponteJoueur: 0, besoins: [], annexes: [], gardeRecrute: new Set(), pouleChez: POULE.tenue_par, placesDeMarche, paieEnPoche: {}, depots: nouveauxDepots() };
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
/** La caserne de chaque royaume (son armurerie). */
export const CASERNES: Record<string, string> = { plaines: 'caserne_plaines', montagnes: 'caserne_montagnes', port: 'capitainerie_port' };
export const armurerieDe = (eco: Economie, r: string): Boutique | undefined => eco.boutiques.find((b) => b.armurerie && b.royaume === r);
/** Les places où un marchand pose son étal. */
const PLACES: Record<string, Royaume> = { 'place des plaines': 'plaines', 'place des montagnes': 'montagnes', quai: 'port' };
function rattacherA(eco: Economie, h: Habitant): void {
  for (const b of eco.boutiques) { const i = b.tenanciers.indexOf(h); if (i >= 0) b.tenanciers.splice(i, 1); }
  const w = h.p.travail ?? '';
  // Le marchand d'une place a son étal (il l'emporte s'il change de place) ; s'il n'est plus marchand de place, il le replie.
  const etal = eco.boutiques.find((b) => b.proprio === h), r = h.p.role === 'marchand' && !h.fiche.mort ? PLACES[w] : undefined;
  if (r && eco.placesDeMarche[r]) {
    if (etal) { etal.royaume = r; etal.point = pointDEtal(eco, r, etal); etal.nom = `L'étal de ${h.p.prenom}`; etal.tenanciers = [h]; }
    else ouvrirEtal(eco, h, r);
  } else if (etal) replierEtal(eco, etal);
  // (Un mort ne tient plus rien : on recalcule d'après ce qu'il est, pas au cas par cas.)
  // Le capitaine tient l'armurerie de sa caserne.
  if (!h.fiche.mort && h.p.role === 'garde' && h.p.grade === 'capitaine') armurerieDe(eco, h.p.royaume)?.tenanciers.push(h);
  if (!h.fiche.mort) for (const id of [w, w === 'auberge_relais' ? 'marche_hors' : undefined]) { const b = eco.boutiques.find((x) => x.id === id && !x.proprio); if (b) b.tenanciers.push(h); }
  for (const b of eco.boutiques) if (b.heures && !b.tenanciers.includes(h)) delete b.heures[h.p.id];
}
/** Quelqu'un change de place (v0.6), ou meurt : il tient la boutique de sa (nouvelle) place, et plus les autres. */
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
    forme: 1, joursAffame: 0, outil: { palier: outil, usure: E.dureeOutil[outil] ?? 0 }, impaye: 0, gagne: 0, revenu: E.journee,
    course: null, venduLe: -1, venduChez: [], achatLe: -1, ravitailleLe: -1, livreLe: -1, livraisonPour: null, courseDepuis: 0, prixPaye: {}, enCours: 0, demandeLe: -1,
  } };
}

// ─── Les prix du jour (S7 : le jeu connaît les quantités et fixe les prix) ───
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
export function vendreA(eco: Economie, b: Boutique, sac: Sac, bourse: { bourse: number }, id: IdObjet, n: number, gains?: { gagne: number }): number {
  if (b.etalDuJoueur && !eco.joueurIci?.(b.point)) return 0;
  const prix = prixAchat(eco, b, id);
  // Une boutique n'achète que ce dont elle a besoin (de quoi remplir ses recettes) ; le marché, tant qu'il a de la place.
  const plafond = b.marche ? E.stockMaxMarche : besoinDe(b, id);
  // Le marchand achète avec sa bourse, en gardant de quoi manger aujourd'hui.
  const dispo = b.proprio || b.etalDuJoueur ? Math.max(0, b.caisse - E.journee) : b.caisse;
  const k = Math.min(n, compter(sac, id), prix > 0 ? Math.floor(dispo / prix + 1e-9) : 0, Math.max(0, plafond - (b.stock[id] ?? 0)));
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

export const ouverte = (b: Boutique): boolean => b.tenanciers.some((h) => !h.fiche.mort && h.intention && /boutique|travaille/.test(h.intention.activite) && !h.chemin.length);
const dist = (h: Habitant, p: Pt) => Math.hypot(h.x - p[0], h.y - p[1]);
/** Ce qu'on porte pour un autre (une commande à livrer, les matières d'un chantier) : on ne le vend pas, on ne le range pas (V2). */
const pourUnAutre = (h: Habitant, id: IdObjet): boolean => id === h.vie.commande?.objet || (h.vie.chantier?.rapporte[id] ?? 0) > 0;

/** Les courses : quand les créer (une mission, qui passe avant la journée). */
function prevoirCourses(eco: Economie, h: Habitant, heure: number, jour: number, habitants: Habitant[], t: number): void {
  const e = h.eco, p = h.p, il = p.genre === 'F' ? 'elle' : 'il', roy = ROYAUME_DE(h);
  if (e.course || h.fiche.mort) return;
  const recolte = p.role === 'bandit' ? RECOLTE_BANDITS[p.maison] ?? [] : p.role === 'herboriste' ? CUEILLETTE : RECOLTE[p.role] ?? [];
  // Vendre sa récolte : en fin de journée de travail, ou quand le sac est plein.
  const aVendre = recolte.filter((id) => compter(h.fiche.sac, id) > 0 && !pourUnAutre(h, id));
  const plein = recolte.some((id) => placeEnGardantUneCase(h.fiche.sac, id) === 0);
  // (s'il lui en reste après une boutique, il va à la suivante, le même soir : décidé après les tests de la V1)
  if (e.venduLe !== jour) e.venduChez = [];
  if (aVendre.length && (plein || (heure >= 17 && heure < 19.5))) {
    const r: Royaume = p.role === 'bandit' ? 'hors' : roy;
    // Ceux du comptoir (hors des royaumes, sauf les bandits) vendent au plus proche, où qu'il soit.
    const ici = (b: Boutique) => b.royaume === r || (roy === 'hors' && p.role !== 'bandit');
    const acheteurs = eco.boutiques.filter((b) => ici(b) && permis(eco, h, b) && ouverte(b) && b.caisse >= 1 && !e.venduChez.includes(b.id)
      && aVendre.some((id) => b.achete.includes(id) && (b.marche || (b.stock[id] ?? 0) < besoinDe(b, id))));
    acheteurs.sort((a, b) => (a.marche ? 1 : 0) - (b.marche ? 1 : 0) || dist(h, a.point) - dist(h, b.point));
    const b = acheteurs[0];
    if (b) {
      const quoi = aVendre.map((id) => OBJETS[id].nom).join(', ');
      e.course = { but: 'vendre', boutique: b, quoi: aVendre, activite: `va vendre (${b.nom})`,
        raison: `Quand ${plein ? `son sac est plein` : 'sa journée de travail finit'} · Si ${il} a de quoi vendre (${quoi}) · Alors ${il} va le vendre (${b.nom})` };
      e.venduLe = jour; e.venduChez.push(b.id);
      return;
    }
  }
  // Se ravitailler : le matin, un tenancier va chercher ce qui manque à sa boutique.
  const sienne = eco.boutiques.find((b) => !b.marche && b.tenanciers[0] === h);
  if (sienne && heure >= 8 && heure < 11 && e.ravitailleLe !== jour) {
    e.ravitailleLe = jour;
    const manque = sienne.achete.filter((id) => (sienne.stock[id] ?? 0) < Math.min(15, besoinDe(sienne, id)));
    const source = eco.boutiques.filter((b) => b !== sienne && b.royaume === sienne.royaume && ouverte(b) && manque.some((id) => b.vend.includes(id) && (b.stock[id] ?? 0) > 0));
    source.sort((a, b) => dist(h, a.point) - dist(h, b.point));
    // Sinon (personne n'en vend dans le royaume) : la boutique l'écrit sur l'ardoise (décidé : une commande est le « Sinon » d'une décision).
    for (const id of manque) if (!eco.boutiques.some((b) => b !== sienne && b.royaume === sienne.royaume && b.vend.includes(id) && (b.stock[id] ?? 0) > 0)) eco.besoins.push({ boutique: sienne, objet: id });
    if (manque.length && source[0] && sienne.caisse >= E.journee) {
      e.course = { but: 'ravitailler', boutique: source[0], quoi: manque, activite: `se ravitaille (${source[0].nom})`,
        raison: `Quand c'est le matin · Si ${sienne.nom} manque de ${manque.map((id) => OBJETS[id].nom).join(', ')} · Alors ${il} va en acheter (${source[0].nom})` };
      return;
    }
  }
  // Livrer le surplus au marché : l'après-midi, un tenancier y porte ce que sa boutique a trop fabriqué.
  const fabrique = eco.boutiques.find((b) => !b.marche && b.tenanciers[b.tenanciers.length - 1] === h && b.recettes.length);
  if (fabrique && heure >= 15 && heure < 17 && e.livreLe !== jour) {
    e.livreLe = jour;
    const marche = eco.boutiques.find((b) => b.marche && b.royaume === fabrique.royaume);
    const surplus = fabrique.recettes.map((r) => r.sortie).filter((id) => (fabrique.stock[id] ?? 0) >= 0.6 * fabrique.recettes.find((r) => r.sortie === id)!.plafond);
    if (marche && surplus.length && marche.caisse >= E.journee * 2) {
      for (const id of surplus) { const n = Math.min(Math.floor((fabrique.stock[id] ?? 0) / 2), place(h.fiche.sac, id)); fabrique.stock[id]! -= n; ajouter(h.fiche.sac, id, n); }
      e.course = { but: 'livrer', boutique: marche, quoi: surplus, activite: `livre au marché (${fabrique.nom})`,
        raison: `Quand c'est l'après-midi · Si ${fabrique.nom} a trop de ${surplus.map((id) => OBJETS[id].nom).join(', ')} · Alors ${il} en porte au marché` };
      e.livraisonPour = fabrique;
      return;
    }
  }
  // Ce qui est à lui (une tombe : un héritage) : il va le chercher quand il a le temps (après le travail ; le journalier, quand il veut).
  const sien = eco.depots.liste.find((d) => d.sorte === 'tombe' && d.proprietaire === p.id);
  if (sien && ((heure >= 17 && heure < 21) || (p.role === 'journalier' && heure >= 8 && heure < 21))) {
    e.course = { but: 'recuperer', boutique: undefined as unknown as Boutique, depot: sien, vers: sien.point, quoi: [], activite: `va chercher ce qui lui revient (${sien.nom})`, raison: `Quand ${il} a le temps · Si quelque chose lui revient (${sien.nom}) · Alors ${il} va le chercher` };
    return;
  }
  // L'outil (décidé : il s'use, puis on travaille à la main) : en racheter un quand il est cassé ; et, avec de l'épargne, en prendre un meilleur (v0.8).
  if (recolte.length && p.role !== 'journalier' && e.outil.palier < 3 && heure >= 8 && heure < 17) {
    const casse = e.outil.palier === 0;
    const marge = (id: IdObjet, b: Boutique) => (casse ? prixVente(eco, b, id) : prixVente(eco, b, id) * (aLeTrait(h.fiche.traits, 'économe') ? 2 : aLeTrait(h.fiche.traits, 'dépensier') ? 5 : 3));
    const offres = (ici: (b: Boutique) => boolean) => eco.boutiques.filter((b) => ici(b) && permis(eco, h, b) && ouverte(b)).flatMap((b) => OUTILS.filter((id) => (b.stock[id] ?? 0) > 0 && PALIER_OUTIL[id]! > e.outil.palier && h.fiche.bourse >= marge(id, b)).map((id) => ({ b, id })));
    // Dans son royaume d'abord ; sinon, là où il y en a (décidé : les outils se fabriquent dans les plaines).
    let o = offres((b) => b.royaume === roy);
    if (!o.length && casse) o = offres((b) => b.royaume !== 'hors');
    o.sort((x, y) => PALIER_OUTIL[y.id]! - PALIER_OUTIL[x.id]! || dist(h, x.b.point) - dist(h, y.b.point));
    if (o[0]) {
      const { b, id } = o[0];
      e.course = { but: 'outil', boutique: b, quoi: [id], activite: `va acheter un ${OBJETS[id].nom} (${b.nom})`,
        raison: casse ? `Quand ${il} travaille à la main · Si ${il} a de quoi payer · Alors ${il} va acheter un outil (${b.nom})`
          : `Quand ${il} a de l'épargne · Si un meilleur outil est en vente · Alors ${il} va l'acheter (${OBJETS[id].nom})` };
      return;
    }
  }
  // Le garde sans épée (la sienne a cassé) va en prendre une à l'armurerie de sa caserne (V2, décidé), s'il y en a.
  const arm = (p.role === 'garde' || p.role === 'noblesse') && compter(h.fiche.sac, 'arme') === 0 ? armurerieDe(eco, roy) : undefined;
  if (arm && (arm.stock.arme ?? 0) > 0 && heure >= 6 && heure < 21) {
    e.course = { but: 'armurerie', boutique: arm, quoi: ['arme'], activite: `va prendre une épée (${arm.nom})`, raison: `Quand son épée a cassé · Si l'armurerie en a · Alors ${il} va en prendre une` };
    return;
  }
  // Une arme (v0.8, décidé : il faut une arme pour entrer dans la garde) : le journalier adulte qui voit le capitaine recruter va s'en acheter une.
  if (p.role === 'journalier' && eco.gardeRecrute.has(roy) && compter(h.fiche.sac, 'arme') === 0 && heure >= 8 && heure < 17 && h.fiche.bourse >= (PRIX_BASE.arme ?? 0) * 2) {
    const v = eco.boutiques.filter((b) => b.royaume !== 'hors' && (b.stock.arme ?? 0) > 0 && h.fiche.bourse >= prixVente(eco, b, 'arme') + E.journee * 2).sort((a, b) => dist(h, a.point) - dist(h, b.point));
    if (v[0]) {
      e.course = { but: 'outil', boutique: v[0], quoi: ['arme'], activite: `va acheter une épée (${v[0].nom})`, raison: `Quand le capitaine recrute · Si ${il} n'a pas d'arme et de quoi payer · Alors ${il} va en acheter une (${v[0].nom})` };
      return;
    }
  }
  // Le sac presque plein de choses qui ne servent pas (un héritage, une marchandise) : aller les vendre au marché (v0.8 ; sinon on ne peut plus acheter à manger).
  const libres = h.fiche.sac.cases.filter((c) => !c).length;
  const encombre = [...new Set(h.fiche.sac.cases.filter((c) => c && OBJETS[c.id].sorte !== 'nourriture' && c.id !== 'arme' && !recolte.includes(c.id) && !pourUnAutre(h, c.id) && p.role !== 'marchand').map((c) => c!.id))];
  // (Et quand on manque d'argent, on vend ce qui ne sert pas : un héritage, ce qu'on a repris dans son coffre.)
  if ((libres <= 1 || h.fiche.bourse < E.journee) && encombre.length && heure >= 8 && heure < 19) {
    // (Pas un étal où l'on est déjà allé aujourd'hui : après les tests de la V2, un marchand qui n'achetait rien voyait revenir
    // les mêmes centaines de fois par jour.)
    const marche = eco.boutiques.filter((b) => b.marche && (b.royaume === roy || roy === 'hors') && b.caisse > 0 && !e.venduChez.includes(b.id)).sort((a, b) => dist(h, a.point) - dist(h, b.point))[0];
    if (marche) {
      e.venduLe = jour; e.venduChez.push(marche.id);
      e.course = { but: 'vendre', boutique: marche, quoi: encombre, activite: `va vendre ce qui l'encombre (${marche.nom})`, raison: `Quand son sac est plein · Si ${il} porte des choses qui ne lui servent pas · Alors ${il} va les vendre (${marche.nom})` };
      return;
    }
  }
  // Acheter à manger : après le travail, si les réserves baissent (décidé : on achète sa nourriture chez le cuisinier).
  const urgence = h.fiche.faim < E.urgence && !meilleurRepas(h.fiche.sac) && heure >= 7 && heure < 20;
  // Le cuisinier ne court pas acheter à manger : il mange ce qu'il fabrique (et il reste à son fourneau)… tant qu'il en reste.
  const cuisinier = eco.boutiques.some((b) => !b.marche && b.tenanciers.includes(h) && b.recettes.some((r) => OBJETS[r.sortie].nourrit && r.sortie !== 'biere' && (b.stock[r.sortie] ?? 0) > 0));
  if (!cuisinier && (urgence || (heure >= 18 && heure < 21 && e.achatLe !== jour && repasDansLeSac(h.fiche.sac) < E.reserveRepas + (aLeTrait(h.fiche.traits, 'a connu la faim') ? REGLAGES.traits.reserveFaim : 0)))) {
    e.achatLe = jour;
    // La boutique la plus proche qui a de quoi manger : dans son royaume, ou tout près (en voyage, on mange où l'on est).
    // (Une boutique où quelqu'un tient le stand : après les tests de la V2, on achetait à des étals que personne ne tenait.)
    const vendeurs = eco.boutiques.filter((b) => ((p.role === 'bandit' ? b.royaume === 'hors' : b.royaume === roy || roy === 'hors') || dist(h, b.point) < E.procheAilleurs)
      && ouverte(b) && b.vend.some((id) => OBJETS[id].nourrit && id !== 'biere' && (b.stock[id] ?? 0) > 0));
    // Sinon (plus rien à manger chez soi, et la faim presse) : la boutique la plus proche qui en a, où qu'elle soit.
    if (!vendeurs.length && urgence) vendeurs.push(...eco.boutiques.filter((b) => (p.role === 'bandit' ? b.royaume === 'hors' : permis(eco, h, b)) && ouverte(b) && b.vend.some((id) => OBJETS[id].nourrit && id !== 'biere' && (b.stock[id] ?? 0) > 0)));
    vendeurs.sort((a, b) => dist(h, a.point) + (a.marche ? 2 : 0) - dist(h, b.point) - (b.marche ? 2 : 0));
    const b = vendeurs.find((b) => h.fiche.bourse >= Math.min(...b.vend.filter((id) => (b.stock[id] ?? 0) > 0 && OBJETS[id].nourrit).map((id) => prixVente(eco, b, id))));
    if (b) {
      e.course = { but: 'acheter', boutique: b, quoi: [], activite: `va acheter à manger (${b.nom})`,
        raison: urgence ? `Quand ${il} a faim · Si ${il} n'a plus rien à manger · Alors ${il} va en acheter (${b.nom})`
          : `Quand sa journée finit · Si ${il} n'a presque plus rien à manger · Alors ${il} va en acheter (${b.nom})` };
      return;
    }
  }
  // Plus rien à manger, ni de quoi en acheter : demander à quelqu'un qui l'apprécie (décidé après les tests de la V1 ;
  // c'est ainsi qu'un enfant mange chez ses parents, sans règle à part). Une fois par heure au plus.
  const quand = jour * 24 + Math.floor(heure);
  if (urgence && eco.avis && e.demandeLe !== quand) {
    e.demandeLe = quand;
    const ami = REGLAGES.relations.paliers.ami;
    const qui = habitants.filter((o) => o !== h && present(o, t) && repasDansLeSac(o.fiche.sac) >= 2 && eco.avis!(o, h) >= ami)
      .sort((a, b) => eco.avis!(b, h) - eco.avis!(a, h) || dist(h, [a.x, a.y]) - dist(h, [b.x, b.y]))[0];
    if (qui) e.course = { but: 'demander', boutique: undefined as unknown as Boutique, qui, vers: [qui.x, qui.y], quoi: [], activite: `va demander à manger (${qui.p.prenom})`,
      raison: `Quand ${il} a faim · Si ${il} n'a plus rien, ni de quoi en acheter · Alors ${il} va demander à manger à ${qui.p.prenom}, qui l'apprécie` };
  }
}

/** Faire la course, une fois arrivé. */
function faireCourse(eco: Economie, h: Habitant): void {
  const e = h.eco, c = e.course!, b = c.boutique;
  // Personne au stand (il est parti depuis) : on ne commerce pas avec une boutique vide ; on en cherchera une autre.
  if (['acheter', 'vendre', 'ravitailler', 'outil', 'materiaux'].includes(c.but) && b && !b.armurerie && !ouverte(b)) {
    if (c.but === 'acheter') e.achatLe = -1;
    if (c.but === 'vendre' && !e.venduChez.includes(b.id)) e.venduChez.push(b.id);
    e.course = null;
    return;
  }
  if (c.but === 'demander' && c.qui) {
    // Il donne un repas, s'il lui en reste plus que le sien (décidé : on ne donne que ce qu'on a en plus).
    const o = c.qui.fiche, id = meilleurRepas(o.sac);
    if (id && repasDansLeSac(o.sac) >= 2) { retirer(o.sac, id, 1); ajouter(h.fiche.sac, id, 1); compte(eco, 'repas donnés', 1); eco.apresDon?.(c.qui, h); }
  }
  else if (c.but === 'recuperer' && c.depot) {
    prendre(eco.depots, c.depot, h.fiche.sac, h.fiche);
    // Un outil meilleur que le sien : il le prend en main.
    for (const id of OUTILS) if (compter(h.fiche.sac, id) > 0 && PALIER_OUTIL[id]! > e.outil.palier) { retirer(h.fiche.sac, id, 1); e.outil = { palier: PALIER_OUTIL[id]!, usure: E.dureeOutil[PALIER_OUTIL[id]!] }; }
  }
  else if (c.but === 'materiaux' && h.vie.chantier) {
    // Les matières d'un chantier : achetées avec l'argent de sa caisse, que l'ouvrier porte ; il les rapporte (et le reste de l'argent).
    const porte = { bourse: h.vie.chantier.porte };
    const v = h.vie.chantier;
    for (const id of c.quoi) { const n = acheterA(eco, b, h.fiche.sac, porte, id, c.combien ?? 1); if (n) v.rapporte[id] = (v.rapporte[id] ?? 0) + n; }
    v.porte = porte.bourse;
  }
  else if (c.but === 'armurerie') { if ((b.stock.arme ?? 0) > 0 && compter(h.fiche.sac, 'arme') === 0) { b.stock.arme! -= 1; ajouter(h.fiche.sac, 'arme', 1); h.fiche.arme = E.dureeArme; } }
  else if (c.but === 'vendre') for (const id of c.quoi) vendreA(eco, b, h.fiche.sac, h.fiche, id, compter(h.fiche.sac, id), e);
  else if (c.but === 'livrer' && e.livraisonPour) {
    // L'argent va à la boutique ; ce que le marché ne prend pas y retourne.
    const caisse = { bourse: 0 };
    for (const id of c.quoi) { vendreA(eco, b, h.fiche.sac, caisse, id, compter(h.fiche.sac, id)); const reste = retirer(h.fiche.sac, id, compter(h.fiche.sac, id)); e.livraisonPour.stock[id] = (e.livraisonPour.stock[id] ?? 0) + reste; }
    e.livraisonPour.caisse += caisse.bourse; e.livraisonPour = null;
  }
  else if (c.but === 'outil') {
    const id = c.quoi[0] ?? 'outil', p = PALIER_OUTIL[id];
    // L'outil se prend en main tout de suite (l'ancien, usé, est laissé) ; l'arme reste dans le sac.
    if (acheterA(eco, b, h.fiche.sac, h.fiche, id, 1) && p) { retirer(h.fiche.sac, id, 1); e.outil = { palier: p, usure: E.dureeOutil[p] }; }
  } else if (c.but === 'acheter') {
    // Le meilleur repas qu'on peut se payer, jusqu'à en avoir assez.
    const choix = b.vend.filter((id) => OBJETS[id].nourrit && id !== 'biere').sort((x, y) => OBJETS[y].nourrit! - OBJETS[x].nourrit!);
    let achete = 0;
    for (const id of choix) {
      const manque = E.achatRepas + (aLeTrait(h.fiche.traits, 'a connu la faim') ? REGLAGES.traits.reserveFaim : 0) - repasDansLeSac(h.fiche.sac);
      if (manque <= 0) break;
      achete += acheterA(eco, b, h.fiche.sac, h.fiche, id, manque);
    }
    // Plus rien ici (d'autres sont passés avant) : on ira ailleurs.
    if (!achete) e.achatLe = -1;
  } else if (c.but === 'ravitailler') {
    const sienne = eco.boutiques.find((x) => !x.marche && x.tenanciers[0] === h);
    if (sienne) for (const id of c.quoi) {
      if (!b.vend.includes(id)) continue;
      // La boutique paie (le tenancier porte l'argent et la marchandise).
      const porte = { bourse: Math.floor(Math.min(sienne.caisse * 0.6, E.journee * 25)) }; sienne.caisse -= porte.bourse;
      const n = acheterA(eco, b, h.fiche.sac, porte, id, 40);
      sienne.caisse += porte.bourse;
      if (n) { retirer(h.fiche.sac, id, n); sienne.stock[id] = (sienne.stock[id] ?? 0) + n; }
    }
  }
  e.course = null;
}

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
      h.fiche.faim = Math.max(h.p.role === 'bandit' ? E.plancherBandits : 0, h.fiche.faim - E.faimParJour * facteurFaim(h.fiche.traits) * jourDt);
      if (h.fiche.faim < E.mangerSous) { const id = manger(h.fiche); if (id) compte(eco, `mangé ${id} ${h.p.royaume}`, 1); else mangerALaBoutique(eco, h); }
      if (h.fiche.faim <= 0) {
        e.joursAffame += jourDt; e.forme = Math.max(0.2, e.forme - 0.4 * jourDt);
        if (e.joursAffame >= 1) ajouterTrait(h.fiche.traits, 'a connu la faim');
        if (e.joursAffame >= E.joursAvantMort) { h.fiche.mort = true; e.course = null; eco.journal.push(`jour ${jour} : ${h.p.prenom} ${h.p.nom} est mort de faim (${h.p.role}, ${h.p.royaume})`); continue; }
      } else { e.joursAffame = Math.max(0, e.joursAffame - jourDt); e.forme = Math.min(1, e.forme + 0.5 * jourDt); }
    }
    // Récolter, au travail.
    const act = h.intention?.activite ?? '';
    const auTravail = !h.chemin.length && !e.course && (act.startsWith('travaille') || act === 'cueille en forêt' || act.startsWith('ramasse'));
    const recolte = h.p.role === 'bandit' ? RECOLTE_BANDITS[h.p.maison] : act === 'cueille en forêt' ? CUEILLETTE : h.vie.commande && act.startsWith('ramasse') ? [h.vie.commande.objet] : RECOLTE[h.p.role];
    if (auTravail && recolte) {
      const pal = h.p.role === 'journalier' || act.startsWith('ramasse') ? 0 : e.outil.palier;
      const heures = dt / (REGLAGES.dureeJournee / 24);
      for (const id of recolte) {
        // Décidé : récolte = rendement du métier × palier de l'outil × forme (× les traits).
        const rendement = rendementDe(h.p.role === 'bandit' ? h.p.maison : act === 'cueille en forêt' ? 'herboriste' : h.p.role, id) || rendementALaMain(id);
        e.enCours += rendement * E.palier[pal] * e.forme * facteurTravail(h.fiche.traits, h.p.role) * heures;
        const n = Math.floor(e.enCours);
        if (n > 0) { e.enCours -= n; compte(eco, `récolté ${id}`, ajouter(h.fiche.sac, id, Math.min(n, placeEnGardantUneCase(h.fiche.sac, id)))); }
      }
      if (pal > 0 && h.p.role !== 'journalier') { e.outil.usure -= heures; if (e.outil.usure <= 0) e.outil = { palier: 0, usure: 0 }; }
      // La pratique : à force de travailler, on devient habile (v0.7).
      if (h.p.role !== 'bandit' && !act.startsWith('ramasse')) pratiquer(h.fiche.traits, h.fiche.pratique, h.p.role, heures);
    }
    // L'herboriste revient de sa tournée : il dépose sa cueillette dans sa boutique.
    if (h.p.role === 'herboriste' && /^(tient boutique|travaille à l'établi)/.test(act)) {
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
    // Celui à qui l'on va demander bouge : on le suit.
    const c = e.course;
    if (c?.qui) { if (c.qui.fiche.mort) e.course = null; else if (dist(c.qui, c.vers!) > 1.5) c.vers = [c.qui.x, c.qui.y]; }
    if (e.course && (e.course.qui ? dist(h, [e.course.qui.x, e.course.qui.y]) < 1.2 : !h.chemin.length && !h.aCalculer && dist(h, butDe(e.course)) < 0.6) && h.intention?.activite === e.course.activite) faireCourse(eco, h);
  }
  // Chaque heure : les boutiques transforment, paient leurs tenanciers ; et les événements du jour.
  const heureAbs = Math.floor(horloge.t / (REGLAGES.dureeJournee / 24));
  if (heureAbs === eco.heureVue) return;
  eco.heureVue = heureAbs;
  const h24 = heureAbs % 24;
  for (const b of eco.boutiques) {
    const la = b.tenanciers.filter((h) => !h.fiche.mort && dist(h, b.point) < 1.5 && /boutique|travaille/.test(h.intention?.activite ?? ''));
    // Une boutique sans patron (décidé) : on compte les heures de chacun (à la boutique, ou à cueillir pour elle).
    if (b.heures) for (const h of b.tenanciers) if (la.includes(h) || (!h.fiche.mort && h.intention?.activite === 'cueille en forêt' && !h.chemin.length)) b.heures[h.p.id] = (b.heures[h.p.id] ?? 0) + 1;
    // Chacun transforme selon ses traits (habile, travailleur…), et y gagne de la pratique.
    const presents = la.reduce((s, h) => s + facteurTravail(h.fiche.traits, h.p.role), 0);
    for (const h of la) pratiquer(h.fiche.traits, h.fiche.pratique, h.p.role, 1);
    for (let k = 0; k < Math.round(presents * E.transformation * (b.palier ?? 1) / (b.palierDepart ?? 1)); k++) {
      const r = b.recettes.find((r) => (b.stock[r.sortie] ?? 0) < r.plafond && Object.entries(r.entrees).every(([id, n]) => (b.stock[id as IdObjet] ?? 0) >= n!));
      if (!r) break;
      for (const [id, n] of Object.entries(r.entrees)) b.stock[id as IdObjet]! -= n!;
      b.stock[r.sortie] = (b.stock[r.sortie] ?? 0) + 1;
      compte(eco, `fabriqué ${r.sortie} ${b.royaume}`, 1);
    }
    // En fin de journée, chacun de ceux qui sont là se paie dans la caisse, selon ses heures (décidé : la boutique garde de quoi racheter ;
    // celui qui n'est pas là sera payé quand il y repassera : ses heures l'attendent).
    if (b.heures) for (const h of la) {
      const fin = (h.p.role === 'tavernier' ? 23 : REGLAGES.journee.finTravail) - 1;
      if ((h24 + decalageDe(h) + 24) % 24 < fin || !b.heures[h.p.id]) continue;
      const total = b.tenanciers.reduce((s, x) => s + (b.heures![x.p.id] ?? 0), 0);
      const part = Math.floor((Math.max(0, b.caisse - E.reserveBoutique) * b.heures[h.p.id]) / total);
      b.heures[h.p.id] = 0;
      if (part > 0) { b.caisse -= part; h.fiche.bourse += part; h.eco.gagne += part; }
    }
  }
  // Chez soi : on range dans le coffre de la maison ce qui ne sert pas ; à court d'argent, on y reprend de quoi vendre (V2, décidé).
  for (const h of habitants) {
    if (h.fiche.mort || !h.p.maison.startsWith('maison_') || dist(h, h.couchage) > 1.2 || h.fiche.prisonnier) continue;
    const m = eco.maisonDe?.(h.p.maison);
    if (!m) continue;
    const coffre = coffreDe(eco.depots, h.p.maison, m.stade, h.couchage, m.proprietaire);
    const recolte = h.p.role === 'herboriste' ? CUEILLETTE : RECOLTE[h.p.role] ?? [];
    const inutile = (id: IdObjet) => OBJETS[id].sorte !== 'nourriture' && !(id === 'arme' && (h.p.role === 'garde' || h.p.role === 'noblesse')) && !recolte.includes(id) && !pourUnAutre(h, id) && h.p.role !== 'marchand';
    if (h.fiche.bourse < E.journee) prendre(eco.depots, coffre, h.fiche.sac, h.fiche, true, (id) => OBJETS[id].sorte !== 'nourriture');
    else ranger(coffre, h.fiche.sac, inutile);
  }
  if (h24 % 3 === 0) calculerPrix(eco);
  // À minuit : ce qu'on gagne d'habitude (une moyenne qui suit les derniers jours).
  if (h24 === 0) for (const h of habitants) { h.eco.revenu = Math.round(h.eco.revenu * 0.8 + h.eco.gagne * 0.2); h.eco.gagne = 0; }
  // Le soir, à la taverne, on boit une bière (c'est ce qui fait vivre la taverne, avec les chambres, v0.6).
  if (h24 === 20) for (const h of habitants) {
    // L'économe ne boit pas sa paie (v0.7).
    if (h.fiche.mort || !(h.intention?.activite ?? '').startsWith('le soir') || aLeTrait(h.fiche.traits, 'économe')) continue;
    const t = eco.boutiques.find((b) => !b.marche && b.vend.includes('biere') && dist(h, b.point) < 1.5 && !b.tenanciers.includes(h));
    if (t && acheterA(eco, t, h.fiche.sac, h.fiche, 'biere', 1)) { retirer(h.fiche.sac, 'biere', 1); h.fiche.faim = Math.min(100, h.fiche.faim + OBJETS.biere.nourrit!); }
  }
  // La poule pond chaque matin, dans le trésor du royaume qui la tient (décidé ; combien : un réglage, avec les œufs du départ c'est ce qui équilibre l'économie).
  if (h24 === 6) {
    // Personne ne la tient (« royaume:… ») : elle pond au trésor de ce royaume.
    // V1 : elle pond chez qui la tient (décidé) : un roi, au trésor ; le joueur, dans sa bourse ; les autres, dans leur bourse.
    // (Après les tests de la V2, décidé : elle pond chez qui la tient ; le roi met les œufs de côté pour le trésor et les y dépose dès qu'il peut.)
    if (eco.pouleChez.startsWith('royaume:')) eco.tresors[eco.pouleChez.slice(8)] += E.ponte;
    else if (eco.pouleChez === 'joueur') eco.ponteJoueur += E.ponte;
    else if (eco.pouleChez.startsWith('depot:')) { const d = eco.depots.liste.find((x) => `depot:${x.n}` === eco.pouleChez); if (d) d.bourse += E.ponte; }
    else {
      const qui = habitants.find((h) => h.p.id === eco.pouleChez);
      if (qui) { qui.fiche.bourse += E.ponte; if (qui.p.role === 'noblesse' && qui.p.grade === 'roi' && qui.p.royaume !== 'hors') qui.eco.pourTresor = (qui.eco.pourTresor ?? 0) + E.ponte; }
    }
  }
  // La paie du matin. Avec la société, c'est le capitaine qui la porte à chacun (décidé : c'est son travail) ;
  // sans elle (le test de l'économie seule), le trésor paie d'un coup.
  if (h24 === 7 && !eco.paieParCapitaine) for (const h of habitants) {
    if (h.fiche.mort || !estPaye(h) || h.p.royaume === 'hors') continue;
    const k = Math.min(E.paie, eco.tresors[h.p.royaume]);
    eco.tresors[h.p.royaume] -= k; h.fiche.bourse += k; h.eco.gagne += k;
    h.eco.impaye = k < E.paie ? h.eco.impaye + 1 : 0;
  }
  // L'impôt, en fin de semaine (décidé : on donne ce qu'on a). Chez les gens, c'est la tournée de l'intendant (v0.8, dans la société) ;
  // sans la société (le test de l'économie seule), il est prélevé ici d'un coup.
  const jourAbs = Math.floor(heureAbs / 24) + 1;
  if (h24 === 20 && jourAbs % E.joursEntreImpots === 0) {
    const taux: Record<string, number> = {};
    for (const r of ROYAUMES) taux[r] = eco.tresors[r] >= E.tresorSansImpot ? 0 : tauxImpot(habitants, r);
    for (const h of habitants) {
      if (h.fiche.mort) continue;
      if (eco.tourneeImpot && h.p.royaume !== 'hors') continue;
      // Au comptoir, pas d'impôt (la cotisation de la guilde viendra avec la guilde).
      if (h.p.royaume === 'hors') continue;
      const k = impotSur(h.fiche.bourse, taux[h.p.royaume]); h.fiche.bourse -= k; eco.tresors[h.p.royaume] += k;
    }
    for (const b of eco.boutiques) if (!b.marche && b.royaume !== 'hors') { const k = Math.floor(Math.max(0, b.caisse - E.reserveBoutique) * taux[b.royaume]); b.caisse -= k; eco.tresors[b.royaume] += k; }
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

const compte = (eco: Economie, k: string, n: number) => { eco.stats[k] = (eco.stats[k] ?? 0) + n; };

/** Sans rien dans son sac : le cuisinier (et le tavernier) mange ce qu'il y a dans sa boutique, s'il y est (elle est à ceux qui y travaillent). */
function mangerALaBoutique(eco: Economie, h: Habitant): void {
  for (const b of eco.boutiques) {
    if (!b.tenanciers.includes(h) || b.proprio || dist(h, b.point) > 1.5) continue;
    const id = b.vend.filter((x) => OBJETS[x].nourrit && x !== 'biere' && (b.stock[x] ?? 0) > 0).sort((x, y) => OBJETS[y].nourrit! - OBJETS[x].nourrit!)[0];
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

/** La course en cours devient l'intention (une mission passe avant la journée). */
export function intentionDeCourse(h: Habitant): { activite: string; bulle: string; raison: string; vers: Pt[]; tournee: boolean } | null {
  const c = h.eco.course;
  if (!c) return null;
  return { activite: c.activite, bulle: c.but === 'vendre' || c.but === 'livrer' ? '💰' : c.but === 'acheter' ? '🛒' : c.but === 'demander' ? '🙏' : '📦', raison: c.raison, vers: [butDe(c)], tournee: false };
}

/** Où est l'or (le diagnostic, décidé) : trésors, boutiques, bourses par royaume. */
export function ouEstLOr(eco: Economie, habitants: Habitant[]): Record<string, number> {
  const r: Record<string, number> = {};
  for (const k of ROYAUMES) {
    r[`trésor ${k}`] = eco.tresors[k];
    r[`boutiques ${k}`] = eco.boutiques.filter((b) => b.royaume === k && !b.proprio).reduce((a, b) => a + b.caisse, 0);
    r[`bourses ${k}`] = habitants.filter((h) => h.p.royaume === k && h.p.role !== 'bandit').reduce((a, h) => a + h.fiche.bourse, 0);
  }
  r['bandits'] = habitants.filter((h) => h.p.role === 'bandit').reduce((a, h) => a + h.fiche.bourse, 0);
  r['chantiers'] = eco.annexes.reduce((a, b) => a + b.caisse, 0) + habitants.reduce((a, h) => a + (h.vie.chantier?.porte ?? 0), 0);
  r['paie en route'] = Object.values(eco.paieEnPoche).reduce((a, b) => a + b, 0);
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

/** L'étal du joueur marchand (V2, décidé : comme les marchands, il a son étal) : il s'ouvre quand il a une place de marchand sur une place
 *  de marché, se replie sinon (sa marchandise revient dans son sac ; ce qui n'y tient pas reste… perdu, comme pour les PNJ). On le recalcule
 *  d'après son état (une règle, pas des cas). */
export function etalDuJoueur(eco: Economie, j: { fiche: { bourse: number; sac: Sac }; place: { place: { role: string; travail: string | null } } | null }): void {
  const r = j.place?.place.role === 'marchand' ? PLACES[j.place.place.travail ?? ''] : undefined;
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
