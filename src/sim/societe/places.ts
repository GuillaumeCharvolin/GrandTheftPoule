// Les places : les annonces de la taverne, qui choisit pour une place, les nominations, la louée, les migrations.
// Chaque décision s'écrit « Quand · Si · Alors · Sinon » et se lit dans le journal (mode triche).
import { accord } from '../mots';
import { estNoble, rangDe, estRoi, metierDe, metierLibre, payeParLeTresor, estDeLaCour, estChef } from '../capacites';
import { type Pnj } from '../donnees';
import { armurerieDe, rattacher, type Economie } from '../economie';
import { nomDuCamp } from '../lieux';
import { placer, nom, type Habitant } from '../habitants';
import { compter } from '../objets';
import { REGLAGES } from '../reglages';
import { a as aLeTrait, ajouterTrait, nomTrait, quitterLeRole } from '../traits';
import { degatsDe } from '../loi';
import { acte, avisDe } from '../relations';
import { lireHeure, type Horloge } from '../temps';
import { abandonner, lacherLaCommande, portePourUnChantier, prendreCommandePnj } from '../ardoise';
import { pointPraticable, trouverChemin } from '../chemins';
import { embaucher } from '../chantiers';
import { V, type Place, type Annonce, type Societe, CHOIX, TAVERNES, NOMS_ROLES, ageDe, vivants, il, maisonA, occupantsDe, noter, emmenager, personne, leJoueur, quiPeuventAgir } from './commun';
import { payerALaLouee } from './intendance';

/** Ceux qui choisissent pour une place (`CHOIX`) : **tous ceux qui ont ce rôle** (décidé, 24/12 : le pouvoir va avec le rôle ; un rôle unique, c'est
 *  être seul à l'avoir) : le roi, le capitaine, le chef ; pour les métiers, les taverniers. Personne pour un vote ; on ne choisit pas pour sa propre place. */
export function ceuxQuiChoisissent(soc: Societe, pl: Place): string[] {
  const c = CHOIX[pl.role];
  if (c?.vote) return [];
  return soc.places.filter((p) => p !== pl && p.titulaire && (c ? memeEndroit(p, pl) && p.role === c.par : p.royaume === pl.royaume && p.role === 'tavernier' && p.travail === TAVERNES[pl.royaume])).map((p) => p.titulaire!);
}
/** Les mêmes, sans le joueur (les PNJ vivants). */
export const quiChoisit = (soc: Societe, habitants: Habitant[], pl: Place): Habitant[] => { const eux = ceuxQuiChoisissent(soc, pl); return vivants(habitants).filter((h) => eux.includes(h.p.id)); };
/** Leurs noms : « Mathilde et Jeannot ». */
const nomsDe = (l: Habitant[]): string => l.map((h) => h.p.prenom).join(' et ');
/** Qui vote pour une place : la bande pour son chef ; pour le roi, la cour (décidé, 24/12 : les nobles, les chevaliers et l'intendant) ; sans cour,
 *  comme pour un métier sans tavernier, le village : les gens de métier du royaume. */
export function votants(soc: Societe, habitants: Habitant[], pl: Place): { qui: string; eux: string[] } {
  const c = CHOIX[pl.role];
  if (c && !c.vote) return { qui: '', eux: [] };
  const tenues = soc.places.filter((p) => p !== pl && p.titulaire && memeEndroit(p, pl));
  if (pl.camp) return { qui: c!.vote!, eux: tenues.filter((p) => p.role === c!.parmi).map((p) => p.titulaire!) };
  const cour = c ? vivants(habitants).filter((h) => h.p.royaume === pl.royaume && (rangDe(h.p) === 1 || h.p.role === 'intendant' || (estNoble(h.fiche) && ageEnAnnees(soc, h) >= V.ageAdulte))).map((h) => h.p.id) : [];
  return cour.length ? { qui: c!.vote!, eux: cour } : { qui: 'le village', eux: tenues.filter(metierLibre).map((p) => p.titulaire!) };
}
/** L'âge, à l'heure où la société en est. */
const ageEnAnnees = (soc: Societe, h: Habitant): number => (soc.heureVue / 24 - h.vie.naissance) / V.anneeEnJours;

/** Un candidat à une place : un habitant, ou le joueur (après les tests de la V2 : il est choisi comme les autres). */
export type Candidat = Habitant | 'joueur';
const traitsDe = (soc: Societe, c: Candidat): string[] => (c === 'joueur' ? soc.joueur?.fiche.traits ?? [] : c.fiche.traits);
const idDe = (c: Candidat): string => (c === 'joueur' ? 'joueur' : c.p.id);
export const nomDe = (c: Candidat): string => (c === 'joueur' ? 'le naufragé' : nom(c));

