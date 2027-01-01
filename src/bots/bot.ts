// Les joueurs automatiques (déc. 2026, décidé : « des joueurs IA qui écrivent des ressentis, car beaucoup de bugs surviennent très vite »).
// Un joueur automatique joue une route (journalier → maison, garde → capitaine…) avec les mêmes gestes que le joueur : il marche avec
// les touches (`avancer`, pas de téléportation), il agit par les fonctions des menus (acheter, prendre sur l'ardoise, livrer, dormir…).
// Il tient un journal (ce qu'il fait, ce qui le gêne, les bugs) et des mesures, d'où l'on tire ses « ressentis ».
// Il ne triche pas : rien de ce que le joueur ne pourrait pas faire. Seule exception, notée : il sait où sont les lieux de la carte
// (comme un joueur qui a lu les panneaux).
import { auCran, pousserGoupille } from '../sim/geste';
import { enCellule } from '../sim/cachot';
import { avancer, creerMonde, quand, type Monde } from '../sim/monde';
import { REGLAGES } from '../sim/reglages';
import { lireHeure } from '../sim/temps';
import { trouverChemin } from '../sim/chemins';
import type { Pt } from '../sim/geo';
import { manger, ouverte, prixVente, type Boutique } from '../sim/economie';
import { acheterJoueur, dormir, litDeTaverne, couchageIci, heuresProposees, type Couchage, interditAuJoueur, maisonIci } from '../sim/joueur';
import { seRendre } from '../sim/loi';
import { OBJETS, place } from '../sim/objets';
import { repondreDemande } from '../sim/bandes';
import { campDuJoueur, repondreEmbuscade } from '../sim/embuscades';
import { bloque, NOMS_SOL, solA, vitesseSur } from '../sim/terrain';
import { foyer } from '../sim/propriete';
import { taverneDe, endroit } from '../sim/lieux';
import { estBanni } from '../sim/loi';

export type SorteDeNote = 'etape' | 'geste' | 'gene' | 'bug';
export interface Note { quand: string; t: number; sorte: SorteDeNote; texte: string }

const H = REGLAGES.dureeJournee / 24;
/** Ce qu'un message de refus a l'air d'être (« Impossible : … », « Il faut… », « Pas assez… »). */
const REFUS = /^(Impossible|Il faut|Pas |Tu n['’]as|Plus de place|On ne|Ce n['’]est pas|.* n['’]a plus|Ton coffre est plein|C['’]est plein)/;

export class Bot {
  m: Monde;
  notes: Note[] = [];
  /** Les étapes atteintes : le moment (temps de jeu) et le temps réel qu'un joueur y aurait mis. */
  etapes: { nom: string; t: number; reel: number }[] = [];
  /** Le temps réel (secondes) qu'un joueur humain aurait passé : la marche au rythme réel, les attentes accélérées (/ 120). */
  reel = 0;
  mesures = { faim: 0, nuitsParTerre: 0, nuitsTaverne: 0, nuitsChezSoi: 0, blocages: 0, arrestations: 0, assomme: 0, refus: new Map<string, number>(), marche: 0 };
  fini = false;
  /** Le dernier jour où il a parlé à celui qu'il veut gagner (une fois par jour). */
  jourParle = 0;
  /** Le dernier jour où il est allé à la louée (une fois par jour). */
  jourLouee = 0;
  private raisonBloque = '';
  private repere = { t: 0, d: 0 };
  private dernierFaim = false;

  constructor(readonly route: string, readonly graine: number) {
    this.m = creerMonde(graine);
  }

