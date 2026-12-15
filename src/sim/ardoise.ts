// L'ardoise des commandes (v0.6, S8, étape 1 : les commandes simples).
// Une commande, c'est le « Sinon » d'une décision qui existe déjà : quand une boutique veut se ravitailler et que
// personne ne vend ce qui lui manque dans le royaume, elle l'écrit sur l'ardoise de la taverne. N'importe qui peut la prendre
// (un journalier, le joueur), à la louée (7 h-8 h) ; on la lit toute la journée. Échue, elle revient mieux payée.
import type { Boutique, Economie } from './economie';
import type { Pt } from './geo';
import type { Habitant } from './habitants';
import { compter, OBJETS, retirer, type IdObjet, type Sac } from './objets';
import { REGLAGES } from './reglages';
import { PRIX_BASE, rendementALaMain } from './production';
import { besoinDe } from './economie';
import { RECOLTE_DU_SOL, type Terrain } from './terrain';
import type { Navigation } from './chemins';
import { endroitsALaMain } from './placeur';

/** Combien demande une petite commande : ce qu'on en récolte à la main en une journée de travail (au moins un). */
export const petiteCommande = (id: IdObjet): number =>
  Math.max(1, Math.floor(rendementALaMain(id) * REGLAGES.economie.palier[0] * REGLAGES.economie.besoins.heuresDeTravail * REGLAGES.ardoise.petite));

const A = REGLAGES.ardoise;

export interface Commande {
  id: number; royaume: string; boutique: Boutique; objet: IdObjet;
  /** Combien il en reste à livrer. */
  n: number;
  /** Le prix payé par objet livré (en œufs entiers). */
  prixUnite: number;
  /** Le dernier jour pour livrer. */
  echeance: number;
  /** Qui l'a prise : l'id d'un habitant, « joueur », ou personne. */
  preneur: string | null;
  /** Combien de fois elle est revenue (échue). */
  retours: number;
  raison: string;
  /** L'or mis de côté pour la payer (décidé, déc. 2026 : une boutique ne passe une commande qu'avec l'or pour la payer ; il quitte sa caisse
   *  pour sa réserve, où rien d'autre ne le dépense ; on est payé à la livraison sur cet or ; la commande retirée, il revient à la caisse). */
  reserve: number;
}

/** Mettre de côté de l'or de la caisse d'une boutique (sa réserve : il reste à elle, chez elle). */
function mettreDeCote(b: Boutique, k: number): void { b.caisse -= k; b.reserve = (b.reserve ?? 0) + k; }
/** Rendre à la caisse ce qui était mis de côté pour une commande. */
export function liberer(c: Commande): void { c.boutique.caisse += c.reserve; c.boutique.reserve = (c.boutique.reserve ?? 0) - c.reserve; c.reserve = 0; }
/** Retirer une commande de l'ardoise (son or revient à la caisse). */
export function retirerCommande(ar: Ardoise, c: Commande): void { liberer(c); const i = ar.commandes.indexOf(c); if (i >= 0) ar.commandes.splice(i, 1); }
export interface Ardoise { commandes: Commande[]; prochainId: number; journal: string[]; stats: { ecrites: number; livrees: number; echues: number }; ratesDuJoueur: string[] }

export const nouvelleArdoise = (): Ardoise => ({ commandes: [], prochainId: 1, journal: [], stats: { ecrites: 0, livrees: 0, echues: 0 }, ratesDuJoueur: [] });

/** Ce qu'on sait récolter à la main, là où c'est à qui veut (la même table que le journalier et le joueur : `RECOLTE_DU_SOL`). */
const A_LA_MAIN: IdObjet[] = [...new Set(RECOLTE_DU_SOL.filter((r) => r.sauvage).map((r) => r.objet))];

/** Les besoins deviennent des commandes (une seule par boutique et par objet) : ceux qui n'ont pas de vendeur dans le royaume ; et
 *  (décidé après les tests de déc. 2026, pour qu'on puisse commencer sans rien) **une boutique qui manque de ce qu'on récolte à la main**
 *  (sous la moitié de ce qu'il lui faut) **en demande un peu**, même si d'autres en vendent. */
