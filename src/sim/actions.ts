// Les verbes du jeu : Prendre, Poser, Attaquer, Acheter (et vendre).
// Ils sont identiques pour le joueur, les PNJ et (plus tard) les Jokers.
// Le sens de l'action (vol, meurtre…) vient de l'objet et du contexte, pas du verbe.

import { distance, heldItemId, isKO, type Character } from './character';
import { COURONNE, ITEM_INFO, itemLabel, type Item, type ItemKind } from './items';
import type { Vec } from './map';
import { canSee, isAsleep, isBehind, lineOfSight } from './perception';
import type { World } from './world';
import { TUNING } from '../data/tuning';
import { isFem } from '../data/villagers';

export type Crime = 'vol' | 'bousculade' | 'agression' | 'meurtre' | 'faux-temoignage' | 'mort' | null;

export interface WorldEvent {
  id: number;
  /** Instant (horloge du monde, en secondes). */
  t: number;
  actor: string;
  verb: 'prend' | 'pose' | 'attaque' | 'achete' | 'vend' | 'meurt' | 'disparait' | 'decouvre'
    | 'recherche' | 'sanction' | 'donne' | 'aide' | 'couronne' | 'acquitte' | 'ment'
    | 'constate' | 'glisse' | 'preuve' | 'tresor-vole' | 'non-paye' | 'refuse-impot' | 'dement';
  target?: string;
  item?: ItemKind;
  /** À qui appartenait l'objet. */
  itemOwner?: string | null;
  crime: Crime;
  pos: Vec;
  witnesses: string[];
  detail?: string;
  /** Mort ou coup légitime (légitime défense, garde contre un criminel). */
  legit?: boolean;
  /** Fait inventé (un mensonge du joueur) : il circule comme un vrai. */
  lie?: boolean;
  /** L'objet concerné. */
  objectId?: string;
  /** Pour un indice : le crime qu'il désigne (identifiant d'événement). */
  crimeId?: number;
  /** Pour un indice : son poids, comparé à un témoin oculaire (1 = un vrai témoin). */
  weight?: number;
}

export interface ActionResult {
  ok: boolean;
  message: string;
}

const REACH = 1.3;
/** Distance pour parler à quelqu'un (par-dessus un comptoir, par exemple). */
export const TALK_REACH = 2.5;

const fail = (message: string): ActionResult => ({ ok: false, message });

/** La case juste devant le personnage. */
export function frontPoint(c: Character): Vec {
  return { x: c.pos.x + c.facing.x * 0.9, y: c.pos.y + c.facing.y * 0.9 };
}

/** Le personnage le plus proche devant soi, à portée de bras (ou de voix). */
export function characterInFront(world: World, c: Character, reach = REACH): Character | undefined {
  let best: Character | undefined, bestD = Infinity;
  for (const o of world.characters) {
    if (o === c || o.offmap) continue;
    const dx = o.pos.x - c.pos.x, dy = o.pos.y - c.pos.y;
    const d = Math.hypot(dx, dy);
    if (d > reach || d < 1e-6) continue;
    if ((c.facing.x * dx + c.facing.y * dy) / d < 0.5) continue;
    if (!lineOfSight(world.map, c.pos, o.pos)) continue; // pas à travers un mur
    if (d < bestD) { best = o; bestD = d; }
  }
  return best;
}

/** L'objet le plus proche à portée (au sol, devant soi ou à ses pieds). */
export function itemInReach(world: World, c: Character, filter: (i: Item) => boolean = () => true): Item | undefined {
  const front = frontPoint(c);
  let best: Item | undefined, bestD = Infinity;
  for (const it of world.items.values()) {
    if (!it.pos || !filter(it)) continue;
    const center = { x: it.pos.x, y: it.pos.y };
    const d = Math.min(distance(center, front), distance(center, c.pos) + 0.2);
    if (d <= 0.9 && d < bestD) { best = it; bestD = d; }
  }
  return best;
}

/**
 * Ceux qui verraient `actor` agir maintenant (les mêmes règles que les témoins d'un fait) ;
 * `unnoticedBy` : la victime prise par derrière, qui ne voit rien.
 */
export function wouldSee(world: World, actor: Character, unnoticedBy?: string): Character[] {
  return world.npcs.filter((n) => n.id !== actor.id && n.id !== unnoticedBy && n.alive &&
    canSee(world.map, n, actor.pos, world.clock.hour));
}

