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
import { COURONNE, type Item } from './items';
import { discoverBody, knows, learn, reportMissing } from './memory';
import { onLearn } from './bus';
import { deathOf, kindOf } from './facts';
import { isAsleep } from './perception';
import { distance, type Character } from './character';
import type { WorldEvent } from './actions';
import { changeOpinion, opinion } from './social';
import { PLACES } from '../data/places';
import { joinFr, reasonsToLike } from './reasons';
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
export function onKingDeath(world: World, deadKing: Character, suspicious = false, missing = false): void {
  world.charges.roi = null;
  // Un roi assassiné ou empoisonné : les nobles se méfient des étrangers, et tiennent au sang royal.
  world.voteSuspicion = suspicious;
  world.deadKing = deadKing.id;
  const day = world.clock.hour < TUNING.heureVote - 2 ? world.clock.day : world.clock.day + 1;
  world.voteAt = (day - 1) * 600 + (TUNING.heureVote / 24) * 600;
  // Le crieur l'annonce : c'est public.
  world.say(`${missing ? `Le roi ${deadKing.name} a disparu` : `La cour apprend la mort du roi ${deadKing.name}`}. Les nobles voteront pour un nouveau roi à ${TUNING.heureVote} h.`);
  if (suspicious) world.say('Une mort suspecte : tant que le coupable n\'est pas condamné, la cour se méfiera des étrangers.');
}

/**
 * Un noble ou le capitaine apprend la mort (ou la disparition) du roi : la succession s'ouvre.
 * Tant que la cour ne sait rien, le trône n'est pas vacant… même si le roi gît au fond de la rivière.
 * (Une fausse nouvelle n'ouvre pas la succession : la cour vérifie.)
 */
export function courtLearns(world: World, c: Character, e: WorldEvent): void {
  const kid = world.charges.roi;
  if (!kid || world.voteAt !== undefined) return;
  if (c.cls !== 'courtisan' && world.charges.capitaine !== c.id) return;
  const k = world.byId(kid);
  if (!k || k.isPlayer || k.alive) return;
  const dead = deathOf(e) === kid;
  const missing = e.verb === 'disparait' && e.actor === kid;
  if (!dead && !missing) return;
  // Mort naturelle connue ? Non : un roi qui meurt sans témoin, ou dont on trouve le corps, c'est toujours suspect,
  // sauf une exécution en règle.
  const suspicious = !(kindOf(e) === 'mort' && e.legit);
  onKingDeath(world, k, suspicious, missing);
}

/** 9 h et 19 h : la cour s'attend à voir le roi (sur son trône, à table). */
export function expectKing(world: World): void {
  const kid = world.charges.roi;
  const k = kid ? world.byId(kid) : undefined;
  if (!k || k.isPlayer || world.voteAt !== undefined) return;
  for (const c of world.npcs) {
    if (!c.alive || c === k || c.offmap || isAsleep(c) || c.brain.mode !== 'routine') continue;
    if (c.cls !== 'courtisan' && world.charges.capitaine !== c.id) continue;
    // Il faut être au château pour remarquer l'absence du roi.
    const here = world.buildingAt(c.pos);
    if (!here || here !== world.buildingAt({ x: 50.5, y: 6.5 })) continue;
    if (k.alive && !k.offmap && distance(k.pos, c.pos) < 12) continue;
    // On le cherche dans la salle : s'il y gît, on trouve son corps ; sinon, il a disparu.
    if (!k.alive && !k.offmap && world.buildingAt(k.pos) === here) discoverBody(world, c, k);
    else reportMissing(world, c, k, 'n\'est pas sur son trône');
  }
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
    const score = voteScore(world, voter, c);
    if (score > bestScore) { best = c; bestScore = score; }
  }
  return best;
}

/** Le poids d'un candidat aux yeux d'un noble : son estime, plus le sang royal, moins la méfiance envers l'étranger. */
export function voteScore(world: World, voter: Character, c: Character): number {
  const royal = world.royalBlood.includes(c.id) ? TUNING.bonusSangRoyal * (world.voteSuspicion ? 2 : 1) : 0;
  const stranger = world.voteSuspicion && c.cls === 'sans-metier' ? TUNING.mefianceEtranger : 0;
  return opinion(voter, c.id) + royal - stranger;
}

