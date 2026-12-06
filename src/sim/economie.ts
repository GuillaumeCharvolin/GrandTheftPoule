// L'économie (v0.5) : récolter, vendre, cuisiner, manger, la paie, l'impôt, la poule, les prix du jour.
// S3 (ressources, recettes), S4 (paliers, sacs), S6 (faim, forme), S7 (l'œuf d'or, les prix par royaume, en trichant).
import { COFFRES, POULE } from './donnees';
import type { Pt } from './geo';
import type { Habitant } from './habitants';
import { ajouter, compter, meilleurRepas, OUTILS, PALIER_OUTIL, nouveauSac, OBJETS, place, placeEnGardantUneCase, repasDansLeSac, retirer, type IdObjet, type Sac } from './objets';
import { REGLAGES } from './reglages';
import { a as aLeTrait, ajouterTrait, facteurFaim, facteurTravail, pratiquer } from './traits';
import type { Terrain } from './terrain';
import { lireHeure, type Horloge } from './temps';

const E = REGLAGES.economie;
export const ROYAUMES = ['plaines', 'port', 'montagnes', 'hors'] as const;
export type Royaume = (typeof ROYAUMES)[number];

/** Une transformation : ce qu'il faut, ce qu'on obtient (une recette de cuisine, ou un outil). */
interface Recette { entrees: Partial<Record<IdObjet, number>>; sortie: IdObjet; plafond: number }
export interface Boutique {
  id: string; nom: string; royaume: Royaume;
  /** Là où l'on vient acheter et vendre. */
  point: Pt;
  stock: Partial<Record<IdObjet, number>>; caisse: number;
  achete: IdObjet[]; vend: IdObjet[]; recettes: Recette[];
  /** Le marché du royaume (l'étal du marchand d'État) : il achète et vend de tout. */
  marche: boolean;
  tenanciers: Habitant[];
}

/** Ce que chaque sorte de lieu achète, vend et fabrique (S2, S3 ; décidé : un cuisinier par royaume, les outils dans les plaines). */
const MODELES: Record<string, Pick<Boutique, 'achete' | 'vend' | 'recettes'>> = {
  moulin: { achete: ['ble'], vend: ['pain', 'farine'], recettes: [{ entrees: { farine: 2 }, sortie: 'pain', plafond: 120 }, { entrees: { ble: 2 }, sortie: 'farine', plafond: 40 }] },
  herboristerie: {
    achete: ['poisson', 'herbes', 'lin'], vend: ['plat_poisson', 'herbes', 'lin', 'potion'],
    recettes: [{ entrees: { poisson: 1, herbes: 1 }, sortie: 'plat_poisson', plafond: 120 }, { entrees: { herbes: 4 }, sortie: 'potion', plafond: 10 }],
  },
  tissage: {
    achete: ['mouton', 'herbes', 'lin'], vend: ['plat_mouton', 'mouton', 'besace'],
    recettes: [{ entrees: { mouton: 1, herbes: 1 }, sortie: 'plat_mouton', plafond: 120 }, { entrees: { lin: 6 }, sortie: 'besace', plafond: 3 }],
  },
  // L'outilleur (décidé : dans les plaines) : trois paliers (bois < bois + pierre < bois + pierre + fer).
  atelier: {
    achete: ['buche', 'pierre', 'minerai'], vend: ['outil', 'outil_pierre', 'outil_fer'],
    recettes: [{ entrees: { buche: 3 }, sortie: 'outil', plafond: 8 }, { entrees: { buche: 2, pierre: 2 }, sortie: 'outil_pierre', plafond: 5 }, { entrees: { buche: 1, pierre: 1, minerai: 2 }, sortie: 'outil_fer', plafond: 3 }],
  },
  // L'armurier (décidé : au port) : les armes (il faut une arme pour entrer dans la garde).
  forge: { achete: ['buche', 'minerai'], vend: ['arme'], recettes: [{ entrees: { buche: 1, minerai: 2 }, sortie: 'arme', plafond: 6 }] },
  taverne: { achete: ['ble', 'pain', 'plat_poisson', 'plat_mouton'], vend: ['pain', 'plat_poisson', 'plat_mouton', 'biere'], recettes: [{ entrees: { ble: 3 }, sortie: 'biere', plafond: 15 }] },
};
MODELES.auberge = MODELES.taverne;
/** Les recettes que tout le monde peut faire soi-même (décidé : lentement ; le spécialiste, à son atelier, plus vite). */
export const RECETTES: { metier: string; atelier: string; entrees: Partial<Record<IdObjet, number>>; sortie: IdObjet }[] = [
  ...MODELES.moulin.recettes.map((r) => ({ metier: 'meunier', atelier: 'moulin', ...r })),
  ...MODELES.herboristerie.recettes.map((r) => ({ metier: 'herboriste', atelier: 'herboristerie', ...r })),
  ...MODELES.tissage.recettes.map((r) => ({ metier: 'tisserand', atelier: 'tissage', ...r })),
  ...MODELES.atelier.recettes.map((r) => ({ metier: 'outilleur', atelier: 'atelier', ...r })),
  ...MODELES.forge.recettes.map((r) => ({ metier: 'armurier', atelier: 'forge', ...r })),
].map(({ metier, atelier, entrees, sortie }) => ({ metier, atelier, entrees, sortie }));
const TOUT: IdObjet[] = ['buche', 'pierre', 'minerai', 'ble', 'poisson', 'mouton', 'laine', 'lin', 'herbes', 'farine', 'pain', 'plat_poisson', 'plat_mouton', 'pain_poisson', 'pain_mouton', 'potion', 'outil', 'outil_pierre', 'outil_fer', 'arme', 'besace', 'sac'];

