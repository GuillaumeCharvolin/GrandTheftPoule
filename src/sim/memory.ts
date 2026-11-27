// Mémoire, rumeurs et attentes.
//
// - Un FAIT est un événement du monde dont quelqu'un se souvient : vu de ses yeux, ou entendu dire (et de qui).
// - Les RUMEURS : quand deux PNJ passent du temps ensemble, chacun raconte à l'autre ses faits les plus
//   intéressants que l'autre ne connaît pas. On se tait sur ceux qu'on apprécie (sauf devoir de son rôle).
// - Les ATTENTES : certains rôles et charges attendent quelque chose (un époux rentré la nuit, l'impôt au trésor…).
//   Une attente non remplie crée un fait « X a disparu ».
// - La DÉCOUVERTE : voir un corps dont on ignorait la mort crée un fait « on a retrouvé X mort ».

import { distance, type Character, type MemoryEntry } from './character';
import type { WorldEvent } from './actions';
import { isAsleep, canSee, lineOfSight } from './perception';
import { changeOpinion, opinion } from './social';
import { chargesOf } from './charges';
import { judge } from './justice';
import { ITEM_INFO } from './items';
import { TUNING } from '../data/tuning';
import { VILLAGERS } from '../data/villagers';
import type { World } from './world';

// ─── Ce qui intéresse ───────────────────────────────────────────────────────

/** Intérêt d'un fait : ce qu'on a envie de raconter en premier. 0 = on n'en parle pas. */
export function interest(e: WorldEvent): number {
  if (e.verb === 'decouvre') return 95;
  if (e.verb === 'donne' || e.verb === 'aide') return 25;
  if (e.verb === 'couronne') return 90;
  if (e.verb === 'acquitte') return 70;
  if (e.verb === 'constate') return 45;
  // Moins intéressant que le crime lui-même : on raconte d'abord ce qu'il a fait.
  if (e.verb === 'recherche') return 30;
  if (e.verb === 'sanction' && e.detail === 'execution') return 80;
  if (e.verb === 'menace') return 85;
  if (e.verb === 'paix') return 60;
  if (e.verb === 'disparait') return 55;
  switch (e.crime) {
    case 'mort': return e.legit ? 60 : 100;
    case 'meurtre': return 100;
    case 'empoisonnement': return 90;
    case 'faux-temoignage': return 75;
    case 'agression': return 65;
    case 'vol': return 40;
    case 'bousculade': return 15;
    default: return 0;
  }
}

/** Les faits graves : ceux qu'un garde rapporte au capitaine sans attendre. */
export function isGrave(e: WorldEvent): boolean {
  return interest(e) >= 60;
}

/** Celui à qui le fait nuit (l'auteur d'un crime). */
export function culprit(e: WorldEvent): string | undefined {
  if (e.verb === 'meurt') return e.target && !e.legit ? e.target : undefined;
  if (e.crime && e.crime !== 'mort') return e.actor;
  return undefined;
}

// ─── Savoir ─────────────────────────────────────────────────────────────────

export function knows(c: Character, eventId: number): boolean {
  return c.memory.some((m) => m.eventId === eventId);
}

/** `c` sait-il que `x` est mort ? (il l'a vu, on le lui a dit, ou il a trouvé le corps) */
export function knowsDeath(world: World, c: Character, xId: string): boolean {
  return c.memory.some((m) => {
    const e = world.eventById(m.eventId);
    return !!e && ((e.verb === 'meurt' && e.actor === xId) || (e.verb === 'decouvre' && e.target === xId) ||
      (e.verb === 'sanction' && e.detail === 'execution' && e.actor === xId) ||
      (e.crime === 'meurtre' && e.target === xId));
  });
}

/** `c` sait-il que `x` a disparu ? */
export function knowsMissing(world: World, c: Character, xId: string): boolean {
  return c.memory.some((m) => {
    const e = world.eventById(m.eventId);
    return e?.verb === 'disparait' && e.actor === xId;
  });
}

/** Nom tel que les PNJ le disent. */
function who(world: World, id: string | null | undefined): string {
  if (!id) return 'quelqu\'un';
  if (id === 'couronne') return 'la couronne';
  const c = world.byId(id);
  if (!c) return 'quelqu\'un';
  return c.cls === 'sans-metier' ? 'l\'étranger' : c.name;
}