/** Deux places du même endroit (le même royaume, la même bande). */
const memeEndroit = (p: Place, q: Place): boolean => p.royaume === q.royaume && p.camp === q.camp;
/** Le joueur choisit-il pour cette place (seul, ou avec d'autres) ? (décidé : c'est à lui d'aller trouver quelqu'un). */
export const choisitLeJoueur = (soc: Societe, pl: Place): boolean => ceuxQuiChoisissent(soc, pl).includes('joueur');
/** … et seul : alors personne ne donne la place à sa place (avec un collègue, la louée la donne s'il ne l'a pas fait). */
export const choisitSeul = (soc: Societe, pl: Place): boolean => { const eux = ceuxQuiChoisissent(soc, pl); return eux.length > 0 && eux.every((x) => x === 'joueur'); };

/** Ce que les traits valent pour une place (décidé : habile compte beaucoup ; élevé chez des… un peu). */
function valeurPourPlace(soc: Societe, c: Candidat, leRole: string): { valeur: number; raisons: string[]; contre: string[] } {
  const role = metierDe(leRole);
  const t = traitsDe(soc, c), genre = c === 'joueur' ? 'H' : c.p.genre, raisons: string[] = [], contre: string[] = [];
  let valeur = 0;
  const poids: [string, number][] = [[`habile:${role}`, 3], [`élevé:${role}`, 1.5], ['travailleur', 0.5], ['paresseux', -0.5], ['ambitieux', 0.5]];
  if (role === 'garde') poids.push(['courageux', 1], ['peureux', -1], ['fort', 0.5], ['frêle', -0.5]);
  if (role === 'intendant') poids.push(['honnête', 1], ['sans scrupules', -1], ['économe', 0.5]);
  if (role === 'chevalier') poids.push(['courageux', 0.5], ['honnête', 0.5]);
  if (role === 'bandit') poids.push(['sans scrupules', 1], ['fort', 0.5], ['courageux', 1], ['honnête', -1], ['peureux', -1], ['frêle', -0.5]);
  for (const [tr, p] of poids) if (aLeTrait(t, tr)) { valeur += p; (p > 0 ? raisons : contre).push(nomTrait(tr, genre)); }
  return { valeur, raisons, contre };
}
/** Ce que pensent de lui ceux qui choisissent, ou qui votent : leur avis moyen (1 : ils l'apprécient). */
function avisDeQuiChoisit(soc: Societe, habitants: Habitant[], pl: Place, c: Candidat): number {
  const eux = ceuxQuiChoisissent(soc, pl), ceux = (eux.length ? eux : votants(soc, habitants, pl).eux).filter((x) => x !== 'joueur' && x !== idDe(c));
  return ceux.length ? ceux.reduce((s, x) => s + avisDe(soc.relations, x, idDe(c)), 0) / ceux.length / REGLAGES.relations.paliers.ami : 0;
}
/** Dans un vote, l'avantage d'être de la famille de celui qui avait la place (décidé, 24/12 : un atout, pas un droit). */
function lienAvecLAncien(soc: Societe, pl: Place, c: Candidat): 'enfant' | 'conjoint' | null {
  if (!CHOIX[pl.role]?.vote || !pl.ancien) return null;
  if (c === 'joueur') return soc.joueur?.fiche.conjoint === pl.ancien ? 'conjoint' : null;
  return c.p.parents?.includes(pl.ancien) ? 'enfant' : pl.veuf === c.p.id ? 'conjoint' : null;
}
/** Ce que vaut quelqu'un pour une place (une seule formule, pour tous les rôles) : ses traits, ce que pense de lui celui qui choisit (ou ceux qui votent), et la famille pour un vote. */
export function notePour(soc: Societe, habitants: Habitant[], pl: Place, c: Candidat): number {
  const l = lienAvecLAncien(soc, pl, c);
  return valeurPourPlace(soc, c, pl.role).valeur + avisDeQuiChoisit(soc, habitants, pl, c) + (l ? V.vote[l] : 0);
}
/** Ce que vaut quelqu'un pour le chef d'une bande (décidé, 24/12 : entrer dans la bande, partir en embuscade) : ses traits, sa force (à côté
 *  d'un homme ordinaire à mains nues) et ce que le chef pense de lui ; `contre` : ce qui joue contre lui. */
export function noteDuChef(soc: Societe, camp: string, c: Candidat): { note: number; contre: string[] } {
  const { valeur, contre } = valeurPourPlace(soc, c, 'bandit'), chef = soc.places.find((p) => estChef(p) && p.camp === camp)?.titulaire;
  const f = c === 'joueur' ? soc.joueur!.fiche : c.fiche, L = REGLAGES.loi;
  const force = (f.pvMax + degatsDe(f.traits, f.sac) * 3) / (L.pv + L.mains * 3) - 1, avis = chef ? avisDe(soc.relations, chef, idDe(c)) : 0;
  return { note: valeur + force + avis / REGLAGES.relations.paliers.ami, contre: [...contre, ...(avis <= REGLAGES.relations.paliers.mefiant ? ['le chef s\'en méfie'] : [])] };
}

