// Charges et rangs.
//
// Vocabulaire (voir docs/roles.md) :
// - la CLASSE est le métier (fermier, garde, courtisan…) : schedule de base et apparence ;
// - une CHARGE est une fonction donnée ou héritée (roi, héritier, capitaine…) : missions, insigne, et
//   parfois un schedule qui remplace celui du métier ;
// - le RANG n'est pas stocké : il se calcule à partir de la classe et des charges.
//   Dans les demandes, on utilise le rang PERÇU : ce que l'autre croit de toi.

import type { Character, ClassId, Rank } from './character';

export type ChargeId = 'roi' | 'heritier' | 'capitaine' | 'collecteur' | 'messager';
export type Charges = Record<ChargeId, string | null>;

export const CHARGE_LABEL: Record<ChargeId, string> = {
  roi: 'roi',
  heritier: 'héritier du trône',
  capitaine: 'capitaine de la garde',
  collecteur: 'collecteur d\'impôt',
  messager: 'messager du roi',
};

/** L'insigne visible de chaque charge. */
export type Insigne = 'couronne' | 'diademe' | 'panache' | 'sacoche' | 'besace';
export const CHARGE_INSIGNE: Record<ChargeId, Insigne> = {
  roi: 'couronne',
  heritier: 'diademe',
  capitaine: 'panache',
  collecteur: 'sacoche',
  messager: 'besace',
};

/** Les charges qui se transmettent par succession (et non par nomination). */
export const HEREDITARY: ReadonlySet<ChargeId> = new Set(['roi', 'heritier']);

export const RANK_SCORE: Record<Rank, number> = {
  'hors-la-loi': 0, etranger: 1, paysan: 2, artisan: 3, garde: 4, noble: 5, roi: 6,
};

const CLASS_RANK: Record<ClassId, Rank> = {
  courtisan: 'noble',
  garde: 'garde',
  herboriste: 'artisan',
  aubergiste: 'artisan',
  fermier: 'paysan',
  bucheron: 'paysan',
  saunier: 'paysan',
  marchand: 'etranger', // les marchands n'ont pas de titre
  'sans-metier': 'etranger',
};

const CHARGE_RANK: Partial<Record<ChargeId, Rank>> = { roi: 'roi', heritier: 'noble' };

export function chargesOf(charges: Charges, id: string): ChargeId[] {
  return (Object.keys(charges) as ChargeId[]).filter((k) => charges[k] === id);
}

export function hasCharge(charges: Charges, id: string, charge: ChargeId): boolean {
  return charges[charge] === id;
}

/** Le rang réel : le plus haut entre celui du métier et celui des charges. */
export function realRank(c: Character, charges: Charges): Rank {
  let best = CLASS_RANK[c.cls];
  for (const ch of chargesOf(charges, c.id)) {
    const r = CHARGE_RANK[ch];
    if (r && RANK_SCORE[r] > RANK_SCORE[best]) best = r;
  }
  return best;
}

/**
 * Le rang que `observer` attribue à `c`.
 * Pour l'instant identique au rang réel ; plus tard : ce qu'il sait de lui + ce qu'il porte (déguisements).
 */
export function perceivedRank(_observer: Character, c: Character, charges: Charges): Rank {
  return realRank(c, charges);
}
