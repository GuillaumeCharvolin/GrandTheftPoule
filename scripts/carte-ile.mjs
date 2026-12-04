// Dessine la carte de l'île à partir de docs/refonte/cartes/ile.json.
// Usage : node scripts/carte-ile.mjs [fichier.json]  → <nom>.svg et <nom>.png à côté du fichier
// Le dessin est déterministe : mêmes données, même image.
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const src = resolve(process.argv[2] ?? join(here, '..', 'docs', 'refonte', 'cartes', 'ile.json'));
const data = JSON.parse(readFileSync(src, 'utf8'));
const base = src.replace(/\.json$/, '');

// --- Repère : 0..100 unités → pixels -----------------------------------
const S = 10, M = 40, MAP = 100 * S + 2 * M, PANEL = 560;
const W = MAP + PANEL;
let H = MAP; // agrandi plus bas si le panneau est plus long que la carte
const X = (u) => M + u * S, Y = (v) => M + v * S;
const f = (n) => n.toFixed(1);
const rad = (a) => (a * Math.PI) / 180;

// Pseudo-aléa déterministe (pour placer arbres et montagnes sans grille visible).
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

// --- Le dessin ------------------------------------------------------------
const SEA = '#a8cfda', SAND = '#e7d8a6';
const rivers = data.rivieres, routes = data.routes ?? [], eaux = data.eaux ?? [];
const out = [];
out.push('@@SVG@@');
out.push(`<defs><clipPath id="terre"><path d="${coastPath}"/></clipPath>` +
  `<pattern id="vagues" width="60" height="34" patternUnits="userSpaceOnUse"><path d="M6,18 q6,-6 12,0 q6,6 12,0" stroke="#86b6c4" stroke-width="1.4" fill="none"/><path d="M36,6 q5,-5 10,0" stroke="#86b6c4" stroke-width="1.2" fill="none"/></pattern></defs>`);
// Mer
out.push(`<rect width="${MAP}" height="3000" fill="${SEA}"/><rect width="${MAP}" height="3000" fill="url(#vagues)"/>`);
for (const [x, y] of [[50, 1.5], [97, 30], [1.5, 22], [50, 98.5]]) out.push(text(X(x), Y(y) + 5, 'MER', { size: 15, style: 'italic', fill: '#3e6f80', halo: SEA }));
// Rivage : sable partout, rochers là où il n'y a pas de plage, plage d'arrivée plus large
out.push(`<path d="${coastPath}" fill="${SAND}" stroke="${SAND}" stroke-width="18" stroke-linejoin="round"/>`);
for (const r of ile.rochers ?? []) out.push(`<path d="${arc(r)}" fill="none" stroke="#a7a198" stroke-width="18" stroke-linecap="round"/>`);
if (ile.plage) out.push(`<path d="${arc(ile.plage, 0.6)}" fill="none" stroke="#f1e2a9" stroke-width="30" stroke-linecap="round"/>`);
out.push(`<path d="${coastPath}" fill="#cddf9f"/>`);

const zoneFill = { montagne: '#d2c09b', prairie: '#dcebaa', foret: '#a6c47f', foret_colline: '#b2cd86', foret_dense: '#7fa565', marais: '#a9c0a0', champs: '#e4d58c' };
const towns = data.lieux.filter((l) => ['ville', 'hameau', 'ville_crique', 'marchand'].includes(l.type));
const nearTown = (p, pad = 0) => towns.some((l) => Math.hypot(l.x - p[0], l.y - p[1]) < (l.type === 'hameau' || l.type === 'marchand' ? 2.6 : (l.rayon ?? 3) + 2) + pad);
const nearRoute = (p, d) => routes.some((r) => distLine(p, r.points) < d);
out.push(`<g clip-path="url(#terre)">`);
for (const z of data.zones) {
  out.push(`<path d="${smooth(z.forme, true)}" fill="${zoneFill[z.type]}"/>`);
  if (z.type === 'champs') {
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
for (const r of rivers) out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#3f7fa6" stroke-width="${f(r.largeur * 7 + 2.5)}" stroke-linecap="round" stroke-linejoin="round"/>`);
for (const r of rivers) out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#6eb0d4" stroke-width="${f(r.largeur * 7)}" stroke-linecap="round" stroke-linejoin="round"/>`);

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
    out.push(el(`fill="${SAND}" stroke="${SAND}" stroke-width="16"`) + mouth(SAND, w + 16));
    out.push(mouth('#6b5b3e', w + 4.4));
    out.push(el(`fill="${SEA}" stroke="#6b5b3e" stroke-width="2.2"`));
    out.push(mouth(SEA, w));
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
    out.push(g.rock(X(x), Y(y), 0.8 + hash(a, 9) * 0.5));
  }
}

