// Les bandes (v0.9, S16). Trois camps, chacun avec un chef ; les autres récoltent et vendent ; ils ne souffrent pas de la faim.
// La souffrance mène aux bandes ; un bandit qui a de quoi s'installer revient (décidé). L'embuscade est une décision du chef :
// il emmène ses meilleurs sur un chemin ; ça tombe sur qui passe ; nettement plus forts → attaque (assommer, voler) ;
// à égalité → péage ; plus faibles → rester caché. Les gardes arrêtent les bandits recherchés qu'ils voient.
import { accord, pronom } from './mots';
import type { Pt } from './geo';
import { librePourUneMission, nom, peutAgir, placer, type Habitant } from './habitants';
import { assommer, crime, estKo, forceDe, noter } from './loi';
import { engager, quandIlTombe } from './combat';
import { AU_CONTACT, confier, reagir, suivre } from './cerveau';
import { CAMPS_DE_LA_CARTE, endroit, ROYAUMES_DE_LA_CARTE } from './lieux';
import { trouverChemin } from './chemins';
import type { Monde } from './monde';
import { REGLAGES } from './reglages';
import { voitOuSent } from './vue';
import { ageDe, annonces, maisonA, TAVERNES } from './societe';
import { quiPeuventAgir } from './societe/commun';
import { lireHeure } from './temps';
import { a, ajouterTrait } from './traits';

const B = REGLAGES.bandes;
/** `point` : le lieu, sur le chemin (au milieu des buissons) ; `cachettes` : les buissons autour, un par bandit. */
export interface Embuscade { camp: string; point: Pt; cachettes: Pt[]; nom: string; membres: string[]; jusqua: number; vus: Set<string> }
const CAMPS = CAMPS_DE_LA_CARTE;

const vivants = (m: Monde) => m.habitants.filter((h) => !h.fiche.mort);

/** Chaque soir : celui qui a connu trop de jours de faim, sans maison ni place, rejoint la bande la plus proche (décidé : la souffrance mène aux bandes). */
export function misere(m: Monde): void {
  const soc = m.societe;
  for (const h of quiPeuventAgir(m.habitants, m.horloge.t)) {
    if (['bandit', 'noblesse', 'garde', 'intendant'].includes(h.p.role) || ageDe(h, m.horloge) < REGLAGES.vie.ageCouple || maisonA(soc, h.p.id) || h.fiche.conjoint) continue;
    const seuil = B.joursDeFaim * (a(h.fiche.traits, 'honnête') ? B.honnete : a(h.fiche.traits, 'sans scrupules') ? B.sansScrupules : 1);
    if (h.fiche.joursAffame < seuil || h.fiche.bourse >= B.sansLeSou) continue;
    // La bande la plus proche (ou celle d'un ami, plus tard).
    const camp = CAMPS.map((c) => ({ c, feu: m.terrain.decors.find((d) => d.type === 'feu' && d.carte === c) }))
      .filter((x) => x.feu && m.habitants.filter((y) => !y.fiche.mort && y.p.role === 'bandit' && y.p.maison === x.c).length < B.couchages)
      .sort((x, y) => Math.hypot(x.feu!.x - h.x, x.feu!.y - h.y) - Math.hypot(y.feu!.x - h.x, y.feu!.y - h.y))[0];
    if (!camp) continue;
    const ancienne = soc.places.find((p) => p.titulaire === h.p.id);
    if (ancienne) { ancienne.titulaire = null; ancienne.libreDepuis = lireHeure(m.horloge).jour; }
    const modele = m.habitants.find((x) => x.p.role === 'bandit' && x.p.maison === camp.c);
    let pl = soc.places.find((p) => p.role === 'bandit' && p.camp === camp.c && p.grade === 'bandit' && !p.titulaire);
    if (!pl) { pl = { id: soc.places.length + 9000, royaume: 'hors', role: 'bandit', grade: 'bandit', travail: modele?.p.travail ?? null, logement: null, camp: camp.c, titulaire: null, libreDepuis: 0 }; soc.places.push(pl); }
    pl.titulaire = h.p.id;
    h.p.role = 'bandit'; h.p.grade = 'bandit'; h.p.royaume = 'hors'; h.p.maison = camp.c; h.p.travail = pl.travail;
    h.fiche.joursAffame = 0; h.vie.commande = null; h.vie.mission = null;
    // (L'ouvrier d'un chantier part avec l'argent qu'il portait pour lui.)
    if (h.vie.chantier) { h.fiche.bourse += h.vie.chantier.porte; h.vie.chantier = null; } h.vie.bandeDepuis = lireHeure(m.horloge).jour;
    placer(h, soc.placeur, m.habitants.filter((x) => x.p.maison === camp.c).length);
    soc.stats.bandits++;
    noter(m, `${nom(h)}, affamé${accord(h.p)}, rejoint la bande (${camp.c.replace('camp_', '')}) (Quand ${pronom(h.p)} a trop faim · Si ${pronom(h.p)} n'a ni maison ni place · Alors ${pronom(h.p)} rejoint les bandits)`);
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
    const pl = soc.places.find((p) => p.titulaire === h.p.id);
    if (pl) { pl.titulaire = null; pl.libreDepuis = jour; }
    h.p.role = 'journalier'; h.p.grade = null; h.p.royaume = r as Habitant['p']['royaume']; h.p.maison = TAVERNES[r]; h.p.travail = null;
    ajouterTrait(h.fiche.traits, 'a été bandit');
    placer(h, soc.placeur, 0); h.vie.sansPlaceDepuis = jour;
    soc.stats.retours++;
    noter(m, `${nom(h)} quitte la bande et revient (${r}) : ${h.fiche.bourse} œufs d'or, de quoi s'installer`);
  }
}

