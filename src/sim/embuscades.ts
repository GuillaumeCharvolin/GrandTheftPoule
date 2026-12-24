// Les embuscades (refaites le 24/12, le gros lot). Le chef choisit un lieu, puis va trouver un par un ceux qu'il veut (rien à distance : la
// marche de celui qui suit quelqu'un), parmi ceux qui sont près du camp, le joueur compris ; ils le suivent, et chacun prend son buisson.
// Ça tombe sur qui passe : nettement plus forts → attaque (assommer, prendre le butin) ; à égalité → péage ; plus faibles → rester caché.
// Après un coup réussi, la bande rentre ; le butin va au coffre du camp (`economie.ts`), où chacun prend sa part selon ses heures.
import { estGarde, estBandit, estChef } from './capacites';
import { accord, pronom } from './mots';
import type { Pt } from './geo';
import { librePourUneMission, nom, peutAgir, type Habitant } from './habitants';
import { coupDe, crime, estKo, forceDe, noter, subir } from './loi';
import { engager, quandIlTombe, quandLeJoueurFaitTomber } from './combat';
import { AU_CONTACT, confier, finir, reagir, suivre } from './cerveau';
import { CAMPS_DE_LA_CARTE } from './lieux';
import { trouverChemin } from './chemins';
import { porterPour } from './economie';
import { moi } from './joueur';
import type { Monde } from './monde';
import { ajouter, OBJETS, OUTILS, place, retirer, type IdObjet } from './objets';
import type { Fiche } from './fiche';
import { PRIX_BASE } from './production';
import { REGLAGES } from './reglages';
import { acte, avisDe } from './relations';
import { personne } from './societe';
import { noteDuChef } from './societe/places';
import { unVolDePlus } from './traits';

const B = REGLAGES.bandes;
/** `point` : le lieu, sur le chemin (au milieu des buissons) ; `cachettes` : les buissons autour ; `buissons` : celui de chacun. */
export interface Embuscade {
  camp: string; point: Pt; cachettes: Pt[]; nom: string;
  /** Le chef va chercher les siens (`aVoir` : ceux qu'il veut, dans l'ordre), puis la bande guette. */
  phase: 'appel' | 'guet'; aVoir: string[];
  /** Ceux qui en sont (le joueur : « joueur »). */
  membres: string[]; buissons: Record<string, Pt>;
  jusqua: number; vus: Set<string>;
  /** Le coup est fait : la bande rentre dès qu'on ne se bat plus. */
  reussi?: boolean;
}

const vivants = (m: Monde) => m.habitants.filter((h) => !h.fiche.mort);
const parId = (m: Monde, id: string) => m.habitants.find((h) => h.p.id === id);
/** À telle heure, aujourd'hui (en secondes de jeu). */
const aujourdhui = (m: Monde, heure: number): number => (Math.floor(m.horloge.t / REGLAGES.dureeJournee) + heure / 24) * REGLAGES.dureeJournee;
/** Le camp du joueur bandit, s'il l'est. */
export const campDuJoueur = (m: Monde): string | null => { const pl = m.joueur.place?.place; return (pl && estBandit(pl)) ? pl.camp ?? null : null; };
/** La force du joueur (la mesure des PNJ : ses points de vie et ses coups). */
export const forceDuJoueur = (m: Monde): number => (m.joueur.fiche.koJusqua !== null ? 0 : m.joueur.fiche.pv + coupDe(m.joueur.fiche) * 3);
const joueurDisponible = (m: Monde): boolean => { const f = m.joueur.fiche; return !f.mort && !f.prisonnier && f.koJusqua === null && !m.joueur.dort; };
const loinDe = (p: { x: number; y: number }, q: Pt): number => Math.hypot(p.x - q[0], p.y - q[1]);

