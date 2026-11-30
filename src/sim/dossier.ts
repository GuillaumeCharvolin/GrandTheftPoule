// Le dossier (v0.2) : la justice se compte, et se dit.
//
// Pour une affaire (un coupable, une victime, un genre de crime), on compte les PREUVES :
//   - chaque TÉMOIN qui l'a vu de ses yeux : 1 chacun ;
//   - l'OBJET du crime trouvé sur lui (à la fouille, ou l'arme vue dans sa main) : 1 ;
//   - la RUMEUR : si au moins 3 personnes la racontent (vraie ou fausse) : 1.
// Barème fixe :
//   - ARRESTATION à 2 preuves (un garde qui l'a vu faire : flagrant délit, sans procès) ;
//   - PROCÈS : coupable si ses preuves sont plus nombreuses que ses DÉFENSEURS
//     (les proches qui l'apprécient beaucoup ET ne croient pas l'accusation ; deux au plus).
// Ces règles valent pour tout le monde, joueur compris.

import type { Character } from './character';
import type { WorldEvent } from './actions';
import type { World } from './world';
import { culprit, kindOf, victimOf, type Sentence } from './facts';
import { opinion } from './social';
import { TUNING } from '../data/tuning';
import { isFem } from '../data/villagers';

export type CaseKind = 'vol' | 'coup' | 'meurtre' | 'mensonge';

/** Une affaire : qui, contre qui, quoi. */
export interface Case {
  culprit: string;
  victim?: string;
  kind: CaseKind;
}

export interface Dossier {
  /** Ceux qui l'ont vu faire (1 preuve chacun). */
  witnesses: string[];
  /** L'objet du crime a été trouvé sur lui (ou vu dans sa main). */
  object: boolean;
  /** Combien de personnes racontent l'affaire (au moins 3 = 1 preuve). */
  rumor: number;
  /** Le total des preuves. */
  proofs: number;
  /** Ceux qui viendraient le défendre au procès (deux au plus). */
  defenders: string[];
  /** Les faits de l'affaire. */
  facts: WorldEvent[];
}

/** L'affaire dont parle ce fait (s'il accuse quelqu'un). */
export function caseOf(e: WorldEvent): Case | undefined {
  const who = culprit(e);
  if (!who) return undefined;
  const k = kindOf(e);
  const kind: CaseKind | undefined =
    k === 'vol' ? 'vol'
    : k === 'agression' ? 'coup' // (une bousculade n'est pas punie)
    : k === 'meurtre' || k === 'mort' ? 'meurtre'
    : k === 'indice' ? (e.crime === 'vol' ? 'vol' : 'meurtre')
    : k === 'manigance' || k === 'faux-temoignage' ? 'mensonge'
    : undefined;
  if (!kind) return undefined;
  return { culprit: who, victim: victimOf(e), kind };
}

export function sameCase(a: Case, b: Case): boolean {
  return a.culprit === b.culprit && a.kind === b.kind && a.victim === b.victim;
}

/** La peine d'une affaire (voler la couronne, le trésor, est un crime grave : le cachot). */
export function sentenceOf(kind: CaseKind, victim?: string): Sentence {
  if (kind === 'vol') return victim === 'couronne' ? 'cachot' : 'amende';
  return kind === 'meurtre' ? 'execution' : 'cachot';
}

/** Le dossier d'une affaire, tel que la garde peut le réunir (elle interroge le village). */
export function dossier(world: World, c: Case, judgeId?: string): Dossier {
  const judged = new Set(world.judged);
  const facts = world.events.filter((e) => !judged.has(e.id) && !(e.crimeId !== undefined && judged.has(e.crimeId)) &&
    caseOf(e) && sameCase(caseOf(e)!, c));
  const ids = new Set(facts.map((e) => e.id));
  const accusing = new Set(facts.filter((e) => e.verb !== 'preuve').map((e) => e.id));
  const witnesses: string[] = [];
  let rumor = 0;
  for (const n of world.npcs) {
    if (!n.alive || n.id === c.culprit) continue;
    const mine = n.memory.filter((m) => accusing.has(m.eventId));
    if (mine.some((m) => m.source === 'vu')) witnesses.push(n.id);
    else if (mine.length) rumor++;
  }
  const object = facts.some((e) => e.verb === 'preuve');
  const proofs = witnesses.length + (object ? 1 : 0) + (rumor >= TUNING.rumeurPreuve ? 1 : 0);
  // Les défenseurs : ceux qui l'apprécient beaucoup… et ne croient pas l'accusation.
  const accused = world.byId(c.culprit);
  // (l'avis ACTUEL : un ancien ami brouillé avec l'accusé ne le défend plus)
  const regard = (n: Character) => opinion(n, c.culprit);
  const defenders = accused ? world.npcs
    .filter((n) => n.alive && n.id !== c.culprit && n.id !== judgeId && regard(n) > TUNING.closeThreshold &&
      !n.memory.some((m) => ids.has(m.eventId)))
    .sort((a, b) => regard(b) - regard(a) || a.id.localeCompare(b.id))
    .slice(0, TUNING.defenseursMax)
    .map((n) => n.id) : [];
  return { witnesses, object, rumor, proofs, defenders, facts };
}