export function ecrireCommandes(ar: Ardoise, eco: Economie, jour: number): void {
  for (const b of eco.boutiques) {
    if (b.marche || b.proprio || b.etalDuJoueur) continue;
    for (const id of b.achete) if (A_LA_MAIN.includes(id) && (b.stock[id] ?? 0) < besoinDe(b, id) / 2) eco.besoins.push({ boutique: b, objet: id, petite: true });
  }
  for (const b of eco.besoins.splice(0)) {
    if (ar.commandes.some((c) => c.boutique === b.boutique && c.objet === b.objet)) continue;
    const n = Math.min(b.petite ? petiteCommande(b.objet) : A.quantite, Math.max(0, besoinDe(b.boutique, b.objet) - (b.boutique.stock[b.objet] ?? 0)));
    const prixUnite = Math.max(1, Math.round(eco.prix[b.boutique.royaume]?.[b.objet] ?? PRIX_BASE[b.objet] ?? 1));
    if (n <= 0 || b.boutique.caisse < n * prixUnite) continue;
    mettreDeCote(b.boutique, n * prixUnite);
    ar.commandes.push({
      id: ar.prochainId++, royaume: b.boutique.royaume, boutique: b.boutique, objet: b.objet, n, prixUnite, echeance: jour + A.duree, preneur: null, retours: 0, reserve: n * prixUnite,
      raison: b.petite ? `Quand ${b.boutique.nom} manque de ${OBJETS[b.objet].nom} · Si ça se récolte à la main · Alors elle en demande un peu sur l'ardoise`
        : `Quand ${b.boutique.nom} veut se ravitailler · Si personne n'a de ${OBJETS[b.objet].nom} à vendre dans le royaume · Alors elle l'écrit sur l'ardoise`,
    });
    ar.stats.ecrites++;
    noter(ar, jour, `${b.boutique.nom} demande ${n} ${OBJETS[b.objet].nom} (${prixUnite} œufs d'or pièce)`);
  }
}

/** Une commande échue revient sur l'ardoise, mieux payée (décidé). */
export function echeances(ar: Ardoise, habitants: Habitant[], jour: number): void {
  for (const c of ar.commandes) {
    if (c.echeance >= jour) continue;
    const h = habitants.find((x) => x.p.id === c.preneur);
    if (h) h.vie.commande = null;
    if (c.preneur === 'joueur') ar.ratesDuJoueur.push(`ratée : ${c.n} ${OBJETS[c.objet].nom} pour ${c.boutique.nom} (pas livrée avant la fin du jour ${c.echeance})`);
    c.preneur = null; c.echeance = jour + A.duree; c.retours++;
    // Mieux payée, mais jamais au-delà de ce que le prix du jour peut atteindre (le plafond des prix).
    const plafond = Math.ceil((PRIX_BASE[c.objet] ?? c.prixUnite) * REGLAGES.economie.prixMax);
    // (Mieux payée seulement si la boutique peut mettre de côté la différence.)
    const prix = Math.max(c.prixUnite, Math.min(plafond, Math.ceil(c.prixUnite * (1 + A.mieuxPayee)))), plus = c.n * prix - c.reserve;
    if (plus <= c.boutique.caisse) { if (plus > 0) { mettreDeCote(c.boutique, plus); c.reserve += plus; } c.prixUnite = prix; }
    ar.stats.echues++;
    if (c.retours <= 3) noter(ar, jour, `la commande de ${c.boutique.nom} (${c.n} ${OBJETS[c.objet].nom}) revient sur l'ardoise : ${c.prixUnite} œufs d'or pièce`);
  }
  // (Une commande a toujours de quoi être payée : son or est mis de côté. Avant, une boutique à la caisse vide gardait ses commandes,
  // et l'on récoltait pour rien : trouvé par les joueurs automatiques, déc. 2026.)
}

/** On lâche sa commande (on a trouvé une place) : elle retourne sur l'ardoise ; et son chantier, sauf s'il y porte encore
 *  l'argent ou les matières : il les rapporte d'abord (le chantier le libère alors). */
export function abandonner(ar: Ardoise, h: Habitant): void {
  lacherLaCommande(ar, h);
  if (!portePourUnChantier(h)) h.vie.chantier = null;
}

/** Lâcher sa commande (pour un travail qui rapporte plus) : elle revient sur l'ardoise, libre ; ce qu'on a déjà récolté reste à soi. */
export function lacherLaCommande(ar: Ardoise, h: Habitant): void {
  const c = ar.commandes.find((x) => x.preneur === h.p.id);
  if (c) c.preneur = null;
  h.vie.commande = null;
}

/** L'ouvrier porte l'argent ou les matières d'un chantier : il les rapporte avant de prendre une autre place. */
export const portePourUnChantier = (h: Habitant): boolean => !!h.vie.chantier && (h.vie.chantier.porte > 0 || Object.values(h.vie.chantier.rapporte).some((n) => (n ?? 0) > 0));

