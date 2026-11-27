// Les abonnements : quand quelque chose se produit (« Untel apprend un fait »), le cœur l'annonce,
// et chaque système qui s'y est abonné réagit, depuis son propre fichier.
// Ajouter un système = s'abonner ; on ne touche plus au cœur.

import type { Character, MemoryEntry } from './character';
import type { WorldEvent } from './actions';
import type { World } from './world';

export type LearnHandler = (world: World, c: Character, e: WorldEvent, source: MemoryEntry['source']) => void;

interface Sub<H> { name: string; order: number; fn: H }

const learnSubs: Sub<LearnHandler>[] = [];

/**
 * S'abonner à « quelqu'un apprend un fait ». `order` fixe l'ordre des réactions (petit = d'abord),
 * indépendamment de l'ordre de chargement des fichiers. Un même nom n'est inscrit qu'une fois.
 */
export function onLearn(name: string, order: number, fn: LearnHandler): void {
  if (learnSubs.some((s) => s.name === name)) return;
  learnSubs.push({ name, order, fn });
  learnSubs.sort((a, b) => a.order - b.order);
}

export function announceLearn(world: World, c: Character, e: WorldEvent, source: MemoryEntry['source']): void {
  for (const s of learnSubs) s.fn(world, c, e, source);
}

/** Les abonnés actuels (pour les tests et le débogage). */
export function learnSubscribers(): string[] {
  return learnSubs.map((s) => s.name);
}
