// Ce que le joueur fait : regarder, récolter, acheter et vendre, prendre une place ou une commande sur l'ardoise,
// dormir chez soi, lire les panneaux, fabriquer.
import { estCapitaine, payeParLeTresor, estRoi } from './capacites';
import { pluriel } from './mots';
import { effetFatigue, plafondDuLit, type Lit } from './fiche';
import { CARTE } from './donnees';
import { acheterA, ouverte, partDe, prixAchat, prixVente, RECETTES, RECOLTE, vendreA, type Boutique } from './economie';
import { livrer, prendreCommandeJoueur, type Commande } from './ardoise';
import { annonces, donnerPlaceAuJoueur, maisonA, personne, TAVERNES, type Annonce } from './societe';
import { leJoueur, type Present } from './societe/commun';
import { armeALArmurerie } from './societe/places';
import { ajouter, changerDeSac, compter, meilleurOutil, OBJETS, place, retirer, type IdObjet, type TailleSac } from './objets';
import { estLaLouee, lireHeure } from './temps';
import { effetTrait, nomTrait, pratiquer } from './traits';
import { noterJournal, voir, voirZone } from './carnet';
import { acte, type Personne } from './relations';
import { cibleProche, crime, estBanni, estKo, temoins, volIci } from './loi';
import { coffreDe, prendre as prendreAuDepot, type Depot } from './depots';
import { donner } from './poule';
import { manque as manqueAuChantier, pret as pretChantier, travaillerUneHeure, type Chantier } from './chantiers';
import type { Habitant } from './habitants';
import { caserneDe, endroit, type Endroit } from './lieux';
import { REGLAGES } from './reglages';
import type { Pt } from './geo';
import { gardeUneReserve, reserves } from './reserves';
import { foyer, saBoutique, travailleDans } from './propriete';
import { recolteParHeure } from './production';
import { NOMS_SOL, RECOLTE_DU_SOL, recolteDuSol, Sol, solA, type BatimentPose, type Panneau, type PointDeVue } from './terrain';
import { annoncer, quand, type Monde } from './monde';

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
    if (dd < d && ouverte(b) && !b.armurerie && !estBanni(m, b.royaume)) { d = dd; best = b; }
  }
  return best;
}

/** Une boutique fermée devant laquelle on se tient (personne au comptoir) : son enseigne dit quand elle ouvre. */
export function boutiqueFermeeProche(m: Monde): Boutique | null {
  let best: Boutique | null = null, d = REGLAGES.porteeAction + 0.3;
  for (const b of m.economie.boutiques) {
    const dd = Math.hypot(b.point[0] - m.joueur.x, b.point[1] - m.joueur.y);
    if (dd < d && !ouverte(b) && !b.armurerie && !b.etalDuJoueur) { d = dd; best = b; }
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
    if (Math.hypot(h.travail.points[0][0] - j.x, h.travail.points[0][1] - j.y) < REGLAGES.economie.recolteAutour) return id;
  }
  return null;
}

/** Récolter à la main, tant qu'on tient E : une bûche ou des herbes de temps en temps (au rythme d'un journalier). */
export function recolterJoueur(m: Monde, dt: number): IdObjet | null {
  const j = m.joueur, id = recolteIci(m);
  if (!id || (j.recolte && j.recolte.id !== id)) { j.recolte = null; return null; }
  j.recolte ??= { id, progres: j.entame?.[id] ?? 0 };
  // À sa place, avec le meilleur outil du sac ; ailleurs, à la main (lentement, décidé) : la règle commune.
  const role = metierPour(m, id), heures = (dt * m.triche.vitesseTemps) / (REGLAGES.dureeJournee / 24);
  j.recolte.progres += heures * recolteDuJoueurParHeure(m, id);
  // La pratique : à force de travailler à sa place, on y devient habile.
  const gagne = pratiquer(j.fiche.traits, j.fiche.pratique, role, heures);
  if (gagne) annoncer(m, `Tu deviens ${nomTrait(gagne)} : ${effetTrait(gagne)}.`);
  (j.entame ??= {})[id] = j.recolte.progres % 1;
  if (j.recolte.progres >= 1) {
    j.recolte.progres -= 1;
    return ajouter(j.fiche.sac, id, 1) ? id : null;
  }
  return null;
}

