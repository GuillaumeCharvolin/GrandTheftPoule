// Les relations : un avis de chacun sur chacun, à la RimWorld (décidé).
// On ne connaît que ceux qu'on côtoie. L'avis = l'avis de départ (les traits, la famille) + des souvenirs (décidé, 21/12) : chacun a sa
// raison, sa valeur, et s'efface en quelques jours ; une même sorte ne dépasse pas son plafond (on ne devient pas ami en bavardant cent
// fois). Les actes (frapper, voler, tuer, défendre) laissent un souvenir à la victime, aux témoins, et à son cercle (son conjoint et ses
// proches) quand il l'apprend : de la bouche de la victime ou d'un témoin (assommés, ils ne disent rien). La même règle pour tous,
// joueur compris.
import { metierDe } from './capacites';
import { REGLAGES } from './reglages';
import { a, CARACTERES } from './traits';

const R = REGLAGES.relations;
export type SorteDeSouvenir = keyof typeof R.souvenirs;
export type Acte = keyof typeof R.actes;

/** Un souvenir : sa raison (une phrase), sa valeur, le jour où il a été ravivé pour la dernière fois (il s'efface depuis). */
export interface Souvenir { cle: string; sorte: SorteDeSouvenir; texte: string; valeur: number; depuis: number }
interface Lien {
  /** L'avis, de -100 (ennemi) à 100 (proche) : l'avis de départ + les souvenirs (recalculé à chaque souvenir, et chaque jour). */
  avis: number;
  /** L'avis de départ, que donnent les traits et la famille. */
  base: number;
  /** Ce qui fait l'avis de départ, en une phrase. */
  raisonDeBase: string;
  souvenirs: Souvenir[];
}
/** Une chose qui s'est passée et que le cercle de la victime ne sait pas encore : ceux qui l'ont vue la diront. */
export interface Nouvelle { acte: Acte; auteur: Personne; victime: Personne; victimeLeSait: boolean; porteurs: string[]; jusqua: number }
/** Qui pense quoi de qui : liens.get(a).get(b) = ce que a pense de b. */
export interface Relations {
  liens: Map<string, Map<string, Lien>>;
  /** Les actes qui changent l'avis de quelqu'un sur le joueur (l'écran montre des cœurs, ou un cœur brisé). */
  surLeJoueur: { id: string; delta: number }[];
  /** Aujourd'hui (en jours, avec la fraction) : les souvenirs s'effacent depuis leur jour. */
  jour: number;
  nouvelles: Nouvelle[];
  /** Le dernier acte de chacun envers chacun (« acte|auteur|victime » → jour) : les coups d'un même combat ne font qu'une histoire. */
  derniers: Record<string, number>;
}
/** Ce qu'il faut savoir de quelqu'un pour le juger (un habitant, ou le joueur). */
export interface Personne { id: string; traits: string[]; famille?: string[]; role?: string; conjoint?: string | null; nom?: string; f?: boolean }

export const nouvellesRelations = (): Relations => ({ liens: new Map(), surLeJoueur: [], jour: 0, nouvelles: [], derniers: {} });

export const lien = (r: Relations, de: string, sur: string): Lien | undefined => r.liens.get(de)?.get(sur);
export const avisDe = (r: Relations, de: string, sur: string): number => lien(r, de, sur)?.avis ?? 0;

/** L'avis de départ (décidé : ce qui se ressemble s'assemble, les contraires se repoussent ; sociable apprécie un peu tout le monde). */
export function affinite(x: Personne, y: Personne): { base: number; pourquoi: string } {
  let base = 0;
  const raisons: string[] = [];
  for (const [p, q] of CARACTERES) {
    if ((a(x.traits, p) && a(y.traits, p)) || (a(x.traits, q) && a(y.traits, q))) { base += R.semblables; raisons.push(`tous deux ${a(x.traits, p) ? p : q}`); }
    if ((a(x.traits, p) && a(y.traits, q)) || (a(x.traits, q) && a(y.traits, p))) { base -= R.contraires; raisons.push(`l'un ${a(x.traits, p) ? p : q}, l'autre ${a(x.traits, p) ? q : p}`); }
  }
  const metier = x.traits.find((t) => t.startsWith('habile:') && y.traits.includes(t));
  if (metier) { base += R.memeMetier; raisons.push(`deux ${metier.replace(':', ' ')}s`); }
  if (a(x.traits, 'sociable')) base += R.sociable;
  // Ce qu'on a été, ce qu'on fait (décidé, 24/12) : la garde aime les siens et se méfie des bandits et des voleurs ; les bandits, l'inverse.
  const roleDeX = metierDe(x.role ?? ''), garde = roleDeX === 'garde', bandit = roleDeX === 'bandit';
  if (a(y.traits, 'a été garde') && (garde || bandit)) { base += garde ? R.ancienBandit : -R.ancienBandit; raisons.push('un ancien garde'); }
  if (a(y.traits, 'voleur')) { if (bandit) base += R.ancienBandit; else if (garde || a(x.traits, 'honnête')) { base -= R.ancienBandit; raisons.push('un voleur'); } }
  if (a(y.traits, 'a été bandit')) { if (garde) { base -= R.ancienBandit; raisons.push('un ancien bandit'); } if (bandit) base += R.ancienBandit; }
  if (x.famille?.includes(y.id) || y.famille?.includes(x.id)) { base += R.famille; raisons.push('la famille'); }
  return { base, pourquoi: raisons[0] ?? 'ils se côtoient' };
}

