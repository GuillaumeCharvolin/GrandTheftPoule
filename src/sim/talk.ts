// Parler : ce que le joueur peut dire ou demander à un PNJ, et ce que le PNJ répond.
// (Le menu en arborescence est dans game/WorldScene ; ici, uniquement la logique.)
//
//   Demander… une rumeur · son avis sur quelqu'un · (charge) l'impôt
//   Dire…     du bien de quelqu'un · du mal de quelqu'un · un fait (vrai… ou faux)
//   Proposer… de l'or · un objet · ton aide (une heure de travail) · acheter / vendre

import { isKO, type Character } from './character';
import type { Crime, WorldEvent } from './actions';
import { COURONNE, ITEM_INFO, itemLabel, type ItemKind } from './items';
import { changeOpinion, opinion, opinionLevel } from './social';
import { describeFact, factsToTell, knows, learn } from './memory';
import { isAsleep } from './perception';
import { judgeFor, weighTrial } from './justice';
import { describeDossier, dossier } from './dossier';
import { isFem } from '../data/villagers';
import { TUNING } from '../data/tuning';
import { onLearn } from './bus';
import type { World } from './world';

export interface Reply {
  ok: boolean;
  /** Ce que répond le PNJ (affiché entre guillemets). */
  text: string;
}

/** Nom tel que le PNJ le prononce. */
function nameOf(world: World, id: string, speaker?: Character): string {
  if (speaker && id === speaker.id) return 'moi';
  const c = world.byId(id);
  if (!c) return 'quelqu\'un';
  return c.isPlayer ? 'toi' : c.cls === 'sans-metier' ? 'l\'étranger' : c.name;
}

/** Le PNJ accepte-t-il de parler ? */
export function canTalk(world: World, npc: Character): Reply {
  if (!npc.alive) return { ok: false, text: '…' };
  if (isKO(npc, world.clock.t)) return { ok: false, text: '(Il est assommé.)' };
  if (isAsleep(npc)) return { ok: false, text: 'Zzz… Laisse-moi dormir.' };
  if (npc.brain.mode !== 'routine') return { ok: false, text: 'Pas maintenant !' };
  if (opinion(npc, world.player.id) < TUNING.refuseToTalk) return { ok: false, text: 'Passe ton chemin.' };
  return { ok: true, text: '' };
}

/** Le PNJ fait-il assez confiance au joueur pour le croire ? */
function trusts(world: World, npc: Character): boolean {
  return opinion(npc, world.player.id) > TUNING.trustThreshold;
}

// ─── Ce qui n'est pas possible, dit d'avance (l'option est grisée avec la raison) ──

/** Pourquoi on ne peut pas travailler avec lui maintenant (ou rien si c'est possible). */
export function workBlocked(world: World, npc: Character): string | undefined {
  if (!canHelp(npc)) return 'il ne travaille pas en ce moment';
  if (hoursLeft(world, npc) <= 0) return `déjà ${TUNING.workPerDay} h aujourd'hui, reviens demain`;
  if (opinion(npc, world.player.id) < TUNING.trustThreshold) return 'il ne veut pas de toi';
  return undefined;
}

/** Pourquoi il n'acceptera plus de cadeau aujourd'hui. */
export function giftBlocked(world: World, npc: Character): string | undefined {
  return tooManyGifts(world, npc) ? `déjà ${TUNING.giftsPerDay} cadeaux aujourd'hui, reviens demain` : undefined;
}

/** Tu lui as déjà dit du bien (ou du mal) de cette personne aujourd'hui. */
export function speakBlocked(world: World, npc: Character, aboutId: string, positive: boolean): string | undefined {
  if (aboutId === npc.id) return undefined;
  const k = `parole:${positive ? 'vante' : 'medit'}:${aboutId}`;
  return (npc.brain.cooldowns[k] ?? -Infinity) > world.clock.t ? 'déjà dit aujourd\'hui' : undefined;
}

/** Ta dernière rumeur : la connaît-il déjà ? */
export function repeatBlocked(world: World, npc: Character): string | undefined {
  const r = world.lastRumor;
  return r && knows(npc, r.eventId) ? 'il le sait déjà' : undefined;
}

// ─── Demander ───────────────────────────────────────────────────────────────

/** « Quoi de neuf ? » : le PNJ raconte son fait le plus intéressant (s'il veut bien). */
export function askRumor(world: World, npc: Character): Reply {
  const p = world.player;
  if (!trusts(world, npc)) return { ok: false, text: 'Je n\'ai rien à te dire.' };
  const facts = factsToTell(world, npc, p);
  if (facts.length === 0) {
    // L'habitude du jour, une fois ; ensuite, il n'a plus rien à dire.
    if (npc.brain.cooldowns.hint === world.clock.day) return { ok: true, text: 'C\'est tout ce que je sais.' };
    npc.brain.cooldowns.hint = world.clock.day;
    return { ok: true, text: weekHint(world) };
  }
  const e = facts[0];
  p.memory.push({ eventId: e.id, source: 'entendu', from: npc.id });
  return { ok: true, text: describeFact(world, e, npc.id, p.id) };
}

const LEVEL_TEXT = {
  hostile: 'Je ne peux pas le voir.',
  méfiant: 'Je m\'en méfie.',
  neutre: 'Je n\'en pense pas grand-chose.',
  amical: 'C\'est quelqu\'un de bien.',
  loyal: 'Je donnerais ma vie pour lui.',
} as const;

