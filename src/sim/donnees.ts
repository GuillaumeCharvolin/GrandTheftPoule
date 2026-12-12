// Les données de conception, lues telles quelles (une seule source : docs/donnees/).
// La carte de l'île (ile.json) et les sous-cartes sont dans les mêmes coordonnées (0 à 100).
import ileJson from '../../docs/donnees/cartes/ile.json';
import plaines from '../../docs/donnees/cartes/plaines.json';
import port from '../../docs/donnees/cartes/port.json';
import montagnes from '../../docs/donnees/cartes/montagnes.json';
import comptoir from '../../docs/donnees/cartes/comptoir.json';
import campLac from '../../docs/donnees/cartes/camp-lac.json';
import campMontagne from '../../docs/donnees/cartes/camp-montagne.json';
import campForet from '../../docs/donnees/cartes/camp-foret.json';
import pnjJson from '../../docs/donnees/contenu/pnj.json';
import type { Pt } from './geo';

export interface Riviere { nom: string; largeur: number; points: Pt[] }
interface Zone { id: string; nom: string; type: string; forme: Pt[] }
interface Route { numero?: number; nom: string; points: Pt[] }
interface Lieu { id: string; type: string; nom?: string; x: number; y: number; angle?: number; couleur?: string; /** Creusé dans la roche (la salle du trône) : seule sa porte ouvre sur la montagne. */ creuse?: boolean }
interface Eau { id: string; type: string; nom?: string; cx: number; cy: number; rx: number; ry: number; embouchure?: number; /** Un contour libre (dessiné à l'éditeur) : il remplace l'ellipse. */ forme?: Pt[] }
export interface IleData {
  ile: { cx: number; cy: number; r: number; presquiles: { angle: number; largeur: number; longueur: number }[]; rochers: [number, number][]; plage: [number, number]; /** La côte dessinée à l'éditeur : elle remplace le cercle irrégulier. */ contour?: Pt[] };
  eaux: Eau[]; zones: Zone[]; rivieres: Riviere[]; lieux: Lieu[]; routes: Route[];
}

export interface Batiment {
  nom: string; type: string; x: number; y: number; w?: number; h?: number;
  ref?: string; stade?: number; forme?: Pt[]; chef?: boolean; drapeau?: string;
  travail?: string; dort?: string[];
  /** Creusé dans la roche : la montagne reste infranchissable tout autour, sauf devant la porte. */
  creuse?: boolean;
}
interface Muraille { points: Pt[]; portes?: Pt[]; ouverte?: boolean; epaisseur?: number }
interface SousCarte {
  titre: string; vue: [number, number, number, number]; royaumes?: string[];
  batiments: Batiment[];
  champs?: { nom: string; forme: Pt[] }[]; places?: { nom?: string; forme: Pt[] }[];
  quais?: { nom?: string; forme: Pt[]; sens?: string }[]; douves?: Pt[][];
  murailles?: Muraille[]; fosses?: { nom: string; forme: Pt[] }[]; carrieres?: { nom: string; forme: Pt[] }[];
  clairieres?: Pt[][]; zones_libres?: Pt[][];
  chemins?: { points: Pt[]; sentier?: boolean }[];
  toit?: { nom: string; couleur: string };
  /** Les torches (posées avec l'éditeur de carte ; le jeu les éclairera la nuit, à venir). */
  torches?: Pt[];
}

export const ILE = ileJson as unknown as IleData;

/** Les sous-cartes, avec le nom de l'endroit qu'elles décrivent. */
export const SOUS_CARTES: { id: string; nom: string; royaume?: string; carte: SousCarte }[] = [
  { id: 'plaines', nom: 'Royaume des plaines', royaume: 'plaines', carte: plaines as unknown as SousCarte },
  { id: 'port', nom: 'Royaume portuaire', royaume: 'port', carte: port as unknown as SousCarte },
  { id: 'montagnes', nom: 'Royaume des montagnes', royaume: 'montagnes', carte: montagnes as unknown as SousCarte },
  { id: 'comptoir', nom: 'Le comptoir de la guilde', carte: comptoir as unknown as SousCarte },
  { id: 'camp-lac', nom: 'Le camp du lac', carte: campLac as unknown as SousCarte },
  { id: 'camp-montagne', nom: 'Le camp des montagnes', carte: campMontagne as unknown as SousCarte },
  { id: 'camp-foret', nom: 'Le camp de la forêt', carte: campForet as unknown as SousCarte },
];

/** Un habitant tel que la conception le décrit (contenu/pnj.json). */
export interface Pnj {
  id: string; prenom: string; nom: string; genre: 'H' | 'F'; age: number;
  royaume: 'plaines' | 'port' | 'montagnes' | 'hors'; lieu: string; role: string; grade: string | null;
  maison: string; travail: string | null; conjoint?: string; parents?: string[]; equipe?: string | null;
  richesse: string; oeufs: number; outil: number;
}
export const PNJ = (pnjJson as unknown as { pnj: Pnj[] }).pnj;

/** Les coffres du départ (les trésors, la guilde, les butins) et la poule (contenu/pnj.json). */
interface CoffreDepart { id: string; nom: string; lieu: string; royaume: string; oeufs: number }
export const COFFRES = (pnjJson as unknown as { coffres: CoffreDepart[] }).coffres;
export const LIEUX_DE_TRAVAIL = (pnjJson as unknown as { lieux_de_travail: { id: string; palier: number }[] }).lieux_de_travail;
export const POULE = (pnjJson as unknown as { poule: { tenue_par: string } }).poule;
