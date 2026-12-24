// Les bandes. Trois camps, chacun avec un chef et un coffre commun (une boutique de plus : `economie.ts`) ; les autres récoltent ; ils ne
// souffrent pas de la faim. La souffrance mène aux bandes ; un bandit qui a de quoi s'installer revient (décidé). On n'y entre que si le
// chef vous veut (le choix de toute place : `societe/places.ts`) ; on prend sa place en le battant en duel. Les gardes arrêtent les
// bandits recherchés qu'ils voient. (Les embuscades : `embuscades.ts`.)
import { accord, pronom } from './mots';
import { nom, peutAgir, type Habitant } from './habitants';
import { arreter, estKo, forceDe, noter } from './loi';
import { enDuelAvecLeJoueur, engager, quandIlTombe, quandLeJoueurFaitTomber } from './combat';
import { confier, finir, reagir, suivre } from './cerveau';
import { CAMPS_DE_LA_CARTE, endroit, nomDuCamp, ROYAUMES_DE_LA_CARTE } from './lieux';
import type { Monde } from './monde';
import { REGLAGES } from './reglages';
import { acte, avisDe } from './relations';
import { voitOuSent } from './vue';
import { ageDe, annonces, choisitLeJoueur, donnerPlaceAuJoueur, maisonA, personne, prendrePlace, TAVERNES, type Place } from './societe';
import { noteDuChef, quitterSaPlace, type Candidat } from './societe/places';
import { quiPeuventAgir } from './societe/commun';
import { campDuJoueur, repondreAuChef } from './embuscades';
import { moi } from './joueur';
import { lireHeure } from './temps';
import { a } from './traits';

const B = REGLAGES.bandes;
const vivants = (m: Monde) => m.habitants.filter((h) => !h.fiche.mort);
const parId = (m: Monde, id: string) => m.habitants.find((h) => h.p.id === id);

/** Le chef d'une bande (sa place : lui, ou le joueur). */
const placeDuChef = (m: Monde, camp: string): Place | undefined => m.societe.places.find((p) => p.role === 'bandit' && p.grade === 'chef' && p.camp === camp);

/** Pourquoi le chef ne veut pas de quelqu'un dans sa bande (ou rien, s'il en veut) : ses traits, sa force, ce que le chef pense de lui
 *  (décidé, 24/12 : la même règle pour les PNJ affamés et pour le joueur). */
export function refusDuChef(m: Monde, camp: string, c: Candidat): string | null {
  if (vivants(m).filter((y) => y.p.role === 'bandit' && y.p.maison === camp).length + (campDuJoueur(m) === camp ? 1 : 0) >= B.couchages) return 'le camp est plein';
  const { note, contre } = noteDuChef(m.societe, camp, c);
  return note >= 0 ? null : `le chef ne veut pas ${c === 'joueur' ? 'de toi' : pronom(c.p) === 'elle' ? "d'elle" : 'de lui'} (${contre.join(', ') || 'rien ne plaide pour'})`;
}

/** Une place de bandit libre dans ce camp (on en ajoute une s'il le faut : un camp a plus de couchages que de bandits). */
function placeAuCamp(m: Monde, camp: string): Place {
  const soc = m.societe, libre = soc.places.find((p) => p.role === 'bandit' && p.camp === camp && p.grade === 'bandit' && !p.titulaire);
  if (libre) return libre;
  const modele = m.habitants.find((x) => x.p.role === 'bandit' && x.p.maison === camp);
  const pl: Place = { id: soc.places.length + 9000, royaume: 'hors', role: 'bandit', grade: 'bandit', travail: modele?.p.travail ?? soc.places.find((p) => p.camp === camp)?.travail ?? null, logement: null, camp, titulaire: null, libreDepuis: 0 };
  soc.places.push(pl);
  return pl;
}

