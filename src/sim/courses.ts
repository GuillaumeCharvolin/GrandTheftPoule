// Les courses d'un PNJ (sorti d'economie.ts au ménage, déc. 2026) : quand en créer une (vendre sa récolte, se ravitailler, livrer au
// marché, chercher un héritage, un outil, une épée, vendre ce qui encombre, acheter à manger, demander à manger), puis la faire, sur place.
// L'économie : récolter, vendre, cuisiner, manger, la paie, l'impôt, la poule, les prix du jour.
// S3 (ressources, recettes), S4 (paliers, sacs), S6 (faim, forme), S7 (l'œuf d'or, les prix par royaume, en trichant).
import { pronom } from './mots';
import { porteUneEpee } from './capacites';
import { aUnRoi, COMPTOIR } from './lieux';
import { suivre, type Intention } from './cerveau';
import type { Pt } from './geo';
import type { Habitant } from './habitants';

import { present } from './presence';
import { prendre, type Depot } from './depots';
import { ajouter, compter, meilleurRepas, OUTILS, PALIER_OUTIL, OBJETS, place, placeEnGardantUneCase, repasDansLeSac, retirer, type IdObjet } from './objets';
import { REGLAGES } from './reglages';
import { PRIX_BASE, recolteDe } from './production';
import { a as aLeTrait } from './traits';

import { dans } from './temps';
import { acheterA, armurerieDe, besoinDe, compte, dist, ouverte, permis, prixVente, ROYAUME_DE, vendreA, type Boutique, type Economie, type Royaume } from './economie';
const PL = REGLAGES.plages;
const E = REGLAGES.economie;

export interface Course {
  but: 'vendre' | 'acheter' | 'ravitailler' | 'outil' | 'livrer' | 'demander' | 'armurerie' | 'recuperer' | 'materiaux'; boutique: Boutique; quoi: IdObjet[]; raison: string; activite: string;
  /** Combien en acheter (les matières d'un chantier). */
  combien?: number;
  /** Demander à manger : à qui, et où on l'a vu ; aller chercher son héritage : le dépôt. */
  qui?: Habitant; vers?: Pt; depot?: Depot;
}
/** Où va une course (une boutique, ou quelqu'un). */
export const butDe = (c: Course): Pt => c.vers ?? c.boutique.point;

/** Ce qu'on porte pour un autre (une commande à livrer, les matières d'un chantier) : on ne le vend pas, on ne le range pas. */
export const pourUnAutre = (h: Habitant, id: IdObjet): boolean => id === h.vie.commande?.objet || (h.vie.chantier?.rapporte[id] ?? 0) > 0;

