// Le registre des faits.
//
// Tout ce qui arrive dans le monde (une action, une mort, une décision de justice, une rumeur inventée…)
// est un « fait » (WorldEvent). Ce fichier est le SEUL endroit qui dit, pour chaque type de fait :
//   - qui en est l'AUTEUR, et qui en est la VICTIME (rôles explicites, quel que soit le format interne) ;
//   - s'il rend son auteur COUPABLE, et de quelle SANCTION ;
//   - son INTÉRÊT pour les rumeurs ;
//   - son effet sur l'OPINION de ceux qui l'apprennent ;
//   - sa SIGNATURE (l'objet en cause), et de qui il apprend la MORT ;
//   - comment le RACONTER, selon qui parle (« j'ai… ») et à qui (« tu as… »).
// Ajouter un type de fait = ajouter une fiche ici.

import type { Character } from './character';
import type { WorldEvent } from './actions';
import { ITEM_INFO, type ItemKind } from './items';
import { opinion } from './social';
import { TUNING } from '../data/tuning';
import { isFem } from '../data/villagers';
import type { World } from './world';

export type Sentence = 'amende' | 'cachot' | 'execution';

export type FactKind =
  | 'vol' | 'bousculade' | 'agression' | 'meurtre' | 'manigance' | 'faux-temoignage'
  | 'mort' | 'decouverte' | 'disparition' | 'vol-constate' | 'indice'
  | 'recherche' | 'execution' | 'sanction' | 'acquittement'
  | 'don' | 'aide' | 'couronnement'
  | 'tresor-vole' | 'paie-manquee' | 'refus-impot' | 'dementi' | 'banal';

/** Le type d'un fait, d'après son verbe et son crime. */
export function kindOf(e: WorldEvent): FactKind {
  switch (e.verb) {
    case 'meurt': return 'mort';
    case 'decouvre': return 'decouverte';
    case 'disparait': return 'disparition';
    case 'constate': return 'vol-constate';
    case 'preuve': return 'indice';
    case 'recherche': return 'recherche';
    case 'sanction': return e.detail === 'execution' ? 'execution' : 'sanction';
    case 'acquitte': return 'acquittement';
    case 'donne': return 'don';
    case 'aide': return 'aide';
    case 'couronne': return 'couronnement';
    case 'glisse': return 'manigance';
    case 'ment': return 'faux-temoignage';
    case 'tresor-vole': return 'tresor-vole';
    case 'non-paye': return 'paie-manquee';
    case 'refuse-impot': return 'refus-impot';
    case 'dement': return 'dementi';
    default: break;
  }
  switch (e.crime) {
    case 'vol': return 'vol';
    case 'bousculade': return 'bousculade';
    case 'agression': return 'agression';
    case 'meurtre': return 'meurtre';
    case 'faux-temoignage': return 'faux-temoignage';
    default: return 'banal';
  }
}

/** Pour raconter un fait : qui parle, à qui. */
export interface Voice {
  speaker?: string;
  listener?: string;
}

interface FactSpec {
  interest: number | ((e: WorldEvent) => number);
  /** Qui a fait la chose. */
  author: (e: WorldEvent) => string | undefined;
  /** Qui l'a subie. */
  victim: (e: WorldEvent) => string | undefined;
  /** L'auteur est-il coupable (un crime, pas un acte légitime) ? */
  guilty?: (e: WorldEvent) => boolean;
  sentence?: Sentence | ((e: WorldEvent) => Sentence | undefined);
  /** Variation d'opinion envers l'AUTEUR, pour quelqu'un qui l'apprend de ses yeux. */
  opinion?: (w: Character, e: WorldEvent) => number;
  /** Ce fait apprend-il la mort de quelqu'un ? */
  death?: (e: WorldEvent) => string | undefined;
  /** Une bonne action (l'auteur gagne un peu d'estime chez ceux qui l'apprennent). */
  goodDeed?: boolean;
  /** La phrase, selon qui parle. */
  say: (e: WorldEvent, n: Namer) => string;
}