/** Le choix entre candidats (décidé) : ce qu'ils savent faire et ce que pense d'eux celui qui choisit, avec un peu de hasard quand ils se valent. */
export function choisir<C extends Candidat>(soc: Societe, habitants: Habitant[], pl: Place, candidats: C[]): { h: C; raison: string; vote?: string } | null {
  if (!candidats.length) return null;
  const chefs = quiChoisit(soc, habitants, pl), chef = chefs[0], vote = chef ? undefined : votants(soc, habitants, pl).qui || undefined;
  let best: { h: C; score: number } | null = null;
  for (const c of candidats) {
    const score = notePour(soc, habitants, pl, c) + soc.hasard() * 0.6;
    if (!best || score > best.score) best = { h: c, score };
  }
  const h = best!.h, f = h !== 'joueur' && h.p.genre === 'F', raisons = valeurPourPlace(soc, h, pl.role).raisons, l = lienAvecLAncien(soc, pl, h);
  const qui = vote ?? (chefs.length > 1 ? `les ${chef.p.role}s (${nomsDe(chefs)})` : chef ? `${chef.p.genre === 'F' && estRoi(chef.p) ? 'la reine' : `le ${chef.p.role}`} (${chef.p.prenom})` : ''), avis = avisDeQuiChoisit(soc, habitants, pl, h);
  const plusieurs = chefs.length > 1;
  const avisTexte = !qui ? '' : avis >= 1 ? `${qui} l'apprécie${plusieurs ? 'nt' : ''}` : avis <= REGLAGES.relations.paliers.mefiant / REGLAGES.relations.paliers.ami ? `${qui} se méfie${plusieurs ? 'nt' : ''} ${f ? "d'elle" : 'de lui'}, mais personne de mieux` : '';
  const famille = l === 'enfant' ? `c'est l'enfant de celui qui avait la place` : l ? `c'était ${f ? 'la femme' : 'le mari'} de celui qui avait la place` : '';
  const morceaux = [raisons.length ? `${f ? 'elle' : 'il'} est ${raisons.join(', ')}` : '', famille, avisTexte].filter(Boolean);
  return { h, vote, raison: morceaux.length ? morceaux.join(' et ') : candidats.length > 1 ? 'les candidats se valaient : le hasard a tranché' : 'le seul candidat' };
}

/** L'armurerie de la caserne a une épée à donner à un nouveau garde (la même règle pour le joueur : `empechement`). */
export const armeALArmurerie = (eco: Economie, royaume: string): boolean => (armurerieDe(eco, royaume)?.stock.arme ?? 0) > 0;

/** Les places libres et les maisons à vendre, telles que l'ardoise de la taverne les affiche. */
export function annonces(soc: Societe, royaume?: string, jour = 0): Annonce[] {
  const r: Annonce[] = [];
  for (const pl of soc.places) {
    if (pl.titulaire || pl.fermee || (royaume && pl.royaume !== royaume)) continue;
    // Ce qu'on choisit parmi les siens (le capitaine, le roi, le chef) ne s'annonce pas ; un camp n'est sur aucune ardoise (décidé).
    if (CHOIX[pl.role]?.parmi || pl.camp) continue;
    // Le prix d'une place de métier baisse de moitié tous les… jours tant que personne ne la prend (provisoire).
    const prix = payeParLeTresor(pl) ? 0 : Math.floor(V.prixPlace * 0.5 ** Math.floor(Math.max(0, jour - pl.libreDepuis) / V.baissePlace));
    r.push({ sorte: 'place', royaume: pl.royaume, prix, place: pl, exige: pl.role === 'garde' ? 'une arme' : undefined, texte: NOMS_ROLES[pl.role] ?? pl.role });
  }
  for (const m of soc.maisons) {
    if (m.proprietaire || m.fonction || (royaume && m.royaume !== royaume)) continue;
    const prix = Math.max(V.prixMaisonMin, Math.floor((V.prixMaison[m.stade] ?? V.prixMaison[1]) * 0.5 ** Math.floor(Math.max(0, jour - m.aVendreDepuis) / V.baisseMaison)));
    r.push({ sorte: 'maison', royaume: m.royaume, prix, maison: m, texte: `${m.nom} (stade ${m.stade})` });
  }
  return r;
}