/** Quelqu'un entre dans une bande (l'affamé que le chef accepte, celui que le joueur chef recrute) : il quitte tout le reste. */
export function entrerDansLaBande(m: Monde, h: Habitant, camp: string): void {
  const soc = m.societe, ancienne = soc.places.find((p) => p.titulaire === h.p.id), jour = lireHeure(m.horloge).jour;
  if (ancienne) { ancienne.titulaire = null; ancienne.libreDepuis = jour; }
  h.fiche.joursAffame = 0; h.vie.mission = null; h.eco.course = null;
  // (L'ouvrier d'un chantier part avec l'argent qu'il portait pour lui.)
  if (h.vie.chantier) { h.fiche.bourse += h.vie.chantier.porte; h.vie.chantier = null; }
  h.p.royaume = 'hors'; h.p.maison = camp; h.vie.bandeDepuis = jour;
  prendrePlace(soc, m.economie, m.habitants, h, placeAuCamp(m, camp));
  soc.stats.bandits++;
}
/** Le joueur demande au chef d'entrer dans sa bande. */
export function rejoindreLaBande(m: Monde, chef: Habitant): string {
  const camp = chef.p.maison, non = refusDuChef(m, camp, 'joueur');
  if (non) return `${chef.p.prenom} secoue la tête : ${non}.`;
  donnerPlaceAuJoueur(m.societe, placeAuCamp(m, camp), `le camp (${nomDuCamp(camp)})`);
  noter(m, `le naufragé rejoint la bande de ${nom(chef)} (${nomDuCamp(camp)})`);
  return `${chef.p.prenom} : « Tu es des nôtres. » Ce que tu récoltes ou prends, tu le gardes, ou tu le mets au coffre (près du feu) ; le soir, chacun y prend sa part selon ses heures. Les jours d'embuscade, vers ${REGLAGES.agenda.embuscades.heure} h, reste près du camp. Pour dormir : une tente, une cabane ou une grotte du camp (N).`;
}

/** Chaque soir : celui qui a connu trop de jours de faim, sans maison ni place, rejoint une bande (décidé : la souffrance mène aux bandes) :
 *  la plus proche dont le chef veut de lui. (Si le chef est le joueur, c'est à lui d'aller les trouver.) */
export function misere(m: Monde): void {
  const soc = m.societe;
  for (const h of quiPeuventAgir(m.habitants, m.horloge.t)) {
    if (['bandit', 'noblesse', 'garde', 'intendant'].includes(h.p.role) || ageDe(h, m.horloge) < REGLAGES.vie.ageCouple || maisonA(soc, h.p.id) || h.fiche.conjoint) continue;
    const seuil = B.joursDeFaim * (a(h.fiche.traits, 'honnête') ? B.honnete : a(h.fiche.traits, 'sans scrupules') ? B.sansScrupules : 1);
    if (h.fiche.joursAffame < seuil || h.fiche.bourse >= B.sansLeSou) continue;
    const loin = (c: string) => { const b = m.economie.coffres.find((x) => x.id === c); return b ? Math.hypot(b.point[0] - h.x, b.point[1] - h.y) : Infinity; };
    const camps = CAMPS_DE_LA_CARTE.filter((c) => { const pl = placeDuChef(m, c); return pl && !choisitLeJoueur(soc, pl); }).sort((x, y) => loin(x) - loin(y));
    const camp = camps.find((c) => !refusDuChef(m, c, h));
    if (!camp) { if (camps[0]) noter(m, `${nom(h)}, affamé${accord(h.p)}, voudrait rejoindre une bande : ${refusDuChef(m, camps[0], h)}`); continue; }
    entrerDansLaBande(m, h, camp);
    noter(m, `${nom(h)}, affamé${accord(h.p)}, rejoint la bande (${nomDuCamp(camp)}) (Quand ${pronom(h.p)} a trop faim · Si ${pronom(h.p)} n'a ni maison ni place, et que le chef veut bien · Alors ${pronom(h.p)} rejoint les bandits)`);
  }
}

/** Chaque matin : le bandit qui a de quoi s'installer revient, dans un royaume qui annonce une place et où il n'est pas recherché (décidé). */
export function retours(m: Monde): void {
  const soc = m.societe, jour = lireHeure(m.horloge).jour;
  for (const h of quiPeuventAgir(m.habitants, m.horloge.t)) {
    if (h.p.role !== 'bandit' || h.p.grade === 'chef') continue;
    // Celui que la misère a amené revient vite (de quoi tenir quelques nuits, ou après quelques semaines) ; le bandit de toujours, seulement riche.
    const venuParMisere = h.vie.bandeDepuis !== undefined;
    if (venuParMisere ? h.fiche.bourse < B.retour && jour - h.vie.bandeDepuis! < B.retourApres : h.fiche.bourse < B.retourRiche) continue;
    const r = ROYAUMES_DE_LA_CARTE.find((x) => !(h.fiche.etoiles[x] > 0) && annonces(soc, x, jour).some((an) => an.sorte === 'place' && !an.condition && !an.exige));
    if (!r) continue;
    h.p.royaume = r as Habitant['p']['royaume']; h.p.maison = TAVERNES[r];
    soc.stats.retours++;
    quitterSaPlace(soc, m.habitants, m.economie, m.horloge, h, `${nom(h)} quitte la bande et revient (${r}) : ${h.fiche.bourse} œufs d'or, de quoi s'installer`);
    h.vie.bandeDepuis = undefined;
  }
}

