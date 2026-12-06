// Le monde : le terrain, le temps, les habitants (v0.4), l'économie (v0.5), le joueur.
import { ILE } from './donnees';
import { construireNavigation, type Navigation } from './chemins';
import { acheterA, creerEconomie, manger, ouverte, prixAchat, prixVente, RECETTES, RECOLTE, vendreA, vieEconomique, type Boutique, type Economie } from './economie';
import { livrer, prendreCommandeJoueur, type Commande } from './ardoise';
import type { Pt } from './geo';
import { annonces, maisonA, TAVERNES, type Annonce, type Place } from './societe';
import { compter, meilleurOutil } from './objets';
import { estLaLouee, lireHeure } from './temps';
import { effetTrait, facteurTravail, nomTrait, pratiquer } from './traits';
import { apprendreLien, noterJournal, nouveauCarnet, voir, voirZone, type Carnet } from './carnet';
import { acte } from './relations';
import { personne } from './societe';
import { texteHeure } from './temps';
import { creerHabitants, creerPlaceur, faireVivre, type Habitant } from './habitants';
import { brancher, creerSociete, vieSociale, type Societe } from './societe';
import { avancerLoi, combatsDuJoueur, estBanni, oublierFautes } from './loi';
import { arrestations, avancerEmbuscades, deciderEmbuscades, misere, retours } from './bandes';
import { convoitises, nouvellePoule, userPoule, voirLaPoule, type EtatPoule } from './poule';
import { succession } from './cour';
import { ajouter, changerDeSac, OBJETS, nouveauSac, place, retirer, type IdObjet, type Sac, type TailleSac } from './objets';
import { endroit, type Endroit } from './lieux';
import { marcher, placeLibre, type Corps } from './marcher';
import { REGLAGES } from './reglages';
import { construireTerrain, Sol, solA, type Panneau, type PointDeVue, type Terrain } from './terrain';
import { nouvelleHorloge, type Horloge } from './temps';

/** Le naufragé arrive sur la plage d'arrivée, au sud des plaines (décidé). */
export const DEPART = { x: 81.4, y: 83 };

export interface Monde {
  terrain: Terrain;
  navigation: Navigation;
  habitants: Habitant[];
  economie: Economie;
  /** Les maisons, les places, les familles (v0.6). */
  societe: Societe;
  horloge: Horloge;
  joueur: Corps & {
    enHaut: PointDeVue | null; sac: Sac; bourse: number; faim: number;
    /** Une récolte à la main en cours (on tient E) : sa progression, de 0 à 1. */
    recolte: { id: IdObjet; progres: number } | null;
    /** Sa place (v0.6 : un champ, une coupe, un bateau…) et l'endroit où l'on y travaille. */
    place: { place: Place; point: Pt; nom: string } | null;
    /** Il dort (dans sa maison) : le temps file jusqu'au matin. */
    dort: boolean;
    /** Il fabrique quelque chose : le temps file jusqu'à… (v0.8). */
    occupeJusqua: number | null;
    /** Les heures passées à son poste aujourd'hui (le garde est payé s'il y est allé, décidé : ce qui se fait avec les mains demande sa présence). */
    aSonPoste: number; joursAbsent: number;
    /** Ses traits (v0.7 : il en gagne en jouant ; au départ, aucun : « on verra plus tard », décidé) et sa pratique. */
    traits: string[]; pratique: Record<string, number>;
    /** Son carnet (v0.7) : ce qu'il a vu et appris, avec où et quand. */
    carnet: Carnet;
    /** Le combat (v0.9) : ses points de vie ; assommé jusqu'à… ; son dernier coup ; ceux qui l'ont attaqué (se défendre n'est pas un crime). */
    pv: number; pvMax: number; koJusqua: number | null; dernierCoup: number; agresseurs: Set<string>;
    /** La loi (v0.9) : ses étoiles par royaume (1 vol, 2 agression, 3 banni), le jour de sa dernière faute ; s'il a refusé de se rendre. */
    etoiles: Record<string, number>; fauteLe: Record<string, number>; enFuite: Record<string, boolean>;
    /** Ses hauts faits (V1 : retrouver la poule, vaincre un chef de bande…) ; son conjoint. */
    hautsFaits: string[]; conjoint: string | null;
  };
  /** La poule (V1) : son usure, ce que les royaumes savent d'elle, qui la cherche. */
  poule: EtatPoule;
  /** Un garde le somme de se rendre (v0.9) ; des bandits lui barrent la route (v0.9). */
  sommation: { garde: string; royaume: string } | null;
  embuscade: { n: number; peage: number } | null;
  /** La dernière heure où la loi et les bandes ont fait leurs choses du jour. */
  heureLoi: number;
  /** Le prologue est en cours (V1) : l'île vit sans le joueur. */
  enPrologue: boolean;
  /** Ce qui arrive au joueur et qu'il faut lui dire (le HUD les affiche, puis vide la liste). */
  evenements: string[];
  /** La dernière interaction entre PNJ déjà vue (pour ne pas la compter deux fois). */
  vuJusqua: number;
  /** Le dernier jour où l'on a parlé à chacun (parler rapproche, une fois par jour). */
  parleLe: Map<string, number>;
  /** Le mode triche : la vitesse du temps, et traverser les murs. */
  triche: { actif: boolean; vitesseTemps: number; fantome: boolean; course: number };
}