/** Ce que vaut encore un souvenir aujourd'hui (il s'efface en ligne droite, en `jours` jours). */
export const valeurDe = (s: Souvenir, jour: number): number => s.valeur * Math.max(0, 1 - (jour - s.depuis) / R.souvenirs[s.sorte].jours);

/** L'avis : l'avis de départ et ce qui reste des souvenirs (on oublie ceux qui sont effacés). */
function recalculer(l: Lien, jour: number): void {
  let somme = 0;
  l.souvenirs = l.souvenirs.filter((s) => { const v = valeurDe(s, jour); somme += v; return Math.abs(v) >= 0.05; });
  l.avis = borne(l.base + somme);
}

/** Faire connaissance (si ce n'est déjà fait) : l'avis part de l'affinité (+ `bonus` : on se côtoie déjà, au départ). */
export function connaitre(r: Relations, x: Personne, y: Personne, bonus = 0): Lien {
  let m = r.liens.get(x.id);
  if (!m) { m = new Map(); r.liens.set(x.id, m); }
  let l = m.get(y.id);
  if (!l) {
    const af = affinite(x, y);
    l = { avis: af.base, base: af.base, raisonDeBase: af.pourquoi, souvenirs: [] };
    m.set(y.id, l);
    if (bonus) seSouvenir(r, x, y, 'cotoyer', bonus, 'vous vous côtoyez');
  }
  return l;
}

/** Un souvenir de plus (ou ravivé : une même sorte, pour une même raison de fond, s'ajoute, jusqu'à son plafond). `cle` distingue ce
 *  qu'on a subi soi-même de ce qu'on a vu ou appris (frappé, ou un proche frappé). */
export function seSouvenir(r: Relations, de: Personne, sur: Personne, sorte: SorteDeSouvenir, delta: number, texte: string, cle: string = sorte): void {
  if (!delta || de.id === sur.id) return;
  const l = connaitre(r, de, sur), P = R.souvenirs[sorte].plafond;
  let s = l.souvenirs.find((x) => x.cle === cle);
  if (!s) { s = { cle, sorte, texte, valeur: 0, depuis: r.jour }; l.souvenirs.push(s); }
  s.valeur = Math.max(-P, Math.min(P, valeurDe(s, r.jour) + delta));
  s.depuis = r.jour; s.texte = texte;
  recalculer(l, r.jour);
}

/** Un acte change l'avis d'un coup (décidé) : `de` pense différemment de `sur`, pour une raison (et ça se voit : des cœurs). */
export function acte(r: Relations, de: Personne, sur: Personne, delta: number, pourquoi: string, sorte: SorteDeSouvenir = 'acte', cle?: string): void {
  seSouvenir(r, de, sur, sorte, delta, pourquoi, cle);
  if (sur.id === 'joueur' && delta && r.surLeJoueur.length < 20) r.surLeJoueur.push({ id: de.id, delta });
}

/** Une heure passée ensemble : l'avis va lentement dans le sens de l'affinité (deux contraires finissent par s'éviter). */
export function passerUneHeure(r: Relations, x: Personne, y: Personne): void {
  for (const [de, sur] of [[x, y], [y, x]] as const) {
    const l = connaitre(r, de, sur);
    const vitesse = a(de.traits, 'sociable') ? R.vitesseSociable : a(de.traits, 'solitaire') ? R.vitesseSolitaire : 1;
    seSouvenir(r, de, sur, 'cotoyer', R.parHeure * vitesse * (l.base >= 0 ? 1 : -R.contrairesSEloignent), l.base >= 0 ? 'vous vous côtoyez' : 'vous vous côtoyez, et ça ne passe pas');
  }
}

/** Chaque jour, les souvenirs s'effacent un peu (l'avis revient vers l'avis de départ), et l'avis de départ se refait sur ce que l'on est
 *  devenu (un nouveau trait, un nouveau métier : 24/12). */
