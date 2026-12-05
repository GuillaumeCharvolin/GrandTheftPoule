// Le monde de la v0.3 : le terrain, le temps, le joueur. (Les habitants arrivent en v0.4.)
import { construireNavigation, type Navigation } from './chemins';
import { creerHabitants, faireVivre, type Habitant } from './habitants';
import { endroit, type Endroit } from './lieux';
import { marcher, placeLibre, type Corps } from './marcher';
import { REGLAGES } from './reglages';
import { construireTerrain, Sol, solA, type PointDeVue, type Terrain } from './terrain';
import { nouvelleHorloge, type Horloge } from './temps';

/** Le naufragé arrive sur la plage d'arrivée, au sud des plaines (décidé). */
export const DEPART = { x: 81.4, y: 83 };

export interface Monde {
  terrain: Terrain;
  navigation: Navigation;
  habitants: Habitant[];
  horloge: Horloge;
  joueur: Corps & { enHaut: PointDeVue | null };
  /** Le mode triche : la vitesse du temps, et traverser les murs. */
  triche: { actif: boolean; vitesseTemps: number; fantome: boolean; course: number };
}

export function creerMonde(): Monde {
  const terrain = construireTerrain();
  const p = placeLibre(terrain, DEPART.x, DEPART.y);
  const navigation = construireNavigation(terrain);
  return {
    terrain, navigation, habitants: creerHabitants(terrain, navigation), horloge: nouvelleHorloge(),
    joueur: { ...p, enHaut: null },
    triche: { actif: false, vitesseTemps: 1, fantome: false, course: 1 },
  };
}

/** Fait avancer le monde de dt secondes réelles, avec la direction voulue par le joueur. */
export function avancer(m: Monde, dt: number, dx: number, dy: number): void {
  // Le temps passe, et les habitants vivent par petits pas (même quand le temps est accéléré).
  for (let reste = dt * m.triche.vitesseTemps; reste > 0; reste -= 1) {
    const pas = Math.min(1, reste);
    m.horloge.t += pas;
    faireVivre(m.habitants, m.navigation, m.horloge, pas);
  }
  if (dx || dy) {
    if (m.joueur.enHaut) m.joueur.enHaut = null; // on redescend en bougeant
    marcher(m.terrain, m.joueur, dx, dy, dt, m.triche.actif ? m.triche.course : 1, m.triche.actif && m.triche.fantome);
  }
}

/** Le point de vue le plus proche, s'il est à portée de main. */
export function pointDeVueProche(m: Monde): PointDeVue | null {
  let best: PointDeVue | null = null, d = REGLAGES.porteeAction + 0.35;
  for (const p of m.terrain.pointsDeVue) {
    const dd = Math.hypot(p.x - m.joueur.x, p.y - m.joueur.y);
    if (dd < d) { d = dd; best = p; }
  }
  return best;
}

/** Monter sur un point de vue (ou en redescendre). */
export function monterOuDescendre(m: Monde): void {
  if (m.joueur.enHaut) { m.joueur.enHaut = null; return; }
  m.joueur.enHaut = pointDeVueProche(m);
}

/** La portée de vue du joueur : réduite (nuit, forêt noire), normale, grande (point de vue). */
export function portee(m: Monde, nuit: number): { rayon: number; noirceur: number; sorte: 'reduite' | 'normale' | 'grande' } {
  const P = REGLAGES.portee;
  if (m.joueur.enHaut) return { rayon: P.grande, noirceur: nuit * 0.8, sorte: 'grande' };
  const foret = solA(m.terrain, m.joueur.x, m.joueur.y) === Sol.ForetDense;
  const noirceur = Math.max(nuit, foret ? REGLAGES.foretNoire.noirceur : 0);
  return { rayon: noirceur > 0.3 ? P.reduite : P.normale, noirceur, sorte: noirceur > 0.3 ? 'reduite' : 'normale' };
}

export const ouSuisJe = (m: Monde): Endroit => endroit(m.joueur.x, m.joueur.y);