export function creerMonde(): Monde {
  const terrain = construireTerrain();
  const p = placeLibre(terrain, DEPART.x, DEPART.y);
  const navigation = construireNavigation(terrain);
  const placeur = creerPlaceur(terrain, navigation);
  const habitants = creerHabitants(terrain, navigation, placeur);
  const economie = creerEconomie(terrain, habitants), societe = creerSociete(habitants, placeur, [DEPART.x, DEPART.y]);
  brancher(societe, economie);
  const m: Monde = {
    terrain, navigation, habitants, economie, societe, horloge: nouvelleHorloge(),
    // Le naufragé : rien dans les poches, pas un œuf (décidé : on débarque sans rien).
    joueur: { ...p, enHaut: null, sac: nouveauSac('poches'), bourse: 0, faim: 80, recolte: null, place: null, dort: false, occupeJusqua: null, aSonPoste: 0, joursAbsent: 0, traits: [], pratique: {}, carnet: nouveauCarnet(), pv: REGLAGES.loi.pv, pvMax: REGLAGES.loi.pv, koJusqua: null, dernierCoup: 0, agresseurs: new Set(), etoiles: {}, fauteLe: {}, enFuite: {}, hautsFaits: [], conjoint: null },
    poule: nouvellePoule(),
    sommation: null, embuscade: null, heureLoi: -1, enPrologue: false,
    triche: { actif: false, vitesseTemps: 1, fantome: false, course: 1 },
    evenements: [], vuJusqua: 0, parleLe: new Map(),
  };
  // La société voit le joueur (sa bourse, pour l'impôt de sa maison).
  societe.joueur = m.joueur;
  return m;
}

