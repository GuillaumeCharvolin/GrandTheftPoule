// La loi et le combat. Trois crimes : le vol (rendre + amende, on paie ce qu'on a), l'agression (le cachot
// jusqu'au matin), le meurtre (banni du royaume). Un crime n'existe que s'il est vu : le témoin crie et court prévenir un garde
// (on peut le rattraper). Les étoiles, à la GTA, par royaume (1 vol, 2 agression, 3 banni) ; l'alerte retombe, sauf le meurtre.
// Le combat : des points de vie, des coups, 0 = assommé ; achever = tuer. Hors des raids, on ne meurt pas en tombant (décidé).
import { planDeCaserne } from './caserne';
import { accord, pronom } from './mots';
import { estRoi, estGarde, estBandit, estChef } from './capacites';
import { caserneDe } from './lieux';
import { estFatigue, type Fiche } from './fiche';
import { AU_CONTACT, reagir, suivre } from './cerveau';
import type { Monde } from './monde';
import { ajouter, compter, retirer, type Sac } from './objets';
import { enTropDe, enTropSur } from './garder';
import { coffreDe } from './depots';
import { REGLAGES } from './reglages';
import { lireHeure } from './temps';
import { pnjVoit, quiEstDevant } from './vue';
import { present, type Habitant } from './habitants';
import { a, quitterLeRole, unVolDePlus } from './traits';
import { hautFait } from './cour';
import { donner, volerPoule } from './poule';
import { crochetsGuerre, enDuelAvecLeJoueur, quandLeJoueurFaitTomber, reagirALAttaque } from './combat';
import { joueurVole } from './embuscades';
import { reglerLeDuel } from './bandes';
import { idDuTresor, porterPour, userEpee } from './economie';
import type { Pt } from './geo';
import { faireSavoir, nouvelActe, type Acte } from './relations';
import { lesGens, personne } from './societe/commun';
import { joueurPresent, moi } from './joueur';
import { auMatin, emmener, mettreEnCellule } from './cachot';

const L = REGLAGES.loi;
type Crime = 'vol' | 'agression' | 'meurtre';
const ETOILES: Record<Crime, number> = { vol: 1, agression: 2, meurtre: 3 };
const NOMS: Record<Crime, string> = { vol: 'un vol', agression: 'une agression', meurtre: 'un meurtre' };

interface Signalement { temoin: string; criminel: string; crime: Crime; depuis: number; ou: Pt }
export interface Loi {
  signalements: Signalement[]; journal: string[]; stats: { crimes: number; vus: number; signales: number; arrestations: number };
  /** Ceux qui viennent de voir un crime du joueur (l'écran leur met un œil rouge). */
  temoinsDuJoueur: string[];
}
export const nouvelleLoi = (): Loi => ({ signalements: [], journal: [], stats: { crimes: 0, vus: 0, signales: 0, arrestations: 0 }, temoinsDuJoueur: [] });

// ─── Le combat ───
export const pvMaxDe = (traits: string[]): number => L.pv + (a(traits, 'fort') ? L.fort : 0) - (a(traits, 'frêle') ? L.frele : 0) - (a(traits, 'vieux') ? L.vieux : 0);
export const degatsDe = (traits: string[], sac: Sac): number => L.mains + (compter(sac, 'arme') > 0 ? L.arme : 0) + (a(traits, 'bretteur') ? 1 : 0) + (a(traits, 'fort') ? 1 : 0);
/** La force (pour une rencontre résolue d'un coup : une embuscade, une arrestation) : ses points de vie et ses coups. */
/** Un coup : ses mains (ou son épée), ses traits ; fatigué, un peu moins (la même règle pour tous). */
export const coupDe = (f: Fiche): number => Math.max(1, degatsDe(f.traits, f.sac) - (estFatigue(f) ? 1 : 0));
export const forceDe = (h: Habitant): number => (h.fiche.koJusqua ? 0 : h.fiche.pv + degatsDe(h.fiche.traits, h.fiche.sac) * 3);
export const estKo = (h: Habitant, t: number): boolean => h.fiche.koJusqua !== null && t < h.fiche.koJusqua;

/** Assommer quelqu'un (pour… heures). */
export function assommer(h: Habitant, t: number, heures: number = L.koHeures): void {
  h.fiche.pv = 0; h.fiche.koJusqua = t + (heures * REGLAGES.dureeJournee) / 24;
  h.eco.course = null; h.chemin = []; h.vie.reaction = null;
}

