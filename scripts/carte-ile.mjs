// Dessine la carte de l'île à partir de docs/donnees/cartes/ile.json, ou une sous-carte (un zoom avec les bâtiments).
// Usage : node scripts/carte-ile.mjs [fichier.json]  → <nom>.svg et <nom>.png à côté du fichier
//   - ile.json : la carte de l'île ;
//   - une sous-carte (un fichier avec "vue") : le terrain de ile.json, zoomé, plus les bâtiments, champs, places…
//     et un panneau qui dit qui habite où (d'après contenu/pnj.json), avec des vérifications.
// Le dessin est déterministe : mêmes données, même image.
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const cartes = join(here, '..', 'docs', 'donnees', 'cartes');
const src = resolve(process.argv[2] ?? join(cartes, 'ile.json'));
const first = JSON.parse(readFileSync(src, 'utf8'));
const SC = first.vue ? first : null; // une sous-carte ?
const data = SC ? JSON.parse(readFileSync(join(cartes, 'ile.json'), 'utf8')) : first;
const base = src.replace(/\.json$/, '');

// --- Repère : unités de l'île → pixels -----------------------------------
const VIEW = SC ? SC.vue : [0, 0, 100, 100];
const S = SC ? SC.echelle : 10, M = 40, PANEL = SC ? 640 : 560;
const MAPW = VIEW[2] * S + 2 * M, MAPH = VIEW[3] * S + 2 * M, MAP = MAPW;
const W = MAPW + PANEL;
let H = MAPH; // agrandi plus bas si le panneau est plus long que la carte
const X = (u) => M + (u - VIEW[0]) * S, Y = (v) => M + (v - VIEW[1]) * S;
const Z = S / 10;                                  // le zoom par rapport à l'île
const GK = SC ? Math.min(1.9, 0.55 * Z + 0.35) : 1; // la taille des petits dessins
const RW = SC ? 0.6 * Z : 1;                        // l'épaisseur de l'eau et du sable
const inView = ([x, y], m = 2) => x > VIEW[0] - m && x < VIEW[0] + VIEW[2] + m && y > VIEW[1] - m && y < VIEW[1] + VIEW[3] + m;
const sc = (svg, x, y, k = GK) => (k === 1 ? svg : `<g transform="translate(${x.toFixed(1)},${y.toFixed(1)}) scale(${k.toFixed(3)}) translate(${(-x).toFixed(1)},${(-y).toFixed(1)})">${svg}</g>`);
const f = (n) => n.toFixed(1);
const rad = (a) => (a * Math.PI) / 180;

// Pseudo-aléa déterministe (pour placer arbres et montagnes sans grille visible).
const warnings = [];
const hash = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return s - Math.floor(s); };

function inPoly([x, y], poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}
function distSeg([px, py], [ax, ay], [bx, by]) {
  const dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy;
  const t = l ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / l)) : 0;
  return Math.hypot(px - ax - t * dx, py - ay - t * dy);
}
const distLine = (p, pts) => Math.min(...pts.slice(1).map((b, i) => distSeg(p, pts[i], b)));
const inEllipse = ([x, y], e, pad = 0) => ((x - e.cx) / (e.rx + pad)) ** 2 + ((y - e.cy) / (e.ry + pad)) ** 2 <= 1;

// Courbe lisse (Catmull-Rom → Bézier) en pixels.
function smooth(pts, closed = false) {
  const P = pts.map(([u, v]) => [X(u), Y(v)]);
  const n = P.length, get = (i) => closed ? P[(i + n) % n] : P[Math.max(0, Math.min(n - 1, i))];
  let d = `M${f(P[0][0])},${f(P[0][1])}`;
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += ` C${f(c1[0])},${f(c1[1])} ${f(c2[0])},${f(c2[1])} ${f(p2[0])},${f(p2[1])}`;
  }
  return closed ? d + ' Z' : d;
}

// --- La côte : un cercle légèrement irrégulier, presqu'îles et criques ----
const ile = data.ile;
const angDist = (a, b) => Math.abs(((a - b + 540) % 360) - 180);
function coastR(a) {
  const t = rad(a);
  let r = ile.r * (1 + 0.022 * Math.sin(3 * t + 0.5) + 0.014 * Math.sin(7 * t + 1.3) + 0.008 * Math.sin(13 * t + 2));
  for (const p of ile.presquiles ?? []) r += p.longueur * Math.exp(-Math.pow(angDist(a, p.angle) / p.largeur, 4));
  for (const c of ile.criques ?? []) r -= c.profondeur * Math.exp(-Math.pow(angDist(a, c.angle) / c.largeur, 4));
  return r;
}
const coastPt = (a, dr = 0) => { const r = coastR(a) + dr; return [ile.cx + r * Math.cos(rad(a)), ile.cy + r * Math.sin(rad(a))]; };
const onLand = ([x, y], margin = 0) => {
  const a = (Math.atan2(y - ile.cy, x - ile.cx) * 180) / Math.PI;
  return Math.hypot(x - ile.cx, y - ile.cy) < coastR((a + 360) % 360) - margin;
};
const coast = [];
for (let a = 0; a < 360; a += 1.5) coast.push(coastPt(a));
const coastPath = smooth(coast, true);
const arc = ([a0, a1], dr = 0) => { const pts = []; for (let a = a0; a <= a1; a += 1.5) pts.push(coastPt(a, dr)); return smooth(pts); };

