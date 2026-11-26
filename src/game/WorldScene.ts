// Scène principale : dessine le monde et transmet les actions du joueur à la simulation.

import Phaser from 'phaser';
import { World } from '../sim/world';
import type { Character } from '../sim/character';
import { attack, buy, BUYERS, characterInFront, isWorking, put, sell, SHOPS, take, TALK_REACH, type ActionResult } from '../sim/actions';
import { ITEM_INFO, itemLabel } from '../sim/items';
import { drawMapCanvas, makeCharacterTextures, makeItemTextures, TILE } from './textures';
import type { MenuOption, UIScene } from './UIScene';

interface CharView {
  sprite: Phaser.GameObjects.Image;
  facing: Phaser.GameObjects.Image;
  label: Phaser.GameObjects.Text;
  bubble: Phaser.GameObjects.Text;
  cls: string;
}

export const SPEEDS = [1, 10, 60];

export class WorldScene extends Phaser.Scene {
  world!: World;
  speedIndex = 0;
  debug = false;
  private views = new Map<string, CharView>();
  private itemViews = new Map<string, Phaser.GameObjects.Image>();
  private keys!: Record<string, Phaser.Input.Keyboard.Key>;

  constructor() {
    super('world');
  }

  private get ui(): UIScene {
    return this.scene.get('ui') as UIScene;
  }

  create(): void {
    const params = new URLSearchParams(window.location.search);
    this.world = new World({
      startDay: Number(params.get('jour') ?? 1),
      startHour: Number(params.get('heure') ?? 6),
    });
    this.debug = params.has('debug');
    // Position de départ du joueur (pour tester) : ?x=31&y=21
    if (params.has('x') && params.has('y')) {
      this.world.player.pos = { x: Number(params.get('x')) + 0.5, y: Number(params.get('y')) + 0.5 };
    }
    if (params.has('or')) this.world.player.gold = Number(params.get('or'));
    // Accès depuis la console du navigateur et les tests automatiques.
    (window as unknown as { __world: World }).__world = this.world;

    this.textures.addCanvas('carte', drawMapCanvas(this.world.map));
    this.add.image(0, 0, 'carte').setOrigin(0, 0).setDepth(0);
    makeCharacterTextures(this);
    makeItemTextures(this);

    const cam = this.cameras.main;
    cam.setBounds(0, 0, this.world.map.width * TILE, this.world.map.height * TILE);
    cam.setZoom(1.5);
    cam.roundPixels = true;
    this.syncViews();
    this.followPlayer();

    // L'interface (nuit, heure, menus) est dans une scène à part, non zoomée.
    this.scene.launch('ui');

    const kb = this.input.keyboard!;
    this.keys = kb.addKeys('UP,DOWN,LEFT,RIGHT,W,A,S,D,Z,Q,T,TAB,E,R,F,C,SPACE') as Record<string, Phaser.Input.Keyboard.Key>;
    kb.addCapture('TAB,SPACE');
  }

  private followPlayer(): void {
    this.cameras.main.startFollow(this.views.get(this.world.player.id)!.sprite, true, 0.15, 0.15);
  }

  update(_time: number, deltaMs: number): void {
    const ui = this.ui;
    const k = this.keys;
    const p = this.world.player;

    if (!p.alive && !ui.menu) this.openDeathMenu();
    const paused = !!ui.menu;
    const canAct = !paused && p.alive && this.time.now - ui.closedAt > 150;

    if (canAct) {
      const just = Phaser.Input.Keyboard.JustDown;
      if (just(k.T)) this.speedIndex = (this.speedIndex + 1) % SPEEDS.length;
      if (just(k.TAB)) this.debug = !this.debug;
      if (just(k.E)) this.report(take(this.world, p));
      if (just(k.R)) this.report(put(this.world, p));
      if (just(k.SPACE)) this.report(attack(this.world, p));
      if (just(k.C)) this.world.cycleHeld();
      if (just(k.F)) this.talk();
    }

    const left = k.LEFT.isDown || k.A.isDown || k.Q.isDown;
    const right = k.RIGHT.isDown || k.D.isDown;
    const up = k.UP.isDown || k.W.isDown || k.Z.isDown;
    const down = k.DOWN.isDown || k.S.isDown;
    this.world.intent.move = canAct
      ? { x: (right ? 1 : 0) - (left ? 1 : 0), y: (down ? 1 : 0) - (up ? 1 : 0) }
      : { x: 0, y: 0 };

    if (!paused) {
      const dt = Math.min(deltaMs / 1000, 0.1);
      this.world.update(dt * SPEEDS[this.speedIndex]);
    }
    this.syncViews();
  }

  private report(r: ActionResult): void {
    if (r.message) this.world.say(r.message);
  }

  // ─── Parler (version provisoire : acheter et vendre) ─────────────────────────

