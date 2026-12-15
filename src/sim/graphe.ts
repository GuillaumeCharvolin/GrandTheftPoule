// Le graphe des gens (le carnet, page « Les gens », déc. 2026 ; décidé : « comme un pokédex, il donne la vérité » — ça donne envie
// d'aller parler à tout le monde). Les gens qu'on a rencontrés ; les personnages importants qu'on n'a pas encore rencontrés, en gris
// (pour savoir qu'ils existent) ; entre les rencontrés, les vrais liens (amis, proches, en couple, ennemis) ; et ce que chacun pense de toi.
import type { Monde } from './monde';
import type { Habitant } from './habitants';
import { estCapitaine, estRoi } from './capacites';
import { avisDe } from './relations';
import { nomDuCamp } from './lieux';
import { REGLAGES } from './reglages';

export type SorteDeLien = 'couple' | 'proches' | 'amis' | 'hostile' | 'ennemis';
export interface Noeud {
  id: string; h: Habitant;
  /** Son groupe : son royaume, ou son camp pour un bandit (où on le dessine). */
  groupe: string; nomGroupe: string;
  /** Son rôle en un mot, et une icône pour les importants. */
  role: string; icone: string;
  important: boolean; rencontre: boolean; mort: boolean;
  /** Ce qu'il pense de toi (seulement si tu l'as rencontré). */
  avisSurToi: number | null;
}
export interface Arete { a: string; b: string; sorte: SorteDeLien }

/** Un personnage important : un roi, un capitaine, un intendant, un chef de bande. */
export function important(h: Habitant): '👑' | '🛡' | '📜' | '⚔' | null {
  if (estRoi(h.p)) return '👑';
  if (estCapitaine(h.p)) return '🛡';
  if (h.p.role === 'intendant' && h.p.grade === 'intendant') return '📜';
  if (h.p.role === 'bandit' && h.p.grade === 'chef') return '⚔';
  return null;
}

/** Le lien entre deux personnes, tel qu'il est (la vérité) : en couple ; proches, amis (les deux le pensent) ; ennemis (les deux) ; hostile (l'un des deux). */
export function lienEntre(m: Monde, a: Habitant, b: Habitant): SorteDeLien | null {
  if (a.fiche.conjoint === b.p.id) return 'couple';
  const P = REGLAGES.relations.paliers, ab = avisDe(m.societe.relations, a.p.id, b.p.id), ba = avisDe(m.societe.relations, b.p.id, a.p.id);
  if (ab >= P.proche && ba >= P.proche) return 'proches';
  if (ab >= P.ami && ba >= P.ami) return 'amis';
  if (ab <= P.ennemi && ba <= P.ennemi) return 'ennemis';
  if (ab <= P.hostile || ba <= P.hostile) return 'hostile';
  return null;
}

/** Le rôle en mots (le grade s'il y en a un ; « conjoint » se dit « épouse du roi », « époux de la reine »). */
export function roleDe(h: Habitant): string {
  const f = h.p.genre === 'F';
  if (h.p.grade === 'conjoint') return f ? 'épouse du roi' : 'époux de la reine';
  if (h.p.grade === 'roi') return f ? 'reine' : 'roi';
  return h.p.grade && h.p.grade !== h.p.role ? h.p.grade : h.p.role;
}

export function grapheDesGens(m: Monde): { noeuds: Noeud[]; aretes: Arete[] } {
  const c = m.joueur.carnet, noeuds: Noeud[] = [];
  for (const h of m.habitants) {
    const rencontre = c.gens.has(h.p.id), icone = important(h);
    if (!rencontre && (!icone || h.fiche.mort)) continue;
    const bandit = h.p.role === 'bandit';
    noeuds.push({
      id: h.p.id, h, groupe: bandit ? h.p.maison : h.p.royaume, nomGroupe: bandit ? nomDuCamp(h.p.maison) : h.p.royaume === 'hors' ? 'le comptoir' : h.p.royaume,
      role: roleDe(h), icone: icone ?? '', important: !!icone, rencontre, mort: h.fiche.mort,
      avisSurToi: rencontre ? avisDe(m.societe.relations, h.p.id, 'joueur') : null,
    });
  }
  // Les liens : entre ceux qu'on a rencontrés (les autres, on ne les connaît pas encore).
  const connus = noeuds.filter((x) => x.rencontre && !x.mort), aretes: Arete[] = [];
  for (let i = 0; i < connus.length; i++) for (let k = i + 1; k < connus.length; k++) {
    const s = lienEntre(m, connus[i].h, connus[k].h);
    if (s) aretes.push({ a: connus[i].id, b: connus[k].id, sorte: s });
  }
  return { noeuds, aretes };
}
