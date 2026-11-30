// La chaise musicale (v0.2) : qui remplace qui.
//
// Trois rôles, du haut vers le bas : NOBLES > GARDES > PAYSANS (le roi est au-dessus, choisi par le vote).
// - Quand quelqu'un quitte un rôle (mort, promotion), on le remplace par quelqu'un du rôle JUSTE EN DESSOUS,
//   ce qui libère une place plus bas, et ainsi de suite jusqu'aux paysans (qui ne sont pas remplacés).
// - Un GRADE (capitaine, collecteur, tavernier) est donné à quelqu'un du MÊME rôle.
// - Celui qui nomme choisit le meilleur score : son avis sur le candidat, +20 pour l'enfant de l'ancien titulaire,
//   +10 pour son conjoint.
// - Il n'agit que lorsqu'il SAIT que la place est libre (mort connue, disparition, promotion).

import type { Character } from './character';
import type { ChargeId } from './charges';
import type { World } from './world';
import { opinion } from './social';
import { knowsDeath, knowsMissing } from './memory';
import { linkOf } from '../data/villagers';
import { TUNING } from '../data/tuning';

export type Role = 'noble' | 'garde' | 'paysan';
export type Grade = Exclude<ChargeId, 'roi'>;
/** Une place à pourvoir : un rôle (noble, garde) ou un grade. */
export type Slot = 'noble' | 'garde' | Grade;

export interface Vacancy {
  slot: Slot;
  /** Celui qui a quitté la place (pour le +20 enfant / +10 conjoint, et pour savoir si le nommeur le sait). */
  previous: string;
  /** Il l'a quittée par promotion (tout le monde le sait aussitôt), et non par la mort. */
  promoted?: boolean;
}

/** Le grade : dans quel rôle on le choisit, et qui le donne. */
export const GRADES: Record<Grade, { role: Role; by: 'roi' | 'capitaine' }> = {
  capitaine: { role: 'garde', by: 'roi' },
  collecteur: { role: 'noble', by: 'roi' },
  tavernier: { role: 'paysan', by: 'capitaine' },
};

/** Le rôle d'un personnage (le roi n'en a pas : il est au-dessus). */
export function roleOf(world: World, c: Character): Role | undefined {
  if (world.charges.roi === c.id || c.isPlayer) return undefined;
  if (c.cls === 'courtisan') return 'noble';
  if (c.cls === 'garde') return 'garde';
  if (c.cls === 'fermier' || c.cls === 'bucheron' || c.cls === 'saunier') return 'paysan';
  return undefined;
}

/** Le rôle où l'on va chercher un remplaçant. */
const BELOW: Record<'noble' | 'garde', Role> = { noble: 'garde', garde: 'paysan' };

/** Qui pourvoit cette place (avec la règle de remplacement : pas de capitaine → le roi). */
export function nominatorFor(world: World, slot: Slot): Character | undefined {
  const by = slot === 'noble' ? 'roi' : slot === 'garde' ? 'capitaine' : GRADES[slot].by;
  const get = (ch: ChargeId) => {
    const id = world.charges[ch];
    const x = id ? world.byId(id) : undefined;
    return x && x.alive && !x.isPlayer ? x : undefined;
  };
  return get(by) ?? (by === 'capitaine' ? get('roi') : undefined);
}

/** Les candidats possibles pour une place (vivants, présents, sans autre grade). */
export function candidatesFor(world: World, slot: Slot): Character[] {
  const role: Role = slot === 'noble' || slot === 'garde' ? BELOW[slot] : GRADES[slot].role;
  const graded = new Set(Object.values(world.charges).filter(Boolean));
  // (on ne promeut pas quelqu'un que la garde recherche, ou qui attend son procès)
  return world.npcs.filter((c) => c.alive && !c.offmap && c.jailedUntil === undefined && !world.wanted[c.id] && !world.trials[c.id] &&
    roleOf(world, c) === role &&
    (slot === 'noble' || slot === 'garde' || !graded.has(c.id)));
}

/** Le score d'un candidat aux yeux de celui qui nomme : son avis, +20 enfant, +10 conjoint de l'ancien titulaire. */
export function nominationScore(nominator: Character, cand: Character, previous?: string): number {
  let s = opinion(nominator, cand.id);
  if (previous) {
    const link = linkOf(previous, cand.id);
    if (link === 'parent') s += TUNING.successionEnfant; // l'ancien titulaire était son parent
    if (link === 'epoux') s += TUNING.successionConjoint;
  }
  return s;
}

/** Celui qui serait choisi pour cette place (s'il y a quelqu'un pour choisir). */
export function bestCandidate(world: World, slot: Slot, previous?: string): Character | undefined {
  const by = nominatorFor(world, slot);
  if (!by) return undefined;
  return candidatesFor(world, slot).filter((c) => c !== by)
    .sort((a, b) => nominationScore(by, b, previous) - nominationScore(by, a, previous) || a.id.localeCompare(b.id))[0];
}

/** Quelqu'un quitte toutes ses places (mort) : on les déclare vacantes. */
export function vacate(world: World, x: Character): void {
  const role = roleOf(world, x);
  if (role === 'noble' || role === 'garde') world.vacancies.push({ slot: role, previous: x.id });
  for (const g of Object.keys(GRADES) as Grade[]) {
    // (Le grade reste à son nom tant qu'on ne l'a pas remplacé : personne ne sait encore qu'il est mort.)
    if (world.charges[g] === x.id) world.vacancies.push({ slot: g, previous: x.id });
  }
}

/** Le nommeur sait-il que cette place est libre ? */
export function knowsVacancy(world: World, by: Character, v: Vacancy): boolean {
  return !!v.promoted || knowsDeath(world, by, v.previous) || knowsMissing(world, by, v.previous);
}

/** Les places que ce personnage doit pourvoir (et qu'il sait libres), les grades d'abord. */
export function dutiesOf(world: World, by: Character): Vacancy[] {
  const order: Slot[] = ['capitaine', 'collecteur', 'tavernier', 'noble', 'garde'];
  return world.vacancies
    .filter((v) => nominatorFor(world, v.slot) === by && knowsVacancy(world, by, v))
    .sort((a, b) => order.indexOf(a.slot) - order.indexOf(b.slot));
}

/** `x` prend la place : il quitte la sienne (qui devient vacante à son tour). */
export function promote(world: World, v: Vacancy, x: Character): void {
  world.vacancies = world.vacancies.filter((o) => o !== v);
  if (v.slot === 'noble' || v.slot === 'garde') {
    // Il quitte son rôle : sa place (et son grade) se libèrent, la chaise musicale continue plus bas.
    const old = roleOf(world, x);
    if (old === 'garde') world.vacancies.push({ slot: 'garde', previous: x.id, promoted: true });
    for (const g of Object.keys(GRADES) as Grade[]) {
      if (world.charges[g] === x.id) {
        world.charges[g] = null;
        world.vacancies.push({ slot: g, previous: x.id, promoted: true });
      }
    }
    if (v.slot === 'noble') world.ennoble(x);
    else world.enlistAsGuard(x, world.byId(v.previous)?.attrs.poste);
    world.say(v.slot === 'noble' ? `${x.name} est fait noble par le roi.` : `${x.name} entre dans la garde.`, x.pos);
  } else {
    world.appoint(v.slot, x);
  }
}
