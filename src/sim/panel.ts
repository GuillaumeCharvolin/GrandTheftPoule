// Le panneau de discussion : « Qu'est-ce qui se passe en ce moment ? »
// Pour n'importe quel personnage, trois blocs :
//   - ce qu'on dit : les faits qu'il croit, avec sa certitude et sa source ;
//   - ce qu'il pense des gens : son avis (en mots) sur ceux qui comptent, et la raison principale ;
//   - ce qui lui trotte dans la tête : une phrase propre à son rôle (src/data/thoughts.ts), qui dévoile une mécanique.
// Il s'ouvre par paliers : plus il t'apprécie, plus il en dit (au moins 2 informations). Voir docs/panneaux-discussion.md.

import type { Character } from './character';
import type { WorldEvent } from './actions';
import type { World } from './world';
import { culprit, interest, isGoodDeed } from './facts';
import { confidenceOf, describeFact, keepsQuiet, knowsDeath, obsolete } from './memory';
import { opinion } from './social';
import { chargesOf, realRank } from './charges';
import { askVote, candidates } from './throne';
import { fallsBeforeRecruit, nextRecruit, nomineeFor } from './missions';
import { reasonsToLike } from './reasons';
import { customs } from './talk';
import { isFem, linkOf, START_CHARGES } from '../data/villagers';
import { NO_RECRUIT, THOUGHTS_BY_CHARGE, THOUGHTS_BY_CLASS, THOUGHTS_BY_ID } from '../data/thoughts';

export interface PanelLine {
  text: string;
  /** La certitude (« je l'ai vu ») ou la raison (« tu as travaillé avec moi »). */
  note?: string;
  /** De qui parle la ligne (pour le carnet du joueur). */
  about?: string[];
  /** Le fait dont parle la ligne (pour le carnet : les crimes dont le joueur a entendu parler). */
  eventId?: number;
}

export interface Panel {
  facts: PanelLine[];
  people: PanelLine[];
  thought?: string;
  /** Ce qu'il dit quand il ne veut pas en dire plus. */
  reserved?: string;
}

/** Les paliers : selon son avis sur toi, combien il en dit. */
const TIERS = [
  { min: 40, facts: 5, people: 5, thought: true, reasons: true },
  { min: 15, facts: 4, people: 4, thought: true, reasons: true },
  { min: -15, facts: 2, people: 2, thought: false, reasons: false },
  { min: -Infinity, facts: 1, people: 1, thought: false, reasons: false },
];

/** `paid` : le joueur l'a payé pour qu'il dise tout (le palier le plus haut, pour cette fois). */
export function panelFor(world: World, npc: Character, paid = false): Panel {
  const p = world.player;
  const tier = paid ? TIERS[0] : TIERS.find((t) => opinion(npc, p.id) >= t.min)!;

  // ─── Ce qu'on dit ───
  const known = npc.memory
    .map((m) => ({ m, e: world.eventById(m.eventId) }))
    .filter((x): x is { m: typeof x.m; e: WorldEvent } =>
      !!x.e && interest(x.e) > 0 && !keepsQuiet(npc, x.e) && !obsolete(world, x.e))
    .sort((a, b) => interest(b.e) * confidenceOf(npc, b.e.id) - interest(a.e) * confidenceOf(npc, a.e.id) || b.e.t - a.e.t);
  // Une même phrase ne se dit qu'une fois (deux faits semblables, par exemple deux semaines sans paie).
  const facts: PanelLine[] = [];
  const shown: WorldEvent[] = [];
  for (const { m, e } of known) {
    if (facts.length >= tier.facts) break;
    const text = describeFact(world, e, npc.id, p.id);
    if (facts.some((f) => f.text === text)) continue;
    facts.push({ text, note: certainty(world, npc, e, m.source, m.from), about: [e.actor, e.target].filter((x): x is string => !!x), eventId: e.id });
    shown.push(e);
  }
  // Il reste de la place : la coutume du jour et du lendemain (ce que tout le monde sait).
  for (const c of customs(world)) if (facts.length < tier.facts && tier.min > -Infinity) facts.push({ text: c, note: 'la coutume' });

  // ─── Ce que je pense des gens ───
  const ids = peopleFor(world, npc, shown);
  let nPeople = tier.people;
  if (facts.length + nPeople < 2) nPeople = 2 - facts.length; // au moins 2 informations
  const people: PanelLine[] = ids.slice(0, nPeople).map((id) => {
    const x = world.byId(id)!;
    const op = opinion(npc, id);
    const name = x.isPlayer ? 'Toi' : world.charges.roi === id ? `Le roi ${x.name}` : x.name;
    let note = tier.reasons ? reasonFor(world, npc, x) : undefined;
    // L'estime retombe si on ne l'entretient pas : il le fait sentir.
    if (x.isPlayer) {
      const key = `pic:${p.id}`;
      const peak = Math.max(npc.received[key] ?? op, op);
      npc.received[key] = peak;
      if (peak - op >= 10 && op < 40) note = note ? `${note}… mais on ne te voit plus beaucoup` : 'on ne te voit plus beaucoup';
    }
    return { text: `${name} : ${opinionWord(op, x.isPlayer, isFem(id))}`, note, about: [id] };
  });

  return {
    facts,
    people,
    thought: tier.thought ? thoughtOf(world, npc) : undefined,
    reserved: paid ? undefined : tier.min === -Infinity
      ? 'Je ne parle pas de ça avec toi. Prouve-moi d\'abord que tu es quelqu\'un de bien.'
      : tier.min === -15
        ? 'Je ne te connais pas assez pour te dire ce qui me trotte dans la tête. Aide-moi, ou fais-moi un cadeau, et je t\'en dirai plus.'
        : tier.min === 15 ? 'Si tu deviens un véritable ami, je te dirai tout ce que je sais.' : undefined,
  };
}

