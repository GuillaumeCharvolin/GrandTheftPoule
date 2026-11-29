// Les charges actives : chaque charge déclenche des missions, et chaque mission passe par des demandes.
// Une mission renvoie l'activité à faire ; sans mission, le PNJ suit le schedule de son rôle.

import { distance, type Character, type Mission, type RequestKind } from './character';
import { COURONNE } from './items';
import { opinion } from './social';
import { CHARGE_LABEL, RANK_SCORE, realRank, type ChargeId } from './charges';
import { bestCandidate, dutiesOf, promote, type Slot } from './succession';
import type { Activity } from './roles';
import { describeFact, factsToReport, learn } from './memory';
import { search } from './evidence';
import { onLearn } from './bus';
import { deathOf } from './facts';
import { PLACES } from '../data/places';
import { TUNING } from '../data/tuning';
import type { World } from './world';

export { CHARGE_LABEL, type ChargeId } from './charges';

const newMission = (kind: Mission['kind'], step: string, extra: Partial<Mission> = {}): Mission =>
  ({ kind, step, queue: [], accepted: [], gold: 0, deadline: 0, ...extra });

function available(x: Character): boolean {
  return x.alive && !x.offmap && !x.isPlayer;
}

// ─── Déclencheurs (appelés par le monde) ────────────────────────────────────

function holder(world: World, c: ChargeId): Character | undefined {
  const id = world.charges[c];
  const x = id ? world.byId(id) : undefined;
  return x && x.alive ? x : undefined;
}

/** Jour 1, 8 h : la collecte de l'impôt. */
export function startCollecte(world: World): void {
  world.due.add(`collecte:${world.clock.day}`);
  const col = holder(world, 'collecteur');
  if (col && !col.isPlayer && !col.brain.mission) {
    const guards = world.characters.filter((g) => available(g) && g.cls === 'garde')
      .sort((a, b) => opinion(col, b.id) - opinion(col, a.id));
    col.brain.mission = newMission('collecte', 'escorte', { queue: guards.map((g) => g.id) });
  }
}

/**
 * Toutes les heures (de jour) : le roi et le capitaine pourvoient les places qu'ils savent libres
 * (chaise musicale, voir succession.ts). Ils vont trouver la personne choisie.
 */
export function hourlyDuties(world: World, hour: number): void {
  if (hour < 7 || hour > 20) return;
  for (const ch of ['roi', 'capitaine'] as const) {
    const by = holder(world, ch);
    if (by && !by.isPlayer) planNomination(world, by);
  }
}

/** Si ce personnage a une place à pourvoir (qu'il sait libre), il part nommer le meilleur candidat. */
export function planNomination(world: World, by: Character): void {
  if (by.brain.mission || !by.alive || by.jailedUntil !== undefined) return;
  for (const v of dutiesOf(world, by)) {
    const x = bestCandidate(world, v.slot, v.previous);
    if (!x) continue;
    by.brain.mission = newMission('nomination', 'aller', { targetId: x.id, detail: v.slot, queue: [v.previous] });
    return;
  }
}

// Le roi ou le capitaine qui apprend une mort (ou une disparition) part nommer sans attendre : il sort en urgence.
onLearn('nomination-urgente', 50, (world, c, e) => {
  if (!deathOf(e) && e.verb !== 'disparait') return;
  if (world.charges.roi !== c.id && world.charges.capitaine !== c.id) return;
  if (world.clock.hour < 6 || world.clock.hour >= 22) return; // la nuit, on attend le matin
  planNomination(world, c);
});

/** Le paysan que le capitaine ferait entrer dans la garde si l'un d'eux tombait (ce que les gardes savent). */
export function nextRecruit(world: World): Character | undefined {
  return bestCandidate(world, 'garde');
}

/** Combien de gardes doivent tomber avant qu'un paysan soit recruté : un seul (chaise musicale). */
export function fallsBeforeRecruit(_world: World): number {
  return 1;
}

/** Qui le roi nommerait à cette place si elle se libérait (même règle que la vraie nomination). */
export function nomineeFor(world: World, _king: Character, slot: Slot): Character | undefined {
  return bestCandidate(world, slot);
}

// ─── Exécution des missions ─────────────────────────────────────────────────

/** Lance une demande si on n'en a pas déjà une et si le délai le permet. Renvoie faux sinon. */
function ask(world: World, c: Character, toId: string, what: RequestKind, detail?: string): boolean {
  const key = `${toId}:${what}`;
  if ((c.brain.cooldowns[key] ?? -Infinity) > world.clock.t) return false;
  c.brain.request = { to: toId, what, detail, until: world.clock.t + TUNING.requestTimeout, official: true };
  return true;
}

/** Consomme la réponse à la demande en cours, si elle est arrivée. */
function takeAnswer(c: Character): boolean | undefined {
  const r = c.brain.request;
  if (!r || r.answer === undefined) return undefined;
  c.brain.request = undefined;
  return r.answer;
}

