// Les routes des joueurs automatiques : un savoir-faire commun (la louée, les commandes, récolter à la main, vendre), puis, pour chaque
// route, ses étapes et ce qu'on fait pour y arriver. Chaque route ne fait que ce qu'un joueur ferait, par les mêmes fonctions.
import { interrompre } from '../sim/monde';
import { commencerTravail } from '../sim/geste';
import type { Bot } from './bot';
import type { Pt } from '../sim/geo';
import { capaciteDAchat, ouverte, prixVente, type Boutique } from '../sim/economie';
import { commandesDuJoueur, crocheter, empechement, porteFermee, porteFermeeIci, lireArdoise, livrerJoueur, prendreSurArdoise, vendreJoueur, acheterJoueur, sonEtalIci, ouPoserSonEtal, poserSonEtal, travailIci } from '../sim/joueur';
import { compter, OBJETS, type IdObjet } from '../sim/objets';
import { endroitsALaMain } from '../sim/placeur';
import { recolteDuSol } from '../sim/terrain';
import { endroit, taverneDe } from '../sim/lieux';
import { votants } from '../sim/societe/places';
import { donnerPlaceAuJoueur, placeDeChevalier, leverIci, maisonA, quiChoisit, porteAFairePayer, portesDuJoueur } from '../sim/societe';
import { devenirIntendant, devenirMarchand } from '../sim/scenarios';
import { defierLeChef, duelImpossible, refusDuChef, rejoindreLaBande } from '../sim/bandes';
import { campDuJoueur, embuscadeDuJoueur, enEmbuscade } from '../sim/embuscades';
import { saBoutique } from '../sim/propriete';
import { deEtal, deReserve, poserDans, prendreDans } from '../sim/contenants';
import { reserves } from '../sim/reserves';
import { ordresPour } from '../sim/ordres';
import type { Annonce } from '../sim/societe';
import { REGLAGES } from '../sim/reglages';
import { recolteParHeure } from '../sim/production';

export interface Route {
  nom: string;
  /** Les étapes, dans l'ordre (pour le rapport). */
  etapes: string[];
  /** Regarder où l'on en est (les étapes atteintes ; la dernière : fini). */
  verifier(b: Bot): void;
  /** Une décision (elle fait passer le temps). */
  jouer(b: Bot): void;
}

// ─── Le savoir-faire commun ───
/** Le royaume où l'on est (sinon les plaines, où l'on débarque). */
const royaumeIci = (b: Bot): string => endroit(b.m.joueur.x, b.m.joueur.y).royaume ?? 'plaines';
const ALAMAIN = (b: Bot) => endroitsALaMain(b.m.terrain, b.m.navigation);

/** À la louée (7 h-8 h, à la taverne) : prendre ce que `veut` accepte (une place, une maison), sinon une commande faisable à la main. */
export function louee(b: Bot, veut: (a: Annonce) => boolean = () => false, r = royaumeIci(b)): void {
  const m = b.m, tav = m.terrain.batiments.find((x) => x.ref === taverneDe(r));
  if (!tav || !b.aller(tav.porte, 0.4, `à la louée (${r})`)) return;
  if (b.heure < 7) b.attendreJusqua(7.02);
  const { commandes, annonces } = lireArdoise(m, r);
  for (const a of annonces) if (veut(a) && !empechement(m, a)) { b.noter('geste', b.dit(prendreSurArdoise(m, a))); return; }
  if (commandesDuJoueur(m).length) return;
  const faisables = new Set(ALAMAIN(b).map((x) => x.quoi));
  const c = commandes.filter((x) => faisables.has(x.objet) && !empechement(m, x)).sort((x, y) => x.n - y.n)[0];
  if (c) b.noter('geste', b.dit(prendreSurArdoise(m, c)));
  else b.noter('gene', `rien pour moi à la louée (${r}) : ${commandes.length} commandes, ${annonces.length} annonces`);
}

/** Tenir E pendant… heures de jeu (ou jusqu'à ce que quelque chose arrête), puis lâcher. */
function travailler(b: Bot, heures: number): void {
  b.dit(commencerTravail(b.m)); b.laisserFiler((heures * REGLAGES.dureeJournee) / 24); interrompre(b.m);
}
/** Récolter à la main (au plus près) : une demi-heure de jeu, c'est ~12 s en tenant E. */
export function recolter(b: Bot, id: IdObjet, heures = 0.5): void {
  const m = b.m, j = m.joueur;
  // (Au cœur de la zone, pas sur son bord : un pas de travers, et l'on n'y est plus.)
  const t = m.terrain, dedans = (x: number, y: number) => recolteDuSol(t, x, y, true) === id;
  const spot = ALAMAIN(b).filter((x) => x.quoi === id && [[0.25, 0], [-0.25, 0], [0, 0.25], [0, -0.25]].every(([dx, dy]) => dedans(x.p[0] + dx, x.p[1] + dy))).sort((x, y) => Math.hypot(x.p[0] - j.x, x.p[1] - j.y) - Math.hypot(y.p[0] - j.x, y.p[1] - j.y))[0];
  if (!spot) { b.noter('bug', `nulle part où récolter ${OBJETS[id].nom} à la main`); b.attendreUnPeu(1); return; }
  if (!b.aller(spot.p, 0.06, `récolter ${OBJETS[id].nom}`)) return;
  const w = travailIci(m);
  if (!w) { b.noter('bug', `arrivé où l'on récolte ${OBJETS[id].nom} (${spot.p.map((v) => v.toFixed(1)).join(' ; ')}), mais E ne propose pas d'y travailler`); b.attendreUnPeu(1); return; }
  const avant = compter(j.fiche.sac, id);
  travailler(b, heures);
  if (compter(j.fiche.sac, id) === avant) b.noter('gene', `récolter ${OBJETS[id].nom} pour rien`);
}

