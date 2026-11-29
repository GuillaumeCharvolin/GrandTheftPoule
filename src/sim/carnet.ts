// Le carnet du joueur (touche Tab) : tout ce qu'il SAIT, et rien de plus.
// - les gens rencontrés : rôle, équipe (public), où et quand on les a vus (ses propres yeux),
//   le palier de la relation (on sent comment les gens nous traitent) ;
// - ce qu'on lui a raconté (les panneaux « Qu'est-ce qui se passe ? »), avec la source et le moment ;
// - les secrets du village : les mécaniques clés, grisées tant qu'on ne les a pas apprises, avec l'endroit où les apprendre ;
// - en ce moment : ce qui le concerne (recherché, sa rumeur, la cour, les charges, la coutume du jour).
// Le carnet se remplit en jouant (world.notebook, sauvegardé avec le monde).

import type { Character } from './character';
import { CLASS_LABEL, distance } from './character';
import type { World } from './world';
import type { Vec } from './map';
import { CHARGE_LABEL, chargesOf } from './charges';
import { opinion } from './social';
import { lineOfSight } from './perception';
import { inBuilding } from './buildings';
import { customs, rumorStatus } from './talk';
import type { Panel } from './panel';
import { PLACES } from '../data/places';
import { TEAMS, isFem } from '../data/villagers';
import { TUNING } from '../data/tuning';
import { coupObstacle, knowsKingIsBroke, peopleSupport, voteScore, voters } from './throne';
import { realRank } from './charges';
import { kindOf, victimOf } from './facts';
import { COURONNE, ITEM_INFO, type ItemKind } from './items';

/** Ce que le joueur a noté. */
export interface Notebook {
  /** Ceux à qui il a parlé (moment de la première rencontre). */
  met: Record<string, number>;
  /** Où et quand il a vu chacun pour la dernière fois. */
  seen: Record<string, { t: number; where: string }>;
  /** Ce qu'on lui a raconté. */
  said: Said[];
  /** Les secrets appris : qui le lui a dit, et quand. */
  secrets: Record<string, { from: string; t: number }>;
  /** Ce qui leur trotte dans la tête (appris au palier Ami). */
  thoughts: Record<string, string>;
  /** Les hauts faits accomplis (moment). */
  feats?: Record<string, number>;
  /** Le dernier fait examiné pour les hauts faits. */
  featsScan?: number;
}

export interface Said {
  text: string;
  /** Qui l'a dit. */
  from: string;
  t: number;
  /** De qui ça parle. */
  about: string[];
  kind: 'fait' | 'avis';
  /** Le fait raconté (pour retrouver les crimes dont on a entendu parler). */
  eventId?: number;
}

export function emptyNotebook(): Notebook {
  return { met: {}, seen: {}, said: [], secrets: {}, thoughts: {} };
}

// ─── Les paliers de la relation ─────────────────────────────────────────────

/** Les paliers, nommés : les mêmes seuils que le panneau de discussion et les règles (croire, parler, défendre). */
export const PALIERS = [
  { min: 40, name: 'Proche', does: 'te dit tout ce qu\'il sait, et te défendrait à un procès' },
  { min: 15, name: 'Ami', does: 'te confie ce qui lui trotte dans la tête' },
  { min: -15, name: 'Connaissance', does: 'te raconte quelques nouvelles' },
  { min: TUNING.trustThreshold, name: 'Méfiant', does: 'ne te dit presque rien' },
  { min: TUNING.refuseToTalk, name: 'Hostile', does: 'ne croit plus rien de ce que tu dis' },
  { min: -Infinity, name: 'Ennemi', does: 'refuse de te parler' },
] as const;

export type PalierName = (typeof PALIERS)[number]['name'];

export function palierOf(op: number): (typeof PALIERS)[number] {
  return PALIERS.find((p) => op >= p.min)!;
}

/** Le palier au-dessus (ce qu'on gagnerait à monter). */
export function nextPalier(op: number): (typeof PALIERS)[number] | undefined {
  const i = PALIERS.findIndex((p) => op >= p.min);
  return i > 0 ? PALIERS[i - 1] : undefined;
}

