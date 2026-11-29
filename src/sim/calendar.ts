// Ce qui se passe à chaque rendez-vous du calendrier (src/data/calendar.ts).

import { CALENDAR, type CalendarId } from '../data/calendar';
import { TUNING } from '../data/tuning';
import { emptyPockets } from './evidence';
import { buryTheDead, eveningRollCall, expectSpouses, expectTax } from './memory';
import { hourlyDuties, startCollecte } from './missions';
import { courtExpenses, keepPromises, expectKing, payGuards } from './throne';
import type { World } from './world';

const HANDLERS: Record<CalendarId, (world: World) => void> = {
  aube: (w) => {
    // Le travail de la veille rapporte un peu à chaque travailleur (de quoi payer l'impôt).
    for (const c of w.npcs) {
      if (c.alive && !c.offmap && ['fermier', 'bucheron', 'saunier'].includes(c.cls)) c.gold += TUNING.revenuJournalier;
    }
    buryTheDead(w);
    if (w.player.alive) w.dawnSave = w.snapshot();
  },
  collecte: startCollecte,
  'attente-impot': expectTax,
  'depenses-cour': courtExpenses,
  'reunion-gardes': (w) => w.guardsMeeting(),
  paie: payGuards,
  poches: emptyPockets,
  'attente-epoux': expectSpouses,
  appel: eveningRollCall,
  'attente-roi-matin': expectKing,
  'attente-roi-soir': expectKing,
};

/** Appelé quand l'horloge passe une heure pleine. */
export function onHourChange(world: World, hour: number, weekday: number): void {
  for (const e of CALENDAR) {
    if (e.hour === hour && (e.weekday === undefined || e.weekday === weekday)) HANDLERS[e.id](world);
  }
  // Ce qui se vérifie toutes les heures.
  hourlyDuties(world, hour);
  keepPromises(world);
}