/** Les courses : quand les créer (une mission, qui passe avant la journée). */
export function prevoirCourses(eco: Economie, h: Habitant, heure: number, jour: number, habitants: Habitant[], t: number): void {
  const e = h.eco, p = h.p, il = pronom(p), roy = ROYAUME_DE(h);
  if (e.course || h.fiche.mort) return;
  const recolte = recolteDe(h);
  // Vendre sa récolte : en fin de journée de travail, ou quand le sac est plein.
  const aVendre = recolte.filter((id) => compter(h.fiche.sac, id) > 0 && !pourUnAutre(h, id));
  const plein = recolte.some((id) => placeEnGardantUneCase(h.fiche.sac, id) === 0);
  // (s'il lui en reste après une boutique, il va à la suivante, le même soir : décidé après les tests de la V1)
  if (e.venduLe !== jour) e.venduChez = [];
  if (aVendre.length && (plein || dans(PL.vendre, heure))) {
    const r: Royaume = p.role === 'bandit' ? COMPTOIR : roy;
    // Ceux du comptoir (hors des royaumes, sauf les bandits) vendent au plus proche, où qu'il soit.
    const ici = (b: Boutique) => b.royaume === r || (roy === COMPTOIR && p.role !== 'bandit');
    const acheteurs = eco.boutiques.filter((b) => ici(b) && permis(eco, h, b) && ouverte(b) && b.caisse >= 1 && !e.venduChez.includes(b.id)
      && aVendre.some((id) => b.achete.includes(id) && (b.marche || (b.stock[id] ?? 0) < besoinDe(b, id))));
    acheteurs.sort((a, b) => (a.marche ? 1 : 0) - (b.marche ? 1 : 0) || dist(h, a.point) - dist(h, b.point));
    const b = acheteurs[0];
    if (b) {
      const quoi = aVendre.map((id) => OBJETS[id].nom).join(', ');
      e.course = { but: 'vendre', boutique: b, quoi: aVendre, activite: `va vendre (${b.nom})`,
        raison: `Quand ${plein ? `son sac est plein` : 'sa journée de travail finit'} · Si ${il} a de quoi vendre (${quoi}) · Alors ${il} va le vendre (${b.nom})` };
      e.venduLe = jour; e.venduChez.push(b.id);
      return;
    }
  }
  // Se ravitailler : le matin, un tenancier va chercher ce qui manque à sa boutique.
  const sienne = eco.boutiques.find((b) => !b.marche && b.tenanciers[0] === h);
  if (sienne && dans(PL.seRavitailler, heure) && e.ravitailleLe !== jour) {
    e.ravitailleLe = jour;
    const manque = sienne.achete.filter((id) => (sienne.stock[id] ?? 0) < Math.min(15, besoinDe(sienne, id)));
    const source = eco.boutiques.filter((b) => b !== sienne && b.royaume === sienne.royaume && ouverte(b) && manque.some((id) => b.vend.includes(id) && (b.stock[id] ?? 0) > 0));
    source.sort((a, b) => dist(h, a.point) - dist(h, b.point));
    // Sinon (personne n'en vend dans le royaume) : la boutique l'écrit sur l'ardoise (décidé : une commande est le « Sinon » d'une décision).
    for (const id of manque) if (!eco.boutiques.some((b) => b !== sienne && b.royaume === sienne.royaume && b.vend.includes(id) && (b.stock[id] ?? 0) > 0)) eco.besoins.push({ boutique: sienne, objet: id });
    if (manque.length && source[0] && sienne.caisse >= E.journee) {
      e.course = { but: 'ravitailler', boutique: source[0], quoi: manque, activite: `se ravitaille (${source[0].nom})`,
        raison: `Quand c'est le matin · Si ${sienne.nom} manque de ${manque.map((id) => OBJETS[id].nom).join(', ')} · Alors ${il} va en acheter (${source[0].nom})` };
      return;
    }
  }
  // Livrer le surplus au marché : l'après-midi, un tenancier y porte ce que sa boutique a trop fabriqué.
  const fabrique = eco.boutiques.find((b) => !b.marche && b.tenanciers[b.tenanciers.length - 1] === h && b.recettes.length);
  if (fabrique && dans(PL.livrerAuMarche, heure) && e.livreLe !== jour) {
    e.livreLe = jour;
    const marche = eco.boutiques.find((b) => b.marche && b.royaume === fabrique.royaume);
    const surplus = fabrique.recettes.map((r) => r.sortie).filter((id) => (fabrique.stock[id] ?? 0) >= 0.6 * fabrique.recettes.find((r) => r.sortie === id)!.plafond);
    if (marche && surplus.length && marche.caisse >= E.journee * 2) {
      for (const id of surplus) { const n = Math.min(Math.floor((fabrique.stock[id] ?? 0) / 2), place(h.fiche.sac, id)); fabrique.stock[id]! -= n; ajouter(h.fiche.sac, id, n); }
      e.course = { but: 'livrer', boutique: marche, quoi: surplus, activite: `livre au marché (${fabrique.nom})`,
        raison: `Quand c'est l'après-midi · Si ${fabrique.nom} a trop de ${surplus.map((id) => OBJETS[id].nom).join(', ')} · Alors ${il} en porte au marché` };
      e.livraisonPour = fabrique;
      return;
    }
  }
  // Ce qui est à lui (une tombe : un héritage) : il va le chercher quand il a le temps (après le travail ; le journalier, quand il veut).
  const sien = eco.depots.liste.find((d) => d.sorte === 'tombe' && d.proprietaire === p.id);
  if (sien && (dans(PL.recupererLeSoir, heure) || (p.role === 'journalier' && dans(PL.recupererJournalier, heure)))) {
    e.course = { but: 'recuperer', boutique: undefined as unknown as Boutique, depot: sien, vers: sien.point, quoi: [], activite: `va chercher ce qui lui revient (${sien.nom})`, raison: `Quand ${il} a le temps · Si quelque chose lui revient (${sien.nom}) · Alors ${il} va le chercher` };
    return;
  }
  // L'outil (décidé : il s'use, puis on travaille à la main) : en racheter un quand il est cassé ; et, avec de l'épargne, en prendre un meilleur.
  if (recolte.length && p.role !== 'journalier' && e.outil.palier < 3 && dans(PL.acheterUnOutil, heure)) {
    const casse = e.outil.palier === 0;
    const marge = (id: IdObjet, b: Boutique) => (casse ? prixVente(eco, b, id) : prixVente(eco, b, id) * (aLeTrait(h.fiche.traits, 'économe') ? 2 : aLeTrait(h.fiche.traits, 'dépensier') ? 5 : 3));
    const offres = (ici: (b: Boutique) => boolean) => eco.boutiques.filter((b) => ici(b) && permis(eco, h, b) && ouverte(b)).flatMap((b) => OUTILS.filter((id) => (b.stock[id] ?? 0) > 0 && PALIER_OUTIL[id]! > e.outil.palier && h.fiche.bourse >= marge(id, b)).map((id) => ({ b, id })));
    // Dans son royaume d'abord ; sinon, là où il y en a (décidé : les outils se fabriquent dans les plaines).
    let o = offres((b) => b.royaume === roy);
    if (!o.length && casse) o = offres((b) => aUnRoi(b.royaume));
    o.sort((x, y) => PALIER_OUTIL[y.id]! - PALIER_OUTIL[x.id]! || dist(h, x.b.point) - dist(h, y.b.point));
    if (o[0]) {
      const { b, id } = o[0];
      e.course = { but: 'outil', boutique: b, quoi: [id], activite: `va acheter un ${OBJETS[id].nom} (${b.nom})`,
        raison: casse ? `Quand ${il} travaille à la main · Si ${il} a de quoi payer · Alors ${il} va acheter un outil (${b.nom})`
          : `Quand ${il} a de l'épargne · Si un meilleur outil est en vente · Alors ${il} va l'acheter (${OBJETS[id].nom})` };
      return;
    }
  }
  // Le garde sans épée (la sienne a cassé) va en prendre une à l'armurerie de sa caserne (V2, décidé), s'il y en a.
  const arm = porteUneEpee(p) && compter(h.fiche.sac, 'arme') === 0 ? armurerieDe(eco, roy) : undefined;
  if (arm && (arm.stock.arme ?? 0) > 0 && dans(PL.armurerie, heure)) {
    e.course = { but: 'armurerie', boutique: arm, quoi: ['arme'], activite: `va prendre une épée (${arm.nom})`, raison: `Quand son épée a cassé · Si l'armurerie en a · Alors ${il} va en prendre une` };
    return;
  }
  // Une arme (v0.8, décidé : il faut une arme pour entrer dans la garde) : le journalier adulte qui voit le capitaine recruter va s'en acheter une.
  if (p.role === 'journalier' && eco.gardeRecrute.has(roy) && compter(h.fiche.sac, 'arme') === 0 && dans(PL.acheterUnOutil, heure) && h.fiche.bourse >= (PRIX_BASE.arme ?? 0) * 2) {
    const v = eco.boutiques.filter((b) => aUnRoi(b.royaume) && (b.stock.arme ?? 0) > 0 && h.fiche.bourse >= prixVente(eco, b, 'arme') + E.journee * 2).sort((a, b) => dist(h, a.point) - dist(h, b.point));
    if (v[0]) {
      e.course = { but: 'outil', boutique: v[0], quoi: ['arme'], activite: `va acheter une épée (${v[0].nom})`, raison: `Quand le capitaine recrute · Si ${il} n'a pas d'arme et de quoi payer · Alors ${il} va en acheter une (${v[0].nom})` };
      return;
    }
  }
  // Le sac presque plein de choses qui ne servent pas (un héritage, une marchandise) : aller les vendre au marché (v0.8 ; sinon on ne peut plus acheter à manger).
  const libres = h.fiche.sac.cases.filter((c) => !c).length;
  const encombre = [...new Set(h.fiche.sac.cases.filter((c) => c && OBJETS[c.id].sorte !== 'nourriture' && c.id !== 'arme' && !recolte.includes(c.id) && !pourUnAutre(h, c.id) && p.role !== 'marchand').map((c) => c!.id))];
  // (Et quand on manque d'argent, on vend ce qui ne sert pas : un héritage, ce qu'on a repris dans son coffre.)
  if ((libres <= 1 || h.fiche.bourse < E.journee) && encombre.length && dans(PL.vendreLEncombrant, heure)) {
    // (Pas un étal où l'on est déjà allé aujourd'hui : après les tests de la V2, un marchand qui n'achetait rien voyait revenir
    // les mêmes centaines de fois par jour.)
    const marche = eco.boutiques.filter((b) => b.marche && (b.royaume === roy || roy === COMPTOIR) && b.caisse > 0 && !e.venduChez.includes(b.id)).sort((a, b) => dist(h, a.point) - dist(h, b.point))[0];
    if (marche) {
      e.venduLe = jour; e.venduChez.push(marche.id);
      e.course = { but: 'vendre', boutique: marche, quoi: encombre, activite: `va vendre ce qui l'encombre (${marche.nom})`, raison: `Quand son sac est plein · Si ${il} porte des choses qui ne lui servent pas · Alors ${il} va les vendre (${marche.nom})` };
      return;
    }
  }
  // Acheter à manger : après le travail, si les réserves baissent (décidé : on achète sa nourriture chez le cuisinier).
  const urgence = h.fiche.faim < E.urgence && !meilleurRepas(h.fiche.sac) && dans(PL.acheterAManger, heure);
  // Le cuisinier ne court pas acheter à manger : il mange ce qu'il fabrique (et il reste à son fourneau)… tant qu'il en reste.
  // (Celui qui tient une boutique où il y a à manger y mange sur le stock, s'il y est : il n'y « achète » pas ; règle générale, après les
  // tests de déc. 2026 : un tavernier quittait son comptoir pour aller acheter à manger… dans sa taverne, qu'il fermait en partant.)
  const cuisinier = eco.boutiques.some((b) => !b.marche && b.tenanciers.includes(h) && b.vend.some((id) => OBJETS[id].nourrit && id !== 'biere' && (b.stock[id] ?? 0) > 0));
  if (!cuisinier && (urgence || (dans(PL.provisionsDuSoir, heure) && e.achatLe !== jour && repasDansLeSac(h.fiche.sac) < E.reserveRepas + (aLeTrait(h.fiche.traits, 'a connu la faim') ? REGLAGES.traits.reserveFaim : 0)))) {
    e.achatLe = jour;
    // La boutique la plus proche qui a de quoi manger : dans son royaume, ou tout près (en voyage, on mange où l'on est).
    // (Une boutique où quelqu'un tient le stand : après les tests de la V2, on achetait à des étals que personne ne tenait.)
    const vendeurs = eco.boutiques.filter((b) => !b.tenanciers.includes(h) && ((p.role === 'bandit' ? b.royaume === COMPTOIR : b.royaume === roy || roy === COMPTOIR) || dist(h, b.point) < E.procheAilleurs)
      && ouverte(b) && b.vend.some((id) => OBJETS[id].nourrit && id !== 'biere' && (b.stock[id] ?? 0) > 0));
    // Sinon (plus rien à manger chez soi, et la faim presse) : la boutique la plus proche qui en a, où qu'elle soit.
    if (!vendeurs.length && urgence) vendeurs.push(...eco.boutiques.filter((b) => !b.tenanciers.includes(h) && (p.role === 'bandit' ? b.royaume === COMPTOIR : permis(eco, h, b)) && ouverte(b) && b.vend.some((id) => OBJETS[id].nourrit && id !== 'biere' && (b.stock[id] ?? 0) > 0)));
    vendeurs.sort((a, b) => dist(h, a.point) + (a.marche ? 2 : 0) - dist(h, b.point) - (b.marche ? 2 : 0));
    const b = vendeurs.find((b) => h.fiche.bourse >= Math.min(...b.vend.filter((id) => (b.stock[id] ?? 0) > 0 && OBJETS[id].nourrit).map((id) => prixVente(eco, b, id))));
    if (b) {
      e.course = { but: 'acheter', boutique: b, quoi: [], activite: `va acheter à manger (${b.nom})`,
        raison: urgence ? `Quand ${il} a faim · Si ${il} n'a plus rien à manger · Alors ${il} va en acheter (${b.nom})`
          : `Quand sa journée finit · Si ${il} n'a presque plus rien à manger · Alors ${il} va en acheter (${b.nom})` };
      return;
    }
  }
  // Plus rien à manger, ni de quoi en acheter : demander à quelqu'un qui l'apprécie (décidé après les tests de la V1 ;
  // c'est ainsi qu'un enfant mange chez ses parents, sans règle à part). Une fois par heure au plus.
  const quand = jour * 24 + Math.floor(heure);
  if (urgence && eco.avis && e.demandeLe !== quand) {
    e.demandeLe = quand;
    const ami = REGLAGES.relations.paliers.ami;
    const qui = habitants.filter((o) => o !== h && present(o, t) && repasDansLeSac(o.fiche.sac) >= 2 && eco.avis!(o, h) >= ami)
      .sort((a, b) => eco.avis!(b, h) - eco.avis!(a, h) || dist(h, [a.x, a.y]) - dist(h, [b.x, b.y]))[0];
    if (qui) e.course = { but: 'demander', boutique: undefined as unknown as Boutique, qui, vers: [qui.x, qui.y], quoi: [], activite: `va demander à manger (${qui.p.prenom})`,
      raison: `Quand ${il} a faim · Si ${il} n'a plus rien, ni de quoi en acheter · Alors ${il} va demander à manger à ${qui.p.prenom}, qui l'apprécie` };
  }
}