// ─── Où, quand ──────────────────────────────────────────────────────────────

/** Le nom du lieu où se trouve ce point (« la taverne », « près de la ferme de Josse », « dans la campagne »). */
export function placeName(world: World, pos: Vec): string {
  const b = world.buildingAt(pos);
  let best: { name: string; d: number } | undefined;
  for (const place of Object.values(PLACES)) {
    for (const s of place.spots) {
      const c = { x: s.x + 0.5, y: s.y + 0.5 };
      // Dans un bâtiment : le lieu dont un emplacement est dans ce bâtiment.
      if (b && !inBuilding(b, c)) continue;
      const d = distance(c, pos);
      if (!best || d < best.d) best = { name: place.name, d };
    }
  }
  if (b && best) return best.name;
  if (best && best.d < 6) return nearPhrase(best.name);
  return 'dans la campagne';
}

/** « près de la ferme », « près du trône », « près des champs ». */
export function nearPhrase(name: string): string {
  if (name.startsWith('le ')) return `près du ${name.slice(3)}`;
  if (name.startsWith('les ')) return `près des ${name.slice(4)}`;
  if (name.startsWith('devant ')) return name;
  return `près de ${name}`;
}

/** « à l'instant », « aujourd'hui vers 14 h », « hier vers 20 h », « jour 2 ». */
export function whenLabel(world: World, t: number): string {
  const day = Math.floor(t / 600) + 1;
  const hour = Math.floor(((t % 600) / 600) * 24);
  if (world.clock.t - t < 25) return 'à l\'instant';
  if (day === world.clock.day) return `aujourd'hui vers ${hour} h`;
  if (day === world.clock.day - 1) return `hier vers ${hour} h`;
  return `jour ${day}, vers ${hour} h`;
}

// ─── Remplir le carnet ──────────────────────────────────────────────────────

/** Chaque seconde : ceux que le joueur voit (assez près, sans mur entre eux) sont notés « vus ici, à cette heure ». */
export function noteSeen(world: World): void {
  const p = world.player;
  if (!p.alive || p.offmap) return;
  const range = world.clock.hour >= 22 || world.clock.hour < 5 ? 4 : 9;
  for (const c of world.npcs) {
    if (!c.alive || c.offmap || distance(c.pos, p.pos) > range || !lineOfSight(world.map, p.pos, c.pos)) continue;
    world.notebook.seen[c.id] = { t: world.clock.t, where: placeName(world, c.pos) };
  }
}

/** On parle à quelqu'un : on l'a rencontré. */
export function noteMet(world: World, npc: Character): void {
  if (world.notebook.met[npc.id] === undefined) world.notebook.met[npc.id] = world.clock.t;
}

const SAID_MAX = 80;

/** Ce que le joueur a lu dans un panneau « Qu'est-ce qui se passe ? ». */
export function notePanel(world: World, npc: Character, panel: Panel): void {
  const nb = world.notebook;
  const add = (text: string, about: string[], kind: Said['kind'], eventId?: number) => {
    if (nb.said.some((s) => s.text === text && s.from === npc.id)) return;
    nb.said.push({ text, from: npc.id, t: world.clock.t, about, kind, eventId });
  };
  for (const f of panel.facts) if (f.note !== 'la coutume') add(f.text, f.about ?? [], 'fait', f.eventId);
  // Ses avis sur les autres (son avis sur toi, c'est le palier).
  for (const l of panel.people) if (!(l.about ?? []).includes(world.player.id)) add(l.text, l.about ?? [], 'avis');
  if (panel.thought) {
    nb.thoughts[npc.id] = panel.thought;
    noteText(world, npc, panel.thought);
  }
  for (const f of panel.facts) noteText(world, npc, f.text);
  if (nb.said.length > SAID_MAX) nb.said.splice(0, nb.said.length - SAID_MAX);
}

