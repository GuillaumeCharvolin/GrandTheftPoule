// Ce que le joueur fait : regarder, récolter, acheter et vendre, prendre une place ou une commande sur l'ardoise,
// dormir chez soi, lire les panneaux, fabriquer.
import { estCapitaine, payeParLeTresor, estRoi, estGarde, estBandit, estChef } from './capacites';
import { pluriel, pronom, roleEnMots } from './mots';
import { effetFatigue, plafondDuLit, type Lit } from './fiche';
import { CARTE } from './donnees';
import { acheterA, coffreCommunDe, ouverte, prixAchat, prixVente, RECETTES, RECOLTE, ROYAUMES, ouvrirEtalDuJoueur, tropPres, vendreA, type Boutique } from './economie';
import { livrer, prendreCommandeJoueur, type Commande } from './ardoise';
import { annonces, donnerPlaceAuJoueur, intendantALaLouee, leMoinsBienVu, maisonA, payerALaLouee, perdreSaPlace, personne, placesTenues, portesDuJoueur, prefereNettement, quiChoisit, TAVERNES, type Annonce } from './societe';
import { leJoueur, type Present } from './societe/commun';
import { armeALArmurerie } from './societe/places';
import { placeIci, toutTient } from './marchands';
import { ajouter, changerDeSac, compter, meilleurOutil, OBJETS, place, retirer, type IdObjet, type TailleSac } from './objets';
import { dans, estLaLouee, lireHeure } from './temps';
import { noterJournal, voir, voirZone } from './carnet';
import { acte, type Personne } from './relations';
import { commencerSerrure } from './geste';
import { cibleProche, estBanni, estKo, temoins, volIci } from './loi';
import { coffreDe, prendre as prendreAuDepot, type Depot } from './depots';
import { donner } from './poule';
import { manque as manqueAuChantier, pret as pretChantier, type Chantier } from './chantiers';
import type { Habitant } from './habitants';
import { aUnRoi, caserneDe, endroit, type Endroit } from './lieux';
import { REGLAGES } from './reglages';
import { aPortee } from './vue';
import type { Pt } from './geo';
import { gardeUneReserve } from './reserves';
import { foyer, saBoutique, travailleDans } from './propriete';
import { recolteParHeure } from './production';
import { NOMS_SOL, RECOLTE_DU_SOL, recolteDuSol, Sol, solA, type BatimentPose, type Panneau, type PointDeVue } from './terrain';
import { annoncer, joueurPeutAgir, quand, type Monde } from './monde';
import { celluleDe } from './cachot';
import { dansRect, estUneCaserne, planDeCaserne } from './caserne';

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

export const ouSuisJe = (m: Monde): Endroit => endroit(m.joueur.x, m.joueur.y);


// ─── Ce que le joueur peut faire ───

/** La boutique devant laquelle on se tient (et qui est ouverte : quelqu'un la tient). */
export function boutiqueProche(m: Monde): Boutique | null {
  let best: Boutique | null = null, d = REGLAGES.porteeAction + 0.3;
  for (const b of m.economie.boutiques) {
    const dd = Math.hypot(b.point[0] - m.joueur.x, b.point[1] - m.joueur.y);
    // Un banni ne commerce plus dans le royaume (décidé).
    // (L'armurerie de la caserne est au capitaine : on n'y commerce pas, décidé après les tests de la V2.)
    if (dd < d && ouverte(b) && !b.armurerie && !estBanni(m, b.royaume) && aPortee(m, b.point, d)) { d = dd; best = b; }
  }
  return best;
}

/** Une boutique fermée devant laquelle on se tient (personne au comptoir) : son enseigne dit quand elle ouvre. */
export function boutiqueFermeeProche(m: Monde): Boutique | null {
  let best: Boutique | null = null, d = REGLAGES.porteeAction + 0.3;
  for (const b of m.economie.boutiques) {
    const dd = Math.hypot(b.point[0] - m.joueur.x, b.point[1] - m.joueur.y);
    if (dd < d && !ouverte(b) && !b.armurerie && !b.etalDuJoueur && aPortee(m, b.point, d)) { d = dd; best = b; }
  }
  return best;
}
/** Les heures d'une boutique (à peu près : celui qui tient le comptoir y est de 8 h au soir ; la taverne, jusqu'à la nuit). */
export const heuresDe = (b: Boutique): string => (/taverne|auberge/.test(b.id) ? 'de 8 h à 23 h' : `de 8 h à ${REGLAGES.journee.finBoutique} h`);

/** À sa place (un champ, une coupe, un bateau…) : on y travaille avec son outil. */
export const aSaPlace = (m: Monde): boolean => !!m.joueur.place && Math.hypot(m.joueur.place.point[0] - m.joueur.x, m.joueur.place.point[1] - m.joueur.y) < REGLAGES.vie.porteePlace;

/** Ce qu'on peut récolter ici (décidé après les tests de la V1 : partout où quelqu'un récolte, on peut récolter aussi, à la main,
 *  lentement ; à sa place, avec son outil). */
export function recolteIci(m: Monde): IdObjet | null {
  const j = m.joueur;
  if (aSaPlace(m)) return RECOLTE[j.place!.place.role]?.[0] ?? null;
  const s = recolteDuSol(m.terrain, j.x, j.y);
  if (s) return s;
  // Ailleurs : là où travaille un récoltant (une prairie à moutons, une barque, une coupe…).
  for (const h of m.habitants) {
    const id = RECOLTE[h.p.role]?.[0];
    if (!id || h.fiche.mort || h.p.role === 'journalier' || !h.travail || h.travail.facon !== 'lieu') continue;
    if (aPortee(m, h.travail.points[0], REGLAGES.economie.recolteAutour)) return id;
  }
  return null;
}

