// Les réserves (T35, décidé : « oui, tous ») : l'or et les objets qu'un lieu garde — le trésor d'un royaume (au siège), la caisse et la
// réserve d'une boutique, l'armurerie de la caserne. Elles sont au fond du bâtiment ; on les fouille comme le coffre d'une maison
// (rien à distance : il faut y être) : c'est un vol si on le voit, un dormeur tout près se réveille, et un lieu fermé se crochète.
import type { Boutique } from './economie';
import type { Pt } from './geo';
import type { Monde } from './monde';
import type { BatimentPose } from './terrain';
import { ajouter, place, type IdObjet } from './objets';
import { caserneDe, siegeDe } from './lieux';
import { crime } from './loi';
import { REGLAGES } from './reglages';
import { pluriel } from './mots';

export interface Reserve {
  nom: string; point: Pt; batiment: BatimentPose;
  /** Ce qu'elle garde : la caisse et le stock d'une boutique (l'armurerie en est une), ou le trésor d'un royaume. */
  boutique?: Boutique; royaume?: string;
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
    if (bat) r.push({ nom: b.armurerie ? b.nom.replace(/^L'armurerie/, "l'armurerie") : `la caisse et la réserve (${b.nom})`, point: fondDe(bat), batiment: bat, boutique: b });
  }
  for (const royaume of Object.keys(m.economie.tresors)) {
    const ref = siegeDe(royaume), bat = ref ? m.terrain.batiments.find((x) => x.ref === ref) : undefined;
    if (bat) r.push({ nom: `le trésor (${bat.nom.replace(/ \(.*\)$/, '')})`, point: fondDe(bat), batiment: bat, royaume });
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

const oeufsDe = (r: Reserve, m: Monde): number => (r.boutique ? r.boutique.caisse : m.economie.tresors[r.royaume!] ?? 0);

/** Ce que E ferait à la réserve (pour l'écran). */
export function texteReserve(m: Monde, r: Reserve): string {
  const o = oeufsDe(r, m), objets = r.boutique ? Object.values(r.boutique.stock).reduce((a, n) => a + (n ?? 0), 0) : 0;
  const quoi = [o > 0 ? `${o} œufs d'or` : '', objets > 0 ? `${objets} objets` : ''].filter(Boolean).join(', ') || 'vide';
  return `E : fouiller ${r.nom} (${quoi}) — ce n’est pas à toi : un vol (un dormeur à côté se réveille)`;
}

/** E à la réserve : on prend l'or, puis ce qui tient dans son sac ; c'est un vol, si on le voit (comme le coffre d'une maison). */
export function fouillerReserve(m: Monde, r: Reserve): string {
  const j = m.joueur;
  let oeufs = 0, objets = 0;
  if (r.boutique) {
    oeufs = r.boutique.caisse; r.boutique.caisse = 0;
    for (const [id, n] of Object.entries(r.boutique.stock) as [IdObjet, number][]) {
      const k = Math.min(n ?? 0, place(j.fiche.sac, id));
      if (k <= 0) continue;
      r.boutique.stock[id] = n - k; ajouter(j.fiche.sac, id, k); objets += k;
    }
  } else {
    oeufs = m.economie.tresors[r.royaume!] ?? 0; m.economie.tresors[r.royaume!] = 0;
  }
  j.fiche.bourse += oeufs;
  const { vu } = crime(m, 'joueur', 'vol', [j.x, j.y], undefined, REGLAGES.loi.reveil);
  const pris = [oeufs ? `${oeufs} œufs d'or` : '', objets ? `${objets} ${pluriel('objet', objets)}` : ''].filter(Boolean).join(' et ');
  return `Tu fouilles ${r.nom} : ${pris || (j.fiche.sac.cases.some((c) => !c) ? 'rien' : 'rien (ton sac est plein)')}.${vu ? " On t'a vu !" : " Personne ne t'a vu."}`;
}
