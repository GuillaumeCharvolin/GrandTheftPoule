// Les habitants des Plaines (voir docs/mvp-village.md et docs/roles.md).
// Aucun comportement n'est écrit ici : seulement qui ils sont (classe = métier, attributs, liens).
// Les fonctions (roi, capitaine…) sont des charges : voir START_CHARGES en bas du fichier.
// Le comportement vient du rôle (src/sim/roles.ts).

import type { Attributes, ClassId } from '../sim/character';
import type { Charges } from '../sim/charges';

export type LinkKind = 'epoux' | 'parent' | 'enfant' | 'frere' | 'ami' | 'rival' | 'neveu' | 'oncle';

export interface VillagerDef {
  id: string;
  name: string;
  cls: ClassId;
  attrs: Attributes;
  young?: boolean;
  /** Une femme (pour accorder les phrases : « ma fille », « mon épouse »). */
  fem?: boolean;
  gold: number;
  links?: { kind: LinkKind; with: string }[];
}

export const VILLAGERS: VillagerDef[] = [
  { id: 'aldric', name: 'Aldric', cls: 'courtisan', gold: 50,
    attrs: { maison: 'maison_chateau', travail: 'chateau_trone' },
    links: [{ kind: 'parent', with: 'isaure' }] },
  { id: 'isaure', name: 'Isaure', cls: 'courtisan', fem: true, young: true, gold: 10,
    attrs: { maison: 'maison_chateau' },
    links: [{ kind: 'enfant', with: 'aldric' }] },
  { id: 'ermengarde', name: 'Ermengarde', cls: 'courtisan', fem: true, gold: 20,
    attrs: { maison: 'maison_chateau', travail: 'chateau_salle' },
    links: [{ kind: 'epoux', with: 'hugo' }] },
  { id: 'baudouin', name: 'Baudouin', cls: 'courtisan', gold: 30,
    attrs: { maison: 'maison_baudouin', travail: 'chateau_salle' },
    links: [{ kind: 'epoux', with: 'berthe' }] },

  { id: 'hugo', name: 'Hugo', cls: 'garde', gold: 8,
    attrs: { maison: 'maison_chateau', poste: 'patrouille' },
    links: [{ kind: 'epoux', with: 'ermengarde' }] },
  { id: 'gautier', name: 'Gautier', cls: 'garde', gold: 4,
    attrs: { maison: 'maison_caserne', poste: 'porte-jour' },
    links: [{ kind: 'ami', with: 'enguerrand' }] },
  { id: 'roland', name: 'Roland', cls: 'garde', gold: 4,
    attrs: { maison: 'maison_caserne', poste: 'porte-jour' },
    links: [{ kind: 'rival', with: 'thibaut' }, { kind: 'rival', with: 'ermengarde' }] },
  { id: 'thibaut', name: 'Thibaut', cls: 'garde', gold: 4,
    attrs: { maison: 'maison_caserne', poste: 'porte-nuit' },
    links: [{ kind: 'rival', with: 'roland' }] },
  { id: 'colin', name: 'Colin', cls: 'garde', young: true, gold: 2,
    attrs: { maison: 'maison_caserne' },
    links: [{ kind: 'neveu', with: 'fulbert' }] },

  { id: 'mahaut', name: 'Mahaut', cls: 'herboriste', fem: true, gold: 12,
    attrs: { maison: 'maison_herboristerie', travail: 'herboristerie', rang: 'maitre' },
    links: [{ kind: 'epoux', with: 'arnaud' }, { kind: 'parent', with: 'perrin' }] },
  { id: 'perrin', name: 'Perrin', cls: 'herboriste', young: true, gold: 2,
    attrs: { maison: 'maison_herboristerie', travail: 'herboristerie', rang: 'apprenti' },
    links: [{ kind: 'enfant', with: 'mahaut' }, { kind: 'enfant', with: 'arnaud' }] },
  { id: 'gervais', name: 'Gervais', cls: 'aubergiste', gold: 15,
    attrs: { maison: 'maison_taverne', travail: 'taverne_comptoir' },
    links: [{ kind: 'epoux', with: 'aude' }] },

  { id: 'berthe', name: 'Berthe', cls: 'fermier', fem: true, gold: 3,
    attrs: { maison: 'maison_baudouin', travail: 'champs' },
    links: [{ kind: 'epoux', with: 'baudouin' }] },
  { id: 'josse', name: 'Josse', cls: 'fermier', gold: 5,
    attrs: { maison: 'ferme_josse', travail: 'champs' },
    links: [{ kind: 'epoux', with: 'guillemette' }, { kind: 'rival', with: 'raoul' }] },
  { id: 'guillemette', name: 'Guillemette', cls: 'fermier', fem: true, gold: 3,
    attrs: { maison: 'ferme_josse', travail: 'champs' },
    links: [{ kind: 'epoux', with: 'josse' }] },
  { id: 'raoul', name: 'Raoul', cls: 'fermier', gold: 4,
    attrs: { maison: 'ferme_raoul', travail: 'champs' },
    links: [{ kind: 'rival', with: 'josse' }] },
  { id: 'arnaud', name: 'Arnaud', cls: 'bucheron', gold: 4,
    attrs: { maison: 'maison_herboristerie', travail: 'foret' },
    links: [{ kind: 'epoux', with: 'mahaut' }, { kind: 'parent', with: 'perrin' }] },
  { id: 'enguerrand', name: 'Enguerrand', cls: 'bucheron', gold: 3,
    attrs: { maison: 'cabane_enguerrand', travail: 'foret' },
    links: [{ kind: 'ami', with: 'gautier' }] },
  { id: 'aude', name: 'Aude', cls: 'saunier', fem: true, gold: 4,
    attrs: { maison: 'maison_taverne', travail: 'marais_salants' },
    links: [{ kind: 'epoux', with: 'gervais' }, { kind: 'frere', with: 'fulbert' }] },
  { id: 'fulbert', name: 'Fulbert', cls: 'saunier', gold: 3,
    attrs: { maison: 'cabane_fulbert', travail: 'marais_salants' },
    links: [{ kind: 'frere', with: 'aude' }, { kind: 'oncle', with: 'colin' }] },

  { id: 'ysengrin', name: 'Ysengrin', cls: 'marchand', gold: 80,
    attrs: { maison: 'sortie_est', travail: 'marche' } },
];

/** Les charges au début de la partie : qui tient quelle fonction. */
export const START_CHARGES: Charges = {
  roi: 'aldric',
  capitaine: 'hugo',
  collecteur: 'ermengarde',
  messager: 'colin',
};

/** Les enfants d'un personnage, d'après les liens écrits à la main. */
export function childrenOf(id: string): string[] {
  const out = new Set<string>();
  for (const v of VILLAGERS) {
    for (const l of v.links ?? []) {
      if (v.id === id && l.kind === 'parent') out.add(l.with);
      if (l.with === id && l.kind === 'enfant') out.add(v.id);
    }
  }
  return [...out];
}

/** Est-ce une femme ? (le joueur et les inconnus : non) */
export function isFem(id: string): boolean {
  return !!VILLAGERS.find((v) => v.id === id)?.fem;
}

/** Le lien écrit à la main de `a` vers `b`, s'il existe. */
export function linkOf(a: string, b: string): LinkKind | undefined {
  return VILLAGERS.find((v) => v.id === a)?.links?.find((l) => l.with === b)?.kind;
}