  // ─── Le journal ───
  noter(sorte: SorteDeNote, texte: string): void {
    const d = this.notes.at(-1);
    if (d && d.texte === texte && this.m.horloge.t - d.t < 3 * H) return; // (pas la même chose dix fois de suite)
    this.notes.push({ quand: quand(this.m), t: this.m.horloge.t, sorte, texte });
  }
  etape(nom: string): void {
    if (this.etapes.some((e) => e.nom === nom)) return;
    this.etapes.push({ nom, t: this.m.horloge.t, reel: this.reel });
    this.noter('etape', nom);
  }
  /** Le message d'un geste : un refus se compte (c'est ce qui agace un joueur). */
  dit(texte: string): string {
    if (texte && REFUS.test(texte)) { const k = texte.replace(/\d+/g, 'N').slice(0, 90); this.mesures.refus.set(k, (this.mesures.refus.get(k) ?? 0) + 1); this.noter('gene', texte); }
    return texte;
  }

  // ─── Le temps ───
  get heure(): number { return lireHeure(this.m.horloge).heure; }
  get jour(): number { return lireHeure(this.m.horloge).jour; }
  /** Un petit pas de temps (le joueur ne fait rien, ou marche). */
  pas(dx = 0, dy = 0, dt = 0.25): void {
    const j = this.m.joueur, avant: [number, number] = [j.x, j.y], dedansAvant = bloque(this.m.terrain, j.x, j.y);
    avancer(this.m, dt, dx, dy);
    // (Un joueur ne devrait jamais se retrouver dans une case qu'on ne traverse pas : un mur, l'eau, la roche.)
    if (!dedansAvant && bloque(this.m.terrain, j.x, j.y)) this.noter('bug', `je me retrouve dans ${NOMS_SOL[solA(this.m.terrain, j.x, j.y)] ?? 'un obstacle'} en (${j.x.toFixed(2)} ; ${j.y.toFixed(2)}), venant de (${avant[0].toFixed(2)} ; ${avant[1].toFixed(2)})${j.dort ? ', en dormant' : ''}${j.fiche.koJusqua !== null ? ', assommé' : ''}${j.geste ? ', occupé' : ''}${dx || dy ? ', en marchant' : ''}`);
    // Ce que le jeu dit au joueur (en bas de l'écran) : dans le journal.
    for (const e of this.m.evenements.splice(0)) this.noter('geste', e);
    this.reel += dt; // (quand le temps file, une seconde réelle en vaut 120)
  }
  /** Laisser passer le temps tant qu'on est occupé (un geste, le sommeil, assommé). */
  laisserFiler(max = 30 * H): void {
    const fin = this.m.horloge.t + max, t0 = this.m.horloge.t, quoi = this.m.joueur.dort ? 'dormi' : this.m.joueur.fiche.koJusqua !== null ? 'assommé' : 'occupé';
    while ((this.m.joueur.geste || this.m.joueur.dort || this.m.joueur.fiche.koJusqua !== null) && this.m.horloge.t < fin && !this.m.joueur.fiche.mort) {
      const s = this.m.joueur.geste?.serrure; // (la serrure : il regarde le curseur et appuie dans le vert)
      if (s && auCran(s)) { const t = pousserGoupille(this.m); if (t) this.noter('geste', t); }
      else this.pas(0, 0, s ? 0.1 : 0.5);
    }
    const h = (this.m.horloge.t - t0) / H;
    if (h > 10) this.noter('gene', `${quoi} ${h.toFixed(1)} h d'affilée (jusqu'à ${Math.floor(this.heure)} h)`);
  }
  /** Attendre jusqu'à une heure, à la vitesse normale ; une heure déjà passée (ou presque) : une heure de plus, pas jusqu'au lendemain. */
  attendreJusqua(heure: number): void {
    const h = this.heure, fin = this.m.horloge.t + (heure > h + 0.1 ? heure - h : 1) * H;
    while (this.m.horloge.t < fin) { if (this.interrompu()) return; this.pas(0, 0, 0.5); }
  }
  /** Se coucher, autant qu'il faut pour être reposé (au cachot : jusqu'à la sortie), et dormir. */
  private coucher(c: Couchage): string { return this.dit(dormir(this.m, c, heuresProposees(this.m, c))); }
  /** Attendre un moment (quelques heures). */
  attendreUnPeu(heures = 1): void { this.attendreJusqua(this.heure + heures); }

