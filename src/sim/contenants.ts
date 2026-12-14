// Les contenants (l'audit du jeu, déc. 2026) : une seule façon d'ouvrir ce qui garde des objets et de l'or, sur place — le coffre d'une
// maison, une réserve (le trésor, la caisse d'une boutique, l'armurerie), son étal, le coffre des saisies, une tombe. On choisit ce qu'on
// prend et ce qu'on pose (avant : E rangeait tout sauf la nourriture, ou reprenait tout ; prendre dans le trésor, pour le roi, était un vol).
// Ce qui n'est pas à soi (`propriete.ts`), on ne peut qu'y prendre : c'est un vol, si on le voit (un seul crime par visite).
import type { Depot } from './depots';
import type { Boutique } from './economie';
import type { Pt } from './geo';
import type { Monde } from './monde';
import type { Reserve } from './reserves';
import { ajouter, compter, OBJETS, place, retirer, type IdObjet } from './objets';
import { crime } from './loi';
import { aLaCharge, aMoi, saBoutique } from './propriete';
import { REGLAGES } from './reglages';
import { pluriel } from './mots';

export interface Contenant {
  /** Ce qui l'identifie (une visite = un seul crime). */
  cle: string; nom: string; point: Pt;
  /** Y prendre n'est pas un vol. */
  aMoi: boolean;
  /** On peut y poser (ce qui est à soi, et qui garde des objets : pas une tombe). */
  poser: boolean;
  /** On peut y poser de l'or (un étal : non, sa caisse est ta bourse). */
  poserOr: boolean;
  /** Un vol réveille un dormeur tout près (un coffre, une réserve). */
  bruit: number;
  objets(): [IdObjet, number][];
  oeufs(): number;
  sortir(id: IdObjet | 'oeufs', n: number): number;
  entrer(id: IdObjet | 'oeufs', n: number): number;
}

/** Un dépôt (un coffre de maison, les saisies, une tombe). */
export function deDepot(m: Monde, d: Depot): Contenant {
  const amoi = aMoi(m, d.proprietaire, 'saisies');
  return {
    cle: `depot:${d.n}`, nom: d.proprietaire === 'joueur' && d.sorte === 'coffre' ? 'ton coffre' : d.nom, point: d.point,
    aMoi: amoi, poser: amoi && d.sorte === 'coffre', poserOr: amoi && d.sorte === 'coffre', bruit: d.sorte === 'coffre' ? REGLAGES.loi.reveil : 0,
    objets: () => d.sac.cases.filter((c): c is NonNullable<typeof c> => !!c).map((c) => [c.id, c.n] as [IdObjet, number]),
    oeufs: () => d.bourse,
    sortir: (id, n) => { if (id === 'oeufs') { const k = Math.min(n, d.bourse); d.bourse -= k; return k; } return retirer(d.sac, id, n); },
    entrer: (id, n) => { if (id === 'oeufs') { d.bourse += n; return n; } return ajouter(d.sac, id, Math.min(n, place(d.sac, id))); },
  };
}

/** Un stock et une caisse (une boutique, l'armurerie, son étal). */
function deStock(b: Boutique, base: Omit<Contenant, 'objets' | 'oeufs' | 'sortir' | 'entrer'>): Contenant {
  return {
    ...base,
    objets: () => (Object.entries(b.stock) as [IdObjet, number][]).filter(([, n]) => (n ?? 0) > 0),
    oeufs: () => (b.etalDuJoueur ? 0 : b.caisse),
    sortir: (id, n) => { if (id === 'oeufs') { const k = Math.min(n, b.caisse); b.caisse -= k; return k; } const k = Math.min(n, b.stock[id] ?? 0); b.stock[id] = (b.stock[id] ?? 0) - k; return k; },
    entrer: (id, n) => { if (id === 'oeufs') { b.caisse += n; return n; } b.stock[id] = (b.stock[id] ?? 0) + n; return n; },
  };
}

