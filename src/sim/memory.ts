// Mémoire, rumeurs et attentes.
//
// - Un FAIT est un événement du monde dont quelqu'un se souvient : vu de ses yeux, ou entendu dire (et de qui).
// - Les RUMEURS : quand deux PNJ passent du temps ensemble, chacun raconte à l'autre ses faits les plus
//   intéressants que l'autre ne connaît pas. On se tait sur ceux qu'on apprécie (sauf devoir de son rôle).
// - Les ATTENTES : certains rôles et charges attendent quelque chose (un époux rentré la nuit, l'impôt au trésor…).
//   Une attente non remplie crée un fait « X a disparu ».
// - La DÉCOUVERTE : voir un corps dont on ignorait la mort crée un fait « on a retrouvé X mort ».

import { distance, heldItemId, type Character, type MemoryEntry, type Observation } from './character';
import type { WorldEvent } from './actions';
import { culprit, deathOf, describe, interest, isGoodDeed, nameFor, opinionDelta } from './facts';
import { isAsleep, canSee, lineOfSight } from './perception';
import { changeOpinion, opinion } from './social';
import { chargesOf } from './charges';
import { announceLearn, onLearn } from './bus';
import { TUNING } from '../data/tuning';
import { VILLAGERS, isFem } from '../data/villagers';
import type { World } from './world';

// ─── Ce qui intéresse (voir le registre des faits, facts.ts) ──────────────────

export { culprit, interest } from './facts';

/** Les faits graves : ceux qu'un garde rapporte au capitaine sans attendre. */
export function isGrave(e: WorldEvent): boolean {
  return interest(e) >= 60;
}

// ─── Savoir ─────────────────────────────────────────────────────────────────

export function knows(c: Character, eventId: number): boolean {
  return c.memory.some((m) => m.eventId === eventId);
}

/** `c` sait-il que `x` est mort ? (il l'a vu, on le lui a dit, il a trouvé le corps, il a assisté à l'exécution…) */
export function knowsDeath(world: World, c: Character, xId: string): boolean {
  return c.memory.some((m) => {
    const e = world.eventById(m.eventId);
    return !!e && deathOf(e) === xId;
  });
}

/** `c` sait-il que `x` a disparu ? */
export function knowsMissing(world: World, c: Character, xId: string): boolean {
  return c.memory.some((m) => {
    const e = world.eventById(m.eventId);
    return e?.verb === 'disparait' && e.actor === xId;
  });
}

/** Le fait, raconté en une phrase (par `speaker`, à `listener`). */
export function describeFact(world: World, e: WorldEvent, speaker?: string, listener?: string): string {
  return describe(world, e, { speaker, listener });
}

// ─── Apprendre un fait ──────────────────────────────────────────────────────

/**
 * `c` apprend un fait (vu ou entendu). Renvoie faux s'il le savait déjà.
 * Une même information ne compte qu'une fois (identifiant d'événement).
 */
export function learn(world: World, c: Character, e: WorldEvent, source: MemoryEntry['source'], from?: string): boolean {
  if (c.isPlayer || knows(c, e.id)) return false;
  c.memory.push({ eventId: e.id, source, from, confidence: beliefStrength(world, c, e, source, from) });
  pruneMemory(world, c);
  const guilty = culprit(e);
  if (guilty && guilty !== c.id) {
    const d = opinionDelta(c, e);
    changeOpinion(c, guilty, source === 'vu' ? d : d * TUNING.heardFactor);
  }
  // Une bonne action (cadeau, aide) vue ou racontée : on apprécie un peu plus son auteur.
  if (isGoodDeed(e) && e.actor !== c.id && e.target !== c.id) {
    changeOpinion(c, e.actor, source === 'vu' ? TUNING.goodDeedSeen : TUNING.goodDeedSeen * TUNING.heardFactor);
  }
  // Le reste (rapports, justice, succession…) : chaque système réagit de son côté (voir bus.ts).
  announceLearn(world, c, e, source);
  return true;
}

// Un garde qui apprend un fait grave (ou une disparition) va le rapporter à son supérieur.
// N'importe qui qui découvre un corps court prévenir le capitaine (ou le roi, s'il n'y a pas de capitaine).
onLearn('rapport', 10, (world, c, e) => {
  if (mustReport(world, c, e)) planReport(world, c);
});