/** Livrer une commande (la boutique doit être tenue). */
export function livrer(b: Bot, c: ReturnType<typeof commandesDuJoueur>[number]): void {
  const m = b.m;
  if (!b.aller(c.boutique.point, 0.6, `livrer ${c.boutique.nom}`)) return;
  if (!ouverte(c.boutique)) { b.noter('gene', `${c.boutique.nom} est fermée : je ne peux pas livrer`); b.attendreUnPeu(1); return; }
  const n = livrerJoueur(m, c);
  if (n) b.noter('geste', `je livre ${n} ${OBJETS[c.objet].nom} à ${c.boutique.nom} (+${n * c.prixUnite})`);
  else b.dit(`Impossible : ${c.boutique.nom} ne prend pas ma livraison (caisse : ${c.boutique.caisse})`);
}

/** Vendre ce qu'on porte (ni à manger, ni son épée, ni ses outils) à qui en achète, dans la journée. */
export function vendreTout(b: Bot): void {
  const m = b.m, j = m.joueur;
  const garder = (id: IdObjet) => OBJETS[id].nourrit !== undefined || id === 'arme' || id.startsWith('outil') || id === 'poule' || commandesDuJoueur(m).some((c) => c.objet === id);
  for (const id of [...new Set(j.fiche.sac.cases.filter((c) => c && !garder(c.id)).map((c) => c!.id))]) {
    const b2 = acheteurs(b, id)[0];
    if (!b2) { b.noter('gene', `personne n'achète mes ${OBJETS[id].nom} en ce moment`); continue; }
    if (!b.aller(b2.point, 0.6, `vendre ${OBJETS[id].nom} (${b2.nom})`) || !ouverte(b2)) continue;
    const k = vendreJoueur(m, b2, id, compter(j.fiche.sac, id));
    if (k) b.noter('geste', `je vends ${k} ${OBJETS[id].nom} à ${b2.nom} (${prixVente(m.economie, b2, id)} l'unité environ)`);
    else b.dit(`Impossible : ${b2.nom} ne m'achète pas mes ${OBJETS[id].nom}`);
  }
}
/** Les boutiques ouvertes qui achètent cette chose (et en ont les moyens), les plus proches d'abord. */
function acheteurs(b: Bot, id: IdObjet): Boutique[] {
  const m = b.m, j = m.joueur;
  return m.economie.boutiques.filter((x) => ouverte(x) && !x.etalDuJoueur && x.achete.includes(id) && (() => { const c = capaciteDAchat(m.economie, x, id); return c.argent >= 1 && c.besoin >= 1; })())
    .sort((x, y) => Math.hypot(x.point[0] - j.x, x.point[1] - j.y) - Math.hypot(y.point[0] - j.x, y.point[1] - j.y));
}
/** Ce qui vaut la peine d'être récolté à la main : ce qu'une boutique achète en ce moment (le mieux payé). */
/** (Comme un joueur : ce que ça rapporte à l'heure, à la main — le prix fois ce qu'on en récolte —, pas seulement le prix.) */
function quoiRecolter(b: Bot): IdObjet {
  const ids = [...new Set(ALAMAIN(b).map((x) => x.quoi))], f = b.m.joueur.fiche;
  const prix = (id: IdObjet) => Math.max(0, ...acheteurs(b, id).map((x) => capaciteDAchat(b.m.economie, x, id).prix));
  const parHeure = (id: IdObjet) => prix(id) * recolteParHeure(null, id, 0, f.traits, 'journalier', 1);
  return ids.sort((x, y) => parHeure(y) - parHeure(x))[0] ?? 'buche';
}

/** Gagner sa vie sans place : la louée, sa commande, récolter et vendre. */
export function gagnerSaVie(b: Bot, veut: (a: Annonce) => boolean = () => false, r = royaumeIci(b)): void {
  const m = b.m, h = b.heure, c = commandesDuJoueur(m)[0];
  // (La louée, s'il n'a pas de commande, ou s'il cherche une place ou une maison qu'il peut payer.)
  if (h >= 5 && h < 8 && b.jourLouee !== b.jour && (!c || lireArdoise(m, r).annonces.some((a) => veut(a) && !empechement(m, a, false)))) { b.jourLouee = b.jour; louee(b, veut, r); if (b.heure < 8 && !commandesDuJoueur(m).length) b.attendreJusqua(8); return; }
  if (c && h < 18) {
    const a = compter(m.joueur.fiche.sac, c.objet);
    if (a < c.n) recolter(b, c.objet); else livrer(b, c);
    return;
  }
  if (h >= 8 && h < 16) { recolter(b, quoiRecolter(b)); vendreTout(b); return; }
  vendreTout(b);
  b.attendreUnPeu(1);
}

