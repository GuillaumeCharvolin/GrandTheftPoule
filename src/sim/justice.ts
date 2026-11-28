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
import { confidenceOf, corroborated, culprit, isGrave, knows, learn } from './memory';
import { changeOpinion, opinion } from './social';
import { canSee, isAsleep } from './perception';
import { kingsMurderSolved } from './throne';
import { onLearn } from './bus';
import { releaseFrom, resetBrain } from './intentions';
import { COURONNE } from './items';
import { PLACES } from '../data/places';
import { TUNING } from '../data/tuning';
import type { World } from './world';

import type { Sentence } from './facts';
import { sentenceFor } from './facts';
export type { Sentence };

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
  /**
   * Crime grave connu seulement par des rumeurs (aucun garde ne l'a vu) : l'accusé sera arrêté
   * puis jugé le lendemain matin, et pourra se défendre.
   */
  trial?: boolean;
}

/** Un garde (ou le juge) a-t-il vu ce crime de ses yeux ? Sinon, on ne le connaît que par des rumeurs. */
export function flagrant(world: World, e: WorldEvent, judgeC?: Character): boolean {
  // Un indice n'est pas un flagrant délit : il mène toujours à un procès.
  if (e.verb === 'preuve') return false;
  if (judgeC && judgeC.memory.some((m) => m.eventId === e.id && m.source === 'vu')) return true;
  return world.characters.some((g) => g.cls === 'garde' && g.memory.some((m) => m.eventId === e.id && m.source === 'vu'));
}

export { sentenceFor } from './facts';

/** La garde déclare `culpritId` recherché (ou aggrave sa sanction). `by` connaît la décision. */
export function declareWanted(world: World, culpritId: string, sentence: Sentence, crimes: number[], by: Character, trial = false): void {
  if (culpritId === world.charges.roi) return; // le roi est au-dessus des lois
  const current = world.wanted[culpritId];
  // Les petits délits ne passent jamais en procès ; un seul fait vu en flagrant délit suffit à s'en passer.
  const needsTrial = sentence !== 'amende' && trial && (current?.trial ?? true);
  const judged = new Set(world.judged);
  const fresh = crimes.filter((id) => !judged.has(id) && !current?.crimes.includes(id));
  if (current && SEVERITY[current.sentence] >= SEVERITY[sentence]) {
    current.crimes.push(...fresh);
    if (!needsTrial) current.trial = false;
    return;
  }
  const e = world.addFact({ actor: culpritId, verb: 'recherche', crime: null, pos: by.pos, detail: sentence });
  world.wanted[culpritId] = { sentence, eventId: e.id, crimes: [...(current?.crimes ?? []), ...fresh], trial: needsTrial };
  learn(world, by, e, 'vu');
  // Une décision du roi ou du capitaine est un ordre : les gardes présents l'entendent,
  // les autres l'apprendront en croisant un garde qui la connaît (voir guardsShareOrders).
  if (world.charges.roi === by.id || world.charges.capitaine === by.id) {
    for (const g of world.npcs) {
      if (g.alive && g.cls === 'garde' && distance(g.pos, by.pos) <= 8 && canSee(world.map, g, by.pos, world.clock.hour)) {
        learn(world, g, e, 'entendu', by.id);
      }
    }
  }
  const c = world.byId(culpritId);
  if (c?.isPlayer) world.say(`La garde te recherche : tu risques ${SENTENCE_LABEL[sentence]}.`);
}

/**
 * Un garde (ou le capitaine) juge les crimes qu'il connaît.
 * `petty` : jugeant aussi les petits délits (réunion du jour 4, ou garde témoin).
 */