/** L'embuscade où le joueur est engagé, s'il y en a une. */
export const embuscadeDuJoueur = (m: Monde): Embuscade | undefined => m.societe.embuscades.find((e) => e.membres.includes('joueur'));
/** Le joueur est-il en embuscade avec sa bande : en route avec elle, ou là où elle guette ? */
export function enEmbuscade(m: Monde): boolean {
  const e = embuscadeDuJoueur(m);
  if (!e || !joueurDisponible(m)) return false;
  return loinDe(m.joueur, e.point) < B.surgir + 2 || e.membres.some((id) => { const h = parId(m, id); return !!h && Math.hypot(h.x - m.joueur.x, h.y - m.joueur.y) < REGLAGES.portee.normale / 2; });
}

/** Les lieux où une bande s'embusque. */
export const lieuxDEmbuscade = (m: Monde, camp: string) => m.terrain.reperes.filter((d) => d.travail === 'embuscade' && d.carte === camp);
/** Une embuscade se prépare à ce lieu. */
export function preparer(m: Monde, camp: string, lieu: ReturnType<typeof lieuxDEmbuscade>[number], phase: Embuscade['phase'], membres: string[], aVoir: string[] = []): Embuscade {
  // Chacun son buisson, autour du lieu, parmi ceux qu'on atteint à pied (sinon, au lieu même).
  const atteints = (lieu.cachettes ?? []).filter((c) => !!trouverChemin(m.navigation, [lieu.x, lieu.y], c));
  const e: Embuscade = { camp, point: [lieu.x, lieu.y], cachettes: atteints.length ? atteints : [[lieu.x, lieu.y]], nom: lieu.nom, phase, aVoir, membres, buissons: {}, jusqua: aujourdhui(m, B.fin), vus: new Set() };
  m.societe.embuscades.push(e);
  return e;
}
/** Aller se cacher dans son buisson. */
export function allerGuetter(m: Monde, e: Embuscade, id: string): void {
  e.buissons[id] ??= e.cachettes[Object.keys(e.buissons).length % e.cachettes.length];
  const h = parId(m, id);
  if (h) h.vie.mission = confier('embuscade', e.buissons[id], [0, 24], { activite: `s'embusque (${e.nom})`, bulle: '🗡', raison: `Quand le chef le décide · Si aucun garde ne rôde · Alors la bande s'embusque, cachée dans les buissons autour du chemin (${e.nom})` });
}

/** Le chef décide d'une embuscade (au jour et à l'heure de l'agenda, s'il n'y a pas de garde près du lieu), et de ceux qu'il veut : parmi
 *  ceux qui sont près du camp, selon leurs traits, leur force et ce qu'il pense d'eux (comme pour une place). Si le chef est le joueur,
 *  c'est à lui de le faire (`ordres.ts`). */
export function deciderEmbuscades(m: Monde): void {
  const t = m.horloge.t;
  for (const camp of CAMPS_DE_LA_CARTE) {
    if (m.societe.embuscades.some((e) => e.camp === camp)) continue;
    const coffre = m.economie.coffres.find((b) => b.id === camp);
    const bande = vivants(m).filter((h) => estBandit(h.p) && h.p.maison === camp && librePourUneMission(h, t));
    const chef = bande.find((h) => estChef(h.p));
    if (!chef || !coffre) continue;
    const lieux = lieuxDEmbuscade(m, camp);
    // Le chef tire son lieu au hasard parmi les siens (décidé : deux chemins par trajet, deux lieux sur chacun) : la moitié du temps, il guette le chemin que personne ne prend.
    const lieu = lieux[Math.floor(m.societe.hasard() * lieux.length)];
    if (!lieu) continue;
    if (m.habitants.some((g) => !g.fiche.mort && estGarde(g.p) && loinDe(g, [lieu.x, lieu.y]) < B.gardeProche)) continue;
    const candidats: (Habitant | 'joueur')[] = bande.filter((h) => h !== chef && loinDe(h, coffre.point) < B.appel);
    if (campDuJoueur(m) === camp && joueurDisponible(m) && loinDe(m.joueur, coffre.point) < B.appel) candidats.push('joueur');
    if (!candidats.length) continue;
    const note = new Map(candidats.map((c) => [c, noteDuChef(m.societe, camp, c).note]));
    const aVoir = candidats.sort((x, y) => note.get(y)! - note.get(x)!).map((c) => (c === 'joueur' ? c : c.p.id));
    preparer(m, camp, lieu, 'appel', [chef.p.id], aVoir);
    noter(m, `${nom(chef)} veut s'embusquer (${lieu.nom}) : il va chercher ses hommes`);
  }
}

