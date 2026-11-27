// La justice : statut légal, sommation, sanctions.
//
// - Le statut légal d'une personne n'est pas un compteur : c'est une décision de la garde,
//   prise à partir de ce qu'elle sait (un garde témoin, ou le capitaine qui reçoit les rapports).
// - Les petits délits (vol) sont jugés à la réunion des gardes du jour 4 ; les crimes graves dès que
//   le capitaine les apprend ; un garde témoin agit sur-le-champ.
// - Un garde qui reconnaît une personne recherchée la somme de se rendre (verbe Demander).
//   Accepter = subir la sanction. Refuser ou fuir = combat, et la sanction s'aggrave.
// - Sanctions : amende (vol), cachot jusqu'au lendemain (agression, refus d'obtempérer),
//   exécution (meurtre, empoisonnement).

import { distance, isKO, type Character } from './character';
import type { WorldEvent } from './actions';
import { culprit, knows, learn } from './memory';
import { opinion } from './social';
import { COURONNE } from './items';
import { PLACES } from '../data/places';
import { TUNING } from '../data/tuning';
import type { World } from './world';

export type Sentence = 'amende' | 'cachot' | 'execution';

export const SENTENCE_LABEL: Record<Sentence, string> = {
  amende: `une amende de ${TUNING.amende} pièces (et la saisie des objets volés)`,
  cachot: 'le cachot jusqu\'à demain matin',
  execution: 'la mort',
};

const SEVERITY: Record<Sentence, number> = { amende: 1, cachot: 2, execution: 3 };

export interface Wanted {
  sentence: Sentence;
  /** Le fait « X est recherché » (ceux qui le connaissent savent qu'il faut l'arrêter). */
  eventId: number;
  /** Faits qui ont mené à cette décision (ils ne seront plus jugés une deuxième fois). */
  crimes: number[];
}

/** La sanction que mérite un fait. */
export function sentenceFor(e: WorldEvent): Sentence | undefined {
  if (e.verb === 'meurt') return e.target && !e.legit ? 'execution' : undefined;
  switch (e.crime) {
    case 'vol': return 'amende';
    case 'agression': return 'cachot';
    case 'meurtre':
    case 'empoisonnement': return 'execution';
    default: return undefined;
  }
}

/** La garde déclare `culpritId` recherché (ou aggrave sa sanction). `by` connaît la décision. */
export function declareWanted(world: World, culpritId: string, sentence: Sentence, crimes: number[], by: Character): void {
  const current = world.wanted[culpritId];
  const judged = new Set(world.judged);
  const fresh = crimes.filter((id) => !judged.has(id) && !current?.crimes.includes(id));
  if (current && SEVERITY[current.sentence] >= SEVERITY[sentence]) {
    current.crimes.push(...fresh);
    return;
  }
  const e = world.addFact({ actor: culpritId, verb: 'recherche', crime: null, pos: by.pos, detail: sentence });
  world.wanted[culpritId] = { sentence, eventId: e.id, crimes: [...(current?.crimes ?? []), ...fresh] };
  learn(world, by, e, 'vu');
  const c = world.byId(culpritId);
  if (c?.isPlayer) world.say(`La garde te recherche : tu risques ${SENTENCE_LABEL[sentence]}.`);
}

/**
 * Un garde (ou le capitaine) juge les crimes qu'il connaît.
 * `petty` : jugeant aussi les petits délits (réunion du jour 4, ou garde témoin).
 */
export function judge(world: World, judgeC: Character, petty: boolean): void {
  const byCulprit = new Map<string, { sentence: Sentence; crimes: number[] }>();
  const judged = new Set(world.judged);
  for (const m of judgeC.memory) {
    const e = world.eventById(m.eventId);
    if (!e || judged.has(e.id)) continue;
    const s = sentenceFor(e);
    const who = culprit(e);
    if (!s || !who || who === judgeC.id) continue;
    if (!petty && s === 'amende') continue;
    const cur = byCulprit.get(who);
    if (!cur) byCulprit.set(who, { sentence: s, crimes: [e.id] });
    else {
      cur.crimes.push(e.id);
      if (SEVERITY[s] > SEVERITY[cur.sentence]) cur.sentence = s;
    }
  }
  for (const [who, v] of byCulprit) {
    const c = world.byId(who);
    if (!c || !c.alive) continue;
    declareWanted(world, who, v.sentence, v.crimes, judgeC);
  }
}