  // ─── Marcher ───
  /** Aller jusqu'à un point en marchant (le chemin le plus court ; comme un joueur qui sait où il va). Rend faux si bloqué. */
  aller(but: Pt, pres = 0.5, pourquoi = ''): boolean {
    const t0 = this.m.horloge.t, ok = this.allerSansNoter(but, pres, pourquoi);
    const h = (this.m.horloge.t - t0) / H;
    if (h > 2) this.noter('gene', `${h.toFixed(1)} h de marche pour ${pourquoi || 'aller quelque part'}`);
    return ok;
  }
  private allerSansNoter(but: Pt, pres: number, pourquoi: string): boolean {
    const j = this.m.joueur, nv = this.m.navigation;
    if (Math.hypot(j.x - but[0], j.y - but[1]) <= pres) return true;
    let essais = 0;
    while (essais < 4) {
      const chemin = trouverChemin(nv, [j.x, j.y], but);
      if (!chemin) { this.noter('bug', `pas de chemin vers ${pourquoi || `(${but[0].toFixed(1)} ; ${but[1].toFixed(1)})`} depuis (${j.x.toFixed(1)} ; ${j.y.toFixed(1)})`); return false; }
      chemin.push(but);
      let i = 0, dernier = [j.x, j.y], depuis = this.m.horloge.t;
      // Ce qu'il reste à marcher, le long du chemin (à vol d'oiseau, un détour en montagne passait pour un blocage : trouvé le 24/12).
      const reste = (k: number) => chemin.slice(k).reduce((s, p, n) => s + Math.hypot(p[0] - (n ? chemin[k + n - 1][0] : j.x), p[1] - (n ? chemin[k + n - 1][1] : j.y)), 0);
      this.repere = { t: this.m.horloge.t, d: reste(0) };
      this.raisonBloque = '';
      const debut = this.m.horloge.t;
      while (i < chemin.length) {
        if (this.interrompu()) return false;
        const p = chemin[i], dx = p[0] - j.x, dy = p[1] - j.y, d = Math.hypot(dx, dy);
        // (Un tournant se prend à son point : passé trop tôt, on bute dans l'angle du mur ; une case du chemin fait 0,1.)
        if (d < (i === chemin.length - 1 ? pres : 0.03)) { i++; continue; }
        // (Le pas qui mène juste au tournant, pas au-delà.)
        const pas = Math.max(0.01, Math.min(0.25, d / (REGLAGES.vitesseMarche * vitesseSur(this.m.terrain, j.x, j.y))));
        this.pas(dx / d, dy / d, pas);
        this.mesures.marche += pas;
        if (this.m.horloge.t - depuis > 6) {
          if (Math.hypot(j.x - dernier[0], j.y - dernier[1]) < 0.3) {
            // Bloqué : pourquoi ? (la case vers laquelle on va : un mur, une porte fermée, un bâtiment)
            const nx = j.x + (dx / d) * 0.15, ny = j.y + (dy / d) * 0.15, bat = this.m.terrain.batiments.find((x) => Math.abs(nx - x.x) <= x.w / 2 && Math.abs(ny - x.y) <= x.h / 2);
            this.raisonBloque = `vers (${nx.toFixed(2)} ; ${ny.toFixed(2)}) : ${NOMS_SOL[solA(this.m.terrain, nx, ny)] ?? '?'}${bloque(this.m.terrain, nx, ny) ? ' (infranchissable)' : ''}${interditAuJoueur(this.m)(nx, ny) ? ' (porte fermée pour moi)' : ''}${bat ? `, dans ${bat.nom}` : ''}`;
            // Comme au clavier : se décaler sur le côté (un angle, le bord d'un pont), puis reprendre.
            let degage = false;
            for (const a of [Math.PI / 3, -Math.PI / 3, Math.PI / 2, -Math.PI / 2, (2 * Math.PI) / 3, (-2 * Math.PI) / 3]) {
              const ux = Math.cos(a) * (dx / d) - Math.sin(a) * (dy / d), uy = Math.sin(a) * (dx / d) + Math.cos(a) * (dy / d), x0 = j.x, y0 = j.y;
              for (let k = 0; k < 4; k++) this.pas(ux, uy);
              for (let k = 0; k < 4; k++) this.pas(dx / d, dy / d);
              if (Math.hypot(j.x - x0, j.y - y0) > 0.25) { degage = true; break; }
            }
            dernier = [j.x, j.y]; depuis = this.m.horloge.t;
            if (degage) continue;
            break; // on recalcule
          }
          dernier = [j.x, j.y]; depuis = this.m.horloge.t;
        }
        if (this.m.horloge.t - debut > 12 * H) { this.noter('gene', `trop long d'aller ${pourquoi}`); return false; }
        // Une heure sans se rapprocher du but : on abandonne (une porte fermée, un détour impossible).
        if (this.m.horloge.t - this.repere.t > H) {
          const dBut = reste(i);
          if (dBut > this.repere.d - 1) { this.mesures.blocages++; this.noter('bug', `je n'arrive pas à atteindre ${pourquoi || 'mon but'} (il reste ${dBut.toFixed(1)} à marcher depuis une heure) — ${this.raisonBloque || 'sans raison visible'}`); return false; }
          this.repere = { t: this.m.horloge.t, d: dBut };
        }
      }
      if (Math.hypot(j.x - but[0], j.y - but[1]) <= pres + 0.05) return true;
      essais++;
    }
    this.mesures.blocages++;
    const e = endroit(j.x, j.y);
    this.noter('bug', `bloqué en allant ${pourquoi || 'quelque part'} : coincé à (${j.x.toFixed(1)} ; ${j.y.toFixed(1)})${e.nom ? `, ${e.nom}` : ''} — ${this.raisonBloque}`);
    return false;
  }
  /** Ce qui interrompt (on dort, assommé, mort, un garde qui somme de se rendre) : on le traite, et l'on rend vrai. */
  interrompu(): boolean {
    const m = this.m, j = m.joueur;
    if (j.fiche.mort) { this.noter('gene', 'je suis mort'); this.fini = true; return true; }
    if (m.sommation) { this.mesures.arrestations++; this.noter('gene', `un garde me somme de me rendre : ${this.dit(seRendre(m))}`); return true; }
    if (j.fiche.koJusqua !== null) { this.mesures.assomme++; this.noter('gene', 'assommé'); this.laisserFiler(); return true; }
    if (j.fiche.prisonnier) { while (j.fiche.prisonnier && !j.fiche.mort) { if (enCellule(m) && !j.dort) this.coucher(couchageIci(m)); this.pas(0, 0, 0.5); } return true; }
    if (m.demande) { this.noter('etape', `on vient me trouver (${m.demande.sorte}) : ${this.dit(repondreDemande(m, true))}`); return true; }
    if (m.embuscade) { const paie = j.fiche.bourse >= m.embuscade.peage; this.noter('gene', `des bandits m'arrêtent (péage ${m.embuscade.peage}) : ${this.dit(repondreEmbuscade(m, paie ? 'payer' : 'fuir'))}`); return true; }
    return false;
  }

