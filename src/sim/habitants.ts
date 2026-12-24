// Les habitants : les 153 PNJ de contenu/pnj.json, leur lit, leur travail, leur journée.
// Le cerveau : une réaction passe avant une mission, qui passe avant la journée ; chaque décision
// s'écrit « Quand · Si · Alors · Sinon » et garde sa raison (on la lit dans le mode triche).
import { accord, gesteDuTravail, pronom } from './mots';
import { recolteDe } from './production';
import { armeParLeRoi, metierLibre, estDeLaCour } from './capacites';

import { etatDeDepart, intentionDeCourse, type Economie, type EtatEco } from './economie';
import { trouverChemin, praticable as estPraticable, type Navigation } from './chemins';
import { PNJ, type Pnj } from './donnees';
export type { Pnj };
import { hash, type Pt } from './geo';
import { ajouter, compter, OBJETS, type IdObjet } from './objets';
import { REGLAGES } from './reglages';
import { versOu } from './vue';
import { ajouterTrait, traitsDuDepart } from './traits';
import { pvMaxDe } from './loi';
import { type Terrain } from './terrain';
import { dans, lireHeure, type Horloge } from './temps';
import { effetFaim, effetFatigue, fatiguer, reposer, type Fiche, type Lit } from './fiche';
import { AU_TRAVAIL, enCours, RECOLTER, type Intention, type Mission, type Reaction, type Sorte, type Suivi } from './cerveau';
import { arriverSurUnePlace, peserSonEtal } from './marchands';
import { avancerLeLong, doitRecalculer, suivreDePres } from './marcher';
import { aVue } from './vue';

/** Les quatre façons de travailler. */
type Facon = 'lieu' | 'boutique' | 'tournee' | 'sieger';
export interface Travail {
  nom: string; facon: Facon; points: Pt[];
  /** L'herboriste fait sa tournée en forêt le matin, puis tient boutique (décidé). */
  tourneeDuMatin?: Pt[];
  /** Le lieu partagé avec ses collègues (une boutique) : un comptoir, puis des établis. */
  lieu?: LieuDeTravail;
  /** Le quart de nuit (déc. 2026 : des gardes de nuit, au guet et en ville) : toute sa journée est décalée de douze heures. */
  quart?: 'nuit';
  /** Ce qu'on y récolte à la main (le journalier : ce que le sol offre là). */
  recolte?: IdObjet;
}
/** Un lieu de travail partagé (décidé après les tests de la V1) : un comptoir, puis des établis. Le premier qui vient travailler
 *  tient le comptoir (c'est lui qui vend) ; les autres travaillent à l'établi ; quand le comptoir se libère, un autre le reprend. */