/** Le chef décide d'une embuscade (au jour et à l'heure de l'agenda, s'il n'y a pas de garde près du lieu) : il y emmène ses meilleurs. */
export function deciderEmbuscades(m: Monde): void {
  const t = m.horloge.t;
  for (const camp of CAMPS) {
    if (m.societe.embuscades.some((e) => e.camp === camp)) continue;
    const bande = vivants(m).filter((h) => h.p.role === 'bandit' && h.p.maison === camp && librePourUneMission(h, t));
    const chef = bande.find((h) => h.p.grade === 'chef');
    if (!chef || bande.length < 2) continue;
    const lieux = m.terrain.reperes.filter((d) => d.travail === 'embuscade' && d.carte === camp);
    // Le chef tire son lieu au hasard parmi les siens (décidé : deux chemins par trajet, deux lieux sur chacun) : la moitié du temps, il guette le chemin que personne ne prend.
    const lieu = lieux[Math.floor(m.societe.hasard() * lieux.length)];
    if (!lieu) continue;
    if (m.habitants.some((g) => !g.fiche.mort && g.p.role === 'garde' && Math.hypot(g.x - lieu.x, g.y - lieu.y) < B.gardeProche)) continue;
    const membres = [chef, ...bande.filter((h) => h !== chef).sort((x, y) => forceDe(y) - forceDe(x)).slice(0, 2)];
    const fin = t + ((B.fin - B.debut) * REGLAGES.dureeJournee) / 24;
    // Chacun son buisson, autour du lieu, parmi ceux qu'on atteint à pied (sinon, au lieu même).
    const atteints = (lieu.cachettes ?? []).filter((c) => !!trouverChemin(m.navigation, [lieu.x, lieu.y], c));
    const cachettes: Pt[] = atteints.length ? atteints : [[lieu.x, lieu.y]];
    membres.forEach((h, i) => { h.vie.mission = confier('embuscade', cachettes[i % cachettes.length], [B.debut, B.fin], { activite: `s'embusque (${lieu.nom})`, bulle: '🗡', raison: `Quand le chef le décide · Si aucun garde ne rôde · Alors la bande s'embusque, cachée dans les buissons autour du chemin (${lieu.nom})` }); });
    m.societe.embuscades.push({ camp, point: [lieu.x, lieu.y], cachettes, nom: lieu.nom, membres: membres.map((h) => h.p.id), jusqua: fin, vus: new Set() });
    noter(m, `${nom(chef)} emmène ${membres.length - 1} bandit${membres.length > 2 ? 's' : ''} s'embusquer (${lieu.nom})`);
  }
}