/** « je l'ai vu », « Aude me l'a dit », « il paraît ». */
function certainty(world: World, npc: Character, e: WorldEvent, source: 'vu' | 'entendu', from?: string): string | undefined {
  if (e.actor === npc.id && source === 'vu') return undefined; // ce qu'il dit de lui-même
  if (source === 'vu') return 'je l\'ai vu';
  if (confidenceOf(npc, e.id) >= 0.6 && from) {
    if (from === world.player.id) return 'tu me l\'as dit';
    const f = world.byId(from);
    if (f) return `${f.name} me l'a dit`;
  }
  return 'il paraît';
}

/** Ceux dont il parle : le roi, toi, ceux de son rôle, ceux qu'il aime ou déteste le plus, ceux des faits racontés. */
function peopleFor(world: World, npc: Character, facts: WorldEvent[]): string[] {
  const out: string[] = [];
  const add = (id: string | null | undefined) => {
    if (!id || id === npc.id || out.includes(id) || id === 'couronne') return;
    const x = world.byId(id);
    if (!x || x.id.startsWith('ancien-') || (!x.alive && knowsDeath(world, npc, id))) return;
    out.push(id);
  };
  add(world.charges.roi);
  add(world.player.id);
  const rank = realRank(npc, world.charges);
  if (npc.cls === 'courtisan') {
    for (const c of candidates(world)) if (!c.isPlayer) add(c.id);
  } else if (npc.cls === 'garde') {
    add(world.charges.capitaine);
  } else if (rank === 'paysan' || rank === 'artisan') {
    add(world.charges.collecteur);
  }
  // Ceux dont parlent les nouvelles qu'il raconte, puis ceux qu'il aime ou déteste le plus.
  for (const e of facts) add(culprit(e));
  const strong = world.npcs.filter((c) => c !== npc && Math.abs(opinion(npc, c.id)) >= 30)
    .sort((a, b) => Math.abs(opinion(npc, b.id)) - Math.abs(opinion(npc, a.id)));
  for (const c of strong.slice(0, 2)) add(c.id);
  return out;
}

/** L'avis en mots (le même barème pour tous). */
export function opinionWord(op: number, you: boolean, fem: boolean): string {
  const le = you ? 'te' : fem ? 'la' : 'le';
  const l = you ? 't\'' : 'l\'';
  const lui = you ? 'toi' : fem ? 'elle' : 'lui';
  if (op >= 70) return `je donnerais ma vie pour ${lui}`;
  if (op >= 40) return `je ${l}apprécie beaucoup`;
  if (op >= 15) return 'plutôt bien';
  if (op > -15) return you ? 'je ne te connais pas vraiment' : 'je n\'en pense rien';
  if (op > -40) return you ? 'je me méfie de toi' : 'je m\'en méfie';
  if (op > -70) return `je ne ${le} supporte pas`;
  return `je ${le} hais`;
}

