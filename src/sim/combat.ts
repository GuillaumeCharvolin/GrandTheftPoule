// Le combat entre PNJ (après les tests de la V1, décidé : « le système simple du MVP, qui marchait très bien » : on s'approche,
// on frappe, les points de vie baissent ; à 0, assommé ; les gardes se jettent sur leurs adversaires).
// Le joueur se bat avec les mêmes coups (loi.ts). Hors des raids et des duels, on ne meurt pas en tombant ; là, une fois sur dix (décidé).
import { estGarde, estDeLaCour, estBandit } from './capacites';
import { pronom as il } from './mots';
import type { Monde } from './monde';
import type { Habitant } from './habitants';
import { REGLAGES } from './reglages';
import { assommer, coupDe, defendu, estKo, subir } from './loi';
import { a } from './traits';
import { compter } from './objets';
import { userEpee } from './economie';
import { reagir, type Issue } from './cerveau';
import { dansUnBuisson, pnjVoit } from './vue';

const L = REGLAGES.loi;
export type { Issue } from './cerveau';
/** Ces deux-là se battent-ils en duel (pour la place du chef d'une bande : `bandes.ts`) ? Ce n'est ni un crime, ni une agression. */
export const enDuel = (m: Monde, x: string, y: string): boolean => !!m.duel && [m.duel.chef, m.duel.rival].includes(x) && [m.duel.chef, m.duel.rival].includes(y);
export const enDuelAvecLeJoueur = (m: Monde, h: Habitant): boolean => enDuel(m, 'joueur', h.p.id);

/** Celui qui rend les coups (les autres s'enfuient). Après les tests de la V2 (« tout le monde fuit quand on le bouscule ») : le garde,
 *  le bandit, le courageux, le fort se battent jusqu'au bout ; le peureux fuit tout de suite ; les autres rendent les coups tant qu'ils
 *  ont plus de la moitié de leurs forces, puis s'enfuient. */
export const combattant = (h: Habitant): boolean => homeDArmes(h) || nobleArme(h) || (!a(h.fiche.traits, 'peureux') && h.fiche.pv > h.fiche.pvMax / 2);
/** Le noble armé (décidé, déc. 2026) : il se bat en dernier recours, quand on l'attaque (il ne part pas de lui-même au-devant d'une troupe). */
export const nobleArme = (h: Habitant): boolean => estDeLaCour(h.p) && compter(h.fiche.sac, 'arme') > 0;
/** Celui qui tient tête à une troupe (un raid) : les gens d'armes, les courageux, les forts ; les autres fuient. */
export const homeDArmes = (h: Habitant): boolean => estGarde(h.p) || estBandit(h.p) || a(h.fiche.traits, 'courageux') || a(h.fiche.traits, 'fort');

/** `x` se jette sur `y` (pour une heure au plus, ou jusqu'à ce que l'un tombe). */
export function engager(m: Monde, x: Habitant, y: Habitant, issue: Issue, raison: string, raid = false, riposte = false): void {
  if (x.fiche.mort || estKo(x, m.horloge.t) || x === y) return;
  x.vie.reaction = reagir(m.horloge.t, 'combat', [y.x, y.y], { activite: `se bat contre ${y.p.prenom}`, bulle: '⚔', raison }, { cible: y.p.id, issue, raid, riposte });
  reagirALAttaque(m, y, x, raid);
}

/** Celui sur qui on se jette (ou qu'on frappe) réagit tout de suite — la même règle, que l'attaquant soit un PNJ ou le joueur (après les
 *  tests de déc. 2026 : la victime continuait sa route tant qu'on ne l'avait pas frappée, et personne ne rattrapait jamais quelqu'un qui
 *  marche aussi vite que lui) : pris par surprise (l'attaquant sort d'un buisson, ou il ne le voyait pas ; une fois), il reste interdit un
 *  instant ; sinon il se défend (il lui fait face) ou il s'enfuit. */