const LEVEL_TEXT_YOU = {
  hostile: 'Toi ? Je ne te supporte pas.',
  méfiant: 'Toi ? Je me méfie de toi.',
  neutre: 'Toi ? Je ne te connais pas vraiment.',
  amical: 'Toi ? Je t\'aime bien.',
  loyal: 'Toi ? Tu es un ami précieux.',
} as const;

/** « Que penses-tu de X ? » */
export function askOpinion(world: World, npc: Character, aboutId: string): Reply {
  const level = opinionLevel(opinion(npc, aboutId));
  if (aboutId === world.player.id) return { ok: true, text: LEVEL_TEXT_YOU[level] };
  if (aboutId === npc.id) return { ok: true, text: 'De moi ? Drôle de question.' };
  // On ne confie pas le fond de sa pensée à quelqu'un dont on se méfie.
  if (!trusts(world, npc)) return { ok: false, text: 'Ça ne te regarde pas.' };
  return { ok: true, text: `${nameOf(world, aboutId)} ? ${LEVEL_TEXT[level]}` };
}

// ─── Dire ───────────────────────────────────────────────────────────────────

/** Une seule fois par jour, par personne et par sujet : ça ne marche pas de répéter la même chose. */
function once(world: World, npc: Character, key: string): boolean {
  const k = `parole:${key}`;
  if ((npc.brain.cooldowns[k] ?? -Infinity) > world.clock.t) return false;
  npc.brain.cooldowns[k] = world.clock.t + 600; // une journée
  return true;
}

/** Plus le PNJ fait confiance au joueur, plus sa parole compte (de 0 à ~1,2). */
function weight(world: World, npc: Character): number {
  return Math.max(0, Math.min(1.2, (opinion(npc, world.player.id) + 50) / 100));
}

/** Dire du bien (`positive`) ou du mal de quelqu'un. */
export function speakOf(world: World, npc: Character, aboutId: string, positive: boolean): Reply {
  if (aboutId === npc.id) {
    if (positive) {
      if (once(world, npc, `flatte`)) changeOpinion(npc, world.player.id, TUNING.flatter);
      return { ok: true, text: 'Tu es bien aimable.' };
    }
    changeOpinion(npc, world.player.id, TUNING.insult);
    return { ok: false, text: 'Comment oses-tu ?!' };
  }
  if (!once(world, npc, `${positive ? 'vante' : 'medit'}:${aboutId}`)) {
    return { ok: false, text: 'Tu me l\'as déjà dit.' };
  }
  const delta = (positive ? TUNING.praise : -TUNING.praise) * weight(world, npc);
  // Dire du mal de quelqu'un qu'il aime beaucoup le vexe.
  if (!positive && opinion(npc, aboutId) > TUNING.closeThreshold) {
    changeOpinion(npc, world.player.id, TUNING.insult / 2);
    return { ok: false, text: `Ne parle pas comme ça de ${nameOf(world, aboutId)} !` };
  }
  changeOpinion(npc, aboutId, delta);
  const name = nameOf(world, aboutId);
  if (delta === 0) return { ok: false, text: 'Et pourquoi je te croirais ?' };
  return { ok: true, text: positive ? `Ah oui ? Je ne savais pas ça de ${name}.` : `Vraiment ? Je me méfierai de ${name}.` };
}

export type ClaimCrime = 'vol' | 'agression' | 'meurtre';

export const CLAIM_LABEL: Record<ClaimCrime, string> = {
  vol: 'a volé',
  agression: 'a attaqué',
  meurtre: 'a tué',
};

/** Le fait existe-t-il vraiment ? */
function realEvent(world: World, culpritId: string, crime: ClaimCrime, victimId: string, item?: ItemKind): WorldEvent | undefined {
  return world.events.find((e) => {
    if (e.lie || e.verb === 'preuve') return false; // un indice n'est pas le crime lui-même
    if (crime === 'meurtre') {
      return (e.crime === 'meurtre' && e.actor === culpritId && e.target === victimId) ||
        (e.verb === 'meurt' && e.actor === victimId && e.target === culpritId && !e.legit);
    }
    return e.crime === crime && e.actor === culpritId && (e.target === victimId || e.itemOwner === victimId) &&
      (!item || crime !== 'vol' || e.item === item);
  });
}

/**
 * Dire un fait : « [coupable] [a volé / a attaqué / a tué] [victime] ».
 * S'il est vrai, le PNJ l'apprend. S'il est faux, c'est un mensonge : le PNJ le croit s'il fait confiance
 * au joueur et que rien ne le contredit… et la rumeur part dans le village, jusqu'aux gardes.
 */
