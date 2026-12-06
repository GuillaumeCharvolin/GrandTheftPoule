// Les objets et le sac (S4, 17-objets.md) : des cases, des piles selon l'encombrement, pas de poids.
// Les œufs d'or ne sont pas des objets : ils sont dans la bourse, sans limite.
import { REGLAGES } from './reglages';

export type IdObjet =
  | 'buche' | 'pierre' | 'minerai' | 'ble' | 'poisson' | 'mouton' | 'laine' | 'lin' | 'herbes'
  | 'farine' | 'pain' | 'plat_poisson' | 'plat_mouton' | 'pain_poisson' | 'pain_mouton' | 'biere' | 'potion'
  | 'outil' | 'outil_pierre' | 'outil_fer' | 'arme' | 'besace' | 'sac' | 'sac_marchand' | 'poule';

export interface DefObjet {
  nom: string; icone: string;
  /** La pile : combien dans une case (décidé : 5 bûches, 5 pierres, 20 gerbes…). Les objets fabriqués : 1. */
  pile: number;
  /** Combien il rassasie (sur 100, la faim d'une journée). */
  nourrit?: number;
  sorte: 'matiere' | 'nourriture' | 'fabrique' | 'sac';
}

export const OBJETS: Record<IdObjet, DefObjet> = {
  buche: { nom: 'bûche', icone: '🪵', pile: 5, sorte: 'matiere' },
  pierre: { nom: 'pierre', icone: '🪨', pile: 5, sorte: 'matiere' },
  minerai: { nom: 'minerai de fer', icone: '⛰', pile: 5, sorte: 'matiere' },
  ble: { nom: 'gerbe de blé', icone: '🌾', pile: 20, sorte: 'matiere' },
  poisson: { nom: 'poisson', icone: '🐟', pile: 10, sorte: 'nourriture', nourrit: 15 },
  mouton: { nom: 'viande de mouton', icone: '🥩', pile: 10, sorte: 'nourriture', nourrit: 20 },
  laine: { nom: 'laine', icone: '🧶', pile: 10, sorte: 'matiere' },
  lin: { nom: 'lin', icone: '🌱', pile: 20, sorte: 'matiere' },
  herbes: { nom: 'herbes', icone: '🌿', pile: 20, sorte: 'matiere' },
  farine: { nom: 'sac de farine', icone: '🥡', pile: 10, sorte: 'matiere' },
  // Les recettes, du moins au plus nourrissant (décidé) : poisson + herbes < mouton + herbes < pain < pain + poisson < pain + mouton.
  plat_poisson: { nom: 'poisson aux herbes', icone: '🍲', pile: 5, sorte: 'nourriture', nourrit: 30 },
  plat_mouton: { nom: 'mouton aux herbes', icone: '🍖', pile: 5, sorte: 'nourriture', nourrit: 35 },
  pain: { nom: 'pain', icone: '🍞', pile: 10, sorte: 'nourriture', nourrit: 40 },
  pain_poisson: { nom: 'pain au poisson', icone: '🥪', pile: 5, sorte: 'nourriture', nourrit: 55 },
  pain_mouton: { nom: 'pain au mouton', icone: '🥙', pile: 5, sorte: 'nourriture', nourrit: 65 },
  biere: { nom: 'bière', icone: '🍺', pile: 5, sorte: 'nourriture', nourrit: 5 },
  potion: { nom: 'potion de soin', icone: '🧪', pile: 5, sorte: 'fabrique' },
  outil: { nom: 'outil de bois', icone: '⛏', pile: 1, sorte: 'fabrique' },
  outil_pierre: { nom: 'outil de pierre', icone: '⚒', pile: 1, sorte: 'fabrique' },
  outil_fer: { nom: 'outil de fer', icone: '🛠', pile: 1, sorte: 'fabrique' },
  arme: { nom: 'épée', icone: '🗡', pile: 1, sorte: 'fabrique' },
  besace: { nom: 'besace', icone: '👝', pile: 1, sorte: 'sac' },
  // La poule aux œufs d'or (V1, décidé : elle prend une case).
  poule: { nom: 'la poule aux œufs d’or', icone: '🐔', pile: 1, sorte: 'fabrique' },
  sac: { nom: 'sac', icone: '🎒', pile: 1, sorte: 'sac' },
  sac_marchand: { nom: 'sac de marchand', icone: '🧺', pile: 1, sorte: 'sac' },
};
/** Le palier de chaque outil (décidé : bois < bois + pierre < bois + pierre + fer). */
export const PALIER_OUTIL: Partial<Record<IdObjet, number>> = { outil: 1, outil_pierre: 2, outil_fer: 3 };
export const OUTILS: IdObjet[] = ['outil', 'outil_pierre', 'outil_fer'];
/** Le meilleur outil du sac (son palier), ou 0 : à la main. */
export const meilleurOutil = (s: Sac): number => Math.max(0, ...OUTILS.filter((id) => compter(s, id) > 0).map((id) => PALIER_OUTIL[id]!));
export const NOURRITURES = (Object.keys(OBJETS) as IdObjet[]).filter((k) => OBJETS[k].nourrit && k !== 'biere');

