// Dessine la carte de l'île à partir de docs/refonte/cartes/ile.json.
// Usage : node scripts/carte-ile.mjs  → ile.svg et ile.png dans docs/refonte/cartes/
// Le dessin est déterministe : mêmes données, même image.
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const dir = join(here, '..', 'docs', 'refonte', 'cartes');
const data = JSON.parse(readFileSync(join(dir, 'ile.json'), 'utf8'));

// --- Repère : 0..100 unités → pixels -----------------------------------
const S = 10, M = 40, MAP = 100 * S + 2 * M, PANEL = 470;
const W = MAP + PANEL, H = MAP;
const X = (u) => M + u * S, Y = (v) => M + v * S;
const f = (n) => n.toFixed(1);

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

// --- La côte : un cercle légèrement irrégulier, plus les presqu'îles -----
const { cx, cy, r: R } = data.ile;
const coast = [];
for (let a = 0; a < 360; a += 2) {
  const t = (a * Math.PI) / 180;
  let r = R * (1 + 0.022 * Math.sin(3 * t + 0.5) + 0.014 * Math.sin(7 * t + 1.3) + 0.008 * Math.sin(13 * t + 2));
  for (const p of data.ile.presquiles ?? []) {
    let d = Math.abs(((a - p.angle + 540) % 360) - 180);
    r += p.longueur * Math.exp(-Math.pow(d / p.largeur, 4));
  }
  coast.push([cx + r * Math.cos(t), cy + r * Math.sin(t)]);
}
const coastPath = smooth(coast, true);

