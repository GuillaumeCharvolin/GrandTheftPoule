// Les charges actives : chaque charge déclenche des missions, et chaque mission passe par des demandes.
// Une mission renvoie l'activité à faire ; sans mission, le PNJ suit le schedule de son rôle.

import { distance, type Character, type Mission, type RequestKind } from './character';
import { COURONNE } from './items';
import { opinion } from './social';
import { CHARGE_LABEL, HEREDITARY, RANK_SCORE, realRank, type ChargeId } from './charges';
import type { Activity } from './roles';
import { describeFact, factsToReport, knowsDeath, knowsMissing, learn } from './memory';
import { search } from './evidence';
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

/** Jour 2, 7 h : le messager va chercher les ordres du roi. */
export function startMessage(world: World): void {
  world.due.add(`message:${world.clock.day}`);
  const m = holder(world, 'messager');
  if (m && !m.isPlayer && !m.brain.mission) m.brain.mission = newMission('message', 'ordres');
}

/** Toutes les heures (de jour) : le capitaine vérifie les postes, le roi les charges. */
export function hourlyDuties(world: World, hour: number): void {
  if (hour < 7 || hour > 20) return;
  const cap = holder(world, 'capitaine');
  if (cap && !cap.isPlayer && !cap.brain.mission) checkPosts(world, cap);
  const king = holder(world, 'roi');
  if (king && !king.isPlayer && !king.brain.mission) checkCharges(world, king);
}

/** Le capitaine compte les gardes qu'il croit à chaque poste, et pourvoit les postes vides. */
function checkPosts(world: World, cap: Character): void {
  // Les gardes qu'il croit en vie (il ne sait pas forcément qui est mort).
  const guards = world.characters.filter((g) => g.cls === 'garde' && (g.alive || !knowsDeath(world, cap, g.id)));
  const count = (p: string) => guards.filter((g) => g.attrs.poste === p).length;
  for (const poste of ['porte-jour', 'porte-nuit', 'patrouille'] as const) {
    const missing = (TUNING.postesRequis[poste] ?? 0) - count(poste);
    if (missing <= 0) continue;
    // D'abord, un garde d'un poste en surnombre (ou en patrouille, sauf le capitaine lui-même).
    const movable = guards.filter((g) => g.alive && g.id !== cap.id && g.attrs.poste !== poste &&
      (count(g.attrs.poste!) > (TUNING.postesRequis[g.attrs.poste!] ?? 0) || g.attrs.poste === 'patrouille'));
    // Sinon, un paysan (jamais le dernier de son métier), celui que le capitaine apprécie le plus.
    const byOpinion = (a: Character, b: Character) => opinion(cap, b.id) - opinion(cap, a.id);
    const queue = [...movable.sort(byOpinion), ...recruits(world, cap)].map((x) => x.id);
    if (queue.length === 0) return;
    cap.brain.mission = newMission('pourvoir-poste', 'demander', { queue, detail: poste });
    return;
  }
}

/** Les paysans que le capitaine recruterait dans la garde, dans l'ordre de sa préférence (jamais le dernier de son métier). */
export function recruits(world: World, cap: Character): Character[] {
  return world.characters
    .filter((x) => available(x) && realRank(x, world.charges) === 'paysan' &&
      world.characters.filter((y) => y.alive && y.cls === x.cls).length > 1)
    .sort((a, b) => opinion(cap, b.id) - opinion(cap, a.id));
}

/** Combien de gardes doivent tomber avant qu'un paysan soit recruté (les gardes en surplus sont d'abord déplacés). */
export function fallsBeforeRecruit(world: World): number {
  const alive = world.npcs.filter((g) => g.alive && g.cls === 'garde').length;
  const needed = Object.values(TUNING.postesRequis).reduce((a, b) => a + b, 0);
  return Math.max(1, alive - needed + 1);
}

/** Le premier paysan que le capitaine recruterait si la garde manquait de bras (ce que les gardes savent). */
export function nextRecruit(world: World): Character | undefined {
  const cap = world.charges.capitaine ? world.byId(world.charges.capitaine) : undefined;
  return cap && cap.alive ? recruits(world, cap)[0] : undefined;
}

/** Qui le roi nommerait à cette charge si elle se libérait (même règle que la vraie nomination). */
export function nomineeFor(world: World, king: Character, charge: ChargeId): Character | undefined {
  const current = world.charges[charge];
  const holders = new Set(Object.entries(world.charges).filter(([ch]) => ch !== charge).map(([, id]) => id));
  const eligible = world.characters.filter((c) => c.alive && !c.offmap && c !== king && c.id !== current && !holders.has(c.id) && (
    opinion(king, c.id) > 60 ||
    (charge === 'collecteur' && c.cls === 'courtisan') ||
    (charge === 'capitaine' && c.cls === 'garde') ||
    (charge === 'messager' && (c.young || realRank(c, world.charges) === 'paysan'))
  ));
  const rank = (c: Character) => RANK_SCORE[realRank(c, world.charges)];
  return eligible.sort((a, b) => opinion(king, b.id) - opinion(king, a.id) || rank(b) - rank(a))[0];
}

