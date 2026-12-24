// La scène du monde : l'île dessinée par morceaux, le joueur, la caméra.
import { estGarde, estDeLaCour, estBandit } from '../sim/capacites';
import Phaser from 'phaser';
import type { Habitant } from '../sim/habitants';
import { annoncer, avancer, creerMonde, interrompre, joueurPeutAgir, unPas, type Monde } from '../sim/monde';
import { commencerTravail, curseur, pousserGoupille, type Geste } from '../sim/geste';
import { celluleDe, enCellule } from '../sim/cachot';
import { ROYAUMES_DE_LA_CARTE } from '../sim/lieux';
import { charger, sauver } from '../sim/sauvegarde';
import { ecrireSauvegarde, lireSauvegarde } from './stockage';
import { reserves } from '../sim/reserves';
import { crocheter, utiliserDepot, lirePanneau, monterOuDescendre, porteFermee, poserSonEtal, surLaCible } from '../sim/joueur';
import { ceQuOnVoit } from '../sim/cerveau';
import { pronom } from '../sim/mots';
import { ageDe, leverIci } from '../sim/societe';

import { ici } from '../sim/ici';
import { COULEUR_ROYAUME } from './couleurs';
import { estKo, frapper, voler } from '../sim/loi';
import { frapperMonstre, monstreDevant, monstresDe } from '../sim/monstres';
import { pasCache, porteeIci } from '../sim/vue';
import type { HudScene } from './HudScene';
import { scenario } from '../sim/scenarios';
import { REGLAGES } from '../sim/reglages';
import { dessinerMorceau, indexer, MORCEAU, PX, PX_MONDE, type Index } from './rendu';

/** Pixels du monde par unité de l'île. */
export const PXU = PX_MONDE / REGLAGES.tuile;
const GARDER = 140; // morceaux gardés en mémoire au plus

export class IleScene extends Phaser.Scene {
  monde!: Monde;
  private idx!: Index;
  private morceaux = new Map<number, { img: Phaser.GameObjects.Image; vu: number }>();
  private joueur!: Phaser.GameObjects.Container;
  private touches!: Record<string, Phaser.Input.Keyboard.Key>;
  /** Le dessin de chaque habitant (un rond, sa flèche au sol, son œil, sa bulle). */
  private gens: { h: Habitant; corps: Phaser.GameObjects.Container; fleche: Phaser.GameObjects.Image; oeil: Phaser.GameObjects.Image; bulle: Phaser.GameObjects.Text; cle: string }[] = [];
  private flecheJoueur!: Phaser.GameObjects.Image;
  /** Le cercle jaune sous celui qui est devant soi (décidé : comme le MVP). */
  private cible!: Phaser.GameObjects.Graphics;
  /** Les tombes (ce qu'un mort laisse, que son héritier viendra chercher). */
  private tombes!: Phaser.GameObjects.Graphics;
  /** Les étals posés (ils changent de place) : leur enseigne. */
  private etals = new Map<string, Phaser.GameObjects.Text>();
  /** La barre du geste en cours. */
  private barre!: Phaser.GameObjects.Graphics;
  /** Les monstres (déc. 2026). */
  private monstres!: Phaser.GameObjects.Graphics;
  /** L'œil rouge : ceux qui viennent de te voir commettre un crime (jusqu'à…, en ms). */
  private oeilRouge = new Map<string, number>();
  /** La vue de chaque PNJ (mode triche, B). */
  private vues!: Phaser.GameObjects.Graphics;
  /** Ce que le joueur avait (pour faire monter « +12 🥚 », « −2 ❤ » au-dessus de sa tête). */
  private avant = { bourse: 0, pv: 0 };
  /** L'habitant suivi dans le mode triche (clic sur lui). */
  suivi: Habitant | null = null;
  /** Le zoom choisi à la molette (le point de vue l'écarte, le temps d'y être). */
  zoomVoulu = 1;
  pret = false;
  /** Le dernier jour sauvé à l'aube. */
  private derniereAube = -1;

  constructor() { super('ile'); }

  /** Sauver la partie (à l'aube, décidé : automatique). */
  sauverMaintenant(): void {
    const jour = Math.floor(this.monde.horloge.t / REGLAGES.dureeJournee) + 1;
    void ecrireSauvegarde({ texte: sauver(this.monde), jour, quand: new Date().toISOString() });
  }

