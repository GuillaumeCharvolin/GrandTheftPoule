// Les gestes du joueur (décidé, 24/12) : récolter, travailler au chantier ou à sa boutique, fabriquer, crocheter. Éveillé, le temps va
// toujours à la vitesse normale ; une barre va de 0 à 100 %, puis l'on a ce qu'on faisait. **Une seule source pour la durée** : le temps
// qu'il faudrait à un PNJ (la formule commune : le métier, l'outil, les traits, la fatigue), divisé par `REGLAGES.gestes.joueur`. Changer
// le rendement d'un métier, ou un outil, change donc les deux. (Les mini-jeux, plus tard, remplaceront la barre, pas la durée.)
import type { IdObjet } from './objets';
import { ajouter, meilleurOutil, OBJETS, place } from './objets';
import { annoncer, type Monde } from './monde';
import { peiner } from './fiche';
import { heuresDeRecolte, metierPour, travailIci } from './joueur';
import { partDe, transformer } from './economie';
import { pret, travaillerUneHeure } from './chantiers';
import { effetTrait, facteurTravail, nomTrait, pratiquer } from './traits';
import { REGLAGES } from './reglages';

export interface Geste {
  sorte: 'recolte' | 'chantier' | 'boutique' | 'fabrique' | 'crochete';
  /** La barre, de 0 à 1. */ fait: number;
  /** On le tient (E) : lâcher l'arrête. Sinon (fabriquer, depuis le carnet), il va au bout ; bouger l'arrête toujours. */ tenu: boolean;
  /** Ce qu'il a déjà donné (une bûche, une heure payée…), et comment le dire au-dessus de sa tête. */ gain: number; dit: string;
  /** Récolter : quoi ; le chantier, la boutique, la porte ; fabriquer : les matières (rendues si l'on s'arrête), le métier, l'objet. */
  id?: IdObjet; chantier?: number; boutique?: string; porte?: string;
  entrees?: Partial<Record<IdObjet, number>>; heures?: number;
}

const HEURE = () => REGLAGES.dureeJournee / 24;
type Forme = Pick<Geste, 'sorte' | 'id' | 'heures'>;

/** Combien d'heures de travail d'un PNJ demande une barre (crocheter : la durée du crochet, aucun PNJ ne le fait). */
function heuresDunPnj(m: Monde, g: Forme): number {
  switch (g.sorte) {
    case 'recolte': return heuresDeRecolte(m, g.id!);
    case 'fabrique': return g.heures!;
    case 'crochete': return REGLAGES.loi.crochet.minutes / 60;
    default: return 1; // le chantier, la boutique : une heure de travail
  }
}
/** Combien de fois plus vite qu'un PNJ (un seul chiffre pour tout le travail). */
const fois = (g: Forme): number => (g.sorte === 'crochete' ? 1 : REGLAGES.gestes.joueur);
/** La durée d'une barre, en secondes (à la vitesse normale). */
export const secondesDuGeste = (m: Monde, g: Forme): number => (heuresDunPnj(m, g) * HEURE()) / fois(g);

/** Ce qui empêche de travailler ici (le sac plein, le chantier qui attend ses matières) : null si rien. */
function empeche(m: Monde, g: Geste): string | null {
  if (g.sorte === 'recolte' && place(m.joueur.fiche.sac, g.id!) <= 0) return 'ton sac est plein';
  if (g.sorte === 'chantier') {
    const c = m.societe.chantiers.liste.find((x) => x.id === g.chantier);
    if (!c) return 'le chantier est fini';
    if (!pret(c)) return 'le chantier attend ses matières';
    if (c.boutique.caisse < REGLAGES.chantiers.paieHeure) return 'la caisse du chantier est vide : personne ne te paierait';
  }
  return null;
}

/** E, tenu, sur un lieu de récolte, un chantier, à son poste : on se met au travail. Rend ce qui l'empêche (rien : ''). */
export function commencerTravail(m: Monde): string {
  const w = travailIci(m), j = m.joueur;
  if (!w) return '';
  const g: Geste = { sorte: w.sorte, fait: w.sorte === 'recolte' ? j.entame?.[w.id] ?? 0 : 0, tenu: true, gain: 0, dit: '', ...(w.sorte === 'recolte' ? { id: w.id } : w.sorte === 'chantier' ? { chantier: w.c.id } : { boutique: w.b.id }) };
  const non = empeche(m, g);
  if (non) return `Impossible : ${non}.`;
  j.geste = g;
  return '';
}

