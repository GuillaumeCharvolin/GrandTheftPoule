// Le monde : le terrain, le temps, les habitants (v0.4), l'économie (v0.5), le joueur.
import { construireNavigation, type Navigation } from './chemins';
import { acheterA, creerEconomie, manger, ouverte, prixAchat, prixVente, vendreA, vieEconomique, type Boutique, type Economie } from './economie';
import { creerHabitants, faireVivre, type Habitant } from './habitants';
import { ajouter, changerDeSac, OBJETS, nouveauSac, retirer, type IdObjet, type Sac, type TailleSac } from './objets';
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
  economie: Economie;
  horloge: Horloge;
  joueur: Corps & {
    enHaut: PointDeVue | null; sac: Sac; bourse: number; faim: number;
    /** Une récolte à la main en cours (on tient E) : sa progression, de 0 à 1. */
    recolte: { id: IdObjet; progres: number } | null;
  };
  /** Le mode triche : la vitesse du temps, et traverser les murs. */
  triche: { actif: boolean; vitesseTemps: number; fantome: boolean; course: number };
}

export function creerMonde(): Monde {
  const terrain = construireTerrain();
  const p = placeLibre(terrain, DEPART.x, DEPART.y);
  const navigation = construireNavigation(terrain);
  const habitants = creerHabitants(terrain, navigation);
  return {
    terrain, navigation, habitants, economie: creerEconomie(terrain, habitants), horloge: nouvelleHorloge(),
    // Le naufragé : rien dans les poches, pas un œuf (décidé : on débarque sans rien).
    joueur: { ...p, enHaut: null, sac: nouveauSac('poches'), bourse: 0, faim: 80, recolte: null },
    triche: { actif: false, vitesseTemps: 1, fantome: false, course: 1 },
  };
}

/** Fait avancer le monde de dt secondes réelles, avec la direction voulue par le joueur. */
export function avancer(m: Monde, dt: number, dx: number, dy: number): void {
  // Le temps passe, et les habitants vivent par petits pas (même quand le temps est accéléré).
  for (let reste = dt * m.triche.vitesseTemps; reste > 0; reste -= 1) {
    const pas = Math.min(1, reste);
    m.horloge.t += pas;
    faireVivre(m.habitants, m.navigation, m.horloge, pas, m.economie);
    vieEconomique(m.economie, m.habitants, m.horloge, pas);
    // Le joueur a faim, comme tout le monde.
    m.joueur.faim = Math.max(0, m.joueur.faim - (REGLAGES.economie.faimParJour * pas) / REGLAGES.dureeJournee);
  }
  if (dx || dy) {
    if (m.joueur.enHaut) m.joueur.enHaut = null; // on redescend en bougeant
    m.joueur.recolte = null; // on s'arrête de récolter en bougeant
    // Affamé, on avance moins vite.
    const faible = m.joueur.faim <= 0 ? REGLAGES.economie.lenteurAffame : 1;
    marcher(m.terrain, m.joueur, dx, dy, dt, (m.triche.actif ? m.triche.course : 1) * faible, m.triche.actif && m.triche.fantome);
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

/** Le joueur mange le meilleur repas de son sac. */
export const mangerJoueur = (m: Monde) => manger(m.joueur);

// ─── Ce que le joueur peut faire (v0.5) ───

/** La boutique devant laquelle on se tient (et qui est ouverte : quelqu'un la tient). */
export function boutiqueProche(m: Monde): Boutique | null {
  let best: Boutique | null = null, d = REGLAGES.porteeAction + 0.3;
  for (const b of m.economie.boutiques) {
    const dd = Math.hypot(b.point[0] - m.joueur.x, b.point[1] - m.joueur.y);
    if (dd < d && ouverte(b)) { d = dd; best = b; }
  }
  return best;
}

/** Ce qu'on peut récolter à la main ici (décidé : le journalier récolte à la main ; les forêts n'appartiennent à personne). */
export function recolteIci(m: Monde): IdObjet | null {
  const s = solA(m.terrain, m.joueur.x, m.joueur.y);
  if (s === Sol.Foret) return 'buche';
  if (s === Sol.ForetDense || s === Sol.ForetColline) return 'herbes';
  return null;
}

/** Récolter à la main, tant qu'on tient E : une bûche ou des herbes de temps en temps (au rythme d'un journalier). */
export function recolterJoueur(m: Monde, dt: number): IdObjet | null {
  const j = m.joueur, id = recolteIci(m);
  if (!id || (j.recolte && j.recolte.id !== id)) { j.recolte = null; return null; }
  j.recolte ??= { id, progres: 0 };
  const E = REGLAGES.economie, parHeure = (E.recolte[id] ?? 1) * E.palier[0];
  j.recolte.progres += (dt * m.triche.vitesseTemps * parHeure) / (REGLAGES.dureeJournee / 24);
  if (j.recolte.progres >= 1) {
    j.recolte.progres -= 1;
    return ajouter(j.sac, id, 1) ? id : null;
  }
  return null;
}

const SACS: Partial<Record<IdObjet, TailleSac>> = { besace: 'besace', sac: 'sac', sac_marchand: 'sac_marchand' };

/** Acheter à une boutique (un sac acheté se met tout de suite sur le dos). */
export function acheterJoueur(m: Monde, b: Boutique, id: IdObjet, n = 1): number {
  const k = acheterA(m.economie, b, m.joueur.sac, m.joueur, id, n);
  if (k && SACS[id]) { retirer(m.joueur.sac, id, 1); changerDeSac(m.joueur.sac, SACS[id]!); }
  return k;
}
export const vendreJoueur = (m: Monde, b: Boutique, id: IdObjet, n = 1): number => vendreA(m.economie, b, m.joueur.sac, m.joueur, id, n);
export const prixPourAcheter = (m: Monde, b: Boutique, id: IdObjet) => prixVente(m.economie, b, id);
export const prixPourVendre = (m: Monde, b: Boutique, id: IdObjet) => prixAchat(m.economie, b, id);
export const nomObjet = (id: IdObjet) => OBJETS[id];