  create(): void {
    const q00 = new URLSearchParams(window.location.search);
    const attente = this.add.text(20, 20, q00.has('scenario') ? "L'île se dessine, puis le scénario se prépare : un instant." : q00.has('x') || q00.has('jour') || q00.has('heure') ? "L'île se dessine : un instant." : "L'île se dessine : un instant.", { fontFamily: 'DejaVu Serif, serif', fontSize: '22px', color: '#f3ecd9' }).setScrollFactor(0);
    // On laisse s'afficher le message avant le gros calcul du terrain.
    this.time.delayedCall(30, async () => {
      // La sauvegarde de l'aube (décidé) : on reprend là où l'on en était, sauf dans les scénarios de test (?x=…, ?jour=…) ou ?nouvelle.
      const q0 = new URLSearchParams(window.location.search);
      const sc = scenario(q0.get('scenario'));
      const test = q0.has('x') || q0.has('jour') || q0.has('heure') || !!sc;
      // (Lire la sauvegarde ne doit jamais bloquer : au-delà de quelques secondes, on fait sans.)
      const sauve = test || q0.has('nouvelle') ? undefined : await Promise.race([lireSauvegarde(), new Promise<undefined>((r) => setTimeout(() => r(undefined), 4000))]);
      let charge: Monde | null = null, echec = '';
      if (sauve) {
        attente.setText(`On reprend ta partie (jour ${sauve.jour}, à l'aube)…`); await new Promise((r) => setTimeout(r, 30));
        // Une sauvegarde d'une ancienne version du jeu peut se relire mais ne plus vivre : on l'essaie quelques pas avant de la garder.
        try { charge = charger(sauve.texte); for (let k = 0; k < 5; k++) unPas(charge, 1); }
        catch (e) { console.error('sauvegarde illisible', e); charge = null; echec = "Ta sauvegarde vient d'une ancienne version du jeu et n'a pas pu être reprise : nouvelle partie."; }
      }
      // Une nouvelle partie (décidé après les tests de la V2 : une graine plutôt qu'un prologue) : ?graine=… pour rejouer la même.
      if (!charge) attente.setText(echec ? `${echec}\nL'île se dessine…` : "L'île se dessine…");
      await new Promise((r) => setTimeout(r, 30));
      this.monde = charge ?? creerMonde(sc || q0.has('x') || q0.has('jour') || q0.has('heure') ? undefined : Number(q0.get('graine') ?? Math.floor(Math.random() * 100000)));
      if (echec) this.monde.evenements.push(`⚠ ${echec}`);
      if (sc) sc.preparer(this.monde);
      if (!charge && !test) this.sauverMaintenant();
      this.derniereAube = Math.floor((this.monde.horloge.t - (6 / 24) * REGLAGES.dureeJournee) / REGLAGES.dureeJournee);
      this.idx = indexer(this.monde.terrain);
      (window as unknown as { monde: Monde }).monde = this.monde;
      attente.destroy();
      this.texturesDeLaVue();
      this.zoomVoulu = this.zoomPour(REGLAGES.portee.normale);
      this.cameras.main.setBackgroundColor('#9cc7d4');
      this.creerJoueur();
      this.creerHabitants();
      this.creerEnseignes();
      this.cameras.main.setZoom(this.zoomVoulu);
      this.cameras.main.startFollow(this.joueur, true, 0.2, 0.2);
      const kb = this.input.keyboard!;
      this.touches = kb.addKeys('UP,DOWN,LEFT,RIGHT,Z,Q,S,D,W,A,SHIFT,E') as Record<string, Phaser.Input.Keyboard.Key>;
      kb.on('keydown-E', (ev: KeyboardEvent) => this.agir(ev.shiftKey, ev.repeat));
      kb.addCapture('SPACE');
      kb.on('keydown-SPACE', () => { if (!this.hud?.panneauOuvert && joueurPeutAgir(this.monde)) { const mo = monstreDevant(this.monde); this.hud.dire(mo ? frapperMonstre(this.monde, mo) : frapper(this.monde)); } });
      // V : voler (décidé : comme le MVP, de dos ; sa bourse, ou la poule).
      kb.on('keydown-V', () => { if (!this.hud?.panneauOuvert && joueurPeutAgir(this.monde)) this.hud.dire(voler(this.monde)); });
      this.input.on('wheel', (_p: unknown, _o: unknown, _dx: number, dy: number) => {
        if (this.hud?.panneauOuvert) return;
        const Z = REGLAGES.zoom;
        this.zoomVoulu = Phaser.Math.Clamp(this.zoomVoulu * (dy > 0 ? 0.85 : 1.18), this.zoomMin(), Z.max);
      });
      // Pour les scénarios de test : ?x=…&y=… (une position), &heure=… (l'heure du premier jour).
      const q = new URLSearchParams(window.location.search);
      if (q.has('x') && q.has('y')) this.teleporter(Number(q.get('x')), Number(q.get('y')));
      if (sc) this.teleporter(this.monde.joueur.x, this.monde.joueur.y);
      if (q.has('heure') || q.has('jour')) {
        // On fait vivre le monde jusqu'au jour et à l'heure demandés (chacun est là où il doit être ; ?jour=… : des jours entiers de vie).
        const D = REGLAGES.dureeJournee, m = this.monde;
        const fin = (Number(q.get('jour') ?? 1) - 1) * D + (Number(q.get('heure') ?? REGLAGES.heureDepart) / 24) * D;
        while (m.horloge.t < fin) avancer(m, 1, 0, 0);
      }
      // Le mode triche : un clic sur un habitant le suit ; un clic ailleurs revient au joueur.
      this.input.on('pointerdown', (ptr: Phaser.Input.Pointer) => {
        if (!this.monde.triche.actif) return;
        const x = ptr.worldX / PXU, y = ptr.worldY / PXU;
        let best: Habitant | null = null, d = 0.35;
        for (const h of this.monde.habitants) { const dd = Math.hypot(h.x - x, h.y - y); if (dd < d) { d = dd; best = h; } }
        this.suivre(best);
      });
      this.pret = true;
      this.scene.launch('hud');
    });
  }

