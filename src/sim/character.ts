// Un personnage : le joueur, un PNJ ou un Joker. Tous partagent la même structure.

import type { Vec } from './map';

/** La classe = le métier. Les fonctions (roi, capitaine…) sont des charges, voir charges.ts. */
export type ClassId =
  | 'courtisan' | 'garde'
  | 'fermier' | 'bucheron' | 'saunier'
  | 'marchand' | 'sans-metier';

export type Rank = 'hors-la-loi' | 'etranger' | 'paysan' | 'artisan' | 'garde' | 'noble' | 'roi';

export const CLASS_LABEL: Record<ClassId, string> = {
  courtisan: 'Courtisan',
  garde: 'Garde',
  fermier: 'Fermier',
  bucheron: 'Bûcheron',
  saunier: 'Saunier',
  marchand: 'Marchand',
  'sans-metier': 'Sans métier',
};

/** Ce dont un PNJ se souvient (version simple ; enrichie à l'incrément 3). */
export interface MemoryEntry {
  eventId: number;
  /** Vu de ses propres yeux, ou entendu dire. */
  source: 'vu' | 'entendu';
  /** De qui il l'a entendu. */
  from?: string;
  /** À quel point il y croit (0 à 1) : 1 s'il l'a vu ; une rumeur s'affaiblit à chaque bouche. */
  confidence?: number;
}

/** Ce qu'un personnage a vu de quelqu'un la dernière fois : quand, où, et ce qu'il tenait. */
export interface Observation {
  t: number;
  pos: { x: number; y: number };
  held?: string;
}

/** routine · fuite · combat · arrestation (un garde poursuit quelqu'un pour le sommer de se rendre). */
export type BrainMode = 'routine' | 'fuite' | 'combat' | 'arrestation';

/** Poste d'un garde, attribué par le capitaine. */
export type Poste = 'porte-jour' | 'porte-nuit' | 'patrouille';

/** Attributs : ce à quoi le schedule du rôle fait référence (« sa » maison, « son » travail…). */
export interface Attributes {
  /** Lieu où il dort. */
  maison: string;
  /** Lieu où il travaille. */
  travail?: string;
  /** Pour un garde : son poste. */
  poste?: Poste;
  /** Variante du rôle : « maitre » / « apprenti » pour un artisan. */
  rang?: 'maitre' | 'apprenti';
}

/** Une demande en cours : le PNJ va voir quelqu'un pour lui demander quelque chose. */
export interface PendingRequest {
  to: string;
  what: RequestKind;
  /** Abandon si la personne n'est pas atteinte avant ce moment (horloge, secondes). */
  until: number;
  /** Réponse, une fois posée. */
  answer?: boolean;
  /** Détail libre (ex. la charge proposée). */
  detail?: string;
  /** Faite au nom d'une charge (pèse plus). */
  official?: boolean;
}

export type RequestKind =
  | 'escorte' | 'impot' | 'poste' | 'charge' | 'devenir-garde' | 'ordres' | 'rapport' | 'signaler' | 'rendre';

/** Une mission en cours, liée à une charge. */
export interface Mission {
  kind: 'collecte' | 'escorte' | 'nomination' | 'pourvoir-poste' | 'rapport' | 'fouille';
  step: string;
  /** Personne visée (escorte : la personne escortée ; nomination : le candidat en cours). */
  targetId?: string;
  /** File de personnes à aller voir. */
  queue: string[];
  /** Personnes qui ont accepté (escorte du collecteur). */
  accepted: string[];
  gold: number;
  deadline: number;
  detail?: string;
}
export interface Character {
  id: string;
  name: string;
  cls: ClassId;
  attrs: Attributes;
  isPlayer: boolean;
  /** Jeune : héritière, jeunes gens. */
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

  /** Hors de la carte (parti « ailleurs » : le marchand). */
  offmap: boolean;
  /** Assommé jusqu'à ce moment (horloge) : à terre, ne voit rien, ne fait rien. */
  koUntil?: number;
  /** Enfermé au cachot jusqu'à ce moment (horloge). */
  jailedUntil?: number;
  /** A décidé de ne plus payer l'impôt au roi. */
  onStrike?: boolean;
  /** A promis de se soulever avec le joueur contre le roi. */
  rallied?: boolean;
  /** Mort exécuté par la garde (son corps n'effraie pas : tout le monde sait pourquoi). */
  executed?: boolean;
  /** Mort et enterré : le corps a disparu de la carte. */
  buried?: boolean;

  memory: MemoryEntry[];
  /** Ce qu'il pense de chaque personne, de −100 (haine) à +100 (dévotion). */
  opinions: Record<string, number>;
  /** Le point de départ de chaque opinion : l'oubli y ramène lentement. */
  opinionBase: Record<string, number>;
  /** Ce qu'il a reçu de chacun (cadeaux, aide) : les cadeaux répétés comptent de moins en moins. */
  received: Record<string, number>;
  /** Ce qu'a changé, depuis le dernier affichage, son avis sur le joueur (l'affichage en fait des cœurs, puis remet à zéro). */
  heartDelta?: number;
  /** Le dernier état observé de chacun (vivant, quand, où, ce qu'il tenait). Sert à démentir les fausses nouvelles,
   * et à savoir où chercher quelqu'un. Ce que le personnage ne voit pas, il ne le sait pas. */
  observed: Record<string, Observation>;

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
    /** Bulle de parole : phrase complète, icône (vue de loin), période d'affichage. */
    say?: { text: string; icon?: string; from: number; until: number };
    mission?: Mission;
    request?: PendingRequest;
    /** Délai avant de reposer la même demande à la même personne : « id:type » → horloge. */
    cooldowns: Record<string, number>;
    /** Réveillé en pleine nuit (par un voleur) : il ne se rendort qu'à la prochaine activité. */
    awake?: boolean;
    /** Quelqu'un l'a interpellé : il s'arrête pour écouter jusqu'à ce moment (horloge). */
    heldUntil?: number;
    heldBy?: string;
    /** Pain offert : il s'arrête pour le manger jusqu'à ce moment, figé, tourné vers l'endroit d'où on le lui a donné. */
    watchUntil?: number;
    watchFacing?: { x: number; y: number };
  };
}

export function makeCharacter(init: {
  id: string; name: string; cls: ClassId; attrs: Attributes;
  young?: boolean; isPlayer?: boolean; pos: Vec; gold?: number;
}): Character {
  const guard = init.cls === 'garde';
  return {
    id: init.id,
    name: init.name,
    cls: init.cls,
    attrs: { ...init.attrs },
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
    opinions: {},
    opinionBase: {},
    received: {},
    observed: {},
    brain: {
      activityKey: '', activityLabel: '', path: [], routeIndex: 0, mode: 'routine', modeUntil: 0, repathIn: 0, cooldowns: {},
    },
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

/** À terre, assommé ? */
export function isKO(c: Character, t: number): boolean {
  return c.alive && c.koUntil !== undefined && t < c.koUntil;
}
