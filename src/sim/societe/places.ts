// Les places : les annonces de la taverne, qui choisit pour une place, la chaise musicale, la louée, les migrations.
// Chaque décision s'écrit « Quand · Si · Alors · Sinon » et se lit dans le journal (mode triche).
import { accord } from '../mots';
import { estCapitaine, estRoi, metierLibre } from '../capacites';
import { type Pnj } from '../donnees';
import { armurerieDe, rattacher, type Economie } from '../economie';
import { placer, nom, peutAgir, type Habitant } from '../habitants';
import { compter } from '../objets';
import { REGLAGES } from '../reglages';
import { a as aLeTrait, nomTrait, quitterLeRole } from '../traits';
import { degatsDe } from '../loi';
import { acte, avisDe } from '../relations';
import { lireHeure, type Horloge } from '../temps';
import { abandonner, lacherLaCommande, portePourUnChantier, prendreCommandePnj } from '../ardoise';
import { pointPraticable, trouverChemin } from '../chemins';
import { embaucher } from '../chantiers';
import { V, type Place, type Annonce, type Societe, ECHELLES, TAVERNES, NOMS_ROLES, ageDe, vivants, il, maisonA, occupantsDe, noter, emmenager, personne, leJoueur, quiPeuventAgir } from './commun';
import { payerALaLouee } from './intendance';

/** Celui qui choisit pour une place : le tavernier (les métiers, décidé : il affiche les places du peuple), le capitaine, le roi (la cour, son intendant), le chef. */
export function quiChoisit(habitants: Habitant[], pl: Place): Habitant | undefined {
  const v = vivants(habitants).filter((h) => h.p.royaume === pl.royaume);
  if (pl.role === 'garde') return v.find((h) => estCapitaine(h.p));
  if (pl.role === 'noblesse' || pl.role === 'intendant') return v.find((h) => estRoi(h.p));
  if (pl.role === 'bandit') return vivants(habitants).find((h) => h.p.role === 'bandit' && h.p.grade === 'chef' && h.p.maison === pl.camp);
  return v.find((h) => h.p.role === 'tavernier' && h.p.travail === TAVERNES[pl.royaume]);
}

/** Un candidat à une place : un habitant, ou le joueur (après les tests de la V2 : il monte en grade comme les autres). */
export type Candidat = Habitant | 'joueur';
const traitsDe = (soc: Societe, c: Candidat): string[] => (c === 'joueur' ? soc.joueur?.fiche.traits ?? [] : c.fiche.traits);
const idDe = (c: Candidat): string => (c === 'joueur' ? 'joueur' : c.p.id);
export const nomDe = (c: Candidat): string => (c === 'joueur' ? 'le naufragé' : nom(c));

/** La place de celui qui choisit pour cette place (le capitaine, le roi (la cour, son intendant), le chef, le tavernier). */
function placeDuChef(soc: Societe, pl: Place): Place | undefined {
  const meme = (p: Place) => p.royaume === pl.royaume;
  if (pl.role === 'garde') return soc.places.find((p) => meme(p) && estCapitaine(p));
  if (pl.role === 'noblesse' || pl.role === 'intendant') return soc.places.find((p) => meme(p) && estRoi(p));
  if (pl.role === 'bandit') return soc.places.find((p) => p.role === 'bandit' && p.grade === 'chef' && p.camp === pl.camp);
  return soc.places.find((p) => meme(p) && p.role === 'tavernier' && p.travail === TAVERNES[pl.royaume]);
}
/** Est-ce le joueur qui choisit pour cette place ? (décidé : alors c'est à lui d'aller trouver quelqu'un ; personne ne le fait à sa place). */
export const choisitLeJoueur = (soc: Societe, pl: Place): boolean => placeDuChef(soc, pl)?.titulaire === 'joueur';