/** La bande lâche sa proie dès que celle-ci entre sur le territoire d'un royaume (décidé : jamais de poursuite dans les villes) ;
 *  sauf si le bandit y est déjà (on l'y attaque : il se défend). */
export function lacherAuxPortes(m: Monde): void {
  for (const h of m.habitants) {
    const qui = h.p.role === 'bandit' && !h.fiche.mort ? h.vie.reaction?.suit?.qui : undefined;
    if (!qui) continue;
    const p = qui === 'joueur' ? m.joueur : m.habitants.find((x) => x.p.id === qui);
    if (p && endroit(p.x, p.y).royaume && !endroit(h.x, h.y).royaume) h.vie.reaction = null;
  }
}

/** Les gardes arrêtent les bandits recherchés qu'ils voient (T32 : à la portée de leur vue, loin du haut d'une tour ; avant : à moins de
 *  2 unités, et le garde du guet regardait faire) — si les gardes qui le voient sont plus forts. */
export function arrestations(m: Monde): void {
  const t = m.horloge.t;
  for (const b of quiPeuventAgir(m.habitants, t)) {
    if (b.p.role !== 'bandit') continue;
    const r = Object.keys(b.fiche.etoiles).find((x) => b.fiche.etoiles[x] > 0);
    if (!r) continue;
    const gardes = m.habitants.filter((g) => g.p.role === 'garde' && g.p.royaume === r && peutAgir(g, t) && !g.vie.mission?.loin
      && Math.hypot(g.x - b.x, g.y - b.y) < REGLAGES.portee.grande && voitOuSent(m, g, b.x, b.y));
    if (!gardes.length) continue;
    // (Après les tests de la V1 : un vrai combat.) Les gardes ne s'y jettent que s'ils sont les plus forts.
    if (gardes.some((g) => g.vie.reaction?.cible === b.p.id)) continue;
    if (gardes.reduce((s, g) => s + forceDe(g), 0) >= forceDe(b))
      for (const g of gardes) if (!g.vie.reaction?.cible) engager(m, g, b, 'arreter', `Quand ${pronom(g.p)} voit un bandit recherché · Si les gardes sont les plus forts · Alors ${pronom(g.p)} l'arrête`);
  }
}


// ─── Prendre la place du chef : le duel (décidé, 24/12) ───
// Le combat ordinaire, jusqu'à ce que l'un tombe ; qui tombe meurt une fois sur dix (la règle des raids), le joueur aussi ; ce n'est pas un
// crime, mais on en veut au vainqueur. Le vainqueur est le chef ; le perdant prend sa place à lui.
export interface Duel { camp: string; chef: string; rival: string; jusqua: number }