// --- Petits dessins -----------------------------------------------------
const g = {
  mountain(x, y, s = 1) {
    const w = 15 * s, h = 22 * s;
    return `<path d="M${f(x - w)},${f(y)} L${f(x)},${f(y - h)} L${f(x + w)},${f(y)} Z" fill="#b39773" stroke="#5c4630" stroke-width="1.4" stroke-linejoin="round"/>` +
      `<path d="M${f(x)},${f(y - h)} L${f(x + w)},${f(y)} L${f(x + w * 0.2)},${f(y)} Z" fill="#8f7454" opacity="0.6"/>` +
      `<path d="M${f(x - w * 0.32)},${f(y - h * 0.68)} L${f(x)},${f(y - h)} L${f(x + w * 0.32)},${f(y - h * 0.68)} L${f(x + w * 0.1)},${f(y - h * 0.6)} L${f(x - w * 0.1)},${f(y - h * 0.7)} Z" fill="#fbfaf5"/>`;
  },
  tree(x, y, s = 1, dense = false) {
    const [c, l, e] = dense ? ['#35602a', '#4a7a36', '#1f3a17'] : ['#4f7f3a', '#6b9a4c', '#2c4a20'];
    return `<rect x="${f(x - 1.2)}" y="${f(y)}" width="2.4" height="${f(5 * s)}" fill="#5a4129"/>` +
      `<circle cx="${f(x)}" cy="${f(y - 2 * s)}" r="${f(7 * s)}" fill="${c}" stroke="${e}" stroke-width="1.1"/>` +
      `<circle cx="${f(x - 2 * s)}" cy="${f(y - 4 * s)}" r="${f(2.5 * s)}" fill="${l}"/>`;
  },
  hill(x, y, s = 1) {
    return `<path d="M${f(x - 22 * s)},${f(y)} Q${f(x)},${f(y - 22 * s)} ${f(x + 22 * s)},${f(y)} Z" fill="#b7cf8a" stroke="#7d9658" stroke-width="1.2"/>`;
  },
  reed(x, y) {
    return `<ellipse cx="${f(x)}" cy="${f(y + 2)}" rx="9" ry="3" fill="#6f9fa6" opacity="0.7"/>` +
      `<path d="M${f(x - 4)},${f(y + 2)} l-2,-9 M${f(x)},${f(y + 2)} l0,-11 M${f(x + 4)},${f(y + 2)} l2,-9" stroke="#4d6b3c" stroke-width="1.4" fill="none"/>`;
  },
  rock(x, y, s = 1) {
    return `<path d="M${f(x - 6 * s)},${f(y + 3 * s)} L${f(x - 4 * s)},${f(y - 3 * s)} L${f(x + 1 * s)},${f(y - 5 * s)} L${f(x + 6 * s)},${f(y - 1 * s)} L${f(x + 5 * s)},${f(y + 3 * s)} Z" fill="#9c968b" stroke="#4f4a42" stroke-width="1.1" stroke-linejoin="round"/>` +
      `<path d="M${f(x + 1 * s)},${f(y - 5 * s)} L${f(x + 6 * s)},${f(y - 1 * s)} L${f(x + 5 * s)},${f(y + 3 * s)} L${f(x + 1 * s)},${f(y + 3 * s)} Z" fill="#7b766c"/>`;
  },
  sheep(x, y) {
    let s = '';
    for (const [dx, dy] of [[-12, 0], [3, -6], [12, 5]]) {
      s += `<ellipse cx="${f(x + dx)}" cy="${f(y + dy)}" rx="5.5" ry="4" fill="#fff" stroke="#555" stroke-width="0.9"/>` +
        `<circle cx="${f(x + dx + 5.5)}" cy="${f(y + dy - 1.5)}" r="2" fill="#333"/>`;
    }
    return s;
  },
  house(hx, hy, s = 1) {
    return `<rect x="${f(hx - 5 * s)}" y="${f(hy - 3 * s)}" width="${f(10 * s)}" height="${f(7 * s)}" fill="#efe3c8" stroke="#5b4630" stroke-width="0.9"/>` +
      `<path d="M${f(hx - 6.5 * s)},${f(hy - 3 * s)} L${f(hx)},${f(hy - 9 * s)} L${f(hx + 6.5 * s)},${f(hy - 3 * s)} Z" fill="#b5523b" stroke="#5b4630" stroke-width="0.9"/>`;
  },
  flag(x, y, color) {
    return `<path d="M${f(x)},${f(y)} l0,-20" stroke="#3f3424" stroke-width="1.6"/><path d="M${f(x)},${f(y - 20)} l13,4 l-13,4 Z" fill="${color}" stroke="#3f3424" stroke-width="0.8"/>`;
  },
  houses(x, y, n, radius) {
    const pts = [];
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + 0.4, rr = radius * (0.35 + 0.65 * hash(i, 7));
      pts.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr * 0.8]);
    }
    return pts.sort((a, b) => a[1] - b[1]).map(([hx, hy]) => g.house(hx, hy)).join('');
  },
  keep(x, y, color, big = 1) {
    const w = 11 * big, h = 18 * big;
    return `<rect x="${f(x - w)}" y="${f(y - h)}" width="${f(2 * w)}" height="${f(h)}" fill="#d9d0bd" stroke="#3f3424" stroke-width="1.4"/>` +
      [-w, -w / 3, w / 3].map((dx) => `<rect x="${f(x + dx)}" y="${f(y - h - 4)}" width="${f(w * 2 / 3 - 1)}" height="4" fill="#d9d0bd" stroke="#3f3424" stroke-width="1"/>`).join('') +
      `<path d="M${f(x)},${f(y - h - 4)} l0,-12" stroke="#3f3424" stroke-width="1.2"/>` +
      `<path d="M${f(x)},${f(y - h - 16)} l10,3 l-10,3 Z" fill="${color}"/>` +
      `<path d="M${f(x - 3.5)},${f(y)} l0,-6 a3.5,3.5 0 0 1 7,0 l0,6 Z" fill="#3f3424"/>`;
  },
  castle(x, y, color) {
    return g.keep(x - 9, y + 4, color, 0.7) + g.keep(x + 9, y + 4, color, 0.7) + g.keep(x, y, color, 1.1);
  },
  walls(x, y, r) {
    return `<ellipse cx="${f(x)}" cy="${f(y)}" rx="${f(r)}" ry="${f(r * 0.82)}" fill="none" stroke="#6d6252" stroke-width="4" stroke-dasharray="10 3"/>`;
  },
  throne(x, y) {
    return `<path d="M${f(x - 10)},${f(y + 8)} l0,-10 a10,10 0 0 1 20,0 l0,10 Z" fill="#2e2418" stroke="#1a140c" stroke-width="1.2"/>` + g.crown(x, y - 13);
  },
  crown(x, y) {
    return `<path d="M${f(x - 7)},${f(y + 4)} l3,-8 l4,5 l4,-5 l3,8 Z" fill="#e3b53b" stroke="#7a5a10" stroke-width="1"/>`;
  },
  cascade(x, y) {
    return `<rect x="${f(x - 3)}" y="${f(y - 9)}" width="6" height="16" fill="#8ec3dc"/>` +
      `<path d="M${f(x - 1.5)},${f(y - 8)} l0,14 M${f(x + 1.5)},${f(y - 6)} l0,12" stroke="#fff" stroke-width="1.2"/>` +
      `<ellipse cx="${f(x)}" cy="${f(y + 8)}" rx="6" ry="2.5" fill="#fff" opacity="0.8"/>`;
  },
  pits(x, y) {
    let s = '';
    for (const [dx, dy, w, h] of [[-14, -6, 12, 8], [2, -9, 11, 7], [-6, 5, 13, 8], [9, 3, 9, 7]])
      s += `<rect x="${f(x + dx)}" y="${f(y + dy)}" width="${w}" height="${h}" fill="#7a5a3a" stroke="#4a3520" stroke-width="1"/><rect x="${f(x + dx + 2)}" y="${f(y + dy + 2)}" width="${w - 4}" height="${h - 4}" fill="#5b8a8f" opacity="0.5"/>`;
    return s + `<path d="M${f(x + 14)},${f(y - 14)} l-6,12 M${f(x + 11)},${f(y - 15)} l6,3" stroke="#3a342c" stroke-width="2"/>`;
  },
  mine(x, y) {
    return `<path d="M${f(x - 11)},${f(y + 7)} l0,-6 a11,10 0 0 1 22,0 l0,6 Z" fill="#7d7468" stroke="#3a342c" stroke-width="1.2"/>` +
      `<path d="M${f(x - 6)},${f(y + 7)} l0,-5 a6,6 0 0 1 12,0 l0,5 Z" fill="#1e1a15"/>` +
      `<path d="M${f(x + 9)},${f(y - 12)} l10,10 M${f(x + 6)},${f(y - 5)} q6,-10 16,-6" stroke="#3a342c" stroke-width="2" fill="none"/>`;
  },
  boat(x, y, s = 1) {
    return `<path d="M${f(x - 10 * s)},${f(y)} l${f(20 * s)},0 l${f(-4 * s)},${f(6 * s)} l${f(-12 * s)},0 Z" fill="#7a5233" stroke="#3d2814" stroke-width="1"/>` +
      `<path d="M${f(x)},${f(y)} l0,${f(-18 * s)} l${f(11 * s)},${f(14 * s)} Z" fill="#f4efe1" stroke="#555" stroke-width="0.8"/>`;
  },
  bigShip(x, y, color) {
    return `<path d="M${f(x - 30)},${f(y - 2)} L${f(x + 30)},${f(y - 2)} L${f(x + 22)},${f(y + 10)} L${f(x - 24)},${f(y + 10)} Z" fill="#6e4a2c" stroke="#2e1d0e" stroke-width="1.5"/>` +
      `<path d="M${f(x - 30)},${f(y - 2)} l-4,-6 l10,0 Z" fill="#6e4a2c" stroke="#2e1d0e" stroke-width="1"/>` +
      [-14, 4].map((dx, i) => `<path d="M${f(x + dx)},${f(y - 2)} l0,${i ? -34 : -28}" stroke="#2e1d0e" stroke-width="1.6"/>` +
        `<path d="M${f(x + dx - 10)},${f(y - (i ? 30 : 25))} q10,6 20,0 l0,${i ? 18 : 15} q-10,5 -20,0 Z" fill="#f4efe1" stroke="#555" stroke-width="0.9"/>`).join('') +
      `<path d="M${f(x + 4)},${f(y - 36)} l13,4 l-13,4 Z" fill="${color}"/>` + g.crown(x + 22, y - 12);
  },
  mill(x, y) {
    let spokes = '';
    for (let i = 0; i < 4; i++) { const a = (i * Math.PI) / 4; spokes += `M${f(x - 7 * Math.cos(a))},${f(y - 7 * Math.sin(a))} L${f(x + 7 * Math.cos(a))},${f(y + 7 * Math.sin(a))} `; }
    return `<rect x="${f(x)}" y="${f(y - 11)}" width="13" height="12" fill="#efe3c8" stroke="#5b4630" stroke-width="1"/>` +
      `<path d="M${f(x - 2)},${f(y - 11)} l8.5,-7 l8.5,7 Z" fill="#8a5a3c" stroke="#5b4630" stroke-width="1"/>` +
      `<circle cx="${f(x)}" cy="${f(y)}" r="7" fill="#c9a679" stroke="#5b4630" stroke-width="1.3"/><path d="${spokes}" stroke="#5b4630" stroke-width="1.1"/>`;
  },
  bridge(x, y, angle, len = 34, levis = false) {
    const planks = [];
    for (let i = -len / 2 + 4; i < len / 2; i += 5) planks.push(`M${f(i)},-6 L${f(i)},6`);
    const moat = levis ? `<rect x="-6" y="-24" width="12" height="48" fill="#6eb0d4" stroke="#3f7fa6"/>` : '';
    return `<g transform="translate(${f(x)},${f(y)}) rotate(${angle})">${moat}` +
      `<rect x="${f(-len / 2)}" y="-7" width="${len}" height="14" fill="#a7743f" stroke="#3d2814" stroke-width="1.4"/>` +
      `<path d="${planks.join(' ')}" stroke="#6b4522" stroke-width="1"/>` +
      (levis ? `<path d="M${f(-len / 2)},-7 L${f(-len / 2 - 8)},-16 M${f(-len / 2)},7 L${f(-len / 2 - 8)},16" stroke="#333" stroke-width="1.4"/>` : '') +
      `</g>`;
  },
  stall(x, y) {
    return `<rect x="${f(x - 9)}" y="${f(y - 6)}" width="18" height="9" fill="#a7743f" stroke="#3d2814" stroke-width="1"/>` +
      `<path d="M${f(x - 11)},${f(y - 6)} L${f(x - 7)},${f(y - 14)} L${f(x + 7)},${f(y - 14)} L${f(x + 11)},${f(y - 6)} Z" fill="#d9d0bd" stroke="#3d2814" stroke-width="1"/>` +
      `<path d="M${f(x - 5)},${f(y - 14)} L${f(x - 6)},${f(y - 6)} M${f(x + 1)},${f(y - 14)} L${f(x + 1)},${f(y - 6)} M${f(x + 6)},${f(y - 14)} L${f(x + 7)},${f(y - 6)}" stroke="#b5523b" stroke-width="2.5"/>`;
  },
  camp(x, y) {
    return `<path d="M${f(x - 13)},${f(y + 6)} L${f(x - 3)},${f(y - 12)} L${f(x + 7)},${f(y + 6)} Z" fill="#9b3b2a" stroke="#4a1a10" stroke-width="1.3"/>` +
      `<path d="M${f(x - 3)},${f(y + 6)} L${f(x - 3)},${f(y - 3)} L${f(x + 1)},${f(y + 6)} Z" fill="#3a140c"/>` +
      `<path d="M${f(x + 10)},${f(y + 6)} l6,0 M${f(x + 13)},${f(y + 6)} q-4,-5 0,-11 q4,6 0,11" stroke="#d9772b" stroke-width="2" fill="#f2b03d"/>`;
  },
  beach(x, y) {
    return `<path d="M${f(x)},${f(y + 8)} l0,-26" stroke="#3f3424" stroke-width="2"/>` +
      `<path d="M${f(x)},${f(y - 18)} l16,5 l-16,5 Z" fill="#d23c2a" stroke="#3f3424" stroke-width="0.8"/>` +
      `<text x="${f(x + 5)}" y="${f(y - 9.5)}" font-family="DejaVu Sans" font-size="8" font-weight="700" fill="#fff">!</text>`;
  },
  routeSample(x, y) {
    return `<path d="M${f(x - 22)},${f(y)} L${f(x + 22)},${f(y)}" stroke="#f3ecd9" stroke-width="6"/><path d="M${f(x - 22)},${f(y)} L${f(x + 22)},${f(y)}" stroke="#8b6a43" stroke-width="3" stroke-dasharray="8 5"/>`;
  },
  routeNum(x, y, n) {
    return `<circle cx="${f(x)}" cy="${f(y)}" r="10" fill="#8b6a43" stroke="#f3ecd9" stroke-width="2"/>` +
      `<text x="${f(x)}" y="${f(y + 4.5)}" font-family="DejaVu Sans" font-size="13" font-weight="700" fill="#fff" text-anchor="middle">${n}</text>`;
  },
};

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const text = (x, y, s, { size = 13, weight = 400, style = 'normal', fill = '#2b2116', anchor = 'middle', halo = '#f3ecd9', family = 'DejaVu Serif' } = {}) =>
  `<text x="${f(x)}" y="${f(y)}" font-family="${family}" font-size="${size}" font-weight="${weight}" font-style="${style}" fill="${fill}" text-anchor="${anchor}" stroke="${halo}" stroke-width="${size > 16 ? 5 : 3.5}" stroke-linejoin="round" paint-order="stroke">${esc(s)}</text>`;