export function tellFact(world: World, npc: Character, culpritId: string, crime: ClaimCrime, victimId: string, item?: ItemKind): Reply {
  const p = world.player;
  if (culpritId === victimId) return { ok: false, text: 'Ça n\'a pas de sens.' };
  // Ce qui a été volé (de l'or par défaut).
  const stolen: ItemKind | undefined = crime === 'vol' ? item ?? 'or' : undefined;
  const real = realEvent(world, culpritId, crime, victimId, stolen);
  if (!real) world.playerLies++;

  // Contradictions : il sait que c'est faux.
  if (culpritId === npc.id) {
    changeOpinion(npc, p.id, TUNING.insult);
    return { ok: false, text: real ? 'Tais-toi ! Ce ne sont pas tes affaires.' : 'Menteur ! Je n\'ai jamais fait ça !' };
  }
  if (victimId === npc.id && !real) {
    changeOpinion(npc, p.id, TUNING.insult / 2);
    return { ok: false, text: 'Je crois que je m\'en serais rendu compte…' };
  }
  const victim = world.byId(victimId);
  // On ne croit pas à la mort de quelqu'un qu'on a vu vivant il y a peu (ce qu'il sait, pas la vérité).
  const seen = npc.observed[victimId]?.t;
  if (crime === 'meurtre' && !real && victim && seen !== undefined && world.clock.t - seen < TUNING.vuRecemment) {
    return { ok: false, text: `${victim.name} ? Je l'ai vu${isFem(victim.id) ? 'e' : ''} tout à l'heure, bien vivant${isFem(victim.id) ? 'e' : ''} !` };
  }
  // Crédibilité : on ne croit pas un inconnu (il faut être au moins son ami).
  if (opinion(npc, p.id) < TUNING.croireSeuil) {
    return { ok: false, text: trusts(world, npc) ? 'Qui es-tu pour dire ça ? Je ne te connais pas assez pour te croire.' : 'Je ne crois pas un mot de ce que tu dis.' };
  }
  // Démenti : il a vu le vrai coupable de ses yeux.
  if (!real) {
    const seen = npc.memory.filter((m) => m.source === 'vu').map((m) => world.eventById(m.eventId))
      .find((e) => e && !e.lie && e.actor !== culpritId && realEvent(world, e.actor, crime, victimId, stolen) === e);
    if (seen) {
      changeOpinion(npc, p.id, TUNING.insult / 2);
      const lie = world.events.find((x) => x.lie && x.actor === culpritId && x.crime === crime && x.target === victimId && x.item === stolen);
      if (lie) deny(world, npc, lie, seen.actor);
      const who = seen.actor === p.id ? 'toi' : nameOf(world, seen.actor);
      return { ok: false, text: seen.actor === p.id ? 'Menteur ! C\'est toi qui l\'as fait : je t\'ai vu !' : `Non, c'est ${who} qui l'a fait : je l'ai vu de mes yeux !` };
    }
  }
  if (opinion(npc, culpritId) > TUNING.closeThreshold) {
    changeOpinion(npc, p.id, TUNING.insult / 2);
    return { ok: false, text: `Jamais ${nameOf(world, culpritId)} ne ferait une chose pareille !` };
  }

  // Il a entendu dire que c'était faux (un démenti) : il tranche selon qui il croit le plus.
  const sameLie0 = world.events.find((x) => x.lie && x.actor === culpritId && x.crime === crime && x.target === victimId && x.item === stolen);
  const denial = sameLie0 ? knownDenial(world, npc, sameLie0) : undefined;
  if (denial && opinion(npc, denial.actor) >= opinion(npc, p.id)) {
    return { ok: false, text: `On m'a dit que c'était faux : ${nameOf(world, denial.actor)} l'a démenti. Je ${isFem(denial.actor) ? 'la' : 'le'} crois plus que toi.` };
  }
  // Une rumeur = un seul fait : raconter le même mensonge à plusieurs personnes, c'est la même histoire qui gagne des bouches.
  const sameLie = world.events.find((x) => x.lie && x.actor === culpritId && x.crime === crime && x.target === victimId && x.item === stolen);
  const e = real ?? sameLie ?? world.addFact({
    actor: culpritId, verb: crime === 'vol' ? 'prend' : 'attaque', target: victimId, crime: crime as Crime, pos: p.pos, lie: true,
    item: stolen, itemOwner: crime === 'vol' ? victimId : undefined,
  });
  world.lastRumor = { culprit: culpritId, crime, victim: victimId, eventId: e.id, item: stolen };
  if (knows(npc, e.id)) return { ok: true, text: 'Oui, je suis au courant.' };
  learn(world, npc, e, 'entendu', p.id);
  return { ok: true, text: crime === 'meurtre' ? 'Quelle horreur ! Il faut que ça se sache.' : 'Ça alors ! Je n\'en reviens pas.' };
}

// ─── Proposer ───────────────────────────────────────────────────────────────

/**
 * L'écho : ce qu'on fait pour quelqu'un plaît aussi à ceux qui l'apprécient beaucoup (palier Proche),
 * d'autant plus qu'ils l'apprécient (« Josse m'a dit que tu l'avais aidé »). Rien n'est figé : ce sont
 * les avis du moment qui comptent (au départ, surtout ses coéquipiers).
 */
export function teamEcho(world: World, npc: Character, delta: number): void {
  if (delta <= 0) return;
  for (const x of world.npcs) {
    if (x === npc || !x.alive) continue;
    const op = opinion(x, npc.id);
    if (op < TUNING.closeThreshold) continue;
    changeOpinion(x, world.player.id, delta * TUNING.echoEquipe * Math.min(op, 100) / 50);
  }
}

/** Plus on offre souvent à la même personne, moins chaque cadeau compte ; un voleur connu, encore moins. */
function giftEffect(world: World, npc: Character, giver: string, value: number): number {
  const n = npc.received[giver] ?? 0;
  npc.received[giver] = n + 1;
  const day = `cadeau:${world.clock.day}`;
  npc.received[day] = (npc.received[day] ?? 0) + 1;
  const thief = knowsThief(world, npc, giver) ? TUNING.giftFromThief : 1;
  return ((value * TUNING.giftPerGold) / (1 + n * TUNING.giftDiminishing)) * thief;
}

/** Le PNJ sait-il que `who` est un voleur ? */
function knowsThief(world: World, npc: Character, who: string): boolean {
  return npc.memory.some((m) => {
    const e = world.eventById(m.eventId);
    return e?.crime === 'vol' && e.actor === who && !e.lie;
  });
}