  private creerJoueur(): void {
    const r = 0.04 * PXU;
    const g = this.add.graphics();
    g.fillStyle(0x000000, 0.25).fillEllipse(2, r * 0.9, r * 2, r);
    g.fillStyle(0xf2c94c).fillCircle(0, 0, r).lineStyle(2, 0x2b2116).strokeCircle(0, 0, r);
    g.fillStyle(0x2b2116).fillCircle(0, -r * 0.45, r * 0.22);
    this.joueur = this.add.container(this.monde.joueur.x * PXU, this.monde.joueur.y * PXU, [g]).setDepth(10);
    this.flecheJoueur = this.add.image(0, 0, 'regard').setDepth(8.5);
    this.cible = this.add.graphics().setDepth(8.4);
    this.barre = this.add.graphics().setDepth(11);
    this.tombes = this.add.graphics().setDepth(3);
    this.monstres = this.add.graphics().setDepth(9.2);
    this.vues = this.add.graphics().setDepth(8.3);
    this.avant = { bourse: this.monde.joueur.fiche.bourse, pv: this.monde.joueur.fiche.pv };
  }

  /** La bulle de qui s'occupe de toi est dorée, les autres blanches (on ne change la couleur que quand il le faut : le texte se redessine). */
  private teinter(b: Phaser.GameObjects.Text, avecToi: boolean): void {
    if ((b.getData('avecToi') ?? false) === avecToi) return;
    b.setData('avecToi', avecToi).setBackgroundColor(avecToi ? '#f2c94c' : '#ffffffee');
  }
  /** Un cadenas sur les portes fermées à clé, près de toi (relu une fois par seconde). */
  private cadenas = new Map<string, Phaser.GameObjects.Text>();
  private cadenasLu = -Infinity;
  private majCadenas(): void {
    if (this.time.now - this.cadenasLu < 1000) return;
    this.cadenasLu = this.time.now;
    const m = this.monde, d = REGLAGES.portee.grande;
    for (const b of m.terrain.batiments) {
      if (!b.ref) continue;
      const ferme = Math.hypot(b.porte[0] - m.joueur.x, b.porte[1] - m.joueur.y) < d && porteFermee(m, b);
      let t = this.cadenas.get(b.ref);
      if (ferme && !t) { t = this.add.text(b.porte[0] * PXU, b.porte[1] * PXU, '🔒', { fontSize: '13px' }).setOrigin(0.5).setDepth(6); this.cadenas.set(b.ref, t); }
      t?.setVisible(ferme);
    }
  }
  /** Un texte qui monte et s'efface (décidé : comme le MVP, « +6 or, −2 PV », les cœurs). */
  private flotter(x: number, y: number, texte: string, couleur = '#ffffff'): void {
    const t = this.add.text(x * PXU, y * PXU - 0.05 * PXU, texte, { fontFamily: 'DejaVu Sans, sans-serif', fontSize: '15px', fontStyle: 'bold', color: couleur, stroke: '#2b2116', strokeThickness: 3 })
      .setOrigin(0.5, 1).setDepth(12).setScale(1 / Math.max(0.6, this.cameras.main.zoom));
    this.tweens.add({ targets: t, y: t.y - 0.12 * PXU, alpha: 0, duration: 1600, ease: 'Sine.easeOut', onComplete: () => t.destroy() });
  }

  /** Le zoom qui montre une portée de vue (l'écran fait deux portées de large). */
  private zoomPour(r: number): number { return this.scale.width / (2 * r * PXU); }
  /** On ne recule pas plus que la vue (décidé : le zoom n'est pas une triche), sauf en mode triche. */
  private zoomMin(): number { return this.monde.triche.actif ? REGLAGES.zoom.min : this.zoomPour(REGLAGES.portee.normale); }

  /** La flèche du regard (au sol) et l'œil (jaune : te verrait ; rouge : t'a vu). */
  private texturesDeLaVue(): void {
    if (this.textures.exists('regard')) return;
    const f = this.add.graphics();
    f.fillStyle(0xffffff, 0.85).fillTriangle(0, 0, 12, 6, 0, 12).lineStyle(1, 0x2b2116, 0.6).strokeTriangle(0, 0, 12, 6, 0, 12);
    f.generateTexture('regard', 13, 13); f.clear();
    for (const [cle, c] of [['oeil', 0xfff1a8], ['oeil_rouge', 0xff6a5a]] as const) {
      f.clear().fillStyle(0x2b2116).fillEllipse(12, 8, 24, 15).fillStyle(c).fillEllipse(12, 8, 20, 11).fillStyle(0x2b2116).fillCircle(12, 8, 4);
      f.generateTexture(cle, 24, 16);
    }
    f.destroy();
  }

  /** Les enseignes (après les tests de la V2 : « on n'a aucune info sur où sont les bâtiments ») : une icône au-dessus de la porte
   *  de chaque boutique, des tavernes, des casernes et du siège du roi. */
  private creerEnseignes(): void {
    const ICONES: Record<string, string> = { moulin: '🍞', atelier: '⚒', forge: '🗡', herboristerie: '🌿', tissage: '🧵', taverne: '🍺', auberge: '🍺', halle: '⚖',
      caserne: '🛡', capitainerie: '🛡', chateau: '👑', palais: '👑', donjon: '👑', trone: '👑' };
    for (const b of this.monde.terrain.batiments) {
      const ic = ICONES[b.type];
      if (!ic) continue;
      this.add.text(b.porte[0] * PXU, (b.porte[1] - 0.22) * PXU, ic, { fontSize: '15px', backgroundColor: 'rgba(250,240,215,0.85)', padding: { x: 2, y: 1 } }).setOrigin(0.5).setDepth(6);
    }
    // Le nom de chaque cellule (elle est dessinée avec sa caserne : rendu.ts).
    for (const r of ROYAUMES_DE_LA_CARTE) {
      const c = celluleDe(this.monde, r);
      this.add.text(((c.x0 + c.x1) / 2) * PXU, c.y0 * PXU + 2, '⛓ cachot', { fontSize: '10px', color: '#f3ecd9', backgroundColor: 'rgba(30,24,16,0.65)', padding: { x: 3, y: 1 } }).setOrigin(0.5, 0).setDepth(6);
    }
  }

