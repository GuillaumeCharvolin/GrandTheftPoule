// La société : les âges, la mort et l'héritage, les maisons, les places et les nominations, la louée,
// les couples et les naissances, les lits de la taverne, les migrations, les naufragés.
// Ce fichier règle la vie sociale heure par heure ; le détail est dans commun, places, familles et pouvoir.
import { estGarde, estBandit } from '../capacites';
import { ROYAUMES_DE_LA_CARTE } from '../lieux';
import { avancerEscortes } from './escortes';
import { type Economie } from '../economie';
import { chercheMieux, type Habitant } from '../habitants';
import { REGLAGES } from '../reglages';
import { ajouterTrait } from '../traits';
import { colporter, effacer } from '../relations';
import { cEst, lireHeure, type Horloge } from '../temps';
import { avancerChantiers } from '../chantiers';
import { echeances, ecrireCommandes, livraisonsPnj } from '../ardoise';
import { V, type Societe, type Present, heureEnsemble, personne, ageDe, vivants, lesGens, jourDe } from './commun';
import { avancerTournees, commencerTournees, finDeLaLouee, tenirLaCaisse } from './intendance';
import { annonces, nominations, louee, migrations, quittentUnePlaceQuiNeNourritPas } from './places';
import { enterrer, allerAcheterUneMaison, maisonsAVendre, enfantsQuiPartent, couples, naissances, lits, naufrages } from './familles';
import { proprietairesQuiAgrandissent, leRoiConstruit, finirChantier, quittentFauteDePaie, reserveDeLaGarde, deposerAuxCoffres, tombesDuRoyaume } from './pouvoir';

export function vieSociale(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, joueur?: Present): void {
  // Les souvenirs s'effacent depuis leur jour ; ce qu'on a vu se dit à qui est en face (le cercle de la victime).
  soc.relations.jour = jourDe(horloge);
  if (soc.relations.nouvelles.length) colporter(soc.relations, lesGens(habitants, horloge.t, joueur));
  const { jour: jourCourant, heure: heureCourante } = lireHeure(horloge);
  livraisonsPnj(soc.ardoise, habitants, jourCourant);
  // La louée : ceux qui passent à la taverne entre 7 h et 8 h sont candidats (même s'ils arrivent du hameau à la dernière minute).
  if (heureCourante >= 7 && heureCourante < 8.3) for (const h of habitants) {
    if (h.fiche.mort || (h.p.role !== 'journalier' && !chercheMieux(h)) || h.vie.louee === jourCourant) continue;
    if (Math.hypot(h.x - h.taverne[0], h.y - h.taverne[1]) < 2) h.vie.louee = jourCourant;
  }
  avancerTournees(soc, habitants, eco, horloge);
  avancerEscortes(soc, habitants, eco, horloge);
  deposerAuxCoffres(soc, habitants, eco);
  tombesDuRoyaume(soc, habitants, eco, horloge);
  const heureAbs = Math.floor(horloge.t / (REGLAGES.dureeJournee / 24));
  if (heureAbs === soc.heureVue) return;
  soc.heureVue = heureAbs;
  const h24 = heureAbs % 24, jour = Math.floor(heureAbs / 24) + 1, A = REGLAGES.agenda, ici = (r: { heure: number }) => cEst(r, h24, jour);

  // Quand on atteint 50 ans · Alors on meurt de vieillesse (décidé).
  for (const h of habitants) if (!h.fiche.mort && ageDe(h, horloge) >= V.ageVieux) ajouterTrait(h.fiche.traits, 'vieux');
  for (const h of habitants) if (!h.fiche.mort && ageDe(h, horloge) >= V.ageMort) { h.fiche.mort = true; h.eco.course = null; h.vie.cause = 'vieillesse'; }
  // Les morts (de vieillesse ou de faim) : l'héritage, la place qui se libère.
  for (const h of habitants) if (h.fiche.mort && !h.vie.enterre) enterrer(soc, habitants, eco, horloge, h);
  // Une place dont le titulaire a changé de rôle (le marchand ruiné, par exemple) se libère.
  for (const pl of soc.places) if (pl.titulaire && pl.titulaire !== 'joueur') {
    const t = habitants.find((x) => x.p.id === pl.titulaire);
    if (!t || t.fiche.mort || t.p.role !== pl.role) { pl.titulaire = null; pl.libreDepuis = jour; }
  }

  soc.interactions = soc.interactions.filter((x) => x.jusqua > horloge.t);
  heureEnsemble(soc, habitants, horloge, h24, joueur);
  if (ici(A.oublierRelations)) effacer(soc.relations, new Map([...habitants.map(personne), ...(joueur ? [joueur] : [])].map((p) => [p.id, p] as const)));
  ecrireCommandes(soc.ardoise, eco, jour);
  if (ici(A.echeances)) echeances(soc.ardoise, habitants, jour);
  avancerChantiers(soc.chantiers, eco, habitants, horloge, h24, (c) => finirChantier(soc, habitants, eco, horloge, c));
  if (ici(A.agrandir)) proprietairesQuiAgrandissent(soc, habitants, eco, horloge);
  if (ici(A.leRoiConstruit)) leRoiConstruit(soc, habitants, eco, horloge);
  // L'impôt (après les tests de la V2) : la tournée passe le soir, quand les gens sont chez eux ou à la taverne.
  if (ici(A.impot)) commencerTournees(soc, habitants, eco, horloge);
  if (ici(A.reserveDeLaGarde)) reserveDeLaGarde(soc, habitants, eco, horloge);
  if (ici(A.quittentFauteDePaie)) quittentFauteDePaie(soc, habitants, eco, horloge);
  if (ici(A.nominations)) nominations(soc, habitants, eco, horloge);
  if (ici(A.naufrages)) naufrages(soc, habitants, horloge, jour);
  // Le capitaine recrute : les journaliers le savent (ils iront s'acheter une arme).
  eco.gardeRecrute = new Set(annonces(soc).filter((a) => a.sorte === 'place' && (a.place && estGarde(a.place))).map((a) => a.royaume));
  if (ici(A.quittentUnePlaceQuiNeNourritPas)) quittentUnePlaceQuiNeNourritPas(soc, habitants, eco, horloge);
  if (ici(A.preparerLouee)) {
    tenirLaCaisse(soc, habitants, horloge, (r) => annonces(soc, r, jour).some((a) => a.prix > 0 && !a.condition));
    allerAcheterUneMaison(soc, habitants, horloge);
  }
  if (ici(A.louee)) louee(soc, habitants, eco, horloge);
  if (ici(A.maisonsAVendre)) { maisonsAVendre(soc, habitants, eco, horloge); finDeLaLouee(habitants); }
  if (ici(A.enfantsQuiPartent)) enfantsQuiPartent(soc, habitants, horloge);
  if (ici(A.migrations)) migrations(soc, habitants, horloge, jour);
  if (ici(A.couples)) couples(soc, habitants, horloge);
  if (ici(A.naissances)) naissances(soc, habitants, horloge, jour);
  if (h24 >= 22 || h24 <= 2) lits(soc, habitants, eco, h24 >= 22 ? jour : jour - 1, h24 === 2);
}