/** Tout ce que le joueur lit (réponses, panneaux) : débloque les secrets qui s'y trouvent. */
export function noteText(world: World, from: Character | 'coutume', text: string): void {
  const id = from === 'coutume' ? 'coutume' : from.id;
  for (const s of SECRETS) {
    if (!world.notebook.secrets[s.id] && s.match.test(text)) {
      world.notebook.secrets[s.id] = { from: id, t: world.clock.t };
      world.say(`Carnet (Tab) : nouveau secret — ${s.title}.`);
    }
  }
}

// ─── Les secrets du village ─────────────────────────────────────────────────

/** Les mécaniques clés : chacune s'apprend en parlant à quelqu'un. Grisées tant qu'on ne les a pas entendues. */
export const SECRETS: { id: string; title: string; text: string; match: RegExp; hint: string }[] = [
  { id: 'fete', title: 'Le soir de la fête', match: /sauf le roi/,
    text: 'Le soir de la fête (jour 5), tout le village est dehors… et le roi reste seul dans la grande salle.',
    hint: 'demande « Qu\'est-ce qui se passe ? » la veille de la fête, ou deviens l\'ami de Perrin' },
  { id: 'tresor', title: 'Le trésor', match: /trésor.{0,40}devant (le|mon) trône/,
    text: 'Le trésor du roi est dans la grande salle, devant le trône.',
    hint: 'deviens l\'ami d\'Ermengarde ou du roi' },
  { id: 'paie', title: 'La paie de la garde', match: /paie(nt)? ses gardes chaque matin|paie, chaque matin|chaque matin, avec le trésor/,
    text: 'Le trésor paie les gardes chaque matin. Deux matins sans paie, et la garde lâche le roi.',
    hint: 'demande son rôle à un paysan' },
  { id: 'vote', title: 'La succession', match: /qui voterions/,
    text: 'À la mort du roi, les nobles votent pour le suivant, le lendemain matin.',
    hint: 'demande son rôle à un noble' },
  { id: 'parrainage', title: 'Être candidat', match: /présenter à la cour|présenté à la cour/,
    text: 'Pour être candidat au trône, il faut se faire présenter à la cour par un noble (30 pièces).',
    hint: 'demande son rôle à un noble' },
  { id: 'justice', title: 'Les crimes et les peines', match: /Tuer, c'est la mort/,
    text: 'Voler : une amende. Frapper : le cachot. Tuer : la mort. Le roi est au-dessus des lois.',
    hint: 'demande « Quelle est la justice ici ? » à n\'importe qui' },
  { id: 'proces', title: 'Le procès', match: /deux preuves/,
    text: 'Deux preuves pour arrêter quelqu\'un (témoin, objet du crime sur lui, ou trois personnes qui le racontent). Au procès, chaque proche qui le défend efface une preuve.',
    hint: 'demande « Comment fonctionne un procès ? » au capitaine ou au roi' },
  { id: 'dos', title: 'Le coup dans le dos', match: /dans le dos/,
    text: 'Une dague dans le dos tue d\'un coup. Achever quelqu\'un à terre, c\'est un meurtre.',
    hint: 'deviens l\'ami d\'un garde' },
  { id: 'biere', title: 'La bière', match: /assomme/,
    text: 'Offerte à un homme, la bière l\'assomme un moment. Les femmes n\'y touchent pas.',
    hint: 'demande son rôle au tavernier' },
  { id: 'pain', title: 'Le pain', match: /s'arrête (un moment )?pour le manger/,
    text: 'Celui à qui on offre du pain se tourne vers nous et s\'arrête un moment pour le manger : on peut passer dans son dos.',
    hint: 'demande son rôle au tavernier, ou offre du pain à quelqu\'un' },
  { id: 'coup', title: 'Le coup d\'État', match: /la garde suivrait le capitaine/,
    text: 'Si le roi les déçoit, les gardes suivent le capitaine, et le capitaine suit l\'homme que ses gardes respectent.',
    hint: 'demande son rôle à un garde' },
  { id: 'peuple', title: 'Le peuple', match: /le peuple choisirait son roi/,
    text: 'Si le trésor du roi était vide, les paysans pourraient se soulever et choisir leur roi.',
    hint: 'demande son rôle à un paysan' },
];

