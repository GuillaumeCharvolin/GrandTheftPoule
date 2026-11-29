// Les habitants des Plaines (voir docs/mvp-village.md et docs/roles.md).
// Aucun comportement n'est écrit ici : seulement qui ils sont (classe = métier, attributs, liens).
// Les fonctions (roi, capitaine…) sont des charges : voir START_CHARGES en bas du fichier.
// Le comportement vient du rôle (src/sim/roles.ts).

import type { Attributes, ClassId } from '../sim/character';
import type { Charges } from '../sim/charges';

export type LinkKind = 'epoux' | 'parent' | 'enfant' | 'frere' | 'ami' | 'rival' | 'neveu' | 'oncle' | 'favori';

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
  /** L'apparence : teinte de peau, couleur de cheveux, barbe (les cheveux longs suivent `fem`). */
  look?: { skin: Skin; hair: Hair; beard?: boolean };
}

/** Les teintes de peau et de cheveux (nommées, pour que les données restent lisibles). */
export const SKINS = { pale: 0xf5d5b8, claire: 0xf1c9a0, doree: 0xe0ac7e, mate: 0xc68a5a, brune: 0x9a6440 } as const;
export const HAIRS = {
  noir: 0x2a1d14, brun: 0x5a3a22, chatain: 0x8a5a32, roux: 0xb5562a, blond: 0xd8b25a, gris: 0x9e9e9e, blanc: 0xe6e2d8,
} as const;
export type Skin = keyof typeof SKINS;
export type Hair = keyof typeof HAIRS;

/** La couleur de ceinture de chaque foyer : ceux qui vivent sous le même toit portent la même. */
export const HOUSE_COLORS: Record<string, number> = {
  maison_chateau: 0xd4af37,
  maison_baudouin: 0x8b2252,
  maison_caserne: 0x37474f,
  maison_herboristerie: 0x7b3fa0,
  maison_taverne: 0x1f5fa8,
  ferme_josse: 0xe07b20,
  ferme_raoul: 0x1f6b4a,
  cabane_enguerrand: 0xd0608a,
  cabane_fulbert: 0x2aa7b5,
  sortie_est: 0x222222,
};