// ─── Les chantiers (n'importe qui peut y travailler, payé à l'heure sur place) ───
/** Le chantier tout près. */
export function chantierIci(m: Monde): Chantier | null {
  return m.societe.chantiers.liste.find((c) => Math.hypot(c.point[0] - m.joueur.x, c.point[1] - m.joueur.y) < 1.2) ?? null;
}
/** Ce qu'on lit en arrivant sur un chantier. */
export function texteChantier(c: Chantier): string {
  if (!pretChantier(c)) return `le chantier (${c.nom}) attend ses matières : ${manqueAuChantier(c).map(([k, n]) => `${n} ${OBJETS[k].nom}`).join(', ')} (vends-les-lui avec une commande de l'ardoise)`;
  return `E (tenir) : travailler au chantier (${c.nom}) — ${REGLAGES.chantiers.paieHeure} œufs d'or l'heure, payés sur place ; il reste ~${Math.ceil(c.heures)} h`;
}
const SACS: Partial<Record<IdObjet, TailleSac>> = { besace: 'besace', sac: 'sac', sac_marchand: 'sac_marchand' };

/** Acheter à une boutique (un sac acheté se met tout de suite sur le dos). */
export function acheterJoueur(m: Monde, b: Boutique, id: IdObjet, n = 1): number {
  const k = acheterA(m.economie, b, m.joueur.fiche.sac, m.joueur.fiche, id, n);
  if (k && SACS[id]) { retirer(m.joueur.fiche.sac, id, 1); changerDeSac(m.joueur.fiche.sac, SACS[id]!); }
  if (k) actesDesTenanciers(m, b, REGLAGES.relations.commercer, 'tu lui achètes');
  return k;
}

export function vendreJoueur(m: Monde, b: Boutique, id: IdObjet, n = 1): number {
  const k = vendreA(m.economie, b, m.joueur.fiche.sac, m.joueur.fiche, id, n);
  if (k) actesDesTenanciers(m, b, REGLAGES.relations.commercer, 'tu lui vends');
  return k;
}

/** Un acte du joueur envers ceux qui tiennent une boutique (ils s'en souviennent). */
function actesDesTenanciers(m: Monde, b: Boutique, delta: number, pourquoi: string, sorte: 'commercer' | 'livrer' = 'commercer'): void {
  for (const h of b.tenanciers) if (!h.fiche.mort) acte(m.societe.relations, personne(h), moi(m), delta, pourquoi, sorte);
}

/** Le joueur, tel que les relations le voient (comme un habitant : `personne`). */
export const moi = (m: Monde): Personne => leJoueur(m.joueur);
/** Le joueur là où il est, et s'il peut parler (ni endormi, ni assommé ; un prisonnier parle, décidé 22/12). */
export const joueurPresent = (m: Monde): Present => ({ ...moi(m), x: m.joueur.x, y: m.joueur.y, parle: !m.joueur.fiche.mort && m.joueur.fiche.koJusqua === null && !m.joueur.dort });

export const prixPourAcheter = (m: Monde, b: Boutique, id: IdObjet) => prixVente(m.economie, b, id);

export const prixPourVendre = (m: Monde, b: Boutique, id: IdObjet) => prixAchat(m.economie, b, id);

export const nomObjet = (id: IdObjet) => OBJETS[id];

// ─── La taverne, l'ardoise, la louée ───

/** Dans ce bâtiment, ou devant sa porte (pas derrière son mur). */
const dansOuDevant = (m: Monde, b: BatimentPose): boolean => dansBat(b, m.joueur.x, m.joueur.y) || aPortee(m, b.porte, 0.5);

/** La taverne où l'on est (dedans, ou devant la porte) : son royaume. */
export function taverneIci(m: Monde): string | null {
  for (const [royaume, ref] of Object.entries(TAVERNES)) {
    const b = m.terrain.batiments.find((x) => x.ref === ref);
    if (!b) continue;
    if (dansOuDevant(m, b)) return royaume;
  }
  return null;
}

/** L'ardoise d'une taverne : les commandes du royaume, et les annonces (les places libres, celles où l'on peut se proposer, les maisons). */
export function lireArdoise(m: Monde, royaume: string): { commandes: Commande[]; annonces: Annonce[] } {
  const jour = lireHeure(m.horloge).jour, a = annonces(m.societe, royaume, jour);
  return { commandes: m.societe.ardoise.commandes.filter((c) => c.royaume === royaume), annonces: [...a.filter((x) => x.sorte === 'place'), ...placesTenues(m.societe, m.habitants, royaume, jour), ...a.filter((x) => x.sorte === 'maison')] };
}

/** Les métiers que le joueur peut prendre en v0.6 : ceux qui récoltent (il travaille en tenant E à sa place). */
/** Les places que le joueur peut prendre : celles qui récoltent, celles d'une boutique (il y est un collègue des PNJ : le tavernier compris),
 *  le marchand (son étal), la garde. (L'audit, déc. 2026 : le marchand et le tavernier étaient « pas encore pour toi », alors que l'étal
 *  du joueur et le travail en boutique existaient.) L'intendant (24/12) tient la caisse de la louée
 *  et lève l'impôt. */
const METIERS_DU_JOUEUR = ['fermier', 'bûcheron', 'carrier', 'mineur', 'berger', 'pêcheur', 'meunier', 'herboriste', 'tisserand', 'outilleur', 'armurier', 'tavernier', 'marchand', 'garde'];

/** Une place tenue : celui qui choisit préfère-t-il nettement le joueur ? (Une place libre : oui.) */
export function onMePrefere(m: Monde, a: Annonce): boolean {
  const x = a.tenue ? leMoinsBienVu(m.societe, m.habitants, a.place!.role, a.royaume, lireHeure(m.horloge).jour) : null;
  return !a.tenue || (!!x && prefereNettement(m.societe, m.habitants, x, 'joueur'));
}

/** Pourquoi on ne peut pas prendre quelque chose sur l'ardoise (ou rien si l'on peut). */
/** Une ligne de l'ardoise expliquée (décidé après les tests de déc. 2026 : « pas clair comment ça marche ») : ce que c'est, ce qu'on y
 *  gagne, ce qu'il faut, et pourquoi ce n'est pas possible maintenant. */
