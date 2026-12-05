// Géométrie de base, en unités de l'île (0 à 100 ; 10 unités ≈ 1 minute de marche).
export type Pt = readonly [number, number];
export type Poly = readonly Pt[];

export function inPoly([x, y]: Pt, poly: Poly): boolean {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

export function distSeg([px, py]: Pt, [ax, ay]: Pt, [bx, by]: Pt): number {
  const dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy;
  const t = l ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / l)) : 0;
  return Math.hypot(px - ax - t * dx, py - ay - t * dy);
}

export function distLine(p: Pt, pts: Poly): number {
  let d = Infinity;
  for (let i = 1; i < pts.length; i++) d = Math.min(d, distSeg(p, pts[i - 1], pts[i]));
  return d;
}

export interface Ellipse { cx: number; cy: number; rx: number; ry: number }
export const inEllipse = ([x, y]: Pt, e: Ellipse, pad = 0): boolean =>
  ((x - e.cx) / (e.rx + pad)) ** 2 + ((y - e.cy) / (e.ry + pad)) ** 2 <= 1;

export interface Boite { x0: number; y0: number; x1: number; y1: number }
export function boite(pts: Poly, marge = 0): Boite {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const [x, y] of pts) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
  return { x0: x0 - marge, y0: y0 - marge, x1: x1 + marge, y1: y1 + marge };
}

/** Pseudo-aléa déterministe dans [0, 1[ (même entrée, même sortie). */
export function hash(i: number, j: number): number {
  const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453;
  return s - Math.floor(s);
}

export const rad = (a: number): number => (a * Math.PI) / 180;
export const angDist = (a: number, b: number): number => Math.abs(((a - b + 540) % 360) - 180);

/** Courbe lisse (Catmull-Rom) échantillonnée : les mêmes courbes que les cartes dessinées. */
export function lisser(pts: Poly, ferme = false, pas = 6): Pt[] {
  const n = pts.length;
  if (n < 3) return [...pts];
  const get = (i: number) => (ferme ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))]);
  const out: Pt[] = [];
  const fin = ferme ? n : n - 1;
  for (let i = 0; i < fin; i++) {
    const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
    for (let k = 0; k < pas; k++) {
      const t = k / pas, t2 = t * t, t3 = t2 * t;
      const c = (a: number, b: number, cc: number, d: number) =>
        0.5 * (2 * b + (-a + cc) * t + (2 * a - 5 * b + 4 * cc - d) * t2 + (-a + 3 * b - 3 * cc + d) * t3);
      out.push([c(p0[0], p1[0], p2[0], p3[0]), c(p0[1], p1[1], p2[1], p3[1])]);
    }
  }
  if (!ferme) out.push(pts[n - 1]);
  return out;
}