  /** Les couleurs : celle du royaume (le corps), et un signe pour les gardes et les nobles. */
  private creerHabitants(): void {
    for (const h of this.monde.habitants) this.ajouterHabitant(h);
  }

  /** Ce qui change le dessin d'un habitant : son royaume, son rôle, s'il est jeune. */
  private cleDe(h: Habitant): string { return `${h.p.royaume}|${h.p.role}|${ageDe(h, this.monde.horloge) < 18}`; }

  private dessinerHabitant(g: Phaser.GameObjects.Graphics, h: Habitant): void {
    const r = 0.034 * PXU;
    g.clear();
    const c = estBandit(h.p) ? 0x5a2a2a : COULEUR_ROYAUME[h.p.royaume];
    g.fillStyle(0x000000, 0.22).fillEllipse(2, r * 0.9, r * 2, r);
    g.fillStyle(c).fillCircle(0, 0, r).lineStyle(2, 0x2b2116).strokeCircle(0, 0, r);
    if (estGarde(h.p)) g.lineStyle(3, 0x9aa1a8).strokeCircle(0, 0, r * 0.62);
    if (estDeLaCour(h.p)) g.fillStyle(0xd4a72c).fillTriangle(-r * 0.5, -r * 0.2, r * 0.5, -r * 0.2, 0, -r * 0.85);
    g.setScale(ageDe(h, this.monde.horloge) < 18 ? 0.8 : 1);
  }

  /** Un habitant de plus (au départ, une naissance, un naufragé). */
  private ajouterHabitant(h: Habitant): void {
    const g = this.add.graphics();
    this.dessinerHabitant(g, h);
    const corps = this.add.container(h.x * PXU, h.y * PXU, [g]).setDepth(9);
    const fleche = this.add.image(0, 0, 'regard').setDepth(8.5).setVisible(false);
    const oeil = this.add.image(0, 0, 'oeil').setOrigin(0.5, 1).setDepth(11.5).setVisible(false);
    const bulle = this.add.text(0, 0, '', { fontFamily: 'DejaVu Sans, sans-serif', fontSize: '13px', color: '#2b2116', backgroundColor: '#ffffffee', padding: { x: 5, y: 2 } })
      .setOrigin(0.5, 1).setDepth(11).setVisible(false);
    this.gens.push({ h, corps, fleche, oeil, bulle, cle: this.cleDe(h) });
  }

  private get hud(): HudScene { return this.scene.get('hud') as HudScene; }

  /** E : monter sur un point de vue, commercer avec une boutique, ou fermer un panneau ; tenir E : travailler, récolter (`geste.ts`). */
  private agir(maj = false, repete = false): void {
    const m = this.monde;
    // Un panneau ouvert (décidé : les mêmes touches partout) : E agit sur ce qui est choisi (manger, acheter, prendre, une réponse) ;
    // il ne ferme pas (Échap ferme).
    if (this.hud.carnet) { this.hud.carnet.agir(); return; }
    if (this.hud.panneauOuvert || this.hud.choix) { this.hud.valider(maj); return; }
    // La serrure : chaque appui pousse une goupille (tenir la touche ne compte pas).
    if (m.joueur.geste?.serrure) { if (!repete) this.hud.dire(pousserGoupille(m)); return; }
    // Ce que dit l'écran, c'est ce que fait E (une seule liste : src/sim/ici.ts). (Au cachot, on peut seulement parler.)
    const e = ici(m).e;
    if (!e || (!joueurPeutAgir(m) && !(e.sorte === 'parler' && enCellule(m)))) return;
    switch (e.sorte) {
      case 'parler': this.hud.ouvrirDialogue(e.h); return;
      case 'monter': monterOuDescendre(m); return;
      case 'impot': this.hud.dire(leverIci(m.societe, m.habitants, m.economie, m.horloge.t)); return;
      case 'panneau': this.hud.dire(lirePanneau(m, e.p)); return;
      case 'ardoise': this.hud.ouvrirArdoise(e.royaume); return;
      case 'depot': this.hud.dire(utiliserDepot(m, e.d)); return;
      case 'ouvrir': this.hud.ouvrirContenant(e.c); return;
      case 'travailler': this.hud.dire(commencerTravail(m)); return;
      case 'crocheter': this.hud.dire(crocheter(m, e.b)); return;
      case 'dormir': this.hud.ouvrirSommeil(e.c); return;
      case 'commercer': this.hud.ouvrirEchange(e.b); return;
      case 'poserEtal': this.hud.dire(poserSonEtal(m)); return;
    }
  }

  /** Suivre un habitant (mode triche), ou revenir au joueur. */
  suivre(h: Habitant | null): void {
    this.suivi = h;
    const g = h ? this.gens.find((x) => x.h === h) : null;
    this.cameras.main.startFollow(g ? g.corps : this.joueur, true, 0.2, 0.2);
  }

