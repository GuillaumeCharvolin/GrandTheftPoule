// L'éditeur de carte (décidé après la grosse session de test de la V2 : « les cartes à reprendre, c'est moi qui m'en charge,
// avec un outil qui a nos éléments de jeu ; ensuite tu traduis »). Il retouche les vraies données (`docs/donnees/cartes/`) :
// l'île (routes, rivières, ponts et lieux, zones, eaux) et les sous-cartes (bâtiments, chemins, murailles, parcelles, étiquettes),
// plus les torches (nouvelles). Le fond est le terrain que le jeu construit à partir de ces cartes (recalculé après chaque retouche).
// On télécharge un fichier ; `node scripts/appliquer-cartes.mjs <fichier>` l'écrit dans les cartes du jeu.
import ileJson from '../../docs/donnees/cartes/ile.json';
import plainesJson from '../../docs/donnees/cartes/plaines.json';
import portJson from '../../docs/donnees/cartes/port.json';
import montagnesJson from '../../docs/donnees/cartes/montagnes.json';
import comptoirJson from '../../docs/donnees/cartes/comptoir.json';
import campLacJson from '../../docs/donnees/cartes/camp-lac.json';
import campMontagneJson from '../../docs/donnees/cartes/camp-montagne.json';
import campForetJson from '../../docs/donnees/cartes/camp-foret.json';
import { SOUS_CARTES, type IleData } from '../sim/donnees';
import { construireTerrain, type Terrain } from '../sim/terrain';
import { construireNavigation, pointPraticable } from '../sim/chemins';
import { REGLAGES } from '../sim/reglages';
import { dessinerCarte, dessinerMorceau, indexer, MORCEAU, PX, type Index } from '../game/rendu';

type Pt = [number, number];
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Json = any;

// ─── Les cartes (celles du jeu, ou le travail gardé dans ce navigateur) ───
const ORIGINAUX: Record<string, Json> = {
  ile: ileJson, plaines: plainesJson, port: portJson, montagnes: montagnesJson, comptoir: comptoirJson,
  'camp-lac': campLacJson, 'camp-montagne': campMontagneJson, 'camp-foret': campForetJson,
};
const FICHIERS = Object.keys(ORIGINAUX);
const CLE = 'gtp-editeur-cartes-v2';
const copie = <T>(x: T): T => JSON.parse(JSON.stringify(x));
/** Une empreinte des cartes du jeu : si elles ont changé depuis tes retouches (Claude a mis les tiennes, ou en a changé d'autres), on te le dit. */
const empreinte = (s: string) => { let h = 0; for (let i = 0; i < s.length; i++) h = (Math.imul(h, 31) + s.charCodeAt(i)) | 0; return String(h); };
const BASE = empreinte(JSON.stringify(ORIGINAUX));
let baseDifferente = false;
let cartes: Record<string, Json> = (() => {
  try {
    const s = localStorage.getItem(CLE);
    if (s) { const g = JSON.parse(s); baseDifferente = g.base !== BASE; return g.cartes; }
  } catch { /* rien de gardé */ }
  return copie(ORIGINAUX);
})();
const garder = () => { try { localStorage.setItem(CLE, JSON.stringify({ base: BASE, cartes })); } catch { /* plein */ } };
const modifiees = () => FICHIERS.filter((f) => JSON.stringify(cartes[f]) !== JSON.stringify(ORIGINAUX[f]));

// ─── Annuler / refaire ───
const avant: string[] = [], apres: string[] = [];
function retenir(): void { avant.push(JSON.stringify(cartes)); if (avant.length > 80) avant.shift(); apres.length = 0; }
function annuler(): void { if (!avant.length) return; apres.push(JSON.stringify(cartes)); cartes = JSON.parse(avant.pop()!); selection = null; change(); }
function refaire(): void { if (!apres.length) return; avant.push(JSON.stringify(cartes)); cartes = JSON.parse(apres.pop()!); selection = null; change(); }

// ─── Les éléments qu'on peut toucher ───
type Calque = 'routes' | 'rivieres' | 'lieux' | 'zones' | 'eaux' | 'batiments' | 'chemins' | 'murailles' | 'parcelles' | 'torches' | 'etiquettes';
const CALQUES: { id: Calque; nom: string; couleur: string; vu: boolean }[] = [
  { id: 'routes', nom: "routes de l'île", couleur: '#ff8c2a', vu: true },
  { id: 'chemins', nom: 'chemins des villes', couleur: '#ffd24a', vu: true },
  { id: 'lieux', nom: 'ponts et lieux', couleur: '#ff4fd8', vu: true },
  { id: 'batiments', nom: 'bâtiments', couleur: '#5ad1ff', vu: true },
  { id: 'torches', nom: 'torches', couleur: '#ffef7a', vu: true },
  { id: 'murailles', nom: 'murailles et portes', couleur: '#e05a4a', vu: true },
  { id: 'parcelles', nom: 'champs, places, quais, fosses…', couleur: '#9fe07a', vu: false },
  { id: 'rivieres', nom: 'rivières', couleur: '#3a7bff', vu: false },
  { id: 'zones', nom: 'zones (forêts, montagnes…)', couleur: '#c4a7ff', vu: false },
  { id: 'eaux', nom: 'lac et crique', couleur: '#2fd0c0', vu: false },
  { id: 'etiquettes', nom: 'étiquettes', couleur: '#ffffff', vu: false },
];
const calque = (id: Calque) => CALQUES.find((c) => c.id === id)!;