/** À chaque pas : qui passe près d'une embuscade tombe dessus (attaque, péage ou rien, selon les forces). */
export function avancerEmbuscades(m: Monde): void {
  const t = m.horloge.t;
  for (const e of [...m.societe.embuscades]) {
    const membres = e.membres.map((id) => m.habitants.find((h) => h.p.id === id)).filter((h): h is Habitant => !!h && !h.fiche.mort && !estKo(h, t));
    if (t > e.jusqua || !membres.length) {
      for (const h of membres) h.vie.mission = null;
      m.societe.embuscades.splice(m.societe.embuscades.indexOf(e), 1);
      continue;
    }
    // Ceux qui sont sur place (dans leurs buissons, ou déjà aux prises avec quelqu'un).
    const la = membres.filter((h) => Math.hypot(h.x - e.point[0], h.y - e.point[1]) < B.surgir + 1.5 || h.vie.reaction?.cible || h.vie.reaction?.sorte === 'racket');
    if (!la.length) continue;
    // La bande se bat ensemble (après les tests, déc. 2026) : si l'un des siens se bat, les autres s'y mettent.
    for (const h of la) {
      const cible = h.vie.reaction?.cible;
      if (!cible) continue;
      // (On ne se joint pas à la poursuite d'un fuyard : celui qui l'a pris en chasse le lâche bientôt.)
      const fuit = cible !== 'joueur' && m.habitants.find((q) => q.p.id === cible)?.vie.reaction?.sorte === 'fuite';
      if (!fuit) for (const o of la) if (o !== h && !o.vie.reaction?.cible) {
        if (cible === 'joueur') { o.vie.reaction = { ...h.vie.reaction!, sorte: 'combat', activite: 'attaque le naufragé', vers: [[m.joueur.x, m.joueur.y]], dernierCoup: 0 }; m.joueur.agresseurs.add(o.p.id); }
        else { const y = m.habitants.find((q) => q.p.id === cible); if (y) engager(m, o, y, h.vie.reaction!.issue ?? 'voler', `Quand un des siens se bat · Alors ${pronom(o.p)} s'y met aussi`); }
      }
      // Et qui se bat contre l'un des siens est un adversaire.
    }
    for (const g of m.habitants) {
      const cible = g.vie.reaction?.cible;
      if (!cible || g.fiche.mort || estKo(g, t) || !e.membres.includes(cible)) continue;
      for (const o of la) if (!o.vie.reaction?.cible) engager(m, o, g, 'voler', `Quand on attaque un des siens · Alors ${pronom(o.p)} le défend`);
    }
    // Qui s'est éloigné peut retomber dessus en repassant (après les tests, déc. 2026 : on repassait sans que rien n'arrive).
    for (const id of [...e.vus]) {
      const q = id === 'joueur' ? m.joueur : m.habitants.find((x) => x.p.id === id);
      if (!q || Math.hypot(q.x - e.point[0], q.y - e.point[1]) > B.surgir + 2) e.vus.delete(id);
    }
    const force = la.reduce((s, h) => s + forceDe(h), 0);
    // Le joueur passe au milieu des buissons : la bande surgit et vient à lui ; c'est à son contact qu'elle lui barre la route
    // (après les tests, déc. 2026 : le choix arrivait de loin, sans qu'on ait vu personne).
    const j = m.joueur, lui = j.fiche.pv + (j.fiche.sac.cases.some((c) => c?.id === 'arme') ? REGLAGES.loi.arme * 3 : REGLAGES.loi.mains * 3);
    if (!e.vus.has('joueur') && j.fiche.koJusqua === null && !j.fiche.mort && !j.fiche.prisonnier && Math.hypot(j.x - e.point[0], j.y - e.point[1]) < B.surgir) {
      e.vus.add('joueur');
      if (force >= lui * B.peage) for (const h of la) if (!h.vie.reaction) h.vie.reaction = surgir(m, h, 'joueur', 'le naufragé');
    }
    const auContact = la.find((h) => h.vie.reaction?.sorte === 'racket' && h.vie.reaction.suit?.qui === 'joueur' && Math.hypot(h.x - j.x, h.y - j.y) <= REGLAGES.loi.contactSommation);
    if (auContact && !m.embuscade && !m.sommation) {
      m.embuscade = { n: e.membres.length, peage: Math.max(10, Math.floor(j.fiche.bourse * (force >= lui * B.attaque ? B.butin : B.partPeage))) };
      for (const h of la) if (h.vie.reaction?.sorte === 'racket') h.vie.reaction = null;
    }
    // Les PNJ qui passent au milieu des buissons (pas les bandits).
    for (const v of vivants(m)) {
      if (v.p.role === 'bandit' || e.vus.has(v.p.id) || estKo(v, t) || Math.hypot(v.x - e.point[0], v.y - e.point[1]) > B.surgir) continue;
      e.vus.add(v.p.id);
      const escorte = m.habitants.filter((g) => !g.fiche.mort && g.p.role === 'garde' && g !== v && Math.hypot(g.x - v.x, g.y - v.y) < 3);
      const eux = forceDe(v) + escorte.reduce((s, g) => s + forceDe(g), 0);
      const chef = membres.find((h) => h.p.grade === 'chef') ?? membres[0];
      if (force >= eux * B.attaque) {
        // L'attaque (après les tests de la V1 : un vrai combat, comme le joueur) : la bande se jette sur la victime, l'escorte se défend.
        for (const h of la) engager(m, h, v, 'voler', `Quand quelqu'un passe · Si la bande est plus forte · Alors elle attaque (${v.p.prenom})`);
        for (const g of escorte) engager(m, g, la[0], 'arreter', `Quand des bandits attaquent · Alors ${pronom(g.p)} défend ${v.p.prenom}`);
        crime(m, chef.p.id, 'agression', [v.x, v.y], v);
        noter(m, `embuscade (${e.nom}) : la bande attaque ${nom(v)}${escorte.length ? ` (escorté${accord(v.p)} par ${escorte.length} garde${escorte.length > 1 ? 's' : ''})` : ''}`);
      } else if (force >= eux * B.peage) {
        // Le péage : la bande surgit et lui barre la route ; il s'arrête ; il paie au contact (rien à distance).
        for (const h of la) if (!h.vie.reaction) h.vie.reaction = surgir(m, h, v.p.id, v.p.prenom);
        v.vie.reaction = reagir(t, 'surpris', [v.x, v.y], { activite: "s'arrête : des bandits lui barrent la route", bulle: '😨', raison: `Quand des bandits surgissent · Si ${pronom(v.p)} ne peut pas leur tenir tête · Alors ${pronom(v.p)} s'arrête` }, { jusqua: t + (B.poursuite * REGLAGES.dureeJournee) / 24 });
      }
    }
    // Le péage, au contact : il paie ce qu'on lui demande, puis chacun reprend sa route.
    for (const h of la) {
      const r = h.vie.reaction, qui = r?.sorte === 'racket' ? r.suit?.qui : undefined;
      if (!qui || qui === 'joueur') continue;
      const v = m.habitants.find((x) => x.p.id === qui);
      if (!v || v.fiche.mort) { h.vie.reaction = null; continue; }
      if (Math.hypot(h.x - v.x, h.y - v.y) > REGLAGES.loi.contactSommation) continue;
      const chef = membres.find((x) => x.p.grade === 'chef') ?? membres[0];
      const k = Math.floor(v.fiche.bourse * B.partPeage); v.fiche.bourse -= k; chef.fiche.bourse += k;
      noter(m, `embuscade (${e.nom}) : ${nom(v)} paie le péage (${k} œufs d'or)`);
      for (const x of la) if (x.vie.reaction?.sorte === 'racket' && x.vie.reaction.suit?.qui === qui) x.vie.reaction = null;
      if (v.vie.reaction?.sorte === 'surpris') v.vie.reaction = null;
    }
  }
}