  private majHabitants(): void {
    const v = this.cameras.main.worldView, m = this.monde, marge = 200;
    // Les nouveaux venus (naissances, naufragés), et ceux dont le dessin change (une nouvelle place, un autre royaume).
    for (let i = this.gens.length; i < m.habitants.length; i++) this.ajouterHabitant(m.habitants[i]);
    if (Math.floor(this.time.now / 1000) % 2 === 0) for (const g of this.gens) {
      const cle = this.cleDe(g.h);
      if (cle !== g.cle && !g.h.fiche.mort) { g.cle = cle; this.dessinerHabitant(g.corps.getAt(0) as Phaser.GameObjects.Graphics, g.h); }
    }
    const triche = m.triche.actif, jx = m.joueur.x, jy = m.joueur.y;
    // Le plus proche du joueur (à portée) : c'est le seul dont la bulle dit ce qu'il fait ; les autres, une icône.
    let lePlusProche: Habitant | null = null, dmin: number = REGLAGES.bulle.distance;
    for (const { h } of this.gens) { const d = Math.hypot(h.x - jx, h.y - jy); if (d < dmin) { dmin = d; lePlusProche = h; } }
    // Voir et être vu (décidé : comme le MVP) : le cercle jaune sous la cible ; l'œil jaune au-dessus de ceux qui te verraient
    // faire ; l'œil rouge (quelques secondes) au-dessus de ceux qui viennent de te voir commettre un crime.
    const libre = !this.hud?.panneauOuvert && joueurPeutAgir(m);
    const sc = libre ? surLaCible(m) : null, jaunes = new Set(sc?.temoins.map((x) => x.p.id) ?? []);
    for (const id of m.societe.loi.temoinsDuJoueur.splice(0)) this.oeilRouge.set(id, this.time.now + REGLAGES.vue.oeilRouge * 1000);
    // Les cœurs (comme le MVP) : l'avis de quelqu'un sur toi monte (1 à 3 cœurs) ou baisse (un cœur brisé).
    for (const c of m.societe.relations.surLeJoueur.splice(0)) {
      const o = m.habitants.find((x) => x.p.id === c.id);
      if (o && Math.hypot(o.x - jx, o.y - jy) < REGLAGES.portee.grande) this.flotter(o.x, o.y, c.delta > 0 ? '❤'.repeat(Math.min(3, Math.ceil(c.delta / 10))) : '💔', '#ff6b81');
    }
    // Ce que tu gagnes ou perds : œufs d'or, points de vie.
    const db = m.joueur.fiche.bourse - this.avant.bourse, dp = m.joueur.fiche.pv - this.avant.pv;
    if (db) this.flotter(jx, jy, `${db > 0 ? '+' : '−'}${Math.abs(db)} 🥚`, db > 0 ? '#f6d28a' : '#ffb0a0');
    if (dp < 0) this.flotter(jx + 0.06, jy, `−${-dp} ❤`, '#ff8a8a');
    this.avant = { bourse: m.joueur.fiche.bourse, pv: m.joueur.fiche.pv };
    // La vue des PNJ (mode triche, B) : le cercle devant chacun.
    this.vues.clear();
    const montrerVues = triche && m.triche.vues;
    this.tombes.clear();
    this.majCadenas();
    // Les étals des marchands (le tien aussi), là où ils sont posés en ce moment.
    const poses = this.monde.economie.boutiques.filter((b) => b.marche);
    for (const [id, t] of this.etals) if (!poses.some((b) => b.id === id)) { t.destroy(); this.etals.delete(id); }
    for (const b of poses) {
      let t = this.etals.get(b.id);
      if (!t) { t = this.add.text(0, 0, '🛒', { fontSize: '14px', backgroundColor: 'rgba(250,240,215,0.85)', padding: { x: 2, y: 1 } }).setOrigin(0.5).setDepth(6); this.etals.set(b.id, t); }
      t.setPosition(b.point[0] * PXU, (b.point[1] - 0.22) * PXU);
    }
    for (const d of this.monde.economie.depots.liste) {
      // Un butin enterré : de la terre remuée, discrète (à qui la remarque).
      if (d.sorte === 'butin') { const x = d.point[0] * PXU, y = d.point[1] * PXU, u = 0.03 * PXU; this.tombes.fillStyle(0x7a5a3a, 0.55).fillEllipse(x, y, u * 3.2, u * 1.8).fillStyle(0x5a3f26, 0.6).fillEllipse(x - u * 0.6, y - u * 0.2, u * 1.2, u * 0.6).fillEllipse(x + u * 0.7, y + u * 0.3, u * 0.9, u * 0.5); continue; }
      if (d.sorte !== 'tombe') continue;
      const x = d.point[0] * PXU, y = d.point[1] * PXU, u = 0.03 * PXU;
      if (this.monde.economie.pouleChez === `depot:${d.n}`) { this.tombes.fillStyle(0xf6d28a).fillCircle(x, y, u * 1.6).lineStyle(1.5, 0x3a2a10).strokeCircle(x, y, u * 1.6); continue; }
      this.tombes.fillStyle(0x8a8a8a).fillRect(x - u, y - u * 1.4, u * 2, u * 2.6).lineStyle(1, 0x3a3a3a).strokeRect(x - u, y - u * 1.4, u * 2, u * 2.6);
      this.tombes.lineStyle(1.5, 0x3a3a3a).lineBetween(x, y - u, x, y + u * 0.6).lineBetween(x - u * 0.5, y - u * 0.4, x + u * 0.5, y - u * 0.4);
    }
    // Les réserves (T35) : un coffre au fond du lieu (le trésor, la caisse d'une boutique, l'armurerie), comme celui d'une maison.
    for (const r of reserves(this.monde)) {
      const x = r.point[0] * PXU, y = r.point[1] * PXU, u = 0.03 * PXU;
      this.tombes.fillStyle(0x6b3f1a).fillRect(x - u * 3, y - u * 2, u * 6, u * 4).lineStyle(1, 0x3a2410).strokeRect(x - u * 3, y - u * 2, u * 6, u * 4);
      this.tombes.fillStyle(0xd9b45a).fillRect(x - u * 0.7, y - u * 0.6, u * 1.4, u * 1.4);
    }
    // Les chantiers : un tas de planches et de pierres, là où l'on travaille.
    for (const c of this.monde.societe.chantiers.liste) {
      const x = c.point[0] * PXU, y = c.point[1] * PXU, u = 0.03 * PXU;
      this.tombes.fillStyle(0xa0703a).fillRect(x - u * 2, y - u * 0.6, u * 4, u * 0.8).fillRect(x - u * 1.6, y - u * 1.3, u * 3.2, u * 0.7);
      this.tombes.fillStyle(0x9a9a9a).fillCircle(x + u * 2.6, y, u * 0.8).fillCircle(x + u * 3.4, y - u * 0.4, u * 0.6);
    }
    // Les monstres : une bête sombre aux yeux rouges, et sa vie.
    this.monstres.clear();
    for (const x of monstresDe(m)) {
      const px = x.x * PXU, py = x.y * PXU, r = 0.045 * PXU, ox = x.regard[0] * r * 0.35, oy = x.regard[1] * r * 0.35;
      this.monstres.fillStyle(0x000000, 0.25).fillEllipse(px + 2, py + r * 0.8, r * 2.2, r);
      this.monstres.fillStyle(0x3b2a4a).fillCircle(px, py, r).lineStyle(2, 0x140c1c).strokeCircle(px, py, r);
      this.monstres.fillStyle(0x3b2a4a).fillTriangle(px - r, py - r * 0.3, px - r * 0.55, py - r * 1.35, px - r * 0.2, py - r * 0.7).fillTriangle(px + r, py - r * 0.3, px + r * 0.55, py - r * 1.35, px + r * 0.2, py - r * 0.7);
      this.monstres.fillStyle(0xff4a3a).fillCircle(px + ox - r * 0.35, py + oy - r * 0.15, r * 0.18).fillCircle(px + ox + r * 0.35, py + oy - r * 0.15, r * 0.18);
      if (x.pv < REGLAGES.monstres.pv) this.monstres.fillStyle(0x000000, 0.5).fillRect(px - r, py - r * 1.7, r * 2, 4).fillStyle(0xff5a4a).fillRect(px - r, py - r * 1.7, (r * 2 * x.pv) / REGLAGES.monstres.pv, 4);
    }
    this.cible.clear();
    if (sc) this.cible.lineStyle(3, 0xf2c94c, 0.95).strokeEllipse(sc.h.x * PXU, sc.h.y * PXU + 0.02 * PXU, 0.11 * PXU, 0.06 * PXU);
    const jr = m.joueur.regard;
    this.flecheJoueur.setPosition((jx + jr[0] * 0.06) * PXU, (jy + jr[1] * 0.06) * PXU + 0.01 * PXU).setRotation(Math.atan2(jr[1], jr[0]));
    for (const { h, corps, fleche, oeil, bulle } of this.gens) {
      const px = h.x * PXU, py = h.y * PXU;
      corps.setPosition(px, py); // toujours : la caméra peut suivre quelqu'un hors de l'écran
      // Caché dans un buisson épais : on ne le voit que tout près (la même règle pour tous ; en triche, on voit tout).
      const cache = !triche && !pasCache(m.terrain, m.joueur, h.x, h.y);
      const visible = !h.fiche.mort && !cache && px > v.x - marge && px < v.right + marge && py > v.y - marge && py < v.bottom + marge;
      corps.setVisible(visible);
      const debout = visible && h.intention?.sorte !== 'dort' && !estKo(h, m.horloge.t);
      fleche.setVisible(debout);
      if (debout) fleche.setPosition((h.x + h.regard[0] * 0.055) * PXU, (h.y + h.regard[1] * 0.055) * PXU + 0.01 * PXU).setRotation(Math.atan2(h.regard[1], h.regard[0]));
      const rouge = (this.oeilRouge.get(h.p.id) ?? 0) > this.time.now;
      oeil.setVisible(visible && (rouge || jaunes.has(h.p.id)));
      if (oeil.visible) oeil.setTexture(rouge ? 'oeil_rouge' : 'oeil').setPosition(h.x * PXU + 0.045 * PXU, h.y * PXU - 0.02 * PXU);
      if (montrerVues && debout) { const d = porteeIci(m, h.x, h.y); this.vues.fillStyle(estGarde(h.p) ? 0xd9534f : 0xfff1a8, 0.13).fillCircle((h.x + (h.regard[0] * d) / 2) * PXU, (h.y + (h.regard[1] * d) / 2) * PXU, (d / 2) * PXU); }
      if (!visible) { bulle.setVisible(false); continue; }
      const proche = Math.hypot(h.x - jx, h.y - jy) < REGLAGES.bulle.distance;
      const it = h.intention;
      // Deux amis qui boivent ensemble, deux ennemis qui se disputent : ça se voit.
      // (Avec le joueur aussi, décidé 21/12 : la bulle est sur l'habitant, « avec toi ».)
      const x = m.societe.interactions.find((i) => i.a === h.p.id || (i.b === h.p.id && i.a === 'joueur'));
      if (x && Math.hypot(h.x - jx, h.y - jy) < REGLAGES.relations.voirDeLoin) {
        const autre = x.a === h.p.id ? x.b : x.a, o = m.habitants.find((q) => q.p.id === autre);
        const avec = autre === 'joueur' ? 'toi' : o?.p.prenom ?? '…';
        const [icone, verbe] = x.sorte === 'boivent' ? ['🍻', 'trinque avec'] : x.sorte === 'disputent' ? ['💢', 'se dispute avec'] : ['💬', 'bavarde avec'];
        // (Avec toi : une bulle dorée, et ce que ça change ; 24/12.)
        const effet = autre !== 'joueur' || !x.effet ? '' : x.effet > 0 ? `\n❤ ${pronom(h.p)} t'apprécie un peu plus` : `\n💔 ${pronom(h.p)} t'apprécie moins`;
        this.teinter(bulle, autre === 'joueur');
        bulle.setText(`${icone} ${h.p.prenom} ${verbe} ${avec}${effet}`).setPosition(px, py - 0.05 * PXU).setVisible(true).setScale(1 / Math.max(0.6, this.cameras.main.zoom));
        continue;
      }
      // Un garde en hauteur (une tour, un guet) : un signe au-dessus de lui (après les tests, déc. 2026).
      const enHaut = estGarde(h.p) && m.terrain.pointsDeVue.some((q) => Math.hypot(q.x - h.x, q.y - h.y) < 0.6) ? '🔭 ' : '';
      this.teinter(bulle, it?.sorte === 'ecoute');
      if ((proche || triche || h === this.suivi) && it) {
        const vu = ceQuOnVoit(h);
        // Les prénoms sont toujours affichés (décidé : comme le MVP) ; le plus proche dit aussi ce qu'il fait.
        const poule = (triche && m.economie.pouleChez === h.p.id ? '🐔 ' : '') + enHaut;
        const texte = poule + (h === lePlusProche || h === this.suivi ? `${vu.bulle} ${h.p.prenom} · ${vu.texte}` : `${vu.bulle} ${h.p.prenom}`);
        bulle.setText(texte).setPosition(px, py - 0.05 * PXU).setVisible(true).setScale(1 / Math.max(0.6, this.cameras.main.zoom));
      } else if (enHaut) bulle.setText('🔭').setPosition(px, py - 0.05 * PXU).setVisible(true).setScale(1 / Math.max(0.6, this.cameras.main.zoom));
      else bulle.setVisible(false);
    }
  }