function pruneMemory(world: World, c: Character): void {
  if (c.memory.length <= TUNING.memoryMax) return;
  // On oublie d'abord ce qui est le moins intéressant, puis le plus ancien.
  const scored = c.memory.map((m, i) => ({ m, i, s: interest(world.eventById(m.eventId)!) }));
  scored.sort((a, b) => a.s - b.s || a.i - b.i);
  const drop = new Set(scored.slice(0, c.memory.length - TUNING.memoryMax).map((x) => x.m));
  c.memory = c.memory.filter((m) => !drop.has(m));
}

// ─── Rapports aux autorités ─────────────────────────────────────────────────

/** À qui ce personnage doit rapporter les faits graves. */
export function superiorOf(world: World, c: Character): Character | undefined {
  const get = (id: string | null) => (id ? world.byId(id) : undefined);
  const mine = chargesOf(world.charges, c.id);
  if (mine.includes('roi')) return undefined;
  const king = get(world.charges.roi);
  if (mine.includes('capitaine')) return king;
  // Les gardes rapportent tout ce qui est grave ; les autres, seulement un corps qu'ils ont trouvé.
  // Redondance : si le capitaine est mort (ou disparu) à sa connaissance, on va voir le roi directement.
  const cap = get(world.charges.capitaine);
  const capGone = !cap || (!cap.alive && knowsDeath(world, c, cap.id)) || knowsMissing(world, c, cap.id);
  return capGone ? king : cap;
}

/**
 * Ce que ce personnage a le devoir de rapporter : tout fait grave pour un garde ou le capitaine ;
 * pour les autres, un corps trouvé ou une mort vue de ses yeux.
 */
function mustReport(world: World, c: Character, e: WorldEvent): boolean {
  if (c.cls === 'garde' || world.charges.capitaine === c.id) return isGrave(e) || e.verb === 'disparait';
  if (e.verb === 'decouvre' && e.actor === c.id) return true;
  // Voir quelqu'un mourir (tué ou non), c'est comme trouver le corps : on va prévenir.
  const seen = c.memory.some((m) => m.eventId === e.id && m.source === 'vu');
  return seen && !!deathOf(e);
}

/** Faits graves que `c` connaît et que `boss` ignore. */
export function factsToReport(world: World, c: Character, boss: Character): WorldEvent[] {
  return c.memory.map((m) => world.eventById(m.eventId)!)
    .filter((e) => e && mustReport(world, c, e) && !knows(boss, e.id));
}

function planReport(world: World, c: Character): void {
  const boss = superiorOf(world, c);
  if (!boss || boss === c || !boss.alive || boss.isPlayer || c.brain.mission || c.isPlayer) return;
  if (factsToReport(world, c, boss).length === 0) return;
  if ((c.brain.cooldowns.rapport ?? -Infinity) > world.clock.t) return;
  c.brain.mission = { kind: 'rapport', step: 'aller', targetId: boss.id, queue: [], accepted: [], gold: 0, deadline: 0 };
}

// ─── Rumeurs ────────────────────────────────────────────────────────────────

/** Le PNJ est-il disponible pour bavarder (posé quelque part, éveillé, au calme) ? */
function idle(c: Character): boolean {
  return c.alive && !c.offmap && !c.isPlayer && c.brain.mode === 'routine' && c.brain.path.length === 0 &&
    !isAsleep(c) && !(c.brain.request && c.brain.request.answer === undefined);
}

/** Se tait-il sur ce fait, pour protéger le coupable qu'il apprécie ? */
export function keepsQuiet(teller: Character, e: WorldEvent): boolean {
  const guilty = culprit(e);
  if (!guilty || guilty === teller.id) return guilty === teller.id; // on ne se dénonce pas soi-même
  const dutyBonus = teller.cls === 'garde' ? TUNING.guardDutySilence : 0;
  return opinion(teller, guilty) + dutyBonus > TUNING.silenceThreshold;
}

/** Une nouvelle dépassée : « la garde recherche X » alors qu'il a déjà payé ou été jugé. */
export function obsolete(world: World, e: WorldEvent): boolean {
  return e.verb === 'recherche' && world.wanted[e.actor]?.eventId !== e.id;
}