/** Ce que les traits valent pour une place (décidé : habile compte beaucoup ; élevé chez des… un peu). */
function valeurPourPlace(soc: Societe, c: Candidat, role: string): { valeur: number; raisons: string[]; contre: string[] } {
  const t = traitsDe(soc, c), genre = c === 'joueur' ? 'H' : c.p.genre, raisons: string[] = [], contre: string[] = [];
  let valeur = 0;
  const poids: [string, number][] = [[`habile:${role}`, 3], [`élevé:${role}`, 1.5], ['travailleur', 0.5], ['paresseux', -0.5], ['ambitieux', 0.5]];
  if (role === 'garde') poids.push(['courageux', 1], ['peureux', -1], ['fort', 0.5], ['frêle', -0.5]);
  if (role === 'intendant') poids.push(['honnête', 1], ['sans scrupules', -1], ['économe', 0.5]);
  if (role === 'noblesse') poids.push(['courageux', 0.5], ['honnête', 0.5]);
  if (role === 'bandit') poids.push(['sans scrupules', 1], ['fort', 0.5], ['courageux', 1], ['honnête', -1], ['peureux', -1], ['frêle', -0.5]);
  for (const [tr, p] of poids) if (aLeTrait(t, tr)) { valeur += p; (p > 0 ? raisons : contre).push(nomTrait(tr, genre)); }
  return { valeur, raisons, contre };
}
/** Ce que vaut quelqu'un pour une place, aux yeux de celui qui choisit : ses traits, et ce qu'il pense de lui (le joueur roi ou capitaine choisit lui-même). */
export function notePour(soc: Societe, pl: Place, c: Candidat): number {
  const chef = placeDuChef(soc, pl)?.titulaire;
  return valeurPourPlace(soc, c, pl.role).valeur + (chef ? avisDe(soc.relations, chef, idDe(c)) / REGLAGES.relations.paliers.ami : 0);
}
/** Ce que vaut quelqu'un pour le chef d'une bande (décidé, 24/12 : entrer dans la bande, partir en embuscade) : ses traits, sa force (à côté
 *  d'un homme ordinaire à mains nues) et ce que le chef pense de lui ; `contre` : ce qui joue contre lui. */
export function noteDuChef(soc: Societe, camp: string, c: Candidat): { note: number; contre: string[] } {
  const { valeur, contre } = valeurPourPlace(soc, c, 'bandit'), chef = soc.places.find((p) => p.role === 'bandit' && p.grade === 'chef' && p.camp === camp)?.titulaire;
  const f = c === 'joueur' ? soc.joueur!.fiche : c.fiche, L = REGLAGES.loi;
  const force = (f.pvMax + degatsDe(f.traits, f.sac) * 3) / (L.pv + L.mains * 3) - 1, avis = chef ? avisDe(soc.relations, chef, idDe(c)) : 0;
  return { note: valeur + force + avis / REGLAGES.relations.paliers.ami, contre: [...contre, ...(avis <= REGLAGES.relations.paliers.mefiant ? ['le chef s\'en méfie'] : [])] };
}

/** Le choix entre candidats (décidé) : ce qu'ils savent faire et ce que pense d'eux celui qui choisit, avec un peu de hasard quand ils se valent. */
export function choisir<C extends Candidat>(soc: Societe, habitants: Habitant[], pl: Place, candidats: C[]): { h: C; raison: string } | null {
  if (!candidats.length) return null;
  const chef = quiChoisit(habitants, pl);
  let best: { h: C; score: number; raisons: string[]; avis: number } | null = null;
  for (const c of candidats) {
    const { valeur, raisons } = valeurPourPlace(soc, c, pl.role);
    const avis = chef ? avisDe(soc.relations, chef.p.id, idDe(c)) : 0;
    const score = valeur + avis / REGLAGES.relations.paliers.ami + soc.hasard() * 0.6;
    if (!best || score > best.score) best = { h: c, score, raisons, avis };
  }
  const b = best!, qui = chef ? `${chef.p.role === 'tavernier' ? 'le tavernier' : chef.p.grade === 'capitaine' ? 'le capitaine' : chef.p.grade === 'roi' ? 'le roi' : 'le chef'} (${chef.p.prenom})` : '';
  const f = b.h !== 'joueur' && b.h.p.genre === 'F';
  const avisTexte = chef ? (b.avis >= REGLAGES.relations.paliers.ami ? `${qui} l'apprécie` : b.avis <= REGLAGES.relations.paliers.mefiant ? `${qui} se méfie de ${f ? 'elle' : 'lui'}, mais personne de mieux` : '') : '';
  const morceaux = [b.raisons.length ? `${f ? 'elle' : 'il'} est ${b.raisons.join(', ')}` : '', avisTexte].filter(Boolean);
  return { h: b.h, raison: morceaux.length ? morceaux.join(' et ') : candidats.length > 1 ? 'les candidats se valaient : le hasard a tranché' : 'le seul candidat' };
}

