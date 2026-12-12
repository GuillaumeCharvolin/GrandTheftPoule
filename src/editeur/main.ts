// L'éditeur de carte (décidé après la grosse session de test de la V2 : « les cartes, c'est moi qui m'en charge ; ensuite tu traduis »).
// Refait sur la carte unique (déc. 2026, audit éditeur ↔ jeu : docs/audit-carte.md) : il montre tout ce que le jeu lit, et seulement ça.
// Le fond est le terrain que le jeu construit à partir de la carte (recalculé à la demande). On télécharge un fichier ;
// `node scripts/appliquer-cartes.mjs <fichier>` l'écrit dans docs/donnees/cartes/carte.json.
import carteJson from '../../docs/donnees/cartes/carte.json';
import pnjJson from '../../docs/donnees/contenu/pnj.json';
import { NIVEAUX, PROPRIETAIRES, SORTES_PARCELLE, SORTES_ZONE, type Carte } from '../sim/donnees';
import { construireTerrain, type Terrain } from '../sim/terrain';
import { construireNavigation, pointPraticable } from '../sim/chemins';
import { REGLAGES } from '../sim/reglages';
import { dessinerCarte, dessinerMorceau, indexer, MORCEAU, PX, type Index } from '../game/rendu';

type Pt = [number, number];
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Json = any;

// ─── La carte (celle du jeu, ou le travail gardé dans ce navigateur) ───
const ORIGINAL: Json = carteJson;
const CLE = 'gtp-editeur-carte-v3';
const copie = <T>(x: T): T => JSON.parse(JSON.stringify(x));
/** Une empreinte de la carte du jeu : si elle a changé depuis tes retouches (Claude y a travaillé), on te le dit. */
const empreinte = (s: string) => { let h = 0; for (let i = 0; i < s.length; i++) h = (Math.imul(h, 31) + s.charCodeAt(i)) | 0; return String(h); };
const BASE = empreinte(JSON.stringify(ORIGINAL));
let baseDifferente = false;
let carte: Json = (() => {
  try {
    const s = localStorage.getItem(CLE);
    if (s) { const g = JSON.parse(s); baseDifferente = g.base !== BASE; return g.carte; }
  } catch { /* rien de gardé */ }
  return copie(ORIGINAL);
})();
const garder = () => { try { localStorage.setItem(CLE, JSON.stringify({ base: BASE, carte })); } catch { /* plein */ } };
const modifiee = () => JSON.stringify(carte) !== JSON.stringify(ORIGINAL);

// ─── Annuler / refaire ───
const avant: string[] = [], apres: string[] = [];
function retenir(): void { avant.push(JSON.stringify(carte)); if (avant.length > 80) avant.shift(); apres.length = 0; }
function annuler(): void { if (!avant.length) return; apres.push(JSON.stringify(carte)); carte = JSON.parse(avant.pop()!); selection = null; change(); }
function refaire(): void { if (!apres.length) return; avant.push(JSON.stringify(carte)); carte = JSON.parse(apres.pop()!); selection = null; change(); }

// ─── Les calques : une sorte d'élément chacun ───
type Calque = 'a_placer' | 'depart' | 'batiments' | 'chemins' | 'ponts' | 'murailles' | 'regions' | 'parcelles' | 'zones' | 'lacs' | 'rivieres' | 'cote' | 'torches';
const CALQUES: { id: Calque; nom: string; couleur: string; vu: boolean }[] = [
  { id: 'a_placer', nom: 'à placer (tes choses nommées)', couleur: '#ff5c8a', vu: true },
  { id: 'depart', nom: 'départ du joueur', couleur: '#ffffff', vu: true },
  { id: 'batiments', nom: 'bâtiments et objets', couleur: '#5ad1ff', vu: true },
  { id: 'chemins', nom: 'sentiers, chemins, routes', couleur: '#ffd24a', vu: true },
  { id: 'ponts', nom: 'ponts', couleur: '#ff4fd8', vu: true },
  { id: 'murailles', nom: 'murailles et portes', couleur: '#e05a4a', vu: true },
  { id: 'regions', nom: 'régions (à qui, toits, noms)', couleur: '#ff9d3b', vu: true },
  { id: 'parcelles', nom: 'champs, places, quais, fosses, carrières, zones libres', couleur: '#9fe07a', vu: false },
  { id: 'zones', nom: 'zones du sol (montagne, forêt, plage…)', couleur: '#c4a7ff', vu: false },
  { id: 'lacs', nom: 'lacs', couleur: '#2fd0c0', vu: false },
  { id: 'rivieres', nom: 'rivières', couleur: '#3a7bff', vu: false },
  { id: 'cote', nom: "côte de l'île", couleur: '#f4e3a1', vu: false },
  { id: 'torches', nom: 'torches (pas encore dans le jeu)', couleur: '#ffef7a', vu: false },
];
const calque = (id: Calque) => CALQUES.find((c) => c.id === id)!;
const COULEUR_NIVEAU: Record<string, string> = { sentier: '#e8c97a', chemin: '#ffd24a', route: '#ff8c2a' };

