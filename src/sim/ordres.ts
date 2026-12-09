// Le joueur dans un rôle de chef (V2, décidé : « il le fait lui-même, dans le monde » ; « s'il ne fait rien, rien ne le fait à sa place »).
// Ses décisions se prennent en allant voir quelqu'un : roi, il parle à son capitaine (la guerre, la paix, les raids), à son intendant
// (l'impôt, les chantiers, le tribut), à un banni (le pardon) ; capitaine, il parle à ses gardes (les raids).
import type { Habitant } from './habitants';
import type { Monde } from './monde';
import { enGuerre, envoyerTribut, declarer, partir, royaumeDeLaPoule, roiDe, treveJusqua, tributDe, gardesDe, ROYAUMES_EN_GUERRE, type But } from './guerre';
import { batir, projetsDuRoi } from './societe/pouvoir';
import { tauxImpot } from './economie';
import { lireHeure } from './temps';

/** Une décision : un texte, ce qui l'empêche (grisée), ce qu'elle fait. */
export interface Ordre { texte: string; raison: string | null; faire: () => string }
/** Un groupe de décisions (un bouton du dialogue, qui ouvre la liste). */
export interface Ordres { texte: string; choix: Ordre[] }

const NOMS_BUTS: Record<But, string> = { poule: 'prendre la poule', tresor: 'piller le trésor', casser: 'casser un lieu de travail', roi: 'capturer le roi', camp: 'chasser la bande' };
const CAMPS: Record<string, string> = { camp_lac: 'la bande du lac', camp_foret: 'la bande de la forêt', camp_montagne: 'la bande du massif' };