/** Les faits que `a` a envie de raconter à `b`, du plus intéressant au moins intéressant. */
export function factsToTell(world: World, a: Character, b: Character): WorldEvent[] {
  return a.memory
    .map((m) => world.eventById(m.eventId)!)
    .filter((e) => e && interest(e) > 0 && !knows(b, e.id) && culprit(e) !== b.id && e.actor !== b.id && !keepsQuiet(a, e) &&
      !obsolete(world, e) && confidenceOf(a, e.id) >= TUNING.croyanceMin)
    .sort((x, y) => interest(y) - interest(x) || y.t - x.t)
    .slice(0, TUNING.factsPerTalk);
}

/** B croit-il ce que A lui raconte ? Il faut un minimum de confiance. */
function believes(b: Character, a: Character): boolean {
  return opinion(b, a.id) > TUNING.trustThreshold;
}

/** Une conversation entre deux PNJ : chacun raconte à l'autre. Renvoie vrai si quelque chose a été dit. */
export function converse(world: World, a: Character, b: Character): boolean {
  let said = false;
  for (const [x, y] of [[a, b], [b, a]] as const) {
    const facts = factsToTell(world, x, y);
    if (facts.length === 0) continue;
    if (!believes(y, x)) continue;
    for (const e of facts) {
      // On ne croit pas du mal de quelqu'un qu'on aime.
      const guilty = culprit(e);
      if (guilty && guilty !== y.id && opinion(y, guilty) > TUNING.closeThreshold) continue;
      learn(world, y, e, 'entendu', x.id);
    }
    if (!said) {
      x.brain.say = { text: describeFact(world, facts[0], x.id, y.id), icon: 'rumeur', from: world.clock.t, until: world.clock.t + 6 };
      said = true;
    }
  }
  return said;
}

/** Toutes les quelques secondes : les PNJ posés côte à côte bavardent. */
export function rumorTick(world: World): void {
  const people = world.characters.filter(idle);
  for (let i = 0; i < people.length; i++) {
    for (let j = i + 1; j < people.length; j++) {
      const a = people[i], b = people[j];
      if (distance(a.pos, b.pos) > TUNING.talkDistance) continue;
      if (!lineOfSight(world.map, a.pos, b.pos)) continue;
      const key = a.id < b.id ? `${a.id}|${b.id}` : `${b.id}|${a.id}`;
      if ((world.talkCooldowns.get(key) ?? -Infinity) > world.clock.t) continue;
      world.talkCooldowns.set(key, world.clock.t + TUNING.talkInterval);
      converse(world, a, b);
    }
  }
}

// ─── Découverte des corps ───────────────────────────────────────────────────

export function discoveryTick(world: World): void {
  const bodies = world.characters.filter((c) => !c.alive && !c.offmap);
  if (bodies.length === 0) return;
  for (const n of world.npcs) {
    if (!n.alive || n.offmap || isAsleep(n)) continue;
    for (const body of bodies) {
      if (body.id === n.id || knowsDeath(world, n, body.id)) continue;
      if (world.map.tile(Math.floor(body.pos.x), Math.floor(body.pos.y)) === 'eau') continue; // emporté par l'eau
      if (!canSee(world.map, n, body.pos, world.clock.hour)) continue;
      // Le corps d'un exécuté n'effraie personne : on sait pourquoi il est là.
      if (body.executed) {
        const ex = [...world.events].reverse().find((x) => x.verb === 'sanction' && x.detail === 'execution' && x.actor === body.id);
        if (ex) learn(world, n, ex, 'vu');
        continue;
      }
      discoverBody(world, n, body);
    }
  }
}

/** `n` découvre le corps de `body` : il crie, et ceux qui sont autour l'apprennent. */
export function discoverBody(world: World, n: Character, body: Character): void {
  // La signature du crime (l'arme) se voit sur le corps.
  const death = [...world.events].reverse().find((x) => x.verb === 'meurt' && x.actor === body.id);
  const e = world.emit({ actor: n.id, verb: 'decouvre', target: body.id, crime: null, pos: body.pos, item: death?.item });
  learn(world, n, e, 'vu');
  const name = nameFor(world, body.id);
  n.brain.say = { text: `Au secours ! ${name.charAt(0).toUpperCase() + name.slice(1)} est mort${isFem(body.id) ? 'e' : ''} !`, icon: 'alerte', from: world.clock.t, until: world.clock.t + 4 };
}