export function effacer(r: Relations, gens: Map<string, Personne>): void {
  for (const [de, m] of r.liens) for (const [sur, l] of m) {
    const x = gens.get(de), y = gens.get(sur);
    if (x && y) { const af = affinite(x, y); l.base = af.base; l.raisonDeBase = af.pourquoi; }
  }
  for (const m of r.liens.values()) for (const l of m.values()) recalculer(l, r.jour);
  for (const [k, j] of Object.entries(r.derniers)) if (r.jour - j > 1) delete r.derniers[k];
}

/** Ce qui fait l'avis de quelqu'un sur quelqu'un, du plus fort au plus faible (le carnet ; ce qu'il dit). */
export function souvenirsDe(r: Relations, de: string, sur: string): { texte: string; valeur: number; depuis: number }[] {
  const l = lien(r, de, sur);
  if (!l) return [];
  return l.souvenirs.map((s) => ({ texte: s.texte, valeur: valeurDe(s, r.jour), depuis: s.depuis })).filter((s) => Math.abs(s.valeur) >= 0.5)
    .sort((x, y) => Math.abs(y.valeur) - Math.abs(x.valeur));
}
/** La raison principale d'un avis, en une phrase (le plus fort souvenir, ou ce qui fait l'avis de départ). */
export function pourquoiDe(r: Relations, de: string, sur: string): string {
  const l = lien(r, de, sur);
  if (!l) return '';
  const s = souvenirsDe(r, de, sur)[0];
  return s && Math.abs(s.valeur) >= Math.abs(l.base) ? s.texte : l.raisonDeBase;
}

/** Proches l'un de l'autre (les deux le pensent : un lien vert foncé du carnet). */
export const proches = (r: Relations, x: string, y: string): boolean => avisDe(r, x, y) >= R.paliers.proche && avisDe(r, y, x) >= R.paliers.proche;
/** Le cercle de quelqu'un (décidé, 21/12 : « logique et évident pour le joueur ») : son conjoint et ses proches (les deux le pensent),
 *  ses liens roses et vert foncé dans le carnet. */
export const cercleDe = (r: Relations, id: string, gens: Personne[]): Personne[] => gens.filter((x) => x.id !== id && (x.conjoint === id || proches(r, x.id, id)));

// ─── Les actes ───
const VERBES: Record<Acte, [string, string]> = { frappe: ['frapper', 'frappé'], vol: ['voler', 'volé'], meurtre: ['tuer', 'tué'], defendu: ['défendre', 'défendu'] };
const nomDe = (p: Personne) => p.nom ?? (p.id === 'joueur' ? 'le naufragé' : p.id);
const e = (p: Personne) => (p.f ? 'e' : '');
/** Comment `qui` est lié à la victime, en mots (« son mari », « une de ses proches »). */
const lienAvec = (qui: Personne, v: Personne) => (qui.conjoint === v.id ? (v.f ? 'sa femme' : 'son mari') : v.f ? 'une de ses proches' : 'un de ses proches');
/** Ce qu'on retient d'un acte, selon qu'on l'a subi, appris (le cercle) ou vu (un témoin). « Tu » quand c'est le joueur. */
function texteDe(x: Acte, role: 'victime' | 'cercle' | 'temoin', auteur: Personne, v: Personne, qui: Personne): string {
  const tu = auteur.id === 'joueur', [inf, pp] = VERBES[x], il = qui.f ? 'elle' : 'il';
  if (role === 'victime') return tu ? `tu l’as ${pp}${e(v)}` : `${nomDe(auteur)} l’a ${pp}${e(v)}`;
  if (role === 'cercle') return `${tu ? 'tu as' : `${nomDe(auteur)} a`} ${pp} ${nomDe(v)}, ${lienAvec(qui, v)}`;
  return tu ? `${il} t’a vu ${inf} ${nomDe(v)}` : `${il} a vu ${nomDe(auteur)} ${inf} ${nomDe(v)}`;
}

/** Est-ce un nouvel acte (pas un coup de plus dans le même combat : moins d'une heure après le précédent) ? On le note. */
export function nouvelActe(r: Relations, acte: Acte, auteur: string, victime: string): boolean {
  const k = `${acte}|${auteur}|${victime}`, d = r.derniers[k];
  r.derniers[k] = r.jour;
  return d === undefined || r.jour - d > 1 / 24;
}

/** Ce qu'un acte laisse : à la victime (si elle l'a vu), aux témoins ; son cercle l'apprendra de leur bouche (tout de suite si l'un des
 *  témoins en est). Une seule nouvelle par auteur, victime et acte (les coups d'un même combat ne font qu'une histoire). */