  update(_t: number, deltaMs: number): void {
    if (!this.pret) return;
    // La pause : le monde s'arrête (après les tests de la V2).
    // (Un choix pressant aussi : la sommation d'un garde, une embuscade ; le jeu attend la réponse.)
    if (this.hud?.enPause || this.hud?.choix) return;
    const dt = Math.min(0.1, deltaMs / 1000), k = this.touches;
    let dx = 0, dy = 0;
    if (k.LEFT.isDown || k.Q.isDown || k.A.isDown) dx -= 1;
    if (k.RIGHT.isDown || k.D.isDown) dx += 1;
    if (k.UP.isDown || k.Z.isDown || k.W.isDown) dy -= 1;
    if (k.DOWN.isDown || k.S.isDown) dy += 1;
    this.monde.triche.course = this.monde.triche.actif && k.SHIFT.isDown ? 8 : 1;
    // (Décidé, 22/12 : endormi ou occupé, bouger arrête — `avancer` s'en charge ; assommé ou conduit au cachot, on ne bouge pas.)
    if (this.hud?.panneauOuvert || this.monde.joueur.fiche.koJusqua !== null || this.monde.joueur.fiche.prisonnier?.escorte) { dx = 0; dy = 0; }
    // Lâcher E arrête ce qu'on tenait.
    if (this.monde.joueur.geste?.tenu && !k.E.isDown) { const t = interrompre(this.monde); if (t) annoncer(this.monde, t); }
    avancer(this.monde, dt, dx, dy);
    // L'aube (6 h) : la partie se sauve toute seule.
    const aube = Math.floor((this.monde.horloge.t - (6 / 24) * REGLAGES.dureeJournee) / REGLAGES.dureeJournee);
    if (aube !== this.derniereAube) { this.derniereAube = aube; { const qa = new URLSearchParams(window.location.search); if (!qa.has('x') && !qa.has('scenario') && !qa.has('jour') && !qa.has('heure')) { this.sauverMaintenant(); this.hud?.dire("💾 L'aube : la partie est sauvée."); } } }
    this.majGeste();
    this.joueur.setPosition(this.monde.joueur.x * PXU, this.monde.joueur.y * PXU);
    this.majHabitants();
    // La caméra : on recule sur un point de vue.
    const cam = this.cameras.main;
    const voulu = Math.max(this.zoomVoulu, this.zoomMin());
    const cible = this.monde.joueur.enHaut ? Math.min(voulu, this.zoomPour(REGLAGES.portee.grande)) : voulu;
    cam.setZoom(cam.zoom + (cible - cam.zoom) * Math.min(1, dt * 4));
    this.gererMorceaux();
  }