/** Le chef va trouver ceux qu'il veut, l'un après l'autre ; ceux qui sont partis loin du camp, tant pis : il en prend un autre. */
function appeler(m: Monde, e: Embuscade): void {
  const t = m.horloge.t, chef = parId(m, e.membres[0]), coffre = m.economie.coffres.find((b) => b.id === e.camp)!;
  if (!chef || !peutAgir(chef, t)) { dissoudre(m, e); return; }
  if (chef.vie.reaction) return;
  if (e.membres.length > B.compagnons || !e.aVoir.length || t > aujourdhui(m, B.finAppel)) {
    if (e.membres.length < 2) { noter(m, `${nom(chef)} n'a trouvé personne pour l'embuscade`); dissoudre(m, e); return; }
    e.phase = 'guet'; e.aVoir = [];
    if (m.demande?.sorte === 'embuscade') m.demande = null;
    for (const id of e.membres) allerGuetter(m, e, id);
    noter(m, `${nom(chef)} emmène ${e.membres.length - 1} bandit${e.membres.length > 2 ? 's' : ''} s'embusquer (${e.nom})`);
    if (e.membres.includes('joueur')) m.evenements.push(`🗡 La bande part : suis ${chef.p.prenom}, et cache-toi dans ton buisson (${e.nom}, marqué sur ta carte).`);
    return;
  }
  const id = e.aVoir[0], h = parId(m, id), p = id === 'joueur' ? m.joueur : h;
  const la = id === 'joueur' ? joueurDisponible(m) && campDuJoueur(m) === e.camp : !!h && librePourUneMission(h, t);
  if (!p || !la || loinDe(p, coffre.point) > B.appel) { e.aVoir.shift(); if (id === 'joueur' && m.demande?.sorte === 'embuscade') m.demande = null; return; }
  if (chef.vie.mission?.suit?.qui !== id)
    chef.vie.mission = confier('embuscade', [p.x, p.y], [0, 24], { activite: `va chercher ${h ? h.p.prenom : 'le naufragé'} (une embuscade, ${e.nom})`, bulle: '🗡', raison: `Quand le chef prépare une embuscade · Alors ${pronom(chef.p)} va chercher ceux qu'${pronom(chef.p)} veut avec ${pronom(chef.p) === 'elle' ? 'elle' : 'lui'}` }, { suit: suivre(id) });
  if (Math.hypot(chef.x - p.x, chef.y - p.y) > REGLAGES.portees.mainPropre) return;
  if (id === 'joueur') { m.demande ??= { sorte: 'embuscade', qui: chef.p.id, lieu: e.nom }; return; } // (il répond : `repondreDemande`)
  e.aVoir.shift();
  // Il vient, sauf s'il en veut au chef.
  if (avisDe(m.societe.relations, id, chef.p.id) <= REGLAGES.relations.paliers.hostile) { noter(m, `${nom(h!)} refuse de suivre ${nom(chef)}`); return; }
  e.membres.push(id);
  h!.vie.mission = confier('rassemblement', [chef.x, chef.y], [0, 24], { activite: `suit ${chef.p.prenom} (une embuscade)`, bulle: '🗡', raison: `Quand le chef vient le chercher · Alors ${pronom(h!.p)} le suit` }, { suit: suivre(chef.p.id) });
}

/** Le joueur répond au chef venu le chercher (décidé, 24/12) : refuser le déçoit un peu ; venir puis disparaître le fâche davantage. */
export function repondreAuChef(m: Monde, vient: boolean): string {
  const e = m.societe.embuscades.find((x) => x.phase === 'appel' && x.aVoir[0] === 'joueur'), chef = e && parId(m, e.membres[0]);
  if (!e || !chef) return '';
  e.aVoir.shift();
  if (!vient) { acte(m.societe.relations, personne(chef), moi(m), -B.refus, "tu n'as pas voulu venir en embuscade", 'acte', 'embuscade'); return `${chef.p.prenom} : « Une autre fois, alors. »`; }
  e.membres.push('joueur');
  return `Tu es de la partie : suis ${chef.p.prenom} (${e.nom}).`;
}