/** Acheter une chose (là où on la vend, au moins cher). Rend vrai si c'est fait. */
export function acheter(b: Bot, id: IdObjet): boolean {
  const m = b.m, j = m.joueur;
  const v = m.economie.boutiques.filter((x) => x.vend.includes(id) && (x.stock[id] ?? 0) > 0 && !x.etalDuJoueur).sort((x, y) => prixVente(m.economie, x, id) - prixVente(m.economie, y, id))[0];
  if (!v) { b.noter('gene', `personne ne vend de ${OBJETS[id].nom}`); return false; }
  if (prixVente(m.economie, v, id) > j.fiche.bourse) return false;
  if (!b.aller(v.point, 0.6, `acheter ${OBJETS[id].nom} (${v.nom})`)) return false;
  if (!ouverte(v)) { b.noter('gene', `${v.nom} est fermée`); b.attendreUnPeu(1); return false; }
  const k = acheterJoueur(m, v, id, 1);
  if (k) b.noter('geste', `j'achète ${OBJETS[id].nom} (${v.nom})`); else b.dit(`Impossible : acheter ${OBJETS[id].nom} à ${v.nom}`);
  return k > 0;
}
/** Le prix le plus bas d'une chose sur l'île (pour savoir combien épargner). */
export const prixLePlusBas = (b: Bot, id: IdObjet): number => Math.min(Infinity, ...b.m.economie.boutiques.filter((x) => x.vend.includes(id) && (x.stock[id] ?? 0) > 0 && !x.etalDuJoueur).map((x) => prixVente(b.m.economie, x, id)));

/** Travailler à son poste (sa place) jusqu'à une heure. */
function aSonPoste(b: Bot, jusqua: number): void {
  const pl = b.m.joueur.place;
  if (!pl || !b.aller(pl.point, 0.5, `à mon poste (${pl.nom})`)) return;
  const w = travailIci(b.m);
  if (w) { travailler(b, jusqua - b.heure); if (b.heure < jusqua - 0.1) b.attendreUnPeu(0.5); }
  else b.attendreJusqua(jusqua);
}


// ─── Approcher quelqu'un (pour lui parler, le frapper, le voler) ───
import type { Habitant } from '../sim/habitants';
import { parler } from '../sim/dialogue';
import { frapper, voler, volIci, cibleProche } from '../sim/loi';
import { adouber, adoubementImpossible, marier, mariageImpossible } from '../sim/cour';
import { dePersonne } from '../sim/contenants';
import { vendrePoule } from '../sim/poule';
import { estRoi, estGarde, estDeLaCour, estBandit, estChef, estCapitaine } from '../sim/capacites';
import { acte, avisDe } from '../sim/relations';
import { personne } from '../sim/societe';
import { moi } from '../sim/joueur';

/** S'approcher de quelqu'un (il bouge : on recalcule) ; `deDos` : arriver dans son dos (pour voler). Rend vrai si l'on est à son contact. */
export function approcher(b: Bot, h: Habitant, deDos = false, pourquoi = ''): boolean {
  const j = b.m.joueur;
  for (let k = 0; k < 8; k++) {
    if (h.fiche.mort) return false;
    const but: Pt = deDos ? [h.x - h.regard[0] * 0.18, h.y - h.regard[1] * 0.18] : [h.x, h.y];
    if (!b.aller(but, deDos ? 0.08 : 0.2, pourquoi || `vers ${h.p.prenom}`)) return false;
    const d = Math.hypot(h.x - j.x, h.y - j.y);
    if (d < 0.22) { const n = d || 1; j.regard = [(h.x - j.x) / n, (h.y - j.y) / n]; return true; }
  }
  b.noter('gene', `${h.p.prenom} bouge tout le temps : je n'arrive pas à l'approcher`);
  return false;
}
/** Se faire apprécier de quelqu'un : lui parler (une fois par jour), lui donner un peu d'or. */
function seFaireApprecier(b: Bot, h: Habitant, don = 20): void {
  if (!approcher(b, h, false, `parler à ${h.p.prenom}`)) return;
  parler(b.m, h);
  const f = b.m.joueur.fiche;
  if (f.bourse > don * 2) b.noter('geste', poserDans(b.m, dePersonne(b.m, h), 'oeufs', don));
  b.noter('geste', `je parle à ${h.p.prenom} (son avis sur moi : ${Math.round(avisDe(b.m.societe.relations, h.p.id, 'joueur'))})`);
}

/** Lui tenir compagnie (rester à côté de lui : on apprend à se connaître, heure après heure). */
function tenirCompagnie(b: Bot, h: Habitant, heures: number): void {
  for (let k = 0; k < heures * 2 && b.heure < 18 && b.heure >= 8; k++) { if (b.interrompu() || !approcher(b, h, false, `tenir compagnie à ${h.p.prenom}`)) return; b.attendreUnPeu(0.5); }
}
/** Obtenir une place que quelqu'un donne (la garde : le capitaine) : gagner de quoi lui faire un cadeau, aller le voir une
 *  fois par jour, et se présenter chaque matin à la louée des plaines (une place libre, ou celle de quelqu'un qu'il aime moins). */
function sePresenter(b: Bot, role: string, estLui: (p: Habitant['p']) => boolean): void {
  const h = b.heure, lui = b.m.habitants.find((x) => !x.fiche.mort && estLui(x.p) && x.p.royaume === 'plaines');
  if (lui && h >= 9 && h < 18 && b.jourParle !== b.jour && b.m.joueur.fiche.bourse > 45) { b.jourParle = b.jour; seFaireApprecier(b, lui); tenirCompagnie(b, lui, 4); return; }
  gagnerSaVie(b, (a) => a.sorte === 'place' && a.place?.role === role, 'plaines');
}

// ─── Les routes ───
const BOUTIQUES = ['meunier', 'herboriste', 'tisserand', 'outilleur', 'armurier', 'tavernier'];

