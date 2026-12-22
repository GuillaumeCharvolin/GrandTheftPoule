// La présence (après les tests de la V2 : une règle pour tous, plutôt que des cas un par un) : qui peut agir, qui est là pour ses tâches,
// à qui l'on peut confier une mission. Tout ce qui demande quelqu'un sur place (être payé, lever l'impôt, escorter, bâtir, partir en raid,
// prévenir un garde, donner à manger…) s'en sert.
import type { Habitant } from './habitants';

/** Peut-il agir ? Vivant, conscient (pas assommé), libre (pas prisonnier). */
export const peutAgir = (h: Habitant, t: number): boolean => !h.fiche.mort && !(h.fiche.koJusqua !== null && t < h.fiche.koJusqua) && !h.fiche.prisonnier;
/** Peut-il parler ? Vivant, conscient, éveillé (décidé, 22/12 : un prisonnier parle : dans la cellule, on se parle). */
export const peutParler = (h: Habitant, t: number): boolean => !h.fiche.mort && !(h.fiche.koJusqua !== null && t < h.fiche.koJusqua) && h.intention?.sorte !== 'dort';
/** Est-il là pour ses tâches de tous les jours ? Il peut agir, et n'est pas parti au loin pour une mission (un raid). */
export const present = (h: Habitant, t: number): boolean => peutAgir(h, t) && !h.vie.mission?.loin;
/** Peut-on lui confier une mission ? Il est là, et n'en a pas déjà une (une mission à la fois), ni ne se bat. */
export const librePourUneMission = (h: Habitant, t: number): boolean => present(h, t) && !h.vie.mission && !h.vie.reaction;

/** Le décalage de sa journée : un peu, selon chacun ; douze heures pour qui fait le quart de nuit (déc. 2026). */
export const decalageDe = (h: Habitant): number => h.decalage + (h.travail?.quart === 'nuit' ? 12 : 0);