/** L'armurerie de la caserne a-t-elle une épée pour une recrue ? */
/** L'armurerie de la caserne a une épée à donner à une recrue (la même règle pour le joueur : `empechement`). */
export const armeALArmurerie = (eco: Economie, royaume: string): boolean => (armurerieDe(eco, royaume)?.stock.arme ?? 0) > 0;

/** Les places libres et les maisons à vendre, telles que l'ardoise de la taverne les affiche. */
export function annonces(soc: Societe, royaume?: string, jour = 0): Annonce[] {
  const r: Annonce[] = [];
  for (const pl of soc.places) {
    if (pl.titulaire || (royaume && pl.royaume !== royaume)) continue;
    const echelle = ECHELLES[pl.role];
    // Dans une échelle de grades, seule la place du bas s'annonce (décidé : la chaise musicale).
    if (echelle && pl.grade !== echelle[echelle.length - 1]) continue;
    if (pl.role === 'bandit') continue; // un camp n'est sur aucune ardoise (décidé)
    const condition = pl.role === 'noblesse' ? 'un haut fait, et que le roi vous apprécie' : undefined;
    // Le prix d'une place de métier baisse de moitié tous les… jours tant que personne ne la prend (provisoire).
    const prix = pl.role === 'noblesse' || pl.role === 'garde' || pl.role === 'intendant' ? 0 : Math.floor(V.prixPlace * 0.5 ** Math.floor(Math.max(0, jour - pl.libreDepuis) / V.baissePlace));
    r.push({ sorte: 'place', royaume: pl.royaume, prix, place: pl, condition, exige: pl.role === 'garde' ? 'une arme' : undefined, texte: NOMS_ROLES[pl.role] ?? pl.role });
  }
  for (const m of soc.maisons) {
    if (m.proprietaire || m.fonction || (royaume && m.royaume !== royaume)) continue;
    const prix = Math.max(V.prixMaisonMin, Math.floor((V.prixMaison[m.stade] ?? V.prixMaison[1]) * 0.5 ** Math.floor(Math.max(0, jour - m.aVendreDepuis) / V.baisseMaison)));
    r.push({ sorte: 'maison', royaume: m.royaume, prix, maison: m, texte: `${m.nom} (stade ${m.stade})` });
  }
  return r;
}

/** Le joueur prend une place (la louée, l'adoubement, la chaise musicale, la triche : une seule façon) : il quitte l'ancienne. */
export function donnerPlaceAuJoueur(soc: Societe, pl: Place, nomDeLaPlace?: string): void {
  const j = soc.joueur;
  if (!j) return;
  if (j.place && j.place.place !== pl && j.place.place.titulaire === 'joueur') { j.place.place.titulaire = null; j.place.place.libreDepuis = Math.floor(soc.heureVue / 24) + 1; }
  if (j.place && j.place.place.role !== pl.role) quitterLeRole(j.fiche.traits, j.place.place.role);
  pl.titulaire = 'joueur'; pl.prisLe = Math.floor(soc.heureVue / 24) + 1;
  // Devenir roi, par quelque chemin que ce soit (la succession, la chaise musicale, la triche), est un haut fait.
  if (pl.role === 'noblesse' && pl.grade === 'roi' && !j.fiche.hautsFaits.includes('est devenu roi')) {
    j.fiche.hautsFaits.push('est devenu roi');
    soc.evenementsJoueur.push(`⭐ Un haut fait : tu es devenu roi (${pl.royaume}).`);
  }
  const tr = soc.placeur.travail({ id: 'joueur', prenom: 'toi', nom: '', genre: 'H', age: 20, royaume: pl.royaume as Pnj['royaume'], lieu: '', role: pl.role, grade: pl.grade, maison: '', travail: pl.travail, richesse: 'pauvre', oeufs: 0, outil: 0 }, [j.x, j.y]);
  j.place = { place: pl, point: tr?.points[0] ?? [j.x, j.y], nom: nomDeLaPlace ?? tr?.nom ?? pl.travail ?? pl.role };
}