export function expliquer(m: Monde, a: Annonce | Commande): { titre: string; gain: string; faut: string; pasMaintenant: string | null } {
  if ('objet' in a) {
    const o = OBJETS[a.objet], ou = RECOLTE_DU_SOL.filter((r) => r.objet === a.objet && r.sauvage).map((r) => NOMS_SOL[r.sol]?.toLowerCase()).filter(Boolean);
    return {
      titre: `${o.icone} ${a.n} ${pluriel(o.nom, a.n)} pour ${a.boutique.nom}`,
      gain: `${oeufs(a.n * a.prixUnite)} à la livraison (${oeufs(a.prixUnite)} pièce)`,
      faut: `${ou.length ? `les récolter à la main (E, ${ou.join(' ou ')})` : 'les trouver'}, puis les lui livrer (E : commercer) avant la fin du jour ${a.echeance}`,
      pasMaintenant: a.preneur === 'joueur' ? null : empechement(m, a),
    };
  }
  if (a.sorte === 'maison') return {
    titre: `🏠 ${a.texte}`, gain: 'un lit à toi (on y dort reposé, gratuit) et un coffre pour tes affaires',
    faut: `${oeufs(a.prix)}, payés à la louée`, pasMaintenant: empechement(m, a),
  };
  const pl = a.place!;
  return {
    titre: `⚒ ${a.texte}`,
    gain: payeParLeTresor(pl) ? `jusqu'à ${oeufs(REGLAGES.economie.paie)} par jour, selon tes heures, à prendre au trésor` : RECOLTE[pl.role]?.length ? `ton lieu de travail : on y récolte mieux qu'à la main (${RECOLTE[pl.role].map((id) => OBJETS[id].nom).join(', ')}), à vendre` : 'un métier, une boutique à tenir',
    faut: [a.prix ? oeufs(a.prix) : 'rien à payer', a.exige].filter(Boolean).join(' · '),
    pasMaintenant: empechement(m, a),
  };
}
const oeufs = (n: number): string => `${n} œuf${n > 1 ? 's' : ''} d'or`;

/** La taverne est-elle ouverte (on y prend une commande sur l'ardoise) ? */
export const ardoiseOuverte = (m: Monde): boolean => dans(REGLAGES.plages.ardoise, lireHeure(m.horloge).heure);

/** `maintenant` : faux pour savoir si c'est possible en soi (à la prochaine louée), sans regarder l'heure. */
export function empechement(m: Monde, a: Annonce | Commande, maintenant = true): string | null {
  // (Une commande se prend tant que la taverne est ouverte ; une place, une maison, à la louée : décidé, 24/12, « le timing est trop serré ».)
  if ('objet' in a) return a.preneur ? 'déjà prise' : maintenant && !ardoiseOuverte(m) ? `la taverne est fermée (de ${REGLAGES.plages.ardoise[0]} h à ${REGLAGES.plages.ardoise[1]} h)` : null;
  if (maintenant && !estLaLouee(m.horloge)) return 'on prend à la louée, de 7 h à 8 h';
  // Le marchand part avec de quoi acheter sa première marchandise (la règle des PNJ).
  const capital = a.sorte === 'place' && a.place?.role === 'marchand' ? REGLAGES.vie.capitalMarchand : 0;
  if (m.joueur.fiche.bourse < a.prix + capital) return `il faut ${a.prix + capital} œufs d'or${capital ? ` (dont ${capital} pour ta première marchandise)` : ''}`;
  if (a.sorte === 'maison' && maisonA(m.societe, 'joueur')) return 'tu as déjà une maison';
  // Une maison, une place se paient à l'intendant, à la louée (rien à distance, décidé 24/12).
  if (maintenant && a.prix > 0 && aUnRoi(a.royaume)) {
    const qui = intendantALaLouee(m.societe, m.habitants, a.royaume, m.horloge.t);
    if (!qui) return "l'intendant n'est pas là pour encaisser (il vient à la louée quand il y a de quoi vendre)";
    if (qui === 'joueur') return "c'est toi qui encaisses : tu ne peux rien te vendre à toi-même";
  }
  if (a.sorte === 'maison') return null;
  // (La règle des PNJ, trouvée par les joueurs automatiques, déc. 2026 : sans épée, un nouveau garde en prend une à l'armurerie de la caserne, s'il y en a.)
  if (a.exige === 'une arme' && compter(m.joueur.fiche.sac, 'arme') === 0 && !armeALArmurerie(m.economie, a.royaume)) return "il faut une arme (une épée : la forge du port ; l'armurerie de la caserne n'en a plus)";
  if (!METIERS_DU_JOUEUR.includes(a.place!.role)) return 'pas une place pour toi';
  // Une place tenue : celui qui choisit doit te préférer nettement (la règle des PNJ : être remplacé).
  if (!onMePrefere(m, a)) {
    const eux = quiChoisit(m.societe, m.habitants, a.place!), n = eux.length > 1, c = eux[0];
    if (!c) return 'personne pour choisir en ce moment';
    return `${eux.map((x) => x.p.prenom).join(' et ')} (${estRoi(c.p) ? 'qui règne ici' : `${roleEnMots(c.p)}${n ? 's' : ''}`}) choisi${n ? 'ssent' : 't'}, et préfère${n ? 'nt' : ''} garder ${a.tenue} : fais-toi apprécier ${n ? "d'eux" : pronom(c.p) === 'elle' ? "d'elle" : 'de lui'}`;
  }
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
    return `Tu prends la commande : ${a.n} ${OBJETS[a.objet].nom} à livrer à ${a.boutique.nom} avant la fin du jour ${a.echeance} (${a.prixUnite} œufs d'or pièce).`;
  }
  if (!payerALaLouee(m.societe, m.habitants, m.economie, m.horloge, a.royaume, a.prix, 'joueur', a.texte)) return "Impossible : l'intendant n'est pas là pour encaisser.";
  if (a.sorte === 'maison') {
    a.maison!.proprietaire = 'joueur';
    return `Tu achètes ${a.maison!.nom} pour ${a.prix} œufs d'or. C'est chez toi : E devant la porte pour y dormir.`;
  }
  // Changer de place (décidé : changer de métier pour mieux, la règle des PNJ) : on quitte l'ancienne, elle s'annonce.
  const avant = m.joueur.place?.nom;
  if (a.tenue) perdreSaPlace(m.societe, m.habitants, m.economie, m.horloge, a.place!, `${a.tenue} perd sa place (${a.place!.role}, ${a.royaume}) : on lui préfère le naufragé`);
  donnerPlaceAuJoueur(m.societe, a.place!);
  const sansEpee = a.exige === 'une arme' && compter(m.joueur.fiche.sac, 'arme') === 0;
  return `${avant ? `Tu quittes ta place (${avant}). ` : ''}${sansEpee ? 'Va prendre ton épée à l’armurerie de la caserne (au fond). ' : ''}Tu prends ${a.texte}${a.prix ? ` pour ${a.prix} œufs d'or` : ''} : ${m.joueur.place?.nom}. ${a.place!.role === 'intendant' ? "Tes heures à l'intendance comptent pour ta part du trésor. Quand il y a de quoi vendre, tiens la caisse à la louée ; tous les cinq jours, le soir, lève l'impôt de porte en porte. L'or, tu le portes au trésor." : estGarde(a.place!) ? 'Tes heures à ton poste comptent pour ta part du trésor.' : a.place!.role === 'marchand' ? 'Va poser ton étal sur la place du marché de ton choix (E, près du puits) : tu y achètes et tu y vends quand tu t’y tiens.' : 'Tiens E sur place pour travailler.'}`;
}

