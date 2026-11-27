// Le calendrier : TOUS les rendez-vous du monde, au même endroit.
// Semaine de 5 jours (weekday 1 à 5) ; une entrée sans `weekday` a lieu chaque jour.
// Le code associé à chaque rendez-vous est dans src/sim/calendar.ts.

export type CalendarId =
  | 'aube' | 'collecte' | 'attente-impot' | 'ordres-messager' | 'attente-messager-matin'
  | 'diner-servi' | 'diner' | 'reunion-gardes' | 'depenses-cour' | 'attente-messager-soir'
  | 'paix' | 'poches' | 'attente-epoux' | 'attente-roi-matin' | 'attente-roi-soir';

export interface CalendarEntry {
  id: CalendarId;
  hour: number;
  weekday?: number;
  /** Ce qui se passe, en clair (pour les PNJ qui l'expliquent, et pour nous). */
  label: string;
}

export const CALENDAR: CalendarEntry[] = [
  { id: 'aube', hour: 6, label: 'L\'aube : on enterre les morts ; la menace de guerre pèse sur le roi ; sauvegarde du jour.' },
  { id: 'collecte', weekday: 1, hour: 8, label: 'La collectrice part chercher une escorte puis réclame l\'impôt à chaque foyer.' },
  { id: 'attente-impot', weekday: 1, hour: 13, label: 'Le roi attend l\'impôt au trésor.' },
  { id: 'ordres-messager', weekday: 2, hour: 7, label: 'Le messager va chercher la lettre de paix auprès du roi.' },
  { id: 'attente-messager-matin', weekday: 2, hour: 9, label: 'Le roi s\'étonne si le messager n\'est pas venu.' },
  { id: 'attente-roi-matin', hour: 9, label: 'La cour s\'attend à voir le roi sur son trône ; s\'il n\'y est pas, il a disparu.' },
  { id: 'attente-roi-soir', hour: 19, label: 'La cour s\'attend à voir le roi à table.' },
  { id: 'diner-servi', hour: 18, label: 'Le plat du roi est servi sur la table de la grande salle.' },
  { id: 'depenses-cour', weekday: 5, hour: 18, label: 'Les dépenses de la cour (la fête) sortent du trésor.' },
  { id: 'diner', hour: 19, label: 'Le roi dîne.' },
  { id: 'reunion-gardes', weekday: 4, hour: 21, label: 'Réunion des gardes (20 h - 22 h) : ils mettent en commun ce qu\'ils savent, le capitaine juge les vols et verse la paie.' },
  { id: 'attente-messager-soir', weekday: 2, hour: 20, label: 'Le roi attend le retour du messager.' },
  { id: 'paix', weekday: 2, hour: 20, label: 'Si la lettre de paix n\'est pas arrivée à l\'Est, l\'Est menace de faire la guerre.' },
  { id: 'poches', hour: 22, label: 'Chacun vide ses poches dans son coffre.' },
  { id: 'attente-epoux', hour: 23, label: 'Chacun s\'attend à trouver son conjoint à la maison.' },
];
