// La poule aux œufs d'or (V1, S18). Unique ; elle pond chaque matin ; elle appartient à qui la tient (on peut la porter, la voler,
// la vendre). Elle circule par la convoitise et l'usure : l'usure monte avec le temps, bien plus vite selon qui l'on est (les rois
// la gardent le plus longtemps) ; usé, on la vend au plus offrant (pas à la guilde, qui refuse). Le roi du royaume essaie de la
// racheter, jusqu'à aller négocier lui-même. Le chef de bande la prend aux siens. On l'apprend par les yeux : celui qui la tient
// l'emporte avec lui. Un roi qui l'a perdue écrit « retrouver la poule » sur l'ardoise : un haut fait.
import { ROYAUMES_DE_LA_CARTE } from './lieux';
import { confier, suivre } from './cerveau';
import { nom, peutAgir, type Habitant } from './habitants';
import { noter } from './loi';
import type { Monde } from './monde';
import { ajouter, compter, retirer } from './objets';
import { REGLAGES } from './reglages';
import type { Pt } from './geo';
import { acte } from './relations';
import { personne } from './societe';
import { auTresor } from './societe/pouvoir';
import { lireHeure } from './temps';
import { a } from './traits';

const P = REGLAGES.poule;
export interface EtatPoule {
  usure: number;
  /** Ce que chaque royaume sait de l'endroit où elle est (son roi) : chez qui, et depuis quand. */
  connue: Record<string, string>;
  /** Le royaume qui l'a perdue et la cherche (« retrouver la poule », un haut fait). */
  cherchee: string | null;
  journal: string[];
  /** Une affaire en cours (après les tests de la V2 : rien à distance) : le détenteur usé qui va la vendre, le roi qui va la racheter. */
  affaire?: { sorte: 'vente' | 'rachat'; vendeur: string; acheteur: string; prix: number; depuis: number } | null;
}
export const nouvellePoule = (): EtatPoule => ({ usure: 0, connue: { plaines: '', port: '', montagnes: '' }, cherchee: null, journal: [], affaire: null });

/** Qui la tient : le joueur, un habitant, ou le trésor d'un royaume (personne). */
export function detenteur(m: Monde): { joueur: boolean; h: Habitant | null; royaume: string } {
  const id = m.economie.pouleChez;
  if (id === 'joueur') return { joueur: true, h: null, royaume: '' };
  if (id.startsWith('royaume:')) return { joueur: false, h: null, royaume: id.slice(8) };
  if (id.startsWith('depot:')) return { joueur: false, h: null, royaume: '' };
  const h = m.habitants.find((x) => x.p.id === id) ?? null;
  return { joueur: false, h, royaume: h?.p.royaume ?? 'hors' };
}
/** Où est la poule (le mode triche la montre sur la carte) : chez qui la tient ; au trésor, près du roi. */
export function ouEstLaPoule(m: Monde): Pt | null {
  const d = detenteur(m);
  if (d.joueur) return [m.joueur.x, m.joueur.y];
  if (d.h) return [d.h.x, d.h.y];
  const dep = depotDeLaPoule(m);
  if (dep) return dep.point;
  const roi = roiDe(m, d.royaume);
  return roi ? [roi.x, roi.y] : null;
}
const estRoi = (h: Habitant | null) => !!h && h.p.role === 'noblesse' && h.p.grade === 'roi';
const roiDe = (m: Monde, r: string) => m.habitants.find((h) => !h.fiche.mort && h.p.role === 'noblesse' && h.p.grade === 'roi' && h.p.royaume === r);

/** La valeur de la poule : … jours de ponte (le prix qu'on en demande). */
export const prixPoule = (): number => P.valeurEnJours * REGLAGES.economie.ponte;

