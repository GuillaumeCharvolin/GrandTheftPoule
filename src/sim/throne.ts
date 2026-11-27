// Le trône : comment on le perd, et comment on le prend.
//
// - Le TRÉSOR : l'impôt le remplit (jour 1) ; la paie des gardes (jour 4) et les dépenses de la cour (jour 5)
//   le vident. Des gardes non payés en veulent au roi.
// - La PAIX : chaque jour 2, le messager porte une lettre de paix au royaume de l'Est. Si elle n'arrive pas,
//   une menace de guerre s'installe : tant qu'elle dure, ceux qui la connaissent perdent confiance dans le roi.
// - Trois chemins vers la couronne :
//   1. le VOTE DES NOBLES, à la mort du roi (le lendemain matin, dans la grande salle) ;
//   2. le COUP D'ÉTAT, demandé au capitaine, si la garde t'adore et méprise le roi et les nobles ;
//   3. le PEUPLE : si les paysans t'aiment, ils peuvent cesser de payer l'impôt ; trésor vide → ils te couronnent.

import { realRank } from './charges';
import type { Character } from './character';
import { COURONNE, type Item } from './items';
import { knows, learn } from './memory';
import { changeOpinion, opinion } from './social';
import { PLACES } from '../data/places';
import { TUNING } from '../data/tuning';
import type { World } from './world';

export function treasury(world: World): Item | undefined {
  return [...world.items.values()].find((i) => i.kind === 'coffre' && i.owner === COURONNE);
}

function king(world: World): Character | undefined {
  const id = world.charges.roi;
  const k = id ? world.byId(id) : undefined;
  return k && k.alive ? k : undefined;
}

/** Annonce publique : un fait que tous les présents apprennent (et qui circulera ensuite). */
function announce(world: World, e: Parameters<World['addFact']>[0], hearers: Character[]): void {
  const ev = world.addFact(e);
  for (const h of hearers) learn(world, h, ev, 'vu');
}

// ─── Couronnement ───────────────────────────────────────────────────────────

/** `x` devient roi. Si c'est le joueur : victoire. */
export function crown(world: World, x: Character, how: string): void {
  const old = king(world);
  for (const ch of Object.keys(world.charges) as (keyof typeof world.charges)[]) {
    if (world.charges[ch] === x.id) world.charges[ch] = null;
  }
  world.charges.roi = x.id;
  world.voteAt = undefined;
  x.brain.activityKey = '';
  x.brain.mission = undefined;
  if (old && old !== x) old.brain.activityKey = '';
  announce(world, { actor: x.id, verb: 'couronne', crime: null, pos: x.pos, detail: how }, world.npcs.filter((c) => c.alive));
  if (x.isPlayer) {
    world.victory = { how, day: world.clock.day, t: world.clock.t };
    world.say(`Tu es couronné roi des Plaines ! (${how})`);
  } else {
    world.say(`${x.name} monte sur le trône : ${how}.`);
  }
}

// ─── Mort du roi et vote des nobles ─────────────────────────────────────────

/** Le roi est mort : le trône est vacant, les nobles voteront le lendemain matin. */
export function onKingDeath(world: World, deadKing: Character, suspicious = false): void {
  world.charges.roi = null;
  // Un roi assassiné ou empoisonné : les nobles se méfient des étrangers, et tiennent au sang royal.
  world.voteSuspicion = suspicious;
  const day = world.clock.hour < TUNING.heureVote - 2 ? world.clock.day : world.clock.day + 1;
  world.voteAt = (day - 1) * 600 + (TUNING.heureVote / 24) * 600;
  world.say(`${deadKing.name} est mort. Les nobles voteront pour un nouveau roi à ${TUNING.heureVote} h.`);
}

/** Les électeurs : les nobles (courtisans) en vie. */
export function voters(world: World): Character[] {
  return world.npcs.filter((c) => c.alive && c.cls === 'courtisan');
}

/** Les candidats : les nobles (sauf le roi régnant) et le joueur. */
export function candidates(world: World): Character[] {
  const list = voters(world).filter((c) => c.id !== world.charges.roi);
  if (world.player.alive && !list.includes(world.player)) list.push(world.player);
  return list;
}

/** Pour qui vote ce noble ? Celui qu'il estime le plus (pas lui-même) ; le sang royal donne un avantage. */
export function ballot(world: World, voter: Character): Character | undefined {
  let best: Character | undefined, bestScore = -Infinity;
  for (const c of candidates(world)) {
    if (c === voter) continue;
    const royal = world.royalBlood.includes(c.id) ? TUNING.bonusSangRoyal * (world.voteSuspicion ? 2 : 1) : 0;
    const stranger = world.voteSuspicion && c.cls === 'sans-metier' ? TUNING.mefianceEtranger : 0;
    const score = opinion(voter, c.id) + royal - stranger;
    if (score > bestScore) { best = c; bestScore = score; }
  }
  return best;
}

