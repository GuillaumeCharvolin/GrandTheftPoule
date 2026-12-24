// Les contenants (l'audit du jeu, déc. 2026) : une seule façon d'ouvrir ce qui garde des objets et de l'or, sur place — le coffre d'une
// maison, une réserve (le trésor, la caisse d'une boutique, l'armurerie), son étal, le coffre des saisies, une tombe. On choisit ce qu'on
// prend et ce qu'on pose (avant : E rangeait tout sauf la nourriture, ou reprenait tout ; prendre dans le trésor, pour le roi, était un vol).
// Ce qui n'est pas à soi (`propriete.ts`), on ne peut qu'y prendre : c'est un vol, si on le voit (un seul crime par visite).
import { estGarde } from './capacites';
import type { Depot } from './depots';
import type { Pt } from './geo';
import type { Monde } from './monde';
import type { Reserve } from './reserves';
import { ajouter, compter, OBJETS, place, retirer, type IdObjet } from './objets';
import { coffreCommunDe, partDe, prendreSaPart, ROYAUME_DE, venteDans, type Boutique } from './economie';
import { enTropSur } from './garder';
import { pnjVoit } from './vue';
import { crime } from './loi';
import { aLaCharge, aMoi, saBoutique } from './propriete';
import { REGLAGES } from './reglages';
import { pluriel, pronom } from './mots';
import { peutAgir, type Habitant } from './habitants';
import { reagir } from './cerveau';
import { unVolDePlus } from './traits';
import { acte } from './relations';
import { maisonA, personne } from './societe';
import { coutDAgrandir, faireAgrandir, peutGrandir } from './societe/pouvoir';
import { moi, replierSonEtal } from './joueur';
import { PRIX_BASE } from './production';

export interface Contenant {
  /** Ce qui l'identifie (une visite = un seul crime). */
  cle: string; nom: string; point: Pt;
  /** Y prendre n'est pas un vol. */
  aMoi: boolean;
  /** On peut y poser (ce qui est à soi, et qui garde des objets : pas une tombe). */
  poser: boolean;
  /** On peut y poser de l'or (un étal : non, sa caisse est ta bourse). */
  poserOr: boolean;
  /** Un vol réveille un dormeur tout près (un coffre, une réserve). */
  bruit: number;
  /** Ce qu'on y voit et qu'on peut y prendre (quelqu'un à qui l'on donne : rien ; le voler, c'est V, de dos). */
  ouvert?: boolean;
  /** Le coffre commun où l'on compte tes heures (décidé, 24/12) : ta part, que tu peux prendre ; au-delà, l'or est aux autres (`orDesAutres` :
   *  y prendre est un vol, même là où le stock est aussi à toi : ta boutique, ta bande). */
  part?: { oeufs: () => number; heures: () => number; prendre: () => string };
  orDesAutres?: boolean;
  /** Ce que dit le panneau, s'il le faut (donner à quelqu'un). */
  explication?: string;
  /** Après qu'on y a posé quelque chose (donner : il s'en souvient). */
  apresPose?: (quoi: string, valeur: number) => void;
  /** Ce qu'il vend (quelqu'un, de la main à la main) : on y prend en payant ce prix, et ce n'est pas un vol. */
  prix?: (id: IdObjet) => number;
  /** Un vol qui ne regarde pas la garde (le coffre d'une bande) : ce que font ceux qui l'ont vu ; rend si on l'a vu. */
  volVu?: () => boolean;
  /** Après y avoir pris quelque chose (sa valeur). */
  apresPrise?: (valeur: number) => void;
  /** Le don va à quelqu'un (pas à un coffre). */
  don?: boolean;
  /** Après un achat (il s'en souvient). */
  apresAchat?: () => void;
  objets(): [IdObjet, number][];
  oeufs(): number;
  sortir(id: IdObjet | 'oeufs', n: number): number;
  entrer(id: IdObjet | 'oeufs', n: number): number;
  /** Son étal : le replier (tout dans son sac), pour le poser ailleurs. */
  replier?: () => string;
  /** Le coffre de sa maison : la faire agrandir (null : elle ne peut plus grandir). */
  agrandir?: () => { prix: number; raison: string | null; faire: () => string } | null;
}

