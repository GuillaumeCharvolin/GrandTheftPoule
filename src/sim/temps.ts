// Le temps : une journée de 10 minutes, l'heure, la nuit.
import { REGLAGES } from './reglages';

export interface Horloge {
  /** Secondes de jeu écoulées depuis le début (jour 1, 0 h). */
  t: number;
}

export const nouvelleHorloge = (): Horloge => ({ t: (REGLAGES.heureDepart / 24) * REGLAGES.dureeJournee });

/** Le jour (à partir de 1) et l'heure (0 à 24, décimale). */
export function lireHeure(h: Horloge): { jour: number; heure: number } {
  const d = REGLAGES.dureeJournee;
  return { jour: Math.floor(h.t / d) + 1, heure: ((h.t % d) / d) * 24 };
}

export function texteHeure(h: Horloge): string {
  const { jour, heure } = lireHeure(h);
  const hh = Math.floor(heure), mm = Math.floor(((heure - hh) * 60) / 10) * 10;
  return `Jour ${jour} · ${hh} h ${String(mm).padStart(2, '0')}`;
}

/** La noirceur de la nuit, de 0 (plein jour) à REGLAGES.nuit.noirceur (nuit noire), avec le soir et l'aube. */
export function noirceurNuit(h: Horloge): number {
  const { heure } = lireHeure(h), N = REGLAGES.nuit;
  let k: number;
  if (heure >= N.nuitNoire || heure < N.finNuit) k = 1;
  else if (heure >= N.debutSoir) k = (heure - N.debutSoir) / (N.nuitNoire - N.debutSoir);
  else if (heure < N.aube) k = 1 - (heure - N.finNuit) / (N.aube - N.finNuit);
  else k = 0;
  return k * N.noirceur;
}

/** La louée : de 7 h à 8 h, on prend les commandes à la taverne. */
export const estLaLouee = (h: Horloge): boolean => { const { heure } = lireHeure(h); return heure >= 7 && heure < 8; };

/** Est-ce l'heure de ce rendez-vous (l'agenda, `REGLAGES.agenda`) ? `h24` : l'heure qui vient de sonner ; `jour` : le jour (numéroté
 *  comme le compte celui qui demande). */
export const cEst = (rdv: { heure: number; tousLes?: number; jour?: number }, h24: number, jour: number): boolean =>
  h24 === rdv.heure && (!rdv.tousLes || jour % rdv.tousLes === (rdv.jour ?? 0));

/** Le jour du prochain rendez-vous (aujourd'hui, s'il n'a pas encore sonné). */
export function prochain(rdv: { heure: number; tousLes?: number; jour?: number }, h: Horloge): number {
  const { jour, heure } = lireHeure(h);
  let j = heure < rdv.heure ? jour : jour + 1;
  while (!cEst(rdv, rdv.heure, j)) j++;
  return j;
}

/** Est-on dans cette plage de la journée (`REGLAGES.plages`) ? */
export const dans = (plage: [number, number], heure: number): boolean => heure >= plage[0] && heure < plage[1];
