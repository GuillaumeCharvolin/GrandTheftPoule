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
import { culprit, knows, learn } from './memory';
import { changeOpinion, opinion } from './social';
import { canSee, isAsleep } from './perception';
import { caseOf, dossier, reasonFor, sameCase, sentenceOf, type Case, type Dossier } from './dossier';
import { kingsMurderSolved } from './throne';
import { onLearn } from './bus';
import { releaseFrom, resetBrain } from './intentions';
import { COURONNE } from './items';
import { PLACES } from '../data/places';
import { TUNING } from '../data/tuning';
import type { World } from './world';

import type { Sentence } from './facts';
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
  /** Pourquoi (« le vol chez Josse (hier) : Aude l'a raconté à Thibaut ») : dit au joueur, dans le bandeau et à l'arrestation. */
  reason?: string;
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
export function declareWanted(world: World, culpritId: string, sentence: Sentence, crimes: number[], by: Character, trial = false, extra?: string): void {
  if (culpritId === world.charges.roi) return; // le roi est au-dessus des lois
  // Déjà au cachot en attendant son procès : ces faits rejoignent le procès (la peine la plus grave l'emporte).
  const pending = world.trials[culpritId];
  if (pending) {
    for (const id of crimes) if (!pending.crimes.includes(id)) pending.crimes.push(id);
    if (SEVERITY[sentence] > SEVERITY[pending.sentence]) pending.sentence = sentence;
    return;
  }
  const current = world.wanted[culpritId];
  // Les petits délits ne passent jamais en procès. Le procès dépend du crime LE PLUS GRAVE : un vol vu par un
  // garde ne dispense pas de procès un meurtre connu par des rumeurs (et inversement).
  const needsTrial = sentence !== 'amende' && trial;
  const judged = new Set(world.judged);
  const fresh = crimes.filter((id) => !judged.has(id) && !current?.crimes.includes(id));
  if (current && SEVERITY[current.sentence] >= SEVERITY[sentence]) {
    current.crimes.push(...fresh);
    // Même gravité, et cette fois vu de ses yeux par un garde : plus besoin de procès.
    if (SEVERITY[current.sentence] === SEVERITY[sentence] && !needsTrial) current.trial = false;
    return;
  }
  const e = world.addFact({ actor: culpritId, verb: 'recherche', crime: null, pos: by.pos, detail: sentence });
  const all = [...(current?.crimes ?? []), ...fresh];
  const base = reasonFor(world, fresh.length ? fresh : all, by) ?? current?.reason;
  const reason = extra && base ? `${base}, et ${extra}` : base ?? extra;
  world.wanted[culpritId] = { sentence, eventId: e.id, crimes: all, trial: needsTrial, reason };
  learn(world, by, e, 'vu');
  // Un avis de recherche passe aussitôt à toute la garde (un raccourci assumé : « la garde te recherche »
  // doit vouloir dire que n'importe quel garde peut t'arrêter).
  for (const g of world.npcs) {
    if (g.alive && g !== by && g.cls === 'garde') learn(world, g, e, 'entendu', by.id);
  }
  const c = world.byId(culpritId);
  if (c?.isPlayer) world.say(`La garde te recherche${reason ? ` pour ${reason}` : ''}. Tu risques ${SENTENCE_LABEL[sentence]}.`);
}

/**
 * Un garde (ou le capitaine, ou le roi) juge les affaires qu'il connaît, d'après leur DOSSIER (voir dossier.ts) :
 * vu de ses yeux par un garde → flagrant délit, sans procès ; sinon, 2 preuves → arrêté et jugé le lendemain.
 * (Un vol se règle d'une amende, sans procès.)
 */
