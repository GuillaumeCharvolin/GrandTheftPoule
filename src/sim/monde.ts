// Le monde : le terrain, le temps, les habitants (v0.4), l'économie (v0.5), le joueur.
import { construireNavigation, type Navigation } from './chemins';
import { acheterA, creerEconomie, manger, ouverte, prixAchat, prixVente, RECOLTE, vendreA, vieEconomique, type Boutique, type Economie } from './economie';
import { livrer, prendreCommandeJoueur, type Commande } from './ardoise';
import type { Pt } from './geo';
import { annonces, maisonA, TAVERNES, type Annonce, type Place } from './societe';
import { compter } from './objets';
import { estLaLouee, lireHeure } from './temps';
import { creerHabitants, creerPlaceur, faireVivre, type Habitant } from './habitants';
import { creerSociete, vieSociale, type Societe } from './societe';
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
  /** Les maisons, les places, les familles (v0.6). */
  societe: Societe;
  horloge: Horloge;
  joueur: Corps & {
    enHaut: PointDeVue | null; sac: Sac; bourse: number; faim: number;
    /** Une récolte à la main en cours (on tient E) : sa progression, de 0 à 1. */
    recolte: { id: IdObjet; progres: number } | null;
    /** Sa place (v0.6 : un champ, une coupe, un bateau…) et l'endroit où l'on y travaille. */
    place: { place: Place; point: Pt; nom: string } | null;
    /** Il dort (dans sa maison) : le temps file jusqu'au matin. */
    dort: boolean;
  };
  /** Le mode triche : la vitesse du temps, et traverser les murs. */
  triche: { actif: boolean; vitesseTemps: number; fantome: boolean; course: number };
}

export function creerMonde(): Monde {
  const terrain = construireTerrain();
  const p = placeLibre(terrain, DEPART.x, DEPART.y);
  const navigation = construireNavigation(terrain);
  const placeur = creerPlaceur(terrain, navigation);
  const habitants = creerHabitants(terrain, navigation, placeur);
  return {
    terrain, navigation, habitants, economie: creerEconomie(terrain, habitants), societe: creerSociete(habitants, placeur, [DEPART.x, DEPART.y]), horloge: nouvelleHorloge(),
    // Le naufragé : rien dans les poches, pas un œuf (décidé : on débarque sans rien).
    joueur: { ...p, enHaut: null, sac: nouveauSac('poches'), bourse: 0, faim: 80, recolte: null, place: null, dort: false },
    triche: { actif: false, vitesseTemps: 1, fantome: false, course: 1 },
  };
}

