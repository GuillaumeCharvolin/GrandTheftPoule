// Les raisons : pourquoi un personnage apprécie quelqu'un, dites avec ses mots.
// Sert à tous les dialogues qui doivent expliquer un choix (« pour qui voterais-tu ? »…),
// pour que le joueur comprenne sur quoi il peut agir.

import type { Character } from './character';
import type { World } from './world';
import { opinion } from './social';
import { isFem, linkOf } from '../data/villagers';
import { TUNING } from '../data/tuning';

/** « ma fille », « mon époux »… : ce que `b` est pour `a`, d'après leurs liens. */
export function bondWord(a: Character, b: Character): string | undefined {
  const f = isFem(b.id);
  switch (linkOf(a.id, b.id)) {
    case 'epoux': return f ? 'mon épouse' : 'mon époux';
    case 'parent': return f ? 'ma fille' : 'mon fils';
    case 'enfant': return f ? 'ma mère' : 'mon père';
    case 'frere': return f ? 'ma sœur' : 'mon frère';
    case 'ami': return f ? 'mon amie' : 'mon ami';
    case 'oncle': return f ? 'ma nièce' : 'mon neveu';
    case 'neveu': return f ? 'ma tante' : 'mon oncle';
    case 'favori': return f ? 'ma favorite' : 'mon favori';
    default: return undefined;
  }
}

/** Le cercle où l'on se compare (« à la cour », « dans la garde », « au village »). */
function circle(c: Character): string {
  return c.cls === 'courtisan' ? 'à la cour' : c.cls === 'garde' ? 'dans la garde' : 'au village';
}

/** « a, b et c » */
export function joinFr(parts: string[]): string {
  if (parts.length <= 1) return parts[0] ?? '';
  return `${parts.slice(0, -1).join(', ')} et ${parts[parts.length - 1]}`;
}

/** Ce que le joueur a fait pour ce PNJ (cadeaux, travail), d'après le journal. */
function deedsFor(world: World, npc: Character): { gifts: number; help: number } {
  let gifts = 0, help = 0;
  for (const e of world.events) {
    if (e.actor !== world.player.id || e.target !== npc.id) continue;
    if (e.verb === 'donne') gifts++;
    else if (e.verb === 'aide') help++;
  }
  return { gifts, help };
}

/**
 * Pourquoi `a` apprécie `b` : une ou deux raisons, dans l'ordre où elles comptent pour lui.
 * Vu par `a`, qui parle au joueur (le joueur est « tu »).
 */
export function reasonsToLike(world: World, a: Character, b: Character): string[] {
  const out: string[] = [];
  const f = isFem(b.id);
  const you = b.isPlayer;
  const bond = bondWord(a, b);
  if (bond) out.push(`c'est ${bond}`);
  if (world.royalBlood.includes(b.id)) out.push(`${f ? 'elle' : 'il'} a le sang royal`);
  if (you) {
    const d = deedsFor(world, a);
    if (d.help) out.push('tu as travaillé à mes côtés');
    if (d.gifts) out.push(d.gifts > 2 ? 'tu m\'as déjà beaucoup donné' : 'tu as été généreux avec moi');
  }
  if (out.length < 2 && !you && a.cls === b.cls) {
    // Est-ce celui (celle) qu'il préfère dans son cercle ?
    const peers = world.characters.filter((c) => c.alive && c !== a && c.cls === b.cls && !c.isPlayer);
    const best = peers.sort((x, y) => opinion(a, y.id) - opinion(a, x.id))[0];
    if (best === b && opinion(a, b.id) > 0) out.push(`c'est ${f ? 'celle' : 'celui'} que j'estime le plus ${circle(b)}`);
  }
  if (out.length === 0) {
    out.push(opinion(a, b.id) > TUNING.closeThreshold ? (you ? 'je t\'apprécie' : 'je l\'apprécie') : 'faute de mieux');
  }
  return out.slice(0, 2);
}