/** Est-ce un vol ? Prendre ce qui appartient à quelqu'un d'autre, sans l'avoir acheté. */
export function theft(actor: Character, owner: string | null): boolean {
  return owner !== null && owner !== actor.id;
}

// ─── PRENDRE ────────────────────────────────────────────────────────────────

export function take(world: World, actor: Character): ActionResult {
  // Un vrai vol fait du bruit : il réveille ceux qui dorment dans la même pièce, juste avant qu'on regarde qui a vu.
  // Celui qui se réveille et voit le voleur crie.
  const steal = (e: Omit<WorldEvent, 'id' | 't' | 'witnesses'>, unnoticed?: string) => {
    const woken = e.crime && actor.isPlayer ? world.wakeSleepersNear(e.pos) : [];
    const ev = world.emit(e, unnoticed);
    for (const c of woken) {
      if (c.memory.some((m) => m.eventId === ev.id)) c.brain.say = { text: 'Au voleur !', icon: 'alerte', from: world.clock.t, until: world.clock.t + 4 };
    }
  };
  // 1. Un objet par terre ou un coffre.
  const item = itemInReach(world, actor);
  if (item) {
    if (item.kind === 'coffre') {
      const gold = item.gold ?? 0;
      if (gold <= 0) return fail('Le coffre est vide.');
      item.gold = 0;
      actor.gold += gold;
      steal({ actor: actor.id, verb: 'prend', item: 'or', itemOwner: item.owner, crime: theft(actor, item.owner) ? 'vol' : null, pos: item.pos!, detail: `${gold} pièces d'un coffre` });
      return { ok: true, message: `Tu prends ${gold} pièces d'or dans le coffre.` };
    }
    if (item.kind === 'or') {
      const gold = item.gold ?? 0;
      world.removeItem(item.id);
      actor.gold += gold;
      steal({ actor: actor.id, verb: 'prend', item: 'or', itemOwner: item.owner, crime: theft(actor, item.owner) ? 'vol' : null, pos: item.pos!, detail: `${gold} pièces` });
      return { ok: true, message: `Tu ramasses ${gold} pièces d'or.` };
    }
    const owner = item.owner;
    const pos = item.pos!;
    world.giveItem(actor, item);
    steal({ actor: actor.id, verb: 'prend', item: item.kind, itemOwner: owner, crime: theft(actor, owner) ? 'vol' : null, pos });
    return { ok: true, message: `Tu prends : ${itemLabel(item)}.` };
  }

  // 2. La bourse de quelqu'un (vivant ou mort).
  const victim = characterInFront(world, actor);
  if (victim) {
    // On ne fait les poches de quelqu'un que dans son dos (ou s'il dort, est assommé ou mort).
    // Un corps tombé à l'eau est emporté par le courant : on ne peut plus le fouiller.
    if (!victim.alive && world.map.tile(Math.floor(victim.pos.x), Math.floor(victim.pos.y)) === 'eau') return fail('Le corps est emporté par le courant.');
    const helpless = !victim.alive || isKO(victim, world.clock.t) || isAsleep(victim);
    if (!helpless && !isBehind(victim, actor)) return fail(`${victim.name} te voit venir : passe dans son dos pour lui faire les poches.`);
    if (victim.gold <= 0) return fail(`${victim.name} n'a rien sur ${isFem(victim.id) ? 'elle' : 'lui'}.`);
    const amount = victim.alive ? Math.ceil(victim.gold / 2) : victim.gold;
    victim.gold -= amount;
    actor.gold += amount;
    // Par derrière, ou s'il dort ou est assommé, la victime ne sent rien.
    const unnoticed = isBehind(victim, actor) || helpless ? victim.id : undefined;
    steal({ actor: actor.id, verb: 'prend', target: victim.id, item: 'or', itemOwner: victim.id, crime: 'vol', pos: victim.pos, detail: `${amount} pièces dans la bourse de ${victim.name}` }, unnoticed);
    return { ok: true, message: `Tu prends ${amount} pièces dans la bourse de ${victim.name}.` };
  }
  return fail('Il n\'y a rien à prendre ici.');
}

// ─── POSER ──────────────────────────────────────────────────────────────────

