// Les preuves (Q46-Q47).
//
// - Chaque crime a une SIGNATURE : l'arme du meurtre, l'objet volé.
// - Les vols se REMARQUENT : un propriétaire qui voit son coffre vidé ou un de ses biens disparu le dit.
// - On peut GLISSER un objet dans la poche de quelqu'un (par derrière) ; chaque soir, chacun vide ses poches.
// - Voir quelqu'un avec un objet qui correspond à un crime non résolu crée un INDICE contre lui.
// - On peut DÉNONCER quelqu'un à la garde : un garde va le fouiller.

import { distance, heldItemId, type Character } from './character';
import type { WorldEvent } from './actions';
import { COURONNE, ITEM_INFO, type Item, type ItemKind } from './items';
import { knows, learn } from './memory';
import { culprit, deathOf, kindOf, signature, victimOf } from './facts';
import { canSee, isAsleep } from './perception';
import { judge } from './justice';
import type { Vec } from './map';
import { TUNING } from '../data/tuning';
import { isFem } from '../data/villagers';
import type { World } from './world';

/** Un bien posé quelque part, que son propriétaire s'attend à retrouver. */
export interface Belonging {
  itemId: string;
  owner: string;
  kind: ItemKind;
  home: Vec;
  noticed: boolean;
}

function awakeHere(c: Character): boolean {
  return c.alive && !c.offmap && !c.isPlayer && !isAsleep(c) && c.brain.mode === 'routine' && c.jailedUntil === undefined;
}

// ─── Les vols se remarquent ─────────────────────────────────────────────────

function noticed(world: World, owner: Character, kind: ItemKind, detail: string, pos: Vec): void {
  const e = world.addFact({ actor: owner.id, verb: 'constate', crime: null, item: kind, pos, detail });
  learn(world, owner, e, 'vu');
  owner.brain.say = { text: `On m'a volé ${kind === 'or' ? 'mon or' : `ma ${ITEM_INFO[kind].label}`} !`, icon: 'alerte', from: world.clock.t, until: world.clock.t + 5 };
}

/** Le roi ou le capitaine découvre le trésor pillé : un fait qui circulera (« Le trésor du roi a été pillé ! »). */
function treasuryLooted(world: World, seer: Character): void {
  // Il crie : ceux qui sont autour l'apprennent aussi (et chacun le racontera).
  const e = world.emit({ actor: seer.id, verb: 'tresor-vole', crime: null, item: 'or', itemOwner: COURONNE, pos: seer.pos });
  learn(world, seer, e, 'vu');
  seer.brain.say = { text: 'Le trésor ! On a pillé le trésor du roi !', icon: 'alerte', from: world.clock.t, until: world.clock.t + 5 };
}

export function noticeThefts(world: World): void {
  for (const owner of world.npcs) {
    if (!awakeHere(owner)) continue;
    // Son coffre (et, pour le roi et le capitaine, le trésor de la couronne).
    // Le trésor est sous les yeux de toute la cour : le roi, le capitaine et les nobles qui travaillent dans la grande salle.
    const guardsTreasury = world.charges.roi === owner.id || world.charges.capitaine === owner.id || owner.cls === 'courtisan';
    for (const it of world.items.values()) {
      if (it.kind !== 'coffre' || !it.pos) continue;
      const crown = it.owner === COURONNE;
      if (it.owner !== owner.id && !(crown && guardsTreasury)) continue;
      // Le trésor se voit de toute la grande salle ; un coffre de maison, de près.
      if (distance(owner.pos, it.pos) > (crown ? 8 : 3) || !canSee(world.map, owner, it.pos, world.clock.hour)) continue;
      const gold = it.gold ?? 0;
      if (it.knownGold !== undefined && gold < it.knownGold) {
        if (crown) treasuryLooted(world, owner);
        else noticed(world, owner, 'or', 'son coffre a été vidé', it.pos);
      }
      it.knownGold = gold;
    }
    // Ses biens posés quelque part (les poules de Josse…).
    for (const b of world.belongings) {
      if (b.noticed || b.owner !== owner.id) continue;
      const it = world.items.get(b.itemId);
      const stillThere = it && ((it.pos && distance(it.pos, b.home) < 2.5) || it.carriedBy === owner.id);
      if (stillThere) continue;
      if (!canSee(world.map, owner, { x: b.home.x, y: b.home.y }, world.clock.hour)) continue;
      b.noticed = true;
      noticed(world, owner, b.kind, `on lui a volé une ${ITEM_INFO[b.kind].label}`, b.home);
    }
  }
}

// ─── Crimes non résolus et signatures ───────────────────────────────────────

export interface Unsolved {
  event: WorldEvent;
  kind: ItemKind;
  crime: 'vol' | 'meurtre';
  victim: string;
}