/** Un journalier prend une commande qu'il sait remplir à la main : il ira récolter, puis livrer. */
export function prendreCommandePnj(ar: Ardoise, t: Terrain, nv: Navigation, h: Habitant, atteignable: (p: Pt) => boolean = () => true): Commande | null {
  const c = ar.commandes.find((x) => !x.preneur && x.royaume === h.p.royaume && A_LA_MAIN.includes(x.objet));
  if (!c) return null;
  c.preneur = h.p.id;
  h.vie.commande = { id: c.id, objet: c.objet, n: c.n, vers: c.boutique.point, ou: ouRecolter(t, nv, c.objet, [h.x, h.y], atteignable), nom: c.boutique.nom };
  return c;
}

/** Le joueur prend une commande (il peut en prendre plusieurs, décidé). */
export function prendreCommandeJoueur(ar: Ardoise, c: Commande): boolean {
  if (c.preneur || !ar.commandes.includes(c)) return false;
  c.preneur = 'joueur';
  return true;
}

/** Livrer (tout ou partie) : la boutique paie à la livraison, avec sa caisse. Rend combien ont été livrés. */
export function livrer(ar: Ardoise, c: Commande, sac: Sac, bourse: { bourse: number }, jour: number, qui: string): number {
  const n = Math.min(c.n, compter(sac, c.objet), Math.floor(c.reserve / c.prixUnite));
  if (n <= 0) return 0;
  retirer(sac, c.objet, n);
  c.boutique.stock[c.objet] = (c.boutique.stock[c.objet] ?? 0) + n;
  c.reserve -= n * c.prixUnite; c.boutique.reserve = (c.boutique.reserve ?? 0) - n * c.prixUnite; bourse.bourse += n * c.prixUnite;
  c.n -= n;
  if (c.n <= 0) { retirerCommande(ar, c); ar.stats.livrees++; }
  noter(ar, jour, `${qui} livre ${n} ${OBJETS[c.objet].nom} à ${c.boutique.nom} (${n * c.prixUnite} œufs d'or)${c.n > 0 ? ` ; il en manque encore ${c.n}` : ' : commande remplie'}`);
  return n;
}

/** Les journaliers qui ont une commande : arrivés à la boutique avec la marchandise, ils livrent. */
export function livraisonsPnj(ar: Ardoise, habitants: Habitant[], jour: number): void {
  for (const h of habitants) {
    const m = h.vie.commande;
    if (!m || h.fiche.mort) continue;
    const c = ar.commandes.find((x) => x.id === m.id && x.preneur === h.p.id);
    if (!c) { h.vie.commande = null; continue; }
    if (Math.hypot(h.x - c.boutique.point[0], h.y - c.boutique.point[1]) > 0.7 || compter(h.fiche.sac, c.objet) <= 0 || h.chemin.length) continue;
    livrer(ar, c, h.fiche.sac, h.fiche, jour, `${h.p.prenom} ${h.p.nom}`);
    if (!ar.commandes.includes(c)) h.vie.commande = null; else m.n = c.n;
  }
}

/** Où récolter un objet à la main, au plus près : le bois dans un bois, les herbes dans la forêt noire ou celle du nord ; un endroit
 *  qu'on peut atteindre à pied (après l'audit de déc. 2026 : l'arbre le plus proche à vol d'oiseau était parfois de l'autre côté de l'eau). */
/** Où récolter à la main pour une commande : l'endroit le plus proche où le sol l'offre (la même liste que le journalier). */
function ouRecolter(t: Terrain, nv: Navigation, objet: IdObjet, pres: Pt, atteignable: (p: Pt) => boolean): Pt {
  const proches = endroitsALaMain(t, nv).filter((e) => e.quoi === objet).map((e): Pt => [e.p[0], e.p[1]])
    .sort((u, v) => Math.hypot(u[0] - pres[0], u[1] - pres[1]) - Math.hypot(v[0] - pres[0], v[1] - pres[1]));
  let essais = 0;
  for (const p of proches) {
    if (essais++ > 12) break;
    if (atteignable(p)) return p;
  }
  return proches[0] ?? pres;
}

function noter(ar: Ardoise, jour: number, texte: string): void {
  ar.journal.push(`jour ${jour} : ${texte}`);
  if (ar.journal.length > 300) ar.journal.splice(0, ar.journal.length - 300);
}
