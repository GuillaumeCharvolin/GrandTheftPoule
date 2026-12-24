// Le placeur (sorti d'habitants.ts au ménage, déc. 2026) : où chacun dort, travaille, passe la soirée — son lit selon sa maison, son
// travail selon son métier et ce que la carte offre (un poste dans une boutique, une porte, une tour de guet, un champ, ce que le sol offre).

import { estGarde, estDeLaCour, estBandit, estRoi } from './capacites';
import { caserneDe, regionDu, ROYAUMES_DE_LA_CARTE, siegeDe, taverneDe } from './lieux';

import { trouverChemin, pointPraticable, praticable as estPraticable, type Navigation } from './chemins';
import { PNJ, type Pnj } from './donnees';
import { boite, hash, inPoly, type Pt } from './geo';
import { OBJETS, type IdObjet } from './objets';
import { couchette, estUneCaserne, horsDeLaCellule } from './caserne';
import { REGLAGES } from './reglages';

import { recolteDuSol, type BatimentPose, type Terrain } from './terrain';

import { type Lit } from './fiche';

import type { LieuDeTravail, Travail } from './habitants';

const BOUTIQUES = new Set(['taverne', 'auberge', 'atelier', 'forge', 'herboristerie', 'tissage', 'moulin', 'halle', 'capitainerie', 'caserne']);
/** La forêt du nord, près du port : la tournée de l'herboriste (le long du chemin 3). */