/** Les commandes que le joueur a prises (et qu'il peut livrer à cette boutique). */
export const commandesDuJoueur = (m: Monde, b?: Boutique): Commande[] => m.societe.ardoise.commandes.filter((c) => c.preneur === 'joueur' && (!b || c.boutique === b));

export function livrerJoueur(m: Monde, c: Commande): number {
  const n = livrer(m.societe.ardoise, c, m.joueur.fiche.sac, m.joueur.fiche, lireHeure(m.horloge).jour, 'Le naufragé');
  if (n) actesDesTenanciers(m, c.boutique, REGLAGES.relations.livrer, 'tu as livré sa commande', 'livrer');
  if (n && c.n <= 0) m.joueur.carnet.commandes.push({ quand: quand(m), texte: `réussie : ${OBJETS[c.objet].nom} pour ${c.boutique.nom}` });
  return n;
}

/** Sa maison, si l'on est devant (ou dedans). */
/** Chez soi, si l'on est devant (ou dedans) : son foyer (sa maison, celle de son conjoint, le logement de sa place : `propriete.ts`). */
export function maisonIci(m: Monde): string | null {
  for (const ref of foyer(m)) {
    const b = m.terrain.batiments.find((z) => z.ref === ref);
    if (b && dansOuDevant(m, b)) return m.societe.maisons.find((z) => z.id === ref)?.nom ?? b.nom;
  }
  return null;
}

// ─── Dormir (décidé, 24/12 : on choisit ses heures, à toute heure ; c'est la façon de faire passer le temps) ───
/** Un abri tout proche (une grange, un abri, une paillasse, ou la tente, la cabane, la grotte d'un camp, où dorment les bandits : déc. 2026) : on y dort gratuitement, mieux que par terre. */
export function abriIci(m: Monde): { nom: string } | null {
  const j = m.joueur;
  return m.terrain.decors.find((d) => (['grange', 'abri', 'paillasse'].includes(d.type) || d.dort?.length) && Math.abs(j.x - d.x) <= d.w / 2 + 0.3 && Math.abs(j.y - d.y) <= d.h / 2 + 0.3) ?? null;
}
/** Où l'on peut se coucher là où l'on est : chez soi, un abri, sinon par terre ; à la taverne, un lit payé. */
export interface Couchage { lit: Lit; nom: string; prix: number; royaume?: string }
export function couchageIci(m: Monde): Couchage {
  if (m.joueur.fiche.prisonnier) return { lit: 'terre', nom: 'par terre, dans la cellule', prix: 0 };
  const maison = maisonIci(m), abri = maison ? null : abriIci(m);
  return maison ? { lit: 'maison', nom: maison, prix: 0 } : abri ? { lit: 'abri', nom: `à l'abri (${abri.nom})`, prix: 0 } : { lit: 'terre', nom: 'par terre', prix: 0 };
}
/** Un lit à la taverne (décidé après les tests de la V2 : on paie la taverne pour dormir). */
export const litDeTaverne = (royaume: string): Couchage => ({ lit: 'taverne', nom: 'un lit à la taverne', prix: REGLAGES.vie.prixLit, royaume });
/** Ce que rendront… heures de sommeil ici : le repos au réveil (jamais plus que le plafond du lit), au bout de combien d'heures on n'en gagne
 *  plus, et quand on se réveillera. */
export function prevoirSommeil(m: Monde, c: Couchage, heures: number): { avant: number; apres: number; plafond: number; utiles: number; reveil: number } {
  const f = m.joueur.fiche.fatigue, plafond = plafondDuLit(c.lit), repos = REGLAGES.fatigue.repos;
  return { avant: f, plafond, apres: Math.max(f, Math.min(plafond, f + repos * heures)), utiles: Math.max(0, Math.ceil((plafond - f) / repos)), reveil: m.horloge.t + (heures * REGLAGES.dureeJournee) / 24 };
}
/** Les heures proposées d'abord : de quoi atteindre le plafond du lit ; au cachot, jusqu'à la sortie. */
export function heuresProposees(m: Monde, c: Couchage): number {
  const pr = m.joueur.fiche.prisonnier, n = pr ? Math.ceil(((pr.jusqua - m.horloge.t) * 24) / REGLAGES.dureeJournee) : prevoirSommeil(m, c, 0).utiles;
  return Math.min(REGLAGES.sommeil.heuresMax, Math.max(1, n));
}
/** Se coucher pour… heures : le temps file jusqu'au réveil (ou jusqu'à ce qu'on nous réveille). */
export function dormir(m: Monde, c: Couchage, heures: number): string {
  const j = m.joueur;
  if (m.habitants.some((h) => !h.fiche.mort && h.vie.reaction?.cible === 'joueur')) return 'Pas le moment : on te poursuit !';
  if (c.prix) {
    const tav = m.economie.boutiques.find((b) => b.id === TAVERNES[c.royaume!]);
    if (!tav) return 'Pas de lit ici.';
    if (j.fiche.bourse < c.prix) return `Un lit coûte ${c.prix} œufs d'or : tu n'as pas de quoi (tu peux dormir par terre : N).`;
    j.fiche.bourse -= c.prix; tav.caisse += c.prix;
  }
  j.dort = true; j.fiche.lit = c.lit; j.reveil = prevoirSommeil(m, c, Math.min(heures, REGLAGES.sommeil.heuresMax)).reveil;
  return '';
}
/** Boire une bière (décidé après les tests de la V2) : moins fatigué, un peu nourri. */
export function boire(m: Monde): string {
  const j = m.joueur, F = REGLAGES.fatigue;
  if (!retirer(j.fiche.sac, 'biere', 1)) return "Tu n'as pas de bière.";
  j.fiche.fatigue = Math.min(100, j.fiche.fatigue + F.biere); j.fiche.faim = Math.min(100, j.fiche.faim + (OBJETS.biere.nourrit ?? 0));
  return 'Tu bois une bière : ça requinque.';
}
/** Fatigué : moins bon dans ce qu'on fait (récolter, frapper, marcher). */
export const fatigue = (m: Monde): number => effetFatigue(m.joueur.fiche);

