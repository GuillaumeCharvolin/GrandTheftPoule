// Ce qu'on peut faire ici (le tronc commun, étape 3) : une seule liste, dans un seul ordre. La première action est celle de la touche E ;
// le texte en bas de l'écran l'annonce (avant : le texte et la touche étaient décidés à deux endroits, dans deux ordres différents,
// et le texte pouvait annoncer une chose pendant que E en faisait une autre).
import { porteAFairePayer } from './societe';
import type { Boutique } from './economie';
import type { Depot } from './depots';
import { reserveIci } from './reserves';
import { deDepot, deEtal, deReserve, type Contenant } from './contenants';
import type { Habitant } from './habitants';
import type { Monde } from './monde';
import { fatigueDuGeste, secondesDuGeste, texteGeste } from './geste';
import { REGLAGES } from './reglages';
import type { BatimentPose, Panneau, PointDeVue } from './terrain';
import type { Chantier } from './chantiers';
import { pnjProche } from './dialogue';
import {
  ardoiseOuverte, couchageIci, type Couchage, aSaPlace, boutiqueFermeeProche, boutiqueProche, chantierIci, depotIci, heuresDe, panneauProche, pointDeVueProche,
  porteFermeeIci, recolteIci, sonEtalIci, ouPoserSonEtal, surLaCible, taverneIci, texteChantier, texteDepot, travailIci,
} from './joueur';
import { OBJETS } from './objets';
import { estLaLouee } from './temps';

/** Ce que fait la touche E ici. */
export type ActionE =
  | { sorte: 'parler'; h: Habitant }
  | { sorte: 'monter'; pv: PointDeVue | null }
  | { sorte: 'panneau'; p: Panneau }
  | { sorte: 'impot' }
  | { sorte: 'ardoise'; royaume: string }
  | { sorte: 'depot'; d: Depot } // un butin à creuser, la poule abandonnée
  | { sorte: 'ouvrir'; c: Contenant } // un coffre, une réserve, son étal, une tombe : prendre, poser
  | { sorte: 'travailler' } // une récolte ou un chantier (on tient E : `geste.ts`)
  | { sorte: 'crocheter'; b: BatimentPose }
  | { sorte: 'dormir'; c: Couchage }
  | { sorte: 'commercer'; b: Boutique }
  | { sorte: 'poserEtal' }; // le joueur marchand, sur la place d'un marché

export interface Ici {
  /** Ce que fait E (rien : null). */
  e: ActionE | null;
  /** Ce que dit l'écran (l'action de E, et les autres touches possibles). */
  texte: string;
  /** Une action risquée (des témoins, une porte qu'on crochète) : le texte est en rouge. */
  risque: boolean;
}

/** Une durée réelle, en clair : « 5 s ». */
const duree = (s: number): string => (s < 1.5 ? '1 s' : `${Math.round(s)} s`);

/** Le bâtiment où l'on est (ou à la porte duquel on se tient). */
export function batimentIci(m: Monde): string {
  const { x, y } = m.joueur;
  for (const b of m.terrain.batiments) {
    if (Math.abs(x - b.x) <= b.w / 2 && Math.abs(y - b.y) <= b.h / 2) return b.nom;
    if (Math.hypot(x - b.porte[0], y - b.porte[1]) < 0.25) return `${b.nom} (la porte)`;
  }
  return '';
}