/** Agrandir sa maison, chez soi, au coffre (décidé, 24/12 : « exactement comme un PNJ ») : son prix, et ce qui l'empêche. */
function agrandirChezSoi(m: Monde, d: Depot): Contenant['agrandir'] {
  const ma = maisonA(m.societe, 'joueur');
  if (d.sorte !== 'coffre' || !ma || ma.fonction || d.maison !== ma.id) return undefined;
  return () => {
    if (ma.stade >= 3) return null;
    const prix = coutDAgrandir(m.economie, ma);
    const raison = !peutGrandir(m.societe, ma) ? 'le chantier est en cours, devant ta porte' : m.joueur.fiche.bourse < prix ? `il te manque ${prix - m.joueur.fiche.bourse} œufs d'or` : null;
    return { prix, raison, faire: () => { if (raison) return `Impossible : ${raison}.`; faireAgrandir(m.societe, m.economie, m.horloge, ma, 'joueur', m.joueur.fiche); return `🔨 Le chantier s'ouvre devant ta porte (${prix} œufs d'or dans sa caisse) : il embauchera à la louée.`; } };
  };
}
/** Un dépôt (un coffre de maison, les saisies, une tombe). */
export function deDepot(m: Monde, d: Depot): Contenant {
  const amoi = aMoi(m, d.proprietaire, 'saisies');
  return {
    agrandir: agrandirChezSoi(m, d),
    cle: `depot:${d.n}`, nom: d.proprietaire === 'joueur' && d.sorte === 'coffre' ? 'ton coffre' : d.nom, point: d.point,
    aMoi: amoi, poser: amoi && d.sorte === 'coffre', poserOr: amoi && d.sorte === 'coffre', bruit: d.sorte === 'coffre' ? REGLAGES.loi.reveil : 0,
    objets: () => d.sac.cases.filter((c): c is NonNullable<typeof c> => !!c).map((c) => [c.id, c.n] as [IdObjet, number]),
    oeufs: () => d.bourse,
    sortir: (id, n) => { if (id === 'oeufs') { const k = Math.min(n, d.bourse); d.bourse -= k; return k; } return retirer(d.sac, id, n); },
    entrer: (id, n) => { if (id === 'oeufs') { d.bourse += n; return n; } return ajouter(d.sac, id, Math.min(n, place(d.sac, id))); },
  };
}

/** Un stock et une caisse (une boutique, l'armurerie, son étal). */
function deStock(b: Boutique, base: Omit<Contenant, 'objets' | 'oeufs' | 'sortir' | 'entrer'>): Contenant {
  return {
    ...base,
    objets: () => (Object.entries(b.stock) as [IdObjet, number][]).filter(([, n]) => (n ?? 0) > 0),
    oeufs: () => (b.etalDuJoueur ? 0 : b.caisse),
    sortir: (id, n) => { if (id === 'oeufs') { const k = Math.min(n, b.caisse); b.caisse -= k; return k; } const k = Math.min(n, b.stock[id] ?? 0); b.stock[id] = (b.stock[id] ?? 0) - k; return k; },
    entrer: (id, n) => { if (id === 'oeufs') { b.caisse += n; return n; } b.stock[id] = (b.stock[id] ?? 0) + n; return n; },
  };
}

/** Remplir le coffre commun (décidé, 24/12) : ceux qui le partagent et qui te voient faire t'apprécient (la même valeur qu'un don). Rendre ce
 *  qu'on y avait pris n'est pas un don. */
function remplir(m: Monde, b: Boutique): (quoi: string, valeur: number) => void {
  return (quoi, valeur) => {
    const pris = (m.joueur.prisAuCoffre ??= {}), rendu = Math.min(pris[b.id] ?? 0, valeur);
    pris[b.id] = (pris[b.id] ?? 0) - rendu;
    if (valeur <= rendu) return;
    for (const h of b.tenanciers) if (!h.fiche.mort && pnjVoit(m, h, m.joueur.x, m.joueur.y)) acte(m.societe.relations, personne(h), moi(m), valeurDUnDon(valeur - rendu), `tu as mis ${quoi} au coffre commun`, 'donner');
  };
}

