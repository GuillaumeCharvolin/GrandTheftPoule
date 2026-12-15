// La cour (V1, S19b) : les hauts faits, l'adoubement (décidé : un haut fait et l'appréciation du roi), le mariage, et les chemins
// vers le trône dans la ligne de la noblesse (roi → héritier → conjoint → chevaliers) : le favori (sans héritier ni conjoint, la
// couronne va au chevalier que la cour apprécie le plus), le mariage, la force (écarter ceux qui sont devant ; un meurtre vu, c'est
// le bannissement). La capture (un roi capturé pendant un raid) est en V2, avec la guerre.
import { pronom } from './mots';
import { nom, peutAgir, type Habitant } from './habitants';
import { noter } from './loi';
import type { Monde } from './monde';
import { REGLAGES } from './reglages';
import { acte, avisDe } from './relations';
import { donnerPlaceAuJoueur, maisonA, personne, type Place } from './societe';
import { emmenager } from './societe/commun';
import { lireHeure } from './temps';

const vivants = (m: Monde) => m.habitants.filter((h) => !h.fiche.mort);

/** Ce qui manque pour être adoubé par ce roi (ou rien). */
export function adoubementImpossible(m: Monde, roi: Habitant): string | null {
  const j = m.joueur;
  if (j.place?.place.role === 'noblesse') return 'tu es déjà de la noblesse';
  if (!j.fiche.hautsFaits.length) return 'il faut un haut fait (retrouver la poule, vaincre un chef de bande)';
  if (avisDe(m.societe.relations, roi.p.id, 'joueur') < REGLAGES.relations.paliers.ami) return 'le roi ne t’apprécie pas assez';
  if ((j.fiche.etoiles[roi.p.royaume] ?? 0) > 0) return 'tu es recherché dans ce royaume';
  return null;
}

/** L'adoubement : le roi fait du joueur un chevalier (une place de chevalier libre, sinon une nouvelle). */
export function adouber(m: Monde, roi: Habitant): string {
  const non = adoubementImpossible(m, roi);
  if (non) return `Impossible : ${non}.`;
  const r = roi.p.royaume, soc = m.societe, j = m.joueur;
  let pl = soc.places.find((p) => p.role === 'noblesse' && p.grade === 'chevalier' && p.royaume === r && !p.titulaire);
  if (!pl) { pl = { id: soc.places.length + 7000, royaume: r, role: 'noblesse', grade: 'chevalier', travail: null, logement: null, camp: null, titulaire: null, libreDepuis: 0 }; soc.places.push(pl); }
  donnerPlaceAuJoueur(soc, pl, `la cour (${r}), chevalier`);
  acte(soc.relations, personne(roi), { id: 'joueur', traits: j.fiche.traits }, 10, 'il t’a adoubé');
  noter(m, `le roi ${roi.p.prenom} (${r}) adoube le naufragé : chevalier`);
  return `Le roi ${roi.p.prenom} t'adoube : tu es chevalier (${r}). La couronne est au bout de la ligne : roi, héritier, conjoint, chevaliers.`;
}

/** Ce qui empêche le mariage (ou rien) : deux personnes seules qui s'aiment beaucoup, et une maison (décidé : la famille suit la maison). */
export function mariageImpossible(m: Monde, h: Habitant): string | null {
  const j = m.joueur, S = REGLAGES.cour.pourMariage;
  if (j.fiche.conjoint) return 'tu es déjà marié';
  if (h.fiche.conjoint) return 'cette personne est déjà en couple';
  if ((m.horloge.t / REGLAGES.dureeJournee - h.vie.naissance) / REGLAGES.vie.anneeEnJours < REGLAGES.vie.ageCouple) return 'trop jeune';
  if (avisDe(m.societe.relations, h.p.id, 'joueur') < S) return `${h.p.prenom} ne t'aime pas assez`;
  if (!maisonA(m.societe, 'joueur') && !maisonA(m.societe, h.p.id) && !(h.p.role === 'noblesse')) return 'il faut une maison (à l’un des deux)';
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
  acte(m.societe.relations, personne(h), { id: 'joueur', traits: m.joueur.fiche.traits }, 20, 'vous êtes mariés');
  const royal = h.p.role === 'noblesse' && (h.p.grade === 'roi' || h.p.grade === 'héritier');
  noter(m, `le naufragé épouse ${nom(h)}${royal ? ' : il entre dans la famille royale' : ''}`);
  return `Tu épouses ${nom(h)}${chezToi ? ` : ${pronom(h.p)} vient vivre chez toi (${mj!.nom})` : ` : tu es chez toi chez ${pronom(h.p) === 'elle' ? 'elle' : 'lui'} aussi`}.${royal ? ` Tu entres dans la famille royale (${h.p.royaume}) : si ${pronom(h.p)} règne et meurt sans héritier, la couronne te revient.` : ''}`;
}