// ─── Les chantiers (n'importe qui peut y travailler, payé à l'heure sur place) ───
/** Le chantier tout près. */
export function chantierIci(m: Monde): Chantier | null {
  return m.societe.chantiers.liste.find((c) => Math.hypot(c.point[0] - m.joueur.x, c.point[1] - m.joueur.y) < 1.2) ?? null;
}
/** Ce qu'on lit en arrivant sur un chantier. */
export function texteChantier(m: Monde, c: Chantier): string {
  if (m.joueur.auChantier?.id === c.id) return `🔨 tu travailles au chantier (${c.nom})… ${Math.floor(m.joueur.auChantier.progres * 100)} % de l'heure · il reste ~${Math.max(0, Math.ceil(c.heures))} h de travail`;
  if (!pretChantier(c)) return `le chantier (${c.nom}) attend ses matières : ${manqueAuChantier(c).map(([k, n]) => `${n} ${OBJETS[k].nom}`).join(', ')} (vends-les-lui avec une commande de l'ardoise)`;
  return `E : travailler au chantier (${c.nom}) — ${REGLAGES.chantiers.paieHeure} œufs d'or l'heure, payés sur place ; il reste ~${Math.ceil(c.heures)} h`;
}
/** Travailler au chantier, tant qu'on tient E : chaque heure faite est payée par la caisse (plus vite avec un bon outil). Rend un message à chaque heure. */
export function travaillerAuChantier(m: Monde, dt: number): string | null {
  const j = m.joueur, c = chantierIci(m);
  if (!c) { j.auChantier = null; return null; }
  if (j.auChantier?.id !== c.id) j.auChantier = { id: c.id, progres: 0 };
  j.auChantier.progres += (dt * m.triche.vitesseTemps) / (REGLAGES.dureeJournee / 24);
  if (j.auChantier.progres < 1) return null;
  j.auChantier.progres -= 1;
  const refus = travaillerUneHeure(c, j.fiche.traits, meilleurOutil(j.fiche.sac), j.fiche);
  if (refus) { j.auChantier = null; return refus; }
  return `+${REGLAGES.chantiers.paieHeure} 🥚 une heure au chantier (il reste ~${Math.max(0, Math.ceil(c.heures))} h)`;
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
/** Les places que le joueur peut prendre : celles qui récoltent, celles d'une boutique (il y est un collègue des PNJ : le tavernier compris),
 *  le marchand (son étal), la garde. (L'audit, déc. 2026 : le marchand et le tavernier étaient « pas encore pour toi », alors que l'étal
 *  du joueur et le travail en boutique existaient.) L'intendant, lui, lève l'impôt : pas encore jouable. */
const METIERS_DU_JOUEUR = ['fermier', 'bûcheron', 'carrier', 'mineur', 'berger', 'pêcheur', 'meunier', 'herboriste', 'tisserand', 'outilleur', 'armurier', 'tavernier', 'marchand', 'garde'];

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
    gain: payeParLeTresor(pl) ? `une paie chaque jour (${oeufs(REGLAGES.economie.paie)}), portée par le capitaine` : RECOLTE[pl.role]?.length ? `ton lieu de travail : on y récolte mieux qu'à la main (${RECOLTE[pl.role].map((id) => OBJETS[id].nom).join(', ')}), à vendre` : 'un métier, une boutique à tenir',
    faut: [a.prix ? oeufs(a.prix) : 'rien à payer', a.exige, a.condition].filter(Boolean).join(' · '),
    pasMaintenant: empechement(m, a),
  };
}
const oeufs = (n: number): string => `${n} œuf${n > 1 ? 's' : ''} d'or`;