/** Changer de main (une vente, un vol, un don) ; le royaume qui la perd se met à la chercher. */
export function donner(m: Monde, a: string, raison: string): void {
  const avant = detenteur(m);
  if (avant.joueur) retirer(m.joueur.fiche.sac, 'poule', 1);
  if (a === 'joueur') ajouter(m.joueur.fiche.sac, 'poule', 1);
  m.economie.pouleChez = a;
  m.poule.usure = 0;
  const roiAvant = estRoi(avant.h) ? avant.h!.p.royaume : avant.royaume && !avant.h && !avant.joueur ? avant.royaume : null;
  const apres = detenteur(m);
  if (roiAvant && !(estRoi(apres.h) && apres.h!.p.royaume === roiAvant)) { m.poule.cherchee = roiAvant; m.poule.connue[roiAvant] = ''; }
  if (estRoi(apres.h) && m.poule.cherchee === apres.h!.p.royaume) m.poule.cherchee = null;
  noterPoule(m, `la poule passe ${a === 'joueur' ? 'au naufragé' : `à ${apres.h ? nom(apres.h) : a}`} (${raison})`);
}

/** Le tas où elle a été abandonnée (V2), s'il y en a un. */
export const depotDeLaPoule = (m: Monde) => (m.economie.pouleChez.startsWith('depot:') ? m.economie.depots.liste.find((d) => `depot:${d.n}` === m.economie.pouleChez) : undefined);

/** Chaque matin : l'usure de celui qui la tient (décidé : un concept de jeu, une stat qui monte tant que ça dure ; bien plus vite selon qui
 *  l'on est ; les rois la gardent le plus longtemps). Usé, il va la vendre au plus offrant (à pied : décidé, rien à distance) ; s'il ne
 *  trouve personne et s'use encore, il finit par l'abandonner là où il est (le premier qui passe la ramasse). */
export function userPoule(m: Monde): void {
  const d = detenteur(m);
  if (d.joueur || !d.h) return;
  const h = d.h, U = P.usure;
  const vitesse = estRoi(h) ? U.roi : h.p.role === 'noblesse' ? U.noble : h.p.role === 'bandit' ? U.bandit : h.p.role === 'marchand' ? U.marchand : h.p.role === 'garde' ? U.garde : U.autre;
  m.poule.usure += vitesse * (a(h.fiche.traits, 'courageux') ? 0.7 : a(h.fiche.traits, 'peureux') ? 1.5 : 1);
  if (m.poule.usure >= P.usureAbandon && !estRoi(h)) { abandonner(m, h); return; }
  if (m.poule.usure < 100 || m.poule.affaire) return;
  // Le plus offrant (pas la guilde) : un roi (il paie au trésor, chez lui), sinon un marchand (de sa bourse).
  const offres = ROYAUMES_DE_LA_CARTE.map((r) => ({ r, roi: roiDe(m, r) })).filter((x) => x.roi && x.roi !== h)
    .map((x) => ({ ...x, prix: Math.min(prixPoule(), Math.floor(m.economie.tresors[x.r] * P.partDuTresor)) })).filter((x) => x.prix > 0)
    .sort((x, y) => y.prix - x.prix);
  const marchand = m.habitants.filter((x) => peutAgir(x, m.horloge.t) && x.p.role === 'marchand' && x.p.royaume !== 'hors').sort((x, y) => y.fiche.bourse - x.fiche.bourse)[0];
  const o = offres[0];
  if (o && (!marchand || o.prix >= marchand.fiche.bourse * 0.8 || h.p.role !== 'bandit')) m.poule.affaire = { sorte: 'vente', vendeur: h.p.id, acheteur: o.roi!.p.id, prix: o.prix, depuis: m.horloge.t };
  else if (marchand) m.poule.affaire = { sorte: 'vente', vendeur: h.p.id, acheteur: marchand.p.id, prix: Math.floor(marchand.fiche.bourse * 0.8), depuis: m.horloge.t };
  if (m.poule.affaire) noterPoule(m, `${nom(h)}, usé${h.p.genre === 'F' ? 'e' : ''}, part vendre la poule à ${nom(m.habitants.find((x) => x.p.id === m.poule.affaire!.acheteur)!)}`);
}
/** L'abandonner là où l'on est : un tas que le premier venu ramasse. */
function abandonner(m: Monde, h: Habitant): void {
  const d = { n: m.economie.depots.prochain++, sorte: 'tombe' as const, nom: 'la poule abandonnée', point: [h.x, h.y] as Pt, sac: { taille: 'sac_marchand' as const, cases: Array(4).fill(null) }, bourse: 0, proprietaire: null, laissePar: h.p.id };
  m.economie.depots.liste.push(d);
  m.economie.pouleChez = `depot:${d.n}`; m.poule.usure = 0; m.poule.affaire = null;
  noterPoule(m, `${nom(h)}, à bout, abandonne la poule (là où ${h.p.genre === 'F' ? 'elle' : 'il'} est)`);
}