interface Poignee { get: () => Pt; set: (p: Pt) => void; enlever?: () => boolean }
interface Element {
  fichier: string; calque: Calque; nom: string; forme: 'point' | 'rect' | 'ligne' | 'poly' | 'ellipse';
  obj: Json; liste: Json[];
  pts: () => Pt[];
  poignees: Poignee[];
  deplacer: (dx: number, dy: number) => void;
  /** Insérer un point après l'indice i (les traits). */
  inserer?: (i: number, p: Pt) => void;
}
const r2 = (v: number) => Math.round(v * 100) / 100;
const pt = (p: Pt): Pt => [r2(p[0]), r2(p[1])];

/** Les poignées d'une suite de points (chaque point se déplace ; on en enlève un s'il en reste assez). */
function suite(arr: Pt[], min: number): Poignee[] {
  return arr.map((_, i) => ({ get: () => arr[i], set: (p: Pt) => { arr[i] = pt(p); }, enlever: () => { if (arr.length <= min) return false; arr.splice(i, 1); return true; } }));
}
function trait(fichier: string, c: Calque, nom: string, obj: Json, liste: Json[], arr: Pt[], ferme: boolean): Element {
  return {
    fichier, calque: c, nom, forme: ferme ? 'poly' : 'ligne', obj, liste, pts: () => arr, poignees: suite(arr, ferme ? 3 : 2),
    deplacer: (dx, dy) => { for (let i = 0; i < arr.length; i++) arr[i] = pt([arr[i][0] + dx, arr[i][1] + dy]); },
    inserer: (i, p) => { arr.splice(i + 1, 0, pt(p)); },
  };
}
function point(fichier: string, c: Calque, nom: string, obj: Json, liste: Json[], get: () => Pt, set: (p: Pt) => void, extra: Poignee[] = []): Element {
  return { fichier, calque: c, nom, forme: 'point', obj, liste, pts: () => [get()], poignees: [{ get, set }, ...extra], deplacer: (dx, dy) => { const p = get(); set(pt([p[0] + dx, p[1] + dy])); } };
}