  private talk(): void {
    const p = this.world.player;
    const npc = characterInFront(this.world, p, TALK_REACH);
    if (!npc || !npc.alive) return this.world.say('Il n\'y a personne à qui parler.');
    const options: MenuOption[] = [];
    if (SHOPS[npc.id] && isWorking(npc)) {
      for (const kind of SHOPS[npc.id]) {
        options.push({
          label: `Acheter : ${ITEM_INFO[kind].label} (${ITEM_INFO[kind].value} or)`,
          action: () => this.report(buy(this.world, p, npc, kind)),
        });
      }
    }
    if (BUYERS.has(npc.id) && isWorking(npc)) {
      for (const id of p.inventory) {
        const item = this.world.items.get(id)!;
        options.push({
          label: `Vendre : ${itemLabel(item)} (${Math.max(1, Math.floor(ITEM_INFO[item.kind].value / 2))} or)`,
          action: () => this.report(sell(this.world, p, npc, id)),
        });
      }
    }
    if (options.length === 0) {
      return this.world.say(`${npc.name} n'a rien à te proposer. (Les vraies conversations arrivent bientôt.)`);
    }
    this.ui.openMenu({ title: `${npc.name}`, options });
  }

  private openDeathMenu(): void {
    const w = this.world;
    this.ui.openMenu({
      title: 'Tu es mort.',
      closable: false,
      options: [
        { label: 'Recommencer cette journée (depuis l\'aube)', action: () => { w.restore(w.dawnSave!); this.followPlayer(); } },
        { label: 'Revenir comme un nouvel étranger, dans ce monde', action: () => { w.respawnAsNewcomer(); this.syncViews(); this.followPlayer(); } },
      ],
    });
  }

  // ─── Affichage ──────────────────────────────────────────────────────────────

  private makeView(c: Character): CharView {
    const sprite = this.add.image(0, 0, `perso_${c.cls}`).setOrigin(0.5, 0.92);
    const facing = this.add.image(0, 0, 'regard').setOrigin(0.5, 0.5).setAlpha(0.8);
    const label = this.add.text(0, 0, c.name, {
      fontFamily: 'monospace', fontSize: '16px', color: '#ffffff', stroke: '#000000', strokeThickness: 3,
    }).setOrigin(0.5, 1).setScale(0.5).setResolution(2);
    const bubble = this.add.text(0, 0, '', {
      fontFamily: 'monospace', fontSize: '18px', color: '#1a1a1a', backgroundColor: '#fffbe8', padding: { x: 6, y: 3 },
    }).setOrigin(0.5, 1).setScale(0.5).setResolution(2).setVisible(false);
    return { sprite, facing, label, bubble, cls: c.cls };
  }

  private syncViews(): void {
    const w = this.world;
    const p = w.player;
    for (const c of w.characters) {
      let v = this.views.get(c.id);
      if (!v) {
        v = this.makeView(c);
        this.views.set(c.id, v);
      }
      if (v.cls !== c.cls) {
        v.sprite.setTexture(`perso_${c.cls}`);
        v.cls = c.cls;
      }
      const visible = !c.offmap;
      v.sprite.setVisible(visible);
      v.facing.setVisible(visible && c.alive);
      if (!visible) {
        v.label.setVisible(false);
        v.bubble.setVisible(false);
        continue;
      }
      const x = c.pos.x * TILE, y = c.pos.y * TILE;
      const depth = 10 + y;
      v.sprite.setPosition(Math.round(x), Math.round(y + 12)).setDepth(depth);
      if (c.alive) {
        v.sprite.setAngle(0).clearTint();
        v.facing.setPosition(x + c.facing.x * 13, y + 12 + c.facing.y * 7).setRotation(Math.atan2(c.facing.y, c.facing.x)).setDepth(depth - 0.5);
      } else {
        v.sprite.setAngle(90).setTint(0x8a8a8a).setDepth(5 + y / 1000);
      }

      // On ne voit le nom que des gens proches (ou tout le monde en mode debug).
      const near = Math.hypot(c.pos.x - p.pos.x, c.pos.y - p.pos.y) < 4;
      const showLabel = c.isPlayer || near || this.debug;
      v.label.setVisible(showLabel);
      if (showLabel) {
        const text = !c.alive ? `${c.name} (mort)` : this.debug && !c.isPlayer ? `${c.name} · ${c.brain.activityLabel}` : c.name;
        if (v.label.text !== text) v.label.setText(text);
        v.label.setPosition(x, y - 22).setDepth(9000 + y);
      }

      const say = c.alive ? c.brain.say?.text : undefined;
      v.bubble.setVisible(!!say);
      if (say) {
        if (v.bubble.text !== say) v.bubble.setText(say);
        v.bubble.setPosition(x, y - (showLabel ? 31 : 22)).setDepth(9500 + y);
      }
    }

    // Objets au sol.
    const seen = new Set<string>();
    for (const item of w.items.values()) {
      if (!item.pos) continue;
      seen.add(item.id);
      let img = this.itemViews.get(item.id);
      if (!img) {
        img = this.add.image(0, 0, `obj_${item.kind}`).setOrigin(0.5, 0.5);
        this.itemViews.set(item.id, img);
      }
      img.setPosition(item.pos.x * TILE, item.pos.y * TILE).setDepth(4 + item.pos.y / 100);
    }
    for (const [id, img] of this.itemViews) {
      if (!seen.has(id)) {
        img.destroy();
        this.itemViews.delete(id);
      }
    }
  }
}