/** Trop de cadeaux le même jour : il refuse. */
function tooManyGifts(world: World, npc: Character): boolean {
  return (npc.received[`cadeau:${world.clock.day}`] ?? 0) >= TUNING.giftsPerDay;
}

export function offerGold(world: World, npc: Character, amount: number): Reply {
  const p = world.player;
  if (p.gold < amount) return { ok: false, text: '(Tu n\'as pas assez d\'or.)' };
  if (tooManyGifts(world, npc)) return { ok: false, text: 'C\'est trop, garde ton or.' };
  const thief = knowsThief(world, npc, p.id);
  p.gold -= amount;
  npc.gold += amount;
  const d = giftEffect(world, npc, p.id, amount);
  changeOpinion(npc, p.id, d);
  teamEcho(world, npc, d);
  world.emit({ actor: p.id, verb: 'donne', target: npc.id, item: 'or', crime: null, pos: p.pos, detail: `${amount} pièces` });
  if (thief) return { ok: true, text: 'De l\'or volé, je suppose ? … Je le prends quand même.' };
  return { ok: true, text: amount >= 10 ? 'Tant d\'or ! Merci, merci !' : 'C\'est gentil, merci.' };
}

export function offerItem(world: World, npc: Character, itemId: string): Reply {
  const p = world.player;
  const item = world.items.get(itemId);
  if (!item || item.carriedBy !== p.id) return { ok: false, text: '' };
  // Offrir à quelqu'un ce qu'on lui a volé…
  if (item.owner === npc.id) {
    world.giveItem(npc, item);
    changeOpinion(npc, p.id, 5);
    return { ok: true, text: 'Hé ! Mais c\'est à moi, ça !' };
  }
  // La bière : un homme la boit d'un trait… et s'effondre un moment (il ne voit plus rien). Les femmes n'y touchent pas.
  if (item.kind === 'biere') {
    if (isFem(npc.id)) return { ok: false, text: 'De la bière ? Non merci, très peu pour moi.' };
    if (tooManyGifts(world, npc)) return { ok: false, text: 'C\'est trop, garde-la.' };
    world.removeItem(item.id);
    const d = giftEffect(world, npc, p.id, ITEM_INFO.biere.value);
    changeOpinion(npc, p.id, d);
    teamEcho(world, npc, d);
    world.emit({ actor: p.id, verb: 'donne', target: npc.id, item: 'biere', crime: null, pos: p.pos });
    const hp = npc.hp;
    world.knockOut(npc);
    npc.hp = hp;
    npc.koUntil = world.clock.t + TUNING.biereKO;
    return { ok: true, text: 'À la tienne ! … Hic… Tout tourne…' };
  }
  if (tooManyGifts(world, npc)) return { ok: false, text: 'C\'est trop, garde-le.' };
  // Le pain : il s'arrête pour le manger, tourné vers celui qui le lui a offert, et ne bouge plus un moment.
  if (item.kind === 'pain') {
    npc.brain.watchUntil = world.clock.t + TUNING.salutPain;
    const dx = p.pos.x - npc.pos.x, dy = p.pos.y - npc.pos.y;
    npc.brain.watchFacing = Math.abs(dx) > Math.abs(dy) ? { x: Math.sign(dx) || 1, y: 0 } : { x: 0, y: Math.sign(dy) || 1 };
    npc.facing = npc.brain.watchFacing;
  }
  world.giveItem(npc, item);
  item.owner = npc.id;
  item.givenBy = p.id; // il sait d'où il vient : à la fouille, il le dira
  const value = Math.max(1, ITEM_INFO[item.kind].value);
  const d = giftEffect(world, npc, p.id, value);
  changeOpinion(npc, p.id, d);
  teamEcho(world, npc, d);
  world.emit({ actor: p.id, verb: 'donne', target: npc.id, item: item.kind, crime: null, pos: p.pos });
  if (item.kind === 'pain') return { ok: true, text: 'Du pain ! Merci, l\'ami. (Il se tourne vers toi et s\'arrête pour le manger.)' };
  return { ok: true, text: `Pour moi ? ${cap(itemLabel(item))} ! Merci.` };
}

const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

const WORKERS = new Set(['fermier', 'bucheron', 'saunier']);

/** Peut-on proposer son aide à ce PNJ, là, maintenant ? */
/** Est-ce quelqu'un avec qui on peut travailler (un paysan, le tavernier) ? */
export function isWorker(npc: Character): boolean {
  return WORKERS.has(npc.cls);
}

export function canHelp(npc: Character): boolean {
  const l = npc.brain.activityLabel;
  return WORKERS.has(npc.cls) &&
    ['travaille aux champs', 'coupe du bois', 'récolte le sel', 'sert à boire'].includes(l);
}

/** Combien d'heures ce PNJ accepte-t-il encore aujourd'hui ? */
export function hoursLeft(world: World, npc: Character): number {
  return Math.max(0, TUNING.workPerDay - (npc.received[`travail:${world.clock.day}`] ?? 0));
}

/**
 * « Je peux t'aider ? » : quelques heures de travail à ses côtés. Il te paie un peu et t'apprécie davantage.
 * (Le temps qui passe est géré par l'affichage, avec un fondu.)
 */