export const VILLAGERS: VillagerDef[] = [
  { id: 'aldric', name: 'Aldric', cls: 'courtisan', look: { skin: 'claire', hair: 'gris', beard: true }, gold: 50,
    attrs: { maison: 'maison_chateau', travail: 'chateau_trone' },
    links: [{ kind: 'parent', with: 'isaure' }, { kind: 'favori', with: 'colin' }] },
  { id: 'isaure', name: 'Isaure', cls: 'courtisan', look: { skin: 'pale', hair: 'blond' }, fem: true, young: true, gold: 10,
    attrs: { maison: 'maison_chateau' },
    links: [{ kind: 'enfant', with: 'aldric' }] },
  { id: 'ermengarde', name: 'Ermengarde', cls: 'courtisan', look: { skin: 'doree', hair: 'noir' }, fem: true, gold: 20,
    attrs: { maison: 'maison_chateau', travail: 'chateau_salle' },
    links: [{ kind: 'epoux', with: 'hugo' }] },
  { id: 'baudouin', name: 'Baudouin', cls: 'courtisan', look: { skin: 'claire', hair: 'chatain', beard: true }, gold: 30,
    attrs: { maison: 'maison_baudouin', travail: 'chateau_salle' },
    links: [{ kind: 'epoux', with: 'berthe' }] },

  { id: 'hugo', name: 'Hugo', cls: 'garde', look: { skin: 'mate', hair: 'noir', beard: true }, gold: 8,
    attrs: { maison: 'maison_chateau', poste: 'patrouille' },
    links: [{ kind: 'epoux', with: 'ermengarde' }] },
  { id: 'gautier', name: 'Gautier', cls: 'garde', look: { skin: 'claire', hair: 'roux' }, gold: 4,
    attrs: { maison: 'maison_caserne', poste: 'porte-jour' },
    links: [{ kind: 'ami', with: 'enguerrand' }] },
  { id: 'roland', name: 'Roland', cls: 'garde', look: { skin: 'doree', hair: 'brun', beard: true }, gold: 4,
    attrs: { maison: 'maison_caserne', poste: 'porte-jour' },
    links: [{ kind: 'rival', with: 'thibaut' }, { kind: 'rival', with: 'ermengarde' }] },
  { id: 'thibaut', name: 'Thibaut', cls: 'garde', look: { skin: 'brune', hair: 'noir' }, gold: 4,
    attrs: { maison: 'maison_caserne', poste: 'porte-nuit' },
    links: [{ kind: 'rival', with: 'roland' }] },
  { id: 'colin', name: 'Colin', cls: 'garde', look: { skin: 'pale', hair: 'blond' }, young: true, gold: 2,
    attrs: { maison: 'maison_caserne' },
    links: [{ kind: 'neveu', with: 'fulbert' }] },

  { id: 'mahaut', name: 'Mahaut', cls: 'fermier', look: { skin: 'doree', hair: 'roux' }, fem: true, gold: 12,
    attrs: { maison: 'maison_herboristerie', travail: 'champs' },
    links: [{ kind: 'epoux', with: 'arnaud' }, { kind: 'parent', with: 'perrin' }] },
  { id: 'perrin', name: 'Perrin', cls: 'bucheron', look: { skin: 'doree', hair: 'roux' }, young: true, gold: 2,
    attrs: { maison: 'maison_herboristerie', travail: 'foret' },
    links: [{ kind: 'enfant', with: 'mahaut' }, { kind: 'enfant', with: 'arnaud' }] },
  { id: 'gervais', name: 'Gervais', cls: 'fermier', look: { skin: 'claire', hair: 'brun', beard: true }, gold: 15,
    attrs: { maison: 'maison_taverne', travail: 'champs' },
    links: [{ kind: 'epoux', with: 'aude' }] },

  { id: 'berthe', name: 'Berthe', cls: 'fermier', look: { skin: 'claire', hair: 'chatain' }, fem: true, gold: 3,
    attrs: { maison: 'maison_baudouin', travail: 'champs' },
    links: [{ kind: 'epoux', with: 'baudouin' }] },
  { id: 'josse', name: 'Josse', cls: 'fermier', look: { skin: 'mate', hair: 'brun', beard: true }, gold: 10,
    attrs: { maison: 'ferme_josse', travail: 'champs' },
    links: [{ kind: 'epoux', with: 'guillemette' }, { kind: 'rival', with: 'raoul' }] },
  { id: 'guillemette', name: 'Guillemette', cls: 'fermier', look: { skin: 'mate', hair: 'blond' }, fem: true, gold: 3,
    attrs: { maison: 'ferme_josse', travail: 'champs' },
    links: [{ kind: 'epoux', with: 'josse' }] },
  { id: 'raoul', name: 'Raoul', cls: 'fermier', look: { skin: 'claire', hair: 'noir', beard: true }, gold: 8,
    attrs: { maison: 'ferme_raoul', travail: 'champs' },
    links: [{ kind: 'rival', with: 'josse' }] },
  { id: 'arnaud', name: 'Arnaud', cls: 'bucheron', look: { skin: 'brune', hair: 'brun', beard: true }, gold: 4,
    attrs: { maison: 'maison_herboristerie', travail: 'foret' },
    links: [{ kind: 'epoux', with: 'mahaut' }, { kind: 'parent', with: 'perrin' }] },
  { id: 'enguerrand', name: 'Enguerrand', cls: 'bucheron', look: { skin: 'pale', hair: 'blond', beard: true }, gold: 8,
    attrs: { maison: 'cabane_enguerrand', travail: 'foret' },
    links: [{ kind: 'ami', with: 'gautier' }] },
  { id: 'aude', name: 'Aude', cls: 'saunier', look: { skin: 'claire', hair: 'chatain' }, fem: true, gold: 4,
    attrs: { maison: 'maison_taverne', travail: 'marais_salants' },
    links: [{ kind: 'epoux', with: 'gervais' }, { kind: 'frere', with: 'fulbert' }] },
  { id: 'fulbert', name: 'Fulbert', cls: 'saunier', look: { skin: 'doree', hair: 'blanc', beard: true }, gold: 8,
    attrs: { maison: 'cabane_fulbert', travail: 'marais_salants' },
    links: [{ kind: 'frere', with: 'aude' }, { kind: 'oncle', with: 'colin' }] },

  { id: 'ysengrin', name: 'Ysengrin', cls: 'marchand', look: { skin: 'mate', hair: 'noir', beard: true }, gold: 80,
    attrs: { maison: 'sortie_est', travail: 'marche' } },
];