/** `maintenant` : faux pour savoir si c'est possible en soi (à la prochaine louée), sans regarder l'heure. */
export function empechement(m: Monde, a: Annonce | Commande, maintenant = true): string | null {
  if (maintenant && !estLaLouee(m.horloge)) return 'on prend à la louée, de 7 h à 8 h';
  if ('objet' in a) return a.preneur ? 'déjà prise' : null;
  if (a.condition) return `il faut ${a.condition}`;
  // Le marchand part avec de quoi acheter sa première marchandise (la règle des PNJ).
  const capital = a.sorte === 'place' && a.place?.role === 'marchand' ? REGLAGES.vie.capitalMarchand : 0;
  if (m.joueur.fiche.bourse < a.prix + capital) return `il faut ${a.prix + capital} œufs d'or${capital ? ` (dont ${capital} pour ta première marchandise)` : ''}`;
  if (a.sorte === 'maison') return maisonA(m.societe, 'joueur') ? 'tu as déjà une maison' : null;
  // (La règle des PNJ, trouvée par les joueurs automatiques, déc. 2026 : sans épée, une recrue en prend une à l'armurerie de la caserne, s'il y en a.)
  if (a.exige === 'une arme' && compter(m.joueur.fiche.sac, 'arme') === 0 && !armeALArmurerie(m.economie, a.royaume)) return "il faut une arme (une épée : la forge du port ; l'armurerie de la caserne n'en a plus)";
  if (!METIERS_DU_JOUEUR.includes(a.place!.role)) return a.place!.role === 'intendant' ? "l'intendance (lever l'impôt) n'est pas encore jouable" : 'pas une place pour toi';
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
  m.joueur.fiche.bourse -= a.prix; m.economie.tresors[a.royaume] += a.prix;
  if (a.sorte === 'maison') {
    a.maison!.proprietaire = 'joueur';
    return `Tu achètes ${a.maison!.nom} pour ${a.prix} œufs d'or. C'est chez toi : E devant la porte pour y dormir.`;
  }
  // Changer de place (décidé : changer de métier pour mieux, la règle des PNJ) : on quitte l'ancienne, elle s'annonce.
  const avant = m.joueur.place?.nom;
  donnerPlaceAuJoueur(m.societe, a.place!);
  const sansEpee = a.exige === 'une arme' && compter(m.joueur.fiche.sac, 'arme') === 0;
  return `${avant ? `Tu quittes ta place (${avant}). ` : ''}${sansEpee ? 'Va prendre ton épée à l’armurerie de la caserne (au fond). ' : ''}Tu prends ${a.texte}${a.prix ? ` pour ${a.prix} œufs d'or` : ''} : ${m.joueur.place?.nom}. Tiens E sur place pour travailler.`;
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
  const { x, y } = m.joueur;
  for (const ref of foyer(m)) {
    const b = m.terrain.batiments.find((z) => z.ref === ref);
    if (b && ((Math.abs(x - b.x) <= b.w / 2 + 0.1 && Math.abs(y - b.y) <= b.h / 2 + 0.1) || Math.hypot(x - b.porte[0], y - b.porte[1]) < 0.5)) return m.societe.maisons.find((z) => z.id === ref)?.nom ?? b.nom;
  }
  return null;
}

/** Dormir à toute heure (après les tests, déc. 2026 : « on ne devrait pas avoir à attendre la nuit ») : on dort jusqu'à être reposé
 *  autant que ce lit le permet (un lit : tout ; un abri : beaucoup ; par terre : à moitié), à toute heure (décidé, 22/12) : très vite, puis
 *  on somnole (bouger, et l'on se lève). */
const pasSommeil = (m: Monde, lit: Lit | null): string | null =>
  m.joueur.fiche.fatigue >= plafondDuLit(lit) - 1 ? "Tu n'as pas sommeil (ici, tu ne te reposerais pas plus)." : null;