/** C'est fini (le coup est fait, l'heure est passée, plus personne) : chacun reprend sa journée. */
function dissoudre(m: Monde, e: Embuscade): void {
  for (const id of e.membres) finir(parId(m, id), 'embuscade', 'rassemblement');
  m.societe.embuscades.splice(m.societe.embuscades.indexOf(e), 1);
  if (!e.membres.includes('joueur')) return;
  const chef = parId(m, e.membres[0]), la = joueurDisponible(m) && loinDe(m.joueur, e.point) < REGLAGES.portee.normale;
  if (e.reussi) m.evenements.push('🗡 Le coup est fait : la bande rentre au camp. Ce que tu as pris est à toi ; mis au coffre, la bande t\'appréciera.');
  else if (la) m.evenements.push('🗡 Personne n\'est venu : la bande rentre au camp.');
  if (chef && !chef.fiche.mort && e.phase === 'guet' && !la && joueurDisponible(m)) {
    acte(m.societe.relations, personne(chef), moi(m), -B.disparaitre, 'tu devais venir en embuscade, et tu as disparu', 'acte', 'embuscade');
    m.evenements.push(`${chef.p.prenom} t'en veut : tu devais être à l'embuscade.`);
  }
}

/** À chaque pas : le chef rassemble les siens ; puis qui passe près d'une embuscade tombe dessus (attaque, péage ou rien, selon les forces). */
export function avancerEmbuscades(m: Monde): void {
  const t = m.horloge.t;
  for (const e of [...m.societe.embuscades]) {
    if (e.phase === 'appel') { appeler(m, e); continue; }
    const membres = e.membres.map((id) => parId(m, id)).filter((h): h is Habitant => !!h && peutAgir(h, t));
    const avec = e.membres.includes('joueur') && joueurDisponible(m);
    if (t > e.jusqua || (!membres.length && !avec) || (e.reussi && !membres.some((h) => h.vie.reaction?.cible))) { dissoudre(m, e); continue; }
    // Ceux qui sont sur place (dans leurs buissons, ou déjà aux prises avec quelqu'un).
    const la = membres.filter((h) => loinDe(h, e.point) < B.surgir + 1.5 || h.vie.reaction?.cible || h.vie.reaction?.sorte === 'racket');
    if (!la.length) continue;
    // La bande se bat ensemble (après les tests, déc. 2026) : si l'un des siens se bat, les autres s'y mettent.
    for (const h of la) {
      const cible = h.vie.reaction?.cible;
      if (!cible) continue;
      // (On ne se joint pas à la poursuite d'un fuyard : celui qui l'a pris en chasse le lâche bientôt.)
      const fuit = cible !== 'joueur' && parId(m, cible)?.vie.reaction?.sorte === 'fuite';
      if (!fuit) for (const o of la) if (o !== h && !o.vie.reaction?.cible) {
        if (cible === 'joueur') { o.vie.reaction = { ...h.vie.reaction!, sorte: 'combat', activite: 'attaque le naufragé', vers: [[m.joueur.x, m.joueur.y]], dernierCoup: 0 }; m.joueur.agresseurs.add(o.p.id); }
        else { const y = parId(m, cible); if (y) engager(m, o, y, h.vie.reaction!.issue ?? 'voler', `Quand un des siens se bat · Alors ${pronom(o.p)} s'y met aussi`); }
      }
    }
    // Et qui se bat contre l'un des siens (le joueur aussi, s'il en est) est un adversaire.
    for (const g of m.habitants) {
      const cible = g.vie.reaction?.cible;
      if (!cible || g.fiche.mort || estKo(g, t) || !e.membres.includes(cible) || e.membres.includes(g.p.id)) continue;
      for (const o of la) if (!o.vie.reaction?.cible) engager(m, o, g, 'voler', `Quand on attaque un des siens · Alors ${pronom(o.p)} le défend`);
    }
    // Qui s'est éloigné peut retomber dessus en repassant (après les tests, déc. 2026 : on repassait sans que rien n'arrive).
    for (const id of [...e.vus]) {
      const q = id === 'joueur' ? m.joueur : parId(m, id);
      if (!q || loinDe(q, e.point) > B.surgir + 2) e.vus.delete(id);
    }
    const force = la.reduce((s, h) => s + forceDe(h), 0) + (avec && loinDe(m.joueur, e.point) < B.surgir + 1.5 ? forceDuJoueur(m) : 0);
    // Le joueur passe au milieu des buissons : la bande surgit et vient à lui ; c'est à son contact qu'elle lui barre la route
    // (après les tests, déc. 2026 : le choix arrivait de loin, sans qu'on ait vu personne). Un bandit, on le laisse passer.
    const j = m.joueur, lui = forceDuJoueur(m);
    if (!e.reussi && !campDuJoueur(m) && !e.vus.has('joueur') && joueurDisponible(m) && loinDe(j, e.point) < B.surgir) {
      e.vus.add('joueur');
      if (force >= lui * B.peage) for (const h of la) if (!h.vie.reaction) h.vie.reaction = surgir(m, h, 'joueur', 'le naufragé');
    }
    const auContact = la.find((h) => h.vie.reaction?.sorte === 'racket' && h.vie.reaction.suit?.qui === 'joueur' && Math.hypot(h.x - j.x, h.y - j.y) <= REGLAGES.loi.contactSommation);
    if (auContact && !m.embuscade && !m.sommation) {
      m.embuscade = { n: la.length, peage: Math.max(10, Math.floor(j.fiche.bourse * (force >= lui * B.attaque ? B.butin : B.partPeage))) };
      for (const h of la) if (h.vie.reaction?.sorte === 'racket') h.vie.reaction = null;
    }
    // Les PNJ qui passent au milieu des buissons (pas les bandits).
    if (!e.reussi) for (const v of vivants(m)) {
      if (estBandit(v.p) || e.vus.has(v.p.id) || estKo(v, t) || loinDe(v, e.point) > B.surgir) continue;
      e.vus.add(v.p.id);
      const escorte = m.habitants.filter((g) => !g.fiche.mort && estGarde(g.p) && g !== v && Math.hypot(g.x - v.x, g.y - v.y) < 3);
      const eux = forceDe(v) + escorte.reduce((s, g) => s + forceDe(g), 0);
      if (force >= eux * B.attaque) {
        // L'attaque (après les tests de la V1 : un vrai combat, comme le joueur) : la bande se jette sur la victime, l'escorte se défend.
        for (const h of la) engager(m, h, v, 'voler', `Quand quelqu'un passe · Si la bande est plus forte · Alors elle attaque (${v.p.prenom})`);
        for (const g of escorte) engager(m, g, la[0], 'arreter', `Quand des bandits attaquent · Alors ${pronom(g.p)} défend ${v.p.prenom}`);
        // (Décidé, 24/12 : tous ceux qu'on voit attaquer sont recherchés, pas seulement le chef.)
        for (const h of la) crime(m, h.p.id, 'agression', [v.x, v.y], v);
        noter(m, `embuscade (${e.nom}) : la bande attaque ${nom(v)}${escorte.length ? ` (escorté${accord(v.p)} par ${escorte.length} garde${escorte.length > 1 ? 's' : ''})` : ''}`);
        if (avec) m.evenements.push(`🗡 ${v.p.prenom} passe : la bande attaque !`);
      } else if (force >= eux * B.peage) {
        // Le péage : la bande surgit et lui barre la route ; il s'arrête ; il paie au contact (rien à distance).
        for (const h of la) if (!h.vie.reaction) h.vie.reaction = surgir(m, h, v.p.id, v.p.prenom);
        v.vie.reaction = reagir(t, 'surpris', [v.x, v.y], { activite: "s'arrête : des bandits lui barrent la route", bulle: '😨', raison: `Quand des bandits surgissent · Si ${pronom(v.p)} ne peut pas leur tenir tête · Alors ${pronom(v.p)} s'arrête` }, { jusqua: t + (B.poursuite * REGLAGES.dureeJournee) / 24 });
      }
    }
    // Le péage, au contact : il paie ce qu'on lui demande à celui qui le lui demande, puis chacun reprend sa route.
    for (const h of la) {
      const r = h.vie.reaction, qui = r?.sorte === 'racket' ? r.suit?.qui : undefined;
      if (!qui || qui === 'joueur') continue;
      const v = parId(m, qui);
      if (!v || v.fiche.mort) { h.vie.reaction = null; continue; }
      if (Math.hypot(h.x - v.x, h.y - v.y) > REGLAGES.loi.contactSommation) continue;
      const k = Math.floor(v.fiche.bourse * B.partPeage); v.fiche.bourse -= k; pourLaBande(h, k);
      noter(m, `embuscade (${e.nom}) : ${nom(v)} paie le péage à ${nom(h)} (${k} œufs d'or)`);
      e.reussi = true;
      for (const x of la) if (x.vie.reaction?.sorte === 'racket' && x.vie.reaction.suit?.qui === qui) x.vie.reaction = null;
      if (v.vie.reaction?.sorte === 'surpris') v.vie.reaction = null;
    }
  }
}

