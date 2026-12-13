// Le joueur dans un rôle de chef (V2, décidé : « il le fait lui-même, dans le monde » ; « s'il ne fait rien, rien ne le fait à sa place »).
// Ses décisions se prennent en allant voir quelqu'un : roi, il parle à son capitaine (la guerre, la paix, les raids), à son intendant
// (l'impôt, les chantiers), à un banni (le pardon) ; capitaine, il parle à ses gardes (les raids).
import { CAMPS_DE_LA_CARTE, nomDuCamp } from './lieux';
import type { Habitant } from './habitants';
import type { Monde } from './monde';
import { enGuerre, declarer, partir, troupePossible, proposerLaPaix, royaumeDeLaPoule, roiDe, treveJusqua, usureDe, gardesDe, ROYAUMES_EN_GUERRE, type But } from './guerre';
import { batir, projetsDuRoi } from './societe/pouvoir';
import { ageDe, annonces, choisitLeJoueur, donnerPlaceAuJoueur, personne, prendrePlace } from './societe';
import { noter as noterSociete } from './societe/commun';
import { acte } from './relations';
import { armurerieDe } from './economie';
import { compter } from './objets';
import { present } from './presence';
import { moi } from './joueur';
import { REGLAGES } from './reglages';
import { tauxImpot } from './economie';
import { lireHeure } from './temps';

/** Une décision : un texte, ce qui l'empêche (grisée), ce qu'elle fait. */
export interface Ordre { texte: string; raison: string | null; faire: () => string }
/** Un groupe de décisions (un bouton du dialogue, qui ouvre la liste). */
export interface Ordres { texte: string; choix: Ordre[] }

const NOMS_BUTS: Record<But, string> = { poule: 'prendre la poule', tresor: 'piller le trésor', casser: 'casser un lieu de travail', roi: 'capturer le roi', camp: 'chasser la bande' };
const CAMPS: Record<string, string> = Object.fromEntries(CAMPS_DE_LA_CARTE.map((c) => [c, `la bande (${nomDuCamp(c)})`]));