/** Le joueur prend une place (la louée, l'adoubement, une nomination, un vote, la triche : une seule façon) : il quitte l'ancienne. */
export function donnerPlaceAuJoueur(soc: Societe, pl: Place, nomDeLaPlace?: string): void {
  const j = soc.joueur;
  if (!j) return;
  if (j.place && j.place.place !== pl && j.place.place.titulaire === 'joueur') { j.place.place.titulaire = null; j.place.place.libreDepuis = Math.floor(soc.heureVue / 24) + 1; }
  if (j.place && metierDe(j.place.place.role) !== metierDe(pl.role)) quitterLeRole(j.fiche.traits, j.place.place.role);
  pl.titulaire = 'joueur'; pl.prisLe = Math.floor(soc.heureVue / 24) + 1;
  if (estDeLaCour(pl)) ajouterTrait(j.fiche.traits, 'noble');
  // Devenir roi, par quelque chemin que ce soit (le vote, la triche), est un haut fait.
  if (estRoi(pl) && !j.fiche.hautsFaits.includes('est devenu roi')) {
    j.fiche.hautsFaits.push('est devenu roi');
    soc.evenementsJoueur.push(`⭐ Un haut fait : tu es devenu roi (${pl.royaume}).`);
  }
  const tr = soc.placeur.travail({ id: 'joueur', prenom: 'toi', nom: '', genre: 'H', age: 20, royaume: pl.royaume as Pnj['royaume'], lieu: '', role: pl.role, maison: '', travail: pl.travail, richesse: 'pauvre', oeufs: 0, outil: 0 }, [j.x, j.y]);
  j.place = { place: pl, point: tr?.points[0] ?? [j.x, j.y], nom: nomDeLaPlace ?? tr?.nom ?? pl.travail ?? pl.role };
}

/** Prendre une place (PNJ ou joueur) : on en prend le rôle, le lieu de travail et, s'il y en a un, le logement. */
export function prendrePlace(soc: Societe, eco: Economie, habitants: Habitant[], h: Habitant, pl: Place): void {
  pl.titulaire = h.p.id; pl.prisLe = Math.floor(soc.heureVue / 24) + 1;
  if (estDeLaCour(pl)) ajouterTrait(h.fiche.traits, 'noble'); // (entrer à la cour anoblit : la même règle pour le joueur)
  // Une place, c'est fini des commandes et des chantiers (une seule façon : la louée, une nomination, le joueur capitaine…).
  abandonner(soc.ardoise, h);
  h.p.role = pl.role; h.p.travail = pl.travail; h.vie.placeLe = soc.heureVue / 24;
  if (pl.logement && !maisonA(soc, h.p.id) && !h.fiche.conjoint) emmenager(soc, habitants, h, pl.logement);
  else placer(h, soc.placeur, occupantsDe(habitants, h.p.maison).filter((o) => o !== h).length);
  rattacher(eco, h);
}

/** Une place de chevalier libre dans ce royaume (sinon, une nouvelle) : l'adoubement, le roi qui perd sa couronne. */
export function placeDeChevalier(soc: Societe, r: string): Place {
  const libre = soc.places.find((p) => p.role === 'chevalier' && p.royaume === r && !p.titulaire);
  if (libre) { libre.fermee = false; return libre; }
  const pl: Place = { id: soc.places.length + 7000, royaume: r, role: 'chevalier', travail: null, logement: null, camp: null, titulaire: null, libreDepuis: 0 };
  soc.places.push(pl);
  return pl;
}

/** Ceux parmi qui l'on choisit pour cette place (`CHOIX`) : les siens (les gardes, les bandits), ou les nobles du royaume (décidé, 24/12) ; pour le
 *  chef de bande, aussi la famille de celui qui l'était. S'il n'y a pas un noble pour le trône ou l'intendance (une seule place, qui ne peut pas
 *  rester vide), tous les adultes du royaume. Seuls ceux qui peuvent agir (pas depuis un cachot) ; le joueur comme les autres, sauf banni. */
