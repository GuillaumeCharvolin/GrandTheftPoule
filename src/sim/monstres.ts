// Les monstres, en petit (déc. 2026, décidé : « giga nuls » pour l'instant ; leur utilité : tester le combat, user les épées).
// Ils sortent des antres au hasard (plus souvent la nuit, et l'antre énervé), errent autour, et s'en prennent à qui passe à portée :
// ils assomment, ils ne tuent pas. Ils sont plus lents qu'un PNJ. Celui qui en voit un court prévenir un garde (le garde vient le tuer,
// puis chacun se remet au travail) ; les gardes, les bandits, les courageux, les forts et les nobles armés l'attaquent eux-mêmes.
// À l'aube, ils rentrent tous.
import type { Monde } from './monde';
import type { Habitant } from './habitants';
import { pointPraticable, trouverChemin } from './chemins';
import { homeDArmes, nobleArme } from './combat';
import { userEpee } from './economie';
import type { Pt } from './geo';
import { assommer, degatsDe, estKo, noter } from './loi';
import { present } from './presence';
import { REGLAGES } from './reglages';
import { vitesseSur } from './terrain';
import { aVue, pnjVoit, versOu } from './vue';

export interface Monstre {
  id: number; antre: Pt; nomAntre: string; x: number; y: number; regard: Pt; pv: number;
  /** Sa proie : un PNJ (son id) ou le joueur. */
  cible: string | null;
  chemin: Pt[]; vers: Pt; attente: number; dernierCoup: number;
  /** Ceux qui ont déjà prévenu un garde de ce monstre (ils ne recommencent pas : ils se remettent au travail). */
  prevenu: string[];
}

const M = REGLAGES.monstres, L = REGLAGES.loi;
export const monstresDe = (m: Monde): Monstre[] => (m.societe.monstres ??= []);
const il = (h: Habitant) => (h.p.genre === 'F' ? 'elle' : 'il');
const nom = (h: Habitant) => `${h.p.prenom} ${h.p.nom}`;
/** Ceux qui s'en prennent à un monstre plutôt que de fuir : les gens d'armes (gardes, bandits, courageux, forts), les nobles armés. */
const attaqueLesMonstres = (h: Habitant): boolean => homeDArmes(h) || nobleArme(h);

/** Chaque heure : un antre sans monstre en laisse sortir un, au hasard ; à l'aube, ils rentrent tous. */
export function sortieDesMonstres(m: Monde, h24: number): void {
  const liste = monstresDe(m);
  if (h24 === M.aube) {
    if (liste.length) noter(m, `l'aube : ${liste.length === 1 ? 'le monstre rentre' : `les ${liste.length} monstres rentrent`} dans les antres`);
    liste.length = 0;
    for (const h of m.habitants) if (h.vie.reaction?.monstre) h.vie.reaction = null;
    return;
  }
  const nuit = h24 >= M.nuitDe || h24 < M.aube;
  for (const a of m.terrain.decors) {
    if (a.type !== 'antre' || liste.some((x) => x.antre[0] === a.x && x.antre[1] === a.y)) continue;
    if (m.societe.hasard() >= (nuit ? M.parHeureNuit : M.parHeureJour) * (a.enerve ? M.enerve : 1)) continue;
    sortirUnMonstre(m, a);
  }
}
/** Un monstre sort de cet antre. */
export function sortirUnMonstre(m: Monde, a: { x: number; y: number; nom: string }): Monstre | null {
  const ou = pointPraticable(m.navigation, a.x, a.y, 1.5);
  if (!ou) return null;
  m.societe.prochainMonstre = (m.societe.prochainMonstre ?? 0) + 1;
  const x: Monstre = { id: m.societe.prochainMonstre, antre: [a.x, a.y], nomAntre: a.nom, x: ou[0], y: ou[1], regard: [0, 1], pv: M.pv, cible: null, chemin: [], vers: ou, attente: 0, dernierCoup: 0, prevenu: [] };
  monstresDe(m).push(x);
  noter(m, `un monstre sort (${a.nom})`);
  return x;
}

