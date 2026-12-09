// Les familles (S12, S13) : la mort et l'héritage, les maisons à vendre, les enfants qui partent, les couples,
// les naissances, les lits de la taverne, les naufragés.
import { PNJ, type Pnj } from '../donnees';
import { rattacher, vendreA, type Economie } from '../economie';
import { hash, type Pt } from '../geo';
import { nouvelHabitant, nom, type Habitant } from '../habitants';
import { ajouter, meilleurRepas, OBJETS, place, repasDansLeSac, retirer } from '../objets';
import { REGLAGES } from '../reglages';
import { a as aLeTrait, ajouterTrait, traitsDeNaissance } from '../traits';
import { avisDe, connaitre, palier } from '../relations';
import { lireHeure, type Horloge } from '../temps';
import { V, type Societe, TAVERNES, NOMS_NAUFRAGES, jourDe, ageDe, vivants, il, maisonA, occupantsDe, estTaverne, noter, emmenager, personne, quiPeuventAgir } from './commun';
import { annonces } from './places';

/** Quand quelqu'un meurt · Alors ses œufs, ses affaires et sa maison vont au conjoint, sinon aux enfants, sinon au roi (décidé) ; sa place se libère. */
export function enterrer(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, h: Habitant): void {
  h.vie.enterre = true;
  const cause = h.vie.cause ?? 'faim';
  if (cause === 'vieillesse') soc.stats.vieillesse++; else if (cause === 'faim') soc.stats.faim++; else soc.stats.violence++;
  const conjoint = habitants.find((o) => !o.eco.mort && o.p.id === h.p.conjoint);
  const enfants = habitants.filter((o) => !o.eco.mort && o.p.parents?.includes(h.p.id)).sort((a, b) => a.vie.naissance - b.vie.naissance);
  const heritiers = conjoint ? [conjoint] : enfants;
  // Les œufs (aucun ne se perd : sans héritier, ils vont au trésor du royaume ; un bandit, à sa bande).
  const bourse = h.eco.bourse; h.eco.bourse = 0;
  if (heritiers.length) {
    const part = Math.floor(bourse / heritiers.length);
    heritiers.forEach((o, i) => { o.eco.bourse += part + (i === 0 ? bourse - part * heritiers.length : 0); });
  } else if (h.p.role === 'bandit') {
    const bande = habitants.find((o) => !o.eco.mort && o.p.role === 'bandit' && o.p.maison === h.p.maison);
    if (bande) bande.eco.bourse += bourse; else eco.tresors.hors += bourse;
  } else eco.tresors[h.p.royaume] += bourse;
  // Les affaires : la nourriture va dans le sac de l'héritier ; le reste est vendu au marché pour lui (v0.8 : sinon les sacs se remplissent
  // d'héritages et l'on ne peut plus acheter à manger).
  // Il ne tient plus rien (ses boutiques, son étal, replié : sa marchandise rejoint ses affaires).
  rattacher(eco, h);
  if (heritiers[0]) {
    const her = heritiers[0], marche = eco.boutiques.find((b) => b.marche && b.royaume === her.p.royaume) ?? eco.boutiques.find((b) => b.marche);
    for (const c of h.eco.sac.cases) {
      if (!c) continue;
      if (OBJETS[c.id].sorte === 'nourriture') ajouter(her.eco.sac, c.id, Math.min(c.n, place(her.eco.sac, c.id)));
      else if (marche) vendreA(eco, marche, h.eco.sac, her.eco, c.id, c.n);
    }
  }
  // L'outil aussi (décidé : les outils sont à la personne), s'il vaut mieux que le sien.
  if (heritiers[0] && h.eco.outil.palier > heritiers[0].eco.outil.palier) heritiers[0].eco.outil = { ...h.eco.outil };
  h.eco.outil = { palier: 0, usure: 0 };
  // Les maisons (décidé après les tests de la V1) : au conjoint ; sinon, chaque maison va à un enfant qui n'en a pas (celui qui y vit
  // d'abord, puis l'aîné) ; ce qui reste, à l'aîné ; sans héritier, au royaume, qui la revend.
  for (const m of soc.maisons.filter((x) => x.proprietaire === h.p.id)) {
    const sansMaison = heritiers.filter((o) => !maisonA(soc, o.p.id));
    const qui = conjoint ?? sansMaison.find((o) => o.p.maison === m.id) ?? sansMaison[0] ?? heritiers[0];
    if (qui) m.proprietaire = qui.p.id;
    else { m.proprietaire = null; m.aVendreDepuis = lireHeure(horloge).jour; noter(soc, horloge, `${m.nom} revient au royaume, qui la met en vente`); }
  }
  // La poule passe à l'héritier ; sinon, à qui prend la place (le nouveau roi), sinon au roi du royaume.
  if (eco.pouleChez === h.p.id) {
    const roi = habitants.find((o) => !o.eco.mort && o.p.role === 'noblesse' && o.p.grade === 'roi' && o.p.royaume === h.p.royaume && o !== h);
    const qui = heritiers[0] ?? habitants.find((o) => !o.eco.mort && o.p.role === 'noblesse' && o.p.grade === 'héritier' && o.p.royaume === h.p.royaume) ?? roi;
    if (qui) { eco.pouleChez = qui.p.id; noter(soc, horloge, `la poule passe à ${nom(qui)}`); }
    else { eco.pouleChez = `royaume:${h.p.royaume}`; noter(soc, horloge, `la poule reste au trésor (${h.p.royaume}) : personne pour la prendre`); }
  }
  if (conjoint) { conjoint.p.conjoint = undefined; ajouterTrait(conjoint.vie.traits, 'a perdu son conjoint'); }
  // Sa place se libère (le conjoint du roi n'est pas une place qu'on annonce : elle disparaît).
  const pl = soc.places.find((x) => x.titulaire === h.p.id);
  if (pl) { pl.ancien = h.p.id; pl.titulaire = null; pl.libreDepuis = lireHeure(horloge).jour; if (pl.role === 'noblesse' && pl.grade === 'conjoint') soc.places.splice(soc.places.indexOf(pl), 1); }
  noter(soc, horloge, `${nom(h)} est mort${h.p.genre === 'F' ? 'e' : ''} (${cause === 'vieillesse' ? 'de vieillesse' : cause === 'violence' ? 'de mort violente' : 'de faim'}, ${h.p.role}, ${Math.floor(ageDe(h, horloge))} ans)${heritiers.length ? ` ; ${heritiers.map(nom).join(', ')} hérite${heritiers.length > 1 ? 'nt' : ''}` : ''}`);
}