// ─── Travailler (la durée d'un geste et ce qu'il donne : `geste.ts`) ───
/** Ce qu'on peut faire ici en travaillant : récolter, ou travailler au chantier. */
export function travailIci(m: Monde): { sorte: 'recolte'; id: IdObjet } | { sorte: 'chantier'; c: Chantier } | { sorte: 'boutique'; b: Boutique } | null {
  const c = chantierIci(m);
  if (c) return { sorte: 'chantier', c };
  // À son poste dans sa boutique (décidé, l'audit de déc. 2026 : le joueur y est un collègue des PNJ) : on y travaille avec eux.
  const b = saBoutique(m);
  if (b && aSaPlace(m) && aPortee(m, m.joueur.place!.point, REGLAGES.vie.porteePlace)) return { sorte: 'boutique', b };
  const id = recolteIci(m);
  return id ? { sorte: 'recolte', id } : null;
}
/** Le métier dont on a le geste pour cette récolte : sa place si c'est son métier, sinon « à la main » (comme un journalier). */
export const metierPour = (m: Monde, id: IdObjet): string => (m.joueur.place && RECOLTE[m.joueur.place.place.role]?.includes(id) ? m.joueur.place.place.role : 'journalier');
/** Combien d'heures un PNJ mettrait, à la place du joueur, pour en récolter un (la règle commune : `recolteParHeure`). */
export function heuresDeRecolte(m: Monde, id: IdObjet): number {
  const la = aSaPlace(m), outil = la ? meilleurOutil(m.joueur.fiche.sac) : 0;
  return 1 / recolteParHeure(la ? m.joueur.place!.place.role : null, id, outil, m.joueur.fiche.traits, metierPour(m, id), fatigue(m) * m.joueur.fiche.forme);
}
/** À son poste, dans sa boutique : elle est ouverte (à chaque pas ; la présence, comme pour un tenancier). */
export function tenirSaBoutique(m: Monde): void {
  const j = m.joueur, b = j.place && !j.dort && j.fiche.koJusqua === null && !j.fiche.prisonnier && aSaPlace(m) ? saBoutique(m) : null;
  for (const x of m.economie.boutiques) if (x.joueurAuTravail && x !== b) x.joueurAuTravail = false;
  if (b) b.joueurAuTravail = true;
  // Son étal : ouvert quand il s'y tient (la même règle que pour un marchand : on ne commerce qu'avec un stand tenu).
  const e = joueurPeutAgir(m) ? sonEtalIci(m) : null;
  if (e) e.joueurAuTravail = true;
}

// ─── Les repères de son rôle (après les tests de la V2 : « le roi ne sait pas où est son capitaine ») ───
/** Ceux qu'il faut savoir trouver quand on a un rôle : roi → son capitaine, son intendant ; capitaine → le roi ; garde, chevalier → le capitaine, le roi. */
export function reperesDuRole(m: Monde): { qui: string; dir: string; dist: number; x: number; y: number; lieu: boolean }[] {
  const pl = m.joueur.place?.place;
  if (!pl) return [];
  const r = pl.royaume, vivants = m.habitants.filter((h) => !h.fiche.mort && h.p.royaume === r);
  const cap = vivants.find((h) => estCapitaine(h.p)), roi = vivants.find((h) => estRoi(h.p));
  const int = vivants.find((h) => h.p.role === 'intendant');
  // (Accordés : ta capitaine, ton intendante, la reine.)
  const F = (h: typeof cap) => h?.p.genre === 'F';
  const capi = F(cap) ? 'ta capitaine' : 'ton capitaine', inte = F(int) ? 'ton intendante' : 'ton intendant', rr = F(roi) ? 'la reine' : 'le roi';
  const gens: [string, typeof cap][] = estRoi(pl) ? [[capi, cap], [inte, int]]
    : estCapitaine(pl) ? [[rr, roi]]
    : payeParLeTresor(pl) ? [[capi, cap], [rr, roi]]
    : estBandit(pl) ? [['le chef', m.habitants.find((h) => !h.fiche.mort && estChef(h.p) && h.p.maison === pl.camp)]] : [];
  // Les lieux de son service (T34) : son poste ; la caserne pour qui sert le royaume ; le trésor pour le roi.
  const bat = (ref: string | undefined) => (ref ? m.terrain.batiments.find((b) => b.ref === ref) : undefined);
  const lieux: [string, Pt | undefined][] = pl.role !== 'marchand' ? [['ton poste', m.joueur.place!.point]]
    : sonEtal(m) ? [['ton étal', sonEtal(m)!.point]] : ROYAUMES.map((x) => [x === 'hors' ? 'le marché du comptoir' : `le marché (${x})`, m.economie.placesDeMarche[x]]);
  if (payeParLeTresor(pl) && !estRoi(pl)) { const c = bat(caserneDe(r)); lieux.push([estCapitaine(pl) ? "la caserne (l'armurerie)" : 'la caserne', c && [c.x, c.y]]); }
  const commun = coffreCommunDe(m.economie, pl);
  // Son buisson, quand il est en embuscade.
  const e = m.societe.embuscades.find((x) => x.buissons.joueur);
  if (e) lieux.push([`ton buisson (${e.nom})`, e.buissons.joueur]);
  if (commun) lieux.push([commun.camp ? 'le coffre de la bande' : estRoi(pl) ? 'le trésor' : 'le trésor (ta part)', commun.point]);
  // Le soir de l'impôt : les portes où il lui reste à passer (la plus proche se voit aussi à l'écran).
  const portes = portesDuJoueur(m.societe);
  const vers = (qui: string, x: number, y: number, lieu: boolean) => {
    const dx = x - m.joueur.x, dy = y - m.joueur.y, d = Math.hypot(dx, dy);
    const a = (Math.atan2(dy, dx) * 180) / Math.PI;
    const dir = d < 1 ? 'tout près' : ['à l\'est', 'au sud-est', 'au sud', 'au sud-ouest', 'à l\'ouest', 'au nord-ouest', 'au nord', 'au nord-est'][((Math.round(a / 45) % 8) + 8) % 8];
    return { qui, dir, dist: Math.round(d), x, y, lieu };
  };
  return [
    ...gens.filter(([, h]) => !!h).map(([qui, h]) => vers(`${qui} ${h!.p.prenom}`, h!.x, h!.y, false)),
    ...portes.map((e, i) => vers(`l'impôt : ${e.nom}`, e.point[0], e.point[1], i > 0)),
    ...lieux.filter(([, p]) => !!p).map(([qui, p]) => vers(qui, p![0], p![1], true)),
  ];
}