/** Où est la proie (rien si elle est hors d'atteinte : assommée, au lit, partie). */
function proie(m: Monde, x: Monstre): { x: number; y: number; h?: Habitant } | null {
  if (x.cible === 'joueur') { const j = m.joueur; return j.fiche.koJusqua === null && !j.fiche.mort && !j.fiche.prisonnier && !j.dort && !m.enPrologue ? j : null; }
  const h = m.habitants.find((q) => q.p.id === x.cible);
  return h && present(h, m.horloge.t) && h.intention?.activite !== 'dort' ? { x: h.x, y: h.y, h } : null;
}

/** À chaque pas : les monstres errent, chassent, frappent ; ceux qui les voient fuient prévenir un garde ou les attaquent ; on les tue. */
export function avancerMonstres(m: Monde, dt: number): void {
  const liste = monstresDe(m), t = m.horloge.t, cadence = L.cadence * (REGLAGES.dureeJournee / 600);
  if (!liste.length) return;
  let budget = 3;
  for (const x of liste) {
    // 1. La proie : la garder si elle est à portée, sinon en chercher une (le plus proche qu'il voit, pas trop loin de son antre).
    let p = x.cible ? proie(m, x) : null;
    // (L'antre n'est qu'un lieu d'apparition, décidé après les tests : le monstre poursuit sa proie où qu'elle aille, jusqu'à l'assommer.)
    if (!p) x.cible = null;
    if (!p) {
      // Sa proie (après les tests, déc. 2026) : parmi les trois plus proches de métiers différents (pas toujours un bandit, même
      // s'il y en a plusieurs à côté), une au hasard ; puis il fonce dessus.
      const proches = new Map<string, { id: string; d: number }>();
      for (const h of m.habitants) {
        const dd = Math.hypot(h.x - x.x, h.y - x.y);
        if (!present(h, t) || h.intention?.activite === 'dort') continue;
        const k = proches.get(h.p.role);
        if (!k || dd < k.d) proches.set(h.p.role, { id: h.p.id, d: dd });
      }
      const j = m.joueur, dj = Math.hypot(j.x - x.x, j.y - x.y);
      if (!m.enPrologue && j.fiche.koJusqua === null && !j.fiche.mort && !j.fiche.prisonnier && !j.dort) proches.set('joueur', { id: 'joueur', d: dj });
      const trois = [...proches.values()].sort((a, b) => a.d - b.d).slice(0, 3);
      x.cible = trois.length ? trois[Math.floor(m.societe.hasard() * trois.length)].id : null;
      p = x.cible ? proie(m, x) : null;
    }
    // 2. Bouger : vers la proie (droit dessus si elle est tout près), sinon errer autour de l'antre.
    if (p) {
      const d = Math.hypot(p.x - x.x, p.y - x.y);
      if (d < 1.2 && aVue(m.terrain, x.x, x.y, p.x, p.y)) x.chemin = d > L.allonge * 0.8 ? [[p.x, p.y]] : [];
      // (Loin d'elle, il ne recalcule son trajet que si elle a beaucoup bougé : un cinquième de la distance qui les sépare.)
      else if ((Math.hypot(x.vers[0] - p.x, x.vers[1] - p.y) > Math.max(0.6, d * 0.2) || !x.chemin.length) && budget > 0) { budget--; x.vers = [p.x, p.y]; x.chemin = trouverChemin(m.navigation, [x.x, x.y], x.vers) ?? []; }
    } else if (!x.chemin.length) {
      x.attente -= dt;
      if (x.attente <= 0 && budget > 0) {
        budget--; x.attente = 20 + m.societe.hasard() * 40;
        const a = m.societe.hasard() * Math.PI * 2, r = m.societe.hasard() * M.errance;
        const v = pointPraticable(m.navigation, x.antre[0] + Math.cos(a) * r, x.antre[1] + Math.sin(a) * r, 1);
        if (v) { x.vers = v; x.chemin = trouverChemin(m.navigation, [x.x, x.y], v) ?? []; }
      }
    }
    let reste = REGLAGES.vitesseMarchePnj * M.vitesse * dt;
    const x0 = x.x, y0 = x.y;
    while (reste > 0 && x.chemin.length) {
      const [cx, cy] = x.chemin[0], d = Math.hypot(cx - x.x, cy - x.y), v = vitesseSur(m.terrain, x.x, x.y), pas = reste * v;
      if (d <= pas) { x.x = cx; x.y = cy; x.chemin.shift(); reste -= d / v; } else { x.x += ((cx - x.x) / d) * pas; x.y += ((cy - x.y) / d) * pas; reste = 0; }
    }
    x.regard = p ? versOu(x.regard, p.x - x.x, p.y - x.y) : versOu(x.regard, x.x - x0, x.y - y0);
    // 3. Frapper : il assomme, il ne tue pas (décidé).
    if (p && Math.hypot(p.x - x.x, p.y - x.y) <= L.allonge && t - x.dernierCoup >= cadence) {
      x.dernierCoup = t;
      if (p.h) {
        p.h.fiche.pv -= M.degats;
        if (p.h.fiche.pv <= 0) { assommer(p.h, t, M.koHeures); noter(m, `un monstre assomme ${nom(p.h)}`); x.cible = null; }
        else if (!p.h.vie.reaction?.monstre) reagir(m, p.h, x);
      } else {
        const j = m.joueur; j.fiche.pv -= M.degats;
        if (j.fiche.pv <= 0) {
          j.fiche.pv = 0; j.fiche.koJusqua = t + (M.koHeures * REGLAGES.dureeJournee) / 24; x.cible = null;
          m.evenements.push('Un monstre t\'assomme. Tu reviens à toi un peu plus tard.');
        }
      }
    }
  }
  // 4. Ceux qui voient un monstre : les gens d'armes l'attaquent, les autres courent prévenir un garde.
  for (const h of m.habitants) {
    if (h.vie.reaction?.monstre || h.vie.reaction?.cible || !present(h, t)) continue;
    const x = liste.find((q) => Math.hypot(q.x - h.x, q.y - h.y) < M.voir && !q.prevenu.includes(h.p.id) && pnjVoit(m, h, q.x, q.y));
    if (x) reagir(m, h, x);
  }
  // 5. Les combats contre les monstres, et ceux qui préviennent un garde.
  for (const h of m.habitants) {
    const r = h.vie.reaction;
    if (!r?.monstre || !present(h, t)) continue;
    const x = liste.find((q) => q.id === r.monstre);
    if (!x) { h.vie.reaction = null; continue; }
    if (r.prevenir) {
      const g = gardeLePlusProche(m, h);
      if (!g) { r.vers = [h.couchage]; continue; }
      if (Math.hypot(g.x - h.x, g.y - h.y) < 1.2) {
        h.vie.reaction = null; x.prevenu.push(h.p.id); // il a prévenu : il se remet au travail
        if (!g.vie.reaction?.cible && !g.vie.reaction?.monstre) attaquer(m, g, x, `Quand on lui signale un monstre · Alors ${il(g)} va le tuer`);
        noter(m, `${nom(h)} prévient ${nom(g)} : un monstre (${x.nomAntre})`);
      } else if (Math.hypot(r.vers[0][0] - g.x, r.vers[0][1] - g.y) > 0.6) r.vers = [[g.x, g.y]];
      continue;
    }
    r.jusqua = Math.max(r.jusqua, t + REGLAGES.dureeJournee / 48);
    const d = Math.hypot(x.x - h.x, x.y - h.y);
    if (d < 1.2 && aVue(m.terrain, h.x, h.y, x.x, x.y)) { h.chemin = d > L.allonge * 0.8 ? [[x.x, x.y]] : []; h.aCalculer = false; if (d > 0.01) h.regard = [(x.x - h.x) / d, (x.y - h.y) / d]; }
    else if (Math.hypot(r.vers[0][0] - x.x, r.vers[0][1] - x.y) > 0.6) r.vers = [[x.x, x.y]];
    if (d > L.allonge || t - (r.dernierCoup ?? 0) < cadence) continue;
    r.dernierCoup = t;
    x.pv -= degatsDe(h.fiche.traits, h.fiche.sac);
    userEpee(h.fiche); // l'épée s'use en frappant (décidé)
    if (!x.cible) x.cible = h.p.id;
    if (x.pv <= 0) tuer(m, x, nom(h));
  }
}