export function candidatsPour(soc: Societe, habitants: Habitant[], horloge: Horloge, pl: Place): Candidat[] {
  const c = CHOIX[pl.role], j = soc.joueur, sien = j?.place?.place;
  const ici = quiPeuventAgir(habitants, horloge.t).filter((h) => (pl.camp ? h.p.maison === pl.camp : h.p.royaume === pl.royaume) && h.p.id !== pl.titulaire && rangDe(h.p) < (rangDe(pl) || 1) && (ageDe(h, horloge) >= V.ageAdulte || h.p.role === c.parmi || rangDe(h.p) > 0)); // (adulte, ou déjà en place)
  // (Le joueur : il a sa place ici ; noble sans place, seul le trône vient le chercher.)
  const jIci = !!j && !j.fiche.mort && !j.fiche.prisonnier && !((j.fiche.etoiles[pl.royaume] ?? 0) >= 3) && pl.titulaire !== 'joueur' && (!sien || rangDe(sien) < (rangDe(pl) || 1));
  const chezLui = !!sien && memeEndroit(sien, pl);
  if (c.parmi !== 'noble') return [...ici.filter((h) => h.p.role === c.parmi || lienAvecLAncien(soc, pl, h)), ...(jIci && ((chezLui && sien.role === c.parmi) || lienAvecLAncien(soc, pl, 'joueur')) ? ['joueur' as const] : [])];
  // (On ne le nomme pas chevalier sans lui : il va le demander au roi, `adouber`.)
  const jNoble = jIci && estNoble(j!.fiche) && (estRoi(pl) ? !sien || chezLui : pl.role !== 'chevalier' && chezLui);
  const nobles: Candidat[] = [...ici.filter((h) => estNoble(h.fiche)), ...(jNoble ? ['joueur' as const] : [])];
  return nobles.length || pl.role === 'chevalier' ? nobles : [...ici, ...(jIci && chezLui ? ['joueur' as const] : [])];
}
/** Il quitte sa place et prend celle-ci (un PNJ, ou le joueur). */
function nommer(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, pl: Place, h: Candidat, raison: string): void {
  const ou = pl.camp ? nomDuCamp(pl.camp) : pl.royaume;
  if (h === 'joueur') {
    donnerPlaceAuJoueur(soc, pl, estRoi(pl) ? `le trône (${ou})` : pl.camp ? `le camp (${ou})` : undefined);
    soc.evenementsJoueur.push(estRoi(pl) ? `👑 Tu deviens roi (${ou}) : ${raison}. De naufragé à roi !` : `Tu deviens ${pl.role} (${ou}) : ${raison}.`);
  } else {
    const avant = soc.places.find((x) => x.titulaire === h.p.id);
    if (avant) { avant.titulaire = null; avant.libreDepuis = lireHeure(horloge).jour; }
    prendrePlace(soc, eco, habitants, h, pl);
  }
  noter(soc, horloge, `${nomDe(h)} devient ${pl.role} (${ou}) : ${raison}`);
}
/** Le matin (décidé, 24/12 : une seule règle) : quand la place du roi, du capitaine ou d'un chef de bande est vide · Alors celui qui choisit (ou ceux
 *  qui votent) prend parmi les siens celui qu'il préfère. Le roi remplace aussi son capitaine par un garde qu'il préfère nettement (comme l'intendant). */
export function nominations(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  const jour = lireHeure(horloge).jour;
  for (const role of Object.keys(CHOIX).filter((x) => CHOIX[x].parmi)) for (const pl of soc.places.filter((p) => p.role === role && !p.fermee)) {
    if (choisitSeul(soc, pl)) {
      if (!pl.titulaire && role !== 'chevalier') soc.evenementsJoueur.push(`📋 Tu n'as plus de ${role} (${pl.royaume}) : va trouver ${role === 'capitaine' ? 'un de tes gardes' : 'un noble'} et donne-lui la place.`);
      continue;
    }
    // (Sans personne pour choisir, la place attend.)
    if (!CHOIX[role].vote && !quiChoisit(soc, habitants, pl).length) continue;
    const candidats = candidatsPour(soc, habitants, horloge, pl);
    if (!pl.titulaire) { const choix = choisir(soc, habitants, pl, candidats); if (choix) nommer(soc, habitants, eco, horloge, pl, choix.h, `${choix.vote ? `${choix.vote} a voté ; ` : ''}${choix.raison}`); continue; }
    if (!V.remplacer.roles.includes(role)) continue;
    const x = leMoinsBienVu(soc, habitants, role, pl.royaume, jour), mieux = x && candidats.filter((c) => prefereNettement(soc, habitants, x, c)).sort((c, d) => notePour(soc, habitants, pl, d) - notePour(soc, habitants, pl, c))[0];
    if (x && mieux) remplacer(soc, habitants, eco, horloge, x.pl, mieux);
  }
}
/** Celui qui choisit remplace quelqu'un (décidé, 24/12) : l'un perd sa place, l'autre la prend. */
function remplacer(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, pl: Place, h: Candidat): void {
  const chefs = quiChoisit(soc, habitants, pl), eux = nomsDe(chefs), n = chefs.length > 1, perdu = pl.titulaire === 'joueur' ? null : habitants.find((o) => o.p.id === pl.titulaire);
  perdreSaPlace(soc, habitants, eco, horloge, pl, perdu ? `${nom(perdu)} perd sa place (${pl.role}, ${pl.royaume}) : ${eux} lui préfère${n ? 'nt' : ''} ${nomDe(h)}` : `${eux} donne${n ? 'nt' : ''} ta place (${NOMS_ROLES[pl.role]}) à ${nomDe(h)} : on te préfère quelqu'un d'autre.`);
  nommer(soc, habitants, eco, horloge, pl, h, `${eux} l'${n ? 'ont' : 'a'} préféré${h === 'joueur' ? '' : accord(h.p)}`);
  soc.stats.remplaces = (soc.stats.remplaces ?? 0) + 1;
}

/** Quand sa place ne nourrit plus (décidé : « tout le monde peut prendre une annonce qui rapporte plus que sa place » ; ici, l'inverse) :
 *  un récoltant ou un artisan qui a faim depuis… jours, sans le sou, quitte sa place et redevient journalier (il récolte à la main,
 *  va à la louée, ou part ailleurs) ; sa place s'annonce, et quelqu'un la reprendra quand elle rapportera de nouveau. */
