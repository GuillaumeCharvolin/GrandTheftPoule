// Les dépôts (après les tests de la V2, décidé : « quelqu'un possède des objets et les organise lui-même ») : des objets et des œufs
// posés en un lieu, qui appartiennent à quelqu'un. La tombe : à sa mort, tout ce qu'on portait reste là où l'on est tombé ; c'est à
// l'héritier, qui vient le chercher. Le coffre de la maison (décidé, S4 : il grandit avec le stade) : on y range ce qui ne sert pas
// quand on est chez soi, on y reprend de quoi vendre quand on manque d'argent.
import type { Pt } from './geo';
import { ajouter, OBJETS, PALIER_OUTIL, place, retirer, compter, type IdObjet, type Sac } from './objets';
import { REGLAGES } from './reglages';

export interface Depot {
  n: number; sorte: 'tombe' | 'coffre' | 'butin'; nom: string; point: Pt; sac: Sac; bourse: number;
  /** À qui il est : un habitant, « joueur », « royaume:… », ou personne (alors, qui le trouve le prend). */
  proprietaire: string | null;
  /** Le coffre d'une maison (son id). */
  maison?: string;
  /** Qui est parti le chercher (pour le royaume : un intendant). */
  vaChercher?: string;
  /** Celui qui l'a laissé là (la poule abandonnée : il ne la reprend pas). */
  laissePar?: string;
}
export interface Depots { liste: Depot[]; prochain: number }
export const nouveauxDepots = (): Depots => ({ liste: [], prochain: 1 });

const D = REGLAGES.depots;
const sacDe = (cases: number): Sac => ({ taille: 'sac_marchand', cases: Array(cases).fill(null) });
const OUTIL_DU_PALIER: IdObjet[] = ['outil', 'outil', 'outil_pierre', 'outil_fer'];

/** Une tombe, là où quelqu'un est tombé : sa bourse, son sac, son outil. */
export function tombe(ds: Depots, point: Pt, nom: string, proprietaire: string | null, e: { sac: Sac; bourse: number; outil: { palier: number } }): Depot {
  const d: Depot = { n: ds.prochain++, sorte: 'tombe', nom: `la tombe de ${nom}`, point, sac: sacDe(D.tombe), bourse: e.bourse, proprietaire };
  e.bourse = 0;
  for (const c of e.sac.cases) if (c) ajouter(d.sac, c.id, c.n);
  e.sac.cases.fill(null);
  if (e.outil.palier > 0) { ajouter(d.sac, OUTIL_DU_PALIER[e.outil.palier], 1); e.outil.palier = 0; }
  ds.liste.push(d);
  return d;
}

/** Le coffre d'une maison (créé la première fois qu'on y range) : sa taille suit le stade de la maison. */
export function coffreDe(ds: Depots, maison: string, stade: number, point: Pt, proprietaire: string | null): Depot {
  let d = ds.liste.find((x) => x.sorte === 'coffre' && x.maison === maison);
  const cases = D.coffre[Math.min(3, Math.max(0, stade))];
  if (!d) { d = { n: ds.prochain++, sorte: 'coffre', nom: 'le coffre de la maison', point, sac: sacDe(cases), bourse: 0, proprietaire, maison }; ds.liste.push(d); }
  else if (d.sac.cases.length < cases) d.sac.cases.push(...Array(cases - d.sac.cases.length).fill(null));
  d.proprietaire = proprietaire;
  return d;
}

/** Prendre dans un dépôt : les œufs, puis ce qui tient dans le sac (la nourriture d'abord), en gardant une case libre si demandé.
 *  Rend ce qui a été pris. Un dépôt vide (pas un coffre) disparaît. */
export function prendre(ds: Depots, d: Depot, sac: Sac, bourse: { bourse: number }, garderUneCase = true, filtre: (id: IdObjet) => boolean = () => true): { oeufs: number; objets: number } {
  const oeufs = d.bourse; bourse.bourse += oeufs; d.bourse = 0;
  let objets = 0;
  const ordre = d.sac.cases.filter((c): c is NonNullable<typeof c> => !!c && filtre(c.id)).sort((a, b) => (OBJETS[b.id].sorte === 'nourriture' ? 1 : 0) - (OBJETS[a.id].sorte === 'nourriture' ? 1 : 0));
  for (const c of ordre) {
    const libres = sac.cases.filter((x) => !x).length;
    if (garderUneCase && libres <= 1 && !sac.cases.some((x) => x?.id === c.id)) continue;
    const k = Math.min(c.n, place(sac, c.id));
    if (k <= 0) continue;
    retirer(d.sac, c.id, k); ajouter(sac, c.id, k); objets += k;
  }
  if (d.sorte !== 'coffre' && vide(d)) ds.liste.splice(ds.liste.indexOf(d), 1);
  return { oeufs, objets };
}
/** Ranger dans un dépôt ce qu'on porte et qui ne sert pas (le filtre dit quoi). Rend combien d'objets. */
export function ranger(d: Depot, sac: Sac, filtre: (id: IdObjet) => boolean): number {
  let n = 0;
  for (const c of [...sac.cases]) {
    if (!c || !filtre(c.id)) continue;
    const k = Math.min(c.n, place(d.sac, c.id));
    if (k <= 0) continue;
    retirer(sac, c.id, k); ajouter(d.sac, c.id, k); n += k;
  }
  return n;
}
export const vide = (d: Depot): boolean => d.bourse <= 0 && !d.sac.cases.some(Boolean);
export const contient = (d: Depot, id: IdObjet): number => compter(d.sac, id);
/** Le palier d'un outil rangé comme objet (0 si ce n'en est pas un). */
export const palierDeLObjet = (id: IdObjet): number => PALIER_OUTIL[id] ?? 0;

/** Les butins enterrés (déc. 2026, décidé) : de l'or enfoui dès le départ (il compte dans l'or de l'île), à personne : à qui le trouve
 *  et le déterre. La somme de chacun change avec la graine de la partie. */
export function enterrerLesButins(ds: Depots, points: Pt[], graine: number): void {
  const B = REGLAGES.butin;
  points.forEach((p, i) => {
    const k = Math.round(B.min + (B.max - B.min) * ((Math.sin((i + 1) * 12.9898 + graine * 78.233) * 43758.5453) % 1 + 1) % 1);
    ds.liste.push({ n: ds.prochain++, sorte: 'butin', nom: 'un butin enterré', point: p, sac: sacDe(1), bourse: k, proprietaire: null });
  });
}