function gardeLePlusProche(m: Monde, h: Habitant): Habitant | undefined {
  let best: Habitant | undefined, d = Infinity;
  for (const g of m.habitants) if (g.p.role === 'garde' && present(g, m.horloge.t)) { const dd = Math.hypot(g.x - h.x, g.y - h.y); if (dd < d) { d = dd; best = g; } }
  return best;
}
function attaquer(m: Monde, h: Habitant, x: Monstre, raison: string): void {
  h.vie.reaction = { activite: 'se bat contre un monstre', bulle: '⚔', vers: [[x.x, x.y]], tournee: false, jusqua: m.horloge.t + REGLAGES.dureeJournee / 24, monstre: x.id, raison };
}
/** Voir un monstre (ou être frappé par lui) : l'attaquer, ou courir prévenir un garde. */
function reagir(m: Monde, h: Habitant, x: Monstre): void {
  if (estKo(h, m.horloge.t)) return;
  if (attaqueLesMonstres(h)) { attaquer(m, h, x, `Quand ${il(h)} voit un monstre · Si ${il(h)} sait se battre · Alors ${il(h)} l'attaque`); return; }
  h.vie.reaction = { activite: 'court prévenir un garde (un monstre)', bulle: '❗', vers: [h.couchage], tournee: false, jusqua: m.horloge.t + REGLAGES.dureeJournee / 12, monstre: x.id, prevenir: true,
    raison: `Quand ${il(h)} voit un monstre · Alors ${il(h)} court prévenir un garde` };
  const g = gardeLePlusProche(m, h);
  if (g) h.vie.reaction.vers = [[g.x, g.y]];
}
function tuer(m: Monde, x: Monstre, par: string): void {
  const liste = monstresDe(m), i = liste.indexOf(x);
  if (i >= 0) liste.splice(i, 1);
  for (const h of m.habitants) if (h.vie.reaction?.monstre === x.id) h.vie.reaction = null;
  noter(m, `${par} tue un monstre (${x.nomAntre})`);
}

/** Le monstre devant le joueur, à portée de coup. */
export function monstreDevant(m: Monde): Monstre | null {
  const j = m.joueur;
  let best: Monstre | null = null, d: number = L.allongeJoueur;
  for (const x of monstresDe(m)) { const dd = Math.hypot(x.x - j.x, x.y - j.y); if (dd <= d) { d = dd; best = x; } }
  return best;
}
/** Le joueur frappe un monstre (ce n'est jamais un crime). */
export function frapperMonstre(m: Monde, x: Monstre): string {
  const j = m.joueur, t = m.horloge.t;
  if (t - j.dernierCoup < L.cadence * (REGLAGES.dureeJournee / 600)) return '';
  j.dernierCoup = t;
  x.pv -= Math.max(1, degatsDe(j.fiche.traits, j.fiche.sac) - (j.fatigue < REGLAGES.fatigue.seuil ? 1 : 0));
  if (userEpee(j.fiche)) m.evenements.push('Ton épée se brise.');
  x.cible = 'joueur';
  if (x.pv <= 0) { tuer(m, x, 'le naufragé (toi)'); return 'Le monstre s\'effondre.'; }
  return 'Tu frappes le monstre.';
}
