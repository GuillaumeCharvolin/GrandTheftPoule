// Graphismes provisoires, dessinés par code (aucun fichier image).

import Phaser from 'phaser';
import type { GridMap, TileKind } from '../sim/map';
import type { ClassId } from '../sim/character';
import type { Insigne } from '../sim/charges';
import { hash01 } from '../sim/rng';

export const TILE = 32;

const TILE_COLORS: Record<TileKind, string> = {
  herbe: '#5b8c3a', arbre: '#5b8c3a', mur: '#6b4a2b', plancher: '#a07850', porte: '#4a2f18',
  cour: '#8f7a55', chemin: '#b39a6b', champ: '#d4b44a', eau: '#3a6fb0', pont: '#8a5a2b',
  sable: '#e3cf93', sel: '#e4e9ec',
};

/** Dessine toute la carte dans un canvas (une seule image pour tout le décor). */
export function drawMapCanvas(map: GridMap): HTMLCanvasElement {
  const canvas = document.createElement('canvas');
  canvas.width = map.width * TILE;
  canvas.height = map.height * TILE;
  const ctx = canvas.getContext('2d')!;

  for (let y = 0; y < map.height; y++) {
    for (let x = 0; x < map.width; x++) {
      const kind = map.tile(x, y);
      const px = x * TILE, py = y * TILE;
      const r = (k: string) => hash01(`${x},${y},${k}`);
      ctx.fillStyle = TILE_COLORS[kind];
      ctx.fillRect(px, py, TILE, TILE);

      switch (kind) {
        case 'herbe':
          ctx.fillStyle = '#4f7d31';
          for (let i = 0; i < 4; i++) ctx.fillRect(px + r(`a${i}`) * 28, py + r(`b${i}`) * 28, 2, 3);
          break;
        case 'arbre':
          ctx.fillStyle = '#4a2f18';
          ctx.fillRect(px + 13, py + 18, 6, 12);
          ctx.fillStyle = r('t') < 0.5 ? '#2f5d22' : '#356a27';
          ctx.beginPath();
          ctx.arc(px + 16, py + 13, 12, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = '#3f7a2e';
          ctx.beginPath();
          ctx.arc(px + 12, py + 10, 5, 0, Math.PI * 2);
          ctx.fill();
          break;
        case 'mur':
          ctx.fillStyle = '#573b21';
          for (let i = 0; i < 4; i++) ctx.fillRect(px + i * 8, py, 1, TILE);
          ctx.fillRect(px, py + TILE - 3, TILE, 3);
          break;
        case 'plancher':
          ctx.fillStyle = '#8c6843';
          for (let i = 1; i < 4; i++) ctx.fillRect(px, py + i * 8, TILE, 1);
          break;
        case 'porte':
          ctx.fillStyle = '#6b4424';
          ctx.fillRect(px + 4, py + 2, 24, 28);
          ctx.fillStyle = '#d9b44a';
          ctx.fillRect(px + 22, py + 16, 3, 3);
          break;
        case 'cour':
        case 'chemin':
          ctx.fillStyle = kind === 'cour' ? '#7f6b48' : '#a3895c';
          for (let i = 0; i < 3; i++) ctx.fillRect(px + r(`c${i}`) * 28, py + r(`d${i}`) * 28, 3, 2);
          break;
        case 'champ':
          ctx.fillStyle = '#b8962f';
          for (let i = 0; i < 4; i++) ctx.fillRect(px + 2 + i * 8, py + 2, 2, 28);
          break;
        case 'eau':
          ctx.fillStyle = '#5b8fd0';
          ctx.fillRect(px + r('w') * 20, py + 8 + r('v') * 6, 10, 2);
          ctx.fillRect(px + r('x') * 20, py + 20 + r('u') * 6, 8, 2);
          break;
        case 'pont':
          ctx.fillStyle = '#6e4520';
          for (let i = 0; i < 4; i++) ctx.fillRect(px, py + i * 8, TILE, 2);
          ctx.fillStyle = '#4a2f18';
          ctx.fillRect(px, py, 3, TILE);
          ctx.fillRect(px + TILE - 3, py, 3, TILE);
          break;
        case 'sable':
          ctx.fillStyle = '#d1bb7a';
          for (let i = 0; i < 3; i++) ctx.fillRect(px + r(`s${i}`) * 28, py + r(`t${i}`) * 28, 2, 2);
          break;
        case 'sel':
          ctx.strokeStyle = '#b9c3c8';
          ctx.strokeRect(px + 1.5, py + 1.5, TILE - 3, TILE - 3);
          ctx.fillStyle = '#ffffff';
          ctx.fillRect(px + 8 + r('e') * 12, py + 8 + r('f') * 12, 4, 3);
          break;
      }
    }
  }
  return canvas;
}

interface Look {
  tunic: number;
  hat: 'couronne' | 'diademe' | 'beret' | 'casque' | 'casquette' | 'capuche' | 'calot' | 'paille' | 'bonnet' | 'foulard' | 'chapeau' | 'aucun';
  hatColor: number;
}

export const LOOKS: Record<ClassId, Look> = {
  courtisan: { tunic: 0x6a3d9a, hat: 'beret', hatColor: 0x3f2160 },
  garde: { tunic: 0x2f5aa8, hat: 'casque', hatColor: 0xa9b2bb },
  fermier: { tunic: 0x9c7a4a, hat: 'paille', hatColor: 0xe8c95a },
  bucheron: { tunic: 0x4b6b2f, hat: 'bonnet', hatColor: 0xb3332b },
  saunier: { tunic: 0xbfc7cc, hat: 'foulard', hatColor: 0xf7f7f2 },
  marchand: { tunic: 0xd9822b, hat: 'chapeau', hatColor: 0x5a3a1e },
  'sans-metier': { tunic: 0x2a9d8f, hat: 'aucun', hatColor: 0 },
};

/**
 * Texture d'un personnage : son métier (tenue, chapeau) + les insignes de ses charges.
 * Créée à la demande et mise en cache (24 × 36 pixels, pieds en bas).
 */
export interface Appearance { skin: number; hair: number; long: boolean; beard: boolean; belt?: number; fem?: boolean }

/** De face (il regarde vers le bas), de profil (vers la droite ; retourné pour la gauche), de dos. */
export type View = 'face' | 'profil' | 'dos';

export function characterTexture(scene: Phaser.Scene, cls: ClassId, insignes: Insigne[], ap: Appearance = { skin: 0xf1c9a0, hair: 0x4a2f18, long: false, beard: false }, view: View = 'face'): string {
  const key = `perso_${cls}${insignes.length ? '_' + [...insignes].sort().join('_') : ''}_${ap.skin}_${ap.hair}_${ap.long ? 'l' : 'c'}_${ap.beard ? 'b' : 'n'}_${ap.belt ?? 'x'}_${ap.fem ? 'f' : 'h'}_${view}`;
  if (scene.textures.exists(key)) return key;
  const look = LOOKS[cls];
  const tunic = insignes.includes('couronne') ? 0x8b1e2d : look.tunic;
  const g = scene.add.graphics();
  g.translateCanvas(0, 4); // laisse de la place au-dessus pour les couronnes
  // Ombre
  g.fillStyle(0x000000, 0.25);
  g.fillEllipse(12, 30, 18, 5);
  // Jambes (une femme porte une robe longue : on ne voit que les pieds)
  g.fillStyle(0x3b2a1a);
  if (ap.fem) {
    g.fillRect(8, 28, 3, 2);
    g.fillRect(13, 28, 3, 2);
  } else if (view === 'profil') {
    g.fillRect(9, 23, 5, 7);
  } else {
    g.fillRect(7, 23, 4, 7);
    g.fillRect(13, 23, 4, 7);
  }
  // Cheveux longs : ils tombent derrière les épaules (de dos, ils couvrent le haut du dos).
  if (ap.long) {
    g.fillStyle(ap.hair);
    g.fillRoundedRect(5, 5, 14, view === 'dos' ? 14 : 12, 3);
  }
  // Tunique, ou robe (plus longue, évasée).
  g.fillStyle(tunic);
  g.fillRoundedRect(4, 12, 16, 13, 3);
  if (ap.fem) {
    g.fillTriangle(3, 28.5, 21, 28.5, 12, 14);
    g.fillRect(5, 20, 14, 8.5);
    g.fillStyle(0x000000, 0.25); // l'ourlet
    g.fillRect(3, 27, 18, 1.5);
  }
  // Ceinture : la couleur du foyer (ceux qui vivent sous le même toit portent la même).
  if (ap.belt !== undefined) {
    g.fillStyle(ap.belt);
    g.fillRect(4, 19, 16, 2);
  }
  // Tête
  g.fillStyle(ap.skin);
  g.fillCircle(12, 8, 6);
  if (view === 'dos') {
    // De dos : les cheveux couvrent toute la tête (pas de visage).
    g.fillStyle(ap.hair);
    g.fillCircle(12, 8, 6);
  } else {
    g.fillStyle(ap.hair);
    g.fillEllipse(12, 4, 13, 6);
  }
  // Mèches sur les côtés du visage (dessinées avant le couvre-chef, qui passe par-dessus) ; cheveux longs jusque sur les épaules.
  g.fillStyle(ap.hair);
  if (view === 'profil') {
    g.fillRect(6, 4, 4, ap.long ? 13 : 7); // l'arrière de la tête
  } else if (ap.long) {
    g.fillRect(5, 5, 3, 12);
    g.fillRect(16, 5, 3, 12);
  } else {
    g.fillRect(6, 6, 2, 4);
    g.fillRect(16, 6, 2, 4);
  }
  // Couvre-chef : la couronne remplace le chapeau du métier.
  if (insignes.includes('couronne')) drawHat(g, { tunic: 0, hat: 'couronne', hatColor: 0xf2c230 }, ap, view);
  else drawHat(g, look, ap, view);
  // Le visage : deux yeux de face, un œil et le nez de profil, rien de dos.
  g.fillStyle(0x2a1a10);
  if (view === 'face') {
    g.fillRect(9, 8, 2, 2);
    g.fillRect(13, 8, 2, 2);
  } else if (view === 'profil') {
    g.fillRect(14, 8, 2, 2);
    g.fillStyle(ap.skin);
    g.fillRect(17, 9, 2, 2); // le nez
  }
  // Barbe
  if (ap.beard && view !== 'dos') {
    g.fillStyle(ap.hair);
    if (view === 'face') g.fillEllipse(12, 12.5, 9, 4);
    else g.fillEllipse(14, 12.5, 7, 4);
  }
  // Panache rouge du capitaine, sur le casque.
  if (insignes.includes('panache')) {
    g.fillStyle(0xd03030);
    g.fillEllipse(12, -2, 4, 8);
    g.fillEllipse(14, -4, 4, 6);
  }
  // Tablier blanc du tavernier (on le voit de face et de profil).
  if (insignes.includes('tablier') && view !== 'dos') {
    g.fillStyle(0xf0eee6);
    g.fillRect(view === 'face' ? 7 : 11, 15, view === 'face' ? 10 : 7, 10);
  }
  // Sacoche du collecteur (cuir et boucle dorée), à la hanche.
  if (insignes.includes('sacoche')) {
    g.fillStyle(0x5a3a1e);
    g.fillRoundedRect(15, 18, 7, 7, 2);
    g.fillStyle(0xf2c230);
    g.fillRect(17, 20, 3, 2);
  }
  g.generateTexture(key, 24, 36);
  g.destroy();
  return key;
}

/** Repère du regard : petit triangle blanc. */
export function makeCharacterTextures(scene: Phaser.Scene): void {
  const f = scene.add.graphics();
  f.fillStyle(0xffffff, 0.85);
  f.fillTriangle(0, 0, 8, 4, 0, 8);
  f.generateTexture('regard', 8, 8);
  f.destroy();
}

function drawHat(g: Phaser.GameObjects.Graphics, look: Look, ap: Appearance, view: View = 'face'): void {
  // De dos, pas d'ouverture sur le visage ; de profil, elle est décalée vers l'avant.
  const faceX = view === 'profil' ? 11 : 8;
  const c = look.hatColor;
  g.fillStyle(c);
  switch (look.hat) {
    case 'couronne':
      g.fillRect(6, 1, 12, 4);
      g.fillTriangle(6, 1, 8, -3, 10, 1);
      g.fillTriangle(10, 1, 12, -4, 14, 1);
      g.fillTriangle(14, 1, 16, -3, 18, 1);
      break;
    case 'diademe':
      g.fillRect(7, 2, 10, 2);
      g.fillCircle(12, 2, 2);
      break;
    case 'beret':
      g.fillEllipse(12, 3, 16, 6);
      g.fillStyle(0xffffff);
      g.fillRect(16, 0, 2, 4);
      break;
    case 'casque':
      g.fillCircle(12, 6, 7);
      if (view !== 'dos') {
        g.fillStyle(ap.skin);
        g.fillRect(faceX, 7, 8, 5);
      }
      break;
    case 'casquette':
      g.fillEllipse(12, 3, 13, 6);
      g.fillStyle(0xd93b3b);
      g.fillRect(15, -1, 2, 4);
      break;
    case 'capuche':
      g.fillCircle(12, 6, 8);
      if (view !== 'dos') {
        g.fillStyle(ap.skin);
        g.fillCircle(view === 'profil' ? 14 : 12, 9, 4);
      }
      break;
    case 'calot':
      g.fillRect(7, 1, 10, 4);
      break;
    case 'paille':
      g.fillEllipse(12, 4, 22, 6);
      g.fillRect(8, 0, 8, 4);
      break;
    case 'bonnet':
      g.fillCircle(12, 3, 6);
      g.fillStyle(0xffffff);
      g.fillCircle(12, -2, 2);
      break;
    case 'foulard':
      g.fillRect(6, 2, 12, 4);
      break;
    case 'chapeau':
      g.fillEllipse(12, 4, 22, 5);
      g.fillRect(7, -1, 10, 5);
      break;
    case 'aucun':
      break; // les cheveux suffisent
  }
}

/** Petites icônes d'objets (16 × 16), dessinées par code. */
export function makeItemTextures(scene: Phaser.Scene): void {
  const draw = (key: string, fn: (g: Phaser.GameObjects.Graphics) => void) => {
    const g = scene.add.graphics();
    fn(g);
    g.generateTexture(key, 16, 16);
    g.destroy();
  };
  draw('obj_or', (g) => {
    g.fillStyle(0xb8860b); g.fillEllipse(8, 11, 12, 6);
    g.fillStyle(0xf2c230); g.fillEllipse(8, 9, 12, 6); g.fillEllipse(6, 6, 8, 4);
  });
  draw('obj_pain', (g) => { g.fillStyle(0xc68642); g.fillEllipse(8, 9, 14, 8); g.fillStyle(0xe0a96d); g.fillRect(4, 7, 8, 1); });
  draw('obj_biere', (g) => { g.fillStyle(0x8b5a2b); g.fillRect(4, 4, 8, 10); g.fillStyle(0xf5f5dc); g.fillRect(4, 3, 8, 3); g.fillStyle(0x8b5a2b); g.fillRect(12, 6, 2, 5); });
  draw('obj_dague', (g) => { g.fillStyle(0xd0d6dc); g.fillTriangle(8, 0, 10, 10, 6, 10); g.fillStyle(0x5a3a1e); g.fillRect(4, 10, 8, 2); g.fillRect(7, 12, 2, 4); });
  draw('obj_epee', (g) => { g.fillStyle(0xd0d6dc); g.fillRect(7, 0, 3, 11); g.fillStyle(0x5a3a1e); g.fillRect(3, 11, 11, 2); g.fillRect(7, 13, 3, 3); });
  draw('obj_coffre', (g) => { g.fillStyle(0x6b4424); g.fillRect(1, 4, 14, 11); g.fillStyle(0x8b5a2b); g.fillRect(1, 4, 14, 4); g.fillStyle(0xd9b44a); g.fillRect(7, 7, 2, 3); g.fillRect(1, 8, 14, 1); });
  // Le trésor de la couronne : rouge royal cerclé d'or, une couronne sur le couvercle.
  draw('obj_tresor', (g) => {
    g.fillStyle(0x6e1a26); g.fillRect(1, 6, 14, 9);
    g.fillStyle(0x9b2a3a); g.fillRect(1, 4, 14, 4);
    g.fillStyle(0xd9b44a);
    g.fillRect(1, 4, 14, 1); g.fillRect(1, 8, 14, 1); g.fillRect(1, 14, 14, 1);
    g.fillRect(2, 4, 1, 11); g.fillRect(13, 4, 1, 11);
    g.fillRect(7, 9, 2, 3);
    g.fillStyle(0xf2c230);
    g.fillRect(5, 2, 6, 2);
    g.fillTriangle(5, 2, 5.5, 0, 6.5, 2); g.fillTriangle(7, 2, 8, -0.5, 9, 2); g.fillTriangle(9.5, 2, 10.5, 0, 11, 2);
    g.fillStyle(0xffffff); g.fillRect(4, 5, 1, 1); // un éclat
  });
  draw('obj_poule', (g) => { g.fillStyle(0xffffff); g.fillEllipse(8, 10, 10, 8); g.fillCircle(12, 6, 3); g.fillStyle(0xd93b3b); g.fillRect(12, 2, 2, 2); g.fillStyle(0xf2a830); g.fillTriangle(14, 6, 16, 7, 14, 8); });
}

/** Icônes des bulles vues de loin (12 × 12). */
export function makeBubbleIcons(scene: Phaser.Scene): void {
  const bg = scene.add.graphics();
  bg.fillStyle(0xfffbe8);
  bg.fillRoundedRect(0, 0, 16, 14, 4);
  bg.fillTriangle(5, 13, 11, 13, 8, 17);
  bg.generateTexture('ic_bg', 16, 18);
  bg.destroy();
  const draw = (key: string, fn: (g: Phaser.GameObjects.Graphics) => void) => {
    const g = scene.add.graphics();
    fn(g);
    g.generateTexture(`ic_${key}`, 12, 12);
    g.destroy();
  };
  draw('impot', (g) => { g.fillStyle(0xb8860b); g.fillCircle(6, 6, 5); g.fillStyle(0xf2c230); g.fillCircle(6, 6, 4); g.fillStyle(0xb8860b); g.fillRect(5, 3, 2, 6); });
  draw('escorte', (g) => { g.fillStyle(0x2f5aa8); g.fillTriangle(1, 1, 11, 1, 6, 11); g.fillRect(1, 1, 10, 5); g.fillStyle(0xa9b2bb); g.fillRect(5, 2, 2, 7); });
  draw('poste', (g) => { g.fillStyle(0x8a8f96); g.fillRect(5, 0, 2, 8); g.fillStyle(0x5a3a1e); g.fillRect(2, 8, 8, 2); g.fillRect(5, 10, 2, 2); });
  draw('charge', (g) => { g.fillStyle(0xf2c230); g.fillRect(1, 6, 10, 4); g.fillTriangle(1, 6, 3, 1, 5, 6); g.fillTriangle(4, 6, 6, 0, 8, 6); g.fillTriangle(7, 6, 9, 1, 11, 6); });
  draw('message', (g) => { g.fillStyle(0xf5efe0); g.fillRect(0, 2, 12, 8); g.lineStyle(1, 0x8b5a2b); g.strokeRect(0.5, 2.5, 11, 7); g.lineBetween(0, 2, 6, 7); g.lineBetween(12, 2, 6, 7); });
  // Les cœurs (l'avis sur le joueur monte) et le cœur brisé (il baisse).
  const heart = (g: Phaser.GameObjects.Graphics, color: number) => {
    g.fillStyle(color);
    g.fillCircle(3.5, 4, 3); g.fillCircle(8.5, 4, 3); g.fillTriangle(0.6, 5, 11.4, 5, 6, 11.5);
  };
  draw('coeur', (g) => heart(g, 0xe0245e));
  // Le cœur brisé : deux moitiés rouge sombre, fendues en zigzag et un peu écartées.
  draw('coeur_brise', (g) => {
    const zig = [[6, 3], [4.9, 5.4], [6.7, 7.4], [5.3, 9.4], [6, 11.5]];
    const left = [[6, 11.5], [1.4, 6.8], [0.4, 4.8], [0.6, 2.8], [1.7, 1.3], [3.4, 0.7], [5, 1.3]];
    const right = left.map(([a, b]) => [12 - a, b]);
    const half = (out: number[][], dx: number, dy: number) =>
      g.fillPoints([...out, ...zig].map(([a, b]) => ({ x: a + dx, y: b + dy })) as Phaser.Math.Vector2[], true);
    g.fillStyle(0xa3203f);
    half(left, -0.6, 0.3);
    half(right, 0.6, -0.3);
  });
  // L'œil : ceux qui te verraient (jaune), ou qui t'ont vu commettre un crime (rouge).
  const eye = (g: Phaser.GameObjects.Graphics, color: number) => {
    g.fillStyle(color);
    g.fillEllipse(6, 6, 12, 7);
    g.fillStyle(0x1a1a1a);
    g.fillCircle(6, 6, 2.2);
    g.fillStyle(0xffffff);
    g.fillRect(6, 4.5, 1, 1);
  };
  draw('oeil', (g) => eye(g, 0xfff1a8));
  draw('oeil_rouge', (g) => eye(g, 0xff6a5a));
  draw('oui', (g) => { g.lineStyle(3, 0x2e9e44); g.lineBetween(1, 6, 5, 10); g.lineBetween(5, 10, 11, 2); });
  draw('non', (g) => { g.lineStyle(3, 0xd03030); g.lineBetween(2, 2, 10, 10); g.lineBetween(10, 2, 2, 10); });
  draw('rumeur', (g) => { g.fillStyle(0x6b5a3a); g.fillCircle(2, 6, 1.5); g.fillCircle(6, 6, 1.5); g.fillCircle(10, 6, 1.5); });
  draw('alerte', (g) => { g.fillStyle(0xd03030); g.fillRect(5, 0, 3, 8); g.fillRect(5, 9, 3, 3); });
}

/** Portes ouvertes / fermées (32 × 32), posées par-dessus la carte. */
export function makeDoorTextures(scene: Phaser.Scene): void {
  const closed = scene.add.graphics();
  closed.fillStyle(0x4a2f18); closed.fillRect(0, 0, 32, 32);
  closed.fillStyle(0x6b4424); closed.fillRect(4, 2, 24, 28);
  closed.fillStyle(0x4a2f18); for (let i = 1; i < 4; i++) closed.fillRect(4 + i * 6, 2, 1, 28);
  closed.fillStyle(0x2a2a2a); closed.fillRect(20, 14, 5, 5);
  closed.fillStyle(0xd9b44a); closed.fillRect(21, 15, 3, 3);
  closed.generateTexture('porte_fermee', 32, 32);
  closed.destroy();
  const open = scene.add.graphics();
  open.fillStyle(0x4a2f18); open.fillRect(0, 0, 32, 32);
  open.fillStyle(0x1e140c); open.fillRect(4, 2, 24, 28);
  open.fillStyle(0xa07850); open.fillRect(6, 24, 20, 6);
  open.fillStyle(0x6b4424); open.fillRect(4, 2, 5, 28);
  open.generateTexture('porte_ouverte', 32, 32);
  open.destroy();
}