export function faireSavoir(r: Relations, acte: Acte, auteur: Personne, victime: Personne, victimeLeSait: boolean, temoins: Personne[], gens: Personne[]): void {
  const A = R.actes[acte];
  if (victimeLeSait) acte_(r, victime, auteur, acte, A.victime, texteDe(acte, 'victime', auteur, victime, victime), 'victime');
  const cercle = cercleDe(r, victime.id, gens).filter((x) => x.id !== auteur.id);
  const vus = temoins.filter((t) => t.id !== auteur.id && t.id !== victime.id);
  for (const t of vus) if (!cercle.some((c) => c.id === t.id)) acte_(r, t, auteur, acte, A.temoin, texteDe(acte, 'temoin', auteur, victime, t), 'temoin');
  const porteurs = [...(victimeLeSait ? [victime.id] : []), ...vus.map((t) => t.id)];
  if (!porteurs.length) return;
  const n: Nouvelle = { acte, auteur, victime, victimeLeSait, porteurs, jusqua: r.jour + R.nouvelleJours };
  // L'un des témoins est du cercle : le cercle le sait tout de suite (le compromis décidé : un groupe sait ce que sait l'un des siens).
  if (vus.some((t) => cercle.some((c) => c.id === t.id))) { apprendre(r, n, gens); return; }
  const deja = r.nouvelles.find((x) => x.acte === acte && x.auteur.id === auteur.id && x.victime.id === victime.id);
  if (deja) { deja.porteurs = [...new Set([...deja.porteurs, ...porteurs])]; deja.jusqua = n.jusqua; deja.victimeLeSait ||= victimeLeSait; }
  else r.nouvelles.push(n);
}

/** Le cercle apprend (et la victime, si elle ne l'avait pas vu). */
function apprendre(r: Relations, n: Nouvelle, gens: Personne[]): void {
  const A = R.actes[n.acte];
  if (!n.victimeLeSait && n.acte !== 'meurtre') acte_(r, n.victime, n.auteur, n.acte, A.victime, texteDe(n.acte, 'victime', n.auteur, n.victime, n.victime), 'victime');
  for (const c of cercleDe(r, n.victime.id, gens)) if (c.id !== n.auteur.id) acte_(r, c, n.auteur, n.acte, A.cercle, texteDe(n.acte, 'cercle', n.auteur, n.victime, c), 'cercle');
}

/** À chaque pas : qui porte une nouvelle la dit dès qu'il est en face de la victime (qui ne l'a pas vu) ou de l'un de son cercle ; alors
 *  tout le cercle le sait. (Il faut pouvoir parler : assommé, prisonnier, mort, on ne dit rien. Le joueur ne porte pas de nouvelles.) */
export function colporter(r: Relations, gens: (Personne & { x: number; y: number; parle: boolean })[]): void {
  if (!r.nouvelles.length) return;
  const ou = new Map(gens.map((g) => [g.id, g]));
  r.nouvelles = r.nouvelles.filter((n) => {
    if (r.jour > n.jusqua) return false;
    const cibles = cercleDe(r, n.victime.id, gens).filter((c) => c.id !== n.auteur.id);
    if (!n.victimeLeSait && n.acte !== 'meurtre') { const v = ou.get(n.victime.id); if (v) cibles.push(v); }
    for (const id of n.porteurs) {
      const p = ou.get(id);
      if (!p || !p.parle) continue;
      for (const c of cibles) {
        const q = ou.get(c.id);
        if (q && q.id !== p.id && Math.hypot(q.x - p.x, q.y - p.y) <= R.dire) { apprendre(r, n, gens); return false; }
      }
    }
    return true;
  });
}

/** Un souvenir d'acte (avec les cœurs, si c'est sur le joueur). */
function acte_(r: Relations, de: Personne, sur: Personne, x: Acte, delta: number, texte: string, role: string): void {
  acte(r, de, sur, delta, texte, x, `${x}:${role}`);
}

/** L'avis en mots (décidé : ennemi, hostile, méfiant, connaissance, ami, proche). */
export function palier(avis: number): string {
  const P = R.paliers;
  if (avis <= P.ennemi) return 'ennemi';
  if (avis <= P.hostile) return 'hostile';
  if (avis <= P.mefiant) return 'méfiant';
  if (avis < P.ami) return 'connaissance';
  if (avis < P.proche) return 'ami';
  return 'proche';
}
/** Ce que quelqu'un pense de toi, en mots (« t'apprécie », « se méfie de toi »…). */
export function avisEnMots(avis: number | undefined): string {
  if (avis === undefined) return 'ne te connaît pas';
  const p = palier(avis);
  return { ennemi: 'te déteste', hostile: "t'en veut", 'méfiant': 'se méfie de toi', connaissance: `te connaît un peu`, ami: "t'apprécie", proche: `t'aime beaucoup` }[p] ?? '';
}

const borne = (v: number) => Math.max(-100, Math.min(100, v));