export function dormir(m: Monde): string {
  const non = pasSommeil(m, 'maison'); if (non) return non;
  m.joueur.dort = true; m.joueur.fiche.lit = 'maison';
  return 'Tu dors chez toi…';
}
/** Un lit à la taverne pour la nuit (décidé après les tests de la V2 : on paie la taverne pour dormir) : payé sur place, à la taverne. */
export function dormirALaTaverne(m: Monde, royaume: string): string {
  const prix = REGLAGES.vie.prixLit;
  const non = pasSommeil(m, 'taverne'); if (non) return non;
  const tav = m.economie.boutiques.find((b) => b.id === TAVERNES[royaume]);
  if (!tav) return "Pas de lit ici.";
  if (m.joueur.fiche.bourse < prix) return `Un lit coûte ${prix} œufs d'or : tu n'as pas de quoi (tu peux dormir par terre : N).`;
  m.joueur.fiche.bourse -= prix; tav.caisse += prix;
  m.joueur.dort = true; m.joueur.fiche.lit = 'taverne';
  return `Tu prends un lit à la taverne (${prix} œufs d'or) : tu dors…`;
}
/** Un abri tout proche (une grange, un abri, une paillasse : déc. 2026) : on y dort gratuitement, mieux que par terre. */
export function abriIci(m: Monde): { nom: string } | null {
  const j = m.joueur;
  return m.terrain.decors.find((d) => ['grange', 'abri', 'paillasse'].includes(d.type) && Math.abs(j.x - d.x) <= d.w / 2 + 0.3 && Math.abs(j.y - d.y) <= d.h / 2 + 0.3) ?? null;
}
/** Dormir là où l'on est : par terre, on se repose mal ; à l'abri, mieux. */
export function dormirParTerre(m: Monde): string {
  const abri = abriIci(m);
  const non = pasSommeil(m, abri ? 'abri' : 'terre'); if (non) return non;
  m.joueur.dort = true; m.joueur.fiche.lit = abri ? 'abri' : 'terre';
  return abri ? `Tu dors à l'abri (${abri.nom}) : gratuit, et mieux que par terre.` : 'Tu dors par terre… (on se repose mal)';
}
/** Boire une bière (décidé après les tests de la V2) : moins fatigué, un peu nourri ; trop, et l'on est ivre. */
export function boire(m: Monde): string {
  const j = m.joueur, F = REGLAGES.fatigue;
  if (!retirer(j.fiche.sac, 'biere', 1)) return "Tu n'as pas de bière.";
  j.fiche.fatigue = Math.min(100, j.fiche.fatigue + F.biere); j.fiche.faim = Math.min(100, j.fiche.faim + (OBJETS.biere.nourrit ?? 0)); j.ivresse += 1;
  return j.ivresse >= F.ivre ? 'Tu bois une bière… tu es ivre : tu vois flou, tu titubes.' : 'Tu bois une bière : ça requinque.';
}
/** Fatigué : moins bon dans ce qu'on fait (récolter, frapper, marcher). */
export const fatigue = (m: Monde): number => effetFatigue(m.joueur.fiche);

