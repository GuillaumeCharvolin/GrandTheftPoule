// La vue (décidé après les tests de la V1, en reprenant le MVP) : chacun regarde quelque part (une flèche au sol le montre).
// Le joueur voit autour de lui (l'écran, un peu agrandi) ; un PNJ voit un cercle DEVANT lui, dont il est le bord, et dont
// le diamètre est la moitié de la vue du joueur : rien dans son dos. Les murs et la roche coupent la vue.
// Trois portées (décidé) : réduite (la nuit, la forêt noire), normale, grande (les points de vue).
import { estGarde } from './capacites';
import type { Habitant } from './habitants';
import type { Monde } from './monde';
import { REGLAGES } from './reglages';
import { Sol, solA, type Terrain } from './terrain';
import { noirceurNuit } from './temps';
import { eclaire } from './lumieres';
import type { Pt } from './geo';

/** Ce qui coupe la vue : les murailles, les murs des maisons, la roche. */
const OPAQUE = new Set<number>([Sol.Mur, Sol.MurBat, Sol.Roc]);

/** La portée de vue en un point (le rayon de la vue du joueur ; celle d'un PNJ en est le diamètre). */
export function porteeIci(m: Monde, x: number, y: number): number {
  const P = REGLAGES.portee;
  const sombre = Math.max(noirceurNuit(m.horloge), solA(m.terrain, x, y) === Sol.ForetDense ? REGLAGES.foretNoire.noirceur : 0);
  // Un point de vue voit loin, de jour seulement (comme pour le joueur).
  if (sombre <= 0.3 && m.terrain.pointsDeVue.some((p) => Math.hypot(p.x - x, p.y - y) < REGLAGES.portees.pointDeVue)) return P.grande;
  // La nuit, dans la lumière (une lanterne, un brasero, un feu, le phare), on voit comme de jour (déc. 2026).
  return sombre > 0.3 && !eclaire(m.terrain, x, y) ? P.reduite : P.normale;
}

/** Rien entre deux points ne coupe la vue (on regarde la ligne pas à pas). */
export function aVue(t: Terrain, ax: number, ay: number, bx: number, by: number): boolean {
  const n = Math.ceil(Math.hypot(bx - ax, by - ay) / REGLAGES.vue.pas);
  for (let i = 1; i < n; i++) if (OPAQUE.has(solA(t, ax + ((bx - ax) * i) / n, ay + ((by - ay) * i) / n))) return false;
  return true;
}

/** À portée de main du joueur : assez près, et sans mur entre les deux (24/12 : une seule règle pour tout ce qu'on touche). */
export const aPortee = (m: Monde, p: Pt, d: number): boolean =>
  Math.hypot(p[0] - m.joueur.x, p[1] - m.joueur.y) < d && aVue(m.terrain, m.joueur.x, m.joueur.y, p[0], p[1]);

/** Le point est-il dans le cercle de vue devant `o` (diamètre `d`, `o` sur son bord) ? */
export function dansLeChamp(o: { x: number; y: number; regard: Pt }, d: number, x: number, y: number): boolean {
  const cx = o.x + (o.regard[0] * d) / 2, cy = o.y + (o.regard[1] * d) / 2;
  return Math.hypot(x - cx, y - cy) <= d / 2;
}

/** Dans un buisson épais : ce qu'il y a dedans (quelqu'un de caché) ne se voit que de tout près. */
export const dansUnBuisson = (t: Terrain, x: number, y: number): boolean =>
  t.decors.some((d) => d.type === 'cachette' && Math.hypot(d.x - x, d.y - y) < REGLAGES.vue.buisson);
/** Ce point se voit-il d'où l'on est, malgré un buisson ? (Caché dedans, on ne se voit qu'à moins de… : pour tous.) */
export const pasCache = (t: Terrain, de: { x: number; y: number }, x: number, y: number): boolean =>
  Math.hypot(x - de.x, y - de.y) < REGLAGES.vue.voirDansUnBuisson || !dansUnBuisson(t, x, y);