/** Vaincre un chef de bande (un haut fait). */
export function hautFait(m: Monde, quoi: string): void {
  if (m.joueur.fiche.hautsFaits.includes(quoi)) return;
  m.joueur.fiche.hautsFaits.push(quoi);
  m.evenements.push(`⭐ Un haut fait : tu ${quoi.replace(/^a /, 'as ')}.`);
  noter(m, `le naufragé ${quoi}`);
}

/** La succession (décidé) : quand la place du roi est vide, l'héritier ; sinon le conjoint ; sinon le chevalier que la cour apprécie le plus.
 *  Le joueur y a sa place s'il est conjoint du roi mort, ou chevalier. Rend vrai si la couronne a trouvé une tête. */
export function succession(m: Monde, pl: Place, ancien: string | null): boolean {
  const r = pl.royaume, soc = m.societe, j = m.joueur;
  // (Seuls ceux qui peuvent agir : un noble prisonnier ne monte pas sur le trône depuis son cachot.)
  const nobles = vivants(m).filter((h) => h.p.role === 'noblesse' && h.p.royaume === r && peutAgir(h, m.horloge.t));
  const prendre = (h: Habitant | 'joueur', comment: string) => {
    if (h === 'joueur') {
      donnerPlaceAuJoueur(soc, pl, `le trône (${r})`); // (le haut fait « est devenu roi » : donnerPlaceAuJoueur)
      m.evenements.push(`👑 Tu deviens roi (${r}) — ${comment}. De naufragé à roi !`);
    } else {
      const avant = soc.places.find((p) => p.titulaire === h.p.id);
      if (avant) { avant.titulaire = null; avant.libreDepuis = lireHeure(m.horloge).jour; }
      pl.titulaire = h.p.id; h.p.grade = 'roi';
    }
    noter(m, `la couronne (${r}) va à ${h === 'joueur' ? 'le naufragé' : nom(h)} : ${comment}`);
  };
  const heritier = nobles.find((h) => h.p.grade === 'héritier');
  if (heritier) return false; // la chaise musicale ordinaire (l'héritier monte)
  // Le conjoint du roi mort.
  if (ancien && j.fiche.conjoint === ancien && !(j.fiche.etoiles[r] >= 3) && !j.fiche.prisonnier) { prendre('joueur', 'le conjoint du roi'); return true; }
  const conjoint = nobles.find((h) => h.p.grade === 'conjoint' || (ancien && h.fiche.conjoint === ancien));
  if (conjoint) { prendre(conjoint, 'le conjoint du roi'); return true; }
  // Le favori : le chevalier que la cour apprécie le plus.
  const cour = nobles;
  const note = (id: string) => cour.reduce((s, x) => s + (x.p.id === id ? 0 : avisDe(soc.relations, x.p.id, id)), 0) / Math.max(1, cour.length - 1);
  const candidats: { qui: Habitant | 'joueur'; note: number }[] = nobles.filter((h) => h.p.grade === 'chevalier').map((h) => ({ qui: h, note: note(h.p.id) }));
  if (j.place?.place.role === 'noblesse' && j.place.place.royaume === r && j.place.place.grade === 'chevalier' && !(j.fiche.etoiles[r] >= 3) && !j.fiche.prisonnier) candidats.push({ qui: 'joueur', note: note('joueur') });
  candidats.sort((x, y) => y.note - x.note);
  if (candidats[0]) { prendre(candidats[0].qui, 'le chevalier que la cour apprécie le plus (le favori)'); return true; }
  return false;
}