export function judge(world: World, judgeC: Character, petty: boolean, only?: string): void {
  const byCulprit = new Map<string, { sentence: Sentence; crimes: number[]; trial: boolean; accused: boolean }>();
  const judged = new Set(world.judged);
  for (const m of judgeC.memory) {
    const e = world.eventById(m.eventId);
    if (!e || judged.has(e.id)) continue;
    const s = sentenceFor(e);
    const who = culprit(e);
    if (!s || !who || who === judgeC.id || (only && who !== only)) continue;
    // Le roi est au-dessus des lois : on ne l'arrête pas, on ne le juge pas. Mais on le pense, et ça se dit.
    if (who === world.charges.roi) {
      const k = 'roi-intouchable';
      if ((judgeC.brain.cooldowns[k] ?? -Infinity) < world.clock.t) {
        judgeC.brain.cooldowns[k] = world.clock.t + 120;
        judgeC.brain.say = { text: 'On n\'arrête pas le roi… mais si c\'est vrai, il ne mérite plus notre respect.', icon: 'alerte', from: world.clock.t, until: world.clock.t + 5 };
      }
      continue;
    }
    // Un indice sur un crime déjà jugé ne compte plus.
    if (e.verb === 'preuve' && e.crimeId !== undefined && judged.has(e.crimeId)) continue;
    if (!petty && s === 'amende') continue;
    const cur = byCulprit.get(who);
    const hearsay = !flagrant(world, e, judgeC);
    // Un indice seul ne fait accuser personne : il faut aussi un témoignage (vu ou entendu).
    const accuses = e.verb !== 'preuve';
    if (!cur) byCulprit.set(who, { sentence: s, crimes: [e.id], trial: hearsay, accused: accuses });
    else {
      cur.crimes.push(e.id);
      if (accuses) cur.accused = true;
      if (!hearsay) cur.trial = false;
      if (SEVERITY[s] > SEVERITY[cur.sentence]) cur.sentence = s;
    }
  }
  for (const [who, v] of byCulprit) {
    const c = world.byId(who);
    if (!c || !c.alive || !v.accused) continue;
    declareWanted(world, who, v.sentence, v.crimes, judgeC, v.trial);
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
  delete world.wanted[x.id];
  // Une fois puni, on repart de zéro pour tout ce que la garde savait déjà de lui :
  // pas de deuxième arrestation pour la même chose racontée autrement.
  const authorities = world.npcs.filter((c) => c.cls === 'garde' || world.charges.roi === c.id);
  for (const a of authorities) {
    for (const m of a.memory) {
      const e = world.eventById(m.eventId);
      if (e && culprit(e) === x.id && !w.crimes.includes(e.id)) w.crimes.push(e.id);
    }
  }
  // Les autres gardes qui le poursuivaient retournent à leurs occupations.
  releaseFrom(world, x.id, guard);
  delete world.resisting[x.id];

  // Sur la foi de rumeurs : cachot en attendant le procès du lendemain matin.
  if (w.trial) {
    const day = world.clock.hour < TUNING.heureProces - 1 ? world.clock.day : world.clock.day + 1;
    const at = (day - 1) * 600 + (TUNING.heureProces / 24) * 600;
    world.trials[x.id] = { ...w, at };
    if (!x.isPlayer) {
      // L'accusé clame son innocence et appelle ses proches à témoigner.
      const ally = world.npcs.filter((c) => c.alive && c !== x && opinion(c, x.id) > TUNING.closeThreshold)
        .sort((a, b) => opinion(b, x.id) - opinion(a, x.id))[0];
      const text = ally ? `Je suis innocent ! Demandez à ${ally.name} !` : 'Je suis innocent !';
      x.brain.say = { text, icon: 'alerte', from: world.clock.t, until: world.clock.t + 5 };
    }
    jail(world, x, at);
    world.addFact({ actor: x.id, verb: 'sanction', target: guard.id, crime: null, pos: x.pos, detail: 'arrete' });
    if (x.isPlayer) world.say('Les gardes te jettent au cachot. Tu seras jugé demain matin.');
    return;
  }

  world.judged.push(...w.crimes);
  kingsMurderSolved(world, x, w.crimes); // pris sur le fait pour la mort du roi
  if (w.sentence === 'execution') {
    execute(world, x, guard);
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
    if (tresor) {
      tresor.gold = (tresor.gold ?? 0) + paid;
      if (tresor.knownGold !== undefined) tresor.knownGold += paid;
    }
    world.addFact({ actor: x.id, verb: 'sanction', target: guard.id, crime: null, pos: x.pos, detail: 'amende' });
    if (x.isPlayer) world.say(`Tu paies ${paid} pièces d'amende. Te voilà quitte… pour cette fois.`);
    return;
  }

  // Cachot : jusqu'au lendemain 6 h, et la garde saisit la moitié de son or.
  const seized = seizeGold(world, x);
  const day = world.clock.day;
  const release = day * 600 + (6 / 24) * 600; // jour suivant, 6 h (600 s = une journée)
  jail(world, x, release);
  world.addFact({ actor: x.id, verb: 'sanction', target: guard.id, crime: null, pos: x.pos, detail: 'cachot' });
  // (pour le joueur, l'affichage fait un fondu au noir puis fait filer la nuit : voir WorldScene)
  if (x.isPlayer) world.say(`Les gardes te jettent au cachot${seized ? ` et saisissent ${seized} pièces d'or` : ''}… Au matin, ta dette sera payée : la garde n'y reviendra plus.`);
}

/** La garde saisit une part de l'or du condamné, versée au trésor. */
function seizeGold(world: World, x: Character): number {
  const amount = Math.floor(x.gold * TUNING.saisieCachot);
  if (amount <= 0) return 0;
  x.gold -= amount;
  const tresor = [...world.items.values()].find((i) => i.kind === 'coffre' && i.owner === COURONNE);
  if (tresor) {
    tresor.gold = (tresor.gold ?? 0) + amount;
    if (tresor.knownGold !== undefined) tresor.knownGold += amount;
  }
  return amount;
}

function jail(world: World, x: Character, until: number): void {
  const spot = PLACES.cachot.spots[0];
  x.pos = { x: spot.x + 0.5, y: spot.y + 0.5 };
  x.jailedUntil = until;
  x.koUntil = undefined;
  x.hp = Math.max(1, x.hp);
  x.brain.mission = undefined;
  resetBrain(world, x);
}

/** Ceux qui assistent à une décision de justice : tout le monde à portée de voix de la cour, plus les gardes. */
function audience(world: World, around: Character): Character[] {
  return world.npcs.filter((c) => c.alive && !c.offmap && (c.cls === 'garde' || distance(c.pos, around.pos) < 14));
}

/** Exécution publique : tous les présents savent pourquoi cette personne est morte. */
function execute(world: World, x: Character, by: Character): void {
  const e = world.addFact({ actor: x.id, verb: 'sanction', target: by.id, crime: null, pos: x.pos, detail: 'execution' });
  for (const c of audience(world, by)) learn(world, c, e, 'vu');
  if (x.isPlayer) world.say('« Au nom du roi. » La sentence est la mort.');
  x.executed = true;
  world.kill(x, by, 'est exécuté par la garde', true);
}

// ─── Le procès ──────────────────────────────────────────────────────────────

/** Le juge : le roi pour un crime puni de mort, sinon le capitaine (ou l'autre, à défaut). */
export function judgeFor(world: World, sentence: Sentence): Character | undefined {
  const get = (id: string | null) => {
    const c = id ? world.byId(id) : undefined;
    return c && c.alive && !c.isPlayer ? c : undefined;
  };
  const king = get(world.charges.roi), cap = get(world.charges.capitaine);
  return sentence === 'execution' ? king ?? cap : cap ?? king;
}

export interface Verdict {
  guilty: boolean;
  accusation: number;
  defense: number;
  allies: string[];
}

/** Pèse l'accusation (témoins, rumeurs) contre la défense (le juge, les proches de l'accusé). */
export function weighTrial(world: World, accused: Character, crimes: number[], judgeC: Character, sentence: Sentence = 'cachot'): Verdict {
  // Pour envoyer quelqu'un à la mort, il faut deux fois plus de certitude.
  const doubt = TUNING.doutRaisonnable * (sentence === 'execution' ? 2 : 1);
  let accusation = 0;
  for (const id of crimes) {
    const e = world.eventById(id);
    if (!e) continue;
    let score = 0;
    let heard = 0;
    for (const c of world.npcs) {
      if (!c.alive || c === accused) continue;
      const m = c.memory.find((x) => x.eventId === id);
      if (!m) continue;
      if (m.source === 'vu') { if (opinion(judgeC, c.id) > TUNING.trustThreshold) score += TUNING.temoinOculaire * (e.weight ?? 1); }
      else heard += confidenceOf(c, id); // une rumeur lointaine pèse moins qu'un récit de première main
    }
    score += Math.min(TUNING.rumeurMax, heard * TUNING.rumeurParPersonne);
    accusation = Math.max(accusation, score);
  }
  // Ce que chacun pensait de l'accusé, sans compter l'accusation elle-même (sinon elle compterait deux fois) :
  // on garde le meilleur entre l'opinion de départ et l'opinion actuelle.
  // (et au moins 0 : on ne condamne pas quelqu'un parce qu'on le connaît mal)
  const regard = (c: Character) => Math.max(opinion(c, accused.id), c.opinionBase[accused.id] ?? 0, 0);
  const allies = world.npcs
    .filter((c) => c.alive && c !== accused && c !== judgeC && regard(c) > TUNING.closeThreshold)
    .sort((a, b) => regard(b) - regard(a))
    .slice(0, TUNING.temoinsDefenseMax);
  const defense = regard(judgeC) + allies.length * TUNING.temoinDefense;
  return { guilty: accusation > defense + doubt, accusation, defense, allies: allies.map((a) => a.id) };
}

/** Le procès, le matin venu. */
export function runTrial(world: World, accused: Character): void {
  const w = world.trials[accused.id];
  delete world.trials[accused.id];
  accused.jailedUntil = undefined;
  if (!w) return;
  world.judged.push(...w.crimes);
  const judgeC = judgeFor(world, w.sentence);
  const name = accused.isPlayer ? 'l\'étranger' : accused.name;
  const v = judgeC ? weighTrial(world, accused, w.crimes, judgeC, w.sentence) : undefined;

  if (judgeC && v && v.guilty) {
    kingsMurderSolved(world, accused, w.crimes);
    if (!accused.isPlayer) world.say(`Procès de ${name} : coupable (${w.sentence === 'execution' ? 'la mort' : w.sentence === 'cachot' ? 'le cachot' : 'une amende'}).`);
    if (w.sentence === 'execution') {
      execute(world, accused, judgeC);
      return;
    }
    // Cachot : la nuit passée en cellule tient lieu de peine, et la moitié de son or est saisie.
    const seized = seizeGold(world, accused);
    if (accused.isPlayer) world.say(`Le juge ${judgeC.name} te déclare coupable. La nuit au cachot tiendra lieu de peine${seized ? `, et ${seized} pièces d'or sont saisies` : ''}.`);
    return;
  }

  // Acquitté.
  const e = world.addFact({ actor: accused.id, verb: 'acquitte', target: judgeC?.id, crime: null, pos: accused.pos });
  if (judgeC) for (const c of audience(world, judgeC)) learn(world, c, e, 'vu');
  if (accused.isPlayer) world.say(`Le juge te déclare innocent${v && v.allies.length ? ' : des gens ont témoigné en ta faveur' : ''}. Tu es libre.`);
  // Un procès est public : le crieur l'annonce à tout le village.
  else world.say(`Procès de ${name} : innocent${v && v.allies.length ? `, ${v.allies.length} personne(s) ont témoigné pour lui` : ''}.`);
  if (judgeC) exposeLies(world, w.crimes, judgeC, accused);
}

/**
 * Un innocent acquitté : les accusations mensongères sont démasquées.
 * Ceux qui tenaient la rumeur du joueur cessent de lui faire confiance ; si le juge remonte la chaîne
 * jusqu'au joueur, c'est un faux témoignage.
 */
function exposeLies(world: World, crimes: number[], judgeC: Character, accused: Character): void {
  const p = world.player;
  for (const id of crimes) {
    const e = world.eventById(id);
    if (!e?.lie) continue;
    for (const c of world.npcs) {
      const m = c.memory.find((x) => x.eventId === id);
      if (m?.from === p.id) changeOpinion(c, p.id, TUNING.menteurDemasque);
    }
    changeOpinion(accused, p.id, TUNING.menteurDemasque * 2);
    if (traceToPlayer(world, judgeC, id)) {
      const lie = world.addFact({ actor: p.id, verb: 'ment', target: accused.id, crime: 'faux-temoignage', pos: judgeC.pos });
      learn(world, judgeC, lie, 'vu');
      for (const c of audience(world, judgeC)) learn(world, c, lie, 'vu');
      judge(world, judgeC, true);
    }
  }
}

/** Remonte « de qui tu le tiens ? » depuis le juge : la rumeur mène-t-elle au joueur ? */
export function traceToPlayer(world: World, from: Character, eventId: number): boolean {
  const seen = new Set<string>();
  let c: Character | undefined = from;
  while (c && !seen.has(c.id)) {
    seen.add(c.id);
    const m = c.memory.find((x) => x.eventId === eventId);
    if (!m || !m.from) return false;
    if (m.from === world.player.id) return true;
    c = world.byId(m.from);
  }
  return false;
}

/** Libère les prisonniers dont la peine est finie (et juge ceux qui attendaient leur procès). */
export function releasePrisoners(world: World): void {
  for (const c of world.characters) {
    if (c.jailedUntil !== undefined && world.clock.t >= c.jailedUntil) {
      if (world.trials[c.id]) {
        runTrial(world, c);
        if (!c.alive) continue;
      }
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

/**
 * Chaque seconde : deux gardes qui se voient se passent les avis de recherche en cours.
 * (Ils se croisent à la porte, à la relève de 7 h et 19 h, sur la ronde, à la réunion du jour 4.)
 */
export function guardsShareOrders(world: World): void {
  const guards = world.npcs.filter((g) => g.alive && g.cls === 'garde' && !g.offmap && !isAsleep(g));
  const orders = Object.values(world.wanted).map((w) => w.eventId);
  if (orders.length === 0) return;
  for (const a of guards) {
    for (const id of orders) {
      if (!knows(a, id)) continue;
      for (const b of guards) {
        if (b === a || knows(b, id) || distance(a.pos, b.pos) > 8 || !canSee(world.map, b, a.pos, world.clock.hour)) continue;
        learn(world, b, world.eventById(id)!, 'entendu', a.id);
      }
    }
  }
}

// ─── Réactions quand quelqu'un apprend un fait (abonnements, voir bus.ts) ────

// Un garde qui tient à la fois un indice et une accusation contre la même personne (même crime, même victime)
// a de quoi l'arrêter : un indice corrobore un témoignage.
onLearn('indice-corrobore', 20, (world, c, e) => {
  const guilty = culprit(e);
  if (guilty && c.cls === 'garde' && corroborated(world, c, guilty)) judge(world, c, true, guilty);
});

// Le capitaine (ou le roi) juge les crimes graves dès qu'il les apprend (les petits délits attendent la réunion du jour 4).
onLearn('jugement-grave', 40, (world, c, e) => {
  if (isGrave(e) && (world.charges.capitaine === c.id || world.charges.roi === c.id)) judge(world, c, false);
});