/** Un PNJ est-il en état de voir (éveillé, debout) ? */
export const peutVoir = (m: Monde, h: Habitant): boolean =>
  !h.fiche.mort && h.intention?.sorte !== 'dort' && !(h.fiche.koJusqua !== null && m.horloge.t < h.fiche.koJusqua);

/** Ce PNJ voit-il ce point ? (Après les tests de déc. 2026 :) la nuit, on ne voit que ce qui est éclairé (ou tout contre soi) ;
 *  en hauteur (une tour, un guet, un point de vue), on voit loin et par-dessus les murs, mais pas dans les maisons. */
export function pnjVoit(m: Monde, h: Habitant, x: number, y: number): boolean {
  if (!peutVoir(m, h) || !pasCache(m.terrain, h, x, y)) return false;
  const P = REGLAGES.portee, enHaut = m.terrain.pointsDeVue.some((p) => Math.hypot(p.x - h.x, p.y - h.y) < REGLAGES.portees.pointDeVue);
  const d = noirceurNuit(m.horloge) > 0.3 ? (eclaire(m.terrain, x, y) ? (enHaut ? P.grande : P.normale) : P.contact) : porteeIci(m, h.x, h.y);
  if (!dansLeChamp(h, d, x, y)) return false;
  // (Dans les maisons, non ; mais tout près de lui, dans sa propre tour, oui.)
  return enHaut ? solA(m.terrain, x, y) !== Sol.SolBat || Math.hypot(x - h.x, y - h.y) < 1 : aVue(m.terrain, h.x, h.y, x, y);
}

/** Voir ou sentir (T32, une seule règle pour réagir à ce qui arrive) : ce qu'on voit (à la portée de sa vue : loin du haut d'une tour),
 *  ou ce qui est tout près, même dans son dos. */
export const voitOuSent = (m: Monde, h: Habitant, x: number, y: number): boolean =>
  peutVoir(m, h) && (Math.hypot(x - h.x, y - h.y) < REGLAGES.portees.sentir || pnjVoit(m, h, x, y));

/** Le PNJ est-il pris de dos (ou sans défense : endormi, assommé) ? Il ne voit pas le joueur. */
/** Une direction (unité) à partir d'un déplacement ; garde l'ancienne si l'on ne bouge pas. */
export function versOu(ancien: Pt, dx: number, dy: number): Pt {
  const d = Math.hypot(dx, dy);
  return d > 1e-6 ? [dx / d, dy / d] : ancien;
}

/** Celui qui est devant le joueur, à portée de main (le cercle jaune) : le plus proche, ceux de devant d'abord. */
export function quiEstDevant(m: Monde, portee: number, devantSeulement = false): Habitant | null {
  const j = m.joueur;
  let best: Habitant | null = null, score = Infinity;
  for (const h of m.habitants) {
    if (h.fiche.mort) continue;
    const dx = h.x - j.x, dy = h.y - j.y, d = Math.hypot(dx, dy);
    if (d >= portee || (devantSeulement && d > 0.05 && dx * j.regard[0] + dy * j.regard[1] < 0)) continue;
    const s = d + (dx * j.regard[0] + dy * j.regard[1] < 0 ? portee : 0);
    if (s < score && aVue(m.terrain, j.x, j.y, h.x, h.y)) { score = s; best = h; }
  }
  return best;
}

/** Un garde en hauteur (une tour, un guet, un point de vue) qui voit le joueur (déc. 2026 : l'œil du HUD). */
export function gardeEnHauteurQuiVoit(m: Monde): Habitant | null {
  for (const h of m.habitants) {
    if (!estGarde(h.p) || !m.terrain.pointsDeVue.some((p) => Math.hypot(p.x - h.x, p.y - h.y) < REGLAGES.portees.pointDeVue)) continue;
    if (pnjVoit(m, h, m.joueur.x, m.joueur.y)) return h;
  }
  return null;
}