/** Ce que chacun récolte à son travail (S2). */
export const RECOLTE: Record<string, IdObjet[]> = {
  fermier: ['ble'], 'bûcheron': ['buche'], carrier: ['pierre'], mineur: ['minerai'], berger: ['mouton', 'laine'], 'pêcheur': ['poisson'],
  journalier: ['buche'],
};
const RECOLTE_BANDITS: Record<string, IdObjet[]> = { camp_lac: ['poisson'], camp_foret: ['herbes'], camp_montagne: ['mouton', 'laine'] };
/** Ceux que le trésor paie chaque matin (décidé pour la garde ; provisoire pour les autres : la cour, l'intendance, les constructeurs, les armuriers et les outilleurs en attendant les chantiers et les commandes, les taverniers en attendant les chambres, les journaliers en attendant l'ardoise, v0.6 : décidé, les chantiers du roi les emploient). */
/** Provisoire (en attendant que leurs métiers suffisent à les faire vivre) : la cour, l'intendance, la garde, les artisans, les taverniers, les journaliers adultes. */
const PAYES = new Set(['garde', 'noblesse', 'intendant', 'constructeur', 'armurier', 'outilleur', 'tavernier', 'journalier']);
const ARTISANS = new Set(['outilleur', 'armurier', 'tavernier', 'tisserand', 'herboriste', 'meunier']);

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
}

export interface EtatEco {
  sac: Sac; bourse: number; faim: number; forme: number; joursAffame: number;
  outil: { palier: number; usure: number };
  mort: boolean;
  /** Une course en cours (une mission : vendre, se ravitailler, acheter à manger, un outil). */
  course: Course | null;
  /** Déjà vendu sa récolte aujourd'hui ? (une fois par jour, ou quand le sac est plein) */
  venduLe: number; achatLe: number; ravitailleLe: number; livreLe: number;
  livraisonPour: Boutique | null;
  courseDepuis: number;
  /** Le marchand retient ce qu'il a payé (pour ne revendre qu'avec bénéfice). */
  prixPaye: Partial<Record<IdObjet, number>>;
  /** Ce qui reste d'une récolte commencée (fractions). */
  enCours: number;
}
export interface Course { but: 'vendre' | 'acheter' | 'ravitailler' | 'outil' | 'livrer'; boutique: Boutique; quoi: IdObjet[]; raison: string; activite: string }

export const ROYAUME_DE = (h: Habitant): Royaume => h.p.royaume as Royaume;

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
    boutiques.push({ id: b.ref, nom: b.nom, royaume: roy, point: b.porte, stock: {}, caisse: 0, ...modele, marche: false, tenanciers: [] });
  }
  // Les marchés (l'étal du marchand d'État de chaque royaume ; au comptoir, l'étal de l'auberge).
  for (const d of t.decors.filter((d) => d.type === 'etal')) {
    const roy = (d.carte === 'comptoir' ? 'hors' : d.carte) as Royaume;
    if (boutiques.some((b) => b.marche && b.royaume === roy)) continue;
    const nom = roy === 'hors' ? "Le marché du comptoir" : `Le marché (${d.nom.toLowerCase()})`;
    boutiques.push({ id: `marche_${roy}`, nom, royaume: roy, point: [d.x, d.y + 0.35], stock: {}, caisse: 0, achete: TOUT, vend: TOUT, recettes: [], marche: true, tenanciers: [] });
  }
  // Qui tient quoi.
  for (const h of habitants) rattacherA(boutiques, h);
  // L'argent de départ : chaque boutique prend la moitié de la bourse de ses tenanciers ; le royaume avance de quoi faire tourner son marché.
  for (const b of boutiques) {
    if (b.marche && b.royaume !== 'hors') { const f = Math.min(E.fondsDuMarche, tresors[b.royaume]); tresors[b.royaume] -= f; b.caisse += f; }
    for (const h of b.tenanciers) { const k = Math.floor(h.eco.bourse / 2); h.eco.bourse -= k; b.caisse += k; }
  }
  const eco: Economie = { boutiques, tresors, prix: {}, heureVue: -1, journal: [], stats: {}, ponteJoueur: 0, besoins: [], annexes: [], gardeRecrute: new Set(), pouleChez: POULE.tenue_par };
  // Un peu de stock au départ : de quoi manger les premiers jours, et quelques besaces et outils au marché.
  // (Le monde ne démarre pas à vide : des réserves dans chaque boutique, et la matière à transformer.)
  const D = E.depart;
  for (const b of boutiques) {
    for (const r of b.recettes) {
      if (OBJETS[r.sortie].sorte === 'nourriture' && r.sortie !== 'biere') b.stock[r.sortie] = D.platsEnBoutique;
      for (const id of Object.keys(r.entrees) as IdObjet[]) b.stock[id] = D.matiereEnBoutique;
    }
    if (b.marche) {
      b.stock.besace = 2; b.stock.outil = 2; b.stock.arme = 1;
      const local: Partial<Record<Royaume, IdObjet>> = { plaines: 'pain', port: 'poisson', montagnes: 'mouton', hors: 'pain' };
      b.stock[local[b.royaume]!] = D.nourritureAuMarche;
    }
  }
  calculerPrix(eco);
  return eco;
}

const ETALS: Record<string, string> = { 'place des plaines': 'marche_plaines', 'place des montagnes': 'marche_montagnes', quai: 'marche_port' };
function rattacherA(boutiques: Boutique[], h: Habitant): void {
  for (const b of boutiques) { const i = b.tenanciers.indexOf(h); if (i >= 0) b.tenanciers.splice(i, 1); }
  const w = h.p.travail ?? '';
  const ids = [w, h.p.role === 'marchand' ? ETALS[w] : undefined, w === 'auberge_relais' ? 'marche_hors' : undefined];
  for (const id of ids) { const b = boutiques.find((x) => x.id === id); if (b) b.tenanciers.push(h); }
}
/** Quelqu'un change de place (v0.6) : il tient la boutique de sa nouvelle place, et plus l'ancienne. */
export const rattacher = (eco: Economie, h: Habitant): void => rattacherA(eco.boutiques, h);

