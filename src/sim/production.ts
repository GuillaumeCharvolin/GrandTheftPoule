// Ce que produit l'île (après les tests de la V1, décidé) : les recettes, qui récolte quoi, et surtout les chiffres qui en
// découlent. On ne fixe pas les rendements ni les prix à la main : on part des besoins (tant d'habitants mangent tant par jour,
// tant de récoltants pour le faire ; tant d'outils s'usent, tant d'épées, tant de chantiers…) et l'on en déduit :
//  · le rendement de chaque récolte (de quoi couvrir le besoin, « tranquille » : un peu plus) ;
//  · le prix de base de chaque chose (une journée de récolte vendue rapporte une journée de travail ; une chose fabriquée vaut
//    ses matières, plus le travail de l'artisan).
// Les seuls chiffres posés à la main sont dans reglages.ts (economie.besoins) : la valeur d'une journée, la faim, l'aisance…
import { PNJ } from './donnees';
import { OBJETS, type IdObjet } from './objets';
import { REGLAGES } from './reglages';

const E = REGLAGES.economie, B = E.besoins;

/** Une transformation : ce qu'il faut, ce qu'on obtient (une recette de cuisine, ou un outil) ; la boutique en garde au plus… */
export interface Recette { entrees: Partial<Record<IdObjet, number>>; sortie: IdObjet; plafond: number }
export interface Modele { achete: IdObjet[]; vend: IdObjet[]; recettes: Recette[] }

/** Ce que chaque sorte de lieu achète, vend et fabrique (S2, S3 ; décidé : un cuisinier par royaume, les outils dans les plaines). */
export const MODELES: Record<string, Modele> = {
  // Le meunier moud le blé (une gerbe, un sac de farine) et fait le pain (décidé : farine + farine).
  moulin: { achete: ['ble'], vend: ['pain', 'farine'], recettes: [{ entrees: { farine: 2 }, sortie: 'pain', plafond: 60 }, { entrees: { ble: 1 }, sortie: 'farine', plafond: 30 }] },
  herboristerie: {
    achete: ['poisson', 'herbes', 'lin'], vend: ['plat_poisson', 'herbes', 'lin', 'potion'],
    recettes: [{ entrees: { poisson: 1, herbes: 1 }, sortie: 'plat_poisson', plafond: 60 }, { entrees: { herbes: 4 }, sortie: 'potion', plafond: 6 }],
  },
  tissage: {
    achete: ['mouton', 'herbes', 'lin'], vend: ['plat_mouton', 'mouton', 'besace'],
    recettes: [{ entrees: { mouton: 1, herbes: 1 }, sortie: 'plat_mouton', plafond: 60 }, { entrees: { lin: 6 }, sortie: 'besace', plafond: 3 }],
  },
  // L'outilleur (décidé : dans les plaines) : trois paliers (bois < bois + pierre < bois + pierre + fer).
  atelier: {
    achete: ['buche', 'pierre', 'minerai'], vend: ['outil', 'outil_pierre', 'outil_fer'],
    recettes: [{ entrees: { buche: 3 }, sortie: 'outil', plafond: 8 }, { entrees: { buche: 2, pierre: 2 }, sortie: 'outil_pierre', plafond: 5 }, { entrees: { buche: 1, pierre: 1, minerai: 2 }, sortie: 'outil_fer', plafond: 3 }],
  },
  // L'armurier (décidé : au port) : les armes (il faut une arme pour entrer dans la garde).
  forge: { achete: ['buche', 'minerai'], vend: ['arme'], recettes: [{ entrees: { buche: 1, minerai: 2 }, sortie: 'arme', plafond: 6 }] },
  taverne: { achete: ['ble', 'pain', 'plat_poisson', 'plat_mouton'], vend: ['pain', 'plat_poisson', 'plat_mouton', 'biere'], recettes: [{ entrees: { ble: 1 }, sortie: 'biere', plafond: 15 }] },
};
MODELES.auberge = MODELES.taverne;
/** Qui travaille dans chaque sorte d'atelier. */
const ARTISANS: Record<string, string> = { moulin: 'meunier', herboristerie: 'herboriste', tissage: 'tisserand', atelier: 'outilleur', forge: 'armurier', taverne: 'tavernier' };

/** Les recettes que tout le monde peut faire soi-même (décidé : lentement ; le spécialiste, à son atelier, plus vite). */
export const RECETTES: { metier: string; atelier: string; entrees: Partial<Record<IdObjet, number>>; sortie: IdObjet }[] = [
  ...MODELES.moulin.recettes.map((r) => ({ metier: 'meunier', atelier: 'moulin', ...r })),
  ...MODELES.herboristerie.recettes.map((r) => ({ metier: 'herboriste', atelier: 'herboristerie', ...r })),
  ...MODELES.tissage.recettes.map((r) => ({ metier: 'tisserand', atelier: 'tissage', ...r })),
  ...MODELES.atelier.recettes.map((r) => ({ metier: 'outilleur', atelier: 'atelier', ...r })),
  ...MODELES.forge.recettes.map((r) => ({ metier: 'armurier', atelier: 'forge', ...r })),
].map(({ metier, atelier, entrees, sortie }) => ({ metier, atelier, entrees, sortie }));