export function runVote(world: World): void {
  world.voteAt = undefined;
  const vs = voters(world);
  if (vs.length === 0) {
    world.say('Il n\'y a plus de nobles pour voter : le trône reste vide.');
    return;
  }
  const tally = new Map<Character, number>();
  for (const v of vs) {
    const b = ballot(world, v);
    if (b) tally.set(b, (tally.get(b) ?? 0) + 1);
  }
  // Égalité : le sang royal l'emporte, puis le rang.
  const royal = (c: Character) => (world.royalBlood.includes(c.id) ? 1 : 0);
  const sorted = [...tally.entries()].sort((a, b) => b[1] - a[1] || royal(b[0]) - royal(a[0]) ||
    RANK(world, b[0]) - RANK(world, a[0]));
  const [winner, votes] = sorted[0];
  crown(world, winner, `élu par les nobles (${votes} voix sur ${vs.length})`);
}

const RANK = (world: World, c: Character) => ['hors-la-loi', 'etranger', 'paysan', 'artisan', 'garde', 'noble', 'roi'].indexOf(realRank(c, world.charges));

// ─── Coup d'État ────────────────────────────────────────────────────────────

function avg(list: number[]): number {
  return list.length ? list.reduce((a, b) => a + b, 0) / list.length : 0;
}

/** La garde suivrait-elle le joueur ? Renvoie la raison d'un refus, ou rien si c'est possible. */
export function coupObstacle(world: World, captain: Character): string | undefined {
  const p = world.player;
  const guards = world.npcs.filter((g) => g.alive && g.cls === 'garde');
  const k = king(world);
  if (opinion(captain, p.id) < TUNING.coupCapitaine) return 'Je ne te connais pas assez pour risquer ma tête.';
  if (avg(guards.map((g) => opinion(g, p.id))) < TUNING.coupGardesJoueur) return 'Mes hommes ne te suivraient pas.';
  if (k && avg(guards.map((g) => opinion(g, k.id))) > TUNING.coupGardesRoi) return 'La garde est fidèle au roi.';
  const nobles = voters(world);
  if (avg(guards.flatMap((g) => nobles.map((n) => opinion(g, n.id)))) > TUNING.coupGardesNobles) {
    return 'Les nobles nous tiendraient tête. Pas maintenant.';
  }
  return undefined;
}

/** « Mène une insurrection pour me mettre sur le trône. » */
export function askCoup(world: World, captain: Character): { ok: boolean; text: string } {
  const why = coupObstacle(world, captain);
  if (why) return { ok: false, text: why };
  const k = king(world);
  if (k) {
    // Le roi déchu est jeté au cachot.
    const cell = PLACES.cachot.spots[1];
    k.pos = { x: cell.x + 0.5, y: cell.y + 0.5 };
    k.jailedUntil = 1e12; // à vie
    k.brain.path = [];
  }
  crown(world, world.player, 'porté au pouvoir par la garde');
  return { ok: true, text: 'La garde est avec toi. Vive le roi !' };
}

// ─── Le peuple ──────────────────────────────────────────────────────────────

/** « Ne paie plus l'impôt au roi. » */
export function askTaxStrike(world: World, npc: Character): { ok: boolean; text: string } {
  if (npc.onStrike) return { ok: true, text: 'C\'est déjà fait. Pas un sou pour le roi !' };
  if (opinion(npc, world.player.id) < TUNING.grevePaysan) return { ok: false, text: 'Et risquer la colère du roi ? Pas pour toi.' };
  npc.onStrike = true;
  return { ok: true, text: 'Tu as raison. Le roi n\'aura plus un sou de moi !' };
}

/** Les paysans (en vie) et la part de ceux qui t'aiment assez pour te suivre. */
export function peopleSupport(world: World): { total: number; support: number } {
  const peasants = world.npcs.filter((c) => c.alive && realRank(c, world.charges) === 'paysan');
  const support = peasants.filter((c) => opinion(c, world.player.id) >= TUNING.peupleSoutien).length;
  return { total: peasants.length, support };
}

/** Trésor vide : si la majorité des paysans t'aime, ils te portent sur le trône. */
export function checkPeopleRevolt(world: World): void {
  const t = treasury(world);
  if (!t || (t.gold ?? 0) > 0 || !world.player.alive || world.charges.roi === world.player.id) return;
  const { total, support } = peopleSupport(world);
  if (total === 0 || support * 2 <= total) return;
  crown(world, world.player, 'acclamé par le peuple, le trésor étant vide');
}

// ─── Trésor : paie et dépenses ──────────────────────────────────────────────

/** Jour 4 : le capitaine paie les gardes présents à la réunion avec l'or du trésor. */
export function payGuards(world: World, present: Character[]): void {
  const t = treasury(world);
  const k = king(world);
  for (const g of present) {
    if (t && (t.gold ?? 0) >= TUNING.paieGarde) {
      t.gold! -= TUNING.paieGarde;
      g.gold += TUNING.paieGarde;
    } else if (k) {
      // Pas payé : il en veut au roi.
      changeOpinion(g, k.id, TUNING.gardeNonPaye);
      g.brain.say = { text: 'Pas de paie cette semaine ?!', icon: 'non', from: world.clock.t, until: world.clock.t + 4 };
    }
  }
}