/** « 1 preuve sur 2 : un témoin. Il me faut encore… » : ce que dit le garde. */
export function describeDossier(world: World, c: Case, d: Dossier): string {
  const name = (id: string) => (id === world.player.id ? 'toi' : world.byId(id)?.name ?? '?');
  const parts: string[] = [];
  if (d.witnesses.length) parts.push(d.witnesses.length === 1 ? `un témoin (${name(d.witnesses[0])})` : `${d.witnesses.length} témoins`);
  const on = isFem(c.culprit) ? 'elle' : 'lui';
  if (d.object) parts.push(c.kind === 'vol' ? `l'objet volé sur ${on}` : `l'arme sur ${on}`);
  if (d.rumor >= TUNING.rumeurPreuve) parts.push(`${d.rumor} personnes qui le racontent`);
  const have = `${d.proofs} preuve${d.proofs > 1 ? 's' : ''} sur ${TUNING.preuvesArrestation}`;
  const what = parts.length ? ` : ${parts.join(', ')}` : '';
  if (d.proofs >= TUNING.preuvesArrestation) return `J'ai ${have}${what}. C'est assez : on l'arrête.`;
  const missing: string[] = [];
  if (!d.witnesses.length) missing.push('quelqu\'un qui l\'a vu faire');
  if (!d.object) missing.push(c.kind === 'vol' ? `l'objet volé sur ${on}` : `l'arme sur ${on} (qu'on ${isFem(c.culprit) ? 'la' : 'le'} fouille)`);
  if (d.rumor < TUNING.rumeurPreuve) missing.push(`que ${TUNING.rumeurPreuve} personnes le racontent (${d.rumor} pour l'instant)`);
  return `J'ai ${have}${what}. Il me faut encore ${missing.join(', ou ')}.`;
}

/** « aujourd'hui », « hier », « avant-hier », « il y a 3 jours » */
function whenSaid(world: World, t: number): string {
  const days = world.clock.day - (Math.floor(t / 600) + 1);
  return days <= 0 ? 'aujourd\'hui' : days === 1 ? 'hier' : days === 2 ? 'avant-hier' : `il y a ${days} jours`;
}

/**
 * Pourquoi la garde recherche quelqu'un, dit simplement (vu par `by`, qui a pris la décision) :
 * « pour le vol chez Josse (aujourd'hui) : Aude l'a raconté à Thibaut ».
 */
export function reasonFor(world: World, crimes: number[], by: Character): string | undefined {
  const facts = crimes.map((id) => world.eventById(id)).filter((e): e is WorldEvent => !!e);
  const main = facts.find((e) => e.verb !== 'preuve' && caseOf(e)) ?? facts.find((e) => caseOf(e));
  const c = main ? caseOf(main) : undefined;
  if (!main || !c) return undefined;
  const you = c.culprit === world.player.id;
  const name = (id?: string) => (id === world.player.id ? (you ? 'toi' : 'l\'étranger') : world.byId(id ?? '')?.name ?? '?');
  const what = c.kind === 'vol' ? (c.victim === 'couronne' ? 'le vol du trésor du roi' : `le vol chez ${name(c.victim)}`)
    : c.kind === 'coup' ? `avoir frappé ${name(c.victim)}`
    : c.kind === 'meurtre' ? `la mort de ${name(c.victim)}`
    : 'un faux témoignage';
  const m = by.memory.find((x) => x.eventId === main.id);
  const judge = name(by.id);
  const source = !m || m.source === 'vu' ? `${judge} l'a vu`
    : m.from && m.from !== by.id ? `${name(m.from)} l'a raconté à ${judge}`
    : `on l'a raconté à ${judge}`;
  const object = facts.some((e) => e.verb === 'preuve') ? (c.kind === 'vol' ? ', et l\'objet a été trouvé' : ', et l\'arme a été trouvée') : '';
  return `${what} (${whenSaid(world, main.t)}) : ${source}${object}`;
}