/** Ce que chacun récolte à son travail (S2). (La laine attend les vêtements, V2 : personne n'en a besoin.) */
export const RECOLTE: Record<string, IdObjet[]> = {
  fermier: ['ble'], 'bûcheron': ['buche'], carrier: ['pierre'], mineur: ['minerai'], berger: ['mouton'], 'pêcheur': ['poisson'],
  journalier: ['buche'],
};
export const RECOLTE_BANDITS: Record<string, IdObjet[]> = { camp_lac: ['poisson'], camp_foret: ['herbes'], camp_montagne: ['mouton'] };
/** L'herboriste cueille en forêt le matin (décidé), puis tient boutique. */
export const CUEILLETTE: IdObjet[] = ['herbes', 'lin'];

// ─── Les besoins de l'île (au départ, d'après pnj.json) ───
const vivants = PNJ;
const combien = (f: (p: (typeof PNJ)[number]) => boolean) => vivants.filter(f).length;
const popDe = (r: string) => combien((p) => p.royaume === r && p.role !== 'bandit');
const banditsDe = (camp: string) => combien((p) => p.role === 'bandit' && p.maison === camp);
const nourrit = (id: IdObjet) => OBJETS[id].nourrit ?? 1;
const recetteDe = (id: IdObjet) => Object.values(MODELES).flatMap((m) => m.recettes).find((r) => r.sortie === id);

/** Ce qu'un royaume récolte lui-même. */
function recolteLocale(r: string): Set<IdObjet> {
  const ici = new Set<IdObjet>();
  for (const p of vivants) if (p.royaume === r && p.role !== 'bandit') for (const id of p.role === 'herboriste' ? CUEILLETTE : RECOLTE[p.role] ?? []) ici.add(id);
  return ici;
}
/** Le meilleur repas qu'un royaume sait faire seul : une recette de ses cuisiniers dont il récolte tout, sinon ce qu'il récolte de mangeable. */
function repasDe(r: string): IdObjet {
  const ici = recolteLocale(r), metiers = new Set(vivants.filter((p) => p.royaume === r).map((p) => p.role));
  const faisables = Object.entries(ARTISANS).filter(([, role]) => metiers.has(role)).flatMap(([at]) => MODELES[at].recettes)
    .filter((x) => OBJETS[x.sortie].nourrit && x.sortie !== 'biere' && toutLocal(x.sortie, ici));
  const crus = [...ici].filter((id) => OBJETS[id].nourrit);
  return [...faisables.map((x) => x.sortie), ...crus].sort((a, b) => nourrit(b) - nourrit(a))[0] ?? 'pain';
}
/** Tout ce qu'il faut (en remontant les recettes) se récolte ici. */
function toutLocal(id: IdObjet, ici: Set<IdObjet>): boolean {
  const r = recetteDe(id);
  return r ? Object.keys(r.entrees).every((e) => toutLocal(e as IdObjet, ici)) : ici.has(id);
}

/** Ce qu'on consomme chaque jour sur l'île, en choses finies (repas, outils, épées…). */
function demandeDuJour(): Partial<Record<IdObjet, number>> {
  const F = E.faimParJour, d: Partial<Record<IdObjet, number>> = {};
  const plus = (id: IdObjet, n: number) => { d[id] = (d[id] ?? 0) + n; };
  // Décidé : chaque royaume peut se nourrir avec ce qu'il a. On compte donc, pour chacun, le meilleur repas qu'il sait faire
  // avec ses seules ressources (le commerce ne fait qu'améliorer l'ordinaire) ; les bandits mangent leur pêche ou leurs moutons
  // (ceux de la forêt vendent leurs herbes et achètent leur pain au comptoir).
  for (const r of ['plaines', 'port', 'montagnes']) plus(repasDe(r), (popDe(r) * F) / nourrit(repasDe(r)));
  plus('pain', ((popDe('hors') + banditsDe('camp_foret')) * F) / nourrit('pain'));
  for (const camp of ['camp_lac', 'camp_montagne']) for (const id of RECOLTE_BANDITS[camp]) if (OBJETS[id].nourrit) plus(id, (banditsDe(camp) * F) / nourrit(id));
  plus('biere', vivants.length * B.bieresParPersonne);
  plus('potion', B.potionsParJour);
  plus('besace', B.besacesParJour);
  // Les outils s'usent (tous ceux qui récoltent en ont un) ; les épées de la garde aussi.
  const outilles = combien((p) => !!RECOLTE[p.role] && p.role !== 'journalier') + combien((p) => p.role === 'herboriste' || p.role === 'bandit');
  plus('outil', (outilles * B.heuresDeTravail) / E.dureeOutil[1]);
  plus('arme', combien((p) => p.role === 'garde') / E.dureeArme);
  return d;
}