export function work(world: World, npc: Character, hours = 1): Reply {
  const p = world.player;
  if (!canHelp(npc)) return { ok: false, text: 'Je ne travaille pas en ce moment. Reviens quand je serai à l\'ouvrage, en journée.' };
  if (opinion(npc, p.id) < TUNING.trustThreshold) return { ok: false, text: 'Je ne veux pas de toi ici.' };
  const h = Math.min(hours, hoursLeft(world, npc));
  if (h <= 0) return { ok: false, text: `Ça ira pour aujourd'hui, merci. Reviens demain : ${TUNING.workPerDay} heures par jour, pas plus.` };
  const k = `travail:${world.clock.day}`;
  npc.received[k] = (npc.received[k] ?? 0) + h;
  // Ton travail produit sa propre paie (la récolte en plus) : il ne vide pas la bourse du paysan,
  // qui doit encore payer l'impôt.
  for (let i = 0; i < h; i++) changeOpinion(npc, p.id, TUNING.workOpinion);
  teamEcho(world, npc, h * TUNING.workOpinion);
  const pay = h * TUNING.workPay;
  p.gold += pay;
  world.emit({ actor: p.id, verb: 'aide', target: npc.id, crime: null, pos: p.pos });
  const thanks = h > 1 ? `Merci pour ces ${h} heures de travail !` : 'Merci pour le coup de main !';
  return { ok: true, text: pay > 0 ? `${thanks} Tiens, ${pay} pièce${pay > 1 ? 's' : ''}.` : thanks };
}

// ─── Actions dédiées aux charges ────────────────────────────────────────────

/** Le joueur collecteur réclame l'impôt à un chef de foyer. */
export function collectTax(world: World, npc: Character): Reply {
  const p = world.player;
  if (npc.gold < TUNING.impot) return { ok: false, text: 'Je n\'ai pas un sou.' };
  if (opinion(npc, p.id) + TUNING.officialBonus < 0) return { ok: false, text: 'Pas pour toi, collecteur.' };
  const k = `impot:${world.clock.day}`;
  if ((npc.received[k] ?? 0) > 0) return { ok: false, text: 'J\'ai déjà payé !' };
  npc.received[k] = 1;
  npc.gold -= TUNING.impot;
  p.gold += TUNING.impot;
  world.taxCollectedByPlayer += TUNING.impot;
  return { ok: true, text: 'Voilà l\'impôt du roi.' };
}

/** Le joueur collecteur remet l'impôt au roi (il peut aussi le garder pour lui…). */
export function handTaxToKing(world: World): Reply {
  const p = world.player;
  const amount = Math.min(p.gold, world.taxCollectedByPlayer);
  if (amount <= 0) return { ok: false, text: 'Tu n\'as rien collecté.' };
  p.gold -= amount;
  world.taxCollectedByPlayer = 0;
  const tresor = [...world.items.values()].find((i) => i.kind === 'coffre' && i.owner === COURONNE);
  if (tresor) {
    tresor.gold = (tresor.gold ?? 0) + amount;
    if (tresor.knownGold !== undefined) tresor.knownGold += amount;
  }
  world.lastTaxDeposit = { day: world.clock.day, amount };
  const king = world.charges.roi ? world.byId(world.charges.roi) : undefined;
  if (king) changeOpinion(king, p.id, 10);
  return { ok: true, text: `${amount} pièces. Bon travail, collecteur.` };
}

/** Quand il n'y a rien de neuf : ce qui se passe d'habitude ce jour-là (pour que le monde soit lisible). */
function weekHint(world: World): string {
  if (world.voteAt !== undefined) return 'Le trône est vide ! Les nobles vont voter pour un nouveau roi.';
  return customs(world).join(' ');
}

/** Ce qui se passe d'habitude, jour par jour (la coutume, que tout le monde connaît). */
const CUSTOM: Record<number, string | undefined> = {
  1: 'le jour de l\'impôt : la collectrice fait sa tournée le matin',
  2: undefined,
  3: 'jour de marché : le marchand de l\'Est est sur la place',
  4: 'la réunion des gardes, de 20 h à 22 h : le capitaine juge les petits vols',
  5: 'la fête : le soir, tout le village est à la taverne ou sur la place… sauf le roi, qui reste dans sa grande salle',
};

/** « Aujourd'hui, c'est… », « Demain, c'est… » (la coutume, connue de tous). */
export function customs(world: World): string[] {
  const today = CUSTOM[world.clock.weekday];
  const tomorrow = CUSTOM[(world.clock.weekday % 5) + 1];
  const out: string[] = [];
  if (today) out.push(`Aujourd'hui, c'est ${today}.`);
  if (tomorrow) out.push(`Demain, c'est ${tomorrow}.`);
  if (out.length === 0) out.push('Rien de spécial aujourd\'hui.');
  return out;
}

// ─── Se renseigner ──────────────────────────────────────────────────────────

/** « Qui compte pour toi ? » / « Avec qui ne t'entends-tu pas ? » */
export function askRelations(world: World, npc: Character, friends: boolean): Reply {
  if (!trusts(world, npc)) return { ok: false, text: 'Ça ne te regarde pas.' };
  const others = world.characters.filter((c) => c !== npc && c.alive && !c.id.startsWith('ancien-'));
  const list = others
    .map((c) => ({ c, op: opinion(npc, c.id) }))
    .filter((x) => (friends ? x.op > TUNING.closeThreshold : x.op < -10))
    .sort((a, b) => (friends ? b.op - a.op : a.op - b.op))
    .slice(0, 4)
    .map((x) => (x.c.isPlayer ? 'toi' : x.c.name));
  if (list.length === 0) return { ok: true, text: friends ? 'Personne de bien proche, à vrai dire.' : 'Je m\'entends avec tout le monde.' };
  return { ok: true, text: friends ? `Ceux qui comptent pour moi : ${list.join(', ')}.` : `Je ne supporte pas : ${list.join(', ')}.` };
}