// Chemins (sous les arbres et les montagnes : on les voit passer entre)
for (const r of routes) out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#f3ecd9" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>`);
for (const r of routes) out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#8b6a43" stroke-width="3" stroke-dasharray="8 5" stroke-linecap="round" stroke-linejoin="round"/>`);

// Glyphes des zones (triés de haut en bas pour bien se superposer)
const glyphs = [];
const avoid = data.lieux.filter((l) => ['ville', 'ville_crique', 'hameau', 'marchand', 'trone', 'camp', 'mine', 'plage'].includes(l.type));
const avoidR = { ville: 6, ville_crique: 0, hameau: 3, marchand: 3.5, camp: 3.8 };
for (const z of data.zones) {
  const step = { montagne: 3.4, foret: 2.4, foret_colline: 2.9, foret_dense: 1.95, marais: 3.2 }[z.type];
  if (!step) continue;
  const ok = (p, pad = 0) => inPoly(p, z.forme) && onLand(p, 1.2) &&
    !rivers.some((r) => distLine(p, r.points) < (z.type === 'montagne' ? 2.6 : 1.8) + pad) &&
    !data.zones.some((o) => o.type === 'prairie' && inPoly(p, o.forme)) &&
    !eaux.some((e) => inEllipse(p, e, 1.3 + pad)) &&
    !nearRoute(p, 1.3) &&
    !avoid.some((l) => Math.hypot(l.x - p[0], l.y - p[1]) < (avoidR[l.type] ?? 3) + pad);
  if (z.type === 'foret_colline') {
    for (let i = 0; i < 20; i++) for (let j = 0; j < 20; j++) {
      const p = [i * 6.5 + hash(i, j) * 3, j * 6 + hash(j, i) * 3];
      if (ok(p, 0.5)) glyphs.push([p[1] - 1.5, g.hill(X(p[0]), Y(p[1]), 0.9 + hash(i, j + 1) * 0.5)]);
    }
  }
  for (let i = 0; i < 100 / step; i++) for (let j = 0; j < 100 / step; j++) {
    const p = [i * step + (hash(i, j) - 0.5) * step * 0.8 + (j % 2) * step / 2, j * step + (hash(j, i) - 0.5) * step * 0.7];
    if (!ok(p)) continue;
    const s = 0.8 + hash(i + 3, j + 5) * 0.45;
    glyphs.push([p[1], z.type === 'montagne' ? g.mountain(X(p[0]), Y(p[1]), s)
      : z.type === 'marais' ? g.reed(X(p[0]), Y(p[1]))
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
  chateau: (l) => g.castle(X(l.x), Y(l.y) + 6, color('plaines')),
  pont_levis: (l) => g.bridge(X(l.x), Y(l.y), l.angle, 30, true),
  moulin: (l) => g.mill(X(l.x), Y(l.y)),
  pont: (l) => g.bridge(X(l.x), Y(l.y), l.angle, l.longueur ?? 30),
  camp: (l) => g.camp(X(l.x), Y(l.y)),
  plage: (l) => g.beach(X(l.x), Y(l.y)),
};
const order = (l) => (l.type === 'pont' || l.type === 'pont_levis' ? -1 : l.y);
for (const l of [...data.lieux].sort((a, b) => order(a) - order(b))) out.push(draw[l.type]?.(l) ?? '');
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
  if (l.type === 'ville' || l.type === 'ville_crique') {
    const [x, y] = l.etiquette ?? [l.x, l.y + 7];
    out.push(text(X(x), Y(y), l.nom, { size: 21, weight: 700, fill: l.couleur }));
  } else if (l.type === 'camp' && l.nom) out.push(text(X(l.x), Y(l.y) + 22, l.nom, { size: 11.5, fill: '#7a2516' }));
  else if (l.type === 'hameau' || l.type === 'marchand') out.push(text(X(l.x), Y(l.y) + 22, l.nom, { size: 11, style: 'italic' }));
  else if (['pont', 'pont_levis'].includes(l.type) && l.nom) out.push(text(X(l.x) + (l.type === 'pont_levis' ? -6 : 0), Y(l.y) + 26, l.nom, { size: 11 }));
  else if (l.type === 'trone') out.push(text(X(l.x), Y(l.y) - 24, l.nom, { size: 12, weight: 700 }));
  else if (l.type === 'navire_trone') out.push(text(X(l.x), Y(l.y) + 26, l.nom, { size: 11, weight: 700 }));
  else if (l.type === 'chateau') out.push(text(X(l.x) - 8, Y(l.y) + 30, l.nom, { size: 11.5, weight: 700 }));
  else if (l.type === 'plage') out.push(text(X(l.x) - 4, Y(l.y) + 22, l.nom, { size: 12.5, weight: 700, fill: '#a3261a' }));
  else if (l.type === 'mine' && l.nom) out.push(text(X(l.x), Y(l.y) + 22, l.nom, { size: 11 }));
}

// Rose des vents
out.push(`<g transform="translate(${MAP - 62},${MAP - 70})"><circle r="26" fill="#f3ecd9" stroke="#6b5b3e" stroke-width="1.5"/>` +
  `<path d="M0,-22 L6,0 L0,22 L-6,0 Z" fill="#6b5b3e"/><path d="M0,-22 L6,0 L-6,0 Z" fill="#b5523b"/>` +
  `<text y="-30" font-family="DejaVu Serif" font-size="13" font-weight="700" text-anchor="middle" fill="#3b2f1e">N</text></g>`);

// --- Panneau -------------------------------------------------------------
const px = MAP + 24;
let py = 50;
out.push(`<rect x="${MAP}" y="0" width="${PANEL}" height="3000" fill="#f3ecd9"/><line x1="${MAP}" y1="0" x2="${MAP}" y2="3000" stroke="#6b5b3e" stroke-width="2"/>`);
out.push(text(px, py, data.titre, { size: 21, weight: 700, anchor: 'start' })); py += 24;
if (data.sous_titre) { out.push(text(px, py, data.sous_titre, { size: 12.5, style: 'italic', anchor: 'start', fill: '#6b5b3e' })); py += 34; }

const h2 = (s) => { out.push(text(px, py, s, { size: 16, weight: 700, anchor: 'start' })); py += 14; };
h2('Légende'); py += 20;
const legend = [
  [g.houses(0, 6, 4, 12) + g.flag(2, 2, '#8a5a3c'), 'ville (drapeau)'], [g.houses(0, 4, 4, 12), 'hameau'], [g.houses(-6, 4, 3, 10) + g.stall(12, 8), 'village marchand'],
  [g.walls(0, -2, 20), 'murailles'], [`<g transform="scale(0.75)">${g.castle(0, 12, '#a07a1e')}</g>`, 'château'],
  [g.throne(0, 2), 'trône dans la roche'], [`<g transform="scale(0.55)">${g.bigShip(0, 14, '#2f6a8f')}</g>`, 'grand navire (trône)'],
  [g.bridge(0, 0, 0, 30), 'pont'], [g.bridge(0, 0, 0, 24, true), 'pont-levis'],
  [g.mill(-4, 3), 'moulin'], [g.camp(-3, 2), 'camp de bandits'],
  [g.mine(-4, 2), 'mine'], [g.sheep(0, 0), 'moutons'],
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
    py += 6;
  }
  py += 10;
}
h2('Notes et à venir'); py += 10;
for (const s of data.a_placer) {
  wrap('• ' + s, 72).forEach((ln, i) => { out.push(text(px + (i ? 10 : 0), py, ln, { size: 12.5, anchor: 'start' })); py += 16; });
  py += 3;
}
out.push('</svg>');
H = Math.max(MAP, Math.ceil(py + 20));
out[0] = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`;

const svg = out.join('\n');
writeFileSync(base + '.svg', svg);

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
await page.setContent(`<html><body style="margin:0">${svg}</body></html>`);
await page.screenshot({ path: base + '.png' });
await browser.close();
console.log('Carte dessinée :', base + '.png', `${W}×${H}`);
