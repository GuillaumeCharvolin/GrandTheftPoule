// Opinions et demandes : ce que chacun pense des autres, et s'il accepte ce qu'on lui demande.

import type { Character, Rank, RequestKind } from './character';
import { VILLAGERS, type LinkKind } from '../data/villagers';
import { TUNING } from '../data/tuning';

// ─── Opinions ───────────────────────────────────────────────────────────────

const LINK_OPINION: Record<LinkKind, number> = {
  epoux: 60, parent: 50, enfant: 50, frere: 40, ami: 40, oncle: 30, neveu: 30, rival: -40,
};

export const RANK_SCORE: Record<Rank, number> = {
  'hors-la-loi': 0, etranger: 1, paysan: 2, artisan: 3, garde: 4, noble: 5, roi: 6,
};

/** Opinion de départ de `a` envers `b` : liens écrits à la main + biais de classe. */
export function baselineOpinion(a: Character, b: Character): number {
  let op = 0;
  const def = VILLAGERS.find((v) => v.id === a.id);
  for (const l of def?.links ?? []) if (l.with === b.id) op += LINK_OPINION[l.kind];
  if (a.cls === b.cls && a.cls !== 'etranger') op += 10;
  if (b.cls === 'roi') op += 20;
  if (b.cls === 'etranger' && a.cls === 'garde') op -= 10;
  return Math.max(-100, Math.min(100, op));
}

export function initOpinions(people: Character[]): void {
  for (const a of people) {
    if (a.isPlayer) continue;
    for (const b of people) {
      if (a === b) continue;
      const base = baselineOpinion(a, b);
      a.opinionBase[b.id] = base;
      a.opinions[b.id] = base;
    }
  }
}

export function opinion(a: Character, bId: string): number {
  return a.opinions[bId] ?? 0;
}

/**
 * Fait varier l'opinion de `a` envers `bId`.
 * Saturation : plus on est déjà proche d'un extrême, moins un changement dans le même sens compte.
 */
export function changeOpinion(a: Character, bId: string, delta: number): void {
  if (a.isPlayer) return;
  const op = a.opinions[bId] ?? 0;
  const sameWay = op === 0 || Math.sign(delta) === Math.sign(op);
  const effective = sameWay ? delta * (1 - Math.abs(op) / 100) : delta;
  a.opinions[bId] = Math.max(-100, Math.min(100, op + effective));
  if (!(bId in a.opinionBase)) a.opinionBase[bId] = 0;
}

/** L'oubli : chaque opinion revient lentement vers son point de départ. */
export function decayOpinions(a: Character, dt: number): void {
  const k = 1 - Math.exp((-Math.LN2 * dt) / TUNING.opinionHalfLife);
  for (const id in a.opinions) {
    const base = a.opinionBase[id] ?? 0;
    a.opinions[id] += (base - a.opinions[id]) * k;
  }
}

export type OpinionLevel = 'hostile' | 'méfiant' | 'neutre' | 'amical' | 'loyal';

export function opinionLevel(op: number): OpinionLevel {
  if (op < -50) return 'hostile';
  if (op < -10) return 'méfiant';
  if (op <= 10) return 'neutre';
  if (op <= 50) return 'amical';
  return 'loyal';
}

// ─── Demandes ───────────────────────────────────────────────────────────────

/** Ce que la demande coûte à celui qui la reçoit (plus c'est haut, plus il refuse facilement). */
const REQUEST_COST: Record<RequestKind, number> = {
  escorte: 20,
  impot: 15,
  poste: 15,
  charge: -15, // une charge est un honneur
  'devenir-garde': 25,
  ordres: -10,
  rapport: -10,
};

export const REQUEST_TEXT: Record<RequestKind, { ask: string; icon: string }> = {
  escorte: { ask: 'Escorte-moi pour la collecte de l\'impôt.', icon: 'escorte' },
  impot: { ask: 'L\'impôt du roi, s\'il te plaît.', icon: 'impot' },
  poste: { ask: 'Il faut quelqu\'un pour garder la porte.', icon: 'poste' },
  charge: { ask: 'Le roi a besoin de toi.', icon: 'charge' },
  'devenir-garde': { ask: 'Le royaume a besoin de gardes. Tu t\'engages ?', icon: 'poste' },
  ordres: { ask: 'Avez-vous un message à porter, sire ?', icon: 'message' },
  rapport: { ask: 'Voici la réponse, sire.', icon: 'message' },
};

export interface Answer {
  ok: boolean;
  text: string;
}

/** `from` a-t-il autorité sur `to` ? */
export function hasAuthority(from: Character, to: Character, capitaineId: string | null): boolean {
  if (from.cls === 'roi') return true;
  if (from.id === capitaineId && (to.cls === 'garde' || to.cls === 'messager')) return true;
  return false;
}

/**
 * Réponse d'un PNJ à une demande :
 * opinion + devoir (autorité) + écart de rang − coût − occupation.
 */
export function answerRequest(
  from: Character, to: Character, what: RequestKind,
  ctx: { busy: boolean; capitaineId: string | null; canPay?: boolean; official?: boolean },
): Answer {
  if (what === 'impot' && ctx.canPay === false) return { ok: false, text: 'Je n\'ai pas un sou.' };
  if (ctx.busy) return { ok: false, text: 'Pas maintenant, je suis occupé.' };

  const op = opinion(to, from.id);
  const duty = hasAuthority(from, to, ctx.capitaineId) ? TUNING.dutyBonus : 0;
  const rank = (RANK_SCORE[from.rank] - RANK_SCORE[to.rank]) * TUNING.rankWeight;
  // Une demande faite au nom d'une charge (au nom du roi) pèse un peu plus.
  const official = ctx.official ? TUNING.officialBonus : 0;
  const score = op + duty + rank + official - REQUEST_COST[what];
  if (score >= 0) return { ok: true, text: duty > 0 ? 'À vos ordres.' : op > 30 ? 'Avec plaisir.' : 'D\'accord.' };
  if (op < -50) return { ok: false, text: 'Plutôt mourir.' };
  if (op < -10) return { ok: false, text: 'Pas pour toi.' };
  return { ok: false, text: 'Non, désolé.' };
}