/** Fait avancer le monde de dt secondes réelles, avec la direction voulue par le joueur. */
export function avancer(m: Monde, dt: number, dx: number, dy: number): void {
  // Le temps passe, et les habitants vivent par petits pas (même quand le temps est accéléré).
  // Dormir chez soi : le temps file jusqu'au matin (6 h), puis on se réveille.
  const vitesse = m.joueur.dort || m.joueur.occupeJusqua !== null || m.joueur.koJusqua !== null ? REGLAGES.vie.vitesseSommeil : m.triche.vitesseTemps;
  for (let reste = dt * vitesse; reste > 0; reste -= 1) {
    const pas = Math.min(1, reste);
    unPas(m, pas);
    // Assommé : le temps file jusqu'à ce qu'il revienne à lui (v0.9).
    if (m.joueur.koJusqua !== null && m.horloge.t >= m.joueur.koJusqua) { m.joueur.koJusqua = null; m.joueur.pv = Math.ceil(m.joueur.pvMax / 2); break; }
    if (m.joueur.dort) { const h = lireHeure(m.horloge).heure; if (h >= 6 && h < 7) { m.joueur.dort = false; break; } }
    if (m.joueur.occupeJusqua !== null && m.horloge.t >= m.joueur.occupeJusqua) { m.joueur.occupeJusqua = null; break; }
    sonPoste(m, pas);
  }
  // Ce qu'on voit s'inscrit sur la carte du carnet ; ce qu'on voit entre les gens aussi (v0.7).
  voir(m.joueur.carnet, [m.joueur.x, m.joueur.y], portee(m, 0).rayon);
  for (const x of m.societe.interactions) {
    if (x.n <= m.vuJusqua || Math.hypot(x.ou[0] - m.joueur.x, x.ou[1] - m.joueur.y) > REGLAGES.relations.voirDeLoin) continue;
    m.vuJusqua = x.n;
    apprendreLien(m.joueur.carnet, x.a, x.b, x.sorte === 'boivent' ? 'amis' : 'ennemis', `vus ${x.sorte === 'boivent' ? 'boire ensemble' : 'se disputer'}, ${quand(m)}`);
  }
  for (const t of m.societe.evenementsJoueur.splice(0)) annoncer(m, t);
  for (const r of m.societe.ardoise.ratesDuJoueur.splice(0)) { m.joueur.carnet.commandes.push({ quand: quand(m), texte: r }); annoncer(m, `Commande ${r}.`); }
  if (m.joueur.dort || m.joueur.occupeJusqua !== null || m.joueur.koJusqua !== null) return;
  if (dx || dy) {
    if (m.joueur.enHaut) m.joueur.enHaut = null; // on redescend en bougeant
    m.joueur.recolte = null; // on s'arrête de récolter en bougeant
    // Affamé, on avance moins vite.
    const faible = m.joueur.faim <= 0 ? REGLAGES.economie.lenteurAffame : 1;
    marcher(m.terrain, m.joueur, dx, dy, dt, (m.triche.actif ? m.triche.course : 1) * faible, m.triche.actif && m.triche.fantome);
  }
}

/** Un pas de vie de l'île (une seconde de jeu au plus) : les habitants, l'économie, la société, la loi et les bandes (v0.9). */
export function unPas(m: Monde, pas: number): void {
  m.horloge.t += pas;
  faireVivre(m.habitants, m.navigation, m.horloge, pas, m.economie);
  vieEconomique(m.economie, m.habitants, m.horloge, pas);
  vieSociale(m.societe, m.habitants, m.economie, m.horloge, m.enPrologue ? undefined : { id: 'joueur', traits: m.joueur.traits, x: m.joueur.x, y: m.joueur.y });
  // La loi et l'ombre (v0.9).
  avancerLoi(m); avancerEmbuscades(m); arrestations(m);
  if (!m.enPrologue) { combatsDuJoueur(m); voirLaPoule(m); }
  if (m.economie.ponteJoueur) { m.joueur.bourse += m.economie.ponteJoueur; m.evenements.push(`🐔 La poule a pondu : +${m.economie.ponteJoueur} œufs.`); m.economie.ponteJoueur = 0; }
  const heureAbs = Math.floor(m.horloge.t / (REGLAGES.dureeJournee / 24));
  if (heureAbs !== m.heureLoi) {
    m.heureLoi = heureAbs;
    const h24 = heureAbs % 24;
    if (h24 === 0) oublierFautes(m);
    if (h24 === 6) { for (const h of m.habitants) if (!h.eco.mort && h.vie.koJusqua === null) h.vie.pv = h.vie.pvMax; } // dormir soigne (décidé)
    if (h24 === 5) for (const pl of m.societe.places) if (pl.role === 'noblesse' && pl.grade === 'roi' && !pl.titulaire) succession(m, pl, pl.ancien ?? null);
    if (h24 === 7) userPoule(m);
    if (h24 === 10) convoitises(m);
    if (h24 === 8) deciderEmbuscades(m);
    if (h24 === 9) retours(m);
    if (h24 === 21) misere(m);
  }
  if (m.enPrologue) return;
  // Le joueur a faim, comme tout le monde ; dormir le soigne.
  m.joueur.faim = Math.max(0, m.joueur.faim - (REGLAGES.economie.faimParJour * pas) / REGLAGES.dureeJournee);
  if (m.joueur.dort) m.joueur.pv = m.joueur.pvMax;
}