// ─── Les panneaux : la carte du carnet se découvre en les lisant (décidé) ───

export function panneauProche(m: Monde): Panneau | null {
  let best: Panneau | null = null, d = REGLAGES.porteeAction + 0.25;
  for (const p of m.terrain.panneaux) { const dd = Math.hypot(p.x - m.joueur.x, p.y - m.joueur.y); if (dd < d && aPortee(m, [p.x, p.y], d)) { d = dd; best = p; } }
  return best;
}

/** Lire un panneau : le lieu s'inscrit dans le carnet, sur la carte, avec les chemins qui y passent (jamais les camps : ils ne sont sur aucun panneau). */
export function lirePanneau(m: Monde, p: Panneau): string {
  const c = m.joueur.carnet, nouveau = !c.lieux.has(p.cible);
  c.lieux.set(p.cible, { nom: p.nom, appris: `panneau, ${quand(m)}` });
  const b = p.boite;
  // (Sauf les sous-zones cachées : on ne les découvre qu'en y entrant ; déc. 2026.)
  voirZone(c, b.x0, b.y0, b.x1, b.y1, (x, y) => p.dedans(x, y) && !m.terrain.cachees.some((q) => q.cible !== p.cible && q.dedans(x, y)));
  // Les chemins qui y passent, sur toute leur longueur.
  for (const pn of m.terrain.panneaux) if (pn.chemins.some((x) => p.chemins.includes(x))) voir(c, [pn.x, pn.y], 1.5);
  for (const r of CARTE.chemins) if (r.niveau === 'route' && r.nom && p.chemins.includes(r.nom)) {
    for (let i = 0; i + 1 < r.points.length; i++) {
      const [a, z] = [r.points[i], r.points[i + 1]], n = Math.ceil(Math.hypot(z[0] - a[0], z[1] - a[1]) / 0.8);
      for (let k = 0; k <= n; k++) voir(c, [a[0] + ((z[0] - a[0]) * k) / n, a[1] + ((z[1] - a[1]) * k) / n], 1);
    }
  }
  const texte = `${p.nom}${p.chemins.length ? ` — ${p.chemins.join(' ; ')}` : ''}`;
  if (nouveau) annoncer(m, `🗺 Le panneau : ${p.nom} s'inscrit sur ta carte (Tab).`);
  return `🪧 ${texte}${nouveau ? ' (sur ta carte)' : ''}`;
}

// ─── Le joueur dans un rôle ───

/** Les recettes qu'on peut faire (décidé : tout le monde peut tout faire soi-même, lentement ; le spécialiste, à son atelier, plus vite). */
export function recettesDuJoueur(m: Monde): { r: (typeof RECETTES)[number]; heures: number; manque: string | null }[] {
  const j = m.joueur;
  return RECETTES.map((r) => {
    const atelier = j.place?.place.role === r.metier && Math.hypot(j.place.point[0] - j.x, j.place.point[1] - j.y) < REGLAGES.vie.porteePlace + 1;
    const heures = atelier ? REGLAGES.vie.heuresSpecialiste : REGLAGES.vie.heuresSoiMeme;
    const manque = Object.entries(r.entrees).filter(([id, n]) => compter(j.fiche.sac, id as IdObjet) < n!).map(([id, n]) => `${n} ${OBJETS[id as IdObjet].nom}`);
    return { r, heures, manque: manque.length ? `il faut ${manque.join(', ')}` : place(j.fiche.sac, r.sortie) <= 0 ? 'plus de place dans le sac' : null };
  });
}

/** Fabriquer : les matières partent du sac, la barre avance (`geste.ts` ; bouger arrête : on garde ses matières), l'objet arrive à la fin. */
export function fabriquer(m: Monde, i: number): string {
  const x = recettesDuJoueur(m)[i];
  if (!x || x.manque) return x ? `Impossible : ${x.manque}.` : '';
  if (!joueurPeutAgir(m)) return '';
  for (const [id, n] of Object.entries(x.r.entrees)) retirer(m.joueur.fiche.sac, id as IdObjet, n!);
  m.joueur.geste = { sorte: 'fabrique', fait: 0, tenu: false, gain: 0, dit: '', id: x.r.sortie, entrees: { ...x.r.entrees }, heures: x.heures };
  return `Tu fabriques : ${OBJETS[x.r.sortie].nom}${x.heures === REGLAGES.vie.heuresSpecialiste ? ' (à ton atelier)' : ' (lentement : ce n’est pas ton métier)'}.`;
}