const actor = (e: WorldEvent) => e.actor;
const target = (e: WorldEvent) => e.target;

/** Opinion envers le voleur : plus forte si c'est moi ou un proche qu'on a volé. */
function theftOpinion(w: Character, e: WorldEvent): number {
  const v = e.target ?? e.itemOwner;
  const close = v === w.id || (v === 'couronne' ? w.cls === 'garde' || w.cls === 'courtisan'
    : !!v && opinion(w, v) > TUNING.closeThreshold);
  return close ? TUNING.seenTheftOnMeOrClose : TUNING.seenTheft;
}

const isCrownTheft = (e: WorldEvent) => (e.target ?? e.itemOwner) === 'couronne';

const what = (kind?: ItemKind) =>
  !kind ? 'quelque chose' : kind === 'or' ? 'de l\'or' : kind === 'pain' ? 'du pain' : `${ITEM_INFO[kind].fem ? 'une' : 'un'} ${ITEM_INFO[kind].label}`;

const SPECS: Record<FactKind, FactSpec> = {
  vol: {
    // Voler la couronne (le trésor) est un crime grave : le cachot, et le roi ou le capitaine juge sans attendre.
    interest: (e) => (isCrownTheft(e) ? 70 : 40), author: actor, victim: (e) => e.target ?? e.itemOwner ?? undefined,
    guilty: () => true, sentence: (e) => (isCrownTheft(e) ? 'cachot' : 'amende'), opinion: theftOpinion,
    say: (e, n) => n.isMe(e.target ?? e.itemOwner)
      ? `${n.cap(n.toMe(e.actor, 'volé'))} ${what(e.item)} !`
      : `${n.cap(n.did(e.actor, 'a volé', 'ai volé', 'as volé'))} ${what(e.item)} à ${n.obj(e.target ?? e.itemOwner)}.`,
  },
  bousculade: {
    interest: 15, author: actor, victim: target, guilty: (e) => !e.legit, opinion: () => TUNING.seenShove,
    say: (e, n) => n.isMe(e.target) ? `${n.cap(n.toMe(e.actor, 'bousculé'))} !` : `${n.cap(n.did(e.actor, 'a bousculé', 'ai bousculé', 'as bousculé'))} ${n.obj(e.target)}.`,
  },
  agression: {
    interest: 65, author: actor, victim: target, guilty: (e) => !e.legit, sentence: 'cachot', opinion: () => TUNING.seenAssault,
    say: (e, n) => n.isMe(e.target) ? `${n.cap(n.toMe(e.actor, 'attaqué'))} !` : `${n.cap(n.did(e.actor, 'a attaqué', 'ai attaqué', 'as attaqué'))} ${n.obj(e.target)} !`,
  },
  meurtre: {
    interest: 100, author: actor, victim: target, guilty: (e) => !e.legit, sentence: 'execution', opinion: () => TUNING.seenMurder,
    death: target,
    say: (e, n) => `${n.cap(n.did(e.actor, 'a tué', 'ai tué', 'as tué'))} ${n.obj(e.target)} !`,
  },
  manigance: {
    interest: 75, author: actor, victim: target, guilty: () => true, sentence: 'cachot', opinion: () => TUNING.menteurDemasque,
    say: (e, n) => `${n.cap(n.did(e.actor, 'a glissé', 'ai glissé', 'as glissé'))} ${what(e.item)} dans ${n.isMe(e.target) ? 'ma poche' : n.isYou(e.target) ? 'ta poche' : `la poche de ${n.obj(e.target)}`} !`,
  },
  // Un démenti : `actor` dit que `target` (le joueur) a menti ; `detail` dit ce qui est faux (« ce n'est pas Arnaud qui a volé Josse »).
  dementi: {
    interest: 70, author: actor, victim: target,
    say: (e, n) => {
      const liar = n.isYou(e.target) ? 'tu as menti' : n.isMe(e.target) ? 'j\'ai menti' : `${n.obj(e.target)} a menti`;
      const detail = (e.detail ?? 'c\'est faux').replace('lui-même', n.isYou(e.target) ? 'toi' : 'lui-même');
      // Celui qui dément le dit lui-même : « L'étranger a menti : le voleur, c'est Raoul ! »
      return n.isMe(e.actor) ? `${n.cap(liar)} : ${detail} !` : `${n.cap(n.obj(e.actor))} dit que ${liar} : ${detail}.`;
    },
  },
  'faux-temoignage': {
    interest: 75, author: actor, victim: target, guilty: () => true, sentence: 'cachot', opinion: () => TUNING.menteurDemasque,
    say: (e, n) => `${n.cap(n.did(e.actor, 'a menti', 'ai menti', 'as menti'))} pour accuser ${n.obj(e.target)} !`,
  },
  // Format historique : pour une mort, `actor` est la victime et `target` le tueur.
  mort: {
    interest: (e) => (e.legit ? 60 : 100), author: (e) => e.target, victim: actor,
    guilty: (e) => !!e.target && !e.legit, sentence: 'execution', opinion: (_w, e) => (e.target && !e.legit ? TUNING.seenMurder : 0),
    death: actor,
    say: (e, n) => (e.target && !e.legit ? `${n.cap(n.did(e.target, 'a tué', 'ai tué', 'as tué'))} ${n.obj(e.actor)} !` : `${n.cap(n.obj(e.actor))} est mort${n.fem(e.actor) ? 'e' : ''}.`),
  },
  decouverte: {
    interest: 95, author: actor, victim: target, death: target,
    say: (e, n) => {
      const f = n.fem(e.target) ? 'e' : '';
      return `On a retrouvé ${n.obj(e.target)} mort${f}${e.item === 'dague' ? `, poignardé${f}` : e.item === 'epee' ? `, tué${f} à l'épée` : ''} !`;
    },
  },
  disparition: {
    interest: 55, author: () => undefined, victim: actor,
    say: (e, n) => `${n.cap(n.obj(e.actor))} a disparu.`,
  },
  'vol-constate': {
    interest: 45, author: () => undefined, victim: actor,
    say: (e, n) => (n.isMe(e.actor) ? `On m'a volé ${what(e.item)} !` : `On a volé ${what(e.item)} à ${n.obj(e.actor)} !`),
  },
  indice: {
    interest: (e) => (e.crime === 'meurtre' ? 100 : 40), author: actor, victim: target,
    guilty: () => true, sentence: (e) => (e.crime === 'meurtre' ? 'execution' : 'amende'),
    opinion: (_w, e) => (e.crime === 'meurtre' ? TUNING.seenMurder * (e.weight ?? 1) : TUNING.seenTheft * (e.weight ?? 1)),
    say: (e, n) => {
      const on = n.isMe(e.actor) ? 'moi' : n.isYou(e.actor) ? 'toi' : n.fem(e.actor) ? 'elle' : 'lui';
      const head = `${n.cap(n.did(e.actor, 'avait', 'avais', 'avais'))} ${what(e.item)} sur ${on}…`;
      if (e.crime === 'meurtre') return `${head} comme l'assassin de ${n.obj(e.target)} !`;
      return `${head} comme ce qu'on ${n.isMe(e.target) ? 'm\'a volé' : `a volé à ${n.obj(e.target)}`} !`;
    },
  },
  recherche: {
    interest: 30, author: () => undefined, victim: actor,
    say: (e, n) => (n.isMe(e.actor) ? 'La garde me recherche !' : n.isYou(e.actor) ? 'La garde te recherche !' : `La garde recherche ${n.obj(e.actor)} !`),
  },
  execution: {
    interest: 80, author: target, victim: actor, death: actor,
    say: (e, n) => `${n.cap(n.obj(e.actor))} a été exécuté${n.fem(e.actor) ? 'e' : ''} par la garde.`,
  },
  sanction: {
    interest: 0, author: target, victim: actor,
    say: (e, n) => `${n.cap(n.obj(e.actor))} a été puni${n.fem(e.actor) ? 'e' : ''} par la garde.`,
  },
  acquittement: {
    interest: 70, author: target, victim: actor,
    say: (e, n) => (n.isMe(e.actor) ? 'J\'ai été jugé innocent !' : `${n.cap(n.obj(e.actor))} a été jugé innocent !`),
  },
  don: {
    interest: 25, author: actor, victim: target, goodDeed: true,
    say: (e, n) => n.isMe(e.target)
      ? `${n.cap(n.toMe(e.actor, 'offert'))} ${e.item === 'or' ? (e.detail ?? 'de l\'or') : what(e.item)} !`
      : `${n.cap(n.did(e.actor, 'a offert', 'ai offert', 'as offert'))} ${e.item === 'or' ? (e.detail ?? 'de l\'or') : what(e.item)} à ${n.obj(e.target)}.`,
  },
  aide: {
    interest: 25, author: actor, victim: target, goodDeed: true,
    say: (e, n) => (n.isMe(e.target) ? `${n.cap(n.toMe(e.actor, 'aidé'))} au travail.` : `${n.cap(n.did(e.actor, 'a aidé', 'ai aidé', 'as aidé'))} ${n.obj(e.target)} au travail.`),
  },
  couronnement: {
    interest: 90, author: actor, victim: () => undefined,
    say: (e, n) => (n.isYou(e.actor) ? 'Vive le roi ! C\'est toi, notre roi !' : `${n.cap(n.obj(e.actor))} est notre nouveau roi !`),
  },
  // ─── Les faits qui renseignent sur l'état du royaume (on ne connaît un état que par eux) ───
  'tresor-vole': {
    interest: 70, author: () => undefined, victim: () => 'couronne',
    say: (e, n) => (n.isMe(e.actor) ? 'Le trésor du roi a été pillé ! Je l\'ai vu, le coffre est presque vide.' : 'Le trésor du roi a été pillé !'),
  },
  'paie-manquee': {
    interest: 60, author: () => undefined, victim: () => undefined,
    say: () => 'Les gardes n\'ont pas été payés cette semaine : le trésor du roi est vide !',
  },
  // Ne circule pas comme une rumeur (on ne peut pas non plus mentir là-dessus) : seuls les témoins le savent.
  'refus-impot': {
    interest: 0, author: () => undefined, victim: () => undefined,
    say: (e, n) => (n.isMe(e.actor) ? 'Je ne paie plus l\'impôt au roi.' : `${n.cap(n.obj(e.actor))} refuse de payer l'impôt au roi !`),
  },
  banal: {
    interest: 0, author: actor, victim: target,
    say: (e, n) => `${n.cap(n.obj(e.actor))} a fait quelque chose.`,
  },
};