/** L'or d'un coup : celui qui le prend le porte au coffre de sa bande. */
function pourLaBande(h: Habitant, k: number): void { h.fiche.bourse += k; if (estBandit(h.p)) porterPour(h, h.p.maison, k); }

/** Prendre le butin de quelqu'un qui est tombé (décidé, 24/12 ; la même règle pour tous) : une part de sa bourse, et ce qui tient dans son
 *  propre sac, le plus cher d'abord, sauf ses outils (et la poule, qui a ses règles). */
export function prendreLeButin(de: Fiche, a: Fiche): { oeufs: number; objets: [IdObjet, number][] } {
  const oeufs = Math.floor(de.bourse * B.butin), objets: [IdObjet, number][] = [];
  de.bourse -= oeufs;
  const ids = [...new Set(de.sac.cases.filter((c) => c && c.id !== 'poule' && !OUTILS.includes(c.id)).map((c) => c!.id))];
  for (const id of ids.sort((x, y) => (PRIX_BASE[y] ?? 0) - (PRIX_BASE[x] ?? 0))) {
    const sienne = id === 'arme' && !a.sac.cases.some((c) => c?.id === 'arme'), n = retirer(de.sac, id, Math.min(place(a.sac, id), 999));
    if (!n) continue;
    ajouter(a.sac, id, n); objets.push([id, n]);
    if (sienne) a.arme = Math.max(1, de.arme);
  }
  return { oeufs, objets };
}
export const direLeButin = (b: { oeufs: number; objets: [IdObjet, number][] }): string => [`${b.oeufs} œufs d'or`, ...b.objets.map(([id, n]) => `${OBJETS[id].icone} ${n}`)].join(', ');