// --- Petits dessins -----------------------------------------------------
const g = {
  mountain(x, y, s = 1) {
    const w = 15 * s, h = 22 * s;
    return `<path d="M${f(x - w)},${f(y)} L${f(x)},${f(y - h)} L${f(x + w)},${f(y)} Z" fill="#b39773" stroke="#5c4630" stroke-width="1.4" stroke-linejoin="round"/>` +
      `<path d="M${f(x)},${f(y - h)} L${f(x + w)},${f(y)} L${f(x + w * 0.2)},${f(y)} Z" fill="#8f7454" opacity="0.6"/>` +
      `<path d="M${f(x - w * 0.32)},${f(y - h * 0.68)} L${f(x)},${f(y - h)} L${f(x + w * 0.32)},${f(y - h * 0.68)} L${f(x + w * 0.1)},${f(y - h * 0.6)} L${f(x - w * 0.1)},${f(y - h * 0.7)} Z" fill="#fbfaf5"/>`;
  },
  tree(x, y, s = 1) {
    return `<rect x="${f(x - 1.2)}" y="${f(y)}" width="2.4" height="${f(5 * s)}" fill="#5a4129"/>` +
      `<circle cx="${f(x)}" cy="${f(y - 2 * s)}" r="${f(7 * s)}" fill="#4f7f3a" stroke="#2c4a20" stroke-width="1.1"/>` +
      `<circle cx="${f(x - 2 * s)}" cy="${f(y - 4 * s)}" r="${f(2.5 * s)}" fill="#6b9a4c"/>`;
  },
  reed(x, y) {
    return `<ellipse cx="${f(x)}" cy="${f(y + 2)}" rx="9" ry="3" fill="#6f9fa6" opacity="0.7"/>` +
      `<path d="M${f(x - 4)},${f(y + 2)} l-2,-9 M${f(x)},${f(y + 2)} l0,-11 M${f(x + 4)},${f(y + 2)} l2,-9" stroke="#4d6b3c" stroke-width="1.4" fill="none"/>`;
  },
  sheep(x, y) {
    let s = '';
    for (const [dx, dy] of [[-12, 0], [3, -6], [12, 5]]) {
      s += `<ellipse cx="${f(x + dx)}" cy="${f(y + dy)}" rx="5.5" ry="4" fill="#fff" stroke="#555" stroke-width="0.9"/>` +
        `<circle cx="${f(x + dx + 5.5)}" cy="${f(y + dy - 1.5)}" r="2" fill="#333"/>`;
    }
    return s;
  },
  houses(x, y, color, n = 9, rad = 30) {
    let s = '';
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + 0.4, rr = rad * (0.55 + 0.45 * hash(i, 7));
      const hx = x + Math.cos(a) * rr, hy = y + Math.sin(a) * rr * 0.8;
      s += `<rect x="${f(hx - 5)}" y="${f(hy - 3)}" width="10" height="7" fill="#efe3c8" stroke="#5b4630" stroke-width="0.9"/>` +
        `<path d="M${f(hx - 6.5)},${f(hy - 3)} L${f(hx)},${f(hy - 9)} L${f(hx + 6.5)},${f(hy - 3)} Z" fill="#b5523b" stroke="#5b4630" stroke-width="0.9"/>`;
    }
    return s + g.keep(x, y, color);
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
  walls(x, y, rad) {
    return `<ellipse cx="${f(x)}" cy="${f(y)}" rx="${f(rad)}" ry="${f(rad * 0.82)}" fill="none" stroke="#6d6252" stroke-width="4" stroke-dasharray="10 3"/>`;
  },
  throne(x, y) {
    return `<path d="M${f(x - 10)},${f(y + 8)} l0,-10 a10,10 0 0 1 20,0 l0,10 Z" fill="#2e2418" stroke="#1a140c" stroke-width="1.2"/>` +
      `<path d="M${f(x - 7)},${f(y - 9)} l3,-8 l4,5 l4,-5 l3,8 Z" fill="#e3b53b" stroke="#7a5a10" stroke-width="1"/>`;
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
  boat(x, y) {
    return `<path d="M${f(x - 10)},${f(y)} l20,0 l-4,6 l-12,0 Z" fill="#7a5233" stroke="#3d2814" stroke-width="1"/>` +
      `<path d="M${f(x)},${f(y)} l0,-18 l11,14 Z" fill="#f4efe1" stroke="#555" stroke-width="0.8"/>`;
  },
  mill(x, y) {
    let spokes = '';
    for (let i = 0; i < 4; i++) { const a = (i * Math.PI) / 4; spokes += `M${f(x - 8 * Math.cos(a))},${f(y - 8 * Math.sin(a))} L${f(x + 8 * Math.cos(a))},${f(y + 8 * Math.sin(a))} `; }
    return `<rect x="${f(x)}" y="${f(y - 12)}" width="14" height="13" fill="#efe3c8" stroke="#5b4630" stroke-width="1"/>` +
      `<path d="M${f(x - 2)},${f(y - 12)} l9,-7 l9,7 Z" fill="#8a5a3c" stroke="#5b4630" stroke-width="1"/>` +
      `<circle cx="${f(x)}" cy="${f(y)}" r="8" fill="#c9a679" stroke="#5b4630" stroke-width="1.3"/><path d="${spokes}" stroke="#5b4630" stroke-width="1.2"/>`;
  },
  bridge(x, y, angle, len = 34, levis = false) {
    const planks = [];
    for (let i = -len / 2 + 4; i < len / 2; i += 5) planks.push(`M${f(i)},-6 L${f(i)},6`);
    const moat = levis ? `<rect x="-6" y="-24" width="12" height="48" fill="#5b9bc0"/>` : '';
    return `<g transform="translate(${f(x)},${f(y)}) rotate(${angle})">${moat}` +
      `<rect x="${f(-len / 2)}" y="-7" width="${len}" height="14" fill="#a7743f" stroke="#3d2814" stroke-width="1.4"/>` +
      `<path d="${planks.join(' ')}" stroke="#6b4522" stroke-width="1"/>` +
      (levis ? `<path d="M${f(-len / 2)},-7 L${f(-len / 2 - 8)},-16 M${f(-len / 2)},7 L${f(-len / 2 - 8)},16" stroke="#333" stroke-width="1.4"/>` : '') +
      `</g>`;
  },
  camp(x, y) {
    return `<path d="M${f(x - 13)},${f(y + 6)} L${f(x - 3)},${f(y - 12)} L${f(x + 7)},${f(y + 6)} Z" fill="#9b3b2a" stroke="#4a1a10" stroke-width="1.3"/>` +
      `<path d="M${f(x - 3)},${f(y + 6)} L${f(x - 3)},${f(y - 3)} L${f(x + 1)},${f(y + 6)} Z" fill="#3a140c"/>` +
      `<path d="M${f(x + 10)},${f(y + 6)} l6,0 M${f(x + 13)},${f(y + 6)} q-4,-5 0,-11 q4,6 0,11" stroke="#d9772b" stroke-width="2" fill="#f2b03d"/>`;
  },
};

const text = (x, y, s, { size = 13, weight = 400, style = 'normal', fill = '#2b2116', anchor = 'middle', halo = '#f3ecd9', family = 'DejaVu Serif' } = {}) =>
  `<text x="${f(x)}" y="${f(y)}" font-family="${family}" font-size="${size}" font-weight="${weight}" font-style="${style}" fill="${fill}" text-anchor="${anchor}" stroke="${halo}" stroke-width="${size > 16 ? 5 : 3.5}" stroke-linejoin="round" paint-order="stroke">${esc(s)}</text>`;
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
function wrap(s, n) {
  const out = []; let line = '';
  for (const w of s.split(' ')) { if ((line + ' ' + w).trim().length > n) { out.push(line.trim()); line = w; } else line += ' ' + w; }
  return [...out, line.trim()].filter(Boolean);
}
const centroid = (poly) => poly.reduce(([a, b], [x, y]) => [a + x / poly.length, b + y / poly.length], [0, 0]);

// --- Le dessin ------------------------------------------------------------
const out = [];
out.push(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`);
out.push(`<defs><clipPath id="terre"><path d="${coastPath}"/></clipPath>` +
  `<pattern id="vagues" width="60" height="34" patternUnits="userSpaceOnUse"><path d="M6,18 q6,-6 12,0 q6,6 12,0" stroke="#86b6c4" stroke-width="1.4" fill="none"/><path d="M36,6 q5,-5 10,0" stroke="#86b6c4" stroke-width="1.2" fill="none"/></pattern></defs>`);
// Mer
out.push(`<rect width="${MAP}" height="${H}" fill="#a8cfda"/><rect width="${MAP}" height="${H}" fill="url(#vagues)"/>`);
for (const [x, y, a] of [[50, 1.5, 0], [97, 30, 0], [1.5, 30, 0], [50, 98.5, 0]]) out.push(text(X(x), Y(y) + 5, 'MER', { size: 15, style: 'italic', fill: '#3e6f80', halo: '#a8cfda' }));
// Terre
out.push(`<path d="${coastPath}" fill="#e7d8a6" stroke="#e7d8a6" stroke-width="18" stroke-linejoin="round"/>`);
out.push(`<path d="${coastPath}" fill="#cddf9f"/>`);

const rivers = data.rivieres;
const zoneFill = { montagne: '#d2c09b', prairie: '#dcebaa', foret: '#a6c47f', marais: '#a9c0a0', champs: '#e4d58c' };
out.push(`<g clip-path="url(#terre)">`);
for (const z of data.zones) {
  out.push(`<path d="${smooth(z.forme, true)}" fill="${zoneFill[z.type]}" ${z.type === 'prairie' ? '' : 'opacity="0.95"'}/>`);
  if (z.type === 'champs') {
    let k = 0;
    for (let x = 60; x < 100; x += 3.2) for (let y = 30; y < 75; y += 2.6) {
      const p = [x + hash(x, y) * 0.6, y];
      if (!inPoly(p, z.forme) || rivers.some((r) => distLine(p, r.points) < 1.8)) continue;
      const c = ['#e9d27a', '#d8c068', '#c8d68a', '#e2c35f'][k++ % 4];
      out.push(`<rect x="${f(X(p[0]) - 13)}" y="${f(Y(p[1]) - 10)}" width="27" height="20" fill="${c}" stroke="#b49a4a" stroke-width="0.7" transform="rotate(${f((hash(y, x) - 0.5) * 14)} ${f(X(p[0]))} ${f(Y(p[1]))})"/>`);
    }
  }
}
out.push(`</g>`);

// Rivières
for (const r of rivers) out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#3f7fa6" stroke-width="${f(r.largeur * 7 + 2.5)}" stroke-linecap="round" stroke-linejoin="round"/>`);
for (const r of rivers) out.push(`<path d="${smooth(r.points)}" fill="none" stroke="#6eb0d4" stroke-width="${f(r.largeur * 7)}" stroke-linecap="round" stroke-linejoin="round"/>`);
// La rivière finit dans la mer : on retrace la côte par-dessus pour un contour net.
out.push(`<path d="${coastPath}" fill="none" stroke="#6b5b3e" stroke-width="2.2"/>`);

// Glyphes des zones (triés de haut en bas pour bien se superposer)
const glyphs = [];
const avoid = data.lieux.filter((l) => ['ville', 'trone', 'camp', 'mine'].includes(l.type));
for (const z of data.zones) {
  const step = { montagne: 3.4, foret: 2.4, marais: 3.2 }[z.type];
  if (!step) continue;
  for (let i = 0; i < 100 / step; i++) for (let j = 0; j < 100 / step; j++) {
    const p = [i * step + (hash(i, j) - 0.5) * step * 0.8 + (j % 2) * step / 2, j * step + (hash(j, i) - 0.5) * step * 0.7];
    if (!inPoly(p, z.forme)) continue;
    if (Math.hypot(p[0] - cx, p[1] - cy) > R - 1) continue;
    if (rivers.some((r) => distLine(p, r.points) < (z.type === 'montagne' ? 2.6 : 1.8))) continue;
    if (data.zones.some((o) => o.type === 'prairie' && inPoly(p, o.forme))) continue;
    if (avoid.some((l) => Math.hypot(l.x - p[0], l.y - p[1]) < (l.type === 'ville' ? 6 : l.type === 'camp' ? 3.8 : 3))) continue;
    const s = 0.8 + hash(i + 3, j + 5) * 0.45;
    glyphs.push([p[1], z.type === 'montagne' ? g.mountain(X(p[0]), Y(p[1]), s) : z.type === 'foret' ? g.tree(X(p[0]), Y(p[1]), s) : g.reed(X(p[0]), Y(p[1]))]);
  }
}
glyphs.sort((a, b) => a[0] - b[0]).forEach(([, s]) => out.push(s));

// Lieux
const draw = {
  trone: (l) => g.throne(X(l.x), Y(l.y)),
  cascade: (l) => g.cascade(X(l.x), Y(l.y)),
  ville: (l) => (l.murailles ? g.walls(X(l.x), Y(l.y) - 4, 44) : '') + g.houses(X(l.x), Y(l.y), l.couleur),
  moutons: (l) => g.sheep(X(l.x), Y(l.y)),
  bateau: (l) => g.boat(X(l.x), Y(l.y)),
  mine: (l) => g.mine(X(l.x), Y(l.y)),
  chateau: (l) => g.castle(X(l.x), Y(l.y) + 6, data.lieux.find((v) => v.id === 'plaines')?.couleur ?? '#a33'),
  pont_levis: (l) => g.bridge(X(l.x), Y(l.y), l.angle, 30, true),
  moulin: (l) => g.mill(X(l.x), Y(l.y)),
  pont: (l) => g.bridge(X(l.x), Y(l.y), l.angle),
  camp: (l) => g.camp(X(l.x), Y(l.y)),
};
for (const l of [...data.lieux].sort((a, b) => a.y - b.y)) out.push(draw[l.type]?.(l) ?? '');

// Étiquettes
for (const z of data.zones) {
  if (z.type === 'prairie') continue;
  const [x, y] = z.etiquette ?? centroid(z.forme);
  out.push(text(X(x), Y(y), z.nom, { size: z.type === 'champs' ? 12 : 15, style: 'italic', fill: '#3b2f1e' }));
}
for (const l of data.lieux) {
  if (l.type === 'ville') {
    const [x, y] = l.etiquette ?? [l.x, l.y + 7];
    out.push(text(X(x), Y(y), l.nom, { size: 21, weight: 700, fill: l.couleur }));
    wrap(l.note, 40).forEach((ln, i) => out.push(text(X(x), Y(y) + 19 + i * 15, ln, { size: 11.5 })));
  } else if (l.type === 'camp') out.push(text(X(l.x), Y(l.y) + 22, l.nom, { size: 11.5, fill: '#7a2516' }));
  else if (['pont', 'pont_levis'].includes(l.type)) out.push(text(X(l.x) + (l.type === 'pont_levis' ? -6 : 0), Y(l.y) + 26, l.nom, { size: 11 }));
  else if (l.type === 'trone') out.push(text(X(l.x), Y(l.y) - 24, l.nom, { size: 12, weight: 700 }));
  else if (l.type === 'chateau') out.push(text(X(l.x) - 8, Y(l.y) + 30, l.nom, { size: 11.5, weight: 700 }));
  else if (l.type === 'mine') out.push(text(X(l.x), Y(l.y) + 22, 'mine de minerai', { size: 11 }));
}
for (const [i, [x, y]] of [[0, [61.5, 50]], [1, [66, 64.6]], [2, [16, 72.4]]]) {
  const r = rivers.find((v) => v.nom.startsWith(['Grande rivière', 'Deuxième rivière', 'Rivière vers la mer'][i]) && !v.nom.includes('bras'));
  out.push(text(X(x), Y(y), r.nom.toLowerCase(), { size: 11.5, style: 'italic', fill: '#24597a' }));
}

// Rose des vents et échelle (sur la carte)
out.push(`<g transform="translate(${MAP - 70},${H - 80})"><circle r="26" fill="#f3ecd9" stroke="#6b5b3e" stroke-width="1.5"/>` +
  `<path d="M0,-22 L6,0 L0,22 L-6,0 Z" fill="#6b5b3e"/><path d="M0,-22 L6,0 L-6,0 Z" fill="#b5523b"/>` +
  `<text y="-30" font-family="DejaVu Serif" font-size="13" font-weight="700" text-anchor="middle" fill="#3b2f1e">N</text></g>`);

// --- Panneau -------------------------------------------------------------
const px = MAP + 26;
let py = 54;
out.push(`<rect x="${MAP}" y="0" width="${PANEL}" height="${H}" fill="#f3ecd9"/><line x1="${MAP}" y1="0" x2="${MAP}" y2="${H}" stroke="#6b5b3e" stroke-width="2"/>`);
out.push(text(px, py, data.titre, { size: 21, weight: 700, anchor: 'start' })); py += 26;
out.push(text(px, py, 'D’après le croquis 1. Tu décris, je dessine.', { size: 12.5, style: 'italic', anchor: 'start', fill: '#6b5b3e' })); py += 40;

out.push(text(px, py, 'Légende', { size: 16, weight: 700, anchor: 'start' })); py += 38;
const legend = [
  [g.houses(0, 4, '#8a5a3c', 5, 16), 'ville d’un royaume (drapeau : sa couleur)'],
  [g.walls(0, -2, 22), 'murailles'],
  [g.castle(0, 6, '#a07a1e'), 'château'],
  [g.throne(0, 0), 'salle du trône (dans la roche)'],
  [g.bridge(0, 0, 0, 34), 'pont'],
  [g.bridge(0, 0, 0, 26, true), 'pont-levis'],
  [g.mill(-4, 2), 'moulin'],
  [g.camp(-3, 0), 'camp de bandits ou de brigands'],
  [g.mine(-4, 0), 'mine'],
  [g.sheep(0, 0), 'moutons'],
  [g.boat(0, 2), 'port'],
  [g.mountain(-8, 10, 0.75) + g.mountain(8, 12, 0.7), 'montagnes'],
  [g.tree(-8, 6, 0.8) + g.tree(6, 8, 0.8), 'forêt'],
  [g.reed(0, 0), 'marécage'],
];
for (const [icon, label] of legend) {
  out.push(`<g transform="translate(${px + 26},${py})">${icon}</g>`);
  out.push(text(px + 66, py + 5, label, { size: 13, anchor: 'start' }));
  py += 37;
}
py += 6;
out.push(text(px, py, 'Échelle (proposition)', { size: 16, weight: 700, anchor: 'start' })); py += 18;
out.push(`<g transform="translate(${px},${py})"><rect width="50" height="8" fill="#3b2f1e"/><rect x="50" width="50" height="8" fill="#f3ecd9" stroke="#3b2f1e"/></g>`);
out.push(text(px + 110, py + 8, '1 minute de marche', { size: 13, anchor: 'start' })); py += 24;
out.push(text(px, py, 'D’un royaume à l’autre : environ 5 à 6 minutes.', { size: 12.5, anchor: 'start', style: 'italic' })); py += 38;

out.push(text(px, py, 'À placer', { size: 16, weight: 700, anchor: 'start' })); py += 22;
for (const s of data.a_placer) {
  wrap('• ' + s, 48).forEach((ln, i) => { out.push(text(px + (i ? 10 : 0), py, ln, { size: 13, anchor: 'start' })); py += 17; });
  py += 3;
}
out.push('</svg>');

const svg = out.join('\n');
writeFileSync(join(dir, 'ile.svg'), svg);

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
await page.setContent(`<html><body style="margin:0">${svg}</body></html>`);
await page.screenshot({ path: join(dir, 'ile.png') });
await browser.close();
console.log('Carte dessinée :', join(dir, 'ile.png'));