  /** Le geste en cours : une barre au-dessus de sa tête, et ce qu'elle donne (« +1 🪵 ») quand elle est pleine. */
  private gesteVu: Geste | null = null;
  private gainVu = 0;
  private majGeste(): void {
    const j = this.monde.joueur, vu = this.gesteVu;
    const montrer = (g: Geste) => { if (g.gain > this.gainVu && g.dit) this.flotter(j.x, j.y - 0.06, g.gain - this.gainVu > 1 ? g.dit.replace('+1', `+${g.gain - this.gainVu}`) : g.dit, '#d8f0a8'); this.gainVu = g.gain; };
    if (vu) montrer(vu);
    if (j.geste !== vu) { this.gesteVu = j.geste; this.gainVu = 0; if (j.geste) montrer(j.geste); }
    this.barre.clear();
    if (!j.geste) return;
    const g = j.geste, sr = g.serrure, z = Math.max(0.6, this.cameras.main.zoom), w = (sr ? 150 : 56) / z, h = (sr ? 14 : 8) / z, x = j.x * PXU - w / 2, y = (j.y - 0.09) * PXU - h, b = 1.5 / z;
    this.barre.fillStyle(0x1e1810, 0.9).fillRect(x - b, y - b, w + 2 * b, h + 2 * b).fillStyle(0x5a4c36).fillRect(x, y, w, h);
    if (!sr) { this.barre.fillStyle(0x9ccc5a).fillRect(x, y, w * Math.min(1, g.fait), h); return; }
    // La serrure : le bon cran en vert, le curseur, et au-dessus les goupilles (pleines : poussées).
    const S = REGLAGES.loi.serrure, r = 5 / z, n = S.goupilles.length;
    this.barre.fillStyle(0x9ccc5a).fillRect(x + w * sr.cran, y, w * S.cran, h).fillStyle(0xfff4d0).fillRect(x + w * curseur(sr) - 1.5 / z, y - 3 / z, 3 / z, h + 6 / z);
    for (let i = 0; i < n; i++) {
      const cx = x + w / 2 + (i - (n - 1) / 2) * r * 3.2, cy = y - r * 2.2;
      this.barre.fillStyle(0x1e1810, 0.9).fillCircle(cx, cy, r + b).fillStyle(i < sr.poussees ? 0xe8b84a : 0x5a4c36).fillCircle(cx, cy, r);
    }
  }