export function quittentUnePlaceQuiNeNourritPas(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  const jour = lireHeure(horloge).jour;
  for (const h of vivants(habitants)) {
    if (!metierLibre(h.p) || h.p.role === 'marchand') continue;
    if (h.fiche.joursAffame < V.joursAvantDeQuitter || h.fiche.bourse >= REGLAGES.economie.journee || jour - (h.vie.placeLe ?? -99) < V.joursPourEssayer) continue;
    const metier = h.p.role;
    quitterSaPlace(soc, habitants, eco, horloge, h, `${nom(h)} quitte sa place (${metier}, ${h.p.royaume}) : elle ne ${il(h) === 'elle' ? "la" : 'le'} nourrit plus (Quand ${il(h)} a faim depuis des jours · Si ${il(h)} n'a plus le sou · Alors ${il(h)} redevient journali${il(h) === 'elle' ? 'ère' : 'er'})`);
  }
}

/** Quitter sa place (une seule façon, pour toutes les raisons) : on redevient journalier ; on quitte le logement de fonction ; la place s'annonce. */
export function quitterSaPlace(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, h: Habitant, texte: string): void {
  const jour = lireHeure(horloge).jour, pl = soc.places.find((x) => x.titulaire === h.p.id);
  if (pl) { pl.ancien = h.p.id; pl.veuf = h.fiche.conjoint; pl.titulaire = null; pl.libreDepuis = jour; }
  quitterLeRole(h.fiche.traits, h.p.role);
  h.p.role = 'journalier'; h.p.travail = null;
  if (pl?.logement && h.p.maison === pl.logement) emmenager(soc, habitants, h, TAVERNES[h.p.royaume]); else placer(h, soc.placeur, occupantsDe(habitants, h.p.maison).filter((o) => o !== h).length);
  rattacher(eco, h); h.vie.sansPlaceDepuis = jour;
  noter(soc, horloge, texte);
}

/** Ce que rapporte d'habitude une place de ce rôle dans le royaume (ce que gagnent ceux qui l'ont ; la garde : sa paie). */
function revenuDe(habitants: Habitant[], role: string, royaume: string): number {
  if (role === 'garde' || role === 'intendant') return REGLAGES.economie.paie;
  const ceux = vivants(habitants).filter((h) => h.p.role === role && h.p.royaume === royaume);
  return ceux.length ? Math.round(ceux.reduce((s, h) => s + h.eco.revenu, 0) / ceux.length) : REGLAGES.economie.journee;
}

/** Celui dont on pourrait prendre la place (décidé, 24/12 : être remplacé par quelqu'un que celui qui choisit préfère nettement) : le moins
 *  bien vu de ceux qui ont ce rôle, s'il a eu le temps de faire ses preuves. */
export function leMoinsBienVu(soc: Societe, habitants: Habitant[], role: string, royaume: string, jour: number): { pl: Place; note: number } | null {
  const tenues = soc.places.filter((p) => p.role === role && p.royaume === royaume && p.titulaire && ceuxQuiChoisissent(soc, p).length); // (un tavernier seul : personne ne choisit pour lui)
  return tenues.filter((p) => jour - (p.prisLe ?? -99) >= V.remplacer.essai).flatMap((pl) => {
    const c: Candidat | undefined = pl.titulaire === 'joueur' ? 'joueur' : habitants.find((h) => h.p.id === pl.titulaire);
    return c ? [{ pl, note: notePour(soc, habitants, pl, c) }] : [];
  }).sort((a, b) => a.note - b.note)[0] ?? null;
}
/** Celui qui choisit le préfère-t-il nettement à celui qui tient la place ? (Personne pour choisir : personne ne change.) */
export const prefereNettement = (soc: Societe, habitants: Habitant[], x: { pl: Place; note: number }, c: Candidat): boolean => ceuxQuiChoisissent(soc, x.pl).some((q) => q !== 'joueur') && notePour(soc, habitants, x.pl, c) >= x.note + V.remplacer.ecart;
/** Les rôles où l'on peut être remplacé : ceux qui servent (`vie.remplacer`) et tous les métiers (décidé, 24/12 : le tavernier y choisit). */
export const seRemplace = (role: string): boolean => V.remplacer.roles.includes(role) || metierLibre({ role });
/** Ceux où ça se fait à la louée (le capitaine, lui, se choisit parmi les gardes : `nominations`). */
const aLaLouee = (): string[] => [...V.remplacer.roles.filter((x) => !CHOIX[x]?.parmi), ...REGLAGES.capacites.metiersLibres];
/** Les places tenues que l'ardoise montre au joueur (il peut se proposer) : une par rôle où l'on peut être remplacé. */
export function placesTenues(soc: Societe, habitants: Habitant[], royaume: string, jour: number): Annonce[] {
  const sienne = soc.joueur?.place?.place;
  return aLaLouee().flatMap((role): Annonce[] => {
    if (sienne && sienne.royaume === royaume && metierDe(sienne.role) === role) return [];
    if (annonces(soc, royaume).some((a) => a.place?.role === role)) return [];
    const x = leMoinsBienVu(soc, habitants, role, royaume, jour), h = habitants.find((o) => o.p.id === x?.pl.titulaire);
    return x && h && !choisitSeul(soc, x.pl) ? [{ sorte: 'place', royaume, prix: 0, place: x.pl, exige: role === 'garde' ? 'une arme' : undefined, tenue: nom(h), texte: `${NOMS_ROLES[role]}, tenue par ${nom(h)}` }] : [];
  });
}
/** On lui retire sa place (remplacé, ou renvoyé par le joueur roi ou capitaine) : il en veut à ceux qui l'ont décidé (`parLeJoueur` : lui seul, en face). */
export function perdreSaPlace(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, pl: Place, texte: string, parLeJoueur = false): void {
  const chefs = parLeJoueur ? (soc.joueur ? [leJoueur(soc.joueur)] : []) : quiChoisit(soc, habitants, pl).map(personne);
  if (pl.titulaire === 'joueur' && soc.joueur) {
    quitterLeRole(soc.joueur.fiche.traits, pl.role);
    pl.titulaire = null; pl.libreDepuis = lireHeure(horloge).jour; soc.joueur.place = null;
    soc.evenementsJoueur.push(texte); noter(soc, horloge, texte);
    return;
  }
  const h = habitants.find((x) => x.p.id === pl.titulaire);
  if (!h) return;
  quitterSaPlace(soc, habitants, eco, horloge, h, texte);
  for (const c of chefs) acte(soc.relations, personne(h), c, -REGLAGES.relations.livrer, `${il(h.p)} a perdu sa place`, 'livrer');
}