export function reagirALAttaque(m: Monde, y: Habitant, x: Habitant | 'joueur', raid: boolean): void {
  const t = m.horloge.t, ax = x === 'joueur' ? m.joueur : x, idX = x === 'joueur' ? 'joueur' : x.p.id;
  if (y.fiche.mort || estKo(y, t)) return;
  // Déjà aux prises : on se défend tant qu'on en est capable ; à bout (et pas homme d'armes), on s'enfuit (à chaque coup reçu).
  if (y.vie.reaction?.cible) {
    if (y.vie.reaction.cible === idX && !combattant(y)) y.vie.reaction = reagir(t, 'fuite', y.couchage, { activite: 'fuit', bulle: '😱', raison: `Quand ${il(y)} n'en peut plus · Alors ${il(y)} s'enfuit` });
    return;
  }
  if (y.vie.reaction?.sorte !== 'surpris' && (dansUnBuisson(m.terrain, ax.x, ax.y) || !pnjVoit(m, y, ax.x, ax.y))) {
    y.vie.reaction = reagir(t, 'surpris', [y.x, y.y], { activite: 'est pris par surprise', bulle: '😨', raison: `Quand on lui tombe dessus sans qu'${il(y)} l'ait vu venir · Alors ${il(y)} reste interdit un instant` }, { jusqua: t + (L.surprise * REGLAGES.dureeJournee) / 24 });
    return;
  }
  const raison = `Quand on se jette sur ${il(y) === 'elle' ? 'elle' : 'lui'} · Si ${il(y)} sait se battre · Alors ${il(y)} se défend`;
  if (combattant(y)) {
    if (x === 'joueur') y.vie.reaction = reagir(t, 'combat', [ax.x, ax.y], { activite: 'se bat', bulle: '⚔', raison }, { cible: 'joueur', riposte: true });
    else engager(m, y, x, 'battre', raison, raid, true);
  } else {
    y.vie.reaction = reagir(t, 'fuite', y.couchage, { activite: 'fuit', bulle: '😱', raison: `Quand on se jette sur ${il(y) === 'elle' ? 'elle' : 'lui'} · Alors ${il(y)} s'enfuit` });
    // Une bande ne court après qui fuit qu'un moment (la même règle que pour le joueur qui fuit : `bandes.poursuite`).
    const r = x !== 'joueur' && estBandit(x.p) ? x.vie.reaction : null;
    if (r?.cible === y.p.id) r.jusqua = Math.min(r.jusqua, t + (REGLAGES.bandes.poursuite * REGLAGES.dureeJournee) / 24);
  }
}
/** Ce que la guerre dit au combat du joueur (branché par guerre.ts) : qui est un ennemi (le frapper n'est pas un crime) ; et le joueur
 *  qui tombe aux mains de l'ennemi (fait prisonnier : rend vrai si c'est réglé). */
export const crochetsGuerre: { ennemiDuJoueur: (m: Monde, h: Habitant) => boolean; joueurPris: (m: Monde, par: Habitant, issue: Issue | undefined) => boolean } = {
  ennemiDuJoueur: () => false, joueurPris: () => false,
};

/** Ce qui se passe quand quelqu'un tombe (le butin, l'arrestation, la capture) : chaque module qui lance des combats s'y inscrit. */
export const quandIlTombe: ((m: Monde, vainqueur: Habitant, vaincu: Habitant, issue: Issue, raid: boolean) => void)[] = [];

/** La même chose quand c'est le joueur qui fait tomber quelqu'un (rend ce qu'on lui en dit). */
export const quandLeJoueurFaitTomber: ((m: Monde, vaincu: Habitant) => string)[] = [];

/** À chaque pas : chacun qui se bat contre un PNJ frappe dès qu'il est à portée (sa marche le suit) ; le frappé rend les coups ou s'enfuit. */
export function combatsEntrePnj(m: Monde): void {
  const t = m.horloge.t, cadence = L.cadence * (REGLAGES.dureeJournee / 600);
  for (const x of m.habitants) {
    const r = x.vie.reaction;
    if (!r?.cible || r.cible === 'joueur' || x.fiche.mort || estKo(x, t)) continue;
    const y = m.habitants.find((h) => h.p.id === r.cible);
    if (!y || y.fiche.mort || estKo(y, t) || t > r.jusqua) { x.vie.reaction = null; continue; }
    if (Math.hypot(x.x - y.x, x.y - y.y) > L.allonge || t - (r.dernierCoup ?? 0) < cadence) continue;
    r.dernierCoup = t;
    // Les souvenirs (décidé, 21/12 : la même règle que pour le joueur) : on en veut à qui nous frappe (sauf si l'on a attaqué le premier) ;
    // qui frappe un agresseur défend sa victime.
    const z = defendu(m, y);
    if (z && z !== x) subir(m, 'defendu', x, z, true);
    if (!r.riposte && !enDuel(m, x.p.id, y.p.id)) subir(m, 'frappe', x, y, true);
    y.fiche.pv -= coupDe(x.fiche);
    userEpee(x.fiche); // l'épée s'use en frappant (décidé)
    if (y.fiche.pv <= 0) {
      // Dans un raid, qui tombe meurt une fois sur dix (décidé, la seule exception à « pas de hasard sur les conséquences »).
      if (r.raid && m.societe.hasard() < REGLAGES.guerre.mortDansUnRaid) { y.fiche.mort = true; y.vie.cause = 'violence'; y.eco.course = null; y.vie.reaction = null; y.vie.mission = null; subir(m, 'meurtre', x, y, false); }
      else assommer(y, t);
      x.vie.reaction = null;
      for (const f of quandIlTombe) f(m, x, y, r.issue ?? 'battre', !!r.raid);
      continue;
    }
    // Le frappé réagit (la règle commune : `reagirALAttaque`).
    reagirALAttaque(m, y, x, !!r.raid);
  }
}
