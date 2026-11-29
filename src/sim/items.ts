// Objets du monde : au sol, portés par quelqu'un, ou rangés dans un coffre.

import type { Vec } from './map';

export type ItemKind =
  | 'or' | 'pain' | 'biere'
  | 'dague' | 'epee' | 'coffre' | 'poule';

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
  pain: { label: 'pain', value: 7, portable: true, food: true },
  biere: { label: 'chope de bière', fem: true, value: 10, portable: true, food: true },
  dague: { label: 'dague', fem: true, value: 30, portable: true, weapon: { damage: 2, backstab: true } },
  epee: { label: 'épée', fem: true, value: 18, portable: true, weapon: { damage: 4 } },
  coffre: { label: 'coffre', value: 0, portable: false },
  poule: { label: 'poule', fem: true, value: 12, portable: true, food: true },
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
  /** Coffre : l'or que son propriétaire croit y avoir (pour remarquer un vol). */
  knownGold?: number;
  /** Qui l'a donné, en le sachant, à celui qui le porte (un cadeau : à la fouille, il le dira). */
  givenBy?: string;
}

export function itemLabel(item: Item): string {
  if (item.kind === 'or') return `${item.gold ?? 0} pièces d'or`;
  return ITEM_INFO[item.kind].label;
}
