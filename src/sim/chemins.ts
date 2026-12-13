// Trouver son chemin sur l'île (A*), sur une grille de cellules de 2 × 2 cases (≈ 1,1 m).
// Une cellule est praticable si ses quatre cases le sont : les murs bloquent, une porte de trois cases passe toujours.
import type { Pt } from './geo';
import { bloque, vitesseSur, type Terrain } from './terrain';
import { REGLAGES } from './reglages';

export interface Navigation {
  t: Terrain;
  /** Taille de la grille (cellules) et taille d'une cellule (unités). */
  m: number; c: number;
  /** 0 = infranchissable ; sinon le coût d'un pas (1 normal, plus en forêt dense, au marais…). */
  cout: Uint8Array;
  // Mémoire de travail de l'A* (réutilisée d'une recherche à l'autre).
  g: Float32Array; venu: Int32Array; vu: Uint32Array; ferme: Uint32Array; tour: number;
  tas: Int32Array; f: Float32Array;
  cache: Map<string, Pt[] | null>;
}

/** Le plus petit coût d'une case (sur une route) : l'heuristique de l'A* ne doit jamais le dépasser. */
const H_MIN = Math.floor(10 / REGLAGES.vitesseChemins.route);

export function construireNavigation(t: Terrain): Navigation {
  const m = Math.floor(t.n / 2), c = t.tuile * 2, cout = new Uint8Array(m * m);
  for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) {
    const x = t.x0 + (i * 2 + 0.5) * t.tuile, y = t.y0 + (j * 2 + 0.5) * t.tuile, e = t.tuile;
    if (bloque(t, x, y) || bloque(t, x + e, y) || bloque(t, x, y + e) || bloque(t, x + e, y + e)) continue;
    // Le coût d'une case : 10 à vitesse normale, moins sur les chemins (on les préfère), plus en forêt dense (≤ 255). La vitesse de sa
    // case la plus lente (après les tests, déc. 2026 : les PNJ longeaient le bord de la route, à moitié dans l'herbe).
    const v = Math.min(vitesseSur(t, x, y), vitesseSur(t, x + e, y), vitesseSur(t, x, y + e), vitesseSur(t, x + e, y + e));
    cout[j * m + i] = Math.max(1, Math.round(10 / v));
  }
  const N = m * m;
  return {
    t, m, c, cout, g: new Float32Array(N), venu: new Int32Array(N), vu: new Uint32Array(N), ferme: new Uint32Array(N), tour: 0,
    tas: new Int32Array(N), f: new Float32Array(N), cache: new Map(),
  };
}

const celluleDe = (nv: Navigation, x: number, y: number): number => {
  const i = Math.floor((x - nv.t.x0) / nv.c), j = Math.floor((y - nv.t.y0) / nv.c);
  return i < 0 || j < 0 || i >= nv.m || j >= nv.m ? -1 : j * nv.m + i;
};
const centreDe = (nv: Navigation, k: number): Pt => {
  const i = k % nv.m, j = (k - i) / nv.m;
  return [nv.t.x0 + (i + 0.5) * nv.c, nv.t.y0 + (j + 0.5) * nv.c];
};
export const praticable = (nv: Navigation, x: number, y: number): boolean => { const k = celluleDe(nv, x, y); return k >= 0 && nv.cout[k] > 0; };

/** Le point praticable le plus proche (en spirale), ou null s'il n'y en a pas à moins de `rayon` unités. */
export function pointPraticable(nv: Navigation, x: number, y: number, rayon = 3): Pt | null {
  const k0 = celluleDe(nv, x, y);
  if (k0 >= 0 && nv.cout[k0]) return centreDe(nv, k0);
  const i0 = k0 % nv.m, j0 = (k0 - i0) / nv.m, R = Math.ceil(rayon / nv.c);
  for (let r = 1; r <= R; r++) {
    let best = -1, bd = Infinity;
    for (let dj = -r; dj <= r; dj++) for (let di = -r; di <= r; di++) {
      if (Math.max(Math.abs(di), Math.abs(dj)) !== r) continue;
      const i = i0 + di, j = j0 + dj;
      if (i < 0 || j < 0 || i >= nv.m || j >= nv.m || !nv.cout[j * nv.m + i]) continue;
      const d = di * di + dj * dj;
      if (d < bd) { bd = d; best = j * nv.m + i; }
    }
    if (best >= 0) return centreDe(nv, best);
  }
  return null;
}

/** Une ligne droite d'une cellule à l'autre ne traverse-t-elle que des cellules praticables (et pas plus lentes) ? */
function enLigne(nv: Navigation, a: number, b: number): boolean {
  const m = nv.m;
  let x = a % m, y = (a - x) / m;
  const x1 = b % m, y1 = (b - x1) / m, dx = Math.abs(x1 - x), dy = Math.abs(y1 - y), sx = x < x1 ? 1 : -1, sy = y < y1 ? 1 : -1;
  const c0 = nv.cout[a];
  let err = dx - dy;
  for (;;) {
    const k = y * m + x;
    if (!nv.cout[k] || nv.cout[k] > c0) return false;
    if (x === x1 && y === y1) return true;
    const e2 = 2 * err;
    // Pas en diagonale entre deux cellules bloquées : on vérifie les deux voisines.
    if (e2 > -dy && e2 < dx) { if (!nv.cout[y * m + x + sx] || !nv.cout[(y + sy) * m + x]) return false; }
    if (e2 > -dy) { err -= dy; x += sx; }
    if (e2 < dx) { err += dx; y += sy; }
  }
}