// ─── Voir : les témoins (décidé : la vue du MVP, un cercle devant soi, coupé par les murs ; trois portées : vue.ts) ───
/** Qui voit ce qui se passe en `ou` (éveillés, qui regardent par là, sans mur entre eux). */
export function temoins(m: Monde, ou: Pt, sauf: Set<string>): Habitant[] {
  return m.habitants.filter((h) => !sauf.has(h.p.id) && Math.hypot(h.x - ou[0], h.y - ou[1]) <= REGLAGES.portee.grande && pnjVoit(m, h, ou[0], ou[1]));
}

/** Un crime : s'il est vu, le témoin le plus proche crie et court prévenir un garde (un garde qui voit, lui, sait tout de suite). */
export function crime(m: Monde, criminel: string, crime: Crime, ou: Pt, victime?: Habitant, entendu = 0): { vu: boolean; temoin?: Habitant } {
  const loi = m.societe.loi;
  loi.stats.crimes++;
  const sauf = new Set([criminel]);
  // Les bandits ne dénoncent pas leurs crimes (ni ceux de leur bande).
  const t = temoins(m, ou, sauf).filter((h) => !estBandit(h.p));
  // Un crime bruyant (crocheter une porte, fouiller à côté d'un dormeur) : ceux qui sont tout près l'entendent, même de dos, même endormis (ils se réveillent).
  if (entendu > 0) for (const h of m.habitants) if (!h.fiche.mort && !estKo(h, m.horloge.t) && !sauf.has(h.p.id) && !estBandit(h.p) && !t.includes(h) && Math.hypot(h.x - ou[0], h.y - ou[1]) <= entendu) t.push(h);
  if (victime && !estKo(victime, m.horloge.t) && !t.includes(victime) && !estBandit(victime.p)) t.push(victime);
  if (!t.length) { noter(m, `${nomDe(m, criminel)} : ${NOMS[crime]}, que personne n'a vu`); return { vu: false }; }
  loi.stats.vus++;
  if (criminel === 'joueur') loi.temoinsDuJoueur.push(...t.map((h) => h.p.id));
  const garde = t.find((h) => estGarde(h.p));
  if (garde) { signaler(m, { temoin: garde.p.id, criminel, crime, depuis: m.horloge.t, ou }, garde); return { vu: true, temoin: garde }; }
  t.sort((x, y) => Math.hypot(x.x - ou[0], x.y - ou[1]) - Math.hypot(y.x - ou[0], y.y - ou[1]));
  const w = t[0];
  loi.signalements.push({ temoin: w.p.id, criminel, crime, depuis: m.horloge.t, ou });
  noter(m, `${w.p.prenom} ${w.p.nom} a vu ${NOMS[crime]} (${nomDe(m, criminel)}) et court prévenir un garde`);
  return { vu: true, temoin: w };
}

/** Un acte envers quelqu'un (décidé, 21/12 : frapper, voler, tuer, défendre ; la même règle pour tous, joueur compris) : la victime s'en
 *  souvient (si elle l'a vu), les témoins aussi, et son cercle l'apprendra de leur bouche (relations.ts). Indépendant de la loi : se
 *  faire frapper par un garde qui vous arrête laisse aussi un souvenir. Un même combat ne compte qu'une fois. */
export function subir(m: Monde, acte: Acte, auteur: Habitant | 'joueur', victime: Habitant | 'joueur', victimeLeSait: boolean): void {
  const r = m.societe.relations, pa = auteur === 'joueur' ? moi(m) : personne(auteur), pv = victime === 'joueur' ? moi(m) : personne(victime);
  if (!nouvelActe(r, acte, pa.id, pv.id)) return;
  const ou: Pt = victime === 'joueur' ? [m.joueur.x, m.joueur.y] : [victime.x, victime.y];
  const vus = temoins(m, ou, new Set([pa.id, pv.id])).filter((h) => !h.fiche.mort && !estKo(h, m.horloge.t)).map(personne);
  faireSavoir(r, acte, pa, pv, victimeLeSait, vus, lesGens(m.habitants, m.horloge.t, joueurPresent(m)));
}
/** Celui qu'on frappe en attaquait un autre (pas pour se défendre) : on défend cet autre. */
export function defendu(m: Monde, h: Habitant): Habitant | 'joueur' | null {
  const r = h.vie.reaction;
  if (r?.sorte !== 'combat' || !r.cible || r.riposte) return null;
  return r.cible === 'joueur' ? 'joueur' : m.habitants.find((x) => x.p.id === r.cible && !x.fiche.mort) ?? null;
}

