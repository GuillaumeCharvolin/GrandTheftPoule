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
import { aVue } from './vue';
import type { Pt } from './geo';

const L = REGLAGES.loi;
/** Ce qui arrive quand l'adversaire tombe : le voler (une embuscade), l'arrêter (un recherché), le capturer (un raid). */
export type Issue = 'voler' | 'arreter' | 'capturer' | 'battre' | 'prendre';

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
  x.vie.reaction = { activite: `se bat contre ${y.p.prenom}`, bulle: '⚔', vers: [[y.x, y.y]], tournee: false, jusqua: m.horloge.t + REGLAGES.dureeJournee / 24, cible: y.p.id, issue, raid, raison };
}
export const seBatContre = (h: Habitant): string | null => (h.vie.reaction?.cible && h.vie.reaction.cible !== 'joueur' ? h.vie.reaction.cible : null);

/** Ce que la guerre dit au combat du joueur (branché par guerre.ts) : qui est un ennemi (le frapper n'est pas un crime) ; et le joueur
 *  qui tombe aux mains de l'ennemi (fait prisonnier : rend vrai si c'est réglé). */
export const crochetsGuerre: { ennemiDuJoueur: (m: Monde, h: Habitant) => boolean; joueurPris: (m: Monde, par: Habitant, issue: Issue | undefined) => boolean } = {
  ennemiDuJoueur: () => false, joueurPris: () => false,
};

/** Ce qui se passe quand quelqu'un tombe (le butin, l'arrestation, la capture) : chaque module qui lance des combats s'y inscrit. */
export const quandIlTombe: ((m: Monde, vainqueur: Habitant, vaincu: Habitant, issue: Issue, raid: boolean) => void)[] = [];

/** Aller au contact de quelqu'un : de loin, par un chemin (recalculé seulement s'il s'est éloigné du point visé) ; tout près et sans mur
 *  entre eux, droit sur lui, jusqu'à portée de coup. Il fait face à son adversaire. */
export function approcher(m: Monde, h: Habitant, r: { vers: Pt[] }, x: number, y: number): void {
  const d = Math.hypot(x - h.x, y - h.y);
  if (d < 1.2 && aVue(m.terrain, h.x, h.y, x, y)) {
    if (d > L.allonge * 0.8) { const k = (d - L.allonge * 0.6) / d; h.chemin = [[h.x + (x - h.x) * k, h.y + (y - h.y) * k]]; h.aCalculer = false; }
    else h.chemin = [];
    if (d > 0.01) h.regard = [(x - h.x) / d, (y - h.y) / d];
    return;
  }
  if (Math.hypot(r.vers[0][0] - x, r.vers[0][1] - y) > 0.3) r.vers = [[x, y]];
}

/** À chaque pas : chacun qui se bat contre un PNJ le suit et frappe ; le frappé rend les coups ou s'enfuit. */
export function combatsEntrePnj(m: Monde): void {
  const t = m.horloge.t, cadence = L.cadence * (REGLAGES.dureeJournee / 600);
  for (const x of m.habitants) {
    const r = x.vie.reaction;
    if (!r?.cible || r.cible === 'joueur' || x.fiche.mort || estKo(x, t)) continue;
    const y = m.habitants.find((h) => h.p.id === r.cible);
    if (!y || y.fiche.mort || estKo(y, t) || t > r.jusqua) { x.vie.reaction = null; continue; }
    approcher(m, x, r, y.x, y.y);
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
    else y.vie.reaction = { activite: 'fuit', bulle: '😱', vers: [y.couchage], tournee: false, jusqua: t + REGLAGES.dureeJournee / 24, raison: `Quand on l'attaque · Alors ${il(y)} s'enfuit` };
  }
}
