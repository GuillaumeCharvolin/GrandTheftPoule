// Le terrain de l'île, case par case, construit à partir de la carte (carte.json : une seule carte simple, décidé déc. 2026).
// Pur : aucune dépendance à l'affichage. Une case = REGLAGES.tuile unité (≈ 55 cm).
import { CARTE, type Batiment, type Carte } from './donnees';
import { boite, distSeg, hash, inPoly, lisser, type Poly, type Pt } from './geo';
import { regionsDe } from './regions';
import { REGLAGES } from './reglages';
import type { IdObjet } from './objets';

/** Les sortes de sol. */
export enum Sol {
  Mer, Sable, Herbe, Prairie, Mont, Foret, ForetColline, ForetDense, Marais, ChampsZone,
  Lac, Riviere, Rocher, Chemin, Sentier, Place, Champ, Pont, Quai,
  Fosse, Carriere, Clairiere, Mur, PorteMur, SolBat, MurBat, PorteBat,
  /** La roche des montagnes : infranchissable (on passe par les chemins et les vallées). */
  Roc,
  /** Une route (plus large et plus rapide qu'un chemin). */
  Route,
}
export const NOMS_SOL: Record<number, string> = {
  [Sol.Mer]: 'la mer', [Sol.Sable]: 'le sable', [Sol.Herbe]: "l'herbe", [Sol.Prairie]: 'la prairie', [Sol.Mont]: 'la montagne',
  [Sol.Foret]: 'le bois', [Sol.ForetColline]: 'la forêt de collines', [Sol.ForetDense]: 'la forêt noire', [Sol.Marais]: 'le marais',
  [Sol.ChampsZone]: 'les champs', [Sol.Lac]: 'le lac', [Sol.Riviere]: 'la rivière', [Sol.Rocher]: 'les rochers',
  [Sol.Chemin]: 'le chemin', [Sol.Sentier]: 'un sentier', [Sol.Route]: 'la route', [Sol.Place]: 'la place', [Sol.Champ]: 'un champ', [Sol.Pont]: 'un pont',
  [Sol.Quai]: 'le quai', [Sol.Fosse]: 'une fosse', [Sol.Carriere]: 'la carrière', [Sol.Clairiere]: 'une clairière', [Sol.Mur]: 'une muraille',
  [Sol.PorteMur]: 'une porte', [Sol.SolBat]: 'un bâtiment', [Sol.MurBat]: 'un mur', [Sol.PorteBat]: 'une porte', [Sol.Roc]: 'la roche',
};
const EAU = new Set<number>([Sol.Mer, Sol.Lac, Sol.Riviere]);
const BLOQUANT = new Set<number>([Sol.Mer, Sol.Lac, Sol.Riviere, Sol.Rocher, Sol.Mur, Sol.MurBat, Sol.Roc]);
/** Ce qui est aménagé par l'homme : ni arbre ni montagne n'y pousse. */
const AMENAGE = new Set<number>([Sol.Chemin, Sol.Sentier, Sol.Route, Sol.Place, Sol.Champ, Sol.Pont, Sol.Quai, Sol.Fosse, Sol.Carriere,
  Sol.Clairiere, Sol.Mur, Sol.PorteMur, Sol.SolBat, Sol.MurBat, Sol.PorteBat, Sol.Prairie]);

/** Les bâtiments qui ont des murs et une porte (on y entre). */
export const AVEC_MURS = new Set(['maison', 'taverne', 'auberge', 'caserne', 'capitainerie', 'atelier', 'forge', 'herboristerie',
  'tissage', 'halle', 'donjon', 'chateau', 'bergerie', 'palais', 'tour', 'moulin', 'trone']);