/** Les matières brutes qu'il faut pour `q` choses `id` (en remontant les recettes). */
function brut(id: IdObjet, q: number, acc: Partial<Record<IdObjet, number>>): void {
  const r = recetteDe(id);
  if (!r) { acc[id] = (acc[id] ?? 0) + q; return; }
  for (const [e, k] of Object.entries(r.entrees)) brut(e as IdObjet, q * k!, acc);
}

/** Les heures de récolte de l'île, par matière (un récoltant à la journée ; l'herboriste, le matin seulement). */
function heuresDeRecolte(royaume?: string): Partial<Record<IdObjet, number>> {
  const h: Partial<Record<IdObjet, number>> = {};
  for (const p of vivants) {
    if (royaume && (p.royaume !== royaume || p.role === 'bandit')) continue;
    const sorte = p.role === 'bandit' ? RECOLTE_BANDITS[p.maison] : p.role === 'herboriste' ? CUEILLETTE : p.role !== 'journalier' ? RECOLTE[p.role] : undefined;
    for (const id of sorte ?? []) h[id] = (h[id] ?? 0) + (p.role === 'herboriste' ? B.heuresDeCueillette : B.heuresDeTravail);
  }
  return h;
}

/** Le calcul (une fois, au chargement) : besoins → rendements → prix. */
function calibrer() {
  const demande = demandeDuJour();
  const besoin: Partial<Record<IdObjet, number>> = {};
  for (const [id, q] of Object.entries(demande)) brut(id as IdObjet, q!, besoin);
  // Les chantiers (les maisons qu'on agrandit, les places, les ouvrages) : en moyenne, tant par jour.
  const CH = REGLAGES.chantiers, sortes = [CH.agrandir2, CH.agrandir3, CH.place, CH.ouvrage];
  for (const s of sortes) for (const [id, n] of Object.entries(s.matieres)) besoin[id as IdObjet] = (besoin[id as IdObjet] ?? 0) + (n! * B.chantiersParJour) / sortes.length;
  const heures = heuresDeRecolte();
  // Le rendement (par heure, avec un outil de bois) : de quoi couvrir le besoin, avec un peu d'aisance ; et, pour ce qui se mange,
  // de quoi nourrir chaque royaume avec ses seuls récoltants (décidé : chaque royaume peut se nourrir).
  const rendement: Partial<Record<IdObjet, number>> = {};
  for (const [id, h] of Object.entries(heures)) rendement[id as IdObjet] = ((besoin[id as IdObjet] ?? 0) * B.aisance) / h!;
  for (const r of ['plaines', 'port', 'montagnes']) {
    const local: Partial<Record<IdObjet, number>> = {};
    const repas = repasDe(r);
    brut(repas, (popDe(r) * E.faimParJour) / nourrit(repas), local);
    const hLocales = heuresDeRecolte(r);
    for (const [id, q] of Object.entries(local)) if (hLocales[id as IdObjet]) rendement[id as IdObjet] = Math.max(rendement[id as IdObjet] ?? 0, (q! * B.aisance) / hLocales[id as IdObjet]!);
  }
  // Le prix d'une matière brute : ce que le besoin rapporte doit faire vivre ceux qui la récoltent (une journée chacun).
  const prix: Partial<Record<IdObjet, number>> = {};
  for (const id of Object.keys(heures) as IdObjet[]) {
    // (celui qui récolte deux choses partage sa journée entre elles ; l'herboriste ne cueille que le matin)
    let journees = 0;
    for (const p of vivants) {
      const sorte = p.role === 'bandit' ? RECOLTE_BANDITS[p.maison] : p.role === 'herboriste' ? CUEILLETTE : p.role !== 'journalier' ? RECOLTE[p.role] : undefined;
      if (sorte?.includes(id)) journees += (p.role === 'herboriste' ? B.heuresDeCueillette / B.heuresDeTravail : 1) / sorte.length;
    }
    prix[id] = (E.journee * journees) / Math.max(1, besoin[id] ?? 1);
  }
  // Le prix d'une chose fabriquée : ses matières, plus le travail de l'artisan (sa journée, partagée entre ce qu'il fait dans le jour).
  const travail: Record<string, number> = {};
  for (const [atelier, role] of Object.entries(ARTISANS)) {
    // (l'herboriste cueille le matin ; le tavernier vit aussi de ses chambres et des repas qu'il revend)
    // (l'armurier, sans les armures (V2), ne forge des épées qu'à mi-temps)
    const n = combien((p) => p.role === role) * (role === 'herboriste' || role === 'tavernier' || role === 'armurier' ? 0.5 : 1);
    // (un cuisinier cuisine pour son royaume, quand il a de quoi : on compte ce que mangerait le royaume s'il ne mangeait que ça)
    const ou = new Set(vivants.filter((p) => p.role === role).map((p) => p.royaume));
    const pour = (id: IdObjet) => (OBJETS[id].nourrit && id !== 'biere' ? Math.max(demande[id] ?? 0, [...ou].reduce((t, r) => t + (popDe(r) * E.faimParJour) / nourrit(id), 0)) : demande[id] ?? 0);
    const faits = MODELES[atelier].recettes.reduce((s, r) => s + (r.sortie === 'farine' ? pour('pain') * 2 : pour(r.sortie)), 0);
    travail[atelier] = (E.journee * n) / Math.max(1, faits);
    // Ce qu'une boutique garde au plus de chaque chose qu'elle fait : … jours de ce qu'on lui demande (partagé entre les ateliers pareils).
    const ateliers = Math.max(1, new Set(vivants.filter((p) => p.role === role).map((p) => p.travail)).size);
    for (const r of MODELES[atelier].recettes) r.plafond = Math.max(3, Math.ceil((B.joursDeStock * (r.sortie === 'farine' ? pour('pain') * 2 : pour(r.sortie))) / ateliers));
  }
  const prixDe = (id: IdObjet): number => {
    if (prix[id] !== undefined) return prix[id]!;
    const r = RECETTES.find((x) => x.sortie === id) ?? (id === 'biere' ? { atelier: 'taverne', entrees: MODELES.taverne.recettes[0].entrees } : undefined);
    if (!r) return 0;
    const palier = id === 'outil_pierre' ? 2 : id === 'outil_fer' ? 3 : 1;
    const v = Object.entries(r.entrees).reduce((s, [e, k]) => s + prixDe(e as IdObjet) * k!, 0) + travail[r.atelier] * palier;
    prix[id] = v;
    return v;
  };
  for (const id of Object.keys(OBJETS) as IdObjet[]) prixDe(id);
  // Ce qui n'a pas de recette : le pain garni (farine + poisson ou mouton, au moulin), la laine (V2), les grands sacs.
  prix.pain_poisson = prixDe('farine') + prixDe('poisson') + travail.moulin;
  prix.pain_mouton = prixDe('farine') + prixDe('mouton') + travail.moulin;
  prix.laine = prixDe('mouton') / 2;
  prix.sac = prixDe('besace') * B.sacs.sac;
  prix.sac_marchand = prixDe('besace') * B.sacs.sac_marchand;
  delete prix.poule;
  // Le stock « normal » de chaque chose dans un royaume (au-dessous, le prix monte ; au-dessus, il baisse) : … jours de ce qu'il en consomme.
  const normal: Record<string, Partial<Record<IdObjet, number>>> = {};
  for (const r of ['plaines', 'port', 'montagnes', 'hors']) {
    const n: Partial<Record<IdObjet, number>> = {};
    for (const id of Object.keys(OBJETS) as IdObjet[]) {
      // (le repas du royaume, ce qu'il mange ; une matière, le tiers de ce que l'île en emploie ; une chose fabriquée, le tiers de ce qu'on en use)
      const repas = repasDe(r) === id || (r === 'hors' && id === 'pain') ? (popDe(r) * E.faimParJour) / nourrit(id) : 0;
      const mange = repas + (recetteDe(id) ? (OBJETS[id].nourrit && id !== 'biere' ? 0 : demande[id] ?? 0) : besoin[id] ?? 0) / 3;
      n[id] = Math.max(B.stockMin, B.joursDeStock * mange);
    }
    normal[r] = n;
  }
  return { demande, besoin, rendement, prix, travail, normal };
}

const C = calibrer();
/** La récolte par heure de travail, avec un outil de bois et en pleine forme (déduite des besoins). */
export const RENDEMENT: Partial<Record<IdObjet, number>> = C.rendement;
/** Le prix de base de chaque chose, en œufs d'or (déduit des besoins ; le prix du jour s'en écarte selon les stocks). */
export const PRIX_BASE: Partial<Record<IdObjet, number>> = C.prix;
/** Le stock « normal » d'une chose dans un royaume (le prix du jour s'en écarte). */
export const stockNormal = (r: string, id: IdObjet): number => C.normal[r]?.[id] ?? B.stockMin;
/** Pour le diagnostic (le test de l'économie l'affiche) : la demande, les besoins bruts, le travail de chaque atelier. */
export const CALIBRAGE = C;
