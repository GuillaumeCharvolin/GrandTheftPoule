// Les habitants des Plaines (voir docs/mvp-village.md et docs/roles.md).
// Aucun comportement n'est écrit ici : seulement qui ils sont (classe, rang, attributs, liens).
// Le comportement vient du rôle (src/sim/roles.ts).

import type { Attributes, ClassId, Rank } from '../sim/character';

export type LinkKind = 'epoux' | 'parent' | 'enfant' | 'frere' | 'ami' | 'rival' | 'neveu' | 'oncle';

export interface VillagerDef {
  id: string;
  name: string;
  cls: ClassId;
  rank: Rank;
  attrs: Attributes;
  young?: boolean;
  gold: number;
  links?: { kind: LinkKind; with: string }[];
}

export const VILLAGERS: VillagerDef[] = [
  { id: 'aldric', name: 'Aldric', cls: 'roi', rank: 'roi', gold: 50,
    attrs: { maison: 'maison_chateau', travail: 'chateau_trone' },
    links: [{ kind: 'parent', with: 'isaure' }] },
  { id: 'isaure', name: 'Isaure', cls: 'heritiere', rank: 'noble', young: true, gold: 10,
    attrs: { maison: 'maison_chateau' },
    links: [{ kind: 'enfant', with: 'aldric' }] },
  { id: 'ermengarde', name: 'Ermengarde', cls: 'noble', rank: 'noble', gold: 20,
    attrs: { maison: 'maison_chateau', travail: 'chateau_salle' },
    links: [{ kind: 'epoux', with: 'hugo' }] },
  { id: 'baudouin', name: 'Baudouin', cls: 'noble', rank: 'noble', gold: 30,
    attrs: { maison: 'maison_baudouin', travail: 'chateau_salle' },
    links: [{ kind: 'epoux', with: 'berthe' }] },

  { id: 'hugo', name: 'Hugo', cls: 'garde', rank: 'garde', gold: 8,
    attrs: { maison: 'maison_chateau', poste: 'patrouille' },
    links: [{ kind: 'epoux', with: 'ermengarde' }] },
  { id: 'gautier', name: 'Gautier', cls: 'garde', rank: 'garde', gold: 4,
    attrs: { maison: 'maison_caserne', poste: 'porte-jour' },
    links: [{ kind: 'ami', with: 'enguerrand' }] },
  { id: 'roland', name: 'Roland', cls: 'garde', rank: 'garde', gold: 4,
    attrs: { maison: 'maison_caserne', poste: 'porte-jour' },
    links: [{ kind: 'rival', with: 'thibaut' }, { kind: 'rival', with: 'ermengarde' }] },
  { id: 'thibaut', name: 'Thibaut', cls: 'garde', rank: 'garde', gold: 4,
    attrs: { maison: 'maison_caserne', poste: 'porte-nuit' },
    links: [{ kind: 'rival', with: 'roland' }] },
  { id: 'colin', name: 'Colin', cls: 'messager', rank: 'garde', young: true, gold: 2,
    attrs: { maison: 'maison_caserne' },
    links: [{ kind: 'neveu', with: 'fulbert' }] },

  { id: 'mahaut', name: 'Mahaut', cls: 'herboriste', rank: 'artisan', gold: 12,
    attrs: { maison: 'maison_herboristerie', travail: 'herboristerie', rang: 'maitre' },
    links: [{ kind: 'epoux', with: 'arnaud' }, { kind: 'parent', with: 'perrin' }] },
  { id: 'perrin', name: 'Perrin', cls: 'herboriste', rank: 'artisan', young: true, gold: 2,
    attrs: { maison: 'maison_herboristerie', travail: 'herboristerie', rang: 'apprenti' },
    links: [{ kind: 'enfant', with: 'mahaut' }, { kind: 'enfant', with: 'arnaud' }] },
  { id: 'gervais', name: 'Gervais', cls: 'aubergiste', rank: 'artisan', gold: 15,
    attrs: { maison: 'maison_taverne', travail: 'taverne_comptoir' },
    links: [{ kind: 'epoux', with: 'aude' }] },

  { id: 'berthe', name: 'Berthe', cls: 'fermier', rank: 'paysan', gold: 3,
    attrs: { maison: 'maison_baudouin', travail: 'champs' },
    links: [{ kind: 'epoux', with: 'baudouin' }] },
  { id: 'josse', name: 'Josse', cls: 'fermier', rank: 'paysan', gold: 5,
    attrs: { maison: 'ferme_josse', travail: 'champs' },
    links: [{ kind: 'epoux', with: 'guillemette' }, { kind: 'rival', with: 'raoul' }] },
  { id: 'guillemette', name: 'Guillemette', cls: 'fermier', rank: 'paysan', gold: 3,
    attrs: { maison: 'ferme_josse', travail: 'champs' },
    links: [{ kind: 'epoux', with: 'josse' }] },
  { id: 'raoul', name: 'Raoul', cls: 'fermier', rank: 'paysan', gold: 4,
    attrs: { maison: 'ferme_raoul', travail: 'champs' },
    links: [{ kind: 'rival', with: 'josse' }] },
  { id: 'arnaud', name: 'Arnaud', cls: 'bucheron', rank: 'paysan', gold: 4,
    attrs: { maison: 'maison_herboristerie', travail: 'foret' },
    links: [{ kind: 'epoux', with: 'mahaut' }, { kind: 'parent', with: 'perrin' }] },
  { id: 'enguerrand', name: 'Enguerrand', cls: 'bucheron', rank: 'paysan', gold: 3,
    attrs: { maison: 'cabane_enguerrand', travail: 'foret' },
    links: [{ kind: 'ami', with: 'gautier' }] },
  { id: 'aude', name: 'Aude', cls: 'saunier', rank: 'paysan', gold: 4,
    attrs: { maison: 'maison_taverne', travail: 'marais_salants' },
    links: [{ kind: 'epoux', with: 'gervais' }, { kind: 'frere', with: 'fulbert' }] },
  { id: 'fulbert', name: 'Fulbert', cls: 'saunier', rank: 'paysan', gold: 3,
    attrs: { maison: 'cabane_fulbert', travail: 'marais_salants' },
    links: [{ kind: 'frere', with: 'aude' }, { kind: 'oncle', with: 'colin' }] },

  { id: 'ysengrin', name: 'Ysengrin', cls: 'marchand', rank: 'etranger', gold: 80,
    attrs: { maison: 'sortie_est', travail: 'marche' } },
];

/** Les charges au début de la partie : qui tient quelle fonction. */
export const START_CHARGES: Record<string, string | null> = {
  collecteur: 'ermengarde',
  capitaine: 'hugo',
  messager: 'colin',
};
