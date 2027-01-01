// À qui c'est (l'audit du jeu, déc. 2026 : « quand on est roi, prendre le trésor est un vol ») : une seule règle pour savoir si le joueur
// peut prendre ou poser quelque chose sans voler. Ce qui est à soi, à son conjoint (le foyer), à personne (qui le trouve le prend) ;
// ce qui est au royaume, à ceux qui en ont la charge (le roi : tout ; le capitaine : l'armurerie et les saisies ; le trésor : le roi seul, l'intendant n'y a que sa part, décidé 24/12) ;
// la caisse et le stock d'une boutique, à ceux qui y travaillent (décidé : le joueur y est un collègue des PNJ).
import type { Monde } from './monde';
import type { BatimentPose } from './terrain';
import type { Boutique } from './economie';
import { estCapitaine, estRoi, metierLibre } from './capacites';
import { maisonA } from './societe';

/** Ce que garde le royaume, et qui en a la charge. */
export type BienDuRoyaume = 'tresor' | 'armurerie' | 'saisies';

/** Le joueur a-t-il la charge de ce bien du royaume ? */
export function aLaCharge(m: Monde, royaume: string, bien: BienDuRoyaume): boolean {
  const pl = m.joueur.place?.place;
  if (!pl || pl.royaume !== royaume) return false;
  if (estRoi(pl)) return true;
  return estCapitaine(pl) && (bien === 'armurerie' || bien === 'saisies');
}

/** Est-ce au joueur (ou à son foyer) ? `proprietaire` : un habitant, « joueur », « royaume:… », ou personne. */
export function aMoi(m: Monde, proprietaire: string | null, bien: BienDuRoyaume = 'saisies'): boolean {
  if (proprietaire === null || proprietaire === 'joueur') return true;
  if (proprietaire === m.joueur.fiche.conjoint) return true;
  if (proprietaire.startsWith('royaume:')) return aLaCharge(m, proprietaire.slice(8), bien);
  return false;
}

const dansBat = (b: BatimentPose, x: number, y: number) => Math.abs(x - b.x) <= b.w / 2 && Math.abs(y - b.y) <= b.h / 2;

/** Le joueur travaille-t-il dans ce bâtiment (son poste y est) ? */
export const travailleDans = (m: Monde, b: BatimentPose): boolean => { const pl = m.joueur.place; return !!pl && dansBat(b, pl.point[0], pl.point[1]); };

/** La boutique où le joueur travaille (son poste est dans son bâtiment) ; un étal en plein air n'en est pas une. */
export function saBoutique(m: Monde): Boutique | null {
  const pl = m.joueur.place;
  // (Un garde posté dans une taverne n'en est pas le collègue : trouvé le 24/12.)
  if (!pl || !metierLibre(pl.place)) return null;
  for (const b of m.economie.boutiques) {
    if (b.marche || b.proprio || b.etalDuJoueur || b.armurerie) continue;
    const bat = m.terrain.batiments.find((x) => x.ref === b.id);
    if (bat && dansBat(bat, pl.point[0], pl.point[1])) return b;
  }
  return null;
}

/** Le foyer du joueur : sa maison, là où vit son conjoint, et le logement de fonction de sa place (le château du roi, la caserne…).
 *  On y dort, la porte en est ouverte pour lui. */
export function foyer(m: Monde): string[] {
  // (Là où vit son conjoint : sa maison, ou son logement de fonction, le château d'un noble.)
  const cj = m.joueur.fiche.conjoint ? m.habitants.find((h) => h.p.id === m.joueur.fiche.conjoint && !h.fiche.mort) : undefined;
  const refs = [maisonA(m.societe, 'joueur')?.id, cj ? maisonA(m.societe, cj.p.id)?.id ?? cj.p.maison : undefined, m.joueur.place?.place.logement ?? undefined];
  return refs.filter((x): x is string => !!x);
}