/** Le fait, raconté en une phrase. */
export function describeFact(world: World, e: WorldEvent): string {
  const a = who(world, e.actor);
  const t = who(world, e.target);
  switch (e.verb) {
    case 'decouvre': return `On a retrouvé ${t} mort !`;
    case 'disparait': return `${cap(a)} a disparu.`;
    case 'meurt': return e.target && !e.legit ? `${cap(t)} a tué ${a} !` : `${cap(a)} est mort.`;
    case 'donne': return `${cap(a)} a offert ${e.item === 'or' ? (e.detail ?? 'de l\'or') : 'un cadeau'} à ${t}.`;
    case 'aide': return `${cap(a)} a aidé ${t} au travail.`;
    case 'couronne': return `${cap(a)} est notre nouveau roi !`;
    case 'acquitte': return `${cap(a)} a été jugé innocent !`;
    case 'constate': return `On a volé ${e.item === 'or' ? 'de l\'or' : `une ${ITEM_INFO[e.item!].label}`} à ${a} !`;
    case 'glisse': return `${cap(a)} a glissé ${e.item ? `une ${ITEM_INFO[e.item].label}` : 'quelque chose'} dans la poche de ${t} !`;
    case 'preuve': return e.crime === 'meurtre'
      ? `${cap(a)} avait une ${ITEM_INFO[e.item!].label} sur lui… comme l'assassin de ${t} !`
      : `${cap(a)} avait sur lui ${e.item === 'or' ? 'de l\'or' : `une ${ITEM_INFO[e.item!].label}`}… comme celle volée à ${t} !`;
    case 'recherche': return `La garde recherche ${a} !`;
    case 'ment': return `${cap(a)} a menti pour accuser ${t} !`;
    case 'sanction': return e.detail === 'execution' ? `${cap(a)} a été exécuté par la garde.` : `${cap(a)} a été puni par la garde.`;
    case 'menace': return 'Le royaume de l\'Est menace de nous faire la guerre ! La lettre de paix n\'est jamais arrivée.';
    case 'paix': return 'La lettre de paix est enfin arrivée à l\'Est. Ouf.';
    default: break;
  }
  switch (e.crime) {
    case 'vol': {
      const what = e.item === 'or' ? 'de l\'or' : e.item ? `un${e.item === 'poule' ? 'e' : ''} ${ITEM_INFO[e.item].label}` : 'quelque chose';
      return `${cap(a)} a volé ${what} à ${who(world, e.target ?? e.itemOwner)}.`;
    }
    case 'agression': return `${cap(a)} a attaqué ${t} !`;
    case 'meurtre': return `${cap(a)} a tué ${t} !`;
    case 'empoisonnement': return `${cap(a)} a versé du poison ${e.detail ?? ''} !`.replace('  ', ' ');
    case 'bousculade': return `${cap(a)} a bousculé ${t}.`;
    default: return `${cap(a)} a fait quelque chose.`;
  }
}

const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

// ─── Apprendre un fait ──────────────────────────────────────────────────────

/** Variation d'opinion envers le coupable, pour qui apprend le fait. */
function opinionDelta(w: Character, e: WorldEvent): number {
  if (e.verb === 'meurt') return e.target && !e.legit ? TUNING.seenMurder : 0;
  switch (e.crime) {
    case 'vol': {
      const victim = e.target ?? e.itemOwner;
      const close = victim === w.id || (victim === 'couronne' ? w.cls === 'garde' || w.cls === 'courtisan'
        : !!victim && opinion(w, victim) > TUNING.closeThreshold);
      return close ? TUNING.seenTheftOnMeOrClose : TUNING.seenTheft;
    }
    case 'bousculade': return TUNING.seenShove;
    case 'agression': return TUNING.seenAssault;
    case 'meurtre':
    case 'empoisonnement': return TUNING.seenMurder;
    case 'faux-temoignage': return TUNING.menteurDemasque;
    default: return 0;
  }
}

/**
 * `c` apprend un fait (vu ou entendu). Renvoie faux s'il le savait déjà.
 * Une même information ne compte qu'une fois (identifiant d'événement).
 */