function elements(): Element[] {
  const els: Element[] = [];
  const ile = cartes.ile;
  for (const r of ile.routes ?? []) els.push(trait('ile', 'routes', `route ${r.numero ?? ''} : ${r.nom ?? ''}`, r, ile.routes, r.points, false));
  for (const r of ile.rivieres ?? []) els.push(trait('ile', 'rivieres', `rivière : ${r.nom ?? ''}`, r, ile.rivieres, r.points, false));
  for (const z of ile.zones ?? []) els.push(trait('ile', 'zones', `zone : ${z.nom ?? z.id}`, z, ile.zones, z.forme, true));
  for (const e of ile.eaux ?? []) els.push({
    fichier: 'ile', calque: 'eaux', nom: `eau : ${e.nom ?? e.id}`, forme: 'ellipse', obj: e, liste: ile.eaux,
    pts: () => [[e.cx, e.cy]],
    poignees: [{ get: () => [e.cx, e.cy], set: (p) => { e.cx = r2(p[0]); e.cy = r2(p[1]); } },
      { get: () => [e.cx + e.rx, e.cy], set: (p) => { e.rx = Math.max(0.5, r2(p[0] - e.cx)); } },
      { get: () => [e.cx, e.cy + e.ry], set: (p) => { e.ry = Math.max(0.5, r2(p[1] - e.cy)); } }],
    deplacer: (dx, dy) => { e.cx = r2(e.cx + dx); e.cy = r2(e.cy + dy); },
  });
  for (const l of ile.lieux ?? []) {
    // Un pont (et tout lieu qui a un angle) : une poignée pour le tourner.
    const tourner: Poignee[] = l.angle !== undefined ? [{ get: () => { const a = (l.angle * Math.PI) / 180; return [l.x + Math.cos(a) * 1.2, l.y + Math.sin(a) * 1.2]; },
      set: (p) => { l.angle = Math.round((Math.atan2(p[1] - l.y, p[0] - l.x) * 180) / Math.PI); } }] : [];
    els.push(point('ile', 'lieux', `${l.type} : ${l.nom ?? l.id}`, l, ile.lieux, () => [l.x, l.y], (p) => { l.x = p[0]; l.y = p[1]; }, tourner));
  }
  // (On ne crée rien en lisant : une carte qui n'a pas de torches n'en reçoit qu'en en posant une.)
  (ile.torches ?? []).forEach((_: Pt, i: number) => els.push(point('ile', 'torches', 'torche', ile.torches[i], ile.torches, () => ile.torches[i], (p) => { ile.torches[i] = pt(p); })));
  for (const f of FICHIERS.filter((x) => x !== 'ile')) {
    const c = cartes[f];
    for (const b of c.batiments ?? []) {
      const nom = `${b.type} : ${b.nom}${b.ref ? ` (${b.ref})` : ''}`;
      if (b.forme) els.push({ ...trait(f, 'batiments', nom, b, c.batiments, b.forme, true) });
      else if (b.w && b.h) els.push({
        fichier: f, calque: 'batiments', nom, forme: 'rect', obj: b, liste: c.batiments,
        pts: () => [[b.x - b.w / 2, b.y - b.h / 2], [b.x + b.w / 2, b.y - b.h / 2], [b.x + b.w / 2, b.y + b.h / 2], [b.x - b.w / 2, b.y + b.h / 2]],
        poignees: [{ get: () => [b.x, b.y], set: (p) => { b.x = r2(p[0]); b.y = r2(p[1]); } },
          { get: () => [b.x + b.w / 2, b.y + b.h / 2], set: (p) => { b.w = Math.max(0.2, r2(2 * (p[0] - b.x))); b.h = Math.max(0.2, r2(2 * (p[1] - b.y))); } }],
        deplacer: (dx, dy) => { b.x = r2(b.x + dx); b.y = r2(b.y + dy); },
      });
      else els.push(point(f, 'batiments', nom, b, c.batiments, () => [b.x, b.y], (p) => { b.x = p[0]; b.y = p[1]; }));
    }
    for (const ch of c.chemins ?? []) els.push(trait(f, 'chemins', `${ch.sentier ? 'sentier' : 'chemin'} (${f})`, ch, c.chemins, ch.points, false));
    for (const m of c.murailles ?? []) {
      els.push(trait(f, 'murailles', `muraille (${f})`, m, c.murailles, m.points, !m.ouverte));
      (m.portes ?? []).forEach((_: Pt, i: number) => els.push(point(f, 'murailles', `porte de muraille (${f})`, m.portes[i], m.portes, () => m.portes[i], (p) => { m.portes[i] = pt(p); })));
    }
    for (const k of ['champs', 'places', 'quais', 'fosses', 'carrieres']) for (const x of c[k] ?? []) els.push(trait(f, 'parcelles', `${k.replace(/s$/, '')} : ${x.nom ?? ''} (${f})`, x, c[k], x.forme, true));
    for (const k of ['clairieres', 'douves', 'zones_libres']) for (const x of c[k] ?? []) els.push(trait(f, 'parcelles', `${k.replace(/s$/, '').replace('_', ' ')} (${f})`, x, c[k], x, true));
    for (const e of c.etiquettes ?? []) els.push(point(f, 'etiquettes', `étiquette : ${e.texte}`, e, c.etiquettes, () => [e.x, e.y], (p) => { e.x = p[0]; e.y = p[1]; }));
    (c.torches ?? []).forEach((_: Pt, i: number) => els.push(point(f, 'torches', `torche (${f})`, c.torches[i], c.torches, () => c.torches[i], (p) => { c.torches[i] = pt(p); })));
  }
  return els;
}
let tous = elements();
let selection: Element | null = null;
const memeElement = (a: Element, b: Element) => a.obj === b.obj && a.liste === b.liste;
function reselectionner(): void { if (selection) selection = tous.find((e) => memeElement(e, selection!)) ?? null; }

// ─── Le terrain (comme le jeu le construit) ───
let terrain: Terrain, idx: Index, fond: HTMLCanvasElement;
const morceaux = new Map<number, HTMLCanvasElement>();
let inaccessibles: { nom: string; p: Pt }[] = [];
function construire(): void {
  const sous = SOUS_CARTES.map((s) => ({ ...s, carte: cartes[s.id] }));
  terrain = construireTerrain(cartes.ile as IleData, sous);
  idx = indexer(terrain);
  fond = document.createElement('canvas'); fond.width = fond.height = terrain.n;
  dessinerCarte(fond.getContext('2d')!, terrain, 1);
  morceaux.clear();
}
let minuteur = 0;
function change(): void {
  tous = elements(); reselectionner(); garder(); panneaux();
  etat('l\'île se recalcule…'); dessiner();
  clearTimeout(minuteur);
  minuteur = window.setTimeout(() => { construire(); inaccessibles = []; etat(''); dessiner(); }, 600);
}

// ─── La vue ───
const toile = document.getElementById('toile') as HTMLCanvasElement, ctx = toile.getContext('2d')!;
const vue = { ox: 0, oy: 0, s: 8 };
const versEcran = (p: Pt): Pt => [(p[0] - vue.ox) * vue.s, (p[1] - vue.oy) * vue.s];
const versMonde = (x: number, y: number): Pt => [x / vue.s + vue.ox, y / vue.s + vue.oy];
function taille(): void { toile.width = toile.clientWidth; toile.height = toile.clientHeight; dessiner(); }
function centrer(p: Pt, s = vue.s): void { vue.s = s; vue.ox = p[0] - toile.width / 2 / s; vue.oy = p[1] - toile.height / 2 / s; dessiner(); }