/** Le garde à prévenir : le plus proche, à son poste, qui n'est pas parti loin (en raid : on ne prévient pas l'ennemi). */
export function gardeAPrevenir(m: Monde, h: Habitant): Habitant | undefined {
  let best: Habitant | undefined, d = Infinity;
  for (const g of m.habitants) if (estGarde(g.p) && g !== h && present(g, m.horloge.t) && !g.vie.mission?.loin) { const dd = Math.hypot(g.x - h.x, g.y - h.y); if (dd < d) { d = dd; best = g; } }
  return best;
}
/** Courir prévenir un garde (T31, une seule façon pour un crime, un monstre, un raid) : on suit le garde le plus proche (il peut changer) ;
 *  on rend le garde quand on l'a rejoint (en main propre : rien à distance), `null` s'il n'y en a aucun, `undefined` en chemin. */
export function courirPrevenir(m: Monde, w: Habitant, quoi: string, plus: Parameters<typeof reagir>[4] = {}): Habitant | null | undefined {
  const g = gardeAPrevenir(m, w);
  if (!g) return null;
  if (Math.hypot(g.x - w.x, g.y - w.y) < REGLAGES.portees.mainPropre) return g;
  if (w.vie.reaction?.sorte !== 'prevenir' || w.vie.reaction.suit?.qui !== g.p.id)
    w.vie.reaction = reagir(m.horloge.t, 'prevenir', [g.x, g.y], { activite: `court prévenir un garde (${quoi})`, bulle: '❗',
      raison: `Quand ${pronom(w.p)} a vu ${quoi} · Alors ${pronom(w.p)} court prévenir un garde (${g.p.prenom})` }, { ...plus, suit: suivre(g.p.id) });
  return undefined;
}

/** À chaque pas : les témoins courent vers le garde le plus proche ; arrivés, ils le préviennent (on peut les rattraper : assommés, ils perdent le fil). */
export function avancerLoi(m: Monde): void {
  const loi = m.societe.loi, t = m.horloge.t;
  for (const s of [...loi.signalements]) {
    const w = m.habitants.find((h) => h.p.id === s.temoin);
    if (!w || w.fiche.mort || estKo(w, t) || t - s.depuis > REGLAGES.dureeJournee) { loi.signalements.splice(loi.signalements.indexOf(s), 1); continue; }
    // (Pris dans une bagarre — surpris, en train de se battre ou de fuir — on préviendra après.)
    if (w.vie.reaction && w.vie.reaction.sorte !== 'prevenir') continue;
    const garde = courirPrevenir(m, w, `${NOMS[s.crime]} (${nomDe(m, s.criminel)})`);
    if (garde) { loi.signalements.splice(loi.signalements.indexOf(s), 1); w.vie.reaction = null; signaler(m, s, garde); }
  }
}

/** Un garde apprend un crime : le criminel est recherché dans son royaume (décidé : un crime hors d'un royaume relève du royaume dont un garde l'apprend). */
function signaler(m: Monde, s: Signalement, garde: Habitant): void {
  const r = garde.p.royaume, n = ETOILES[s.crime];
  m.societe.loi.stats.signales++;
  // Le roi est au-dessus des lois dans son royaume (comme le MVP ; après les tests de la V2) : ses gardes ne le font pas rechercher
  // (le roi, PNJ ou joueur ; ceux qui l'ont vu s'en souviennent quand même).
  if (m.societe.places.some((p) => estRoi(p) && p.royaume === r && p.titulaire === s.criminel)) {
    noter(m, `le garde ${garde.p.prenom} apprend ${NOMS[s.crime]} de ${nomDe(m, s.criminel)}, mais c'est le roi (${r}) : il ne dit rien`);
    if (s.criminel === 'joueur') m.evenements.push(`👑 Le garde ${garde.p.prenom} sait ce que tu as fait, mais tu es le roi : il se tait.`);
    return;
  }
  if (s.criminel === 'joueur') {
    recherche(m.joueur.fiche, r, n, lireHeure(m.horloge).jour);
    if (m.joueur.fiche.etoiles[r] >= 3) bannir(m, r);
    m.evenements.push(`${'★'.repeat(m.joueur.fiche.etoiles[r])} Le garde ${garde.p.prenom} sait ce que tu as fait (${NOMS[s.crime]}) : tu es recherché dans ${r === 'hors' ? 'le comptoir' : `le royaume (${r})`}.`);
  } else {
    const c = m.habitants.find((h) => h.p.id === s.criminel);
    if (c) recherche(c.fiche, r, n, lireHeure(m.horloge).jour);
  }
  noter(m, `le garde ${garde.p.prenom} apprend ${NOMS[s.crime]} de ${nomDe(m, s.criminel)} (${r})`);
}