/** Le prologue (V1, décidé) : l'île vit sans le joueur pendant… jours (« une à deux années ») ; quand le naufragé arrive, à 7 h,
 *  tout est là où la simulation l'a laissé. `chaqueJour` permet d'afficher l'avancée. */
export function prologue(m: Monde, jours: number = REGLAGES.prologue.jours, chaqueJour?: (j: number) => void): void {
  m.enPrologue = true;
  const D = REGLAGES.dureeJournee, fin = (Math.floor(m.horloge.t / D) + jours) * D + (REGLAGES.heureDepart / 24) * D;
  while (m.horloge.t < fin) { unPas(m, 1); if (chaqueJour && Math.floor(m.horloge.t) % D === 0) chaqueJour(Math.floor(m.horloge.t / D)); }
  m.enPrologue = false;
}

/** Le point de vue le plus proche, s'il est à portée de main. */
export function pointDeVueProche(m: Monde): PointDeVue | null {
  let best: PointDeVue | null = null, d = REGLAGES.porteeAction + 0.35;
  for (const p of m.terrain.pointsDeVue) {
    const dd = Math.hypot(p.x - m.joueur.x, p.y - m.joueur.y);
    if (dd < d) { d = dd; best = p; }
  }
  return best;
}

/** Monter sur un point de vue (ou en redescendre). */
export function monterOuDescendre(m: Monde): void {
  if (m.joueur.enHaut) { m.joueur.enHaut = null; return; }
  m.joueur.enHaut = pointDeVueProche(m);
}

/** La portée de vue du joueur : réduite (nuit, forêt noire), normale, grande (point de vue). */
export function portee(m: Monde, nuit: number): { rayon: number; noirceur: number; sorte: 'reduite' | 'normale' | 'grande' } {
  const P = REGLAGES.portee;
  if (m.joueur.enHaut) return { rayon: P.grande, noirceur: nuit * 0.8, sorte: 'grande' };
  const foret = solA(m.terrain, m.joueur.x, m.joueur.y) === Sol.ForetDense;
  const noirceur = Math.max(nuit, foret ? REGLAGES.foretNoire.noirceur : 0);
  return { rayon: noirceur > 0.3 ? P.reduite : P.normale, noirceur, sorte: noirceur > 0.3 ? 'reduite' : 'normale' };
}

export const ouSuisJe = (m: Monde): Endroit => endroit(m.joueur.x, m.joueur.y);

/** Le joueur mange le meilleur repas de son sac. */
export const mangerJoueur = (m: Monde) => manger(m.joueur);

// ─── Ce que le joueur peut faire (v0.5) ───

/** La boutique devant laquelle on se tient (et qui est ouverte : quelqu'un la tient). */
export function boutiqueProche(m: Monde): Boutique | null {
  let best: Boutique | null = null, d = REGLAGES.porteeAction + 0.3;
  for (const b of m.economie.boutiques) {
    const dd = Math.hypot(b.point[0] - m.joueur.x, b.point[1] - m.joueur.y);
    // Un banni ne commerce plus dans le royaume (décidé).
    if (dd < d && ouverte(b) && !estBanni(m, b.royaume)) { d = dd; best = b; }
  }
  return best;
}

/** Ce qu'on peut récolter à la main ici (décidé : le journalier récolte à la main ; les forêts n'appartiennent à personne). */
export function recolteIci(m: Monde): IdObjet | null {
  // À sa place (un champ, une coupe, un bateau…) : ce que le métier récolte.
  const pl = m.joueur.place;
  if (pl && Math.hypot(pl.point[0] - m.joueur.x, pl.point[1] - m.joueur.y) < REGLAGES.vie.porteePlace) return RECOLTE[pl.place.role]?.[0] ?? null;
  const s = solA(m.terrain, m.joueur.x, m.joueur.y);
  if (s === Sol.Foret) return 'buche';
  if (s === Sol.ForetDense || s === Sol.ForetColline) return 'herbes';
  return null;
}