export interface LieuDeTravail { nom: string; postes: Pt[]; tenus: (string | null)[]; porte: Pt }
export interface Habitant {
  p: Pnj;
  x: number; y: number;
  /** Là où il regarde (une direction ; la flèche au sol) : il voit devant lui, rien dans son dos (décidé, comme le MVP). */
  regard: Pt;
  /** Le poste qu'il tient dans un lieu partagé (0 : le comptoir ; sinon un établi). */
  poste: { lieu: LieuDeTravail; i: number } | null;
  couchage: Pt; chezSoi: string;
  /** La sorte de son lit (une maison, la taverne, un abri, par terre au camp) : elle fixe jusqu'où il se repose. */
  litSorte: Lit;
  /** La taverne de son royaume : on y va à la louée (7 h-8 h) quand on cherche une place ou une commande. */
  taverne: Pt;
  travail: Travail | null;
  soiree: { point: Pt; nom: string };
  intention: Intention | null;
  chemin: Pt[]; etape: number; pause: number;
  /** La tournée qu'il a laissée (on lui a parlé, il a mangé, fui…) : il la reprend où il en était. */
  laissee?: { it: Intention; etape: number } | null;
  /** Celui qu'on suit : le point où on l'a vu quand on a calculé le chemin (on recalcule s'il s'en est éloigné). */
  vise?: Pt | null;
  /** Planté sans chemin, loin de son but, depuis… (on recalcule au bout d'un moment). */
  planteDepuis?: number;
  /** Le chemin reste à calculer (on étale les calculs sur plusieurs images). */
  aCalculer: boolean;
  /** Un léger décalage de l'heure, propre à chacun : tout le monde ne part pas à la même minute. */
  decalage: number;
  /** Sa fiche (le tronc commun) : sac, bourse, faim, épée, points de vie, traits, étoiles, prison — comme le joueur. */
  fiche: Fiche;
  /** Sa vie économique : son outil, sa course en cours. */
  eco: EtatEco;
  /** Sa vie : sa naissance (en jours), ses naissances, depuis quand il cherche une place, sa commande. */
  vie: Vie;
}
interface Vie {
  /** Le jour de sa naissance (négatif pour ceux qui sont nés avant le début) ; l'âge = (jour - naissance) / années. */
  naissance: number;
  /** Sa mort a été traitée (héritage, place libérée). */
  enterre: boolean;
  /** Le jour où le couple a eu son dernier enfant. */
  derniereNaissance: number;
  /** Le journalier : depuis quand il cherche une place (pour les migrations). */
  sansPlaceDepuis: number;
  /** Le jour où il a pris sa place (on ne la quitte pas avant d'avoir pu en vivre). */
  placeLe?: number;
  /** La dernière nuit où il a eu son lit à la taverne (payé en y arrivant). */
  litLe?: number;
  /** Une réaction (fuir, poursuivre, se battre, prévenir un garde) : elle passe avant tout (réaction > mission > journée). */
  reaction?: Reaction | null;
  /** Une mission (la tournée de l'impôt, une escorte, un raid…) : pendant ses heures, elle passe avant la journée. */
  mission?: Mission | null;
  /** Depuis quand il est dans une bande (au bout d'un moment, il revient s'il le peut). */
  bandeDepuis?: number;
  /** Le dernier jour où il est venu à la louée (on compte tous ceux qui sont passés entre 7 h et 8 h). */
  louee?: number;
  /** De quoi il est mort (la faim, sinon la vieillesse). */
  cause?: 'vieillesse' | 'faim' | 'violence';
  /** La commande de l'ardoise qu'il a prise. */
  commande: { id: number; objet: IdObjet; n: number; vers: Pt; ou: Pt; nom: string } | null;
  /** Le chantier où il est embauché (à la louée, jusqu'à ce qu'il soit fini) ; l'argent de la caisse qu'il porte, et ce qu'il en a acheté pour le chantier. */
  chantier?: { id: number; point: Pt; nom: string; porte: number; rapporte: Partial<Record<IdObjet, number>> } | null;
}

/** Ce qui manque dans les données pour placer quelqu'un (le test exige que ce soit vide). */
export const introuvables: string[] = [];
/** Le prénom et le nom. */
export const nom = (h: Habitant): string => `${h.p.prenom} ${h.p.nom}`;
export { peutAgir, peutParler, present, librePourUneMission, decalageDe } from './presence';
import { creerPlaceur, travailDeJournalier, type Placeur } from './placeur';
export { creerPlaceur, type Placeur } from './placeur';
import { decalageDe } from './presence';

/** (Re)place quelqu'un : son lit (selon sa maison et son rang parmi ceux qui y dorment), son travail, sa soirée. */
export function placer(h: Habitant, pl: Placeur, rang: number): void {
  const l = pl.lit(h.p.maison, h.p.id, rang);
  if (l) { h.couchage = l.couchage; h.chezSoi = l.chezSoi; h.litSorte = l.sorte; }
  else if (!h.couchage) { introuvables.push(`${h.p.prenom} ${h.p.nom} : pas de lit (${h.p.maison})`); h.couchage = pl.praticable([50, 50], 5); h.chezSoi = 'dehors'; h.litSorte = 'terre'; }
  h.travail = pl.travail(h.p, h.couchage);
  h.soiree = pl.soiree(h.p, h.couchage, h.chezSoi);
  const tav = pl.taverne(h.p.royaume);
  h.taverne = tav ? pl.praticable([tav.x + (hash(h.p.id.length * 2.1, h.p.id.charCodeAt(0)) - 0.5) * (tav.w - 0.4), tav.y + (hash(h.p.id.charCodeAt(1), 3.7) - 0.5) * (tav.h - 0.4)]) : h.soiree.point;
  h.intention = null; h.chemin = []; h.aCalculer = false;
}