/** Recherché dans un royaume : ses étoiles (on garde la plus haute), et le jour de sa faute (l'alerte retombe à partir de là). */
function recherche(f: Fiche, r: string, n: number, jour: number): void {
  f.etoiles[r] = Math.max(f.etoiles[r] ?? 0, n); f.fauteLe[r] = jour;
}

/** Banni (décidé : poursuivi à vue, plus de commerce dans le royaume, plus de place ; libre dans les deux autres ; le roi peut pardonner). */
function bannir(m: Monde, r: string): void {
  if (m.joueur.place && m.joueur.place.place.royaume === r && !estBandit(m.joueur.place.place)) { quitterLeRole(m.joueur.fiche.traits, m.joueur.place.place.role); m.joueur.place.place.titulaire = null; m.joueur.place = null; }
  m.evenements.push(`★★★ Tu es banni${r === 'hors' ? ' du comptoir' : ` du royaume (${r})`} : les gardes te poursuivront à vue. Seul le roi peut te pardonner.`);
}
export const estBanni = (m: Monde, r: string): boolean => (m.joueur.fiche.etoiles[r] ?? 0) >= 3;

/** Chaque jour : l'alerte retombe d'une étoile tous les… jours sans nouvelle faute, sauf le bannissement (décidé ; la même règle pour
 *  tous, décidé en déc. 2026 : avant, celle des PNJ suivait le calendrier). */
export function oublierFautes(m: Monde): void {
  const jour = lireHeure(m.horloge).jour;
  for (const f of [m.joueur.fiche, ...m.habitants.map((h) => h.fiche)]) for (const r of Object.keys(f.etoiles)) {
    const n = f.etoiles[r];
    if (n > 0 && n < 3 && jour - (f.fauteLe[r] ?? 0) >= L.joursPourOublier) { f.etoiles[r] = n - 1; f.fauteLe[r] = jour; }
  }
}

const nomDe = (m: Monde, id: string) => (id === 'joueur' ? 'le naufragé' : (() => { const h = m.habitants.find((x) => x.p.id === id); return h ? `${h.p.prenom} ${h.p.nom}` : id; })());
export function noter(m: Monde, texte: string): void {
  const j = m.societe.loi.journal;
  j.push(`jour ${lireHeure(m.horloge).jour} : ${texte.replace(/\bde le naufragé/g, "du naufragé").replace(/\bà le naufragé/g, "au naufragé")}`);
  if (j.length > 300) j.splice(0, j.length - 300);
}

// ─── Le joueur et la loi ───

/** Celui qu'on peut frapper ou voler (tout près, devant soi : le cercle jaune). */
export const cibleProche = (m: Monde): Habitant | null => quiEstDevant(m, L.allongeJoueur, true);

