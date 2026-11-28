// Objets du monde : au sol, portés par quelqu'un, ou rangés dans un coffre.

import type { Vec } from './map';

export type ItemKind =
  | 'or' | 'pain' | 'biere' | 'poison' | 'remede'
  | 'dague' | 'epee' | 'plat' | 'coffre' | 'poule' | 'lettre';

export interface ItemInfo {
  label: string;
  /** Féminin (« une dague », « un pain »). */
  fem?: boolean;
  /** Prix de vente chez un marchand (en pièces d'or). */
  value: number;
  portable: boolean;
  weapon?: { damage: number; /** Tue d'un coup si on frappe dans le dos. */ backstab?: boolean };
  food?: boolean;
}

export const ITEM_INFO: Record<ItemKind, ItemInfo> = {
  or: { label: 'pièces d\'or', value: 0, portable: true },
  pain: { label: 'pain', value: 2, portable: true, food: true },
  biere: { label: 'chope de bière', fem: true, value: 10, portable: true, food: true },
  poison: { label: 'fiole de poison', fem: true, value: 15, portable: true },
  remede: { label: 'potion de soin', fem: true, value: 5, portable: true, food: true },
  dague: { label: 'dague', fem: true, value: 8, portable: true, weapon: { damage: 2, backstab: true } },
  epee: { label: 'épée', fem: true, value: 20, portable: true, weapon: { damage: 4 } },
  plat: { label: 'plat du roi', value: 3, portable: true, food: true },
  coffre: { label: 'coffre', value: 0, portable: false },
  poule: { label: 'poule', fem: true, value: 12, portable: true, food: true },
  lettre: { label: 'lettre du roi', fem: true, value: 0, portable: true },
};

/** Propriétaire spécial : le trésor et les biens du royaume. */
export const COURONNE = 'couronne';

export interface Item {
  id: string;
  kind: ItemKind;
  /** Id du propriétaire légitime, `couronne`, ou null si personne. */
  owner: string | null;
  /** Position au sol (centre en x + 0.5), si l'objet est par terre. */
  pos?: Vec;
  /** Id du personnage qui le porte. */
  carriedBy?: string;
  /** Pièces d'or (tas d'or ou contenu d'un coffre). */
  gold?: number;
  /** Le plat ou la boisson a été empoisonné. */
  poisoned?: boolean;
  /** Coffre : l'or que son propriétaire croit y avoir (pour remarquer un vol). */
  knownGold?: number;
}

export function itemLabel(item: Item): string {
  if (item.kind === 'or') return `${item.gold ?? 0} pièces d'or`;
  return ITEM_INFO[item.kind].label;
}