// ─── Attentes ───────────────────────────────────────────────────────────────

/** Crée le fait « X a disparu », connu de celui qui l'attendait (une seule fois). */
export function reportMissing(world: World, waiter: Character, missing: Character, where: string): void {
  if (knowsMissing(world, waiter, missing.id) || knowsDeath(world, waiter, missing.id)) return;
  const e = world.addFact({ actor: missing.id, verb: 'disparait', crime: null, pos: missing.pos, detail: where });
  learn(world, waiter, e, 'vu');
  waiter.brain.say = { text: `Où est passé ${missing.name} ?`, icon: 'alerte', from: world.clock.t, until: world.clock.t + 4 };
}

function spouseOf(id: string): string | undefined {
  const def = VILLAGERS.find((v) => v.id === id);
  const l = def?.links?.find((x) => x.kind === 'epoux');
  if (l) return l.with;
  return VILLAGERS.find((v) => v.links?.some((x) => x.kind === 'epoux' && x.with === id))?.id;
}

/** La nuit (23 h), chacun attend son conjoint à la maison. */
export function expectSpouses(world: World): void {
  for (const c of world.npcs) {
    if (!c.alive || c.offmap) continue;
    const sid = spouseOf(c.id);
    const s = sid ? world.byId(sid) : undefined;
    if (!s) continue;
    // Il faut être soi-même rentré (couché chez soi), et que le conjoint ne soit pas là.
    if (c.brain.activityLabel !== 'dort' || c.brain.path.length > 0 || c.brain.mode !== 'routine') continue;
    if (s.attrs.maison !== c.attrs.maison) continue;
    if (s.alive && distance(s.pos, c.pos) <= 6) continue;
    if (s.alive && (s.offmap || s.brain.mission)) continue; // en voyage ou en service : il le sait
    reportMissing(world, c, s, 'n\'est pas rentré cette nuit');
  }
}

function livingKing(world: World): Character | undefined {
  const k = world.charges.roi ? world.byId(world.charges.roi) : undefined;
  return k && k.alive ? k : undefined;
}

/** Jour 1, 13 h : le roi attend l'impôt (seulement si la collecte a vraiment été lancée aujourd'hui). */
export function expectTax(world: World): void {
  const king = livingKing(world);
  const day = world.clock.day;
  if (!king || !world.due.has(`collecte:${day}`) || world.lastTaxDeposit?.day === day) return;
  const col = world.charges.collecteur ? world.byId(world.charges.collecteur) : undefined;
  if (col && !col.brain.mission) reportMissing(world, king, col, 'n\'a pas rapporté l\'impôt');
}

/** À l'aube : on enterre les morts dont quelqu'un connaît le décès (famille ou garde). */
export function buryTheDead(world: World): void {
  for (const c of world.characters) {
    if (c.alive || c.buried || c.isPlayer) continue;
    if (!world.npcs.some((n) => n.alive && knowsDeath(world, n, c.id))) continue;
    c.buried = true;
    c.offmap = true;
  }
}

// ─── Ce qu'on voit de ses yeux ───────────────────────────────────────────────

/**
 * Chaque seconde : chacun note qui il voit vivant. Voir vivant quelqu'un qu'on croyait mort ou disparu
 * dément la nouvelle (et celui qui l'avait racontée y perd en crédit si c'était un mensonge).
 */
export function observeTick(world: World): void {
  const hour = world.clock.hour;
  for (const c of world.npcs) {
    if (!c.alive || c.offmap || isAsleep(c)) continue;
    for (const x of world.characters) {
      if (x === c || !x.alive || x.offmap || distance(x.pos, c.pos) > 8) continue;
      if (!canSee(world.map, c, x.pos, hour)) continue;
      const hid = heldItemId(x);
      c.observed[x.id] = { t: world.clock.t, pos: { x: x.pos.x, y: x.pos.y }, held: hid ? world.items.get(hid)?.kind : undefined };
      refute(world, c, x);
    }
  }
}