function wrap(s, n) {
  const out = []; let line = '';
  for (const w of s.split(' ')) { if ((line + ' ' + w).trim().length > n) { out.push(line.trim()); line = w; } else line += ' ' + w; }
  return [...out, line.trim()].filter(Boolean);
}
const centroid = (poly) => poly.reduce(([a, b], [x, y]) => [a + x / poly.length, b + y / poly.length], [0, 0]);

// ─── Les sous-cartes : bâtiments, champs, places, chemins locaux ───────────────
function pnjData() {
  if (!pnjData.d) pnjData.d = JSON.parse(readFileSync(join(here, '..', 'docs', 'donnees', 'contenu', 'pnj.json'), 'utf8'));
  return pnjData.d;
}
const STYLE = {
  'maison-1': { mur: '#dcc59d', toit: '#8d5c2c' }, 'maison-2': { mur: '#cfcac0', toit: '#a8452f' }, 'maison-3': { mur: '#b7bcc2', toit: '#4c5866' },
  'maison-0': { mur: '#e8dcc0', toit: '#b9a27a' },
  taverne: { mur: '#e3c07a', toit: '#7a3a1c' }, auberge: { mur: '#e3c07a', toit: '#7a3a1c' },
  caserne: { mur: '#bdb4a2', toit: '#584a38' }, capitainerie: { mur: '#bdb4a2', toit: '#2f4f6f' },
  atelier: { mur: '#d8c49e', toit: '#6c5536' }, forge: { mur: '#9a9389', toit: '#3d3a36' },
  herboristerie: { mur: '#cfe0b0', toit: '#5e7a3a' }, tissage: { mur: '#e4d6ee', toit: '#7a5b8c' },
  halle: { mur: '#ead9a6', toit: '#8b6a43' }, donjon: { mur: '#c9c2b4', toit: '#5a5146' }, chateau: { mur: '#d9d0bd', toit: '#7a6a52' },
  bergerie: { mur: '#d6c39b', toit: '#7d6a45' },
};
const scBats = () => (SC.batiments ?? []).map((b, i) => ({ ...b, num: i + 1 }));
const isBuilding = (b) => !['puits', 'etal', 'barque', 'grand_bateau', 'coupe', 'quai', 'chantier', 'enclos', 'repere',
  'tente', 'cabane', 'grotte', 'feu', 'coffre', 'guet', 'embuscade', 'herbes'].includes(b.type);