/** Ce qu'on peut faire à celui qui est devant soi (le cercle jaune), et qui le verrait (décidé : comme le MVP, avant d'agir). */
export function surLaCible(m: Monde): { h: Habitant; touches: string[]; temoins: Habitant[] } | null {
  const h = cibleProche(m);
  if (!h) return null;
  const ko = estKo(h, m.horloge.t), dort = h.intention?.sorte === 'dort', v = volIci(m);
  const touches: string[] = [];
  if (!ko && !dort) touches.push(`E parler à ${h.p.prenom}`);
  if (v?.possible) touches.push(v.quoi === 'poule' ? 'V voler la poule (vol)' : 'V voler sa bourse (vol)');
  else if (v) touches.push('(de face : pas de vol)');
  touches.push(ko ? 'Espace achever (meurtre)' : 'Espace frapper (agression)');
  // Ceux qui verraient (la victime prise de dos ne voit rien ; les bandits ne disent rien).
  const t = temoins(m, [m.joueur.x, m.joueur.y], new Set([h.p.id])).filter((x) => !estBandit(x.p));
  touches.push(t.length ? `${t.length} témoin${t.length > 1 ? 's' : ''} : ${t.slice(0, 3).map((x) => x.p.prenom).join(', ')}${t.length > 3 ? '…' : ''}` : 'personne ne te voit');
  return { h, touches, temoins: t };
}

// ─── Les maisons fermées (comme le MVP ; après les tests de la V2) ───
const dansBat = (b: BatimentPose, x: number, y: number, marge = 0) => Math.abs(x - b.x) <= b.w / 2 + marge && Math.abs(y - b.y) <= b.h / 2 + marge;
/** Une porte fermée à clé (la maison d'un autre ; et, T35, un lieu qui garde une réserve : une boutique, la caserne, le siège) : la nuit,
 *  ou quand personne de chez lui (qui y vit, qui y travaille) n'est dedans ; sauf si l'on a crocheté sa porte (pour un moment). Restent
 *  ouverts ceux où l'on loge (la taverne, l'auberge : `loi.onYLoge`), et ceux où le joueur vit ou travaille. */
export function porteFermee(m: Monde, b: BatimentPose): boolean {
  if (!b.ref || foyer(m).includes(b.ref) || REGLAGES.loi.onYLoge.includes(b.type)) return false;
  if (b.type !== 'maison' && !gardeUneReserve(m, b)) return false;
  if (travailleDans(m, b)) return false;
  if ((m.joueur.crochetees?.[b.ref] ?? -1) > m.horloge.t) return false;
  const h = lireHeure(m.horloge).heure;
  if (h >= 22 || h < 6) return true;
  const deChezLui = (o: Habitant) => o.p.maison === b.ref || !!o.travail?.points.some((p) => dansBat(b, p[0], p[1]));
  return !m.habitants.some((o) => !o.fiche.mort && deChezLui(o) && dansBat(b, o.x, o.y));
}
/** Pour la marche du joueur : on n'entre pas dans une maison fermée (on peut toujours sortir de celle où l'on est). */
export function interditAuJoueur(m: Monde): (x: number, y: number) => boolean {
  const j = m.joueur;
  // (Après les tests de déc. 2026 : depuis le seuil de la porte, on entrait quand même — le seuil comptait comme « dedans ». Dedans,
  // c'est au-delà de l'épaisseur du mur, pour les deux questions.)
  const DEDANS = -0.06;
  const fermees = m.terrain.batiments.filter((b) => Math.abs(b.x - j.x) < 4 && Math.abs(b.y - j.y) < 4 && !dansBat(b, j.x, j.y, DEDANS) && porteFermee(m, b));
  // La cellule : prisonnier, on y bouge sans en sortir ; libre, on n'y entre pas (dedans, on peut en sortir).
  const pr = j.fiche.prisonnier, dedans = pr && !pr.escorte ? celluleDe(m, pr.chez) : null;
  const barreaux = dedans ? [] : m.terrain.batiments.filter((b) => estUneCaserne(b) && dansBat(b, j.x, j.y, 0.5)).map((b) => planDeCaserne(b).cellule).filter((r) => !dansRect(r, j.x, j.y));
  return (x, y) => (!!dedans && !dansRect(dedans, x, y, -0.05)) || barreaux.some((r) => dansRect(r, x, y, 0.03)) || fermees.some((b) => dansBat(b, x, y, DEDANS));
}
/** Une porte fermée, devant soi. */
export function porteFermeeIci(m: Monde): BatimentPose | null {
  const j = m.joueur;
  return m.terrain.batiments.find((b) => Math.hypot(b.porte[0] - j.x, b.porte[1] - j.y) < 0.45 && !dansBat(b, j.x, j.y, -0.05) && porteFermee(m, b)) ?? null;
}
/** Crocheter une porte (ajout de Claude, pour que le coffre d'une maison vide se vole) : un mini-jeu (`geste.ts`, la serrure). */
export function crocheter(m: Monde, b: BatimentPose): string {
  commencerSerrure(m, b.ref!);
  return "Tu crochètes. Surveille autour de toi !";
}

