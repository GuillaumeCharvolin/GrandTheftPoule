// Schedules des rôles. Chaque rôle a un schedule fixe, avec des bifurcations :
// 🎲 au hasard (habitudes) ou ❓ conditionnelles (missions, charges).
// Le schedule ne cite jamais un lieu précis : il utilise les attributs (« sa » maison, « son » travail).

import type { Character } from './character';
import type { ChargeId } from './charges';
import type { Vec } from './map';
import { RONDE, RONDE_VILLAGE } from '../data/places';
import { TUNING } from '../data/tuning';
import { hash01 } from './rng';

export type Activity =
  | { kind: 'at'; place: string; label: string }
  | { kind: 'route'; route: Vec[]; loop: boolean; label: string }
  | { kind: 'offmap'; label: string }
  /** Suivre quelqu'un (escorte). */
  | { kind: 'follow'; targetId: string; label: string }
  /** Aller voir quelqu'un (demande). */
  | { kind: 'goto-char'; targetId: string; label: string };

export function activityKey(a: Activity): string {
  switch (a.kind) {
    case 'at': return `at:${a.place}:${a.label}`;
    case 'follow':
    case 'goto-char': return `${a.kind}:${a.targetId}:${a.label}`;
    default: return `${a.kind}:${a.label}`;
  }
}

const at = (place: string, label: string): Activity => ({ kind: 'at', place, label });

/** 🎲 Tirage au hasard, stable pour une personne, un jour et une habitude donnés. */
export function chance(c: Character, habit: string, day: number, p: number): boolean {
  return hash01(`${c.id}:${habit}:${day}`) < p;
}

/** Contexte nécessaire au schedule. */
export interface ScheduleCtx {
  weekday: number;
  hour: number;
  day: number;
  /** Les charges de ce personnage (certaines remplacent le schedule du métier). */
  charges: ChargeId[];
}

/**
 * Le schedule du personnage, sans les missions (qui passent avant, voir missions.ts).
 * Certaines charges (roi, héritier, messager) ont leur propre schedule ; sinon, c'est celui du métier.
 */
export function scheduleFor(c: Character, ctx: ScheduleCtx): Activity {
  const { weekday, hour, day, charges } = ctx;
  const night = hour >= 22 || hour < 6;
  const dawn = hour >= 6 && hour < 7;
  const evening = hour >= 18 && hour < 22;
  const work = hour >= 7 && hour < 18;
  const home = at(c.attrs.maison, 'dort');
  const dinner = at(c.attrs.maison, 'dîne chez lui');
  const tavern = at('taverne', 'boit un verre');
  const travail = c.attrs.travail ?? c.attrs.maison;

  // Fête du jour 5 : presque tout le monde passe la soirée à la taverne ou sur la place.
  const isKing = charges.includes('roi');
  const fete = weekday === 5 && evening && c.cls !== 'garde' && !isKing && c.cls !== 'marchand'
    && chance(c, 'fete', day, TUNING.feteJour5);
  if (fete) return chance(c, 'fete-lieu', day, 0.5) ? at('taverne', 'fête') : at('place', 'fête');

  // Schedules propres à certaines charges.
  if (isKing) {
    if (night) return home;
    if (work) return at('chateau_trone', 'règne');
    return at('chateau_salle', 'dîne');
  }
  if (charges.includes('messager')) {
    if (night || dawn) return home;
    if (work) return at('cour', 'attend les ordres');
    return chance(c, 'taverne', day, TUNING.taverneGardeAuRepos) ? tavern : home;
  }

  // Sinon, le schedule du métier.
  switch (c.cls) {
    case 'courtisan':
      if (night) return home;
      if (work) return at(travail, 'vaque à ses affaires');
      if (c.attrs.maison === 'maison_chateau') return at('chateau_salle', 'dîne');
      return dinner;

    case 'garde':
      return guardSchedule(c, ctx);

    case 'herboriste':
    case 'aubergiste': {
      if (c.cls === 'aubergiste') return night ? home : at(travail, 'sert à boire');
      if (night || dawn) return home;
      const maitre = c.attrs.rang !== 'apprenti';
      if (work) return at(travail, maitre ? 'tient la boutique' : 'prépare des herbes');
      const p = maitre ? TUNING.taverneMaitreArtisan : TUNING.taverneApprenti;
      return chance(c, 'taverne', day, p) ? tavern : dinner;
    }

    case 'fermier':
    case 'bucheron':
    case 'saunier': {
      if (night || dawn) return home;
      if (work) {
        // ❓ Fermier, jour de marché : il vend son blé le matin.
        if (c.cls === 'fermier' && weekday === 3 && hour < 12) return at('marche_clients', 'vend son blé');
        const label = c.cls === 'fermier' ? 'travaille aux champs' : c.cls === 'bucheron' ? 'coupe du bois' : 'récolte le sel';
        return at(travail, label);
      }
      return chance(c, 'taverne', day, TUNING.tavernePaysan) ? tavern : dinner;
    }

    case 'marchand':
      if (weekday === 3 && hour >= 6 && hour < 18) return at(travail, 'tient son étal');
      return { kind: 'offmap', label: 'voyage' };

    case 'sans-metier':
      return at('plage', 'erre');
  }
}

function guardSchedule(c: Character, ctx: ScheduleCtx): Activity {
  const { weekday, hour, day } = ctx;
  const post = at('poste_porte', 'monte la garde');
  // La ronde change d'une heure à l'autre : par le pont (environ une heure sur trois) ou côté village.
  const bySouth = chance(c, `ronde-${Math.floor(hour)}`, day, TUNING.rondePont);
  const patrol: Activity = { kind: 'route', route: bySouth ? RONDE : RONDE_VILLAGE, loop: true, label: bySouth ? 'patrouille (pont)' : 'patrouille' };
  const sleep = at(c.attrs.maison, 'dort');
  const rest = chance(c, 'taverne', day, TUNING.taverneGardeAuRepos) ? at('taverne', 'boit un verre') : at('cour', 'se repose');

  // Jour 4 au soir : réunion de tous les gardes à la caserne.
  if (weekday === 4 && hour >= 20 && hour < 22) return at('maison_caserne', 'réunion des gardes');
  // Le capitaine veille sur le dîner du roi : le roi ne dîne jamais sans un garde (sauf si on l'occupe ailleurs…).
  if (ctx.charges.includes('capitaine') && hour >= 18 && hour < 20) return at('chateau_salle', 'veille sur le dîner du roi');

  switch (c.attrs.poste) {
    case 'porte-nuit':
      if (hour >= 19 || hour < 7) return post;
      if (hour >= 8 && hour < 15) return sleep;
      return rest;
    case 'patrouille':
      if (hour >= 7 && hour < 19) return patrol;
      if (hour >= 22 || hour < 6) return sleep;
      return rest;
    case 'porte-jour':
    default:
      if (hour >= 7 && hour < 19) return post;
      if (hour >= 22 || hour < 6) return sleep;
      return rest;
  }
}