/** Quand une maison est à vendre · Si quelqu'un du royaume n'a pas de maison à soi et en a les moyens · Alors il l'achète (au trésor). */
export function maisonsAVendre(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  for (const a of annonces(soc, undefined, lireHeure(horloge).jour).filter((x) => x.sorte === 'maison')) {
    // L'économe se contente d'une petite réserve, le dépensier en veut une grosse (v0.7).
    const reserve = (h: Habitant) => REGLAGES.economie.paie * 5 * (aLeTrait(h.vie.traits, 'économe') ? 0.5 : aLeTrait(h.vie.traits, 'dépensier') ? 2 : 1);
    const acheteurs = vivants(habitants).filter((h) => h.p.royaume === a.royaume && h.p.role !== 'bandit' && !h.p.conjoint && !maisonA(soc, h.p.id)
      && ageDe(h, horloge) >= V.ageCouple && h.eco.bourse >= a.prix + reserve(h));
    acheteurs.sort((x, y) => y.eco.bourse - x.eco.bourse);
    const h = acheteurs[0];
    if (!h) continue;
    h.eco.bourse -= a.prix; eco.tresors[a.royaume] += a.prix;
    a.maison!.proprietaire = h.p.id;
    emmenager(soc, habitants, h, a.maison!.id);
    soc.stats.maisons++;
    noter(soc, horloge, `${nom(h)} achète ${a.maison!.nom} pour ${a.prix} œufs d'or (Quand une maison est à vendre · Si ${il(h)} n'a pas de maison à soi et en a les moyens · Alors ${il(h)} l'achète)`);
  }
}