/** Ce garde sait-il que `x` est recherché ? */
export function knowsWanted(world: World, guard: Character, xId: string): Wanted | undefined {
  const w = world.wanted[xId];
  return w && knows(guard, w.eventId) ? w : undefined;
}

/** Un garde peut-il se lancer dans une arrestation ? */
export function canArrest(guard: Character, t: number): boolean {
  return guard.alive && guard.cls === 'garde' && !guard.offmap && !isKO(guard, t) &&
    guard.brain.mode === 'routine' && guard.brain.mission?.kind !== 'escorte';
}

/** Le garde ferme-t-il les yeux ? (petit délit, et il apprécie beaucoup la personne) */
export function looksAway(guard: Character, x: Character, w: Wanted): boolean {
  return w.sentence === 'amende' && opinion(guard, x.id) > TUNING.fermerLesYeux;
}

/** Applique la sanction à `x`, par `guard`. */
export function applySentence(world: World, x: Character, guard: Character): void {
  const w = world.wanted[x.id];
  if (!w) return;
  world.judged.push(...w.crimes);
  delete world.wanted[x.id];
  if (w.sentence === 'execution') {
    world.addFact({ actor: x.id, verb: 'sanction', target: guard.id, crime: null, pos: x.pos, detail: 'execution' });
    if (x.isPlayer) world.say('« Au nom du roi. » La sentence est la mort.');
    world.kill(x, guard, 'est exécuté par la garde', true);
    return;
  }

  // Saisie des objets volés (ceux qui ne lui appartiennent pas) : rendus à leur propriétaire.
  for (const id of [...x.inventory]) {
    const it = world.items.get(id)!;
    if (it.owner && it.owner !== x.id) {
      const owner = it.owner === COURONNE ? undefined : world.byId(it.owner);
      if (owner && owner.alive) world.giveItem(owner, it);
      else world.removeItem(id);
    }
  }

  if (w.sentence === 'amende') {
    const paid = Math.min(x.gold, TUNING.amende);
    x.gold -= paid;
    const tresor = [...world.items.values()].find((i) => i.kind === 'coffre' && i.owner === COURONNE);
    if (tresor) tresor.gold = (tresor.gold ?? 0) + paid;
    world.addFact({ actor: x.id, verb: 'sanction', target: guard.id, crime: null, pos: x.pos, detail: 'amende' });
    if (x.isPlayer) world.say(`Tu paies ${paid} pièces d'amende. Te voilà quitte… pour cette fois.`);
    return;
  }

  // Cachot : jusqu'au lendemain 6 h.
  const day = world.clock.day;
  const release = day * 600 + (6 / 24) * 600; // jour suivant, 6 h (600 s = une journée)
  const spot = PLACES.cachot.spots[0];
  x.pos = { x: spot.x + 0.5, y: spot.y + 0.5 };
  x.jailedUntil = release;
  x.koUntil = undefined;
  x.hp = Math.max(1, x.hp);
  x.brain.path = [];
  x.brain.mission = undefined;
  x.brain.request = undefined;
  world.addFact({ actor: x.id, verb: 'sanction', target: guard.id, crime: null, pos: x.pos, detail: 'cachot' });
  // (pour le joueur, l'affichage fait un fondu au noir puis fait filer la nuit : voir WorldScene)
  if (x.isPlayer) world.say('Les gardes te jettent au cachot…');
}

/** Libère les prisonniers dont la peine est finie. */
export function releasePrisoners(world: World): void {
  for (const c of world.characters) {
    if (c.jailedUntil !== undefined && world.clock.t >= c.jailedUntil) {
      c.jailedUntil = undefined;
      c.hp = c.maxHp; // une nuit de repos, même sur la paille
      const out = PLACES.sortie_cachot.spots[0];
      c.pos = { x: out.x + 0.5, y: out.y + 0.5 };
      c.brain.activityKey = '';
      if (c.isPlayer) world.say('On t\'ouvre la porte du cachot. Tu es libre.');
    }
  }
}

/** Distance à laquelle un garde peut sommer quelqu'un de se rendre. */
export const ARREST_DISTANCE = 1.8;

export function closeEnough(a: Character, b: Character): boolean {
  return distance(a.pos, b.pos) <= ARREST_DISTANCE;
}
