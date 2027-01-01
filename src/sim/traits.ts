// Les traits : un mot qui change une règle déjà écrite. On l'a ou on ne l'a pas ; il ne se perd pas.
// Familles : le métier (habile, élevé chez des…), le caractère (des paires de contraires), le corps, l'histoire (au passé).
import { metierDe } from './capacites';
import { pluriel } from './mots';
import { hash } from './geo';
import { REGLAGES } from './reglages';

/** Les paires de contraires du caractère (décidé). */
export const CARACTERES: [string, string][] = [
  ['travailleur', 'paresseux'], ['économe', 'dépensier'], ['courageux', 'peureux'], ['honnête', 'sans scrupules'],
  ['sociable', 'solitaire'], ['ambitieux', 'casanier'], ['gourmand', 'sobre'],
];
const CORPS: [string, string][] = [['fort', 'frêle']];
/** Les métiers où l'on devient habile par la pratique. */
export const METIERS = ['fermier', 'bûcheron', 'carrier', 'mineur', 'berger', 'pêcheur', 'herboriste', 'meunier', 'tisserand', 'outilleur', 'armurier', 'marchand', 'tavernier'];


/** Le nom d'un trait, tel qu'on le lit (« habile pêcheur », « élevé chez des bergers »). */
export function nomTrait(t: string, genre: 'H' | 'F' = 'H'): string {
  const f = genre === 'F';
  if (t.startsWith('habile:')) return `habile ${t.slice(7)}`;
  if (t.startsWith('élevé:')) return `${f ? 'élevée' : 'élevé'} chez des ${pluriel(t.slice(6))}`;
  if (!f) return t;
  const FEM: Record<string, string> = {
    travailleur: 'travailleuse', paresseux: 'paresseuse', 'économe': 'économe', 'dépensier': 'dépensière', courageux: 'courageuse', peureux: 'peureuse',
    voleur: 'voleuse', 'honnête': 'honnête', sociable: 'sociable', solitaire: 'solitaire', ambitieux: 'ambitieuse', casanier: 'casanière', gourmand: 'gourmande',
    sobre: 'sobre', fort: 'forte', 'frêle': 'frêle', vieux: 'vieille', 'a été ruiné': 'a été ruinée',
  };
  return FEM[t] ?? t;
}

/** Ce que change un trait, en une ligne (décidé : le carnet le dit ; « une raison en une phrase »). */
export function effetTrait(t: string): string {
  if (t.startsWith('habile:')) return `produit plus, et compte beaucoup pour une place de ${t.slice(7)}`;
  if (t.startsWith('élevé:')) return `un petit avantage pour une place de ${t.slice(6)}, et l'on y devient habile plus vite`;
  const E: Record<string, string> = {
    travailleur: 'produit plus', paresseux: 'produit moins',
    'économe': "ne boit pas sa paie ; achète une maison plus tôt", 'dépensier': 'boit sa paie ; met plus longtemps à acheter une maison',
    courageux: 'tient tête aux monstres et aux bandits, supporte mieux la peur de garder la poule', peureux: 'fuit plutôt que de se battre, et garde mal la poule',
    'honnête': 'résiste longtemps à la misère avant de rejoindre les bandits', 'sans scrupules': 'rejoint plus vite les bandits quand la misère dure',
    sociable: "se lie plus vite, et apprécie un peu tout le monde", solitaire: 'se lie lentement',
    ambitieux: 'vise les meilleures places', casanier: 'ne quitte jamais son royaume',
    gourmand: 'mange plus', sobre: 'mange moins',
    fort: 'plus de vie, frappe plus fort, tient tête aux monstres', 'frêle': 'moins de vie',
    vieux: 'produit un peu moins',
    'a connu la faim': 'garde toujours des réserves de nourriture', 'a été ruiné': 'en garde le souvenir',
    'a été bandit': 'les gardes s’en méfient, les bandits l’apprécient', 'a été garde': 'les gardes l’apprécient, les bandits s’en méfient',
    noble: 'peut être nommé chevalier ou intendant, vote à la mort du roi et peut être élu ; ses enfants le seront aussi si c’est leur père',
    voleur: 'les bandits l’apprécient ; les gardes et les gens honnêtes s’en méfient', 'a perdu son conjoint': 'se remet difficilement en couple',
  };
  return E[t] ?? '';
}

export const a = (traits: string[] | undefined, t: string): boolean => !!traits?.includes(t);
/** Le contraire d'un trait de caractère ou de corps (ou rien). */
function contraire(t: string): string | null {
  for (const [x, y] of [...CARACTERES, ...CORPS]) { if (t === x) return y; if (t === y) return x; }
  return null;
}
export function ajouterTrait(traits: string[], t: string): boolean {
  if (traits.includes(t)) return false;
  const c = contraire(t);
  if (c && traits.includes(c)) return false; // on ne peut pas être les deux
  traits.push(t);
  return true;
}

