// Le combat entre PNJ (après les tests de la V1, décidé : « le système simple du MVP, qui marchait très bien » : on s'approche,
// on frappe, les points de vie baissent ; à 0, assommé ; les gardes se jettent sur leurs adversaires).
// Le joueur se bat avec les mêmes coups (loi.ts). Hors des raids, on ne meurt pas en tombant ; dans un raid, une fois sur dix (décidé).
import type { Monde } from './monde';
import type { Habitant } from './habitants';
import { REGLAGES } from './reglages';
import { assommer, degatsDe, estKo } from './loi';
import { a } from './traits';
import { compter } from './objets';
import { userEpee } from './economie';
import { reagir, type Issue } from './cerveau';
import { dansUnBuisson, pnjVoit } from './vue';

const L = REGLAGES.loi;
export type { Issue } from './cerveau';

const il = (h: Habitant) => (h.p.genre === 'F' ? 'elle' : 'il');
/** Celui qui rend les coups (les autres s'enfuient). Après les tests de la V2 (« tout le monde fuit quand on le bouscule ») : le garde,
 *  le bandit, le courageux, le fort se battent jusqu'au bout ; le peureux fuit tout de suite ; les autres rendent les coups tant qu'ils
 *  ont plus de la moitié de leurs forces, puis s'enfuient. */
export const combattant = (h: Habitant): boolean => homeDArmes(h) || nobleArme(h) || (!a(h.fiche.traits, 'peureux') && h.fiche.pv > h.fiche.pvMax / 2);
/** Le noble armé (décidé, déc. 2026) : il se bat en dernier recours, quand on l'attaque (il ne part pas de lui-même au-devant d'une troupe). */
export const nobleArme = (h: Habitant): boolean => h.p.role === 'noblesse' && compter(h.fiche.sac, 'arme') > 0;
/** Celui qui tient tête à une troupe (un raid) : les gens d'armes, les courageux, les forts ; les autres fuient. */
export const homeDArmes = (h: Habitant): boolean => h.p.role === 'garde' || h.p.role === 'bandit' || a(h.fiche.traits, 'courageux') || a(h.fiche.traits, 'fort');

/** `x` se jette sur `y` (pour une heure au plus, ou jusqu'à ce que l'un tombe). */
export function engager(m: Monde, x: Habitant, y: Habitant, issue: Issue, raison: string, raid = false): void {
  if (x.fiche.mort || estKo(x, m.horloge.t) || x === y) return;
  x.vie.reaction = reagir(m.horloge.t, 'combat', [y.x, y.y], { activite: `se bat contre ${y.p.prenom}`, bulle: '⚔', raison }, { cible: y.p.id, issue, raid });
  reagirALAttaque(m, y, x, raid);
}

/** Celui sur qui on se jette réagit tout de suite (règle générale, après les tests de déc. 2026 : la victime continuait sa route tant
 *  qu'on ne l'avait pas frappée, et personne ne rattrapait jamais quelqu'un qui marche aussi vite que lui) : pris par surprise (l'attaquant
 *  sort d'un buisson, ou il ne le voyait pas), il reste interdit un instant ; sinon il se défend (il lui fait face) ou il s'enfuit. */
function reagirALAttaque(m: Monde, y: Habitant, x: Habitant, raid: boolean): void {
  const t = m.horloge.t;
  if (y.fiche.mort || estKo(y, t) || y.vie.reaction?.cible) return;
  if (dansUnBuisson(m.terrain, x.x, x.y) || !pnjVoit(m, y, x.x, x.y)) {
    y.vie.reaction = reagir(t, 'surpris', [y.x, y.y], { activite: 'est pris par surprise', bulle: '😨', raison: `Quand on lui tombe dessus sans qu'${il(y)} l'ait vu venir · Alors ${il(y)} reste interdit un instant` }, { jusqua: t + (L.surprise * REGLAGES.dureeJournee) / 24 });
    return;
  }
  if (combattant(y)) engager(m, y, x, 'battre', `Quand on se jette sur ${il(y) === 'elle' ? 'elle' : 'lui'} · Si ${il(y)} sait se battre · Alors ${il(y)} se défend`, raid);
  else y.vie.reaction = reagir(t, 'fuite', y.couchage, { activite: 'fuit', bulle: '😱', raison: `Quand on se jette sur ${il(y) === 'elle' ? 'elle' : 'lui'} · Alors ${il(y)} s'enfuit` });
}
export const seBatContre = (h: Habitant): string | null => (h.vie.reaction?.cible && h.vie.reaction.cible !== 'joueur' ? h.vie.reaction.cible : null);

/** Ce que la guerre dit au combat du joueur (branché par guerre.ts) : qui est un ennemi (le frapper n'est pas un crime) ; et le joueur
 *  qui tombe aux mains de l'ennemi (fait prisonnier : rend vrai si c'est réglé). */
export const crochetsGuerre: { ennemiDuJoueur: (m: Monde, h: Habitant) => boolean; joueurPris: (m: Monde, par: Habitant, issue: Issue | undefined) => boolean } = {
  ennemiDuJoueur: () => false, joueurPris: () => false,
};

/** Ce qui se passe quand quelqu'un tombe (le butin, l'arrestation, la capture) : chaque module qui lance des combats s'y inscrit. */
export const quandIlTombe: ((m: Monde, vainqueur: Habitant, vaincu: Habitant, issue: Issue, raid: boolean) => void)[] = [];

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
    y.fiche.pv -= degatsDe(x.fiche.traits, x.fiche.sac);
    userEpee(x.fiche); // l'épée s'use en frappant (décidé)
    if (y.fiche.pv <= 0) {
      // Dans un raid, qui tombe meurt une fois sur dix (décidé, la seule exception à « pas de hasard sur les conséquences »).
      if (r.raid && m.societe.hasard() < REGLAGES.guerre.mortDansUnRaid) { y.fiche.mort = true; y.vie.cause = 'violence'; y.eco.course = null; y.vie.reaction = null; y.vie.mission = null; }
      else assommer(y, t);
      x.vie.reaction = null;
      for (const f of quandIlTombe) f(m, x, y, r.issue ?? 'battre', !!r.raid);
      continue;
    }
    // Le frappé : il rend les coups s'il en est capable (et qu'il ne se bat pas déjà), sinon il s'enfuit.
    const ry = y.vie.reaction;
    if (ry?.cible) continue;
    if (combattant(y)) engager(m, y, x, 'battre', `Quand on l'attaque · Si ${il(y)} sait se battre · Alors ${il(y)} se défend`, !!r.raid);
    else y.vie.reaction = reagir(t, 'fuite', y.couchage, { activite: 'fuit', bulle: '😱', raison: `Quand on l'attaque · Alors ${il(y)} s'enfuit` });
  }
}