/** Ce que le joueur peut ordonner à cette personne. */
export function ordresPour(m: Monde, h: Habitant): Ordres[] {
  const pl = m.joueur.place?.place, res: Ordres[] = [];
  if (!pl || h.p.royaume !== pl.royaume) return res;
  const r = pl.royaume, roi = pl.role === 'noblesse' && pl.grade === 'roi', capitaine = pl.role === 'garde' && pl.grade === 'capitaine';
  const jour = lireHeure(m.horloge).jour, soc = m.societe;
  // Le roi au capitaine : la guerre et la paix.
  if (roi && h.p.role === 'garde' && h.p.grade === 'capitaine') {
    res.push({ texte: '⚔ La guerre et la paix', choix: ROYAUMES_EN_GUERRE.filter((x) => x !== r).map((x): Ordre => enGuerre(m, r, x)
      ? { texte: `Vouloir la paix avec ${x} (ton usure : ${usureDe(m, r, x)} % · la leur : ${usureDe(m, x, r)} %)`, raison: null, faire: () => proposerLaPaix(m, r, x) }
      : { texte: `Déclarer la guerre à ${x} (${gardesDe(m, r).length} gardes contre ${gardesDe(m, x).length})`, raison: treveJusqua(m, r, x) > jour ? `une trêve, jusqu'au jour ${treveJusqua(m, r, x)}` : !roiDe(m, x) ? `${x} n'a pas de roi` : null,
          faire: () => { declarer(m, r, x, `le roi (toi) l'a décidé`); return `C'est la guerre contre ${x}.`; } }) });
  }
  // Le roi au capitaine, ou le capitaine à un de ses gardes : les raids.
  if ((roi && h.p.role === 'garde' && h.p.grade === 'capitaine') || (capitaine && h.p.role === 'garde')) {
    const choix: Ordre[] = [];
    const deja = soc.guerre.raids.some((x) => x.de === r) ? 'une troupe est déjà partie' : null;
    // Combien partiraient (après les tests de la V2 : on ne le savait pas avant d'ordonner).
    const tp = troupePossible(m, r), combien = ` · ${tp.n} soldats partiraient (sur ${tp.libres} libres)`;
    for (const x of ROYAUMES_EN_GUERRE.filter((y) => y !== r)) {
      const buts: But[] = ['tresor', 'casser', 'roi', ...(royaumeDeLaPoule(m) === x ? ['poule' as But] : [])];
      for (const b of buts) choix.push({ texte: `Raid contre ${x} : ${NOMS_BUTS[b]}${combien}`, raison: deja ?? (!enGuerre(m, r, x) ? `pas en guerre avec ${x}` : null), faire: () => partir(m, r, x, b) ?? `La troupe part (${x} : ${NOMS_BUTS[b]}).` });
    }
    for (const [c, nomCamp] of Object.entries(CAMPS)) {
      const poule = royaumeDeLaPoule(m) === `camp:${c}`;
      choix.push({ texte: `Raid contre ${nomCamp} : ${poule ? 'prendre la poule' : 'prendre le chef'}${combien}`, raison: deja, faire: () => partir(m, r, c, poule ? 'poule' : 'camp') ?? `La troupe part contre ${nomCamp}.` });
    }
    res.push({ texte: '⚔ Ordonner un raid', choix });
  }
  // Le capitaine à un de ses gardes : combien de gardes peuvent escorter les marchands à la fois (décidé, déc. 2026).
  if (capitaine && h.p.role === 'garde') {
    const n = gardesDe(m, r).length, actuel = soc.escortesDuCapitaine?.[r];
    const choix = (k: number | undefined, texte: string): Ordre => ({ texte: `${texte}${actuel === k ? ' ✓' : ''}`, raison: null,
      faire: () => { soc.escortesDuCapitaine ??= {}; if (k === undefined) delete soc.escortesDuCapitaine[r]; else soc.escortesDuCapitaine[r] = k; return k === 0 ? 'Plus aucun garde n\'escorte les marchands.' : `Les gardes escortent les marchands qui les paient${k === undefined ? '' : ` (${k} à la fois au plus)`}.`; } });
    res.push({ texte: '🛡 Les escortes des marchands', choix: [choix(0, 'Aucune : la garde reste en ville'), choix(1, 'Un garde à la fois'), choix(2, 'Deux gardes à la fois'), choix(undefined, `Un garde sur quatre (aujourd'hui ${Math.floor(n * REGLAGES.escorte.partDeLaGarde)})`), choix(Math.floor(n / 2), `La moitié de la garde (${Math.floor(n / 2)})`)] });
  }
  // Le roi à l'intendant : l'impôt, les chantiers.
  if (roi && h.p.role === 'intendant') {
    const auto = tauxImpot(m.habitants, r), actuel = soc.impotDuRoi?.[r];
    const taux = (t: number | undefined, nom: string): Ordre => ({ texte: `${nom}${t !== undefined ? ` : ${Math.round(t * 100)} %` : ` (aujourd'hui ${Math.round(auto * 100)} %)`}${actuel === t ? ' ✓' : ''}`, raison: null,
      faire: () => { soc.impotDuRoi ??= {}; if (t === undefined) delete soc.impotDuRoi[r]; else soc.impotDuRoi[r] = t; return `L'impôt de la semaine : ${t === undefined ? 'selon la richesse du royaume' : `${Math.round(t * 100)} %`}.`; } });
    res.push({ texte: "📜 L'impôt", choix: [taux(0, 'Pas d\'impôt'), taux(0.15, 'Bas'), taux(undefined, 'Selon la richesse du peuple'), taux(0.4, 'Haut')] });
    res.push({ texte: '🏗 Bâtir', choix: projetsDuRoi(soc, m.habitants, m.economie, m.horloge, r).map((p): Ordre => ({
      texte: `${p.c.nom[0].toUpperCase()}${p.c.nom.slice(1)} (${p.budget} œufs d'or : ${p.pourquoi})`, raison: m.economie.tresors[r] < p.budget ? `le trésor n'a que ${m.economie.tresors[r]} œufs d'or` : null,
      faire: () => { batir(soc, m.economie, m.horloge, r, p, 'le roi (toi)'); return `Le chantier s'ouvre : ${p.c.nom}. Il embauchera des journaliers à la louée.`; } })) });
  }
  // Celui qui choisit pour une place, c'est le joueur (capitaine, roi, tavernier…) : il va trouver quelqu'un et lui donne la place (décidé).
  const aDonner = annonces(soc, r, jour).filter((x) => x.sorte === 'place' && x.place && choisitLeJoueur(soc, x.place));
  const candidat = h.p.role === 'journalier' && ageDe(h, m.horloge) >= REGLAGES.vie.ageAdulte && present(h, m.horloge.t);
  if (aDonner.length && (candidat || aDonner.some((x) => x.place!.role === 'noblesse' && h.p.role !== 'noblesse' && ageDe(h, m.horloge) >= REGLAGES.vie.ageAdulte)))
    res.push({ texte: '📋 Lui donner une place', choix: aDonner.filter((x) => candidat || x.place!.role === 'noblesse').map((x): Ordre => {
      const pl = x.place!, garde = pl.role === 'garde';
      const sansArme = garde && compter(h.fiche.sac, 'arme') === 0 && !((armurerieDe(m.economie, r)?.stock.arme ?? 0) > 0);
      return { texte: `${x.texte}${pl.grade ? ` (${pl.grade})` : ''}`, raison: sansArme ? 'il lui faut une épée (l’armurerie est vide)' : garde && ageDe(h, m.horloge) < REGLAGES.vie.ageGarde ? 'trop jeune pour la garde' : null,
        faire: () => {
          const avant = soc.places.find((p) => p.titulaire === h.p.id);
          if (avant) { avant.titulaire = null; avant.libreDepuis = jour; }
          prendrePlace(soc, m.economie, m.habitants, h, pl);
          acte(soc.relations, personne(h), moi(m), REGLAGES.relations.livrer, 'tu lui as donné une place');
          noterSociete(soc, m.horloge, `le naufragé (${pl.royaume}) donne à ${h.p.prenom} ${h.p.nom} la place : ${x.texte}${pl.grade ? ` (${pl.grade})` : ''}`);
          return `Tu donnes à ${h.p.prenom} la place : ${x.texte}.`;
        } };
    }) });
  // Le roi à un banni (décidé : il peut pardonner).
  if (roi && (h.fiche.etoiles[r] ?? 0) >= 3) res.push({ texte: '🕊 Pardonner', choix: [{ texte: `Pardonner ${h.p.prenom} (il n'est plus banni de ${r})`, raison: null, faire: () => { h.fiche.etoiles[r] = 0; return `Tu pardonnes ${h.p.prenom}.`; } }] });
  return res;
}

/** Triche (F2, pour tester) : prendre la place du roi, ou du capitaine, du royaume où l'on est. */
export function devenir(m: Monde, role: 'roi' | 'capitaine', r: string): string {
  const pl = m.societe.places.find((p) => (role === 'roi' ? p.role === 'noblesse' && p.grade === 'roi' : p.role === 'garde' && p.grade === 'capitaine') && p.royaume === r);
  if (!pl) return `Pas de ${role} ici.`;
  const avant = m.habitants.find((h) => h.p.id === pl.titulaire);
  if (avant) avant.p.grade = role === 'roi' ? 'chevalier' : 'garde';
  donnerPlaceAuJoueur(m.societe, pl, role === 'roi' ? `le trône (${r})` : undefined);
  return `Triche : tu es ${role} (${r}).`;
}