/** Une nouvelle personne (au départ, une naissance, un naufragé). */
export function nouvelHabitant(p: Pnj, pl: Placeur, rang: number, naissance: number, ou?: Pt, sansRien = false, traits: string[] = []): Habitant {
  const decalage = (hash(p.id.length * 3.3 + p.nom.length, p.prenom.charCodeAt(0) + p.id.charCodeAt(1)) - 0.5) * REGLAGES.journee.decalage;
  const h = {
    p, x: 0, y: 0, regard: [0, 1] as Pt, poste: null, couchage: null as unknown as Pt, chezSoi: '', litSorte: 'maison' as Lit, taverne: [0, 0] as Pt, travail: null, soiree: { point: [0, 0] as Pt, nom: '' }, intention: null,
    chemin: [], etape: 0, pause: 0, aCalculer: false, decalage, ...etatDeDepart(p.role, p.oeufs, p.outil, sansRien, traits),
    vie: { naissance, enterre: false, derniereNaissance: -999, sansPlaceDepuis: 0, commande: null },
  } as Habitant;
  placer(h, pl, rang);
  h.fiche.pvMax = h.fiche.pv = pvMaxDe(traits);
  h.fiche.conjoint = p.conjoint ?? null;
  // Au départ, les outils et les épées ne sont pas neufs (sinon, tous cassent le même jour) ; les gardes ont leur épée.
  if (!sansRien) {
    const usage = 0.15 + 0.85 * hash(p.id.length * 5.1 + p.prenom.length, p.id.charCodeAt(0) * 1.9 + p.nom.length);
    h.eco.outil.usure = Math.ceil(h.eco.outil.usure * usage);
    // Les gardes, et les nobles (décidé, déc. 2026 : ils se battent en dernier recours), ont une épée.
    if (armeParLeRoi(p)) { ajouter(h.fiche.sac, 'arme', 1); h.fiche.arme = Math.ceil(REGLAGES.economie.dureeArme * usage); }
  }
  [h.x, h.y] = ou ?? h.couchage;
  return h;
}

export function creerHabitants(t: Terrain, nv: Navigation, pl = creerPlaceur(t, nv)): Habitant[] {
  introuvables.length = 0;
  const occupants = new Map<string, number>();
  const habitants: Habitant[] = [];
  for (const p0 of PNJ) {
    const p = { ...p0 };
    const r = occupants.get(p.maison) ?? 0; occupants.set(p.maison, r + 1);
    // Les anniversaires sont étalés dans l'année (personne ne meurt à la même minute).
    const naissance = -(p.age + hash(p.id.length * 5.1, p.id.charCodeAt(0) * 1.9 + p.id.charCodeAt(3)) * 0.99) * REGLAGES.vie.anneeEnJours;
    const parents = (p.parents ?? []).map((id) => PNJ.find((x) => x.id === id)?.role ?? '');
    const h = nouvelHabitant(p, pl, r, naissance, undefined, false, traitsDuDepart(p.id, p.age, p.role, parents));
    if (p.travail && !h.travail) introuvables.push(`${p.prenom} ${p.nom} : travail introuvable (${p.travail})`);
    if (estDeLaCour(p) && !h.travail) introuvables.push(`${p.prenom} ${p.nom} : pas de siège`);
    habitants.push(h);
  }
  return habitants;
}

const H = (h: number) => `${Math.floor(h)} h`;
const VERBES: Record<Facon, [string, string, Sorte]> = {
  lieu: ['travaille', '⚒', 'travail'], boutique: ['tient boutique', '⚒', 'comptoir'], tournee: ['fait sa tournée', '🚶', 'tournee'], sieger: ['siège', '👑', 'siege'],
};

/** Il cherche une meilleure place (décidé : changer de métier pour mieux) : un métier libre qui rapporte moins d'une journée de journalier. */
export const chercheMieux = (h: Habitant): boolean => metierLibre(h.p) && h.eco.revenu < REGLAGES.vie.chercherMieuxSous;

