// Routines : ce que chaque PNJ doit faire selon sa classe, le jour de la semaine et l'heure.
//
// Semaine (voir docs/mvp-village.md) :
//   1 collecte de l'impôt · 2 départ du messager · 3 marché · 4 réunion des gardes · 5 fête à la taverne

import type { Character } from './character';
import type { Vec } from './map';
import { RONDE, TOURNEE_IMPOT } from '../data/places';
import { hash01 } from './rng';

export type Activity =
  | { kind: 'at'; place: string; label: string }
  | { kind: 'route'; route: Vec[]; loop: boolean; label: string }
  | { kind: 'offmap'; label: string };

export function activityKey(a: Activity): string {
  return a.kind === 'at' ? `at:${a.place}:${a.label}` : `${a.kind}:${a.label}`;
}

const at = (place: string, label: string): Activity => ({ kind: 'at', place, label });

/** Le PNJ va-t-il à la taverne ce soir ? Tiré au hasard, mais stable pour un jour donné. */
export function goesToTavern(c: Character, day: number): boolean {
  return hash01(`${c.id}:taverne:${day}`) < 0.6;
}

export function routineFor(c: Character, weekday: number, hour: number, day: number): Activity {
  const night = hour >= 22 || hour < 6;
  const dawn = hour >= 6 && hour < 7;
  const evening = hour >= 18 && hour < 22;
  const work = hour >= 7 && hour < 18;
  const home = at(c.home, 'dort');

  // Fête du jour 5 : presque tout le monde passe la soirée à la taverne ou sur la place.
  const fete = weekday === 5 && evening && c.cls !== 'garde' && c.cls !== 'roi' && c.cls !== 'marchand';
  if (fete) return hash01(`${c.id}:fete`) < 0.5 ? at('taverne', 'fête') : at('place', 'fête');

  switch (c.cls) {
    case 'roi':
      if (night) return home;
      if (work) return at('chateau_trone', 'règne');
      return at('chateau_salle', 'dîne');

    case 'heritiere':
      if (night) return home;
      if (work) return Math.floor(hour) % 3 === 0 ? at('chateau_salle', 'lit') : at('cour', 'se promène');
      return at('chateau_salle', 'dîne');

    case 'noble':
      if (night) return home;
      if (c.role === 'impot') {
        if (weekday === 1 && hour >= 8 && hour < 12) return { kind: 'route', route: TOURNEE_IMPOT, loop: false, label: 'collecte l\'impôt' };
        if (weekday === 1 && hour >= 12 && hour < 13) return at('tresor', 'range l\'impôt');
        if (work) return at('chateau_salle', 'tient les comptes');
        return at('chateau_salle', 'dîne');
      }
      if (work) return at('chateau_salle', 'gère le grenier');
      if (evening) return at(c.home, 'dîne chez lui');
      return home;

    case 'garde':
      return guardRoutine(c, weekday, hour);

    case 'messager':
      if (weekday === 4 && hour >= 18 && hour < 20) return at('maison_caserne', 'réunion des gardes');
      if (weekday === 2 && hour >= 7 && hour < 17) return { kind: 'offmap', label: 'porte un message' };
      if (night || dawn) return home;
      if (work) return at('cour', 'attend les ordres');
      return goesToTavern(c, day) ? at('taverne', 'boit un verre') : home;

    case 'herboriste':
      if (night || dawn) return home;
      if (work) return at('herboristerie', c.role === 'maitre' ? 'tient la boutique' : 'prépare des herbes');
      if (c.role === 'apprenti' && goesToTavern(c, day)) return at('taverne', 'boit un verre');
      return at(c.home, 'dîne chez lui');

    case 'aubergiste':
      if (night) return home;
      return at('taverne_comptoir', 'sert à boire');

    case 'fermier':
    case 'bucheron':
    case 'saunier': {
      if (night || dawn) return home;
      if (work) {
        if (c.cls === 'fermier' && weekday === 3 && hour < 12) return at('marche_clients', 'vend son blé');
        const place = c.cls === 'fermier' ? 'champs' : c.cls === 'bucheron' ? 'foret' : 'marais_salants';
        const label = c.cls === 'fermier' ? 'travaille aux champs' : c.cls === 'bucheron' ? 'coupe du bois' : 'récolte le sel';
        return at(place, label);
      }
      return goesToTavern(c, day) ? at('taverne', 'boit un verre') : at(c.home, 'dîne chez lui');
    }

    case 'marchand':
      if (weekday === 3 && hour >= 6 && hour < 18) return at('marche', 'tient son étal');
      return { kind: 'offmap', label: 'voyage' };

    case 'etranger':
      return at('plage', 'erre');
  }
}

function guardRoutine(c: Character, weekday: number, hour: number): Activity {
  const night = hour >= 22 || hour < 6;
  const evening = hour >= 18 && hour < 22;
  const post = at('poste_porte', 'monte la garde');
  const patrol: Activity = { kind: 'route', route: RONDE, loop: true, label: 'patrouille' };

  if (weekday === 4 && hour >= 18 && hour < 20) return at('maison_caserne', 'réunion des gardes');

  switch (c.role) {
    case 'capitaine':
      if (night) return at(c.home, 'dort');
      if (evening) return post;
      return patrol;
    case 'patrouille':
      // Le jour 1, Thibaut escorte Ermengarde pendant la collecte de l'impôt.
      if (weekday === 1 && hour >= 8 && hour < 12) return { kind: 'route', route: TOURNEE_IMPOT, loop: false, label: 'escorte la collecte' };
      if (night) return post;
      if (evening) return at('taverne', 'boit un verre');
      return patrol;
    case 'poste-jour':
      if (night) return at(c.home, 'dort');
      if (evening) return at('taverne', 'boit un verre');
      return post;
    case 'poste-jour-nuit':
    default:
      // Roland garde la porte jour et nuit : il est épuisé (une faille à exploiter).
      if (hour >= 13 && hour < 18) return at(c.home, 'dort (épuisé)');
      return post;
  }
}