export function secretsLearned(world: World): number {
  return SECRETS.filter((s) => world.notebook.secrets[s.id]).length;
}

// ─── Lire le carnet ─────────────────────────────────────────────────────────

/** Une ligne du carnet ; `locked` = grisée (pas encore débloquée), avec comment la débloquer. */
export interface CarnetLine {
  text: string;
  locked?: boolean;
}

const nameOf = (world: World, id: string) => (id === world.player.id ? 'toi' : id === 'coutume' ? 'la coutume' : world.byId(id)?.name ?? '?');

/** Les rôles au féminin. */
const FEM: Record<string, string> = {
  roi: 'reine', 'collecteur d\'impôt': 'collectrice d\'impôt', tavernier: 'tavernière', 'capitaine de la garde': 'capitaine de la garde',
  courtisan: 'noble', fermier: 'fermière', bûcheron: 'bûcheronne', saunier: 'saunière', marchand: 'marchande', garde: 'garde',
};

/** Son rôle, tel que tout le monde le connaît (la charge s'il en a une, sinon le métier), au féminin s'il le faut. */
export function roleLabel(world: World, c: Character): string {
  const ch = chargesOf(world.charges, c.id)[0];
  const base = ch ? CHARGE_LABEL[ch] : CLASS_LABEL[c.cls].toLowerCase();
  const label = base === 'courtisan' ? 'noble' : base;
  return isFem(c.id) ? FEM[base] ?? label : label;
}

/** « l'équipe de la couronne », « l'équipe des champs », « l'équipe du bois ». */
export function teamPhrase(name: string): string {
  if (name.startsWith('le ')) return `l'équipe du ${name.slice(3)}`;
  if (name.startsWith('les ')) return `l'équipe des ${name.slice(4)}`;
  return `l'équipe de ${name}`;
}

export function teamOf(id: string): { name: string; members: string[] } | undefined {
  return TEAMS.find((t) => t.members.includes(id));
}

export interface CarnetPerson {
  id: string;
  name: string;
  role: string;
  team?: string;
  met: boolean;
  palier?: string;
  seen?: string;
  dead: boolean;
}

/** La liste des gens : ceux qu'on a rencontrés d'abord, puis les autres (grisés). */
export function carnetPeople(world: World): CarnetPerson[] {
  const nb = world.notebook;
  const people = world.npcs.filter((c) => !c.id.startsWith('ancien-') && (c.alive || nb.met[c.id] !== undefined || nb.seen[c.id]))
    .map((c): CarnetPerson => {
      const met = nb.met[c.id] !== undefined;
      const s = nb.seen[c.id];
      return {
        id: c.id, name: c.name, role: roleLabel(world, c), team: teamOf(c.id)?.name, met,
        palier: met ? palierOf(opinion(c, world.player.id)).name : undefined,
        seen: s ? `${s.where}, ${whenLabel(world, s.t)}` : undefined,
        dead: !c.alive && knowsDead(world, c.id),
      };
    });
  return people.sort((a, b) => Number(b.met) - Number(a.met) || a.name.localeCompare(b.name));
}

/** Le joueur sait-il que cette personne est morte ? (il l'a vue morte, ou on le lui a dit) */
function knowsDead(world: World, id: string): boolean {
  return world.notebook.said.some((s) => s.about.includes(id) && /mort|tué|noy|exécut/.test(s.text)) ||
    world.messages.some((m) => m.text.includes(world.byId(id)?.name ?? '§') && /mort|tué|noy|exécut/.test(m.text));
}