/** La louée (7 h-8 h, décidé) : les journaliers venus à la taverne prennent les places annoncées. */
export function louee(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  for (const [royaume, ref] of Object.entries(TAVERNES)) {
    const tav = soc.placeur.taverne(royaume);
    if (!tav) continue;
    // Les journaliers présents (à la taverne, ou en chemin pour la louée).
    const jour = lireHeure(horloge).jour;
    const presents = vivants(habitants).filter((h) => h.p.role === 'journalier' && h.p.royaume === royaume
      && (h.vie.louee === jour || Math.hypot(h.x - tav.x, h.y - tav.y) < V.aLaTaverne) && !portePourUnChantier(h));
    presents.sort((a, b) => a.vie.sansPlaceDepuis - b.vie.sansPlaceDepuis || a.vie.naissance - b.vie.naissance);
    const envieuxPour = (role: string) => { const attendu = revenuDe(habitants, role, royaume);
      return vivants(habitants).filter((c) => c.p.royaume === royaume && c.vie.louee === jour && c.p.role !== 'journalier' && c.p.role !== role && metierLibre(c.p)
        && ageDe(c, horloge) >= V.ageAdulte && c.eco.revenu * V.mieuxPaye <= attendu && soc.places.some((p) => p.titulaire === c.p.id)); };
    const peut = (c: Habitant, role: string) => (role !== 'marchand' || c.fiche.bourse >= V.capitalMarchand) && (role !== 'garde' || (ageDe(c, horloge) >= V.ageGarde && (compter(c.fiche.sac, 'arme') > 0 || armeALArmurerie(eco, royaume))));
    for (const a of annonces(soc, royaume, lireHeure(horloge).jour).filter((x) => x.sorte === 'place' && !choisitSeul(soc, x.place!))) {
      // Décidé : on peut prendre une annonce qui rapporte nettement plus que sa place (un paysan devient garde) ; seulement celui
      // qui est venu lire l'ardoise ce matin (rien à distance : il gagne peu, il est passé à la louée).
      const attendu = revenuDe(habitants, a.place!.role, royaume), envieux = envieuxPour(a.place!.role);
      // Le choix entre candidats (décidé) : traits et appréciation de celui qui choisit, un peu de hasard quand ils se valent.
      const choix = choisir(soc, habitants, a.place!, [...presents, ...envieux].filter((c) => c.fiche.bourse >= a.prix + (a.place!.role === 'marchand' ? V.capitalMarchand : 0) && peut(c, a.place!.role)));
      if (!choix) continue;
      const h = choix.h;
      // Il paie l'intendant, sur place (rien à distance) : sans lui, pas de vente ce jour-là.
      if (!payerALaLouee(soc, habitants, eco, horloge, royaume, a.prix, h, a.texte)) { noter(soc, horloge, `à la louée (${ref}), ${nom(h)} voulait ${a.texte} : l'intendant n'est pas là pour encaisser`); continue; }
      // Sans épée, un nouveau garde ira en prendre une à l'armurerie de la caserne (comme un garde dont l'épée a cassé).
      if (presents.includes(h)) presents.splice(presents.indexOf(h), 1);
      // Il quitte sa place d'avant (elle s'annonce à son tour).
      const avant = soc.places.find((p) => p.titulaire === h.p.id);
      if (avant) { avant.titulaire = null; avant.libreDepuis = jour; noter(soc, horloge, `${nom(h)} quitte sa place (${avant.role}) pour une qui rapporte plus (${a.place!.role} : ~${attendu} œufs d'or par jour, contre ~${h.eco.revenu})`); }
      prendrePlace(soc, eco, habitants, h, a.place!);
      soc.stats.places++;
      abandonner(soc.ardoise, h);
      noter(soc, horloge, `à la louée (${ref}), ${nom(h)} a eu ${a.texte}${a.prix ? ` pour ${a.prix} œufs d'or` : ''} : ${choix.raison}`);
    }
    // Être remplacé (décidé, 24/12) : celui qui choisit prend un candidat venu ce matin s'il le préfère nettement à celui qui tient la place.
    for (const role of aLaLouee()) {
      const x = leMoinsBienVu(soc, habitants, role, royaume, jour);
      if (!x || !quiChoisit(soc, habitants, x.pl).length) continue;
      const h = [...presents, ...envieuxPour(role)].filter((c) => peut(c, role) && prefereNettement(soc, habitants, x, c)).sort((c, d) => notePour(soc, habitants, x.pl, d) - notePour(soc, habitants, x.pl, c))[0];
      if (!h) continue;
      if (presents.includes(h)) presents.splice(presents.indexOf(h), 1);
      remplacer(soc, habitants, eco, horloge, x.pl, h);
    }
    // Les chantiers embauchent (plus de constructeur ; payé à l'heure, c'est mieux que le bois ramassé à la main).
    for (const { h, c } of embaucher(soc.chantiers, eco, habitants, royaume, presents, (h) => lacherLaCommande(soc.ardoise, h))) {
      presents.splice(presents.indexOf(h), 1);
      noter(soc, horloge, `à la louée (${ref}), ${nom(h)} est embauché${accord(h.p)} au chantier (${c.nom}) : ${REGLAGES.chantiers.paieHeure} œufs d'or l'heure`);
    }
    // Les autres prennent une commande qu'ils savent remplir à la main (décidé : n'importe qui peut prendre une commande).
    for (const h of presents) {
      if (h.vie.commande || h.vie.chantier) continue;
      const c = prendreCommandePnj(soc.ardoise, soc.placeur.t, soc.placeur.nv, h, (p) => { const q = pointPraticable(soc.placeur.nv, p[0], p[1], 2); return !!q && !!trouverChemin(soc.placeur.nv, [h.x, h.y], q); });
      if (!c) break;
      noter(soc, horloge, `à la louée (${ref}), ${nom(h)} prend la commande de ${c.boutique.nom} (${c.n} ${c.objet}, ${c.prixUnite} œufs d'or pièce)`);
    }
  }
}

/** Le journalier sans place depuis plusieurs jours part vers un royaume qui en annonce (décidé). */
export function migrations(soc: Societe, habitants: Habitant[], horloge: Horloge, jour: number): void {
  // Le manque de bras d'un royaume : ses places libres, moins ses journaliers adultes qui en cherchent.
  const libres = (r: string) => annonces(soc, r).filter((a) => a.sorte === 'place' && !a.exige).length;
  const cherchent = (r: string) => vivants(habitants).filter((h) => h.p.role === 'journalier' && h.p.royaume === r && ageDe(h, horloge) >= V.ageMigration).length;
  const manque: Record<string, number> = {};
  for (const r of Object.keys(TAVERNES)) manque[r] = libres(r) - cherchent(r);
  for (const h of quiPeuventAgir(habitants, horloge.t)) {
    // Un journalier adulte sans maison à lui (à la taverne, ou encore chez ses parents), qui n'est pas casanier.
    if (h.p.role !== 'journalier' || h.vie.commande || h.vie.chantier || aLeTrait(h.fiche.traits, 'casanier') || maisonA(soc, h.p.id) || h.fiche.conjoint || ageDe(h, horloge) < V.ageMigration) continue;
    if (jour - h.vie.sansPlaceDepuis < V.joursAvantMigration || manque[h.p.royaume] >= 0) continue;
    const ailleurs = Object.keys(TAVERNES).filter((r) => r !== h.p.royaume && manque[r] > 0).sort((x, y) => manque[y] - manque[x])[0];
    if (!ailleurs) continue;
    const de = h.p.royaume;
    h.p.royaume = ailleurs as Pnj['royaume'];
    emmenager(soc, habitants, h, TAVERNES[ailleurs]);
    h.vie.sansPlaceDepuis = jour;
    manque[de]++; manque[ailleurs]--;
    soc.stats.migrations++;
    noter(soc, horloge, `${nom(h)} quitte ${de} pour ${ailleurs} (Quand ${il(h)} cherche une place depuis plusieurs jours · Si ${ailleurs} manque de bras et pas ${de} · Alors ${il(h)} y part)`);
  }
}