/** Avance la mission du PNJ. Renvoie l'activité à faire, ou undefined si pas de mission. */
export function missionActivity(world: World, c: Character): Activity | undefined {
  const m = c.brain.mission;
  if (!m) return undefined;
  const hour = world.clock.hour;

  // Une demande en cours passe avant tout : aller voir la personne.
  const r = c.brain.request;
  if (r && r.answer === undefined) {
    // On garde le libellé de l'activité en cours (pour ne pas relancer le déplacement).
    const same = c.brain.activityKey.startsWith(`goto-char:${r.to}:`);
    return { kind: 'goto-char', targetId: r.to, label: same ? c.brain.activityLabel : 'va parler à quelqu\'un' };
  }

  switch (m.kind) {
    case 'collecte': return collecte(world, c, m, hour);
    case 'escorte': return escorte(world, c, m);
    case 'nomination': return nomination(world, c, m);
    case 'rapport': return rapport(world, c, m);
    case 'fouille': return fouille(world, c, m);
  }
}

function endMission(c: Character): undefined {
  c.brain.mission = undefined;
  c.brain.request = undefined;
  return undefined;
}

function collecte(world: World, c: Character, m: Mission, hour: number): Activity | undefined {
  if (m.step === 'escorte') {
    const a = takeAnswer(c);
    if (a === true && m.targetId) {
      m.accepted.push(m.targetId);
      const g = world.byId(m.targetId);
      if (g) g.brain.mission = newMission('escorte', 'suivre', { targetId: c.id });
    }
    if (m.accepted.length >= 2 || hour >= TUNING.collecteEscorteJusqua || m.queue.length === 0) {
      m.step = 'tournee';
      m.queue = taxpayers(world).map((x) => x.id);
    } else {
      m.targetId = m.queue.shift()!;
      ask(world, c, m.targetId, 'escorte');
      return { kind: 'goto-char', targetId: m.targetId, label: 'cherche une escorte' };
    }
  }

  if (m.step === 'tournee') {
    const a = takeAnswer(c);
    // Le bilan de la tournée (annoncé au dépôt) : qui a payé, qui n'a pas pu.
    const rec = world.taxRecord?.day === world.clock.day ? world.taxRecord : (world.taxRecord = { day: world.clock.day, paid: [], unpaid: [] });
    if (a === true && m.targetId) {
      const payer = world.byId(m.targetId);
      if (payer && payer.gold >= TUNING.impot) {
        payer.gold -= TUNING.impot;
        c.gold += TUNING.impot;
        m.gold += TUNING.impot;
        if (!rec.paid.includes(payer.id)) rec.paid.push(payer.id);
      }
    } else if (a === false && m.targetId && !rec.unpaid.includes(m.targetId)) rec.unpaid.push(m.targetId);
    if (m.queue.length === 0 || hour >= TUNING.collecteFinTournee) {
      m.step = 'depot';
    } else {
      m.targetId = m.queue.shift()!;
      const payer = world.byId(m.targetId);
      if (payer && payer.alive && !payer.offmap) ask(world, c, m.targetId, 'impot');
      return { kind: 'goto-char', targetId: m.targetId, label: 'collecte l\'impôt' };
    }
  }

  // Dépôt de l'or au trésor.
  const spot = PLACES.tresor.spots[0];
  if (distance(c.pos, { x: spot.x + 0.5, y: spot.y + 0.5 }) < 0.6 && c.brain.path.length === 0) {
    const coffre = [...world.items.values()].find((i) => i.kind === 'coffre' && i.owner === COURONNE);
    const amount = Math.min(m.gold, c.gold);
    if (coffre) {
      coffre.gold = (coffre.gold ?? 0) + amount;
      if (coffre.knownGold !== undefined) coffre.knownGold += amount; // le roi sait ce qu'on y dépose
      c.gold -= amount;
    }
    world.lastTaxDeposit = { day: world.clock.day, amount };
    // Le bilan, que tout le village apprend (une annonce publique).
    const rec = world.taxRecord?.day === world.clock.day ? world.taxRecord : undefined;
    if (rec) {
      const names = rec.unpaid.map((id) => world.byId(id)?.name ?? '?');
      world.say(`L'impôt est rentré au trésor : ${amount} pièces. ${rec.paid.length} foyer${rec.paid.length > 1 ? 's ont' : ' a'} payé${names.length ? ` ; ${names.join(', ')} n'${names.length > 1 ? 'ont' : 'a'} pas pu payer` : ''}.`);
    }
    return endMission(c);
  }
  return { kind: 'at', place: 'tresor', label: 'range l\'impôt' };
}

/** Les chefs de foyer qui paient l'impôt (les nobles et le château en sont exemptés). */
export function taxpayers(world: World): Character[] {
  const byHouse = new Map<string, Character[]>();
  for (const x of world.characters) {
    if (!x.alive || x.isPlayer || x.cls === 'marchand') continue;
    const h = x.attrs.maison;
    if (h === 'maison_chateau' || h === 'maison_caserne') continue;
    byHouse.set(h, [...(byHouse.get(h) ?? []), x]);
  }
  const heads: Character[] = [];
  for (const members of byHouse.values()) {
    const rank = (c: Character) => RANK_SCORE[realRank(c, world.charges)];
    const head = members.sort((a, b) => rank(b) - rank(a) || b.gold - a.gold)[0];
    if (rank(head) < RANK_SCORE.noble) heads.push(head);
  }
  return heads;
}

function escorte(world: World, c: Character, m: Mission): Activity | undefined {
  const target = m.targetId ? world.byId(m.targetId) : undefined;
  // Fin de l'escorte : la personne escortée est morte, ou a fini sa collecte.
  if (!target || !target.alive || target.brain.mission?.kind !== 'collecte') return endMission(c);
  return { kind: 'follow', targetId: target.id, label: `escorte ${target.name}` };
}

/** Le roi (ou le capitaine) va trouver la personne qu'il a choisie, et lui donne la place. Il sort en urgence pour ça. */
function nomination(world: World, c: Character, m: Mission): Activity | undefined {
  const x = m.targetId ? world.byId(m.targetId) : undefined;
  const v = world.vacancies.find((o) => o.slot === m.detail && o.previous === m.queue[0]);
  if (!x || !x.alive || x.offmap || !v) return endMission(c);
  if (distance(c.pos, x.pos) <= 1.8) {
    const label = v.slot === 'noble' ? 'Je te fais noble.' : v.slot === 'garde' ? 'La garde a besoin de toi : tu t\'engages.' : `Te voilà ${CHARGE_LABEL[v.slot]}.`;
    c.brain.say = { text: label, icon: 'charge', from: world.clock.t, until: world.clock.t + 4 };
    promote(world, v, x);
    return endMission(c);
  }
  return { kind: 'goto-char', targetId: x.id, label: `va voir ${x.name}` };
}

/** Un garde (ou le capitaine) va rapporter à son supérieur les faits graves qu'il connaît. */
function rapport(world: World, c: Character, m: Mission): Activity | undefined {
  const boss = m.targetId ? world.byId(m.targetId) : undefined;
  if (!boss || !boss.alive) return endMission(c);
  const a = takeAnswer(c);
  if (a !== undefined) {
    if (a) {
      c.brain.cooldowns.rapport = world.clock.t + 60;
      const facts = factsToReport(world, c, boss);
      for (const e of facts) learn(world, boss, e, 'entendu', c.id);
      if (facts[0]) c.brain.say = { text: describeFact(world, facts[0], c.id, boss.id), icon: 'alerte', from: world.clock.t + 1.5, until: world.clock.t + 5 };
      return endMission(c);
    }
    return undefined; // refus : il réessaiera
  }
  if (factsToReport(world, c, boss).length === 0) return endMission(c);
  // S'il vient d'essuyer un refus (le roi dormait…), il réessaiera plus tard : en attendant, il vaque.
  if (!ask(world, c, boss.id, 'signaler')) return undefined;
  return { kind: 'goto-char', targetId: boss.id, label: `va prévenir ${boss.name}` };
}

/** Un garde va fouiller quelqu'un qu'on lui a dénoncé. */
function fouille(world: World, c: Character, m: Mission): Activity | undefined {
  const x = m.targetId ? world.byId(m.targetId) : undefined;
  if (!x || !x.alive || x.offmap || world.clock.t > m.deadline) return endMission(c);
  if (distance(c.pos, x.pos) <= 1.8) {
    const denouncer = m.detail ? world.byId(m.detail) : undefined;
    const r = search(world, c, x, denouncer);
    c.brain.say = { text: r.found ? r.text : `Rien de suspect sur ${x.isPlayer ? 'l\'étranger' : x.name}.`, icon: r.found ? 'alerte' : 'non', from: world.clock.t, until: world.clock.t + 5 };
    if (denouncer?.isPlayer) world.say(r.text, c.pos);
    return endMission(c);
  }
  return { kind: 'goto-char', targetId: x.id, label: `va fouiller ${x.name}` };
}

/** Dénoncer `x` à `npc` (garde, capitaine ou roi) : un garde ira le fouiller. */
export function denounce(world: World, npc: Character, x: Character, denouncer: Character): { ok: boolean; text: string } {
  if (x === npc) return { ok: false, text: 'Me fouiller, moi ? Tu as du culot.' };
  if (opinion(npc, denouncer.id) < TUNING.trustThreshold) return { ok: false, text: 'Je ne t\'écoute pas.' };
  // Le roi envoie le capitaine ; un garde ou le capitaine y va lui-même.
  let guard: Character | undefined = npc;
  if (npc.cls !== 'garde') {
    const cap = world.charges.capitaine ? world.byId(world.charges.capitaine) : undefined;
    guard = cap && cap.alive ? cap : world.npcs.find((g) => g.alive && g.cls === 'garde' && !g.brain.mission);
  }
  if (!guard) return { ok: false, text: 'Il n\'y a plus personne pour s\'en charger.' };
  guard.brain.mission = newMission('fouille', 'aller', { targetId: x.id, detail: denouncer.id, deadline: world.clock.t + 120 });
  return { ok: true, text: guard === npc ? `Je vais fouiller ${x.isPlayer ? 'l\'étranger' : x.name}.` : `J'envoie ${guard.name} fouiller ${x.name}.` };
}