/** Le chemin (une suite de points) de a à b, ou null s'il n'existe pas. Les chemins déjà trouvés sont gardés. */
export function trouverChemin(nv: Navigation, a: Pt, b: Pt): Pt[] | null {
  const pa = pointPraticable(nv, a[0], a[1], 1), pb = pointPraticable(nv, b[0], b[1], 2);
  if (!pa || !pb) return null;
  const s = celluleDe(nv, pa[0], pa[1]), cible = celluleDe(nv, pb[0], pb[1]);
  const cle = `${s}>${cible}`;
  // On finit au point demandé s'il est praticable, sinon au centre de la cellule praticable la plus proche. Toujours une copie : le
  // chemin gardé en mémoire ne doit pas être vidé par celui qui marche dessus (bug trouvé en déc. 2026 : vers un point hors d'atteinte,
  // le premier qui y allait vidait le chemin gardé, et tous les suivants restaient plantés).
  const fin = (c: Pt[]) => (praticable(nv, b[0], b[1]) ? [...c, b] : [...c]);
  if (nv.cache.has(cle)) { const c = nv.cache.get(cle); return c ? fin(c) : null; }
  const res = aEtoile(nv, s, cible);
  if (nv.cache.size > 20000) nv.cache.clear();
  nv.cache.set(cle, res);
  return res ? fin(res) : null;
}

/** Les huit voisins d'une cellule (dans cet ordre : il départage les chemins de même coût). */
const VX = [1, -1, 0, 0, 1, 1, -1, -1], VY = [0, 0, 1, -1, 1, -1, 1, -1], VD = [1, 1, 1, 1, 1.414, 1.414, 1.414, 1.414];

function aEtoile(nv: Navigation, s: number, cible: number): Pt[] | null {
  const { m, cout, g, venu, vu, ferme, tas, f } = nv;
  const tour = ++nv.tour;
  const tx = cible % m, ty = (cible - tx) / m;
  const h = (k: number) => { const x = k % m, y = (k - x) / m, dx = Math.abs(x - tx), dy = Math.abs(y - ty); return H_MIN * (Math.max(dx, dy) + 0.414 * Math.min(dx, dy)); };
  let n = 0;
  const pousser = (k: number) => { // tas binaire sur f
    let i = n++; tas[i] = k;
    while (i > 0) { const p = (i - 1) >> 1; if (f[tas[p]] <= f[k]) break; tas[i] = tas[p]; tas[p] = k; i = p; }
  };
  const tirer = () => {
    const top = tas[0], last = tas[--n];
    let i = 0;
    for (;;) {
      const l = 2 * i + 1, r = l + 1;
      let mi = i, mv = last;
      if (l < n && f[tas[l]] < f[mv]) { mi = l; mv = tas[l]; }
      if (r < n && f[tas[r]] < f[mv]) { mi = r; mv = tas[r]; }
      if (mi === i) break;
      tas[i] = tas[mi]; i = mi;
    }
    tas[i] = last;
    return top;
  };
  g[s] = 0; vu[s] = tour; venu[s] = -1; f[s] = h(s); pousser(s);
  let trouve = false, iter = 0;
  while (n > 0) {
    const k = tirer();
    if (ferme[k] === tour) continue;
    ferme[k] = tour;
    if (k === cible) { trouve = true; break; }
    if (++iter > 600000) break;
    const x = k % m, y = (k - x) / m;
    for (let v = 0; v < 8; v++) {
      const dx = VX[v], dy = VY[v], d = VD[v], xx = x + dx, yy = y + dy;
      if (xx < 0 || yy < 0 || xx >= m || yy >= m) continue;
      const kk = yy * m + xx;
      if (!cout[kk] || ferme[kk] === tour) continue;
      if (dx && dy && (!cout[y * m + xx] || !cout[yy * m + x])) continue; // pas de coin coupé
      const ng = g[k] + d * cout[kk];
      if (vu[kk] === tour && ng >= g[kk]) continue;
      vu[kk] = tour; g[kk] = ng; venu[kk] = k; f[kk] = ng + h(kk);
      pousser(kk);
    }
  }
  if (!trouve) return null;
  // Remonter le chemin, puis ne garder que les tournants (on va en ligne droite tant qu'on peut).
  const cellules: number[] = [];
  for (let k = cible; k !== -1; k = venu[k]) cellules.push(k);
  cellules.reverse();
  const garde: number[] = [cellules[0]];
  let ancre = 0;
  for (let i = 2; i < cellules.length; i++) {
    if (!enLigne(nv, cellules[ancre], cellules[i])) { ancre = i - 1; garde.push(cellules[ancre]); }
  }
  if (cellules.length > 1) garde.push(cellules[cellules.length - 1]);
  return garde.map((k) => centreDe(nv, k));
}
