// Le dessin du terrain, par morceaux (des formes simples, dans l'esprit des cartes de conception).
// Un morceau = MORCEAU × MORCEAU cases, dessiné sur un petit canevas (PX pixels par case), affiché agrandi.
import { hash } from '../sim/geo';
import { planDeCaserne, type Rect } from '../sim/caserne';
import type { Pt } from '../sim/geo';
import { Sol, type Arbre, type BatimentPose, type Decor, type Pic, type Terrain } from '../sim/terrain';

export const MORCEAU = 32;
/** Pixels de canevas par case (le canevas est ensuite agrandi : un rendu net, « pixelisé »). */
export const PX = 8;
/** Pixels du monde par case (la caméra affiche le monde à cette échelle, avant le zoom). */
export const PX_MONDE = 16;

const COULEURS: Record<number, string[]> = {
  [Sol.Mer]: ['#9cc7d4', '#a3ccd8', '#98c3d0'], [Sol.Lac]: ['#6eb0d4', '#73b4d7'], [Sol.Riviere]: ['#6eb0d4', '#74b5d9'],
  [Sol.Sable]: ['#e7d8a6', '#e3d39f', '#ebdcab'], [Sol.Rocher]: ['#a7a198', '#9b958b', '#b0aaa0'],
  [Sol.Herbe]: ['#cddf9f', '#c8db99', '#d2e3a5'], [Sol.Prairie]: ['#dcebaa', '#d7e7a3'], [Sol.Mont]: ['#d2c09b', '#cbb993', '#d7c6a2'],
  [Sol.Foret]: ['#a6c47f', '#a0bf79'], [Sol.ForetColline]: ['#b2cd86', '#accb80'], [Sol.ForetDense]: ['#7fa565', '#7aa060', '#84aa6a'],
  [Sol.Marais]: ['#a9c0a0', '#a3bb9a', '#9fb894'], [Sol.ChampsZone]: ['#d9dc96', '#d4d791'], [Sol.Chemin]: ['#dcc89a', '#d6c293', '#e0cda0'], [Sol.Route]: ['#e3d1a4', '#ddcb9d', '#e6d5aa'],
  [Sol.Sentier]: ['#c9b78a', '#c3b184'], [Sol.Place]: ['#e6d9b8', '#ddd0ae', '#e9dcbd'], [Sol.Champ]: ['#e6cf7a', '#dcc46c'],
  [Sol.Pont]: ['#a7743f', '#9a6a37'], [Sol.Quai]: ['#9c6a3a', '#8f6033'], [Sol.Fosse]: ['#7a5a3a', '#6f5234'],
  [Sol.Carriere]: ['#b8b2a6', '#b1ab9f'], [Sol.Clairiere]: ['#c9dc96', '#c4d891'], [Sol.Mur]: ['#8d8577', '#9b917f', '#857d70'],
[Sol.Roc]: ['#b5a585', '#ad9d7d', '#bbab8b'],   [Sol.PorteMur]: ['#8b6a43'], [Sol.SolBat]: ['#d8c49e'], [Sol.MurBat]: ['#6b5b3e'], [Sol.PorteBat]: ['#5a3d1e'],
};

/** Couleurs des murs (selon le stade pour les maisons, décidé : bois, pierre, pierre et fer) et des sols intérieurs. */
const MURS_STADE: Record<number, string> = { 0: '#b9a27a', 1: '#9a6b3c', 2: '#a9a59b', 3: '#7d838a' };
const MURS_TYPE: Record<string, string> = { taverne: '#8a5a2c', auberge: '#8a5a2c', caserne: '#857d70', capitainerie: '#6f6a60', forge: '#5e5a55',
  chateau: '#a9a090', donjon: '#8d8577', tour: '#9b917f', palais: '#6e4a2c', halle: '#8b6a43', trone: '#4a443c', moulin: '#9a6b3c' };
const SOL_TYPE: Record<string, string> = { maison: '#d8c49e', taverne: '#c49a66', auberge: '#c49a66', caserne: '#bdb4a2', capitainerie: '#bdb4a2',
  forge: '#9a9389', atelier: '#d0b88a', herboristerie: '#cfe0b0', tissage: '#e4d6ee', halle: '#ead9a6', chateau: '#d9d0bd', tour: '#c9c2b4',
  palais: '#b08850', trone: '#6d6252', moulin: '#e3d3b0', donjon: '#c9c2b4', bergerie: '#d6c39b' };