/** La fiche d'une personne : ce qu'on sait d'elle, et ce qui reste à débloquer. */
export function personSheet(world: World, id: string): CarnetLine[] {
  const c = world.byId(id);
  if (!c) return [];
  const nb = world.notebook;
  const fem = isFem(id);
  const out: CarnetLine[] = [];
  const team = teamOf(id);
  out.push({ text: `${c.name} — ${roleLabel(world, c)}${team ? ` · ${teamPhrase(team.name)} (avec ${team.members.filter((m) => m !== id).map((m) => nameOf(world, m)).join(' et ')})` : ''}` });
  const s = nb.seen[id];
  out.push(s ? { text: `Vu${fem ? 'e' : ''} : ${s.where}, ${whenLabel(world, s.t)}.` } : { text: 'Jamais vu de tes yeux.', locked: true });
  // La relation.
  if (nb.met[id] === undefined) {
    out.push({ text: `Ce qu'${fem ? 'elle' : 'il'} pense de toi : à débloquer (parle-lui).`, locked: true });
  } else {
    const op = opinion(c, world.player.id);
    const p = palierOf(op);
    out.push({ text: `Avec toi : ${p.name} — ${fem ? 'elle' : 'il'} ${p.does}.` });
    const n = nextPalier(op);
    if (n) out.push({ text: `Palier suivant : ${n.name} — ${fem ? 'elle' : 'il'} ${n.does}. (aide-${fem ? 'la' : 'le'}, offre-lui quelque chose, travaille avec ${fem ? 'elle' : 'lui'})`, locked: true });
  }
  // Ce qui lui trotte dans la tête.
  out.push(nb.thoughts[id]
    ? { text: `Ce qui lui trotte dans la tête : « ${nb.thoughts[id]} »` }
    : { text: 'Ce qui lui trotte dans la tête : à débloquer (palier Ami, puis « Qu\'est-ce qui se passe ? »).', locked: true });
  // Ses avis sur les autres, et ce qu'on dit de lui.
  const his = nb.said.filter((x) => x.from === id && x.kind === 'avis');
  out.push({ text: '' }, { text: `Ce qu'${fem ? 'elle' : 'il'} pense des autres :` });
  if (his.length) for (const x of his.slice(-6)) out.push({ text: `  · ${x.text} (${whenLabel(world, x.t)})` });
  else out.push({ text: '  à débloquer : demande-lui « Qu\'est-ce qui se passe ? »', locked: true });
  const about = nb.said.filter((x) => x.from !== id && x.about.includes(id));
  out.push({ text: '' }, { text: `Ce qu'on t'a dit ${fem ? 'd\'elle' : 'de lui'} :` });
  if (about.length) for (const x of about.slice(-6)) out.push({ text: `  · ${nameOf(world, x.from)} : « ${x.text} » (${whenLabel(world, x.t)})` });
  else out.push({ text: '  rien pour l\'instant', locked: true });
  return out;
}

/** « Ce qu'on t'a dit » : les nouvelles, de la plus récente à la plus ancienne. */
export function heardLines(world: World): CarnetLine[] {
  const facts = world.notebook.said.filter((x) => x.kind === 'fait').slice().reverse();
  if (!facts.length) return [{ text: 'Rien encore. Demande « Qu\'est-ce qui se passe en ce moment ? » aux gens que tu croises.', locked: true }];
  return facts.slice(0, 16).map((x) => ({ text: `· ${x.text} — ${nameOf(world, x.from)}, ${whenLabel(world, x.t)}` }));
}

/** « Les secrets du village » : appris (avec la source) ou grisés (avec où les apprendre). */
export function secretLines(world: World): CarnetLine[] {
  return SECRETS.flatMap((s): CarnetLine[] => {
    const k = world.notebook.secrets[s.id];
    return k
      ? [{ text: `✓ ${s.title} : ${s.text}` }, { text: `    (appris de ${nameOf(world, k.from)}, ${whenLabel(world, k.t)})` }]
      : [{ text: `? ${s.title} — à débloquer : ${s.hint}.`, locked: true }];
  });
}

