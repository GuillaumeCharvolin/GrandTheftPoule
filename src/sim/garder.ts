// Ce qu'on garde (le gros lot, 24/12 : une seule règle, pour les gens comme pour les coffres) : on garde ce dont on a besoin, le reste est
// en trop — on peut le vendre, le ranger, le porter au coffre commun. Avant, chaque endroit avait sa liste (ce qu'on vend de la main à la
// main, ce qui encombre, ce qu'on range chez soi, ce qu'une boutique livre au marché).
//  · quelqu'un : ses repas, son outil, son épée, ce qu'il porte pour un autre (une commande, un chantier), la poule ;
//  · une boutique : les matières de ses recettes, et de quoi servir ses clients ; · l'armurerie : ses épées ;
//  · un camp : à manger pour les siens, et une épée pour chacun de ceux qui n'en ont pas.
import { besoinDe, type Boutique } from './economie';
import type { Fiche } from './fiche';
import type { Habitant } from './habitants';
import { compter, OBJETS, PALIER_OUTIL, type IdObjet } from './objets';
import { PRIX_BASE } from './production';
import { REGLAGES } from './reglages';
import { a } from './traits';

/** Ce qu'on garde : des repas (les plus nourrissants d'abord), et tant de chaque chose. */
interface Besoins { repas: number; de: (id: IdObjet) => number }

/** Ce qui est en trop, une fois mis de côté ce qu'on garde. */
export function enTrop(liste: [IdObjet, number][], b: Besoins): [IdObjet, number][] {
  const n = new Map<IdObjet, number>();
  for (const [id, k] of liste) n.set(id, (n.get(id) ?? 0) + k);
  for (const [id, k] of n) n.set(id, k - b.de(id));
  let repas = b.repas;
  for (const id of [...n.keys()].filter((x) => OBJETS[x].sorte === 'nourriture' && x !== 'biere').sort((x, y) => (OBJETS[y].nourrit ?? 0) - (OBJETS[x].nourrit ?? 0))) {
    const k = Math.min(repas, Math.max(0, n.get(id)!)); n.set(id, n.get(id)! - k); repas -= k;
  }
  return [...n].filter(([, k]) => k > 0);
}

/** Ce qu'on porte pour un autre (une commande à livrer, les matières d'un chantier, ce qu'on livre pour sa boutique) : on ne le vend pas, on ne le range pas. */
export const pourUnAutre = (h: Habitant, id: IdObjet): boolean => id === h.vie.commande?.objet || (h.vie.chantier?.rapporte[id] ?? 0) > 0 || (h.eco.livre?.objets[id] ?? 0) > 0;

/** Ce que quelqu'un a en trop sur lui (`pourAutrui` : ce qu'il porte pour un autre). */
export function enTropDe(f: Fiche, pourAutrui: (id: IdObjet) => boolean): [IdObjet, number][] {
  return enTrop(f.sac.cases.filter((c): c is NonNullable<typeof c> => !!c).map((c) => [c.id, c.n]), {
    repas: REGLAGES.deLaMain.repasGardes + (a(f.traits, 'a connu la faim') ? REGLAGES.traits.reserveFaim : 0),
    de: (id) => (id === 'poule' || PALIER_OUTIL[id] !== undefined || pourAutrui(id) ? Infinity : id === 'arme' ? 1 : 0),
  });
}
export const enTropSur = (h: Habitant): [IdObjet, number][] => enTropDe(h.fiche, (id) => pourUnAutre(h, id));

/** Ce qu'une boutique (ou un camp) a en trop dans sa réserve. */
export function enTropDans(b: Boutique): [IdObjet, number][] {
  const stock = (Object.entries(b.stock) as [IdObjet, number][]).filter(([, n]) => n > 0);
  if (b.camp) {
    const siens = b.tenanciers.filter((h) => !h.fiche.mort), sansEpee = siens.filter((h) => compter(h.fiche.sac, 'arme') === 0).length;
    return enTrop(stock, { repas: REGLAGES.deLaMain.repasGardes * siens.length, de: (id) => (id === 'arme' ? sansEpee : 0) });
  }
  // (Ce qu'elle fabrique : de quoi servir ses clients, une part de ce qu'elle peut garder ; ce qu'elle achète : ce dont elle a besoin.)
  return enTrop(stock, { repas: 0, de: (id) => Math.max(b.achete.includes(id) ? besoinDe(b, id) : 0, ...b.recettes.filter((r) => r.sortie === id).map((r) => Math.ceil(r.plafond * REGLAGES.economie.gardeDeCeQuElleFait))) });
}
export const valeurDe = (l: [IdObjet, number][]): number => l.reduce((s, [id, n]) => s + n * (PRIX_BASE[id] ?? 0), 0);
