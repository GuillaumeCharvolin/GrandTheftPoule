// Où aller ensuite (le carnet, page « Moi », déc. 2026 : « la page Moi n'est pas claire du tout ») : deux ou trois prochaines étapes
// concrètes, tirées de l'état du joueur, chacune avec ce qu'il faut faire. Ce n'est pas un manuel : ce sont les règles du jeu,
// appliquées à sa situation (ce qui presse d'abord : être recherché, la faim, la fatigue ; puis gagner sa vie, se loger, monter).
import { estNoble, estDeLaCour } from './capacites';
import type { Monde } from './monde';
import { annonces, maisonA, portesDuJoueur } from './societe';
import { coutDAgrandir, peutGrandir } from './societe/pouvoir';
import { commandesDuJoueur, empechement } from './joueur';
import { compter, OBJETS } from './objets';
import { pluriel } from './mots';
import { REGLAGES } from './reglages';
import { lireHeure, prochain } from './temps';
import { ROYAUMES_DE_LA_CARTE } from './lieux';

export interface Etape { titre: string; comment: string }

export function prochainesEtapes(m: Monde, n = 3): Etape[] {
  const j = m.joueur, f = j.fiche, E: Etape[] = [], jour = lireHeure(m.horloge).jour, L = REGLAGES.loi;
  // Ce qui presse.
  for (const [r, k] of Object.entries(f.etoiles)) {
    if (k >= 3) E.push({ titre: `Tu es banni (${r})`, comment: 'les gardes te poursuivent à vue. Seul le roi peut te pardonner : va lui parler, s’il t’apprécie assez.' });
    else if (k > 0) E.push({ titre: `Tu es recherché (${r}, ${'★'.repeat(k)})`, comment: `un garde te sommera de te rendre (on te prend ce que tu portes). Sinon, sans nouvelle faute, une étoile tombe tous les ${L.joursPourOublier} jours.` });
  }
  if (f.faim < 35) E.push({ titre: f.faim <= 0 ? 'Tu meurs de faim' : 'Tu as faim', comment: 'R : manger ce que tu portes. Sinon, achète à manger (la taverne, le marché, les marchands). Six jours le ventre vide, et l’on en meurt.' });
  if (f.fatigue < REGLAGES.fatigue.seuil) E.push({ titre: 'Tu es fatigué', comment: `dors : chez toi (gratuit), à la taverne (${REGLAGES.vie.prixLit} œufs d'or), dans un abri, ou par terre (N). Fatigué, tu récoltes, marches et frappes moins bien.` });
  // Ce qu'on a promis.
  for (const c of commandesDuJoueur(m)) {
    const a = compter(f.sac, c.objet), manque = Math.max(0, c.n - a);
    E.push({ titre: `Livrer ${c.n} ${pluriel(OBJETS[c.objet].nom, c.n)} à ${c.boutique.nom}`, comment: `${manque ? `il t’en manque ${manque} (récolte-les à la main, ou achète-les)` : 'tu les as : va les livrer (E : commercer → livrer)'}, avant la fin du jour ${c.echeance}.` });
  }
  // Son service : l'intendant et l'impôt.
  if (j.place?.place.role === 'intendant') {
    const portes = portesDuJoueur(m.societe).length, J = prochain(REGLAGES.agenda.impot, m.horloge);
    E.push(portes ? { titre: `L'impôt, ce soir : encore ${portes} ${pluriel('porte', portes)}`, comment: 'avant minuit, marquées sur ta carte (E devant la porte) ; puis porte l’or au trésor.' }
      : { titre: `Prochain impôt : ${J === jour ? 'ce soir' : `jour ${J}`}, ${REGLAGES.agenda.impot.heure} h`, comment: 'l’or qu’on te remet (l’impôt, la louée) se porte au trésor. Comment marche l’impôt : K, « Le savoir ».' });
  }
  // Gagner sa vie.
  const toutes = ROYAUMES_DE_LA_CARTE.flatMap((r) => annonces(m.societe, r, jour));
  if (!j.place) {
    const pl = toutes.filter((a) => a.sorte === 'place' && !empechement(m, a, false)).sort((a, b) => a.prix - b.prix)[0];
    if (pl) E.push({ titre: `Prendre une place : ${pl.texte}`, comment: `${pl.prix ? `${pl.prix} œufs d'or, ` : ''}à la louée (7 h-8 h, l’ardoise de la taverne, ${pl.royaume === 'hors' ? 'au comptoir' : pl.royaume}). Une place, c’est un travail régulier.` });
    else E.push({ titre: 'Gagner tes premiers œufs d’or', comment: 'à l’ardoise de la taverne (7 h-8 h), de petites commandes faisables à la main ; ou récolte à la main (E : du bois en forêt, des herbes) et vends à qui en achète. Une place demande souvent un peu d’or ; un métier déjà pris s’obtient en se faisant nettement préférer des taverniers, qui choisissent.' });
  }
  // Se loger.
  const mienne = maisonA(m.societe, 'joueur');
  if (mienne && !mienne.fonction && peutGrandir(m.societe, mienne)) E.push({ titre: 'Agrandir ta maison', comment: `chez toi, au coffre : ${coutDAgrandir(m.economie, mienne)} œufs d'or, puis des ouvriers s’en chargent (tu peux y travailler). Un plus grand coffre.` });
  if (!mienne) {
    const ma = toutes.filter((a) => a.sorte === 'maison').sort((a, b) => a.prix - b.prix)[0];
    if (ma) E.push({ titre: 'Une maison à toi', comment: `${ma.texte} : ${ma.prix} œufs d'or${f.bourse < ma.prix ? ` (il t’en manque ${ma.prix - f.bourse})` : ' (tu les as : à la louée)'}. On y dort gratuitement, et un coffre garde tes affaires.` });
  }
  // Monter.
  const pl = j.place?.place;
  if (pl?.role === 'garde') E.push({ titre: 'Devenir capitaine', comment: 'le roi le choisit parmi ses gardes, quand la place est libre ou s’il en préfère nettement un autre : fais-toi apprécier de lui.' });
  if (!(pl && estDeLaCour(pl))) E.push({ titre: 'Entrer à la cour', comment: f.hautsFaits.length || estNoble(f) ? 'tu peux y entrer : parle à un roi qui t’apprécie, et demande-lui de t’adouber.' : 'il faut un haut fait (rendre la poule à son roi, vaincre un chef de bande), puis qu’un roi t’apprécie assez pour t’adouber.' });
  else if (pl?.role === 'chevalier') E.push({ titre: 'Le trône', comment: 'à la mort du roi, les nobles, les chevaliers et l’intendant votent, et choisissent un noble (tu l’es) : fais-toi apprécier d’eux. Avoir épousé le roi ou la reine est un avantage. En attendant, le roi peut te prendre comme intendant s’il te préfère nettement. (Un meurtre vu, c’est le bannissement.)' });
  return E.slice(0, n);
}