/** « Quelle est la justice ici ? » : les crimes et leurs peines (tout le monde le sait). */
export function explainJustice(_world: World, _npc: Character): Reply {
  return { ok: true, text: 'Voler, c\'est une amende (le cachot si on vole le trésor du roi). Frapper quelqu\'un, c\'est le cachot jusqu\'au matin, et la garde saisit la moitié de ton or. Tuer, c\'est la mort. Bousculer n\'est pas un crime… sauf si l\'autre tombe à l\'eau. Assommer, c\'est une bagarre ; achever quelqu\'un à terre ou le poignarder dans le dos, c\'est un meurtre. Et le roi, lui, est au-dessus des lois.' };
}

/** « Comment fonctionne un procès ? » : au capitaine et au roi, ceux qui jugent. */
export function explainTrial(_world: World, _npc: Character): Reply {
  return { ok: true, text: `Un garde qui voit un crime arrête le coupable sur-le-champ. Sinon, il faut deux preuves pour l'arrêter : chaque témoin qui l'a vu faire, l'objet du crime trouvé sur lui, ou ${TUNING.rumeurPreuve} personnes qui le racontent. Le procès a lieu le lendemain à ${TUNING.heureProces} h : il est coupable si ses preuves sont plus nombreuses que ses défenseurs, les proches qui l'apprécient et ne croient pas l'accusation (${TUNING.defenseursMax} au plus). Innocent, on cherche qui a lancé la rumeur.` };
}

/** « Quel est ton rôle ? » : chacun explique ce qu'il fait (et donc comment marche le monde). */
export function explainRole(world: World, npc: Character): Reply {
  const ch = world.charges;
  if (ch.roi === npc.id) return { ok: true, text: 'Je règne. Je nomme les nobles, le capitaine et le collecteur, et je juge les crimes de sang. Le soir, je compte mes nobles.' };
  if (ch.capitaine === npc.id) return { ok: true, text: 'Je commande la garde : les gardes me rapportent ce qu\'ils voient, et je juge les vols et les coups. Je choisis les gardes et le tavernier, et le soir je compte mes hommes.' };
  if (ch.tavernier === npc.id) return { ok: true, text: 'Je tiens la taverne : je vends du pain et de la bière. Ma bière est forte : offerte à un homme, elle l\'assomme net (les femmes, elles, n\'y touchent pas). Le pain, lui, soigne, et celui à qui tu en offres se tourne vers toi et s\'arrête un moment pour le manger, sans bouger. Le soir, tout le village y passe… et tout s\'y raconte. C\'est le capitaine qui m\'a confié la taverne ; le soir, je remarque qui manque au village.' };
  if (ch.collecteur === npc.id) return { ok: true, text: 'Je collecte l\'impôt du roi, chaque jour 1 au matin, escorté par des gardes si j\'en trouve. Je le dépose au trésor avant 13 h.' };
  switch (npc.cls) {
    case 'garde': return { ok: true, text: 'Je monte la garde et j\'arrête ceux que la garde recherche. Entre nous… si le roi nous décevait, la garde suivrait le capitaine, et le capitaine suivrait l\'homme que ses gardes respectent.' };
    case 'courtisan': return { ok: true, text: 'Je sers à la cour. Si le roi venait à mourir, c\'est nous, les nobles, qui voterions pour le prochain, le lendemain matin. Les cadeaux et les belles paroles ont toujours pesé dans nos votes… Un roi assassiné nous rendrait méfiants envers les étrangers, sauf si l\'assassin était condamné avant le vote. Et un étranger qui veut être candidat doit se faire présenter à la cour par l\'un de nous.' };
    case 'marchand': return { ok: true, text: 'Je viens de l\'Est chaque jour de marché. J\'achète tout, sans poser de questions.' };
    default: return { ok: true, text: 'Je travaille dur, et je paie l\'impôt au roi chaque jour 1. Avec, il paie ses gardes chaque matin. Si son trésor était vide… le peuple choisirait son roi.' };
  }
}

/** Pour les gardes, le capitaine et le roi : qui est recherché, et quels procès approchent. */
export function askJustice(world: World, npc: Character): Reply {
  const name = (id: string) => (id === world.player.id ? 'toi' : world.byId(id)?.name ?? '?');
  // Qui, et pourquoi (le crime seulement : d'où vient l'information, c'est l'affaire de la garde).
  const wanted = Object.entries(world.wanted).filter(([, w]) => knows(npc, w.eventId))
    .map(([id, w]) => (w.reason ? `${name(id)} (${w.reason.split(' (')[0]})` : name(id)));
  const trials = Object.keys(world.trials).map((id) => name(id));
  const parts: string[] = [];
  parts.push(wanted.length ? `La garde recherche : ${wanted.join(', ')}.` : 'Personne n\'est recherché en ce moment.');
  if (trials.length) parts.push(`Au cachot, en attente de leur procès demain à 8 h : ${trials.join(', ')}.`);
  return { ok: true, text: parts.join(' ') };
}

