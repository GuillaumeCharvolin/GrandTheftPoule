// Le carnet (déc. 2026, décidé : « que tout soit dans le carnet ») : une mémoire, pas un manuel. Sept pages, chacune avec sa touche
// (entre crochets sur l'onglet : la touche ouvre le carnet directement à cette page) : Moi [Tab] · Sac [I] · Fabriquer [F] · Carte [M] ·
// Commandes [C] · Les gens [G] · Le savoir [K]. On le joue des deux mains (décidé : une main sur ZQSD, l'autre sur les flèches) :
// A / Tab : la page de gauche, de droite ; les flèches choisissent (une case, une recette, un lieu, une personne) ou font défiler ;
// Z / S zooment (la carte, les gens) ; E agit sur ce qui est choisi ; Échap ferme (seulement Échap : décidé).
import { estBandit } from '../sim/capacites';
import Phaser from 'phaser';
import { secondesDuGeste } from '../sim/geste';
import { COTE_VUE, ORIGINE_VUE, CASE_VUE } from '../sim/carnet';
import { type Monde } from '../sim/monde';
import { boire, commandesDuJoueur, fabriquer, recettesDuJoueur, reperesDuRole } from '../sim/joueur';
import { capacite, compter, meilleurOutil, OBJETS, PALIER_OUTIL, type IdObjet } from '../sim/objets';
import { manger } from '../sim/economie';
import { REGLAGES } from '../sim/reglages';
import { avisDe, avisEnMots, pourquoiDe, souvenirsDe } from '../sim/relations';
import { ageDe, maisonA } from '../sim/societe';
import { effetTrait, METIERS, nomTrait } from '../sim/traits';
import { prochainesEtapes } from '../sim/etapes';
import { grapheDesGens, lienEntre, type Noeud, type SorteDeLien } from '../sim/graphe';
import { endroit, ROYAUMES_DE_LA_CARTE } from '../sim/lieux';
import { pluriel, pronom, roleEnMots } from '../sim/mots';
import { COULEUR_ROYAUME } from './couleurs';
import { oeufs } from './panneaux';

const POLICE = 'DejaVu Sans, sans-serif', SERIF = 'DejaVu Serif, serif', ENCRE = '#2b2116', PALE = '#7a6a50';
export const PAGES = [
  { nom: 'Moi', touche: 'Tab' }, { nom: 'Sac', touche: 'I' }, { nom: 'Fabriquer', touche: 'F' }, { nom: 'Carte', touche: 'M' },
  { nom: 'Commandes', touche: 'C' }, { nom: 'Les gens', touche: 'G' }, { nom: 'Le savoir', touche: 'K' },
] as const;
export type Page = (typeof PAGES)[number]['nom'];

/** Les couleurs des liens (le graphe des gens). */
const COULEUR_LIEN: Record<SorteDeLien, number> = { couple: 0xd6337a, proches: 0x2e8b3d, amis: 0x7cbf6a, hostile: 0xe0846a, ennemis: 0xc0281c };
const NOM_LIEN: Record<SorteDeLien, string> = { couple: 'en couple', proches: 'proches', amis: 'amis', hostile: 'hostile (l’un des deux)', ennemis: 'ennemis' };
type Zone = { x: number; y: number; w: number; h: number };

export class PanneauCarnet {
  private c: Phaser.GameObjects.Container;
  private page: Page = 'Moi';
  private defile = 0;
  /** Ce qui est choisi sur chaque page (une case du sac, une recette, un lieu, une personne) ; le zoom de la carte et du graphe. */
  private choixSac = 0; private choixRecette = 0; private choixGens: string | null = null;
  private choixCarte: string | null = null; private zoomCarte = 1; private zoomGens = 1;
  private positions = new Map<string, [number, number]>();
  private toi: [number, number] = [0.5, 0.5];
  private touches: Phaser.Input.Keyboard.KeyboardPlugin;
  constructor(private s: Phaser.Scene, private m: Monde, private texCarte: string, private pasCarte: number, page: Page, private dire: (t: string) => void, private fermerTout: () => void) {
    this.page = page;
    this.c = s.add.container(0, 0).setDepth(60);
    this.touches = s.input.keyboard!;
    this.touches.on('keydown', this.clavier, this);
    s.input.on('wheel', this.molette, this);
    this.dessiner();
  }
  get pageOuverte(): Page { return this.page; }
  fermer(): void { this.touches.off('keydown', this.clavier, this); this.s.input.off('wheel', this.molette, this); this.c.destroy(); }
  allerA(p: Page): void { this.page = p; this.defile = 0; this.dessiner(); }
  ongletSuivant(sens = 1): void { const i = PAGES.findIndex((x) => x.nom === this.page); this.allerA(PAGES[(i + sens + PAGES.length) % PAGES.length].nom); }

  private molette = (_p: unknown, _o: unknown, _dx: number, dy: number) => {
    if (this.page === 'Carte') this.zoomer(dy < 0 ? 1 : -1);
    else if (this.page === 'Les gens') this.zoomer(dy < 0 ? 1 : -1);
    else { this.defile = Math.max(0, this.defile + (dy > 0 ? 3 : -3)); this.dessiner(); }
  };
  private zoomer(sens: number): void {
    if (this.page === 'Carte') this.zoomCarte = Phaser.Math.Clamp(this.zoomCarte * (sens > 0 ? 2 : 0.5), 1, 8);
    if (this.page === 'Les gens') this.zoomGens = Phaser.Math.Clamp(this.zoomGens * (sens > 0 ? 1.5 : 1 / 1.5), 1, 4);
    this.dessiner();
  }