export function put(world: World, actor: Character): ActionResult {
  const id = heldItemId(actor);
  if (!id) return fail('Tu n\'as rien en main.');
  const item = world.items.get(id)!;

  // Glisser l'objet dans la poche de quelqu'un : seulement par derrière, sinon il te verrait faire.
  const someone = characterInFront(world, actor);
  if (someone && someone.alive && !someone.isPlayer && item.kind !== 'coffre') {
    // Par derrière… ou chez quelqu'un qui dort ou est assommé.
    const helpless = isKO(someone, world.clock.t) || isAsleep(someone);
    if (!helpless && !isBehind(someone, actor)) return fail(`${someone.name} te verrait faire. Passe derrière ${isFem(someone.id) ? 'elle' : 'lui'}.`);
    world.giveItem(someone, item);
    world.emit({ actor: actor.id, verb: 'glisse', target: someone.id, item: item.kind, crime: 'faux-temoignage', pos: someone.pos }, someone.id);
    return { ok: true, message: `Tu glisses : ${itemLabel(item)} dans la poche de ${someone.name}. Ce soir, il videra ses poches.` };
  }

  // (v0.2) On ne pose plus rien par terre : pour se débarrasser d'un objet, il faut le glisser dans une poche,
  // le revendre ou l'offrir. Une arme ne disparaît pas comme ça.
  return fail('Tu ne peux pas poser ça par terre. Glisse-le dans la poche de quelqu\'un (par derrière), revends-le ou offre-le.');
}

// ─── ATTAQUER ───────────────────────────────────────────────────────────────

/**
 * Attaquer le personnage devant soi, ou une cible précise (les PNJ en combat visent leur adversaire).
 * Riposter contre quelqu'un qui nous combat n'est pas un crime (légitime défense, ou un garde qui arrête un criminel).
 */
export function attack(world: World, actor: Character, aimed?: Character): ActionResult {
  if (actor.attackCooldown > 0) return fail('');
  const target = aimed && distance(aimed.pos, actor.pos) <= REACH ? aimed : aimed ? undefined : characterInFront(world, actor);
  const heldId = heldItemId(actor);
  const weaponItem = heldId ? world.items.get(heldId) : undefined;
  const weapon = weaponItem ? ITEM_INFO[weaponItem.kind].weapon : undefined;
  actor.attackCooldown = weapon ? (weapon.backstab ? 1.2 : 2) : 1;
  if (!target || !target.alive) return fail('');
  // Riposter, ou un garde qui arrête quelqu'un : ce n'est pas un crime.
  const legit = (actor.brain.mode === 'combat' || actor.brain.mode === 'arrestation') && actor.brain.targetId === target.id;

  // Frapper quelqu'un d'assommé : le coup de grâce.
  if (isKO(target, world.clock.t)) {
    // (la victime, à terre, ne voit rien)
    world.emit({ actor: actor.id, verb: 'attaque', target: target.id, item: weaponItem?.kind, crime: legit ? null : 'meurtre', pos: target.pos, detail: 'achevé à terre' }, target.id);
    world.kill(target, actor, 'est achevé à terre', legit, weaponItem?.kind);
    return { ok: true, message: `Tu achèves ${target.name}.` };
  }

  // Mains nues : on bouscule. Si la cible tombe à l'eau, elle se noie.
  if (!weapon) {
    const nx = Math.floor(target.pos.x + actor.facing.x), ny = Math.floor(target.pos.y + actor.facing.y);
    const kind = world.map.tile(nx, ny);
    world.emit({ actor: actor.id, verb: 'attaque', target: target.id, crime: legit ? null : 'bousculade', pos: target.pos, detail: 'à mains nues' });
    world.onAttacked(target, actor);
    if (kind === 'eau') {
      target.pos = { x: nx + 0.5, y: ny + 0.5 };
      world.kill(target, actor, 'tombe à l\'eau et se noie', legit);
      return { ok: true, message: `${target.name} tombe à l'eau et se noie.` };
    }
    if (world.map.walkable(nx, ny)) target.pos = { x: nx + 0.5, y: ny + 0.5 };
    return { ok: true, message: `Tu bouscules ${target.name}.` };
  }

  // Dague dans le dos d'une cible qui ne se méfie pas : mort immédiate.
  const unaware = !(target.brain.mode === 'combat' && target.brain.targetId === actor.id);
  if (weapon.backstab && isBehind(target, actor) && unaware) {
    // (la victime, frappée dans le dos, ne voit pas son assassin)
    world.emit({ actor: actor.id, verb: 'attaque', target: target.id, item: weaponItem!.kind, crime: 'meurtre', pos: target.pos, detail: 'dans le dos' }, target.id);
    world.kill(target, actor, 'est poignardé dans le dos', false, weaponItem!.kind);
    return { ok: true, message: `Tu poignardes ${target.name} dans le dos.` };
  }

  const damage = Math.max(1, weapon.damage - target.armor);
  target.hp = Math.max(0, target.hp - damage);
  world.emit({ actor: actor.id, verb: 'attaque', target: target.id, item: weaponItem!.kind, crime: legit ? null : 'agression', pos: target.pos });
  // 0 PV : assommé, pas mort (il faut l'achever pour le tuer).
  if (target.hp <= 0) {
    world.knockOut(target);
    // (un assommé ressemble à un mort : on le dit clairement)
    const e = isFem(target.id) ? 'e' : '';
    return { ok: true, message: `${target.name} s'effondre, assommé${e}. ${e ? 'Elle' : 'Il'} n'est pas mort${e} : ${e ? 'elle' : 'il'} se relèvera. Frappe encore pour l'achever.` };
  }
  world.onAttacked(target, actor);
  return { ok: true, message: `Tu frappes ${target.name} (−${damage}).` };
}