/** Aux gardes et au roi : « Que va-t-il arriver à X ? » (rend la justice lisible). */
export function askFate(world: World, npc: Character, xId: string): Reply {
  const x = world.byId(xId);
  if (!x) return { ok: false, text: 'Qui ça ?' };
  const me = xId === world.player.id;
  // Tournures selon qu'on parle du joueur (« tu ») ou d'un autre (« il »).
  const g = me
    ? { waits: 'Tu attends', willBe: 'Tu seras', him: 'toi', seen: 'te', out: 'tu t\'en sortiras', is: 'Tu es', risk: 'tu risques', his: 'ton', her: 'ta', cond: 'tu seras condamné', would: 'tu serais' }
    : { waits: `${x.name} attend`, willBe: `${x.name} sera`, him: 'lui', seen: 'le', out: 'il s\'en sortira', is: `${x.name} est`, risk: 'il risque', his: 'son', her: 'sa', cond: 'il sera condamné', would: 'il serait' };
  const trial = world.trials[xId];
  if (trial) {
    const judgeC = judgeFor(world, trial.sentence);
    if (!judgeC) return { ok: true, text: `${g.waits} ${g.his} procès, mais il n'y a plus personne pour juger…` };
    const v = weighTrial(world, x, trial.crimes, judgeC);
    const n = v.defenders.length;
    const proofs = ` ${v.proofs} preuve${v.proofs > 1 ? 's' : ''} contre ${g.him}`;
    const allies = n ? `, ${n} proche${n > 1 ? 's' : ''} pour ${g.him}.` : `, personne pour ${g.him}.`;
    const outcome = v.guilty
      ? ` À mon avis, ${g.cond} : ${trial.sentence === 'execution' ? 'la mort' : 'le cachot'}.`
      : ` À mon avis, ${g.out}.`;
    return { ok: true, text: `${g.willBe} jugé demain à 8 h par ${judgeC.name}.${proofs}${allies}${outcome}` };
  }
  const w = world.wanted[xId];
  if (w && knows(npc, w.eventId)) {
    const what = w.sentence === 'execution' ? 'la mort' : w.sentence === 'cachot' ? 'le cachot' : 'une amende';
    const when = w.trial ? `Arrêté, ${g.would} jugé le lendemain matin ; ` : 'Pris, ';
    return { ok: true, text: `La garde ${g.seen} recherche. ${when}${g.risk} ${what}.` };
  }
  if (x.jailedUntil !== undefined) return { ok: true, text: `${g.is} au cachot jusqu'à demain matin.` };
  return { ok: true, text: `Rien, à ma connaissance. La garde n'a rien contre ${g.him}.` };
}

/** Ta dernière rumeur, racontée en une phrase, et combien de gens y croient. */
export function rumorStatus(world: World): { text: string; believers: number } | undefined {
  const r = world.lastRumor;
  const e = r ? world.eventById(r.eventId) : undefined;
  if (!r || !e) return undefined;
  const believers = world.npcs.filter((c) => c.alive && c.memory.some((m) => m.eventId === e.id)).length;
  return { text: describeFact(world, e), believers };
}

/**
 * « Accuser X de… » auprès d'un garde, du capitaine ou du roi : c'est raconter le fait (vrai ou faux),
 * et il répond par l'état du DOSSIER : combien de preuves, et ce qui manque.
 */
export function accuse(world: World, npc: Character, culpritId: string, crime: ClaimCrime, victimId: string, item?: ItemKind): Reply {
  const r = tellFact(world, npc, culpritId, crime, victimId, item);
  if (!r.ok) return r;
  const kind = crime === 'vol' ? 'vol' : crime === 'agression' ? 'coup' : 'meurtre';
  const c = { culprit: culpritId, victim: victimId, kind } as const;
  const d = dossier(world, c, npc.id);
  const who = culpritId === world.player.id ? 'Toi' : nameOf(world, culpritId);
  const what = crime === 'vol' ? `un vol chez ${nameOf(world, victimId)}` : crime === 'agression' ? `avoir frappé ${nameOf(world, victimId)}` : `le meurtre de ${nameOf(world, victimId)}`;
  if (world.wanted[culpritId]) return { ok: true, text: `${who}, ${what} ? Il est déjà recherché. ${describeDossier(world, c, d)}` };
  return { ok: true, text: `${who}, ${what} ? ${describeDossier(world, c, d)}` };
}

// ─── La taverne et l'information ─────────────────────────────────────────────

/** Ceux qui boiraient à ta santé : les présents, éveillés, dans la taverne (le tavernier compris). */
export function tavernGuests(world: World, tavernier: Character): Character[] {
  const b = world.buildingAt(tavernier.pos);
  if (!b) return [tavernier];
  return world.npcs.filter((c) => c.alive && !c.offmap && !isAsleep(c) && world.buildingAt(c.pos) === b);
}

/** Pourquoi on ne peut pas payer une tournée maintenant (ou rien si c'est possible). */
export function roundBlocked(world: World, tavernier: Character): string | undefined {
  if (world.player.gold < TUNING.tournee) return `il te faut ${TUNING.tournee} or`;
  if (tavernier.received[`tournee:${world.clock.day}`]) return 'une par jour';
  if (tavernGuests(world, tavernier).length < 2) return 'personne à la taverne';
  return undefined;
}

/** « Une tournée pour tout le monde ! » : chacun des présents t'apprécie un peu plus. */
export function payRound(world: World, tavernier: Character): Reply {
  const why = roundBlocked(world, tavernier);
  if (why) return { ok: false, text: why };
  const p = world.player;
  p.gold -= TUNING.tournee;
  tavernier.gold += TUNING.tournee;
  tavernier.received[`tournee:${world.clock.day}`] = 1;
  const guests = tavernGuests(world, tavernier);
  for (const c of guests) changeOpinion(c, p.id, TUNING.tourneeAvis);
  world.emit({ actor: p.id, verb: 'donne', target: tavernier.id, item: 'biere', crime: null, pos: tavernier.pos, detail: 'une tournée' });
  return { ok: true, text: `Une tournée offerte par l'étranger ! À ta santé ! (${guests.length} personnes trinquent avec toi)` };
}