// ─── Travailler (décidé après les tests de la V2 : une seule règle pour récolter et fabriquer : le temps file) ───
/** Ce qu'on peut faire ici en travaillant : récolter, ou travailler au chantier. */
export function travailIci(m: Monde): { sorte: 'recolte'; id: IdObjet } | { sorte: 'chantier'; c: Chantier } | { sorte: 'boutique'; b: Boutique } | null {
  const c = chantierIci(m);
  if (c) return { sorte: 'chantier', c };
  // À son poste dans sa boutique (décidé, l'audit de déc. 2026 : le joueur y est un collègue des PNJ) : on y travaille avec eux.
  const b = saBoutique(m);
  if (b && aSaPlace(m)) return { sorte: 'boutique', b };
  const id = recolteIci(m);
  return id ? { sorte: 'recolte', id } : null;
}
/** Commencer à travailler jusqu'à une heure (le temps file ; on voit ce qu'on a gagné à la fin). */
export function commencerTravail(m: Monde, jusqua: number): string {
  const j = m.joueur, w = travailIci(m);
  if (!w) return '';
  const D = REGLAGES.dureeJournee, { jour } = lireHeure(m.horloge);
  const fin = (jour - 1) * D + (jusqua / 24) * D;
  if (fin <= m.horloge.t) return 'Il est déjà plus tard que ça.';
  j.occupeJusqua = fin; j.attend = false;
  if (w.sorte === 'boutique') {
    j.travail = { sorte: 'boutique', boutique: w.b.id, progres: 0, gain: 0 };
    w.b.joueurAuTravail = { traits: j.fiche.traits, role: j.place!.place.role };
    j.occupation = `⚒ tu travailles à ${w.b.nom} jusqu'à ${jusqua} h…`;
    return `Tu te mets au travail à ${w.b.nom}, jusqu'à ${jusqua} h : tes heures comptent comme celles de tes collègues.`;
  }
  j.travail = w.sorte === 'chantier' ? { sorte: 'chantier', chantier: w.c.id, progres: 0, gain: 0 } : { sorte: 'recolte', id: w.id, progres: j.entame?.[w.id] ?? 0, gain: 0 };
  j.occupation = w.sorte === 'chantier' ? `🔨 tu travailles au chantier (${w.c.nom}) jusqu'à ${jusqua} h…` : `⛏ tu récoltes (${OBJETS[w.id].nom}) jusqu'à ${jusqua} h…`;
  return w.sorte === 'chantier' ? `Tu te mets au travail sur le chantier, jusqu'à ${jusqua} h.` : `Tu te mets à récolter (${OBJETS[w.id].nom}), jusqu'à ${jusqua} h.`;
}
/** À chaque pas du travail : la récolte avance (rendement × outil × traits × fatigue), ou les heures de chantier (payées). */
export function avancerTravail(m: Monde, pas: number): void {
  const j = m.joueur, tr = j.travail!, heures = pas / (REGLAGES.dureeJournee / 24);
  const arreter = (pourquoi: string) => { tr.arret = pourquoi; j.occupeJusqua = m.horloge.t; };
  if (tr.sorte === 'recolte') {
    const id = tr.id!, role = metierPour(m, id);
    tr.progres += heures * recolteDuJoueurParHeure(m, id);
    const gagne = pratiquer(j.fiche.traits, j.fiche.pratique, role, heures);
    if (gagne) annoncer(m, `Tu deviens ${nomTrait(gagne)} : ${effetTrait(gagne)}.`);
    while (tr.progres >= 1) { tr.progres -= 1; if (!ajouter(j.fiche.sac, id, 1)) { arreter('ton sac est plein'); break; } tr.gain++; }
    (j.entame ??= {})[id] = tr.progres % 1;
  } else if (tr.sorte === 'boutique') {
    // (L'économie compte ses heures, chaque heure, tant qu'il y est : `joueurAuTravail` ; il se paie en s'arrêtant.)
    const b = m.economie.boutiques.find((x) => x.id === tr.boutique);
    if (!b || saBoutique(m) !== b) { arreter('tu n\'y travailles plus'); return; }
    b.joueurAuTravail = { traits: j.fiche.traits, role: j.place!.place.role };
    tr.progres += heures;
  } else {
    const c = m.societe.chantiers.liste.find((x) => x.id === tr.chantier);
    if (!c) { arreter('le chantier est fini'); return; }
    tr.progres += heures * fatigue(m);
    while (tr.progres >= 1) { tr.progres -= 1; const refus = travaillerUneHeure(c, j.fiche.traits, meilleurOutil(j.fiche.sac), j.fiche); if (refus) { arreter(refus); break; } tr.gain += REGLAGES.chantiers.paieHeure; }
  }
}
/** Le métier dont on a le geste pour cette récolte : sa place si c'est son métier, sinon « à la main » (comme un journalier). */
const metierPour = (m: Monde, id: IdObjet): string => (m.joueur.place && RECOLTE[m.joueur.place.place.role]?.includes(id) ? m.joueur.place.place.role : 'journalier');
/** Ce que le joueur récolte par heure ici (la règle commune : `recolteParHeure`). */
function recolteDuJoueurParHeure(m: Monde, id: IdObjet): number {
  const place = aSaPlace(m);
  return recolteParHeure(place ? m.joueur.place!.place.role : null, id, place ? meilleurOutil(m.joueur.fiche.sac) : 0, m.joueur.fiche.traits, metierPour(m, id), fatigue(m) * m.joueur.fiche.forme);
}
/** Ce qu'on gagnera en travaillant d'ici à… heures (après les tests, déc. 2026 : on travaillait une heure pour rien) : des récoltes
 *  (ce qui tient dans le sac), ou les œufs du chantier (s'il est prêt et que sa caisse paie). */
