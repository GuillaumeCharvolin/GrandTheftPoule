// Le cachot (décidé, 22/12 : « on se fait assommer et la seconde d'après on sort de prison ») : une cellule commune dans chaque caserne
// (près du feu, dans un camp de bandits). Qui est arrêté (par un garde) ou fait prisonnier (dans un raid) y est **emmené à pied** par qui
// l'a pris ; inconscient, il est porté (il le reste jusqu'au cachot). Le joueur comme les PNJ : la même escorte, la même cellule, où l'on
// peut se parler. Si l'escorte tombe en route, le prisonnier est libre.
import { caserneDe } from './lieux';
import { confier } from './cerveau';
import type { Monde } from './monde';
import type { Pt } from './geo';
import type { Habitant } from './habitants';
import type { Fiche, Prison } from './fiche';
import { REGLAGES } from './reglages';
import { pronom } from './mots';
import { noter, saisir } from './loi';

const D = () => REGLAGES.dureeJournee;
/** Le point de la cellule : le milieu de la caserne du royaume ; dans un camp, près du feu. */
export function cachotDe(m: Monde, chez: string): Pt {
  if (chez.startsWith('camp_')) { const feu = m.terrain.decors.find((d) => d.type === 'feu' && d.carte === chez); if (feu) return m.societe.placeur.praticable([feu.x, feu.y + 0.6], 3); }
  const b = m.terrain.batiments.find((x) => x.ref === caserneDe(chez));
  return b ? m.societe.placeur.praticable([b.x, b.y], 2) : [m.joueur.x, m.joueur.y];
}
/** Le prochain matin (l'heure de sortie du cachot). */
export function auMatin(t: number): number {
  const h = (REGLAGES.loi.sortieCachot / 24) * D();
  const debut = Math.floor(t / D()) * D() + h;
  return debut > t ? debut : debut + D();
}

type Qui = Habitant | 'joueur';
const ficheDe = (m: Monde, q: Qui): Fiche => (q === 'joueur' ? m.joueur.fiche : q.fiche);
const posDe = (m: Monde, q: Qui): { x: number; y: number } => (q === 'joueur' ? m.joueur : q);
const nomDe = (q: Qui): string => (q === 'joueur' ? 'le naufragé' : q.p.prenom);

/** Emmener quelqu'un au cachot de `chez` jusqu'à `jusqua` (`saisie` : on lui prendra ce qu'il porte en arrivant). */
export function emmener(m: Monde, par: Qui, qui: Qui, chez: string, jusqua: number, saisie: boolean): void {
  const p = posDe(m, par), idPar = par === 'joueur' ? 'joueur' : par.p.id;
  const pr: Prison = { chez, jusqua, ou: [p.x, p.y], escorte: idPar, saisie };
  ficheDe(m, qui).prisonnier = pr;
  if (par !== 'joueur') par.vie.mission = confier('cachot', cachotDe(m, chez), [0, 24], { activite: `emmène ${nomDe(qui)} au cachot (${chez})`, bulle: '⛓',
    raison: `Quand ${pronom(par.p)} a pris quelqu'un · Alors ${pronom(par.p)} l'emmène au cachot (${chez})` }, { loin: true });
  const idQui = qui === 'joueur' ? 'joueur' : qui.p.id;
  if (qui !== 'joueur') { qui.vie.mission = null; qui.eco.course = null; qui.vie.reaction = null; }
  else { m.joueur.recolte = null; m.joueur.dort = false; m.joueur.occupeJusqua = null; m.joueur.attend = false; m.joueur.occupation = null; }
  for (const h of m.habitants) if (h.vie.reaction?.cible === idQui) h.vie.reaction = null;
}