export interface Case { id: IdObjet; n: number }
/** Les quatre tailles (décidé) : les poches 6, la besace 12, le sac 18, le sac de marchand 30. */
export type TailleSac = 'poches' | 'besace' | 'sac' | 'sac_marchand';
export interface Sac { taille: TailleSac; cases: (Case | null)[] }

export const capacite = (t: TailleSac): number => REGLAGES.economie.cases[t];
export const nouveauSac = (t: TailleSac = 'poches'): Sac => ({ taille: t, cases: Array(capacite(t)).fill(null) });

/** Combien d'un objet dans le sac. */
export const compter = (s: Sac, id: IdObjet): number => s.cases.reduce((a, c) => a + (c && c.id === id ? c.n : 0), 0);

/** Combien on peut encore en mettre. */
export function place(s: Sac, id: IdObjet): number {
  const p = OBJETS[id].pile;
  return s.cases.reduce((a, c) => a + (c === null ? p : c.id === id ? p - c.n : 0), 0);
}

/** La place pour un objet, en gardant toujours une case vide (pour pouvoir acheter à manger). */
export function placeEnGardantUneCase(s: Sac, id: IdObjet): number {
  const vides = s.cases.filter((c) => c === null).length;
  return Math.max(0, place(s, id) - (vides > 0 ? OBJETS[id].pile : 0));
}

/** Ajoute jusqu'à n objets ; rend combien sont entrés. */
export function ajouter(s: Sac, id: IdObjet, n: number): number {
  const p = OBJETS[id].pile;
  let reste = n;
  for (const c of s.cases) if (reste > 0 && c && c.id === id && c.n < p) { const k = Math.min(reste, p - c.n); c.n += k; reste -= k; }
  for (let i = 0; i < s.cases.length && reste > 0; i++) if (!s.cases[i]) { const k = Math.min(reste, p); s.cases[i] = { id, n: k }; reste -= k; }
  return n - reste;
}

/** Retire jusqu'à n objets ; rend combien sont sortis. */
export function retirer(s: Sac, id: IdObjet, n: number): number {
  let reste = n;
  for (let i = s.cases.length - 1; i >= 0 && reste > 0; i--) {
    const c = s.cases[i];
    if (!c || c.id !== id) continue;
    const k = Math.min(reste, c.n); c.n -= k; reste -= k;
    if (!c.n) s.cases[i] = null;
  }
  return n - reste;
}

/** Changer de sac (on garde ce qu'on porte, tant que ça tient). */
export function changerDeSac(s: Sac, t: TailleSac): void {
  const anciennes = s.cases.filter((c): c is Case => !!c);
  s.taille = t; s.cases = Array(capacite(t)).fill(null);
  for (const c of anciennes) ajouter(s, c.id, c.n);
}

/** Ce qui nourrit le mieux dans le sac (on mange d'abord le meilleur plat). */
export function meilleurRepas(s: Sac): IdObjet | null {
  let best: IdObjet | null = null;
  for (const c of s.cases) if (c && OBJETS[c.id].nourrit && c.id !== 'biere' && (!best || OBJETS[c.id].nourrit! > OBJETS[best].nourrit!)) best = c.id;
  return best;
}
export const repasDansLeSac = (s: Sac): number => s.cases.reduce((a, c) => a + (c && OBJETS[c.id].sorte === 'nourriture' && (OBJETS[c.id].nourrit ?? 0) >= 30 ? c.n : 0), 0);