  /** Le clavier dans le carnet (décidé : une main sur ZQSD, l'autre sur les flèches ; les mêmes touches partout) : A (et Tab, au HUD) :
   *  page de gauche (de droite) ; les flèches : choisir ; Z / S : zoomer (la carte, les gens) ; E : agir ; Échap : fermer. */
  private clavier(ev: KeyboardEvent): void {
    const k = ev.key.toLowerCase();
    if (k === 'a') { this.ongletSuivant(-1); return; }
    if (k === 'z' || k === 'w') { this.zoomer(1); return; }
    if (k === 's') { this.zoomer(-1); return; }
    const fl: Record<string, [number, number]> = { arrowup: [0, -1], arrowdown: [0, 1], arrowleft: [-1, 0], arrowright: [1, 0] };
    const d = fl[k];
    if (!d) return;
    ev.preventDefault?.();
    switch (this.page) {
      case 'Sac': { const n = this.m.joueur.fiche.sac.cases.length; this.choixSac = Phaser.Math.Clamp(this.choixSac + d[0] + d[1] * 6, 0, n - 1); break; }
      case 'Fabriquer': this.choixRecette = Phaser.Math.Clamp(this.choixRecette + d[1] + d[0], 0, recettesDuJoueur(this.m).length - 1); break;
      case 'Carte': { const pts = this.pointsDeCarte(), de = pts.find((x) => x.id === this.choixCarte) ?? pts.find((x) => x.id === 'toi')!; this.choixCarte = voisin(pts, [de.x, de.y], d, this.choixCarte) ?? this.choixCarte; break; }
      case 'Les gens': this.choixGens = this.voisinDans(d); break;
      default: this.defile = Math.max(0, this.defile + d[1] * 3);
    }
    this.dessiner();
  }

  /** E dans le carnet : agir sur ce qui est choisi (manger, boire, fabriquer). Rend faux s'il n'y a rien à faire (alors E ferme). */
  agir(): boolean {
    if (this.page === 'Sac') { const c = this.m.joueur.fiche.sac.cases[this.choixSac]; if (c && OBJETS[c.id].nourrit) { this.utiliser(this.choixSac); return true; } }
    if (this.page === 'Fabriquer') { const x = recettesDuJoueur(this.m)[this.choixRecette]; if (x && !x.manque) { this.dire(fabriquer(this.m, this.choixRecette)); this.fermerTout(); return true; } }
    return false;
  }

  dessiner(): void {
    const { s } = this;
    this.c.removeAll(true);
    const W = s.scale.width - 24, H = s.scale.height - 24, x0 = 12, y0 = 12;
    this.c.add(s.add.rectangle(x0, y0, W, H, 0x3a2a1a, 0.97).setOrigin(0).setStrokeStyle(3, 0x8a6a3e));
    this.c.add(s.add.rectangle(x0 + 10, y0 + 46, W - 20, H - 80, 0xefe3c6, 1).setOrigin(0));
    // Les onglets, chacun avec sa touche.
    let x = x0 + 14;
    for (const p of PAGES) {
      const ici = p.nom === this.page;
      const t = s.add.text(x, y0 + 12, `${p.nom} [${p.touche}]`, { fontFamily: SERIF, fontSize: '15px', color: ici ? ENCRE : '#f3ecd9', backgroundColor: ici ? '#efe3c6' : '#5a4630', padding: { x: 10, y: 5 } })
        .setInteractive({ useHandCursor: true }).on('pointerdown', () => this.allerA(p.nom));
      this.c.add(t);
      x += t.width + 6;
    }
    const aide: Record<Page, string> = {
      Moi: '↑ ↓ : faire défiler',
      Sac: '← → ↑ ↓ : choisir une case · E (ou clic) : manger, boire',
      Fabriquer: '↑ ↓ : choisir une recette · E (ou clic) : fabriquer (une barre ; bouger arrête)',
      Carte: '← → ↑ ↓ : passer d’un lieu à l’autre (ou clic) · Z / S (ou molette) : zoomer',
      Commandes: '↑ ↓ : faire défiler',
      'Les gens': '← → ↑ ↓ : passer d’une personne à l’autre (ou clic) · Z / S (ou molette) : zoomer',
      'Le savoir': '↑ ↓ : faire défiler',
    };
    this.c.add(s.add.text(x0 + W / 2, y0 + H - 18, `${aide[this.page]} · A / Tab : page de gauche, de droite · Échap : fermer`, { fontFamily: POLICE, fontSize: '12px', color: '#e0d2b0' }).setOrigin(0.5));
    const z: Zone = { x: x0 + 26, y: y0 + 60, w: W - 52, h: H - 110 };
    switch (this.page) {
      case 'Moi': return this.pageMoi(z);
      case 'Sac': return this.pageSac(z);
      case 'Fabriquer': return this.pageFabriquer(z);
      case 'Carte': return this.carte(z);
      case 'Les gens': return this.pageGens(z);
      default: return this.texte(z, this.page === 'Commandes' ? this.lignesCommandes() : this.lignesSavoir());
    }
  }

  // ─── Les pages de texte ───
  private texte(z: Zone, lignes: string[], largeur = z.w): void {
    const parPage = Math.floor(z.h / 19);
    this.defile = Math.min(this.defile, Math.max(0, lignes.length - parPage));
    this.c.add(this.s.add.text(z.x, z.y, lignes.slice(this.defile, this.defile + parPage).join('\n'), { fontFamily: POLICE, fontSize: '13px', color: ENCRE, lineSpacing: 4, wordWrap: { width: largeur } }));
  }
  private titre(x: number, y: number, t: string): number { this.c.add(this.s.add.text(x, y, t, { fontFamily: SERIF, fontSize: '16px', color: '#5a3a12', fontStyle: 'bold' })); return y + 26; }