/** Arrivé au cachot (ou mis dedans directement) : dans la cellule. */
export function mettreEnCellule(m: Monde, qui: Qui, garde?: Habitant): void {
  const pr = ficheDe(m, qui).prisonnier;
  if (!pr) return;
  const c = cachotDe(m, pr.chez), pos = posDe(m, qui);
  pr.ou = c; pr.escorte = null; pos.x = c[0]; pos.y = c[1];
  if (qui !== 'joueur') { qui.chemin = []; return; }
  m.joueur.enHaut = null;
  const texte = `⛓ Te voici au cachot (${pr.chez}), jusqu'à ${REGLAGES.loi.sortieCachot} h${pr.jusqua - m.horloge.t > D() ? ` (dans ${Math.ceil((pr.jusqua - m.horloge.t) / D())} jours au plus)` : ''}.`;
  const pris = pr.saisie ? ` ${saisir(m, pr.chez, garde)}` : '';
  m.evenements.push(texte + pris);
  pr.saisie = false;
}

/** À chaque pas : le prisonnier suit qui l'emmène (porté s'il est inconscient : il le reste) ; arrivés, la cellule ; l'escorte tombe : libre. */
export function escortes(m: Monde): void {
  const t = m.horloge.t;
  const tous: Qui[] = [...m.habitants.filter((h) => !h.fiche.mort && h.fiche.prisonnier?.escorte), ...(m.joueur.fiche.prisonnier?.escorte && !m.joueur.fiche.mort ? ['joueur' as const] : [])];
  for (const q of tous) {
    const f = ficheDe(m, q), pr = f.prisonnier!;
    const x = pr.escorte === 'joueur' ? null : m.habitants.find((h) => h.p.id === pr.escorte);
    const ex = pr.escorte === 'joueur' ? m.joueur : x;
    const tombe = !ex || (x ? x.fiche.mort || (x.fiche.koJusqua !== null && t < x.fiche.koJusqua) || !!x.fiche.prisonnier : m.joueur.fiche.mort || m.joueur.fiche.koJusqua !== null || !!m.joueur.fiche.prisonnier);
    if (tombe || t >= pr.jusqua) {
      f.prisonnier = null; f.saufConduit = t + D() / 4;
      if (q === 'joueur') m.evenements.push(tombe ? '⛓ Ton escorte est tombée : tu es libre (et tu gardes ce que tu portes).' : '⛓ On te relâche avant même le cachot.');
      else noter(m, `${nomDe(q)} ${q.p.nom} est libre${tombe ? ' : son escorte est tombée en route' : ' (sa peine est finie)'}`);
      continue;
    }
    const c = cachotDe(m, pr.chez);
    if (Math.hypot(ex.x - c[0], ex.y - c[1]) < 1.2) {
      mettreEnCellule(m, q, x ?? undefined);
      if (x?.vie.mission?.sorte === 'cachot') x.vie.mission = null;
      continue;
    }
    pr.ou = [ex.x, ex.y];
    // Porté (inconscient) : il reste sur les épaules de son escorte, et ne revient pas à lui en route. Le joueur, même éveillé (il s'est
    // rendu), est conduit : il suit son escorte.
    const ko = f.koJusqua !== null && t < f.koJusqua;
    if (ko) f.koJusqua = Math.max(f.koJusqua!, t + 1);
    if (ko || q === 'joueur') { const pos = posDe(m, q); pos.x = ex.x; pos.y = ex.y; }
  }
  // Plus personne à emmener : l'escorte lâche sa mission.
  for (const h of m.habitants) if (h.vie.mission?.sorte === 'cachot' && !emmene(m, h.p.id)) h.vie.mission = null;
}
const emmene = (m: Monde, id: string): boolean => m.habitants.some((y) => !y.fiche.mort && y.fiche.prisonnier?.escorte === id) || m.joueur.fiche.prisonnier?.escorte === id;

/** Le joueur est-il dans la cellule (arrivé, pas encore libre) ? */
export const enCellule = (m: Monde): boolean => !!m.joueur.fiche.prisonnier && !m.joueur.fiche.prisonnier.escorte;