export function estimerTravail(m: Monde, jusqua: number): { n: number; quoi: string } | null {
  const w = travailIci(m);
  if (!w) return null;
  const heures = Math.max(0, jusqua - lireHeure(m.horloge).heure);
  if (w.sorte === 'boutique') return { n: Math.floor(heures), quoi: 'heures, payées par la caisse comme celles de tes collègues' };
  if (w.sorte === 'chantier') {
    const n = pretChantier(w.c) ? Math.min(Math.floor(heures * fatigue(m)), Math.floor(w.c.boutique.caisse / REGLAGES.chantiers.paieHeure)) * REGLAGES.chantiers.paieHeure : 0;
    return { n, quoi: "œufs d'or" };
  }
  const n = Math.min(Math.floor((m.joueur.entame?.[w.id] ?? 0) + heures * recolteDuJoueurParHeure(m, w.id)), place(m.joueur.fiche.sac, w.id));
  return { n, quoi: OBJETS[w.id].nom };
}

/** Fin du travail : ce qu'on a gagné. */
export function finirTravail(m: Monde): string {
  const tr = m.joueur.travail;
  m.joueur.travail = null;
  if (!tr) return '';
  if (tr.sorte === 'boutique') {
    // Il se paie sa part, selon ses heures (la règle de ses collègues : la boutique garde de quoi racheter).
    const b = m.economie.boutiques.find((x) => x.id === tr.boutique);
    if (!b) return 'Tu t\'arrêtes de travailler.';
    b.joueurAuTravail = null;
    const h = b.heures?.joueur ?? 0, k = partDe(b, 'joueur');
    if (b.heures) b.heures.joueur = 0;
    b.caisse -= k; m.joueur.fiche.bourse += k;
    return `Tu t'arrêtes de travailler à ${b.nom} : ${h} heure${h > 1 ? 's' : ''}, ta part de la caisse : +${k} 🥚${k ? '' : ' (la caisse est vide : il faut vendre)'}${tr.arret ? ` (${tr.arret})` : ''}.`;
  }
  const bilan = tr.sorte === 'recolte' ? `+${tr.gain} ${OBJETS[tr.id!].icone} ${OBJETS[tr.id!].nom}` : `+${tr.gain} 🥚 au chantier`;
  return `Tu t'arrêtes de travailler : ${bilan}${tr.arret ? ` (${tr.arret})` : ''}.`;
}

// ─── Les repères de son rôle (après les tests de la V2 : « le roi ne sait pas où est son capitaine ») ───
/** Ceux qu'il faut savoir trouver quand on a un rôle : roi → son capitaine, son intendant ; capitaine → le roi ; garde, chevalier → le capitaine, le roi. */
export function reperesDuRole(m: Monde): { qui: string; dir: string; dist: number; x: number; y: number; lieu: boolean }[] {
  const pl = m.joueur.place?.place;
  if (!pl) return [];
  const r = pl.royaume, vivants = m.habitants.filter((h) => !h.fiche.mort && h.p.royaume === r);
  const cap = vivants.find((h) => estCapitaine(h.p)), roi = vivants.find((h) => estRoi(h.p));
  const int = vivants.find((h) => h.p.role === 'intendant' && h.p.grade === 'intendant') ?? vivants.find((h) => h.p.role === 'intendant');
  // (Accordés : ta capitaine, ton intendante, la reine.)
  const F = (h: typeof cap) => h?.p.genre === 'F';
  const capi = F(cap) ? 'ta capitaine' : 'ton capitaine', inte = F(int) ? 'ton intendante' : 'ton intendant', rr = F(roi) ? 'la reine' : 'le roi';
  const gens: [string, typeof cap][] = estRoi(pl) ? [[capi, cap], [inte, int]]
    : estCapitaine(pl) ? [[rr, roi]]
    : payeParLeTresor(pl) ? [[capi, cap], [rr, roi]] : [];
  // Les lieux de son service (T34) : son poste ; la caserne pour qui sert le royaume ; le trésor pour le roi.
  const bat = (ref: string | undefined) => (ref ? m.terrain.batiments.find((b) => b.ref === ref) : undefined);
  const lieux: [string, Pt | undefined][] = [['ton poste', m.joueur.place!.point]];
  if (payeParLeTresor(pl) && !estRoi(pl)) { const c = bat(caserneDe(r)); lieux.push([estCapitaine(pl) ? "la caserne (l'armurerie)" : 'la caserne', c && [c.x, c.y]]); }
  if (estRoi(pl)) { const t = reserves(m).find((x) => x.royaume === r); lieux.push(['le trésor', t?.point]); }
  const vers = (qui: string, x: number, y: number, lieu: boolean) => {
    const dx = x - m.joueur.x, dy = y - m.joueur.y, d = Math.hypot(dx, dy);
    const a = (Math.atan2(dy, dx) * 180) / Math.PI;
    const dir = d < 1 ? 'tout près' : ['à l\'est', 'au sud-est', 'au sud', 'au sud-ouest', 'à l\'ouest', 'au nord-ouest', 'au nord', 'au nord-est'][((Math.round(a / 45) % 8) + 8) % 8];
    return { qui, dir, dist: Math.round(d), x, y, lieu };
  };
  return [
    ...gens.filter(([, h]) => !!h).map(([qui, h]) => vers(`${qui} ${h!.p.prenom}`, h!.x, h!.y, false)),
    ...lieux.filter(([, p]) => !!p).map(([qui, p]) => vers(qui, p![0], p![1], true)),
  ];
}