/** La journée commune, règle par règle. */
function journee(h: Habitant, heure: number): Intention {
  const p = h.p, tr = h.travail, il = pronom(p);
  const ici = (sorte: Sorte, activite: string, bulle: string, raison: string, vers: Pt): Intention => ({ sorte, activite, bulle, raison, vers: [vers], tournee: false });
  const finTravail = p.role === 'tavernier' ? 23 : 22;
  // Quand il fait nuit · Alors dormir chez soi.
  // (En chemin, il est éveillé : il voit, on lui parle ; 24/12, « un pnj bouge alors qu'il dort ».)
  if (heure >= finTravail || heure < 6) {
    const so = h.intention?.sorte, pres = Math.hypot(h.x - h.couchage[0], h.y - h.couchage[1]) < REGLAGES.journee.loinDuBut;
    if (pres && (so === 'dort' || (so === 'coucher' && !h.chemin.length && !h.aCalculer)))
      return { sorte: 'dort', activite: 'dort', bulle: '💤', raison: `Quand il est ${H(heure)} (la nuit) · Alors ${il} dort (${h.chezSoi})`, vers: [], tournee: false };
    return ici('coucher', 'va se coucher', '🌙', `Quand il est ${H(heure)} (la nuit) · Alors ${il} va se coucher (${h.chezSoi})`, h.couchage);
  }
  // Quand c'est le matin · Alors se lever et manger.
  if (heure < 7) return ici('leve', 'se lève', '🍞', `Quand il est ${H(heure)} (le réveil) · Alors ${il} se lève et mange chez soi`, h.couchage);
  // Quand c'est la louée · Si journalier, ou mal payé dans un métier libre · Alors aller à la taverne (décidé : 7 h-8 h).
  if (heure < 8 && (!tr || p.role === 'journalier')) return ici('louee', 'à la louée', '📋', `Quand il est 7 h (la louée) · Si ${il} n'a pas de place · Alors ${il} va à la taverne`, h.taverne);
  if (heure < 8 && chercheMieux(h)) return ici('louee', 'à la louée', '📋', `Quand il est 7 h (la louée) · Si sa place rapporte peu · Alors ${il} va lire l'ardoise`, h.taverne);
  // Quand c'est midi · Si sa maison est proche · Alors manger chez soi · Sinon manger sur place.
  if (dans(REGLAGES.plages.midi, heure) && tr) {
    const loin = Math.hypot(h.couchage[0] - tr.points[0][0], h.couchage[1] - tr.points[0][1]);
    if (loin < REGLAGES.journee.maisonProche) return ici('mange', 'mange', '🍲', `Quand il est midi · Si sa maison est proche · Alors ${il} rentre manger`, h.couchage);
    return { sorte: 'mange', activite: 'mange sur place', bulle: '🍲', raison: `Quand il est midi · Si sa maison est loin · Alors ${il} mange sur place (${tr.nom})`, vers: [], tournee: false };
  }
  // Quand c'est l'heure du travail · Si une place · Alors travailler, selon sa façon · Sinon chercher du travail.
  // (Celui qui tient le comptoir d'une boutique, ou son étal, reste jusqu'au soir : c'est là qu'on fait ses courses ; décidé après
  // les tests de la V2, avec la règle « on ne commerce qu'avec un stand tenu ».)
  const tientLeStand = !!tr && ((tr.lieu && h.poste?.lieu === tr.lieu && h.poste.i === 0) || (tr.facon === 'boutique' && !tr.lieu));
  if (heure < REGLAGES.journee.finTravail || (p.role === 'tavernier' && heure < finTravail) || (tientLeStand && heure < REGLAGES.journee.finBoutique)) {
    if (tr) {
      if (tr.tourneeDuMatin && heure < 12) return { sorte: 'cueille', activite: 'cueille en forêt', bulle: '🌿', raison: `Quand c'est le matin · Si ${il} est herboriste · Alors ${il} fait sa tournée en forêt`, vers: tr.tourneeDuMatin, tournee: true };
      if (tr.lieu) {
        const i = prendrePoste(h, tr.lieu);
        return i === 0
          ? { sorte: 'comptoir', activite: `tient boutique (${tr.nom})`, bulle: '⚒', raison: `Quand il est ${H(heure)} (le travail) · Si le comptoir est libre (${tr.nom}) · Alors ${il} tient boutique (${il} vend)`, vers: [tr.lieu.postes[0]], tournee: false }
          : { sorte: 'etabli', activite: `${gesteDuTravail(p.role)[0]} (${tr.nom})`, bulle: gesteDuTravail(p.role)[1], raison: `Quand il est ${H(heure)} (le travail) · Si quelqu'un tient déjà le comptoir · Alors ${il} travaille à l'établi`, vers: [tr.lieu.postes[i]], tournee: false };
      }
      const [v0, i0, sorte] = VERBES[tr.facon], [verbe, icone] = tr.facon === 'lieu' ? gesteDuTravail(p.role, recolteDe(h)[0]) : [v0, i0];
      return { sorte, activite: `${verbe} (${tr.nom})`, bulle: icone, raison: `Quand il est ${H(heure)} (le travail) · Si ${il} a une place (${tr.nom}) · Alors ${il} ${verbe}`, vers: tr.points, tournee: tr.facon === 'tournee' };
    }
    return ici('cherche', 'cherche du travail', '❔', `Quand il est ${H(heure)} (le travail) · Si ${il} n'a pas de place · Alors ${il} attend à la taverne`, h.taverne);
  }
  // Quand c'est le soir · Alors la taverne, le feu du camp, ou chez soi.
  return ici('soir', `le soir (${h.soiree.nom})`, h.soiree.point === h.couchage ? '🏠' : '🍺', `Quand il est ${H(heure)} (le soir) · Alors ${il} passe la soirée : ${h.soiree.nom}`, h.soiree.point);
}