/** Les crimes que `c` connaît, dont il ignore le coupable, et qui ont une signature. */
export function unsolvedCrimes(world: World, c: Character): Unsolved[] {
  const facts = c.memory.map((m) => world.eventById(m.eventId)).filter((e): e is WorldEvent => !!e);
  // Les morts dont il connaît le coupable.
  const solvedDeaths = new Set(facts.filter((e) => culprit(e) && deathOf(e)).map((e) => deathOf(e)!));
  const out: Unsolved[] = [];
  for (const e of facts) {
    const sig = signature(e);
    if (!sig) continue;
    const k = kindOf(e);
    if (k === 'vol-constate') out.push({ event: e, kind: sig, crime: 'vol', victim: victimOf(e)! });
    const dead = deathOf(e);
    if ((k === 'decouverte' || (k === 'mort' && !culprit(e))) && dead && !solvedDeaths.has(dead)) {
      out.push({ event: e, kind: sig, crime: 'meurtre', victim: dead });
    }
  }
  return out;
}

/** Poids d'un indice : une épée rend peu suspect (tous les gardes en portent), et jamais un garde. */
export function evidenceWeight(holder: Character, kind: ItemKind): number {
  if (kind === 'epee') return holder.cls === 'garde' ? 0 : TUNING.indiceEpee;
  return TUNING.indice;
}

/** Crée l'indice « X avait sur lui l'objet du crime », vu par `seer`. */
export function makeEvidence(world: World, seer: Character, holder: Character, u: Unsolved): WorldEvent | undefined {
  const w = evidenceWeight(holder, u.kind);
  if (w <= 0 || holder.id === u.victim) return undefined;
  const k = `${holder.id}:${u.event.id}`;
  const existing = world.evidence[k];
  if (existing !== undefined) {
    const e = world.eventById(existing);
    if (e && !knows(seer, e.id)) learn(world, seer, e, 'vu');
    return e;
  }
  const e = world.addFact({
    actor: holder.id, verb: 'preuve', crime: u.crime, target: u.victim, item: u.kind, pos: holder.pos,
    crimeId: u.event.id, weight: w,
  });
  world.evidence[k] = e.id;
  learn(world, seer, e, 'vu');
  return e;
}

/** Chaque seconde : celui qui voit quelqu'un tenir l'objet d'un crime non résolu le remarque. */
export function evidenceTick(world: World): void {
  for (const seer of world.npcs) {
    if (!awakeHere(seer)) continue;
    const unsolved = unsolvedCrimes(world, seer);
    if (unsolved.length === 0) continue;
    for (const x of world.characters) {
      if (x === seer || !x.alive || x.offmap || distance(x.pos, seer.pos) > 6) continue;
      const id = heldItemId(x);
      const it = id ? world.items.get(id) : undefined;
      if (!it) continue;
      const u = unsolved.find((v) => v.kind === it.kind);
      if (!u || !canSee(world.map, seer, x.pos, world.clock.hour)) continue;
      const before = Object.keys(world.evidence).length;
      const e = makeEvidence(world, seer, x, u);
      if (e && Object.keys(world.evidence).length > before) {
        const what = u.crime === 'meurtre' ? `comme l'assassin de ${world.byId(u.victim)?.name ?? '?'}` : `comme ce qu'on a volé à ${world.byId(u.victim)?.name ?? '?'}`;
        const who = x.isPlayer ? 'L\'étranger' : x.name;
        seer.brain.say = { text: `${who} a ${an(it.kind)}… ${what} !`, icon: 'alerte', from: world.clock.t, until: world.clock.t + 5 };
      }
    }
  }
}

// ─── Les poches ─────────────────────────────────────────────────────────────

/** Ce qu'on garde sur soi le soir : ses propres armes. */
function keepsOnHim(c: Character, it: Item): boolean {
  return it.owner === c.id && !!ITEM_INFO[it.kind].weapon;
}

/** 22 h : chacun vide ses poches dans son coffre (ce qui n'est pas à lui disparaît avec). */
export function emptyPockets(world: World): void {
  for (const c of world.npcs) {
    if (!c.alive) continue;
    for (const id of [...c.inventory]) {
      const it = world.items.get(id);
      if (it && !keepsOnHim(c, it)) world.removeItem(id);
    }
  }
}

// ─── Dénoncer ───────────────────────────────────────────────────────────────

/**
 * Les crimes que `c` attribue déjà à `xId` (il a vu, ou on lui a raconté, que c'est lui) : une fouille
 * cherche alors l'objet qui le prouverait (l'arme du meurtre, l'objet volé).
 */