/** La bande surgit de ses buissons et va barrer la route à quelqu'un (le temps d'une poursuite). */
function surgir(m: Monde, h: Habitant, qui: string, sonNom: string) {
  return reagir(m.horloge.t, 'racket', [h.x, h.y], { activite: `surgit devant ${sonNom}`, bulle: '🗡', raison: `Quand quelqu'un passe au milieu des buissons · Si la bande est assez forte · Alors elle surgit et lui barre la route` },
    { jusqua: m.horloge.t + (B.poursuite * REGLAGES.dureeJournee) / 24, suit: suivre(qui, AU_CONTACT) });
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

/** Le joueur répond aux bandits : payer, se battre, fuir. */
export function repondreEmbuscade(m: Monde, choix: 'payer' | 'battre' | 'fuir'): string {
  const e = m.embuscade;
  if (!e) return '';
  m.embuscade = null;
  const emb = m.societe.embuscades.find((x) => x.vus.has('joueur'));
  if (choix === 'payer') {
    const k = Math.min(e.peage, m.joueur.fiche.bourse); m.joueur.fiche.bourse -= k;
    const chef = emb && m.habitants.find((h) => h.p.id === emb.membres[0]);
    if (chef) chef.fiche.bourse += k;
    return `Tu paies ${k} œufs d'or. Les bandits te laissent passer.`;
  }
  if (choix === 'battre' && emb) {
    for (const id of emb.membres) {
      const h = m.habitants.find((x) => x.p.id === id);
      if (h && !h.fiche.mort) h.vie.reaction = reagir(m.horloge.t, 'combat', [m.joueur.x, m.joueur.y], { activite: 'attaque le naufragé', bulle: '⚔', raison: 'Quand le naufragé refuse de payer · Alors la bande attaque' }, { cible: 'joueur' });
      if (h) m.joueur.agresseurs.add(h.p.id);
    }
    return 'Tu refuses : les bandits attaquent ! (Espace : frapper)';
  }
  // Fuir (après les tests, déc. 2026 : ils ne poursuivaient pas) : la bande te court après, un moment.
  if (choix === 'fuir' && emb) {
    for (const id of emb.membres) {
      const h = m.habitants.find((x) => x.p.id === id);
      if (h && !h.fiche.mort && !estKo(h, m.horloge.t)) { h.vie.reaction = reagir(m.horloge.t, 'combat', [m.joueur.x, m.joueur.y], { activite: 'poursuit le naufragé', bulle: '⚔', raison: 'Quand le naufragé s\'enfuit · Alors la bande lui court après' }, { jusqua: m.horloge.t + (B.poursuite * REGLAGES.dureeJournee) / 24, cible: 'joueur', issue: 'voler' }); m.joueur.agresseurs.add(h.p.id); }
    }
    return 'Tu prends la fuite… les bandits te courent après !';
  }
  return 'Tu prends la fuite.';
}

// Quand quelqu'un tombe : la bande vole sa victime ; les gardes emmènent le recherché au cachot.
quandIlTombe.push((m, x, y, issue) => {
  const t = m.horloge.t;
  if (issue === 'voler' && x.p.role === 'bandit') {
    const k = Math.floor(y.fiche.bourse * B.butin); y.fiche.bourse -= k; x.fiche.bourse += k;
    noter(m, `embuscade : ${nom(y)} tombe, ${nom(x)} lui prend ${k} œufs d'or`);
    const cle = `${x.p.maison}|${y.p.royaume}`; m.societe.guerre.embuscades[cle] = (m.societe.guerre.embuscades[cle] ?? 0) + 1;
    for (const h of m.habitants) if (h.vie.reaction?.cible === y.p.id && h.vie.reaction.issue === 'voler') h.vie.reaction = null;
  }
  if (issue === 'arreter' && x.p.role === 'garde') {
    const r = x.p.royaume;
    assommer(y, t, 12);
    if (y.fiche.etoiles[r]) { y.fiche.etoiles[r] = 0; m.societe.loi.stats.arrestations++; }
    noter(m, `${nom(x)} (garde, ${r}) arrête ${nom(y)} : une nuit au cachot`);
    for (const h of m.habitants) if (h.vie.reaction?.cible === y.p.id) h.vie.reaction = null;
  }
});