/** Quand un enfant devient adulte · Si ses parents ont une maison vide · Alors elle est à lui (décidé : « gardée pour un enfant devenu adulte »). */
export function enfantsQuiPartent(soc: Societe, habitants: Habitant[], horloge: Horloge): void {
  for (const h of quiPeuventAgir(habitants, horloge.t)) {
    if (!h.p.parents?.length || maisonA(soc, h.p.id) || ageDe(h, horloge) < V.ageAdulte) continue;
    if (!h.p.parents.some((id) => habitants.find((o) => o.p.id === id && o.p.maison === h.p.maison))) continue;
    const vide = soc.maisons.find((m) => m.proprietaire && h.p.parents!.includes(m.proprietaire) && !m.fonction && occupantsDe(habitants, m.id).length === 0);
    if (!vide) continue;
    vide.proprietaire = h.p.id;
    emmenager(soc, habitants, h, vide.id);
    noter(soc, horloge, `${nom(h)}, devenu${h.p.genre === 'F' ? 'e' : ''} adulte, s'installe dans ${vide.nom} (la maison vide de ses parents)`);
  }
}

/** Le soir : deux personnes seules qui se côtoient, dont l'une a une maison, se mettent en couple (un peu de hasard ; décidé : la famille suit la maison). */
export function couples(soc: Societe, habitants: Habitant[], horloge: Horloge): void {
  const seuls = quiPeuventAgir(habitants, horloge.t).filter((h) => !h.p.conjoint && h.p.role !== 'bandit' && ageDe(h, horloge) >= V.ageCouple && ageDe(h, horloge) < V.ageMort - 5);
  const pris = new Set<Habitant>();
  for (const a of seuls) {
    const ma = maisonA(soc, a.p.id);
    if (!ma || pris.has(a)) continue; // journalier = pas de maison = pas de conjoint (c'est celui qui a la maison qui accueille)
    for (const b of seuls) {
      if (b === a || pris.has(b) || b.p.royaume !== a.p.royaume) continue;
      if (Math.abs(ageDe(a, horloge) - ageDe(b, horloge)) > 15) continue;
      if (a.p.parents?.some((x) => b.p.parents?.includes(x)) || a.p.parents?.includes(b.p.id) || b.p.parents?.includes(a.p.id)) continue;
      // Deux personnes qui s'apprécient assez (décidé), avec une part de hasard ; celui qui a perdu son conjoint s'y remet difficilement.
      const S = REGLAGES.relations.pourCouple, ab = avisDe(soc.relations, a.p.id, b.p.id), ba = avisDe(soc.relations, b.p.id, a.p.id);
      if (ab < S || ba < S) continue;
      const veuf = aLeTrait(a.vie.traits, 'a perdu son conjoint') || aLeTrait(b.vie.traits, 'a perdu son conjoint') ? REGLAGES.traits.veuf : 1;
      if (soc.hasard() >= V.coupleParJour * veuf) continue;
      // Ils vivent dans la meilleure des deux maisons ; l'autre reste vide (gardée, décidé : les couples ne vendent pas).
      const mb = maisonA(soc, b.p.id);
      const [hote, vient] = mb && mb.stade > ma.stade ? [b, a] : [a, b];
      const maison = maisonA(soc, hote.p.id)!;
      a.p.conjoint = b.p.id; b.p.conjoint = a.p.id;
      pris.add(a); pris.add(b);
      emmenager(soc, habitants, vient, maison.id);
      soc.stats.couples++;
      noter(soc, horloge, `${nom(a)} et ${nom(b)} se mettent en couple (${palier(Math.min(ab, ba))}s) ; ils vivent dans ${maison.nom}`);
      break;
    }
  }
}