/** Voler le coffre d'une bande : elle n'appelle pas la garde. Ceux qui le voient en veulent au voleur, et se jettent sur lui s'il n'est pas des leurs. */
function volerLaBande(m: Monde, b: Boutique, desLeurs: boolean): boolean {
  const j = m.joueur, vus = b.tenanciers.filter((h) => peutAgir(h, m.horloge.t) && pnjVoit(m, h, j.x, j.y));
  for (const h of vus) {
    acte(m.societe.relations, personne(h), moi(m), REGLAGES.relations.actes.vol.victime, 'tu as volé le coffre de la bande', 'vol');
    if (!desLeurs) { h.vie.reaction = reagir(m.horloge.t, 'combat', [j.x, j.y], { activite: 'se jette sur le voleur (le naufragé)', bulle: '⚔', raison: `Quand on vole le coffre de la bande · Alors ${pronom(h.p)} se jette sur le voleur` }, { cible: 'joueur', issue: 'voler' }); j.agresseurs.add(h.p.id); }
  }
  return vus.length > 0;
}

/** Une réserve : la caisse d'une boutique (à ceux qui y travaillent), l'armurerie (au capitaine, au roi), le coffre d'un camp (à la bande),
 *  le trésor (au roi seul). Là où l'on compte tes heures, tu prends ta part. */
export function deReserve(m: Monde, r: Reserve): Contenant {
  const b = r.boutique, j = m.joueur, commun = j.place ? coffreCommunDe(m.economie, j.place.place) : undefined, sien = b === commun || saBoutique(m) === b;
  const part: Contenant['part'] = sien ? {
    oeufs: () => partDe(b, 'joueur'), heures: () => Math.round(b.heures?.joueur ?? 0),
    prendre: () => { const h = Math.round(b.heures?.joueur ?? 0), k = prendreSaPart(b, 'joueur', j.fiche); return k ? `Tu prends ta part : ${k} œufs d'or, pour ${h} heure${h > 1 ? 's' : ''} (${r.nom}).` : `Il n'y a pas assez dans ${r.nom} pour te payer.`; },
  } : undefined;
  if (!r.royaume) {
    // Un garde sans épée en prend une à l'armurerie de sa caserne (la règle des PNJ) : une seule, et rien d'autre.
    const pl = m.joueur.place?.place;
    if (b.armurerie && !aLaCharge(m, b.royaume, 'armurerie') && (pl && estGarde(pl)) && pl.royaume === b.royaume && compter(m.joueur.fiche.sac, 'arme') === 0) {
      const c = deStock(b, { cle: `reserve:${b.id}`, nom: r.nom, point: r.point, aMoi: true, poser: false, poserOr: false, bruit: 0 });
      return { ...c, explication: 'Tu es de la garde, sans épée : prends-en une (une seule).', objets: () => ((b.stock.arme ?? 0) > 0 ? [['arme', 1]] : []), oeufs: () => 0 };
    }
    const amoi = b.armurerie ? aLaCharge(m, b.royaume, 'armurerie') : sien;
    return deStock(b, { cle: `reserve:${b.id}`, nom: r.nom, point: r.point, aMoi: amoi, poser: amoi, poserOr: amoi, bruit: b.camp ? 0 : REGLAGES.loi.reveil, part, orDesAutres: sien, volVu: b.camp ? () => volerLaBande(m, b, sien) : undefined,
      apresPose: amoi ? remplir(m, b) : undefined, apresPrise: (valeur) => { const p = (j.prisAuCoffre ??= {}); p[b.id] = (p[b.id] ?? 0) + valeur; },
      explication: sien ? "Coffre commun : l'or se partage selon les heures ; au-delà de ta part, c'est un vol." : undefined });
  }
  const roy = r.royaume!, eco = m.economie, amoi = aLaCharge(m, roy, 'tresor');
  return {
    cle: `tresor:${roy}`, nom: r.nom, point: r.point, aMoi: amoi, poser: false, poserOr: amoi || sien, bruit: REGLAGES.loi.reveil, part, apresPose: remplir(m, b),
    explication: sien && !amoi ? `Le roi te paie selon tes heures (${part!.heures()} h) : au-delà de ta part, c'est un vol.` : undefined,
    objets: () => [], oeufs: () => eco.tresors[roy] ?? 0,
    sortir: (id, n) => { if (id !== 'oeufs') return 0; const k = Math.min(n, eco.tresors[roy] ?? 0); eco.tresors[roy] -= k; return k; },
    entrer: (id, n) => { if (id !== 'oeufs') return 0; eco.tresors[roy] = (eco.tresors[roy] ?? 0) + n; return n; },
  };
}