/**
 * `c` oublie un fait qu'il croyait (un mensonge démenti ou réfuté) : il rend l'estime qu'il avait retirée
 * à celui que ce fait accusait.
 */
export function forget(world: World, c: Character, eventId: number): void {
  const m = c.memory.find((x) => x.eventId === eventId);
  if (!m) return;
  c.memory = c.memory.filter((x) => x !== m);
  const e = world.eventById(eventId);
  const guilty = e ? culprit(e) : undefined;
  if (e && guilty && guilty !== c.id) {
    const d = opinionDelta(c, e);
    changeOpinion(c, guilty, -(m.source === 'vu' ? d : d * TUNING.heardFactor));
  }
}

function refute(world: World, c: Character, x: Character): void {
  const wrong = c.memory.filter((m) => {
    const e = world.eventById(m.eventId);
    return !!e && (deathOf(e) === x.id || (e.verb === 'disparait' && e.actor === x.id));
  });
  if (wrong.length === 0) return;
  for (const m of wrong) {
    const e = world.eventById(m.eventId)!;
    forget(world, c, m.eventId);
    if (e.lie && m.from) changeOpinion(c, m.from, TUNING.fausseNouvelle);
  }
  c.brain.say = { text: `${x.isPlayer ? 'L\'étranger' : x.name} ! ${x.isPlayer ? 'Tu es' : isFem(x.id) ? 'Elle est' : 'Il est'} bien là !`, icon: 'alerte', from: world.clock.t, until: world.clock.t + 3 };
}

// ─── La confiance dans ce qu'on croit ────────────────────────────────────────

/**
 * À quel point `c` croit ce fait : 1 s'il l'a vu. Entendu : la confiance de celui qui le raconte,
 * multipliée par l'estime qu'on lui porte (de 0,5 pour un inconnu détesté à 1 pour un proche).
 * Une rumeur s'affaiblit donc à chaque bouche ; trop faible, on ne la répète plus.
 */
export function beliefStrength(world: World, c: Character, e: WorldEvent, source: MemoryEntry['source'], from?: string): number {
  if (source === 'vu') return 1;
  const teller = from ? world.byId(from) : undefined;
  const theirs = teller && !teller.isPlayer ? confidenceOf(teller, e.id) : 1;
  const trust = from ? Math.max(-100, Math.min(100, opinion(c, from))) : 0;
  return theirs * (0.75 + 0.25 * (trust / 100));
}

export function confidenceOf(c: Character, eventId: number): number {
  const m = c.memory.find((x) => x.eventId === eventId);
  if (!m) return 0;
  return m.confidence ?? (m.source === 'vu' ? 1 : 0.75);
}

/** Le dernier état observé de `xId` par `c` (rien s'il ne l'a jamais vu). */
export function lastKnown(c: Character, xId: string): Observation | undefined {
  return c.observed[xId];
}

// ─── L'appel du soir (implacable) ───────────────────────────────────────────

/**
 * Chaque soir, chaque responsable fait l'appel des siens et remarque les absents (morts ou disparus) :
 * le roi ses nobles, le capitaine ses gardes, le tavernier les villageois. Pas de responsable ? Son supérieur
 * s'en charge (pas de capitaine → le roi ; pas de tavernier → le capitaine).
 */
export function eveningRollCall(world: World): void {
  const get = (id: string | null) => {
    const x = id ? world.byId(id) : undefined;
    return x && x.alive && !x.isPlayer ? x : undefined;
  };
  const king = get(world.charges.roi);
  const cap = get(world.charges.capitaine) ?? king;
  const tav = get(world.charges.tavernier) ?? cap;
  const groups: [Character | undefined, (c: Character) => boolean][] = [
    [king, (c) => c.cls === 'courtisan' && c.id !== world.charges.roi],
    [cap, (c) => c.cls === 'garde'],
    [tav, (c) => ['fermier', 'bucheron', 'saunier'].includes(c.cls)],
  ];
  for (const [resp, belongs] of groups) {
    if (!resp) continue;
    for (const x of world.npcs) {
      if (x === resp || !belongs(x) || x.alive || x.buried) continue;
      reportMissing(world, resp, x, 'manque à l\'appel du soir');
    }
  }
}