/** Frapper (Espace) : un coup ; à 0, assommé ; frapper un assommé, c'est le tuer (décidé : achever = tuer). Se défendre n'est pas un crime. */
export function frapper(m: Monde): string {
  const j = m.joueur, t = m.horloge.t;
  if (t - j.dernierCoup < L.cadence * (REGLAGES.dureeJournee / 600)) return '';
  const h = cibleProche(m);
  if (!h) return '';
  j.dernierCoup = t;
  // Se défendre, ou frapper un recherché, n'est pas un crime.
  // (En guerre, frapper un ennemi n'est pas un crime : V2.)
  const duel = enDuelAvecLeJoueur(m, h);
  const defense = duel || j.agresseurs.has(h.p.id) || Object.values(h.fiche.etoiles).some((n) => n > 0) || crochetsGuerre.ennemiDuJoueur(m, h);
  // Achever quelqu'un d'assommé est toujours un meurtre, sauf un ennemi en guerre (décidé, l'audit de déc. 2026 : avant, tuer un recherché
  // ou celui qui vous avait attaqué n'était pas un crime ; le faire tomber, si).
  if (estKo(h, t)) {
    h.fiche.mort = true; h.vie.cause = 'violence';
    subir(m, 'meurtre', 'joueur', h, false);
    const guerre = crochetsGuerre.ennemiDuJoueur(m, h);
    if (!guerre) crime(m, 'joueur', 'meurtre', [h.x, h.y], undefined);
    return `Tu achèves ${h.p.prenom} ${h.p.nom}.${guerre ? '' : ' (un meurtre)'}`;
  }
  // Les souvenirs (décidé, 21/12) : il t'en veut (sauf s'il t'avait attaqué le premier) ; s'il attaquait quelqu'un, tu l'as défendu.
  const z = defendu(m, h);
  if (z && z !== 'joueur') subir(m, 'defendu', 'joueur', z, true);
  if (!duel && !j.agresseurs.has(h.p.id)) subir(m, 'frappe', 'joueur', h, true);
  // (Fatigué, on frappe moins fort : décidé après les tests de la V2.)
  h.fiche.pv -= coupDe(j.fiche);
  if (userEpee(j.fiche)) m.evenements.push('Ton épée se brise.');
  const premier = !h.vie.reaction || h.vie.reaction.cible !== 'joueur';
  // Le joueur garde qui fait tomber un recherché de son royaume l'arrête (décidé : comme un garde PNJ).
  const pl = j.place?.place;
  if (h.fiche.pv <= 0 && (pl && estGarde(pl)) && (h.fiche.etoiles[pl.royaume] ?? 0) > 0) { arreter(m, 'joueur', h, pl.royaume); return `Tu arrêtes ${h.p.prenom} : tu le portes ; emmène-${pronom(h.p) === 'elle' ? 'la' : 'le'} au cachot de la caserne (jusqu'au matin).`; }
  if (h.fiche.pv <= 0) {
    // (Dans un duel, qui tombe meurt une fois sur dix, comme dans un raid.)
    const meurt = duel && m.societe.hasard() < REGLAGES.guerre.mortDansUnRaid;
    if (meurt) { h.fiche.mort = true; h.fiche.pv = 0; h.vie.cause = 'violence'; h.vie.reaction = null; h.vie.mission = null; subir(m, 'meurtre', 'joueur', h, false); }
    else assommer(h, t);
    if (estChef(h.p)) hautFait(m, 'a vaincu un chef de bande'); if (!defense && premier) crime(m, 'joueur', 'agression', [h.x, h.y], undefined);
    return `${h.p.prenom} tombe, ${meurt ? `et ne se relève pas` : `assommé${accord(h.p)}`}.${quandLeJoueurFaitTomber.map((f) => f(m, h)).join('')}`;
  }
  // La riposte, la fuite, ou la surprise (la même règle que pour un coup de PNJ : `reagirALAttaque`).
  reagirALAttaque(m, h, 'joueur', false);
  const riposte = h.vie.reaction?.sorte === 'combat', surpris = h.vie.reaction?.sorte === 'surpris';
  if (premier && !defense) crime(m, 'joueur', 'agression', [h.x, h.y], h);
  const il = pronom(h.p);
  return `Tu frappes ${h.p.prenom} (${surpris ? `${il} est pris par surprise` : riposte ? `${il} se défend` : `${il} s'enfuit`}).`;
}