/** Un couple dont la maison le permet a un enfant (décidé après les tests de la V1 : bois, un ; pierre, deux ; fer, trois ; il naît à 10 ans, journalier). */
export function naissances(soc: Societe, habitants: Habitant[], horloge: Horloge, jour: number): void {
  const fait = new Set<Habitant>();
  for (const a of vivants(habitants)) {
    const b = a.p.conjoint ? habitants.find((o) => o.p.id === a.p.conjoint && !o.eco.mort) : undefined;
    if (!b || fait.has(a) || fait.has(b) || a.p.maison !== b.p.maison) continue;
    fait.add(a); fait.add(b);
    const m = soc.maisons.find((x) => x.id === a.p.maison);
    if (!m) continue;
    const max = V.enfantsSelonStade[m.stade] ?? 0;
    // Les enfants « à la maison » : les jeunes (un grand qui n'a pas encore de maison à lui n'empêche pas d'en avoir un autre).
    const enfants = occupantsDe(habitants, m.id).filter((o) => (o.p.parents?.includes(a.p.id) || o.p.parents?.includes(b.p.id)) && ageDe(o, horloge) < V.ageAdulte).length;
    // Un enfant, si l'on a de quoi le nourrir (les œufs d'or du couple : de quoi nourrir tous les enfants quelques jours).
    if (enfants >= max || Math.min(ageDe(a, horloge), ageDe(b, horloge)) >= V.ageVieux) continue;
    if (a.eco.bourse + b.eco.bourse < (enfants + 1) * V.reservePourEnfant) continue;
    if (jour - Math.max(a.vie.derniereNaissance, b.vie.derniereNaissance) < V.entreDeuxEnfants) continue;
    if (soc.hasard() >= V.naissanceParJour) continue;
    a.vie.derniereNaissance = b.vie.derniereNaissance = jour;
    const genre: 'H' | 'F' = soc.hasard() < 0.5 ? 'H' : 'F';
    const prenoms = PNJ.filter((p) => p.genre === genre).map((p) => p.prenom);
    const p: Pnj = {
      id: `ne_${jour}_${a.p.id}`, prenom: prenoms[Math.floor(soc.hasard() * prenoms.length)], nom: a.p.nom, genre, age: V.ageNaissance,
      royaume: a.p.royaume, lieu: a.p.lieu, role: 'journalier', grade: null, maison: m.id, travail: null, parents: [a.p.id, b.p.id],
      richesse: a.p.richesse, oeufs: 0, outil: 0,
    };
    const rang = occupantsDe(habitants, m.id).length;
    const h = nouvelHabitant(p, soc.placeur, rang, jourDe(horloge) - V.ageNaissance * V.anneeEnJours, undefined, true, traitsDeNaissance(soc.hasard, [a, b].map((x) => ({ traits: x.vie.traits, role: x.p.role }))));
    h.vie.sansPlaceDepuis = jourDe(horloge);
    habitants.push(h);
    // Le cadeau de naissance (décidé après les tests de la V1) : les parents lui donnent l'épargne gardée pour lui, et un repas chacun ;
    // il peut vivre dès le premier jour. Et ils se connaissent (la famille).
    let don = V.reservePourEnfant;
    for (const x of [a, b]) { const k = Math.min(x.eco.bourse, Math.ceil(don / 2), don); x.eco.bourse -= k; h.eco.bourse += k; don -= k; }
    for (const x of [a, b]) { const k = Math.min(don, x.eco.bourse); x.eco.bourse -= k; h.eco.bourse += k; don -= k; }
    for (const x of [a, b]) { const id = meilleurRepas(x.eco.sac); if (id && repasDansLeSac(x.eco.sac) >= 2) { retirer(x.eco.sac, id, 1); ajouter(h.eco.sac, id, 1); } }
    for (const x of [a, b]) { connaitre(soc.relations, personne(x), personne(h)); connaitre(soc.relations, personne(h), personne(x)); }
    soc.stats.naissances++;
    noter(soc, horloge, `naissance : ${nom(h)}, enfant de ${nom(a)} et ${nom(b)} (${m.nom}, stade ${m.stade})`);
  }
}