// ─── Accès ──────────────────────────────────────────────────────────────────

function spec(e: WorldEvent): FactSpec {
  return SPECS[kindOf(e)];
}

export function interest(e: WorldEvent): number {
  const i = spec(e).interest;
  return typeof i === 'function' ? i(e) : i;
}

export function authorOf(e: WorldEvent): string | undefined {
  return spec(e).author(e);
}

export function victimOf(e: WorldEvent): string | undefined {
  return spec(e).victim(e);
}

/** Celui que ce fait accuse (l'auteur d'un crime), s'il y en a un. */
export function culprit(e: WorldEvent): string | undefined {
  const s = spec(e);
  return s.guilty?.(e) ? s.author(e) : undefined;
}

export function sentenceFor(e: WorldEvent): Sentence | undefined {
  if (!culprit(e)) return undefined;
  const s = spec(e).sentence;
  return typeof s === 'function' ? s(e) : s;
}

/** Le nom de quelqu'un tel que le dit `voice.speaker` (« Raoul », « moi », « toi », « l'étranger »). */
export function nameFor(world: World, id: string, voice: Voice = {}): string {
  return new Namer(world, voice).obj(id);
}

/** Variation d'opinion envers le coupable, pour `w` qui l'apprend de ses yeux. */
export function opinionDelta(w: Character, e: WorldEvent): number {
  return spec(e).opinion?.(w, e) ?? 0;
}

