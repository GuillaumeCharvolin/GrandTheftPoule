// Ce qui se passe à chaque rendez-vous du calendrier (src/data/calendar.ts).

import { CALENDAR, type CalendarId } from '../data/calendar';
import { emptyPockets } from './evidence';
import { buryTheDead, expectMessenger, expectSpouses, expectTax } from './memory';
import { hourlyDuties, startCollecte, startMessage } from './missions';
import { checkPeace, checkPeopleRevolt, courtExpenses, declareSupport, expectKing, warThreatTick } from './throne';
import type { World } from './world';

const HANDLERS: Record<CalendarId, (world: World) => void> = {
  aube: (w) => {
    warThreatTick(w);
    buryTheDead(w);
    if (w.player.alive) w.dawnSave = w.snapshot();
  },
  collecte: startCollecte,
  'attente-impot': expectTax,
  'ordres-messager': startMessage,
  'attente-messager-matin': (w) => expectMessenger(w, 'matin'),
  'diner-servi': (w) => w.serveDinner(),
  'depenses-cour': courtExpenses,
  diner: (w) => w.kingEats(),
  'reunion-gardes': (w) => w.guardsMeeting(),
  'attente-messager-soir': (w) => expectMessenger(w, 'soir'),
  paix: checkPeace,
  poches: emptyPockets,
  'attente-epoux': expectSpouses,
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
  checkPeopleRevolt(world);
  declareSupport(world);
}