/** Prendre un poste dans un lieu partagé : le comptoir s'il est libre (on y monte depuis l'établi), sinon le premier établi libre. */
function prendrePoste(h: Habitant, l: LieuDeTravail): number {
  if (h.poste && h.poste.lieu !== l) libererPoste(h);
  if (h.poste && (h.poste.i === 0 || l.tenus[0] !== null)) return h.poste.i;
  if (h.poste) libererPoste(h);
  let i = l.tenus.findIndex((x) => x === null);
  if (i < 0) i = l.postes.length - 1; // plus d'établi libre : on se serre au dernier
  else l.tenus[i] = h.p.id;
  h.poste = { lieu: l, i };
  return i;
}
/** Quitter son poste (on s'en va, on mange, on meurt). */
function libererPoste(h: Habitant): void {
  if (h.poste && h.poste.lieu.tenus[h.poste.i] === h.p.id) h.poste.lieu.tenus[h.poste.i] = null;
  h.poste = null;
}

/** Une commande de l'ardoise (une mission, v0.6) : pendant les heures de travail, récolter à la main, puis livrer. */
function intentionDeCommande(h: Habitant, heure: number): Intention | null {
  const c = h.vie.commande;
  if (!c || heure < 8 || heure >= REGLAGES.journee.finTravail) return null;
  const il = pronom(h.p), nom = OBJETS[c.objet].nom;
  if (compter(h.fiche.sac, c.objet) >= c.n || compter(h.fiche.sac, c.objet) >= OBJETS[c.objet].pile * 2)
    return { sorte: 'livre', activite: `livre une commande (${c.nom})`, bulle: '📦', raison: `Quand ${il} a de quoi remplir sa commande · Alors ${il} va la livrer (${c.nom})`, vers: [c.vers], tournee: false };
  return { sorte: 'ramasse', activite: `ramasse ${nom} (commande)`, bulle: '🪓', raison: `Quand ${il} a pris une commande à la louée (${c.n} ${nom} pour ${c.nom}) · Alors ${il} va les récolter à la main`, vers: [c.ou], tournee: false };
}

