// La cour : les hauts faits, l'adoubement (décidé : un haut fait et l'appréciation du roi ; il anoblit), le mariage, et les chemins
// vers le trône : à la mort du roi, la cour vote (décidé, 24/12 : `nominations`, societe/places.ts) parmi les nobles ; la famille du roi
// mort a un avantage. On y vient donc par l'adoubement, ou la force (un meurtre vu, c'est le bannissement) ; un roi capturé
// pendant un raid perd sa couronne (`guerre.ts`).
import { estDeLaCour, estNoble, estRoi } from './capacites';
import { moi } from './joueur';
import { pronom } from './mots';
import { nom, type Habitant } from './habitants';
import { noter } from './loi';
import type { Monde } from './monde';
import { REGLAGES } from './reglages';
import { acte, avisDe } from './relations';
import { donnerPlaceAuJoueur, maisonA, personne, placeDeChevalier } from './societe';
import { emmenager } from './societe/commun';

/** Ce qui manque pour être adoubé par ce roi (ou rien). */
export function adoubementImpossible(m: Monde, roi: Habitant): string | null {
  const j = m.joueur;
  if (j.place?.place && estDeLaCour(j.place.place)) return 'tu es déjà de la cour';
  if (!j.fiche.hautsFaits.length && !estNoble(j.fiche)) return 'il faut un haut fait (retrouver la poule, vaincre un chef de bande)';
  if (avisDe(m.societe.relations, roi.p.id, 'joueur') < REGLAGES.relations.paliers.ami) return 'le roi ne t’apprécie pas assez';
  if ((j.fiche.etoiles[roi.p.royaume] ?? 0) > 0) return 'tu es recherché dans ce royaume';
  return null;
}

/** L'adoubement : le roi anoblit le joueur et en fait un chevalier (une place de chevalier libre, sinon une nouvelle). */
export function adouber(m: Monde, roi: Habitant): string {
  const non = adoubementImpossible(m, roi);
  if (non) return `Impossible : ${non}.`;
  const r = roi.p.royaume, soc = m.societe;
  const pl = placeDeChevalier(soc, r);
  donnerPlaceAuJoueur(soc, pl, `la cour (${r}), chevalier`);
  acte(soc.relations, personne(roi), moi(m), 10, 'il t’a adoubé');
  noter(m, `le roi ${roi.p.prenom} (${r}) adoube le naufragé : chevalier`);
  return `Le roi ${roi.p.prenom} t'adoube : tu es noble, et chevalier (${r}). Quand le roi mourra, la cour votera : fais-toi apprécier d'elle.`;
}

/** Ce qui empêche le mariage (ou rien) : deux personnes seules qui s'aiment beaucoup, et une maison (décidé : la famille suit la maison). */
export function mariageImpossible(m: Monde, h: Habitant): string | null {
  const j = m.joueur, S = REGLAGES.cour.pourMariage;
  if (j.fiche.conjoint) return 'tu es déjà marié';
  if (h.fiche.conjoint) return 'cette personne est déjà en couple';
  if ((m.horloge.t / REGLAGES.dureeJournee - h.vie.naissance) / REGLAGES.vie.anneeEnJours < REGLAGES.vie.ageCouple) return 'trop jeune';
  if (avisDe(m.societe.relations, h.p.id, 'joueur') < S) return `${h.p.prenom} ne t'aime pas assez`;
  if (!maisonA(m.societe, 'joueur') && !maisonA(m.societe, h.p.id) && !(estDeLaCour(h.p))) return 'il faut une maison (à l’un des deux)';
  return null;
}
export function marier(m: Monde, h: Habitant): string {
  const non = mariageImpossible(m, h);
  if (non) return `Impossible : ${non}.`;
  h.fiche.conjoint = 'joueur'; m.joueur.fiche.conjoint = h.p.id;
  // La famille suit la maison (la règle des couples PNJ, `couples`) : on vit dans la meilleure des deux ; un logement de fonction (le
  // château d'un noble) reste celui de son titulaire. (Avant l'audit, déc. 2026 : le conjoint du joueur ne venait jamais vivre chez lui.)
  const mj = maisonA(m.societe, 'joueur'), mh = maisonA(m.societe, h.p.id), fonction = m.societe.maisons.find((x) => x.id === h.p.maison)?.fonction;
  const chezToi = !!mj && !fonction && (!mh || mj.stade > mh.stade);
  if (chezToi) emmenager(m.societe, m.habitants, h, mj!.id);
  acte(m.societe.relations, personne(h), moi(m), 20, 'vous êtes mariés', 'couple');
  const royal = estRoi(h.p) || m.habitants.some((x) => estRoi(x.p) && h.p.parents?.includes(x.p.id));
  noter(m, `le naufragé épouse ${nom(h)}${royal ? ' : il entre dans la famille royale' : ''}`);
  return `Tu épouses ${nom(h)}${chezToi ? ` : ${pronom(h.p)} vient vivre chez toi (${mj!.nom})` : ` : tu es chez toi chez ${pronom(h.p) === 'elle' ? 'elle' : 'lui'} aussi`}.${royal ? ` Tu entres dans la famille royale (${h.p.royaume}) : si ${pronom(h.p)} règne et meurt, tu auras un avantage quand la cour votera${estNoble(m.joueur.fiche) ? '' : ', si tu es noble (le mariage n’anoblit pas)'}.` : ''}`;
}

/** Vaincre un chef de bande (un haut fait). */
export function hautFait(m: Monde, quoi: string): void {
  if (m.joueur.fiche.hautsFaits.includes(quoi)) return;
  m.joueur.fiche.hautsFaits.push(quoi);
  m.evenements.push(`⭐ Un haut fait : tu ${quoi.replace(/^a /, 'as ')}.`);
  noter(m, `le naufragé ${quoi}`);
}
