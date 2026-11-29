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
  const regard = (n: Character) => Math.max(opinion(n, c.culprit), n.opinionBase[c.culprit] ?? 0);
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
  if (d.object) parts.push(c.kind === 'vol' ? 'l\'objet volé sur lui' : 'l\'arme sur lui');
  if (d.rumor >= TUNING.rumeurPreuve) parts.push(`${d.rumor} personnes qui le racontent`);
  const have = `${d.proofs} preuve${d.proofs > 1 ? 's' : ''} sur ${TUNING.preuvesArrestation}`;
  const what = parts.length ? ` : ${parts.join(', ')}` : '';
  if (d.proofs >= TUNING.preuvesArrestation) return `J'ai ${have}${what}. C'est assez : on l'arrête.`;
  const missing: string[] = [];
  if (!d.witnesses.length) missing.push('quelqu\'un qui l\'a vu faire');
  if (!d.object) missing.push(c.kind === 'vol' ? 'l\'objet volé sur lui' : 'l\'arme sur lui (qu\'on le fouille)');
  if (d.rumor < TUNING.rumeurPreuve) missing.push(`que ${TUNING.rumeurPreuve} personnes le racontent (${d.rumor} pour l'instant)`);
  return `J'ai ${have}${what}. Il me faut encore ${missing.join(', ou ')}.`;
}