/** Les petits objets qui bloquent le passage. */
const OBJETS_PLEINS: Record<string, [number, number]> = { puits: [0.3, 0.3], etal: [0.45, 0.25], tente: [0.5, 0.4], feu: [0.25, 0.25], coffre: [0.2, 0.15], brasero: [0.2, 0.2] };
/** Le nom d'un objet que l'éditeur n'a pas nommé. */
const NOMS_PAR_DEFAUT: Record<string, string> = { grand_arbre: 'Un grand arbre', belvedere: 'Un belvédère', clocher: 'Le clocher', lanterne: 'Une lanterne', brasero: 'Un brasero', torche: 'Une torche' };
/** Les hauteurs où l'on monte (des points de vue, en plus des tours, des guets, des portes des murailles). */
const HAUTEURS = new Set(['guet', 'grand_arbre', 'belvedere', 'clocher', 'phare']);
/** Les sols de chaque sorte de zone. */
const SOL_DE_ZONE: Record<string, number> = { montagne: Sol.Mont, prairie: Sol.Prairie, foret: Sol.Foret, foret_colline: Sol.ForetColline, foret_dense: Sol.ForetDense, marais: Sol.Marais, champs: Sol.ChampsZone, plage: Sol.Sable, rochers: Sol.Rocher };
/** Les sols et les demi-largeurs des trois niveaux de chemins. */
const SOL_DE_CHEMIN: Record<string, [number, number]> = { sentier: [Sol.Sentier, 0.07], chemin: [Sol.Chemin, 0.14], route: [Sol.Route, 0.16] };

export interface BatimentPose {
  nom: string; type: string; x: number; y: number; w: number; h: number; rond: boolean;
  porte: Pt; cote: 'n' | 's' | 'e' | 'o'; ou: string; stade?: number; toit?: string;
  /** À qui il appartient (la région : plaines, port, montagnes, comptoir, un camp ; « ile » si personne), et le lien vers contenu/pnj.json. */
  carte: string; ref?: string;
}
export interface Decor {
  type: string; x: number; y: number; w: number; h: number; nom: string; forme?: Pt[]; chef?: boolean; enerve?: boolean;
  carte: string; ref?: string; travail?: string; dort?: string[];
}
/** Un point nommé de la carte, sans rien de construit (le lac où l'on pêche, une embuscade…). */
interface Repere { nom: string; x: number; y: number; carte: string; ref?: string; travail?: string; /** L'embuscade : les buissons tout autour, où la bande attend, cachée. */ cachettes?: Pt[] }
/** Une parcelle : un champ, une fosse, la carrière, une place. */
interface Parcelle { nom: string; sorte: 'champ' | 'fosse' | 'carriere' | 'place'; carte: string; forme: Pt[] }
interface Bateau { x: number; y: number; grand: boolean; nom: string; carte: string; ref?: string; dort?: string[] }
export interface Arbre { x: number; y: number; r: number; sorte: 0 | 1 | 2 } // 0 bois, 1 collines, 2 forêt noire
export interface Pic { x: number; y: number; s: number }
export interface PointDeVue { x: number; y: number; nom: string }
/** Un panneau à l'entrée d'une région nommée ou d'une forêt nommée : le lire inscrit le lieu dans le carnet (décidé). */
export interface Panneau {
  x: number; y: number; cible: string; nom: string; sorte: 'ville' | 'foret';
  /** Les routes qui y passent (leur nom dit leur destination). */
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
  /** Les sous-zones cachées (déc. 2026) : aucun panneau ne les révèle ; on les découvre en y entrant. */
  cachees: { cible: string; nom: string; dedans: (x: number, y: number) => boolean; boite: { x0: number; y0: number; x1: number; y1: number } }[];
  /** Les barques et bateaux (décor sur l'eau). */
  bateaux: Bateau[];
  reperes: Repere[]; parcelles: Parcelle[];
  /** Les torches posées à l'éditeur (des lumières, la nuit). */
  torches: Pt[];
  /** Les portes des murailles (des postes de garde). */
  portes: { x: number; y: number; carte: string }[];
}

const TYPES_BATEAU = new Set(['barque', 'grand_bateau']);