export function suspectedCrimes(world: World, c: Character, xId: string): Unsolved[] {
  const out: Unsolved[] = [];
  for (const m of c.memory) {
    const e = world.eventById(m.eventId);
    if (!e || culprit(e) !== xId || e.verb === 'preuve') continue;
    const k = kindOf(e);
    const victim = victimOf(e);
    if (!victim) continue;
    if (k === 'vol' && e.item && e.item !== 'or') out.push({ event: e, kind: e.item, crime: 'vol', victim });
    if (k === 'meurtre' || k === 'mort') {
      // La signature d'un meurtre, c'est l'arme : celle qu'on a vue sur le corps.
      const death = [...world.events].reverse().find((x) => x.verb === 'meurt' && x.actor === victim);
      const weapon = death?.item ?? e.item;
      if (weapon) out.push({ event: e, kind: weapon, crime: 'meurtre', victim });
    }
  }
  return out;
}

/** « une dague », « un pain », « de l'or ». */
function an(kind: ItemKind): string {
  return kind === 'or' ? 'de l\'or' : `${ITEM_INFO[kind].fem ? 'une' : 'un'} ${ITEM_INFO[kind].label}`;
}

/** Le garde fouille `x` : un objet qui correspond à un crime qu'il connaît devient un indice. */
export function search(world: World, guard: Character, x: Character, denouncer?: Character): { found: boolean; text: string } {
  // Le garde cherche un objet lié à un crime qu'il connaît… ou dont le dénonciateur lui parle :
  // ce qu'il a entendu dire, et (s'il est lui-même le voleur) le vol qu'il a commis.
  const unsolved = [...unsolvedCrimes(world, guard), ...suspectedCrimes(world, guard, x.id)];
  if (denouncer) {
    unsolved.push(...unsolvedCrimes(world, denouncer), ...suspectedCrimes(world, denouncer, x.id));
    for (const e of world.events) {
      if (e.actor === denouncer.id && e.crime === 'vol' && e.item && e.item !== 'or' && !e.lie) {
        unsolved.push({ event: e, kind: e.item, crime: 'vol', victim: e.target ?? e.itemOwner ?? '' });
      }
    }
  }
  for (const id of x.inventory) {
    const it = world.items.get(id)!;
    const u = unsolved.find((v) => v.kind === it.kind && v.victim !== x.id);
    if (!u) continue;
    // Le garde apprend de quel crime il s'agit (« on a volé une poule à Josse »).
    if (!knows(guard, u.event.id) && u.event.actor !== denouncer?.id) learn(world, guard, u.event, 'entendu', denouncer?.id);
    // Il sait d'où vient l'objet s'il l'a reçu en cadeau : la preuve se retourne contre celui qui le lui a offert.
    const giver = it.givenBy && it.givenBy !== x.id ? world.byId(it.givenBy) : undefined;
    if (giver) {
      const ge = makeEvidence(world, guard, giver, u);
      if (!ge) continue;
      judge(world, guard, true, giver.id);
      const gname = giver.isPlayer ? 'l\'étranger' : giver.name;
      x.brain.say = { text: `C'est ${gname} qui me l'a offert !`, icon: 'alerte', from: world.clock.t, until: world.clock.t + 4 };
      return { found: true, text: `${x.isPlayer ? 'L\'étranger' : x.name} avait ${an(it.kind)} sur ${isFem(x.id) ? 'elle' : 'lui'}… mais c'est ${gname} qui lui en a fait cadeau ! Voilà qui est intéressant.` };
    }
    const e = makeEvidence(world, guard, x, u);
    if (!e) continue;
    // Un indice ne suffit pas : il faut que quelqu'un l'accuse (ce que le garde sait déjà, ou ce qu'on lui dira).
    judge(world, guard, true, x.id);
    const who = x.isPlayer ? 'L\'étranger' : x.name;
    const what = an(it.kind);
    const fem = isFem(x.id);
    const on = fem ? 'elle' : 'lui';
    const like = u.crime === 'meurtre' ? `comme l'assassin de ${world.byId(u.victim)?.name ?? '?'}` : `comme ce qu'on a volé à ${world.byId(u.victim)?.name ?? '?'}`;
    const w = world.wanted[x.id];
    if (w) return { found: true, text: `${who} avait ${what} sur ${on}, ${like}. Avec ce qu'on en dit, c'est assez : ${w.sentence === 'amende' ? `${fem ? 'elle' : 'il'} paiera l'amende` : `on va ${fem ? 'la' : 'le'} juger`}.` };
    return { found: true, text: `${who} avait ${what} sur ${on}… ${like}. Mais ça ne prouve rien tant que personne ne l'accuse.` };
  }
  if (denouncer) {
    const op = guard.opinions[denouncer.id] ?? 0;
    guard.opinions[denouncer.id] = Math.max(-100, op + TUNING.denonciationFausse);
  }
  return { found: false, text: `${x.isPlayer ? 'L\'étranger' : x.name} n'avait rien de suspect sur ${isFem(x.id) ? 'elle' : 'lui'}.` };
}
