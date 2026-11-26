// Les habitants des Plaines (voir docs/mvp-village.md).

import type { ClassId, Rank } from '../sim/character';

export interface VillagerDef {
  id: string;
  name: string;
  cls: ClassId;
  rank: Rank;
  home: string;
  role?: string;
  young?: boolean;
  gold: number;
  /** Liens écrits à la main (utilisés par les incréments suivants). */
  links?: { kind: 'epoux' | 'parent' | 'enfant' | 'frere' | 'ami' | 'rival' | 'neveu' | 'oncle'; with: string }[];
}

export const VILLAGERS: VillagerDef[] = [
  { id: 'aldric', name: 'Aldric', cls: 'roi', rank: 'roi', home: 'maison_chateau', gold: 50,
    links: [{ kind: 'parent', with: 'isaure' }] },
  { id: 'isaure', name: 'Isaure', cls: 'heritiere', rank: 'noble', home: 'maison_chateau', young: true, gold: 10,
    links: [{ kind: 'enfant', with: 'aldric' }] },
  { id: 'ermengarde', name: 'Ermengarde', cls: 'noble', rank: 'noble', home: 'maison_chateau', role: 'impot', gold: 20,
    links: [{ kind: 'epoux', with: 'hugo' }] },
  { id: 'baudouin', name: 'Baudouin', cls: 'noble', rank: 'noble', home: 'maison_baudouin', role: 'intendant', gold: 30,
    links: [{ kind: 'epoux', with: 'berthe' }] },

  { id: 'hugo', name: 'Hugo', cls: 'garde', rank: 'garde', home: 'maison_chateau', role: 'capitaine', gold: 8,
    links: [{ kind: 'epoux', with: 'ermengarde' }] },
  { id: 'gautier', name: 'Gautier', cls: 'garde', rank: 'garde', home: 'maison_caserne', role: 'poste-jour', gold: 4,
    links: [{ kind: 'ami', with: 'enguerrand' }] },
  { id: 'roland', name: 'Roland', cls: 'garde', rank: 'garde', home: 'maison_caserne', role: 'poste-jour-nuit', gold: 4,
    links: [{ kind: 'rival', with: 'thibaut' }] },
  { id: 'thibaut', name: 'Thibaut', cls: 'garde', rank: 'garde', home: 'maison_caserne', role: 'patrouille', gold: 4,
    links: [{ kind: 'rival', with: 'roland' }] },
  { id: 'colin', name: 'Colin', cls: 'messager', rank: 'garde', home: 'maison_caserne', young: true, gold: 2,
    links: [{ kind: 'neveu', with: 'fulbert' }] },

  { id: 'mahaut', name: 'Mahaut', cls: 'herboriste', rank: 'artisan', home: 'maison_herboristerie', role: 'maitre', gold: 12,
    links: [{ kind: 'epoux', with: 'arnaud' }, { kind: 'parent', with: 'perrin' }] },
  { id: 'perrin', name: 'Perrin', cls: 'herboriste', rank: 'artisan', home: 'maison_herboristerie', role: 'apprenti', young: true, gold: 2,
    links: [{ kind: 'enfant', with: 'mahaut' }, { kind: 'enfant', with: 'arnaud' }] },
  { id: 'gervais', name: 'Gervais', cls: 'aubergiste', rank: 'artisan', home: 'maison_taverne', gold: 15,
    links: [{ kind: 'epoux', with: 'aude' }] },

  { id: 'berthe', name: 'Berthe', cls: 'fermier', rank: 'paysan', home: 'maison_baudouin', gold: 3,
    links: [{ kind: 'epoux', with: 'baudouin' }] },
  { id: 'josse', name: 'Josse', cls: 'fermier', rank: 'paysan', home: 'ferme_josse', gold: 5,
    links: [{ kind: 'epoux', with: 'guillemette' }, { kind: 'rival', with: 'raoul' }] },
  { id: 'guillemette', name: 'Guillemette', cls: 'fermier', rank: 'paysan', home: 'ferme_josse', gold: 3,
    links: [{ kind: 'epoux', with: 'josse' }] },
  { id: 'raoul', name: 'Raoul', cls: 'fermier', rank: 'paysan', home: 'ferme_raoul', gold: 4,
    links: [{ kind: 'rival', with: 'josse' }] },
  { id: 'arnaud', name: 'Arnaud', cls: 'bucheron', rank: 'paysan', home: 'maison_herboristerie', gold: 4,
    links: [{ kind: 'epoux', with: 'mahaut' }, { kind: 'parent', with: 'perrin' }] },
  { id: 'enguerrand', name: 'Enguerrand', cls: 'bucheron', rank: 'paysan', home: 'cabane_enguerrand', gold: 3,
    links: [{ kind: 'ami', with: 'gautier' }] },
  { id: 'aude', name: 'Aude', cls: 'saunier', rank: 'paysan', home: 'maison_taverne', gold: 4,
    links: [{ kind: 'epoux', with: 'gervais' }, { kind: 'frere', with: 'fulbert' }] },
  { id: 'fulbert', name: 'Fulbert', cls: 'saunier', rank: 'paysan', home: 'cabane_fulbert', gold: 3,
    links: [{ kind: 'frere', with: 'aude' }, { kind: 'oncle', with: 'colin' }] },

  { id: 'ysengrin', name: 'Ysengrin', cls: 'marchand', rank: 'etranger', home: 'sortie_est', gold: 80 },
];