export function runVote(world: World): void {
  // La cour attend que la justice passe : un suspect du meurtre du roi est recherché ou attend son procès.
  const pending = Object.entries({ ...world.wanted, ...world.trials })
    .filter(([, w]) => aboutDeadKing(world, w.crimes)).map(([id]) => world.byId(id));
  if (world.voteSuspicion && pending.length && world.votePostponed < 2 && world.voteAt !== undefined) {
    world.votePostponed++;
    world.voteAt += 600;
    const who = pending[0]!;
    world.say(`La cour reporte le vote à demain : elle attend que ${who.isPlayer ? 'l\'étranger' : who.name}, accusé de la mort du roi, soit jugé.`);
    return;
  }
  world.voteAt = undefined;
  world.votePostponed = 0;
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
  if (opinion(captain, p.id) < TUNING.coupCapitaine) {
    return 'Trahir le roi ? Pour un inconnu ? Je ne te connais pas assez pour risquer ma tête.';
  }
  if (avg(guards.map((g) => opinion(g, p.id))) < TUNING.coupGardesJoueur) {
    return 'Moi, je te suivrais. Mais mes hommes ne te connaissent pas : gagne d\'abord leur respect.';
  }
  if (k && avg(guards.map((g) => opinion(g, k.id))) > TUNING.coupGardesRoi) {
    const paid = (treasury(world)?.gold ?? 0) >= TUNING.paieGarde;
    return paid
      ? 'Trahir le roi ? Il est riche et il nous paie bien. Mes hommes l\'aiment : pourquoi faire ?'
      : 'Le roi ne peut plus nous payer… mais mes hommes lui restent fidèles. Pas encore.';
  }
  const nobles = voters(world);
  if (avg(guards.flatMap((g) => nobles.map((n) => opinion(g, n.id)))) > TUNING.coupGardesNobles) {
    return 'Les gardes respectent trop les nobles : la cour nous tiendrait tête. Pas maintenant.';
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

/** Le paysan sait-il que le roi est ruiné ? (il l'a vu ou entendu : trésor pillé, gardes impayés) */
export function knowsKingIsBroke(world: World, c: Character): boolean {
  return c.memory.some((m) => {
    const v = world.eventById(m.eventId)?.verb;
    return v === 'tresor-vole' || v === 'non-paye';
  });
}

/**
 * « Soulève-toi avec moi contre le roi ! » Le peuple ne se soulève que si on le lui demande,
 * s'il t'apprécie, et s'il SAIT que le roi ne peut plus payer ses gardes (sinon, la garde les massacrerait).
 * Quand plus de la moitié des paysans a promis, le village se soulève et te porte sur le trône.
 */
export function askUprising(world: World, npc: Character): { ok: boolean; text: string } {
  const p = world.player;
  const peasants = world.npcs.filter((c) => c.alive && realRank(c, world.charges) === 'paysan');
  const count = () => peasants.filter((c) => c.rallied).length;
  if (npc.rallied) return { ok: true, text: `Je suis prêt. Nous sommes ${count()} sur ${peasants.length} : il en faut plus de la moitié.` };
  if (opinion(npc, p.id) < TUNING.peupleSoutien) return { ok: false, text: 'Te suivre, toi ? Je ne te connais pas assez pour risquer ma tête.' };
  if (!knowsKingIsBroke(world, npc)) {
    return { ok: false, text: 'Se soulever ? Le roi a de quoi payer ses gardes : ils nous massacreraient. Le jour où son trésor sera vide, reviens me voir.' };
  }
  npc.rallied = true;
  const n = count();
  if (n * 2 > peasants.length) {
    crown(world, p, 'porté sur le trône par le peuple soulevé');
    return { ok: true, text: 'Nous sommes assez ! Le roi ne peut plus payer ses gardes : au château !' };
  }
  return { ok: true, text: `Je suis avec toi ! Nous sommes ${n} sur ${peasants.length} : il en faut plus de la moitié. Va convaincre les autres.` };
}

// ─── Trésor : paie et dépenses ──────────────────────────────────────────────

/** Jour 4 : le capitaine paie les gardes présents à la réunion avec l'or du trésor. */
export function payGuards(world: World, present: Character[]): void {
  const t = treasury(world);
  const k = king(world);
  const unpaid: Character[] = [];
  const before = t?.gold ?? 0;
  for (const g of present) {
    if (t && (t.gold ?? 0) >= TUNING.paieGarde) {
      t.gold! -= TUNING.paieGarde;
      g.gold += TUNING.paieGarde;
    } else if (k) {
      // Pas payé : il en veut au roi.
      changeOpinion(g, k.id, TUNING.gardeNonPaye);
      g.brain.say = { text: 'Pas de paie cette semaine ?!', icon: 'non', from: world.clock.t, until: world.clock.t + 4 };
      unpaid.push(g);
    }
  }
  // Une dépense légitime : le trésor baisse sans qu'on crie au vol.
  if (t && t.knownGold !== undefined) t.knownGold -= before - (t.gold ?? 0);
  // Les gardes impayés le savent… et le raconteront (« le trésor du roi est vide ! »).
  if (unpaid.length) {
    const e = world.addFact({ actor: k?.id ?? COURONNE, verb: 'non-paye', crime: null, pos: unpaid[0].pos });
    for (const g of present) learn(world, g, e, 'vu');
  }
}

/** Jour 5 : la cour dépense (fête, entretien du château). */
export function courtExpenses(world: World): void {
  const t = treasury(world);
  if (t) {
    const before = t.gold ?? 0;
    t.gold = Math.max(0, before - TUNING.depensesCour);
    // Une dépense connue de la cour, pas un vol (mais un vol passé inaperçu le reste).
    if (t.knownGold !== undefined) t.knownGold -= before - t.gold;
  }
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
  const p = world.player;
  if (opinion(noble, p.id) < TUNING.trustThreshold) return { ok: false, text: 'Pourquoi le dirais-je à quelqu\'un comme toi ?' };
  const b = ballot(world, noble);
  if (!b) return { ok: true, text: 'Je ne sais pas.' };
  const when = world.voteAt !== undefined ? 'Demain matin, je voterai pour'
    : world.charges.roi ? 'Si le roi venait à mourir, Dieu l\'en garde, je voterais pour' : 'Je voterais pour';
  if (b.isPlayer) return { ok: true, text: `${when} toi : ${joinFr(reasonsToLike(world, noble, p))}.` };
  const why = reasonsToLike(world, noble, b);
  let text = why[0] === 'faute de mieux' ? `${when} ${b.name}, faute de mieux.` : `${when} ${b.name} : ${joinFr(why)}.`;
  // Et le joueur, où en est-il ? (dit avec des mots, pas des chiffres)
  const gap = voteScore(world, noble, b) - voteScore(world, noble, p);
  if (world.voteAt !== undefined && world.voteSuspicion) {
    text += ' Le roi est mort dans des circonstances troubles : ce n\'est pas le moment de confier la couronne à un étranger.';
  } else if (gap < 15 && opinion(noble, p.id) >= 20) text += ' Mais toi aussi, tu as su me plaire. Encore quelques attentions, et ma voix pourrait être à toi.';
  else if (gap < 40 && opinion(noble, p.id) >= 0) text += ' Toi ? Tu as encore du chemin à faire pour me convaincre.';
  else text += ' Toi ? Je te connais à peine. Un étranger sur le trône, il faudrait que je t\'estime beaucoup.';
  return { ok: true, text };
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
  const strikers = world.npcs.filter((c) => c.alive && c.onStrike).length;
  // 1. Le moment est-il venu ? Tout dépend de l'or du roi, qui paie ses gardes.
  let when: string;
  if (t <= 0) when = 'Le roi n\'a plus un sou pour payer ses gardes : c\'est le moment ou jamais !';
  else if (t < 30) when = 'On dit que le trésor du roi s\'épuise. Quand il ne pourra plus payer ses gardes, plus rien ne nous retiendra.';
  else when = 'Se soulever ? Tant que le roi a de l\'or pour payer ses gardes, ce serait de la folie. Il ne vit que de nos impôts : si on cessait de les payer, son trésor se viderait vite.';
  if (strikers) when += ` Déjà ${strikers} foyer${strikers > 1 ? 's refusent' : ' refuse'} de payer l'impôt.`;
  // 2. Et toi, te suivrait-on ?
  const op = opinion(npc, world.player.id);
  const me = op >= TUNING.peupleSoutien ? ' Ce jour-là, moi, je te suivrai.'
    : op >= TUNING.peupleSoutien / 2 ? ' Toi, je commence à te faire confiance. Encore un peu, et je te suivrai.'
    : ' Mais te suivre, toi ? Je ne te connais pas assez.';
  const all = support * 2 > total ? ' Et la plupart d\'entre nous parlent de toi en bien.'
    : support === 0 ? ' Et pour l\'instant, personne ici n\'est prêt à te suivre.'
    : ` Ici, ${support} sur ${total} te suivraient ; il en faudrait plus de la moitié.`;
  return { ok: true, text: when + me + all };
}

// Un noble ou le capitaine qui apprend la mort du roi ouvre la succession (abonnement, voir bus.ts).
onLearn('succession', 30, (world, c, e) => courtLearns(world, c, e));

// ─── Les faits qui disent l'état du royaume ─────────────────────────────────

/** `x` refuse l'impôt (grève) devant `collector` : un fait que les témoins raconteront. Une fois par jour. */
export function refuseTax(world: World, x: Character, collector: Character): void {
  const key = `refus-impot:${world.clock.day}`;
  if (x.received[key]) return;
  x.received[key] = 1;
  world.emit({ actor: x.id, verb: 'refuse-impot', target: collector.id, crime: null, pos: x.pos });
}

/**
 * Toutes les heures : ceux qui suivraient l'étranger (paysans prêts à se soulever, gardes prêts au coup d'État)
 * le disent. C'est par ce fait, qui circule, qu'on « sait » qui te soutient. S'ils changent d'avis, ils cessent de le dire.
 */
export function declareSupport(world: World): void {
  const p = world.player;
  if (!p.alive) return;
  for (const c of world.npcs) {
    if (!c.alive || c.offmap) continue;
    const rank = realRank(c, world.charges);
    const threshold = rank === 'paysan' ? TUNING.peupleSoutien : c.cls === 'garde' ? TUNING.coupGardesJoueur : undefined;
    if (threshold === undefined) continue;
    const mine = c.memory.find((m) => {
      const e = world.eventById(m.eventId);
      return e?.verb === 'soutient' && e.actor === c.id && e.target === p.id;
    });
    const supports = opinion(c, p.id) >= threshold;
    if (supports && !mine) {
      // Une seule déclaration par personne : s'il revient à son avis, c'est la même (pas de doublon qui circule).
      const old = world.events.find((x) => x.verb === 'soutient' && x.actor === c.id && x.target === p.id);
      const e = old ?? world.addFact({ actor: c.id, verb: 'soutient', target: p.id, crime: null, pos: c.pos });
      learn(world, c, e, 'vu');
    } else if (!supports && mine) {
      c.memory = c.memory.filter((m) => m !== mine);
      c.rallied = false; // il ne t'apprécie plus assez : il reprend sa promesse
    }
  }
}

/**
 * Un meurtre résolu calme la cour : si quelqu'un est condamné pour la mort du roi avant le vote,
 * la cour estime que justice est faite et vote sans méfiance (le sang royal ne compte plus double,
 * l'étranger n'est plus suspect). Que le condamné soit vraiment coupable… c'est une autre affaire.
 */
export function kingsMurderSolved(world: World, convicted: Character, crimes: number[]): void {
  if (!world.voteSuspicion || world.voteAt === undefined || !world.deadKing) return;
  if (!aboutDeadKing(world, crimes)) return;
  world.voteSuspicion = false;
  const name = convicted.isPlayer ? 'l\'étranger' : convicted.name;
  world.say(`La cour est rassurée : ${name} a été condamné pour la mort du roi. Le vote se fera sans méfiance.`);
}

/** Ces crimes concernent-ils la mort du roi défunt ? */
function aboutDeadKing(world: World, crimes: number[]): boolean {
  if (!world.deadKing) return false;
  return crimes.some((id) => {
    const e = world.eventById(id);
    return !!e && (deathOf(e) === world.deadKing || e.target === world.deadKing || e.itemOwner === world.deadKing);
  });
}