/** Son étal (le joueur marchand) : on y pose ce qu'on veut vendre (la nourriture aussi), on le reprend. */
export const deEtal = (m: Monde, b: Boutique): Contenant => ({ replier: () => replierSonEtal(m), ...deStock(b, { cle: `etal:${b.id}`, nom: 'ton étal', point: b.point, aMoi: true, poser: true, poserOr: false, bruit: 0 }) });

/** Ce qu'on ne pose nulle part : la poule (on sait toujours qui la tient). */
const PAS_A_POSER: ReadonlySet<IdObjet> = new Set<IdObjet>(['poule']);

// Une visite = un seul crime (sinon chaque objet pris serait un nouveau vol vu).
const visites = new WeakMap<Monde, { cle: string; jusqua: number }>();

/** Prendre dans un contenant : ce qui tient dans son sac (l'or : dans sa bourse). Rend un message. */
export function prendreDans(m: Monde, c: Contenant, id: IdObjet | 'oeufs', n: number): string {
  const j = m.joueur;
  if (c.ouvert === false) return 'On ne prend rien ici.';
  // Acheter (décidé, 21/12) : on paie son prix, de la main à la main.
  if (c.prix && id !== 'oeufs') {
    const p = c.prix(id), k = Math.min(n, place(j.fiche.sac, id), c.objets().find(([x]) => x === id)?.[1] ?? 0, Math.floor(j.fiche.bourse / p));
    if (k <= 0) return j.fiche.bourse < p ? `Il faut ${p} œufs d'or.` : 'Plus de place dans ton sac.';
    c.sortir(id, k); ajouter(j.fiche.sac, id, k); j.fiche.bourse -= k * p; c.entrer('oeufs', k * p);
    c.apresAchat?.();
    return `Tu achètes ${k} ${pluriel(OBJETS[id].nom, k)} à ${c.nom} (${k * p} œufs d'or).`;
  }
  const k0 = id === 'oeufs' ? Math.min(n, c.oeufs()) : Math.min(n, place(j.fiche.sac, id), c.objets().find(([x]) => x === id)?.[1] ?? 0);
  if (k0 <= 0) return id === 'oeufs' ? 'Il n’y a pas d’or ici.' : 'Plus de place dans ton sac.';
  const k = c.sortir(id, k0);
  if (id === 'oeufs') j.fiche.bourse += k; else ajouter(j.fiche.sac, id, k);
  const quoi = id === 'oeufs' ? `${k} œufs d'or` : `${k} ${pluriel(OBJETS[id].nom, k)}`;
  if (c.aMoi && !(id === 'oeufs' && c.orDesAutres)) { c.apresPrise?.(id === 'oeufs' ? k : k * (PRIX_BASE[id] ?? 1)); return `Tu prends ${quoi} (${c.nom}).`; }
  // Ce n'est pas à toi : un vol (une fois par visite) ; s'il est vu, on le sait.
  const v = visites.get(m), t = m.horloge.t;
  if (v && v.cle === c.cle && v.jusqua > t) return `Tu prends ${quoi} (${c.nom}).`;
  visites.set(m, { cle: c.cle, jusqua: t + REGLAGES.dureeJournee / 24 });
  const vu = c.volVu ? c.volVu() : crime(m, 'joueur', 'vol', [j.x, j.y], undefined, c.bruit).vu;
  return `Tu prends ${quoi} (${c.nom}) — ce n'est pas à toi.${vu ? " On t'a vu !" : ' Personne ne t\'a vu.'}${unVolDePlus(j.fiche)}`;
}