/** Récolter à la main, tant qu'on tient E : une bûche ou des herbes de temps en temps (au rythme d'un journalier). */
export function recolterJoueur(m: Monde, dt: number): IdObjet | null {
  const j = m.joueur, id = recolteIci(m);
  if (!id || (j.recolte && j.recolte.id !== id)) { j.recolte = null; return null; }
  j.recolte ??= { id, progres: 0 };
  // Avec un outil dans le sac, on récolte comme un ouvrier (palier 1) ; sinon, à la main (décidé).
  const E = REGLAGES.economie, parHeure = (E.recolte[id] ?? 1) * E.palier[meilleurOutil(j.sac)];
  const role = m.joueur.place && RECOLTE[m.joueur.place.place.role]?.includes(id) ? m.joueur.place.place.role : 'journalier';
  const heures = (dt * m.triche.vitesseTemps) / (REGLAGES.dureeJournee / 24);
  j.recolte.progres += heures * parHeure * facteurTravail(j.traits, role);
  // La pratique : à force de travailler à sa place, on y devient habile (v0.7).
  const gagne = pratiquer(j.traits, j.pratique, role, heures);
  if (gagne) annoncer(m, `Tu deviens ${nomTrait(gagne)} : ${effetTrait(gagne)}.`);
  if (j.recolte.progres >= 1) {
    j.recolte.progres -= 1;
    return ajouter(j.sac, id, 1) ? id : null;
  }
  return null;
}

const SACS: Partial<Record<IdObjet, TailleSac>> = { besace: 'besace', sac: 'sac', sac_marchand: 'sac_marchand' };

/** Acheter à une boutique (un sac acheté se met tout de suite sur le dos). */
export function acheterJoueur(m: Monde, b: Boutique, id: IdObjet, n = 1): number {
  const k = acheterA(m.economie, b, m.joueur.sac, m.joueur, id, n);
  if (k && SACS[id]) { retirer(m.joueur.sac, id, 1); changerDeSac(m.joueur.sac, SACS[id]!); }
  if (k) actesDesTenanciers(m, b, REGLAGES.relations.commercer, 'tu lui achètes');
  return k;
}
export function vendreJoueur(m: Monde, b: Boutique, id: IdObjet, n = 1): number {
  const k = vendreA(m.economie, b, m.joueur.sac, m.joueur, id, n);
  if (k) actesDesTenanciers(m, b, REGLAGES.relations.commercer, 'tu lui vends');
  return k;
}
/** Un acte du joueur envers ceux qui tiennent une boutique (ils s'en souviennent). */
function actesDesTenanciers(m: Monde, b: Boutique, delta: number, pourquoi: string): void {
  for (const h of b.tenanciers) if (!h.eco.mort) acte(m.societe.relations, personne(h), moi(m), delta, pourquoi);
}
/** Le joueur, tel que les autres le jugent. */
export const moi = (m: Monde) => ({ id: 'joueur', traits: m.joueur.traits, role: m.joueur.place?.place.role ?? 'journalier' });
/** « jour 4, 7 h » : quand on a appris quelque chose. */
export const quand = (m: Monde): string => texteHeure(m.horloge).replace('Jour', 'jour').replace(/ h \d+$/, ' h');
/** Quelque chose arrive au joueur : on le lui dit, et ça s'écrit dans le journal du carnet. */
export function annoncer(m: Monde, texte: string): void {
  m.evenements.push(texte);
  noterJournal(m.joueur.carnet, quand(m), texte);
}
export const prixPourAcheter = (m: Monde, b: Boutique, id: IdObjet) => prixVente(m.economie, b, id);
export const prixPourVendre = (m: Monde, b: Boutique, id: IdObjet) => prixAchat(m.economie, b, id);
export const nomObjet = (id: IdObjet) => OBJETS[id];

// ─── La taverne, l'ardoise, la louée (v0.6) ───