/** Prendre une place (PNJ ou joueur) : on en prend le rôle, le grade, le lieu de travail et, s'il y en a un, le logement. */
export function prendrePlace(soc: Societe, eco: Economie, habitants: Habitant[], h: Habitant, pl: Place): void {
  pl.titulaire = h.p.id; pl.prisLe = Math.floor(soc.heureVue / 24) + 1;
  // Une place, c'est fini des commandes et des chantiers (une seule façon : la louée, la chaise musicale, le joueur capitaine…).
  abandonner(soc.ardoise, h);
  h.p.role = pl.role; h.p.grade = pl.grade; h.p.travail = pl.travail; h.vie.placeLe = soc.heureVue / 24;
  if (pl.logement && !maisonA(soc, h.p.id) && !h.fiche.conjoint) emmenager(soc, habitants, h, pl.logement);
  else placer(h, soc.placeur, occupantsDe(habitants, h.p.maison).filter((o) => o !== h).length);
  rattacher(eco, h);
}

/** Quand une place à grade est vide · Alors, le lendemain à 6 h, celui du grade en dessous la prend ; c'est la place du bas qui s'annonce (décidé). */
export function chaiseMusicale(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  // Une place qu'on vient de quitter en montant attend le lendemain (la règle : « le lendemain à 6 h ») :
  // sans ça, un chevalier passerait héritier puis roi d'un coup, avant la succession (le conjoint, le favori).
  const liberees = new Set<Place>();
  for (let tour = 0; tour < 50; tour++) {
    let bouge = false;
    for (const pl of soc.places) {
      const echelle = ECHELLES[pl.role];
      if (pl.titulaire || !echelle || !pl.grade || liberees.has(pl)) continue;
      const i = echelle.indexOf(pl.grade);
      if (i < 0 || i === echelle.length - 1) continue;
      // Celui du grade juste en dessous, dans le même royaume (ou la même bande), que choisit le chef (traits et appréciation).
      // (Qui peut la prendre : il peut agir ; le joueur aussi, s'il tient la place du dessous.)
      const dessous = soc.places.filter((x) => x.titulaire && x.role === pl.role && x.royaume === pl.royaume && x.camp === pl.camp && x.grade === echelle[i + 1]);
      const candidats: Candidat[] = dessous.map((x) => (x.titulaire === 'joueur' ? 'joueur' : habitants.find((h) => h.p.id === x.titulaire)!))
        .filter((c) => (c === 'joueur' ? !soc.joueur?.fiche.prisonnier && !soc.joueur?.fiche.mort : !!c && peutAgir(c, horloge.t)));
      const choix = choisir(soc, habitants, pl, candidats);
      if (!choix) continue;
      const h = choix.h;
      const ancienne = soc.places.find((x) => x.titulaire === idDe(h))!;
      ancienne.titulaire = null; ancienne.libreDepuis = lireHeure(horloge).jour; liberees.add(ancienne);
      if (h === 'joueur') { donnerPlaceAuJoueur(soc, pl); soc.evenementsJoueur.push(`Tu montes en grade : ${pl.grade} (${pl.role}, ${pl.royaume}) — ${choix.raison}.`); }
      else prendrePlace(soc, eco, habitants, h, pl);
      noter(soc, horloge, `${nomDe(h)} monte : ${pl.grade} (${pl.role}, ${pl.royaume}) : ${choix.raison}`);
      bouge = true;
    }
    if (!bouge) break;
  }
  // En plus de l'adoubement (provisoire) : l'enfant adulte d'un noble reprend une place de chevalier vacante.
  for (const pl of soc.places.filter((x) => x.role === 'noblesse' && x.grade === 'chevalier' && !x.titulaire && !choisitLeJoueur(soc, x))) {
    const nobles = new Set(habitants.filter((o) => o.p.role === 'noblesse' && o.p.royaume === pl.royaume).map((o) => o.p.id));
    const h = vivants(habitants).filter((o) => o.p.role !== 'noblesse' && o.p.royaume === pl.royaume && ageDe(o, horloge) >= V.ageAdulte && o.p.parents?.some((x) => nobles.has(x)))
      .sort((a, b) => a.vie.naissance - b.vie.naissance)[0];
    if (!h) continue;
    const ancienne = soc.places.find((x) => x.titulaire === h.p.id);
    if (ancienne) { ancienne.titulaire = null; ancienne.libreDepuis = lireHeure(horloge).jour; }
    abandonner(soc.ardoise, h);
    prendrePlace(soc, eco, habitants, h, pl);
    noter(soc, horloge, `${nom(h)}, enfant de la noblesse, devient chevalier (${pl.royaume}) (provisoire, en attendant les hauts faits)`);
  }
}