/** À chaque pas (à la vitesse du monde) : la barre avance ; pleine, on a ce qu'on faisait, et elle repart (sauf fabriquer, crocheter). */
export function avancerGeste(m: Monde, pas: number): void {
  const j = m.joueur, g = j.geste;
  if (!g) return;
  if (j.fiche.koJusqua !== null || j.fiche.mort || j.fiche.prisonnier || j.dort) { arreterGeste(m); return; }
  const duree = secondesDuGeste(m, g);
  g.fait += pas / duree;
  // L'effort est celui du travail fait, pas du temps passé : la même règle que pour un PNJ, qui y met des heures.
  const heures = (pas / HEURE()) * fois(g);
  if (g.sorte !== 'crochete') peiner(j.fiche, heures);
  const role = g.sorte === 'recolte' ? metierPour(m, g.id!) : g.sorte === 'boutique' ? j.place?.place.role : undefined;
  const gagne = role && pratiquer(j.fiche.traits, j.fiche.pratique, role, heures);
  if (gagne) annoncer(m, `Tu deviens ${nomTrait(gagne)} : ${effetTrait(gagne)}.`);
  while (j.geste === g && g.fait >= 1) { g.fait -= 1; finirUneBarre(m, g); }
  if (g.sorte === 'recolte') (j.entame ??= {})[g.id!] = g.fait; // on reprendra où l'on s'est arrêté
}

function finirUneBarre(m: Monde, g: Geste): void {
  const j = m.joueur;
  const cesser = (pourquoi: string) => { const t = arreterGeste(m); annoncer(m, [t, pourquoi].filter(Boolean).join(' ')); };
  if (g.sorte === 'recolte') {
    ajouter(j.fiche.sac, g.id!, 1); g.gain++; g.dit = `+1 ${OBJETS[g.id!].icone}`;
  } else if (g.sorte === 'chantier') {
    const c = m.societe.chantiers.liste.find((x) => x.id === g.chantier);
    const refus = c ? travaillerUneHeure(c, j.fiche.traits, meilleurOutil(j.fiche.sac), j.fiche) : 'le chantier est fini';
    if (refus) { cesser(`Tu t'arrêtes : ${refus}.`); return; }
    g.gain++;
  } else if (g.sorte === 'boutique') {
    // Une heure de travail, comme celle d'un collègue : on transforme, et elle compte dans sa part de la caisse.
    const b = m.economie.boutiques.find((x) => x.id === g.boutique);
    if (!b) { cesser("Tu n'y travailles plus."); return; }
    if (b.heures) b.heures.joueur = (b.heures.joueur ?? 0) + 1;
    transformer(m.economie, b, facteurTravail(j.fiche.traits, j.place?.place.role ?? ''));
    g.gain++; g.dit = '+1 h ⚒';
  } else if (g.sorte === 'fabrique') {
    ajouter(j.fiche.sac, g.id!, 1); g.gain++; g.dit = `+1 ${OBJETS[g.id!].icone}`; j.geste = null;
    annoncer(m, `Tu as fabriqué : ${OBJETS[g.id!].nom}.`);
    return;
  } else {
    (j.crochetees ??= {})[g.porte!] = m.horloge.t + REGLAGES.loi.crochet.heures * HEURE(); j.geste = null;
    m.evenements.push('🔓 La porte cède : elle est ouverte pour un moment.');
    return;
  }
  const non = empeche(m, g);
  if (non) cesser(`Tu t'arrêtes : ${non}.`);
}

/** S'arrêter (on lâche E, on bouge, Échap, on tombe) : la récolte entamée reste entamée ; ses matières reviennent ; à la boutique, on prend
 *  sa part de la caisse ; la porte reste fermée. */
export function arreterGeste(m: Monde): string {
  const j = m.joueur, g = j.geste;
  j.geste = null;
  if (!g) return '';
  if (g.sorte === 'fabrique') { for (const [id, n] of Object.entries(g.entrees!)) ajouter(j.fiche.sac, id as IdObjet, n!); return 'Tu t’arrêtes : tu n’as rien fabriqué (tu gardes tes matières).'; }
  if (g.sorte === 'crochete') return 'Tu t’arrêtes de crocheter : la porte reste fermée.';
  if (g.sorte === 'boutique' && g.gain) {
    const b = m.economie.boutiques.find((x) => x.id === g.boutique);
    if (!b) return '';
    const h = b.heures?.joueur ?? 0, k = partDe(b, 'joueur');
    if (b.heures) b.heures.joueur = 0;
    b.caisse -= k; j.fiche.bourse += k;
    return `${h} heure${h > 1 ? 's' : ''} de travail à ${b.nom} : ta part de la caisse, +${k} 🥚${k ? '' : ' (la caisse est vide : il faut vendre)'}.`;
  }
  return '';
}

/** Ce que l'écran dit du geste en cours. */
export function texteGeste(g: Geste): string {
  const quoi = g.sorte === 'recolte' ? `⛏ tu récoltes (${OBJETS[g.id!].nom})` : g.sorte === 'chantier' ? '🔨 tu travailles au chantier' : g.sorte === 'boutique' ? '⚒ tu travailles avec tes collègues'
    : g.sorte === 'fabrique' ? `🔨 tu fabriques (${OBJETS[g.id!].nom})` : '🔓 tu crochètes la porte';
  return `${quoi} · ${Math.floor(g.fait * 100)} %  ·  ${g.tenu ? 'lâche E' : 'bouge'} pour t'arrêter`;
}