// ─── Les panneaux : la carte du carnet se découvre en les lisant (décidé) ───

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

/** Fabriquer : les matières partent du sac, le temps file (×3 ; bouger arrête : on garde ses matières), l'objet arrive à la fin. */
export function fabriquer(m: Monde, i: number): string {
  const x = recettesDuJoueur(m)[i];
  if (!x || x.manque) return x ? `Impossible : ${x.manque}.` : '';
  for (const [id, n] of Object.entries(x.r.entrees)) retirer(m.joueur.fiche.sac, id as IdObjet, n!);
  m.joueur.fabrique = { entrees: { ...x.r.entrees }, sortie: x.r.sortie };
  m.joueur.occupeJusqua = m.horloge.t + (x.heures * REGLAGES.dureeJournee) / 24; m.joueur.attend = false;
  m.joueur.occupation = `🔨 tu fabriques : ${OBJETS[x.r.sortie].nom}… (bouge pour t'arrêter)`;
  const texte = `Tu fabriques : ${OBJETS[x.r.sortie].nom} (${x.heures} h${x.heures === REGLAGES.vie.heuresSpecialiste ? ', à ton atelier' : ', lentement : ce n’est pas ton métier'}).`;
  noterJournal(m.joueur.carnet, quand(m), texte);
  return texte;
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
  const t = temoins(m, [m.joueur.x, m.joueur.y], new Set([h.p.id])).filter((x) => x.p.role !== 'bandit');
  touches.push(t.length ? `${t.length} témoin${t.length > 1 ? 's' : ''} : ${t.slice(0, 3).map((x) => x.p.prenom).join(', ')}${t.length > 3 ? '…' : ''}` : 'personne ne te voit');
  return { h, touches, temoins: t };
}