/** À chaque pas : ceux qui se battent contre le joueur frappent dès qu'ils sont à portée (leur marche le suit) ; les gardes qui le voient, s'il est recherché, le somment ou le poursuivent. */
export function combatsDuJoueur(m: Monde): void {
  const j = m.joueur, t = m.horloge.t;
  if (j.fiche.koJusqua !== null || j.fiche.mort || j.fiche.prisonnier) return;
  const cadence = L.cadence * (REGLAGES.dureeJournee / 600);
  for (const h of m.habitants) {
    const r = h.vie.reaction;
    if (h.fiche.mort || estKo(h, t) || !r || r.cible !== 'joueur') continue;
    if (Math.hypot(h.x - j.x, h.y - j.y) <= L.allonge && t - (r.dernierCoup ?? 0) >= cadence) {
      r.dernierCoup = t; j.agresseurs.add(h.p.id);
      if (!r.riposte) subir(m, 'frappe', h, 'joueur', true);
      j.fiche.pv -= coupDe(h.fiche);
      userEpee(h.fiche);
      if (j.fiche.pv <= 0) {
        // Dans un raid, qui tombe meurt une fois sur dix (décidé) ; le joueur aussi.
        if (r.raid && m.societe.hasard() < REGLAGES.guerre.mortDansUnRaid) { j.fiche.mort = true; j.fiche.pv = 0; m.evenements.push(`☠ Tu tombes sous les coups de ${h.p.prenom}, dans un ${r.issue === 'duel' ? 'duel' : 'raid'}, et tu ne te relèves pas.`); return; }
        if (r.issue === 'prendre' && m.economie.pouleChez === 'joueur') { donner(m, h.p.id, `prise au naufragé dans un raid`); m.evenements.push(`On t'a pris la poule.`); }
        // Pris par l'ennemi (la guerre) : prisonnier ; sinon, assommé.
        if (crochetsGuerre.joueurPris(m, h, r.issue)) { for (const x of m.habitants) if (x.vie.reaction?.cible === 'joueur') x.vie.reaction = null; return; }
        joueurAssomme(m, h); return;
      }
    }
  }
  // Les gardes (décidé : ils somment de se rendre ; le banni, ils le poursuivent à vue).
  for (const g of m.habitants) {
    if (g.fiche.mort || !estGarde(g.p) || estKo(g, t)) continue;
    const r = g.p.royaume, n = j.fiche.etoiles[r] ?? 0;
    if (!n || !pnjVoit(m, g, j.x, j.y)) continue;
    if (n >= 3 || j.enFuite[r]) {
      if (!g.vie.reaction || g.vie.reaction.cible !== 'joueur') g.vie.reaction = reagir(t, 'combat', [j.x, j.y], { activite: 'poursuit le naufragé', bulle: '⚔', raison: `Quand ${pronom(g.p)} voit un recherché · Alors ${pronom(g.p)} le poursuit` }, { jusqua: t + REGLAGES.dureeJournee / 12, cible: 'joueur' });
    } else if (!m.sommation) {
      // Il vient jusqu'au joueur ; c'est à son contact qu'il le somme de se rendre (après les tests de la V2 : la sommation venait de loin).
      if (g.vie.reaction?.sorte !== 'arrestation') g.vie.reaction = reagir(t, 'arrestation', [j.x, j.y], { activite: 'vient arrêter le naufragé', bulle: '✋', raison: `Quand ${pronom(g.p)} voit un recherché · Alors ${pronom(g.p)} va l'arrêter` }, { suit: suivre('joueur', AU_CONTACT) });
    }
  }
  // Le garde qui vient arrêter le joueur (sa marche le suit) : à son contact, il le somme de se rendre.
  if (!m.sommation) for (const g of m.habitants) {
    const r = g.vie.reaction;
    if (g.fiche.mort || estKo(g, t) || r?.sorte !== 'arrestation') continue;
    // (Qui a refusé de se rendre, ou n'est plus recherché, on ne le somme plus : bug du 22/12, la sommation revenait en boucle après « fuir ».)
    if (j.enFuite[g.p.royaume] || !(j.fiche.etoiles[g.p.royaume] ?? 0)) { g.vie.reaction = null; continue; }
    if (Math.hypot(g.x - j.x, g.y - j.y) <= L.contactSommation) { m.sommation = { garde: g.p.id, royaume: g.p.royaume }; r.activite = 'somme le naufragé de se rendre'; break; }
  }
}

/** Arrêter un recherché tombé (un garde PNJ ou le joueur garde) : une nuit au cachot (assommé jusqu'au matin), il n'est plus recherché. */
export function arreter(m: Monde, garde: Habitant | 'joueur', y: Habitant, r: string): void {
  // (Décidé, 22/12 : le garde le porte au cachot, où il reste jusqu'au matin ; la même règle que pour le joueur.)
  assommer(y, m.horloge.t);
  emmener(m, garde, y, r, auMatin(m.horloge.t), true);
  if (y.fiche.etoiles[r]) { y.fiche.etoiles[r] = 0; m.societe.loi.stats.arrestations++; }
  noter(m, `${garde === 'joueur' ? 'le naufragé' : `${garde.p.prenom} ${garde.p.nom}`} (garde, ${r}) arrête ${y.p.prenom} ${y.p.nom} : une nuit au cachot`);
  for (const h of m.habitants) if (h.vie.reaction?.cible === y.p.id) h.vie.reaction = null;
}