function dessiner(): void {
  if (!terrain) return;
  const W = toile.width, H = toile.height;
  ctx.fillStyle = '#9cc7d4'; ctx.fillRect(0, 0, W, H);
  ctx.imageSmoothingEnabled = false;
  // Le terrain : de loin, la petite carte ; de près, les vrais morceaux du jeu.
  const t = terrain, tm = MORCEAU * t.tuile;
  if (vue.s < 50) {
    const [x, y] = versEcran([t.x0, t.y0]);
    ctx.drawImage(fond, x, y, t.n * t.tuile * vue.s, t.n * t.tuile * vue.s);
  } else {
    const [a0, b0] = versMonde(0, 0), [a1, b1] = versMonde(W, H);
    for (let mj = Math.max(0, Math.floor((b0 - t.y0) / tm)); mj <= Math.min(idx.nm - 1, Math.floor((b1 - t.y0) / tm)); mj++)
      for (let mi = Math.max(0, Math.floor((a0 - t.x0) / tm)); mi <= Math.min(idx.nm - 1, Math.floor((a1 - t.x0) / tm)); mi++) {
        const k = mj * idx.nm + mi;
        let c = morceaux.get(k);
        if (!c) { c = document.createElement('canvas'); c.width = c.height = MORCEAU * PX; dessinerMorceau(c.getContext('2d')!, t, idx, mi, mj); morceaux.set(k, c); }
        const [x, y] = versEcran([t.x0 + mi * tm, t.y0 + mj * tm]);
        ctx.drawImage(c, x, y, tm * vue.s + 1, tm * vue.s + 1);
      }
  }
  // Les cadres des sous-cartes.
  ctx.setLineDash([6, 5]); ctx.lineWidth = 1; ctx.font = '12px DejaVu Sans, sans-serif';
  for (const s of SOUS_CARTES) {
    const v = cartes[s.id].vue as number[]; if (!v) continue;
    const [x, y] = versEcran([v[0], v[1]]);
    ctx.strokeStyle = 'rgba(40,30,20,0.6)'; ctx.strokeRect(x, y, v[2] * vue.s, v[3] * vue.s);
    ctx.fillStyle = 'rgba(40,30,20,0.85)'; ctx.fillText(s.nom, x + 4, y + 14);
  }
  ctx.setLineDash([]);
  // Les éléments des calques montrés.
  for (const e of tous) {
    const c = calque(e.calque); if (!c.vu) continue;
    tracer(e, c.couleur, e === selection);
  }
  // Ce qu'on est en train de tracer.
  if (trace.length) {
    ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 2; ctx.setLineDash([4, 3]); ctx.beginPath();
    trace.forEach((p, i) => { const [x, y] = versEcran(p); if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); });
    if (souris) { const [x, y] = versEcran(souris); ctx.lineTo(x, y); }
    ctx.stroke(); ctx.setLineDash([]);
  }
  // Les portes qu'on n'atteint pas à pied depuis la plage.
  ctx.strokeStyle = '#ff2a2a'; ctx.lineWidth = 3;
  for (const x of inaccessibles) { const [a, b] = versEcran(x.p); ctx.beginPath(); ctx.moveTo(a - 7, b - 7); ctx.lineTo(a + 7, b + 7); ctx.moveTo(a + 7, b - 7); ctx.lineTo(a - 7, b + 7); ctx.stroke(); }
}
function tracer(e: Element, couleur: string, choisi: boolean): void {
  const P = e.pts().map(versEcran);
  ctx.strokeStyle = couleur; ctx.fillStyle = couleur; ctx.lineWidth = choisi ? 3 : 1.6;
  if (e.forme === 'point') {
    const [x, y] = P[0], r = e.calque === 'torches' ? 4 : 5;
    // Une torche éclaire autour d'elle comme autour du personnage la nuit (la portée réduite).
    if (e.calque === 'torches') { ctx.fillStyle = 'rgba(255,220,90,0.18)'; ctx.beginPath(); ctx.arc(x, y, REGLAGES.portee.reduite * vue.s, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = couleur; }
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill(); ctx.strokeStyle = '#000'; ctx.lineWidth = 1; ctx.stroke();
    if (e.calque === 'lieux' && e.obj.angle !== undefined) { const a = (e.obj.angle * Math.PI) / 180; ctx.strokeStyle = couleur; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x - Math.cos(a) * 0.6 * vue.s, y - Math.sin(a) * 0.6 * vue.s); ctx.lineTo(x + Math.cos(a) * 0.6 * vue.s, y + Math.sin(a) * 0.6 * vue.s); ctx.stroke(); }
  } else if (e.forme === 'ellipse') {
    const o = e.obj, [x, y] = versEcran([o.cx, o.cy]);
    ctx.beginPath(); ctx.ellipse(x, y, o.rx * vue.s, o.ry * vue.s, 0, 0, Math.PI * 2); ctx.stroke();
  } else {
    ctx.beginPath(); P.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    if (e.forme !== 'ligne') ctx.closePath();
    ctx.stroke();
    if (e.forme !== 'ligne' && choisi) { ctx.globalAlpha = 0.15; ctx.fill(); ctx.globalAlpha = 1; }
  }
  // Le nom des bâtiments, de près.
  if ((e.calque === 'batiments' && vue.s > 30) || choisi) {
    const [x, y] = versEcran(e.forme === 'rect' ? [e.obj.x, e.obj.y] : e.pts()[0]);
    ctx.font = '11px DejaVu Sans, sans-serif'; ctx.fillStyle = 'rgba(0,0,0,0.7)';
    const texte = e.obj.nom ?? e.nom; const w = ctx.measureText(texte).width;
    ctx.fillRect(x - w / 2 - 3, y - 22, w + 6, 14); ctx.fillStyle = '#fff'; ctx.fillText(texte, x - w / 2, y - 11);
  }
  if (choisi) for (const p of e.poignees) { const [x, y] = versEcran(p.get()); ctx.fillStyle = '#fff'; ctx.strokeStyle = '#000'; ctx.lineWidth = 1; ctx.fillRect(x - 4, y - 4, 8, 8); ctx.strokeRect(x - 4, y - 4, 8, 8); }
}