/** Un chantier : pendant les heures de travail, on y va (on y travaille, on y rapporte les matières). */
function intentionDeChantier(h: Habitant, heure: number): Intention | null {
  const c = h.vie.chantier;
  if (!c || heure < 8 || heure >= REGLAGES.journee.finTravail) return null;
  const il = pronom(h.p);
  return { sorte: 'chantier', activite: `travaille au chantier (${c.nom})`, bulle: '🔨', raison: `Quand ${il} a été embauché${accord(h.p)} à la louée · Alors ${il} travaille au chantier (${c.nom}), payé${accord(h.p)} à l'heure`, vers: [c.point], tournee: false };
}

/** Le cerveau : une réaction > une mission > la journée. (Réactions et missions arrivent avec la loi et l'ardoise.) */
function decider(h: Habitant, horloge: Horloge): Intention {
  // Assommé : il ne bouge plus jusqu'à ce qu'il revienne à lui.
  if (h.fiche.koJusqua !== null && horloge.t < h.fiche.koJusqua) return { sorte: 'assomme', activite: 'assommé', bulle: '💫', raison: `Quand on l'a assommé · Alors ${pronom(h.p)} reste à terre`, vers: [], tournee: false };
  if (h.fiche.koJusqua !== null) { h.fiche.koJusqua = null; h.fiche.pv = Math.max(h.fiche.pv, Math.ceil(h.fiche.pvMax / 2)); }
  // Prisonnier (arrêté, ou pris dans un raid) : on l'emmène, puis il reste dans la cellule jusqu'à sa sortie (le matin ; la paix, ou au
  // bout de quelques jours, pour un prisonnier de guerre).
  const pr = h.fiche.prisonnier;
  if (pr && horloge.t < pr.jusqua) return { sorte: 'prisonnier', activite: pr.escorte ? `est emmené${accord(h.p)} au cachot (${pr.chez})` : `est au cachot (${pr.chez})`, bulle: '⛓', raison: `Quand on l'a pris · Alors ${pronom(h.p)} ${pr.escorte ? 'suit qui l’emmène' : 'reste dans la cellule'} (${pr.chez})`, vers: [pr.ou], tournee: false };
  if (pr) { h.fiche.prisonnier = null; h.fiche.saufConduit = horloge.t + REGLAGES.dureeJournee / 4; }
  // Une réaction passe avant tout (décidé : réaction > mission > journée).
  const r = h.vie.reaction;
  if (r && horloge.t < r.jusqua) return r;
  if (r) h.vie.reaction = null;
  return plan(h, horloge);
}

/** Ce qu'il ferait, sans réaction : son devoir (une mission), ses courses, son chantier, sa commande, sa journée. */
export function plan(h: Habitant, horloge: Horloge): Intention {
  const heure = (lireHeure(horloge).heure + decalageDe(h) + 24) % 24;
  const m = h.vie.mission, mission = m && heure >= m.heures[0] && heure < m.heures[1] ? m : null;
  // Le devoir (une mission) passe avant ses courses, sauf quand la faim presse (après les tests de la V2 : un soldat ne quittait plus son raid pour vendre sa récolte).
  const course = intentionDeCourse(h), faim = h.fiche.faim < REGLAGES.economie.urgence;
  return (mission && !faim ? mission : course) ?? mission ?? intentionDeChantier(h, heure) ?? intentionDeCommande(h, heure) ?? journee(h, heure);
}

/** Où est celui qu'on suit (un habitant, le joueur, un monstre) ; null s'il n'est plus là. */
export type OuEst = (s: Suivi) => { x: number; y: number } | null;

/** Suivre quelqu'un (la seule façon de le faire) : tout près et sans mur entre eux, droit sur lui jusqu'à la distance voulue, en lui
 *  faisant face ; plus loin, un chemin, recalculé seulement s'il s'est éloigné du point visé (d'autant moins souvent qu'il est loin). */
function suivreQuelquun(h: Habitant, nv: Navigation, s: Suivi, p: { x: number; y: number }): void {
  if (suivreDePres(h, nv.t, p, s.pres)) { h.aCalculer = false; h.vise = [p.x, p.y]; return; }
  if (doitRecalculer(h.vise, p, h) || (!h.chemin.length && !h.aCalculer)) { h.vise = [p.x, p.y]; h.intention!.vers = [[p.x, p.y]]; h.etape = 0; h.aCalculer = true; }
}