/** Jour 5 : la cour dépense (fête, entretien du château). */
export function courtExpenses(world: World): void {
  const t = treasury(world);
  if (t) t.gold = Math.max(0, (t.gold ?? 0) - TUNING.depensesCour);
}

// ─── La paix avec l'Est ─────────────────────────────────────────────────────

/** Jour 2 au soir : la lettre de paix est-elle arrivée ? Sinon, menace de guerre. */
export function checkPeace(world: World): void {
  // (seulement si le messager devait vraiment partir aujourd'hui : pas si la partie a commencé après 7 h)
  if (!world.due.has(`message:${world.clock.day}`)) return;
  const delivered = world.lastMessage?.day === world.clock.day && world.lastMessage.delivered;
  if (delivered) {
    if (world.warThreat) {
      world.warThreat = false;
      const k = king(world);
      announce(world, { actor: k?.id ?? 'couronne', verb: 'paix', crime: null, pos: { x: 50, y: 6 } }, k ? [k] : []);
      world.say('La lettre de paix est arrivée à l\'Est : la menace de guerre s\'éloigne.');
    }
    return;
  }
  if (world.warThreat) return;
  world.warThreat = true;
  // Un cavalier de l'Est apporte un ultimatum au roi ; la nouvelle va circuler.
  const k = king(world);
  const hearers = world.npcs.filter((c) => c.alive && (c === k || c.cls === 'courtisan'));
  announce(world, { actor: k?.id ?? 'couronne', verb: 'menace', crime: null, pos: { x: 50, y: 6 } }, hearers);
  world.say('Un cavalier de l\'Est apporte un ultimatum : sans lettre de paix, c\'est la guerre.');
}

/** Chaque matin de menace : ceux qui la connaissent perdent confiance dans le roi. */
export function warThreatTick(world: World): void {
  if (!world.warThreat) return;
  const k = king(world);
  if (!k) return;
  const threat = [...world.events].reverse().find((e) => e.verb === 'menace');
  if (!threat) return;
  for (const c of world.npcs) {
    if (c.alive && c !== k && knows(c, threat.id)) changeOpinion(c, k.id, TUNING.menaceGuerre);
  }
}

// ─── Où en est le joueur ? (ce que les PNJ en disent) ───────────────────────

/** À un noble : « Si le roi mourait, pour qui voterais-tu ? » */
export function askVote(world: World, noble: Character): { ok: boolean; text: string } {
  if (opinion(noble, world.player.id) < TUNING.trustThreshold) return { ok: false, text: 'Ce ne sont pas tes affaires.' };
  const b = ballot(world, noble);
  if (!b) return { ok: true, text: 'Je ne sais pas.' };
  if (b.isPlayer) return { ok: true, text: 'Pour toi. Tu as su te faire apprécier à la cour.' };
  const second = candidates(world).filter((c) => c !== noble && c !== b)
    .sort((x, y) => opinion(noble, y.id) - opinion(noble, x.id))[0];
  const close = second?.isPlayer ? ' Mais tu n\'es pas loin derrière.' : '';
  const troubled = world.voteAt !== undefined && world.voteSuspicion
    ? ' Le roi est mort dans des circonstances troubles : ce n\'est pas le moment de confier la couronne à un étranger.' : '';
  return { ok: true, text: `Pour ${b.name}${world.royalBlood.includes(b.id) ? ', elle a le sang royal' : ''}.${close}${troubled}` };
}

/** Au capitaine : « La garde me suivrait-elle ? » (sans rien déclencher) */
export function askGuardSupport(world: World, captain: Character): { ok: boolean; text: string } {
  const why = coupObstacle(world, captain);
  return why ? { ok: false, text: why } : { ok: true, text: 'Oui. Dis un mot, et la garde marche avec toi.' };
}

/** À un paysan : « Le village me suivrait-il ? » */
export function askPeople(world: World, npc: Character): { ok: boolean; text: string } {
  const { total, support } = peopleSupport(world);
  const t = treasury(world)?.gold ?? 0;
  const tresor = t <= 0 ? 'Et le trésor du roi est vide !' : t < 30 ? 'On dit que le trésor du roi s\'épuise.' : 'Mais le trésor du roi est encore bien rempli.';
  const me = opinion(npc, world.player.id) >= TUNING.peupleSoutien ? 'Moi, oui.' : 'Moi ? Il faudrait que je te connaisse mieux.';
  const strikers = world.npcs.filter((c) => c.alive && c.onStrike).length;
  const greve = strikers ? ` ${strikers} foyer${strikers > 1 ? 's ont' : ' a'} cessé de payer l'impôt.` : '';
  return { ok: true, text: `${me} En tout, ${support} sur ${total} d'entre nous te suivraient ; il en faut plus de la moitié. ${tresor}${greve}` };
}