/** La nuit, le journalier dort à la taverne : il paie son lit ; sinon il dort par terre (et se repose mal). */
export function lits(soc: Societe, habitants: Habitant[], eco: Economie, nuit: number, derniereHeure: boolean): void {
  for (const h of vivants(habitants)) {
    if (!estTaverne(h.p.maison) || h.p.role === 'tavernier' || h.vie.litLe === nuit) continue;
    // On paie son lit en y arrivant (après les tests de la V2 : rien à distance) ; qui n'y arrive pas, ou n'a pas de quoi, dort par terre.
    const tav = eco.boutiques.find((b) => b.id === h.p.maison);
    const auLit = Math.hypot(h.x - h.couchage[0], h.y - h.couchage[1]) < 1;
    if (tav && auLit && h.eco.bourse >= V.prixLit) { h.eco.bourse -= V.prixLit; tav.caisse += V.prixLit; h.vie.litLe = nuit; }
    else if (derniereHeure) { h.eco.forme = Math.max(0.3, h.eco.forme - 0.1); soc.stats.parTerre++; h.vie.litLe = nuit; }
  }
}

/** Les naufragés (décidé : rares) : quand l'île a bien plus de places libres que de journaliers, une barque s'échoue sur la plage. */
export function naufrages(soc: Societe, habitants: Habitant[], horloge: Horloge, jour: number): void {
  const libres = annonces(soc).filter((a) => a.sorte === 'place' && !a.condition && !a.exige).length;
  const journaliers = vivants(habitants).filter((h) => h.p.role === 'journalier' && ageDe(h, horloge) >= V.ageCouple).length;
  if (libres - journaliers < V.naufrages.ecart || jour - soc.dernierNaufrage < V.naufrages.joursEntre) return;
  soc.dernierNaufrage = jour;
  const n = soc.hasard() < 0.5 ? 1 : 2, venus: string[] = [];
  for (let k = 0; k < n; k++) {
    const genre: 'H' | 'F' = soc.hasard() < 0.5 ? 'H' : 'F';
    const prenoms = PNJ.filter((p) => p.genre === genre).map((p) => p.prenom);
    const age = 18 + Math.floor(soc.hasard() * 12);
    const p: Pnj = {
      id: `naufrage_${jour}_${k}`, prenom: prenoms[Math.floor(soc.hasard() * prenoms.length)], nom: NOMS_NAUFRAGES[Math.floor(soc.hasard() * NOMS_NAUFRAGES.length)],
      genre, age, royaume: 'plaines', lieu: 'ville', role: 'journalier', grade: null, maison: TAVERNES.plaines, travail: null, richesse: 'pauvre', oeufs: 0, outil: 0,
    };
    const ou: Pt = [soc.plage[0] + (hash(jour, k) - 0.5) * 0.6, soc.plage[1]];
    const h = nouvelHabitant(p, soc.placeur, occupantsDe(habitants, p.maison).length, jourDe(horloge) - age * V.anneeEnJours, soc.placeur.praticable(ou, 3), true, traitsDeNaissance(soc.hasard));
    h.vie.sansPlaceDepuis = jour;
    habitants.push(h);
    venus.push(nom(h));
  }
  soc.stats.naufrages += n;
  noter(soc, horloge, `une barque s'échoue sur la plage : ${venus.join(' et ')} (Quand l'île a ${libres} places libres pour ${journaliers} journaliers · Alors des naufragés arrivent)`);
}
