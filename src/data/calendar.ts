// Le calendrier : TOUS les rendez-vous du monde, au même endroit.
// Semaine de 5 jours (weekday 1 à 5) ; une entrée sans `weekday` a lieu chaque jour.
// Le code associé à chaque rendez-vous est dans src/sim/calendar.ts.

export type CalendarId =
  | 'aube' | 'collecte' | 'attente-impot' | 'reunion-gardes' | 'depenses-cour' | 'paie'
  | 'poches' | 'attente-epoux' | 'attente-roi-matin' | 'attente-roi-soir' | 'appel';

export interface CalendarEntry {
  id: CalendarId;
  hour: number;
  weekday?: number;
  /** Ce qui se passe, en clair (pour les PNJ qui l'expliquent, et pour nous). */
  label: string;
}

export const CALENDAR: CalendarEntry[] = [
  { id: 'aube', hour: 6, label: 'L\'aube : on enterre les morts ; sauvegarde du jour.' },
  { id: 'collecte', weekday: 1, hour: 8, label: 'La collectrice part chercher une escorte puis réclame l\'impôt à chaque foyer.' },
  { id: 'attente-impot', weekday: 1, hour: 13, label: 'Le roi attend l\'impôt au trésor.' },
  { id: 'attente-roi-matin', hour: 9, label: 'La cour s\'attend à voir le roi sur son trône ; s\'il n\'y est pas, il a disparu.' },
  { id: 'attente-roi-soir', hour: 19, label: 'La cour s\'attend à voir le roi dans la grande salle.' },
  { id: 'depenses-cour', weekday: 5, hour: 18, label: 'Les dépenses de la cour (la fête) sortent du trésor.' },
  { id: 'reunion-gardes', weekday: 4, hour: 21, label: 'Réunion des gardes (20 h - 22 h) : ils mettent en commun ce qu\'ils savent, le capitaine juge les vols.' },
  { id: 'paie', hour: 7, label: 'La paie : le trésor verse une pièce à chaque garde ; s\'il est vide, les gardes en veulent au roi.' },
  { id: 'appel', hour: 21, label: 'L\'appel du soir : le roi compte ses nobles, le capitaine ses gardes, le tavernier les villageois ; les absents sont tenus pour morts ou disparus.' },
  { id: 'poches', hour: 22, label: 'Chacun vide ses poches dans son coffre.' },
  { id: 'attente-epoux', hour: 23, label: 'Chacun s\'attend à trouver son conjoint à la maison.' },
];