/** L'état économique de départ d'un habitant (son sac, ses œufs, son outil). */
export function etatDeDepart(role: string, oeufs: number, outil: number, sansRien = false): EtatEco {
  const sac = nouveauSac(role === 'marchand' ? 'sac_marchand' : RECOLTE[role] || role === 'bandit' || role === 'herboriste' ? 'besace' : 'poches');
  // Chacun commence avec quelques repas en poche (le temps que l'économie se mette en route).
  if (!sansRien) ajouter(sac, 'pain', E.depart.repasEnPoche);
  return {
    sac, bourse: oeufs, faim: 100, forme: 1, joursAffame: 0, outil: { palier: outil, usure: E.dureeOutil[outil] ?? 0 }, mort: false,
    course: null, venduLe: -1, achatLe: -1, ravitailleLe: -1, livreLe: -1, livraisonPour: null, courseDepuis: 0, prixPaye: {}, enCours: 0,
  };
}

// ─── Les prix du jour (S7 : le jeu connaît les quantités et fixe les prix) ───
export function calculerPrix(eco: Economie): void {
  for (const r of ROYAUMES) {
    const p: Partial<Record<IdObjet, number>> = {};
    for (const id of TOUT) {
      let stock = 0;
      for (const b of eco.boutiques) if (b.royaume === r) stock += b.stock[id] ?? 0;
      const normal = OBJETS[id].sorte === 'nourriture' ? E.stockNormalNourriture : E.stockNormal;
      const f = Math.min(E.prixMax, Math.max(E.prixMin, (normal + 5) / (stock + 5)));
      p[id] = E.prixBase[id as keyof typeof E.prixBase] * f;
    }
    eco.prix[r] = p;
  }
}
/** La valeur du jour (pas encore arrondie) ; les prix, eux, sont toujours des œufs entiers (décidé : un œuf ne se coupe pas). */
export const prixDe = (eco: Economie, r: Royaume, id: IdObjet): number => eco.prix[r]?.[id] ?? E.prixBase[id as keyof typeof E.prixBase] ?? 0;
/** Ce que paie une boutique du royaume (au moins un œuf). */
export const achatDans = (eco: Economie, r: Royaume, id: IdObjet): number => Math.max(1, Math.round(prixDe(eco, r, id) * E.margeAchat));
/** Ce que demande une boutique du royaume (toujours plus que ce qu'elle paie). */
export const venteDans = (eco: Economie, r: Royaume, id: IdObjet): number => Math.max(achatDans(eco, r, id) + 1, Math.round(prixDe(eco, r, id) * E.margeVente));
export const prixAchat = (eco: Economie, b: Boutique, id: IdObjet): number => achatDans(eco, b.royaume, id);
export const prixVente = (eco: Economie, b: Boutique, id: IdObjet): number => venteDans(eco, b.royaume, id);

/** Vendre à une boutique (elle paie avec sa caisse, tant qu'elle peut). Rend combien ont été vendus. */
export function vendreA(eco: Economie, b: Boutique, sac: Sac, bourse: { bourse: number }, id: IdObjet, n: number): number {
  const prix = prixAchat(eco, b, id);
  // Une boutique n'achète que ce dont elle a besoin ; le marché, tant qu'il a de la place.
  const plafond = b.marche ? E.stockMaxMarche : E.besoinBoutique;
  const k = Math.min(n, compter(sac, id), prix > 0 ? Math.floor(b.caisse / prix + 1e-9) : 0, Math.max(0, plafond - (b.stock[id] ?? 0)));
  if (k <= 0) return 0;
  retirer(sac, id, k); b.stock[id] = (b.stock[id] ?? 0) + k;
  b.caisse -= k * prix; bourse.bourse += k * prix;
  return k;
}
/** Acheter à une boutique. Rend combien ont été achetés. */
export function acheterA(eco: Economie, b: Boutique, sac: Sac, bourse: { bourse: number }, id: IdObjet, n: number): number {
  const prix = prixVente(eco, b, id);
  const k = Math.min(n, b.stock[id] ?? 0, place(sac, id), prix > 0 ? Math.floor(bourse.bourse / prix + 1e-9) : n);
  if (k <= 0) return 0;
  b.stock[id]! -= k; ajouter(sac, id, k);
  bourse.bourse -= k * prix; b.caisse += k * prix;
  return k;
}

export const ouverte = (b: Boutique): boolean => b.tenanciers.some((h) => !h.eco.mort && h.intention && /boutique|travaille/.test(h.intention.activite) && !h.chemin.length);
const dist = (h: Habitant, p: Pt) => Math.hypot(h.x - p[0], h.y - p[1]);