/** La taverne où l'on est (dedans, ou devant la porte) : son royaume. */
export function taverneIci(m: Monde): string | null {
  for (const [royaume, ref] of Object.entries(TAVERNES)) {
    const b = m.terrain.batiments.find((x) => x.ref === ref);
    if (!b) continue;
    const { x, y } = m.joueur;
    if ((Math.abs(x - b.x) <= b.w / 2 + 0.1 && Math.abs(y - b.y) <= b.h / 2 + 0.1) || Math.hypot(x - b.porte[0], y - b.porte[1]) < 0.5) return royaume;
  }
  return null;
}

/** L'ardoise d'une taverne : les commandes du royaume, et les annonces (places, maisons). */
export function lireArdoise(m: Monde, royaume: string): { commandes: Commande[]; annonces: Annonce[] } {
  return { commandes: m.societe.ardoise.commandes.filter((c) => c.royaume === royaume), annonces: annonces(m.societe, royaume, lireHeure(m.horloge).jour) };
}

/** Les métiers que le joueur peut prendre en v0.6 : ceux qui récoltent (il travaille en tenant E à sa place). */
export const METIERS_DU_JOUEUR = ['fermier', 'bûcheron', 'carrier', 'mineur', 'berger', 'pêcheur', 'meunier', 'herboriste', 'tisserand', 'outilleur', 'armurier', 'garde'];

/** Pourquoi on ne peut pas prendre quelque chose sur l'ardoise (ou rien si l'on peut). */
export function empechement(m: Monde, a: Annonce | Commande): string | null {
  if (!estLaLouee(m.horloge)) return 'on prend à la louée, de 7 h à 8 h';
  if ('objet' in a) return a.preneur ? 'déjà prise' : null;
  if (a.condition) return `il faut ${a.condition}`;
  if (m.joueur.bourse < a.prix) return `il faut ${a.prix} œufs`;
  if (a.sorte === 'maison') return maisonA(m.societe, 'joueur') ? 'tu as déjà une maison' : null;
  if (a.exige === 'une arme' && compter(m.joueur.sac, 'arme') === 0) return 'il faut une arme (une épée : la forge du port)';
  if (!METIERS_DU_JOUEUR.includes(a.place!.role)) return 'pas encore pour toi (bientôt)';
  if (m.joueur.place) return 'tu as déjà une place';
  return null;
}

/** Prendre une commande, une place ou une maison sur l'ardoise (à la louée). Rend un message. */
export function prendreSurArdoise(m: Monde, a: Annonce | Commande): string {
  const texte = prendre(m, a);
  if (!texte.startsWith('Impossible')) noterJournal(m.joueur.carnet, quand(m), texte);
  return texte;
}
function prendre(m: Monde, a: Annonce | Commande): string {
  const non = empechement(m, a);
  if (non) return `Impossible : ${non}.`;
  if ('objet' in a) {
    prendreCommandeJoueur(m.societe.ardoise, a);
    return `Tu prends la commande : ${a.n} ${OBJETS[a.objet].nom} à livrer à ${a.boutique.nom} avant la fin du jour ${a.echeance} (${a.prixUnite} œufs pièce).`;
  }
  m.joueur.bourse -= a.prix; m.economie.tresors[a.royaume] += a.prix;
  if (a.sorte === 'maison') {
    a.maison!.proprietaire = 'joueur';
    return `Tu achètes ${a.maison!.nom} pour ${a.prix} œufs. C'est chez toi : E devant la porte pour y dormir.`;
  }
  const pl = a.place!;
  pl.titulaire = 'joueur';
  const tr = m.societe.placeur.travail({ id: 'joueur', prenom: 'toi', nom: '', genre: 'H', age: 20, royaume: pl.royaume as 'plaines', lieu: '', role: pl.role, grade: pl.grade, maison: '', travail: pl.travail, richesse: 'pauvre', oeufs: 0, outil: 0 }, [m.joueur.x, m.joueur.y]);
  m.joueur.place = { place: pl, point: tr?.points[0] ?? [m.joueur.x, m.joueur.y], nom: tr?.nom ?? pl.travail ?? pl.role };
  return `Tu prends ${a.texte}${a.prix ? ` pour ${a.prix} œufs` : ''} : ${m.joueur.place.nom}. Tiens E sur place pour travailler.`;
}