export function isGoodDeed(e: WorldEvent): boolean {
  return !!spec(e).goodDeed;
}

/** De qui ce fait apprend-il la mort ? */
export function deathOf(e: WorldEvent): string | undefined {
  return spec(e).death?.(e);
}

/** La signature : l'objet en cause (arme, objet volé). */
export function signature(e: WorldEvent): ItemKind | undefined {
  return e.item;
}

// ─── Raconter ───────────────────────────────────────────────────────────────

/** Petites aides de grammaire pour raconter selon qui parle (« je ») et à qui (« tu »). */
export class Namer {
  constructor(private world: World, private voice: Voice) {}

  isMe(id: string | null | undefined): boolean {
    return !!id && id === this.voice.speaker;
  }

  isYou(id: string | null | undefined): boolean {
    return !!id && id === this.voice.listener;
  }

  /** Un nom en position de complément : « Raoul », « moi », « toi », « l'étranger ». */
  obj(id: string | null | undefined): string {
    if (!id) return 'quelqu\'un';
    if (this.isMe(id)) return 'moi';
    if (this.isYou(id)) return 'toi';
    if (id === 'couronne') return 'le trésor du roi';
    const c = this.world.byId(id);
    if (!c) return 'quelqu\'un';
    return c.cls === 'sans-metier' ? 'l\'étranger' : c.name;
  }