/** Les courses : quand les créer (une mission, qui passe avant la journée). */
function prevoirCourses(eco: Economie, h: Habitant, heure: number, jour: number): void {
  const e = h.eco, p = h.p, il = p.genre === 'F' ? 'elle' : 'il', roy = ROYAUME_DE(h);
  if (e.course || e.mort) return;
  const recolte = p.role === 'bandit' ? RECOLTE_BANDITS[p.maison] ?? [] : RECOLTE[p.role] ?? (p.role === 'herboriste' ? [] : []);
  // Vendre sa récolte : en fin de journée de travail, ou quand le sac est plein.
  const aVendre = recolte.filter((id) => compter(e.sac, id) > 0);
  const plein = recolte.some((id) => placeEnGardantUneCase(e.sac, id) === 0);
  if (aVendre.length && (plein || (heure >= 17 && heure < 19 && e.venduLe !== jour))) {
    const r: Royaume = p.role === 'bandit' ? 'hors' : roy;
    // Ceux du comptoir (hors des royaumes, sauf les bandits) vendent au plus proche, où qu'il soit.
    const ici = (b: Boutique) => b.royaume === r || (roy === 'hors' && p.role !== 'bandit');
    const acheteurs = eco.boutiques.filter((b) => ici(b) && b.caisse >= 1
      && aVendre.some((id) => b.achete.includes(id) && (b.marche || (b.stock[id] ?? 0) < E.besoinBoutique)));
    acheteurs.sort((a, b) => (a.marche ? 1 : 0) - (b.marche ? 1 : 0) || dist(h, a.point) - dist(h, b.point));
    const b = acheteurs[0];
    if (b) {
      const quoi = aVendre.map((id) => OBJETS[id].nom).join(', ');
      e.course = { but: 'vendre', boutique: b, quoi: aVendre, activite: `va vendre (${b.nom})`,
        raison: `Quand ${plein ? `son sac est plein` : 'sa journée de travail finit'} · Si ${il} a de quoi vendre (${quoi}) · Alors ${il} va le vendre (${b.nom})` };
      e.venduLe = jour;
      return;
    }
  }
  // Se ravitailler : le matin, un tenancier va chercher ce qui manque à sa boutique.
  const sienne = eco.boutiques.find((b) => !b.marche && b.tenanciers[0] === h);
  if (sienne && heure >= 8 && heure < 11 && e.ravitailleLe !== jour) {
    e.ravitailleLe = jour;
    const manque = sienne.achete.filter((id) => (sienne.stock[id] ?? 0) < 15);
    const source = eco.boutiques.filter((b) => b !== sienne && b.royaume === sienne.royaume && manque.some((id) => b.vend.includes(id) && (b.stock[id] ?? 0) > 0));
    source.sort((a, b) => dist(h, a.point) - dist(h, b.point));
    // Sinon (personne n'en vend dans le royaume) : la boutique l'écrit sur l'ardoise (décidé : une commande est le « Sinon » d'une décision).
    for (const id of manque) if (!eco.boutiques.some((b) => b !== sienne && b.royaume === sienne.royaume && b.vend.includes(id) && (b.stock[id] ?? 0) > 0)) eco.besoins.push({ boutique: sienne, objet: id });
    if (manque.length && source[0] && sienne.caisse >= 100) {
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
    if (marche && surplus.length && marche.caisse >= 200) {
      for (const id of surplus) { const n = Math.min(Math.floor((fabrique.stock[id] ?? 0) / 2), place(e.sac, id)); fabrique.stock[id]! -= n; ajouter(e.sac, id, n); }
      e.course = { but: 'livrer', boutique: marche, quoi: surplus, activite: `livre au marché (${fabrique.nom})`,
        raison: `Quand c'est l'après-midi · Si ${fabrique.nom} a trop de ${surplus.map((id) => OBJETS[id].nom).join(', ')} · Alors ${il} en porte au marché` };
      e.livraisonPour = fabrique;
      return;
    }
  }
  // L'outil (décidé : il s'use, puis on travaille à la main) : en racheter un quand il est cassé ; et, avec de l'épargne, en prendre un meilleur (v0.8).
  if (recolte.length && p.role !== 'journalier' && e.outil.palier < 3 && heure >= 8 && heure < 17) {
    const casse = e.outil.palier === 0;
    const marge = (id: IdObjet, b: Boutique) => (casse ? prixVente(eco, b, id) + 100 : prixVente(eco, b, id) * (aLeTrait(h.vie.traits, 'économe') ? 2 : aLeTrait(h.vie.traits, 'dépensier') ? 5 : 3));
    const offres = (ici: (b: Boutique) => boolean) => eco.boutiques.filter(ici).flatMap((b) => OUTILS.filter((id) => (b.stock[id] ?? 0) > 0 && PALIER_OUTIL[id]! > e.outil.palier && (casse || REGLAGES.v08.outils) && e.bourse >= marge(id, b)).map((id) => ({ b, id })));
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
  // Une arme (v0.8, décidé : il faut une arme pour entrer dans la garde) : le journalier adulte qui voit le capitaine recruter va s'en acheter une.
  if (p.role === 'journalier' && eco.gardeRecrute.has(roy) && compter(e.sac, 'arme') === 0 && heure >= 8 && heure < 17 && e.bourse >= REGLAGES.economie.prixBase.arme * 2) {
    const v = eco.boutiques.filter((b) => b.royaume !== 'hors' && (b.stock.arme ?? 0) > 0 && e.bourse >= prixVente(eco, b, 'arme') + 200).sort((a, b) => dist(h, a.point) - dist(h, b.point));
    if (v[0]) {
      e.course = { but: 'outil', boutique: v[0], quoi: ['arme'], activite: `va acheter une épée (${v[0].nom})`, raison: `Quand le capitaine recrute · Si ${il} n'a pas d'arme et de quoi payer · Alors ${il} va en acheter une (${v[0].nom})` };
      return;
    }
  }
  // Le sac presque plein de choses qui ne servent pas (un héritage, une marchandise) : aller les vendre au marché (v0.8 ; sinon on ne peut plus acheter à manger).
  const libres = e.sac.cases.filter((c) => !c).length;
  const encombre = [...new Set(e.sac.cases.filter((c) => c && OBJETS[c.id].sorte !== 'nourriture' && c.id !== 'arme' && !recolte.includes(c.id) && p.role !== 'marchand').map((c) => c!.id))];
  if (REGLAGES.v08.desencombrer && libres <= 1 && encombre.length && heure >= 8 && heure < 19) {
    const marche = eco.boutiques.filter((b) => b.marche && (b.royaume === roy || roy === 'hors') && b.caisse > 0).sort((a, b) => dist(h, a.point) - dist(h, b.point))[0];
    if (marche) {
      e.course = { but: 'vendre', boutique: marche, quoi: encombre, activite: `va vendre ce qui l'encombre (${marche.nom})`, raison: `Quand son sac est plein · Si ${il} porte des choses qui ne lui servent pas · Alors ${il} va les vendre (${marche.nom})` };
      return;
    }
  }
  // Acheter à manger : après le travail, si les réserves baissent (décidé : on achète sa nourriture chez le cuisinier).
  const urgence = e.faim < E.urgence && !meilleurRepas(e.sac) && heure >= 7 && heure < 20;
  // Le cuisinier ne court pas acheter à manger : il mange ce qu'il fabrique (et il reste à son fourneau)… tant qu'il en reste.
  const cuisinier = eco.boutiques.some((b) => !b.marche && b.tenanciers.includes(h) && b.recettes.some((r) => OBJETS[r.sortie].nourrit && r.sortie !== 'biere' && (b.stock[r.sortie] ?? 0) > 0));
  if (!cuisinier && (urgence || (heure >= 18 && heure < 21 && e.achatLe !== jour && repasDansLeSac(e.sac) < E.reserveRepas + (aLeTrait(h.vie.traits, 'a connu la faim') ? REGLAGES.traits.reserveFaim : 0)))) {
    e.achatLe = jour;
    // La boutique la plus proche qui a de quoi manger : dans son royaume, ou tout près (en voyage, on mange où l'on est).
    const vendeurs = eco.boutiques.filter((b) => ((p.role === 'bandit' ? b.royaume === 'hors' : b.royaume === roy || roy === 'hors') || dist(h, b.point) < E.procheAilleurs)
      && b.vend.some((id) => OBJETS[id].nourrit && id !== 'biere' && (b.stock[id] ?? 0) > 0));
    // Sinon (plus rien à manger chez soi, et la faim presse) : la boutique la plus proche qui en a, où qu'elle soit.
    if (!vendeurs.length && urgence) vendeurs.push(...eco.boutiques.filter((b) => (p.role === 'bandit' ? b.royaume === 'hors' : true) && b.vend.some((id) => OBJETS[id].nourrit && id !== 'biere' && (b.stock[id] ?? 0) > 0)));
    vendeurs.sort((a, b) => dist(h, a.point) + (a.marche ? 2 : 0) - dist(h, b.point) - (b.marche ? 2 : 0));
    const b = vendeurs.find((b) => e.bourse >= Math.min(...b.vend.filter((id) => (b.stock[id] ?? 0) > 0 && OBJETS[id].nourrit).map((id) => prixVente(eco, b, id))));
    if (b) {
      e.course = { but: 'acheter', boutique: b, quoi: [], activite: `va acheter à manger (${b.nom})`,
        raison: urgence ? `Quand ${il} a faim · Si ${il} n'a plus rien à manger · Alors ${il} va en acheter (${b.nom})`
          : `Quand sa journée finit · Si ${il} n'a presque plus rien à manger · Alors ${il} va en acheter (${b.nom})` };
    }
  }
}

/** Faire la course, une fois arrivé. */
function faireCourse(eco: Economie, h: Habitant): void {
  const e = h.eco, c = e.course!, b = c.boutique;
  if (c.but === 'vendre') for (const id of c.quoi) vendreA(eco, b, e.sac, e, id, compter(e.sac, id));
  else if (c.but === 'livrer' && e.livraisonPour) {
    // L'argent va à la boutique ; ce que le marché ne prend pas y retourne.
    const caisse = { bourse: 0 };
    for (const id of c.quoi) { vendreA(eco, b, e.sac, caisse, id, compter(e.sac, id)); const reste = retirer(e.sac, id, compter(e.sac, id)); e.livraisonPour.stock[id] = (e.livraisonPour.stock[id] ?? 0) + reste; }
    e.livraisonPour.caisse += caisse.bourse; e.livraisonPour = null;
  }
  else if (c.but === 'outil') {
    const id = c.quoi[0] ?? 'outil', p = PALIER_OUTIL[id];
    // L'outil se prend en main tout de suite (l'ancien, usé, est laissé) ; l'arme reste dans le sac.
    if (acheterA(eco, b, e.sac, e, id, 1) && p) { retirer(e.sac, id, 1); e.outil = { palier: p, usure: E.dureeOutil[p] }; }
  } else if (c.but === 'acheter') {
    // Le meilleur repas qu'on peut se payer, jusqu'à en avoir assez.
    const choix = b.vend.filter((id) => OBJETS[id].nourrit && id !== 'biere').sort((x, y) => OBJETS[y].nourrit! - OBJETS[x].nourrit!);
    let achete = 0;
    for (const id of choix) {
      const manque = E.achatRepas + (aLeTrait(h.vie.traits, 'a connu la faim') ? REGLAGES.traits.reserveFaim : 0) - repasDansLeSac(e.sac);
      if (manque <= 0) break;
      achete += acheterA(eco, b, e.sac, e, id, manque);
    }
    // Plus rien ici (d'autres sont passés avant) : on ira ailleurs.
    if (!achete) e.achatLe = -1;
  } else if (c.but === 'ravitailler') {
    const sienne = eco.boutiques.find((x) => !x.marche && x.tenanciers[0] === h);
    if (sienne) for (const id of c.quoi) {
      if (!b.vend.includes(id)) continue;
      // La boutique paie (le tenancier porte l'argent et la marchandise).
      const porte = { bourse: Math.floor(Math.min(sienne.caisse * 0.6, 3000)) }; sienne.caisse -= porte.bourse;
      const n = acheterA(eco, b, e.sac, porte, id, 40);
      sienne.caisse += porte.bourse;
      if (n) { retirer(e.sac, id, n); sienne.stock[id] = (sienne.stock[id] ?? 0) + n; }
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
  for (const c of [...e.sac.cases]) {
    if (!c || c.id === 'pain' || garde.has(c.id)) continue;
    const paye = e.prixPaye[c.id] ?? 0;
    // Il ne revend qu'avec un bénéfice… sauf s'il n'a plus de quoi manger (alors il vend à perte).
    const besoin = e.bourse < E.paie && repasDansLeSac(e.sac) < E.reserveRepas + (aLeTrait(h.vie.traits, 'a connu la faim') ? REGLAGES.traits.reserveFaim : 0);
    if (besoin || prixAchat(eco, r, c.id) >= paye * (1 + E.margeMarchand / 2)) vendreA(eco, r, e.sac, e, c.id, c.n);
  }
  const budget = { bourse: Math.floor(Math.max(0, e.bourse - E.paie * 3) * 0.5) };
  e.bourse -= budget.bourse;
  const gains = TOUT.filter((id) => (r.stock[id] ?? 0) > 0).map((id) => {
    const ailleurs = Math.max(...ROYAUMES.filter((x) => x !== r.royaume).map((x) => achatDans(eco, x, id)));
    return { id, gain: ailleurs - prixVente(eco, r, id) };
  }).filter((g) => g.gain > E.margeMarchand * prixVente(eco, r, g.id)).sort((a, b) => b.gain / prixVente(eco, r, b.id) - a.gain / prixVente(eco, r, a.id));
  for (const g of gains.slice(0, 3)) if (acheterA(eco, r, e.sac, budget, g.id, Math.min(60, placeEnGardantUneCase(e.sac, g.id)))) e.prixPaye[g.id] = prixVente(eco, r, g.id);
  e.bourse += budget.bourse;
  // Et de quoi manger pour la route.
  for (const id of ['pain', 'plat_poisson', 'plat_mouton', 'mouton', 'poisson'] as IdObjet[]) if (repasDansLeSac(e.sac) < E.achatRepas) acheterA(eco, r, e.sac, e, id, E.achatRepas);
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
    if (e.mort) continue;
    // La faim. Les bandits ne souffrent pas de la faim (décidé) : ils mangent, mais ne descendent jamais sous un plancher.
    {
      e.faim = Math.max(h.p.role === 'bandit' ? E.plancherBandits : 0, e.faim - E.faimParJour * facteurFaim(h.vie.traits) * jourDt);
      if (e.faim < E.mangerSous) { const id = manger(e); if (id) compte(eco, `mangé ${id} ${h.p.royaume}`, 1); else mangerChezLesSiens(eco, h, habitants); }
      if (e.faim <= 0) {
        e.joursAffame += jourDt; e.forme = Math.max(0.2, e.forme - 0.4 * jourDt);
        if (e.joursAffame >= 1) ajouterTrait(h.vie.traits, 'a connu la faim');
        if (e.joursAffame >= E.joursAvantMort) { e.mort = true; e.course = null; eco.journal.push(`jour ${jour} : ${h.p.prenom} ${h.p.nom} est mort de faim (${h.p.role}, ${h.p.royaume})`); continue; }
      } else { e.joursAffame = Math.max(0, e.joursAffame - jourDt); e.forme = Math.min(1, e.forme + 0.5 * jourDt); }
    }
    // Récolter, au travail.
    const act = h.intention?.activite ?? '';
    const auTravail = !h.chemin.length && !e.course && (act.startsWith('travaille') || act === 'cueille en forêt' || act.startsWith('ramasse'));
    const recolte = h.p.role === 'bandit' ? RECOLTE_BANDITS[h.p.maison] : act === 'cueille en forêt' ? ['herbes', 'lin'] as IdObjet[] : h.vie.commande && act.startsWith('ramasse') ? [h.vie.commande.objet] : RECOLTE[h.p.role];
    if (auTravail && recolte) {
      const pal = h.p.role === 'journalier' || act.startsWith('ramasse') ? 0 : e.outil.palier;
      const heures = dt / (REGLAGES.dureeJournee / 24);
      for (const id of recolte) {
        const qte = (E.recolte[id] ?? 1) * E.palier[pal] * e.forme * facteurTravail(h.vie.traits, h.p.role) * heures;
        e.enCours += qte;
        const n = Math.floor(e.enCours);
        if (n > 0) { e.enCours -= n; compte(eco, `récolté ${id}`, ajouter(e.sac, id, Math.min(n, placeEnGardantUneCase(e.sac, id)))); }
      }
      if (pal > 0 && h.p.role !== 'journalier') { e.outil.usure -= heures; if (e.outil.usure <= 0) e.outil = { palier: 0, usure: 0 }; }
      // La pratique : à force de travailler, on devient habile (v0.7).
      if (h.p.role !== 'bandit' && !act.startsWith('ramasse')) pratiquer(h.vie.traits, h.vie.pratique, h.p.role, heures);
    }
    // L'herboriste revient de sa tournée : il dépose sa cueillette dans sa boutique.
    if (h.p.role === 'herboriste' && act.startsWith('tient boutique')) {
      const b = eco.boutiques.find((x) => x.id === h.p.travail);
      if (b) for (const id of ['herbes', 'lin'] as IdObjet[]) { const n = retirer(e.sac, id, compter(e.sac, id)); if (n) b.stock[id] = (b.stock[id] ?? 0) + n; }
    }
    // Une course ne dure pas la nuit, ni plus de quelques heures : sinon on l'abandonne (et on rentre).
    const hp = (heure + h.decalage + 24) % 24;
    // (Pour manger, quand on a faim, on va jusqu'au bout : la boutique peut être dans un autre royaume.)
    const maxCourse = e.course?.but === 'acheter' && e.faim < E.urgence ? E.dureeMaxCourseFaim : E.dureeMaxCourse;
    if (e.course && (hp >= E.finDesCourses || hp < 6 || horloge.t - e.courseDepuis > maxCourse * REGLAGES.dureeJournee / 24)) e.course = null;
    const avant = e.course;
    prevoirCourses(eco, h, hp, jour);
    if (e.course && e.course !== avant) e.courseDepuis = horloge.t;
    if (e.course && !h.chemin.length && !h.aCalculer && dist(h, e.course.boutique.point) < 0.6 && h.intention?.activite === e.course.activite) faireCourse(eco, h);
  }
  // Chaque heure : les boutiques transforment, paient leurs tenanciers ; et les événements du jour.
  const heureAbs = Math.floor(horloge.t / (REGLAGES.dureeJournee / 24));
  if (heureAbs === eco.heureVue) return;
  eco.heureVue = heureAbs;
  const h24 = heureAbs % 24;
  for (const b of eco.boutiques) {
    const la = b.tenanciers.filter((h) => !h.eco.mort && dist(h, b.point) < 1.5 && /boutique|travaille/.test(h.intention?.activite ?? ''));
    // Chacun transforme selon ses traits (habile, travailleur…), et y gagne de la pratique.
    const presents = la.reduce((s, h) => s + facteurTravail(h.vie.traits, h.p.role), 0);
    for (const h of la) pratiquer(h.vie.traits, h.vie.pratique, h.p.role, 1);
    for (let k = 0; k < Math.round(presents * E.transformation); k++) {
      const r = b.recettes.find((r) => (b.stock[r.sortie] ?? 0) < r.plafond && Object.entries(r.entrees).every(([id, n]) => (b.stock[id as IdObjet] ?? 0) >= n!));
      if (!r) break;
      for (const [id, n] of Object.entries(r.entrees)) b.stock[id as IdObjet]! -= n!;
      b.stock[r.sortie] = (b.stock[r.sortie] ?? 0) + 1;
      compte(eco, `fabriqué ${r.sortie} ${b.royaume}`, 1);
    }
    // Le soir, la boutique paie ses tenanciers (une part de ce qu'elle a gagné, en gardant de quoi acheter).
    if (h24 === 19 && b.tenanciers.length) {
      const part = Math.floor(Math.min(E.paie * 2, (Math.max(0, b.caisse - E.reserveBoutique) * 0.5) / b.tenanciers.length));
      if (part > 0) for (const h of b.tenanciers) if (!h.eco.mort) { h.eco.bourse += part; b.caisse -= part; }
      // Sinon (la boutique n'a pas de quoi), le trésor paie l'artisan ou le tavernier (v0.8, provisoire : en attendant que sa boutique tourne).
      if (REGLAGES.v08.payeArtisans && part < E.paieJournalier && !b.marche && b.royaume !== 'hors') for (const h of b.tenanciers) if (!h.eco.mort && ARTISANS.has(h.p.role)) {
        const k = Math.min(E.paieJournalier, eco.tresors[b.royaume]); eco.tresors[b.royaume] -= k; h.eco.bourse += k;
      }
    }
  }
  if (h24 % 3 === 0) calculerPrix(eco);
  // Le soir, à la taverne, on boit une bière (c'est ce qui fait vivre la taverne, avec les chambres, v0.6).
  if (h24 === 20) for (const h of habitants) {
    // L'économe ne boit pas sa paie (v0.7).
    if (h.eco.mort || !(h.intention?.activite ?? '').startsWith('le soir') || aLeTrait(h.vie.traits, 'économe')) continue;
    const t = eco.boutiques.find((b) => !b.marche && b.vend.includes('biere') && dist(h, b.point) < 1.5 && !b.tenanciers.includes(h));
    if (t && acheterA(eco, t, h.eco.sac, h.eco, 'biere', 1)) { retirer(h.eco.sac, 'biere', 1); h.eco.faim = Math.min(100, h.eco.faim + OBJETS.biere.nourrit!); }
  }
  // La poule pond chaque matin, dans le trésor du royaume qui la tient (décidé ; combien : un réglage, avec les œufs du départ c'est ce qui équilibre l'économie).
  if (h24 === 6) {
    // Personne ne la tient (« royaume:… ») : elle pond au trésor de ce royaume.
    // V1 : elle pond chez qui la tient (décidé) : un roi, au trésor ; le joueur, dans sa bourse ; les autres, dans leur bourse.
    if (eco.pouleChez.startsWith('royaume:')) eco.tresors[eco.pouleChez.slice(8)] += E.ponte;
    else if (eco.pouleChez === 'joueur') eco.ponteJoueur += E.ponte;
    else {
      const qui = habitants.find((h) => h.p.id === eco.pouleChez);
      if (qui && qui.p.role === 'noblesse' && qui.p.royaume !== 'hors') eco.tresors[qui.p.royaume] += E.ponte; // (même le matin où il meurt : la poule pond)
      else if (qui) qui.eco.bourse += E.ponte;
    }
  }
  // Le marché du royaume est celui du marchand d'État : chaque matin, le trésor le renfloue (provisoire, en attendant l'intendant, v0.8).
  if (h24 === 7) for (const b of eco.boutiques) if (b.marche && b.royaume !== 'hors' && b.caisse < E.fondsDuMarche) {
    const k = Math.floor(Math.min(E.fondsDuMarche - b.caisse, eco.tresors[b.royaume] * 0.3)); b.caisse += k; eco.tresors[b.royaume] -= k;
  }
  // Le marchand d'État fait venir de quoi manger (v0.8, provisoire) : quand le marché du royaume en manque, il en achète
  // (avec sa caisse) sur les marchés des autres royaumes, au prix de là-bas.
  if (h24 === 8 && REGLAGES.v08.importer) for (const b of eco.boutiques) if (b.marche && b.royaume !== 'hors') {
    const NOURR: IdObjet[] = ['pain', 'plat_poisson', 'plat_mouton', 'poisson', 'mouton'];
    let manque = E.importSous - NOURR.reduce((s, id) => s + (b.stock[id] ?? 0), 0);
    for (const autre of eco.boutiques.filter((x) => x !== b && x.royaume !== b.royaume && x.marche)) for (const id of NOURR) {
      if (manque <= 0) break;
      const dispo = Math.max(0, (autre.stock[id] ?? 0) - E.importSous), prix = prixVente(eco, autre, id);
      const n = Math.min(manque, dispo, Math.floor(b.caisse / Math.max(1, prix)));
      if (n <= 0) continue;
      autre.stock[id]! -= n; b.stock[id] = (b.stock[id] ?? 0) + n; b.caisse -= n * prix; autre.caisse += n * prix; manque -= n;
      compte(eco, `importé ${id} ${b.royaume}`, n);
    }
  }
  // Le trésor qui déborde (décidé : les chantiers du roi remettent l'or en circulation) : chaque matin, une part de ce qui
  // dépasse va au marché du royaume, qui achète davantage (provisoire, en attendant les vrais chantiers, v0.8).
  if (h24 === 7) for (const b of eco.boutiques) if (b.marche && b.royaume !== 'hors' && eco.tresors[b.royaume] > E.tresorQuiDeborde && b.caisse < 10 * E.fondsDuMarche) {
    const k = Math.floor((eco.tresors[b.royaume] - E.tresorQuiDeborde) * 0.1); eco.tresors[b.royaume] -= k; b.caisse += k;
  }
  // Les chantiers du roi (provisoire, en attendant les vrais chantiers, v0.8) : chaque jour, le royaume emploie une part
  // du bois, de la pierre, du fer, de la laine et du lin de son marché. C'est ce qui fait vivre bûcherons, carriers et mineurs.
  if (h24 === 12) for (const b of eco.boutiques) if (b.marche && b.royaume !== 'hors') {
    for (const id of ['buche', 'pierre', 'minerai', 'laine', 'lin'] as IdObjet[]) b.stock[id] = Math.floor((b.stock[id] ?? 0) * (1 - E.chantiersDuRoi));
  }
  // La paie du matin (décidé : le trésor paie la garde chaque matin).
  if (h24 === 7) for (const h of habitants) {
    if (h.eco.mort || !PAYES.has(h.p.role)) continue;
    // Les chantiers du roi n'emploient que des journaliers adultes (v0.8 : un enfant aide sa famille).
    if (h.p.role === 'journalier' && (horloge.t / REGLAGES.dureeJournee - h.vie.naissance) / REGLAGES.vie.anneeEnJours < REGLAGES.vie.ageCouple) continue;
    // Un royaume riche paie mieux (v0.8, provisoire : c'est ce qui remet en circulation l'or que la poule fait entrer).
    const t = eco.tresors[h.p.royaume], genereux = Math.min(E.paieMax, 1 + Math.max(0, t - E.tresorRiche) / E.tresorRiche);
    const k = Math.min(Math.floor((h.p.role === 'journalier' ? E.paieJournalier : E.paie) * genereux), t);
    eco.tresors[h.p.royaume] -= k; h.eco.bourse += k;
  }
  // L'impôt, en fin de semaine (décidé : on donne ce qu'on a ; provisoire : prélevé d'un coup).
  const jourAbs = Math.floor(heureAbs / 24) + 1;
  if (h24 === 20 && jourAbs % 5 === 0) {
    const taux: Record<string, number> = {};
    for (const r of ROYAUMES) taux[r] = tauxImpot(habitants, r);
    for (const h of habitants) {
      if (h.eco.mort) continue;
      // v0.8 : l'intendant passe chez les gens (sa tournée, dans la société) ; ici, seulement le comptoir et les boutiques.
      if (eco.tourneeImpot && h.p.royaume !== 'hors') continue;
      // Au comptoir, pas d'impôt, mais la cotisation de la guilde pour ses marchands (provisoire, v0.8 : l'échelle de la guilde).
      if (h.p.royaume === 'hors') { if (h.p.role === 'marchand') { const k = Math.floor(h.eco.bourse * E.cotisation); h.eco.bourse -= k; eco.tresors.hors += k; } continue; }
      const k = Math.floor(h.eco.bourse * taux[h.p.royaume]); h.eco.bourse -= k; eco.tresors[h.p.royaume] += k;
    }
    for (const b of eco.boutiques) if (!b.marche && b.royaume !== 'hors') { const k = Math.floor(b.caisse * taux[b.royaume]); b.caisse -= k; eco.tresors[b.royaume] += k; }
  }
}

/** Le taux de l'impôt d'un royaume (décidé : il baisse si le peuple est pauvre, monte s'il est riche). */
export function tauxImpot(habitants: Habitant[], r: string): number {
  const gens = habitants.filter((h) => !h.eco.mort && h.p.royaume === r);
  const moyenne = gens.reduce((a, h) => a + h.eco.bourse, 0) / Math.max(1, gens.length);
  return E.impot * Math.min(2, Math.max(0.5, moyenne / E.bourseNormale));
}

const compte = (eco: Economie, k: string, n: number) => { eco.stats[k] = (eco.stats[k] ?? 0) + n; };

/** Sans rien dans son sac : le cuisinier (et le tavernier) mange ce qu'il a en boutique ; un enfant, ce qu'ont ses parents. */
function mangerChezLesSiens(eco: Economie, h: Habitant, habitants: Habitant[]): void {
  const e = h.eco;
  for (const b of eco.boutiques) {
    if (!b.tenanciers.includes(h)) continue;
    const id = b.vend.filter((x) => OBJETS[x].nourrit && x !== 'biere' && (b.stock[x] ?? 0) > 0).sort((x, y) => OBJETS[y].nourrit! - OBJETS[x].nourrit!)[0];
    if (id) { b.stock[id]! -= 1; e.faim = Math.min(100, e.faim + OBJETS[id].nourrit!); return; }
  }
  if (!h.p.maison.startsWith('maison_')) return;
  for (const o of habitants) {
    if (o === h || o.eco.mort || o.p.maison !== h.p.maison) continue;
    const id = meilleurRepas(o.eco.sac);
    if (id) { retirer(o.eco.sac, id, 1); e.faim = Math.min(100, e.faim + OBJETS[id].nourrit!); return; }
  }
}

/** Manger le meilleur repas du sac. */
export function manger(e: { sac: Sac; faim: number }): IdObjet | null {
  const id = meilleurRepas(e.sac);
  if (!id) return null;
  retirer(e.sac, id, 1);
  e.faim = Math.min(100, e.faim + OBJETS[id].nourrit!);
  return id;
}

/** La course en cours devient l'intention (une mission passe avant la journée). */
export function intentionDeCourse(h: Habitant): { activite: string; bulle: string; raison: string; vers: Pt[]; tournee: boolean } | null {
  const c = h.eco.course;
  if (!c) return null;
  return { activite: c.activite, bulle: c.but === 'vendre' || c.but === 'livrer' ? '💰' : c.but === 'acheter' ? '🛒' : '📦', raison: c.raison, vers: [c.boutique.point], tournee: false };
}

/** Où est l'or (le diagnostic, décidé) : trésors, boutiques, bourses par royaume. */
export function ouEstLOr(eco: Economie, habitants: Habitant[]): Record<string, number> {
  const r: Record<string, number> = {};
  for (const k of ROYAUMES) {
    r[`trésor ${k}`] = eco.tresors[k];
    r[`boutiques ${k}`] = eco.boutiques.filter((b) => b.royaume === k).reduce((a, b) => a + b.caisse, 0);
    r[`bourses ${k}`] = habitants.filter((h) => h.p.royaume === k && h.p.role !== 'bandit').reduce((a, h) => a + h.eco.bourse, 0);
  }
  r['bandits'] = habitants.filter((h) => h.p.role === 'bandit').reduce((a, h) => a + h.eco.bourse, 0);
  r['chantiers'] = eco.annexes.reduce((a, b) => a + b.caisse, 0);
  return r;
}
