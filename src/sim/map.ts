// Grille de tuiles et calcul de chemin (A*).

export interface Vec {
  x: number;
  y: number;
}

export type TileKind =
  | 'herbe' | 'arbre' | 'mur' | 'plancher' | 'porte' | 'cour'
  | 'chemin' | 'champ' | 'eau' | 'pont' | 'sable' | 'sel';

const LEGEND: Record<string, TileKind> = {
  '.': 'herbe', T: 'arbre', '#': 'mur', p: 'plancher', D: 'porte', ',': 'cour',
  ':': 'chemin', F: 'champ', '~': 'eau', '=': 'pont', b: 'sable', s: 'sel',
};

const BLOCKING: ReadonlySet<TileKind> = new Set(['arbre', 'mur', 'eau']);

export class GridMap {
  readonly width: number;
  readonly height: number;
  private readonly tiles: TileKind[];

  constructor(rows: string[]) {
    this.height = rows.length;
    this.width = rows[0].length;
    this.tiles = [];
    rows.forEach((row, y) => {
      if (row.length !== this.width) {
        throw new Error(`Ligne ${y} de la carte : ${row.length} caractères au lieu de ${this.width}`);
      }
      for (const ch of row) {
        const kind = LEGEND[ch];
        if (!kind) throw new Error(`Caractère inconnu « ${ch} » dans la carte (ligne ${y})`);
        this.tiles.push(kind);
      }
    });
  }

  inBounds(x: number, y: number): boolean {
    return x >= 0 && y >= 0 && x < this.width && y < this.height;
  }

  tile(x: number, y: number): TileKind {
    if (!this.inBounds(x, y)) return 'arbre';
    return this.tiles[y * this.width + x];
  }

  walkable(x: number, y: number): boolean {
    return !BLOCKING.has(this.tile(x, y));
  }

  /**
   * Chemin le plus court (4 directions) entre deux tuiles, extrémités incluses.
   * Renvoie [] si aucun chemin n'existe.
   */
  findPath(from: Vec, to: Vec): Vec[] {
    const sx = Math.floor(from.x), sy = Math.floor(from.y);
    const tx = Math.floor(to.x), ty = Math.floor(to.y);
    if (!this.walkable(tx, ty)) return [];
    if (sx === tx && sy === ty) return [{ x: tx, y: ty }];

    const w = this.width;
    const n = w * this.height;
    const g = new Float64Array(n).fill(Infinity);
    const came = new Int32Array(n).fill(-1);
    const closed = new Uint8Array(n);
    const heap = new MinHeap();
    const start = sy * w + sx, goal = ty * w + tx;
    g[start] = 0;
    heap.push(start, Math.abs(sx - tx) + Math.abs(sy - ty));

    const dirs = [1, 0, -1, 0, 0, 1, 0, -1];
    while (heap.size > 0) {
      const cur = heap.pop();
      if (cur === goal) break;
      if (closed[cur]) continue;
      closed[cur] = 1;
      const cx = cur % w, cy = (cur - cx) / w;
      for (let d = 0; d < 8; d += 2) {
        const nx = cx + dirs[d], ny = cy + dirs[d + 1];
        if (!this.inBounds(nx, ny) || !this.walkable(nx, ny)) continue;
        const ni = ny * w + nx;
        // Les chemins et le pont coûtent un peu moins : les PNJ préfèrent les routes.
        const kind = this.tiles[ni];
        const cost = kind === 'chemin' || kind === 'pont' ? 0.7 : 1;
        const ng = g[cur] + cost;
        if (ng < g[ni]) {
          g[ni] = ng;
          came[ni] = cur;
          heap.push(ni, ng + 0.7 * (Math.abs(nx - tx) + Math.abs(ny - ty)));
        }
      }
    }
    if (came[goal] === -1) return [];
    const path: Vec[] = [];
    for (let i = goal; i !== -1; i = came[i]) {
      path.push({ x: i % w, y: Math.floor(i / w) });
      if (i === start) break;
    }
    return path.reverse();
  }
}

/** Tas binaire minimal pour A*. */
class MinHeap {
  private ids: number[] = [];
  private keys: number[] = [];

  get size(): number {
    return this.ids.length;
  }

  push(id: number, key: number): void {
    this.ids.push(id);
    this.keys.push(key);
    let i = this.ids.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (this.keys[p] <= this.keys[i]) break;
      this.swap(i, p);
      i = p;
    }
  }

  pop(): number {
    const top = this.ids[0];
    const lastId = this.ids.pop()!;
    const lastKey = this.keys.pop()!;
    if (this.ids.length > 0) {
      this.ids[0] = lastId;
      this.keys[0] = lastKey;
      let i = 0;
      for (;;) {
        const l = 2 * i + 1, r = l + 1;
        let m = i;
        if (l < this.ids.length && this.keys[l] < this.keys[m]) m = l;
        if (r < this.ids.length && this.keys[r] < this.keys[m]) m = r;
        if (m === i) break;
        this.swap(i, m);
        i = m;
      }
    }
    return top;
  }

  private swap(a: number, b: number): void {
    [this.ids[a], this.ids[b]] = [this.ids[b], this.ids[a]];
    [this.keys[a], this.keys[b]] = [this.keys[b], this.keys[a]];
  }
}