/** « En ce moment » : ce qui te concerne, et ce que tout le monde sait. */
export function nowLines(world: World): CarnetLine[] {
  const p = world.player;
  const out: CarnetLine[] = [];
  const w = world.wanted[p.id];
  out.push(w ? { text: `Recherché${w.reason ? ` pour ${w.reason}` : ''}.` } : { text: 'Personne ne te recherche.' });
  const r = rumorStatus(world);
  if (r) out.push({ text: `Ta rumeur : « ${r.text} » (${r.believers} ${r.believers > 1 ? 'y croient' : 'y croit'}).` });
  out.push({ text: `Ton or : ${p.gold} pièces.` });
  out.push(world.sponsor
    ? { text: `Présenté à la cour par ${nameOf(world, world.sponsor)} : tu es candidat au trône.` }
    : { text: 'Tu n\'es pas candidat au trône (il faut te faire présenter à la cour par un noble).', locked: !world.notebook.secrets.parrainage });
  out.push({ text: '' }, { text: 'Les charges (tout le monde le sait) :' });
  const ch = world.charges;
  const label = (id: string | null) => (id ? nameOf(world, id) : 'personne');
  out.push({ text: `  roi : ${label(ch.roi)} · capitaine : ${label(ch.capitaine)} · collecteur : ${label(ch.collecteur)} · tavernier : ${label(ch.tavernier)}` });
  out.push({ text: '' }, { text: 'La coutume :' });
  for (const c of customs(world)) {
    out.push({ text: `  ${c}` });
    noteText(world, 'coutume', c); // (ce qu'on lit ici, on le sait)
  }
  return out;
}

// ─── Les crimes dont le joueur a entendu parler (pour accuser quelqu'un) ─────

export interface KnownCrime {
  crime: 'vol' | 'agression' | 'meurtre';
  victim: string;
  item?: ItemKind;
  /** « La mort du roi Aldric », « Le vol d'une poule chez Josse ». */
  label: string;
}

/**
 * Les crimes que le joueur connaît : ceux qu'il a commis, et ceux qu'on lui a racontés (panneaux).
 * On ne peut accuser quelqu'un que d'un crime qui existe (v0.2 : plus de crimes inventés).
 */
export function knownCrimes(world: World): KnownCrime[] {
  const p = world.player;
  const heard = new Set(world.notebook.said.map((s) => s.eventId).filter((x): x is number => x !== undefined));
  const out: KnownCrime[] = [];
  const add = (c: Omit<KnownCrime, 'label'>) => {
    if (out.some((x) => x.crime === c.crime && x.victim === c.victim && (c.crime !== 'vol' || x.item === c.item))) return;
    out.push({ ...c, label: crimeLabel(world, c) });
  };
  for (const e of world.events) {
    if (e.lie) continue;
    const mine = e.actor === p.id && !!e.crime;
    if (!mine && !heard.has(e.id)) continue;
    const k = kindOf(e);
    const victim = victimOf(e);
    if (k === 'tresor-vole') add({ crime: 'vol', victim: COURONNE, item: 'or' });
    else if (!victim || victim === p.id) continue;
    else if (k === 'meurtre' || k === 'mort' || k === 'decouverte') add({ crime: 'meurtre', victim });
    else if (k === 'vol' || k === 'vol-constate') add({ crime: 'vol', victim, item: e.item ?? 'or' });
    else if (k === 'agression') add({ crime: 'agression', victim });
  }
  return out;
}

function crimeLabel(world: World, c: Omit<KnownCrime, 'label'>): string {
  const v = world.byId(c.victim);
  const name = c.victim === COURONNE ? 'le roi' : world.charges.roi === c.victim ? `le roi ${v?.name}` : v?.name ?? '?';
  if (c.crime === 'meurtre') return world.charges.roi === c.victim || world.deadKing === c.victim ? `La mort du roi ${v?.name}` : `La mort de ${name}`;
  if (c.crime === 'agression') return `L'agression de ${name}`;
  if (c.victim === COURONNE) return 'Le vol du trésor du roi';
  const what = !c.item || c.item === 'or' ? 'de l\'or' : c.item === 'pain' ? 'du pain' : `${ITEM_INFO[c.item].fem ? 'une' : 'un'} ${ITEM_INFO[c.item].label}`;
  return `Le vol ${what === 'de l\'or' ? 'd\'or' : what.startsWith('du') ? 'de pain' : `d'${what}`} chez ${name}`;
}