const MURS = { 1: '#b98a55', 2: '#c9c6bd', 3: '#9aa1a8' };
function batSvg(b) {
  const w = (b.w ?? 0.9) * S, h = (b.h ?? 0.7) * S, x = X(b.x) - w / 2, y = Y(b.y) - h / 2;
  if (b.type === 'tour') {
    const r = Math.max(w, h) / 2;
    return `<circle cx="${f(X(b.x) + 2.5)}" cy="${f(Y(b.y) + 3)}" r="${f(r)}" fill="#000" opacity="0.18"/>` +
      `<circle cx="${f(X(b.x))}" cy="${f(Y(b.y))}" r="${f(r)}" fill="#c9c2b4" stroke="#3f3424" stroke-width="1.6"/>` +
      `<circle cx="${f(X(b.x))}" cy="${f(Y(b.y))}" r="${f(r * 0.72)}" fill="none" stroke="#6d6252" stroke-width="${f(r * 0.28)}" stroke-dasharray="${f(r * 0.35)} ${f(r * 0.22)}"/>` +
      (b.drapeau ? g.flag(X(b.x), Y(b.y) - 2, b.drapeau) : '');
  }
  if (b.type === 'palais') {
    const cx = X(b.x), cy = Y(b.y);
    const hull = `M${f(cx - w / 2)},${f(cy)} Q${f(cx - w / 2 + w * 0.08)},${f(cy - h / 2)} ${f(cx - w / 3)},${f(cy - h / 2)} L${f(cx + w / 3)},${f(cy - h / 2)} Q${f(cx + w / 2 - w * 0.08)},${f(cy - h / 2)} ${f(cx + w / 2)},${f(cy)} Q${f(cx + w / 2 - w * 0.08)},${f(cy + h / 2)} ${f(cx + w / 3)},${f(cy + h / 2)} L${f(cx - w / 3)},${f(cy + h / 2)} Q${f(cx - w / 2 + w * 0.08)},${f(cy + h / 2)} ${f(cx - w / 2)},${f(cy)} Z`;
    const bw = w * 0.55, bh = h * 0.55, roof = SC.toit?.couleur ?? '#5a5146';
    return `<path d="${hull}" fill="#000" opacity="0.18" transform="translate(3,4)"/><path d="${hull}" fill="#6e4a2c" stroke="#2e1d0e" stroke-width="2"/>` +
      `<path d="${hull}" fill="none" stroke="#a7743f" stroke-width="1" transform="translate(${f(cx)},${f(cy)}) scale(0.85) translate(${f(-cx)},${f(-cy)})"/>` +
      `<rect x="${f(cx - bw / 2)}" y="${f(cy - bh / 2)}" width="${f(bw)}" height="${f(bh)}" fill="#d9d0bd" stroke="#3f3424" stroke-width="1.4"/>` +
      `<rect x="${f(cx - bw / 2 + 3)}" y="${f(cy - bh / 2 + 3)}" width="${f(bw - 6)}" height="${f(bh - 6)}" fill="${roof}"/>` +
      (b.drapeau ? g.flag(cx + bw / 2 - 4, cy - bh / 2 + 2, b.drapeau) : '') + g.crown(cx, cy - 4);
  }
  let st = STYLE[b.type === 'maison' ? `maison-${b.stade ?? 1}` : b.type] ?? STYLE['maison-1'];
  if (b.type === 'maison' && SC?.toit) st = { mur: MURS[b.stade ?? 1], toit: SC.toit.couleur };
  const k = Math.max(1.5, S / 14);
  let svg = `<rect x="${f(x + 2.5)}" y="${f(y + 3)}" width="${f(w)}" height="${f(h)}" fill="#000" opacity="0.18"/>` +
    `<rect x="${f(x)}" y="${f(y)}" width="${f(w)}" height="${f(h)}" fill="${st.mur}" stroke="#3f3424" stroke-width="1.2"/>` +
    `<rect x="${f(x + k)}" y="${f(y + k)}" width="${f(w - 2 * k)}" height="${f(h - 2 * k)}" fill="${st.toit}" opacity="0.92"/>`;
  svg += w >= h ? `<path d="M${f(x + k)},${f(y + h / 2)} L${f(x + w - k)},${f(y + h / 2)}" stroke="#2b2116" stroke-width="1" opacity="0.5"/>`
    : `<path d="M${f(x + w / 2)},${f(y + k)} L${f(x + w / 2)},${f(y + h - k)}" stroke="#2b2116" stroke-width="1" opacity="0.5"/>`;
  if (b.type === 'maison' && b.stade === 3) svg += `<rect x="${f(x)}" y="${f(y + h - k * 1.2)}" width="${f(w)}" height="${f(k * 1.2)}" fill="#2f3740"/>`;
  if (b.type === 'maison' && SC?.toit?.motif === 'chaume') {
    let hatch = ''; for (let xx = x + k + 2; xx < x + w - k; xx += 3) hatch += `M${f(xx)},${f(y + k)} l-1.5,${f(h - 2 * k)} `;
    svg += `<path d="${hatch}" stroke="#a8833a" stroke-width="0.8" opacity="0.8"/>`;
  }
  if (b.type === 'maison' && SC?.toit?.motif === 'lauze') {
    let rows = ''; for (let yy = y + k + 3; yy < y + h - k; yy += 3.5) rows += `M${f(x + k)},${f(yy)} L${f(x + w - k)},${f(yy)} `;
    svg += `<path d="${rows}" stroke="#4a4d52" stroke-width="0.8" opacity="0.8"/>`;
  }
  if (b.drapeau) svg += g.flag(x + w - 4, y + 2, b.drapeau);
  return svg;
}
function badge(b) {
  const w = (b.w ?? 0.9) * S, h = (b.h ?? 0.7) * S;
  const bx = isBuilding(b) ? X(b.x) - w / 2 + 2 : X(b.x) - 10, by = isBuilding(b) ? Y(b.y) - h / 2 + 2 : Y(b.y) - 10;
  return `<circle cx="${f(bx)}" cy="${f(by)}" r="8.5" fill="#fff" stroke="#3f3424" stroke-width="1.2"/>` +
    `<text x="${f(bx)}" y="${f(by + 3.8)}" font-family="DejaVu Sans" font-size="10" font-weight="700" fill="#2b2116" text-anchor="middle">${b.num}</text>`;
}
function smallSvg(b) {
  const x = X(b.x), y = Y(b.y), k = GK;
  switch (b.type) {
    case 'puits': return `<circle cx="${f(x)}" cy="${f(y)}" r="${f(6 * k)}" fill="#9c968b" stroke="#4f4a42" stroke-width="1.4"/><circle cx="${f(x)}" cy="${f(y)}" r="${f(3 * k)}" fill="#3f7fa6"/>`;
    case 'etal': return sc(g.stall(x, y + 4), x, y);
    case 'barque': return sc(g.boat(x, y, 0.8), x, y);
    case 'grand_bateau': return sc(g.boat(x, y, 1.3), x, y);
    case 'coupe': return `<g>${[[-8, 2], [6, -3], [2, 7]].map(([dx, dy]) => `<ellipse cx="${f(x + dx * k)}" cy="${f(y + dy * k)}" rx="${f(4 * k)}" ry="${f(2.6 * k)}" fill="#a7743f" stroke="#5a4129" stroke-width="1"/>`).join('')}</g>`;
    case 'quai': {
      const w = (b.w ?? 0.4) * S, h = (b.h ?? 2) * S;
      return `<rect x="${f(x - w / 2)}" y="${f(y - h / 2)}" width="${f(w)}" height="${f(h)}" fill="#a7743f" stroke="#3d2814" stroke-width="1.2"/>`;
    }
    case 'chantier': {
      const w = (b.w ?? 1.4) * S, h = (b.h ?? 1) * S;
      return `<rect x="${f(x - w / 2)}" y="${f(y - h / 2)}" width="${f(w)}" height="${f(h)}" fill="#e2d3ad" stroke="#6b4522" stroke-width="1.6" stroke-dasharray="6 4"/>` +
        `<path d="M${f(x - w / 4)},${f(y)} l${f(w / 2)},0 M${f(x - w / 4)},${f(y + 5)} l${f(w / 2)},0" stroke="#8b5a2b" stroke-width="3"/>`;
    }
    case 'enclos': return '';
    case 'tente': return sc(`<path d="M${f(x - 11)},${f(y + 7)} L${f(x)},${f(y - 10)} L${f(x + 11)},${f(y + 7)} Z" fill="${b.chef ? '#9b3b2a' : '#b9a27a'}" stroke="#4a3520" stroke-width="1.3"/>` +
      `<path d="M${f(x)},${f(y + 7)} L${f(x)},${f(y - 2)} L${f(x + 4)},${f(y + 7)} Z" fill="#3a2a18"/>`, x, y);
    case 'cabane': return sc(`<circle cx="${f(x)}" cy="${f(y)}" r="15" fill="#3f6b35" stroke="#24401f" stroke-width="1.2"/>` +
      `<circle cx="${f(x - 5)}" cy="${f(y - 5)}" r="5" fill="#5b8a4a" opacity="0.7"/>` +
      `<rect x="${f(x - 7)}" y="${f(y - 4)}" width="14" height="10" fill="#a7743f" stroke="#3d2814" stroke-width="1.2"/>` +
      `<path d="M${f(x - 9)},${f(y - 4)} L${f(x)},${f(y - 11)} L${f(x + 9)},${f(y - 4)} Z" fill="${b.chef ? '#9b3b2a' : '#7a5233'}" stroke="#3d2814" stroke-width="1"/>` +
      `<path d="M${f(x + 4)},${f(y + 6)} l0,9 M${f(x + 1)},${f(y + 9)} l6,0 M${f(x + 1)},${f(y + 12)} l6,0" stroke="#5a4129" stroke-width="1.3"/>`, x, y);
    case 'grotte': return sc(`<path d="M${f(x - 16)},${f(y + 8)} Q${f(x - 14)},${f(y - 14)} ${f(x)},${f(y - 15)} Q${f(x + 15)},${f(y - 14)} ${f(x + 16)},${f(y + 8)} Z" fill="#8f8577" stroke="#3a342c" stroke-width="1.4"/>` +
      `<path d="M${f(x - 8)},${f(y + 8)} Q${f(x - 7)},${f(y - 6)} ${f(x)},${f(y - 7)} Q${f(x + 7)},${f(y - 6)} ${f(x + 8)},${f(y + 8)} Z" fill="#1e1a15"/>` +
      (b.chef ? `<path d="M${f(x + 9)},${f(y - 13)} l0,-10 l9,3 l-9,3" fill="#9b3b2a" stroke="#3a342c" stroke-width="1"/>` : ''), x, y);
    case 'feu': return sc(`<circle cx="${f(x)}" cy="${f(y)}" r="9" fill="none" stroke="#6d675c" stroke-width="3" stroke-dasharray="3 2"/>` +
      `<path d="M${f(x)},${f(y + 5)} q-7,-7 0,-15 q7,8 0,15" fill="#f2b03d" stroke="#d9772b" stroke-width="1.6"/>`, x, y);
    case 'coffre': return sc(`<rect x="${f(x - 8)}" y="${f(y - 5)}" width="16" height="11" rx="2" fill="#8b5a2b" stroke="#3d2814" stroke-width="1.3"/>` +
      `<path d="M${f(x - 8)},${f(y - 1)} l16,0" stroke="#d4a72c" stroke-width="2"/><circle cx="${f(x)}" cy="${f(y + 1)}" r="1.8" fill="#d4a72c"/>`, x, y);
    case 'guet': return sc(`<circle cx="${f(x)}" cy="${f(y)}" r="11" fill="none" stroke="#7a2516" stroke-width="1.5" stroke-dasharray="3 3"/>` +
      `<ellipse cx="${f(x)}" cy="${f(y)}" rx="6" ry="3.6" fill="#fff" stroke="#3a342c" stroke-width="1.2"/><circle cx="${f(x)}" cy="${f(y)}" r="2" fill="#3a342c"/>`, x, y);
    case 'embuscade': return sc(`<path d="M${f(x - 8)},${f(y - 8)} L${f(x + 8)},${f(y + 8)} M${f(x + 8)},${f(y - 8)} L${f(x - 8)},${f(y + 8)}" stroke="#b5231a" stroke-width="3.2" stroke-linecap="round"/>` +
      `<path d="M${f(x - 10)},${f(y + 4)} l4,4 M${f(x + 10)},${f(y + 4)} l-4,4" stroke="#5a1a10" stroke-width="2.4"/>`, x, y);
    case 'herbes': return sc([[-8, 2], [0, -4], [8, 3], [-2, 6], [5, -8]].map(([dx, dy]) => `<path d="M${f(x + dx)},${f(y + dy + 4)} q-3,-6 -1,-9 M${f(x + dx)},${f(y + dy + 4)} q1,-7 4,-8 M${f(x + dx)},${f(y + dy + 4)} l0,-8" stroke="#6f9a3a" stroke-width="1.6" fill="none"/>` +
      `<circle cx="${f(x + dx)}" cy="${f(y + dy - 4)}" r="1.6" fill="#c2577a"/>`).join(''), x, y);
  }
  return '';
}
function drawSousCarte(layer) {
  const bats = scBats();
  if (layer === 'sol') {
    for (const c of SC.clairieres ?? []) out.push(`<path d="${smooth(c, true)}" fill="#c9dc96" stroke="#9db872" stroke-width="1.2" opacity="0.95"/>`);
    for (const pl of SC.places ?? []) out.push(`<path d="${smooth(pl.forme, true)}" fill="#e6d9b8" stroke="#b5a27a" stroke-width="1.2"/>`);
    for (const c of SC.champs ?? []) {
      out.push(`<path d="${smooth(c.forme, true)}" fill="#e6cf7a" stroke="#b49a4a" stroke-width="1.2"/>`);
      const [cx, cy] = centroid(c.forme);
      const pts = c.forme; const xs = pts.map((q) => q[0]), ys = pts.map((q) => q[1]);
      let furrows = '';
      for (let yy = Math.min(...ys) + 0.35; yy < Math.max(...ys); yy += 0.45) {
        const segs = []; for (let xx = Math.min(...xs); xx <= Math.max(...xs); xx += 0.2) if (inPoly([xx, yy], pts)) segs.push(xx);
        if (segs.length > 1) furrows += `M${f(X(segs[0]))},${f(Y(yy))} L${f(X(segs[segs.length - 1]))},${f(Y(yy))} `;
      }
      out.push(`<path d="${furrows}" stroke="#c9ad55" stroke-width="1.4" fill="none"/>`);
    }
    for (const e of (SC.batiments ?? []).filter((b) => b.type === 'enclos')) out.push(`<path d="${smooth(e.forme, true)}" fill="#dcebaa" stroke="#7a5a33" stroke-width="2" stroke-dasharray="5 3"/>`);
    for (const c of SC.carrieres ?? []) out.push(`<path d="${smooth(c.forme, true)}" fill="#b8b2a6" stroke="#6d675c" stroke-width="1.5"/>`);
    for (const dv of SC.douves ?? []) out.push(`<path d="M${dv.map(([x, y]) => `${f(X(x))},${f(Y(y))}`).join(' L')} Z" fill="#6eb0d4" stroke="#3f7fa6" stroke-width="2"/>`);
    for (const c of SC.fosses ?? []) {
      out.push(`<path d="M${c.forme.map(([x, y]) => `${f(X(x))},${f(Y(y))}`).join(' L')} Z" fill="#7a5a3a" stroke="#4a3520" stroke-width="1.5"/>`);
      const [cx, cy] = centroid(c.forme);
      out.push(`<ellipse cx="${f(X(cx))}" cy="${f(Y(cy))}" rx="${f(0.45 * S)}" ry="${f(0.25 * S)}" fill="#5b8a8f" opacity="0.6"/>`);
      out.push(`<path d="M${f(X(cx) + 0.5 * S)},${f(Y(cy) - 0.4 * S)} l${f(-0.25 * S)},${f(0.45 * S)}" stroke="#3a342c" stroke-width="2.5"/>`);
    }
    for (const q of SC.quais ?? []) {
      const pts = q.forme.map(([x, y]) => `${f(X(x))},${f(Y(y))}`).join(' L');
      out.push(`<path d="M${pts} Z" fill="#9c6a3a" stroke="#4a2e14" stroke-width="2"/>`);
      const xs = q.forme.map((p) => p[0]), ys = q.forme.map((p) => p[1]);
      let planks = '';
      if (q.sens === 'vertical') { for (let yy = Math.min(...ys) + 0.25; yy < Math.max(...ys); yy += 0.25) { const segs = []; for (let xx = Math.min(...xs); xx <= Math.max(...xs); xx += 0.05) if (inPoly([xx, yy], q.forme)) segs.push(xx); if (segs.length > 1) planks += `M${f(X(segs[0]))},${f(Y(yy))} L${f(X(segs[segs.length - 1]))},${f(Y(yy))} `; } }
      else { for (let xx = Math.min(...xs) + 0.25; xx < Math.max(...xs); xx += 0.25) { const segs = []; for (let yy = Math.min(...ys); yy <= Math.max(...ys); yy += 0.05) if (inPoly([xx, yy], q.forme)) segs.push(yy); if (segs.length > 1) planks += `M${f(X(xx))},${f(Y(segs[0]))} L${f(X(xx))},${f(Y(segs[segs.length - 1]))} `; } }
      out.push(`<path d="${planks}" stroke="#6b4522" stroke-width="1" opacity="0.7"/>`);
    }
    for (const r of SC.chemins ?? []) {
      if (r.sentier) { out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#a88d63" stroke-width="2" stroke-dasharray="2 4" stroke-linecap="round"/>`); continue; }
      out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#cdb48a" stroke-width="${f(0.45 * S)}" stroke-linecap="round" stroke-linejoin="round"/>`);
      out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#e3d2a9" stroke-width="${f(0.3 * S)}" stroke-linecap="round" stroke-linejoin="round"/>`);
    }
    for (const m of SC.murailles ?? []) {
      const ep = m.epaisseur ?? 1;
      out.push(`<path d="${smooth(m.points, !m.ouverte)}" fill="none" stroke="#6d6252" stroke-width="${f(0.32 * S * ep)}" stroke-linecap="square"/>`);
      out.push(`<path d="${smooth(m.points, !m.ouverte)}" fill="none" stroke="#9b917f" stroke-width="${f(0.18 * S * ep)}" stroke-dasharray="${f(0.25 * S)} ${f(0.12 * S)}"/>`);
      for (const [gx, gy] of m.portes ?? []) out.push(`<rect x="${f(X(gx) - 0.35 * S)}" y="${f(Y(gy) - 0.35 * S)}" width="${f(0.7 * S)}" height="${f(0.7 * S)}" fill="#8b6a43" stroke="#3d2814" stroke-width="1.5"/>`);
    }
  }
  if (layer === 'batiments') {
    for (const b of bats.filter((b) => !isBuilding(b))) out.push(smallSvg(b));
    for (const b of [...bats.filter(isBuilding)].sort((a, c) => a.y - c.y)) out.push(batSvg(b));
  }
  if (layer === 'etiquettes') {
    for (const b of bats) out.push(badge(b));
    for (const b of bats.filter((b) => b.etiquette)) {
      const h = (b.h ?? 0.7) * S;
      out.push(text(X(b.x), Y(b.y) + (isBuilding(b) ? h / 2 + 13 : 22), b.nom, { size: 11.5, weight: 700 }));
    }
    for (const c of SC.champs ?? []) { const [cx, cy] = centroid(c.forme); out.push(text(X(cx), Y(cy) + 4, c.nom, { size: 11, style: 'italic', fill: '#5a4a1a' })); }
    for (const pl of SC.places ?? []) if (pl.nom) { const [cx, cy] = centroid(pl.forme); out.push(text(X(cx), Y(cy) + 4, pl.nom, { size: 11, style: 'italic' })); }
    for (const c of SC.carrieres ?? []) { const [cx, cy] = centroid(c.forme); out.push(text(X(cx), Y(cy) + 4, c.nom, { size: 11, style: 'italic' })); }
    for (const c of SC.fosses ?? []) { const [cx, cy] = centroid(c.forme); out.push(text(X(cx), Y(cy) + 0.75 * S, c.nom, { size: 11, style: 'italic' })); }
    for (const q of SC.quais ?? []) if (q.nom) { const [cx, cy] = centroid(q.forme); out.push(text(X(cx), Y(cy) + 4, q.nom, { size: 12, style: 'italic', weight: 700 })); }
    for (const l of SC.etiquettes ?? []) out.push(text(X(l.x), Y(l.y), l.texte, { size: l.taille ?? 15, style: 'italic', weight: l.gras ? 700 : 400, fill: '#3b2f1e' }));
  }
}

function verifierSousCarte() {
  const d = pnjData(), bats = scBats();
  const refs = new Set(bats.map((b) => b.ref).filter(Boolean));
  const known = new Set([...d.maisons.map((h) => h.id), ...d.lieux_de_travail.map((w) => w.id)]);
  for (const b of bats) {
    if (b.ref && !known.has(b.ref)) warnings.push(`n° ${b.num} ${b.nom} : référence inconnue (${b.ref})`);
    if (!isBuilding(b)) continue;
    const hw = (b.w ?? 0.9) / 2, hh = (b.h ?? 0.7) / 2;
    const corners = [[b.x - hw, b.y - hh], [b.x + hw, b.y - hh], [b.x - hw, b.y + hh], [b.x + hw, b.y + hh]];
    if (b.type === 'palais') continue;
    if (corners.some((c) => !onLand(c, 0.2))) warnings.push(`n° ${b.num} ${b.nom} : touche la mer`);
    if (corners.some((c) => eaux.some((e) => inEllipse(c, e, 0.3)))) warnings.push(`n° ${b.num} ${b.nom} : dans l'eau (${eaux.find((e) => corners.some((c) => inEllipse(c, e, 0.3))).id})`);
    for (const r of rivers) if (corners.concat([[b.x, b.y]]).some((c) => distLine(c, r.points) < r.largeur * 0.4 + 0.25)) warnings.push(`n° ${b.num} ${b.nom} : sur la ${r.nom}`);
    for (const o of bats) if (o.num > b.num && isBuilding(o) && Math.abs(o.x - b.x) < hw + (o.w ?? 0.9) / 2 && Math.abs(o.y - b.y) < hh + (o.h ?? 0.7) / 2) warnings.push(`n° ${b.num} et n° ${o.num} se chevauchent`);
  }
  if (SC.camp) {
    const dorment = new Set(bats.flatMap((b) => b.dort ?? []));
    for (const id of bats.flatMap((b) => b.dort ?? [])) if (!d.pnj.some((p) => p.id === id)) warnings.push(`personnage inconnu : ${id}`);
    for (const p of d.pnj.filter((p) => p.maison === SC.camp)) if (!dorment.has(p.id)) warnings.push(`${p.prenom} ${p.nom} ne dort nulle part`);
  }
  for (const k of SC.royaumes ?? []) {
    for (const h of d.maisons.filter((h) => h.royaume === k && (SC.lieux ? SC.lieux.includes(h.lieu) : true))) if (!refs.has(h.id)) warnings.push(`maison non placée : ${h.id}`);
    for (const w of d.lieux_de_travail.filter((w) => w.royaume === k && (SC.lieux ? SC.lieux.includes(w.lieu) : true))) if (!refs.has(w.id)) warnings.push(`lieu de travail non placé : ${w.id}`);
  }
}

function panneauSousCarte() {
  verifierSousCarte();
  const d = pnjData(), bats = scBats();
  const who = (p) => `${p.prenom} ${p.nom}`;
  const label = (p) => `${who(p)} (${p.role}${p.grade && p.grade !== p.role ? ', ' + p.grade : ''}, ${p.age} ans)`;
  const h2 = (t) => { out.push(text(px, py, t, { size: 16, weight: 700, anchor: 'start' })); py += 22; };
  out.push(text(px, py, SC.titre, { size: 21, weight: 700, anchor: 'start' })); py += 24;
  if (SC.sous_titre) { wrap(SC.sous_titre, 80).forEach((ln) => { out.push(text(px, py, ln, { size: 12.5, style: 'italic', anchor: 'start', fill: '#6b5b3e' })); py += 16; }); py += 14; }
  h2('Légende');
  if (SC.camp) {
    const U = (px_, py_) => ({ x: VIEW[0] + (px_ - M) / S, y: VIEW[1] + (py_ - M) / S });
    const legC = [['tente', 'tente (rouge : le chef)'], ['cabane', 'cabane dans un arbre'], ['grotte', 'grotte, caverne (drapeau : le chef)'], ['barque', 'bateau (on y dort)'],
      ['feu', 'le feu du camp'], ['coffre', 'le butin de la bande'], ['guet', 'poste de guet'], ['embuscade', "lieu d'embuscade possible"], ['herbes', 'coin de cueillette']];
    const present = new Set(bats.map((b) => (b.type === 'grand_bateau' ? 'barque' : b.type)));
    const legF = legC.filter(([k]) => present.has(k));
    legF.forEach(([k, t], i) => {
      const col = i % 2, x = px + col * 300, y = py + Math.floor(i / 2) * 34;
      out.push(`<g transform="translate(${x + 13},${y - 2}) scale(${f(1.15 / GK)}) translate(${-(x + 13)},${-(y - 2)})">${smallSvg({ type: k, ...U(x + 13, y - 2) })}</g>`);
      out.push(text(x + 38, y + 2, t, { size: 12, anchor: 'start' }));
    });
    py += Math.ceil(legF.length / 2) * 34;
    out.push(`<path d="M${px},${py - 4} l26,0" stroke="#a88d63" stroke-width="2" stroke-dasharray="2 4"/>`); out.push(text(px + 38, py, 'sentier du camp', { size: 12, anchor: 'start' }));
    if (SC.clairieres) { out.push(`<rect x="${px + 300}" y="${py - 12}" width="26" height="18" fill="#c9dc96" stroke="#9db872"/>`); out.push(text(px + 338, py + 2, 'clairière', { size: 12, anchor: 'start' })); }
  } else {
    const leg = [['maison-1', 'maison de stade 1 : murs de bois'], ['maison-2', 'maison de stade 2 : murs de pierre'], ['maison-3', 'maison de stade 3 : murs de pierre et fer'], ['taverne', 'taverne, auberge'], ['caserne', 'caserne, capitainerie'], ['atelier', 'atelier, forge, herboristerie, tissage']];
    leg.forEach(([k, t], i) => {
      const col = i % 2, x = px + col * 300, y = py + Math.floor(i / 2) * 26;
      let st = STYLE[k];
      if (SC.toit && k.startsWith('maison-')) st = { mur: MURS[+k.slice(-1)], toit: SC.toit.couleur };
      out.push(`<rect x="${x}" y="${y - 12}" width="26" height="18" fill="${st.mur}" stroke="#3f3424"/><rect x="${x + 3}" y="${y - 9}" width="20" height="12" fill="${st.toit}"/>`);
      out.push(text(x + 34, y + 2, t, { size: 12, anchor: 'start' }));
    });
    py += Math.ceil(leg.length / 2) * 26 + 6;
    if (SC.toit) { out.push(text(px, py + 2, `Les toits des maisons ont la couleur du royaume : ${SC.toit.nom}.`, { size: 12, anchor: 'start', style: 'italic' })); py += 24; }
    out.push(`<rect x="${px}" y="${py - 12}" width="26" height="18" fill="#e6cf7a" stroke="#b49a4a"/>`); out.push(text(px + 34, py + 2, 'champ (on y lit qui le cultive)', { size: 12, anchor: 'start' }));
    out.push(`<rect x="${px + 300}" y="${py - 12}" width="26" height="18" fill="#e6d9b8" stroke="#b5a27a"/>`); out.push(text(px + 334, py + 2, 'place, marché', { size: 12, anchor: 'start' }));
  }
  py += 34;
  h2(SC.camp ? 'Qui dort et travaille où' : 'Qui habite et travaille où');
  for (const b of bats) {
    const lines = [];
    const habitants = b.dort ? b.dort.map((id) => d.pnj.find((p) => p.id === id)).filter(Boolean)
      : b.ref && b.type !== 'feu' ? d.pnj.filter((p) => p.maison === b.ref) : [];
    const travailleurs = b.type === 'feu' ? [] : d.pnj.filter((p) => p.travail && (p.travail === b.ref || (b.travail && p.travail === b.travail && p.royaume === (b.royaume ?? SC.royaumes?.[0]))));
    if (habitants.length) lines.push((b.dort ? 'dort ici : ' : 'vit ici : ') + habitants.map(label).join(' ; '));
    const tr = travailleurs.filter((p) => !habitants.includes(p));
    if (tr.length) lines.push('travaille ici : ' + tr.map(label).join(' ; '));
    if (b.note) lines.push(b.note);
    out.push(`<circle cx="${px + 9}" cy="${py - 4}" r="9" fill="#fff" stroke="#3f3424" stroke-width="1.2"/>`);
    out.push(text(px + 9, py, String(b.num), { size: 10.5, weight: 700, halo: '#fff', family: 'DejaVu Sans' }));
    const st = b.type === 'maison' ? ` (stade ${b.stade ?? 1})` : '';
    out.push(text(px + 26, py, b.nom + st, { size: 12.5, weight: 700, anchor: 'start' })); py += 15;
    for (const l of lines) wrap(l, 88).forEach((ln) => { out.push(text(px + 26, py, ln, { size: 11.5, anchor: 'start' })); py += 14; });
    py += 6;
  }
  for (const c of [...(SC.champs ?? []), ...(SC.fosses ?? [])]) {
    const ps = d.pnj.filter((p) => p.travail === c.nom && p.royaume === (SC.royaumes?.[0]));
    out.push(text(px + 26, py, `${c.nom[0].toUpperCase() + c.nom.slice(1)} : ${ps.length ? ps.map(who).join(', ') : 'libre'}`, { size: 12, anchor: 'start' })); py += 16;
  }
  py += 14;
  h2('Vérifications');
  if (!warnings.length) { out.push(text(px, py, '✓ tout est placé, rien ne touche l’eau, rien ne se chevauche', { size: 12.5, anchor: 'start' })); py += 18; }
  for (const w of warnings) { wrap('⚠ ' + w, 88).forEach((ln) => { out.push(text(px, py, ln, { size: 12, anchor: 'start', fill: '#8a2a1a' })); py += 15; }); }
  if (SC.notes) { py += 12; h2('Notes'); for (const n of SC.notes) { wrap('• ' + n, 86).forEach((ln, i) => { out.push(text(px + (i ? 10 : 0), py, ln, { size: 12, anchor: 'start' })); py += 15; }); py += 3; } }
}


// --- Le dessin ------------------------------------------------------------
const SEA = '#a8cfda', SAND = '#e7d8a6';
const rivers = data.rivieres, routes = data.routes ?? [], eaux = data.eaux ?? [];
const out = [];
out.push('@@SVG@@');
out.push(`<defs><clipPath id="terre"><path d="${coastPath}"/></clipPath>` +
  `<pattern id="vagues" width="60" height="34" patternUnits="userSpaceOnUse"><path d="M6,18 q6,-6 12,0 q6,6 12,0" stroke="#86b6c4" stroke-width="1.4" fill="none"/><path d="M36,6 q5,-5 10,0" stroke="#86b6c4" stroke-width="1.2" fill="none"/></pattern></defs>`);
// Mer
out.push(`<rect width="${MAPW}" height="4000" fill="${SEA}"/><rect width="${MAPW}" height="4000" fill="url(#vagues)"/>`);
for (const [x, y] of SC ? [] : [[50, 1.5], [97, 30], [1.5, 22], [50, 98.5]]) out.push(text(X(x), Y(y) + 5, 'MER', { size: 15, style: 'italic', fill: '#3e6f80', halo: SEA }));
// Rivage : sable partout, rochers là où il n'y a pas de plage, plage d'arrivée plus large
out.push(`<path d="${coastPath}" fill="${SAND}" stroke="${SAND}" stroke-width="${f(18 * RW)}" stroke-linejoin="round"/>`);
for (const r of ile.rochers ?? []) out.push(`<path d="${arc(r)}" fill="none" stroke="#a7a198" stroke-width="${f(18 * RW)}" stroke-linecap="round"/>`);
if (ile.plage) out.push(`<path d="${arc(ile.plage, 0.6)}" fill="none" stroke="#f1e2a9" stroke-width="${f(30 * RW)}" stroke-linecap="round"/>`);
out.push(`<path d="${coastPath}" fill="#cddf9f"/>`);

const zoneFill = { montagne: '#d2c09b', prairie: '#dcebaa', foret: '#a6c47f', foret_colline: '#b2cd86', foret_dense: '#7fa565', marais: '#a9c0a0', champs: '#e4d58c' };
const towns = data.lieux.filter((l) => ['ville', 'hameau', 'ville_crique', 'marchand'].includes(l.type));
const nearTown = (p, pad = 0) => towns.some((l) => Math.hypot(l.x - p[0], l.y - p[1]) < (l.type === 'hameau' || l.type === 'marchand' ? 2.6 : (l.rayon ?? 3) + 2) + pad);
const nearRoute = (p, d) => routes.some((r) => distLine(p, r.points) < d);
out.push(`<g clip-path="url(#terre)">`);
for (const z of data.zones) {
  out.push(`<path d="${smooth(z.forme, true)}" fill="${zoneFill[z.type]}"/>`);
  if (z.type === 'champs' && !SC) {
    let k = 0;
    for (let x = 60; x < 100; x += 3.2) for (let y = 30; y < 75; y += 2.6) {
      const p = [x + hash(x, y) * 0.6, y];
      if (!inPoly(p, z.forme) || rivers.some((r) => distLine(p, r.points) < 1.9) || nearTown(p, 0.5) || nearRoute(p, 1.4)) continue;
      if (data.lieux.some((l) => ['moulin', 'pont'].includes(l.type) && Math.hypot(l.x - p[0], l.y - p[1]) < 2.4)) continue;
      const c = ['#e9d27a', '#d8c068', '#c8d68a', '#e2c35f'][k++ % 4];
      out.push(`<rect x="${f(X(p[0]) - 13)}" y="${f(Y(p[1]) - 10)}" width="27" height="20" fill="${c}" stroke="#b49a4a" stroke-width="0.7" transform="rotate(${f((hash(y, x) - 0.5) * 14)} ${f(X(p[0]))} ${f(Y(p[1]))})"/>`);
    }
  }
}
out.push(`</g>`);

// Rivières
for (const r of rivers) out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#3f7fa6" stroke-width="${f(r.largeur * 7 * RW + 2.5)}" stroke-linecap="round" stroke-linejoin="round"/>`);
for (const r of rivers) out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#6eb0d4" stroke-width="${f(r.largeur * 7 * RW)}" stroke-linecap="round" stroke-linejoin="round"/>`);

out.push(`<path d="${coastPath}" fill="none" stroke="#6b5b3e" stroke-width="2.2"/>`);
// Criques et lacs (après le contour de la côte : l'embouchure reste ouverte)
for (const e of eaux) {
  const el = (extra) => `<ellipse cx="${f(X(e.cx))}" cy="${f(Y(e.cy))}" rx="${f(e.rx * S)}" ry="${f(e.ry * S)}" ${extra}/>`;
  if (e.type === 'crique') {
    // embouchure : direction (degrés) depuis le centre de la crique ; le chenal s'arrête à la côte
    const t = rad(e.embouchure);
    let k = 0; while (onLand([e.cx + k * Math.cos(t), e.cy + k * Math.sin(t)]) || k < e.rx) k += 0.2;
    const mx = e.cx + k * Math.cos(t), my = e.cy + k * Math.sin(t), w = e.ry * S * 0.6;
    const mouth = (c, wd) => `<path d="M${f(X(e.cx))},${f(Y(e.cy))} L${f(X(mx))},${f(Y(my))}" stroke="${c}" stroke-width="${f(wd)}"/>`;
    out.push(el(`fill="${SAND}" stroke="${SAND}" stroke-width="${f(16 * RW)}"`) + mouth(SAND, w + 16 * RW));
    out.push(mouth('#6b5b3e', w + 4.4));
    out.push(el(`fill="${SEA}" stroke="#6b5b3e" stroke-width="2.2"`));
    const k2 = k + (9 * RW + 6) / S, mx2 = e.cx + k2 * Math.cos(t), my2 = e.cy + k2 * Math.sin(t);
    out.push(`<path d="M${f(X(e.cx))},${f(Y(e.cy))} L${f(X(mx2))},${f(Y(my2))}" stroke="${SEA}" stroke-width="${f(w)}"/>`);
    out.push(el(`fill="url(#vagues)" opacity="0.6"`));
  } else {
    out.push(el(`fill="#d9cfa8" stroke="#d9cfa8" stroke-width="10"`));
    out.push(el(`fill="#6eb0d4" stroke="#3f7fa6" stroke-width="2"`));
  }
}

// Rochers le long de la côte
for (const [a0, a1] of ile.rochers ?? []) {
  for (let a = a0; a <= a1; a += 2.4) {
    const [x, y] = coastPt(a, 0.4 + hash(a, 3) * 0.6);
    if (inView([x, y])) out.push(g.rock(X(x), Y(y), (0.8 + hash(a, 9) * 0.5) * GK));
  }
}

// Chemins (sous les arbres et les montagnes : on les voit passer entre)
const RK = SC ? 1.5 : 1;
for (const r of routes) out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#f3ecd9" stroke-width="${6 * RK}" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>`);
for (const r of routes) out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#8b6a43" stroke-width="${3 * RK}" stroke-dasharray="${8 * RK} ${5 * RK}" stroke-linecap="round" stroke-linejoin="round"/>`);

// Glyphes des zones (triés de haut en bas pour bien se superposer)
const glyphs = [];
const avoid = SC ? data.lieux.filter((l) => ['trone', 'camp', 'mine', 'fosses', 'plage'].includes(l.type))
  : data.lieux.filter((l) => ['ville', 'ville_crique', 'hameau', 'marchand', 'trone', 'camp', 'mine', 'fosses', 'plage'].includes(l.type));
const scBlocks = SC ? [...(SC.batiments ?? []), ...(SC.champs ?? []).map((c) => ({ forme: c.forme })), ...(SC.places ?? []).map((c) => ({ forme: c.forme }))] : [];
const nearBlock = (p) => scBlocks.some((b) => (b.forme ? inPoly(p, b.forme) : Math.abs(p[0] - b.x) < (b.w ?? 1) / 2 + 0.6 && Math.abs(p[1] - b.y) < (b.h ?? 1) / 2 + 0.6))
  || (SC?.murailles ?? []).some((m) => !m.ouverte && inPoly(p, m.points))
  || (SC?.zones_libres ?? []).some((z) => inPoly(p, z)) || (SC?.clairieres ?? []).some((z) => inPoly(p, z))
  || (SC?.fosses ?? []).some((c) => inPoly(p, c.forme)) || (SC?.quais ?? []).some((c) => inPoly(p, c.forme));
const avoidR = { ville: 6, ville_crique: 0, hameau: 3, marchand: 3.5, camp: 3.8 };
for (const z of data.zones) {
  const step0 = { montagne: 3.4, foret: 2.4, foret_colline: 2.9, foret_dense: 1.95, marais: 3.2 }[z.type];
  const step = step0 && (SC ? step0 / (Z * 0.75) : step0);
  if (!step) continue;
  const ok = (p, pad = 0) => inView(p) && inPoly(p, z.forme) && onLand(p, SC ? 0.6 : 1.2) && !(SC && nearBlock(p)) &&
    !rivers.some((r) => distLine(p, r.points) < (SC ? 0.9 : z.type === 'montagne' ? 2.6 : 1.8) + pad) &&
    !data.zones.some((o) => o.type === 'prairie' && inPoly(p, o.forme)) &&
    !eaux.some((e) => inEllipse(p, e, 1.3 + pad)) &&
    !nearRoute(p, SC ? 0.7 : 1.3) &&
    !avoid.some((l) => Math.hypot(l.x - p[0], l.y - p[1]) < (avoidR[l.type] ?? 3) + pad);
  if (z.type === 'foret_colline') {
    for (let i = 0; i < 20; i++) for (let j = 0; j < 20; j++) {
      const p = [i * 6.5 + hash(i, j) * 3, j * 6 + hash(j, i) * 3];
      if (ok(p, 0.5)) glyphs.push([p[1] - 1.5, g.hill(X(p[0]), Y(p[1]), (0.9 + hash(i, j + 1) * 0.5) * GK)]);
    }
  }
  for (let i = 0; i < 100 / step; i++) for (let j = 0; j < 100 / step; j++) {
    const p = [i * step + (hash(i, j) - 0.5) * step * 0.8 + (j % 2) * step / 2, j * step + (hash(j, i) - 0.5) * step * 0.7];
    if (!ok(p)) continue;
    const s = (0.8 + hash(i + 3, j + 5) * 0.45) * GK;
    glyphs.push([p[1], z.type === 'montagne' ? g.mountain(X(p[0]), Y(p[1]), s)
      : z.type === 'marais' ? sc(g.reed(X(p[0]), Y(p[1])), X(p[0]), Y(p[1]))
      : g.tree(X(p[0]), Y(p[1]), z.type === 'foret_dense' ? s * 0.95 : s, z.type === 'foret_dense')]);
  }
}
glyphs.sort((a, b) => a[0] - b[0]).forEach(([, s]) => out.push(s));

// Lieux
const color = (id) => data.lieux.find((v) => v.id === id)?.couleur ?? '#a33';
function townRing(l) {
  const e = eaux.find((v) => v.id === l.crique), n = l.maisons ?? 12, pts = [];
  for (let i = 0; i < n; i++) {
    const a = rad(l.de + ((l.a - l.de) * i) / (n - 1));
    const k = 1.7 + (i % 2) * 1.6 + hash(i, 4) * 0.4;
    pts.push([X(e.cx + Math.cos(a) * (e.rx + k)), Y(e.cy + Math.sin(a) * (e.ry + k))]);
  }
  return pts.sort((a, b) => a[1] - b[1]).map(([x, y]) => g.house(x, y)).join('');
}
const draw = {
  trone: (l) => g.throne(X(l.x), Y(l.y)),
  cascade: (l) => g.cascade(X(l.x), Y(l.y)),
  ville: (l) => (l.murailles ? g.walls(X(l.x), Y(l.y) - 2, (l.rayon ?? 3) * S + 14) : '') + g.houses(X(l.x), Y(l.y), l.maisons ?? 9, (l.rayon ?? 3) * S) + g.flag(X(l.x) + 3, Y(l.y) - 4, l.couleur),
  ville_crique: (l) => townRing(l),
  hameau: (l) => g.houses(X(l.x), Y(l.y), 4, 12),
  marchand: (l) => g.houses(X(l.x) - 4, Y(l.y), 3, 12) + g.stall(X(l.x) + 16, Y(l.y) + 6),
  moutons: (l) => g.sheep(X(l.x), Y(l.y)),
  bateau: (l) => g.boat(X(l.x), Y(l.y), 0.8),
  navire_trone: (l) => g.bigShip(X(l.x), Y(l.y), color('port')),
  mine: (l) => g.mine(X(l.x), Y(l.y)),
  fosses: (l) => g.pits(X(l.x), Y(l.y)),
  chateau: (l) => g.castle(X(l.x), Y(l.y) + 6, color('plaines')),
  pont_levis: (l) => g.bridge(X(l.x), Y(l.y), l.angle, 30, true),
  moulin: (l) => g.mill(X(l.x), Y(l.y)),
  pont: (l) => g.bridge(X(l.x), Y(l.y), l.angle, l.longueur ?? 30),
  camp: (l) => g.camp(X(l.x), Y(l.y)),
  plage: (l) => g.beach(X(l.x), Y(l.y)),
};
const order = (l) => (l.type === 'pont' || l.type === 'pont_levis' ? -1 : l.y);
const HIDE_IN_SC = ['ville', 'ville_crique', 'hameau', 'marchand'];
if (SC) drawSousCarte('sol');
for (const l of [...data.lieux].sort((a, b) => order(a) - order(b))) {
  if (SC && (HIDE_IN_SC.includes(l.type) || (SC.cacher ?? []).includes(l.type) || !inView([l.x, l.y], 4))) continue;
  const svg = draw[l.type]?.(l) ?? '';
  out.push(SC ? sc(svg, X(l.x), Y(l.y)) : svg);
}
if (SC) drawSousCarte('batiments');
for (const r of routes) if (r.numero) out.push(g.routeNum(X(r.etiquette[0]), Y(r.etiquette[1]), r.numero));

// Étiquettes
for (const z of data.zones) {
  if (z.type === 'prairie') continue;
  const [x, y] = z.etiquette ?? centroid(z.forme);
  out.push(text(X(x), Y(y), z.nom, { size: z.type === 'champs' ? 12 : 15, style: 'italic', fill: '#3b2f1e' }));
}
for (const e of eaux) if (e.nom) out.push(text(X(e.cx), Y(e.cy - e.ry) - 6, e.nom, { size: 11.5, style: 'italic', fill: '#24597a' }));
for (const r of rivers) if (r.etiquette) out.push(text(X(r.etiquette[0]), Y(r.etiquette[1]), r.nom, { size: 11.5, style: 'italic', fill: '#24597a' }));
for (const l of data.lieux) {
  if (SC && (HIDE_IN_SC.includes(l.type) || (SC.cacher ?? []).includes(l.type) || l.type === 'camp' && !l.nom)) continue;
  if (l.type === 'ville' || l.type === 'ville_crique') {
    const [x, y] = l.etiquette ?? [l.x, l.y + 7];
    out.push(text(X(x), Y(y), l.nom, { size: 21, weight: 700, fill: l.couleur }));
  } else if (l.type === 'camp' && l.nom) out.push(l.etiquette ? text(X(l.etiquette[0]), Y(l.etiquette[1]), l.nom, { size: 11.5, fill: '#7a2516' }) : text(X(l.x), Y(l.y) + 22, l.nom, { size: 11.5, fill: '#7a2516' }));
  else if (l.type === 'hameau' || l.type === 'marchand') out.push(text(X(l.x), Y(l.y) + 22, l.nom, { size: 11, style: 'italic' }));
  else if (['pont', 'pont_levis'].includes(l.type) && l.nom) out.push(text(X(l.x) + (l.type === 'pont_levis' ? -6 : 0), Y(l.y) + 26, l.nom, { size: 11 }));
  else if (l.type === 'trone') out.push(text(X(l.x), Y(l.y) - 24, l.nom, { size: 12, weight: 700 }));
  else if (l.type === 'navire_trone') out.push(text(X(l.x), Y(l.y) + 26, l.nom, { size: 11, weight: 700 }));
  else if (l.type === 'chateau') out.push(text(X(l.x) - 8, Y(l.y) + 30, l.nom, { size: 11.5, weight: 700 }));
  else if (l.type === 'plage') out.push(text(X(l.x) - 4, Y(l.y) + 22, l.nom, { size: 12.5, weight: 700, fill: '#a3261a' }));
  else if ((l.type === 'mine' || l.type === 'fosses') && l.nom && !(SC && (SC.cacher ?? []).includes(l.type))) out.push(text(X(l.x), Y(l.y) + 22, l.nom, { size: 11 }));
}

// Rose des vents
if (SC) drawSousCarte('etiquettes');
out.push(`<g transform="translate(${MAPW - 62},${MAPH - 70})"><circle r="26" fill="#f3ecd9" stroke="#6b5b3e" stroke-width="1.5"/>` +
  `<path d="M0,-22 L6,0 L0,22 L-6,0 Z" fill="#6b5b3e"/><path d="M0,-22 L6,0 L-6,0 Z" fill="#b5523b"/>` +
  `<text y="-30" font-family="DejaVu Serif" font-size="13" font-weight="700" text-anchor="middle" fill="#3b2f1e">N</text></g>`);

// --- Panneau -------------------------------------------------------------
const px = MAP + 24;
let py = 50;
out.push(`<rect x="${MAP}" y="0" width="${PANEL}" height="4000" fill="#f3ecd9"/><line x1="${MAP}" y1="0" x2="${MAP}" y2="4000" stroke="#6b5b3e" stroke-width="2"/>`);
if (SC) { out.push(`<rect x="0" y="${MAPH}" width="${MAPW}" height="4000" fill="#f3ecd9"/><line x1="0" y1="${MAPH}" x2="${MAPW}" y2="${MAPH}" stroke="#6b5b3e" stroke-width="2"/>`); panneauSousCarte(); finish(); }

out.push(text(px, py, data.titre, { size: 21, weight: 700, anchor: 'start' })); py += 24;
if (data.sous_titre) { out.push(text(px, py, data.sous_titre, { size: 12.5, style: 'italic', anchor: 'start', fill: '#6b5b3e' })); py += 34; }

const h2 = (s) => { out.push(text(px, py, s, { size: 16, weight: 700, anchor: 'start' })); py += 14; };
if (!SC) {
h2('Légende'); py += 20;
const legend = [
  [g.houses(0, 6, 4, 12) + g.flag(2, 2, '#8a5a3c'), 'ville (drapeau)'], [g.houses(0, 4, 4, 12), 'hameau'], [g.houses(-6, 4, 3, 10) + g.stall(12, 8), 'village marchand'],
  [g.walls(0, -2, 20), 'murailles'], [`<g transform="scale(0.75)">${g.castle(0, 12, '#a07a1e')}</g>`, 'château'],
  [g.throne(0, 2), 'trône dans la roche'], [`<g transform="scale(0.55)">${g.bigShip(0, 14, '#2f6a8f')}</g>`, 'grand navire (trône)'],
  [g.bridge(0, 0, 0, 30), 'pont'], [g.bridge(0, 0, 0, 24, true), 'pont-levis'],
  [g.mill(-4, 3), 'moulin'], [g.camp(-3, 2), 'camp de bandits'],
  [g.pits(0, 2), 'fosses de minerai'], [g.sheep(0, 0), 'moutons'],
  [g.routeSample(0, 0), 'chemin'], [g.beach(0, 6), 'plage d’arrivée'],
  [g.rock(-7, 3) + g.rock(6, 4, 0.9), 'rochers (pas de plage)'], [`<ellipse rx="18" ry="9" fill="#6eb0d4" stroke="#3f7fa6" stroke-width="2"/>`, 'lac'],
  [g.mountain(-8, 10, 0.7) + g.mountain(8, 12, 0.65), 'montagnes'], [g.hill(-6, 8, 0.7) + g.tree(8, 6, 0.75), 'forêt de collines'],
  [g.tree(-8, 6, 0.8) + g.tree(6, 8, 0.8), 'forêt'], [g.tree(-8, 6, 0.8, true) + g.tree(0, 10, 0.8, true) + g.tree(8, 6, 0.8, true), 'forêt dense'],
  [g.reed(0, 0), 'marécage'], [`<rect x="-14" y="-8" width="13" height="10" fill="#e9d27a" stroke="#b49a4a"/><rect x="1" y="-6" width="13" height="10" fill="#c8d68a" stroke="#b49a4a"/>`, 'champs'],
];
legend.forEach(([icon, label], i) => {
  const col = i % 2, x = px + col * 265, y = py + Math.floor(i / 2) * 34;
  out.push(`<g transform="translate(${x + 24},${y})">${icon}</g>`);
  out.push(text(x + 58, y + 5, label, { size: 12.5, anchor: 'start' }));
});
py += Math.ceil(legend.length / 2) * 34 + 10;

const kingdoms = data.lieux.filter((l) => (l.type === 'ville' || l.type === 'ville_crique') && l.note);
if (kingdoms.length) {
  h2('Les royaumes'); py += 10;
  for (const l of kingdoms) {
    out.push(text(px, py, l.nom, { size: 13.5, weight: 700, anchor: 'start', fill: l.couleur })); py += 17;
    wrap(l.note, 72).forEach((ln) => { out.push(text(px + 10, py, ln, { size: 12.5, anchor: 'start' })); py += 16; });
    py += 6;
  }
  py += 8;
}
h2('Échelle (proposition)'); py += 6;
out.push(`<g transform="translate(${px},${py})"><rect width="50" height="8" fill="#3b2f1e"/><rect x="50" width="50" height="8" fill="#f3ecd9" stroke="#3b2f1e"/></g>`);
out.push(text(px + 110, py + 8, '1 minute de marche ; d’un royaume à l’autre : 5 à 6 min', { size: 12.5, anchor: 'start' })); py += 36;

const numbered = routes.filter((r) => r.numero);
if (numbered.length) {
  h2('Chemins'); py += 12;
  for (const r of numbered) {
    out.push(g.routeNum(px + 10, py - 4, r.numero));
    wrap(r.nom, 68).forEach((ln) => { out.push(text(px + 28, py, ln, { size: 12.5, anchor: 'start' })); py += 16; });
    if (r.nature) wrap(r.nature, 72).forEach((ln) => { out.push(text(px + 28, py, ln, { size: 11.5, anchor: 'start', style: 'italic', fill: '#6b5b3e' })); py += 15; });
    py += 6;
  }
  py += 10;
}
h2('Notes et à venir'); py += 10;
for (const s of data.a_placer) {
  wrap('• ' + s, 72).forEach((ln, i) => { out.push(text(px + (i ? 10 : 0), py, ln, { size: 12.5, anchor: 'start' })); py += 16; });
  py += 3;
}
finish();
}

async function finish() {
  out.push('</svg>');
  H = Math.max(MAPH, Math.ceil(py + 20));
  out[0] = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`;
  const svg = out.join('\n');
  writeFileSync(base + '.svg', svg);
  const require = createRequire(import.meta.url);
  const { chromium } = require('playwright');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: SC ? 1.5 : 2 });
  await page.setContent(`<html><body style="margin:0">${svg}</body></html>`);
  await page.screenshot({ path: base + '.png' });
  await browser.close();
  console.log('Carte dessinée :', base + '.png', `${W}×${H}`);
  for (const w of warnings) console.log(' ⚠️', w);
}