/** Le tableau de bord (mode triche) : la population, par royaume. */
export function population(soc: Societe, habitants: Habitant[], horloge: Horloge): Record<string, { gens: number; enfants: number; journaliers: number; places: number; maisons: number }> {
  const r: Record<string, { gens: number; enfants: number; journaliers: number; places: number; maisons: number }> = {};
  for (const k of [...ROYAUMES_DE_LA_CARTE, 'hors', 'bandits']) r[k] = { gens: 0, enfants: 0, journaliers: 0, places: 0, maisons: 0 };
  for (const h of vivants(habitants)) {
    const k = estBandit(h.p) ? 'bandits' : h.p.royaume;
    r[k].gens++;
    if (ageDe(h, horloge) < V.ageAdulte) r[k].enfants++;
    if (h.p.role === 'journalier') r[k].journaliers++;
  }
  for (const a of annonces(soc)) { if (a.sorte === 'place' && !a.condition) r[a.royaume].places++; if (a.sorte === 'maison') r[a.royaume].maisons++; }
  return r;
}

export { TAVERNES, NOMS_ROLES, ageDe, maisonA, personne, creerSociete, type Maison, type Place, type Annonce, type Tournee, type Interaction, type Societe } from './commun';
export { intendantALaLouee, leverIci, payerALaLouee, porteAFairePayer, portesDuJoueur, tauxDuRoyaume } from './intendance';
export { annonces, nominations, placeDeChevalier, choisir, choisitLeJoueur, choisitSeul, leMoinsBienVu, notePour, perdreSaPlace, placesTenues, prefereNettement, quiChoisit, prendrePlace, donnerPlaceAuJoueur, quitterSaPlace } from './places';
export { brancher } from './pouvoir';
