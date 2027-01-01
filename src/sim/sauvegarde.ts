// La sauvegarde (décidé : automatique à l'aube, et « recommencer la journée »).
// Le monde est un graphe d'objets qui se citent (un habitant est dans sa boutique, son poste, sa course…) : on l'écrit tel quel,
// avec ses liens, ses Map et ses Set. Ce qui se reconstruit à l'identique n'est pas écrit : le terrain et la navigation (on les
// reconstruit, puis on retrouve leurs objets dans le même ordre). Les fonctions (les branchements entre modules) se refont au chargement.
import { creerMonde, type Monde } from './monde';
import { brancher } from './societe';
import { estDeLaCour } from './capacites';
import { ajouterTrait } from './traits';
import { faireHasard } from './societe/commun';
import { brancherEtalDuJoueur, brancherLesTresors, type Boutique } from './economie';

/** Ce qui est sauvé du monde (tout, sauf le terrain, la navigation et les fonctions). */
export const CLES: (keyof Monde)[] = ['habitants', 'economie', 'societe', 'horloge', 'joueur', 'poule', 'sommation', 'embuscade', 'demande', 'duel', 'heureLoi', 'evenements', 'vuJusqua', 'parleLe', 'triche', 'graine'];
/** Ce qui ne s'écrit pas, exprès : l'île elle-même (elle se reconstruit à l'identique). Un test vérifie que tout le reste est dans CLES. */
export const NON_SAUVES: (keyof Monde)[] = ['terrain', 'navigation'];
export const VERSION_SAUVEGARDE = 13;

/** Une partie de la version 11 (décidé, 24/12 : plus de grades, seulement des rôles) : l'ancien couple rôle et grade devient un rôle. */
function convertirLesGrades(objets: { t: string; v: unknown }[]): void {
  for (const o of objets) {
    const v = o.v as Record<string, Ecrit>;
    if (o.t !== 'O' || !('grade' in v)) continue;
    if (v.role === 'noblesse') v.role = v.grade === 'roi' ? 'roi' : 'chevalier';
    else if (v.role === 'garde' && v.grade === 'capitaine') v.role = 'capitaine';
    else if (v.role === 'bandit' && v.grade === 'chef') v.role = 'chef de bande';
    delete v.grade;
  }
}

/** Les objets du terrain et de la navigation, numérotés dans un ordre qui ne dépend que de leur construction. */
function externes(m: Monde): Map<object, number> {
  const ids = new Map<object, number>();
  const pile: unknown[] = [m.terrain, m.navigation];
  // (Les chemins gardés et leurs repères se calculent en jouant : ils ne sont pas de l'île.)
  const sauf = new Set<unknown>([m.navigation.cache, m.navigation.reperes]);
  while (pile.length) {
    const o = pile.pop();
    if (o === null || typeof o !== 'object' || ids.has(o) || sauf.has(o)) continue;
    ids.set(o, ids.size);
    if (ArrayBuffer.isView(o)) continue;
    if (o instanceof Map) { for (const [k, v] of [...o].reverse()) { pile.push(v); pile.push(k); } continue; }
    if (o instanceof Set) { for (const v of [...o].reverse()) pile.push(v); continue; }
    const vals = Array.isArray(o) ? o : Object.values(o);
    for (let i = vals.length - 1; i >= 0; i--) pile.push(vals[i]);
  }
  return ids;
}

type Ecrit = number | string | boolean | null | { r: number } | { x: number } | { u: 1 } | { n: string };

/** Le monde en texte. */
export function sauver(m: Monde): string {
  const ext = externes(m);
  const ids = new Map<object, number>();
  const objets: unknown[] = [];
  const ecrire = (v: unknown): Ecrit => {
    if (v === undefined) return { u: 1 };
    if (typeof v === 'number') return Number.isFinite(v) ? v : { n: String(v) };
    if (v === null || typeof v === 'string' || typeof v === 'boolean') return v;
    if (typeof v === 'function') return { u: 1 };
    const o = v as object;
    const e = ext.get(o);
    if (e !== undefined) return { x: e };
    let id = ids.get(o);
    if (id !== undefined) return { r: id };
    id = objets.length; ids.set(o, id); objets.push(null);
    if (ArrayBuffer.isView(o)) objets[id] = { t: 'T', k: o.constructor.name, v: Array.from(o as unknown as ArrayLike<number>) };
    else if (o instanceof Map) objets[id] = { t: 'M', v: [...o].map(([k, w]) => [ecrire(k), ecrire(w)]) };
    else if (o instanceof Set) objets[id] = { t: 'S', v: [...o].map(ecrire) };
    else if (Array.isArray(o)) objets[id] = { t: 'A', v: o.map(ecrire) };
    else {
      const champs: Record<string, Ecrit> = {};
      for (const k of Object.keys(o)) { const w = (o as Record<string, unknown>)[k]; if (typeof w !== 'function') champs[k] = ecrire(w); }
      objets[id] = { t: 'O', v: champs };
    }
    return { r: id };
  };
  const racine: Record<string, Ecrit> = {};
  for (const k of CLES) racine[k] = ecrire(m[k]);
  racine.lieux = ecrire(m.societe.placeur.lieux);
  // Ce qui change sur l'île elle-même : le stade des maisons (les chantiers).
  racine.stades = ecrire(m.terrain.batiments.map((b) => b.stade ?? null));
  return JSON.stringify({ version: VERSION_SAUVEGARDE, racine, objets });
}