/** Arrivé à un point : à moins de… ; ou au bout de son chemin vers ce point (aussi près qu'on peut y aller : le point est dans un mur,
 *  ou hors d'atteinte). C'est la marche qui le sait : pas besoin d'attendre « un moment » pour deviner qu'on n'ira pas plus loin. */
export function arriveA(h: Habitant, point: Pt, portee: number): boolean {
  if (Math.hypot(h.x - point[0], h.y - point[1]) < portee) return true;
  const but = h.intention?.vers.at(-1);
  return !h.chemin.length && !h.aCalculer && !!but && but[0] === point[0] && but[1] === point[1];
}

/** Personne ne se tient exactement sur quelqu'un (après les tests, déc. 2026 : plein de PNJ travaillaient au même point, on les
 *  confondait ; comme les postes des boutiques, mais partout) : arrivé, si quelqu'un se tient déjà là, on prend la première place libre
 *  autour (en commençant d'un côté propre à chacun). */
function placeLibre(h: Habitant, habitants: Habitant[], nv: Navigation): void {
  const J = REGLAGES.journee;
  const pris = (x: number, y: number) => habitants.some((o) => o !== h && !o.fiche.mort && !o.chemin.length && Math.hypot(o.x - x, o.y - y) < J.ecartPersonnes);
  if (!pris(h.x, h.y)) return;
  let k0 = 0; for (let i = 0; i < h.p.id.length; i++) k0 += h.p.id.charCodeAt(i);
  for (const r of J.placesAutour) for (let k = 0; k < 8; k++) {
    const a = ((k0 % 8) + k) * (Math.PI / 4), x = h.x + Math.cos(a) * r, y = h.y + Math.sin(a) * r;
    if (estPraticable(nv, x, y) && aVue(nv.t, h.x, h.y, x, y) && !pris(x, y)) { h.chemin = [[x, y]]; return; }
  }
}

/** La même chose à faire (on garde son chemin) : même code, même texte, et le même but (le même point, ou la même personne suivie). */
function memeIntention(a: Intention, b: Intention): boolean {
  if (a.sorte !== b.sorte || a.activite !== b.activite) return false;
  if (a.suit || b.suit) return !!a.suit && !!b.suit && a.suit.qui === b.suit.qui && a.suit.monstre === b.suit.monstre;
  return memesPoints(a.vers, b.vers);
}

