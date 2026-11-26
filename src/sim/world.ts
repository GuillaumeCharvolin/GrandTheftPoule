// L'état complet du monde et la boucle de simulation.

import { Clock } from './time';
import { GridMap, type Vec } from './map';
import { makeCharacter, type Character } from './character';
import { updateNpc } from './npc';
import { VILLAGE_MAP } from '../data/villageMap';
import { PLACES } from '../data/places';
import { VILLAGERS } from '../data/villagers';

/** Pas de simulation fixe, en secondes. */
export const SIM_STEP = 1 / 20;

export interface PlayerIntent {
  /** Direction voulue, composantes entre -1 et 1. */
  move: Vec;
}

export class World {
  readonly clock: Clock;
  readonly map: GridMap;
  readonly characters: Character[] = [];
  readonly player: Character;
  intent: PlayerIntent = { move: { x: 0, y: 0 } };

  /** Réservation des emplacements : lieu → (index du spot → id du personnage). */
  private spotOwners = new Map<string, Map<number, string>>();
  private accumulator = 0;

  constructor(opts: { startDay?: number; startHour?: number } = {}) {
    this.clock = new Clock(opts.startDay ?? 1, opts.startHour ?? 6);
    this.map = new GridMap(VILLAGE_MAP);

    for (const v of VILLAGERS) {
      const home = PLACES[v.home];
      const c = makeCharacter({ ...v, pos: home.spots[0] });
      this.characters.push(c);
      // Chaque PNJ démarre directement à l'endroit où sa routine le place.
      updateNpc(this, c, 0, true);
    }

    this.player = makeCharacter({
      id: 'joueur', name: 'Toi', cls: 'etranger', rank: 'etranger', home: 'plage',
      isPlayer: true, pos: { x: 10, y: 38 }, gold: 0,
    });
    this.player.facing = { x: 0, y: -1 };
    this.characters.push(this.player);
  }

  get npcs(): Character[] {
    return this.characters.filter((c) => !c.isPlayer);
  }

  byId(id: string): Character | undefined {
    return this.characters.find((c) => c.id === id);
  }

  /** Avance la simulation de `dt` secondes réelles, par pas fixes. */
  update(dt: number): void {
    this.accumulator += dt;
    while (this.accumulator >= SIM_STEP) {
      this.step(SIM_STEP);
      this.accumulator -= SIM_STEP;
    }
  }

  step(dt: number): void {
    this.clock.advance(dt);
    for (const c of this.characters) {
      if (c.isPlayer) this.movePlayer(c, dt);
      else updateNpc(this, c, dt);
    }
  }

  /** Réserve un emplacement libre dans un lieu pour ce personnage. */
  claimSpot(place: string, charId: string): Vec {
    const spots = PLACES[place].spots;
    let owners = this.spotOwners.get(place);
    if (!owners) {
      owners = new Map();
      this.spotOwners.set(place, owners);
    }
    for (const [i, id] of owners) if (id === charId) return spots[i];
    for (let i = 0; i < spots.length; i++) {
      if (!owners.has(i)) {
        owners.set(i, charId);
        return spots[i];
      }
    }
    // Lieu plein : on se met à côté d'un emplacement existant.
    const base = spots[owners.size % spots.length];
    const free = this.nearestWalkable(base, charId);
    return free;
  }

  releaseSpots(charId: string): void {
    for (const owners of this.spotOwners.values()) {
      for (const [i, id] of owners) if (id === charId) owners.delete(i);
    }
  }

  private nearestWalkable(base: Vec, seed: string): Vec {
    const offsets = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1], [2, 0], [-2, 0], [0, 2], [0, -2]];
    const start = seed.length % offsets.length;
    for (let k = 0; k < offsets.length; k++) {
      const [dx, dy] = offsets[(start + k) % offsets.length];
      if (this.map.walkable(base.x + dx, base.y + dy)) return { x: base.x + dx, y: base.y + dy };
    }
    return base;
  }

  private movePlayer(c: Character, dt: number): void {
    let { x: dx, y: dy } = this.intent.move;
    const len = Math.hypot(dx, dy);
    if (len === 0) return;
    dx /= len;
    dy /= len;
    // Le regard suit la direction dominante (4 directions).
    c.facing = Math.abs(dx) > Math.abs(dy) ? { x: Math.sign(dx), y: 0 } : { x: 0, y: Math.sign(dy) };
    const step = c.speed * dt;
    const r = 0.3;
    const nx = c.pos.x + dx * step;
    if (this.free(nx, c.pos.y, r)) c.pos.x = nx;
    const ny = c.pos.y + dy * step;
    if (this.free(c.pos.x, ny, r)) c.pos.y = ny;
  }

  /** Un cercle de rayon r centré en (x, y) tient-il sans toucher d'obstacle ? */
  private free(x: number, y: number, r: number): boolean {
    return (
      this.map.walkable(Math.floor(x - r), Math.floor(y - r)) &&
      this.map.walkable(Math.floor(x + r), Math.floor(y - r)) &&
      this.map.walkable(Math.floor(x - r), Math.floor(y + r)) &&
      this.map.walkable(Math.floor(x + r), Math.floor(y + r))
    );
  }
}
