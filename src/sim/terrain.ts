// Le terrain de l'île, case par case, construit à partir des cartes de conception (ile.json et les sous-cartes).
// Pur : aucune dépendance à l'affichage. Une case = REGLAGES.tuile unité (≈ 55 cm).
import { ILE, SOUS_CARTES, type Batiment, type IleData } from './donnees';
import { angDist, boite, distSeg, hash, inEllipse, inPoly, lisser, rad, type Poly, type Pt } from './geo';
import { REGLAGES } from './reglages';

/** Les sortes de sol. */
export enum Sol {
  Mer, Sable, Herbe, Prairie, Mont, Foret, ForetColline, ForetDense, Marais, ChampsZone,
  Lac, Riviere, Douve, Rocher, Chemin, Sentier, Place, Champ, Pont, Quai,
  Fosse, Carriere, Clairiere, Mur, PorteMur, SolBat, MurBat, PorteBat,
  /** La roche des montagnes : infranchissable (on passe par les chemins et les vallées). */
  Roc,
}
export const NOMS_SOL: Record<number, string> = {
  [Sol.Mer]: 'la mer', [Sol.Sable]: 'le sable', [Sol.Herbe]: "l'herbe", [Sol.Prairie]: 'la prairie', [Sol.Mont]: 'la montagne',
  [Sol.Foret]: 'le bois', [Sol.ForetColline]: 'la forêt de collines', [Sol.ForetDense]: 'la forêt noire', [Sol.Marais]: 'le marais',
  [Sol.ChampsZone]: 'les champs', [Sol.Lac]: 'le lac', [Sol.Riviere]: 'la rivière', [Sol.Douve]: 'la douve', [Sol.Rocher]: 'les rochers',
  [Sol.Chemin]: 'le chemin', [Sol.Sentier]: 'un sentier', [Sol.Place]: 'la place', [Sol.Champ]: 'un champ', [Sol.Pont]: 'un pont',
  [Sol.Quai]: 'le quai', [Sol.Fosse]: 'une fosse', [Sol.Carriere]: 'la carrière', [Sol.Clairiere]: 'une clairière', [Sol.Mur]: 'une muraille',
  [Sol.PorteMur]: 'une porte', [Sol.SolBat]: 'un bâtiment', [Sol.MurBat]: 'un mur', [Sol.PorteBat]: 'une porte', [Sol.Roc]: 'la roche',
};
const EAU = new Set<number>([Sol.Mer, Sol.Lac, Sol.Riviere, Sol.Douve]);
const BLOQUANT = new Set<number>([Sol.Mer, Sol.Lac, Sol.Riviere, Sol.Douve, Sol.Rocher, Sol.Mur, Sol.MurBat, Sol.Roc]);
/** Ce qui est aménagé par l'homme : ni arbre ni montagne n'y pousse. */
const AMENAGE = new Set<number>([Sol.Chemin, Sol.Sentier, Sol.Place, Sol.Champ, Sol.Pont, Sol.Quai, Sol.Fosse, Sol.Carriere,
  Sol.Clairiere, Sol.Mur, Sol.PorteMur, Sol.SolBat, Sol.MurBat, Sol.PorteBat, Sol.Douve, Sol.Prairie]);

/** Les bâtiments qui ont des murs et une porte (on y entre). */
const AVEC_MURS = new Set(['maison', 'taverne', 'auberge', 'caserne', 'capitainerie', 'atelier', 'forge', 'herboristerie',
  'tissage', 'halle', 'donjon', 'chateau', 'bergerie', 'palais', 'tour', 'moulin', 'trone']);
/** Les petits objets qui bloquent le passage. */
const OBJETS_PLEINS: Record<string, [number, number]> = { puits: [0.3, 0.3], etal: [0.45, 0.25], tente: [0.5, 0.4], feu: [0.25, 0.25], coffre: [0.2, 0.15] };