interface Poignee { get: () => Pt; set: (p: Pt) => void; enlever?: () => boolean }
interface Element {
  calque: Calque; nom: string; forme: 'point' | 'rect' | 'ligne' | 'poly';
  obj: Json; liste: Json[] | null;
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
function trait(c: Calque, nom: string, obj: Json, liste: Json[] | null, arr: Pt[], ferme: boolean): Element {
  return {
    calque: c, nom, forme: ferme ? 'poly' : 'ligne', obj, liste, pts: () => arr, poignees: suite(arr, ferme ? 3 : 2),
    deplacer: (dx, dy) => { for (let i = 0; i < arr.length; i++) arr[i] = pt([arr[i][0] + dx, arr[i][1] + dy]); },
    inserer: (i, p) => { arr.splice(i + 1, 0, pt(p)); },
  };
}
function point(c: Calque, nom: string, obj: Json, liste: Json[] | null, get: () => Pt, set: (p: Pt) => void, extra: Poignee[] = []): Element {
  return { calque: c, nom, forme: 'point', obj, liste, pts: () => [get()], poignees: [{ get, set }, ...extra], deplacer: (dx, dy) => { const p = get(); set(pt([p[0] + dx, p[1] + dy])); } };
}
/** Les objets sans murs ni taille (un point). */
const SANS_TAILLE = new Set(['puits', 'repere', 'feu', 'embuscade', 'coffre', 'barque', 'herbes', 'coupe', 'antre', 'grotte', 'guet', 'tente', 'cabane', 'etal', 'grand_bateau',
  'grand_arbre', 'belvedere', 'souche', 'affleurement', 'filon', 'ponton', 'paillasse', 'butin', 'epave', 'lanterne', 'brasero']);

function elements(): Element[] {
  const els: Element[] = [], c = carte;
  els.push(trait('cote', "la côte de l'île", c, null, c.contour, true));
  (c.lacs ?? []).forEach((l: Json) => els.push(trait('lacs', 'un lac', l, c.lacs, l.forme, true)));
  (c.rivieres ?? []).forEach((r: Json) => els.push(trait('rivieres', `rivière${r.nom ? ` : ${r.nom}` : ''}`, r, c.rivieres, r.points, false)));
  (c.zones ?? []).forEach((z: Json) => els.push(trait('zones', `${z.type}${z.nom ? ` : ${z.nom}` : ''}`, z, c.zones, z.forme, true)));
  (c.regions ?? []).forEach((r: Json) => els.push(trait('regions', `région : ${r.nom}`, r, c.regions, r.forme, true)));
  (c.parcelles ?? []).forEach((p: Json) => els.push(trait('parcelles', `${p.sorte}${p.nom ? ` : ${p.nom}` : ''}`, p, c.parcelles, p.forme, true)));
  (c.chemins ?? []).forEach((ch: Json) => els.push(trait('chemins', `${ch.niveau}${ch.nom ? ` : ${ch.nom}` : ''}`, ch, c.chemins, ch.points, false)));
  for (const m of c.murailles ?? []) {
    els.push(trait('murailles', 'muraille', m, c.murailles, m.points, !m.ouverte));
    (m.portes ?? []).forEach((_: Pt, i: number) => els.push(point('murailles', 'porte de muraille', m.portes[i], m.portes, () => m.portes[i], (p) => { m.portes[i] = pt(p); })));
  }
  for (const l of c.ponts ?? []) {
    const tourner: Poignee = { get: () => { const a = (l.angle * Math.PI) / 180; return [l.x + Math.cos(a) * 1.2, l.y + Math.sin(a) * 1.2]; }, set: (p) => { l.angle = Math.round((Math.atan2(p[1] - l.y, p[0] - l.x) * 180) / Math.PI); } };
    els.push(point('ponts', 'pont', l, c.ponts, () => [l.x, l.y], (p) => { l.x = r2(p[0]); l.y = r2(p[1]); }, [tourner]));
  }
  for (const b of c.batiments ?? []) {
    const nom = `${b.type}${b.nom ? ` : ${b.nom}` : ''}${b.ref ? ` (${b.ref})` : ''}`;
    if (b.forme) els.push(trait('batiments', nom, b, c.batiments, b.forme, true));
    else if (b.w && b.h) els.push({
      calque: 'batiments', nom, forme: 'rect', obj: b, liste: c.batiments,
      pts: () => [[b.x - b.w / 2, b.y - b.h / 2], [b.x + b.w / 2, b.y - b.h / 2], [b.x + b.w / 2, b.y + b.h / 2], [b.x - b.w / 2, b.y + b.h / 2]],
      poignees: [{ get: () => [b.x, b.y], set: (p) => { b.x = r2(p[0]); b.y = r2(p[1]); } },
        { get: () => [b.x + b.w / 2, b.y + b.h / 2], set: (p) => { b.w = Math.max(0.2, r2(2 * (p[0] - b.x))); b.h = Math.max(0.2, r2(2 * (p[1] - b.y))); } }],
      deplacer: (dx, dy) => { b.x = r2(b.x + dx); b.y = r2(b.y + dy); },
    });
    else els.push(point('batiments', nom, b, c.batiments, () => [b.x, b.y], (p) => { b.x = r2(p[0]); b.y = r2(p[1]); }));
  }
  (c.torches ?? []).forEach((_: Pt, i: number) => els.push(point('torches', 'torche', c.torches[i], c.torches, () => c.torches[i], (p) => { c.torches[i] = pt(p); })));
  els.push(point('depart', 'le départ du joueur', c.depart, null, () => c.depart, (p) => { c.depart[0] = r2(p[0]); c.depart[1] = r2(p[1]); }));
  for (const a of c.choses_a_placer ?? []) {
    const nom = `à placer : ${a.nom}`;
    if (a.forme === 'point') els.push(point('a_placer', nom, a, c.choses_a_placer, () => a.points[0], (p) => { a.points[0] = pt(p); }));
    else els.push(trait('a_placer', nom, a, c.choses_a_placer, a.points, a.forme === 'zone'));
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
const sansNotes = () => JSON.stringify(carte, (k, v) => (k === 'choses_a_placer' ? undefined : v));
let dessinee = '';
const aJour = () => sansNotes() === dessinee;
function construire(): void {
  terrain = construireTerrain(carte as Carte);
  idx = indexer(terrain);
  fond = document.createElement('canvas'); fond.width = fond.height = terrain.n;
  dessinerCarte(fond.getContext('2d')!, terrain, 1);
  morceaux.clear();
  dessinee = sansNotes(); majRecalcul();
}
/** Le fond ne se recalcule qu'à la demande (c'est long) : en attendant, les traits de couleur sont la vérité. */
function majRecalcul(): void {
  const ok = aJour();
  $('recalculer').classList.toggle('perime', !ok);
  $('recalcul-etat').innerHTML = ok ? '<span class="ok">Le fond est à jour.</span>' : "<span class=\"ko\">Le fond (l'île) n'est plus à jour</span> : les traits de couleur, eux, le sont.";
}
function recalculer(): void {
  etat("l'île se recalcule…");
  setTimeout(() => {
    try { construire(); inaccessibles = []; etat(''); } catch (e) { etat(`⚠ le jeu ne sait pas construire cette carte : ${(e as Error).message}`); }
    dessiner();
  }, 20);
}
function change(): void {
  tous = elements(); reselectionner(); garder(); panneaux(); majRecalcul(); dessiner();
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
  // Les éléments des calques montrés (les grandes surfaces d'abord).
  const ordre: Calque[] = ['cote', 'zones', 'regions', 'lacs', 'parcelles', 'rivieres', 'chemins', 'murailles', 'ponts', 'batiments', 'torches', 'depart', 'a_placer'];
  for (const cq of ordre) for (const e of tous) if (e.calque === cq && calque(cq).vu) tracer(e, e === selection);
  // Ce qu'on est en train de tracer.
  if (trace.length) {
    ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 2; ctx.setLineDash([4, 3]); ctx.beginPath();
    trace.forEach((p, i) => { const [x, y] = versEcran(p); if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); });
    if (souris) { const [x, y] = versEcran(souris); ctx.lineTo(x, y); }
    ctx.stroke(); ctx.setLineDash([]);
  }
  // Les portes qu'on n'atteint pas à pied depuis le départ.
  ctx.strokeStyle = '#ff2a2a'; ctx.lineWidth = 3;
  for (const x of inaccessibles) { const [a, b] = versEcran(x.p); ctx.beginPath(); ctx.moveTo(a - 7, b - 7); ctx.lineTo(a + 7, b + 7); ctx.moveTo(a + 7, b - 7); ctx.lineTo(a - 7, b + 7); ctx.stroke(); }
}
function etiquette(texte: string, [x, y]: Pt, fond = 'rgba(0,0,0,0.7)', gras = false): void {
  ctx.font = `${gras ? 'bold ' : ''}11px DejaVu Sans, sans-serif`; ctx.fillStyle = fond;
  const w = ctx.measureText(texte).width;
  ctx.fillRect(x - w / 2 - 3, y - 22, w + 6, 15); ctx.fillStyle = '#fff'; ctx.fillText(texte, x - w / 2, y - 10);
}
const centreDe = (Q: Pt[]): Pt => [Q.reduce((s, q) => s + q[0], 0) / Q.length, Q.reduce((s, q) => s + q[1], 0) / Q.length];
function tracer(e: Element, choisi: boolean): void {
  const P = e.pts().map(versEcran), note = e.calque === 'a_placer';
  let couleur = calque(e.calque).couleur;
  if (e.calque === 'chemins') couleur = COULEUR_NIVEAU[e.obj.niveau] ?? couleur;
  ctx.strokeStyle = couleur; ctx.fillStyle = couleur;
  ctx.lineWidth = choisi ? 3 : e.calque === 'chemins' ? ({ sentier: 1.2, chemin: 2, route: 3 } as Record<string, number>)[e.obj.niveau] ?? 2 : note ? 2.5 : 1.6;
  if ((note || e.calque === 'regions') && e.forme !== 'point') ctx.setLineDash([9, 4]);
  if (e.forme === 'point') {
    const [x, y] = P[0], r = e.calque === 'torches' ? 4 : e.calque === 'depart' ? 7 : 5;
    // Une torche éclaire autour d'elle comme autour du personnage la nuit (la portée réduite).
    if (e.calque === 'torches') { ctx.fillStyle = 'rgba(255,220,90,0.18)'; ctx.beginPath(); ctx.arc(x, y, REGLAGES.portee.reduite * vue.s, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = couleur; }
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill(); ctx.strokeStyle = '#000'; ctx.lineWidth = 1; ctx.stroke();
    if (e.calque === 'ponts') { const a = (e.obj.angle * Math.PI) / 180; ctx.strokeStyle = couleur; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x - Math.cos(a) * 0.6 * vue.s, y - Math.sin(a) * 0.6 * vue.s); ctx.lineTo(x + Math.cos(a) * 0.6 * vue.s, y + Math.sin(a) * 0.6 * vue.s); ctx.stroke(); }
  } else {
    ctx.beginPath(); P.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    if (e.forme !== 'ligne') ctx.closePath();
    ctx.stroke();
    if (e.forme !== 'ligne' && (choisi || note)) { ctx.globalAlpha = note && !choisi ? 0.2 : 0.15; ctx.fill(); ctx.globalAlpha = 1; }
  }
  ctx.setLineDash([]);
  // Les noms : des bâtiments de près, des régions et des choses à placer toujours, de ce qui est choisi.
  const Q = e.pts();
  if (note) etiquette(`📌 ${e.obj.nom}`, versEcran(e.forme === 'poly' ? centreDe(Q) : e.forme === 'ligne' ? Q[Math.floor((Q.length - 1) / 2)] : Q[0]), 'rgba(120,10,50,0.85)', true);
  else if (e.calque === 'regions' && e.obj.nom) etiquette(e.obj.nom, versEcran(centreDe(Q)), 'rgba(110,60,10,0.8)', true);
  else if (e.calque === 'depart') etiquette('départ', P[0]);
  else if ((e.calque === 'batiments' && vue.s > 30) || choisi) etiquette(e.obj.nom ?? e.nom, versEcran(e.forme === 'rect' ? [e.obj.x, e.obj.y] : e.forme === 'poly' ? centreDe(Q) : Q[0]));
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
const aireDe = (P: Pt[]) => Math.abs(P.reduce((s, a, i) => { const b = P[(i + 1) % P.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0)) / 2;
/** Les grandes surfaces ne se prennent que par leur bord (sinon, glisser le fond déplacerait la côte, une région…). */
const PAR_LE_BORD = new Set<Calque>(['cote', 'regions', 'zones']);
/** Ce qui est sous la souris (les points d'abord, puis les bâtiments, les traits, les surfaces). */
function touche(p: Pt): Element | null {
  const tol = 7 / vue.s;
  const vus = tous.filter((e) => calque(e.calque).vu);
  const ordre: Element['forme'][] = ['point', 'rect', 'ligne', 'poly'];
  for (const f of ordre) {
    let best: Element | null = null, bd = Infinity;
    for (const e of vus.filter((x) => x.forme === f)) {
      const P = e.pts();
      let d = Infinity;
      const bord = () => (Math.min(...P.map((a, i) => distSegment(p, a, P[(i + 1) % P.length]).d)) <= tol ? 0.001 : Infinity);
      if (f === 'point') d = dist(p, P[0]) <= tol ? dist(p, P[0]) : Infinity;
      else if (f === 'rect' || f === 'poly') d = PAR_LE_BORD.has(e.calque) ? bord() : dedans(p, P) ? 0 : bord();
      else { for (let i = 0; i + 1 < P.length; i++) d = Math.min(d, distSegment(p, P[i], P[i + 1]).d); if (d > tol) d = Infinity; }
      // Le plus petit l'emporte (un bâtiment dans un champ, une parcelle dans une zone).
      const score = d + (f === 'rect' || f === 'poly' ? aireDe(P) : 0) * 1e-6;
      if (d < Infinity && score < bd) { bd = score; best = e; }
    }
    if (best) return best;
  }
  return null;
}
function poigneeSous(p: Pt): Poignee | null {
  if (!selection) return null;
  for (const h of selection.poignees) if (dist(p, h.get()) <= 7 / vue.s) return h;
  return null;
}

// ─── Les outils ───
type Outil = 'choisir' | 'chemin' | 'nature' | 'region' | 'parcelle' | 'muraille' | 'batiment' | 'pont' | 'torche' | 'a_placer';
const OUTILS: { id: Outil; nom: string; touche: string; aide: string; trace?: boolean }[] = [
  { id: 'choisir', nom: '👆 Choisir', touche: 'v', aide: 'Clique sur un élément pour le choisir ; glisse-le, ou glisse un de ses points. Les grandes surfaces (côte, régions, zones) se prennent par leur bord.' },
  { id: 'chemin', nom: '〰 Sentier, chemin, route', touche: 'c', aide: 'Choisis le niveau (à droite) ; chaque clic pose un point ; Entrée ou double-clic pour finir.', trace: true },
  { id: 'nature', nom: '🌲 Zone, lac, rivière', touche: 'z', aide: 'Choisis la sorte (à droite) ; chaque clic pose un point ; Entrée pour finir.', trace: true },
  { id: 'region', nom: '🏰 Région', touche: 'r', aide: "Une région : à qui appartient ce qui est dedans (un royaume, le comptoir, un camp), son nom (le bandeau, les panneaux), la couleur des toits. Chaque clic pose un point ; Entrée pour finir.", trace: true },
  { id: 'parcelle', nom: '▦ Parcelle', touche: 'a', aide: "Un champ, une place, un quai, une fosse, une carrière, ou une zone libre (ni arbre ni roche : un passage dans la montagne, une clairière en forêt, une cour). Chaque clic pose un point ; Entrée pour finir.", trace: true },
  { id: 'muraille', nom: '🧱 Muraille', touche: 'm', aide: 'Chaque clic pose un point ; Entrée pour finir. Ajoute ses portes en la choisissant (« + une porte »).', trace: true },
  { id: 'batiment', nom: '🏠 Bâtiment, objet', touche: 'b', aide: 'Choisis la sorte (à droite), puis clique là où le poser.' },
  { id: 'pont', nom: '🌉 Pont', touche: 'p', aide: 'Clique sur une rivière ; puis tourne-le avec sa poignée.' },
  { id: 'torche', nom: '🔥 Torche', touche: 't', aide: "Clique là où poser une torche (le jeu les éclairera la nuit, plus tard)." },
  { id: 'a_placer', nom: '📌 À placer (nommé)', touche: 'n', aide: "Une chose qui n'existe pas encore dans le jeu : choisis sa forme et son nom (à droite). Un point : un clic. Une zone, une ligne : chaque clic pose un point ; Entrée pour finir." },
];
let outil: Outil = 'choisir';
let trace: Pt[] = [];
let souris: Pt | null = null;
const TYPES_BATIMENT = ['maison', 'atelier', 'forge', 'tissage', 'herboristerie', 'taverne', 'auberge', 'halle', 'caserne', 'capitainerie', 'chateau', 'palais', 'trone', 'moulin', 'tour',
  'etal', 'puits', 'enclos', 'coupe', 'herbes', 'repere', 'embuscade', 'guet', 'feu', 'tente', 'cabane', 'grotte', 'coffre', 'barque', 'grand_bateau', 'antre',
  // À venir (décidé avec l'utilisateur, déc. 2026) : posés à l'éditeur dès maintenant, le jeu leur donnera leur rôle ensuite.
  'grand_arbre', 'belvedere', 'clocher', 'phare', 'souche', 'affleurement', 'filon', 'ponton', 'grange', 'abri', 'paillasse', 'butin', 'epave', 'lanterne', 'brasero'];
/** Ce que fait chaque sorte de bâtiment dans le jeu (pour l'aide). */
const ROLE_BATIMENT: Record<string, string> = {
  maison: 'on y dort (lien vers une maison de pnj.json ; palier de départ)', atelier: 'un lieu de travail (lien)', forge: 'un lieu de travail (lien)', tissage: 'un lieu de travail (lien)',
  herboristerie: 'un lieu de travail (lien)', taverne: 'la louée, les lits, la soirée (lien)', auberge: 'comme une taverne (lien)', halle: 'un lieu de travail (lien)',
  caserne: 'les gardes, le cachot (lien caserne_<royaume>)', capitainerie: 'la caserne du port (lien)', chateau: 'le siège du roi, le trésor (lien)', palais: 'le siège du roi du port (lien)',
  trone: 'le siège du roi des montagnes (lien) ; creusé dans la roche', moulin: 'un lieu de travail (lien moulin_N)', tour: 'un point de vue ; un garde s\'y poste',
  etal: 'la boutique de la place', puits: 'marquera la place du marché (à venir ; aujourd\'hui, c\'est la parcelle « place » qui la donne)', enclos: 'des bêtes (travail : ce qu\'on y fait)', coupe: 'les bûcherons (travail)', herbes: 'un coin d\'herbes (travail ; hors des camps : la tournée des herboristes)',
  repere: 'un point de travail (lien ou travail)', embuscade: 'les bandits du camp le plus proche y guettent', guet: 'un point de vue', feu: 'le cœur d\'un camp',
  tente: 'un lit (qui y dort)', cabane: 'un lit (qui y dort)', grotte: 'un lit (qui y dort)', coffre: 'le butin d\'un camp', barque: 'une barque (lien ; qui y dort)', grand_bateau: 'un bateau (lien ; qui y dort)',
  antre: 'un antre de monstres (place réservée)',
  grand_arbre: 'à venir : un point de vue (on y monte)', belvedere: 'à venir : un rocher-belvédère, point de vue', clocher: 'à venir : un clocher, point de vue',
  phare: 'à venir : un point de vue qui éclaire la nuit', souche: 'à venir : du bois à récolter à la main', affleurement: 'à venir : de la pierre à récolter à la main',
  filon: 'à venir : du minerai à récolter à la main', ponton: 'à venir : un coin de pêche à la main', grange: 'à venir : un abri où l\'on dort mieux que par terre (gratuit)',
  abri: 'à venir : un abri où l\'on dort mieux que par terre', paillasse: 'à venir : une paillasse, mieux que par terre', butin: 'à venir : un butin enterré, à qui le trouve',
  epave: 'à venir : là où arrivent les naufragés (aujourd\'hui : le départ du joueur)', lanterne: 'à venir : une lumière la nuit', brasero: 'à venir : une lumière la nuit',
};

const valeurDe = (id: string) => (document.getElementById(id) as HTMLSelectElement | HTMLInputElement).value;
const formeAPlacer = () => valeurDe('forme-a-placer') as 'point' | 'zone' | 'ligne';
/** Le nom de la chose à placer : celui écrit à droite, sinon on le demande. */
function nomAPlacer(): string | null {
  const champ = document.getElementById('nom-a-placer') as HTMLInputElement;
  let nom = champ.value.trim();
  if (!nom) { nom = (prompt("Comment s'appelle ce que tu veux placer ?") ?? '').trim(); champ.value = nom; }
  return nom || null;
}
function ajouter(liste: string, o: Json): void {
  retenir();
  (carte[liste] ??= []).push(o);
  change();
  selection = tous.find((e) => e.obj === o) ?? null;
  // On montre le calque de ce qu'on vient d'ajouter.
  if (selection && !calque(selection.calque).vu) montrer(selection.calque);
  panneaux(); dessiner();
}
function montrer(c: Calque): void { calque(c).vu = true; const cb = document.querySelector(`#calques input[data-id="${c}"]`) as HTMLInputElement | null; if (cb) cb.checked = true; }
function finirTrace(): void {
  const pts = trace.map(pt), ligne = outil === 'chemin' || outil === 'muraille' || (outil === 'nature' && valeurDe('sorte-nature') === 'riviere') || (outil === 'a_placer' && formeAPlacer() === 'ligne');
  const min = ligne ? 2 : 3;
  trace = [];
  if (pts.length < min) { if (pts.length) etat(`⚠ il faut au moins ${min} points`); dessiner(); return; }
  if (outil === 'chemin') ajouter('chemins', { niveau: valeurDe('niveau-chemin'), points: pts });
  else if (outil === 'nature') {
    const s = valeurDe('sorte-nature');
    if (s === 'riviere') ajouter('rivieres', { largeur: 0.7, points: pts });
    else if (s === 'lac') ajouter('lacs', { forme: pts });
    else ajouter('zones', { type: s, forme: pts });
  } else if (outil === 'region') { const nom = (prompt('Le nom de la région (il s\'affiche dans le bandeau) :') ?? '').trim(); if (nom) ajouter('regions', { nom, forme: pts }); else dessiner(); }
  else if (outil === 'parcelle') ajouter('parcelles', { sorte: valeurDe('sorte-parcelle'), forme: pts });
  else if (outil === 'muraille') ajouter('murailles', { points: pts, ouverte: true });
  else if (outil === 'a_placer') { const nom = nomAPlacer(); if (nom) ajouter('choses_a_placer', { nom, forme: formeAPlacer(), points: pts }); else dessiner(); }
}
function poser(p: Pt): void {
  if (outil === 'torche') { ajouter('torches', pt(p)); return; }
  if (outil === 'pont') { ajouter('ponts', { x: r2(p[0]), y: r2(p[1]), angle: 0 }); return; }
  if (outil === 'a_placer') { const nom = nomAPlacer(); if (nom) ajouter('choses_a_placer', { nom, forme: 'point', points: [pt(p)] }); return; }
  if (outil === 'batiment') {
    const type = valeurDe('type-batiment');
    const b: Json = { type, x: r2(p[0]), y: r2(p[1]) };
    if (!SANS_TAILLE.has(type)) { b.w = type === 'maison' ? 0.9 : 1.4; b.h = type === 'maison' ? 0.7 : 1.0; b.nom = `nouveau : ${type}`; }
    if (type === 'maison') b.stade = 1;
    ajouter('batiments', b);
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
  const o = OUTILS.find((x) => x.id === outil)!;
  if (o.trace || (outil === 'a_placer' && formeAPlacer() !== 'point')) { trace.push(p); dessiner(); return; }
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
  const r = terrain ? regionIci(p) : '';
  etatSouris(`${p[0].toFixed(2)} ; ${p[1].toFixed(2)}${r ? ` · ${r}` : ''}`);
  if (!prise) { if (trace.length) dessiner(); return; }
  aBouge = true;
  if (prise.sorte === 'vue') { vue.ox = prise.o[0] - (ev.offsetX - prise.de[0]) / vue.s; vue.oy = prise.o[1] - (ev.offsetY - prise.de[1]) / vue.s; dessiner(); }
  else if (prise.sorte === 'poignee') { prise.h.set(p); dessiner(); }
  else { prise.e.deplacer(p[0] - prise.de[0], p[1] - prise.de[1]); prise.de = p; dessiner(); }
});
/** Le nom de la plus petite région sous la souris (et à qui elle est). */
function regionIci(p: Pt): string {
  const r = (carte.regions ?? []).filter((x: Json) => x.forme?.length >= 3 && dedans(p, x.forme)).sort((a: Json, b: Json) => aireDe(a.forme) - aireDe(b.forme))[0];
  return r ? `${r.nom}${r.appartient ? ` (${r.appartient})` : ''}` : '';
}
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
  const tag = (ev.target as HTMLElement).tagName;
  if (tag === 'TEXTAREA' || tag === 'INPUT' || tag === 'SELECT') return;
  if (ev.ctrlKey && ev.key.toLowerCase() === 'z') { ev.preventDefault(); annuler(); return; }
  if (ev.ctrlKey && ev.key.toLowerCase() === 'y') { ev.preventDefault(); refaire(); return; }
  if (ev.key === 'Enter') { finirTrace(); return; }
  if (ev.key === 'Escape') { trace = []; selection = null; choisirOutil('choisir'); return; }
  if ((ev.key === 'Delete' || ev.key === 'Backspace') && selection) { enleverSelection(); return; }
  const o = OUTILS.find((x) => x.touche === ev.key.toLowerCase());
  if (o && !ev.ctrlKey) choisirOutil(o.id);
});
function enleverSelection(): void {
  if (!selection?.liste) { if (selection) etat('⚠ on ne peut pas enlever ' + selection.nom); return; }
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
  for (const [id, pour] of [['choix-batiment', 'batiment'], ['choix-a-placer', 'a_placer'], ['choix-nature', 'nature'], ['choix-chemin', 'chemin'], ['choix-parcelle', 'parcelle']] as const)
    ($(id) as HTMLElement).style.display = o === pour ? 'block' : 'none';
  $('aide-outil').textContent = OUTILS.find((x) => x.id === o)!.aide;
  panneaux(); dessiner();
}

/** Les liens possibles vers contenu/pnj.json (maisons, lieux de travail, coffres). */
const REFS: string[] = [
  ...(pnjJson as Json).maisons.map((m: Json) => m.id), ...(pnjJson as Json).lieux_de_travail.map((l: Json) => l.id), ...(pnjJson as Json).coffres.map((c: Json) => c.id),
];
/** Les champs que le jeu lit, par calque : seulement ceux-là sont montrés. */
type Champ = { cle: string; nom: string; sorte: 'texte' | 'nombre' | 'choix' | 'case' | 'couleur' | 'liste'; choix?: readonly string[]; si?: (o: Json) => boolean; aide?: string };
const AVEC_MURS = new Set(['maison', 'atelier', 'forge', 'tissage', 'herboristerie', 'taverne', 'auberge', 'halle', 'caserne', 'capitainerie', 'chateau', 'palais', 'trone', 'moulin', 'tour']);
const CHAMPS: Partial<Record<Calque, Champ[]>> = {
  batiments: [
    { cle: 'type', nom: 'Sorte', sorte: 'choix', choix: TYPES_BATIMENT },
    { cle: 'nom', nom: 'Nom', sorte: 'texte', aide: 'affiché dans le jeu (enseignes, messages, ce que font les gens)' },
    { cle: 'ref', nom: 'Lien (pnj.json)', sorte: 'texte', si: (o) => AVEC_MURS.has(o.type) || ['repere', 'barque', 'grand_bateau', 'feu'].includes(o.type), aide: 'la maison ou le lieu de travail de pnj.json' },
    { cle: 'stade', nom: 'Palier de départ', sorte: 'nombre', si: (o) => o.type === 'maison' },
    { cle: 'travail', nom: 'Travail', sorte: 'texte', si: (o) => ['enclos', 'coupe', 'herbes', 'repere'].includes(o.type), aide: 'le travail de pnj.json qui se fait ici' },
    { cle: 'dort', nom: 'Qui y dort', sorte: 'liste', si: (o) => ['tente', 'cabane', 'grotte', 'barque', 'grand_bateau'].includes(o.type), aide: 'des identifiants de pnj.json, séparés par des virgules' },
    { cle: 'chef', nom: 'Le chef', sorte: 'case', si: (o) => ['tente', 'cabane', 'grotte'].includes(o.type) },
    { cle: 'creuse', nom: 'Creusé dans la roche', sorte: 'case', si: (o) => AVEC_MURS.has(o.type) },
  ],
  zones: [{ cle: 'type', nom: 'Sorte', sorte: 'choix', choix: SORTES_ZONE }, { cle: 'nom', nom: 'Nom', sorte: 'texte', aide: 'le bandeau ; les panneaux à l\'entrée des forêts' }],
  regions: [
    { cle: 'nom', nom: 'Nom', sorte: 'texte', aide: 'le bandeau, les panneaux à l\'entrée' },
    { cle: 'appartient', nom: 'À qui', sorte: 'choix', choix: ['', ...PROPRIETAIRES], aide: 'ce qui est dedans lui appartient (vide : la région autour décide)' },
    { cle: 'toit', nom: 'Couleur des toits', sorte: 'couleur' },
  ],
  chemins: [{ cle: 'niveau', nom: 'Niveau', sorte: 'choix', choix: NIVEAUX, aide: 'sentier ×1,1, chemin ×1,2, route ×1,3 (la vitesse)' }, { cle: 'nom', nom: 'Nom', sorte: 'texte', si: (o) => o.niveau === 'route', aide: 'les panneaux disent les routes qui passent' }],
  parcelles: [{ cle: 'sorte', nom: 'Sorte', sorte: 'choix', choix: SORTES_PARCELLE }, { cle: 'nom', nom: 'Nom', sorte: 'texte', si: (o) => ['champ', 'fosse', 'place'].includes(o.sorte), aide: 'le travail de pnj.json (« champ 3 », « fosse 1 »)' }],
  rivieres: [{ cle: 'nom', nom: 'Nom', sorte: 'texte' }, { cle: 'largeur', nom: 'Largeur', sorte: 'nombre', aide: 'aussi la longueur des ponts' }],
  ponts: [{ cle: 'angle', nom: 'Angle', sorte: 'nombre' }],
  murailles: [{ cle: 'ouverte', nom: 'Ouverte (pas fermée en boucle)', sorte: 'case' }, { cle: 'epaisseur', nom: 'Épaisseur', sorte: 'nombre' }],
  a_placer: [{ cle: 'nom', nom: 'Nom', sorte: 'texte' }],
};
function champ(o: Json, c: Champ): HTMLElement {
  const l = document.createElement('label'); l.className = 'champ';
  const t = document.createElement('span'); t.textContent = c.nom; l.append(t);
  let e: HTMLInputElement | HTMLSelectElement;
  if (c.sorte === 'choix') { const s = document.createElement('select'); for (const v of c.choix!) { const op = document.createElement('option'); op.value = v; op.textContent = v || '(personne)'; s.append(op); } s.value = o[c.cle] ?? ''; e = s; }
  else {
    const i = document.createElement('input');
    i.type = c.sorte === 'nombre' ? 'number' : c.sorte === 'case' ? 'checkbox' : c.sorte === 'couleur' ? 'color' : 'text';
    if (c.sorte === 'nombre') i.step = 'any';
    if (c.sorte === 'case') i.checked = !!o[c.cle];
    else if (c.sorte === 'liste') i.value = (o[c.cle] ?? []).join(', ');
    else i.value = o[c.cle] ?? (c.sorte === 'couleur' ? '#888888' : '');
    if (c.cle === 'ref') i.setAttribute('list', 'refs');
    e = i;
  }
  e.onchange = () => {
    retenir();
    let v: Json = e instanceof HTMLInputElement && e.type === 'checkbox' ? e.checked : e.value;
    if (c.sorte === 'nombre') v = e.value === '' ? undefined : Number(e.value);
    if (c.sorte === 'liste') v = e.value.split(',').map((x) => x.trim()).filter(Boolean);
    if (v === '' || v === false || v === undefined || (Array.isArray(v) && !v.length)) delete o[c.cle]; else o[c.cle] = v;
    change();
  };
  l.append(e);
  if (c.aide) { const a = document.createElement('div'); a.className = 'petit'; a.textContent = c.aide; l.append(a); }
  return l;
}
function panneaux(): void {
  const s = $('selection');
  if (!selection) s.innerHTML = 'Rien (clique sur un élément).';
  else {
    s.innerHTML = '';
    const sel = selection, o = sel.obj;
    const titre = document.createElement('div');
    titre.innerHTML = `<b>${sel.nom}</b>${sel.calque === 'batiments' && ROLE_BATIMENT[o.type] ? `<br><span class="petit">dans le jeu : ${ROLE_BATIMENT[o.type]}</span>` : ''}`;
    s.append(titre);
    for (const c of CHAMPS[sel.calque] ?? []) if (!c.si || c.si(o)) s.append(champ(o, c));
    // Une muraille : ajouter une porte (au milieu de son premier pan).
    if (sel.calque === 'murailles' && !Array.isArray(o)) {
      const b = document.createElement('button'); b.textContent = '+ une porte';
      b.onclick = () => { retenir(); const [a, z] = [o.points[0], o.points[1]]; (o.portes ??= []).push(pt([(a[0] + z[0]) / 2, (a[1] + z[1]) / 2])); change(); };
      s.append(b);
    }
    if (sel.liste) { const non = document.createElement('button'); non.textContent = '🗑 Enlever'; non.className = 'danger'; non.onclick = enleverSelection; s.append(non); }
  }
  $('modifs').innerHTML = modifiee() ? '<b>Tu as retouché la carte.</b>' : 'Aucune retouche pour le moment.';
}
function telecharger(): void {
  if (!modifiee()) { etat('rien à télécharger : aucune retouche'); return; }
  const paquet = { _lisez_moi: "Carte retouchée avec l'éditeur de Grand Theft Poule. Pour la mettre dans le jeu : node scripts/appliquer-cartes.mjs <ce fichier>.", cartes: { carte } };
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([JSON.stringify(paquet, null, 1)], { type: 'application/json' }));
  const d = new Date(); a.download = `carte-retouchee-${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}.json`;
  a.click(); URL.revokeObjectURL(a.href);
}

/** Les accès à pied depuis le départ (comme les PNJ et le joueur marchent) : les portes, les points de vue, les camps. */
function verifier(): void {
  etat('vérification…');
  setTimeout(() => {
    if (!aJour()) construire();
    const nv = construireNavigation(terrain), m = nv.m;
    const cellule = (p: Pt) => { const q = pointPraticable(nv, p[0], p[1], 0.6); if (!q) return -1; return Math.floor((q[1] - terrain.y0) / nv.c) * m + Math.floor((q[0] - terrain.x0) / nv.c); };
    const vu = new Uint8Array(m * m), file: number[] = [];
    const depart = cellule(carte.depart);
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
    if (depart < 0) inaccessibles.push({ nom: 'le départ du joueur (il tombe dans l\'eau ou un mur)', p: carte.depart });
    for (const b of terrain.batiments) { const k = cellule([b.porte[0], b.porte[1]]); if (k < 0 || !vu[k]) inaccessibles.push({ nom: `${b.nom} (${b.ou || 'à personne'})`, p: [b.porte[0], b.porte[1]] }); }
    for (const v of terrain.pointsDeVue) { const k = cellule([v.x, v.y]); if (k < 0 || !vu[k]) inaccessibles.push({ nom: `point de vue : ${v.nom}`, p: [v.x, v.y] }); }
    const r = $('verif');
    r.innerHTML = inaccessibles.length ? `<span class="ko">${inaccessibles.length} endroit(s) qu'on n'atteint pas à pied depuis le départ</span> (croix rouges ; clic : y aller) :` : '<span class="ok">✔ Tout s\'atteint à pied depuis le départ.</span>';
    if (inaccessibles.length) {
      const ul = document.createElement('ul');
      for (const x of inaccessibles) { const li = document.createElement('li'); li.textContent = x.nom; li.onclick = () => centrer(x.p, 60); ul.append(li); }
      r.append(ul);
    }
    etat(''); dessiner();
  }, 20);
}

// ─── Le départ ───
function remplir(id: string, valeurs: readonly string[], noms: Record<string, string> = {}): void {
  const sel = $(id) as HTMLSelectElement;
  for (const v of valeurs) { const op = document.createElement('option'); op.value = v; op.textContent = noms[v] ?? v; sel.append(op); }
}
function demarrer(): void {
  for (const o of OUTILS) { const b = document.createElement('button'); b.textContent = `${o.nom} (${o.touche.toUpperCase()})`; b.dataset.id = o.id; b.onclick = () => choisirOutil(o.id); $('outils').append(b); }
  remplir('type-batiment', TYPES_BATIMENT);
  remplir('niveau-chemin', NIVEAUX, { sentier: 'sentier (×1,1)', chemin: 'chemin (×1,2)', route: 'route (×1,3)' });
  remplir('sorte-nature', [...SORTES_ZONE, 'lac', 'riviere'], { foret: 'forêt', foret_colline: 'forêt de colline', foret_dense: 'forêt dense', riviere: 'rivière' });
  remplir('sorte-parcelle', SORTES_PARCELLE, { carriere: 'carrière', libre: 'libre (ni arbre ni roche : passage, clairière, cour)' });
  const dl = $('refs'); for (const r of REFS) { const op = document.createElement('option'); op.value = r; dl.append(op); }
  for (const c of CALQUES) {
    const l = document.createElement('label'); const cb = document.createElement('input'); cb.type = 'checkbox'; cb.checked = c.vu; cb.dataset.id = c.id;
    cb.onchange = () => { c.vu = cb.checked; if (selection && !calque(selection.calque).vu) selection = null; panneaux(); dessiner(); };
    const pastille = document.createElement('span'); pastille.textContent = '■ '; pastille.style.color = c.couleur;
    l.append(cb, pastille, c.nom); $('calques').append(l);
  }
  $('verifier').onclick = verifier;
  $('recalculer').onclick = recalculer;
  $('telecharger').onclick = telecharger;
  $('annuler-tout').onclick = () => { if (confirm('Effacer toutes tes retouches et repartir de la carte du jeu ?')) { retenir(); carte = copie(ORIGINAL); selection = null; change(); } };
  if (baseDifferente && modifiee()) {
    // La carte du jeu a changé depuis tes retouches : repartir de la nouvelle (recommandé), ou garder la tienne.
    if (confirm("La carte du jeu a changé depuis tes dernières retouches : Claude y a travaillé, ou a mis ta carte dans le jeu.\n\nOK (conseillé) : repartir de la carte du jeu.\nAnnuler : garder ta version — attention, quand tu l'enverras, elle effacera ce que Claude a fait entre-temps.")) carte = copie(ORIGINAL);
    garder();
  } else if (modifiee()) etat('tes retouches gardées dans ce navigateur sont reprises');
  try { construire(); } catch (e) { etat(`⚠ le jeu ne sait pas construire cette carte : ${(e as Error).message}`); }
  tous = elements();
  window.addEventListener('resize', taille);
  taille();
  centrer([50, 50], Math.min(toile.width, toile.height) / 105);
  choisirOutil('choisir');
  panneaux();
}
demarrer();
// Pour les essais automatiques (une capture qui vise un élément) : la vue.
(window as unknown as { editeur: unknown }).editeur = { vue, versEcran, elements: () => tous.map((e) => ({ calque: e.calque, nom: e.nom, pts: e.pts() })) };