// ─── Toucher ───
const dist = (a: Pt, b: Pt) => Math.hypot(a[0] - b[0], a[1] - b[1]);
function distSegment(p: Pt, a: Pt, b: Pt): { d: number; t: number } {
  const dx = b[0] - a[0], dy = b[1] - a[1], l = dx * dx + dy * dy;
  const t = l ? Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l)) : 0;
  return { d: dist(p, [a[0] + t * dx, a[1] + t * dy]), t };
}
function dedans(p: Pt, poly: Pt[]): boolean {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > p[1]) !== (yj > p[1]) && p[0] < ((xj - xi) * (p[1] - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
}
/** Ce qui est sous la souris (les points d'abord, puis les bâtiments, les traits, les surfaces). */
function touche(p: Pt): Element | null {
  const tol = 7 / vue.s;
  const vus = tous.filter((e) => calque(e.calque).vu);
  const ordre: Element['forme'][] = ['point', 'rect', 'ligne', 'poly', 'ellipse'];
  for (const f of ordre) {
    let best: Element | null = null, bd = Infinity;
    for (const e of vus.filter((x) => x.forme === f)) {
      const P = e.pts();
      let d = Infinity;
      if (f === 'point') d = dist(p, P[0]) <= tol ? dist(p, P[0]) : Infinity;
      else if (f === 'rect' || f === 'poly') d = dedans(p, P) ? 0 : Math.min(...P.map((a, i) => distSegment(p, a, P[(i + 1) % P.length]).d)) <= tol ? 0.001 : Infinity;
      else if (f === 'ligne') { for (let i = 0; i + 1 < P.length; i++) d = Math.min(d, distSegment(p, P[i], P[i + 1]).d); if (d > tol) d = Infinity; }
      else { const o = e.obj; d = ((p[0] - o.cx) / o.rx) ** 2 + ((p[1] - o.cy) / o.ry) ** 2 <= 1 ? 0 : Infinity; }
      // Le plus petit l'emporte (un bâtiment dans un champ, une parcelle dans une zone).
      const aire = f === 'rect' || f === 'poly' ? aireDe(P) : 0;
      const score = d + aire * 1e-6;
      if (d < Infinity && score < bd) { bd = score; best = e; }
    }
    if (best) return best;
  }
  return null;
}
const aireDe = (P: Pt[]) => Math.abs(P.reduce((s, a, i) => { const b = P[(i + 1) % P.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0)) / 2;
function poigneeSous(p: Pt): Poignee | null {
  if (!selection) return null;
  for (const h of selection.poignees) if (dist(p, h.get()) <= 7 / vue.s) return h;
  return null;
}

// ─── Les outils ───
type Outil = 'choisir' | 'route' | 'chemin' | 'sentier' | 'batiment' | 'torche' | 'pont';
const OUTILS: { id: Outil; nom: string; touche: string; aide: string }[] = [
  { id: 'choisir', nom: '👆 Choisir', touche: 'v', aide: 'Clique sur un élément pour le choisir ; glisse-le, ou glisse un de ses points.' },
  { id: 'chemin', nom: '〰 Chemin de ville', touche: 'c', aide: 'Chaque clic pose un point (dans une sous-carte) ; Entrée ou double-clic pour finir.' },
  { id: 'sentier', nom: '┈ Sentier', touche: 's', aide: 'Un sentier (plus étroit) : chaque clic pose un point ; Entrée pour finir.' },
  { id: 'route', nom: "🛣 Route de l'île", touche: 'r', aide: 'Une grande route : chaque clic pose un point ; Entrée pour finir.' },
  { id: 'batiment', nom: '🏠 Bâtiment', touche: 'b', aide: 'Choisis la sorte, puis clique là où le poser (dans une sous-carte).' },
  { id: 'torche', nom: '🔥 Torche', touche: 't', aide: 'Clique là où poser une torche (elle éclairera autour d\'elle la nuit).' },
  { id: 'pont', nom: '🌉 Pont', touche: 'p', aide: 'Clique sur une rivière ; puis tourne-le avec sa poignée.' },
];
let outil: Outil = 'choisir';
let trace: Pt[] = [];
let souris: Pt | null = null;
const TYPES_BATIMENT = ['maison', 'atelier', 'taverne', 'auberge', 'caserne', 'tour', 'guet', 'etal', 'puits', 'repere', 'feu', 'tente', 'cabane', 'grotte', 'coffre', 'enclos', 'barque', 'embuscade', 'halle', 'forge', 'tissage', 'herboristerie', 'capitainerie', 'chateau', 'palais', 'coupe', 'herbes', 'grand_bateau'];
const SANS_TAILLE = new Set(['puits', 'repere', 'feu', 'embuscade', 'coffre', 'barque', 'herbes', 'coupe']);

/** La sous-carte où tombe un point (son cadre). */
function sousCarteDe(p: Pt): string | null {
  for (const s of SOUS_CARTES) { const v = cartes[s.id].vue as number[]; if (v && p[0] >= v[0] && p[0] <= v[0] + v[2] && p[1] >= v[1] && p[1] <= v[1] + v[3]) return s.id; }
  return null;
}
function finirTrace(): void {
  if (trace.length >= 2) {
    retenir();
    if (outil === 'route') { cartes.ile.routes.push({ nom: 'nouvelle route', points: trace.map(pt) }); }
    else {
      const f = sousCarteDe(trace[0]);
      if (!f) { etat('⚠ un chemin de ville commence dans une sous-carte (un cadre pointillé)'); trace = []; dessiner(); return; }
      (cartes[f].chemins ??= []).push(outil === 'sentier' ? { points: trace.map(pt), sentier: true } : { points: trace.map(pt) });
    }
    trace = []; change();
  } else { trace = []; dessiner(); }
}
function poser(p: Pt): void {
  if (outil === 'torche') { retenir(); const f = sousCarteDe(p); (f ? (cartes[f].torches ??= []) : (cartes.ile.torches ??= [])).push(pt(p)); change(); return; }
  if (outil === 'pont') {
    retenir(); const n = cartes.ile.lieux.filter((l: Json) => l.type === 'pont').length + 1;
    cartes.ile.lieux.push({ id: `pont_${n}`, type: 'pont', nom: 'nouveau pont', x: r2(p[0]), y: r2(p[1]), angle: 0 }); change(); return;
  }
  if (outil === 'batiment') {
    const f = sousCarteDe(p);
    if (!f) { etat('⚠ un bâtiment se pose dans une sous-carte (un cadre pointillé)'); return; }
    retenir();
    const type = (document.getElementById('type-batiment') as HTMLSelectElement).value;
    const b: Json = { nom: `nouveau : ${type}`, type, x: r2(p[0]), y: r2(p[1]) };
    if (!SANS_TAILLE.has(type)) { b.w = type === 'maison' ? 0.9 : 1.4; b.h = type === 'maison' ? 0.7 : 1.0; }
    (cartes[f].batiments ??= []).push(b);
    change();
    selection = tous.find((e) => e.obj === b) ?? null; panneaux(); dessiner();
  }
}

// ─── La souris ───
let prise: { sorte: 'poignee'; h: Poignee } | { sorte: 'element'; e: Element; de: Pt } | { sorte: 'vue'; de: [number, number]; o: Pt } | null = null;
let aBouge = false;
toile.addEventListener('contextmenu', (ev) => ev.preventDefault());
toile.addEventListener('mousedown', (ev) => {
  const p = versMonde(ev.offsetX, ev.offsetY);
  aBouge = false;
  if (ev.button === 2) {
    const h = poigneeSous(p);
    if (h?.enlever) { retenir(); if (h.enlever()) change(); else avant.pop(); return; }
    prise = { sorte: 'vue', de: [ev.offsetX, ev.offsetY], o: [vue.ox, vue.oy] }; return;
  }
  if (ev.button === 1) { prise = { sorte: 'vue', de: [ev.offsetX, ev.offsetY], o: [vue.ox, vue.oy] }; return; }
  if (outil === 'route' || outil === 'chemin' || outil === 'sentier') { trace.push(p); dessiner(); return; }
  if (outil !== 'choisir') { poser(p); return; }
  const h = poigneeSous(p);
  if (h) { retenir(); prise = { sorte: 'poignee', h }; return; }
  const e = touche(p);
  if (e) { selection = e; panneaux(); retenir(); prise = { sorte: 'element', e, de: p }; dessiner(); return; }
  selection = null; panneaux();
  prise = { sorte: 'vue', de: [ev.offsetX, ev.offsetY], o: [vue.ox, vue.oy] }; dessiner();
});
toile.addEventListener('mousemove', (ev) => {
  const p = versMonde(ev.offsetX, ev.offsetY);
  souris = p;
  const sc = sousCarteDe(p);
  etatSouris(`${p[0].toFixed(2)} ; ${p[1].toFixed(2)}${sc ? ` · ${SOUS_CARTES.find((s) => s.id === sc)!.nom}` : ''}`);
  if (!prise) { if (trace.length) dessiner(); return; }
  aBouge = true;
  if (prise.sorte === 'vue') { vue.ox = prise.o[0] - (ev.offsetX - prise.de[0]) / vue.s; vue.oy = prise.o[1] - (ev.offsetY - prise.de[1]) / vue.s; dessiner(); }
  else if (prise.sorte === 'poignee') { prise.h.set(p); dessiner(); }
  else { prise.e.deplacer(p[0] - prise.de[0], p[1] - prise.de[1]); prise.de = p; dessiner(); }
});
window.addEventListener('mouseup', () => {
  if (prise && prise.sorte !== 'vue') { if (aBouge) change(); else avant.pop(); }
  prise = null;
});
toile.addEventListener('dblclick', (ev) => {
  const p = versMonde(ev.offsetX, ev.offsetY);
  if (trace.length) { trace.pop(); finirTrace(); return; }
  // Ajouter un point sur le trait choisi, là où l'on double-clique.
  const e = selection;
  if (!e?.inserer) return;
  const P = e.pts(); let best = -1, bd = Infinity;
  const n = e.forme === 'ligne' ? P.length - 1 : P.length;
  for (let i = 0; i < n; i++) { const d = distSegment(p, P[i], P[(i + 1) % P.length]).d; if (d < bd) { bd = d; best = i; } }
  if (best >= 0 && bd <= 10 / vue.s) { retenir(); e.inserer(best, p); change(); }
});
toile.addEventListener('wheel', (ev) => {
  ev.preventDefault();
  const avantP = versMonde(ev.offsetX, ev.offsetY);
  vue.s = Math.max(3, Math.min(400, vue.s * (ev.deltaY > 0 ? 0.85 : 1.18)));
  vue.ox = avantP[0] - ev.offsetX / vue.s; vue.oy = avantP[1] - ev.offsetY / vue.s;
  dessiner();
}, { passive: false });
window.addEventListener('keydown', (ev) => {
  if ((ev.target as HTMLElement).tagName === 'TEXTAREA' || (ev.target as HTMLElement).tagName === 'INPUT') return;
  if (ev.ctrlKey && ev.key.toLowerCase() === 'z') { ev.preventDefault(); annuler(); return; }
  if (ev.ctrlKey && ev.key.toLowerCase() === 'y') { ev.preventDefault(); refaire(); return; }
  if (ev.key === 'Enter') { finirTrace(); return; }
  if (ev.key === 'Escape') { trace = []; selection = null; choisirOutil('choisir'); return; }
  if ((ev.key === 'Delete' || ev.key === 'Backspace') && selection) { enleverSelection(); return; }
  const o = OUTILS.find((x) => x.touche === ev.key.toLowerCase());
  if (o && !ev.ctrlKey) choisirOutil(o.id);
});
function enleverSelection(): void {
  if (!selection) return;
  retenir();
  const i = selection.liste.indexOf(selection.obj);
  if (i >= 0) selection.liste.splice(i, 1);
  selection = null; change();
}

// ─── Le panneau de droite ───
const $ = (id: string) => document.getElementById(id)!;
function etat(t: string): void { $('etat').dataset.message = t; majEtat(); }
function etatSouris(t: string): void { $('etat').dataset.souris = t; majEtat(); }
function majEtat(): void { const e = $('etat'); e.textContent = [e.dataset.message, e.dataset.souris].filter(Boolean).join('  ·  '); }
function choisirOutil(o: Outil): void {
  if (trace.length && o !== outil) finirTrace();
  outil = o;
  for (const b of $('outils').querySelectorAll('button')) b.classList.toggle('actif', b.dataset.id === o);
  ($('choix-batiment') as HTMLElement).style.display = o === 'batiment' ? 'block' : 'none';
  $('aide-outil').textContent = OUTILS.find((x) => x.id === o)!.aide;
  panneaux(); dessiner();
}
function panneaux(): void {
  // La sélection : son nom, ses données (on peut tout changer), l'enlever.
  const s = $('selection');
  if (!selection) s.innerHTML = 'Rien (clique sur un élément).';
  else {
    s.innerHTML = '';
    const titre = document.createElement('div'); titre.innerHTML = `<b>${selection.nom}</b><br><span class="petit">dans ${selection.fichier}.json · tu peux tout changer ici (le nom, la sorte, le lien <code>ref</code> vers pnj.json…)</span>`;
    const ta = document.createElement('textarea'); ta.value = JSON.stringify(selection.obj, null, 1);
    const ok = document.createElement('button'); ok.textContent = '✔ Appliquer';
    ok.onclick = () => {
      try {
        const v = JSON.parse(ta.value); retenir();
        const sel = selection!;
        if (Array.isArray(sel.obj)) { sel.obj.length = 0; sel.obj.push(...v); }
        else { for (const k of Object.keys(sel.obj)) delete sel.obj[k]; Object.assign(sel.obj, v); }
        change();
      } catch (e) { etat(`⚠ ce n'est pas du JSON valide : ${(e as Error).message}`); }
    };
    const non = document.createElement('button'); non.textContent = '🗑 Enlever'; non.className = 'danger'; non.onclick = enleverSelection;
    s.append(titre, ta, ok, non);
  }
  // Ce qui a changé.
  const m = modifiees();
  $('modifs').innerHTML = m.length ? `Cartes retouchées : <b>${m.map((f) => `${f}.json`).join(', ')}</b>` : 'Aucune retouche pour le moment.';
}
function telecharger(): void {
  const m = modifiees();
  if (!m.length) { etat('rien à télécharger : aucune retouche'); return; }
  const paquet = { _lisez_moi: "Cartes retouchées avec l'éditeur de Grand Theft Poule. Pour les mettre dans le jeu : node scripts/appliquer-cartes.mjs <ce fichier>.", cartes: Object.fromEntries(m.map((f) => [f, cartes[f]])) };
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(paquet, null, 1)], { type: 'application/json' }));
  const d = new Date(); a.download = `cartes-retouchees-${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}.json`;
  a.click(); URL.revokeObjectURL(a.href);
}