// ─── Les ambitions ──────────────────────────────────────────────────────────
// Riche, aimé, roi. Chaque chemin vers le trône se débloque quand on en a entendu parler (son secret) ;
// ensuite, l'avancée est exacte (un raccourci assumé : on sait combien de nobles voteraient pour toi).

export function ambitionLines(world: World): CarnetLine[] {
  const p = world.player;
  const nb = world.notebook;
  const out: CarnetLine[] = [];
  const alive = world.npcs.filter((c) => c.alive && !c.offmap);
  // Riche.
  out.push({ text: `RICHE : ${p.gold} pièces d'or${p.gold >= 100 ? ' — tu es riche !' : ' (100 pour être riche)'}` });
  // Aimé.
  const friends = alive.filter((c) => opinion(c, p.id) >= 15).length;
  const close = alive.filter((c) => opinion(c, p.id) >= 40).length;
  out.push({ text: `AIMÉ : ${friends} ami${friends > 1 ? 's' : ''} sur ${alive.length} habitants, dont ${close} proche${close > 1 ? 's' : ''}` });
  out.push({ text: '' }, { text: 'ROI : trois chemins' });
  if (world.charges.roi === p.id) {
    out.push({ text: '  Tu es roi !' });
    return out;
  }
  // 1. Le vote.
  if (nb.secrets.vote || nb.secrets.parrainage) {
    const vs = voters(world).filter((v) => v.id !== world.charges.roi);
    const forMe = vs.filter((v) => {
      const mine = voteScore(world, v, p);
      return vs.every((o) => o === v || voteScore(world, v, o) < mine);
    }).length;
    out.push({ text: `  Le vote, à la mort du roi : ${world.sponsor ? 'présenté à la cour ✓' : 'pas encore présenté à la cour (un noble, 30 pièces)'}` });
    out.push({ text: `    nobles qui voteraient pour toi : ${forMe} sur ${vs.length}${forMe * 2 > vs.length ? ' — tu serais élu' : ' (il en faut plus de la moitié)'}` });
    if (world.voteSuspicion) out.push({ text: '    le roi a été assassiné sans coupable condamné : la cour ne votera pas pour un étranger' });
  } else out.push({ text: '  ? Le vote — à débloquer : demande son rôle à un noble.', locked: true });
  // 2. Le coup d'État.
  if (nb.secrets.coup) {
    const cap = world.charges.capitaine ? world.byId(world.charges.capitaine) : undefined;
    const why = cap && cap.alive ? coupObstacle(world, cap) : 'il n\'y a pas de capitaine';
    out.push({ text: `  Le coup d'État (le capitaine${cap ? ` ${cap.name}` : ''}) : ${why ? `pas encore — « ${why} »` : 'la garde te suivrait ! Demande-le au capitaine.'}` });
  } else out.push({ text: '  ? Le coup d\'État — à débloquer : demande son rôle à un garde.', locked: true });
  // 3. Le peuple.
  if (nb.secrets.peuple) {
    const { total, support } = peopleSupport(world);
    const peasants = alive.filter((c) => realRank(c, world.charges) === 'paysan');
    const know = peasants.filter((c) => knowsKingIsBroke(world, c)).length;
    out.push({ text: `  Le peuple : ${support} paysan${support > 1 ? 's' : ''} sur ${total} te suivrai${support > 1 ? 'ent' : 't'} (il en faut plus de la moitié)` });
    out.push({ text: `    ${know} sur ${peasants.length} savent le trésor du roi vide (sinon, ils ont peur de la garde)` });
  } else out.push({ text: '  ? Le peuple — à débloquer : demande son rôle à un paysan.', locked: true });
  return out;
}

// ─── Les hauts faits ────────────────────────────────────────────────────────

