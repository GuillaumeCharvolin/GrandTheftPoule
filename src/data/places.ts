// Lieux du village : des emplacements (« spots ») sur la carte où les PNJ se rendent.
// Coordonnées en tuiles, voir villageMap.ts (x = colonne, y = ligne, à partir de 0).

import type { Vec } from '../sim/map';

export interface Place {
  name: string;
  spots: Vec[];
  /** Direction du regard une fois arrivé (ex. gardes dos au mur). */
  facing?: Vec;
}

const S = { x: 0, y: 1 };  // regarde vers le bas (sud)
const N = { x: 0, y: -1 }; // regarde vers le haut (nord)

export const PLACES: Record<string, Place> = {
  plage: { name: 'la plage', spots: [{ x: 6, y: 38 }, { x: 10, y: 38 }, { x: 14, y: 38 }] },
  sortie_est: { name: 'la route de l\'est', spots: [{ x: 63, y: 34 }] },

  place: {
    name: 'la place du village',
    spots: [
      { x: 28, y: 20 }, { x: 30, y: 20 }, { x: 32, y: 20 }, { x: 34, y: 20 },
      { x: 28, y: 22 }, { x: 30, y: 22 }, { x: 32, y: 22 }, { x: 34, y: 22 },
      { x: 29, y: 23 }, { x: 33, y: 23 }, { x: 27, y: 19 }, { x: 35, y: 19 },
      { x: 27, y: 23 }, { x: 35, y: 23 }, { x: 31, y: 23 }, { x: 29, y: 19 },
    ],
  },
  marche: { name: 'l\'étal du marché', spots: [{ x: 31, y: 21 }], facing: S },
  marche_clients: {
    name: 'le marché',
    spots: [{ x: 30, y: 22 }, { x: 32, y: 22 }, { x: 31, y: 23 }, { x: 29, y: 22 }, { x: 33, y: 22 }],
    facing: { x: 0, y: -1 },
  },

  taverne_comptoir: { name: 'le comptoir de la taverne', spots: [{ x: 31, y: 13 }], facing: S },
  taverne: {
    name: 'la taverne',
    spots: [
      { x: 28, y: 14 }, { x: 29, y: 14 }, { x: 30, y: 15 }, { x: 32, y: 15 },
      { x: 33, y: 14 }, { x: 34, y: 14 }, { x: 28, y: 16 }, { x: 30, y: 16 },
      { x: 32, y: 16 }, { x: 34, y: 16 }, { x: 29, y: 15 }, { x: 33, y: 15 },
    ],
  },
  maison_taverne: { name: 'la chambre de la taverne', spots: [{ x: 28, y: 13 }, { x: 34, y: 13 }] },

  chateau_trone: { name: 'le trône', spots: [{ x: 50, y: 5 }], facing: S },
  chateau_salle: {
    name: 'la grande salle du château',
    spots: [
      { x: 46, y: 6 }, { x: 48, y: 6 }, { x: 52, y: 6 }, { x: 54, y: 6 },
      { x: 46, y: 8 }, { x: 48, y: 8 }, { x: 52, y: 8 }, { x: 54, y: 8 },
    ],
    facing: N, // tournés vers le trône : qui est dans la salle voit le roi
  },
  maison_chateau: { name: 'les chambres du château', spots: [{ x: 45, y: 5 }, { x: 47, y: 5 }, { x: 53, y: 5 }, { x: 55, y: 5 }] },
  tresor: { name: 'le trésor', spots: [{ x: 51, y: 6 }] },
  cour: {
    name: 'la cour du château',
    spots: [{ x: 43, y: 11 }, { x: 50, y: 12 }, { x: 49, y: 13 }, { x: 42, y: 13 }, { x: 51, y: 11 }],
  },
  /** Le cachot : une cellule fermée dans la cour (on y est conduit, on en sort libéré). */
  cachot: { name: 'le cachot', spots: [{ x: 46, y: 12 }, { x: 47, y: 13 }, { x: 47, y: 12 }, { x: 46, y: 13 }] },
  sortie_cachot: { name: 'devant le cachot', spots: [{ x: 46, y: 10 }] },
  poste_porte: {
    name: 'la porte du château',
    spots: [{ x: 49, y: 16 }, { x: 52, y: 16 }, { x: 48, y: 16 }, { x: 53, y: 16 }],
    facing: S,
  },
  maison_caserne: {
    name: 'la caserne',
    spots: [
      { x: 54, y: 12 }, { x: 55, y: 12 }, { x: 56, y: 12 }, { x: 57, y: 12 },
      { x: 54, y: 13 }, { x: 55, y: 13 }, { x: 56, y: 13 }, { x: 57, y: 13 },
    ],
  },

  maison_herboristerie: { name: 'la maison de Mahaut et Arnaud', spots: [{ x: 38, y: 20 }, { x: 41, y: 20 }, { x: 41, y: 22 }] },
  maison_baudouin: { name: 'la maison de Baudouin', spots: [{ x: 21, y: 18 }, { x: 23, y: 18 }, { x: 22, y: 20 }] },
  ferme_josse: { name: 'la ferme de Josse', spots: [{ x: 9, y: 22 }, { x: 11, y: 22 }] },
  ferme_raoul: { name: 'la ferme de Raoul', spots: [{ x: 15, y: 16 }] },
  cabane_enguerrand: { name: 'la cabane d\'Enguerrand', spots: [{ x: 20, y: 10 }] },
  cabane_fulbert: { name: 'la cabane de Fulbert', spots: [{ x: 51, y: 36 }, { x: 53, y: 37 }] },

  champs: {
    name: 'les champs',
    spots: [{ x: 4, y: 26 }, { x: 8, y: 27 }, { x: 12, y: 26 }, { x: 16, y: 28 }, { x: 6, y: 30 }, { x: 10, y: 31 }],
  },
  foret: { name: 'la lisière de la forêt', spots: [{ x: 3, y: 12 }, { x: 12, y: 12 }, { x: 16, y: 12 }, { x: 5, y: 12 }], facing: { x: 0, y: -1 } },
  marais_salants: { name: 'les marais salants', spots: [{ x: 35, y: 36 }, { x: 39, y: 37 }, { x: 43, y: 36 }, { x: 46, y: 37 }] },
};

/** Tournée de la collecte de l'impôt (jour 1) : devant chaque maison. */
export const TOURNEE_IMPOT: Vec[] = [
  { x: 50, y: 18 }, { x: 31, y: 18 }, { x: 36, y: 21 }, { x: 26, y: 21 },
  { x: 16, y: 19 }, { x: 10, y: 19 }, { x: 21, y: 13 }, { x: 31, y: 24 },
  { x: 58, y: 29 }, { x: 52, y: 34 }, { x: 58, y: 29 }, { x: 50, y: 17 },
];

/** Ronde des gardes en patrouille, côté village (sans le pont). */
export const RONDE_VILLAGE: Vec[] = [
  { x: 50, y: 18 }, { x: 34, y: 21 }, { x: 31, y: 26 }, { x: 16, y: 19 }, { x: 21, y: 13 }, { x: 34, y: 21 }, { x: 50, y: 22 },
];

/** Ronde des gardes en patrouille, par le pont et les marais (une heure sur trois environ). */
export const RONDE: Vec[] = [
  { x: 50, y: 18 }, { x: 34, y: 21 }, { x: 31, y: 26 }, { x: 58, y: 28 },
  { x: 58, y: 33 }, { x: 45, y: 34 }, { x: 58, y: 33 }, { x: 58, y: 28 }, { x: 50, y: 22 },
];
