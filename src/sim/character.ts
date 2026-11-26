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

/** Ce dont un PNJ se souvient (version simple ; enrichie à l'incrément 3). */
export interface MemoryEntry {
  eventId: number;
  /** Vu de ses propres yeux, ou entendu dire. */
  source: 'vu' | 'entendu';
}

export type BrainMode = 'routine' | 'fuite' | 'combat';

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
  alive: boolean;

  /** Position en tuiles (le centre d'une tuile est en x + 0.5). */
  pos: Vec;
  /** Direction du regard (vecteur unitaire, 4 directions). */
  facing: Vec;
  speed: number;

  hp: number;
  maxHp: number;
  armor: number;
  gold: number;
  /** Identifiants des objets portés. */
  inventory: string[];
  /** Index de l'objet en main dans l'inventaire (-1 = mains nues). */
  held: number;
  /** Temps restant avant de pouvoir frapper à nouveau (secondes). */
  attackCooldown: number;

  /** Hors de la carte (parti « ailleurs » : messager en voyage, marchand). */
  offmap: boolean;

  memory: MemoryEntry[];

  /** État interne du cerveau PNJ. */
  brain: {
    activityKey: string;
    activityLabel: string;
    path: Vec[];
    routeIndex: number;
    idleFacing?: Vec;
    mode: BrainMode;
    /** Personnage visé (combat) ou fui (fuite). */
    targetId?: string;
    /** Fin du mode actuel (temps de l'horloge, en secondes). */
    modeUntil: number;
    repathIn: number;
    /** Bulle de parole affichée au-dessus de la tête. */
    say?: { text: string; until: number };
  };
}

export function makeCharacter(init: {
  id: string; name: string; cls: ClassId; rank: Rank; home: string;
  role?: string; young?: boolean; isPlayer?: boolean; pos: Vec; gold?: number;
}): Character {
  const guard = init.cls === 'garde';
  return {
    id: init.id,
    name: init.name,
    cls: init.cls,
    rank: init.rank,
    home: init.home,
    role: init.role,
    isPlayer: init.isPlayer ?? false,
    young: init.young ?? false,
    alive: true,
    pos: { x: init.pos.x + 0.5, y: init.pos.y + 0.5 },
    facing: { x: 0, y: 1 },
    speed: init.isPlayer ? 5 : 3,
    hp: guard ? 12 : 10,
    maxHp: guard ? 12 : 10,
    armor: guard ? 1 : 0,
    gold: init.gold ?? 0,
    inventory: [],
    held: -1,
    attackCooldown: 0,
    offmap: false,
    memory: [],
    brain: { activityKey: '', activityLabel: '', path: [], routeIndex: 0, mode: 'routine', modeUntil: 0, repathIn: 0 },
  };
}

export function tileOf(c: Character): Vec {
  return { x: Math.floor(c.pos.x), y: Math.floor(c.pos.y) };
}

export function heldItemId(c: Character): string | undefined {
  return c.held >= 0 ? c.inventory[c.held] : undefined;
}

export function distance(a: Vec, b: Vec): number {
  return Math.hypot(a.x - b.x, a.y - b.y);
}