  /** Moi : ton état, qui tu es, où aller ensuite. */
  private pageMoi(z: Zone): void {
    const { s, m } = this, j = m.joueur, f = j.fiche, gauche = z.w * 0.5;
    const barre = (v: number) => '■'.repeat(Math.round(v / 10)) + '□'.repeat(10 - Math.round(v / 10));
    let y = this.titre(z.x, z.y, 'Ton état');
    const recherche = Object.entries(f.etoiles).filter(([, n]) => n > 0).map(([r, n]) => `${r} ${'★'.repeat(n)}${n >= 3 ? ' (banni)' : ''}`);
    const etat = [
      `❤ vie       ${barre((100 * f.pv) / Math.max(1, f.pvMax))}`,
      `🍲 faim      ${barre(f.faim)} ${f.faim > 70 ? 'rassasié' : f.faim > 35 ? 'tu as faim' : f.faim > 0 ? 'affamé' : 'tu meurs de faim'}`,
      `💤 fatigue   ${barre(f.fatigue)} ${f.fatigue < REGLAGES.fatigue.seuil ? 'fatigué' : 'reposé'}`,
      `🥚 ${oeufs(f.bourse)}`,
      `★ ${recherche.length ? `recherché : ${recherche.join(' · ')}` : 'recherché nulle part'}`,
    ];
    this.c.add(s.add.text(z.x, y, etat.join('\n'), { fontFamily: POLICE, fontSize: '13px', color: ENCRE, lineSpacing: 5 }));
    y += etat.length * 21 + 12;
    y = this.titre(z.x, y, 'Qui tu es');
    const ma = maisonA(m.societe, 'joueur'), cj = f.conjoint ? m.habitants.find((h) => h.p.id === f.conjoint) : undefined;
    const qui = [
      `Ta place : ${j.place ? `${j.place.nom} (${j.place.place.role}, ${j.place.place.royaume})` : 'aucune : tu es journalier'}`,
      `Ta maison : ${ma ? `${ma.nom} (stade ${ma.stade})` : 'aucune'}${cj ? ` · marié${pronom(cj.p) === 'elle' ? '' : ''} à ${cj.p.prenom} ${cj.p.nom}${cj.fiche.mort ? ' (†)' : ''}` : ''}`,
      `Hauts faits : ${f.hautsFaits.length ? f.hautsFaits.join(', ') : 'aucun'}`,
      '', 'Tes traits :',
      ...(f.traits.length ? f.traits.map((t) => `• ${nomTrait(t)} : ${effetTrait(t)}`) : ['• aucun pour l’instant : on en gagne en pratiquant un métier, et par ce qui nous arrive']),
      ...Object.entries(f.pratique).filter(([r, h]) => METIERS.includes(r) && h > 0 && !f.traits.includes(`habile:${r}`))
        .map(([r, h]) => { const k = h / REGLAGES.traits.habileApres; return `• tu apprends le métier de ${r} : ${k < 0.25 ? 'tu débutes' : k < 0.6 ? 'tu commences à le connaître' : 'tu y es presque habile'}`; }),
    ];
    this.c.add(s.add.text(z.x, y, qui.join('\n'), { fontFamily: POLICE, fontSize: '13px', color: ENCRE, lineSpacing: 4, wordWrap: { width: gauche - 30 } }));
    // Où aller ensuite : des cartes.
    const xd = z.x + gauche;
    let yd = this.titre(xd, z.y, 'Où aller ensuite');
    for (const e of prochainesEtapes(m)) {
      const t = s.add.text(xd + 12, yd + 8, e.comment, { fontFamily: POLICE, fontSize: '13px', color: ENCRE, lineSpacing: 3, wordWrap: { width: z.w - gauche - 40 } });
      const tt = s.add.text(xd + 12, yd + 8, e.titre, { fontFamily: SERIF, fontSize: '14px', color: '#5a3a12', fontStyle: 'bold' });
      t.setY(yd + 8 + tt.height + 4);
      const h = tt.height + t.height + 22;
      this.c.add(s.add.rectangle(xd, yd, z.w - gauche - 10, h, 0xe4d4ad, 1).setOrigin(0).setStrokeStyle(1, 0xb59a6a));
      this.c.add([tt, t]);
      yd += h + 10;
    }
  }