// ─── Les dépôts : les tombes, son coffre ───
/** Le dépôt devant soi (une tombe, ou le coffre de sa maison). */
export function depotIci(m: Monde): Depot | null {
  const j = m.joueur, ma = maisonA(m.societe, 'joueur');
  // Son coffre : au milieu de sa maison.
  if (ma) {
    const b = m.terrain.batiments.find((x) => x.ref === ma.id);
    if (b && aPortee(m, [b.x, b.y], 0.4)) return coffreDe(m.economie.depots, ma.id, ma.stade, [b.x, b.y], 'joueur');
  }
  // Le coffre d'une autre maison (on y est entré) : au milieu de la maison.
  const b = m.terrain.batiments.find((x) => x.type === 'maison' && x.ref && x.ref !== ma?.id && aPortee(m, [x.x, x.y], 0.4));
  const mb = b && m.societe.maisons.find((x) => x.id === b.ref);
  if (b && mb && !mb.fonction) return coffreDe(m.economie.depots, mb.id, mb.stade, [b.x, b.y], mb.proprietaire);
  let best: Depot | null = null, d = 0.5;
  // (Les coffres des maisons sont au milieu de la maison, plus haut ; les autres — les saisies de la caserne — sont là où ils sont posés.
  // Avant l'audit, déc. 2026 : tous les coffres étaient sautés ici, et celui des saisies ne s'ouvrait jamais.)
  for (const x of m.economie.depots.liste) { if (x.sorte === 'coffre' && x.maison?.startsWith('maison_')) continue; const dd = Math.hypot(x.point[0] - j.x, x.point[1] - j.y); if (dd < d && aPortee(m, x.point, d)) { d = dd; best = x; } }
  return best;
}
/** Ce que E ferait au dépôt qui ne s'ouvre pas comme un contenant (pour l'écran) : un butin à creuser, la poule abandonnée. */
export function texteDepot(d: Depot): string {
  return d.sorte === 'butin' ? 'E : creuser (la terre a été remuée ici : un butin enterré ?)' : `E : ramasser la poule (${d.nom})`;
}
/** E au butin (à qui le trouve) ou à la poule abandonnée (on la ramasse). Les autres dépôts s'ouvrent comme des contenants (`contenants.ts`). */
export function utiliserDepot(m: Monde, d: Depot): string {
  const j = m.joueur;
  if (d.sorte === 'butin') {
    const { oeufs } = prendreAuDepot(m.economie.depots, d, j.fiche.sac, j.fiche, false);
    annoncer(m, `⛏ Tu creuses… un butin enterré : ${oeufs} œufs d'or !`);
    return '';
  }
  if (m.economie.pouleChez !== `depot:${d.n}`) return '';
  if (!j.fiche.sac.cases.some((c) => !c)) return 'Plus de place dans ton sac pour la poule.';
  j.fiche.bourse += d.bourse; const oeufs = d.bourse; d.bourse = 0;
  m.economie.depots.liste.splice(m.economie.depots.liste.indexOf(d), 1);
  donner(m, 'joueur', 'ramassée par le naufragé, là où on l\'avait abandonnée');
  return `Tu ramasses la poule${oeufs ? ` (et ${oeufs} œufs d'or pondus là)` : ''} !`;
}

// ─── Son étal (le joueur marchand) ───
export const sonEtal = (m: Monde): Boutique | undefined => m.economie.boutiques.find((x) => x.etalDuJoueur);
/** La place de marché où le joueur marchand peut poser son étal, là, maintenant (n'importe laquelle : comme les marchands, il choisit). */
export function ouPoserSonEtal(m: Monde): string | null {
  if (m.joueur.place?.place.role !== 'marchand' || sonEtal(m)) return null;
  const r = placeIci(m.economie, m.joueur.x, m.joueur.y);
  return r && !estBanni(m, r) && !tropPres(m.economie, r, [m.joueur.x, m.joueur.y]) ? r : null;
}
export function poserSonEtal(m: Monde): string {
  const r = ouPoserSonEtal(m);
  if (!r) return "Il faut être marchand, sur la place d'un marché, à côté des autres étals.";
  ouvrirEtalDuJoueur(m.economie, m.joueur, r, [m.joueur.x, m.joueur.y]);
  return 'Tu poses ton étal. E : y mettre ce que tu vends. Reste là : on vient t’acheter, et te vendre (avec ta bourse).';
}
/** Le replier : toute la marchandise dans son sac (sinon, on ne le replie pas). */
export function replierSonEtal(m: Monde): string {
  const b = sonEtalIci(m), sac = m.joueur.fiche.sac;
  if (!b) return "Tu n'es pas à ton étal.";
  const lot = (Object.entries(b.stock) as [IdObjet, number][]).filter(([, n]) => n > 0);
  if (!toutTient(sac, lot)) return "Tout ne tient pas dans ton sac : vends-en, ou range-en, avant de replier ton étal.";
  for (const [id, n] of lot) ajouter(sac, id, n);
  m.economie.boutiques.splice(m.economie.boutiques.indexOf(b), 1);
  return 'Tu replies ton étal : tu peux le poser sur une autre place de marché.';
}
export const sonEtalIci = (m: Monde): Boutique | null => { const b = m.economie.boutiques.find((x) => x.etalDuJoueur); return b && aPortee(m, b.point, 0.6) ? b : null; };
/** Entrer dans une sous-zone cachée la révèle sur la carte (déc. 2026 : l'information comme ressource). */
export function decouvrirCachees(m: Monde): void {
  const c = m.joueur.carnet, j = m.joueur;
  for (const q of m.terrain.cachees) {
    if (c.lieux.has(q.cible) || !q.dedans(j.x, j.y)) continue;
    c.lieux.set(q.cible, { nom: q.nom, appris: `découvert, ${quand(m)}` });
    voirZone(c, q.boite.x0, q.boite.y0, q.boite.x1, q.boite.y1, q.dedans);
    annoncer(m, `🗺 Tu découvres ${q.nom} : un lieu qu'aucun panneau n'indique (sur ta carte).`);
  }
}

/** Pourquoi le joueur avance moins vite (après les tests, déc. 2026 : « parfois on est lent, sans savoir pourquoi »). */
export function pourquoiLent(m: Monde): string[] {
  const j = m.joueur, F = REGLAGES.fatigue, r: string[] = [];
  if (j.fiche.faim <= 0) r.push('affamé');
  if (j.fiche.fatigue < F.seuil) r.push('fatigué');
  const s = solA(m.terrain, j.x, j.y);
  const SOLS: Partial<Record<number, string>> = { [Sol.ForetDense]: 'la forêt dense', [Sol.Marais]: 'le marais', [Sol.Fosse]: 'la fosse', [Sol.Sable]: 'le sable' };
  if (SOLS[s]) r.push(SOLS[s]!);
  return r;
}