/** On quitte un rôle qui marque : il reste ce qu'on a été (décidé : « a été bandit » ; 24/12 : « a été garde »). */
export function quitterLeRole(traits: string[], role: string): void {
  const metier = metierDe(role);
  if (metier === 'garde' || metier === 'bandit') ajouterTrait(traits, `a été ${metier}`);
}
/** Un vol de plus (décidé, 24/12 ; la même règle pour tous : une bourse, un coffre, un butin) : au bout de quelques-uns, on est connu comme
 *  voleur. Rend ce qu'on en dit au joueur (l'avertir la fois d'avant). */
export function unVolDePlus(f: { traits: string[]; vols?: number }): string {
  if (f.traits.includes('voleur')) return '';
  f.vols = (f.vols ?? 0) + 1;
  if (f.vols >= REGLAGES.traits.voleurApres) { ajouterTrait(f.traits, 'voleur'); return ' Ta réputation est faite : tu es un voleur (les bandits aiment ça ; les gardes et les gens honnêtes, non).'; }
  return f.vols === REGLAGES.traits.voleurApres - 1 ? ' ⚠ Encore un vol, et l\'on te connaîtra comme voleur.' : '';
}

/** Les traits de naissance (décidé : un ou deux traits de caractère, un trait de corps parfois, au hasard, souvent ceux d'un parent ;
 *  plus « élevé chez des [métier d'un parent] »). `tirage` : un nombre entre 0 et 1, à chaque appel. */
export function traitsDeNaissance(tirage: () => number, parents: { traits: string[]; role: string }[] = []): string[] {
  const t: string[] = [];
  const herites = parents.flatMap((p) => p.traits.filter((x) => CARACTERES.some(([a, b]) => a === x || b === x)));
  const n = tirage() < 0.5 ? 1 : 2;
  for (let k = 0; k < n; k++) {
    if (herites.length && tirage() < REGLAGES.traits.heritage) ajouterTrait(t, herites[Math.floor(tirage() * herites.length)]);
    else { const [x, y] = CARACTERES[Math.floor(tirage() * CARACTERES.length)]; ajouterTrait(t, tirage() < 0.5 ? x : y); }
  }
  if (tirage() < REGLAGES.traits.corps) { const [x, y] = CORPS[0]; ajouterTrait(t, tirage() < 0.5 ? x : y); }
  const metier = parents.map((p) => p.role).find((r) => METIERS.includes(r));
  if (metier) ajouterTrait(t, `élevé:${metier}`);
  return t;
}

/** Les traits des habitants du départ (les données n'en disent rien : on les tire, toujours les mêmes pour une personne). */
export function traitsDuDepart(id: string, age: number, role: string, rolesDesParents: string[]): string[] {
  let k = 0;
  const tirage = () => hash(id.length * 3.1 + k * 7.7, id.charCodeAt(k++ % id.length) * 1.3 + k);
  const t = traitsDeNaissance(tirage, rolesDesParents.map((r) => ({ traits: [], role: r })));
  // Un adulte qui fait son métier depuis longtemps y est souvent habile.
  if (METIERS.includes(role) && age >= 25 && tirage() < REGLAGES.traits.habilesAuDepart) ajouterTrait(t, `habile:${role}`);
  if (age >= REGLAGES.vie.ageVieux) ajouterTrait(t, 'vieux');
  // (La cour du départ est noble, l'intendant aussi.)
  if (['roi', 'chevalier', 'intendant'].includes(role)) ajouterTrait(t, 'noble');
  return t;
}

/** Ce que les traits font au travail (la récolte, la transformation) : habile, travailleur, paresseux, vieux. */
export function facteurTravail(traits: string[], role: string): number {
  const T = REGLAGES.traits;
  let f = 1;
  if (a(traits, `habile:${role}`)) f *= T.habile;
  if (a(traits, 'travailleur')) f *= T.travailleur;
  if (a(traits, 'paresseux')) f *= T.paresseux;
  if (a(traits, 'vieux')) f *= T.vieux;
  return f;
}

/** Ce que les traits font à la faim : gourmand, sobre. */
export const facteurFaim = (traits: string[]): number => (a(traits, 'gourmand') ? REGLAGES.traits.gourmand : a(traits, 'sobre') ? REGLAGES.traits.sobre : 1);

/** La pratique : des heures de travail dans un métier ; au bout d'un moment, on y devient habile (plus vite si l'on y a été élevé). Rend le trait gagné. */
export function pratiquer(traits: string[], pratique: Record<string, number>, role: string, heures: number): string | null {
  if (!METIERS.includes(role) || a(traits, `habile:${role}`)) return null;
  pratique[role] = (pratique[role] ?? 0) + heures;
  const seuil = REGLAGES.traits.habileApres * (a(traits, `élevé:${role}`) ? REGLAGES.traits.eleveRaccourcit : 1);
  if (pratique[role] < seuil) return null;
  ajouterTrait(traits, `habile:${role}`);
  return `habile:${role}`;
}