export function judge(world: World, judgeC: Character, _petty = true, only?: string): void {
  const judged = new Set(world.judged);
  const cases: Case[] = [];
  for (const m of judgeC.memory) {
    const e = world.eventById(m.eventId);
    if (!e || judged.has(e.id)) continue;
    const c = caseOf(e);
    if (!c || c.culprit === judgeC.id || (only && c.culprit !== only)) continue;
    if (c.kind === 'meurtre' && c.victim === judgeC.id) continue; // on ne juge pas son propre meurtre
    // Le roi est au-dessus des lois : on ne l'arrête pas, on ne le juge pas. Mais on le pense, et ça se dit.
    if (c.culprit === world.charges.roi) {
      const k = 'roi-intouchable';
      if ((judgeC.brain.cooldowns[k] ?? -Infinity) < world.clock.t) {
        judgeC.brain.cooldowns[k] = world.clock.t + 120;
        judgeC.brain.say = { text: 'On n\'arrête pas le roi… mais il ne mérite plus notre respect.', icon: 'alerte', from: world.clock.t, until: world.clock.t + 5 };
      }
      continue;
    }
    if (!cases.some((x) => sameCase(x, c))) cases.push(c);
  }
  for (const c of cases) {
    const x = world.byId(c.culprit);
    if (!x || !x.alive) continue;
    const d = dossier(world, c, judgeC.id);
    const seenByGuard = d.facts.some((e) => e.verb !== 'preuve' && flagrant(world, e, judgeC));
    if (!seenByGuard && d.proofs < TUNING.preuvesArrestation) continue;
    declareWanted(world, c.culprit, sentenceOf(c.kind, c.victim), d.facts.map((e) => e.id), judgeC, !seenByGuard);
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
  // La peine retenue est celle du crime le plus grave que la garde connaît : arrêté pour des coups, mais
  // on sait qu'il a tué (le roi, devant la cour) ? C'est la mort. Vu par un garde : sans procès ; sinon, procès.
  for (const id of w.crimes) {
    const e = world.eventById(id);
    const c = e ? caseOf(e) : undefined;
    if (!e || !c || c.culprit !== x.id || e.verb === 'preuve' || c.kind === 'mensonge') continue;
    const s = sentenceOf(c.kind, c.victim);
    const seen = flagrant(world, e, guard);
    if (SEVERITY[s] > SEVERITY[w.sentence]) {
      w.sentence = s;
      w.trial = s !== 'amende' && !seen;
      w.reason = reasonFor(world, [id], guard) ?? w.reason;
    } else if (SEVERITY[s] === SEVERITY[w.sentence] && seen) {
      w.trial = false; // un crime de même gravité vu par un garde : pas besoin de procès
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
    if (x.isPlayer) world.say(`Les gardes te jettent au cachot${w.reason ? `, pour ${w.reason}` : ''}. Tu seras jugé demain matin.`);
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
    if (x.isPlayer) world.say(`Tu paies ${paid} pièces d'amende${w.reason ? `, pour ${w.reason}` : ''}. Te voilà quitte… pour cette fois.`);
    return;
  }

  // Cachot : jusqu'au prochain matin, 6 h, et la garde saisit la moitié de son or.
  const seized = seizeGold(world, x);
  // (arrêté avant 6 h : libéré le matin même ; sinon le lendemain. 600 s = une journée)
  const day = world.clock.hour < 6 ? world.clock.day - 1 : world.clock.day;
  const release = day * 600 + (6 / 24) * 600;
  jail(world, x, release);
  world.addFact({ actor: x.id, verb: 'sanction', target: guard.id, crime: null, pos: x.pos, detail: 'cachot' });
  // (pour le joueur, l'affichage fait un fondu au noir puis fait filer la nuit : voir WorldScene)
  if (x.isPlayer) world.say(`Les gardes te jettent au cachot${w.reason ? `, pour ${w.reason},` : ''}${seized ? ` et saisissent ${seized} pièces d'or` : ''}… Au matin, ta dette sera payée : la garde n'y reviendra plus.`);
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
  proofs: number;
  defenders: string[];
  dossier?: Dossier;
}

/** Le verdict : coupable si ses preuves sont plus nombreuses que ses défenseurs. */
export function weighTrial(world: World, accused: Character, crimes: number[], judgeC: Character): Verdict {
  // On juge l'affaire LA PLUS GRAVE (celle qui fixe la peine), pas la première de la liste.
  let c: Case | undefined;
  for (const id of crimes) {
    const e = world.eventById(id);
    const k = e ? caseOf(e) : undefined;
    if (!k || k.kind === 'mensonge' || k.culprit !== accused.id) continue;
    if (!c || SEVERITY[sentenceOf(k.kind, k.victim)] > SEVERITY[sentenceOf(c.kind, c.victim)]) c = k;
  }
  if (!c) return { guilty: false, proofs: 0, defenders: [] };
  const d = dossier(world, { ...c, culprit: accused.id }, judgeC.id);
  return { guilty: d.proofs > d.defenders.length, proofs: d.proofs, defenders: d.defenders, dossier: d };
}

/** Le procès, le matin venu. */
export function runTrial(world: World, accused: Character): void {
  const w = world.trials[accused.id];
  delete world.trials[accused.id];
  accused.jailedUntil = undefined;
  if (!w) return;
  const judgeC = judgeFor(world, w.sentence);
  const name = accused.isPlayer ? 'l\'étranger' : accused.name;
  const v = judgeC ? weighTrial(world, accused, w.crimes, judgeC) : undefined; // (compté avant de classer l'affaire)
  world.judged.push(...w.crimes);
  const counts = v ? `${v.proofs} preuve${v.proofs > 1 ? 's' : ''} contre ${v.defenders.length} défenseur${v.defenders.length > 1 ? 's' : ''}` : '';

  if (judgeC && v && v.guilty) {
    kingsMurderSolved(world, accused, w.crimes);
    if (!accused.isPlayer) world.say(`Procès de ${name} : coupable, ${counts} (${w.sentence === 'execution' ? 'la mort' : w.sentence === 'cachot' ? 'le cachot' : 'une amende'}).`);
    else world.say(`Ton procès : coupable, ${counts}.`);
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
  if (accused.isPlayer) world.say(`Le juge te déclare innocent (${counts}). Tu es libre.`);
  // Un procès est public : le crieur l'annonce à tout le village.
  else world.say(`Procès de ${name} : innocent, ${counts}.`);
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
    // Le juge remonte la rumeur (« de qui le tenez-vous ? ») : depuis lui, et depuis les gardes qui la connaissent.
    const askers = [judgeC, ...world.npcs.filter((g) => g.alive && g.cls === 'garde')];
    if (askers.some((a) => traceToPlayer(world, a, id))) {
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

// Un garde, le capitaine ou le roi qui apprend un fait accusant quelqu'un ouvre (ou complète) son dossier :
// à 2 preuves, il le fait rechercher.
onLearn('justice', 20, (world, c, e) => {
  const who = culprit(e);
  if (!who || (c.cls !== 'garde' && world.charges.roi !== c.id && world.charges.capitaine !== c.id)) return;
  judge(world, c, true, who);
});
