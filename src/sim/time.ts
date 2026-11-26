// Horloge du monde : 1 journée = 600 secondes réelles, semaine de 5 jours.

export const DAY_SECONDS = 600;
export const DAYS_PER_WEEK = 5;

export type Phase = 'aube' | 'journee' | 'soir' | 'nuit';

export const PHASE_LABEL: Record<Phase, string> = {
  aube: 'Aube',
  journee: 'Journée',
  soir: 'Soir',
  nuit: 'Nuit',
};

export class Clock {
  /** Secondes écoulées depuis le début du jour 1 à minuit. */
  t: number;

  constructor(startDay = 1, startHour = 6) {
    this.t = (startDay - 1) * DAY_SECONDS + (startHour / 24) * DAY_SECONDS;
  }

  advance(dt: number): void {
    this.t += dt;
  }

  /** Numéro du jour depuis le début de la partie (1, 2, 3…). */
  get day(): number {
    return Math.floor(this.t / DAY_SECONDS) + 1;
  }

  /** Jour de la semaine, de 1 à 5. */
  get weekday(): number {
    return ((this.day - 1) % DAYS_PER_WEEK) + 1;
  }

  /** Heure du jour, de 0 à 24 (décimale). */
  get hour(): number {
    return ((this.t % DAY_SECONDS) / DAY_SECONDS) * 24;
  }

  get phase(): Phase {
    return phaseOf(this.hour);
  }

  /** Texte court pour l'affichage : « Jour 2 · 14h30 ». */
  label(): string {
    const h = Math.floor(this.hour);
    const m = Math.floor((this.hour - h) * 60 / 10) * 10;
    return `Jour ${this.day} (${this.weekday}/${DAYS_PER_WEEK}) · ${h}h${m.toString().padStart(2, '0')}`;
  }
}

export function phaseOf(hour: number): Phase {
  if (hour >= 6 && hour < 7) return 'aube';
  if (hour >= 7 && hour < 18) return 'journee';
  if (hour >= 18 && hour < 22) return 'soir';
  return 'nuit';
}

/** Luminosité de 0 (nuit noire) à 1 (plein jour), pour l'affichage. */
export function daylight(hour: number): number {
  if (hour >= 7 && hour < 18) return 1;
  if (hour >= 5 && hour < 7) return 0.25 + 0.75 * ((hour - 5) / 2);
  if (hour >= 18 && hour < 22) return 1 - 0.75 * ((hour - 18) / 4);
  return 0.25;
}