/** Le roi pourvoit les charges qu'il sait vacantes. */
function checkCharges(world: World, king: Character): void {
  for (const charge of Object.keys(world.charges) as ChargeId[]) {
    if (HEREDITARY.has(charge)) continue; // le trône se transmet par succession, pas par nomination
    const id = world.charges[charge];
    const x = id ? world.byId(id) : undefined;
    // Vacante : personne, ou le roi sait que le titulaire est mort ou a disparu.
    const vacant = !x || (!x.alive && knowsDeath(world, king, x.id)) || knowsMissing(world, king, x.id);
    if (!vacant) continue;
    const holders = new Set(Object.values(world.charges));
    const eligible = world.characters.filter((c) => c.alive && !c.offmap && c !== king && !holders.has(c.id) && (
      opinion(king, c.id) > 60 ||
      (charge === 'collecteur' && c.cls === 'courtisan') ||
      (charge === 'capitaine' && c.cls === 'garde') ||
      (charge === 'messager' && (c.young || realRank(c, world.charges) === 'paysan'))
    ));
    if (eligible.length === 0) continue;
    const rank = (c: Character) => RANK_SCORE[realRank(c, world.charges)];
    eligible.sort((a, b) => opinion(king, b.id) - opinion(king, a.id) || rank(b) - rank(a));
    king.brain.mission = newMission('nomination', 'demander', { queue: eligible.map((c) => c.id), detail: charge });
    return;
  }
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
    case 'message': return message(world, c, m, hour);
    case 'pourvoir-poste': return pourvoirPoste(world, c, m);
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
    if (a === true && m.targetId) {
      const payer = world.byId(m.targetId);
      if (payer && payer.gold >= TUNING.impot) {
        payer.gold -= TUNING.impot;
        c.gold += TUNING.impot;
        m.gold += TUNING.impot;
      }
    }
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

function message(world: World, c: Character, m: Mission, hour: number): Activity | undefined {
  const kingId = world.charges.roi;
  const k = kingId ? world.byId(kingId) : undefined;
  const king = k && k.alive ? k : undefined;
  if (m.step === 'ordres') {
    const a = takeAnswer(c);
    if (a === true) {
      const lettre = world.createItem('lettre', king?.id ?? COURONNE);
      world.giveItem(c, lettre);
      world.lastMessage = { day: world.clock.day, returned: false };
      c.brain.say = { text: 'La lettre de paix pour le royaume de l\'Est !', icon: 'message', from: world.clock.t + 1, until: world.clock.t + 5 };
      m.step = 'voyage';
    } else if (!king || hour >= 12) {
      return endMission(c); // pas de roi, ou personne pour donner les ordres : pas de message aujourd'hui
    } else {
      ask(world, c, king.id, 'ordres');
      return { kind: 'goto-char', targetId: king.id, label: 'va chercher les ordres' };
    }
  }
  if (m.step === 'voyage') {
    if (hour < 17) {
      // Arrivé « ailleurs » avec la lettre : elle est remise au royaume de l'Est.
      if (c.offmap && world.lastMessage && c.inventory.some((id) => world.items.get(id)?.kind === 'lettre')) world.lastMessage.delivered = true;
      return { kind: 'offmap', label: 'porte la lettre de paix' };
    }
    m.step = 'retour';
  }
  if (m.step === 'retour') {
    const a = takeAnswer(c);
    if (a === true || !king || hour >= 21) {
      // Il remet la réponse au roi (ou la garde, s'il n'y a plus de roi).
      const lettre = c.inventory.map((id) => world.items.get(id)!).find((i) => i.kind === 'lettre');
      if (lettre && king && a === true) {
        // Le roi lit la réponse : la lettre a rempli son office.
        world.removeItem(lettre.id);
        if (world.lastMessage) world.lastMessage.returned = true;
      }
      return endMission(c);
    }
    ask(world, c, king.id, 'rapport');
    return { kind: 'goto-char', targetId: king.id, label: 'rapporte la réponse' };
  }
  return endMission(c);
}

function pourvoirPoste(world: World, c: Character, m: Mission): Activity | undefined {
  const a = takeAnswer(c);
  if (a === true && m.targetId) {
    const x = world.byId(m.targetId)!;
    const poste = m.detail as 'porte-jour' | 'porte-nuit' | 'patrouille';
    if (x.cls !== 'garde') world.enlistAsGuard(x);
    x.attrs.poste = poste;
    world.say(`${x.name} est affecté au poste « ${poste} ».`, x.pos);
    return endMission(c);
  }
  const next = m.queue.shift();
  if (!next) return endMission(c);
  m.targetId = next;
  const x = world.byId(next)!;
  ask(world, c, next, x.cls === 'garde' ? 'poste' : 'devenir-garde', m.detail);
  return { kind: 'goto-char', targetId: next, label: 'cherche un garde' };
}

function nomination(world: World, c: Character, m: Mission): Activity | undefined {
  const a = takeAnswer(c);
  const charge = m.detail as ChargeId;
  if (a === true && m.targetId) {
    const x = world.byId(m.targetId)!;
    world.appoint(charge, x);
    return endMission(c);
  }
  const next = m.queue.shift();
  if (!next) return endMission(c);
  m.targetId = next;
  ask(world, c, next, 'charge', charge);
  return { kind: 'goto-char', targetId: next, label: `cherche un ${CHARGE_LABEL[charge]}` };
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