/** Fait avancer le monde de dt secondes réelles, avec la direction voulue par le joueur. */
export function avancer(m: Monde, dt: number, dx: number, dy: number): void {
  // Le temps passe, et les habitants vivent par petits pas (même quand le temps est accéléré).
  // Dormir chez soi : le temps file jusqu'au matin (6 h), puis on se réveille.
  const vitesse = m.joueur.dort ? REGLAGES.vie.vitesseSommeil : m.triche.vitesseTemps;
  for (let reste = dt * vitesse; reste > 0; reste -= 1) {
    const pas = Math.min(1, reste);
    m.horloge.t += pas;
    faireVivre(m.habitants, m.navigation, m.horloge, pas, m.economie);
    vieEconomique(m.economie, m.habitants, m.horloge, pas);
    vieSociale(m.societe, m.habitants, m.economie, m.horloge);
    // Le joueur a faim, comme tout le monde.
    m.joueur.faim = Math.max(0, m.joueur.faim - (REGLAGES.economie.faimParJour * pas) / REGLAGES.dureeJournee);
    if (m.joueur.dort) { const h = lireHeure(m.horloge).heure; if (h >= 6 && h < 7) { m.joueur.dort = false; break; } }
  }
  if (m.joueur.dort) return;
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
  // À sa place (un champ, une coupe, un bateau…) : ce que le métier récolte.
  const pl = m.joueur.place;
  if (pl && Math.hypot(pl.point[0] - m.joueur.x, pl.point[1] - m.joueur.y) < REGLAGES.vie.porteePlace) return RECOLTE[pl.place.role]?.[0] ?? null;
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
  // Avec un outil dans le sac, on récolte comme un ouvrier (palier 1) ; sinon, à la main (décidé).
  const E = REGLAGES.economie, parHeure = (E.recolte[id] ?? 1) * E.palier[compter(j.sac, 'outil') > 0 ? 1 : 0];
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

// ─── La taverne, l'ardoise, la louée (v0.6) ───

/** La taverne où l'on est (dedans, ou devant la porte) : son royaume. */
export function taverneIci(m: Monde): string | null {
  for (const [royaume, ref] of Object.entries(TAVERNES)) {
    const b = m.terrain.batiments.find((x) => x.ref === ref);
    if (!b) continue;
    const { x, y } = m.joueur;
    if ((Math.abs(x - b.x) <= b.w / 2 + 0.1 && Math.abs(y - b.y) <= b.h / 2 + 0.1) || Math.hypot(x - b.porte[0], y - b.porte[1]) < 0.5) return royaume;
  }
  return null;
}

/** L'ardoise d'une taverne : les commandes du royaume, et les annonces (places, maisons). */
export function lireArdoise(m: Monde, royaume: string): { commandes: Commande[]; annonces: Annonce[] } {
  return { commandes: m.societe.ardoise.commandes.filter((c) => c.royaume === royaume), annonces: annonces(m.societe, royaume, lireHeure(m.horloge).jour) };
}

/** Les métiers que le joueur peut prendre en v0.6 : ceux qui récoltent (il travaille en tenant E à sa place). */
export const METIERS_DU_JOUEUR = ['fermier', 'bûcheron', 'carrier', 'mineur', 'berger', 'pêcheur'];

/** Pourquoi on ne peut pas prendre quelque chose sur l'ardoise (ou rien si l'on peut). */
export function empechement(m: Monde, a: Annonce | Commande): string | null {
  if (!estLaLouee(m.horloge)) return 'on prend à la louée, de 7 h à 8 h';
  if ('objet' in a) return a.preneur ? 'déjà prise' : null;
  if (a.condition) return `il faut ${a.condition}`;
  if (m.joueur.bourse < a.prix) return `il faut ${a.prix} œufs`;
  if (a.sorte === 'maison') return maisonA(m.societe, 'joueur') ? 'tu as déjà une maison' : null;
  if (!METIERS_DU_JOUEUR.includes(a.place!.role)) return 'pas encore pour toi (bientôt)';
  if (m.joueur.place) return 'tu as déjà une place';
  return null;
}

/** Prendre une commande, une place ou une maison sur l'ardoise (à la louée). Rend un message. */
export function prendreSurArdoise(m: Monde, a: Annonce | Commande): string {
  const non = empechement(m, a);
  if (non) return `Impossible : ${non}.`;
  if ('objet' in a) {
    prendreCommandeJoueur(m.societe.ardoise, a);
    return `Tu prends la commande : ${a.n} ${OBJETS[a.objet].nom} à livrer à ${a.boutique.nom} avant la fin du jour ${a.echeance} (${a.prixUnite} œufs pièce).`;
  }
  m.joueur.bourse -= a.prix; m.economie.tresors[a.royaume] += a.prix;
  if (a.sorte === 'maison') {
    a.maison!.proprietaire = 'joueur';
    return `Tu achètes ${a.maison!.nom} pour ${a.prix} œufs. C'est chez toi : E devant la porte pour y dormir.`;
  }
  const pl = a.place!;
  pl.titulaire = 'joueur';
  const tr = m.societe.placeur.travail({ id: 'joueur', prenom: 'toi', nom: '', genre: 'H', age: 20, royaume: pl.royaume as 'plaines', lieu: '', role: pl.role, grade: pl.grade, maison: '', travail: pl.travail, richesse: 'pauvre', oeufs: 0, outil: 0 }, [m.joueur.x, m.joueur.y]);
  m.joueur.place = { place: pl, point: tr?.points[0] ?? [m.joueur.x, m.joueur.y], nom: tr?.nom ?? pl.travail ?? pl.role };
  return `Tu prends ${a.texte}${a.prix ? ` pour ${a.prix} œufs` : ''} : ${m.joueur.place.nom}. Tiens E sur place pour travailler.`;
}

/** Les commandes que le joueur a prises (et qu'il peut livrer à cette boutique). */
export const commandesDuJoueur = (m: Monde, b?: Boutique): Commande[] => m.societe.ardoise.commandes.filter((c) => c.preneur === 'joueur' && (!b || c.boutique === b));

export function livrerJoueur(m: Monde, c: Commande): number {
  return livrer(m.societe.ardoise, c, m.joueur.sac, m.joueur, lireHeure(m.horloge).jour, 'Le naufragé');
}

/** Sa maison, si l'on est devant (ou dedans). */
export function maisonIci(m: Monde): string | null {
  const ma = maisonA(m.societe, 'joueur');
  if (!ma) return null;
  const b = m.terrain.batiments.find((x) => x.ref === ma.id);
  if (!b) return null;
  const { x, y } = m.joueur;
  return (Math.abs(x - b.x) <= b.w / 2 + 0.1 && Math.abs(y - b.y) <= b.h / 2 + 0.1) || Math.hypot(x - b.porte[0], y - b.porte[1]) < 0.5 ? ma.nom : null;
}

/** Dormir chez soi jusqu'au matin (on se repose : la vie se soigne en dormant, décidé). */
export function dormir(m: Monde): string {
  const h = lireHeure(m.horloge).heure;
  if (h >= 6 && h < REGLAGES.vie.heureCoucher) return `Trop tôt pour dormir (à partir de ${REGLAGES.vie.heureCoucher} h).`;
  m.joueur.dort = true;
  return 'Tu dors…';
}