/** Le joueur tombe : par un garde, le cachot ; par des bandits, ils le volent ; dans tous les cas, il revient à lui plus tard. */
function joueurAssomme(m: Monde, par: Habitant): void {
  const j = m.joueur, t = m.horloge.t;
  j.fiche.pv = 0; j.fiche.koJusqua = t + (L.koHeures * REGLAGES.dureeJournee) / 24;
  for (const h of m.habitants) if (h.vie.reaction?.cible === 'joueur') h.vie.reaction = null;
  if (estGarde(par.p)) { m.evenements.push(`Tu tombes, assommé par ${par.p.prenom} (garde) : ${pronom(par.p)} te porte au cachot.`); cachot(m, par.p.royaume, par); return; }
  if (enDuelAvecLeJoueur(m, par)) { reglerLeDuel(m, par.p.id, 'joueur'); m.evenements.push(`⚔ Tu tombes : ${par.p.prenom} a gagné le duel.`); return; }
  if (estBandit(par.p) && par.p.maison !== j.place?.place.camp) {
    // (Décidé, 24/12 : le butin est le même pour tous : une part de la bourse, et ce qui tient dans leur sac, sauf les outils.)
    const pris = joueurVole(m, par);
    const chef = m.habitants.find((h) => !h.fiche.mort && estChef(h.p) && h.p.maison === par.p.maison) ?? par;
    if (m.economie.pouleChez === 'joueur') donner(m, chef.p.id, 'prise au naufragé par les bandits');
    m.evenements.push(`Tu tombes. Quand tu reviens à toi, on t'a pris : ${pris}.`);
    return;
  }
  m.evenements.push(`Tu tombes, assommé par ${par.p.prenom}.`);
}

/** Se rendre (décidé : le vol, rendre et payer l'amende, on paie ce qu'on a ; l'agression, le cachot jusqu'au matin). */
export function seRendre(m: Monde): string {
  const s = m.sommation;
  if (!s) return '';
  m.sommation = null;
  const g = m.habitants.find((h) => h.p.id === s.garde);
  if (g) g.vie.reaction = null;
  const n = m.joueur.fiche.etoiles[s.royaume] ?? 0;
  if (n >= 2) return cachot(m, s.royaume, g);
  const pris = saisir(m, s.royaume, g);
  m.joueur.fiche.etoiles[s.royaume] = 0; m.societe.loi.stats.arrestations++;
  return `Tu te rends. ${pris} Tu n'es plus recherché ici.`;
}

/** La saisie (décidé, 24/12 : une seule règle, le joueur comme un PNJ) : on prend l'or et les affaires de qui est arrêté, **pas l'essentiel** (ce qu'on
 *  garde : `garder.ts` — des repas, ses outils, une épée, ce qu'il porte pour un autre). Le garde prend l'or pour le trésor ; les affaires vont au
 *  coffre des saisies de la caserne (l'or aussi, s'il n'y a pas de garde PNJ : l'intendant viendra le chercher) ; la poule va au roi. */
