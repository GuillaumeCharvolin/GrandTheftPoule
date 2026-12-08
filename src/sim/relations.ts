// Les relations (v0.7, S11) : un avis de chacun sur chacun, à la RimWorld (décidé).
// On ne connaît que ceux qu'on côtoie ; l'avis vient du temps passé ensemble (lentement) et des actes (d'un coup) ;
// les souvenirs s'effacent ; les traits donnent l'avis de départ (ce qui se ressemble s'assemble, les contraires se repoussent).
import { REGLAGES } from './reglages';
import { a, CARACTERES } from './traits';

const R = REGLAGES.relations;

interface Lien {
  /** L'avis, de -100 (ennemi) à 100 (proche). */
  avis: number;
  /** L'avis de départ, que donnent les traits et la famille (l'avis y revient, lentement, quand les souvenirs s'effacent). */
  base: number;
  /** Pourquoi, en une phrase (le dernier acte marquant, ou ce qui les rapproche). */
  pourquoi: string;
}
/** Qui pense quoi de qui : liens.get(a).get(b) = ce que a pense de b. */
export interface Relations {
  liens: Map<string, Map<string, Lien>>;
  /** Les actes qui changent l'avis de quelqu'un sur le joueur (l'écran montre des cœurs, ou un cœur brisé). */
  surLeJoueur: { id: string; delta: number }[];
}
/** Ce qu'il faut savoir de quelqu'un pour le juger (un habitant, ou le joueur). */
export interface Personne { id: string; traits: string[]; famille?: string[]; role?: string }

export const nouvellesRelations = (): Relations => ({ liens: new Map(), surLeJoueur: [] });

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
  if (a(y.traits, 'a été bandit')) { if (x.role === 'garde') { base -= R.ancienBandit; raisons.push('un ancien bandit'); } if (x.role === 'bandit') base += R.ancienBandit; }
  if (x.famille?.includes(y.id) || y.famille?.includes(x.id)) { base += R.famille; raisons.push('la famille'); }
  return { base, pourquoi: raisons[0] ?? 'ils se côtoient' };
}

/** Faire connaissance (si ce n'est déjà fait) : l'avis part de l'affinité. */
export function connaitre(r: Relations, x: Personne, y: Personne, bonus = 0): Lien {
  let m = r.liens.get(x.id);
  if (!m) { m = new Map(); r.liens.set(x.id, m); }
  let l = m.get(y.id);
  if (!l) { const af = affinite(x, y); l = { avis: borne(af.base + bonus), base: af.base, pourquoi: af.pourquoi }; m.set(y.id, l); }
  return l;
}

/** Un acte change l'avis d'un coup (décidé) : `de` pense différemment de `sur`, pour une raison. */
export function acte(r: Relations, de: Personne, sur: Personne, delta: number, pourquoi: string): void {
  const l = connaitre(r, de, sur);
  l.avis = borne(l.avis + delta);
  l.pourquoi = pourquoi;
  if (sur.id === 'joueur' && delta && r.surLeJoueur.length < 20) r.surLeJoueur.push({ id: de.id, delta });
}

/** Une heure passée ensemble : l'avis va lentement dans le sens de l'affinité (deux contraires finissent par s'éviter). */
export function passerUneHeure(r: Relations, x: Personne, y: Personne): void {
  for (const [de, sur] of [[x, y], [y, x]] as const) {
    const l = connaitre(r, de, sur);
    const vitesse = a(de.traits, 'sociable') ? R.vitesseSociable : a(de.traits, 'solitaire') ? R.vitesseSolitaire : 1;
    l.avis = borne(l.avis + R.parHeure * vitesse * (l.base >= 0 ? 1 : -R.contrairesSEloignent));
  }
}

/** Chaque jour, les souvenirs s'effacent un peu : l'avis revient vers l'avis de départ. */
export function oublier(r: Relations): void {
  for (const m of r.liens.values()) for (const l of m.values()) l.avis = l.base + (l.avis - l.base) * (1 - R.oubli);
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
export function avisEnMots(avis: number | undefined, f = false): string {
  if (avis === undefined) return 'ne te connaît pas';
  const p = palier(avis);
  return { ennemi: 'te déteste', hostile: "t'en veut", 'méfiant': 'se méfie de toi', connaissance: `te connaît un peu`, ami: "t'apprécie", proche: `t'aime beaucoup` }[p] ?? (f ? '' : '');
}

const borne = (v: number) => Math.max(-100, Math.min(100, v));