/** Poser dans un contenant (seulement ce qui est à soi). Rend un message. */
export function poserDans(m: Monde, c: Contenant, id: IdObjet | 'oeufs', n: number): string {
  const j = m.joueur;
  if (id === 'oeufs') {
    if (!c.poserOr) return 'On ne pose pas d’or ici.';
    const k = Math.min(n, j.fiche.bourse); if (k <= 0) return "Tu n'as pas d'or.";
    j.fiche.bourse -= k; c.entrer('oeufs', k);
    c.apresPose?.(`${k} œufs d'or`, k);
    return c.don ? `Tu donnes ${k} œufs d'or à ${c.nom}.` : `Tu poses ${k} œufs d'or (${c.nom}).`;
  }
  if (!c.poser) return c.aMoi ? 'On ne pose rien ici.' : "Ce n'est pas à toi.";
  if (PAS_A_POSER.has(id)) return 'La poule reste avec toi.';
  const k0 = Math.min(n, compter(j.fiche.sac, id));
  const k = c.entrer(id, k0);
  if (k <= 0) return c.don ? `${c.nom} n’a plus de place dans son sac.` : 'C’est plein.';
  retirer(j.fiche.sac, id, k);
  const quoi = `${k} ${pluriel(OBJETS[id].nom, k)}`;
  c.apresPose?.(quoi, k * (PRIX_BASE[id] ?? 1));
  return c.don ? `Tu donnes ${quoi} à ${c.nom}.` : `Tu poses ${quoi} (${c.nom}).`;
}

/** Ce que vaut un don dans l'avis de quelqu'un : selon ce que ça vaut, au plus le double d'un don de nourriture. */
const valeurDUnDon = (valeur: number): number => { const D = REGLAGES.relations.donner; return Math.min(2 * D, Math.max(1, Math.round((D * valeur) / REGLAGES.economie.journee))); };

/** Donner de la main à la main (l'audit, déc. 2026 : « rien à distance » le permet, rien ne le faisait) : quelqu'un devant soi reçoit ce
 *  qu'on lui donne (à manger, de l'or, un outil) ; il s'en souvient (son avis monte selon ce que ça vaut, au plus le double d'un don de
 *  nourriture). On ne prend rien chez lui ainsi (le voler : V, de dos). */
export function dePersonne(m: Monde, h: Habitant): Contenant {
  return {
    cle: `personne:${h.p.id}`, nom: h.p.prenom, point: [h.x, h.y], don: true, aMoi: false, poser: true, poserOr: true, bruit: 0,
    explication: `À gauche, donner à ${h.p.prenom} (${pronom(h.p)} s'en souviendra) · à droite, acheter ce qu'${pronom(h.p)} veut bien vendre.`,
    objets: () => enTropSur(h), oeufs: () => 0,
    prix: (id) => venteDans(m.economie, ROYAUME_DE(h), id),
    apresAchat: () => acte(m.societe.relations, personne(h), moi(m), REGLAGES.relations.commercer, 'tu lui as acheté quelque chose', 'commercer'),
    sortir: (id, n) => (id === 'oeufs' ? 0 : retirer(h.fiche.sac, id, Math.min(n, enTropSur(h).find(([x]) => x === id)?.[1] ?? 0))),
    entrer: (id, n) => { if (id === 'oeufs') { h.fiche.bourse += n; return n; } return ajouter(h.fiche.sac, id, Math.min(n, place(h.fiche.sac, id))); },
    apresPose: (quoi, valeur) => {
      acte(m.societe.relations, personne(h), moi(m), valeurDUnDon(valeur), `tu lui as donné ${quoi}`, 'donner');
    },
  };
}