const centre = (f: Pt[]): Pt => { const b = boite(f); return [(b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2]; };

/** Les postes d'un garde, tels que pnj.json les écrit (« porte ou ronde », « quai ou ronde », « caserne »…) : une liste de mots. */
const postesDe = (q: Pnj): Set<string> => new Set((q.travail ?? '').split(' ou ').map((x) => x.trim()).filter(Boolean));

/** Ce qui sait placer quelqu'un dans le monde : son lit, son travail, sa soirée (on peut changer de maison, de place). */
export interface Placeur {
  t: Terrain; nv: Navigation;
  lit(maisonRef: string, cle: string, rang: number): { couchage: Pt; chezSoi: string; sorte: Lit } | null;
  travail(p: Pnj, couchage: Pt): Travail | null;
  soiree(p: Pnj, couchage: Pt, chezSoi: string): { point: Pt; nom: string };
  taverne(royaume: string): BatimentPose | undefined;
  praticable(p: Pt, r?: number): Pt;
  /** Les lieux de travail partagés (qui tient quel poste) : c'est un état, que la sauvegarde garde. */
  lieux: Map<string, LieuDeTravail>;
}

export function creerPlaceur(t: Terrain, nv: Navigation): Placeur {
  const praticable = (p: Pt, r = 2): Pt => pointPraticable(nv, p[0], p[1], r) ?? p;
  const bat = (ref: string | null | undefined): BatimentPose | undefined => (ref ? t.batiments.find((b) => b.ref === ref) : undefined);
  /** Un endroit dans un bâtiment (différent pour chacun, mais toujours le même pour une personne). */
  const dedans = (b: BatimentPose, cle: string): Pt => {
    const h1 = hash(cle.length * 7.3, cle.charCodeAt(0) + cle.charCodeAt(cle.length - 1) * 3.1), h2 = hash(h1 * 91.7, cle.length);
    return praticable(horsDeLaCellule(b, [b.x + (h1 - 0.5) * (b.w - 0.25), b.y + (h2 - 0.5) * (b.h - 0.25)]));
  };
  const dansForme = (f: Pt[], cle: string): Pt => {
    const b = boite(f);
    for (let k = 0; k < 30; k++) {
      const p: Pt = [b.x0 + hash(k * 3.7, cle.length + k) * (b.x1 - b.x0), b.y0 + hash(cle.charCodeAt(0) + k, k * 1.3) * (b.y1 - b.y0)];
      if (inPoly(p, f) && estPraticable(nv, p[0], p[1])) return p;
    }
    return praticable(centre(f));
  };
  const litDans = (b: BatimentPose, rang: number): Pt => {
    const e = t.tuile * 1.5;
    return praticable([b.x - b.w / 2 + e + (0.19 + 0.18 * (rang % 4)) * (b.w - 2 * e), b.y - b.h / 2 + e + (rang >= 4 ? 0.7 : 0.4) * (b.h - 2 * e)]);
  };
  const tavernes: Record<string, BatimentPose | undefined> = Object.fromEntries([...ROYAUMES_DE_LA_CARTE, 'hors'].map((r) => [r, bat(taverneDe(r))]));
  /** La tournée des herboristes : les coins d'herbes de la carte, hors des camps (avant : quatre points écrits dans le code). */
  // (Un coin d'herbes qui a son travail — celui des bandits de la forêt — est à eux ; les herboristes vont aux autres : après les tests, déc. 2026.)
  const tourneeHerboriste = (): Pt[] => t.decors.filter((d) => d.type === 'herbes' && !d.carte.startsWith('camp_') && !d.travail).map((d) => praticable([d.x, d.y]));
  const places: Record<string, Pt | undefined> = {};
  for (const pa of t.parcelles.filter((p) => p.sorte === 'place')) places[pa.carte] ??= praticable(centre(pa.forme));
  const etal = (carte: string): Pt | undefined => {
    const d = t.decors.find((d) => d.type === 'etal' && d.carte === carte);
    return d ? praticable([d.x, d.y + 0.35]) : undefined;
  };
  const portesDe = (carte: string): Pt[] => {
    const ps = t.portes.filter((p) => p.carte === carte).map((p) => praticable([p.x, p.y]));
    const tours = t.batiments.filter((b) => b.type === 'tour' && b.carte === carte).map((b) => praticable(b.porte, 1));
    return [...ps, ...tours];
  };
  /** Les lieux partagés : un comptoir juste derrière la porte, des établis au fond (un de plus que de collègues au départ). */
  const lieux = new Map<string, LieuDeTravail>();
  const lieuDe = (b: BatimentPose): LieuDeTravail => {
    const deja = lieux.get(b.nom);
    if (deja) return deja;
    const dx = b.x - b.porte[0], dy = b.y - b.porte[1], d = Math.hypot(dx, dy) || 1, ux = dx / d, uy = dy / d;
    const profond = b.cote === 'n' || b.cote === 's' ? b.h / 2 : b.w / 2, large = b.cote === 'n' || b.cote === 's' ? b.w / 2 : b.h / 2;
    const marge = REGLAGES.journee.comptoir;
    const postes: Pt[] = [praticable([b.porte[0] + ux * marge, b.porte[1] + uy * marge])];
    for (const k of [-0.5, 0.5, -0.15, 0.15, -0.8, 0.8]) postes.push(praticable(horsDeLaCellule(b, [b.x + ux * profond * 0.45 - uy * large * k, b.y + uy * profond * 0.45 + ux * large * k])));
    const l = { nom: b.nom, postes, tenus: postes.map(() => null), porte: b.porte };
    lieux.set(b.nom, l);
    return l;
  };
  /** Le rang de chacun parmi ceux qui ont le même travail (pour se répartir les postes) : toujours le même pour une personne. */
  const rangDe = (cle: string, id: string) => Math.floor(hash(id.length * 1.7 + cle.length, id.charCodeAt(1) * 2.3 + id.charCodeAt(id.length - 1)) * 1000);

  /** Autour d'un point de travail partagé, chacun sa place (toujours la même pour une personne) : après les tests de la V2, les bandits
   *  du lac travaillaient tous exactement au même point. */
  //  Une place qu'on peut atteindre depuis son lit (après l'audit de déc. 2026 : un nouveau bandit du lac tombait sur une poche
  //  isolée au milieu du lac, sans chemin) : sinon, on tourne autour du point jusqu'à en trouver une.
  const autour = (q: Pt, id: string, r: number, depuis?: Pt): Pt => {
    let k = 7; for (let i = 0; i < id.length; i++) k = (k * 31 + id.charCodeAt(i)) % 100003;
    const d = r * (0.35 + ((k >> 3) % 100) / 154);
    let premier: Pt | null = null;
    for (let i = 0; i < 12; i++) {
      const a = ((k % 360) + i * 30) * (Math.PI / 180), p = praticable([q[0] + Math.cos(a) * d, q[1] + Math.sin(a) * d], 3);
      premier ??= p;
      if (!depuis || trouverChemin(nv, depuis, p)) return p;
    }
    return premier!;
  };

  return {
    t, nv, praticable, lieux,
    taverne: (r) => tavernes[r],
    lit(maisonRef, cle, rang) {
      const maison = bat(maisonRef);
      if (maison) return { couchage: maison.type === 'maison' ? litDans(maison, rang) : estUneCaserne(maison) ? praticable(couchette(maison, rang)) : dedans(maison, cle), chezSoi: maison.nom, sorte: maison.type === 'taverne' || maison.type === 'auberge' ? 'taverne' : 'maison' };
      // Un camp de bandits (les nouveaux venus dorment près du feu).
      if (maisonRef.startsWith('camp_')) {
        const d0 = t.decors.find((d) => d.dort?.includes(cle));
        const feu = t.decors.find((d) => d.type === 'feu' && d.carte === maisonRef);
        if (!d0 && feu) return { couchage: praticable([feu.x + (hash(cle.length, rang) - 0.5) * 1.6, feu.y + 0.6 + hash(rang, cle.length) * 0.8], 3), chezSoi: 'le camp', sorte: 'terre' };
      }
      const d = t.decors.find((d) => d.dort?.includes(cle));
      const bt = t.bateaux.find((b) => b.dort?.includes(cle));
      if (d) return { couchage: praticable([d.x, d.y + d.h / 2 + 0.1]), chezSoi: d.nom, sorte: 'abri' };
      if (bt) return { couchage: praticable([bt.x, bt.y], 3), chezSoi: bt.nom, sorte: 'abri' };
      return null;
    },
    travail(p, couchage) {
      const carte = regionDu(p.royaume);
      let travail: Travail | null = null;
      const w = p.travail ?? '';
      const siege = bat(siegeDe(p.royaume));
      if (estDeLaCour(p) || w === 'intendance') {
        if (siege) travail = { nom: siege.nom, facon: 'sieger', points: [estRoi(p) ? praticable([siege.x, siege.y - siege.h * 0.2]) : dedans(siege, p.id + 'cour')] };
      } else if (estGarde(p)) {
        const portes = portesDe(carte), r = rangDe(`${p.royaume}:${w}`, p.id);
        const caserne = bat(caserneDe(p.royaume));
        const ronde = [places[carte], ...portes, tavernes[p.royaume]?.porte, siege?.porte].filter((q): q is Pt => !!q);
        // Le guet (décidé, déc. 2026 : des gardes en hauteur, presque toujours un à chaque tour, même la nuit) : les tours de son royaume
        // prennent deux gardes chacune (un de jour, un de nuit), tirés parmi les gardes de ronde et de porte ; une part des autres
        // fait le quart de nuit en ville.
        const tours: Pt[] = [...t.batiments.filter((b) => b.type === 'tour' && b.carte === carte).map((b): Pt => [b.x, b.y]),
          ...t.decors.filter((d) => d.type === 'guet' && d.carte === carte).map((d): Pt => [d.x, d.y])];
        const seul = (P: Set<string>, poste: string) => P.size === 1 && P.has(poste);
        const estDeGarde = (q: Pnj) => { const P = postesDe(q); return q.role === 'garde' && !P.has('caserne') && !P.has('capitainerie') && !seul(P, 'quai'); };
        const P = postesDe(p);
        const deGarde = estDeGarde(p);
        // Les gardes du départ, dans l'ordre : tour 1 de jour, tour 2 de jour…, puis tour 1 de nuit… ; un nouveau venu, au hasard.
        const rang = (q: Pnj) => rangDe(`${q.royaume}:${q.travail}`, q.id);
        const ordre = PNJ.filter((q) => q.royaume === p.royaume && estDeGarde(q)).sort((a, b) => rang(a) - rang(b) || (a.id < b.id ? -1 : 1));
        const i = ordre.findIndex((q) => q.id === p.id), nGardes = Math.max(1, ordre.length);
        const u = (r % 1000) / 1000, part = Math.min(0.9, (2 * tours.length) / nGardes);
        const k = i >= 0 ? i : Math.floor((u / part) * tours.length * 2);
        const tour = tours.length && deGarde && (i >= 0 ? i < Math.min(2 * tours.length, Math.ceil(nGardes * 0.9)) : u < part) ? tours[k % tours.length] : null;
        const nomTour = tour && ([...t.batiments, ...t.decors].find((b) => b.x === tour[0] && b.y === tour[1])?.nom ?? 'la tour');
        if (tour) travail = { nom: `le guet (${nomTour})`, facon: 'lieu', points: [praticable(tour, 0.5)], ...(k >= tours.length ? { quart: 'nuit' as const } : {}) };
        else if ((P.has('caserne') || P.has('capitainerie')) && caserne) travail = { nom: caserne.nom, facon: 'lieu', points: [dedans(caserne, p.id)] };
        else if (seul(P, 'quai')) travail = { nom: 'le quai', facon: 'lieu', points: [etal(carte) ?? ronde[0]] };
        else if (P.has('ronde') && (r % 2 === 1 || !portes.length || seul(P, 'ronde'))) travail = { nom: 'la ronde', facon: 'tournee', points: rotation(ronde, r) };
        else if (portes.length) travail = { nom: 'une porte', facon: 'lieu', points: [portes[r % portes.length]] };
        else if (ronde.length) travail = { nom: 'la ronde', facon: 'tournee', points: rotation(ronde, r) };
        // Le quart de nuit en ville : un garde de ronde ou de porte sur trois.
        if (travail && !travail.quart && deGarde && (P.has('ronde') || P.has('porte')) && Math.floor(r / 7) % 3 === 0) travail.quart = 'nuit';
      } else if (p.role === 'marchand') {
        if (w === 'les chemins') {
          // La tournée : par les chemins des montagnes et des forêts, là où guettent les bandes (le danger de la route, décidé).
          const tour = [...ROYAUMES_DE_LA_CARTE, 'comptoir'].map((r) => places[r]).filter((q): q is Pt => !!q);
          travail = { nom: 'le commerce', facon: 'tournee', points: rotation(tour, rangDe('marchand', p.id)) };
        } else {
          const e = etal(carte);
          if (e) travail = { nom: w, facon: 'boutique', points: [e] };
        }
      } else if (w) {
        const b = bat(w);
        const d = t.decors.find((d) => d.ref === w || d.travail === w || false);
        const bt = t.bateaux.find((x) => x.ref === w);
        const rp = t.reperes.find((x) => x.travail === w);
        const pa = t.parcelles.find((x) => (x.nom === w || (w === 'carrière' && x.sorte === 'carriere')) && (x.carte === carte || w === 'carrière'));
        if (b && p.role === 'herboriste') travail = { nom: b.nom, facon: 'boutique', points: [dedans(b, p.id)], lieu: lieuDe(b), tourneeDuMatin: tourneeHerboriste() };
        else if (b && BOUTIQUES.has(b.type)) travail = { nom: b.nom, facon: 'boutique', points: [dedans(b, p.id)], lieu: lieuDe(b) };
        else if (b) travail = { nom: b.nom, facon: 'lieu', points: [dedans(b, p.id)] };
        else if (d?.forme) travail = { nom: d.nom, facon: 'lieu', points: [dansForme(d.forme, p.id)] };
        else if (d) travail = { nom: d.nom, facon: 'lieu', points: [autour([d.x, d.y + 0.4], p.id, 0.7, couchage)] };
        else if (bt) travail = { nom: bt.nom, facon: 'lieu', points: [autour([bt.x, bt.y], p.id, 0.5, couchage)] };
        else if (rp) travail = { nom: rp.nom, facon: 'lieu', points: [autour([rp.x, rp.y], p.id, 1.6, couchage)] };
        else if (pa) travail = { nom: pa.nom, facon: 'lieu', points: [dansForme(pa.forme, p.id)] };
      }
      // Le journalier sans place récolte à la main (décidé) : du bois, dans le bois le plus proche de chez lui.
      if (p.role === 'journalier' && !travail) travail = travailDeJournalier(t, nv, couchage);
      return travail;
    },
    soiree(p, couchage, chezSoi) {
      // Une préférence fixe, la même chaque soir (provisoire).
      const tav = tavernes[p.royaume];
      if (estBandit(p)) {
        const feu = t.decors.find((d) => d.type === 'feu' && d.carte === p.maison);
        if (feu) return { point: praticable([feu.x, feu.y + 0.3]), nom: 'le feu du camp' };
      } else if (tav && (p.role === 'tavernier' || (p.role === 'journalier' && p.maison === tav.ref) || (!estDeLaCour(p) && hash(p.id.length * 1.7, p.prenom.length * 3.3 + p.id.charCodeAt(2)) < 0.45))) {
        return { point: dedans(tav, p.id + 'soir'), nom: tav.nom };
      }
      return { point: couchage, nom: chezSoi };
    },
  };
}

/** Le journalier sans place récolte à la main ce que le sol offre (la même table que le joueur : `RECOLTE_DU_SOL`, ce qui est à qui veut),
 *  **au plus près de chez lui, à pied** (décidé après les tests, déc. 2026 : les montagnes n'ont pas de bois ; la montagne peut cacher
 *  un endroit tout proche à vol d'oiseau) : parmi les endroits les plus proches, en des lieux différents, celui où l'on marche le moins. */
export function travailDeJournalier(t: Terrain, nv: Navigation, pres: Pt): Travail | null {
  const ici = endroitsALaMain(t, nv).map((e) => ({ ...e, d: Math.hypot(e.p[0] - pres[0], e.p[1] - pres[1]) })).sort((u, v) => u.d - v.d);
  const candidats: typeof ici = [];
  for (const e of ici) {
    if (candidats.some((q) => Math.hypot(q.p[0] - e.p[0], q.p[1] - e.p[1]) < 4)) continue;
    candidats.push(e);
    if (candidats.length >= 6) break;
  }
  let best: (typeof ici)[number] | null = null, d = Infinity;
  for (const c of candidats) {
    const ch = trouverChemin(nv, pres, c.p);
    const l = ch ? ch.reduce((s, q, i) => s + (i ? Math.hypot(q[0] - ch[i - 1][0], q[1] - ch[i - 1][1]) : 0), 0) : Infinity;
    if (l < d) { d = l; best = c; }
  }
  best ??= candidats[0] ?? null;
  // (Une copie du point : la liste des endroits est partagée par toute l'île ; la sauvegarde ne doit pas y voir un lien entre deux journaliers.)
  return best ? { nom: `${OBJETS[best.quoi].nom}, à la main`, facon: 'lieu', points: [[best.p[0], best.p[1]]], recolte: best.quoi } : null;
}

/** Les endroits où l'on récolte à la main ce qui est à qui veut (où l'on peut se tenir), une fois pour toutes. */
const A_LA_MAIN = new WeakMap<Navigation, { p: Pt; quoi: IdObjet }[]>();
export function endroitsALaMain(t: Terrain, nv: Navigation): { p: Pt; quoi: IdObjet }[] {
  let l = A_LA_MAIN.get(nv);
  if (l) return l;
  l = [];
  for (let j = 0; j < t.n; j += 2) for (let i = 0; i < t.n; i += 2) {
    const x = t.x0 + (i + 0.5) * t.tuile, y = t.y0 + (j + 0.5) * t.tuile, quoi = recolteDuSol(t, x, y, true);
    if (quoi && estPraticable(nv, x, y)) l.push({ p: [x, y], quoi });
  }
  A_LA_MAIN.set(nv, l);
  return l;
}

export function rotation<T>(l: T[], r: number): T[] { if (!l.length) return l; const k = r % l.length; return [...l.slice(k), ...l.slice(0, k)]; }