/** Fait vivre les habitants pendant dt secondes de jeu. */
export function faireVivre(habitants: Habitant[], nv: Navigation, horloge: Horloge, dt: number, eco?: Economie, ouEst?: OuEst): void {
  let budget = REGLAGES.journee.cheminsParPas;
  for (const h of habitants) {
    if (h.fiche.mort) { if (h.poste) libererPoste(h); continue; }
    // Le marchand ruiné (plus un œuf, plus rien à vendre) devient journalier (décidé) : il récolte à la main.
    if (h.p.role === 'marchand' && h.travail?.facon === 'tournee' && h.fiche.bourse < REGLAGES.economie.marchandRuine && !h.fiche.sac.cases.some((c) => c && OBJETS[c.id].sorte !== 'nourriture')) {
      h.p = { ...h.p, role: 'journalier', travail: null };
      ajouterTrait(h.fiche.traits, 'a été ruiné');
      h.travail = travailDeJournalier(nv.t, nv, [h.x, h.y]);
      eco?.journal.push(`${h.p.prenom} ${h.p.nom}, ruiné, devient journalier`);
    }
    const it = decider(h, horloge);
    if (!h.intention || !memeIntention(h.intention, it)) {
      if (h.intention?.tournee) h.laissee = { it: h.intention, etape: h.etape };
      h.etape = it.tournee && h.laissee && memeIntention(h.laissee.it, it) ? h.laissee.etape : 0;
      h.intention = it; h.pause = 0; h.chemin = []; h.aCalculer = it.vers.length > 0; h.vise = it.suit ? it.vers[0] ?? null : null;
    }
    h.intention.raison = it.raison;
    // Quelqu'un qu'on suit : la marche le suit (personne d'autre ne touche au chemin).
    const suivi = h.intention.suit, ou = suivi && ouEst ? ouEst(suivi) : null;
    if (suivi && ou) suivreQuelquun(h, nv, suivi, ou);
    const fait = enCours(h);
    if (h.poste && fait !== 'comptoir' && fait !== 'etabli') libererPoste(h);
    if (h.aCalculer && budget > 0) {
      budget--; h.aCalculer = false;
      h.chemin = trouverChemin(nv, [h.x, h.y], h.intention.vers[h.etape]) ?? [];
    }
    // La fatigue (la même règle que le joueur) : on se repose dans son lit, on se fatigue éveillé (plus au travail).
    const heures = dt / (REGLAGES.dureeJournee / 24), so = h.intention.sorte;
    if (so === 'dort' && !h.chemin.length && Math.hypot(h.x - h.couchage[0], h.y - h.couchage[1]) < REGLAGES.journee.loinDuBut) { h.fiche.lit = h.litSorte; reposer(h.fiche, heures); }
    else if (so !== 'assomme' && so !== 'prisonnier') fatiguer(h.fiche, heures, RECOLTER.has(so) || AU_TRAVAIL.has(so) || so === 'chantier');
    // Avancer le long du chemin (fatigué, moins vite) ; arrivé, une place à soi (personne ne se tient exactement sur quelqu'un).
    const x0 = h.x, y0 = h.y, enRoute = h.chemin.length > 0;
    avancerLeLong(h, nv.t, REGLAGES.vitesseMarchePnj * dt * effetFatigue(h.fiche) * effetFaim(h.fiche));
    if (enRoute && !h.chemin.length && !h.intention.suit) placeLibre(h, habitants, nv);
    h.regard = versOu(h.regard, h.x - x0, h.y - y0);
    // À son poste : au comptoir, on fait face à la porte (aux clients) ; à l'établi, à son ouvrage (dos à la porte).
    if (h.poste && !h.chemin.length) { const p = h.poste.lieu.porte, s = h.poste.i === 0 ? 1 : -1; h.regard = versOu(h.regard, s * (p[0] - h.x), s * (p[1] - h.y)); }
    // Personne ne reste planté loin de son but (après les tests, déc. 2026 : après un combat, un garde et un marchand restaient là) :
    // sans chemin, loin de là où l'on va, on le recalcule au bout d'un moment.
    const but = h.intention.vers[h.etape] ?? h.intention.vers[0];
    const plante = !h.chemin.length && !h.aCalculer && !!but && !h.intention.suit && Math.hypot(but[0] - h.x, but[1] - h.y) > REGLAGES.journee.loinDuBut;
    if (plante) { h.planteDepuis ??= horloge.t; if (horloge.t - h.planteDepuis > REGLAGES.journee.relance) { h.planteDepuis = undefined; h.aCalculer = true; } }
    else h.planteDepuis = undefined;
    // Le matin, à son étal, un marchand se demande s'il gagnerait plus ailleurs.
    if (eco && h.p.role === 'marchand' && !plante && !h.chemin.length && !h.aCalculer && enCours(h) === 'comptoir') { const { jour, heure } = lireHeure(horloge); peserSonEtal(eco, habitants, h, nv, jour, heure); }
    // Une tournée : arrivé à un point, on s'y arrête un moment, puis on va au suivant.
    if (!plante && !h.chemin.length && !h.aCalculer && h.intention.tournee && h.intention.vers.length > 1) {
      // Un marchand arrivé sur une place : il commerce, puis repart là où l'on gagne plus, ou pose son étal (`marchands.ts`).
      if (h.pause === 0 && eco && h.p.role === 'marchand') { const { jour, heure } = lireHeure(horloge); arriverSurUnePlace(eco, habitants, h, nv, jour, heure); }
      h.pause += dt;
      if (h.pause >= REGLAGES.journee.pauseTournee) {
        h.pause = 0; h.etape = (h.etape + 1) % h.intention.vers.length; h.aCalculer = true;
      }
    }
  }
}

function memesPoints(a: Pt[], b: Pt[]): boolean {
  return a.length === b.length && a.every((p, i) => p[0] === b[i][0] && p[1] === b[i][1]);
}