/** Les accès à pied depuis la plage (comme les PNJ et le joueur marchent) : les portes, les points de vue, les camps. */
function verifier(): void {
  etat('vérification…');
  setTimeout(() => {
    const nv = construireNavigation(terrain), m = nv.m;
    const cellule = (p: Pt) => { const q = pointPraticable(nv, p[0], p[1], 0.6); if (!q) return -1; return Math.floor((q[1] - terrain.y0) / nv.c) * m + Math.floor((q[0] - terrain.x0) / nv.c); };
    const vu = new Uint8Array(m * m), file: number[] = [];
    const depart = cellule([81.4, 83]);
    if (depart >= 0) { vu[depart] = 1; file.push(depart); }
    while (file.length) {
      const k = file.pop()!, i = k % m, j = (k - i) / m;
      for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
        const a = i + di, b = j + dj; if (a < 0 || b < 0 || a >= m || b >= m) continue;
        const kk = b * m + a; if (vu[kk] || !nv.cout[kk]) continue;
        if (di && dj && (!nv.cout[j * m + a] || !nv.cout[b * m + i])) continue;
        vu[kk] = 1; file.push(kk);
      }
    }
    inaccessibles = [];
    for (const b of terrain.batiments) { const k = cellule([b.porte[0], b.porte[1]]); if (k < 0 || !vu[k]) inaccessibles.push({ nom: `${b.nom} (${b.ou})`, p: [b.porte[0], b.porte[1]] }); }
    for (const v of terrain.pointsDeVue) { const k = cellule([v.x, v.y]); if (k < 0 || !vu[k]) inaccessibles.push({ nom: `point de vue : ${v.nom}`, p: [v.x, v.y] }); }
    const r = $('verif');
    r.innerHTML = inaccessibles.length ? `<span class="ko">${inaccessibles.length} endroit(s) qu'on n'atteint pas à pied depuis la plage</span> (croix rouges ; clic : y aller) :` : '<span class="ok">✔ Tout s\'atteint à pied depuis la plage.</span>';
    if (inaccessibles.length) {
      const ul = document.createElement('ul');
      for (const x of inaccessibles) { const li = document.createElement('li'); li.textContent = x.nom; li.onclick = () => centrer(x.p, 60); ul.append(li); }
      r.append(ul);
    }
    etat(''); dessiner();
  }, 20);
}