/** Ce qu'on peut donner pour qu'il en dise plus : de l'or, du pain, une bière, une poule. */
export type InfoPrice = 'or' | 'pain' | 'biere' | 'poule';

export function infoPriceBlocked(world: World, price: InfoPrice): string | undefined {
  const p = world.player;
  if (price === 'or') return p.gold < TUNING.prixInfo ? `il te faut ${TUNING.prixInfo} or` : undefined;
  return p.inventory.some((id) => world.items.get(id)?.kind === price) ? undefined : 'tu n\'en as pas';
}

/** Le payer pour qu'il en dise plus : l'or ou l'objet change de main (ce n'est pas un cadeau : il ne t'en aime pas plus). */
export function payForInfo(world: World, npc: Character, price: InfoPrice): Reply {
  const why = infoPriceBlocked(world, price);
  if (why) return { ok: false, text: why };
  const p = world.player;
  if (price === 'or') {
    p.gold -= TUNING.prixInfo;
    npc.gold += TUNING.prixInfo;
  } else {
    const id = p.inventory.find((i) => world.items.get(i)?.kind === price)!;
    const item = world.items.get(id)!;
    world.giveItem(npc, item);
    item.owner = npc.id;
    item.givenBy = p.id;
  }
  return { ok: true, text: 'Bon… Puisque tu insistes, je vais tout te dire.' };
}

// ─── Les démentis ────────────────────────────────────────────────────────────
// Celui qui a vu le vrai coupable dément un mensonge : le démenti devient un fait qui circule comme une rumeur.
// Qui connaît le mensonge ET le démenti tranche selon son avis : s'il croit plus celui qui dément que le
// menteur (le joueur), il oublie le mensonge et pense moins de bien du menteur.

/** « ce n'est pas Arnaud qui a volé Josse, c'est Raoul » */
function denialText(world: World, lie: WorldEvent, trueCulprit?: string): string {
  // Court (ça se dit en passant) : « le voleur, c'est Raoul », ou « ce n'est pas Arnaud ».
  if (!trueCulprit) return `ce n'est pas ${nameOf(world, lie.actor)}`;
  const who = lie.crime === 'meurtre' ? 'l\'assassin' : lie.crime === 'vol' ? 'le voleur' : 'le coupable';
  return `${who}, c'est ${trueCulprit === world.player.id ? 'lui-même' : nameOf(world, trueCulprit)}`;
}

/** `who` dément le mensonge `lie` (une seule fois). */
export function deny(world: World, who: Character, lie: WorldEvent, trueCulprit?: string): WorldEvent {
  const existing = world.events.find((x) => x.verb === 'dement' && x.actor === who.id && x.crimeId === lie.id);
  if (existing) return existing;
  const e = world.addFact({ actor: who.id, verb: 'dement', target: world.player.id, crime: null, pos: who.pos, crimeId: lie.id,
    detail: denialText(world, lie, trueCulprit) });
  // Celui qui dément oublie le mensonge s'il l'avait entendu, et le dit autour de lui.
  who.memory = who.memory.filter((m) => m.eventId !== lie.id);
  learn(world, who, e, 'vu');
  return e;
}

/** Le démenti que `c` connaît pour ce mensonge (le plus crédible pour lui). */
function knownDenial(world: World, c: Character, lie: WorldEvent): WorldEvent | undefined {
  return c.memory.map((m) => world.eventById(m.eventId))
    .filter((x): x is WorldEvent => !!x && x.verb === 'dement' && x.crimeId === lie.id)
    .sort((a, b) => opinion(c, b.actor) - opinion(c, a.actor))[0];
}

/** `c` a vu de ses yeux le vrai coupable du crime dont parle ce mensonge ? */
function sawTrueCulprit(world: World, c: Character, lie: WorldEvent): WorldEvent | undefined {
  const crime = lie.crime as ClaimCrime;
  return c.memory.filter((m) => m.source === 'vu').map((m) => world.eventById(m.eventId))
    .find((x): x is WorldEvent => !!x && !x.lie && x.actor !== lie.actor && x.verb !== 'dement' &&
      realEvent(world, x.actor, crime, lie.target ?? '', lie.item) === x);
}

/** Il connaît le mensonge et un démenti : il tranche. */
function weighDenial(world: World, c: Character, lie: WorldEvent): void {
  const d = knownDenial(world, c, lie);
  if (!d || !knows(c, lie.id)) return;
  if (opinion(c, d.actor) >= opinion(c, world.player.id)) {
    c.memory = c.memory.filter((m) => m.eventId !== lie.id);
    changeOpinion(c, world.player.id, TUNING.insult / 2);
  }
}

onLearn('dementi', 25, (world, c, e) => {
  if (c.isPlayer) return;
  if (e.verb === 'dement' && e.crimeId !== undefined) {
    const lie = world.eventById(e.crimeId);
    if (lie) weighDenial(world, c, lie);
    return;
  }
  if (!e.lie) return;
  // Un témoin du vrai crime entend le mensonge : il le dément.
  const truth = sawTrueCulprit(world, c, e);
  if (truth) {
    deny(world, c, e, truth.actor);
    return;
  }
  weighDenial(world, c, e);
});