/** Ce qui déborde sur plusieurs morceaux (arbres, montagnes, bâtiments, objets), rangé par morceau. */
export interface Index {
  arbres: Map<number, Arbre[]>; pics: Map<number, Pic[]>; batiments: Map<number, BatimentPose[]>;
  decors: Map<number, Decor[]>; bateaux: Map<number, Terrain['bateaux']>;
  nm: number; tm: number;
}

export function indexer(t: Terrain): Index {
  const tm = MORCEAU * t.tuile, nm = Math.ceil(t.n / MORCEAU);
  const ranger = <T>(m: Map<number, T[]>, o: T, x0: number, y0: number, x1: number, y1: number) => {
    for (let j = Math.floor((y0 - t.y0) / tm); j <= Math.floor((y1 - t.y0) / tm); j++)
      for (let i = Math.floor((x0 - t.x0) / tm); i <= Math.floor((x1 - t.x0) / tm); i++) {
        if (i < 0 || j < 0 || i >= nm || j >= nm) continue;
        const k = j * nm + i; if (!m.has(k)) m.set(k, []); m.get(k)!.push(o);
      }
  };
  const idx: Index = { arbres: new Map(), pics: new Map(), batiments: new Map(), decors: new Map(), bateaux: new Map(), nm, tm };
  for (const a of t.arbres) ranger(idx.arbres, a, a.x - a.r, a.y - a.r, a.x + a.r, a.y + a.r);
  for (const p of t.pics) ranger(idx.pics, p, p.x - 0.6 * p.s, p.y - 1.0 * p.s, p.x + 0.6 * p.s, p.y + 0.1);
  for (const b of t.batiments) ranger(idx.batiments, b, b.x - b.w / 2 - 0.05, b.y - b.h / 2 - 0.05, b.x + b.w / 2 + 0.05, b.y + b.h / 2 + 0.05);
  for (const d of t.decors) {
    if (d.forme) { const xs = d.forme.map((p) => p[0]), ys = d.forme.map((p) => p[1]); ranger(idx.decors, d, Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)); }
    else ranger(idx.decors, d, d.x - 0.6, d.y - 0.6, d.x + 0.6, d.y + 0.6);
  }
  for (const b of t.bateaux) ranger(idx.bateaux, b, b.x - 0.8, b.y - 0.8, b.x + 0.8, b.y + 0.8);
  return idx;
}