/** Le repas qu'on peut donner à qui a faim (décidé : on ne donne que ce qu'on a en plus du sien) ; la même règle pour le joueur qui demande. */
export function repasEnTrop(o: Habitant): IdObjet | null {
  const id = meilleurRepas(o.fiche.sac);
  return id && repasDansLeSac(o.fiche.sac) >= 2 ? id : null;
}

/** Faire la course, une fois arrivé. */
export function faireCourse(eco: Economie, h: Habitant): void {
  const e = h.eco, c = e.course!, b = c.boutique;
  // Personne au stand (il est parti depuis) : on ne commerce pas avec une boutique vide ; on en cherchera une autre.
  if (['acheter', 'vendre', 'ravitailler', 'outil', 'materiaux'].includes(c.but) && b && !b.armurerie && !ouverte(b)) {
    if (c.but === 'acheter') e.achatLe = -1;
    if (c.but === 'vendre' && !e.venduChez.includes(b.id)) e.venduChez.push(b.id);
    e.course = null;
    return;
  }
  if (c.but === 'demander' && c.qui) {
    // Il donne un repas, s'il lui en reste plus que le sien (décidé : on ne donne que ce qu'on a en plus).
    const id = repasEnTrop(c.qui);
    if (id) { retirer(c.qui.fiche.sac, id, 1); ajouter(h.fiche.sac, id, 1); compte(eco, 'repas donnés', 1); eco.apresDon?.(c.qui, h); }
  }
  else if (c.but === 'recuperer' && c.depot) {
    prendre(eco.depots, c.depot, h.fiche.sac, h.fiche);
    // Un outil meilleur que le sien : il le prend en main.
    for (const id of OUTILS) if (compter(h.fiche.sac, id) > 0 && PALIER_OUTIL[id]! > e.outil.palier) { retirer(h.fiche.sac, id, 1); e.outil = { palier: PALIER_OUTIL[id]!, usure: E.dureeOutil[PALIER_OUTIL[id]!] }; }
  }
  else if (c.but === 'materiaux' && h.vie.chantier) {
    // Les matières d'un chantier : achetées avec l'argent de sa caisse, que l'ouvrier porte ; il les rapporte (et le reste de l'argent).
    const porte = { bourse: h.vie.chantier.porte };
    const v = h.vie.chantier;
    for (const id of c.quoi) { const n = acheterA(eco, b, h.fiche.sac, porte, id, c.combien ?? 1); if (n) v.rapporte[id] = (v.rapporte[id] ?? 0) + n; }
    v.porte = porte.bourse;
  }
  else if (c.but === 'armurerie') { if ((b.stock.arme ?? 0) > 0 && compter(h.fiche.sac, 'arme') === 0) { b.stock.arme! -= 1; ajouter(h.fiche.sac, 'arme', 1); h.fiche.arme = E.dureeArme; } }
  else if (c.but === 'vendre') for (const id of c.quoi) vendreA(eco, b, h.fiche.sac, h.fiche, id, compter(h.fiche.sac, id), e);
  else if (c.but === 'livrer' && e.livraisonPour) {
    // L'argent va à la boutique ; ce que le marché ne prend pas y retourne.
    const caisse = { bourse: 0 };
    for (const id of c.quoi) { vendreA(eco, b, h.fiche.sac, caisse, id, compter(h.fiche.sac, id)); const reste = retirer(h.fiche.sac, id, compter(h.fiche.sac, id)); e.livraisonPour.stock[id] = (e.livraisonPour.stock[id] ?? 0) + reste; }
    e.livraisonPour.caisse += caisse.bourse; e.livraisonPour = null;
  }
  else if (c.but === 'outil') {
    const id = c.quoi[0] ?? 'outil', p = PALIER_OUTIL[id];
    // L'outil se prend en main tout de suite (l'ancien, usé, est laissé) ; l'arme reste dans le sac.
    if (acheterA(eco, b, h.fiche.sac, h.fiche, id, 1) && p) { retirer(h.fiche.sac, id, 1); e.outil = { palier: p, usure: E.dureeOutil[p] }; }
  } else if (c.but === 'acheter') {
    // Le meilleur repas qu'on peut se payer, jusqu'à en avoir assez.
    const choix = b.vend.filter((id) => OBJETS[id].nourrit && id !== 'biere').sort((x, y) => OBJETS[y].nourrit! - OBJETS[x].nourrit!);
    let achete = 0;
    for (const id of choix) {
      const manque = E.achatRepas + (aLeTrait(h.fiche.traits, 'a connu la faim') ? REGLAGES.traits.reserveFaim : 0) - repasDansLeSac(h.fiche.sac);
      if (manque <= 0) break;
      achete += acheterA(eco, b, h.fiche.sac, h.fiche, id, manque);
    }
    // Plus rien ici (d'autres sont passés avant) : on ira ailleurs.
    if (!achete) e.achatLe = -1;
  } else if (c.but === 'ravitailler') {
    const sienne = eco.boutiques.find((x) => !x.marche && x.tenanciers[0] === h);
    if (sienne) for (const id of c.quoi) {
      if (!b.vend.includes(id)) continue;
      // La boutique paie (le tenancier porte l'argent et la marchandise).
      const porte = { bourse: Math.floor(Math.min(sienne.caisse * 0.6, E.journee * 25)) }; sienne.caisse -= porte.bourse;
      const n = acheterA(eco, b, h.fiche.sac, porte, id, 40);
      sienne.caisse += porte.bourse;
      if (n) { retirer(h.fiche.sac, id, n); sienne.stock[id] = (sienne.stock[id] ?? 0) + n; }
    }
  }
  e.course = null;
}


/** La course en cours devient l'intention (une mission passe avant la journée). */
export function intentionDeCourse(h: Habitant): Intention | null {
  const c = h.eco.course;
  if (!c) return null;
  return { sorte: 'course', ...(c.qui ? { suit: suivre(c.qui.p.id) } : {}), activite: c.activite, bulle: c.but === 'vendre' || c.but === 'livrer' ? '💰' : c.but === 'acheter' ? '🛒' : c.but === 'demander' ? '🙏' : '📦', raison: c.raison, vers: [butDe(c)], tournee: false };
}