/** Ce que le joueur peut ordonner à cette personne. */
export function ordresPour(m: Monde, h: Habitant): Ordres[] {
  const pl = m.joueur.place?.place, res: Ordres[] = [];
  if (!pl || h.p.royaume !== pl.royaume) return res;
  const r = pl.royaume, roi = pl.role === 'noblesse' && pl.grade === 'roi', capitaine = pl.role === 'garde' && pl.grade === 'capitaine';
  const jour = lireHeure(m.horloge).jour, soc = m.societe;
  // Le roi au capitaine : la guerre et la paix.
  if (roi && h.p.role === 'garde' && h.p.grade === 'capitaine') {
    res.push({ texte: '⚔ La guerre et la paix', choix: ROYAUMES_EN_GUERRE.filter((x) => x !== r).map((x): Ordre => enGuerre(m, r, x)
      ? { texte: `Demander la paix à ${x} : ton intendant porte un tribut (${tributDe(m, r)} œufs d'or)`, raison: null, faire: () => envoyerTribut(m, r, x) ?? `Ton intendant part porter le tribut à ${x}.` }
      : { texte: `Déclarer la guerre à ${x} (${gardesDe(m, r).length} gardes contre ${gardesDe(m, x).length})`, raison: treveJusqua(m, r, x) > jour ? `une trêve, jusqu'au jour ${treveJusqua(m, r, x)}` : !roiDe(m, x) ? `${x} n'a pas de roi` : null,
          faire: () => { declarer(m, r, x, `le roi (toi) l'a décidé`); return `C'est la guerre contre ${x}.`; } }) });
  }
  // Le roi au capitaine, ou le capitaine à un de ses gardes : les raids.
  if ((roi && h.p.role === 'garde' && h.p.grade === 'capitaine') || (capitaine && h.p.role === 'garde')) {
    const choix: Ordre[] = [];
    const deja = soc.guerre.raids.some((x) => x.de === r) ? 'une troupe est déjà partie' : null;
    for (const x of ROYAUMES_EN_GUERRE.filter((y) => y !== r)) {
      const buts: But[] = ['tresor', 'casser', 'roi', ...(royaumeDeLaPoule(m) === x ? ['poule' as But] : [])];
      for (const b of buts) choix.push({ texte: `Raid contre ${x} : ${NOMS_BUTS[b]}`, raison: deja ?? (!enGuerre(m, r, x) ? `pas en guerre avec ${x}` : null), faire: () => partir(m, r, x, b) ?? `La troupe part (${x} : ${NOMS_BUTS[b]}).` });
    }
    for (const [c, nomCamp] of Object.entries(CAMPS)) {
      const poule = royaumeDeLaPoule(m) === `camp:${c}`;
      choix.push({ texte: `Raid contre ${nomCamp} : ${poule ? 'prendre la poule' : 'prendre le chef'}`, raison: deja, faire: () => partir(m, r, c, poule ? 'poule' : 'camp') ?? `La troupe part contre ${nomCamp}.` });
    }
    res.push({ texte: '⚔ Ordonner un raid', choix });
  }
  // Le roi à l'intendant : l'impôt, les chantiers.
  if (roi && h.p.role === 'intendant') {
    const auto = tauxImpot(m.habitants, r), actuel = soc.impotDuRoi?.[r];
    const taux = (t: number | undefined, nom: string): Ordre => ({ texte: `${nom}${t !== undefined ? ` : ${Math.round(t * 100)} %` : ` (aujourd'hui ${Math.round(auto * 100)} %)`}${actuel === t ? ' ✓' : ''}`, raison: null,
      faire: () => { soc.impotDuRoi ??= {}; if (t === undefined) delete soc.impotDuRoi[r]; else soc.impotDuRoi[r] = t; return `L'impôt de la semaine : ${t === undefined ? 'selon la richesse du royaume' : `${Math.round(t * 100)} %`}.`; } });
    res.push({ texte: "📜 L'impôt", choix: [taux(0, 'Pas d\'impôt'), taux(0.15, 'Bas'), taux(undefined, 'Selon la richesse du peuple'), taux(0.4, 'Haut')] });
    res.push({ texte: '🏗 Bâtir', choix: projetsDuRoi(soc, m.habitants, m.economie, m.horloge, r).map((p): Ordre => ({
      texte: `${p.c.nom[0].toUpperCase()}${p.c.nom.slice(1)} (${p.budget} œufs d'or : ${p.pourquoi})`, raison: m.economie.tresors[r] < p.budget ? `le trésor n'a que ${m.economie.tresors[r]} œufs d'or` : null,
      faire: () => { batir(soc, m.economie, m.horloge, r, p, 'le roi (toi)'); return `Le chantier s'ouvre : ${p.c.nom}. Un constructeur viendra quand les matières seront là.`; } })) });
  }
  // Le roi à un banni (décidé : il peut pardonner).
  if (roi && (h.vie.recherche[r] ?? 0) >= 3) res.push({ texte: '🕊 Pardonner', choix: [{ texte: `Pardonner ${h.p.prenom} (il n'est plus banni de ${r})`, raison: null, faire: () => { h.vie.recherche[r] = 0; return `Tu pardonnes ${h.p.prenom}.`; } }] });
  return res;
}

/** Triche (F2, pour tester) : prendre la place du roi, ou du capitaine, du royaume où l'on est. */
export function devenir(m: Monde, role: 'roi' | 'capitaine', r: string): string {
  const pl = m.societe.places.find((p) => (role === 'roi' ? p.role === 'noblesse' && p.grade === 'roi' : p.role === 'garde' && p.grade === 'capitaine') && p.royaume === r);
  if (!pl) return `Pas de ${role} ici.`;
  const avant = m.habitants.find((h) => h.p.id === pl.titulaire);
  if (avant) avant.p.grade = role === 'roi' ? 'chevalier' : 'garde';
  const ancienne = m.joueur.place?.place;
  if (ancienne && ancienne !== pl) ancienne.titulaire = null;
  pl.titulaire = 'joueur';
  m.joueur.place = { place: pl, point: [m.joueur.x, m.joueur.y], nom: role === 'roi' ? `le trône (${r})` : `la garde (${r})` };
  return `Triche : tu es ${role} (${r}).`;
}
