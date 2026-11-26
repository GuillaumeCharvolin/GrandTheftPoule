// Un personnage : le joueur, un PNJ ou un Joker. Tous partagent la même structure.

import type { Vec } from './map';

export type ClassId =
  | 'roi' | 'heritiere' | 'noble' | 'garde' | 'messager'
  | 'herboriste' | 'aubergiste'
  | 'fermier' | 'bucheron' | 'saunier'
  | 'marchand' | 'etranger';

export type Rank = 'hors-la-loi' | 'etranger' | 'paysan' | 'artisan' | 'garde' | 'noble' | 'roi';

export const CLASS_LABEL: Record<ClassId, string> = {
  roi: 'Roi',
  heritiere: 'Héritière',
  noble: 'Noble',
  garde: 'Garde',
  messager: 'Messager',
  herboriste: 'Herboriste',
  aubergiste: 'Aubergiste',
  fermier: 'Fermier',
  bucheron: 'Bûcheron',
  saunier: 'Saunier',
  marchand: 'Marchand',
  etranger: 'Étranger',
};

export interface Character {
  id: string;
  name: string;
  cls: ClassId;
  rank: Rank;
  /** Identifiant du lieu où il dort. */
  home: string;
  /** Rôle précis dans sa classe (ex. « poste-jour » pour un garde). */
  role?: string;
  isPlayer: boolean;
  /** Jeune : apprenti, héritière, messager. */
  young: boolean;

  /** Position en tuiles (le centre d'une tuile est en x + 0.5). */
  pos: Vec;
  /** Direction du regard (vecteur unitaire, 4 directions). */
  facing: Vec;
  speed: number;

  hp: number;
  maxHp: number;
  gold: number;

  /** Hors de la carte (parti « ailleurs » : messager en voyage, marchand). */
  offmap: boolean;

  /** État interne du cerveau PNJ. */
  brain: {
    activityKey: string;
    activityLabel: string;
    path: Vec[];
    routeIndex: number;
    idleFacing?: Vec;
  };
}

export function makeCharacter(init: {
  id: string; name: string; cls: ClassId; rank: Rank; home: string;
  role?: string; young?: boolean; isPlayer?: boolean; pos: Vec; gold?: number;
}): Character {
  return {
    id: init.id,
    name: init.name,
    cls: init.cls,
    rank: init.rank,
    home: init.home,
    role: init.role,
    isPlayer: init.isPlayer ?? false,
    young: init.young ?? false,
    pos: { x: init.pos.x + 0.5, y: init.pos.y + 0.5 },
    facing: { x: 0, y: 1 },
    speed: init.isPlayer ? 5 : 3,
    hp: 10,
    maxHp: 10,
    gold: init.gold ?? 0,
    offmap: false,
    brain: { activityKey: '', activityLabel: '', path: [], routeIndex: 0 },
  };
}

export function tileOf(c: Character): Vec {
  return { x: Math.floor(c.pos.x), y: Math.floor(c.pos.y) };
}