/** Attendre (N, comme le MVP) jusqu'à une heure : le monde continue, le temps file. Pas quand on te poursuit. */
export function attendre(m: Monde, heure: number | 'sortie'): string {
  if (m.habitants.some((h) => !h.fiche.mort && h.vie.reaction?.cible === 'joueur')) return 'Pas le moment : on te poursuit !';
  const D = REGLAGES.dureeJournee, maintenant = m.horloge.t;
  if (heure === 'sortie' && !m.joueur.fiche.prisonnier) return '';
  let fin = heure === 'sortie' ? m.joueur.fiche.prisonnier!.jusqua : Math.floor(maintenant / D) * D + (heure / 24) * D;
  if (heure !== 'sortie' && fin <= maintenant + D / 96) fin += D;
  m.joueur.occupeJusqua = fin; m.joueur.attend = true; m.joueur.recolte = null;
  return '';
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
  // Dans la cellule (décidé, 22/12) : on y bouge, on n'en sort pas avant sa sortie.
  const pr = j.fiche.prisonnier, cellule = pr && !pr.escorte ? pr.ou : null, R = REGLAGES.loi.cellule;
  return (x, y) => (!!cellule && Math.hypot(x - cellule[0], y - cellule[1]) > R) || fermees.some((b) => dansBat(b, x, y, DEDANS));
}
/** Une porte fermée, devant soi. */
export function porteFermeeIci(m: Monde): BatimentPose | null {
  const j = m.joueur;
  return m.terrain.batiments.find((b) => Math.hypot(b.porte[0] - j.x, b.porte[1] - j.y) < 0.45 && !dansBat(b, j.x, j.y, -0.05) && porteFermee(m, b)) ?? null;
}
/** Crocheter une porte (ajout de Claude, pour que le coffre d'une maison vide se vole) : ça prend du temps, et ça s'entend. */
export function crocheter(m: Monde, b: BatimentPose): string {
  const j = m.joueur, C = REGLAGES.loi.crochet, h = REGLAGES.dureeJournee / 24;
  j.occupeJusqua = m.horloge.t + (C.minutes / 60) * h; j.attend = false; j.occupation = `🔓 tu crochètes la porte (${b.nom})… (bouge pour t'arrêter)`;
  (j.crochetees ??= {})[b.ref!] = j.occupeJusqua + C.heures * h; j.crochete = b.ref!;
  const { vu } = crime(m, 'joueur', 'vol', [b.porte[0], b.porte[1]], undefined, C.bruit);
  return `Tu crochètes la porte (${b.nom})… ${vu ? "Quelqu'un t'a entendu !" : 'Personne ne semble avoir entendu.'}`;
}

// ─── Les dépôts : les tombes, son coffre ───
/** Le dépôt devant soi (une tombe, ou le coffre de sa maison). */
export function depotIci(m: Monde): Depot | null {
  const j = m.joueur, ma = maisonA(m.societe, 'joueur');
  // Son coffre : au milieu de sa maison.
  if (ma) {
    const b = m.terrain.batiments.find((x) => x.ref === ma.id);
    if (b && Math.hypot(j.x - b.x, j.y - b.y) < 0.4) return coffreDe(m.economie.depots, ma.id, ma.stade, [b.x, b.y], 'joueur');
  }
  // Le coffre d'une autre maison (on y est entré) : au milieu de la maison.
  const b = m.terrain.batiments.find((x) => x.type === 'maison' && x.ref && x.ref !== ma?.id && Math.hypot(j.x - x.x, j.y - x.y) < 0.4);
  const mb = b && m.societe.maisons.find((x) => x.id === b.ref);
  if (b && mb && !mb.fonction) return coffreDe(m.economie.depots, mb.id, mb.stade, [b.x, b.y], mb.proprietaire);
  let best: Depot | null = null, d = 0.5;
  // (Les coffres des maisons sont au milieu de la maison, plus haut ; les autres — les saisies de la caserne — sont là où ils sont posés.
  // Avant l'audit, déc. 2026 : tous les coffres étaient sautés ici, et celui des saisies ne s'ouvrait jamais.)
  for (const x of m.economie.depots.liste) { if (x.sorte === 'coffre' && x.maison?.startsWith('maison_')) continue; const dd = Math.hypot(x.point[0] - j.x, x.point[1] - j.y); if (dd < d) { d = dd; best = x; } }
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
export const sonEtalIci = (m: Monde): Boutique | null => { const b = m.economie.boutiques.find((x) => x.etalDuJoueur); return b && Math.hypot(b.point[0] - m.joueur.x, b.point[1] - m.joueur.y) < 0.6 ? b : null; };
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
  if (j.ivresse >= F.ivre) r.push('ivre');
  const s = solA(m.terrain, j.x, j.y);
  const SOLS: Partial<Record<number, string>> = { [Sol.ForetDense]: 'la forêt dense', [Sol.Marais]: 'le marais', [Sol.Fosse]: 'la fosse', [Sol.Sable]: 'le sable' };
  if (SOLS[s]) r.push(SOLS[s]!);
  return r;
}