/** Chaque jour : le roi rachète la poule à qui la tient dans son royaume (décidé : il va négocier lui-même ; il prend l'argent au trésor) ;
 *  le chef de bande la prend aux siens quand ils se retrouvent. */
export function convoitises(m: Monde): void {
  const d = detenteur(m);
  if (d.joueur || !d.h || m.poule.affaire) return;
  const h = d.h;
  if (h.p.role === 'bandit' && h.p.grade !== 'chef') return; // (voir affaires : le chef la prend quand ils se retrouvent)
  if (estRoi(h) || h.p.role === 'bandit') return;
  const roi = roiDe(m, h.p.royaume);
  if (!roi || !m.poule.connue[h.p.royaume] || !peutAgir(roi, m.horloge.t) || !auTresor(m.societe, roi, roi.p.royaume)) return;
  const offre = Math.min(prixPoule(), Math.floor(m.economie.tresors[h.p.royaume] * P.partDuTresor));
  if (offre <= 0) return;
  m.economie.tresors[h.p.royaume] -= offre; roi.fiche.bourse += offre;
  m.poule.affaire = { sorte: 'rachat', vendeur: h.p.id, acheteur: roi.p.id, prix: offre, depuis: m.horloge.t };
  noterPoule(m, `le roi ${roi.p.prenom} (${roi.p.royaume}) part racheter la poule à ${nom(h)} (${offre} œufs d'or)`);
}