// ─── Le départ ───
function demarrer(): void {
  for (const o of OUTILS) { const b = document.createElement('button'); b.textContent = `${o.nom} (${o.touche.toUpperCase()})`; b.dataset.id = o.id; b.onclick = () => choisirOutil(o.id); $('outils').append(b); }
  const sel = $('type-batiment') as HTMLSelectElement;
  for (const t of TYPES_BATIMENT) { const op = document.createElement('option'); op.value = op.textContent = t; sel.append(op); }
  for (const c of CALQUES) {
    const l = document.createElement('label'); const cb = document.createElement('input'); cb.type = 'checkbox'; cb.checked = c.vu;
    cb.onchange = () => { c.vu = cb.checked; if (selection && !calque(selection.calque).vu) selection = null; panneaux(); dessiner(); };
    const pastille = document.createElement('span'); pastille.textContent = '■ '; pastille.style.color = c.couleur;
    l.append(cb, pastille, c.nom); $('calques').append(l);
  }
  $('verifier').onclick = verifier;
  $('telecharger').onclick = telecharger;
  $('annuler-tout').onclick = () => { if (confirm('Effacer toutes tes retouches et repartir des cartes du jeu ?')) { retenir(); cartes = copie(ORIGINAUX); selection = null; change(); } };
  construire();
  window.addEventListener('resize', taille);
  taille();
  centrer([50, 50], Math.min(toile.width, toile.height) / 105);
  choisirOutil('choisir');
  panneaux();
  if (baseDifferente && modifiees().length) {
    // Les cartes du jeu ont changé depuis tes retouches : repartir des nouvelles, ou garder les tiennes.
    if (confirm("Les cartes du jeu ont changé depuis tes dernières retouches (tes cartes ont peut-être déjà été mises dans le jeu).\n\nOK : repartir des cartes du jeu (tes anciennes retouches sont effacées).\nAnnuler : garder tes retouches telles quelles.")) { cartes = copie(ORIGINAUX); change(); }
    else garder();
  } else if (modifiees().length) etat('tes retouches gardées dans ce navigateur sont reprises');
}
demarrer();
// Pour les essais automatiques (une capture qui vise un élément) : la vue.
(window as unknown as { editeur: unknown }).editeur = { vue, versEcran };