/** Un monde à partir d'une sauvegarde : on reconstruit l'île, puis on y remet tout ce qui vivait. */
export function charger(texte: string): Monde {
  const d = JSON.parse(texte) as { version: number; racine: Record<string, Ecrit>; objets: { t: string; v: unknown }[] };
  if (d.version === 11) { convertirLesGrades(d.objets); d.version = 12; }
  // (La version 12, avant les nobles, 24/12 : la cour d'alors le devient, comme au départ.)
  const sansNobles = d.version === 12;
  if (sansNobles) d.version = 13;
  if (d.version !== VERSION_SAUVEGARDE) throw new Error(`sauvegarde d'une autre version (${d.version})`);
  const m = creerMonde();
  const parId = [...externes(m).keys()];
  const TYPES: Record<string, new (v: number[]) => unknown> = { Uint8Array, Int8Array, Uint16Array, Int16Array, Uint32Array, Int32Array, Float32Array, Float64Array, Uint8ClampedArray };
  const faits: unknown[] = d.objets.map((o) => (o.t === 'T' ? new TYPES[(o as unknown as { k: string }).k](o.v as number[]) : o.t === 'M' ? new Map() : o.t === 'S' ? new Set() : o.t === 'A' ? [] : {}));
  const lire = (e: Ecrit): unknown => {
    if (e === null || typeof e !== 'object') return e;
    if ('r' in e) return faits[e.r];
    if ('x' in e) return parId[e.x];
    if ('n' in e) return Number(e.n);
    return undefined;
  };
  d.objets.forEach((o, i) => {
    const f = faits[i];
    if (o.t === 'M') for (const [k, w] of o.v as [Ecrit, Ecrit][]) (f as Map<unknown, unknown>).set(lire(k), lire(w));
    else if (o.t === 'S') for (const w of o.v as Ecrit[]) (f as Set<unknown>).add(lire(w));
    else if (o.t === 'A') (f as unknown[]).push(...(o.v as Ecrit[]).map(lire));
    else if (o.t === 'O') for (const [k, w] of Object.entries(o.v as Record<string, Ecrit>)) (f as Record<string, unknown>)[k] = lire(w);
  });
  const placeur = m.societe.placeur;
  for (const k of CLES) (m as unknown as Record<string, unknown>)[k] = lire(d.racine[k]);
  // Ce qui ne s'écrit pas : le placeur (il ne dépend que de l'île), ses lieux de travail (repris), le hasard, les branchements.
  m.societe.placeur = placeur;
  placeur.lieux.clear();
  for (const [k, l] of lire(d.racine.lieux) as Map<string, never>) placeur.lieux.set(k, l);
  m.societe.hasard = faireHasard(m.societe.etatHasard);
  (lire(d.racine.stades) as (number | null)[]).forEach((st, i) => { if (st !== null && m.terrain.batiments[i]) m.terrain.batiments[i].stade = st; });
  m.societe.joueur = m.joueur;
  brancher(m.societe, m.economie);
  // L'étal d'un marchand : sa caisse est sa bourse.
  for (const b of m.economie.boutiques as Boutique[]) if (b.etalDuJoueur) brancherEtalDuJoueur(b, m.joueur);
  for (const b of m.economie.boutiques as Boutique[]) if (b.proprio) { const h = b.proprio; Object.defineProperty(b, 'caisse', { get: () => h.fiche.bourse, set: (v: number) => { h.fiche.bourse = v; }, enumerable: true }); }
  brancherLesTresors(m.economie);
  if (sansNobles) for (const f of [...m.habitants.filter((h) => estDeLaCour(h.p) || h.p.role === 'intendant').map((h) => h.fiche), ...(m.joueur.place && estDeLaCour(m.joueur.place.place) ? [m.joueur.fiche] : [])]) ajouterTrait(f.traits, 'noble');
  return m;
}