  // ─── Survivre (ce que tout joueur fait, quelle que soit sa route) ───
  /** Manger, dormir. Rend vrai s'il a fallu s'en occuper. (veiller : il ne dort pas la nuit, seulement fatigué : le voleur.) */
  vivre(veiller = false): boolean {
    const m = this.m, f = m.joueur.fiche, h = this.heure;
    if (this.interrompu()) return true;
    // Manger : ce qu'on porte, sinon en acheter.
    if (f.faim < 40) {
      if (!this.dernierFaim) { this.mesures.faim++; this.dernierFaim = true; }
      if (manger(f)) return true;
      if (this.acheterAManger()) return true;
      if (f.faim < 15) this.noter('gene', `j'ai faim (${Math.round(f.faim)}) et je ne trouve rien à manger (${f.bourse} œufs d'or)`);
    } else this.dernierFaim = false;
    // Dormir : la nuit, ou fatigué.
    if (veiller ? f.fatigue < 10 : h >= 21 || h < 5 || f.fatigue < REGLAGES.fatigue.seuil) { this.dormir(); return true; }
    return false;
  }
  /** La boutique ouverte la plus proche qui vend à manger, et ce qu'on peut s'y payer. */
  acheterAManger(): boolean {
    const m = this.m, j = m.joueur;
    const ok = (b: Boutique) => ouverte(b) && !b.armurerie && !b.etalDuJoueur && !estBanni(m, b.royaume);
    const choix = m.economie.boutiques.filter(ok).flatMap((b) => b.vend.filter((id) => OBJETS[id].nourrit && id !== 'biere' && (b.stock[id] ?? 0) > 0 && prixVente(m.economie, b, id) <= j.fiche.bourse).map((id) => ({ b, id, d: Math.hypot(b.point[0] - j.x, b.point[1] - j.y) })))
      .sort((a, b) => a.d - b.d)[0];
    if (!choix) return false;
    if (choix.d > 60) return false;
    if (!this.aller(choix.b.point, 0.6, `acheter à manger (${choix.b.nom})`)) return false;
    if (!ouverte(choix.b)) { this.noter('gene', `${choix.b.nom} a fermé quand je suis arrivé`); return false; }
    const k = acheterJoueur(m, choix.b, choix.id, Math.min(3, place(j.fiche.sac, choix.id)));
    if (!k) { this.dit(`Impossible : acheter ${OBJETS[choix.id].nom} à ${choix.b.nom}`); return false; }
    this.noter('geste', `j'achète ${k} ${OBJETS[choix.id].nom} (${choix.b.nom})`);
    manger(j.fiche);
    return true;
  }
  /** Dormir : chez soi, sinon à la taverne (si l'on peut payer), sinon par terre. */
  dormir(): void {
    const m = this.m, j = m.joueur;
    for (const ref of foyer(m)) {
      const b = m.terrain.batiments.find((x) => x.ref === ref);
      if (b && this.aller(b.porte, 0.3, 'dormir chez moi') && maisonIci(m)) { const t = this.coucher(couchageIci(m)); if (j.dort) { this.mesures.nuitsChezSoi++; this.laisserFiler(); return; } this.noter('gene', t); }
    }
    // Bandit : une tente de son camp.
    const camp = campDuJoueur(m), tente = camp ? m.terrain.decors.filter((d) => d.dort?.length && d.carte === camp).sort((x, y) => Math.hypot(x.x - j.x, x.y - j.y) - Math.hypot(y.x - j.x, y.y - j.y))[0] : undefined;
    if (tente && this.aller([tente.x, tente.y + tente.h / 2 + 0.1], 0.15, 'dormir dans ma tente')) { this.coucher(couchageIci(m)); if (j.dort) { this.laisserFiler(); return; } }
    const r = endroit(j.x, j.y).royaume ?? 'plaines', tav = m.terrain.batiments.find((x) => x.ref === taverneDe(r));
    if (tav && j.fiche.bourse >= REGLAGES.vie.prixLit && this.aller(tav.porte, 0.4, 'dormir à la taverne')) {
      this.coucher(litDeTaverne(r));
      if (j.dort) { this.mesures.nuitsTaverne++; this.laisserFiler(); return; }
    }
    // Sans le sou : par terre, mais près de la taverne (pour être à l'heure à la louée), sinon là où l'on est.
    if (tav && endroit(j.x, j.y).royaume !== r) this.aller(tav.porte, 1.5, 'dormir près de la taverne');
    this.coucher(couchageIci(m));
    if (j.dort) { this.mesures.nuitsParTerre++; this.laisserFiler(); return; }
    // Pas sommeil (« tu n'as pas sommeil ») : on attend une heure.
    this.attendreUnPeu(1);
  }
}