  /** Dessine les morceaux visibles (quelques-uns par image, pour ne pas saccader) et oublie les plus anciens. */
  private chantiersVus = 0;
  private gererMorceaux(): void {
    // Un chantier fini (une maison agrandie) : on redessine l'île (les murs changent selon le stade).
    if (this.monde.societe.chantiers.finis !== this.chantiersVus) {
      this.chantiersVus = this.monde.societe.chantiers.finis;
      for (const [key, m] of this.morceaux) { m.img.destroy(); this.textures.remove(`m${key}`); }
      this.morceaux.clear();
    }
    const t = this.monde.terrain, cam = this.cameras.main, v = cam.worldView;
    const taille = MORCEAU * PX_MONDE, ox = t.x0 * PXU, oy = t.y0 * PXU;
    const i0 = Math.floor((v.x - ox) / taille) - 1, i1 = Math.floor((v.right - ox) / taille) + 1;
    const j0 = Math.floor((v.y - oy) / taille) - 1, j1 = Math.floor((v.bottom - oy) / taille) + 1;
    const maintenant = this.time.now;
    let crees = 0;
    // Du centre vers les bords : ce qu'on regarde d'abord.
    const cxm = (i0 + i1) / 2, cym = (j0 + j1) / 2, aFaire: [number, number, number][] = [];
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      if (i < 0 || j < 0 || i >= this.idx.nm || j >= this.idx.nm) continue;
      const key = j * this.idx.nm + i, m = this.morceaux.get(key);
      if (m) m.vu = maintenant; else aFaire.push([Math.hypot(i - cxm, j - cym), i, j]);
    }
    aFaire.sort((a, b) => a[0] - b[0]);
    for (const [, i, j] of aFaire) {
      if (crees++ >= 6) break;
      const key = j * this.idx.nm + i, nomTex = `m${key}`;
      const tex = this.textures.createCanvas(nomTex, MORCEAU * PX, MORCEAU * PX)!;
      dessinerMorceau(tex.getContext(), t, this.idx, i, j);
      tex.refresh();
      const img = this.add.image(ox + i * taille, oy + j * taille, nomTex).setOrigin(0, 0).setScale(PX_MONDE / PX).setDepth(0);
      this.morceaux.set(key, { img, vu: maintenant });
    }
    if (this.morceaux.size > GARDER) {
      const vieux = [...this.morceaux.entries()].sort((a, b) => a[1].vu - b[1].vu).slice(0, this.morceaux.size - GARDER);
      for (const [key, m] of vieux) { m.img.destroy(); this.textures.remove(`m${key}`); this.morceaux.delete(key); }
    }
  }

  /** Téléporte le joueur (mode triche). */
  teleporter(x: number, y: number): void {
    this.monde.joueur.x = x; this.monde.joueur.y = y; this.monde.joueur.enHaut = null;
    this.joueur.setPosition(x * PXU, y * PXU);
    this.cameras.main.centerOn(x * PXU, y * PXU);
  }
}