// ─── ACHETER / VENDRE ───────────────────────────────────────────────────────

/** Ce que vend chaque marchand. */
/** Ce que vend ce marchand : le tavernier (pain, bière) et Ysengrin (armes, pain, poules). */
export function shopOf(world: World, c: Character): ItemKind[] | undefined {
  if (world.charges.tavernier === c.id) return ['pain', 'biere'];
  if (c.id === 'ysengrin') return ['dague', 'epee', 'pain', 'poule'];
  return undefined;
}

/** Seul Ysengrin rachète des marchandises (sans poser de questions). */
export const BUYERS = new Set(['ysengrin']);

export function isWorking(seller: Character): boolean {
  const l = seller.brain.activityLabel;
  return seller.alive && seller.brain.mode === 'routine' && seller.brain.path.length === 0 &&
    (l === 'sert à boire' || l === 'tient la boutique' || l === 'tient son étal');
}

export function buy(world: World, actor: Character, seller: Character, kind: ItemKind): ActionResult {
  const price = ITEM_INFO[kind].value;
  if (!isWorking(seller)) return fail(`${seller.name} ne vend rien pour l'instant.`);
  if (actor.gold < price) return fail(`Il te faut ${price} pièces d'or.`);
  actor.gold -= price;
  seller.gold += price;
  const item = world.createItem(kind, actor.id);
  world.giveItem(actor, item);
  world.emit({ actor: actor.id, verb: 'achete', target: seller.id, item: kind, crime: null, pos: actor.pos });
  return { ok: true, message: `Tu achètes : ${itemLabel(item)} (${price} pièces).` };
}

export function sell(world: World, actor: Character, buyer: Character, itemId: string): ActionResult {
  const item = world.items.get(itemId);
  if (!item || item.carriedBy !== actor.id) return fail('');
  if (!isWorking(buyer)) return fail(`${buyer.name} n'achète rien pour l'instant.`);
  const price = Math.max(1, Math.floor(ITEM_INFO[item.kind].value / 2));
  if (buyer.gold < price) return fail(`${buyer.name} n'a pas assez d'or.`);
  buyer.gold -= price;
  actor.gold += price;
  world.takeFrom(actor, item);
  item.owner = buyer.id;
  item.carriedBy = buyer.id;
  buyer.inventory.push(item.id);
  world.emit({ actor: actor.id, verb: 'vend', target: buyer.id, item: item.kind, crime: null, pos: actor.pos });
  return { ok: true, message: `Tu vends : ${itemLabel(item)} (${price} pièces).` };
}

export { COURONNE };

/** Boire ou manger ce qu'on a en main : la potion de soin rend toute la santé, le pain un peu. */
export function consume(world: World, actor: Character): ActionResult {
  const id = heldItemId(actor);
  const item = id ? world.items.get(id) : undefined;
  if (!item || !['pain', 'biere'].includes(item.kind)) return fail('Tu n\'as rien à boire ou à manger en main.');
  const before = actor.hp;
  if (item.kind === 'pain') actor.hp = Math.min(actor.maxHp, actor.hp + TUNING.painSoin);
  world.removeItem(item.id);
  const healed = actor.hp - before;
  if (item.kind === 'biere') return { ok: true, message: 'Tu bois ta chope. Santé !' };
  return { ok: true, message: healed > 0 ? `Tu reprends des forces (+${healed} PV).` : 'Tu te sens bien.' };
}