/** La bande surgit de ses buissons et va barrer la route à quelqu'un (le temps d'une poursuite). */
function surgir(m: Monde, h: Habitant, qui: string, sonNom: string) {
  return reagir(m.horloge.t, 'racket', [h.x, h.y], { activite: `surgit devant ${sonNom}`, bulle: '🗡', raison: `Quand quelqu'un passe au milieu des buissons · Si la bande est assez forte · Alors elle surgit et lui barre la route` },
    { jusqua: m.horloge.t + (B.poursuite * REGLAGES.dureeJournee) / 24, suit: suivre(qui, AU_CONTACT) });
}

/** Le joueur répond aux bandits : payer, se battre, fuir. */
export function repondreEmbuscade(m: Monde, choix: 'payer' | 'battre' | 'fuir'): string {
  const e = m.embuscade;
  if (!e) return '';
  m.embuscade = null;
  const emb = m.societe.embuscades.find((x) => x.vus.has('joueur')), t = m.horloge.t;
  const eux = (emb?.membres ?? []).map((id) => parId(m, id)).filter((h): h is Habitant => !!h && peutAgir(h, t));
  if (choix === 'payer') {
    const k = Math.min(e.peage, m.joueur.fiche.bourse); m.joueur.fiche.bourse -= k;
    const h = eux.sort((x, y) => loinDe(x, [m.joueur.x, m.joueur.y]) - loinDe(y, [m.joueur.x, m.joueur.y]))[0];
    if (h) pourLaBande(h, k);
    if (emb) emb.reussi = true;
    return `Tu paies ${k} œufs d'or. Les bandits te laissent passer.`;
  }
  // Fuir (après les tests, déc. 2026 : ils ne poursuivaient pas) : la bande te court après, un moment.
  const fuir = choix === 'fuir';
  for (const h of eux) {
    h.vie.reaction = fuir ? reagir(t, 'combat', [m.joueur.x, m.joueur.y], { activite: 'poursuit le naufragé', bulle: '⚔', raison: 'Quand le naufragé s\'enfuit · Alors la bande lui court après' }, { jusqua: t + (B.poursuite * REGLAGES.dureeJournee) / 24, cible: 'joueur', issue: 'voler' })
      : reagir(t, 'combat', [m.joueur.x, m.joueur.y], { activite: 'attaque le naufragé', bulle: '⚔', raison: 'Quand le naufragé refuse de payer · Alors la bande attaque' }, { cible: 'joueur', issue: 'voler' });
    m.joueur.agresseurs.add(h.p.id);
  }
  if (!eux.length) return 'Tu prends la fuite.';
  return fuir ? 'Tu prends la fuite… les bandits te courent après !' : 'Tu refuses : les bandits attaquent ! (Espace : frapper)';
}