  /** Le sac : les cases ; à droite, ce qui est choisi. */
  private pageSac(z: Zone): void {
    const { s, m } = this, sac = m.joueur.fiche.sac, cote = 62, gap = 8, cols = 6;
    const noms: Record<string, string> = { poches: 'tes poches', besace: 'ta besace', sac: 'ton sac', sac_marchand: 'ton sac de marchand' };
    let y = this.titre(z.x, z.y, `${noms[sac.taille][0].toUpperCase()}${noms[sac.taille].slice(1)} (${capacite(sac.taille)} cases) · 🥚 ${oeufs(m.joueur.fiche.bourse)}`);
    const pal = meilleurOutil(sac), outil = (['', 'outil', 'outil_pierre', 'outil_fer'] as const)[pal];
    const epee = compter(sac, 'arme') > 0 ? `🗡 épée (encore ~${m.joueur.fiche.arme} coups)` : '🗡 pas d’épée (à mains nues)';
    this.c.add(s.add.text(z.x, y, `Équipé : ${outil ? `${OBJETS[outil].icone} ${OBJETS[outil].nom} (le meilleur de ton sac : tu t'en sers tout seul)` : '✋ pas d’outil (à la main, lentement)'} · ${epee}`, { fontFamily: POLICE, fontSize: '12px', color: PALE }));
    y += 28;
    this.choixSac = Math.min(this.choixSac, sac.cases.length - 1);
    sac.cases.forEach((c, i) => {
      const x = z.x + (i % cols) * (cote + gap), yy = y + Math.floor(i / cols) * (cote + gap), choisi = i === this.choixSac;
      const r = s.add.rectangle(x, yy, cote, cote, 0x4a3d2c).setOrigin(0).setStrokeStyle(choisi ? 4 : 2, choisi ? 0xf2c94c : 0x8a7a5a);
      r.setInteractive({ useHandCursor: true }).on('pointerdown', () => { this.choixSac = i; if (c && OBJETS[c.id].nourrit) this.utiliser(i); else this.dessiner(); });
      this.c.add(r);
      if (!c) return;
      this.c.add(s.add.text(x + cote / 2, yy + cote / 2 - 4, OBJETS[c.id].icone, { fontSize: '28px' }).setOrigin(0.5));
      this.c.add(s.add.text(x + cote - 4, yy + cote - 2, String(c.n), { fontFamily: POLICE, fontSize: '13px', color: '#fff', stroke: '#000', strokeThickness: 3 }).setOrigin(1, 1));
    });
    // Ce qui est choisi.
    const xd = z.x + cols * (cote + gap) + 30, c = sac.cases[this.choixSac];
    let yd = this.titre(xd, z.y + 54, c ? `${OBJETS[c.id].icone} ${OBJETS[c.id].nom}` : 'Une case vide');
    if (c) {
      const o = OBJETS[c.id], L = [`${c.n} ${pluriel(o.nom, c.n)} (${o.pile} au plus par case)`];
      if (o.nourrit) L.push(`Ça nourrit (${o.nourrit}).`, c.id === 'biere' ? 'E : la boire (moins fatigué ; trop, et l’on est ivre).' : 'E : la manger.');
      if (PALIER_OUTIL[c.id]) L.push(`Un outil (palier ${PALIER_OUTIL[c.id]}) : on récolte plus vite ; le meilleur du sac sert tout seul.`);
      if (c.id === 'arme') L.push('Une épée : on frappe plus fort ; elle s’use en frappant.');
      if (c.id === 'poule') L.push('La poule aux œufs d’or : elle pond chaque matin chez qui la tient. Tout le monde la veut.');
      if (o.sorte === 'matiere') L.push('Une matière : elle se vend à qui en achète (les boutiques, les marchés), ou sert à fabriquer (F).');
      this.c.add(s.add.text(xd, yd, L.join('\n'), { fontFamily: POLICE, fontSize: '13px', color: ENCRE, lineSpacing: 4, wordWrap: { width: z.x + z.w - xd } }));
    }
  }
  /** Manger ou boire ce qui est dans cette case. */
  private utiliser(i: number): void {
    const m = this.m, c = m.joueur.fiche.sac.cases[i];
    if (!c) return;
    if (c.id === 'biere') { this.dire(boire(m)); this.dessiner(); return; }
    // On mange d'abord ce qui est dans cette case.
    const autres = m.joueur.fiche.sac.cases.map((x) => x);
    m.joueur.fiche.sac.cases = m.joueur.fiche.sac.cases.map((x) => (x && x.id === c.id ? x : null));
    const mange = manger(m.joueur.fiche);
    m.joueur.fiche.sac.cases = autres.map((x) => (x && x.n > 0 ? x : null));
    this.dire(mange ? `Tu manges : ${OBJETS[mange].nom}.` : '');
    this.dessiner();
  }

  /** Fabriquer : les recettes ; à droite, celle qui est choisie. */
  private pageFabriquer(z: Zone): void {
    const { s, m } = this, liste = recettesDuJoueur(m);
    let y = this.titre(z.x, z.y, 'Fabriquer');
    this.c.add(s.add.text(z.x, y, 'Tout le monde peut tout faire, lentement ; à ton atelier (ta place), tu vas plus vite. Le temps passe pendant qu’on fabrique.', { fontFamily: POLICE, fontSize: '12px', color: PALE }));
    y += 26;
    this.choixRecette = Math.min(this.choixRecette, liste.length - 1);
    liste.forEach((x, i) => {
      const o = OBJETS[x.r.sortie], choisi = i === this.choixRecette;
      const t = s.add.text(z.x, y + i * 28, `${o.icone} ${o.nom}`, { fontFamily: POLICE, fontSize: '14px', color: x.manque ? PALE : ENCRE, backgroundColor: choisi ? '#f2d98a' : undefined, padding: { x: 6, y: 3 } });
      t.setInteractive({ useHandCursor: true }).on('pointerdown', () => { if (this.choixRecette === i) this.agir(); else { this.choixRecette = i; this.dessiner(); } });
      this.c.add(t);
    });
    const x = liste[this.choixRecette];
    if (!x) return;
    const xd = z.x + z.w * 0.4, o = OBJETS[x.r.sortie];
    let yd = this.titre(xd, z.y + 52, `${o.icone} ${o.nom}`);
    const ent = Object.entries(x.r.entrees).map(([id, n]) => { const a = compter(m.joueur.fiche.sac, id as IdObjet); return `• ${n} ${pluriel(OBJETS[id as IdObjet].nom, n!)} ${OBJETS[id as IdObjet].icone} (tu en as ${a})${a >= n! ? ' ✓' : ''}`; });
    const L = ['Il faut :', ...ent, '', `≈ ${Math.round(secondesDuGeste(m, { sorte: 'fabrique', id: x.r.sortie, heures: x.heures }))} s (${x.heures === REGLAGES.vie.heuresSpecialiste ? 'à ton atelier' : `lentement : c’est le métier de ${x.r.metier}`})`, '', x.manque ? `Pas encore : ${x.manque}.` : 'E (ou clic) : fabriquer.'];
    this.c.add(s.add.text(xd, yd, L.join('\n'), { fontFamily: POLICE, fontSize: '13px', color: ENCRE, lineSpacing: 4 }));
    yd += 0;
  }

  /** Les commandes : en cours (ce qui manque), terminées. */
  private lignesCommandes(): string[] {
    const m = this.m, L: string[] = ['EN COURS'];
    const miennes = commandesDuJoueur(m);
    if (!miennes.length) L.push('Aucune. On les prend sur l’ardoise de la taverne, à la louée (7 h-8 h).');
    for (const x of miennes) {
      const a = compter(m.joueur.fiche.sac, x.objet);
      L.push(`• ${x.n} ${pluriel(OBJETS[x.objet].nom, x.n)} ${OBJETS[x.objet].icone} pour ${x.boutique.nom} · ${oeufs(x.prixUnite)} pièce (${oeufs(x.n * x.prixUnite)} en tout) · avant la fin du jour ${x.echeance}`);
      L.push(`   tu en as ${a}${a >= x.n ? ' : va les livrer (E : commercer → livrer)' : ` : il en manque ${x.n - a}`}`);
    }
    L.push('', 'TERMINÉES');
    const c = m.joueur.carnet;
    if (!c.commandes.length) L.push('Aucune.');
    for (const x of [...c.commandes].reverse()) L.push(`• ${x.quand} : ${x.texte}`);
    return L;
  }

  /** Le savoir : les lieux, les royaumes, ce qu'on a appris aux lieux de savoir. */
  private lignesSavoir(): string[] {
    const m = this.m, c = m.joueur.carnet, L: string[] = ['LES LIEUX QUE TU CONNAIS (les panneaux, ce que tu as découvert)'];
    if (!c.lieux.size) L.push('Aucun : lis les panneaux à l’entrée des villes et des forêts (E).');
    for (const l of c.lieux.values()) L.push(`• ${l.nom} (${l.appris})`);
    L.push('', 'LES ROYAUMES (ceux que tu y as rencontrés)');
    for (const r of ROYAUMES_DE_LA_CARTE) {
      const connus = m.habitants.filter((h) => h.p.royaume === r && c.gens.has(h.p.id));
      const chefs = connus.filter((h) => ['roi', 'capitaine', 'intendant'].includes(h.p.role)).map((h) => `${roleEnMots(h.p)} : ${h.p.prenom} ${h.p.nom}`);
      L.push(`• ${r} : ${connus.length} ${pluriel('personne', connus.length)} ${connus.length > 1 ? 'rencontrées' : 'rencontrée'}${chefs.length ? ` · ${chefs.join(' · ')}` : ''}`);
    }
    L.push('', 'CE QUE TU AS APPRIS AUX LIEUX DE SAVOIR (parle à l’intendant, au capitaine, à l’aubergiste du comptoir ; ou prends leur place)');
    if (!c.savoirs.size) L.push('Rien encore.');
    for (const x of c.savoirs.values()) { L.push(`${x.titre.toUpperCase()} (${x.appris})`); for (const l of x.lignes) L.push(`   ${l}`); }
    return L;
  }

  // ─── Les gens : le graphe ───
  /** Où dessiner chacun (de 0 à 1, dans la zone) : les royaumes et les camps autour, toi au milieu ; dans chaque groupe, les importants au centre. */
  private placer(noeuds: Noeud[], w = 800, h = 560): void {
    this.positions.clear();
    const m = this.m, t = m.terrain, L = t.n * t.tuile;
    // Les groupes sur un anneau, bien espacés, dans l'ordre où ils sont sur la carte autour de la guilde (décidé : « pas la géographie
    // parfaitement, la cohérence » — le Pays de Dun entre la plaine et la montagne) ; la guilde au milieu, un peu plus bas ; toi au-dessus.
    const groupes = [...new Set(noeuds.map((n) => n.groupe))];
    const geo = new Map<string, [number, number]>();
    for (const g of groupes) {
      const gens = m.habitants.filter((h) => !h.fiche.mort && (estBandit(h.p) ? h.p.maison : h.p.royaume) === g);
      const ps = (gens.length ? gens : noeuds.filter((n) => n.groupe === g).map((n) => n.h)).map((h) => h.couchage ?? [h.x, h.y]);
      geo.set(g, [ps.reduce((a, p) => a + p[0], 0) / ps.length, ps.reduce((a, p) => a + p[1], 0) / ps.length]);
    }
    const autour = groupes.filter((g) => g !== 'hors');
    const milieu = geo.get('hors') ?? [t.x0 + L / 2, t.y0 + L / 2];
    const angle = (g: string) => Math.atan2(geo.get(g)![1] - milieu[1], geo.get(g)![0] - milieu[0]);
    autour.sort((x, y) => angle(x) - angle(y));
    // Le tour : des angles réguliers, tournés pour coller au mieux aux vrais angles (la moyenne des écarts).
    const n = autour.length, pas = (2 * Math.PI) / Math.max(1, n);
    const decal = Math.atan2(autour.reduce((a, g, i) => a + Math.sin(angle(g) - i * pas), 0), autour.reduce((a, g, i) => a + Math.cos(angle(g) - i * pas), 0));
    const centres = new Map<string, [number, number]>();
    autour.forEach((g, i) => { const a = decal + i * pas; centres.set(g, [0.5 + 0.36 * Math.cos(a), 0.5 + 0.37 * Math.sin(a)]); });
    if (groupes.includes('hors')) centres.set('hors', [0.5, 0.6]);
    this.toi = groupes.includes('hors') ? [0.5, 0.42] : [0.5, 0.5];
    for (const [g, [cx, cy]] of centres) {
      const membres = noeuds.filter((n) => n.groupe === g).sort((a, b) => Number(b.important) - Number(a.important) || a.h.p.prenom.localeCompare(b.h.p.prenom));
      // Des anneaux, en pixels (chacun a la place d'écrire son nom) : les importants au centre.
      let k = 0, anneau = 0;
      while (k < membres.length) {
        const imp = membres.slice(k).filter((x) => x.important).length;
        const r = anneau === 0 ? (imp <= 1 ? 0 : 26) : 26 + anneau * 34;
        const place = anneau === 0 ? Math.max(1, imp) : Math.max(6, Math.floor((2 * Math.PI * r) / 46));
        for (let i = 0; i < place && k < membres.length; i++, k++) {
          const a = (2 * Math.PI * i) / place + anneau * 0.5;
          this.positions.set(membres[k].id, [cx + (r * Math.cos(a)) / w, cy + (r * Math.sin(a)) / h]);
        }
        anneau++;
      }
    }
  }
  /** Passer à la personne la plus proche dans une direction (les flèches). */
  private voisinDans(d: [number, number]): string | null {
    const { noeuds } = grapheDesGens(this.m);
    if (!this.positions.size) this.placer(noeuds, this.s.scale.width * 0.66, this.s.scale.height - 140);
    const de = this.choixGens && this.positions.get(this.choixGens) ? this.positions.get(this.choixGens)! : this.toi;
    const pts = noeuds.filter((n) => this.positions.has(n.id)).map((n) => ({ id: n.id, x: this.positions.get(n.id)![0], y: this.positions.get(n.id)![1] }));
    return voisin(pts, de, d, this.choixGens) ?? this.choixGens;
  }
  private pageGens(z: Zone): void {
    const { s, m } = this, { noeuds, aretes } = grapheDesGens(m);
    const largeur = z.w * 0.68, zg: Zone = { x: z.x, y: z.y, w: largeur, h: z.h };
    if (!noeuds.length) { this.texte(z, ['Tu n’as encore rencontré personne : E près de quelqu’un pour lui parler.']); return; }
    this.placer(noeuds, zg.w, zg.h);
    if (this.choixGens && !this.positions.has(this.choixGens)) this.choixGens = null;
    // Le zoom : autour de la personne choisie (sinon, du centre).
    const centre = (this.choixGens && this.positions.get(this.choixGens)) || [0.5, 0.5];
    const ecran = (p: [number, number]): [number, number] => [zg.x + zg.w * (0.5 + (p[0] - (this.zoomGens > 1 ? centre[0] : 0.5)) * this.zoomGens), zg.y + zg.h * (0.5 + (p[1] - (this.zoomGens > 1 ? centre[1] : 0.5)) * this.zoomGens)];
    const g = s.add.graphics();
    const masque = s.make.graphics({}, false).fillRect(zg.x, zg.y, zg.w, zg.h);
    const clip = masque.createGeometryMask();
    // Les noms des groupes.
    const vus = new Set<string>();
    for (const n of noeuds) {
      if (vus.has(n.groupe)) continue;
      vus.add(n.groupe);
      const ps = noeuds.filter((x) => x.groupe === n.groupe).map((x) => this.positions.get(x.id)!);
      const cx = ps.reduce((a, p) => a + p[0], 0) / ps.length, top = Math.min(...ps.map((p) => p[1]));
      const [ex, ey] = ecran([cx, top]);
      const coul = COULEUR_ROYAUME[n.groupe];
      this.c.add(s.add.text(ex, Math.max(zg.y + 10, ey - 30), n.nomGroupe.toUpperCase(), { fontFamily: SERIF, fontSize: '13px', color: coul !== undefined ? `#${coul.toString(16).padStart(6, '0')}` : '#5a5a5a', fontStyle: 'bold' }).setOrigin(0.5).setMask(clip));
    }
    // Les liens (la vérité) ; ceux de la personne choisie ressortent.
    const choisi = this.choixGens;
    for (const a of aretes) {
      const pa = ecran(this.positions.get(a.a)!), pb = ecran(this.positions.get(a.b)!), sien = !!choisi && (a.a === choisi || a.b === choisi);
      const ep = a.sorte === 'proches' || a.sorte === 'couple' || a.sorte === 'ennemis' ? 3 : 1.5;
      g.lineStyle(sien ? ep + 1.5 : ep, COULEUR_LIEN[a.sorte], choisi ? (sien ? 1 : 0.12) : 0.55).lineBetween(pa[0], pa[1], pb[0], pb[1]);
    }
    // Toi, au milieu (sans zoom) ; et ce que chacun pense de toi (seulement pour la personne choisie, pour ne pas tout couvrir).
    const toi = ecran(this.toi);
    if (choisi) {
      const n = noeuds.find((x) => x.id === choisi);
      const P = REGLAGES.relations.paliers;
      if (n?.avisSurToi !== null && n?.avisSurToi !== undefined && (n.avisSurToi >= P.ami || n.avisSurToi <= P.hostile)) {
        const p = ecran(this.positions.get(choisi)!);
        g.lineStyle(2, n.avisSurToi >= P.ami ? 0x7cbf6a : 0xe0846a, 0.9).lineBetween(toi[0], toi[1], p[0], p[1]);
      }
    }
    g.fillStyle(0xf2c94c, 1).fillCircle(toi[0], toi[1], 11).lineStyle(2, 0x2b2116, 1).strokeCircle(toi[0], toi[1], 11);
    g.setMask(clip);
    this.c.add(g);
    this.c.add(s.add.text(toi[0], toi[1] + 14, 'toi', { fontFamily: POLICE, fontSize: '11px', color: ENCRE, fontStyle: 'bold' }).setOrigin(0.5, 0).setMask(clip));
    // Les gens.
    for (const n of noeuds) {
      const [px, py] = ecran(this.positions.get(n.id)!), r = n.important ? 9 : 6, est = n.id === choisi;
      const coul = n.rencontre && !n.mort ? COULEUR_ROYAUME[n.h.p.royaume] ?? 0x5a5a5a : 0xb8b0a0;
      const rond = s.add.circle(px, py, r, coul).setStrokeStyle(est ? 4 : 1.5, est ? 0xf2c94c : 0x2b2116).setMask(clip);
      rond.setInteractive({ useHandCursor: true }).on('pointerdown', () => { this.choixGens = n.id; this.dessiner(); });
      this.c.add(rond);
      if (n.icone) this.c.add(s.add.text(px, py, n.icone, { fontSize: '10px' }).setOrigin(0.5).setMask(clip));
      const taille = this.zoomGens >= 2 || n.important || est ? '11px' : '10px';
      this.c.add(s.add.text(px, py + r + 1, n.rencontre ? n.h.p.prenom : '?', { fontFamily: POLICE, fontSize: taille, color: n.rencontre ? ENCRE : PALE }).setOrigin(0.5, 0).setMask(clip));
    }
    // La légende.
    const xl = z.x + largeur + 20;
    let yl = z.y + z.h - 120;
    this.c.add(s.add.text(xl, yl - 22, 'Les liens (ce qui est vrai) :', { fontFamily: POLICE, fontSize: '12px', color: ENCRE, fontStyle: 'bold' }));
    for (const k of Object.keys(COULEUR_LIEN) as SorteDeLien[]) {
      const lg = s.add.graphics().lineStyle(3, COULEUR_LIEN[k], 1).lineBetween(xl, yl + 8, xl + 26, yl + 8);
      this.c.add(lg);
      this.c.add(s.add.text(xl + 32, yl, NOM_LIEN[k], { fontFamily: POLICE, fontSize: '12px', color: ENCRE }));
      yl += 18;
    }
    this.c.add(s.add.text(xl, yl + 4, 'En gris : un personnage important (👑 🛡 📜 ⚔) que tu n’as pas encore rencontré.', { fontFamily: POLICE, fontSize: '11px', color: PALE, wordWrap: { width: z.x + z.w - xl } }));
    // La fiche de la personne choisie.
    this.ficheGens(xl, z.y, z.x + z.w - xl, choisi ? noeuds.find((x) => x.id === choisi) ?? null : null);
  }
  private ficheGens(x: number, y: number, w: number, n: Noeud | null): void {
    const { s, m } = this;
    if (!n) {
      // Personne de choisi : tes amis et tes ennemis (décidé, 21/12), et pourquoi.
      const yy = this.titre(x, y, 'Tes amis, tes ennemis');
      const P = REGLAGES.relations.paliers, r = m.societe.relations;
      const connus = m.habitants.filter((o) => !o.fiche.mort && m.joueur.carnet.gens.has(o.p.id)).map((o) => ({ o, a: avisDe(r, o.p.id, 'joueur') }));
      const ligne = (x0: { o: (typeof connus)[number]['o']; a: number }) => `• ${x0.o.p.prenom} ${x0.o.p.nom} (${Math.round(x0.a)}) : ${pourquoiDe(r, x0.o.p.id, 'joueur')}`;
      const amis = connus.filter((c) => c.a >= P.ami).sort((a, b) => b.a - a.a), ennemis = connus.filter((c) => c.a <= P.hostile).sort((a, b) => a.a - b.a);
      const L = ['Ceux qui t’apprécient :', ...(amis.length ? amis.slice(0, 7).map(ligne) : ['  personne encore']), '', 'Ceux qui t’en veulent :', ...(ennemis.length ? ennemis.slice(0, 7).map(ligne) : ['  personne']),
        '', 'Choisis quelqu’un (les flèches, ou un clic) : sa fiche, et ce qu’il pense de toi.'];
      this.c.add(s.add.text(x, yy, L.join('\n'), { fontFamily: POLICE, fontSize: '12px', color: ENCRE, lineSpacing: 3, wordWrap: { width: w } }));
      return;
    }
    const h = n.h;
    let yy = this.titre(x, y, `${n.icone ? `${n.icone} ` : ''}${n.rencontre ? `${h.p.prenom} ${h.p.nom}` : '? (pas encore rencontré)'}`);
    const L: string[] = [`${n.role}, ${n.nomGroupe}${n.rencontre ? `, ${Math.floor(ageDe(h, m.horloge))} ans` : ''}${n.mort ? ' — mort' : ''}`];
    if (!n.rencontre) L.push('', `Tu sais qu’il y a un ${n.role} ici. Va lui parler pour en savoir plus.`);
    else {
      L.push(`Traits : ${h.fiche.traits.length ? h.fiche.traits.map((t) => nomTrait(t, h.p.genre)).join(', ') : 'rien de marquant'}`);
      L.push(`${pronom(h.p) === 'elle' ? 'Elle' : 'Il'} ${avisEnMots(n.avisSurToi ?? undefined)}${n.avisSurToi !== null ? ` (${Math.round(n.avisSurToi)})` : ''}.`);
      // Pourquoi (décidé, 21/12 : entre toi et chacun, le détail ; entre les autres, seulement la valeur).
      const r = m.societe.relations, sv = souvenirsDe(r, h.p.id, 'joueur').slice(0, 5);
      const quand = (d: number) => { const j = Math.floor(r.jour) - Math.floor(d); return j <= 0 ? 'aujourd’hui' : j === 1 ? 'hier' : `il y a ${j} jours`; };
      for (const x of sv) L.push(`  ${x.valeur > 0 ? '+' : '−'}${Math.max(1, Math.round(Math.abs(x.valeur)))} ${x.texte} (${quand(x.depuis)})`);
      L.push(`Fait : ${h.intention?.activite ?? '…'}`);
      const liens = m.habitants.filter((o) => o !== h && !o.fiche.mort && m.joueur.carnet.gens.has(o.p.id)).map((o) => ({ o, l: lienEntre(m, h, o) })).filter((x) => x.l);
      if (liens.length) { L.push('', 'Ses liens :'); for (const x of liens.slice(0, 12)) L.push(`• ${NOM_LIEN[x.l!]} : ${x.o.p.prenom} ${x.o.p.nom}`); }
    }
    this.c.add(s.add.text(x, yy, L.join('\n'), { fontFamily: POLICE, fontSize: '12px', color: ENCRE, lineSpacing: 3, wordWrap: { width: w } }));
    yy += 0;
  }

  // ─── La carte ───
  /** Ce qu'on peut choisir sur la carte : les lieux connus (les panneaux, les lieux découverts), les bâtiments qu'on a vus, et soi. */
  private pointsDeCarte(): { id: string; x: number; y: number; nom: string; sorte: 'lieu' | 'batiment' | 'toi'; ref?: string; type?: string }[] {
    const m = this.m, c = m.joueur.carnet, t = m.terrain, pts: ReturnType<PanneauCarnet['pointsDeCarte']> = [];
    const vu = (x: number, y: number) => { const i = Math.floor((x - ORIGINE_VUE) / CASE_VUE), j = Math.floor((y - ORIGINE_VUE) / CASE_VUE); return i >= 0 && j >= 0 && i < COTE_VUE && j < COTE_VUE && !!c.vu[j * COTE_VUE + i]; };
    pts.push({ id: 'toi', x: m.joueur.x, y: m.joueur.y, nom: 'toi', sorte: 'toi' });
    for (const [cible, l] of c.lieux) {
      const z = t.panneaux.find((p) => p.cible === cible)?.boite ?? t.cachees.find((q) => q.cible === cible)?.boite;
      if (z) pts.push({ id: `lieu:${cible}`, x: (z.x0 + z.x1) / 2, y: (z.y0 + z.y1) / 2, nom: l.nom, sorte: 'lieu' });
    }
    t.batiments.forEach((b, i) => { if (b.nom && b.type !== 'feu' && vu(b.x, b.y)) pts.push({ id: `bat:${i}`, x: b.x, y: b.y, nom: b.nom, sorte: 'batiment', ref: b.ref ?? undefined, type: b.type }); });
    return pts;
  }

  /** La carte : l'île, là où l'on a vu (soi-même, ou en lisant un panneau) ; le reste est blanc. Les flèches passent d'un lieu à l'autre
   *  (comme sur le graphe des gens) ; Z / S zooment autour de celui qui est choisi. */
  private carte(z: Zone): void {
    const { s, m } = this, t = m.terrain, taille = Math.floor(t.n / this.pasCarte), c = m.joueur.carnet;
    const pts = this.pointsDeCarte();
    if (!this.choixCarte || !pts.some((p) => p.id === this.choixCarte)) this.choixCarte = 'toi';
    const choisi = pts.find((p) => p.id === this.choixCarte)!;
    const zc: Zone = { x: z.x, y: z.y, w: Math.min(z.w * 0.68, z.h * 1.25), h: z.h };
    const ech0 = Math.min(zc.w, zc.h) / taille, ech = ech0 * this.zoomCarte, pxu = (taille * ech) / (t.n * t.tuile);
    // Zoomé : ce qui est choisi au milieu ; sinon, toute l'île.
    const [cx, cy] = this.zoomCarte > 1 ? [choisi.x, choisi.y] : [t.x0 + (t.n * t.tuile) / 2, t.y0 + (t.n * t.tuile) / 2];
    const ox = zc.x + zc.w / 2 - (cx - t.x0) * pxu, oy = zc.y + zc.h / 2 - (cy - t.y0) * pxu;
    const X = (x: number) => ox + (x - t.x0) * pxu, Y = (y: number) => oy + (y - t.y0) * pxu;
    const clip = s.make.graphics({}, false).fillRect(zc.x, zc.y, zc.w, zc.h).createGeometryMask();
    this.c.add(s.add.image(ox, oy, this.texCarte).setOrigin(0).setScale(ech).setMask(clip));
    // Le blanc de ce qu'on n'a pas vu (seulement ce qui est à l'écran).
    const g = s.add.graphics().setMask(clip);
    g.fillStyle(0xefe3c6, 1);
    for (let jj = 0; jj < COTE_VUE; jj++) {
      const uy = ORIGINE_VUE + jj * CASE_VUE, py = Y(uy);
      if (py > zc.y + zc.h || py + CASE_VUE * pxu < zc.y) continue;
      for (let ii = 0; ii < COTE_VUE; ii++) {
        if (c.vu[jj * COTE_VUE + ii]) continue;
        const ux = ORIGINE_VUE + ii * CASE_VUE, px = X(ux);
        if (px > zc.x + zc.w || px + CASE_VUE * pxu < zc.x) continue;
        g.fillRect(px - 0.5, py - 0.5, CASE_VUE * pxu + 1, CASE_VUE * pxu + 1);
      }
    }
    this.c.add(g);
    this.c.add(s.add.rectangle(zc.x, zc.y, zc.w, zc.h).setOrigin(0).setStrokeStyle(2, 0x8a6a3e));
    // Les lieux et les bâtiments (cliquables) ; les repères de sa place ; toi.
    const reperes = reperesDuRole(m);
    for (const p of pts) {
      const px = X(p.x), py = Y(p.y), est = p.id === this.choixCarte;
      const o = p.sorte === 'lieu' ? s.add.circle(px, py, 5, 0x3c78a8, 0.9) : p.sorte === 'toi' ? s.add.circle(px, py, 6, 0xf2c94c) : s.add.rectangle(px, py, 6, 6, 0x8b5a2b);
      o.setStrokeStyle(est ? 3 : 1, est ? 0xb02020 : 0x2b2116).setMask(clip).setInteractive({ useHandCursor: true }).on('pointerdown', () => { this.choixCarte = p.id; this.dessiner(); });
      this.c.add(o);
      if (p.sorte === 'lieu' || est || this.zoomCarte >= 4) this.c.add(s.add.text(px + 8, py - 7, p.nom, { fontFamily: POLICE, fontSize: est ? '12px' : '11px', color: est ? '#8a1a1a' : ENCRE, fontStyle: est ? 'bold' : 'normal', backgroundColor: '#efe3c6cc', padding: { x: 2, y: 1 } }).setMask(clip));
    }
    for (const r of reperes) this.c.add((r.lieu ? s.add.rectangle(X(r.x), Y(r.y) - 9, 7, 7, 0x5b8bd9) : s.add.circle(X(r.x), Y(r.y), 5, 0x5b8bd9)).setStrokeStyle(1, 0x2b2116).setMask(clip));
    // Ce qui est choisi.
    const xd = zc.x + zc.w + 24, w = z.x + z.w - xd;
    let yd = this.titre(xd, z.y, choisi.sorte === 'toi' ? 'Toi' : choisi.nom);
    const L: string[] = [];
    const e = endroit(choisi.x, choisi.y);
    L.push(e.nom ? `${e.nom}${e.royaume ? ` (${e.royaume})` : ''}` : e.royaume ? `le royaume (${e.royaume})` : 'la campagne');
    if (choisi.sorte === 'batiment') {
      const ma = m.societe.maisons.find((x) => x.id === choisi.ref);
      const gens = m.habitants.filter((h) => !h.fiche.mort && h.p.maison === choisi.ref && c.gens.has(h.p.id));
      const b = m.economie.boutiques.find((x) => x.id === choisi.ref);
      if (ma) L.push(ma.proprietaire === 'joueur' ? 'ta maison' : ma.fonction ? 'un logement de fonction' : ma.proprietaire ? `une maison (stade ${ma.stade})` : 'une maison à vendre (l’ardoise)');
      if (b) L.push(`${b.nom} : vend ${b.vend.slice(0, 6).map((id) => OBJETS[id].nom).join(', ') || 'rien'}${b.achete.length ? ` ; achète ${b.achete.slice(0, 5).map((id) => OBJETS[id].nom).join(', ')}` : ''}`);
      if (gens.length) L.push(`Y vivent (ceux que tu connais) : ${gens.map((h) => `${h.p.prenom} ${h.p.nom}`).join(', ')}`);
    }
    for (const r of reperes) if (Math.hypot(r.x - choisi.x, r.y - choisi.y) < 2) L.push(`🧭 ${r.qui}`);
    L.push('', `Zoom : ×${this.zoomCarte} · ${pts.length - 1} lieux sur ta carte`);
    this.c.add(s.add.text(xd, yd, L.join('\n'), { fontFamily: POLICE, fontSize: '13px', color: ENCRE, lineSpacing: 4, wordWrap: { width: w } }));
    yd += 0;
  }
}

/** Passer au voisin dans une direction (les flèches, sur la carte comme sur le graphe des gens) : le plus proche devant soi, en préférant
 *  celui qui est dans l'axe. */
function voisin(pts: { id: string; x: number; y: number }[], de: [number, number], d: [number, number], sauf: string | null): string | null {
  let best: string | null = null, score = Infinity;
  for (const p of pts) {
    if (p.id === sauf) continue;
    const dx = p.x - de[0], dy = p.y - de[1], avant = dx * d[0] + dy * d[1], cote = Math.abs(dx * d[1] - dy * d[0]);
    if (avant <= 1e-6) continue;
    const sc = avant + 2 * cote;
    if (sc < score) { score = sc; best = p.id; }
  }
  return best;
}