/** Construire le terrain ; l'éditeur de carte passe sa propre carte (en cours de retouche). */
export function construireTerrain(carte: Carte = CARTE): Terrain {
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
  /** Peint l'intérieur d'un polygone, rangée par rangée (le même calcul que `inPoly`, au centre de chaque case, en bien plus rapide). */
  const peindrePoly = (forme: Poly, s: number, si?: (old: number) => boolean) => {
    const b = boite(forme), j0 = Math.max(0, iy(b.y0)), j1 = Math.min(n - 1, iy(b.y1)), i0 = Math.max(0, ix(b.x0)), i1 = Math.min(n - 1, ix(b.x1));
    for (let j = j0; j <= j1; j++) {
      const y = cy(j), xs: number[] = [];
      for (let k = 0, l = forme.length - 1; k < forme.length; l = k++) {
        const [xk, yk] = forme[k], [xl, yl] = forme[l];
        if ((yk > y) !== (yl > y)) xs.push(((xl - xk) * (y - yk)) / (yl - yk) + xk);
      }
      if (!xs.length) continue;
      xs.sort((u, v) => u - v);
      // Dedans : un nombre impair de croisements strictement à droite du point (comme `inPoly`).
      for (let i = i0; i <= i1; i++) {
        const x = cx(i);
        let droite = 0; for (const c of xs) if (x < c) droite++;
        if (droite % 2 === 1 && (!si || si(get(i, j)))) set(i, j, s);
      }
    }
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
  /** Un liseré de sable le long d'un contour fermé (la côte, la rive d'un lac), sur ce qui n'est pas la mer. */
  const lisere = (P: Pt[], hl: number) => {
    for (let k = 0; k < P.length; k++) {
      const a = P[k], b = P[(k + 1) % P.length];
      parcourir(Math.min(a[0], b[0]) - hl, Math.min(a[1], b[1]) - hl, Math.max(a[0], b[0]) + hl, Math.max(a[1], b[1]) + hl, (i, j, p) => {
        if (get(i, j) !== Sol.Mer && distSeg(p, a, b) < hl) set(i, j, Sol.Sable);
      });
    }
  };
  const regions = regionsDe(carte);
  /** À qui appartient un point (la clé de sa région), et le nom de cette région. */
  const aQui = (p: Pt) => { const r = regions.proprietaire(p); return { carte: r?.appartient ?? 'ile', ou: r?.nom ?? '' }; };

  // ─── 1. La côte : l'herbe dedans (par rangée, les croisements du contour), un liseré de sable le long du bord ───
  const cote = lisser(carte.contour, true);
  for (let j = 0; j < n; j++) {
    const y = cy(j), xs: number[] = [];
    for (let k = 0; k < cote.length; k++) {
      const a = cote[k], b = cote[(k + 1) % cote.length];
      if ((a[1] > y) !== (b[1] > y)) xs.push(a[0] + ((y - a[1]) * (b[0] - a[0])) / (b[1] - a[1]));
    }
    xs.sort((u, v) => u - v);
    for (let k = 0; k + 1 < xs.length; k += 2) for (let i = Math.max(0, Math.ceil((xs[k] - x0) / T - 0.5)); i < n && cx(i) <= xs[k + 1]; i++) sol[j * n + i] = Sol.Herbe;
  }
  lisere(cote, 0.45);

  // ─── 2. Les zones du sol ; la plage et les rochers par-dessus (même sur le sable du bord) ───
  for (const z of carte.zones) {
    const s = SOL_DE_ZONE[z.type];
    if (s !== undefined && z.type !== 'plage' && z.type !== 'rochers') peindrePoly(lisser(z.forme, true), s, (o) => o !== Sol.Mer && o !== Sol.Sable && o !== Sol.Rocher);
  }
  for (const z of carte.zones) if (z.type === 'plage' || z.type === 'rochers') peindrePoly(lisser(z.forme, true), SOL_DE_ZONE[z.type], (o) => o !== Sol.Mer);

  // ─── 3. Les lacs : des trous dans l'île (une rive de sable, puis l'eau) ───
  for (const l of carte.lacs) { const P = lisser(l.forme, true); lisere(P, 0.45); peindrePoly(P, Sol.Lac); }

  // ─── 4. Les rivières ───
  for (const r of carte.rivieres) peindreLigne(lisser(r.points), r.largeur * 0.3, Sol.Riviere);

  // ─── 5. Les routes (avant les parcelles : un champ ou une place passent par-dessus) ───
  const surTerre = (o: number) => !EAU.has(o) && o !== Sol.Rocher;
  for (const c of carte.chemins) if (c.niveau === 'route') peindreLigne(lisser(c.points), SOL_DE_CHEMIN.route[1], Sol.Route, surTerre);

  // ─── 6. Les parcelles, les chemins et les sentiers, les murailles ───
  const zonesLibres: Poly[] = [];
  const parcelles: Parcelle[] = [], reperes: Repere[] = [], portes: Terrain['portes'] = [];
  const SOL_DE_PARCELLE: Record<string, number> = { champ: Sol.Champ, place: Sol.Place, quai: Sol.Quai, fosse: Sol.Fosse, carriere: Sol.Carriere };
  const FORETS = new Set<number>([Sol.Foret, Sol.ForetColline, Sol.ForetDense]);
  for (const pa of carte.parcelles) {
    // Une zone libre (une seule sorte, décidé déc. 2026) : ni arbre ni roche (plus bas), et le sous-bois s'y ouvre en clairière.
    // Une sorte inconnue (une ancienne carte) : ignorée, plutôt que peinte au hasard.
    if (pa.sorte !== 'libre' && SOL_DE_PARCELLE[pa.sorte] === undefined) continue;
    if (pa.sorte === 'libre') { zonesLibres.push(pa.forme); peindrePoly(lisser(pa.forme, true), Sol.Clairiere, (o) => FORETS.has(o)); continue; }
    const centre: Pt = [pa.forme.reduce((s, q) => s + q[0], 0) / pa.forme.length, pa.forme.reduce((s, q) => s + q[1], 0) / pa.forme.length];
    if (pa.sorte !== 'quai') parcelles.push({ nom: pa.nom ?? (pa.sorte === 'place' ? 'la place' : pa.sorte), sorte: pa.sorte, carte: aQui(centre).carte, forme: pa.forme });
    // (Les fosses et les quais gardent leurs angles ; le reste est arrondi.)
    const forme = pa.sorte === 'fosse' || pa.sorte === 'quai' ? pa.forme : lisser(pa.forme, true);
    peindrePoly(forme, SOL_DE_PARCELLE[pa.sorte], pa.sorte === 'quai' ? undefined : surTerre);
  }
  // Route > chemin > sentier (après les tests, déc. 2026) : un chemin ne coupe pas une route, un sentier ni l'un ni l'autre.
  for (const niveau of ['chemin', 'sentier'] as const) for (const c of carte.chemins) {
    if ((c.niveau === 'route' ? 'route' : c.niveau === 'sentier' ? 'sentier' : 'chemin') !== niveau) continue;
    const [s, hl] = SOL_DE_CHEMIN[niveau];
    peindreLigne(lisser(c.points), hl, s, (o) => surTerre(o) && o !== Sol.Place && o !== Sol.Quai && o !== Sol.Route && (niveau === 'chemin' || o !== Sol.Chemin));
  }
  // Les murailles en dernier (elles passent par-dessus tout), puis leurs portes.
  for (const m of carte.murailles) {
    const pts = lisser(m.ouverte ? m.points : [...m.points, m.points[0]], false);
    peindreLigne(pts, 0.13 * (m.epaisseur ?? 1), Sol.Mur, (o) => !EAU.has(o));
    for (const [gx, gy] of m.portes ?? []) {
      parcourir(gx - 0.45, gy - 0.45, gx + 0.45, gy + 0.45, (i, j) => { if (get(i, j) === Sol.Mur) set(i, j, Sol.PorteMur); });
      portes.push({ x: gx, y: gy, carte: aQui([gx, gy]).carte });
    }
  }

  // ─── 7. Les ponts : ils passent par-dessus l'eau ───
  for (const l of carte.ponts) {
    const t = (l.angle * Math.PI) / 180, ux = Math.cos(t), uy = Math.sin(t);
    // La rivière enjambée : la plus proche (sa largeur donne la longueur du pont).
    let riv = 1;
    for (const r of carte.rivieres) {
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
  const marcheSur = (s: number) => [Sol.Chemin, Sol.Sentier, Sol.Route, Sol.Place, Sol.Quai, Sol.Pont, Sol.PorteMur].includes(s);
  const poser = (b: Batiment, nom: string, ou: string, carteDe: string, toit?: string) => {
    const w = b.w ?? 0.9, h = b.h ?? 0.7, rond = b.type === 'tour';
    // La porte : du côté qui donne sur un chemin, une place ou un quai (sinon au sud).
    const cotes: { c: BatimentPose['cote']; p: Pt; dx: number; dy: number }[] = [
      { c: 's', p: [b.x, b.y + h / 2], dx: 0, dy: 1 }, { c: 'n', p: [b.x, b.y - h / 2], dx: 0, dy: -1 },
      { c: 'e', p: [b.x + w / 2, b.y], dx: 1, dy: 0 }, { c: 'o', p: [b.x - w / 2, b.y], dx: -1, dy: 0 },
    ];
    let meilleur = cotes[0], score = -1;
    const impose = b.porte ? cotes.find((c) => c.c === b.porte) : undefined;
    if (impose) meilleur = impose;
    else for (const c of cotes) {
      let sc = 0;
      for (let k = 1; k <= 14; k++) {
        const s = get(ix(c.p[0] + c.dx * k * T), iy(c.p[1] + c.dy * k * T));
        if (marcheSur(s)) { sc = Math.max(sc, 3 - k / 14); break; }
        if (BLOQUANT.has(s)) { sc = Math.max(sc, k === 1 ? -1 : 0.5); break; }
        if (k === 14) sc = Math.max(sc, 1);
      }
      if (sc > score) { score = sc; meilleur = c; }
    }
    const pose: BatimentPose = { nom, type: b.type, x: b.x, y: b.y, w, h, rond, porte: meilleur.p, cote: meilleur.c, ou, stade: b.stade, toit, carte: carteDe, ref: b.ref };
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
    if (rond) pointsDeVue.push({ x: b.x, y: b.y, nom });
  };
  for (const b of carte.batiments) {
    const { carte: cid, ou } = aQui([b.x, b.y]), nom = b.nom ?? NOMS_PAR_DEFAUT[b.type] ?? b.type;
    if (AVEC_MURS.has(b.type)) { poser(b, nom, ou, cid, regions.toit([b.x, b.y])); continue; }
    if (TYPES_BATEAU.has(b.type)) { bateaux.push({ x: b.x, y: b.y, grand: b.type === 'grand_bateau', nom, carte: cid, ref: b.ref, dort: b.dort }); continue; }
    // Les lieux d'embuscade : des repères (rien n'y est construit).
    if (b.type === 'embuscade') { reperes.push({ nom, x: b.x, y: b.y, carte: cid, travail: 'embuscade' }); continue; }
    if (b.type === 'repere') { reperes.push({ nom, x: b.x, y: b.y, carte: cid, ref: b.ref, travail: b.travail }); continue; }
    const [w, h] = OBJETS_PLEINS[b.type] ?? [b.w ?? 0.4, b.h ?? 0.4];
    decors.push({ type: b.type, x: b.x, y: b.y, w, h, nom, forme: b.forme, chef: b.chef, enerve: b.enerve, carte: cid, ref: b.ref, travail: b.travail, dort: b.dort });
    if (HAUTEURS.has(b.type)) pointsDeVue.push({ x: b.x, y: b.y, nom });
    if (OBJETS_PLEINS[b.type]) parcourir(b.x - w / 2, b.y - h / 2, b.x + w / 2, b.y + h / 2, (i, j) => { obstacle[j * n + i] = 1; });
  }
  // Une embuscade appartient au camp le plus proche (les bandits guettent près de chez eux).
  const feux = decors.filter((d) => d.type === 'feu' && d.carte.startsWith('camp_'));
  for (const r of reperes) if (r.travail === 'embuscade' && feux.length) r.carte = feux.reduce((a, b) => (Math.hypot(b.x - r.x, b.y - r.y) < Math.hypot(a.x - r.x, a.y - r.y) ? b : a)).carte;
  for (const p of portes) pointsDeVue.push({ x: p.x, y: p.y, nom: 'Une porte des murailles' });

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

  // Les sous-zones cachées (déc. 2026) : une région ou une zone cochée « cachée » à l'éditeur.
  const cachees: Terrain['cachees'] = [];
  carte.regions.forEach((r, k) => { if (r.cachee && r.forme.length >= 3) cachees.push({ cible: `region_${k}`, nom: r.nom || 'un lieu caché', dedans: (x, y) => inPoly([x, y], r.forme), boite: boite(r.forme) }); });
  carte.zones.forEach((z, k) => { if (z.cachee && z.forme.length >= 3) { const f = lisser(z.forme, true); cachees.push({ cible: `zone_${k}`, nom: z.nom || 'un lieu caché', dedans: (x, y) => inPoly([x, y], f), boite: boite(f) }); } });
  // Les panneaux : là où une route entre dans une région nommée (un royaume, le comptoir, un camp) ou dans une forêt nommée.
  const panneaux: Panneau[] = [];
  type Cible = Omit<Panneau, 'x' | 'y' | 'chemins'>;
  const cibles: Cible[] = [];
  carte.regions.forEach((r, k) => {
    if (!r.nom || r.forme.length < 3) return;
    cibles.push({ cible: `region_${k}`, nom: r.nom, sorte: 'ville', dedans: (x, y) => inPoly([x, y], r.forme), boite: boite(r.forme) });
  });
  carte.zones.forEach((z, k) => {
    if (!z.nom || !['foret', 'foret_colline', 'foret_dense'].includes(z.type)) return;
    const f = lisser(z.forme, true);
    cibles.push({ cible: `zone_${k}`, nom: z.nom, sorte: 'foret', dedans: (x, y) => inPoly([x, y], f), boite: boite(f) });
  });
  for (const r of carte.chemins.filter((c) => c.niveau === 'route' && c.nom).map((c) => ({ nom: c.nom!, points: c.points }))) {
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

  // Les buissons des embuscades (après les tests, déc. 2026 : « les buissons doivent entourer le spot ») : quelques buissons épais tout
  // autour du lieu, de part et d'autre du chemin, à couvert si possible (sous les arbres, en forêt) ; chaque bandit attend dans le sien.
  const t0 = { x0, y0, n, tuile: T, sol, obstacle } as unknown as Terrain;
  const SUR_CHEMIN = new Set<number>([Sol.Route, Sol.Chemin, Sol.Sentier, Sol.Place, Sol.Pont]);
  const libreIci = (x: number, y: number) => [[-0.07, -0.07], [0.07, -0.07], [-0.07, 0.07], [0.07, 0.07]].every(([a, b]) => !bloque(t0, x + a, y + b) && !EAU.has(solA(t0, x + a, y + b)));
  const B = REGLAGES.bandes;
  for (const r of reperes) {
    if (r.travail !== 'embuscade') continue;
    const possibles: { p: Pt; score: number; a: number }[] = [];
    for (let k = 0; k < 24; k++) for (const d of B.buissonsA) {
      const a = (k * Math.PI) / 12, x = r.x + Math.cos(a) * d, y = r.y + Math.sin(a) * d;
      if (!libreIci(x, y) || SUR_CHEMIN.has(solA(t0, x, y))) continue;
      if ([0, 1, 2, 3, 4, 5, 6, 7].some((q) => SUR_CHEMIN.has(solA(t0, x + Math.cos((q * Math.PI) / 4) * B.bordDuChemin, y + Math.sin((q * Math.PI) / 4) * B.bordDuChemin)))) continue;
      const couvert = arbres.filter((t) => Math.hypot(t.x - x, t.y - y) < 0.9).length + (FORETS.has(solA(t0, x, y)) ? 2 : 0);
      possibles.push({ p: [x, y], score: couvert - Math.abs(d - B.buissonsA[1]), a });
    }
    // Les meilleurs, chacun d'un côté différent (au moins… de ses voisins, et à un autre angle) : ils entourent le lieu.
    possibles.sort((u, v) => v.score - u.score);
    const pris: { p: Pt; a: number }[] = [];
    for (const c of possibles) {
      if (pris.length >= B.buissons) break;
      if (pris.some((q) => Math.hypot(q.p[0] - c.p[0], q.p[1] - c.p[1]) < B.ecartBuissons || Math.abs(Math.atan2(Math.sin(q.a - c.a), Math.cos(q.a - c.a))) < Math.PI / 3)) continue;
      pris.push(c);
    }
    r.cachettes = pris.map((c) => c.p);
    for (const c of pris) decors.push({ type: 'cachette', x: c.p[0], y: c.p[1], w: 0.35, h: 0.3, nom: 'Un buisson épais', carte: r.carte });
  }
  return { x0, y0, n, tuile: T, sol, obstacle, batiments, decors, arbres, pics, pointsDeVue, panneaux, bateaux, reperes, parcelles, portes, torches: carte.torches ?? [], cachees };
}

/** Ce que le sol offre à la main (une seule table, pour le joueur sans place et pour le journalier : décidé après les tests de déc. 2026,
 *  « les montagnes n'ont pas de bois ») ; `sauvage` : à qui veut (le champ et le quai sont à ceux qui y ont leur place). */
export const RECOLTE_DU_SOL: readonly { sol: Sol; objet: IdObjet; sauvage: boolean }[] = [
  { sol: Sol.Foret, objet: 'buche', sauvage: true }, { sol: Sol.ForetDense, objet: 'herbes', sauvage: true }, { sol: Sol.ForetColline, objet: 'herbes', sauvage: true },
  { sol: Sol.Carriere, objet: 'pierre', sauvage: true }, { sol: Sol.Fosse, objet: 'minerai', sauvage: true },
  { sol: Sol.Champ, objet: 'ble', sauvage: false }, { sol: Sol.Quai, objet: 'poisson', sauvage: false },
];
/** Ce qu'on récolte à la main ici (rien : null). */
export const recolteDuSol = (t: Terrain, x: number, y: number, sauvageSeulement = false): IdObjet | null =>
  RECOLTE_DU_SOL.find((r) => r.sol === solA(t, x, y) && (!sauvageSeulement || r.sauvage))?.objet ?? null;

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
    case Sol.Sentier: return REGLAGES.vitesseChemins.sentier;
    case Sol.Chemin: return REGLAGES.vitesseChemins.chemin;
    // Le pont et la place du marché comptent comme une route (après les tests, déc. 2026).
    // Les sols bâtis aussi (24/12 : « on est lent dans les maisons ») : le plancher, les portes, le quai.
    case Sol.Route: case Sol.Pont: case Sol.Place: case Sol.SolBat: case Sol.PorteBat: case Sol.PorteMur: case Sol.Quai: return REGLAGES.vitesseChemins.route;
    default: return 1;
  }
}