/** Défier le chef : pourquoi on ne peut pas (ou rien). */
export function duelImpossible(m: Monde, chef: Habitant): string | null {
  if (m.duel) return 'un duel a déjà lieu';
  if (chef.fiche.pv < chef.fiche.pvMax) return `${chef.p.prenom} est blessé${accord(chef.p)} : attends demain`;
  if (m.joueur.fiche.pv < m.joueur.fiche.pvMax) return 'tu es blessé : dors d\'abord';
  return null;
}
/** Le duel commence (le joueur est le rival, ou le chef qu'on défie). */
function duelAvecLeJoueur(m: Monde, h: Habitant, d: Duel): void {
  m.duel = d; h.vie.mission = null;
  h.vie.reaction = reagir(m.horloge.t, 'combat', [m.joueur.x, m.joueur.y], { activite: 'se bat en duel contre le naufragé', bulle: '⚔', raison: `Quand on veut être le chef · Alors on se bat en duel` }, { cible: 'joueur', issue: 'duel', raid: true, riposte: true, jusqua: d.jusqua });
}
const finDuDuel = (m: Monde): number => m.horloge.t + (B.dureeDuel * REGLAGES.dureeJournee) / 24;
export function defierLeChef(m: Monde, chef: Habitant): string {
  const non = duelImpossible(m, chef);
  if (non) return `Pas maintenant : ${non}.`;
  duelAvecLeJoueur(m, chef, { camp: chef.p.maison, chef: chef.p.id, rival: 'joueur', jusqua: finDuDuel(m) });
  return `⚔ ${chef.p.prenom} relève le défi ! (Espace : frapper) Qui tombe a perdu.`;
}
/** Le lieutenant ambitieux qui n'aime guère son chef et se croit plus fort le défie (à l'agenda) ; le chef joueur, il vient le trouver. */
export function defis(m: Monde): void {
  if (m.duel) return;
  const t = m.horloge.t;
  for (const h of quiPeuventAgir(m.habitants, t)) {
    if (h.p.role !== 'bandit' || h.p.grade !== 'lieutenant' || !a(h.fiche.traits, 'ambitieux') || h.vie.mission || h.vie.reaction) continue;
    const id = placeDuChef(m, h.p.maison)?.titulaire, chef = id ? parId(m, id) : undefined;
    if (!id || avisDe(m.societe.relations, h.p.id, id) >= REGLAGES.relations.paliers.ami) continue;
    if (id === 'joueur') {
      const f = m.joueur.fiche;
      if (Math.hypot(h.x - m.joueur.x, h.y - m.joueur.y) < B.appel && !f.prisonnier && f.koJusqua === null && !m.joueur.dort)
        h.vie.mission = confier('defi', [m.joueur.x, m.joueur.y], [0, 24], { activite: 'vient te défier', bulle: '⚔', raison: `Quand ${pronom(h.p)} est ambitieux · Si ${pronom(h.p)} n'aime guère son chef · Alors ${pronom(h.p)} veut sa place` }, { suit: suivre('joueur') });
      continue;
    }
    if (!chef || !peutAgir(chef, t) || chef.vie.mission || chef.vie.reaction || forceDe(h) <= forceDe(chef) || Math.hypot(h.x - chef.x, h.y - chef.y) > B.appel) continue;
    m.duel = { camp: h.p.maison, chef: id, rival: h.p.id, jusqua: finDuDuel(m) };
    engager(m, h, chef, 'duel', `Quand ${pronom(h.p)} est ambitieux · Si ${pronom(h.p)} n'aime guère son chef et se croit plus fort${accord(h.p)} · Alors ${pronom(h.p)} le défie en duel`, true);
    noter(m, `${nom(h)} défie son chef, ${nom(chef)} (${nomDuCamp(h.p.maison)})`);
    return;
  }
}
/** Le joueur chef répond à celui qui le défie : se battre, ou lui laisser la place. */
function repondreAuDefi(m: Monde, h: Habitant, seBat: boolean): string {
  finir(h, 'defi');
  const d: Duel = { camp: h.p.maison, chef: 'joueur', rival: h.p.id, jusqua: finDuDuel(m) };
  if (seBat) { duelAvecLeJoueur(m, h, d); return `⚔ Le duel commence ! (Espace : frapper) Qui tombe a perdu.`; }
  changerDeChef(m, d, h.p.id, 'joueur');
  return `Tu laisses la place : ${h.p.prenom} est le chef.`;
}
/** Le joueur répond à qui est venu le trouver (le chef, pour une embuscade ; un lieutenant, pour un duel). */
export function repondreDemande(m: Monde, oui: boolean): string {
  const d = m.demande, h = d && parId(m, d.qui);
  m.demande = null;
  if (!d || !h) return '';
  return d.sorte === 'embuscade' ? repondreAuChef(m, oui) : repondreAuDefi(m, h, oui);
}