  /** Un nom en position de sujet : « Raoul », « je », « tu ». */
  subj(id: string | null | undefined): string {
    if (this.isMe(id)) return 'je';
    if (this.isYou(id)) return 'tu';
    return this.obj(id);
  }

  /** Sujet + verbe conjugué : « Raoul a volé », « j'ai volé », « tu as volé ». */
  did(id: string | null | undefined, third: string, first: string, second: string): string {
    if (this.isMe(id)) return /^[aeiouyéèh]/i.test(first) ? `j'${first}` : `je ${first}`;
    if (this.isYou(id)) return `tu ${second}`;
    return `${this.obj(id)} ${third}`;
  }

  /** Est-ce une femme ? (pour accorder) */
  fem(id: string | null | undefined): boolean {
    return !!id && !this.isMe(id) && !this.isYou(id) && isFem(id);
  }

  /** « Raoul m'a volé », « tu m'as volé » (le joueur à qui l'on parle). */
  toMe(id: string | null | undefined, participle: string): string {
    return this.isYou(id) ? `tu m'as ${participle}` : `${this.obj(id)} m'a ${participle}`;
  }

  cap(s: string): string {
    return s.charAt(0).toUpperCase() + s.slice(1);
  }
}

/** Le fait, raconté en une phrase, du point de vue de `voice`. */
export function describe(world: World, e: WorldEvent, voice: Voice = {}): string {
  return polish(spec(e).say(e, new Namer(world, voice)));
}

/**
 * Les élisions et contractions qu'une phrase assemblée oublie : « de Aude » → « d'Aude »,
 * « que Isaure » → « qu'Isaure », « à le trésor » → « au trésor », « de le » → « du ».
 * Appliqué à tout ce qui s'affiche (bulles, messages, dialogues).
 */
export function polish(text: string): string {
  return text
    .replace(/\b([Dd])e ([AEIOUYÉÈÊÂÎÔ])/g, "$1'$2")
    .replace(/\b([Qq])ue ([AEIOUYÉÈÊÂÎÔ])/g, "$1u'$2")
    .replace(/\b([Ll])e ([AEIOUYÉÈÊÂÎÔ][a-zé])/g, "$1'$2")
    .replace(/(^|\s)à le /g, '$1au ')
    .replace(/(^|\s)à les /g, '$1aux ')
    .replace(/\bde le /g, 'du ')
    .replace(/\bde les /g, 'des ');
}