/** À chaque pas : l'affaire en cours se fait sur place ; la poule abandonnée, le premier qui passe la ramasse ; le chef la prend aux siens. */
export function affairesDeLaPoule(m: Monde): void {
  const t = m.horloge.t, f = m.poule.affaire;
  // Le chef de bande la prend aux siens quand ils se retrouvent (décidé : il ne négocie pas).
  const d0 = detenteur(m);
  if (d0.h && d0.h.p.role === 'bandit' && d0.h.p.grade !== 'chef') {
    const chef = m.habitants.find((x) => peutAgir(x, t) && x.p.role === 'bandit' && x.p.grade === 'chef' && x.p.maison === d0.h!.p.maison);
    if (chef && Math.hypot(chef.x - d0.h.x, chef.y - d0.h.y) < 2) donner(m, chef.p.id, `le chef ne négocie pas avec les siens : il la prend`);
  }
  // La poule abandonnée : le premier qui passe (et peut agir) la ramasse.
  const tas = depotDeLaPoule(m);
  if (tas) {
    const qui = m.habitants.find((x) => x.p.id !== tas.laissePar && peutAgir(x, t) && Math.hypot(x.x - tas.point[0], x.y - tas.point[1]) < 1);
    if (qui) { m.economie.depots.liste.splice(m.economie.depots.liste.indexOf(tas), 1); qui.fiche.bourse += tas.bourse; tas.bourse = 0; donner(m, qui.p.id, `ramassée là où on l'avait abandonnée`); }
  }
  if (!f) return;
  const v = m.habitants.find((x) => x.p.id === f.vendeur), a = m.habitants.find((x) => x.p.id === f.acheteur);
  const fin = (texte?: string) => {
    if (f.sorte === 'rachat' && a && !a.fiche.mort) { a.eco.pourTresor = (a.eco.pourTresor ?? 0) + Math.min(f.prix, a.fiche.bourse); a.vie.mission = null; }
    if (v?.vie.mission?.sorte === 'vendPoule') v.vie.mission = null;
    m.poule.affaire = null;
    if (texte) noterPoule(m, texte);
  };
  if (!v || !a || !peutAgir(v, t) || !peutAgir(a, t) || m.economie.pouleChez !== v.p.id || t - f.depuis > 2 * REGLAGES.dureeJournee) { fin(); return; }
  // Qui marche : le vendeur va à l'acheteur (une vente) ; le roi va au vendeur (un rachat).
  const marche = f.sorte === 'vente' ? v : a, cible = f.sorte === 'vente' ? a : v;
  marche.vie.mission = confier(f.sorte === 'vente' ? 'vendPoule' : 'rachetePoule', [cible.x, cible.y], [7, 21], { activite: f.sorte === 'vente' ? `va vendre la poule (à ${cible.p.prenom})` : `va racheter la poule (chez ${cible.p.prenom})`, bulle: '🐔',
    raison: f.sorte === 'vente' ? `Quand ${marche.p.genre === 'F' ? 'elle' : 'il'} est usé${marche.p.genre === 'F' ? 'e' : ''} · Alors ${marche.p.genre === 'F' ? 'elle' : 'il'} va la vendre au plus offrant` : `Quand le roi sait qui tient la poule · Alors il va la racheter lui-même` }, { suit: suivre(cible.p.id) });
  if (Math.hypot(v.x - a.x, v.y - a.y) > 1.5) return;
  // Sur place : le roi paie (au trésor s'il y est, sinon de ce qu'il porte), le marchand de sa bourse ; un rachat n'est accepté que si l'offre est belle, ou le détenteur un peu usé.
  if (f.sorte === 'rachat' && !(f.prix >= prixPoule() * P.offreAcceptee || m.poule.usure >= P.usurePourVendre)) { fin(`${nom(v)} refuse de vendre la poule au roi ${a.p.prenom}`); return; }
  const roi = estRoi(a), paieAuTresor = roi && f.sorte === 'vente' && auTresor(m.societe, a, a.p.royaume);
  const prix = Math.min(f.prix, paieAuTresor ? m.economie.tresors[a.p.royaume] : a.fiche.bourse);
  if (paieAuTresor) m.economie.tresors[a.p.royaume] -= prix; else a.fiche.bourse -= prix;
  v.fiche.bourse += prix;
  m.poule.affaire = null;
  if (a.vie.mission?.sorte === 'rachetePoule') a.vie.mission = null;
  if (v.vie.mission?.sorte === 'vendPoule') v.vie.mission = null;
  donner(m, a.p.id, `${f.sorte === 'vente' ? 'vendue' : 'rachetée'} par ${nom(v)} à ${nom(a)} pour ${prix} œufs d'or`);
  if (f.sorte === 'rachat' && a.fiche.bourse > 0) a.eco.pourTresor = (a.eco.pourTresor ?? 0) + Math.max(0, f.prix - prix);
}