/** Une réserve : la caisse d'une boutique (à ceux qui y travaillent), l'armurerie (au capitaine, au roi), le trésor (au roi, à l'intendant). */
export function deReserve(m: Monde, r: Reserve): Contenant {
  const b = r.boutique;
  if (b) {
    const amoi = b.armurerie ? aLaCharge(m, b.royaume, 'armurerie') : saBoutique(m) === b;
    return deStock(b, { cle: `reserve:${b.id}`, nom: r.nom, point: r.point, aMoi: amoi, poser: amoi, poserOr: amoi, bruit: REGLAGES.loi.reveil });
  }
  const roy = r.royaume!, eco = m.economie, amoi = aLaCharge(m, roy, 'tresor');
  return {
    cle: `tresor:${roy}`, nom: r.nom, point: r.point, aMoi: amoi, poser: false, poserOr: amoi, bruit: REGLAGES.loi.reveil,
    objets: () => [], oeufs: () => eco.tresors[roy] ?? 0,
    sortir: (id, n) => { if (id !== 'oeufs') return 0; const k = Math.min(n, eco.tresors[roy] ?? 0); eco.tresors[roy] -= k; return k; },
    entrer: (id, n) => { if (id !== 'oeufs') return 0; eco.tresors[roy] = (eco.tresors[roy] ?? 0) + n; return n; },
  };
}

/** Son étal (le joueur marchand) : on y pose ce qu'on veut vendre (la nourriture aussi), on le reprend. */
export const deEtal = (b: Boutique): Contenant => deStock(b, { cle: `etal:${b.id}`, nom: 'ton étal', point: b.point, aMoi: true, poser: true, poserOr: false, bruit: 0 });

/** Ce qu'on ne pose nulle part : la poule (on sait toujours qui la tient). */
const PAS_A_POSER: ReadonlySet<IdObjet> = new Set<IdObjet>(['poule']);

// Une visite = un seul crime (sinon chaque objet pris serait un nouveau vol vu).
const visites = new WeakMap<Monde, { cle: string; jusqua: number }>();

/** Prendre dans un contenant : ce qui tient dans son sac (l'or : dans sa bourse). Rend un message. */
export function prendreDans(m: Monde, c: Contenant, id: IdObjet | 'oeufs', n: number): string {
  const j = m.joueur;
  const k0 = id === 'oeufs' ? Math.min(n, c.oeufs()) : Math.min(n, place(j.fiche.sac, id), c.objets().find(([x]) => x === id)?.[1] ?? 0);
  if (k0 <= 0) return id === 'oeufs' ? 'Il n’y a pas d’or ici.' : 'Plus de place dans ton sac.';
  const k = c.sortir(id, k0);
  if (id === 'oeufs') j.fiche.bourse += k; else ajouter(j.fiche.sac, id, k);
  const quoi = id === 'oeufs' ? `${k} œufs d'or` : `${k} ${pluriel(OBJETS[id].nom, k)}`;
  if (c.aMoi) return `Tu prends ${quoi} (${c.nom}).`;
  // Ce n'est pas à toi : un vol (une fois par visite) ; s'il est vu, on le sait.
  const v = visites.get(m), t = m.horloge.t;
  if (v && v.cle === c.cle && v.jusqua > t) return `Tu prends ${quoi} (${c.nom}).`;
  visites.set(m, { cle: c.cle, jusqua: t + REGLAGES.dureeJournee / 24 });
  const { vu } = crime(m, 'joueur', 'vol', [j.x, j.y], undefined, c.bruit);
  return `Tu prends ${quoi} (${c.nom}) — ce n'est pas à toi.${vu ? " On t'a vu !" : ' Personne ne t\'a vu.'}`;
}

/** Poser dans un contenant (seulement ce qui est à soi). Rend un message. */
export function poserDans(m: Monde, c: Contenant, id: IdObjet | 'oeufs', n: number): string {
  const j = m.joueur;
  if (id === 'oeufs') {
    if (!c.poserOr) return 'On ne pose pas d’or ici.';
    const k = Math.min(n, j.fiche.bourse); if (k <= 0) return "Tu n'as pas d'or.";
    j.fiche.bourse -= k; c.entrer('oeufs', k);
    return `Tu poses ${k} œufs d'or (${c.nom}).`;
  }
  if (!c.poser) return c.aMoi ? 'On ne pose rien ici.' : "Ce n'est pas à toi.";
  if (PAS_A_POSER.has(id)) return 'La poule reste avec toi.';
  const k0 = Math.min(n, compter(j.fiche.sac, id));
  const k = c.entrer(id, k0);
  if (k <= 0) return 'C’est plein.';
  retirer(j.fiche.sac, id, k);
  return `Tu poses ${k} ${pluriel(OBJETS[id].nom, k)} (${c.nom}).`;
}