/** Le joueur est tombé sous les coups d'un bandit : il perd sa part de butin, comme tout le monde. */
export function joueurVole(m: Monde, par: Habitant): string {
  const b = prendreLeButin(m.joueur.fiche, par.fiche);
  pourLaBande(par, b.oeufs); unVolDePlus(par.fiche);
  const e = m.societe.embuscades.find((x) => x.membres.includes(par.p.id)); if (e) e.reussi = true;
  return direLeButin(b);
}

// Quand quelqu'un tombe dans une embuscade : celui qui l'a fait tomber prend le butin (un bandit PNJ le rapporte toujours au camp).
quandIlTombe.push((m, x, y, issue) => {
  if (issue !== 'voler' || !estBandit(x.p) || y.fiche.mort) return;
  const b = prendreLeButin(y.fiche, x.fiche); pourLaBande(x, b.oeufs); unVolDePlus(x.fiche);
  noter(m, `embuscade : ${nom(y)} tombe, ${nom(x)} lui prend ${direLeButin(b)}`);
  coupReussi(m, x.p.id, x.p.maison, y);
});
quandLeJoueurFaitTomber.push((m, y) => {
  const e = embuscadeDuJoueur(m);
  if (!e || estBandit(y.p) || !enEmbuscade(m)) return '';
  const b = prendreLeButin(y.fiche, m.joueur.fiche); m.joueur.fiche.bourse += b.oeufs;
  subir(m, 'vol', 'joueur', y, true);
  const dit = unVolDePlus(m.joueur.fiche);
  coupReussi(m, 'joueur', e.camp, y);
  return ` Tu lui prends ${direLeButin(b)} : c'est à toi, ou au coffre de la bande.${dit}`;
});
function coupReussi(m: Monde, qui: string, camp: string, y: Habitant): void {
  const cle = `${camp}|${y.p.royaume}`; m.societe.guerre.embuscades[cle] = (m.societe.guerre.embuscades[cle] ?? 0) + 1;
  const e = m.societe.embuscades.find((x) => x.membres.includes(qui)); if (e) e.reussi = true;
  for (const h of m.habitants) if (h.vie.reaction?.cible === y.p.id && h.vie.reaction.issue === 'voler') h.vie.reaction = null;
}