/** Quand sa place ne nourrit plus (décidé : « tout le monde peut prendre une annonce qui rapporte plus que sa place » ; ici, l'inverse) :
 *  un récoltant ou un artisan qui a faim depuis… jours, sans le sou, quitte sa place et redevient journalier (il récolte à la main,
 *  va à la louée, ou part ailleurs) ; sa place s'annonce, et quelqu'un la reprendra quand elle rapportera de nouveau. */
export function quittentUnePlaceQuiNeNourritPas(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  const jour = lireHeure(horloge).jour;
  for (const h of vivants(habitants)) {
    if (['journalier', 'bandit', 'noblesse', 'garde', 'intendant', 'marchand'].includes(h.p.role)) continue;
    if (h.fiche.joursAffame < V.joursAvantDeQuitter || h.fiche.bourse >= REGLAGES.economie.journee || jour - (h.vie.placeLe ?? -99) < V.joursPourEssayer) continue;
    const metier = h.p.role;
    quitterSaPlace(soc, habitants, eco, horloge, h, `${nom(h)} quitte sa place (${metier}, ${h.p.royaume}) : elle ne ${il(h) === 'elle' ? "la" : 'le'} nourrit plus (Quand ${il(h)} a faim depuis des jours · Si ${il(h)} n'a plus le sou · Alors ${il(h)} redevient journali${il(h) === 'elle' ? 'ère' : 'er'})`);
  }
}

