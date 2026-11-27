// Les bâtiments et leurs portes.
// Règle (Q46) : on n'entre dans un bâtiment que si quelqu'un d'éveillé est à l'intérieur ;
// la nuit, les portes sont fermées. On peut toujours sortir.

import type { Character } from './character';
import type { GridMap, Vec } from './map';
import { isAsleep } from './perception';

export interface Building {
  id: number;
  tiles: Set<string>;
  doors: Vec[];
}

const key = (x: number, y: number) => `${x},${y}`;

/** Repère les bâtiments : les pièces au plancher reliées à une porte. */
export function findBuildings(map: GridMap): { buildings: Building[]; byTile: Map<string, Building>; byDoor: Map<string, Building> } {
  const buildings: Building[] = [];
  const byTile = new Map<string, Building>();
  const byDoor = new Map<string, Building>();
  for (let y = 0; y < map.height; y++) {
    for (let x = 0; x < map.width; x++) {
      if (map.tile(x, y) !== 'porte') continue;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const nx = x + dx, ny = y + dy;
        if (map.tile(nx, ny) !== 'plancher') continue;
        let b = byTile.get(key(nx, ny));
        if (!b) {
          b = { id: buildings.length, tiles: new Set(), doors: [] };
          buildings.push(b);
          const stack = [[nx, ny]];
          while (stack.length) {
            const [cx, cy] = stack.pop()!;
            const k = key(cx, cy);
            if (b.tiles.has(k) || map.tile(cx, cy) !== 'plancher') continue;
            b.tiles.add(k);
            byTile.set(k, b);
            stack.push([cx + 1, cy], [cx - 1, cy], [cx, cy + 1], [cx, cy - 1]);
          }
        }
        b.doors.push({ x, y });
        byDoor.set(key(x, y), b);
      }
    }
  }
  return { buildings, byTile, byDoor };
}

export function inBuilding(b: Building, p: Vec): boolean {
  return b.tiles.has(key(Math.floor(p.x), Math.floor(p.y)));
}

/** La porte de ce bâtiment est-elle ouverte pour quelqu'un qui vient du dehors ? */
export function doorOpen(b: Building, people: Character[], hour: number, t: number): boolean {
  if (hour >= 22 || hour < 6) return false; // la nuit, c'est fermé
  return people.some((c) => !c.isPlayer && c.alive && !c.offmap && !isAsleep(c) &&
    (c.koUntil === undefined || t >= c.koUntil) && inBuilding(b, c.pos));
}

export { key as tileKey };