/** La raison principale de son avis sur `x`, s'il en a une. */
export function reasonFor(world: World, npc: Character, x: Character): string | undefined {
  const op = opinion(npc, x.id);
  const facts = npc.memory.map((m) => world.eventById(m.eventId)).filter((e): e is WorldEvent => !!e);
  if (op >= 15) {
    if (world.charges.roi === x.id && !linkOf(npc.id, x.id)) return 'c\'est notre roi';
    const generic = new Set(['faute de mieux', 'je l\'apprécie', 'je t\'apprécie']);
    const r = reasonsToLike(world, npc, x).find((s) => !generic.has(s));
    if (r) return r;
    if (world.charges.roi === x.id) return 'c\'est notre roi';
    const deed = facts.filter((e) => isGoodDeed(e) && e.actor === x.id).at(-1);
    if (deed) return describeFact(world, deed, npc.id, world.player.id);
    return undefined;
  }
  if (op <= -15) {
    const crime = facts.filter((e) => culprit(e) === x.id).sort((a, b) => interest(b) - interest(a))[0];
    if (crime) return describeFact(world, crime, npc.id, world.player.id);
    if (linkOf(npc.id, x.id) === 'rival') return isFem(x.id) ? 'c\'est ma rivale' : 'c\'est mon rival';
    if (npc.cls === 'garde' && x.cls === 'sans-metier') return x.isPlayer ? 'tu es un étranger, et je me méfie des étrangers' : 'un étranger';
  }
  return undefined;
}

/** « Ce qui me trotte dans la tête » : sa phrase, avec les noms du moment. */
export function thoughtOf(world: World, npc: Character): string {
  const mine = chargesOf(world.charges, npc.id);
  const original = (Object.entries(START_CHARGES) as [string, string | null][]).filter(([, id]) => id === npc.id).map(([ch]) => ch);
  // Une charge reçue en cours de partie (nouveau roi, nouveau capitaine…) l'emporte sur sa phrase d'origine.
  const newCharge = mine.find((ch) => !original.includes(ch) && THOUGHTS_BY_CHARGE[ch]);
  const raw = (newCharge && THOUGHTS_BY_CHARGE[newCharge]) ?? THOUGHTS_BY_ID[npc.id] ?? THOUGHTS_BY_CLASS[npc.cls] ?? '';
  const name = (id: string | null | undefined) => (id ? world.byId(id)?.name : undefined) ?? 'personne';
  const heir = world.royalBlood.find((id) => id !== world.charges.roi && world.byId(id)?.alive);
  const recruit = nextRecruit(world);
  const n = fallsBeforeRecruit(world);
  // Ce qu'il ferait, lui : pour qui il voterait (un noble), qui il nommerait (le roi).
  let plans = '';
  if (npc.cls === 'courtisan' && world.charges.roi !== npc.id) plans = ` ${askVote(world, npc).text}`;
  if (world.charges.roi === npc.id) {
    const who = (slot: 'capitaine' | 'collecteur' | 'noble') => {
      const x = nomineeFor(world, npc, slot);
      return x ? x.name : 'personne';
    };
    plans = ` Si un noble tombait, je ferais noble ${who('noble')}, le garde en qui j'ai le plus confiance. Si une charge se libérait, je nommerais ${who('capitaine')} capitaine et ${who('collecteur')} collecteur.`;
  }
  const fall = n === 1 ? 'si l\'un de nous tombait' : `si ${['', '', 'deux', 'trois', 'quatre'][n] ?? n} d'entre nous tombaient`;
  return (raw + plans)
    .replace('{si-tombe}', fall)
    .replace('{Si-tombe}', fall.charAt(0).toUpperCase() + fall.slice(1))
    .replace('{recrue}', recruit ? recruit.name : NO_RECRUIT)
    .replace('{heritiere}', heir ? name(heir) : 'Personne')
    .replace('{roi}', name(world.charges.roi))
    .replace('{capitaine}', name(world.charges.capitaine));
}