export interface BatimentPose {
  nom: string; type: string; x: number; y: number; w: number; h: number; rond: boolean;
  porte: Pt; cote: 'n' | 's' | 'e' | 'o'; ou: string; stade?: number; toit?: string;
  /** La sous-carte d'où il vient (plaines, port…), et le lien vers contenu/pnj.json (maison ou lieu de travail). */
  carte: string; ref?: string;
}
export interface Decor {
  type: string; x: number; y: number; w: number; h: number; nom: string; forme?: Pt[]; chef?: boolean;
  carte: string; ref?: string; travail?: string; dort?: string[];
}
/** Un point nommé des cartes, sans rien de construit (le lac où l'on pêche, un séchoir…). */
interface Repere { nom: string; x: number; y: number; carte: string; ref?: string; travail?: string }
/** Une parcelle : un champ, une fosse, la carrière, une place. */
interface Parcelle { nom: string; sorte: 'champ' | 'fosse' | 'carriere' | 'place'; carte: string; forme: Pt[] }
interface Bateau { x: number; y: number; grand: boolean; nom: string; carte: string; ref?: string; dort?: string[] }
export interface Arbre { x: number; y: number; r: number; sorte: 0 | 1 | 2 } // 0 bois, 1 collines, 2 forêt noire
export interface Pic { x: number; y: number; s: number }
export interface PointDeVue { x: number; y: number; nom: string }
/** Un panneau à l'entrée d'une ville, d'un hameau, du comptoir ou d'une forêt (v0.7) : le lire inscrit le lieu dans le carnet (décidé). */
export interface Panneau {
  x: number; y: number; cible: string; nom: string; sorte: 'ville' | 'foret';
  /** Les chemins qui y passent (leur nom dit leur destination). */
  chemins: string[];
  /** La zone du lieu (pour l'inscrire sur la carte du carnet). */
  dedans: (x: number, y: number) => boolean; boite: { x0: number; y0: number; x1: number; y1: number };
}

export interface Terrain {
  /** Origine (unités) et taille de la grille (cases). */
  x0: number; y0: number; n: number; tuile: number;
  sol: Uint8Array;
  /** 1 = un obstacle sur la case (tronc, rocher, objet). */
  obstacle: Uint8Array;
  batiments: BatimentPose[]; decors: Decor[]; arbres: Arbre[]; pics: Pic[];
  pointsDeVue: PointDeVue[];
  panneaux: Panneau[];
  /** Les barques et bateaux (décor sur l'eau). */
  bateaux: Bateau[];
  reperes: Repere[]; parcelles: Parcelle[];
  /** Les portes des murailles (des postes de garde). */
  portes: { x: number; y: number; carte: string }[];
}

const TYPES_BATEAU = new Set(['barque', 'grand_bateau']);

/** Construire le terrain ; l'éditeur de carte passe ses propres cartes (l'île et les sous-cartes en cours de retouche). */
/** Le rayon de la côte (le cercle irrégulier et ses presqu'îles) dans une direction (degrés) : l'île quand elle n'a pas de contour dessiné. */
export function rayonCote(ile: IleData['ile'], a: number): number {
  const t = rad(a);
  let r = ile.r * (1 + 0.022 * Math.sin(3 * t + 0.5) + 0.014 * Math.sin(7 * t + 1.3) + 0.008 * Math.sin(13 * t + 2));
  for (const p of ile.presquiles ?? []) r += p.longueur * Math.exp(-Math.pow(angDist(a, p.angle) / p.largeur, 4));
  return r;
}