/** Dessine le morceau (mi, mj) sur un canevas de MORCEAU × PX pixels. */
export function dessinerMorceau(ctx: CanvasRenderingContext2D, t: Terrain, idx: Index, mi: number, mj: number): void {
  const n = t.n, i0 = mi * MORCEAU, j0 = mj * MORCEAU;
  const ux0 = t.x0 + i0 * t.tuile, uy0 = t.y0 + j0 * t.tuile;
  const U = PX / t.tuile; // pixels de canevas par unité
  const X = (x: number) => (x - ux0) * U, Y = (y: number) => (y - uy0) * U;
  // 1. Les cases.
  for (let j = 0; j < MORCEAU; j++) for (let i = 0; i < MORCEAU; i++) {
    const gi = i0 + i, gj = j0 + j;
    const s = gi < n && gj < n ? t.sol[gj * n + gi] : Sol.Mer;
    const pal = COULEURS[s] ?? ['#f0f'];
    let c = pal[Math.floor(hash(gi, gj) * pal.length)];
    if (s === Sol.Champ && gj % 4 === 0) c = '#c9ad55';
    if ((s === Sol.Quai || s === Sol.Pont) && gi % 3 === 0) c = '#6b4522';
    if (s === Sol.Mur && (gi + gj) % 4 === 0) c = '#6d6252';
    ctx.fillStyle = c;
    ctx.fillRect(i * PX, j * PX, PX, PX);
    const h = hash(gj * 1.3, gi * 0.7);
    if ((s === Sol.Mer || s === Sol.Lac) && h > 0.93) { ctx.fillStyle = '#c9e3ea'; ctx.fillRect(i * PX + 1, j * PX + 3, PX - 2, 1); }
    else if ((s === Sol.Herbe || s === Sol.Prairie || s === Sol.Clairiere) && h > 0.9) { ctx.fillStyle = '#9fbf6a'; ctx.fillRect(i * PX + 3, j * PX + 2, 1, 3); }
    else if (s === Sol.Marais && h > 0.85) { ctx.fillStyle = '#5b8a8f'; ctx.fillRect(i * PX + 1, j * PX + 3, PX - 3, 2); }
    else if (s === Sol.Mont && h > 0.92) { ctx.fillStyle = '#a99a7c'; ctx.fillRect(i * PX + 2, j * PX + 2, 3, 2); }
  }
  const k = mj * idx.nm + mi;
  // 2. Les bâtiments (sol, meubles, murs, porte : on voit l'intérieur, comme dans le MVP).
  for (const b of idx.batiments.get(k) ?? []) dessinerBatiment(ctx, t, b, X, Y, U);
  // 3. Les objets, les bateaux.
  for (const d of idx.decors.get(k) ?? []) dessinerDecor(ctx, d, X, Y, U);
  for (const b of idx.bateaux.get(k) ?? []) {
    const x = X(b.x), y = Y(b.y), s = (b.grand ? 0.55 : 0.35) * U;
    ctx.fillStyle = '#7a5233'; ctx.strokeStyle = '#3d2814'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.ellipse(x, y, s, s * 0.38, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#f4efe1'; ctx.fillRect(x - s * 0.08, y - s * 0.6, s * 0.16, s * 1.2);
  }
  // 4. Les montagnes et les arbres, du haut vers le bas (ceux de devant passent devant).
  const hauts: { y: number; f: () => void }[] = [];
  for (const p of idx.pics.get(k) ?? []) hauts.push({ y: p.y, f: () => dessinerPic(ctx, p, X, Y, U) });
  for (const a of idx.arbres.get(k) ?? []) hauts.push({ y: a.y, f: () => dessinerArbre(ctx, a, X, Y, U) });
  hauts.sort((a, b) => a.y - b.y).forEach((h) => h.f());
}

function dessinerBatiment(ctx: CanvasRenderingContext2D, t: Terrain, b: BatimentPose, X: (x: number) => number, Y: (y: number) => number, U: number): void {
  const e = t.tuile * U, x = X(b.x - b.w / 2), y = Y(b.y - b.h / 2), w = b.w * U, h = b.h * U;
  const mur = b.type === 'maison' ? MURS_STADE[b.stade ?? 1] : (MURS_TYPE[b.type] ?? '#7d6a45');
  const solInt = SOL_TYPE[b.type] ?? '#d8c49e';
  if (b.rond) {
    ctx.fillStyle = mur; ctx.beginPath(); ctx.arc(X(b.x), Y(b.y), w / 2, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = solInt; ctx.beginPath(); ctx.arc(X(b.x), Y(b.y), w / 2 - e, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#6d6252'; ctx.fillRect(X(b.x) - e, Y(b.y) - e, 2 * e, 2 * e); // l'escalier
  } else {
    ctx.fillStyle = mur; ctx.fillRect(x, y, w, h);
    ctx.fillStyle = solInt; ctx.fillRect(x + e, y + e, w - 2 * e, h - 2 * e);
    // Le plancher, en lattes.
    ctx.fillStyle = 'rgba(0,0,0,0.06)';
    for (let yy = y + e + 3; yy < y + h - e; yy += 6) ctx.fillRect(x + e, yy, w - 2 * e, 1);
    if (b.type === 'caserne' || b.type === 'capitainerie') meublerCaserne(ctx, b, X, Y, U);
    else meubler(ctx, b, x + e, y + e, w - 2 * e, h - 2 * e);
    if (b.type === 'maison' && b.stade === 3) { ctx.fillStyle = '#3a4048'; ctx.fillRect(x, y, w, e * 0.4); }
  }
  // La porte.
  ctx.fillStyle = '#5a3d1e';
  const [px, py] = [X(b.porte[0]), Y(b.porte[1])], dl = e * 1.6;
  if (b.cote === 'n' || b.cote === 's') ctx.fillRect(px - dl, py - (b.cote === 's' ? e : 0), 2 * dl, e);
  else ctx.fillRect(px - (b.cote === 'e' ? e : 0), py - dl, e, 2 * dl);
  // Le toit du royaume, en liseré (l'identité visuelle : chaume, bois goudronné, lauze).
  if (b.toit && !b.rond) { ctx.fillStyle = b.toit; ctx.fillRect(x, y, w, Math.max(2, e * 0.5)); }
}

/** Une caserne (`caserne.ts` : le plan) : la cellule dans un coin (des dalles, de la paille, des barreaux, un portillon), les lits, une table,
 *  le râtelier de l'armurerie et le coffre des saisies contre les murs. */
function meublerCaserne(ctx: CanvasRenderingContext2D, b: BatimentPose, X: (x: number) => number, Y: (y: number) => number, U: number): void {
  const p = planDeCaserne(b);
  const rect = (r: Rect, c: string) => { ctx.fillStyle = c; ctx.fillRect(X(r.x0), Y(r.y0), (r.x1 - r.x0) * U, (r.y1 - r.y0) * U); };
  const meuble = ([cx, cy]: Pt, w: number, h: number, c: string) => rect({ x0: cx - w / 2, y0: cy - h / 2, x1: cx + w / 2, y1: cy + h / 2 }, c);
  // Les lits : le drap, l'oreiller du côté du mur du fond, la couverture.
  for (const l of p.lits) {
    const vertical = b.cote === 's' || b.cote === 'n', fondHaut = b.cote === 's' || b.cote === 'e', L = vertical ? l.y1 - l.y0 : l.x1 - l.x0;
    rect({ x0: l.x0 - 0.02, y0: l.y0 - 0.02, x1: l.x1 + 0.02, y1: l.y1 + 0.02 }, '#6b4522'); rect(l, '#e9e2d0');
    const part = (de: number, a: number): Rect => vertical ? { ...l, y0: fondHaut ? l.y0 + de * L : l.y1 - a * L, y1: fondHaut ? l.y0 + a * L : l.y1 - de * L } : { ...l, x0: fondHaut ? l.x0 + de * L : l.x1 - a * L, x1: fondHaut ? l.x0 + a * L : l.x1 - de * L };
    rect(part(0.32, 1), '#6f7f8c'); rect(part(0.06, 0.24), '#ffffff');
  }
  rect(p.table, '#8b5a2b');
  // Le râtelier (l'armurerie) et le coffre des saisies.
  const h = b.cote === 's' || b.cote === 'n';
  meuble(p.armurerie, h ? 0.2 : 0.5, h ? 0.5 : 0.2, '#5a3d1e');
  for (let k = -2; k <= 2; k++) meuble([p.armurerie[0] + (h ? 0 : k * 0.09), p.armurerie[1] + (h ? k * 0.09 : 0)], h ? 0.16 : 0.025, h ? 0.025 : 0.16, '#c3c9ce');
  meuble(p.saisies, 0.26, 0.18, '#3a2410'); meuble(p.saisies, 0.23, 0.15, '#7a4a22'); meuble(p.saisies, 0.05, 0.06, '#d9b45a');
  // La cellule : des dalles, un peu de paille, un banc.
  const c = p.cellule;
  rect(c, '#8f897d'); ctx.fillStyle = 'rgba(0,0,0,0.13)';
  for (let x = c.x0 + 0.2; x < c.x1; x += 0.2) ctx.fillRect(X(x), Y(c.y0), 1, (c.y1 - c.y0) * U);
  for (let y = c.y0 + 0.2; y < c.y1; y += 0.2) ctx.fillRect(X(c.x0), Y(y), (c.x1 - c.x0) * U, 1);
  ctx.fillStyle = 'rgba(214,184,98,0.75)';
  for (let k = 0; k < 26; k++) { const u = hash(k, 3), v = hash(k, 7); ctx.fillRect(X(c.x0 + (0.08 + 0.8 * u) * (c.x1 - c.x0)), Y(c.y0 + (0.1 + 0.8 * v) * (c.y1 - c.y0)), k % 2 ? 8 : 2, k % 2 ? 2 : 8); }
  rect(p.banc, '#5f4a30');
  // Les barreaux : une lisse et des barres ; le portillon, plus clair, sur le côté de l'entrée.
  const barre = ([a, z]: [Pt, Pt], couleur: string, ep: number) => {
    const n = Math.round(Math.hypot(z[0] - a[0], z[1] - a[1]) / 0.09);
    ctx.strokeStyle = couleur; ctx.lineWidth = ep * 0.5; ctx.beginPath(); ctx.moveTo(X(a[0]), Y(a[1])); ctx.lineTo(X(z[0]), Y(z[1])); ctx.stroke();
    ctx.fillStyle = couleur; for (let k = 0; k <= n; k++) ctx.fillRect(X(a[0] + ((z[0] - a[0]) * k) / n) - ep / 2, Y(a[1] + ((z[1] - a[1]) * k) / n) - ep / 2, ep, ep);
  };
  for (const s of p.barreaux) barre(s, '#26282b', 0.045 * U);
  barre(p.portillon, '#8a6f3a', 0.055 * U);
}

/** Quelques meubles, pour qu'on lise ce qu'est un lieu (un lit, une table, un comptoir, une enclume…). */
function meubler(ctx: CanvasRenderingContext2D, b: BatimentPose, x: number, y: number, w: number, h: number): void {
  const r = (fx: number, fy: number, fw: number, fh: number, c: string) => { ctx.fillStyle = c; ctx.fillRect(x + fx * w, y + fy * h, fw * w, fh * h); };
  switch (b.type) {
    // (Et le coffre, au milieu : on y range ce qui ne sert pas ; décidé.)
    case 'maison': r(0.08, 0.1, 0.22, 0.35, '#e9e2d0'); r(0.08, 0.1, 0.22, 0.08, '#b5523b'); r(0.55, 0.45, 0.25, 0.2, '#8b5a2b'); r(0.39, 0.44, 0.14, 0.12, '#6b3f1a'); r(0.44, 0.47, 0.04, 0.05, '#d9b45a'); break;
    case 'taverne': case 'auberge':
      r(0.05, 0.08, 0.9, 0.12, '#6b4522');
      for (const fx of [0.15, 0.45, 0.75]) r(fx, 0.45, 0.14, 0.18, '#8b5a2b');
      break;
    case 'forge': r(0.15, 0.2, 0.18, 0.12, '#3d3a36'); r(0.6, 0.15, 0.25, 0.3, '#b5523b'); break;
    case 'chateau': case 'trone': case 'palais': r(0.4, 0.08, 0.2, 0.2, '#d4a72c'); r(0.47, 0.3, 0.06, 0.6, '#9b3b2a'); break;
    case 'halle': r(0.4, 0.4, 0.2, 0.2, '#8b5a2b'); r(0.46, 0.46, 0.08, 0.08, '#d4a72c'); break;
    case 'moulin': ctx.fillStyle = '#c9a679'; ctx.beginPath(); ctx.arc(x + w * 0.5, y + h * 0.5, Math.min(w, h) * 0.3, 0, Math.PI * 2); ctx.fill(); break;
    default: r(0.1, 0.1, 0.8, 0.12, '#8b5a2b'); r(0.3, 0.5, 0.3, 0.2, '#a7743f');
  }
}

function dessinerDecor(ctx: CanvasRenderingContext2D, d: Decor, X: (x: number) => number, Y: (y: number) => number, U: number): void {
  const x = X(d.x), y = Y(d.y), w = d.w * U, h = d.h * U;
  ctx.lineWidth = 2; ctx.strokeStyle = '#3d2814';
  switch (d.type) {
    case 'puits':
      ctx.fillStyle = '#9c968b'; ctx.beginPath(); ctx.arc(x, y, w / 2, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#3f7fa6'; ctx.beginPath(); ctx.arc(x, y, w / 4, 0, Math.PI * 2); ctx.fill(); break;
    case 'etal':
      ctx.fillStyle = '#a7743f'; ctx.fillRect(x - w / 2, y - h / 2, w, h); ctx.strokeRect(x - w / 2, y - h / 2, w, h);
      ctx.fillStyle = '#b5523b'; for (let k = 0; k < 4; k++) ctx.fillRect(x - w / 2 + (k * w) / 4, y - h / 2 - 4, w / 8, 4); break;
    case 'tente':
      ctx.fillStyle = d.chef ? '#9b3b2a' : '#b9a27a';
      ctx.beginPath(); ctx.moveTo(x - w / 2, y + h / 2); ctx.lineTo(x, y - h / 2); ctx.lineTo(x + w / 2, y + h / 2); ctx.closePath(); ctx.fill(); ctx.stroke(); break;
    case 'cabane':
      ctx.fillStyle = '#3f6b35'; ctx.beginPath(); ctx.arc(x, y, 0.4 * U, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#a7743f'; ctx.fillRect(x - 0.15 * U, y - 0.12 * U, 0.3 * U, 0.24 * U); ctx.strokeRect(x - 0.15 * U, y - 0.12 * U, 0.3 * U, 0.24 * U);
      ctx.fillStyle = d.chef ? '#9b3b2a' : '#7a5233'; ctx.fillRect(x - 0.17 * U, y - 0.16 * U, 0.34 * U, 0.06 * U); break;
    case 'antre':
      // Un antre de monstres : une grotte sombre, deux yeux rouges ; l'antre énervé, rougeoyant, griffé.
      if (d.enerve) { ctx.fillStyle = 'rgba(200,40,30,0.35)'; ctx.beginPath(); ctx.ellipse(x, y, 0.75 * U, 0.55 * U, 0, Math.PI, 0); ctx.fill(); }
      ctx.fillStyle = d.enerve ? '#5a4a42' : '#6e665b'; ctx.beginPath(); ctx.ellipse(x, y, 0.5 * U, 0.4 * U, 0, Math.PI, 0); ctx.fill();
      ctx.fillStyle = '#0d0b09'; ctx.beginPath(); ctx.ellipse(x, y, 0.3 * U, 0.26 * U, 0, Math.PI, 0); ctx.fill();
      ctx.fillStyle = '#e0302a'; ctx.fillRect(x - 0.1 * U, y - 0.13 * U, 2, 2); ctx.fillRect(x + 0.06 * U, y - 0.13 * U, 2, 2);
      if (d.enerve) { ctx.strokeStyle = '#2a1410'; ctx.beginPath(); for (let k = -1; k <= 1; k++) { ctx.moveTo(x + k * 0.12 * U - 0.06 * U, y - 0.42 * U); ctx.lineTo(x + k * 0.12 * U + 0.06 * U, y - 0.3 * U); } ctx.stroke(); ctx.strokeStyle = '#2b2116'; }
      break;
    case 'grotte':
      ctx.fillStyle = '#8f8577'; ctx.beginPath(); ctx.ellipse(x, y, 0.45 * U, 0.35 * U, 0, Math.PI, 0); ctx.fill();
      ctx.fillStyle = '#1e1a15'; ctx.beginPath(); ctx.ellipse(x, y, 0.22 * U, 0.2 * U, 0, Math.PI, 0); ctx.fill(); break;
    case 'feu':
      ctx.strokeStyle = '#6d675c'; ctx.beginPath(); ctx.arc(x, y, w / 2, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = '#f2b03d'; ctx.beginPath(); ctx.arc(x, y, w / 4, 0, Math.PI * 2); ctx.fill(); break;
    case 'coffre': ctx.fillStyle = '#8b5a2b'; ctx.fillRect(x - w / 2, y - h / 2, w, h); ctx.strokeRect(x - w / 2, y - h / 2, w, h); break;
    case 'guet':
      ctx.fillStyle = '#a7743f'; ctx.fillRect(x - 0.12 * U, y - 0.12 * U, 0.24 * U, 0.24 * U); ctx.strokeRect(x - 0.12 * U, y - 0.12 * U, 0.24 * U, 0.24 * U); break;
    case 'herbes':
      ctx.fillStyle = '#6f9a3a';
      for (let k = 0; k < 9; k++) ctx.fillRect(x + (hash(k, d.x) - 0.5) * 0.6 * U, y + (hash(d.y, k) - 0.5) * 0.6 * U, 2, 5);
      ctx.fillStyle = '#c2577a'; for (let k = 0; k < 5; k++) ctx.fillRect(x + (hash(k, d.y) - 0.5) * 0.6 * U, y + (hash(d.x, k) - 0.5) * 0.6 * U, 2, 2); break;
    case 'coupe':
      ctx.fillStyle = '#a7743f'; for (const [dx, dy] of [[-0.2, 0], [0.15, -0.1], [0.05, 0.15]]) { ctx.beginPath(); ctx.ellipse(x + dx * U, y + dy * U, 0.12 * U, 0.08 * U, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); } break;
    case 'panneau':
      ctx.fillStyle = '#6b4a2b'; ctx.fillRect(x - 0.02 * U, y - 0.05 * U, 0.04 * U, 0.2 * U);
      ctx.fillStyle = '#c9a26b'; ctx.fillRect(x - 0.15 * U, y - 0.16 * U, 0.3 * U, 0.12 * U); ctx.strokeRect(x - 0.15 * U, y - 0.16 * U, 0.3 * U, 0.12 * U);
      ctx.fillStyle = '#3d2814'; ctx.fillRect(x - 0.1 * U, y - 0.11 * U, 0.2 * U, 0.015 * U); break;
    // Les lumières (déc. 2026) et les hauteurs où l'on monte.
    case 'lanterne': case 'torche':
      ctx.fillStyle = '#4a3a2a'; ctx.fillRect(x - 0.015 * U, y - 0.05 * U, 0.03 * U, 0.2 * U);
      ctx.fillStyle = '#f6c45a'; ctx.beginPath(); ctx.arc(x, y - 0.08 * U, 0.06 * U, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); break;
    case 'brasero':
      ctx.fillStyle = '#4a4440'; ctx.beginPath(); ctx.arc(x, y, 0.1 * U, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#f08a2a'; ctx.beginPath(); ctx.arc(x, y - 0.02 * U, 0.06 * U, 0, Math.PI * 2); ctx.fill(); break;
    case 'phare':
      ctx.fillStyle = '#e9e2d0'; ctx.fillRect(x - 0.12 * U, y - 0.4 * U, 0.24 * U, 0.5 * U); ctx.strokeRect(x - 0.12 * U, y - 0.4 * U, 0.24 * U, 0.5 * U);
      ctx.fillStyle = '#b5523b'; ctx.fillRect(x - 0.12 * U, y - 0.2 * U, 0.24 * U, 0.08 * U);
      ctx.fillStyle = '#f6d25a'; ctx.beginPath(); ctx.arc(x, y - 0.45 * U, 0.09 * U, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); break;
    case 'grand_arbre':
      ctx.fillStyle = '#6b4a2b'; ctx.fillRect(x - 0.05 * U, y - 0.05 * U, 0.1 * U, 0.25 * U);
      ctx.fillStyle = '#2f5a2a'; ctx.beginPath(); ctx.arc(x, y - 0.2 * U, 0.45 * U, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#3f7a35'; ctx.beginPath(); ctx.arc(x - 0.1 * U, y - 0.28 * U, 0.25 * U, 0, Math.PI * 2); ctx.fill(); break;
    // Les abris (on y dort gratuitement) et l'épave (les naufragés y arrivent).
    case 'cachette': // un buisson épais, au bord du chemin (une embuscade)
      ctx.fillStyle = '#2f5a2a'; for (const [dx, dy, r] of [[-0.1, 0.02, 0.13], [0.08, 0, 0.14], [0, -0.07, 0.12]]) { ctx.beginPath(); ctx.arc(x + dx * U, y + dy * U, r * U, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); } break;
    case 'grange':
      ctx.fillStyle = '#9b4a32'; ctx.fillRect(x - w / 2, y - h / 2, w, h); ctx.strokeRect(x - w / 2, y - h / 2, w, h);
      ctx.fillStyle = '#e3c27a'; ctx.fillRect(x - w * 0.15, y + h * 0.1, w * 0.3, h * 0.4); ctx.strokeRect(x - w * 0.15, y + h * 0.1, w * 0.3, h * 0.4); break;
    case 'abri':
      ctx.fillStyle = '#8b6a3f'; ctx.beginPath(); ctx.moveTo(x - 0.3 * U, y + 0.15 * U); ctx.lineTo(x, y - 0.2 * U); ctx.lineTo(x + 0.3 * U, y + 0.15 * U); ctx.closePath(); ctx.fill(); ctx.stroke(); break;
    case 'paillasse': ctx.fillStyle = '#e3c27a'; ctx.fillRect(x - 0.2 * U, y - 0.1 * U, 0.4 * U, 0.2 * U); ctx.strokeRect(x - 0.2 * U, y - 0.1 * U, 0.4 * U, 0.2 * U); break;
    case 'epave':
      ctx.fillStyle = '#6b4a2b'; ctx.beginPath(); ctx.ellipse(x, y, 0.45 * U, 0.18 * U, -0.4, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.strokeStyle = '#3d2814'; ctx.beginPath(); ctx.moveTo(x - 0.1 * U, y); ctx.lineTo(x + 0.05 * U, y - 0.45 * U); ctx.stroke(); ctx.strokeStyle = '#2b2116'; break;
    case 'belvedere': case 'clocher':
      ctx.fillStyle = d.type === 'clocher' ? '#c9b48a' : '#8f8577'; ctx.beginPath(); ctx.arc(x, y, 0.25 * U, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); break;
    case 'chantier': ctx.setLineDash([6, 4]); ctx.strokeRect(x - w / 2, y - h / 2, w, h); ctx.setLineDash([]); break;
    case 'enclos':
      if (d.forme) {
        ctx.strokeStyle = '#7a5a33'; ctx.setLineDash([5, 3]); ctx.beginPath();
        d.forme.forEach(([fx, fy], i) => (i ? ctx.lineTo(X(fx), Y(fy)) : ctx.moveTo(X(fx), Y(fy))));
        ctx.closePath(); ctx.stroke(); ctx.setLineDash([]);
      }
      break;
  }
}

function dessinerArbre(ctx: CanvasRenderingContext2D, a: Arbre, X: (x: number) => number, Y: (y: number) => number, U: number): void {
  const x = X(a.x), y = Y(a.y), r = a.r * U;
  const c = [['#4f7d3a', '#2f4f22', '#6f9a52'], ['#5d8a43', '#3a5a2a', '#7aa55c'], ['#3c6630', '#223d1a', '#527f42']][a.sorte];
  ctx.fillStyle = 'rgba(0,0,0,0.15)'; ctx.beginPath(); ctx.ellipse(x + r * 0.15, y + r * 0.25, r, r * 0.8, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = c[0]; ctx.strokeStyle = c[1]; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = c[2]; ctx.beginPath(); ctx.arc(x - r * 0.3, y - r * 0.3, r * 0.35, 0, Math.PI * 2); ctx.fill();
}

function dessinerPic(ctx: CanvasRenderingContext2D, p: Pic, X: (x: number) => number, Y: (y: number) => number, U: number): void {
  const x = X(p.x), y = Y(p.y), w = 0.55 * p.s * U, h = 0.9 * p.s * U;
  ctx.strokeStyle = '#5b4a35'; ctx.lineWidth = 2;
  ctx.fillStyle = '#b09774'; ctx.beginPath(); ctx.moveTo(x - w, y); ctx.lineTo(x, y - h); ctx.lineTo(x + w, y); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#9c8463'; ctx.beginPath(); ctx.moveTo(x, y - h); ctx.lineTo(x + w, y); ctx.lineTo(x + w * 0.2, y); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#f4f1ea'; ctx.beginPath(); ctx.moveTo(x - w * 0.3, y - h * 0.7); ctx.lineTo(x, y - h); ctx.lineTo(x + w * 0.3, y - h * 0.7); ctx.closePath(); ctx.fill();
}

/** Une petite carte de toute l'île (pour le mode triche, puis le carnet) : 1 pixel pour `pas` cases. */
export function dessinerCarte(ctx: CanvasRenderingContext2D, t: Terrain, pas: number): void {
  const m = Math.floor(t.n / pas);
  const img = ctx.createImageData(m, m);
  for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) {
    const s = t.sol[j * pas * t.n + i * pas], c = (COULEURS[s] ?? ['#ff00ff'])[0];
    const k = (j * m + i) * 4;
    img.data[k] = parseInt(c.slice(1, 3), 16); img.data[k + 1] = parseInt(c.slice(3, 5), 16); img.data[k + 2] = parseInt(c.slice(5, 7), 16); img.data[k + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  const U = 1 / (t.tuile * pas);
  ctx.fillStyle = '#4f7d3a'; for (const a of t.arbres) if (a.sorte === 2 || hash(a.x, a.y) > 0.6) ctx.fillRect((a.x - t.x0) * U, (a.y - t.y0) * U, 1, 1);
  ctx.fillStyle = '#9c8463'; for (const p of t.pics) ctx.fillRect((p.x - t.x0) * U - 1, (p.y - t.y0) * U - 1, 2, 2);
  ctx.fillStyle = '#6b3a1c'; for (const b of t.batiments) { const w = Math.max(2, b.w * U), h = Math.max(2, b.h * U); ctx.fillRect((b.x - t.x0) * U - w / 2, (b.y - t.y0) * U - h / 2, w, h); }
}