export function saisir(m: Monde, r: string, garde?: Habitant, qui: Habitant | 'joueur' = 'joueur'): string {
  const f = qui === 'joueur' ? m.joueur.fiche : qui.fiche, id = qui === 'joueur' ? 'joueur' : qui.p.id, k = f.bourse;
  const b = m.terrain.batiments.find((x) => x.ref === caserneDe(r));
  const coffre = coffreDe(m.economie.depots, `saisies_${r}`, 3, b ? planDeCaserne(b).saisies : [m.joueur.x, m.joueur.y], `royaume:${r}`);
  if (b) coffre.point = planDeCaserne(b).saisies;
  coffre.nom = `les affaires saisies (${b?.nom ?? 'la caserne'})`;
  f.bourse = 0;
  if (qui !== 'joueur') qui.eco.pour = undefined; // (l'or qu'il portait pour un coffre est pris avec le reste)
  if (garde && !garde.fiche.mort) { garde.fiche.bourse += k; porterPour(garde, idDuTresor(r), k); } else coffre.bourse += k;
  if (m.economie.pouleChez === id) {
    const roi = m.habitants.find((h) => !h.fiche.mort && estRoi(h.p) && h.p.royaume === r);
    donner(m, roi?.p.id ?? garde?.p.id ?? `royaume:${r}`, 'saisie par la garde');
  }
  const commandes = m.societe.ardoise.commandes.filter((c) => c.preneur === id);
  let n = 0;
  for (const [o, combien] of qui === 'joueur' ? enTropDe(f, (x) => commandes.some((c) => c.objet === x)) : enTropSur(qui)) { const mis = ajouter(coffre.sac, o, combien); retirer(f.sac, o, mis); n += mis; }
  if (qui !== 'joueur') { if (k || n) noter(m, `${qui.p.prenom} ${qui.p.nom} est saisi${accord(qui.p)} (${r}) : ${k} œufs d'or, ${n} objet${n > 1 ? 's' : ''}`); return ''; }
  if (!k && !n) return "Tu n'avais rien à saisir.";
  return `On te prend ${[k ? `${k} œufs d'or` : '', n ? `${n} objet${n > 1 ? 's' : ''} (au coffre des saisies de la caserne)` : ''].filter(Boolean).join(' et ')}, et on te laisse l'essentiel (à manger, tes outils, une épée, ce qu'on t'a commandé).`;
}
export function fuir(m: Monde): string {
  const s = m.sommation;
  if (!s) return '';
  m.sommation = null; m.joueur.enFuite[s.royaume] = true;
  // Les gardes qui venaient l'arrêter le poursuivent (la même règle que pour un banni).
  const t = m.horloge.t;
  for (const g of m.habitants) if (estGarde(g.p) && g.p.royaume === s.royaume && g.vie.reaction?.sorte === 'arrestation')
    g.vie.reaction = reagir(t, 'combat', [m.joueur.x, m.joueur.y], { activite: 'poursuit le naufragé', bulle: '⚔', raison: `Quand ${pronom(g.p)} voit un recherché qui fuit · Alors ${pronom(g.p)} le poursuit` }, { jusqua: t + REGLAGES.dureeJournee / 12, cible: 'joueur' });
  return 'Tu refuses de te rendre : les gardes vont te poursuivre.';
}

/** Le cachot jusqu'au matin (décidé) : le garde t'y emmène (te porte, si tu es assommé : `cachot.ts`) ; la saisie se fait
 *  en arrivant ; l'alerte est levée (pas le bannissement). Sans garde (il est tombé), tout droit dans la cellule. */
export function cachot(m: Monde, r: string, garde?: Habitant): string {
  const j = m.joueur, t = m.horloge.t;
  if ((j.fiche.etoiles[r] ?? 0) < 3) j.fiche.etoiles[r] = 0;
  j.enFuite[r] = false; m.societe.loi.stats.arrestations++;
  if (garde && !garde.fiche.mort) { emmener(m, garde, 'joueur', r, auMatin(t), true); return `${garde.p.prenom} t'emmène au cachot (jusqu'au matin) : on te prendra ce que tu portes en arrivant.`; }
  j.fiche.prisonnier = { chez: r, jusqua: auMatin(t), ou: [j.x, j.y], escorte: null, saisie: true };
  mettreEnCellule(m, 'joueur');
  return 'Au cachot jusqu\'au matin.';
}

/** Ce que V ferait sur la cible : voler sa bourse, ou la poule s'il la tient ; seulement s'il ne te voit pas (de dos, endormi, assommé). */
export function volIci(m: Monde): { h: Habitant; quoi: 'bourse' | 'poule'; possible: boolean } | null {
  const h = cibleProche(m);
  if (!h) return null;
  return { h, quoi: m.economie.pouleChez === h.p.id ? 'poule' : 'bourse', possible: !pnjVoit(m, h, m.joueur.x, m.joueur.y) };
}

/** Voler (V, décidé : comme le MVP, de dos) : sa bourse (une part) ou la poule. La victime ne s'en aperçoit pas ; les autres, s'ils regardent. */
export function voler(m: Monde): string {
  const v = volIci(m);
  if (!v) return '';
  const h = v.h, il = pronom(h.p);
  if (!v.possible) return `${h.p.prenom} te voit venir : passe dans son dos.`;
  let texte: string;
  if (v.quoi === 'poule') { texte = volerPoule(m, h); if (m.economie.pouleChez !== 'joueur') return texte; }
  else {
    const k = Math.floor(h.fiche.bourse * L.larcin);
    if (k <= 0) return `${h.p.prenom} n'a rien sur ${il === 'elle' ? 'elle' : 'lui'}.`;
    h.fiche.bourse -= k; m.joueur.fiche.bourse += k;
    texte = `Tu prends ${k} œufs d'or à ${h.p.prenom}.${unVolDePlus(m.joueur.fiche)}`;
    // (De dos, il ne l'a pas vu : il l'apprendra de ceux qui l'ont vu, avec son cercle.)
    subir(m, 'vol', 'joueur', h, false);
  }
  // Les témoins voient le voleur (la victime, prise de dos, ne voit rien).
  const { vu } = crime(m, 'joueur', 'vol', [m.joueur.x, m.joueur.y]);
  return `${texte}${vu ? " On t'a vu !" : ' Personne ne t\'a vu.'}`;
}

/** Le roi pardonne un banni (décidé) : s'il apprécie le joueur. */
export function demanderPardon(m: Monde, roi: Habitant): string {
  const r = roi.p.royaume;
  m.joueur.fiche.etoiles[r] = 0; m.joueur.enFuite[r] = false;
  return `Le roi ${roi.p.prenom} te pardonne : tu n'es plus banni du royaume (${r}).`;
}