export function learn(world: World, c: Character, e: WorldEvent, source: MemoryEntry['source'], from?: string): boolean {
  if (c.isPlayer || knows(c, e.id)) return false;
  c.memory.push({ eventId: e.id, source, from });
  pruneMemory(world, c);
  const guilty = culprit(e);
  if (guilty && guilty !== c.id) {
    const d = opinionDelta(c, e);
    changeOpinion(c, guilty, source === 'vu' ? d : d * TUNING.heardFactor);
  }
  // Une bonne action (cadeau, aide) vue ou racontée : on apprécie un peu plus son auteur.
  if ((e.verb === 'donne' || e.verb === 'aide') && e.actor !== c.id && e.target !== c.id) {
    changeOpinion(c, e.actor, source === 'vu' ? TUNING.goodDeedSeen : TUNING.goodDeedSeen * TUNING.heardFactor);
  }
  // Un garde qui apprend un fait grave (ou une disparition) va le rapporter à son supérieur.
  if (isGrave(e) || e.verb === 'disparait') planReport(world, c);
  // Le capitaine (ou le roi) juge les crimes graves dès qu'il les apprend (les petits délits attendent la réunion du jour 4).
  if (isGrave(e) && (world.charges.capitaine === c.id || world.charges.roi === c.id)) judge(world, c, false);
  return true;
}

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
  if (c.cls === 'garde') {
    // Redondance : si le capitaine est mort (ou disparu) à sa connaissance, le garde va voir le roi directement.
    const cap = get(world.charges.capitaine);
    const capGone = !cap || (!cap.alive && knowsDeath(world, c, cap.id)) || knowsMissing(world, c, cap.id);
    return capGone ? king : cap;
  }
  return undefined;
}

/** Faits graves que `c` connaît et que `boss` ignore. */
export function factsToReport(world: World, c: Character, boss: Character): WorldEvent[] {
  return c.memory.map((m) => world.eventById(m.eventId)!)
    .filter((e) => e && (isGrave(e) || e.verb === 'disparait') && !knows(boss, e.id));
}

function planReport(world: World, c: Character): void {
  const boss = superiorOf(world, c);
  if (!boss || !boss.alive || boss.isPlayer || c.brain.mission) return;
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
function obsolete(world: World, e: WorldEvent): boolean {
  return e.verb === 'recherche' && world.wanted[e.actor]?.eventId !== e.id;
}

/** Les faits que `a` a envie de raconter à `b`, du plus intéressant au moins intéressant. */
export function factsToTell(world: World, a: Character, b: Character): WorldEvent[] {
  return a.memory
    .map((m) => world.eventById(m.eventId)!)
    .filter((e) => e && interest(e) > 0 && !knows(b, e.id) && culprit(e) !== b.id && e.actor !== b.id && !keepsQuiet(a, e) &&
      !obsolete(world, e))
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
      x.brain.say = { text: describeFact(world, facts[0]), icon: 'rumeur', from: world.clock.t, until: world.clock.t + 6 };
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
      // La signature du crime (l'arme) se voit sur le corps.
      const death = [...world.events].reverse().find((x) => x.verb === 'meurt' && x.actor === body.id);
      const e = world.emit({ actor: n.id, verb: 'decouvre', target: body.id, crime: null, pos: body.pos, item: death?.item });
      learn(world, n, e, 'vu');
      n.brain.say = { text: `Au secours ! ${who(world, body.id)} est mort !`, icon: 'alerte', from: world.clock.t, until: world.clock.t + 4 };
    }
  }
}

// ─── Attentes ───────────────────────────────────────────────────────────────

/** Crée le fait « X a disparu », connu de celui qui l'attendait (une seule fois). */
function reportMissing(world: World, waiter: Character, missing: Character, where: string): void {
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

/** Vérifie les attentes à certaines heures (appelé quand l'heure change). */
export function checkExpectations(world: World, hour: number, weekday: number): void {
  const day = world.clock.day;

  // La nuit, chacun attend son conjoint à la maison.
  if (hour === 23) {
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

  const king = world.charges.roi ? world.byId(world.charges.roi) : undefined;
  if (!king || !king.alive) return;

  // Le roi attend l'impôt au trésor le jour 1 avant 13 h.
  // (seulement si la collecte a vraiment été lancée aujourd'hui : pas si la partie commence après 8 h)
  if (weekday === 1 && hour === 13 && world.due.has(`collecte:${day}`) && world.lastTaxDeposit?.day !== day) {
    const col = world.charges.collecteur ? world.byId(world.charges.collecteur) : undefined;
    if (col && !col.brain.mission) reportMissing(world, king, col, 'n\'a pas rapporté l\'impôt');
  }
  // Le roi attend le messager le jour 2 : ses ordres le matin, la réponse le soir.
  if (weekday === 2 && (hour === 9 || hour === 20) && world.due.has(`message:${day}`)) {
    const m = world.charges.messager ? world.byId(world.charges.messager) : undefined;
    const done = hour === 9 ? world.lastMessage?.day === day : world.lastMessage?.day === day && world.lastMessage.returned;
    if (m && !done && !(m.brain.mission && m.alive)) reportMissing(world, king, m, 'n\'est pas venu');
  }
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