/** À chaque pas : celui qui vient défier le joueur arrive ; un duel qui traîne s'arrête (chacun garde sa place). */
export function avancerDuel(m: Monde): void {
  const t = m.horloge.t, f = m.joueur.fiche;
  if (m.demande) { const h = parId(m, m.demande.qui); if (!h || !peutAgir(h, t) || h.vie.reaction?.cible || f.koJusqua !== null || f.prisonnier || f.mort) m.demande = null; }
  for (const h of m.habitants) if (h.vie.mission?.sorte === 'defi') {
    if (!peutAgir(h, t) || f.koJusqua !== null || f.prisonnier || m.joueur.place?.place.grade !== 'chef') { finir(h, 'defi'); continue; }
    if (!m.demande && Math.hypot(h.x - m.joueur.x, h.y - m.joueur.y) < REGLAGES.portees.mainPropre) m.demande = { sorte: 'defi', qui: h.p.id };
  }
  const d = m.duel;
  if (!d) return;
  const lui = [d.chef, d.rival].filter((x) => x !== 'joueur').map((x) => parId(m, x));
  if (t < d.jusqua && !lui.some((h) => !h || h.fiche.mort || estKo(h, t) || h.fiche.prisonnier) && !f.prisonnier) return;
  m.duel = null;
  for (const h of lui) if (h?.vie.reaction?.issue === 'duel') h.vie.reaction = null;
  if (d.chef !== 'joueur' && d.rival !== 'joueur') return;
  const h = lui[0];
  m.evenements.push('⚔ Le duel s\'arrête là : personne n\'est tombé, le chef reste le chef.');
  if (h && Math.hypot(h.x - m.joueur.x, h.y - m.joueur.y) > REGLAGES.portee.normale) acte(m.societe.relations, personne(h), moi(m), -B.disparaitre, 'tu as fui votre duel', 'acte', 'duel');
}
/** Quelqu'un est tombé dans le duel : le vainqueur est le chef. */
export function reglerLeDuel(m: Monde, gagnant: string, perdant: string): string {
  const d = m.duel!;
  m.duel = null;
  const g = parId(m, gagnant), p = parId(m, perdant);
  if (g?.vie.reaction?.cible === perdant) g.vie.reaction = null;
  if (gagnant === d.rival) changerDeChef(m, d, gagnant, perdant);
  if (p && !p.fiche.mort) acte(m.societe.relations, personne(p), g ? personne(g) : moi(m), -B.rancuneDuDuel, g ? `${g.p.prenom} l'a battu${accord(p.p)} en duel` : `tu l'as battu${accord(p.p)} en duel`, 'acte', 'duel');
  noter(m, `duel (${nomDuCamp(d.camp)}) : ${g ? nom(g) : 'le naufragé'} bat ${p ? nom(p) : 'le naufragé'}${p?.fiche.mort ? ', qui en meurt' : ''}${gagnant === d.rival ? ' et prend la tête de la bande' : ' et reste le chef'}`);
  return gagnant === 'joueur' ? (d.rival === 'joueur' ? ` Tu es le chef de la bande (${nomDuCamp(d.camp)}) ! Parle à tes hommes pour les emmener en embuscade.` : ' Tu restes le chef.') : '';
}
/** Le vainqueur prend la place du chef ; le perdant, celle du vainqueur. */
function changerDeChef(m: Monde, d: Duel, gagnant: string, perdant: string): void {
  const soc = m.societe, haut = placeDuChef(m, d.camp), bas = soc.places.find((p) => p.titulaire === gagnant);
  if (!haut || !bas) return;
  const asseoir = (id: string, pl: Place) => {
    const h = parId(m, id);
    if (h?.fiche.mort) { pl.titulaire = null; pl.libreDepuis = lireHeure(m.horloge).jour; }
    else if (h) { pl.titulaire = id; h.p.grade = pl.grade; }
    else donnerPlaceAuJoueur(soc, pl, `le camp (${nomDuCamp(d.camp)})`);
  };
  haut.titulaire = null; bas.titulaire = null;
  if (gagnant === 'joueur' || perdant === 'joueur') m.joueur.place = null;
  asseoir(gagnant, haut); asseoir(perdant, bas);
}

// Quand quelqu'un tombe : le garde emmène le recherché au cachot ; dans un duel, le vainqueur est le chef.
quandIlTombe.push((m, x, y, issue) => {
  if (m.duel && [m.duel.chef, m.duel.rival].includes(x.p.id) && [m.duel.chef, m.duel.rival].includes(y.p.id)) { reglerLeDuel(m, x.p.id, y.p.id); return; }
  if (issue === 'arreter' && x.p.role === 'garde') arreter(m, x, y, x.p.royaume);
});
quandLeJoueurFaitTomber.push((m, y) => (enDuelAvecLeJoueur(m, y) ? reglerLeDuel(m, 'joueur', y.p.id) : ''));
