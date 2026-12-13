// Les données de conception, lues telles quelles (une seule source : docs/donnees/).
// La carte (carte.json) : une seule carte simple, retouchée avec l'éditeur (décidé avec l'utilisateur, déc. 2026 : docs/audit-carte.md).
import carteJson from '../../docs/donnees/cartes/carte.json';
import pnjJson from '../../docs/donnees/contenu/pnj.json';
import type { Pt } from './geo';

export interface Riviere { nom?: string; largeur: number; points: Pt[] }
/** Les sortes de zones du sol (montagne : roche infranchissable hors des passages ; plage : du sable ; rochers : infranchissables). */
export const SORTES_ZONE = ['montagne', 'prairie', 'foret', 'foret_colline', 'foret_dense', 'marais', 'champs', 'plage', 'rochers'] as const;
/** `cachee` (déc. 2026) : une sous-zone qu'aucun panneau ne révèle ; on la découvre en y entrant. */
export interface Zone { type: string; nom?: string; forme: Pt[]; cachee?: boolean }
/** À qui peut appartenir une région (ce qui est dedans lui appartient) : un royaume, le comptoir, un camp de bandits. */
export const PROPRIETAIRES = ['plaines', 'port', 'montagnes', 'comptoir', 'camp-lac', 'camp-montagne', 'camp-foret'] as const;
export interface Region { nom: string; appartient?: string; toit?: string; forme: Pt[]; cachee?: boolean }
/** Sentier, chemin, route : plus large, plus rapide (REGLAGES.vitesseChemins). Le nom d'une route sert aux panneaux. */
export const NIVEAUX = ['sentier', 'chemin', 'route'] as const;
export type Niveau = (typeof NIVEAUX)[number];
export interface Chemin { niveau: Niveau; nom?: string; points: Pt[] }
/** « libre » : ni arbre, ni roche, et le sous-bois s'ouvre en clairière (un passage dans la montagne, une clairière en forêt, une cour sans arbres). */
export const SORTES_PARCELLE = ['champ', 'place', 'quai', 'fosse', 'carriere', 'libre'] as const;
export interface ParcelleCarte { sorte: (typeof SORTES_PARCELLE)[number]; nom?: string; forme: Pt[] }
export interface Muraille { points: Pt[]; portes?: Pt[]; ouverte?: boolean; epaisseur?: number }
export interface Pont { x: number; y: number; angle: number }

export interface Batiment {
  nom?: string; type: string; x: number; y: number; w?: number; h?: number; forme?: Pt[];
  /** Le lien vers contenu/pnj.json (une maison, un lieu de travail). */
  ref?: string;
  /** Le palier de départ d'une maison. */ stade?: number;
  /** Qui y dort (les bandits). */ dort?: string[];
  /** Ce qu'on y fait (la coupe, une bergerie, un coin d'herbes…). */ travail?: string;
  chef?: boolean;
  /** Le côté de la porte (s : en bas, e : à droite, o : à gauche, n : en haut) ; sans lui, du côté du chemin le plus proche. En 3/4 (décidé), plutôt en bas. */
  porte?: 's' | 'e' | 'o' | 'n';
  /** Creusé dans la roche : la montagne reste infranchissable tout autour, sauf devant la porte. */
  creuse?: boolean;
  /** Un antre « énervé » : les monstres en sortent plus souvent. */
  enerve?: boolean;
}

/** La carte de l'île. */
export interface Carte {
  /** Le point de départ du joueur (la plage d'arrivée). */
  depart: Pt;
  contour: Pt[];
  /** Les lacs : des trous dans l'île (de l'eau douce). */
  lacs: { nom?: string; forme: Pt[] }[];
  rivieres: Riviere[]; ponts: Pont[]; zones: Zone[]; regions: Region[]; chemins: Chemin[];
  parcelles: ParcelleCarte[]; murailles: Muraille[]; batiments: Batiment[];
  /** Les torches (le jeu les éclairera la nuit, à venir). */
  torches?: Pt[];
  /** Pour l'éditeur seulement : les choses nommées que l'utilisateur veut voir apparaître (le jeu les ignore). */
  choses_a_placer?: unknown[];
}
export const CARTE = carteJson as unknown as Carte;

/** Un habitant tel que la conception le décrit (contenu/pnj.json). */
export interface Pnj {
  id: string; prenom: string; nom: string; genre: 'H' | 'F'; age: number;
  /** Son royaume (un de la carte), ou « hors » (le comptoir de la guilde). */ royaume: string; lieu: string; role: string; grade: string | null;
  maison: string; travail: string | null; /** Le conjoint au départ (ensuite : `fiche.conjoint`). */ conjoint?: string; parents?: string[]; equipe?: string | null;
  richesse: string; oeufs: number; outil: number;
}
export const PNJ = (pnjJson as unknown as { pnj: Pnj[] }).pnj;

/** Les coffres du départ (les trésors, la guilde, les butins) et la poule (contenu/pnj.json). */
interface CoffreDepart { id: string; nom: string; lieu: string; royaume: string; oeufs: number }
export const COFFRES = (pnjJson as unknown as { coffres: CoffreDepart[] }).coffres;
export const LIEUX_DE_TRAVAIL = (pnjJson as unknown as { lieux_de_travail: { id: string; palier: number }[] }).lieux_de_travail;
export const POULE = (pnjJson as unknown as { poule: { tenue_par: string } }).poule;