/** Quitter sa place (une seule façon, pour toutes les raisons) : on redevient journalier ; on quitte le logement de fonction ; la place s'annonce. */
export function quitterSaPlace(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, h: Habitant, texte: string): void {
  const jour = lireHeure(horloge).jour, pl = soc.places.find((x) => x.titulaire === h.p.id);
  if (pl) { pl.titulaire = null; pl.libreDepuis = jour; }
  quitterLeRole(h.fiche.traits, h.p.role);
  h.p.role = 'journalier'; h.p.grade = null; h.p.travail = null;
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
 *  bien vu du plus bas grade tenu (on entre par le bas ; jamais le capitaine), s'il a eu le temps de faire ses preuves. */
export function leMoinsBienVu(soc: Societe, habitants: Habitant[], role: string, royaume: string, jour: number): { pl: Place; note: number } | null {
  const tenues = soc.places.filter((p) => p.role === role && p.royaume === royaume && p.titulaire), rang = (p: Place) => (ECHELLES[role] ?? []).indexOf(p.grade ?? '');
  const bas = Math.max(...tenues.map(rang));
  if (bas === 0) return null;
  return tenues.filter((p) => rang(p) === bas && jour - (p.prisLe ?? -99) >= V.remplacer.essai).flatMap((pl) => {
    const c: Candidat | undefined = pl.titulaire === 'joueur' ? 'joueur' : habitants.find((h) => h.p.id === pl.titulaire);
    return c ? [{ pl, note: notePour(soc, pl, c) }] : [];
  }).sort((a, b) => a.note - b.note)[0] ?? null;
}
/** Celui qui choisit le préfère-t-il nettement à celui qui tient la place ? (Personne pour choisir : personne ne change.) */
export const prefereNettement = (soc: Societe, x: { pl: Place; note: number }, c: Candidat): boolean => !!placeDuChef(soc, x.pl)?.titulaire && notePour(soc, x.pl, c) >= x.note + V.remplacer.ecart;
/** Les places tenues que l'ardoise montre au joueur (il peut se proposer) : une par rôle où l'on peut être remplacé. */
export function placesTenues(soc: Societe, habitants: Habitant[], royaume: string, jour: number): Annonce[] {
  if (royaume === soc.joueur?.place?.place.royaume && V.remplacer.roles.includes(soc.joueur.place.place.role)) return [];
  return V.remplacer.roles.flatMap((role): Annonce[] => {
    if (annonces(soc, royaume).some((a) => a.place?.role === role)) return [];
    const x = leMoinsBienVu(soc, habitants, role, royaume, jour), h = habitants.find((o) => o.p.id === x?.pl.titulaire);
    return x && h && !choisitLeJoueur(soc, x.pl) ? [{ sorte: 'place', royaume, prix: 0, place: x.pl, exige: role === 'garde' ? 'une arme' : undefined, tenue: nom(h), texte: `${NOMS_ROLES[role]}, tenue par ${nom(h)}` }] : [];
  });
}
/** On lui retire sa place (remplacé, ou renvoyé par le joueur roi ou capitaine) : il en veut à celui qui l'a décidé. */
export function perdreSaPlace(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, pl: Place, texte: string): void {
  const chef = quiChoisit(habitants, pl), leChef = chef ? personne(chef) : choisitLeJoueur(soc, pl) && soc.joueur ? leJoueur(soc.joueur) : null;
  if (pl.titulaire === 'joueur' && soc.joueur) {
    quitterLeRole(soc.joueur.fiche.traits, pl.role);
    pl.titulaire = null; pl.libreDepuis = lireHeure(horloge).jour; soc.joueur.place = null;
    soc.evenementsJoueur.push(texte); noter(soc, horloge, texte);
    return;
  }
  const h = habitants.find((x) => x.p.id === pl.titulaire);
  if (!h) return;
  quitterSaPlace(soc, habitants, eco, horloge, h, texte);
  if (leChef) acte(soc.relations, personne(h), leChef, -REGLAGES.relations.livrer, `${il(h.p)} a perdu sa place`, 'livrer');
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
    const peut = (c: Habitant, role: string) => role !== 'garde' || (ageDe(c, horloge) >= V.ageGarde && (compter(c.fiche.sac, 'arme') > 0 || armeALArmurerie(eco, royaume)));
    for (const a of annonces(soc, royaume, lireHeure(horloge).jour).filter((x) => x.sorte === 'place' && !x.condition && !choisitLeJoueur(soc, x.place!))) {
      // Décidé : on peut prendre une annonce qui rapporte nettement plus que sa place (un paysan devient garde) ; seulement celui
      // qui est venu lire l'ardoise ce matin (rien à distance : il gagne peu, il est passé à la louée).
      const attendu = revenuDe(habitants, a.place!.role, royaume), envieux = envieuxPour(a.place!.role);
      // Le choix entre candidats (décidé) : traits et appréciation de celui qui choisit, un peu de hasard quand ils se valent.
      const choix = choisir(soc, habitants, a.place!, [...presents, ...envieux].filter((c) => c.fiche.bourse >= a.prix + (a.place!.role === 'marchand' ? V.capitalMarchand : 0) && peut(c, a.place!.role)));
      if (!choix) continue;
      const h = choix.h;
      // Il paie l'intendant, sur place (rien à distance) : sans lui, pas de vente ce jour-là.
      if (!payerALaLouee(soc, habitants, eco, horloge, royaume, a.prix, h, a.texte)) { noter(soc, horloge, `à la louée (${ref}), ${nom(h)} voulait ${a.texte} : l'intendant n'est pas là pour encaisser`); continue; }
      // Sans épée, la recrue ira en prendre une à l'armurerie de la caserne (comme un garde dont l'épée a cassé).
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
    for (const role of V.remplacer.roles) {
      const x = leMoinsBienVu(soc, habitants, role, royaume, jour);
      if (!x || choisitLeJoueur(soc, x.pl)) continue;
      const h = [...presents, ...envieuxPour(role)].filter((c) => peut(c, role) && prefereNettement(soc, x, c)).sort((c, d) => notePour(soc, x.pl, d) - notePour(soc, x.pl, c))[0];
      if (!h) continue;
      const chef = quiChoisit(habitants, x.pl)!, perdu = x.pl.titulaire === 'joueur' ? null : habitants.find((o) => o.p.id === x.pl.titulaire);
      perdreSaPlace(soc, habitants, eco, horloge, x.pl, perdu ? `${nom(perdu)} perd sa place (${role}, ${royaume}) : ${chef.p.prenom} lui préfère ${nom(h)}` : `${chef.p.prenom} donne ta place (${NOMS_ROLES[role]}) à ${nom(h)} : on te préfère quelqu'un d'autre.`);
      const avant = soc.places.find((p) => p.titulaire === h.p.id);
      if (avant) { avant.titulaire = null; avant.libreDepuis = jour; }
      if (presents.includes(h)) presents.splice(presents.indexOf(h), 1);
      prendrePlace(soc, eco, habitants, h, x.pl);
      soc.stats.remplaces = (soc.stats.remplaces ?? 0) + 1;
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
  const libres = (r: string) => annonces(soc, r).filter((a) => a.sorte === 'place' && !a.condition && !a.exige).length;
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