export const FEATS: { id: string; title: string; hint: string }[] = [
  { id: 'ami', title: 'Un ami', hint: 'devenir l\'ami de quelqu\'un (aide-le, offre-lui quelque chose)' },
  { id: 'proches', title: 'Bien entouré', hint: 'avoir trois proches' },
  { id: 'riche', title: 'Riche', hint: 'avoir 100 pièces d\'or' },
  { id: 'tournee', title: 'Tournée générale', hint: 'payer une tournée à la taverne' },
  { id: 'vol-discret', title: 'Main légère', hint: 'voler quelque chose sans que personne ne te voie' },
  { id: 'glisser', title: 'Cadeau empoisonné', hint: 'glisser un objet dans la poche de quelqu\'un' },
  { id: 'biere', title: 'À la tienne, garde !', hint: 'assommer un garde avec une bière' },
  { id: 'tresor', title: 'Le trésor du roi', hint: 'piller le trésor' },
  { id: 'assassinat', title: 'Sans un bruit', hint: 'tuer quelqu\'un sans le moindre témoin' },
  { id: 'cachot', title: 'Une nuit au frais', hint: 'finir au cachot' },
  { id: 'innocent', title: 'Bouc émissaire', hint: 'faire condamner quelqu\'un pour un crime qu\'il n\'a pas commis' },
  { id: 'candidat', title: 'Candidat', hint: 'se faire présenter à la cour' },
  { id: 'secrets', title: 'Celui qui sait tout', hint: 'apprendre tous les secrets du village' },
  { id: 'roi', title: 'Le roi des Plaines', hint: 'monter sur le trône' },
];

/** Chaque seconde : les hauts faits nouvellement accomplis (d'après l'état du monde et le journal des faits). */
export function checkFeats(world: World): void {
  const nb = world.notebook;
  nb.feats ??= {};
  const p = world.player;
  const got = (id: string) => {
    if (nb.feats![id] !== undefined) return;
    nb.feats![id] = world.clock.t;
    const f = FEATS.find((x) => x.id === id);
    if (f) world.say(`Haut fait : ${f.title} ! (carnet, Tab)`);
  };
  const alive = world.npcs.filter((c) => c.alive);
  if (alive.some((c) => opinion(c, p.id) >= 15)) got('ami');
  if (alive.filter((c) => opinion(c, p.id) >= 40).length >= 3) got('proches');
  if (p.gold >= 100) got('riche');
  if (p.jailedUntil !== undefined) got('cachot');
  if (world.sponsor) got('candidat');
  if (world.charges.roi === p.id) got('roi');
  if (SECRETS.every((s) => nb.secrets[s.id])) got('secrets');
  // Les faits nouveaux depuis la dernière fois.
  const from = nb.featsScan ?? -1;
  for (const e of world.events) {
    if (e.id <= from) continue;
    if (e.actor === p.id) {
      if (e.verb === 'donne' && e.detail === 'une tournée') got('tournee');
      if (e.verb === 'donne' && e.item === 'biere' && world.byId(e.target ?? '')?.cls === 'garde') got('biere');
      if (e.verb === 'glisse') got('glisser');
      if (e.crime === 'vol' && !e.lie && e.witnesses.length === 0) got('vol-discret');
      if (e.crime === 'vol' && (e.itemOwner ?? e.target) === COURONNE) got('tresor');
      if (e.crime === 'meurtre' && !e.lie && e.witnesses.length === 0) got('assassinat');
    }
    // Un condamné qui n'avait commis aucun crime.
    if (e.verb === 'sanction' && e.actor !== p.id && e.detail !== 'arrete') {
      const guilty = world.events.some((x) => x.actor === e.actor && x.crime && !x.lie && x.crime !== 'bousculade' && x.verb !== 'preuve');
      if (!guilty) got('innocent');
    }
  }
  nb.featsScan = world.events.at(-1)?.id ?? from;
}

export function featLines(world: World): CarnetLine[] {
  const feats = world.notebook.feats ?? {};
  return FEATS.map((f) => feats[f.id] !== undefined
    ? { text: `★ ${f.title} — ${f.hint} (${whenLabel(world, feats[f.id])})` }
    : { text: `☆ ??? — ${f.hint}`, locked: true });
}
