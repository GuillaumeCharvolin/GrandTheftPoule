// La scène du monde : l'île dessinée par morceaux, le joueur, la caméra.
import Phaser from 'phaser';
import { avancer, creerMonde, monterOuDescendre, type Monde } from '../sim/monde';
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
  /** Le zoom choisi à la molette (le point de vue l'écarte, le temps d'y être). */
  zoomVoulu: number = REGLAGES.zoom.normal;
  pret = false;

  constructor() { super('ile'); }

  create(): void {
    const attente = this.add.text(20, 20, "L'île se dessine…", { fontFamily: 'DejaVu Serif, serif', fontSize: '22px', color: '#f3ecd9' }).setScrollFactor(0);
    // On laisse s'afficher le message avant le gros calcul du terrain.
    this.time.delayedCall(30, () => {
      this.monde = creerMonde();
      this.idx = indexer(this.monde.terrain);
      (window as unknown as { monde: Monde }).monde = this.monde;
      attente.destroy();
      this.cameras.main.setBackgroundColor('#9cc7d4');
      this.creerJoueur();
      this.cameras.main.setZoom(this.zoomVoulu);
      this.cameras.main.startFollow(this.joueur, true, 0.2, 0.2);
      const kb = this.input.keyboard!;
      this.touches = kb.addKeys('UP,DOWN,LEFT,RIGHT,Z,Q,S,D,W,A,SHIFT') as Record<string, Phaser.Input.Keyboard.Key>;
      kb.on('keydown-E', () => monterOuDescendre(this.monde));
      this.input.on('wheel', (_p: unknown, _o: unknown, _dx: number, dy: number) => {
        const Z = REGLAGES.zoom;
        this.zoomVoulu = Phaser.Math.Clamp(this.zoomVoulu * (dy > 0 ? 0.85 : 1.18), Z.min, Z.max);
      });
      // Pour les scénarios de test : ?x=…&y=… (une position), &heure=… (l'heure du premier jour).
      const q = new URLSearchParams(window.location.search);
      if (q.has('x') && q.has('y')) this.teleporter(Number(q.get('x')), Number(q.get('y')));
      if (q.has('heure')) this.monde.horloge.t = (Number(q.get('heure')) / 24) * REGLAGES.dureeJournee;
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
  }

  update(_t: number, deltaMs: number): void {
    if (!this.pret) return;
    const dt = Math.min(0.1, deltaMs / 1000), k = this.touches;
    let dx = 0, dy = 0;
    if (k.LEFT.isDown || k.Q.isDown || k.A.isDown) dx -= 1;
    if (k.RIGHT.isDown || k.D.isDown) dx += 1;
    if (k.UP.isDown || k.Z.isDown || k.W.isDown) dy -= 1;
    if (k.DOWN.isDown || k.S.isDown) dy += 1;
    this.monde.triche.course = this.monde.triche.actif && k.SHIFT.isDown ? 8 : 1;
    avancer(this.monde, dt, dx, dy);
    this.joueur.setPosition(this.monde.joueur.x * PXU, this.monde.joueur.y * PXU);
    // La caméra : on recule sur un point de vue.
    const cam = this.cameras.main;
    const cible = this.monde.joueur.enHaut ? Math.min(this.zoomVoulu, REGLAGES.zoom.pointDeVue) : this.zoomVoulu;
    cam.setZoom(cam.zoom + (cible - cam.zoom) * Math.min(1, dt * 4));
    this.gererMorceaux();
  }

  /** Dessine les morceaux visibles (quelques-uns par image, pour ne pas saccader) et oublie les plus anciens. */
  private gererMorceaux(): void {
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