/**
 * Les équipes : trois personnes qui s'apprécient d'emblée (avis de départ élevé : elles se défendent
 * l'une l'autre au procès, et ne croient pas facilement du mal l'une de l'autre).
 */
export const TEAMS: { name: string; members: string[] }[] = [
  { name: 'la couronne', members: ['aldric', 'isaure', 'ermengarde'] },
  { name: 'la caserne', members: ['hugo', 'gautier', 'colin'] },
  { name: 'la taverne', members: ['gervais', 'aude', 'fulbert'] },
  { name: 'les champs', members: ['josse', 'guillemette', 'berthe'] },
  { name: 'le bois', members: ['mahaut', 'arnaud', 'perrin'] },
  { name: 'les rudes', members: ['raoul', 'roland', 'enguerrand'] },
];

/** Les passerelles entre équipes (un couple, une amitié, un oncle…) : on s'apprécie, sans plus. */
export const BRIDGES: [string, string][] = [
  ['ermengarde', 'hugo'], ['baudouin', 'berthe'], ['baudouin', 'aldric'],
  ['gautier', 'enguerrand'], ['fulbert', 'colin'], ['thibaut', 'hugo'],
];

/** `a` et `b` sont-ils de la même équipe ? */
export function sameTeam(a: string, b: string): boolean {
  return TEAMS.some((t) => t.members.includes(a) && t.members.includes(b));
}

/** Une passerelle relie-t-elle `a` et `b` ? */
export function bridged(a: string, b: string): boolean {
  return BRIDGES.some(([x, y]) => (x === a && y === b) || (x === b && y === a));
}

/** Les charges au début de la partie : qui tient quelle fonction. */
export const START_CHARGES: Charges = {
  roi: 'aldric',
  capitaine: 'hugo',
  collecteur: 'ermengarde',
  tavernier: 'gervais',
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

/** L'apparence d'un personnage : la sienne, ou une tirée de son identifiant (stable, sans hasard). */
export function appearanceOf(id: string, maison: string): { skin: number; hair: number; long: boolean; beard: boolean; belt?: number; fem: boolean } {
  const def = VILLAGERS.find((v) => v.id === id);
  let h = 0;
  for (const ch of id) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  const pick = <T,>(list: T[], salt: number) => list[(h >>> salt) % list.length];
  const skin = SKINS[def?.look?.skin ?? pick(Object.keys(SKINS) as Skin[], 3)];
  const hair = HAIRS[def?.look?.hair ?? pick(Object.keys(HAIRS) as Hair[], 7)];
  const fem = !!def?.fem;
  const beard = def ? !!def.look?.beard : !fem && (h & 1) === 1;
  let belt = HOUSE_COLORS[maison];
  if (belt === undefined && maison !== 'plage') belt = 0x404040 + ((h % 0x7f) << 16) + ((h >> 8) % 0x7f << 8);
  return { skin, hair, long: fem, beard, belt, fem };
}