export function construireTerrain(data: IleData = ILE, sous: typeof SOUS_CARTES = SOUS_CARTES): Terrain {
  const T = REGLAGES.tuile, x0 = -6, y0 = -6, n = Math.ceil(112 / T);
  const sol = new Uint8Array(n * n), obstacle = new Uint8Array(n * n);
  const ix = (x: number) => Math.floor((x - x0) / T), iy = (y: number) => Math.floor((y - y0) / T);
  const cx = (i: number) => x0 + (i + 0.5) * T, cy = (j: number) => y0 + (j + 0.5) * T;
  const get = (i: number, j: number) => (i < 0 || j < 0 || i >= n || j >= n ? Sol.Mer : sol[j * n + i]);
  const set = (i: number, j: number, s: number) => { if (i >= 0 && j >= 0 && i < n && j < n) sol[j * n + i] = s; };
  /** Parcourt les cases d'une boîte (en unités) et appelle f avec le centre de chaque case. */
  const parcourir = (bx0: number, by0: number, bx1: number, by1: number, f: (i: number, j: number, p: Pt) => void) => {
    const i0 = Math.max(0, ix(bx0)), i1 = Math.min(n - 1, ix(bx1)), j0 = Math.max(0, iy(by0)), j1 = Math.min(n - 1, iy(by1));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) f(i, j, [cx(i), cy(j)]);
  };
  const peindrePoly = (forme: Poly, s: number, si?: (old: number) => boolean) => {
    const b = boite(forme);
    parcourir(b.x0, b.y0, b.x1, b.y1, (i, j, p) => { if (inPoly(p, forme) && (!si || si(get(i, j)))) set(i, j, s); });
  };
  /** Peint une bande le long d'une ligne (demi-largeur hl). */
  const peindreLigne = (pts: Poly, hl: number, s: number, si?: (old: number) => boolean) => {
    for (let k = 1; k < pts.length; k++) {
      const a = pts[k - 1], b = pts[k];
      parcourir(Math.min(a[0], b[0]) - hl, Math.min(a[1], b[1]) - hl, Math.max(a[0], b[0]) + hl, Math.max(a[1], b[1]) + hl, (i, j, p) => {
        if (distSeg(p, a, b) <= hl && (!si || si(get(i, j)))) set(i, j, s);
      });
    }
  };

  // ─── 1. La côte : un cercle irrégulier, la presqu'île, le sable, les rochers, la plage d'arrivée ───
  const ile = data.ile;
  const coastR = (a: number) => rayonCote(ile, a);
  const dansAngle = (a: number, [a0, a1]: [number, number]) => a >= a0 && a <= a1;
  const angleDe = (p: Pt) => ((Math.atan2(p[1] - ile.cy, p[0] - ile.cx) * 180) / Math.PI + 360) % 360;
  if (ile.contour && ile.contour.length >= 3) {
    // La côte dessinée à l'éditeur : l'herbe dedans (par rangée, les croisements du contour), puis le sable et les rochers le long du bord.
    const P = lisser(ile.contour, true);
    sol.fill(Sol.Mer);
    for (let j = 0; j < n; j++) {
      const y = cy(j), xs: number[] = [];
      for (let k = 0; k < P.length; k++) {
        const a = P[k], b = P[(k + 1) % P.length];
        if ((a[1] > y) !== (b[1] > y)) xs.push(a[0] + ((y - a[1]) * (b[0] - a[0])) / (b[1] - a[1]));
      }
      xs.sort((u, v) => u - v);
      for (let k = 0; k + 1 < xs.length; k += 2) for (let i = Math.max(0, Math.ceil((xs[k] - x0) / T - 0.5)); i < n && cx(i) <= xs[k + 1]; i++) sol[j * n + i] = Sol.Herbe;
    }
    for (let k = 0; k < P.length; k++) {
      const a = P[k], b = P[(k + 1) % P.length];
      // La plage et les rochers : selon la direction du bout de côte (vu du centre de l'île).
      const ang = angleDe([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]), plage = dansAngle(ang, ile.plage), rocher = (ile.rochers ?? []).some((r) => dansAngle(ang, r));
      const hl = plage ? 1.4 : 0.45, s = rocher && !plage ? Sol.Rocher : Sol.Sable;
      parcourir(Math.min(a[0], b[0]) - hl, Math.min(a[1], b[1]) - hl, Math.max(a[0], b[0]) + hl, Math.max(a[1], b[1]) + hl, (i, j, p) => {
        if (get(i, j) !== Sol.Mer && distSeg(p, a, b) < hl) set(i, j, s);
      });
    }
  } else for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = cx(i), y = cy(j), a = ((Math.atan2(y - ile.cy, x - ile.cx) * 180) / Math.PI + 360) % 360;
    const d = coastR(a) - Math.hypot(x - ile.cx, y - ile.cy);
    let s: number = Sol.Mer;
    if (d > 0) {
      const plage = dansAngle(a, ile.plage);
      const rocher = (ile.rochers ?? []).some((r) => dansAngle(a, r));
      if (d < (plage ? 1.4 : 0.45)) s = rocher && !plage ? Sol.Rocher : Sol.Sable;
      else s = Sol.Herbe;
    }
    sol[j * n + i] = s;
  }

  // ─── 2. Les zones (montagnes, prairies, forêts, marais, champs) ───
  const zoneSol: Record<string, number> = { montagne: Sol.Mont, prairie: Sol.Prairie, foret: Sol.Foret, foret_colline: Sol.ForetColline, foret_dense: Sol.ForetDense, marais: Sol.Marais, champs: Sol.ChampsZone };
  for (const z of data.zones) {
    const s = zoneSol[z.type];
    if (s !== undefined) peindrePoly(lisser(z.forme, true), s, (o) => o !== Sol.Mer && o !== Sol.Sable && o !== Sol.Rocher);
  }

  // ─── 3. Les eaux : le lac, la crique et son chenal vers la mer ───
  for (const e of data.eaux) {
    if (e.forme && e.forme.length >= 3) {
      // Un contour libre (dessiné à l'éditeur) : une rive de sable, puis l'eau.
      const P = lisser(e.forme, true);
      for (let k = 0; k < P.length; k++) {
        const a = P[k], b = P[(k + 1) % P.length];
        parcourir(Math.min(a[0], b[0]) - 0.5, Math.min(a[1], b[1]) - 0.5, Math.max(a[0], b[0]) + 0.5, Math.max(a[1], b[1]) + 0.5, (i, j, p) => {
          if (distSeg(p, a, b) < 0.45 && get(i, j) !== Sol.Mer) set(i, j, Sol.Sable);
        });
      }
      peindrePoly(P, e.type === 'lac' ? Sol.Lac : Sol.Mer);
    } else parcourir(e.cx - e.rx - 1, e.cy - e.ry - 1, e.cx + e.rx + 1, e.cy + e.ry + 1, (i, j, p) => {
      if (inEllipse(p, e)) set(i, j, e.type === 'lac' ? Sol.Lac : Sol.Mer);
      else if (inEllipse(p, e, 0.45) && get(i, j) !== Sol.Mer) set(i, j, Sol.Sable);
    });
    if (e.type === 'crique' && e.embouchure !== undefined) {
      const t = rad(e.embouchure), hw = e.ry * 0.3;
      const fin: Pt = [e.cx + Math.cos(t) * (e.rx + 12), e.cy + Math.sin(t) * (e.rx + 12)];
      peindreLigne([[e.cx, e.cy], fin], hw + 0.45, Sol.Sable, (o) => o !== Sol.Mer);
      peindreLigne([[e.cx, e.cy], fin], hw, Sol.Mer);
    }
  }

  // ─── 4. Les rivières ───
  for (const r of data.rivieres) peindreLigne(lisser(r.points), r.largeur * 0.3, Sol.Riviere);

  // ─── 5. Les chemins de l'île ───
  const surTerre = (o: number) => !EAU.has(o) && o !== Sol.Rocher;
  for (const r of data.routes) peindreLigne(lisser(r.points), 0.16, Sol.Chemin, surTerre);

  // ─── 6. Les sous-cartes : champs, places, carrières, fosses, clairières, douves, quais, chemins, murailles ───
  const zonesLibres: Poly[] = [];
  const parcelles: Parcelle[] = [], reperes: Repere[] = [], portes: Terrain['portes'] = [];
  for (const { carte, id: cid } of sous) {
    for (const c of carte.champs ?? []) parcelles.push({ nom: c.nom, sorte: 'champ', carte: cid, forme: c.forme });
    for (const c of carte.fosses ?? []) parcelles.push({ nom: c.nom, sorte: 'fosse', carte: cid, forme: c.forme });
    for (const c of carte.carrieres ?? []) parcelles.push({ nom: c.nom, sorte: 'carriere', carte: cid, forme: c.forme });
    for (const c of carte.places ?? []) parcelles.push({ nom: c.nom ?? 'la place', sorte: 'place', carte: cid, forme: c.forme });
    for (const m of carte.murailles ?? []) for (const [x, y] of m.portes ?? []) portes.push({ x, y, carte: cid });
    for (const c of carte.clairieres ?? []) peindrePoly(lisser(c, true), Sol.Clairiere, surTerre);
    for (const c of carte.champs ?? []) peindrePoly(lisser(c.forme, true), Sol.Champ, surTerre);
    for (const c of carte.carrieres ?? []) peindrePoly(lisser(c.forme, true), Sol.Carriere, surTerre);
    for (const c of carte.fosses ?? []) peindrePoly(c.forme, Sol.Fosse, surTerre);
    for (const c of carte.places ?? []) peindrePoly(lisser(c.forme, true), Sol.Place, surTerre);
    for (const d of carte.douves ?? []) {
      peindrePoly(d, Sol.Douve);
      // Une douve coupe la terre d'une mer à l'autre : on la prolonge jusqu'à l'eau, des deux côtés.
      const b = boite(d);
      for (let i = ix(b.x0); i <= ix(b.x1); i++) for (const sens of [-1, 1]) {
        for (let j = sens < 0 ? iy(b.y0) : iy(b.y1), k = 0; k < 400; j += sens, k++) {
          if (get(i, j) === Sol.Mer) break;
          if (inPoly([cx(i), cy(j)], d)) continue;
          set(i, j, Sol.Douve);
        }
      }
    }
    for (const q of carte.quais ?? []) peindrePoly(q.forme, Sol.Quai);
    for (const c of carte.chemins ?? []) peindreLigne(lisser(c.points), c.sentier ? 0.07 : 0.14, c.sentier ? Sol.Sentier : Sol.Chemin,
      (o) => surTerre(o) && o !== Sol.Place && o !== Sol.Quai);
    for (const z of carte.zones_libres ?? []) zonesLibres.push(z);
  }
  // Les murailles en dernier (elles passent par-dessus tout), puis leurs portes.
  for (const { carte } of sous) for (const m of carte.murailles ?? []) {
    const pts = lisser(m.ouverte ? m.points : [...m.points, m.points[0]], false);
    peindreLigne(pts, 0.13 * (m.epaisseur ?? 1), Sol.Mur, (o) => !EAU.has(o));
    for (const [gx, gy] of m.portes ?? []) parcourir(gx - 0.45, gy - 0.45, gx + 0.45, gy + 0.45, (i, j) => { if (get(i, j) === Sol.Mur) set(i, j, Sol.PorteMur); });
  }

  // ─── 7. Les ponts (et le pont-levis) : ils passent par-dessus l'eau ───
  for (const l of data.lieux) {
    if (l.type !== 'pont' && l.type !== 'pont_levis') continue;
    const t = rad(l.angle ?? 0), ux = Math.cos(t), uy = Math.sin(t);
    // La rivière enjambée : la plus proche (sa largeur donne la longueur du pont).
    let riv = 1;
    for (const r of data.rivieres) {
      const pts = lisser(r.points);
      for (let k = 1; k < pts.length; k++) if (distSeg([l.x, l.y], pts[k - 1], pts[k]) < 1.5) riv = Math.max(riv === 1 ? 0 : riv, r.largeur);
    }
    const demiL = riv * 0.3 + 0.5, demiW = 0.2;
    parcourir(l.x - 2, l.y - 2, l.x + 2, l.y + 2, (i, j, [x, y]) => {
      const a = (x - l.x) * ux + (y - l.y) * uy, b = -(x - l.x) * uy + (y - l.y) * ux;
      if (Math.abs(a) <= demiL && Math.abs(b) <= demiW) set(i, j, Sol.Pont);
    });
  }

  // ─── 8. Les bâtiments (murs, sol, porte) et les petits objets ───
  const batiments: BatimentPose[] = [], decors: Decor[] = [], bateaux: Bateau[] = [], pointsDeVue: PointDeVue[] = [];
  /** Les cases des bâtiments creusés dans la roche (hors de leur porte) : elles n'ouvrent pas la montagne autour d'elles. */
  const creuses = new Uint8Array(n * n);
  const marcheSur = (s: number) => [Sol.Chemin, Sol.Sentier, Sol.Place, Sol.Quai, Sol.Pont, Sol.PorteMur].includes(s);
  const poser = (b: Batiment, ou: string, carte: string, toit?: string) => {
    const w = b.w ?? 0.9, h = b.h ?? 0.7, rond = b.type === 'tour';
    // La porte : du côté qui donne sur un chemin, une place ou un quai (sinon au sud).
    const cotes: { c: BatimentPose['cote']; p: Pt; dx: number; dy: number }[] = [
      { c: 's', p: [b.x, b.y + h / 2], dx: 0, dy: 1 }, { c: 'n', p: [b.x, b.y - h / 2], dx: 0, dy: -1 },
      { c: 'e', p: [b.x + w / 2, b.y], dx: 1, dy: 0 }, { c: 'o', p: [b.x - w / 2, b.y], dx: -1, dy: 0 },
    ];
    let meilleur = cotes[0], score = -1;
    for (const c of cotes) {
      let sc = 0;
      for (let k = 1; k <= 14; k++) {
        const s = get(ix(c.p[0] + c.dx * k * T), iy(c.p[1] + c.dy * k * T));
        if (marcheSur(s)) { sc = Math.max(sc, 3 - k / 14); break; }
        if (BLOQUANT.has(s)) { sc = Math.max(sc, k === 1 ? -1 : 0.5); break; }
        if (k === 14) sc = Math.max(sc, 1);
      }
      if (sc > score) { score = sc; meilleur = c; }
    }
    const pose: BatimentPose = { nom: b.nom, type: b.type, x: b.x, y: b.y, w, h, rond, porte: meilleur.p, cote: meilleur.c, ou, stade: b.stade, toit, carte, ref: b.ref };
    batiments.push(pose);
    const e = T * 1.01; // épaisseur d'un mur : une case
    parcourir(b.x - w / 2, b.y - h / 2, b.x + w / 2, b.y + h / 2, (i, j, [x, y]) => {
      let bord: boolean;
      if (rond) { const r = Math.hypot(x - b.x, y - b.y); if (r > w / 2) return; bord = r > w / 2 - e; }
      else bord = x < b.x - w / 2 + e || x > b.x + w / 2 - e || y < b.y - h / 2 + e || y > b.y + h / 2 - e;
      // La porte : un carré autour de son point (au moins trois cases de large, même si le point tombe entre deux rangées de cases).
      const pres = Math.abs(x - meilleur.p[0]) <= T * 1.6 && Math.abs(y - meilleur.p[1]) <= T * 1.6;
      set(i, j, bord ? (pres ? Sol.PorteBat : Sol.MurBat) : Sol.SolBat);
      if (b.creuse && !(bord && pres)) creuses[j * n + i] = 1;
    });
    if (rond) pointsDeVue.push({ x: b.x, y: b.y, nom: b.nom });
  };
  for (const { carte, nom: ou, id: cid } of sous) {
    for (const b of carte.batiments) {
      if (AVEC_MURS.has(b.type)) { poser(b, ou, cid, carte.toit?.couleur); continue; }
      if (TYPES_BATEAU.has(b.type)) { bateaux.push({ x: b.x, y: b.y, grand: b.type === 'grand_bateau', nom: b.nom, carte: cid, ref: b.ref, dort: b.dort }); continue; }
      // Les lieux d'embuscade (v0.9) : des repères (rien n'y est construit).
      if (b.type === 'embuscade') { reperes.push({ nom: b.nom, x: b.x, y: b.y, carte: cid, travail: 'embuscade' }); continue; }
      if (b.type === 'repere') { reperes.push({ nom: b.nom, x: b.x, y: b.y, carte: cid, ref: b.ref, travail: b.travail }); continue; }
      const [w, h] = OBJETS_PLEINS[b.type] ?? [b.w ?? 0.4, b.h ?? 0.4];
      decors.push({ type: b.type, x: b.x, y: b.y, w, h, nom: b.nom, forme: b.forme, chef: b.chef, carte: cid, ref: b.ref, travail: b.travail, dort: b.dort });
      if (b.type === 'guet') pointsDeVue.push({ x: b.x, y: b.y, nom: b.nom });
      if (OBJETS_PLEINS[b.type]) parcourir(b.x - w / 2, b.y - h / 2, b.x + w / 2, b.y + h / 2, (i, j) => { obstacle[j * n + i] = 1; });
    }
    for (const m of carte.murailles ?? []) for (const [gx, gy] of m.portes ?? []) pointsDeVue.push({ x: gx, y: gy, nom: 'Une porte des murailles' });
  }
  // Ce que l'île place seule : les moulins (à côté de leur pont), la salle du trône, la barque de la plage.
  for (const l of data.lieux) {
    if (l.type === 'moulin') poser({ nom: `Le moulin ${l.id.slice(-1)}`, type: 'moulin', x: l.x, y: l.y, w: 0.8, h: 0.7, ref: l.id }, 'Royaume des plaines', 'plaines');
    if (l.type === 'trone') poser({ nom: 'La salle du trône', type: 'trone', x: l.x, y: l.y, w: 2.4, h: 1.6, ref: 'donjon_montagnes', creuse: l.creuse }, 'Royaume des montagnes', 'montagnes');
    if (l.type === 'bateau' && l.y > 80) bateaux.push({ x: l.x, y: l.y, grand: false, nom: 'La barque échouée', carte: 'ile' });
  }

  // ─── 9. La roche des montagnes : on ne passe que par les chemins, les vallées, les villes ───
  // (Sur les cartes, « la roche fait le reste » : ici, la montagne loin de tout aménagement est infranchissable.)
  const C = 5, nc = Math.ceil(n / C);
  const celluleLibre = new Uint8Array(nc * nc);
  for (const z of zonesLibres) {
    const b = boite(z);
    for (let cj = Math.max(0, Math.floor(iy(b.y0) / C)); cj <= Math.min(nc - 1, Math.floor(iy(b.y1) / C)); cj++)
      for (let ci = Math.max(0, Math.floor(ix(b.x0) / C)); ci <= Math.min(nc - 1, Math.floor(ix(b.x1) / C)); ci++)
        if (inPoly([x0 + (ci + 0.5) * C * T, y0 + (cj + 0.5) * C * T], z)) celluleLibre[cj * nc + ci] = 1;
  }
  {
    const graine = new Set<number>([...AMENAGE].filter((s) => s !== Sol.Mur));
    const dist = new Int16Array(nc * nc).fill(-1), file = new Int32Array(nc * nc);
    let a = 0, b = 0;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      if ((!graine.has(sol[j * n + i]) && !obstacle[j * n + i]) || creuses[j * n + i]) continue;
      const c = Math.floor(j / C) * nc + Math.floor(i / C);
      if (dist[c] < 0) { dist[c] = 0; file[b++] = c; }
    }
    const M = REGLAGES.margeMontagne;
    while (a < b) {
      const c = file[a++], ci = c % nc, cj = (c - ci) / nc;
      if (dist[c] >= M) continue;
      for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const ii = ci + di, jj = cj + dj;
        if (ii < 0 || jj < 0 || ii >= nc || jj >= nc) continue;
        const cc = jj * nc + ii;
        if (dist[cc] < 0) { dist[cc] = dist[c] + 1; file[b++] = cc; }
      }
    }
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      if (sol[j * n + i] !== Sol.Mont) continue;
      const c = Math.floor(j / C) * nc + Math.floor(i / C);
      if (!celluleLibre[c] && dist[c] < 0) sol[j * n + i] = Sol.Roc;
    }
  }

  // ─── 10. Les arbres et les sommets (jamais sur ce qui est aménagé) ───
  // Un masque grossier (cellules de 5 cases) de ce qui est aménagé, pour les tenir à l'écart.
  const masque = new Uint8Array(nc * nc);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) if (AMENAGE.has(sol[j * n + i]) || obstacle[j * n + i]) masque[Math.floor(j / C) * nc + Math.floor(i / C)] = 1;
  for (let c = 0; c < nc * nc; c++) if (celluleLibre[c]) masque[c] = 1;
  const libre = (x: number, y: number, r: number) => {
    const ci0 = Math.floor(ix(x - r) / C), ci1 = Math.floor(ix(x + r) / C), cj0 = Math.floor(iy(y - r) / C), cj1 = Math.floor(iy(y + r) / C);
    for (let cj = cj0; cj <= cj1; cj++) for (let ci = ci0; ci <= ci1; ci++) {
      if (ci < 0 || cj < 0 || ci >= nc || cj >= nc || masque[cj * nc + ci]) return false;
    }
    return true;
  };
  const arbres: Arbre[] = [], pics: Pic[] = [];
  const pres = (x: number, y: number, r: number, s: Set<number>) => {
    for (const [dx, dy] of [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]]) if (s.has(get(ix(x + dx), iy(y + dy)))) return true;
    return false;
  };
  const bloquer = (x: number, y: number, r: number) => parcourir(x - r, y - r, x + r, y + r, (i, j, p) => {
    if (Math.hypot(p[0] - x, p[1] - y) <= r) obstacle[j * n + i] = 1;
  });
  const semer = (sorte: number, pas: number, place: (x: number, y: number, h: number) => void) => {
    for (let y = y0; y < y0 + n * T; y += pas) for (let x = x0; x < x0 + n * T; x += pas) {
      const px = x + hash(x, y) * pas * 0.8, py = y + hash(y, x) * pas * 0.8;
      if (get(ix(px), iy(py)) !== sorte) continue;
      place(px, py, hash(px * 3.1, py * 1.7));
    }
  };
  const nonPassable = new Set<number>([...EAU, Sol.Sable, Sol.Rocher]);
  const forets: [number, number, Arbre['sorte']][] = [[Sol.Foret, 0.6, 0], [Sol.ForetColline, 0.85, 1], [Sol.ForetDense, 0.4, 2]];
  for (const [s, pas, sorte] of forets) semer(s, pas, (x, y, h) => {
    if (!libre(x, y, 0.3) || pres(x, y, 0.35, nonPassable)) return;
    const r = (sorte === 2 ? 0.26 : 0.3) + h * 0.12;
    arbres.push({ x, y, r, sorte }); bloquer(x, y, T * 0.9);
  });
  semer(Sol.Herbe, 2.6, (x, y, h) => {
    if (h > 0.25 || !libre(x, y, 0.6) || pres(x, y, 0.5, nonPassable)) return;
    arbres.push({ x, y, r: 0.3 + h * 0.3, sorte: 0 }); bloquer(x, y, T * 0.9);
  });
  // Les sommets : dessinés sur la roche (elle bloque déjà), jamais au bord d'un passage.
  const passable = new Set<number>([Sol.Mont, Sol.Herbe, Sol.Prairie, Sol.Chemin, Sol.Sentier, ...AMENAGE]);
  semer(Sol.Roc, 0.95, (x, y, h) => {
    if (pres(x, y, 0.55, passable) || pres(x, y - 0.6, 0.3, passable) || pres(x, y, 0.4, nonPassable)) return;
    pics.push({ x, y, s: 0.75 + h * 0.5 });
  });

  // Les panneaux (v0.7) : là où un chemin entre dans une ville, un hameau, le comptoir ou une forêt (proposition de Claude, `16-interface.md` §9).
  const panneaux: Panneau[] = [];
  const RAYONS: Record<string, number> = { ville: 4.5, ville_crique: 4.5, hameau: 2.2, marchand: 4.2 };
  // Le point du port est au milieu de la crique (dans l'eau) : sa ville est au nord, autour du quai.
  const CENTRES: Record<string, Pt> = { port: [21.5, 53.5] };
  type Cible = Omit<Panneau, 'x' | 'y' | 'chemins'>;
  const cibles: Cible[] = [];
  for (const l of data.lieux) {
    const r = RAYONS[l.type];
    if (!r || !l.nom) continue;
    const [cx, cy] = CENTRES[l.id] ?? [l.x, l.y];
    cibles.push({ cible: l.id, nom: l.type === 'marchand' ? 'Le comptoir de la guilde' : l.nom, sorte: 'ville', dedans: (x, y) => Math.hypot(x - cx, y - cy) <= r, boite: { x0: cx - r, y0: cy - r, x1: cx + r, y1: cy + r } });
  }
  for (const z of data.zones) {
    if (!['foret', 'foret_colline', 'foret_dense'].includes(z.type)) continue;
    const f = lisser(z.forme, true), b = boite(f);
    cibles.push({ cible: z.id, nom: z.nom === 'bois' ? 'le bois' : z.nom, sorte: 'foret', dedans: (x, y) => inPoly([x, y], f), boite: b });
  }
  for (const r of data.routes) {
    const pts = lisser(r.points), fin: Pt[] = [];
    for (let i = 0; i + 1 < pts.length; i++) {
      const [a, b] = [pts[i], pts[i + 1]], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.25));
      for (let k = 0; k < n; k++) fin.push([a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n]);
    }
    for (const c of cibles) {
      for (let i = 1; i < fin.length; i++) {
        const avant = c.dedans(fin[i - 1][0], fin[i - 1][1]), maintenant = c.dedans(fin[i][0], fin[i][1]);
        if (avant === maintenant) continue;
        // Juste dehors, sur le bord du chemin.
        const dehors = avant ? fin[Math.min(fin.length - 1, i + 1)] : fin[Math.max(0, i - 2)];
        const [dx, dy] = [fin[i][0] - fin[i - 1][0], fin[i][1] - fin[i - 1][1]], l = Math.hypot(dx, dy) || 1;
        // D'un côté du chemin, sinon de l'autre ; jamais dans un bâtiment, un mur ou l'eau (après les tests de la V2 : un panneau dans la forge).
        const libre = (q: Pt) => { const s = get(ix(q[0]), iy(q[1])); return s !== Sol.SolBat && s !== Sol.MurBat && s !== Sol.PorteBat && s !== Sol.Mur && !EAU.has(s); };
        const cotes: Pt[] = [[dehors[0] - (dy / l) * 0.32, dehors[1] + (dx / l) * 0.32], [dehors[0] + (dy / l) * 0.32, dehors[1] - (dx / l) * 0.32]];
        const p = cotes.find(libre);
        if (!p) continue;
        const meme = panneaux.find((q) => q.cible === c.cible && Math.hypot(q.x - p[0], q.y - p[1]) < 3);
        if (meme) { if (!meme.chemins.includes(r.nom)) meme.chemins.push(r.nom); continue; }
        panneaux.push({ ...c, x: p[0], y: p[1], chemins: [r.nom] });
        decors.push({ type: 'panneau', x: p[0], y: p[1], w: 0.3, h: 0.3, nom: `Panneau : ${c.nom}`, carte: 'ile' });
      }
    }
  }

  return { x0, y0, n, tuile: T, sol, obstacle, batiments, decors, arbres, pics, pointsDeVue, panneaux, bateaux, reperes, parcelles, portes };
}

// ─── Questions sur le terrain ───
export const solA = (t: Terrain, x: number, y: number): number => {
  const i = Math.floor((x - t.x0) / t.tuile), j = Math.floor((y - t.y0) / t.tuile);
  return i < 0 || j < 0 || i >= t.n || j >= t.n ? Sol.Mer : t.sol[j * t.n + i];
};
export const bloque = (t: Terrain, x: number, y: number): boolean => {
  const i = Math.floor((x - t.x0) / t.tuile), j = Math.floor((y - t.y0) / t.tuile);
  if (i < 0 || j < 0 || i >= t.n || j >= t.n) return true;
  return BLOQUANT.has(t.sol[j * t.n + i]) || t.obstacle[j * t.n + i] === 1;
};
/** Le facteur de vitesse sur une case (1 = normal). */
export function vitesseSur(t: Terrain, x: number, y: number): number {
  const R = REGLAGES.ralentissement;
  switch (solA(t, x, y)) {
    case Sol.ForetDense: return R.foretDense;
    case Sol.Marais: return R.marais;
    case Sol.Fosse: return R.fosse;
    case Sol.Sable: return R.sable;
    default: return 1;
  }
}