/** Les commandes que le joueur a prises (et qu'il peut livrer à cette boutique). */
export const commandesDuJoueur = (m: Monde, b?: Boutique): Commande[] => m.societe.ardoise.commandes.filter((c) => c.preneur === 'joueur' && (!b || c.boutique === b));

export function livrerJoueur(m: Monde, c: Commande): number {
  const n = livrer(m.societe.ardoise, c, m.joueur.sac, m.joueur, lireHeure(m.horloge).jour, 'Le naufragé');
  if (n) actesDesTenanciers(m, c.boutique, REGLAGES.relations.livrer, 'tu as livré sa commande');
  if (n && c.n <= 0) m.joueur.carnet.commandes.push({ quand: quand(m), texte: `réussie : ${OBJETS[c.objet].nom} pour ${c.boutique.nom}` });
  return n;
}

/** Sa maison, si l'on est devant (ou dedans). */
export function maisonIci(m: Monde): string | null {
  const ma = maisonA(m.societe, 'joueur');
  if (!ma) return null;
  const b = m.terrain.batiments.find((x) => x.ref === ma.id);
  if (!b) return null;
  const { x, y } = m.joueur;
  return (Math.abs(x - b.x) <= b.w / 2 + 0.1 && Math.abs(y - b.y) <= b.h / 2 + 0.1) || Math.hypot(x - b.porte[0], y - b.porte[1]) < 0.5 ? ma.nom : null;
}

/** Dormir chez soi jusqu'au matin (on se repose : la vie se soigne en dormant, décidé). */
export function dormir(m: Monde): string {
  const h = lireHeure(m.horloge).heure;
  if (h >= 6 && h < REGLAGES.vie.heureCoucher) return `Trop tôt pour dormir (à partir de ${REGLAGES.vie.heureCoucher} h).`;
  m.joueur.dort = true;
  return 'Tu dors…';
}

// ─── Les panneaux (v0.7) : la carte du carnet se découvre en les lisant (décidé) ───

export function panneauProche(m: Monde): Panneau | null {
  let best: Panneau | null = null, d = REGLAGES.porteeAction + 0.25;
  for (const p of m.terrain.panneaux) { const dd = Math.hypot(p.x - m.joueur.x, p.y - m.joueur.y); if (dd < d) { d = dd; best = p; } }
  return best;
}

/** Lire un panneau : le lieu s'inscrit dans le carnet, sur la carte, avec les chemins qui y passent (jamais les camps : ils ne sont sur aucun panneau). */
export function lirePanneau(m: Monde, p: Panneau): string {
  const c = m.joueur.carnet, nouveau = !c.lieux.has(p.cible);
  c.lieux.set(p.cible, { nom: p.nom, appris: `panneau, ${quand(m)}` });
  const b = p.boite;
  voirZone(c, b.x0, b.y0, b.x1, b.y1, p.dedans);
  // Les chemins qui y passent, sur toute leur longueur.
  for (const pn of m.terrain.panneaux) if (pn.chemins.some((x) => p.chemins.includes(x))) voir(c, [pn.x, pn.y], 1.5);
  for (const r of ILE.routes) if (p.chemins.includes(r.nom)) {
    for (let i = 0; i + 1 < r.points.length; i++) {
      const [a, z] = [r.points[i], r.points[i + 1]], n = Math.ceil(Math.hypot(z[0] - a[0], z[1] - a[1]) / 0.8);
      for (let k = 0; k <= n; k++) voir(c, [a[0] + ((z[0] - a[0]) * k) / n, a[1] + ((z[1] - a[1]) * k) / n], 1);
    }
  }
  const texte = `${p.nom}${p.chemins.length ? ` — ${p.chemins.map((x) => `chemin ${ILE.routes.find((r) => r.nom === x)?.numero ?? ''} : ${x}`).join(' ; ')}` : ''}`;
  if (nouveau) noterJournal(c, quand(m), `Tu lis le panneau : ${p.nom} (inscrit sur ta carte).`);
  return `🪧 ${texte}${nouveau ? ' (sur ta carte)' : ''}`;
}

// ─── Le joueur dans un rôle (v0.8) ───