export const ROUTES: Record<string, () => Route> = {
  maison: () => ({
    nom: 'journalier → sa maison', etapes: ['20 œufs d’or', 'une commande livrée', '100 œufs d’or', 'une maison'],
    verifier(b) {
      const m = b.m;
      if (m.joueur.fiche.bourse >= 20) b.etape('20 œufs d’or');
      if (m.joueur.carnet.commandes.some((c) => c.texte.startsWith('réussie'))) b.etape('une commande livrée');
      if (m.joueur.fiche.bourse >= 100) b.etape('100 œufs d’or');
      if (maisonA(m.societe, 'joueur')) { b.etape('une maison'); b.fini = true; }
    },
    jouer(b) { if (!b.vivre()) gagnerSaVie(b, (a) => a.sorte === 'maison'); },
  }),

  garde: () => ({
    nom: 'garde → capitaine', etapes: ['une épée', 'garde', 'capitaine'],
    verifier(b) {
      const j = b.m.joueur, pl = j.place?.place;
      if (compter(j.fiche.sac, 'arme') > 0) b.etape('une épée');
      if (pl && estGarde(pl)) b.etape('garde');
      if (pl && estCapitaine(pl)) { b.etape('capitaine'); b.fini = true; }
    },
    jouer(b) {
      if (b.vivre()) return;
      const j = b.m.joueur, h = b.heure;
      // Garde sans épée : la prendre à l'armurerie de la caserne (au fond).
      if ((j.place?.place && estGarde(j.place.place)) && compter(j.fiche.sac, 'arme') === 0) {
        const r = reserves(b.m).find((x) => x.boutique?.armurerie && x.boutique.royaume === j.place!.place.royaume);
        if (r && b.aller(r.point, 0.2, 'prendre mon épée à l’armurerie')) b.noter('geste', b.dit(prendreDans(b.m, deReserve(b.m, r), 'arme', 1)));
        else b.noter('gene', 'pas d’armurerie où prendre mon épée');
        if (compter(j.fiche.sac, 'arme') === 0) b.attendreUnPeu(1);
        return;
      }
      if (j.place?.place && estGarde(j.place.place)) { if (h >= 7.5 && h < REGLAGES.journee.finTravail) aSonPoste(b, REGLAGES.journee.finTravail); else if (h >= 18 && h < 21 && b.jourParle !== b.jour && j.fiche.bourse > 45) {
        // (Le roi choisit son capitaine parmi ses gardes : se faire apprécier de lui.)
        b.jourParle = b.jour; const roi = b.m.habitants.find((x) => !x.fiche.mort && estRoi(x.p) && x.p.royaume === j.place!.place.royaume); if (roi) { seFaireApprecier(b, roi); if (roi && approcher(b, roi)) b.attendreUnPeu(1); }
      } else { vendreTout(b); b.attendreUnPeu(1); } return; }
      if (compter(j.fiche.sac, 'arme') === 0 && j.fiche.bourse >= prixLePlusBas(b, 'arme') && h >= 8 && h < 17) { acheter(b, 'arme'); return; }
      sePresenter(b, 'garde', estCapitaine);
    },
  }),

  // (La place lui est donnée au départ : le roi ne préfère un inconnu à personne ; on éprouve ici le métier.)
  intendant: () => ({
    nom: 'intendant (place donnée au départ)', etapes: ['intendant', 'une porte a payé', "l'or au trésor", 'sa part du trésor'],
    verifier(b) { if (b.m.joueur.place?.place.role === 'intendant') b.etape('intendant'); },
    jouer(b) {
      const m = b.m, j = m.joueur, h = b.heure;
      if (!j.place && !b.etapes.length) { devenirIntendant(m, 'plaines'); return; }
      if (j.place?.place.role !== 'intendant') { b.noter('gene', "je ne suis plus l'intendant"); b.fini = true; return; }
      const porte = portesDuJoueur(m.societe)[0];
      if (porte ? b.interrompu() : b.vivre()) return;
      if (porte) {
        if (!b.aller(porte.point, 0.6, `lever l'impôt (${porte.nom})`)) return;
        const p = porteAFairePayer(m.societe, m.habitants, m.horloge.t);
        if (p) { b.noter(p.payer ? 'geste' : 'gene', b.dit(leverIci(m.societe, m.habitants, m.economie, m.horloge.t))); if (p.payer) b.etape('une porte a payé'); }
        return;
      }
      const r = reserves(m).find((x) => x.royaume === 'plaines')!, leve = b.etapes.some((x) => x.nom === 'une porte a payé');
      if (leve && !b.etapes.some((x) => x.nom === "l'or au trésor") && h >= 7) {
        if (!b.aller(r.point, 0.3, "porter l'impôt au trésor")) return;
        const k = Math.floor(j.fiche.bourse * 0.8);
        b.noter('geste', b.dit(poserDans(m, deReserve(m, r), 'oeufs', k))); b.etape("l'or au trésor"); return;
      }
      if (h >= 18 && h < 19) { if (b.aller(r.point, 0.3, 'prendre ma part')) { const p = deReserve(m, r).part; if (p?.oeufs()) { b.noter('geste', b.dit(p.prendre())); b.etape('sa part du trésor'); } b.attendreUnPeu(1); } if (b.etapes.length >= 4) b.fini = true; return; }
      if (h >= 8 && h < 18) aSonPoste(b, 18); else b.attendreUnPeu(0.5);
    },
  }),

  artisan: () => ({
    nom: 'journalier → artisan en boutique → sa maison', etapes: ['une place en boutique', 'une part de la caisse', 'une maison'],
    verifier(b) {
      if (saBoutique(b.m)) b.etape('une place en boutique');
      if (b.notes.some((n) => /ta part de la caisse : \+[1-9]/.test(n.texte))) b.etape('une part de la caisse');
      if (maisonA(b.m.societe, 'joueur')) { b.etape('une maison'); b.fini = true; }
    },
    jouer(b) {
      if (b.vivre()) return;
      const h = b.heure, veut = (a: Annonce) => (a.sorte === 'place' && BOUTIQUES.includes(a.place?.role ?? '')) || a.sorte === 'maison';
      if (saBoutique(b.m)) {
        if (h >= 6 && h < 8 && !maisonA(b.m.societe, 'joueur')) { louee(b, (a) => a.sorte === 'maison'); b.attendreUnPeu(0.5); return; }
        if (h >= 8 && h < 18) { aSonPoste(b, 18); return; }
        b.attendreUnPeu(1); return;
      }
      // (Le tavernier choisit pour les métiers tenus : se faire préférer de lui.)
      const pl = b.m.societe.places.find((p) => p.role === 'outilleur' && p.royaume === 'plaines'), eux = pl ? quiChoisit(b.m.societe, b.m.habitants, pl) : [], lui = eux.length ? eux[b.jour % eux.length] : undefined;
      if (lui && h >= 9 && h < 18 && b.jourParle !== b.jour && b.m.joueur.fiche.bourse > 45) { b.jourParle = b.jour; seFaireApprecier(b, lui); tenirCompagnie(b, lui, 4); return; }
      gagnerSaVie(b, veut, 'plaines');
    },
  }),

  trone: () => ({
    nom: 'chevalier (donné au départ) → roi, à la mort du roi (jour 9, aidé)', etapes: ['la cour m’apprécie', 'élu roi', 'le trésor est à moi', 'des ordres à donner', 'roi trois jours'],
    verifier(b) {
      const m = b.m, pl = m.joueur.place?.place;
      if (!pl || !estRoi(pl)) return;
      b.etape('élu roi');
      const elu = b.etapes.find((x) => x.nom === 'élu roi')!.t;
      const t = reserves(m).find((x) => x.royaume === 'plaines');
      if (t && deReserve(m, t).aMoi) b.etape('le trésor est à moi');
      if (m.habitants.some((h) => !h.fiche.mort && h.p.royaume === 'plaines' && ordresPour(m, h).length)) b.etape('des ordres à donner');
      if (m.horloge.t >= elu + 3 * REGLAGES.dureeJournee) { b.etape('roi trois jours'); b.fini = true; }
    },
    jouer(b) {
      const m = b.m, j = m.joueur, soc = m.societe, h = b.heure;
      if (!j.place && !b.etapes.length) { donnerPlaceAuJoueur(soc, placeDeChevalier(soc, 'plaines'), 'la cour (plaines), chevalier'); j.fiche.bourse += 600; return; }
      if (b.vivre()) return;
      if (j.place && estRoi(j.place.place)) { b.attendreUnPeu(1); return; }
      const trone = soc.places.find((p) => estRoi(p) && p.royaume === 'plaines')!, roi = m.habitants.find((x) => x.p.id === trone.titulaire);
      if (b.jour === 9 && h >= 20 && roi && !roi.fiche.mort) { roi.fiche.mort = true; roi.vie.cause = 'violence';
        // (Un coup de pouce : ce qu'on vérifie ici, c'est l'élection et le règne ; se faire aimer autant que la fille du roi prend plus de neuf jours.)
        const voix = votants(soc, m.habitants, trone).eux;
        for (const x of m.habitants) if (voix.includes(x.p.id)) acte(soc.relations, personne(x), moi(m), 30, 'tu lui as rendu de grands services', 'livrer');
        b.noter('geste', `le roi (${roi.p.prenom}) meurt : à 5 h, la cour vote`); return; }
      const voix = votants(soc, m.habitants, trone).eux, eux = m.habitants.filter((x) => voix.includes(x.p.id) && x !== roi), avis = eux.reduce((s, x) => s + avisDe(soc.relations, x.p.id, 'joueur'), 0) / Math.max(1, eux.length);
      if (avis >= REGLAGES.relations.paliers.ami) b.etape('la cour m’apprécie');
      const lui = eux.sort((x, y) => avisDe(soc.relations, x.p.id, 'joueur') - avisDe(soc.relations, y.p.id, 'joueur'))[0];
      if (lui && h >= 8 && h < 18) { seFaireApprecier(b, lui, j.fiche.bourse > 45 ? 20 : 0); tenirCompagnie(b, lui, 2); }
      b.attendreUnPeu(0.5);
    },
  }),

  etal: () => {
    const r = ROUTES.marchand(), jouer = r.jouer;
    return { ...r, nom: 'marchand (place donnée au départ) : son étal', jouer(b) {
      if (!b.m.joueur.place && !b.etapes.length) { devenirMarchand(b.m, 'plaines'); b.m.joueur.fiche.bourse += REGLAGES.vie.capitalMarchand; return; }
      jouer.call(r, b);
    } };
  },

  marchand: () => ({
    nom: 'journalier → marchand (son étal)', etapes: ['une place de marchand', 'une vente à l’étal', '300 œufs d’or'],
    verifier(b) {
      const j = b.m.joueur;
      if (j.place?.place.role === 'marchand') b.etape('une place de marchand');
      if (b.notes.some((n) => n.texte.startsWith('vendu à l’étal'))) b.etape('une vente à l’étal');
      if (j.place?.place.role === 'marchand' && j.fiche.bourse >= 300) { b.etape('300 œufs d’or'); b.fini = true; }
    },
    jouer(b) {
      if (b.vivre()) return;
      const m = b.m, j = m.joueur, h = b.heure;
      if (j.place?.place.role !== 'marchand') { gagnerSaVie(b, (a) => a.sorte === 'place' && a.place?.role === 'marchand'); return; }
      const etal = m.economie.boutiques.find((x) => x.etalDuJoueur);
      // (Ruiné : il travaille de ses mains, comme tout le monde.)
      if (j.fiche.bourse < REGLAGES.economie.journee * 2 && (!etal || Object.values(etal.stock).every((n) => !n))) { gagnerSaVie(b); return; }
      // Son étal, là où il y a le plus de monde chez soi : la place du marché de son royaume (il pourrait en choisir une autre).
      if (!etal) { const q = m.economie.placesDeMarche[j.place!.place.royaume]!; if (b.aller([q[0] + 0.4, q[1] + 1.3], 0.3, 'poser mon étal')) { if (!ouPoserSonEtal(m)) b.noter('bug', 'sur la place du marché, mais je ne peux pas poser mon étal'); b.noter('geste', b.dit(poserSonEtal(m))); b.attendreUnPeu(0.25); } return; }
      // Le matin : acheter de quoi vendre (ce qui est le moins cher ici par rapport à ailleurs : le pain, la farine…) ; puis tenir l'étal.
      if (h >= 8 && h < 10 && Object.values(etal.stock).every((n) => !n)) {
        for (const id of ['farine', 'pain', 'outil'] as IdObjet[]) if (j.fiche.bourse > prixLePlusBas(b, id) * 3 && acheter(b, id)) { acheter(b, id); acheter(b, id); break; }
        if (!b.aller(etal.point, 0.4, 'à mon étal')) return;
        const c = deEtal(m, etal);
        for (const cs of [...j.fiche.sac.cases]) if (cs && !OBJETS[cs.id].nourrit && cs.id !== 'arme' && !cs.id.startsWith('outil') || (cs && ['farine', 'pain'].includes(cs.id))) b.noter('geste', poserDans(m, c, cs!.id, cs!.n));
        return;
      }
      if (h >= 8 && h < 18) {
        if (!b.aller(etal.point, 0.4, 'à mon étal')) return;
        if (!sonEtalIci(m)) b.noter('bug', 'devant mon étal, mais E ne le propose pas');
        const avant = j.fiche.bourse;
        b.attendreJusqua(Math.min(18, Math.floor(h) + 2));
        if (j.fiche.bourse > avant) b.noter('geste', `vendu à l’étal : +${j.fiche.bourse - avant}`);
        return;
      }
      b.attendreUnPeu(1);
    },
  }),

  cour: () => ({
    nom: 'la cour : chevalier, mariage, trône', etapes: ['une épée', 'un haut fait', 'le roi m’apprécie', 'chevalier', 'marié à la famille royale', 'roi'],
    verifier(b) {
      const m = b.m, j = m.joueur, pl = j.place?.place;
      if (compter(j.fiche.sac, 'arme') > 0) b.etape('une épée');
      if (j.fiche.hautsFaits.length) b.etape('un haut fait');
      const roi = m.habitants.find((h) => !h.fiche.mort && estRoi(h.p) && h.p.royaume === 'plaines');
      if (roi && avisDe(m.societe.relations, roi.p.id, 'joueur') >= REGLAGES.relations.paliers.ami) b.etape('le roi m’apprécie');
      if (pl && estDeLaCour(pl)) b.etape('chevalier');
      const cj = m.habitants.find((h) => h.p.id === j.fiche.conjoint);
      if (cj && (estRoi(cj.p) || m.habitants.some((x) => estRoi(x.p) && cj.p.parents?.includes(x.p.id)))) b.etape('marié à la famille royale');
      if (pl && estRoi(pl)) { b.etape('roi'); b.fini = true; }
    },
    jouer(b) {
      if (b.vivre()) return;
      const m = b.m, j = m.joueur, h = b.heure, f = j.fiche;
      // 1. Une épée.
      if (compter(f.sac, 'arme') === 0) { if (f.bourse >= prixLePlusBas(b, 'arme') && h >= 8 && h < 17) acheter(b, 'arme'); else gagnerSaVie(b); return; }
      // 2. Un haut fait : vaincre un chef de bande (le plus proche).
      if (!f.hautsFaits.length) {
        if (f.pv < f.pvMax * 0.8 || h < 8 || h > 17) { b.attendreUnPeu(2); return; }
        const chef = m.habitants.filter((x) => !x.fiche.mort && estChef(x.p)).sort((x, y) => Math.hypot(x.x - j.x, x.y - j.y) - Math.hypot(y.x - j.x, y.y - j.y))[0];
        if (!chef) { b.noter('gene', 'plus de chef de bande à vaincre'); gagnerSaVie(b); return; }
        if (!approcher(b, chef, false, `affronter ${chef.p.prenom} (chef de bande)`)) return;
        for (let k = 0; k < 40 && !chef.fiche.mort && chef.fiche.koJusqua === null && j.fiche.koJusqua === null; k++) {
          if (Math.hypot(chef.x - j.x, chef.y - j.y) > 0.22 && !approcher(b, chef)) break;
          b.dit(frapper(m)); b.pas(0, 0, 0.5);
        }
        b.noter('geste', chef.fiche.koJusqua !== null ? `j'ai vaincu ${chef.p.prenom}` : `je n'ai pas vaincu ${chef.p.prenom}`);
        return;
      }
      // 3. Que le roi des plaines m'apprécie, puis l'adoubement.
      const roi = m.habitants.find((x) => !x.fiche.mort && estRoi(x.p) && x.p.royaume === 'plaines');
      if (!roi) { b.noter('gene', 'pas de roi dans les plaines'); b.attendreUnPeu(2); return; }
      if (!(j.place?.place && estDeLaCour(j.place.place))) {
        if (!adoubementImpossible(m, roi)) { if (approcher(b, roi)) b.noter('geste', b.dit(adouber(m, roi))); return; }
        if (h >= 9 && h < 18 && b.jourParle !== b.jour && f.bourse > 45) { b.jourParle = b.jour; seFaireApprecier(b, roi); return; }
        gagnerSaVie(b); return;
      }
      // 4. Épouser quelqu'un de la famille royale (l'enfant du roi, sinon un noble), puis attendre la couronne.
      if (!j.fiche.conjoint) {
        const cible = m.habitants.filter((x) => !x.fiche.mort && estDeLaCour(x.p) && x.p.royaume === 'plaines' && !x.fiche.conjoint && !estRoi(x.p)).sort((x, y) => Number(!!y.p.parents?.includes(roi.p.id)) - Number(!!x.p.parents?.includes(roi.p.id)))[0];
        if (!cible) { b.noter('gene', 'personne à épouser dans la famille royale'); b.attendreUnPeu(3); return; }
        if (!mariageImpossible(m, cible)) { if (approcher(b, cible)) b.noter('geste', b.dit(marier(m, cible))); return; }
        if (h >= 9 && h < 18 && b.jourParle !== b.jour) { b.jourParle = b.jour; seFaireApprecier(b, cible, 30); b.noter('geste', `mariage : ${mariageImpossible(m, cible)}`); tenirCompagnie(b, cible, 4); return; }
      }
      // (Chevalier : siéger à la cour.)
      if (h >= 8 && h < 18) aSonPoste(b, 18); else b.attendreUnPeu(2);
    },
  }),

  bande: () => ({
    nom: 'bandit → chef de bande', etapes: ['bandit', 'sa part au coffre', 'une embuscade', 'chef de bande'],
    verifier(b) {
      const pl = b.m.joueur.place?.place;
      if (pl && estBandit(pl)) b.etape('bandit');
      if (embuscadeDuJoueur(b.m)?.phase === 'guet' && enEmbuscade(b.m)) b.etape('une embuscade');
      if (pl && estChef(pl)) { b.etape('chef de bande'); if (b.etapes.length >= 4) b.fini = true; }
    },
    jouer(b) {
      const m = b.m, j = m.joueur, camp = campDuJoueur(m), e = embuscadeDuJoueur(m);
      // (Un bandit mange au coffre de sa bande.)
      const coffre = reserves(m).find((x) => x.boutique?.id === camp), repas = coffre?.boutique && (Object.keys(coffre.boutique.stock) as IdObjet[]).find((id) => OBJETS[id].nourrit && (coffre.boutique!.stock[id] ?? 0) > 0);
      if (coffre && repas && !e && j.fiche.faim < 50 && !j.fiche.sac.cases.some((c) => c && OBJETS[c.id].nourrit)) { if (b.interrompu()) return; if (b.aller(coffre.point, 0.3, 'manger au coffre de la bande')) b.noter('geste', b.dit(prendreDans(m, deReserve(m, coffre), repas, 2))); }
      if (e ? b.interrompu() : b.vivre()) return;
      if (!camp) {
        // D'abord une épée (elle compte pour le chef, et pour le duel), puis demander au chef le plus proche qui veut de moi.
        if (compter(j.fiche.sac, 'arme') === 0) { if (j.fiche.bourse >= prixLePlusBas(b, 'arme')) acheter(b, 'arme'); else gagnerSaVie(b); return; }
        const chef = m.habitants.filter((x) => !x.fiche.mort && estChef(x.p) && !refusDuChef(m, x.p.maison, 'joueur')).sort((x, y) => Math.hypot(x.x - j.x, x.y - j.y) - Math.hypot(y.x - j.x, y.y - j.y))[0];
        if (!chef) { b.noter('gene', 'aucun chef ne veut de moi'); gagnerSaVie(b); return; }
        if (approcher(b, chef, false, `demander à ${chef.p.prenom} à rejoindre sa bande`)) b.noter('geste', b.dit(rejoindreLaBande(m, chef)));
        return;
      }
      // En embuscade : suivre le chef, puis attendre dans son buisson.
      if (e) {
        if (e.buissons.joueur) { if (b.aller(e.buissons.joueur, 0.3, 'mon buisson')) b.attendreUnPeu(0.25); return; }
        const chef = m.habitants.find((x) => x.p.id === e.membres[0]); if (chef) approcher(b, chef, false, 'suivre le chef'); b.attendreUnPeu(0.1); return;
      }
      const r = coffre!, h = b.heure;
      const poser = [...new Set(j.fiche.sac.cases.filter((c) => c && c.id !== 'arme' && !c.id.startsWith('outil') && !(OBJETS[c.id].nourrit && compter(j.fiche.sac, c.id) <= 2)).map((c) => c!.id))];
      if (h >= 18) {
        if (!b.aller(r.point, 0.3, 'au coffre de la bande')) return;
        for (const id of poser) b.noter('geste', b.dit(poserDans(m, deReserve(m, r), id, compter(j.fiche.sac, id))));
        const part = deReserve(m, r).part;
        if (part?.oeufs()) { b.noter('geste', b.dit(part.prendre())); b.etape('sa part au coffre'); }
        b.attendreUnPeu(1); return;
      }
      // Le matin, rester près du coffre (le chef vient y chercher les siens) ; une fois l'embuscade faite, le défier.
      if (h >= 7 && h < 10) { if (b.aller(r.point, 0.5, 'attendre le chef au camp')) b.attendreUnPeu(0.25); return; }
      const chef = m.habitants.find((x) => !x.fiche.mort && estChef(x.p) && x.p.maison === camp);
      if (chef && !m.duel && b.etapes.some((x) => x.nom === 'une embuscade') && !duelImpossible(m, chef)) {
        if (!approcher(b, chef, false, `défier ${chef.p.prenom}`)) return;
        b.noter('geste', b.dit(defierLeChef(m, chef)));
        for (let k = 0; k < 60 && m.duel; k++) { if (Math.hypot(chef.x - j.x, chef.y - j.y) > 0.22 && !approcher(b, chef)) break; b.dit(frapper(m)); b.pas(0, 0, 0.5); }
        b.noter('geste', (j.place?.place && estChef(j.place.place)) ? `j'ai battu ${chef.p.prenom} : je suis le chef` : `${chef.p.prenom} a gagné le duel`);
        return;
      }
      aSonPoste(b, 18);
    },
  }),

  poule: () => ({
    nom: 'voleur de poule', etapes: ['la poule volée', 'la poule vendue'],
    verifier(b) {
      if (b.m.economie.pouleChez === 'joueur') b.etape('la poule volée');
      if (b.etapes.some((e) => e.nom === 'la poule volée') && b.m.economie.pouleChez !== 'joueur' && b.notes.some((n) => n.texte.startsWith('Tu vends la poule'))) { b.etape('la poule vendue'); b.fini = true; }
    },
    jouer(b) {
      const m = b.m, nuit = b.heure >= REGLAGES.vie.heureCoucher || b.heure < 5, aLaPoule = m.economie.pouleChez === 'joueur';
      // (La nuit, il veille pour voler ; avec la poule, il dort : on vend de jour, à un roi éveillé.)
      if (b.vivre(nuit && !aLaPoule)) return;
      // Le voleur fait la sieste l'après-midi (le soir, on dort jusqu'au matin), pour être éveillé quand le roi dort.
      if (m.economie.pouleChez !== 'joueur' && b.heure >= 14 && b.heure < REGLAGES.vie.heureCoucher - 1 && m.joueur.fiche.fatigue < 55) { b.dormir(); return; }
      // (Le joueur automatique sait qui tient la poule : un joueur l'apprendrait en écoutant ; noté dans le rapport.)
      if (m.economie.pouleChez === 'joueur') {
        const roi = m.habitants.filter((x) => !x.fiche.mort && estRoi(x.p) && m.economie.tresors[x.p.royaume] > 0).sort((x, y) => m.economie.tresors[y.p.royaume] - m.economie.tresors[x.p.royaume])[0];
        if (roi && approcher(b, roi, false, `vendre la poule au roi ${roi.p.prenom}`)) b.noter('geste', b.dit(vendrePoule(m, roi)));
        return;
      }
      const qui = m.habitants.find((x) => x.p.id === m.economie.pouleChez);
      if (!qui) { b.noter('gene', `la poule n'est pas portée par quelqu'un (${m.economie.pouleChez}) : je ne sais pas la voler`); b.attendreUnPeu(4); return; }
      // (Décidé : la poule d'un roi se vole la nuit, pendant qu'il dort ; une porte fermée se crochète.)
      // Le jour, il gagne sa vie ; la nuit, il attend que le détenteur dorme.
      if (qui.intention?.sorte !== 'dort') { if (nuit) b.attendreUnPeu(0.5); else gagnerSaVie(b); return; }
      const pf = () => porteFermeeIci(m);
      for (let k = 0; k < 3 && !approcher(b, qui, true, `voler la poule à ${qui.p.prenom}`); k++) {
        const porte = m.terrain.batiments.filter((x) => porteFermee(m, x)).sort((x, y) => Math.hypot(x.porte[0] - qui.x, x.porte[1] - qui.y) - Math.hypot(y.porte[0] - qui.x, y.porte[1] - qui.y))[0];
        if (!porte || !b.aller(porte.porte, 0.3, `la porte de ${porte.nom}`) || !pf()) return;
        b.noter('geste', b.dit(crocheter(m, pf()!)));
        b.laisserFiler();
      }
      if (Math.hypot(qui.x - m.joueur.x, qui.y - m.joueur.y) > 0.25) return;
      const v = volIci(m);
      if (!v || cibleProche(m) !== qui) { b.noter('gene', `dans le dos de ${qui.p.prenom}, mais je ne peux pas le voler`); return; }
      if (!v.possible) { b.noter('gene', `${qui.p.prenom} me voit venir`); b.attendreUnPeu(0.5); return; }
      b.noter('geste', b.dit(voler(m)));
    },
  }),
};