/** Ce qu'on peut faire ici, dans l'ordre : la personne devant soi d'abord, puis ce qui est sous ses pieds. */
export function ici(m: Monde): Ici {
  const j = m.joueur;
  // Assommé, endormi, occupé : rien à faire, l'écran dit pourquoi.
  if (j.fiche.koJusqua !== null) return { e: null, texte: j.fiche.prisonnier?.escorte ? '💫 tu es assommé… on te porte' : '💫 tu es assommé…', risque: false };
  if (j.dort) return { e: null, texte: '', risque: false };
  if (j.geste) return { e: null, texte: texteGeste(j.geste), risque: j.geste.sorte === 'crochete' };
  if (j.fiche.prisonnier?.escorte) return { e: null, texte: '⛓ on t’emmène au cachot…', risque: false };
  if (j.enHaut) return { e: { sorte: 'monter', pv: null }, texte: `👁 ${j.enHaut.nom} · tu vois loin (E ou bouger : redescendre)`, risque: false };
  const sc = surLaCible(m), autres = sc ? sc.touches.filter((t) => !t.startsWith('E parler')).join('  ·  ') : '', temoins = !!sc && sc.temoins.length > 0;
  const avec = (e: ActionE, texte: string, risque = false): Ici => ({ e, texte: autres ? `${texte}  ·  ${autres}` : texte, risque: risque || temoins });
  const h = pnjProche(m);
  // Au cachot (décidé, 22/12) : on y parle aux autres prisonniers, on attend sa sortie (N), rien d'autre.
  if (j.fiche.prisonnier) return h ? { e: { sorte: 'parler', h }, texte: `E : parler à ${h.p.prenom}  ·  N : dormir`, risque: false } : { e: null, texte: `⛓ au cachot (${j.fiche.prisonnier.chez}), jusqu'à ${REGLAGES.loi.sortieCachot} h  ·  N : dormir (jusqu'à ta sortie)`, risque: false };
  // Le soir de l'impôt, l'intendant fait payer ceux qui sont là (avant de parler : il y a du monde devant les portes).
  const po = porteAFairePayer(m.societe, m.habitants, m.horloge.t);
  if (po?.payer) return avec({ sorte: 'impot' }, `E : lever l'impôt (${po.e.nom} : ${po.n ? `${po.n} personne${po.n > 1 ? 's' : ''}` : 'la caisse'})`);
  if (h) return avec({ sorte: 'parler', h }, `E : parler à ${h.p.prenom}${sc ? '' : '  ·  (au contact : frapper, voler)'}`);
  if (po) return avec({ sorte: 'impot' }, `E : personne ici (${po.e.nom}) — la rayer de ta tournée`);
  const pv = pointDeVueProche(m);
  if (pv) return avec({ sorte: 'monter', pv }, `E : monter (${pv.nom})`);
  const pan = panneauProche(m);
  if (pan) return avec({ sorte: 'panneau', p: pan }, `E : lire le panneau (${pan.nom})`);
  // Un coffre (un point précis) passe avant l'ardoise (toute la taverne).
  const d = depotIci(m);
  if (d && (d.sorte === 'butin' || m.economie.pouleChez === `depot:${d.n}`)) return avec({ sorte: 'depot', d }, texteDepot(d));
  const rs = reserveIci(m), et = sonEtalIci(m);
  const c = d ? deDepot(m, d) : rs ? deReserve(m, rs) : et ? deEtal(m, et) : null;
  if (c) return avec({ sorte: 'ouvrir', c }, texteContenant(c), !c.aMoi && !c.part);
  // Son poste dans sa boutique (un point précis) passe aussi avant l'ardoise (le tavernier à son comptoir).
  const w = travailIci(m);
  if (w?.sorte === 'boutique') return avec({ sorte: 'travailler' }, `E (tenir) : travailler à ${w.b.nom} (avec tes collègues ; ta part de la caisse selon tes heures)`);
  const tav = taverneIci(m);
  if (tav) return avec({ sorte: 'ardoise', royaume: tav }, `E : lire l'ardoise${estLaLouee(m.horloge) ? " (c'est la louée : commandes, places, maisons)" : ardoiseOuverte(m) ? ' (prendre une commande)' : ''}`);
  const ch: Chantier | null = chantierIci(m);
  if (ch) return avec({ sorte: 'travailler' }, texteChantier(ch));
  const pf = porteFermeeIci(m);
  if (pf) return avec({ sorte: 'crocheter', b: pf }, `🔒 ${pf.nom} : fermée (personne dedans, ou la nuit) — E : crocheter la serrure (si on te voit, c'est un vol)`, true);
  const lit = couchageIci(m);
  if (lit.lit !== 'terre') return avec({ sorte: 'dormir', c: lit }, `E : dormir (${lit.nom})`);
  const b = boutiqueProche(m);
  if (b) return avec({ sorte: 'commercer', b }, `E : commercer (${b.nom}) · ouvert ${heuresDe(b)}`);
  if (ouPoserSonEtal(m)) return avec({ sorte: 'poserEtal' }, 'E : poser ton étal ici');
  const rc = recolteIci(m);
  if (rc) return avec({ sorte: 'travailler' }, `E (tenir) : récolter ${OBJETS[rc].icone} ${OBJETS[rc].nom} (≈ ${duree(secondesDuGeste(m, { sorte: 'recolte', id: rc }))} pièce, −${Math.max(1, Math.round(fatigueDuGeste(m, { sorte: 'recolte', id: rc })))} 💤${aSaPlace(m) ? `, ${j.place!.nom}` : ''})`);
  // Rien pour E : ce qu'on peut faire d'autre (voler, frapper), sinon où l'on est.
  if (sc) return { e: null, texte: sc.touches.join('  ·  '), risque: temoins };
  const f = boutiqueFermeeProche(m);
  if (f) return { e: null, texte: `🔒 ${f.nom} : personne au comptoir pour l'instant (ouvert ${heuresDe(f)})`, risque: false };
  return { e: null, texte: batimentIci(m), risque: false };
}

/** Ce que dit l'écran devant un contenant : ce qu'il garde, et si y prendre est un vol. */
export function texteContenant(c: Contenant): string {
  const n = c.objets().reduce((a, [, k]) => a + k, 0), o = c.oeufs();
  const quoi = [o > 0 ? `${o} œufs d'or` : '', n > 0 ? `${n} objets` : ''].filter(Boolean).join(', ') || 'vide';
  const part = c.part?.oeufs() ?? 0;
  if (c.part && !c.aMoi) return `E : ouvrir ${c.nom} — ta part : ${part} œufs d'or (${c.part.heures()} h)`;
  return c.aMoi ? `E : ouvrir ${c.nom} (${quoi}) — prendre, poser${part ? ` · ta part : ${part} œufs d'or` : ''}` : `E : fouiller ${c.nom} (${quoi}) — ce n'est pas à toi : y prendre est un vol`;
}