/** Le garde est payé chaque matin s'il est allé à son poste la veille ; absent plusieurs jours, le capitaine donne sa place à un autre (décidé). */
function sonPoste(m: Monde, pas: number): void {
  const j = m.joueur, pl = j.place;
  // La noblesse (V1) : payée chaque matin (elle siège à la cour quand elle le veut).
  if (pl && pl.place.role === 'noblesse') { const { heure } = lireHeure(m.horloge), avant = lireHeure({ t: m.horloge.t - pas }).heure; if (avant < 7 && heure >= 7) { const r = pl.place.royaume, k = Math.min(REGLAGES.economie.paie * (pl.place.grade === 'roi' ? 3 : 1), m.economie.tresors[r]); m.economie.tresors[r] -= k; j.bourse += k; } return; }
  if (!pl || pl.place.role !== 'garde') return;
  const { heure } = lireHeure(m.horloge), avant = lireHeure({ t: m.horloge.t - pas }).heure;
  if (heure >= 8 && heure < REGLAGES.journee.finTravail && Math.hypot(pl.point[0] - j.x, pl.point[1] - j.y) < REGLAGES.vie.porteePlace) j.aSonPoste += pas / (REGLAGES.dureeJournee / 24);
  if (avant < 7 && heure >= 7) {
    const r = pl.place.royaume;
    if (j.aSonPoste >= 1) {
      const k = Math.min(REGLAGES.economie.paie, m.economie.tresors[r]); m.economie.tresors[r] -= k; j.bourse += k; j.joursAbsent = 0;
      annoncer(m, `L'intendant te paie : ${k} œufs (tu étais à ton poste hier).`);
    } else if (++j.joursAbsent >= REGLAGES.vie.joursAbsentMax) {
      pl.place.titulaire = null; pl.place.libreDepuis = lireHeure(m.horloge).jour; j.place = null; j.joursAbsent = 0;
      annoncer(m, `Le capitaine a donné ta place à un autre : tu n'étais pas à ton poste.`);
    } else annoncer(m, `Pas de paie : tu n'étais pas à ton poste hier.`);
    j.aSonPoste = 0;
  }
}

/** Les recettes qu'on peut faire (décidé : tout le monde peut tout faire soi-même, lentement ; le spécialiste, à son atelier, plus vite). */
export function recettesDuJoueur(m: Monde): { r: (typeof RECETTES)[number]; heures: number; manque: string | null }[] {
  const j = m.joueur;
  return RECETTES.map((r) => {
    const atelier = j.place?.place.role === r.metier && Math.hypot(j.place.point[0] - j.x, j.place.point[1] - j.y) < REGLAGES.vie.porteePlace + 1;
    const heures = atelier ? REGLAGES.vie.heuresSpecialiste : REGLAGES.vie.heuresSoiMeme;
    const manque = Object.entries(r.entrees).filter(([id, n]) => compter(j.sac, id as IdObjet) < n!).map(([id, n]) => `${n} ${OBJETS[id as IdObjet].nom}`);
    return { r, heures, manque: manque.length ? `il faut ${manque.join(', ')}` : place(j.sac, r.sortie) <= 0 ? 'plus de place dans le sac' : null };
  });
}

/** Fabriquer : les matières partent du sac, le temps passe (on ne peut rien faire d'autre), l'objet arrive. */
export function fabriquer(m: Monde, i: number): string {
  const x = recettesDuJoueur(m)[i];
  if (!x || x.manque) return x ? `Impossible : ${x.manque}.` : '';
  for (const [id, n] of Object.entries(x.r.entrees)) retirer(m.joueur.sac, id as IdObjet, n!);
  ajouter(m.joueur.sac, x.r.sortie, 1);
  m.joueur.occupeJusqua = m.horloge.t + (x.heures * REGLAGES.dureeJournee) / 24;
  const texte = `Tu fabriques : ${OBJETS[x.r.sortie].nom} (${x.heures} h${x.heures === REGLAGES.vie.heuresSpecialiste ? ', à ton atelier' : ', lentement : ce n’est pas ton métier'}).`;
  noterJournal(m.joueur.carnet, quand(m), texte);
  return texte;
}
