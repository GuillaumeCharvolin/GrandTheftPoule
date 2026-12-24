// Les réserves (T35, décidé : « oui, tous ») : l'or et les objets qu'un lieu garde — le trésor d'un royaume (au siège), la caisse et la
// réserve d'une boutique, l'armurerie de la caserne. Elles sont au fond du bâtiment ; elles s'ouvrent comme tout contenant (`contenants.ts` :
// rien à distance, il faut y être) : à qui en a la charge, on y prend et on y pose ; sinon, y prendre est un vol, et un lieu fermé se crochète.
import type { Boutique } from './economie';
import type { Pt } from './geo';
import type { Monde } from './monde';
import type { BatimentPose } from './terrain';
import { caserneDe, siegeDe } from './lieux';
import { planDeCaserne } from './caserne';

export interface Reserve {
  /** (Le coffre d'un camp est dehors, près du feu : pas de bâtiment.) */
  nom: string; point: Pt; batiment?: BatimentPose;
  /** Ce qu'elle garde : la caisse et le stock d'une boutique (l'armurerie en est une), d'un camp ; ou le trésor d'un royaume (`royaume`). */
  boutique: Boutique; royaume?: string;
}

/** Le fond d'un bâtiment : du milieu, à l'opposé de la porte, d'un quart de sa profondeur (le coffre d'une maison, lui, est au milieu). */
export function fondDe(b: BatimentPose): Pt {
  const dx = b.x - b.porte[0], dy = b.y - b.porte[1], n = Math.hypot(dx, dy) || 1;
  const profondeur = (Math.abs(dx) / n) * b.w + (Math.abs(dy) / n) * b.h;
  return [b.x + (dx / n) * profondeur / 4, b.y + (dy / n) * profondeur / 4];
}

/** Le bâtiment où une boutique garde sa caisse : le sien (même nom de lieu), ou la caserne pour l'armurerie. Un étal en plein air n'en a pas. */
const batimentDe = (m: Monde, b: Boutique): BatimentPose | undefined => {
  if (b.marche || b.proprio || b.etalDuJoueur) return undefined;
  const ref = b.armurerie ? caserneDe(b.royaume) : b.id;
  return ref ? m.terrain.batiments.find((x) => x.ref === ref) : undefined;
};

/** Toutes les réserves de l'île. */
export function reserves(m: Monde): Reserve[] {
  const r: Reserve[] = [];
  for (const b of m.economie.boutiques) {
    const bat = batimentDe(m, b);
    if (bat) r.push({ nom: b.armurerie ? b.nom.replace(/^L'armurerie/, "l'armurerie") : `la caisse et la réserve (${b.nom})`, point: b.armurerie ? planDeCaserne(bat).armurerie : fondDe(bat), batiment: bat, boutique: b });
  }
  for (const b of m.economie.coffres) {
    const bat = b.camp ? undefined : m.terrain.batiments.find((x) => x.ref === siegeDe(b.royaume));
    r.push({ nom: b.nom, point: b.point, batiment: bat, boutique: b, ...(b.camp ? {} : { royaume: b.royaume }) });
  }
  return r;
}

/** Un bâtiment qui garde une réserve (il ferme comme une maison). */
export const gardeUneReserve = (m: Monde, b: BatimentPose): boolean => reserves(m).some((r) => r.batiment === b);

/** La réserve devant soi. */
export function reserveIci(m: Monde): Reserve | null {
  const j = m.joueur;
  return reserves(m).find((r) => Math.hypot(r.point[0] - j.x, r.point[1] - j.y) < 0.4) ?? null;
}