/** À chaque pas : on la voit chez qui la tient (un roi la garde au château ; les autres l'emportent avec eux) ; un garde qui la voit le dit à son roi. */
export function voirLaPoule(m: Monde): void {
  const d = detenteur(m), t = m.horloge.t;
  if (d.joueur || !d.h || estRoi(d.h)) { if (estRoi(d.h)) m.poule.connue[d.h!.p.royaume] = `chez le roi ${d.h!.p.prenom}`; return; }
  const h = d.h;
  for (const g of m.habitants) {
    if (g.p.role !== 'garde' || !peutAgir(g, t) || !ROYAUMES_DE_LA_CARTE.includes(g.p.royaume)) continue;
    if (Math.hypot(g.x - h.x, g.y - h.y) > P.voir) continue;
    if (!m.poule.connue[g.p.royaume]) noterPoule(m, `le garde ${g.p.prenom} (${g.p.royaume}) voit la poule chez ${nom(h)} et le dit à son roi`);
    m.poule.connue[g.p.royaume] = `chez ${nom(h)}, vue le jour ${lireHeure(m.horloge).jour}`;
  }
  if (Math.hypot(m.joueur.x - h.x, m.joueur.y - h.y) < P.voir) {
    const c = m.joueur.carnet;
    const deja = c.savoirs.get('poule')?.lignes[0];
    const ligne = `Tu as vu la poule chez ${nom(h)} (${h.p.role}${h.p.role === 'bandit' ? `, ${h.p.maison.replace('camp_', 'bande du ')}` : `, ${h.p.royaume}`}).`;
    if (deja !== ligne) { c.savoirs.set('poule', { titre: 'la poule', lignes: [ligne], appris: `de tes yeux, jour ${lireHeure(m.horloge).jour}` }); m.evenements.push(`🐔 ${ligne}`); }
  }
}

// ─── Le joueur et la poule ───

/** Voler la poule à qui la tient (dans le dialogue) : un vol (s'il est vu) ; le royaume qui la perd la cherchera. */
export function volerPoule(m: Monde, h: Habitant): string {
  if (m.economie.pouleChez !== h.p.id) return '';
  if (compter(m.joueur.fiche.sac, 'poule') === 0 && !m.joueur.fiche.sac.cases.some((c) => !c)) return 'Plus de place dans ton sac.';
  donner(m, 'joueur', `volée par le naufragé à ${nom(h)}`);
  acte(m.societe.relations, personne(h), { id: 'joueur', traits: m.joueur.fiche.traits }, -60, 'tu lui as volé la poule');
  return 'Tu prends la poule ! Elle pondra pour toi chaque matin… mais on va la chercher.';
}

/** Vendre la poule à un roi (le trésor paie une part de ce qu'il a). */
export function vendrePoule(m: Monde, roi: Habitant): string {
  if (m.economie.pouleChez !== 'joueur') return '';
  const prix = Math.min(prixPoule(), Math.floor(m.economie.tresors[roi.p.royaume] * P.partDuTresor));
  m.economie.tresors[roi.p.royaume] -= prix; m.joueur.fiche.bourse += prix;
  donner(m, roi.p.id, `vendue par le naufragé au roi ${roi.p.prenom} pour ${prix} œufs d'or`);
  return `Tu vends la poule au roi ${roi.p.prenom} : ${prix} œufs d'or.`;
}

/** Rendre la poule au roi qui l'a perdue : un haut fait (décidé : « retrouver la poule »), une récompense, et le roi t'en sait gré. */
export function rendrePoule(m: Monde, roi: Habitant): string {
  if (m.economie.pouleChez !== 'joueur' || m.poule.cherchee !== roi.p.royaume) return '';
  const prix = Math.floor(Math.min(prixPoule(), m.economie.tresors[roi.p.royaume] * P.partDuTresor) * P.recompense);
  m.economie.tresors[roi.p.royaume] -= prix; m.joueur.fiche.bourse += prix;
  donner(m, roi.p.id, `rendue par le naufragé au roi ${roi.p.prenom}`);
  if (!m.joueur.fiche.hautsFaits.includes('a retrouvé la poule')) m.joueur.fiche.hautsFaits.push('a retrouvé la poule');
  acte(m.societe.relations, personne(roi), { id: 'joueur', traits: m.joueur.fiche.traits }, 60, 'tu lui as rendu la poule');
  return `Tu rends la poule au roi ${roi.p.prenom}. Un haut fait ! Il te récompense : ${prix} œufs d'or, et il t'en sait gré.`;
}

function noterPoule(m: Monde, texte: string): void {
  m.poule.journal.push(`jour ${lireHeure(m.horloge).jour} : ${texte}`);
  if (m.poule.journal.length > 200) m.poule.journal.splice(0, m.poule.journal.length - 200);
  noter(m, texte);
}
